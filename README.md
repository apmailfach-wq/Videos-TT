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

## stromausfall-video.mp4 („Was wäre, wenn…?“-Format)

**Thema:** „Was wäre, wenn eine Woche der Strom ausfällt – was kostet dich das?“
Länge ca. 44 s · 1080×1920 · 30 fps · Stimme edge-tts `de-DE-ConradNeural` (+10 %)

Oben ein großer Zähler **TAG 1 … TAG 7** (mit 7 Fortschrittsbalken), darunter zwei Anzeigen
**Gespart: Strom** (grün, steigt bis 22 €) und **Ausgegeben** (rot, springt bei jedem Kassen-Sound bis 240 €).
Feste Szene: Wohnung, die mit jedem Tag dunkler wird – Licht aus, Kühlschrank tropft (Pfütze wächst),
Kerzen, überquellender Müll, Pizzakartons stapeln sich; Strichmännchen in Türkis. Untertitel Wort für Wort,
Emoji-Sticker, Whoosh-/Kassen-Sounds, „@alltagklar“ unten, am Ende die Frage groß + „Beispielrechnung, Angaben ohne Gewähr“.

Beispielrechnung: Kerzen/Batterien 25 € · verdorbene Lebensmittel 60 € · Essen bestellen 35 € ·
Pizza Tag 4–5 50 € · Tiefkühltruhe/Waschsalon/Powerbank 70 € = 240 €; gesparter Strom ≈ 3,15 €/Tag ≈ 22 €.

```bash
cd src/stromausfall
python3 tts.py          # Sprechtext aus script.py -> build/stromausfall/ (Pausen zwischen Szenen gekürzt)
python3 render.py       # rendert ../../stromausfall-video.mp4
python3 render.py preview 6 12 30   # Standbilder
```

## gluehwein-rennen.mp4 (Rennen-Format, 39,9 s)

Glühwein-Rennen im Stil „Wanne vs. Dusche“: Max (80 kg) und Lisa (60 kg) stehen je in einem Glas, das sich mit
Glühwein füllt; Promille-Zähler, Uhr, Schwellen 0,5 ‰ / 1,1 ‰, Stempel „FAHRVERBOT!“ und „LAPPEN WEG!“,
Nacht-Zeitraffer (−0,1 ‰/h) und Community-Frage. Werte nach Widmark (16 g pro Becher), grobe Richtwerte.
Quelle: `src/gluehwein/` (`python3 tts.py && python3 render.py`, Vorschau: `python3 render.py preview 5 20 30`).

## weihnachtsmarkt.mp4 (Cartoon-Sketch, 37,9 s)

Format „Facharzt-Termin“: Kevin am Glühweinstand („Einen Glühwein noch – ich muss ja noch fahren!“),
Promille-Anzeige, Doppelt-Sehen, Lebkuchenherz statt Autoschlüssel, Polizeikontrolle (1,3 ‰, „Ja. Pro Stunde.“),
Stempel „LAPPEN WEG!“, Zeitraffer am Taxistand bis zum Schneemann an Silvester, Loop zurück zum Stand.
Stimmen: ElevenLabs eleven_v4 (Synchro Sam, DeMandy, Ken Guru, Reinhardt Ego), 1 Take je Satz → `assets/weihnachtsmarkt/voice/`.
Quelle: `src/weihnachtsmarkt/render.py` (nutzt `src/zeit/cartoon.py`); Cover `weihnachtsmarkt-cover.png`, Post `weihnachtsmarkt-post.txt`.

## kartoffelsalat.mp4 (Cartoon-Sketch, 29,6 s)

„Kartoffelsalat-Krieg“: Heiligabend, Oma (MAYO) und Tante (ESSIG & ÖL) knallen ihre Schüsseln auf den Tisch,
Kevin in der Mitte („Oh nein… nicht schon wieder.“). RUNDE 38, Schüsseln rücken vor, Blitze zwischen den Frauen,
„KEVIN! Entscheide dich!“ – „Ich… hab Nudelsalat mitgebracht.“ – „RAUS.“ Draußen im Schnee isst Kevin glücklich
seinen Nudelsalat, drinnen geht der Streit weiter. Frage-Karte: TEAM MAYO oder TEAM ESSIG?
Stimmen: ElevenLabs eleven_v4 (Synchro Sam, Elinor – The Gruff Aunt, DeMandy), 1 Take je Satz → `assets/kartoffelsalat/voice/`.
Quelle: `src/kartoffelsalat/render.py`; Cover `kartoffelsalat-cover.png`, Post `kartoffelsalat-post.txt`,
Safe-Check `kartoffelsalat-safecheck.png`.

## Familien-Serie (Oma vs. Tante, Kevin in der Mitte)

Gemeinsamer Baukasten: `src/familie/fam.py` (nutzt Figuren, Raum und Effekte aus Folge 1 `src/kartoffelsalat/render.py`).
Das „RAUS.“ von Oma/Tante ist der Running Gag und wird aus Folge 1 wiederverwendet.

- **Folge 2 – `raclette.mp4` (27,2 s):** Silvester, Raclette vs. Fondue, RUNDE 39, Sicherung fliegt raus (nur noch Augen
  im Dunkeln, *schmatz*), Licht an: Kevin mit Döner. Draußen Feuerwerk. Quelle `src/raclette/render.py`,
  Stimmen `assets/raclette/voice/`, Cover/Post/Safe-Check `raclette-*`.
- **Folge 3 – `bescherung.mp4` (26,2 s):** Heiligabend 17:59, Bescherung vor oder nach dem Essen, die Gans friert ein
  (68 °C → 4 °C), Kevin verschwindet, Papier reißt, alles ausgepackt – Oma bekommt Essig & Öl. Draußen packt Kevin
  Nudelsalat aus. Quelle `src/bescherung/render.py`, Stimmen `assets/bescherung/voice/`, Cover/Post/Safe-Check `bescherung-*`.
- **Folge 4 – `wandergeschenk.mp4` (v2, 40,0 s):** Bescherung, Kevin schenkt der Tante einen hässlichen Porzellan-Engel –
  „DEN hab ICH dir letztes Jahr geschenkt!“ Kevin erstarrt, wird knallrot (Dampf aus den Ohren, Peinlich-o-Meter auf MAX),
  Gedankenblase „Gestern Abend…“: Engel aus der Schublade, in Zeitung gewickelt – „Äh… weil… weil er dir SO gut gefallen
  hat?“ Oma dreht ihn um: „KARSTADT 1987“. Sepia-Rückblende 1987 → 2024 (Röhren-TV, 12,95 DM → 6,62 €, Handyfoto),
  Onkel Ralf, „RAUS.“, Ralf packt sofort wieder ein: „Für Oma ❤“. Heiligabend 2026: „Ach, wie schön… so einen wollte ich
  schon immer!“ – der Engel zwinkert. Zusätzlich für einen TikTok-Sound: `wandergeschenk-ohne-musik.mp4`
  (Stimmen + Geräusche) und `wandergeschenk-nur-stimmen.mp4` (nur Stimmen).
  Quelle `src/wandergeschenk/render.py`, Stimmen `assets/wandergeschenk/voice/`, Cover/Post/Safe-Check `wandergeschenk-*`.

## heiligabend-rennen.mp4 (Alltagsklar) – v2 „Antworten oder trinken“

**POV: Peinliche Frage beantworten … oder einen Schluck trinken!** · Cartoon-Sketch, ca. 39 s, 1080×1920
Stimmen: ElevenLabs eleven_v4 – Kevin (Synchro Sam), Tante Doris (DeMandy), Onkel Ralf (Ken Guru), Oma (Elinor)

| Zeit | Inhalt |
|---|---|
| 0–2 s | Hook: 23:30, alle betrunken, Kevin schläft im Kartoffelsalat – „Nur Oma ist nüchtern. WARUM?“ (Oma 0,0 ‰) |
| 2–10 s | Rückspulen „18:00 · 5 Stunden vorher“. Tante: „Immer noch keine Freundin?“ → Kevin trinkt (Bedenkzeit 0,0 s). Ralf: „Was verdienste so?“ → Schluck → „So wenig?!“ |
| 10–19 s | „Kevin fragt zurück!“: „Tante Doris… wie alt bist du WIRKLICH?“ → Tante kippt das Glas. „Onkel Ralf… sind das deine echten Haare?“ → Ralf trinkt, Toupet fällt in den Becher |
| 19–29 s | Tante: „Oma, und du? Wer war dein erster Freund?“ – Oma antwortet: „Euer Opa. … und sein Bruder. Und der Postbote. Und der halbe Kegelclub.“ → alle trinken, TAXI BESTELLEN! |
| 29–36 s | Oma: „Ich hab nix zu verbergen.“ – Krone, SIEGERIN. „So, Kevin… hast du eigentlich ’ne Freundin?“ → Kevin landet im Kartoffelsalat (Loop zum Hook) |
| 36–39 s | Frage-Karte „Und du? ANTWORTEN oder TRINKEN“ |

```bash
cd src/heiligabend
SAFE=1 python3 render.py preview 1 18 37   # Standbilder -> build/heiligabend/stills/
python3 render.py                         # -> ../../heiligabend-rennen.mp4 (+ -ohne-musik, -nur-stimmen)
python3 ../../tools/safe_check.py ../../heiligabend-rennen.mp4
```
