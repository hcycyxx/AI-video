#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work/dist
for i in {0..5}; do
 f=work/segments/reel-$i.mp4
 test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$f")" = 600
 printf "file 'segments/reel-%s.mp4'\n" "$i"
done >work/assembly.ffconcat
ffmpeg -nostdin -v error -y -f concat -safe 0 -i work/assembly.ffconcat -i work/score.wav -map 0:v -map 1:a -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -c:a aac -ar 48000 -ac 2 -b:a 288k -map_metadata -1 -metadata 'title=GPT-6.3 Astra · Beyond Imagination' -metadata 'comment=Let this line fly. An original, procedurally rendered short.' -movflags +faststart -video_track_timescale 60000 work/dist/GPT-6.3_Astra_Beyond_Imagination_1080p60.mp4
g++ -std=c++17 -march=native -O3 -ffast-math -fopenmp render.cpp -o work/flight
work/flight --still -1 | ffmpeg -nostdin -loglevel error -y -f rawvideo -s 1920x1080 -framerate 60 -pix_fmt rgb24 -i - -frames:v 1 -q:v 1 -pix_fmt yuvj444p work/dist/Astra_Beyond_Imagination_cover.jpg
sha256sum work/dist/*.mp4 work/dist/*.jpg
