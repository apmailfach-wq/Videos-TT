# FIGUREN UND TEMPO – die Generaldatei

Hier steht nur, was in **jeder** Folge gleich bleibt: Figuren, Stimmen, Stimmtempo, Videotempo.
Ideen und Drehbücher stehen in `SERIE.md`.
Stand: 29. Dezember 2026, Vorbild ist Folge 7.

![Alle Figuren](figuren.png)

**Regel:** Nichts davon ändern, außer der Nutzer wünscht es. Dann hier **und** in `src/serie/figuren.js` ändern.

---

## 1. Aussehen

| Figur | Haare | Gesicht | Kleidung | Immer dabei |
|---|---|---|---|---|
| **Oma Hilde** | hellgraue Wellen, Dutt | blaue Augen, graue Brauen, feine Falten (nicht mehr dazu, der Nutzer will sie genau so), rosa Lippen | lila Rollkragenpulli, dunkellila Rock, braune Schuhe | große runde dunkle Brille, Schmuck aus Gold und Amethyst (ab Folge 7, v13, Wunsch des Nutzers): Goldkette mit Perlen, lila Steinen und Anhänger, goldene Blütenbrosche auf der Herzseite, passende Ohrringe, goldene Haarnadel mit lila Kugel, dunkler Gürtel mit Goldschnalle (`jewels()`) |
| **Opa Herbert** | grau, voll | grüne Augen, Falten, grauer Schnurrbart | blauer Pulli, weißer Kragen, dunkelgraue Hose | Schnurrbart |
| **Finn** (Enkel) | rot | grüne Augen, Sommersprossen | dunkle Jacke, weißes Shirt, dunkelblaue Hose, weiße Schuhe | schwarze Cap, Schirm nach hinten |
| **Dennis** | schwarz | graublaue Augen | oranger Rollkragenpulli, dunkelblaue Hose, schwarzer Gürtel | weiße Kopfhörer mit roten Seiten |
| **Sanitäter** | dunkelbraun | graublaue Augen | rot, gelbe Warnweste „RETTUNG“ | Funkgerät |
| **Fahrer** (Rettungswagen) | blond | graublaue Augen | wie der Sanitäter | Funkgerät |
| **Polizist** | braun | braune Augen | dunkelblau, hellblauer Kragen, gelbe Warnweste „POLIZEI“ | weiße Mütze mit Stern, Funkgerät |
| **Luca**, der Gaffer (Livestreamer, Dennis' Bruder) | hellbraun | graublaue Augen | türkiser Pulli, dunkle Hose, schwarzer Gürtel, weiße Schuhe | gelbe Bommelmütze, Handy |
| **Betrüger** (falscher Enkel) | dunkelblond, strähnig | graublaue Augen, dünner Schnurrbart, Kinnbart | grauer Kapuzenpulli, dunkle Hose, weiße Schuhe | Goldkette; draußen Kapuze auf (`userData.hood`), sonst unten (`userData.cowl`) |
| **Erna** (Omas Freundin) | kurze honigblonde Locken | blaue Augen, keine Brille | türkiser Pulli, grauer Rock | grüne Brosche, keine Perlen |
| **Mutter** (Mias Mama, Folge 7) | dunkelbraun, lang | graublaue Augen | petrolgrüner Pulli, weißer Kragen, dunkelblaue Hose | – |
| **Mia** (etwa 5, Folge 7) | dunkelbraun, zwei Zöpfe mit gelben Gummis | große Augen | rosa Pulli, blaue Hose, rote Gummistiefel | 64 % so groß wie die Erwachsenen (`KIND`) |
| **Fremdes Mädchen** (`kind`, Folge 9) | blond, zwei Zöpfe mit roten Gummis | graublaue Augen | grüner Pulli, lila Hose, blaue Stiefel | so groß wie Mia, Stimme wie Mia |
| **Biker** (`biker`, Folge 10) | rotbraun, langer Bart | graublaue Augen | schwarzes Leder mit Reißverschluss | schwarzer Helm mit gelbem Streifen (im Film), spricht nie |
| **Prüfer** (`pruefer`, Folge 11) | graues, kurzes Haar | graublaue Augen, schwarze runde Brille | dunkelblaue Jacke, weißes Hemd, rote Krawatte | Stimme wie der Sanitäter, Untertitel hellblau |
| **Ärztin** (`aerztin`, Folge 13) | braun, schulterlang | graublaue Augen, Lippen | grüne OP-Kleidung, grüne Haube, Mundschutz am Kinn | Perlenohrringe |
| **Tante Gabi** (`gabi`, Folge 12) | weinrote Locken | graublaue Augen | safrangelber Pulli, türkiser Schal, türkise Creolen | fährt das mintgrüne Auto GA 81 |
| **Kurierfahrer** (`krause`, fährt den Organtransport, Folge 12) | dunkelgrau, Schnurrbart | grüne Augen | grüne Arbeitsjacke, gelber Kragen, rostrote Schirmmütze (`userData.cap`) | fährt den weißen Transporter KR 604 mit Blaulicht |
| **Abschlepper** (Folge 7) | schwarz, Bart | graublaue Augen | oranger Pulli mit hellen Streifen, dunkle Hose | dunkelblaue Mütze |
| **Dackel** | braun | dunkle Augen | – | im Auto auf einem Spitzendeckchen |

**Autos:** Oma dunkelgrauer BMW **OMA 1** · Opa blaues Auto **OPA 1** · Dennis rotes Auto **HH DE 77** · Betrüger graublaues Auto **B ÖS 1** · Mutter gelbes Auto **MI A 55** · Abschleppwagen weiß-orange · Motorrad rot **WEG 1**

**Nur wenn die Szene es braucht:** Omas gelbe Warnweste (draußen auf der Straße), Opas Verband und Sauerstoffmaske.

---

## 2. Gefühle und Verhalten

| Figur | So zeigt sie Gefühle | Nie |
|---|---|---|
| Oma | alles groß: strahlt, erschrickt, weint mit laufenden Tränen | absichtlich gemein sein |
| Opa | ruhig und trocken, am Ende empört | |
| Finn | erschrocken, besorgt, schämt sich für Oma | |
| Dennis | erst überheblich mit halb geschlossenen Augen, dann geschockt | |
| Gaffer | aufgedreht und eitel, strahlt ins Handy; beim Schock still und beschämt, hilft dann als Erster | absichtlich grausam sein |
| Betrüger | zwei Gesichter: übertriebenes Heulen beim Reden (Augen nach oben, Brauen hoch), fieses Grinsen, sobald er schweigt; Augenrollen, wenn er genervt ist; ertappt mit riesigen Augen; echte Tränen nur, als seine eigene Oma anruft | echtes Mitleid zeigen |
| **Sanitäter, Fahrer, Polizist** | **Profis: ruhig, ernst, konzentriert** | **weinen** oder in Panik geraten (Tränen sind im Code gesperrt) |

**Körper, gilt für alle**
- Augenbrauen liegen auf der Stirn, nie auf den Haaren.
- Finger biegen sich zur Handfläche, der Daumen greift mit.
- Händchen halten: Opas Hand liegt in Omas Hand, ihre andere Hand liegt obendrauf.
- Keine Zunge, die aus dem Mund ragt. Wangen glatt, ohne Punkte (nur Finn hat Sommersprossen).
- Niemand steht völlig still: Atmen, Blinzeln und kleine Kopfbewegungen laufen immer.

---

## 3. Stimmen

ElevenLabs, Modell `eleven_v4`, Flow `4tCSPXrhGlbCNuoLB0Ow`, Einstellungen auf Standard, immer 1 Variante.

| Figur | voice_id | Untertitel | Anweisung vor dem Satz |
|---|---|---|---|
| Oma | `nztoarMvjgs3c0c5DINJ` | rosa (255, 176, 240) | immer zuerst `[elderly voice]`, dann das Gefühl, z. B. `[delighted, proud]`, `[whispering, guilty]` |
| Opa | `xTKpeAf5MDgnOmAFEywI` | hellorange (255, 206, 120) | `[weak, hoarse]`, `[grumpy]`, `[outraged, shouting]` |
| Finn | `5E7eLPuxPjnAWDRiuU0r` | hellgrün (150, 240, 160) | `[shocked, shouting]`, `[whispering, horrified]` |
| Dennis | `GpMEuRGYD0oLjmn4ptQZ` | hellgrün (150, 240, 160) | `[laughing out loud, mocking]`, `[annoyed, dismissive]` |
| Gaffer | `0i5UT3fATBWphA0jBZug` | gelb (255, 222, 40) | `[hyped streamer, excited]`, `[annoyed, dismissive]`, `[screaming, crying, desperate]`, `[whispering, shocked, voice breaking]` |
| Betrüger | `FFxOzjvwsscARJlhbn9n` | gelb (255, 222, 40), nicht zusammen mit Luca | `[fake crying, sobbing, desperate]`, `[whispering, urgent]`, `[cold, impatient, rude]` |
| Fahrer | dieselbe wie Dennis, **9 % tiefer** | hellblau (120, 205, 255) | `[shouting, furious]` |
| Mutter | `krYs4UGlOJ9RA8enVbqQ` | türkis (120, 240, 215) | `[confused, worried]`, `[screaming, panicking]`, `[crying, furious]` |
| Mia | `xLCJR8xcZX2YjImGFyGw`, **14 % höher** (`voices.py` von Folge 7) | hellrosa (255, 170, 205) | `[little girl, five years old]`, `[scared, small voice]` |
| Abschlepper | `VatflTWtrbEh3nBzvwpy` | orange (255, 160, 80) | `[casual, loud]`, `[shocked, pale]`, `[singing loudly, off-key]` |
| Polizist | dieselbe wie Dennis, normale Höhe | hellblau (120, 205, 255) | `[serious police officer, firm]`, `[dry]` |
| Sanitäter | `5hobNnfFWAwxjwZSecAE` | hellrot (255, 160, 150) | `[experienced paramedic, urgent, focused, in control]`, `[firm, loud, clear command]`, `[calm, serious, low voice]`, nicht `[desperate]` oder `[voice breaking]` |
| Tante Gabi | `vPFocGjG5CEBbSByU2UY` | gelb (255, 214, 92) | `[panicking]`, `[crying, furious]` |
| Kurierfahrer (`krause`) | `4Xg9AicinH9mkjyX3jai` | orange (255, 186, 120) | `[old man, annoyed, shouting]`, `[in pain, gasping, urgent]` |
| Prüfer | dieselbe wie Sanitäter, normale Höhe | hellblau (120, 205, 255) | `[calm, friendly, professional]`, `[screaming, panicking]`, `[quiet, serious, shaken]` |
| Ärztin | `Ns3AEOIovhjdrxad17pt` | türkis (120, 240, 215) | `[exhausted surgeon, relieved]` |

- Zwischen zwei Sätzen `[long pause]`, damit man sie schneiden kann.
- Betonte Wörter in GROSSBUCHSTABEN.
- Dennis und Polizist klingen gleich. Kommen beide in einer Folge vor, bekommt der Polizist die tiefere Fassung wie der Fahrer.
- Dennis und Finn haben dieselbe Untertitelfarbe. Kommen beide vor, bekommt Dennis Gelb (255, 222, 40), außer der Gaffer spielt mit, der hat schon Gelb.

---

## 4. Stimmtempo

**Alle Stimmen: Tempo 1,2** (20 % schneller als aufgenommen, gleiche Tonhöhe).

Zur Kontrolle, Wörter pro Sekunde im fertigen Video, gemessen in Folge 2 und 3:

| Figur | Wörter pro Sekunde |
|---|---|
| Oma | 3,0–3,3 |
| Finn | 3,4 |
| Sanitäter | 3,0–3,6 |
| Fahrer | 3,2–3,5 |
| Dennis | 2,8 (mit Lachen) |
| Opa | 2,3 (gerade aufgewacht) |

**Pausen zwischen den Sätzen:** meist 0,1 bis 0,5 Sekunden. Länger nur bei einem Schock oder einer großen Handlung (1 bis 3,5 Sekunden).

---

## 5. Videotempo

| | Wert |
|---|---|
| Bilder pro Sekunde | 30 |
| Schnitt | im Schnitt alle **1,5 bis 1,7 Sekunden** ein neues Bild |
| Anfang | 3 verschiedene Bilder in den ersten 2 bis 3 Sekunden |
| Schlussfrage | 2 bis 2,5 Sekunden zu sehen |
| Ende | harter Schnitt, kein Ausblenden |
| Zeitlupe | nur beim Schock oder bei der Rettung |

---

## 6. Bild und Ton

- **Format:** 1080 × 1920, Hochformat, H.264 und AAC
- **Ränder:** Gesichter, Hände und Texte bleiben bei x 60–940 und y 130–1600
- **Untertitel:** Schrift Inter, extra fett, Größe 86, weiß mit schwarzem Rand. Das gerade gesprochene Wort hat die Farbe der Figur. Höhe y 1400
- **Stil:** Comicfiguren in 3D mit schwarzer Kontur, Winterabend, rosa-lila Himmel
- **Musik:** Lautstärke `MUSIC=1.0` (wie Folge 3), wird unter den Stimmen automatisch leiser
- **Gesamtlautstärke:** etwa −15 LUFS, Spitzen unter −1,5 dBTP

---

## 7. Für Claude: so bleiben die Figuren gleich

- Figuren **nur** so holen: `import {make, pose} from './figuren.js'`, dann `make('oma')`. Namen: `oma`, `opa`, `finn`, `dennis`, `sanitaeter`, `fahrer`, `polizist`, `gaffer`, `betrueger`, `erna`, `mutter`, `mia`, `kind`, `abschlepper`, `biker`, `pruefer`, `gabi`, `krause`, `aerztin`. Zuschauer am Rand: `zuschauer(0…5)`. Nie in einer Folge neu bauen oder umfärben.
- `src/serie/figuren.js` = feste Besetzung, `src/serie/mimik.js` = Gesichter und Hände, `src/geist/world.js` = Körper, Haare, Kleidung. `shoot.mjs` findet die Dateien von selbst.
- Lippen: Oma, Mutter und Mia haben echte Ober- und Unterlippen (`LIPS` in `mimik.js`), keinen Strich.
- Pupille `dil`: .92 nah, 1.38 Blick in die Ferne, 1.48 kurz vor dem Weinen (der farbige Ring bleibt sichtbar). Scham: `blush` 0 bis 1.
- Ruhiger, ernster Mund: `calm: 1`. Tränen: `cry` 0 bis 1.
- `V.TEMPO = 1.2` in `voices.py`. Tiefere Stimme vom Fahrer: siehe `src/platz/voices.py`.
- Nach jeder Änderung an einer Figur das Bild neu machen und ansehen: `THREE_DIR=… node src/serie/figuren-bild.mjs figuren.png`
- Folge 3 und das zurückgestellte Opa-Video sind auf diesem Stand. Folge 1 und 2 wurden vorher gebaut und haben noch die alten Gesichter und Hände (Folge 1 auch langsamere Stimmen).
- Finn ohne Cap: `userData.cap.visible = false`, die Haare darunter erscheinen von selbst.
- Fertige Handhaltungen in `src/opa/film.js`: `CLASP()` Hände vor dem Bauch, `HIPS` Fäuste in die Hüften, `SIDES` Kiste an den Seiten halten. In `src/platz/film.js`: `FOLD()` gefaltet, `hold` Händchen halten.
