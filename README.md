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

## pflege-erbe-video.mp4 („Das Erbe von Herrn Weber“)

Pflegekraft erbt das Haus von Herrn Weber; der Sohn Thomas sagt, er habe jeden Sonntag angerufen. Erst ganz
am Ende kommt die Auflösung (Retention): das Hörgerät mit seit Jahren leerer Batterie und 156 Nachrichten auf
dem Anrufbeantworter – Weber hat das Klingeln nie gehört. Ca. 106 s · 1080×1920 · 30 fps · H.264 crf 19 + AAC 192k · ca. 14 MB.

**Stimmen (ElevenLabs eleven_v4, je 2 Takes):** Erzähler Hendryk – Warm German Narrator, Herr Weber
Reinhardt Ego, Thomas Robin ([crying] [whispers]), Anrufbeantworter Victoria. Ein einziger Erzähler-Take
für die ganze Geschichte, damit die Schlussfrage im selben Ton bleibt. Anrufbeantworter und Thomas'
Nachricht laufen durch einen Telefon-Filter (Bandpass, Sättigung, Bandrauschen). Takes + Wort-Timings: `assets/pflege/voice/`
(`takes.json`, gewählter Take = `chosen`).

**Look:** 2D-Figuren mit weichen Kontaktschatten und Kantenschattierung vor unscharfen Sets
(Tiefenunschärfe), Lichtquelle pro Szene, Bloom, Filmkorn, Farblook. Statische Einstellungen mit
harten Schnitten, Figuren von Kopf bis Fuß in der Safe Zone (x 108–972, y 230–1536), Kamera-Ziel y 883.

**Untertitel:** wortweise mit Pop, aktuelles Wort gelb, Sprecherfarbe (Erzähler weiß, Weber hellblau,
Thomas orange, Anrufbeantworter grün), Pointen-Wörter größer + gelb, dunkle Box, unterste Zeile bei y 1386, DejaVu Sans Bold 62.
Titelpille „Das Erbe von Herrn Weber“ bei y 320, am Ende „Drück + zum Folgen & kommentiere!“.

Ablauf: Friedhof (Hook) → Mau-Mau-Rückblende (Hörgerät hinterm Ohr schon sichtbar) → sonntags allein am
Telefon („Es hat nie geklingelt.“) → leerer Stuhl/Kuchen → Umschlag am Bett → Uhr bleibt stehen („Dann stirbt
er.“) → Thomas am Grab („Ich habe jeden Sonntag angerufen …“) → zweiter Brief → Split-Screen Testament/Haus →
Schublade mit Hörgerät → leere Batterie → blinkender Anrufbeantworter „156“ → Thomas' Nachricht (Rückblende)
→ Weber neben dem klingelnden Telefon, ohne es zu hören → Frage + 🏠/💔-Abstimmung. Die Musik bleibt bis zum
Schluss und blendet weich aus (nur beim Stehenbleiben der Uhr ist sie kurz weg).

```bash
cd src/pflege
python3 render.py info          # Zeitplan, Ticks, Untertitel-Blöcke
python3 render.py preview 2 20  # Standbilder -> build/pflege/stills/
python3 render.py               # rendert ../../pflege-erbe-video.mp4
```
