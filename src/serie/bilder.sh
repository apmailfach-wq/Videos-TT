#!/bin/bash
# Standbilder ohne Untertitel, schnell zum Nachsehen:  src/serie/bilder.sh haken "3.5,10.2,44" [Spalten] [Breite]  -> build/<folge>/bilder.jpg
# Fasst die fertigen Bilder in build/<folge>/frames nicht an. Neue Folge vorher einmal mit "bauen.sh <folge> setup" einrichten.
cd "$(dirname "$0")/../.."; B=$PWD/build/$1; export THREE_DIR=${THREE_DIR:-$PWD/build/three/node_modules/three}; mkdir -p "$B/prev"; rm -f "$B"/prev/*
(cd "src/$1"; for i in 0 1 2 3; do node shoot.mjs $i 4 30 "$B/prev" "$2" & done; wait)
python3 - "$B" "${3:-4}" "${4:-480}" <<'P'
import glob, json, sys
from PIL import Image, ImageDraw
b, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
F, h = sorted(glob.glob(b + "/prev/*.jpg")), w * 16 // 9
g = Image.new("RGB", (c * w, -(-len(F) // c) * h))
for i, f in enumerate(F):
    im, j = Image.open(f).resize((w, h)), json.load(open(f[:-3] + "json"))
    ImageDraw.Draw(im).text((6, 6), f"{j['t']:.2f} {j.get('cross') or ''}", fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0), font_size=20)
    g.paste(im, (i % c * w, i // c * h))
g.save(b + "/bilder.jpg", quality=88)
print(b + "/bilder.jpg")
P
