# INTENT.md: one-page product brief

Keep it to one page. Write it first, then update it when testing changes your mind.

**Product:** [CleanShelf Match] · **Team:** [Madeline Xu] · **Product Page:** [Link]

## 1. Who is it for?
This is for Yaya, a middle aged woman who cares so much about mental wellness and skincare. 
Will reach her through text message/call.


## 2. Their workflow today, and with your product
Before my product, it took Yaya 1 hour to find the right skincare product, as some were too expensive or had toxic ingredients in them. Using a plain AI Chatbot didn't work well either, as it provided her with fake links and she had to type long prompts.
After my product, it only took her 10 minutes to find the right skincare product for her as the user only needs to select 2-3 preferences and the code will filter a catalog of real organic skincare products by price, skin concern, and certified organic status so it never hallucinates fake products or broken links.

## 3. Your core claim
For busy women aged 45–60 shopping for clean, organic anti-aging skincare, CleanShelf Match cuts product research time from 30+ minutes of decoding fine-print INCI ingredient labels down to under 60 seconds—delivering a verified, irritation-checked product match without the greenwashing or hallucinated recommendations of a plain AI chatbot.

## 4. Why not just use a plain AI chat?
Instead of relying on an LLM's memory—which often overlooks trace irritants or misreads chemical names—Python code checks every INCI ingredient against a strict exclusion rulebook (flagging synthetic fragrances, silicones, parabens, and conflicting actives) and verifies concentration order so "hero" organic botanicals aren't just trace fillers at the bottom of the label. Recommendations are filtered deterministically from a pre-verified catalog of real, certified-organic products (e.g., USDA Organic or COSMOS-certified) matching her budget and skin concerns, ensuring every link and price is real.

## 5. Where a person checks the AI
Before CleanShelf Match unlocks the final shopping list, retailer purchase links, or saved AM/PM routine, the app pauses at a mandatory Ingredient & Sensitivity Sign-Off Checkpoint where the user must review and approve the AI's findings: Even 100% organic ingredients—such as citrus essential oils, lavender, or potent plant-derived actives like bakuchiol—can trigger redness or irritation in mature, sensitive skin. The UI surfaces any flagged botanicals or active ingredients alongside the AI's plain-English compatibility summary, requiring the user to check "I have reviewed these ingredients for personal allergies/sensitivities" before proceeding. If the user is adding a new product to an existing regimen, the screen highlights potential active overlaps (e.g., combining exfoliating fruit acids with a retinoid alternative) and asks the user to confirm whether they want to swap out an existing step or keep both.

## 6. What one run costs
- **Cost per run:** ~$0.0002 per audit (~$0.0016 across 10 benchmark runs; ~$0.04 total for 50 users running 5 audits each)
- **Model & pricing used:** `gpt-4o-mini` ($0.15 / 1M input tokens, $0.60 / 1M output tokens)
- **How we measured it:** Calculated exact prompt + INCI label input (~450 tokens) and capped 3-bullet output (~160 tokens), then verified against API usage logs across 10 real product audits on our live Streamlit app. Deterministic ingredient scanning and catalog filtering run locally in Python for $0.00.

## 7. Your first 50 users

(Users 1–15): Start with my target user, her friends, and mothers/aunts/faculty in the NYU community who actively buy clean skincare at Whole Foods, Credo Beauty, or Sephora. Share a QR code / direct link and ask them to test it while scanning one item currently in their bathroom cabinet. 
(Users 16–35): Stand outside or post flyers with a QR code near clean-beauty and organic grocery hubs in Greenwich Village/SoHo (e.g., Credo Beauty on Prince St., Whole Foods Union Square, and local Pilates/yoga studios) offering a "60-Second Organic Label Check" while they shop.
(Users 36–50): Post a short before-and-after demo (showing a "greenwashed" moisturizer caught by the tool) in Facebook groups and subreddits dedicated to clean beauty and skincare over 45 (e.g., r/30PlusSkinCare, Clean Beauty Over 40 Facebook groups), inviting members to test their favorite serum for free.

## 8. Not building (yet)

-Users click out to verified retailer links rather than paying inside our app, avoiding payment processing, inventory syncing, and return liability.
-Users paste ingredient text or pick from our verified catalog instead of building real-time mobile camera OCR, which adds latency and lighting-based recognition errors.
-No login wall or database persistence yet—keeping the experience zero-friction so a shopper gets an answer in under 60 seconds without creating a password.

## 9. Riskiest assumption
Busy women aged 45–60 will actually take 15 seconds to copy-paste an ingredient list (or select their preferences) on their phone while shopping, rather than just trusting the "Organic / Clean" badge on the front of the bottle or asking a store associate.
Testing: Give 3 uncoached target users a real product bottle/webpage and ask them to decide whether to buy it using CleanShelf Match—measuring whether they complete the paste-and-approve flow in under 60 seconds without quitting or needing help.
