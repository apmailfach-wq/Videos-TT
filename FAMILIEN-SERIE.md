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
4. `baum.mp4` – Echter Baum vs. Plastikbaum (24,4 s). Omas Tanne verliert alle Nadeln bei „seit 1994!“, Kevin:
   „Lichterkette um den Wäscheständer“ → beide: „Dann bist DU dieses Jahr der Baum.“ (statt „RAUS.“) → Kevin als
   Weihnachtsbaum, die zwei trinken Glühwein. Quelle `src/baum/render.py`, Stimmen `assets/baum/voice/`.
   Kevin hier mit natürlicher Frisur `hair_style='kevin_natural'` (Wunsch des Nutzers, in `src/zeit/cartoon.py`).
   (Nutzer: Idee okay, Umsetzung „nicht wirklich lustig“ → neue Geschichte, Folge 5.)
5. `schief.mp4` – „Steht schief.“ (38,4 s, v2). Oma im Sessel mit leicht schiefem Kopf sagt immer nur „Schief.“ –
   Baum im Netz → Netz auf, Baum explodiert → Links-Rechts-Krieg im Zeitraffer (großes Zifferblatt 18:00→23:50 mit „+1 STUNDE“,
   Adventskerzen brennen runter, Mond wandert, Kugeln fliegen ab – eine trifft Kevin „PLING!“ –, Oma schläft ein und
   sagt im Schlaf weiter „Links.“, Baum wird bei jedem Schnitt kleiner; Bart entfernt, war zu übertrieben) → 30-cm-Bäumchen → Tante: „Mama. Dein KOPF ist schief.“ → Wasserwaage: kerzengerade →
   „…Ach. Dann war er ja vorhin gerade.“ → Stern fällt Kevin auf den Kopf → Kevin taumelt, Oma: „Kevin. DU stehst schief.“ → Kevin kippt
   um wie ein gefällter Baum, RUMMS. Karte: „Wer sagt bei euch immer: STEHT
   SCHIEF? Markier ihn!“ – v3: Hook „JEDES JAHR DASSELBE – Baum aufstellen mit Oma“, Endkarte „Wer hatte recht? LINKS oder RECHTS – Schreib's in die Kommentare!“ (Ein-Wort-Kommentare, Streit), Markieren in der Caption. Quelle `src/schief/render.py`, Stimmen `assets/schief/voice/`.

## Nächste Idee (vorgeschlagen, noch NICHT freigegeben)
**„Das Wandergeschenk“**: Kevin schenkt der Tante einen hässlichen Porzellan-Engel – „DEN hab ICH dir letztes Jahr
geschenkt!“ – „Weil er dir so gut gefallen hat!“ – Oma dreht ihn um: Preisschild „Karstadt 1987“, „Das ist MEIN Engel!“ –
Tante: „…ich hab ihn auch nur weitergeschenkt.“ – Rückblende mit Jahres-Stempeln 1987→2025, Engel wird immer kaputter –
alle drei nicken und packen ihn gemeinsam für „Onkel Ralf“ ein. Frage: „Weiterverschenken: OKAY oder NO-GO?“
Alternativen: „Oma: Iss doch noch was!“ (Tupperdosen-Turm), „Familienfragen-Bingo“.
