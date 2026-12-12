set -euo pipefail
for letter in A B C; do
 n=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 work/$letter.mp4)
 case "$letter:$n" in A:2880|B:3630|C:4410) ;; *) echo "Incomplete segment: $letter ($n)" >&2; exit 2 ;; esac
done
printf "file 'A.mp4'\nfile 'B.mp4'\nfile 'C.mp4'\n" >work/edl.txt
ffmpeg -y -v warning -f concat -safe 0 -i work/edl.txt -i work/mix.m4a -map 0:v:0 -map 1:a:0 -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:sample_aspect_ratio=1/1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -video_track_timescale 60000 -metadata title="事件视界之外 · BEYOND THE EVENT HORIZON" -metadata comment="Original science fiction / 60 fps / simulated imagery" -movflags +faststart delivery/BEYOND_THE_EVENT_HORIZON.mp4
