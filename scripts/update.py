#!/usr/bin/env python3
"""Refresh live data for the ZEC IR site. Stdlib only. Safe to run on a schedule.

Writes into site/data/ (and keeps a growing archive in data/archive/):
  live.json      snapshot of market + chain metrics (fallback when browser APIs fail)
  history.json   weekly series: pools, supply, hashrate, lockbox/CCF, shielded tx
  price.json     daily USD price (archive grows past CoinGecko's 365-day free window)
  news.json      merged feed items from data/feeds.json
  status.json    what succeeded, for the About page
"""
import datetime as dt
import email.utils
import json
import os
import subprocess
import pathlib
import re
import sys
import time
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from html import unescape

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "data"
ARCH = ROOT / "data" / "archive"
OUT.mkdir(parents=True, exist_ok=True)
ARCH.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (compatible; zec-ir-site/1.0; +static site updater)"
NOW = dt.datetime.now(dt.timezone.utc)
status = {"run": NOW.isoformat(timespec="seconds"), "ok": [], "fail": []}


def get(url, timeout=25, raw=False, ua=UA):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*"})
    for attempt in range(3):  # back off on rate limits (CoinGecko free tier returns 429)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
            break
        except urllib.error.HTTPError as e:
            busy = e.code == 503 and "max_conn" in str(e.reason)  # GitHub raw: too many parallel connections
            if e.code not in (429, 503) or attempt == 2 or (e.code == 503 and attempt == 1 and not busy):
                raise  # 503 (YouTube throttling): one quick retry only; longer waits rarely help
            if e.code == 503:
                time.sleep(10 * (attempt + 1) if busy else 5)
                continue
            ra = e.headers.get("Retry-After")
            time.sleep(min(int(ra) if ra and ra.isdigit() else 20 * (attempt + 1), 65))
    return b if raw else json.loads(b)


def step(name, fn):
    try:
        out = fn()
        status["ok"].append(name)
        return out
    except Exception as e:  # keep going; a failed source just keeps its last file
        status["fail"].append(f"{name}: {type(e).__name__}: {e}"[:300])
        return None


def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, separators=(",", ":")))


def projected_issuance(height):
    """Gross issuance for 365 days at ZIP 218's target cadence, including a halving if crossed."""
    blocks = 365 * 86400 // 25
    halving, daily = 6132390, 1800
    while height >= halving:
        halving += 5040000
        daily /= 2
    full = min(blocks, halving - height - 1)
    return (full + (blocks - full) / 2) * daily * 25 / 86400


def cmc_props(url):
    page = get(url, raw=True, timeout=10).decode()
    payload = re.search(r'<script [^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not payload:
        raise ValueError("CoinMarketCap listing unavailable")
    return json.loads(payload[1])["props"]


def prior_rank(date):
    props = cmc_props(f"https://coinmarketcap.com/historical/{date:%Y%m%d}/")
    day = date.isoformat()
    if props["pageProps"]["dateWithHyphens"] != day:
        raise ValueError("unexpected date on historical listing")
    rows = json.loads(props["initialState"])["cryptocurrency"]["listingHistorical"]["data"]
    for row in rows:
        if row.get("id") == 1437 and row.get("symbol") == "ZEC" and row["lastUpdated"][:10] == day:
            rank = row.get("cmcRank")
            if type(rank) is int and rank > 0:
                return rank
    raise ValueError("ZEC missing from historical listing")


def cmc_rank_pair(date, old):
    """Use one provider for both homepage observations while the CoinGecko archive grows."""
    zec = cmc_props("https://coinmarketcap.com/currencies/zcash/")["pageProps"]["detailRes"]["detail"]
    rank = zec["statistics"]["rank"]
    if zec["id"] != 1437 or zec["symbol"] != "ZEC" or type(rank) is not int or rank <= 0:
        raise ValueError("invalid current ZEC rank")
    stamp = zec["latestUpdateTime"]
    observed = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if observed.date() != NOW.date() or abs(NOW - observed) > dt.timedelta(hours=6):
        raise ValueError("stale CoinMarketCap rank")
    historical = old.get("rank_3y")
    if (old.get("rank_3y_date") != date.isoformat() or old.get("rank_3y_source") != "CoinMarketCap"
            or type(historical) is not int or historical <= 0):
        historical = prior_rank(date)
    return dict(rank_cmc=rank, rank_cmc_time=stamp, rank_3y=historical,
                rank_3y_date=date.isoformat(), rank_3y_source="CoinMarketCap")


def market_context(L, old):
    # Fetch the BTC denominator once per refresh, never per visitor.
    btc = step("bitcoin-market-cap", lambda: get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_market_cap=true")["bitcoin"]["usd_market_cap"])
    if btc and btc > 0:
        L.update(btc_mcap=btc, btc_time=L["snapshot_time"])
    today = NOW.date()
    try:
        past = today.replace(year=today.year - 3)
    except ValueError:  # 29 February compares with 28 February three years earlier.
        past = today.replace(year=today.year - 3, day=28)
    archive = ARCH / "rank.json"
    ranks = json.loads(archive.read_text()) if archive.exists() else {}
    if L.get("rank") and (L.get("market_time") or "")[:10] == today.isoformat():
        ranks[today.isoformat()] = L["rank"]
        archive.write_text(json.dumps(ranks, indent=0, sort_keys=True))
        historical = ranks.get(past.isoformat())
        if type(historical) is int and historical > 0:
            L.update(rank_3y=historical, rank_3y_date=past.isoformat(), rank_3y_source="CoinGecko")
            return
    # Keep L.rank as CoinGecko elsewhere. If either CMC observation fails, show only today's CG rank.
    L.update(step("rank-three-years", lambda: cmc_rank_pair(past, old)) or {})


# ---------- live snapshot ----------
def live():
    L = {"snapshot_time": NOW.isoformat(timespec="seconds")}
    cg = step("coingecko", lambda: get("https://api.coingecko.com/api/v3/coins/zcash?localization=false&tickers=false&community_data=false&developer_data=false"))
    if cg:
        m = cg["market_data"]
        L.update(price=m["current_price"]["usd"], chg24=m.get("price_change_percentage_24h"), chg7=m.get("price_change_percentage_7d"),
                 chg30=m.get("price_change_percentage_30d"), chg1y=m.get("price_change_percentage_1y"), mcap=m["market_cap"]["usd"],
                 rank=cg.get("market_cap_rank"), vol24=m["total_volume"]["usd"], ath=m["ath"]["usd"], ath_date=m["ath_date"]["usd"],
                 ath_chg=m["ath_change_percentage"]["usd"], market_time=m.get("last_updated"))
    p = step("explorer-pools", lambda: get("https://mainnet.zcashexplorer.app/api/v1/pools"))
    if p:
        L.update(height=p["height"], supply=p["supply_zat"] / 1e8, shielded=p["shielded_zat"] / 1e8, removed=p["removed_zat"] / 1e8,
                 pools={x["id"]: x["value_zat"] / 1e8 for x in p["pools"]}, pool_notes={x["id"]: x["note"] for x in p["pools"]})
        # daily archive of pool balances from the node (last reading of each UTC day): fills the days after ZecHub's latest point
        arch = ARCH / "pools.json"
        h = json.loads(arch.read_text()) if arch.exists() else {}
        P = L["pools"]
        h[NOW.strftime("%Y-%m-%d")] = {"t": int(NOW.timestamp() * 1000), "height": p["height"], "total": round(L["supply"], 2), "shielded": round(L["shielded"], 2),
                                       **{k: round(P[k], 2) for k in ("transparent", "sprout", "sapling", "orchard", "ironwood") if k in P}}
        arch.write_text(json.dumps(dict(sorted(h.items())), indent=0))
        # daily NSM balance (the node's removed_zat), appended after ZecHub's nsm series
        na = ARCH / "nsm.json"
        hn = json.loads(na.read_text()) if na.exists() else {}
        hn[NOW.strftime("%Y-%m-%d")] = [int(NOW.timestamp() * 1000), round(L["removed"], 4)]
        na.write_text(json.dumps(dict(sorted(hn.items())), indent=0))
    u = step("explorer-upgrades", lambda: get("https://mainnet.zcashexplorer.app/api/v1/upgrades"))
    if u:
        L["upgrades"] = u["upgrades"]
    bc = step("blockchair", lambda: get("https://api.blockchair.com/zcash/stats"))
    if bc:
        d = bc["data"]
        L.update(blocks24=d.get("blocks_24h"), tx24=d.get("transactions_24h"), hashrate=float(d.get("hashrate_24h") or 0), nodes=d.get("nodes"),
                 # Blockchair's *_usd fee fields disagree with its own ZEC fees x price (seen 22 Dec 2026), so convert ourselves
                 fee_med_zec=(d.get("median_transaction_fee_24h") or 0) / 1e8, fee_avg_zec=(d.get("average_transaction_fee_24h") or 0) / 1e8,
                 fee_med_usd=(d.get("median_transaction_fee_24h") or 0) / 1e8 * (d.get("market_price_usd") or 0) or None,
                 fee_avg_usd=(d.get("average_transaction_fee_24h") or 0) / 1e8 * (d.get("market_price_usd") or 0) or None,
                 chain_size=d.get("blockchain_size"), addresses=d.get("hodling_addresses"))
        if L.get("hashrate"):  # daily archive (last reading of each UTC day); ZecHub's series lags by a week or more
            arch = ARCH / "hashrate.json"
            h = json.loads(arch.read_text()) if arch.exists() else {}
            h[NOW.strftime("%Y-%m-%d")] = [int(NOW.timestamp() * 1000), round(L["hashrate"])]
            arch.write_text(json.dumps(dict(sorted(h.items())), indent=0))
    # Coinholder-Controlled Fund: the 2-of-3 multisig that received the one-time NU6.1 payout (ZIP 271) and pays approved grants
    CCF = "t3ev37Q2uL1sfTsiJQJiWJoFzQpDhmnUwYo"
    cc = step("ccf-multisig", lambda: get(f"https://api.blockchair.com/zcash/dashboards/address/{CCF}?limit=0"))
    if cc:
        a = cc["data"][CCF]["address"]
        L.update(ccf_bal=a["balance"] / 1e8, ccf_height=cc["context"]["state"])
    if L.get("pools") and "lockbox" in L["pools"] and L.get("ccf_bal") is not None:  # daily lockbox archive: [t, CCF lockbox, CCF multisig, FDLDF lockbox]
        arch = ARCH / "lockbox.json"
        h = json.loads(arch.read_text()) if arch.exists() else {}
        h[NOW.strftime("%Y-%m-%d")] = [int(NOW.timestamp() * 1000), round(L["pools"]["lockbox"], 2), round(L["ccf_bal"], 2), round(L["pools"].get("fdldf", 0), 2)]
        arch.write_text(json.dumps(dict(sorted(h.items())), indent=0))
    prev = OUT / "live.json"
    old = json.loads(prev.read_text()) if prev.exists() else {}
    step("market-context", lambda: market_context(L, old))
    for k, v in old.items():  # never regress to emptier data
        if not k.startswith("rank_"):  # the rank comparison must be refreshed as a pair
            L.setdefault(k, v)
    if L.get("height"):
        L["issuance_1y"] = projected_issuance(L["height"])
    write("live.json", L)
    return L


# ---------- history (ZecHub public dataset) ----------
ZH = "https://raw.githubusercontent.com/ZecHub/zechub-wiki/main/public/data/zcash/"


def parse_date(s):
    s = s.strip()
    for f in ("%m/%d/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s, f).replace(tzinfo=dt.timezone.utc)
        except ValueError:
            pass
    return None


def weekly(points):
    """points: [(datetime, value)] -> one point per ISO week (last value), plus the final point."""
    points = sorted(p for p in points if p[0] and p[1] is not None)
    out, seen = [], {}
    for d, v in points:
        seen[d.isocalendar()[:2]] = (d, v)
    out = sorted(seen.values())
    if points and out[-1] != points[-1]:
        out.append(points[-1])
    return [[int(d.timestamp() * 1000), round(v, 2)] for d, v in out]


def history():
    H = {"source": "ZecHub public dataset (github.com/ZecHub/zechub-wiki, public/data/zcash); pool and supply points after ZecHub's latest are our daily readings from a public Zebra node (mainnet.zcashexplorer.app); hashrate points after ZecHub's latest are Blockchair's 24-hour estimate, read daily; lockbox points after ZecHub's latest are daily node readings, with the Coinholder-Controlled Fund multisig balance from Blockchair; NSM points after ZecHub's latest are the node's daily removed-ZEC total", "updated": NOW.isoformat(timespec="seconds")}
    def series(name, key_date="close", key_val="supply"):
        d = get(ZH + name + ".json")
        return weekly([(parse_date(str(x[key_date])), float(x[key_val])) for x in d if x.get(key_val) not in (None, "")])
    with ThreadPoolExecutor(3) as ex:  # GitHub raw returns 503 max_conn when more run at once
        jobs = {
            "shielded": ex.submit(series, "shielded_supply"),
            "sapling": ex.submit(series, "sapling_supply"),
            "orchard": ex.submit(series, "orchard_supply"),
            "ironwood": ex.submit(series, "ironwood_supply"),
            "sprout": ex.submit(series, "sprout_supply"),
            "transparent": ex.submit(series, "transparent_supply"),
            "total": ex.submit(series, "total_supply"),
            "hashrate": ex.submit(series, "networksolps", "Date", "Networksolps"),
        }
        for k, j in jobs.items():
            try:
                H[k] = j.result()
                status["ok"].append("hist-" + k)
            except Exception as e:
                status["fail"].append(f"hist-{k}: {e}"[:200])
    lb = step("hist-lockbox", lambda: get(ZH + "lockbox.json"))
    if lb:
        H["lockbox"] = [[int(parse_date(x["Date"]).timestamp() * 1000), round(x.get("lockbox", 0), 2), round(x.get("coinholders_fund", 0), 2), round(x.get("fdldf", 0), 2)] for x in lb if parse_date(x["Date"])]
    nsm = step("hist-nsm", lambda: get(ZH + "nsm.json"))
    if nsm:
        H["nsm"] = [[int(parse_date(x["Date"]).timestamp() * 1000), round(x["nsm"], 4)] for x in nsm if parse_date(x["Date"])]
    stx = step("hist-shieldedtx", lambda: get(ZH + "shieldedtxcount.json"))
    if stx:
        pts = []
        for x in stx:
            d = parse_date(str(x.get("timestamp", "")))
            if d:
                pts.append((d, float(sum(x.get(k, 0) or 0 for k in ("sprout", "sapling", "orchard", "ironwood")))))
        H["shielded_tx"] = weekly(pts)
    pq = step("hist-pq", lambda: get(ZH + "transparent_split_series.json"))
    if pq:
        last = {}
        for x in pq:
            d = parse_date(str(x.get("close", "")))
            if d is not None:
                last[d.date()] = [int(d.timestamp() * 1000), round(float(x["pq_zec"]), 2), round(float(x["transparent_total_zec"])), int(x.get("height", 0))]
        H["pq"] = [last[k] for k in sorted(last)]
    # weekly transaction mix and node implementations (ZecHub weekly metrics)
    wk = step("hist-weekly", lambda: get(ZH + "ZecHubWeeklyZECmetrics.csv", raw=True).decode("utf-8", "replace"))
    if wk:
        import csv, io
        rows = []
        num = lambda v: float(v) if v not in ("", "na", None) else None
        for x in csv.DictReader(io.StringIO(wk)):
            try:
                d = dt.datetime.strptime(x["Dates"].strip(), "%Y/%m/%d").replace(tzinfo=dt.timezone.utc)
            except Exception:
                continue
            tx = num(x.get("Transactions"))
            sh = sum(num(x.get(k)) or 0 for k in ("Total_Sapling_TXs", "Total_Orchard_TXs", "Total_Ironwood_TXs"))
            if not tx:
                continue
            rows.append([int(d.timestamp() * 1000), int(tx), int(sh), int(num(x.get("Total_Transparent_TXs")) or 0),
                         int(num(x.get("Zebra_Nodes")) or 0), int(num(x.get("Zcashd_Nodes")) or 0), int(num(x.get("Zakura_Nodes")) or 0)])
        H["weekly"] = rows  # [ts, all txs, shielded txs, transparent txs, zebra, zcashd, zakura]
        if pq and "height" in pq[-1]:
            x = pq[-1]; H["pq"][-1] = [H["pq"][-1][0], round(float(x["pq_zec"]), 2), round(float(x["transparent_total_zec"])), int(x["height"])]
    # append our own daily node readings after ZecHub's latest point (ZecHub's pool series is weekly and lags a few days)
    pa = ARCH / "pools.json"
    if pa.exists():
        own = json.loads(pa.read_text())
        for k in ("shielded", "sapling", "orchard", "ironwood", "sprout", "transparent", "total"):
            ser = H.get(k)
            if not ser:
                continue
            lastt = ser[-1][0]
            ser += [[r["t"], r[k]] for _, r in sorted(own.items()) if k in r and r["t"] > lastt + 12 * 3600 * 1000]
        H["own_from"] = min((r["t"] for r in own.values()), default=None)
    na = ARCH / "nsm.json"
    if na.exists() and H.get("nsm"):
        lastt = H["nsm"][-1][0]
        H["nsm"] += [v for _, v in sorted(json.loads(na.read_text()).items()) if v[0] > lastt + 12 * 3600 * 1000]
    la = ARCH / "lockbox.json"
    if la.exists() and H.get("lockbox"):
        lastt = H["lockbox"][-1][0]
        H["lockbox"] += [v for _, v in sorted(json.loads(la.read_text()).items()) if v[0] > lastt + 12 * 3600 * 1000]
    ha = ARCH / "hashrate.json"
    if ha.exists() and H.get("hashrate"):
        lastt = H["hashrate"][-1][0]
        H["hashrate"] += [v for _, v in sorted(json.loads(ha.read_text()).items()) if v[0] > lastt + 12 * 3600 * 1000]
    prev = OUT / "history.json"
    if prev.exists():
        old = json.loads(prev.read_text())
        for k, v in old.items():
            H.setdefault(k, v)
    write("history.json", H)


# ---------- price archive ----------
def backfill(hist, metric, nd):
    """CoinGecko's free API serves one year. Fill every earlier day once from Coin Metrics' free community API
    (daily reference rate since 29 Oct 2016). Never overwrites a day we already hold, so CoinGecko wins where both exist."""
    if hist and min(hist) <= "2016-11-01":
        return
    try:
        d = get("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=zec&metrics=" + metric
                + "&frequency=1d&start_time=2016-10-01&page_size=10000&paging_from=start")["data"]
        for x in d:
            if x.get(metric):
                hist.setdefault(x["time"][:10], round(float(x[metric]), nd))
        status["ok"].append("coinmetrics-" + metric)
    except Exception as e:
        status["fail"].append(f"coinmetrics-{metric}: {e}"[:160])


def price():
    arch = ARCH / "price_usd.json"
    hist = json.loads(arch.read_text()) if arch.exists() else {}
    d = get("https://api.coingecko.com/api/v3/coins/zcash/market_chart?vs_currency=usd&days=365&interval=daily")
    for ts, v in d["prices"]:
        day = dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
        hist[day] = round(v, 2)
    backfill(hist, "PriceUSD", 2)
    arch.write_text(json.dumps(dict(sorted(hist.items())), indent=0))
    write("price.json", [[int(dt.datetime.strptime(k, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000), v] for k, v in sorted(hist.items())])
    # ZEC priced in BTC (relative performance); same archive approach
    time.sleep(2)
    arch = ARCH / "price_btc.json"
    hb = json.loads(arch.read_text()) if arch.exists() else {}
    d = get("https://api.coingecko.com/api/v3/coins/zcash/market_chart?vs_currency=btc&days=365&interval=daily")
    for ts, v in d["prices"]:
        day = dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
        hb[day] = round(v, 8)
    backfill(hb, "PriceBTC", 8)
    arch.write_text(json.dumps(dict(sorted(hb.items())), indent=0))
    write("price_btc.json", [[int(dt.datetime.strptime(k, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000), v] for k, v in sorted(hb.items())])
    # last 7 days, hourly (CoinGecko returns hourly points for 2-90 day ranges): the homepage 7D view
    time.sleep(2)
    d = get("https://api.coingecko.com/api/v3/coins/zcash/market_chart?vs_currency=usd&days=7")
    pts = [[int(ts), round(v, 2)] for ts, v in d["prices"]]
    if len(pts) > 100:
        write("price_7d.json", pts)


# ---------- feeds ----------
def strip(s, n=260):
    s = re.sub(r"<[^>]+>", " ", unescape(s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return (s[: n - 1] + "…") if len(s) > n else s


def parse_feed(xml):
    root = ET.fromstring(xml)
    items = []
    atom = "{http://www.w3.org/2005/Atom}"
    if root.tag == atom + "feed":
        for e in root.findall(atom + "entry"):
            link = e.find(atom + "link[@rel='alternate']")
            if link is None:
                link = e.find(atom + "link")
            date = (e.findtext(atom + "published") or e.findtext(atom + "updated") or "")
            summ = e.findtext(atom + "summary") or e.findtext(atom + "content") or e.findtext("{http://search.yahoo.com/mrss/}group/{http://search.yahoo.com/mrss/}description") or ""
            items.append({"title": (e.findtext(atom + "title") or "").strip(), "url": link.get("href") if link is not None else "", "date": date, "summary": summ})
    else:
        for e in root.iter("item"):
            items.append({"title": (e.findtext("title") or "").strip(), "url": (e.findtext("link") or "").strip(),
                          "date": e.findtext("pubDate") or e.findtext("{http://purl.org/dc/elements/1.1/}date") or "",
                          "summary": e.findtext("description") or ""})
    for it in items:
        d = it["date"].strip()
        try:
            t = email.utils.parsedate_to_datetime(d)
        except Exception:
            try:
                t = dt.datetime.fromisoformat(d.replace("Z", "+00:00"))
            except Exception:
                t = None
        if t and t.tzinfo is None:
            t = t.replace(tzinfo=dt.timezone.utc)
        it["ts"] = int(t.timestamp() * 1000) if t else 0
    return items


TOPICS = [
    ("security", r"\b(security|vulnerab|bug|exploit|audit|cve|soundness|patch|incident|freeze)"),
    ("quantum", r"(quantum|\bpq\b|post-quantum|bonsai|sphincs|ml-kem)"),
    ("upgrade", r"\b(nu\d|network upgrade|activation|hard fork|soft fork|zebra \d|zakura \d|release|v\d+\.\d+|testnet|mainnet|ironwood|crosslink|tachyon)"),
    ("governance", r"(governance|vote|poll|zip[ -]?\d|zcap|coinholder|lockbox|dev fund|election|consensus|board|executive director|minutes)"),
    ("grants", r"(grant|proposal|application|zcg|retroactive|funding request|milestone)"),
    ("market", r"(etf|etp|grayscale|price|market|exchange|listing|delist|treasury|cypherpunk|institution|coinbase|binance|kraken|gemini|regulat|sec\b|amlr)"),
    ("ecosystem", r"(wallet|zodl|zashi|zingo|ywallet|ledger|keystone|near intents|thorchain|maya|swap|integration|merchant|payments?)"),
]


def topics_for(text):
    t = text.lower()
    return [name for name, rx in TOPICS if re.search(rx, t)][:3]


SPAM = re.compile(r"(\+\d{2,3}[\d\s-]{8,}\d)|whats\s?app|\bWA\b|shopee|customer (care|service)|helpline|call ?cent(er|re)|nomor|hubungi|toll[- ]free", re.I)


def news():
    feeds = json.loads((ROOT / "data" / "feeds.json").read_text())
    def one(f):
        try:
            xml = get(f["url"], raw=True, timeout=20)
            items = parse_feed(xml)
            if f.get("match"):  # personal accounts: keep only on-topic posts
                items = [x for x in items if re.search(f["match"], x.get("t", ""), re.I)]
            if f["cat"] == "release":  # library-crate tags (e.g. zebra-state-v22.0.0) are not node releases
                items = [x for x in items if not re.match(r"^[a-z]+(-[a-z]+)+-v?\d", x.get("title", "").strip())]
                items = [x for x in items if not re.search(r"-rc[.\d]*\b|-rc$|-beta[.\d]*$|-alpha", x.get("title", "").strip(), re.I) or f["id"] == "zallet"]  # skip release candidates (Zallet is beta-only)
                for x in items:  # "zkool: v6.41.0" / "zkool-v6.40.0" -> "v6.41.0"
                    x["title"] = re.sub(r"^zkool[:\s-]+", "", x.get("title", ""), flags=re.I)
            if f["id"] == "zips":  # automated dependency bumps are not news
                items = [x for x in items if not re.search(r"dependabot|^Bump |actions/", x.get("title", ""), re.I)]
            if f["cat"] == "forum":  # forum spam (customer-service scams with phone numbers, WhatsApp, etc.)
                items = [x for x in items if not SPAM.search(x.get("title", "") + " " + strip(x.get("summary", ""), 400))]
            items = sorted(items, key=lambda x: -x["ts"])[: f["max"]]
            out = []
            for it in items:
                title = it["title"]
                if f["id"] in ("zooko-bsky", "zf-bsky") and (not title or title.startswith("Post by")):
                    title = strip(it["summary"], 180)
                if f["id"] == "zips":  # "Merge pull request #1590 from nuttycom/zip-316-pq-viewing-keys" -> "ZIPs #1590 merged: zip 316 pq viewing keys (nuttycom)"
                    mm = re.match(r"Merge pull request #(\d+) from ([^/\s]+)/(\S+)", title)
                    if mm:
                        br = re.sub(r"^(\w+/)+", "", mm.group(3)).replace("-", " ").replace("_", " ")
                        title = f"ZIPs #{mm.group(1)} merged: {br} ({mm.group(2)})"
                if f["cat"] == "release" and f["id"] != "zips":
                    title = f"{f['name'].replace(' releases', '')}: {title}"
                summ = strip(it["summary"]) if f["cat"] not in ("release",) else ""
                tp = topics_for(title + " " + (summ[:160] if f["cat"] != "forum" else "") + " " + (f["name"] if f["id"] == "forum-grants" else ""))
                if f["cat"] == "release" and "upgrade" not in tp and f["id"] != "zips":
                    tp = ["upgrade"] + tp[:2]
                out.append({"t": strip(title, 200), "u": it["url"], "ts": it["ts"], "s": summ,
                            "src": f["name"], "id": f["id"], "cat": f["cat"], "tp": tp})
            status["ok"].append("feed-" + f["id"])
            return out
        except Exception as e:
            status["fail"].append(f"feed-{f['id']}: {type(e).__name__}: {e}"[:200])
            return None
    prev = {}
    pf = OUT / "news.json"
    if pf.exists():
        for it in json.loads(pf.read_text()).get("items", []):
            it.pop("also", None)  # recomputed below; carrying it over made lists grow on every failed fetch
            prev.setdefault(it["id"], []).append(it)
    # GitHub release feeds carry only <updated>, which moves whenever a release is edited or its assets are
    # re-uploaded; keep the earliest time we published for a link so edited items don't jump back to the top.
    first_ts = {}
    for its in prev.values():
        for it in its:
            if it.get("ts") and (it["u"] not in first_ts or it["ts"] < first_ts[it["u"]]):
                first_ts[it["u"]] = it["ts"]
    allitems = []
    with ThreadPoolExecutor(8) as ex:
        for f, res in zip(feeds, ex.map(one, feeds)):
            if res is not None:
                for it in res:
                    if first_ts.get(it["u"]) and (not it["ts"] or first_ts[it["u"]] < it["ts"]):
                        it["ts"] = first_ts[it["u"]]
            allitems += res if res is not None else prev.get(f["id"], [])
    seen, merged = set(), []
    norm = lambda t: re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()
    WEEK = 7 * 86400 * 1000  # ts is in milliseconds

    def same(a, b):  # same story on another channel: identical or near-identical title, within a week
        if abs(a["ts"] - b["ts"]) > WEEK or a["src"] == b.get("src"):
            return False
        ka, kb = norm(a["t"]), norm(b["t"])
        if ka == kb:
            return len(ka) > 12
        wa, wb = set(ka.split()), set(kb.split())
        return min(len(wa), len(wb)) >= 6 and len(wa & wb) / len(wa | wb) >= 0.7

    for it in sorted(allitems, key=lambda x: -x["ts"]):
        if it["u"] in seen or not it["t"]:
            continue
        seen.add(it["u"])
        first = next((m for m in merged if same(m, it)), None)
        if first:
            if all(x["u"] != it["u"] for x in first.get("also", [])):
                first.setdefault("also", []).append({"u": it["u"], "src": it.get("src", "")})
            if it["cat"] == "official" and first["cat"] != "official":  # lead with the official post
                also = first.pop("also")
                lead = {k: v for k, v in first.items()}
                first.clear(); first.update(it)
                first["also"] = [{"u": lead["u"], "src": lead["src"]}] + [x for x in also if x["u"] != it["u"]]
            continue
        merged.append(it)
    write("news.json", {"updated": NOW.isoformat(timespec="seconds"), "items": merged[:400]})


# ---------- developer activity (GitHub) ----------
REPOS = [
    ("ZcashFoundation/zebra", "Zebra node", "Zcash Foundation"), ("zcash/librustzcash", "Core Rust libraries", "ZODL / core"),
    ("zcash/zips", "ZIPs (specs)", "ZIP editors"), ("zodl-inc/zodl-android", "Zodl wallet (Android)", "ZODL"),
    ("zodl-inc/zashi-ios", "Zodl wallet (iOS)", "ZODL"), ("zcash/wallet", "Zallet", "ZODL / core"),
    ("ShieldedLabs/zebra-crosslink", "Crosslink", "Shielded Labs"), ("zingolabs/zingolib", "Zingo", "Zingo Labs"),
    ("zingolabs/zaino", "Zaino indexer", "Zingo Labs"), ("zcash/orchard", "Orchard", "core"),
    ("tachyon-zcash/tachyon", "Tachyon", "Project Tachyon"), ("zakura-core/zakura", "Zakura node", "Valar / Tachyon"), ("zakura-core/common", "Zakura common libs", "Valar / Tachyon"),
]


def gh_token():
    t = os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip() or None
    except Exception:
        return None


def dev():
    tok = gh_token()
    hdr = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if tok:
        hdr["Authorization"] = "Bearer " + tok
    def api(path):
        for attempt in range(5):
            req = urllib.request.Request("https://api.github.com/" + path, headers=hdr)
            with urllib.request.urlopen(req, timeout=25) as r:
                if r.status == 202:
                    time.sleep(3 + attempt * 2)
                    continue
                return json.loads(r.read() or b"null")
        return None
    weeks, repos = {}, []
    for full, name, org in REPOS:
        try:
            d = api(f"repos/{full}/stats/commit_activity")
            if not isinstance(d, list):
                raise ValueError("no stats yet")
            for w in d:
                weeks[w["week"]] = weeks.get(w["week"], 0) + w["total"]
            repos.append({"repo": full, "name": name, "org": org, "c90": sum(w["total"] for w in d[-13:]), "c365": sum(w["total"] for w in d)})
            status["ok"].append("gh-" + full)
        except Exception as e:
            status["fail"].append(f"gh-{full}: {e}"[:160])
    prev = OUT / "dev.json"
    if prev.exists() and len(repos) < len(REPOS) // 2:
        return  # keep the older, more complete file
    write("dev.json", {"updated": NOW.isoformat(timespec="seconds"), "weeks": [[k * 1000, v] for k, v in sorted(weeks.items())],
                       "repos": sorted(repos, key=lambda r: -r["c90"])})


# ---------- block producers (coinbase tags of recent blocks, Blockchair) ----------
POOL_TAGS = [("Foundry", r"Foundry Zcash Pool"), ("Luxor", r"Mined by Luxor"), ("ViaBTC", r"ViaBTC"), ("2Miners", r"2miners"),
             ("F2Pool", r"f2pool"), ("Sluicey", r"sluicey"), ("zecminingpool.com", r"zecminingpool"), ("Kryptex", r"kryptex"), ("NiceHash", r"nicehash"), ("KuPool", r"kupool"),
             ("Binance Pool", r"binance"), ("AntPool", r"antpool"), ("Fortitude", r"fortitude")]


def miners(n=3000):
    """Share of the last n blocks by the pool name written in each block's coinbase. Re-fetched at most every 6 h."""
    import re as _re
    prev = OUT / "miners.json"
    if prev.exists() and NOW.timestamp() - json.loads(prev.read_text()).get("t", 0) < 6 * 3600:
        return
    rows = []
    for off in range(0, n, 100):
        d = get(f"https://api.blockchair.com/zcash/blocks?limit=100&offset={off}&fields=id,time,coinbase_data_hex")["data"]
        rows += d
        time.sleep(2.5)
    c = {}
    for b in rows:
        t = _re.sub(r"[^ -~]", " ", bytes.fromhex(b["coinbase_data_hex"] or "").decode("latin1"))
        name = next((nm for nm, rx in POOL_TAGS if _re.search(rx, t, _re.I)), None)
        if not name:
            name = "Unnamed pool (tags \u201cMined by <account>\u201d)" if _re.search(r"Mined by \w", t) else ("No readable tag" if not _re.sub(r"\s", "", t).strip(":|\"'") or len(_re.sub(r"[^A-Za-z]", "", t)) < 4 else "Other tag")
        c[name] = c.get(name, 0) + 1
    hs = [b["id"] for b in rows]
    arch = ARCH / "miners.json"  # daily share of blocks per pool, so concentration can be tracked over time
    hist = json.loads(arch.read_text()) if arch.exists() else {}
    hist[NOW.strftime("%Y-%m-%d")] = {k: round(v / len(rows) * 100, 1) for k, v in c.items()}
    arch.write_text(json.dumps(dict(sorted(hist.items())), indent=0, ensure_ascii=False))
    write("miners.json", {"t": int(NOW.timestamp()), "from": min(hs), "to": max(hs), "n": len(rows),
                          "first": rows[-1]["time"], "last": rows[0]["time"],
                          "pools": sorted(c.items(), key=lambda kv: -kv[1]),
                          "hist": [[k, v] for k, v in sorted(hist.items())][-60:]})


# ---------- where ZEC trades (CoinGecko tickers, top 100 markets by volume) ----------
def markets():
    d = get("https://api.coingecko.com/api/v3/coins/zcash/tickers?order=volume_desc&depth=true")
    ex, quote, n, depth = {}, {}, 0, {}
    STABLE = {"USDT", "USDC", "FDUSD", "USD1", "DAI", "TUSD", "USDE", "RLUSD", "PYUSD"}
    FIAT = {"USD", "EUR", "GBP", "KRW", "JPY", "TRY", "BRL", "AUD", "CAD", "INR", "IDR", "UAH", "PLN", "CHF"}
    for t in d["tickers"]:
        if t.get("is_anomaly") or t.get("is_stale") or t.get("base") != "ZEC":
            continue
        v = float(t["converted_volume"]["usd"] or 0)
        if not v:
            continue
        n += 1
        name = t["market"]["name"]
        ex[name] = ex.get(name, 0) + v
        q = t.get("target", "")
        kind = "Stablecoins" if q in STABLE else "Fiat currency" if q in FIAT else "Bitcoin" if q == "BTC" else "Other crypto"
        quote[kind] = quote.get(kind, 0) + v
        up, dn = t.get("cost_to_move_up_usd"), t.get("cost_to_move_down_usd")  # ±2% order-book depth (CoinGecko, depth=true)
        if up and dn and kind in ("Stablecoins", "Fiat currency"):
            e = depth.setdefault(name, [0, 0, None])
            e[0] += float(up); e[1] += float(dn)
            sp = t.get("bid_ask_spread_percentage")
            if sp is not None and (e[2] is None or float(sp) < e[2]):
                e[2] = float(sp)
    dhist = []
    if depth:  # daily archive of total ±2% depth across dollar markets (last reading of each UTC day)
        arch = ARCH / "depth.json"
        h = json.loads(arch.read_text()) if arch.exists() else {}
        h[NOW.strftime("%Y-%m-%d")] = [round(sum(v[0] for v in depth.values())), round(sum(v[1] for v in depth.values()))]
        arch.write_text(json.dumps(dict(sorted(h.items())), indent=0))
        dhist = [[k] + v for k, v in sorted(h.items())]
    write("markets.json", {"t": NOW.isoformat(timespec="seconds"), "markets": n, "total": round(sum(ex.values())),
                           "exchanges": sorted(([k, round(v)] for k, v in ex.items()), key=lambda kv: -kv[1]),
                           "quote": sorted(([k, round(v)] for k, v in quote.items()), key=lambda kv: -kv[1]),
                           "depth_total": [round(sum(v[0] for v in depth.values())), round(sum(v[1] for v in depth.values())), len(depth)] if depth else None,
                           "depth_hist": dhist,
                           "depth": sorted(([k, round(u), round(d), sp] for k, (u, d, sp) in depth.items()), key=lambda r: -(r[1] + r[2]))[:10]})


# ---------- concentration of the transparent supply (Blockchair top 100 addresses) ----------
def derivs():
    """Perpetual-futures open interest and funding for ZEC on venues with open public APIs (hourly), plus a daily archive."""
    import urllib.request as ur
    V = []
    o = get("https://www.okx.com/api/v5/public/open-interest?instType=SWAP&instId=ZEC-USDT-SWAP")["data"][0]
    f = get("https://www.okx.com/api/v5/public/funding-rate?instId=ZEC-USDT-SWAP")["data"][0]
    V.append({"venue": "OKX", "oi_zec": float(o["oiCcy"]), "oi_usd": float(o["oiUsd"]), "funding_apr": float(f.get("settFundingRate") or f["fundingRate"]) * 3 * 365 * 100})  # last settled rate; fundingRate is OKX's live prediction for the current period
    req = ur.Request("https://api.hyperliquid.xyz/info", data=b'{"type":"metaAndAssetCtxs"}', headers={"Content-Type": "application/json", "User-Agent": UA})
    with ur.urlopen(req, timeout=25) as r:
        meta, ctx = json.loads(r.read())
    i = [a["name"] for a in meta["universe"]].index("ZEC"); c = ctx[i]
    V.append({"venue": "Hyperliquid", "oi_zec": float(c["openInterest"]), "oi_usd": float(c["openInterest"]) * float(c["markPx"]),
              "funding_apr": float(c["funding"]) * 24 * 365 * 100})
    try:  # Binance's API is geo-restricted here; CoinGecko republishes its open interest (USD)
        for x in get("https://api.coingecko.com/api/v3/derivatives"):
            if x.get("market") == "Binance (Futures)" and x.get("symbol") == "ZECUSDT" and x.get("open_interest"):
                V.append({"venue": "Binance", "oi_usd": float(x["open_interest"]), "oi_zec": float(x["open_interest"]) / float(x["price"]), "funding_apr": None, "via": "CoinGecko"})
    except Exception as e:
        print("  binance OI via CoinGecko skipped:", e)
    arch = ARCH / "derivs.json"
    hist = json.loads(arch.read_text()) if arch.exists() else {}
    hist[NOW.strftime("%Y-%m-%d")] = [round(v["oi_zec"]) for v in V if v["venue"] in ("OKX", "Hyperliquid")]
    arch.write_text(json.dumps(dict(sorted(hist.items())), indent=0))
    fv = [v for v in V if v["venue"] in ("OKX", "Hyperliquid") and v["funding_apr"] is not None]
    farch = ARCH / "funding.json"
    fh = json.loads(farch.read_text()) if farch.exists() else {}
    if fv:  # open-interest-weighted annualized funding, last reading of each UTC day
        fh[NOW.strftime("%Y-%m-%d")] = round(sum(v["funding_apr"] * v["oi_zec"] for v in fv) / sum(v["oi_zec"] for v in fv), 2)
        farch.write_text(json.dumps(dict(sorted(fh.items())), indent=0))
    write("derivs.json", {"t": NOW.isoformat(timespec="seconds"), "venues": V, "oi_zec": round(sum(v["oi_zec"] for v in V)),
                          "hist_okx_hl": [[k, sum(v)] for k, v in sorted(hist.items())],
                          "fund_hist": [[k, v] for k, v in sorted(fh.items())]})  # Binance excluded: its figure arrives via CoinGecko and may be missing


def richlist():
    D = get("https://api.blockchair.com/zcash/addresses?s=balance(desc)&limit=100")["data"]
    b = [x["balance"] / 1e8 for x in D]
    top1, top10, top100 = round(b[0]), round(sum(b[:10])), round(sum(b))
    arch = ARCH / "richlist.json"  # one reading per day, so the trend builds up over time
    hist = json.loads(arch.read_text()) if arch.exists() else {}
    hist[NOW.strftime("%Y-%m-%d")] = [top1, top10, top100]
    arch.write_text(json.dumps(dict(sorted(hist.items())), indent=0))
    write("richlist.json", {"t": NOW.isoformat(timespec="seconds"), "n": len(b), "top1": top1, "top10": top10, "top100": top100,
                            "hist": [[k] + v for k, v in sorted(hist.items())]})


# ---------- daily on-chain activity (Coin Metrics community API, free, no key) ----------
def activity():
    """Daily on-chain series since 2022. Coin Metrics Community (free, no key): transparent active addresses (AdrActCnt),
    transactions excluding block-reward payouts (TxCnt), addresses holding a balance (AdrBalCnt), total fees (FeeTotNtv),
    reported spot exchange volume. Blockchair: transparent output value per day (includes change outputs; shielded amounts
    are invisible), fetched incrementally once a day to stay inside the free request budget.
    Row: [date, active_addr, tx, addr_with_balance, fees_zec, spot_volume_usd, transparent_output_zec, transparent_output_usd]"""
    M = ["AdrActCnt", "TxCnt", "AdrBalCnt", "FeeTotNtv", "volume_reported_spot_usd_1d"]
    d = get("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=zec&metrics=" + ",".join(M) +
            "&frequency=1d&start_time=2022-01-01&page_size=10000&paging_from=start")["data"]
    num = lambda v, f=float: (f(float(v)) if v not in (None, "") else None)
    try:
        old = json.loads((OUT / "activity.json").read_text())
    except Exception:
        old = {}
    vol = {r[0]: r[6:8] for r in old.get("rows", []) if len(r) >= 8 and r[6] is not None}
    bt = old.get("bc_t")
    if not bt or (NOW - dt.datetime.fromisoformat(bt)).total_seconds() > 20 * 3600 or not vol:
        try:
            start = (max(vol) if vol else "2022-01-01")
            if vol:
                start = (dt.date.fromisoformat(start) - dt.timedelta(days=3)).isoformat()
            B = get(f"https://api.blockchair.com/zcash/transactions?a=date,sum(output_total),sum(output_total_usd)&q=time({start}..{NOW.date().isoformat()})")["data"]
            for x in B:
                if x["date"] < NOW.date().isoformat():  # today's partial day is left out
                    vol[x["date"]] = [round(x["sum(output_total)"] / 1e8), round(x["sum(output_total_usd)"])]
            bt = NOW.isoformat(timespec="seconds")
        except Exception as e:
            print("blockchair volume skipped:", e)
    rows = [[x["time"][:10], num(x.get("AdrActCnt"), int), num(x.get("TxCnt"), int), num(x.get("AdrBalCnt"), int),
             num(x.get("FeeTotNtv"), lambda v: round(v, 4)), num(x.get("volume_reported_spot_usd_1d"), round)] + vol.get(x["time"][:10], [None, None])
            for x in d if x.get("AdrActCnt") and x.get("TxCnt")]
    write("activity.json", {"t": NOW.isoformat(timespec="seconds"), "source": "Coin Metrics Community; Blockchair", "bc_t": bt, "rows": rows})


def leverage():
    """Daily derivatives history for the Leverage page, archived in data/archive/leverage.json (date -> fields) and
    published as site/data/leverage.json. Sources with open APIs reachable from CI: OKX (rubik statistics, open-interest
    history, funding history) and Hyperliquid (hourly funding and premium, daily candles). Binance and Bybit refuse
    requests from the runner's location. Each run refetches only recent windows; the first run backfills."""
    import urllib.request as ur
    arch = ARCH / "leverage.json"
    A = json.loads(arch.read_text()) if arch.exists() else {}
    day = lambda ms: dt.datetime.fromtimestamp(int(ms) / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
    put = lambda d, k, v: A.setdefault(d, {}).__setitem__(k, v)
    okx = lambda path: get("https://www.okx.com/api/v5/" + path)["data"]
    for t, oi, vol in okx("rubik/stat/contracts/open-interest-volume?ccy=ZEC&period=1D"):  # all ZEC contracts on OKX, USD
        put(day(t), "okx_oi_usd", round(float(oi))); put(day(t), "okx_vol_usd", round(float(vol)))
    for t, r in okx("rubik/stat/contracts/long-short-account-ratio?ccy=ZEC&period=1D"):
        put(day(t), "okx_ls", float(r))
    for t, sell, buy in okx("rubik/stat/taker-volume?ccy=ZEC&instType=CONTRACTS&period=1D"):
        put(day(t), "okx_taker_sell", round(float(sell))); put(day(t), "okx_taker_buy", round(float(buy)))
    end, pages = None, 0  # USDT perpetual open interest in ZEC, paging back until known or exhausted
    while pages < 12:
        q = "rubik/stat/contracts/open-interest-history?instId=ZEC-USDT-SWAP&period=1D&limit=100" + (f"&end={end}" if end else "")
        rows = okx(q); pages += 1
        if not rows:
            break
        for t, _, oiccy, oiusd in rows:
            put(day(t), "okx_swap_oi_zec", round(float(oiccy)))
        end = rows[-1][0]
        if len(rows) < 100 or ("okx_swap_oi_zec" in A.get(day(rows[-1][0]), {}) and pages > 1 and A and min(A) < day(rows[-1][0])):
            break
    fr, after, pages = {}, None, 0  # OKX funding (3 settlements a day), as long as OKX keeps it (~3 months)
    while pages < 5:
        rows = okx("public/funding-rate-history?instId=ZEC-USDT-SWAP&limit=100" + (f"&after={after}" if after else "")); pages += 1
        if not rows:
            break
        for x in rows:
            fr.setdefault(day(x["fundingTime"]), []).append(float(x.get("realizedRate") or x["fundingRate"]))
        after = rows[-1]["fundingTime"]
    for d, v in fr.items():
        if len(v) >= 3:
            put(d, "okx_fund_apr", round(sum(v) / len(v) * 3 * 365 * 100, 2))
    def hl(body):
        req = ur.Request("https://api.hyperliquid.xyz/info", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": UA})
        with ur.urlopen(req, timeout=25) as r:
            return json.loads(r.read())
    known = sorted(d for d, v in A.items() if "hl_fund_apr" in v)
    start = int(dt.datetime.fromisoformat((known[-3] if len(known) > 3 else "2023-01-01") + "T00:00:00+00:00").timestamp() * 1000)
    hf = {}
    for _ in range(80):  # hourly funding and premium, 500 records a call
        rows = hl({"type": "fundingHistory", "coin": "ZEC", "startTime": start})
        if not rows:
            break
        for x in rows:
            hf.setdefault(day(x["time"]), []).append((float(x["fundingRate"]), float(x["premium"])))
        if len(rows) < 500:
            break
        start = rows[-1]["time"] + 1
    today = NOW.strftime("%Y-%m-%d")
    for d, v in hf.items():
        if d < today and len(v) >= 20:
            put(d, "hl_fund_apr", round(sum(f for f, _ in v) / len(v) * 24 * 365 * 100, 2))
            put(d, "hl_prem_bps", round(sum(p for _, p in v) / len(v) * 1e4, 1))
    for c in hl({"type": "candleSnapshot", "req": {"coin": "ZEC", "interval": "1d", "startTime": int((NOW - dt.timedelta(days=1500)).timestamp() * 1000)}}):
        d = day(c["t"])
        if d < today:
            put(d, "hl_vol_usd", round(float(c["v"]) * (float(c["o"]) + float(c["c"])) / 2))
    dv = ARCH / "derivs.json"  # our own hourly snapshot archive: OKX + Hyperliquid open interest, ZEC
    if dv.exists():
        for d, v in json.loads(dv.read_text()).items():
            if v:
                put(d, "okx_hl_oi_zec", sum(v))
    for d in [d for d in A if d >= today]:  # partial days are dropped
        A.pop(d)
    arch.write_text(json.dumps(dict(sorted(A.items())), separators=(",", ":"), indent=0))
    keys = ["okx_oi_usd", "okx_swap_oi_zec", "okx_hl_oi_zec", "okx_vol_usd", "hl_vol_usd", "okx_ls", "okx_taker_buy", "okx_taker_sell", "okx_fund_apr", "hl_fund_apr", "hl_prem_bps"]
    write("leverage.json", {"t": NOW.isoformat(timespec="seconds"), "keys": ["date"] + keys,
                            "rows": [[d] + [A[d].get(k) for k in keys] for d in sorted(A)]})


def perps_direct():
    """ZEC perpetuals on exchanges Coinalyze does not cover (or covers without open interest), from each exchange's
    free public API: current funding, interval, next funding time and open interest; daily funding history kept in
    data/archive/perps_direct.json (end-of-day rate, as for Coinalyze). Published inside site/data/coinalyze.json."""
    now_ms = int(NOW.timestamp() * 1000)
    out, hist = [], {}
    def add(ex, pair, fr, ih, nxt, oi_zec=None, oi_usd=None, px=None):
        out.append({"ex": ex, "pair": pair, "fr": fr, "ih": ih, "next": nxt,
                    "oi_usd": round(oi_usd if oi_usd is not None else (oi_zec * px if oi_zec is not None and px else 0)) or None, "src": "direct"})
    tries = []
    def gate():
        c = get("https://api.gateio.ws/api/v4/futures/usdt/contracts/ZEC_USDT")
        add("Gate", "ZEC_USDT", float(c["funding_rate"]) * 100, c["funding_interval"] / 3600, c["funding_next_apply"] * 1000,
            oi_zec=c["position_size"] * float(c["quanto_multiplier"]), px=float(c["mark_price"]))
        hist["Gate"] = [(r["t"] * 1000, float(r["r"]) * 100) for r in get("https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract=ZEC_USDT&limit=1000")]
    def bitget():
        t = get("https://api.bitget.com/api/v2/mix/market/ticker?symbol=ZECUSDT&productType=usdt-futures")["data"][0]
        f = get("https://api.bitget.com/api/v2/mix/market/current-fund-rate?symbol=ZECUSDT&productType=usdt-futures")["data"][0]
        add("Bitget", "ZECUSDT", float(f["fundingRate"]) * 100, float(f["fundingRateInterval"]), int(f["nextUpdate"]),
            oi_zec=float(t["holdingAmount"]), px=float(t["markPrice"]))
        h = []
        for pg in range(1, 6):
            rs = get(f"https://api.bitget.com/api/v2/mix/market/history-fund-rate?symbol=ZECUSDT&productType=usdt-futures&pageSize=100&pageNo={pg}")["data"]
            h += [(int(r["fundingTime"]), float(r["fundingRate"]) * 100) for r in rs]
            if len(rs) < 100:
                break
        hist["Bitget"] = h
    def kucoin():
        c = get("https://api-futures.kucoin.com/api/v1/contracts/ZECUSDTM")["data"]
        add("KuCoin", "ZECUSDTM", c["fundingFeeRate"] * 100, c["currentFundingRateGranularity"] / 3.6e6, c["nextFundingRateDateTime"],
            oi_zec=float(c["openInterest"]) * c["multiplier"], px=c["markPrice"])
        h, to = [], now_ms
        for _ in range(5):
            rs = get(f"https://api-futures.kucoin.com/api/v1/contract/funding-rates?symbol=ZECUSDTM&from={to - 100 * 8 * 3600 * 1000}&to={to}")["data"]
            if not rs:
                break
            h += [(r["timepoint"], r["fundingRate"] * 100) for r in rs]
            to = min(r["timepoint"] for r in rs) - 1
        hist["KuCoin"] = h
    def mexc():
        t = get("https://contract.mexc.com/api/v1/contract/ticker?symbol=ZEC_USDT")["data"]
        f = get("https://contract.mexc.com/api/v1/contract/funding_rate/ZEC_USDT")["data"]
        cs = get("https://contract.mexc.com/api/v1/contract/detail?symbol=ZEC_USDT")["data"]["contractSize"]
        add("MEXC", "ZEC_USDT", f["fundingRate"] * 100, f["collectCycle"], f["nextSettleTime"], oi_zec=t["holdVol"] * cs, px=t["fairPrice"])
        h = []
        for pg in range(1, 6):
            rs = get(f"https://contract.mexc.com/api/v1/contract/funding_rate/history?symbol=ZEC_USDT&page_num={pg}&page_size=100")["data"]["resultList"]
            h += [(r["settleTime"], r["fundingRate"] * 100) for r in rs]
            if len(rs) < 100:
                break
        hist["MEXC"] = h
    def bingx():
        f = get("https://open-api.bingx.com/openApi/swap/v2/quote/premiumIndex?symbol=ZEC-USDT")["data"]
        o = get("https://open-api.bingx.com/openApi/swap/v2/quote/openInterest?symbol=ZEC-USDT")["data"]
        add("BingX", "ZEC-USDT", float(f["lastFundingRate"]) * 100, f.get("fundingIntervalHours") or 8, f["nextFundingTime"], oi_usd=float(o["openInterest"]))
        hist["BingX"] = [(r["fundingTime"], float(r["fundingRate"]) * 100) for r in get("https://open-api.bingx.com/openApi/swap/v2/quote/fundingRate?symbol=ZEC-USDT&limit=1000")["data"]]
    def bitunix():
        f = get("https://fapi.bitunix.com/api/v1/futures/market/funding_rate?symbol=ZECUSDT")["data"]
        add("Bitunix", "ZECUSDT", float(f["fundingRate"]), f["fundingInterval"], int(f["nextFundingTime"]))
    def aster():
        f = get("https://fapi.asterdex.com/fapi/v1/premiumIndex?symbol=ZECUSDT")
        o = get("https://fapi.asterdex.com/fapi/v1/openInterest?symbol=ZECUSDT")
        add("Aster", "ZECUSDT", float(f["lastFundingRate"]) * 100, 8, f["nextFundingTime"], oi_zec=float(o["openInterest"]), px=float(f["markPrice"]))
    def lighter():
        d = get("https://mainnet.zklighter.elliot.ai/api/v1/orderBookDetails?market_id=90")["order_book_details"][0]
        assert d["symbol"] == "ZEC"
        fr = [x for x in get("https://mainnet.zklighter.elliot.ai/api/v1/funding-rates")["funding_rates"] if x["symbol"] == "ZEC" and x["exchange"] == "lighter"]
        # Lighter publishes an 8-hour-equivalent rate and settles hourly: convert to the hourly rate it charges
        add("Lighter", "ZEC", fr[0]["rate"] * 100 / 8 if fr else None, 1, (now_ms // 3600000 + 1) * 3600000, oi_usd=float(d["open_interest_usd"]))
    for name, f in (("Gate", gate), ("Bitget", bitget), ("KuCoin", kucoin), ("MEXC", mexc), ("BingX", bingx), ("Bitunix", bitunix), ("Aster", aster), ("Lighter", lighter)):
        try:
            f()
        except Exception as e:
            print(f"  perps_direct {name} failed: {e}")
    arch = ARCH / "perps_direct.json"
    A = json.loads(arch.read_text()) if arch.exists() else {}
    today = NOW.strftime("%Y-%m-%d")
    for ex, h in hist.items():
        D = A.setdefault(ex, {})
        for t, r in sorted(h):
            d = dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
            if d < today:
                D[d] = r  # sorted ascending, so the last settlement of the day wins
    arch.write_text(json.dumps(A, separators=(",", ":")))
    return out, {ex: sorted(D.items()) for ex, D in A.items()}


def coinalyze():
    """ZEC perpetual futures across every exchange Coinalyze tracks (Binance, Bybit, OKX, Hyperliquid and more).
    Needs the COINALYZE_API_KEY secret (free key; 40 calls/minute, each symbol in a request counts as one call).
    Every run: current funding, predicted funding and open interest per market. Once a day: daily history per market
    (open interest in USD, funding, liquidations in USD, long/short ratio, OHLCV with buy volume), kept in
    data/archive/coinalyze.json. Published as site/data/coinalyze.json."""
    key = os.environ.get("COINALYZE_API_KEY")
    if not key:
        print("  coinalyze skipped: no COINALYZE_API_KEY")
        return
    import urllib.parse
    used = []
    def call(path, **q):
        n = max(1, len(q.get("symbols", "").split(","))) if q.get("symbols") else 1
        while True:
            now = time.time(); used[:] = [t for t in used if now - t < 61]
            if len(used) + n <= 36:
                break
            time.sleep(61 - (now - used[0]) + 0.5)
        used.extend([time.time()] * n)
        url = "https://api.coinalyze.net/v1" + path + ("?" + urllib.parse.urlencode(q, safe=",") if q else "")
        for attempt in range(3):
            req = urllib.request.Request(url, headers={"api_key": key, "User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=40) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 2:
                    time.sleep(int(e.headers.get("Retry-After") or 30) + 1); continue
                raise
    def batched(path, syms, **q):
        out = []
        for i in range(0, len(syms), 20):
            out += call(path, symbols=",".join(syms[i:i + 20]), **q) or []
        return out
    ex = {e["code"]: e["name"] for e in call("/exchanges")}
    mk = [m for m in call("/future-markets") if m.get("base_asset") == "ZEC" and m.get("is_perpetual")]
    syms = [m["symbol"] for m in mk]
    fr = {x["symbol"]: x for x in batched("/funding-rate", syms)}
    pf = {x["symbol"]: x for x in batched("/predicted-funding-rate", syms)}
    oi = {x["symbol"]: x for x in batched("/open-interest", syms, convert_to_usd="true")}
    arch = ARCH / "coinalyze.json"
    A = json.loads(arch.read_text()) if arch.exists() else {}
    D = A.setdefault("daily", {})
    last = A.get("t_hist")
    # refetch daily history every 20h, and as soon as a new UTC day has closed since the last fetch (15 min grace for the bar to settle)
    new_day = bool(last) and dt.datetime.fromisoformat(last).astimezone(dt.timezone.utc).date() < NOW.date() and NOW.hour * 60 + NOW.minute >= 15
    if not last or new_day or (NOW - dt.datetime.fromisoformat(last)).total_seconds() > 20 * 3600:
        to = int(NOW.timestamp())
        def since(sym):
            have = sorted(D.get(sym, {}))
            return int(dt.datetime.fromisoformat(have[-5] + "T00:00:00+00:00").timestamp()) if len(have) > 5 else int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp())
        groups = {}
        for s_ in syms:
            groups.setdefault(since(s_), []).append(s_)
        day = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d")
        def hist(path, field_fn, only=None, **q):
            for frm, ss in groups.items():
                ss = [x for x in ss if only is None or only(x)]
                if not ss:
                    continue
                for r in batched(path, ss, interval="daily", **{"from": frm, "to": to}, **q):
                    for h in r.get("history", []):
                        D.setdefault(r["symbol"], {}).setdefault(day(h["t"]), {}).update(field_fn(h))
        meta = {m["symbol"]: m for m in mk}
        hist("/open-interest-history", lambda h: {"oi": round(h["c"])}, convert_to_usd="true")
        hist("/funding-rate-history", lambda h: {"fr": h["c"]})
        hist("/liquidation-history", lambda h: {"ll": round(h["l"]), "ls": round(h["s"])}, convert_to_usd="true")
        hist("/long-short-ratio-history", lambda h: {"lsr": h["r"]}, only=lambda x: meta[x].get("has_long_short_ratio_data"))
        hist("/ohlcv-history", lambda h: {"c": h["c"], "v": h["v"], "bv": h.get("bv")}, only=lambda x: meta[x].get("has_ohlcv_data"))
        A["t_hist"] = NOW.isoformat(timespec="seconds")
    today = NOW.strftime("%Y-%m-%d")
    for s_ in D:
        D[s_].pop(today, None)  # partial day
    A["markets"] = mk
    arch.write_text(json.dumps(A, separators=(",", ":")))
    markets = []
    for m in mk:
        s_ = m["symbol"]
        markets.append({"s": s_, "ex": ex.get(m["exchange"], m["exchange"]), "pair": m.get("symbol_on_exchange"), "margin": m.get("margined"),
                        "quote": m.get("quote_asset"), "denom": m.get("oi_lq_vol_denominated_in"),
                        "oi_usd": oi.get(s_, {}).get("value"), "fr": fr.get(s_, {}).get("value"), "pfr": pf.get(s_, {}).get("value"),
                        "fr_t": fr.get(s_, {}).get("update")})
    direct, direct_daily = perps_direct()
    write("coinalyze.json", {"t": NOW.isoformat(timespec="seconds"), "t_hist": A.get("t_hist"), "source": "Coinalyze", "markets": markets,
                             "direct": direct, "direct_daily": direct_daily,
                             "daily": {s_: [[d, v.get("oi"), v.get("fr"), v.get("ll"), v.get("ls"), v.get("lsr"), v.get("c"), v.get("v"), v.get("bv")] for d, v in sorted(D[s_].items())] for s_ in D}})


WALLETS_IOS = [("Zodl", 1672392439), ("Zkool", 6736854027), ("Zingo", 1668209531), ("Edge", 1344400091),
               ("Unstoppable", 1447619907), ("Vizor", 6776591245)]


def wallets():
    """Latest iPhone version and release date of each wallet the guide names, from Apple's public lookup API."""
    ids = ",".join(str(i) for _, i in WALLETS_IOS)
    res = {r["trackId"]: r for r in get(f"https://itunes.apple.com/lookup?id={ids}&country=us")["results"]}
    rows = []
    for name, i in WALLETS_IOS:
        r = res.get(i)
        if r:
            rows.append({"name": name, "version": r["version"], "date": r["currentVersionReleaseDate"][:10],
                         "url": r["trackViewUrl"].split("?")[0]})
    if len(rows) < 4:
        raise ValueError(f"only {len(rows)} wallets found")
    write("wallets.json", {"t": NOW.isoformat(timespec="seconds"), "source": "Apple App Store (US)", "rows": rows})


WATCH_TOPICS = [60414, 60477]  # forum threads whose replies matter (60414: Sapling pause proposal; 60477: ZF post on the Sapling pause polls, watch for the voting link)


def watch():
    """Latest posts in a few key forum threads, so agents without forum access can follow replies (data only, not shown)."""
    out = []
    for tid in WATCH_TOPICS:
        d = get(f"https://forum.zcashcommunity.com/t/{tid}.json")
        n = d.get("posts_count", 0)
        last = get(f"https://forum.zcashcommunity.com/t/{tid}/{max(1, n - 4)}.json") if n > 20 else d
        posts = [p for p in last["post_stream"]["posts"] if p["post_number"] > n - 5][-5:]
        out.append({"id": tid, "title": d["title"], "posts": n, "last_posted_at": d.get("last_posted_at"),
                    "url": f"https://forum.zcashcommunity.com/t/{tid}",
                    "latest": [{"n": p["post_number"], "by": p["username"], "at": p["created_at"],
                                "text": strip(p["cooked"], 600),
                                "url": f"https://forum.zcashcommunity.com/t/{tid}/{p['post_number']}"} for p in posts]})
    write("watch.json", {"t": NOW.isoformat(timespec="seconds"), "topics": out})


if __name__ == "__main__":
    only = set(sys.argv[1:])
    t0 = time.time()
    if not only or "live" in only:
        live()
    if not only or "history" in only:
        step("history", history)
    if not only or "price" in only:
        step("price", price)
    if not only or "news" in only:
        step("news", news)
    if not only or "dev" in only:
        step("dev", dev)
    if not only or "richlist" in only:
        step("richlist", richlist)
    if not only or "derivs" in only:
        step("derivs", derivs)
        step("leverage", leverage)
        step("coinalyze", coinalyze)
    if not only or "markets" in only:
        step("markets", markets)
    if not only or "miners" in only:
        step("miners", miners)
    if not only or "activity" in only:
        step("activity", activity)
    if not only or "wallets" in only:
        step("wallets", wallets)
    if not only or "watch" in only:
        step("watch", watch)
    status["seconds"] = round(time.time() - t0, 1)
    write("status.json", status)
    print(f"ok={len(status['ok'])} fail={len(status['fail'])} in {status['seconds']}s")
    for f in status["fail"]:
        print("  FAIL", f)
