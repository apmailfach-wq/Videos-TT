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
    ("navi1", "navi", "Bitte wenden.", 1.0),
    ("e1", "erz", "Stuttgart, kurz vor zwei Uhr nachts. Ein Mann biegt ab. Direkt in den Bahntunnel.", 0.35),
    ("e2", "erz", "Er fährt an mehreren Haltestellen vorbei. Bis die Reifen platt sind. Die Polizei vermutet: Alkohol.", 1.1),
    ("e3", "erz", "Aber was, wenn jemand auf die Bahn gewartet hätte?", 0.9),
    ("oma1", "oma", "Hauptbahnhof?", 0.25),
    ("fah1", "fahrer", "Ich … äh …", 0.15),
    ("oma2", "oma", "Rutsch rüber!", 1.3),
    ("durch", "durch", "Bitte zurückbleiben. Der Kofferraum schließt.", 1.4),
    ("kon1", "kontr", "Fahrschein?", 0.3),
    ("fah2", "fahrer", "Hab ich nicht.", 0.35),
    ("kon2", "kontr", "Führerschein?", 2.0),
    ("pol", "pol", "Den nehm ich.", 0.5),
    ("oma3", "oma", "Schade. Endlich war mal einer pünktlich.", 1.0),
    ("e4", "erz", "Für das Auto: Endstation. Für den Führerschein auch.", 1.0),
    ("navi2", "navi", "Ich hab doch gesagt: Bitte wenden.", 0.9),
]
