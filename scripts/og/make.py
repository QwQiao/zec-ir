#!/usr/bin/env python3
"""Render a 1200x630 share card per page into assets/img/og/<stem>.png using headless Chrome.
Run after editing page titles: python3 scripts/og/make.py [stem ...]"""
import html, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = ROOT / "assets" / "img" / "og"
OUT.mkdir(parents=True, exist_ok=True)
tpl = (ROOT / "scripts" / "og" / "card.html").read_text()

def text(s):
    return html.unescape(re.sub(r"\{\{[^}]+\}\}", "", re.sub(r"<[^>]+>", "", s))).strip()

pages = sorted((ROOT / "src" / "pages").glob("*.html"))
only = set(sys.argv[1:])
for p in pages:
    if p.stem == "404" or (only and p.stem not in only):
        continue
    raw = p.read_text()
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.S)
    eb = re.search(r'<p class="eyebrow">(.*?)</p>', raw, re.S)
    lede = re.search(r'<p class="lede">(.*?)</p>', raw, re.S)
    title = text(h1.group(1)) if h1 else p.stem
    eyebrow = text(eb.group(1)) if eb else ""
    desc = text(lede.group(1)) if lede else ""
    first = re.split(r"(?<=[.!?])\s", desc, maxsplit=1)[0]
    if 40 <= len(first) <= 150:
        desc = first
    if len(desc) > 150:
        desc = desc[:150].rsplit(" ", 1)[0].rstrip(",;:")
        if not desc.endswith((".", "!", "?")):
            desc += "…"
    size = 84 if len(title) <= 34 else 70 if len(title) <= 52 else 58
    card = tpl.replace("Encrypted money, explained for investors.", html.escape(title))
    card = card.replace("Supply, roadmap, governance, access and risks for Zcash. Sourced and kept current.", html.escape(desc))
    card = card.replace("font-size:84px", f"font-size:{size}px")
    lang = re.search(r"^lang:\s*(\S+)", raw, re.M)
    card = card.replace("<html>", f'<html lang="{lang.group(1) if lang else "en"}">', 1)
    if eyebrow and p.stem != "index":
        card = card.replace("<h1>", f'<p class="eyebrow" style="margin:44px 0 0;font-size:15px">{html.escape(eyebrow)}</p><h1 style="margin-top:14px">', 1)
    tmp = ROOT / "scripts" / "og" / f"_tmp_{p.stem}.html"
    tmp.write_text(card)
    out = OUT / f"{p.stem}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-prefers-reduced-motion",
                    "--window-size=1200,630", "--virtual-time-budget=2500", f"--screenshot={out}", tmp.as_uri()],
                   capture_output=True, timeout=60)
    tmp.unlink()
    print("ok" if out.exists() else "FAIL", out.name)
