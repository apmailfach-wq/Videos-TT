#!/bin/bash
# all frames of the egg film -> build/ei2/frames (skips frames that exist; delete .jpg and .json to redo)
cd "$(dirname "$0")"; B=$PWD/../../build/ei2; export THREE_DIR=${THREE_DIR:-$PWD/../../build/three/node_modules/three}; mkdir -p $B/frames
for i in 0 1 2; do node shoot.mjs $i 3 30 $B/frames & done; wait; echo "frames: $(ls $B/frames/*.jpg | wc -l)"
