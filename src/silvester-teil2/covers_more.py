"""Clean covers for part 1 and the Mirko reply (same look as cover-teil2-clean.png)."""
import random
from PIL import Image, ImageDraw
import render as R

R.init()


def base():
    bg = R.make_bg(True)
    d = ImageDraw.Draw(bg)
    rnd = random.Random(4)
    for _ in range(70):
        x, y, r = rnd.randint(20, 1060), rnd.randint(60, 520), rnd.choice([2, 3, 3, 4, 5])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(120, 255)))
    return bg, d


def pill(d, text, y, col):
    f = R.font(R.F_HEAD, 54)
    tw = f.getlength(text)
    d.rounded_rectangle([540 - tw / 2 - 40, y, 540 + tw / 2 + 40, y + 90], radius=45, fill=col)
    d.text((540, y + 46), text, font=f, fill=R.PAPER, anchor="mm")


def big(d, text, y, size, col):
    fh = R.font(R.F_HEAD, size)
    while fh.getlength(text) > 1000:
        size -= 4
        fh = R.font(R.F_HEAD, size)
    d.text((540, y), text, font=fh, fill=col, anchor="ms", stroke_width=6, stroke_fill=(15, 18, 22))


def label(cat):
    f2 = cat == "F2"
    col = R.RED if f2 else R.TEAL
    w, h = 340, 420

    def fn(im, d, ss):
        S = ss
        d.rounded_rectangle([0, 0, w * S, h * S], radius=24 * S, fill=R.PAPER)
        d.rounded_rectangle([0, 0, w * S, 80 * S], radius=24 * S, fill=R.INK)
        d.rectangle([0, 50 * S, w * S, 80 * S], fill=R.INK)
        d.text((w / 2 * S, 42 * S), "KATEGORIE", font=R.font(R.F_HEAD, 30 * S), fill=R.PAPER, anchor="mm")
        d.rounded_rectangle([(w / 2 - 110) * S, 120 * S, (w / 2 + 110) * S, 280 * S], radius=26 * S, fill=col)
        d.text((w / 2 * S, 202 * S), cat, font=R.font(R.F_HEAD, 104 * S), fill=R.PAPER, anchor="mm")
        d.text((w / 2 * S, 350 * S), "ab 18" if f2 else "ab 12", font=R.font(R.F_HEAD_B, 40 * S), fill=R.INK,
               anchor="mm")
    return R.with_shadow(R.supersample(w, h, fn), dy=10, blur=12)


# ---------------- part 1
bg, d = base()
clk = R.clock_card("00:00")
bg.alpha_composite(clk, (540 - clk.width // 2, 200))
pill(d, "SILVESTER-RECHT", 560, R.RED)
big(d, "50.000 €", 810, 190, (255, 226, 0))
big(d, "BUSSGELD", 960, 140, R.PAPER)
big(d, "AN SILVESTER?", 1100, 110, R.PAPER)
env = R.envelope("BUSSGELDBESCHEID", w=520, h=300)
bg.alpha_composite(env.rotate(-4, expand=True, resample=Image.BICUBIC), (240, 1180))
st = R.stamp("50.000 €", R.RED, 70, fill=True).rotate(-8, expand=True, resample=Image.BICUBIC)
bg.alpha_composite(st, (540 - st.width // 2, 1390))
bg.convert("RGB").save(R.ROOT / "cover-teil1-clean.png")

# ---------------- Mirko reply
bg, d = base()
clk = R.clock_card("29.12.")
bg.alpha_composite(clk, (540 - clk.width // 2, 200))
pill(d, "ANTWORT AN MIRKO", 560, R.TEAL)
big(d, "SCHON JETZT", 800, 130, R.PAPER)
big(d, "IM LADEN?", 940, 130, R.PAPER)
big(d, "F1 ODER F2!", 1100, 140, (255, 226, 0))
l1 = label("F1").rotate(-6, expand=True, resample=Image.BICUBIC)
l2 = label("F2").rotate(6, expand=True, resample=Image.BICUBIC)
bg.alpha_composite(l1, (130, 1170))
bg.alpha_composite(l2, (560, 1170))
bg.convert("RGB").save(R.ROOT / "cover-mirko.png")
print("ok")
