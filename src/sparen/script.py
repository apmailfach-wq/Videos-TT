"""Folge 'WIR MÜSSEN ALLE SPAREN!' – Chef & Kevin. Texte exakt nach Drehbuch."""
# (id, Figur, Text, rate, pitch, gain_db, Pause davor in s)
INTRO = 2.0     # blassrote Titelkarte
FREEZE_LEN = 1.6  # Standbild + "Eine Woche vorher …"
LINES = [
    # Szene 1 – Hook (Halle)
    ("c1",  "chef",  "KEVIN! WAS HAST DU VOR?!", "", "", 1.0, INTRO + 0.15),
    ("k1",  "mit",   "Sie haben gesagt: ALLE müssen enger schnallen!", "", "", 0.0, 0.15),
    # Szene 2 – Betriebsversammlung
    ("c2",  "chef",  "Leute, die Lage ist ernst! Kein Weihnachtsgeld, keine Lohnerhöhung. Wir müssen ALLE den Gürtel enger schnallen!", "", "", 1.0, FREEZE_LEN + 0.35),
    ("k2",  "mit",   "ALLE? Verstanden, Chef.", "", "", 0.0, 0.30),
    # Szene 3 – Sparmaßnahmen
    ("l1",  "ava",   "Und unser Kaffee?", "", "", 0.0, 1.05),
    ("k3",  "mit",   "Gestrichen! Wer müde ist, soll gefälligst schneller arbeiten!", "", "", 0.0, 0.15),
    ("l2",  "felix", "Kevin! Ist das dein Ernst?", "", "", 0.0, 0.75),
    ("k4",  "mit",   "Der Chef sagt, wir müssen bei jedem Scheiß sparen!", "", "", 0.0, 0.15),
    ("l3",  "ava",   "Kevin! Ich sehe meine Arbeit nicht mehr!", "", "", 0.0, 0.95),
    ("k5",  "mit",   "Perfekt. Dann seht ihr auch nicht, wie wenig ihr verdient.", "", "", 0.0, 0.15),
    # Szene 4 – Firmenwagen
    ("l4",  "felix", "Kevin! Guck mal!", "", "", 0.0, 0.80),
    ("c3",  "chef",  "Neuer Firmenwagen! Steuerlich absetzbar! Man muss eben wirtschaftlich denken.", "", "", 1.0, 1.10),
    ("k6",  "mit",   "Ach so, Chef. Wir sparen kaffeeweise und die Chefetage porscheweise!", "", "", 0.0, 0.25),
    # Szene 5 – Finale (Halle)
    ("c4",  "chef",  "Kevin! Ich habe gehört, du übertreibst es mit dem Sparen!", "", "", 1.0, 1.45),
    ("k7",  "mit",   "Ich halte mich nur an Ihre Anweisung. ALLE müssen sparen.", "", "", 0.0, 0.25),
    ("c1b", "chef",  "KEVIN! WAS HAST DU VOR?!", "", "", 1.0, 1.10),
    ("k8",  "mit",   "Bei Ihnen war noch Luft nach unten, Chef!", "", "", 0.0, 1.25),
    ("c5",  "chef",  "DAS MEINTE ICH DOCH NICHT!", "", "", 1.5, 0.15),
    ("k9",  "mit",   "Komisch. Bei uns meinen Sie das immer ganz genau so.", "", "", 0.0, 0.30),
]
LAUGH = 2.2      # Szene 6: Kollegen lachen
ENDCARD = 2.8    # Endkarte
TAIL = LAUGH + ENDCARD
