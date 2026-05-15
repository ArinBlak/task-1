// ── Chat & Conversations ───────────────────────────────────────────────────

export type MessageRole = "user" | "assistant" | "system";
export type MessageStatus = "sending" | "streaming" | "done" | "error";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  status: MessageStatus;
  intent?: string;
  isEscalation?: boolean;
  timestamp: Date;
}

export interface ChatSession {
  id: string;
  title: string;
  createdAt: Date;
  updatedAt: Date;
  lastMessage?: string;
  messageCount: number;
}

export interface ChatRequest {
  message: string;
  session_id?: string;
}

export interface ChatResponse {
  response: string;
  is_escalation: boolean;
  intent: string;
  session_id: string;
}

// SSE event types from /chat/stream
export type SSEEventType = "chunk" | "done" | "error";
export interface SSEChunk { type: "chunk"; content: string; }
export interface SSEDone  { type: "done"; intent: string; is_escalation: boolean; session_id: string; }
export interface SSEError { type: "error"; message: string; }
export type SSEEvent = SSEChunk | SSEDone | SSEError;

// ── Products ──────────────────────────────────────────────────────────────

export interface Product {
  id: string;
  name: string;
  brand: string;
  category: string;
  subcategory?: string;
  description: string;
  key_ingredients: string[];
  benefits: string[];
  concerns_targeted: string[];
  skin_types: string[];
  hair_types: string[];
  price_inr: number;
  rating: number;
  review_count: number;
  stock_status: "in_stock" | "out_of_stock" | "limited";
  usage_instructions?: string;
  frequency?: string;
  tags: string[];
  imageUrl?: string;
}

export interface ProductCard extends Pick<Product, "id" | "name" | "brand" | "category" | "description" | "price_inr" | "rating" | "key_ingredients" | "concerns_targeted" | "skin_types"> {
  // lightweight version shown in cards
}

// ── Reviews ───────────────────────────────────────────────────────────────

export interface Review {
  id: string;
  product_id: string;
  user_name: string;
  rating: number;
  title: string;
  review_text: string;
  sentiment: "positive" | "negative" | "neutral";
  date: string;
}

// ── Routines ──────────────────────────────────────────────────────────────

export type SkinType = "oily" | "dry" | "combination" | "normal" | "sensitive" | "acne-prone";
export type HairType = "straight" | "wavy" | "curly" | "coily" | "fine" | "thick" | "damaged";
export type BudgetRange = "budget" | "mid" | "premium";
export type RoutineTime = "morning" | "night" | "weekly";

export interface RoutineStep {
  step: number;
  name: string;
  product_type: string;
  product?: Product;
  instructions: string;
  ingredients?: string[];
  why: string;
}

export interface Routine {
  id: string;
  name: string;
  type: RoutineTime;
  skin_type?: SkinType;
  hair_type?: HairType;
  concern?: string;
  steps: RoutineStep[];
  frequency: string;
  estimated_time_minutes: number;
}

// ── Insights / GraphRAG ───────────────────────────────────────────────────

export interface GraphNode {
  id: string;
  label: string;
  type: "product" | "ingredient" | "concern" | "benefit" | "brand";
}

export interface GraphEdge {
  source: string;
  target: string;
  relationship: string;
  weight: number;
}

export interface InsightConnection {
  from: string;
  fromType: string;
  relationship: string;
  to: string;
  toType: string;
}

export interface Insight {
  detected_concerns: string[];
  detected_ingredients: string[];
  related_products: ProductCard[];
  reasoning: string;
  connections: InsightConnection[];
}

// ── User Preferences ─────────────────────────────────────────────────────

export interface UserPreferences {
  skinType?: SkinType;
  hairType?: HairType;
  concerns: string[];
  budgetRange: BudgetRange;
  name?: string;
}

// ── API / Health ──────────────────────────────────────────────────────────

export interface HealthResponse {
  status: "healthy" | "degraded";
  postgres: string;
  chromadb: string;
  groq_model: string;
  timestamp: string;
}

export interface ConversationRecord {
  id: string;
  intent?: string;
  user_message?: string;
  assistant_response?: string;
  has_escalation?: boolean;
  created_at?: string;
}

// ── UI State ──────────────────────────────────────────────────────────────

export interface LoadingState {
  chat: boolean;
  products: boolean;
  insights: boolean;
  routines: boolean;
}
