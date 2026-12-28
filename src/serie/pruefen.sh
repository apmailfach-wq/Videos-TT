#!/bin/bash
# Fertiges Video pruefen: src/serie/pruefen.sh rettungsgasse-video.mp4  -> Technik, Lautstaerke, Bilduebersicht
cd "$(dirname "$0")/../.."; V=$1; O=build/uebersicht.jpg; mkdir -p build
(ffmpeg -v error -i "$V" -f null - && echo "Video laeuft fehlerfrei durch" || echo "FEHLER beim Abspielen") &
(ffmpeg -hide_banner -nostats -i "$V" -vn -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input (Int|True)") &
(ffmpeg -y -v error -i "$V" -vf "fps=1,scale=180:-1,tile=10x6" -frames:v 1 "$O" && echo "$O") &
wait
ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames,duration -of default=nw=1 "$V"
# zweites Argument: Ordner der Folge, z. B. build/haken -> sekundenweise pruefen, wo Zuschauer abspringen koennten
[ -n "$2" ] && python3 src/serie/sekunden.py "$V" "$2"
