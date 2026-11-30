"""Render fullprice-silvester.mp4 (1080x1920, 30 fps).

"Full Price – Silvester-Edition": three people think New Year's Eve will be
cheap; a till receipt prints for each of them, "ERWARTET 0,00 €" gets crossed
out and the real price (fine / prison) is stamped on. Dark night sky with
fireworks, karaoke captions, tag-a-friend CTA. No music: the trend sound is
added in the TikTok app.

    python3 build_audio.py     # -> build/fullprice/voice.wav + timeline.json
    python3 render.py          # -> ../../fullprice-silvester.mp4
    python3 render.py preview 1 4 12 20 34   # stills -> build/fullprice/stills/
"""
import json
import math
import random
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "fullprice"
FONTS = ROOT / "fonts"
OUT = ROOT / "fullprice-silvester.mp4"
W, H, FPS = 1080, 1920, 30

F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HEAD_B = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf"
F_MONO_B = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"

BG = (13, 15, 24)
WHITE = (255, 255, 255)
INK = (24, 24, 28)
GREY = (120, 124, 134)
YELLOW = (255, 214, 10)
RED = (232, 44, 52)
TEAL = (20, 170, 150)
PAPER = (250, 248, 242)
FIREWORK = [(255, 214, 10), (255, 90, 120), (90, 200, 255), (140, 255, 160), (255, 150, 60)]

CASES = [
    {"name": "KEVIN", "date": "28.12.", "item": ["Böller gezündet –", "3 Tage zu früh"],
     "thought": "„kostet doch nix“", "label": "BUSSGELD", "amount": "bis 10.000 €",
     "count": 10000, "law": "§ 23 Abs. 2 1. SprengV · § 41 SprengG"},
    {"name": "DENNIS", "date": "29.12.", "item": ["Böller aus Polen –", "ohne dt. Zulassung"],
     "thought": "„Schnäppchen!“", "label": "STRAFTAT", "amount": "bis 3 Jahre Haft",
     "count": None, "law": "§ 40 Sprengstoffgesetz"},
    {"name": "MARCO", "date": "31.12.", "item": ["Rakete auf den", "eigenen Kumpel"],
     "thought": "„war doch nur Spaß“", "label": "GEF. KÖRPER-\nVERLETZUNG", "amount": "6 Mon. – 10 Jahre",
     "count": None, "law": "§ 224 StGB"},
]

TL = json.loads((BUILD / "timeline.json").read_text())
PH = {p["tag"]: p for p in TL["phrases"]}
DUR = TL["duration"]


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_back(x, s=1.7):
    x = clamp01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def since(tag, t, key="start"):
    return t - PH[tag][key]


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def ctext(d, y, s, f, fill, stroke=0, sfill=(0, 0, 0), x=W // 2):
    d.text((x, y), s, font=f, fill=fill, anchor="mt", stroke_width=stroke, stroke_fill=sfill)


# ---------------------------------------------------------------- background
random.seed(7)
BURSTS = []
for i in range(int(DUR / 1.1) + 2):
    side = random.choice([0, 1])
    BURSTS.append({
        "t": i * 1.1 + random.uniform(-0.3, 0.3),
        "x": random.uniform(80, 330) if side == 0 else random.uniform(750, 1000),
        "y": random.uniform(380, 1350),
        "c": random.choice(FIREWORK),
        "n": random.randint(18, 28),
        "r": random.uniform(120, 200),
    })


def draw_bg(img, t):
    d = ImageDraw.Draw(img)
    # vertical gradient
    for y in range(0, H, 8):
        k = y / H
        d.rectangle([0, y, W, y + 8], fill=mix((24, 20, 48), BG, min(1, k * 1.6)))
    for b in BURSTS:
        a = t - b["t"]
        if not 0 <= a < 1.6:
            continue
        p = ease_out(a / 1.1)
        fade = 1 - clamp01((a - 0.3) / 1.3)
        col = mix(BG, b["c"], 0.55 * fade)
        for k in range(b["n"]):
            ang = 2 * math.pi * k / b["n"]
            r = b["r"] * p
            x = b["x"] + math.cos(ang) * r
            y = b["y"] + math.sin(ang) * r + 40 * a * a
            rr = 5 * fade + 1
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
            r2 = r * 0.82
            x2 = b["x"] + math.cos(ang) * r2
            y2 = b["y"] + math.sin(ang) * r2 + 40 * a * a
            d.line([x2, y2, x, y], fill=mix(BG, b["c"], 0.3 * fade), width=3)


def draw_header(img, t):
    d = ImageDraw.Draw(img)
    f = font(F_HEAD_B, 34)
    label = "SILVESTER-EDITION"
    tw = text_w(d, label, f)
    d.rounded_rectangle([W / 2 - tw / 2 - 26, 175, W / 2 + tw / 2 + 26, 233], 29, fill=YELLOW)
    ctext(d, 184, label, f, INK)
    pulse = 1 + 0.03 * math.sin(t * 6)
    fh = font(F_HEAD, int(104 * pulse))
    ctext(d, 255, "FULL PRICE", fh, WHITE, stroke=4, sfill=(0, 0, 0))
    ctext(d, 385, "Keine Rechtsberatung · Stand Nov. 2026", font(F_BODY, 26), (150, 154, 170))


# ---------------------------------------------------------------- stamps
def stamp_img(lines, color, size=96, pad=34):
    f = font(F_HEAD, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    ws = [text_w(tmp, s, f) for s in lines]
    lh = int(size * 1.15)
    w, h = max(ws) + pad * 2, lh * len(lines) + pad * 2 - int(size * 0.15)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, w + 10, h + 10], 18, outline=color + (255,), width=10)
    for i, s in enumerate(lines):
        d.text(((w + 20) / 2, 10 + pad + i * lh - size * 0.08), s, font=f, fill=color + (255,), anchor="mt")
    return im


@lru_cache(maxsize=None)
def cached_stamp(lines, color, size):
    return stamp_img(list(lines), color, size)


def paste_stamp(img, st, cx, cy, angle, prog):
    """Slam-in: scale 1.8 -> 1 with fade."""
    if prog <= 0:
        return
    sc = 1 + 0.8 * (1 - ease_out(prog / 0.18))
    im = st.rotate(angle, resample=Image.BICUBIC, expand=True)
    if sc != 1:
        im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
    if prog < 0.18:
        a = im.getchannel("A").point(lambda v: int(v * clamp01(prog / 0.18)))
        im.putalpha(a)
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def shake(t, hits):
    dx = dy = 0.0
    for h in hits:
        a = t - h
        if 0 <= a < 0.35:
            amp = 18 * (1 - a / 0.35)
            dx += amp * math.sin(a * 90)
            dy += amp * math.cos(a * 70)
    return int(dx), int(dy)


# ---------------------------------------------------------------- scenes
def draw_hook(img, t):
    d = ImageDraw.Draw(img)
    # name chips
    names = ["KEVIN", "DENNIS", "MARCO"]
    f = font(F_HEAD_B, 38)
    xs = [235, 540, 845]
    for i, n in enumerate(names):
        p = ease_back((t + 0.25 - i * 0.18) / 0.35)
        if p <= 0:
            continue
        y = 520 + (1 - p) * 60
        tw = text_w(d, n, f)
        d.rounded_rectangle([xs[i] - tw / 2 - 24, y, xs[i] + tw / 2 + 24, y + 66], 33,
                            fill=(40, 44, 66), outline=(90, 96, 130), width=3)
        d.text((xs[i], y + 12), n, font=f, fill=WHITE, anchor="mt")
    ctext(d, 650, "dachten:", font(F_HAND, 86), (200, 204, 220))
    fb = font(F_HEAD, 112)
    wob = math.sin(t * 9) * 4
    ctext(d, 770, "SILVESTER", fb, WHITE, stroke=5)
    ctext(d, 905 + wob, "WIRD BILLIG.", fb, YELLOW, stroke=5)
    s = since("spoiler", t)
    if s >= 0:
        p = ease_out(s / 0.25)
        ctext(d, 1065, "SPOILER:", font(F_HEAD_B, 52), mix(BG, WHITE, p))
    s2 = since("spoiler2", t)
    if s2 >= 0:
        q = ease_out(s2 / 0.25)
        d.line([110, 975, 110 + 860 * q, 955], fill=RED, width=16)
    paste_stamp(img, cached_stamp(("VOLLER", "PREIS"), RED, 104), W / 2, 1250, -7, s2)


def receipt(case, t, ph):
    """Return the receipt RGBA image for a case at time t."""
    rw, rh = 780, 890
    im = Image.new("RGBA", (rw, rh + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # paper with zig-zag bottom
    pts = [(0, 0), (rw, 0), (rw, rh)]
    for x in range(rw, -1, -30):
        pts.append((x, rh + (15 if (x // 30) % 2 else 0)))
    pts.append((0, rh))
    d.polygon(pts, fill=PAPER)
    fm = font(F_MONO, 34)
    fmb = font(F_MONO_B, 40)
    cx = rw // 2
    d.text((cx, 34), "*** SILVESTER-KASSE ***", font=fm, fill=GREY, anchor="mt")
    d.text((cx, 92), f"KUNDE: {case['name']}", font=font(F_MONO_B, 54), fill=INK, anchor="mt")
    d.text((cx, 162), f"DATUM: {case['date']}", font=fm, fill=GREY, anchor="mt")

    def dashed(y):
        for x in range(40, rw - 40, 26):
            d.line([x, y, x + 14, y], fill=(170, 170, 170), width=3)
    dashed(222)
    for i, line in enumerate(case["item"]):
        d.text((50, 248 + i * 50), line, font=fmb, fill=INK)
    dashed(362)
    # expected price line
    ys = 392
    d.text((50, ys), "ERWARTET:", font=fmb, fill=INK)
    d.text((rw - 50, ys), "0,00 €", font=fmb, fill=INK, anchor="ra")
    real = t - ph["real"]
    if real >= 0:
        p = ease_out(real / 0.3)
        d.line([40, ys + 26, 40 + (rw - 80) * p, ys + 22], fill=RED, width=9)
        d.text((50, ys + 70), "REALITÄT:", font=fmb, fill=mix(PAPER, RED, p))
    # label + amount
    lab = t - ph["label"]
    if lab >= 0:
        lines = case["label"].split("\n")
        fl = font(F_HEAD, 66 if len(lines) == 1 else 56)
        sc = 1 + 0.6 * (1 - ease_out(lab / 0.16))
        for i, ln in enumerate(lines):
            f2 = font(F_HEAD, int(fl.size * sc))
            d.text((cx, 540 + i * 68), ln, font=f2, fill=RED, anchor="mt")
    am = t - ph["amount"]
    if am >= 0:
        ya = 540 + 68 * len(case["label"].split("\n")) + 24
        if case["count"]:
            v = int(case["count"] * ease_out(am / 0.9))
            txt = "bis " + f"{v:,}".replace(",", ".") + " €"
        else:
            txt = case["amount"]
        sc = 1 + 0.5 * (1 - ease_out(am / 0.16))
        f3 = font(F_HEAD, int(58 * sc))
        tw = text_w(d, txt, f3)
        d.rounded_rectangle([cx - tw / 2 - 22, ya - 10, cx + tw / 2 + 22, ya + 80 * sc], 14, fill=RED)
        d.text((cx, ya), txt, font=f3, fill=WHITE, anchor="mt")
        d.text((cx, ya + 108), case["law"], font=font(F_MONO, 26), fill=GREY, anchor="mt")
        d.text((cx, ya + 150), "Danke für Ihren Einkauf!", font=font(F_MONO, 30), fill=INK, anchor="mt")
    return im


def draw_case(img, t, i):
    c = CASES[i]
    pre = f"c{i}_"
    ph = {
        "start": PH[pre + "intro"]["start"],
        "thought": PH[pre + "thought"]["start"],
        "real": PH[pre + "real"]["start"],
        "label": PH[pre + "label"]["start"],
        "amount": PH[pre + "amount"]["start"],
    }
    a = t - ph["start"]
    d = ImageDraw.Draw(img)
    # case counter
    ctext(d, 440, f"FALL {i + 1}/3", font(F_HEAD_B, 36), (170, 176, 200))
    r = receipt(c, t, ph)
    # receipt "prints" upward out of a slot
    p = ease_out(a / 0.45)
    ry = 505 + (1 - p) * 700
    rot = -2.5 + i * 2.5
    rimg = r.rotate(rot, resample=Image.BICUBIC, expand=True)
    alpha = rimg.getchannel("A").point(lambda v: int(v * clamp01(a / 0.2)))
    rimg.putalpha(alpha)
    img.alpha_composite(rimg, (int(W / 2 - rimg.width / 2), int(ry)))
    # thought bubble
    th = t - ph["thought"]
    if th >= 0:
        q = ease_back(th / 0.3)
        txt = c["thought"]
        f = font(F_HAND, int(70 * max(q, 0.01)))
        bub = Image.new("RGBA", (620, 170), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bub)
        tw = text_w(bd, txt, f)
        bd.rounded_rectangle([310 - tw / 2 - 30, 20, 310 + tw / 2 + 30, 140], 50, fill=TEAL)
        bd.text((310, 40), txt, font=f, fill=WHITE, anchor="mt")
        fade = 1 - clamp01((t - ph["real"]) / 0.25)
        if fade <= 0:
            fade = 0.0
        bub.putalpha(bub.getchannel("A").point(lambda v: int(v * fade)))
        bub = bub.rotate(5, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(bub, (W - bub.width - 10, 1000))
    # big "VOLLER PREIS" stamp after amount
    am = t - ph["amount"] - 0.9
    paste_stamp(img, cached_stamp(("VOLLER", "PREIS"), RED, 50), 860, 1400, -10, am)


def draw_cta(img, t):
    d = ImageDraw.Draw(img)
    a = since("cta", t)
    ctext(d, 520, "Kennst du einen", font(F_HEAD_B, 62), WHITE)
    words = PH["cta"]["words"]
    names = ["KEVIN", "DENNIS", "MARCO"]
    starts = [words[3]["start"], words[4]["start"], words[6]["start"]]
    f = font(F_HEAD, 92)
    for i, n in enumerate(names):
        lit = t >= starts[i]
        p = ease_back((t - starts[i]) / 0.3) if lit else 0
        y = 640 + i * 125
        col = YELLOW if lit else (70, 74, 96)
        sc = 1 + 0.15 * (1 - clamp01((t - starts[i]) / 0.3)) if lit else 1
        ctext(d, y, n + ("?" if i == 2 else ""), font(F_HEAD, int(92 * sc)), col, stroke=4)
    s2 = since("cta2", t)
    if s2 >= 0:
        p = ease_back(s2 / 0.3)
        st = cached_stamp(("MARKIER", "IHN"), YELLOW, 92)
        paste_stamp(img, st, W / 2 - 40, 1185, -6, s2)
        # arrow toward the comment / share rail on the right
        q = ease_out((s2 - 0.2) / 0.4)
        if q > 0:
            x0, y0 = 800, 1130
            x1, y1 = x0 + 170 * q, y0 + 120 * q
            d.line([x0, y0, x1, y1], fill=YELLOW, width=14)
            ang = math.atan2(y1 - y0, x1 - x0)
            for s in (-0.6, 0.6):
                d.line([x1, y1, x1 - 50 * math.cos(ang + s), y1 - 50 * math.sin(ang + s)], fill=YELLOW, width=14)
    s3 = since("cta3", t)
    if s3 >= 0:
        ctext(d, 1340, "…bevor er den vollen Preis zahlt.", font(F_HAND, 74),
              mix(BG, WHITE, ease_out(s3 / 0.3)))


# ---------------------------------------------------------------- captions
def caption_chunks():
    chunks = []
    for p in TL["phrases"]:
        cur = []
        for w in p["words"]:
            cur.append(w)
            if len(cur) == 3 or sum(len(x["text"]) for x in cur) > 16 or w["text"][-1] in ".,:?–":
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        end = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else DUR
        out.append((c[0]["start"], min(end, c[-1]["end"] + 0.5), c))
    return out


CHUNKS = caption_chunks()


def draw_captions(img, t):
    d = ImageDraw.Draw(img)
    for s, e, words in CHUNKS:
        if s <= t < e:
            f = font(F_BODY, 66)
            parts = [w["text"] for w in words]
            gap = 20
            widths = [text_w(d, p, f) for p in parts]
            total = sum(widths) + gap * (len(parts) - 1)
            x = W / 2 - total / 2
            pop = 1 - ease_out((t - s) / 0.12)
            y = 1460 + 12 * pop
            for wobj, wd in zip(words, widths):
                col = YELLOW if wobj["start"] <= t < wobj["end"] + 0.08 else WHITE
                d.text((x, y), wobj["text"], font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
                x += wd + gap
            break


# ---------------------------------------------------------------- frame
def frame(n):
    t = n / FPS
    img = Image.new("RGBA", (W, H), BG + (255,))
    draw_bg(img, t)
    hits = [PH[k]["start"] for k in ("spoiler2", "c0_label", "c1_label", "c2_label", "cta2")]
    hits += [PH[f"c{i}_amount"]["start"] + 0.9 for i in range(3)]
    dx, dy = shake(t, hits)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_header(layer, t)
    if t < PH["c0_intro"]["start"]:
        draw_hook(layer, t)
    elif t < PH["c1_intro"]["start"]:
        draw_case(layer, t, 0)
    elif t < PH["c2_intro"]["start"]:
        draw_case(layer, t, 1)
    elif t < PH["cta"]["start"]:
        draw_case(layer, t, 2)
    else:
        draw_cta(layer, t)
    img.alpha_composite(layer, (dx, dy))
    draw_captions(img, t)
    # white flash on hard cuts
    for k in ("c0_intro", "c1_intro", "c2_intro", "cta"):
        a = t - PH[k]["start"]
        if 0 <= a < 0.1:
            img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.5 * (1 - a / 0.1))
    return img.convert("RGB").tobytes()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        out = BUILD / "stills"
        out.mkdir(parents=True, exist_ok=True)
        for s in sys.argv[2:]:
            n = int(float(s) * FPS)
            Image.frombytes("RGB", (W, H), frame(n)).save(out / f"t{float(s):05.1f}.png")
            print("saved", out / f"t{float(s):05.1f}.png")
        return
    total = int(DUR * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", str(BUILD / "voice.wav"),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT)],
        stdin=subprocess.PIPE)
    with Pool() as pool:
        for i, buf in enumerate(pool.imap(frame, range(total), chunksize=8)):
            ff.stdin.write(buf)
            if i % 150 == 0:
                print(f"{i}/{total}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
