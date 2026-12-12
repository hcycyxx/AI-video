set -e
for id in 01 02 03 04a 04b 05 06 07a 07b 07c 08a 08b 09 10; do echo "file 'cuts/$id.mp4'"; done >list.txt
for v in cuts/*.mp4;do echo "$v";ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,width,height,duration,codec_name,r_frame_rate -of csv=p=0 "$v";done
ffmpeg -y -hide_banner -loglevel warning -f concat -safe 0 -i list.txt -map 0:v -c copy raw.mp4 
ffmpeg -hide_banner -y -loglevel warning -threads 3 -i raw.mp4 -c:v libx264 -crf 21.35 -preset medium -pix_fmt yuv420p -threads 6 -maxrate 21500k -bufsize 39000k -progress progress.txt -an picture.mp4
