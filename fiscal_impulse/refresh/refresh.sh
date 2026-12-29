#!/usr/bin/env bash
# Replay an immutable snapshot or acquire to a fresh directory, then stage review artifacts.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
asof="${1:?usage: refresh.sh YYYY-MM-DD snapshot-path [--live]}"
snapshot="${2:?snapshot directory}"
evidence="${FISCAL_EVIDENCE:-$here/source_snapshots/2026-12-29-followup}"
if [[ "${3:-}" == "--live" ]]; then
  evidence="${FISCAL_EVIDENCE:-${snapshot}-followup}"
  python "$here/acquire.py" --as-of "$asof" --snapshot "$snapshot"
  python "$here/acquire_followup.py" --snapshot "$evidence"
fi
# Dated replay defaults to the latest verified original. Live acquisition never
# silently substitutes the archived original.
if [[ "${3:-}" != "--live" && "$asof" == "2026-12-29" && -z "${FISCAL_RTN_RELEASE:-}" && -f "$here/source_snapshots/2026-12-29-rtn-nov/manifest.json" ]]; then
  export FISCAL_RTN_RELEASE="$here/source_snapshots/2026-12-29-rtn-nov"
fi
out="$here/review"
mkdir -p "$out"
set +e
python "$here/run.py" --as-of "$asof" --snapshot "$snapshot" --evidence "$evidence" --out "$out"
gate=$?
set -e
if [[ "$gate" != 0 && "$gate" != 2 ]]; then exit "$gate"; fi
python "$here/build_review_html.py" "$out/review_results.json" "$out/Brazil_Fiscal_Outlook_2026-12-29_review.html"
# Use the provided artifact-tool runtime. Node resolves the runtime's package via temp symlink.
if [[ -z "${CODEX_PRIMARY_RUNTIME_NODE_MODULES:-}" ]]; then
  echo "Workbook generation requires @oai/artifact-tool in the configured Node runtime" >&2; exit 3
fi
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
ln -s "$CODEX_PRIMARY_RUNTIME_NODE_MODULES" "$tmp/node_modules"
cp "$here/build_workbooks.mjs" "$tmp/"
"${CODEX_PRIMARY_RUNTIME_NODE:-node}" "$tmp/build_workbooks.mjs" "$out/review_results.json" "$here/../monthly/Brasil_Impulso_Fiscal_12m.xlsx" "$out"
python "$here/verify_outputs.py" "$out"
exit "$gate"
