# Videos-TT

Automatisch generierte TikTok-Videos (1080×1920, 30 fps) – komplett per Code gerendert.

## notwehr-video.mp4

**Thema:** Strafe nach einer Schlägerei, wenn man selbst angegriffen wurde (Rechtslage in Deutschland)
Länge ca. 85 s · Voiceover: edge-tts `de-AT-JonasNeural` (+12 % Tempo)

| Abschnitt | Zeit | Inhalt |
|---|---|---|
| Hook | 0–7 s | Angegriffen, gewehrt – und selbst angezeigt? |
| § 32 StGB | 7–26 s | Notwehr: gegenwärtiger, rechtswidriger Angriff, mildestes sicheres Mittel, niemand muss weglaufen |
| § 33 StGB | 26–39 s | Notwehrexzess aus Furcht, Schrecken, Verwirrung |
| Die Grenze | 39–63 s | Angreifer am Boden/gibt auf → Schluss; § 223 (bis 5 J.), § 224 (6 Mon.–10 J.) |
| 3 Tipps | 63–75 s | Schweigen, Attest + Zeugen, Fachanwalt |
| Frage an die Zuschauer | 75–85 s | „Wurdet ihr schon mal angegriffen …? Schreibt eure Erfahrung in die Kommentare und speichert das Video!“ (groß eingeblendet) |

Keine Rechtsberatung.

## Neu erzeugen

```bash
pip install -r requirements.txt   # ffmpeg + Inter (für Fließtext) werden vorausgesetzt
cd src
python3 tts.py          # Voiceover je Szene + Wort-Timings -> build/
python3 render.py       # rendert ../notwehr-video.mp4
python3 render.py preview 5 30 60   # Standbilder zur Kontrolle -> build/stills/
```

- `src/script.py` – Sprechertext je Szene, Stimme, Tempo
- `src/tts.py` – edge-tts mit Wortgrenzen (Untertitel-Timing)
- `src/render.py` – Pillow-Frames im flachen Erklärfilm-Look → ffmpeg (H.264/AAC):
  hellgrauer Hintergrund, breite Headline (Unbounded) tippt sich oben ein, Kapitel-Badge,
  animierte Strichmännchen (türkis = du, dunkelblau = Angreifer), Gesetzesseiten, Polaroids
  mit Handschrift (Caveat), Umschläge, Stempel, dunkle Spotlight-Szenen für „Panik“.
- `fonts/` – Unbounded + Caveat (SIL Open Font License, via Google Fonts)

Die Szenendauern ergeben sich direkt aus der Länge der Tonspur; Key-Points werden auf das jeweils gesprochene Wort getimt.


## fuehrerschein-video.mp4 (Erklär-Format)

Gleiches Thema im klaren Erklär-Look wie das Notwehr-Video: eine Erzählstimme, getippte Headlines,
Kapitel 1 Party · 2 Morgen · 3 Kontrolle · 4 Strafen · 5 Fazit, Strichmännchen (Rafael türkis, Klaus orange,
Polizei blau), Promille-Kurve, Laborbefund, Stempel, Untertitel, Community-Frage. Ca. 81 s.
Quelle: `src/fuehrerschein2/` (`python3 tts.py && python3 render.py`). Stimme in `script.py` (VOICE);
Variante mit Conrad-Stimme: `fuehrerschein-video-conrad.mp4` (`VIDEO_OUT=fuehrerschein-video-conrad.mp4 python3 render.py`).

### Version mit eigener Stimme: `fuehrerschein-video-eigene-stimme.mp4`
Eigene Aufnahme → `align.py` (Text-zu-Pausen-Zuordnung ohne Spracherkennung) → `build_voice.py`
(entrauschen, Pausen kürzen, Tempo ×1,2) → `VOICE_DIR=… VIDEO_OUT=… python3 render.py`.

## fuehrerschein-video-neon.mp4 (Neon-Kurzfilm-Version)

**Thema:** „Gestern gewonnen, heute den Führerschein verloren?“ – Restalkohol & Cannabis am Morgen nach der Siegesfeier
Länge ca. 84 s · 1080×1920 · 30 fps · Neon-Look (Türkis/Magenta/Gelb) mit weichen 3D-Figuren und Bloom

| Abschnitt | Inhalt |
|---|---|
| Hook | Tor in Zeitlupe → Konfetti → harter Schnitt auf Blaulicht, Glitch-Text, Führerschein reißt |
| Siegesparty | Drohnenflug, Rafael (Joint, Popcorn, Rauch-Fußball), Klaus (Bierzähler mit Ka-Ching), Splitscreen |
| Die Nacht | Zeitraffer 23:00 → 06:30, Röntgenblick mit THC-Partikeln/Alkohol-Blasen, Tacho im roten Bereich |
| Der Morgen | Wecker, Spiegel-Dialoge, Türen knallen, „Wirklich?“, Zündschlüssel |
| Die Fahrt | Verfolgerkamera, Cockpit, Drohne, Ampel – Bremse quietscht |
| Kontrolle | Blaulicht, Polizist, Comic-Freeze, 0,5 ‰ am Pustegerät, 3D-Fakten-Stempel |
| Pointe & Frage | „Deutschland hat gewonnen … und wir haben verloren.“, Bus-Szene, Community-Frage, Loop zurück zum Ball |

Fakten (Stand 2026, ohne Gewähr): THC-Grenzwert 3,5 ng/ml Blutserum (§ 24a StVG); ab 0,5 ‰ bzw. 3,5 ng/ml beim
ersten Verstoß 500 €, 2 Punkte, 1 Monat Fahrverbot; ab 0,3 ‰ mit Fahrfehler/Ausfallerscheinungen Straftat (§ 316 StGB);
Mischkonsum Cannabis + Alkohol 1.000 €; Probezeit/unter 21: 0,0 ‰ und Cannabisverbot (§ 24c StVG).

```bash
cd src/fuehrerschein
python3 tts.py                 # Stimmen je Figur (script.py: VOICES / LINES) -> build/fuehrerschein/
python3 render.py              # rendert ../../fuehrerschein-video-neon.mp4
python3 render.py shots        # Schnittliste
python3 render.py preview 5 30 # Standbilder
```

## der-chef-hat-immer-recht.mp4 (2D-Comedy-Sketch, exakt 20 s)

„DER CHEF HAT IMMER RECHT!“ – Chef (~50, weißes Hemd, dunkle Krawatte) vs. Mitarbeiter (~35, Ärmel hochgekrempelt).
Dialog 1:1 nach Drehbuch, keine Erzählstimme. Figuren-Referenz: `figuren-referenz.png` (alle Einstellungen nutzen dieselben Zeichenfunktionen).

| Zeit | Szene |
|---|---|
| 0–4 s | Hook: Nahaufnahme Chef („Warum sind Sie heute schon wieder zu spät?“), Gegenschuss Mitarbeiter, „Und?!“ mit Punch-Zoom |
| 4–13 s | Eskalation: Zeigefinger-Belehrung, „Wann darf ich gehen?“, Faust auf den Tisch, Detail-Grinsen „Dann fangen Sie doch schon mal an.“ |
| 13–14 s | Chef erstarrt – Crash-Zoom + Comedy-Sting |
| 14–19 s | „Sie sind gefeuert!“ (springt auf) → „Perfekt! …maximal flexibel.“ → Jacke, Abgang, Tür knallt, Chef sitzt mit offenem Mund da |
| 19–20 s | Freeze Frame + „MANCHMAL IST KÜNDIGUNG EIN UPGRADE.“ |

Stimmen: edge-tts `de-DE-ConradNeural` (Chef) / `de-DE-FlorianMultilingualNeural` (Mitarbeiter); Lippen-Synchron aus der Lautstärke-Hüllkurve,
Wort-für-Wort-Untertitel (gelb = Chef, mint = Mitarbeiter); Büro-Atmo, Tastatur, Tisch-Schlag, Stuhl, Tür, Record-Scratch synthetisch.

```bash
cd src/chef
python3 tts.py && python3 build_audio.py   # Stimmen + 20-s-Mix + timeline.json
node render.js                             # Canvas-Animation (Playwright/Chromium) -> ../../der-chef-hat-immer-recht.mp4
node render.js stills 0.5 9.2 19.5         # Kontrollbilder;  node render.js sheet -> figuren-referenz.png
```

## wir-sind-eine-familie.mp4 (Comedy-Sketch, 28 s)

„WENN DER CHEF SAGT: ‚WIR SIND EINE FAMILIE‘“. Kevin will mehr Gehalt und nimmt den Spruch wörtlich:
„Okay, Papa.“ → Taschengeld (= Gehalt), das Auto am Wochenende (= Dienstwagen), ein eigenes Zimmer mit Fenster (= Einzelbüro)
→ „Sie sind gefeuert!“ → „Man kann seine Familie nicht feuern.“ → „Ich sag's Mama.“ – „Wer ist denn Mama?!“ – „Die Personalabteilung.“
→ das Telefon klingelt: PERSONALABTEILUNG. Freeze: „SAG NIEMALS ‚WIR SIND EINE FAMILIE.‘“ + „MARKIER DEINEN CHEF“.
Gleiche Figuren wie im Chef-Video. Quelle: `src/familie/` (`python3 tts.py && python3 build_audio.py && node render.js`).
