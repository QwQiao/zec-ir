#!/bin/sh
# Load every built page in headless Chrome and fail on uncaught JS errors. Needs the local server on :8765.
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
BASE=${1:-http://localhost:8765}
fail=0
for f in site/*.html; do
  p=$(basename "$f")
  out=$("$CHROME" --headless=new --disable-gpu --enable-logging=stderr --v=0 --virtual-time-budget=8000 --dump-dom "$BASE/$p" 2>&1 >/dev/null | grep -E "Uncaught|SyntaxError|TypeError|ReferenceError" | grep -v "favicon" | head -3)
  if [ -n "$out" ]; then echo "FAIL $p: $out"; fail=1; else echo "ok   $p"; fi
done
exit $fail
