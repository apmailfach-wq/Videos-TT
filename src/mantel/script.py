"""Der Mantel – Segmentliste.

Stimmen (ElevenLabs eleven_v4, je 2 Takes, gewählter Take in assets/mantel/voice/takes.json):
  erzaehler – Hendryk (Warm German Narrator), oma – Oma Elisabeth.
Jede Szene: Liste von (Sprecher, clip_start, clip_end, pause_davor). Lange Sprechpausen werden herausgeschnitten.
Die Bildwechsel (SHOTS in render.py) laufen unabhängig von diesen Audio-Segmenten.
"""
TITLE = "Der Mantel für 12 €"
HOOK = "15.000 € – oder ihr Mantel?"
CTA = "Was würdest du tun? A oder B?"

SCENES = [
    # erzaehler_geld = Neufassung ohne Lotto , erzaehler_15k = Betrag 15.000 €, erzaehler = Originalaufnahme
    ("hook1", [("erzaehler_15k", 0.00, 3.82, 0.02)]),    # Fünfzehntausend Euro – in einem Mantel für zwölf Euro.
    ("hook2", [("erzaehler_geld", 4.30, 6.60, 0.15)]),   # Und dann will ihn eine alte Frau zurück.
    ("a", [("erzaehler", 0.00, 4.30, 0.45)]),            # Drei Tage vor Weihnachten kaufst du im Sozialkaufhaus einen Mantel.
    ("c", [("erzaehler_15k", 3.86, 5.08, 0.15)]),        # In der Innentasche:
    ("d", [("erzaehler_15k", 5.08, 6.20, 0.05)]),        # ein Umschlag.
    ("e", [("erzaehler_15k", 6.20, 8.98, 0.10)]),       # Fünfzehntausend Euro. In bar.
    ("g", [("erzaehler_geld", 12.15, 14.12, 0.15)]),     # Kein Name. Keine Quittung.
    ("h", [("erzaehler_geld", 14.18, 15.45, 0.05)]),     # Niemand weiß davon.
    ("j", [("erzaehler", 20.00, 22.45, 0.30)]),          # Du denkst an die Mahnung auf dem Küchentisch.
    ("k", [("erzaehler", 22.65, 25.90, 0.15)]),          # An deine Tochter, die sich nur ein Fahrrad wünscht.
    ("l", [("erzaehler", 26.10, 28.70, 0.30)]),          # Dann hörst du an der Kasse eine alte Frau.
    ("oma", [("oma", 0.30, 9.95, 0.25)]),                # Haben Sie noch den grauen Mantel? …
    ("m", [("erzaehler_geld", 15.98, 17.70, 0.40)]),     # Sie will nur den Mantel zurück.
    ("n", [("erzaehler_geld", 17.90, 19.55, 0.10)]),     # Von dem Geld weiß sie nichts.
    ("o", [("erzaehler_geld", 19.90, 22.42, 0.40)]),     # Gibst du ihr den Mantel – mit dem Geld?
    ("p", [("erzaehler_geld", 22.50, 23.95, 0.15)]),     # Oder nur den Mantel?
]

SPEED = 1.08

PUNCH = {"zwölf", "zurück.", "Fünfzehntausend", "Umschlag.", "bar.", "Niemand", "Mahnung", "Fahrrad",
         "gestorben.", "nichts.", "Geld?", "Mantel?"}
