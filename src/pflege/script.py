"""Herr Weber – Das Erbe. Segment list: who speaks which clip of which take.

Voices (ElevenLabs eleven_v4, 2 takes each, chosen take in assets/pflege/voice/takes.json):
  erzaehler – Hendryk (warm narrator, one take for the whole story -> same tone up to the question),
  weber – Reinhardt Ego, thomas – Robin ([crying] [whispers]), anrufbeantworter – Victoria.

Each scene is a list of segments (speaker, clip_start, clip_end, pause_before[, fx]).
Story: why Thomas "called every Sunday" and Weber "never answered" is only revealed at the end
(hearing aid with a dead battery, 156 messages on the answering machine) to keep people watching.
"""
TITLE = "Das Erbe von Herrn Weber"

SCENES = [
    ("hook",      [("erzaehler", 0.00, 4.25, 0.20)]),
    ("karten",    [("erzaehler", 4.95, 10.60, 0.25), ("weber", 0.00, 3.75, 0.15)]),
    ("sonntag",   [("erzaehler", 11.30, 19.75, 0.30)]),
    ("allein",    [("erzaehler", 20.35, 25.60, 0.25)]),
    ("umschlag",  [("erzaehler", 26.05, 29.40, 0.25), ("weber", 6.05, 9.50, 0.20)]),
    ("uhr",       [("erzaehler", 29.95, 31.15, 2.30)]),
    ("sohn",      [("erzaehler", 31.70, 36.20, 0.90), ("thomas", 1.05, 8.10, 0.25),
                   ("erzaehler", 36.75, 40.50, 0.25)]),
    ("brief",     [("erzaehler", 41.05, 45.60, 0.30)]),
    ("brief_det", [("weber", 10.35, 12.96, 0.15)]),
    ("testament", [("erzaehler", 46.15, 50.95, 0.30)]),
    ("fund",      [("erzaehler", 51.40, 55.22, 0.30)]),
    ("fund_det",  [("erzaehler", 55.22, 58.16, 0.00)]),
    ("telefon",   [("erzaehler", 58.16, 61.20, 0.00)]),
    ("ab",        [("anrufbeantworter", 0.00, 4.56, 0.45, "phone")]),
    ("nachricht", [("thomas", 9.30, 14.96, 0.70, "phone")]),
    ("reveal",    [("erzaehler", 61.60, 67.50, 0.40)]),
    ("ende",      [("erzaehler", 68.05, 73.28, 0.40)]),
]

# words shown bigger + yellow in the captions
PUNCH = {"Geheimnis.", "geklingelt.", "mehr.", "Hörgerät.", "leer.", "156", "Klingeln", "vergessen.", "geschummelt.", "91,", "nie.", "Tod", "Familie.", "stirbt", "Sonntag",
         "rangegangen.", "zweiter", "Thomas.", "gültig.", "sechs", "Wochen,", "auszuschlagen.",
         "Haus", "Erbe"}
