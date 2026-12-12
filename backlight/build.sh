#!/bin/bash
set -eu
g++ -std=c++17 -O3 -ffast-math -march=native -fPIC -shared main.cpp -o next.so
mv next.so frame.so
