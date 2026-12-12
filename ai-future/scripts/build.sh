#!/bin/bash
set -eu
mkdir -p work deliver mix
g++ -std=c++17 -ffast-math -O3 -march=native -fno-math-errno -funroll-loops scripts/reel.cpp -o work/film
