"""Herr Kowalski – Mein Patient erfindet jeden Tag einen neuen Beruf. Segment list.

Voices (ElevenLabs eleven_v4, 2 takes each, chosen take in assets/demenz/voice/takes.json):
  kevin – Synchro Sam (Alltagsbegleiter, tells the story), kowalski – Reinhardt Ego.

Each scene is a list of segments (speaker, clip_start, clip_end, pause_before).
The "album" scene is mostly silent (page rustle, three photos) and ends with Kevin's gasp.
"""
TITLE = "Mein Patient erfindet jeden Tag einen neuen Beruf"
HOOK = "Ich dachte, er erfindet das alles …"
CTA = "Drück + zum Folgen & kommentiere!"

SCENES = [
    ("intro",    [("kevin", 0.00, 5.56, 0.15)]),
    ("montag",   [("kowalski", 0.00, 1.70, 0.20)]),
    ("dienstag", [("kowalski", 1.80, 3.50, 0.15)]),
    ("mittwoch", [("kowalski", 3.60, 5.84, 0.15)]),
    ("nicken",   [("kevin", 5.56, 7.64, 0.20)]),
    ("tochter",  [("kevin", 7.64, 11.06, 0.15)]),
    ("album",    [("kevin", 11.06, 11.72, 3.90)]),
    ("wahr",     [("kevin", 11.72, 13.04, 0.05)]),
    ("zwinkern", [("kowalski", 5.84, 9.32, 0.20)]),
    ("pfleger",  [("kevin", 13.04, 18.20, 0.15)]),
    ("ende",     [("kevin", 18.20, 21.84, 0.25)]),
]

# voices 3 % faster (pitch kept) – the user's maximum
SPEED = 1.03

# words shown bigger + yellow in the captions
PUNCH = {"Demenz.", "Astronaut!", "Opernsänger!", "Rockstar!", "wahr.", "Fantasie.", "Pfleger …",
         "falsch", "Kommentare!"}
