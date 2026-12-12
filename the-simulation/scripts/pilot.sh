#!/bin/bash
set -euo pipefail
for n in "$@"; do work/film "$n" "$((n+1))" | ffmpeg -nostdin -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb24 -video_size 1920x1080 -framerate 60 -i - -filter_threads 1 -vf scale=768:432:flags=lanczos -frames:v 1 -q:v 2 -threads 1 review/frame-$n.jpg; done
