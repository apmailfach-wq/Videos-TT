"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("f1", "finn", "Oma?! Warum kommen uns die Autos ENTGEGEN?", .15),
    ("o1", "oma", "Das frag ich mich auch! Können die denn alle nicht fahren?", .25),
    ("r1", "radio", "Achtung, Autofahrer! Auf der A7 kommt Ihnen ein Falschfahrer entgegen. Ein grauer BMW!", .25),
    ("o2", "oma", "Ein grauer BMW? Na, hoffentlich treffen wir den nicht!", .3),
    ("f2", "finn", "Oma … WIR sind der graue BMW!", .45),
    ("o3", "oma", "Ach du lieber Himmel! Dann dreh ich schnell um!", .1),
    ("f3", "finn", "NEIN! Bloß nicht wenden!", .25),
    ("f4", "finn", "Da kommt ein Laster! Warnblinker an! Ganz an den Rand!", 2.0),
    ("f5", "finn", "Raus! Hinter die Leitplanke!", .5),
    ("o4", "oma", "Finn … du hast uns gerade das Leben gerettet.", .6),
    ("g1", "herbert", "Finn? Ich hab's im Radio gehört! Bleibt, wo ihr seid! Ich komm euch ENTGEGEN!", .35),
    ("f6", "finn", "Opa … NEIN!", .3),
    ("r2", "radio", "Achtung, Autofahrer! Auf der A7 ist jetzt ein ZWEITER Falschfahrer unterwegs!", .5),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
