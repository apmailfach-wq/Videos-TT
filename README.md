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

## fullprice-silvester.mp4 („Full Price – Silvester-Edition“)

Kurzformat (ca. 37 s) zum TikTok-Trend „He wanna pay full price“. Drei Leute denken, Silvester wird billig:
für jeden druckt ein Kassenbon, „ERWARTET 0,00 €“ wird durchgestrichen und der echte Preis gestempelt.
Am Ende kommt eine Markier-Aufforderung. **Ohne Musik**: Der Trend-Sound wird in der TikTok-App hinzugefügt
(Originalton 100 %, Sound ca. 10–20 %).

| Fall | Erwartet | Realität |
|---|---|---|
| Kevin böllert am 28.12. | „kostet doch nix“ | Bußgeld bis 10.000 € (§ 23 Abs. 2 1. SprengV, § 41 SprengG) |
| Dennis: Polen-Böller ohne dt. Zulassung | „Schnäppchen“ | Straftat, bis 3 Jahre Haft (§ 40 SprengG) |
| Marco schießt Rakete auf Kumpel | „war doch nur Spaß“ | gef. Körperverletzung, 6 Mon.–10 Jahre (§ 224 StGB) |

Stimme: ElevenLabs „Fiete Waterkant“ (eleven_v4), je Folge ein Take in `src/fullprice/voice_raw*.mp3`.

### Teil 2: fullprice-weihnachtsmarkt.mp4 (ca. 40 s)

| Fall | Erwartet | Realität |
|---|---|---|
| Tobi fährt mit 0,6 ‰ Auto | „Glühwein zählt nicht“ | 500 €, 2 Punkte, 1 Monat Fahrverbot (§ 24a StVG) |
| Jonas fährt mit 1,2 ‰ E-Scooter | „ist doch kein Auto“ | Straftat, Führerschein weg (§ 316, § 69 StGB, Regelfall) |
| Lisa will einen mangelfreien Pulli umtauschen | „die MÜSSEN das“ | Kein Anspruch, Umtausch im Laden nur Kulanz |

Alle Folgen sind in `src/fullprice/episodes.py` konfiguriert (Texte, Fälle, Stimmdatei); Auswahl mit `EP=<name>`:

```bash
cd src/fullprice
EP=silvester python3 build_audio.py          # Pausen kürzen, Tempo ×1,12, SFX, Timings -> build/fullprice/<EP>/
EP=silvester python3 render.py               # -> ../../fullprice-silvester.mp4
EP=weihnachtsmarkt python3 build_audio.py && EP=weihnachtsmarkt python3 render.py
EP=silvester python3 render.py preview 5 20  # Standbilder
```
Neue Folge: ElevenLabs-Take als `voice_raw_<name>.mp3` ablegen, Eintrag in `episodes.py` anlegen;
`build_audio.py` meldet die erkannten Sprechabschnitte, falls sie nicht zu `PHRASES` passen.
Ohne Gewähr, keine Rechtsberatung; lokale Böllerverbote können zusätzlich gelten.

## huss-weihnachtsmarkt.mp4 (Huss-Huss-Trend, ohne Gesicht)

Ca. 17 s, **stumm** (Trend-Sound kommt in der TikTok-App drauf, 100 %). Story in 4 Szenen:

| Zeit | Szene |
|---|---|
| 0–2,5 s | Verschneite Stadt, alle stehen mit dem Auto im Stau vor dem Weihnachtsmarkt („Nur 2 Glühwein!“). Text: „In dieser Stadt fahren alle mit dem Auto zum Weihnachtsmarkt … außer mir.“ |
| **2,5 s = HUSS!** (Sound ohne Zuschneiden) | Harter Schnitt in den Nachtbus N7: Sonnenbrille, Glühwein-Prost, Ticket 2,90 € |
| 7,5–13 s | „Währenddessen bei den anderen“: Polizeikontrolle, Alkotest 0,6 ‰, Stempel 500 € + 2 Punkte + 1 Monat Fahrverbot, der Nachtbus fährt winkend vorbei |
| 13–17 s | „Rechne selbst“: Nachtbus 2,90 € vs. Auto 500 € + Fahrverbot, „Mehr in TEIL 2 → Profil“ |

Gezeichnet in doppelter Auflösung (Kantenglättung), mit Leuchteffekten und Schnee. Beim HUSS: 0,4 s weißer Blitz + Comic-Stern „HUSS!“.
`cd src/fullprice && python3 huss.py` (Pointe verschieben: `HUSS_AT=3 HUSS_OUT=huss-version-3.mp4 python3 huss.py`; Standbilder: `python3 huss.py preview 1 6 12`).

## „Die 1 %.“-Serie (3 × 45 s): die-1-prozent-1-weihnachtsmarkt.mp4 · die-1-prozent-2-silvester.mp4 · die-1-prozent-3-geschenke.mp4

Format nach dem Vorbild der „Mentality.“-Strichmännchen-Videos (nur das Rezept übernommen, alles selbst gezeichnet):
schwarzer Minimal-Look, oben **„DIE MEISTEN“** (graue Figur), unten **„DIE 1 %.“** (goldene, leuchtende Figur).
**Dunkelvioletter Verlaufshintergrund** (eigener Look, `bg_image()` in `mentality.py`). Idee: Viele kennen die Regel, aber nur wenige halten sich dran. Hook: „Gleicher Weihnachtsmarkt. Nur 1 % macht's richtig.“ –
Endkarte: „Nicht Glück. Die 1 %.“ (vorher „Mentalität.“ / „Wer's weiß.“).
Gleiche Situation, zwei Entscheidungen. Grau bekommt den roten Rechtsfolgen-Stempel, Gold die goldene Belohnung.
Aufbau: Hook 3 s, 4 Szenen à 9,5 s, Endkarte 4 s. **Keine Stimme**: Musik kommt in der TikTok-App dazu,
der Originalton enthält nur Soundeffekte (Whoosh, Stempel, Glocke).

| Video | Szenen |
|---|---|
| 1 Weihnachtsmarkt | Heimweg (0,6 ‰ = 500 €, 2 Punkte, 1 Monat) · E-Scooter (1,2 ‰ = Straftat) · Parken in der Feuerwehrzufahrt (Abschleppen) · Restalkohol am Morgen |
| 2 Silvester | Böllern vor dem 31.12. (bis 10.000 €) · Polen-Böller ohne Zulassung (bis 3 J.) · Rakete auf Menschen (§ 224 StGB) · F2-Böller an Kinder (erst ab 18) |
| 3 Geschenke | Umtausch ohne Mangel (kein Anspruch) vs. Online-Widerruf · verlorenes Paket (§ 475 BGB) · alter Gutschein (§ 195 BGB) · Chef auf der Weihnachtsfeier gepostet (§ 22 KUG) |

```bash
cd src/mentality
VID=1 python3 mentality.py          # 1, 2 oder 3
VID=2 python3 mentality.py preview 5 12 20
```
Keine Rechtsberatung, Werte für Ersttäter, lokale Regeln können abweichen.

## „URTEIL MAL.“-Serie (Ratespiel, je ca. 64 s): urteil-mal-teil1.mp4 · urteil-mal-teil2.mp4 · urteil-mal-teil3.mp4

Eigenes Format, kombiniert aus allen bisherigen Videos: Split-Screen A (oben) vs. B (unten) wie bei „Mentalität.“,
fast gleiche Handlung mit einem kleinen Unterschied → Freeze + 3-2-1-Countdown („Wer wird bestraft? A · B · BEIDE“,
Tipp in die Kommentare) → Richterhammer mit Comic-Knall (Huss-Effekt) → die Verlierer-Seite wird rot und bekommt einen
**großen Strafzettel** (Full-Price-Kassenbon), die andere wird gold → Erklärung in 2 Zeilen.
Endkarte: Auflösung aller Fälle + Rangliste (Richter / Anwalt / Schöffe / Angeklagter) → Punktzahl kommentieren.
Dunkelvioletter Look wie „Die 1 %.“, große Polizei, Fallnummer im Untertitel. Über 1 Minute lang. Echtes Partikel-Feuerwerk (`firework()` in `src/mentality/mentality.py`).

**Teil 1 – Weihnachten / Silvester**

| Fall | A | B | Urteil |
|---|---|---|---|
| Die Rakete (31.12., 23:59) | neben der Kirche | freies Feld | **A**: 1. SprengV § 23 Abs. 1 |
| Der Heimweg | Auto, 0,4 ‰ | Fahrrad, 1,7 ‰ | **B**: § 316 StGB (Rad ab 1,6 ‰); A kein Bußgeld* |
| Der Weihnachtsbaum | ein paar Zweige | ganze Tanne | **B**: Diebstahl § 242 StGB; Zweige ok (§ 39 BNatSchG) |
| Das Geschenk (Neffe, 14) | Böller (F2) | Wunderkerzen (F1) | **A**: F2 erst ab 18 |

**Teil 2 – Winter**

| Fall | A | B | Urteil |
|---|---|---|---|
| Die Reifen | Sommerreifen bei Schnee | Allwetter mit Schneeflocke | **A**: 60 € + 1 Punkt (§ 2 Abs. 3a StVO) |
| Das Eisauto | nur Guckloch | Motor läuft beim Kratzen | **BEIDE**: 10 € (§ 23 StVO) / 80 € (§ 30 StVO) |
| Die Trennung | will die PS5 zurück | will den Verlobungsring zurück | **B** kriegt's zurück (§ 1301 BGB); A nicht (§ 516 BGB) |
| Die Party (0:30 Uhr) | an Silvester | am 2. Januar | **B**: Ruhestörung, bis 5.000 € (§ 117 OWiG) |

**Teil 3 – Winter-Alltag** (`urteil-mal-teil3.mp4`)

| Fall | A | B | Urteil |
|---|---|---|---|
| Der Gehweg (Glatteis, Passant stürzt) | 9 Uhr nicht geräumt | 5:30 Uhr noch nicht geräumt | **A** haftet (§ 823 BGB); Räumpflicht meist erst ab 7 Uhr |
| Die Ampel (Handy bei Rot) | Motor läuft | Start-Stopp, Motor aus | **BEIDE**: 100 € + 1 Punkt (§ 23 StVO) |
| Der Arbeitsweg (Glatteis) | direkter Weg | Umweg zum Bäcker | **A** versichert, B nicht (§ 8 SGB VII) |
| Die Krankmeldung (Grippe) | Spaziergang + Apotheke | Party um 3 Uhr + Story | **B**: Abmahnung droht |

```bash
cd src/urteil
EP=1 python3 urteil_mal.py          # -> urteil-mal-teil1.mp4
EP=2 python3 urteil_mal.py          # -> urteil-mal-teil2.mp4
EP=3 python3 urteil_mal.py          # -> urteil-mal-teil3.mp4
EP=1 python3 urteil_mal.py preview 6 13 20
```
Keine Stimme, nur Soundeffekte (Ticken, Hammer, Papier, Kasse, Glocke). Keine Rechtsberatung.

## covers/ – Titelbilder (1080 × 1920 PNG)

Eigene Cover für alle 5 Serien-Videos, wichtige Inhalte im mittleren 3:4-Bereich (Profilraster schneidet oben/unten ab):
`cover-die-1-prozent-1/2/3-*.png` (violett, Schlagzeile + Szene + roter Stempel) und
`cover-urteil-mal-teil1/2.png` (schwarz, „Wer wird bestraft? / Wer muss zahlen?“ + A · B · BEIDE?).
Neu erzeugen: `cd src/covers && python3 covers.py`.

## urteil-mal-polizei-teil1.mp4 („URTEIL MAL. · Polizei-Kontrolle“, ca. 51 s, 3 Fälle)

Gleiches Ratespiel-Format, neu mit vierter Antwort **„KEINER“** (`EP=4 python3 src/urteil/urteil_mal.py`).

| Fall | A | B | Urteil |
|---|---|---|---|
| Der Name | nennt nur Name & Adresse | verweigert alles | **B**: Bußgeld bis 1.000 € (§ 111 OWiG) |
| Das Pusten | pustet | lehnt freundlich ab | **KEINER**: Vortest freiwillig (bei Verdacht Blutprobe möglich) |
| Das Handy | verrät die PIN | verweigert die PIN | **KEINER**: PIN muss man nicht nennen (Fingerabdruck u. U. erzwingbar) |

Cover: `covers/cover-urteil-mal-polizei-teil1.png`.

### Mit Stimme: urteil-mal-polizei-teil1-stimme.mp4 (ca. 69 s)

Gleiche Folge mit ElevenLabs-Sprecher „Fiete“ (eleven_v4, 9 Clips in `src/urteil/voice_polizei1/`, die Countdown-Frage
wird für alle 3 Fälle wiederverwendet). Das Timing ist an die Stimme angepasst (Hook 5,9 s, Fall 18,6 s);
Stimme + Soundeffekte werden in `build_voice_mix()` gemischt. Erzeugen: `cd src/urteil && EP=5 python3 urteil_mal.py`.

## chef-chat-job-teil1.mp4 („Dein Chef schreibt DAS?“ – Chat-Story, ca. 42 s)

Neues Format: Handy mit Chat vom „Chef“ (Tipp-Punkte, Nachrichten mit Ping), dann „Legal oder nicht? JA / NEIN“,
großer Stempel über dem Handy und Erklärung. Hook (ab dem ersten Bild): rotes „STOPP!“ mit Alarm-Ton, „Schreibt dein Chef dir DAS?“, vibrierende Benachrichtigung
„Du bist gekündigt.“, dann „3 von 4 sind ILLEGAL. Weißt du, welche?“. Ende: Auflösung, „Wie viele hattest du richtig?
Schreib's in die Kommentare!“, „Schick das deinem Kollegen.“, „Die anderen Videos folgen.“ Keine Stimme, nur Soundeffekte.

| # | Chef schreibt | Urteil |
|---|---|---|
| 1 | Kündigung per WhatsApp | **UNWIRKSAM** (§ 623 BGB, Schriftform) |
| 2 | „Ruf SOFORT zurück!“ im Urlaub | **MUSST DU NICHT** |
| 3 | Krankschreibung ab dem 1. Tag | **DARF ER** (§ 5 EFZG) |
| 4 | „Dein Resturlaub verfällt“ nach Kündigung | **FALSCH** (§ 7 Abs. 4 BUrlG) |

`cd src/chat && python3 chef_chat.py` (Standbilder: `python3 chef_chat.py preview 2 7 10`).
