#!/bin/bash
# contact sheet of single moments: tools/preview.sh <ep> <seconds> [...]  -> build/<ep>/ov.jpg
cd "$(dirname "$0")/.." || exit 1; E=$1; shift; export NODE_PATH=$(npm root -g)
node render.js "$E" preview "$@" >/dev/null || exit 1
cd "../../build/$E/stills" || exit 1; rm -f sheet_*.jpg; n=0
for t in "$@"; do cp "$(printf %06.2f.jpg "$t")" "$(printf sheet_%03d.jpg $n)"; n=$((n+1)); done
ffmpeg -y -v error -i sheet_%03d.jpg -vf "scale=420:-1,tile=4x$(((n+3)/4))" -frames:v 1 ../ov.jpg && echo "build/$E/ov.jpg"
