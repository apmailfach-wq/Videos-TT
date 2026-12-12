"""Der Mantel – Segmentliste.

Stimmen (ElevenLabs eleven_v4, je 2 Takes, gewählter Take in assets/mantel/voice/takes.json):
  erzaehler – Hendryk (Warm German Narrator), oma – Oma Elisabeth.
Jede Szene: Liste von (Sprecher, clip_start, clip_end, pause_davor). Lange Sprechpausen werden herausgeschnitten.
Die Bildwechsel (SHOTS in render.py) laufen unabhängig von diesen Audio-Segmenten.
"""
TITLE = "Der Mantel für 12 €"
HOOK = "1,2 Mio. € – oder ihr Mantel?"
CTA = "Was würdest du tun? A oder B?"

SCENES = [
    ("hook1", [("erzaehler_hook", 0.00, 4.15, 0.02)]),   # Eins Komma zwei Millionen Euro – in einem Mantel für zwölf Euro.
    ("hook2", [("erzaehler_hook", 4.72, 7.45, 0.15)]),   # Und dann will ihn eine alte Frau zurück.
    ("a", [("erzaehler", 0.00, 4.30, 0.45)]),     # Drei Tage vor Weihnachten … Mantel.
    ("c", [("erzaehler", 6.05, 7.25, 0.15)]),     # In der Innentasche:
    ("d", [("erzaehler", 7.50, 8.80, 0.05)]),     # ein Lottoschein.
    ("e", [("erzaehler", 8.90, 10.00, 0.10)]),    # Sechs Richtige.
    ("f", [("erzaehler", 10.40, 12.90, 0.10)]),   # Eins Komma zwei Millionen Euro.
    ("g", [("erzaehler", 13.05, 14.60, 0.15)]),   # Der Schein ist anonym.
    ("h", [("erzaehler", 14.90, 17.15, 0.10)]),   # Wer ihn einlöst, bekommt das Geld.
    ("i", [("erzaehler", 17.50, 19.25, 0.15)]),   # Morgen läuft die Frist ab.
    ("j", [("erzaehler", 20.00, 22.45, 0.30)]),   # Du denkst an die Mahnung …
    ("k", [("erzaehler", 22.65, 25.90, 0.15)]),   # An deine Tochter …
    ("l", [("erzaehler", 26.10, 28.70, 0.30)]),   # Dann hörst du an der Kasse eine alte Frau.
    ("oma", [("oma", 0.30, 9.95, 0.25)]),         # Haben Sie noch den grauen Mantel? …
    ("m", [("erzaehler", 28.90, 30.78, 0.40)]),   # Sie will nur den Mantel zurück.
    ("n", [("erzaehler", 30.82, 32.60, 0.10)]),   # Von dem Schein weiß sie nichts.
    ("o", [("erzaehler", 32.95, 35.62, 0.40)]),   # Gibst du ihr den Mantel – mit dem Schein?
    ("p", [("erzaehler", 35.70, 37.10, 0.15)]),   # Oder nur den Mantel?
]

SPEED = 1.08

PUNCH = {"zwölf", "zurück.", "Euro.", "Lottoschein.", "Richtige.", "Millionen", "anonym.", "Morgen", "Mahnung", "Fahrrad",
         "gestorben.", "nichts.", "Schein?", "Mantel?"}
