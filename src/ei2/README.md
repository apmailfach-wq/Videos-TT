# Will he survive? Fassung 2: Ei spielt Tomate, surft auf Butter, Katze schiebt es vom Tisch
Wunsch des Nutzers: lustiger. Nutzt Figuren, Küche und Filmlook aus `src/ei`. Neu: `sitz.js` (sitzende Katze mit beweglicher Pfote, Tomatenstiel, Butter, Pfeffer), `film.js`, `ton2.py`, `render.py` → `ei2-video.mp4`.
- Bilder 0–70 (Pfanne, Schreck) kommen aus `build/ei/frames` der ersten Fassung: erst dort rechnen, dann .jpg und .json nach `build/ei2/frames` kopieren.
- `build/ei2/data.json`: `{"total": 20.4, "off": {}, "dur": {}, "words": {}}`. Dann `rendern.sh` und `python3 render.py`.
- Ton danach absenken (sonst Spitze +0,4 dBTP), Ergebnis −14 LUFS / −1,9 dBTP: `ffmpeg -i roh.mp4 -c:v copy -af "volume=-1.3dB,aresample=192000,alimiter=limit=0.8:level=false:attack=2:release=60,aresample=48000" -c:a aac -b:a 192k -movflags +faststart ei2-video.mp4`
