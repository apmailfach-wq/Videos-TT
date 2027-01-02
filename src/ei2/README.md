# Will he survive? Fassung 2: Ei spielt Tomate, surft auf Butter, Katze schiebt es vom Tisch
Wunsch des Nutzers: lustiger. Nutzt Figuren, Küche und Filmlook aus `src/ei`. Neu: `sitz.js` (sitzende Katze mit beweglicher Pfote, Tomatenstiel, Butter, Pfeffer), `film.js`, `ton2.py`, `render.py` → `ei2-video.mp4`.
- Bilder 0–70 (Pfanne, Schreck) kommen aus `build/ei/frames` der ersten Fassung: erst dort rechnen, dann .jpg und .json nach `build/ei2/frames` kopieren.
- `build/ei2/data.json`: `{"total": 20.4, "off": {}, "dur": {}, "words": {}}`. Dann `rendern.sh` und `python3 render.py`.
