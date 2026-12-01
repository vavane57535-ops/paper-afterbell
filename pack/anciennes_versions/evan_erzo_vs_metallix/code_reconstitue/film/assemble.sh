#!/bin/bash
set -e
cd /home/claude/work/clash/out
ls chunks/c*.mp4 | grep -v part | sort | sed "s#^#file '#; s#\$#'#" > concat.txt
ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy video_only.mp4
ffmpeg -v error -y -i video_only.mp4 -i film_mix.wav -map 0:v -map 1:a -c:v copy -af "volume=-1.5dB" -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart final.part.mp4
mv final.part.mp4 Evan-Erzo-vs-Metallix.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of default=nw=1 Evan-Erzo-vs-Metallix.mp4
