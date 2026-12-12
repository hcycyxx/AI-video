#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export DIR=master GRADE=1 SRC=render-locked.html MP4=1 CHECKGL=1 W=1920 CRF=16 PRESET=veryfast TR=4 LP=8
mkdir -p "$DIR"; sha256sum "$SRC" cam.cjs tide.wav > "$DIR"/source-hashes
date -u
> "$DIR"/concat.txt
cuts=(0 1050 1725 2513 3000 3600)
for k in 0 1 2 3 4; do
 export FROM=${cuts[k]} TO=${cuts[k+1]}
 file="film_${FROM}_${TO}.mp4" 
 n=0
 if [ -r "$DIR/$file" ]; then n=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$DIR/$file"||true); fi
 if [ "${n:-0}" != "$((TO-FROM))" ]; then
  date -u; echo "Rendering $FROM:$TO"
  node run.cjs
 fi
 ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames -of csv=p=0 "$DIR/$file" |grep -E "^1920,1080,60/1,$((TO-FROM))$"
 echo "file '$file'" >> "$DIR"/concat.txt
done
ffmpeg -loglevel warning -y -f concat -safe 0 -i "$DIR"/concat.txt -i tide.wav -map 0:v:0 -map 1:a:0 -c:v copy -af 'volume=-1.8dB' -c:a aac -b:a 192k -ar 48000 -metadata title='瓶中沧海 · The Sea Within' -metadata comment='A miniature ocean, from first light to midnight. Original score: Tidekeeper.' -metadata:s:v:0 handler_name='The Sea Within / 60p' -metadata:s:a:0 handler_name='Tidekeeper' -movflags +faststart ../bottle-ocean-60fps.mp4
date -u
python3 verify.py ../bottle-ocean-60fps.mp4
