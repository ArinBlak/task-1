"""
generate_reviews.py
───────────────────
Generates realistic product reviews (4 per product → ~1040 reviews).

Each review includes:
  - id, product_id, product_name, brand
  - user_id, user_name
  - rating (1–5), title, review_text
  - sentiment (positive / neutral / negative)
  - verified_purchase, helpful_votes
  - concerns_mentioned, skin_type_mentioned
  - date

Outputs (written to RAW_DIR):
  reviews.json
  reviews.csv
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import csv
import json
import random
import uuid
from datetime import datetime, timedelta
from typing import Any

from faker import Faker

from config.settings import (
    DATA_COUNTS,
    NEGATIVE_RATING_MAX,
    POSITIVE_RATING_MIN,
    RAW_DIR,
    SEED,
)

random.seed(SEED)
fake = Faker("en_IN")
fake.seed_instance(SEED)

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _random_date(days_back: int = 730) -> str:
    """Return an ISO date string within the last *days_back* days."""
    delta = timedelta(days=random.randint(0, days_back))
    return (datetime.now() - delta).strftime("%Y-%m-%d")


# ─────────────────────────────────────────────────────────────────────────────
# REVIEW TEMPLATES  (rating_range, title_templates, body_templates)
# ─────────────────────────────────────────────────────────────────────────────

# Each entry: (min_rating, max_rating, titles[], bodies[])
_TEMPLATES: list[dict[str, Any]] = [
    # ── Very positive (5 stars) ──────────────────────────────────────────────
    {
        "rating_range": (5, 5),
        "titles": [
            "Absolutely love this product!",
            "Game changer for my skin",
            "Best purchase this year",
            "Exceeded all my expectations",
            "My holy grail product",
            "Visible results in just 2 weeks",
            "Worth every rupee",
            "Would repurchase forever",
            "Transformed my skincare routine",
            "Finally found what works for me",
        ],
        "bodies": [
            "I have been struggling with {concern} for years and this product has made a HUGE difference. My {skin_type} skin looks so much better. The {key_ingredient} really does what it claims. I use it every {frequency} and the results are incredible. Highly recommend to everyone!",
            "Honestly didn't expect much but wow — this {category} from {brand} is a total game-changer. No more {concern}. I've been using it for {weeks} weeks and my skin is genuinely glowing. Packaging is great too. 10/10 would buy again and again.",
            "After trying so many products for {concern}, this one actually works. My {skin_type} skin absorbs it beautifully and I've noticed real improvement in {weeks} weeks. The texture is perfect — not too heavy, not too light. {brand} has nailed this one.",
            "This is my third bottle. The {key_ingredient} formula is so effective for {concern}. I love that it's suitable for {skin_type} skin. No breakouts, no irritation. Just results. If you're on the fence, just buy it.",
            "Wow. I shared this with my mom and now she's also hooked. It's the perfect {category} for our Indian climate. Lightweight, absorbs fast, and works brilliantly for {concern}. The results after {weeks} weeks are genuinely noticeable in photos.",
        ],
    },
    # ── Positive (4 stars) ───────────────────────────────────────────────────
    {
        "rating_range": (4, 4),
        "titles": [
            "Really good product overall",
            "Works well, minor issues",
            "Good results, but pricey",
            "Effective for my skin type",
            "Happy with the purchase",
            "Does what it says",
            "Noticeable improvement",
            "Good but not perfect",
            "Solid product, recommend",
            "Pretty impressed",
        ],
        "bodies": [
            "This {category} is genuinely effective for {concern}. I've noticed improvement in about {weeks} weeks. My {skin_type} skin tolerates it well. The only reason I'm giving 4 stars is the price — it's a bit on the higher side. But results-wise, it does deliver.",
            "Good product overall. Works well for {concern} and my {skin_type} skin. The {key_ingredient} concentration seems right. I will say the packaging could be better — the pump sometimes dispenses too much. But the formula itself is 5 stars.",
            "I was recommended this by my dermatologist for {concern} and it's been helpful. Not a miracle product, but consistent use over {weeks} weeks has shown real improvement. {brand} is a reliable brand and this product lives up to their standard.",
            "Decent {category} for {concern}. Works best when used consistently. I've tried pricier options that didn't work as well. My {skin_type} skin has responded well. Minus one star only because the fragrance is slightly stronger than I'd prefer.",
            "Good product, does what it claims for {skin_type} skin dealing with {concern}. I noticed a difference in about {weeks} weeks. Would recommend to a friend. I just wish the packaging had a spatula or pump so I don't contaminate the product each time.",
        ],
    },
    # ── Neutral / mixed (3 stars) ────────────────────────────────────────────
    {
        "rating_range": (3, 3),
        "titles": [
            "Okay product, nothing extraordinary",
            "Average — expected more",
            "Decent but not for everyone",
            "Mixed feelings",
            "Works partly for me",
            "Some improvement, nothing dramatic",
            "Not bad, not great",
            "Moderate results",
            "Works but takes too long",
            "Passable product",
        ],
        "bodies": [
            "Tried this for {concern} for {weeks} weeks. Mild improvement but not as dramatic as the reviews suggested. My {skin_type} skin didn't react badly, which is good, but I expected more visible results for the price. It's okay if you're patient.",
            "The product is fine for {concern} — nothing more, nothing less. My {skin_type} skin tolerates it, but I've seen better results from other {category}s. The {key_ingredient} content doesn't seem as potent as claimed. Not repurchasing.",
            "Mixed experience. Some days it works great for {concern} and I like the texture. Other days my {skin_type} skin feels a bit dry afterward. Not sure if it's the weather or the product. Giving it one more month before deciding.",
            "It's an okay {category}. Does help a little with {concern} but the results are inconsistent. I've been using it for {weeks} weeks and would say there's maybe 20% improvement. For the price, I expected more. Might try a different formulation.",
            "Decent product. Works somewhat for {concern}. My {skin_type} skin hasn't reacted negatively, which counts for something. But there are cheaper options that give similar results. Would recommend only if you can find it on discount.",
        ],
    },
    # ── Negative (2 stars) ───────────────────────────────────────────────────
    {
        "rating_range": (2, 2),
        "titles": [
            "Disappointed with the results",
            "Didn't work for me",
            "Not worth the price",
            "Caused breakouts",
            "Mild irritation",
            "Below average",
            "Poor results",
            "Waste of money",
            "Didn't suit my skin",
            "Misleading claims",
        ],
        "bodies": [
            "I was hopeful about this for my {concern} but after {weeks} weeks, minimal to no improvement. My {skin_type} skin actually felt more irritated in the first week. I've now stopped using it. Not recommended for sensitive {skin_type} skin.",
            "Honestly disappointed. The {category} claims to target {concern} but I saw zero difference even after using diligently for {weeks} weeks. The texture is nice but what's the point if it doesn't deliver? Returning this.",
            "The {key_ingredient} must be at a very low concentration because this did nothing for my {concern}. My {skin_type} skin didn't react badly but it also didn't improve. Wasted money. There are better options available at lower prices.",
            "Caused mild breakouts on my {skin_type} skin after about 2 weeks. Not what I expected for a product marketed for {concern}. I stopped use and my skin cleared up. Check the ingredient list carefully if you're acne-prone.",
            "Not impressed. The product smells strongly of fragrance which irritated my {skin_type} skin. Gives minimal results for {concern}. The pump broke after a week. Brand needs to improve quality control. Will not buy again.",
        ],
    },
    # ── Very negative (1 star) ───────────────────────────────────────────────
    {
        "rating_range": (1, 1),
        "titles": [
            "Terrible — do not buy",
            "Completely useless",
            "Ruined my skin",
            "Allergic reaction",
            "Worst purchase ever",
            "Absolutely no results",
            "Do not waste your money",
            "Caused severe breakouts",
            "Fake product received",
            "Horrible experience",
        ],
        "bodies": [
            "This is the worst {category} I have ever used. Caused severe irritation and redness on my {skin_type} skin. Had to visit a dermatologist. Please check ingredients before buying if you have {concern} — this made everything worse. Avoid at all costs.",
            "Zero results after {weeks} weeks of faithful use. Not a single improvement in my {concern}. The product separated in the bottle. {brand} should be ashamed. Reporting to the seller for a refund.",
            "Got an allergic reaction within 3 days. My {skin_type} skin broke out in hives. The fragrance in this is overwhelming and clearly reactive. I have never had a reaction like this from any skincare product. Would give 0 stars if I could.",
            "Absolute waste of money. The consistency is watery and it just sits on top of my {skin_type} skin. No absorption, no results for {concern}. The packaging is attractive but that's all this product has going for it.",
            "I trusted the reviews and bought this for {concern}. Complete disappointment. My skin got worse. The {key_ingredient} listed prominently on the label seems to be present in trace amounts only. Will be filing a complaint.",
        ],
    },
]

# Weighted distribution: 5★ 35%, 4★ 35%, 3★ 15%, 2★ 10%, 1★ 5%
_RATING_WEIGHTS: list[tuple[int, float]] = [(5, 0.35), (4, 0.35), (3, 0.15), (2, 0.10), (1, 0.05)]

_CONCERNS: list[str] = [
    "acne", "dark spots", "oily skin", "dryness", "pigmentation", "hair fall",
    "dandruff", "frizz", "wrinkles", "fine lines", "large pores", "dark circles",
    "uneven skin tone", "dullness", "sensitive skin", "beard dryness",
]

_SKIN_TYPES: list[str] = [
    "oily", "dry", "combination", "sensitive", "normal", "acne-prone",
]

_FREQUENCIES: list[str] = [
    "morning", "evening", "morning and evening", "morning (AM)", "night",
]

_KEY_INGREDIENT_POOL: list[str] = [
    "Niacinamide", "Hyaluronic Acid", "Vitamin C", "Retinol", "Salicylic Acid",
    "Ceramides", "Peptides", "Argan Oil", "Biotin", "Keratin", "AHA/BHA blend",
    "CICA", "Caffeine", "Alpha Arbutin", "Azelaic Acid",
]


def _pick_template() -> dict[str, Any]:
    """Pick a template based on the weighted rating distribution."""
    stars = random.choices(
        [t["rating_range"][0] for t in _TEMPLATES],
        weights=[w for _, w in _RATING_WEIGHTS],
    )[0]
    for t in _TEMPLATES:
        if t["rating_range"][0] == stars:
            return t
    return _TEMPLATES[0]


def _fill_body(template: str, product: dict[str, Any]) -> str:
    """Substitute placeholders in the review body template."""
    concern = random.choice(
        product.get("concerns_targeted", [_CONCERNS[0]]) or [_CONCERNS[0]]
    )
    skin_type = random.choice(
        product.get("skin_types", [_SKIN_TYPES[0]]) or [_SKIN_TYPES[0]]
    )
    key_ingredients = product.get("key_ingredients", [])
    key_ingredient = (
        random.choice(key_ingredients) if key_ingredients else random.choice(_KEY_INGREDIENT_POOL)
    )
    category = product.get("subcategory", product.get("category", "product"))
    brand = product.get("brand", "the brand")
    weeks = random.randint(2, 12)
    frequency = random.choice(_FREQUENCIES)

    return template.format(
        concern=concern,
        skin_type=skin_type,
        key_ingredient=key_ingredient,
        category=category,
        brand=brand,
        weeks=weeks,
        frequency=frequency,
    )


def _make_sentiment(rating: int) -> str:
    if rating >= POSITIVE_RATING_MIN:
        return "positive"
    if rating <= NEGATIVE_RATING_MAX:
        return "negative"
    return "neutral"


# ─────────────────────────────────────────────────────────────────────────────
# GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

def generate_reviews(products: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Generate reviews for each product in *products*."""
    per_product = DATA_COUNTS["reviews_per_product"]
    reviews: list[dict[str, Any]] = []

    for product in products:
        product_id = product["id"]
        product_name = product.get("name", "Product")
        brand = product.get("brand", "Brand")

        for _ in range(per_product):
            tmpl = _pick_template()
            rating = random.randint(*tmpl["rating_range"])
            title = random.choice(tmpl["titles"])
            body_tmpl = random.choice(tmpl["bodies"])

            try:
                body = _fill_body(body_tmpl, product)
            except KeyError:
                body = body_tmpl

            concerns = product.get("concerns_targeted", [])
            skin_types = product.get("skin_types", [])

            review: dict[str, Any] = {
                "id": f"rev_{uuid.uuid4().hex[:10]}",
                "product_id": product_id,
                "product_name": product_name,
                "brand": brand,
                "user_id": f"user_{uuid.uuid4().hex[:8]}",
                "user_name": fake.first_name(),
                "rating": rating,
                "title": title,
                "review_text": body,
                "sentiment": _make_sentiment(rating),
                "verified_purchase": random.random() < 0.72,
                "helpful_votes": random.choices(
                    [0, random.randint(1, 5), random.randint(6, 50)],
                    weights=[0.4, 0.4, 0.2],
                )[0],
                "concerns_mentioned": random.sample(concerns, min(2, len(concerns))),
                "skin_type_mentioned": random.choice(skin_types) if skin_types else "",
                "date": _random_date(),
            }
            reviews.append(review)

    random.shuffle(reviews)
    return reviews


# ─────────────────────────────────────────────────────────────────────────────
# SERIALISATION
# ─────────────────────────────────────────────────────────────────────────────

def _save_json(data: list[dict[str, Any]], path: Path) -> None:
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def _save_csv(data: list[dict[str, Any]], path: Path) -> None:
    if not data:
        return
    flat: list[dict[str, Any]] = []
    for row in data:
        r: dict[str, Any] = {}
        for k, v in row.items():
            r[k] = "|".join(str(x) for x in v) if isinstance(v, list) else v
        flat.append(r)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(flat[0].keys()))
        writer.writeheader()
        writer.writerows(flat)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> list[dict[str, Any]]:
    """Load products and generate reviews."""
    print("=== Generating reviews ===")

    products_path = RAW_DIR / "products.json"
    if not products_path.exists():
        raise FileNotFoundError(
            "products.json not found — run generate_products.py first."
        )

    with products_path.open(encoding="utf-8") as fh:
        products: list[dict[str, Any]] = json.load(fh)

    print(f"  Loaded {len(products)} products")
    reviews = generate_reviews(products)

    _save_json(reviews, RAW_DIR / "reviews.json")
    _save_csv(reviews, RAW_DIR / "reviews.csv")

    # ── Summary ───────────────────────────────────────────────────────────────
    rating_dist: dict[int, int] = {}
    sentiment_dist: dict[str, int] = {}
    for r in reviews:
        rating_dist[r["rating"]] = rating_dist.get(r["rating"], 0) + 1
        sentiment_dist[r["sentiment"]] = sentiment_dist.get(r["sentiment"], 0) + 1

    print(f"\n  Total reviews   : {len(reviews)}")
    print(f"  Per product     : {DATA_COUNTS['reviews_per_product']}")
    print("\n  Rating distribution:")
    for star in sorted(rating_dist, reverse=True):
        bar = "█" * (rating_dist[star] // 10)
        print(f"    {star}★  {rating_dist[star]:>4}  {bar}")
    print("\n  Sentiment:")
    for s, c in sorted(sentiment_dist.items()):
        print(f"    {s:<10}: {c}")
    print("\n=== Done — reviews.json + reviews.csv written to data/raw/ ===")
    return reviews


if __name__ == "__main__":
    main()
