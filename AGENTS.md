# Working on this repo (humans, Claude Code, Codex)

Community-run, unaffiliated investor-relations site for Zcash (ZEC). Live: https://zecdesk.com/
Static HTML built by stdlib Python. No frameworks, no npm, no third-party fonts. The Google Analytics integration below is the only exception to the ban on trackers, cookies and third-party scripts.

## Setup (macOS/Linux, Python 3.10+)
```
git clone https://github.com/zecdesk/zecdesk.git && cd zecdesk
python3 scripts/update.py          # fetch live data into site/data/ (~90 s, public APIs, no keys)
python3 scripts/build.py           # render src/ -> site/ ; must print "built N pages" with no ERRORS
cd site && python3 -m http.server 8765   # open http://localhost:8765
```
`./scripts/smoke.sh` (needs Google Chrome + the server above) loads every page and fails on JS errors.
`python3 scripts/sanity.py` checks the rendered numbers (no NaN/undefined, 'past year' stats dated within a year, pool shares add up, price inside its 52-week range). Add a check there whenever you add a computed figure.

## Layout
- `src/pages/*.html` pages (front-matter `<!--meta title/description/nav-->`); `src/partials/` header, footer, head
- `assets/css/site.css`, `assets/js/site.js` (live data: `ZLIVE()`, `ZGET()`, `ZFMT`, `ZCHART`, `data-live="key"` + RENDER map)
- `data/sources.json` every citation; `data/facts.json` recurring facts; `data/corrections.json` public corrections log;
  `data/guard.json` regexes for claims that were wrong once and must never return; `data/events.json`, `data/updates.json`
- `scripts/update.py` data refresh; `scripts/build.py` build + checks; `scripts/deploy.sh` publish (owner only, see below)
- `BACKLOG.md` the work queue. Take the top unchecked item, or add a better idea first. Tick it when shipped.

## Accuracy rules (the point of the site; non-negotiable)
1. Every factual claim carries a citation: `{{src:key}}` with `key` in `data/sources.json` (`{"t": title, "u": url}`).
   Verify against the primary source (ZIPs, SEC filings, official posts, chain data) before writing. Never invent or estimate figures.
2. Live numbers come from data, not prose: use `data-live` / `{{f:key}}` facts instead of hard-coding values that change.
3. Fixing a wrong claim: correct it everywhere (grep all pages incl. the translations: es/pt/tr/zh/ja/ko/ru/de/fr/sk/cs overviews and guide-*.html), add an entry to `data/corrections.json`,
   and add a regex to `data/guard.json` so the build fails if it comes back. Optional keys: `skip` (page names to ignore, e.g. dated letters) and `while_tentative` (only enforced while an events.json event whose title contains that text has `"tentative": true`).
4. Link to research; never repeat price targets, ratings or advice. "Not investment advice" stays.
5. Dates in en-GB ("22 Dec 2026"), times in UTC with the label.
`build.py` fails on unknown source keys, unrendered `{{tags}}`, guard hits, dangling citations and links nested in links. Never bypass it.

## Design
Match z.cash: light theme, black/gold (`--gold` #F3B724) accents, DM Serif Display headings, Inter body; reuse the CSS variables in site.css, mono for on-chain values.
Check every change at 1280 px and 390 px wide: no horizontal scroll (`scrollWidth - clientWidth == 0`).

Type scale: use only the rem steps listed at the top of assets/css/site.css (.68 label, .75 caption, .84 small, .9 table, 1 ui, 1.0625 body, 1.15 lead, 1.35 h3, 1.5+ display).

Search: a page's `<!--meta` block may carry `search: term, term` (what people type that the page doesn't literally say); it ranks the page first for those terms.

## Deliberate decisions: automated agents never change these (owner, 28 Dec 2026)
How the site looks and how it is organised is decided by people (QwQiao, robustus), not by automated runs (the daily cloud upkeep task, refresh jobs, any agent working without a person reviewing it).
An automated run may only update data and news/events (scope below).
It must NOT, on its own:
- add, remove, rename, merge or reorder pages, nav items, sections, tabs, charts or tables;
- change the design (colours, fonts, type scale, spacing, card/table/chart styles, chart types) or the desktop layout;
- rewrite headlines, the tagline or page intros for style, or undo wording a person chose (check `git log -p` on the lines first);
- reverse anything in the list below.
If such a change looks needed, open a pull request (or note it in the run summary) and leave the decision to a person.

**robustus's wording is protected everywhere on the site (owner, 28 Dec 2026).** Neither Claude (any session) nor any automated process changes or deletes a line that robustus (Dan McArdle) wrote on `main`. When one of his lines goes stale (a dated event's status, an estimate or target date that passed, a typed-in figure that drifted), the daily task proposes the update as a pull request on a `stale/` branch, labelled `robustus-review`, with robustus requested as reviewer; robustus reviews and merges it. Agents never merge those PRs, and never fold them into other commits. Run `python3 scripts/protect.py` before every push; it fails if an unpushed commit or uncommitted change touches a robustus line (it checks `git blame`). Only robustus's own commits, merges of his PRs, commits that reach main through a PR robustus approved or merged, and commits a person marks with the trailer `Protected-edit: approved by <name>` are exempt; agents never add that trailer. CI (`.github/workflows/protect.yml`) runs the same check on every push to main.

**Scope of automated upkeep (owner, 28 Dec 2026; widened to accuracy 29 Dec 2026).** The hourly refresh and the daily cloud task do three things: update data, update news/events, and keep facts accurate. Site design and structure never change through them.
- Data: `scripts/update.py` via refresh.yml (prices, chain, ETF, exchanges, feeds). No page text.
- News/events: `data/events.json` (calendar), `data/updates.json` (holder updates), and the status of a dated event in text that already describes that event (e.g. a poll "opens" -> "is open" -> its result; the home Sapling alert).
- Accuracy (daily task, 29 Dec 2026): re-check facts across the whole site, robustus's text included. In text robustus did not write, correct a wrong or stale fact on main with the smallest wording change, cited, with a corrections.json entry, a guard.json regex and the same fix in every translation (rule 3). In robustus's lines, never edit main: open a `robustus-review` PR for him with the minimal fix.
- Not allowed: rewording text that is not factually wrong or stale, design/CSS/mobile changes, adding, removing or reordering pages, sections, tabs or charts. List any of those (and broken things) in the run summary for the owner instead.
- Pull requests: robustus's are fact-checked and merged if accurate and safe. Any other PR (anyone else, including bots) is never merged by an agent: leave one fact-check comment that mentions the owner (QwQiao) for approval, and list it in the run summary.

Add a line here whenever you make a deliberate call (date, who, what).

- Keep the payment privacy explanation and example side by side on desktop. Stack them in a readable column on narrower screens (robustus, 31 Dec 2026).
- Keep the rotating homepage quotes on a compact soft gold background above “Why Zcash?” and “Why now?” (robustus, 30 Dec 2026).
- Use the homepage market bar on every page (ZEC price and 24h change, market cap, share of BTC market cap, shielded USD). Keep the price out of the navigation row (robustus, 29 Dec 2026).
- Keep Project Tachyon visible below the dated Calendar entries until a public date or activation height is available. Leave it out of calendar exports until then (robustus, 28 Dec 2026).
- Removed, never recreate: quarterly report, fact sheet, investor presentation/deck, "Verify it yourself" page (owner, 24 Dec 2026).
- leverage.html and history.html (Historical price, in USD and BTC) keep the shape the owner gave them on 24 Dec 2026.
- Never feature Arthur Hayes (owner).
- Tagline: "Community-run · for prospective and current investors"; the site describes itself as community-run and unaffiliated (owner).
- Shielded pools over time is a stacked chart showing total shielded (owner, 26 Dec 2026). The transparent/shielded split stays shown.
- Exchange support is comprehensive (from Coinalyze) or not shown at all (owner).
- Keep Critiques between Understand and Data. In the ten quick answers, put the Monero comparison third, the case for holding wealth privately ninth and “Choosing privacy makes you stand out” last (robustus, 28 Dec 2026).
- Organisation from the 23 Dec 2026 restructure: tabbed sections, phone tables shown as cards, long tables fold to 5 rows, swipe rows for card grids.
- Light mode only, z.cash look, self-hosted fonts.
- Google Analytics via GTM-MHCG8Q9Z on production only (robustus, 1 Jan 2027). Use regional defaults for analytics cookies, with a cookieless fallback. Respect saved footer choices and Global Privacy Control. Keep advertising consent off. No pop-up.

## Git workflow
- Branch from `main`, one feature per branch, open a pull request. Don't push to `main` directly.
- Don't commit `data/archive/*` changes (the owner's hourly refresh owns them): `git checkout -- data/archive` before committing.
- `site/` is build output and is gitignored.
- The hourly refresh runs on GitHub Actions (`.github/workflows/refresh.yml`) and commits `data/archive/` to `main`, so `git pull` before working. Run it by hand with `gh workflow run refresh.yml`.
- Only the owner runs `scripts/deploy.sh` (it force-pushes `gh-pages`). After a PR is merged the owner's next hourly refresh publishes it.

- Agents without access to the Zcash forum or other GitHub repos (e.g. cloud sessions) can read what the hourly job fetched from the `gh-pages` branch: `gh api -H 'Accept: application/vnd.github.raw' 'repos/zecdesk/zecdesk/contents/data/<file>?ref=gh-pages'`. Useful files: `news.json` (forum topics, ZIP merges, node and wallet releases, org blogs), `watch.json` (the latest 5 posts of key forum threads, e.g. t/60414 Sapling-pause proposal and polls; edit `WATCH_TOPICS` in scripts/update.py to add threads), `wallets.json`, `live.json`, `status.json`.
- Home-page PRs (owner, 24 Dec 2026): no special hold any more. Review them like any other PR (sources, figures, no additional trackers or third-party scripts) and merge if accurate and safe.
- Languages: the overview and holding guide exist in English plus es, pt, tr, zh, ja, ko, ru, de, fr, sk, cs (list in `LANGS` in scripts/build.py, which also generates the hreflang tags and the `<!--langlinks-->` / `<!--footerlangs-->` links). Interface strings for each language live in assets/js/site.js (LOC, QL, address checker, stale-data banner, POOL_T).
- **Translations are part of every PR (owner, 29 Dec 2026).** Whenever a merged change (any PR, any author, and any agent's own commit or `stale/` PR) adds or changes English text that also appears in a translated page (the `<lang>.html` overviews or `guide-<lang>.html` guides, for all 11 languages in `LANGS`), the same change goes into all 11 translations, with the same `{{src:...}}` citations. PRs an agent opens include the translations in the PR itself. For a PR someone else wrote, the agent that merges it adds the translations in a follow-up commit straight after the merge (the daily task also checks PRs merged since its last run and adds any that are missing). Translations only mirror the English: never change the English line, and never translate into pages that have no translated version (risks, roadmap, history, etc. are English-only). Interface strings that a PR adds to site.js need entries in every language table too.
- Pull requests from anyone other than QwQiao (owner) or robustus (collaborator): never merge, push or approve them. Review and leave one fact-check comment only; the owner or robustus decides (owner, 24 Dec 2026).
