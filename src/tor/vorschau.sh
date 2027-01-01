#!/bin/bash
# src/tor/vorschau.sh 0,1.2,5.5 [columns] [width] -> build/tor/vorschau.jpg
cd "$(dirname "$0")"; B=$PWD/../../build/tor; export THREE_DIR=${THREE_DIR:-$PWD/../../build/three/node_modules/three}; mkdir -p $B/prev $B/hud; rm -f $B/prev/*.jpg $B/prev/*.json $B/hud/*.jpg
for i in 0 1 2 3; do node shoot.mjs $i 4 30 $B/prev "$1" | grep -v "^worker" & done; wait
FRAMES=$B/hud python3 - "$1" "${2:-7}" "${3:-300}" <<'P'
import shutil, sys
sys.path.insert(0, ".")
import render as r
from PIL import Image
T, c, w = [float(x) for x in sys.argv[1].split(",")], int(sys.argv[2]), int(sys.argv[3])
h = w * 16 // 9
o = Image.new("RGB", (c * w, -(-len(T) // c) * h))
for i, t in enumerate(T):
    shutil.copy(r.B / "prev" / f"{i:05d}.jpg", r.FR / f"{round(t * 30):05d}.jpg")
    o.paste(Image.frombytes("RGB", (1080, 1920), r.finish(round(t * 30))).resize((w, h)), (i % c * w, i // c * h))
o.save(r.B / "vorschau.jpg")
P
