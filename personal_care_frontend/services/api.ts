/**
 * services/api.ts
 * ─────────────────
 * Typed API client for the Personal Care Chatbot backend.
 * Backend base: http://localhost:8001
 */

import type {
  ChatRequest,
  ChatResponse,
  ConversationRecord,
  HealthResponse,
  Product,
  Routine,
  SkinType,
  HairType,
  BudgetRange,
  SSEEvent,
} from "@/types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

// ── Helpers ────────────────────────────────────────────────────────────────

async function apiFetch<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const res = await fetch(`${BASE_URL}${endpoint}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });

  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${body || res.statusText}`);
  }

  return res.json() as Promise<T>;
}

// ── Chat ───────────────────────────────────────────────────────────────────

/** Non-streaming chat — returns the full response at once. */
export async function sendMessage(payload: ChatRequest): Promise<ChatResponse> {
  return apiFetch<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

/**
 * Streaming chat via SSE.
 * Calls `onChunk` for each token delta and `onDone` when the stream ends.
 * Returns an AbortController so the caller can cancel mid-stream.
 */
export function sendMessageStream(
  payload: ChatRequest,
  onChunk: (token: string) => void,
  onDone: (meta: { intent: string; is_escalation: boolean; session_id: string }) => void,
  onError: (msg: string) => void
): AbortController {
  const controller = new AbortController();

  (async () => {
    try {
      const res = await fetch(`${BASE_URL}/chat/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        signal: controller.signal,
      });

      if (!res.ok) {
        const body = await res.text().catch(() => "");
        throw new Error(`API ${res.status}: ${body || res.statusText}`);
      }

      const reader = res.body?.getReader();
      if (!reader) throw new Error("No response body");

      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");
        buffer = lines.pop() ?? "";

        for (const line of lines) {
          const dataLine = line.replace(/^data: /, "").trim();
          if (!dataLine) continue;

          try {
            const event = JSON.parse(dataLine) as SSEEvent;

            if (event.type === "chunk") {
              onChunk(event.content);
            } else if (event.type === "done") {
              onDone({
                intent: event.intent,
                is_escalation: event.is_escalation,
                session_id: event.session_id,
              });
            } else if (event.type === "error") {
              onError(event.message);
            }
          } catch {
            // skip malformed SSE lines
          }
        }
      }
    } catch (err: unknown) {
      if (err instanceof Error && err.name === "AbortError") return;
      onError(err instanceof Error ? err.message : "Unknown streaming error");
    }
  })();

  return controller;
}

// ── Conversation History ───────────────────────────────────────────────────

export async function getHistory(
  limit = 50,
  offset = 0
): Promise<ConversationRecord[]> {
  return apiFetch<ConversationRecord[]>(
    `/history?limit=${limit}&offset=${offset}`
  );
}

// ── Health ─────────────────────────────────────────────────────────────────

export async function getHealth(): Promise<HealthResponse> {
  return apiFetch<HealthResponse>("/health");
}

// ── Products (PostgreSQL direct via backend) ───────────────────────────────

export async function getProducts(params?: {
  category?: string;
  skin_type?: SkinType;
  concern?: string;
  search?: string;
  limit?: number;
}): Promise<Product[]> {
  const q = new URLSearchParams();
  if (params?.category)  q.set("category",  params.category);
  if (params?.skin_type) q.set("skin_type", params.skin_type);
  if (params?.concern)   q.set("concern",   params.concern);
  if (params?.search)    q.set("search",    params.search);
  if (params?.limit)     q.set("limit",     String(params.limit));
  const qs = q.toString();
  return apiFetch<Product[]>(`/products${qs ? `?${qs}` : ""}`);
}

export async function getProductById(id: string): Promise<Product> {
  return apiFetch<Product>(`/products/${id}`);
}

// ── Routines ───────────────────────────────────────────────────────────────

export interface RoutineRequest {
  skin_type?: SkinType;
  hair_type?: HairType;
  concerns: string[];
  budget: BudgetRange;
  complexity: "simple" | "moderate" | "complete";
}

export async function generateRoutine(
  payload: RoutineRequest
): Promise<Routine[]> {
  return apiFetch<Routine[]>("/routines", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

// ── Graph Insights (from ChromaDB search results) ──────────────────────────

export interface GraphNode {
  id: string;
  label: string;
  type?: string;
  properties?: Record<string, any>;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  relationship: string;
}

export interface GraphContextResponse {
  nodes: GraphNode[];
  edges: GraphEdge[];
  matched_ids: string[];
}

export async function getGraphContext(
  payload: { message: string; session_id?: string }
): Promise<GraphContextResponse> {
  return apiFetch<GraphContextResponse>("/graph/context", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
