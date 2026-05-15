"""
Generate master reference data for the personal care chatbot pipeline.

Outputs JSON and CSV files for:
  - categories
  - brands
  - ingredients
  - concerns
  - benefits
  - skin_types
  - hair_types

All files are written to RAW_DIR (config.settings).
"""

import csv
import json
import random
import uuid
from pathlib import Path
from typing import Any

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from config.settings import RAW_DIR, SEED

random.seed(SEED)


# ─────────────────────────────────────────────────────────────────────────────
# DATA DEFINITIONS
# ─────────────────────────────────────────────────────────────────────────────

CATEGORIES: list[dict[str, Any]] = [
    {
        "id": "cat_face_care",
        "name": "Face Care",
        "parent": None,
        "subcategories": [
            "Cleanser", "Moisturizer", "Serum", "Toner", "Sunscreen",
            "Eye Cream", "Face Mask", "Face Scrub", "Lip Care",
        ],
    },
    {
        "id": "cat_hair_care",
        "name": "Hair Care",
        "parent": None,
        "subcategories": [
            "Shampoo", "Conditioner", "Hair Mask", "Hair Oil", "Hair Serum",
            "Hair Gel", "Anti-Dandruff",
        ],
    },
    {
        "id": "cat_body_care",
        "name": "Body Care",
        "parent": None,
        "subcategories": [
            "Body Lotion", "Body Wash", "Body Scrub", "Deodorant", "Hand Cream",
        ],
    },
    {
        "id": "cat_mens_grooming",
        "name": "Men's Grooming",
        "parent": None,
        "subcategories": [
            "Beard Oil", "Beard Balm", "Shaving Cream", "After Shave",
            "Men's Face Wash", "Men's Moisturizer",
        ],
    },
    {
        "id": "cat_sun_care",
        "name": "Sun Care",
        "parent": None,
        "subcategories": [
            "Sunscreen SPF30", "Sunscreen SPF50", "After Sun", "Self Tanner",
        ],
    },
    {
        "id": "cat_treatments",
        "name": "Treatments",
        "parent": None,
        "subcategories": [
            "Acne Treatment", "Anti-Aging", "Brightening",
            "Dark Circle Treatment", "Stretch Mark",
        ],
    },
]


BRANDS: list[dict[str, Any]] = [
    {
        "id": "brand_minimalist",
        "name": "Minimalist",
        "origin": "India",
        "specialty": "Active ingredient skincare",
        "founded_year": 2020,
        "price_tier": "budget",
    },
    {
        "id": "brand_the_ordinary",
        "name": "The Ordinary",
        "origin": "Canada",
        "specialty": "Clinical formulations",
        "founded_year": 2016,
        "price_tier": "budget",
    },
    {
        "id": "brand_dot_and_key",
        "name": "Dot & Key",
        "origin": "India",
        "specialty": "Skin barrier and hydration",
        "founded_year": 2018,
        "price_tier": "mid",
    },
    {
        "id": "brand_mamaearth",
        "name": "Mamaearth",
        "origin": "India",
        "specialty": "Natural and toxin-free formulas",
        "founded_year": 2016,
        "price_tier": "budget",
    },
    {
        "id": "brand_plum",
        "name": "Plum",
        "origin": "India",
        "specialty": "Vegan and cruelty-free skincare",
        "founded_year": 2013,
        "price_tier": "mid",
    },
    {
        "id": "brand_wow",
        "name": "WOW Skin Science",
        "origin": "India",
        "specialty": "Apple cider vinegar and natural actives",
        "founded_year": 2014,
        "price_tier": "mid",
    },
    {
        "id": "brand_biotique",
        "name": "Biotique",
        "origin": "India",
        "specialty": "Ayurvedic biotechnology",
        "founded_year": 1992,
        "price_tier": "budget",
    },
    {
        "id": "brand_himalaya",
        "name": "Himalaya",
        "origin": "India",
        "specialty": "Herbal and wellness products",
        "founded_year": 1930,
        "price_tier": "budget",
    },
    {
        "id": "brand_forest_essentials",
        "name": "Forest Essentials",
        "origin": "India",
        "specialty": "Luxury Ayurvedic skincare",
        "founded_year": 2000,
        "price_tier": "premium",
    },
    {
        "id": "brand_kama_ayurveda",
        "name": "Kama Ayurveda",
        "origin": "India",
        "specialty": "Pure Ayurvedic formulations",
        "founded_year": 2002,
        "price_tier": "premium",
    },
    {
        "id": "brand_beardo",
        "name": "Beardo",
        "origin": "India",
        "specialty": "Men's beard and grooming",
        "founded_year": 2015,
        "price_tier": "mid",
    },
    {
        "id": "brand_man_matters",
        "name": "Man Matters",
        "origin": "India",
        "specialty": "Men's health and grooming solutions",
        "founded_year": 2020,
        "price_tier": "mid",
    },
    {
        "id": "brand_bombay_shaving",
        "name": "Bombay Shaving Company",
        "origin": "India",
        "specialty": "Premium men's shaving and grooming",
        "founded_year": 2015,
        "price_tier": "mid",
    },
    {
        "id": "brand_myglamm",
        "name": "MyGlamm",
        "origin": "India",
        "specialty": "Beauty and cosmetics",
        "founded_year": 2017,
        "price_tier": "mid",
    },
    {
        "id": "brand_sugar",
        "name": "SUGAR Cosmetics",
        "origin": "India",
        "specialty": "Bold colour cosmetics and skincare",
        "founded_year": 2015,
        "price_tier": "mid",
    },
    {
        "id": "brand_cetaphil",
        "name": "Cetaphil",
        "origin": "USA",
        "specialty": "Gentle dermatologist-recommended skincare",
        "founded_year": 1947,
        "price_tier": "mid",
    },
    {
        "id": "brand_neutrogena",
        "name": "Neutrogena",
        "origin": "USA",
        "specialty": "Dermatologist-tested skincare and haircare",
        "founded_year": 1930,
        "price_tier": "mid",
    },
    {
        "id": "brand_lakme",
        "name": "Lakme",
        "origin": "India",
        "specialty": "Makeup and skincare",
        "founded_year": 1952,
        "price_tier": "budget",
    },
    {
        "id": "brand_lotus_herbals",
        "name": "Lotus Herbals",
        "origin": "India",
        "specialty": "Herbal and botanical skincare",
        "founded_year": 1993,
        "price_tier": "budget",
    },
    {
        "id": "brand_jovees",
        "name": "Jovees",
        "origin": "India",
        "specialty": "Fruit and plant-based skincare",
        "founded_year": 1999,
        "price_tier": "budget",
    },
]


INGREDIENTS: list[dict[str, Any]] = [
    {
        "id": "ing_salicylic_acid",
        "name": "Salicylic Acid",
        "inci_name": "Salicylic Acid",
        "concerns_addressed": ["acne", "blackheads", "whiteheads", "oily_skin", "large_pores"],
        "benefits": ["exfoliation", "pore_minimizing", "acne_fighting", "sebum_control"],
        "skin_types": ["oily", "combination", "acne_prone"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_niacinamide",
        "name": "Niacinamide",
        "inci_name": "Niacinamide",
        "concerns_addressed": ["large_pores", "hyperpigmentation", "oily_skin", "redness", "uneven_tone"],
        "benefits": ["brightening", "sebum_control", "pore_minimizing", "anti_inflammatory", "even_tone"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_hyaluronic_acid",
        "name": "Hyaluronic Acid",
        "inci_name": "Sodium Hyaluronate",
        "concerns_addressed": ["dryness", "dehydration", "fine_lines", "dullness"],
        "benefits": ["hydration", "plumping", "barrier_repair"],
        "skin_types": ["all"],
        "hair_types": ["dry", "damaged"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_retinol",
        "name": "Retinol",
        "inci_name": "Retinol",
        "concerns_addressed": ["wrinkles", "fine_lines", "aging", "uneven_tone", "acne", "hyperpigmentation"],
        "benefits": ["anti_aging", "cell_turnover", "brightening", "acne_fighting"],
        "skin_types": ["normal", "oily", "combination"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_vitamin_c",
        "name": "Vitamin C",
        "inci_name": "Ascorbic Acid",
        "concerns_addressed": ["hyperpigmentation", "dullness", "aging", "dark_spots", "sun_damage"],
        "benefits": ["brightening", "antioxidant", "anti_aging", "even_tone"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_zinc_oxide",
        "name": "Zinc Oxide",
        "inci_name": "Zinc Oxide",
        "concerns_addressed": ["sun_damage", "acne", "redness", "sensitive_skin"],
        "benefits": ["sun_protection", "anti_inflammatory", "acne_fighting"],
        "skin_types": ["all", "sensitive"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_biotin",
        "name": "Biotin",
        "inci_name": "Biotin",
        "concerns_addressed": ["hair_fall", "thinning_hair", "brittle_nails"],
        "benefits": ["hair_growth", "strengthening"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_keratin",
        "name": "Keratin",
        "inci_name": "Hydrolyzed Keratin",
        "concerns_addressed": ["frizz", "damaged_hair", "hair_breakage", "split_ends"],
        "benefits": ["smoothing", "strengthening", "conditioning"],
        "skin_types": [],
        "hair_types": ["damaged", "frizzy", "chemically_treated", "color_treated"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_argan_oil",
        "name": "Argan Oil",
        "inci_name": "Argania Spinosa Kernel Oil",
        "concerns_addressed": ["dry_hair", "frizz", "beard_dryness", "damaged_hair"],
        "benefits": ["conditioning", "shine", "moisture", "smoothing"],
        "skin_types": ["dry", "normal"],
        "hair_types": ["dry", "curly", "coarse", "damaged"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_jojoba_oil",
        "name": "Jojoba Oil",
        "inci_name": "Simmondsia Chinensis Seed Oil",
        "concerns_addressed": ["dryness", "beard_dryness", "oily_skin"],
        "benefits": ["moisturizing", "balancing", "conditioning"],
        "skin_types": ["all"],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 2,
    },
    {
        "id": "ing_tea_tree_oil",
        "name": "Tea Tree Oil",
        "inci_name": "Melaleuca Alternifolia Leaf Oil",
        "concerns_addressed": ["acne", "dandruff", "scalp_issues", "oily_scalp"],
        "benefits": ["antibacterial", "antifungal", "anti_inflammatory"],
        "skin_types": ["oily", "acne_prone"],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 1,
    },
    {
        "id": "ing_glycolic_acid",
        "name": "Glycolic Acid",
        "inci_name": "Glycolic Acid",
        "concerns_addressed": ["dullness", "aging", "hyperpigmentation", "uneven_texture", "fine_lines"],
        "benefits": ["exfoliation", "brightening", "cell_turnover", "anti_aging"],
        "skin_types": ["normal", "oily", "combination"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_lactic_acid",
        "name": "Lactic Acid",
        "inci_name": "Lactic Acid",
        "concerns_addressed": ["dryness", "dullness", "uneven_texture", "hyperpigmentation"],
        "benefits": ["gentle_exfoliation", "hydration", "brightening"],
        "skin_types": ["dry", "sensitive", "normal"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_ceramides",
        "name": "Ceramides",
        "inci_name": "Ceramide NP",
        "concerns_addressed": ["dryness", "barrier_damage", "eczema", "sensitive_skin", "redness"],
        "benefits": ["barrier_repair", "moisturizing", "soothing"],
        "skin_types": ["all"],
        "hair_types": ["damaged", "dry"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_peptides",
        "name": "Peptides",
        "inci_name": "Palmitoyl Tripeptide-1",
        "concerns_addressed": ["aging", "fine_lines", "sagging", "wrinkles"],
        "benefits": ["anti_aging", "firming", "plumping", "cell_turnover"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_caffeine",
        "name": "Caffeine",
        "inci_name": "Caffeine",
        "concerns_addressed": ["dark_circles", "puffiness", "under_eye_bags"],
        "benefits": ["depuffing", "brightening", "anti_inflammatory"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_kojic_acid",
        "name": "Kojic Acid",
        "inci_name": "Kojic Acid",
        "concerns_addressed": ["hyperpigmentation", "dark_spots", "melasma", "uneven_tone"],
        "benefits": ["brightening", "melanin_inhibition", "even_tone"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_azelaic_acid",
        "name": "Azelaic Acid",
        "inci_name": "Azelaic Acid",
        "concerns_addressed": ["acne", "rosacea", "hyperpigmentation", "redness"],
        "benefits": ["brightening", "acne_fighting", "anti_inflammatory"],
        "skin_types": ["all", "sensitive", "acne_prone"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_alpha_arbutin",
        "name": "Alpha Arbutin",
        "inci_name": "Alpha-Arbutin",
        "concerns_addressed": ["hyperpigmentation", "dark_spots", "melasma"],
        "benefits": ["brightening", "even_tone", "melanin_inhibition"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_tranexamic_acid",
        "name": "Tranexamic Acid",
        "inci_name": "Tranexamic Acid",
        "concerns_addressed": ["melasma", "post_acne_marks", "hyperpigmentation"],
        "benefits": ["brightening", "even_tone"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_zinc_pyrithione",
        "name": "Zinc Pyrithione",
        "inci_name": "Pyrithione Zinc",
        "concerns_addressed": ["dandruff", "scalp_flaking", "oily_scalp", "scalp_issues"],
        "benefits": ["antifungal", "scalp_health", "anti_inflammatory"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_ketoconazole",
        "name": "Ketoconazole",
        "inci_name": "Ketoconazole",
        "concerns_addressed": ["dandruff", "seborrheic_dermatitis", "scalp_flaking"],
        "benefits": ["antifungal", "scalp_health"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_cica",
        "name": "CICA (Centella Asiatica)",
        "inci_name": "Centella Asiatica Extract",
        "concerns_addressed": ["redness", "irritation", "sensitive_skin", "barrier_damage", "acne"],
        "benefits": ["soothing", "healing", "barrier_repair", "anti_inflammatory"],
        "skin_types": ["all", "sensitive", "acne_prone"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_aloe_vera",
        "name": "Aloe Vera",
        "inci_name": "Aloe Barbadensis Leaf Juice",
        "concerns_addressed": ["irritation", "sunburn", "dryness", "redness", "acne"],
        "benefits": ["soothing", "hydrating", "anti_inflammatory", "healing"],
        "skin_types": ["all", "sensitive"],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_charcoal",
        "name": "Activated Charcoal",
        "inci_name": "Charcoal Powder",
        "concerns_addressed": ["oily_skin", "clogged_pores", "blackheads", "acne"],
        "benefits": ["deep_cleansing", "detox", "sebum_control"],
        "skin_types": ["oily", "combination", "acne_prone"],
        "hair_types": ["oily"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_shea_butter",
        "name": "Shea Butter",
        "inci_name": "Butyrospermum Parkii Butter",
        "concerns_addressed": ["dryness", "eczema", "rough_skin", "barrier_damage", "stretch_marks"],
        "benefits": ["deep_moisturizing", "barrier_repair", "soothing", "healing"],
        "skin_types": ["dry", "normal", "sensitive"],
        "hair_types": ["dry", "coarse", "curly"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_rosehip_oil",
        "name": "Rosehip Oil",
        "inci_name": "Rosa Canina Fruit Oil",
        "concerns_addressed": ["scars", "aging", "hyperpigmentation", "fine_lines", "dryness"],
        "benefits": ["healing", "brightening", "anti_aging", "moisturizing"],
        "skin_types": ["dry", "normal", "mature"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 1,
    },
    {
        "id": "ing_panthenol",
        "name": "Panthenol (Vitamin B5)",
        "inci_name": "Panthenol",
        "concerns_addressed": ["dryness", "hair_damage", "irritation", "barrier_damage"],
        "benefits": ["hydrating", "strengthening", "barrier_repair", "soothing"],
        "skin_types": ["all"],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_mandelic_acid",
        "name": "Mandelic Acid",
        "inci_name": "Mandelic Acid",
        "concerns_addressed": ["acne", "uneven_tone", "hyperpigmentation", "large_pores"],
        "benefits": ["gentle_exfoliation", "brightening", "acne_fighting"],
        "skin_types": ["sensitive", "acne_prone", "combination"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_collagen",
        "name": "Collagen",
        "inci_name": "Hydrolyzed Collagen",
        "concerns_addressed": ["aging", "sagging", "wrinkles", "fine_lines"],
        "benefits": ["firming", "plumping", "anti_aging", "moisturizing"],
        "skin_types": ["all"],
        "hair_types": ["damaged", "dry"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    # 30 additional ingredients
    {
        "id": "ing_titanium_dioxide",
        "name": "Titanium Dioxide",
        "inci_name": "Titanium Dioxide",
        "concerns_addressed": ["sun_damage", "sensitive_skin"],
        "benefits": ["sun_protection", "physical_barrier"],
        "skin_types": ["all", "sensitive"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_benzoyl_peroxide",
        "name": "Benzoyl Peroxide",
        "inci_name": "Benzoyl Peroxide",
        "concerns_addressed": ["acne", "blackheads", "whiteheads", "oily_skin"],
        "benefits": ["acne_fighting", "antibacterial", "sebum_control"],
        "skin_types": ["oily", "acne_prone"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_vitamin_e",
        "name": "Vitamin E",
        "inci_name": "Tocopherol",
        "concerns_addressed": ["dryness", "aging", "sun_damage", "scars"],
        "benefits": ["antioxidant", "moisturizing", "healing", "anti_aging"],
        "skin_types": ["dry", "normal", "mature"],
        "hair_types": ["dry", "damaged"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 2,
    },
    {
        "id": "ing_ferulic_acid",
        "name": "Ferulic Acid",
        "inci_name": "Ferulic Acid",
        "concerns_addressed": ["aging", "sun_damage", "hyperpigmentation"],
        "benefits": ["antioxidant", "anti_aging", "brightening"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_resveratrol",
        "name": "Resveratrol",
        "inci_name": "Resveratrol",
        "concerns_addressed": ["aging", "dullness", "sun_damage"],
        "benefits": ["antioxidant", "anti_aging", "brightening"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_squalane",
        "name": "Squalane",
        "inci_name": "Squalane",
        "concerns_addressed": ["dryness", "aging", "sensitivity"],
        "benefits": ["moisturizing", "barrier_repair", "anti_aging", "soothing"],
        "skin_types": ["all"],
        "hair_types": ["dry", "frizzy"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 1,
    },
    {
        "id": "ing_retinal",
        "name": "Retinal (Retinaldehyde)",
        "inci_name": "Retinaldehyde",
        "concerns_addressed": ["wrinkles", "fine_lines", "aging", "acne"],
        "benefits": ["anti_aging", "cell_turnover", "acne_fighting"],
        "skin_types": ["normal", "oily", "combination"],
        "hair_types": [],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_bakuchiol",
        "name": "Bakuchiol",
        "inci_name": "Bakuchiol",
        "concerns_addressed": ["wrinkles", "fine_lines", "aging", "hyperpigmentation"],
        "benefits": ["anti_aging", "cell_turnover", "brightening"],
        "skin_types": ["all", "sensitive"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_pha",
        "name": "PHA (Polyhydroxy Acid)",
        "inci_name": "Gluconolactone",
        "concerns_addressed": ["sensitive_skin", "dullness", "aging", "uneven_texture"],
        "benefits": ["gentle_exfoliation", "hydration", "brightening"],
        "skin_types": ["sensitive", "dry", "all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_licorice_root",
        "name": "Licorice Root Extract",
        "inci_name": "Glycyrrhiza Glabra Root Extract",
        "concerns_addressed": ["hyperpigmentation", "dark_spots", "redness", "rosacea"],
        "benefits": ["brightening", "anti_inflammatory", "even_tone", "soothing"],
        "skin_types": ["all", "sensitive"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_morus_alba",
        "name": "Mulberry Extract",
        "inci_name": "Morus Alba Root Extract",
        "concerns_addressed": ["hyperpigmentation", "dullness", "dark_spots"],
        "benefits": ["brightening", "even_tone", "antioxidant"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_snail_secretion",
        "name": "Snail Secretion Filtrate",
        "inci_name": "Snail Secretion Filtrate",
        "concerns_addressed": ["scars", "aging", "dryness", "acne", "hyperpigmentation"],
        "benefits": ["healing", "moisturizing", "anti_aging", "brightening"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_green_tea",
        "name": "Green Tea Extract",
        "inci_name": "Camellia Sinensis Leaf Extract",
        "concerns_addressed": ["oily_skin", "redness", "aging", "acne"],
        "benefits": ["antioxidant", "anti_inflammatory", "sebum_control", "soothing"],
        "skin_types": ["all", "oily", "sensitive"],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_witch_hazel",
        "name": "Witch Hazel",
        "inci_name": "Hamamelis Virginiana Leaf Extract",
        "concerns_addressed": ["oily_skin", "large_pores", "acne", "redness"],
        "benefits": ["pore_minimizing", "sebum_control", "anti_inflammatory", "toning"],
        "skin_types": ["oily", "combination", "acne_prone"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_cucumber_extract",
        "name": "Cucumber Extract",
        "inci_name": "Cucumis Sativus Fruit Extract",
        "concerns_addressed": ["puffiness", "redness", "dryness", "dark_circles"],
        "benefits": ["soothing", "hydrating", "depuffing", "cooling"],
        "skin_types": ["all", "sensitive"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_neem",
        "name": "Neem Extract",
        "inci_name": "Azadirachta Indica Leaf Extract",
        "concerns_addressed": ["acne", "dandruff", "scalp_issues", "oily_skin"],
        "benefits": ["antibacterial", "antifungal", "acne_fighting", "scalp_health"],
        "skin_types": ["oily", "acne_prone"],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 1,
    },
    {
        "id": "ing_turmeric",
        "name": "Turmeric Extract",
        "inci_name": "Curcuma Longa Root Extract",
        "concerns_addressed": ["hyperpigmentation", "redness", "acne", "dullness"],
        "benefits": ["brightening", "anti_inflammatory", "antioxidant", "even_tone"],
        "skin_types": ["all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_sea_buckthorn",
        "name": "Sea Buckthorn Oil",
        "inci_name": "Hippophae Rhamnoides Fruit Oil",
        "concerns_addressed": ["aging", "dryness", "scars", "sun_damage"],
        "benefits": ["antioxidant", "moisturizing", "healing", "brightening"],
        "skin_types": ["dry", "mature"],
        "hair_types": ["dry", "damaged"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 1,
    },
    {
        "id": "ing_onion_extract",
        "name": "Onion Seed Extract",
        "inci_name": "Allium Cepa Bulb Extract",
        "concerns_addressed": ["hair_fall", "thinning_hair", "scalp_issues"],
        "benefits": ["hair_growth", "scalp_health", "strengthening"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_bhringraj",
        "name": "Bhringraj Extract",
        "inci_name": "Eclipta Prostrata Extract",
        "concerns_addressed": ["hair_fall", "thinning_hair", "premature_greying", "dandruff"],
        "benefits": ["hair_growth", "strengthening", "scalp_health"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_amla",
        "name": "Amla (Indian Gooseberry)",
        "inci_name": "Phyllanthus Emblica Fruit Extract",
        "concerns_addressed": ["hair_fall", "dull_hair", "dandruff", "premature_greying"],
        "benefits": ["strengthening", "antioxidant", "scalp_health", "shine"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_castor_oil",
        "name": "Castor Oil",
        "inci_name": "Ricinus Communis Seed Oil",
        "concerns_addressed": ["hair_fall", "thinning_hair", "beard_dryness", "sparse_lashes"],
        "benefits": ["hair_growth", "conditioning", "moisturizing", "strengthening"],
        "skin_types": ["normal", "dry"],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 1,
    },
    {
        "id": "ing_peppermint_oil",
        "name": "Peppermint Oil",
        "inci_name": "Mentha Piperita Oil",
        "concerns_addressed": ["oily_scalp", "dandruff", "hair_fall", "scalp_issues"],
        "benefits": ["scalp_health", "hair_growth", "cooling", "antibacterial"],
        "skin_types": ["oily"],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_saw_palmetto",
        "name": "Saw Palmetto Extract",
        "inci_name": "Serenoa Serrulata Fruit Extract",
        "concerns_addressed": ["hair_fall", "thinning_hair", "DHT_related_loss"],
        "benefits": ["hair_growth", "DHT_blocking", "scalp_health"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_minoxidil_herb_blend",
        "name": "Redensyl",
        "inci_name": "Dihydroquercetin-glucoside (DHQG)",
        "concerns_addressed": ["hair_fall", "thinning_hair", "slow_beard_growth"],
        "benefits": ["hair_growth", "strengthening", "scalp_health"],
        "skin_types": [],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_coconut_oil",
        "name": "Coconut Oil",
        "inci_name": "Cocos Nucifera Oil",
        "concerns_addressed": ["dryness", "hair_damage", "beard_dryness", "rough_skin"],
        "benefits": ["deep_moisturizing", "conditioning", "antibacterial"],
        "skin_types": ["dry", "normal"],
        "hair_types": ["dry", "coarse", "curly"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 4,
    },
    {
        "id": "ing_glycerin",
        "name": "Glycerin",
        "inci_name": "Glycerin",
        "concerns_addressed": ["dryness", "dehydration", "barrier_damage"],
        "benefits": ["hydration", "moisture_retention", "barrier_repair"],
        "skin_types": ["all"],
        "hair_types": ["all"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_urea",
        "name": "Urea",
        "inci_name": "Urea",
        "concerns_addressed": ["dryness", "eczema", "psoriasis", "rough_skin", "calluses"],
        "benefits": ["hydration", "exfoliation", "barrier_repair"],
        "skin_types": ["dry", "sensitive"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_sulfur",
        "name": "Sulfur",
        "inci_name": "Sulfur",
        "concerns_addressed": ["acne", "dandruff", "scalp_issues", "seborrheic_dermatitis"],
        "benefits": ["acne_fighting", "scalp_health", "antifungal", "sebum_control"],
        "skin_types": ["oily", "acne_prone"],
        "hair_types": ["all"],
        "safe_for_pregnancy": False,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_probiotic",
        "name": "Probiotics",
        "inci_name": "Lactobacillus Ferment",
        "concerns_addressed": ["sensitive_skin", "redness", "acne", "rosacea", "barrier_damage"],
        "benefits": ["soothing", "barrier_repair", "anti_inflammatory"],
        "skin_types": ["sensitive", "all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_phytic_acid",
        "name": "Phytic Acid",
        "inci_name": "Phytic Acid",
        "concerns_addressed": ["hyperpigmentation", "aging", "oily_skin"],
        "benefits": ["brightening", "gentle_exfoliation", "antioxidant"],
        "skin_types": ["sensitive", "all"],
        "hair_types": [],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
    {
        "id": "ing_oat_extract",
        "name": "Colloidal Oat Extract",
        "inci_name": "Avena Sativa Kernel Flour",
        "concerns_addressed": ["sensitive_skin", "eczema", "redness", "irritation", "dryness"],
        "benefits": ["soothing", "moisturizing", "anti_inflammatory", "barrier_repair"],
        "skin_types": ["sensitive", "dry", "all"],
        "hair_types": ["dry"],
        "safe_for_pregnancy": True,
        "comedogenic_rating": 0,
    },
]


CONCERNS: list[dict[str, Any]] = [
    # Skin concerns
    {"id": "concern_acne", "name": "Acne", "category": "skin",
     "description": "Inflammatory skin condition causing pimples, blackheads, and cysts, often due to excess sebum and bacteria."},
    {"id": "concern_blackheads", "name": "Blackheads", "category": "skin",
     "description": "Open comedones where clogged pores are exposed to air and oxidise, turning dark."},
    {"id": "concern_whiteheads", "name": "Whiteheads", "category": "skin",
     "description": "Closed comedones where pores are clogged with sebum and dead skin cells beneath the surface."},
    {"id": "concern_oily_skin", "name": "Oily Skin", "category": "skin",
     "description": "Excess sebum production leading to a shiny complexion and enlarged pores."},
    {"id": "concern_dry_skin", "name": "Dry Skin", "category": "skin",
     "description": "Insufficient moisture in the skin resulting in tightness, flaking, and rough texture."},
    {"id": "concern_combination_skin", "name": "Combination Skin", "category": "skin",
     "description": "Mixed skin type with oily T-zone (forehead, nose, chin) and dry or normal cheeks."},
    {"id": "concern_sensitive_skin", "name": "Sensitive Skin", "category": "skin",
     "description": "Skin prone to reactions, redness, and irritation from environmental triggers or products."},
    {"id": "concern_hyperpigmentation", "name": "Hyperpigmentation", "category": "skin",
     "description": "Excess melanin production causing patches of skin to appear darker than surrounding areas."},
    {"id": "concern_dark_spots", "name": "Dark Spots", "category": "skin",
     "description": "Localised areas of increased pigmentation, often from sun exposure or post-acne marks."},
    {"id": "concern_melasma", "name": "Melasma", "category": "skin",
     "description": "Hormonal or sun-triggered hyperpigmentation forming symmetric brown or grey-brown patches."},
    {"id": "concern_redness", "name": "Redness", "category": "skin",
     "description": "Persistent or intermittent skin redness due to dilated blood vessels, irritation, or rosacea."},
    {"id": "concern_rosacea", "name": "Rosacea", "category": "skin",
     "description": "Chronic skin condition causing facial redness, visible blood vessels, and sometimes pustules."},
    {"id": "concern_wrinkles", "name": "Wrinkles", "category": "skin",
     "description": "Deep creases in the skin resulting from aging, sun damage, and repeated facial expressions."},
    {"id": "concern_fine_lines", "name": "Fine Lines", "category": "skin",
     "description": "Early shallow lines caused by loss of collagen and elastin, or dehydration."},
    {"id": "concern_aging", "name": "Aging", "category": "skin",
     "description": "Progressive loss of skin firmness, elasticity, and radiance with increasing age."},
    {"id": "concern_dullness", "name": "Dullness", "category": "skin",
     "description": "Lack of skin radiance due to dead cell buildup, dehydration, or poor circulation."},
    {"id": "concern_uneven_tone", "name": "Uneven Tone", "category": "skin",
     "description": "Patchy or inconsistent skin colour from pigmentation differences across the face."},
    {"id": "concern_large_pores", "name": "Large Pores", "category": "skin",
     "description": "Visibly enlarged pore openings commonly caused by excess sebum or loss of skin elasticity."},
    {"id": "concern_dark_circles", "name": "Dark Circles", "category": "skin",
     "description": "Discolouration under the eyes from vascular pooling, pigmentation, or hollowness."},
    {"id": "concern_puffiness", "name": "Puffiness", "category": "skin",
     "description": "Under-eye swelling caused by fluid retention, allergies, or sleep deprivation."},
    {"id": "concern_under_eye_bags", "name": "Under-Eye Bags", "category": "skin",
     "description": "Mild swelling or puffiness directly under the eyes, often worsening with age."},
    {"id": "concern_sunburn", "name": "Sunburn", "category": "skin",
     "description": "Acute skin damage from overexposure to UV radiation causing redness, pain, and peeling."},
    {"id": "concern_sun_damage", "name": "Sun Damage", "category": "skin",
     "description": "Cumulative UV-induced changes including spots, texture loss, and premature aging."},
    {"id": "concern_eczema", "name": "Eczema", "category": "skin",
     "description": "Chronic inflammatory skin condition causing intense itching, dry patches, and rashes."},
    {"id": "concern_psoriasis", "name": "Psoriasis", "category": "skin",
     "description": "Autoimmune condition causing rapid skin cell turnover resulting in scaly, itchy plaques."},
    {"id": "concern_barrier_damage", "name": "Barrier Damage", "category": "skin",
     "description": "Compromised skin barrier allowing moisture loss and increased sensitivity to irritants."},
    # Hair concerns
    {"id": "concern_hair_fall", "name": "Hair Fall", "category": "hair",
     "description": "Excessive shedding of hair strands beyond the normal 50-100 per day."},
    {"id": "concern_thinning_hair", "name": "Thinning Hair", "category": "hair",
     "description": "Reduction in hair density and diameter, often linked to genetics, hormones, or nutrition."},
    {"id": "concern_dandruff", "name": "Dandruff", "category": "hair",
     "description": "Flaking of scalp skin caused by yeast overgrowth or dry scalp conditions."},
    {"id": "concern_scalp_flaking", "name": "Scalp Flaking", "category": "hair",
     "description": "Visible skin flakes from the scalp, a hallmark symptom of dandruff or dry scalp."},
    {"id": "concern_frizz", "name": "Frizz", "category": "hair",
     "description": "Hair cuticle roughness causing flyaways and lack of smoothness, often humidity-related."},
    {"id": "concern_damaged_hair", "name": "Damaged Hair", "category": "hair",
     "description": "Hair with compromised cuticle integrity from heat, chemical, or mechanical stress."},
    {"id": "concern_dry_hair", "name": "Dry Hair", "category": "hair",
     "description": "Hair lacking moisture and natural oils resulting in brittleness and dullness."},
    {"id": "concern_oily_scalp", "name": "Oily Scalp", "category": "hair",
     "description": "Excess sebum on the scalp leading to greasy roots and limp-looking hair."},
    {"id": "concern_split_ends", "name": "Split Ends", "category": "hair",
     "description": "Frayed tips of hair strands caused by dryness, heat, or mechanical damage."},
    {"id": "concern_hair_breakage", "name": "Hair Breakage", "category": "hair",
     "description": "Mid-shaft snapping of hair strands due to protein deficiency or over-processing."},
    # Men's grooming concerns
    {"id": "concern_beard_dryness", "name": "Beard Dryness", "category": "hair",
     "description": "Lack of moisture in beard hair and underlying skin causing itchiness and flaking."},
    {"id": "concern_patchy_beard", "name": "Patchy Beard", "category": "hair",
     "description": "Uneven beard growth with sparse or missing areas on the face."},
    {"id": "concern_slow_beard_growth", "name": "Slow Beard Growth", "category": "hair",
     "description": "Slower than desired rate of facial hair growth."},
    # Body concerns
    {"id": "concern_stretch_marks", "name": "Stretch Marks", "category": "general",
     "description": "Streaks or stripes on skin from rapid stretching due to growth, pregnancy, or weight changes."},
    {"id": "concern_body_odor", "name": "Body Odor", "category": "general",
     "description": "Unpleasant smell from bacterial breakdown of sweat, particularly in the underarm area."},
    {"id": "concern_rough_skin", "name": "Rough Skin", "category": "skin",
     "description": "Uneven, bumpy skin texture from dryness, keratosis pilaris, or dead cell buildup."},
    {"id": "concern_ingrown_hairs", "name": "Ingrown Hairs", "category": "skin",
     "description": "Hairs that curl back into the skin after shaving or waxing causing bumps and inflammation."},
]


BENEFITS: list[dict[str, Any]] = [
    {"id": "ben_hydration", "name": "Hydration", "category": "skin"},
    {"id": "ben_brightening", "name": "Brightening", "category": "skin"},
    {"id": "ben_anti_aging", "name": "Anti-Aging", "category": "skin"},
    {"id": "ben_exfoliation", "name": "Exfoliation", "category": "skin"},
    {"id": "ben_soothing", "name": "Soothing", "category": "skin"},
    {"id": "ben_firming", "name": "Firming", "category": "skin"},
    {"id": "ben_plumping", "name": "Plumping", "category": "skin"},
    {"id": "ben_barrier_repair", "name": "Barrier Repair", "category": "skin"},
    {"id": "ben_sun_protection", "name": "Sun Protection", "category": "skin"},
    {"id": "ben_acne_fighting", "name": "Acne Fighting", "category": "skin"},
    {"id": "ben_pore_minimizing", "name": "Pore Minimizing", "category": "skin"},
    {"id": "ben_sebum_control", "name": "Sebum Control", "category": "skin"},
    {"id": "ben_antioxidant", "name": "Antioxidant", "category": "skin"},
    {"id": "ben_anti_inflammatory", "name": "Anti-Inflammatory", "category": "general"},
    {"id": "ben_antibacterial", "name": "Antibacterial", "category": "general"},
    {"id": "ben_hair_growth", "name": "Hair Growth", "category": "hair"},
    {"id": "ben_strengthening", "name": "Strengthening", "category": "hair"},
    {"id": "ben_smoothing", "name": "Smoothing", "category": "hair"},
    {"id": "ben_conditioning", "name": "Conditioning", "category": "hair"},
    {"id": "ben_deep_moisturizing", "name": "Deep Moisturizing", "category": "general"},
    {"id": "ben_detox", "name": "Detox", "category": "skin"},
    {"id": "ben_depuffing", "name": "Depuffing", "category": "skin"},
    {"id": "ben_healing", "name": "Healing", "category": "general"},
    {"id": "ben_cell_turnover", "name": "Cell Turnover", "category": "skin"},
    {"id": "ben_even_tone", "name": "Even Tone", "category": "skin"},
    {"id": "ben_scalp_health", "name": "Scalp Health", "category": "hair"},
    {"id": "ben_antifungal", "name": "Antifungal", "category": "general"},
    {"id": "ben_moisture_retention", "name": "Moisture Retention", "category": "skin"},
    {"id": "ben_gentle_exfoliation", "name": "Gentle Exfoliation", "category": "skin"},
    {"id": "ben_melanin_inhibition", "name": "Melanin Inhibition", "category": "skin"},
]


SKIN_TYPES: list[dict[str, Any]] = [
    {
        "id": "stype_oily",
        "name": "Oily",
        "description": "Produces excess sebum, often appearing shiny with enlarged pores; prone to acne and blackheads.",
        "recommended_ingredients": [
            "niacinamide", "salicylic_acid", "tea_tree_oil", "witch_hazel",
            "hyaluronic_acid", "green_tea", "azelaic_acid", "glycolic_acid",
        ],
    },
    {
        "id": "stype_dry",
        "name": "Dry",
        "description": "Produces insufficient sebum; feels tight, flaky, or rough and is prone to irritation.",
        "recommended_ingredients": [
            "hyaluronic_acid", "ceramides", "shea_butter", "glycerin",
            "squalane", "panthenol", "lactic_acid", "oat_extract", "rosehip_oil",
        ],
    },
    {
        "id": "stype_combination",
        "name": "Combination",
        "description": "Features an oily T-zone with normal or dry cheeks; requires balanced care.",
        "recommended_ingredients": [
            "niacinamide", "hyaluronic_acid", "salicylic_acid", "glycerin",
            "lactic_acid", "ceramides", "green_tea",
        ],
    },
    {
        "id": "stype_normal",
        "name": "Normal",
        "description": "Well-balanced skin with few imperfections, small pores, and even tone.",
        "recommended_ingredients": [
            "hyaluronic_acid", "vitamin_c", "retinol", "peptides",
            "niacinamide", "glycerin", "ceramides",
        ],
    },
    {
        "id": "stype_sensitive",
        "name": "Sensitive",
        "description": "Reacts easily to products or environment with redness, stinging, or itching.",
        "recommended_ingredients": [
            "cica", "aloe_vera", "ceramides", "oat_extract", "glycerin",
            "panthenol", "azelaic_acid", "bakuchiol", "lactic_acid",
        ],
    },
    {
        "id": "stype_acne_prone",
        "name": "Acne Prone",
        "description": "Skin that frequently develops acne lesions due to clogged pores, excess oil, and bacteria.",
        "recommended_ingredients": [
            "salicylic_acid", "niacinamide", "benzoyl_peroxide", "azelaic_acid",
            "tea_tree_oil", "zinc_oxide", "cica", "mandelic_acid",
        ],
    },
    {
        "id": "stype_mature",
        "name": "Mature",
        "description": "Skin that shows signs of aging including wrinkles, loss of firmness, and reduced elasticity.",
        "recommended_ingredients": [
            "retinol", "peptides", "collagen", "vitamin_c", "resveratrol",
            "rosehip_oil", "hyaluronic_acid", "ceramides", "bakuchiol",
        ],
    },
]


HAIR_TYPES: list[dict[str, Any]] = [
    {
        "id": "htype_straight_fine",
        "name": "Straight Fine",
        "description": "Straight hair with a small diameter; often lacks volume and becomes oily quickly.",
        "texture": "fine",
        "recommended_ingredients": ["panthenol", "biotin", "hyaluronic_acid", "collagen", "glycerin"],
    },
    {
        "id": "htype_straight_medium",
        "name": "Straight Medium",
        "description": "Straight hair with medium diameter; relatively easy to manage.",
        "texture": "medium",
        "recommended_ingredients": ["panthenol", "keratin", "argan_oil", "biotin"],
    },
    {
        "id": "htype_straight_thick",
        "name": "Straight Thick",
        "description": "Straight hair with a large diameter; strong but can appear heavy and resistant to styling.",
        "texture": "coarse",
        "recommended_ingredients": ["keratin", "argan_oil", "shea_butter", "coconut_oil"],
    },
    {
        "id": "htype_wavy",
        "name": "Wavy",
        "description": "Hair with a loose S-shaped wave pattern; sits between straight and curly.",
        "texture": "medium",
        "recommended_ingredients": ["argan_oil", "panthenol", "keratin", "squalane", "aloe_vera"],
    },
    {
        "id": "htype_curly",
        "name": "Curly",
        "description": "Defined curl pattern prone to dryness and frizz due to uneven oil distribution.",
        "texture": "medium",
        "recommended_ingredients": ["shea_butter", "argan_oil", "coconut_oil", "glycerin", "aloe_vera"],
    },
    {
        "id": "htype_coily",
        "name": "Coily",
        "description": "Tight, springy coil pattern; very dry and fragile, requiring intensive moisture.",
        "texture": "fine",
        "recommended_ingredients": ["shea_butter", "castor_oil", "coconut_oil", "glycerin", "aloe_vera"],
    },
    {
        "id": "htype_dry",
        "name": "Dry Hair",
        "description": "Hair lacking sufficient moisture, appearing dull, brittle, and prone to breakage.",
        "texture": "varied",
        "recommended_ingredients": ["argan_oil", "shea_butter", "panthenol", "keratin", "coconut_oil"],
    },
    {
        "id": "htype_oily",
        "name": "Oily Hair",
        "description": "Scalp produces excess sebum causing roots to look greasy soon after washing.",
        "texture": "varied",
        "recommended_ingredients": ["tea_tree_oil", "peppermint_oil", "green_tea", "zinc_pyrithione"],
    },
    {
        "id": "htype_damaged",
        "name": "Damaged Hair",
        "description": "Hair with compromised cuticle structure from heat styling, bleaching, or chemical treatments.",
        "texture": "varied",
        "recommended_ingredients": ["keratin", "panthenol", "collagen", "argan_oil", "ceramides"],
    },
    {
        "id": "htype_color_treated",
        "name": "Color Treated",
        "description": "Hair that has been dyed and requires colour-safe, protective care to maintain vibrancy.",
        "texture": "varied",
        "recommended_ingredients": ["keratin", "panthenol", "argan_oil", "vitamin_e", "squalane"],
    },
    {
        "id": "htype_chemically_treated",
        "name": "Chemically Treated",
        "description": "Hair that has undergone perming, relaxing, or keratin treatments requiring protein support.",
        "texture": "varied",
        "recommended_ingredients": ["keratin", "panthenol", "collagen", "ceramides", "biotin"],
    },
    {
        "id": "htype_normal_hair",
        "name": "Normal Hair",
        "description": "Well-balanced hair with good moisture, shine, and manageability.",
        "texture": "medium",
        "recommended_ingredients": ["panthenol", "biotin", "argan_oil", "keratin"],
    },
]


# ─────────────────────────────────────────────────────────────────────────────
# SERIALISATION HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _save_json(data: list[dict[str, Any]], path: Path) -> None:
    """Serialise *data* to a JSON file at *path*."""
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def _save_csv(data: list[dict[str, Any]], path: Path) -> None:
    """Serialise *data* to a CSV file at *path*.

    List-valued fields are stored as pipe-separated strings.
    """
    if not data:
        return
    flat_rows: list[dict[str, Any]] = []
    for row in data:
        flat: dict[str, Any] = {}
        for k, v in row.items():
            if isinstance(v, list):
                flat[k] = "|".join(str(x) for x in v)
            else:
                flat[k] = v
        flat_rows.append(flat)

    fieldnames = list(flat_rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flat_rows)


def _save(data: list[dict[str, Any]], name: str, out_dir: Path) -> None:
    """Save *data* as both JSON and CSV under *out_dir*."""
    _save_json(data, out_dir / f"{name}.json")
    _save_csv(data, out_dir / f"{name}.csv")
    print(f"  [{name}] {len(data)} records → {name}.json, {name}.csv")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> dict[str, list[dict[str, Any]]]:
    """Generate and persist all master reference data."""
    print("=== Generating master data ===")

    datasets: dict[str, list[dict[str, Any]]] = {
        "categories": CATEGORIES,
        "brands": BRANDS,
        "ingredients": INGREDIENTS,
        "concerns": CONCERNS,
        "benefits": BENEFITS,
        "skin_types": SKIN_TYPES,
        "hair_types": HAIR_TYPES,
    }

    for name, data in datasets.items():
        _save(data, name, RAW_DIR)

    print("\n=== Summary ===")
    for name, data in datasets.items():
        print(f"  {name:<20}: {len(data):>4} records")

    total_subcategories = sum(len(c["subcategories"]) for c in CATEGORIES)
    print(f"\n  Total categories     : {len(CATEGORIES)}")
    print(f"  Total subcategories  : {total_subcategories}")
    print(f"  Total brands         : {len(BRANDS)}")
    print(f"  Total ingredients    : {len(INGREDIENTS)}")
    print(f"  Total concerns       : {len(CONCERNS)}")
    print(f"  Total benefits       : {len(BENEFITS)}")
    print(f"  Total skin types     : {len(SKIN_TYPES)}")
    print(f"  Total hair types     : {len(HAIR_TYPES)}")
    print("\n=== Done ===")

    return datasets


if __name__ == "__main__":
    main()
