"""Herr Weber – Das Erbe. Segment list: who speaks which clip of which take.

Voices (ElevenLabs eleven_v4, 2 takes each, chosen take in assets/pflege/voice/takes.json):
  erzaehler – Hendryk (warm narrator, one take for the whole story -> same tone up to the question),
  weber – Reinhardt Ego, thomas – Robin ([crying] [whispers]), anrufbeantworter – Victoria.

Each scene is a list of segments (speaker, clip_start, clip_end, pause_before[, fx]).
Story (~1 min): the son never came; at the funeral he reveals they had a fight three years ago and he
wanted to apologise next week – too late. Then the second letter "Für Thomas. Falls er doch kommt."
"""
TITLE = "Das Erbe von Herrn Weber"

SCENES = [
    ("hook",      [("erzaehler", 0.00, 4.25, 0.15)]),
    ("karten",    [("erzaehler", 4.95, 10.60, 0.20)]),
    ("allein",    [("erzaehler_weihnachten", 0.00, 3.60, 0.15)]),
    ("umschlag",  [("erzaehler", 26.05, 29.40, 0.15), ("weber", 6.05, 9.50, 0.10)]),
    ("uhr",       [("erzaehler", 29.95, 31.15, 1.30)]),
    ("sohn",      [("erzaehler", 31.70, 36.20, 0.50), ("thomas", 0.30, 7.76, 0.10)]),
    ("brief",     [("erzaehler", 41.05, 45.60, 0.20)]),
    ("brief_det", [("weber", 10.35, 12.96, 0.05)]),
    ("testament", [("erzaehler", 46.15, 50.95, 0.20)]),
    ("ende",      [("erzaehler", 68.05, 73.28, 0.30)]),
]

# all voices are played 3 % faster (pitch kept) – tighter pacing
SPEED = 1.03

# words shown bigger + yellow in the captions
PUNCH = {"Geheimnis.", "gestritten.", "entschuldigen.", "spät.", "geschummelt.", "91,", "nie.", "Tod", "Familie.", "stirbt", "Sonntag",
         "rangegangen.", "zweiter", "Thomas.", "gültig.", "sechs", "Wochen,", "auszuschlagen.",
         "Haus", "Erbe"}
