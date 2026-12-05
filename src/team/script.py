"""Sketch 'Wir sind ein Team' – Chef vs. Kevin (Folge 2)."""
# (id, Figur, Text, rate, pitch, gain_db, Pause davor in s)  – rate/pitch nur Altlast, Stimmen kommen von ElevenLabs
LINES = [
    ("c1", "chef", "Kevin, vergiss nicht: Wir sind ein Team!",     "", "", 1.5, 0.15),
    ("k1", "mit",  "Stimmt. Darum teilen wir ab jetzt dein Gehalt.", "", "", 0.0, 0.30),
    ("c2", "chef", "Bitte was?",                                   "", "", 2.0, 0.45),
    ("k2", "mit",  "Team heißt: Alles fifty-fifty.",               "", "", 0.0, 0.15),
    ("c3", "chef", "So läuft das nicht!",                          "", "", 2.5, 0.12),
    ("k3", "mit",  "Den Porsche nehm ich Montag bis Mittwoch.",    "", "", 0.5, 0.15),
    ("c4", "chef", "Kevin!",                                       "", "", 4.0, 0.10),
    ("k4", "mit",  "Und dein Büro wird unser Pausenraum.",         "", "", 0.5, 0.15),
    ("c5", "chef", "Na gut. Dann teilen wir auch die Arbeit!",     "", "", 2.0, 0.25),
    ("k5", "mit",  "Gerne. Die Überstunden macht der Teamleiter.", "", "", 0.0, 0.55),
    ("c6", "chef", "Und wer ist der Teamleiter?!",                 "", "", 3.0, 0.15),
    ("k6", "mit",  "Du. Glückwunsch zur Beförderung!",             "", "", 0.0, 0.30),
    ("c7", "chef", "...Danke?",                                    "", "", 1.0, 0.90),
]
TAIL = 3.15   # Freeze + Text + CTA (Kommentar, Folgen)
