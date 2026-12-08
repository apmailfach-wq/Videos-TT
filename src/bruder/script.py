"""Folge 1 – 'Deckst du ihn ein letztes Mal?' (Moral-Dilemma, 2D-Cartoon)."""
VOICE = "de-DE-ConradNeural"
RATE = "+20%"

# key, voiceover, on-screen text (oben), caption keywords (gelb)
SCENES = [
    {"key": "crash", "text": "Dein kleiner Bruder hat vor zehn Jahren ein Auto geklaut und einen Unfall gebaut.",
     "title": "Du nimmst die Schuld für deinen Bruder auf dich …"},
    {"key": "prison", "text": "Du hast die Schuld auf dich genommen. Und saßt fünf Jahre im Gefängnis.",
     "title": "5 Jahre."},
    {"key": "contrast", "text": "Heute bist du vorbestraft, findest kaum Arbeit. Und dein Bruder? Chirurg. Er hat dir sogar einen Job in seiner Klinik besorgt.",
     "title": "Du: vorbestraft. Er: Chirurg."},
    {"key": "door", "text": "Heute Abend steht er zitternd vor deiner Tür.",
     "title": "22:47 Uhr"},
    {"key": "mistake", "text": "Bei einer OP ist ihm ein schwerer Fehler passiert. Jetzt prüft die Klinik die Akte.",
     "title": "Falsches Medikament."},
    {"key": "plea", "text": "Er fleht dich an: Nimm wieder die Schuld auf dich. Sag, du hättest die Ampullen vertauscht.",
     "title": "„Bitte. Nur noch dieses eine Mal.“"},
    {"key": "stakes", "text": "Kommt die Wahrheit raus, verliert er seine Zulassung – und hunderte Patienten ihren besten Arzt.",
     "title": "Zulassung weg?"},
    {"key": "waiting", "text": "Am nächsten Morgen, im Wartezimmer. Neben dir: die Mutter des Patienten. Ihr Sohn liegt im Koma.",
     "title": "Sie weiß nicht, wer du bist."},
    {"key": "look", "text": "Sie weint leise. Und wartet auf Antworten.",
     "title": ""},
    {"key": "question", "text": "Seine Karriere und alle, die er noch retten könnte. Oder deine Freiheit – und die Wahrheit für diese Mutter. Deckst du ihn ein letztes Mal? Oder sagst du die Wahrheit?",
     "title": ""},
]

KEYWORDS = {"bruder", "unfall", "gefängnis", "fünf", "jahre", "vorbestraft", "chirurg", "pflegehelfer",
            "zitternd", "fehler", "akte", "schuld", "ampullen", "zulassung", "hunderte", "koma", "mutter",
            "weint", "antworten", "freiheit", "wahrheit", "deckst", "letztes"}
