# Lumina AI — Personal Care Chatbot

An AI-powered skincare and haircare assistant with RAG-based product recommendations, a knowledge graph, real-time streaming chat, and a full-stack web interface.

---

## Architecture

```
┌─────────────────────────────┐
│   personal_care_data_pipeline│   Synthetic dataset generation
│   (Python, PostgreSQL,       │   + ChromaDB + knowledge graph
│    ChromaDB, GraphRAG)       │
└──────────────┬──────────────┘
               │ seeds
┌──────────────▼──────────────┐
│   personal_care_chatbot      │   FastAPI backend
│   (FastAPI, Groq, ChromaDB,  │   REST + SSE streaming
│    PostgreSQL)               │
└──────────────┬──────────────┘
               │ HTTP / SSE
┌──────────────▼──────────────┐
│   personal_care_frontend     │   Next.js 16 frontend
│   (Next.js, Tailwind,        │   Chat UI + product store
│    Framer Motion, Zustand)   │   + knowledge graph panel
└─────────────────────────────┘
```

---

## Repositories

| Folder | Purpose |
|--------|---------|
| `personal_care_data_pipeline/` | Generates all synthetic data, loads into PostgreSQL and ChromaDB |
| `personal_care_chatbot/` | FastAPI backend — chat, streaming, product/ingredient/concern endpoints, graph context |
| `personal_care_frontend/` | Next.js frontend — chat UI, products store, ingredients library, skin & hair concerns |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+ running locally
- A [Groq API key](https://console.groq.com)

---

### 1 — Data Pipeline

```bash
cd personal_care_data_pipeline

pip install -r requirements.txt

# Generate all datasets (run in order)
python scripts/generators/generate_master_data.py
python scripts/generators/generate_products.py
python scripts/generators/generate_faqs.py
python scripts/generators/generate_reviews.py
python scripts/generators/generate_conversations.py
python scripts/processors/generate_graph.py
python scripts/processors/generate_embeddings_input.py

# Validate (should show 51/51 checks passing)
python scripts/validate_data.py

# Load into databases
python scripts/loaders/load_postgres.py   # creates 14 tables
python scripts/loaders/load_chromadb.py   # creates 5 collections
```

PostgreSQL defaults to `postgresql://postgres:postgres@localhost:5432/personal_care`.
Override with `PG_DSN` env var (copy `.env.example` → `.env`).

---

### 2 — Backend

```bash
cd personal_care_chatbot

pip install -r requirements.txt

cp .env.example .env
# Fill in: GROQ_API_KEY, CHROMA_PATH (absolute path to pipeline's data/chromadb)

uvicorn main:app --reload --port 8001
```

API docs available at `http://localhost:8001/docs`.

---

### 3 — Frontend

```bash
cd personal_care_frontend

npm install

cp .env.example .env.local
# NEXT_PUBLIC_API_URL=http://localhost:8001

npm run dev
```

Open `http://localhost:3000`.

---

## Backend Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/chat` | Single-turn chat, full response |
| `POST` | `/chat/stream` | Streaming chat via Server-Sent Events |
| `POST` | `/graph/context` | Knowledge graph subgraph for a query |
| `GET` | `/products` | Product catalogue with filters |
| `GET` | `/products/{id}` | Single product detail |
| `GET` | `/ingredients` | Ingredient library with benefits |
| `GET` | `/concerns` | Skin, hair & general concerns |
| `GET` | `/history` | Stored conversation turns from PostgreSQL |
| `GET` | `/health` | Service health check |
| `GET` | `/sessions` | Active in-memory sessions |
| `DELETE` | `/session/{id}` | Clear a session |

### Streaming SSE event types

```json
{ "type": "chunk",  "content": "<token>" }
{ "type": "done",   "intent": "...", "is_escalation": false, "session_id": "..." }
{ "type": "error",  "message": "<reason>" }
```

---

## Frontend Pages

| Route | What it shows |
|-------|--------------|
| `/chat` | Main chat interface with real-time streaming and insight panel |
| `/products` | 280-product store — searchable, filterable by category |
| `/ingredients` | 103 ingredients with benefits, skin types, pregnancy safety |
| `/concerns` | 43 skin / hair / general concerns with AI deep-link |

---

## Data at a Glance

| Dataset | Records |
|---------|---------|
| Products | 280 |
| Ingredients | 103 |
| Concerns | 43 |
| FAQs | 322 |
| Reviews | ~4 500 |
| Knowledge graph nodes | 867 |
| Knowledge graph edges | 6 969 |
| Relationship types | 17 |
| ChromaDB collections | 5 |
| Conversation turns (live, growing) | 2 000+ |

---

## Key Features

- **Streaming RAG** — responses stream token by token via SSE; ChromaDB retrieves relevant product/FAQ/ingredient context before every LLM call
- **Intent detection** — classifies each query into `product_recommendation`, `ingredient_query`, `product_info`, `general_query`, or `escalation`
- **Escalation routing** — return/refund/discount queries bypass the LLM and give a human contact number immediately
- **Knowledge graph** — `/graph/context` returns a live subgraph (nodes + edges) for any query, powering the Graph Intelligence panel
- **Persistent conversations** — every turn is written to PostgreSQL (`conversations` table) with session ID, intent, and escalation flag
- **Retry & fallback** — LLM calls retry with exponential backoff; context is progressively truncated if token limits are hit

---

## Deploying to Production

### Option A — Render (recommended, one-click Blueprint)

Everything is configured in `render.yaml`. Render will create the backend, frontend, and PostgreSQL automatically.

#### Step 1 — Connect repo

1. Push this repo to GitHub.
2. Go to [render.com](https://render.com) → **New → Blueprint**.
3. Connect your GitHub repo — Render reads `render.yaml` and creates all three services.
4. Fill in the three secret env vars when prompted:

```
GROQ_API_KEY        gsk_...
PINECONE_API_KEY    pcsk_...
PINECONE_HOST       https://your-index.svc.pinecone.io
```

#### Step 2 — Wire up the frontend URL

`NEXT_PUBLIC_API_URL` is baked into the frontend bundle at build time, so it needs to be set manually after the backend is live:

1. Wait for **lumina-api** to finish deploying — copy its URL (e.g. `https://lumina-api.onrender.com`).
2. Go to **lumina-frontend** → Environment → add:
   ```
   NEXT_PUBLIC_API_URL = https://lumina-api.onrender.com
   ```
3. Click **Manual Deploy → Deploy latest commit**.

#### Step 3 — Seed PostgreSQL

Run this once from your local machine to create tables and load data:

```bash
# Create tables
psql $RENDER_DB_URL -f personal_care_chatbot/schema.sql

# Load product/ingredient/concern data
export PG_DSN=$RENDER_DB_URL
cd personal_care_data_pipeline
python scripts/loaders/load_postgres.py
```

`RENDER_DB_URL` is in the Render dashboard under your `lumina-db` database → **Connection → External Connection String**.

> **Free tier note:** Render free web services spin down after 15 minutes of inactivity — the first request after a sleep takes ~30 seconds to wake up. Free PostgreSQL instances expire after 90 days.

---

### Option B — VPS with Docker Compose (Oracle Cloud Free Tier, DigitalOcean, etc.)

Everything runs in one place behind nginx on port 80.

```bash
# On your VPS
git clone https://github.com/your-username/lumina-ai.git
cd lumina-ai

cp personal_care_chatbot/.env.example personal_care_chatbot/.env
# Fill in: GROQ_API_KEY, PINECONE_API_KEY, PINECONE_HOST

docker compose up -d --build
sudo iptables -I INPUT -p tcp --dport 80 -j ACCEPT
```

Then seed PostgreSQL inside the container:

```bash
# From your local machine, pointing PG_DSN at the VPS database
export PG_DSN=postgresql://postgres:postgres@<vps-ip>:5432/personal_care
cd personal_care_data_pipeline
python scripts/loaders/load_postgres.py
```

---

## Environment Variables

### Backend (`personal_care_chatbot/.env`)

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Groq API key — [console.groq.com](https://console.groq.com) |
| `PG_DSN` | PostgreSQL connection string |
| `PINECONE_API_KEY` | Pinecone API key — [app.pinecone.io](https://app.pinecone.io) |
| `PINECONE_HOST` | Pinecone index host URL |
| `ESCALATION_PHONE` | Phone shown for escalated queries |
| `GROQ_MODEL` | Model name (default `llama-3.3-70b-versatile`) |
| `ALLOWED_ORIGINS` | Comma-separated allowed CORS origins (default `*`) |

### Frontend (`personal_care_frontend/.env.local`)

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend base URL (default `http://localhost:8001`) |
