#!/bin/bash
# Standbilder mit Untertiteln: src/serie/vorschau.sh gasse 0.5,12.8,21.3 [Spalten] [Breite]  -> build/<folge>/vorschau.jpg
set -e
cd "$(dirname "$0")/../.."; F=$1; T=$2; C=${3:-5}; W=${4:-300}; B=$PWD/build/$F
export THREE_DIR=${THREE_DIR:-$PWD/build/three/node_modules/three}
[ -d "$THREE_DIR" ] || npm install --silent --prefix build/three three@0.188.0
mkdir -p "$B/prev" "$B/prevhud"; rm -f "$B"/prev/*.jpg "$B"/prev/*.json "$B"/prevhud/*.jpg
cd "src/$F"; for i in 0 1 2 3; do node shoot.mjs $i 4 30 "$B/prev" "$T" & done; wait
FRAMES="$B/prevhud" python3 - "$B" "$T" "$C" "$W" <<'P'
import shutil, sys
sys.path.insert(0, ".")
import render as r
from PIL import Image
b, times, c, w = sys.argv[1], [float(x) for x in sys.argv[2].split(",")], int(sys.argv[3]), int(sys.argv[4])
h = w * 16 // 9
o = Image.new("RGB", (c * w, -(-len(times) // c) * h))
for i, t in enumerate(times):
    n = round(t * 30)
    shutil.copy(f"{b}/prev/{i:05d}.jpg", f"{b}/prevhud/{n:05d}.jpg")
    o.paste(Image.frombytes("RGB", (1080, 1920), r.finish(n)).resize((w, h)), (i % c * w, i // c * h))
o.save(f"{b}/vorschau.jpg")
print(f"{b}/vorschau.jpg")
P
