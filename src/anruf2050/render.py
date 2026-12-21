"""ANRUF AUS 2050 – Anruf #1/10.  Renders a 1080x1920 / 30 fps TikTok video.

    python3 render.py preview 1 8 12 21     # stills with the red safe-zone lines -> build/anruf2050/stills
    python3 render.py                       # full video (needs build/anruf2050/audio.wav from sfx.py)
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

from common import *  # noqa: F401,F403
import scenes as S

BUILD = ROOT / "build" / "anruf2050"
OUT = ROOT / os.environ.get("VIDEO_OUT", "anruf-2050-folge-1.mp4")

# ------------------------------------------------------------------ word timings (ElevenLabs alignment of assets/anruf2050-folge1-jones.mp3)
WORDS = [("Hallo?", 0.08), ("Hörst", 0.72), ("du", 1.00), ("mich?", 1.08),
         ("Ich", 1.76), ("rufe", 1.92), ("aus", 2.16), ("dem", 2.32), ("Jahr", 2.45), ("2050", 2.64), ("an.", 3.60),
         ("Ich", 4.24), ("habe", 4.37), ("nur", 4.52), ("dreißig", 4.72), ("Sekunden.", 5.12),
         ("Hör", 5.89), ("genau", 6.12), ("zu.", 6.48),
         ("In", 7.20), ("Deutschland", 7.32), ("gibt", 7.84), ("es", 8.00), ("kein", 8.20), ("Bargeld", 8.48), ("mehr.", 8.88),
         ("Keine", 9.41), ("Schlüssel.", 9.68), ("Keine", 10.32), ("Kassen.", 10.68),
         ("Du", 11.41), ("bezahlst", 11.52), ("mit", 12.08), ("deinem", 12.20), ("Gesicht.", 12.44),
         ("Autos", 13.36), ("fahren", 13.76), ("allein.", 14.12),
         ("Niemand", 14.80), ("macht", 15.17), ("mehr", 15.32), ("einen", 15.49), ("Führerschein.", 15.68),
         ("Und", 16.78), ("das", 16.88), ("Wichtigste…", 17.00),
         ("Das,", 18.29), ("was", 18.43), ("du", 18.56), ("heute", 18.68), ("machst,", 19.04), ("wird…", 19.44),
         ("Die", 20.22), ("Verbindung…", 20.32), ("wird", 21.12), ("schwächer…", 21.32),
         ("Folge", 22.38), ("diesem", 22.69), ("Kanal.", 22.92),
         ("Dann", 23.68), ("rufe", 23.84), ("ich", 24.08), ("wieder", 24.24), ("an.", 24.48)]
# --- insert: "Deine Träume nimmst du nachts auf. Und morgens schaust du sie an… wie einen Film." (see splice.py)
INS0, D = 16.70, 5.90
INS1 = INS0 + D
DREAM = [("Deine", 0.144), ("Träume", 0.40), ("nimmst", 0.773), ("du", 1.04), ("nachts", 1.227), ("auf.", 1.52),
         ("Und", 2.40), ("morgens", 2.64), ("schaust", 3.04), ("du", 3.32), ("sie", 3.44), ("an…", 3.60),
         ("wie", 4.40), ("einen", 4.64), ("Film.", 4.96)]
_k = next(i for i, (_, tt) in enumerate(WORDS) if tt >= INS0)
WORDS = (WORDS[:_k] + [(w, round(INS0 + 0.15 + tt - 0.10, 3)) for w, tt in DREAM]
         + [(w, tt + D) for w, tt in WORDS[_k:]])
CHUNK_SIZES = [4, 7, 5, 3, 7, 2, 2, 5, 3, 5, 6, 6, 3, 3, 6, 4, 3, 5]
KEYWORDS = {"2050", "Bargeld", "Gesicht", "Führerschein", "Wichtigste", "Träume", "Film"}
SUB_END = 24.9 + D


def old(t):
    """Map real video time to the original (pre-insert) timeline."""
    if t < INS0:
        return t
    if t < INS1:
        return INS0 - 0.001
    return max(t - D, 16.80)


def build_chunks():
    chunks, i = [], 0
    for n in CHUNK_SIZES:
        chunks.append(WORDS[i:i + n])
        i += n
    assert i == len(WORDS)
    out = []
    for k, ch in enumerate(chunks):
        start = ch[0][1] - 0.04
        end = chunks[k + 1][0][1] - 0.04 if k + 1 < len(chunks) else SUB_END
        end = min(end, ch[-1][1] + 1.3)
        out.append((start, end, ch))
    return out


CHUNKS = build_chunks()


def layout_chunk(words, size=80, maxw=840, maxc=22):
    while True:
        f = font(F_BLACK, size)
        sp = f.getlength(" ")
        lines, cur = [], []
        for w, t in words:
            cand = " ".join(x[0] for x in cur + [(w, t)])
            if cur and (len(cand) > maxc or f.getlength(cand) > maxw):
                lines.append(cur)
                cur = [(w, t)]
            else:
                cur.append((w, t))
        lines.append(cur)
        widest = max(f.getlength(" ".join(x[0] for x in ln)) for ln in lines)
        if (len(lines) <= 2 and widest <= maxw) or size <= 56:
            break
        size -= 4
    placed = []
    lh = int(size * 1.22)
    y0 = 1275 - (len(lines) - 1) * lh / 2
    for li, ln in enumerate(lines):
        tw = f.getlength(" ".join(x[0] for x in ln))
        x = CX - tw / 2
        for w, t in ln:
            placed.append((w, t, x, y0 + li * lh))
            x += f.getlength(w) + sp
    return placed, size


LAYOUTS = [layout_chunk(ch) for _, _, ch in CHUNKS]


def draw_subtitles(layer, t):
    if t >= SUB_END + 0.05:
        return
    for (start, end, ch), (placed, size) in zip(CHUNKS, LAYOUTS):
        if not (start <= t < end):
            continue
        out_a = clamp01((end - t) / 0.12)
        txt = Image.new("RGBA", (W, 420))
        sh = Image.new("RGBA", (W, 420))
        d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
        oy = 1275 - 210
        for w, wt, x, y in placed:
            if t < wt - 0.03:
                continue
            age = t - wt
            pop = 1 + 0.18 * math.exp(-age * 14) if age < 0.4 else 1.0
            key = w.strip(".,?…!") in KEYWORDS
            col = GOLD_HI if key else WHITE
            sz = int(size * pop)
            f = font(F_BLACK, sz)
            ww = font(F_BLACK, size).getlength(w)
            cx = x + ww / 2
            a = int(255 * clamp01((age + 0.03) / 0.08) * out_a)
            d.text((cx, y - oy), w, font=f, fill=col + (a,), anchor="mm", stroke_width=5, stroke_fill=(10, 8, 6, a))
            ds.text((cx + 4, y - oy + 8), w, font=f, fill=(0, 0, 0, int(a * 0.9)), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, int(a * 0.9)))
        layer.alpha_composite(blur(sh, 10), (0, oy))
        layer.alpha_composite(txt, (0, oy))


# ------------------------------------------------------------------ fixed UI
def timer_value(tr):
    if tr < 20.2 + D:
        return math.ceil(30 - 27 * seg(tr, 2.3, 20.2 + D) - 1e-6)
    t = old(tr)
    if t < 21.4:
        return 3
    if t < 23.0:
        return 2
    if t < 24.0:
        return 1
    return 0


def draw_timer(layer, tr):
    t = old(tr)
    a = ease_out(seg(t, 2.3, 2.7)) * (1 - seg(t, 25.3, 25.8))
    if a <= 0:
        return
    v = timer_value(tr)
    jump = 0.0
    for tj in (21.4, 23.0, 24.0):
        if 0 <= t - tj < 0.25:
            jump = 1 - (t - tj) / 0.25
    txt = f"0:{v:02d}"
    tm = Image.new("RGBA", (330, 150))
    d = ImageDraw.Draw(tm)
    flick = 1.0 if not (20.2 < t < 22.5) else (0.5 if int(t * 23) % 4 == 0 else 1.0)
    d.rounded_rectangle((20, 20, 310, 130), 30, fill=(30, 0, 4, int(180 * a)), outline=RED + (int(255 * a * flick),), width=4)
    d.ellipse((44, 64, 66, 86), fill=RED + (int(255 * a * (0.4 + 0.6 * (math.sin(t * 8) > 0))),))
    d.text((180, 76), txt, font=font(F_UNB, 66), fill=(255, 80, 90, int(255 * a * flick)), anchor="mm")
    tm = glowed(tm, 14, 1.0, RED)
    paste_c(layer, tm, 540, 268, 1 + 0.25 * jump)


def draw_call_window(layer, t, tr=None):
    if t < 1.95 or t > 25.4:
        return
    app = ease_io(seg(t, 1.95, 2.45))
    a = (1 - seg(t, 24.9, 25.4))
    if 22.5 <= t < 24.9 and (int(t * 17) % 5 == 0):
        a *= 0.35
    x0, y0, x1, y1 = 80, 240, 380, 420
    if app < 1:  # the call screen shrinks into the window
        sx0, sy0, sx1, sy1 = 160, 330, 820, 1500
        x0, y0, x1, y1 = (lerp(sx0, 80, app), lerp(sy0, 240, app), lerp(sx1, 380, app), lerp(sy1, 420, app))
    w, h = int(x1 - x0), int(y1 - y0)
    win = Image.new("RGBA", (w + 60, h + 60))
    d = ImageDraw.Draw(win)
    bright = 1.0 + (0.6 if 16.8 < t < 18.1 else 0)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 30, fill=(6, 14, 18, int(215 * a * (0.25 + 0.75 * app))), outline=GOLD + (int(230 * a),), width=3)
    if app > 0.85:
        ca = int(255 * a * seg(app, 0.85, 1.0))
        acx, acy = 30 + 58, 30 + 60
        pr = (t * 0.9) % 1
        for k in range(2):
            p = (pr + k * 0.5) % 1
            r = 30 + 26 * p
            d.ellipse((acx - r, acy - r, acx + r, acy + r), outline=TEAL + (int(ca * (1 - p) * min(1, bright)),), width=3)
        d.ellipse((acx - 30, acy - 30, acx + 30, acy + 30), fill=(16, 44, 52, ca), outline=TEAL + (ca,), width=2)
        d.text((acx, acy + 2), "?", font=font(F_BLACK, 40), fill=TEAL + (ca,), anchor="mm")
        d.text((30 + 106, 30 + 44), "Unbekannt", font=font(F_BOLD, 30), fill=(255, 255, 255, ca), anchor="lm")
        d.text((30 + 106, 30 + 84), "· 2050", font=font(F_UNB_B, 27), fill=GOLD + (ca,), anchor="lm")
        dur = max(0, int((t if tr is None else tr) - 1.75))
        d.text((30 + 22, 30 + 148), f"00:{dur:02d}", font=font(F_MONO, 30), fill=(140, 255, 240, ca), anchor="lm")
        # signal bars – die during the glitch
        bars_on = 4
        if t > 20.4:
            bars_on = max(0, 4 - int(seg(t, 20.4, 22.0) * 4.999))
        for k in range(4):
            bx = 30 + 200 + k * 16
            bh = 10 + k * 9
            on = k < bars_on
            d.rectangle((bx, 30 + 164 - bh, bx + 10, 30 + 164), fill=(TEAL if on else (60, 70, 74)) + (ca if on else int(ca * 0.6),))
        if bars_on == 0:
            d.line((30 + 196, 30 + 128, 30 + 262, 30 + 168), fill=RED + (ca,), width=4)
    gw = glowed(win, 14, 0.8 * min(1.6, bright) * a, GOLD if not (16.8 < t < 18.1) else TEAL)
    paste_c(layer, gw, (x0 + x1) / 2, (y0 + y1) / 2)


def draw_hook(layer, t):
    a = fade(t, 0.0, 2.1, 0.2, 0.25)
    if a <= 0:
        return
    f = font(F_BLACK, 56)
    lines = [("Ich habe einen Anruf", None), ("aus 2050 bekommen…", "2050")]
    box = Image.new("RGBA", (900, 220))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle((20, 10, 880, 210), 34, fill=(0, 0, 0, int(170 * a)), outline=GOLD + (int(180 * a),), width=3)
    for i, (ln, key) in enumerate(lines):
        y = 70 + i * 76
        if key:
            pre, post = ln.split(key)
            tw = f.getlength(ln)
            x = 450 - tw / 2
            d.text((x, y), pre, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm")
            x += f.getlength(pre)
            d.text((x, y), key, font=f, fill=GOLD_HI + (int(255 * a),), anchor="lm")
            x += f.getlength(key)
            d.text((x, y), post, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm")
        else:
            d.text((450, y), ln, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")
    s = lerp(0.92, 1.0, ease_back(seg(t, 0, 0.35)))
    paste_c(layer, box, CX, 330, s)


def draw_signal_lost(layer, t, fi):
    a = fade(t, 20.45, 22.5, 0.08, 0.15)
    if a <= 0 or (int(t * 30) % 7 == 0):
        return
    rng = np.random.default_rng(fi)
    for i, (word, y) in enumerate((("SIGNAL", 850), ("VERLOREN", 960))):
        m = text_mask(word, font(F_UNB, 96), 30)
        jx = rng.integers(-14, 15)
        red = fill_mask(m, RED)
        cyan = fill_mask(m, (0, 230, 255))
        paste_c(layer, blur(red, 16), CX + jx, y, 1, a)
        paste_c(layer, cyan, CX + jx - 8, y, 1, 0.55 * a)
        paste_c(layer, red, CX + jx + 6, y, 1, a)


def draw_arrow(layer, t):
    a = fade(t, 22.65, 24.95, 0.1, 0.2)
    if a <= 0:
        return
    grow = ease_out(seg(t, 22.65, 23.15))
    nudge = 14 * math.sin((t - 22.65) * 9) if grow >= 1 else 0
    p0, p1, p2 = (380, 700), (840, 720), (880, 1060)
    pts = []
    n = 40
    for i in range(int(n * grow) + 1):
        u = i / n
        x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0]
        y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]
        pts.append((x + nudge * u * 0.5, y + nudge * u))
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    if len(pts) > 1:
        d.line(pts, fill=GOLD_HI + (255,), width=16, joint="curve")
        ex, ey = pts[-1]
        px, py = pts[-2]
        ang = math.atan2(ey - py, ex - px)
        L, Wd = 62, 40
        tip = (ex + math.cos(ang) * 30, ey + math.sin(ang) * 30)
        left = (ex - math.cos(ang) * L + math.cos(ang + math.pi / 2) * Wd, ey - math.sin(ang) * L + math.sin(ang + math.pi / 2) * Wd)
        right = (ex - math.cos(ang) * L - math.cos(ang + math.pi / 2) * Wd, ey - math.sin(ang) * L - math.sin(ang + math.pi / 2) * Wd)
        d.polygon([tip, left, right], fill=GOLD_HI + (255,))
    sm = lay.resize((W // 2, H // 2))
    g = fill_mask(sm.getchannel("A"), (255, 170, 50))
    g = blur(g, 12).resize((W, H))
    layer.alpha_composite(with_alpha(g, a))
    layer.alpha_composite(with_alpha(lay, a))
    # label at the arrow's start
    lab = text_mask("FOLGEN", font(F_UNB, 46), 20)
    paste_c(layer, glowed(fill_mask(lab, GOLD_HI), 10, 0.8, GOLD), 300, 640, 1, a * grow)


def draw_call_ended(layer, t):
    a = fade(t, 24.55, 25.5, 0.12, 0.3)
    if a <= 0:
        return
    m = text_mask("Anruf beendet", font(F_BOLD, 34), 12)
    paste_c(layer, fill_mask(m, (255, 120, 120)), 540, 360, 1, a)


def draw_end_texts(layer, t):
    items = [("Anruf #2 kommt bald…", F_UNB, 50, GOLD_HI, 25.2, 1010),
             ("Folge mir, bevor es alle tun.", F_BLACK, 56, WHITE, 26.3, 1120),
             ("Welche Frage soll ich ihm stellen?", F_SEMI, 38, (190, 235, 235), 27.4, 1222)]
    for text, fp, size, col, t0, y in items:
        a = ease_out(seg(t, t0, t0 + 0.45))
        if a <= 0:
            continue
        m = text_mask(text, font(fp, size), 30)
        img = fill_mask(m, col)
        sh = fill_mask(m, (0, 0, 0))
        dy = (1 - a) * 30
        paste_c(layer, blur(sh, 10), CX, y + dy + 6, 1, 0.9 * a)
        paste_c(layer, glowed(img, 12, 0.5, col) if col != WHITE else img, CX, y + dy, 1, a)
    a = ease_out(seg(t, 27.6, 28.0))
    if a > 0:
        paste_c(layer, S.A["emoji_down"], CX, 1305 + 8 * math.sin(t * 6), 1, a)


def build_emoji():
    try:
        f = ImageFont.truetype(F_EMOJI, 109)
        im = Image.new("RGBA", (160, 160))
        ImageDraw.Draw(im).text((80, 80), "👇", font=f, embedded_color=True, anchor="mm")
        S.A["emoji_down"] = im.resize((80, 80), Image.LANCZOS)
    except Exception:
        im = Image.new("RGBA", (80, 80))
        ImageDraw.Draw(im).polygon([(15, 20), (65, 20), (40, 70)], fill=GOLD_HI)
        S.A["emoji_down"] = im


# ------------------------------------------------------------------ atmosphere
PART = None
RAYS = None
VIGN = None


def build_atmos():
    global PART, RAYS, VIGN
    rng = np.random.default_rng(2050)
    n = 120
    PART = dict(x=rng.random(n) * W, y=rng.random(n) * H, vx=(rng.random(n) - 0.5) * 18, vy=-(8 + rng.random(n) * 30),
                s=(6 + rng.random(n) ** 3 * 46).astype(int), ph=rng.random(n) * 6.28, col=rng.random(n))
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    rays = []
    for setk in range(2):
        acc = np.zeros((H // 4, W // 4, 3), np.float32)
        for b in range(5):
            ang = math.radians(58 + rng.uniform(-8, 8))
            ox = rng.uniform(-200, 900)
            dx, dy = math.cos(ang), math.sin(ang)
            dist = np.abs((xx - ox) * dy - yy * dx)
            along = (xx - ox) * dx + yy * dy
            wdt = rng.uniform(40, 130)
            inten = np.exp(-(dist / wdt) ** 2) * np.clip(1 - along / 2400, 0, 1) * rng.uniform(0.5, 1)
            col = np.array(GOLD if (b + setk) % 3 else TEAL, np.float32)
            acc += inten[..., None] * col * 0.10
        rays.append(np.asarray(Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32))
    RAYS = rays
    v = np.sqrt(((xx * 1) - W / 2) ** 2 / (W * 0.75) ** 2 + (yy - H / 2) ** 2 / (H * 0.7) ** 2)
    vg = np.clip(1 - np.clip(v - 0.45, 0, 1) * 1.2, 0.25, 1)
    VIGN = np.asarray(Image.fromarray((vg * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255


def draw_particles(img, t, amount=1.0):
    P = PART
    for i in range(len(P["x"])):
        x = (P["x"][i] + P["vx"][i] * t + 30 * math.sin(t * 0.6 + P["ph"][i])) % (W + 100) - 50
        y = (P["y"][i] + P["vy"][i] * t) % (H + 100) - 50
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 2.2 + P["ph"][i] * 3))
        s = int(P["s"][i])
        col = GOLD if P["col"][i] < 0.62 else TEAL if P["col"][i] < 0.85 else (255, 245, 220)
        a = tw * amount * (0.55 if s > 30 else 0.9)
        paste_c(img, glow_sprite(s, col, 2.4 if s > 30 else 1.6, 0.0 if s > 30 else 0.5), x, y, 1, a)


def burst(img, t, tb, col):
    p = (t - tb + 0.12) / 0.7
    if not 0 < p < 1:
        return
    rng = np.random.default_rng(int(tb * 100))
    for i in range(60):
        ang = rng.random() * math.tau
        sp = 300 + rng.random() * 900
        r = sp * ease_out(p)
        x, y = CX + math.cos(ang) * r, 880 + math.sin(ang) * r * 1.3
        paste_c(img, glow_sprite(int(10 + rng.random() * 18), col if i % 3 else WHITE, 1.6, 0.6), x, y, 1, (1 - p))


# ------------------------------------------------------------------ timeline
SCENES = [
    (0.0, 2.0, S.s_phone, 0.6),
    (2.0, 4.1, S.s_2050, 1.0),
    (4.1, 7.2, S.s_city, 0.7),
    (7.2, 9.3, S.s_wallet, 1.0),
    (9.3, 11.4, S.s_key_checkout, 0.8),
    (11.4, 13.5, S.s_face, 0.7),
    (13.5, 15.0, S.s_car, 0.6),
    (15.0, 16.8, S.s_licence, 0.8),
    (16.8, 18.1, S.s_dark, 0.2),
    (18.1, 22.5, S.s_person, 0.6),
    (22.5, 24.9, None, 0.2),       # static (seeded per frame)
    (24.9, 29.01, S.s_end, 0.7),
]
TRANS = {2.0: ("flash", GOLD), 4.1: ("flash", TEAL), 7.2: ("flash", GOLD), 9.3: ("flash", GOLD), 11.4: ("flash", TEAL),
         13.5: ("flash", TEAL), 15.0: ("flash", GOLD), 16.8: ("cut", None), 18.1: ("fade", None),
         22.5: ("cut", None), 24.9: ("fade", None)}
TW = 0.2


def scene_at(i, t, fi):
    a, b, fn, _ = SCENES[i]
    if fn is None:
        return S.s_static(t, fi)
    return fn(t)


def scene_frame(t, fi):
    idx = max(i for i, s in enumerate(SCENES) if s[0] <= t or i == 0)
    a, b, _, ray = SCENES[idx]
    # transition partner
    for bnd, (kind, col) in TRANS.items():
        if abs(t - bnd) < TW and kind != "cut":
            i_out = max(i for i, s in enumerate(SCENES) if s[0] < bnd)
            i_in = i_out + 1
            m = ease_io((t - (bnd - TW)) / (2 * TW))
            A_ = scene_at(i_out, t, fi)
            B_ = scene_at(i_in, t, fi)
            if kind == "flash":
                A_ = cam(A_, 1 + 0.14 * m)
                B_ = B_ if m > 0.999 else _cover(B_, 0.94 + 0.06 * m)
            img = Image.blend(A_, B_, m)
            ray = lerp(SCENES[i_out][3], SCENES[i_in][3], m)
            if kind == "flash":
                fl = math.exp(-((t - bnd) / 0.09) ** 2)
                paste_c(img, glow_sprite(1600, (255, 235, 190) if col == GOLD else (190, 255, 250), 1.2), CX, 880, 1.2, 0.5 * fl)
                burst(img, t, bnd, col)
            return img, ray
    return scene_at(idx, t, fi), ray


def dream_frame(t, fi):
    """Insert scene with a flash in from the licence and a fade out into the black heartbeat."""
    lt = t - INS0
    dream = S.s_dream(max(lt, 0.0))
    if t < INS0 + TW:      # flash transition in
        m = ease_io((t - (INS0 - TW)) / (2 * TW))
        A_ = cam(scene_frame(min(t, INS0 - 0.001), fi)[0], 1 + 0.14 * m)
        img = Image.blend(A_, _cover(dream, 0.94 + 0.06 * m), m)
        fl = math.exp(-((t - INS0) / 0.09) ** 2)
        paste_c(img, glow_sprite(1600, (190, 255, 250), 1.2), CX, 880, 1.2, 0.5 * fl)
        burst(img, t, INS0, TEAL)
        return img, 0.6
    if t >= INS1 - TW:     # fade into darkness
        m = ease_io((t - (INS1 - TW)) / (2 * TW))
        return Image.blend(dream, scene_frame(16.85, fi)[0], m), lerp(0.6, 0.2, m)
    return dream, 0.6


def _cover(img, z):
    """Zoom out slightly but keep the frame filled by mirroring in a dark base."""
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    sm = img.resize((int(W * z), int(H * z)), Image.BILINEAR)
    base.alpha_composite(img.resize((W, H)))
    base.alpha_composite(sm, ((W - sm.width) // 2, (H - sm.height) // 2))
    return base


def glitch(arr, amt, fi):
    rng = np.random.default_rng(fi // 2)
    out = arr.copy()
    dx = int(6 + 34 * amt)
    out[..., 0] = np.roll(arr[..., 0], dx, axis=1)
    out[..., 2] = np.roll(arr[..., 2], -dx, axis=1)
    for _ in range(int(5 + 22 * amt)):
        y0 = int(rng.integers(0, H - 20))
        hh = int(rng.integers(8, 30 + int(140 * amt)))
        sh = int(rng.integers(-1, 2) * rng.integers(20, 40 + int(260 * amt)))
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], sh, axis=1)
    for _ in range(int(2 + 8 * amt)):
        y0 = int(rng.integers(0, H - 10))
        hh = int(rng.integers(2, 14))
        out[y0:y0 + hh] = rng.integers(0, 255, (min(hh, H - y0), W, 1)) * np.array([0.6, 1.0, 1.0]) * amt + out[y0:y0 + hh] * (1 - amt)
    if rng.random() < 0.25 * amt:
        out = out[..., [1, 2, 0]]
    out[::3] *= 0.85
    return out


def glitch_amount(t):
    g = 0.0
    if 20.2 <= t < 22.5:
        g = 0.45 + 0.35 * seg(t, 20.2, 22.4)
        g += 0.3 * (math.sin(t * 37) > 0.7)
    elif 22.5 <= t < 24.9:
        g = 0.18 + 0.3 * (math.sin(t * 23) > 0.85)
    elif 19.9 <= t < 20.2:
        g = 0.25 * seg(t, 19.9, 20.2)
    return min(g, 1.0)


def render_frame(fi, safe_lines=False):
    t = fi / FPS
    to = old(t)
    img, ray = dream_frame(t, fi) if INS0 - TW <= t < INS1 + TW else scene_frame(to, fi)
    img = img.convert("RGBA")
    draw_particles(img, t, 0.5 if 16.8 < to < 18.1 and not INS0 <= t < INS1 else 1.0)
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    # light rays
    wa = 0.5 + 0.5 * math.sin(t * 0.7)
    arr += (RAYS[0] * wa + RAYS[1] * (1 - wa)) * ray
    # bloom
    small = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    sa = np.asarray(small).astype(np.float32)
    lum = sa.max(axis=2, keepdims=True)
    sa = sa * np.clip((lum - 150) / 105, 0, 1)
    b = Image.fromarray(sa.astype(np.uint8))
    b = np.asarray(blur(b, 5)).astype(np.float32) * 0.6 + np.asarray(blur(b, 16)).astype(np.float32) * 0.7
    arr += np.asarray(Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    arr *= VIGN
    frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    # UI
    ui = Image.new("RGBA", (W, H))
    draw_hook(ui, t)
    draw_call_window(ui, to, t)
    draw_call_ended(ui, to)
    draw_end_texts(ui, to)
    frame.alpha_composite(ui)
    g = glitch_amount(to)
    if g > 0:
        arr = glitch(np.asarray(frame.convert("RGB")).astype(np.float32), g, fi)
        frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    top = Image.new("RGBA", (W, H))
    draw_timer(top, t)
    draw_signal_lost(top, to, fi)
    draw_subtitles(top, t)
    draw_arrow(top, to)
    frame.alpha_composite(top)
    # film grain
    rng = np.random.default_rng(fi + 99)
    gr = rng.normal(0, 2.5, (H // 2, W // 2)).astype(np.float32)
    gr = np.repeat(np.repeat(gr, 2, 0), 2, 1)[..., None]
    arr = np.asarray(frame.convert("RGB")).astype(np.float32) + gr
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if safe_lines:
        d = ImageDraw.Draw(out)
        d.rectangle((SAFE_X0, SAFE_Y0, SAFE_X1, SAFE_Y1), outline=(255, 0, 0), width=4)
        d.text((SAFE_X0 + 10, SAFE_Y0 + 8), "SAFE ZONE", font=font(F_BOLD, 28), fill=(255, 0, 0))
    return out


def _init():
    S.build_all()
    build_emoji()
    build_atmos()


def _work(fi):
    return render_frame(fi).tobytes()


def main():
    _init()
    BUILD.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        outdir = BUILD / "stills"
        outdir.mkdir(exist_ok=True)
        for s in sys.argv[2:]:
            fi = int(round(float(s) * FPS))
            render_frame(fi, safe_lines=True).save(outdir / f"still_{float(s):05.1f}.png")
            render_frame(fi).save(outdir / f"clean_{float(s):05.1f}.png")
            print("still", s)
        return
    n = int(DUR * FPS)
    audio = BUILD / "audio.wav"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio.exists():
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-profile:v", "high",
            "-movflags", "+faststart", str(OUT)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(int(os.environ.get("JOBS", os.cpu_count() or 4))) as pool:
        for k, buf in enumerate(pool.imap(_work, range(n), chunksize=2)):
            proc.stdin.write(buf)
            if k % 60 == 0:
                print(f"frame {k}/{n}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
