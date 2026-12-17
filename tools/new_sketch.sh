#!/usr/bin/env bash
# Start a new sketch from the Facharzt-Termin template (safe-zone camera, subtitles, audio, QA included).
# usage: bash tools/new_sketch.sh <name> <output.mp4>
#   e.g. bash tools/new_sketch.sh paket paketbote.mp4
set -euo pipefail
name=${1:?name}; out=${2:?output mp4 name}
root=$(cd "$(dirname "$0")/.." && pwd)
dst="$root/src/$name"
[ -e "$dst" ] && { echo "src/$name exists already"; exit 1; }
mkdir -p "$dst" "$root/assets/$name/voice" "$root/assets/$name/sfx"
sed -e "s#'assets', 'termin'#'assets', '$name'#" \
    -e "s#'build', 'termin'#'build', '$name'#" \
    -e "s#'facharzt-termin.mp4'#'$out'#" \
    -e "s#build/termin/#build/$name/#" \
    -e "s#facharzt-termin.mp4#$out#" \
    "$root/src/termin/render.py" > "$dst/render.py"
echo "created src/$name/render.py  (output: $out)"
echo "next: replace story constants, VOICES, SUB_LINES, shots; voices -> assets/$name/voice/"
