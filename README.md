# ZEC Investor Relations (community-run)

A community-run investor-relations site, unaffiliated with any Zcash organization, for Zcash (ZEC). Static HTML, no trackers, no third-party fonts.

- `src/pages/*.html`: page content; `src/partials/`: shared head, header and footer
- `data/facts.json`: every recurring fact, with a source id and an as-of date. Update facts here, not in pages
- `data/sources.json`: source registry; `data/feeds.json`: news and voices feeds; `data/voices.json`: people and organizations
- `scripts/update.py`: refreshes live data, history, price and news into `site/data/` (stdlib only)
- `scripts/build.py`: renders pages into `site/`, fails on unknown facts or sources, and warns on facts older than 120 days
- `scripts/deploy.sh`: builds and force-pushes `site/` to the `gh-pages` branch

```
python3 scripts/update.py && python3 scripts/build.py   # local
cd site && python3 -m http.server 8765
```

Contributing (people or AI agents): read [AGENTS.md](AGENTS.md). Live site: https://qwqiao.github.io/zec-ir/

Not affiliated with any Zcash organization. Not investment advice.
