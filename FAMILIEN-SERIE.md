# Familien-Serie – Übergabe für neue Sitzungen

Kurz-Briefing, damit eine neue Claude-Sitzung sofort im gleichen Format weitermachen kann,
ohne den alten Chat. Zuerst `CLAUDE.md` (Regeln, Freigabe-Pflicht, Safe Zone) lesen, dann diese Datei.

## Format (bewährt)
- Cartoon-Sketch 9:16, **25–30 s**, pycairo-Renderer, 15 fps gezeichnet / 30 fps Ausgabe.
- Aufbau: Hook-Pille oben („Heiligabend in Deutschland:“) → Streit → Eskalation (Blitz zwischen den Frauen,
  Kevin duckt sich) → überraschende Pointe → „RAUS.“ → Kevin draußen im Schnee → **Frage-Karte „Und bei dir? A oder B“**.
- Untertitel wortweise, Sprecherfarben: Kevin orange, Oma lila, Tante grün, beide rot.
- Jede Folge muss **ohne die anderen Folgen** verständlich sein (Lehre aus Folge 3: Insider-Gags zünden nicht).
- Lehre aus den Analytics (Glühwein-Video): keine ruhigen Stellen, Frage am Ende für Kommentare.
- Nutzerwunsch (Folge 4): Kevins Mimik/Peinlichkeit ausspielen (Erstarren, Rotwerden, Peinlich-o-Meter), bis 40 s erlaubt.
  Helfer dafür in `src/wandergeschenk/render.py`: `kevin_fig` (blush/steam/sweat), `meter`, `thought_bubble`.

## Figuren
| Figur | Aussehen | ElevenLabs-Stimme (voice_id) |
|---|---|---|
| Kevin (Mitte) | orange Hoodie, braune Stachelhaare | Synchro Sam – `JTpoNHy6INFLV7b5DDwt` |
| Oma (links) | graue Haare mit Dutt, Brille, lila Strickjacke | Elinor – The Gruff Aunt – `gDQfVolj9RbmXgumLcOq` |
| Tante (rechts, sächsisch) | rote Locken, grünes Hemd | DeMandy – `4FAKwoQRvqLfJJP6W6Qp` |

Weitere Stimmen aus früheren Videos: Ken Guru (Berliner) `5EcxTZHtqo5UN5rtJQ98`, Reinhardt Ego `xTKpeAf5MDgnOmAFEywI`.
ElevenLabs: Modell `eleven_v4`, `generations_count=1`, nie zum Retry wiederholen. „RAUS.“ von Oma/Tante liegt fertig in
`assets/kartoffelsalat/voice/o4.mp3` / `r4.mp3` und wird wiederverwendet (kostenlos).

## Code
- `src/familie/fam.py` – Baukasten: Figuren (`oma`, `tante`, `kevin`), Wohnzimmer (`room_back`, `table_front`),
  Blitz (`bolt`), Fenster/Hausfassade, Schnee, Feuerwerk, Hook-Pille, Runden-Karte, Frage-Karte, Untertitel,
  Audio-Helfer (Jingle, Kriegstrommeln, Thud, Glocke, Zap, Wind, Papierreißen) und Render-Loop `run()`.
- Neue Folge = Kopie von `src/raclette/render.py` oder `src/bescherung/render.py` als Vorlage:
  Timeline-Konstanten, `VOICES`, `SUB_LINES`, `fam.setup(name, VOICES, SUB_LINES)`, eigene Shots, `post`, `build_audio`,
  am Ende `fam.run(SHOTS, post, build_audio, END)`. Stimmen nach `assets/<name>/voice/`.
- Vorschau: `SAFE=1 python3 render.py preview 1 5 9` → `build/<name>/stills/`. Rendern: `python3 render.py`
  (~2 min) → `<name>.mp4`. Danach `python3 tools/safe_check.py <name>.mp4`, Cover + Post-Text, README, commit.

## Folgen bisher
1. `kartoffelsalat.mp4` – Mayo vs. Essig & Öl, Pointe Nudelsalat. (gut)
2. `raclette.mp4` – Raclette vs. Fondue, Stromausfall, Kevin mit Döner. (Nutzer: nicht stark genug)
3. `bescherung.mp4` – Bescherung vor/nach dem Essen. (Nutzer: Pointe „Essig und Öl“ ohne Folge 1 unverständlich)

4. `wandergeschenk.mp4` – Das Wandergeschenk, v2 40 s (Porzellan-Engel seit 1987, Kevin peinlich berührt mit
   Peinlich-o-Meter + Gedankenblase, Rückblende, Onkel Ralf, Loop: Oma bekommt ihren Engel zurück). Dazu
   `wandergeschenk-ohne-musik.mp4` (Stimmen + Geräusche) und `wandergeschenk-nur-stimmen.mp4` für einen TikTok-Sound. Szenario: `ideen/wandergeschenk-szenario.md`.

5. `heiligabend-rennen.mp4` – v2 „Antworten oder trinken“ (Alltagsklar), ~39 s. Regel: peinliche Frage beantworten oder
   einen Schluck trinken. Hook „Nur Oma ist nüchtern. WARUM?“ → Rückblende; Kevin trinkt, fragt zurück (Alter, echte
   Haare – Toupet fällt), Oma beantwortet alles („Euer Opa… und der halbe Kegelclub“), alle trinken, Oma SIEGERIN,
   „Kevin, hast du eigentlich ’ne Freundin?“ → Kevin im Kartoffelsalat (Loop). 4 Promille-Zähler (Oma, Ralf, Kevin,
   Tante). Neue Figur Onkel Ralf (Glatze + Toupet, Stimme Ken Guru). Code: `src/heiligabend/render.py`.

## Nächste Ideen (noch NICHT freigegeben)
„Oma: Iss doch noch was!“ (Tupperdosen-Turm), „Familienfragen-Bingo“.

## Tipp: Fassung ohne Musik
`src/wandergeschenk/render.py` schreibt nach dem Rendern automatisch zwei Zusatzfassungen: ohne Musik und nur Stimmen
(`build_audio(..., music=False, sfx=False)` + ffmpeg-Remux, Video wird nicht neu gerendert;
`python3 render.py extras` macht nur diese). Für neue Folgen übernehmen.
