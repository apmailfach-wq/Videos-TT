"""POV Trend Lab: five 3-second parts (15 s), English voiceover."""
VOICE = "en-US-AndrewMultilingualNeural"
SLOT = 3.0        # seconds per part
LEAD = 0.10       # silence before the voice in each part (override per scene with "lead")
SCENES = [
    {"text": "Hey you! Want a viral hack?", "rate": "+5%"},
    {"text": "Step one: cue the faux split-screen vibe.", "rate": "+12%"},
    {"text": "Step two: snap, then switch looks.", "rate": "+5%"},
    {"text": "Step three: remix with your own trend line.", "rate": "+10%"},
    {"text": "Try it now, remix the trend, and search Viral Trends to share.", "rate": "+38%", "lead": -0.12},
]
