"""
main.py
=======
FastAPI application for the Personal Care Chatbot.

Endpoints:
  POST /chat          — send a message, get a bot response
  POST /chat/stream   — stream a response via Server-Sent Events
  GET  /history       — retrieve logged conversations from PostgreSQL
  GET  /health        — health check for databases and model connectivity
  DELETE /session/{id} — clear a session's in-memory history
"""

from __future__ import annotations

import json
import os
import re
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

import psycopg2
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from engine import chat, chat_stream

load_dotenv()

PG_DSN = os.getenv("PG_DSN", "postgresql://postgres:postgres@localhost:5432/personal_care")

# ── In-memory session store ───────────────────────────────────────────────────
# Maps session_id -> list of conversation turns [{"role": ..., "content": ...}]
_sessions: dict[str, list[dict]] = {}

# ── FastAPI app ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="Personal Care Chatbot API",
    description=(
        "LLM-powered chatbot for personal care products. "
        "Uses Llama (via Groq), Pinecone for retrieval, "
        "and PostgreSQL for conversation storage."
    ),
    version="1.0.0",
)

_ALLOWED_ORIGINS: list[str] = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "*").split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response schemas ────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="User's message")
    session_id: str | None = Field(
        default=None,
        description="Session ID to maintain conversation history. Auto-generated if not supplied.",
    )


class ChatResponse(BaseModel):
    response: str
    is_escalation: bool
    intent: str
    session_id: str


class ConversationRecord(BaseModel):
    id: str
    session_id: str | None
    intent: str | None
    user_message: str | None
    assistant_response: str | None
    has_escalation: bool | None
    created_at: str | None


class HealthResponse(BaseModel):
    status: str
    postgres: str
    pinecone: str
    groq_model: str
    timestamp: str


def _split_pipe(value: str | None) -> list[str]:
    if not value:
        return []
    return [v.strip() for v in value.split("|") if v.strip()]


class ProductResponse(BaseModel):
    id: str
    name: str
    brand: str | None
    category: str | None
    subcategory: str | None
    description: str | None
    key_ingredients: list[str]
    benefits: list[str]
    concerns_targeted: list[str]
    skin_types: list[str]
    hair_types: list[str]
    price_inr: float | None
    rating: float | None
    review_count: int | None
    stock_status: str | None
    size_ml: int | None
    usage_instructions: str | None
    frequency: str | None
    tags: list[str]


class IngredientResponse(BaseModel):
    id: str
    name: str
    inci_name: str | None
    benefits: list[str]
    concerns_addressed: list[str]
    skin_types: list[str]
    hair_types: list[str]
    safe_for_pregnancy: bool | None
    comedogenic_rating: int | None


class ConcernResponse(BaseModel):
    id: str
    name: str
    category: str | None
    description: str | None


class GraphContextRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    depth: int = Field(default=1, ge=1, le=2, description="Hop depth: 1=direct neighbours, 2=neighbours-of-neighbours")
    max_nodes: int = Field(default=50, ge=5, le=200)
    max_edges: int = Field(default=120, ge=10, le=500)


class GraphNode(BaseModel):
    id: str
    label: str
    type: str | None
    properties: dict | None


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    relationship: str
    weight: float | None


class GraphContextResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    matched_ids: list[str]   # node IDs directly matched from the query text


# ── Routes ────────────────────────────────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse, summary="Send a message to the chatbot")
async def chat_endpoint(request: ChatRequest):
    """
    Send a user message and receive an AI-generated response.

    - Escalation queries (returns, refunds, offers) are intercepted and
      redirected to a human representative with a contact number.
    - All other queries use RAG over Pinecone + Llama via Groq.
    - Every interaction is automatically saved to PostgreSQL.
    """
    # Resolve or create session
    session_id = request.session_id or str(uuid.uuid4())
    if session_id not in _sessions:
        _sessions[session_id] = []

    history = _sessions[session_id]

    try:
        result = chat(
            user_message=request.message,
            session_id=session_id,
            conversation_history=history,
        )
    except RuntimeError as e:
        # Friendly errors raised by engine (rate limit, timeout, auth, etc.)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected chatbot error: {str(e)}")

    # Update in-memory history
    history.append({"role": "user", "content": request.message})
    history.append({"role": "assistant", "content": result["response"]})

    return ChatResponse(
        response=result["response"],
        is_escalation=result["is_escalation"],
        intent=result["intent"],
        session_id=session_id,
    )


@app.post("/chat/stream", summary="Stream a chat response via Server-Sent Events")
async def chat_stream_endpoint(request: ChatRequest):
    """
    Stream an AI response as Server-Sent Events.

    Each event is a JSON object on a `data:` line:
    - `{"type": "chunk", "content": "<text>"}` — incremental token
    - `{"type": "done", "intent": "...", "is_escalation": bool, "session_id": "..."}` — stream complete
    - `{"type": "error", "message": "<reason>"}` — unrecoverable failure

    The session history and PostgreSQL logging happen inside the generator,
    so they work identically to the non-streaming `/chat` endpoint.
    """
    session_id = request.session_id or str(uuid.uuid4())
    if session_id not in _sessions:
        _sessions[session_id] = []
    history = _sessions[session_id]

    return StreamingResponse(
        chat_stream(
            user_message=request.message,
            session_id=session_id,
            conversation_history=history,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get(
    "/history",
    response_model=list[ConversationRecord],
    summary="Fetch logged conversations from PostgreSQL",
)
async def get_history(limit: int = 50, offset: int = 0, session_id: str | None = None):
    """
    Retrieve conversation turns stored in PostgreSQL.

    - `limit`: max number of records to return (default 50, max 500)
    - `offset`: pagination offset
    - `session_id`: optional filter — return only turns from this session
    """
    limit = min(limit, 500)
    try:
        conn = psycopg2.connect(PG_DSN)
        with conn.cursor() as cur:
            if session_id:
                cur.execute(
                    """
                    SELECT id, session_id, intent, user_message, assistant_response,
                           has_escalation, created_at
                    FROM conversations
                    WHERE session_id = %s
                    ORDER BY created_at ASC
                    LIMIT %s OFFSET %s
                    """,
                    (session_id, limit, offset),
                )
            else:
                cur.execute(
                    """
                    SELECT id, session_id, intent, user_message, assistant_response,
                           has_escalation, created_at
                    FROM conversations
                    ORDER BY created_at DESC
                    LIMIT %s OFFSET %s
                    """,
                    (limit, offset),
                )
            rows = cur.fetchall()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return [
        ConversationRecord(
            id=row[0],
            session_id=row[1],
            intent=row[2],
            user_message=row[3],
            assistant_response=row[4],
            has_escalation=row[5],
            created_at=str(row[6]) if row[6] else None,
        )
        for row in rows
    ]


@app.delete(
    "/session/{session_id}",
    summary="Clear in-memory history for a session",
)
async def clear_session(session_id: str):
    """
    Remove a session's in-memory conversation history.
    This does NOT delete records from PostgreSQL.
    """
    if session_id in _sessions:
        del _sessions[session_id]
        return {"message": f"Session '{session_id}' cleared."}
    return {"message": f"Session '{session_id}' not found (already cleared or never existed)."}


@app.get(
    "/sessions",
    summary="List active in-memory sessions",
)
async def list_sessions():
    """Return all active session IDs and their turn counts."""
    return {
        "active_sessions": [
            {"session_id": sid, "turns": len(turns)}
            for sid, turns in _sessions.items()
        ]
    }


@app.get(
    "/products",
    response_model=list[ProductResponse],
    summary="List products with optional filters",
)
async def list_products(
    category: str | None = None,
    brand: str | None = None,
    skin_type: str | None = None,
    concern: str | None = None,
    search: str | None = None,
    limit: int = 100,
):
    limit = min(limit, 500)
    conditions = ["1=1"]
    params: list[Any] = []

    if category:
        conditions.append("LOWER(category) = LOWER(%s)")
        params.append(category)
    if brand:
        conditions.append("LOWER(brand) = LOWER(%s)")
        params.append(brand)
    if skin_type:
        conditions.append("skin_types ILIKE %s")
        params.append(f"%{skin_type}%")
    if concern:
        conditions.append("concerns_targeted ILIKE %s")
        params.append(f"%{concern}%")
    if search:
        conditions.append("(name ILIKE %s OR brand ILIKE %s OR description ILIKE %s)")
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

    params.append(limit)
    sql = f"""
        SELECT id, name, brand, category, subcategory, description,
               key_ingredients, benefits, concerns_targeted, skin_types, hair_types,
               price_inr, rating, review_count, stock_status, size_ml,
               usage_instructions, frequency, tags
        FROM products
        WHERE {" AND ".join(conditions)}
        ORDER BY name
        LIMIT %s
    """
    try:
        conn = psycopg2.connect(PG_DSN)
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    return [
        ProductResponse(
            id=r[0], name=r[1], brand=r[2], category=r[3], subcategory=r[4],
            description=r[5],
            key_ingredients=_split_pipe(r[6]),
            benefits=_split_pipe(r[7]),
            concerns_targeted=_split_pipe(r[8]),
            skin_types=_split_pipe(r[9]),
            hair_types=_split_pipe(r[10]),
            price_inr=float(r[11]) if r[11] is not None else None,
            rating=float(r[12]) if r[12] is not None else None,
            review_count=r[13], stock_status=r[14], size_ml=r[15],
            usage_instructions=r[16], frequency=r[17],
            tags=_split_pipe(r[18]),
        )
        for r in rows
    ]


@app.get(
    "/products/{product_id}",
    response_model=ProductResponse,
    summary="Get a single product by ID",
)
async def get_product(product_id: str):
    try:
        conn = psycopg2.connect(PG_DSN)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, brand, category, subcategory, description,
                       key_ingredients, benefits, concerns_targeted, skin_types, hair_types,
                       price_inr, rating, review_count, stock_status, size_ml,
                       usage_instructions, frequency, tags
                FROM products WHERE id = %s
                """,
                (product_id,),
            )
            row = cur.fetchone()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    if not row:
        raise HTTPException(status_code=404, detail="Product not found")

    return ProductResponse(
        id=row[0], name=row[1], brand=row[2], category=row[3], subcategory=row[4],
        description=row[5],
        key_ingredients=_split_pipe(row[6]),
        benefits=_split_pipe(row[7]),
        concerns_targeted=_split_pipe(row[8]),
        skin_types=_split_pipe(row[9]),
        hair_types=_split_pipe(row[10]),
        price_inr=float(row[11]) if row[11] is not None else None,
        rating=float(row[12]) if row[12] is not None else None,
        review_count=row[13], stock_status=row[14], size_ml=row[15],
        usage_instructions=row[16], frequency=row[17],
        tags=_split_pipe(row[18]),
    )


@app.get(
    "/ingredients",
    response_model=list[IngredientResponse],
    summary="List all ingredients with benefits",
)
async def list_ingredients(search: str | None = None, limit: int = 200):
    limit = min(limit, 500)
    try:
        conn = psycopg2.connect(PG_DSN)
        with conn.cursor() as cur:
            if search:
                cur.execute(
                    """
                    SELECT id, name, inci_name, benefits, concerns_addressed,
                           skin_types, hair_types, safe_for_pregnancy, comedogenic_rating
                    FROM ingredients
                    WHERE name ILIKE %s OR benefits ILIKE %s
                    ORDER BY name LIMIT %s
                    """,
                    (f"%{search}%", f"%{search}%", limit),
                )
            else:
                cur.execute(
                    """
                    SELECT id, name, inci_name, benefits, concerns_addressed,
                           skin_types, hair_types, safe_for_pregnancy, comedogenic_rating
                    FROM ingredients ORDER BY name LIMIT %s
                    """,
                    (limit,),
                )
            rows = cur.fetchall()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    return [
        IngredientResponse(
            id=r[0], name=r[1], inci_name=r[2],
            benefits=_split_pipe(r[3]),
            concerns_addressed=_split_pipe(r[4]),
            skin_types=_split_pipe(r[5]),
            hair_types=_split_pipe(r[6]),
            safe_for_pregnancy=r[7],
            comedogenic_rating=r[8],
        )
        for r in rows
    ]


@app.get(
    "/concerns",
    response_model=list[ConcernResponse],
    summary="List all skin and hair concerns",
)
async def list_concerns(category: str | None = None):
    try:
        conn = psycopg2.connect(PG_DSN)
        with conn.cursor() as cur:
            if category:
                cur.execute(
                    "SELECT id, name, category, description FROM concerns WHERE category = %s ORDER BY name",
                    (category,),
                )
            else:
                cur.execute("SELECT id, name, category, description FROM concerns ORDER BY category, name")
            rows = cur.fetchall()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    return [
        ConcernResponse(id=r[0], name=r[1], category=r[2], description=r[3])
        for r in rows
    ]


_GRAPH_STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "need", "dare", "ought",
    "i", "me", "my", "we", "our", "you", "your", "he", "she", "it",
    "they", "them", "this", "that", "these", "those", "what", "which",
    "who", "how", "why", "when", "where", "with", "for", "from", "about",
    "into", "through", "during", "before", "after", "above", "below",
    "to", "of", "in", "on", "at", "by", "or", "and", "but", "so",
    "than", "then", "both", "not", "use", "used", "good", "best",
    "tell", "give", "show", "please", "want", "know", "think",
}


def _extract_search_terms(message: str) -> tuple[list[str], list[str], list[str]]:
    """
    Return (trigrams, bigrams, unigrams) extracted from the message.
    Returned as separate tiers so the caller can prioritise longer matches.
    """
    words = re.sub(r"[^\w\s]", " ", message.lower()).split()
    tri, bi, uni = [], [], []
    for i in range(len(words) - 2):
        w = (words[i], words[i + 1], words[i + 2])
        if not all(x in _GRAPH_STOP_WORDS for x in w):
            tri.append(" ".join(w))
    for i in range(len(words) - 1):
        w = (words[i], words[i + 1])
        if not all(x in _GRAPH_STOP_WORDS for x in w):
            bi.append(" ".join(w))
    for w in words:
        if w not in _GRAPH_STOP_WORDS and len(w) > 2:
            uni.append(w)
    return tri, bi, uni


@app.post(
    "/graph/context",
    response_model=GraphContextResponse,
    summary="Return graph nodes and edges relevant to a chat message",
)
async def graph_context(request: GraphContextRequest):
    """
    Given a user message, find matching entities in the knowledge graph and
    return a neighbourhood subgraph suitable for rendering in a graph panel.

    **Algorithm**
    1. Tokenise the message into 1-, 2-, and 3-word n-grams.
    2. ILIKE-match against `graph_nodes.label` to find seed nodes.
    3. Expand `depth` hops via `graph_edges` (default 1 hop).
    4. Trim to `max_nodes` / `max_edges` and return.

    **Response**
    - `nodes` — all nodes in the subgraph with full properties.
    - `edges` — all edges connecting those nodes.
    - `matched_ids` — the seed node IDs that matched the message text directly.
    """
    tri, bi, uni = _extract_search_terms(request.message)
    if not tri and not bi and not uni:
        return GraphContextResponse(nodes=[], edges=[], matched_ids=[])

    # Reserve half the node budget for hop-neighbours so seeds don't crowd them out.
    seed_limit = max(5, request.max_nodes // 2)

    def _query_seeds(cur, patterns: list[str], limit: int, exclude_ids: set[str]) -> list[tuple]:
        if not patterns:
            return []
        cur.execute(
            """
            SELECT id, label, type, properties
            FROM graph_nodes
            WHERE label ILIKE ANY(%s)
            ORDER BY
                CASE type
                    WHEN 'Ingredient' THEN 1  WHEN 'Concern'  THEN 2
                    WHEN 'Brand'      THEN 3  WHEN 'Benefit'  THEN 4
                    WHEN 'Product'    THEN 5  WHEN 'SkinType' THEN 6
                    WHEN 'HairType'   THEN 7  WHEN 'Routine'  THEN 8
                    WHEN 'Season'     THEN 9  WHEN 'Category' THEN 10
                    WHEN 'FAQ'        THEN 11 ELSE 12
                END, label
            LIMIT %s
            """,
            (patterns, limit + len(exclude_ids)),
        )
        return [r for r in cur.fetchall() if r[0] not in exclude_ids][:limit]

    try:
        conn = psycopg2.connect(PG_DSN)
        with conn.cursor() as cur:
            # ── Step 1: find seed nodes — tiered by match specificity ─────────
            # Query trigrams first (most specific), then bigrams, then unigrams.
            # This ensures "Salicylic Acid" (bigram match) ranks above "Azelaic Acid"
            # (unigram match on "acid") when the query mentions "salicylic acid".
            seed_rows: list[tuple] = []
            seen_seed_ids: set[str] = set()

            for tier_pats in [
                [f"%{t}%" for t in tri],
                [f"%{t}%" for t in bi],
                [f"%{t}%" for t in uni],
            ]:
                if len(seed_rows) >= seed_limit:
                    break
                rows = _query_seeds(cur, tier_pats, seed_limit - len(seed_rows), seen_seed_ids)
                for r in rows:
                    seen_seed_ids.add(r[0])
                seed_rows.extend(rows)

            matched_ids = [r[0] for r in seed_rows]

            def _row_to_node(r: tuple) -> dict:
                props = r[3]
                if props is None:
                    props = {}
                elif not isinstance(props, dict):
                    try:
                        props = json.loads(props)
                    except Exception:
                        props = {}
                return {"id": r[0], "label": r[1], "type": r[2], "properties": props}

            node_map: dict[str, dict] = {r[0]: _row_to_node(r) for r in seed_rows}

            if not matched_ids:
                conn.close()
                return GraphContextResponse(nodes=[], edges=[], matched_ids=[])

            # ── Step 2: expand hops ───────────────────────────────────────────
            frontier = set(matched_ids)
            all_edge_rows: list[tuple] = []

            for _ in range(request.depth):
                cur.execute(
                    """
                    SELECT id, source_id, source_label, source_type,
                           relationship, target_id, target_label, target_type, weight
                    FROM graph_edges
                    WHERE source_id = ANY(%s) OR target_id = ANY(%s)
                    LIMIT %s
                    """,
                    (list(frontier), list(frontier), request.max_edges),
                )
                hop_edges = cur.fetchall()
                all_edge_rows.extend(hop_edges)

                # collect NEW node IDs introduced by this hop
                new_ids: set[str] = set()
                for e in hop_edges:
                    new_ids.add(e[1])  # source_id
                    new_ids.add(e[5])  # target_id
                new_ids -= set(node_map.keys())
                frontier = new_ids

                if not new_ids or len(node_map) >= request.max_nodes:
                    break

                # Fetch neighbour nodes, still honouring the budget
                cur.execute(
                    """
                    SELECT id, label, type, properties
                    FROM graph_nodes
                    WHERE id = ANY(%s)
                    LIMIT %s
                    """,
                    (list(new_ids), request.max_nodes - len(node_map)),
                )
                for r in cur.fetchall():
                    node_map[r[0]] = _row_to_node(r)

        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Graph query error: {e}")

    # ── Step 3: deduplicate and trim ─────────────────────────────────────────
    seen_edge_ids: set[str] = set()
    edges: list[GraphEdge] = []
    for e in all_edge_rows:
        if e[0] in seen_edge_ids:
            continue
        seen_edge_ids.add(e[0])
        # only include edges where both endpoints are in our node_map
        if e[1] in node_map and e[5] in node_map:
            edges.append(GraphEdge(
                id=e[0],
                source=e[1],
                target=e[5],
                relationship=e[4],
                weight=float(e[8]) if e[8] is not None else 1.0,
            ))
        if len(edges) >= request.max_edges:
            break

    nodes = [GraphNode(**n) for n in list(node_map.values())[:request.max_nodes]]

    return GraphContextResponse(
        nodes=nodes,
        edges=edges,
        matched_ids=matched_ids,
    )


@app.get("/health", response_model=HealthResponse, summary="Health check")
async def health_check():
    """
    Check connectivity to PostgreSQL, Pinecone, and the Groq model config.
    """
    pg_status = "ok"
    pinecone_status = "ok"

    # Check PostgreSQL
    try:
        conn = psycopg2.connect(PG_DSN)
        conn.close()
    except Exception as e:
        pg_status = f"error: {e}"

    # Check Pinecone
    try:
        from pinecone import Pinecone
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY", ""))
        index = pc.Index(host=os.getenv("PINECONE_HOST", ""))
        stats = index.describe_index_stats()
        total = stats.get("total_vector_count", "?")
        pinecone_status = f"ok ({total} vectors)"
    except Exception as e:
        pinecone_status = f"error: {e}"

    overall = "healthy" if "error" not in pg_status and "error" not in pinecone_status else "degraded"

    return HealthResponse(
        status=overall,
        postgres=pg_status,
        pinecone=pinecone_status,
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/", summary="Root")
async def root():
    return {
        "service": "Personal Care Chatbot API",
        "version": "1.0.0",
        "docs": "/docs",
    }
