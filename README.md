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

## der-mann-der-die-zeit-anhalten-konnte.mp4 (Cartoon-Pilot #1)

**Format:** eigener 2D-Cartoon für Erwachsene, 1080×1920, 30 fps, 29,9 s, keine eingebrannten Untertitel
(separat: `der-mann-der-die-zeit-anhalten-konnte.srt`).
**Markenzeichen:** steht die Zeit still, wird die Welt blau-grau – nur wer die Zeit kontrolliert, bleibt farbig.
Der „Zeit-Ring“ (Schockwelle mit Uhr-Strichen) markiert jeden Stillstand.

| Zeit | Szene |
|---|---|
| 0–2,9 s | Hook: „ICH KANN DIE ZEIT ANHALTEN!“ → Zeit-Ring, Straße friert ein (Taube, Niesen, Hund in der Luft) |
| 2,9–9,5 s | Kevin klaut Pommes und Kaffee: „Ab heute gelten MEINE Regeln!“ |
| 9,5–14 s | Whip-Pan in den Supermarkt, Wagen füllt sich: „Das ist ja besser als Lotto!“ |
| 14–20,7 s | *Räuspern* – „Sie haben noch zehn Sekunden.“ Ticken, Schweiß, Blick nach unten: ein winziger Opa vom **ZEITAMT** |
| 20,7–25,4 s | „Ihre Zeit ist abgelaufen. Ab jetzt stehen SIE still.“ – Sanduhr dreht sich, Kevin wird grau |
| 25,4–29,9 s | Opa tätschelt den versteinerten Kevin, schiebt den Wagen weg: „Immer diese Anfänger.“ |

Stimmen: ElevenLabs `eleven_v4` – Kevin „Synchro Sam“, Opa „Reinhardt Ego – Old & Raucous“. SFX teils ElevenLabs, Musik/Pops/Scratch per Code.

```bash
cd src/zeit
python3 render.py                    # rendert ../../der-mann-der-die-zeit-anhalten-konnte.mp4 (inkl. Tonmischung)
python3 render.py preview 2.4 25.4   # Standbilder -> build/zeit/stills/
```
- `src/zeit/cartoon.py` – Zeichen-Kit (Figuren mit Posen/Mimik, Requisiten), pycairo
- `src/zeit/render.py` – Welten, Shots, Kamera, Freeze-Grading, Post
- `src/zeit/timeline.py` – Timing aller Beats, Lip-Sync aus Lautstärke, Tonmischung, SRT
- `assets/zeit/` – Sprach-Takes (je 2 Varianten, `_a`/`_b`) und SFX


## Sketch: Facharzt-Termin (15 s)

`facharzt-termin.mp4` – Kevin kommt mit einem Pfeil im Kopf in die Praxis („Ist ein Notfall.“),
nächster freier Termin: OKTOBER 2031, Zeitraffer im Wartezimmer bis zum Skelett,
„Herr Müller? Der Doktor ist jetzt im Urlaub.“ – Kiefer fällt ab, nächster Patient mit Axt (Loop).

- Render: `cd src/termin && python3 render.py` (Stills: `python3 render.py preview 3 7.5`)
- Stimmen: ElevenLabs `eleven_v4` – Rezeption „DeMandy – Saxonian plain, no-nonsense“, Kevin „Synchro Sam“
- Cover: `facharzt-termin-cover.png`, Caption & Hashtags: `facharzt-termin-post.txt`

## Sketch: Wohnungsbesichtigung (≈ 44 s)

`wohnungssuche.mp4` – Treppenhaus: Schlange vor der Tür (Camper mit Zelt „TAG 14“, ganz hinten ein Skelett mit „Bewerbung 2019“,
Nachbar: „PSST! RUHEZEIT!“, Hausordnung „Lachen nur mit Genehmigung“), Zettel
„BESICHTIGUNG 3-ZIMMER-WOHNUNG“, Kevin zieht „Nr. 347“,
Fußmatte „WARTELISTE“. Ding-Dong, die Tür geht auf: Makler (mit Papagei auf der Schulter), dahinter eingequetschte Bewerber. Drinnen zeigt er
dreimal auf dieselbe Ecke: „Küche.“ – „Bad.“ – „Schlafzimmer.“ (Bett auf dem Klo, Duschkopf tropft aufs Kopfkissen
neben der Herdplatte). 30 Bewerber in 18 m², Makler stolz mit ausgebreiteten Armen und Glitzer: „GANZE achtzehn Quadratmeter! NUR tausend Euro kalt.“ – Papagei: „KALT! KALT! Krraah!“ Bieterkrieg: „1.200! Bar!“ (Ganove unter der Dusche) – Oma auf dem Klo mit
Regenschirm: „2.000! Jeden Sonntag Kuchen!“ (springt auf, Spülung rauscht) – „Ich geb Ihnen mein Baby!“ – „Kinder? … RAUS.“ (ABGELEHNT) – Kevin: „Kehrwoche! Für immer!“
Interview: „Haustiere?“ – „Nein.“ – aus Kevins Hoodie-Tasche: „Wuff!“ – der Makler packt ihn: „Raus.“ (Hammerwurf durchs Fenster,
ABGELEHNT, Papagei feiert), Kinder? – Nein. Freunde? – „…Jetzt nicht mehr.“ – „Perfekt.“, der Neffe vom Vermieter kriegt den Schlüssel, Kevins
Mappe landet im Aktenvernichter: „Wir melden uns.“ Papagei: „Wir melden uns! Krraah!“ Tür knallt zu – sofort Absage-Mail („gesendet vor
0 Sekunden“), der Hund (mit Pflaster) tröstet Kevin – dann klappert das Skelett aus der Schlange heran und klingelt – endlich ist es dran.
Makler: „Ah, der Nächste! Willkommen zur Besichtigung. Küche.“ (zeigt wieder auf die Ecke) → „↺ UND ALLES VON VORNE …“,
danach Kommentar-Aufruf + „+ Folgen“. Tempo: Treppenhaus-Hook 1,0× (dicht: Makler ab 2,3 s), Wohnung bis Bieterkrieg 1,25×, danach 1,3×.

- Renderer: `src/wohnung/render.py` (nutzt `src/termin/render.py` als Bibliothek: Safe-Zone-Kamera, Synths).
  `python3 render.py` (rendert `build/wohnung/raw.mp4`, dann 1,2× Tempo via `SPEED`), Vorschau: `SAFE=1 python3 render.py preview 10 30`
- Stimmen: `assets/wohnung/voice/` (ElevenLabs, Wort-Timings in `timings.txt`)
- Cover: `wohnungssuche-cover.png`, Caption & Hashtags: `wohnungssuche-post.txt`

## Sketch: Notaufnahme (≈ 39 s)

`notaufnahme.mp4` – Draußen vor der „ZENTRALEN NOTAUFNAHME“ steht ein RTW, die Crew macht Brotzeit. Kevin humpelt vorbei,
Bein im Zickzack: „Notfall! Mein Bein!“ (AUA!). Klinik-Anmeldung/Triage mit Glasscheibe: „Versichertenkarte.“ –
„Erst mal Fragebogen ausfüllen.“ (Fragebogen bis zum Boden, Seite 14: „Ist es ein Notfall?“ ☑ Ja).
Wartebereich mit Triage-Plakat (Kevin = BLAU, „120 Min.“), Anzeige „Wartezeit“ steigt, Zeitraffer, Bart wächst.
„AUFGERUFEN: Nr. 3“ – das Skelett steht auf und klappert los; Kevin hat Nr. 347. Privatpatient: Papierschnitt,
goldene PRIVAT-Karte, roter Teppich – „Der Herr Doktor kommt SOFORT!“ – RTW-Crew (Brötchen im Mund) holt ihn mit Trage
und Blaulicht, Kevin: „?!“. Behandlungsraum 3: Röntgenbild am Leuchtkasten „GEBROCHEN!“, Arzt schaut nur auf den
Bildschirm: „Ibuprofen. Viel trinken.“ – „Mein Bein ist UMGEKNICKT!“ – Blick aufs Röntgenbild – „…Dann ZWEI Ibuprofen.“
(Stoppuhr „Behandlung 0:07“, Rezept). Loop: nächster Patient mit Amboss – „Notfall!“ – „Versichertenkarte.“ → CTA.

- Render: `cd src/notaufnahme && python3 render.py` (Stills: `SAFE=1 python3 render.py preview 1 9.5`)
- Stimmen: ElevenLabs `eleven_v4` – Kevin „Synchro Sam“, Rezeption „DeMandy“, Privatpatient „Reinhardt Ego“,
  Arzt „Marek“, nächster Patient „Ken Guru“ (Timings: `assets/notaufnahme/voice/timings.txt`)
- Cover: `notaufnahme-cover.png`, Caption & Hashtags: `notaufnahme-post.txt`
