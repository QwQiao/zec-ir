#!/usr/bin/env python3
"""Rendered-number sanity checks. Loads pages in headless Chrome (local server on :8765), then checks the text
users actually see: no NaN/undefined/Infinity, 'past year' figures dated within the past year, pool shares that add
up, and values inside their own stated ranges. Exit 1 on any failure. Run by deploy.sh after smoke.sh."""
import datetime as dt, html, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = __import__("os").environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765"
TODAY = dt.datetime.now(dt.timezone.utc).date()
fails = []


def dom(page):
    out = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--virtual-time-budget=12000", "--dump-dom", f"{BASE}/{page}"],
                         capture_output=True, text=True, timeout=90).stdout
    return out


def text(d):
    d = re.sub(r"<(script|style|template|noscript)\b.*?</\1>", " ", d, flags=re.S | re.I)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", d)))


def by_id(d, i):
    m = re.search(r'id="' + re.escape(i) + r'"[^>]*>(.*?)</', d, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else None


def dates(s):
    out = []
    for m in re.finditer(r"(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{4})", s or ""):
        out.append(dt.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%d %b %Y").date())
    return out


def money(s):
    return [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+(?:\.\d+)?)", s or "")]


def within_year(page, label, s):
    for d in dates(s):
        if (TODAY - d).days > 370:
            fails.append(f"{page}: {label} is labelled past year but shows {d} ({s!r})")


pages = sorted(p.name for p in (ROOT / "site").glob("*.html") if p.name not in ("404.html",))
cache = {}
for p in pages:
    d = dom(p)
    cache[p] = d
    # the changelog and corrections log quote commit messages and old text verbatim: not rendered figures
    t = text(re.sub(r'<div id="clogList"[^>]*>.*?</section>', " ", d, flags=re.S))
    for bad in ("NaN", "undefined", "Infinity", "[object Object]"):
        for m in re.finditer(r"(?<![\w.])" + re.escape(bad) + r"(?![\w])", t):
            fails.append(f"{p}: '{bad}' rendered: …{t[max(0, m.start() - 60):m.end() + 40]}…")
            break

# Heading outline: exactly one h1, no skipped levels (screen readers navigate by these)
for p, d in cache.items():
    b = re.sub(r"<(script|template)\b.*?</\1>", "", d, flags=re.S)
    hs = [int(x) for x in re.findall(r"<h([1-6])\b", b)]
    if hs.count(1) != 1:
        fails.append(f"{p}: {hs.count(1)} h1 headings")
    for x, y in zip(hs, hs[1:]):
        if y > x + 1:
            fails.append(f"{p}: heading skips h{x} -> h{y}")
            break

# Every chart with a data table has its show/hide button (tables are the accessible view of each chart)
for p, d in cache.items():
    t, b = d.count('class="chart-table'), d.count('class="tt"')
    if t != b:
        fails.append(f"{p}: {t} chart tables but {b} table buttons")

# Search index: every entry tagged with its page's real language (translated pages must not leak into English results)
import json as _j
for d in _j.loads((ROOT / "site" / "data" / "search.json").read_text()):
    pg = d["u"].split("#")[0]
    code = pg[len("guide-"):-5] if pg.startswith("guide-") else pg[:-5]
    want = {"pt": "pt-BR", "es": "es", "tr": "tr", "zh": "zh", "ja": "ja", "ko": "ko", "ru": "ru", "de": "de", "fr": "fr", "sk": "sk", "cs": "cs"}.get(code, "en")
    if d.get("l", "en") != want:
        fails.append(f"search.json: {d['u']} tagged {d.get('l')} (expected {want})")
        break

# Check both growth multiples against the balances and counts the reader sees.
growth = cache.get("shielded-pools.html", "").partition('class="pool-growth"')[2].partition("</table>")[0]
rows = re.findall(r"<td>([\d,]+)</td><td>([\d,.]+)(M?)</td><td>([\d.]+)×</td>", growth)
if len(rows) != 2:
    fails.append("shielded-pools.html: missing Orchard balance or transaction comparison")
for before, after, unit, multiple in rows:
    start = float(before.replace(",", ""))
    end = float(after.replace(",", "")) * (1_000_000 if unit == "M" else 1)
    if not start or round(end / start, 1) != float(multiple):
        fails.append(f"shielded-pools.html: {before} to {after}{unit} disagrees with {multiple}×")

# Network: the chart averages historical dollar totals. The footer is a single day.
activity_file = ROOT / "site/data/activity.json"
activity = _j.loads(activity_file.read_text()).get("rows", []) if activity_file.exists() else []
window = [r[7] for r in activity[-30:] if len(r) > 7 and r[7] is not None]
if len(window) >= 24 and len(activity) >= 60 and all(len(r) > 7 and r[7] is not None for r in activity[-60:-30]):
    network = cache.get("network.html", "")
    volume = network.partition('id="volChart"')[2].partition("</svg>")[0]
    label = re.search(r'class="lbl"[^>]*>\$([\d.,]+)([KMBT]?)<', volume)
    if not label or "Transparent output value (USD), 30-day average" not in volume:
        fails.append("network.html: missing transparent USD volume chart")
    else:
        scale = {"": 1, "K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}[label[2]]
        average = sum(window) / len(window)
        tolerance = scale * (0.005 if scale >= 1e9 else 0.5) + 1
        if abs(float(label[1].replace(",", "")) * scale - average) > tolerance:
            fails.append("network.html: check the 30-day average of transparent USD outputs")

# Leverage: past-year statistics
v = cache.get("leverage.html", "")
dd_label = by_id(v, "rsDDS") or ""
within_year("leverage.html", "max drawdown (rsDDS)", dd_label)
dd = by_id(v, "rsDD")
if dd and re.search(r"\d", dd) and float(re.sub(r"[^\d.]", "", dd)) >= 99:
    fails.append(f"leverage.html: worst fall {dd} is implausible for one year")
if dd and dd.startswith("−"):
    period = dates(dd_label)
    duration = re.search(r"· (\d+) days?\b", dd_label)
    if len(period) != 2 or not duration or not 0 < (period[1] - period[0]).days == int(duration[1]) <= 365:
        fails.append(f"leverage.html: inconsistent drawdown dates or duration: {dd_label}")

# Homepage: price inside its 52-week range; pool shares add up
i = cache.get("index.html", "")
def metric(key):
    match = re.search(r'data-live="' + key + r'"[^>]*>([^<]+)<', i)
    return match[1] if match else ""


# Check the printed and interactive benchmarks against unrounded values, allowing
# half of the last displayed hundredth for Bitcoin (B and T use different scales).
snapshot = _j.loads((ROOT / "site/data/live.json").read_text())
for version, doc in (("static", (ROOT / "site/index.html").read_text()), ("rendered", i)):
    for spark in ("spPx", "spSh"):
        if not re.search(r'<svg [^>]*id="' + spark + r'"[^>]*>\s*<path [^>]*d="M[\d. ]+L', doc):
            fails.append(f"index.html ({version}): missing three-year trend {spark}")
    scenarios = re.findall(r'<tr [^>]*data-billions="([\d.]*)">(.*?)</tr>', doc, re.S)
    if len(scenarios) != 4:
        fails.append(f"index.html ({version}): missing market scenarios")
    for pos, (size, row) in enumerate(scenarios):
        if pos == 3:
            btc = snapshot.get("btc_mcap") if snapshot.get("btc_time") else None
            if not btc:
                if size or row.count("—") != 4:
                    fails.append(f"index.html ({version}): missing BTC data must show dashes")
                continue
            if not size or abs(float(size) * 1e9 - btc) > 0.01:
                fails.append(f"index.html ({version}): Bitcoin benchmark differs from snapshot")
        cells = re.findall(r'<td(?: data-share="(\d+)")?>\$([\d.]+)([BT])</td>', row)
        if not size or [c[0] for c in cells] != ["", "1", "5", "10"]:
            fails.append(f"index.html ({version}): missing market value or share")
            continue
        for share, value, unit in cells:
            target = float(size) * int(share or 100) / 100
            scale = 1000 if unit == "T" else 1
            tolerance = 0.005001 * scale if pos == 3 else 0.001
            if abs(float(value) * scale - target) > tolerance:
                fails.append(f"index.html ({version}): incorrect {share or 100}% of {size} billion")

r52, px = money(by_id(i, "range52")), money(metric("price"))
past = snapshot.get("rank_3y")
if past:
    cmc = snapshot["rank_3y_source"] == "CoinMarketCap"
    stamp = snapshot["rank_cmc_time" if cmc else "market_time"]
    now = dt.date.fromisoformat(stamp[:10])
    try:
        day = now.replace(year=now.year - 3)
    except ValueError:
        day = now.replace(year=now.year - 3, day=28)
    label = "CMC" if cmc else "CG"
    if snapshot["rank_3y_date"] != day.isoformat() or by_id(i, "rankPast") != f"#{past}":
        fails.append("index.html: wrong three-year rank or date")
    if i.count(f'>{label}</a>') < 2 or (cmc and by_id(i, "rankNow") != f"#{snapshot['rank_cmc']}"):
        fails.append("index.html: ranks must use a single provider")
elif by_id(i, "rankPast") != "—":
    fails.append("index.html: unexpected historical rank")
for key, limit in (("btc_share", 100), ("inflation_1y", 10)):
    value = metric(key)
    if value == "—" and key == "btc_share" and not snapshot.get("btc_mcap"):
        continue  # No Bitcoin market cap was available even at build time.
    if not re.fullmatch(r"\d+(?:\.\d+)?%", value) or not 0 <= float(value[:-1]) < limit:
        fails.append(f"index.html: check {key}: {value}")
shielded = metric("shielded")
dollars = metric("shielded_usd")
if px and shielded.endswith("M") and dollars.endswith("B"):
    expected = px[0] * float(shielded[:-1]) / 1000
    if not dollars.startswith("$") or abs(float(dollars[1:-1]) - expected) > .02:
        fails.append("index.html: shielded USD inconsistent with ZEC balance and price")
if len(r52) == 2 and px and not (r52[0] * 0.97 <= px[0] <= r52[1] * 1.03):
    fails.append(f"index.html: price {px[0]} outside its 52-week range {r52}")
m = re.search(r'class="ps-meta">Transparent <b>([\d.]+)%</b> · Shielded <b>([\d.]+)%</b> · Lockboxes <b>([\d.]+)%</b>', i)
if m:
    tot = sum(float(x) for x in m.groups())
    if abs(tot - 100) > 0.6:
        fails.append(f"index.html: pool shares add to {tot:.1f}%")
elif 'data-pools' in i:  # the homepage strip is optional; Network data keeps the full chart
    fails.append("index.html: pool split did not render")

# The 27 Dec 2026 comparison uses one CoinMarketCap snapshot. Calculate the
# percentages before rounding the displayed market caps to billions.
debate = cache.get("debate.html", "")
price = text(debate.partition('id="price"')[2].partition("</article>")[0])
zec = 13_541_811_262.46
peers = {"Bitcoin": 991_187_115_444.56, "Ethereum": 192_999_295_438.57, "XRP": 50_312_663_019.05}
if f"${zec / 1e9:.2f}B on 27 Dec 2026" not in price:
    fails.append("debate.html: check the ZEC market cap and comparison date")
for asset, cap in peers.items():
    if f"{asset} ${cap / 1e9:.2f}B {zec / cap:.2%}" not in price:
        fails.append(f"debate.html: check market cap and ZEC share for {asset}")

# Orchard balances from the archived 26 Jul and 28 Dec 2026 UTC readings.
exited = 1 - 229_183.94 / 3_767_927
if f"roughly {exited:.0%}" not in text(cache.get("faq.html", "")):
    fails.append("faq.html: check the decline in Orchard's balance")

# Historical lookup renders a full comparison; return calculator filled
h = cache.get("history.html", "")
if len(re.findall(r'<tr[^>]*><th>', h[h.find('id="hlT"'):])) < 4:
    fails.append("history.html: comparison table did not render")
if not re.search(r'id="hlV">\$[\d,]+<', h):
    fails.append("history.html: return calculator empty")
roi = by_id(h, "hlRoi") or ""
then, quote = money(by_id(h, "hlPrice")), money(by_id(h, "hlQuote"))
if not re.fullmatch(r"[+−]?\d+(?:\.\d+)?%", roi) or roi != by_id(h, "hlVp"):
    fails.append("history.html: the one-ZEC return and calculator must agree")
elif not then or not quote or then[0] <= 0 or not dates(by_id(h, "hlTime")):
    fails.append("history.html: missing price or quote date on the return card")
else:
    # Allow for rounding the quote to cents and the return to one decimal place.
    pct = float(roi[:-1].replace("−", "-"))
    if abs(then[0] * (1 + pct / 100) - quote[0]) > 0.0051 + then[0] * 0.0005:
        fails.append("history.html: return disagrees with the displayed USD prices")

# This week in numbers: rows present, and every 'Compared with' date within 21 days
for pg in ("network.html", "updates.html"):
    w = cache.get(pg, "")
    seg = w[w.find('class="data wk-t"'):]
    rows = re.findall(r"<tr><th>", seg[:seg.find("</table>")])
    if len(rows) < 6:
        fails.append(f"{pg}: weekly table has {len(rows)} rows")
    for d in dates(text(seg[:seg.find("</table>")])):
        if (TODAY - d).days > 21:
            fails.append(f"{pg}: weekly table compares with {d}")
            break

# Compare closed quarters to the same data the site serves, so revisions don't break deploys.
def quarter_change(page, label, start, end):
    m = re.search(re.escape(label) + r" \S+ (?:ZEC )?([+−][\d.]+)% vs prior quarter", page)
    return m and start and abs(float(m[1].replace("−", "-")) - (end / start - 1) * 100) <= 0.5



for f in fails:
    print("FAIL", f)
print(f"sanity: {len(pages)} pages, {len(fails)} failures")
sys.exit(1 if fails else 0)
