#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/cinema"
python3 gen.py
g++ -O3 -std=c++17 -march=native mesa.cpp -o mesa -l:libEGL.so.1
python3 tide.py
bash render-master.sh
