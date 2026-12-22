#!/usr/bin/env python3
"""List paragraphs, list items and table cells that contain a number or date but no citation.
Many are fine (cited in a neighbouring cell, or arithmetic); review each new hit. Usage: python3 scripts/uncited.py"""
import glob, html, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SKIP = {"404.html", "sources.html", "about.html", "updates.html"}
n = 0
for f in sorted((ROOT / "src" / "pages").glob("*.html")):
    if f.name in SKIP:
        continue
    s = re.sub(r"<script.*?</script>", "", f.read_text(), flags=re.S)
    for m in re.finditer(r"<(p|li|td)\b[^>]*>(.*?)</\1>", s, flags=re.S):
        inner = m.group(2)
        if "{{src:" in inner or "{{f" in inner or "data-live" in inner:
            continue
        t = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        if len(t) >= 40 and re.search(r"\b(19|20)\d\d\b|\d[\d,.]*\s?(%|ZEC|M\b|K\b|×|million|billion|blocks|seconds)|\$\d", t):
            n += 1
            print(f"{f.name:<18} {t[:200]}")

# Second pass: text AFTER the last citation in a paragraph that names a number or an organization.
# This catches the pattern "Cited claim.[1] Uncited follow-up claim." that the first pass skips.
print(f"\n{n} uncited numeric passages\n\nTrailing uncited sentences:")
k = 0
NAMES = r"\d{2,}|ETF|SEC|Grayscale|Winklevoss|ZODL|Zodl|Foundry|Coinbase|Kraken|Binance|Gemini|Bitwise|Cypherpunk|DFSA|VARA|AMLR"
for f in sorted((ROOT / "src" / "pages").glob("*.html")):
    if f.name in SKIP:
        continue
    s = re.sub(r"<script.*?</script>", "", f.read_text(), flags=re.S)
    for p in re.findall(r"<(?:p|td|li)\b[^>]*>(.*?)</(?:p|td|li)>", s, flags=re.S):
        if "{{src:" not in p:
            continue
        t = re.sub(r'<span data-live="[^"]*">[^<]*</span>', "", p)
        t = html.unescape(re.sub(r"<[^>]+>", "", t))
        tail = t[t.rfind("}}") + 2:].strip()
        if len(tail) > 50 and re.search(NAMES, tail):
            k += 1
            print(f"{f.name:<18} {tail[:200]}")
print(f"{k} trailing passages")

# Third pass: holder updates (data/updates.json), whose text never appears in src/pages.
import json
u_hits = 0
for u in json.loads((ROOT / "data" / "updates.json").read_text()):
    for t in [u["summary"]] + u.get("points", []):
        tail = html.unescape(re.sub(r"<[^>]+>", "", t[t.rfind("}}") + 2:] if "}}" in t else t)).strip()
        if len(tail) > 40 and re.search(r"\d", tail):
            u_hits += 1
            print(f"updates {u['id']}  {tail[:200]}")
print(f"{u_hits} uncited holder-update passages")
