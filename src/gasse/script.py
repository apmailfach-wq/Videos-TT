"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("g1", "oma", "Guck mal, Finn! Die machen alle Platz für MICH!", .1),
    ("f1", "finn", "Oma! Das ist die RETTUNGSGASSE!", .15),
    ("g2", "oma", "Na und? Dann rette ich uns eben vor dem Stau!", .55),
    ("a1", "fahrer", "Mach Platz, Oma! Da vorne STIRBT einer!", .1),
    ("f2", "finn", "Hinter uns ist ein Rettungswagen! Lass ihn durch!", .15),
    ("g3", "oma", "Jetzt drängelt der auch noch! Der kann warten.", .1),
    ("a2", "medic", "Leitstelle sagt: Er atmet nicht mehr!", 2.6),
    ("f3", "finn", "Oma … das ist Opas Auto.", .9),
    ("g4", "oma", "Herbert?", 2.4),
    ("g5", "oma", "HERBERT!", .5),
    ("m1", "medic", "Kein Puls!", 1.2),
    ("m2", "medic", "Wir hätten vor zwei Minuten hier sein müssen.", .7),
    ("g6", "oma", "Das war ich … das war alles ICH!", 7.6),
    ("h1", "opa", "Hilde … welcher Idiot stand da in der Rettungsgasse?", 4.2),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
