"""Folge 13 neu, "Ausfahrt verpasst!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("f1", "finn", "Gabi! Das war unsere AUSFAHRT!", 1.15),               # full braking, the box flies
    ("f2", "finn", "Die nächste kommt in vierzehn KILOMETERN!", .06),
    ("o1", "oma", "Dann fahr ZURÜCK!", .06),
    ("g1", "gabi", "Auf der AUTOBAHN?!", .06),
    ("o2", "oma", "Da STIRBT sonst jemand!", 1.65),                      # the accident of episode 12, then she reverses
    ("g2", "gabi", "Ich seh NICHTS!", .1),
    ("o3", "oma", "LINKS, Gabi! Das ANDERE Links!", .75),                # the mirror goes
    ("f3", "finn", "Da steht ein AUTO, Gabi!", 1.75),                          # into the lane, the engine dies
    ("g3", "gabi", "Der Motor ist AUS!", .45),
    ("f4", "finn", "Gabi … ein LKW!", 4.0),                               # the box in the rear window, the lorry stops
    ("k1", "trucker", "Ich mach DICHT! FAHRT!", 1.7),
    ("o4", "oma", "Ich LAUFE!", 3.7),                                    # she runs, the surgeon, the flat line
    ("a1", "aerztin", "Es SCHLÄGT!", .75),
    ("p1", "polizist", "WER ist rückwärts gefahren?", .95),
    ("o5", "oma", "ICH!", .45),
    ("p2", "polizist", "Sie haben doch gar KEINEN Führerschein!", .12),
    ("o6", "oma", "Eben! Den kann mir KEINER wegnehmen!", 2.1),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
