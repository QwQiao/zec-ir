#!/bin/sh
# Build and publish site/ to the gh-pages branch (GitHub Pages).
set -e
cd "$(dirname "$0")/.."
python3 scripts/build.py
if curl -s -o /dev/null http://localhost:8765/; then
  ./scripts/smoke.sh > /tmp/zec-ir-smoke.log 2>&1 || { echo "smoke test failed, not deploying:"; grep FAIL /tmp/zec-ir-smoke.log; exit 1; }
else
  echo "note: local server not running; skipped smoke test"
fi
REMOTE=$(git remote get-url origin)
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
