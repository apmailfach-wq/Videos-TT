"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("h1", "erz", "In zehn Sekunden kracht es. Und der Spiegel ist LEER.", .35),
    ("h2", "erz", "Der Fahrer guckt nach links. Nichts. Er setzt den Blinker.", .3),
    ("g2", "herbert", "Hm. Das passt.", .3),
    ("h3", "erz", "STOPP! Siehst du das Auto?", 1.3),
    ("a1", "erz", "Direkt neben ihm fährt ein knallgelber BMW. Für den Fahrer: komplett unsichtbar.", .3),
    ("a2", "erz", "Das ist der tote Winkel. Und rund um den Lkw gibt es gleich VIER davon: vorne, hinten, links und rechts.", .4),
    ("b1", "erz", "Merk dir einen Satz: Siehst du sein Gesicht nicht im Spiegel, sieht er DICH auch nicht.", 1.1),
    ("c1", "erz", "Und der BMW? Bremst. In letzter Sekunde. Denn am Steuer sitzt heute nicht Dennis.", .35),
    ("o1", "oma", "Der Dennis hat Fahrverbot. Jetzt fährt die OMA!", .5),
    ("q1", "erz", "Und jetzt ehrlich: Der BMW war von Anfang an im Bild. Schau nochmal hin.", .3),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
