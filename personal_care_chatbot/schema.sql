-- schema.sql
-- Run this once against your hosted PostgreSQL to create all tables.
-- Usage:
--   psql $DATABASE_URL -f schema.sql
--   (Railway / Neon / Supabase all expose a DATABASE_URL)

CREATE TABLE IF NOT EXISTS categories (
    id            TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    parent        TEXT,
    subcategories TEXT
);

CREATE TABLE IF NOT EXISTS brands (
    id           TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    origin       TEXT,
    specialty    TEXT,
    founded_year INT,
    price_tier   TEXT
);

CREATE TABLE IF NOT EXISTS ingredients (
    id                   TEXT PRIMARY KEY,
    name                 TEXT NOT NULL,
    inci_name            TEXT,
    concerns_addressed   TEXT,
    benefits             TEXT,
    skin_types           TEXT,
    hair_types           TEXT,
    safe_for_pregnancy   BOOLEAN,
    comedogenic_rating   INT
);

CREATE TABLE IF NOT EXISTS concerns (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    category    TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS benefits (
    id       TEXT PRIMARY KEY,
    name     TEXT NOT NULL,
    category TEXT
);

CREATE TABLE IF NOT EXISTS skin_types (
    id                      TEXT PRIMARY KEY,
    name                    TEXT NOT NULL,
    description             TEXT,
    recommended_ingredients TEXT
);

CREATE TABLE IF NOT EXISTS hair_types (
    id                      TEXT PRIMARY KEY,
    name                    TEXT NOT NULL,
    description             TEXT,
    texture                 TEXT,
    recommended_ingredients TEXT
);

CREATE TABLE IF NOT EXISTS products (
    id                   TEXT PRIMARY KEY,
    name                 TEXT NOT NULL,
    brand                TEXT,
    category             TEXT,
    subcategory          TEXT,
    description          TEXT,
    key_ingredients      TEXT,
    full_ingredients     TEXT,
    benefits             TEXT,
    concerns_targeted    TEXT,
    skin_types           TEXT,
    hair_types           TEXT,
    price_inr            NUMERIC,
    rating               NUMERIC,
    review_count         INT,
    stock_status         TEXT,
    size_ml              INT,
    usage_instructions   TEXT,
    frequency            TEXT,
    tags                 TEXT,
    related_product_ids  TEXT,
    embedding_text       TEXT
);

CREATE TABLE IF NOT EXISTS faqs (
    id             TEXT PRIMARY KEY,
    category       TEXT,
    question       TEXT NOT NULL,
    answer         TEXT NOT NULL,
    tags           TEXT,
    embedding_text TEXT
);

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
    concerns_mentioned  TEXT,
    skin_type_mentioned TEXT,
    date                DATE
);

CREATE TABLE IF NOT EXISTS conversations (
    id                 TEXT PRIMARY KEY,
    intent             TEXT,
    user_message       TEXT,
    assistant_response TEXT,
    sentiment          TEXT,
    has_escalation     BOOLEAN,
    entities_mentioned TEXT,
    session_id         TEXT,
    created_at         TEXT
);

CREATE TABLE IF NOT EXISTS product_relationships (
    id                TEXT PRIMARY KEY,
    source_product_id TEXT,
    target_product_id TEXT,
    relationship_type TEXT,
    score             NUMERIC
);

CREATE TABLE IF NOT EXISTS graph_nodes (
    id         TEXT PRIMARY KEY,
    label      TEXT,
    type       TEXT,
    properties JSONB
);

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
);
