#!/usr/bin/env bash
# Fast official RTN intake followed by the full review for the pinned fiscal vintage.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
asof="${1:?usage: refresh_rtn.sh YYYY-MM-DD RELEASE-DIR [rtn_release.py options]}"
release="${2:?new release directory}";shift 2
snapshot="${FISCAL_BASE_SNAPSHOT:-$here/source_snapshots/2026-12-29}"
python "$here/rtn_release.py" --as-of "$asof" --out "$release" --previous "$snapshot/rtn.xlsx" "$@"
# Fast stage may also run for future calendar months; the rest of the full review is dated.
if [[ "$asof" != "2026-12-29" ]]; then
  echo "RTN intake verified. Full fiscal review requires the new vintage's non-RTN sources and assumption classifications." >&2
  exit 2
fi
FISCAL_RTN_RELEASE="$release" bash "$here/refresh.sh" "$asof" "$snapshot"
