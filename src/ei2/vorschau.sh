#!/bin/bash
# src/ei2/vorschau.sh 0,1.2,5.5 [columns] [width] -> build/ei2/v.jpg
cd "$(dirname "$0")"; B=$PWD/../../build/ei2; export THREE_DIR=${THREE_DIR:-$PWD/../../build/three/node_modules/three}; rm -f $B/prev/*
for i in 0 1; do node shoot.mjs $i 2 30 $B/prev "$1" & done; wait
ffmpeg -v error -y -i $B/prev/%05d.jpg -vf "scale=${3:-360}:-1,tile=${2:-5}x$(( ($(echo $1 | tr ',' '\n' | wc -l) + ${2:-5} - 1) / ${2:-5} ))" -frames:v 1 $B/v.jpg
