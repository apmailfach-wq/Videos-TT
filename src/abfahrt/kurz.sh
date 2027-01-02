#!/bin/bash
# the 49 pictures of the accident in episode 12 that the film shows as a memory -> build/reinlassen/prev (once, before render.py)
cd "$(dirname "$0")/../.."; export THREE_DIR=${THREE_DIR:-$PWD/build/three/node_modules/three}; mkdir -p build/reinlassen/prev
T=$(python3 -c "print(','.join(str(round(f/30,4)) for f in [*range(588,606),*range(618,664,3),*range(706,750,3)]))")
(cd src/reinlassen; python3 voices.py; python3 data.py; for i in 0 1 2 3; do node shoot.mjs $i 4 30 ../../build/reinlassen/prev "$T" & done; wait)
