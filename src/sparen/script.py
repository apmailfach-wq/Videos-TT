"""Folge 'WIR MÜSSEN ALLE SPAREN!' – Chef & Kevin. Texte exakt nach Drehbuch."""
# (id, Figur, Text, rate, pitch, gain_db, Pause davor in s)
INTRO = 1.6     # blassrote Titelkarte
FREEZE_LEN = 1.25  # Standbild + "Eine Woche vorher …"
LINES = [
    # Szene 1 – Hook (Halle)
    ("c1",  "chef",  "KEVIN! WAS HAST DU VOR?!", "", "", 1.0, INTRO + 0.1),
    ("k1",  "mit",   "Sie haben gesagt: ALLE müssen enger schnallen!", "", "", 0.0, 0.08),
    # Szene 2 – Betriebsversammlung
    ("c2",  "chef",  "Leute, die Lage ist ernst! Kein Weihnachtsgeld, keine Lohnerhöhung. Wir müssen ALLE den Gürtel enger schnallen!", "", "", 1.0, FREEZE_LEN + 0.2),
    ("k2",  "mit",   "ALLE? Verstanden, Chef.", "", "", 0.0, 0.15),
    # Szene 3 – Sparmaßnahmen
    ("l1",  "ava",   "Und unser Kaffee?", "", "", 0.0, 0.7),
    ("k3",  "mit",   "Gestrichen! Wer müde ist, soll gefälligst schneller arbeiten!", "", "", 0.0, 0.08),
    ("l2",  "felix", "Kevin! Ist das dein Ernst?", "", "", 0.0, 0.5),
    ("k4",  "mit",   "Der Chef sagt, wir müssen bei jedem Scheiß sparen!", "", "", 0.0, 0.08),
    ("l3",  "ava",   "Kevin! Ich sehe meine Arbeit nicht mehr!", "", "", 0.0, 0.6),
    ("k5",  "mit",   "Perfekt. Dann seht ihr auch nicht, wie wenig ihr verdient.", "", "", 0.0, 0.08),
    # Szene 4 – Firmenwagen
    ("l4",  "felix", "Kevin! Guck mal!", "", "", 0.0, 0.55),
    ("c3",  "chef",  "Neuer Firmenwagen! Steuerlich absetzbar! Man muss eben wirtschaftlich denken.", "", "", 1.0, 0.8),
    ("k6",  "mit",   "Ach so, Chef. Wir sparen kaffeeweise und die Chefetage porscheweise!", "", "", 0.0, 0.12),
    # Szene 5 – Finale (Halle)
    ("c4",  "chef",  "Kevin! Ich habe gehört, du übertreibst es mit dem Sparen!", "", "", 1.0, 0.9),
    ("k7",  "mit",   "Ich halte mich nur an Ihre Anweisung. ALLE müssen sparen.", "", "", 0.0, 0.12),
    ("c1b", "chef",  "KEVIN! WAS HAST DU VOR?!", "", "", 1.0, 0.8),
    ("k8",  "mit",   "Bei Ihnen war noch Luft nach unten, Chef!", "", "", 0.0, 1.0),
    ("c5",  "chef",  "DAS MEINTE ICH DOCH NICHT!", "", "", 1.5, 0.1),
    ("k9",  "mit",   "Komisch. Bei uns meinen Sie das immer ganz genau so.", "", "", 0.0, 0.15),
]
LAUGH = 1.8      # Szene 6: Kollegen lachen
ENDCARD = 2.4    # Endkarte
TAIL = LAUGH + ENDCARD
