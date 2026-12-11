"""Herr Weber – Das Erbe. Segment list: who speaks which clip of which take.

Voices (ElevenLabs eleven_v4, 2 takes each, best take in assets/pflege/voice/takes.json):
  erzaehler – Hendryk (warm narrator), weber – Reinhardt Ego, thomas – Robin ([crying] [whispers]).

Each scene is a list of segments (speaker, clip_start, clip_end, pause_before).
"""
TITLE = "Das Erbe von Herrn Weber"

SCENES = [
    ("hook",      [("erzaehler", 0.00, 4.30, 0.20)]),
    ("karten",    [("erzaehler", 4.95, 10.30, 0.30), ("weber", 0.00, 3.75, 0.15)]),
    ("allein",    [("erzaehler", 11.05, 16.60, 0.30)]),
    ("umschlag",  [("erzaehler", 17.30, 20.85, 0.30), ("weber", 6.05, 9.50, 0.25)]),
    ("uhr",       [("erzaehler", 21.45, 23.45, 2.30)]),
    ("sohn",      [("erzaehler", 24.20, 25.70, 1.00), ("thomas", 0.00, 5.84, 0.15)]),
    ("brief",     [("erzaehler", 26.35, 30.90, 0.30)]),
    ("brief_det", [("weber", 10.35, 12.96, 0.20)]),
    ("testament", [("erzaehler", 31.40, 38.10, 0.30)]),
    ("ende",      [("erzaehler", 38.70, 42.40, 1.10)]),
]

# words shown bigger + yellow in the captions
PUNCH = {"Geheimnis.", "geschummelt.", "91,", "nie.", "Tod", "Familie.", "stirbt", "Sonntag",
         "rangegangen.", "zweiter", "Thomas.", "gültig.", "sechs", "Wochen,", "auszuschlagen.",
         "Haus", "Erbe"}
