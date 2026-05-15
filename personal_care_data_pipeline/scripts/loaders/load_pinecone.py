"""
load_pinecone.py
────────────────
Loads all chunked documents into Pinecone using the index's integrated
embedding model (llama-text-embed-v2, 1024 dims — configured on the index).

Namespaces created inside the one-billion-ideas index:
  products   · faqs   · ingredients   · concerns   · routines

Prerequisites:
  pip install pinecone

Set credentials via env vars or .env:
  PINECONE_API_KEY=pcsk_...
  PINECONE_HOST=https://one-billion-ideas-...pinecone.io

Usage:
  python scripts/loaders/load_pinecone.py
  python scripts/loaders/load_pinecone.py --reset   # wipe namespaces first
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from config.settings import EMBED_DIR
from dotenv import load_dotenv

load_dotenv()

PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
PINECONE_HOST: str    = os.getenv("PINECONE_HOST", "")

BATCH_SIZE: int = 90   # stay safely under Pinecone's 96-record batch limit

NAMESPACES: list[tuple[str, str]] = [
    ("products",    "products_chunks.jsonl"),
    ("faqs",        "faqs_chunks.jsonl"),
    ("ingredients", "ingredient_knowledge_chunks.jsonl"),
    ("concerns",    "concern_guides_chunks.jsonl"),
    ("routines",    "routines_chunks.jsonl"),
]


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        print(f"  [skip] {path.name} not found")
        return []
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def _flatten_metadata(meta: dict[str, Any]) -> dict[str, Any]:
    """Pinecone metadata values must be str/int/float/bool — flatten lists/dicts."""
    flat: dict[str, Any] = {}
    for k, v in meta.items():
        if isinstance(v, list):
            flat[k] = "|".join(str(x) for x in v)
        elif isinstance(v, dict):
            flat[k] = json.dumps(v)
        elif v is None:
            flat[k] = ""
        else:
            flat[k] = v
    return flat


def _batch(items: list, size: int):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def load_namespace(index, namespace: str, records: list[dict[str, Any]], reset: bool = False) -> None:
    if not records:
        print(f"  [{namespace}] no records — skipping")
        return

    if reset:
        print(f"  [{namespace}] deleting existing vectors…")
        index.delete(delete_all=True, namespace=namespace)
        time.sleep(1)

    total = 0
    for chunk in _batch(records, BATCH_SIZE):
        pinecone_records = []
        for r in chunk:
            meta = _flatten_metadata(r.get("metadata", {}))
            record = {
                "_id":  r["id"],
                "text": r["text"],   # field mapped to embedding by the index
                **meta,
            }
            pinecone_records.append(record)

        index.upsert_records(namespace, pinecone_records)
        total += len(chunk)

    print(f"  [{namespace}] upserted {total} records")


def main(reset: bool = False) -> None:
    print("=== Loading data into Pinecone ===\n")

    if not PINECONE_API_KEY:
        print("ERROR: PINECONE_API_KEY not set. Copy .env.example → .env and fill it in.")
        sys.exit(1)
    if not PINECONE_HOST:
        print("ERROR: PINECONE_HOST not set.")
        sys.exit(1)

    try:
        from pinecone import Pinecone
    except ImportError:
        print("ERROR: pinecone not installed. Run: pip install pinecone")
        sys.exit(1)

    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(host=PINECONE_HOST)
    stats = index.describe_index_stats()
    print(f"Index ready | total vectors: {stats.get('total_vector_count', stats)}\n")

    total_chunks = 0
    for namespace, filename in NAMESPACES:
        records = _load_jsonl(EMBED_DIR / filename)
        load_namespace(index, namespace, records, reset=reset)
        total_chunks += len(records)

    print(f"\n=== Done — {total_chunks} total chunks loaded into Pinecone ===")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load chunks into Pinecone")
    parser.add_argument("--reset", action="store_true", help="Delete all vectors before loading")
    args = parser.parse_args()
    main(reset=args.reset)
