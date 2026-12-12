set -eo pipefail
g++ -std=c++17 -O3 -ffast-math -march=native -fopenmp tools/movie.cpp -o work/movie.new
mv work/movie.new work/movie
