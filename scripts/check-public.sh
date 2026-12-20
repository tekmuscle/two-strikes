#!/usr/bin/env bash
# Sanitization tripwire: fail if any private / identifying pattern appears in a
# tracked file. A hit means the build is NOT publishable.
#
# The scanner itself necessarily contains the patterns, so it excludes itself.
set -uo pipefail

cd "$(dirname "$0")/.." || exit 1

PATTERNS=(
  '192\.168\.'
  '\b10\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\b'
  '\b172\.(1[6-9]|2[0-9]|3[01])\.'
  'wolvie'
  'wolvin'
  'orko@'
  'slwcf'
  'turkeymoosetree'
  'lookingood'
  'tekmuscle'
  'WolvinCorp'
  '\bHarvey\b'
  '\bSimone\b'
  '\bAmy\b'
  'D\.J\.'
  'S\.L\. Wylucki'
  '7701864879'
  '\b879eb570\b'
  'cfut_'
  'cfat_'
  'CLOUDFLARE_API_TOKEN'
)

if git rev-parse --git-dir >/dev/null 2>&1; then
  mapfile -t FILES < <(git ls-files -co --exclude-standard)
else
  mapfile -t FILES < <(find . -type f \
    -not -path './.git/*' -not -path './artifacts/*' \
    -not -path '*/__pycache__/*' -not -name '*.pyc')
fi

HITS=0
for f in "${FILES[@]}"; do
  [ -f "$f" ] || continue
  case "$f" in
    *scripts/check-public.sh) continue ;;
  esac
  for p in "${PATTERNS[@]}"; do
    if grep -InE "$p" "$f" >/dev/null 2>&1; then
      grep -InE "$p" "$f" | sed "s|^|HIT  [$f]  |"
      HITS=$((HITS + 1))
    fi
  done
done

echo "check-public: scanned ${#FILES[@]} file(s); private-pattern hits: $HITS"
if [ "$HITS" -gt 0 ]; then
  echo "check-public: FAIL -- build is not publishable" >&2
  exit 1
fi
echo "check-public: OK -- zero private-pattern hits"
exit 0
