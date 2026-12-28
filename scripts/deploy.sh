#!/usr/bin/env bash
# Run the same checks locally, in CI and immediately before a production deploy.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  --check|--dry-run|--production) ;;
  *) echo "Usage: scripts/deploy.sh --check | --dry-run | --production" >&2; exit 2 ;;
esac

python3 development-display/shell.py --check
node development-display/check-site.cjs
node scripts/check-beam.cjs
node development-display/check-pairs.cjs
node scripts/check-fonts.mjs
python3 scripts/check.py
if [[ $1 == --check ]]; then exit 0; fi

wrangler=(npx --yes wrangler@4.177.0)
if [[ $1 == --dry-run ]]; then
  exec "${wrangler[@]}" deploy --dry-run
fi

version=$(cd development-display && python3 -c 'import release; print(release.version())')
"${wrangler[@]}" deploy --message "Waltz Works Display $version"
python3 scripts/check-host.py
