"""Sketch 'Weihnachten' (Familie-Fortsetzung) – Chef vs. Kevin. ~32 s."""
VOICES = {"chef": "de-DE-ConradNeural", "mit": "de-DE-FlorianMultilingualNeural"}

# (id, Figur, Text, rate, pitch, gain_db, Pause davor in s)
LINES = [
    ("k1", "mit",  "Chef, gibt's dieses Jahr Weihnachtsgeld?",     "", "", 0.0, 0.15),
    ("c1", "chef", "Ach, Kevin. Wir sind hier doch eine Familie.", "", "", 1.5, 0.25),
    ("k2", "mit",  "Okay, Papa.",                                 "", "", 0.0, 0.6),
    ("c2", "chef", "Nicht schon wieder.",                         "", "", 2.0, 0.15),
    ("k3", "mit",  "Papa, hier ist mein Wunschzettel!",           "", "", 0.5, 0.15),
    ("c3", "chef", "Was steht da drauf?!",                        "", "", 2.5, 0.15),
    ("k4", "mit",  "PlayStation. iPhone. Dein Porsche.",          "", "", 0.5, 0.15),
    ("c4", "chef", "Kevin!",                                      "", "", 4.0, 0.10),
    ("k5", "mit",  "Und Heiligabend feier ich bei dir.",          "", "", 0.5, 0.15),
    ("c5", "chef", "Auf keinen Fall!",                            "", "", 4.5, 0.12),
    ("k6", "mit",  "Ich hab Mama auch schon eingeladen...",       "", "", 0.0, 0.6),
    ("c6", "chef", "Bitte nicht das Finanzamt!",                  "", "", 3.0, 0.12),
    ("c7", "chef", "...Frohe Weihnachten, Mama.",                 "", "", 1.0, 1.2),
    ("k8", "mit",  "Und das Weihnachtsgeld, Papa?",               "", "", 0.0, 0.35),
    ("c8", "chef", "Doppelt.",                                    "", "", 1.0, 0.3),
]
TAIL = 3.15   # Freeze + Text + CTA (Kommentar, Folgen)
