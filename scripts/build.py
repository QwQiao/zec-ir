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
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT, DATA = ROOT / "src", ROOT / "site", ROOT / "data"

facts = json.loads((DATA / "facts.json").read_text())
sources = json.loads((DATA / "sources.json").read_text())
now = dt.datetime.now(dt.timezone.utc)
errors = []


def partial(name):
    p = SRC / "partials" / f"{name}.html"
    if not p.exists():
        errors.append(f"missing partial {name}")
        return ""
    return p.read_text()


def render(text, ctx, cited):
    # includes first (allow nesting a few levels)
    for _ in range(4):
        text = re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", lambda m: partial(m.group(1)), text)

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
            out.append(f'<a class="src" href="#src-{s}" title="{html.escape(sources[s]["t"])}">[{n}]</a>')
        return "".join(out)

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


def build():
    if OUT.exists():
        for p in OUT.iterdir():
            if p.name == "data":  # live data written by update.py is kept
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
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
            "build_date": now.strftime("%-d %B %Y"),
            "build_iso": now.isoformat(timespec="minutes"),
            "feedcount": str(len(json.loads((DATA / "feeds.json").read_text()))),
        }
        cited = []
        body = render(raw, ctx, cited)
        body = body.replace("{{sources}}", source_list(cited))
        doc = render(partial("head") + partial("header"), ctx, cited) + body + render(partial("footer"), ctx, cited)
        # mark current nav item
        doc = re.sub(
            r'(<a [^>]*data-nav="' + re.escape(ctx["nav"]) + r'")',
            r'\1 aria-current="page"',
            doc,
        )
        leftover = re.findall(r"\{\{[^}]+\}\}", doc)
        if leftover:
            errors.append(f"{page.name}: unrendered tags {sorted(set(leftover))[:6]}")
        (OUT / page.name).write_text(doc)
        sitemap.append(page.name)

    stale = [k for k, f in facts.items() if f.get("as_of") and (now.date() - dt.date.fromisoformat(f["as_of"])).days > 120]
    print(f"built {len(sitemap)} pages -> {OUT}")
    if stale:
        print(f"note: {len(stale)} facts older than 120 days: {', '.join(stale[:12])}")
    if errors:
        print("ERRORS:\n  " + "\n  ".join(errors))
        sys.exit(1)


if __name__ == "__main__":
    build()
