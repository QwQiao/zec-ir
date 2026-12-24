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
