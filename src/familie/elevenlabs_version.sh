#!/bin/bash
# Erzeugt wir-sind-eine-familie.mp4 mit den ElevenLabs-Stimmen (Download -> Mix -> Render)
set -e
cd "$(dirname "$0")"
python3 fetch_elevenlabs.py
python3 build_audio.py
node render.js
