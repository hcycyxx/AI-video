#!/bin/bash
# Multiplex 5 H.264 camera reels, original mix and chapter markers.
set -euo pipefail
for i in {1..5}; do echo "file 'act$i.mp4'"; done > work/edl.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i work/edl.txt -i mix/04_Master.flac -i text/chapters.txt -map 0:v:0 -map 1:a:0 -map_chapters 2 -metadata title='如果有一天，AI 不再等待人类下达指令' -c:v copy -c:a aac -b:a 256k -ar 48000 -metadata:s:a:0 language=zho -movflags +faststart -t 190 deliver/GPT63_Astra_AI_Future.mp4
