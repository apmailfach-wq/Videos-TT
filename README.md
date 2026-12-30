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

## News-Format „News für dich“: `news-2026-12-27.mp4`

Tägliche News mit Klaus (erklärt) und Rafael (reagiert), ca. 92 s: Sprit · Geld ab 1.1. · Silvester-Recht · Absurdes · Frage an die Zuschauer.
Stimmen: ElevenLabs v4 („Jan“ = Klaus, „Felix“ = Rafael). Musik und Effekte werden per Code erzeugt.

```bash
pip install numpy && npm i -g playwright        # Chromium + ffmpeg vorausgesetzt
cd src/news
python3 assemble.py ep-2026-12-27               # Dialogschnitt, Wort-Timings, Musik/SFX -> build/
NODE_PATH=$(npm root -g) node render.js ep-2026-12-27                 # -> build/ep-2026-12-27/out.mp4
NODE_PATH=$(npm root -g) node render.js ep-2026-12-27 preview 5 30    # Standbilder
```

- `engine.js` – Zeichenbibliothek (Licht, Partikel, Autos, Kalender, Stempel) und die beiden Figuren
- `ep-…/episode.json` – Text, Schnittmarken, Soundeffekte; `ep-…/scenes.js` – Szenen der Folge

Quellen (Stand 27.12.2026): ADAC und t-online (Tankrabatt, Preisdeckel) · biallo.de und regionalheute.de (Mindestlohn, Deutschlandticket,
Zuzahlung) · drohnen.de, om-online.de, mandati.de (Feuerwerk) · Polizeipräsidium Südhessen via hessenschau.de (Saugroboter).
120 € brutto = 0,70 € × 40 h × 52 / 12. Keine Rechtsberatung. Landesgrenzen: isellsoap/deutschlandGeoJSON.

### V2: `news-2026-12-27-v2.mp4` (60 fps, ca. 95 s)
Offener Hook („Wer ist da drin?“) mit Auflösung am Ende, Kamera-Punches, Bloom, Reaktionen, Kommentar-Duell (F/A) und Namensfrage; das Ende führt zurück zum Anfang.
Quelle: `src/news/ep-2026-12-27-v2/`. Vor dem Rendern prüfen: `node render.js <ep> check <Dauer>`; einzelne Viertel neu rendern: `SEG=0,2 node render.js <ep>`.
Hinweis: `ep-2026-12-27/` (V1) nutzt dieselbe `engine.js`.

### V3: `news-2026-12-27-v3.mp4` (60 fps, ca. 90 s) – Test
Nur der jeweilige Sprecher ist im Bild (`VIS` in `scenes.js`), starke Szenen laufen im ganzen Bild. Rafael hat vier kurze Einsätze, im Finale sind beide zu sehen.

### Final: `news-2026-12-27-final.mp4` (60 fps, ca. 95 s) – aktuelle Fassung „News für dich“
Beide Moderatoren bleiben durchgehend am Studiotisch (Quelle `ep-2026-12-27-v4/`). V3 war ein Test mit nur einem Sprecher im Bild.

### Ruhige Fassung: `news-2026-12-27-klar.mp4` (60 fps, 44 s) – aktueller Stil
Ein Thema pro Video, seriöse Studio-Optik, eine Tafel pro Fakt, Quelle immer sichtbar, kein Blinken (Quelle `ep-2026-12-27-klar/`, Logo `logo/logo-klar.png`). Rafael stellt die Fragen der Zuschauer, Klaus antwortet. `short-*` und `calm.py` sind Zwischenentwürfe.

### Drei Themen: `news-2026-12-27-drei-themen.mp4` (60 fps, 46 s) – aktuelle Fassung
Ruhiger Stil, drei Themen (Warnung, Geld, kurioser Schluss). Quelle `ep-2026-12-27-drei/`.

### Abendfolge: `news-2026-12-27-abend.mp4` (60 fps, 46 s)
Zuzahlung in der Apotheke, Feuerwerk-Regeln, Karaoke statt Hilferufe. Quelle `ep-2026-12-27-abend/`.

### `news-2026-12-28.mp4` (60 fps, 59 s): neues Studio-Format
Bildschirmfüllende gezeichnete Szenen und Satellitenkarten (NASA Blue Marble, Grenzen: Natural Earth) auf einer Videowand, Klaus und Rafael sitzen davor am Tisch. Quelle `ep-2026-12-28/`, Bilder in `img/` werden von `render.js` automatisch geladen, `refined:true` schaltet die neuen Gesichter ein.

## `news-2026-12-28-dialog.mp4` (60 fps, 59 s)

Dialogue version of the 28 December episode, replaces `news-2026-12-28.mp4` for posting.
Source: `src/news/ep-2026-12-28-dialog/`. The hosts talk to each other instead of reading items,
and each line has its own facial expression (`ACT` in `scenes.js`: smile, brows, frown, wide eyes, head turn).

Music: own track, fully synthesised by `src/news/music.py` (melodic slap house, A minor, 121 bpm).
Full version: `news-fuer-dich-track.mp3` (100 s). Before running `assemble.py`, create the episode arrangement:
`NEWS_BPM=122.85 python3 music.py ../../build/ep-2026-12-28-dialog/track.wav calm:11 drop:6 break:3 gap:1 drop:9 end:1`
(`"track"` in `episode.json` is its volume).

## `news-fuer-dich-song.mp4` (60 fps, 38 s)

Video for the track without speech, so others can use the sound. Source: `src/news/track-video/`.
From `src/news`: `python3 track-video/build.py`, then `node render.js track-video`.

## `news-2026-12-28-abend.mp4` (60 fps, 59 s)

Evening episode, 28 December: Cuba breaks off relations, Leverkusen, fuel rebate, fireworks sale, the papal puppy.
Source: `src/news/ep-2026-12-28-abend/` (current template, figures move). Arrangement:
`NEWS_BPM=124.3 python3 music.py ../../build/ep-2026-12-28-abend/track.wav calm:12 drop:4 break:1 gap:1 drop:12 end:1`

## `news-2026-12-29.mp4` (60 fps, 57 s)
Bulletin with the 3D globe opening: globe, wordmark and date on the studio wall, Klaus and Rafael present as usual.
Source: `src/news/ep-2026-12-29/` (current template) and `src/news/globus/` (globe model `globus.js` from the "Omas Globus" series, relit for the studio).
Build: `cd src/news/globus && npm ci`, then from `src/news`: `node globus/render.mjs ep-2026-12-29`,
`NEWS_BPM=117.4 python3 music.py ../../build/ep-2026-12-29/track.wav calm:12 drop:5 break:4 gap:1 drop:5 end:1`, `python3 assemble.py ep-2026-12-29`, `tools/finish.sh ep-2026-12-29`.

## `probe-echte-fotos.mp4` (60 fps, 26 s): sample, not an episode
Tests real photos on the video wall (`foto()` in `src/news/probe-fotos/scenes.js`), voices and globe frames from `ep-2026-12-29`
(link its globe frames first: `ln -s ../ep-2026-12-29/globus build/probe-fotos/globus`; music `NEWS_BPM=121 … calm:4 drop:9 end:2`).
Photos, all public domain: Havana (highsm 06059, 06110) and fortune teller machine (highsm 31010) by Carol M. Highsmith, Library of Congress;
bell pepper (D255-19, Steve Ausmus) and potatoes (K9152-1, Scott Bauer), USDA Agricultural Research Service.

## Second channel: "Nie abgeschickt" (`nie-abgeschickt-*.mp4`, 30 fps, 26 to 30 s)
Messages someone types and never sends. Source: `src/nie-abgeschickt/`. Stories live in `folgen.json` (hook, old messages, `akte`:
`p` pause, `t` type, `d` delete, `s` send, `dots`, `in` reply, `still` music off/on), `plan.cjs` turns them into a timeline for picture (`engine.js`) and sound (`audio.py`).
Backgrounds: `regen`, `lichter`, `nacht`. Music (`musik.py`): one own channel melody in a sad and a funny version, played with recordings of real instruments (`klang/`, licences in `klang/QUELLEN.md`; the piano must be credited, the end card does it). Its last note is missing until the end card. `node render.cjs <folge> ton` swaps only the sound. Stories are fictional, font Instrument Serif (OFL).
Build: `cd src/nie-abgeschickt && node render.cjs papa` (stills: `node render.cjs papa bild 0 5 ende`) -> `build/na/`.
Covers: `node src/nie-abgeschickt/cover.cjs` -> `nie-abgeschickt-cover-*.png`.
Fast format (`"kurz":1` in `folgen.json`, drawn by `kurz.js`): 13 s, bright, big bubbles, hook on the first frame, no end card. Made after the first upload was watched only 2.8 s on average.
