"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("h1", "erz", "Opa antwortet nicht. Und das Auto fährt hundertdreißig.", .2),
    ("f1", "finn", "Opa? OPA!", .25),
    ("e1", "erz", "Finn hat keinen Führerschein. Der Tempomat hält das Tempo. Und da vorne: Stauende!", .5),
    ("e2", "erz", "Ein einziger Knopf kann beide retten. A: Motor aus. B: Parkbremse. C: Warnblinker. Drei Sekunden!", 3.0),
    ("e3", "erz", "Es ist B! Lenkrad festhalten. Knopf ziehen. Und GEZOGEN halten. Viele moderne Autos machen dann eine Notbremsung.", .2),
    ("f2", "finn", "Halt an … halt an … HALT AN!", 1.0),
    ("e4", "erz", "Zwei Meter. Warnblinker an. Eins, eins, zwei.", .4),
    ("g1", "herbert", "Finn? Sind wir schon zu Hause?", .5),
    ("e5", "erz", "Und jetzt ehrlich: Weißt du, wo der Knopf in DEINEM Auto ist? Schick das dem, der immer neben dir sitzt.", .3),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
