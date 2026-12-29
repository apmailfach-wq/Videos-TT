# Videos-TT

- TikTok-Serie „Oma Hilde“: zuerst `SERIE.md` lesen, vor allem Abschnitt 0 (Übergabe, Stand, Werkzeuge, Vorlieben des Nutzers). Alles liegt auf dem Zweig `claude/funny-mayer-szwq4c`. Nach jeder Folge dort Abschnitt 3 und 5 ergänzen.
- Aussehen, Stimmen, Stimm- und Videotempo der Figuren sind fest: `FIGUREN.md`. Figuren im Code nur über `src/serie/figuren.js` holen.
- Vorlage für neue Folgen ist `src/haken/` (Grafik, Format, Autos, Gefühle); für Explosion und Uhr `src/bruder/`. Bauen und prüfen mit `src/serie/bauen.sh <folge>`. Ältere Videos: `README.md`.
- In der Sprache der letzten Nachricht antworten (Deutsch oder Russisch), kurz. Erst das Drehbuch zeigen, dann Stimmen aufnehmen; sparsam mit ElevenLabs-Credits.
- Jedes Video vor dem Schicken prüfen und die Bilder ansehen: Alles muss natürlich aussehen und logisch sein.
- Immer aus Sicht des Zuschauers denken: Bei jedem Drehbuch und jedem fertigen Video für jede Szene fragen „Was denke und fühle ich gerade? Warum wische ich nicht weiter?“ Ehrlich sagen, was schwach ist oder sich wiederholt.
- Vor jedem Schicken automatisch, ohne Nachfrage: `src/serie/pruefen.sh <video> build/<folge>` ausführen und `build/sekunden.jpg` ansehen, Sekunde für Sekunde nach Stellen suchen, an denen einer wegwischt, und sie **vor** dem Schicken verbessern.
