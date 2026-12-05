#!/bin/bash
# Neue Folge der Serie „POV: Du nimmst deinen Chef beim Wort“ (Chef & Kevin)
# Nutzung: bash tools/neue_folge.sh <ordnername> <video-dateiname-ohne-.mp4>
#   z. B.  bash tools/neue_folge.sh urlaub wir-machen-urlaub
# Kopiert die Referenz-Folge src/team (Figuren, Kamera, Untertitel, Stimmen-EQ, Tempo, Muzak, Loop, CTA)
# nach src/<ordnername>. Danach: script.py, elevenlabs.json, SHOTS/Posen in scene.js, SFX in build_audio.py anpassen.
set -e
cd "$(dirname "$0")/.."
N="$1"; OUTNAME="$2"
[ -z "$N" ] || [ -z "$OUTNAME" ] && { echo "Nutzung: bash tools/neue_folge.sh <ordner> <videoname>"; exit 1; }
[ -e "src/$N" ] && { echo "src/$N existiert schon"; exit 1; }
mkdir -p "src/$N"
for f in build_audio.py fetch_elevenlabs.py render.html render.js scene.js script.py voicematch.py voice_ref.json; do cp "src/team/$f" "src/$N/"; done
sed -i "s#build/team#build/$N#g; s#wir-sind-ein-team#$OUTNAME#g; s#figuren-referenz-team#figuren-referenz-$N#g" "src/$N/render.js" "src/$N/render.html"
sed -i "s#\"build\" / \"team\"#\"build\" / \"$N\"#; s#build/team#build/$N#g" "src/$N/build_audio.py" "src/$N/fetch_elevenlabs.py"
echo '{"flow": "IRNMZrZSZEv9oK2LxJTs", "voices": {"chef": "Willy Lübke", "mit": "Ben"}, "lines": {}}' > "src/$N/elevenlabs.json"
echo "fertig: src/$N  (Pipeline: python3 fetch_elevenlabs.py && python3 build_audio.py && node render.js)"
