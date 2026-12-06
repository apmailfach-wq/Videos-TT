# 📺 SERIE „POV: Du nimmst deinen Chef beim Wort“ – Chef & Kevin

> Verbindlich für **jede neue Folge** dieser Serie, auch in neuen Sitzungen.
> Ergänzt die GENERALDATEI.md; **bei Widerspruch gilt diese Datei** (Stimmen, Look, Technik der Serie).
> Referenz-Folge = `wir-sind-ein-team.mp4` (Quelle `src/team/`). Jede neue Folge sieht und klingt **genau so**.

## 1. Neue Folge anlegen
```bash
bash tools/neue_folge.sh <ordner> <videoname>      # kopiert src/team -> src/<ordner>
cd src/<ordner>
python3 fetch_elevenlabs.py && python3 build_audio.py && node render.js
node render.js stills 3.2 8.5 ...                   # Einzelbilder -> build/<ordner>/stills/
```
Anpassen: `script.py` (Zeilen), `elevenlabs.json` (URLs + Wort-Timings), `scene.js` (SHOTS, Posen,
Requisiten, Emojis, PUNCH-Wörter, ctaOverlay-Start), `build_audio.py` (SFX-Block).

## 2. Format & Dramaturgie
- Titel oben (3 Zeilen, rote Box): **„POV: DU NIMMST / DEINEN CHEF / BEIM WORT“** – in jeder Folge gleich.
- Chef sagt einen typischen Chef-Spruch („Wir sind eine Familie“, „Wir sind ein Team“ …),
  Kevin nimmt ihn **wörtlich** und eskaliert in 4–6 Gags, jeder stärker.
- Gags müssen **scharf** sein (Nutzer-Feedback): konkrete Gegenstände/Zahlen statt Allgemeines,
  Gegenüberstellungen („Ich nehm den Porsche – du kriegst mein Deutschlandticket“), Callbacks.
  Schwache/unlogische Gags raus (z. B. „Teamleiter-Beförderung“ wurde abgelehnt).
- **Fakten prüfen** (Preise etc., z. B. Deutschlandticket 2026 = 63 €, ab 01/2027 = 66,80 €).
- Echte Dinge **korrekt abbilden** (Porsche = gezeichneter 911, kein Rennwagen-Emoji).
- Pointe am besten als **Callback auf den Anfangssatz**, damit der Loop selbst die Pointe ist.
- **Передразнивание / Nachäffen** kommt gut an: Kevin äfft den Chef nach (dessen Satz mit übertriebener
  tiefer Stimme – Prompt-Tag `[mocking impression of his pompous boss, exaggerated deep booming voice]` –
  plus die Geste des Chefs, Emoji 🎭). Ideal kombiniert mit dem Callback am Ende.
- Ende: Reaktion des Chefs (stumm reicht) → CTA → nahtloser Loop zum ersten Frame.
- **Keine** „Teil 2 / Folge 2, 3, 4“-Hinweise im Video.
- Länge ca. 35–45 s.

## 3. Stimmen (ElevenLabs) – fest
| Figur | Stimme | voice_id |
|---|---|---|
| Chef | Willy Lübke – Rough & Bold | `U2swAVvmpE98PJAkPUMP` |
| Kevin | Ben | `aTTiK3YzK3dXETpuDE2h` |
- Modell **eleven_v4**, Flow `IRNMZrZSZEv9oK2LxJTs`, Standard 2 Takes, ersten nehmen. **Nie zum Retry
  neu generieren** (Credits). Prompt-Stil: ein kurzer Emotions-Tag vorne, z. B. `[calm, delighted] …`.
- Wort-Timings aus `creative_get_flow_run_status` übernehmen, Tag-Wörter `[...]` und „–“ entfernen.
- **Klang identisch halten:** `voicematch.py` gleicht jede Zeile per EQ an `voice_ref.json`
  (gemessen an der Familie-Folge) an. Läuft automatisch in `build_audio.py`. Nicht entfernen.
- **Sprechtempo fest:** `voicematch.TARGET_RATE = {chef: 3.45, mit: 3.40}` Silben/s (≈ 8 % schneller
  als die Familie-Folge, auf Wunsch des Nutzers). `fetch_elevenlabs.py` berechnet daraus pro Figur den
  atempo-Faktor (Tonhöhe bleibt) und skaliert die Wort-Timings mit. Wenn der Nutzer „zu langsam/schnell“
  sagt: nur TARGET_RATE ändern.
- **Ausnahme Familie-Fortsetzungen (z. B. `src/urlaub`):** Originaltempo des Familie-Videos (atempo 1.0),
  POV-Titel exakt wie im Familie-Video (84 px → 44 px, y 320 → 225), Emojis bei (850, 560), Chef wird bei Ärger deutlich rot.
- In der Untertitel-Textzeile (`script.py`) keine Regieanweisungen wie `*hust*` und keine „–“.

## 4. Figuren & Bild
- Chef: grauhaarig, weißes Hemd, Krawatte, Büro mit Bücherregal/Uhr/Skyline. Kevin: braune Haare,
  hellblaues Hemd, eigener heller Schreibtisch (Monitor, Post-its, orange Tasse).
- **Halbtotale am Schreibtisch** (`s = 1.3`, `ny = 1070`), wenige Nahaufnahmen, nichts am Rand abgeschnitten.
- **Kevin (und Chef) zeigen immer beide Hände** (`smoothArms` füllt fehlende Arme mit `restArm`).
- Viel Mimik: Augenbrauen, Augenlider, Pupillen, Grinsen, Erröten, Blässe, Squash & Stretch, Emojis
  oben rechts (x 850, y 470). Requisiten als Pointe (Ticket, Dienstplan, Aktenstapel …).
- Untertitel: wortweise mit Pop, aktives Wort gelb, PUNCH-Wörter 1.22× gelb, dunkle Box, y 1386,
  Sprecher-Pille CHEF (#FF8A5B) / KEVIN (#5EF0C8). Keine leere Box, bevor das erste Wort fällt.
- Safe Zone x 108–972, y 230–1536 (Kontaktbogen mit rotem Rahmen prüfen).

## 5. Ton
- Synthetische Büro-Muzak (C–Am–F–G, 104 bpm) geduckt unter Stimmen; SFX auf jede Aktion
  (Whoosh, Thud, Papier, Grillen bei peinlicher Stille, „Ding“, Sting); tanh-Limiter.

## 6. Ende & Auslieferung
- CTA: „💬 MARKIER DEINEN CHEF“ + roter „+ FOLGEN“-Button, dann Loop (Endbild = Anfangsbild, Diff ≈ 1).
- `<name>.mp4`, `<name>-cover.png`, `<name>-post.txt` (Caption mit Frage, 8–10 Hashtags,
  angepinnter Kommentar, 18–21 Uhr) → commit, push, Video senden, auf Deutsch berichten.
