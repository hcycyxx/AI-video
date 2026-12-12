#!/bin/bash
set -euo pipefail
mkdir -p work review deliver parts
g++ -std=c++17 -O3 -march=native -ffast-math -fno-math-errno -funroll-loops scripts/reel.cpp -o work/newfilm && mv work/newfilm work/film
