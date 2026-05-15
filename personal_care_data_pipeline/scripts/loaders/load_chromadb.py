"""
load_chromadb.py
────────────────
Loads all chunked documents from data/embeddings/*.jsonl into ChromaDB
collections using the sentence-transformers model for local embeddings.

Collections created:
  - products         (from products_chunks.jsonl)
  - faqs             (from faqs_chunks.jsonl)
  - ingredients      (from ingredient_knowledge_chunks.jsonl)
  - concerns         (from concern_guides_chunks.jsonl)
  - routines         (from routines_chunks.jsonl)

Prerequisites:
  pip install chromadb sentence-transformers

Usage:
  python scripts/loaders/load_chromadb.py
  python scripts/loaders/load_chromadb.py --reset   # drop and recreate all collections
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from config.settings import EMBED_DIR

# ── Batch size for ChromaDB upserts ───────────────────────────────────────────
BATCH_SIZE: int = 100

# ── Collection definitions: (collection_name, jsonl_filename) ─────────────────
COLLECTIONS: list[tuple[str, str]] = [
    ("products",    "products_chunks.jsonl"),
    ("faqs",        "faqs_chunks.jsonl"),
    ("ingredients", "ingredient_knowledge_chunks.jsonl"),
    ("concerns",    "concern_guides_chunks.jsonl"),
    ("routines",    "routines_chunks.jsonl"),
]


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    """Read a JSONL file and return a list of records."""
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
    """ChromaDB metadata values must be str/int/float/bool — flatten lists."""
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
    """Yield successive chunks of *size* from *items*."""
    for i in range(0, len(items), size):
        yield items[i : i + size]


def load_collection(
    client,
    collection_name: str,
    records: list[dict[str, Any]],
    ef,  # embedding function
    reset: bool = False,
) -> None:
    """Upsert *records* into a ChromaDB collection."""
    if not records:
        print(f"  [{collection_name}] no records — skipping")
        return

    if reset:
        try:
            client.delete_collection(collection_name)
            print(f"  [{collection_name}] dropped existing collection")
        except Exception:
            pass

    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )

    total = 0
    for chunk in _batch(records, BATCH_SIZE):
        ids = [r["id"] for r in chunk]
        documents = [r["text"] for r in chunk]
        metadatas = [_flatten_metadata(r.get("metadata", {})) for r in chunk]

        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )
        total += len(chunk)

    print(f"  [{collection_name}] upserted {total} chunks")


def main(reset: bool = False) -> None:
    print("=== Loading data into ChromaDB ===\n")

    try:
        import chromadb
        from chromadb.utils import embedding_functions
    except ImportError:
        print("ERROR: chromadb not installed. Run: pip install chromadb sentence-transformers")
        sys.exit(1)

    # ── Initialise persistent ChromaDB client ─────────────────────────────────
    db_path = Path(__file__).resolve().parent.parent.parent / "data" / "chromadb"
    db_path.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(db_path))
    print(f"ChromaDB path: {db_path}\n")

    # ── Embedding function (local, no API key needed) ─────────────────────────
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    total_chunks = 0
    for collection_name, filename in COLLECTIONS:
        records = _load_jsonl(EMBED_DIR / filename)
        load_collection(client, collection_name, records, ef, reset=reset)
        total_chunks += len(records)

    print(f"\n=== Done — {total_chunks} total chunks loaded into ChromaDB ===")
    print(f"Database stored at: {db_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load chunks into ChromaDB")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop and recreate all collections before loading",
    )
    args = parser.parse_args()
    main(reset=args.reset)
