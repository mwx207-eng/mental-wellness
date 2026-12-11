import os
import re
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# Load API key from local .env (never commit .env to GitHub)
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key) if api_key else None

st.set_page_config(page_title="CleanShelf Match", page_icon="🌿", layout="centered")

# --- DETERMINISTIC DATA & RULEBOOKS (Where AI Alone Slips) ---

# Hard-coded red flags that violate clean/organic standards
RED_FLAG_INGREDIENTS = {
    "parfum": "Synthetic Fragrance (common irritant & hormone disruptor)",
    "fragrance": "Synthetic Fragrance (undisclosed chemical blend)",
    "phenoxyethanol": "Synthetic Preservative (non-organic)",
    "alcohol denat": "Denatured Alcohol (strips mature skin barrier)",
    "methylparaben": "Paraben Preservative",
    "propylparaben": "Paraben Preservative",
    "dimethicone": "Synthetic Silicone (occlusive filler)",
    "peg-": "Petroleum-derived PEG compound",
    "sodium lauryl sulfate": "Harsh Sulfate Surfactant",
}

# Natural/organic ingredients that can still irritate mature, sensitive skin
BOTANICAL_SENSITIZERS = {
    "lavandula angustifolia": "Lavender Essential Oil (natural, but potential sensitizer)",
    "citrus limon": "Lemon Peel Oil (phototoxic / irritating on sensitive skin)",
    "citrus aurantium": "Orange/Neroli Oil (fragrant citrus component)",
    "mentha piperita": "Peppermint Oil (cooling irritant)",
    "bakuchiol": "Bakuchiol (potent plant retinol alternative—patch test if sensitive)",
    "linalool": "Natural Fragrance Allergen (derived from essential oils)",
    "limonene": "Natural Citrus Terpene (can oxidize and irritate)",
}

# Verified catalog of real certified-organic skincare products (prevents hallucinated links/prices)
VERIFIED_CATALOG = [
    {
        "name": "True Botanicals Pure Radiance Oil (Renew)",
        "brand": "True Botanicals",
        "price": 110,
        "concerns": ["Dryness", "Fine Lines"],
        "certified": "MADE SAFE & Organic Botanicals",
        "key_actives": "Chia Seed Oil, Kiwi Seed Oil, Astaxanthin",
        "url": "https://truebotanicals.com/products/pure-radiance-oil",
    },
    {
        "name": "Juice Beauty Stem Cellular Anti-Wrinkle Booster Serum",
        "brand": "Juice Beauty",
        "price": 80,
        "concerns": ["Fine Lines", "Dullness"],
        "certified": "USDA Organic Ingredients",
        "key_actives": "Resveratrol, Vitamin C, Organic Fruit Stem Cells",
        "url": "https://juicebeauty.com/products/stem-cellular-anti-wrinkle-booster-serum",
    },
    {
        "name": "Pai Skincare Rosehip BioRegenerate Oil",
        "brand": "Pai Skincare",
        "price": 44,
        "concerns": ["Dryness", "Redness", "Fine Lines"],
        "certified": "COSMOS Organic",
        "key_actives": "CO2 Extracted Rosehip Fruit & Seed Oil",
        "url": "https://www.paiskincare.us/products/rosehip-bioregenerate-oil",
    },
    {
        "name": "Mad Hippie Triple C Night Cream",
        "brand": "Mad Hippie",
        "price": 38,
        "concerns": ["Dryness", "Dullness", "Fine Lines"],
        "certified": "Clean / Botanical",
        "key_actives": "3 Forms of Vitamin C, Reishi, Ceramides",
        "url": "https://madhippie.com/products/triple-c-night-cream",
    },
    {
        "name": "Cocokind Resurrection Polypeptide Cream",
        "brand": "Cocokind",
        "price": 27,
        "concerns": ["Dryness", "Fine Lines"],
        "certified": "Clean / Plant-Derived",
        "key_actives": "Plant Peptides, Squalane, Resurrection Plant",
        "url": "https://www.cocokind.com/products/resurrection-polypeptide-cream",
    },
]

SAMPLE_GREENWASHED_INCI = (
    "Aloe Barbadensis Leaf Juice*, Butyrospermum Parkii (Shea) Butter*, "
    "Glycerin*, Simmondsia Chinensis (Jojoba) Seed Oil*, Cetearyl Alcohol, "
    "Lavandula Angustifolia (Lavender) Oil*, Bakuchiol, Tocopherol, "
    "Phenoxyethanol, Parfum (Fragrance), Linalool"
)


def audit_ingredients(inci_text: str):
    """Deterministically scans an INCI ingredient list for red flags and sensitizers."""
    cleaned = inci_text.lower()
    tokens = [t.strip(" *().") for t in re.split(r"[,;\n]+", cleaned) if t.strip()]

    red_flags_found = []
    sensitizers_found = []

    for token in tokens:
        for flag, reason in RED_FLAG_INGREDIENTS.items():
            if flag in token:
                red_flags_found.append(f"**{token.title()}**: {reason}")
        for sens, reason in BOTANICAL_SENSITIZERS.items():
            if sens in token:
                sensitizers_found.append(f"**{token.title()}**: {reason}")

    return list(dict.fromkeys(red_flags_found)), list(dict.fromkeys(sensitizers_found)), tokens


def filter_catalog(concerns: list, max_budget: int):
    """Deterministically filters verified products by concern and budget."""
    matches = []
    for item in VERIFIED_CATALOG:
        if item["price"] <= max_budget:
            if not concerns or any(c in item["concerns"] for c in concerns):
                matches.append(item)
    return matches


def generate_ai_verdict(concerns, max_budget, fragrance_free, inci_text, red_flags, sensitizers, matches):
    """Uses LLM only to synthesize deterministic findings into a fast, scannable verdict."""
    if not client:
        return (
            "⚠️ **Demo Fallback (No `OPENAI_API_KEY` found in `.env`):**\n"
            "- **Label Audit:** Deterministic scan completed above. Red flags indicate non-organic synthetics.\n"
            "- **Top Pick:** Review the verified organic matches filtered for your budget below.\n"
            "- **AM/PM Order:** Apply water-based serums first, then seal with your organic facial oil or cream."
        )

    match_summary = "\n".join(
        [f"- {m['name']} (${m['price']}, {m['certified']}): {m['key_actives']}" for m in matches]
    ) or "No catalog products matched that exact budget."

    prompt = f"""
You are CleanShelf Match, a concise skincare advisor for a busy woman aged 45-60 who values certified organic ingredients and fast shopping.

User Profile:
- Skin Concerns: {', '.join(concerns) if concerns else 'General hydration & healthy aging'}
- Max Budget: ${max_budget}
- Strictly Fragrance/Essential-Oil Free: {fragrance_free}

Deterministic Label Audit Results (DO NOT contradict these facts):
- Pasted INCI Label: {inci_text if inci_text else 'None pasted'}
- Synthetic Red Flags Detected: {red_flags if red_flags else 'None'}
- Natural Botanical Sensitizers Detected: {sensitizers if sensitizers else 'None'}

Verified Catalog Matches (ONLY recommend from this list):
{match_summary}

Write a crisp, 3-bullet response (max 120 words total):
1. **Verdict on Pasted Label:** Pass or Fail based strictly on the red flags/sensitizers above.
2. **Best Verified Match:** Pick the single best product from the Verified Catalog Matches and explain why it fits her skin.
3. **30-Second AM/PM Order:** Exact step-by-step order to use it.
"""

    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )


# --- STREAMLIT UI ---

st.title("🌿 CleanShelf Match")
st.caption("60-second organic skincare label audit & verified product matcher for mature skin.")

with st.container(border=True):
    st.subheader("1. Your 30-Second Skin Profile")
    col1, col2 = st.columns(2)
    with col1:
        concerns = st.multiselect(
            "Primary Skin Goals",
            ["Dryness", "Fine Lines", "Redness", "Dullness"],
            default=["Dryness", "Fine Lines"],
        )
        max_budget = st.slider("Max Budget per Product ($)", 25, 120, 60, step=5)
    with col2:
        fragrance_free = st.checkbox("Strictly Essential-Oil & Fragrance Free", value=True)
        existing_actives = st.selectbox(
            "Currently using any strong actives?",
            ["None", "Retinol / Tretinoin", "AHA / Glycolic Acid", "Vitamin C"],
        )

    st.subheader("2. Check a Product Label (Optional)")
    if st.button("Load Sample 'Greenwashed' Cream Label"):
        st.session_state["inci_input"] = SAMPLE_GREENWASHED_INCI

    inci_text = st.text_area(
        "Paste INCI ingredient list from any product page:",
        value=st.session_state.get("inci_input", ""),
        height=90,
        placeholder="e.g., Aloe Barbadensis Leaf Juice*, Simmondsia Chinensis Seed Oil*, Parfum...",
    )

if st.button("Run 60-Second Clean Audit", type="primary", use_container_width=True):
    red_flags, sensitizers, tokens = audit_ingredients(inci_text)
    matches = filter_catalog(concerns, max_budget)

    with st.spinner("Auditing INCI ingredients and matching verified organic formulas..."):
        verdict = generate_ai_verdict(
            concerns, max_budget, fragrance_free, inci_text, red_flags, sensitizers, matches
        )

    st.session_state["results"] = {
        "red_flags": red_flags,
        "sensitizers": sensitizers,
        "matches": matches,
        "verdict": verdict,
        "existing_actives": existing_actives,
        "fragrance_free": fragrance_free,
    }
    st.session_state["approved"] = False

# --- DISPLAY RESULTS & HUMAN-IN-THE-LOOP GATE ---

if "results" in st.session_state:
    res = st.session_state["results"]
    st.divider()
    st.subheader("3. Deterministic Ingredient Audit")

    if res["red_flags"]:
        st.error("🚨 **Red-Flag Non-Organic / Irritating Ingredients Caught:**")
        for rf in res["red_flags"]:
            st.markdown(f"- {rf}")
    else:
        st.success("✅ **Zero Synthetic Red Flags Detected** in pasted label.")

    if res["sensitizers"]:
        st.warning("⚠️ **Natural Botanical Sensitizers Found (Check Sensitivity):**")
        for s in res["sensitizers"]:
            st.markdown(f"- {s}")

    st.subheader("4. AI Routine & Match Summary")
    st.markdown(res["verdict"])

    # --- MANDATORY HUMAN CHECKPOINT ---
    st.divider()
    with st.container(border=True):
        st.subheader("🛑 Human Check: Ingredient & Sensitivity Sign-Off")
        st.write(
            "Even 100% organic botanicals (like lavender, citrus oils, or bakuchiol) can irritate mature, "
            "sensitive skin or clash with existing actives. Review the flags above before unlocking purchase links."
        )

        if res["existing_actives"] != "None":
            st.info(
                f"**Routine Conflict Note:** You noted you currently use **{res['existing_actives']}**. "
                "Introduce new botanical actives on alternate nights first."
            )

        reviewed = st.checkbox(
            "I have reviewed the flagged ingredients and routine notes for my personal sensitivities."
        )

        if st.button("Approve & Unlock Verified Buy List", disabled=not reviewed):
            st.session_state["approved"] = True

    # --- GATED OUTPUT (Only unlocked after human sign-off) ---
    if st.session_state.get("approved"):
        st.success("🎉 **Approved! Verified Organic Matches Unlocked:**")
        if not res["matches"]:
            st.write("No products in the verified catalog matched that exact price cap—try raising your budget slider.")
        for m in res["matches"]:
            st.markdown(
                f"- **[{m['name']}]({m['url']})** — **${m['price']}** ({m['certified']})  \n"
                f"  *Key Actives:* {m['key_actives']}"
            )
