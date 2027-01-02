#!/usr/bin/env python3
"""Static build for the ZEC investor-relations site.

src/pages/*.html  -> site/*.html, wrapped in src/partials/{head,header,footer}.html

Page header (first lines of each page):
    <!--meta
    title: Tokenomics
    description: ...
    nav: tokenomics
    -->

Template tags available inside pages and partials:
    {{title}} {{description}} {{nav}} {{build_date}} {{build_iso}} {{path}}
    {{> partial-name}}           include src/partials/partial-name.html
    {{f:key}}                    value of facts[key] + linked source marker
    {{fv:key}}                   value only (no source marker)
    {{fs:key}}                   source marker only
    {{asof:key}}                 as_of date of that fact
Facts live in data/facts.json: {"key": {"v": "...", "src": "S1", "as_of": "2026-12-21"}}
Sources live in data/sources.json: {"S1": {"t": "title", "u": "https://..."}}
A page can print its own source list with {{sources}} (only the sources it cited).
"""
import datetime as dt
import html
import json
import hashlib
import math
import os
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT, DATA = ROOT / "src", ROOT / "site", ROOT / "data"

facts = json.loads((DATA / "facts.json").read_text())
sources = json.loads((DATA / "sources.json").read_text())
GUARD = json.loads((DATA / "guard.json").read_text()) if (DATA / "guard.json").exists() else []
FACTCHECKS = json.loads((DATA / "factchecks.json").read_text()) if (DATA / "factchecks.json").exists() else {}
CORRECTIONS = json.loads((DATA / "corrections.json").read_text()) if (DATA / "corrections.json").exists() else []
updates = json.loads((DATA / "updates.json").read_text()) if (DATA / "updates.json").exists() else []


MONTHS = {
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
    "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(),
    "tr": "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split(),
    "ru": "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split(),
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split(),
    "fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
    "sk": "januára februára marca apríla mája júna júla augusta septembra októbra novembra decembra".split(),
    "cs": "ledna února března dubna května června července srpna září října listopadu prosince".split(),
}
# site languages: code, native name, overview page, guide page, hreflang
LANGS = [("en", "English", "index.html", "guide.html", "en"), ("es", "Español", "es.html", "guide-es.html", "es"),
         ("pt", "Português", "pt.html", "guide-pt.html", "pt-BR"), ("tr", "Türkçe", "tr.html", "guide-tr.html", "tr"),
         ("zh", "简体中文", "zh.html", "guide-zh.html", "zh-Hans"), ("ja", "日本語", "ja.html", "guide-ja.html", "ja"),
         ("ko", "한국어", "ko.html", "guide-ko.html", "ko"), ("ru", "Русский", "ru.html", "guide-ru.html", "ru"),
         ("de", "Deutsch", "de.html", "guide-de.html", "de"), ("fr", "Français", "fr.html", "guide-fr.html", "fr"),
         ("sk", "Slovenčina", "sk.html", "guide-sk.html", "sk"), ("cs", "Čeština", "cs.html", "guide-cs.html", "cs")]


def page_updated(page, lang="en"):
    """Date of the last commit that changed this page's source (not the hourly build), in the page's language."""
    import subprocess
    try:
        iso = subprocess.run(["git", "log", "-1", "--format=%ad", "--date=short", "--", str(page)], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        d = dt.date.fromisoformat(iso) if iso else now.date()
    except Exception:
        d = now.date()
    if lang in ("es", "pt"):
        return f"{d.day} de {MONTHS[lang][d.month - 1]} de {d.year}"
    if lang in ("tr", "ru", "fr"):
        return f"{d.day} {MONTHS[lang][d.month - 1]} {d.year}"
    if lang in ("de", "sk", "cs"):
        return f"{d.day}. {MONTHS[lang][d.month - 1]} {d.year}"
    if lang in ("zh", "ja"):
        return f"{d.year}年{d.month}月{d.day}日"
    if lang == "ko":
        return f"{d.year}년 {d.month}월 {d.day}일"
    return d.strftime("%-d %B %Y")


def fmt_date(iso):
    return dt.date.fromisoformat(iso).strftime("%-d %B %Y")


def updates_html(limit=None):
    out = []
    for i, u in enumerate(updates[:limit] if limit else updates):
        tags = "".join(f'<span class="tag">{t}</span>' for t in u.get("tags", []))
        pts = "".join(f"<li>{p}</li>" for p in u["points"])
        if not limit:  # full archive: every letter folds its points (owner, 29 Dec 2026)
            pts = f'<details class="upd-more"><summary>Read all {len(u["points"])} points</summary><ul>{pts}</ul></details>'
        else:
            pts = f"<ul>{pts}</ul>"
        out.append(f'''<article class="update" id="u-{u['id']}"><div class="when"><time datetime="{u['date']}">{fmt_date(u['date'])}</time></div>
<div><h3>{u['title']}</h3><div class="pill-row" style="margin:-4px 0 14px">{tags}</div><p class="lede" style="font-size:1.08rem">{u['summary']}</p>{pts}
<a class="textlink" href="updates.html#u-{u['id']}">Permalink</a></div></article>''')
    return "".join(out)


def bibliography_html():
    """Every source in data/sources.json, grouped by kind, with the pages that cite it."""
    from urllib.parse import urlparse
    cites = {}
    for f in sorted((ROOT / "src" / "pages").glob("*.html")):
        t = f.read_text()
        title = re.search(r"^title:\s*(.+)$", t, re.M)
        name = title.group(1).strip() if title else f.stem
        ids = set(i.strip() for grp in re.findall(r"\{\{src:([^}]*)\}\}", t) for i in grp.split(","))
        for key in re.findall(r"\{\{f[vs]?:([\w]+)\}\}", t):
            if key in facts:
                ids.update(i.strip() for i in str(facts[key].get("src", "")).split(",") if i.strip())
        for i in ids:
            cites.setdefault(i, []).append((f.name, name))
    # holder updates (data/updates.json) are rendered on updates.html
    ut = (DATA / "updates.json").read_text()
    for grp in re.findall(r"\{\{src:([^}]*)\}\}", ut):
        for i in grp.split(","):
            if ("updates.html", "Holder updates") not in cites.get(i.strip(), []):
                cites.setdefault(i.strip(), []).append(("updates.html", "Holder updates"))
    KIND = [
        ("Protocol specifications", ("zips.z.cash", "zcash.github.io", "github.com/zcash")),
        ("Regulatory filings and law", ("sec.gov", "eur-lex.europa.eu", "dfsa.ae", "vara.ae")),
        ("Live and historical data", ("mainnet.zcashexplorer.app", "coingecko.com", "blockchair.com", "raw.githubusercontent.com", "github.com/ZecHub", "zechub.wiki")),
        ("Official announcements", ("z.cash", "zfnd.org", "zodl.com", "support.zodl.com", "electriccoin.co", "shieldedlabs.net", "qed-it.com", "ledger.com", "trezor.io", "coinbase.com", "kraken.com", "okx.com", "blog.thorchain.org", "21shares.com", "grayscale.com", "prnewswire.com", "chainwire.org", "zcashcommunitygrants.org")),
        ("Community forum", ("forum.zcashcommunity.com",)),
    ]
    def kind(u):
        host = urlparse(u).netloc.replace("www.", "")
        full = host + urlparse(u).path
        for k, pats in KIND:
            if any(full.startswith(pt) or host == pt or host.endswith("." + pt) for pt in pats):
                return k
        return "News and analysis"
    groups = {}
    for sid, v in sources.items():
        if sid in cites:  # list only sources that back something on the site
            groups.setdefault(kind(v["u"]), []).append((sid, v))
    order = [k for k, _ in KIND] + ["News and analysis"]
    total = sum(len(v) for v in groups.values())
    primary = sum(len(groups.get(k, [])) for k in order[:4])
    out = [f'<p class="lede" style="font-size:1.05rem">{total} sources, of which {primary} are primary (specifications, filings, data and official announcements). Each entry lists the pages that cite it.</p>']
    out.append('<div class="subnav-inline">' + " · ".join(f'<a href="#k{i}">{k} ({len(groups.get(k, []))})</a>' for i, k in enumerate(order) if groups.get(k)) + "</div>")
    out.append(f'<div class="bib-f"><label for="bibQ" class="bib-fl">Filter sources</label><input type="search" id="bibQ" placeholder="e.g. Grayscale, ZIP 1018, forum, sec.gov" autocomplete="off"><span id="bibN" class="small muted" aria-live="polite"></span></div>')
    for i, k in enumerate(order):
        items = groups.get(k)
        if not items:
            continue
        items.sort(key=lambda x: x[1]["t"].lower())
        lis = []
        for sid, v in items:
            pages = cites.get(sid, [])
            used = ", ".join(f'<a href="{fn}#src-{sid}">{html.escape(nm)}</a>' for fn, nm in sorted(set(pages), key=lambda x: x[1])) or '<span class="muted">not cited on a page</span>'
            host = urlparse(v["u"]).netloc.replace("www.", "")
            lis.append(f'<li id="src-{sid}"><a href="{html.escape(v["u"])}" rel="noopener">{html.escape(v["t"])}</a> <span class="bib-host">{host}</span><span class="bib-used">Cited on: {used}</span></li>')
        out.append(f'<h3 id="k{i}" class="bib-h">{k}</h3><ol class="bib">{"".join(lis)}</ol>')
    return "".join(out)


def events_html():
    """Upcoming dated or block-height events (data/events.json), as timeline items."""
    ev = json.loads((DATA / "events.json").read_text())
    dated = [(e["date"][:10], e["title"]) for e in ev if e.get("date")]
    for (d1, t1), (d2, t2) in zip(dated, dated[1:]):
        if d2 < d1:  # the calendar lists events in file order
            print(f"WARN events.json out of date order: '{t2}' ({d2}) is listed after '{t1}' ({d1})")
    out = []
    for e in ev:
        attr = f'data-height="{e["height"]}"' if e.get("height") else f'data-date="{e["date"]}"'
        if e.get("end"):
            attr += f' data-end="{e["end"]}"'
        if e.get("tentative"):  # dates announced but not yet confirmed as open (e.g. a poll with no voting link yet)
            attr += ' data-tentative="1"'
        out.append(f'<li class="next" {attr}><span class="when">{e["when"]}</span><div><h4>{e["title"]}</h4><p>{e["text"]}</p></div></li>')
    return "\n      ".join(out)


CX_NAMES = {"index": "Overview", "faq": "FAQ", "es": "Español", "pt": "Português", "tr": "Türkçe", "guide-es": "Guía (ES)",
            "guide-pt": "Guia (PT)", "guide-tr": "Rehber (TR)", "zh": "简体中文", "ja": "日本語", "ko": "한국어", "ru": "Русский", "de": "Deutsch", "fr": "Français",
            "guide-zh": "指南 (ZH)", "guide-ja": "ガイド (JA)", "guide-ko": "가이드 (KO)", "guide-ru": "Руководство (RU)", "guide-de": "Leitfaden (DE)", "guide-fr": "Guide (FR)", "sk": "Slovenčina", "cs": "Čeština", "guide-sk": "Sprievodca (SK)", "guide-cs": "Průvodce (CS)", "debate": "Bull vs bear", "invest": "Invest", "guide": "Holding ZEC safely",
            "updates": "Holder updates", "network": "Network data"}


def corrections_html(limit=None):
    """Curated corrections log (data/corrections.json): what we said, what we say now, and why.
    The full log gets a page filter; ?page=<stem> preselects it (footer links use this)."""
    rows, counts = [], {}
    for c in json.loads((ROOT / "data" / "corrections.json").read_text())[:limit]:
        stem = c["page"].split("#")[0].replace(".html", "")
        page = CX_NAMES.get(stem, stem.capitalize())
        counts[stem] = counts.get(stem, 0) + 1
        rows.append(f'<tr data-page="{stem}"><td class="n">{fmt_date(c["d"])}</td><td><a href="{c["page"]}">{html.escape(page)}</a></td>'
                    f'<td><span class="cx-was"><b>Was:</b> <s>{html.escape(c["was"])}</s></span><span class="cx-now"><b>Now:</b> {html.escape(c["now"])}</span>'
                    f'<span class="cx-why">{html.escape(c["why"])}{{{{src:{c["src"]}}}}}</span></td></tr>')
    table = ('<div class="tbl-wrap"><table class="data cx"' + ('' if limit is not None else ' data-more="10" data-more-item="tbody tr" data-more-unit="corrections" data-more-off="#cxPage"') + '><thead><tr><th>Date</th><th>Page</th><th>Correction</th></tr></thead><tbody>'
             + "".join(rows) + "</tbody></table></div>")
    if limit is not None:
        return table
    total = sum(counts.values())
    opts = "".join(f'<option value="{k}">{html.escape(CX_NAMES.get(k, k.capitalize()))} ({n})</option>'
                   for k, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))
    return (f'<p class="cx-filter"><label for="cxPage">Show corrections for</label> <select id="cxPage"><option value="">All pages ({total})</option>{opts}</select></p>'
            + table +
            '<script>(()=>{const s=document.getElementById("cxPage"),rows=[...document.querySelectorAll("table.cx tbody tr")];'
            'const apply=()=>rows.forEach(r=>{r.hidden=!!s.value&&r.dataset.page!==s.value});'
            'const q=new URLSearchParams(location.search).get("page");if(q&&[...s.options].some(o=>o.value===q)){s.value=q;apply();}'
            's.addEventListener("change",()=>{apply();const u=new URL(location);s.value?u.searchParams.set("page",s.value):u.searchParams.delete("page");history.replaceState(null,"",u);});})();</script>')


def changelog_html(limit=120):
    import subprocess
    try:
        log = subprocess.run(["git", "log", "--pretty=%h|%ad|%s", "--date=short"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except Exception:
        return '<p class="small muted">Changelog unavailable.</p>'
    skip = re.compile(r"^(data refresh|data: archive refresh|hourly|refresh data|backlog|fact-check notes)", re.I)
    rows, days = [], {}
    for line in log.splitlines():
        h, d, msg = line.split("|", 2)
        if skip.match(msg):
            continue
        days.setdefault(d, []).append((h, msg))
        if sum(len(v) for v in days.values()) >= limit:
            break
    for d, items in days.items():
        fixre = re.compile(r"accura|correct|\bfix|wrong|fact-?check|audit|guard|reappear", re.I)
        lis = "".join(f'<li{' class="fix"' if fixre.search(m) else ''}>{html.escape(m)} <a class="textlink" href="https://github.com/zecdesk/zecdesk/commit/{h}" rel="noopener">{h}</a></li>' for h, m in items)
        rows.append(f'<div class="clog"><time datetime="{d}">{fmt_date(d)}</time><ul>{lis}</ul></div>')
    return "".join(rows)


def latest_update_html():
    if not updates:
        return ""
    u = updates[0]
    return (f'<a class="card link" href="updates.html#u-{u["id"]}"><span class="arrow">→</span><span class="k">Holder update · {fmt_date(u["date"])}</span>'
            f'<h3>{u["title"]}</h3><p class="small muted">{re.sub(r"\{\{src:[^}]*\}\}", "", u["summary"])}</p></a>')  # no <a> inside the card link; sources are on the update itself



def write_rss():
    import email.utils as eu
    items = []
    for u in updates:
        d = dt.datetime.fromisoformat(u["date"]).replace(tzinfo=dt.timezone.utc)
        body = re.sub(r"\{\{[^}]+\}\}", "", u["summary"] + "<ul>" + "".join(f"<li>{p}</li>" for p in u["points"]) + "</ul>")
        items.append(f"<item><title>{html.escape(u['title'])}</title><link>https://zecdesk.com/updates.html#u-{u['id']}</link>"
                     f"<guid isPermaLink=\"false\">zec-ir-{u['id']}</guid><pubDate>{eu.format_datetime(d)}</pubDate><description>{html.escape(re.sub(r'href="(?!https?:|mailto:|#)([^"]+)"', r'href="https://zecdesk.com/\1"', body))}</description></item>")
    for c in json.loads((ROOT / "data" / "corrections.json").read_text()):
        d = dt.datetime.fromisoformat(c["d"]).replace(tzinfo=dt.timezone.utc)
        stem = c["page"].split("#")[0].replace(".html", "")
        page = {"index": "Overview", "faq": "FAQ"}.get(stem, stem.capitalize())
        cid = hashlib.sha1((c["d"] + c["page"] + c["was"]).encode()).hexdigest()[:12]
        body = f"<p><b>Was:</b> {html.escape(c['was'])}</p><p><b>Now:</b> {html.escape(c['now'])}</p><p>{html.escape(c['why'])}</p>"
        items.append(f"<item><title>Correction ({page}): {html.escape(c['now'] if len(c['now']) <= 100 else c['now'][:100].rsplit(' ', 1)[0] + '…')}</title><link>https://zecdesk.com/{c['page']}</link>"
                     f"<guid isPermaLink=\"false\">zec-ir-fix-{cid}</guid><pubDate>{eu.format_datetime(d)}</pubDate><category>Correction</category><description>{html.escape(body)}</description></item>")
    rss = ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>ZEC Desk: holder updates and corrections (independently run)</title>'
           '<link>https://zecdesk.com/updates.html</link><description>Plain-English updates on Zcash for holders and investors. Independently run, unaffiliated.</description>'
           + "".join(items) + "</channel></rss>")
    (OUT / "updates.xml").write_text(rss)
def write_ics():
    """Subscribable calendar (calendar.ics) from data/events.json; block-height dates projected at 25 s/block.
    UIDs are stable per event title so subscribed calendars update in place."""
    import hashlib
    try:
        height = json.loads((OUT / "data" / "live.json").read_text()).get("height")
    except Exception:
        height = None
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    esc = lambda x: re.sub(r"([\\;,])", r"\\\1", x).replace("\n", " ")
    def fold(line):  # RFC 5545: lines at most 75 octets, continuation lines start with a space
        out, cur = [], ""
        for ch in line:
            if len((cur + ch).encode()) > 73:
                out.append(cur); cur = ""
            cur += ch
        return "\r\n ".join(out + [cur])
    ev = []
    for e in json.loads((DATA / "events.json").read_text()):
        if e.get("height"):
            if not height:
                continue
            t = now + dt.timedelta(seconds=(e["height"] - height) * 25)
            note = f" Projected from block {e['height']:,}; can drift by days."
        else:
            t = dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00"))
            note = ""
        if t.tzinfo is None:
            t = t.replace(tzinfo=dt.timezone.utc)
        if t < now - dt.timedelta(days=30):
            continue
        d0, d1 = t.strftime("%Y%m%d"), (t + dt.timedelta(days=1)).strftime("%Y%m%d")
        if e.get("end"):
            d1 = (dt.datetime.fromisoformat(e["end"].replace("Z", "+00:00")) + dt.timedelta(days=1)).strftime("%Y%m%d")
        text = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<a\b[^>]*>.*?</a>", "", re.sub(r"\{\{[^}]+\}\}", "", e["text"])))).strip()  # drop in-page links (their text dangles without the link)
        uid = hashlib.sha1(e["title"].encode()).hexdigest()[:16]
        ev += ["BEGIN:VEVENT", f"UID:{uid}@zec-ir", f"DTSTAMP:{stamp}", f"DTSTART;VALUE=DATE:{d0}", f"DTEND;VALUE=DATE:{d1}",
               fold("SUMMARY:" + esc("Zcash: " + html.unescape(e["title"]))),
               fold("DESCRIPTION:" + esc(text + note + " Source and details: https://zecdesk.com/calendar.html")), "END:VEVENT"]
    cal = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ZEC IR (independently run)//Calendar//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
           "X-WR-CALNAME:Zcash dates (ZEC IR, independently run)", "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H", *ev, "END:VCALENDAR"]
    (OUT / "calendar.ics").write_text("\r\n".join(cal) + "\r\n")



def write_csv():
    """Downloadable CSVs (site/data/*.csv) from the live JSON the site already uses. Returns {name: (rows, first, last)}."""
    import csv, io
    D = OUT / "data"
    day = lambda ms: dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
    meta = {}

    def save(name, header, rows):
        buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(header); w.writerows(rows)
        (D / name).write_text(buf.getvalue())
        meta[name] = (len(rows), rows[0][0] if rows else "", rows[-1][0] if rows else "")

    try:
        usd = {day(t): v for t, v in json.loads((D / "price.json").read_text())}
        btc = {day(t): v for t, v in json.loads((D / "price_btc.json").read_text())}
        save("zec-price-daily.csv", ["date", "zec_usd", "zec_btc"], [[d, usd.get(d, ""), btc.get(d, "")] for d in sorted(set(usd) | set(btc))])
    except Exception as e:
        print("csv price skipped:", e)
    try:
        H = json.loads((D / "history.json").read_text())
        cols = ["transparent", "sprout", "sapling", "orchard", "ironwood", "shielded", "total"]
        m = {c: {day(r[0]): r[1] for r in H.get(c, [])} for c in cols}
        for c in cols:  # drop placeholder zeros before a pool existed
            first = next((d for d in sorted(m[c]) if m[c][d]), None)
            m[c] = {d: v for d, v in m[c].items() if first and d >= first}
        dates = sorted(set().union(*[set(v) for v in m.values()]))
        save("zec-pools.csv", ["date"] + [c + "_zec" for c in cols], [[d] + [m[c].get(d, "") for c in cols] for d in dates])
        save("zec-hashrate.csv", ["date", "hashrate_sol_per_s"], [[day(t), v] for t, v in H.get("hashrate", [])])
    except Exception as e:
        print("csv history skipped:", e)
    try:
        Z = json.loads((ROOT / "assets" / "data" / "zcsh-daily.json").read_text())
        save("zcsh-zec-daily.csv", ["date", "zec_held_est"], [[day(t), v] for t, v in Z])
        # Daily net flows (creations minus redemptions): change in ZEC held, with the 2.5%/yr fee (paid in ZEC) added back,
        # priced at the ZEC/USD price stamped 00:00 UTC the next day (the end of the trading day in UTC terms).
        px = {day(t): v for t, v in json.loads((D / "price.json").read_text())}
        fl = []
        for (t0, h0), (t1, h1) in zip(Z, Z[1:]):
            gap = (t1 - t0) / 864e5
            f = round(h1 - h0 * (1 - 0.025 * gap / 365))
            p = px.get(day(t1 + 864e5)) or px.get(day(t1))
            fl.append([day(t1), h1, f, p, round(f * p) if p else None])
        save("zcsh-flows-daily.csv", ["date", "zec_held_est", "net_flow_zec_est", "zec_usd", "net_flow_usd_est"], fl)
        (D / "etf-flows.json").write_text(json.dumps({"fund": "ZCSH", "first": day(Z[0][0]), "first_held": Z[0][1], "rows": fl}, separators=(",", ":")))
    except Exception as e:
        print("csv zcsh skipped:", e)
    return meta


now = dt.datetime.now(dt.timezone.utc)
errors = []
warnings = []


def partial(name):
    p = SRC / "partials" / f"{name}.html"
    if not p.exists():
        errors.append(f"missing partial {name}")
        return ""
    return p.read_text()


def gl_slug(th):
    t = re.sub(r"<[^>]+>", "", th).split(" · ")[0]
    t = re.sub(r"\s*\(.*\)$", "", t)
    return re.sub(r"[^a-z0-9]+", "-", t.lower().replace("'", "")).strip("-")


def qa_ids(doc):
    """Give every FAQ question without an id a stable anchor from its wording, so answers can be linked and searched."""
    seen = set(re.findall(r'\sid="([\w-]+)"', doc))
    def add(m):
        if re.search(r'\sid="', m.group(1)):
            return m.group(0)
        q = re.sub(r"<[^>]+>", "", m.group(2)).lower().replace("'", "").replace("\u2019", "")
        slug = "q-" + "-".join(re.sub(r"[^a-z0-9]+", " ", q).split()[:7])
        base, n = slug, 2
        while slug in seen:
            slug, n = f"{base}-{n}", n + 1
        seen.add(slug)
        return f'<details{m.group(1)} id="{slug}"><summary>{m.group(2)}</summary>'
    return re.sub(r'<details([^>]*class="qa"[^>]*)><summary>(.*?)</summary>', add, doc, flags=re.S)


def glossary_az(doc):
    """Glossary page: give every row an anchor (slug of its first term) and sort rows A-Z."""
    m = re.search(r'(<table class="facts"[^>]*>\s*)(.*?)(\s*</table>)', doc, re.S)
    if not m:
        return doc
    rows = re.findall(r"<tr[^>]*><th>.*?</th><td>.*?</td></tr>", m.group(2), re.S)
    out, seen = [], set()
    for r in rows:
        th = re.search(r"<th>(.*?)</th>", r, re.S).group(1)
        sid = gl_slug(th)
        assert sid not in seen, f"duplicate glossary anchor {sid}"
        seen.add(sid)
        key = re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", th).lower())
        out.append((key, re.sub(r"^<tr[^>]*>", f'<tr id="{sid}">', r)))
    out.sort()
    body = "\n      ".join(r for _, r in out)
    return doc[: m.start()] + m.group(1) + body + m.group(3) + doc[m.end():]


def heading_outline(doc):
    """Renumber headings inside <main> so levels never skip (h2 -> h4 becomes h2 -> h3), for screen-reader outlines.
    A renumbered heading keeps its original look through class lvN (site.css styles .lvN like hN). <template> skipped."""
    a, b = doc.find("<main"), doc.rfind("</main>")
    if a < 0 or b < 0:
        return doc
    main = doc[a:b]
    parts = re.split(r"(<template\b.*?</template>)", main, flags=re.S)
    stack = []
    def fix(m):
        L = int(m.group(2))
        while stack and stack[-1][0] >= L:
            stack.pop()
        new = min(L, stack[-1][1] + 1) if stack else min(L, 1)
        stack.append((L, new))
        if m.group(1) == "/":
            raise AssertionError
        attrs = m.group(3)
        if new != L:
            if 'class="' in attrs:
                attrs = attrs.replace('class="', f'class="lv{L} ', 1)
            else:
                attrs = f' class="lv{L}"' + attrs
        return f"<h{new}{attrs}>", (L, new)
    out = []
    for part in parts:
        if part.startswith("<template"):
            out.append(part); continue
        res, pos, closes = [], 0, []
        for m in re.finditer(r"<(/?)h([1-6])\b([^>]*)>", part):
            res.append(part[pos:m.start()]); pos = m.end()
            if m.group(1) == "/":
                L = int(m.group(2)); new = closes.pop() if closes else L
                res.append(f"</h{new}>")
            else:
                tag, (L, new) = fix(m); closes.append(new); res.append(tag)
        res.append(part[pos:]); out.append("".join(res))
    return doc[:a] + "".join(out) + doc[b:]


def mono_onchain(doc):
    """Typeset block heights in monospace (crypto-native, and tabular for scanning). Text nodes in <body> only;
    skips script/style/title/textarea/pre and anything already inside a .mono element."""
    head, sep, body = doc.partition("<body")
    if not sep:
        return doc
    parts = re.split(r"(<[^>]+>)", body)
    skip, mono_depth, out = 0, 0, []
    num = re.compile(r"(\b(?:[Bb]locks?|[Hh]eight) (?:height )?)(\d{1,3}(?:,\d{3})+|\d{6,8})\b")
    for part in parts:
        if part.startswith("<"):
            t = re.match(r"<(/?)([a-zA-Z0-9]+)", part)
            if t:
                name, closing = t.group(2).lower(), bool(t.group(1))
                if name in ("script", "style", "title", "textarea", "pre", "code"):
                    skip += -1 if closing else 1
                elif 'class="mono' in part or "class='mono" in part:
                    mono_depth += 1
                elif closing and mono_depth and name in ("span", "td", "b", "code"):
                    mono_depth -= 1
            out.append(part)
        else:
            out.append(part if skip or mono_depth else num.sub(r'\1<span class="mono">\2</span>', part))
    return head + sep + "".join(out)


def render(text, ctx, cited):
    # includes first (allow nesting a few levels)
    for _ in range(4):
        text = re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", lambda m: partial(m.group(1)), text)
    # The price links to the overview chart. Only the overview hosts the alerts dialog.
    if "{{#overview}}" in text:
        def overview_block(match):
            home, _, other = match[1].partition("{{else}}")
            return home if ctx["stem"] == "index" else other
        text = re.sub(r"\{\{#overview\}\}(.*?)\{\{/overview\}\}", overview_block, text, flags=re.S)
    if "{{updates}}" in text:
        text = text.replace("{{updates}}", updates_html())
    if "{{bibliography}}" in text:
        text = text.replace("{{bibliography}}", bibliography_html())
    if "{{events}}" in text:
        text = text.replace("{{events}}", events_html())
    text = re.sub(r"\{\{corrections:(\d+)\}\}", lambda m: corrections_html(int(m.group(1))), text)
    if "{{corrections}}" in text:
        text = text.replace("{{corrections}}", corrections_html())
    if "{{changelog}}" in text:
        text = text.replace("{{changelog}}", changelog_html())
    if "{{latest_update}}" in text:
        text = text.replace("{{latest_update}}", latest_update_html())

    def srcmark(sid):
        if not sid:
            return ""
        out = []
        for s in [x.strip() for x in sid.split(",") if x.strip()]:
            if s not in sources:
                errors.append(f"{ctx['path']}: unknown source {s}")
                continue
            if s not in cited:
                cited.append(s)
            n = cited.index(s) + 1
            out.append(f'<a class="src" href="#src-{s}" title="{html.escape(sources[s]["t"])}">{n}</a>')
        return '<span class="src-sep">,</span>'.join(out)

    def fact(m):
        kind, key = m.group(1), m.group(2)
        if kind == "fs" and key not in facts and key in sources:
            return srcmark(key)
        if key not in facts:
            errors.append(f"{ctx['path']}: unknown fact {key}")
            return f"[[{key}]]"
        f = facts[key]
        if kind == "fv":
            return f["v"]
        if kind == "fs":
            return srcmark(f.get("src"))
        if kind == "asof":
            return f.get("as_of", "")
        return f["v"] + srcmark(f.get("src"))

    text = re.sub(r"\{\{(f|fv|fs|asof):([\w.-]+)\}\}", fact, text)
    text = re.sub(r"\{\{src:([\w,]+)\}\}", lambda m: srcmark(m.group(1)), text)
    for k, v in ctx.items():
        text = text.replace("{{" + k + "}}", str(v))
    return text


def source_list(cited):
    if not cited:
        return ""
    items = []
    for s in cited:
        src = sources[s]
        items.append(
            f'<li id="src-{s}"><a href="{html.escape(src["u"])}" rel="noopener" target="_blank">'
            f'{html.escape(src["t"])}</a>{(" — " + html.escape(src["d"])) if src.get("d") else ""}</li>'
        )
    return '<ol class="sources">' + "".join(items) + "</ol>"


def three_year_spark(filename, series=None):
    """Render the trend from the same three calendar years as the interactive chart."""
    try:
        data = json.loads((OUT / "data" / filename).read_text())
        rows = data[series] if series else data
        points = [(x, y) for x, y in rows if isinstance(x, (int, float)) and isinstance(y, (int, float))
                  and math.isfinite(x) and math.isfinite(y)]
        if len(points) < 2:
            return ""
        end = dt.datetime.fromtimestamp(points[-1][0] / 1000, dt.timezone.utc)
        # Match JS setUTCFullYear: February 29 rolls to March 1.
        start = end.replace(year=end.year - 3, day=1) + dt.timedelta(days=end.day - 1)
        points = [(x, y) for x, y in points if x >= start.timestamp() * 1000]
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        return ""
    if len(points) < 2 or points[-1][0] <= points[0][0]:
        return ""
    xs, ys = zip(*points)
    lo, hi = min(ys), max(ys)
    xscale = 160 / (xs[-1] - xs[0])
    yscale = 30 / (hi - lo) if hi > lo else 0
    coords = [f"{(x - xs[0]) * xscale:.1f} {32 - (y - lo) * yscale if yscale else 17:.1f}" for x, y in points]
    path = "M" + "L".join(coords)
    color = "#d39500" if ys[-1] >= ys[0] else "#b3261e"
    return (f'<path d="{path}L160 34L0 34Z" fill="{color}" fill-opacity=".14"/>'
            f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.6" vector-effect="non-scaling-stroke"/>')


def homepage_market():
    """Publish both ranks and their source links together, even without browser API access."""
    f = OUT / "data" / "live.json"
    try:
        L = json.loads(f.read_text())
    except (OSError, ValueError):
        L = {}
    current = '<strong data-live="rank">—</strong> <a class="zec-provider" href="https://www.coingecko.com/en/coins/zcash" title="Current rank on CoinGecko">CG</a>'
    prior = "—"
    provider = L.get("rank_3y_source")
    cmc = provider == "CoinMarketCap"
    rank = L.get("rank_cmc" if cmc else "rank")
    if provider in ("CoinMarketCap", "CoinGecko") and rank and L.get("rank_3y") and L.get("rank_3y_date"):
        day = dt.date.fromisoformat(L["rank_3y_date"])
        link = f"https://coinmarketcap.com/historical/{day:%Y%m%d}/" if cmc else "data/live.json"
        label = "CMC" if cmc else "CG"
        if cmc:
            stamp = dt.datetime.fromisoformat(L["rank_cmc_time"].replace("Z", "+00:00"))
            current = (f'<strong>#{rank}</strong> <a class="zec-provider" href="https://coinmarketcap.com/currencies/zcash/" '
                       f'title="CoinMarketCap rank on {stamp:%-d %b %Y at %H:%M} UTC">CMC</a>')
        prior = (f'<strong>#{L["rank_3y"]}</strong> <a class="zec-provider" href="{link}" '
                 f'title="{provider} rank on {day:%-d %b %Y}">{label}</a>')

    # Use the same dated market cap as the top bar. Only round for display.
    btc = L.get("btc_mcap") if L.get("btc_time") else None
    ctx = dict(current_rank=current, prior_rank=prior, btc_billions="", btc_date="",
               price_spark=three_year_spark("price.json"), shielded_spark=three_year_spark("history.json", "shielded"),
               shielded_hidden="" if L.get("price") and L.get("shielded") is not None else " hidden")
    if btc:
        day = dt.date.fromisoformat(L["btc_time"][:10])
        ctx.update(btc_billions=btc / 1e9, btc_date=f" · {day:%-d %b %Y}")
    for key, share in (("size", 100), ("1", 1), ("5", 5), ("10", 10)):
        value = (btc or 0) * share / 100
        unit, scale = ("T", 1e12) if value >= 1e12 else ("B", 1e9)
        ctx["btc_" + key] = f"${value / scale:.2f}{unit}" if btc else "—"
    return ctx


def live_fallback(doc):
    """Fill empty data-live spans with the latest snapshot (site/data/live.json) so link previews,
    crawlers, print and no-JS readers see figures instead of dashes; site.js overwrites them on load."""
    f = OUT / "data" / "live.json"
    if not f.exists():
        return doc
    try:
        L = json.loads(f.read_text())
    except Exception:
        return doc
    m = re.search(r'<html[^>]*lang="(\w\w)', doc)
    lang = m.group(1) if m else "en"
    sep = "," if lang in ("en", "zh", "ja", "ko") else "\u202f" if lang in ("ru", "fr", "sk", "cs") else "."
    def grp(n):
        t = f"{n:,}"
        if lang == "es" and abs(n) < 10000:
            t = str(n)
        return t.replace(",", sep)
    dec = (lambda t: t) if lang in ("en", "zh", "ja", "ko") else (lambda t: t.replace(".", ","))
    def compact(v, pre=""):
        a = abs(v)
        for k, d, u in ((1e12, 2, "T"), (1e9, 2, "B"), (1e6, 2, "M")):
            if a >= k:
                return pre + dec(f"{v / k:.{d}f}") + u
        return pre + (dec(f"{v / 1e3:.1f}") + "K" if a >= 1e4 else grp(round(v)))
    def usd(v):
        return "$" + grp(round(v)) if v >= 100 else "$" + dec(f"{v:.2f}")
    pct = lambda v: dec(f"{v:.1f}") + "%"
    sgn = lambda v: ("+" if v >= 0 else "−") + dec(f"{abs(v):.1f}") + "%"
    P = L.get("pools") or {}
    pr, sup, sh = L.get("price"), L.get("supply"), L.get("shielded")
    R = {
        "price": lambda: "$" + grp(int(pr)) + dec(f"{pr % 1:.2f}")[1:],
        "btc_share": lambda: dec(f"{100 * L['mcap'] / L['btc_mcap']:.2f}") + "%" if L.get("btc_mcap") else None,
        "chg24": lambda: sgn(L["chg24"]),
        "shielded_usd": lambda: compact(sh * pr, "$"),
        "inflation_1y": lambda: dec(f"{100 * L['issuance_1y'] / sup:.2f}") + "%",
        "price0": lambda: usd(pr), "mcap": lambda: compact(L["mcap"], "$"), "fdv": lambda: compact(pr * 21e6, "$"),
        "vol24": lambda: compact(L["vol24"], "$"), "rank": lambda: "#" + str(L["rank"]),
        "chg7": lambda: sgn(L["chg7"]), "chg30": lambda: sgn(L["chg30"]), "chg1y": lambda: sgn(L["chg1y"]),
        "ath": lambda: usd(L["ath"]), "ath_chg_abs": lambda: f"{abs(L['ath_chg']):.0f}%",
        "below_peak26": lambda: f"{round((1 - pr / 1650) * 100)}%",
        "supply": lambda: compact(sup), "pct_mined": lambda: pct(sup / 21e6 * 100), "remaining": lambda: compact(21e6 - sup),
        "shielded": lambda: compact(sh), "pct_shielded": lambda: pct(sh / sup * 100),
        "pct_transparent": lambda: pct(P["transparent"] / sup * 100), "sapling": lambda: compact(P["sapling"]),
        "height": lambda: grp(L["height"]), "tx24": lambda: grp(L["tx24"]), "nodes": lambda: grp(L["nodes"]),
        "hashrate": lambda: dec(f"{L['hashrate'] / 1e9:.1f}") + " GSol/s",
        "blocktime": lambda: dec(f"{86400 / L['blocks24']:.1f}") + " s",
        "chain_size": lambda: f"{L['chain_size'] / 1e9:.0f} GB", "fee_med_usd": lambda: "$" + dec(f"{L['fee_med_usd']:.3f}"),
        "ccf_bal": lambda: grp(round(L["ccf_bal"])), "ccf_usd": lambda: compact(L["ccf_bal"] * pr, "$"),
        "ccf_cover": lambda: f"{int(L['ccf_bal'] * pr // 5867425)}×",
        "lockbox_c": lambda: compact(P["lockbox"]), "lockbox_i": lambda: grp(round(P["lockbox"])),
        "lockbox_usd": lambda: compact(P["lockbox"] * pr, "$"), "fdldf_c": lambda: grp(round(P["fdldf"])),
        "fdldf_usd": lambda: compact(P["fdldf"] * pr, "$"), "lockboxes_all": lambda: grp(round(P["lockbox"] + P["fdldf"])),
        "sprout": lambda: compact(P["sprout"]), "orchard": lambda: compact(P["orchard"]),
        "ironwood": lambda: compact(P["ironwood"]),
        "pct_ironwood_sh": lambda: f"{round(P['ironwood'] / sh * 100)}%" if P.get("ironwood") and sh else None,
        "zcg_runway": lambda: f"about {6 * pr / 1300:.1f} years" if lang == "en" else None,
    }
    # Preserve the last known figures in the market bar and cards if a request fails.
    stamps = dict.fromkeys(("supply", "pct_mined", "inflation_1y", "shielded", "pct_shielded", "shielded_usd"), "snapshot_time")
    stamps.update(dict.fromkeys(("price", "chg24", "chg1y", "mcap"), "market_time"))
    stamps["btc_share"] = "btc_time"

    def sub(m):
        fn = R.get(m.group(2))
        if not fn:
            return m.group(0)
        try:
            v = fn()
        except Exception:
            return m.group(0)
        tag = m.group(1)
        stamp = stamps.get(m.group(2))
        if stamp and L.get(stamp):
            tag = tag[:-1] + f' data-asof="{html.escape(L[stamp])}">'
        return tag + html.escape(v) + m.group(3) if v else m.group(0)
    # fill every span we can compute, not just "—" placeholders: a figure typed into the page when it was written goes stale for print, previews and no-JS readers
    return re.sub(r'(<[a-z0-9]+ [^>]*data-live="(\w+)"[^>]*>)[^<]*(</)', sub, doc)


def faq_ld(doc, url):
    """schema.org FAQPage JSON-LD from the page's <details class="qa"> blocks (search engines; no tracking)."""
    items = []
    for q, a in re.findall(r'<details class="qa"[^>]*>\s*<summary>(.*?)</summary>\s*<div class="a">(.*?)</div>\s*</details>', doc, re.S):
        a = re.sub(r'<a class="src"[^>]*>.*?</a>|<span class="src-sep">,</span>', "", a)
        a = re.sub(r'<a class="qa-link".*?</a>', "", a)
        txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", a))).strip()
        txt = re.sub(r"\s+([.,;:)])", r"\1", re.sub(r"\(\s+", "(", txt))
        qq = html.unescape(re.sub(r"<[^>]+>", "", q)).strip()
        if qq and txt:
            items.append({"@type": "Question", "name": qq, "acceptedAnswer": {"@type": "Answer", "text": txt}})
    if not items:
        return doc
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "url": url, "mainEntity": items}
    tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    return doc.replace("</head>", tag + "</head>", 1)


def build():
    if OUT.exists():
        for p in OUT.iterdir():
            if p.name == "data":  # live data written by update.py is kept
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    (OUT / "CNAME").write_text("zecdesk.com\n")  # GitHub Pages custom domain; deploys force-push, so it must be in every build
    (OUT / "data").mkdir(exist_ok=True)
    # curated data is published too (client JS reads it)
    for p in DATA.glob("*.json"):
        shutil.copy(p, OUT / "data" / p.name)

    pages = sorted((SRC / "pages").glob("*.html"))
    sitemap = []
    for page in pages:
        raw = page.read_text()
        meta = {}
        m = re.match(r"\s*<!--meta\s*(.*?)-->", raw, re.S)
        if m:
            for line in m.group(1).strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            raw = raw[m.end():]
        ctx = {
            "title": meta.get("title", page.stem),
            "description": meta.get("description", ""),
            "nav": meta.get("nav", page.stem),
            "path": page.name,
            "stem": page.stem,
            "lang": meta.get("lang", "en"),
            "ogimg": f"og/{page.stem}.png" if (ROOT / "assets" / "img" / "og" / f"{page.stem}.png").exists() else "og.png",
            "build_date": now.strftime("%-d %B %Y"),
            "build_iso": now.isoformat(timespec="minutes"),
            "page_updated": page_updated(page, meta.get("lang", "en").split("-")[0]),
            "feedcount": str(len(json.loads((DATA / "feeds.json").read_text()))),
        }
        if page.stem == "index":
            ctx.update(homepage_market())
        # per-page independent fact-check date and how many logged corrections concern this page
        fc = FACTCHECKS.get(page.stem)
        ncx = sum(1 for c in CORRECTIONS if c["page"].split("#")[0] == page.name)
        if fc:
            d = dt.date.fromisoformat(fc)
            if (now.date() - d).days > 30:
                warnings.append(f"{page.name}: last independent fact-check {fc} is over 30 days old")
            ctx["factcheck"] = (f'<br>This page was fact-checked claim by claim against primary sources on <span class="num">{d.day} {d.strftime("%B %Y")}</span>'
                                + (f'; <a href="about.html?page={page.stem}#corrections">{ncx} correction{"s" if ncx != 1 else ""} logged</a>.' if ncx else ".") )
        else:
            ctx["factcheck"] = ""
        cited = []
        body = render(raw, ctx, cited)
        body = body.replace("{{sources}}", source_list(cited))
        doc = render(partial("head") + partial("header"), ctx, cited) + body + render(partial("footer"), ctx, cited)
        for asset in ("assets/css/site.css", "assets/js/site.js"):
            h = hashlib.sha1((ROOT / asset).read_bytes()).hexdigest()[:10]
            doc = doc.replace(f'"{asset}"', f'"{asset}?v={h}"')
        # mark current nav item
        doc = re.sub(
            r'(<a [^>]*data-nav="' + re.escape(page.stem) + r'")',
            r'\1 aria-current="page"',
            doc,
        )
        for i, js in enumerate(re.findall(r"<script>(.*?)</script>", doc, re.S)):
            if shutil.which("node"):
                import subprocess, tempfile
                with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as tf:
                    tf.write(js)
                r = subprocess.run(["node", "--check", tf.name], capture_output=True, text=True)
                os.unlink(tf.name)
                if r.returncode:
                    errors.append(f"{page.name}: inline script {i} syntax error: " + (r.stderr.strip().splitlines() or [""])[-1][:200])
        # regression guard: phrases that were corrected in fact-checks must not come back
        for g in GUARD:
            if page.name in g.get("skip", []):
                continue
            if g.get("while_tentative") and not any(g["while_tentative"] in e.get("title", "") and e.get("tentative") for e in json.loads((DATA / "events.json").read_text())):
                continue  # rule only applies while that event is still unconfirmed
            m = re.search(g["re"], re.sub(r"<[^>]+>", " ", re.sub(r'<div class="clog">.*?</ul></div>|<span class="cx-was">.*?</span>', "", doc, flags=re.S)))
            if m:
                errors.append(f"{page.name}: corrected claim reappeared: '{m.group(0)}' ({g['why']})")
        # a link inside a link is invalid HTML: browsers close the outer one early and the layout breaks
        depth = nested = 0
        for m in re.finditer(r"<(/?)a[\s>]", re.sub(r"<(script|template)\b.*?</\1>", "", doc, flags=re.S)):
            if m.group(1):
                depth = max(0, depth - 1)
            else:
                nested += bool(depth)
                depth += 1
        if nested:
            errors.append(f"{page.name}: {nested} link(s) nested inside another link (e.g. a citation inside a card link)")
        dangling = set(re.findall(r'href="#src-([\w-]+)"', doc)) - set(re.findall(r'id="src-([\w-]+)"', doc))
        if dangling:
            errors.append(f"{page.name}: citations with no entry in the page's source list (add {{{{sources}}}}?): {sorted(dangling)[:6]}")
        # report events cite by key via a hidden template (#evSrc): every key used must be in it, or the citation silently vanishes
        if 'id="evSrc"' in doc:
            have = set(re.findall(r'href="#src-([\w-]+)"', doc[doc.find('id="evSrc"'):]))
            used = set(k for m in re.finditer(r'\["[^"]*", "(?:[^"\\]|\\.)*", "([a-z0-9_,]+)"\]', doc) for k in m.group(1).split(","))
            if used - have:
                errors.append(f"{page.name}: report event sources missing from #evSrc: {sorted(used - have)}")
        leftover = re.findall(r"\{\{[^}]+\}\}", doc)
        if leftover:
            errors.append(f"{page.name}: unrendered tags {sorted(set(leftover))[:6]}")
        doc = heading_outline(mono_onchain(doc))
        if page.name == "glossary.html":
            doc = glossary_az(doc)
        if 'class="qa"' in doc:
            doc = qa_ids(doc)
        if meta.get("search"):  # extra search terms for this page (what people type, not on-page wording)
            doc = doc.replace("</title>", '</title>\n<meta name="zsearch" content="' + html.escape(meta["search"]) + '">', 1)
        doc = live_fallback(doc)
        have = {f.name for f in (SRC / "pages").glob("*.html")}
        grp = next(([(c, nm, (o if k == 2 else g), hl) for c, nm, o, g, hl in LANGS if (o if k == 2 else g) in have]
                    for k in (2, 3) if page.name in [x[k] for x in LANGS]), None)
        url = lambda fn: "https://zecdesk.com/" + ("" if fn == "index.html" else fn)
        doc = doc.replace("<!--hreflang-->", "\n".join(f'<link rel="alternate" hreflang="{hl}" href="{url(fn)}">' for c, nm, fn, hl in grp) + f'\n<link rel="alternate" hreflang="x-default" href="{url(grp[0][2])}">' if grp else "", 1)
        if grp:  # links to the same page in every other language
            doc = doc.replace("<!--langlinks-->", " · ".join(f'<a href="{fn}" hreflang="{hl}" lang="{hl}">{nm}</a>' for c, nm, fn, hl in grp if fn != page.name))
        doc = doc.replace("<!--footerlangs-->", " · ".join(f'<a href="{o}" hreflang="{hl}" lang="{hl}">{nm}</a>' for c, nm, o, g, hl in LANGS[1:] if o in have))
        if page.name == "index.html":
            doc = doc.replace('<link rel="canonical" href="https://zecdesk.com/index.html">', '<link rel="canonical" href="https://zecdesk.com/">', 1)
        if 'class="qa"' in doc:
            doc = faq_ld(doc, f"https://zecdesk.com/{page.name}")
        if page.name == "index.html":
            doc = doc.replace("</head>", '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite","name":"ZEC Desk (independently run)","url":"https://zecdesk.com/","description":"Independently run, unaffiliated investor-relations site for Zcash (ZEC). Not investment advice."}</script>\n</head>', 1)
        if page.name == "404.html":
            doc = doc.replace("<head>", '<head>\n<base href="/">', 1)
        # Keep page heroes clean: move the "Last reviewed / Status / Data through" line to one quiet line at the end of the page.
        m = re.search(r'<section class="page-hero"[^>]*>(?:(?!</section>).)*?(\s*<p class="asof"[^>]*>.*?</p>)', doc, re.S)
        if m and 'class="tag' not in m.group(1):  # a line carrying a status legend stays with it
            asof = m.group(1)
            doc = doc[:m.start(1)] + doc[m.end(1):]
            doc = doc.replace("</main>", f'<div class="wrap page-info">{asof.strip()}</div>\n</main>', 1)
        (OUT / page.name).write_text(doc)
        sitemap.append(page.name)

    write_rss()
    write_ics()
    write_csv()
    base = "https://zecdesk.com/"
    # sources page: a "cited on" link only gets a #src- anchor if that page actually lists the source (deck/factsheet cite inline without a list)
    sp = OUT / "sources.html"
    if sp.exists():
        pid = {}
        def fix(m):
            fn, sid = m.group(1), m.group(2)
            if fn not in pid:
                f = OUT / fn
                pid[fn] = set(re.findall(r'id="src-([\w-]+)"', f.read_text())) if f.exists() else set()
            return f'href="{fn}#src-{sid}"' if sid in pid[fn] else f'href="{fn}"'
        sp.write_text(re.sub(r'href="([\w-]+\.html)#src-([\w-]+)"', fix, sp.read_text()))
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{base}{'' if p == 'index.html' else p}</loc><lastmod>{now.date()}</lastmod></url>" for p in sitemap if p != "404.html") + "</urlset>")
    # site search index: one entry per section with an id, plus the page itself
    idx = []
    for f in sorted(OUT.glob("*.html")):
        if f.name == "404.html":
            continue
        d = f.read_text()
        main = d[d.find("<main"):d.find("</main>")] if "<main" in d else d
        main = re.sub(r"<(script|style|template)[^>]*>.*?</\1>", " ", main, flags=re.S)
        main = re.sub(r'<a class="src"[^>]*>.*?</a>|<span class="src-sep">,</span>', "", main)
        main = re.sub(r'<div class="srch" id="srch".*?<ol class="srch-r"[^>]*></ol>\s*</div>\s*</div>', " ", main, flags=re.S)  # search dialog markup
        lang = (re.search(r'<html lang="([A-Za-z-]+)"', d) or [None, "en"])[1]
        main = re.sub(r'<h3 class="eyebrow">[^<]*Sources</h3><ol class="sources".*?</ol>', " ", main, flags=re.S | re.I)  # source lists
        main = re.sub(r'<span class="cx-was">.*?</span>', " ", main, flags=re.S)  # corrected (old) claims in the corrections log
        main = re.sub(r">\s*(Loading…|—)\s*<", "><", main)  # placeholders filled by JavaScript
        title = re.search(r"<title>(.*?)</title>", d, re.S).group(1).split(" · ")[0]
        clean = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r'<summary>Read all \d+ points</summary>|<a class="textlink" href="updates\.html#u-[^"]+">Permalink</a>', " ", x)))).strip()
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", main, re.S)
        lede = re.search(r'<p class="lede">(.*?)</p>', main, re.S)
        kw = re.search(r'<meta name="zsearch" content="([^"]*)"', d)
        idx.append({"u": f.name, "p": title, "h": clean(h1.group(1)) if h1 else title, "t": clean(lede.group(1))[:220] if lede else "", "l": lang, **({"k": html.unescape(kw.group(1))} if kw else {})})
        for m in re.finditer(r'<(section|article|div|li|tr)[^>]*\sid="([\w-]+)"[^>]*>(.*?)(?=<(?:section|article)[^>]*\sid="|</main>|$)', main, re.S):
            if re.search(r"\shidden[\s>=]", m.group(0)[:300].split(">")[0] + ">"):  # empty JS placeholders (e.g. 'since your last visit')
                continue
            body = m.group(3)
            hh = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S) or re.search(r"<h[3-4][^>]*>(.*?)</h[3-4]>", body, re.S) or re.search(r"<th>(.*?)</th>", body, re.S)
            if not hh:
                continue
            txt = clean(body)
            if m.group(2) in ("srch", "changelog"):  # search dialog; commit log is noise
                continue
            idx.append({"u": f.name + "#" + m.group(2), "p": title, "h": clean(hh.group(1)), "t": txt[:1400], "l": lang})
        # tab panels (nested inside sections): each gets its own entry, so a result opens that tab
        for m in re.finditer(r'<div(?=[^>]*\sdata-tab="([^"]+)")(?=[^>]*\sid="([\w-]+)")[^>]*>(.*?)(?=<div[^>]*\sdata-tab="|</section>)', main, re.S):
            head = [h for h in re.findall(r"<h2[^>]*>(.*?)</h2>", main[:m.start()], re.S)]
            label = clean(m.group(1)) + (" · " + clean(head[-1]) if head else "")
            idx.append({"u": f.name + "#" + m.group(2), "p": title, "h": label, "t": clean(m.group(3))[:1400], "l": lang})
        for attrs, q, ans in re.findall(r"<details([^>]*)><summary>(.*?)</summary>(.*?)</details>", main, re.S):
            did = re.search(r'\sid="([\w-]+)"', attrs)
            idx.append({"u": f.name + ("#" + did.group(1) if did else ""), "p": title, "h": clean(q), "t": clean(ans)[:600], "l": lang})
        for hid, hh, rest in re.findall(r'<h3[^>]*\sid="([\w-]+)"[^>]*>(.*?)</h3>(.*?)(?=<h[23][\s>]|</section>)', main, re.S):
            idx.append({"u": f.name + "#" + hid, "p": title, "h": clean(hh), "t": clean(rest)[:1400], "l": lang})
        if f.name == "glossary.html":
            for attrs, th, td in re.findall(r"<tr([^>]*)><th>(.*?)</th><td>(.*?)</td></tr>", main, re.S):
                tid = re.search(r'\sid="([\w-]+)"', attrs)
                idx.append({"u": f.name + ("#" + tid.group(1) if tid else ""), "p": title, "h": clean(th), "t": clean(td)[:400], "l": lang})
    (OUT / "data" / "search.json").write_text(json.dumps(idx, ensure_ascii=False))
    # removed pages (owner, 24 Dec 2026: quarterly report and fact sheet don't fit a crypto asset): keep old links working
    for old, new in (("report.html", "updates.html"), ("factsheet.html", "index.html"), ("deck.html", "index.html"), ("verify.html", "network.html"), ("valuation.html", "leverage.html")):
        (OUT / old).write_text(f'<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Moved</title><meta http-equiv="refresh" content="0; url={new}"><link rel="canonical" href="https://zecdesk.com/{new}"><p>This page was retired. <a href="{new}">Continue</a>.</p>')
    # internal links to page anchors that no longer exist (e.g. after a section was merged or renamed)
    _ids = {f.name: set(re.findall(r'\sid="([^"]+)"', f.read_text())) for f in OUT.glob("*.html")}
    _bad = set()
    for f in list(OUT.glob("*.html")) + list((OUT / "data").glob("*.json")):
        for pg, frag in re.findall(r'([a-z0-9-]+\.html)#([A-Za-z][\w-]*)', f.read_text()):
            if pg in _ids and frag not in _ids[pg] and not (pg == "report.html" and re.match(r"\d{4}", frag)) and not frag.endswith("-"):
                _bad.add(f"{f.name} -> {pg}#{frag}")
    for b in sorted(_bad):
        print("WARN broken anchor:", b)
    # stale "as of" dates next to ZCSH holdings: every "567,000 ZEC ... <date>" style mention should carry the fact's date
    try:
        _zd = dt.date.fromisoformat(facts["zcsh_holdings"]["as_of"])
        _want = f"{_zd.day} {_zd.strftime('%b')}"
        for f in sorted((SRC / "pages").glob("*.html")):
            for m in re.finditer(r"(ZCSH|Grayscale)[^<]{0,160}?\b(\d{1,2}) (Dec|Nov|Jan)(?:ember|uary)?\b", f.read_text()):
                ctx = m.group(0)
                if re.search(r"\d{3},\d{3} ZEC|≈?\d{3}K ZEC|567,000|holdings", ctx) and f"{m.group(2)} {m.group(3)}" != _want and "30 Sep" not in ctx[-20:]:
                    print(f"WARN ZCSH holdings date: {f.name}: …{ctx[-90:]}  (fact is {_want})")
    except Exception as e:
        print("zcsh date check skipped:", e)
    # glossary terms for inline tooltips (everyday words stay in the glossary but get no inline tooltip)
    NO_INLINE_TIP = {"Note"}
    gl = []
    gsrc = (SRC / "pages" / "glossary.html").read_text()
    for th, td in re.findall(r"<tr[^>]*><th>(.*?)</th><td>(.*?)</td></tr>", gsrc):
        terms = []
        for part in re.sub(r"<[^>]+>", "", th).split(" · "):
            m = re.match(r"(.+?)\s*\((.+)\)$", part.strip())
            terms += [m.group(1), m.group(2)] if m else [part.strip()]
        defn = re.sub(r"\{\{[^}]+\}\}", "", re.sub(r"<[^>]+>", "", td)).strip()
        gl.append({"terms": [t for t in terms if t and t not in NO_INLINE_TIP], "d": defn, "id": gl_slug(th)})
    (OUT / "data" / "glossary.json").write_text(json.dumps(gl, ensure_ascii=False))
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n")
    stale = [k for k, f in facts.items() if f.get("as_of") and (now.date() - dt.date.fromisoformat(f["as_of"])).days > 120]
    print(f"built {len(sitemap)} pages -> {OUT}")
    if warnings:
        print("note: " + "\n  ".join(warnings))
    if stale:
        print(f"note: {len(stale)} facts older than 120 days: {', '.join(stale[:12])}")
    if errors:
        print("ERRORS:\n  " + "\n  ".join(errors))
        sys.exit(1)


if __name__ == "__main__":
    build()
