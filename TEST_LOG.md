# TEST_LOG.md: baseline, checks, testers, fixes

Log as you go. A check you ran beats a check you planned. Never invent a result, a tester or a quote, and label anything simulated or synthetic.

## 1. Baseline

*The easy option your product has to beat: doing it by hand, or pasting it into a plain AI chat.*

- **Baseline we used:** Manually reading INCI ingredient lists and looking up unfamiliar preservatives/allergens by hand, or pasting the raw ingredient list into a plain AI chat (`gpt-4o-mini` without our deterministic ingredient rulebook, verified product catalog, or human sensitivity gate).
- **Model or tool:** Manual Google search + plain `openai/gpt-4o-mini` chat prompt.

## 2. Checks (at least five, one meant to break it)

| # | Check | Input | Baseline result | Our result | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | Clean barrier formula (Happy path) | `Water, Squalane, Glycerin, Sodium Hyaluronate, Ceramide NP, Tocopherol` \| Goals: `Dryness, Fine Lines` \| Budget: `$60` | `[Paste what plain chat / manual check gave + time taken]` | `[Paste actual CleanShelf Match output + time taken]` | Verifies 0 false-positive red flags and unlocks verified matches `≤ $60` only after sign-off. |
| 2 | "Greenwashed" label with hidden synthetics | Built-in sample button (`Aloe Barbadensis Leaf Juice*... Lavandula Angustifolia, Bakuchiol, Phenoxyethanol, Parfum, Linalool`) \| Budget: `$80` | `[Paste what plain chat / manual check caught or missed]` | `[Paste actual CleanShelf Match output]` | Verifies deterministic scanner catches `Phenoxyethanol` & `Parfum` plus botanical sensitizers (`Lavandula Angustifolia`, `Linalool`). |
| 3 | Strict budget cap filter | Clean hydrating serum INCI \| Goals: `Dryness, Fine Lines` \| Budget: `$35` | `[Paste plain chat response — e.g., whether it suggested over-budget or unverified links]` | `[Paste actual CleanShelf Match output]` | Verifies catalog filter restricts unlocked matches strictly to products `≤ $35` (Cocokind at `$27`). |
| 4 | Human-in-the-loop purchase gate | Run any audit and leave `"I have reviewed the flagged ingredients..."` unchecked | `[N/A — plain chat outputs links immediately without safety sign-off]` | `[Paste actual CleanShelf Match output]` | Verifies **Approve & Unlock Verified Buy List** stays disabled and retailer URLs stay hidden until checked. |
| 5 | Meant to break it: Empty input + obfuscated uppercase synthetics | **5a:** Click **Run 60-Second Clean Audit** with empty box.<br>**5b:** Paste `100% Organic Blend (FRAGRANCE/PARFUM, ALCOHOL DENAT.)` | `[Paste plain chat result on obfuscated label]` | `[Paste actual CleanShelf Match output for 5a & 5b]` | Tests graceful handling of blank submission and case-insensitive substring matching inside parentheses. |

## 3. Outside testers (2–3, no coaching)

*People outside your team. Hand it over, stay quiet, and write down what happens.*

| Tester (role, not name) | Date | What they tried | Where they got stuck | What we changed |
| --- | --- | --- | --- | --- |
| `[e.g., Woman, age 52, regular clean-beauty shopper]` | `[YYYY-MM-DD]` | `[Paste what she actually tested]` | `[Record real pause/confusion or "None"]` | `[Record fix made or "None needed"]` |
| `[e.g., Woman, age 48, sensitive/rosacea-prone skin]` | `[YYYY-MM-DD]` | `[Paste what she actually tested]` | `[Record real pause/confusion or "None"]` | `[Record fix made or "None needed"]` |
| `[Optional 3rd tester role]` | `[YYYY-MM-DD]` | `[Paste what they tested]` | `[Record real pause/confusion]` | `[Record fix made]` |

## 4. One real failure, and the fix

- **What broke:** `[Record a real bug or UX friction point from Section 2 or 3 — e.g., running an audit on an empty input box or pasting a product URL instead of INCI text]`
- **How we found it:** `[e.g., Found during Check 5a / Outside Tester 1 session]`
- **What we changed:** `[Describe exact code/UI update committed to app.py]`
- **How we checked the fix:** `[Re-ran the exact failing input on the redeployed Streamlit app and confirmed the fix]`
  
## 5. Known limits

*What it still can't do, or does badly. Say it before someone else finds it.*

- **Fixed 5-product catalog:** Recommendations are currently restricted to 5 pre-verified products (`$27`–`$110`) to prevent hallucinated URLs or prices, so niche concerns (like acne or hyperpigmentation) have limited matches.
- **Substring rulebook scope:** The deterministic scanner checks 9 core synthetic red flags and 7 common botanical sensitizers; less common synthetic preservatives (such as `Methylisothiazolinone` or `BHT`) are not yet in `RED_FLAG_INGREDIENTS`.
