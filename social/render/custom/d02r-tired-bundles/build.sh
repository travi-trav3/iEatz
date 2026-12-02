#!/bin/bash
# Reel "iEatz asked what kind of tired I am" (d02r, Dec 2 2026). Real app screen recording of the
# meal bundles row and the "New parent on a budget" bundle, under a deep green headline band.
# usage: build.sh <ScreenRecording_11-02-2026 07-11-33_1.mp4> <out.mp4>   (bands b1..b4.png from bands.js)
SRC="$1"; OUT="$2"
ffmpeg -v error -y -i "$SRC" -loop 1 -t 12.8 -i b1.png -loop 1 -t 12.8 -i b2.png -loop 1 -t 12.8 -i b3.png -loop 1 -t 12.8 -i b4.png -f lavfi -t 12.8 -i anullsrc=r=48000:cl=stereo -filter_complex "
[0:v]fps=30,split=2[s1][s2];
[s1]trim=start=0:end=3.2,setpts=PTS-STARTPTS,crop=830:685:0:1585,scale=1080:892,pad=1080:1420:0:150:white,setsar=1[a];
[s2]trim=start=3.3:end=10.5,setpts=PTS-STARTPTS,crop=1206:1585:0:450,scale=1080:1420,setsar=1[b];
[a][b]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration=2.4[app];
color=c=0x0E4A2A:s=1080x1920:r=30:d=12.8[bg];
[bg][app]overlay=0:500:shortest=1[v0];
[v0][1:v]overlay=0:0:enable='between(t,0,3.2)'[v1];
[v1][2:v]overlay=0:0:enable='between(t,3.2,6.9)'[v2];
[v2][3:v]overlay=0:0:enable='between(t,6.9,10.4)'[v3];
[v3][4:v]overlay=0:0:enable='gte(t,10.4)',format=yuv420p[v]" -map "[v]" -map 5:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 128k -shortest -movflags +faststart "$OUT"
