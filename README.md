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

## pov-trend-lab.mp4

**Titel:** POV Trend Lab · 15 s · 1080×1920 · 30 fps · Englisch (edge-tts `en-US-AndrewMultilingualNeural`)
**Hashtags:** #viraltrends #trendhack #shortvideo #duochallenge

Comic-Look, 5 Teile zu je 3 s auf einem 120-BPM-Beat: Hook (Handy in beiden Händen, Stativ) · Split-Screen aus
zwei Stiften und Haftnotiz · 4 Schnipser = 4 Looks (7,0/7,5/8,0/8,5 s) · Point, Cross, Spin mit Trendlinie · Close-up mit
Suchleiste „Viral Trends“. Beat und Geräusche sind selbst synthetisiert (keine fremde Musik).

```bash
cd src/trendlab          # braucht zusätzlich Node + Playwright (Chromium)
python3 tts.py && python3 audio.py && node render.mjs
node render.mjs still 1.4 7.1    # Standbilder -> build/trendlab/stills/
```

## pov-trend-lab-3d.mp4 (3D-Version)

Gleiches Skript und gleiche Stimme wie `pov-trend-lab.mp4`, komplett neu in 3D (three.js): Vinyl-Figuren, aufgeblasene
Buchstaben, Neon-Licht, Bewegungsunschärfe, Flug durch den Handy-Bildschirm, nahtloser Loop (Ende = Anfang).
Musik: selbst synthetisierter Phonk-House-Beat, 120 BPM.

```bash
cd src/trendlab && python3 tts.py            # Stimme + Wort-Timings (gemeinsam genutzt)
cd ../trendlab3d && npm install && python3 audio.py
node render.mjs                              # bricht es ab, macht ein neuer Start bei den fehlenden Bildern weiter
node render.mjs --fresh                      # nach Änderungen an der Szene: alle Bilder neu
node render.mjs still 1.0 7.3                # Standbilder -> build/trendlab3d/stills/
```

## oma-schnipst.mp4 (Zeichentrick, 31 s, Deutsch)

Der Enkel zeigt Oma einen Schnips-Trend, Oma schnipst zurück: Strickpulli, Festessen, Kartoffel statt Handy, und am Ende
ist der Zuschauer dran. Gezeichnet mit Canvas 2D (Tuschelinie, Schatten, Mimik, Lippenbewegung aus der Tonspur).
Stimmen: ElevenLabs v4, Oma = „Lisa - Tea, Takes & TikTok“, Enkel = „Lars“ (fertige Aufnahmen in `src/oma/voice/`).
Musik und Geräusche: selbst synthetisiert.

```bash
cd src/oma && python3 audio.py     # schneidet die Stimmen, Musik + Geräusche -> build/oma/
node render.mjs                    # ca. 1 Minute
node render.mjs still 1.2 8.9      # Standbilder -> build/oma/stills/
```

Seit der Überarbeitung sind beide Figuren immer im Bild (keine Großaufnahmen mehr).

## oma-action.mp4 (Action-Fassung, 27 s)

Gleiche Figuren, Stimmen und Format wie `oma-schnipst.mp4`, aber in Ganzkörper und mit mehr Bewegung: Wirbelsturm,
Verfolgungsjagd mit Riesenkloß, Küchendisco. Benutzt die Aufnahmen aus `src/oma/voice/`.

```bash
cd src/oma-action && python3 audio.py && node render.mjs   # ca. 1-2 Minuten
```

## pov-trend-lab-oma.mp4 (Zeichentrick-Fassung von „POV Trend Lab“, 15 s, Englisch)

Skript, Stimme und Musik wie `pov-trend-lab-3d.mp4`, gezeichnet im Stil von `oma-action.mp4` mit Enkel und Oma.
Vier Schnipser = vier Looks für beide, beim vierten tauschen sie die Kleidung. Ende = Anfang (Loop).

```bash
(cd src/trendlab && python3 tts.py) && (cd src/trendlab3d && python3 audio.py)   # Stimme und Musik
cd src/trendlab-oma && python3 prep.py && node render.mjs
```
