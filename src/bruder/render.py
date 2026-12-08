"""Folge 1 'Deckst du ihn ein letztes Mal?' – 2D-Cartoon-Moraldilemma, komplett per Code gerendert.

python3 tts.py                      # Voiceover (edge-tts) -> build/bruder/
python3 render.py                   # -> ../../bruder-folge1.mp4
python3 render.py preview 1 5 12    # Standbilder -> build/bruder/stills/
"""
import json, math, os, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from script import SCENES  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "bruder"
FONTS = ROOT / "fonts"
W, H, FPS = 1080, 1920, 30
P = 1.25                       # plates are drawn 25 % larger than the frame (room for camera moves)
PW, PH = int(W * P), int(H * P)
SS = 2                         # supersampling for static layers
SR = 48000
TEMPO = 1.07                   # voice speed-up after pause compression
GAP = 0.30                     # longest pause kept inside a scene (s)
HOLD = {"crash": 0.15, "look": 0.45, "question": 2.8}

F_BLACK = str(FONTS / "Unbounded_900Black.ttf")
F_BOLD = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

INK = (24, 20, 30)
SKIN = (252, 218, 188)
SKIN_D = (226, 176, 146)
WHITE = (252, 252, 250)
TEAR = (120, 200, 255)
YEL = (255, 214, 0)


@lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size)


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_back(x, s=1.7):
    x = clamp01(x) - 1
    return 1 + x * x * ((s + 1) * x + s)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))


# ====================================================================== audio prep / timeline
def decode(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1",
                                   "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).copy()


def prep_audio():
    tim = json.loads((BUILD / "timings.json").read_text())
    pieces, scenes, t0 = [], [], 0.0
    for sc, s in zip(SCENES, tim):
        a, words = decode(s["audio"]), s["words"]
        keep, cur = [], max(0.0, words[0]["start"] - 0.06)
        for wa, wb in zip(words, words[1:]):
            if wb["start"] - wa["end"] > GAP:
                keep.append((cur, wa["end"] + GAP * 0.55))
                cur = wb["start"] - GAP * 0.45
        keep.append((cur, min(words[-1]["end"] + 0.32, len(a) / SR)))

        def remap(t):
            acc = 0.0
            for s0, s1 in keep:
                if t < s0:
                    return acc
                if t <= s1:
                    return acc + t - s0
                acc += s1 - s0
            return acc

        segs = []
        for s0, s1 in keep:
            seg = a[int(s0 * SR):int(s1 * SR)].copy()
            f = min(len(seg) // 2, int(0.006 * SR))
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
            segs.append(seg)
        clip = np.concatenate(segs + [np.zeros(int(HOLD.get(sc["key"], 0) * TEMPO * SR), np.float32)])
        pieces.append(clip)
        dur = len(clip) / SR / TEMPO
        ws = [{"text": w["text"], "start": remap(w["start"]) / TEMPO, "end": remap(w["end"]) / TEMPO}
              for w in words]
        scenes.append({"key": sc["key"], "title": sc["title"], "start": t0, "dur": dur, "words": ws})
        t0 += dur
    raw = BUILD / "voice_raw.wav"
    write_wav(raw, np.concatenate(pieces))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                    f"atempo={TEMPO},loudnorm=I=-16:TP=-2:LRA=9", "-ar", str(SR), "-ac", "1",
                    str(BUILD / "voice.wav")], check=True)
    (BUILD / "timeline.json").write_text(json.dumps(scenes, ensure_ascii=False, indent=1))
    return scenes


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32000).astype(np.int16).tobytes())


TL = []
TOTAL = 0.0


def init():
    global TL, TOTAL
    TL = json.loads((BUILD / "timeline.json").read_text())
    TOTAL = TL[-1]["start"] + TL[-1]["dur"]


def norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def wt(sc, word, occ=0, end=False):
    """Scene-relative start (or end) time of a word."""
    n = 0
    for w in sc["words"]:
        if norm(w["text"]) == norm(word):
            if n == occ:
                return w["end"] if end else w["start"]
            n += 1
    raise KeyError(word)


# ====================================================================== drawing helpers
class Pen:
    """Draw in abstract units: point (x, y) -> (ox + x*k, oy + y*k)."""

    def __init__(self, im, k=1.0, ox=0.0, oy=0.0):
        self.im, self.d, self.k, self.ox, self.oy = im, ImageDraw.Draw(im), k, ox, oy

    def p(self, x, y):
        return (self.ox + x * self.k, self.oy + y * self.k)

    def W(self, w):
        return max(1, int(round(w * self.k)))

    def ell(self, cx, cy, rx, ry, fill=None, ol=INK, w=0.0):
        x, y = self.p(cx, cy)
        box = [x - rx * self.k, y - ry * self.k, x + rx * self.k, y + ry * self.k]
        if w and ol:
            self.d.ellipse(box, fill=fill, outline=ol, width=self.W(w))
        else:
            self.d.ellipse(box, fill=fill)

    def poly(self, pts, fill=None, ol=INK, w=0.0):
        q = [self.p(x, y) for x, y in pts]
        if fill:
            self.d.polygon(q, fill=fill)
        if w and ol:
            self.d.line(q + q[:2], fill=ol, width=self.W(w), joint="curve")
            r = self.W(w) / 2
            for x, y in q:
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=ol)

    def line(self, pts, col=INK, w=0.05, caps=True):
        q = [self.p(x, y) for x, y in pts]
        self.d.line(q, fill=col, width=self.W(w), joint="curve")
        if caps:
            r = self.W(w) / 2
            for x, y in (q[0], q[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def stroke(self, pts, col, w, ow):
        """Thick limb with outline."""
        self.line(pts, INK, w + 2 * ow)
        self.line(pts, col, w)

    def rect(self, x0, y0, x1, y1, fill=None, ol=INK, w=0.0, r=0.0):
        a, b = self.p(x0, y0), self.p(x1, y1)
        self.d.rounded_rectangle([a, b], radius=r * self.k, fill=fill,
                                 outline=ol if w else None, width=self.W(w) if w else 0)

    def arc(self, cx, cy, rx, ry, a0, a1, col=INK, w=0.05):
        x, y = self.p(cx, cy)
        self.d.arc([x - rx * self.k, y - ry * self.k, x + rx * self.k, y + ry * self.k], a0, a1, fill=col,
                   width=self.W(w))

    def text(self, x, y, s, f, fill, anchor="mm", **kw):
        self.d.text(self.p(x, y), s, font=f, fill=fill, anchor=anchor, **kw)


def arc_pts(cx, cy, r, a0, a1, n, rf=None):
    out = []
    for i in range(n):
        a = math.radians(lerp(a0, a1, i / (n - 1)))
        rr = r * (rf(i) if rf else 1)
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return out


def vgrad(w, h, top, bot, power=1.0):
    t = np.linspace(0, 1, h)[:, None] ** power
    arr = (np.array(top)[None, None, :] * (1 - t[..., None]) + np.array(bot)[None, None, :] * t[..., None])
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def radial(w, h, cx, cy, r, col, alpha=1.0, power=2.0):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** power * alpha
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., :3] = col
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def plate_canvas(bg=(0, 0, 0, 0)):
    im = Image.new("RGBA", (PW * SS, PH * SS), bg)
    return im, Pen(im, P * SS)


def down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def camera(plate, zoom, cx, cy, out=(W, H)):
    """Crop a region of the plate (design coords) and scale it to `out`."""
    vw, vh = out[0] / zoom * P, out[1] / zoom * P
    x0 = min(max(cx * P - vw / 2, 0), plate.width - vw)
    y0 = min(max(cy * P - vh / 2, 0), plate.height - vh)
    return plate.resize(out, Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))


# ====================================================================== characters
OUTFIT = {
    "hoodie": (46, 170, 160), "scrubs": (150, 202, 232), "prison": (150, 156, 168), "jacket": (214, 62, 58),
    "coat": WHITE, "cardigan": (214, 188, 146), "gown": (176, 214, 236), "kid": (255, 190, 70),
    "sling": (120, 140, 200), "dress": (220, 120, 170), "old": (140, 120, 100), "granny": (170, 140, 200),
    "colleague": (120, 190, 200),
}
HAIR = {"you": (74, 50, 38), "bro": (244, 198, 92), "mom": (196, 196, 204), "son": (96, 66, 44)}


def draw_person(pn, sp):
    ow = 0.075
    style = sp.get("hair", "messy")
    hc = tuple(sp.get("hc", (74, 50, 38)))
    outfit = sp.get("outfit", "hoodie")
    oc = OUTFIT[outfit]
    bw = sp.get("build", 1.25)
    # ---- back layer: bun / pigtails / long hair
    if style == "bun":
        pn.ell(0, -1.12, 0.42, 0.38, hc, INK, ow)
    if style == "girl":
        for sx in (-1, 1):
            pn.ell(sx * 1.08, -0.15, 0.32, 0.38, hc, INK, ow)
    if style == "long":
        pn.rect(-1.15, -0.4, 1.15, 1.6, hc, INK, ow, r=0.5)
    # ---- body
    pn.rect(-0.3, 0.55, 0.3, 1.3, SKIN, INK, ow)
    pn.rect(-bw, 0.98, bw, 8.0, oc, INK, ow, r=0.75)
    outfit_details(pn, outfit, bw, ow, sp)
    pn.rect(-0.27, 0.55, 0.27, 1.1, SKIN)  # neck over collar top
    # ---- ears + head
    for sx in (-1, 1):
        pn.ell(sx * 0.97, 0.1, 0.17, 0.21, SKIN, INK, ow)
    pn.ell(0, 0, 1.0, 1.0, SKIN, INK, ow)
    face(pn, sp, ow)
    hair_front(pn, style, hc, ow, sp)
    if sp.get("glasses"):
        for sx in (-1, 1):
            pn.ell(sx * 0.36, 0.0, 0.3, 0.3, None, INK, 0.05)
        pn.line([(-0.07, -0.02), (0.07, -0.02)], INK, 0.05)
    # ---- arms (front)
    for arm in sp.get("arms", []):
        pts = [tuple(p) for p in arm]
        pn.stroke(pts, oc, 0.42, ow)
        hx, hy = pts[-1]
        pn.ell(hx, hy, 0.21, 0.21, SKIN if outfit != "glove" else SKIN, INK, ow)
    if sp.get("cuffs"):
        for sx in (-0.22, 0.22):
            pn.ell(sx, 2.7, 0.2, 0.12, None, (150, 156, 170), 0.09)
        pn.line([(-0.05, 2.7), (0.05, 2.7)], (150, 156, 170), 0.06)
    if sp.get("teddy"):
        tx, ty = sp["teddy"]
        pn.ell(tx - 0.28, ty - 0.45, 0.16, 0.16, (170, 110, 70), INK, 0.06)
        pn.ell(tx + 0.28, ty - 0.45, 0.16, 0.16, (170, 110, 70), INK, 0.06)
        pn.ell(tx, ty - 0.2, 0.36, 0.33, (170, 110, 70), INK, 0.06)
        pn.ell(tx, ty + 0.4, 0.45, 0.45, (170, 110, 70), INK, 0.06)
        for sx in (-0.12, 0.12):
            pn.ell(tx + sx, ty - 0.25, 0.04, 0.04, INK)
    if sp.get("tube"):
        pn.line([(0.12, 0.5), (0.7, 0.75), (1.6, 0.95)], (180, 190, 200), 0.12)
        pn.rect(-0.05, 0.38, 0.35, 0.62, WHITE, INK, 0.04, r=0.05)


def outfit_details(pn, outfit, bw, ow, sp):
    if outfit == "hoodie":
        pn.ell(0, 1.12, 0.78, 0.3, (30, 128, 122), INK, ow)
        for sx in (-0.22, 0.22):
            pn.line([(sx, 1.3), (sx * 1.1, 2.0)], WHITE, 0.05)
            pn.ell(sx * 1.1, 2.05, 0.06, 0.06, WHITE)
        pn.arc(0, 3.6, 0.9, 0.6, 200, 340, (30, 128, 122), 0.07)
    elif outfit == "coat":
        pn.poly([(-0.55, 0.98), (0.55, 0.98), (0, 2.4)], (44, 62, 108))
        pn.poly([(-0.55, 0.98), (-0.05, 2.5), (-0.05, 7), (-0.75, 7), (-0.8, 1.9)], WHITE, INK, ow)
        pn.poly([(0.55, 0.98), (0.05, 2.5), (0.05, 7), (0.75, 7), (0.8, 1.9)], WHITE, INK, ow)
        pn.line([(-0.5, 1.1), (-0.9, 2.2), (-0.55, 2.9)], (120, 124, 136), 0.07, caps=False)
        pn.ell(-0.55, 2.95, 0.1, 0.1, (150, 156, 170), INK, 0.03)
        pn.rect(0.32, 2.6, 0.9, 2.95, (240, 244, 250), INK, 0.04, r=0.05)
        pn.rect(0.32, 2.6, 0.9, 2.7, (60, 120, 200), None, 0)
        if sp.get("wet"):
            for x, y in [(-0.9, 2.2), (0.7, 3.4), (-0.4, 3.9), (0.95, 1.9), (-1.0, 3.1)]:
                pn.ell(x, y, 0.07, 0.1, (190, 214, 236))
    elif outfit == "jacket":
        pn.line([(0, 1.2), (0, 7)], (140, 34, 34), 0.06)
        pn.poly([(-0.5, 0.95), (-0.05, 1.5), (-0.7, 1.6)], (190, 48, 46), INK, ow * 0.8)
        pn.poly([(0.5, 0.95), (0.05, 1.5), (0.7, 1.6)], (190, 48, 46), INK, ow * 0.8)
    elif outfit in ("scrubs", "colleague"):
        pn.line([(-0.45, 1.0), (0, 1.65), (0.45, 1.0)], INK, 0.06)
        pn.rect(0.35, 2.2, 0.85, 2.7, None, INK, 0.05, r=0.05)
    elif outfit == "cardigan":
        pn.poly([(-0.5, 0.98), (0.5, 0.98), (0, 2.6)], (250, 246, 240), INK, ow * 0.7)
        for y in (2.9, 3.4, 3.9):
            pn.ell(0, y, 0.07, 0.07, (150, 120, 80), INK, 0.03)
        pn.line([(0, 2.6), (0, 7)], INK, 0.05)
    elif outfit == "prison":
        pn.arc(0, 1.0, 0.5, 0.35, 0, 180, INK, 0.06)
        pn.text(0.6, 2.8, "4711", font(F_BODY, max(8, int(0.3 * pn.k))), INK)
    elif outfit == "gown":
        for x, y in [(-0.7, 2.0), (0.2, 2.4), (0.8, 1.8), (-0.3, 3.0), (0.7, 3.2), (-0.8, 3.6)]:
            pn.ell(x, y, 0.07, 0.07, (110, 160, 210))
    if sp.get("belly"):
        pn.ell(0.2, 3.3, 1.2, 1.0, OUTFIT[outfit], INK, ow)


def face(pn, sp, ow):
    lx, ly = sp.get("look", (0, 0))
    pup = sp.get("pupil", 1.0)
    blink = sp.get("blink", False)
    brow = sp.get("brow", "neutral")
    bc = INK
    if sp.get("bags"):
        for sx in (-1, 1):
            pn.arc(sx * 0.36, 0.12, 0.2, 0.16, 20, 160, (214, 160, 140), 0.035)
    for sx in (-1, 1):
        ex, ey = sx * 0.36, -0.02
        if blink:
            pn.arc(ex, ey - 0.05, 0.2, 0.12, 20, 160, INK, 0.06)
            continue
        pn.ell(ex, ey, 0.25, 0.31, WHITE, INK, 0.055)
        px, py = ex + lx * 0.1, ey + ly * 0.13
        r = 0.08 * pup
        pn.ell(px, py, r, r * 1.15, INK)
        pn.ell(px - r * 0.35, py - r * 0.45, r * 0.3, r * 0.3, WHITE)
    # brows: outer (x=0.58) -> inner (x=0.16)
    B = {"neutral": (-0.44, -0.46), "worried": (-0.38, -0.56), "sad": (-0.4, -0.54),
         "angry": (-0.52, -0.38), "raised": (-0.58, -0.6), "happy": (-0.5, -0.52)}[brow]
    for sx in (-1, 1):
        pn.line([(sx * 0.58, B[0]), (sx * 0.16, B[1])], bc, 0.075)
    # nose
    pn.arc(0, 0.2, 0.07, 0.05, 20, 160, SKIN_D, 0.045)
    if sp.get("stubble"):
        for x, y in [(-0.3, 0.62), (-0.15, 0.72), (0, 0.75), (0.15, 0.72), (0.3, 0.62), (-0.42, 0.5),
                     (0.42, 0.5), (-0.22, 0.82), (0.22, 0.82)]:
            pn.ell(x, y, 0.025, 0.025, (176, 140, 118))
    if sp.get("blush"):
        for sx in (-1, 1):
            pn.ell(sx * 0.55, 0.32, 0.16, 0.08, (246, 168, 160))
    m = sp.get("mouth", "flat")
    if m == "smile":
        pn.arc(0, 0.38, 0.26, 0.2, 20, 160, INK, 0.06)
    elif m == "grin":
        pn.d.chord([pn.p(-0.3, 0.22), pn.p(0.3, 0.72)], 0, 180, fill=(160, 40, 50), outline=INK,
                   width=pn.W(0.055))
        pn.d.chord([pn.p(-0.22, 0.22), pn.p(0.22, 0.42)], 0, 180, fill=WHITE)
    elif m == "frown":
        pn.arc(0, 0.62, 0.22, 0.15, 200, 340, INK, 0.06)
    elif m == "o":
        pn.ell(0, 0.52, 0.1, 0.13, (110, 30, 40), INK, 0.05)
    elif m == "bigo":
        pn.ell(0, 0.55, 0.16, 0.2, (110, 30, 40), INK, 0.055)
    elif m == "flat":
        pn.line([(-0.16, 0.52), (0.16, 0.5)], INK, 0.06)
    elif m == "wobble":
        pts = [(x, 0.52 + 0.035 * math.sin(x * 40)) for x in np.linspace(-0.2, 0.2, 9)]
        pn.line(pts, INK, 0.055)
    elif m == "cry":
        pn.poly([(-0.24, 0.62), (-0.12, 0.45), (0.12, 0.45), (0.24, 0.62)], (110, 30, 40), INK, 0.05)
    if sp.get("tears"):
        for sx in (-1, 1):
            pn.line([(sx * 0.28, 0.27), (sx * 0.34, 0.6), (sx * 0.3, 0.95)], TEAR, 0.08)
            pn.arc(sx * 0.36, 0.0, 0.25, 0.3, 30, 150, TEAR, 0.05)
    if sp.get("tearpool"):
        for sx in (-1, 1):
            pn.arc(sx * 0.36, 0.0, 0.25, 0.31, 35, 145, TEAR, 0.06)
    if sp.get("sweat"):
        pn.poly([(0.78, -0.62), (0.7, -0.42), (0.78, -0.34), (0.86, -0.42)], TEAR, INK, 0.035)


def hair_front(pn, style, hc, ow, sp):
    hl = mix(hc, (255, 255, 255), 0.35)
    if style == "messy":
        outer = arc_pts(0, 0, 1.0, 168, 372, 19, lambda i: 1.16 if i % 2 else 1.02)
        fr = [(0.98, 0.12), (0.72, -0.28)]
        xs = np.linspace(0.62, -0.62, 7)
        fr += [(x, -0.4 + (0.12 if i % 2 else -0.04)) for i, x in enumerate(xs)]
        fr += [(-0.72, -0.28), (-0.98, 0.12)]
        pn.poly(outer + fr, hc, INK, ow)
    elif style in ("neat", "kid"):
        outer = arc_pts(0, 0, 1.07, 165, 375, 15)
        fr = [(1.0, 0.1), (0.75, -0.42), (0.25, -0.6), (-0.25, -0.45), (-0.7, -0.22), (-1.0, 0.1)]
        pn.poly(outer + fr, hc, INK, ow)
        pn.line([(0.3, -0.98), (0.22, -0.62)], INK, 0.05)
        pn.arc(-0.3, -0.5, 0.45, 0.35, 220, 290, hl, 0.07)
        if style == "kid":
            pn.poly([(-0.1, -1.0), (0.05, -1.35), (0.2, -1.0)], hc, INK, ow)
        if sp.get("wet"):
            for x in (-0.5, 0.1, 0.6):
                pn.line([(x, -0.4), (x - 0.04, -0.2)], hc, 0.08)
    elif style in ("bun", "girl", "long"):
        outer = arc_pts(0, 0, 1.06, 160, 380, 15)
        fr = [(1.02, 0.3), (0.8, -0.3), (0.35, -0.55), (0.0, -0.45), (-0.35, -0.55), (-0.8, -0.3),
              (-1.02, 0.3)]
        pn.poly(outer + fr, hc, INK, ow)
        pn.arc(0.4, -0.55, 0.4, 0.3, 230, 300, hl, 0.06)
    elif style == "bald":
        for sx in (-1, 1):
            pn.ell(sx * 0.93, -0.12, 0.2, 0.32, hc, INK, ow)
        pn.arc(-0.2, -0.55, 0.35, 0.25, 220, 300, (255, 240, 226), 0.06)


@lru_cache(64)
def person(key):
    """RGBA image of one character at plate scale; anchor (head centre) returned too."""
    sp = json.loads(key)
    r = sp["r"]
    ext = (4.6, 2.9, 4.6, 7.0)  # left, top, right, bottom in R
    k = r * P * SS
    im = Image.new("RGBA", (int((ext[0] + ext[2]) * k), int((ext[1] + ext[3]) * k)), (0, 0, 0, 0))
    pn = Pen(im, k, ext[0] * k, ext[1] * k)
    draw_person(pn, sp)
    im = down(im)
    return im, (ext[0] * r * P, ext[1] * r * P)


def put_person(base, x, y, **sp):
    """Paste a character with head centre at design (x, y)."""
    im, (ax, ay) = person(json.dumps(sp, sort_keys=True))
    base.alpha_composite(im, (int(round(x * P - ax)), int(round(y * P - ay))))


def blink_at(t, period=3.1, phase=0.0):
    return ((t + phase) % period) < 0.12


# ====================================================================== text overlays
def rounded_box(d, box, r, fill, ol, w):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=ol, width=w)


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


@lru_cache(32)
def title_img(text, size=50, bg=WHITE, fg=INK):
    f = font(F_BLACK, size)
    lines = wrap(text, f, 820)
    lh = int(size * 1.3)
    tw = max(int(f.getlength(l)) for l in lines)
    pad = 34
    im = Image.new("RGBA", (tw + 2 * pad + 20, lh * len(lines) + 2 * pad + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rounded_box(d, (14, 18, im.width - 2, im.height - 2), 26, (0, 0, 0, 110), None, 0)
    rounded_box(d, (6, 6, im.width - 12, im.height - 12), 26, bg, INK, 7)
    for i, l in enumerate(lines):
        d.text((im.width / 2 - 6, pad + 6 + lh * i + lh / 2), l, font=f, fill=fg, anchor="mm")
    return im


def paste_center(frame, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 0.99:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def draw_title(frame, sc, lt):
    if not sc["title"]:
        return
    s = ease_back(lt / 0.35)
    paste_center(frame, title_img(sc["title"]), W / 2, 250, 0.6 + 0.4 * s, clamp01(lt / 0.15))


def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w["text"][-1:] in ".,?!:" or len(" ".join(x["text"] for x in cur)) > 16:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


@lru_cache(512)
def caption_img(words_key, active):
    words = words_key.split("\u0001")
    f = font(F_BLACK, 74)
    sp = f.getlength(" ") + 16
    widths = [f.getlength(w) for w in words]
    tw = sum(widths) + sp * (len(words) - 1)
    im = Image.new("RGBA", (int(tw) + 60, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 30
    for i, w in enumerate(words):
        col = YEL if i == active else WHITE
        d.text((x + 5, 76), w, font=f, fill=(0, 0, 0, 160), anchor="lm", stroke_width=10,
               stroke_fill=(0, 0, 0, 160))
        d.text((x, 70), w, font=f, fill=col, anchor="lm", stroke_width=10, stroke_fill=INK)
        x += widths[i] + sp
    if im.width > 1000:
        im = im.resize((1000, int(im.height * 1000 / im.width)), Image.BICUBIC)
    return im


def draw_captions(frame, sc, lt, y=1440):
    chs = chunks(sc["words"])
    for i, ch in enumerate(chs):
        t0 = ch[0]["start"] - 0.05
        t1 = chs[i + 1][0]["start"] - 0.05 if i + 1 < len(chs) else ch[-1]["end"] + 0.5
        if t0 <= lt < t1:
            active = max([j for j, w in enumerate(ch) if w["start"] - 0.05 <= lt] or [0])
            key = "\u0001".join(w["text"] for w in ch)
            pop = 1 + 0.12 * (1 - ease_out((lt - t0) / 0.18))
            paste_center(frame, caption_img(key, active), W / 2, y, pop)
            return


@lru_cache(1)
def vignette():
    return radial(W, H, W / 2, H / 2, 1.0, (0, 0, 0), 1.0, 1.0).point(lambda v: v)  # placeholder


@lru_cache(1)
def vignette_img():
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    a = np.clip((d - 0.55) / 0.6, 0, 1) ** 1.6 * 0.55
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


# ====================================================================== scenes
def jitter(seed, amp):
    rng = np.random.default_rng(seed)
    return rng.uniform(-amp, amp), rng.uniform(-amp, amp)


# ---------------------------------------------------------------- 1 crash
@lru_cache(1)
def crash_bg():
    base = vgrad(PW * SS, PH * SS, (14, 18, 44), (48, 58, 98)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.poly([(-50, 820), (200, 700), (420, 760), (700, 660), (1130, 780), (1130, 900), (-50, 900)],
            (24, 30, 60))
    pn.poly([(-50, 1920), (-50, 880), (1130, 880), (1130, 1920)], (40, 44, 58))
    pn.poly([(380, 880), (700, 880), (1300, 1920), (-220, 1920)], (60, 64, 80))
    for i in range(6):
        y0, y1 = 900 + i * 180, 960 + i * 190
        pn.poly([(536 - 4 - i * 6, y0), (544 + 4 + i * 6, y0), (548 + i * 9, y1), (532 - i * 9, y1)],
                (226, 220, 170))
    # lamp post (bent by the crash)
    pn.line([(1000, 1060), (985, 760), (930, 470)], (70, 76, 92), 26)
    pn.line([(1000, 1060), (985, 760), (930, 470)], INK, 8)
    pn.line([(930, 470), (860, 430), (790, 440)], (70, 76, 92), 20)
    pn.ell(790, 450, 46, 22, (255, 236, 160), INK, 6)
    base.alpha_composite(radial(base.width, base.height, *pn.p(790, 470), 320 * P * SS, (255, 220, 140),
                                0.45, 1.6))
    # car
    pn.ell(620, 1065, 66, 66, INK)
    pn.ell(620, 1065, 30, 30, (150, 156, 170))
    pn.ell(905, 1060, 66, 66, INK)
    pn.ell(905, 1060, 30, 30, (150, 156, 170))
    pn.poly([(520, 1040), (520, 950), (600, 930), (660, 840), (850, 830), (905, 920), (970, 940),
             (1010, 900), (990, 1030), (940, 1050)], (214, 56, 52), INK, 8)
    pn.poly([(680, 855), (760, 850), (760, 925), (640, 930)], (90, 110, 150), INK, 6)
    pn.poly([(780, 850), (840, 848), (885, 922), (780, 925)], (90, 110, 150), INK, 6)
    pn.line([(905, 930), (930, 905), (950, 945), (975, 915), (1000, 950)], INK, 6)
    pn.line([(560, 980), (980, 985)], (150, 36, 34), 6)
    pn.ell(540, 975, 18, 14, (255, 240, 180), INK, 5)
    for x, y in [(700, 1110), (760, 1120), (820, 1105), (870, 1125)]:
        pn.poly([(x, y), (x + 14, y - 10), (x + 22, y + 6)], (200, 230, 255), INK, 3)
    return down(base)


@lru_cache(2)
def siren_glow(col):
    return radial(PW, PH, -40, 700 * P, 900 * P, col, 0.55, 1.4)


def scene_crash(sc, lt, dur):
    base = crash_bg().copy()
    for i in range(5):  # smoke puffs
        u = ((lt * 0.35 + i / 5) % 1)
        pn = Pen(base, P)
        a = int(140 * (1 - u))
        pn.ell(950 + 40 * math.sin(i * 2 + lt), 900 - u * 320, 30 + u * 60, 30 + u * 60, (150, 150, 165, a))
    blue = 0.5 + 0.5 * math.sin(lt * 14)
    g = siren_glow((60, 120, 255)) if blue > 0.5 else siren_glow((255, 50, 60))
    base.alpha_composite(g)
    shock = lt < 1.4
    put_person(base, 330, 1100, r=158, hair="neat", hc=HAIR["bro"], outfit="jacket", brow="raised",
               mouth="bigo" if shock else "wobble", pupil=0.62, sweat=True, look=(0.3, -0.2),
               blink=blink_at(lt, 2.7, 1.0),
               arms=[[(-1.1, 1.5), (-1.85, 0.55), (-0.95, -0.55)], [(1.1, 1.5), (1.85, 0.55), (0.95, -0.55)]])
    # rain
    d = ImageDraw.Draw(base)
    rng = np.random.default_rng(int(lt * FPS))
    for _ in range(110):
        x, y = rng.uniform(0, PW), rng.uniform(0, PH)
        d.line([(x, y), (x - 10, y + 60)], fill=(190, 210, 255, 110), width=3)
    z = lerp(1.0, 1.2, ease(lt / dur))
    sx, sy = jitter(int(lt * 60), 14 * max(0, 1 - lt / 0.5))
    img = camera(base, z, 420 + sx, 1000 + sy)
    if lt < 0.1:
        img = Image.blend(img, Image.new("RGBA", img.size, (255, 255, 255, 255)), 0.85)
    return img


# ---------------------------------------------------------------- 2 prison
@lru_cache(1)
def prison_bg():
    base = Image.new("RGBA", (PW * SS, PH * SS), (110, 116, 130, 255))
    pn = Pen(base, P * SS)
    for row in range(26):
        y = row * 70
        off = 0 if row % 2 else 70
        for c in range(-1, 9):
            pn.rect(c * 140 + off + 4, y + 4, c * 140 + off + 136, y + 66, (120 + (c * 7 + row * 3) % 12,
                                                                          126, 140), None, 0, r=8)
    pn.rect(-20, 1560, 1100, 1960, (70, 72, 82), INK, 8)
    # window
    pn.rect(170, 300, 450, 520, (170, 196, 230), INK, 10, r=6)
    for x in (226, 282, 338, 394):
        pn.line([(x, 300), (x, 520)], (60, 64, 76), 14)
    # bed slab
    pn.rect(-40, 1350, 1120, 1480, (90, 94, 108), INK, 8, r=12)
    pn.rect(-40, 1300, 1120, 1360, (196, 196, 186), INK, 8, r=20)
    return down(base)


def scene_prison(sc, lt, dur):
    base = prison_bg().copy()
    u = lt / dur
    beam = Image.new("RGBA", base.size, (0, 0, 0, 0))
    pb = Pen(beam, P)
    sh = 120 * u
    pb.poly([(170, 300), (450, 300), (980 + sh, 1500), (420 + sh, 1500)], (255, 244, 200, 60))
    base.alpha_composite(beam)
    # tally marks (count grows)
    n = int(lerp(4, 60, ease(lt / (dur * 0.8))))
    pn = Pen(base, P)
    for i in range(n):
        g, j = divmod(i, 5)
        gx, gy = 600 + (g % 4) * 110, 380 + (g // 4) * 120
        if j < 4:
            pn.line([(gx + j * 18, gy), (gx + j * 18 + 4, gy + 80)], (236, 236, 228), 6)
        else:
            pn.line([(gx - 12, gy + 60), (gx + 70, gy + 18)], (236, 236, 228), 6)
    put_person(base, 540, 1020, r=150, hair="messy", hc=HAIR["you"], outfit="prison", brow="sad",
               mouth="flat", pupil=0.9, look=(0, 0.7), bags=True, stubble=True,
               blink=blink_at(lt, 3.0, 0.5))
    pk = Pen(base, P)
    for sx in (-1, 1):  # knees + arms hugging them
        pk.ell(540 + sx * 105, 1420, 120, 105, (70, 90, 140), INK, 11)
    pk.stroke([(540 - 180, 1250), (540 - 220, 1430), (540 - 20, 1470)], OUTFIT["prison"], 60, 11)
    pk.stroke([(540 + 180, 1250), (540 + 220, 1430), (540 + 20, 1470)], OUTFIT["prison"], 60, 11)
    pk.ell(540 - 20, 1470, 32, 32, SKIN, INK, 10)
    pk.ell(540 + 20, 1470, 32, 32, SKIN, INK, 10)
    z = lerp(1.55, 1.0, ease(u * 1.1))
    cx = lerp(780, 540, ease(u * 1.1))
    cy = lerp(560, 960, ease(u * 1.1))
    return camera(base, z, cx, cy)


# ---------------------------------------------------------------- 3 contrast (split)
@lru_cache(1)
def apart_bg():
    base = vgrad(PW * SS, PH * SS, (88, 74, 108), (60, 50, 74)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.rect(690, 160, 1000, 460, (26, 34, 70), INK, 10, r=8)
    pn.line([(845, 160), (845, 460)], INK, 8)
    pn.ell(930, 230, 26, 26, (250, 246, 210))
    pn.rect(-20, 830, 1100, 1100, (124, 86, 66), INK, 10)
    return down(base)


@lru_cache(1)
def lobby_bg():
    base = vgrad(PW * SS, PH * SS, (226, 242, 248), (196, 222, 232)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.rect(60, 90, 520, 560, (180, 220, 240), INK, 10, r=10)
    pn.line([(290, 90), (290, 560)], INK, 8)
    pn.rect(700, 120, 960, 330, (250, 236, 190), INK, 9, r=6)
    pn.rect(730, 150, 930, 300, WHITE, INK, 5)
    pn.text(830, 200, "BESTER", font(F_BLACK, int(30 * P * SS)), (180, 140, 40))
    pn.text(830, 250, "CHIRURG", font(F_BLACK, int(30 * P * SS)), (180, 140, 40))
    pn.rect(-20, 830, 1100, 1100, (230, 232, 236), INK, 10)
    return down(base)


def stamp_letter(pn, x, y, rot_seed):
    pn.rect(x - 110, y - 70, x + 110, y + 70, WHITE, INK, 6, r=6)
    for i in range(4):
        pn.line([(x - 80, y - 40 + i * 20), (x + 60 - (i % 2) * 40, y - 40 + i * 20)], (180, 180, 190), 5)


def scene_contrast(sc, lt, dur):
    u = lt / dur
    frame = Image.new("RGBA", (W, H), INK + (255,))
    # --- top: you, rejected letters
    top = apart_bg().copy()
    pn = Pen(top, P)
    t_stamps = [wt(sc, "vorbestraft"), wt(sc, "arbeit")]
    for i, (x, y) in enumerate([(300, 780), (560, 800), (820, 770)]):
        stamp_letter(pn, x, y, i)
    put_person(top, 500, 575, r=125, hair="messy", hc=HAIR["you"], outfit="hoodie", brow="sad",
               mouth="frown", look=(0, 0.6), bags=True, stubble=True, blink=blink_at(lt, 2.9))
    pn.rect(160, 860, 260, 990, (250, 250, 240), INK, 7, r=10)
    pn.rect(150, 850, 270, 880, (220, 60, 50), INK, 7, r=6)
    for i, (x, y) in enumerate([(640, 950), (850, 910)]):
        stamp_letter(pn, x, y, i)
    for i, ts in enumerate(t_stamps):
        if lt >= ts:
            k = ease_back((lt - ts) / 0.2)
            x, y = [(640, 950), (850, 900)][i]
            st = stamp_img("ABGELEHNT", (220, 50, 50))
            paste_center(top, st, x * P, y * P, (2.2 - 1.2 * k) * 0.5, clamp01((lt - ts) / 0.08))
    top_img = camera(top, 1.12, lerp(560, 480, u), 540, out=(W, 950))
    # --- bottom: brother celebrated
    bot = lobby_bg().copy()
    for i, x in enumerate((140, 940)):
        clap = math.sin(lt * 16 + i) > 0
        hx = 0.12 if clap else 0.45
        put_person(bot, x, 420, r=90, hair=["bun", "neat"][i], hc=[(90, 60, 40), (40, 40, 50)][i],
                   outfit="colleague", brow="happy", mouth="smile", look=(0.9 if i == 0 else -0.9, 0),
                   arms=[[(-1.1, 1.5), (-0.9, 2.6), (-hx, 1.9)], [(1.1, 1.5), (0.9, 2.6), (hx, 1.9)]])
    put_person(bot, 560, 370, r=140, hair="neat", hc=HAIR["bro"], outfit="coat", brow="happy",
               mouth="grin", blush=True, blink=blink_at(lt, 3.3, 1.4))
    t_chir = wt(sc, "chirurg")
    if lt > t_chir:
        rng = np.random.default_rng(int(lt * 10))
        pc = Pen(bot, P)
        for _ in range(30):
            x, y = rng.uniform(0, 1080), (rng.uniform(0, 800) + (lt - t_chir) * 400) % 900
            pc.rect(x, y, x + 14, y + 22, tuple(int(c) for c in rng.choice(
                [(255, 200, 0), (240, 80, 120), (60, 170, 255), (80, 200, 120)])), None, 0, r=3)
    bot_img = camera(bot, 1.12, lerp(480, 600, u), 520, out=(W, 950))
    frame.paste(top_img, (0, 0))
    frame.paste(bot_img, (0, 970))
    # badge pops at "job"
    t_job = wt(sc, "job")
    if lt > t_job:
        k = ease_back((lt - t_job) / 0.3)
        paste_center(frame, badge_img(), W / 2, 960, 0.4 + 0.6 * k)
    return frame


@lru_cache(4)
def stamp_img(text, col):
    f = font(F_BLACK, 70)
    tw = int(f.getlength(text))
    im = Image.new("RGBA", (tw + 80, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, im.width - 8, im.height - 8), 14, outline=col, width=10)
    d.text((im.width / 2, im.height / 2), text, font=f, fill=col, anchor="mm")
    return im.rotate(-12, expand=True, resample=Image.BICUBIC)


@lru_cache(1)
def badge_img():
    im = Image.new("RGBA", (560, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 20, 554, 254), 26, fill=(0, 0, 0, 90))
    d.rounded_rectangle((6, 10, 540, 240), 26, fill=WHITE, outline=INK, width=8)
    d.rounded_rectangle((6, 10, 540, 80), 26, fill=(60, 120, 200), outline=INK, width=8)
    d.text((273, 46), "KLINIKUM", font=font(F_BLACK, 34), fill=WHITE, anchor="mm")
    d.text((273, 160), "PFLEGEHELFER", font=font(F_BLACK, 46), fill=INK, anchor="mm")
    return im.rotate(6, expand=True, resample=Image.BICUBIC)


# ---------------------------------------------------------------- 4 door (peephole)
@lru_cache(1)
def stair_bg():
    base = vgrad(PW * SS, PH * SS, (58, 80, 76), (34, 46, 46)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.rect(-20, 1500, 1100, 1960, (50, 44, 40), INK, 10)
    for i in range(7):
        pn.line([(620 + i * 70, 1500 - i * 90), (690 + i * 70, 1500 - i * 90)], INK, 10)
    pn.line([(560, 1400), (1100, 700)], (120, 90, 60), 22)
    pn.line([(560, 1400), (1100, 700)], INK, 6)
    pn.rect(380, 110, 700, 150, (220, 230, 220), INK, 8, r=20)
    return down(base)


@lru_cache(1)
def fisheye_map():
    cx, cy, R = W / 2, H * 0.48, 500
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx * dx + dy * dy) / R
    s = np.where(r < 1, 0.62 + 0.38 * r * r, 1)
    sx = np.clip(cx + dx * s, 0, W - 1).astype(np.int32)
    sy = np.clip(cy + dy * s, 0, H - 1).astype(np.int32)
    mask = np.clip((1 - r) * 18, 0, 1)
    shade = np.clip(1 - np.clip(r - 0.6, 0, 1) * 1.3, 0, 1) * mask
    return sy, sx, shade[..., None].astype(np.float32)


def scene_door(sc, lt, dur):
    base = stair_bg().copy()
    flick = 1.0 if (int(lt * 13) % 7) not in (2, 5) else 0.35
    base.alpha_composite(radial(PW, PH, 540 * P, 130 * P, 700 * P, (230, 255, 230), 0.4 * flick, 1.5))
    jx, jy = jitter(int(lt * FPS), 5)
    put_person(base, 540 + jx, 960 + jy, r=175, hair="neat", hc=HAIR["bro"], outfit="coat", wet=True,
               brow="worried", mouth="wobble", pupil=0.65, sweat=True, tearpool=True, look=(0, 0),
               blink=blink_at(lt, 2.4, 0.8))
    d = ImageDraw.Draw(base)
    rng = np.random.default_rng(int(lt * FPS))
    for _ in range(30):
        x, y = rng.uniform(250, 830) * P, rng.uniform(1000, 1900) * P
        d.ellipse([x, y, x + 6, y + 10], fill=(190, 214, 236, 160))
    split = dur * 0.5
    if lt < split:
        img = camera(base, 1.0, 540, 960)
        arr = np.asarray(img.convert("RGB"), np.float32)
        sy, sx, shade = fisheye_map()
        out = arr[sy, sx] * shade
        return Image.fromarray(out.astype(np.uint8)).convert("RGBA")
    return camera(base, lerp(1.12, 1.32, ease((lt - split) / (dur - split))), 540, 930)


# ---------------------------------------------------------------- 5 mistake (OR + file)
@lru_cache(2)
def or_plate(focus):
    base = vgrad(PW * SS, PH * SS, (60, 84, 100), (30, 44, 56)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.ell(540, 260, 420, 120, (230, 240, 240), INK, 10)
    base.alpha_composite(radial(base.width, base.height, *pn.p(540, 320), 900 * P * SS, (220, 240, 255),
                                0.35, 1.5))
    pn.poly([(80, 1100), (1000, 1100), (1060, 1450), (20, 1450)], (190, 198, 206), INK, 10)
    pn.poly([(20, 1450), (1060, 1450), (1060, 1500), (20, 1500)], (140, 148, 158), INK, 10)
    layer = [Image.new("RGBA", base.size, (0, 0, 0, 0)) for _ in range(2)]
    for i, x in enumerate((370, 710)):
        q = Pen(layer[i], P * SS)
        q.rect(x - 85, 760, x + 85, 1260, (220, 236, 246), INK, 10, r=30)
        q.rect(x - 70, 860, x + 70, 1240, (190, 214, 236), None, 0, r=24)
        q.rect(x - 95, 690, x + 95, 790, (90, 100, 120), INK, 10, r=16)
        q.rect(x - 85, 960, x + 85, 1120, WHITE, INK, 8, r=6)
        q.text(x, 1010, "NaCl", font(F_BLACK, int(34 * P * SS)), INK)
        q.text(x, 1070, "10 mg" if i == 0 else "100 mg", font(F_BODY, int(30 * P * SS)), INK)
    for i in range(2):
        lay = layer[i]
        if i != focus:
            lay = lay.filter(ImageFilter.GaussianBlur(14 * SS))
        base.alpha_composite(lay)
    return down(base)


@lru_cache(1)
def glove_hand():
    im = Image.new("RGBA", (int(700 * P * SS), int(900 * P * SS)), (0, 0, 0, 0))
    pn = Pen(im, P * SS)
    gc = (140, 210, 220)
    pn.stroke([(700, 0), (430, 520)], gc, 150, 10)
    pn.ell(400, 600, 120, 110, gc, INK, 10)
    for i, a in enumerate((-40, -15, 10, 35)):
        ang = math.radians(100 + a)
        pn.stroke([(400 + 60 * math.cos(ang), 620 + 40 * math.sin(ang)),
                   (400 + 170 * math.cos(ang), 600 + 170 * math.sin(ang))], gc, 46, 9)
    return down(im)


@lru_cache(1)
def desk_bg():
    base = vgrad(PW * SS, PH * SS, (96, 64, 46), (60, 38, 28)).convert("RGBA")
    pn = Pen(base, P * SS)
    for i in range(14):
        pn.line([(-20, 140 * i + 30), (1100, 140 * i + 60)], (80, 52, 38), 6)
    return down(base)


@lru_cache(1)
def folder_img():
    im = Image.new("RGBA", (int(820 * P), int(1040 * P)), (0, 0, 0, 0))
    pn = Pen(im, P)
    pn.rect(30, 40, 800, 1020, (0, 0, 0, 90), None, 0, r=24)
    pn.rect(10, 70, 760, 1000, (236, 206, 140), INK, 9, r=22)
    pn.rect(10, 20, 330, 110, (236, 206, 140), INK, 9, r=18)
    pn.rect(70, 170, 700, 300, WHITE, INK, 6, r=10)
    pn.text(385, 210, "PATIENTENAKTE", font(F_BLACK, int(42 * P)), INK)
    pn.text(385, 265, "OP-Saal 3 · Nr. 0417", font(F_BODY, int(30 * P)), (90, 90, 100))
    for i in range(6):
        pn.line([(90, 380 + i * 70), (680 - (i % 3) * 90, 380 + i * 70)], (196, 166, 110), 9)
    return im


def scene_mistake(sc, lt, dur):
    t_fold = wt(sc, "jetzt") - 0.1
    if lt < t_fold:
        u = lt / t_fold
        focus = 0 if u < 0.5 else 1
        base = or_plate(focus).copy()
        pulse = 0.5 + 0.5 * math.sin(lt * 9)
        if u > 0.35:
            g = radial(PW, PH, 710 * P, 1040 * P, 260 * P, (255, 40, 40), 0.75 * pulse, 1.3)
            base.alpha_composite(g)
        hx = lerp(560, 470, ease(u)) + 10 * math.sin(lt * 5)
        base.alpha_composite(glove_hand(), (int((hx - 60) * P), int(lerp(-140, 40, ease(u * 1.5)) * P)))
        z = lerp(1.15, 1.3, u)
        return camera(base, z, lerp(400, 690, ease(u)), 1000)
    lt2 = lt - t_fold
    base = desk_bg().copy()
    k = ease_out(lt2 / 0.25)
    sc_ = lerp(1.7, 1.0, k)
    fi = folder_img()
    f2 = fi.resize((int(fi.width * sc_), int(fi.height * sc_)), Image.BILINEAR)
    base.alpha_composite(f2, (int(540 * P - f2.width / 2), int(1000 * P - f2.height / 2)))
    t_akte = wt(sc, "akte") - t_fold
    if lt2 > t_akte:
        s = ease_back((lt2 - t_akte) / 0.22)
        paste_center(base, stamp_img("PRÜFUNG", (220, 40, 40)), 560 * P, 1080 * P, (2.0 - s) * 1.25)
    sx, sy = jitter(int(lt * 60), 16 * max(0, 1 - (lt2 - 0.22) / 0.35) if lt2 > 0.22 else 0)
    return camera(base, lerp(1.0, 1.1, lt2 / (dur - t_fold)), 540 + sx, 1000 + sy)


# ---------------------------------------------------------------- 6 plea
@lru_cache(1)
def room_bg():
    base = vgrad(PW * SS, PH * SS, (130, 104, 124), (84, 66, 82)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.rect(-20, 1460, 1100, 1960, (88, 64, 60), INK, 10)
    # childhood photo
    pn.rect(700, 330, 1000, 580, (240, 226, 196), INK, 10, r=6)
    pn.rect(725, 355, 975, 555, (170, 210, 240), INK, 5)
    ph = Image.new("RGBA", base.size, (0, 0, 0, 0))
    base.alpha_composite(ph)
    base.alpha_composite(radial(base.width, base.height, *pn.p(160, 420), 900 * P * SS, (255, 210, 150),
                                0.45, 1.5))
    return down(base)


def scene_plea(sc, lt, dur):
    base = room_bg().copy()
    # kids in the photo
    put_person(base, 805, 450, r=42, hair="messy", hc=HAIR["you"], outfit="hoodie", brow="happy",
               mouth="grin", arms=[[(1.1, 1.5), (1.7, 1.2), (2.2, 0.9)]])
    put_person(base, 900, 470, r=36, hair="kid", hc=HAIR["bro"], outfit="kid", brow="happy", mouth="grin")
    # you (standing, shocked) – hands reaching down-left to his
    put_person(base, 730, 720, r=135, hair="messy", hc=HAIR["you"], outfit="hoodie", brow="raised",
               mouth="o", pupil=0.7, look=(-0.6, 0.7), bags=True, stubble=True, blink=blink_at(lt, 3.2, 0.3),
               arms=[[(-1.1, 1.5), (-1.55, 2.3), (-1.35, 2.05)], [(1.1, 1.5), (0.3, 2.6), (-1.1, 2.2)]])
    # brother kneeling, crying, holding your hands
    put_person(base, 330, 1180, r=140, hair="neat", hc=HAIR["bro"], outfit="coat", brow="worried",
               mouth="cry", look=(0.6, -0.7), tears=True, blink=blink_at(lt, 2.6, 1.1),
               arms=[[(-1.1, 1.5), (0.3, 1.25), (1.5, -1.15)], [(1.1, 1.5), (1.95, 0.55), (1.8, -1.1)]])
    # falling tear drops
    pn = Pen(base, P)
    for i, sx in enumerate((-1, 1)):
        u = ((lt * 0.9 + i * 0.5) % 1)
        pn.ell(330 + sx * 140 * 0.31, 1180 + 140 * (0.95 + u * 1.2), 9, 13, TEAR)
    u = lt / dur
    if u < 0.62:
        k = ease(u / 0.62)
        return camera(base, lerp(1.3, 1.15, k), lerp(360, 640, k), lerp(1150, 760, k))
    k = ease((u - 0.62) / 0.38)
    return camera(base, lerp(1.15, 1.45, k), lerp(640, 830, k), lerp(760, 520, k))


# ---------------------------------------------------------------- 7 stakes
@lru_cache(1)
def hall_bg():
    base = vgrad(PW * SS, PH * SS, (214, 226, 230), (176, 194, 200)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.rect(-20, 1150, 1100, 1960, (150, 164, 172), INK, 10)
    pn.line([(-20, 1000), (1100, 1000)], (130, 150, 160), 14)
    # certificate frame
    pn.rect(200, 360, 880, 860, (140, 100, 50), INK, 12, r=8)
    pn.rect(235, 395, 845, 825, (250, 244, 226), INK, 6)
    pn.rect(255, 415, 825, 805, None, (200, 170, 100), 4)
    pn.text(540, 480, "APPROBATION", font(F_BLACK, int(50 * P * SS)), (120, 80, 30))
    pn.text(540, 560, "als Arzt", font(F_HAND, int(54 * P * SS)), INK)
    pn.text(540, 640, "Dr. med. Jonas K.", font(F_HAND, int(62 * P * SS)), (40, 60, 120))
    pn.ell(720, 740, 50, 50, (210, 60, 60), INK, 5)
    for i in range(3):
        pn.line([(300, 720 + i * 30), (560, 720 + i * 30)], (180, 170, 150), 4)
    return down(base)


CRACKS = [[(540, 400), (520, 470), (560, 540), (510, 620), (550, 700), (530, 820)],
          [(560, 540), (650, 580), (700, 560), (800, 610)],
          [(510, 620), (420, 650), (330, 640), (250, 700)],
          [(550, 700), (640, 760), (690, 820)],
          [(520, 470), (430, 450), (330, 470)]]

PATIENTS = [
    dict(x=130, y=1270, r=70, hair="kid", hc=(120, 80, 50), outfit="kid", teddy=(0.2, 2.2), build=0.9),
    dict(x=300, y=1210, r=74, hair="bald", hc=(236, 236, 236), outfit="old", glasses=True),
    dict(x=470, y=1250, r=76, hair="long", hc=(150, 70, 40), outfit="dress", belly=True),
    dict(x=640, y=1200, r=74, hair="messy", hc=(40, 40, 40), outfit="sling"),
    dict(x=800, y=1260, r=66, hair="girl", hc=(230, 180, 80), outfit="kid", build=0.9),
    dict(x=960, y=1210, r=74, hair="bun", hc=(220, 220, 228), outfit="granny", glasses=True),
]


def scene_stakes(sc, lt, dur):
    base = hall_bg().copy()
    t_v = wt(sc, "verliert")
    pr = clamp01((lt - t_v) / 0.9)
    pn = Pen(base, P)
    total = sum(len(c) - 1 for c in CRACKS)
    m = pr * total
    for c in CRACKS:
        for a, b in zip(c, c[1:]):
            if m <= 0:
                break
            f = min(1, m)
            e = (lerp(a[0], b[0], f), lerp(a[1], b[1], f))
            pn.line([a, e], INK, 7)
            m -= 1
    if pr > 0.9:  # a shard falls
        fall = (lt - t_v - 0.8)
        pn.poly([(700, 560 + fall * 600), (800, 610 + fall * 600), (760, 680 + fall * 650)],
                (250, 244, 226), INK, 5)
    t_p = wt(sc, "hunderte") - 0.3
    show = lt > t_p
    if show:
        for i, p in enumerate(PATIENTS):
            k = ease_back((lt - t_p - i * 0.07) / 0.3)
            if k <= 0:
                continue
            sp = {kk: v for kk, v in p.items() if kk not in ("x", "y")}
            put_person(base, p["x"], p["y"] + (1 - k) * 200, brow="worried", mouth="frown", look=(0, -0.8),
                       blink=blink_at(lt, 2.5, i * 0.4), **sp)
    if lt < t_p:
        z = lerp(1.75, 1.6, lt / max(0.1, t_p))
        sx, sy = jitter(int(lt * 50), 8 if t_v < lt < t_v + 0.9 else 0)
        return camera(base, z, 540 + sx, 610 + sy)
    k = ease((lt - t_p) / 0.9)
    return camera(base, lerp(1.6, 1.0, k), 540, lerp(610, 960, k))


# ---------------------------------------------------------------- 8 waiting room
@lru_cache(1)
def wait_bg():
    base = vgrad(PW * SS, PH * SS, (196, 214, 206), (168, 188, 180)).convert("RGBA")
    pn = Pen(base, P * SS)
    pn.rect(70, 160, 520, 640, (240, 236, 214), INK, 10, r=6)
    for i in range(12):
        pn.line([(80, 190 + i * 38), (510, 190 + i * 38)], (200, 196, 176), 12)
    pn.ell(850, 300, 120, 120, WHITE, INK, 12)
    for i in range(12):
        a = math.radians(i * 30)
        pn.line([(850 + 95 * math.cos(a), 300 + 95 * math.sin(a)),
                 (850 + 108 * math.cos(a), 300 + 108 * math.sin(a))], INK, 6)
    pn.rect(-20, 1480, 1100, 1960, (120, 136, 140), INK, 10)
    for x in (110, 970):
        pn.rect(x - 120, 1080, x + 120, 1440, (60, 160, 170), INK, 10, r=40)
    # light stripes from the blinds
    stripes = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ps = Pen(stripes, P * SS)
    for i in range(6):
        ps.poly([(520, 200 + i * 80), (520, 230 + i * 80), (1100, 900 + i * 140), (1100, 850 + i * 140)],
                (255, 250, 220, 50))
    base.alpha_composite(stripes)
    return down(base)


@lru_cache(1)
def phone_img():
    im = Image.new("RGBA", (int(300 * P * SS), int(440 * P * SS)), (0, 0, 0, 0))
    pn = Pen(im, P * SS)
    pn.rect(20, 20, 280, 420, (40, 40, 50), INK, 8, r=30)
    pn.rect(38, 50, 262, 390, (170, 220, 255), None, 0, r=10)
    sub = Image.new("RGBA", im.size, (0, 0, 0, 0))
    im2 = down(im)
    return im2


@lru_cache(1)
def coma_inset():
    s = 2.0
    im = Image.new("RGBA", (int(460 * s), int(460 * s)), (0, 0, 0, 0))
    pn = Pen(im, s)
    pn.ell(230, 230, 215, 215, (220, 234, 240), INK, 12)
    put_person_on(im, 230 * s, 230 * s, s, r=70, hair="neat", hc=HAIR["son"], outfit="gown", blink=True,
                  tube=True, mouth="flat")
    pn.rect(40, 300, 420, 470, WHITE, INK, 9, r=30)
    pn.rect(40, 300, 420, 340, (176, 214, 236), INK, 9, r=20)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse([12 * s, 12 * s, 448 * s, 448 * s], fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    ImageDraw.Draw(out).ellipse([10 * s, 10 * s, 450 * s, 450 * s], outline=INK, width=int(12 * s))
    return out.resize((int(460 * P), int(460 * P)), Image.LANCZOS)


def put_person_on(img, x, y, scale, **sp):
    """Paste a character into an arbitrary-scale image (x, y in that image's px)."""
    r = sp["r"]
    k = r * scale * 2
    ext = (4.6, 2.9, 4.6, 7.0)
    im = Image.new("RGBA", (int((ext[0] + ext[2]) * k), int((ext[1] + ext[3]) * k)), (0, 0, 0, 0))
    draw_person(Pen(im, k, ext[0] * k, ext[1] * k), sp)
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    img.alpha_composite(im, (int(x - ext[0] * r * scale), int(y - ext[1] * r * scale)))


def scene_waiting(sc, lt, dur):
    base = wait_bg().copy()
    pn = Pen(base, P)
    a = math.radians(int(lt + 20) * 6 - 90)
    pn.line([(850, 300), (850 + 90 * math.cos(a), 300 + 90 * math.sin(a))], (220, 40, 40), 5)
    pn.line([(850, 300), (850, 230)], INK, 9)
    pn.line([(850, 300), (900, 300)], INK, 9)
    pn.ell(850, 300, 12, 12, INK)
    t_m = wt(sc, "mutter")
    look_side = lt > t_m
    put_person(base, 330, 1000, r=130, hair="messy", hc=HAIR["you"], outfit="scrubs", brow="worried",
               mouth="flat", pupil=0.85, look=(0.9, 0.2) if look_side else (0, 0.4), bags=True, stubble=True,
               sweat=lt > t_m + 0.6, blink=blink_at(lt, 3.4, 0.9))
    put_person(base, 760, 1010, r=130, hair="bun", hc=HAIR["mom"], outfit="cardigan", brow="sad",
               mouth="wobble", look=(0, 0.8), tears=True, blink=blink_at(lt, 2.8, 2.0),
               arms=[[(-1.1, 1.5), (-0.9, 2.7), (-0.25, 2.55)], [(1.1, 1.5), (0.9, 2.7), (0.35, 2.6)]])
    ph = phone_img()
    base.alpha_composite(ph, (int(760 * P - ph.width / 2), int(1250 * P)))
    put_person(base, 760, 1335, r=32, hair="neat", hc=HAIR["son"], outfit="hoodie", brow="happy",
               mouth="grin")
    pc = Pen(base, P)
    for sx in (-1, 1):
        pc.ell(760 + sx * 70, 1590, 28, 28, SKIN, INK, 7)
    t_k = wt(sc, "koma") - 0.35
    if lt > t_k:
        k = ease_back((lt - t_k) / 0.35)
        ci = coma_inset()
        paste_center(base, ci, 790 * P, 560 * P, k)
    u = lt / dur
    return camera(base, lerp(1.02, 1.16, ease((u - 0.3) / 0.7)), 545, lerp(960, 900, u))


# ---------------------------------------------------------------- 9 look (close-ups)
@lru_cache(2)
def closeup_bg(cold):
    top, bot = ((150, 180, 200), (80, 100, 120)) if cold else ((40, 40, 56), (16, 16, 24))
    return vgrad(PW, PH, top, bot).convert("RGBA")


def scene_look(sc, lt, dur):
    t2 = wt(sc, "und") - 0.05
    if lt < t2:
        base = closeup_bg(True).copy()
        put_person(base, 540, 900, r=330, hair="bun", hc=HAIR["mom"], outfit="cardigan", brow="sad",
                   mouth="wobble", look=(0, 0.05), tearpool=True, blink=False)
        u = lt / t2
        pn = Pen(base, P)
        ty = 900 + 330 * (0.3 + u * 0.75)
        pn.line([(540 - 0.33 * 330, 900 + 0.3 * 330), (540 - 0.36 * 330, ty)], TEAR, 16)
        pn.ell(540 - 0.36 * 330, ty + 10, 18, 26, TEAR, INK, 4)
        return camera(base, lerp(1.0, 1.2, ease(u)), 540, lerp(960, 900, u))
    base = closeup_bg(False).copy()
    u = (lt - t2) / (dur - t2)
    jx, jy = jitter(int(lt * FPS), 2.5)
    put_person(base, 540 + jx, 900 + jy, r=330, hair="messy", hc=HAIR["you"], outfit="scrubs",
               brow="worried", mouth="wobble", pupil=0.55, sweat=True, bags=True, stubble=True,
               blink=blink_at(lt, 2.2, 0.0))
    pn = Pen(base, P)
    dy = (u * 400) % 400
    pn.poly([(820, 520 + dy), (800, 560 + dy), (820, 580 + dy), (840, 560 + dy)], TEAR, INK, 4)
    return camera(base, lerp(1.05, 1.3, ease(u)), 540, 880)


# ---------------------------------------------------------------- 10 question (diagonal split)
SPLIT_TOP, SPLIT_BOT = 640, 440


@lru_cache(1)
def question_plate():
    s = PW * SS / 1080
    warm = vgrad(PW * SS, PH * SS, (255, 220, 150), (232, 150, 70)).convert("RGBA")
    cold = vgrad(PW * SS, PH * SS, (120, 150, 200), (40, 56, 100)).convert("RGBA")
    mask = Image.new("L", warm.size, 0)
    ImageDraw.Draw(mask).polygon([(SPLIT_TOP * s, 0), (PW * SS, 0), (PW * SS, PH * SS), (SPLIT_BOT * s, PH * SS)],
                                 fill=255)
    base = warm.copy()
    base.paste(cold, (0, 0), mask)
    base = down(base)
    pn = Pen(base, P)
    # left: brother saving lives
    pn.rect(-40, 1060, 560, 1300, WHITE, INK, 8, r=30)
    put_person(base, 270, 620, r=110, hair="neat", hc=HAIR["bro"], outfit="coat", brow="happy", mouth="grin",
               look=(-0.6, 0.6))
    put_person(base, 170, 960, r=82, hair="kid", hc=(120, 80, 50), outfit="gown", brow="happy", mouth="grin",
               build=0.95, blush=True)
    pn.rect(-40, 1080, 520, 1400, (176, 214, 236), INK, 8, r=30)
    # right: mother at the bed of her son in coma
    put_person(base, 860, 650, r=105, hair="bun", hc=HAIR["mom"], outfit="cardigan", brow="sad",
               mouth="wobble", tears=True, look=(-0.2, 0.8))
    pn.rect(600, 960, 1120, 1130, WHITE, INK, 8, r=30)
    put_person(base, 900, 1010, r=78, hair="neat", hc=HAIR["son"], outfit="gown", blink=True, tube=True,
               mouth="flat")
    pn.rect(600, 1110, 1120, 1400, (176, 214, 236), INK, 8, r=30)
    pn.rect(1000, 760, 1100, 880, (30, 40, 50), INK, 6, r=8)
    # split line
    pn.line([(SPLIT_TOP, -20), (SPLIT_BOT, 1940)], INK, 14)
    pn.line([(SPLIT_TOP, -20), (SPLIT_BOT, 1940)], WHITE, 5)
    return base


@lru_cache(2)
def label_img(text, col):
    f = font(F_BLACK, 52)
    tw = int(f.getlength(text))
    im = Image.new("RGBA", (tw + 90, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 16, im.width - 2, im.height - 2), 30, fill=(0, 0, 0, 110))
    d.rounded_rectangle((4, 6, im.width - 12, im.height - 12), 30, fill=col, outline=INK, width=7)
    d.text((im.width / 2 - 4, im.height / 2 - 4), text, font=f, fill=INK, anchor="mm")
    return im


def scene_question(sc, lt, dur):
    base = question_plate().copy()
    pn = Pen(base, P)
    # heart monitor
    ph = (lt * 1.1) % 1
    pts = []
    for i in range(30):
        x = 1008 + i * 3
        u = (i / 30 - ph) % 1
        y = 830 - (40 if 0.45 < u < 0.5 else (-20 if 0.5 < u < 0.55 else 0))
        pts.append((x, y))
    pn.line(pts, (80, 255, 120), 4)
    # hearts on the warm side
    for i in range(4):
        u = (lt * 0.4 + i / 4) % 1
        x, y = 80 + i * 110, 900 - u * 500
        a = int(255 * (1 - u))
        pn.ell(x - 14, y, 18, 18, (240, 70, 90, a))
        pn.ell(x + 14, y, 18, 18, (240, 70, 90, a))
        pn.poly([(x - 31, y + 6), (x + 31, y + 6), (x, y + 40)], (240, 70, 90, a))
    t_oder = wt(sc, "oder")
    t_q = wt(sc, "deckst") - 0.1
    conflicted = lt > t_q
    put_person(base, 540, 1230, r=140, hair="messy", hc=HAIR["you"], outfit="hoodie",
               brow="worried", mouth="wobble" if conflicted else "flat", pupil=0.75,
               look=(-0.8, -0.4) if lt < t_oder else ((0.8, -0.4) if lt < t_q else (0, 0)),
               sweat=conflicted, bags=True, stubble=True, blink=blink_at(lt, 3.0, 0.7))
    if lt < t_oder:
        k = ease(lt / 0.6)
        img = camera(base, lerp(1.0, 1.3, k), lerp(540, 330, k), lerp(960, 820, k))
        dim = "right"
    elif lt < t_q:
        k = ease((lt - t_oder) / 0.6)
        img = camera(base, 1.3, lerp(330, 760, k), 820)
        dim = "left"
    else:
        k = ease((lt - t_q) / 0.7)
        img = camera(base, lerp(1.3, 1.0, k), lerp(760, 540, k) + 12 * math.sin(lt * 2.2) * k,
                     lerp(820, 960, k))
        dim = None
    if dim and lt > 0.3:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        if dim == "right":
            d.polygon([(W * 0.72, 0), (W, 0), (W, H), (W * 0.5, H)], fill=(0, 0, 10, 120))
        else:
            d.polygon([(0, 0), (W * 0.55, 0), (W * 0.38, H), (0, H)], fill=(0, 0, 10, 120))
        img.alpha_composite(ov)
    if lt > t_q:
        k1 = ease_back((lt - t_q - 0.25) / 0.35)
        k2 = ease_back((lt - t_q - 0.55) / 0.35)
        paste_center(img, label_img("1 · DECKEN", (255, 214, 90)), 270, 420, k1)
        paste_center(img, label_img("2 · WAHRHEIT", (150, 200, 255)), 810, 420, k2)
    return img


SCENE_FN = {"crash": scene_crash, "prison": scene_prison, "contrast": scene_contrast, "door": scene_door,
            "mistake": scene_mistake, "plea": scene_plea, "stakes": scene_stakes, "waiting": scene_waiting,
            "look": scene_look, "question": scene_question}


# ====================================================================== frame
def scene_at(t):
    for sc in TL:
        if t < sc["start"] + sc["dur"]:
            return sc
    return TL[-1]


@lru_cache(1)
def cta_img():
    im = Image.new("RGBA", (980, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 20, 976, 296), 36, fill=(0, 0, 0, 120))
    d.rounded_rectangle((6, 8, 962, 282), 36, fill=YEL, outline=INK, width=9)
    d.text((484, 100), "Was würdest DU tun?", font=font(F_BLACK, 56), fill=INK, anchor="mm")
    d.text((484, 196), "Schreib 1 oder 2 in die Kommentare!", font=font(F_BOLD, 38), fill=INK, anchor="mm")
    return im


def render_frame(i):
    t = i / FPS
    sc = scene_at(t)
    lt = t - sc["start"]
    img = SCENE_FN[sc["key"]](sc, lt, sc["dur"])
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    if lt < 0.2 and sc is not TL[0]:  # cut punch-in
        p = 1 + 0.07 * (1 - ease_out(lt / 0.2))
        big = img.resize((int(W * p), int(H * p)), Image.BILINEAR)
        img = big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W,
                        (big.height - H) // 2 + H))
    img.alpha_composite(vignette_img())
    draw_title(img, sc, lt)
    speech_end = sc["words"][-1]["end"] + 0.4
    if sc["key"] == "question" and lt > speech_end:
        k = ease_back((lt - speech_end) / 0.4)
        paste_center(img, cta_img(), W / 2, 1640, 0.5 + 0.5 * k, clamp01((lt - speech_end) / 0.15))
    else:
        draw_captions(img, sc, lt, y=1470 if sc["key"] != "question" else 1610)
    # progress bar
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, int(W * t / TOTAL), 10), fill=YEL)
    return img.convert("RGB").tobytes()


# ====================================================================== sound design
def env(n, a, dcy):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / dcy)


def bandnoise(n, lo, hi, rng):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


def tone(freq, dur, dcy=0.4, harm=(1, 0.5, 0.25), a=0.004):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(h * np.sin(2 * np.pi * freq * (k + 1) * t) for k, h in enumerate(harm))
    return s * env(n, a, dcy)


def piano(freq, dur=2.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(4 * np.pi * freq * t) * np.exp(-t * 3)
         + 0.2 * np.sin(6 * np.pi * freq * t) * np.exp(-t * 5))
    return s * env(n, 0.005, 0.9)


def reverb(x, rng, sec=1.6, wet=0.35):
    n = int(sec * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 3.5)
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    nf = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return x * (1 - wet) + y * wet * 3


def music(total, mute_from, mute_to, swell_at):
    rng = np.random.default_rng(5)
    n = int(total * SR) + SR
    out = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731
    chords = [(57, [69, 72, 76]), (53, [69, 72, 77]), (48, [67, 72, 76]), (52, [68, 71, 76])]  # Am F C E
    beat = 60 / 74
    t, i = 0.0, 0
    while t < total:
        bar, step = divmod(i, 8)
        root, notes = chords[bar % 4]
        vol = 1.0
        if mute_from - 0.4 < t < mute_to:
            vol = 0.0
        if vol:
            s0 = int(t * SR)
            arp = [notes[0], notes[1], notes[2], notes[1] + 12 if step == 3 else notes[1]][step % 4]
            seg = piano(hz(arp)) * 0.32
            if step == 0:
                seg = seg + piano(hz(root - 12), 3.5)[:len(seg)] * 0.55
                if t > swell_at:
                    seg = seg + piano(hz(root - 24), 3.5)[:len(seg)] * 0.6
            seg = seg[:max(0, n - s0)]
            out[s0:s0 + len(seg)] += seg
        t += beat / 2
        i += 1
    return reverb(out, rng)


def build_audio():
    rng = np.random.default_rng(11)
    n = int((TOTAL + 1) * SR)
    sfx = np.zeros(n)

    def put(sig, t, g=1.0):
        i = int(max(0, t) * SR)
        sig = sig[:max(0, n - i)]
        sfx[i:i + len(sig)] += sig * g

    S = {sc["key"]: sc for sc in TL}

    def T(key, word=None, occ=0):
        sc = S[key]
        return sc["start"] + (wt(sc, word, occ) if word else 0)

    for sc in TL[1:]:
        put(bandnoise(int(0.35 * SR), 300, 4000, rng) * np.sin(np.linspace(0, np.pi, int(0.35 * SR))) ** 2,
            sc["start"] - 0.2, 0.18)
    # crash
    put(bandnoise(int(0.9 * SR), 40, 3000, rng) * env(int(0.9 * SR), 0.002, 0.18), 0.0, 0.9)
    put(tone(55, 0.6, 0.2, (1, 0.3)), 0.0, 0.9)
    for k in range(9):
        put(tone(rng.uniform(2500, 5200), 0.25, 0.06, (1,)), 0.08 + k * 0.05 + rng.uniform(0, 0.03), 0.12)
    rain_n = int(S["crash"]["dur"] * SR)
    put(bandnoise(rain_n, 1500, 9000, rng) * np.minimum(1, np.linspace(3, 0, rain_n)), 0.0, 0.12)
    for k in range(int(S["crash"]["dur"] / 0.45)):
        put(tone(760 if k % 2 else 980, 0.42, 0.5, (1, 0.2)) * 0.5, 0.3 + k * 0.45, 0.05)
    # prison door
    t0 = T("prison")
    put(tone(48, 0.8, 0.25, (1, 0.4)), t0, 0.8)
    for f in (311, 523, 799, 1170):
        put(tone(f, 1.4, 0.5, (1,)), t0, 0.06)
    # stamps / applause / badge
    for w in ("vorbestraft", "arbeit"):
        put(tone(70, 0.3, 0.08, (1, 0.4)) + bandnoise(int(0.3 * SR), 100, 2000, rng) * env(int(0.3 * SR), 0.001, 0.03),
            T("contrast", w) + 0.12, 0.7)
    ta = T("contrast", "chirurg")
    clap = np.zeros(int(1.8 * SR))
    for k in range(70):
        s = int(rng.uniform(0, 1.7) * SR)
        c = bandnoise(int(0.03 * SR), 800, 6000, rng) * env(int(0.03 * SR), 0.0005, 0.008)
        clap[s:s + len(c)] += c
    put(clap * np.linspace(1, 0.2, len(clap)), ta, 0.35)
    put(tone(1318, 0.8, 0.3, (1, 0.3)) + tone(1760, 0.8, 0.3, (1,)) * 0.6, T("contrast", "job") + 0.05, 0.2)
    # doorbell
    td = T("door")
    put(tone(659, 1.2, 0.5, (1, 0.3, 0.1)), td + 0.02, 0.3)
    put(tone(523, 1.4, 0.6, (1, 0.3, 0.1)), td + 0.45, 0.3)
    # OR monitor beeps + file slam
    tm = T("mistake")
    tf = tm + wt(S["mistake"], "jetzt") - 0.1
    k = 0
    while tm + k * 0.55 < tf:
        put(tone(1000, 0.12, 0.05, (1,)), tm + k * 0.55, 0.12)
        k += 1
    put(tone(60, 0.5, 0.12, (1, 0.5)) + bandnoise(int(0.5 * SR), 50, 1500, rng) * env(int(0.5 * SR), 0.001, 0.05),
        tf + 0.22, 0.8)
    put(tone(70, 0.3, 0.08, (1, 0.4)), T("mistake", "akte") + 0.15, 0.7)
    # plea: low drone
    tp = T("plea")
    dn = int(S["plea"]["dur"] * SR)
    tt = np.arange(dn) / SR
    put((np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)) * np.sin(np.linspace(0, np.pi, dn)),
        tp, 0.08)
    # cracks + reveal boom
    tv = T("stakes", "verliert")
    for k in range(12):
        put(bandnoise(int(0.04 * SR), 1000, 8000, rng) * env(int(0.04 * SR), 0.0005, 0.01),
            tv + k * 0.075 + rng.uniform(0, 0.03), 0.4)
    put(tone(45, 1.5, 0.5, (1, 0.3)), T("stakes", "hunderte") - 0.3, 0.5)
    # clock ticks in the waiting room
    tw = T("waiting")
    for k in range(int(S["waiting"]["dur"]) + 1):
        put(tone(2200 if k % 2 else 1700, 0.04, 0.008, (1,)), tw + 0.3 + k, 0.3)
    # heartbeat
    tl_ = T("look")
    for k in range(6):
        b = tl_ + 0.1 + k * 0.78
        put(tone(50, 0.25, 0.07, (1, 0.5)), b, 0.9)
        put(tone(46, 0.25, 0.07, (1, 0.5)), b + 0.2, 0.6)
    # question: boom on "deckst"
    tq = T("question", "deckst") - 0.1
    put(tone(40, 2.0, 0.7, (1, 0.4, 0.1)), tq, 0.7)
    put(bandnoise(int(0.8 * SR), 200, 6000, rng) * np.linspace(0, 1, int(0.8 * SR)) ** 2, tq - 0.8, 0.12)
    mus = music(TOTAL, S["waiting"]["start"], S["question"]["start"], S["question"]["start"])
    mix = np.zeros(n)
    mix[:len(sfx)] += sfx * 0.6
    m = mus[:n]
    mix[:len(m)] += m * 0.11
    fade = np.ones(n)
    fl = int(0.8 * SR)
    fe = int((TOTAL - 0.1) * SR)
    fade[fe - fl:fe] = np.linspace(1, 0, fl)
    fade[fe:] = 0
    write_wav(BUILD / "bed.wav", mix * fade)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(BUILD / "voice.wav"), "-i", str(BUILD / "bed.wav"),
                    "-filter_complex",
                    "[1:a]volume=1.0[b];[0:a]apad[v];[v][b]amix=inputs=2:normalize=0:duration=longest,"
                    f"atrim=0:{TOTAL:.3f},loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), "-ac", "2", str(BUILD / "mix.wav")], check=True)


def main():
    prep_audio()
    init()
    nfr = int(math.ceil(TOTAL * FPS))
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        (BUILD / "stills").mkdir(exist_ok=True)
        for tt in [float(x) for x in sys.argv[2:]]:
            Image.frombytes("RGB", (W, H), render_frame(int(tt * FPS))).save(BUILD / "stills" / f"t{tt:05.1f}.png")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "times":
        for sc in TL:
            print(f'{sc["start"]:6.2f} {sc["dur"]:5.2f} {sc["key"]}')
        print("total", round(TOTAL, 2))
        return
    build_audio()
    out = ROOT / os.environ.get("VIDEO_OUT", "bruder-folge1.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(BUILD / "mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
           "-t", f"{nfr / FPS:.3f}", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(nfr), chunksize=4)):
            ff.stdin.write(buf)
            if i % 150 == 0:
                print(f"frame {i}/{nfr}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out, f"{nfr / FPS:.2f}s")


if __name__ == "__main__":
    main()
