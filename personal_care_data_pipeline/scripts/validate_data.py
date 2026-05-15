"""
validate_data.py
────────────────
Validates all generated datasets for:
  1. Count assertions (min expected records)
  2. Required fields on every record
  3. No broken cross-references (product_id in reviews, node ids in edges, etc.)
  4. Value-range checks (rating 1–5, price > 0, etc.)
  5. Semantic consistency spot-checks

Run after the full pipeline to confirm data integrity before loading into
PostgreSQL or ChromaDB.

Exit code 0 = all checks passed.
Exit code 1 = one or more checks failed.
"""

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import (
    DATA_COUNTS,
    EMBED_DIR,
    GRAPH_DIR,
    RAW_DIR,
)

# ─────────────────────────────────────────────────────────────────────────────
# UTILITIES
# ─────────────────────────────────────────────────────────────────────────────

_errors: list[str] = []
_warnings: list[str] = []
_passed: int = 0


def _ok(msg: str) -> None:
    global _passed
    _passed += 1
    print(f"  ✓  {msg}")


def _fail(msg: str) -> None:
    _errors.append(msg)
    print(f"  ✗  {msg}")


def _warn(msg: str) -> None:
    _warnings.append(msg)
    print(f"  ⚠  {msg}")


def _load(path: Path) -> list[dict[str, Any]] | None:
    """Load a JSON file; return None and register a failure if missing."""
    if not path.exists():
        _fail(f"File not found: {path.relative_to(path.parent.parent.parent)}")
        return None
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _load_jsonl(path: Path) -> list[dict[str, Any]] | None:
    if not path.exists():
        _fail(f"File not found: {path.relative_to(path.parent.parent.parent)}")
        return None
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def _check_count(label: str, data: list, minimum: int) -> None:
    if len(data) >= minimum:
        _ok(f"{label}: {len(data)} records (min {minimum})")
    else:
        _fail(f"{label}: only {len(data)} records — expected at least {minimum}")


def _check_required_fields(label: str, data: list[dict], fields: list[str]) -> None:
    missing_any = False
    for i, record in enumerate(data):
        missing = [f for f in fields if f not in record or record[f] in (None, "", [])]
        if missing:
            _fail(f"{label}[{i}] id={record.get('id', '?')} — missing fields: {missing}")
            missing_any = True
            if i > 5:  # cap error spam
                _fail(f"  ... (further {label} field errors suppressed)")
                break
    if not missing_any:
        _ok(f"{label}: all required fields present in {len(data)} records")


def _ids(data: list[dict]) -> set[str]:
    return {r["id"] for r in data if "id" in r}


# ─────────────────────────────────────────────────────────────────────────────
# INDIVIDUAL CHECKS
# ─────────────────────────────────────────────────────────────────────────────

def check_master_data() -> None:
    print("\n── Master data ──────────────────────────────────────────────────────")
    for name, minimum in [
        ("categories", 5),
        ("brands", 15),
        ("ingredients", 25),
        ("concerns", 30),
        ("benefits", 20),
        ("skin_types", 5),
        ("hair_types", 8),
    ]:
        data = _load(RAW_DIR / f"{name}.json")
        if data is None:
            continue
        _check_count(name, data, minimum)
        _check_required_fields(name, data, ["id", "name"])


def check_products() -> dict[str, set[str]]:
    """Return {product_ids, ingredient_ids_in_products} for cross-checks."""
    print("\n── Products ─────────────────────────────────────────────────────────")
    result: dict[str, set[str]] = {"product_ids": set(), "ingredient_ids": set()}

    data = _load(RAW_DIR / "products.json")
    if data is None:
        return result

    _check_count("products", data, DATA_COUNTS["products"])
    _check_required_fields(
        "products",
        data,
        ["id", "name", "brand", "category", "price_inr", "rating", "embedding_text"],
    )
    result["product_ids"] = _ids(data)

    # ── Value range checks ────────────────────────────────────────────────────
    price_errors = [r["id"] for r in data if not isinstance(r.get("price_inr"), (int, float)) or r["price_inr"] <= 0]
    if price_errors:
        _fail(f"products: {len(price_errors)} records with invalid price_inr: {price_errors[:5]}")
    else:
        _ok("products: all price_inr values > 0")

    rating_errors = [r["id"] for r in data if not isinstance(r.get("rating"), (int, float)) or not (1 <= r["rating"] <= 5)]
    if rating_errors:
        _fail(f"products: {len(rating_errors)} records with rating outside 1–5: {rating_errors[:5]}")
    else:
        _ok("products: all ratings in range 1–5")

    # ── Semantic spot-check: sunscreen has SPF in name/description ────────────
    sunscreens = [r for r in data if "sunscreen" in (r.get("subcategory", "") + r.get("name", "")).lower()]
    spf_ok = all(
        "spf" in r.get("name", "").lower()
        or "spf" in r.get("description", "").lower()
        or "zinc oxide" in " ".join(r.get("key_ingredients", [])).lower()
        or "titanium dioxide" in " ".join(r.get("key_ingredients", [])).lower()
        for r in sunscreens
    )
    if sunscreens:
        if spf_ok:
            _ok(f"products: {len(sunscreens)} sunscreens all contain SPF/zinc/titanium reference")
        else:
            _warn(f"products: some sunscreen products may be missing SPF/mineral reference")

    return result


def check_faqs() -> None:
    print("\n── FAQs ─────────────────────────────────────────────────────────────")
    data = _load(RAW_DIR / "faqs.json")
    if data is None:
        return

    _check_count("faqs", data, DATA_COUNTS["faqs"])
    _check_required_fields("faqs", data, ["id", "category", "question", "answer", "embedding_text"])

    # ── Category coverage ─────────────────────────────────────────────────────
    expected_cats = {
        "ingredient_education", "product_usage", "routines",
        "safety", "skin_concerns", "hair_concerns", "product_recommendations",
    }
    found_cats = {r["category"] for r in data}
    missing_cats = expected_cats - found_cats
    if missing_cats:
        _fail(f"faqs: missing categories: {missing_cats}")
    else:
        _ok(f"faqs: all {len(expected_cats)} required categories present")


def check_reviews(product_ids: set[str]) -> None:
    print("\n── Reviews ──────────────────────────────────────────────────────────")
    data = _load(RAW_DIR / "reviews.json")
    if data is None:
        return

    min_reviews = len(product_ids) * DATA_COUNTS["reviews_per_product"] if product_ids else 500
    _check_count("reviews", data, min_reviews)
    _check_required_fields("reviews", data, ["id", "product_id", "rating", "review_text", "sentiment"])

    # ── Referential integrity: all product_ids exist ──────────────────────────
    if product_ids:
        orphan_ids = [r["id"] for r in data if r.get("product_id") not in product_ids]
        if orphan_ids:
            _fail(f"reviews: {len(orphan_ids)} reviews reference non-existent product_ids: {orphan_ids[:5]}")
        else:
            _ok("reviews: all product_ids reference valid products")

    # ── Rating range ─────────────────────────────────────────────────────────
    bad_ratings = [r["id"] for r in data if not isinstance(r.get("rating"), (int, float)) or not (1 <= r["rating"] <= 5)]
    if bad_ratings:
        _fail(f"reviews: {len(bad_ratings)} records with rating outside 1–5: {bad_ratings[:5]}")
    else:
        _ok("reviews: all ratings in range 1–5")

    # ── Sentiment consistent with rating ──────────────────────────────────────
    mismatches = [
        r["id"] for r in data
        if (r.get("rating", 3) >= 4 and r.get("sentiment") == "negative")
        or (r.get("rating", 3) <= 2 and r.get("sentiment") == "positive")
    ]
    if mismatches:
        _warn(f"reviews: {len(mismatches)} records with sentiment/rating mismatch (may be intentional)")
    else:
        _ok("reviews: sentiment consistent with rating across all records")


def check_conversations() -> None:
    print("\n── Conversations ────────────────────────────────────────────────────")
    data = _load(RAW_DIR / "conversations.json")
    if data is None:
        return

    _check_count("conversations", data, DATA_COUNTS["conversations"])

    # Conversations may be a list of conversation objects (each with turns)
    # OR a flat list of turn records — detect format
    if data and isinstance(data[0], dict):
        required = ["id"] if "id" in data[0] else []
        if required:
            _check_required_fields("conversations", data, required)

    # ── Escalation field presence ─────────────────────────────────────────────
    has_escalation_key = all("has_escalation" in r or "escalation_required" in r for r in data[:20])
    if has_escalation_key:
        _ok("conversations: escalation flag present")
    else:
        _warn("conversations: escalation flag missing from some records")

    # ── Intent diversity ──────────────────────────────────────────────────────
    intents = {r.get("intent", r.get("primary_intent", "")) for r in data}
    intents.discard("")
    if len(intents) >= 5:
        _ok(f"conversations: {len(intents)} distinct intents found")
    else:
        _warn(f"conversations: only {len(intents)} distinct intents — expected at least 5")


def check_graph(product_ids: set[str]) -> None:
    print("\n── Graph ────────────────────────────────────────────────────────────")
    nodes = _load(GRAPH_DIR / "graph_nodes.json")
    edges = _load(GRAPH_DIR / "graph_edges.json")

    if nodes is None or edges is None:
        return

    _check_count("graph_nodes", nodes, 400)
    _check_count("graph_edges", edges, 3000)

    _check_required_fields("graph_nodes", nodes, ["id", "type"])
    _check_required_fields("graph_edges", edges, ["source_id", "relationship", "target_id"])

    # ── Referential integrity: edge endpoints exist in nodes ─────────────────
    node_ids = _ids(nodes)
    broken_sources = [e for e in edges if e.get("source_id") not in node_ids]
    broken_targets = [e for e in edges if e.get("target_id") not in node_ids]

    if broken_sources:
        _fail(f"graph_edges: {len(broken_sources)} edges with unknown source_id: "
              f"{[e['source_id'] for e in broken_sources[:3]]}")
    else:
        _ok("graph_edges: all source_ids exist in graph_nodes")

    if broken_targets:
        _fail(f"graph_edges: {len(broken_targets)} edges with unknown target_id: "
              f"{[e['target_id'] for e in broken_targets[:3]]}")
    else:
        _ok("graph_edges: all target_ids exist in graph_nodes")

    # ── Relationship diversity ────────────────────────────────────────────────
    rel_types = {e["relationship"] for e in edges}
    if len(rel_types) >= 5:
        _ok(f"graph_edges: {len(rel_types)} distinct relationship types")
    else:
        _warn(f"graph_edges: only {len(rel_types)} relationship types — expected at least 5")


def check_embeddings() -> None:
    print("\n── Embeddings input ─────────────────────────────────────────────────")
    for fname, minimum in [
        ("products_chunks.jsonl", 400),
        ("ingredient_knowledge_chunks.jsonl", 20),
        ("concern_guides_chunks.jsonl", 20),
        ("routines_chunks.jsonl", 30),
        ("all_chunks.jsonl", 500),
    ]:
        data = _load_jsonl(EMBED_DIR / fname)
        if data is None:
            continue
        _check_count(fname, data, minimum)
        _check_required_fields(fname, data[:5], ["id", "text", "metadata"])

    # faqs_chunks is optional — just warn if empty
    faqs_chunks = _load_jsonl(EMBED_DIR / "faqs_chunks.jsonl")
    if faqs_chunks is not None:
        if len(faqs_chunks) == 0:
            _warn("faqs_chunks.jsonl is empty — re-run generate_embeddings_input.py after generating FAQs")
        else:
            _ok(f"faqs_chunks.jsonl: {len(faqs_chunks)} chunks")


def check_product_relationships(product_ids: set[str]) -> None:
    print("\n── Product relationships ────────────────────────────────────────────")
    data = _load(RAW_DIR / "product_relationships.json")
    if data is None:
        return

    _check_count("product_relationships", data, 100)

    if product_ids:
        orphans = [
            r for r in data
            if r.get("product_id") not in product_ids
            and r.get("source_id") not in product_ids
        ]
        if orphans:
            _warn(f"product_relationships: {len(orphans)} records reference unknown products")
        else:
            _ok("product_relationships: all product references are valid")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> int:
    print("=" * 60)
    print("  PERSONAL CARE DATA PIPELINE — VALIDATION")
    print("=" * 60)

    check_master_data()
    refs = check_products()
    product_ids = refs.get("product_ids", set())

    check_faqs()
    check_reviews(product_ids)
    check_conversations()
    check_graph(product_ids)
    check_embeddings()
    check_product_relationships(product_ids)

    # ── Summary ───────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print(f"  PASSED  : {_passed}")
    print(f"  WARNINGS: {len(_warnings)}")
    print(f"  FAILED  : {len(_errors)}")
    print("=" * 60)

    if _warnings:
        print("\nWarnings:")
        for w in _warnings:
            print(f"  ⚠  {w}")

    if _errors:
        print("\nFailures:")
        for e in _errors:
            print(f"  ✗  {e}")
        print("\nValidation FAILED. Fix the issues above before loading data.")
        return 1

    print("\nAll checks passed. Data is ready to load.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
