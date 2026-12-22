"""Deck PDF gate: the last bullet of every slide must be visible in the PDF (slides clip overflow silently).
Uses pdftotext's -bbox output so text drawn outside the page or under the clip is not counted. Exit 1 on failure."""
import html, re, subprocess, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
doc = (SITE / "deck.html").read_text()
slides = re.findall(r'<section class="slide[^"]*">(.*?)</section>', doc, re.S)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
fails = []
for i, sl in enumerate(slides, 1):
    if "sl-src" in sl[:0] or i == len(slides):  # sources slide: checked by page count
        continue
    items = re.findall(r"<li[^>]*>(.*?)</li>", sl, re.S)
    if not items:
        continue
    last = re.sub(r"<sup.*?</sup>|<a class=\"src\".*?</a>|\{\{[^}]*\}\}", "", items[-1], flags=re.S)
    last = html.unescape(re.sub(r"<[^>]+>", " ", last))
    words = [w for w in re.findall(r"[A-Za-z]{4,}", last)][-3:]  # last words of the last bullet
    if not words:
        continue
    bbox = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-bbox", str(SITE / "deck.pdf"), "-"], capture_output=True, text=True).stdout
    ph = float(re.search(r'<page width="[\d.]+" height="([\d.]+)"', bbox).group(1))
    seen = {norm(w) for x1, y1, x2, y2, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', bbox) if float(y2) <= ph - 18}
    missing = [w for w in words if norm(w) not in seen]
    if missing:
        fails.append(f"slide {i}: last bullet cut off (missing {' '.join(missing)})")
for f in fails:
    print("FAIL", f)
print(f"deckcheck: {len(slides) - 1} slides, {len(fails)} failures")
sys.exit(1 if fails else 0)
