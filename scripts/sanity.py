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
    want = "pt-BR" if d["u"].split("#")[0] in ("pt.html", "guide-pt.html") else "es" if d["u"].split("#")[0] in ("es.html", "guide-es.html") else "tr" if d["u"].split("#")[0] in ("tr.html", "guide-tr.html") else "en"
    if d.get("l", "en") != want:
        fails.append(f"search.json: {d['u']} tagged {d.get('l')} (expected {want})")
        break

# Valuation: past-year statistics
v = cache.get("valuation.html", "")
within_year("valuation.html", "worst fall (rsDDS)", by_id(v, "rsDDS"))
within_year("valuation.html", "1-year ZEC/BTC range (rbRangeS)", by_id(v, "rbRangeS"))
dd = by_id(v, "rsDD")
if dd and re.search(r"\d", dd) and float(re.sub(r"[^\d.]", "", dd)) >= 99:
    fails.append(f"valuation.html: worst fall {dd} is implausible for one year")

# Homepage: price inside its 52-week range; pool shares add up
i = cache.get("index.html", "")
def metric(key):
    match = re.search(r'data-live="' + key + r'"[^>]*>([^<]+)<', i)
    return match[1] if match else ""


# The unit switch and the no-JavaScript version must agree on every scenario.
scenarios = re.findall(r'<tr data-billions="(\d+)">(.*?)</tr>', i, re.S)
if len(scenarios) != 4:
    fails.append("index.html: missing market scenarios")
for size, row in scenarios:
    cells = re.findall(r'data-share="(\d+)">\$([\d.]+)([BT])</td>', row)
    if [c[0] for c in cells] != ["1", "5", "10"]:
        fails.append("index.html: missing market share")
    for share, value, unit in cells:
        if abs(float(value) * (1000 if unit == "T" else 1) - int(size) * int(share) / 100) > 0.001:
            fails.append(f"index.html: incorrect {share}% of {size} billion")

r52, px = money(by_id(i, "range52")), money(metric("price"))
snapshot = _j.loads((ROOT / "site/data/live.json").read_text())
if snapshot.get("rank_1y") and metric("rank_1y") != "#" + str(snapshot["rank_1y"]):
    fails.append("index.html: wrong historical rank")
for key, limit in (("btc_share", 100), ("inflation_1y", 10)):
    value = metric(key)
    if value == "—" and key == "btc_share":
        continue  # the denominator can expire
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
else:
    fails.append("index.html: pool split did not render")

# Historical lookup renders a full comparison; return calculator filled
h = cache.get("history.html", "")
if len(re.findall(r'<tr[^>]*><th>', h[h.find('id="hlT"'):])) < 10:
    fails.append("history.html: comparison table did not render")
if not re.search(r'id="hlV">\$[\d,]+<', h):
    fails.append("history.html: return calculator empty")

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


data = ROOT / "site" / "data"
jan, apr, jul, oct1 = [int(dt.datetime(2026, m, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
                       for m in (1, 4, 7, 10)]
prices = dict(_j.loads((data / "price.json").read_text()))
q1 = text(dom("report.html#2026-Q1"))
if "Quarter ended 31 Mar 2026" not in q1:
    fails.append("report.html#2026-Q1: wrong quarter label")
if prices.get(jan) and apr in prices and not quarter_change(q1, "ZEC price", prices[jan], prices[apr]):
    fails.append("report.html#2026-Q1: price comparison should start on 1 Jan")

# The middle balance in a ZecHub row is a grant fund, outside the lockbox KPI.
balances = {t: (deferred + legal, grants) for t, deferred, grants, legal in
            _j.loads((data / "history.json").read_text()).get("lockbox", [])}
if jul in balances and oct1 in balances:
    q3 = text(dom("report.html#2026-Q3"))
    locked, grants = balances[oct1]
    if (f"Development lockboxes {locked / 1000:.1f}K ZEC" not in q3 or
            f"grant fund held {int(grants + 0.5):,} ZEC" not in q3 or
            not quarter_change(q3, "Development lockboxes", balances[jul][0], locked)):
        fails.append("report.html#2026-Q3: check protocol lockboxes and separate coinholder grant fund")

# Deck: KPI slide filled
dk = cache.get("deck.html", "")
if re.search(r'<div><b data-live="(price0|supply|pct_shielded)"[^>]*>—</b>', dk):
    fails.append("deck.html: KPI slide shows placeholders")

for f in fails:
    print("FAIL", f)
print(f"sanity: {len(pages)} pages, {len(fails)} failures")
sys.exit(1 if fails else 0)
