"""URTEIL MAL! Folge 04 REMIX – Frau verkauft ihren Mann (dichtere Gags, Handy-Anzeige, Knaller-Kette).

EP=timeline04r python3 audio.py && EP=timeline04r python3 render.py
Drehbuch: episodes/urteil-mal/04b-ehemann-zu-verkaufen-remix.md
"""
from timeline import SPEAKERS  # noqa: F401
from timeline04 import LAW_CARDS, END_BIG, END_Y, END_SIZE, END_FOLLOW  # noqa: F401

BUILD = "ehemann_verkauf_remix"
VOICE = "voice04"
OUT = "urteil-mal-04-frau-verkauft-ihren-mann.mp4"
TEMPO = 1.25
DOENER = "none"
HOOK = [("FRAU", (255, 232, 0)), ("VERKAUFT", (255, 232, 0)), ("IHREN MANN!", (255, 232, 0))]   # knallgelb
HOOK_Y = 520
HOOK_SIZE = 100
W = ("wide", 2160, 2000)
NR = {"richard": "norobe"}
HJ = dict(horst_judge=True, hide={"richard"}, extra={"horst": "robe"})

EVENTS = [
    # ---- HOOK
    dict(id="r0", who="richard", text="Sie haben Ihren Ehemann im Internet zum Verkauf angeboten?!",
         cam=("richard", 780, 740), cam_dy=0.17, sub_y=1470, hook=True, expr={"richard": "shock"},
         pose={"richard": "phone"}, fx=["lines"]),   # kein Whoosh: erstes Wort muss klar hörbar sein
    dict(id="s1", who="sabine", text="Ja. Aber es wollte ihn keiner haben.", cam=("sabine", 1050, 950), pre=0.1,
         expr={"sabine": "bored"}),
    # ---- SZENE 2
    dict(id="d1", who="dennis", text="Einspruch! Ich bin schließlich ein Mensch!", cam=("dennis", 950, 880), pre=0.05,
         expr={"dennis": "outraged"}, pose={"dennis": "finger"}, fx=["lines", "shake"]),
    dict(id="q1", pause=0.3, cam=("sabine", 1000, 960), expr={"sabine": "smug"}),
    dict(id="s2", who="sabine", text="Das dachte ich auch. Die ersten drei Jahre.", cam=("sabine", 1050, 880),
         expr={"sabine": "smug"}),
    dict(id="k3", who="klaus", text="Hohes Gericht! Alle Angaben in der Anzeige waren absolut wahrheitsgemäß. "
         "Das Foto war nicht mal bearbeitet!", cam=("klaus", 1100, 950), pre=0.15,
         expr={"klaus": "dramatic"}, pose={"klaus": "finger"}, hide={"horst"}),
    dict(id="s4", who="sabine", text="Leider.", cam=("sabine", 950, 900), pre=0.1, expr={"sabine": "bored"}),
    # ---- SZENE 3
    dict(id="r2", who="richard", text="Und welchen Preis haben Sie verlangt?", cam=("richard", 1000, 950), pre=0.2,
         expr={"richard": "deadpan"}),
    dict(id="s3", who="sabine", text="Einen Euro. Selbstabholung.", cam=("sabine", 1000, 900), expr={"sabine": "bored"}),
    dict(id="ad0", pause=3.4, phone_ad=0, cam=("richard", 1000, 980)),
    dict(id="h1", who="horst", text="Ich nehm ihn!", cam=("horst", 1000, 900), pre=0.05,
         expr={"horst": "proud"}, pose={"horst": "finger"}),
    dict(id="ad1", pause=1.3, phone_ad=1, phone_t0=1.0, cam=("richard", 1000, 980), fx=["click"]),
    dict(id="s5", who="sabine", text="Verkauft!", cam=("sabine", 900, 860), expr={"sabine": "smug"},
         pose={"sabine": "finger"}),
    dict(id="rh", who="richard", text="Horst.", cam=("richard", 950, 950), pre=0.3, expr={"richard": "deadpan"}),
    dict(id="h3", who="horst", text="Keine Sorge, Herr Richter. Ich zahl bar.", cam=("horst", 1000, 920), pre=0.1,
         expr={"horst": "proud"}),
    # ---- SZENE 4
    dict(id="d2", who="dennis", text="Ich habe sie sogar kostenlos angeboten!", cam=("dennis", 1000, 920), pre=0.25,
         expr={"dennis": "proud"}, pose={"dennis": "finger"}),
    dict(id="r3", who="richard", text="Wo denn bitte?", cam=("richard", 950, 900), pre=0.2, expr={"richard": "brow"}),
    dict(id="d3", who="dennis", text="An der Eingangstür dieses Gerichts!", cam=("dennis", 900, 820), pre=0.15,
         expr={"dennis": "proud"}, pose={"dennis": "finger"}, fx=["sting"]),
    dict(id="door", pause=1.4, door=True, cam=W),
    dict(id="s6", who="sabine", text="Und? Hat jemand angerufen?", cam=("sabine", 1000, 920), expr={"sabine": "bored"}),
    dict(id="d5", who="dennis", text="Deine Mutter. Sie will dich auch nicht zurück. Sie ist bereit, mir sogar Schmerzensgeld "
         "zu bezahlen, wenn ich dich behalte.",
         cam=("dennis", 1000, 880), pre=0.1, expr={"dennis": "nervous"}, expr2={"dennis": "proud"}),
    dict(id="s9", who="sabine", text="Laber nicht. Meine Mutter zahlt nie für irgendwas.", cam=("sabine", 950, 860),
         pre=0.15, expr={"sabine": "bored"}),
    # ---- ENDE: KNALLER-KETTE
    dict(id="r4", who="richard", text="Dafür habe ich Jura studiert.", cam=("richard", 1000, 900), pre=0.35,
         expr={"richard": "tired"}, pose={"richard": "facepalm"}),
    dict(id="rb1", pause=0.5, cam=("richard", 1050, 1050), expr={"richard": "tired"}, fx=["whoosh"]),
    dict(id="r6", who="richard", text="Verrückte Welt. Ich bin ab jetzt im Urlaub.", cam=("richard", 1000, 900),
         expr={"richard": "deadpan"}, extra={"richard": "norobe_sun"}),
    dict(HJ, id="h2", who="horst", text="Nächster Fall!", cam=("richard", 1050, 950), pre=0.3, expr={"horst": "proud"},
         fx=["gavel"], bam_xy=(850, 300)),
    dict(HJ, id="h4", who="horst", text="Urteil: Beide verkauft. An mich. Für zwei Euro.", cam=("richard", 1000, 900),
         pre=0.2, expr={"horst": "proud"}),
    dict(HJ, id="hh", who="dennis", text="HORST!!", cam=("wide", 2160, 2000), expr={"dennis": "shout", "sabine": "shout"},
         fx=["lines", "shake"]),
    dict(HJ, id="h5", who="horst", text="Selbstabholung.", cam=("richard", 950, 900), pre=0.2, expr={"horst": "proud"}),
    dict(HJ, id="law", pause=2.3, law=True, cam=("richard", 1150, 1080), expr={"horst": "proud"}),
    dict(HJ, id="n2", who="sprecher", text="Mal ehrlich: Wer von euch würde seinen Partner am liebsten auf den Mond schießen? "
         "Oder hat's schon getan?", cam=("wide", 2160, 2000), pre=0.1, post=1.5, end=True, launch=0.7,
         expr={"dennis": "shock", "sabine": "smug"}, pose={"sabine": "finger"},
         look={"sabine": (0.2, -1), "klaus": (-0.6, -0.8)}),
]
