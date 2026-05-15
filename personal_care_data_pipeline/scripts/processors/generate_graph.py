"""
generate_graph.py
=================
Generates graph_nodes.json and graph_edges.json for GraphRAG.

Reads all source data from RAW_DIR and builds a knowledge graph with
typed nodes (Product, Ingredient, Concern, Benefit, Brand, Category,
SkinType, HairType, Routine, FAQ) and typed, weighted edges.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import json
import uuid
from typing import Any

from config.settings import RAW_DIR, GRAPH_DIR, SEED


# ── Helpers ────────────────────────────────────────────────────────────────────

def _uid() -> str:
    """Return a new deterministic-ish UUID string."""
    return str(uuid.uuid4())


def _load_json(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _load_json_safe(path: Path) -> list[dict]:
    """Return empty list if the file doesn't exist."""
    if not path.exists():
        return []
    return _load_json(path)


# ── Ingredient → Concern semantic mapping ──────────────────────────────────────

INGREDIENT_CONCERN_MAP: dict[str, list[str]] = {
    "Salicylic Acid":       ["acne", "blackheads", "oily_skin", "clogged_pores"],
    "Niacinamide":          ["large_pores", "hyperpigmentation", "oily_skin", "redness", "acne"],
    "Hyaluronic Acid":      ["dry_skin", "dehydration", "fine_lines"],
    "Retinol":              ["wrinkles", "fine_lines", "aging", "uneven_tone"],
    "Vitamin C":            ["hyperpigmentation", "dullness", "aging", "dark_spots"],
    "Zinc Oxide":           ["sun_damage", "acne"],
    "Biotin":               ["hair_fall", "thinning_hair"],
    "Keratin":              ["frizz", "damaged_hair", "hair_breakage"],
    "Argan Oil":            ["dry_hair", "frizz", "beard_dryness"],
    "Tea Tree Oil":         ["acne", "dandruff", "scalp_issues"],
    "Glycolic Acid":        ["dullness", "aging", "hyperpigmentation", "uneven_tone"],
    "Ceramides":            ["dry_skin", "barrier_damage", "eczema"],
    "Peptides":             ["aging", "fine_lines", "sagging"],
    "Caffeine":             ["dark_circles", "puffiness"],
    "Kojic Acid":           ["hyperpigmentation", "dark_spots", "melasma"],
    "Azelaic Acid":         ["acne", "rosacea", "hyperpigmentation"],
    "Alpha Arbutin":        ["hyperpigmentation", "dark_spots"],
    "Zinc Pyrithione":      ["dandruff", "scalp_flaking"],
    "CICA (Centella Asiatica)": ["redness", "irritation", "sensitive_skin"],
    "CICA":                 ["redness", "irritation", "sensitive_skin"],
    "Aloe Vera":            ["irritation", "sunburn", "dry_skin"],
    "Shea Butter":          ["dry_skin", "eczema", "rough_skin"],
    "Rosehip Oil":          ["scars", "aging", "hyperpigmentation"],
    "Panthenol (Vitamin B5)": ["dry_skin", "damaged_hair"],
    "Panthenol":            ["dry_skin", "damaged_hair"],
    "Lactic Acid":          ["dry_skin", "dullness", "uneven_tone"],
    "Collagen":             ["aging", "sagging", "wrinkles"],
    "Tranexamic Acid":      ["hyperpigmentation", "melasma", "dark_spots"],
    "Mandelic Acid":        ["acne", "hyperpigmentation", "uneven_tone"],
    "Jojoba Oil":           ["dry_skin", "oily_skin", "beard_dryness"],
    "Ketoconazole":         ["dandruff", "scalp_flaking", "scalp_issues"],
}

# ── Ingredient conflict pairs ──────────────────────────────────────────────────
# (ingredient_id_a, ingredient_id_b, reason, severity)
# Severity: "high" = avoid entirely, "medium" = use at different times/days
INGREDIENT_CONFLICTS: list[tuple[str, str, str, str]] = [
    ("ing_retinol",          "ing_glycolic_acid",    "AHA lowers skin pH too far for retinol; combined use causes over-exfoliation and barrier damage",          "high"),
    ("ing_retinol",          "ing_lactic_acid",      "Lactic acid + retinol = over-exfoliation risk; alternate nights instead",                                   "high"),
    ("ing_retinol",          "ing_salicylic_acid",   "Both exfoliants; layering causes irritation — use BHA in AM and retinol in PM",                             "high"),
    ("ing_retinol",          "ing_benzoyl_peroxide", "Benzoyl peroxide oxidises retinol, rendering it ineffective",                                                "high"),
    ("ing_retinol",          "ing_vitamin_c",        "Different pH optima: Vitamin C requires low pH, retinol works at neutral — use VC in AM and retinol in PM", "medium"),
    ("ing_retinol",          "ing_mandelic_acid",    "Mandelic acid + retinol = compounded exfoliation; use on alternate nights",                                  "medium"),
    ("ing_benzoyl_peroxide", "ing_vitamin_c",        "Benzoyl peroxide oxidises ascorbic acid, both lose efficacy when layered",                                   "high"),
    ("ing_benzoyl_peroxide", "ing_retinal",          "Retinaldehyde oxidised by benzoyl peroxide; use at separate times",                                          "high"),
    ("ing_vitamin_c",        "ing_niacinamide",      "At >10% concentrations together may form niacin-ascorbic acid complex causing temporary flushing",           "medium"),
    ("ing_glycolic_acid",    "ing_salicylic_acid",   "Double-acid combination at high concentrations risks barrier disruption; keep to one exfoliant per session", "medium"),
    ("ing_lactic_acid",      "ing_salicylic_acid",   "Combining AHA+BHA at full strength in one routine risks over-exfoliation; use on alternate days",            "medium"),
    ("ing_tea_tree_oil",     "ing_benzoyl_peroxide", "Combined application causes severe dryness and irritation — use only one acne active at a time",             "high"),
    ("ing_retinol",          "ing_azelaic_acid",     "Can be combined at low retinol concentrations, but high-strength combination increases irritation risk",      "medium"),
    ("ing_vitamin_c",        "ing_glycolic_acid",    "Both low-pH actives compete; apply Vitamin C serum first and wait 20 min, or use on alternate AM routines",  "medium"),
]

# ── Ingredient synergy pairs ───────────────────────────────────────────────────
# (ingredient_id_a, ingredient_id_b, reason, synergy_score 0-1)
INGREDIENT_SYNERGIES: list[tuple[str, str, str, float]] = [
    ("ing_vitamin_c",       "ing_vitamin_e",        "Classic antioxidant duo: Vitamin E stabilises Vitamin C and they regenerate each other",                   0.95),
    ("ing_vitamin_c",       "ing_ferulic_acid",     "Ferulic acid doubles photoprotective efficacy of Vitamin C and prevents oxidation",                        0.95),
    ("ing_vitamin_c",       "ing_alpha_arbutin",    "Dual melanin-inhibition pathway creates stronger brightening effect than either alone",                    0.88),
    ("ing_vitamin_c",       "ing_niacinamide",      "Brightening stack at standard (<10%) concentrations; complement rather than compete",                      0.82),
    ("ing_niacinamide",     "ing_salicylic_acid",   "Niacinamide soothes the mild irritation that BHA causes; acne-control + pore-minimising combo",            0.92),
    ("ing_niacinamide",     "ing_hyaluronic_acid",  "Hydration + sebum regulation; suitable for oily-dehydrated skin",                                          0.88),
    ("ing_niacinamide",     "ing_ceramides",        "Barrier reinforcement + sebum control — ideal for sensitive or combination skin",                           0.88),
    ("ing_hyaluronic_acid", "ing_ceramides",        "Humectant (draws water) + occlusive/barrier lipid = optimal moisture retention",                            0.93),
    ("ing_hyaluronic_acid", "ing_glycerin",         "Dual humectant stack: different molecular weights reach different skin layers",                             0.87),
    ("ing_hyaluronic_acid", "ing_panthenol",        "Hydration + soothing + barrier; classic gentle combination for all skin types",                             0.85),
    ("ing_retinol",         "ing_peptides",         "Anti-aging synergy: retinol drives cell turnover, peptides signal collagen production",                     0.92),
    ("ing_retinol",         "ing_ceramides",        "Ceramides repair the dryness and barrier disruption retinol causes — essential pairing",                    0.90),
    ("ing_retinol",         "ing_bakuchiol",        "Bakuchiol + low-strength retinol is gentler and synergistic for anti-aging in sensitive skin",              0.82),
    ("ing_zinc_oxide",      "ing_titanium_dioxide", "Together provide full-spectrum UVA+UVB mineral sun protection",                                             0.97),
    ("ing_ceramides",       "ing_panthenol",        "Barrier repair stack: ceramides restore lipid matrix, panthenol aids healing",                              0.88),
    ("ing_ceramides",       "ing_cica",             "Sensitive skin gold standard: barrier repair + anti-inflammatory soothing",                                 0.88),
    ("ing_caffeine",        "ing_vitamin_c",        "Eye-area combo: Vitamin C brightens pigmentation, caffeine depuffs; effective for all dark-circle causes",  0.85),
    ("ing_alpha_arbutin",   "ing_tranexamic_acid",  "Dual melanin-suppression for melasma and PIH — complementary pathways",                                    0.90),
    ("ing_salicylic_acid",  "ing_tea_tree_oil",     "BHA clears pores, Tea Tree kills acne bacteria; together at low concentrations they potentiate acne action", 0.83),
    ("ing_biotin",          "ing_keratin",          "Biotin supports keratin production; topical keratin + oral/topical biotin is the hair-strength duo",        0.87),
    ("ing_argan_oil",       "ing_keratin",          "Keratin repairs structure, Argan Oil smooths cuticle and adds shine — frizz-control pair",                  0.88),
    ("ing_glycerin",        "ing_ceramides",        "Glycerin draws moisture in, ceramides seal it — classic barrier + humectant combination",                   0.90),
]

# ── Seasonal product category mapping ─────────────────────────────────────────
# Maps season names to product properties that signal suitability
SEASONAL_SIGNALS: dict[str, dict[str, list[str]]] = {
    "summer": {
        "subcategories": ["Sunscreen SPF30", "Sunscreen SPF50", "After Sun", "Toner"],
        "tag_fragments":  ["spf", "sunscreen", "lightweight", "oil-free", "gel", "water-based", "non-greasy", "matte"],
    },
    "winter": {
        "subcategories": ["Body Lotion", "Hair Mask", "Hand Cream"],
        "tag_fragments":  ["ceramide", "shea-butter", "nourishing", "rich-cream", "barrier", "overnight", "deep-moisture", "thick"],
    },
    "monsoon": {
        "subcategories": ["Anti-Dandruff", "Hair Serum"],
        "tag_fragments":  ["anti-dandruff", "anti-frizz", "waterproof", "scalp-care", "frizz-control", "humidity"],
    },
}

# ── Routine extras: level, season, time ───────────────────────────────────────
# Maps routine_id → {level, season, time_minutes}
ROUTINE_EXTRAS: dict[str, dict[str, Any]] = {
    "routine_001": {"level": "beginner",     "season": "all",     "time_minutes": 5},
    "routine_002": {"level": "intermediate", "season": "all",     "time_minutes": 10},
    "routine_003": {"level": "advanced",     "season": "all",     "time_minutes": 15},
    "routine_004": {"level": "intermediate", "season": "summer",  "time_minutes": 10},
    "routine_005": {"level": "beginner",     "season": "winter",  "time_minutes": 8},
    "routine_006": {"level": "beginner",     "season": "all",     "time_minutes": 5},
    "routine_007": {"level": "beginner",     "season": "all",     "time_minutes": 8},
    "routine_008": {"level": "intermediate", "season": "all",     "time_minutes": 10},
    "routine_009": {"level": "intermediate", "season": "all",     "time_minutes": 8},
    "routine_010": {"level": "advanced",     "season": "summer",  "time_minutes": 15},
    "routine_011": {"level": "intermediate", "season": "all",     "time_minutes": 10},
    "routine_012": {"level": "intermediate", "season": "all",     "time_minutes": 10},
    "routine_013": {"level": "intermediate", "season": "all",     "time_minutes": 12},
    "routine_014": {"level": "beginner",     "season": "summer",  "time_minutes": 5},
    "routine_015": {"level": "intermediate", "season": "all",     "time_minutes": 10},
    "routine_016": {"level": "intermediate", "season": "winter",  "time_minutes": 12},
    "routine_017": {"level": "advanced",     "season": "all",     "time_minutes": 10},
    "routine_018": {"level": "beginner",     "season": "all",     "time_minutes": 3},
    "routine_019": {"level": "advanced",     "season": "summer",  "time_minutes": 15},
    "routine_020": {"level": "beginner",     "season": "winter",  "time_minutes": 8},
    "routine_021": {"level": "intermediate", "season": "all",     "time_minutes": 20},
    "routine_022": {"level": "intermediate", "season": "monsoon", "time_minutes": 15},
    "routine_023": {"level": "intermediate", "season": "winter",  "time_minutes": 25},
    "routine_024": {"level": "intermediate", "season": "monsoon", "time_minutes": 15},
    "routine_025": {"level": "beginner",     "season": "monsoon", "time_minutes": 10},
    "routine_026": {"level": "advanced",     "season": "all",     "time_minutes": 30},
    "routine_027": {"level": "intermediate", "season": "all",     "time_minutes": 25},
    "routine_028": {"level": "intermediate", "season": "all",     "time_minutes": 20},
    "routine_029": {"level": "beginner",     "season": "all",     "time_minutes": 15},
    "routine_030": {"level": "intermediate", "season": "all",     "time_minutes": 15},
    "routine_031": {"level": "beginner",     "season": "all",     "time_minutes": 5},
    "routine_032": {"level": "intermediate", "season": "all",     "time_minutes": 10},
    "routine_033": {"level": "beginner",     "season": "winter",  "time_minutes": 5},
    "routine_034": {"level": "intermediate", "season": "summer",  "time_minutes": 10},
    "routine_035": {"level": "intermediate", "season": "all",     "time_minutes": 10},
    "routine_036": {"level": "beginner",     "season": "all",     "time_minutes": 3},
    "routine_037": {"level": "beginner",     "season": "all",     "time_minutes": 5},
    "routine_038": {"level": "advanced",     "season": "all",     "time_minutes": 20},
    "routine_039": {"level": "advanced",     "season": "all",     "time_minutes": 25},
    "routine_040": {"level": "beginner",     "season": "all",     "time_minutes": 5},
}

# ── Co-purchase complementary category pairs ──────────────────────────────────
# (category_a, category_b, weight, reason)
CO_PURCHASE_PAIRS: list[tuple[str, str, float, str]] = [
    ("Cleanser",     "Moisturizer",    0.90, "Cleanse-and-moisturise is the core routine pair"),
    ("Cleanser",     "Toner",          0.85, "Toner is applied directly after cleanser"),
    ("Serum",        "Moisturizer",    0.92, "Serum and moisturiser are layered together"),
    ("Sunscreen",    "Cleanser",       0.80, "Daily SPF users need a good evening cleanser"),
    ("Sunscreen",    "Moisturizer",    0.78, "Sunscreen often replaces or pairs with moisturiser"),
    ("Shampoo",      "Conditioner",    0.95, "Core hair-wash duo always purchased together"),
    ("Shampoo",      "Hair Oil",       0.82, "Pre-wash oil treatment paired with shampoo"),
    ("Hair Serum",   "Conditioner",    0.85, "Post-wash serum complements conditioner step"),
    ("Eye Cream",    "Serum",          0.80, "Face serum and eye cream applied in same routine"),
    ("Face Mask",    "Moisturizer",    0.75, "Mask followed by moisturiser for sealing benefits"),
    ("Beard Oil",    "Cleanser",       0.88, "Beard wash + beard oil is the essential grooming duo"),
    ("Beard Oil",    "Moisturizer",    0.75, "Beard oil + face moisturiser for skin under beard"),
    ("Body Lotion",  "Body Scrub",     0.82, "Scrub + moisturise is the body-care routine pair"),
    ("Lip Care",     "Cleanser",       0.70, "Lip care is part of a complete face care routine"),
    ("Hair Mask",    "Shampoo",        0.90, "Hair mask used on wash days alongside shampoo"),
]

INGREDIENT_BENEFIT_MAP: dict[str, list[str]] = {
    "Salicylic Acid":       ["exfoliation", "pore_minimizing", "acne_fighting"],
    "Niacinamide":          ["brightening", "pore_minimizing", "oil_control"],
    "Hyaluronic Acid":      ["hydration", "plumping", "moisture_retention"],
    "Retinol":              ["anti_aging", "cell_turnover", "firming"],
    "Vitamin C":            ["brightening", "antioxidant", "collagen_synthesis"],
    "Zinc Oxide":           ["sun_protection", "anti_inflammatory"],
    "Biotin":               ["hair_strengthening", "growth_support"],
    "Keratin":              ["smoothing", "strengthening", "frizz_control"],
    "Argan Oil":            ["nourishing", "moisturizing", "shine_enhancing"],
    "Tea Tree Oil":         ["antimicrobial", "anti_inflammatory", "purifying"],
    "Glycolic Acid":        ["exfoliation", "brightening", "resurfacing"],
    "Ceramides":            ["barrier_repair", "moisturizing", "protective"],
    "Peptides":             ["firming", "anti_aging", "collagen_stimulation"],
    "Caffeine":             ["de_puffing", "energizing", "circulation_boost"],
    "Kojic Acid":           ["brightening", "depigmentation"],
    "Azelaic Acid":         ["anti_inflammatory", "brightening", "anti_bacterial"],
    "Alpha Arbutin":        ["brightening", "depigmentation", "even_tone"],
    "Zinc Pyrithione":      ["dandruff_control", "scalp_health"],
    "CICA (Centella Asiatica)": ["soothing", "healing", "anti_inflammatory"],
    "Aloe Vera":            ["soothing", "cooling", "hydration"],
    "Shea Butter":          ["deep_moisturizing", "softening", "nourishing"],
    "Rosehip Oil":          ["regenerating", "nourishing", "brightening"],
    "Panthenol (Vitamin B5)": ["moisturizing", "healing", "softening"],
    "Lactic Acid":          ["gentle_exfoliation", "moisturizing", "brightening"],
    "Collagen":             ["firming", "plumping", "anti_aging"],
}


# ── Inline Routine Generation ──────────────────────────────────────────────────

def _generate_routines() -> list[dict]:
    """Return 40 routine definitions inline."""
    routines = [
        # SKIN ROUTINES
        {
            "id": f"routine_{i+1:03d}",
            "name": name,
            "skin_type": skin_type,
            "hair_type": hair_type,
            "steps": steps,
            "frequency": frequency,
            "concern": concern,
            "product_categories": product_categories,
        }
        for i, (name, skin_type, hair_type, steps, frequency, concern, product_categories) in enumerate([
            (
                "Basic 3-Step Morning Routine for Oily Skin",
                "oily", None,
                ["Step 1: Gel cleanser", "Step 2: Oil-free moisturizer", "Step 3: Broad-spectrum SPF 50 sunscreen"],
                "daily_morning", "oily_skin",
                ["Cleanser", "Moisturizer", "Sunscreen"],
            ),
            (
                "Acne-Fighting Routine",
                "acne_prone", None,
                ["Step 1: Salicylic acid cleanser", "Step 2: Niacinamide serum", "Step 3: Oil-free moisturizer", "Step 4: SPF 50 sunscreen"],
                "daily_am_pm", "acne",
                ["Cleanser", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Anti-Aging Night Routine",
                "normal", None,
                ["Step 1: Gentle cleanser", "Step 2: Vitamin C serum", "Step 3: Retinol treatment", "Step 4: Ceramide moisturizer"],
                "daily_night", "aging",
                ["Cleanser", "Serum", "Treatments/Spot", "Moisturizer"],
            ),
            (
                "Brightening Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Vitamin C serum", "Step 3: Niacinamide toner", "Step 4: SPF 50 sunscreen"],
                "daily_morning", "hyperpigmentation",
                ["Cleanser", "Serum", "Toner", "Sunscreen"],
            ),
            (
                "Hydrating Routine for Dry Skin",
                "dry", None,
                ["Step 1: Cream cleanser", "Step 2: Hyaluronic acid serum", "Step 3: Ceramide moisturizer", "Step 4: SPF sunscreen"],
                "daily_am_pm", "dry_skin",
                ["Cleanser", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Beginner Skincare Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Basic moisturizer", "Step 3: SPF sunscreen"],
                "daily_morning", "general",
                ["Cleanser", "Moisturizer", "Sunscreen"],
            ),
            (
                "Sensitive Skin Calming Routine",
                "sensitive", None,
                ["Step 1: Fragrance-free cleanser", "Step 2: CICA serum", "Step 3: Ceramide moisturizer", "Step 4: Mineral SPF"],
                "daily_am_pm", "redness",
                ["Cleanser", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Dark Circle Treatment Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Vitamin C eye cream", "Step 3: Caffeine eye serum", "Step 4: Moisturizer"],
                "daily_am_pm", "dark_circles",
                ["Cleanser", "Eye Cream", "Serum", "Moisturizer"],
            ),
            (
                "Combination Skin Balancing Routine",
                "combination", None,
                ["Step 1: Balancing cleanser", "Step 2: Niacinamide toner", "Step 3: Lightweight gel moisturizer", "Step 4: SPF"],
                "daily_morning", "combination_skin",
                ["Cleanser", "Toner", "Moisturizer", "Sunscreen"],
            ),
            (
                "Hyperpigmentation Correction Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Alpha arbutin serum", "Step 3: Vitamin C serum", "Step 4: Kojic acid moisturizer", "Step 5: SPF 50+"],
                "daily_morning", "hyperpigmentation",
                ["Cleanser", "Serum", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Pore Minimizing Routine",
                "oily", None,
                ["Step 1: BHA cleanser", "Step 2: Niacinamide toner", "Step 3: Clay mask (2x/week)", "Step 4: Oil-free moisturizer"],
                "daily_am_pm", "large_pores",
                ["Cleanser", "Toner", "Face Mask", "Moisturizer"],
            ),
            (
                "Redness Reduction Routine",
                "sensitive", None,
                ["Step 1: Gentle cleanser", "Step 2: Azelaic acid serum", "Step 3: CICA moisturizer", "Step 4: Mineral SPF"],
                "daily_am_pm", "rosacea",
                ["Cleanser", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Exfoliating Weekly Routine",
                "all", None,
                ["Step 1: Cleanser", "Step 2: AHA/BHA exfoliant (2x/week)", "Step 3: Hydrating serum", "Step 4: Rich moisturizer"],
                "weekly_2x", "dullness",
                ["Cleanser", "Face Scrub", "Serum", "Moisturizer"],
            ),
            (
                "Sunscreen-First Daily Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Antioxidant serum", "Step 3: Moisturizer", "Step 4: SPF 50 PA++++"],
                "daily_morning", "sun_damage",
                ["Cleanser", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Anti-Dullness Glow Routine",
                "dull", None,
                ["Step 1: Enzyme cleanser", "Step 2: Glycolic acid toner", "Step 3: Vitamin C serum", "Step 4: Brightening moisturizer"],
                "daily_morning", "dullness",
                ["Cleanser", "Toner", "Serum", "Moisturizer"],
            ),
            (
                "Barrier Repair Night Routine",
                "dry", None,
                ["Step 1: Oil cleanser", "Step 2: Gentle foam cleanser", "Step 3: Ceramide serum", "Step 4: Thick moisturizer"],
                "daily_night", "barrier_damage",
                ["Cleanser", "Cleanser", "Serum", "Moisturizer"],
            ),
            (
                "Neck and Décolletage Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Retinol serum", "Step 3: Peptide moisturizer", "Step 4: SPF on neck"],
                "daily_am_pm", "aging",
                ["Cleanser", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Minimalist One-Product Glow Routine",
                "all", None,
                ["Step 1: Micellar water", "Step 2: Niacinamide 10% serum", "Step 3: SPF moisturizer"],
                "daily_morning", "general",
                ["Cleanser", "Serum", "Moisturizer"],
            ),
            (
                "Melasma Management Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Tranexamic acid serum", "Step 3: Kojic acid cream", "Step 4: SPF 50+++ (reapply every 2h)"],
                "daily_morning", "melasma",
                ["Cleanser", "Serum", "Moisturizer", "Sunscreen"],
            ),
            (
                "Eczema-Prone Skin Routine",
                "sensitive", None,
                ["Step 1: Soap-free cleanser", "Step 2: Colloidal oat moisturizer", "Step 3: Ceramide cream", "Step 4: Mineral sunscreen"],
                "daily_am_pm", "eczema",
                ["Cleanser", "Moisturizer", "Moisturizer", "Sunscreen"],
            ),
            # HAIR ROUTINES
            (
                "Hair Fall Prevention Routine",
                None, "all_hair",
                ["Step 1: Biotin shampoo", "Step 2: Scalp-stimulating mask (1x/week)", "Step 3: Light hair oil pre-wash"],
                "weekly_3x", "hair_fall",
                ["Shampoo", "Face Mask", "Hair Oil"],
            ),
            (
                "Anti-Dandruff Hair Routine",
                None, "all_hair",
                ["Step 1: Zinc pyrithione shampoo", "Step 2: Scalp serum with salicylic acid", "Step 3: Light conditioner"],
                "weekly_3x", "dandruff",
                ["Shampoo", "Hair Serum", "Conditioner"],
            ),
            (
                "Dry Hair Deep Nourishment Routine",
                None, "dry_hair",
                ["Step 1: Sulfate-free shampoo", "Step 2: Deep conditioning mask", "Step 3: Argan oil leave-in"],
                "weekly_2x", "dry_hair",
                ["Shampoo", "Conditioner", "Hair Oil"],
            ),
            (
                "Frizz Control Routine",
                None, "all_hair",
                ["Step 1: Smoothing shampoo", "Step 2: Keratin conditioner", "Step 3: Anti-frizz serum"],
                "weekly_2x", "frizz",
                ["Shampoo", "Conditioner", "Hair Serum"],
            ),
            (
                "Oily Scalp Routine",
                None, "oily_scalp",
                ["Step 1: Clarifying shampoo", "Step 2: Lightweight conditioner (ends only)", "Step 3: Scalp toner"],
                "daily_or_alternate", "oily_scalp",
                ["Shampoo", "Conditioner", "Hair Serum"],
            ),
            (
                "Damaged Hair Repair Routine",
                None, "damaged_hair",
                ["Step 1: Protein shampoo", "Step 2: Keratin mask (2x/week)", "Step 3: Hair oil for ends"],
                "weekly_2x", "damaged_hair",
                ["Shampoo", "Conditioner", "Hair Oil"],
            ),
            (
                "Curly Hair Moisture Routine",
                None, "curly_hair",
                ["Step 1: Co-wash or gentle shampoo", "Step 2: Rich curl conditioner", "Step 3: Curl-defining cream"],
                "weekly_2x", "dry_hair",
                ["Shampoo", "Conditioner", "Hair Serum"],
            ),
            (
                "Scalp Detox Routine",
                None, "all_hair",
                ["Step 1: Scalp scrub (1x/week)", "Step 2: Clarifying shampoo", "Step 3: Nourishing conditioner"],
                "weekly_1x", "scalp_issues",
                ["Face Scrub", "Shampoo", "Conditioner"],
            ),
            (
                "Split End Prevention Routine",
                None, "all_hair",
                ["Step 1: Gentle shampoo", "Step 2: Strengthening conditioner", "Step 3: Split-end serum"],
                "weekly_2x", "split_ends",
                ["Shampoo", "Conditioner", "Hair Serum"],
            ),
            (
                "Hair Thinning Volumizing Routine",
                None, "thin_hair",
                ["Step 1: Volumizing shampoo", "Step 2: Lightweight conditioner", "Step 3: Biotin scalp serum"],
                "weekly_3x", "thinning_hair",
                ["Shampoo", "Conditioner", "Hair Serum"],
            ),
            # BEARD ROUTINES
            (
                "Basic Beard Grooming Routine",
                None, "beard",
                ["Step 1: Beard wash", "Step 2: Beard oil", "Step 3: Beard balm"],
                "daily", "beard_dryness",
                ["Cleanser", "Beard Oil", "Moisturizer"],
            ),
            (
                "Beard Growth Routine",
                None, "beard",
                ["Step 1: Gentle face wash", "Step 2: Castor oil massage on beard", "Step 3: Beard serum with redensyl"],
                "daily_night", "patchy_beard",
                ["Cleanser", "Beard Oil", "Hair Serum"],
            ),
            # BODY CARE ROUTINES
            (
                "Daily Body Moisturizing Routine",
                "all", None,
                ["Step 1: Moisturizing body wash", "Step 2: Body lotion (apply while damp)", "Step 3: Body SPF for exposed areas"],
                "daily", "dry_skin",
                ["Cleanser", "Body Lotion", "Sunscreen"],
            ),
            (
                "Body Brightening Routine",
                "all", None,
                ["Step 1: Exfoliating body scrub (2x/week)", "Step 2: Vitamin C body lotion", "Step 3: SPF on arms and legs"],
                "weekly_2x", "hyperpigmentation",
                ["Face Scrub", "Body Lotion", "Sunscreen"],
            ),
            (
                "Stretch Mark Care Routine",
                "all", None,
                ["Step 1: Gentle cleanser", "Step 2: Rosehip oil massage", "Step 3: Shea butter body cream"],
                "daily_night", "stretch_marks",
                ["Cleanser", "Hair Oil", "Body Lotion"],
            ),
            # LIP CARE ROUTINES
            (
                "Lip Care Routine",
                "all", None,
                ["Step 1: Honey lip scrub (2x/week)", "Step 2: Lip balm with SPF", "Step 3: Night lip mask"],
                "daily", "dry_skin",
                ["Face Scrub", "Lip Care", "Lip Care"],
            ),
            # EYE CARE ROUTINES
            (
                "Under-Eye De-Puffing Morning Routine",
                "all", None,
                ["Step 1: Cold water splash", "Step 2: Caffeine eye serum", "Step 3: SPF eye cream"],
                "daily_morning", "puffiness",
                ["Eye Cream", "Eye Cream", "Sunscreen"],
            ),
            (
                "Complete Anti-Aging Regimen",
                "mature", None,
                ["Step 1: Gentle cleanser", "Step 2: Vitamin C serum", "Step 3: Retinol (PM only)", "Step 4: Peptide eye cream", "Step 5: Rich ceramide moisturizer", "Step 6: SPF (AM only)"],
                "daily_am_pm", "aging",
                ["Cleanser", "Serum", "Treatments/Spot", "Eye Cream", "Moisturizer", "Sunscreen"],
            ),
            (
                "Glass Skin Routine (Korean-Inspired)",
                "all", None,
                ["Step 1: Oil cleanser", "Step 2: Foam cleanser", "Step 3: Hydrating toner", "Step 4: Essence", "Step 5: Serum", "Step 6: Sheet mask (3x/week)", "Step 7: Moisturizer"],
                "daily_am_pm", "dullness",
                ["Cleanser", "Cleanser", "Toner", "Serum", "Serum", "Face Mask", "Moisturizer"],
            ),
            (
                "Quick 5-Minute Night Routine",
                "all", None,
                ["Step 1: Micellar cleanser", "Step 2: Retinol serum (PM)", "Step 3: Night moisturizer"],
                "daily_night", "aging",
                ["Cleanser", "Serum", "Moisturizer"],
            ),
        ])
    ]
    return routines


# ── Node Builders ──────────────────────────────────────────────────────────────

def build_product_nodes(products: list[dict]) -> list[dict]:
    nodes = []
    for p in products:
        nodes.append({
            "id": p["id"],
            "label": p["name"],
            "type": "Product",
            "properties": {
                "name": p["name"],
                "brand": p["brand"],
                "category": p["category"],
                "subcategory": p.get("subcategory", ""),
                "price_inr": p.get("price_inr", 0),
                "rating": p.get("rating", 0.0),
            },
        })
    return nodes


def build_ingredient_nodes(ingredients: list[dict]) -> list[dict]:
    nodes = []
    for ing in ingredients:
        nodes.append({
            "id": ing["id"],
            "label": ing["name"],
            "type": "Ingredient",
            "properties": {
                "name": ing["name"],
                "inci_name": ing.get("inci_name", ing["name"]),
                "concerns_addressed": ing.get("concerns_addressed", []),
                "benefits": ing.get("benefits", []),
                "skin_types": ing.get("skin_types", []),
                "hair_types": ing.get("hair_types", []),
                "safe_for_pregnancy": ing.get("safe_for_pregnancy", None),
                "comedogenic_rating": ing.get("comedogenic_rating", None),
            },
        })
    return nodes


def build_ingredient_nodes_from_products(products: list[dict], existing_ids: set[str]) -> list[dict]:
    """Create lightweight Ingredient nodes for ingredients found in products but not in master data."""
    seen: set[str] = set()
    nodes = []
    for p in products:
        for ing_name in p.get("key_ingredients", []):
            slug = "ing_" + ing_name.lower().replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_")
            if slug in existing_ids or ing_name in seen:
                continue
            seen.add(ing_name)
            nodes.append({
                "id": slug,
                "label": ing_name,
                "type": "Ingredient",
                "properties": {
                    "name": ing_name,
                    "inci_name": ing_name,
                    "concerns_addressed": [],
                    "benefits": [],
                    "skin_types": [],
                    "hair_types": [],
                    "safe_for_pregnancy": None,
                    "comedogenic_rating": None,
                },
            })
            existing_ids.add(slug)
    return nodes


def build_concern_nodes(concerns: list[dict]) -> list[dict]:
    nodes = []
    for c in concerns:
        nodes.append({
            "id": c["id"],
            "label": c["name"],
            "type": "Concern",
            "properties": {
                "name": c["name"],
                "category": c.get("category", ""),
                "description": c.get("description", ""),
            },
        })
    return nodes


def build_benefit_nodes(benefits: list[dict]) -> list[dict]:
    nodes = []
    for b in benefits:
        nodes.append({
            "id": b["id"],
            "label": b["name"],
            "type": "Benefit",
            "properties": {
                "name": b["name"],
                "category": b.get("category", ""),
            },
        })
    return nodes


def build_brand_nodes(brands: list[dict]) -> list[dict]:
    nodes = []
    for b in brands:
        nodes.append({
            "id": b["id"],
            "label": b["name"],
            "type": "Brand",
            "properties": {
                "name": b["name"],
                "origin": b.get("origin", ""),
                "specialty": b.get("specialty", ""),
                "founded_year": b.get("founded_year", None),
                "price_tier": b.get("price_tier", ""),
            },
        })
    return nodes


def build_category_nodes(categories: list[dict]) -> list[dict]:
    nodes = []
    for c in categories:
        nodes.append({
            "id": c["id"],
            "label": c["name"],
            "type": "Category",
            "properties": {
                "name": c["name"],
                "parent": c.get("parent", None),
                "subcategories": c.get("subcategories", []),
            },
        })
    return nodes


def build_skin_type_nodes(skin_types: list[dict]) -> list[dict]:
    nodes = []
    for st in skin_types:
        nodes.append({
            "id": st["id"],
            "label": st["name"],
            "type": "SkinType",
            "properties": {
                "name": st["name"],
                "description": st.get("description", ""),
                "recommended_ingredients": st.get("recommended_ingredients", []),
            },
        })
    return nodes


def build_hair_type_nodes(hair_types: list[dict]) -> list[dict]:
    nodes = []
    for ht in hair_types:
        nodes.append({
            "id": ht["id"],
            "label": ht["name"],
            "type": "HairType",
            "properties": {
                "name": ht["name"],
                "description": ht.get("description", ""),
                "texture": ht.get("texture", ""),
                "recommended_ingredients": ht.get("recommended_ingredients", []),
            },
        })
    return nodes


def build_routine_nodes(routines: list[dict]) -> list[dict]:
    nodes = []
    for r in routines:
        extras = ROUTINE_EXTRAS.get(r["id"], {})
        nodes.append({
            "id": r["id"],
            "label": r["name"],
            "type": "Routine",
            "properties": {
                "name": r["name"],
                "steps": r["steps"],
                "skin_type": r.get("skin_type"),
                "hair_type": r.get("hair_type"),
                "frequency": r["frequency"],
                "concern": r.get("concern", ""),
                "product_categories": r.get("product_categories", []),
                "level": extras.get("level", "intermediate"),
                "season": extras.get("season", "all"),
                "time_minutes": extras.get("time_minutes", 10),
            },
        })
    return nodes


def build_faq_nodes(faqs: list[dict]) -> list[dict]:
    nodes = []
    for faq in faqs:
        nodes.append({
            "id": faq.get("id", _uid()),
            "label": faq.get("question", "")[:80],
            "type": "FAQ",
            "properties": {
                "question": faq.get("question", ""),
                "answer": faq.get("answer", ""),
                "category": faq.get("category", ""),
            },
        })
    return nodes


# ── Edge Builders ──────────────────────────────────────────────────────────────

def _edge(
    source: dict,
    relationship: str,
    target: dict,
    weight: float = 0.8,
    properties: dict | None = None,
) -> dict:
    return {
        "id": _uid(),
        "source_id": source["id"],
        "source_label": source["label"],
        "source_type": source["type"],
        "relationship": relationship,
        "target_id": target["id"],
        "target_label": target["label"],
        "target_type": target["type"],
        "weight": round(weight, 3),
        "properties": properties or {},
    }


def build_edges(
    products: list[dict],
    ingredient_node_map: dict[str, dict],
    concern_node_map: dict[str, dict],
    benefit_node_map: dict[str, dict],
    brand_node_map: dict[str, dict],
    category_node_map: dict[str, dict],
    skin_type_node_map: dict[str, dict],
    hair_type_node_map: dict[str, dict],
    routine_objects: list[dict],
    routine_node_map: dict[str, dict],
    product_relationships: list[dict],
    product_node_map: dict[str, dict],
    ingredient_nodes: list[dict],
) -> list[dict]:
    edges: list[dict] = []

    # Helper: look up ingredient node by name (case-insensitive)
    ing_name_map: dict[str, dict] = {}
    for node in ingredient_nodes:
        ing_name_map[node["label"].lower()] = node
        # also index by id
        ing_name_map[node["id"].lower()] = node

    def _ing_node_by_name(name: str) -> dict | None:
        return ing_name_map.get(name.lower())

    # Helper: look up concern by slug-style key
    def _concern_by_key(key: str) -> dict | None:
        slug = "concern_" + key.lower().replace(" ", "_")
        if slug in concern_node_map:
            return concern_node_map[slug]
        # fallback: partial match
        for k, v in concern_node_map.items():
            if key.lower() in k:
                return v
        return None

    def _benefit_by_name(name: str) -> dict | None:
        slug = "ben_" + name.lower().replace(" ", "_")
        if slug in benefit_node_map:
            return benefit_node_map[slug]
        for k, v in benefit_node_map.items():
            if name.lower().replace(" ", "_") in k:
                return v
        return None

    def _skin_type_by_name(name: str) -> dict | None:
        slug = "stype_" + name.lower().replace(" ", "_").replace("-", "_")
        if slug in skin_type_node_map:
            return skin_type_node_map[slug]
        for k, v in skin_type_node_map.items():
            if name.lower() in v["label"].lower():
                return v
        return None

    def _hair_type_by_name(name: str) -> dict | None:
        slug = "htype_" + name.lower().replace(" ", "_").replace("-", "_")
        if slug in hair_type_node_map:
            return hair_type_node_map[slug]
        for k, v in hair_type_node_map.items():
            if name.lower() in v["label"].lower():
                return v
        return None

    # 1. Product -> CONTAINS -> Ingredient
    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        for ing_name in p.get("key_ingredients", []):
            ing_node = _ing_node_by_name(ing_name)
            if ing_node:
                edges.append(_edge(p_node, "CONTAINS", ing_node, weight=1.0))

    # 2. Ingredient -> HELPS_WITH -> Concern  (semantic mapping)
    for ing_node in ingredient_nodes:
        ing_name = ing_node["label"]
        concern_keys = INGREDIENT_CONCERN_MAP.get(ing_name, [])
        # Also use data from the ingredient node itself
        for concern_key in ing_node["properties"].get("concerns_addressed", []):
            if concern_key not in concern_keys:
                concern_keys = list(concern_keys) + [concern_key]
        for ck in concern_keys:
            c_node = _concern_by_key(ck)
            if c_node:
                edges.append(_edge(ing_node, "HELPS_WITH", c_node, weight=0.85))

    # 3. Ingredient -> HAS_BENEFIT -> Benefit
    for ing_node in ingredient_nodes:
        ing_name = ing_node["label"]
        benefit_keys = INGREDIENT_BENEFIT_MAP.get(ing_name, [])
        for bk in ing_node["properties"].get("benefits", []):
            if bk not in benefit_keys:
                benefit_keys = list(benefit_keys) + [bk]
        for bk in benefit_keys:
            b_node = _benefit_by_name(bk)
            if b_node:
                edges.append(_edge(ing_node, "HAS_BENEFIT", b_node, weight=0.8))

    # 4. Product -> TARGETS -> Concern
    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        for ck in p.get("concerns_targeted", []):
            c_node = _concern_by_key(ck)
            if c_node:
                edges.append(_edge(p_node, "TARGETS", c_node, weight=0.9))

    # 5. Product -> SUITABLE_FOR -> SkinType
    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        for st_name in p.get("skin_types", []):
            st_node = _skin_type_by_name(st_name)
            if st_node:
                edges.append(_edge(p_node, "SUITABLE_FOR", st_node, weight=0.8))

    # 6. Product -> SUITABLE_FOR -> HairType
    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        for ht_name in p.get("hair_types", []):
            ht_node = _hair_type_by_name(ht_name)
            if ht_node:
                edges.append(_edge(p_node, "SUITABLE_FOR", ht_node, weight=0.8))

    # 7. Product -> BELONGS_TO -> Brand
    brand_name_map: dict[str, dict] = {v["label"].lower(): v for v in brand_node_map.values()}
    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        b_node = brand_name_map.get(p.get("brand", "").lower())
        if b_node:
            edges.append(_edge(p_node, "BELONGS_TO", b_node, weight=1.0))

    # 8. Product -> BELONGS_TO -> Category
    category_name_map: dict[str, dict] = {}
    for v in category_node_map.values():
        # map top-level category names
        category_name_map[v["label"].lower()] = v
        for sub in v["properties"].get("subcategories", []):
            category_name_map[sub.lower()] = v
    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        cat_node = category_name_map.get(p.get("category", "").lower())
        if not cat_node:
            cat_node = category_name_map.get(p.get("subcategory", "").lower())
        if cat_node:
            edges.append(_edge(p_node, "BELONGS_TO", cat_node, weight=1.0))

    # 9. Routine -> INCLUDES -> Product (match on product_categories)
    # Build a category -> product list index
    cat_products: dict[str, list[dict]] = {}
    for p in products:
        cat = p.get("category", "")
        cat_products.setdefault(cat, []).append(p)

    import random
    rng = random.Random(SEED)

    for routine_obj in routine_objects:
        r_node = routine_node_map.get(routine_obj["id"])
        if not r_node:
            continue
        added_product_ids: set[str] = set()
        routine_skin_type = routine_obj.get("skin_type") or ""
        routine_concern   = routine_obj.get("concern", "")
        extras = ROUTINE_EXTRAS.get(routine_obj["id"], {})
        level  = extras.get("level", "intermediate")

        for step_num, req_cat in enumerate(routine_obj.get("product_categories", []), start=1):
            # prefer products whose skin_type and concern match the routine
            candidates = cat_products.get(req_cat, [])
            if not candidates:
                continue
            matched = [
                p for p in candidates
                if (not routine_skin_type or routine_skin_type in p.get("skin_types", []) or routine_skin_type == "all")
                and (not routine_concern or routine_concern in " ".join(p.get("concerns_targeted", [])).lower())
            ]
            pool = matched if matched else candidates
            product = rng.choice(pool)
            if product["id"] not in added_product_ids:
                p_node = product_node_map.get(product["id"])
                if p_node:
                    edges.append(_edge(
                        r_node, "INCLUDES", p_node,
                        weight=0.85 if matched else 0.70,
                        properties={
                            "step_number":      step_num,
                            "required":         step_num == 1,
                            "beginner_friendly": level == "beginner",
                            "routine_level":    level,
                        },
                    ))
                    added_product_ids.add(product["id"])

    # 10. Product -> RECOMMENDED_WITH -> Product
    for rel in product_relationships:
        src = product_node_map.get(rel.get("source_id", ""))
        tgt = product_node_map.get(rel.get("target_id", ""))
        if src and tgt:
            edges.append(_edge(src, "RECOMMENDED_WITH", tgt, weight=0.7,
                               properties={"reason": rel.get("reason", ""), "type": rel.get("relationship", "")}))

    # 11. Brand -> MAKES -> Product
    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        b_node = brand_name_map.get(p.get("brand", "").lower())
        if b_node:
            edges.append(_edge(b_node, "MAKES", p_node, weight=1.0))

    # 12. Concern -> ADDRESSED_BY -> Ingredient (reverse of HELPS_WITH)
    for ing_node in ingredient_nodes:
        ing_name = ing_node["label"]
        concern_keys = list(INGREDIENT_CONCERN_MAP.get(ing_name, []))
        for ck in ing_node["properties"].get("concerns_addressed", []):
            if ck not in concern_keys:
                concern_keys.append(ck)
        for ck in concern_keys:
            c_node = _concern_by_key(ck)
            if c_node:
                edges.append(_edge(c_node, "ADDRESSED_BY", ing_node, weight=0.85))

    # 13. SkinType -> BENEFITS_FROM -> Ingredient
    for ing_node in ingredient_nodes:
        for st_name in ing_node["properties"].get("skin_types", []):
            st_node = _skin_type_by_name(st_name)
            if st_node:
                edges.append(_edge(st_node, "BENEFITS_FROM", ing_node, weight=0.75))

    return edges


# ── New semantic edge builders ────────────────────────────────────────────────

def _build_ingredient_conflict_edges(
    ing_name_map: dict[str, dict],
    ing_id_map: dict[str, dict],
) -> list[dict]:
    """CONFLICTS_WITH edges between ingredient nodes based on INGREDIENT_CONFLICTS."""
    edges: list[dict] = []
    for id_a, id_b, reason, severity in INGREDIENT_CONFLICTS:
        node_a = ing_id_map.get(id_a)
        node_b = ing_id_map.get(id_b)
        if node_a and node_b:
            w = 1.0 if severity == "high" else 0.6
            props = {"reason": reason, "severity": severity}
            edges.append(_edge(node_a, "CONFLICTS_WITH", node_b, weight=w, properties=props))
            edges.append(_edge(node_b, "CONFLICTS_WITH", node_a, weight=w, properties=props))
    return edges


def _build_ingredient_synergy_edges(
    ing_id_map: dict[str, dict],
) -> list[dict]:
    """SYNERGIZES_WITH edges between ingredient nodes based on INGREDIENT_SYNERGIES."""
    edges: list[dict] = []
    seen: set[frozenset] = set()
    for id_a, id_b, reason, score in INGREDIENT_SYNERGIES:
        node_a = ing_id_map.get(id_a)
        node_b = ing_id_map.get(id_b)
        if node_a and node_b:
            key = frozenset([id_a, id_b])
            if key not in seen:
                props = {"reason": reason, "synergy_score": round(score, 2)}
                edges.append(_edge(node_a, "SYNERGIZES_WITH", node_b, weight=score, properties=props))
                edges.append(_edge(node_b, "SYNERGIZES_WITH", node_a, weight=score, properties=props))
                seen.add(key)
    return edges


def _build_co_purchase_edges(
    products: list[dict],
    product_node_map: dict[str, dict],
    rng: Any,
) -> list[dict]:
    """CO_PURCHASED_WITH edges between products that naturally go together in a routine."""
    from collections import defaultdict
    edges: list[dict] = []

    # Build subcategory → product index
    cat_index: dict[str, list[dict]] = defaultdict(list)
    for p in products:
        cat_index[p.get("category", "")].append(p)
        cat_index[p.get("subcategory", "")].append(p)

    seen_pairs: set[frozenset] = set()

    for cat_a, cat_b, weight, reason in CO_PURCHASE_PAIRS:
        products_a = cat_index.get(cat_a, [])
        products_b = cat_index.get(cat_b, [])
        if not products_a or not products_b:
            continue

        # For each product in the smaller set, find its best match in the larger set
        for p_a in products_a:
            node_a = product_node_map.get(p_a["id"])
            if not node_a:
                continue
            # Prefer products with overlapping concerns or skin types
            shared = [
                p for p in products_b
                if p["id"] != p_a["id"]
                and bool(set(p.get("skin_types", [])) & set(p_a.get("skin_types", [])))
            ]
            pool = shared if shared else [p for p in products_b if p["id"] != p_a["id"]]
            if not pool:
                continue
            p_b = rng.choice(pool)
            node_b = product_node_map.get(p_b["id"])
            if not node_b:
                continue
            pair = frozenset([p_a["id"], p_b["id"]])
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                props = {"reason": reason, "category_a": cat_a, "category_b": cat_b}
                edges.append(_edge(node_a, "CO_PURCHASED_WITH", node_b, weight=weight, properties=props))
    return edges


def _build_seasonal_edges(
    products: list[dict],
    product_node_map: dict[str, dict],
    season_node_map: dict[str, dict],
) -> list[dict]:
    """RECOMMENDED_FOR_SEASON edges from Product → Season nodes."""
    edges: list[dict] = []
    season_yr = season_node_map.get("season_yearround")

    for p in products:
        p_node = product_node_map.get(p["id"])
        if not p_node:
            continue
        tags_lower = " ".join(p.get("tags", [])).lower()
        sub = (p.get("subcategory") or p.get("category") or "").lower()
        assigned = False
        for season_name, signals in SEASONAL_SIGNALS.items():
            subs_lower = [s.lower() for s in signals["subcategories"]]
            tag_hits = any(frag in tags_lower for frag in signals["tag_fragments"])
            sub_hit  = any(s in sub for s in subs_lower)
            if tag_hits or sub_hit:
                s_node = season_node_map.get(f"season_{season_name}")
                if s_node:
                    edges.append(_edge(p_node, "RECOMMENDED_FOR_SEASON", s_node, weight=0.80))
                    assigned = True
        if not assigned and season_yr:
            edges.append(_edge(p_node, "RECOMMENDED_FOR_SEASON", season_yr, weight=0.70))
    return edges


def _build_community_edges(
    products: list[dict],
    product_node_map: dict[str, dict],
    rng: Any,
    max_community_size: int = 6,
) -> list[dict]:
    """SHARES_INGREDIENT_WITH edges — creates ingredient-based product communities.

    For each key ingredient shared by multiple products, connect those products
    to each other (up to max_community_size pairs per ingredient to avoid
    combinatorial explosion).
    """
    from collections import defaultdict
    edges: list[dict] = []
    # Build ingredient → list of products index
    ing_products: dict[str, list[dict]] = defaultdict(list)
    for p in products:
        for ing in p.get("key_ingredients", []):
            ing_products[ing.lower()].append(p)

    seen_pairs: set[frozenset] = set()
    for ing_name, group in ing_products.items():
        if len(group) < 2:
            continue
        # Sort by rating descending to surface best products first
        sorted_group = sorted(group, key=lambda x: x.get("rating", 0), reverse=True)
        # Pick top max_community_size products; connect each to 2 nearest
        top = sorted_group[:max_community_size]
        for i, p_a in enumerate(top):
            node_a = product_node_map.get(p_a["id"])
            if not node_a:
                continue
            for p_b in top[i + 1 : i + 3]:  # connect to next 2
                pair = frozenset([p_a["id"], p_b["id"]])
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                node_b = product_node_map.get(p_b["id"])
                if node_b:
                    edges.append(_edge(
                        node_a, "SHARES_INGREDIENT_WITH", node_b,
                        weight=0.75,
                        properties={"shared_ingredient": ing_name},
                    ))
    return edges


def _build_routine_compatibility_edges(
    routine_objects: list[dict],
    routine_node_map: dict[str, dict],
    products: list[dict],
    product_node_map: dict[str, dict],
    rng: Any,
) -> list[dict]:
    """COMPATIBLE_WITH_ROUTINE edges — Product → Routine where the product fits the routine's need.

    Uses skin_type and concern alignment for stronger edges; category match for weaker.
    """
    from collections import defaultdict
    edges: list[dict] = []
    cat_products: dict[str, list[dict]] = defaultdict(list)
    for p in products:
        cat_products[p.get("category", "")].append(p)
        cat_products[p.get("subcategory", "")].append(p)

    seen: set[tuple] = set()

    for routine_obj in routine_objects:
        r_node = routine_node_map.get(routine_obj["id"])
        if not r_node:
            continue
        routine_skin  = routine_obj.get("skin_type") or ""
        routine_concern = routine_obj.get("concern", "")
        level = ROUTINE_EXTRAS.get(routine_obj["id"], {}).get("level", "intermediate")

        for req_cat in set(routine_obj.get("product_categories", [])):
            candidates = cat_products.get(req_cat, [])
            # Strong match: skin_type + concern overlap
            strong = [
                p for p in candidates
                if (not routine_skin or routine_skin in p.get("skin_types", []) or routine_skin == "all")
                and (not routine_concern or routine_concern in " ".join(p.get("concerns_targeted", [])).lower())
            ]
            # Pick up to 2 strong matches + 1 weak match
            pool = rng.sample(strong, min(2, len(strong)))
            if not pool and candidates:
                pool = rng.sample(candidates, min(1, len(candidates)))
            for p in pool:
                key = (p["id"], routine_obj["id"])
                if key in seen:
                    continue
                seen.add(key)
                p_node = product_node_map.get(p["id"])
                if p_node:
                    is_strong = p in strong
                    edges.append(_edge(
                        p_node, "COMPATIBLE_WITH_ROUTINE", r_node,
                        weight=0.85 if is_strong else 0.65,
                        properties={
                            "routine_level":    level,
                            "match_type":       "skin_and_concern" if is_strong else "category_only",
                            "routine_skin_type": routine_skin or "all",
                        },
                    ))
    return edges


def _build_season_nodes() -> list[dict]:
    """Return Season nodes for graph traversal."""
    return [
        {"id": "season_summer",    "label": "Summer",     "type": "Season",
         "properties": {"name": "Summer",     "description": "Hot, sunny, high-UV season; lightweight and high-SPF products recommended"}},
        {"id": "season_winter",    "label": "Winter",     "type": "Season",
         "properties": {"name": "Winter",     "description": "Cold, dry season; rich moisturisers, ceramides, and barrier-repair products"}},
        {"id": "season_monsoon",   "label": "Monsoon",    "type": "Season",
         "properties": {"name": "Monsoon",    "description": "Humid, wet season; anti-frizz, anti-dandruff, and waterproof products"}},
        {"id": "season_yearround", "label": "Year-Round", "type": "Season",
         "properties": {"name": "Year-Round", "description": "Suitable for all seasons and climates"}},
    ]


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    print("=== Generating Graph Nodes and Edges ===")

    # ── Load raw data ──────────────────────────────────────────────────────────
    products = _load_json(RAW_DIR / "products.json")
    categories = _load_json(RAW_DIR / "categories.json")
    ingredients = _load_json(RAW_DIR / "ingredients.json")
    concerns = _load_json(RAW_DIR / "concerns.json")
    benefits = _load_json(RAW_DIR / "benefits.json")
    brands = _load_json(RAW_DIR / "brands.json")
    skin_types = _load_json(RAW_DIR / "skin_types.json")
    hair_types = _load_json(RAW_DIR / "hair_types.json")
    faqs = _load_json_safe(RAW_DIR / "faqs.json")
    routines_raw = _load_json_safe(RAW_DIR / "routines.json")
    product_relationships = _load_json_safe(RAW_DIR / "product_relationships.json")

    print(f"  Loaded {len(products)} products, {len(ingredients)} ingredients, "
          f"{len(concerns)} concerns, {len(brands)} brands")
    print(f"  FAQs: {len(faqs)} | Product relationships: {len(product_relationships)}")

    # ── Build nodes ────────────────────────────────────────────────────────────
    all_nodes: list[dict] = []

    product_nodes = build_product_nodes(products)
    all_nodes.extend(product_nodes)

    ingredient_nodes = build_ingredient_nodes(ingredients)
    existing_ing_ids: set[str] = {n["id"] for n in ingredient_nodes}
    extra_ing_nodes = build_ingredient_nodes_from_products(products, existing_ing_ids)
    ingredient_nodes.extend(extra_ing_nodes)
    all_nodes.extend(ingredient_nodes)

    concern_nodes = build_concern_nodes(concerns)
    all_nodes.extend(concern_nodes)

    benefit_nodes = build_benefit_nodes(benefits)
    all_nodes.extend(benefit_nodes)

    brand_nodes = build_brand_nodes(brands)
    all_nodes.extend(brand_nodes)

    category_nodes = build_category_nodes(categories)
    all_nodes.extend(category_nodes)

    skin_type_nodes = build_skin_type_nodes(skin_types)
    all_nodes.extend(skin_type_nodes)

    hair_type_nodes = build_hair_type_nodes(hair_types)
    all_nodes.extend(hair_type_nodes)

    if routines_raw:
        routine_objects = routines_raw
        print(f"  Loaded {len(routine_objects)} routines from routines.json")
    else:
        routine_objects = _generate_routines()
        print(f"  Generated {len(routine_objects)} routines inline")

    routine_nodes = build_routine_nodes(routine_objects)
    all_nodes.extend(routine_nodes)

    if faqs:
        faq_nodes = build_faq_nodes(faqs)
        all_nodes.extend(faq_nodes)
    else:
        faq_nodes = []
        print("  faqs.json not found — skipping FAQ nodes")

    season_nodes = _build_season_nodes()
    all_nodes.extend(season_nodes)

    print(f"  Total nodes: {len(all_nodes)}")

    # ── Build lookup maps ──────────────────────────────────────────────────────
    product_node_map: dict[str, dict] = {n["id"]: n for n in product_nodes}
    ingredient_node_map: dict[str, dict] = {n["id"]: n for n in ingredient_nodes}
    concern_node_map: dict[str, dict] = {n["id"]: n for n in concern_nodes}
    benefit_node_map: dict[str, dict] = {n["id"]: n for n in benefit_nodes}
    brand_node_map: dict[str, dict] = {n["id"]: n for n in brand_nodes}
    category_node_map: dict[str, dict] = {n["id"]: n for n in category_nodes}
    skin_type_node_map: dict[str, dict] = {n["id"]: n for n in skin_type_nodes}
    hair_type_node_map: dict[str, dict] = {n["id"]: n for n in hair_type_nodes}
    routine_node_map: dict[str, dict] = {n["id"]: n for n in routine_nodes}
    season_node_map: dict[str, dict] = {n["id"]: n for n in season_nodes}
    ing_id_map: dict[str, dict] = {n["id"]: n for n in ingredient_nodes}

    # ── Build edges ────────────────────────────────────────────────────────────
    all_edges = build_edges(
        products=products,
        ingredient_node_map=ingredient_node_map,
        concern_node_map=concern_node_map,
        benefit_node_map=benefit_node_map,
        brand_node_map=brand_node_map,
        category_node_map=category_node_map,
        skin_type_node_map=skin_type_node_map,
        hair_type_node_map=hair_type_node_map,
        routine_objects=routine_objects,
        routine_node_map=routine_node_map,
        product_relationships=product_relationships,
        product_node_map=product_node_map,
        ingredient_nodes=ingredient_nodes,
    )

    import random
    rng = random.Random(SEED)
    ing_name_map_local: dict[str, dict] = {n["label"].lower(): n for n in ingredient_nodes}
    all_edges.extend(_build_ingredient_conflict_edges(ing_name_map_local, ing_id_map))
    all_edges.extend(_build_ingredient_synergy_edges(ing_id_map))
    all_edges.extend(_build_co_purchase_edges(products, product_node_map, rng))
    all_edges.extend(_build_seasonal_edges(products, product_node_map, season_node_map))
    all_edges.extend(_build_community_edges(products, product_node_map, rng))
    all_edges.extend(_build_routine_compatibility_edges(
        routine_objects, routine_node_map, products, product_node_map, rng
    ))
    print(f"  Total edges: {len(all_edges)}")

    # ── Save outputs ───────────────────────────────────────────────────────────
    GRAPH_DIR.mkdir(parents=True, exist_ok=True)

    routines_path = RAW_DIR / "routines.json"
    with open(routines_path, "w", encoding="utf-8") as fh:
        json.dump(routine_objects, fh, indent=2, ensure_ascii=False)
    print(f"  Saved {len(routine_objects)} routines -> {routines_path}")

    nodes_path = GRAPH_DIR / "graph_nodes.json"
    edges_path = GRAPH_DIR / "graph_edges.json"
    summary_path = GRAPH_DIR / "graph_summary.json"

    with open(nodes_path, "w", encoding="utf-8") as fh:
        json.dump(all_nodes, fh, indent=2, ensure_ascii=False)
    print(f"  Saved {len(all_nodes)} nodes -> {nodes_path}")

    with open(edges_path, "w", encoding="utf-8") as fh:
        json.dump(all_edges, fh, indent=2, ensure_ascii=False)
    print(f"  Saved {len(all_edges)} edges -> {edges_path}")

    # ── Summary ────────────────────────────────────────────────────────────────
    node_counts: dict[str, int] = {}
    for n in all_nodes:
        node_counts[n["type"]] = node_counts.get(n["type"], 0) + 1

    edge_counts: dict[str, int] = {}
    for e in all_edges:
        edge_counts[e["relationship"]] = edge_counts.get(e["relationship"], 0) + 1

    summary: dict[str, Any] = {
        "total_nodes": len(all_nodes),
        "total_edges": len(all_edges),
        "nodes_by_type": node_counts,
        "edges_by_relationship": edge_counts,
    }

    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print(f"  Saved summary -> {summary_path}")

    print("\n  Node counts:")
    for t, c in sorted(node_counts.items()):
        print(f"    {t}: {c}")

    print("\n  Edge counts:")
    for r, c in sorted(edge_counts.items()):
        print(f"    {r}: {c}")

    print("\n=== Done ===")


if __name__ == "__main__":
    main()
