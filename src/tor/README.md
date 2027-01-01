# Zweiter Kanal: „Guess the player“ (berühmte Tore ohne Namen)
Wunsch des Nutzers (1.1.2027): schneller Kanal neben Oma Hilde, Vorbild @peakplayclassics_ (gezeichnete Tore, 9 s). Englisch, ohne Sprache, keine Credits.
Unser Unterschied: Kamera nah am Spieler, volles Stadion, Zähler („3 DOWN“), Zeitlupe vor dem Schuss, Level, Antwort nur in den Kommentaren. Keine Logos, kein fremder Kommentar.
- `gol.js`: das Tor als Daten (Wege [Sekunde, x, z], Ballkontakte, Schuss, Trikots). Neues Tor = neue Daten.
- `film.js`: Platz, Stadion, Spieler, Kamera. `render.py`: Texte, Ton, Export nach `tor-video.mp4`.
- Vorschau: `bash src/tor/vorschau.sh 0,1.2,5.5`. Ganz: `shoot.mjs` mit 4 Arbeitern nach `build/tor/frames` (vorher ganz leeren, auch die .json, sonst werden Bilder übersprungen), dann `render.py`; `build/tor/data.json` enthält `{"total": 12.75, "off": {}, "dur": {}, "words": {}}`. Dauert etwa 2 Minuten.
- Level 1: Maradona 1986, nach Beschreibung gebaut, ohne Originalbilder. Farben von Hosen, Stutzen und Torwart sind aus dem Gedächtnis.
- Regel des Nutzers: alles neutral. Keine Nummern, keine typische Frisur, keine Jahreszahl, alle Figuren gleich; nur die Trikotfarbe verrät etwas.
