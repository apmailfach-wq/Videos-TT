# Drittes Format: „Will he survive?“ (ein Ei auf der Flucht)
Wunsch des Nutzers (2.1.2027): ein Format mit Chance auf Millionen, ohne Sprache, schön und packend. Nicht wieder Murmeln, Flaggen oder Hilde.
Teil 1: Freund landet in der Pfanne, Flucht vor der Hand, Messer, erster Riss, Sprung von der Platte, weiche Landung auf der Katze, sie wacht auf. Offenes Ende „PART 2?“.
- `figur.js` das Ei (`make`, `pose`: Blick, Lider, Brauen, Mund, Arme, Füße, Risse), `tiere.js` Hand und Katze mit Fell, `kueche.js` Küche, `form.js` weiche Körper, `bild.js` Filmlook (Bewegungsunschärfe, Tiefenschärfe), `film.js` Einstellungen und Zeiten, `ton.py` kompletter Ton selbst erzeugt, `render.py` Texte und Export.
- `build/ei/data.json`: `{"total": 20, "off": {}, "dur": {}, "words": {}}`. Vorschau `vorschau.sh 0,3.4,9`, alle Bilder `rendern.sh` (etwa 25 min, vorhandene Bilder bleiben; zum Neurechnen .jpg und .json löschen), dann `python3 render.py`.
