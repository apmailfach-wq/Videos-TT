# OMA HILDE – die Serien-Datei

Alles, was wir für neue Folgen brauchen: Ablauf, Ideen, Zahlen, Technik.
**Aussehen, Stimmen und Tempo stehen fest in `FIGUREN.md`.**
Stand: 30. Dezember 2026

**So startest du eine neue Folge.** Neuen Chat mit dem Repository `Videos-TT` öffnen, als Zweig (Branch) **`claude/funny-mayer-szwq4c`** wählen und schreiben:
> Oma Hilde, neue Folge. Hol den Zweig claude/funny-mayer-szwq4c und lies SERIE.md und FIGUREN.md.

---

## 0. Übergabe an einen neuen Chat (für Claude, zuerst lesen)

**Neuester Stand mit Folge 13 neu: Zweig `claude/peaceful-maxwell-rij345`.** Bis Folge 12 liegt alles auf `claude/funny-mayer-szwq4c`. Der Standardzweig und `main` kennen die Serie nicht. Fehlt diese Datei oder `src/haken/`: `git fetch origin claude/funny-mayer-szwq4c` und davon weiterarbeiten.

**Stand:** Folge 1 bis 13 sind fertig. Folge 12 ist gepostet, der Nutzer: „läuft gut“ (Zahlen fehlen noch), deshalb Folge 13 als Teil 2: gültig ist die neue Fassung „Ausfahrt verpasst!“ (`src/abfahrt/`, `abfahrt-video.mp4`), `src/herz/` ist die alte. Folge 6 und 7 sind gepostet (Zahlen in Abschnitt 5). Folge 8 (`src/zettel/`, `zettel-video.mp4`) (zurückgestellt, nicht posten) und Folge 9 (`src/lenk/`, `lenk-video.mp4`) und Folge 10 (`src/fort/`, `fort-video.mp4`, Komödie; der Nutzer mag die Idee nicht, nicht posten) und Folge 11 (`src/verrat/`, `verrat-video.mp4`, Familiendrama) und Folge 12 (`src/reinlassen/`, `reinlassen-video.mp4`, Streit auf dem Beschleunigungsstreifen, neueste Vorlage für Autobahn bei Tag) liegen auf dem Zweig **`claude/peaceful-davinci-zmdx85`**, der auch alles von `claude/funny-mayer-szwq4c` enthält: von dort weiterarbeiten. Ziel des Nutzers: 10.000 Follower (Stand 29.12.2026: 250).

**Vorlage für Grafik und Format ist Folge 7, `src/haken/`** (Bildlook, moderne Autos, nasse Straße, Lippen, Tränen, Omas Schmuck). Für Explosion und laufende Uhr `src/bruder/`, für Kreuzung, Blitzer und E-Scooter `src/ampel/`.

**Werkzeuge**
| Befehl | Wofür |
|---|---|
| `src/serie/bauen.sh haken` | alles: einrichten, rendern (etwa 10 min, im Hintergrund starten), prüfen |
| `src/serie/bauen.sh haken setup` | nur einrichten |
| `src/serie/bilder.sh haken "3.5,10.2" 4 480` | schnelle Standbilder ohne Schrift |
| `src/serie/vorschau.sh haken 3.5,10.2` | Standbilder mit Schrift |
| `src/serie/pruefen.sh <video> build/haken` | Technik, Lautstärke, Durchhänger, `build/sekunden.jpg` |
| `src/serie/hoeren.py <video>` | was man versteht, zum Vergleich mit `script.py` |

**Der Nutzer**
- Schreibt kurz, auf Deutsch oder Russisch: in der Sprache der letzten Nachricht antworten, kurz und einfach.
- Will nur starke, virale Szenarien. Mittelmäßiges selbst verwerfen und ehrlich sagen, was schwach ist. Eine gute Folge ist spannend, logisch und wie im Leben.
- Ablauf: Idee, dann Drehbuch zeigen, auf „Ja“ warten, dann Stimmen, bauen, Sekunde für Sekunde prüfen, verbessern, **Video ohne Nachfrage schicken**. Danach auf Wunsch Beschreibung und Kommentare zum Kopieren (Abschnitt 8).
- **Jede neue Folge am erfolgreichsten Video ausrichten** (Wunsch vom Nutzer, 30.12.2026), zurzeit Folge 2 „Rettungsgasse“ (150.000). Gemessen: 44,7 s; 86 Wörter, 30 s Sprache; bis Sekunde 16 fast keine Pause zwischen den Sätzen (0,1 s); 27 Schnitte, im Schnitt alle 1,6 s; eine einzige Lage ab Sekunde 0 ohne Zeitsprung; Oma ist lustig und sicher, dass sie recht hat; persönlicher Schock bei 19,5 s („das ist Opas Auto“); danach Stille; letzter Satz mit doppeltem Boden, den nur der Zuschauer versteht. Zum Vergleich Folge 11: 73 Wörter, 24 s Sprache.
- Länge höchstens 45 s. Nicht jedes Mal „Oma blockiert etwas“, nicht immer Autobahn, kein Schnee ohne Grund.

- **Jede Folge zuerst mit den Augen der Zuschauer prüfen** (Wunsch vom Nutzer, 02.01.2027): Sekunde für Sekunde fragen, wo man wegwischt. Jede solche Stelle ändern oder neu ausdenken. „Lieber ein starkes Video als zehn schwache.“ Warnzeichen: Das Auto steht, jemand erlaubt es einfach, Nebenfigur redet, Leute sitzen und warten, zwei reden im Stehen.

**Was er bei Folge 7 verbessert haben wollte (gilt für alle Folgen)**
- Niemand übersieht etwas, das im Bild offen zu sehen ist. Was Figuren nicht wissen, darf auch nicht sichtbar herumliegen, höchstens ein kleiner Hinweis für den Zuschauer (Mias Zopf).
- Daumen, Finger und Arme anatomisch richtig, auf der richtigen Seite. Bei `hand.scale.x = -1` wird die Hand gespiegelt.
- Wer aus dem Auto winkt, sitzt auf seinem Platz und streckt nur den Arm aus dem offenen Fenster.
- Türen gehen ganz auf. Decken und Dinge zappeln nicht. Hände zittern nicht.
- Tränen stehen waagerecht im Auge und tropfen nicht (`brim`), Pupillen werden vor dem Weinen groß (`dil`), Scham macht rote Wangen (`blush`).
- Lippen sehen aus wie Lippen, nicht wie ein Schnurrbart.
- Schilder und Regeln müssen im Bild erkennbar sein (Behindertenparkplatz, Parkausweis).
- Autos modern (`src/haken/autos.js`), Farben satt, Bild scharf.
- Titel kurz und mit Schuldfrage: AUTO ABGESCHLEPPT – WER IST SCHULD?

**Offen bei Folge 7:** Whisper versteht „Wo ist mein AUTO?“ (Sekunde 13) falsch. Der Nutzer wurde gefragt, ob es undeutlich klingt, noch keine Antwort.

---

## 1. Worum es geht

Eine liebe, sture Oma macht im Straßenverkehr etwas furchtbar Falsches und merkt es zu spät.
Erst lacht man, dann wird man wütend, dann tut sie einem leid, und am Ende kommt eine Pointe.

**Die Regel für jede Folge:** Der Zuschauer versteht es einen Moment **vor** Oma.

---

## 2. Figuren

| Figur | So ist sie | Aussehen | Typischer Satz |
|---|---|---|---|
| **Oma Hilde** | lieb, stur, ahnungslos, nie böse. Hält immer die anderen für das Problem. | graue Wellen mit Dutt und Haarnadel, große runde Brille, Falten (ab Folge 3), lila Pulli, Schmuck aus Gold und Amethyst (seit Folge 7) | „Können die denn alle nicht fahren?“ |
| **Finn**, Enkel | der Vernünftige. Sieht die Gefahr zuerst, schämt sich, rettet alle. | rote Haare, schwarze Cap, Sommersprossen, grüne Augen, dunkle Jacke | „OMA?!“ |
| **Opa Herbert** | ruhig, trocken, liebt Hilde. Bekommt die letzte Pointe. | grauer Schnurrbart, graue Haare | „Hilde … welcher Idiot …?“ |
| **Der Dackel** | sagt nichts, schaut nur. Gut für kleine Lacher. | braun, sitzt vorne im Auto | – |
| **Der Polizist** | höflich, kennt Oma leider schon. | Autobahnpolizei-Uniform | „Ihren Führerschein, bitte.“ |
| **Die Sanitäter** | Profis: ernst, schnell, ruhig. Weinen nie. | rote Kleidung, gelbe Weste „RETTUNG“ | „Kein Puls!“ |
| **Luca, der Gaffer** | Dennis' Bruder, eitler Livestreamer, kein schlechter Kerl. | gelbe Bommelmütze, türkiser Pulli | „Leute, ich bin LIVE!“ |
| **Der Betrüger** | ruft Omas an und spielt den Enkel. Schmierig, gierig, am Ende blamiert. | grauer Kapuzenpulli, dünner Schnurrbart, Goldkette, Auto **B ÖS 1** | „Her damit!“ |
| **Erna** | Omas beste Freundin, wurde vom Betrüger um 8.000 € gebracht. Bisher ohne Stimme. | türkiser Pulli, blonde Locken, grüne Brosche, keine Brille | – |
| **Dennis** | jung, schnelles Auto, große Klappe. | schwarze Haare, oranger Pulli, weiße Kopfhörer, rotes Auto HH DE 77 (3D ab Folge 3) | „Bro, entspann dich.“ |

**Autos:** Oma fährt den dunkelgrauen BMW mit Kennzeichen **OMA 1**, Opa das blaue Auto mit **OPA 1**.

**Was Oma nie tut:** absichtlich gemein sein. „Der kann warten“ passte nicht zu ihr, „Ich fahr doch schon!“ schon.

---

## 3. Was bisher passiert ist

**Folge 1 – Oma als Geisterfahrer** (56 s, `geist-video.mp4`)
Oma fährt falsch herum auf der A7 und wundert sich über die anderen. Finn rettet beide hinter die Leitplanke.
Pointe: Den Führerschein hat ihr die Polizei schon **letzte Woche** abgenommen.

**Folge 2 – Oma blockiert die Rettungsgasse** (45 s, `rettungsgasse-video.mp4`)
Oma fährt durch die Rettungsgasse und hält den Rettungswagen auf. Vorne liegt Opa.
Pointe: Opa wacht auf und fragt, welcher Idiot da stand.

**Folge 3 – Oma braucht die Rettungsgasse** (49 s, `platz-video.mp4`)
Die Umkehrung von Folge 2: Jetzt sitzt Oma bei Opa im Rettungswagen, und Dennis blockiert die Gasse. Er lacht am Handy über das Video von der „blöden Oma“. Oma: „Die blöde Oma … bin ICH.“ Dann macht sie die Gasse selbst frei. Zwei Stromschläge mit dem Defibrillator, erst der zweite holt Opa zurück.
Pointe: „Welcher Idiot stand da schon wieder?“ – „Diesmal nicht ich!“ – „DIESMAL?!“

**Folge 4 – Er filmt. Und weiß nicht, wen.** (48 s, `bruder-video.mp4`)
Hook: Oma und der Gaffer Luca zerren jemanden aus einem brennenden Auto, dann explodiert es. Rückspulen: „27 Sekunden vorher“, die Uhr läuft bis zum Knall. Luca filmt live und schickt Oma aus dem Bild. Sein Handy schlägt Alarm: „SOS, UNFALL ERKANNT. DENNIS (Bruder). Du bist sein Notfallkontakt. 3 METER ENTFERNT.“ Die Tür ist verriegelt, Oma reißt vergeblich am Griff. Luca schlägt die Scheibe mit einem Stein ein, zieht innen den Türknopf hoch, Oma reißt die Tür auf. Alle anderen rennen weg, nur Luca und Oma ziehen weiter. In letzter Sekunde sind sie draußen, die Druckwelle reißt alle drei zu Boden. Luca macht Herzdruckmassage.
Dennis wacht nicht auf, Oma schüttelt den Kopf, eine Erinnerung („Als Kinder“) zeigt die Brüder klein auf dem Schlitten, Luca hält Dennis fest. Dann schließen sich seine Finger um Lucas Hand. Dennis: „Du hast mich … nicht losgelassen.“ – Luca reißt ihn in die Arme: „Nie wieder.“ Dann hebt Oma das Handy auf, das noch streamt, und sieht den Zuschauer an: „Und IHR? Ihr habt alle nur ZUGESCHAUT.“ Frage: STRAFE FÜR GAFFER? A Geldstrafe, B Führerschein weg, C Gefängnis

**Folge 5 – Der falsche Enkel** (47,7 s, `enkel-video.mp4`)
Ein Betrüger ruft Oma an. Sie fragt „Finn?!“, er grinst schadenfroh in die Kamera (JETZT HAT ER DEN NAMEN!), spielt den heulenden Finn und will 20.000 Euro. Auf seiner Liste sind Erna (8.000 €) und Gerda schon durchgestrichen, man sieht Ernas volle Dose, dann fliegt das Geld heraus und sie weint vor der leeren Dose. Oma öffnet die Keksdose „Für Finns Hochzeit“ und verheimlicht Opa alles. An der Tür stutzt der Betrüger: zwei Teller? Dann reißt er ihr die Tasche weg. Drin sind Kuchen und ein Zettel „HINTER DIR.“ Dahinter steht der Polizist. Er rennt los, der Dackel schnappt sein Hosenbein, er fliegt in den Schnee, vor ihm Omas Schuhe: „Das war für ERNA.“ Rückblende: Finn saß beim Anruf neben Oma und wählte die 110. Erna hat ihr Geld wieder und umarmt Oma.
Pointe: In Handschellen klingelt sein Handy: „Meine Oma ❤️“. Der Polizist: „Ihre Oma. Soll ICH's ihr sagen?“ Zum ersten Mal weint er wirklich. Letztes Bild: das klingelnde Handy, grüner Knopf JA, roter Knopf NEIN (springt beim Neustart in den ersten Anruf). Frage: WÜRDE DEINE OMA DARAUF REINFALLEN? JA / NEIN

**Folge 6 – Rot. Und hinter dir Blaulicht!** (43,9 s, `ampel-video.mp4`)
Abend, nasse Straße (kein Schnee). Opa Herbert steht bei Rot, direkt hinter ihm ein Rettungswagen mit Blaulicht. Oma: „Herbert, FAHR!“ – „Es ist ROT!“ Uhr oben: OPA BLOCKIERT. Seine Ausreden: „Der darf doch auf der GEGENSEITE fahren!“ (dort kommt ein Auto nach dem anderen und ein Lkw; dann sieht man schon den Scooterfahrer heranrollen) und „Da steht doch ein BLITZER!“ Der Fahrer schlägt aufs Lenkrad. Oma: „Vor drei Monaten lagst DU da drin!“ (Folge 2), Opa verstummt. Ein junger Mann auf dem E-Scooter, Kopfhörer auf, Blick aufs Handy, bekommt Grün (Einblendung ER HAT GRÜN). Oma rüttelt Opa am Arm: „Jetzt FAHR endlich!“, er schaut zu ihr statt auf die Straße, gibt Vollgas. Der Blitzer löst groß im Bild aus, erstes Blitzerfoto mit Herberts Gesicht (GEBLITZT!). Herbert schaut noch zum Blitzer, Zeitlupe, Oma schreit „HERBERT!“, BLITZ. Der Aufprall wird nicht gezeigt.
Stille: Das Scooter-Rad dreht sich noch, aus dem Kopfhörer läuft Musik, auf dem gesprungenen Handy erscheint „Mama ♥ Wo bleibst du?“. Opa weint auf Knien: „Ich wollte doch nur Platz machen …“ Sanitäter: „Wir haben einen Notfall!“ – Fahrer: „Jetzt haben wir ZWEI.“ Die Finger bewegen sich, er öffnet die Augen: „Ich hatte … GRÜN.“ Letztes Bild: das zweite Blitzerfoto mit allen dreien. Frage: WER IST SCHULD? A OPA, B OMA, C SCOOTER
**Zwei frühere Fassungen (48 s und 32,6 s) hat der Nutzer abgelehnt. Gelernt:** Dankesbild vom Kind war „völliger Quatsch“: keine Belohnung und kein Heldenlob für Selbstverständliches. „Da drin liegt ein KIND!“ sagt in echt keiner: Sätze wie im Leben. Finn und Luca nicht schon wieder als Opfer („alles im Kreis herum“). Kein Schnee ohne Grund. Obergrenze Länge: 45 s. **Dritte Verbesserung (Wunsch vom Nutzer):** E-Scooter statt Fahrrad, Satz mit den drei Monaten. Bei einer Schuldfrage braucht jeder der drei einen sichtbaren Fehler, sonst antworten alle dasselbe. **Vierte Verbesserung:** Ein weißer Blitz allein reicht nicht, man muss Gerät, Auto und Gesicht des Geblitzten sehen: Blitzer von vorn mit Strahlen (`burst()`/`star`), Licht trifft die Gesichter, dann das Foto. Die Gefahr früh zeigen, während die Figuren noch ahnungslos streiten. Schluss: Die Frage kommt direkt nach dem stärksten Satz, kein zweites Weinen dazwischen.

**Folge 7 – Da ist KEINER drin!** (45 s, `haken-video.mp4`)
Regenabend. Ein gelbes Auto steht auf dem Behindertenparkplatz (erstes Bild: großes Rollstuhlzeichen am Boden und Schild). Oma schimpft: „Diese unverschämten FALSCHPARKER!“ Der Abschlepper rüttelt an der Tür (abgeschlossen) und leuchtet hinein: Kindersitz mit Teddy, daneben eine karierte Decke. „Ist da noch jemand drin?“ Oma: „Da ist KEINER drin! Das ist nur 'ne DECKE!“ Die Decke liegt ruhig. „Weg damit!“ Der Wagen fährt los, **erst jetzt** wacht Mia auf und setzt sich auf. Oma winkt grinsend hinterher. **Da sieht sie Mia in der Heckscheibe, die Hand bleibt stehen.** Opa steht jetzt selbst auf dem Platz, sein **Parkausweis mit Rollstuhl** liegt hinter der Scheibe, er darf das. Opa: „Was ist?“ Oma: „Nichts.“ Die Mutter: „Wo ist mein AUTO?“, „Da ist MIA drin!“ Verfolgung, „WER macht denn so was?!“, Oma schweigt. Die Tür springt auf, Mia **bleibt im Auto** und klammert sich an den Vordersitz, nur ein roter Gummistiefel fällt auf die Straße. Oma sitzt auf ihrem Platz, das Fenster ist offen, sie winkt mit dem Arm hinaus: „ANHALTEN!“ Der Fahrer hört sie wegen der Musik nicht. „Da ist ein KIND drin!“ Mia rutscht eine Hand ab, jetzt sieht er Oma. Vollbremsung. Kindersitz leer, auf der Straße nur der Stiefel. Mia schiebt im Fußraum die Decke weg und hält sie vor sich fest: „Mama?“ „Du hast gesagt, du bist GLEICH wieder da.“ Der Fahrer: „Die Frau hat gesagt, da ist KEINER drin!“ – „WELCHE Frau?!“ Mia zeigt auf Oma: „Die hat mir gewunken.“ Opa dreht sich zu ihr: „Du hast sie GESEHEN?!“ Oma bekommt Gewissensbisse: Die Augen werden groß, die Tränen stehen waagerecht im Auge und laufen nicht (`brim` in `mimik.js`), die Lippen zittern, die Hände bleiben ruhig. Titel und Schlussfrage: AUTO ABGESCHLEPPT – WER IST SCHULD? OMA / MUTTER / FAHRER
Jeder hat einen Fehler: Die Mutter parkt falsch und lässt Mia allein, der Fahrer verlässt sich auf Oma, Oma behauptet etwas, das sie nicht weiß, und verschweigt es, als sie es weiß. Vorbild ist ein echter Fall aus Florida.
**Drei frühere Fassungen hat der Nutzer abgelehnt. Gelernt:** Sekundenweise als Fremder schauen („Wo springe ich ab?“). Unbekannte Figuren sofort mitten im Problem zeigen. Gefahr zeigen, nicht andeuten. **Fachleute müssen selbst nachsehen**, sonst fragt der Zuschauer „Warum kontrolliert der nicht?“. Wer etwas sieht, muss reagieren (Oma winkte Mia zu und merkte nichts). Türen gehen ganz auf, mit echter Öffnung und Innenraum. Wo eine Figur zuletzt war, dort muss sie auch wieder auftauchen. Am stärksten ist: Die Hauptfigur **weiß** es und schweigt, nur der Zuschauer weiß es auch, der letzte Satz lässt sie auffliegen. Das Kind darf nicht aus dem Auto hängen.

**Ersetzt – Alle filmen. Keiner hilft.** (41 s, `gaffer-video.mp4`, **nicht posten**)
Erste Fassung von Folge 4. Der Nutzer fand sie nicht packend genug: Der Titel verriet alles, Oma weinte nur, keine echte Gefahr, der Gaffer kannte Dennis nicht.

**Zurückgestellt – Opa sucht den Idioten** (36 s, `opa-video.mp4`, fertig, **nicht posten**)
Grund: Nach Folge 3 weiß Opa schon Bescheid, es fehlen Gefahr und Autobahn, Witz und Frage wiederholen sich. Die Monatskarte für den Bus kennt der Zuschauer deshalb noch nicht.

**Folge 8 – Zettel am Auto: Reicht das?** (42 s, `zettel-video.mp4`, zweite Fassung: Wettlauf gegen den Regen)
Supermarkt-Parkplatz, Regen. Oma winkt Opa rückwärts ein, KRACH: Delle in Mutters gelbem Auto. Opa will warten, Oma schreibt einen Zettel mit Nummer und Herz und sie fahren weg. Oben im Bild steht ab jetzt „Omas Nummer“, der Regen löscht eine Ziffer nach der anderen. Oma sitzt zufrieden im Auto, der Scheibenwischer geht an: „Der REGEN! Dreh UM!“ Wettlauf: Mutter zahlt schon an der Kasse, die Ampel ist ROT, noch 3 Ziffern, Oma rennt durch den Regen. Beim Ankommen ist alles weg, nur das Herz bleibt. Sie schreibt die Nummer neu, da steht Mutter hinter ihr: „Was machen SIE da?!“ Polizei: „Das ist FAHRERFLUCHT.“ Opa: „ICH bin gefahren.“ Oma: „Aber ICH hab gesagt: Fahr.“ Mia: „Das ist die Oma, die immer WINKT!“ Frage: „STRAFE FÜR OPA? JA / NEIN“.
Lehre aus der ersten Fassung (nicht spannend genug): Stehen und Reden durch einen Wettlauf ersetzen, bei dem der Zuschauer ständig sieht, wie viel noch übrig ist (`number()` in `render.py`), und zwischen Jäger und Gefahr hin- und herschneiden. Hinweise, über die man erst nachdenken muss (blaue Finger → Tinte → Regen), bremsen: lieber direkt zeigen (`wipe()` Regen und Wischer auf der Scheibe).
Auch die zweite Fassung zieht laut Nutzer nicht („херня“): Eine Delle ist zu wenig Gefahr. **Keine harten Schatten auf Gesichtern, Kleidung und Autos** (Wunsch vom Nutzer, gilt für alle neuen Folgen): `clean()` und `fill` in `src/zettel/film.js`, nur der Boden behält Schatten.

**Folge 9 – Opa wird ohnmächtig bei 130 km/h** (42 s, `lenk-video.mp4`)
Autobahn. Opa: „Mir ist schwindlig.“ Oma: „Dann halt AN! Da vorne ist eine PARKBUCHT!“ Schild P 300 m, zu spät: Sein Kopf fällt aufs Lenkrad, oben laufen die Meter bis zum Stau. Oma lenkt vom Beifahrersitz („Ich komm nicht an die BREMSE!“), der Lkw reißt den Spiegel ab. Rettung in Sicht: die Parkbucht. Dort steht ein Mann mit Reifenpanne, „Da steht EINER!“, Oma weicht aus, sein Warndreieck fliegt. Opas Fuß steht auf dem Gas. Ganz hinten im Stau sitzt ein **fremdes Mädchen** (nicht Mia): Oma winkt „Weg da!“, das Kind winkt fröhlich zurück. Finn zieht die elektrische Parkbremse und hält sie fest, Funken an der Leitplanke, 13 cm vor dem Kind steht der Wagen. Stille, Finn ruft den Notruf. Opas Finger drücken zu: „Mir war heute FRÜH schon schwindlig.“ Oma weint: „Und du sagst NICHTS?“ Frage: IST OPA SCHULD? (Fakt: Bei vielen Autos bremst die elektrische Parkbremse im Notfall, solange man den Schalter hält.)
Lehren vom Nutzer: Oma nimmt Beschwerden ernst und hilft sofort, sie sagt nie „Stell dich nicht so an“. Figuren nicht nur aus Zufall wieder auftauchen lassen. Eine Rettung, die zum Greifen nah ist und dann scheitert, trägt die Mitte.

**Noch offen, damit können wir weitererzählen:**
- **Was passiert mit Oma nach „Die hat mir gewunken“?** (Folge 7 endet mit der Anzeige-Frage, gut für einen zweiten Teil.)
- Oma hat jetzt die **Monatskarte** und will den Bus selbst fahren.
- Oma hat keinen Führerschein und fährt trotzdem.
- Der Polizist hat das Geständnis mitgehört.
- **Luca (der Gaffer) ist Dennis' Bruder.** Die beiden haben sich versöhnt. Mama hat alles live gesehen.
- Dennis hat kein Auto mehr. Oma hat ihm das Leben gerettet.

---

**Folge 10 – Opa hat Oma vergessen** (40 s, `fort-video.mp4`) – die erste reine Komödie
Oma schläft auf der Fahrt hinten unter ihrer Decke. An der Tankstelle ist sie Kaffee holen gegangen, die Decke liegt noch über Koffer und Kissen. Opa sieht im Spiegel den Hügel, flüstert „Schlaf ruhig WEITER, Hilde.“ und fährt los. Oma mit zwei Kaffee: „Herbert? HERBERT!“ Von hinten sieht nur der Zuschauer Koffer und Kissen, der Zähler läuft: **OMA FEHLT SEIT … km**. Oma hält einen stummen Biker an: „Dem blauen Auto NACH! Da sitzt ein IDIOT drin!“ Opa schleicht mit 60, damit sie weiterschläft („Ich fahr auch extra LANGSAM.“), hinter ihm hupt ein Lkw samt Schlange: „PSST! Meine Frau SCHLÄFT!“ Dann stolz: „Heute schnarchst du ja GAR nicht.“ Finn ruft an: „Opa, wo ist OMA?“ – „Leise! Die schläft HINTEN.“ – „Die hat grad von der TANKSTELLE angerufen!“ Er zieht die Decke weg: „Hilde?“ Oma klopft vom Motorrad ans Fenster: „RECHTS RAN!“ Auf dem Standstreifen hält er ihr die gefaltete Decke hin: „Ich wollte dich nicht WECKEN.“ Sie steigt wieder auf: „Fahren Sie. Er merkt's ja EH nicht.“ Zähler **OPA FEHLT SEIT 1 km**, Opa rennt mit der Decke hinterher: „Hilde? HILDE!“ Endfrage: **WER WÜRDE DICH VERGESSEN?**

**Folge 11 – Rettungsgassen-Oma fährt wieder** (44 s, `verrat-video.mp4`) – Folge von „Rettungsgasse“ und Folge 2
Einstieg mitten in der Gefahr: Das Fahrschulauto rast auf ein Mädchen zu, die Meter zählen herunter, Oma tritt Gas statt Bremse. Schnitt, „eine Woche vorher“: Jemand hat sie gemeldet, sie muss zum Eignungstest (nicht „Fahrprüfung“, das ist nur der Erwerb des Führerscheins; vom Nutzer nachgefragt). Sie verdächtigt Opa und droht. Dort erkennt sie der Prüfer: „Moment … SIE sind doch die aus der RETTUNGSGASSE!“ (Rückblende mit Originalbildern ohne Untertitel, `src/verrat/rueckblende.mp4`). Sie gibt an („Ich fahre seit 52 JAHREN“), schaut ihn an statt der Straße und tritt wieder das Gas. Das Gesicht des Mädchens, der Prüfer bremst, der Puppenwagen fliegt in Zeitlupe. „Ich hab doch GEBREMST.“ – „Nein. Das war das GAS.“ Zu Hause gesteht Finn: „Ich wollte dich nicht im RETTUNGSWAGEN sehen!“, dazu die Rückblende: Opa auf der Trage. Oma: „Das verzeih ich dir NIE.“ Sie nimmt den Autoschlüssel und geht. Draußen heult der Motor auf, Scheinwerfer streifen Finns Gesicht. Frage: „Würdest du sie NOCH MAL MELDEN?“ Der Motor am Ende geht in den Motor am Anfang über. **Offen für eine Fortsetzung:** Oma fährt ohne Führerschein, Finn weiß es.
Zweimal überarbeitet („Sekundenweise überprüfen“, „spannender, andeuten, dass es die Oma von der Rettungsgasse ist“). **Lehre:** Die größte Gefahr gehört in die erste Sekunde. Wer das Geheimnis hat, darf sich vorher nicht verraten. An die erfolgreichste Folge anknüpfen und echte Bilder daraus zeigen. Am Ende eine neue Gefahr statt eines traurigen Abschieds. Bei einem Griff prüfen, ob der Arm wirklich hinreicht.

**Folge 12 – „Muss er uns reinlassen?“** (43 s, `reinlassen-video.mp4`)
Ein echter Streit: Wer hat beim Auffahren auf die Autobahn Vorfahrt? Tante Gabi fährt, Oma hat nach dem Eignungstest keinen Führerschein mehr und kommandiert vom Beifahrersitz. Neben ihnen fährt ein weißer Transporter mit Blaulicht. Oma hat auf alles eine Ausrede: „Er kann doch SELBER die Spur wechseln!“ (Satz vom Nutzer) – Fahrer: „Ich hab VORFAHRT! Und links ist alles DICHT!“ – „Der kann ja BREMSEN!“ Links ist wegen einer Baustelle gesperrt (Schild „LINKE SPUR GESPERRT“), sonst würde er mit Blaulicht ganz links fahren (Hinweis vom Nutzer). Der Zuschauer sieht neben dem Fahrer eine Box **SPENDERHERZ – EILT SEHR!**, Oma nicht. „JETZT, Gabi! RÜBER!“ Der Transporter weicht aus und kippt um. Stille, die Box rutscht zur Kamera, eine Uhr läuft: **DAS HERZ HÄLT NOCH 38:00**. „Oma … da ist ein HERZ drin.“ Der eingeklemmte Fahrer: „Das muss nach HANNOVER! Da STIRBT sonst jemand!“ Oma nimmt die Box: „Gabi … FAHR!“ Uhr 11:40, Stau, ihre Spur endet wieder und sie haben kein Blaulicht. Oma fleht: „BITTE! Lasst uns REIN!“ Dennis: „Nix da! ICH hab Vorfahrt!“ Frage: **WÜRDEST DU PLATZ MACHEN?** Ende offen, Teil 2 möglich (kommt das Herz an?).
Erste Fassung hatte statt des Herzens Omas Einkauf im Wagen des Nachbarn; der Nutzer: „passt nicht“, es müsse spannend sein, „mit Augen der Zuschauer sehen“. **Lehre:** Kein Zufall, der nur der Geschichte dient. Beine prüfen: `crew()` blendet sie im Auto aus, wer danach draußen steht, braucht sie wieder (`put()` macht das jetzt selbst). Nach dem Unfall muss noch etwas auf dem Spiel stehen (Uhr), und Oma bekommt am Ende ihren eigenen Satz zurück.
Rechtslage für einen späteren Kommentar: § 18 Abs. 3 StVO, der Verkehr auf der durchgehenden Fahrbahn hat Vorfahrt; bei Blaulicht und Martinshorn müssen alle sofort Platz machen (§ 38 StVO). **Wünsche des Nutzers:** Opfer nicht wieder aus der Familie, kleiner Transporter statt Lkw, Organtransport mit Blaulicht, Tempo und Länge wie „Rettungsgasse“.

**Folge 13 – „Darf sie in die Rettungsgasse?“** (40,4 s, `herz-video.mp4`, achte Fassung)
Teil 2 von Folge 12. **Einstieg mit dem Unfall aus Teil 1** (echte Bilder, `memory()` in `render.py` braucht `build/reinlassen/frames`): Oma „RÜBER!“, der Transporter kippt, die Herzbox rutscht vor die Kamera, Titel DA IST EIN ECHTES HERZ DRIN! So versteht es auch, wer Teil 1 nicht kennt, und das Ende läuft in den Anfang hinein. „Fahr in die RETTUNGSGASSE, Gabi!“ – „Das ist VERBOTEN!“ – „Da STIRBT sonst jemand!“ Dennis fährt hinterher: „Wenn DIE das darf, darf ich das AUCH!“ Motorradpolizist: „Wir haben ein HERZ dabei!“ – „Das haben wir ALLE.“ Er sieht die Box: „Fahren Sie mir HINTERHER!“ Dennis will mit: „SIE nicht!“ „PLATZ DA!“, eine Autotür geht auf, Vollbremsung, Oma erwischt die Box am Griff. MHH Hannover (Wunsch vom Nutzer) bei 1 MINUTE. Oma rennt: „Wo ist der OP?“ Ärztin: „Hoffentlich nicht zu SPÄT!“ 5 STUNDEN SPÄTER, SCHLÄGT ES NOCH? „Es SCHLÄGT!“ In den Jubel hinein der Polizist: „Und jetzt zum UNFALL. Wer ist SCHULD?“ Gabi: „SIE hat RÜBER gerufen!“ Oma: „Und SIE ist GEFAHREN!“ Beide stehen sich gegenüber, der Polizist dazwischen (`duel()`), **nichts wird aufgelöst**: WER IST SCHULD? OMA / GABI.
**Lehren:** Teil 2 muss ohne Teil 1 verständlich sein. Fragen der Figuren auf Logik prüfen (falsch war: Polizist fragt „Wer ist GEFAHREN?“, obwohl er Gabi am Steuer gestoppt hat). Jede Nebenfigur braucht einen Abschluss (Dennis). Sätze über frühere Folgen am Skript prüfen (falsch war: „von der Straße gedrängt“). **Abgelehnt vom Nutzer:** das Herz ist für Dennis' Mama („aus dem Finger gesaugt“: keine Zufälle, die nur der Rührung dienen), „Und du wolltest uns nicht reinlassen“, Oma auf dem Polizeimotorrad („soll ans echte Leben angelehnt sein“), Streit um Gabis Bußgeld (nur Gerede). Dennis trägt hier keine Kopfhörer (`userData.phones`). **Schwach:** In echt würde die Polizei die Box wohl selbst übernehmen, und Angehörige erfahren normalerweise nichts über ein Spenderorgan.

### Folge 13 NEU – „Ausfahrt verpasst!“ ✅ fertig (`src/abfahrt/`, `abfahrt-video.mp4`, 44,1 s)
Der Nutzer fand die achte Fassung zu lahm (02.01.2027): mehr Action, sie verpassen die Ausfahrt und setzen auf der Autobahn zurück; am Ende sah man Omas Beine nicht.
**Wo man bei der achten Fassung wegwischt:** 7,7–10,4 s Dennis redet; 12–17,6 s das Auto steht, der Polizist löst das Problem; 19–24 s Eskorte ohne Gegner; 28–33 s Flur und Warten; 33–40 s Streit im Stehen. Entfällt alles.

| Zeit | Bild | Text |
|---|---|---|
| 0–2 | Vollgas, Herzbox auf Omas Schoß, das Schild MHH HANNOVER und die Ausfahrt fliegen vorbei. Titel AUSFAHRT VERPASST! | Finn: „Gabi! Das war unsere AUSFAHRT!“ |
| 2–5 | Vollbremsung auf den Standstreifen, Box fliegt, Oma fängt sie. Uhr NOCH 6 MINUTEN | Finn: „Die nächste kommt in 14 KILOMETERN!“ |
| 5–8 | Oma dreht sich um, blickt zur Ausfahrt 200 m hinter ihnen. Blitz: der Unfall aus Folge 12 (1 s) | Oma: „Dann fahr ZURÜCK!“ Gabi: „Auf der AUTOBAHN?!“ Oma: „Da STIRBT sonst jemand!“ |
| 8–14 | Rückwärtsgang. Autos schießen hupend vorbei, Spiegel ab. Zähler 200, 120, 60 m | Gabi: „Ich seh NICHTS!“ Oma: „LINKS! Das ANDERE Links!“ |
| 14–19 | Liegengebliebenes Auto auf dem Standstreifen: sie müssen auf die Fahrspur. Motor geht aus. Ein Lkw kommt. Musik aus (Schock) | Finn: „Da steht ein AUTO, Gabi!“ … „Gabi … ein LKW!“ |
| 19–23 | Finn hält die Box ans Heckfenster, der Fahrer sieht das Herz, Vollbremsung, der Lkw stellt sich quer. Zentimeter. Stille. | Fahrer: „Ich mach DICHT! FAHRT!“ |
| 23–28 | Reifen quietschen, Ausfahrt, vor der Klinik Stau. Oma steigt aus und rennt mit der Box (ganze Figur, beide Beine). Uhr 0:30 | Oma: „Ich LAUFE!“ |
| 28–31 | Türen auf, Ärztin greift die Box, Schnitt: Monitor, Linie flach … Ausschlag | Ärztin: „Es SCHLÄGT!“ |
| 31–38 | In den Jubel: Polizist mit Foto des Autos. Gabi wird blass, Oma tritt vor sie (ganze Figur) | Polizist: „WER ist rückwärts gefahren?“ Oma: „ICH!“ – „Sie haben doch gar KEINEN Führerschein!“ Oma: „Eben! Den kann mir KEINER wegnehmen!“ |
| ab 36 | STRAFE FÜR OMA? JA / NEIN | |

**Logik:** Der Polizist kennt nur das Foto, deshalb darf er nach dem Fahrer fragen. Oma schützt Gabi, zum ersten Mal schiebt sie die Schuld nicht weg. Kommentar: Rückwärtsfahren auf der Autobahn ist verboten (§ 18 Abs. 7 StVO). Vor dem Posten Bußgeld prüfen.
**Beine:** Im alten Schluss schnitt das Bild die Füße ab, und die Schrift lag auf den Schuhen. Neu: Im Schluss stehen alle vier vom Kopf bis zu den Schuhen im Bild, die Frage steht oben über den Köpfen.
**Nach der ersten Fassung selbst verbessert:** Rückwärtsfahrt in zwei Blicken (einer von oben auf den Gegenverkehr), abgerissener Spiegel fliegt sichtbar, Meterzähler springt nicht mehr zurück, Finns Gesicht und die Schrift auf der Box sind im Heckfenster gleichzeitig zu sehen, Stau vor der Klinik sichtbar, Knie geht beim Rennen nicht durch den Rock.
**Vom Nutzer gefragt:** „Haben sie das stehende Auto berührt?“ Man sah es nicht, und der Wagen war beim Ausweichen falsch herum gedreht (beim Rückwärtsfahren zeigt das Heck in die Fahrtrichtung: `yaw = atan(dx/dz)`). Jetzt sieht man von schräg oben, dass sie mit etwa 40 cm vorbeikommen. **Lehre:** Knappes Vorbeifahren so zeigen, dass die Lücke im Bild ist. `node abstand.mjs` (in `src/abfahrt/`) prüft jedes Bild auf Berührungen zwischen Autos, Lkw und Leitplanke.
**Zweite Korrektur:** Finn ruft jetzt Gabi, nicht Oma, denn Gabi fährt (Nutzer: „Da steht ein Auto, GABI“). **Lehre:** Bei jedem Satz prüfen, wer angesprochen wird und wer handeln kann. Beim „FAHRT!“ stand der Lkw direkt hinter ihnen im Weg; jetzt sperrt er quer beide Spuren, der Standstreifen ist frei, und Gabi setzt sofort zurück.
**Dritte Korrektur, Schilder:** „Nächste Ausfahrt 14 km“ gibt es auf der Autobahn nicht (vom Nutzer bemerkt). **Lehre:** Nur echte Verkehrszeichen zeigen. An der Ausfahrt Wegweiser mit Pfeil und klein „Ausfahrt“ (Zeichen 333), danach die Entfernungstafel mit Orten und Kilometern (Zeichen 453: Hamburg 135, Soltau 60, Mellendorf 14; Kilometer ungefähr, Reihenfolge „nächster Ort unten“ nicht an der Vorschrift geprüft). Hinter der Ausfahrt darf über der Straße nicht mehr „Hannover“ stehen: jetzt Hamburg/Bremen, A 7.
**Technik:** neue Stimmen 752 Credits (602 und 150 für die drei Sätze an Gabi). Die Wortzeiten von ElevenLabs stimmen am Anfang nicht, wenn eine Regieanweisung davor steht: mit der Lautstärke prüfen, sonst fehlt das erste Wort. `shots.js` ändern, dann `build.py`; siehe `src/abfahrt/README.md`. Kein Schlag (`bang`) auf „DICHT“: Er verdeckte das D, Whisper hörte „nicht“.

## 4. Der Ablauf einer Folge

Ziel: **35 bis 45 Sekunden**, nie länger als 45.

| Zeit | Was passiert | Gefühl |
|---|---|---|
| 0–2 s | **Hook:** größter Moment sofort im Bild, Oma sagt etwas völlig Falsches, dicker Titel | „Was macht die da?!“ |
| 2–8 s | Finn warnt, Oma hat eine Ausrede | Lachen |
| 8–15 s | Gefahr kommt näher, Uhr oder Countdown läuft | Wut, Spannung |
| **15–18 s** | **Der Schock:** ein Bild ändert alles. Musik aus. | Gänsehaut |
| 18–28 s | Folgen, fast ohne Worte: Zeitlupe, Herzschlag, ein kleiner Gegenstand | Mitleid |
| 28–37 s | Erlösung und **Pointe in einem Satz** | Lachen |
| letzte 3 s | Frage groß im Bild, auf die jeder sofort eine Antwort hat | Kommentieren |

**Checkliste vor dem Rendern**
- [ ] Versteht man die erste Sekunde auch **ohne Ton**?
- [ ] Kommt der Schock spätestens bei Sekunde 18?
- [ ] Sind Gesichter, Hände und Texte frei vom **Rand** (x 60–940, y 130–1600)?
- [ ] Hat jeder Gegenstand einen Grund? Erkennt man ihn sofort?
- [ ] Würde ein echter Mensch das so sagen und tun?
- [ ] Passt Omas Satz zu ihr (ahnungslos, nicht gemein)?
- [ ] Ist die Frage am Ende mit einem Wort zu beantworten, höchstens 3–4 Wörter lang und **mindestens 2 Sekunden** zu sehen?
- [ ] Zeigt jedes Gesicht ein klares Gefühl (Mund, Brauen, Augen, Tränen)?
- [ ] Kein Blut, niemand stirbt, Gefahr wird nicht als cool gezeigt.

---

## 5. Zahlen und was wir daraus lernen

| Folge | Länge | Stand | Aufrufe | Ø Wiedergabe | Ganz geschaut | Likes | Komm. | Geteilt | Gespeichert | Neue Follower |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 Rettungsgasse | 44,7 s | nach gut 4 Std. | 20.000 | 20,6 s (46 %) | 22,28 % | 685 | 36 | 19 | 81 | 27 |
| 2 Rettungsgasse | 44,7 s | nach 38 Std. | 124.600 | 22,4 s (50 %) | 26,52 % | 5.505 | 123 | 124 | 491 | 110 |
| 3 Oma braucht die Rettungsgasse | 50,6 s | nach 21 Std. | 22.600 | 25,1 s (50 %) | 21,08 % | 1.039 | 32 | 17 | 86 | 14 |
| 2 Rettungsgasse | 44,7 s | Angabe vom Nutzer, 27.12. | 150.000 | | | | | | | |
| 3 Oma braucht die Rettungsgasse | 50,6 s | Angabe vom Nutzer, 27.12. | 26.000 | | | | | | | |
| 4 Er filmt. Und weiß nicht, wen. | 47,7 s | nach einem Abend; Explosion bei 1,5 s, Schock bei 13 s | 300 | | | | | | | |
| 4 Er filmt. Und weiß nicht, wen. | 47,7 s | Angabe vom Nutzer, 28.12. | 400–500 | | | | | | | |
| 5 Der falsche Enkel | 47,7 s | gepostet 28.12. um 11 Uhr, Schock („HINTER DIR.“) bei 26 s, Flucht bei 30 s, „Das war für ERNA“ bei 33 s, Auflösung bei 35 s, „Meine Oma“ ruft an bei 40 s | | | | | | | | |
| 5 Der falsche Enkel | 47,7 s | Angabe vom Nutzer, 28.12., am selben Tag | 600 | | | | | | | |
| 6 Rot. Und hinter dir Blaulicht! | 43,9 s | noch nicht gepostet, Uhr ab 3 s, Scooter bei 8,5 s, „Vor drei Monaten“ bei 13,5 s, Vollgas bei 20,6 s, Blitz bei 21,5 s, Blitzerfoto bei 22,2 s, Unfall bei 24 s, Handy mit „Mama“ bei 25,8 s, Augen auf bei 37,6 s, Blitzerfoto mit Frage ab 40,8 s | | | | | | | | |
| 7 Da ist KEINER drin! | 45 s | noch nicht gepostet, FALSCHPARKER ab 0 s, Abschleppwagen fährt los bei 6,3 s, Mia wacht auf bei 7,4 s, Oma sieht sie bei 9,9 s, „Nichts.“ bei 12,2 s, Tür springt auf bei 20,5 s, Stiefel bei 22,2 s, ANHALTEN bei 23,7 s, KIND drin bei 25,3 s, leerer Sitz bei 29,4 s, „Mama?“ bei 31,2 s, „Die hat mir gewunken“ bei 39,3 s, GESEHEN?! bei 40,9 s, Oma mit Tränen in den Augen ab 42,7 s, Frage ab 43,3 s | | | | | | | | |
| 6 Rot. Und hinter dir Blaulicht! | 43,95 s | gepostet 28.12. 18:03, nach etwa 25 Std. (Bild vom Nutzer) | 13.700 | 23,4 s (53 %) | 34,86 % | 365 | 44 | 16 | 58 | 10 |
| 7 Da ist KEINER drin! | 44,74 s | gepostet 29.12. 18:11, nach 56 min (Bild vom Nutzer, zu früh für ein Urteil) | 281 | 22,0 s (49 %) | 27,87 % | 6 | 0 | 1 | 0 | 0 |
| 8 Zettel am Auto: Reicht das? | 42,0 s | zurückgestellt (Nutzer: fesselt nicht), nicht posten, Knall bei 0,9 s, Nummer verschwindet ab 8,6 s, Scheibenwischer bei 10 s, Ampel ROT bei 15,7 s, letzte Ziffer bei 21 s, „Was machen SIE da?!“ bei 23,5 s, FAHRERFLUCHT bei 31,5 s, Frage ab 40 s | | | | | | | | |
| 9 Opa wird ohnmächtig bei 130 km/h | 42,07 s | gepostet 30.12. 17:46, nach 1 Std. 39 min (Bild vom Nutzer, zu früh für ein Urteil); Schild P bei 2,4 s, Kopf aufs Lenkrad bei 3,9 s, Spiegel ab bei 9,2 s, „Da steht EINER!“ bei 12,1 s, Stau bei 14,6 s, Kind winkt bei 18,4 s, Parkbremse bei 24 s, Stillstand bei 29,6 s, Augen auf bei 35,5 s, Frage ab 40 s | 286 | 21,6 s (51 %) | 32,88 % | 3 | 0 | 1 | 1 | 1 |
| 10 Opa hat Oma vergessen | 40,7 s | noch nicht gepostet; Frage an dieses Video: Bringt etwas Lustiges, das man dem Partner schickt, mehr Teilen und Likes als die Notfälle (Folge 9: 1,0 % Likes)? |
| 12 Muss er uns reinlassen? | 43,07 s | gepostet, laut Nutzer „läuft gut“, Zahlen fehlen noch |
| 13 Darf sie in die Rettungsgasse? | 40,4 s | Teil 2, achte Fassung: Unfall als Einstieg, Polizei-Eskorte, MHH Hannover, Oma oder Gabi schuld, noch nicht gepostet |
| 13 neu: Ausfahrt verpasst! | 44,1 s | noch nicht gepostet; ersetzt „Darf sie in die Rettungsgasse?“. Ausfahrt verpasst bei 0,9 s, Vollbremsung 1,8 s, „ZURÜCK!“ 5,2 s, Rückwärtsgang 8,8 s, Spiegel ab 13,5 s, knapp am Pannenauto vorbei 16,2 s, Lkw 19,5 s, Stille 23,4 s, „FAHRT!“ 25,8 s, Herz schlägt 32,3 s, Polizist 34,5 s, „ICH!“ 36,6 s, Frage 41,2 s |
| Opa sucht den Idioten | 35,6 s | zurückgestellt, nicht posten | | | | | | | | |

**Folge 4 lief sehr schlecht (300 am ersten Abend).** Woran es lag, wissen wir ohne die Absprungkurve nicht. Vermutung: Oma ist nicht die Hauptfigur, es fehlt ihr Fehler, über den man streitet. Deshalb Folge 6 (Wunsch vom Nutzer): nicht auf der Autobahn, Oma und Opa im Mittelpunkt, eine Zwickmühle, die jeder Autofahrer kennt. Erst nach 24–48 Stunden urteilen, Folge 2 kam auch erst nach 13 Stunden in Fahrt.

**Folge 5 lief ebenfalls schwach (600 am selben Tag), obwohl Oma die Hauptfigur ist.** Die Vermutung „Folge 4 scheiterte, weil Oma nur Nebenfigur war“ reicht also nicht. Erst Absprungkurve und Zuschauerquelle von Folge 2, 4 und 5 vergleichen, dann neu bauen. Wunsch vom Nutzer: nicht jedes Mal „Oma blockiert etwas“.

**Vergleich Folge 2 und 3:** Beide werden im Schnitt zur Hälfte geschaut, die längere aber seltener bis zum Ende (21 statt 26,5 %). Die zweite große Welle kam bei Folge 2 erst nach etwa 13 Stunden. Länge ist nur ein möglicher Grund, Thema und Hook sind auch verschieden.

**Meine Deutung (eine Folge ist noch kein Beweis):**
1. **Der Schock kommt etwas spät.** Im Schnitt wird 20,6 Sekunden geschaut, „Das ist Opas Auto“ kommt erst ab Sekunde 19,5. Viele sind da vermutlich schon weg. Deshalb nächstes Mal: Schock bei 15–18 s, Video 35–40 s.
2. **Gespeichert wird viermal so oft wie geteilt** (81 zu 19). Zum Teilen braucht es einen Grund: „Das ist genau MEINE Oma.“
3. **36 Kommentare sind ausbaufähig.** Die Frage am Ende noch einfacher machen, als Entscheidung: A oder B.

**Ab Folge 3 fest eingeplant (Wunsch vom Nutzer):** Hook mit drei Schnitten in den ersten 2 Sekunden. Harter Schnitt direkt nach der Pointe, kein Ausklang; die Frage steht schon auf der Pointe, und das Ende springt nahtlos an den Anfang. Die Schlussfrage bleibt 2–2,5 Sekunden stehen (Folge 3: „Verzeihst du Oma? JA / NEIN“).

**Ab Folge 4 (Wunsch vom Nutzer: „wie unter Hypnose bis zum Ende“):**
- Mit dem Höhepunkt anfangen, dann zurückspulen („24 Sekunden vorher“).
- Eine sichtbare Uhr läuft in Echtzeit bis zum Knall.
- Der Schock trifft die Figur persönlich (Bruder, nicht Fremder).
- Nach dem Knall kurz offen lassen, ob alle leben. Dann ein echter Gefühlsmoment und ein letzter Satz, der den Zuschauer selbst trifft.
- **Kein Witz direkt nach einem ernsten Höhepunkt.** Die Fassung mit „Sitzheizung“ und „Hast du mich GEFILMT?“ fand der Nutzer an der Stelle unpassend.
- **Erst bangen, dann erlösen.** Nach dem Knall ein paar Sekunden Angst (Herzschlag wird langsamer, Stille, Erinnerung), bevor jemand aufwacht. Umarmungen immer mit beiden Armen von beiden Seiten: `hug()` in `src/bruder/film.js`.
- **Jede Handlung braucht einen Grund.** Der Nutzer fragt nach: Warum die Scheibe, wenn die Tür aufgeht? Warum schaut Mama zu? Vor dem Bauen jede Szene mit „Warum macht er das?“ prüfen, keine Zufälle.
- **Nichts sinkt in den Boden, Hände bleiben am Griff.** `plant()` stellt Füße fest auf die Straße, `grasp()` schließt Hände um einen Punkt, `yank()` Oma am Türgriff (alles `src/bruder/film.js`). Dort auch `tumble()` Sturz durch die Druckwelle und `cpr()` Herzdruckmassage (Hände übereinander, Brustmitte, 110 pro Minute). `kreuz.py` meldet auch das (`low`, `miss`).
- **Arme nie kreuzen.** `hands[0]` ist die linke, `hands[1]` die rechte Hand, vom Körper aus gesehen. `frame()` in `src/bruder/film.js` meldet gekreuzte Arme, Auswertung: `python3 src/serie/kreuz.py <Bilderordner>` (muss nur die Bilderzahl zeigen).
- **Hände müssen wirklich anfassen.** Der Nutzer will es so realistisch wie möglich: Finger am Griff, Körpergewicht beim Ziehen, Türen drehen am Scharnier, Augen öffnen langsam mit Blinzeln. Hilfen in `src/bruder/film.js`: `haul()`/`swing()` (Tür), `clamp()`/`regrip()` (Arme greifen).

- **Länge höchstens 45 s** (Wunsch vom Nutzer seit Folge 6, vorher 48): Folge 4 von 58 auf 48 s gekürzt, Zwischenszenen meist 1–2,5 s.
- **Schlussfrage als Auswahl A/B/C**, bei der man sich uneinig ist (Folge 4: „Strafe für Gaffer?“). Dieselbe Frage als Kommentar anpinnen.

**Nach jeder Folge eintragen:** Werte nach 24 Stunden und nach 7 Tagen. Am wichtigsten ist die Kurve, an welcher Sekunde die Leute abspringen.

---

## 6. Nächste Folgen, fertig ausgedacht

### Folge 4 – „Alle filmen. Keiner hilft.“ ✅ ersetzt durch „Er filmt. Und weiß nicht, wen.“ (`src/bruder/`, Text in `script.py`)
*Das Drehbuch kennt der Nutzer schon und findet es interessant. Etwa 45 s. Dennis lachte in Folge 3 über Omas Video, jetzt wird er selbst gefilmt, und sie rettet ihn.*

| Zeit | Bild | Text |
|---|---|---|
| 0–3 s | Dennis' rotes Auto qualmt, er ist eingeklemmt. Ringsum nur Handys. Titel: ALLE FILMEN. KEINER HILFT. | Oma: „Warum hilft denn KEINER?!“ |
| 3–9 s | Ein Gaffer drängt sich vor, die Uhr läuft. | Gaffer: „Leute, ich bin LIVE! 5.000 Zuschauer!“ |
| 9–15 s | Oma rennt zum Auto, er steht im Weg. | Oma: „Weg da!“ Gaffer: „Oma, du stehst im Bild!“ |
| 15–19 s | **Schock:** Kommentar im Livestream von „Dennis' Mama“, nur als Text im Bild. Musik aus. | „Das ist mein Sohn. Bitte hilf ihm.“ |
| 19–27 s | Das Handy sinkt. Er hilft, dann alle. Sie ziehen Dennis heraus. | Gaffer: „Handys WEG! Helft mit!“ |
| 27–36 s | Oma hält Dennis' Hand, er öffnet die Augen. | Dennis: „Sie sind doch … die blöde Oma.“ Oma: „Ja. Die bin ich.“ |
| 36–45 s | Einer filmt immer noch. Der Polizist tippt ihm auf die Schulter. | Polizist: „Lächeln. Jetzt sind SIE im Bild.“ |

- **Frage:** HANDY WEG FÜR GAFFER? JA / NEIN (mindestens 2 s, harter Schnitt)
- **Logik:** Herausziehen nur, weil das Auto qualmt und zu brennen droht, das muss man sehen. Kein Blut.
- **Fakt:** Hilflose Menschen zu filmen, kann nach § 201a StGB bis zu 2 Jahre Haft oder eine Geldstrafe bringen.
- **Vorhanden:** `src/platz/` (Autobahn, rotes Auto HH DE 77, Rettungswagen, Handy mit Bild), `wreck()` und `smoke()` in `src/gasse/extra.js`, Figuren aus `figuren.js`
- **Neu zu bauen:** Gaffer (feste neue Figur, auch in `FIGUREN.md` und `figuren.js` eintragen), Zuschauer mit Handys, Livestream-Oberfläche
- **Stimmen:** Dennis und Polizist haben dieselbe Stimme, der Polizist bekommt die tiefere Fassung. Für den Gaffer eine eigene Stimme suchen. Grob 500 bis 600 Credits.

### Für später – „Keiner fährt diesen Bus“ (Drehbuch, zurückgestellt)
*Grund: Zum vierten Mal würde man bangen, ob jemand überlebt, und Omas Führerschein war schon oft Thema.*
*Etwa 46 s. Spielt in der Stadt, nicht auf der Autobahn (Hinweis vom Nutzer: Eine Monatskarte gilt für den Stadtbus). Kein Zurückspulen wie in Folge 4: Die Gefahr ist schon im ersten Bild da. Statt einer Uhr läuft ein Meterzähler bis zur Haltestelle.*

| Zeit | Bild | Text |
|---|---|---|
| 0–2 s | Stadtbus auf einer steilen, verschneiten Straße bergab, der Fahrer kippt aufs Lenkrad. Oma in der ersten Reihe fallen Handy und Monatskarte runter. Titel: KEINER FÄHRT DIESEN BUS. | Dennis: „Der Fahrer ist BEWUSSTLOS!“ |
| 2–5 s | Der Bus streift fast parkende Autos, Oma springt auf und greift ins Lenkrad. Zähler: HALTESTELLE IN 400 m. | Oma: „Ich hab ihn!“ |
| 5–10 s | Streit. Groß im Bild: OMA FÄHRT. OHNE FÜHRERSCHEIN. | Luca: „Du hast KEINEN Führerschein!“ Oma: „Und ER kein Bewusstsein!“ Dennis: „Lass sie! Sie hat mich GERETTET!“ |
| 10–12 s | Nah: Der schwere Schuh des Fahrers drückt aufs Gas. Der Bus wird bergab immer schneller. | Dennis: „Sein Fuß steht auf dem GAS!“ |
| 12–16 s | **Schock:** Am Boden läuft Omas Anruf noch: OPA HERBERT. Daneben die Karte, handschriftlich: „Für Hilde. Damit du sicher ankommst. Dein Herbert ❤“. Musik aus. | Opa: „Hilde? Ich steh schon an der Haltestelle. Ich hol dich ab.“ |
| 16–18 s | Oma hebt langsam den Blick. Unten am Berg, in der Kurve, steht Opa allein im Laternenlicht, mit dem Rücken zum Bus. | Oma: „Herbert … geh da WEG!“ |
| 18–23 s | Opa hält das Handy ans Ohr. Luca will filmen, sieht Dennis an und lässt es fallen. Die Brüder zerren den Fahrer vom Pedal. 120 m. | Opa: „Was? Ich versteh dich so schlecht!“ Luca: „ZIEH, Dennis!“ |
| 23–27 s | Oma steht mit beiden Füßen auf der Bremse, der Bus rutscht auf dem Eis: 40, 20, 10. Opa dreht sich um, Scheinwerfer im Gesicht. Oma reißt das Lenkrad zum Schneehaufen, alles weiß. | Oma: „HERBERT!“ |
| 27–31 s | Stille. 0 m. Der Schnee legt sich, die Haltestelle ist leer. Im Schnee liegt nur ein Handschuh. | Oma: „Herbert? … Sag doch was.“ |
| 31–37 s | Hinter dem Schneehaufen steht Opa auf, voller Schnee, den zweiten Handschuh in der Hand. Er zieht ihr beide über die zitternden Hände, sie fällt ihm in die Arme. | Opa: „Du hast deine Handschuhe vergessen.“ |
| 37–43,5 s | Der Fahrer ist wach und wird versorgt. Der Polizist steht in der Bustür, Oma zeigt stolz die Karte. Der Polizist schaut langsam zum Lenkrad. | Polizist: „Ihren Führerschein, bitte.“ Oma: „Ich fahr doch gar nicht mehr!“ Opa: „Die Karte war für HINTEN, Hilde.“ |
| 43,5–46 s | Oma guckt ertappt in die Kamera. Harter Schnitt. | Frage im Bild |

- **Frage (auch anpinnen):** FAHRTEST AB 70? JA / NEIN
- **Kommentar zum Anpinnen:** „Oma ist mal falsch herum auf die Autobahn gefahren. Heute hat sie einen ganzen Bus gerettet. Pflicht-Fahrtest ab 70: JA oder NEIN?“ Freundlich auf beide Seiten antworten.
- **Logik:** Dennis fährt Bus, weil sein Auto explodiert ist, Luca begleitet ihn. Den Führerschein hat Oma seit Folge 1 nicht mehr, sie fährt nicht mehr Auto, Opa hat ihr die Monatskarte geschenkt. Opa holt sie wegen der vergessenen Handschuhe an ihrer Haltestelle ab, der Bus muss also genau dorthin. Er hört den Bus nicht: Rücken zur Straße, Handy am Ohr. Oma telefoniert schon vor dem Unfall mit ihm. Bremsen geht erst, wenn der Fuß vom Gas ist, danach rutscht der Bus auf dem Eis. Der Polizist kommt wegen des Unfalls.
- **Aus Folge 4:** Luca lässt das Handy fallen („Nie wieder“), die Brüder ziehen diesmal gemeinsam.
- **Vorhanden:** alle Figuren außer dem Fahrer, Bäume, Schnee, Autos.
- **Neu zu bauen:** Stadtstraße am Berg mit Häusern und Laternen, Haltestelle, Bus innen und außen, Busfahrer (stumm), Pedale, Schneehaufen, Handschuhe, Monatskarte.
- **Vor dem Posten prüfen:** Fahren ohne Führerschein im Notfall (§ 34 StGB), aktuelle Regeln zu Fahrtests für Ältere.

### Folge 5 – „Der falsche Enkel“ ✅ fertig (`src/enkel/`)
*Erstes Drehbuch, danach umgebaut (Liste, Erna, zwei Teller, Flucht, „Das war für ERNA“), Endfassung steht in Abschnitt 3. Zum Teilen gemacht. Der Zuschauer glaubt, er wüsste mehr als Oma. In Wahrheit weiß Oma mehr als er. Finn wird deshalb bis zur Auflösung nicht gezeigt.*

| Zeit | Bild | Text | Der Zuschauer denkt |
|---|---|---|---|
| 0–3 s | Geteiltes Bild: oben Oma erschrocken am Telefon, unten der Betrüger im Auto. Er schluchzt in den Hörer und grinst dabei. Titel: DIESER ANRUF KOSTET OMA 20.000 €. | Betrüger: „Oma … ich bin's! Ich hatte einen UNFALL!“ | „Der grinst ja! So ein Schwein.“ |
| 3–6 s | Oma steht auf, er hält den Hörer zu und lacht. | Oma: „Finn?! Bist DU das?“ Betrüger: „Ja, Oma! Ich bin Finn!“ | „Oma, du hast ihm den Namen verraten!“ |
| 6–10 s | Oma hat Tränen in den Augen. | Betrüger: „Ich brauch 20.000 Euro. Sonst muss ich ins GEFÄNGNIS!“ Oma: „Mein armer Junge!“ | „Leg auf!“ |
| 10–14 s | Oma nimmt die alte Keksdose vom Schrank, darauf „Für Finns Hochzeit“. | Betrüger: „Mein Freund holt es ab. Und sag es KEINEM!“ | „Nicht DAS Geld!“ |
| 14–17 s | Opa steht in der Tür, Oma versteckt die Tasche hinter dem Rücken. | Opa: „Hilde, wer war das?“ Oma: „Niemand.“ | „Sag es ihm doch!“ |
| 17–22 s | EINE STUNDE SPÄTER. Es klingelt. Derselbe Mann mit Kapuze. Oma hält die Tasche fest, er reißt sie ihr weg. | Oma: „Geht es meinem Finn gut?“ Betrüger: „Ja, ja. Her damit!“ | Wut, Mitleid |
| 22–26 s | **Schock:** Am Auto reißt er die Tasche auf, Musik aus. Drin: ein Stück Kuchen und ein Zettel in Omas Schrift: „HINTER DIR.“ | – | „WAS?!“ |
| 26–29 s | Er dreht sich langsam um. Blaulicht, der Polizist, daneben der Dackel. | Polizist: „Guten Abend.“ | Jubel |
| 34–38 s | Rückblende zum Anruf, die Kamera schwenkt weiter: Finn saß die ganze Zeit neben Oma und aß Kuchen. Oma zwinkert, Finn wählt 110. | Oma: „Mein Finn sitzt neben mir, junger Mann.“ | „Sie wusste es von ANFANG AN!“ |
| 38–39 s | Erna hat ihr Geld wieder und umarmt Oma. | – | Erleichterung |
| 39–45 s | Der Betrüger trotzig in Handschellen, sein Handy klingelt. Der Polizist hält es hoch: „Meine Oma ❤️“. Er weint, diesmal echt, und schaut zu Boden. | Polizist: „Ihre Oma. Soll ICH's ihr sagen?“ | „Er hat selbst eine Oma …“ |
| 45–48 s | Das Handy klingelt weiter: grün JA, rot NEIN. | Frage im Bild | „Meine Oma? Niemals!“ oder „Oh je …“ |

- **Frage:** WÜRDE DEINE OMA DARAUF REINFALLEN? JA / NEIN
- **Kommentar zum Anpinnen:** „Würde deine Oma darauf reinfallen? Oder hat sie so einen Anruf schon mal bekommen? Erzähl 👇 Wichtig: Im echten Leben sofort auflegen, 110 anrufen, den Enkel unter seiner bekannten Nummer zurückrufen und nie Geld übergeben. Schick das deiner Oma ❤️“
- **Logik:** Der Betrüger lässt Oma den Namen selbst sagen (echte Masche). Er kommt selbst und gibt sich als Freund aus, deshalb nur eine neue Stimme. Oma und Finn haben sofort die Polizei gerufen, in der Stunde bis zur Abholung wartet sie schon draußen. Opa ist nicht eingeweiht, seine Frage ist echt. Omas Tränen sind gespielt, das zeigt die Rückblende.
- **Vorhanden:** Wohnzimmer, Haustür, Tisch, Dackel (`src/opa/room.js`), Oma, Opa, Finn, Polizist.
- **Neu zu bauen:** Betrüger (feste neue Figur und Stimme), geteiltes Bild, Telefon, Keksdose, Tasche, Zettel, Kuchen, Straße vor dem Haus mit Blaulicht.
- **Geprüft (27.12.2026):** auflegen, 110 selbst wählen, Enkel unter bekannter Nummer anrufen, nie Geld übergeben, nie den Namen raten.

### Folge 8 – „Opa gegen den Drängler“
*Erst wütend auf den Drängler, dann schämt man sich.*

- **Titel im Bild:** OPA LÄSST IHN NICHT VORBEI
- **Hook:** Lichthupe, ein Sportwagen klebt an Opas Stoßstange. Opa: „Der kann mich mal. ICH fahr 100.“
- **Wut:** Oma winkt dem Drängler extra freundlich. Er hupt, er schreit etwas, man hört es nicht.
- **Schock:** An der Ampel hält er neben ihnen. Auf der Rückbank: eine Frau in den Wehen.
- **Pointe:** Opa: „Hinter mir her!“ und fährt vor. Im Krankenhaus zeigt der Vater das Baby: „Er heißt Herbert.“ Oma: „Gott sei Dank war’s ein Junge.“
- **Frage:** HÄTTEST DU PLATZ GEMACHT?
- **Neu zu bauen:** Sportwagen, Paar, Baby

---

## 7. Ideenspeicher

| Idee | Hook | Pointe | Frage |
|---|---|---|---|
| **Oma blockiert die 112** (vor dem 31.12. posten, Vorschlag für Folge 7) | Silvester, Oma ruft die 112: „Die Nachbarn böllern so LAUT!“ Opa liegt im Keller, Hand am Herz, alle Leitungen belegt. Uhr: OPA WARTET. | Die Sanitäter klingeln. Oma: „Na endlich! Die Böller sind da DRÜBEN!“ – „Wir kommen zu Ihrem MANN.“ | Strafe für falsche Notrufe? |
| **60 Jahre unfallfrei. Bis heute.** | Opa verwechselt vor dem Café Gas und Bremse. | Am Tisch saß eben noch Oma, jetzt liegt da nur ihre Brille. | Führerschein mit 75 abgeben? |
| **„Sie sehen doch GESUND aus!“** | Oma schreit einen jungen Mann auf dem Behindertenparkplatz an. | Er zieht wortlos das Hosenbein hoch: Prothese. | Hättest du was gesagt? |
| **„Nur zwei Minuten!“** | Opa parkt in der Feuerwehrzufahrt. | Es brennt bei ihm zu Hause, die Feuerwehr schiebt sein Auto weg. | Wer zahlt das Auto? |
| **Silvester** (vor dem 31.12. posten) | Alle betrunken, das Taxi kommt nicht. Oma: „ICH bin nüchtern!“ Finn: „Und hast keinen Führerschein!“ | Das Taxi kommt doch. Am Steuer: der Polizist, Nebenjob. „Einsteigen, Hilde. Hinten.“ | Wer fährt bei euch? |
| **Oma vergessen** | Opa fährt von der Raststätte los. Nach 50 km: „Hilde? … HILDE?!“ | Ein Lkw überholt. Am Beifahrerfenster: Oma, sie winkt. | Wen habt ihr mal vergessen? |
| **Blitzer** | Oma fährt fünfmal durch denselben Blitzer und lächelt. | „Ich brauch doch ein neues Passfoto!“ | Dein schlimmstes Blitzerfoto? |
| **Falsch getankt** | „OMA, STOPP! Das ist DIESEL!“ Zeitlupe, letzter Tropfen. | Dennis kommt vom Klo: Es ist SEIN Auto. | Schon mal passiert? |
| **Der letzte Anruf** | Dennis tippt am Steuer. Nachricht von Oma: „Fahr vorsichtig, mein Junge.“ | Vollbremsung, Stille. Später an der Tür: „Bin da, Oma.“ | Wem schreibst du „Bin da“? |
| **Reserve leuchtet** | „Das Lämpchen leuchtet seit Dienstag.“ Mitten auf der A7 geht der Motor aus. | Der Rettungswagen von neulich hält: „SIE schon wieder?!“ | Wie weit fährst du auf Reserve? |
| **Hund im heißen Auto** (Sommer) | 35 Grad, ein Hund im Auto. Oma nimmt den Hammer. | Scheibe kaputt. Es ist ein Plüschhund. | Hättest du auch zugeschlagen? |
| **Finns Fahrprüfung** | Prüfung, hinten sitzt der Prüfer. Und Oma: „Fahr ruhig drüber, ist noch dunkelgelb!“ | Finn besteht. Der Prüfer zu Oma: „SIE wären durchgefallen.“ | Beim wievielten Mal bestanden? |

**Idee-Vorlage zum Ausfüllen**
```
Titel im Bild:
Was macht Oma falsch (1 Satz):
Hook, erstes Bild + erster Satz:
Was weiß der Zuschauer vor Oma:
Der Schock (1 Bild):
Der kleine Gegenstand:
Pointe (1 Satz, wer sagt sie):
Frage (ein Wort reicht als Antwort):
```

---

## 8. Posten

**Muster von Folge 7:** Beschreibung mit Frage und 👇, erster Kommentar mit je einem Fehler pro Figur („Nur EINE Antwort zählt!“), vier weitere Kommentare für den Tag, Gegenfragen als Antworten auf „X ist schuld“. Alles in Kästen zum Kopieren.

**Beschreibung:** ein Satz, was Oma glaubt + 😳 + ein Satz, der neugierig macht + Frage. Den Schock nicht verraten.

**Hashtags:** #oma #autobahn #animation + zwei zum Thema

**Erster Kommentar, anpinnen:** die Frage aus dem Video mit zwei Antworten.
Nach etwa einer Stunde ein zweiter Kommentar mit dem Bußgeld-Fakt: „Zu wenig oder genau richtig?“

**Außerdem:**
- „KI-generiert“ einschalten (KI-Stimmen).
- Titelbild ist das erste Bild mit dem großen Titel.
- Musik ist schon drin, keine dazutun.
- Folge 1 und 2 in eine TikTok-Playlist „Oma Hilde“ legen, wenn dein Konto Playlists hat.
- Gute Zuschauerkommentare sammeln. Daraus werden Folgen: „Ihr wolltet wissen, ob Opa es erfährt …“

---

## 9. Bußgeld-Fakten

Vor jeder Folge noch einmal prüfen, Beträge ändern sich.

| Thema | Stand Dezember 2026 | Quelle |
|---|---|---|
| Rettungsgasse unberechtigt befahren | mindestens 240 €, 2 Punkte, 1 Monat Fahrverbot | [ADAC](https://www.adac.de/verkehr/recht/verkehrsvorschriften-deutschland/rettungsgasse), [Bußgeldkatalog](https://www.bussgeldkatalog.org/rettungsgasse-befahren) |
| Handy am Steuer | 100 €, 1 Punkt; mit Gefährdung 150 € | [ADAC](https://www.adac.de/verkehr/recht/verkehrsvorschriften-deutschland/handyverstoss/) |
| Fahren ohne Fahrerlaubnis | Straftat, bis 1 Jahr Haft oder Geldstrafe | [§ 21 StVG](https://www.gesetze-im-internet.de/stvg/__21.html) |
| Hilflose Unfallopfer filmen | Straftat, bis 2 Jahre Haft oder Geldstrafe | [Bußgeldkatalog](https://www.bussgeldkatalog.org/gaffer/) |
| Tank leer auf der Autobahn | Halten ab 30 €; über 3 Minuten 70 € und 1 Punkt | [Bußgeldkatalog](https://www.bussgeldkatalog.org/benzinmangel) |
| Rote Ampel, hinter dir Blaulicht mit Martinshorn | Man darf vorsichtig über die Haltelinie, wenn anders kein Platz ist und niemand gefährdet wird: nur so weit wie nötig, dann warten. Meist kein Bußgeld, aber man muss es erklären. Kein Platz machen: ab 240 € | [ADAC](https://www.adac.de/), ERGO, ARAG (Websuche 27.12.2026) |
| Parkrempler, nur Zettel am Auto | Reicht nicht. Warten, dann der Polizei melden. Keine feste Wartezeit, bei kleinen Schäden etwa 15–30 min. Unerlaubtes Entfernen vom Unfallort, § 142 StGB: bis 3 Jahre Haft oder Geldstrafe | [ADAC](https://www.adac.de/verkehr/recht/bussgeld-punkte/unfallflucht), [Bußgeldkatalog](https://www.bussgeldkatalog.org/auto-angefahren-zettel-hinterlassen) |
| Drängeln | Bußgeld je nach Tempo und Abstand; länger mit Lichthupe kann es Nötigung sein | [ADAC](https://www.adac.de/verkehr/recht/verkehrsvorschriften-deutschland/noetigung-im-strassenverkehr/) |

---

## 10. Technik (für Claude)

**Format:** 1080×1920, 30 fps, H.264 + AAC, ca. −14,7 LUFS, unter 100 MB. Wichtiges nur bei x 60–940 und y 130–1600.

**Stil:** three.js-Comicfiguren mit schwarzer Kontur, Winterabend auf der A7, Untertitel in Wortgruppen, je Figur eigene Farbe. Keine Zungen im Mund, Augen sitzen richtig, Hände natürlich, Warndreieck Spitze oben.

**Dateien**
- `src/geist/world.js` – gemeinsame Welt: Figuren `person()`, `pose()`, `bmw()`, `car()`, `police()`, `lorry()`, `cabin()`, `motorway()`, `sky()`
- `src/gasse/extra.js` – Rettungswagen, Dackel, Opas Auto, Geschenk, Schlüssel, Trage, Krankenzimmer, Herzmonitor
- `src/gasse/` – Folge 2: `script.py` (Text), `voices.py`, `data.py`, `film.js` (Einstellungen), `render.py` (Untertitel, Musik, Geräusche)

- `src/platz/` – Folge 3: Rettungswagen von innen (`rtw`), Dennis, Handy mit Video (`clip.jpg`), zurückweichende Autoschlange, Oma mit Warnweste. `src/serie/mimik.js` = starke Gesichter (`cry`, `curve`, `mw`/`mh`, `pupil`, `grin`, `calm`). Figuren immer über `src/serie/figuren.js` holen (`make`, `pose`). `defib()` in `film.js` = Defibrillator mit Blitzen, `charge`/`zap` in `render.py` = Ton dazu. Augenbrauen immer auf der Haut, nie auf den Haaren. `mimik.js` hat auch neue Hände: Finger beugen sich zur Handfläche, Richtung über `hdir` (Finger) und `palm` (Handfläche), `grip` 0 = offen, 1 = Faust. `FOLD()` = gefaltete Hände, `hold` = Händchen halten. Nach jeder Änderung Hände vergrößert prüfen. Musik über `MUSIC=1.0` etwas lauter als bisher (0.75)
- `src/gaffer/` – Folge 4: Gaffer und Zuschauer (`zuschauer(i)`), Unfallauto mit Rauch, Tragen zu viert, Livestream-Oberfläche, Uhr und Bodycam-Bild (`render.py`)
- `src/bruder/` – Folge 4, **beste Vorlage für Spannung**: `blast(a)` Explosion (läuft auch rückwärts und in Zeitlupe), `wreckfire()`, `ringfire()`, `fuse()` brennende Benzinspur, `glass()` Scherben, `stone`/`pane()` Stein und Scheibe (ganz, gesprungen, weg), `sledge()` Kinder auf dem Schlitten, Ruß im Gesicht, `rescue()` Ziehen zu zweit, `after()` Szene nach dem Knall; in `render.py` Uhr, Rückspulen, kaputtes Handy, `bang()`, `tick()`, `shatter()`.
- `src/enkel/` – Folge 5: `props.js` mit Telefonen, Keksdose mit Geld, Papiertüte, Kuchen, Zettel, Handschellen, Sofa und Straße vor Omas Haus (`street()`: Tür, Fenster, Lichter); in `film.js` `ear()` Telefon ans Ohr (Hand folgt dem Kopf), `split()` geteiltes Bild, `door()` Haustür, `arrest()` Handschellen, `calling()` seine Oma ruft an, `caught()` echte Tränen, `FAKE()` doppeltes Gesicht (heult beim Reden, grinst in den Pausen), `gloat()` Schadenfreude mit Faust, `victims()` Liste mit Stift, `flee()`/`bite()`/`fall()`/`shoes()` Flucht und Sturz in den Schnee, `reunion()` Umarmung im Stehen, `home()` Ernas Wohnzimmer; in `voices.py` Telefonklang (`PHONE`), in `render.py` Sirene, Klingeln, Papier reißen
- `src/ampel/` – Folge 6: `city.js` mit Kreuzung in der Stadt (`city()`, `signal()` Ampel, `bikeSig` Radampel mit `greenBike()`, `blitzer()`, `scooter()` E-Scooter, Häuser), `wet()` nasse Straße mit echter Spiegelung und Pfützen (kostet kaum Zeit, passt auf jede flache Straße); in `film.js` `crew()` Oma und Opa im blauen Auto, `ride()` Scooterfahrer, `mobile()`/`screen()` Handy mit Nachricht und Sprung im Glas, `wt()` Zeitlupe, `lie()`/`opaKneels()` Verletzter am Boden mit eigener Achse (`acc`), `crewRuns()` Retter laufen, `phones()` Kopfhörer, `drizzle()` Nieselregen; in `render.py` `photo()` Blitzerfoto als Schlussbild, `snap()` Blitz, `beat()` Musik im Kopfhörer, `tick()` drehendes Rad. Gesichter im Auto immer von innen (`duo`, `face`) zeigen, von außen verdeckt das Auto Mund und Kinn.
- `src/zettel/` – Folge 8: `markt.js` mit Supermarkt-Parkplatz `lot()`, Zettel mit Handschrift und verlaufender Tinte `note()` (`draw(schreiben, herz, regen)`), Füller, Lippenstift, Handy und `dent()` (biegt echte Karosserie ein, Dreiecke werden vorher geteilt). Blaue Finger: `inkOn()` in `film.js`. Einparkpiepser, Knall, Tropfen in `render.py`. Neu in Fassung 2: `till()` Supermarkt innen mit Kasse, `run()`/`legs()` Oma rennt, `signalRed()` Ampel, `DIGITS` Zeitpunkte der verschwindenden Ziffern (Film, Anzeige oben und Ton benutzen dieselben)
- `src/lenk/` – Folge 9: Autobahn im Sommer (Schnee aus `W.motorway()` umgefärbt), ganze Fahrt aus einer Geschwindigkeitskurve `kmh()`: Weg, Meter-Anzeige und Tacho stimmen überein. `lorry` mit abgerissenem Spiegel, Funken `sparks()` an der Leitplanke, Fußraum mit Pedalen `foot()`, Parkbrems-Knopf `knob`, ohnmächtiger Opa `crew({slump: 1})`, Oma lenkt vom Beifahrersitz `on: 1`, Mia an der Heckscheibe `kid()`, Hand halten `still()`, nur ein Arm im Bild `onlyArm()`. In `render.py` `way()` (Meter-Uhr), Töne `tyres`, `road`, `scrape`, `heart`. **Schatten:** Finger entstehen erst bei der ersten `pose()`, darum `receiveShadow = false` in jedem Bild setzen, sonst werden Hände grau.
- `src/reinlassen/` – Folge 12: `wagen.js` mit Transporter `transporter()` (kippt über `tilt`, Blaulicht `blue`, Airbag, Lenkrad), Herzbox `heartBox()`, Ende der Spur `rampEnd()`, Baustelle `works()` mit Schild `shut()` (`knock()` wirft die Baken um); in `film.js` Zeitlupe über die Tabelle `SIM` (Filmzeit → Weltzeit), Orte neben dem liegenden Wagen `L()`, Stau `jam()`, Dennis im roten Auto `fellow()`, Box in den Händen `holdBag()`/`lapBag()`. In `render.py` Meter-Anzeige `metres()`, Herz-Uhr `clock()`, Blaulicht `blue()`.
- `src/herz/` – Folge 13: `ding.js` mit Polizeimotorrad `polizeirad()` (Blaulicht, offener Koffer), Helmen `helmet()` und Krankenhausflur `flur()` (Schwingtüren `leaf`, OP-Lampe, Stühle) und Klinik von außen `klinik()` (Schild, Schiebetüren `leaf`); in `film.js` zwei stehende Schlangen mit Rettungsgasse `queues()`, Fahrwege aus Tabellen `dU`/`dD`/`dB`, `ride()`, Polizist am Fenster `window_()`, fliegende Box im Auto `flight()`, Eskorte `escort()`, Einstieg mit Vorgriff `COLD` (`frame()` rechnet die Zeit um), Warteraum `warten()`, Gegenüberstellung `duel()`, Notizblock `pad`.
- `src/verrat/` – Folge 11: helle Stadt aus `src/ampel/city.js` ohne Ampeln, mit Zebrastreifen; Fahrschulauto `ext`/`crew()`, Puppenwagen `pram`/`thrown()`, Fußraum mit zwei Pedalen `foot()`, Wohnzimmer aus `src/opa/room.js`, Brief `paper()`.
- `src/fort/` – Folge 10: heller Sommertag (Himmelsfarben im Shader ersetzt), Tankstelle `rast`, Motorrad `bike` mit `ride()` (Fahrer und Oma als Sozia), Helme `helmet()`, Decke über Koffer und Kissen `lump()`, Zimmer `room`, Kilometerzähler `KM`. Beide Sitze im Bild: `two()`. Opa schaut im Auto mit **negativem** `yaw` zur Beifahrerseite. Spieluhr `lullaby()`, Grillen `hush()`, Plattenkratzer `scratch_off()`.
- `src/haken/` – Folge 7: `props.js` mit Abschleppwagen (`tow()`, innen `cab`), gelbem Auto, **innen hohl mit echter Türöffnung** (`family()`: `door`, `glass`, Kindersitz mit Teddy, Decke `quilt` mit `fold()`, Heckfenster `rear`, offener Innenraum `nest`), Taschenlampe `torch()`, Apotheke, Behindertenparkplatz mit Schild und Ausweis, Tüte und Hustensaft; in `film.js` `drive()`/`ours()` Verfolgung, `singer()`, `child()`, `check()` Fahrer leuchtet ins Auto, `holds()` Kind hält sich im Auto fest, `peeks()` Kind unter der Decke im Fußraum, `leans()` Oma winkt sitzend aus dem Fenster, `rants()` Oma schimpft, in `render.py` `lens()` Zoom auf betonte Wörter und Lichtblitz, `look()` **Bildlook wie Folge 6, für neue Folgen übernehmen:** in 1620×2880 rendern (`setPixelRatio(1.5)`) und verkleinern, weiches Licht ohne Ausbrennen, grelles Gelb/Rot gedämpft, leicht geschärft; dazu in `film.js` `light()` kühler Lichtsaum von hinten (`rim`) und kreisendes Orangelicht (`amber`); `src/serie/sekunden.py` prüft sekundenweise auf Durchhänger, `hangs()` Kind an der offenen Tür, `points()` Kind zeigt auf jemanden, `boot()` Gummistiefel, `hug()` Mutter und Kind; in `render.py` `rainfall()`, `motor()`, `knock()`
- `src/opa/` – zurückgestelltes Video: `room.js` mit Wohnzimmer, Haustür, Plakat, Karton, Tisch, Buskarte, Filzstift, Dackel ohne Matte
- `src/serie/sfx/` – Geräusche, in neuer Umgebung nach `build/<folge>/sfx` kopieren
- Cap, Dutt und Brille lassen sich über `userData.cap`, `userData.bun`, `userData.glasses` ausblenden. Oma und Opa haben Falten (`WRINKLES`, `WRINKLES_OPA`)
- Innenräume: Kamera schaut nach +z, dann ist +x im Bild **links**

**Neue Folge bauen**
1. `src/haken` nach `src/<folge>` kopieren (ohne `audio/`). Den Namen `haken` in `voices.py`, `data.py`, `render.py` und den Namen der Ausgabedatei ändern. `shoot.mjs` sucht fehlende Module in `../geist`; auch in `../gasse` und `../serie`.
2. Drehbuch in `script.py`, dem Nutzer zeigen, erst dann Stimmen aufnehmen.
3. `python3 voices.py && python3 data.py` (Tempo 1.2).
4. Einmal `src/serie/bauen.sh <folge> setup`, dann Vorschau: `src/serie/vorschau.sh <folge> 0.5,3,8 [Spalten] [Breite]`
5. Rendern und prüfen: `src/serie/bauen.sh <folge>` (im Hintergrund, etwa 10 min).
6. `build/sekunden.jpg` wirklich ansehen, die Ausgabe von `hoeren.py` mit dem Drehbuch vergleichen.

`shoot.mjs` überspringt vorhandene Bilder („0 frames“ heißt: nichts neu gerechnet). Für kleine Änderungen nur `.jpg` und `.json` der betroffenen Bilder in `build/<folge>/frames` löschen (Bild = Sekunde × 30) und Schritt 5 wiederholen, nach geänderten Zeiten alle. Der Ordner `build/` wird nicht gesichert.

**Stimmen (ElevenLabs, Modell eleven_v4, Flow `4tCSPXrhGlbCNuoLB0Ow`)**

| Figur | voice_id |
|---|---|
| Oma | `nztoarMvjgs3c0c5DINJ` |
| Finn | `5E7eLPuxPjnAWDRiuU0r` |
| Opa | `xTKpeAf5MDgnOmAFEywI` |
| Sanitäter | `5hobNnfFWAwxjwZSecAE` |
| Gaffer | `0i5UT3fATBWphA0jBZug` |
| Betrüger | `FFxOzjvwsscARJlhbn9n` |
| Scooterfahrer (Folge 6) | `t4UzaTDxAVxvWIx7Q1hY` |
| Mutter (Folge 7) | `krYs4UGlOJ9RA8enVbqQ` |
| Mia (Folge 7, 14 % höher) | `xLCJR8xcZX2YjImGFyGw` |
| Abschlepper (Folge 7) | `VatflTWtrbEh3nBzvwpy` |
| Polizist, Fahrer, Dennis | `GpMEuRGYD0oLjmn4ptQZ` |

**Tonspitzen:** AAC mit 256 kbit/s kann bei hartem Knall übersteuern (Folge 6: +2,1 dB). 320 kbit/s und Begrenzer 0,6 nehmen, fertige Datei mit `pruefen.sh` messen.

**Wortzeiten prüfen:** ElevenLabs gibt bei geflüsterten Aufnahmen manchmal falsche Wortzeiten an (Folge 6, Radfahrer: „Grün. Ich hatte“). Vor dem Rendern jeden geschnittenen Satz mit Whisper abhören lassen.

**Sparsam mit Credits:** alle Sätze einer Figur in einer Aufnahme, immer nur eine Variante, nie eine gestartete Aufnahme wiederholen. Folge 2 hat rund 520 Credits gekostet, Folge 3 rund 740, Folge 4 rund 610 (270 erste Fassung, 210 zweite, 127 neuer Schluss), Folge 5 rund 525, Folge 6 rund 880 (505 zwei abgelehnte Fassungen, 336 die dritte, 41 Omas Satz), Folge 7 rund 750, das Opa-Video rund 350. Musik und Geräusche werden selbst programmiert.
- Folge 7, v10: Opas Auto hat von außen einen echten Innenraum (`hollow()` in `src/haken/props.js`). Oma sitzt am offenen Fenster, Arm auf der Tür, und winkt neben dem Gesicht; Kopf und Körper bleiben im Auto.
- Folge 7, v13: `jewels()` in `figuren.js` baut Omas Schmuck; am Schluss Hände tiefer, damit man Kette und Brosche sieht, Antwortzeile bei y 1605.
- Folge 7, v11: neue Autos in `src/haken/autos.js` (runde Karosserie, LED-Lichtband, schwarze Säulen, Alufelgen; `modern()` + `inside()`), künftig statt der alten Kästen verwenden. Bei „Da ist KEINER drin!“ hängt nur Mias Zopf mit gelber Schleife unter der Decke heraus (Kopf nie zeigen, sonst hätten Fahrer und Oma sie gesehen). „Die hat mir gewunken“ zeigt Oma als Rückblende. Zweite Stiefel-Einstellung gestrichen. Mias Stimme lauter (`VOICE_GAIN`).
- Folge 8: rund 650 Credits (555 erste Fassung, 95 für drei neue Aufnahmen). Finn hat wieder die Stimme aus Folge 1 bis 5 (`5E7eLPuxPjnAWDRiuU0r`).
- Folge 9: 577 Credits. Erste Fassung hatte „Ich hab keinen FÜHRERSCHEIN!“, der Nutzer fand das zu Recht unnatürlich: In Lebensgefahr sagt niemand etwas Nebensächliches. Bei jedem Satz fragen: Würde man das in dem Moment wirklich rufen?
- Folge 13: 519 Credits, dazu 102 für die drei neuen Sätze der zweiten Fassung 41 für Finns Satz der dritten 53 für den der vierten 103 für zwei Sätze der fünften , 125 für zwei der sechsten , 139 für drei der siebten und 128 für zwei der achten.
- Folge 12: 475 Credits für die erste Fassung, 296 für die neuen Sätze der zweiten.
- Folge 11: 436 Credits, für die Überarbeitung mit der Rettungsgasse noch etwa 96 dazu (zwei Sätze), jede Zeile nur einmal aufgenommen. Das Drehbuch hat der Nutzer aus drei Vorschlägen zum Thema Eignungstest gewählt. Vorher abgelehnt: Folge 10 in der zweiten Fassung („хреново“, das Schlimmste seien die Ideen) und „Oma drängelt sich vor“ (Reißverschluss, „Ужас“). Er wünscht sich Spannung bis zur Gänsehaut. Nicht beantwortet blieb die Gruselidee „Er blendet immer wieder auf“.
- Folge 10: 594 Credits. Die erste Fassung (Opa redet mit Omas leerem Mantel auf dem Beifahrersitz) lehnte der Nutzer ab: „Alles unglaubwürdig. Er guckt sie an und sieht sie nicht.“ **Lehre: Auch in einer Komödie braucht jeder Irrtum einen Grund, den der Zuschauer glaubt.** Vor dem Drehbuch fragen: Würde mir das selbst passieren? Jetzt ist Oma zugedeckt hinten, Opa flüstert und schleicht aus Liebe, und genau das macht alles schlimmer.
- Nur den Ton neu: `cd src/zettel && python3 render.py ton` (das Bild bleibt, dauert unter einer Minute). `remix()` in `src/zettel/render.py` nimmt eine feste Verstärkung statt `loudnorm`, damit stille Momente still bleiben. Lange Geräusche wie `accel` laufen weiter: vor einer Stille ausblenden.
