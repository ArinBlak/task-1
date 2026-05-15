"""
generate_faqs.py
────────────────
Generates 300 realistic FAQs for a personal care chatbot.

Categories:
  - ingredient_education  (60)
  - product_usage         (50)
  - routines              (40)
  - safety                (30)
  - skin_concerns         (50)
  - hair_concerns         (40)
  - product_recommendations (30)

Outputs (written to RAW_DIR):
  faqs.json
  faqs.csv
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import csv
import json
import random
import uuid
from typing import Any

from config.settings import RAW_DIR, SEED

random.seed(SEED)


# ─────────────────────────────────────────────────────────────────────────────
# FAQ TEMPLATES
# Each entry: (question, answer, tags)
# ─────────────────────────────────────────────────────────────────────────────

INGREDIENT_EDUCATION_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "What is Niacinamide and what does it do for skin?",
        "Niacinamide (Vitamin B3) is a water-soluble vitamin that works to visibly improve enlarged pores, uneven skin tone, fine lines, dullness, and a weakened skin surface. It also helps regulate sebum production, making it excellent for oily and acne-prone skin.",
        ["niacinamide", "vitamin_b3", "pores", "oily_skin"],
    ),
    (
        "Can I use Niacinamide with Vitamin C together?",
        "Yes, you can use Niacinamide and Vitamin C together. The old concern about them forming niacin was based on outdated research. Modern formulations use stable derivatives that work well together. However, if you experience any irritation, apply them at different times of day.",
        ["niacinamide", "vitamin_c", "combination", "layering"],
    ),
    (
        "What percentage of Niacinamide is most effective?",
        "Studies show 2–5% Niacinamide is effective for most skin concerns like brightening and pore minimising. Concentrations above 10% can cause temporary flushing in some individuals. Start with 5% if you're new to it.",
        ["niacinamide", "concentration", "percentage", "dosage"],
    ),
    (
        "What is Hyaluronic Acid and is it good for oily skin?",
        "Hyaluronic Acid (HA) is a humectant that can hold up to 1000x its weight in water. It's lightweight, non-comedogenic, and excellent for all skin types including oily skin. It hydrates without adding oil, actually helping to balance sebum production over time.",
        ["hyaluronic_acid", "humectant", "oily_skin", "hydration"],
    ),
    (
        "What is the difference between Hyaluronic Acid and Sodium Hyaluronate?",
        "Sodium Hyaluronate is the salt form of Hyaluronic Acid. It has a smaller molecular size, allowing it to penetrate deeper into the skin. Most skincare products labelled 'Hyaluronic Acid' actually contain Sodium Hyaluronate as the active ingredient.",
        ["hyaluronic_acid", "sodium_hyaluronate", "penetration", "difference"],
    ),
    (
        "What does Retinol do and why is it considered anti-aging?",
        "Retinol is a Vitamin A derivative that increases cell turnover, stimulates collagen production, and helps fade hyperpigmentation. It reduces fine lines, wrinkles, and acne. It's one of the most clinically proven anti-aging ingredients available without a prescription.",
        ["retinol", "anti_aging", "collagen", "cell_turnover"],
    ),
    (
        "How do I start using Retinol if I'm a beginner?",
        "Start with a low concentration (0.025%–0.1%) and use it just 2–3 nights per week. Apply to dry skin after cleansing, use a moisturiser after, and always wear SPF the next morning. Gradually increase frequency over 4–6 weeks as your skin adjusts.",
        ["retinol", "beginner", "how_to_use", "routine"],
    ),
    (
        "Can I use Retinol if I have sensitive skin?",
        "Yes, but with caution. Start with bakuchiol as a gentler plant-based alternative, or use retinol encapsulated formulas at very low concentrations (0.025%). Always moisturise well and do a patch test first. Avoid using retinol on broken or irritated skin.",
        ["retinol", "sensitive_skin", "alternative", "bakuchiol"],
    ),
    (
        "Is Retinol safe during pregnancy?",
        "No. Retinol and all retinoids are contraindicated during pregnancy due to potential risk of birth defects. Use bakuchiol as a safe plant-based alternative. Always consult your dermatologist if you're pregnant or planning to be.",
        ["retinol", "pregnancy", "safety", "bakuchiol"],
    ),
    (
        "What is Salicylic Acid and how does it fight acne?",
        "Salicylic Acid is a BHA (beta hydroxy acid) that is oil-soluble, allowing it to penetrate deep into pores to dissolve sebum plugs and dead skin cells. It exfoliates inside the pore, unclogs blackheads and whiteheads, and has anti-inflammatory properties.",
        ["salicylic_acid", "BHA", "acne", "pores"],
    ),
    (
        "What concentration of Salicylic Acid is safe to use daily?",
        "0.5%–2% is safe for daily use in cleansers and toners. For spot treatments, up to 2% can be used. Higher concentrations (like peels at 15–30%) should only be done by professionals. Start at 0.5% if you're new to BHAs.",
        ["salicylic_acid", "concentration", "daily_use", "safe"],
    ),
    (
        "What is Vitamin C and which form is most stable?",
        "Vitamin C (Ascorbic Acid) is a powerful antioxidant that brightens skin, fades dark spots, and boosts collagen. Pure L-Ascorbic Acid is most potent but unstable. More stable derivatives include Sodium Ascorbyl Phosphate, Ascorbyl Glucoside, and Ethyl Ascorbic Acid.",
        ["vitamin_c", "ascorbic_acid", "stability", "forms"],
    ),
    (
        "Why does my Vitamin C serum turn orange or brown?",
        "Oxidation. Vitamin C is unstable and degrades when exposed to light, heat, and air. A yellow tint is mild oxidation and still effective; dark orange or brown means it's significantly degraded and less effective. Store in a cool, dark place with the cap tightly closed.",
        ["vitamin_c", "oxidation", "storage", "colour_change"],
    ),
    (
        "What is AHA and how is it different from BHA?",
        "AHAs (Alpha Hydroxy Acids) like Glycolic and Lactic Acid are water-soluble and work on the skin's surface to remove dead cells. BHAs like Salicylic Acid are oil-soluble and penetrate pores. AHAs are best for dry/dull skin; BHAs are best for oily/acne-prone skin.",
        ["AHA", "BHA", "difference", "exfoliation"],
    ),
    (
        "What is Glycolic Acid and is it suitable for all skin types?",
        "Glycolic Acid is the smallest AHA, derived from sugar cane. It penetrates deepest and is highly effective for brightening and anti-aging. It's best for normal, oily, and combination skin. Those with sensitive or dry skin should start with Lactic Acid instead.",
        ["glycolic_acid", "AHA", "skin_type", "exfoliant"],
    ),
    (
        "What is Lactic Acid and how is it gentler than Glycolic Acid?",
        "Lactic Acid is a larger molecule AHA that exfoliates more gently and also has humectant properties, meaning it hydrates while exfoliating. It's ideal for sensitive and dry skin. Derived from milk or fermented sources, it's less irritating than Glycolic Acid.",
        ["lactic_acid", "AHA", "sensitive_skin", "gentle_exfoliant"],
    ),
    (
        "What is Ceramide and why is it important for skin barrier?",
        "Ceramides are lipid molecules naturally found in the skin's outer layer. They hold skin cells together and form a protective barrier that retains moisture and keeps irritants out. Ceramide-containing products repair and strengthen damaged skin barriers, reducing sensitivity and dryness.",
        ["ceramides", "skin_barrier", "lipids", "moisture"],
    ),
    (
        "What is Peptides and how do they work in skincare?",
        "Peptides are short chains of amino acids that are the building blocks of proteins like collagen and elastin. In skincare, peptides signal the skin to produce more collagen, leading to firmer, plumper skin and reduced fine lines. They work well layered with moisturisers.",
        ["peptides", "collagen", "anti_aging", "amino_acids"],
    ),
    (
        "What is Caffeine used for in eye creams?",
        "Caffeine constricts blood vessels and reduces fluid retention, which helps reduce puffiness and dark circles under the eyes. It also has antioxidant properties. Eye creams with caffeine work best when applied cold and with gentle tapping motions.",
        ["caffeine", "eye_cream", "dark_circles", "puffiness"],
    ),
    (
        "What is CICA (Centella Asiatica) good for?",
        "CICA is a medicinal plant extract rich in triterpenoids (asiaticoside, madecassoside). It soothes irritation, speeds wound healing, boosts collagen, and repairs the skin barrier. Ideal for sensitive, acne-prone, and barrier-damaged skin. Great for post-procedure recovery too.",
        ["cica", "centella_asiatica", "soothing", "barrier_repair"],
    ),
    (
        "What is Kojic Acid and how does it help with pigmentation?",
        "Kojic Acid is derived from fungi and inhibits the enzyme tyrosinase, which is responsible for melanin production. It helps fade dark spots, hyperpigmentation, and melasma. It's less potent than Hydroquinone but safer for long-term use.",
        ["kojic_acid", "pigmentation", "brightening", "melanin"],
    ),
    (
        "What is Alpha Arbutin and how does it differ from Kojic Acid?",
        "Alpha Arbutin is a stable, synthetic form of Arbutin that inhibits melanin synthesis. It's generally considered more potent and more stable than Kojic Acid, and gentler than hydroquinone. Both target hyperpigmentation but Alpha Arbutin has a better safety profile.",
        ["alpha_arbutin", "kojic_acid", "pigmentation", "brightening"],
    ),
    (
        "What is Azelaic Acid and is it good for rosacea?",
        "Azelaic Acid is a naturally occurring acid (from grains) that fights acne bacteria, reduces inflammation, inhibits melanin production, and is proven safe for rosacea. It's one of the few actives safe during pregnancy at low concentrations and works on most skin types.",
        ["azelaic_acid", "rosacea", "acne", "pigmentation", "pregnancy_safe"],
    ),
    (
        "What is Bakuchiol and is it a real Retinol alternative?",
        "Bakuchiol is a plant-based compound from the Babchi plant. Studies show it activates similar skin receptors as retinol, improving fine lines, pigmentation, and firmness without the irritation. It's pregnancy-safe, making it the best retinol alternative for sensitive or pregnant skin.",
        ["bakuchiol", "retinol_alternative", "sensitive_skin", "pregnancy_safe"],
    ),
    (
        "What is Squalane and is it different from Squalene?",
        "Squalene is naturally produced by skin but is unstable. Squalane is its hydrogenated, stable form used in skincare. Derived from olives or sugarcane, it's a lightweight, non-comedogenic oil that moisturises, softens, and protects without clogging pores. Suitable for all skin types.",
        ["squalane", "squalene", "moisturising", "non_comedogenic"],
    ),
    (
        "What is Ferulic Acid and why is it always paired with Vitamin C?",
        "Ferulic Acid is a plant-based antioxidant that doubles the photoprotective effects of Vitamins C and E and also stabilises Vitamin C formulas. The classic combination C+E+Ferulic is one of the most studied antioxidant serums for anti-aging and sun damage prevention.",
        ["ferulic_acid", "vitamin_c", "antioxidant", "combination"],
    ),
    (
        "What is Zinc Oxide and why is it used in sunscreens?",
        "Zinc Oxide is a physical (mineral) UV filter that sits on the skin's surface and reflects/scatters both UVA and UVB rays. It's gentle enough for sensitive and baby skin, doesn't degrade in sunlight, and provides broad-spectrum protection. It often leaves a white cast on deeper skin tones.",
        ["zinc_oxide", "sunscreen", "mineral", "SPF"],
    ),
    (
        "What is Titanium Dioxide in sunscreen?",
        "Titanium Dioxide is another physical UV filter that mainly protects against UVB rays. It's often combined with Zinc Oxide for full-spectrum protection. Both are considered safe and gentle mineral filters, preferred for sensitive skin over chemical sunscreens.",
        ["titanium_dioxide", "sunscreen", "physical_filter", "UVB"],
    ),
    (
        "What is Biotin and does it really help hair growth?",
        "Biotin (Vitamin B7) is essential for keratin production. Deficiency can cause hair loss, but supplementation only helps if you have a deficiency. Topically, Biotin-containing shampoos and serums can improve hair texture and strength but the hair growth evidence is stronger with oral supplements.",
        ["biotin", "hair_growth", "vitamin_b7", "keratin"],
    ),
    (
        "What is Keratin in hair care products?",
        "Keratin is the structural protein that makes up 95% of your hair. Keratin treatments coat the hair shaft, fill in gaps in the cuticle, reduce frizz, and improve shine and smoothness. Hydrolysed Keratin (broken into smaller molecules) penetrates the hair shaft better.",
        ["keratin", "hair_care", "frizz", "smoothing"],
    ),
    (
        "What is the difference between Argan Oil and Jojoba Oil for hair?",
        "Argan Oil is rich in oleic acid and Vitamin E — excellent for moisturising dry, frizzy hair and adding shine. Jojoba Oil closely mimics scalp sebum, making it ideal for scalp health and balancing oil. For dry ends, use Argan; for scalp care, Jojoba is better.",
        ["argan_oil", "jojoba_oil", "hair_oil", "difference"],
    ),
    (
        "What is Zinc Pyrithione and how does it fight dandruff?",
        "Zinc Pyrithione is an antifungal and antibacterial agent that targets Malassezia, the yeast responsible for most dandruff cases. It reduces flaking, scalp inflammation, and itching. It's found in most anti-dandruff shampoos and is effective with regular use.",
        ["zinc_pyrithione", "dandruff", "antifungal", "malassezia"],
    ),
    (
        "What is Ketoconazole in anti-dandruff shampoo?",
        "Ketoconazole is a pharmaceutical antifungal agent highly effective against Malassezia fungus. It's stronger than Zinc Pyrithione and used for persistent dandruff and seborrhoeic dermatitis. Use twice weekly until symptoms clear, then once weekly for maintenance.",
        ["ketoconazole", "dandruff", "antifungal", "shampoo"],
    ),
    (
        "What is Onion Seed Oil and does it reduce hair fall?",
        "Onion Seed Oil (from black seed/Nigella sativa) contains thymoquinone and sulphur which may support scalp health and strengthen hair. Some studies show reduced hair fall with regular topical use. It has a strong smell but is effective when left on for 30+ minutes before washing.",
        ["onion_oil", "hair_fall", "nigella_sativa", "scalp_health"],
    ),
    (
        "What is Redensyl and how is it different from Minoxidil?",
        "Redensyl is a patented hair growth molecule that targets hair follicle stem cells and reactivates dormant follicles. Unlike Minoxidil (which is a vasodilator), Redensyl works at the cellular level and doesn't cause rebound hair loss when stopped. It's available OTC in serums.",
        ["redensyl", "minoxidil", "hair_growth", "hair_loss"],
    ),
    (
        "What is PHA and how is it gentler than AHA?",
        "PHAs (Polyhydroxy Acids) like Gluconolactone and Lactobionic Acid are larger molecules that exfoliate only at the skin's surface, causing less irritation than AHAs. They also have humectant properties. Ideal for sensitive, rosacea-prone, or eczema-prone skin that can't tolerate AHAs.",
        ["PHA", "gentle_exfoliant", "sensitive_skin", "comparison"],
    ),
    (
        "What is Panthenol (Vitamin B5) in skincare and haircare?",
        "Panthenol converts to Pantothenic Acid in skin/hair, where it acts as a humectant and film-former. In skincare, it hydrates and soothes. In hair care, it penetrates the cortex, improving elasticity, moisture retention, and reducing breakage. Safe for all skin and hair types.",
        ["panthenol", "vitamin_b5", "hydration", "hair_care"],
    ),
    (
        "What is Aloe Vera used for in skincare?",
        "Aloe Vera gel contains polysaccharides that soothe, hydrate, and cool the skin. It's used for sunburn relief, mild burns, acne-prone skin, and post-shave irritation. Its anti-inflammatory compounds reduce redness and help heal minor skin damage. Suitable for all skin types.",
        ["aloe_vera", "soothing", "sunburn", "acne"],
    ),
    (
        "What is Activated Charcoal used for in face washes?",
        "Activated Charcoal has a porous structure that adsorbs excess oil, impurities, and toxins from pores. It's added to cleansers and masks for deep cleansing, especially for oily and acne-prone skin. It doesn't permanently shrink pores but can make them appear smaller after use.",
        ["charcoal", "deep_cleansing", "oily_skin", "pores"],
    ),
    (
        "What is Shea Butter and is it comedogenic?",
        "Shea Butter is a rich fat extracted from the nuts of the Shea tree. It's deeply moisturising, contains fatty acids and vitamins that support barrier repair, and has mild anti-inflammatory properties. Its comedogenic rating is 0–2 (low), so it's generally fine for most skin types except very acne-prone.",
        ["shea_butter", "moisturising", "comedogenic", "dry_skin"],
    ),
    (
        "What is Rosehip Oil and how does it help with scars?",
        "Rosehip Oil is cold-pressed from rose fruit seeds. Rich in Vitamin A (retinoic acid precursor), Vitamin C, and linoleic acid, it helps fade post-acne scars, hyperpigmentation, and fine lines. It's best used at night as a facial oil or mixed into moisturiser.",
        ["rosehip_oil", "scars", "pigmentation", "anti_aging"],
    ),
    (
        "What is Colloidal Oat Extract good for?",
        "Colloidal Oat (finely milled oats) forms a protective film on skin that soothes itching, reduces inflammation, and restores barrier function. It's widely used in products for eczema, psoriasis, and sensitive skin. The FDA has approved it as a skin protectant.",
        ["oat_extract", "eczema", "sensitive_skin", "soothing"],
    ),
    (
        "What is Witch Hazel and is it safe to use on acne?",
        "Witch Hazel is a natural astringent from the Hamamelis plant. It tightens pores, reduces excess oil, and has mild antibacterial properties. Alcohol-free versions are gentler and safe for oily and acne-prone skin. Avoid alcohol-based versions if you have sensitive or dry skin.",
        ["witch_hazel", "astringent", "acne", "oily_skin"],
    ),
    (
        "What is Tranexamic Acid and how does it treat melasma?",
        "Tranexamic Acid inhibits UV-induced plasmin activity which triggers melanin production. It's particularly effective for melasma and PIH (post-inflammatory hyperpigmentation). Compared to kojic acid, it's more stable and better tolerated. Typically used at 2–3% concentration.",
        ["tranexamic_acid", "melasma", "pigmentation", "brightening"],
    ),
    (
        "What is the comedogenic scale and which oils have a high rating?",
        "The comedogenic scale rates ingredients from 0 (won't clog pores) to 5 (highly comedogenic). Coconut Oil rates 4, Cocoa Butter 4, Wheat Germ Oil 5 — all risky for acne-prone skin. Low ratings: Argan (0), Jojoba (2), Rosehip (1), Squalane (1). Always patch test oils if acne-prone.",
        ["comedogenic", "oils", "acne", "pores"],
    ),
    (
        "What is Green Tea Extract used for in skincare?",
        "Green Tea Extract is rich in EGCG antioxidants that neutralise free radicals, reduce UV damage, and calm inflammation. It helps control sebum production and has mild antibacterial effects on acne-causing bacteria. Works well in toners, serums, and moisturisers for oily/sensitive skin.",
        ["green_tea", "antioxidant", "sebum_control", "anti_inflammatory"],
    ),
    (
        "What is Turmeric used for in skincare?",
        "Turmeric contains Curcumin, a potent anti-inflammatory and antioxidant. It brightens skin, reduces post-acne redness, and helps fade hyperpigmentation. In skincare, it's used in face masks, serums, and creams. Note: high concentrations can temporarily stain skin yellow.",
        ["turmeric", "curcumin", "brightening", "anti_inflammatory"],
    ),
    (
        "What is Castor Oil used for in hair care?",
        "Castor Oil is rich in ricinoleic acid, which has strong moisturising and anti-inflammatory properties. It's used to nourish dry scalp, promote beard growth, and condition hair. It's thick, so dilute with a lighter carrier oil like Jojoba before applying to hair.",
        ["castor_oil", "hair_growth", "beard", "scalp"],
    ),
    (
        "What is Bhringraj extract in hair oils?",
        "Bhringraj (Eclipta Prostrata) is an Ayurvedic herb used for centuries to strengthen hair roots, reduce hair fall, and prevent premature greying. It increases blood circulation to the scalp and has antimicrobial properties that fight dandruff. Often used in hair oils and scalp serums.",
        ["bhringraj", "ayurvedic", "hair_fall", "hair_growth"],
    ),
    (
        "What is Amla (Indian Gooseberry) good for in hair care?",
        "Amla is one of the richest natural sources of Vitamin C. It strengthens hair follicles, reduces breakage, prevents premature greying, and fights dandruff. Used in oils, shampoos, and hair masks. Regular use adds lustre and improves overall hair health.",
        ["amla", "vitamin_c", "hair_strength", "ayurvedic"],
    ),
    (
        "What is Neem Extract used for in hair and skin care?",
        "Neem contains nimbidin and azadirachtin with strong antifungal and antibacterial properties. In hair care, it treats dandruff and scalp infections. In skincare, it fights acne-causing bacteria. It has a strong smell; look for formulations that mask the odour.",
        ["neem", "antifungal", "acne", "dandruff"],
    ),
    (
        "What is Sea Buckthorn Oil and why is it so bright orange?",
        "Sea Buckthorn Oil is loaded with carotenoids (beta-carotene, lycopene) which give it a deep orange colour. It's rich in Vitamins C and E and Omega-7 fatty acids. It heals damaged skin, improves elasticity, and is excellent for mature and dry skin. Use sparingly in blends.",
        ["sea_buckthorn", "antioxidant", "anti_aging", "carotenoids"],
    ),
    (
        "What is Mandelic Acid and why is it recommended for darker skin tones?",
        "Mandelic Acid is a larger-molecule AHA derived from bitter almonds. Its larger size means slower penetration and gentler exfoliation, reducing risk of post-inflammatory hyperpigmentation (PIH). It's ideal for darker skin tones and acne-prone skin where other AHAs might cause PIH.",
        ["mandelic_acid", "AHA", "darker_skin", "acne"],
    ),
    (
        "What is Urea in body lotions and foot creams?",
        "Urea is a naturally occurring compound in skin that draws in moisture and helps break down dead skin. At low concentrations (2–10%), it acts as a humectant. At higher concentrations (20–40%), it exfoliates dry, rough skin — excellent for calluses, dry heels, and eczema.",
        ["urea", "humectant", "dry_skin", "exfoliant"],
    ),
    (
        "What is Probiotics in skincare?",
        "Topical probiotics (like Lactobacillus ferment) support the skin microbiome, strengthen the barrier, and reduce inflammation. They're beneficial for sensitive, acne-prone, and rosacea skin. They work by balancing the skin's ecosystem rather than attacking bacteria directly.",
        ["probiotics", "microbiome", "sensitive_skin", "barrier"],
    ),
    (
        "What is Benzoyl Peroxide and how is it different from Salicylic Acid for acne?",
        "Benzoyl Peroxide kills acne-causing bacteria (C. acnes) directly and is effective for inflammatory acne (red pimples). Salicylic Acid exfoliates pores and is better for blackheads and comedonal acne. They can be used together but apply at different times to avoid irritation.",
        ["benzoyl_peroxide", "salicylic_acid", "acne", "comparison"],
    ),
    (
        "What is Saw Palmetto Extract and how does it help with hair loss?",
        "Saw Palmetto is a plant extract that may inhibit 5-alpha reductase, the enzyme that converts testosterone to DHT (dihydrotestosterone). DHT miniaturises hair follicles and is a major cause of male pattern baldness. Topical Saw Palmetto in serums can complement oral treatments.",
        ["saw_palmetto", "DHT", "hair_loss", "androgenic"],
    ),
    (
        "What is Glycerin in moisturisers?",
        "Glycerin is one of the most effective humectants in skincare. It draws water from the deeper layers of skin and from the environment into the outer skin layer. It's gentle, non-comedogenic, and works well for all skin types. It's a key ingredient in almost every moisturiser.",
        ["glycerin", "humectant", "moisturiser", "hydration"],
    ),
]

PRODUCT_USAGE_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "How many drops of serum should I use per application?",
        "Typically 2–4 drops for the entire face is sufficient for most serums. Using more doesn't increase efficacy — it just wastes product. Warm it between your palms and press gently into skin rather than rubbing.",
        ["serum", "usage", "application", "how_much"],
    ),
    (
        "Should I apply sunscreen after moisturiser or before?",
        "Chemical sunscreens should go on clean skin before moisturiser to allow proper absorption. Mineral (physical) sunscreens can go on top of moisturiser as the last step before makeup. Either way, apply sunscreen as the last skincare step before stepping outside.",
        ["sunscreen", "order", "routine", "moisturiser"],
    ),
    (
        "How long should I leave a face mask on?",
        "Clay and mud masks: 10–15 minutes max (remove before they dry completely to avoid over-drying). Sheet masks: 15–20 minutes. Sleeping masks: overnight. Always follow the product's specific instructions. More time is not always better and can cause irritation.",
        ["face_mask", "duration", "how_to_use", "clay_mask"],
    ),
    (
        "How often should I use a face scrub?",
        "Physical scrubs should be used no more than 2–3 times a week for oily skin and 1–2 times a week for dry/sensitive skin. Over-exfoliating damages the skin barrier. If you're using chemical exfoliants (AHA/BHA), you may not need physical scrubs at all.",
        ["face_scrub", "frequency", "exfoliation", "how_often"],
    ),
    (
        "Should I apply toner before or after serum?",
        "Apply toner after cleansing and before serum. The order is: Cleanser → Toner → Essence/Treatment → Serum → Moisturiser → Sunscreen. Toner preps the skin and can enhance absorption of subsequent products.",
        ["toner", "routine", "order", "serum"],
    ),
    (
        "How do I apply hair oil without making hair greasy?",
        "Apply oil only to lengths and ends, not roots. Use 2–5 drops depending on hair length. Warm the oil in your palms first. For pre-wash treatment, apply 30–60 minutes before shampooing. For post-wash, use 1–2 drops on slightly damp hair, focusing on dry ends.",
        ["hair_oil", "application", "greasy", "how_to_use"],
    ),
    (
        "How many times a week should I use anti-dandruff shampoo?",
        "During active dandruff: use 3 times a week until symptoms clear (2–4 weeks). For maintenance: twice a week. Alternate with a regular shampoo to avoid over-drying the scalp. If dandruff persists after 4–6 weeks, try a different active ingredient.",
        ["anti_dandruff", "shampoo", "frequency", "how_often"],
    ),
    (
        "How do I use a hair mask correctly?",
        "After shampooing, squeeze out excess water. Apply mask from mid-length to ends, avoiding roots unless scalp-targeted. Leave for 5–20 minutes depending on the product. Rinse thoroughly with cool water to seal the cuticle. Use 1–2 times a week for damaged hair.",
        ["hair_mask", "application", "how_to_use", "conditioning"],
    ),
    (
        "How do I layer multiple serums?",
        "Apply serums from thinnest to thickest consistency. Wait 30–60 seconds between layers to allow absorption. Don't mix more than 2–3 actives at a time. Morning: antioxidants (Vitamin C). Night: exfoliants (AHA/BHA) or retinol. Avoid mixing retinol with AHA/BHA.",
        ["serum", "layering", "routine", "multiple"],
    ),
    (
        "How should I apply sunscreen on the face for full protection?",
        "Apply the equivalent of 1/4 teaspoon (about 1.5g or a nickel-sized amount) to the face alone. Apply 15–30 minutes before sun exposure. Reapply every 2 hours when outdoors, or after swimming or sweating. Don't rely on SPF in foundation as coverage is insufficient.",
        ["sunscreen", "application", "SPF", "protection"],
    ),
    (
        "Should I use a separate eye cream or just my regular moisturiser?",
        "The skin around eyes is 5x thinner and more delicate. Eye creams are formulated for this with gentler, targeted ingredients (caffeine for puffiness, peptides for fine lines). If your moisturiser is very gentle with no fragrance or strong actives, it can work in a pinch.",
        ["eye_cream", "moisturiser", "difference", "under_eye"],
    ),
    (
        "How do I use beard oil correctly?",
        "After washing face, pat dry. Put 4–6 drops into palm, rub hands together to warm. Work through beard from roots to tips. Use a beard brush or comb to distribute evenly. Apply daily for best results. Don't apply to completely wet beard — damp is ideal.",
        ["beard_oil", "application", "grooming", "how_to_use"],
    ),
    (
        "What is the correct order of skincare steps for morning routine?",
        "Morning order: 1) Cleanser 2) Toner 3) Vitamin C Serum 4) Eye Cream 5) Moisturiser 6) Sunscreen (SPF30+). Keep mornings simple and protection-focused. Save actives like retinol and AHAs for evenings.",
        ["morning_routine", "order", "steps", "skincare"],
    ),
    (
        "What is the correct order of skincare steps for evening routine?",
        "Evening order: 1) Makeup Remover/Oil Cleanser 2) Cleanser 3) Toner 4) Treatment Serum (retinol or AHA) 5) Eye Cream 6) Moisturiser 7) Facial Oil (optional). Evenings focus on repair and treatment.",
        ["evening_routine", "order", "steps", "skincare"],
    ),
    (
        "How long should I wait between applying skincare products?",
        "Wait 30–60 seconds between thin, fast-absorbing layers (toner → serum). Wait 2–3 minutes before applying retinol over moisturiser to buffer irritation. Wait 5 minutes before applying sunscreen after moisturiser. You don't need to wait long unless using strong actives.",
        ["layering", "wait_time", "routine", "order"],
    ),
    (
        "How do I do a patch test for a new skincare product?",
        "Apply a small amount to the inside of your wrist or behind the ear. Wait 24–48 hours. If no redness, itching, or irritation appears, it's generally safe to use on your face. For strong actives (retinol, AHAs), also do a small face patch test on the jaw for 3–5 days.",
        ["patch_test", "new_product", "safety", "allergy"],
    ),
    (
        "Can I use body lotion on my face?",
        "Generally no. Body lotions are formulated for thicker body skin and often contain heavier oils, fragrances, and emollients that can clog facial pores. If you run out of face moisturiser, use a gentle, fragrance-free body lotion temporarily, but switch back to a face-specific product soon.",
        ["body_lotion", "face", "substitution", "comedogenic"],
    ),
    (
        "Should I apply lip balm before or after lipstick?",
        "Apply lip balm 5–10 minutes before lipstick to let it absorb. Blot any excess before applying lip colour to prevent lipstick from sliding. For overnight lip care, apply a thick layer of balm or lip mask as a last step before sleeping.",
        ["lip_balm", "lipstick", "lip_care", "order"],
    ),
    (
        "How do I correctly use a toner — cotton pad or hands?",
        "Both work. Hands (patting method): warm the product and press into skin for better absorption, less wastage, and gentler on skin. Cotton pad: helpful for exfoliating toners to manually sweep away dead cells. For hydrating toners, use hands. For clarifying toners, use a cotton pad.",
        ["toner", "application_method", "cotton_pad", "hands"],
    ),
    (
        "How do I apply hair serum to prevent frizz?",
        "Apply to damp hair after towel-drying, before using heat tools. Take 2–4 drops (depending on hair length), rub between palms, and smooth from mid-shaft to ends. Don't apply directly to roots — it will make them greasy. For dry hair, use a very small amount on flyaways only.",
        ["hair_serum", "frizz", "application", "how_to_use"],
    ),
    (
        "What is double cleansing and should I do it?",
        "Double cleansing uses an oil-based cleanser first (to remove SPF, makeup, and sebum) followed by a water-based cleanser (to clean skin). It's recommended if you wear SPF or makeup daily. Skip it on days you don't wear SPF/makeup, or if you have dry/sensitive skin.",
        ["double_cleansing", "routine", "oil_cleanser", "makeup"],
    ),
    (
        "How much moisturiser should I use on my face?",
        "A pea-to-nickel sized amount is sufficient for the face. More isn't better — over-application can lead to congestion. Apply to slightly damp skin after toner/serum to lock in moisture. At night, you can use slightly more for extra nourishment.",
        ["moisturiser", "how_much", "application", "amount"],
    ),
    (
        "How should I wash my face — hot or cold water?",
        "Use lukewarm water. Hot water strips the skin of natural oils and can cause redness and broken capillaries. Cold water doesn't open pores (they don't have muscles to open/close). Lukewarm water effectively removes cleanser without irritation.",
        ["face_wash", "water_temperature", "cleansing", "how_to"],
    ),
    (
        "Can I mix a serum with my moisturiser?",
        "Occasionally mixing a drop of serum into moisturiser is fine. However, mixing formulations can affect the pH and efficacy of active ingredients (especially AHAs, BHAs, Vitamin C). It's better to apply them in separate steps. Some products are pre-formulated as serum-moisturiser hybrids.",
        ["serum", "moisturiser", "mixing", "combination"],
    ),
    (
        "How often should I exfoliate my body?",
        "Body skin is tougher than face skin. Body scrubs or AHA body lotions can be used 2–3 times a week. Focus on rough areas like elbows, knees, and heels. Always moisturise after exfoliating. Reduce frequency in winter when skin is naturally drier.",
        ["body_scrub", "exfoliation", "frequency", "body_care"],
    ),
    (
        "How do I apply shampoo correctly?",
        "Focus shampoo on the scalp, not the lengths. The lather runs through the hair during rinsing, which is sufficient for the mid-shaft and ends. Massage scalp gently with fingertips (not nails). Rinse thoroughly — residue causes build-up and dullness.",
        ["shampoo", "application", "scalp", "how_to"],
    ),
    (
        "Should conditioner be applied to scalp or ends?",
        "Apply conditioner from mid-shaft to ends only. Applying to the scalp can make it oily and weigh down fine hair. Leave on for 2–5 minutes, then rinse with cool water to seal the cuticle and boost shine.",
        ["conditioner", "application", "scalp", "ends"],
    ),
    (
        "How do I use a face scrub without damaging my skin?",
        "Use light, circular motions — never scrub aggressively. Avoid if skin has active breakouts, sunburn, or open wounds. Keep scrub away from the delicate eye area. Always follow with a moisturiser. For sensitive skin, use a chemical exfoliant instead of physical scrubs.",
        ["face_scrub", "how_to_use", "gentle", "sensitive_skin"],
    ),
    (
        "How long does it take to see results from a new skincare product?",
        "Hydrating products: visible within days. Brightening/Vitamin C: 4–6 weeks. Retinol/anti-aging: 12 weeks minimum. Acne treatments: 4–8 weeks. Hyperpigmentation treatments: 8–16 weeks. Be consistent — most people quit too early. Always take before/after photos.",
        ["results", "timeline", "expectations", "patience"],
    ),
    (
        "How should I store skincare products to extend their shelf life?",
        "Store in a cool, dry place away from direct sunlight. Vitamin C and retinol products do best in the fridge or dark drawers. Don't store products in the shower where heat and humidity degrade them. Always close lids tightly. Check PAO (Period After Opening) symbols.",
        ["storage", "shelf_life", "expiry", "tips"],
    ),
]

ROUTINES_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "What is the basic skincare routine for beginners?",
        "A simple 3-step routine is all you need to start: 1) Cleanser (morning and night) 2) Moisturiser 3) Sunscreen (morning only). Once consistent for 4–6 weeks, you can add a targeted serum based on your concern.",
        ["beginner", "routine", "basic", "3_steps"],
    ),
    (
        "What is a good skincare routine for oily skin?",
        "Morning: Gel cleanser → Niacinamide serum → Oil-free moisturiser → SPF50. Evening: Foam cleanser → Salicylic Acid toner → Niacinamide serum → Lightweight moisturiser. Weekly: Clay mask twice. Avoid heavy creams and occlusives.",
        ["oily_skin", "routine", "sebum", "niacinamide"],
    ),
    (
        "What is a good skincare routine for dry skin?",
        "Morning: Gentle cream cleanser → Hyaluronic Acid serum → Rich moisturiser (ceramides/shea butter) → Mineral SPF. Evening: Oil cleanser → Cream cleanser → Hyaluronic Acid serum → Night cream → Optional facial oil. Avoid foaming cleansers and alcohol-based toners.",
        ["dry_skin", "routine", "hydration", "ceramides"],
    ),
    (
        "What is the correct hair care routine for damaged hair?",
        "1) Pre-wash oil treatment (Argan/Coconut oil, 30 mins) 2) Gentle sulphate-free shampoo 3) Deep conditioning mask (10 mins) 4) Leave-in conditioner 5) Heat protectant before styling. Limit heat tools. Trim every 6–8 weeks. Use satin pillowcase.",
        ["damaged_hair", "routine", "repair", "hair_care"],
    ),
    (
        "What is a good hair care routine for hair fall?",
        "1) Onion/Bhringraj oil massage (2x/week, 30–60 mins pre-wash) 2) Mild sulphate-free shampoo 3) Lightweight conditioner (ends only) 4) Biotin or Redensyl serum on scalp. Also: improve diet with protein and iron, manage stress, and consult a dermatologist if fall is severe.",
        ["hair_fall", "routine", "biotin", "scalp_serum"],
    ),
    (
        "What is a good routine for anti-aging skincare?",
        "Morning: Gentle cleanser → Vitamin C serum → Eye cream (peptides/caffeine) → SPF50 moisturiser. Evening: Double cleanse → Retinol serum (3x/week) → Eye cream → Rich moisturiser. Weekly: Glycolic Acid mask. Consistency and sun protection are the most important anti-aging steps.",
        ["anti_aging", "routine", "retinol", "vitamin_c"],
    ),
    (
        "What is the skincare routine for hyperpigmentation?",
        "Morning: Vitamin C serum → SPF50 (most important step). Evening: Double cleanse → Tranexamic Acid or Alpha Arbutin serum → Light moisturiser. Weekly: Glycolic Acid toner 2x/week. Key: wear SPF every single day without fail or any brightening product won't work.",
        ["hyperpigmentation", "routine", "brightening", "SPF"],
    ),
    (
        "How do I build a routine for acne-prone skin?",
        "Morning: Salicylic Acid cleanser → Niacinamide serum → Oil-free moisturiser → SPF. Evening: Gentle cleanser → Salicylic Acid toner → Spot treatment (Benzoyl Peroxide) → Light moisturiser. Weekly: Clay mask. Avoid heavy oils, coconut oil, and comedogenic ingredients.",
        ["acne_prone", "routine", "salicylic_acid", "niacinamide"],
    ),
    (
        "What is a good men's grooming routine for daily care?",
        "Face: Morning cleanser → SPF moisturiser. Evening: Cleanser → Moisturiser. Beard: Daily beard wash (3x/week) → Beard oil (daily) → Beard balm to style. Shaving days: Pre-shave oil → Shaving cream → Razor → After-shave balm (no alcohol). Weekly: Face scrub.",
        ["mens_grooming", "routine", "beard", "daily"],
    ),
    (
        "What is a good skincare routine for sensitive skin?",
        "Morning: Gentle fragrance-free cleanser → CICA/Aloe serum → Ceramide moisturiser → Mineral SPF. Evening: Same cleanser → Gentle toner → Panthenol serum → Rich ceramide cream. Avoid: fragrance, alcohol, AHAs (initially), essential oils. Introduce one product at a time.",
        ["sensitive_skin", "routine", "fragrance_free", "cica"],
    ),
    (
        "How should I build a scalp care routine for dandruff?",
        "Wash: Anti-dandruff shampoo 3x/week → Light conditioner on lengths. Pre-wash: Tea Tree oil + Jojoba oil scalp massage (once a week). Avoid scratching scalp. Manage stress. If no improvement in 4 weeks, switch to Ketoconazole shampoo.",
        ["dandruff", "scalp_routine", "anti_dandruff", "tea_tree"],
    ),
    (
        "What is the right routine for combination skin?",
        "Morning: Gentle gel cleanser → Niacinamide serum (balances oily T-zone) → Lightweight gel moisturiser → SPF. Evening: Gentle cleanser → BHA toner on T-zone → Hyaluronic Acid serum → Light moisturiser. Use heavier products only on dry cheek areas.",
        ["combination_skin", "routine", "niacinamide", "BHA"],
    ),
    (
        "How often should I change my skincare routine?",
        "Stick to a routine for at least 8–12 weeks before judging results. Don't change multiple products at once — if a reaction occurs, you won't know the cause. Seasonal adjustments are fine (lighter products in summer, richer in winter). Core steps (cleanse, moisturise, SPF) stay constant.",
        ["routine", "consistency", "changes", "patience"],
    ),
    (
        "What is a good pre-shave routine for men?",
        "1) Wash face with warm water to open pores 2) Apply pre-shave oil to soften beard 3) Apply shaving cream with a brush in circular motions 4) Shave with the grain 5) Rinse with cold water 6) Apply alcohol-free after-shave balm. Exfoliate the night before for less ingrown hairs.",
        ["shaving", "pre_shave", "mens_grooming", "ingrown_hairs"],
    ),
    (
        "What is a good body care routine?",
        "Daily: Body wash in shower → Immediately apply body lotion to damp skin. Weekly: Body scrub 2–3x → Body butter after scrub. Monthly: Self-tanner (optional). SPF on exposed arms/legs when outdoors. Use dedicated hand cream on hands multiple times daily.",
        ["body_care", "routine", "body_lotion", "hydration"],
    ),
    (
        "What is a good routine for bright, glowing skin?",
        "Morning: Vitamin C serum → SPF50. Evening: AHA exfoliant (Glycolic/Lactic 2–3x/week) → Niacinamide serum → Moisturiser. Weekly: Brightening mask. Drink 2–3L water, sleep 7–8 hours, and protect from sun — lifestyle matters as much as products.",
        ["brightening", "glow", "vitamin_c", "routine"],
    ),
    (
        "How do I create a minimal skincare routine with just 3 products?",
        "The three most important products are: 1) A gentle cleanser suited to your skin type 2) A moisturiser that addresses your main concern 3) SPF30 or higher sunscreen. Everything else is optional. Start here, assess your skin for 6–8 weeks, then add one product at a time.",
        ["minimal", "routine", "3_products", "beginner"],
    ),
    (
        "What is a good evening wind-down routine for skin?",
        "1) Remove makeup if any (micellar water or cleansing balm) 2) Double cleanse 3) Apply treatment serum (retinol or AHA) 4) Eye cream 5) Moisturiser or night cream 6) Lip balm. Doing your evening routine consistently is more impactful than using expensive products sporadically.",
        ["evening_routine", "nighttime", "repair", "steps"],
    ),
    (
        "What is a protective hair routine for frizzy hair?",
        "Shampoo: Sulphate-free moisturising shampoo. Condition: Deep conditioning mask weekly. Styling: Leave-in conditioner on damp hair → Anti-frizz serum → Diffuse-dry or air dry. Night: Satin/silk pillowcase or pineapple bun. Avoid: Alcohol-based sprays, harsh towel rubbing, hot water.",
        ["frizzy_hair", "routine", "anti_frizz", "protective"],
    ),
    (
        "What is a good night routine for acne?",
        "1) Double cleanse 2) BHA toner (Salicylic Acid) 3) Niacinamide serum 4) Spot treatment (Benzoyl Peroxide or Tea Tree) 5) Light oil-free moisturiser. 3x/week: Retinol instead of BHA. Change pillowcase weekly. Keep hands off face.",
        ["acne", "night_routine", "salicylic_acid", "spot_treatment"],
    ),
    (
        "How do I take care of my skin in monsoon/humid weather?",
        "Switch to gel or foam cleanser. Use lightweight, water-based moisturiser. Don't skip SPF — UV damage occurs even on cloudy days. Use Niacinamide to control excess sebum. Blotting papers help mid-day without disturbing SPF. Exfoliate 1–2x/week to prevent congestion.",
        ["monsoon", "humid_weather", "seasonal_routine", "oily_skin"],
    ),
    (
        "How do I care for skin in winter?",
        "Switch to cream cleanser. Add a hydrating toner. Double up on ceramide moisturiser. Use a face oil as the last step. Apply hand cream after every wash. Drink plenty of water. Run a humidifier in dry rooms. Reduce AHA/retinol frequency if skin feels sensitised.",
        ["winter", "dry_skin", "seasonal_routine", "ceramides"],
    ),
    (
        "What is the right routine for under-eye dark circles?",
        "Morning: Apply caffeine eye cream with gentle ring-finger tapping. Always use SPF around eyes. Evening: Vitamin K or peptide eye cream. Sleep 7–8 hours. Manage allergies. Keep head slightly elevated. Cold spoons or cucumber slices help reduce morning puffiness.",
        ["dark_circles", "eye_care", "caffeine", "routine"],
    ),
    (
        "How should I care for colour-treated hair?",
        "Use colour-safe, sulphate-free shampoo and conditioner. Wash with cool water to preserve colour. Deep condition weekly. Use UV protection hair serum or leave-in spray when outdoors. Avoid hot tools without heat protectant. Wait 48–72 hours after colouring before washing.",
        ["colour_treated", "hair_care", "routine", "protection"],
    ),
    (
        "What is a good skincare routine for teenage skin?",
        "Keep it simple: 1) Gentle cleanser (twice daily) 2) Lightweight moisturiser 3) SPF. If acne is a concern, add a Salicylic Acid toner or spot treatment. Avoid harsh scrubs. No retinol under 18. Don't pick or pop pimples. Drink water, sleep well, and eat balanced diet.",
        ["teenage_skin", "beginner", "acne", "routine"],
    ),
    (
        "How do I create a skincare routine for mature/ageing skin?",
        "Morning: Gentle cleanser → Hyaluronic Acid → Vitamin C → Peptide moisturiser → SPF50. Evening: Double cleanse → Retinol (start at 0.1%) → Rich ceramide night cream. Weekly: Glycolic Acid mask. Don't neglect neck and chest — they age faster and are often forgotten.",
        ["mature_skin", "anti_aging", "retinol", "routine"],
    ),
    (
        "What is a good hair care routine for men with short hair?",
        "Shampoo 3–4x/week (not daily unless very active). Conditioner on scalp and lengths. Scalp massage 5 minutes while shampooing. Once a week: hair mask or hair oil left for 30 minutes. Use styling products with light hold and no heavy wax — these clog follicles over time.",
        ["mens_hair", "short_hair", "routine", "scalp"],
    ),
    (
        "What is the ideal skincare routine for post-workout skin?",
        "Cleanse immediately after workout to prevent bacteria build-up and clogged pores from sweat. Use a gentle cleanser. Don't re-apply heavy products if you're heading back to work — a light moisturiser with SPF is enough. Blotting sheets help mid-workout to reduce pore congestion.",
        ["post_workout", "gym", "sweat", "routine"],
    ),
    (
        "What is a summer skincare routine?",
        "Lighten up: swap thick creams for gels. Upgrade SPF to 50+ with PA++++. Carry facial mist for refreshing mid-day. Salicylic Acid cleanser or toner helps with summer congestion. Keep serums the same, just lighter moisturiser on top. Reapply SPF every 2 hours outdoors.",
        ["summer", "SPF", "routine", "seasonal"],
    ),
    (
        "How do I build a budget-friendly skincare routine?",
        "Focus on: 1) Gentle drugstore cleanser (Cetaphil, CeraVe, Himalaya Purifying Neem) 2) Affordable Niacinamide serum (Minimalist, The Ordinary) 3) Basic moisturiser with ceramides 4) SPF30 sunscreen. Skip elaborate routines — consistency with basics outperforms expensive products used sporadically.",
        ["budget", "affordable", "routine", "drugstore"],
    ),
    (
        "What is a good skincare routine for someone with both acne and hyperpigmentation?",
        "Morning: Niacinamide serum → SPF50 (non-negotiable). Evening: BHA cleanser → Tranexamic Acid serum → Light moisturiser. 3x/week: Retinol or AHA to address both concerns. The key: don't pick spots (worsens PIH) and always protect with SPF.",
        ["acne", "hyperpigmentation", "routine", "combination_concern"],
    ),
]

SAFETY_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "Can I use AHAs every day?",
        "For most people, using AHAs (at 5–10%) daily long-term increases photosensitivity and can damage the barrier. 2–3 times a week is generally optimal. If your product is low-concentration (2–3%), daily use may be fine. Always use SPF when using AHAs.",
        ["AHA", "daily_use", "safety", "photosensitivity"],
    ),
    (
        "Can I use Retinol and Vitamin C together?",
        "They work best at different pH levels and in different conditions (Vitamin C in morning, retinol at night). Using them together can cause irritation. Apply Vitamin C in the AM and retinol in the PM for best results and to avoid skin sensitivity.",
        ["retinol", "vitamin_c", "combination", "safety"],
    ),
    (
        "Is it safe to use Salicylic Acid and Niacinamide together?",
        "Yes, this is actually a beneficial combination. Niacinamide soothes the mild irritation that Salicylic Acid can cause and reinforces the skin barrier while BHA treats acne. Apply the BHA first, let it absorb, then apply Niacinamide.",
        ["salicylic_acid", "niacinamide", "combination", "safe"],
    ),
    (
        "Can I use Retinol and AHA or BHA at the same time?",
        "It's not recommended to use retinol and AHA/BHA in the same routine — the combination can cause significant irritation. Instead, alternate nights: retinol Monday/Wednesday/Friday, AHA/BHA Tuesday/Thursday. Or use BHA in the morning and retinol in the evening on different nights.",
        ["retinol", "AHA", "BHA", "combination", "safety"],
    ),
    (
        "Is sunscreen really necessary on cloudy days?",
        "Yes. Up to 80% of UV rays penetrate clouds. UVA rays (which cause aging and cancer) pass through clouds and even windows. Apply SPF every morning regardless of weather. This is the single most important step for both skin health and anti-aging.",
        ["sunscreen", "cloudy_day", "SPF", "UV_rays"],
    ),
    (
        "Are chemical sunscreens safe?",
        "Chemical sunscreens (oxybenzone, avobenzone, octinoxate) absorb UV rays. Some older studies raised concerns about systemic absorption, but health authorities (FDA, AAD) consider them safe. If concerned, use mineral (zinc oxide/titanium dioxide) sunscreens which are generally regarded as safe for all.",
        ["chemical_sunscreen", "safety", "oxybenzone", "mineral"],
    ),
    (
        "Is it safe to use Vitamin C serum around the eye area?",
        "Some people tolerate it fine; others find it stings. The eye area skin is more sensitive. If you want to use Vitamin C near eyes, choose a stable, lower-concentration formula (10% or below) and apply carefully, avoiding the direct lid and under-eye crease.",
        ["vitamin_c", "eye_area", "safety", "application"],
    ),
    (
        "Can I use face products on my neck?",
        "Yes — and you should. The neck is often neglected and shows signs of aging faster than the face. Apply your serum, moisturiser, and SPF down the neck in upward strokes. The same actives that work on the face work on the neck.",
        ["neck_care", "face_products", "anti_aging", "extension"],
    ),
    (
        "What is the maximum SPF I need — is SPF 100 worth it?",
        "SPF 30 blocks ~97% of UVB rays. SPF 50 blocks ~98%. SPF 100 blocks ~99%. The difference above SPF 50 is marginal. More important than SPF number is applying enough quantity (1/4 teaspoon for face) and reapplying every 2 hours. No sunscreen blocks 100% of UV.",
        ["SPF", "sunscreen", "SPF100", "comparison"],
    ),
    (
        "Can I use expired skincare products?",
        "It depends on the product and how expired it is. Most products degrade and lose efficacy after expiry. Vitamin C oxidises quickly. Sunscreens are particularly important to not use past expiry — they may no longer provide the labelled SPF. Discard if the texture, smell, or colour has changed.",
        ["expired", "shelf_life", "safety", "efficacy"],
    ),
    (
        "Is it safe to use hair dye every month?",
        "Frequent dyeing (every 4–6 weeks) can cause significant damage to hair structure. Space out full colour treatments to 6–8 weeks. Use sulphate-free, colour-safe shampoos between dyes. Deep condition weekly. Consider semi-permanent or henna for less chemical impact on hair.",
        ["hair_dye", "frequency", "safety", "hair_damage"],
    ),
    (
        "Can I use Benzoyl Peroxide and Retinol together?",
        "No — Benzoyl Peroxide oxidises retinol, making it ineffective. Use Benzoyl Peroxide in the morning and retinol in the evening on alternate or the same days, never mixed or layered in the same routine.",
        ["benzoyl_peroxide", "retinol", "combination", "safety"],
    ),
    (
        "Is it safe to use Niacinamide every day?",
        "Yes. Niacinamide is one of the safest and most versatile actives. 2–10% can be used twice daily. It's well-tolerated even by sensitive skin. The old concern about it causing flushing at high percentages (>10%) is real but rare, and standard formulations stay well within safe range.",
        ["niacinamide", "daily_use", "safety", "sensitive_skin"],
    ),
    (
        "Can children use adult skincare products?",
        "No. Children's skin is thinner and more permeable. Adult actives like retinol, AHAs, BHAs, Vitamin C, and essential oils can irritate or cause adverse reactions in children. Use products specifically formulated for children's skin until teenage years.",
        ["children", "baby_skin", "safety", "actives"],
    ),
    (
        "Is it safe to mix DIY ingredients like lemon juice on skin?",
        "Lemon juice is highly acidic (pH ~2) and phototoxic — it increases sun sensitivity and can cause chemical burns and hyperpigmentation when exposed to sunlight (phytophotodermatitis). Avoid applying raw lemon juice directly to skin. Use formulated products with properly buffered Vitamin C instead.",
        ["lemon_juice", "DIY", "safety", "phototoxic"],
    ),
    (
        "Can I use the same razor multiple times for shaving?",
        "Replace razors after 5–7 shaves to avoid bacteria build-up, tugging, and nicks. A dull blade requires more pressure, increasing the chance of cuts and ingrown hairs. Rinse blade thoroughly after use and store dry — moisture dulls blades faster.",
        ["shaving", "razor", "safety", "ingrown_hairs"],
    ),
    (
        "Is it okay to apply hair oil and leave it overnight?",
        "Yes, for most hair types. Overnight oiling is an effective way to deeply condition hair. Use a shower cap or wrap hair in an old towel to protect your pillowcase. In the morning, shampoo out thoroughly. Avoid heavy oils like Castor overnight if you have a sensitive or acne-prone scalp.",
        ["hair_oil", "overnight", "safety", "deep_conditioning"],
    ),
    (
        "Is it safe to use skincare products with fragrance?",
        "Fragrance is the most common cause of contact dermatitis in skincare. Sensitisation builds over time — you may be fine initially but react later. Synthetic fragrances and some essential oils (citrus, lavender) are common culprits. If you have sensitive skin or rosacea, choose fragrance-free products.",
        ["fragrance", "contact_dermatitis", "safety", "sensitive_skin"],
    ),
    (
        "Can deodorant cause skin darkening in underarms?",
        "Some deodorants with alcohol, fragrance, or baking soda can cause irritation and post-inflammatory hyperpigmentation (PIH) in the underarm area. Switch to fragrance-free, alcohol-free formulations. Gentle exfoliation and niacinamide can help with existing darkening over time.",
        ["deodorant", "underarm", "darkening", "PIH"],
    ),
    (
        "Can I use skin lightening creams long term?",
        "Products with hydroquinone (above 2%) are regulated and not recommended for long-term unsupervised use due to risks like ochronosis (paradoxical darkening) and skin thinning. Safer long-term alternatives include Vitamin C, Alpha Arbutin, Tranexamic Acid, and Niacinamide.",
        ["skin_lightening", "hydroquinone", "safety", "long_term"],
    ),
    (
        "What should I do if a skincare product causes a reaction?",
        "Stop using the product immediately. Rinse face with cool water. Apply a gentle, fragrance-free moisturiser or aloe vera gel to soothe. Don't use any other actives for 3–5 days while skin recovers. If redness, swelling, or hives persist beyond 24–48 hours, see a dermatologist.",
        ["skin_reaction", "allergy", "what_to_do", "safety"],
    ),
    (
        "Is it safe to use Argan Oil on acne-prone skin?",
        "Argan Oil has a comedogenic rating of 0, making it non-pore-clogging and generally safe for acne-prone skin. In fact, it can help balance sebum production. Use a small amount — 2–3 drops — and avoid areas with active breakouts until they clear.",
        ["argan_oil", "acne_prone", "comedogenic", "safety"],
    ),
    (
        "Are sulphates in shampoo harmful?",
        "Sulphates (SLS, SLES) are effective foaming cleansers but can strip natural oils and cause scalp dryness, especially with frequent use. They're not inherently 'harmful' but can be irritating for dry, sensitive scalp or colour-treated hair. Sulphate-free options are gentler but may lather less.",
        ["sulphates", "SLS", "shampoo", "safety"],
    ),
    (
        "Can I use a face mask every day?",
        "Clay masks: no — daily use over-dries skin. Sheet masks: daily is fine with hydrating masks, though expensive and wasteful. Sleeping masks: 2–3x/week is sufficient. Exfoliating masks: 1–2x/week max. More is not better. Over-masking can disrupt skin barrier.",
        ["face_mask", "frequency", "daily_use", "safety"],
    ),
    (
        "Is it safe to use nail hardeners with formaldehyde?",
        "Formaldehyde-containing nail hardeners can cause nail brittleness, separation (onycholysis), and allergic contact dermatitis with prolonged use. Look for formaldehyde-free formulas. If you experience any nail/skin reactions, discontinue immediately.",
        ["nail", "formaldehyde", "safety", "nail_hardener"],
    ),
    (
        "Are parabens in skincare safe?",
        "Parabens (methylparaben, propylparaben) have been used as preservatives for decades and are considered safe at low levels by major regulatory bodies (EU, FDA). The concern arose from studies showing weak oestrogenic activity, but real-world cosmetic levels are many times below any risk threshold.",
        ["parabens", "preservatives", "safety", "ingredients"],
    ),
    (
        "Is it safe to use talc-based baby powder on adults?",
        "Talc can be contaminated with asbestos in some mining processes — the concern primarily relates to its use in the genital area. The FDA has investigated multiple brands. Safer alternatives include cornstarch-based body powders for adults. Avoid using any body powder in intimate areas.",
        ["talc", "body_powder", "safety", "asbestos"],
    ),
    (
        "Can I use the same face wash for both morning and evening?",
        "Yes. A gentle cleanser can be used twice daily. If you wear heavy SPF or makeup, you may want a stronger evening cleanse or double cleanse. Over-cleansing (more than twice daily) strips the natural barrier and worsens oiliness and dryness. Once in AM and once in PM is ideal.",
        ["face_wash", "frequency", "twice_daily", "cleansing"],
    ),
    (
        "What is PAO (Period After Opening) on product labels?",
        "PAO is the open jar symbol (looks like a little pot) with a number like 6M or 12M, indicating how many months after opening a product is safe and effective to use. After this period, efficacy may decrease or contamination may occur. Note the date you open products.",
        ["PAO", "expiry", "packaging", "shelf_life"],
    ),
    (
        "Is it safe to share skincare products with family members?",
        "Sharing pot-type products (creams, balms) with fingers can introduce bacteria and transfer skin conditions like herpes or fungal infections. Use a clean spatula for dipping into jars. Pump-dispensed products are more hygienic for sharing. Personal items like razors and lip balm should never be shared.",
        ["sharing", "hygiene", "safety", "contamination"],
    ),
]

SKIN_CONCERN_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "Why do I still have acne in my 30s?",
        "Adult acne (especially in women) is commonly hormonal — triggered by menstrual cycle, PCOS, stress hormones, or stopping birth control. Environmental factors like pollution, diet, and stress also play roles. A dermatologist can prescribe targeted treatments (spironolactone, topical retinoids) if OTC products aren't working.",
        ["adult_acne", "hormonal_acne", "30s", "dermatologist"],
    ),
    (
        "What is the difference between purging and breaking out from a new product?",
        "Purging is a temporary increase in acne (whiteheads, small pimples) when using cell-turnover actives (retinol, AHAs, BHAs). It occurs in areas you normally break out and clears within 4–6 weeks. Breaking out is new acne in new areas, caused by product irritation or pore-clogging ingredients — stop the product.",
        ["purging", "breakout", "retinol", "actives"],
    ),
    (
        "What causes large pores and can I shrink them permanently?",
        "Pores don't have muscles and can't permanently open or close. Genetics, excess oil, and loss of skin elasticity (aging) make them appear larger. You can minimise their appearance with: Niacinamide (5%), Salicylic Acid (keeps pores clear), and Retinol (boosts elasticity). Consistent care makes a real difference.",
        ["large_pores", "niacinamide", "salicylic_acid", "genetics"],
    ),
    (
        "What causes dark circles and how can I treat them?",
        "Dark circles have multiple causes: vascular (thin skin showing blood vessels), pigmentation (genetics, sun exposure), hollowness (volume loss from aging or genetics), and lifestyle (sleep deprivation, allergies). Treatment depends on cause: caffeine/vitamin K for vascular; Vitamin C/kojic for pigmentation; fillers for hollowness.",
        ["dark_circles", "causes", "treatment", "under_eye"],
    ),
    (
        "What is PIH (Post-Inflammatory Hyperpigmentation) and how do I treat it?",
        "PIH is dark spots that remain after acne, eczema, or any skin inflammation heals. Darker skin tones are more prone to PIH. Treat with: Tranexamic Acid, Niacinamide, Alpha Arbutin, Vitamin C, and AHA exfoliation. Always use SPF — UV exposure makes PIH significantly worse.",
        ["PIH", "post_acne_marks", "hyperpigmentation", "dark_spots"],
    ),
    (
        "What is the difference between melasma and hyperpigmentation?",
        "Hyperpigmentation is a broad term for any skin darkening. Melasma is a specific type — symmetric, hormonally-triggered patches usually on the cheeks, upper lip, and forehead. Melasma is notoriously stubborn and worsens with sun exposure. Treatment requires strict SPF use plus Tranexamic Acid, Azelaic Acid, or medical-grade peels.",
        ["melasma", "hyperpigmentation", "hormonal", "difference"],
    ),
    (
        "What is rosacea and how should I care for it?",
        "Rosacea is a chronic condition causing facial redness, visible vessels, and sometimes pimple-like bumps. Triggers include sun, heat, spicy food, alcohol, and stress. For skincare: avoid fragrance, alcohol, and harsh actives. Use: gentle cleansers, Azelaic Acid, CICA, and mineral SPF. See a derm for prescription options.",
        ["rosacea", "redness", "triggers", "care"],
    ),
    (
        "What causes blackheads and how do I get rid of them?",
        "Blackheads form when pores get clogged with sebum and dead cells; the exposed tip oxidises and darkens. They're common in oily skin and T-zone. Treat with: Salicylic Acid cleanser or toner (daily), Retinol (3x/week), Clay mask (2x/week). Avoid aggressive pore strips which damage skin and aren't long-term solutions.",
        ["blackheads", "causes", "treatment", "pores"],
    ),
    (
        "Why is my skin so dull and how do I make it glow?",
        "Dullness is caused by dead skin cell build-up, dehydration, poor circulation, and oxidative stress. Solutions: exfoliate with AHA 2–3x/week, use Vitamin C serum in AM, stay hydrated, sleep 7–8 hours. Quick glow fix: apply a Vitamin C serum and let it dry, then moisturise — you'll see a difference in 20 minutes.",
        ["dullness", "glow", "vitamin_c", "exfoliation"],
    ),
    (
        "What causes skin dehydration and how is it different from dry skin?",
        "Dry skin is a skin type — lacks oil. Dehydrated skin is a condition (any skin type) — lacks water. Signs: tight feeling, fine lines when you smile, dull appearance despite moisturising. Fix dehydration with: Hyaluronic Acid serum, water-based moisturiser, drink more water, and avoid long hot showers.",
        ["dehydration", "dry_skin", "difference", "hyaluronic_acid"],
    ),
    (
        "What causes redness and how do I calm irritated skin?",
        "Redness can be from rosacea, sensitive skin reactions, over-exfoliation, or barrier damage. To calm: stop all actives immediately, use only a gentle cleanser + plain ceramide moisturiser. CICA (Centella Asiatica), Aloe Vera, and Colloidal Oat are excellent for reducing inflammation. Introduce products back one at a time after 1–2 weeks.",
        ["redness", "irritation", "barrier_damage", "soothing"],
    ),
    (
        "What causes skin to look uneven in texture?",
        "Uneven texture comes from: dead skin cell buildup, dehydration, enlarged pores, acne scars, and loss of collagen. Regular chemical exfoliation (AHA/BHA), Retinol for cell turnover, and Hyaluronic Acid for plumping are the most effective approaches. Results take 8–12 weeks of consistent use.",
        ["uneven_texture", "exfoliation", "AHA", "retinol"],
    ),
    (
        "What causes under-eye puffiness and how do I reduce it?",
        "Puffiness under eyes is from fluid retention (sleeping flat, excess salt intake), allergies, or genetics. Short-term fixes: cold compress, caffeine eye cream, sleep with head slightly elevated, reduce sodium. Long-term: manage allergies, sleep 7–8 hours consistently. Caffeine gel/cream applied cold is most effective.",
        ["puffiness", "under_eye", "caffeine", "fluid_retention"],
    ),
    (
        "What is eczema and what skincare should I use?",
        "Eczema (atopic dermatitis) causes dry, itchy, inflamed skin patches. Triggers vary (soaps, fragrances, heat, stress). Skincare must-haves: gentle fragrance-free cleanser (Cetaphil, Dove unscented), thick ceramide or colloidal oat moisturiser applied immediately after bath, and 1% hydrocortisone for flares (short-term). See a dermatologist for ongoing management.",
        ["eczema", "atopic_dermatitis", "ceramides", "fragrance_free"],
    ),
    (
        "What is the best way to treat post-acne scars?",
        "Post-acne scars fall into types: PIH (dark marks) — treated with brightening actives + SPF; ice pick/boxcar/rolling scars (textural) — best treated with professional procedures (chemical peels, micro-needling, fractional laser). Topical treatments: Retinol + AHA can improve mild textural scarring over 6–12 months.",
        ["acne_scars", "PIH", "textural_scars", "treatment"],
    ),
    (
        "What causes stretch marks and can they be removed?",
        "Stretch marks occur when skin stretches faster than the collagen/elastin can accommodate (during growth spurts, pregnancy, weight changes). Fresh (red/purple) marks respond better to treatment. Retinol, Glycolic Acid, and bio-oil can improve appearance but won't eliminate completely. Laser treatment gives best results.",
        ["stretch_marks", "causes", "treatment", "retinol"],
    ),
    (
        "What is the best skincare for mature/ageing skin?",
        "Focus on: SPF (most important anti-aging step), Retinol (stimulates collagen), Vitamin C (antioxidant + brightening), Peptides (firmness), and Hyaluronic Acid (hydration). A rich ceramide moisturiser helps with the dry, thin skin of mature skin. Don't neglect neck, chest, and hands.",
        ["mature_skin", "anti_aging", "retinol", "collagen"],
    ),
    (
        "Why does my skin look worse after starting retinol?",
        "This is the 'retinol uglies' — a normal adjustment period of 2–6 weeks where skin purges, peels, and looks worse before improving. Reduce frequency, use a sandwich method (moisturise before and after retinol), avoid exfoliants during adjustment. Push through and the results are worth it.",
        ["retinol", "purging", "adjustment", "side_effects"],
    ),
    (
        "What is maskne and how do I treat it?",
        "Maskne is acne caused by wearing face masks — friction, heat, and trapped moisture create conditions for breakout. Treat with: gentle cleansing after mask use, Niacinamide serum to control sebum, Salicylic Acid for congestion, and a light non-comedogenic moisturiser. Skip makeup under the mask area.",
        ["maskne", "mask_acne", "niacinamide", "friction_acne"],
    ),
    (
        "What is the best skincare for men who don't have a routine?",
        "Start simple: 1) Face wash twice daily 2) SPF moisturiser every morning. That's it to start. Once consistent, add a Vitamin C serum in the morning or a Niacinamide serum at night. Most men's skin issues (acne, oiliness, dullness) improve dramatically with just these basics done consistently.",
        ["mens_skincare", "beginner", "routine", "simple"],
    ),
    (
        "What causes skin to be shiny and greasy mid-day?",
        "Excess sebum production (genetic, diet, or hormonal), hot/humid climate, using heavy moisturisers that don't suit your skin, or insufficient cleansing. Solutions: Niacinamide serum, oil-free/mattifying moisturiser, clay-containing SPF, and blotting sheets for mid-day touch-up without removing SPF.",
        ["oily_skin", "midday_shine", "mattifying", "niacinamide"],
    ),
    (
        "What causes skin to feel tight after washing?",
        "Tight skin after washing is a sign your cleanser is too harsh or too alkaline for your skin. It strips the natural acid mantle. Switch to a gentle, pH-balanced cleanser (Cetaphil, La Roche-Posay Toleriane). Foaming cleansers tend to be more stripping — try a cream or gel cleanser.",
        ["tight_skin", "cleansing", "pH_balanced", "barrier"],
    ),
    (
        "What is fungal acne and how is it different from regular acne?",
        "Fungal acne (malassezia folliculitis) is not true acne — it's a yeast overgrowth in hair follicles causing itchy, uniform small bumps usually on forehead, chest, and back. It doesn't respond to regular acne treatments. Treat with: antifungal washes (Ketoconazole), avoid heavy occlusive oils, wear breathable fabrics.",
        ["fungal_acne", "malassezia", "difference", "treatment"],
    ),
    (
        "How do I know if I have oily or combination skin?",
        "Wash your face, don't apply anything, and wait 1 hour. Oily skin: entire face (including cheeks) appears shiny. Combination: T-zone (forehead, nose, chin) is shiny but cheeks are normal or dry. Use blotting paper to check — shiny paper across the whole face = oily; only in T-zone = combination.",
        ["skin_type", "oily", "combination", "test"],
    ),
    (
        "What are keratosis pilaris (KP) bumps on arms?",
        "KP is a harmless condition where excess keratin blocks hair follicles, causing small rough bumps (usually on upper arms, thighs, cheeks). There's no cure, but it can be managed with: AHA body lotion (Lactic Acid or Glycolic Acid), gentle exfoliation, and consistent moisturising. It often improves with age.",
        ["keratosis_pilaris", "KP", "arm_bumps", "AHA"],
    ),
    (
        "What causes hyperpigmentation after acne heals?",
        "Post-acne hyperpigmentation (PIH) is caused by excess melanin produced during the inflammatory healing process. Darker skin tones produce more melanin and are more prone to PIH. Don't pick or squeeze pimples — this worsens PIH. Treat existing PIH with Vitamin C, Alpha Arbutin, and strict daily SPF.",
        ["PIH", "post_acne", "melanin", "dark_spots"],
    ),
    (
        "What is the best ingredient for removing tan?",
        "For sun tan: AHA exfoliation (Glycolic/Lactic Acid) 2–3x/week removes the pigmented dead cells. Vitamin C serum brightens skin tone. Niacinamide helps even skin tone. Key insight: tan removal takes 4–8 weeks with daily SPF — without sunscreen, any de-tanning product is futile as the tan keeps refreshing.",
        ["tan_removal", "AHA", "vitamin_c", "sunscreen"],
    ),
    (
        "What causes dry patches in an otherwise normal/oily skin routine?",
        "Dry patches despite oily skin usually indicate over-exfoliation (damaged barrier), sensitisation from an active ingredient, or dehydration. Cut back all actives for 1–2 weeks. Use only a gentle cleanser and rich ceramide moisturiser to restore barrier. Reintroduce actives one at a time.",
        ["dry_patches", "barrier_damage", "ceramides", "over_exfoliation"],
    ),
    (
        "What is the best treatment for very dark underarms?",
        "Underarm darkening is caused by friction, shaving irritation, deodorant reactions, and PIH. Treatment: switch to a gentle razor or wax (instead of shaving), use alcohol/fragrance-free deodorant, apply Niacinamide or Kojic Acid product to the area, and gently exfoliate 1–2x/week. Results in 8–12 weeks.",
        ["underarm_darkening", "niacinamide", "kojic_acid", "PIH"],
    ),
    (
        "What causes open pores to look worse in summer?",
        "In heat and humidity, sebum production increases, making pores appear larger. Sweat and oil mix can also clog pores. In summer, switch to a lightweight, oil-free moisturiser, use Salicylic Acid 2–3x/week, and a clay mask once weekly. Salicylic Acid cleanser daily can significantly manage this.",
        ["large_pores", "summer", "sebum", "oily_skin"],
    ),
]

HAIR_CONCERN_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "What are the most common causes of hair fall?",
        "Common causes: nutritional deficiencies (iron, Vitamin D, Biotin), hormonal changes (thyroid, PCOS, post-pregnancy), stress (telogen effluvium — hair falls 3 months after a stressful event), genetic pattern hair loss, scalp issues (dandruff), and harsh styling practices. Get blood tests to rule out deficiencies.",
        ["hair_fall", "causes", "nutritional", "hormonal"],
    ),
    (
        "What is the difference between hair fall and hair loss?",
        "Hair fall (shedding) is normal — we lose 50–100 hairs daily. When shedding exceeds this consistently, it becomes a concern. Hair loss (alopecia) refers to permanent loss from follicle damage or genetic factors (androgenic alopecia). Hair fall is usually reversible; hair loss may require medical intervention.",
        ["hair_fall", "hair_loss", "difference", "alopecia"],
    ),
    (
        "What causes dandruff and how do I get rid of it permanently?",
        "Dandruff is primarily caused by Malassezia yeast overgrowth on the scalp, aggravated by excess sebum, stress, and diet. There is no permanent 'cure,' but it can be well-controlled. Rotate between Zinc Pyrithione and Ketoconazole shampoos. Manage stress. Reduce sugary, oily foods.",
        ["dandruff", "malassezia", "zinc_pyrithione", "ketoconazole"],
    ),
    (
        "Why is my hair so frizzy and how can I control it?",
        "Frizz is caused by: dry/porous hair absorbing humidity, damaged cuticles, and rough handling. Control with: sulphate-free shampoo, deep conditioning weekly, anti-frizz serum on damp hair, diffuse-drying instead of rubbing with towel, satin pillowcase at night. Argan Oil and Keratin treatments give best results.",
        ["frizz", "causes", "anti_frizz", "argan_oil"],
    ),
    (
        "Why is my hair breaking even though it's not falling from the root?",
        "Hair breakage (mid-shaft snapping) is different from root shedding. Causes: protein deficiency in hair (over-moisturised), heat damage, over-bleaching, tight hairstyles, and mechanical friction (rubbing with towel, tight elastics). Fix: protein treatment (Keratin/Hydrolysed Wheat Protein), reduce heat, use a microfibre towel.",
        ["hair_breakage", "protein", "heat_damage", "causes"],
    ),
    (
        "What is the best oil for hair growth?",
        "No single oil directly grows hair from a follicle, but oils support scalp health and reduce breakage. Most effective for hair fall and growth: Castor Oil (ricinoleic acid), Onion Oil, Bhringraj Oil, Rosemary Oil (comparable to 2% Minoxidil in one study). Apply to scalp with massage for best results.",
        ["hair_oil", "hair_growth", "castor_oil", "rosemary"],
    ),
    (
        "Does oiling hair daily cause scalp build-up?",
        "Yes, if not properly washed out. Daily oiling without adequate shampooing can lead to sebum + oil build-up, clogged follicles, and even fungal overgrowth (leading to dandruff). Apply 2–3x/week, leave for 30–60 minutes, and wash out thoroughly with a gentle shampoo.",
        ["hair_oil", "build_up", "scalp", "daily_oiling"],
    ),
    (
        "What should I do about an extremely dry and itchy scalp?",
        "Dry itchy scalp can be seborrhoeic dermatitis, psoriasis, dry scalp, or contact dermatitis from a product. First: eliminate all product changes. Use a gentle, fragrance-free shampoo. Apply a few drops of Tea Tree Oil mixed with Jojoba Oil to scalp before washing. If itching persists, see a dermatologist.",
        ["dry_scalp", "itchy", "seborrhoeic_dermatitis", "tea_tree"],
    ),
    (
        "How do I reduce split ends?",
        "Split ends can't be repaired — they must be trimmed. Preventive measures: avoid excessive heat styling, use a heat protectant, deep condition weekly, use a wide-tooth comb on wet hair (not brush), sleep on a satin pillowcase, and trim every 8–10 weeks. Keratin or protein treatments prevent further splitting.",
        ["split_ends", "trimming", "prevention", "keratin"],
    ),
    (
        "What causes premature greying?",
        "Premature greying (before 25 in Asians) is mainly genetic. Contributing factors: oxidative stress, nutritional deficiencies (Vitamin B12, Copper, Vitamin D), thyroid disorders, and smoking. While products can't reverse greying, addressing deficiencies may slow it. Amla, Bhringraj, and antioxidant-rich oils may help marginally.",
        ["premature_greying", "causes", "genetics", "deficiencies"],
    ),
    (
        "How do I transition to going sulphate-free shampoo?",
        "The first 2–4 weeks may involve an adjustment period where hair feels heavier or greasier as the scalp recalibrates sebum production. Stick with it. Ensure you're rinsing thoroughly (sulphate-free shampoos need more rinsing). Clarifying with a sulphate shampoo once a month helps remove build-up.",
        ["sulphate_free", "transition", "adjustment", "shampoo"],
    ),
    (
        "What is a protein treatment for hair and when do I need it?",
        "Protein treatments (Keratin, hydrolysed proteins) fill gaps in damaged hair cuticles, strengthen the shaft, and reduce breakage. Signs you need one: hair is stretchy and mushy when wet (over-moisturised), elastic, or limp. Do a protein treatment every 4–6 weeks for damaged hair, alternating with deep conditioning.",
        ["protein_treatment", "keratin", "damaged_hair", "elasticity"],
    ),
    (
        "Why does my hair get greasy so quickly after washing?",
        "Over-washing strips natural oils, signalling the scalp to produce more. Avoid washing more than once daily. Gradually space out washes. Dry shampoo between washes absorbs excess oil. Hot water stimulates sebum — use cool/lukewarm water. Check if your conditioner is too heavy and avoid applying it to roots.",
        ["oily_hair", "greasy", "over_washing", "scalp_sebum"],
    ),
    (
        "What is the best way to grow beard hair faster?",
        "Beard growth is 90% genetic, but you can optimise it. Maintain good health (testosterone, sleep, exercise). Use Redensyl, Castor Oil, or Minoxidil-containing beard serums. Biotin supplementation helps some people. Keep beard clean and moisturised — dry, unhealthy skin inhibits growth. Be patient: significant results take 3–6 months.",
        ["beard_growth", "redensyl", "castor_oil", "genetics"],
    ),
    (
        "What is the best treatment for a dry, flaky beard?",
        "Beard dandruff (beardruff) is similar to scalp dandruff — caused by Malassezia or dry skin under the beard. Use a gentle beard wash (not regular shampoo). After washing, apply beard oil (Argan + Jojoba) to the skin underneath the beard. Beard balm helps with dry hair strands.",
        ["beard_dandruff", "beardruff", "beard_oil", "dry_beard"],
    ),
    (
        "Does wearing a tight hairstyle cause permanent hair loss?",
        "Traction alopecia — hair loss from constant tension on follicles (tight ponytails, braids, buns) — can become permanent if sustained for years. Initially it causes receding hairline at tension points. Solution: wear looser styles, alternate parting, use silk-covered hair ties, and let hair down when at home.",
        ["traction_alopecia", "tight_hairstyle", "hair_loss", "ponytail"],
    ),
    (
        "What is co-washing and is it suitable for everyone?",
        "Co-washing (conditioner-only washing) skips shampoo and cleanses hair with conditioner. Best for: very dry, curly, or coily hair that gets too stripped by shampoo. Not suitable for: oily scalp, straight fine hair (will flatten), or those who use heavy styling products (needs proper shampoo to clear). Clarify monthly if co-washing.",
        ["co_washing", "curly_hair", "conditioner", "technique"],
    ),
    (
        "How do I know if I have low porosity or high porosity hair?",
        "Float test: place a clean strand in water. Low porosity (floats for minutes): cuticles are tight, products sit on top, needs heat for deep conditioning. High porosity (sinks fast): cuticles are open/damaged, absorbs and loses moisture quickly, needs protein treatments and occlusives to seal moisture.",
        ["hair_porosity", "low_porosity", "high_porosity", "hair_type"],
    ),
    (
        "What causes hair thinning in women?",
        "Female hair thinning is most often: androgenic alopecia (genetic), hormonal (PCOS, thyroid, post-menopausal), iron deficiency anaemia, telogen effluvium (stress/illness/post-partum), or nutritional. Blood tests (ferritin, thyroid, Vitamin D, DHT) are essential before starting treatment. See a dermatologist or trichologist.",
        ["female_hair_thinning", "PCOS", "hormonal", "alopecia"],
    ),
    (
        "Does shampooing every day cause hair loss?",
        "Daily shampooing does not cause hair loss from follicles. You see more hairs in the drain when shampooing because daily normal shedding is collected at once. However, very harsh sulphate shampoos used daily can over-dry hair causing more breakage — switch to a gentle formula if washing daily.",
        ["daily_shampooing", "hair_loss", "myths", "shampoo"],
    ),
    (
        "What is thermal protection and when do I need it?",
        "Heat styling above 150°C damages the hair cuticle and cortex. Heat protectant sprays/serums coat hair with polymers and silicones that transfer heat away from the shaft, reducing damage. Apply before using any tool: blow dryer, flat iron, curler. It's not optional if you heat style regularly.",
        ["heat_protectant", "heat_styling", "thermal", "damage_prevention"],
    ),
    (
        "What ingredients should I avoid in shampoo for hair fall?",
        "Avoid: SLS/SLES (stripping), alcohol-based formulas (drying), synthetic fragrances (scalp irritation), silicones without regular clarifying (build-up). Look for: gentle surfactants (Cocamidopropyl Betaine), Biotin, Caffeine, Keratin, Niacinamide, Bhringraj, or Onion Extract for hair fall-prone scalp.",
        ["hair_fall_shampoo", "avoid", "ingredients", "sulphates"],
    ),
    (
        "How do I care for curly hair to maintain defined curls?",
        "Use: sulphate-free shampoo (2x/week), rich conditioner (every wash), deep mask weekly. Style: apply leave-in conditioner, curl cream, and gel on soaking wet hair. Scrunch out excess water with a microfibre cloth. Diffuse-dry or air-dry. Sleep on satin pillowcase. Refresh curls with a water spray in the morning.",
        ["curly_hair", "curl_definition", "routine", "styling"],
    ),
    (
        "What causes dandruff to come back even after treatment?",
        "Dandruff (Malassezia) is a chronic condition. Products treat symptoms, not the cause permanently. Switching away from treatment too quickly, stress, hormonal changes, humidity, and diet can trigger recurrence. Maintain with a once-weekly anti-dandruff shampoo after symptoms clear. Long-term management is key.",
        ["dandruff", "recurrence", "chronic", "maintenance"],
    ),
    (
        "Is rice water good for hair?",
        "Rice water is rich in inositol and amino acids that can temporarily strengthen and shine hair. Fermented rice water has more inositol. However, it's very high in protein — overuse can cause protein overload (stiff, brittle hair) in those who don't need it. Use once a week max, as a rinse.",
        ["rice_water", "protein", "hair_strength", "DIY"],
    ),
    (
        "Why does my hair smell even after washing?",
        "Post-wash hair smell is usually from: scalp sebum build-up not fully removed (need to wash scalp more thoroughly), leaving hair damp too long (promotes mildew smell), using too much conditioner on scalp, or water quality (mineral-heavy water reacting with hair). Check your shampoo is actually reaching and cleansing the scalp.",
        ["hair_smell", "scalp", "hygiene", "washing"],
    ),
    (
        "Can stress cause hair loss and is it reversible?",
        "Yes — telogen effluvium is stress-induced hair shedding that typically peaks 3 months after the stressful event (illness, surgery, emotional trauma, major weight loss). The good news: it's largely reversible. Hair usually regrows within 6–9 months after the stress is resolved. Nutritional support and scalp massage help.",
        ["telogen_effluvium", "stress", "hair_loss", "reversible"],
    ),
    (
        "What is the best deep conditioning treatment for very dry hair?",
        "For very dry hair: look for masks with Shea Butter, Argan Oil, Keratin, and Panthenol. Apply generously from roots to tips, cover with a shower cap, and use low heat (hair dryer over the cap for 5 minutes) to enhance penetration. Leave for 20–30 minutes, then rinse with cool water.",
        ["deep_conditioning", "dry_hair", "shea_butter", "hair_mask"],
    ),
    (
        "Does trimming hair make it grow faster?",
        "No — trimming doesn't affect the rate at which hair grows from the follicle (about 1.25 cm/month). However, trimming removes split ends that would otherwise travel up the shaft, causing more breakage and keeping your hair length at a standstill. Regular trims preserve length by preventing breakage.",
        ["hair_trimming", "growth", "myths", "split_ends"],
    ),
    (
        "What causes scalp acne and how do I treat it?",
        "Scalp pimples are caused by clogged follicles from excess sebum, product build-up, sweat, and sometimes fungal overgrowth. Treatment: clarifying or Salicylic Acid shampoo, Tea Tree Oil scalp serum, avoid heavy styling products directly on scalp. If they're painful or cystic, see a dermatologist.",
        ["scalp_acne", "folliculitis", "salicylic_acid", "tea_tree"],
    ),
    (
        "What is the best way to prevent hair breakage?",
        "Prevention strategies: deep condition weekly, use a heat protectant, detangle gently from ends upward with a wide-tooth comb, sleep on satin, eat a protein-rich diet, avoid over-processing (bleaching, perming), and use microfibre towel instead of rough terry cloth. Protective styles (braids, buns) also reduce daily manipulation damage.",
        ["hair_breakage", "prevention", "deep_conditioning", "protective_styles"],
    ),
]

PRODUCT_RECOMMENDATION_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "What is the best moisturiser for oily skin in India?",
        "For oily skin in India's climate, look for water-based, oil-free, non-comedogenic gel moisturisers. Top picks: Minimalist 2% Hyaluronic Acid, Dot & Key Water Drench Hyaluronic Gel, Plum Green Tea Renewed Clarity Night Gel. All are lightweight, affordable, and excellent for Indian weather.",
        ["moisturiser", "oily_skin", "recommendation", "india"],
    ),
    (
        "What is the best sunscreen for Indian skin tones that doesn't leave a white cast?",
        "Chemical/hybrid sunscreens work better on darker tones without white cast. Recommendations: Minimalist Sunscreen SPF 50 PA++++, Dot & Key Glow Sunscreen, Plum Suplight Sunscreen, Re'equil Hybrid Sunscreen. All are lightweight with no visible cast and high PA ratings suited for Indian sun.",
        ["sunscreen", "white_cast", "indian_skin", "recommendation"],
    ),
    (
        "Which brand is best for sensitive skin care in India?",
        "For sensitive skin: Cetaphil (gentle cleansers and moisturisers), Himalaya Herbals (gentle herbal formulas), Minimalist (fragrance-free actives), and Dot & Key (barrier-focused with CICA and ceramides). Avoid heavily fragranced products from most Indian mass-market brands.",
        ["sensitive_skin", "brand", "recommendation", "india"],
    ),
    (
        "What is a good affordable Vitamin C serum in India?",
        "Best budget options: Minimalist Vitamin C 10% + Alpha Arbutin 0.3% (₹649), Mamaearth Skin Illuminate Vitamin C Serum (₹449), Dot & Key Vitamin C Face Serum (₹595). The Minimalist version offers the most stable formulation for the price.",
        ["vitamin_c", "serum", "affordable", "india"],
    ),
    (
        "What is the best shampoo for hair fall in India?",
        "Top options: WOW Onion Black Seed Oil Shampoo, Mamaearth Onion Hairfall Control Shampoo, Biotique Bio Kelp Protein Shampoo, Indulekha Bringha Shampoo. For clinical strength: Dove Hair Fall Rescue or Neutrogena Triple Moisture. Always pair with a scalp massage and Biotin serum for best results.",
        ["hair_fall", "shampoo", "recommendation", "india"],
    ),
    (
        "What is the best anti-dandruff shampoo available in India?",
        "For mild dandruff: Head & Shoulders, Himalaya Anti-Dandruff Shampoo. For moderate: Neutrogena T/Gel (Coal Tar). For stubborn dandruff: Nizoral (Ketoconazole 2%) or Selsun (Selenium Sulphide). Always rotate between two different actives to prevent resistance.",
        ["dandruff", "shampoo", "recommendation", "ketoconazole"],
    ),
    (
        "What is the best budget skincare routine under ₹1000?",
        "Complete budget routine: Himalaya Purifying Neem Face Wash (₹100) + Minimalist 5% Niacinamide Serum (₹449) + Cetaphil Moisturising Lotion (₹300) + Lakme Sun Expert SPF50 (₹200). Total: ~₹1049. This covers all basics — cleanse, treat, moisturise, protect.",
        ["budget", "routine", "affordable", "under_1000"],
    ),
    (
        "What is the best beard oil for beginners?",
        "For beginners: Beardo Godfather Beard Oil (Argan + Jojoba, ₹399), Bombay Shaving Company Beard Oil (₹449), Man Matters Beard Growth Oil (₹599). Start with an unscented or lightly scented option. Apply 4–6 drops to clean, damp beard daily.",
        ["beard_oil", "beginner", "recommendation", "grooming"],
    ),
    (
        "Which Minimalist product should I buy first?",
        "For most people: start with the Minimalist 5% Niacinamide Serum (₹449). It works for virtually every skin type and concern — oily skin, pores, acne, and pigmentation. Second pick depends on concern: Hyaluronic Acid for dry skin, Vitamin C for brightening, or Retinol 0.3% for anti-aging.",
        ["minimalist", "first_product", "niacinamide", "recommendation"],
    ),
    (
        "What is the best hair oil for dry and damaged hair?",
        "Top picks: WOW Coconut & Avocado Hair Oil, Mamaearth Argan Oil for Hair, Forest Essentials Japakusum Hair Oil (premium), Biotique Bio Coconut Whitening and Nourishing Cream (multitasker). Apply as pre-wash treatment for 30 minutes for maximum benefit.",
        ["hair_oil", "dry_hair", "damaged_hair", "recommendation"],
    ),
    (
        "What products does a beginner need for a basic men's skincare routine?",
        "Minimum 2-product start: 1) A gentle face wash suited to your skin type (Cetaphil Gentle Cleanser or Himalaya Purifying Neem for oily skin) + 2) A moisturising SPF (Minimalist Sunscreen SPF 50 or Plum Green Tea Renewed Clarity). Once comfortable, add a Niacinamide serum for most concerns.",
        ["mens_skincare", "beginner", "routine", "recommendation"],
    ),
    (
        "What is the best product for reducing dark spots quickly?",
        "No instant solution exists. Most effective combination: 1) Vitamin C serum (Minimalist 10% Vitamin C) in AM + 2) Tranexamic Acid or Alpha Arbutin serum in PM + 3) SPF50 daily (most important). Glycolic Acid 2–3x/week accelerates results. Expect visible improvement in 8–12 weeks.",
        ["dark_spots", "brightening", "vitamin_c", "tranexamic_acid"],
    ),
    (
        "What is a good eye cream for dark circles available in India?",
        "Budget: Mamaearth Bye Bye Dark Circles Eye Cream, The Ordinary Caffeine Solution 5% (can be used near eyes). Mid-range: Dot & Key Brighten Up Under Eye Cream, Plum Bright Years Cell Renewal Eye Cream. For maximum effect, apply cold and use finger-tapping (not rubbing).",
        ["eye_cream", "dark_circles", "recommendation", "india"],
    ),
    (
        "What is the best face wash for acne-prone skin?",
        "Top recommendations: Minimalist 0.5% Salicylic Acid Cleanser, Plum Green Tea Pore Cleansing Face Wash, Neutrogena Oil-Free Acne Wash, Himalaya Purifying Neem Face Wash. All are gentle enough for daily use while targeting acne and excess sebum. Avoid harsh physical exfoliant cleansers.",
        ["face_wash", "acne_prone", "salicylic_acid", "recommendation"],
    ),
    (
        "Which body lotion is best for very dry skin in winter?",
        "Top picks for very dry skin: Vaseline Intensive Care (budget), Neutrogena Body Emulsion, Himalaya Extra Moisturising Body Lotion, Forest Essentials Silkening Cold Cream (premium). Apply immediately after bathing, before skin fully dries, to lock in moisture most effectively.",
        ["body_lotion", "dry_skin", "winter", "recommendation"],
    ),
    (
        "What is a good product to use for beard growth?",
        "Most promising topical options: Man Matters Beard Growth Serum (Redensyl + Biotin), Beardo Beard Growth Oil (Castor + Argan), Bombay Shaving Company Beard Growth Oil. Be patient: any topical treatment takes 3–6 months of consistent use. Lifestyle factors (sleep, diet, stress) matter too.",
        ["beard_growth", "redensyl", "castor_oil", "recommendation"],
    ),
    (
        "What is the best toner for large pores?",
        "Top picks: Minimalist AHA 25% + BHA 2% (weekly), Minimalist 10% Niacinamide Toner, Plum E-Luminence Toner (Vitamin C), The Ordinary Glycolic Acid 7% Toning Solution. For daily use, Niacinamide toner is gentlest. For weekly treatment, Glycolic or AHA/BHA toner gives the most visible pore-minimising effect.",
        ["toner", "large_pores", "niacinamide", "recommendation"],
    ),
    (
        "What is the best product for stretch marks?",
        "Treatments: Vitamin E oil, Bio-Oil (Rosehip + Vitamin E), Mamaearth Body Lotion with Stretch Mark Control. For new (red/purple) marks: Retinol-based body cream. For old marks: professional treatments (fractional laser, micro-needling) give best results. Topicals improve but rarely eliminate completely.",
        ["stretch_marks", "bio_oil", "vitamin_e", "recommendation"],
    ),
    (
        "Is The Ordinary or Minimalist better for Indian skin?",
        "Both offer excellent, affordable actives. Minimalist is formulated for Indian climate and skin tones, has local customer service, and their SPF is specifically good for Indian conditions. The Ordinary is imported and slightly more expensive but has a wider product range. For beginners, Minimalist is more accessible and equally effective.",
        ["minimalist", "the_ordinary", "comparison", "indian_skin"],
    ),
    (
        "What is the best hair conditioner for curly hair?",
        "For curly hair in India: WOW Coconut & Avocado Conditioner, Mamaearth Argan & Apple Cider Vinegar Conditioner, Forest Essentials Kama Ayurveda Hair Conditioner (premium), Dove Intense Moisture Conditioner. Use generously from mid-length to ends, leave for 3–5 minutes, rinse with cold water.",
        ["conditioner", "curly_hair", "recommendation", "india"],
    ),
    (
        "What is the best face moisturiser for dry skin in India?",
        "For dry skin: Cetaphil Moisturising Cream, Minimalist Ceramide Moisturiser, Dot & Key Skin Barrier Face Cream, Kama Ayurveda Eladi Hydrating Ayurvedic Face Cream (premium). Look for ceramides, hyaluronic acid, or shea butter in the ingredients. Apply to damp skin for best moisture retention.",
        ["moisturiser", "dry_skin", "ceramides", "recommendation"],
    ),
    (
        "What is a good body wash for sensitive skin?",
        "Gentle options: Cetaphil Gentle Skin Cleanser (fragrance-free), Dove Sensitive Skin Body Wash (fragrance-free), WOW Skin Science Moroccan Argan Oil Body Wash, Himalaya Gentle Baby Wash (good for sensitive adults too). Avoid strongly fragranced body washes and SLS-heavy formulas.",
        ["body_wash", "sensitive_skin", "fragrance_free", "recommendation"],
    ),
    (
        "What shaving cream or gel is best for sensitive skin?",
        "Top picks: Bombay Shaving Company Sensitive Shaving Cream (₹399), Beardo Activated Charcoal Shaving Gel, Himalaya Men Active Sport Shaving Cream. Look for: no alcohol, aloe vera or CICA for soothing, and a formula that provides adequate slip. Always follow with an alcohol-free aftershave balm.",
        ["shaving_cream", "sensitive_skin", "grooming", "recommendation"],
    ),
    (
        "What is the best deodorant for men in India?",
        "For effectiveness and gentleness: Bombay Shaving Company Deodorant, Beardo Ultragroom Deodorant, or Park Avenue fragrance-based options. For natural options: Mamaearth Charcoal & Tea Tree Deodorant. For extra sweat protection: clinical-strength aluminium-based antiperspirant (recommended for hyperhydrosis).",
        ["deodorant", "men", "recommendation", "india"],
    ),
    (
        "What is the best hair serum for dry and frizzy hair?",
        "Top picks: L'Oreal Paris 6 Oil Serum, Garnier Fructis Sleek & Shine Serum, WOW Hair Reviver Spray, Mamaearth Onion Hair Serum. For premium: Kama Ayurveda Bringadi Hair Serum. Apply 2–4 drops to damp hair only — using on dry hair can look greasy unless very frizzy.",
        ["hair_serum", "frizzy_hair", "dry_hair", "recommendation"],
    ),
    (
        "What is a good sunscreen that also works as a moisturiser?",
        "Tinted or moisturising SPFs: Minimalist SPF 50 Sunscreen (lightweight), Dot & Key Glow Sunscreen Serum SPF 50, Plum Spf 50 Moisturiser, Lotus Herbals Safe Sun Daily Moisturiser SPF30. These work as the last skincare step without needing a separate moisturiser — great for minimal routines.",
        ["sunscreen", "moisturiser", "multitasker", "recommendation"],
    ),
    (
        "What is the best Ayurvedic brand for hair care?",
        "For Ayurvedic hair care: Kama Ayurveda (premium, pure formulations), Forest Essentials (luxury Ayurvedic), Biotique (affordable, widely available), Himalaya (mass market, reliable), Indulekha (Bringha oil is clinically studied). All use traditional herbs like Bhringraj, Amla, and Neem.",
        ["ayurvedic", "hair_care", "brand", "recommendation"],
    ),
    (
        "What is the best product for combination skin — serum or moisturiser?",
        "Both. Use a Niacinamide serum (like Minimalist 5% or 10%) to balance the T-zone and even out the dry areas. Follow with a lightweight, oil-free gel moisturiser (Dot & Key Water Drench Gel). No need for different products on T-zone vs cheeks — Niacinamide is one of the few actives that genuinely works for both areas.",
        ["combination_skin", "niacinamide", "recommendation", "serum"],
    ),
    (
        "What is a good lip care product for very dry, chapped lips?",
        "For intense lip repair: Vaseline Healing Jelly (overnight), Himalaya Strawberry Lip Care (SPF in daytime use), Mamaearth Lip Balm with Natural SPF (day), Kama Ayurveda Kokum Butter Lip Balm. Avoid licking lips (worsens dryness). Exfoliate gently with a sugar scrub weekly.",
        ["lip_balm", "chapped_lips", "dry_lips", "recommendation"],
    ),
    (
        "What is the best shampoo for oily scalp and dry ends?",
        "Tricky combination that needs a balancing approach. Best options: Plum Olive & Macadamia Balanced Moisture Shampoo, WOW Apple Cider Vinegar Shampoo (balancing). Technique: shampoo only the scalp, condition only the ends. Skip conditioner on scalp. Use a light scalp toner (diluted ACV rinse) monthly.",
        ["oily_scalp", "dry_ends", "shampoo", "combination_hair"],
    ),
    (
        "What is the best SPF for everyday use that won't break the bank?",
        "Best value SPFs in India: Minimalist Sunscreen SPF 50 PA++++ (₹349), Lotus Herbals Safe Sun UV Screen SPF 70 (₹350), Lakme Sun Expert SPF 50 PA+++ (₹210), Re'equil Oxybenzone and OMC-Free Sunscreen SPF 50 (₹495). All provide solid protection for daily Indian sun exposure.",
        ["sunscreen", "SPF", "budget", "recommendation"],
    ),
]


# ─────────────────────────────────────────────────────────────────────────────
# ASSEMBLY
# ─────────────────────────────────────────────────────────────────────────────

# ── Supplementary FAQs to reach 300 total ────────────────────────────────────

_EXTRA_PRODUCT_USAGE: list[tuple[str, str, list[str]]] = [
    ("Can I use a face oil instead of a moisturiser?", "Face oils are occlusive — they seal in moisture but don't add it. Use a humectant (Hyaluronic Acid serum) first, then a face oil on top to lock it in. For very dry skin, oil can replace moisturiser at night. For oily skin, use a light moisturiser and skip the oil.", ["face_oil", "moisturiser", "layering", "occlusive"]),
    ("How do I use Vitamin C serum correctly?", "Apply Vitamin C serum to clean, dry skin in the morning before moisturiser and SPF. Let it absorb for 30–60 seconds. Store in a dark, cool place. If it turns dark orange/brown, it's oxidised and less effective. Use within 3 months of opening.", ["vitamin_c", "application", "morning", "storage"]),
    ("Should I use a face mist throughout the day?", "Hydrating facial mists (with glycerin or HA) are beneficial. However, plain water mists can actually dehydrate skin as they evaporate. Look for mists with humectants. Spritz over SPF (not over powder makeup) for midday hydration without disturbing skincare.", ["face_mist", "midday", "hydration", "SPF"]),
    ("How do I apply beard balm vs beard oil?", "Beard oil: apply to clean, damp beard for conditioning the skin and hair. Beard balm: apply after oil as a styling layer to shape, hold, and add sheen. Use a beard comb after balm to distribute evenly. Balm has more hold; oil is for conditioning.", ["beard_balm", "beard_oil", "difference", "application"]),
    ("When is the best time to apply body lotion?", "Apply immediately after showering while skin is still slightly damp. Pat dry (don't rub completely dry), then apply lotion within 3 minutes. Damp skin locks in up to 3x more moisture. Body lotion on completely dry skin is less effective.", ["body_lotion", "timing", "application", "moisture"]),
    ("How do I use a sheet mask correctly?", "Cleanse face. Apply toner (optional). Place sheet mask, adjusting to fit facial contours. Leave 15–20 minutes — remove before it dries. Don't rinse off the essence; pat the remaining serum into skin. Follow with moisturiser to seal everything in.", ["sheet_mask", "how_to_use", "application", "routine"]),
    ("Can I use hair conditioner as a shaving gel?", "Yes — in a pinch, hair conditioner works as a shaving lubricant. It provides enough slip to protect skin and is particularly good for legs. It's not ideal for facial hair (formula may be too rich) but works for body hair removal when shaving gel isn't available.", ["conditioner", "shaving", "substitution", "hack"]),
    ("How do I apply SPF to the neck and ears?", "Use the same sunscreen as your face. Apply a thin layer down the neck (front and back), behind ears, and around ears. These areas are often missed and show sun damage early. For outdoor activities, also apply to the back of hands.", ["sunscreen", "neck", "ears", "application"]),
    ("How do I use a facial roller correctly?", "Apply a serum or facial oil first. Use roller outward and upward: start at chin, roll up to ear. Forehead: roll from centre outward. Under eyes: roll outward gently. Clean roller after each use. Store in the fridge for a depuffing effect.", ["facial_roller", "application", "technique", "massage"]),
    ("What is the best way to apply tinted moisturiser or BB cream?", "Apply with a damp makeup sponge for a natural finish, fingers for a sheer wash, or brush for more coverage. Blend from centre outward. It works as a 3-in-1: moisturiser + light coverage + often SPF. Don't rely on SPF in BB cream as a sole sun protection.", ["tinted_moisturiser", "BB_cream", "application", "technique"]),
    ("How do I know when to replace my loofah or bath sponge?", "Replace loofahs every 3–4 weeks. They harbour bacteria (E.coli, Staph) in moist conditions. After each use, rinse thoroughly, squeeze dry, and hang in a dry area (not the wet shower). Alternatively, switch to a silicone body scrubber which is easier to clean and lasts longer.", ["loofah", "hygiene", "replace", "bath"]),
    ("Can I apply moisturiser over sunscreen?", "In theory, applying moisturiser over SPF can reduce SPF effectiveness by diluting the filter layer. The ideal order is moisturiser → then SPF as the last step. If your skin feels dry after SPF, use a moisturising SPF formulation instead of layering on top.", ["moisturiser", "sunscreen", "order", "SPF"]),
    ("How do I use a scalp scrub correctly?", "Apply to damp scalp before shampooing. Section hair. Work scrub into scalp using circular motions for 3–5 minutes. Rinse thoroughly before shampooing. Use 1–2x/month — not weekly. Avoid if scalp has active cuts, sores, or severe dandruff flare.", ["scalp_scrub", "application", "how_to_use", "exfoliation"]),
    ("How long should I leave a Salicylic Acid cleanser on skin?", "For cleansers, the contact time is naturally limited — lather for 60 seconds (instead of rinse-off immediately) to allow the BHA to work. This 60-second rule maximises efficacy of leave-on actives in cleansers without over-exposure.", ["salicylic_acid", "cleanser", "contact_time", "BHA"]),
    ("Can I mix essential oils directly into my moisturiser?", "Not recommended. Essential oils are potent concentrated compounds that must be diluted to safe levels (0.5–1%). Simply dropping them into a moisturiser may create an uneven, potentially irritating concentration. If you want to add aromatherapy, use pre-formulated products with correctly measured essential oil levels.", ["essential_oils", "dilution", "safety", "mixing"]),
    ("How do I properly remove waterproof sunscreen?", "Waterproof SPF requires an oil-based cleanser or micellar water to break it down effectively. Plain water or gel cleansers won't fully remove it, leaving a residue that can clog pores. Always double cleanse: oil cleanser first, then gentle water-based cleanser.", ["waterproof_sunscreen", "removal", "double_cleanse", "oil_cleanser"]),
    ("Should I use deodorant or antiperspirant?", "Deodorants mask odour; antiperspirants block sweat glands with aluminium salts. If you sweat heavily, antiperspirant works better. For normal sweating, a natural deodorant is sufficient. Apply to completely dry underarms for best adherence. For sensitive skin, use aluminium-free or fragrance-free formulas.", ["deodorant", "antiperspirant", "difference", "how_to_use"]),
    ("How do I correctly use a blackhead extractor tool?", "Sterilise the tool with alcohol before and after. Steam your face for 3–5 minutes or use after a warm shower to open pores. Position the loop around the blackhead and apply gentle, even pressure. Never force it. Apply a BHA toner after to prevent infection and close pores.", ["blackhead_extractor", "tool", "how_to_use", "safety"]),
    ("Can I use the same serum on my face and neck?", "Yes, and you should. Most face serums work equally well on the neck. Use upward strokes on the neck to apply (works against gravity). Don't forget neck when applying Vitamin C, retinol, and SPF — the neck area is one of the first to show aging.", ["serum", "neck", "extension", "anti_aging"]),
    ("How do I use a face oil at night without waking up with greasy skin?", "Use the 'press and hold' technique: dispense 3–4 drops, press between palms to warm, then press firmly into skin rather than rubbing. The oil absorbs significantly better with this method. Start with lightweight oils (Rosehip, Squalane) before moving to heavier ones (Marula, Avocado).", ["face_oil", "night", "application", "technique"]),
]

_EXTRA_SKIN_CONCERNS: list[tuple[str, str, list[str]]] = [
    ("What is the best way to treat sunburn at home?", "Apply cool (not cold) water compress or aloe vera gel immediately. Use an over-the-counter hydrocortisone cream for inflammation. Take ibuprofen for pain. Avoid further sun exposure. Keep skin moisturised with a fragrance-free lotion. Don't peel or pick — it worsens scarring and infection risk.", ["sunburn", "treatment", "aloe_vera", "first_aid"]),
    ("What causes skin to age faster than normal?", "Accelerated aging causes: UV exposure (most damaging), smoking, poor sleep, high sugar diet, chronic stress, air pollution, dehydration, and lack of antioxidants. The single most impactful intervention is daily SPF50. Second most: retinol at night. Third: Vitamin C in the morning.", ["premature_aging", "causes", "UV", "lifestyle"]),
    ("What is the difference between dry skin and dehydrated skin?", "Dry skin lacks oil (a skin type you're born with); dehydrated skin lacks water (a temporary condition any skin type can have). Signs of dehydration: tight, dull, small fine lines when pinching. Fix: Hyaluronic Acid, drink more water. Fix dry skin: ceramides, fatty acids, occlusives.", ["dry_skin", "dehydrated", "difference", "hyaluronic_acid"]),
    ("What causes persistent redness on cheeks?", "Persistent cheek redness can indicate rosacea, seborrhoeic dermatitis, contact dermatitis, or just reactive/sensitive skin. Key: avoid alcohol, fragrance, and harsh exfoliants. Use Azelaic Acid, CICA, and mineral SPF. If it's accompanied by visible vessels or acne-like bumps, see a dermatologist.", ["cheek_redness", "rosacea", "sensitive_skin", "azelaic_acid"]),
    ("What is contact dermatitis from skincare products?", "Contact dermatitis is an allergic or irritant skin reaction to a product ingredient. Signs: red, itchy, sometimes blistered skin that appears within hours to days of use. Stop all new products immediately. The most common triggers: fragrances, preservatives (formaldehyde releasers), essential oils, and nickel (in some formulas).", ["contact_dermatitis", "allergy", "reaction", "ingredients"]),
    ("What is skin purging vs product reaction — how to tell the difference?", "Purging: small whiteheads and pimples in areas you normally break out, appearing within 1–2 weeks of starting a cell-turnover active. Clears in 4–6 weeks. Product reaction: new types of bumps, redness, in new areas, appears even without actives. Rule: if it's from a non-active product, it's a reaction — stop immediately.", ["purging", "reaction", "difference", "actives"]),
    ("What is the skin microbiome and why does it matter?", "The skin microbiome is the ecosystem of bacteria, fungi, and other microorganisms living on skin. A balanced microbiome protects against pathogens, reduces inflammation, and supports barrier function. Disruption (from harsh cleansers, antibiotics, over-exfoliation) causes sensitivity, acne, and eczema. Support it with probiotic skincare and gentle cleansing.", ["microbiome", "barrier", "probiotics", "skin_health"]),
    ("What causes forehead acne?", "Forehead acne is often linked to: hair products (pomades, oils) migrating to skin, touching forehead frequently, helmet/hat friction (mechanical acne), digestive issues, or stress hormones. Keep hair products off the hairline, cleanse after workouts, and change pillowcases weekly.", ["forehead_acne", "causes", "hair_products", "mechanical"]),
    ("What is the best way to reduce the appearance of facial redness from rosacea?", "Daily: Azelaic Acid 15–20% (reduces redness and bumps), CICA moisturiser, and mineral SPF (avoids chemical filter irritation). Avoid triggers: spicy food, alcohol, hot drinks, and extreme temperatures. Green colour-correcting primer helps with cosmetic coverage. Prescription options (Brimonidine, Metronidazole) available from derm.", ["rosacea", "redness", "azelaic_acid", "triggers"]),
    ("What causes perioral dermatitis (rash around the mouth)?", "Perioral dermatitis is a rash of small red bumps around the mouth, nose, and eyes. Main trigger: topical corticosteroids (including nasal sprays). Also: fluorinated toothpaste, heavy moisturisers, or hormonal factors. Treatment: stop all topical steroids (carefully, as sudden stop can flare), use gentle products, and see a derm for tetracycline if needed.", ["perioral_dermatitis", "rash", "corticosteroids", "causes"]),
    ("How do I tighten sagging skin naturally?", "No topical can reverse significant sagging (that requires professional procedures). But for firmness maintenance: Retinol (stimulates collagen), Peptides (signal collagen production), Vitamin C (antioxidant + collagen support), facial massage, and always SPF. Consistent sleep and hydration make a real visible difference.", ["sagging_skin", "firming", "collagen", "anti_aging"]),
    ("What causes bumps under the eyes that aren't dark circles?", "Small white bumps under eyes are usually milia — keratin cysts. They're harmless and form when keratin gets trapped. Don't squeeze. Gentle chemical exfoliation (Lactic Acid) can help over weeks. If persistent, a dermatologist can remove them with a sterile needle in minutes.", ["milia", "under_eye_bumps", "keratin", "treatment"]),
    ("What is the best way to get rid of blackheads on the nose?", "Most effective approach: Salicylic Acid BHA toner or serum daily (penetrates pores, dissolves sebum). Retinol 3x/week (prevents pore clogging long-term). Clay mask 2x/week. Pore strips give instant results but damage pores long-term — avoid regular use. Don't try to manually extract at home with nails.", ["blackheads", "nose", "salicylic_acid", "treatment"]),
    ("What is fungal infection vs bacterial acne on body?", "Fungal (Tinea Versicolor or Malassezia): small uniform discoloured or itchy bumps, often on chest/back/shoulders. Bacterial: typical pimples with pustules. Fungal won't respond to antibacterial treatments. Use antifungal body wash (Ketoconazole or Selenium Sulphide) 2x/week for body fungal issues.", ["fungal_infection", "bacterial_acne", "difference", "body"]),
    ("What causes very itchy skin without visible rash (pruritus)?", "Generalised itching without rash can be from: dry skin (most common), allergies, eczema, liver/kidney issues, diabetes, thyroid disorders, or reaction to medication. For dry skin: heavy moisturisers immediately post-bath. If unexplained and persistent, get blood tests to rule out systemic causes.", ["itchy_skin", "pruritus", "causes", "dry_skin"]),
    ("What is the best way to fade old acne marks?", "Old PIH (brown marks) responds to: Vitamin C serum, Alpha Arbutin, Tranexamic Acid, AHA exfoliation 2–3x/week, and strict daily SPF. Old textural scars (indented): require professional interventions (micro-needling, laser, TCA cross). Topicals can help superficially but not significantly with textural scars.", ["acne_marks", "PIH", "old_scars", "treatment"]),
    ("What causes very oily T-zone but dry patches elsewhere?", "Combination skin with extreme contrast often indicates: dehydration (skin overproduces oil to compensate), using the wrong moisturiser (too heavy on T-zone, too light on cheeks), or using harsh cleansers that strip the whole face. Use a lightweight water-based moisturiser everywhere, and a Niacinamide serum to balance sebum.", ["combination_skin", "T_zone", "dry_patches", "dehydration"]),
    ("What is sebaceous filaments and are they the same as blackheads?", "Sebaceous filaments are naturally occurring hair-like structures in pores that help channel sebum. They appear as small grey/tan dots — primarily on the nose. Unlike blackheads, they aren't clogged pores and can't be 'removed' permanently. Regular BHA keeps them less visible. They refill within 30 days even after extraction.", ["sebaceous_filaments", "blackheads", "difference", "pores"]),
    ("What causes skin to feel rough and bumpy on the arms?", "This is typically Keratosis Pilaris (KP) — a harmless genetic condition where excess keratin plugs hair follicles. Treat with: AHA body lotion (Lactic Acid 5–12% or Glycolic Acid) applied daily after shower. Also: urea-based creams. Avoid scrubbing aggressively — it worsens KP. Results take 4–8 weeks.", ["keratosis_pilaris", "rough_skin", "arms", "AHA"]),
    ("What is the best treatment for hyperpigmentation in darker skin tones?", "Darker skin tones require extra care to avoid PIH from treatments themselves. Safe actives: Alpha Arbutin, Tranexamic Acid, Niacinamide, Azelaic Acid, and Lactic Acid (gentler AHA). Avoid high-strength Glycolic Acid initially. Chemical peels must be done by a derm experienced with darker skin. SPF is non-negotiable.", ["hyperpigmentation", "darker_skin", "PIH", "alpha_arbutin"]),
    ("What is the difference between anti-aging and skin-brightening products?", "Anti-aging products target collagen loss, wrinkles, and skin firmness — key ingredients: Retinol, Peptides, Vitamin C, Hyaluronic Acid. Brightening products target dullness and pigmentation — key ingredients: Vitamin C, Alpha Arbutin, Niacinamide, Tranexamic Acid. Many ingredients (Vitamin C, Retinol) do both, so there's significant overlap.", ["anti_aging", "brightening", "difference", "ingredients"]),
]

_EXTRA_ROUTINES: list[tuple[str, str, list[str]]] = [
    ("What is a K-beauty skincare routine?", "K-beauty (Korean beauty) follows a multi-step routine: Oil cleanser → Foam cleanser → Exfoliant (2–3x/week) → Toner → Essence → Serum → Sheet Mask (2–3x/week) → Eye cream → Moisturiser → SPF (AM). The focus is on layering lightweight hydrating steps and prevention over correction.", ["K_beauty", "routine", "korean", "multi_step"]),
    ("How do I start an anti-aging routine in my 20s?", "In your 20s, focus on prevention: 1) SPF50 every day (most impactful anti-aging step) 2) Vitamin C serum in AM 3) Retinol 0.025–0.05% 2–3x/week in PM 4) Good moisturiser. That's it. Consistency with these four steps in your 20s means significantly better skin in your 40s.", ["anti_aging", "20s", "prevention", "SPF"]),
    ("What is a good routine for body acne?", "Shower immediately after sweating. Use a Salicylic Acid or Benzoyl Peroxide body wash. Allow it to sit for 60 seconds before rinsing. Wear breathable, loose cotton fabrics. Use a non-comedogenic body lotion. For bacne: a Salicylic Acid or AHA spray makes it easier to reach the back.", ["body_acne", "bacne", "routine", "salicylic_acid"]),
    ("What is the right order to apply multiple hair styling products?", "Apply from thinnest to thickest: 1) Leave-in conditioner (on damp hair) 2) Heat protectant (before heat tools) 3) Serum (frizz control) 4) Mousse or curl cream 5) Gel (final hold). Applying gel over wet hair and scrunching upward gives defined curls; over dry hair causes frizz.", ["hair_styling", "order", "routine", "products"]),
    ("How do I build a skincare routine if I have both oily skin and dark spots?", "Morning: BHA cleanser → Vitamin C serum → SPF50. Evening: BHA cleanser → Niacinamide serum → Alpha Arbutin serum → Light gel moisturiser. 3x/week: swap Niacinamide step for Retinol. The most critical step is daily SPF — without it no brightening serum works effectively.", ["oily_skin", "dark_spots", "routine", "vitamin_c"]),
    ("What is a good haircare routine for Indian weather?", "Monsoon/humid: switch to light gel moisturiser, anti-frizz serum, wash hair every 3 days (more often in humidity causes more sebum). Summer: lighter oils, scalp serum with Salicylic Acid for clogged follicles, aloe vera mist. Winter: heavier conditioning, overnight oiling, reduce washing frequency.", ["indian_weather", "seasonal", "haircare", "routine"]),
    ("How do I do a skin barrier repair routine?", "Stop all actives (retinol, AHAs, BHAs, Vitamin C) for 1–2 weeks. Cleanse with gentle, fragrance-free cleanser. Apply a ceramide + Hyaluronic Acid serum. Seal with a rich ceramide moisturiser (CeraVe, Vanicream). Use mineral SPF. Reintroduce actives one at a time after skin calms.", ["barrier_repair", "routine", "ceramides", "recovery"]),
    ("What is a good pre-event or party skincare prep?", "Night before: gentle AHA exfoliant to smooth texture, deep hydration mask. Morning of event: Vitamin C serum, hydrating moisturiser, SPF. Apply makeup on well-hydrated skin for smooth application. Avoid trying new products the night before — risk of unexpected reactions before an event.", ["pre_event", "party", "prep", "skin_prep"]),
    ("How should I care for skin after a laser or chemical peel treatment?", "First 48–72 hours: gentle fragrance-free cleanser only, rich ceramide moisturiser, and strict mineral SPF. No actives, no makeup. Days 3–7: skin may peel — do NOT pick. Keep moisturised. Reintroduce gentle actives only after full healing (10–14 days). Schedule peels for low-sun seasons.", ["post_procedure", "laser", "chemical_peel", "aftercare"]),
]

_EXTRA_INGREDIENT_ED: list[tuple[str, str, list[str]]] = [
    ("What is Phytic Acid in skincare?", "Phytic Acid is a natural AHA found in grains and legumes. It gently exfoliates, brightens skin, and has antioxidant properties. Its large molecule size makes it gentler than Glycolic Acid. Suitable for sensitive skin and darker tones where stronger AHAs may cause PIH.", ["phytic_acid", "AHA", "gentle", "brightening"]),
    ("What is Licorice Root Extract in skincare?", "Licorice Root Extract (Glycyrrhiza) contains Glabridin, which inhibits melanin production and has strong anti-inflammatory effects. It brightens hyperpigmentation, soothes rosacea redness, and is well-tolerated by sensitive skin. Often found in brightening serums and post-acne scar treatments.", ["licorice_root", "brightening", "anti_inflammatory", "glabridin"]),
]

_EXTRA_HAIR_CONCERNS: list[tuple[str, str, list[str]]] = [
    ("What causes scalp psoriasis and how is it treated?", "Scalp psoriasis is an autoimmune condition causing thick, silvery scales and red patches on the scalp. Unlike dandruff, it extends beyond the hairline onto skin. Treatment: Coal Tar shampoo, Salicylic Acid shampoo (to lift scales), topical corticosteroids (prescribed). See a dermatologist — it requires medical management.", ["scalp_psoriasis", "autoimmune", "coal_tar", "treatment"]),
    ("What is the best approach to grow out a buzz cut or shaved head?", "Keep scalp clean and well-moisturised. Use a gentle scalp serum with Biotin and Caffeine. Massage scalp daily for 5 minutes (increases blood circulation). Eat protein-rich diet. Be patient — hair grows ~1.25 cm/month. Avoid heat and harsh styling products during this phase.", ["hair_growth", "buzz_cut", "scalp_massage", "biotin"]),
    ("What causes white flakes on dark clothing (not dandruff)?", "If flakes are only on clothing and you don't have scalp itch, it could be: dry scalp (not fungal), product build-up from dry shampoo or hair spray, or a sensitivity to hair products. Clarifying shampoo once a month, reducing dry shampoo use, and hydrating the scalp with Jojoba Oil often resolves it.", ["scalp_flaking", "dry_scalp", "product_buildup", "dry_shampoo"]),
    ("How do I protect hair from chlorine damage in swimming pools?", "Before swimming: apply a leave-in conditioner or coat hair with coconut oil (creates a barrier). During: wear a swim cap if possible. After: rinse with fresh water immediately, then shampoo with a clarifying or anti-chlorine shampoo. Follow with a deep conditioning treatment. Chlorine strips colour and protein from hair.", ["chlorine", "swimming", "hair_protection", "damage_prevention"]),
    ("What is the best treatment for an oily scalp with dry hair ends?", "The scalp overproduces oil to compensate for stripped lengths, or the lengths are damaged from heat/chemicals. Fix: shampoo scalp only with a gentle formula, condition lengths only. Use a scalp toner (diluted ACV or Salicylic Acid serum) for oily roots. Apply lightweight hair oil (Argan) only to dry ends.", ["oily_scalp", "dry_ends", "scalp_care", "treatment"]),
    ("Does hard water damage hair?", "Yes. Hard water (high in calcium and magnesium) deposits minerals on hair, making it feel rough, brittle, and dull. Colour fades faster. Fix: chelating shampoo once weekly, shower filter, apple cider vinegar rinse (1 tbsp in 1 cup water) after washing. Citric acid rinse also helps dissolve mineral deposits.", ["hard_water", "mineral_deposits", "chelating_shampoo", "damage"]),
    ("What is the best way to detangle severely matted hair?", "Work in sections. Apply a generous amount of detangling conditioner or oil (Argan or Coconut). Start detangling from the tips upward using fingers first, then a wide-tooth comb. Never pull through from roots. Be patient — rushing causes breakage. For severe matting, a professional detangling service may be necessary.", ["matted_hair", "detangling", "technique", "conditioner"]),
    ("What is traction alopecia and can it grow back?", "Traction alopecia is hair loss from repeated tension (tight braids, ponytails, extensions). Early stages: hairline recession, tenderness. If caught early and tension removed, hair can regrow in 6–12 months. Long-standing traction can cause permanent follicle scarring with no regrowth. Prevention is easier than reversal.", ["traction_alopecia", "hair_loss", "recovery", "prevention"]),
    ("What is the difference between hair thinning and balding?", "Hair thinning (diffuse): overall reduction in hair density across the scalp, often reversible with addressing root causes (nutritional, hormonal). Balding (androgenic alopecia): permanent miniaturisation of follicles in specific patterns (receding hairline, crown thinning). Balding requires early medical intervention (Minoxidil, Finasteride) for best results.", ["hair_thinning", "balding", "difference", "alopecia"]),
]

# ── Cross-linked FAQs: reference specific brands, ingredient combinations ──────
_CROSS_LINKED_FAQS: list[tuple[str, str, list[str]]] = [
    (
        "Is Minimalist a good brand for beginners trying actives?",
        "Yes. Minimalist is specifically designed for beginner-to-intermediate active users. Their products are clearly labelled with active concentrations (e.g. 'Niacinamide 10%', 'Alpha Arbutin 2%') and pH values, making it easy to understand what you're applying. They're affordable and clinically formulated. A good starter stack: Minimalist Niacinamide 10% serum in the AM + Minimalist AHA 25% BHA 2% Exfoliant (2x/week PM). Patch-test everything for 48 h first.",
        ["minimalist", "beginner", "actives", "niacinamide", "brand_guide"],
    ),
    (
        "Which Mamaearth products are best for oily, acne-prone skin?",
        "Mamaearth's best picks for oily and acne-prone skin: (1) Tea Tree Face Wash — antimicrobial, removes excess oil without stripping. (2) Neem Face Wash — anti-bacterial for active breakouts. (3) Oil-Free Moisturizer with SPF — prevents comedone formation while providing sun protection. (4) Salicylic Acid Serum — for pore clearing. Pair any Mamaearth cleanser with their oil-free moisturizer and sunscreen for a complete acne-safe morning routine.",
        ["mamaearth", "oily_skin", "acne", "tea_tree", "product_recommendation"],
    ),
    (
        "What is the difference between Niacinamide 5% and Niacinamide 10% — which one should I use?",
        "Niacinamide at 5% provides brightening, pore-minimising, and oil-control benefits with minimal irritation — suitable for all skin types including sensitive. 10% concentration delivers faster visible results for hyperpigmentation and enlarged pores but can cause a temporary flush when mixed with pure Vitamin C at the same time. Beginners: start at 5%. If well-tolerated after 4 weeks with no purging or redness, upgrade to 10%. Products: Minimalist Niacinamide 10%, Plum 5% Niacinamide serum.",
        ["niacinamide", "concentration", "5_percent", "10_percent", "minimalist", "plum"],
    ),
    (
        "Can I use Dot & Key Vitamin C serum in the morning and Retinol at night?",
        "Yes — this is the recommended approach. Vitamin C (L-ascorbic acid) works best at low pH and provides antioxidant protection against daytime UV damage, so AM use is ideal. Retinol requires a neutral pH environment and causes photosensitivity, so PM use is essential. Layer your AM routine: Cleanser → Dot & Key Vitamin C Serum (wait 2–3 min) → Moisturizer → SPF. For PM: Cleanser → Retinol → Ceramide moisturizer. Never layer both in the same session.",
        ["dot_and_key", "vitamin_c", "retinol", "am_pm_routine", "ingredient_layering"],
    ),
    (
        "Does WOW Skin Science Apple Cider Vinegar shampoo work for dandruff?",
        "WOW Apple Cider Vinegar Shampoo helps with mild dandruff caused by product build-up or slightly elevated scalp pH — ACV restores the scalp's natural acidic pH (4.5–5.5) which inhibits the Malassezia fungus responsible for dandruff. However, for moderate-to-severe dandruff, a shampoo with Zinc Pyrithione or Ketoconazole (medical actives) is more effective. Use: 2–3 times/week, massage into scalp for 2 minutes, rinse thoroughly. Pair with a scalp moisturiser if scalp feels dry after.",
        ["wow_skin_science", "apple_cider_vinegar", "dandruff", "scalp_ph", "zinc_pyrithione"],
    ),
    (
        "What makes Forest Essentials different from other Ayurvedic brands?",
        "Forest Essentials positions itself as 'luxury Ayurveda' — all formulations follow classical Ayurvedic texts (Charaka Samhita, Sushruta Samhita) and use cold-pressed, traditionally processed oils and herbs. Ingredients are sustainably sourced and Ecocert-certified. Key differentiators: hand-poured formulations, no synthetic fragrance (only essential oils and attars), full INCI transparency. More expensive than Biotique or Himalaya but targets premium natural beauty buyers. Best known for: Soundarya Radiance Cream, Facial Ubtan, hair oils.",
        ["forest_essentials", "ayurveda", "luxury", "natural", "brand_comparison"],
    ),
    (
        "What is the best Beardo product for beard itch and dryness?",
        "Beardo Beard and Hair Growth Oil is highly rated for itch and dryness — it contains Argan Oil (moisture), Jojoba Oil (mimics natural sebum), and Vitamin E. Apply 3–5 drops on damp beard post-wash, work through to skin. For a complete routine: Beardo Beard Wash → Beardo Beard Oil → Beardo Beard Balm (for styling and hold). The wash–oil–balm trilogy is the Beardo flagship grooming stack. Use daily; itch typically resolves within 1–2 weeks.",
        ["beardo", "beard_oil", "beard_itch", "argan_oil", "grooming_routine"],
    ),
    (
        "Does Cetaphil moisturiser work for acne-prone skin?",
        "Yes. Cetaphil Moisturising Lotion (and their Oil Control Moisturizer with SPF 15) is non-comedogenic, fragrance-free, and dermatologist-recommended for acne-prone skin. It won't clog pores or trigger breakouts. The formula is basic — it doesn't contain actives like Niacinamide — but it provides the essential barrier support that acne-prone skin needs, especially when using drying actives like Benzoyl Peroxide or Salicylic Acid. Pair with any active serum over Cetaphil moisturiser.",
        ["cetaphil", "moisturizer", "acne_prone", "non_comedogenic", "barrier_support"],
    ),
    (
        "Should I use Hyaluronic Acid and Niacinamide together?",
        "Yes — this is one of the safest and most effective serum combinations. Hyaluronic Acid (humectant) draws water into the skin; Niacinamide (skin-identical) regulates sebum, minimises pores, and brightens. They work at different skin layers and don't interact negatively. Application order: Hyaluronic Acid serum first (on slightly damp skin), wait 1–2 min for absorption, then Niacinamide serum. Finish with moisturiser to seal. Suitable for all skin types, including sensitive and oily-dehydrated.",
        ["hyaluronic_acid", "niacinamide", "ingredient_combination", "layering", "oily_dehydrated"],
    ),
    (
        "Can I use Salicylic Acid cleanser followed by Niacinamide serum in the same routine?",
        "Yes — Salicylic Acid (BHA) and Niacinamide work synergistically for acne-prone skin. The BHA cleanser (2% max) exfoliates inside pores and clears blackheads; Niacinamide soothes the mild irritation BHA causes and additionally minimises pore appearance and controls oil. Morning routine: BHA cleanser → Niacinamide serum → Oil-free moisturizer → SPF. This stack is used in most 'acne skin type' routines. Ensure your BHA cleanser has a contact time of at least 60 seconds before rinsing.",
        ["salicylic_acid", "niacinamide", "acne_routine", "bha", "synergy"],
    ),
    (
        "What is the correct way to layer Vitamin C, Niacinamide, and Hyaluronic Acid?",
        "Apply in order of lowest to highest pH and thinnest to thickest texture: (1) Vitamin C serum (low pH: apply on cleansed, dry skin — wait 2–3 min for absorption). (2) Niacinamide serum (near-neutral pH: apply next). (3) Hyaluronic Acid serum (last water-based layer — apply on slightly damp skin to trap moisture). (4) Moisturizer. If you notice flushing from Vitamin C + Niacinamide, use Vitamin C only in the morning and Niacinamide in the evening, or space them by 20 minutes.",
        ["vitamin_c", "niacinamide", "hyaluronic_acid", "layering_order", "routine"],
    ),
    (
        "What is the best beginner night routine for anti-aging?",
        "A beginner anti-aging PM routine: Step 1 — Gentle fragrance-free cleanser (Cetaphil, Biotique). Step 2 — Low-strength Retinol serum (0.025%–0.05%; start 2x/week, build to nightly over 8–12 weeks). Step 3 — Ceramide moisturizer (CeraVe, Biotique Shea Butter) to buffer retinol and repair barrier. The biggest beginner mistake is using too-high retinol too soon. Expect mild purging for 4–6 weeks. Sunscreen in the morning is non-negotiable when using retinol.",
        ["anti_aging", "beginner", "retinol", "night_routine", "ceramides", "routine_guide"],
    ),
    (
        "What are the best products for a 5-minute minimalist morning routine?",
        "The simplest effective AM routine: (1) Gentle cleanser (30 seconds — Cetaphil Gentle, Minimalist Ceramide Cleanser). (2) SPF moisturizer — a 2-in-1 product like Neutrogena Hydro Boost SPF 25 or Dot & Key Waterlight Sunscreen saves one step. That's it. Optional 3rd step: 1–2 drops Niacinamide serum under SPF moisturizer if you want an active. Total time: 3–5 minutes. This is the 'nothing but necessary' routine recommended by most dermatologists for skin health maintenance.",
        ["minimalist_routine", "morning_routine", "5_minutes", "beginner", "spf", "cetaphil", "neutrogena"],
    ),
    (
        "How do I know if my Hyaluronic Acid serum is working or just sitting on top of skin?",
        "Signs it's working: skin feels visibly plumper within 30–60 minutes of application; fine lines temporarily appear less pronounced when you smile (a short-term moisture effect); skin doesn't feel tight or dry by mid-afternoon. Signs it's NOT working: you applied it on dry skin (HA needs ambient moisture or damp skin to draw in water — if skin is very dry, HA can actually pull moisture from deeper layers). Fix: apply HA on slightly damp skin, then seal immediately with a moisturizer (Ceramides + Shea Butter) so moisture doesn't evaporate.",
        ["hyaluronic_acid", "efficacy", "application_technique", "damp_skin", "tips"],
    ),
    (
        "Is Plum Goodness cruelty-free and vegan — which products are safe for vegans?",
        "Yes — Plum is 100% vegan and cruelty-free (PETA-certified). No animal-derived ingredients (no beeswax, no lanolin, no collagen from animal sources). All products carry their 'goodness without guilt' stamp. Best-selling Plum vegan products: Grape Seed & Sea Buckthorn SPF 40 face fluid, E-luminence moisturizer with Vitamin E, Green Tea Pore Cleansing Face Wash. All Plum products are also free of parabens, SLS, and mineral oil.",
        ["plum", "vegan", "cruelty_free", "peta", "clean_beauty"],
    ),
    (
        "What Zinc Oxide and Titanium Dioxide percentages should I look for in mineral sunscreens?",
        "For broad-spectrum UVA+UVB protection: look for at least 10–20% Zinc Oxide (the gold standard — covers UVA1, UVA2, UVB) combined with 5–10% Titanium Dioxide (primarily UVB). A sunscreen with ≥15% ZnO alone can provide SPF 30 without Titanium Dioxide. For maximum SPF 50+ mineral protection, a 25% ZnO + 8% TiO2 combination is typical. Mineral sunscreens are preferred for sensitive skin, post-procedure skin, rosacea, and acne-prone skin as they don't cause irritation like chemical UV filters.",
        ["zinc_oxide", "titanium_dioxide", "mineral_sunscreen", "spf_percentage", "broad_spectrum"],
    ),
    (
        "Can I use Argan Oil and Keratin conditioner together for frizzy hair?",
        "Yes — this is the definitive frizz-control combination. Use in this order: (1) Keratin conditioner post-shampoo (leave on 3–5 min, detangle, rinse). (2) While hair is still damp, apply 2–3 drops of Argan Oil on lengths and ends. Do not apply oil on roots. Why: Keratin fills in the hair cuticle gaps (structural repair), Argan Oil smooths the cuticle surface and adds a light-reflecting coating. Together they create the 'glossy, frizz-free' effect. Products: Beardo / WOW Argan Oil + any keratin-rich conditioner (Pantene, Dove Keratin Shine).",
        ["argan_oil", "keratin", "frizz_control", "damp_hair", "combination_routine"],
    ),
    (
        "Which Himalaya products are best for combination skin?",
        "Himalaya's best for combination skin: (1) Neem Face Wash — gently cleanses without stripping dry areas; the Neem is antimicrobial for the oily T-zone. (2) Oil Free Radiance Gel Moisturizer — lightweight, non-greasy; hydrates dry patches without congesting pores. (3) Natural Sunscreen Lotion SPF 30 — non-comedogenic, suits both dry cheeks and oily forehead. Himalaya is Ayurvedic and herb-based — suitable for those preferring clean, cost-effective skincare. Not suitable if you need clinical actives like Retinol or AHA/BHA — pair Himalaya basics with actives from Minimalist.",
        ["himalaya", "combination_skin", "neem", "ayurvedic", "product_recommendation"],
    ),
    (
        "What does 'non-comedogenic' actually mean and which brands are reliable for it?",
        "Non-comedogenic means the product is formulated to not clog pores or trigger comedones (blackheads and whiteheads). It's an industry claim — not regulated by any authority — but brands test formulations against a comedogenicity scale (0–5) and target a combined rating of 0–2. Reliable non-comedogenic brands: Cetaphil (dermatologist-tested), Neutrogena (clinically tested), Plum (vegan, pore-safe), Minimalist (silicone-free formulas). Ingredients to avoid if you're acne-prone: coconut oil (rating 4), isopropyl myristate (rating 5), cocoa butter (rating 4). Silicone-free formulas generally have better comedogenic scores.",
        ["non_comedogenic", "pore_clogging", "cetaphil", "neutrogena", "plum", "comedogenic_rating"],
    ),
    (
        "How should I combine Biotin and Onion Oil for hair fall reduction?",
        "Use both in a complementary routine: Biotin works internally (if taken as a supplement) and externally (topical shampoos/serums) to strengthen the hair shaft and support keratin synthesis. Onion Oil (rich in sulphur compounds, quercetin) stimulates blood circulation in follicles and has shown clinical reduction in hair fall in 2–3 months. Routine: 2–3 times/week — apply Onion Hair Oil to scalp 30–60 minutes before washing, massage 5 min, then wash with Biotin shampoo. Use a biotin-enriched leave-in serum post-wash for best results. WOW Onion Oil and Mamaearth Onion Oil are both popular options.",
        ["biotin", "onion_oil", "hair_fall", "scalp_massage", "routine", "wow", "mamaearth"],
    ),
]


_CATEGORY_POOLS: dict[str, list[tuple[str, str, list[str]]]] = {
    "ingredient_education":    INGREDIENT_EDUCATION_FAQS + _EXTRA_INGREDIENT_ED,
    "product_usage":           PRODUCT_USAGE_FAQS + _EXTRA_PRODUCT_USAGE,
    "routines":                ROUTINES_FAQS + _EXTRA_ROUTINES,
    "safety":                  SAFETY_FAQS,
    "skin_concerns":           SKIN_CONCERN_FAQS + _EXTRA_SKIN_CONCERNS,
    "hair_concerns":           HAIR_CONCERN_FAQS + _EXTRA_HAIR_CONCERNS,
    "product_recommendations": PRODUCT_RECOMMENDATION_FAQS + _CROSS_LINKED_FAQS,
}


def _build_faqs() -> list[dict[str, Any]]:
    """Convert raw templates into FAQ records with ids and metadata."""
    faqs: list[dict[str, Any]] = []
    for category, pool in _CATEGORY_POOLS.items():
        for question, answer, tags in pool:
            faq_id = f"faq_{uuid.uuid4().hex[:8]}"
            embedding_text = (
                f"Category: {category.replace('_', ' ').title()}. "
                f"Question: {question} "
                f"Answer: {answer}"
            )
            faqs.append(
                {
                    "id": faq_id,
                    "category": category,
                    "question": question,
                    "answer": answer,
                    "tags": tags,
                    "embedding_text": embedding_text,
                }
            )
    random.shuffle(faqs)
    return faqs


# ─────────────────────────────────────────────────────────────────────────────
# SERIALISATION HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _save_json(data: list[dict[str, Any]], path: Path) -> None:
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def _save_csv(data: list[dict[str, Any]], path: Path) -> None:
    if not data:
        return
    flat_rows: list[dict[str, Any]] = []
    for row in data:
        flat: dict[str, Any] = {}
        for k, v in row.items():
            flat[k] = "|".join(str(x) for x in v) if isinstance(v, list) else v
        flat_rows.append(flat)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(flat_rows[0].keys()))
        writer.writeheader()
        writer.writerows(flat_rows)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> list[dict[str, Any]]:
    """Generate and persist all FAQs."""
    print("=== Generating FAQs ===")
    faqs = _build_faqs()

    _save_json(faqs, RAW_DIR / "faqs.json")
    _save_csv(faqs, RAW_DIR / "faqs.csv")

    by_cat: dict[str, int] = {}
    for f in faqs:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1

    print(f"\n  Total FAQs: {len(faqs)}")
    for cat, count in sorted(by_cat.items()):
        print(f"  {cat:<30}: {count:>3}")
    print("\n=== Done — faqs.json + faqs.csv written to data/raw/ ===")
    return faqs


if __name__ == "__main__":
    main()
