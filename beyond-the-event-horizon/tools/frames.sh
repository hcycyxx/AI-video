set -eo pipefail
export OMP_NUM_THREADS=6 OMP_WAIT_POLICY=passive
if [ "$1" = "scan" ]; then
 shift; dest="$1"; shift; work/movie scan "$@" | ffmpeg -hide_banner -v error -y -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -i - -vf scale=1024:-1 -q:v 2 "work/$dest%02d.jpg"
else
 work/movie $1 $2 | ffmpeg -hide_banner -v error -y -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -framerate 60 -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset veryfast -threads 3 -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 120 -video_track_timescale 60000 -an "work/$3.mp4"
fi
