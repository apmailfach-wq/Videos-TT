"""Drehbuch 'Der Chef hat immer Recht!' – 20 s, zwei Figuren, keine Erzählstimme."""

VOICES = {
    # Figur: (edge-tts Stimme, Grund-Pitch)
    "chef": "de-DE-ConradNeural",               # ~50, tief, dominant
    "mit":  "de-DE-FlorianMultilingualNeural",  # ~35, trocken, ironisch
}

# (id, Figur, Text, rate, pitch, gain_db, Start in s (Soll), Ziel-Ende spätestens)
LINES = [
    ("c1", "chef", "Warum sind Sie heute schon wieder zu spät?",              "+12%", "-6Hz",  2.0, 0.10),
    ("m1", "mit",  "Ich habe Ihre E-Mail gelesen.",                           "+4%",  "-4Hz",  0.0, None),
    ("c2", "chef", "Und?!",                                                   "+0%",  "+14Hz", 2.5, None),
    ("c3", "chef", "Flexibel heißt nicht, dass Sie kommen, wann Sie wollen!", "+14%", "-2Hz",  2.0, 4.25),
    ("m2", "mit",  "Ach so. Und wann darf ich gehen?",                        "+6%",  "-4Hz",  0.0, None),
    ("c4", "chef", "Wenn die Arbeit erledigt ist!",                           "+10%", "+8Hz",  3.5, None),
    ("m3", "mit",  "Interessant. Dann fangen Sie doch schon mal an.",         "+6%",  "-2Hz",  0.0, None),
    ("c5", "chef", "Sie sind gefeuert!",                                      "+8%",  "+16Hz", 4.5, 14.00),
    ("m4", "mit",  "Perfekt! Dann bin ich ja ab sofort maximal flexibel.",    "+8%",  "+0Hz",  0.5, None),
]
