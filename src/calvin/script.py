"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("h1", "erz", "Finde den Lastwagen! Du hast ZWEI Sekunden.", 1.5),
    ("h2", "erz", "Nicht gesehen? Dennis auch nicht. Und der fährt gerade 290.", .25),
    ("h3", "erz", "Drei Chancen hatte er, das hier zu verhindern. Und wer in diesem Lkw sitzt … das glaubst du mir erst am Ende.", .45),
    ("a1", "erz", "Drei Wochen vorher. Dennis holt sein Traumauto ab: BMW M4 Competition. 510 PS.", .15),
    ("c1", "calvin", "Alter, hör dir DAS an!", 2.3),
    ("o1", "oma", "Ach Dennis … wer so schnell fährt, der kann doch gar nicht mehr GUCKEN!", .15),
    ("c2", "calvin", "Oma, hier ist kein Tempolimit. Alles legal!", .3),
    ("a2", "erz", "Ist das legal? Ja. Aber Chance eins: weg.", .6),
    ("b1", "erz", "Dann geht sein Clip viral. 250 km/h. Und sein bester Kumpel Finn schickt eine Sprachnachricht.", .5),
    ("f1", "finn", "Bruder! 250 ist Kindergarten. Mach die 290!", .3),
    ("b2", "erz", "Ein Satz hätte gereicht: Lass es. Chance zwei: weg.", .6),
    ("m1", "erz", "Chance drei ist eine Rechnung. Rechne mit! Bei 290 fliegst du 80 Meter weit. In EINER Sekunde. "
                  "Dein Fernlicht? Reicht ungefähr 200. Eine Sekunde, bis dein Fuß auf der Bremse ist: 80 Meter. "
                  "Dann noch rund 330 Meter Bremsweg. 410 Meter brauchst du. 200 siehst du. Den Rest fährst du BLIND. "
                  "Genau das hat Oma gemeint.", .6),
    ("n1", "erz", "Mittwoch, 23 Uhr 58. Dennis drückt auf Aufnahme.", .15),
    ("c3", "calvin", "Okay Leute … 290. Los geht's!", 2.4),
    ("n2", "erz", "Weit vor ihm: ein Lkw mit 80. Der Fahrer sitzt seit Stunden am Steuer und hat nur einen Gedanken.", .2),
    ("g1", "herbert", "Noch zwanzig Minuten … dann bin ich zu Hause.", .3),
    ("n3", "erz", "Vor ihm schleicht ein Transporter. Blick in den Spiegel. Zwei kleine Lichter. Ganz weit weg.", .2),
    ("g2", "herbert", "Hm. Das passt.", .3),
    ("n4", "erz", "Er zieht rüber.", .5),
    ("c4", "calvin", "Nein, nein, NEIN!", 3.4),
    ("k1", "erz", "Dennis hat Glück. Er wacht im Krankenhaus auf. Arm gebrochen. Bein gebrochen. Drei Rippen durch. Auto: Schrott. Führerschein: weg. "
                  "Im Bett daneben, nur zur Kontrolle: der Lkw-Fahrer. Kein Kratzer. Dann fliegt die Tür auf. Finn rennt rein. Aber nicht zu Dennis.", .35),
    ("f2", "finn", "Opa?! Opa!", .7),
    ("k2", "erz", "In dem Lkw saß Finns Großvater.", 1.0),
    ("r1", "erz", "Fahr nur so schnell, dass du da anhalten kannst, wo du noch siehst. Das heißt Sichtfahrgebot. "
                  "Und es gilt IMMER. Auch ohne Tempolimit.", .4),
    ("q1", "erz", "Und jetzt ehrlich: Hättest DU den Lkw am Anfang gesehen? Schau nochmal hin.", .4),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
