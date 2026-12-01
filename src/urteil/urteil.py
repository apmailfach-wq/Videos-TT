"""„URTEIL MAL.“ – Wer wird bestraft? (Christmas edition, ≈ 42 s)

Guessing-game format: two white stick figures (A top, B bottom) do almost the
same thing with one small difference. Freeze + countdown „Wer wird bestraft?
A · B · BEIDE?“ (viewers comment their guess), gavel slam with comic burst,
the guilty one turns red and gets the fine as a till receipt, the innocent one
turns gold. End card: „Wie viele hattest du richtig?“ – comment your score.

Combines: Mentality split screen + Full-Price receipt + Huss-style punch.

    python3 urteil.py                 # -> ../../urteil-mal-weihnachten.mp4
    python3 urteil.py preview 1 6 9 12
"""
import math
import os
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
from mentality import (Pen, font, clamp01, ease_out, ease_io, ease_back, mix, stick, pose_stand, pose_walk,  # noqa: E402
                       pose_cheer, pose_point, pose_sad, blend_pose, rocket, burst, car, sign, ground, bubble,
                       lerp, ease_in, draw_dust)

ROOT = HERE.parents[1]
OUT = ROOT / "urteil-mal-weihnachten.mp4"
BUILD = ROOT / "build" / "urteil"
W, H, FPS, S = 1080, 1920, 30, 2

F_HEAD, F_HEAD_B, F_HAND = m.F_HEAD, m.F_HEAD_B, m.F_HAND
F_BODY, F_BODY_M, F_BLACK, F_MONO = m.F_BODY, m.F_BODY_M, m.F_BLACK, m.F_MONO
BLACK, WHITE, ENV, GREY_D = m.BLACK, m.WHITE, m.ENV, m.GREY_D
GOLD, GOLD_L, RED = m.GOLD, m.GOLD_L, m.RED
FIG = (236, 236, 242)
GUILTY = (205, 92, 98)
INK = (24, 24, 28)
PAPER = (250, 248, 242)

HOOK, CASE, END = 2.8, 11.5, 5.0
ACT_END, Q_END = 4.6, 7.4          # action -> question/countdown -> verdict
GA, GB = 830, 1470
PZ = 1.12


# ====================================================================== new props
def church(p, g, x, y, col, t):
    p.rect(x - 120, y - 230, x + 120, y, fill=BLACK, outline=col, width=6)
    p.poly([(x - 140, y - 225), (x, y - 320), (x + 140, y - 225)], fill=BLACK)
    p.line([(x - 140, y - 225), (x, y - 320), (x + 140, y - 225)], col, 6)
    p.rect(x + 40, y - 420, x + 110, y - 230, fill=BLACK, outline=col, width=6)
    p.poly([(x + 30, y - 415), (x + 75, y - 500), (x + 120, y - 415)], fill=BLACK)
    p.line([(x + 30, y - 415), (x + 75, y - 500), (x + 120, y - 415)], col, 6)
    p.line([(x + 75, y - 500), (x + 75, y - 545)], col, 6)
    p.line([(x + 58, y - 528), (x + 92, y - 528)], col, 6)
    for wx in (-70, 0):
        p.rect(x + wx - 18, y - 180, x + wx + 18, y - 110, fill=(70, 55, 25), outline=col, width=4, r=18)
        if g is not None:
            g.ell(x + wx, y - 145, 40, fill=(70, 50, 10))
    p.rect(x - 30, y - 80, x + 30, y, outline=col, width=5, r=24)


def field(p, y, col):
    for k in range(18):
        gx = 120 + k * 50 + 15 * math.sin(k * 2.3)
        p.line([(gx, y), (gx - 6, y - 18)], col, 3)
        p.line([(gx, y), (gx + 6, y - 22)], col, 3)
    for k in range(10):
        p.ell(700 + k * 30, y - 240 + 6 * math.sin(k), 3, fill=(90, 90, 110))


def bicycle(p, x, y, col):
    r = 42
    p.ell(x - 70, y - r, r, outline=col, width=6)
    p.ell(x + 70, y - r, r, outline=col, width=6)
    p.line([(x - 70, y - r), (x - 10, y - r), (x - 30, y - 110), (x - 70, y - r)], col, 6)
    p.line([(x - 10, y - r), (x + 50, y - 110), (x + 70, y - r)], col, 6)
    p.line([(x - 30, y - 110), (x + 50, y - 110)], col, 6)
    p.line([(x - 45, y - 125), (x - 15, y - 125)], col, 7)
    p.line([(x + 50, y - 110), (x + 44, y - 140), (x + 70, y - 145)], col, 6)


def fir(p, g, x, y, col, ang=0.0, s=1.0):
    ca, sa = math.cos(ang), math.sin(ang)

    def R(dx, dy):
        return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    p.line([R(0, 0), R(0, -30 * s)], col, 8)
    for i, (w, h0) in enumerate([(90, 30), (72, 95), (54, 155), (34, 210)]):
        pts = [R(-w * s, -h0 * s), R(0, -(h0 + 95) * s), R(w * s, -h0 * s)]
        p.poly(pts, fill=BLACK)
        p.line(pts + [pts[0]], col, 6)


def saw(p, x, y, col, t):
    off = 12 * math.sin(t * 22)
    p.line([(x - 60 + off, y), (x + 40 + off, y)], col, 6)
    for k in range(6):
        sx = x - 55 + off + k * 16
        p.line([(sx, y), (sx + 8, y + 10), (sx + 16, y)], col, 3)
    p.rect(x + 40 + off, y - 12, x + 70 + off, y + 12, outline=col, width=5, r=6)


def branches(p, x, y, col):
    for k in range(3):
        a = -0.5 + k * 0.5
        p.line([(x, y), (x + 70 * math.sin(a), y - 70 * math.cos(a))], col, 5)
        for j in range(4):
            bx = x + (20 + j * 14) * math.sin(a)
            by = y - (20 + j * 14) * math.cos(a)
            p.line([(bx, by), (bx - 12, by - 6)], col, 3)
            p.line([(bx, by), (bx + 12, by - 6)], col, 3)


def clock_tag(p, x, y, txt, col):
    p.rect(x - 95, y - 40, x + 95, y + 22, fill=BLACK, outline=col, width=5, r=10)
    p.text(x, y - 32, txt, F_MONO, 36, col)


# ====================================================================== cases
# fn(p, g, y, u, col, who, verdict) – who: "A"/"B"; verdict: None | "guilty" | "free"
def c_rakete(p, g, y, u, col, who, verdict):
    if who == "A":
        church(p, g, 800, y, ENV, u)
    else:
        field(p, y, ENV)
    p.rect(530, y - 70, 570, y, outline=ENV, width=5, r=8)
    j = stick(p, g, 360, y, pose_point(1.1) if u < 2.2 else pose_cheer(u) if verdict != "guilty" else pose_sad(),
              col, verdict == "free")
    ry = y - 110 - 270 * ease_in((u - 2.2) / 0.9)
    if u < 3.1:
        rocket(p, g, 550, ry, 0.0, col if verdict is None else FIG, flame=u > 1.7)
    burst(p, g, 550, y - 390, u - 3.1, (255, 214, 120), r=140, n=28)


def c_heimweg(p, g, y, u, col, who, verdict):
    k = ease_io(u / ACT_END)
    x = 200 + 520 * k
    if who == "A":
        car(p, g, x, y, col, head=True, lights=True)
        p.text(x, y - 210, "0,4 ‰", F_MONO, 40, col)
    else:
        bicycle(p, x, y, col)
        pose = pose_stand()
        pose.update(lean=0.35, hl=1.0 + 0.5 * math.sin(u * 8), kl=-1.4, hr=1.0 - 0.5 * math.sin(u * 8), kr=-1.4,
                    sl=1.35, el=0.1, sr=1.35, er=0.1)
        stick(p, g, x - 20, y - 62, pose, col, verdict == "free", s=0.9)
        wob = 6 * math.sin(u * 5)
        p.text(x + wob, y - 290, "1,7 ‰", F_MONO, 40, col)


def c_baum(p, g, y, u, col, who, verdict):
    for k, tx in enumerate((120, 260, 880, 990)):
        fir(p, None, tx, y, (60, 62, 74), s=0.9 + 0.15 * (k % 2))
    sign(p, 420, y, "STADTWALD", ENV, h=200, size=22)
    if who == "A":
        # a few branches
        if u < 1.6:
            fig, _ = m.fig_walk(p, g, y, u, 0.2, 1.6, 300, 600, col, verdict == "free")
        else:
            pose = pose_point(0.9 if u < 3.0 else 0.4)
            j = stick(p, g, 600, y, pose if verdict != "free" else pose_cheer(u), col, verdict == "free")
            if u > 2.4:
                branches(p, j["hand_r"][0] + 10, j["hand_r"][1], col)
        fir(p, g, 720, y, ENV, s=1.3)
        p.text(330, y - 340, "„Nur ein paar Zweige.“", F_HAND, 38, col)
    else:
        fall = ease_in((u - 3.0) / 0.9) * 1.45 if u > 3.0 else 0.0
        fir(p, g, 720, y, ENV if u < 3.0 else col, ang=fall, s=1.3)
        if u < 1.2:
            m.fig_walk(p, g, y, u, 0.2, 1.2, 300, 560, col, verdict == "free")
        else:
            pose = pose_stand()
            pose.update(lean=0.5, hl=0.5, kl=-1.0, hr=-0.1, kr=-0.5, sr=1.5, er=0.0, sl=1.4, el=0.1)
            j = stick(p, g, 560, y, pose if verdict != "guilty" else pose_sad(), col, False)
            if u < 3.0:
                saw(p, 670, y - 40, col, u)
        p.text(330, y - 340, "„Die nehm ich ganz.“", F_HAND, 38, col)


CASES = [
    {"title": "DIE RAKETE", "sub": "31.12. · 23:59 Uhr", "fn": c_rakete, "guilty": "A",
     "cap": ("A: neben der Kirche", "B: auf dem freien Feld"),
     "receipt": ["BUSSGELD", "Feuerwerk direkt", "neben Kirche", "§ 23 Abs. 1 1. SprengV"],
     "free": "Freies Feld: erlaubt",
     "why": "Auch an Silvester verboten: nahe Kirchen, Kliniken, Kinder- & Altersheimen, Fachwerkhäusern."},
    {"title": "DER HEIMWEG", "sub": "nach dem Weihnachtsmarkt", "fn": c_heimweg, "guilty": "B", "rleft": True,
     "cap": ("A: Auto mit 0,4 ‰", "B: Fahrrad mit 1,7 ‰"),
     "receipt": ["STRAFTAT", "§ 316 StGB", "ab 1,6 ‰ auch", "auf dem Rad + MPU"],
     "free": "Kein Bußgeld*",
     "why": "*unter 0,5 ‰, ohne Ausfallerscheinungen, nicht in Probezeit / ab 21. Trotzdem: lass es."},
    {"title": "DER WEIHNACHTSBAUM", "sub": "im Stadtwald", "fn": c_baum, "guilty": "B",
     "cap": ("A: ein paar Zweige", "B: die ganze Tanne"),
     "receipt": ["DIEBSTAHL", "§ 242 StGB", "Baum aus", "fremdem Wald"],
     "free": "Zweige: erlaubt",
     "why": "Kleine Menge für den Eigenbedarf ist ok (§ 39 BNatSchG) – nicht in Schutzgebieten."},
]
DUR = HOOK + CASE * len(CASES) + END


# ====================================================================== overlays
@lru_cache(maxsize=None)
def receipt_img(lines):
    rw, rh = 360, 300
    im = Image.new("RGBA", (rw * S, (rh + 20) * S), (0, 0, 0, 0))
    rp = Pen(im)
    pts = [(0, 0), (rw, 0), (rw, rh)]
    for x in range(rw, -1, -24):
        pts.append((x, rh + (12 if (x // 24) % 2 else 0)))
    pts.append((0, rh))
    rp.poly(pts, fill=PAPER)
    rp.text(rw / 2, 16, "*** RECHNUNG ***", F_MONO, 20, (130, 130, 136))
    rp.text(rw / 2, 52, lines[0], F_HEAD, 38, RED)
    for i, l in enumerate(lines[1:]):
        rp.text(rw / 2, 118 + i * 36, l, F_MONO, 24, INK)
    rp.text(rw / 2, rh - 38, "Frohe Weihnachten!", F_MONO, 18, (130, 130, 136))
    return im


def gavel(p, g, cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)

    def R(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
    # handle
    hp = [R(-12, 0), R(12, 0), R(12, 260), R(-12, 260)]
    p.poly(hp, fill=(150, 100, 60))
    head = [R(-90, -45), R(90, -45), R(90, 45), R(-90, 45)]
    p.poly(head, fill=(120, 76, 44))
    for bx in (-90, 90):
        band = [R(bx - 10 if bx > 0 else bx, -48), R(bx + 10 if bx < 0 else bx, -48), R(bx + 10 if bx < 0 else bx, 48),
                R(bx - 10 if bx > 0 else bx, 48)]
        p.poly(band, fill=GOLD)


def star(p, cx, cy, q, rot, r_out, r_in, col):
    n = 14
    pts = [(cx + (r_out if k % 2 == 0 else r_in) * q * math.cos(rot + k * math.pi / n),
            cy + (r_out if k % 2 == 0 else r_in) * q * math.sin(rot + k * math.pi / n)) for k in range(2 * n)]
    p.poly(pts, fill=col)


def draw_question(c, p, g, u):
    """Dim panels + countdown between ACT_END and Q_END."""
    a = u - ACT_END
    dim = Image.new("RGBA", c.size, (0, 0, 0, int(150 * clamp01(a / 0.3))))
    c.alpha_composite(dim)
    q = ease_back(a / 0.35)
    p.rect(110, 760 - 30 * q, 970, 1050 + 30 * q, fill=(14, 14, 18), outline=WHITE, width=4, r=36)
    p.text(W / 2, 790, "Wer wird bestraft?", F_BLACK, 66, WHITE)
    opts = [("A", FIG), ("B", FIG), ("BEIDE?", GOLD)]
    xs = [330, 540, 770]
    for (s, col), x in zip(opts, xs):
        p.text(x, 885, s, F_HEAD, 58, col)
    p.text(W / 2, 985, "Tipp in die Kommentare 👇".replace("👇", "↓"), F_BODY, 34, (190, 190, 200))
    # countdown ring
    rem = Q_END - ACT_END - 0.4
    left = 3 - int(clamp01((a - 0.3) / rem) * 3 - 1e-6)
    frac = ((a - 0.3) / (rem / 3)) % 1.0 if a > 0.3 else 0
    cx, cy = 540, 1210
    p.ell(cx, cy, 78, fill=(14, 14, 18), outline=GREY_D, width=8)
    p.arc([cx - 78, cy - 78, cx + 78, cy + 78], -90, -90 + 360 * (1 - frac), GOLD, 10)
    if a > 0.3:
        p.text(cx, cy - 46, str(max(1, left)), F_HEAD, 80, WHITE)


def draw_case(c, p, g, t, i):
    cs = CASES[i]
    u = t - (HOOK + i * CASE)
    m._T[0] = t
    verdict_t = u - Q_END
    p.text(W / 2, 150, f"URTEIL MAL. · FALL {i + 1}/{len(CASES)}", F_MONO, 26, GREY_D)
    p.text(W / 2, 196, cs["title"], F_HEAD, 58 if len(cs["title"]) < 15 else 48, mix(BLACK, WHITE, ease_out(u / 0.4)))
    p.text(W / 2, 272, cs["sub"], F_BODY_M, 32, mix(BLACK, (170, 170, 180), ease_out((u - 0.2) / 0.4)))
    for y, who in ((GA, "A"), (GB, "B")):
        if verdict_t >= 0:
            verdict = "guilty" if (cs["guilty"] == who or cs["guilty"] == "AB") else "free"
        else:
            verdict = None
        col = FIG if verdict is None else (GUILTY if verdict == "guilty" else GOLD)
        if verdict == "guilty" and g is not None:
            g.rect(0, y - 470, W, y, fill=(40, 4, 6))
        pz = p.zoomed(PZ, 540 * (1 - PZ), y * (1 - PZ))
        gz = g.zoomed(PZ, 540 * (1 - PZ), y * (1 - PZ))
        uu = min(u, ACT_END + 0.0) if ACT_END <= u < Q_END else u
        cs["fn"](pz, gz, y, uu, col, who, verdict)
        # big A / B badge
        bc = col if verdict else WHITE
        p.ell(90, y - 420, 46, fill=BLACK, outline=bc, width=6)
        p.text(90, y - 450, who, F_HEAD, 50, bc)
        cap = cs["cap"][0 if who == "A" else 1]
        p.text(W / 2, y + 22, cap, F_BODY, 40, mix(BLACK, col, ease_out((u - 0.3) / 0.4)))
    if ACT_END <= u < Q_END:
        draw_question(c, p, g, u)
    if verdict_t >= 0:
        # verdict overlays
        for y, who in ((GA, "A"), (GB, "B")):
            guilty = cs["guilty"] == who
            if guilty:
                im = receipt_img(tuple(cs["receipt"]))
                k = ease_out((verdict_t - 0.35) / 0.5)
                if k > 0:
                    im2 = im.rotate(-5, resample=Image.BICUBIC, expand=True)
                    if cs.get("rleft"):
                        x0 = 150 - (1 - k) * 600
                    else:
                        x0 = 1000 - im2.width / S + (1 - k) * 500
                    c.alpha_composite(im2, (int(x0 * S), int((y - 420) * S)))
            else:
                a = verdict_t - 0.7
                if a > 0:
                    q = ease_back(a / 0.35)
                    s = "FREISPRUCH ✓".replace("✓", "")
                    tw = p.tw(cs["free"], F_HEAD_B, 36)
                    yy = y - 330
                    p.rect(W - 60 - tw - 60, yy, W - 60, yy + 70, fill=(22, 16, 4), outline=GOLD, width=5, r=35)
                    p.text(W - 60 - (tw + 60) / 2, yy + 14 + (1 - q) * 14, cs["free"], F_HEAD_B, 36, GOLD)
                    if g is not None:
                        g.rect(W - 60 - tw - 60, yy, W - 60, yy + 70, fill=(110, 80, 15))
        # explanation line
        e = ease_out((verdict_t - 1.2) / 0.5)
        if e > 0:
            p.rect(60, 905, 1020, 1012, fill=(14, 14, 18), r=22)
            words = cs["why"]
            # wrap to 2 lines
            parts, line = [], ""
            for w_ in words.split():
                if p.tw(line + " " + w_, F_BODY_M, 30) > 900:
                    parts.append(line.strip())
                    line = w_
                else:
                    line += " " + w_
            parts.append(line.strip())
            for k_, l_ in enumerate(parts[:2]):
                p.text(W / 2, 918 + k_ * 42, l_, F_BODY_M, 30, mix(BLACK, WHITE, e))
        else:
            p.text(W / 2, 935, "URTEIL:", F_HEAD, 44, WHITE)
        # gavel slam + burst
        if verdict_t < 0.9:
            q = ease_back(verdict_t / 0.16, 2.2)
            lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
            lp = Pen(lay)
            star(lp, 540, 930, q, verdict_t * 0.6, 330, 220, RED + (255,))
            star(lp, 540, 930, q, verdict_t * 0.6, 285, 190, GOLD + (255,))
            if q > 0.3:
                lp.text(540, 930 - 70 * q, "URTEIL!", F_HEAD, 110 * q, RED + (255,), stroke=7 * q, sfill=WHITE + (255,))
            ang = -0.9 + 0.9 * ease_out(verdict_t / 0.12)
            gavel(lp, None, 760, 700, ang)
            fade = 1 - clamp01((verdict_t - 0.7) / 0.2)
            if fade < 1:
                lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fade)))
            c.alpha_composite(lay)
    else:
        if u < ACT_END:
            p.text(W / 2, 935, "Nur einer? Oder beide?", F_BODY, 38, (170, 170, 180))


def draw_hook(c, p, g, t):
    p.text(W / 2, 150, "URTEIL MAL. · WEIHNACHTS-EDITION", F_MONO, 26, GREY_D)
    p.text(W / 2, 520, "Nur einer wird", F_BLACK, 86, WHITE)
    p.text(W / 2, 625, "bestraft.", F_BLACK, 86, WHITE)
    k = ease_out((t - 0.8) / 0.4)
    p.text(W / 2, 760, "Erkennst du, wer?", F_BLACK, 74, mix(BLACK, GOLD, k))
    if g is not None and k > 0:
        g.rect(180, 770, 900, 850, fill=tuple(int(v * 0.35 * k) for v in GOLD))
    a = t - 1.5
    ang = -0.9 + 0.9 * ease_out(a / 0.14) if a > 0 else -0.9
    gavel(p, g, 600, 1080, ang)
    p.rect(380, 1310, 720, 1360, fill=(120, 76, 44), r=10)
    if a > 0:
        burst(p, g, 540, 1320, a * 1.5, GOLD, r=170, n=26)
    p.text(W / 2, 1450, "3 Fälle · zähl mit", F_BODY, 40, (170, 170, 180))


def draw_end(c, p, g, t):
    a = t - (DUR - END)
    p.text(W / 2, 330, "Wie viele hattest", F_BLACK, 72, WHITE)
    p.text(W / 2, 420, "du richtig?", F_BLACK, 72, WHITE)
    rows = [("A · B · B", "Lösung", GOLD), ("3/3", "Richter", GOLD), ("2/3", "Anwalt", WHITE),
            ("1/3", "Schöffe", (190, 190, 200)), ("0/3", "Angeklagter", GUILTY)]
    for k, (l, r_, col) in enumerate(rows):
        q = ease_back((a - 0.3 - k * 0.18) / 0.3)
        if q <= 0:
            continue
        y = 560 + k * 120
        p.rect(170, y, 910, y + 96, fill=(16, 16, 20), outline=col, width=4, r=24)
        p.text(300, y + 22, l, F_HEAD, 42, col)
        p.text(690, y + 24, r_, F_HEAD_B, 40, col)
    if a > 1.6:
        k = ease_out((a - 1.6) / 0.4)
        p.text(W / 2, 1200, "Schreib deine Punktzahl", F_BODY, 46, mix(BLACK, WHITE, k))
        p.text(W / 2, 1258, "in die Kommentare.", F_BODY, 46, mix(BLACK, WHITE, k))
    q = ease_back((a - 2.2) / 0.4)
    if q > 0:
        s = "Folgen für Teil 2"
        tw = p.tw(s, F_HEAD_B, 40)
        yy = 1350 + (1 - q) * 60
        p.rect(W / 2 - tw / 2 - 34, yy, W / 2 + tw / 2 + 34, yy + 82, fill=GOLD, r=41)
        p.text(W / 2, yy + 19, s, F_HEAD_B, 40, BLACK)
    p.text(W / 2, 1470, "Keine Rechtsberatung · Stand 12/2026", F_BODY_M, 24, GREY_D)


def frame(n):
    t = n / FPS
    canvas = Image.new("RGBA", (W * S, H * S), BLACK + (255,))
    glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    p, g = Pen(canvas), Pen(glow, 0.5)
    draw_dust(p, t)
    ci = int((t - HOOK) // CASE) if t >= HOOK else -1
    if t < HOOK:
        draw_hook(canvas, p, g, t)
    elif t < DUR - END:
        draw_case(canvas, p, g, t, ci)
    else:
        draw_end(canvas, p, g, t)
    img = canvas.reduce(S).convert("RGB")
    glow = glow.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR)
    img = ImageChops.screen(img, glow)
    for b in [HOOK + k * CASE for k in range(len(CASES) + 1)]:
        d = abs(t - b)
        if d < 0.18:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 1 - d / 0.18)
    hits = [1.5] + [HOOK + k * CASE + Q_END for k in range(len(CASES))]
    for h in hits:
        a = t - h
        if 0 <= a < 0.1:
            img = Image.blend(img, Image.new("RGB", (W, H), WHITE), 0.8 * (1 - a / 0.1))
        if 0 <= a < 0.4:
            amp = 22 * (1 - a / 0.4)
            moved = Image.new("RGB", (W, H), BLACK)
            moved.paste(img, (int(amp * math.sin(a * 90)), int(amp * math.cos(a * 75))))
            img = moved
    return img.tobytes()


SR = 44100


def build_sfx(path):
    n = int(DUR * SR) + SR
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(2)

    def add(sig, at, gain=1.0):
        i = int(at * SR)
        out[i:i + len(sig)] += gain * sig[: n - i]

    def tt(d):
        return np.arange(int(SR * d)) / SR

    def gavel_hit():
        x = tt(0.6)
        knock = np.sin(2 * np.pi * 180 * x) * np.exp(-x * 25) + 0.6 * np.sin(2 * np.pi * 95 * x) * np.exp(-x * 9)
        return 0.9 * knock + 0.25 * rng.normal(0, 1, len(x)) * np.exp(-x * 60)

    def tick():
        x = tt(0.08)
        return 0.35 * np.sin(2 * np.pi * 1800 * x) * np.exp(-x * 60)

    def ching():
        x = tt(0.8)
        return 0.25 * (np.sin(2 * np.pi * 2093 * x) + 0.6 * np.sin(2 * np.pi * 3136 * x)) * np.exp(-x * 6)

    def chime():
        x = tt(1.3)
        return sum(a * np.sin(2 * np.pi * f * x) for f, a in ((1318.5, 0.22), (1975.5, 0.12))) * np.exp(-x * 3)

    def whoosh():
        x = tt(0.5)
        nz = np.convolve(rng.normal(0, 1, len(x)), np.ones(30) / 30, mode="same")
        return 0.4 * nz * np.sin(np.pi * x / 0.5) ** 2

    add(gavel_hit(), 1.5)
    for k in range(len(CASES)):
        st = HOOK + k * CASE
        add(whoosh(), st - 0.25)
        q0 = st + ACT_END + 0.3
        for j in range(3):
            add(tick(), q0 + j * (Q_END - ACT_END - 0.4) / 3)
        add(gavel_hit(), st + Q_END)
        add(ching(), st + Q_END + 0.4)
        add(chime(), st + Q_END + 0.75, 0.8)
    add(whoosh(), DUR - END - 0.3)
    for k in range(5):
        add(tick(), DUR - END + 0.3 + k * 0.18, 0.8)
    add(chime(), DUR - END + 2.2)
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
        for s in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(out / f"t{float(s):05.1f}.png")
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
        for i, buf in enumerate(pool.imap(frame, range(total), chunksize=4)):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()
    print("wrote", OUT, round(DUR, 1), "s")


if __name__ == "__main__":
    main()
