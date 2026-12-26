"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("m1", "medic", "Kein Puls! Warum STEHEN wir?!", .08),
    ("a1", "fahrer", "Da vorne blockiert einer die Rettungsgasse!", .15),
    ("g1", "oma", "Genau das hab ICH auch mal gemacht.", .1),
    ("g2", "oma", "Lassen Sie mich raus!", 1.0),
    ("d1", "dennis", "Haha! Guckt euch die blöde Oma an!", .2),
    ("g3", "oma", "Junger Mann! Hinter Ihnen ist ein Rettungswagen!", .08),
    ("d2", "dennis", "Nicht jetzt, Oma! Ich guck grad was!", 1.3),
    ("g4", "oma", "Die blöde Oma … bin ICH.", .5),
    ("g5", "oma", "Und da hinten stirbt mein Mann.", .45),
    ("d3", "dennis", "Oh Gott …", .75),
    ("g6", "oma", "RETTUNGSGASSE! Macht PLATZ!", 1.75),
    ("m3", "medic", "Alle WEG! SCHOCK!", 1.0),
    ("m2", "medic", "Er kommt nicht zurück.", .3),
    ("g7", "oma", "Herbert … diesmal hab ich dir Platz gemacht.", .3),
    ("m4", "medic", "Ein letztes Mal! SCHOCK!", 3.45),
    ("h1", "opa", "Hilde … welcher Idiot stand da schon wieder?", .15),
    ("g8", "oma", "Diesmal nicht ich!", .55),
    ("h2", "opa", "DIESMAL?!", 2.75),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
