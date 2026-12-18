# Familien-Serie Folge 4 – „Das Wandergeschenk“ (Szenario zur Freigabe)

Status: **freigegeben und umgesetzt** → `wandergeschenk.mp4` + `wandergeschenk-ohne-musik.mp4`.

Länge ca. 29 s · 9:16 · Wohnzimmer-Set aus `fam.py` · Hook: **„POV – Du schenkst es weiter“** (rote Schleife, Goldschrift, „POV“ rot auf Goldschild; anfangs „Bescherung in Deutschland:“)

## Viralitäts-Check
- In 1 Sekunde verständlich: Kevin überreicht ein Geschenk, darin ein hässlicher, angeschlagener Porzellan-Engel.
- Ohne Ton verständlich: Preisschild „KARSTADT 1987“ in Nahaufnahme, Jahres-Stempel und Zähler „Weitergeschenkt: 23×“ in der Rückblende.
- Alltäglicher deutscher Schmerz: Weiterverschenken kennt jede Familie. Keine Insider aus Folge 1–3.
- Kommentare: „Bei uns wandert seit 20 Jahren eine Duftkerze rum“ und die A/B-Frage am Ende.
- Risiko: Die Pointe hängt am Preisschild. Deshalb eine kurze, große Nahaufnahme (z ≈ 2.4, 1,5 s) mit dickem Text, danach sofort zurück zur Totalen.

## Szenen
| Zeit | Bild | Ton / Dialog |
|---|---|---|
| 0,0–0,6 | Totale Wohnzimmer, Hook-Pille. Kevin reicht der Tante ein Päckchen, Papier reißt: hässlicher Engel (Flügel angeschlagen, Heiligenschein schief). | Papierreißen, „Ding“ |
| 0,6–3,0 | Tante hält den Engel hoch, empört. | **Tante:** „DEN hab ICH dir letztes Jahr geschenkt!“ |
| 3,2–5,2 | Kevin grinst, Daumen hoch. | **Kevin:** „Weil er dir SO gut gefallen hat!“ |
| 5,4–7,8 | Oma nimmt den Engel und dreht ihn um. **Kurze Nahaufnahme:** Unterseite mit Preisschild „KARSTADT · 12,95 DM“ und Stempel „1987“. Danach zurück zur Totalen. | **Oma:** „Moment… das ist MEIN Engel!“ |
| 8,0–10,6 | Blitz zwischen Oma und Tante, Kevin duckt sich. Die Tante wird klein. | **Tante (kleinlaut):** „…ich hab ihn auch nur weitergeschenkt.“ |
| 10,8–16,3 | **Rückblende im Zeitraffer** (Sepia, schnelle Muzak): Der Engel wandert über denselben Tisch von Hand zu Hand. Jahres-Pille und Zähler „Weitergeschenkt: 1× → 23×“. 1987 Oma→Tante (neu, glänzend) · 1993 Tante→Oma (Flügel mit Tesa) · 2002 Oma→Tante (Heiligenschein verbogen) · 2011 Tante→Oma (Kopf schief angeklebt, Uhu-Tube) · 2019 Oma→Tante (Pflaster) · 2024 Tante→Kevin. Kevins Stuhl: leer → Hochstuhl → kleiner Kevin. | Whoosh und Pop pro Stempel, Zähler tickt |
| 16,4–17,1 | Zurück in die Gegenwart. Kurze Stille, alle drei starren auf den Engel. Dann sehen sie sich an und nicken nacheinander. | drei „Ding“ |
| 17,2–19,2 | Oma, verschwörerisch. | **Oma:** „…Onkel Ralf hatte noch keinen.“ |
| 19,3–21,0 | Gemeinsames Einpacken im Zeitraffer: Kevin klebt Tesa, die Tante wickelt Papier, Oma bindet die Schleife. Karte „Für Ralf ❤️“. | Tesa-Ratschen, Papierrascheln |
| 21,0–22,0 | Beide drücken Kevin das Paket in die Arme und zeigen zur Tür. | **Oma + Tante:** „RAUS.“ (vorhandene Aufnahme, kostenlos) |
| 22,0–25,0 | Kevin stapft durch den Schnee zum Nachbarhaus und klingelt. Im Fenster packt Onkel Ralf (nur Silhouette) aus, starrt auf den Engel und packt ihn **sofort wieder ein**. Neue Karte: „Für Oma ❤️“. Stempel „2026“. | Wind, Glocke, Papier |
| 25,0–29,0 | Frage-Karte: **„Weiterverschenken: A) OKAY · B) NO-GO?“** | Jingle |

Das Ende führt als Loop zurück zum Anfang: Der Engel ist wieder auf dem Weg zu Oma.

## Aufwand
- 5 neue ElevenLabs-Zeilen (Tante 2, Kevin 1, Oma 2), je 1 Generierung. „RAUS.“ wird aus `assets/kartoffelsalat/voice/` übernommen.
- Neu zu zeichnen: Engel in 6 Verfallsstufen, Preisschild-Detail, Sepia-Filter, Jahres-Pille mit Zähler, Hochstuhl, kleiner Kevin, Ralf als Silhouette im Fenster (ohne eigene Stimme).
- Vorlage: `src/bescherung/render.py`.

## Post-Text (Entwurf)
- Caption: „Weiterverschenken – okay oder absolutes No-Go? 🎁😇 Bei uns wandert dieser Engel seit 1987…“
- Angepinnter Kommentar: „Welches Geschenk wandert bei EUCH schon am längsten rum? 👇“

## v2 (freigegeben, umgesetzt) – 40 s
1. Kevins peinlicher Moment nach „DEN hab ICH dir…“: Grinsen friert ein, Plattenkratzer + Grillen, kurze Nahaufnahme:
   knallrot, Dampf aus den Ohren, Schweiß, Augen huschen, Schlucken, Peinlich-o-Meter auf MAX. Oma guckt streng.
2. Kevin stammelt: „Äh… weil… weil er dir SO gut gefallen hat?“ (neue Zeile), kratzt sich am Kopf.
3. Gedankenblase „Gestern Abend…“: Schublade, Engel gefunden, in Zeitung gewickelt, Plopp.
4. Rückblende mit Zeit-Gags: Röhren-TV (1987/1993), 12,95 DM → 6,62 € (2002), Handyfoto mit Blitz (2011).
5. Loop-Ende: „Heiligabend 2026“ – Oma packt aus: „Ach, wie schön… so einen wollte ich schon immer!“ (neue Zeile),
   Kevin und Tante gucken sich an, Nahaufnahme: der Engel zwinkert. Dann Frage-Karte.

- Nachbesserung: Ralf-Szene mit offenem Fenster und mehr Emotionen (?! / BÄH. / fieses Grinsen); Ralf packt den Engel sichtbar in **grünes** Papier um, Oma hält an Heiligabend 2026 genau dieses grüne Paket hoch (rot = Kevin→Ralf, grün = Ralf→Oma).
