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

## globus-*.mp4 („Omas Globus“-Serie)

Jede Folge: Omas alter Globus dreht sich, ihr Finger stoppt ihn („Tack!“), das Land leuchtet rot, Sturzflug ins Land,
Szene oder Fotos vor Ort, Rückflug auf den Wohnzimmertisch, Oma (JA) und Opa (NEIN) stellen die Frage, Opa schubst den
Globus an, nahtlose Schleife. 1080×1920, 30 fps. Anfang (3 s) und Ende (5 s) sind in jeder Folge gleich.

| Folge | Inhalt |
|---|---|
| `globus-niederlande.mp4` | Böllerverbot in den Niederlanden: seit 1.8.2026 F2/F3-Feuerwerk für Privatleute verboten, F1 (z. B. Wunderkerzen) bleibt erlaubt; Gemeinden können Vereinen Ausnahmen genehmigen |
| `globus-news-2026-12-29.mp4` | News vom 29.12.2026 (ca. 50 s, mit Sprecher): Kuba, Finnland, Deutschland; Frage: Bringt der Spritpreisdeckel was? |
| `globus-news-2026-12-29-18uhr.mp4` | News um 18 Uhr, 29.12.2026 (ca. 52 s, mit Sprecher, echte Fotos): New York/UN, Ukraine, Spanien, Niederlande; Frage: Böllerst du dieses Jahr? |

**Neue Folge:** `src/globus/folgen/niederlande.json` kopieren und anpassen:

- `land` – Ländercode (NL, JP, FR …), `fokus` – [Länge, Breite] eines Punkts mitten im Land
- `vergroesserung` – wie stark das Land beim „Tack!“ aufploppt (kleine Länder ca. 2.6, große 1)
- `schlagzeile`, `frage` – je Zeile ein Eintrag, zusammen höchstens 3–4 Wörter
- `mitte` – entweder `"szene": "niederlande"` oder `"fotos": ["fotos/a.jpg", "fotos/b.jpg"]` (Pfade ab Hauptordner),
  dazu `dauer` in Sekunden und `texte` mit `von`/`bis`

```bash
cd src/globus && npm install
node render.mjs niederlande               # -> ../../globus-niederlande.mp4 (braucht ffmpeg, Playwright, numpy)
node render.mjs niederlande bild 0 1.6 11 # Standbilder -> build/
SCHNELL=1 node render.mjs <folge> globus  # wenn es eilt: Globus-Bilder vorab, in halber Rechenzeit ...
SCHNELL=1 node render.mjs <folge> weiter  # ... danach nur noch Fotos ergänzen und Video schreiben
```

**Echte Fotos** (Vorlage: `folgen/news-2026-12-29-18uhr.json`): je Foto `datei`, `nachweis` (steht klein im Bild), `satz`/`nach` (wann es kommt),
`x`/`y` (Bildausschnitt 0–1). `datum: ["29.12.2026", "Stand 17:30 Uhr"]` blendet das Datum dauerhaft ein.

**Mehrere Länder + Sprecher** (Vorlage: `folgen/news-2026-12-29.json`): `stationen` enthält je Land `fokus`, `mitte` und die
Satznummern `saetze: [erster, letzter]`; `sprecher.saetze` sind Start/Ende jedes Satzes in der Tonaufnahme (Sekunden).
Alle Zeiten richten sich dann automatisch nach der Stimme (`js/zeitplan.js`). Szenen: `niederlande`, `kuba`, `finnland`, `deutschland`.

Ländergrenzen: Natural Earth (gemeinfrei). Alle Geräusche werden in `audio.py` erzeugt.

## news-2026-12-29-abend.mp4 („News für dich“ mit Klaus und Rafael)

Abendausgabe vom 29.12.2026 (58,9 s): Globus, echte Fotos, Studio. Themen: UN/Kuba, Leverkusen, Tanken, Hirschbaby in Köln, Kuhmilch-Aufpreis in Freiburg; Frage: Hafermilch im Kaffee, Ja oder Nein?
Quellcode: `src/news/ep-2026-12-29-abend/`, Ablauf und Regeln: `src/news/FORMAT.md`, Quellen und Fotolizenzen: `QUELLEN.md` im Episodenordner.

## schlagzeilen-2026-12-30.mp4 (Kurzformat „5 Schlagzeilen, ein Wort fehlt“)

Probefolge mit Klaus und Rafael (25 s): Leverkusen, Kuba, Tanken, Kino, Brot am Amazonas.
Quellcode: `src/news/schlagzeilen-2026-12-30/`, Regeln: letzter Abschnitt in `src/news/FORMAT.md`.
