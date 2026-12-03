"""Cover images (TikTok „Titelbild“, 1080x1920 PNG) for the five series videos.

All important content sits inside the centre 1080x1440 band (y 240–1680), because the
profile grid crops covers to 3:4.

    python3 covers.py        # -> ../../covers/*.png
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageChops

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mentality"))
sys.path.insert(0, str(HERE.parent / "urteil"))
import mentality as m  # noqa: E402

OUT = HERE.parents[1] / "covers"
OUT.mkdir(exist_ok=True)
W, H, S = 1080, 1920, 2
Pen = m.Pen


def finish(canvas, glow, name):
    img = canvas.reduce(S).convert("RGB")
    glow = glow.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR)
    img = ImageChops.screen(img, glow)
    img.save(OUT / name, optimize=True)
    print("wrote", OUT / name)


def headline(p, lines, y0, size=100, colors=None):
    for i, ln in enumerate(lines):
        s = size
        while p.tw(ln, m.F_BLACK, s) > 980:
            s -= 2
        p.text(W / 2, y0 + i * size * 1.12, ln, m.F_BLACK, s, (colors or [m.WHITE] * len(lines))[i],
               stroke=6, sfill=(10, 6, 18))


def stamp(canvas, lines, cx, cy, size=58, ang=-5, scale=1.0):
    im = m.stamp_img(tuple(lines), size).rotate(ang, resample=Image.BICUBIC, expand=True)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.BICUBIC)
    canvas.alpha_composite(im, (int(cx * S - im.width / 2), int(cy * S - im.height / 2)))


def die1_cover(n, head, scene, stamp_lines, name):
    canvas = m.bg_image().copy()
    glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    p, g = Pen(canvas), Pen(glow, 0.5)
    m.draw_dust(p, 3.0)
    m.label_pill(p, g, 270, "DIE 1 %.", gold=True)
    headline(p, head, 420, 104, [m.WHITE, m.GOLD])
    pz = p.zoomed(1.45, 540 * (1 - 1.45), 1290 * (1 - 1.45))
    gz = g.zoomed(1.45, 540 * (1 - 1.45), 1290 * (1 - 1.45))
    scene(pz, gz, 1290)
    stamp(canvas, stamp_lines, W / 2, 1470, 50, -4, 1.0)
    p.text(W / 2, 1610, f"TEIL {n}/3", m.F_HEAD_B, 40, (200, 190, 220))
    finish(canvas, glow, name)


def scene_heimweg(p, g, y):
    m.ground(p, y)
    m.car(p, g, 380, y, m.GREY, head=True, lights=True)
    m.police(p, g, 720, y, 0.0, s=1.3)
    p.text(380, y - 190, "0,6 ‰", m.F_MONO, 44, m.RED)


def scene_silvester(p, g, y):
    m.ground(p, y)
    m._T[0] = 0
    m.stick(p, g, 330, y, m.pose_point(1.5), m.GREY, False)
    m.box(p, 470, y, "F2", m.RED, w=70, h=56)
    m.firework(p, g, 560, y - 300, 0.55, (255, 200, 90), r=170, n=60, seed=7, col2=(255, 110, 160))
    m.firework(p, g, 800, y - 240, 0.45, (130, 200, 255), r=120, n=46, seed=8, col2=m.WHITE)


def scene_geschenke(p, g, y):
    m.ground(p, y)
    m.stick(p, g, 330, y, m.pose_sad(), m.GREY, False)
    m.box(p, 560, y - 150, "GUTSCHEIN", m.GOLD, w=300, h=150, sub="50 €  ·  2024")
    # bin
    p.poly([(700, y - 140), (840, y - 140), (822, y), (718, y)], fill=m.BLACK)
    p.line([(700, y - 140), (840, y - 140), (822, y), (718, y), (700, y - 140)], m.ENV, 6)
    p.line([(690, y - 150), (850, y - 150)], m.ENV, 8)
    p.line([(560, y - 80), (640, y - 60), (720, y - 120)], (200, 190, 150), 4)


def urteil_cover(n, head, sub, extra, name, last="BEIDE?"):
    canvas = m.bg_image().copy()
    glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    p, g = Pen(canvas), Pen(glow, 0.5)
    p.text(W / 2, 270, "URTEIL MAL.", m.F_HEAD, 64, m.WHITE)
    p.text(W / 2, 360, f"TEIL {n}" if isinstance(n, int) else "POLIZEI-KONTROLLE · TEIL 1", m.F_HEAD_B, 40, (190, 180, 210))
    headline(p, head, 470, 118, [m.WHITE, m.WHITE])
    # A / B / BEIDE buttons
    for (s_, col), x in zip([("A", m.WHITE), ("B", m.WHITE), (last, m.GOLD)], (225, 430, 740)):
        w2 = 90 if len(s_) == 1 else 200
        p.rect(x - w2, 790, x + w2, 915, outline=col, width=7, r=30)
        p.text(x, 808, s_, m.F_HEAD, 70 if len(s_) == 1 else 60, col)
    extra(canvas, p, g)
    p.text(W / 2, 1560, sub, m.F_BLACK, 52, m.GOLD)
    if g is not None:
        g.rect(140, 1560, 940, 1630, fill=(90, 65, 10))
    finish(canvas, glow, name)


def urteil1_extra(canvas, p, g):
    import urteil_mal as u  # noqa: E402  (imported late: it switches the shared palette to black)
    u.gavel(p, g, 620, 1080, -0.35)
    p.rect(380, 1330, 720, 1385, fill=(120, 76, 44), r=10)
    m.burst(p, g, 540, 1340, 0.5, m.GOLD, r=230, n=28)


def urteil2_extra(canvas, p, g):
    import urteil_mal as u  # noqa: E402
    im = u.receipt_img(("80 €", "Motor", "warmlaufen", "§ 30 StVO")).rotate(6, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(im, (int((W / 2) * S - im.width / 2), int(1000 * S)))


def urteil3_extra(canvas, p, g):
    import urteil_mal as u  # noqa: E402
    im = u.receipt_img(("100 €", "+ 1 Punkt", "Start-Stopp", "zählt nicht")).rotate(-6, resample=Image.BICUBIC,
                                                                                  expand=True)
    canvas.alpha_composite(im, (int((W / 2) * S - im.width / 2), int(1000 * S)))


def polizei1_extra(canvas, p, g):
    pz = p.zoomed(1.5, 540 * (1 - 1.5), 1330 * (1 - 1.5))
    gz = g.zoomed(1.5, 540 * (1 - 1.5), 1330 * (1 - 1.5))
    m.ground(pz, 1330)
    m.police(pz, gz, 700, 1330, 0.0, s=1.1)
    m.stick(pz, gz, 430, 1330, m.pose_point(1.3), m.WHITE, False)


if __name__ == "__main__":
    die1_cover(1, ["4 Glühwein?", "Ich fahr noch."], scene_heimweg,
               ["0,6 ‰ = 500 €", "2 PUNKTE", "1 MONAT FAHRVERBOT"], "cover-die-1-prozent-1-weihnachtsmarkt.png")
    die1_cover(2, ["Böller am 28.12.?", "Ist doch egal."], scene_silvester,
               ["BUSSGELD", "BIS 10.000 €"], "cover-die-1-prozent-2-silvester.png")
    die1_cover(3, ["Gutschein von 2024?", "Weg damit."], scene_geschenke,
               ["50 € IM MÜLL"], "cover-die-1-prozent-3-geschenke.png")
    urteil_cover(1, ["Wer wird", "bestraft?"], "4 Fälle · Schaffst du 4/4?", urteil1_extra,
                 "cover-urteil-mal-teil1.png")
    urteil_cover(2, ["Wer muss", "zahlen?"], "Fall 2 kriegt fast jeden", urteil2_extra,
                 "cover-urteil-mal-teil2.png")
    urteil_cover(3, ["Wer muss", "zahlen?"], "Fall 2 überrascht fast jeden", urteil3_extra,
                 "cover-urteil-mal-teil3.png")
    urteil_cover("POLIZEI", ["Polizei-", "kontrolle:"], "Was musst du wirklich?", polizei1_extra,
                 "cover-urteil-mal-polizei-teil1.png", last="KEINER?")
