"""Put captions, livestream, clock and sound on the 3D frames of build/bruder/frames4 -> bruder-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/bruder/frames4, then python3 render.py
THREE_DIR must point to the npm package "three".
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
os.environ["VOICE_DIR"] = "bruder"
os.environ["MUSIC"] = "1.0"
os.environ["SCRIPT_DIR"] = str(HERE)
sys.path[:0] = [str(HERE.parent / "calvin")]
from stage import BLK, BODY as SEMI, R, TOTAL, YEL, H, W, eb, at as w, s0  # noqa: E402
import film  # noqa: E402

FPS = 30
_D = json.load(open(R.BUILD / "data.json"))


def s1(k):
    """end of the spoken line, without the pause"""
    return _D["off"][k] + _D["dur"][k]


FR = Path(os.environ.get("FRAMES", R.BUILD / "frames4"))
SPEAK = {"oma": (255, 176, 240), "dennis": (150, 240, 160), "gaffer": (255, 222, 40), "polizist": (120, 205, 255)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
BLAST0, REW, START, HUSH, MAMA, REV, SEE, DROP, RUN, HIT, DOOR, FLEE, FREE, BOOM, PHONE, LAY, NO, MEM, HAND, GRIP, HUG, WAKE, PICK, END, POV, PUMP = (MK[k] for k in "BLAST0 REW START HUSH MAMA REV SEE DROP RUN HIT DOOR FLEE FREE BOOM PHONE LAY NO MEM HAND GRIP HUG WAKE PICK END POV PUMP".split())
BACK = START + .75                                                    # the clock starts here
SEC = round(BOOM - START)


def chip(im, x, y, text, fill, col, size, k=1., tilt=0., tip=False):
    f = R.font(BLK, size * 2)
    tw = int(f.getlength(text))
    g = Image.new("RGBA", (tw + 100, size * 2 + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    if tip:
        d.polygon([(g.width / 2 - 30, g.height - 34), (g.width / 2 + 30, g.height - 34), (g.width / 2, g.height)], fill=fill)
    d.rounded_rectangle([10, 10, g.width - 10, g.height - 30], 22, fill=fill, outline=INK, width=10)
    d.text((g.width / 2, (g.height - 20) / 2), text, font=f, fill=col, anchor="mm")
    g = g.rotate(tilt, Image.BICUBIC, expand=True).resize((max(1, int(g.width * k / 2)), max(1, int(g.height * k / 2))), Image.LANCZOS)
    im.paste(g, (int(x - g.width / 2), int(y - g.height / 2)), g)


def title(im, t):
    """hook: complete from the very first frame (cover picture)"""
    k = 1 + .07 * math.exp(-((t - .95) / .1) ** 2)
    if t > BLAST0 + .45:
        k *= max(.05, (BLAST0 + .6 - t) / .15)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.text((950, 200), "ER FILMT.", font=R.font(BLK, int(230 * 1240 / R.font(BLK, 230).getlength("ER FILMT."))), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([40, 395, 1860, 645], 44, fill=RED, outline=INK, width=20)
    d.text((950, 520), "UND WEISS NICHT, WEN.", font=R.font(BLK, int(200 * 1660 / R.font(BLK, 200).getlength("UND WEISS NICHT, WEN."))), fill=(255, 222, 40), anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(500 - g.width / 2), int(290 - g.height / 2)), g)


def rewind(im, t):
    """the picture runs backwards like an old tape"""
    if t < START:
        a = np.asarray(im).astype(np.int16)
        r = np.random.default_rng(int(t * 60))
        for _ in range(7):
            y = int(r.uniform(0, H - 90))
            n = int(r.uniform(12, 80))
            a[y:y + n] = np.roll(a[y:y + n], int(r.uniform(-130, 130)), axis=1)
        a[::6] = a[::6] * 6 // 10
        a[..., 0] = np.roll(a[..., 0], 10, axis=1)
        a[..., 2] = np.roll(a[..., 2], -10, axis=1)
        im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    k = .7 + .3 * eb((t - REW + .08) / .18, 1.7)
    if t > BACK - .12:
        k *= max(.05, (BACK - t) / .12)
    d = ImageDraw.Draw(im)
    if t < START:
        for x in (420, 510):                                           # rewind sign
            d.polygon([(x, 620), (x + 86, 566), (x + 86, 674)], fill=WHITE, outline=INK, width=6)
    chip(im, 500, 290, f"{SEC} SEKUNDEN", YEL, INK, 112, k, tilt=2)
    chip(im, 500, 440, "VORHER", YEL, INK, 112, k, tilt=2)


def clock(im, t, small=False):
    v = max(0, BOOM - t)
    hot = v < 10.5
    f = v % 1
    k = 1 + (.16 if v < 5.5 else .09) * max(0, (f - .7) / .3)
    q = f"0:{math.ceil(v):02d}"
    y = 350 if small else 330
    if not small:
        chip(im, 500, 195, "BIS ES KNALLT", RED, WHITE, 46, 1)
    size = (112 if small else 165) + (45 if v < 3.05 else 0)
    ImageDraw.Draw(im).text((500, y), q, font=R.font(BLK, int(size * k)), fill=(255, 70, 50) if hot else YEL, anchor="mm", stroke_width=15, stroke_fill=INK if not hot else (40, 6, 8))


def panel(im, box, r, a, col=(12, 12, 20)):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle(box, r, fill=int(255 * a))
    im.paste(col, (0, 0), m)


ALIVE = [("lena_04", "SIE LEBEN!!", (255, 120, 150)), ("timo.hh", "OMA!!!", (90, 180, 255)), ("kev99", "Ich heule", (120, 220, 130)), ("jojo", "Danke, Oma!", (255, 150, 175))]
LATE = [("lena_04", "LEBEN SIE NOCH??", (255, 120, 150)), ("timo.hh", "LUCA???", (90, 180, 255)), ("kev99", "Oh Gott", (120, 220, 130)), ("jojo", "BITTE ANTWORTET!!", (255, 150, 175)), ("mara_x", "Bitte lebt!", (190, 140, 255)), ("nico.b", "Ruft den Notarzt!", (110, 215, 215))]
CHAT = [("lena_04", "Krass!!", (255, 120, 150)), ("timo.hh", "Geh näher ran!", (90, 180, 255)), ("kev99", "Hahaha", (120, 220, 130)), ("jojo", "Wo ist das??", (255, 170, 70)), ("mara_x", "Film weiter!", (190, 140, 255)), ("nico.b", "Oh mein Gott", (110, 215, 215))]


def heart(d, x, y, s, col):
    d.ellipse([x - s, y - s * .8, x, y + s * .25], fill=col)
    d.ellipse([x, y - s * .8, x + s, y + s * .25], fill=col)
    d.polygon([(x - s * .95, y), (x + s * .95, y), (x, y + s)], fill=col)


def live(im, t, shock, ground=False):
    """interface of the livestream"""
    d = ImageDraw.Draw(im)
    panel(im, [64, 148, 470, 262], 57, .5)
    d.ellipse([74, 156, 172, 254], fill=(255, 200, 40), outline=WHITE, width=5)
    d.text((123, 206), "L", font=R.font(BLK, 58), fill=INK, anchor="mm")
    d.text((190, 188), "luca.live", font=R.font(BLK, 40), fill=WHITE, anchor="lm")
    n = 48211 + int((t - PHONE) * 900) if t >= PHONE else 5000 + int(max(0, t - POV) * 37)
    d.text((190, 232), f"{n:,}".replace(",", ".") + " Zuschauer", font=R.font(SEMI, 30), fill=(225, 225, 235), anchor="lm")
    p = .5 + .5 * math.sin(t * 7)
    d.rounded_rectangle([720, 164, 936, 246], 20, fill=(232, 33, 58))
    d.ellipse([742, 190, 772, 220], fill=tuple(int(232 + (255 - 232) * p) if i == 0 else int(120 + 135 * p) for i in range(3)))
    d.text((856, 206), "LIVE", font=R.font(BLK, 50), fill=WHITE, anchor="mm")
    stop = MAMA if shock else 1e9
    q = min(t, stop)
    if not ground and (not shock or t < MAMA + .1):
        for i in range(7):                                             # hearts rise at the right edge until the alert
            k = (q * .6 + i / 7) % 1
            heart(d, 885 + 34 * math.sin(k * 9 + i * 2), 1330 - 520 * k, 15 + 13 * min(1, k * 5) * (1 - k * .4), ((255, 60, 100), (255, 200, 60), (255, 255, 255))[i % 3])
    a = t - MAMA if shock else -1
    fade = max(0, 1 - max(0, t - w("g6", "Ihr") + .1) / .4) if t >= PICK else 1 if a < 0 else max(0, 1 - a / .3)
    base = 1290 if not shock else 1390
    f = min((t - PICK) / .4, 3.99) if t >= PICK else (t - PHONE) / .4 + 1 if ground else q / .62 if not shock else (q - HUSH) / .5 + 3
    if fade > 0:
        o = im.copy()
        for i in range(4):
            j = int(f) - i
            if j < 0:
                continue
            u, tx, col = (ALIVE if t >= PICK else LATE if ground else CHAT)[j % 6 if t < PICK else j % 4]
            y = base - (i + (min(1, (f % 1) * 4) - 1)) * 92 - max(0, a) * 260
            tw = max(R.font(BLK, 32).getlength(u), R.font(BLK, 42).getlength(tx))
            panel(o, [64, y - 42, 64 + 100 + tw, y + 42], 26, .5)
            e = ImageDraw.Draw(o)
            e.ellipse([74, y - 32, 138, y + 32], fill=col)
            e.text((106, y), u[0].upper(), font=R.font(BLK, 36), fill=INK, anchor="mm")
            e.text((152, y - 20), u, font=R.font(SEMI, 28), fill=(215, 215, 230), anchor="lm")
            e.text((152, y + 16), tx, font=R.font(BLK, 40), fill=WHITE, anchor="lm")
        im.paste(Image.blend(im, o, fade))
    if a >= 0:                                                         # the one comment that counts
        k = .72 + .28 * eb(a / .3, 1.6)
        g = Image.new("RGBA", (920, 600), (0, 0, 0, 0))
        e = ImageDraw.Draw(g)
        e.rounded_rectangle([8, 8, 912, 592], 50, fill=(250, 250, 253, 255), outline=INK, width=9)
        e.rounded_rectangle([44, 36, 194, 146], 30, fill=(226, 24, 44), outline=INK, width=6)
        e.text((119, 90), "SOS", font=R.font(BLK, 58), fill=WHITE, anchor="mm")
        e.text((222, 92), "UNFALL ERKANNT", font=R.font(BLK, 70), fill=(214, 20, 40), anchor="lm")
        for t0, y, x, size, col in ((.25, 222, "DENNIS (Bruder)", 96, INK), (REV - MAMA, 350, "Du bist sein Notfallkontakt.", 60, INK), (REV - MAMA + .95, 487, "3 METER ENTFERNT", 80, (214, 20, 40))):
            if a > t0:
                e.text((50, y), x, font=R.font(BLK, int(size * (.8 + .2 * eb((a - t0) / .18, 2)))), fill=col, anchor="lm")
        g = g.resize((int(920 * k), int(600 * k)), Image.LANCZOS)
        im.paste(g, (int(505 - g.width / 2), int(1265 - g.height / 2)), g)


def memory(im, t):
    """edges fade to white like an old photo"""
    y, x = np.mgrid[0:H // 8, 0:W // 8]
    r = np.maximum(np.abs(x / (W / 8) - .5), np.abs(y / (H / 8) - .5)) * 2
    m = Image.fromarray((np.clip((r - .8) / .2, 0, 1) ** 1.5 * 215).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    im.paste((255, 250, 238), (0, 0), m)
    ImageDraw.Draw(im).text((500, 1400), "ALS KINDER", font=R.font(BLK, 84), fill=WHITE, anchor="mm", stroke_width=11, stroke_fill=INK)


def cracks(im):
    """the phone lies on its back with a broken screen"""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    r = np.random.default_rng(5)
    c = np.array([770., 760.])
    rays = []
    for i in range(15):
        a = i * 2 * math.pi / 15 + r.uniform(-.15, .15)
        p, pts = c.copy(), [tuple(c)]
        for _ in range(9):
            a += r.uniform(-.16, .16)
            p = p + np.array([math.cos(a), math.sin(a)]) * r.uniform(70, 190)
            pts.append(tuple(p))
        rays.append(pts)
        d.line(pts, fill=190, width=4)
    for j in (1, 2, 4):
        for i in range(15):
            if r.random() < .75:
                d.line([rays[i][j], rays[(i + 1) % 15][j]], fill=150, width=3)
    im.paste((235, 242, 255), (0, 0), m)
    im.paste((10, 10, 20), (4, 4), m.point(lambda v: v // 2))


def grade(im, t):
    """cold when she writes, hotter towards the bang, white flash"""
    x = np.arange(256) / 255
    v = float(np.interp(t, [HIT, BOOM, BOOM + .01, PHONE - .01, PHONE, LAY, MEM - .01, MEM, HAND - .01, HAND, GRIP, WAKE], [0, .9, 1, 1, 0, .2, .2, .3, .3, 0, 0, .6]))
    if t < BLAST0:
        v = 1
    if v > .01:
        im = im.point([int(q * 255) for c in (np.clip(x * b, 0, 1) ** g for b, g in ((1 + .06 * v, 1), (1 - .04 * v, 1 + .05 * v), (1 - .2 * v, 1 + .1 * v))) for q in c])
    k = float(np.interp(t, [MAMA, MAMA + .3, DROP + .2, RUN, PHONE - .01, PHONE, LAY + .5, NO, NO + .8, MEM - .01, MEM, HAND - .01, HAND, GRIP + .3, GRIP + 1., PICK - .01, PICK], [0, 1, 1, 0, 0, .7, .7, .7, 1, 1, 0, 0, 1, 1, 0, 0, .45]))
    if k > .01:
        im = Image.blend(im, im.convert("L").convert("RGB"), .42 * k)
        f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.4, .33, .18)]
        im = im.point([int(v * 255) for c in f for v in c])
    for b in (MEM, HAND):                                              # soft flash into the memory and back
        if b - .1 <= t < b + .3:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 250, 238)), .85 * (1 - (t - b) / .3 if t >= b else 1 + (t - b) / .1))
    for b in (BLAST0, BOOM):
        a = t - b
        if -.001 <= a < .35 and not (b == BLAST0 and t > REW):
            im = Image.blend(im, Image.new("RGB", im.size, (255, 246, 220)), .95 * math.exp(-a * 13))
    return im


def finish(i):
    t = i / FPS
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 195) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .28)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(im, t), vig())
    if t < BLAST0 + .6:
        title(im, t)
    elif t < BACK:
        if t >= REW - .1:
            rewind(im, t)
    elif t < BOOM:
        li = POV <= t < s1("k1") + .06 or HUSH <= t < SEE
        if li:
            live(im, t, t >= HUSH)
        clock(im, t, li)
        for a, b, q, c, y in ((RUN + .9, RUN + 1.62, "VERRIEGELT!", RED, 1400), (HIT + .9, DOOR + .1, "OFFEN!", (30, 170, 84), 1400), (s0("k5") - .04, s0("k5") + 1.1, "SEIN FUSS KLEMMT!", YEL, 1535)):
            if a <= t < b:
                chip(im, 500, y, q, c, INK if c == YEL else WHITE, 70 if c == YEL else 96, .6 + .4 * eb((t - a) / .15, 1.8))
    elif PHONE <= t < LAY:
        live(im, t, False, True)
        cracks(im)
    elif MEM <= t < HAND:
        memory(im, t)
    elif t >= PICK:
        if t < END:
            live(im, t, False, True)
        cracks(im)
    if t >= END:                                                       # one glance is enough to read it, one word to answer it
        a = t - END
        k = .6 + .4 * eb(a / .2, 1.8)
        chip(im, 500, 225, "HÄTTEST DU", YEL, INK, 112, k, tilt=-1.5)
        chip(im, 500, 385, "GEHOLFEN?", YEL, INK, 124, k, tilt=-1.5)
        for x, q, c, d0 in ((330, "JA", (30, 170, 84), .3), (670, "NEIN", RED, .5)):
            if a >= d0:
                p = 1 + .06 * max(0, math.sin((a - d0) * 7 - (0 if q == "JA" else math.pi)))
                chip(im, x, 1470, q, c, WHITE, 104, (.6 + .4 * eb((a - d0) / .2, 1.8)) * p)
    cy = 1400
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]]
    for c in CAPS:
        if R.OFF[k] - .1 <= c["start"] <= t < min(c["end"], s1(R.SCENES[k]["key"]) + .12):
            act = max([j for j, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            ws = [x["text"].upper() for x in c["words"]]
            tw = R.font(BLK, 86).getlength(" ".join(ws))
            f = R.font(BLK, int(86 * min(1, 830 / tw) * (.88 + .12 * eb((t - c["start"]) / .12, 2))))
            x = 540 - f.getlength(" ".join(ws)) / 2
            d = ImageDraw.Draw(im)
            for j, q in enumerate(ws):
                d.text((x, cy + 6), q, font=f, fill=INK, anchor="lm", stroke_width=13, stroke_fill=INK)
                d.text((x, cy), q, font=f, fill=col if j == act else WHITE, anchor="lm", stroke_width=9, stroke_fill=INK)
                x += f.getlength(q + " ")
            break
    return im.tobytes()


_v = []


def vig():
    if not _v:
        y, x = np.mgrid[0:H, 0:W]
        r = np.hypot((x - W / 2) / W, (y - H / 2) / H)
        a = (255 * (1 - .42 * np.clip(r - .38, 0, 1) ** 1.3 / .34 ** 1.3 * .6)).clip(0, 255).astype(np.uint8)
        _v.append(Image.fromarray(np.repeat(a[..., None], 3, 2)))
    return _v[0]


def bang(o, t, g=1., tail=2.6):
    """explosion: crack, deep thud, rolling rumble, falling debris"""
    n = int(tail * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(3)
    q = np.fft.rfftfreq(n, 1 / film.SR)
    F = np.fft.rfft(r.normal(size=n))
    lo = np.fft.irfft(F / (1 + (q / 110) ** 2.2), n)
    hi = np.fft.irfft(F / (1 + (q / 2600) ** 2), n)
    y = lo / np.abs(lo).max() * np.exp(-x / .75) * 1.3 + hi / np.abs(hi).max() * (np.exp(-x / .06) * 1.1 + .25 * np.exp(-x / .4))
    y += np.sin(2 * np.pi * np.cumsum(34 + 85 * np.exp(-x / .07)) / film.SR) * np.exp(-x / .5) * 1.2
    for a in np.cumsum(r.exponential(.09, 22)) + .5:                   # bits of metal come down
        i, m = int(a * film.SR), 2600
        if i + m < n:
            f = r.uniform(900, 3200)
            y[i:i + m] += np.sin(2 * np.pi * f * x[:m]) * np.exp(-x[:m] / .012) * r.uniform(.02, .09)
    add(o, t, np.tanh(y * 1.5) * g * np.minimum(1, (tail - x) / .3))


def tick(o, t, g):
    x = np.arange(int(.07 * film.SR)) / film.SR
    add(o, t, (np.sin(2 * np.pi * 2100 * x) + .6 * np.sin(2 * np.pi * 3300 * x)) * np.exp(-x / .008) * g)


def creak(o, t, d, g):
    """bending sheet metal"""
    x = np.arange(int(d * film.SR)) / film.SR
    f = 210 + 260 * (x / d) ** 2 + 22 * np.sin(2 * np.pi * 9 * x)
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    add(o, t, np.tanh(3 * np.sin(ph) + 1.6 * np.sin(2.76 * ph)) * (.55 + .45 * np.sin(2 * np.pi * 31 * x)) * np.minimum(1, np.minimum(x / .05, (d - x) / .06)) * g)


def shatter(o, t, g):
    r = np.random.default_rng(9)
    x = np.arange(int(.5 * film.SR)) / film.SR
    y = np.diff(r.normal(size=len(x) + 1)) * np.exp(-x / .035) * .5
    for _ in range(40):
        a, f = r.exponential(.1), r.uniform(2800, 8500)
        i = int(a * film.SR)
        if i < len(x) - 1500:
            y[i:i + 1500] += np.sin(2 * np.pi * f * x[:1500]) * np.exp(-x[:1500] / .01) * r.uniform(.05, .3)
    add(o, t, y * g)


def sound(s):
    o, sr = s.out, film.SR
    n = np.arange(len(o)) / sr
    # hook: straight into the climax
    s.put("boom", 0, .9)
    fire(o, 0, BLAST0, 1.4)
    pulse(o, 0, BLAST0)
    for q in np.arange(0, BLAST0, .25):
        tick(o, q, .12)
    bang(o, BLAST0, 1.25, 1.4)
    i, j = int(REW * sr), int(START * sr)                              # the tape runs back
    o[i:] = 0
    y = np.zeros((int(1.4 * sr), 2), np.float32)
    bang(y, 0, 1., 1.4)
    y = y[::-1][::2][-(j - i):]
    x = np.arange(len(y)) / sr
    f = 500 + 2600 * (x / x[-1]) ** 2 + 180 * np.sin(2 * np.pi * 23 * x)
    y = y * .8 + (np.sin(2 * np.pi * np.cumsum(f) / sr) * .07 * np.minimum(1, x / .05))[:, None]
    o[i:i + len(y)] += y.astype(np.float32)
    s.put("boom", START, .8)
    # everything before the comment
    fire(o, START, HUSH, .8)
    pulse(o, START, s0("k1") - .35)
    s.put("whoosh", w("g1", "denn") - .1, .3)
    s.put("boom", w("g1", "KEINER") - .06, .4)
    for q in (.0, .55):
        clack(o, s1("g1") + .08 + q, .35)
    s.put("boom", w("o2", "JEMAND") + .1, .6)
    s.put("whoosh", s0("k1") - .35, .4)
    play(o, POV - .1, s1("k1") + .04)                                  # he is having fun
    s.put("pop", POV, .5)
    for i in range(8):
        s.put("pop", POV + .3 + i * .25, .15)
    s.put("boom", s1("k1") + .06, .8)
    fire(o, s1("k1") + .06, s0("k2") - .1, 1.4)
    pulse(o, s1("k1") + .06, HUSH)
    s.rise(MAMA, .45, 2.6)
    # the crash alert: only the clock and his heart are left
    o *= np.interp(n, [MAMA - .03, MAMA + .03], [1, 0])[:, None].astype(np.float32)
    x = np.arange(int(1.05 * sr)) / sr                                 # alarm tone of the phone
    add(o, MAMA, np.sin(2 * np.pi * np.where((x * 5.7).astype(int) % 2, 1280, 960) * x) * .16 * np.minimum(1, np.minimum(x / .01, (1.05 - x) / .05)))
    for q, g in ((REV, .8), (REV + .95, 1.)):
        s.put("ping", q, .7)
        s.put("boom", q + .02, g)
    ring(o, REV + 1.0, DROP - REV - 1.)
    wind(o, MAMA + .1, RUN)
    fire(o, MAMA + .3, RUN, .4)
    sad(o, REV + .9, DROP + .4)
    v = math.floor(BOOM - MAMA)
    while v > 0:                                                       # the clock never stops
        t = BOOM - v
        left = v
        tick(o, t, .3 if t < RUN else .22)
        if left <= 5:
            tick(o, t + .5, .22)
        v -= 1
    t = MAMA + .4
    while t < DROP:
        thump(o, t, .34)
        thump(o, t + .19, .22)
        t += .84
    clack(o, DROP + .47, .9)
    thump(o, DROP + .47, .3)
    clack(o, DROP + .6, .3)
    # now it goes off
    s.put("boom", RUN, 1.)
    fire(o, RUN, BOOM, 1.2)
    epic(o, RUN, s0("k5") - .05)
    epic(o, s0("k5") - .05, BOOM - .02, 1.12)
    pulse(o, RUN, BOOM)
    s.rise(BOOM, .7, 4.2)
    for q in np.arange(RUN, RUN + .7, .19):
        thump(o, q, .25)
    clack(o, RUN + 1.88, .3)                                            # he grabs the stone, first blow, second blow
    for q in np.arange(s1("g1") + .2, w("o2", "JEMAND") + .1, .436):      # Oma shakes the handle
        s.put("door", q, .4)
        clack(o, q, .3)
    shatter(o, HIT - .55, .2)
    clack(o, HIT - .55, .3)
    thump(o, HIT - .55, .5)
    shatter(o, HIT, .55)
    s.put("boom", HIT, .5)
    for q in (.12, .57):                                               # locked
        s.put("door", RUN + .72 + q, .6)
        clack(o, RUN + .72 + q, .5)
    clack(o, HIT + .9, .8)                                             # the knob
    s.put("pop", HIT + .9, .5)
    creak(o, DOOR + .02, .5, .1)
    s.put("door", DOOR, .9)
    s.put("boom", DOOR, .7)
    for q in np.arange(FLEE, s0("k5"), .11):
        thump(o, q, .17)
    s.put("whoosh", FREE, .8)
    a, b = int(s0("k5") * sr), int(s1("g4") * sr)
    o[a:b] *= .6                                                       # the shouts must cut through
    k = int((BOOM - .13) * sr)                                         # one breath of silence, then the bang
    o[k:] = 0
    bang(o, BOOM, 1.5, 3.2)
    ring(o, BOOM + .5, PHONE + 1.4 - BOOM - .5)
    wind(o, BOOM + .8, LAY + 1.)
    fire(o, PHONE, TOTAL, .55)
    for q in (.1, .45, .85, 1.25):
        s.put("ping", PHONE + q, .16)
    n2 = np.arange(len(o)) / sr                                        # the world goes quiet while they fear for him
    o *= np.interp(n2, [NO, NO + .8, MEM, MEM + .1, GRIP + .3, WAKE + .4], [1, .5, .5, .12, .12, 1])[:, None].astype(np.float32)
    a, b = int(MEM * sr), int((HAND - .02) * sr)                        # the sledge hisses through the snow
    x = np.arange(b - a) / sr
    y = np.diff(np.random.default_rng(8).normal(size=b - a + 1)) * .03 * (.75 + .25 * np.sin(x * 19)) * np.minimum(1, np.minimum(x / .15, (x[-1] - x) / .4))
    y[(x > .62) & (x < 1.)] *= .15
    add(o, MEM, y)
    thump(o, MEM + 1., .3)
    s.put("whoosh", MEM + .55, .3)
    t, d = PHONE + .3, .95
    while t < LAY - .3:                                                # his heart gets slower and stops
        g = min(1, max(.35, (LAY + .5 - t) / 2))
        thump(o, t, .42 * g)
        thump(o, t + .21, .27 * g)
        t += d
        d *= 1.12
    t = LAY + .5 / PUMP                                                # every push on the chest
    while t < NO - .05:
        thump(o, t - .04, .5)
        clack(o, t - .02, .05)
        t += 1 / PUMP
    for q, g in ((.8, .9), (.86, .7), (.93, .5)):                      # three bodies hit the road
        thump(o, BOOM + q, g)
    sad(o, LAY - .2, HAND + .05)
    ring(o, HAND, GRIP - HAND + .2)
    t, d = GRIP, .8                                                    # one beat, then another
    while t < WAKE + 1.4:
        thump(o, t, .62)
        thump(o, t + .19, .4)
        t += d
    warm(o, GRIP + .25, PICK - .15)
    s.put("whoosh", HUG + .02, .35)
    thump(o, HUG + .5, .45)
    # the phone is lifted from the asphalt, then nothing but fire and her voice
    clack(o, PICK + .28, .25)
    s.put("whoosh", PICK + .3, .25)
    wind(o, PICK, TOTAL)
    s.put("boom", w("g6", "ZUGE") + .75, 1.)
    t = END
    while t < TOTAL - .3:
        thump(o, t, .4)
        thump(o, t + .2, .25)
        t += .8
    ring(o, END, TOTAL - END - .05)
    for q in (.3, .5):
        s.put("pop", END + q, .4)


def fire(o, a, b, g=1.):
    """soft rumble and crackle, as loud as the engine burns"""
    n = int((b - a) * film.SR)
    x = a + np.arange(n) / film.SR
    r = np.random.default_rng(8)
    F = np.fft.rfft(r.normal(size=n))
    q = np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * np.exp(-((q - 160) / 160) ** 2), n)
    y = y / np.abs(y).max() * .3
    for t in np.cumsum(r.exponential(.07, int((b - a) / .07))):
        i = int(t * film.SR)
        m = min(500, n - i)
        if m > 10:
            y[i:i + m] += r.uniform(-1, 1, m) * np.exp(-np.arange(m) / 70) * r.uniform(.05, .35)
    k = np.interp(x, [0, START, HUSH, BOOM, PHONE, TOTAL], [.6, .2, .5, 1., .5, .35])
    add(o, a, y * k * .5 * g * np.minimum(1, np.minimum((x - a) / .1, (b - x) / .1)))


def clack(o, t, g):
    x = np.arange(int(.12 * film.SR)) / film.SR
    add(o, t, (np.sin(2 * np.pi * 1450 * x) + .7 * np.sin(2 * np.pi * 2310 * x) + .8 * np.sin(2 * np.pi * 310 * x)) * np.exp(-x / .018) * np.minimum(1, x / .001) * g)


def epic(o, a, b, up=1.):
    """the lane opens: broad rising strings"""
    ch = [(146.8, 220., 293.7, 73.4), (174.6, 261.6, 349.2, 87.3), (196., 293.7, 392., 98.), (220., 329.6, 440., 110.)]
    n = (b - a) / 4
    for i, c in enumerate(ch):
        d = n + (.35 if i < 3 else 0)
        x = np.arange(int(d * film.SR)) / film.SR
        e = np.minimum(1, np.minimum(x / .12, (d - x) / (.35 if i < 3 else .08)))
        for j, f in enumerate(c):
            y = saw(f * up, x, 10, .004) * e * .05 * (.8 + .15 * i)
            add(o, a + i * n, np.stack([y * (1 + .3 * (j % 2)), y * (1.3 - .3 * (j % 2))], 1))
        for q in range(2):
            thump(o, a + i * n + q * n / 2, .4)


def beep(o, t, d, g):
    x = np.arange(int(d * film.SR)) / film.SR
    add(o, t, np.sin(2 * np.pi * 988 * x) * np.minimum(1, np.minimum(x / .004, (d - x) / .01)) * g)


def pluck(o, t, f, g):
    x = np.arange(int(.5 * film.SR)) / film.SR
    add(o, t, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (7 + 4 * h)) / h for h in range(1, 7)) * np.minimum(1, x / .003) * g)


def play(o, a, b):
    """cheeky plucked strings while Oma feels like a queen"""
    mel = (0, 4, 7, 4, 9, 7, 4, 2, 0, 4, 7, 12, 11, 7, 4, 7)
    t, k = a, 0
    while t < b:
        if k % 2 == 0:
            pluck(o, t, 98 * (1 if k % 4 == 0 else 1.5), .16)
        pluck(o, t, 392 * 2 ** (mel[k % 16] / 12), .075)
        t += .21
        k += 1


def pulse(o, a, b):
    t, k = a, 0
    while t < b:
        p = (t - a) / (b - a)
        x = np.arange(int(.2 * film.SR)) / film.SR
        root = 73.42 * 2 ** ((0 if p < .35 else 1 if p < .65 else 3) / 12)
        add(o, t, saw(root, x, 6 + int(6 * p)) * np.exp(-x / .07) * np.minimum(1, x / .004) * (1. if k % 4 == 0 else .55) * (.11 + .13 * p))
        if k % 4 == 0:
            thump(o, t, .18 + .25 * p)
        t += .2 - .07 * p
        k += 1


def wind(o, a, b):
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(4).normal(size=n)
    F = np.fft.rfft(r)
    q = np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * np.exp(-((q - 330) / 210) ** 2), n)
    add(o, a, y / np.abs(y).max() * .09 * (.7 + .3 * np.sin(x * 1.1)) * np.minimum(1, np.minimum(x / .5, (b - a - x) / .05)))


def sad(o, a, b):
    """slow minor strings and single piano notes, breaks off with the heart"""
    ch = [(146.8, 174.6, 220., 73.4), (116.5, 174.6, 233.1, 58.3), (98., 146.8, 233.1, 98.), (110., 146.8, 220., 55.)]
    n = (b - a) / 4
    for i, c in enumerate(ch):
        d = n + (.7 if i < 3 else 0)
        x = np.arange(int(d * film.SR)) / film.SR
        e = np.minimum(1, np.minimum(x / .6, (d - x) / (.7 if i < 3 else .15)))
        for j, f in enumerate(c):
            y = saw(f, x, 7, .003) * e * .03 * (.8 + .2 * i)
            add(o, a + i * n, np.stack([y * (1 + .3 * (j % 2)), y * (1.3 - .3 * (j % 2))], 1))
    for i, f in enumerate((587.3, 698.5, 659.3, 587.3, 466.2, 587.3, 440.)):
        x = np.arange(int(2.2 * film.SR)) / film.SR
        t = a + .3 + i * (b - a) / 7.3
        x = x[:int(max(0, b - t) * film.SR)]
        add(o, t, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1.6 + h)) / h ** 1.6 for h in range(1, 6)) * np.minimum(1, x / .006) * .07)


def horn(o, t, dur, f, g):
    """two-tone vehicle horn, slightly falling like a passing car"""
    n = int(dur * film.SR)
    x = np.arange(n) / film.SR
    ph = np.cumsum(1 - .1 * (x / dur) ** 3) / film.SR * 2 * np.pi
    y = sum(np.sin(ph * f * r * h) / h for r in (1, 1.26) for h in range(1, 8))
    e = np.minimum(1, np.minimum(x / .03, (dur - x) / .12)) * (.35 + .65 * x / dur)
    i = int(max(0, t) * film.SR)
    y = (y * e * g)[:max(0, len(o) - i), None]
    o[i:i + len(y)] += y.astype(np.float32)


def add(o, t, y):
    i = int(max(0, t) * film.SR)
    y = np.asarray(y)[:max(0, len(o) - i)]
    o[i:i + len(y)] += (y[:, None] if y.ndim == 1 else y).astype(np.float32)


def thump(o, t, g):
    x = np.arange(int(.32 * film.SR)) / film.SR
    f = 46 + 60 * np.exp(-x / .03)
    add(o, t, np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / film.SR)) * np.exp(-x / .085) * np.minimum(1, x / .004) * g)


def ring(o, t, d):
    """ears ringing in the silence"""
    x = np.arange(int(d * film.SR)) / film.SR
    e = np.minimum(1, np.minimum(x / .25, (d - x) / .2))
    add(o, t, (np.sin(2 * np.pi * 3150 * x) * .012 + np.sin(2 * np.pi * 55 * x) * .07 * (1 + .3 * np.sin(9 * x))) * e)


def saw(f, x, n, det=.004):
    return sum(np.sin(2 * np.pi * f * (1 + q * det) * h * x + q * h) / h for q in (-1, 0, 1) for h in range(1, n) if f * h < 9000) / 3


def warm(o, a, b):
    """relief: soft strings and a few piano notes"""
    d = b - a
    ch = [(174.6, 220., 261.6, 87.3), (196., 246.9, 293.7, 98.), (220., 261.6, 329.6, 110.), (174.6, 261.6, 349.2, 87.3)]
    n = d / 4
    for i, c in enumerate(ch):
        x = np.arange(int((n + .9) * film.SR)) / film.SR
        e = np.minimum(1, np.minimum(x / .8, (n + .9 - x) / .9)) * (.75, .75, 1., 1.6)[i]
        for j, f in enumerate(c):
            y = saw(f, x, 7, .003) * np.exp(0 * x) * e * .034
            add(o, a + i * n, np.stack([y * (1 + .3 * (j % 2)), y * (1.3 - .3 * (j % 2))], 1))
    for i, f in enumerate((523.3, 659.3, 587.3, 784., 659.3, 880., 784., 1046.5)):
        x = np.arange(int(2.2 * film.SR)) / film.SR
        add(o, a + .35 + i * d / 8.4, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1.6 + h)) / h ** 1.6 for h in range(1, 6)) * np.minimum(1, x / .006) * np.minimum(1, (2.2 - x) / .2) * (.075 if i < 5 else .11))


def main():
    tr = film.Track()
    sound(tr)
    film.mix(.5 * np.tanh(tr.out[:int(TOTAL * film.SR)] / .5))      # soft limit: bangs stay big without pushing the voices down
    out = R.ROOT / "bruder-video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(R.BUILD / "mix.wav"),
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(finish, range(NF), chunksize=6):
            p.stdin.write(b)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    print("done", out, NF / FPS)


if __name__ == "__main__":
    main()
