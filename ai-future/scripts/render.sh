#!/bin/bash
# Usage: bash scripts/render.sh first_frame last_frame_exclusive stem
set -eo pipefail
mkdir -p work
work/film "$1" "$2" 2>"work/$3.log" | ffmpeg -y -hide_banner -loglevel error -f rawvideo -pix_fmt rgb24 -video_size 1920x1080 -framerate 60 -i - -filter_threads 1 -vf 'scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p,setsar=1' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 60 -c:v libx264 -preset veryfast -profile:v high -level:v 4.2 -threads 3 -g 120 -crf 17.5 -maxrate 18400k -bufsize 34000k -an -movflags +faststart work/$3.mp4
