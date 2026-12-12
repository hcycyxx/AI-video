set -eu
file='逆光_GPT-6.3_Astra_Max_1080p60.mp4'
ffmpeg -v error -y -i picture.mp4 -i sound/mix.wav -map 0:v -map 1:a -af volume=-1.7dB -c:v copy -c:a aac -b:a 224k -movflags +faststart -metadata:s:a:0 language=zho -metadata:s:v:0 language=zho -metadata title='逆光 | GPT-6.3 Astra · Max' -metadata comment='FIRST LIGHT | 一部用代码逐帧绘制的原创科幻概念短片。' "$file"
ffprobe -v error -show_entries stream=codec_name,width,height,profile,duration,start_time,pix_fmt,color_space,r_frame_rate,avg_frame_rate,sample_rate,channels,nb_frames:format=size,duration -of json "$file" | tee check.json
ffmpeg -v error -xerror -i "$file" -map 0:v -map 0:a -f null -
