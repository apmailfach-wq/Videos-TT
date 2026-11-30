"""Render huss-weihnachtsmarkt.mp4 – faceless take on the "Huss Huss" trend.

"In dieser Stadt gehen alle auf den Weihnachtsmarkt … außer mir": a figure sits
alone at a desk with the Bußgeldkatalog, Christmas market and fireworks behind
the window. At HUSS_AT seconds (default 5.0) the "HUSS!" of the trend sound
should land: flash, shake, red stamp with the fine. Silent audio track – the
trend sound is added in the TikTok app (100 %) and trimmed so its "HUSS!" hits
the stamp.

    python3 huss.py                 # -> ../../huss-weihnachtsmarkt.mp4
    HUSS_AT=4.2 python3 huss.py     # move the punchline
    python3 huss.py preview 1 4 5.3 8
"""
import math
import os
import random
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "fonts"
OUT = ROOT / "huss-weihnachtsmarkt.mp4"
STILLS = ROOT / "build" / "fullprice" / "huss" / "stills"
W, H, FPS = 1080, 1920, 30
HUSS = float(os.environ.get("HUSS_AT", "5.0"))
DUR = HUSS + 4.5

F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HEAD_B = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_MONO_B = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"

BG = (13, 15, 24)
WHITE = (255, 255, 255)
INK = (24, 24, 28)
YELLOW = (255, 214, 10)
RED = (232, 44, 52)
TEAL = (24, 168, 152)
SKY = (22, 26, 58)
WOOD = (70, 46, 34)
WOOD_D = (52, 34, 26)
LIGHTS = [(255, 214, 10), (255, 90, 120), (90, 200, 255), (140, 255, 160), (255, 150, 60)]

WIN = (130, 560, 950, 1060)   # window rect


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


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


random.seed(3)
BURSTS = [{"t": i * 0.9 + random.uniform(-0.2, 0.2), "x": random.uniform(WIN[0] + 90, WIN[2] - 90),
           "y": random.uniform(WIN[1] + 70, WIN[1] + 230), "c": random.choice(LIGHTS),
           "n": random.randint(16, 24), "r": random.uniform(60, 110)} for i in range(14)]
# big celebratory bursts right on the punchline
BURSTS += [{"t": HUSS + k * 0.12, "x": x, "y": y, "c": c, "n": 28, "r": 170}
           for k, (x, y, c) in enumerate([(300, 680, YELLOW), (780, 700, LIGHTS[1]), (540, 640, LIGHTS[2])])]
STALLS = [(WIN[0] + 20 + i * 205, random.choice(LIGHTS)) for i in range(4)]


def draw_window(img, t):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = WIN
    d.rectangle(WIN, fill=SKY)
    # stars
    rs = random.Random(5)
    for _ in range(40):
        sx, sy = rs.uniform(x0, x1), rs.uniform(y0, y0 + 250)
        tw = 0.5 + 0.5 * math.sin(t * 3 + sx)
        c = mix(SKY, WHITE, 0.25 + 0.5 * tw)
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=c)
    # fireworks
    for b in BURSTS:
        a = t - b["t"]
        if not 0 <= a < 1.4:
            continue
        p = ease_out(a / 1.0)
        fade = 1 - clamp01((a - 0.25) / 1.15)
        col = mix(SKY, b["c"], 0.9 * fade)
        for k in range(b["n"]):
            ang = 2 * math.pi * k / b["n"]
            r = b["r"] * p
            x = b["x"] + math.cos(ang) * r
            y = b["y"] + math.sin(ang) * r + 30 * a * a
            rr = 4 * fade + 1
            if x0 < x < x1 and y0 < y < y1:
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
    # market stalls
    base = y1 - 20
    for sx, col in STALLS:
        w = 170
        d.rectangle([sx, base - 120, sx + w, base], fill=(46, 30, 24))
        d.polygon([(sx - 15, base - 120), (sx + w / 2, base - 185), (sx + w + 15, base - 120)], fill=(120, 30, 40))
        d.rectangle([sx + 20, base - 95, sx + w - 20, base - 40], fill=mix((60, 40, 20), YELLOW, 0.55))
    # string lights
    for i in range(36):
        lx = x0 + 15 + i * (x1 - x0 - 30) / 35
        ly = y0 + 330 + 28 * math.sin(i / 35 * math.pi)
        on = (i + int(t * 4)) % 3 != 0
        c = LIGHTS[i % len(LIGHTS)] if on else (60, 60, 70)
        d.ellipse([lx - 6, ly - 6, lx + 6, ly + 6], fill=c)
    # people silhouettes walking past (partying)
    for k in range(5):
        px = x0 + ((t * 60 + k * 190) % (x1 - x0 + 80)) - 40
        py = base
        d.ellipse([px - 16, py - 120, px + 16, py - 88], fill=(30, 30, 44))
        d.rounded_rectangle([px - 22, py - 86, px + 22, py], 14, fill=(30, 30, 44))
    # frame
    d.rectangle(WIN, outline=(92, 64, 48), width=22)
    d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=(92, 64, 48), width=14)
    d.line([x0, (y0 + y1) / 2 - 60, x1, (y0 + y1) / 2 - 60], fill=(92, 64, 48), width=14)


def draw_room(img, t):
    d = ImageDraw.Draw(img)
    # lamp glow cone
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon([(220, 1000), (60, 1330), (700, 1330), (300, 1000)], fill=(255, 214, 120, 38))
    img.alpha_composite(glow)
    # lamp
    d.line([150, 1300, 150, 1060], fill=(60, 60, 70), width=12)
    d.line([150, 1060, 250, 1000], fill=(60, 60, 70), width=12)
    d.polygon([(205, 960), (310, 1000), (280, 1035), (190, 1000)], fill=(80, 84, 96))

    # figure (behind desk)
    cx = 560
    hit = t - HUSS
    bob = 3 * math.sin(t * 2.2)
    look_up = ease_out(hit / 0.15) if hit >= 0 else 0.0
    hy = 1105 + bob - 18 * look_up
    d.rounded_rectangle([cx - 115, 1185 + bob, cx + 115, 1360], 60, fill=TEAL)
    d.ellipse([cx - 78, hy - 78, cx + 78, hy + 78], fill=(240, 200, 170))
    # hair / beanie
    d.chord([cx - 82, hy - 92, cx + 82, hy + 50], 180, 360, fill=(200, 40, 50))
    d.ellipse([cx - 18, hy - 112, cx + 18, hy - 76], fill=WHITE)
    # glasses
    gy = hy + 10
    for gx in (cx - 34, cx + 34):
        d.ellipse([gx - 26, gy - 22, gx + 26, gy + 22], outline=INK, width=6)
    d.line([cx - 8, gy, cx + 8, gy], fill=INK, width=6)
    if look_up > 0.5 and hit < 1.2:
        # glint
        d.line([cx + 40, gy - 14, cx + 52, gy - 2], fill=WHITE, width=5)
    # mouth: flat -> smug grin after HUSS
    if hit >= 0:
        d.arc([cx - 30, hy + 20, cx + 30, hy + 55], 15, 165, fill=INK, width=6)
    else:
        d.line([cx - 20, hy + 42, cx + 20, hy + 42], fill=INK, width=6)

    # desk
    d.rectangle([0, 1330, W, 1520], fill=WOOD)
    d.rectangle([0, 1330, W, 1346], fill=(96, 66, 48))
    d.rectangle([0, 1505, W, 1520], fill=WOOD_D)

    # open book
    bx, by = cx, 1300
    d.polygon([(bx - 230, by), (bx - 6, by + 18), (bx - 6, by + 120), (bx - 250, by + 100)], fill=(250, 248, 242))
    d.polygon([(bx + 230, by), (bx + 6, by + 18), (bx + 6, by + 120), (bx + 250, by + 100)], fill=(250, 248, 242))
    for i in range(4):
        y = by + 32 + i * 20
        d.line([bx - 210, y - 6 + i * 0, bx - 30, y + 8], fill=(170, 170, 176), width=5)
        d.line([bx + 30, y + 8, bx + 210, y - 6], fill=(170, 170, 176), width=5)
    # highlighter stroke (repeats)
    ph = (t * 0.9) % 1.0
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.line([bx + 30, by + 60, bx + 30 + 180 * ease_out(ph * 1.3), by + 60 - 14 * ph], fill=(255, 230, 0, 150), width=16)
    img.alpha_composite(hl)
    # arm with highlighter
    ax, ay = bx + 30 + 180 * ease_out(ph * 1.3), by + 52 - 14 * ph
    d.line([cx + 90, 1240 + bob, ax, ay], fill=TEAL, width=34)
    d.ellipse([ax - 20, ay - 20, ax + 20, ay + 20], fill=(240, 200, 170))
    d.line([ax, ay, ax + 18, ay - 40], fill=YELLOW, width=12)
    # cover label
    d.rounded_rectangle([bx - 190, by - 64, bx + 190, by - 14], 10, fill=RED)
    d.text((bx, by - 56), "BUSSGELDKATALOG", font=font(F_MONO_B, 32), fill=WHITE, anchor="mt")

    # untouched Glühwein mug with steam
    mx, my = 215, 1300
    d.rounded_rectangle([mx - 50, my - 70, mx + 50, my + 40], 16, fill=(200, 40, 50))
    d.arc([mx + 30, my - 50, mx + 80, my + 10], 270, 90, fill=(200, 40, 50), width=12)
    d.ellipse([mx - 46, my - 80, mx + 46, my - 60], fill=(110, 20, 30))
    for k in range(3):
        pts = [(mx - 25 + k * 25 + 10 * math.sin(t * 3 + j * 0.7 + k), my - 95 - j * 22) for j in range(6)]
        d.line(pts, fill=(170, 174, 190), width=5)
    d.text((mx, my + 52), "Glühwein", font=font(F_HAND, 44), fill=(220, 220, 230), anchor="mt")
    # car keys, pushed away
    kx, ky = 900, 1330
    d.ellipse([kx - 26, ky - 26, kx + 26, ky + 26], outline=(200, 200, 210), width=8)
    d.rounded_rectangle([kx + 18, ky - 12, kx + 90, ky + 12], 6, fill=(200, 200, 210))
    d.text((kx + 20, ky + 34), "bleibt hier", font=font(F_HAND, 40), fill=(220, 220, 230), anchor="mt")


def stamp(lines, color, size):
    f = font(F_HEAD, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lh = int(size * 1.18)
    w = max(text_w(tmp, s, f) for s in lines) + 70
    h = lh * len(lines) + 50
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, w + 10, h + 10], 20, fill=(255, 255, 255, 235), outline=color + (255,), width=12)
    for i, s in enumerate(lines):
        d.text(((w + 20) / 2, 34 + i * lh), s, font=f, fill=color + (255,), anchor="mt")
    return im


STAMP = stamp(["0,5 ‰ =", "500 € +", "FAHRVERBOT"], RED, 96)


def draw_text(img, t):
    d = ImageDraw.Draw(img)
    f = font(F_BODY, 58)
    lines = ["In dieser Stadt gehen alle", "auf den Weihnachtsmarkt …"]
    if t >= HUSS * 0.55:
        lines.append("… außer mir.")
    lh = 76
    top = 250
    widths = [text_w(d, s, f) for s in lines]
    bw = max(widths) + 70
    d.rounded_rectangle([W / 2 - bw / 2, top - 26, W / 2 + bw / 2, top + lh * len(lines) + 8], 26, fill=WHITE)
    for i, s in enumerate(lines):
        col = RED if s.startswith("… außer") else INK
        d.text((W / 2, top + i * lh), s, font=f, fill=col, anchor="mt")


def frame(n):
    t = n / FPS
    hit = t - HUSS
    # slow push-in before the punchline
    zoom = 1 + 0.06 * clamp01(t / HUSS) if hit < 0 else 1.06 - 0.02 * ease_out(hit / 0.3)
    scene = Image.new("RGBA", (W, H), BG + (255,))
    draw_window(scene, t)
    draw_room(scene, t)
    if zoom != 1:
        sw, sh = int(W * zoom), int(H * zoom)
        scene = scene.resize((sw, sh), Image.BILINEAR)
        cx, cy = (sw - W) // 2, int((sh - H) * 0.62)
        scene = scene.crop((cx, cy, cx + W, cy + H))
    img = Image.new("RGBA", (W, H), BG + (255,))
    dx = dy = 0
    if 0 <= hit < 0.4:
        amp = 26 * (1 - hit / 0.4)
        dx, dy = int(amp * math.sin(hit * 95)), int(amp * math.cos(hit * 80))
    img.alpha_composite(scene, (dx, dy))
    draw_text(img, t)
    if hit >= 0:
        sc = 1 + 0.9 * (1 - ease_out(hit / 0.16))
        st = STAMP.rotate(-8, resample=Image.BICUBIC, expand=True)
        st = st.resize((int(st.width * sc), int(st.height * sc)), Image.BICUBIC)
        if hit < 0.16:
            st.putalpha(st.getchannel("A").point(lambda v: int(v * clamp01(hit / 0.16))))
        img.alpha_composite(st, (int(W / 2 - st.width / 2) + dx, int(775 - st.height / 2) + dy))
    if hit >= 1.6:
        p = ease_back((hit - 1.6) / 0.35)
        d = ImageDraw.Draw(img)
        f = font(F_HEAD_B, 40)
        s = "Mehr in TEIL 2 → Profil"
        tw = text_w(d, s, f)
        y = 1575 + (1 - p) * 60
        d.rounded_rectangle([W / 2 - tw / 2 - 34, y, W / 2 + tw / 2 + 34, y + 80], 40, fill=YELLOW)
        d.text((W / 2, y + 18), s, font=f, fill=INK, anchor="mt")
    if 0 <= hit < 0.1:
        img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.7 * (1 - hit / 0.1))
    return img.convert("RGB").tobytes()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        STILLS.mkdir(parents=True, exist_ok=True)
        for s in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(STILLS / f"t{float(s):05.1f}.png")
        print("stills ->", STILLS)
        return
    total = int(DUR * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(OUT)], stdin=subprocess.PIPE)
    with Pool() as pool:
        for buf in pool.imap(frame, range(total), chunksize=8):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()
    print("wrote", OUT, round(DUR, 2), "s")


if __name__ == "__main__":
    main()
