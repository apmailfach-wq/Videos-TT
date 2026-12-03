"""Exportiert das URTEIL MAL! Bildpaket: Figuren, Gerichtssaal, Requisiten als PNG + Übersichtsblatt + ZIP.

python3 export_pack.py   ->  ../../urteil-mal-bildpaket/  und  ../../urteil-mal-bildpaket.zip
Quelle der Wahrheit bleibt der Code (chars.py / render.py); das Paket ist die Bild-Referenz zum Hochladen.
"""
import os
import shutil
from pathlib import Path

os.environ.setdefault("EP", "timeline03")
from PIL import Image, ImageDraw  # noqa: E402

import chars  # noqa: E402
import render  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "urteil-mal-bildpaket"
NAMES = {"richard": "Richter Richard", "klaus": "Anwalt Klaus", "horst": "Gerichtsdiener Horst",
         "dennis": "Dennis Krueger", "sabine": "Sabine Krueger"}
# je Figur: (Ausdruck, Pose, Extra, Mund offen)
SET = {
    "richard": [("deadpan", "", "", 0), ("brow", "", "", 0), ("tired", "facepalm", "", 0), ("shock", "", "", 2),
                ("deadpan", "", "", 2)],
    "klaus": [("smug", "", "", 0), ("dramatic", "finger", "", 2), ("outraged", "", "", 2), ("smug", "fist", "", 0)],
    "horst": [("puzzled", "", "", 0), ("proud", "finger", "", 2), ("longing", "", "", 0), ("proud", "mop", "", 0)],
    "dennis": [("upset", "", "", 0), ("outraged", "finger", "", 2), ("shout", "fist", "", 2), ("shock", "", "", 2),
               ("nervous", "", "sweat", 0), ("tired", "", "", 0)],
    "sabine": [("bored", "", "", 0), ("smug", "", "", 0), ("innocent", "", "", 0), ("puzzled", "", "", 0),
               ("smug", "", "", 2)],
}


def crop(im):
    b = im.getbbox()
    return im.crop(b) if b else im


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "figuren").mkdir(parents=True)
    (OUT / "gerichtssaal").mkdir()
    (OUT / "requisiten").mkdir()
    thumbs = []
    for n, rows in SET.items():
        for i, (ex, pose, extra, mouth) in enumerate(rows):
            sp = crop(chars.sprite(n, ex, mouth, False, (0.0, 0.1), pose, extra, 0))
            fn = f"{n}_{i + 1:02d}_{ex}{'_' + pose if pose else ''}{'_spricht' if mouth else ''}.png"
            sp.save(OUT / "figuren" / fn)
            if i == 0:
                thumbs.append((NAMES[n], sp))
    # Gerichtssaal
    render.build_background().convert("RGB").save(OUT / "gerichtssaal" / "hintergrund_wand_boden.jpg", quality=90)
    for name, (lay, _y) in [("richterbank", render.build_bench()), ("tische_klaeger_beklagte", render.build_tables()),
                            ("gelaender", render.build_rail()), ("beine_dennis_sabine_klaus", render.build_legs())]:
        lay.save(OUT / "gerichtssaal" / f"{name}.png")
    # komplette Totale aus Folge 3 (Szene q13)
    sc = render.Scene()
    t = next(e["start"] for e in sc.events if e.get("cam", ("",))[0] == "wide" and e.get("pause")) + 0.3
    sc.render(t, int(t * 30)).convert("RGB").save(OUT / "gerichtssaal" / "totale_komplett_beispiel.jpg", quality=90)
    # Requisiten
    pl, _ = render.props_layer("none", False, False)
    crop(pl).save(OUT / "requisiten" / "richtertisch_tasse_ruhe_hammer.png")
    for fn, args in [("saugroboter_schaetzelein.png", (False, True)), ("saugroboter_mit_kussmund.png", (True, True)),
                     ("saugroboter_lacht_zunge.png", (False, True, True, True, 1))]:
        crop(render.robot_layer(*args)[0]).save(OUT / "requisiten" / fn)
    # Übersichtsblatt
    sheet = Image.new("RGB", (5 * 360, 860), (236, 228, 214))
    d = ImageDraw.Draw(sheet)
    f = render.font(render.F_INTER, 30)
    for i, (title, sp) in enumerate(thumbs):
        s = min(330 / sp.width, 760 / sp.height)
        im = sp.resize((int(sp.width * s), int(sp.height * s)), Image.LANCZOS)
        sheet.paste(im, (i * 360 + (360 - im.width) // 2, 820 - im.height), im)
        d.text((i * 360 + 180, 30), title, font=f, fill=(20, 16, 24), anchor="mm")
    sheet.save(OUT / "00_UEBERSICHT_figuren.jpg", quality=88)
    (OUT / "LIESMICH.txt").write_text(
        "URTEIL MAL! – Bildpaket (Figuren, Gerichtssaal, Requisiten)\n\n"
        "Bei neuer Folge: 00_UEBERSICHT_figuren.jpg + gerichtssaal/totale_komplett_beispiel.jpg hochladen\n"
        "und dazu schreiben: 'Figuren und Gerichtssaal exakt so wie im Bildpaket, Code in src/urteilmal/'.\n\n"
        "Figuren (PNG, transparent): Richter Richard, Anwalt Klaus, Gerichtsdiener Horst (Schnurrbart, graue Hose),\n"
        "Dennis Krueger (gruener Pulli, 7), Sabine Krueger (rosa Teddyjacke, Creme-Schal).\n"
        "Gerichtssaal: Wand mit Siegel 'RECHT HABEN ≠ RECHT BEKOMMEN', Richterbank, Tische, Gelaender.\n"
        "Requisiten: Tasse RUHE, Hammer, Saugroboter 'Schaetzelein'.\n", encoding="utf-8")
    z = shutil.make_archive(str(ROOT / "urteil-mal-bildpaket"), "zip", OUT)
    print("ok", z, os.path.getsize(z) // 1024, "KB")


if __name__ == "__main__":
    main()
