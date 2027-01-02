#!/bin/bash
# all frames, two workers; skips finished ones
cd "$(dirname "$0")/../../build/insp"; for k in 0 1; do venv/bin/python ../../src/inspektor/film.py $PWD/frames $k 2 2>&1 | grep -E "BILD|Error|line [0-9]" > r$k.log & done; wait; tail -n1 r0.log r1.log; ls frames/0*.png | wc -l
