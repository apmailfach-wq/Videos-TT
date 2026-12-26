"""Prüft gerenderte Bilder: gekreuzte Arme (cross), Körperteile im Boden (low), Hand greift daneben (miss). kreuz.py <Bilderordner>"""
import glob
import json
import sys

L = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]
for kind in ("cross", "low", "miss"):
    d = {}
    for j in L:
        for n, v in j.get(kind, []):
            d.setdefault(n, []).append((round(j["t"], 2), v))
    for n, v in d.items():
        print(kind, n, len(v), v[:: max(1, len(v) // 12)])
print(len(L), "Bilder geprueft")
