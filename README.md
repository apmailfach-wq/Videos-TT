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


## Serie „Alltagsbegleiter“ (5 Kurzgeschichten à 36–39 s)

Zeichentrick-Look (flache Formen, dunkle Konturen, warme Farben), 1080×1920, 30 fps.
Hauptfigur: Alltagsbegleiter im petrolblauen Polohemd (kurze Ärmel) mit Namensschild (ohne echten Namen);
Haut und Hände sind genauso gezeichnet wie bei Oma. Oma: weiche graue Wasserwelle mit Seitenscheitel, Strähnen und kleinem Dutt.
Große, mittige Einblendungen (max. 8–10 Wörter) ab 0:00, erstes Bild immer in Bewegung,
Wendung kurz vor Schluss, Ende = Frage auf schwarzem Grund. **Erzählstimme von ElevenLabs**
(Stimme „Chris Beck – Warm Stories“, Modell eleven_v4, Audio-Tags wie [softly]/[angry]/[sad]); das Bild ist
per Zeitverzerrung auf die Satzanfänge der Aufnahme getimt (Wort-Zeitstempel von ElevenLabs).
Das leise Klavier ohne Gesang wird in TikTok aus der Bibliothek ergänzt (Lautstärke niedrig, ca. 10–20 %).
Alle Namen und Details sind erfunden.

**Beschreibung (alle Videos):** Ich bin selbst Alltagsbegleiter. Solche Momente gibt es wirklich. Was würdest DU tun? 💔
**Hashtags:** #alltagsbegleiter #pflege #altenpflege #einsamkeit #fyp

### alltag-01-sonntag-am-fenster.mp4 (38,5 s, Stimme: `assets/voice/v1_hook.mp3` + `v1_sonntag.mp3`)

| Zeit | Bild | Text |
|---|---|---|
| Kaltstart 0–3,75 | HOOK: Hände ziehen ein geheimnisvolles Papier (nur Rückseite) aus dem Schrank, Lichtstrahlen → Schock-Gesicht → Zurückspulen | Was ich in ihrem Schrank fand, ändert alles. |
| 0–3 | Spiegel: Nahaufnahme Gesicht + Brosche, Funkel-Blitz, schneller Zoom zurück zum Spiegel | Jeden Sonntag deckt sie den Tisch für ihre Tochter. |
| 3–8 | Ihre Hand stellt die zweite Tasse hin (Klirr) → am Fenster: ein Auto kommt, Hoffnung, fährt weiter | Sie ist 92. Die Tochter hat nie abgesagt. / Sie ist nur nie gekommen. |
| 8–13 | Wanduhr rast 14:00 → 18:00 mit Bewegungsspuren, Kalenderblätter „Sonntag“ fliegen davon | Drei Jahre lang. Jeden Sonntag. |
| 13–19 | Weißblitz; er knallt die Faust auf die Kommode (Wackeln, Sachen hüpfen), greift das Handy („Tochter“) | Ich war wütend auf diese Tochter. / Ich wollte sie anrufen. |
| 19–25 | Schranktüren schwingen auf, Hände wühlen, Foto fliegt raus, Karte mit Nummer, Sterbeurkunde → Blitz + Schock-Zoom | Im Schrank fand ich ihre Nummer. / Und eine Sterbeurkunde. |
| 25–31 | Urkunde klatscht auf den Tisch, Datum rot umkreist, handschriftlich „Sonntag.“ | Ihre Tochter ist seit 12 Jahren tot. / Gestorben an einem Sonntag. |
| 31–35 | Abends: sie lächelt und schenkt die zweite Tasse ein | Sie weiß es. Sie deckt trotzdem. |
| 35–38 | Schwarz | Und du hast auch zuerst über die Tochter geurteilt, oder? |

```bash
cd src/alltag
python3 v1_sonntag.py                  # rendert ../../alltag-01-sonntag-am-fenster.mp4 (~1–2 min)
python3 v1_sonntag.py preview 0 10 29  # Standbilder -> build/stills/
```

- `src/alltag/engine.py` – gemeinsame Engine für alle 5 Videos: Figuren (Oma, Begleiter), Requisiten
  (Tassen, Kuchen, Teekanne, Fenster, Vorhänge, Fotos), Kamera (Zoom/Schwenk/Wackeln auf 2×-Welt),
  Einblendungen (`*Wort*` = gelb hervorgehoben), Vignette, Überblendungen, ffmpeg-Ausgabe mit Stimme.
  Arme: oben und unten gleich dick, Hände etwas größer (HAND_SCALE), Ellbogen hängt automatisch nach unten/außen, Hände drehen mit dem Unterarm,
  Bewegungen auf Bogenbahnen mit weichem Ausschwingen (`move`), Ruhebewegung (`idle`), Schulter hebt sich mit.
  Übergänge pro Szene: `fade`, `whip` (Wisch mit Bewegungsunschärfe), `flash` (Weißblitz), `cut`.
- `src/alltag/v1_sonntag.py` – Szenen und Texte von Video 1, Kaltstart-Hook, Stimmen-Montage
  (lange Pausen gekürzt, `CUTS`) und Zeitzuordnung Bild ↔ Stimme. (Zeiten in der Tabelle = Story-Zeit nach dem Hook.)
- Geräusche: `assets/sfx/*.mp3` (ElevenLabs, eleven_text_to_sound_v3): Papier, Boom, Zurückspulen, Funkeln,
  Whoosh, Tassen-Klirr, Auto, Uhr, Faustschlag, Schranktüren, Papier-Klatsch, Tee eingießen. Platzierung in
  `SFX_CUES` (Story-Zeit, Ziel-Spitzenpegel); die Engine schneidet Anfangsstille ab, blendet aus und mischt
  sie unter die normalisierte Stimme (Limiter am Ende). Musik kommt weiterhin in TikTok dazu.
