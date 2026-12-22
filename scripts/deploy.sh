#!/bin/sh
# Build and publish site/ to the gh-pages branch (GitHub Pages).
set -e
cd "$(dirname "$0")/.."
# pick up merged pull requests before publishing (fast-forward only; never clobbers local work)
git pull -q --ff-only origin main 2>/dev/null || echo "note: could not fast-forward main (local changes or divergence); deploying local tree"
# Outside CI, start from the data the hourly job last published, so a local deploy never rolls live numbers back.
if [ -z "$CI" ]; then
  git fetch -q --depth=1 origin gh-pages && mkdir -p site && git archive origin/gh-pages data | tar -x -C site || echo "note: could not restore published data; using local site/data"
fi
python3 scripts/build.py
if curl -s -o /dev/null http://localhost:8765/; then
  ./scripts/smoke.sh > /tmp/zec-ir-smoke.log 2>&1 || { echo "smoke test failed, not deploying:"; grep FAIL /tmp/zec-ir-smoke.log; exit 1; }
  python3 scripts/sanity.py > /tmp/zec-ir-sanity.log 2>&1 || { echo "number sanity check failed, not deploying:"; grep FAIL /tmp/zec-ir-sanity.log; exit 1; }
else
  echo "note: local server not running; skipped smoke test"
fi
# one-page PDF fact sheet with current live figures (needs the local server)
CH="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
if [ -x "$CH" ] && curl -s -o /dev/null http://localhost:8765/; then
  "$CH" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=site/factsheet.pdf "http://localhost:8765/factsheet.html?pdf=$(date +%s)" 2>/dev/null || true
fi
if [ -x "$CH" ] && curl -s -o /dev/null http://localhost:8765/; then
  "$CH" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=site/deck.pdf "http://localhost:8765/deck.html?pdf=$(date +%s)" 2>/dev/null || true
fi
[ -s site/factsheet.pdf ] || echo "note: factsheet.pdf not generated"
if [ -s site/factsheet.pdf ]; then
  PAGES=$(python3 -c "import re,sys;print(len(re.findall(rb'/Type\s*/Page[^s]',open('site/factsheet.pdf','rb').read())))")
  [ "$PAGES" = "1" ] || { echo "factsheet.pdf is $PAGES pages (must be 1), not deploying: tighten print CSS or content"; exit 1; }
fi
if [ -s site/deck.pdf ]; then
  DP=$(python3 -c "import re;print(len(re.findall(rb'/Type\s*/Page[^s]',open('site/deck.pdf','rb').read())))")
  DS=$(grep -o '<section class="slide' site/deck.html | wc -l | tr -d ' ')
  [ "$DP" = "$DS" ] || { echo "deck.pdf is $DP pages for $DS slides (a slide overflows), not deploying"; exit 1; }
  python3 scripts/deckcheck.py || { echo "deck slide text is cut off, not deploying"; exit 1; }
fi
REMOTE=${DEPLOY_REMOTE:-$(git remote get-url origin)}
TMP=$(mktemp -d)
cp -R site/. "$TMP/"
touch "$TMP/.nojekyll"
cd "$TMP"
git init -q -b gh-pages
git add -A
git commit -q -m "Deploy $(date -u +%Y-%m-%dT%H:%MZ)"
git push -q -f "$REMOTE" gh-pages
cd - >/dev/null
rm -rf "$TMP"
echo "deployed"
