#!/bin/bash
# new beginning (film2.py), two workers; waits until no film.py worker ($1 $2 = their pids) is left
cd "$(dirname "$0")/../../build/insp"; for p in "$@"; do while kill -0 $p 2>/dev/null; do sleep 2; done; done
for k in 0 1; do venv/bin/python ../../src/inspektor/film2.py $PWD/frames2 $k 2 2>&1 | grep -E "BILD|Error|line [0-9]" > s$k.log & done; wait; ls frames2/0*.png | wc -l
