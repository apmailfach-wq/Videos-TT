"""Voice script for 'Endstation Führerschein' (real case first, then our made-up version)."""

VOICES = {
    # speaker: (edge-tts voice, rate, pitch)
    "navi":   ("de-DE-TanjaNeural", "-6%", "+0Hz"),
    "erz":    ("de-DE-ConradNeural", "+8%", "-2Hz"),      # Sprecher
    "oma":    ("de-AT-IngridNeural", "+6%", "-14Hz"),
    "fahrer": ("de-AT-JonasNeural", "+0%", "+0Hz"),
    "durch":  ("de-DE-KatjaNeural", "-4%", "+0Hz"),       # Durchsage
    "kontr":  ("de-DE-ChristophNeural", "+4%", "-4Hz"),   # Kontrolleur
    "pol":    ("de-DE-KillianNeural", "+0%", "-6Hz"),
}

# (id, speaker, text, pause_after_seconds)
LINES = [
    ("navi1", "navi", "Bitte wenden.", 0.3),
    ("e1", "erz", "Stuttgart, kurz vor zwei Uhr nachts. Ein Mann biegt ab — direkt in den Bahntunnel.", 0.15),
    ("e2", "erz", "Vorbei an mehreren Haltestellen. Bis die Reifen platt sind. Die Polizei vermutet: Alkohol.", 0.3),
    ("e3", "erz", "Aber was, wenn jemand auf die Bahn gewartet hätte?", 0.3),
    ("oma1", "oma", "Hauptbahnhof?", 0.1),
    ("fah1", "fahrer", "Ich … äh …", 0.1),
    ("oma2", "oma", "Rutsch rüber!", 0.3),
    ("durch", "durch", "Bitte zurückbleiben. Der Kofferraum schließt.", 0.3),
    ("kon1", "kontr", "Fahrschein?", 0.15),
    ("fah2", "fahrer", "Hab ich nicht.", 0.15),
    ("kon2", "kontr", "Führerschein?", 1.0),
    ("pol", "pol", "Den nehm ich.", 0.2),
    ("oma3", "oma", "Schade. Endlich war mal einer pünktlich.", 0.3),
    ("e4", "erz", "Für das Auto: Endstation. Für den Führerschein auch.", 0.3),
    ("navi2", "navi", "Ich hab doch gesagt: Bitte wenden.", 0.12),
]

# ElevenLabs voices (eleven_v4), used by el_import.py
EL_VOICES = {
    "navi": "Elke Collins", "erz": "Daniel Dark", "oma": "Elinor", "fahrer": "Kalle",
    "durch": "Bettina", "kontr": "Christoph", "pol": "Ingo",
}

# playback tempo per speaker for the ElevenLabs takes (keeps the video at <= 40 s)
EL_TEMPO = {"erz": 1.2, "oma": 1.08, "fahrer": 1.08, "kontr": 1.08, "pol": 1.08, "navi": 1.05, "durch": 1.08}
