#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work/segments work/dist
first=${1:-0}
last=${2:-5}
bin=work/flight-$first
echo "Compile the renderer"
g++ -std=c++17 -march=native -O3 -ffast-math -fopenmp render.cpp -o "$bin"
for ((s=first;s<=last;s++)); do
  f=work/segments/reel-$s.mp4
  if [[ -f "$f" ]] && [ "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$f")" = 600 ]; then echo "Found $f"; continue; fi
  echo "Render $f"
  "$bin" $((s*600)) $(((s+1)*600)) "${RENDER_THREADS:-3}" | ffmpeg -nostdin -loglevel error -y -f rawvideo -s 1920x1080 -framerate 60 -pix_fmt rgb24 -i pipe:0 -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p' -c:v libx264 -profile:v high -level:v 4.2 -color_primaries bt709 -colorspace bt709 -color_trc bt709 -preset fast -crf 16 -maxrate 36M -bufsize 60M -g 120 -threads "${ENCODE_THREADS:-3}" -an -map_metadata -1 -video_track_timescale 60000 -f mp4 "$f.part"
  test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$f.part")" = 600 && mv "$f.part" "$f"
done
