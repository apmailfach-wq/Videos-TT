"""Sketch 'Urlaub' (Familie-Fortsetzung) – Chef vs. Kevin. ~30 s."""
VOICES = {"chef": "de-DE-ConradNeural", "mit": "de-DE-FlorianMultilingualNeural"}

# (id, Figur, Text, rate, pitch, gain_db, Pause davor in s)
LINES = [
    ("k1", "mit",  "Chef, bitte... ich will auch wenigstens einmal nach Malle. Du bist doch ständig da.", "+8%",  "+0Hz",  0.0, 0.15),
    ("c1", "chef", "Ach, Kevin. Wir sind hier doch eine Familie.", "-4%",  "-6Hz",  1.5, 0.25),
    ("k2", "mit",  "Okay, Papa.",                                 "-12%", "+4Hz",  0.0, 0.75),
    ("c2", "chef", "Wie bitte?",                                  "+0%",  "+8Hz",  2.0, 0.20),
    ("k3", "mit",  "Papa, Malle! Zwei Wochen. Du zahlst.",        "+8%",  "+16Hz", 0.5, 0.20),
    ("c3", "chef", "So war das nicht gemeint!",                   "+14%", "+4Hz",  2.5, 0.12),
    ("k4", "mit",  "Und zum Flughafen fährst du mich. Mit dem Porsche.", "+10%", "+14Hz", 0.5, 0.15),
    ("c4", "chef", "Kevin!",                                      "+0%",  "+10Hz", 4.0, 0.10),
    ("k5", "mit",  "Und deine Kreditkarte nehm ich mit. Für Notfälle. Malle ist ein Notfall.", "+10%", "+20Hz", 0.5, 0.15),
    ("c5", "chef", "Raus! Sie sind gefeuert!",                    "+10%", "+16Hz", 4.5, 0.15),
    ("k6", "mit",  "Papa. Man kann seine Familie nicht feuern.",  "-2%",  "-4Hz",  0.0, 0.30),
    ("k7", "mit",  "Ich sag's Mama.",                             "+0%",  "+6Hz",  0.0, 0.50),
    ("c6", "chef", "Wer ist denn Mama?!",                         "+8%",  "+14Hz", 3.0, 0.15),
    ("k8", "mit",  "Das Finanzamt. Die weiß noch nicht, dass deine Malle-Urlaube immer übers Firmenkonto gehen.", "-6%",  "-2Hz",  0.0, 0.30),
    ("c7", "chef", "Kevin, mein Sohn! Drei Wochen Malle?",        "+0%",  "+0Hz",  1.0, 1.35),
    ("k9", "mit",  "Vier.",                                       "-6%",  "-2Hz",  0.0, 0.45),
]
TAIL = 3.15   # Freeze + Text + CTA (Kommentar, Folgen)
