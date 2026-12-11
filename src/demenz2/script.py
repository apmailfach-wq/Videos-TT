"""Herr Kowalski und das Handy von Schwester Doris. Segment list.

Voices (ElevenLabs eleven_v4, 2 takes each, chosen take in assets/demenz2/voice/takes.json):
  kevin – Synchro Sam, doris – DeMandy (Saxonian), kowalski – Reinhardt Ego.
Each scene: list of (speaker, clip_start, clip_end, pause_before). "klingel" is silent (the phone rings).
"""
TITLE = "Mein Patient hat Demenz … angeblich"
HOOK = "Er hat Demenz … angeblich."
CTA = "Drück + zum Folgen & kommentiere!"

SCENES = [
    ("intro",    [("kevin", 0.00, 3.40, 0.10)]),
    ("gut",      [("kevin_nie", 0.00, 2.10, 0.10)]),
    ("doris",    [("doris", 0.40, 3.48, 0.10)]),
    ("unschuld", [("kowalski_brauch", 0.00, 3.40, 0.10)]),
    ("klingel",  [("kowalski", 3.60, 3.86, 1.90)]),
    ("herz",     [("kowalski", 3.86, 5.62, 0.05)]),
    ("fluester", [("kevin", 5.70, 8.36, 0.35)]),
    ("ende",     [("kevin", 8.36, 11.52, 0.10)]),
]

SPEED = 1.03

PUNCH = {"Demenz.", "nie.", "nichts!", "Handy", "Herzschrittmacher.", "zugibt.", "Kommentare!"}
