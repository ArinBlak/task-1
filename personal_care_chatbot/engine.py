"""
engine.py
=========
Core chatbot logic for the Personal Care Product Chatbot.

Responsibilities:
  1. Escalation Detection  — detect return/offer/refund queries and redirect
                              to a human representative immediately.
  2. RAG Retrieval         — search Pinecone namespaces for relevant context
                              (products, FAQs, ingredients, concerns, routines).
  3. LLM Call              — send the context + user query to Groq with retry
                              logic, token-limit recovery, and usage logging.
  4. Conversation Logging  — persist every interaction to PostgreSQL.

Error handling strategy
-----------------------
  RateLimitError (429)          → exponential backoff, up to MAX_RETRIES retries
  BadRequestError (context_length_exceeded)
                                → shrink context by half, retry; fallback to
                                  no-context call if still too large
  AuthenticationError (401)     → fail fast, log CRITICAL, surface to caller
  APITimeoutError               → retry with backoff
  InternalServerError (500/502) → retry with backoff
  Pinecone failure              → log warning, continue with empty context
  PostgreSQL failure            → log error, do NOT fail the chat request
"""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
from pathlib import Path
from collections.abc import Generator
from datetime import datetime, timezone
from typing import Any

import psycopg2
from dotenv import load_dotenv
from groq import Groq
import groq as groq_lib

load_dotenv()

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s [%(name)s] %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger("chatbot.engine")

# ── Config from .env ──────────────────────────────────────────────────────────
GROQ_API_KEY: str     = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str       = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
PG_DSN: str           = os.getenv("PG_DSN", "postgresql://postgres:postgres@localhost:5432/personal_care")
PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
PINECONE_HOST: str    = os.getenv("PINECONE_HOST", "")
ESCALATION_PHONE: str = os.getenv("ESCALATION_PHONE", "+91-9876543210")

# ── Retry / token config ──────────────────────────────────────────────────────
MAX_RETRIES: int         = 2       # max retries for transient Groq errors
RETRY_BACKOFF_BASE: float = 1.5    # seconds; wait = base ** attempt
MAX_CONTEXT_CHARS: int   = 12_000  # ~3 k tokens; trim retrieved context if larger
MAX_HISTORY_TURNS: int   = 10      # max conversation turns kept in LLM context

# ── Escalation keywords ───────────────────────────────────────────────────────
ESCALATION_KEYWORDS: list[str] = [
    "refund", "cancel", "cancellation", "return", "replacement",
    "damaged", "wrong product", "not delivered", "overcharged",
    "discount", "offer", "coupon", "cashback", "complaint",
    "exchange", "money back", "price match",
]

# ── Pinecone namespaces to search ────────────────────────────────────────────
PINECONE_NAMESPACES: list[str] = [
    "products",
    "faqs",
    "ingredients",
    "concerns",
    "routines",
]

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a knowledgeable and friendly personal care product advisor for an online beauty and grooming store.

Your role:
- Help customers find the right skincare, haircare, and grooming products.
- Explain the benefits of specific ingredients and products.
- Suggest routines based on skin type, hair type, or concern.
- Answer general grooming and personal care questions.

Guidelines:
- Be warm, helpful, and concise.
- Base your answers on the product context provided to you.
- If you mention a product, include its name and key benefits.
- If the context does not contain enough information, say so honestly — do not fabricate product names or prices.
- Never discuss topics outside of personal care, skincare, haircare, or grooming.
"""

# ── Clients (lazy singletons) ─────────────────────────────────────────────────
_groq_client: Groq | None = None
_pinecone_index: Any = None


def _get_groq() -> Groq:
    global _groq_client
    if _groq_client is None:
        if not GROQ_API_KEY:
            log.critical("GROQ_API_KEY is not set — chatbot cannot call the LLM")
            raise RuntimeError("GROQ_API_KEY not set in environment / .env file")
        _groq_client = Groq(api_key=GROQ_API_KEY)
        log.info("Groq client initialised (model=%s)", GROQ_MODEL)
    return _groq_client


def _get_pinecone():
    global _pinecone_index
    if _pinecone_index is None:
        if not PINECONE_API_KEY:
            raise RuntimeError("PINECONE_API_KEY not set in environment / .env file")
        if not PINECONE_HOST:
            raise RuntimeError("PINECONE_HOST not set in environment / .env file")
        from pinecone import Pinecone
        pc = Pinecone(api_key=PINECONE_API_KEY)
        _pinecone_index = pc.Index(host=PINECONE_HOST)
        log.info("Pinecone index initialised (host=%s)", PINECONE_HOST)
    return _pinecone_index


def _get_pg_conn():
    return psycopg2.connect(PG_DSN)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _estimate_tokens(text: str) -> int:
    """Rough token estimate: 1 token ≈ 4 characters (English text)."""
    return max(1, len(text) // 4)


def _truncate_context(context: str, max_chars: int) -> str:
    """Hard-truncate retrieved context to max_chars, appending a notice."""
    if len(context) <= max_chars:
        return context
    truncated = context[:max_chars]
    last_sep = truncated.rfind("\n\n---\n\n")
    if last_sep > max_chars // 2:
        truncated = truncated[:last_sep]
    return truncated + "\n\n[Context truncated due to length]"


def _is_context_length_error(error_msg: str) -> bool:
    lower = error_msg.lower()
    return any(phrase in lower for phrase in [
        "context_length_exceeded",
        "context window",
        "reduce the length",
        "too large",
        "maximum context",
        "tokens limit",
        "token limit",
        "exceed",
    ])


# ─────────────────────────────────────────────────────────────────────────────
# 1. ESCALATION
# ─────────────────────────────────────────────────────────────────────────────

def _is_escalation(message: str) -> bool:
    lower = message.lower()
    return any(kw in lower for kw in ESCALATION_KEYWORDS)


def _escalation_response() -> str:
    return (
        "I'm sorry to hear you need assistance with this. "
        "This type of request — including offers, returns, refunds, or complaints — "
        "needs to be handled by our customer support team.\n\n"
        f"📞 Please contact our support representative directly at **{ESCALATION_PHONE}**.\n\n"
        "They are available Mon–Sat, 10 AM – 7 PM and will be happy to help you. "
        "Is there anything else I can assist you with regarding our products?"
    )


# ─────────────────────────────────────────────────────────────────────────────
# 2. PINECONE RETRIEVAL
# ─────────────────────────────────────────────────────────────────────────────

def _retrieve_context(query: str, n_results: int = 4, req_id: str = "") -> str:
    prefix = f"[{req_id}] " if req_id else ""
    try:
        index = _get_pinecone()
    except RuntimeError as e:
        log.error("%sPinecone unavailable: %s", prefix, e)
        return "No relevant product information found."

    all_results: list[str] = []

    for namespace in PINECONE_NAMESPACES:
        try:
            results = index.search(
                namespace=namespace,
                query={"inputs": {"text": query}, "top_k": n_results},
                fields=["text", "source_type", "entity_name"],
            )
            for hit in results.result.hits:
                fields = hit.fields
                text   = fields.get("text", "")
                source = fields.get("source_type", namespace)
                entity = fields.get("entity_name", "")
                header = f"[{source.upper()}] {entity}" if entity else f"[{source.upper()}]"
                all_results.append(f"{header}\n{text}")
        except Exception as e:
            log.warning("%sPinecone query failed for namespace '%s': %s", prefix, namespace, e)

    if not all_results:
        log.warning("%sNo results from any Pinecone namespace for query: %.80s", prefix, query)
        return "No relevant product information found."

    raw = "\n\n---\n\n".join(all_results)
    if len(raw) > MAX_CONTEXT_CHARS:
        log.info(
            "%sContext truncated: %d chars → %d chars",
            prefix, len(raw), MAX_CONTEXT_CHARS,
        )
        raw = _truncate_context(raw, MAX_CONTEXT_CHARS)

    log.info(
        "%sRetrieved context: %d chunks, ~%d tokens",
        prefix, len(all_results), _estimate_tokens(raw),
    )
    return raw


# ─────────────────────────────────────────────────────────────────────────────
# 3. LLM CALL  (with retry + token-limit recovery)
# ─────────────────────────────────────────────────────────────────────────────

def _build_messages(
    user_message: str,
    context: str,
    history: list[dict],
) -> list[dict]:
    augmented = (
        f"Use the following product and knowledge context to answer the question.\n\n"
        f"=== CONTEXT ===\n{context}\n===============\n\n"
        f"Customer question: {user_message}"
    )
    msgs: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in history[-MAX_HISTORY_TURNS:]:
        msgs.append({"role": turn["role"], "content": turn["content"]})
    msgs.append({"role": "user", "content": augmented})
    return msgs


def _call_llm(
    user_message: str,
    context: str,
    conversation_history: list[dict],
    req_id: str = "",
) -> str:
    """
    Call the Groq LLM with retry and context-truncation fallback.

    Fallback ladder on context_length_exceeded:
      1. Full context
      2. Context halved
      3. No retrieved context (bare LLM call)

    Retry with exponential backoff on:
      - RateLimitError (429)
      - APITimeoutError
      - InternalServerError (500/502)
    """
    prefix = f"[{req_id}] " if req_id else ""
    groq_client = _get_groq()

    context_versions = [
        context,
        _truncate_context(context, MAX_CONTEXT_CHARS // 2),
        "No product context available — answer from general knowledge only.",
    ]

    last_exc: Exception | None = None

    for ctx_idx, ctx in enumerate(context_versions):
        if ctx_idx > 0:
            log.warning(
                "%sRetrying LLM call with reduced context (pass %d/3, ~%d chars)",
                prefix, ctx_idx + 1, len(ctx),
            )

        messages = _build_messages(user_message, ctx, conversation_history)
        est_tokens = sum(_estimate_tokens(m["content"]) for m in messages)
        log.info(
            "%sLLM call: model=%s, messages=%d, ~%d estimated tokens",
            prefix, GROQ_MODEL, len(messages), est_tokens,
        )

        for attempt in range(MAX_RETRIES + 1):
            try:
                resp = groq_client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=messages,
                    temperature=0.4,
                    max_tokens=1024,
                )

                # Log token usage from response
                usage = resp.usage
                if usage:
                    log.info(
                        "%sToken usage: prompt=%d, completion=%d, total=%d (time=%.2fs)",
                        prefix,
                        usage.prompt_tokens,
                        usage.completion_tokens,
                        usage.total_tokens,
                        getattr(usage, "total_time", 0.0),
                    )

                finish_reason = resp.choices[0].finish_reason
                if finish_reason == "length":
                    log.warning(
                        "%sResponse cut off by max_tokens limit (finish_reason=length). "
                        "Consider increasing max_tokens.",
                        prefix,
                    )

                return resp.choices[0].message.content.strip()

            except groq_lib.RateLimitError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** (attempt + 1)
                    log.warning(
                        "%sRate limit (429) hit — waiting %.1fs before retry %d/%d",
                        prefix, wait, attempt + 1, MAX_RETRIES,
                    )
                    time.sleep(wait)
                else:
                    log.error(
                        "%sRate limit exhausted after %d retries. "
                        "Try again later or upgrade Groq tier.",
                        prefix, MAX_RETRIES,
                    )
                    raise RuntimeError(
                        "The chatbot is currently rate-limited. Please try again in a few seconds."
                    ) from e

            except groq_lib.BadRequestError as e:
                last_exc = e
                if _is_context_length_error(str(e)):
                    log.warning(
                        "%sContext length exceeded (ctx_pass=%d): %s",
                        prefix, ctx_idx + 1, e,
                    )
                    break  # move to next (shorter) context version
                else:
                    log.error("%sBad request from Groq API: %s", prefix, e)
                    raise

            except groq_lib.AuthenticationError as e:
                log.critical(
                    "%sGroq authentication failed — GROQ_API_KEY is invalid or expired: %s",
                    prefix, e,
                )
                raise RuntimeError(
                    "LLM authentication failed. Check GROQ_API_KEY in .env."
                ) from e

            except groq_lib.NotFoundError as e:
                log.error(
                    "%sModel not found: '%s'. Check GROQ_MODEL in .env. Error: %s",
                    prefix, GROQ_MODEL, e,
                )
                raise RuntimeError(
                    f"Model '{GROQ_MODEL}' not found on Groq. Check GROQ_MODEL in .env."
                ) from e

            except groq_lib.APITimeoutError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** attempt
                    log.warning(
                        "%sGroq API timeout — retrying in %.1fs (%d/%d)",
                        prefix, wait, attempt + 1, MAX_RETRIES,
                    )
                    time.sleep(wait)
                else:
                    log.error("%sGroq API timed out after %d retries.", prefix, MAX_RETRIES)
                    raise RuntimeError(
                        "The LLM request timed out. Please try again."
                    ) from e

            except groq_lib.InternalServerError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** (attempt + 1)
                    log.warning(
                        "%sGroq server error (%d) — retrying in %.1fs (%d/%d)",
                        prefix, e.status_code, wait, attempt + 1, MAX_RETRIES,
                    )
                    time.sleep(wait)
                else:
                    log.error(
                        "%sGroq server error persists after %d retries: %s",
                        prefix, MAX_RETRIES, e,
                    )
                    raise RuntimeError(
                        "The AI service is temporarily unavailable. Please try again shortly."
                    ) from e

            except groq_lib.APIConnectionError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** (attempt + 1)
                    log.warning(
                        "%sGroq connection error — retrying in %.1fs (%d/%d): %s",
                        prefix, wait, attempt + 1, MAX_RETRIES, e,
                    )
                    time.sleep(wait)
                else:
                    log.error("%sCould not connect to Groq after %d retries.", prefix, MAX_RETRIES)
                    raise RuntimeError(
                        "Cannot reach the AI service. Check your internet connection."
                    ) from e

    # All context versions exhausted
    log.error(
        "%sAll LLM call attempts failed. Last error: %s",
        prefix, last_exc,
    )
    raise RuntimeError(
        "Unable to generate a response after multiple attempts. Please try again later."
    )


# ─────────────────────────────────────────────────────────────────────────────
# 4. POSTGRESQL CONVERSATION LOGGING
# ─────────────────────────────────────────────────────────────────────────────

def _log_conversation(
    user_message: str,
    bot_response: str,
    intent: str,
    has_escalation: bool,
    session_id: str,
    req_id: str = "",
) -> None:
    prefix = f"[{req_id}] " if req_id else ""
    try:
        conn = _get_pg_conn()
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO conversations
                    (id, intent, user_message, assistant_response,
                     sentiment, has_escalation, entities_mentioned, session_id, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
                """,
                (
                    str(uuid.uuid4()),
                    intent,
                    user_message,
                    bot_response,
                    "neutral",
                    has_escalation,
                    "",
                    session_id,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
        conn.commit()
        conn.close()
        log.info(
            "%sConversation logged (session=%s, intent=%s, escalation=%s)",
            prefix, session_id, intent, has_escalation,
        )
    except psycopg2.OperationalError as e:
        log.error("%sPostgreSQL connection failed — conversation not persisted: %s", prefix, e)
    except psycopg2.Error as e:
        log.error("%sPostgreSQL write error — conversation not persisted: %s", prefix, e)
    except Exception as e:
        log.error("%sUnexpected error logging conversation: %s", prefix, e)


# ─────────────────────────────────────────────────────────────────────────────
# 5. INTENT DETECTION
# ─────────────────────────────────────────────────────────────────────────────

_PRODUCT_CATEGORIES: list[str] = [
    "moisturizer", "cleanser", "serum", "sunscreen", "shampoo", "conditioner",
    "toner", "face wash", "face mask", "hair oil", "hair serum", "beard oil",
    "eye cream", "scrub", "lotion", "lip balm", "body lotion",
]


def _detect_intent(user_message: str) -> str:
    lower = user_message.lower()
    mentions_product = any(cat in lower for cat in _PRODUCT_CATEGORIES)

    if any(kw in lower for kw in [
        "recommend", "suggest", "best for", "routine",
        "what should i use", "which product", "what to use",
        "good moisturizer", "good serum", "good cleanser",
        "good sunscreen", "good shampoo",
    ]):
        return "product_recommendation"

    if mentions_product and any(kw in lower for kw in [
        "good", "best", "which", "for my skin", "for oily",
        "for dry", "for sensitive", "for acne", "for hair",
    ]):
        return "product_recommendation"

    if any(kw in lower for kw in [
        "price", "cost", "how much", "buy", "available", "in stock",
    ]):
        return "product_info"

    if any(kw in lower for kw in [
        "ingredient", "contain", "what is", "what does",
        "benefit", "does it have", "how does", "explain",
        "how to use", "side effect", "safe",
    ]):
        return "ingredient_query"

    return "general_query"


# ─────────────────────────────────────────────────────────────────────────────
# 6. STREAMING  (SSE helpers + streaming LLM call)
# ─────────────────────────────────────────────────────────────────────────────

def _sse(data: dict) -> str:
    """Serialize a dict as a single Server-Sent Event data line."""
    return f"data: {json.dumps(data)}\n\n"


def _stream_llm(
    user_message: str,
    context: str,
    conversation_history: list[dict],
    req_id: str = "",
) -> Generator[str, None, None]:
    """
    Stream raw text chunks from the LLM.  Applies the same retry + context-
    truncation ladder as _call_llm, but yields each token delta as it arrives.

    Raises RuntimeError on unrecoverable failure (caller should yield an SSE
    error event and stop iteration).
    """
    prefix = f"[{req_id}] " if req_id else ""
    groq_client = _get_groq()

    context_versions = [
        context,
        _truncate_context(context, MAX_CONTEXT_CHARS // 2),
        "No product context available — answer from general knowledge only.",
    ]
    last_exc: Exception | None = None

    for ctx_idx, ctx in enumerate(context_versions):
        if ctx_idx > 0:
            log.warning(
                "%sRetrying stream with reduced context (pass %d/3, ~%d chars)",
                prefix, ctx_idx + 1, len(ctx),
            )

        messages = _build_messages(user_message, ctx, conversation_history)
        est_tokens = sum(_estimate_tokens(m["content"]) for m in messages)
        log.info(
            "%sLLM stream: model=%s, messages=%d, ~%d estimated tokens",
            prefix, GROQ_MODEL, len(messages), est_tokens,
        )

        for attempt in range(MAX_RETRIES + 1):
            try:
                stream = groq_client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=messages,
                    temperature=0.4,
                    max_tokens=1024,
                    stream=True,
                )
                n_chunks = 0
                finish_reason = None
                for chunk in stream:
                    choice = chunk.choices[0]
                    delta = choice.delta.content
                    finish_reason = choice.finish_reason
                    if delta:
                        n_chunks += 1
                        yield delta

                if finish_reason == "length":
                    log.warning(
                        "%sStream cut off by max_tokens (finish_reason=length). "
                        "Increase max_tokens if responses feel truncated.",
                        prefix,
                    )
                log.info("%sStream complete (%d chunks, finish=%s)", prefix, n_chunks, finish_reason)
                return  # success

            except groq_lib.RateLimitError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** (attempt + 1)
                    log.warning(
                        "%sRate limit — waiting %.1fs before retry %d/%d",
                        prefix, wait, attempt + 1, MAX_RETRIES,
                    )
                    time.sleep(wait)
                else:
                    log.error("%sRate limit exhausted after %d retries", prefix, MAX_RETRIES)
                    raise RuntimeError(
                        "The chatbot is currently rate-limited. Please try again in a few seconds."
                    ) from e

            except groq_lib.BadRequestError as e:
                last_exc = e
                if _is_context_length_error(str(e)):
                    log.warning("%sContext length exceeded (ctx_pass=%d)", prefix, ctx_idx + 1)
                    break  # try next (shorter) context
                log.error("%sBad request: %s", prefix, e)
                raise

            except groq_lib.AuthenticationError as e:
                log.critical("%sGroq authentication failed: %s", prefix, e)
                raise RuntimeError("LLM authentication failed. Check GROQ_API_KEY in .env.") from e

            except groq_lib.NotFoundError as e:
                log.error("%sModel not found: '%s'", prefix, GROQ_MODEL)
                raise RuntimeError(
                    f"Model '{GROQ_MODEL}' not found on Groq. Check GROQ_MODEL in .env."
                ) from e

            except groq_lib.APITimeoutError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** attempt
                    log.warning("%sTimeout — retrying in %.1fs (%d/%d)", prefix, wait, attempt + 1, MAX_RETRIES)
                    time.sleep(wait)
                else:
                    raise RuntimeError("The LLM request timed out. Please try again.") from e

            except groq_lib.InternalServerError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** (attempt + 1)
                    log.warning(
                        "%sServer error (%d) — retrying in %.1fs (%d/%d)",
                        prefix, e.status_code, wait, attempt + 1, MAX_RETRIES,
                    )
                    time.sleep(wait)
                else:
                    raise RuntimeError("The AI service is temporarily unavailable.") from e

            except groq_lib.APIConnectionError as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_BASE ** (attempt + 1)
                    log.warning(
                        "%sConnection error — retrying in %.1fs (%d/%d): %s",
                        prefix, wait, attempt + 1, MAX_RETRIES, e,
                    )
                    time.sleep(wait)
                else:
                    raise RuntimeError(
                        "Cannot reach the AI service. Check your internet connection."
                    ) from e

    log.error("%sAll stream attempts exhausted. Last error: %s", prefix, last_exc)
    raise RuntimeError("Unable to generate a response after multiple attempts.")


def chat_stream(
    user_message: str,
    session_id: str,
    conversation_history: list[dict] | None = None,
) -> Generator[str, None, None]:
    """
    Streaming entry point.  Yields SSE-formatted strings.

    Event types sent to the client
    ───────────────────────────────
    {"type": "chunk",  "content": "<token>"}
        One or more incremental text tokens.

    {"type": "done",   "intent": "...", "is_escalation": bool, "session_id": "..."}
        Stream complete.  Metadata for the client to store.

    {"type": "error",  "message": "<friendly error>"}
        Unrecoverable failure — stream ends after this event.
    """
    req_id = uuid.uuid4().hex[:8]
    prefix = f"[{req_id}]"

    if conversation_history is None:
        conversation_history = []

    log.info(
        "%s Stream request: session=%s, message=%.80s%s",
        prefix, session_id, user_message,
        "..." if len(user_message) > 80 else "",
    )

    # ── Escalation: yield full message as one chunk ───────────────────────────
    if _is_escalation(user_message):
        response = _escalation_response()
        log.info("%s Escalation triggered", prefix)
        yield _sse({"type": "chunk", "content": response})
        yield _sse({"type": "done", "intent": "escalation", "is_escalation": True,
                    "session_id": session_id})
        _log_conversation(user_message, response, "escalation", True, session_id, req_id)
        conversation_history.append({"role": "user",      "content": user_message})
        conversation_history.append({"role": "assistant", "content": response})
        return

    # ── RAG + intent ──────────────────────────────────────────────────────────
    context = _retrieve_context(user_message, n_results=4, req_id=req_id)
    intent  = _detect_intent(user_message)
    log.info("%s Intent: %s", prefix, intent)

    # ── Stream LLM tokens ─────────────────────────────────────────────────────
    full_response = ""
    try:
        for token in _stream_llm(user_message, context, conversation_history, req_id):
            full_response += token
            yield _sse({"type": "chunk", "content": token})

    except RuntimeError as e:
        log.error("%s Stream failed: %s", prefix, e)
        yield _sse({"type": "error", "message": str(e)})
        _log_conversation(user_message, f"[ERROR] {e}", intent, False, session_id, req_id)
        return

    # ── Done event ────────────────────────────────────────────────────────────
    yield _sse({
        "type":         "done",
        "intent":       intent,
        "is_escalation": False,
        "session_id":   session_id,
    })

    # ── Persist + update in-memory history ───────────────────────────────────
    _log_conversation(user_message, full_response, intent, False, session_id, req_id)
    conversation_history.append({"role": "user",      "content": user_message})
    conversation_history.append({"role": "assistant", "content": full_response})
    log.info("%s Stream complete (session=%s, intent=%s)", prefix, session_id, intent)


# ─────────────────────────────────────────────────────────────────────────────
# 7. PUBLIC ENTRY POINT (non-streaming)
# ─────────────────────────────────────────────────────────────────────────────

def chat(
    user_message: str,
    session_id: str,
    conversation_history: list[dict] | None = None,
) -> dict:
    """
    Main chatbot entry point.

    Returns a dict with:
      - response       : str   — the bot reply
      - is_escalation  : bool  — whether the query triggered escalation
      - intent         : str   — detected intent label
      - session_id     : str   — echoed back
    """
    req_id = uuid.uuid4().hex[:8]
    prefix = f"[{req_id}]"

    if conversation_history is None:
        conversation_history = []

    log.info(
        "%s Chat request: session=%s, message=%.80s%s",
        prefix, session_id,
        user_message,
        "..." if len(user_message) > 80 else "",
    )

    # ── Step 1: Escalation check ──────────────────────────────────────────────
    if _is_escalation(user_message):
        response = _escalation_response()
        intent = "escalation"
        log.info("%s Escalation triggered for message: %.80s", prefix, user_message)
        _log_conversation(user_message, response, intent, True, session_id, req_id)
        return {
            "response": response,
            "is_escalation": True,
            "intent": intent,
            "session_id": session_id,
        }

    # ── Step 2: RAG — retrieve context from ChromaDB ──────────────────────────
    context = _retrieve_context(user_message, n_results=4, req_id=req_id)

    # ── Step 3: Intent detection ──────────────────────────────────────────────
    intent = _detect_intent(user_message)
    log.info("%s Intent detected: %s", prefix, intent)

    # ── Step 4: LLM call (with error handling + retry) ────────────────────────
    try:
        response = _call_llm(user_message, context, conversation_history, req_id)
    except RuntimeError as e:
        # User-facing error messages from _call_llm are already friendly
        log.error("%s LLM call failed: %s", prefix, e)
        _log_conversation(
            user_message, f"[ERROR] {e}", intent, False, session_id, req_id
        )
        raise  # re-raise to FastAPI → HTTP 500

    # ── Step 5: Log to PostgreSQL ─────────────────────────────────────────────
    _log_conversation(user_message, response, intent, False, session_id, req_id)

    log.info("%s Chat complete (session=%s, intent=%s)", prefix, session_id, intent)
    return {
        "response": response,
        "is_escalation": False,
        "intent": intent,
        "session_id": session_id,
    }
