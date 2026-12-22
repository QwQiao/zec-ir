#!/usr/bin/env python3
"""List paragraphs, list items and table cells that contain a number or date but no citation.
Many are fine (cited in a neighbouring cell, or arithmetic); review each new hit. Usage: python3 scripts/uncited.py"""
import glob, html, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SKIP = {"404.html", "sources.html", "about.html", "glossary.html", "updates.html"}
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
print(f"{n} uncited numeric passages")
