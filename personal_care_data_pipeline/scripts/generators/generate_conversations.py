"""
generate_conversations.py
Generate 2000 synthetic chatbot conversations for a personal care chatbot.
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

from config.settings import ESCALATION_KEYWORDS, ESCALATION_PHONE, RAW_DIR, SEED

faker = Faker("en_IN")
random.seed(SEED)

# ---------------------------------------------------------------------------
# Domain constants
# ---------------------------------------------------------------------------

BRANDS: list[str] = [
    "Minimalist",
    "The Ordinary",
    "Dot & Key",
    "Mamaearth",
    "Plum",
    "WOW Skin Science",
    "Biotique",
    "Himalaya",
    "Beardo",
    "Man Matters",
    "Bombay Shaving Company",
    "Cetaphil",
    "Neutrogena",
]

INGREDIENTS: list[str] = [
    "Niacinamide",
    "Vitamin C",
    "Retinol",
    "Hyaluronic Acid",
    "Salicylic Acid",
    "Ceramides",
    "Peptides",
    "Caffeine",
    "AHA",
    "BHA",
    "Glycolic Acid",
    "Biotin",
    "Keratin",
    "Argan Oil",
]

CONCERNS: list[str] = [
    "acne",
    "pores",
    "pigmentation",
    "dark circles",
    "hair fall",
    "dandruff",
    "dry skin",
    "oily skin",
    "frizz",
    "aging",
    "wrinkles",
]

SKIN_TYPES: list[str] = [
    "oily skin",
    "dry skin",
    "combination skin",
    "sensitive skin",
    "normal skin",
    "acne-prone skin",
]

HAIR_TYPES: list[str] = [
    "oily hair",
    "dry hair",
    "frizzy hair",
    "damaged hair",
    "colour-treated hair",
    "thin hair",
    "thick hair",
]

PRICE_RANGES: list[str] = [
    "under 300",
    "under 500",
    "under 1000",
    "between 500 and 1000",
    "budget-friendly",
]

LANGUAGE_STYLES: list[str] = ["formal", "casual", "slang", "short", "detailed"]

SENTIMENTS: list[str] = ["positive", "negative", "neutral", "frustrated"]

INTENT_COUNTS: dict[str, int] = {
    "product_search": 280,
    "recommendation": 300,
    "ingredient_query": 250,
    "comparison": 200,
    "routine_help": 200,
    "educational_query": 200,
    "escalation": 200,
    "general_query": 170,
    "product_usage": 200,
}

# ---------------------------------------------------------------------------
# Product catalogue (fictional but realistic)
# ---------------------------------------------------------------------------

PRODUCTS: dict[str, list[dict[str, Any]]] = {
    "serum": [
        {"name": "Minimalist 10% Niacinamide Serum", "brand": "Minimalist", "price": 349, "ingredient": "Niacinamide"},
        {"name": "The Ordinary Niacinamide 10% + Zinc 1%", "brand": "The Ordinary", "price": 590, "ingredient": "Niacinamide"},
        {"name": "Minimalist 20% Vitamin C Serum", "brand": "Minimalist", "price": 399, "ingredient": "Vitamin C"},
        {"name": "Plum 15% Vitamin C Serum", "brand": "Plum", "price": 695, "ingredient": "Vitamin C"},
        {"name": "Dot & Key Vitamin C + E Brightening Serum", "brand": "Dot & Key", "price": 795, "ingredient": "Vitamin C"},
        {"name": "Minimalist 0.3% Retinol Serum", "brand": "Minimalist", "price": 449, "ingredient": "Retinol"},
        {"name": "The Ordinary Retinol 0.5%", "brand": "The Ordinary", "price": 620, "ingredient": "Retinol"},
        {"name": "Mamaearth Hyaluronic Acid Serum", "brand": "Mamaearth", "price": 499, "ingredient": "Hyaluronic Acid"},
        {"name": "WOW Skin Science Hyaluronic Acid Serum", "brand": "WOW Skin Science", "price": 449, "ingredient": "Hyaluronic Acid"},
        {"name": "The Ordinary Hyaluronic Acid 2%", "brand": "The Ordinary", "price": 590, "ingredient": "Hyaluronic Acid"},
        {"name": "Minimalist 2% Salicylic Acid Serum", "brand": "Minimalist", "price": 299, "ingredient": "Salicylic Acid"},
        {"name": "Plum 1% Salicylic Acid Serum", "brand": "Plum", "price": 545, "ingredient": "Salicylic Acid"},
        {"name": "Dot & Key Caffeine Under-Eye Serum", "brand": "Dot & Key", "price": 595, "ingredient": "Caffeine"},
        {"name": "The Ordinary Caffeine Solution 5%", "brand": "The Ordinary", "price": 590, "ingredient": "Caffeine"},
        {"name": "Minimalist Peptide Moisturising Serum", "brand": "Minimalist", "price": 499, "ingredient": "Peptides"},
    ],
    "moisturiser": [
        {"name": "Cetaphil Moisturising Lotion", "brand": "Cetaphil", "price": 399, "ingredient": "Ceramides"},
        {"name": "Neutrogena Hydro Boost Water Gel", "brand": "Neutrogena", "price": 699, "ingredient": "Hyaluronic Acid"},
        {"name": "Plum Hello Aloe Calming Day Gel", "brand": "Plum", "price": 425, "ingredient": "Hyaluronic Acid"},
        {"name": "Mamaearth Oil-Free Moisturiser", "brand": "Mamaearth", "price": 349, "ingredient": "Niacinamide"},
        {"name": "Dot & Key Ceramide & Oat Barrier Repair Moisturiser", "brand": "Dot & Key", "price": 749, "ingredient": "Ceramides"},
        {"name": "Minimalist 10% Ceramide Moisturiser", "brand": "Minimalist", "price": 449, "ingredient": "Ceramides"},
        {"name": "WOW Skin Science Aloe Vera Gel", "brand": "WOW Skin Science", "price": 299, "ingredient": "Hyaluronic Acid"},
        {"name": "Himalaya Nourishing Skin Cream", "brand": "Himalaya", "price": 185, "ingredient": "Ceramides"},
    ],
    "sunscreen": [
        {"name": "Minimalist SPF 50 PA++++ Sunscreen", "brand": "Minimalist", "price": 349, "ingredient": "Niacinamide"},
        {"name": "Neutrogena Ultra Sheer SPF 50 Sunscreen", "brand": "Neutrogena", "price": 549, "ingredient": "Vitamin C"},
        {"name": "Dot & Key Waterlight Gel Sunscreen SPF 50", "brand": "Dot & Key", "price": 595, "ingredient": "Hyaluronic Acid"},
        {"name": "Plum Shield Me Up SPF 40 Sunscreen", "brand": "Plum", "price": 445, "ingredient": "Vitamin C"},
        {"name": "Mamaearth Ultra Light SPF 50 Sunscreen", "brand": "Mamaearth", "price": 399, "ingredient": "Vitamin C"},
        {"name": "WOW Skin Science SPF 50 Sunscreen Cream", "brand": "WOW Skin Science", "price": 349, "ingredient": "Ceramides"},
    ],
    "face_wash": [
        {"name": "Cetaphil Gentle Skin Cleanser", "brand": "Cetaphil", "price": 325, "ingredient": "Ceramides"},
        {"name": "Minimalist 0.3% Salicylic Acid Face Wash", "brand": "Minimalist", "price": 249, "ingredient": "Salicylic Acid"},
        {"name": "Plum Green Tea Pore Cleansing Face Wash", "brand": "Plum", "price": 345, "ingredient": "Salicylic Acid"},
        {"name": "Mamaearth Oil Control Face Wash", "brand": "Mamaearth", "price": 299, "ingredient": "Salicylic Acid"},
        {"name": "Himalaya Purifying Neem Face Wash", "brand": "Himalaya", "price": 165, "ingredient": "Salicylic Acid"},
        {"name": "Neutrogena Oil-Free Acne Wash", "brand": "Neutrogena", "price": 499, "ingredient": "Salicylic Acid"},
        {"name": "WOW Skin Science Apple Cider Vinegar Face Wash", "brand": "WOW Skin Science", "price": 299, "ingredient": "AHA"},
        {"name": "Dot & Key Glow Revealing Face Wash", "brand": "Dot & Key", "price": 395, "ingredient": "Glycolic Acid"},
    ],
    "shampoo": [
        {"name": "WOW Skin Science Apple Cider Vinegar Shampoo", "brand": "WOW Skin Science", "price": 349, "ingredient": "Biotin"},
        {"name": "Mamaearth Onion Shampoo for Hair Fall", "brand": "Mamaearth", "price": 349, "ingredient": "Biotin"},
        {"name": "Biotique Bio Kelp Protein Shampoo", "brand": "Biotique", "price": 199, "ingredient": "Keratin"},
        {"name": "Plum Root Rescue Shampoo", "brand": "Plum", "price": 445, "ingredient": "Biotin"},
        {"name": "Beardo Hair Fall Control Shampoo", "brand": "Beardo", "price": 395, "ingredient": "Biotin"},
        {"name": "Man Matters Anti-Dandruff Shampoo", "brand": "Man Matters", "price": 449, "ingredient": "Salicylic Acid"},
        {"name": "Himalaya Anti-Dandruff Shampoo", "brand": "Himalaya", "price": 175, "ingredient": "Salicylic Acid"},
        {"name": "Neutrogena T/Gel Therapeutic Shampoo", "brand": "Neutrogena", "price": 699, "ingredient": "Salicylic Acid"},
    ],
    "conditioner": [
        {"name": "WOW Skin Science Apple Cider Vinegar Conditioner", "brand": "WOW Skin Science", "price": 349, "ingredient": "Argan Oil"},
        {"name": "Mamaearth Onion Conditioner", "brand": "Mamaearth", "price": 349, "ingredient": "Argan Oil"},
        {"name": "Plum Root Rescue Conditioner", "brand": "Plum", "price": 445, "ingredient": "Keratin"},
        {"name": "Biotique Bio Green Apple Fresh Daily Purifying Conditioner", "brand": "Biotique", "price": 225, "ingredient": "Keratin"},
        {"name": "Beardo Argan Oil Conditioner", "brand": "Beardo", "price": 395, "ingredient": "Argan Oil"},
    ],
    "toner": [
        {"name": "Minimalist 7% Glycolic Acid Toner", "brand": "Minimalist", "price": 349, "ingredient": "Glycolic Acid"},
        {"name": "The Ordinary Glycolic Acid 7% Toning Solution", "brand": "The Ordinary", "price": 590, "ingredient": "Glycolic Acid"},
        {"name": "Plum 3% AHA BHA Exfoliating Toner", "brand": "Plum", "price": 495, "ingredient": "AHA"},
        {"name": "Dot & Key Exfoliating AHA BHA Toner", "brand": "Dot & Key", "price": 595, "ingredient": "BHA"},
        {"name": "Mamaearth Skin Illuminate Toner", "brand": "Mamaearth", "price": 299, "ingredient": "Vitamin C"},
    ],
    "face_oil": [
        {"name": "The Ordinary 100% Organic Cold-Pressed Rosehip Oil", "brand": "The Ordinary", "price": 690, "ingredient": "Vitamin C"},
        {"name": "Dot & Key Barrier Repair Face Oil", "brand": "Dot & Key", "price": 895, "ingredient": "Ceramides"},
        {"name": "WOW Skin Science Argan Hair Oil", "brand": "WOW Skin Science", "price": 449, "ingredient": "Argan Oil"},
    ],
    "hair_mask": [
        {"name": "Mamaearth Argan Hair Mask", "brand": "Mamaearth", "price": 399, "ingredient": "Argan Oil"},
        {"name": "WOW Skin Science Hair Mask", "brand": "WOW Skin Science", "price": 449, "ingredient": "Keratin"},
        {"name": "Plum Keratin Strengthening Hair Mask", "brand": "Plum", "price": 545, "ingredient": "Keratin"},
        {"name": "Beardo Activated Charcoal Hair Mask", "brand": "Beardo", "price": 395, "ingredient": "Biotin"},
    ],
    "scrub": [
        {"name": "Minimalist 10% Lactic Acid Body Lotion", "brand": "Minimalist", "price": 399, "ingredient": "AHA"},
        {"name": "Mamaearth Ubtan Face Scrub", "brand": "Mamaearth", "price": 299, "ingredient": "Glycolic Acid"},
        {"name": "Bombay Shaving Company Face Scrub", "brand": "Bombay Shaving Company", "price": 349, "ingredient": "Salicylic Acid"},
        {"name": "Plum Bright Years Cell-Renewing Serum", "brand": "Plum", "price": 895, "ingredient": "Peptides"},
    ],
}

ALL_PRODUCT_TYPES: list[str] = list(PRODUCTS.keys())

# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------


def _random_products(n: int = 2) -> list[str]:
    ptype = random.choice(ALL_PRODUCT_TYPES)
    pool = PRODUCTS[ptype]
    return [p["name"] for p in random.sample(pool, min(n, len(pool)))]


def _random_ingredients(n: int = 2) -> list[str]:
    return random.sample(INGREDIENTS, min(n, len(INGREDIENTS)))


def _random_concerns(n: int = 1) -> list[str]:
    return random.sample(CONCERNS, min(n, len(CONCERNS)))


def _random_brands(n: int = 1) -> list[str]:
    return random.sample(BRANDS, min(n, len(BRANDS)))


def _pick_product(ptype: str | None = None) -> dict[str, Any]:
    if ptype is None or ptype not in PRODUCTS:
        ptype = random.choice(ALL_PRODUCT_TYPES)
    return random.choice(PRODUCTS[ptype])


def _pick_products_of_type(ptype: str, n: int = 3) -> list[dict[str, Any]]:
    pool = PRODUCTS.get(ptype, [])
    return random.sample(pool, min(n, len(pool)))


def _rand_date() -> str:
    base = datetime(2024, 1, 1)
    offset = timedelta(
        days=random.randint(0, 499),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59),
    )
    return (base + offset).isoformat()


def _maybe_typo(word: str) -> str:
    """Occasionally return a common informal/typo variant."""
    typos = {
        "moisturizer": "moisturiser",
        "moisturiser": "moisturizer",
        "sunscreen": "suncream",
        "acne": "acne pimple",
        "pigmentation": "pigmentaion",
        "hyaluronic": "hyaluronic",
        "niacinamide": "niacinamide",
        "retinol": "retenol",
        "vitamin c": "vit c",
        "hair fall": "hairfall",
        "dandruff": "dandruf",
    }
    return typos.get(word.lower(), word)


def _indian_prefix() -> str:
    prefixes = [
        "kindly tell me ",
        "please suggest ",
        "can you please tell me ",
        "bhai ",
        "yaar ",
        "sir ",
        "please help me, ",
        "",
        "",
        "",
    ]
    return random.choice(prefixes)


def _price_suffix() -> str:
    suffixes = [
        f" under {random.choice([300, 500, 800, 1000])} rupees",
        " in budget",
        " that is affordable",
        "",
        "",
        "",
    ]
    return random.choice(suffixes)


def _style_variants(base: str, style: str) -> str:
    """Apply light transformations to simulate language style variation."""
    if style == "short":
        # truncate to key phrase
        return base.split(",")[0].rstrip("?").strip() + "?"
    if style == "slang":
        base = base.replace("I am", "im").replace("I have", "i hv").replace("please", "plz").replace("what is", "wats").replace("should I", "shud i")
        return base
    if style == "formal":
        base = base.replace("i ", "I ").replace("i'm", "I am").replace("i've", "I have")
        if not base[0].isupper():
            base = base[0].upper() + base[1:]
        return base
    if style == "detailed":
        expansions = [
            " I would appreciate a detailed explanation.",
            " Please provide as much information as possible.",
            " Kindly elaborate on this for better understanding.",
            " Any guidance would be very helpful.",
        ]
        return base + random.choice(expansions)
    return base  # casual — no change


# ---------------------------------------------------------------------------
# Message + response generators per intent
# ---------------------------------------------------------------------------


def _gen_product_search(style: str) -> tuple[str, str, dict[str, Any]]:
    ptype = random.choice(ALL_PRODUCT_TYPES)
    pool = PRODUCTS[ptype]
    concern = random.choice(CONCERNS)
    skin = random.choice(SKIN_TYPES)
    ingredient = random.choice(INGREDIENTS)
    brand = random.choice(BRANDS)
    price_sfx = _price_suffix()
    prefix = _indian_prefix()

    templates = [
        f"show me {ingredient.lower()} {ptype.replace('_', ' ')}s{price_sfx}",
        f"best {ptype.replace('_', ' ')} for {concern}{price_sfx}",
        f"do you have {brand} {ptype.replace('_', ' ')}?",
        f"{prefix}looking for a {ptype.replace('_', ' ')} for {skin}",
        f"I'm looking for a {ptype.replace('_', ' ')} that has {ingredient.lower()} and doesn't cause {concern}",
        f"good {ptype.replace('_', ' ')} for {concern}{price_sfx}?",
        f"koi acha {ptype.replace('_', ' ')} suggest karo for {skin}",
        f"which {ptype.replace('_', ' ')} is good for {concern} and {skin}?",
        f"I want a {ptype.replace('_', ' ')} with {ingredient.lower()} for {skin}",
        f"best {ingredient.lower()} {ptype.replace('_', ' ')} available?",
    ]
    user_msg = _style_variants(random.choice(templates), style)

    picked = random.sample(pool, min(3, len(pool)))
    recs = "\n".join(
        [f"  {i+1}. {p['name']} — ₹{p['price']} | Key ingredient: {p['ingredient']}" for i, p in enumerate(picked)]
    )
    response = (
        f"Here are some great {ptype.replace('_', ' ')} options for you:\n{recs}\n"
        f"All are suitable for {skin} and help with {concern}. "
        f"Would you like more details on any of these?"
    )

    entities = {
        "products": [p["name"] for p in picked],
        "ingredients": [p["ingredient"] for p in picked],
        "concerns": [concern],
        "brands": list({p["brand"] for p in picked}),
    }
    return user_msg, response, entities


def _gen_recommendation(style: str) -> tuple[str, str, dict[str, Any]]:
    concern = random.choice(CONCERNS)
    skin = random.choice(SKIN_TYPES)
    hair = random.choice(HAIR_TYPES)
    ingredient = random.choice(INGREDIENTS)
    price_sfx = _price_suffix()
    prefix = _indian_prefix()

    templates = [
        f"I have {skin}, what should I use?",
        f"{prefix}suggest me a complete skincare routine for {skin}",
        f"my {_maybe_typo('hair fall')} is very bad, which shampoo should i use?",
        f"i want to start using {ingredient.lower()}, what should i buy?",
        f"best products for {concern}{price_sfx}?",
        f"I have {skin} and {concern}, please recommend something",
        f"{prefix}which serum is best for {concern}?",
        f"i have been struggling with {concern} for months, what do you suggest?",
        f"I'm a beginner, suggest me a simple routine for {skin}",
        f"my skin has {concern} and also {random.choice(CONCERNS)}, what to do?",
        f"i have {hair} and lots of {_maybe_typo('dandruff')}, suggest something",
        f"best anti-ageing products for 30s{price_sfx}?",
        f"i want glowing skin, what products should i use?",
        f"{prefix}what is the best product for dark circles under eyes?",
        f"good hair oil for {hair}?",
    ]
    user_msg = _style_variants(random.choice(templates), style)

    ptype1 = random.choice(["serum", "moisturiser", "face_wash"])
    ptype2 = random.choice(["sunscreen", "toner"])
    p1 = _pick_product(ptype1)
    p2 = _pick_product(ptype2)

    response = (
        f"Based on your concern ({concern}) and skin type ({skin}), here's my recommendation:\n"
        f"1. {p1['name']} — ₹{p1['price']}: Contains {p1['ingredient']} which is excellent for {concern}.\n"
        f"2. {p2['name']} — ₹{p2['price']}: Great for daily use on {skin}.\n"
        f"Start with the basics and introduce one product at a time to see how your skin responds. "
        f"Would you like a full routine suggestion?"
    )

    entities = {
        "products": [p1["name"], p2["name"]],
        "ingredients": [p1["ingredient"], p2["ingredient"]],
        "concerns": [concern],
        "brands": list({p1["brand"], p2["brand"]}),
    }
    return user_msg, response, entities


def _gen_ingredient_query(style: str) -> tuple[str, str, dict[str, Any]]:
    ingr = random.choice(INGREDIENTS)
    ingr2 = random.choice([i for i in INGREDIENTS if i != ingr])
    concern = random.choice(CONCERNS)
    skin = random.choice(SKIN_TYPES)
    prefix = _indian_prefix()

    templates = [
        f"what does {ingr.lower()} do?",
        f"is {ingr.lower()} good for {concern}?",
        f"can i mix {ingr.lower()} and {ingr2.lower()}?",
        f"what percentage {ingr.lower()} should i use?",
        f"is {ingr.lower()} good for {skin}?",
        f"{prefix}explain {ingr.lower()} benefits",
        f"should i use {ingr.lower()} in morning or night?",
        f"what is {ingr.lower()} used for in skincare?",
        f"does {ingr.lower()} cause any side effects?",
        f"how long does {ingr.lower()} take to show results?",
        f"can beginners use {ingr.lower()}?",
        f"is {ingr.lower()} safe for {skin}?",
        f"{ingr.lower()} vs {ingr2.lower()} which is better for {concern}?",
        f"what is the use of {ingr.lower()} in hair care?",
        f"i hv {concern}, should i use {ingr.lower()}?",
    ]
    user_msg = _style_variants(random.choice(templates), style)

    ingr_info: dict[str, str] = {
        "Niacinamide": (
            "Niacinamide (Vitamin B3) is a multitasking ingredient that helps reduce pores, "
            "control sebum, fade pigmentation, and strengthen the skin barrier. "
            "It's well-tolerated by most skin types, including sensitive skin. "
            "Concentrations of 5–10% are most effective."
        ),
        "Vitamin C": (
            "Vitamin C is a powerful antioxidant that brightens the skin, fades dark spots, "
            "and stimulates collagen production. It's best used in the morning under sunscreen. "
            "Start with a lower concentration (10%) if you have sensitive skin."
        ),
        "Retinol": (
            "Retinol is a derivative of Vitamin A that accelerates cell turnover, reduces fine lines, "
            "and improves skin texture. Always use it at night and follow up with SPF in the morning. "
            "Begin with a low concentration (0.1–0.3%) 2–3 times per week."
        ),
        "Hyaluronic Acid": (
            "Hyaluronic Acid is a humectant that draws moisture into the skin, keeping it plump and hydrated. "
            "It works on all skin types, including oily skin. Apply on damp skin and seal with a moisturiser."
        ),
        "Salicylic Acid": (
            "Salicylic Acid is a BHA (Beta Hydroxy Acid) that penetrates pores to dissolve excess oil and dead cells. "
            "It's ideal for acne-prone and oily skin. Use 1–2% concentrations and avoid overuse to prevent dryness."
        ),
        "Ceramides": (
            "Ceramides are lipids naturally found in the skin that maintain the moisture barrier. "
            "They help prevent water loss and protect against environmental damage. "
            "Ideal for dry, sensitive, or compromised skin."
        ),
        "Peptides": (
            "Peptides are short chains of amino acids that signal the skin to produce more collagen. "
            "They help firm the skin, reduce wrinkles, and improve elasticity. "
            "Gentle enough for all skin types and suitable for daily use."
        ),
        "Caffeine": (
            "Caffeine is an antioxidant that constricts blood vessels and reduces puffiness. "
            "It's commonly used in eye creams to address dark circles and under-eye bags. "
            "Regular use can visibly improve the under-eye area over 4–6 weeks."
        ),
        "AHA": (
            "AHAs (Alpha Hydroxy Acids) like glycolic and lactic acid exfoliate the skin surface, "
            "improving texture, brightness, and fading pigmentation. "
            "Use at night and always follow with SPF as they increase sun sensitivity."
        ),
        "BHA": (
            "BHAs (Beta Hydroxy Acids), primarily Salicylic Acid, are oil-soluble and penetrate deep into pores. "
            "They are excellent for oily and acne-prone skin. Use 1–2% concentrations and avoid daily use initially."
        ),
        "Glycolic Acid": (
            "Glycolic Acid is the smallest AHA, which allows deep penetration for effective exfoliation. "
            "It improves skin texture, unclogs pores, and fades pigmentation. "
            "Start with lower concentrations (5–7%) and use only at night."
        ),
        "Biotin": (
            "Biotin (Vitamin B7) supports keratin production, the structural protein in hair. "
            "It helps reduce hair fall and promotes stronger, thicker hair. "
            "Both topical application and oral supplements are commonly used."
        ),
        "Keratin": (
            "Keratin is the primary structural protein that makes up hair. "
            "Keratin treatments smooth the hair cuticle, reducing frizz and improving shine. "
            "It's especially beneficial for chemically treated or heat-damaged hair."
        ),
        "Argan Oil": (
            "Argan Oil is rich in fatty acids and Vitamin E, making it an excellent moisturiser for both skin and hair. "
            "For hair, it tames frizz, adds shine, and protects against heat damage. "
            "A few drops go a long way — it's lightweight and non-greasy."
        ),
    }

    response = ingr_info.get(
        ingr,
        f"{ingr} is a popular skincare ingredient known for its benefits in addressing {concern}. "
        f"It is suitable for {skin} and is generally safe for daily use.",
    )

    entities = {
        "products": [],
        "ingredients": [ingr],
        "concerns": [concern],
        "brands": [],
    }
    return user_msg, response, entities


def _gen_comparison(style: str) -> tuple[str, str, dict[str, Any]]:
    ingr1 = random.choice(INGREDIENTS)
    ingr2 = random.choice([i for i in INGREDIENTS if i != ingr1])
    brand1 = random.choice(BRANDS)
    brand2 = random.choice([b for b in BRANDS if b != brand1])
    concern = random.choice(CONCERNS)
    skin = random.choice(SKIN_TYPES)

    templates = [
        f"which is better {ingr1.lower()} or {ingr2.lower()} for {concern}?",
        f"{brand1} vs {brand2} which brand is better?",
        f"difference between {ingr1} and {ingr2}?",
        f"sunscreen SPF 30 vs SPF 50 - which one should i use?",
        f"AHA vs BHA for {concern}?",
        f"should i use {ingr1.lower()} or {ingr2.lower()} for {skin}?",
        f"compare {brand1} and {brand2} serums",
        f"{ingr1} serum vs {ingr2} serum - which is more effective?",
        f"Mamaearth vs Minimalist which is more affordable?",
        f"chemical sunscreen vs physical sunscreen - pros and cons?",
        f"face wash vs face scrub for {concern} - which to use daily?",
        f"retinol vs retinoid - what is the difference?",
        f"niacinamide vs vitamin c - can i use both?",
        f"which works faster for {concern} - {ingr1.lower()} or {ingr2.lower()}?",
        f"oil-based vs water-based products - difference?",
    ]
    user_msg = _style_variants(random.choice(templates), style)

    response = (
        f"Great question! Here's a quick comparison of {ingr1} vs {ingr2}:\n\n"
        f"{ingr1}:\n"
        f"  - Best for: {random.choice(CONCERNS)}, {random.choice(CONCERNS)}\n"
        f"  - Skin type: {random.choice(SKIN_TYPES)}\n"
        f"  - When to use: {random.choice(['morning', 'night', 'morning and night'])}\n\n"
        f"{ingr2}:\n"
        f"  - Best for: {random.choice(CONCERNS)}, {random.choice(CONCERNS)}\n"
        f"  - Skin type: {random.choice(SKIN_TYPES)}\n"
        f"  - When to use: {random.choice(['morning', 'night', 'morning and night'])}\n\n"
        f"For {concern} and {skin}, {random.choice([ingr1, ingr2])} is generally the better choice. "
        f"Would you like product recommendations for either?"
    )

    entities = {
        "products": [],
        "ingredients": [ingr1, ingr2],
        "concerns": [concern],
        "brands": [brand1, brand2],
    }
    return user_msg, response, entities


def _gen_routine_help(style: str) -> tuple[str, str, dict[str, Any]]:
    skin = random.choice(SKIN_TYPES)
    concern = random.choice(CONCERNS)
    prefix = _indian_prefix()

    templates = [
        f"what is the correct order for applying skincare?",
        f"morning vs night routine difference?",
        f"can I use retinol in the morning?",
        f"how to layer serums?",
        f"{prefix}suggest a beginner skincare routine for {skin}",
        f"what should come first, serum or moisturiser?",
        f"how many products should I use in a routine?",
        f"do I need a toner? what does it do?",
        f"should I use vitamin c in morning or night?",
        f"i hv {skin}, help me build a simple routine",
        f"how to get rid of {concern} with a proper routine?",
        f"what is double cleansing? should I try it?",
        f"can I use AHA and BHA together?",
        f"hair care routine for {random.choice(HAIR_TYPES)}?",
        f"what is the 3-step skincare routine?",
    ]
    user_msg = _style_variants(random.choice(templates), style)

    response = (
        f"Here's a simple skincare routine for {skin}:\n\n"
        f"AM Routine:\n"
        f"  1. Gentle Face Wash — Cleanse away overnight oil\n"
        f"  2. Toner (optional) — Balance skin pH\n"
        f"  3. Vitamin C Serum — Antioxidant protection & brightening\n"
        f"  4. Moisturiser — Hydration\n"
        f"  5. Sunscreen SPF 50 — Non-negotiable!\n\n"
        f"PM Routine:\n"
        f"  1. Double Cleanse (Oil cleanser + Face wash) — Remove SPF and impurities\n"
        f"  2. Toner\n"
        f"  3. Treatment Serum (Niacinamide or Retinol)\n"
        f"  4. Eye Cream\n"
        f"  5. Moisturiser or Night Cream\n\n"
        f"For {concern}, focus on the treatment step. Would you like specific product recommendations?"
    )

    p = _pick_product("serum")
    entities = {
        "products": [p["name"]],
        "ingredients": ["Vitamin C", "Niacinamide", "Retinol"],
        "concerns": [concern],
        "brands": [p["brand"]],
    }
    return user_msg, response, entities


def _gen_educational_query(style: str) -> tuple[str, str, dict[str, Any]]:
    concern = random.choice(CONCERNS)
    skin = random.choice(SKIN_TYPES)
    ingr = random.choice(INGREDIENTS)
    prefix = _indian_prefix()

    topics = [
        ("what causes acne?", "Acne is caused by a combination of excess sebum, clogged pores, bacteria (P. acnes), and inflammation. Hormonal changes, diet, and stress can all trigger breakouts. A consistent routine with Salicylic Acid and Niacinamide helps manage it effectively."),
        ("how to reduce pigmentation naturally?", "Pigmentation is caused by excess melanin production due to sun damage, acne scars, or hormonal changes. Using Vitamin C, Niacinamide, and consistent sun protection (SPF 50) is the most effective approach. Chemical exfoliants like AHA/BHA help fade dark spots over time."),
        (f"what causes {concern}?", f"{concern.capitalize()} can be caused by several factors including genetics, lifestyle, environmental damage, and improper product use. A targeted skincare routine with the right active ingredients can help manage it over time."),
        ("is sunscreen important?", "Sunscreen is the single most important step in any skincare routine. It protects against UVA (ageing) and UVB (burning) rays. Use SPF 30 minimum, preferably SPF 50, every single day — even on cloudy days and indoors."),
        (f"{prefix}how does skin ageing work?", "Skin ageing is caused by intrinsic (genetics) and extrinsic factors (sun, pollution, lifestyle). Collagen production slows after 25, leading to fine lines and loss of elasticity. Retinol, Peptides, Vitamin C, and consistent SPF use are the gold standard anti-ageing ingredients."),
        ("what is skin barrier?", "The skin barrier (stratum corneum) is the outermost layer that protects against moisture loss and external irritants. A damaged barrier leads to dryness, sensitivity, and breakouts. Ceramides, Hyaluronic Acid, and Fatty Acids help repair it."),
        ("difference between UVA and UVB rays?", "UVA rays penetrate deep into the skin causing premature ageing and hyperpigmentation. UVB rays cause sunburn and surface damage. A broad-spectrum sunscreen (PA++++ + SPF 50) protects against both."),
        (f"how to manage {concern} in {skin}?", f"Managing {concern} in {skin} requires a combination of the right cleanser, treatment actives, and daily SPF. Consistency is key — most treatments take 4–8 weeks to show visible results. Avoid harsh scrubbing which can worsen {concern}."),
        ("how to hydrate oily skin?", "Oily skin still needs hydration. Use lightweight, oil-free moisturisers with Hyaluronic Acid or Niacinamide. Skipping moisturiser causes the skin to produce more oil to compensate."),
        ("what is double cleansing?", "Double cleansing involves first using an oil-based cleanser to remove sunscreen, makeup, and sebum, followed by a water-based cleanser to deep clean the skin. It's especially important when wearing SPF and should be done at night only."),
    ]

    topic, edu_response = random.choice(topics)
    user_msg = _style_variants(topic, style)

    p = _pick_product(random.choice(["serum", "moisturiser"]))
    entities = {
        "products": [p["name"]],
        "ingredients": [ingr],
        "concerns": [concern],
        "brands": [p["brand"]],
    }
    return user_msg, edu_response, entities


def _gen_escalation(style: str) -> tuple[str, str, dict[str, Any], str]:
    prefix = _indian_prefix()

    scenarios = [
        ("I want to return this product it gave me rashes", "allergic reaction / product return"),
        ("my order was delivered 5 days late and the product was damaged", "late and damaged delivery"),
        ("I was charged twice for my order, I need a refund immediately", "double charge / refund"),
        ("I applied a discount code but it didn't get applied at checkout", "discount code not applied"),
        (f"{prefix}I want to cancel my order immediately", "order cancellation"),
        ("the product I received is expired, this is completely unacceptable", "expired product received"),
        ("I have been waiting for my refund for 2 weeks now, nothing happened", "refund delay"),
        ("wrong product was delivered to me, I ordered serum but got face wash", "wrong product delivered"),
        ("the package arrived open and the product was spilled inside", "damaged packaging"),
        ("I never received my order and tracking shows delivered", "order not received"),
        (f"I am very frustrated, {prefix}please resolve my complaint about my order", "general complaint"),
        ("I want a replacement for the damaged product I received", "product replacement request"),
        ("my cashback was not credited after 30 days", "cashback not credited"),
        ("product quality is very bad, I want full refund", "product quality complaint / refund"),
        ("the offer price is not matching on website vs app", "pricing discrepancy complaint"),
    ]

    user_msg_raw, escalation_reason = random.choice(scenarios)
    user_msg = _style_variants(user_msg_raw, style)

    response = (
        f"I understand your concern. For immediate assistance with {escalation_reason.split('/')[0].strip()}, "
        f"please contact our customer support team at {ESCALATION_PHONE}. "
        f"Our team is available Monday–Friday, 9 AM–6 PM. "
        f"Please keep your order ID handy for faster resolution. "
        f"I sincerely apologise for the inconvenience caused."
    )

    entities: dict[str, Any] = {
        "products": [],
        "ingredients": [],
        "concerns": [],
        "brands": [],
    }
    return user_msg, response, entities, escalation_reason


def _gen_general_query(style: str) -> tuple[str, str, dict[str, Any]]:
    templates_responses = [
        ("hi", "Hello! Welcome to our personal care store. How can I help you today? I can assist you with product recommendations, skincare advice, ingredient queries, and more!"),
        ("hello, are you a bot?", "Hi there! Yes, I am your personal care assistant chatbot. I'm here to help you find the best products and skincare advice. What can I help you with today?"),
        ("what are your store working hours?", "Our online store is available 24/7! For customer support, our team is available Monday–Friday, 9 AM–6 PM IST. You can also reach us at " + ESCALATION_PHONE + "."),
        ("thank you so much!", "You're welcome! I'm happy to help. Feel free to reach out anytime for skincare or haircare advice. Have a great day!"),
        ("bye", "Goodbye! Take care of your skin! Feel free to come back anytime you need help. Have a wonderful day!"),
        ("what products do you sell?", "We offer a wide range of personal care products including serums, moisturisers, sunscreens, face washes, shampoos, conditioners, toners, and more from top brands like Minimalist, The Ordinary, Plum, Mamaearth, and others!"),
        ("do you offer free delivery?", "We offer free delivery on orders above ₹499. For orders below that, a nominal shipping fee is applied. We deliver across India within 3–7 business days."),
        ("is there any ongoing sale?", "We regularly run sales and promotions! Currently check the homepage for the latest offers. You can also sign up for our newsletter to get exclusive deals and early access to sales."),
        ("how do I track my order?", "You can track your order by logging into your account and visiting the 'My Orders' section. You'll also receive tracking updates via SMS and email after your order is dispatched."),
        ("can I get a recommendation?", "Of course! I'd love to help. Could you tell me your skin type (oily, dry, combination, sensitive) and your main skin concern (acne, pigmentation, dryness, ageing)? I'll suggest the best products for you!"),
        ("good morning!", "Good morning! Hope you're having a great day. How can I assist you with your skincare or haircare needs today?"),
        ("what is your return policy?", "We accept returns within 15 days of delivery for unused and sealed products. For products that caused a reaction, please contact our support team at " + ESCALATION_PHONE + " with photos for a faster resolution."),
    ]

    user_msg_raw, response = random.choice(templates_responses)
    user_msg = _style_variants(user_msg_raw, style)

    entities: dict[str, Any] = {
        "products": [],
        "ingredients": [],
        "concerns": [],
        "brands": [],
    }
    return user_msg, response, entities


def _gen_product_usage(style: str) -> tuple[str, str, dict[str, Any]]:
    ptype = random.choice(ALL_PRODUCT_TYPES)
    p = _pick_product(ptype)
    ingr = p["ingredient"]
    concern = random.choice(CONCERNS)
    prefix = _indian_prefix()

    templates = [
        f"how to use {p['name']}?",
        f"{prefix}what is the correct way to apply {ingr.lower()} serum?",
        f"how many times a day should I use {ptype.replace('_', ' ')}?",
        f"should I apply {ptype.replace('_', ' ')} before or after moisturiser?",
        f"can I use {ingr.lower()} twice a day?",
        f"what is the right amount of {ptype.replace('_', ' ')} to use?",
        f"how long should I leave {ingr.lower()} on my face?",
        f"can I mix {p['name']} with my regular moisturiser?",
        f"i just bought {p['name']}, how do i start using it?",
        f"how to apply sunscreen correctly?",
        f"should i use {ingr.lower()} on wet or dry skin?",
        f"{prefix}guide me on how to use retinol for the first time",
        f"how to use hair mask properly?",
        f"how to apply face oil - before or after moisturiser?",
        f"can i use {p['name']} around my eyes?",
    ]
    user_msg = _style_variants(random.choice(templates), style)

    usage_map: dict[str, str] = {
        "serum": (
            f"Here's how to use {p['name']} effectively:\n"
            f"1. Cleanse your face and pat dry\n"
            f"2. Apply a few drops to fingertips and gently press onto face and neck\n"
            f"3. Do not rub — pat gently for better absorption\n"
            f"4. Follow with moisturiser to lock in the benefits\n"
            f"5. Use AM/PM as directed — {ingr} serums are generally safe twice daily\n"
            f"Note: If you're new to {ingr}, start every other day and observe your skin's response."
        ),
        "moisturiser": (
            f"Using {p['name']} is simple:\n"
            f"1. Apply after serum, while skin is slightly damp\n"
            f"2. Use a pea-sized amount and spread evenly across face and neck\n"
            f"3. Use morning and night\n"
            f"4. In the morning, always follow with sunscreen\n"
            f"Tip: Don't skip moisturiser even on oily skin days — it helps balance sebum production."
        ),
        "sunscreen": (
            f"Applying sunscreen correctly is crucial:\n"
            f"1. Apply as the last step in your AM routine (after moisturiser)\n"
            f"2. Use a generous amount — about 1/4 teaspoon for the face\n"
            f"3. Apply 15–20 minutes before sun exposure\n"
            f"4. Reapply every 2–3 hours when outdoors\n"
            f"5. Don't skip on cloudy days or indoors — UV rays penetrate windows!"
        ),
        "face_wash": (
            f"Here's the right way to use {p['name']}:\n"
            f"1. Wet your face with lukewarm water\n"
            f"2. Take a small amount and lather gently in circular motions for 30–60 seconds\n"
            f"3. Rinse thoroughly with water\n"
            f"4. Pat dry (never rub) with a clean towel\n"
            f"5. Use twice daily — morning and night\n"
            f"Avoid hot water as it strips natural oils from the skin."
        ),
        "shampoo": (
            f"For best results with {p['name']}:\n"
            f"1. Wet hair thoroughly with lukewarm water\n"
            f"2. Apply a palm-sized amount and work into a lather from roots to mid-lengths\n"
            f"3. Massage the scalp gently for 2–3 minutes\n"
            f"4. Rinse thoroughly — product residue can cause buildup\n"
            f"5. Follow with a conditioner on the lengths and ends\n"
            f"Use 2–3 times per week for best results."
        ),
    }

    response = usage_map.get(
        ptype,
        (
            f"Here's how to use {p['name']} ({ingr}):\n"
            f"1. Apply a small amount to clean skin or hair\n"
            f"2. Gently massage in circular motions\n"
            f"3. Leave on for the recommended time or rinse off as directed\n"
            f"4. Use consistently for best results — most products show improvement in 4–8 weeks\n"
            f"If you experience any irritation, discontinue use and consult a dermatologist."
        ),
    )

    entities = {
        "products": [p["name"]],
        "ingredients": [ingr],
        "concerns": [concern],
        "brands": [p["brand"]],
    }
    return user_msg, response, entities


# ---------------------------------------------------------------------------
# Follow-up intent mapping
# ---------------------------------------------------------------------------

FOLLOWUP_MAP: dict[str, list[str | None]] = {
    "product_search": ["comparison", "recommendation", "product_usage", None],
    "recommendation": ["product_search", "routine_help", "ingredient_query", None],
    "ingredient_query": ["product_search", "comparison", None, None],
    "comparison": ["product_search", "recommendation", None],
    "routine_help": ["product_search", "ingredient_query", "educational_query", None],
    "educational_query": ["ingredient_query", "routine_help", None],
    "escalation": [None, None, "general_query"],
    "general_query": ["recommendation", "product_search", None, None],
    "product_usage": ["ingredient_query", "recommendation", None],
}


def _pick_follow_up(intent: str) -> str | None:
    return random.choice(FOLLOWUP_MAP.get(intent, [None]))


# ---------------------------------------------------------------------------
# Single conversation factory
# ---------------------------------------------------------------------------


def _build_conversation(intent: str) -> dict[str, Any]:
    style: str = random.choice(LANGUAGE_STYLES)

    user_message: str
    assistant_response: str
    entities: dict[str, Any]
    escalation_required: bool = False
    escalation_reason: str | None = None

    if intent == "product_search":
        user_message, assistant_response, entities = _gen_product_search(style)
        sentiment = random.choice(["positive", "neutral", "positive", "neutral"])
    elif intent == "recommendation":
        user_message, assistant_response, entities = _gen_recommendation(style)
        sentiment = random.choice(["positive", "neutral", "positive"])
    elif intent == "ingredient_query":
        user_message, assistant_response, entities = _gen_ingredient_query(style)
        sentiment = random.choice(["positive", "neutral", "neutral"])
    elif intent == "comparison":
        user_message, assistant_response, entities = _gen_comparison(style)
        sentiment = random.choice(["neutral", "positive", "neutral"])
    elif intent == "routine_help":
        user_message, assistant_response, entities = _gen_routine_help(style)
        sentiment = random.choice(["positive", "neutral", "positive"])
    elif intent == "educational_query":
        user_message, assistant_response, entities = _gen_educational_query(style)
        sentiment = random.choice(["neutral", "positive", "neutral"])
    elif intent == "escalation":
        user_message, assistant_response, entities, escalation_reason = _gen_escalation(style)
        escalation_required = True
        sentiment = random.choice(["frustrated", "negative", "frustrated"])
    elif intent == "general_query":
        user_message, assistant_response, entities = _gen_general_query(style)
        sentiment = random.choice(["positive", "neutral", "positive"])
    elif intent == "product_usage":
        user_message, assistant_response, entities = _gen_product_usage(style)
        sentiment = random.choice(["positive", "neutral", "positive"])
    else:
        raise ValueError(f"Unknown intent: {intent}")

    return {
        "id": str(uuid.uuid4()),
        "session_id": str(uuid.uuid4()),
        "user_id": str(uuid.uuid4()),
        "timestamp": _rand_date(),
        "intent": intent,
        "user_message": user_message,
        "assistant_response": assistant_response,
        "entities_mentioned": entities,
        "sentiment": sentiment,
        "escalation_required": escalation_required,
        "escalation_reason": escalation_reason,
        "language_style": style,
        "follow_up_intent": _pick_follow_up(intent),
    }


# ---------------------------------------------------------------------------
# Summary computation
# ---------------------------------------------------------------------------


def _build_summary(conversations: list[dict[str, Any]]) -> dict[str, Any]:
    intent_dist: dict[str, int] = {}
    sentiment_dist: dict[str, int] = {}
    escalation_count = 0

    for c in conversations:
        intent_dist[c["intent"]] = intent_dist.get(c["intent"], 0) + 1
        sentiment_dist[c["sentiment"]] = sentiment_dist.get(c["sentiment"], 0) + 1
        if c["escalation_required"]:
            escalation_count += 1

    return {
        "total_conversations": len(conversations),
        "intent_distribution": intent_dist,
        "sentiment_distribution": sentiment_dist,
        "escalation_count": escalation_count,
        "generated_at": datetime.utcnow().isoformat() + "Z",
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    print("Generating 2000 synthetic conversations ...")

    conversations: list[dict[str, Any]] = []

    # Build ordered list of intents to generate
    intent_sequence: list[str] = []
    for intent, count in INTENT_COUNTS.items():
        intent_sequence.extend([intent] * count)

    # Shuffle deterministically for variety in the output file
    random.shuffle(intent_sequence)

    for i, intent in enumerate(intent_sequence, start=1):
        conv = _build_conversation(intent)
        conversations.append(conv)
        if i % 200 == 0:
            print(f"  {i}/2000 conversations generated ...")

    print("All 2000 conversations generated. Saving files ...")

    # ── Save JSON ──────────────────────────────────────────────────────────────
    json_path: Path = RAW_DIR / "conversations.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(conversations, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {json_path}")

    # ── Save CSV (entities flattened to JSON string) ───────────────────────────
    csv_path: Path = RAW_DIR / "conversations.csv"
    csv_fields: list[str] = [
        "id",
        "session_id",
        "user_id",
        "timestamp",
        "intent",
        "user_message",
        "assistant_response",
        "entities_mentioned",
        "sentiment",
        "escalation_required",
        "escalation_reason",
        "language_style",
        "follow_up_intent",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for c in conversations:
            row = dict(c)
            row["entities_mentioned"] = json.dumps(c["entities_mentioned"], ensure_ascii=False)
            writer.writerow(row)
    print(f"  Saved: {csv_path}")

    # ── Save Summary ───────────────────────────────────────────────────────────
    summary = _build_summary(conversations)
    summary_path: Path = RAW_DIR / "conversations_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {summary_path}")

    print("\nSummary:")
    print(f"  Total conversations : {summary['total_conversations']}")
    print(f"  Escalations         : {summary['escalation_count']}")
    print("  Intent distribution :")
    for intent, cnt in sorted(summary["intent_distribution"].items()):
        print(f"    {intent:<20} {cnt}")
    print("  Sentiment distribution :")
    for sent, cnt in sorted(summary["sentiment_distribution"].items()):
        print(f"    {sent:<15} {cnt}")
    print("\nDone.")


if __name__ == "__main__":
    main()
