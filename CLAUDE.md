# Videos-TT

- TikTok-Serie „Oma Hilde“: zuerst `SERIE.md` lesen (Figuren, Ablauf, Ideen, Zahlen, Technik). Nach jeder Folge dort Abschnitt 3 und 5 ergänzen.
- Aussehen, Stimmen, Stimm- und Videotempo der Figuren sind fest: `FIGUREN.md`. Figuren im Code nur über `src/serie/figuren.js` holen.
- Vorlage für neue Folgen ist `src/bruder/` (Spannung, Explosion, Uhr), davor `src/platz/`. Ältere Videos: `README.md`.
- Auf Deutsch antworten, kurz. Erst das Drehbuch zeigen, dann Stimmen aufnehmen; sparsam mit ElevenLabs-Credits.
- Jedes Video vor dem Schicken prüfen und die Bilder ansehen: Alles muss natürlich aussehen und logisch sein.
- Immer aus Sicht des Zuschauers denken: Bei jedem Drehbuch und jedem fertigen Video für jede Szene fragen „Was denke und fühle ich gerade? Warum wische ich nicht weiter?“ Ehrlich sagen, was schwach ist oder sich wiederholt.
- Vor jedem Schicken automatisch, ohne Nachfrage: `src/serie/pruefen.sh <video> build/<folge>` ausführen und `build/sekunden.jpg` ansehen, Sekunde für Sekunde nach Stellen suchen, an denen einer wegwischt, und sie **vor** dem Schicken verbessern.
