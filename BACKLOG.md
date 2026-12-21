# Backlog

Working list for continuous iteration. Take the top unchecked item, ship it, verify in a browser at 1280px and 390px, then commit and deploy. Add new ideas as they come up.

## Now
- [ ] Apply fact-check results (corrections to data/facts.json and page claims)
- [x] Price section on Overview: 1Y chart, returns (7d/30d/1y), drawdown from ATH, 2026 range
- [x] Mobile QA pass at 390px on every page (nav, stat strip, tables, charts)
- [x] "Holder update" weekly brief page: IR-style dated summaries of what changed, generated from the news feed and edited by hand
- [ ] Hourly auto-refresh via GitHub Actions (needs `gh auth refresh -s workflow` from the user). Until then, refresh and deploy from the session

## Next
- [x] Developer activity (GitHub commits across 13 core repos) on Network page
- [x] Comparables table: ZEC vs BTC, XMR, LTC, DASH (supply cap, inflation, block time, privacy model, market cap from CoinGecko markets)
- [ ] ETP tracker: ZCSH ZEC holdings over time from SEC filings; AUM; premium/discount note
- [ ] Shielded pools stacked view on Overview; "% shielded" headline trend
- [x] Social share image (og:image) + apple-touch-icon; sitemap.xml, robots.txt, 404 page
- [ ] Site changelog / "what's new on this site" + RSS of holder updates
- [ ] Accessibility pass (contrast of muted text on dark, focus states, chart aria, table captions)
- [ ] Header ticker: show on smaller widths in a compact form
- [ ] Data-freshness badge on each live block (green/amber when snapshot)

## Later
- [ ] Glossary tooltips inline across pages
- [ ] Translations (ES, PT-BR, TR: big Zcash communities)
- [ ] Coinholder-vote tracker page (all votes, turnout, results)
- [ ] Mining page: pool distribution (when a reliable source exists), Cypherpunk/Fortitude share

## Done
- [x] Design system matching z.cash tokens (Inter / DM Serif Display, #F3B724, #F3F1EF, square buttons)
- [x] Data pipeline: CoinGecko, public Zebra node, Blockchair, ZecHub history, 21 news feeds
- [x] 13 pages: Overview, Tokenomics, Network, Roadmap, Governance, Access, Risks, Signal, FAQ, Fact sheet, Glossary, Calendar, About
- [x] GitHub Pages deploy (https://qwqiao.github.io/zec-ir/)
