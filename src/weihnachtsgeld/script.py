"""Sketch 'Weihnachtsgeld' (Schoko-Taler) – Chef vs. Kevin. ~40 s."""
VOICES = {"chef": "de-DE-ConradNeural", "mit": "de-DE-FlorianMultilingualNeural"}

# (id, Figur, Text, rate, pitch, gain_db, Pause davor in s)
LINES = [
    ("c1", "chef", "Kevin! Frohe Weihnachten. Hier: dein Weihnachtsgeld!", "", "", 1.5, 0.15),
    ("c2", "chef", "Gold, Kevin! Echtes... Schoko-Gold!",          "", "", 1.5, 1.5),
    ("k1", "mit",  "Hm. Zartbitter. Wie meine Laune.",            "", "", 0.0, 0.25),
    ("k2", "mit",  "Danke, Chef. Ich hab auch was für dich.",     "", "", 0.0, 0.3),
    ("c3", "chef", "Für mich? Oh, Kevin!",                        "", "", 1.5, 0.2),
    ("c4", "chef", "Die ist ja leer!",                            "", "", 2.0, 0.9),
    ("k3", "mit",  "Nee. Da ist meine Motivation drin.",          "", "", 0.0, 0.2),
    ("c5", "chef", "Kevin!",                                      "", "", 4.0, 0.15),
    ("k4", "mit",  "Und hier: mein Dienstplan für Dezember.",     "", "", 0.0, 0.3),
    ("c6", "chef", "Und wann arbeitest du?!",                     "", "", 3.0, 1.6),
    ("k5", "mit",  "Hinter Türchen 25.",                          "", "", 0.0, 0.2),
    ("c7", "chef", "Es gibt kein Türchen 25!",                    "", "", 2.0, 1.0),
    ("k7", "mit",  "Eben.",                                       "", "", 0.0, 0.2),
    ("c8", "chef", "Kevin! Frohe Weihnachten.",                   "", "", 1.5, 1.7),
]
TAIL = 3.15   # Freeze + Text + CTA (Kommentar, Folgen)
