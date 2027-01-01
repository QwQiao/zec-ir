# ZEC Desk (independently run)

An independently run investor-relations site for Zcash (ZEC), unaffiliated with any Zcash organization. Static HTML with self-hosted fonts.

The shared head loads Google Analytics through Google Tag Manager on zecdesk.com only. Google's regional consent defaults enable analytics cookies in the locations listed in [About](https://zecdesk.com/about.html#privacy). All other locations use cookieless measurement by default. The footer lets visitors override the regional setting. Global Privacy Control keeps analytics cookies off. Advertising consent stays off. Local builds and previews do not send analytics.

Keep Google products & services data sharing and ads integrations off in GA Admin. When changing regions, update `src/partials/analytics.html` and `src/pages/about.html` together.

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

Contributing (people or AI agents): read [AGENTS.md](AGENTS.md). Live site: https://zecdesk.com/

Not affiliated with any Zcash organization. Not investment advice.
