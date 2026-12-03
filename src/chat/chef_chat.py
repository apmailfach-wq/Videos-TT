"""„Dein Chef schreibt DAS?“ – chat-story format (≈ 40 s).

A phone shows a chat with „Chef“: typing dots, message bubbles with a ping, then a
question chip „Darf der Chef das? JA / NEIN“, a big verdict stamp over the phone and a
one-line legal explanation. Hook: „Nur 1 von 4 ist legal.“ End: solutions + „Schick das
deinem Kollegen“. Same dark-violet brand look as the other series. No voice; SFX only.

    python3 chef_chat.py                 # -> ../../chef-chat-job-teil1.mp4
    python3 chef_chat.py preview 2 7 9 12
"""
import math
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mentality"))
import mentality as m  # noqa: E402
from mentality import Pen, font, clamp01, ease_out, ease_back, mix  # noqa: E402

ROOT = HERE.parents[1]
OUT = ROOT / "chef-chat-job-teil1.mp4"
BUILD = ROOT / "build" / "chefchat"
W, H, FPS, S = 1080, 1920, 30, 2

WHITE, GOLD, RED, BLACK = m.WHITE, m.GOLD, m.RED, m.BLACK
GREEN = (60, 210, 120)
SOFT = (195, 185, 220)
F_HEAD, F_HEAD_B, F_BLACK, F_BODY, F_BODY_M = m.F_HEAD, m.F_HEAD_B, m.F_BLACK, m.F_BODY, m.F_BODY_M

PX0, PX1, PY0, PY1 = 150, 930, 300, 1330          # phone
CHAT_Y0 = 440
HOOK, SEG, END = 3.0, 8.4, 6.0
T_TYPE, T_MSG, T_Q, T_V, T_X = 0.35, 1.2, 3.6, 5.4, 5.9   # inside a segment

CHATS = [
    {"ctx": "Sonntag, 23:47", "msgs": ["Hey. Du bist gekündigt.", "Brauchst morgen nicht mehr kommen."],
     "legal": False, "stamp": "UNWIRKSAM",
     "why": "Kündigung per WhatsApp, SMS oder Mail ist unwirksam. Nur auf Papier mit Unterschrift (§ 623 BGB).",
     "short": "Kündigung per WhatsApp"},
    {"ctx": "Urlaub, Tag 3 · 3 verpasste Anrufe", "msgs": ["Warum gehst du nicht ran??", "Ruf SOFORT zurück!"],
     "legal": False, "stamp": "MUSST DU NICHT",
     "why": "Im Urlaub musst du nicht erreichbar sein. Urlaub ist zur Erholung da (Bundesurlaubsgesetz).",
     "short": "Anrufe im Urlaub"},
    {"ctx": "Montag, 07:05", "msgs": ["Ab jetzt will ich ab dem 1. Krankheitstag eine Krankschreibung."],
     "legal": True, "stamp": "DARF ER",
     "why": "Überraschung: Das darf er wirklich verlangen (§ 5 EFZG). Ohne Anordnung reicht sie ab Tag 4.",
     "short": "Krankschein ab Tag 1"},
    {"ctx": "Nach deiner Kündigung", "msgs": ["Dein Resturlaub verfällt übrigens.", "Pech gehabt ;)"],
     "legal": False, "stamp": "FALSCH",
     "why": "Resturlaub muss gewährt oder ausbezahlt werden (§ 7 Abs. 4 BUrlG). Das ist dein Geld!",
     "short": "Resturlaub verfällt"},
]
DUR = HOOK + SEG * len(CHATS) + END


def wrap(p, text, fnt, size, maxw):
    lines, cur = [], ""
    for w_ in text.replace("§ ", "§\u00a0").split(" "):
        t = (cur + " " + w_).strip()
        if p.tw(t, fnt, size) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    lines.append(cur)
    return lines


def phone(p, g, t, ctx=None, unread=False, dy=0):
    if dy:
        p = p.zoomed(1.0, 0, dy)
        g = g.zoomed(1.0, 0, dy) if g is not None else None
    if g is not None:
        g.rect(PX0 - 10, PY0 - 10, PX1 + 10, PY1 + 10, fill=(30, 18, 50))
    p.rect(PX0, PY0, PX1, PY1, fill=(14, 10, 22), outline=(90, 80, 120), width=6, r=60)
    p.rect(PX0 + 6, PY0 + 6, PX1 - 6, PY0 + 128, fill=(34, 28, 50), r=56)
    p.rect(PX0 + 6, PY0 + 70, PX1 - 6, PY0 + 128, fill=(34, 28, 50))
    p.ell(PX0 + 92, PY0 + 70, 38, fill=(96, 86, 130))
    p.text(PX0 + 92, PY0 + 44, "C", F_HEAD, 40, WHITE)
    p.text(PX0 + 150, PY0 + 34, "Chef", F_BODY, 42, WHITE, anchor="lt")
    p.text(PX0 + 150, PY0 + 84, "online", F_BODY_M, 28, (150, 220, 160), anchor="lt")
    if ctx:
        p.text(W / 2, PY0 + 150, ctx, F_BODY, 32, (175, 165, 200))


def bubble_msg(p, y, text, t_in, t):
    a = t - t_in
    if a < 0:
        return y
    q = ease_back(a / 0.25)
    lines = wrap(p, text, F_BODY_M, 54, 620)
    bw = max(p.tw(l, F_BODY_M, 54) for l in lines) + 60
    bh = len(lines) * 68 + 62
    x0 = PX0 + 34
    sc = 0.85 + 0.15 * q
    p.rect(x0, y, x0 + bw * sc, y + bh * sc, fill=(56, 48, 78), r=28)
    if q > 0.6:
        for i, l in enumerate(lines):
            p.text(x0 + 30, y + 20 + i * 68, l, F_BODY_M, 54, WHITE, anchor="lt")
        p.text(x0 + bw - 20, y + bh - 34, "✓✓".replace("✓✓", "gelesen"), F_BODY_M, 20, (150, 140, 175), anchor="rt")
    return y + bh + 22


def typing(p, y, t):
    x0 = PX0 + 34
    p.rect(x0, y, x0 + 150, y + 74, fill=(56, 48, 78), r=28)
    for k in range(3):
        b = 0.5 + 0.5 * math.sin(t * 10 - k * 0.9)
        p.ell(x0 + 42 + k * 34, y + 37 - 8 * b, 10, fill=mix((56, 48, 78), WHITE, 0.4 + 0.6 * b))


@lru_cache(maxsize=None)
def stamp_img(text, legal):
    col = GREEN if legal else RED
    f = font(F_HEAD, 104 * S)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while tmp.textbbox((0, 0), text, font=f)[2] > 700 * S:
        f = font(F_HEAD, f.size - 4 * S)
    tw = tmp.textbbox((0, 0), text, font=f)[2]
    w, h = tw + 90 * S, f.size + 90 * S
    im = Image.new("RGBA", (w + 20 * S, h + 20 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10 * S, 10 * S, w + 10 * S, h + 10 * S], 26 * S, fill=(16, 8, 20, 235), outline=col + (255,),
                        width=12 * S)
    d.text(((w + 20 * S) / 2, (h + 20 * S) / 2), text, font=f, fill=col + (255,), anchor="mm")
    return im


def slam(canvas, im, cx, cy, ang, a):
    if a <= 0:
        return
    sc = 1 + 0.9 * (1 - ease_out(a / 0.15))
    im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
    if a < 0.15:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * clamp01(a / 0.15))))
    canvas.alpha_composite(im, (int(cx * S - im.width / 2), int(cy * S - im.height / 2)))


def draw_segment(c, p, g, t, i):
    ch = CHATS[i]
    u = t - (HOOK + i * SEG)
    p.text(W / 2, 150, f"NACHRICHT {i + 1}/{len(CHATS)}", F_HEAD_B, 40, SOFT)
    p.text(W / 2, 212, "Darf dein Chef das?", F_BLACK, 52, WHITE)
    phone(p, g, u, ch["ctx"])
    y = CHAT_Y0 + 60
    for k, msg in enumerate(ch["msgs"]):
        t_in = T_MSG + k * 0.9
        if T_TYPE + k * 0.9 <= u < t_in:
            typing(p, y, u)
        y = bubble_msg(p, y, msg, t_in, u)
    # question chip
    if T_Q <= u < T_V:
        a = u - T_Q
        q = ease_back(a / 0.3)
        p.rect(90, 1370 + (1 - q) * 40, 990, 1600 + (1 - q) * 40, fill=(20, 14, 32), outline=WHITE, width=5, r=40)
        p.text(W / 2, 1390, "Legal oder nicht?", F_BLACK, 60, WHITE)
        pulse = 1 + 0.06 * math.sin(a * 12)
        for lbl, col, x in (("JA", GREEN, 370), ("NEIN", RED, 710)):
            p.rect(x - 140 * pulse, 1480, x + 140 * pulse, 1575, outline=col, width=7, r=34)
            p.text(x, 1490, lbl, F_HEAD, 60, col)
    # verdict
    va = u - T_V
    if va >= 0:
        if g is not None:
            col = (10, 60, 25) if ch["legal"] else (60, 8, 12)
            g.rect(PX0, PY0, PX1, PY1, fill=col)
        slam(c, stamp_img(ch["stamp"], ch["legal"]), W / 2, 1090, -8, va)
    xa = u - T_X
    if xa > 0:
        e = ease_out(xa / 0.4)
        lines = wrap(p, ch["why"], F_BODY, 42, 880)
        h = 44 + 56 * len(lines)
        p.rect(70, 1370, 1010, 1370 + h, fill=(20, 14, 32), outline=GREEN if ch["legal"] else RED, width=5, r=32)
        for k, l in enumerate(lines):
            p.text(W / 2, 1392 + k * 56, l, F_BODY, 42, mix(BLACK, WHITE, e))


def draw_hook(c, p, g, t):
    # frame 0 already shows everything important – no empty start
    sh = 10 * math.sin(t * 46) * max(0.0, 1 - t / 1.2)
    big = 150 * (1 + 0.25 * (1 - ease_out(t / 0.25)))
    p.text(W / 2 + sh, 70, "STOPP!", F_HEAD, big, RED, stroke=8, sfill=(20, 6, 10))
    if g is not None:
        g.rect(200, 90, 880, 240, fill=(110, 10, 18))
    p.text(W / 2, 262, "Schreibt dein Chef dir DAS?", F_BLACK, 66, WHITE)
    phone(p.zoomed(0.82, 540 * 0.18, 380), g.zoomed(0.82, 540 * 0.18, 380) if g is not None else None, t)
    vib = 7 * math.sin(t * 60) if t < 2.2 else 0
    y = 820
    p.rect(PX0 + 40 + vib, y, PX1 - 40 + vib, y + 190, fill=(70, 30, 42), outline=RED, width=5, r=30)
    p.text(PX0 + 80 + vib, y + 26, "Chef · jetzt", F_BODY, 34, SOFT, anchor="lt")
    p.text(PX0 + 80 + vib, y + 84, "Du bist gekündigt.", F_BLACK, 58, WHITE, anchor="lt")
    if g is not None:
        g.rect(PX0 + 40, y, PX1 - 40, y + 190, fill=(80, 10, 16))
    k = ease_back((t - 0.9) / 0.35)
    if k > 0:
        p.text(W / 2, 1460 + (1 - k) * 30, "3 von 4 sind ILLEGAL.", F_BLACK, 76, GOLD, stroke=4, sfill=(20, 12, 4))
        if g is not None:
            g.rect(140, 1470, 940, 1545, fill=tuple(int(v * 0.4 * min(1.0, k)) for v in GOLD))
    k2 = ease_out((t - 1.5) / 0.35)
    if k2 > 0:
        p.text(W / 2, 1565, "Weißt du, welche?", F_BLACK, 60, mix(BLACK, WHITE, k2))


def draw_end(c, p, g, t):
    a = t - (DUR - END)
    p.text(W / 2, 170, "Auflösung", F_BLACK, 80, WHITE)
    for k, ch in enumerate(CHATS):
        q = ease_back((a - 0.2 - k * 0.18) / 0.3)
        if q <= 0:
            continue
        y = 300 + k * 116
        col = GREEN if ch["legal"] else RED
        p.rect(90, y, 990, y + 98, fill=(20, 14, 32), outline=col, width=4, r=26)
        p.text(130, y + 27, f"{k + 1}  {ch['short']}", F_BODY, 40, WHITE, anchor="lt")
        p.text(950, y + 25, "LEGAL" if ch["legal"] else "ILLEGAL", F_HEAD, 40, col, anchor="rt")
    if a > 1.2:
        k = ease_back((a - 1.2) / 0.4)
        p.rect(90, 790, 990, 990, fill=(20, 14, 32), outline=GOLD, width=5, r=36)
        p.text(W / 2, 815, "Wie viele hattest du richtig?", F_BLACK, 54, WHITE)
        p.text(W / 2, 895, "Schreib's in die Kommentare! ↓", F_BLACK, 50, GOLD)
        if g is not None:
            g.rect(90, 790, 990, 990, fill=(90, 65, 10))
    if a > 1.9:
        k = ease_out((a - 1.9) / 0.4)
        p.text(W / 2, 1035, "Schick das deinem Kollegen.", F_BLACK, 52, mix(BLACK, WHITE, k))
    q = ease_back((a - 2.5) / 0.4)
    if q > 0:
        s = "Die anderen Videos folgen."
        tw = p.tw(s, F_HEAD_B, 42)
        yy = 1130 + (1 - q) * 60
        p.rect(W / 2 - tw / 2 - 40, yy, W / 2 + tw / 2 + 40, yy + 90, fill=GOLD, r=45)
        p.text(W / 2, yy + 20, s, F_HEAD_B, 42, BLACK)
    if a > 2.8:
        p.text(W / 2, 1265, "Keine Rechtsberatung · Stand 12/2026", F_BODY_M, 26, (150, 140, 175))


def frame(n):
    t = n / FPS
    canvas = m.bg_image().copy()
    glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    p, g = Pen(canvas), Pen(glow, 0.5)
    m.draw_dust(p, t)
    if t < HOOK:
        draw_hook(canvas, p, g, t)
    elif t < DUR - END:
        draw_segment(canvas, p, g, t, int((t - HOOK) // SEG))
    else:
        draw_end(canvas, p, g, t)
    img = canvas.reduce(S).convert("RGB")
    glow = glow.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
    img = ImageChops.screen(img, glow)
    for b in [HOOK + k * SEG for k in range(len(CHATS) + 1)]:
        d = abs(t - b)
        if d < 0.15:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 1 - d / 0.15)
    for k in range(len(CHATS)):
        a = t - (HOOK + k * SEG + T_V)
        if 0 <= a < 0.35:
            amp = 20 * (1 - a / 0.35)
            moved = Image.new("RGB", (W, H), (0, 0, 0))
            moved.paste(img, (int(amp * math.sin(a * 90)), int(amp * math.cos(a * 75))))
            img = moved
        if 0 <= a < 0.08:
            img = Image.blend(img, Image.new("RGB", (W, H), WHITE), 0.6 * (1 - a / 0.08))
    return img.tobytes()


SR = 44100


def build_sfx(path):
    n = int(DUR * SR) + SR
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(5)

    def add(sig, at, gain=1.0):
        i = int(at * SR)
        out[i:i + len(sig)] += gain * sig[: n - i]

    def tt(d):
        return np.arange(int(SR * d)) / SR

    def ping():
        x = tt(0.35)
        return 0.35 * (np.sin(2 * np.pi * 1567 * x) * np.exp(-x * 14) + 0.6 * np.sin(2 * np.pi * 2093 * x) * np.exp(-x * 18))

    def buzz():
        x = tt(0.5)
        return 0.4 * np.sign(np.sin(2 * np.pi * 150 * x)) * (np.sin(2 * np.pi * 8 * x) > 0) * np.exp(-x * 2)

    def thud():
        x = tt(0.5)
        return 0.9 * np.sin(2 * np.pi * (75 - 30 * x) * x) * np.exp(-x * 9) + 0.25 * rng.normal(0, 1, len(x)) * np.exp(-x * 50)

    def tick():
        x = tt(0.07)
        return 0.3 * np.sin(2 * np.pi * 1900 * x) * np.exp(-x * 60)

    def chime():
        x = tt(1.2)
        return sum(a * np.sin(2 * np.pi * f * x) for f, a in ((1318.5, 0.25), (1975.5, 0.14))) * np.exp(-x * 3)

    def whoosh():
        x = tt(0.45)
        return 0.35 * np.convolve(rng.normal(0, 1, len(x)), np.ones(30) / 30, mode="same") * np.sin(np.pi * x / 0.45) ** 2

    alarm = np.concatenate([0.45 * np.sign(np.sin(2 * np.pi * f * tt(0.18))) * np.exp(-tt(0.18) * 6) for f in (880, 660, 880)])
    add(alarm, 0.0)
    add(buzz(), 0.05)
    add(ping(), 0.9)
    for k, ch in enumerate(CHATS):
        st = HOOK + k * SEG
        add(whoosh(), st - 0.2)
        for j in range(len(ch["msgs"])):
            add(ping(), st + T_MSG + j * 0.9)
        for j in range(4):
            add(tick(), st + T_Q + 0.2 + j * 0.4)
        add(thud(), st + T_V)
        if ch["legal"]:
            add(chime(), st + T_V + 0.2)
    add(whoosh(), DUR - END - 0.2)
    add(chime(), DUR - END + 2.0)
    out = np.clip(out / max(1e-6, np.abs(out).max()) * 0.8, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        out = BUILD / "stills"
        out.mkdir(exist_ok=True)
        for s_ in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s_) * FPS))).save(out / f"t{float(s_):05.1f}.png")
        print("stills ->", out)
        return
    sfx = BUILD / "sfx.wav"
    build_sfx(sfx)
    total = int(DUR * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", str(sfx),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(OUT)], stdin=subprocess.PIPE)
    with Pool() as pool:
        for buf in pool.imap(frame, range(total), chunksize=4):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()
    print("wrote", OUT, round(DUR, 1), "s")


if __name__ == "__main__":
    main()
