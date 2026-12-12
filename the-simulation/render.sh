#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash scripts/build.sh
python3 scripts/prepare.py
python3 - <<'PY'
import sys,os
sys.path.insert(0,'scripts')
from mux import cuts
from part import segment,ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=int(os.environ.get("P",3))) as tp:
    list(tp.map(segment,zip(cuts,cuts[1:])))
PY
python3 scripts/score.py
python3 scripts/mux.py
python3 scripts/qc.py

