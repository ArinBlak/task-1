"""
load_postgres.py
────────────────
Creates PostgreSQL tables and bulk-loads all generated datasets.

Tables created:
  categories, brands, ingredients, concerns, benefits,
  skin_types, hair_types, products, faqs, reviews,
  conversations, product_relationships, graph_nodes, graph_edges

Prerequisites:
  pip install psycopg2-binary

Set connection via env vars or edit the CONN_STRING below:
  export PG_DSN="postgresql://user:password@localhost:5432/personal_care"

Usage:
  python scripts/loaders/load_postgres.py
  python scripts/loaders/load_postgres.py --reset   # drop + recreate tables
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from config.settings import GRAPH_DIR, RAW_DIR

# ── Connection string — override with PG_DSN env var ─────────────────────────
DEFAULT_DSN = "postgresql://postgres:postgres@localhost:5432/personal_care"
CONN_STRING: str = os.getenv("PG_DSN", DEFAULT_DSN)

# ── DDL ───────────────────────────────────────────────────────────────────────
# Each table is created as "IF NOT EXISTS" unless --reset is passed.

DDL: list[str] = [
    """
    CREATE TABLE IF NOT EXISTS categories (
        id          TEXT PRIMARY KEY,
        name        TEXT NOT NULL,
        parent      TEXT,
        subcategories TEXT          -- pipe-separated
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS brands (
        id           TEXT PRIMARY KEY,
        name         TEXT NOT NULL,
        origin       TEXT,
        specialty    TEXT,
        founded_year INT,
        price_tier   TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ingredients (
        id                   TEXT PRIMARY KEY,
        name                 TEXT NOT NULL,
        inci_name            TEXT,
        concerns_addressed   TEXT,   -- pipe-separated
        benefits             TEXT,   -- pipe-separated
        skin_types           TEXT,   -- pipe-separated
        hair_types           TEXT,   -- pipe-separated
        safe_for_pregnancy   BOOLEAN,
        comedogenic_rating   INT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS concerns (
        id          TEXT PRIMARY KEY,
        name        TEXT NOT NULL,
        category    TEXT,
        description TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS benefits (
        id       TEXT PRIMARY KEY,
        name     TEXT NOT NULL,
        category TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS skin_types (
        id                       TEXT PRIMARY KEY,
        name                     TEXT NOT NULL,
        description              TEXT,
        recommended_ingredients  TEXT   -- pipe-separated
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS hair_types (
        id                       TEXT PRIMARY KEY,
        name                     TEXT NOT NULL,
        description              TEXT,
        texture                  TEXT,
        recommended_ingredients  TEXT   -- pipe-separated
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
        id                   TEXT PRIMARY KEY,
        name                 TEXT NOT NULL,
        brand                TEXT,
        category             TEXT,
        subcategory          TEXT,
        description          TEXT,
        key_ingredients      TEXT,   -- pipe-separated
        full_ingredients     TEXT,
        benefits             TEXT,   -- pipe-separated
        concerns_targeted    TEXT,   -- pipe-separated
        skin_types           TEXT,   -- pipe-separated
        hair_types           TEXT,   -- pipe-separated
        price_inr            NUMERIC,
        rating               NUMERIC,
        review_count         INT,
        stock_status         TEXT,
        size_ml              INT,
        usage_instructions   TEXT,
        frequency            TEXT,
        tags                 TEXT,   -- pipe-separated
        related_product_ids  TEXT,   -- pipe-separated
        embedding_text       TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS faqs (
        id             TEXT PRIMARY KEY,
        category       TEXT,
        question       TEXT NOT NULL,
        answer         TEXT NOT NULL,
        tags           TEXT,         -- pipe-separated
        embedding_text TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS reviews (
        id                  TEXT PRIMARY KEY,
        product_id          TEXT REFERENCES products(id),
        product_name        TEXT,
        brand               TEXT,
        user_id             TEXT,
        user_name           TEXT,
        rating              INT,
        title               TEXT,
        review_text         TEXT,
        sentiment           TEXT,
        verified_purchase   BOOLEAN,
        helpful_votes       INT,
        concerns_mentioned  TEXT,   -- pipe-separated
        skin_type_mentioned TEXT,
        date                DATE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS conversations (
        id               TEXT PRIMARY KEY,
        intent           TEXT,
        user_message     TEXT,
        assistant_response TEXT,
        sentiment        TEXT,
        has_escalation   BOOLEAN,
        entities_mentioned TEXT,    -- pipe-separated / JSON string
        session_id       TEXT,      -- chatbot session identifier
        created_at       TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS product_relationships (
        id               TEXT PRIMARY KEY,
        source_product_id TEXT,
        target_product_id TEXT,
        relationship_type TEXT,
        score            NUMERIC
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS graph_nodes (
        id         TEXT PRIMARY KEY,
        label      TEXT,
        type       TEXT,
        properties JSONB
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS graph_edges (
        id           TEXT PRIMARY KEY,
        source_id    TEXT,
        source_label TEXT,
        source_type  TEXT,
        relationship TEXT,
        target_id    TEXT,
        target_label TEXT,
        target_type  TEXT,
        weight       NUMERIC,
        properties   JSONB
    )
    """,
]

DROP_ORDER: list[str] = [
    "graph_edges", "graph_nodes", "product_relationships",
    "conversations", "reviews", "faqs", "products",
    "hair_types", "skin_types", "benefits", "concerns",
    "ingredients", "brands", "categories",
]


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _pipe(value: Any) -> str:
    """Serialise a list to a pipe-separated string."""
    if isinstance(value, list):
        return "|".join(str(x) for x in value)
    if value is None:
        return ""
    return str(value)


def _load(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        print(f"  [skip] {path.name} not found")
        return []
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _execute_many(cur, sql: str, rows: list[tuple]) -> int:
    """Batch insert rows; return count inserted."""
    if not rows:
        return 0
    from psycopg2.extras import execute_batch
    execute_batch(cur, sql, rows, page_size=500)
    return len(rows)


# ─────────────────────────────────────────────────────────────────────────────
# LOADERS
# ─────────────────────────────────────────────────────────────────────────────

def load_master_data(cur) -> None:
    print("  Loading master reference data…")

    # categories
    cats = _load(RAW_DIR / "categories.json")
    rows = [(c["id"], c["name"], c.get("parent"), _pipe(c.get("subcategories", []))) for c in cats]
    n = _execute_many(cur, "INSERT INTO categories VALUES (%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    categories  : {n}")

    # brands
    brands = _load(RAW_DIR / "brands.json")
    rows = [(b["id"], b["name"], b.get("origin"), b.get("specialty"), b.get("founded_year"), b.get("price_tier")) for b in brands]
    n = _execute_many(cur, "INSERT INTO brands VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    brands      : {n}")

    # ingredients
    ings = _load(RAW_DIR / "ingredients.json")
    rows = [
        (
            i["id"], i["name"], i.get("inci_name"),
            _pipe(i.get("concerns_addressed", [])), _pipe(i.get("benefits", [])),
            _pipe(i.get("skin_types", [])), _pipe(i.get("hair_types", [])),
            i.get("safe_for_pregnancy"), i.get("comedogenic_rating"),
        )
        for i in ings
    ]
    n = _execute_many(cur, "INSERT INTO ingredients VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    ingredients : {n}")

    # concerns
    concerns = _load(RAW_DIR / "concerns.json")
    rows = [(c["id"], c["name"], c.get("category"), c.get("description")) for c in concerns]
    n = _execute_many(cur, "INSERT INTO concerns VALUES (%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    concerns    : {n}")

    # benefits
    bens = _load(RAW_DIR / "benefits.json")
    rows = [(b["id"], b["name"], b.get("category")) for b in bens]
    n = _execute_many(cur, "INSERT INTO benefits VALUES (%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    benefits    : {n}")

    # skin_types
    stypes = _load(RAW_DIR / "skin_types.json")
    rows = [(s["id"], s["name"], s.get("description"), _pipe(s.get("recommended_ingredients", []))) for s in stypes]
    n = _execute_many(cur, "INSERT INTO skin_types VALUES (%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    skin_types  : {n}")

    # hair_types
    htypes = _load(RAW_DIR / "hair_types.json")
    rows = [(h["id"], h["name"], h.get("description"), h.get("texture"), _pipe(h.get("recommended_ingredients", []))) for h in htypes]
    n = _execute_many(cur, "INSERT INTO hair_types VALUES (%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    hair_types  : {n}")


def load_products(cur) -> None:
    print("  Loading products…")
    prods = _load(RAW_DIR / "products.json")
    rows = [
        (
            p["id"], p["name"], p.get("brand"), p.get("category"), p.get("subcategory"),
            p.get("description"), _pipe(p.get("key_ingredients", [])),
            _pipe(p.get("full_ingredients_list", [])),
            _pipe(p.get("benefits", [])), _pipe(p.get("concerns_targeted", [])),
            _pipe(p.get("skin_types", [])), _pipe(p.get("hair_types", [])),
            p.get("price_inr"), p.get("rating"), p.get("review_count"),
            p.get("stock_status"), p.get("size_ml"),
            p.get("usage_instructions"), p.get("frequency"),
            _pipe(p.get("tags", [])), _pipe(p.get("related_product_ids", [])),
            p.get("embedding_text"),
        )
        for p in prods
    ]
    sql = """
        INSERT INTO products VALUES
          (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (id) DO NOTHING
    """
    n = _execute_many(cur, sql, rows)
    print(f"    products    : {n}")


def load_faqs(cur) -> None:
    print("  Loading FAQs…")
    faqs = _load(RAW_DIR / "faqs.json")
    rows = [(f["id"], f["category"], f["question"], f["answer"], _pipe(f.get("tags", [])), f.get("embedding_text")) for f in faqs]
    n = _execute_many(cur, "INSERT INTO faqs VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    faqs        : {n}")


def load_reviews(cur) -> None:
    print("  Loading reviews…")
    revs = _load(RAW_DIR / "reviews.json")
    rows = [
        (
            r["id"], r["product_id"], r.get("product_name"), r.get("brand"),
            r.get("user_id"), r.get("user_name"), r.get("rating"),
            r.get("title"), r.get("review_text"), r.get("sentiment"),
            r.get("verified_purchase"), r.get("helpful_votes"),
            _pipe(r.get("concerns_mentioned", [])),
            r.get("skin_type_mentioned"), r.get("date"),
        )
        for r in revs
    ]
    sql = "INSERT INTO reviews VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING"
    n = _execute_many(cur, sql, rows)
    print(f"    reviews     : {n}")


def load_conversations(cur) -> None:
    print("  Loading conversations…")
    convs = _load(RAW_DIR / "conversations.json")
    rows = []
    for c in convs:
        entities = c.get("entities_mentioned", c.get("entities", []))
        rows.append((
            c["id"],
            c.get("intent", c.get("primary_intent", "")),
            c.get("user_message", ""),
            c.get("assistant_response", c.get("bot_response", "")),
            c.get("sentiment", ""),
            bool(c.get("has_escalation", c.get("escalation_required", False))),
            _pipe(entities) if isinstance(entities, list) else str(entities),
            c.get("created_at", c.get("timestamp", "")),
        ))
    n = _execute_many(cur, "INSERT INTO conversations VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    conversations: {n}")


def load_product_relationships(cur) -> None:
    print("  Loading product relationships…")
    rels = _load(RAW_DIR / "product_relationships.json")
    rows = []
    for r in rels:
        # handle two possible schemas from generate_products.py
        rid = r.get("id", r.get("relationship_id", ""))
        src = r.get("source_product_id", r.get("product_id", r.get("source_id", "")))
        tgt = r.get("target_product_id", r.get("recommended_product_id", r.get("target_id", "")))
        rtype = r.get("relationship_type", r.get("type", ""))
        score = r.get("score", r.get("similarity_score", 1.0))
        rows.append((rid, src, tgt, rtype, score))
    n = _execute_many(cur, "INSERT INTO product_relationships VALUES (%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    product_rels: {n}")


def load_graph(cur) -> None:
    print("  Loading graph nodes and edges…")
    nodes = _load(GRAPH_DIR / "graph_nodes.json")
    rows = [(nd["id"], nd.get("label", nd.get("name", "")), nd.get("type"), json.dumps(nd.get("properties", {}))) for nd in nodes]
    n = _execute_many(cur, "INSERT INTO graph_nodes VALUES (%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    graph_nodes : {n}")

    edges = _load(GRAPH_DIR / "graph_edges.json")
    rows = [
        (
            e["id"], e["source_id"], e.get("source_label"), e.get("source_type"),
            e["relationship"], e["target_id"], e.get("target_label"), e.get("target_type"),
            e.get("weight", 1.0), json.dumps(e.get("properties", {})),
        )
        for e in edges
    ]
    n = _execute_many(cur, "INSERT INTO graph_edges VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING", rows)
    print(f"    graph_edges : {n}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main(reset: bool = False) -> None:
    print("=== Loading data into PostgreSQL ===\n")

    try:
        import psycopg2
        from psycopg2.extras import execute_batch  # noqa — imported to verify install
    except ImportError:
        print("ERROR: psycopg2 not installed. Run: pip install psycopg2-binary")
        sys.exit(1)

    conn = psycopg2.connect(CONN_STRING)
    conn.autocommit = False

    try:
        with conn.cursor() as cur:
            if reset:
                print("Dropping existing tables…")
                for table in DROP_ORDER:
                    cur.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
                print("  Done.\n")

            print("Creating tables…")
            for ddl in DDL:
                cur.execute(ddl)
            print("  Done.\n")

            load_master_data(cur)
            load_products(cur)
            load_faqs(cur)
            load_reviews(cur)
            load_conversations(cur)
            load_product_relationships(cur)
            load_graph(cur)

        conn.commit()
        print("\n=== Done — all data committed to PostgreSQL ===")

    except Exception as exc:
        conn.rollback()
        print(f"\nERROR: {exc}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load datasets into PostgreSQL")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop and recreate all tables before loading",
    )
    args = parser.parse_args()
    main(reset=args.reset)
