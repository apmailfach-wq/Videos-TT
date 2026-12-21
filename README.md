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

## silvester-video.mp4 (Erklär-Format)

**Thema:** „Ein Böller – und plötzlich 50.000 € Bußgeld?“ – Silvester-Feuerwerk & Recht (Stand Dez. 2026)
Länge ca. 84 s · Stimme `de-DE-ConradNeural` (+8 %) · gleicher Look wie das Führerschein-Erklärvideo

| Kapitel | Inhalt |
|---|---|
| Hook | Ein Böller → 50.000 € Bußgeld oder Gefängnis? Nacht-Szene mit Feuerwerk |
| 1 Wann? | Verkauf nur 29.–31.12., ab 18; Zünden nur 31.12./1.1.; zu früh = Bußgeld |
| 2 Wo? | Verbot nahe Kirchen, Krankenhäusern, Kinder- und Altenheimen; städtische Verbotszonen; bis 50.000 € (§ 41 SprengG) |
| 3 Illegale Böller | Ohne CE-Zeichen/Registriernummer illegal → Straftat, bis 3 Jahre (§ 40 SprengG) |
| 4 Auf Menschen | Gefährliche Körperverletzung § 224 StGB (6 Mon.–10 J.), bei Polizei/Rettung §§ 113–115 StGB |
| 5 Der Schaden | Rakete trifft Nachbars Auto → du zahlst; Privathaftpflicht meist ja, bei Absicht/illegalem Feuerwerk oft nicht |
| 6 3 Tipps | CE-Zeichen, nie auf Menschen, Verbotszonen der Stadt checken |
| Frage | „Böllert ihr noch – oder seid ihr für ein Verbot wie in den Niederlanden?“ |

```bash
cd src/silvester
python3 tts.py && python3 render.py      # -> ../../silvester-video.mp4
python3 render.py preview 5 30 60        # Standbilder -> build/silvester/stills/
```

### ElevenLabs-Version: `silvester-video-elevenlabs.mp4` (79 s)
Stimme „Jan – Social Media Creator“ (eleven_v4), ein Take für das ganze Skript → `src/silvester/voice-elevenlabs-jan.mp3`.
Wort-Timings offline per Vosk (`vosk-model-small-de-0.15` von alphacephei.com) + Abgleich mit dem Skript:
```bash
cd src/silvester
python3 el_align.py /pfad/zu/vosk-model-small-de-0.15        # -> build/silvester-el/
VOICE_DIR=silvester-el VIDEO_OUT=silvester-video-elevenlabs.mp4 python3 render.py
```

## silvester-mirko-antwort.mp4 (Kommentar-Antwort, 22 s)

Antwort auf den Kommentar „Wieso kann ich seit 2 Wochen Böller kaufen?“: Kategorie F1 (Wunderkerzen, Knallerbsen,
Tischfeuerwerk) ganzjährig ab 12 · Kategorie F2 (Raketen, Böller, Batterien) erst ab 29.12., ab 18 · Etikett checken.
ElevenLabs-Stimme „Jan“, gleicher Look.
```bash
cd src/silvester-mirko
python3 el_align.py /pfad/zu/vosk-model-small-de-0.15 && python3 render.py
```

## silvester-teil2-sachbeschaedigung.mp4 (Teil 2, 35 s)

Sachbeschädigung an Silvester: Böller in den Briefkasten / Rakete aufs Nachbarauto · § 303 StGB (bis 2 Jahre oder
Geldstrafe) + Schadensersatz · aus Versehen keine Straftat, aber zahlen (Haftpflicht, nicht bei Vorsatz) ·
Haus in Brand → fahrlässige Brandstiftung § 306d StGB (bis 5 Jahre) · Eltern haften bei verletzter Aufsichtspflicht
(§ 832 BGB). ElevenLabs „Jan“ ×1,15, TikTok-Safe-Zones (Untertitel y=1450).
```bash
cd src/silvester-teil2
python3 el_align.py /pfad/zu/vosk-model-small-de-0.15 && python3 render.py
```

### silvester-teil2-clean.mp4 + cover-teil2-clean.png
„Saubere“ Version (35 s) für die TikTok-Reichweite: kein „Böller“/„Rakete“ im Ton, keine Explosionen, Raketen oder
Feuer-Effekte im Bild. Cover ohne Feuerwerk. (Die alte Version bekam nur 9 Aufrufe/Stunde.)

## kino-gesetze-2027.mp4 („Aus dem Kino“ Teil 1, neu gerendert, 32 s)
Jetzt identisch zu Teil 2: gleiche Oma/Opa (älter, Falten), gleiche TikTok-Ränder, Cold-Open-Hook
„7 Änderungen ab 1. JANUAR 2027“, Zähler „TEIL 1 · n/7“, 2 s pro Leinwand, kein Projektor-Summen,
Ende „Was trifft DICH am meisten? Zahl 1–7“. Fakten geprüft: Mindestlohn 14,60 € · Minijob 633 € ·
Deutschlandticket 66,80 € · Zigaretten ≈ 9 € (Tabaksteuer; 8,77 € Regierungsentwurf / 9,10 € Koalition) ·
Briefporto 1,15 € · Kinderlosen-Zuschlag 0,9 % · Homöopathie keine Kassenleistung mehr (GKV-BStabG).
Quelle: `cd src/kino2 && EPISODE=1 python3 render.py`.

## kino-teil2-weihnachten-silvester.mp4 („Aus dem Kino“ Teil 2, 10 Regeln, 43 s)
Gleiches Format wie `kino-gesetze-2027.mp4`: Leinwand-Fakt → Reaktion der Familie im Kinosaal. 19 s, Sound inklusive.
Umtausch im Laden (kein Recht, nur Kulanz → Oma: „Ich hab den Bon weggeworfen!“) · Online 14 Tage Widerruf (Kevin jubelt) ·
Tannenbaum im Wald absägen = Diebstahl (Opa lässt die Säge fallen, KLONK) · Böller-Verkauf erst ab 29.12. (Kevin weint) ·
Böllern nur 31.12. + 1.1. (Buhrufe). Quelle: `src/kino2/` (`python3 render.py`), nutzt `src/kino/lib` und `assets/kino`.

## augen-weihnachtstisch.mp4 (Trend „Eye trend“, 42 s, mit Stimmen)
Hook: Close-up auf Omas Augen, rote Bänder mit gelber Schrift: „Wenn Kevin zum 1. Mal seine Freundin mitbringt … Oma sagt alles mit den AUGEN“ + „Warte auf Opas Blick …“. Alle Blicke mit Kamera-Ruck: Oma-Schock (blaue Streifen, Schweiß), Opa-Zornader + Dampf aus den Ohren, Herzchen bei „süß“, Augenrollen bei „nervt“, Kevin-Panik.
Kevin stellt Lea vor (Stimme Synchro Sam), Lea spricht mit ElevenLabs-Stimme „Lotte“: vegan → Oma: „Hilfe.“ ·
Rauchen eklig → Opa (mit Kippe): „Die bleibt nicht lang.“ · Abwasch → Oma: „Die ist süß.“ · Mayo ungesund → Oma: „Die nervt.“ ·
„Wann ziehen wir zusammen?“ → Kevin: „HILFE.“ Ende: „Welcher Blick ist DEINE Oma? 1 = Hilfe, 2 = süß, 3 = nervt“.
Hintergrund jetzt gemalt-realistisch mit Tiefenunschärfe (`src/augen/scene_bg.py`): Wohnzimmer mit Damast-Tapete, Holzvertäfelung, Fenster mit verschneitem Dorf, Samtvorhängen, Gemälde, Tannenbaum aus Nadeln mit Glanzkugeln, Goldgirlande, funkelnder Lichterkette und Stern; Tisch mit glänzendem Braten, Garnitur, Porzellan, Weingläsern und Kerzenschein.
Quelle: `src/augen/render.py`, Stimmen in `assets/augen/voice/`. Captions/Hashtags: `posts-kino2-augen.txt`.
