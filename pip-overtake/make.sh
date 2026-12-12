#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export WORK="${WORK:-$PWD/work}"
export OPENBLAS_NUM_THREADS=1
export LP_NUM_THREADS="${LP_NUM_THREADS:-2}"
mkdir -p "$WORK"
node layout.cjs
python3 checks.py
python3 score.py
python3 render.py 0 30
python3 assemble.py
python3 verify.py
python3 build.py
if [ "${BROWSER_QA:-1}" = 1 ]; then
  node checkhtml.cjs
  node playcheck.cjs
fi
