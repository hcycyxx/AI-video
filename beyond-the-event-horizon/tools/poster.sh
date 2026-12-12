set -euo pipefail
python3 tools/glyphs.py
g++ -std=c++17 -ffast-math -march=native -fopenmp -O3 tools/poster.cpp -o work/poster
OMP_NUM_THREADS=4 work/poster | ffmpeg -y -v error -f rawvideo -s 1920x1080 -pix_fmt rgb24 -i - -frames:v 1 -q:v 1 -pix_fmt yuvj444p delivery/B站封面_事件视界之外.jpg
