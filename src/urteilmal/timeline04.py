"""URTEIL MAL! Folge 04 – Ehemann zu verkaufen.

EP=timeline04 python3 audio.py && EP=timeline04 python3 render.py
Stimmen: Richard = Hans, Sabine = DeMandy, Dennis = Kermin, Sprecher = Leon (23.mp3 wiederverwendet).
"""
from timeline import SPEAKERS  # noqa: F401

BUILD = "ehemann_verkauf"
VOICE = "voice04"
OUT = "urteil-mal-04-ehemann-zu-verkaufen.mp4"
TEMPO = 1.20
DOENER = "none"
HOOK = [("SIE WOLLTE IHREN", (230, 28, 44)), ("MANN VERKAUFEN!", (230, 28, 44))]
HOOK_Y = 470
HOOK_SIZE = 72
LAW_CARDS = [
    (0.05, "§ 138 BGB", "Vertrag über einen Menschen: nichtig"),
    (0.45, "§ 90 BGB", "Menschen sind keine Sachen"),
]
W = ("wide", 2160, 2000)
END_BIG = [("AB AUF DEN MOND?", (255, 220, 40)), ("SCHREIBT'S IN", (255, 255, 255)), ("DIE KOMMENTARE!", (255, 255, 255))]
END_Y = 640
END_SIZE = 56
END_FOLLOW = True
NR = {"richard": "norobe"}

EVENTS = [
    dict(id="r1", who="richard", text="Sie haben tatsächlich Ihren eigenen Ehemann zum Verkauf angeboten?!",
         cam=("richard", 780, 740), cam_dy=0.17, sub_y=1470, hook=True, expr={"richard": "shock"}, fx=["lines", "whoosh"]),
    dict(id="s1", who="sabine", text="Ja. Aber es wollte ihn keiner haben.", cam=("sabine", 1050, 950), pre=0.15,
         expr={"sabine": "bored"}),
    dict(id="d1", who="dennis", text="Einspruch! Ich bin schließlich ein Mensch!", cam=("dennis", 950, 880), pre=0.1,
         expr={"dennis": "outraged"}, pose={"dennis": "finger"}, fx=["lines", "shake"]),
    dict(id="q1", pause=0.35, cam=("sabine", 1000, 960), expr={"sabine": "smug"}),
    dict(id="s2", who="sabine", text="Das dachte ich auch. Die ersten drei Jahre.", cam=("sabine", 1050, 880),
         expr={"sabine": "smug"}),
    dict(id="q2", pause=0.6, cam=("dennis", 900, 840), expr={"dennis": "shock"}),
    dict(id="r2", who="richard", text="Und welchen Preis haben Sie verlangt?", cam=("richard", 1000, 950), pre=0.2,
         expr={"richard": "deadpan"}),
    dict(id="s3", who="sabine", text="Einen Euro. Selbstabholung.", cam=("sabine", 1000, 900), expr={"sabine": "bored"}),
    dict(id="ad", pause=2.4, ad=True, cam=("sabine", 1000, 980), expr={"sabine": "smug"}),
    dict(id="h1", who="horst", text="Ich nehm ihn!", cam=("horst", 1000, 900), pre=0.15,
         expr={"horst": "proud"}, pose={"horst": "finger"}),
    dict(id="q3", pause=0.6, cam=W, expr={"dennis": "shock", "sabine": "smug", "richard": "brow"},
         pose={"horst": "finger"}, look={"dennis": (1, -0.6), "sabine": (0.9, -0.7), "richard": (0.9, 0.4)}),
    dict(id="d2", who="dennis", text="Ich habe sie sogar kostenlos angeboten!", cam=("dennis", 1000, 920),
         expr={"dennis": "proud"}, pose={"dennis": "finger"}),
    dict(id="r3", who="richard", text="Wo denn bitte?", cam=("richard", 950, 900), pre=0.25, expr={"richard": "brow"}),
    dict(id="q4", pause=0.35, cam=("dennis", 900, 860), expr={"dennis": "proud"}),
    dict(id="d3", who="dennis", text="An der Eingangstür dieses Gerichts!", cam=("dennis", 900, 820),
         expr={"dennis": "proud"}, pose={"dennis": "finger"}, fx=["sting"]),
    dict(id="door", pause=1.9, door=True, cam=W),
    dict(id="q5", pause=0.9, cam=W, music=False, fx=["cricket"],
         expr={"richard": "shock", "sabine": "shock", "klaus": "outraged", "horst": "puzzled"},
         look={"richard": (-0.8, 0.8), "sabine": (-1, 0.1), "klaus": (-1, 0.1), "horst": (-0.9, 0.7)}),
    dict(id="r4", who="richard", text="Und dafür habe ich Jura studiert.", cam=("richard", 1000, 900), pre=0.2,
         expr={"richard": "tired"}, pose={"richard": "facepalm"}),
    dict(id="rb1", pause=0.6, cam=("richard", 1050, 1050), expr={"richard": "tired"}, fx=["whoosh"]),
    dict(id="rb2", pause=0.7, cam=("richard", 1050, 1000), expr={"richard": "deadpan"}, extra=NR),
    dict(id="r5", who="richard", text="Ich kündige. Sofort!", cam=("richard", 1000, 900), expr={"richard": "deadpan"},
         extra=NR),
    dict(id="h2", who="horst", text="Nächster Fall!", cam=("richard", 1050, 950), pre=0.35, horst_judge=True,
         hide={"richard"}, extra={"horst": "robe"}, expr={"horst": "proud"}, fx=["gavel"],
         bam_xy=(850, 300)),
    dict(id="law", pause=3.2, law=True, cam=("richard", 1150, 1080), horst_judge=True, hide={"richard"},
         extra={"horst": "robe"}, expr={"horst": "proud"}),
    dict(id="n2", who="sprecher", text="Mal ehrlich: Wer von euch würde seinen Partner am liebsten auf den Mond schießen? "
         "Oder hat's schon getan?", cam=("wide", 2160, 2000), pre=0.1, post=1.8, end=True, launch=0.7,
         horst_judge=True, hide={"richard"}, extra={"horst": "robe"},
         expr={"dennis": "shock", "sabine": "smug"}, pose={"sabine": "finger"},
         look={"sabine": (0.2, -1), "richard": (-0.6, -0.6), "klaus": (-0.6, -0.8), "horst": (-0.8, -0.6)}),
]
