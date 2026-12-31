# Backlog

Working list for continuous iteration. Take the top unchecked item, ship it, verify in a browser at 1280px and 390px, then commit and deploy. Add new ideas as they come up.

## IR best-practice pass (user, 22 Dec: "professional like the best public companies, and crypto-native / cypherpunk"; models: Etsy US 2026 and Unilever EU 2026 best-IR-website winners)
- [x] Chain strip: live node-style status line (block, NU8, block time, shielded %) in mono, merged with a short disclaimer, every page (22 Dec)
- [x] verify.html (22 Dec): Zebra RPC setup + one command + field-by-field table with our live figures and a sum check. "Verify it yourself": for each headline metric, the node RPC call / explorer link that proves it (supply, pools, lockboxes, PQ) — the crypto-native answer to audited numbers
- [x] Pool split component (user, 22 Dec: "can't easily find transparent vs shielded pools"): live bar + per-pool ZEC/% on home (under headline stats) and top of Network; links to tokenomics#pools and verify
- [x] research.html (22 Dec): 7 reports (Galaxy ×2, Grayscale, CoinDesk Research ×3, Allium) with disclosed interest + access. Upkeep: add CoinDesk monthly each month; Blockworks/Pine Q-reports if a public page can be checked. Research coverage (analyst-coverage analogue): independent research on ZEC with publisher, date, link; no ratings or price targets reproduced
- [x] history.html (22 Dec): any date since 29 Oct 2016 vs today, 7 presets, ?d= deep link, CSV. Historical data lookup (Etsy "Historical Data"): pick a date → close price, market cap, supply, shielded share; CSV
- [x] (22 Dec) home hub: quarter report, holder update, factsheet PDF, data/history + research link. Latest results hub on home (Unilever/Etsy): current quarter's report, fact sheet PDF, holder update, data download in one card
- [x] (22 Dec, home "Six reasons for caution") "Reasons to own / reasons to worry" equity-story block on home (Unilever "Five reasons to invest", balanced with risks)
- [x] (22 Dec) build-time: every 'block/height N' in body text, live heights and the upgrade table set in mono, tabular figures. Monospace treatment for on-chain values (heights, addresses, tx ids) site-wide

## Priorities (user, 21 Dec): improve the site, not just refresh data
Each iteration should ship a visible, substantive improvement: new investor content, a sharper design, or a better first impression. Data upkeep happens in the hourly job.

## Big improvements (ranked by investor value)
- [x] (analyst review 23 Dec) Miner economics on network#hashrate: miner revenue/day, hashprice, fees as % of miner income (live.json)
- [x] (23 Dec: OI ÷ −2% depth shipped; perp volume/basis/Binance funding still open) (analyst review) Derivatives: perp volume vs spot, basis by venue, OI ÷ ±2% depth; Binance funding via CoinGecko /derivatives (verify units)
- [x] (23 Dec: activity chart shipped; MVRV not added) (analyst review) Coin Metrics community: daily active addresses, TxCnt, transparent-only MVRV with caveat, peers
- [x] (analyst review, shipped 23 Dec as a 24h column in 'This week in numbers' + phone card layout) Daily monitor strip: 24h/7d changes for price, ZEC/BTC, OI, funding, depth, net shielded flow, lockboxes, ETF ZEC
- [ ] EVERY iteration (user, 23 Dec): `gh pr list -R zecdesk/zecdesk` — review robustus's fork PRs (verify sources/figures, scan for scripts/trackers), merge locally resolving conflicts, build, Chrome-check, deploy. 23 Dec: #1 report quarter baselines + lockbox/grant split, #2 Ironwood in-place/balance-proof wording — both merged
- [x] DONE 24 Dec: user approved; PR #3 merged 24 Dec ~14:50 UTC, fact-check fixes pushed after. OPEN DESIGN QUESTIONS for user/robustus (don't change unilaterally): 'Why now?' framing, '× current cap' button, removed caution block, carbon-budget mention, rank-1y mixes CoinGecko/CMC (CMC page scrape). Was: HOLD (user, 23 Dec): robustus's upcoming home-page sweep PR (newbie-focused, 'why Zcash is special') — review and comment only, do NOT merge until the user approves; don't edit src/pages/index.html meanwhile. Daily cloud task updated with the same hold.
- [ ] From ≈30 Dec (7+ days in data/archive/depth.json): chart total ±2% depth over time on invest#mktCard (markets.json depth_hist)
- [x] (22 Dec) Independent investor-eye review: 5 cross-page contradictions fixed (hashrate baseline, premine/Founders' Reward on home, ZODL raise month, review dates, FAQ shielded share)
- [x] (22 Dec: client-side tooltips already existed; added NU8, Epoch, TEX entries) Glossary auto-linking at build time: first use of each glossary term per page links to glossary anchor (+ title tooltip); add ids to all glossary rows; add missing terms (Zakura, Epoch, ZODL, NU8/NU9)
- [x] (22 Dec, partial: alert moved under the pool split; coming-up already capped at 3) Home order: slim Sapling banner at top; 'Start here' + 'ZEC in 60 seconds' right after KPIs; 'Coming up' trimmed to next 4–5 dates (full list on calendar)
- [x] (22 Dec) Static fallbacks: build-time snapshot of live values (from site/data/live.json at build) into data-live spans with 'as of' so crawls/prints/link previews aren't dashes
- [x] (22–23 Dec: Signal renamed; changelog.html split out; menu already groups reports vs news, no hub needed) Navigation: group results pages under one Reports hub; rename 'Signal' → 'News & voices'; move the git-hash changelog off About into a plain 'Changelog' page
- [x] (22 Dec) Market depth: ±2% order-book depth by venue from CoinGecko tickers (cost_to_move_up/down_usd) on invest#markets, with caveats
- [x] (22 Dec) es/pt/tr: 4-question FAQ (privacy default, premine, EU AMLR, quantum + Sapling), localized 'link to this answer'; roadmap open commitments: NU9 recovery
- [x] (22 Dec) guide#nu8 Sapling: tools to move out now (Zkool video, Argos rescue wallet), zcashd-export warning; FAQ#dec22; debate#tech Anthropic note both sides
- [x] (22 Dec) Events: optional end date (home shows 'open now' while a window runs; ICS spans the window); day labels by UTC calendar day (was 'today' for tomorrow); es/pt/tr Sapling notice
- [x] (22 Dec) Sapling proposal carried into deck (Next 90 days), factsheet (Post-quantum row) and report Q4 timeline
- [x] (22 Dec) network#sapling-exit: live Sapling balance, change since NU8, days to proposed 12 Jan pause, 2026 chart; FAQ/roadmap/governance notes on the proposal
- [x] (22 Dec) Sapling withdrawal-pause proposal (forum t/60414, 21:02 UTC): home alert, guide#nu8 en/es/pt/tr, risks#sprout, calendar (polls 23 Dec–5 Jan, 12 Jan), holder update + RSS
- [x] (22 Dec) Independent check of today's additions: 2025 return 843→779% (year-end convention), energy vendor overlap, quorum wording, es/pt/tr wording
- [ ] SAPLING POLLS OPENED 23 Dec (ZF forum t/60477): wording updated everywhere 23 Dec ~17:30 UTC and tentative removed. STILL TODO: add the coinholder voting link + how-to-vote (governance #sapling-poll, faq, guide) when published. Then remove the 'polls opened/are open' rule from data/guard.json and reword pages that say only the ZCAP poll is confirmed open. Original checklist: remove "tentative" from data/events.json (this also lifts the 'polls run' build guard), add the link + how-to-vote, then reword 'scheduled' in: governance (#saplingpoll, no-voting-link note), index (alert; respect robustus PR hold), es/pt/tr (alert), guide/guide-es/guide-pt/guide-tr, faq (Sapling answer), network (exit tracker intro), report (Q4 events), debate (#governance footer), deck (5 Jan line), factsheet (PQ row), calendar (event text). Add a holder-update point + corrections entry not needed (not a correction). 23 Dec
- [ ] Sapling pause: track poll results (5 Jan), ZIP number, node releases, miner signalling; update alert/guide/risks/calendar; remove home alert after 12 Jan or if dropped
- [x] (22 Dec) factsheet: Performance (USD) row, last 3 calendar years ZEC vs BTC, live; full-site overflow sweep at 1024/820/600/390 (31 pages): clean
- [x] (22 Dec) es/pt/tr: open-vote notice (deadline, wallets, never send ZEC) linking to governance#howtovote
- [x] (22 Dec) Header overflowed 4–47px at 1141–1280px viewports with classic scrollbars (search button squashed): tighter gaps 1181–1360px, menu breakpoint 1140→1180px
- [x] (22 Dec) valuation#yearly: calendar-year returns 2017–YTD, ZEC vs Bitcoin and ZEC priced in BTC, computed live from daily closes
- [x] (22 Dec) governance#howtovote: 3-step guide for the Q4 vote (Zodl/Vizor/Zkool, snapshot eligibility, Accept/Reject/Lower/Abstain, two polls 23+32), scam warning; fixed the 'step-by-step guides' overclaim on the forum link
- [x] (22 Dec) Energy/ESG: network#energy + FAQ — MiCA disclosure 322,297,411.65 kWh/yr (Crypto Risk Metrics, 25 Dec 2025, via CheckSig) and hashrate now ≈4.9× that period's average
- [x] (22 Dec) OKX MiCA report (5 Aug 2026, read in browser): same 322.3 GWh figure; added with Bitcoin comparison (≈480×). Corrected the unconfirmed '24 Dec 2025 period' wording (now vs calendar-2025 hashrate)
- [x] (22 Dec) invest#etfWeeks: last 8 weeks of net change in ZEC held by ZCSH (from the daily series; fits at 390px)
- [x] (22 Dec) Holder guides EN/ES/PT/TR: conditional Ironwood recovery, dated freeze draft, why leaving Sapling/Orchard first is safer (not designed for recovery)
- [x] (22 Dec) Quantum recovery wording made conditional everywhere it read as a guarantee (roadmap#pq, risks mitigation, glossary); freeze draft dated; correction logged + guard
- [x] (22 Dec) FAQ 'Is Zcash quantum-safe?': emergency-freeze draft (20 Dec) and conditional Ironwood recovery, linked to the risk factor
- [x] (22 Dec) a11y sweep of all 32 pages: only issue = unlabeled site search input (aria-label added); FAQ hits were collapsed-details false positives
- [x] (22 Dec 22:55) note 000012-pq-zcash is published (my earlier listing was incomplete): added to research, report Q4, holder update with The Block's price-timing report. Was: Watch github.com/anthropics/crypto-notes for note 000012-pq-zcash (linked from 000001 but not published as of 22 Dec 20:30 UTC; X posts quote it calling Zcash's cryptography 'perhaps the most sophisticated ever deployed'). If published: add to research.html + quantum section, quoting the primary text only
- [x] (22 Dec) Share images regenerated with casezcash.com (32 cards + fallback); sitemap/robots/RSS/ICS checked (RSS GUIDs and ICS UIDs unchanged)
- [x] (22 Dec) Custom domain casezcash.com (user bought on Cloudflare): 4 A + www CNAME, DNS only; Pages cname set; CNAME written by build; all absolute URLs, 404 base and print footer moved; calendar UIDs kept so subscribers don't get duplicates
- [x] (22 Dec) HTTPS enforced on casezcash.com. Optional later: consider Cloudflare proxy (needs SSL mode Full)
- [x] (22 Dec) News: cross-posted items (same title, same week, e.g. ZecHub newsletter + video) listed once with 'also on <channel>' (update.py merge; index + signal renderers)
- [x] (22 Dec) network#poolHist: marks for Ironwood launch (28 Jul) and NU8 Sapling closure (17 Dec), event dates cited
- [x] (22 Dec) Translations: pt-BR now matched (number formats were still US on pt pages); 'last reviewed' = hourly build date replaced by the page's last content change, localized; data-status label translated
- [x] (22 Dec) fact-check of 22 Dec diff: 6 fixes (ZCSH Dec dip wording ×2, Ironwood recovery conditional, fee pledge date/scope, es/pt/tr payout wording + local number formatting site-wide on those pages, data.html wording); logged + guarded
- [ ] Check Actions run history each iteration (`gh run list --workflow refresh.yml`); fix repeated failures
- [x] (22 Dec) data page: zcsh-zec-daily.csv (82 trading days, derived estimate, method linked)
- [x] (22 Dec) ETF rebound since 20 Nov low (≈526,800 → 566,995) added to FAQ why-down, debate bear row, invest outflows card
- [x] (22 Dec) invest ETF tracker: daily ZEC held by ZCSH since listing (Grayscale spreadsheet, user-approved download; shares × ZEC/share with fee add-back; validated vs 10-Q 30 Sep and 2 Nov cover)
- [ ] Refresh assets/data/zcsh-daily.json (user gave a STANDING OK on 24 Dec to download Grayscale's ZCSH spreadsheet, daily if possible). etfs.grayscale.com returned 429 to automated requests on 24 Dec: don't work around it; retry once per session/day and skip if blocked. Cloud sessions can't reach it. 25 Dec 10:0x UTC: still 429, skipped. 26 Dec 00:0x UTC: still 429, skipped. 27 Dec 00:0x UTC: still 429, skipped.
- [x] (22 Dec) risks: emergency-freeze draft ZIP merged 20 Dec — scope (quantum only), no date, adopt-by-config, recoverability (freezedraft)
- [ ] Watch the freeze draft + Sapling pause (forum t/60414; still no ZIP PR for the 12 Jan pause as of 23 Dec; related draft #1582 "close Sapling/Orchard to note creation" now on risks): ZIP number assigned / any restriction announcement → update risks + calendar
- [x] (22 Dec) calendar: 'By 25 Aug 2027 Grayscale's ZCSH fee-reinvestment pledge runs out' (zcsh424, gsadblitz); RSS feed validated (60 items)
- [x] (22 Dec) report Q3: Ironwood migration (≈3.99M ZEC by 27 Sep; Orchard 3.77M→0.38M; shielded 4.38M→4.89M, ZecHub)
- [x] (22 Dec) report Q2: '4–14 Jun' aftermath of the Orchard disclosure (≈42% drop, ≈790K ZEC out of Orchard)
- [x] (22 Dec) report Q4 events: 16 Oct Q3 grants paid (≈7,321 ZEC at $1,146.09, matches $8.39M; ≈70,863 left)
- [x] (22 Dec) deck slide 06: 'Now: fund holds ≈70,863 ZEC on-chain vs ≈$5.87M requested in Q4' (fact ccf_fund; deck gates pass)
- [ ] After Q4 results (29 Dec): update facts ccf_q3→latest round and ccf_fund
- [x] (22 Dec) es/pt/tr overviews: live coinholder-fund balance + 'pays only voted grants; every payout checkable on-chain'
- [x] (22 Dec) FAQ: 'Link to this answer' on every answer (copies the deep link)
- [x] (22 Dec) Search: fixed glossary indexing bug (used stale `page` var → only 1 entry; now 49 terms with #anchors); FAQ questions get stable ids at build (qa_ids) and open on deep link; h3[id] subsections indexed (e.g. #devmoney); 132 → 186 entries
- [x] (22 Dec) debate#governance: bull adds CCF ≈70,863 ZEC (live USD, ≈7× Q4 asks, payouts reconcile on-chain); bear adds ZEC-denominated funding / ZCG runway at today's price / lockboxes can't pay out
- [x] (22 Dec) risks#governance: funding is ZEC-denominated but grants are USD → live CCF USD value and ZCG price-scaled runway; links to tokenomics#devmoney
- [x] (22 Dec) tokenomics#devmoney: ZCG runway note: CoinDesk-reported ≈6 years at $1,300 & H1-2026 spend; live price-scaled figure (≈2.7 years at $591), labelled as our arithmetic
- [x] (22 Dec) tokenomics#devmoney: 'Development money today' table: CCF multisig, 12% lockbox, FDLDF (live ZEC + USD) and ZCG (91,453 Oct snapshot per CoinDesk/draft ZIP; ZCG funding address forwards everything, balance 0) with who can spend each
- [ ] After ZCG's NSM transfer (≈16 Jan): update the ZCG row (−50,000 ZEC, txid) on tokenomics#devmoney and the holders chart
- [x] (22 Dec) CCF ledger: every row labelled from FPF payout comments: 3 Feb = #1/#3/#7 ($63,941, 229.03 ZEC @ $279.19) + ≈207.7 ZEC = $58,000 FPF first-term fee (OpenZcash 'completed'); 14 Apr = Maya #19 ($45,000, 129.82 ZEC); total ≈$8.56M paid (OpenZcash $8.6M)
- [x] (22 Dec) governance CCF ledger reconciles: FPF paid Valar 1,049.6558 ZEC at $1,146.09 (issue #64; txids 419462ac/d1c811a2 = ledger's 16 Oct txs); $8.39M ÷ 1,146.09 ≈ 7,320.5 ZEC = 7,320.54 net outflow
- [x] (22 Dec) Homepage/calendar Q4 vote card: ≈$5.87M requested, fund holds ≈70,863 ZEC, link to the ballot breakdown (ics strips the link)
- [x] (22 Dec) Independent fact-check of today's claims: 0 wrong; applied: risks June-drop day labels (00:00 UTC = prior close; correction logged), ECC 14% attributed to CoinDesk's 24h window, Winklevoss passage is bracketed in the draft S-1 ('draft'), '27 of 54 grants ≤ $25K' now cited, nov42 title no longer claims ETF outflows
- [x] (22 Dec) verify.html: step 3 'Check the coinholder fund's balance' (Zebra getaddressbalance on t3ev37…, confirmed in Zebra source) + live comparison row; data.html documents ccf_bal/ccf_height
- [x] (22 Dec) roadmap open commitments re-checked: ZCG 50K→NSM still pending (due ≈16 Jan); Zodl Sapling→Ironwood: work items librustzcash #3483, android-sdk #76, swift-sdk #125 opened 8 Dec, open → cited in row
- [x] (22 Dec) network#pools chart: numbered event marks with dated legend (NU5 31 May 2022; Orchard bug made public 4 Jun 2026)
- [x] (22 Dec) network#pools: 'The June dip' note: after the Orchard disclosure, Orchard −790K and transparent +770K ZEC (2→14 Jun, ZecHub); shielded 5.12M→4.37M, recovery from late Aug via Ironwood. Grayscale $1M pledge re-checked: still $400K awarded
- [x] (22 Dec) FAQ#why-down ZEC/BTC since-peak figures now live from price files; homepage 'deep pullback' links to it
- [x] (22 Dec) FAQ#why-down: 'Why is ZEC so far below its 2026 peak?': ZEC −64% vs BTC −47% since 27 Sep (same feed), ZCSH 617,643→566,995 ZEC, Nov −41% on closes; coverage (KuCoin/BitcoinWorld, AI-assisted) only for the cited causes
- [x] (22 Dec) valuation#evmoves: 7-day ZEC vs BTC moves after 7 dated events (ECC exit, SEC close, Orchard disclosure 4 Jun, Ironwood, ZCSH, NU7, NU8), live from daily closes; NU8 row completes 24 Dec; 'timing, not cause' caveat
- [ ] (23 Dec: added Anthropic PQ notes, 22 Dec) Add new rows to leverage#evmoves when a major dated event happens (e.g. Q4 vote result 29 Dec)
- [x] (22 Dec) Price-claim audit vs CoinGecko closes/ZecHub history: ECC-exit drop now 'nearly 14% within 24 hours' (CoinDesk's window; The Block's 8% was undated, dropped from the cite); shielded ≈12% at start of 2025 confirmed (12.4%); tenfold and $1,650 already guarded
- [x] (22 Dec) risks: Orchard-disclosure drop corrected from 'more than 30%' to ≈42% on daily closes (4→7 Jun; correction + guard); holder concentration adds Bitwise S-1's 'cannot be fully observed' warning; mitigation narrowed to disclosed holders
- [x] (22 Dec) invest#pending + governance#votes: from the S-1s read in browser: Bitwise trust won't use shielded transactions, screens incoming ZEC, fee still blank; Winklevoss trust doesn't expect to vote in coinholder polls (needs shielded self-custody)
- [x] (22 Dec) ZCSH 424B3: silent on shielded use and coinholder voting; says shareholders "take no part in the management or control" → new FAQ 'If I hold ZEC through an ETF, do I get a say?'
- [x] (22 Dec) governance Q4 card: vote-counting rules from FPF's voting post (Reject and Lower Amount = no; skipping ≠ abstain)
- [x] (22 Dec) governance: CCF on-chain ledger (78,750 in; net −437 3 Feb, −130 14 Apr, −7,321 16 Oct = 70,863), from Zcash Explorer address page
- [ ] After Q4 payout (early Jan): add the payout row to the CCF ledger on governance
- [x] Blockchair 430 on 22 Dec was temporary (200 again within the hour); miners() already runs at most every 6 h
- [x] (22 Dec) tokenomics#holders: CCF multisig bar now live (was hard-coded 17 Dec); lockbox 84,490 + multisig 70,863 ≈ OpenZcash's 155,351 total
- [x] (22 Dec) Tokenomics CCF lockbox card: live multisig balance after grants paid
- [x] (22 Dec) Live Coinholder-Controlled Fund balance: multisig t3ev37… (ZIP 271) via Blockchair hourly → governance ballot block (70,863 ZEC ≈ $42.8M ≈ 7× the Q4 ask). Not OpenZcash's 155K figure, which adds the lockbox share that only an upgrade can release
- [x] (22 Dec) governance#votes: Q4 ballot breakdown, about $5.87M requested across 55 proposals by category (FPF review post), largest asks from FPF GitHub (ZODL $950K, Token Holder Voting $840K, mining lab $550K); half of 54 grants ≤ $25K
- [x] (22 Dec) Gemini row re-verified on gemini.com: shielded deposits since 24 Nov 2026 are the default; noted that Gemini's undated help article still says transparent only
- [x] (22 Dec) invest#custody: institutional custody table (Coinbase Custody, Anchorage = ZCSH custodians; BitGo and Fireblocks transparent-only per their own docs; Fireblocks' source-of-funds note on shielded inflows)
- [x] (22 Dec) Coinbase row: shielded deposits accepted, withdrawals transparent-only (Coinbase ZEC page text via search index; page redirects to Advanced Trade from here). Kraken: still no Kraken statement on shielded support (support search + web, 22 Dec)
- [x] (22 Dec) Gemini post-quantum steps: exchange table + FAQ 'after recent upgrades' (Gemini blog 11 Dec: fresh change addresses for Zcash/bitcoin; EconoTimes 20 Dec: withdrawals to NU8 post-quantum addresses, marked 'reported' — confirm on a Gemini page when one appears)
- [x] (22 Dec) Deploy gate scripts/deckcheck.py: fails if any deck slide clips its last bullet (tested: catches 7/10 at 30pt); linkcheck 231 links, 0 dead; factsheet PDF reviewed, no changes
- [x] (22 Dec) Deck PDF readability: slide bullets 16→19pt with more spacing (slides no longer half empty); on-screen 'Pool details' link hidden in print
- [x] (22 Dec) Investor deck PDF: sources slide no longer spills onto a 12th page (3 columns in print); deploy now stops if deck pages ≠ slides or the fact sheet is over 1 page
- [x] (22 Dec) Primary sources beside news-only citations: Binance's own 9 Jul 2025 tag-removal notice (invest), Zakura's GitHub README 'forked from Zebra' (governance, roadmap, report…): 10 citations
- [x] (22 Dec) Q3 2026 CCF grant amounts now cite FPF's results post (17 of 37 funded) and each approved application on FPF's GitHub (ZODL $1,950,000; Hornby $750K + $750K bonus; Valar $1,203,000, paid 16 Oct); the $8.39M total keeps its news source (not in the results post)
- [x] (22 Dec) Post-quantum Ironwood timeline (Jan–end Q1 2027) now also cites Grayscale's on-record interview with Jack Grigg, not only a news write-up: 13 citations in en/es/pt/tr + facts
- [x] (22 Dec) Research coverage: +3 Grayscale pieces read on grayscale.com (17 Dec post-quantum interview with Jack Grigg, 10 Dec 2027 Outlook naming Zcash 'the market leader' in financial privacy, 26 Oct 'How Zcash Keeps Innovating'); duplicate CoinDesk source merged
- [ ] research.html: add Blockworks Advisory's quarterly 'Zcash Token Holder Report' series (Q4 2025–Q3 2026; web pages app.blockworks.com/report/zcash-token-holder-report-q3-2026 etc., mirrored from messari.io) with date, author and WHO COMMISSIONED IT (disclosed-interest column). 24 Dec: app.blockworks.com returned 429; retry another day, don't add unverified.
- [ ] Weekly: check research.grayscale.com/reports (24 Dec checked: CoinDesk Dec monthly + Grayscale 17 Dec already listed; nothing newer found), coindesk.com/research, galaxy.com/insights for new Zcash research → research.html
- [x] (22 Dec) About page: corrections log shows latest 10, changelog latest 15, each with 'Show all'; filters and ?page= links show everything (phones 32k→11k px). Fixed: corrections page filter never hid rows on phones
- [x] (22 Dec) Source lists on phones: first 8 shown + 'Show all N sources'; any citation or #src- link to a hidden one opens the list and lands on it; print shows all
- [x] (22 Dec) Homepage on phones: 'Latest results' and 'Coming up' cards swipe sideways with the next card peeking (≈900px shorter page); desktop unchanged
- [x] (22 Dec) FAQ: 'What happens to my ZEC if an exchange delists it?' with Kraken India/UAE timelines from Kraken's own notices, self-custody, OKX re-listing
- [x] (22 Dec) Glossary usable as a reference: A–Z order and an anchor for every term (build), find box, tooltips' 'Glossary →' opens the exact term highlighted, stacked rows on phones
- [x] (22 Dec) Glossary +11 investor terms (ETF/ETP, SEC filings, AMLR, DFSA/VARA, Founders' Reward, Dev Fund, activation height, snapshot, finality, multisig, post-quantum), each sourced; tooltips appear site-wide
- [x] (22 Dec) Homepage price chart: 7D hourly view (data/price_7d.json, CoinGecko), fitted axis, hour-level tooltip
- [x] (22 Dec) Accessibility audits passed, nothing to fix: text contrast (min 4.92:1 across 16 pages) and keyboard nav menus (buttons, aria-expanded, Esc, skip link)
- [x] (22 Dec) Print/PDF of any page: compact sections, buttons and filters hidden, rows/answers/callouts never split, footer prints as light text with the community-run / not-advice disclaimer (factsheet and deck keep their own layouts)
- [x] (22 Dec) Content gaps from zero-result searches: FAQ 'Are there token unlocks or vesting schedules?' (live lockbox balance, NU6.1 precedent); search terms for scams (guide) and 2027 roadmap; no-match hint layout fixed. Still unanswered: energy use (no maintained primary estimate found), price predictions (out of scope)
- [x] (22 Dec) Site search quality: fixed pt-BR pages leaking into English results, hidden placeholders mislabelling homepage results, page-title/whole-word/keyword ranking (`search:` page meta), new FAQ 'Can I stake ZEC?'
- [x] (22 Dec) Signal feed relevance: optional per-feed `match` filter in data/feeds.json; personal accounts keep only Zcash posts (dropped 10 off-topic posts); disclosed on the page
- [x] (22 Dec) Cross-page consistency checks: halving block/date (arithmetic verified), mining concentration, 21Shares venues (2 pages fixed)
- [x] (22 Dec) Translation drift audit: ES/PT/TR overview pages synced with today's English fixes (Borsa Italiana; 'findings' not 'flaws'); guides already in sync; guards added
- [x] (22 Dec) ETF tracker: per-period change in ZEC held; fixed charts whose data tables never rendered (ETF + up to 5 network/valuation charts), sanity check added
- [ ] Weekly ZCSH holdings series (data/zcsh.json, appended from etfs.grayscale.com via browser each week from 28 Dec) → weekly flows chart on invest#etf
- [x] (22 Dec) 2026 annual review: full-year view in report.html#2026 (1 Jan vs today, year high/low, 12 sourced highlights, what to watch in 2027). Finalize after 1 Jan.
- [x] (22 Dec) Accessibility: proper heading outline on every page (build pass + lvN look classes), checked in sanity.py; visual diff unchanged
- [x] (22 Dec) Pool split localized (ES/PT/TR) and added to the translated overview pages
- [x] (22 Dec) Chart kit: end labels de-collide (pools chart Sapling/Orchard overlap)
- [x] (22 Dec) scripts/sanity.py: rendered-number checks gate every deploy (caught the backfill regression in test)
- [x] (22 Dec) 'On this page' subnav on Network and Valuation; ZEC/BTC chart 1Y/5Y/since-2017 + 1-year range bug fixed
- [x] (22 Dec) Nav: 'Reports & news' two-column menu (Results and reports | News and updates)
- [x] (22 Dec) data.html 'Follow and open data': RSS, webcal, changelog, JSON/CSV endpoint table, jq example (IR 'email alerts' analogue)
- [x] (22 Dec) documents.html: SEC filings, product docs, ZIPs by topic, protocol spec, incident reports. Upkeep: add new 8-K/10-Q/S-1 as filed
- [x] (22 Dec) Sparklines in home stat strip (price 90d, shielded 1y)
- [x] (22 Dec) 'This week in numbers' (7-day change: price, supply, each pool, PQ, NSM, hashrate) on network + updates
- [x] (22 Dec) Investor presentation deck.html: 10 slides from sourced facts + live data, deck.pdf built on deploy (16:9). Next: link from home results hub
- [x] (22 Dec) Return calculator on history.html: $X on any date → ZEC bought, worth today, same money in BTC
- [x] Bull vs bear case page: the strongest honest argument on each side, each point sourced, with "what would change our mind" signals
- [x] Homepage first-impression rework: sharper lede, audience buttons, "Start here" 4-step path (hero visual still to revisit in design polish)
- [x] Valuation page: market cap vs peers, mcap per shielded ZEC, fees and security budget (miner revenue per day), honest caveats; no price targets
- [x] Quarterly report page (2026 Q1–Q4): auto KPIs vs prior quarter, sourced events, what to watch, printable. Finalize Q4 after 31 Dec; add 2027-Q1 entry in January
- [x] Ecosystem map: teams, wallets, exchanges, bridges and integrations, with logos replaced by clean text tiles
- [x] Coinholder-vote tracker: open-vote countdown + 2026 turnout chart on Governance #votes (refresh when new votes open)
- [x] ETP tracker (Access #etf-tracker): ZCSH and other products' ZEC holdings over time from filings, fees compared
- [x] Guided "How to hold ZEC safely" (buy, withdraw to shielded, back up, viewing keys) with wallet comparison
- [x] Narrative charts: annotate key events on price and shielded-supply charts (NU launches, ETF launches, ECC exit)
- [~] Design polish pass vs z.cash (slices 1–3 done: bold burst, statement band, scroll reveal, type scale (22 Dec: 14 one-off sizes snapped to 9 steps), spacing audited (already 2 consistent section scales), phone QA of hero buttons (22 Dec); next: spacing rhythm, card variety): type scale, spacing rhythm, card styles, illustration/burst art variety, motion on scroll (no libraries)
- [x] Translations (ES, PT-BR, TR) — shipped ES + PT-BR overview pages (es.html, pt.html); TR and deeper pages later

- [x] Grouped dropdown navigation (The asset / Project / Invest / News), price ticker back on desktop

- [x] Per-page social share cards (scripts/og/make.py → assets/img/og/<page>.png; rerun when a page title changes)

- [x] Calendar: one-click .ics export (block-height events projected live)

- [x] Site search (header icon or '/'), section-level index incl. FAQ and glossary, generated at build

- [x] Home: "Since your last visit" strip (price, shielded, holder updates, news) from a local-only record

- [x] Valuation: ZEC/BTC relative-performance chart (hourly CoinGecko, archived)

- [x] Sources page: every cited source grouped by kind (primary vs reporting) with the pages citing it
- [x] Pruned 12 uncited entries from data/sources.json (134 left, all cited)

- [x] Full-site accuracy audit (6 reviewers, ~520 claims, ~60 corrections; research/factcheck-2026-12-21.md)
- [x] Valour Zcash SEK ETP added (issuer release). [x] DFSA verified from primary feedback statement: DIFC replaces explicit privacy-token ban with AML/suitability tests from 1 Jan 2027 (access, risks, debate, translations, calendar)

- [x] Link checker (scripts/linkcheck.py): 0 dead of 148; fixed 2 dead sources

- [x] Home 'Coming up' strip: next 3 events with live countdowns; calendar and home share data/events.json (vote close exact to 20:00 UTC; UTC dates)

- [x] Regression guard (data/guard.json): build fails if a corrected claim reappears; caught 3 leftovers on first run

- [x] Access: cost-of-holding calculator (fee drag by product, amount and years)

- [x] Fact sheet: one-page print layout; factsheet.pdf regenerated with live figures at every deploy

- [x] Network: migration-to-Ironwood tracker (legacy balance, Ironwood share, 30-day outflow); Sprout freeze sourced

- [x] Uncited-claims scan (41 numeric paragraphs without a citation): fixed multisig/lockbox wording, named Orchard finder per Blockhead, sourced Zcon7, ZF stewardship, Sprout freeze; live transparent share; removed unsourced ZCAP size and miner signalling

- [x] Access: where ZEC trades (24h spot volume by exchange and quote currency, CoinGecko, hourly)

- [x] About: changelog 'Corrections only' filter; footer links to about.html#corrections

- [x] Roadmap: 'Promised vs shipped' delivery record (9 targets vs block-timestamp actuals, 2025–2026, each quote verified)

- [x] ZCSH holdings refreshed from Grayscale fund page (566,995 ZEC, 21 Dec; −8.2% since Q3) across access, debate, factsheet, tokenomics, translations

- [x] Glossary: 7 terms added (halving, soft fork, coinbase tag, Arborist call, ZODL, Valar Group, Sovright), sourced; tooltips site-wide

- [x] Tokenomics: transparent-address concentration (top 1/10/100 balances, Blockchair, hourly) with ownership caveats

- [x] Debate scorecard: 'Where it stands' column (live shielded share and largest pool; sourced status for the rest)

- [x] Accessibility: WCAG AA contrast audit (scripts/contrast.js) over 9 pages; fixed dark-section labels (3.2→6.2:1), segment labels (2.6→7.4:1, auto-picked), invisible citations in white cards on dark sections

- [x] Performance: shared in-flight JSON requests (network page no longer downloads history.json twice, −133 KB)

- [x] Valuation: risk statistics (annualized volatility vs BTC, correlation, max drawdown, ±10% days), computed live from daily closes

- [x] Calendar: subscribable calendar.ics built from events.json (stable UIDs, block dates re-projected each build)

- [x] Valuation: live price performance vs BTC/XMR/LTC (7d, 30d, 1y, below ATH)

- [x] Data downloads: CSV of daily price, pool balances, hashrate (sources.html#data), rebuilt hourly

- [x] Citations: glossary got a source list, sources page markers resolve, report events link all sources; build now fails on dangling citations

- [x] Search: results in the page's language only; first section of every page now indexed (dialog-markup bug); no source lists, placeholders or commit log in results

- [x] Staleness: sitewide notice if the hourly refresh hasn't run for 6+ hours; snapshot badge shows its age

- [x] Concentration panel: daily archive of top-address balances; weekly change appears from 29 Dec

- [x] Valuation: leverage panel (perp open interest and funding: OKX, Hyperliquid live; Binance OI via CoinGecko), hourly, daily archive

- [x] Dilution calculator on tokenomics#dilution (22 Dec): pick a date → projected supply, new ZEC, growth, issuance rate then; optional holding → share now vs then (stays in the browser)
- [x] Invest#exchanges: NU8 withdrawal guidance (no Sapling; Ironwood or transparent then shield), ZecHub NU8 cited (22 Dec)
- [x] (22 Dec) Exchange shielded column filled: Kraken (own support page), Binance/OKX (ZecHub: transparent only). Recheck weekly. Was: Exchange Ironwood status per exchange (Coinbase, Kraken, Gemini, Binance, OKX): no primary source yet as of 22 Dec 21:15 UTC (rechecked: only news of NU8 activation, no exchange notices); check each exchange's status/support pages weekly and fill the table's 'Shielded support' column
- [x] Guide#nu8: 'What should I do since NU8?' picker by where your ZEC is (exchange, fund, transparent, Sapling, Orchard, Ironwood, not sure), all cited; linked from home (22 Dec)
- [x] Translate the NU8 picker into guide-es/pt/tr (22 Dec)
- [x] Roadmap#open: open-commitments table (8 promises: who, due, status), sourced (22 Dec)
- [ ] Upkeep: when an open commitment ships or misses its date (ZCG 50K ≈16 Jan, Epoch end Jan, PQ Ironwood Q1), move it to 'Promised vs shipped' with the result; re-date the 'as of' line
- [ ] Independent fact-check rotation (subagent, primary sources): [x] invest+ecosystem (22 Dec: 5 fixes) · [x] tokenomics+governance (22 Dec: 9 fixes) · [x] risks+faq (22 Dec: 8 fixes) · [x] network+roadmap+report (22 Dec: 9 fixes) · [x] index+debate+valuation+glossary (22 Dec: 12 fixes) · [x] guide+translations+updates+calendar (22 Dec: 10 fixes) · [x] factsheet+about+signal+sources (22 Dec: 4 precision fixes; ZCSH 566,994.98 ZEC confirmed in browser) · [x] deck+research+documents+verify (23 Dec: 4 fixes) · [x] 23 Dec new-claims check (Zodl/Zakura/ZIP 1582/daira/App Store: 3 fixes + ZCAP name) — full pass done; repeat weekly

## Dated follow-ups
- [ ] 23 Dec: Sapling-pause coinholder poll and ZCAP poll open → add how-to-vote (wallets, snapshot) to governance#sapling-poll and the home alert
- [ ] Q4 CCF vote closed 29 Dec 20:00 UTC (pages marked "closed" 30 Dec; results not yet confirmed from a primary source, forum t/60641 unreachable from cloud) → when confirmed, rename the governance#votes tab "Q4 round: closed" to "Q4 round: results"; governance table (replace the 'requested' ballot block with approved amounts), report Q4 highlights, holder update
- [ ] 28 Dec: weekly ZCSH holdings from etfs.grayscale.com/zcsh (browser) → ETF chart point, facts, debate, FAQ
- [ ] 29 Dec: weekly-change lines appear (holders panel, mining trend): check wording and numbers
- [ ] When Quorint publishes the Zakura and shielded-voting reports (quorint.xyz audits page; forum t/60369): add the links and the fix status to risks#technical and the holder update
- [ ] 1 Jan: DIFC rules in force; (report.html removed 24 Dec: nothing to close there)

## Upkeep
- [ ] After each page's independent re-check, update its date in data/factchecks.json (shown in the page footer; build warns after 30 days)
- [ ] Every substantive correction to an English page: apply the same fix to every translation (es/pt/tr/zh/ja/ko/ru/de/fr overviews and guide-*) if they carry the claim, plus a guard for the old wording in each language
- [ ] Every substantive correction (a claim changed, not just a citation added): add an entry to data/corrections.json (date, page#anchor, was, now, why, src)
- [ ] Refresh ZCSH holdings weekly from etfs.grayscale.com/zcsh (script fetch is rate-limited; use the browser)
- [ ] (23 Dec 18:15: 285 links, 0 dead, 31 bot-blocked; network errors now retried once) Run scripts/linkcheck.py daily; replace any dead source (403/429 = bot-blocked, not dead). Review new hits from scripts/uncited.py
- [x] Hourly auto-refresh via GitHub Actions (.github/workflows/refresh.yml, :23 each hour; first run 22 Dec green; ZecHub feed 403s from GitHub IPs — not bypassed)
- [x] Second fact-check pass (21 Dec: 14 prose corrections, see research/factcheck-2026-12-21.md)
- [ ] faq.html #now 'Happening now' box: drop the grants link after 29 Dec, the Sapling link after the pause question is settled (polls close 5 Jan). 23 Dec
- [ ] After 29 Dec 20:00 UTC: rewrite faq.html 'How do I vote in the current coinholder grants round?' (Q4 round closed; results; next round) and governance Q4 card. 23 Dec
- [ ] Next holder update when anything material happens (Q4 CCF results 29 Dec, ZCG burn deadline ~16 Jan, Zebra EOS ~12 Jan)
- [x] Transparent vs shielded tx share: weekly chart on network.html#usage (ZecHub weekly CSV), plus node software counts
- [x] Glossary tooltips inline (first mention per page, generated from glossary.html)
- [x] Compact header ticker on small widths (compact price + search on phones, 2-line banner)
- [x] Site changelog (About → #changelog, generated from git log at build)

## Shipped earlier
- [x] (24 Dec) Build fills every live-data span it can compute, not only "—" placeholders: ~40 figures typed into pages when written (FAQ/risks/deck '63%/57% below peak' → 53%, debate fund/runway/hashrate/rank, guide/faq Sapling balance, factsheet fee, roadmap Ironwood share) now stay current for print, previews, no-JS readers and deck.pdf

- [x] Apply fact-check results (corrections to data/facts.json and page claims)
- [x] Price section on Overview: 1Y chart, returns (7d/30d/1y), drawdown from ATH, 2026 range
- [x] Mobile QA pass at 390px on every page (nav, stat strip, tables, charts)
- [x] "Holder update" weekly brief page: IR-style dated summaries of what changed, generated from the news feed and edited by hand

- [x] Developer activity (GitHub commits across 13 core repos) on Network page
- [x] Comparables table: ZEC vs BTC, XMR, LTC, DASH (supply cap, inflation, block time, privacy model, market cap from CoinGecko markets)
- [x] ETP tracker: ZCSH ZEC holdings over time from SEC filings; AUM; premium/discount note
- [x] Shielded supply trend: 30-day and 1-year change on Overview chart
- [x] Social share image (og:image) + apple-touch-icon; sitemap.xml, robots.txt, 404 page
- [x] Site changelog (About → #changelog, generated from git log at build) / "what's new on this site" + RSS of holder updates
- [x] Accessibility pass: contrast verified AA for all text pairs (lowest 4.92:1); charts have aria labels + data tables
- [x] Header ticker: show on smaller widths in a compact form
- [x] Data-freshness badge (green live / amber snapshot)

- [x] Overview: "This week in Zcash" auto-summary strip (top 3 non-forum items from the last 7 days)
- [x] Signal: tag feed items by topic (upgrade, governance, market, security) using keyword rules
- [x] NSM balance chart (Tokenomics). [x] transparent vs shielded tx share (network #usage)
- [x] Tokenomics: ZCSH + Cypherpunk + lockboxes as "known large holders" visual (share of supply)
- [x] Third fact-check pass (21 Dec): Sovright, 12% early-2025, Dubai wording, Trezor source. Open: DFSA 1 Jan 2027 rule change (needs primary source)

- [x] Post-quantum migration tracker (Network #pq, from ZecHub transparent_split_series)
- [x] Fix: dates rendered in local time (now UTC); cache-busting ?v=hash on site.css/js

- [x] Glossary tooltips inline across pages
- [x] Turkish overview page (tr.html)
- [x] Translate guide.html (custody) into ES/PT/TR (guide-es/pt/tr.html)
- [x] Coinholder-vote tracker: covered by governance.html#votes (countdown, table, turnout chart)
- [x] Network: live block-producer breakdown from coinbase tags of the last 3,000 blocks (replaces unsourced pool list). [x] Cypherpunk/Fortitude self-reported November output added

## Done
- [x] Design system matching z.cash tokens (Inter / DM Serif Display, #F3B724, #F3F1EF, square buttons)
- [x] Data pipeline: CoinGecko, public Zebra node, Blockchair, ZecHub history, 21 news feeds
- [x] 13 pages: Overview, Tokenomics, Network, Roadmap, Governance, Access, Risks, Signal, FAQ, Fact sheet, Glossary, Calendar, About
- [x] GitHub Pages deploy (https://qwqiao.github.io/zec-ir/)

## Restructure (user feedback 23 Dec: sections poorly organized, too much info on some pages incl. home)
- [x] Home: cut 2026 timeline, shielded chart, key-facts table and results row; one "Go deeper" link grid (23 Dec)
- [x] Nav + footer regrouped: Understand · Data · Invest · News & reports (23 Dec)
- [x] Heaviest pages trimmed with tabs: network −2,100px, invest −2,900px, tokenomics −900px; signal feed 20 at a time (23 Dec). Next candidates: governance votes, index thesis, debate
- [x] Start here: step bar (1–4, prev/next) on debate, tokenomics, invest (23 Dec)
- [x] Tabs also on valuation (peers, risk stats), roadmap (delivery record); compact pool split on home pages (23 Dec)
- [x] Governance votes tabbed (open vote full-width · turnout · all 2026 votes) 23 Dec. Audited news pages (updates/signal/calendar/report) and data pages: distinct jobs, kept. - [ ] Restructure next: overlap audit of updates/signal/calendar/report (4 news pages), data/history/verify (3 data-access pages)
- [x] Fresh-eyes IA review (23 Dec) applied: nav (fact sheet + deck → Reports; Glossary under Understand), footer = header's four groups, network pools/migration/Sapling exit/activity tabs and node software under Mining, valuation/network subnav labels, home closing block cut, tab deep links scroll to target
- [x] (23 Dec) upgrade heights → roadmap#heights; FAQ Regulation and access group. - [ ] IA review leftovers to consider: network #dev → roadmap; tokenomics #compare vs valuation #peers; FAQ group names (Regulation, Security & upgrades) and shorter ECC/quantum answers linking to the canonical section; about.html changelog/corrections duplication; signal #rhythm vs calendar
- [x] Phones: swipe rows for home thesis + risks (all langs), governance orgs, roadmap ahead, signal people, tokenomics reward split, invest pending filings + wallets (23 Dec); home thesis 3 columns on desktop
- [x] Risks: each card shows the risk; mitigation and extra detail folded (opens for print and for deep links) (23 Dec)
- [x] Bull vs bear on phones: two sides swipe side by side with a hint (23 Dec)
- [x] Research check 23 Dec: Grayscale 17 Dec "Fast-Tracks" piece already listed on research.html; CoinDesk Dec monthly already listed. Nothing new.
- [x] Tokenomics: pools + holders + address concentration merged into one tabbed "Who holds ZEC, and where" section (23 Dec)
- [x] Phones: text-heavy tables render as labelled cards (short fields two-up) site-wide (23 Dec)
- [x] Tokenomics: "The rules" and "How ZEC compares" merged into one tabbed section (23 Dec)
- [x] Invest: ETPs, fee-cost calculator and pending filings merged into one tabbed "Funds & fees" section (23 Dec)
- [x] News & voices: people, organization accounts and regular events merged into one tabbed "Who and what to follow" section (23 Dec)
- [x] Governance: decision steps, 2026 timeline and open questions swipe sideways on phones (23 Dec)
- [x] Network (phones): post-quantum figures swipe; repo table shows 5 rows with "Show all" (23 Dec)
- [x] Roadmap (phones): delivery record, open commitments and activation heights fold to 5 (newest kept), "Show all" button (23 Dec)
- [x] Home (phones): "Go deeper" as a two-column grid of titles; news preview shows 4 items (23 Dec)
- [x] Home (phones): price stats as a two-column grid (23 Dec)
- [x] Tokenomics: halving schedule and dilution calculator as tabs; debate scorecard folds to 5 on phones (23 Dec)
- [x] Phones: fee-removal, ZEC-in-BTC, valuation caveats and shielded-tx figure cards swipe (23 Dec)
- [x] (23 Dec) Weekly table on updates/network: ZEC/BTC, ETF ZEC held, futures OI, OI-weighted funding (daily archive from 23 Dec), ±2% depth; OI/funding/depth rows appear once 7 days of history exist (≈30 Dec)
- [x] Risks: "at a glance" map grouping all 10 risks by severity, each linking to its card (23 Dec)
- [x] Governance open vote: countdown and how-to-vote moved above the ballot breakdown (23 Dec)
- [x] Invest#where: per-region access tags; table becomes cards on phones (4,100px → 1,900px) (23 Dec)
- [x] Glossary: hashprice, order-book depth, bid-ask spread, premium/discount to NAV (tooltips site-wide) (23 Dec)
- [ ] Watch forum t/60424 (23 Dec, individual researcher): Bonsai signer counter-reuse risk (ZIP 274 "smallest counter" rule not enforced by verifiers; all 10 mainnet Bonsai signatures checked clean). Add to risks#quantum only if core teams confirm or a wallet is affected
- [x] Section headings: hover "Copy link" copies the section URL (desktop; hidden on touch and print) (23 Dec)
- [ ] Early Jan: Cypherpunk (CYPH) monthly holdings update for 31 Dec (site shows 349,261 ZEC at 30 Nov) → invest#treasury, tokenomics holders
- [x] News feed: forum spam filter (scam phone numbers, WhatsApp, customer-service spam) after a Shopee scam post reached the feed (23 Dec)
- [x] News feed: fixed duplicate-merge bug (ms vs s window), near-identical title matching, official post leads, no growing also-lists (23 Dec)
- [x] Pool history: daily node readings archived (data/archive/pools.json) and appended after ZecHub's latest point, so 24h/7d pool changes and the Sapling tracker stay current (23 Dec)
- [x] Build warns when a ZCSH holdings mention carries a date other than facts.zcsh_holdings.as_of (after two missed 21→22 Dec mentions, 23 Dec)
- [ ] When the Sapling coinholder/ZCAP polls are announced: remove "tentative" from the poll event in data/events.json, add the voting link and how-to-vote
- [x] (23 Dec: App Store lookup confirms iPhone 3.24.0 has the migration; cited zodlios3240) Zodl iOS: public repo (zodl-inc/zodl-ios) silent since 23 Nov, changelog stops at 3.17.1; find another source for iOS releases (App Store notes?) before claiming iOS features
- [x] Guide #wallet: live "Latest iPhone versions" table (App Store lookup API, hourly via update.py wallets) with since-NU8 column (23 Dec)
- [x] Sources page: live filter box (matches title, host and citing pages; ?q= prefill; hides empty groups) (23 Dec)

- NOTE 23 Dec: GitHub fires the 17,47 cron only ~3x/day (02:56, 10:01, 17:18 UTC on 23 Dec); pushes trigger refreshes. Asked user about an hourly cloud task that dispatches refresh.yml.

- NOTE 24 Dec: user approved an hourly cloud task (trig_01JCwx5P4ZukZqTDkLSKDePg, Haiku, :23 UTC) that dispatches refresh.yml unless a run happened <40 min ago. Verify dispatch permission after its 16:23 UTC run.
- NOTE 24 Dec: owner lifted the home-page PR hold ("no" to keeping it). Home-page PRs get the normal review and merge.

- [x] (24 Dec, owner) Removed the quarterly report and fact sheet (stock-market formats that do not fit a crypto asset); old URLs redirect (report → updates, factsheet → home). News & reports menu is one list: Holder updates, News and voices, Calendar, Research coverage, Filings and documents (owner: keep), Investor presentation. Report/factsheet backlog items are obsolete.

- [ ] research#voices (owner, 24 Dec: wants long-form posts, thought-leader tweets, quality podcasts/clips by individuals). Shipped 24 Dec: Balaji (ACC 1.8), Mert (Last 1000x), Naval (insurance post). Owner, 24 Dec: do NOT add Arthur Hayes. Added Bankless: Bowe+Ojha roadmap, Jain+Mert bull case, Zooko. Further additions only on owner request (see MODE note); always list documented stakes, never price calls.
- [x] (24 Dec, owner) Investor presentation (deck.html/deck.pdf) removed too; deck.html redirects home; deploy PDF gates and deckcheck.py removed.
- MODE (owner, 24 Dec ~17:00 UTC): regular rounds = VERIFY ONLY (facts correct, pages/feeds work, data current). No broad-stroke changes (new sections, restructures, removals, redesigns) unless it's a robustus PR or the owner asks explicitly. Fixing wrong facts/broken things is fine.
- [x] (24 Dec, owner asked for more major languages) Overview + holding guide now also in 简体中文, 日本語, 한국어, Русский, Deutsch, Français: translated, structure/number-checked against source, then independently meaning-reviewed (13 wording fixes). Language links generated by build.
- [x] (24 Dec, owner asked: 'dedicated page for etf flow similar to farside', under Data) etf-flows.html: daily ZCSH net flows in ZEC and est. US$ (fee added back; priced at 00:00 UTC next-day close), diverging bar chart with US$/ZEC toggle, Farside-style daily table with month totals, monthly table, fund coverage table, method; Q3 sum +231,766 vs 10-Q +231,764. Build emits data/etf-flows.json + zcsh-flows-daily.csv. Updates automatically whenever assets/data/zcsh-daily.json is refreshed.
- [x] (24 Dec, owner asked: add the missing time series to Network data) network#activity 'Usage over time': daily transparent output value (Blockchair, ZEC, $ in table; fetched incrementally once a day), total fees (CM FeeTotNtv), transparent addresses with a balance (CM AdrBalCnt), reported spot exchange volume (CM) — all since 2022, 30-day averages, data tables; activity.json rows extended (columns appended, old indices unchanged). Coin Metrics' free tier has no adjusted transfer value (TxTfrValAdjUSD is paid).
- [x] (24 Dec, owner: 'valuation page is meh, transform it into one for leverage') valuation.html is now 'Leverage and derivatives' (same URL so #lev/#risk-stats/#evmoves links work): OI (OKX perp in ZEC since Nov 2025; OKX all contracts US$ 180d), funding (Hyperliquid since Oct 2025, OKX ~3 months), HL perp premium, OKX long/short accounts, OKX taker buy/sell, futures (OKX+HL) vs spot volume; volatility kept. Removed: peer supply/security ratios, privacy premium, ZEC/BTC chart and yearly table. New update.py leverage() -> data/archive/leverage.json + site/data/leverage.json. Binance/Bybit geo-blocked from CI and locally (don't work around); no free liquidation history.
- [x] (24 Dec, owner) etf-flows: cumulative net flows chart (US$/ZEC toggle).
- [x] (24 Dec, owner: 'Historical data should just be historical price', 'both usd and btc terms') history.html is now 'Historical price': stat strip (latest, highest close since 2017 in USD and BTC, 1-year range, below high), USD and BTC charts stacked with shared 1M/3M/1Y/5Y/since-2017 + log scale, year-by-year ZEC vs BTC table (moved from old valuation), date lookup trimmed to price rows + return calculator, daily CSV. Supply/pool/hashrate rows dropped (on Network data).
- [x] (24 Dec, owner: 'remove') verify.html ('Verify it yourself') removed: page, Data-menu and footer entries, links from research/data/documents and the pool-split note in all 10 languages. verify.html now redirects to network.html. Do not recreate it.
- [x] (24 Dec, owner: 'url should be updated', 'look how coinglass/coinalyze do it', 'exchange support should be comprehensive or else dont do the page', 'use Coinalyze api') valuation.html → leverage.html (redirect stub). Rebuilt on Coinalyze (owner's free key in the COINALYZE_API_KEY secret; credit link on page) + direct public APIs for Gate, Bitget, KuCoin, MEXC, BingX, Bitunix, Aster, Lighter: 19 exchanges / 20 markets. Live funding table (rate, annualized, interval, next, OI, share), avg/high/low/spread cards, OI share bar, price + OI-weighted funding bars, 60-day funding heatmap by exchange, average funding 7d/30d/90d/1y, OI stacked by exchange (US$/ZEC), daily liquidations, Binance/Bybit long/short, taker buy/sell (all), futures vs spot volume; volatility + event moves kept. update.py coinalyze() + perps_direct() → data/coinalyze.json (archives data/archive/coinalyze.json, perps_direct.json).
- [x] (24 Dec, owner: 'every page needs to look great on mobile') phone sweep of every page at 390/360: German stats and guide no longer overflow (hyphenation, minmax grid), chart end labels stay inside the chart, left axis margin auto-sizes to label length, ETF cumulative axis fixed, narrower chart-card padding under 440px. Daily cloud task now also renders every page at 390/360 and fixes mobile issues.
- [x] (24 Dec) Phone pass by eye (screenshots at 390px of 15 pages): ETF daily-flow month labels no longer overlap (Aug/Sept), narrow charts cap the right margin at 50px (end labels self-clamp), 1-year charts show 2 date ticks again (12.006-month rounding), share-bar segments drop labels that don't fit.
- [x] (24 Dec) Number formats: Chinese, Japanese and Korean pages showed live figures with a decimal comma ($12,99B, 28,7%); now a decimal point as in those locales (build fallback was already right). Block time localized (25,1 s) on comma-decimal languages. Phone pass by eye of the remaining pages (ecosystem, glossary, calendar, debate, research, documents, data, about, guide, zh/ja/ru): no other issues.
- [x] (24 Dec, owner request) Network "Shielded pools over time" is now a stacked area chart (Sprout, Sapling, Orchard, Ironwood; top edge = total shielded, labelled), new ZCHART.stackChart with hover breakdown per pool + total. Pool sums match the shielded series exactly. Also: governance/calendar note the Zcash Foundation's on-chain miner poll on the Sapling pause (opens block 3,722,500, ≈28 Dec).
- [x] (24 Dec) Merged robustus PR #4: page-heading rays hidden at ≤1180px and kept to the outer edge on desktop (no overlap with headings on phones). Verified on prod at 1280 and 390.
- [x] (25 Dec) Landed robustus PR #5 (Critiques page: 10 short answers + 100 sourced entries; FAQ misconceptions moved, faq.html#myths redirects) as a0140ee, after a four-way fact-check. Fixed 7 issues: ZCSH redeems cash-only, Ironwood trustless-setup citation, unsourced line in short answer 10, proof covers a simplified ledger model, Ledger desktop-only, Cypherpunk "Winklevoss-backed", April 2026 shielded peak. Verified on prod; no overflow at 390.
- [x] (25 Dec) Merged robustus PR #6 (Critiques: software bugs leave replayable evidence; proof checked against the Rust verifier on specific inputs only). Claims verified against Tachyon posts and the Ironwood guide; live on prod.
- [x] (26 Dec) Fact-check audit of invest, etf-flows, leverage, governance, roadmap, events, risks, debate, faq, tokenomics, index, network, ecosystem (≈440 written claims, 4 agents, findings re-verified before editing). Fixed: Sapling coinholder poll closes 18:00 UTC not 23:59 (governance, events, faq, debate, 7 guides; countdown); coinholder voting link/snapshot now published (block 3,685,010; Zodl/Vizor/Zkool); 'close Sapling' -> to new deposits; 21Shares AUM $2.5M (23 Dec) + issuer page cited for Borsa Italiana; WINK S-1 amended 23 Dec; Fortitude 19% is of miners' rewards; Grigg estimate cited to pqgrigg; NU7 98.9% cited to results; Orchard bug = counterfeiting (not theft); citation fixes (US products, DIFC, debate turnout/delistings); leverage wording. Rejected after checking: agent claims that Borsa Italiana, 'two live/three filed' US products and 'OI ≈ a tenth of supply' were wrong (all correct). Ironwood ≈90% of shielded (roadmap) resolved: it is a live value (pct_ironwood_sh; 90.1% on 26 Dec from zec-pools.csv). Binance $817M (risks) resolved: was a rolling-24h CoinGecko reading early on 22 Dec (Binance did ≈$705M on 21 Dec UTC); wording now says so, plus the archived Coinalyze figure for the full 22 Dec UTC day (3.78M ZEC ≈$3B, ZEC +28%).
- [x] (26 Dec) Fact-check: glossary, history, documents (~95 claims; history clean). Fixed: coinholder votes counted only Ironwood ZEC since the NU7 vote (Aug 2026), not always; Valour source added to ETF entry; 21 Aug 8-K described precisely (expected 25 Aug listing as ZCSH, rename; form confirmed); Anchorage = second custodian alongside Coinbase.
- [x] (26 Dec) Fact-check: 9 translated home pages. Static claims hold (Zodl 3.24.0 still current per App Store; Valour 1.9%; ≈5.4%; halving late Nov 2028; ≈$1,650 peak; Borsa Italiana). Fixed stale 'only the ZCAP poll is open' -> coinholder and ZCAP polls open, in all 9 languages.
- [x] (26 Dec) Fact-check: holder guide + 9 translations. Sapling figure is live; exchange/wallet claims hold. Fixed in all 10: Grigg estimate = January to end of Q1 2027 (cited pqgrigg); 'Only Ironwood ZEC counts in coinholder votes' -> past votes counted only Ironwood (current poll pages don't state pool eligibility).
- [x] (26 Dec) Fact-check: about, data, research, signal. Site-mechanics claims match code (120-day stale-fact flag, 6 h stale notice, 6-hourly miner refresh, derivatives sources). Fixed signal 'at least 30 days' -> 30 days (ZIP 1016). All pages now audited at least once.
- [x] (27 Dec) ZIP 2009 (fee 1,000 zats/action) went Active (zips #1620): listed on documents.html beside ZIP 317. No page states a fee amount, so nothing else changed. Refresh: ZecHub history fetched 3 at a time + max_conn 503 retry (8a9b6c6c); clean since.
- [x] (25 Dec) Leverage history (Coinalyze daily) now refetches as soon as a UTC day closes, not only every 20h: yesterday's funding/OI/liquidation bars appear within the hour instead of up to ~20h late.
