"""Sprechertext für „Kino 1927 vs. 2027“ – ElevenLabs „Jan – Social Media Creator“ (eleven_v4), ein Take.
Jede Zeile = ein Abschnitt (id, Text mit Audio-Tags). Das Bild richtet sich nach diesen Abschnitten."""

VOICE_ID = "keqaIOtp0ePlmN5jgQfy"   # Jan – Social Media Creator
MODEL = "eleven_v4"

SEGMENTS = [
    ("hook", "[excited] So hat sich Kino in 100 Jahren verändert. [mischievously] Und pass bei den Snacks auf – da wird Opa erwischt."),
    ("t1", "[pause] [excited] 1927: zehn Pfennig, ein Zettel aus Papier."),
    ("t2", "2027? Einmal in die Kamera schauen. Fertig."),
    ("f1", "[pause] Damals im Film: kein Ton, nur Schwarz-Weiß. Und Oma schmilzt trotzdem dahin."),
    ("f2", "Bald sitzt du nicht mehr vor dem Film. Du bist IM Film!"),
    ("s1", "[pause] Den Ton macht ein Pianist – live, direkt neben der Leinwand."),
    ("s2", "2027 kommt der Sound nur zu dir, ohne Kopfhörer. [laughs] Oma hört: gar nichts."),
    ("n1", "[pause] Snacks? Bonbons aus der Papiertüte."),
    ("n2", "Heute: Geschmack per App, und die Drohne liefert. Und Opa? [whispers] Opa zieht heimlich am Vape … "
           "[excited] Rauchmelder! Roboter! [laughs] Erwischt."),
    ("b1", "[pause] Die Sitze damals: eine harte Holzbank. Aua."),
    ("b2", "2027 bewegt sich dein Sitz mit dem Film."),
    ("e1", "[pause] [curious] Aber jetzt die echte Frage: Wie sieht Kino 2127 aus? Schreib's in die Kommentare!"),
    ("e2", "[mischievously] In Teil 2 zeig ich dir die besten Ideen … [dramatically] und was Opa 2127 passiert. "
           "Folge mir, bevor es alle tun."),
]


def full_text():
    return " ".join(t for _, t in SEGMENTS)
