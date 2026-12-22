# Accuracy audit brief (shared by all reviewers)

You are auditing an unofficial Zcash (ZEC) investor-relations website for factual accuracy. Today is 2026-12-21. The owner has seen errors and wants the site 100% accurate. Do NOT edit any files; report only.

Where things are:
- Source pages: /Users/qiaowang/Work/zcash-ir/src/pages/<page>.html. `{{f:key}}`, `{{fv:key}}`, `{{fs:key}}` insert values from /Users/qiaowang/Work/zcash-ir/data/facts.json. `{{src:ID,...}}` are citations whose URLs are in /Users/qiaowang/Work/zcash-ir/data/sources.json.
- Rendered pages (what readers see, with facts filled in): /Users/qiaowang/Work/zcash-ir/site/<page>.html. Read these for the actual wording.
- Live figures (elements with data-live, or filled by inline <script>) come from APIs at page load; check that the LABELS, units and any computation in the inline script are correct (e.g. a percentage computed over the right denominator, a date in the right timezone), not the live value itself.
- Previous fact-check notes: /Users/qiaowang/Work/zcash-ir/research/factcheck-2026-12-21.md (items already fixed or verified there need only a quick re-check).

Method:
1. List every concrete, checkable claim on your pages: numbers, dates, percentages, block heights, names and roles of people and organisations, product names, what a ZIP or upgrade does, exchange/wallet support, "first/only/largest" claims, and causal claims ("X happened because Y").
2. Verify each one. Prefer primary sources: zips.z.cash and the zcash/zips GitHub repo, official org blogs (zfnd.org, electriccoin.co / zodl, shieldedlabs.net, zcashcommunitygrants.org), forum.zcashcommunity.com, SEC EDGAR, exchange announcements, block explorers. For each {{src}} on a claim, check that the cited page actually supports it.
3. Also check internal consistency: the same fact stated differently on two pages, or a page contradicting facts.json.
4. Flag wording that overstates certainty (e.g. a plan stated as done, an estimate stated as exact).

Report format (be concise; quotes from web pages under 15 words):
### WRONG / STALE
For each: `page | exact current text (short, copy-pasteable) | correct statement | source URL | confidence (high/med/low)`
### UNSUPPORTED (no source and could not verify, or cited source does not back it)
Same format; suggest a safe rewording or removal.
### INCONSISTENT
Claims that disagree across pages or with facts.json.
### OK
One line: number of claims checked and found correct.

Do not report style issues. Do not invent corrections: if you cannot confirm the right value, say UNVERIFIABLE rather than guessing.
