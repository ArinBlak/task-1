# Personal Care Data Pipeline

Synthetic data generation pipeline for Lumina AI. Produces a semantically consistent dataset for vector search (ChromaDB), a knowledge graph (GraphRAG), and conversational AI.

---

## Project Structure

```
personal_care_data_pipeline/
├── config/
│   └── settings.py               # Central config: seed, counts, paths
├── data/
│   ├── raw/                      # Generated JSON + CSV datasets
│   ├── processed/                # Intermediate transforms
│   ├── embeddings/               # ChromaDB-ready JSONL chunks
│   └── graph/                    # graph_nodes.json + graph_edges.json
├── scripts/
│   ├── generators/
│   │   ├── generate_master_data.py
│   │   ├── generate_products.py
│   │   ├── generate_faqs.py
│   │   ├── generate_reviews.py
│   │   └── generate_conversations.py
│   ├── processors/
│   │   ├── generate_graph.py
│   │   └── generate_embeddings_input.py
│   ├── loaders/
│   │   ├── load_chromadb.py
│   │   └── load_postgres.py
│   └── validate_data.py
└── output/
```

---

## What Gets Generated

| Dataset | Records | File(s) |
|---------|---------|---------|
| Categories | 6 | categories.json/csv |
| Brands | 20 | brands.json/csv |
| Ingredients | 103 | ingredients.json/csv |
| Concerns | 43 | concerns.json/csv |
| Benefits | 30 | benefits.json/csv |
| Skin Types | 7 | skin_types.json/csv |
| Hair Types | 12 | hair_types.json/csv |
| Products | 280 | products.json/csv |
| Product Relationships | 1 194 | product_relationships.json |
| Ingredient Relationships | 17 | ingredient_relationships.json |
| FAQs | 322 | faqs.json/csv |
| Reviews | ~4 500 | reviews.json/csv |
| Conversations | 2 000 | conversations.json/csv |
| Routines | 40 | routines.json |
| Graph Nodes | 867 | graph/graph_nodes.json |
| Graph Edges | 6 969 | graph/graph_edges.json |
| Relationship Types | 17 | — |
| ChromaDB Chunks | 955+ | embeddings/*.jsonl |

---

## Execution Order

Run scripts in this exact order:

```bash
# 1. Master reference data
python scripts/generators/generate_master_data.py

# 2. Products (depends on master data)
python scripts/generators/generate_products.py

# 3. FAQs
python scripts/generators/generate_faqs.py

# 4. Reviews (depends on products.json)
python scripts/generators/generate_reviews.py

# 5. Conversations
python scripts/generators/generate_conversations.py

# 6. Graph (depends on products + master data)
python scripts/processors/generate_graph.py

# 7. Embeddings input
python scripts/processors/generate_embeddings_input.py

# 8. Validate (51 checks)
python scripts/validate_data.py
```

---

## Loading into Databases

### ChromaDB (vector store)

```bash
python scripts/loaders/load_chromadb.py           # first run
python scripts/loaders/load_chromadb.py --reset   # drop + reload
```

Creates 5 collections: `products`, `faqs`, `ingredients`, `concerns`, `routines`.
Uses `all-MiniLM-L6-v2` (local, no API key required).

### PostgreSQL

```bash
# Default DSN: postgresql://postgres:postgres@localhost:5432/personal_care
# Override via env var:
export PG_DSN="postgresql://user:pass@host:5432/dbname"

python scripts/loaders/load_postgres.py           # first run
python scripts/loaders/load_postgres.py --reset   # drop + reload
```

Creates 14 tables. The `conversations` table is also written to at runtime by the chatbot backend.

---

## Validation

```bash
python scripts/validate_data.py
# Expected: 51/51 checks pass
```

Checks: record counts, required fields, referential integrity, value ranges, semantic spot-checks, embedding chunk presence.

---

## Key Design Decisions

**Semantic consistency** — Acne products contain Salicylic Acid or Niacinamide. Sunscreens contain Zinc Oxide or reference SPF. Hair fall products contain Biotin, Bhringraj, or Onion Extract. All graph edges respect these domain rules.

**Deterministic** — All generators use `SEED = 42` for reproducibility.

**Enriched embedding text** — Every product and FAQ has a pre-built `embedding_text` field with routine step hints, ingredient actions, and seasonal context — optimised for semantic retrieval.

**Graph relationships** — 17 edge types including `SYNERGIZES_WITH`, `CONFLICTS_WITH`, `CO_PURCHASED_WITH`, `RECOMMENDED_FOR_SEASON`, `COMPATIBLE_WITH_ROUTINE`.

---

## Requirements

```bash
pip install -r requirements.txt
```
