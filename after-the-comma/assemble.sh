#!/bin/bash
set -euo pipefail
for cut in cuts/0{1..5}.mp4; do echo "file '$cut'";done > manifest.txt
dest='逗号后面_GPT-6.3_Astra_Max.mp4'
ffmpeg -hide_banner -y -loglevel warning -f concat -safe 0 -i manifest.txt -i sound/finalmix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -metadata:s:a:0 language=zho -metadata:s:v:0 language=zho -metadata title='逗号后面 | GPT-6.3 Astra · Max' -metadata comment='一场写成歌的雨。原创动画短片。' -movflags +faststart "$dest"
ffprobe -v error -show_entries stream=codec_name,pix_fmt,color_space,start_time,width,height,duration,r_frame_rate,nb_frames,sample_rate,channels:format=size,duration -of json "$dest"
ffmpeg -v warning -xerror -threads 2 -i "$dest" -map 0:v -map 0:a -vf "freezedetect=n=-53dB:d=1,blackdetect=d=0.45" -f null - 2>decode-check.txt
echo 'Full-decode complete.'; cat decode-check.txt
ls -lh "$dest"
