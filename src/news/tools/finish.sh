#!/bin/bash
# check all scenes, render, verify: tools/finish.sh <ep>   (2 to 3 minutes, run in the background)
cd "$(dirname "$0")/.." || exit 1; E=$1; O=../../build/$E; export NODE_PATH=$(npm root -g)
D=$(python3 -c "import json;print(json.loads(open('$O/data.js').read()[12:])['dur'])")
node render.js "$E" check "$D" && node render.js "$E" | tail -1 || exit 1
ffprobe -v error -show_entries format=duration -of csv=p=0 "$O/out.mp4"
ffmpeg -i "$O/out.mp4" -vf "scale=270:-1,blackdetect=d=0.03" -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|^ *I: |Peak:"
ffmpeg -y -v error -i "$O/out.mp4" -vf "fps=1/4,scale=230:-1,tile=9x2" -frames:v 1 "$O/fin.jpg"
ffmpeg -y -v error -i "$O/out.mp4" -vn -ac 1 "$O/speech.mp3" && timeout 120 python3 tools/whisper.py "$O/speech" | sed 's/@[0-9.]*//g'
