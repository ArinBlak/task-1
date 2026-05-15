"""
Central configuration for the personal care data pipeline.
All seeds, counts, paths, and domain constants live here.
"""
from pathlib import Path

# ── Reproducibility ────────────────────────────────────────────────────────────
SEED: int = 42

# ── Output counts ──────────────────────────────────────────────────────────────
DATA_COUNTS: dict = {
    "products": 260,
    "faqs": 300,
    "reviews_per_product": 4,
    "conversations": 2000,
    "routines": 40,
}

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).resolve().parent.parent
DATA_DIR  = BASE_DIR / "data"
RAW_DIR   = DATA_DIR / "raw"
PROC_DIR  = DATA_DIR / "processed"
EMBED_DIR = DATA_DIR / "embeddings"
GRAPH_DIR = DATA_DIR / "graph"
OUT_DIR   = BASE_DIR / "output"

for _p in (RAW_DIR, PROC_DIR, EMBED_DIR, GRAPH_DIR, OUT_DIR):
    _p.mkdir(parents=True, exist_ok=True)

# ── Escalation ─────────────────────────────────────────────────────────────────
ESCALATION_PHONE: str = "+91-9876543210"
ESCALATION_KEYWORDS: list[str] = [
    "refund", "cancel", "cancellation", "return", "replacement",
    "damaged", "wrong product", "not delivered", "overcharged",
    "discount", "offer", "coupon", "cashback", "complaint",
]

# ── Sentiment thresholds ───────────────────────────────────────────────────────
POSITIVE_RATING_MIN: float = 4.0
NEGATIVE_RATING_MAX: float = 2.5
