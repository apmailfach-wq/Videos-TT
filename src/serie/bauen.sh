#!/bin/bash
# Folge komplett bauen und pruefen, auch in einer frischen Umgebung:  src/serie/bauen.sh haken   -> <folge>-video.mp4
# Schon gerechnete Bilder bleiben stehen: nach Aenderungen vorher die .jpg und .json der betroffenen Bilder in build/<folge>/frames loeschen
# (Bildnummer = Sekunde x 30), nach Aenderungen an den Zeiten alle.  "src/serie/bauen.sh haken setup" richtet nur ein, ohne zu rendern.
set -e
cd "$(dirname "$0")/../.."; F=$1; B=$PWD/build/$F; export THREE_DIR=${THREE_DIR:-$PWD/build/three/node_modules/three}
mkdir -p "$B/frames" "$B/sfx"; cp -n src/serie/sfx/* "$B/sfx/" 2>/dev/null || true
[ -d "$THREE_DIR" ] || npm install --silent --prefix build/three three@0.188.0
python3 -c "import numpy, PIL" 2>/dev/null || pip install -q numpy pillow
(cd "src/$F" && python3 voices.py && python3 data.py)
[ "$2" = setup ] && { echo "eingerichtet"; exit; }
(cd "src/$F"; for i in 0 1 2 3; do node shoot.mjs $i 4 30 "$B/frames" & done; wait; python3 render.py)
V=$F-video.mp4
python3 src/serie/kreuz.py "$B/frames" & bash src/serie/pruefen.sh "$V" "build/$F" & python3 src/serie/hoeren.py "$V" & wait
ls -la "$V"; echo "FERTIG. Jetzt build/sekunden.jpg ansehen."
