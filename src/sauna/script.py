"""Sauna-Witz (deutsche Fassung eines alten russischen Anekdots).

Jede Zeile: (szene, sprecher, text). Szenen steuern das Bild, Sprecher die Stimme.
"""
VOICES = {
    "erz":    ("de-DE-FlorianMultilingualNeural", "+8%", "+0Hz"),   # Erzähler
    "mann":   ("de-DE-KillianNeural", "+14%", "+0Hz"),
    "kasse":  ("de-DE-AmalaNeural", "+6%", "+0Hz"),
    "sabine":  ("de-DE-SeraphinaMultilingualNeural", "+22%", "+0Hz"),
    "nicole":   ("de-DE-KatjaNeural", "+10%", "+0Hz"),
    "schrei": ("de-DE-KatjaNeural", "+16%", "+18Hz"),
}

LINES = [
    ("intro",   "erz",   "Ein Mann will in die Sauna. Aber heute ist … Damentag."),
    ("kasse",   "mann",  "Bitte, lasst mich rein! Es ist doch noch keiner da. Ich dusch nur ganz schnell und bin sofort wieder weg!"),
    ("kasse",   "kasse", "Na gut. Aber schnell rein und schnell wieder raus!"),
    ("dusche",  "erz",   "Er flitzt unter die Dusche. Da kommen zwei Frauen in die Umkleide. Der Mann versteckt sich hinter der Tür und lauscht."),
    ("story",   "sabine", "Nicole, stell dir vor! Ich war doch bei meiner Tochter im Ausland. Da waren wir in so einer ganz besonderen Sauna."),
    ("statuen", "sabine", "Du kommst rein, da stehen Statuen von nackten Männern. Ziehst du an ihrem … na, du weißt schon … zack, kriegst du einen Saunawedel! Ziehst du nochmal: zack, eine Schüssel!"),
    ("pose",    "erz",   "Der Mann hört das. Schnappt sich einen Saunawedel, eine Schüssel, stellt sich an die Tür … wie eine Statue."),
    ("entdeckt","nicole",  "Sabine, guck mal! Jetzt haben wir die auch! Pass auf, ich zeig dir, wie das geht."),
    ("ziehen",  "erz",   "Sie zieht. Zack, Wedel. Sie zieht nochmal. Zack, Schüssel. Und dann zieht sie … und zieht … und zieht …"),
    ("pointe",  "schrei","Tanjaaa! Komm schnell! Der ist sogar ein Shampoo-Spender!"),
    ("cta",     "erz",   "Schick das deinem Kumpel, der immer zu lange duscht!"),
]
