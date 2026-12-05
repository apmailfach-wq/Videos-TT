"""Sketch 'Wir sind ein Team' – Chef vs. Kevin (Folge 2)."""
# (id, Figur, Text, rate, pitch, gain_db, Pause davor in s)  – rate/pitch nur Altlast, Stimmen kommen von ElevenLabs
LINES = [
    ("c1", "chef", "Kevin, vergiss nicht: Wir sind ein Team!",     "", "", 1.5, 0.15),
    ("k1", "mit",  "Stimmt. Darum teilen wir ab jetzt dein Gehalt.", "", "", 0.0, 0.30),
    ("c2", "chef", "Bitte was?",                                   "", "", 2.0, 0.45),
    ("k2", "mit",  "Ganz fair: fifty-fifty. Beide Gehälter in einen Topf, und dann durch zwei.","", "", 0.0, 0.15),
    ("c3", "chef", "So läuft das nicht!",                          "", "", 2.5, 0.12),
    ("kx", "mit",  "So läuft das nicht!",                          "", "", 0.0, 0.10),   # Kevin äfft den Chef nach
    ("k3", "mit",  "Den Porsche teilen wir auch. Ich nehm den Porsche, du kriegst mein Deutschlandticket.","", "", 0.5, 0.15),
    ("c4", "chef", "Kevin!",                                       "", "", 4.0, 0.10),
    ("c5", "chef", "Na gut. Dann teilen wir auch die Arbeit!",     "", "", 2.0, 0.25),
    ("k5", "mit",  "Geht leider nicht. Ich bin ab heute krank. Team heißt: Einer springt ein.","", "", 0.0, 0.55),
    ("c6", "chef", "Und wer springt ein?!","", "", 3.0, 0.15),
    ("k6", "mit",  "Du! Frühschicht, Spätschicht, Wochenende, ich hab dich schon eingetragen. Wir sind doch ein Team!","", "", 0.0, 0.30),
]
TAIL = 3.6    # CTA + Rückkehr zum Anfang (Loop)
