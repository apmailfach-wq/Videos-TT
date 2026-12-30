# News für dich: Generaldatei

Verbindliches Format, vom Nutzer am 28.12.2026 freigegeben, seit 29.12.2026 mit Globus. **Vorlage für jede neue Folge: `ep-2026-12-29/`.** (Bewegte Figuren auch in `ep-2026-12-28-abend/`; ältere Szenen wie Café, Darts, Sofa, Balkon liegen in `ep-2026-12-28-dialog/`.)

## Moderatoren (`HOST` und `host()` in `engine.js`)
| | Klaus | Rafael |
|---|---|---|
| Platz | links | rechts |
| Aussehen | braunes Haar mit Seitenscheitel, dunkle Brille, Schnurrbart, blaue Augen | dunkles, zurückgekämmtes Haar, glatt rasiert (kein Bartschatten, Wunsch des Nutzers), braune Augen |
| Kleidung | dunkelblauer Anzug, weißes Hemd, blaue Krawatte | dunkelblauer Anzug, weißes Hemd, keine Krawatte |
| Tasse | weiß mit Logo „News für dich“ in Dunkelblau | blau mit Logo in Weiß (keine Buchstaben K/R mehr) |
| Platz der Tasse | vom Zuschauer aus links neben ihm, Henkel nach links | ebenso |
| Rolle | erzählt, trocken, schmunzelt | fragt nach, staunt, begeistert sich |
| ElevenLabs-Stimme | `ixLmwctSy5pm2K22a9tV` | `A4sNSe9rxi7b8dct5Llg` |

- Beide sind immer im Studio zu sehen, jeder hat seine eigene Tasse.
- Mimik pro Satz über die Tabelle `ACT` in `scenes.js`: Lächeln, Brauen, Stirnrunzeln, große Augen, Kopfdrehung. Auch wer zuhört, reagiert.
- Bei Toten und Verletzten kein Lächeln.
- Kopfhörer (`phones`) nur im Musikvideo.
- Referenz: `brand/auftakt.jpg` (Globus, Schriftzug, Datum), `studio.jpg`, `moderatoren.jpg`, `mimik.jpg`. (`musikvideo.jpg` zeigt Rafael noch mit altem Bartschatten.)

## Studio und Bild
- 1080 × 1920, 60 fps. Oben Videowand 1080 × 1320 mit gezeichneten Szenen und Karten, unten dunkelblaues Studio mit Holztisch, Papieren und Namen.
- `show: {formal: true, refined: true}` ist Pflicht, sonst erscheinen alte Gesichter.
- Kopfzeile: blauer Balken, „News für dich“, Datum, Punkte für die Themen. Schrift Inter.
- Farben: Blau `#1a5fc4`, Rot `#a3212c`, Grau `#2b3444`, Akzent `#4da3ff`, dunkle Kontur `#151d2c`.
- Personen in Szenen immer vollständig zeichnen, auch mit Hals. Liegende Figuren als aufrechte Frontansicht zeichnen und als Ganzes drehen (siehe `sleeper`), nicht den Kopf aufrecht an einen liegenden Körper setzen.
- **Figuren in Szenen bewegen sich immer ein bisschen, aber ruhig** (Wunsch des Nutzers): atmen, blinzeln, Gewicht verlagern macht `man()` selbst (`id` je Figur verschieden setzen), dazu eine passende Handlung: gehen (`walk`), graben, schreiben, streicheln. Bei ernsten Themen ernste Gesichter (`sad:1`), nie lächeln. Kleidung gehört immer zum Körper (in `man()` zeichnen, nicht darüberlegen), Figuren laufen ins Bild statt durchsichtig einzublenden.
- Größenverhältnisse wie in echt (kleiner Hund, normal großer Mensch). Kleines erst nah zeigen, dann die Kamera zurückziehen.
- Jede Szene muss sofort verständlich sein: Schilder auf Deutsch, keine leeren Tafeln, Zitate gleich vollständig zeigen.
- Ruhiges Bild: nichts blinkt, sanfte Übergänge, langsamer Zoom.
- TikTok verdeckt unten rund 370 px und rechts rund 120 px. Dort nichts Wichtiges.
- Karten: NASA Blue Marble (gemeinfrei), Grenzen Natural Earth, siehe `tools/mkgeo.js`.

## Sprache
- Modell `eleven_v4`, eine Aufnahme pro Sprecher, `generations_count: 1`. Aufruf nie zur Wiederholung doppelt senden, er kostet Guthaben.
- Echtes Gespräch statt Vorlesen: Rückfragen, kurze Reaktionen („Bitte was?“), direkte Ansprache mit „du“.
- Regie über Tags: `[serious] [concerned]` bei ernsten Themen, `[warmly] [upbeat]`, `[excited]`, `[mischievously]`, `[chuckles]`, `[surprised] [laughs]`.
- Tempo 1.04 bis 1.12 (`tempo` in `episode.json`), je nach Länge.

## Musik (`music.py`)
- Eigener Track: Slap House, a-Moll, 121 BPM, ein Takt = 1,983 s. Ganze Fassung `news-fuer-dich-track.mp3`, Musikvideo `news-fuer-dich-song.mp4`.
- Immer dieselbe Melodie, das ist die Erkennung des Kanals.
- `calm` bei ernsten Meldungen, `drop` beim ersten lockeren Thema, `break` und `gap` beim Erzählen vor der Pointe, `end` am Schluss.
  Mit `NEWS_BPM=122.85 python3 music.py …` lässt sich das Tempo leicht an die Folge anpassen.
  Pausen (`gap` in `episode.json`) so wählen, dass Themenwechsel auf Taktanfänge fallen.
- **Lautstärke: `"track": 0.1`**, das sind rund 21 dB unter der Sprache. Der Nutzer will sie hörbar, aber nicht zu laut.

## Inhalt
- **Höchstens 1 Minute, fertiges Video unter 60 Sekunden.** Posting täglich um 11 und um 18 Uhr.
- 3 bis 5 Themen: eine große Nachricht, etwas zu Geld oder Alltag, etwas zum Schmunzeln zuletzt. Nicht vor allem Verbrechen.
- **Auftakt:** Klaus sagt ganz kurz „News für dich!“ (rund 0,9 s, fertige Aufnahme `ep-2026-12-28-abend/klaus2.mp3`, Zeile `K0`, jedes Mal wiederverwenden). Dabei dreht sich der **Globus** auf der Videowand, darüber stehen groß „News für dich“ und in Rot das **Datum**; beide gleiten dann in die Kopfzeile (`brand` in `scenes.js`).
- **Globus** (Wunsch des Nutzers, Klaus und Rafael bleiben dabei Moderatoren im Studio): Er stoppt beim Land der ersten Nachricht, das Land leuchtet rot auf, die Kamera fährt ruhig heran. Beim Wechsel in ein anderes Land wieder kurz einsetzen. Clips in `<ep>/globus.json` (Land, Fokus, Stopp `tack`, Dauer), Bilder mit `node globus/render.mjs <ep>` (rund 4 Minuten, im Hintergrund), eingebaut über `VG` in `scenes.js`. Vorher einmal `npm ci` in `globus/`.
- **Klaus und Rafael streiten sich kurz über das Thema der Schlussfrage** (Wunsch des Nutzers): einer dafür, einer dagegen, je ein Argument, Karten JA und NEIN im Bild (`ask` in `ep-2026-12-28-abend`). Das Streitthema steht als letztes und führt direkt in die Frage. Nur bei Alltagsthemen, nie bei Toten oder Krieg.
- Schlussfrage breit und mit einem Wort beantwortbar, nicht aus der letzten Meldung gerissen. Danach nur der Hinweis: morgen wieder, immer um 11 und um 18 Uhr. Nicht nach Themenwünschen fragen.
- Nur belegte Fakten, möglichst zwei Quellen. Unbestätigtes klar zuschreiben („laut …“) und im Beitrag deutlich sagen, was noch nicht bestätigt ist. Laufende Lagen kurz vor Abgabe erneut prüfen.
- Am Ende Quellen, Stand mit Uhrzeit und „Szenen gezeichnet, Stimmen KI-generiert“.
- Mitliefern: Beschreibung mit 5 Hashtags, angepinnter Kommentar, Erinnerung an die KI-Kennzeichnung.

## Ablauf (aus `src/news`)
1. Themen über RSS suchen (tagesschau, n-tv, Spiegel, ZDFheute, Presseportal), Artikel mit `python3 -I tools/article.py <url>` lesen.
2. Skript schreiben. Wenn der Nutzer es zuerst sehen will, auf Freigabe warten.
3. Vorlage kopieren nach `ep-JJJJ-MM-TT/` (`img/` enthält `de.jpg` und `geo.js`; `kuba.jpg` liegt in `ep-2026-12-28/img`), Stimmen erzeugen, `klaus.mp3` und `rafael.mp3` speichern, Wortzeiten mit `tools/words.py`.
4. `episode.json` füllen (Zeilen, Schnitte in Sprechpausen, `track`), `scenes.js` anpassen: Szenen, `V` (Reihenfolge), `LAB` (Schilder), `ACT` (Mimik), Datum und Stand.
5. `python3 music.py ../../build/<ep>/track.wav calm:11 drop:6 break:3 gap:1 drop:9 end:1` (Takte an die Folge anpassen), dann `python3 assemble.py <ep>`.
6. Globus rendern (`node globus/render.mjs <ep>`), dann `tools/preview.sh <ep> 2 10 20 30` ansehen, dann `tools/finish.sh <ep>` im Hintergrund. `fin.jpg`, Lautheit (rund −14 LUFS) und Mitschrift prüfen.
7. `build/<ep>/out.mp4` ins Hauptverzeichnis kopieren, committen, pushen, schicken.

`tools/whisper.py` braucht `pip install faster-whisper`, der Rest Python mit numpy, ffmpeg und Playwright.

## Kurzformat „5 Schlagzeilen, ein Wort fehlt“ (20 bis 25 s)
Vorlage: `schlagzeilen-2026-12-30/`. Nur Schlagzeilen, kein Globus, kein Abschied; das Ende führt direkt zurück zum Anfang.
- Einstieg: „Fünf Schlagzeilen! Errätst du die letzte?“, die letzte Schlagzeile steht mit Lücke schon im Bild.
- Countdown 5 bis 1: zuerst ernste Themen ohne Lücke und ohne Witz, dann drei mit Lücke, die überraschendste zuletzt.
- Nach der Lücke etwa 0,6 s Denkzeit; Rafael löst auf, bei der letzten rät er falsch und Klaus löst auf. Jede Lücke wird im Video gelöst.
- Pro Schlagzeile ein Foto und höchstens drei Textzeilen plus Lücke. Unsicheres mit „wohl“, „rund“ oder Quelle.
- Keine erfundenen Schlagzeilen.
