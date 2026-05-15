"""
generate_products.py
────────────────────
Generates 260 synthetic personal care products with strict semantic
consistency, product relationships, and ingredient relationships.

Outputs (written to RAW_DIR):
  products.json
  products.csv
  product_relationships.json
  ingredient_relationships.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import csv
import json
import random
import uuid
from typing import Any

from faker import Faker

from config.settings import RAW_DIR, SEED

# ── Reproducibility ────────────────────────────────────────────────────────────
random.seed(SEED)
fake = Faker("en_IN")
fake.seed_instance(SEED)

# ── Brand registry ─────────────────────────────────────────────────────────────
BRANDS: list[str] = [
    "Minimalist",
    "The Ordinary",
    "Dot & Key",
    "Mamaearth",
    "Plum",
    "WOW Skin Science",
    "Biotique",
    "Himalaya",
    "Forest Essentials",
    "Kama Ayurveda",
    "Beardo",
    "Man Matters",
    "Bombay Shaving Company",
    "Cetaphil",
    "Neutrogena",
    "Lakme",
    "Lotus Herbals",
    "Jovees",
    "MyGlamm",
    "SUGAR Cosmetics",
]

BEARD_BRANDS: list[str] = ["Beardo", "Man Matters", "Bombay Shaving Company"]

NATURAL_BRANDS: list[str] = [
    "Biotique", "Himalaya", "Forest Essentials",
    "Kama Ayurveda", "Mamaearth", "Jovees",
]

# ── Skin / hair types ──────────────────────────────────────────────────────────
ALL_SKIN_TYPES: list[str] = ["oily", "dry", "combination", "normal", "sensitive", "acne-prone"]
ALL_HAIR_TYPES: list[str] = ["straight", "wavy", "curly", "coily", "fine", "thick", "damaged", "color-treated"]

# ── Category → price range, size range ────────────────────────────────────────
CATEGORY_META: dict[str, dict[str, Any]] = {
    "Cleanser":      {"price": (149, 899),  "size": [50, 100, 150, 200]},
    "Moisturizer":   {"price": (199, 1499), "size": [50, 75, 100, 150]},
    "Serum":         {"price": (299, 2499), "size": [10, 20, 30, 50]},
    "Toner":         {"price": (199, 899),  "size": [100, 150, 200]},
    "Sunscreen":     {"price": (249, 1299), "size": [50, 75, 100]},
    "Shampoo":       {"price": (199, 799),  "size": [200, 300, 400]},
    "Conditioner":   {"price": (199, 799),  "size": [200, 300]},
    "Hair Oil":      {"price": (149, 999),  "size": [100, 150, 200]},
    "Hair Serum":    {"price": (199, 799),  "size": [50, 100]},
    "Beard Oil":     {"price": (299, 1299), "size": [30, 50]},
    "Face Mask":     {"price": (149, 999),  "size": [50, 75, 100]},
    "Body Lotion":   {"price": (199, 799),  "size": [200, 300, 400]},
    "Eye Cream":     {"price": (399, 2999), "size": [15, 20, 30]},
    "Face Scrub":    {"price": (199, 799),  "size": [50, 100, 150]},
    "Lip Care":      {"price": (149, 599),  "size": [4, 8, 12]},
    "Treatments/Spot": {"price": (199, 1299), "size": [10, 20, 30]},
}

# ─────────────────────────────────────────────────────────────────────────────
# Ingredient pools by semantic rule
# ─────────────────────────────────────────────────────────────────────────────

# Mandatory ingredients enforced by semantic rules
ACNE_CLEANSER_MUST: list[str] = ["Salicylic Acid", "Tea Tree Oil", "Niacinamide"]
DRY_MOISTURIZER_MUST: list[str] = ["Hyaluronic Acid", "Ceramides", "Shea Butter"]
SUNSCREEN_MUST: list[str] = ["Zinc Oxide", "Titanium Dioxide"]
ANTIAGING_SERUM_MUST: list[str] = ["Retinol", "Peptides", "Collagen", "Vitamin C"]
BRIGHTENING_MUST: list[str] = ["Vitamin C", "Niacinamide", "Alpha Arbutin", "Kojic Acid", "Tranexamic Acid"]
DANDRUFF_SHAMPOO_MUST: list[str] = ["Zinc Pyrithione", "Ketoconazole", "Tea Tree Oil"]
HAIRFALL_SHAMPOO_MUST: list[str] = ["Biotin", "Keratin", "Caffeine"]
HAIR_OIL_GROWTH_MUST: list[str] = ["Castor Oil", "Biotin", "Bhringraj", "Onion Oil"]
BEARD_OIL_MUST: list[str] = ["Argan Oil", "Jojoba Oil", "Sweet Almond Oil"]
EYE_CREAM_MUST: list[str] = ["Caffeine", "Peptides", "Retinol", "Hyaluronic Acid"]
FACE_SCRUB_MUST: list[str] = ["AHA", "BHA", "Sugar", "Walnut Shell"]
BODY_LOTION_DRY_MUST: list[str] = ["Shea Butter", "Glycerin", "Ceramides"]

# General filler ingredient pools
GENERAL_INGREDIENTS: list[str] = [
    "Aloe Vera", "Green Tea Extract", "Centella Asiatica", "Niacinamide",
    "Glycerin", "Panthenol", "Allantoin", "Squalane", "Jojoba Oil",
    "Rosehip Oil", "Argan Oil", "Vitamin E", "Ferulic Acid", "Lactic Acid",
    "Glycolic Acid", "Mandelic Acid", "Azelaic Acid", "Bakuchiol",
    "Licorice Root Extract", "Turmeric Extract", "Cucumber Extract",
    "Chamomile Extract", "Oat Extract", "Honey", "Milk Protein",
    "Rice Water", "Sea Buckthorn", "Moringa Oil", "Marula Oil",
    "Pomegranate Extract", "Resveratrol", "Coenzyme Q10", "Adenosine",
    "Sodium Hyaluronate", "Polyglutamic Acid", "Betaine", "Urea",
    "Salicylic Acid", "Benzoyl Peroxide", "Witch Hazel", "Rose Water",
    "Kojic Acid", "Alpha Arbutin", "Tranexamic Acid", "Vitamin C",
    "Retinol", "Peptides", "Ceramides", "Hyaluronic Acid", "Shea Butter",
    "Cocoa Butter", "Collagen", "Elastin", "Zinc PCA", "Copper Peptide",
    "Caffeine", "Epigallocatechin Gallate", "Biotin", "Keratin",
    "Castor Oil", "Onion Seed Oil", "Bhringraj Oil", "Amla Oil",
    "Coconut Oil", "Sesame Oil", "Almond Oil", "Olive Oil",
    "Zinc Pyrithione", "Ketoconazole", "Piroctone Olamine",
    "Titanium Dioxide", "Zinc Oxide", "Octinoxate", "Avobenzone",
]

INCI_MAP: dict[str, str] = {
    "Aloe Vera": "Aloe Barbadensis Leaf Juice",
    "Green Tea Extract": "Camellia Sinensis Leaf Extract",
    "Centella Asiatica": "Centella Asiatica Extract",
    "Niacinamide": "Niacinamide",
    "Glycerin": "Glycerin",
    "Panthenol": "Panthenol",
    "Allantoin": "Allantoin",
    "Squalane": "Squalane",
    "Jojoba Oil": "Simmondsia Chinensis Seed Oil",
    "Rosehip Oil": "Rosa Canina Fruit Oil",
    "Argan Oil": "Argania Spinosa Kernel Oil",
    "Vitamin E": "Tocopherol",
    "Ferulic Acid": "Ferulic Acid",
    "Lactic Acid": "Lactic Acid",
    "Glycolic Acid": "Glycolic Acid",
    "Mandelic Acid": "Mandelic Acid",
    "Azelaic Acid": "Azelaic Acid",
    "Bakuchiol": "Bakuchiol",
    "Licorice Root Extract": "Glycyrrhiza Glabra Root Extract",
    "Turmeric Extract": "Curcuma Longa Root Extract",
    "Cucumber Extract": "Cucumis Sativus Fruit Extract",
    "Chamomile Extract": "Anthemis Nobilis Flower Extract",
    "Oat Extract": "Avena Sativa Kernel Extract",
    "Honey": "Mel",
    "Milk Protein": "Hydrolyzed Milk Protein",
    "Rice Water": "Oryza Sativa Bran Water",
    "Sea Buckthorn": "Hippophae Rhamnoides Fruit Oil",
    "Moringa Oil": "Moringa Oleifera Seed Oil",
    "Marula Oil": "Sclerocarya Birrea Seed Oil",
    "Pomegranate Extract": "Punica Granatum Extract",
    "Resveratrol": "Resveratrol",
    "Coenzyme Q10": "Ubiquinone",
    "Adenosine": "Adenosine",
    "Sodium Hyaluronate": "Sodium Hyaluronate",
    "Polyglutamic Acid": "Polyglutamic Acid",
    "Betaine": "Betaine",
    "Urea": "Urea",
    "Salicylic Acid": "Salicylic Acid",
    "Benzoyl Peroxide": "Benzoyl Peroxide",
    "Witch Hazel": "Hamamelis Virginiana Leaf Extract",
    "Rose Water": "Rosa Damascena Flower Water",
    "Kojic Acid": "Kojic Acid",
    "Alpha Arbutin": "Alpha-Arbutin",
    "Tranexamic Acid": "Tranexamic Acid",
    "Vitamin C": "Ascorbic Acid",
    "Retinol": "Retinol",
    "Peptides": "Palmitoyl Tripeptide-1",
    "Ceramides": "Ceramide NP",
    "Hyaluronic Acid": "Hyaluronic Acid",
    "Shea Butter": "Butyrospermum Parkii Butter",
    "Cocoa Butter": "Theobroma Cacao Seed Butter",
    "Collagen": "Hydrolyzed Collagen",
    "Elastin": "Hydrolyzed Elastin",
    "Zinc PCA": "Zinc PCA",
    "Copper Peptide": "Copper Tripeptide-1",
    "Caffeine": "Caffeine",
    "Epigallocatechin Gallate": "Epigallocatechin Gallate",
    "Biotin": "Biotin",
    "Keratin": "Hydrolyzed Keratin",
    "Castor Oil": "Ricinus Communis Seed Oil",
    "Onion Seed Oil": "Allium Cepa Bulb Extract",
    "Onion Oil": "Allium Cepa Bulb Extract",
    "Bhringraj Oil": "Eclipta Prostrata Extract",
    "Bhringraj": "Eclipta Prostrata Extract",
    "Amla Oil": "Phyllanthus Emblica Fruit Extract",
    "Coconut Oil": "Cocos Nucifera Oil",
    "Sesame Oil": "Sesamum Indicum Seed Oil",
    "Almond Oil": "Prunus Amygdalus Dulcis Oil",
    "Sweet Almond Oil": "Prunus Amygdalus Dulcis Oil",
    "Olive Oil": "Olea Europaea Fruit Oil",
    "Zinc Pyrithione": "Zinc Pyrithione",
    "Ketoconazole": "Ketoconazole",
    "Piroctone Olamine": "Piroctone Olamine",
    "Titanium Dioxide": "Titanium Dioxide",
    "Zinc Oxide": "Zinc Oxide",
    "Octinoxate": "Ethylhexyl Methoxycinnamate",
    "Avobenzone": "Butyl Methoxydibenzoylmethane",
    "Tea Tree Oil": "Melaleuca Alternifolia Leaf Oil",
    "AHA": "Glycolic Acid",
    "BHA": "Salicylic Acid",
    "Sugar": "Sucrose",
    "Walnut Shell": "Juglans Regia Shell Powder",
}

# ─────────────────────────────────────────────────────────────────────────────
# Helper utilities
# ─────────────────────────────────────────────────────────────────────────────

def _inci(ingredient: str) -> str:
    return INCI_MAP.get(ingredient, ingredient)


def _price(category: str) -> float:
    lo, hi = CATEGORY_META[category]["price"]
    return round(random.uniform(lo, hi), 2)


def _size(category: str) -> int:
    return random.choice(CATEGORY_META[category]["size"])


def _rating() -> float:
    return round(random.uniform(3.0, 5.0), 1)


def _review_count() -> int:
    return random.randint(50, 12000)


def _stock_status() -> str:
    return random.choices(
        ["in_stock", "low_stock", "out_of_stock"],
        weights=[70, 20, 10],
    )[0]


def _pick_brand(exclude: list[str] | None = None) -> str:
    pool = [b for b in BRANDS if b not in (exclude or [])]
    return random.choice(pool)


def _filler_ingredients(n: int, exclude: list[str] | None = None) -> list[str]:
    pool = [i for i in GENERAL_INGREDIENTS if i not in (exclude or [])]
    return random.sample(pool, min(n, len(pool)))


def _build_ingredients(
    mandatory: list[str],
    total_min: int = 3,
    total_max: int = 8,
) -> list[str]:
    """Return a list starting with one mandatory ingredient, padded with fillers."""
    chosen_mandatory = [random.choice(mandatory)]
    total = random.randint(total_min, total_max)
    extras_needed = max(0, total - len(chosen_mandatory))
    fillers = _filler_ingredients(extras_needed, exclude=chosen_mandatory)
    combined = chosen_mandatory + fillers
    random.shuffle(combined)
    return combined


def _full_inci(ingredients: list[str]) -> str:
    base = [
        "Aqua (Water)",
        "Glycerin",
        "Cetearyl Alcohol",
        "Phenoxyethanol",
        "Carbomer",
        "Disodium EDTA",
    ]
    inci_list = [_inci(i) for i in ingredients]
    combined = base + [i for i in inci_list if i not in base]
    return ", ".join(combined)


def _tags(
    name: str,
    brand: str,
    category: str,
    concerns: list[str],
    skin_types: list[str],
) -> list[str]:
    tags: list[str] = [category.lower().replace(" ", "-"), brand.lower().replace(" ", "-")]
    tags += [c.lower().replace(" ", "-") for c in concerns[:3]]
    tags += [s.lower().replace(" ", "-") for s in skin_types[:2]]
    clean_name = name.lower().replace(" ", "-").replace("%", "percent")
    tags.append(clean_name[:40])
    return list(dict.fromkeys(tags))  # deduplicate while preserving order


_ROUTINE_STEP_HINT: dict[str, str] = {
    "Cleanser":        "cleansing step, first step in any skincare or haircare routine",
    "Toner":           "toning step, second step after cleansing, preps skin",
    "Serum":           "treatment step, high-potency actives for targeted concerns",
    "Eye Cream":       "targeted under-eye treatment for dark circles, puffiness, wrinkles",
    "Moisturizer":     "moisturising step, seals in hydration and softens skin",
    "Sunscreen":       "sun protection step, final morning routine step, SPF UV shield",
    "Shampoo":         "hair cleansing step, removes scalp buildup and excess oil",
    "Conditioner":     "hair conditioning step, post-shampoo softening and detangling",
    "Hair Oil":        "pre-wash or post-wash hair nourishing oil treatment",
    "Hair Serum":      "leave-in hair finishing and styling serum",
    "Beard Oil":       "daily beard grooming, softens beard, moisturises skin underneath",
    "Face Mask":       "weekly intensive treatment mask, deep cleansing or hydration boost",
    "Body Lotion":     "full-body moisturising, applied post-shower on damp skin",
    "Face Scrub":      "physical exfoliation, removes dead skin cells",
    "Lip Care":        "lip hydration and repair, softens and protects lips",
    "Treatments/Spot": "targeted spot treatment, concentrated actives for specific concerns",
    "Hair Mask":       "deep conditioning hair treatment, weekly use for repair and softness",
    "Anti-Dandruff":   "scalp treatment shampoo targeting dandruff and flaking",
}

_PAIRS_WELL_WITH: dict[str, str] = {
    "Cleanser":        "pairs well with moisturizer, toner, serum",
    "Toner":           "pairs well with cleanser, serum, moisturizer",
    "Serum":           "pairs well with moisturizer, cleanser, eye cream",
    "Eye Cream":       "pairs well with serum, moisturizer",
    "Moisturizer":     "pairs well with cleanser, serum, sunscreen",
    "Sunscreen":       "pairs well with moisturizer, cleanser, antioxidant serum",
    "Shampoo":         "pairs well with conditioner, hair oil, hair mask",
    "Conditioner":     "pairs well with shampoo, hair serum",
    "Hair Oil":        "pairs well with shampoo, conditioner",
    "Hair Serum":      "pairs well with conditioner, shampoo",
    "Beard Oil":       "pairs well with beard wash, face moisturizer",
    "Face Mask":       "pairs well with moisturizer, cleanser",
    "Body Lotion":     "pairs well with body scrub",
    "Face Scrub":      "pairs well with moisturizer, toner",
    "Lip Care":        "pairs well with cleanser, moisturizer",
    "Treatments/Spot": "pairs well with moisturizer, serum, cleanser",
    "Hair Mask":       "pairs well with shampoo, hair serum",
}

_SEASONAL_HINTS: dict[str, str] = {
    "Sunscreen SPF30":  "summer essential, high UV season, lightweight SPF protection",
    "Sunscreen SPF50":  "summer must-have, SPF 50 broad-spectrum UV protection",
    "After Sun":        "summer after-sun soothing and repair",
    "Body Lotion":      "winter staple, dry skin season, rich hydration",
    "Hair Mask":        "winter hair nourishment, combats dryness and brittleness",
    "Anti-Dandruff":    "monsoon scalp care, humidity increases dandruff risk",
    "Hair Serum":       "monsoon frizz control, humidity defence",
}

_INGREDIENT_ACTION_HINTS: dict[str, str] = {
    "Salicylic Acid":    "BHA exfoliant, unclogs pores, fights acne",
    "Niacinamide":       "pore minimiser, oil control, brightening",
    "Hyaluronic Acid":   "humectant, deep hydration, plumping",
    "Retinol":           "vitamin A, anti-aging, cell turnover, wrinkle reduction",
    "Vitamin C":         "L-ascorbic acid, brightening, antioxidant, dark spot fader",
    "Zinc Oxide":        "mineral UV filter, SPF, sun protection",
    "Biotin":            "vitamin B7, hair growth, strengthening",
    "Keratin":           "hair protein, frizz control, damage repair",
    "Ceramides":         "barrier lipids, skin barrier repair, moisture lock",
    "Peptides":          "collagen signalling, firming, anti-aging",
    "Tea Tree Oil":      "antimicrobial, acne, dandruff control",
    "Glycolic Acid":     "AHA exfoliant, brightening, resurfacing",
    "Alpha Arbutin":     "tyrosinase inhibitor, pigmentation reduction",
    "Tranexamic Acid":   "melasma treatment, hyperpigmentation, skin tone evenness",
    "Caffeine":          "de-puffing, dark circle reduction, circulation",
    "Azelaic Acid":      "acne and rosacea treatment, anti-inflammatory",
    "Zinc Pyrithione":   "anti-fungal, dandruff control, scalp health",
}


def _embedding_text(
    name: str,
    brand: str,
    category: str,
    subcategory: str,
    description: str,
    key_ingredients: list[str],
    concerns: list[str],
    skin_types: list[str],
    benefits: list[str],
) -> str:
    ings = ", ".join(key_ingredients)
    concerns_str = ", ".join(concerns)
    skin_str = ", ".join(skin_types) if skin_types else "all skin types"
    benefits_str = ", ".join(benefits)

    # Look up richer context
    routine_hint = _ROUTINE_STEP_HINT.get(category, "")
    pairs_hint   = _PAIRS_WELL_WITH.get(category, "")
    season_hint  = _SEASONAL_HINTS.get(subcategory, "")

    # Add ingredient action keywords for the first 3 key ingredients
    ing_actions = [
        _INGREDIENT_ACTION_HINTS[i] for i in key_ingredients[:3]
        if i in _INGREDIENT_ACTION_HINTS
    ]
    ing_action_str = "; ".join(ing_actions)

    parts = [
        f"{name} by {brand} is a {subcategory} {category.lower()} for {skin_str}.",
        description,
        f"Key ingredients: {ings}.",
    ]
    if ing_action_str:
        parts.append(f"Ingredient actions: {ing_action_str}.")
    parts.append(f"Targets: {concerns_str}.")
    parts.append(f"Benefits: {benefits_str}.")
    if routine_hint:
        parts.append(f"Routine use: {routine_hint}.")
    if pairs_hint:
        parts.append(f"{pairs_hint.capitalize()}.")
    if season_hint:
        parts.append(f"Seasonal: {season_hint}.")
    parts.append(f"Brand: {brand}. Category: {category}.")
    return " ".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# Per-category product builders
# ─────────────────────────────────────────────────────────────────────────────

def _make_cleanser(idx: int) -> dict[str, Any]:
    subtypes = ["gel", "foam", "oil", "micellar", "cream"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    acne_focused = random.random() < 0.5
    if acne_focused:
        concerns = ["acne", "excess oil", "clogged pores"]
        ingredients = _build_ingredients(ACNE_CLEANSER_MUST)
        skin_types = random.sample(["oily", "combination", "acne-prone"], k=random.randint(2, 3))
        benefits = ["deep cleansing", "pore minimizing", "acne control", "oil control"]
        name = f"{brand} {random.choice(['Acne Control', 'Pore Cleansing', 'Clarifying', 'BHA'])} {subtype.title()} Face Wash"
        desc = (
            f"A {subtype} cleanser formulated with {ingredients[0]} to combat acne and excess sebum. "
            f"Gently unclogs pores and removes impurities without over-drying. "
            f"Ideal for oily and acne-prone skin types seeking clearer skin."
        )
    else:
        concerns = ["dryness", "dullness", "impurities"]
        ingredients = _filler_ingredients(random.randint(3, 7))
        skin_types = random.sample(ALL_SKIN_TYPES, k=random.randint(2, 4))
        benefits = ["gentle cleansing", "hydration", "brightening", "soothing"]
        name = f"{brand} {random.choice(['Gentle', 'Hydrating', 'Brightening', 'Soothing'])} {subtype.title()} Cleanser"
        desc = (
            f"A gentle {subtype} cleanser that effectively removes makeup, sunscreen, and daily impurities. "
            f"Enriched with {ingredients[0]} to maintain the skin's natural moisture barrier. "
            f"Leaves skin feeling clean, soft, and refreshed."
        )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Cleanser",
        "subcategory": f"{subtype} cleanser",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Cleanser"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Cleanser"),
        "usage_instructions": (
            "Step 1: Wet face with lukewarm water. "
            "Step 2: Take a coin-sized amount and lather between palms. "
            "Step 3: Massage gently onto face in circular motions for 30-60 seconds. "
            "Step 4: Rinse thoroughly and pat dry."
        ),
        "frequency": "twice daily",
        "tags": _tags(name, brand, "Cleanser", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Cleanser", f"{subtype} cleanser", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_moisturizer(idx: int) -> dict[str, Any]:
    subtypes = ["gel", "cream", "lotion"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    dry_focused = random.random() < 0.5
    if dry_focused:
        concerns = ["dryness", "flakiness", "dehydration"]
        ingredients = _build_ingredients(DRY_MOISTURIZER_MUST)
        skin_types = random.sample(["dry", "normal", "sensitive"], k=random.randint(1, 3))
        benefits = ["intense hydration", "moisture lock", "skin barrier repair", "softening"]
        name_adj = random.choice(["Intense Hydration", "Deep Moisture", "Rich Barrier", "Nourishing"])
    else:
        concerns = random.sample(["oiliness", "enlarged pores", "dullness", "uneven texture"], k=2)
        ingredients = _filler_ingredients(random.randint(4, 7))
        skin_types = random.sample(["oily", "combination", "normal"], k=random.randint(2, 3))
        benefits = ["oil control", "mattifying", "pore minimizing", "lightweight hydration"]
        name_adj = random.choice(["Oil-Free", "Matte Finish", "Balancing", "Lightweight"])

    name = f"{brand} {name_adj} {subtype.title()} Moisturizer"
    desc = (
        f"A {subtype}-textured moisturizer with {ingredients[0]} delivering {benefits[0]} "
        f"for {' and '.join(skin_types)} skin. "
        f"Absorbs quickly without leaving a greasy residue. "
        f"Clinically tested, dermatologist-recommended formula."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Moisturizer",
        "subcategory": f"{subtype} moisturizer",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Moisturizer"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Moisturizer"),
        "usage_instructions": (
            "Step 1: Cleanse face and apply toner if desired. "
            "Step 2: Take a pea-sized amount and warm between fingertips. "
            "Step 3: Apply to face and neck using gentle upward strokes. "
            "Step 4: Allow to absorb for 1-2 minutes before applying sunscreen."
        ),
        "frequency": "twice daily",
        "tags": _tags(name, brand, "Moisturizer", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Moisturizer", f"{subtype} moisturizer", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_serum(idx: int) -> dict[str, Any]:
    serum_profiles: list[dict[str, Any]] = [
        {
            "subtype": "vitamin C serum",
            "mandatory": BRIGHTENING_MUST,
            "concerns": ["dullness", "hyperpigmentation", "uneven skin tone"],
            "benefits": ["brightening", "antioxidant protection", "collagen synthesis", "radiance boost"],
            "skin_types": random.sample(ALL_SKIN_TYPES, k=3),
            "adj": "Vitamin C Brightening",
        },
        {
            "subtype": "niacinamide serum",
            "mandatory": ["Niacinamide", "Zinc PCA"],
            "concerns": ["enlarged pores", "excess oil", "dullness", "hyperpigmentation"],
            "benefits": ["pore minimizing", "sebum control", "brightening", "anti-inflammatory"],
            "skin_types": ["oily", "combination", "acne-prone"],
            "adj": "10% Niacinamide",
        },
        {
            "subtype": "retinol serum",
            "mandatory": ANTIAGING_SERUM_MUST,
            "concerns": ["fine lines", "wrinkles", "sagging", "dullness"],
            "benefits": ["anti-aging", "skin renewal", "collagen boost", "firming"],
            "skin_types": ["normal", "dry", "combination"],
            "adj": "Retinol Anti-Aging",
        },
        {
            "subtype": "hyaluronic acid serum",
            "mandatory": ["Hyaluronic Acid", "Sodium Hyaluronate"],
            "concerns": ["dehydration", "dryness", "plumpness loss"],
            "benefits": ["deep hydration", "plumping", "moisture retention", "smoothing"],
            "skin_types": random.sample(ALL_SKIN_TYPES, k=4),
            "adj": "Hyaluronic Acid Hydration",
        },
        {
            "subtype": "peptide serum",
            "mandatory": ["Peptides", "Collagen"],
            "concerns": ["fine lines", "loss of firmness", "wrinkles"],
            "benefits": ["firming", "anti-wrinkle", "skin renewal", "collagen stimulation"],
            "skin_types": ["normal", "dry", "mature"],
            "adj": "Multi-Peptide Firming",
        },
        {
            "subtype": "brightening serum",
            "mandatory": BRIGHTENING_MUST,
            "concerns": ["dark spots", "hyperpigmentation", "uneven skin tone", "post-acne marks"],
            "benefits": ["dark spot reduction", "brightening", "even skin tone", "glow"],
            "skin_types": random.sample(ALL_SKIN_TYPES, k=3),
            "adj": "Dark Spot Corrector",
        },
    ]

    profile = serum_profiles[idx % len(serum_profiles)]
    brand = _pick_brand()
    ingredients = _build_ingredients(profile["mandatory"])
    name = f"{brand} {profile['adj']} Serum"
    desc = (
        f"A concentrated {profile['subtype']} enriched with {ingredients[0]} "
        f"to address {profile['concerns'][0]} and {profile['concerns'][1] if len(profile['concerns']) > 1 else 'dullness'}. "
        f"Lightweight texture penetrates deep into skin layers for visible results. "
        f"Suitable for daily use as part of your AM/PM routine."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Serum",
        "subcategory": profile["subtype"],
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": profile["benefits"],
        "concerns_targeted": profile["concerns"],
        "skin_types": profile["skin_types"],
        "hair_types": [],
        "price_inr": _price("Serum"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Serum"),
        "usage_instructions": (
            "Step 1: Cleanse and tone skin. "
            "Step 2: Apply 3-4 drops to fingertips. "
            "Step 3: Gently press onto face and neck, avoiding eye area. "
            "Step 4: Follow with moisturizer. Use AM and/or PM as directed."
        ),
        "frequency": "once or twice daily",
        "tags": _tags(name, brand, "Serum", profile["concerns"], profile["skin_types"]),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Serum", profile["subtype"], desc, ingredients, profile["concerns"], profile["skin_types"], profile["benefits"]),
    }


def _make_toner(idx: int) -> dict[str, Any]:
    subtypes = ["hydrating", "exfoliating", "clarifying"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if subtype == "hydrating":
        concerns = ["dehydration", "dryness", "dullness"]
        ingredients = _build_ingredients(["Hyaluronic Acid", "Rose Water", "Glycerin"])
        benefits = ["hydration boost", "pH balancing", "soothing", "glow"]
        skin_types = random.sample(["dry", "normal", "sensitive", "combination"], k=3)
    elif subtype == "exfoliating":
        concerns = ["dullness", "uneven texture", "clogged pores", "hyperpigmentation"]
        ingredients = _build_ingredients(["Lactic Acid", "Glycolic Acid", "AHA"])
        benefits = ["exfoliation", "brightening", "texture refinement", "glow"]
        skin_types = random.sample(["normal", "combination", "oily"], k=2)
    else:  # clarifying
        concerns = ["acne", "excess oil", "enlarged pores"]
        ingredients = _build_ingredients(ACNE_CLEANSER_MUST)
        benefits = ["pore tightening", "oil control", "acne prevention", "clarifying"]
        skin_types = ["oily", "combination", "acne-prone"]

    name = f"{brand} {subtype.title()} Toner"
    desc = (
        f"A {subtype} toner infused with {ingredients[0]} to restore the skin's pH balance "
        f"after cleansing. Prepares skin to better absorb subsequent skincare products. "
        f"Alcohol-free formula suitable for daily use."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Toner",
        "subcategory": f"{subtype} toner",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Toner"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Toner"),
        "usage_instructions": (
            "Step 1: Cleanse face thoroughly. "
            "Step 2: Pour a small amount onto a cotton pad or palm. "
            "Step 3: Gently sweep across face and neck, avoiding eye area. "
            "Step 4: Follow with serum and moisturizer."
        ),
        "frequency": "twice daily",
        "tags": _tags(name, brand, "Toner", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Toner", f"{subtype} toner", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_sunscreen(idx: int) -> dict[str, Any]:
    subtypes = ["SPF 30", "SPF 50", "tinted SPF 50", "mineral", "chemical"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if "mineral" in subtype:
        ingredients = _build_ingredients(["Zinc Oxide", "Titanium Dioxide"])
        name = f"{brand} Mineral Broad Spectrum SPF 50 Sunscreen"
        concerns = ["sun damage", "UV rays", "tanning", "premature aging"]
        benefits = ["UVA/UVB protection", "gentle on skin", "reef-safe", "non-comedogenic"]
        skin_types = random.sample(["sensitive", "dry", "normal"], k=2)
    elif "tinted" in subtype:
        ingredients = _build_ingredients(SUNSCREEN_MUST)
        name = f"{brand} Tinted Sunscreen SPF 50+ PA++++"
        concerns = ["sun damage", "uneven skin tone", "tanning"]
        benefits = ["sun protection", "light coverage", "natural finish", "antioxidant protection"]
        skin_types = random.sample(ALL_SKIN_TYPES, k=3)
    elif "chemical" in subtype:
        ingredients = _build_ingredients(["Avobenzone", "Octinoxate"])
        name = f"{brand} Ultra-Light Chemical Sunscreen SPF 50"
        concerns = ["sun damage", "UV rays", "tanning"]
        benefits = ["lightweight protection", "invisible finish", "water-resistant", "non-greasy"]
        skin_types = ["oily", "combination", "normal"]
    else:
        spf_val = "30" if "30" in subtype else "50"
        ingredients = _build_ingredients(SUNSCREEN_MUST)
        name = f"{brand} Daily Defence Sunscreen SPF {spf_val}"
        concerns = ["sun damage", "tanning", "premature aging"]
        benefits = [f"SPF {spf_val} protection", "UVA/UVB shield", "hydrating", "daily wear"]
        skin_types = random.sample(ALL_SKIN_TYPES, k=3)

    # Ensure SPF mention in ingredients for semantic compliance
    if not any(i in ingredients for i in SUNSCREEN_MUST):
        ingredients.insert(0, random.choice(SUNSCREEN_MUST))
    # Cap to 8 ingredients maximum
    ingredients = ingredients[:8]

    desc = (
        f"A {subtype} sunscreen offering broad-spectrum protection against UVA and UVB rays. "
        f"Formulated with {ingredients[0]} for effective sun protection without a white cast. "
        f"Lightweight, non-greasy texture that doubles as a daily moisturizer."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Sunscreen",
        "subcategory": subtype,
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Sunscreen"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Sunscreen"),
        "usage_instructions": (
            "Step 1: Apply as the last step of your AM skincare routine. "
            "Step 2: Take a generous amount (1/4 teaspoon for face). "
            "Step 3: Apply evenly to face, neck, and exposed areas. "
            "Step 4: Reapply every 2-3 hours when outdoors."
        ),
        "frequency": "every morning, reapply every 2-3 hours outdoors",
        "tags": _tags(name, brand, "Sunscreen", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Sunscreen", subtype, desc, ingredients, concerns, skin_types, benefits),
    }


def _make_shampoo(idx: int) -> dict[str, Any]:
    subtypes = ["dandruff", "hair fall", "volumizing", "color protect", "normal"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if subtype == "dandruff":
        concerns = ["dandruff", "itchy scalp", "scalp buildup", "flaking"]
        ingredients = _build_ingredients(DANDRUFF_SHAMPOO_MUST)
        hair_types = random.sample(["oily", "normal", "straight", "wavy"], k=2)
        benefits = ["dandruff control", "scalp soothing", "anti-fungal", "itch relief"]
        name = f"{brand} Anti-Dandruff Shampoo"
    elif subtype == "hair fall":
        concerns = ["hair fall", "breakage", "thinning hair", "scalp weakness"]
        ingredients = _build_ingredients(HAIRFALL_SHAMPOO_MUST)
        hair_types = random.sample(ALL_HAIR_TYPES, k=3)
        benefits = ["hair fall reduction", "strengthening", "scalp nourishment", "root fortification"]
        name = f"{brand} Hair Fall Control Shampoo"
    elif subtype == "volumizing":
        concerns = ["flat hair", "lack of volume", "fine hair", "limpness"]
        ingredients = _filler_ingredients(random.randint(4, 7))
        hair_types = ["fine", "straight", "normal"]
        benefits = ["volume boost", "lift and body", "weightless hydration", "bounce"]
        name = f"{brand} Volume Boost Shampoo"
    elif subtype == "color protect":
        concerns = ["color fading", "damage", "dryness", "brassiness"]
        ingredients = _build_ingredients(["Keratin", "Argan Oil"])
        hair_types = ["color-treated", "damaged", "dry"]
        benefits = ["color protection", "fade prevention", "shine enhancement", "moisture retention"]
        name = f"{brand} Colour Protect Shampoo"
    else:  # normal
        concerns = ["buildup", "dullness", "frizz"]
        ingredients = _filler_ingredients(random.randint(3, 6))
        hair_types = random.sample(ALL_HAIR_TYPES, k=3)
        benefits = ["gentle cleansing", "shine", "manageability", "scalp health"]
        name = f"{brand} Daily Care Shampoo"

    desc = (
        f"A {subtype} shampoo formulated with {ingredients[0]} to address {concerns[0]} "
        f"and promote healthier hair. "
        f"Gentle on the scalp, free from harsh sulfates. "
        f"Leaves hair feeling clean, soft, and manageable."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Shampoo",
        "subcategory": f"{subtype} shampoo",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": [],
        "hair_types": hair_types,
        "price_inr": _price("Shampoo"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Shampoo"),
        "usage_instructions": (
            "Step 1: Wet hair thoroughly with lukewarm water. "
            "Step 2: Apply a small amount to scalp and massage for 2-3 minutes. "
            "Step 3: Work lather through lengths to ends. "
            "Step 4: Rinse completely and follow with conditioner."
        ),
        "frequency": "2-3 times per week",
        "tags": _tags(name, brand, "Shampoo", concerns, []),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Shampoo", f"{subtype} shampoo", desc, ingredients, concerns, hair_types, benefits),
    }


def _make_conditioner(idx: int) -> dict[str, Any]:
    subtypes = ["moisturizing", "strengthening", "color protect"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if subtype == "moisturizing":
        concerns = ["dryness", "frizz", "roughness"]
        ingredients = _build_ingredients(["Shea Butter", "Argan Oil", "Glycerin"])
        hair_types = random.sample(["dry", "curly", "coily", "damaged"], k=2)
        benefits = ["deep conditioning", "frizz control", "moisture sealing", "softness"]
    elif subtype == "strengthening":
        concerns = ["breakage", "weakness", "damage"]
        ingredients = _build_ingredients(["Keratin", "Biotin", "Collagen"])
        hair_types = random.sample(["damaged", "fine", "color-treated"], k=2)
        benefits = ["strengthening", "breakage reduction", "protein fortification", "resilience"]
    else:
        concerns = ["color fading", "dryness", "damage"]
        ingredients = _build_ingredients(["Argan Oil", "Vitamin E", "Keratin"])
        hair_types = ["color-treated", "damaged"]
        benefits = ["color protection", "shine", "hydration", "smoothing"]

    name = f"{brand} {subtype.title()} Conditioner"
    desc = (
        f"A rich {subtype} conditioner with {ingredients[0]} to nourish and restore hair health. "
        f"Detangles effortlessly while providing {benefits[0]} from roots to tips. "
        f"Suitable for {', '.join(hair_types)} hair types."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Conditioner",
        "subcategory": f"{subtype} conditioner",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": [],
        "hair_types": hair_types,
        "price_inr": _price("Conditioner"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Conditioner"),
        "usage_instructions": (
            "Step 1: After shampooing, gently squeeze excess water from hair. "
            "Step 2: Apply conditioner from mid-lengths to ends. "
            "Step 3: Leave on for 3-5 minutes. "
            "Step 4: Rinse thoroughly with cool water."
        ),
        "frequency": "every wash",
        "tags": _tags(name, brand, "Conditioner", concerns, []),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Conditioner", f"{subtype} conditioner", desc, ingredients, concerns, hair_types, benefits),
    }


def _make_hair_oil(idx: int) -> dict[str, Any]:
    oil_types = ["coconut", "argan", "onion", "bhringraj", "almond"]
    oil_type = oil_types[idx % len(oil_types)]
    brand = _pick_brand()

    growth_focused = random.random() < 0.6
    if growth_focused:
        concerns = ["hair growth", "hair fall", "scalp health", "thinning"]
        ingredients = _build_ingredients(HAIR_OIL_GROWTH_MUST)
        benefits = ["stimulates hair growth", "reduces hair fall", "scalp nourishment", "strengthens roots"]
        name = f"{brand} {oil_type.title()} Hair Growth Oil"
    else:
        concerns = ["dryness", "frizz", "damage", "split ends"]
        ing_map = {
            "coconut": "Coconut Oil",
            "argan": "Argan Oil",
            "onion": "Onion Oil",
            "bhringraj": "Bhringraj",
            "almond": "Almond Oil",
        }
        ingredients = _build_ingredients([ing_map[oil_type]])
        benefits = ["deep conditioning", "shine enhancement", "frizz control", "scalp moisturizing"]
        name = f"{brand} Pure {oil_type.title()} Hair Oil"

    hair_types = random.sample(ALL_HAIR_TYPES, k=random.randint(2, 4))
    desc = (
        f"An enriching hair oil with {ingredients[0]} that nourishes the scalp and strengthens hair follicles. "
        f"Regular use reduces {concerns[0]} and promotes {benefits[0].lower()}. "
        f"Lightweight formulation that does not leave a greasy residue."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Hair Oil",
        "subcategory": f"{oil_type} hair oil",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": [],
        "hair_types": hair_types,
        "price_inr": _price("Hair Oil"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Hair Oil"),
        "usage_instructions": (
            "Step 1: Take a small amount of oil on your palm. "
            "Step 2: Warm slightly between palms. "
            "Step 3: Apply to scalp and massage in circular motions for 5-10 minutes. "
            "Step 4: Work through hair lengths. Leave for at least 1 hour or overnight. "
            "Step 5: Wash off with shampoo."
        ),
        "frequency": "2-3 times per week",
        "tags": _tags(name, brand, "Hair Oil", concerns, []),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Hair Oil", f"{oil_type} hair oil", desc, ingredients, concerns, hair_types, benefits),
    }


def _make_hair_serum(idx: int) -> dict[str, Any]:
    subtypes = ["frizz control", "heat protect", "growth"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if subtype == "frizz control":
        concerns = ["frizz", "humidity", "flyaways", "roughness"]
        ingredients = _build_ingredients(["Argan Oil", "Silicone", "Keratin"])
        benefits = ["frizz elimination", "smoothing", "shine boost", "humidity resistance"]
        hair_types = ["wavy", "curly", "coily", "frizzy"]
    elif subtype == "heat protect":
        concerns = ["heat damage", "breakage", "dryness from styling"]
        ingredients = _build_ingredients(["Keratin", "Vitamin E", "Argan Oil"])
        benefits = ["heat protection up to 230°C", "damage prevention", "shine", "smoothing"]
        hair_types = random.sample(ALL_HAIR_TYPES, k=3)
    else:
        concerns = ["hair thinning", "slow growth", "scalp health"]
        ingredients = _build_ingredients(["Biotin", "Caffeine", "Castor Oil"])
        benefits = ["scalp stimulation", "hair growth", "follicle strengthening", "thickness"]
        hair_types = random.sample(["fine", "thinning", "normal", "straight"], k=2)

    name = f"{brand} {subtype.title()} Hair Serum"
    desc = (
        f"A lightweight hair serum with {ingredients[0]} designed for {subtype}. "
        f"Penetrates the hair shaft to address {concerns[0]} and deliver {benefits[0].lower()}. "
        f"Non-greasy formula suitable for daily use on damp or dry hair."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Hair Serum",
        "subcategory": f"{subtype} serum",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": [],
        "hair_types": hair_types,
        "price_inr": _price("Hair Serum"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Hair Serum"),
        "usage_instructions": (
            "Step 1: Apply a few drops to damp or dry hair. "
            "Step 2: Distribute evenly from mid-lengths to ends. "
            "Step 3: For heat protection, apply before using styling tools. "
            "Step 4: Style as desired."
        ),
        "frequency": "daily",
        "tags": _tags(name, brand, "Hair Serum", concerns, []),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Hair Serum", f"{subtype} serum", desc, ingredients, concerns, hair_types, benefits),
    }


def _make_beard_oil(idx: int) -> dict[str, Any]:
    brand = BEARD_BRANDS[idx % len(BEARD_BRANDS)]
    variants = [
        ("classic", ["sandalwood", "musk", "cedarwood"]),
        ("citrus", ["bergamot", "lemon", "orange peel"]),
        ("woody", ["cedarwood", "oakmoss", "vetiver"]),
        ("fresh", ["eucalyptus", "mint", "tea tree"]),
        ("spice", ["black pepper", "cinnamon", "clove"]),
    ]
    variant_name, fragrance_notes = variants[idx % len(variants)]
    ingredients = _build_ingredients(BEARD_OIL_MUST)
    concerns = ["beard dryness", "beard itch", "rough beard texture", "beardruff"]
    benefits = ["beard softening", "itch relief", "moisturizing", "shine", "grooming ease"]
    skin_types = ["normal", "sensitive"]

    name = f"{brand} {variant_name.title()} Beard Oil"
    desc = (
        f"A premium beard oil with {ingredients[0]} and notes of {', '.join(fragrance_notes[:2])} "
        f"to soften and tame even the coarsest beards. "
        f"Conditions the underlying skin to prevent beard itch and beardruff. "
        f"Non-greasy formulation absorbs quickly for a well-groomed finish."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Beard Oil",
        "subcategory": "beard oil",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": ["beard"],
        "price_inr": _price("Beard Oil"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Beard Oil"),
        "usage_instructions": (
            "Step 1: Apply a few drops (3-5) to your palm. "
            "Step 2: Rub hands together to warm the oil. "
            "Step 3: Work through beard from roots to tips, massaging the skin beneath. "
            "Step 4: Comb or brush into desired shape."
        ),
        "frequency": "daily",
        "tags": _tags(name, brand, "Beard Oil", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Beard Oil", "beard oil", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_face_mask(idx: int) -> dict[str, Any]:
    subtypes = ["clay", "sheet", "overnight", "brightening"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if subtype == "clay":
        concerns = ["excess oil", "clogged pores", "blackheads", "acne"]
        ingredients = _build_ingredients(["Salicylic Acid", "Niacinamide", "Kaolin Clay"])
        benefits = ["deep pore cleansing", "oil absorption", "blackhead removal", "skin purification"]
        skin_types = ["oily", "combination", "acne-prone"]
    elif subtype == "sheet":
        concerns = ["dehydration", "dullness", "fatigue"]
        ingredients = _build_ingredients(["Hyaluronic Acid", "Aloe Vera", "Vitamin C"])
        benefits = ["intensive hydration", "instant glow", "soothing", "radiance boost"]
        skin_types = random.sample(ALL_SKIN_TYPES, k=4)
    elif subtype == "overnight":
        concerns = ["dullness", "dryness", "uneven skin tone", "aging"]
        ingredients = _build_ingredients(["Retinol", "Peptides", "Hyaluronic Acid"])
        benefits = ["overnight renewal", "anti-aging", "deep hydration", "skin repair"]
        skin_types = ["dry", "normal", "mature"]
    else:  # brightening
        concerns = ["hyperpigmentation", "dullness", "dark spots", "uneven tone"]
        ingredients = _build_ingredients(BRIGHTENING_MUST)
        benefits = ["brightening", "dark spot reduction", "radiance", "even skin tone"]
        skin_types = random.sample(ALL_SKIN_TYPES, k=3)

    name = f"{brand} {subtype.title()} Face Mask"
    desc = (
        f"A {subtype} face mask with {ingredients[0]} that delivers {benefits[0].lower()} "
        f"in just one application. "
        f"Targets {concerns[0]} and {concerns[1] if len(concerns) > 1 else 'dullness'} "
        f"with a potent blend of actives. "
        f"Dermatologist-tested, suitable for weekly use."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Face Mask",
        "subcategory": f"{subtype} mask",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Face Mask"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Face Mask"),
        "usage_instructions": (
            "Step 1: Cleanse face thoroughly. "
            "Step 2: Apply an even layer to face and neck, avoiding eyes and lips. "
            "Step 3: Leave on for 15-20 minutes (overnight for overnight masks). "
            "Step 4: Rinse off with lukewarm water and follow with moisturizer."
        ),
        "frequency": "1-2 times per week",
        "tags": _tags(name, brand, "Face Mask", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Face Mask", f"{subtype} mask", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_body_lotion(idx: int) -> dict[str, Any]:
    subtypes = ["dry skin", "normal", "brightening", "SPF"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if subtype == "dry skin":
        concerns = ["dryness", "flakiness", "rough patches", "dehydration"]
        ingredients = _build_ingredients(BODY_LOTION_DRY_MUST)
        skin_types = ["dry", "normal"]
        benefits = ["intense moisturizing", "skin softening", "moisture lock", "barrier repair"]
    elif subtype == "brightening":
        concerns = ["uneven skin tone", "dullness", "dark patches"]
        ingredients = _build_ingredients(BRIGHTENING_MUST)
        skin_types = random.sample(ALL_SKIN_TYPES, k=3)
        benefits = ["brightening", "even skin tone", "glow", "dark spot reduction"]
    elif subtype == "SPF":
        concerns = ["sun damage", "tanning", "dryness"]
        ingredients = _build_ingredients(SUNSCREEN_MUST)
        skin_types = random.sample(ALL_SKIN_TYPES, k=3)
        benefits = ["sun protection", "hydration", "SPF 30 coverage", "daily care"]
    else:
        concerns = ["dryness", "dullness"]
        ingredients = _filler_ingredients(random.randint(4, 7))
        skin_types = ["normal", "combination"]
        benefits = ["daily hydration", "softness", "lightweight feel", "skin nourishment"]

    name = f"{brand} {subtype.title()} Body Lotion"
    desc = (
        f"A {subtype} body lotion enriched with {ingredients[0]} for all-day moisture and "
        f"{benefits[0].lower()}. "
        f"Fast-absorbing formula leaves skin feeling velvety smooth without a greasy feel. "
        f"Dermatologist-tested and suitable for daily use."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Body Lotion",
        "subcategory": f"{subtype} body lotion",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Body Lotion"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Body Lotion"),
        "usage_instructions": (
            "Step 1: Apply to clean, slightly damp skin after bathing. "
            "Step 2: Take a generous amount and massage in circular motions. "
            "Step 3: Pay extra attention to dry areas like elbows and knees. "
            "Step 4: Allow to absorb fully before dressing."
        ),
        "frequency": "daily",
        "tags": _tags(name, brand, "Body Lotion", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Body Lotion", f"{subtype} body lotion", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_eye_cream(idx: int) -> dict[str, Any]:
    subtypes = ["dark circles", "anti-aging", "puffiness"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    ingredients = _build_ingredients(EYE_CREAM_MUST)

    if subtype == "dark circles":
        concerns = ["dark circles", "discoloration", "hollow eyes"]
        benefits = ["dark circle reduction", "brightening", "skin lightening", "hydration"]
        name = f"{brand} Dark Circle Correcting Eye Cream"
    elif subtype == "anti-aging":
        concerns = ["fine lines", "crow's feet", "wrinkles", "sagging"]
        benefits = ["anti-wrinkle", "firming", "collagen boost", "skin renewal"]
        name = f"{brand} Anti-Aging Eye Cream"
    else:
        concerns = ["puffiness", "eye bags", "fatigue", "swelling"]
        benefits = ["de-puffing", "lymphatic drainage", "cooling effect", "firming"]
        name = f"{brand} De-Puffing Eye Cream"

    skin_types = random.sample(["normal", "dry", "sensitive", "combination"], k=3)
    desc = (
        f"A targeted eye cream with {ingredients[0]} to address {concerns[0]} and {concerns[1] if len(concerns) > 1 else 'aging'}. "
        f"Delicate, ophthalmologist-tested formula designed for the fragile eye area. "
        f"Visible results in 4 weeks of consistent use."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Eye Cream",
        "subcategory": f"{subtype} eye cream",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Eye Cream"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Eye Cream"),
        "usage_instructions": (
            "Step 1: Cleanse skin and apply toner/serum. "
            "Step 2: Take a rice-grain amount on ring finger. "
            "Step 3: Gently tap (do not rub) around the orbital bone. "
            "Step 4: Use AM and PM for best results."
        ),
        "frequency": "twice daily",
        "tags": _tags(name, brand, "Eye Cream", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Eye Cream", f"{subtype} eye cream", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_face_scrub(idx: int) -> dict[str, Any]:
    subtypes = ["exfoliating", "brightening"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    ingredients = _build_ingredients(FACE_SCRUB_MUST)
    concerns = ["dead skin cells", "dullness", "uneven texture", "clogged pores"]
    if subtype == "brightening":
        concerns = ["dullness", "hyperpigmentation", "uneven skin tone", "dead skin"]
        # Guarantee at least one ingredient from each mandatory pool
        must_brightening = [random.choice(BRIGHTENING_MUST)]
        must_scrub = [random.choice(FACE_SCRUB_MUST)]
        combined_must = list(dict.fromkeys(must_brightening + must_scrub))
        total = random.randint(4, 8)
        fillers = _filler_ingredients(max(0, total - len(combined_must)), exclude=combined_must)
        ingredients = combined_must + fillers
        random.shuffle(ingredients)
        benefits = ["brightening", "exfoliation", "glow", "even skin tone"]
        name = f"{brand} Brightening Face Scrub"
    else:
        benefits = ["exfoliation", "pore unclogging", "skin renewal", "smoothing"]
        name = f"{brand} Exfoliating Face Scrub"

    skin_types = random.sample(["normal", "combination", "oily"], k=2)
    desc = (
        f"A {subtype} face scrub with {ingredients[0]} that gently sloughs away dead skin cells "
        f"to reveal smoother, brighter skin. "
        f"Physical and chemical exfoliants work synergistically for effective cell turnover. "
        f"Leaves skin instantly refreshed with improved texture."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Face Scrub",
        "subcategory": f"{subtype} scrub",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Face Scrub"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Face Scrub"),
        "usage_instructions": (
            "Step 1: Dampen face with water. "
            "Step 2: Apply a small amount to face. "
            "Step 3: Massage gently in circular motions for 1-2 minutes, avoiding eye area. "
            "Step 4: Rinse thoroughly. Follow with toner and moisturizer. Do not use on broken skin."
        ),
        "frequency": "2-3 times per week",
        "tags": _tags(name, brand, "Face Scrub", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Face Scrub", f"{subtype} scrub", desc, ingredients, concerns, skin_types, benefits),
    }


def _make_lip_care(idx: int) -> dict[str, Any]:
    subtypes = ["balm", "scrub", "mask"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    ingredients = _filler_ingredients(random.randint(3, 6))
    # Always include some emollients for lip care
    lip_ings = ["Shea Butter", "Beeswax", "Vitamin E", "Jojoba Oil", "Almond Oil", "Castor Oil"]
    core_lip = random.sample(lip_ings, k=2)
    ingredients = core_lip + ingredients[:max(1, len(ingredients) - 2)]
    random.shuffle(ingredients)

    if subtype == "balm":
        concerns = ["dry lips", "chapping", "flakiness"]
        benefits = ["lip moisturizing", "healing", "softening", "protection"]
        name = f"{brand} Nourishing Lip Balm"
        freq = "as needed throughout the day"
    elif subtype == "scrub":
        concerns = ["dead skin on lips", "dry lips", "rough texture"]
        benefits = ["lip exfoliation", "smoothing", "softening", "blood circulation"]
        name = f"{brand} Exfoliating Lip Scrub"
        freq = "2-3 times per week"
    else:
        concerns = ["severely dry lips", "chapping", "pigmentation"]
        benefits = ["overnight lip repair", "intense hydration", "plumping", "de-pigmentation"]
        name = f"{brand} Overnight Lip Mask"
        freq = "nightly"

    desc = (
        f"A nourishing lip {subtype} with {ingredients[0]} to combat {concerns[0]} "
        f"and restore supple, healthy-looking lips. "
        f"Enriched with natural butters and oils for intensive care. "
        f"Delicately fragranced with a pleasant finish."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Lip Care",
        "subcategory": f"lip {subtype}",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": [],
        "hair_types": [],
        "price_inr": _price("Lip Care"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Lip Care"),
        "usage_instructions": (
            "Step 1: Ensure lips are clean and dry. "
            "Step 2: Apply a generous layer to lips. "
            "Step 3: For scrubs, gently massage in circular motions and rinse. "
            "Step 4: For masks and balms, leave on as needed. Reapply as desired."
        ),
        "frequency": freq,
        "tags": _tags(name, brand, "Lip Care", concerns, []),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Lip Care", f"lip {subtype}", desc, ingredients, concerns, [], benefits),
    }


def _make_treatment(idx: int) -> dict[str, Any]:
    subtypes = ["acne spot", "dark spot", "stretch mark"]
    subtype = subtypes[idx % len(subtypes)]
    brand = _pick_brand()

    if subtype == "acne spot":
        concerns = ["active acne", "acne inflammation", "blemishes", "bacterial infection"]
        ingredients = _build_ingredients(["Salicylic Acid", "Benzoyl Peroxide", "Tea Tree Oil", "Niacinamide"])
        benefits = ["spot drying", "acne reduction", "anti-bacterial", "inflammation control"]
        skin_types = ["oily", "acne-prone", "combination"]
        name = f"{brand} Acne Spot Treatment"
        freq = "as needed, up to twice daily"
    elif subtype == "dark spot":
        concerns = ["post-acne marks", "hyperpigmentation", "dark spots", "uneven skin tone"]
        ingredients = _build_ingredients(BRIGHTENING_MUST)
        benefits = ["dark spot fading", "brightening", "even skin tone", "cell renewal"]
        skin_types = random.sample(ALL_SKIN_TYPES, k=3)
        name = f"{brand} Dark Spot Corrector Serum"
        freq = "twice daily"
    else:
        concerns = ["stretch marks", "scar tissue", "skin elasticity loss"]
        ingredients = _build_ingredients(["Retinol", "Collagen", "Vitamin C", "Hyaluronic Acid"])
        benefits = ["stretch mark fading", "skin elasticity", "collagen synthesis", "skin repair"]
        skin_types = random.sample(ALL_SKIN_TYPES, k=2)
        name = f"{brand} Stretch Mark Removal Cream"
        freq = "twice daily"

    desc = (
        f"A targeted {subtype} treatment with {ingredients[0]} to visibly reduce {concerns[0]}. "
        f"High-potency formula delivers active ingredients directly to problem areas. "
        f"Clinical-strength results without professional procedures."
    )

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "brand": brand,
        "category": "Treatments/Spot",
        "subcategory": f"{subtype} treatment",
        "description": desc,
        "key_ingredients": ingredients,
        "full_ingredients_list": _full_inci(ingredients),
        "benefits": benefits,
        "concerns_targeted": concerns,
        "skin_types": skin_types,
        "hair_types": [],
        "price_inr": _price("Treatments/Spot"),
        "rating": _rating(),
        "review_count": _review_count(),
        "stock_status": _stock_status(),
        "size_ml": _size("Treatments/Spot"),
        "usage_instructions": (
            "Step 1: Cleanse and dry skin thoroughly. "
            "Step 2: Apply a small amount directly to the affected area. "
            "Step 3: Do not rub — gently pat to blend. "
            "Step 4: Follow with moisturizer. Always use SPF in the morning."
        ),
        "frequency": freq,
        "tags": _tags(name, brand, "Treatments/Spot", concerns, skin_types),
        "related_product_ids": [],
        "embedding_text": _embedding_text(name, brand, "Treatments/Spot", f"{subtype} treatment", desc, ingredients, concerns, skin_types, benefits),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Product generation orchestrator
# ─────────────────────────────────────────────────────────────────────────────

CATEGORY_PLAN: list[tuple[str, int]] = [
    ("Cleanser",       30),
    ("Moisturizer",    30),
    ("Serum",          35),
    ("Toner",          20),
    ("Sunscreen",      20),
    ("Shampoo",        25),
    ("Conditioner",    15),
    ("Hair Oil",       20),
    ("Hair Serum",     10),
    ("Beard Oil",      10),
    ("Face Mask",      15),
    ("Body Lotion",    15),
    ("Eye Cream",      10),
    ("Face Scrub",     10),
    ("Lip Care",        5),
    ("Treatments/Spot",10),
]

BUILDER_MAP: dict[str, Any] = {
    "Cleanser":        _make_cleanser,
    "Moisturizer":     _make_moisturizer,
    "Serum":           _make_serum,
    "Toner":           _make_toner,
    "Sunscreen":       _make_sunscreen,
    "Shampoo":         _make_shampoo,
    "Conditioner":     _make_conditioner,
    "Hair Oil":        _make_hair_oil,
    "Hair Serum":      _make_hair_serum,
    "Beard Oil":       _make_beard_oil,
    "Face Mask":       _make_face_mask,
    "Body Lotion":     _make_body_lotion,
    "Eye Cream":       _make_eye_cream,
    "Face Scrub":      _make_face_scrub,
    "Lip Care":        _make_lip_care,
    "Treatments/Spot": _make_treatment,
}


def generate_all_products() -> list[dict[str, Any]]:
    """Generate the full catalogue of 260 products."""
    products: list[dict[str, Any]] = []
    for category, count in CATEGORY_PLAN:
        builder = BUILDER_MAP[category]
        for i in range(count):
            product = builder(i)
            products.append(product)
    return products


# ─────────────────────────────────────────────────────────────────────────────
# Second pass — populate related_product_ids
# ─────────────────────────────────────────────────────────────────────────────

def populate_related_ids(products: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    For each product, find 3-5 related product IDs:
    - Same subcategory, different brand  → alternative
    - Same concerns, different subcategory → recommended_with
    """
    for product in products:
        pid = product["id"]
        subcategory = product["subcategory"]
        concerns = set(product["concerns_targeted"])
        brand = product["brand"]

        alternatives: list[str] = [
            p["id"] for p in products
            if p["id"] != pid
            and p["subcategory"] == subcategory
            and p["brand"] != brand
        ]

        complementary: list[str] = [
            p["id"] for p in products
            if p["id"] != pid
            and p["subcategory"] != subcategory
            and bool(set(p["concerns_targeted"]) & concerns)
        ]

        chosen_alt = random.sample(alternatives, min(2, len(alternatives)))
        chosen_comp = random.sample(complementary, min(3, len(complementary)))
        related = list(dict.fromkeys(chosen_alt + chosen_comp))[:5]
        product["related_product_ids"] = related

    return products


# ─────────────────────────────────────────────────────────────────────────────
# Relationship generators
# ─────────────────────────────────────────────────────────────────────────────

def generate_product_relationships(
    products: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build explicit product→product relationship records."""
    relationships: list[dict[str, Any]] = []

    for product in products:
        pid = product["id"]
        subcategory = product["subcategory"]
        brand = product["brand"]
        concerns = set(product["concerns_targeted"])
        category = product["category"]

        # Alternatives: same subcategory, different brand
        alts = [
            p for p in products
            if p["id"] != pid and p["subcategory"] == subcategory and p["brand"] != brand
        ]
        for alt in random.sample(alts, min(2, len(alts))):
            relationships.append({
                "source_id": pid,
                "target_id": alt["id"],
                "relationship": "alternative_to",
                "reason": f"Both are {subcategory} products serving similar concerns.",
            })

        # Recommended-with: complementary categories
        COMPLEMENTARY_MAP: dict[str, list[str]] = {
            "Cleanser": ["Toner", "Moisturizer", "Serum"],
            "Toner": ["Serum", "Moisturizer"],
            "Serum": ["Moisturizer", "Sunscreen", "Eye Cream"],
            "Moisturizer": ["Sunscreen", "Serum"],
            "Sunscreen": ["Moisturizer", "Serum"],
            "Shampoo": ["Conditioner", "Hair Oil", "Hair Serum"],
            "Conditioner": ["Shampoo", "Hair Serum", "Hair Oil"],
            "Hair Oil": ["Shampoo", "Hair Serum"],
            "Hair Serum": ["Conditioner", "Hair Oil"],
            "Beard Oil": [],
            "Face Mask": ["Cleanser", "Toner", "Moisturizer"],
            "Body Lotion": ["Face Scrub"],
            "Eye Cream": ["Serum", "Moisturizer"],
            "Face Scrub": ["Toner", "Moisturizer"],
            "Lip Care": [],
            "Treatments/Spot": ["Moisturizer", "Sunscreen"],
        }

        comp_cats = COMPLEMENTARY_MAP.get(category, [])
        comp_candidates = [
            p for p in products
            if p["id"] != pid
            and p["category"] in comp_cats
            and bool(set(p["concerns_targeted"]) & concerns)
        ]
        for comp in random.sample(comp_candidates, min(2, len(comp_candidates))):
            relationships.append({
                "source_id": pid,
                "target_id": comp["id"],
                "relationship": "recommended_with",
                "reason": f"{product['name']} and {comp['name']} address overlapping concerns.",
            })

        # Complementary: same concerns, different categories not in the complementary list
        concern_candidates = [
            p for p in products
            if p["id"] != pid
            and p["category"] != category
            and p["category"] not in comp_cats
            and bool(set(p["concerns_targeted"]) & concerns)
        ]
        for cand in random.sample(concern_candidates, min(1, len(concern_candidates))):
            relationships.append({
                "source_id": pid,
                "target_id": cand["id"],
                "relationship": "complementary_to",
                "reason": f"Both target {', '.join(list(concerns & set(cand['concerns_targeted']))[:2])}.",
            })

    return relationships


def generate_ingredient_relationships() -> list[dict[str, Any]]:
    """Return a comprehensive list of ingredient↔concern/effect relationships."""
    records: list[dict[str, Any]] = [
        # Acne & oil control
        {"ingredient": "Salicylic Acid",     "relationship": "helps_with", "target": "acne",                 "strength": "high"},
        {"ingredient": "Salicylic Acid",     "relationship": "helps_with", "target": "clogged pores",        "strength": "high"},
        {"ingredient": "Salicylic Acid",     "relationship": "helps_with", "target": "blackheads",           "strength": "high"},
        {"ingredient": "Benzoyl Peroxide",   "relationship": "helps_with", "target": "acne",                 "strength": "high"},
        {"ingredient": "Benzoyl Peroxide",   "relationship": "helps_with", "target": "bacterial infection",  "strength": "high"},
        {"ingredient": "Tea Tree Oil",       "relationship": "helps_with", "target": "acne",                 "strength": "high"},
        {"ingredient": "Tea Tree Oil",       "relationship": "helps_with", "target": "dandruff",             "strength": "medium"},
        {"ingredient": "Niacinamide",        "relationship": "helps_with", "target": "enlarged pores",       "strength": "high"},
        {"ingredient": "Niacinamide",        "relationship": "helps_with", "target": "excess oil",           "strength": "medium"},
        {"ingredient": "Niacinamide",        "relationship": "helps_with", "target": "hyperpigmentation",    "strength": "medium"},
        {"ingredient": "Zinc PCA",           "relationship": "helps_with", "target": "excess oil",           "strength": "high"},
        {"ingredient": "Zinc PCA",           "relationship": "helps_with", "target": "acne",                 "strength": "medium"},
        # Hydration & dryness
        {"ingredient": "Hyaluronic Acid",    "relationship": "helps_with", "target": "dehydration",          "strength": "high"},
        {"ingredient": "Hyaluronic Acid",    "relationship": "helps_with", "target": "dryness",              "strength": "high"},
        {"ingredient": "Hyaluronic Acid",    "relationship": "helps_with", "target": "plumpness loss",       "strength": "medium"},
        {"ingredient": "Ceramides",          "relationship": "helps_with", "target": "dryness",              "strength": "high"},
        {"ingredient": "Ceramides",          "relationship": "helps_with", "target": "skin barrier damage",  "strength": "high"},
        {"ingredient": "Shea Butter",        "relationship": "helps_with", "target": "dryness",              "strength": "high"},
        {"ingredient": "Shea Butter",        "relationship": "helps_with", "target": "flakiness",            "strength": "high"},
        {"ingredient": "Glycerin",           "relationship": "helps_with", "target": "dehydration",          "strength": "high"},
        {"ingredient": "Squalane",           "relationship": "helps_with", "target": "dryness",              "strength": "medium"},
        {"ingredient": "Urea",               "relationship": "helps_with", "target": "rough patches",        "strength": "high"},
        # Brightening & pigmentation
        {"ingredient": "Vitamin C",          "relationship": "helps_with", "target": "hyperpigmentation",    "strength": "high"},
        {"ingredient": "Vitamin C",          "relationship": "helps_with", "target": "dullness",             "strength": "high"},
        {"ingredient": "Vitamin C",          "relationship": "helps_with", "target": "dark spots",           "strength": "high"},
        {"ingredient": "Alpha Arbutin",      "relationship": "helps_with", "target": "hyperpigmentation",    "strength": "high"},
        {"ingredient": "Alpha Arbutin",      "relationship": "helps_with", "target": "dark spots",           "strength": "high"},
        {"ingredient": "Kojic Acid",         "relationship": "helps_with", "target": "dark spots",           "strength": "high"},
        {"ingredient": "Kojic Acid",         "relationship": "helps_with", "target": "hyperpigmentation",    "strength": "high"},
        {"ingredient": "Tranexamic Acid",    "relationship": "helps_with", "target": "melasma",              "strength": "high"},
        {"ingredient": "Tranexamic Acid",    "relationship": "helps_with", "target": "hyperpigmentation",    "strength": "high"},
        {"ingredient": "Licorice Root Extract","relationship":"helps_with","target": "dark spots",           "strength": "medium"},
        # Anti-aging & firming
        {"ingredient": "Retinol",            "relationship": "helps_with", "target": "fine lines",           "strength": "high"},
        {"ingredient": "Retinol",            "relationship": "helps_with", "target": "wrinkles",             "strength": "high"},
        {"ingredient": "Retinol",            "relationship": "helps_with", "target": "skin texture",         "strength": "high"},
        {"ingredient": "Retinol",            "relationship": "helps_with", "target": "hyperpigmentation",    "strength": "medium"},
        {"ingredient": "Peptides",           "relationship": "helps_with", "target": "fine lines",           "strength": "high"},
        {"ingredient": "Peptides",           "relationship": "helps_with", "target": "sagging",              "strength": "medium"},
        {"ingredient": "Collagen",           "relationship": "helps_with", "target": "loss of firmness",     "strength": "medium"},
        {"ingredient": "Adenosine",          "relationship": "helps_with", "target": "fine lines",           "strength": "medium"},
        {"ingredient": "Coenzyme Q10",       "relationship": "helps_with", "target": "aging",                "strength": "medium"},
        {"ingredient": "Resveratrol",        "relationship": "helps_with", "target": "aging",                "strength": "medium"},
        {"ingredient": "Bakuchiol",          "relationship": "helps_with", "target": "fine lines",           "strength": "medium"},
        # Sun protection
        {"ingredient": "Zinc Oxide",         "relationship": "helps_with", "target": "UV damage",            "strength": "high"},
        {"ingredient": "Zinc Oxide",         "relationship": "helps_with", "target": "sun damage",           "strength": "high"},
        {"ingredient": "Titanium Dioxide",   "relationship": "helps_with", "target": "UV damage",            "strength": "high"},
        {"ingredient": "Avobenzone",         "relationship": "helps_with", "target": "UVA damage",           "strength": "high"},
        # Eye area
        {"ingredient": "Caffeine",           "relationship": "helps_with", "target": "puffiness",            "strength": "high"},
        {"ingredient": "Caffeine",           "relationship": "helps_with", "target": "dark circles",         "strength": "medium"},
        # Hair-specific
        {"ingredient": "Zinc Pyrithione",    "relationship": "helps_with", "target": "dandruff",             "strength": "high"},
        {"ingredient": "Ketoconazole",       "relationship": "helps_with", "target": "dandruff",             "strength": "high"},
        {"ingredient": "Ketoconazole",       "relationship": "helps_with", "target": "scalp fungal infection","strength":"high"},
        {"ingredient": "Biotin",             "relationship": "helps_with", "target": "hair fall",            "strength": "high"},
        {"ingredient": "Biotin",             "relationship": "helps_with", "target": "hair thinning",        "strength": "medium"},
        {"ingredient": "Keratin",            "relationship": "helps_with", "target": "breakage",             "strength": "high"},
        {"ingredient": "Keratin",            "relationship": "helps_with", "target": "frizz",                "strength": "medium"},
        {"ingredient": "Castor Oil",         "relationship": "helps_with", "target": "hair growth",          "strength": "medium"},
        {"ingredient": "Onion Oil",          "relationship": "helps_with", "target": "hair fall",            "strength": "high"},
        {"ingredient": "Bhringraj",          "relationship": "helps_with", "target": "hair growth",          "strength": "high"},
        {"ingredient": "Bhringraj",          "relationship": "helps_with", "target": "premature graying",    "strength": "medium"},
        # Beard-specific
        {"ingredient": "Argan Oil",          "relationship": "helps_with", "target": "beard dryness",        "strength": "high"},
        {"ingredient": "Argan Oil",          "relationship": "helps_with", "target": "beard itch",           "strength": "medium"},
        {"ingredient": "Jojoba Oil",         "relationship": "helps_with", "target": "beard dryness",        "strength": "high"},
        {"ingredient": "Sweet Almond Oil",   "relationship": "helps_with", "target": "beard softening",      "strength": "high"},
        # Soothing & sensitivity
        {"ingredient": "Centella Asiatica",  "relationship": "helps_with", "target": "inflammation",         "strength": "high"},
        {"ingredient": "Centella Asiatica",  "relationship": "helps_with", "target": "redness",              "strength": "high"},
        {"ingredient": "Aloe Vera",          "relationship": "helps_with", "target": "sunburn",              "strength": "high"},
        {"ingredient": "Aloe Vera",          "relationship": "helps_with", "target": "redness",              "strength": "medium"},
        {"ingredient": "Oat Extract",        "relationship": "helps_with", "target": "sensitivity",          "strength": "high"},
        {"ingredient": "Chamomile Extract",  "relationship": "helps_with", "target": "redness",              "strength": "medium"},
        # Exfoliation
        {"ingredient": "Glycolic Acid",      "relationship": "helps_with", "target": "dull skin",            "strength": "high"},
        {"ingredient": "Glycolic Acid",      "relationship": "helps_with", "target": "uneven texture",       "strength": "high"},
        {"ingredient": "Lactic Acid",        "relationship": "helps_with", "target": "dullness",             "strength": "medium"},
        {"ingredient": "Lactic Acid",        "relationship": "helps_with", "target": "dryness",              "strength": "medium"},
        {"ingredient": "Mandelic Acid",      "relationship": "helps_with", "target": "hyperpigmentation",    "strength": "medium"},
        {"ingredient": "Azelaic Acid",       "relationship": "helps_with", "target": "acne",                 "strength": "medium"},
        {"ingredient": "Azelaic Acid",       "relationship": "helps_with", "target": "rosacea",              "strength": "medium"},
        # Antioxidants
        {"ingredient": "Vitamin E",          "relationship": "helps_with", "target": "oxidative stress",     "strength": "high"},
        {"ingredient": "Ferulic Acid",       "relationship": "helps_with", "target": "free radical damage",  "strength": "high"},
        {"ingredient": "Green Tea Extract",  "relationship": "helps_with", "target": "oxidative stress",     "strength": "high"},
        {"ingredient": "Pomegranate Extract","relationship": "helps_with", "target": "aging",                "strength": "medium"},
        # Ingredient conflicts (avoid layering in same routine session)
        {"ingredient": "Retinol",            "relationship": "conflicts_with", "target": "Glycolic Acid",    "severity": "high",   "note": "Over-exfoliation and barrier damage; alternate days"},
        {"ingredient": "Retinol",            "relationship": "conflicts_with", "target": "Lactic Acid",      "severity": "high",   "note": "Lactic acid + retinol = over-exfoliation; use on alternate nights"},
        {"ingredient": "Retinol",            "relationship": "conflicts_with", "target": "Salicylic Acid",   "severity": "high",   "note": "Double exfoliant; use BHA in AM and retinol in PM"},
        {"ingredient": "Retinol",            "relationship": "conflicts_with", "target": "Benzoyl Peroxide", "severity": "high",   "note": "Benzoyl peroxide oxidises retinol, rendering it ineffective"},
        {"ingredient": "Retinol",            "relationship": "conflicts_with", "target": "Vitamin C",        "severity": "medium", "note": "Different pH optima; use Vitamin C in AM and retinol in PM"},
        {"ingredient": "Benzoyl Peroxide",   "relationship": "conflicts_with", "target": "Vitamin C",        "severity": "high",   "note": "BP oxidises ascorbic acid; both lose efficacy when layered"},
        {"ingredient": "Vitamin C",          "relationship": "conflicts_with", "target": "Niacinamide",      "severity": "medium", "note": "High-concentration mix may cause flushing; use sequentially"},
        {"ingredient": "Glycolic Acid",      "relationship": "conflicts_with", "target": "Salicylic Acid",   "severity": "medium", "note": "Double-acid combo risks barrier disruption; one exfoliant per session"},
        {"ingredient": "Tea Tree Oil",       "relationship": "conflicts_with", "target": "Benzoyl Peroxide", "severity": "high",   "note": "Combined causes severe dryness; use only one acne active at a time"},
        # Ingredient synergies (work better together)
        {"ingredient": "Vitamin C",          "relationship": "synergizes_with", "target": "Vitamin E",       "synergy_score": 0.95, "note": "Classic antioxidant duo; Vitamin E stabilises Vitamin C"},
        {"ingredient": "Vitamin C",          "relationship": "synergizes_with", "target": "Ferulic Acid",    "synergy_score": 0.95, "note": "Ferulic acid doubles photoprotective efficacy of Vitamin C"},
        {"ingredient": "Niacinamide",        "relationship": "synergizes_with", "target": "Salicylic Acid",  "synergy_score": 0.92, "note": "Niacinamide soothes irritation BHA causes; acne + pore-control combo"},
        {"ingredient": "Hyaluronic Acid",    "relationship": "synergizes_with", "target": "Ceramides",       "synergy_score": 0.93, "note": "Humectant + barrier lipid = optimal moisture retention"},
        {"ingredient": "Retinol",            "relationship": "synergizes_with", "target": "Ceramides",       "synergy_score": 0.90, "note": "Ceramides repair the dryness retinol causes — essential pairing"},
        {"ingredient": "Zinc Oxide",         "relationship": "synergizes_with", "target": "Titanium Dioxide","synergy_score": 0.97, "note": "Full-spectrum UVA+UVB mineral sun protection together"},
        {"ingredient": "Alpha Arbutin",      "relationship": "synergizes_with", "target": "Tranexamic Acid", "synergy_score": 0.90, "note": "Dual melanin-suppression for melasma and PIH"},
        {"ingredient": "Biotin",             "relationship": "synergizes_with", "target": "Keratin",         "synergy_score": 0.87, "note": "Biotin supports keratin production; the hair-strength duo"},
    ]
    return records


# ─────────────────────────────────────────────────────────────────────────────
# CSV flattening helper
# ─────────────────────────────────────────────────────────────────────────────

def _flatten_for_csv(product: dict[str, Any]) -> dict[str, Any]:
    """Convert list fields to pipe-separated strings for CSV export."""
    flat = dict(product)
    list_fields = [
        "key_ingredients", "benefits", "concerns_targeted",
        "skin_types", "hair_types", "tags", "related_product_ids",
    ]
    for field in list_fields:
        flat[field] = " | ".join(flat[field]) if flat[field] else ""
    return flat


# ─────────────────────────────────────────────────────────────────────────────
# Save helpers
# ─────────────────────────────────────────────────────────────────────────────

def save_products_json(products: list[dict[str, Any]]) -> Path:
    path = RAW_DIR / "products.json"
    path.write_text(json.dumps(products, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def save_products_csv(products: list[dict[str, Any]]) -> Path:
    path = RAW_DIR / "products.csv"
    if not products:
        return path

    flat_products = [_flatten_for_csv(p) for p in products]
    fieldnames = list(flat_products[0].keys())

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flat_products)

    return path


def save_product_relationships(
    relationships: list[dict[str, Any]],
) -> Path:
    path = RAW_DIR / "product_relationships.json"
    path.write_text(json.dumps(relationships, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def save_ingredient_relationships(
    relationships: list[dict[str, Any]],
) -> Path:
    path = RAW_DIR / "ingredient_relationships.json"
    path.write_text(json.dumps(relationships, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    print("Generating personal care products...")

    # Step 1: Generate all products
    products = generate_all_products()
    print(f"  Generated {len(products)} products across {len(CATEGORY_PLAN)} categories.")

    # Step 2: Second pass — populate related IDs
    products = populate_related_ids(products)

    # Step 3: Generate relationship graphs
    product_rels = generate_product_relationships(products)
    ingredient_rels = generate_ingredient_relationships()
    print(f"  Generated {len(product_rels)} product relationships.")
    print(f"  Generated {len(ingredient_rels)} ingredient relationships.")

    # Step 4: Save all outputs
    p1 = save_products_json(products)
    p2 = save_products_csv(products)
    p3 = save_product_relationships(product_rels)
    p4 = save_ingredient_relationships(ingredient_rels)

    print(f"  Saved: {p1}")
    print(f"  Saved: {p2}")
    print(f"  Saved: {p3}")
    print(f"  Saved: {p4}")
    print("Done.")


if __name__ == "__main__":
    main()
