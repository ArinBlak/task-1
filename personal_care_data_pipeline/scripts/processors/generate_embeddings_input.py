"""
generate_embeddings_input.py
============================
Prepares chunked, metadata-rich documents ready to be loaded into ChromaDB.

Reads products.json, faqs.json (optional), and routines (inline fallback)
from RAW_DIR and writes JSONL files per collection to EMBED_DIR, plus a
chromadb_manifest.json describing all collections.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import json
import uuid
from typing import Any

from config.settings import RAW_DIR, EMBED_DIR, SEED


# ── Helpers ────────────────────────────────────────────────────────────────────

def _uid() -> str:
    return str(uuid.uuid4())


def _load_json(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _load_json_safe(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return _load_json(path)


def _price_range(price_inr: float | int) -> str:
    if price_inr < 500:
        return "budget"
    elif price_inr <= 1500:
        return "mid"
    else:
        return "premium"


def _pipe(items: list[str]) -> str:
    return "|".join(str(i) for i in items if i)


# ── Inline routines (same 40 as generate_graph.py) ────────────────────────────

def _generate_routines() -> list[dict]:
    """Return 40 routine definitions for embedding."""
    return [
        {
            "id": f"routine_{i+1:03d}",
            "name": name,
            "skin_type": skin_type,
            "hair_type": hair_type,
            "concern": concern,
            "steps": steps,
            "frequency": frequency,
            "product_types": product_types,
        }
        for i, (name, skin_type, hair_type, concern, steps, frequency, product_types) in enumerate([
            # SKIN ROUTINES
            (
                "Basic 3-Step Morning Routine for Oily Skin",
                "oily", None, "oily_skin",
                ["Gel cleanser", "Oil-free moisturizer", "Broad-spectrum SPF 50 sunscreen"],
                "daily morning",
                "gel cleanser, oil-free moisturizer, SPF 50 sunscreen",
            ),
            (
                "Acne-Fighting Routine",
                "acne-prone", None, "acne",
                ["Salicylic acid cleanser", "Niacinamide serum", "Oil-free moisturizer", "SPF 50 sunscreen"],
                "twice daily (morning and night)",
                "salicylic acid cleanser, niacinamide serum, oil-free moisturizer, SPF sunscreen",
            ),
            (
                "Anti-Aging Night Routine",
                "normal to dry", None, "aging, wrinkles, fine lines",
                ["Gentle cleanser", "Vitamin C serum (PM skip)", "Retinol treatment", "Ceramide moisturizer"],
                "nightly",
                "gentle cleanser, vitamin C serum, retinol, ceramide moisturizer",
            ),
            (
                "Brightening Routine",
                "all skin types", None, "hyperpigmentation, dullness",
                ["Gentle cleanser", "Vitamin C serum", "Niacinamide toner", "SPF 50 sunscreen"],
                "daily morning",
                "gentle cleanser, vitamin C serum, niacinamide toner, SPF 50 sunscreen",
            ),
            (
                "Hydrating Routine for Dry Skin",
                "dry", None, "dry skin, dehydration",
                ["Cream cleanser", "Hyaluronic acid serum", "Ceramide moisturizer", "SPF sunscreen"],
                "twice daily (morning and night)",
                "cream cleanser, hyaluronic acid serum, ceramide moisturizer, SPF sunscreen",
            ),
            (
                "Beginner Skincare Routine",
                "all skin types", None, "general skin health",
                ["Gentle cleanser", "Basic moisturizer", "SPF sunscreen"],
                "daily morning",
                "gentle cleanser, basic moisturizer, SPF sunscreen",
            ),
            (
                "Sensitive Skin Calming Routine",
                "sensitive", None, "redness, irritation",
                ["Fragrance-free cleanser", "CICA serum", "Ceramide moisturizer", "Mineral SPF"],
                "twice daily (morning and night)",
                "fragrance-free cleanser, CICA serum, ceramide moisturizer, mineral SPF",
            ),
            (
                "Dark Circle Treatment Routine",
                "all skin types", None, "dark circles, puffiness",
                ["Gentle cleanser", "Vitamin C eye cream", "Caffeine eye serum", "Moisturizer"],
                "twice daily (morning and night)",
                "gentle cleanser, vitamin C eye cream, caffeine eye serum, moisturizer",
            ),
            (
                "Combination Skin Balancing Routine",
                "combination", None, "oily T-zone, dry cheeks",
                ["Balancing cleanser", "Niacinamide toner", "Lightweight gel moisturizer", "SPF sunscreen"],
                "daily morning",
                "balancing cleanser, niacinamide toner, lightweight gel moisturizer, SPF sunscreen",
            ),
            (
                "Hyperpigmentation Correction Routine",
                "all skin types", None, "hyperpigmentation, dark spots",
                ["Gentle cleanser", "Alpha arbutin serum", "Vitamin C serum", "Kojic acid moisturizer", "SPF 50+"],
                "daily morning",
                "gentle cleanser, alpha arbutin serum, vitamin C serum, kojic acid moisturizer, SPF 50+",
            ),
            (
                "Pore Minimizing Routine",
                "oily, combination", None, "large pores",
                ["BHA cleanser", "Niacinamide toner", "Clay mask (twice weekly)", "Oil-free moisturizer"],
                "twice daily; mask twice weekly",
                "BHA cleanser, niacinamide toner, clay mask, oil-free moisturizer",
            ),
            (
                "Redness Reduction Routine",
                "sensitive, rosacea-prone", None, "redness, rosacea",
                ["Gentle cleanser", "Azelaic acid serum", "CICA moisturizer", "Mineral SPF"],
                "twice daily (morning and night)",
                "gentle cleanser, azelaic acid serum, CICA moisturizer, mineral SPF",
            ),
            (
                "Exfoliating Weekly Routine",
                "all skin types", None, "dullness, texture",
                ["Cleanser", "AHA/BHA exfoliant (twice weekly)", "Hydrating serum", "Rich moisturizer"],
                "twice weekly exfoliation; daily cleanse",
                "cleanser, AHA/BHA exfoliant, hydrating serum, rich moisturizer",
            ),
            (
                "Sunscreen-First Daily Routine",
                "all skin types", None, "sun damage prevention",
                ["Gentle cleanser", "Antioxidant serum", "Moisturizer", "SPF 50 PA++++"],
                "daily morning",
                "gentle cleanser, antioxidant serum, moisturizer, SPF 50 PA++++",
            ),
            (
                "Anti-Dullness Glow Routine",
                "dull, uneven skin", None, "dullness, uneven tone",
                ["Enzyme cleanser", "Glycolic acid toner", "Vitamin C serum", "Brightening moisturizer"],
                "daily morning",
                "enzyme cleanser, glycolic acid toner, vitamin C serum, brightening moisturizer",
            ),
            (
                "Barrier Repair Night Routine",
                "dry, damaged barrier", None, "barrier damage",
                ["Oil cleanser", "Gentle foam cleanser (double cleanse)", "Ceramide serum", "Thick ceramide moisturizer"],
                "nightly",
                "oil cleanser, foam cleanser, ceramide serum, thick moisturizer",
            ),
            (
                "Neck and Décolletage Routine",
                "all skin types", None, "aging, neglected neck area",
                ["Gentle cleanser", "Retinol serum", "Peptide moisturizer", "SPF on neck"],
                "twice daily (morning and night)",
                "gentle cleanser, retinol serum, peptide moisturizer, SPF sunscreen",
            ),
            (
                "Minimalist One-Product Glow Routine",
                "all skin types", None, "general skin health, pores",
                ["Micellar water", "Niacinamide 10% serum", "SPF moisturizer"],
                "daily morning",
                "micellar water, niacinamide 10% serum, SPF moisturizer",
            ),
            (
                "Melasma Management Routine",
                "all skin types", None, "melasma, hyperpigmentation",
                ["Gentle cleanser", "Tranexamic acid serum", "Kojic acid cream", "SPF 50+++ (reapply every 2 hours)"],
                "daily morning with reapplication of SPF",
                "gentle cleanser, tranexamic acid serum, kojic acid cream, SPF 50+++",
            ),
            (
                "Eczema-Prone Skin Routine",
                "sensitive, eczema-prone", None, "eczema, dry sensitive skin",
                ["Soap-free cleanser", "Colloidal oat moisturizer", "Ceramide cream", "Mineral sunscreen"],
                "twice daily (morning and night)",
                "soap-free cleanser, colloidal oat moisturizer, ceramide cream, mineral sunscreen",
            ),
            # HAIR ROUTINES
            (
                "Hair Fall Prevention Routine",
                None, "all hair types", "hair fall",
                ["Biotin shampoo", "Scalp-stimulating hair mask (once weekly)", "Light hair oil (pre-wash)"],
                "3 times per week; mask once weekly",
                "biotin shampoo, scalp hair mask, light hair oil",
            ),
            (
                "Anti-Dandruff Hair Routine",
                None, "all hair types", "dandruff, scalp flaking",
                ["Zinc pyrithione shampoo", "Scalp serum with salicylic acid", "Light conditioner"],
                "3 times per week",
                "zinc pyrithione shampoo, salicylic acid scalp serum, light conditioner",
            ),
            (
                "Dry Hair Deep Nourishment Routine",
                None, "dry, coarse hair", "dry hair, breakage",
                ["Sulfate-free shampoo", "Deep conditioning mask", "Argan oil leave-in"],
                "twice weekly",
                "sulfate-free shampoo, deep conditioning mask, argan oil leave-in",
            ),
            (
                "Frizz Control Routine",
                None, "all hair types", "frizz, humidity",
                ["Smoothing shampoo", "Keratin conditioner", "Anti-frizz hair serum"],
                "twice weekly",
                "smoothing shampoo, keratin conditioner, anti-frizz serum",
            ),
            (
                "Oily Scalp Routine",
                None, "fine, oily scalp", "oily scalp",
                ["Clarifying shampoo", "Lightweight conditioner (ends only)", "Scalp balancing toner"],
                "daily or every other day",
                "clarifying shampoo, lightweight conditioner, scalp toner",
            ),
            (
                "Damaged Hair Repair Routine",
                None, "damaged, over-processed hair", "damaged hair, breakage",
                ["Protein repair shampoo", "Keratin treatment mask (twice weekly)", "Hair oil for ends"],
                "twice weekly",
                "protein shampoo, keratin mask, hair oil",
            ),
            (
                "Curly Hair Moisture Routine",
                None, "curly hair", "dry curly hair, frizz",
                ["Co-wash or gentle shampoo", "Rich curl conditioner", "Curl-defining cream"],
                "twice weekly",
                "gentle shampoo or co-wash, rich curl conditioner, curl-defining cream",
            ),
            (
                "Scalp Detox Routine",
                None, "all hair types", "product buildup, scalp issues",
                ["Scalp scrub (once weekly)", "Clarifying shampoo", "Nourishing conditioner"],
                "once weekly",
                "scalp scrub, clarifying shampoo, nourishing conditioner",
            ),
            (
                "Split End Prevention Routine",
                None, "all hair types", "split ends",
                ["Gentle shampoo", "Strengthening conditioner", "Split-end repair serum"],
                "twice weekly",
                "gentle shampoo, strengthening conditioner, split-end serum",
            ),
            (
                "Hair Thinning Volumizing Routine",
                None, "fine, thinning hair", "thinning hair",
                ["Volumizing shampoo", "Lightweight conditioner", "Biotin scalp serum"],
                "3 times per week",
                "volumizing shampoo, lightweight conditioner, biotin scalp serum",
            ),
            # BEARD ROUTINES
            (
                "Basic Beard Grooming Routine",
                None, "beard", "beard dryness, itching",
                ["Beard wash", "Beard oil", "Beard balm"],
                "daily",
                "beard wash, beard oil, beard balm",
            ),
            (
                "Beard Growth Routine",
                None, "beard", "patchy beard, slow beard growth",
                ["Gentle face wash", "Castor oil massage on beard", "Beard serum with redensyl"],
                "nightly",
                "face wash, castor oil, beard growth serum",
            ),
            # BODY CARE ROUTINES
            (
                "Daily Body Moisturizing Routine",
                "all skin types", None, "dry skin, rough skin",
                ["Moisturizing body wash", "Body lotion (apply while skin is damp)", "Body SPF for exposed areas"],
                "daily",
                "body wash, body lotion, body SPF",
            ),
            (
                "Body Brightening Routine",
                "all skin types", None, "body hyperpigmentation, dull skin",
                ["Exfoliating body scrub (twice weekly)", "Vitamin C body lotion", "SPF on arms and legs"],
                "twice weekly exfoliation; daily moisturize",
                "body scrub, vitamin C body lotion, SPF",
            ),
            (
                "Stretch Mark Care Routine",
                "all skin types", None, "stretch marks",
                ["Gentle cleanser", "Rosehip oil massage", "Shea butter body cream"],
                "nightly",
                "gentle cleanser, rosehip oil, shea butter body cream",
            ),
            # LIP CARE
            (
                "Lip Care Routine",
                "all skin types", None, "dry, chapped lips",
                ["Honey lip scrub (twice weekly)", "SPF lip balm", "Overnight lip mask"],
                "daily; scrub twice weekly",
                "lip scrub, SPF lip balm, overnight lip mask",
            ),
            # EYE CARE
            (
                "Under-Eye De-Puffing Morning Routine",
                "all skin types", None, "puffiness, dark circles",
                ["Cold water splash or chilled jade roller", "Caffeine eye serum", "SPF eye cream"],
                "daily morning",
                "caffeine eye serum, SPF eye cream",
            ),
            # COMPREHENSIVE ROUTINES
            (
                "Complete Anti-Aging Regimen",
                "mature, aging skin", None, "aging, wrinkles, fine lines, sagging",
                [
                    "Step 1 (AM & PM): Gentle cleanser",
                    "Step 2 (AM): Vitamin C serum",
                    "Step 3 (PM only): Retinol treatment",
                    "Step 4 (AM & PM): Peptide eye cream",
                    "Step 5 (AM & PM): Rich ceramide moisturizer",
                    "Step 6 (AM only): SPF 50+",
                ],
                "twice daily (AM/PM split steps)",
                "gentle cleanser, vitamin C serum, retinol, peptide eye cream, ceramide moisturizer, SPF 50+",
            ),
            (
                "Glass Skin Routine (Korean-Inspired)",
                "all skin types", None, "dullness, dehydration, texture",
                [
                    "Step 1: Oil cleanser",
                    "Step 2: Foam cleanser (double cleanse)",
                    "Step 3: Hydrating toner",
                    "Step 4: Serum essence",
                    "Step 5: Targeted serum",
                    "Step 6: Sheet mask (3 times weekly)",
                    "Step 7: Moisturizer",
                ],
                "twice daily; sheet mask 3 times weekly",
                "oil cleanser, foam cleanser, hydrating toner, essence, serum, sheet mask, moisturizer",
            ),
            (
                "Quick 5-Minute Night Routine",
                "all skin types", None, "aging, general skin health",
                ["Micellar cleanser", "Retinol serum", "Night moisturizer"],
                "nightly",
                "micellar cleanser, retinol serum, night moisturizer",
            ),
        ])
    ]


# ── Ingredient knowledge data ──────────────────────────────────────────────────

INGREDIENT_KNOWLEDGE: list[dict] = [
    {
        "name": "Niacinamide",
        "inci_name": "Niacinamide",
        "concerns": ["large pores", "hyperpigmentation", "oily skin", "redness", "acne"],
        "benefits": ["pore minimizing", "brightening", "oil control", "anti-inflammatory"],
        "skin_types": ["oily", "combination", "sensitive", "all"],
        "education": (
            "Niacinamide (vitamin B3) is one of the most versatile and well-tolerated active ingredients in skincare. "
            "It works by inhibiting melanosome transfer from melanocytes to keratinocytes, effectively reducing dark spots "
            "and evening skin tone. At concentrations of 2–5% it reduces sebum production and visibly tightens pores, "
            "while also strengthening the skin barrier by boosting ceramide synthesis."
        ),
    },
    {
        "name": "Vitamin C",
        "inci_name": "Ascorbic Acid",
        "concerns": ["hyperpigmentation", "dullness", "aging", "dark spots", "sun damage"],
        "benefits": ["brightening", "antioxidant", "collagen synthesis", "anti-aging"],
        "skin_types": ["all", "normal", "dry", "combination"],
        "education": (
            "Vitamin C (ascorbic acid) is a potent antioxidant that neutralises free radicals generated by UV and "
            "pollution exposure. It inhibits tyrosinase, the enzyme central to melanin production, making it highly "
            "effective against hyperpigmentation and dark spots. It also stimulates collagen synthesis, helping to "
            "firm skin and reduce fine lines over consistent use."
        ),
    },
    {
        "name": "Retinol",
        "inci_name": "Retinol",
        "concerns": ["wrinkles", "fine lines", "aging", "uneven tone", "acne"],
        "benefits": ["anti-aging", "cell turnover", "firming", "acne-fighting"],
        "skin_types": ["normal", "combination", "oily"],
        "education": (
            "Retinol is a vitamin A derivative that accelerates skin cell turnover, encouraging the shedding of dull "
            "surface cells and the production of newer, smoother ones. It stimulates fibroblasts to produce more "
            "collagen, reducing the depth of wrinkles over time. Retinol should be introduced gradually (2–3 nights "
            "per week) to minimise initial irritation and always followed by SPF during the day."
        ),
    },
    {
        "name": "Hyaluronic Acid",
        "inci_name": "Sodium Hyaluronate",
        "concerns": ["dry skin", "dehydration", "fine lines", "dullness"],
        "benefits": ["hydration", "plumping", "moisture retention", "soothing"],
        "skin_types": ["all", "dry", "sensitive", "combination"],
        "education": (
            "Hyaluronic acid (HA) is a naturally occurring polysaccharide in the dermis capable of holding up to "
            "1,000 times its weight in water. Topical HA draws moisture from the environment into the upper layers "
            "of skin, providing immediate plumping and reducing the appearance of fine lines. Low-molecular-weight HA "
            "penetrates more deeply while high-molecular-weight HA forms a protective film on the surface."
        ),
    },
    {
        "name": "Salicylic Acid",
        "inci_name": "Salicylic Acid",
        "concerns": ["acne", "blackheads", "whiteheads", "oily skin", "large pores"],
        "benefits": ["exfoliation", "pore minimizing", "acne-fighting", "sebum control"],
        "skin_types": ["oily", "combination", "acne-prone"],
        "education": (
            "Salicylic acid is a beta-hydroxy acid (BHA) that is lipid-soluble, allowing it to penetrate into pores "
            "and dissolve the sebum and dead cells that cause blackheads and acne. It has anti-inflammatory properties "
            "that reduce redness around blemishes. Regular use at 0.5–2% concentration prevents future breakouts by "
            "keeping pores clear without over-stripping the skin."
        ),
    },
    {
        "name": "Glycolic Acid",
        "inci_name": "Glycolic Acid",
        "concerns": ["dullness", "aging", "hyperpigmentation", "uneven texture"],
        "benefits": ["exfoliation", "brightening", "resurfacing", "collagen stimulation"],
        "skin_types": ["normal", "oily", "combination"],
        "education": (
            "Glycolic acid, the smallest alpha-hydroxy acid (AHA), exfoliates the outermost skin layer by dissolving "
            "the bonds between dead skin cells and revealing fresher, more radiant skin beneath. Its small molecular "
            "size enables some dermal penetration, where it stimulates collagen and glycosaminoglycan synthesis. "
            "Concentrations of 5–10% are effective for regular exfoliation; higher strengths are used in professional peels."
        ),
    },
    {
        "name": "Lactic Acid",
        "inci_name": "Lactic Acid",
        "concerns": ["dry skin", "dullness", "uneven tone", "mild hyperpigmentation"],
        "benefits": ["gentle exfoliation", "moisturizing", "brightening", "microbiome support"],
        "skin_types": ["dry", "sensitive", "normal", "combination"],
        "education": (
            "Lactic acid is a mild AHA derived from milk that exfoliates more gently than glycolic acid, making it "
            "suitable for sensitive and dry skin types. Unlike other AHAs, lactic acid also functions as a humectant, "
            "drawing moisture into the skin as it exfoliates. It improves skin texture, evens tone, and supports the "
            "natural skin microbiome, which helps maintain a healthy barrier."
        ),
    },
    {
        "name": "Ceramides",
        "inci_name": "Ceramide NP / Ceramide AP",
        "concerns": ["dry skin", "barrier damage", "eczema", "sensitivity"],
        "benefits": ["barrier repair", "moisturizing", "protective", "skin strengthening"],
        "skin_types": ["dry", "sensitive", "eczema-prone", "all"],
        "education": (
            "Ceramides are lipid molecules that make up roughly 50% of the skin's outer layer (stratum corneum), "
            "acting as the 'mortar' between skin cells to form a water-resistant barrier. Topical ceramide formulations "
            "replenish depleted barrier lipids, reducing transepidermal water loss (TEWL), calming irritation, and "
            "protecting against environmental damage. They are essential for anyone with eczema, rosacea, or disrupted "
            "barrier function."
        ),
    },
    {
        "name": "Peptides",
        "inci_name": "Palmitoyl Tripeptide-1 / Palmitoyl Tetrapeptide-7",
        "concerns": ["aging", "fine lines", "sagging", "wrinkles"],
        "benefits": ["firming", "anti-aging", "collagen stimulation", "skin strengthening"],
        "skin_types": ["mature", "normal", "dry", "combination"],
        "education": (
            "Peptides are short chains of amino acids — the building blocks of proteins like collagen and elastin. "
            "When applied topically, signal peptides communicate with fibroblasts to produce more collagen, while "
            "carrier peptides deliver trace minerals that support collagen synthesis. Regular use visibly improves "
            "skin firmness, elasticity, and fine line depth without the irritation associated with retinoids."
        ),
    },
    {
        "name": "Caffeine",
        "inci_name": "Caffeine",
        "concerns": ["dark circles", "puffiness", "under-eye bags"],
        "benefits": ["de-puffing", "energizing", "circulation boost", "antioxidant"],
        "skin_types": ["all"],
        "education": (
            "Topical caffeine is a vasoconstrictive agent that temporarily reduces puffiness and the appearance of "
            "dark circles by constricting dilated blood vessels around the eye area. It also has antioxidant properties "
            "that protect against UV-induced free radical damage. In eye serums and creams, caffeine concentrations of "
            "1–3% provide a visible tightening and brightening effect with regular use."
        ),
    },
    {
        "name": "Kojic Acid",
        "inci_name": "Kojic Acid",
        "concerns": ["hyperpigmentation", "dark spots", "melasma", "uneven tone"],
        "benefits": ["brightening", "depigmentation", "tyrosinase inhibition"],
        "skin_types": ["all", "normal", "combination"],
        "education": (
            "Kojic acid is a natural byproduct of fermented rice used in sake brewing that inhibits the enzyme "
            "tyrosinase, reducing melanin production. It is effective at concentrations of 1–4% for lightening dark "
            "spots, post-acne marks, and melasma. Kojic acid is often combined with vitamin C or alpha arbutin for "
            "synergistic brightening, and should always be paired with daily SPF to prevent re-pigmentation."
        ),
    },
    {
        "name": "Azelaic Acid",
        "inci_name": "Azelaic Acid",
        "concerns": ["acne", "rosacea", "hyperpigmentation", "redness"],
        "benefits": ["anti-inflammatory", "brightening", "anti-bacterial", "keratolytic"],
        "skin_types": ["sensitive", "acne-prone", "rosacea-prone", "all"],
        "education": (
            "Azelaic acid is a dicarboxylic acid found naturally in grains that has antibacterial, anti-inflammatory, "
            "and tyrosinase-inhibiting properties. At 10–20% it is clinically proven to treat both acne and rosacea "
            "while simultaneously improving hyperpigmentation, making it unique among active ingredients. It is safe "
            "for sensitive skin and during pregnancy, and can be used alongside most other actives."
        ),
    },
    {
        "name": "Alpha Arbutin",
        "inci_name": "Alpha-Arbutin",
        "concerns": ["hyperpigmentation", "dark spots", "uneven tone"],
        "benefits": ["brightening", "depigmentation", "even tone"],
        "skin_types": ["all", "sensitive", "normal"],
        "education": (
            "Alpha arbutin is a glycosylated hydroquinone derivative that inhibits tyrosinase activity to reduce "
            "melanin synthesis without the irritation or safety concerns associated with hydroquinone itself. "
            "At concentrations of 1–2%, alpha arbutin visibly fades existing dark spots and prevents the formation "
            "of new ones. It pairs well with vitamin C, niacinamide, and kojic acid in brightening routines."
        ),
    },
    {
        "name": "Tranexamic Acid",
        "inci_name": "Tranexamic Acid",
        "concerns": ["hyperpigmentation", "melasma", "dark spots"],
        "benefits": ["brightening", "depigmentation", "anti-inflammatory"],
        "skin_types": ["all", "sensitive"],
        "education": (
            "Tranexamic acid is a synthetic lysine derivative originally used medically to reduce bleeding that was "
            "discovered to inhibit the UV-induced activation of melanocytes. Unlike many brightening agents, it does "
            "not directly inhibit tyrosinase but instead interrupts the UV signalling pathway that triggers excess "
            "melanin production, making it exceptionally effective for melasma and persistent hyperpigmentation."
        ),
    },
    {
        "name": "Zinc Oxide",
        "inci_name": "Zinc Oxide",
        "concerns": ["sun damage", "acne", "redness", "sensitive skin"],
        "benefits": ["sun protection", "anti-inflammatory", "soothing", "broad-spectrum UV filter"],
        "skin_types": ["sensitive", "acne-prone", "all"],
        "education": (
            "Zinc oxide is a physical (mineral) UV filter that sits on the skin's surface and reflects both UVA and "
            "UVB radiation, providing true broad-spectrum protection without chemical absorption. Its anti-inflammatory "
            "properties also help calm acne-prone and rosacea-prone skin. It is the safest sunscreen active for "
            "sensitive skin, pregnant women, and children, and is non-comedogenic."
        ),
    },
    {
        "name": "Biotin",
        "inci_name": "Biotin (Vitamin B7)",
        "concerns": ["hair fall", "thinning hair", "brittle nails"],
        "benefits": ["hair strengthening", "growth support", "nail strengthening"],
        "skin_types": [],
        "education": (
            "Biotin (vitamin B7) is a water-soluble B-vitamin essential for keratin synthesis — the structural protein "
            "that forms hair, skin, and nails. While oral biotin supplementation is well-studied for hair loss related "
            "to biotin deficiency, topical biotin in shampoos and scalp serums helps strengthen the hair shaft, reduce "
            "breakage, and support overall scalp health by nourishing follicles."
        ),
    },
    {
        "name": "Keratin",
        "inci_name": "Hydrolyzed Keratin",
        "concerns": ["frizz", "damaged hair", "hair breakage", "split ends"],
        "benefits": ["smoothing", "strengthening", "frizz control", "shine enhancing"],
        "skin_types": [],
        "education": (
            "Hydrolyzed keratin is the broken-down form of the fibrous structural protein that makes up 95% of the "
            "hair shaft. When applied topically, small keratin peptide fragments penetrate the hair cortex and fill "
            "voids in damaged or porous hair, restoring strength, smoothness, and elasticity. Keratin treatments "
            "dramatically reduce frizz, improve manageability, and enhance shine in chemically treated or heat-damaged hair."
        ),
    },
    {
        "name": "Argan Oil",
        "inci_name": "Argania Spinosa Kernel Oil",
        "concerns": ["dry hair", "frizz", "beard dryness", "dry skin"],
        "benefits": ["nourishing", "moisturizing", "shine enhancing", "antioxidant"],
        "skin_types": ["dry", "normal"],
        "education": (
            "Argan oil, extracted from the kernels of the Moroccan argan tree, is exceptionally rich in oleic and "
            "linoleic fatty acids alongside vitamin E (tocopherol). For hair, it coats and smooths the cuticle to "
            "reduce frizz and impart brilliant shine without greasiness. For skin, it provides deep nourishment and "
            "antioxidant protection. It is non-comedogenic and absorbs rapidly, making it suitable for face, body, "
            "and beard use."
        ),
    },
    {
        "name": "Tea Tree Oil",
        "inci_name": "Melaleuca Alternifolia Leaf Oil",
        "concerns": ["acne", "dandruff", "scalp issues", "fungal infection"],
        "benefits": ["antimicrobial", "anti-inflammatory", "purifying", "antifungal"],
        "skin_types": ["oily", "acne-prone", "combination"],
        "education": (
            "Tea tree oil (Melaleuca alternifolia) contains terpinen-4-ol, its primary active compound, which "
            "disrupts the cell membranes of bacteria and fungi. At 5% concentration it is clinically comparable to "
            "5% benzoyl peroxide for acne treatment with fewer side effects. For dandruff caused by the Malassezia "
            "fungus, shampoos with 5% tea tree oil significantly reduce flaking and scalp itching. Always dilute "
            "tea tree oil before applying to skin."
        ),
    },
    {
        "name": "CICA (Centella Asiatica)",
        "inci_name": "Centella Asiatica Extract",
        "concerns": ["redness", "irritation", "sensitive skin", "wound healing"],
        "benefits": ["soothing", "healing", "anti-inflammatory", "barrier support"],
        "skin_types": ["sensitive", "rosacea-prone", "irritated", "all"],
        "education": (
            "Centella Asiatica (CICA or tiger grass) contains active compounds — asiaticoside, madecassoside, and "
            "asiatic acid — that have proven wound-healing, collagen-stimulating, and anti-inflammatory properties. "
            "CICA is particularly prized for calming redness, strengthening a weakened skin barrier, and soothing "
            "post-procedure irritation. It is one of the most extensively studied botanicals in dermatology and is "
            "safe for daily use on even the most reactive skin types."
        ),
    },
    {
        "name": "Aloe Vera",
        "inci_name": "Aloe Barbadensis Leaf Juice",
        "concerns": ["irritation", "sunburn", "dry skin", "redness"],
        "benefits": ["soothing", "cooling", "hydration", "anti-inflammatory"],
        "skin_types": ["sensitive", "dry", "oily", "all"],
        "education": (
            "Aloe vera gel contains polysaccharides (acemannan), anthraquinones, and vitamins A, C, and E that "
            "collectively provide soothing, anti-inflammatory, and mild antibacterial effects. It is highly effective "
            "for sunburn relief, where it reduces inflammation and prevents peeling. As a lightweight humectant, aloe "
            "vera also hydrates without adding grease, making it ideal for oily and sensitive skin types."
        ),
    },
    {
        "name": "Shea Butter",
        "inci_name": "Butyrospermum Parkii Butter",
        "concerns": ["dry skin", "eczema", "rough skin", "stretch marks"],
        "benefits": ["deep moisturizing", "softening", "nourishing", "barrier protection"],
        "skin_types": ["dry", "eczema-prone", "normal"],
        "education": (
            "Shea butter is a rich fat derived from the nut of the African shea tree, composed primarily of stearic "
            "and oleic acids along with vitamins A and E. Its high fatty acid content makes it an exceptional "
            "emollient that softens and repairs very dry or rough skin, including eczematous and keratotic areas. "
            "Unrefined shea butter retains more active compounds and is more beneficial than refined versions, though "
            "refined shea has a lighter texture preferred in cosmetic formulations."
        ),
    },
    {
        "name": "Rosehip Oil",
        "inci_name": "Rosa Canina Fruit Oil",
        "concerns": ["scars", "aging", "hyperpigmentation", "stretch marks"],
        "benefits": ["regenerating", "nourishing", "brightening", "anti-aging"],
        "skin_types": ["dry", "normal", "mature"],
        "education": (
            "Rosehip oil is cold-pressed from the seeds of rose bushes and is exceptionally rich in trans-retinoic "
            "acid (a natural form of vitamin A), linoleic and linolenic fatty acids, and vitamin C. The natural "
            "retinoids accelerate cell turnover to fade scars and hyperpigmentation, while the essential fatty acids "
            "deeply nourish and restore elasticity. Regular use visibly reduces fine lines, post-acne marks, and "
            "stretch marks."
        ),
    },
    {
        "name": "Panthenol",
        "inci_name": "Panthenol (Vitamin B5)",
        "concerns": ["dry skin", "damaged hair", "irritation", "wound healing"],
        "benefits": ["moisturizing", "healing", "softening", "hair conditioning"],
        "skin_types": ["all", "sensitive", "dry"],
        "education": (
            "Panthenol (provitamin B5) is converted to pantothenic acid in the skin, where it acts as a humectant "
            "and emollient, drawing and retaining moisture in the skin and hair. In skincare, it accelerates wound "
            "healing and soothes irritated skin. In haircare, it penetrates the hair cortex, increases hair diameter "
            "and flexibility, and reduces breakage — making it a key ingredient in conditioning treatments for "
            "damaged or chemically processed hair."
        ),
    },
    {
        "name": "Zinc Pyrithione",
        "inci_name": "Pyrithione Zinc",
        "concerns": ["dandruff", "scalp flaking", "seborrheic dermatitis", "scalp issues"],
        "benefits": ["dandruff control", "scalp health", "antifungal", "antibacterial"],
        "skin_types": [],
        "education": (
            "Zinc pyrithione (ZPT) is the gold-standard active ingredient for anti-dandruff shampoos, effective at "
            "concentrations of 1–2%. It works by disrupting the membrane transport of the Malassezia yeast species "
            "responsible for seborrheic dermatitis and dandruff, reducing flaking and scalp itching. ZPT also has "
            "mild antibacterial properties and helps regulate sebum production on oily scalps."
        ),
    },
    {
        "name": "Mandelic Acid",
        "inci_name": "Mandelic Acid",
        "concerns": ["acne", "hyperpigmentation", "uneven tone", "aging"],
        "benefits": ["gentle exfoliation", "brightening", "anti-bacterial", "anti-aging"],
        "skin_types": ["sensitive", "acne-prone", "all"],
        "education": (
            "Mandelic acid is an AHA derived from bitter almonds with a larger molecular size than glycolic acid, "
            "meaning it penetrates skin more slowly and causes significantly less irritation. This makes it ideal for "
            "sensitive skin, darker skin tones, or those new to chemical exfoliants. Despite its gentleness, mandelic "
            "acid is effective at fading hyperpigmentation, unclogging pores, and providing mild anti-aging benefits."
        ),
    },
    {
        "name": "Collagen",
        "inci_name": "Hydrolyzed Collagen",
        "concerns": ["aging", "sagging", "wrinkles", "fine lines"],
        "benefits": ["firming", "plumping", "anti-aging", "moisturizing"],
        "skin_types": ["mature", "dry", "normal"],
        "education": (
            "Topical hydrolyzed collagen consists of collagen peptide fragments that, while too large to penetrate "
            "deeply and replace lost dermal collagen, function effectively as humectants and film-forming agents to "
            "plump and smooth the skin surface. More importantly, collagen peptides can signal dermal fibroblasts to "
            "upregulate endogenous collagen synthesis. For best anti-aging results, combine topical collagen with "
            "vitamin C, which is essential for collagen cross-linking."
        ),
    },
    {
        "name": "Jojoba Oil",
        "inci_name": "Simmondsia Chinensis Seed Oil",
        "concerns": ["dry skin", "oily skin", "beard dryness", "acne"],
        "benefits": ["moisturizing", "balancing", "nourishing", "non-comedogenic"],
        "skin_types": ["all", "oily", "combination", "dry"],
        "education": (
            "Jojoba oil is technically a liquid wax, structurally similar to human sebum, which gives it unique "
            "skin-balancing properties suitable for all skin types including oily and acne-prone. Its fatty acid "
            "profile — primarily eicosenoic acid — is not easily broken down by skin bacteria, reducing the risk of "
            "comedone formation. In haircare, jojoba oil softens and conditions the scalp without leaving residue, "
            "and it is a popular carrier oil for beard grooming."
        ),
    },
]


# ── Concern guides data ────────────────────────────────────────────────────────

CONCERN_GUIDES: list[dict] = [
    {
        "id": "cguide_acne",
        "name": "Acne",
        "slug": "acne",
        "description": "Acne is an inflammatory skin condition caused by clogged pores, excess sebum, and the Cutibacterium acnes bacterium, resulting in pimples, blackheads, cysts, and nodules.",
        "recommended_ingredients": ["Salicylic Acid", "Niacinamide", "Benzoyl Peroxide", "Azelaic Acid", "Tea Tree Oil", "Zinc", "Retinol"],
        "avoid": ["heavy occlusive oils", "comedogenic ingredients", "alcohol-heavy products", "over-exfoliation"],
        "routine_tip": "Use a BHA cleanser twice daily, apply niacinamide serum, and use oil-free moisturizer. Introduce retinol gradually at night for persistent acne.",
    },
    {
        "id": "cguide_blackheads",
        "name": "Blackheads",
        "slug": "blackheads",
        "description": "Blackheads (open comedones) are pores clogged with oxidized sebum and dead skin cells that appear dark on the skin surface.",
        "recommended_ingredients": ["Salicylic Acid", "Glycolic Acid", "Retinol", "Niacinamide", "Clay"],
        "avoid": ["pore strips (damage pores)", "manual squeezing", "thick occlusive creams"],
        "routine_tip": "Incorporate a BHA exfoliant 2–3 times per week. Regular clay masking helps absorb excess sebum. Retinol used consistently prevents new blackheads from forming.",
    },
    {
        "id": "cguide_oily_skin",
        "name": "Oily Skin",
        "slug": "oily_skin",
        "description": "Oily skin produces excess sebum, leading to a shiny appearance, enlarged pores, and increased susceptibility to acne and blackheads.",
        "recommended_ingredients": ["Niacinamide", "Salicylic Acid", "Zinc", "Hyaluronic Acid", "Glycolic Acid"],
        "avoid": ["heavy creams", "oil-based moisturizers", "alcohol-based toners (cause rebound oiliness)", "skipping moisturizer"],
        "routine_tip": "Use a gel-based cleanser, apply niacinamide to regulate oil, and choose oil-free gel moisturizers. Always use SPF — skipping it worsens sebum production.",
    },
    {
        "id": "cguide_dry_skin",
        "name": "Dry Skin",
        "slug": "dry_skin",
        "description": "Dry skin lacks sufficient moisture and natural oils, presenting as tight, flaky, rough, or dull skin with possible sensitivity and fine lines.",
        "recommended_ingredients": ["Hyaluronic Acid", "Ceramides", "Shea Butter", "Glycerin", "Squalane", "Panthenol", "Lactic Acid"],
        "avoid": ["harsh foaming cleansers", "alcohol-based products", "over-exfoliation", "hot water washing"],
        "routine_tip": "Cleanse with a cream or oil cleanser. Layer hydrating toner, hyaluronic acid serum, and a ceramide-rich moisturizer. Seal in hydration on slightly damp skin.",
    },
    {
        "id": "cguide_hyperpigmentation",
        "name": "Hyperpigmentation",
        "slug": "hyperpigmentation",
        "description": "Hyperpigmentation is the overproduction of melanin leading to dark patches, uneven skin tone, post-acne marks, and sun spots.",
        "recommended_ingredients": ["Vitamin C", "Niacinamide", "Alpha Arbutin", "Kojic Acid", "Azelaic Acid", "Tranexamic Acid", "Retinol"],
        "avoid": ["skipping SPF (critical)", "picking at acne", "fragrance-heavy products on affected areas"],
        "routine_tip": "Daily SPF 50+ is the most important step — without it, all brightening treatments are undermined. Combine vitamin C in AM with retinol or AHAs in PM for best results.",
    },
    {
        "id": "cguide_dark_circles",
        "name": "Dark Circles",
        "slug": "dark_circles",
        "description": "Dark circles under the eyes can be caused by pigmentation, blood vessel visibility, shadows from hollows, or a combination of these factors.",
        "recommended_ingredients": ["Caffeine", "Vitamin C", "Vitamin K", "Peptides", "Retinol", "Hyaluronic Acid"],
        "avoid": ["rubbing eyes", "excessive sodium intake (worsens puffiness)", "sleep deprivation"],
        "routine_tip": "Apply caffeine-based eye serum in the morning for de-puffing. Use a peptide eye cream at night for collagen support. Vitamin C eye cream helps with pigment-related darkness.",
    },
    {
        "id": "cguide_wrinkles",
        "name": "Wrinkles",
        "slug": "wrinkles",
        "description": "Wrinkles and fine lines result from collagen and elastin degradation, repeated facial movements, sun damage, and decreased cell turnover with age.",
        "recommended_ingredients": ["Retinol", "Peptides", "Vitamin C", "Hyaluronic Acid", "Ceramides", "Collagen", "Glycolic Acid"],
        "avoid": ["skipping SPF", "smoking", "sun exposure without protection", "extreme facial muscle repetition"],
        "routine_tip": "Introduce retinol gradually (start 2 nights per week). Use vitamin C every morning. Apply peptide-rich moisturizer daily. SPF is non-negotiable for preventing further wrinkle formation.",
    },
    {
        "id": "cguide_fine_lines",
        "name": "Fine Lines",
        "slug": "fine_lines",
        "description": "Fine lines are shallow surface-level creases, often appearing first around the eyes and mouth, that are precursors to deeper wrinkles.",
        "recommended_ingredients": ["Hyaluronic Acid", "Peptides", "Retinol", "Vitamin C", "Collagen", "Niacinamide"],
        "avoid": ["dehydrating products", "over-exfoliation", "alcohol-based formulas"],
        "routine_tip": "Keep skin well hydrated with layered hydrating serums. Introduce retinol for long-term collagen support. Plumping with hyaluronic acid provides immediate visible improvement.",
    },
    {
        "id": "cguide_large_pores",
        "name": "Large Pores",
        "slug": "large_pores",
        "description": "Large pores appear more prominent due to excess sebum production, loss of skin elasticity, or clogging with dead skin cells and debris.",
        "recommended_ingredients": ["Niacinamide", "Salicylic Acid", "Retinol", "AHAs", "Clay"],
        "avoid": ["heavy oils", "thick creams in the T-zone", "squeezing pores"],
        "routine_tip": "Use niacinamide daily to reduce pore appearance and sebum. Apply BHA exfoliant 2–3 times per week to keep pores clear. Retinol used long-term improves skin elasticity around pores.",
    },
    {
        "id": "cguide_redness",
        "name": "Redness",
        "slug": "redness",
        "description": "Facial redness can stem from rosacea, broken capillaries, sensitivity, irritation, or inflammation, presenting as persistent or transient red flushing.",
        "recommended_ingredients": ["CICA", "Azelaic Acid", "Niacinamide", "Ceramides", "Aloe Vera", "Green Tea Extract"],
        "avoid": ["fragrance", "alcohol-based products", "harsh exfoliants", "spicy food and alcohol triggers", "extreme temperatures"],
        "routine_tip": "Simplify your routine to fragrance-free, calming formulas. CICA and azelaic acid are the most effective active ingredients for redness reduction. Patch-test all new products.",
    },
    {
        "id": "cguide_dandruff",
        "name": "Dandruff",
        "slug": "dandruff",
        "description": "Dandruff (seborrheic dermatitis of the scalp) is caused by the Malassezia yeast, leading to flaking, itching, and scalp irritation.",
        "recommended_ingredients": ["Zinc Pyrithione", "Ketoconazole", "Selenium Sulfide", "Tea Tree Oil", "Salicylic Acid", "Piroctone Olamine"],
        "avoid": ["infrequent washing (allows yeast buildup)", "oil buildup without cleansing", "harsh sulfate shampoos on irritated scalp"],
        "routine_tip": "Use a zinc pyrithione or ketoconazole shampoo 2–3 times per week, massaging into the scalp and leaving on for 2–5 minutes before rinsing. Rotate with a moisturizing shampoo.",
    },
    {
        "id": "cguide_hair_fall",
        "name": "Hair Fall",
        "slug": "hair_fall",
        "description": "Hair fall (telogen effluvium or androgenic alopecia) involves excessive shedding beyond the normal 50–100 hairs per day, often due to nutritional deficiency, stress, hormonal changes, or genetics.",
        "recommended_ingredients": ["Biotin", "Redensyl", "Minoxidil (prescription)", "Caffeine", "Saw Palmetto", "Bhringraj", "Onion Seed Extract"],
        "avoid": ["tight hairstyles that cause traction", "heat styling without protection", "harsh chemical treatments"],
        "routine_tip": "Massage a biotin or redensyl scalp serum daily to stimulate follicles. Use a biotin shampoo. Address nutritional deficiencies (iron, vitamin D) through diet or supplementation.",
    },
    {
        "id": "cguide_frizz",
        "name": "Frizz",
        "slug": "frizz",
        "description": "Frizz occurs when the hair cuticle is raised, allowing moisture from the air to penetrate the hair shaft and cause swelling, resulting in a fluffy, unruly texture.",
        "recommended_ingredients": ["Keratin", "Argan Oil", "Dimethicone", "Panthenol", "Shea Butter"],
        "avoid": ["sulfate shampoos (strip natural oils)", "over-washing", "heat without protectant", "rough towel drying"],
        "routine_tip": "Use a smoothing shampoo and keratin conditioner. Apply a lightweight anti-frizz serum to damp hair. Air dry or diffuse on low heat. Use a microfiber towel to reduce cuticle damage.",
    },
    {
        "id": "cguide_damaged_hair",
        "name": "Damaged Hair",
        "slug": "damaged_hair",
        "description": "Hair damage manifests as dryness, breakage, split ends, and brittleness resulting from chemical processing (bleaching, colouring), heat styling, or mechanical stress.",
        "recommended_ingredients": ["Keratin", "Panthenol", "Argan Oil", "Protein Treatments", "Ceramides"],
        "avoid": ["additional chemical treatments", "high heat styling", "bleaching", "fine-tooth combing on wet hair"],
        "routine_tip": "Do a weekly protein mask or keratin treatment to fill structural gaps in the hair. Trim split ends every 6–8 weeks. Reduce heat styling and always use a heat protectant.",
    },
    {
        "id": "cguide_sensitive_skin",
        "name": "Sensitive Skin",
        "slug": "sensitive_skin",
        "description": "Sensitive skin reacts easily to products and environmental triggers, experiencing redness, stinging, itching, and inflammation more readily than other skin types.",
        "recommended_ingredients": ["Ceramides", "CICA", "Aloe Vera", "Panthenol", "Colloidal Oat Extract", "Azelaic Acid"],
        "avoid": ["fragrance", "alcohol", "essential oils in high concentrations", "harsh exfoliants", "multiple new products simultaneously"],
        "routine_tip": "Adopt a minimal routine: fragrance-free cleanser, ceramide moisturizer, mineral SPF. Patch-test all products for 48 hours before full application. Introduce one new product at a time.",
    },
    {
        "id": "cguide_eczema",
        "name": "Eczema",
        "slug": "eczema",
        "description": "Eczema (atopic dermatitis) is a chronic inflammatory skin condition causing dry, itchy, and inflamed patches, often linked to a compromised skin barrier and immune dysregulation.",
        "recommended_ingredients": ["Ceramides", "Colloidal Oat Extract", "Shea Butter", "Squalane", "Panthenol"],
        "avoid": ["fragranced products", "wool clothing on skin", "hot water bathing", "synthetic fabrics", "known allergens"],
        "routine_tip": "Moisturize immediately after bathing (within 3 minutes) to lock in hydration. Use a ceramide-rich cream, not lotion. Consult a dermatologist for prescription topicals during flare-ups.",
    },
    {
        "id": "cguide_sunburn",
        "name": "Sunburn",
        "slug": "sunburn",
        "description": "Sunburn is acute skin inflammation caused by excessive UV radiation exposure, presenting as redness, pain, swelling, and peeling.",
        "recommended_ingredients": ["Aloe Vera", "Panthenol", "Ceramides", "Hyaluronic Acid", "CICA"],
        "avoid": ["retinol and AHAs while sunburned", "exfoliating", "further sun exposure", "occlusive balms on freshly burned skin"],
        "routine_tip": "Cool the skin with cold compresses. Apply aloe vera gel liberally. Use a gentle, fragrance-free moisturizer. Stay well-hydrated. Avoid sun exposure until fully healed and resume SPF diligently.",
    },
    {
        "id": "cguide_melasma",
        "name": "Melasma",
        "slug": "melasma",
        "description": "Melasma is a chronic hyperpigmentation condition presenting as brown or grey-brown patches, most commonly on the face, triggered by UV exposure and hormonal factors.",
        "recommended_ingredients": ["Tranexamic Acid", "Kojic Acid", "Azelaic Acid", "Niacinamide", "Alpha Arbutin", "Vitamin C"],
        "avoid": ["skipping SPF (the most critical mistake)", "hormonal triggers", "sun exposure without protection", "aggressive exfoliation"],
        "routine_tip": "SPF 50+ (reapplied every 2 hours outdoors) is the foundation of all melasma treatment. Tranexamic acid and azelaic acid are first-line topical treatments. Results require 3–6 months of consistent use.",
    },
    {
        "id": "cguide_dullness",
        "name": "Dullness",
        "slug": "dullness",
        "description": "Dull skin lacks radiance and appears flat or grey due to dead cell buildup, dehydration, slow cell turnover, or oxidative stress.",
        "recommended_ingredients": ["Vitamin C", "Glycolic Acid", "Niacinamide", "Lactic Acid", "AHAs", "Retinol"],
        "avoid": ["irregular exfoliation", "skipping SPF", "inadequate sleep and hydration"],
        "routine_tip": "Exfoliate 2–3 times per week with an AHA to remove dead cell buildup. Use vitamin C every morning for antioxidant protection and glow. Keep skin hydrated to enhance natural luminosity.",
    },
    {
        "id": "cguide_uneven_tone",
        "name": "Uneven Tone",
        "slug": "uneven_tone",
        "description": "Uneven skin tone encompasses patchy discoloration, red spots, dark areas, and inconsistent pigmentation across the face.",
        "recommended_ingredients": ["Vitamin C", "Niacinamide", "AHAs", "Tranexamic Acid", "Alpha Arbutin", "Retinol"],
        "avoid": ["inconsistent SPF use", "picking at skin", "harsh actives without adequate sun protection"],
        "routine_tip": "Layer multiple brightening ingredients: niacinamide + vitamin C in AM, AHA or retinol in PM. Consistent daily SPF prevents re-darkening of any areas being treated.",
    },
    {
        "id": "cguide_puffiness",
        "name": "Puffiness",
        "slug": "puffiness",
        "description": "Facial puffiness, particularly under the eyes, results from fluid retention, poor lymphatic drainage, insufficient sleep, or excess sodium intake.",
        "recommended_ingredients": ["Caffeine", "Peptides", "Vitamin K", "Cucumber Extract"],
        "avoid": ["high-sodium diet", "alcohol", "sleep deprivation", "sleeping face-down"],
        "routine_tip": "Apply a cold caffeine-based eye serum in the morning. Use a jade roller or gua sha with gentle lymphatic drainage massage. Elevate head while sleeping to reduce overnight fluid pooling.",
    },
    {
        "id": "cguide_beard_dryness",
        "name": "Beard Dryness",
        "slug": "beard_dryness",
        "description": "Beard dryness and itching occur when natural sebum cannot adequately coat the entire length of beard hairs, leading to brittleness, flakiness, and skin irritation beneath the beard.",
        "recommended_ingredients": ["Argan Oil", "Jojoba Oil", "Shea Butter", "Vitamin E", "Panthenol"],
        "avoid": ["harsh beard washes with sulfates", "skipping moisturizer under beard", "hot water washing"],
        "routine_tip": "Apply 2–4 drops of beard oil (argan or jojoba based) daily to the beard and underlying skin. Use a beard balm with shea butter for additional moisture and hold. Wash with a gentle beard-specific cleanser.",
    },
    {
        "id": "cguide_split_ends",
        "name": "Split Ends",
        "slug": "split_ends",
        "description": "Split ends (trichoptilosis) occur when the protective cuticle of the hair is stripped away from the ends, causing the hair shaft to split into two or more strands.",
        "recommended_ingredients": ["Keratin", "Argan Oil", "Panthenol", "Dimethicone", "Protein Treatments"],
        "avoid": ["heat styling without protectant", "bleaching", "excessive brushing of wet hair", "skipping trims"],
        "routine_tip": "Trim hair every 6–8 weeks to remove existing splits before they travel up the shaft. Apply a split-end serum or oil to ends daily. Reduce heat styling and use a wide-tooth comb on wet hair.",
    },
    {
        "id": "cguide_scalp_issues",
        "name": "Scalp Issues",
        "slug": "scalp_issues",
        "description": "Scalp issues encompass a range of concerns including buildup, inflammation, sensitivity, psoriasis, and seborrheic dermatitis that affect scalp health and hair growth.",
        "recommended_ingredients": ["Zinc Pyrithione", "Salicylic Acid", "Tea Tree Oil", "Ketoconazole", "Piroctone Olamine", "CICA"],
        "avoid": ["product buildup without regular cleansing", "harsh scrubbing", "over-washing which strips the scalp"],
        "routine_tip": "Do a weekly scalp scrub to remove buildup. Use a scalp-specific serum with active ingredients. Consult a trichologist or dermatologist for persistent scalp conditions.",
    },
    {
        "id": "cguide_oily_scalp",
        "name": "Oily Scalp",
        "slug": "oily_scalp",
        "description": "An oily scalp produces excess sebum, making hair appear greasy quickly, often accompanied by flatness and potential scalp odour.",
        "recommended_ingredients": ["Zinc Pyrithione", "Salicylic Acid", "Tea Tree Oil", "Niacinamide"],
        "avoid": ["conditioning the scalp (apply only to ends)", "heavy oils on scalp", "infrequent washing", "silicone buildup"],
        "routine_tip": "Wash hair with a clarifying or balancing shampoo every 1–2 days. Condition ends only. Try a scalp-balancing serum with niacinamide or zinc to regulate sebum long-term.",
    },
]


# ── Collection Builders ────────────────────────────────────────────────────────

def build_product_chunks(products: list[dict]) -> list[dict]:
    """Generate 2 chunks per product: full embedding text + ingredient-focused text."""
    chunks = []
    for p in products:
        price_range = _price_range(p.get("price_inr", 0))
        base_meta = {
            "source_type": "product",
            "source_id": p["id"],
            "entity_name": p["name"],
            "category": p.get("category", ""),
            "subcategory": p.get("subcategory", ""),
            "brand": p.get("brand", ""),
            "concerns": _pipe(p.get("concerns_targeted", [])),
            "ingredients": _pipe(p.get("key_ingredients", [])),
            "skin_types": _pipe(p.get("skin_types", [])),
            "price_range": price_range,
            "collection": "products",
        }

        # Chunk 1: full embedding text
        embedding_text = p.get("embedding_text", p.get("description", ""))
        if embedding_text:
            chunks.append({
                "id": f"prod_{p['id']}_full",
                "text": embedding_text,
                "metadata": {**base_meta, "chunk_type": "full_embedding"},
            })

        # Chunk 2: ingredient-focused
        ingredients_str = ", ".join(p.get("key_ingredients", []))
        concerns_str = ", ".join(p.get("concerns_targeted", []))
        skin_str = ", ".join(p.get("skin_types", []))
        hair_str = ", ".join(p.get("hair_types", []))

        if hair_str:
            suitability = f"suitable for {skin_str} skin and {hair_str} hair"
        elif skin_str:
            suitability = f"suitable for {skin_str} skin"
        else:
            suitability = "suitable for general use"

        ingredient_text = (
            f"{p['name']} by {p.get('brand', 'Unknown Brand')} "
            f"contains {ingredients_str or 'various active ingredients'}. "
            f"It targets {concerns_str or 'general skin and hair concerns'} "
            f"and is {suitability}."
        )
        chunks.append({
            "id": f"prod_{p['id']}_ingredients",
            "text": ingredient_text,
            "metadata": {**base_meta, "chunk_type": "ingredient_focus"},
        })

    return chunks


def build_faq_chunks(faqs: list[dict]) -> list[dict]:
    chunks = []
    for faq in faqs:
        faq_id = faq.get("id", _uid())
        text = f"Q: {faq.get('question', '')}\nA: {faq.get('answer', '')}"
        chunks.append({
            "id": f"faq_{faq_id}",
            "text": text,
            "metadata": {
                "source_type": "faq",
                "source_id": faq_id,
                "entity_name": faq.get("question", "")[:80],
                "category": faq.get("category", ""),
                "subcategory": faq.get("subcategory", ""),
                "brand": "",
                "concerns": _pipe(faq.get("related_concerns", [])),
                "ingredients": _pipe(faq.get("related_ingredients", [])),
                "skin_types": _pipe(faq.get("skin_types", [])),
                "price_range": "",
                "collection": "faqs",
            },
        })
    return chunks


def build_ingredient_knowledge_chunks(ingredient_data: list[dict]) -> list[dict]:
    chunks = []
    for ing in ingredient_data:
        name = ing["name"]
        inci = ing.get("inci_name", name)
        concerns_joined = ", ".join(ing.get("concerns", []))
        benefits_joined = ", ".join(ing.get("benefits", []))
        skin_types_joined = ", ".join(ing.get("skin_types", [])) or "all skin types"
        education = ing.get("education", "")

        text = (
            f"Ingredient name: {name}. INCI: {inci}. "
            f"{name} helps with {concerns_joined}. "
            f"Benefits: {benefits_joined}. "
            f"Best for: {skin_types_joined} skin. "
            f"{education}"
        )

        slug = name.lower().replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_")
        chunks.append({
            "id": f"ing_knowledge_{slug}",
            "text": text,
            "metadata": {
                "source_type": "ingredient_knowledge",
                "source_id": f"ing_{slug}",
                "entity_name": name,
                "category": "ingredient",
                "subcategory": "",
                "brand": "",
                "concerns": _pipe(ing.get("concerns", [])),
                "ingredients": name,
                "skin_types": _pipe(ing.get("skin_types", [])),
                "price_range": "",
                "collection": "ingredient_knowledge",
            },
        })
    return chunks


def build_concern_guide_chunks(concern_guides: list[dict]) -> list[dict]:
    chunks = []
    for guide in concern_guides:
        name = guide["name"]
        description = guide.get("description", "")
        rec_ingredients = ", ".join(guide.get("recommended_ingredients", []))
        avoid = ", ".join(guide.get("avoid", []))
        routine_tip = guide.get("routine_tip", "")

        text = (
            f"Concern: {name}. "
            f"{description} "
            f"Recommended ingredients: {rec_ingredients}. "
            f"Avoid: {avoid}. "
            f"Routine tip: {routine_tip}"
        )

        chunks.append({
            "id": f"concern_guide_{guide['slug']}",
            "text": text,
            "metadata": {
                "source_type": "concern_guide",
                "source_id": guide["id"],
                "entity_name": name,
                "category": guide.get("category", "skin"),
                "subcategory": "",
                "brand": "",
                "concerns": name,
                "ingredients": _pipe(guide.get("recommended_ingredients", [])),
                "skin_types": "",
                "price_range": "",
                "collection": "concern_guides",
            },
        })
    return chunks


def build_routine_chunks(routines: list[dict]) -> list[dict]:
    chunks = []
    for r in routines:
        name = r["name"]
        skin_type = r.get("skin_type") or "all skin types"
        hair_type = r.get("hair_type")
        concern = r.get("concern", "general care")
        steps = r.get("steps", [])
        product_types = r.get("product_types", "")
        frequency = r.get("frequency", "")

        if hair_type:
            target_desc = f"For {hair_type} hair."
        elif skin_type and skin_type != "all skin types":
            target_desc = f"For {skin_type} skin."
        else:
            target_desc = "Suitable for all skin types."

        numbered_steps = " ".join(f"{i + 1}. {step}" for i, step in enumerate(steps))

        text = (
            f"Routine: {name}. "
            f"{target_desc} "
            f"Addresses: {concern}. "
            f"Steps: {numbered_steps} "
            f"Products needed: {product_types}. "
            f"Frequency: {frequency}."
        )

        chunks.append({
            "id": f"routine_{r['id']}",
            "text": text,
            "metadata": {
                "source_type": "routine",
                "source_id": r["id"],
                "entity_name": name,
                "category": "routine",
                "subcategory": concern,
                "brand": "",
                "concerns": concern,
                "ingredients": "",
                "skin_types": skin_type if skin_type != "all skin types" else "",
                "price_range": "",
                "collection": "routines",
            },
        })
    return chunks


# ── JSONL I/O ──────────────────────────────────────────────────────────────────

def _write_jsonl(path: Path, chunks: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for chunk in chunks:
            fh.write(json.dumps(chunk, ensure_ascii=False) + "\n")


def _read_jsonl(path: Path) -> list[dict]:
    chunks = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                chunks.append(json.loads(line))
    return chunks


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    print("=== Generating Embeddings Input (ChromaDB chunks) ===")

    EMBED_DIR.mkdir(parents=True, exist_ok=True)

    # ── Load source data ───────────────────────────────────────────────────────
    products = _load_json(RAW_DIR / "products.json")
    faqs = _load_json_safe(RAW_DIR / "faqs.json")
    routines_raw = _load_json_safe(RAW_DIR / "routines.json")

    print(f"  Loaded {len(products)} products")
    print(f"  FAQs: {len(faqs)}")

    if routines_raw:
        routines = routines_raw
        print(f"  Loaded {len(routines)} routines from routines.json")
    else:
        routines = _generate_routines()
        print(f"  Generated {len(routines)} routines inline")

    # ── Build collections ──────────────────────────────────────────────────────
    print("\n  Building collections ...")

    # Collection 1: Products
    product_chunks = build_product_chunks(products)
    print(f"    products: {len(product_chunks)} chunks (2 per product)")

    # Collection 2: FAQs
    faq_chunks = build_faq_chunks(faqs)
    print(f"    faqs: {len(faq_chunks)} chunks")

    # Collection 3: Ingredient knowledge
    ing_chunks = build_ingredient_knowledge_chunks(INGREDIENT_KNOWLEDGE)
    print(f"    ingredient_knowledge: {len(ing_chunks)} chunks")

    # Collection 4: Concern guides
    concern_chunks = build_concern_guide_chunks(CONCERN_GUIDES)
    print(f"    concern_guides: {len(concern_chunks)} chunks")

    # Collection 5: Routines
    routine_chunks = build_routine_chunks(routines)
    print(f"    routines: {len(routine_chunks)} chunks")

    # ── Write JSONL files ──────────────────────────────────────────────────────
    collection_files: dict[str, tuple[Path, list[dict]]] = {
        "products": (EMBED_DIR / "products_chunks.jsonl", product_chunks),
        "faqs": (EMBED_DIR / "faqs_chunks.jsonl", faq_chunks),
        "ingredient_knowledge": (EMBED_DIR / "ingredient_knowledge_chunks.jsonl", ing_chunks),
        "concern_guides": (EMBED_DIR / "concern_guides_chunks.jsonl", concern_chunks),
        "routines": (EMBED_DIR / "routines_chunks.jsonl", routine_chunks),
    }

    all_chunks: list[dict] = []
    for collection_name, (path, chunks) in collection_files.items():
        _write_jsonl(path, chunks)
        all_chunks.extend(chunks)
        print(f"    Saved {len(chunks):>5} chunks -> {path.name}")

    all_path = EMBED_DIR / "all_chunks.jsonl"
    _write_jsonl(all_path, all_chunks)
    print(f"    Saved {len(all_chunks):>5} chunks -> {all_path.name}  (combined)")

    # ── ChromaDB manifest ──────────────────────────────────────────────────────
    manifest: dict[str, Any] = {
        "total_chunks": len(all_chunks),
        "collections": {
            collection_name: {
                "file": path.name,
                "chunk_count": len(chunks),
                "description": {
                    "products": "Two chunks per product: full embedding text and ingredient-focused text.",
                    "faqs": "One chunk per FAQ entry formatted as Q/A.",
                    "ingredient_knowledge": "Educational knowledge chunks for 29 major skincare/haircare ingredients.",
                    "concern_guides": "Expert guide chunks for 25 skin and hair concerns.",
                    "routines": "Chunked routine descriptions for 40 skincare and haircare routines.",
                }.get(collection_name, ""),
            }
            for collection_name, (path, chunks) in collection_files.items()
        },
        "embedding_model_recommendation": "text-embedding-3-small (OpenAI) or all-MiniLM-L6-v2 (sentence-transformers)",
        "chromadb_distance_function": "cosine",
        "notes": [
            "Each chunk has a unique 'id' field suitable for ChromaDB document IDs.",
            "Metadata fields use pipe-separated strings for multi-value fields (concerns, ingredients, skin_types).",
            "price_range values: 'budget' (<500 INR), 'mid' (500-1500 INR), 'premium' (>1500 INR).",
            "Load each JSONL file into its own ChromaDB collection for best retrieval performance.",
        ],
    }

    manifest_path = EMBED_DIR / "chromadb_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    print(f"\n  Saved manifest -> {manifest_path}")

    print(f"\n  Total chunks across all collections: {len(all_chunks)}")
    print("\n=== Done ===")


if __name__ == "__main__":
    main()
