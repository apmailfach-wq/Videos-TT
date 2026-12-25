"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("g1", "oma", "Guck mal, Finn! Die machen alle Platz für MICH!", .08),
    ("f1", "finn", "Oma! Das ist die RETTUNGSGASSE!", .1),
    ("g2", "oma", "Na und? Dann rette ich uns eben vor dem Stau!", .3),
    ("a1", "fahrer", "Mach Platz, Oma! Da vorne STIRBT einer!", .08),
    ("f2", "finn", "Hinter uns ist ein Rettungswagen! Lass ihn durch!", .1),
    ("g3", "oma", "Jetzt drängelt der auch noch! Ich fahr doch schon!", .08),
    ("a2", "medic", "Leitstelle sagt: Er atmet nicht mehr!", 1.75),
    ("f3", "finn", "Oma … das ist Opas Auto.", 1.55),
    ("g4", "oma", "Herbert?", 2.2),
    ("g5", "oma", "HERBERT!", .3),
    ("m1", "medic", "Kein Puls!", .45),
    ("m2", "medic", "Wir hätten vor zwei Minuten hier sein müssen.", .25),
    ("g6", "oma", "Das war ich … das war alles ICH!", 4.5),
    ("h1", "opa", "Hilde … welcher Idiot stand da in der Rettungsgasse?", 3.0),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
