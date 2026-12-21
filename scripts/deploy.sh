#!/bin/sh
# Build and publish site/ to the gh-pages branch (GitHub Pages).
set -e
cd "$(dirname "$0")/.."
python3 scripts/build.py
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
