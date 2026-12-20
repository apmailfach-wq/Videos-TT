import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sim import simulate, LANDER, CX, CY, RINGS, GAP, BALL_R, FPS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "bundesland"; OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920
F_HEAD = str(ROOT / "fonts/Unbounded_900Black.ttf")
F_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_K = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
RING_COL = ["#ff3b6b", "#ffb020", "#29d8ff", "#9b6bff"]
def font(p, s): return ImageFont.truetype(p, s)


def emoji(ch, size):
    im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((80, 80), ch, font=font(F_EMO, 109), embedded_color=True, anchor="mm")
    return im.resize((size, size), Image.LANCZOS)


_ball_cache = {}
def ball_img(i, r):
    key = (i, r)
    if key in _ball_cache: return _ball_cache[key]
    s = 4; R = r * s; im = Image.new("RGBA", (2 * R, 2 * R)); d = ImageDraw.Draw(im)
    k, name, st = LANDER[i]
    if st == "BY":
        d.rectangle([0, 0, 2 * R, 2 * R], fill="#ffffff")
        step = R // 2
        for yy in range(-2 * R, 4 * R, step):
            for xx in range(-2 * R, 4 * R, step):
                if ((xx + yy) // step) % 2 == 0:
                    d.polygon([(xx, yy + step / 2), (xx + step / 2, yy), (xx + step, yy + step / 2), (xx + step / 2, yy + step)], fill="#1e88e5")
    else:
        n = len(st)
        for j, c in enumerate(st):
            d.rectangle([0, j * 2 * R / n, 2 * R, (j + 1) * 2 * R / n + 1], fill=c)
    mask = Image.new("L", im.size); ImageDraw.Draw(mask).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
    im.putalpha(mask)
    d = ImageDraw.Draw(im)
    d.ellipse([2, 2, 2 * R - 3, 2 * R - 3], outline="#ffffff", width=max(4, R // 9))
    d.text((R, R + s), k, font=font(F_K, int(R * 0.62)), fill="#ffffff", anchor="mm", stroke_width=int(R * 0.12), stroke_fill="#000000")
    # Glanzlicht
    hl = Image.new("RGBA", im.size); ImageDraw.Draw(hl).ellipse([R * 0.45, R * 0.25, R * 1.0, R * 0.6], fill=(255, 255, 255, 70))
    im = Image.alpha_composite(im, hl)
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    _ball_cache[key] = im
    return im


def background():
    bg = Image.new("RGB", (W, H), "#0b1020"); d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(11 + 14 * t), int(16 + 6 * t), int(32 + 30 * (1 - abs(t - .45) * 2))))
    return bg
BG = background()


def draw_rings(img, gaps, pulse=None):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for k, R in enumerate(RINGS):
        g = math.degrees(gaps[k]); gw = math.degrees(GAP)
        wdt = 12 if not (pulse and k in pulse) else 18
        d.arc([CX - R, CY - R, CX + R, CY + R], g + gw, g - gw + 360, fill=RING_COL[k], width=wdt)
    glow = lay.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(glow); img.alpha_composite(glow); img.alpha_composite(lay)


def text_c(d, y, txt, f, fill="#fff", stroke=0, sf="#000"):
    d.text((W // 2, y), txt, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sf)


def header(img, remaining):
    d = ImageDraw.Draw(img)
    f = font(F_HEAD, 62)
    text_c(d, 268, "WELCHES", f, stroke=6)
    w1 = d.textlength("BUNDESLAND ", font=f); w2 = d.textlength("IST DAS", font=f)
    text_c(d, 345, "BUNDESLAND", f, fill="#ffd400", stroke=6)
    t3 = "IST DAS BESTE?"; w3 = d.textlength(t3, font=f)
    x3 = (W - w3 - 74) // 2
    d.text((x3, 422), t3, font=f, fill="#fff", anchor="lm", stroke_width=6, stroke_fill="#000")
    img.alpha_composite(emoji("🏆", 64), (int(x3 + w3 + 10), 390))
    fs = font(F_B, 32)
    msg = ("Wer zuletzt drin bleibt, gewinnt" if remaining == 16 else
           "Der Sieger steht fest!" if remaining <= 1 else f"Noch {remaining} im Kreis")
    text_c(d, 478, msg, fs, fill="#c9d4ff")


def ranking(img, ranks, highlight=None):
    """ranks: dict platz -> land-index"""
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
    x0s = [60, 500]; y0 = 1300; rh = 33
    f = font(F_B, 27); fn = font(F_K, 27)
    for p in range(1, 17):
        col = 0 if p <= 8 else 1; row = (p - 1) % 8
        x = x0s[col]; y = y0 + row * rh
        box = [x - 10, y - 15, x + 400, y + 15]
        if p == highlight:
            d.rounded_rectangle(box, 10, fill=(255, 212, 0, 255))
        elif p in ranks:
            d.rounded_rectangle(box, 10, fill=(255, 255, 255, 34))
        else:
            d.rounded_rectangle(box, 10, outline=(255, 255, 255, 40), width=2)
    img.alpha_composite(ov); d = ImageDraw.Draw(img)
    for p in range(1, 17):
        col = 0 if p <= 8 else 1; row = (p - 1) % 8
        x = x0s[col]; y = y0 + row * rh
        tc = "#111" if p == highlight else "#fff"
        d.text((x + 34, y), f"{p}.", font=fn, fill=tc if p != 1 or p in ranks else "#ffd400", anchor="rm")
        if p in ranks:
            img.alpha_composite(ball_img(ranks[p], 13), (x + 44, y - 13))
            d.text((x + 76, y), LANDER[ranks[p]][1], font=f, fill=tc, anchor="lm")
        else:
            d.text((x + 76, y), "?", font=f, fill="#6f7aa8", anchor="lm")


def frame(fr, ranks, banner=None, highlight=None):
    img = BG.copy().convert("RGBA")
    draw_rings(img, fr["gaps"])
    for i, (x, y, out, rank, lvl) in enumerate(fr["balls"]):
        if math.hypot(x - CX, y - CY) < RINGS[-1] + 70:
            img.alpha_composite(ball_img(i, BALL_R), (int(x - BALL_R), int(y - BALL_R)))
    remaining = 16 - len([p for p in ranks if p > 1 or len(ranks) == 16])
    header(img, remaining)
    ranking(img, ranks, highlight)
    if banner:
        d = ImageDraw.Draw(img)
        bw = 760; bx = (W - bw) // 2; by = 1195
        d.rounded_rectangle([bx, by, bx + bw, by + 74], 22, fill="#e30613", outline="#fff", width=4)
        text_c(d, by + 38, banner, font(F_HEAD, 34))
    return img


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    frames, events, hits = simulate(seed)
    print(len(frames) / FPS, [(round(f / FPS, 1), LANDER[i][1], r) for f, i, r in events])
    def ranks_at(f): return {r: i for (ef, i, r) in events if ef <= f and r != 1}
    # Bild 1: Start
    frame(frames[20], {}).convert("RGB").save(OUT / "mock-1-start.png")
    # Bild 2: Mitte, gerade fliegt jemand raus
    ef, ei, er = events[7]
    frame(frames[ef + 4], ranks_at(ef), banner=f"RAUS! PLATZ {er}: {LANDER[ei][1].upper()}", highlight=er).convert("RGB").save(OUT / "mock-2-raus.png")
    # Bild 3: Finale
    ef, ei, er = events[-1]
    rk = {r: i for (_, i, r) in events}
    img = frame(frames[-1], rk, banner=None, highlight=1)
    d = ImageDraw.Draw(img)
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse([CX - 470, CY - 430, CX + 470, CY + 430], fill=190)
    m = m.filter(ImageFilter.GaussianBlur(60))
    img.paste(Image.new("RGBA", (W, H), (5, 8, 20, 255)), (0, 0), m)
    img.alpha_composite(ball_img(ei, 150), (CX - 150, CY - 170))
    img.alpha_composite(emoji("👑", 150), (CX - 75, CY - 330))
    d = ImageDraw.Draw(img)
    text_c(d, CY + 215, f"PLATZ 1: {LANDER[ei][1].upper()}", font(F_HEAD, 54), fill="#ffd400", stroke=6)
    fb = font(F_B, 36); t = "Stimmt das? Schreib's in die Kommentare"
    tw = d.textlength(t, font=fb); x = (W - tw - 52) // 2
    d.text((x, CY + 290), t, font=fb, fill="#fff", anchor="lm", stroke_width=3, stroke_fill="#000")
    img.alpha_composite(emoji("👇", 46), (int(x + tw + 8), CY + 266))
    img.convert("RGB").save(OUT / "mock-3-sieger.png")
