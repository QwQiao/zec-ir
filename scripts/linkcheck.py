#!/usr/bin/env python3
"""Check every URL in data/sources.json (and external links in src/pages) for dead links.

Usage: python3 scripts/linkcheck.py            # report
Writes research/linkcheck.json with the latest result. Sites that block bots (403/429)
are reported as "blocked", not dead; only 404/410 and DNS/connection failures count as dead.
"""
import json, re, ssl, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

def urls():
    out = {}
    for k, v in json.loads((ROOT / "data" / "sources.json").read_text()).items():
        out[v["u"]] = "source:" + k
    for f in sorted((ROOT / "src" / "pages").glob("*.html")):
        for u in re.findall(r'href="(https?://[^"#]+)', f.read_text()):
            if "${" in u:  # built in JavaScript at runtime
                continue
            out.setdefault(u.replace("&amp;", "&"), "page:" + f.name)
    return out

def check(u):
    c, st = check1(u)
    if st.startswith("dead:"):  # network-level failure (DNS, timeout, reset): retry once before calling it dead
        import time
        time.sleep(3)
        c, st = check1(u)
    return c, st

def check1(u):
    ctx = ssl.create_default_context()
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(u, method=method, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
            with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
                return r.status, "ok"
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 400, 429, 501):
                continue
            if e.code in (404, 410):
                return e.code, "dead"
            return e.code, "blocked" if e.code in (401, 403, 429, 451, 503) else "error"
        except Exception as e:
            if method == "HEAD":
                continue
            return 0, "dead:" + type(e).__name__
    return 0, "error"

def main():
    U = urls()
    with ThreadPoolExecutor(12) as ex:
        res = dict(zip(U, ex.map(check, U)))
    report = [{"url": u, "where": U[u], "code": c, "status": s} for u, (c, s) in sorted(res.items())]
    (ROOT / "research" / "linkcheck.json").write_text(json.dumps(report, indent=1))
    dead = [r for r in report if r["status"].startswith("dead")]
    blocked = [r for r in report if r["status"] in ("blocked", "error")]
    print(f"{len(report)} links: {len(report) - len(dead) - len(blocked)} ok, {len(blocked)} blocked/other, {len(dead)} dead")
    for r in dead + blocked:
        print(f"  {r['status']:<10} {r['code']:<4} {r['where']:<28} {r['url']}")
    return 1 if dead else 0

if __name__ == "__main__":
    sys.exit(main())
