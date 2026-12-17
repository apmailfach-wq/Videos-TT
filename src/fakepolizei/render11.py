"""Fake-Polizei video, neon character version with the ElevenLabs voice (Daniel Dark).

Real case (Villingen-Schwenningen, Dec 2026): two young men (18, 19) posed as police with an illegal
blue light, stopped cars, had papers shown and livestreamed it on TikTok, then were arrested.
Characters/look come from src/fuehrerschein (core.py, shots.py).

  voice: build/fakepolizei11/voice.mp3 (ElevenLabs export), timings: el_timings.json
  python3 render11.py                 -> ../../fakepolizei-video.mp4
  python3 render11.py preview 1 5 20  -> build/fakepolizei11/stills/
"""
import json, math, os, random, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "fuehrerschein"))
import core as C  # noqa: E402
import shots as S  # noqa: E402
from core import (BLUE, F_BLACK, F_BOLD, F_INTER, F_INTER_B, MAGENTA, RED, TEAL, W, H, WHITE, YELLOW,  # noqa: E402
                  bloom, capsule, clamp01, draw_char, ease_back, ease_io, ease_out, emoji, font, glitch, glow_dot,
                  gradient, lerp, paste_c, radial, sphere, text_img, vignette_img, zoom_frame)

BUILD = ROOT / "build" / "fakepolizei11"
OUT = ROOT / os.environ.get("VIDEO_OUT", "fakepolizei-video.mp4")
FPS, SR, TAIL = 30, 48000, 0.6
TIM = json.loads((HERE / "el_timings.json").read_text())
WORDS = TIM["words"]
TOTAL = WORDS[-1]["end"] + TAIL
NF = int(math.ceil(TOTAL * FPS))
SAFE_L, SAFE_R = 90, W - 90

C.CHAR["fake1"] = dict(shirt=(22, 24, 34), rim=TEAL, hair=(28, 22, 18), skin=(232, 180, 148), beard=False,
                       bald=False, accent=TEAL)
C.CHAR["fake2"] = dict(shirt=(70, 22, 96), rim=MAGENTA, hair=(80, 50, 28), skin=(214, 160, 126), beard=False,
                       bald=False, accent=MAGENTA)
_head_orig = C.head_sprite


@lru_cache(maxsize=32)
def _head_with_beard(who, d=260, glasses=False, worried=False):
    """core draws the beard straight into the alpha channel (face turns see-through); composite it instead."""
    im = _head_orig(who, d, glasses, worried)
    if who != "fake2":
        return im
    im = im.copy()
    pad = 40
    beard = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(beard).chord([pad + d * 0.12, pad + d * 0.35, pad + d * 0.88, pad + d * 1.0], 10, 170,
                                fill=(60, 42, 32, 170))
    beard.putalpha(Image.composite(beard.getchannel("A"), Image.new("L", im.size, 0), im.getchannel("A")))
    im.alpha_composite(beard)
    return im


C.head_sprite = _head_with_beard


def wt(word, occ=0, end=False):
    n = 0
    for w in WORDS:
        if w["text"].strip("„“.,:!?").startswith(word):
            if n == occ:
                return w["end"] if end else w["start"]
            n += 1
    raise KeyError(word)


def talking(T, a, b):
    """Mouth opening for a character speaking between a and b."""
    if not a <= T <= b:
        return 0.0
    return 0.25 + 0.6 * abs(math.sin(T * 17)) * abs(math.sin(T * 5.3))


# ------------------------------------------------------------------ props
@lru_cache(None)
def street(seed=4):
    f = gradient(W, H, (6, 6, 22), (30, 10, 46))
    st = S.stars_img() if hasattr(S, "stars_img") else None
    if st is not None:
        f.alpha_composite(st)
    city = S.city_img(seed=seed)
    paste_c(f, city.resize((int(city.width * 0.75), int(city.height * 0.75))), 540, 1450 - city.height * 0.375)
    d = ImageDraw.Draw(f)
    d.rectangle([0, 1380, W, 1470], fill=(40, 38, 58))           # sidewalk
    d.rectangle([0, 1376, W, 1384], fill=TEAL)
    d.rectangle([0, 1470, W, H], fill=(22, 22, 32))               # road
    for x in range(-40, W, 220):
        d.rounded_rectangle([x, 1690, x + 130, 1706], 6, fill=(230, 230, 230))
    for x in (160, 920):                                           # street lamps
        d.rectangle([x - 6, 900, x + 6, 1380], fill=(50, 50, 66))
        d.rounded_rectangle([x - 50, 890, x + 50, 910], 8, fill=(70, 70, 90))
        paste_c(f, radial(520, (255, 200, 120), 0.35, 1.6), x, 1000)
        paste_c(f, glow_dot(90, (255, 230, 170)), x, 912)
    return f


@lru_cache(None)
def beacon_img(blue, d=150):
    col = BLUE if blue else (40, 70, 150)
    im = Image.new("RGBA", (d * 3, d * 3), (0, 0, 0, 0))
    if blue:
        paste_c(im, radial(d * 3, BLUE, 0.9, 1.3), d * 1.5, d * 1.5)
    dome = sphere(d, col, (160, 200, 255), 0.6)
    paste_c(im, dome, d * 1.5, d * 1.4)
    ImageDraw.Draw(im).rounded_rectangle([d * 0.9, d * 1.75, d * 2.1, d * 1.95], 8, fill=(30, 30, 36))
    return im


@lru_cache(None)
def car_img(kind, w=700):
    if kind == "police":
        im = S.car_side((232, 236, 246), BLUE, w, 1).copy()
        d = ImageDraw.Draw(im)
        h = int(w * 0.42)
        d.rectangle([40, h * 0.62, 40 + w, h * 0.72], fill=(20, 90, 200))
        d.text((40 + w * 0.5, h * 0.82), "POLIZEI", font=font(F_BLACK, int(w * 0.07)), fill=(20, 60, 170),
               anchor="mm")
        return im
    return S.car_side((34, 36, 50), TEAL, w, 1 if kind == "fake" else -1)


def lightbar(frame, x, y, T, w=160):
    on = int(T * 8) % 2
    paste_c(frame, radial(420, BLUE if on else RED, 0.7, 1.5), x + (-w / 3 if on else w / 3), y)
    ImageDraw.Draw(frame).rounded_rectangle([x - w / 2, y - 14, x + w / 2, y + 14], 10,
                                            fill=(80, 140, 255) if on else (255, 80, 90))


def police_glow(f, T, k=1.0):
    S.police_lights(f, T, k)


@lru_cache(None)
def phone_frame(w=640, h=1140):
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 30, w + 30, h + 30], 80, fill=(16, 16, 20), outline=(120, 120, 140), width=8)
    d.rounded_rectangle([w / 2 - 50, 52, w / 2 + 110, 88], 18, fill=(0, 0, 0))
    return im


def in_phone(f, content, cx, cy, T, scale=1.0, hearts=0.0, rot=0):
    """Put a W x H scene image into a TikTok-live phone frame."""
    w, h = 640, 1140
    scr = content.resize((w - 40, h - 40), Image.BILINEAR).convert("RGBA")
    d = ImageDraw.Draw(scr)
    d.rounded_rectangle([28, 96, 150, 146], 12, fill=RED)
    d.text((89, 121), "LIVE", font=font(F_BLACK, 30), fill=WHITE, anchor="mm")
    d.rounded_rectangle([162, 96, 262, 146], 12, fill=(0, 0, 0, 120))
    d.text((212, 121), "👁", font=font(F_INTER_B, 30), fill=WHITE, anchor="mm")
    for i, ch in enumerate(["😂", "🚨", "🔥"]):   # floating comment bubbles
        y = h - 300 - i * 90 - (T * 60) % 90
        d.rounded_rectangle([24, y, 300, y + 70], 30, fill=(0, 0, 0, 110))
        scr.alpha_composite(emoji(ch, 52), (40, int(y + 9)))
        d.rounded_rectangle([110, y + 26, 270, y + 44], 8, fill=(255, 255, 255, 120))
    rnd = random.Random(3)
    for k in range(int(28 * hearts)):
        u = ((T * 0.9 + rnd.random()) % 1)
        x = w - 120 + 50 * math.sin(k * 2.1 + T * 3)
        scr.alpha_composite(emoji(rnd.choice(["❤️", "💖", "😂", "🔥"]), 70), (int(x), int(h - 140 - 700 * u)))
    mask = Image.new("L", scr.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, scr.width, scr.height], 64, fill=255)
    ph = phone_frame().copy()
    ph.paste(scr, (50, 50), mask)
    paste_c(f, ph, cx, cy, scale, rot=rot)


@lru_cache(None)
def ortsschild():
    w, h = 900, 470
    im = Image.new("RGBA", (w + 40, h + 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([w / 2 + 20 - 14, h, w / 2 + 20 + 14, h + 300], fill=(150, 150, 160))
    d.rounded_rectangle([20, 0, w + 20, h], 30, fill=(250, 204, 0))
    d.rounded_rectangle([44, 24, w - 4, h - 24], 18, outline=(10, 10, 10), width=12)
    d.text((w / 2 + 20, 150), "Villingen-", font=font(F_INTER, 112), fill=(10, 10, 10), anchor="mm")
    d.text((w / 2 + 20, 270), "Schwenningen", font=font(F_INTER, 112), fill=(10, 10, 10), anchor="mm")
    d.text((w / 2 + 20, 380), "Schwarzwald-Baar-Kreis", font=font(F_INTER_B, 46), fill=(10, 10, 10), anchor="mm")
    return im


@lru_cache(None)
def license_img():
    return S.license_card().resize((520, 330), Image.BICUBIC)


@lru_cache(None)
def handcuffs():
    im = Image.new("RGBA", (560, 320), (0, 0, 0, 0))
    for cx in (140, 420):
        ring = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([10, 10, 230, 230], outline=(225, 230, 245), width=36)
        im.alpha_composite(ring, (cx - 120, 40))
    ImageDraw.Draw(im).rounded_rectangle([250, 145, 310, 175], 10, fill=(200, 205, 220))
    return im


@lru_cache(None)
def bars():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bar = capsule(46, H + 40, (110, 115, 130), (200, 210, 230), radius=23, spec=0.6)
    for x in range(60, W, 125):
        im.alpha_composite(bar, (x, -20))
    for y in (300, 1500):
        im.alpha_composite(capsule(W, 50, (90, 95, 110), (200, 210, 230), radius=25).rotate(0), (0, y))
    return im


def stamp(text, col, size=110, filled=False):
    t = text_img(text, size, WHITE if filled else col, F_BLACK, max_w=3000)
    im = Image.new("RGBA", (t.width + 70, t.height + 50), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([8, 8, im.width - 8, im.height - 8], 24, outline=WHITE if filled else col,
                                         width=14, fill=col if filled else None)
    im.alpha_composite(t, (35, 25))
    return im


OVQ = []


def pop(f, im, cx, cy, T, t0, rot=0, dur=0.3):
    if T >= t0 and im is not None:
        OVQ.append((im, cx, cy, T, t0, rot, dur))


def draw_overlays(f):
    for im, cx, cy, T, t0, rot, dur in OVQ:
        l, _, r, _ = im.getchannel("A").point(lambda v: 255 if v > 140 else 0).getbbox() or (0, 0, im.width, 0)
        cap = 2 * min(cx - SAFE_L, SAFE_R - cx) / max(1, r - l) * (0.93 if rot else 1)
        paste_c(f, im, cx, cy, min(cap, max(0.02, ease_back(clamp01((T - t0) / dur), 2.2))), rot=rot)


def head(f, text, T, t0, y=330, size=100, col=WHITE, glow=BLUE):
    pop(f, text_img(text, size, col, F_BLACK, stroke=6, glow=glow, max_w=3000), 540, y, T, t0)


# ------------------------------------------------------------------ shots (lt = local time, T = global)
def sh_intro(lt, T):
    f = street().copy()
    police_glow(f, T, 0.5)
    paste_c(f, car_img("fake"), 560, 1330)
    paste_c(f, beacon_img(int(T * 8) % 2 == 0, 110), 560, 1150)
    draw_char(f, "fake1", 330, 840, 0.95, arm_l=20, arm_r=110, legs=True, blink=S.blink(T, 1))
    draw_char(f, "fake2", 780, 850, 0.95, arm_l=-10, arm_r=35, legs=True, blink=S.blink(T, 2), hold=(1, "keys", 35))
    head(f, "ZWEI TYPEN", T, 0.0, 290, 116)
    head(f, "SPIELEN POLIZEI", T, wt("spielen"), 450, 92, YELLOW, RED)
    return zoom_frame(f, 1.0 + 0.05 * lt, 540, 1000)


def sh_beacon(lt, T):
    f = street().copy()
    p = ease_out(lt / 0.45)
    f = zoom_frame(f, 2.0, 560, 1250)
    paste_c(f, car_img("fake", 1500), 560, 1500)
    on = lt > 0.45 and int(T * 10) % 2 == 0
    paste_c(f, beacon_img(on, 300), 560, lerp(500, 980, p))
    draw_char(f, "fake1", 430, lerp(380, 640, p), 1.6, arm_l=0, arm_r=170, front_arms=True)
    if lt > 0.45:
        police_glow(f, T, 1.0)
        head(f, "MIT BLAULICHT", T, wt("Blaulicht"), 330, 104, WHITE, BLUE)
    return f


def scene_selfie(T, cheer=False):
    g = street().copy()
    g = zoom_frame(g, 1.7, 540, 1100)
    police_glow(g, T, 0.7)
    draw_char(g, "fake1", 540, 900, 2.0, arm_l=150 if cheer else 20, arm_r=150 if cheer else 60,
              mouth=0.7 if cheer else talking(T, 3.7, 6.1), blink=S.blink(T, 4))
    return g


def sh_live(lt, T):
    f = street().copy()
    police_glow(f, T, 0.5)
    in_phone(f, scene_selfie(T), 540, 1020, T, 1.0 * (0.85 + 0.15 * ease_back(clamp01(lt / 0.4))),
             hearts=clamp01(lt / 1.5), rot=-4 * (1 - ease_out(lt / 0.5)))
    head(f, "LIVE AUF TIKTOK", T, wt("live"), 260, 88, WHITE, RED)
    return f


def sh_keinfilm(lt, T):
    f = gradient(W, H, (10, 6, 24), (2, 2, 8))
    # torn film strip
    d = ImageDraw.Draw(f)
    for i in range(6):
        y = 600 + i * 130
        d.rectangle([0, y, W, y + 100], fill=(30, 30, 40))
        for x in range(20, W, 70):
            d.rectangle([x, y + 10, x + 30, y + 26], fill=(10, 10, 14))
            d.rectangle([x, y + 74, x + 30, y + 90], fill=(10, 10, 14))
    pop(f, stamp("KEIN FILM", RED, 130), 540, 960, T, wt("Kein"), rot=-8)
    return glitch(f, T, 0.8 if lt < 0.25 else 0.0)


def sh_sign(lt, T):
    f = street(7).copy()
    f = zoom_frame(f, 1.15, 540, 1200)
    d = ImageDraw.Draw(f)
    paste_c(f, radial(1200, (255, 220, 80), 0.25, 1.5), 540, 980)
    drop = ease_back(clamp01(lt / 0.5), 1.4)
    paste_c(f, ortsschild(), 540, lerp(-400, 1040, drop))
    head(f, "WIRKLICH PASSIERT", T, wt("wirklich"), 300, 92, YELLOW, RED)
    pop(f, text_img("DEZEMBER 2026", 60, WHITE, F_BOLD), 540, 430, T, wt("Dezember"))
    return f


def sh_stop(lt, T):
    f = street().copy()
    police_glow(f, T, 0.7)
    t_car = wt("halten")
    p = ease_out(clamp01((T - t_car) / 0.9))
    if T >= t_car - 0.4:
        paste_c(f, car_img("civil"), lerp(1500, 700, p), 1330)
    wave = 30 * math.sin(T * 9)
    draw_char(f, "fake1", 240, 840, 0.95, arm_l=20, arm_r=120 + wave, legs=True, blink=S.blink(T, 1))
    draw_char(f, "fake2", 540, 850, 0.9, arm_l=-60, arm_r=20, legs=True, blink=S.blink(T, 2))
    pop(f, text_img("18", 130, YELLOW, F_BLACK, stroke=6, glow=RED), 240, 560, T, wt("18"))
    pop(f, text_img("19", 130, YELLOW, F_BLACK, stroke=6, glow=RED), 540, 570, T, wt("19"))
    head(f, "HALTEN AUTOS AN", T, t_car, 260, 88)
    return zoom_frame(f, 1.0 + 0.06 * lt, 500, 1000)


def sh_window(lt, T):
    f = gradient(W, H, (10, 8, 30), (30, 10, 40))
    police_glow(f, T, 0.9)
    d = ImageDraw.Draw(f)
    d.rounded_rectangle([-60, 980, 700, 1900], 60, fill=(34, 36, 50), outline=TEAL, width=8)  # car door/window
    d.rounded_rectangle([0, 1020, 640, 1500], 40, fill=(20, 30, 52))
    draw_char(f, "klaus", 320, 1260, 1.05, arm_l=10, arm_r=10, worried=True, blink=S.blink(T, 3))
    draw_char(f, "fake1", 820, 820, 1.5, arm_l=10, arm_r=80, mouth=talking(T, wt("Führerschein"), wt("bitte", end=True)),
              blink=S.blink(T, 1))
    b = text_img("„Führerschein und\nFahrzeugpapiere, bitte!“", 54, (20, 20, 30), F_INTER_B, max_w=760)
    bub = Image.new("RGBA", (b.width + 80, b.height + 100), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle([0, 0, bub.width, bub.height - 40], 40, fill=WHITE)
    bd.polygon([(bub.width - 200, bub.height - 42), (bub.width - 120, bub.height - 42), (bub.width - 90, bub.height)],
               fill=WHITE)
    bub.alpha_composite(b, (40, 30))
    pop(f, bub, 520, 330, T, wt("Führerschein"))
    return zoom_frame(f, 1.04 + 0.04 * lt)


def sh_papers(lt, T):
    f = gradient(W, H, (10, 8, 30), (30, 10, 40))
    police_glow(f, T, 0.8)
    p = ease_out(clamp01(lt / 0.8))
    draw_char(f, "fake1", 760, 900, 1.6, arm_l=10, arm_r=60, blink=S.blink(T, 1))
    hand_x, hand_y = lerp(80, 560, p), lerp(1400, 1150, p)
    paste_c(f, license_img(), hand_x, hand_y, rot=8)
    paste_c(f, sphere(120, C.CHAR["klaus"]["skin"], MAGENTA, 0.2), hand_x - 230, hand_y + 120)
    pop(f, stamp("LAUT POLIZEI", BLUE, 80), 540, 420, T, wt("laut"), rot=5)
    return f


def sh_content(lt, T):
    f = street().copy()
    police_glow(f, T, 0.6)
    in_phone(f, scene_selfie(T, cheer=True), 540, 1080, T, 0.8, hearts=1.0)
    head(f, "PERFEKTER", T, wt("perfekter"), 240, 104, WHITE, MAGENTA)
    head(f, "CONTENT?", T, wt("Content"), 370, 120, YELLOW, MAGENTA)
    return f


def sh_realcops(lt, T):
    f = street().copy()
    police_glow(f, T, 1.0)
    p = ease_out(clamp01((T - wt("auffliegen")) / 0.8))
    paste_c(f, car_img("fake"), 300, 1330)
    if p > 0:
        x = lerp(1600, 760, p)
        paste_c(f, car_img("police", 640), x, 1360)
        lightbar(f, x, 1205, T)
    worried = p > 0.3
    draw_char(f, "fake1", 280, 820, 0.9, arm_l=150 if worried else 20, arm_r=150 if worried else 60,
              legs=True, worried=worried, mouth=0.6 if worried else 0)
    draw_char(f, "fake2", 470, 830, 0.88, arm_l=150 if worried else -10, arm_r=150 if worried else 20,
              legs=True, worried=worried, mouth=0.6 if worried else 0)
    head(f, "DER LIVESTREAM", T, wt("Doch"), 260, 84)
    head(f, "LÄSST SIE AUFFLIEGEN", T, wt("auffliegen"), 410, 72, RED, RED)
    out = glitch(f, T, 0.9) if T < wt("Doch") + 0.25 else f
    return out


def sh_festnahme(lt, T):
    f = Image.new("RGBA", (W, H), (250, 220, 40, 255))
    d = ImageDraw.Draw(f)
    for i in range(48):
        a = i / 48 * math.tau
        d.polygon([(540, 960), (540 + math.cos(a) * 1700, 960 + math.sin(a) * 1700),
                   (540 + math.cos(a + 0.05) * 1700, 960 + math.sin(a + 0.05) * 1700)], fill=(255, 140, 30))
    draw_char(f, "fake1", 300, 1000, 1.1, arm_l=150, arm_r=150, mouth=0.9, worried=True)
    draw_char(f, "fake2", 790, 1000, 1.1, arm_l=150, arm_r=150, mouth=0.9, worried=True)
    draw_char(f, "cop", 540, 1350, 1.3, arm_l=40, arm_r=40)
    pop(f, handcuffs(), 540, 700, T, wt("Festnahme") + 0.1)
    pop(f, stamp("FESTNAHME", (200, 10, 30), 120, True), 540, 380, T, wt("Festnahme"), rot=-6)
    ImageDraw.Draw(f).rectangle([0, 0, W - 1, H - 1], outline=(0, 0, 0), width=36)
    return zoom_frame(f, 1.0 + 0.06 * ease_out(lt / 0.3))


def sh_law(lt, T):
    f = gradient(W, H, (14, 10, 34), (4, 4, 12))
    paste_c(f, radial(1400, (255, 230, 160), 0.25, 1.4), 540, 1100)
    draw_char(f, "fake1", 360, 1050, 1.2, arm_l=5, arm_r=5, worried=True, blink=S.blink(T, 1))
    draw_char(f, "fake2", 740, 1060, 1.15, arm_l=5, arm_r=5, worried=True, blink=S.blink(T, 2))
    pb = ease_out(clamp01((T - wt("Gefängnis")) / 0.35))
    if T > wt("Vorwurf"):
        b = bars()
        f.alpha_composite(b, (0, int(lerp(-H, 0, pb))))
    head(f, "§ 132 StGB", T, wt("Vorwurf"), 250, 72, (190, 210, 255), BLUE)
    head(f, "AMTSANMASSUNG", T, wt("Amtsanma"), 380, 88, WHITE, RED)
    pop(f, text_img("BIS ZU", 64, WHITE, F_BOLD, stroke=5), 540, 520, T, wt("bis"))
    pop(f, text_img("2 JAHRE", 170, YELLOW, F_BLACK, stroke=10, glow=RED, max_w=3000), 540, 690, T, wt("zwei", 1))
    pop(f, text_img("GEFÄNGNIS", 96, WHITE, F_BLACK, stroke=6, glow=RED, max_w=3000), 540, 880, T, wt("Gefängnis"))
    return f


def sh_ende(lt, T):
    f = gradient(W, H, (8, 6, 22), (2, 2, 6))
    g = gradient(W, H, (14, 10, 34), (4, 4, 12))
    draw_char(g, "fake1", 400, 1050, 1.6, worried=True)
    draw_char(g, "fake2", 760, 1080, 1.5, worried=True)
    g.alpha_composite(bars())
    in_phone(f, g, 540, 1130, T, 0.72, hearts=0.0)
    off = T > wt("aufgeflogen")
    if off:   # stream ends
        d = ImageDraw.Draw(f)
        d.rounded_rectangle([270, 1060, 810, 1200], 30, fill=(0, 0, 0, 220))
        d.text((540, 1130), "LIVE BEENDET", font=font(F_BLACK, 50), fill=RED, anchor="mm")
    head(f, "LIVE GESTREAMT.", T, wt("Live", 1), 260, 80, WHITE, BLUE)
    head(f, "LIVE AUFGEFLOGEN.", T, wt("aufgeflogen"), 410, 80, RED, RED)
    return glitch(f, T, 0.7) if off and T < wt("aufgeflogen") + 0.2 else f


def sh_pov(lt, T):
    f = S.road_bg(T * 0.2, horizon=900, speed=0.25, morning=False)
    police_glow(f, T, 1.0)
    paste_c(f, beacon_img(int(T * 8) % 2 == 0, 90), 540, 860)
    draw_char(f, "fake1", 470, 820, 0.42, arm_l=20, arm_r=130 + 25 * math.sin(T * 9), legs=True)
    draw_char(f, "fake2", 620, 825, 0.4, legs=True)
    d = ImageDraw.Draw(f)                    # windshield + dashboard
    d.rectangle([0, 1500, W, H], fill=(14, 14, 20))
    d.ellipse([290, 1450, 790, 1950], outline=(60, 60, 80), width=40)
    d.polygon([(0, 0), (120, 0), (0, 1500)], fill=(14, 14, 20))
    d.polygon([(W, 0), (W - 120, 0), (W, 1500)], fill=(14, 14, 20))
    head(f, "HÄTTEST DU", T, wt("Hättest"), 330, 104, WHITE, BLUE)
    pulse = 1 + 0.05 * math.sin(T * 9)
    if T > wt("angehalten"):
        pop(f, text_img("ANGEHALTEN?", 110, YELLOW, F_BLACK, stroke=8, glow=RED), 540, 490, T, wt("angehalten"))
    if T > wt("angehalten") + 0.3:
        pop(f, text_img("JA / NEIN  →  KOMMENTARE", 46, WHITE, F_BOLD, stroke=4, max_w=3000), 540, 640, T, wt("angehalten") + 0.3)
    head(f, "UND JETZT EHRLICH:", T, wt("ehrlich") - 0.6, 200, 50, WHITE, MAGENTA)
    return zoom_frame(f, 1.0 + 0.04 * lt, 540, 900)


SHOTS = [(0.0, sh_intro), (2.4, sh_beacon), (3.7, sh_live), (6.15, sh_keinfilm), (7.35, sh_sign),
         (10.9, sh_stop), (14.3, sh_window), (16.5, sh_papers), (19.3, sh_content), (22.65, sh_realcops),
         (25.7, sh_festnahme), (26.78, sh_law), (32.0, sh_ende), (34.85, sh_pov)]
CUTS = [s for s, _ in SHOTS]


# ------------------------------------------------------------------ overlays
def captions(f, T):
    cur = [i for i, w in enumerate(WORDS) if w["start"] - 0.02 <= T]
    if not cur or T > WORDS[cur[-1]]["end"] + 0.5:
        return
    i = cur[-1]
    g0 = i - i % 3
    grp = WORDS[g0:g0 + 3]
    ims = [text_img(w["text"].strip("„“").upper(), 62, YELLOW if k + g0 == i else WHITE, F_BLACK, stroke=8)
           for k, w in enumerate(grp)]
    total = sum(im.width for im in ims) + 14 * (len(ims) - 1)
    sc = min(1.0, (SAFE_R - SAFE_L) / total)
    x = W / 2 - total * sc / 2
    for k, im in enumerate(ims):
        paste_c(f, im, x + im.width * sc / 2, 1560, sc * (1.08 if k + g0 == i else 1.0))
        x += (im.width + 14) * sc


@lru_cache(None)
def banner():
    t = text_img("BASIEREND AUF ECHTEN EREIGNISSEN", 32, WHITE, F_BOLD)
    b = Image.new("RGBA", (t.width + 40, t.height + 14), (229, 20, 40, 235))
    b.alpha_composite(t, (20, 7))
    return b


VIG = None


def render_frame(fi):
    global VIG
    if VIG is None:
        VIG = vignette_img()
    T = fi / FPS
    k = max(i for i, c in enumerate(CUTS) if T >= c)
    lt = T - CUTS[k]
    OVQ.clear()
    f = SHOTS[k][1](lt, T).convert("RGBA")
    if lt < 0.16:                                     # punch-in on every cut
        f = zoom_frame(f, 1 + 0.08 * (1 - ease_out(lt / 0.16)))
    draw_overlays(f)
    f = (f if SHOTS[k][1] is sh_festnahme else bloom(f, 0.8)).convert("RGBA")
    f.alpha_composite(VIG)
    paste_c(f, banner(), 540, 112)
    captions(f, T)
    d = ImageDraw.Draw(f)
    d.rectangle([0, H - 12, int(W * T / TOTAL), H], fill=YELLOW)
    if lt < 0.08 or T > TOTAL - 0.12:                 # white flash cut, loops into the start
        a = 1 - lt / 0.08 if lt < 0.08 else (T - (TOTAL - 0.12)) / 0.12
        f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(170 * clamp01(a)))))
    return f.convert("RGB").tobytes()


# ------------------------------------------------------------------ sound design
def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def make_sfx(path):
    rng = np.random.default_rng(5)
    n = int((TOTAL + 1) * SR)
    out = np.zeros(n)

    def put(sig, t, g=1.0):
        i = int(max(0, t) * SR)
        sig = sig[: max(0, n - i)]
        out[i:i + len(sig)] += sig * g

    m = int(0.6 * SR)
    t = np.arange(m) / SR
    boom = np.sin(2 * np.pi * (42 + 120 * np.exp(-t * 18)) * t) * env(m, 0.002, 0.2) + \
        rng.standard_normal(m) * env(m, 0.001, 0.03) * 0.4
    sw = int(0.4 * SR)
    whoosh = np.convolve(rng.standard_normal(sw), np.ones(30) / 30, "same") * np.sin(np.pi * np.arange(sw) / sw) ** 2 * 3
    cm = int(0.08 * SR)
    click = np.sin(2 * np.pi * 2600 * np.arange(cm) / SR) * env(cm, 0.0005, 0.01)

    def siren(a, b, g):
        mm = int((b - a) * SR)
        tt = np.arange(mm) / SR
        fr = np.where((tt * 1.5) % 1 < 0.5, 740, 980)
        put(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, np.minimum(tt, (b - a) - tt) / 0.25), a, g)

    for c in CUTS[1:]:
        put(whoosh, c - 0.22, 0.45)
        put(boom, c, 0.6)
    for w, occ in (("Blaulicht", 0), ("Film", 0), ("Festnahme", 0), ("Gefängnis", 0), ("angehalten", 0)):
        put(boom, wt(w, occ), 1.0)
    put(click, wt("Festnahme") + 0.15, 1.0)
    put(click, wt("Festnahme") + 0.25, 1.0)
    siren(2.6, 6.1, 0.07)
    siren(wt("auffliegen") - 0.3, 26.7, 0.14)
    siren(34.85, TOTAL, 0.06)
    # tyre screech when the car stops
    sm = int(0.6 * SR)
    st = np.arange(sm) / SR
    put(np.sin(2 * np.pi * (2200 + 300 * np.sin(st * 40)) * st) * env(sm, 0.02, 0.25) * 0.25, wt("halten") + 0.6)
    # dark trap beat, ducked under the voice by level only
    beat = 60 / 140
    km = int(0.35 * SR)
    kt = np.arange(km) / SR
    kick = np.sin(2 * np.pi * (40 + 110 * np.exp(-kt * 30)) * kt) * env(km, 0.001, 0.15)
    hm = int(0.03 * SR)
    hat = np.diff(rng.standard_normal(hm + 1)) * env(hm, 0.0005, 0.008)
    i, tb = 0, 0.0
    while tb < TOTAL - 0.4:
        if i % 8 in (0, 3, 6):
            put(kick, tb, 0.5)
        put(hat, tb, 0.12 if i % 2 else 0.2)
        tb += beat / 2
        i += 1
    with wave.open(str(path), "wb") as wv:
        wv.setnchannels(1)
        wv.setsampwidth(2)
        wv.setframerate(SR)
        wv.writeframes((np.clip(out, -1, 1) * 30000).astype(np.int16).tobytes())


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        (BUILD / "stills").mkdir(parents=True, exist_ok=True)
        for x in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), render_frame(int(float(x) * FPS))).save(
                BUILD / "stills" / f"t{float(x):05.1f}.png")
        return
    BUILD.mkdir(parents=True, exist_ok=True)
    silent = BUILD / "video_silent.mp4"
    if "mux" not in sys.argv:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                               "-crf", "19", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as pool:
            for buf in pool.imap(render_frame, range(NF), chunksize=6):
                ff.stdin.write(buf)
        ff.stdin.close()
        ff.wait()
        print("video rendered", silent)
    voice, sfx, mix = BUILD / "voice.mp3", BUILD / "sfx.wav", BUILD / "mix.wav"
    if not voice.exists():
        print("missing", voice, "- put the ElevenLabs export there, then run: python3 render11.py mux")
        return
    make_sfx(sfx)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice), "-i", str(sfx), "-filter_complex",
                    f"[0:a]apad=pad_dur={TAIL + 0.5}[v];[1:a]volume=0.5[s];[v][s]amix=inputs=2:normalize=0:duration=longest,"
                    "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), "-t", f"{TOTAL:.3f}", str(mix)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(mix), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(OUT)], check=True)
    print("done", OUT, f"{TOTAL:.2f}s")


if __name__ == "__main__":
    main()
