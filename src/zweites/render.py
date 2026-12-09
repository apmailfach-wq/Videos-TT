"""EIN ZWEITES MAL – cinematic 2D moral-dilemma short for TikTok (max 58 s).

Voices: ElevenLabs (eleven_v3) – Thomas (narrator), Jakob (brother), Sabine (mother); files in build/zweites/el/.
python3 render.py               -> ../../ein-zweites-mal.mp4
python3 render.py times         -> shot list
python3 render.py preview 1 9   -> stills in build/zweites/stills/
"""
import json, math, os, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from chars import U, bez, mix, portrait, put, shade  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "zweites"
EL = BUILD / "el"
W, H, FPS, SR = 1080, 1920, 30, 48000
MAXLEN = 57.8
F_SUB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SUB_I = "/usr/share/fonts/opentype/inter/Inter-BoldItalic.otf"
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_HAND = str(ROOT / "fonts" / "Caveat_700Bold.ttf")

SEGS = [  # key, ElevenLabs generation id, role, silence before
    ("n1", "rn7f8XnkCcIjB1ktghs2", "nar", 0.35),
    ("n2", "6oZ5Vk7aXZ3gxnJGmcOw", "nar", 0.2),
    ("n3", "Bwwx0PiW1yvazL4Mifof", "nar", 0.15),
    ("n4", "HnNnTOJHYUCvfBRFKBXf", "nar", 0.2),
    ("bro", "aRy8pkBzXqm3jNJnRIAd", "dia", 0.25),
    ("n5", "81yNXzmc03Jix26y9E7s", "nar", 0.45),
    ("mom", "0olPo1REp9sDclkYnPCa", "dia", 0.6),
    ("n7a", "jL5j1iSB2n6lLDV7cvKw", "nar", 0.85),
    ("n7b", "hCsa6EZYExM6UW9PWoVV", "nar", 0.25),
]
END_HOLD = 1.4
DROP = {"n7a": [(8, 12)]}   # ", um deinen Bruder zu retten" (already said in the hook)
TEMPO_DIA = 1.04
CAP = {"nar": 0.26, "dia": 0.42}


@lru_cache(None)
def font(p, s):
    return ImageFont.truetype(p, s)


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


# ====================================================================== audio prep
def decode(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar",
                                   str(SR), "-"])
    return np.frombuffer(raw, np.float32).copy()


def write_wav(path, x, ch=1):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32000).astype(np.int16).tobytes())


def tempo(x, t):
    if abs(t - 1) < 1e-3:
        return x
    a, b = BUILD / "_t_in.wav", BUILD / "_t_out.wav"
    write_wav(a, x)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(a), "-af", f"atempo={t:.4f}", str(b)], check=True)
    return decode(b)


def squeeze(gid, cap, drop=()):
    """Trim/shorten silences (by energy) to `cap`, optionally drop word ranges; returns audio + remapped words."""
    a = decode(EL / f"{gid}.mp3")
    allw = json.loads((EL / f"{gid}.json").read_text())["words"]
    cut = []
    for i0, i1 in drop:   # remove words i0..i1 (inclusive) incl. their following pause
        nxt = allw[i1 + 1]["start"] if i1 + 1 < len(allw) else len(a) / SR
        cut.append((allw[i0]["start"] - 0.02, nxt - 0.02))
    words = [dict(w) for j, w in enumerate(allw) if "[" not in w["text"] and "]" not in w["text"]
             and w["text"].strip("…. ") != "" and not any(i0 <= j <= i1 for i0, i1 in drop)]
    for i0, i1 in drop:
        prev = [w for w in words if w["end"] <= allw[i0]["start"] + 0.01]
        if prev and prev[-1]["text"].endswith(","):
            prev[-1]["text"] = prev[-1]["text"][:-1] + "."
    for j, w in enumerate(allw[:-1]):     # an ellipsis after a word ends its sentence for the subtitles
        if allw[j + 1]["text"] == "…":
            for x in words:
                if x["start"] == w["start"] and not x["text"].endswith("…"):
                    x["text"] += " …"
    hop = int(0.01 * SR)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, mode="same"))[::hop]
    thr = rms.max() * 0.035
    sil = rms < thr
    for c0, c1 in cut:
        sil[int(c0 * 100):int(c1 * 100)] = True
    keep_mask = np.ones(len(sil), bool)
    i = 0
    first = next(j for j in range(len(sil)) if not sil[j])
    last = len(sil) - 1 - next(j for j in range(len(sil)) if not sil[::-1][j])
    keep_mask[:max(0, first - 4)] = False
    keep_mask[last + 15:] = False
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            forced = any(c0 * 100 <= i + 1 and j - 1 <= c1 * 100 + 1 for c0, c1 in cut)
            c = 3 if forced else int(cap * 100)
            if j - i > c and i > first and j < last:
                keep_mask[i + c // 2:j - (c - c // 2)] = False
            i = j
        else:
            i += 1
    for c0, c1 in cut:   # make sure dropped words are gone even if not silent
        keep_mask[int(c0 * 100) + 2:int(c1 * 100) - 1] = False
    cum = np.concatenate([[0], np.cumsum(keep_mask)]) * 0.01

    def remap(t):
        return float(cum[min(len(cum) - 1, max(0, int(t * 100)))])

    segs, i = [], 0
    while i < len(keep_mask):
        if keep_mask[i]:
            j = i
            while j < len(keep_mask) and keep_mask[j]:
                j += 1
            seg = a[i * hop:j * hop].copy()
            f = min(len(seg) // 2, int(0.006 * SR))
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
            segs.append(seg)
            i = j
        else:
            i += 1
    out = np.concatenate(segs)
    ws = []
    for w in words:
        s0, e0 = remap(w["start"]), remap(w["end"])
        ws.append({"text": w["text"], "start": s0, "end": max(e0, s0 + 0.08)})
    return out, ws


def prep_audio():
    raw = {k: squeeze(g, CAP[r], DROP.get(k, ())) for k, g, r, _ in SEGS}
    nar = sum(len(raw[k][0]) / SR for k, _, r, _ in SEGS if r == "nar")
    dia = sum(len(raw[k][0]) / SR for k, _, r, _ in SEGS if r == "dia")
    fixed = sum(p for *_, p in SEGS) + END_HOLD
    tn = max(1.0, min(1.3, nar / (MAXLEN - fixed - dia / TEMPO_DIA)))
    track, segs, t = [], [], 0.0
    for k, g, r, pre in SEGS:
        x, words = raw[k]
        tp = tn if r == "nar" else TEMPO_DIA
        y = tempo(x, tp)
        track.append(np.zeros(int(pre * SR), np.float32))
        t += pre
        segs.append({"key": k, "role": r, "start": t, "dur": len(y) / SR,
                     "words": [{"text": w["text"], "start": t + w["start"] / tp, "end": t + w["end"] / tp}
                               for w in words]})
        track.append(y)
        t += len(y) / SR
    track.append(np.zeros(int(END_HOLD * SR), np.float32))
    v = np.concatenate(track)
    write_wav(BUILD / "voice_raw.wav", v)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(BUILD / "voice_raw.wav"), "-af",
                    "highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-15:TP=-1.5:LRA=7",
                    "-ar", str(SR), "-ac", "1", str(BUILD / "voice.wav")], check=True)
    total = len(v) / SR
    # mouth envelope for dialogue (per video frame)
    env = np.zeros(int(total * FPS) + 2)
    for s in segs:
        if s["role"] != "dia":
            continue
        i0 = int(s["start"] * SR)
        n = int(s["dur"] * SR)
        seg = v[i0:i0 + n]
        hop = SR // FPS
        for f in range(n // hop):
            env[int(s["start"] * FPS) + f] = float(np.sqrt(np.mean(seg[f * hop:(f + 1) * hop] ** 2)))
    env = env / (env.max() + 1e-9)
    tl = {"segs": segs, "total": total, "tempo_nar": tn, "mouth": env.tolist()}
    (BUILD / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False))
    return tl


TL = {}
SEG = {}
SHOTS = []


def init():
    global TL, SEG, SHOTS
    TL = json.loads((BUILD / "timeline.json").read_text())
    SEG = {s["key"]: s for s in TL["segs"]}
    SHOTS = build_shots()


def norm(w):
    return "".join(c for c in w.lower() if c.isalnum())


def T(key, word=None, occ=0, end=False):
    s = SEG[key]
    if word is None:
        return s["start"] + (s["dur"] if end else 0)
    n = 0
    for w in s["words"]:
        if norm(w["text"]) == norm(word):
            if n == occ:
                return w["end"] if end else w["start"]
            n += 1
    raise KeyError((key, word))


# ====================================================================== drawing helpers
def canvas(col=(0, 0, 0)):
    return Image.new("RGBA", (W, H), tuple(col) + (255,))


def pen(im, k=1.0):
    p = U((1, 1), k, 0, 0)
    p.im, p.d = im, ImageDraw.Draw(im)
    return p


def vgrad(top, bot, w=W, h=H, power=1.0):
    t = (np.linspace(0, 1, h) ** power)[:, None, None]
    arr = np.array(top)[None, None] * (1 - t) + np.array(bot)[None, None] * t
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8), "RGB").convert("RGBA")


def glow(im, x, y, r, col, a=1.0, power=2.0):
    x0, y0 = int(max(0, x - r)), int(max(0, y - r))
    x1, y1 = int(min(im.width, x + r)), int(min(im.height, y + r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r
    al = (np.clip(1 - d, 0, 1) ** power * a * 255).astype(np.uint8)
    lay = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    lay[..., :3] = col
    lay[..., 3] = al
    im.alpha_composite(Image.fromarray(lay, "RGBA"), (x0, y0))


def blur(im, r):
    return im.filter(ImageFilter.GaussianBlur(r))


def bokeh(im, rng, n, cols, rmin, rmax, area, alpha=110):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = rng.uniform(area[0], area[2]), rng.uniform(area[1], area[3])
        r = rng.uniform(rmin, rmax)
        c = cols[int(rng.integers(len(cols)))]
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(c) + (alpha,))
    im.alpha_composite(blur(lay, 6))


def hand(p, x, y, s, curl, skin, rot=0.0, side=1, sleeve=None):
    """Back-of-hand view, fingers up at rot=0; s = palm width in px; curl 0 open .. 1 fist; side flips the thumb."""
    ss = 2
    k = s * ss
    size = int(4.0 * k)
    c = size / 2
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    dark = shade(skin, 0.74)
    P_ = lambda u, v: (c + u * side * k, c + v * k)  # noqa: E731

    def capsule(pts, w, col):
        q = [P_(*a) for a in pts]
        ww = int(w * k)
        d.line(q, fill=col, width=ww, joint="curve")
        for qx, qy in q:
            d.ellipse([qx - ww / 2, qy - ww / 2, qx + ww / 2, qy + ww / 2], fill=col)

    if sleeve:
        sc = tuple(sleeve)
        d.polygon([P_(-0.52, 0.5), P_(0.52, 0.5), P_(0.62, 1.9), P_(-0.62, 1.9)], fill=shade(sc, 0.7))
        d.polygon([P_(-0.48, 0.55), P_(0.48, 0.55), P_(0.58, 1.9), P_(-0.58, 1.9)], fill=sc)
        d.polygon([P_(-0.5, 0.5), P_(0.5, 0.5), P_(0.52, 0.66), P_(-0.52, 0.66)], fill=shade(sc, 0.82))
    else:
        capsule([(0, 0.5), (0, 1.3)], 0.62, dark)
        capsule([(0, 0.5), (0, 1.3)], 0.56, skin)
    palm = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        ca, sa = math.cos(a), math.sin(a)
        palm.append((0.5 * math.copysign(abs(ca) ** 0.65, ca), 0.12 + 0.5 * math.copysign(abs(sa) ** 0.8, sa)))
    d.polygon([P_(u * 1.06, v * 1.04) for u, v in palm], fill=dark)
    d.polygon([P_(*q) for q in palm], fill=skin)
    # thumb
    tc = curl
    t0 = (-0.42, 0.3)
    t1 = (lerp(-0.78, -0.5, tc), lerp(0.0, 0.05, tc))
    t2 = (lerp(-0.92, -0.12, tc), lerp(-0.32, -0.05, tc))
    capsule([t0, t1, t2], 0.27, dark)
    capsule([t0, t1, t2], 0.22, skin)
    # fingers
    for i, (bx, L) in enumerate(zip((-0.33, -0.11, 0.11, 0.33), (0.62, 0.72, 0.68, 0.52))):
        c1, c2, c3 = curl * 1.57, curl * 1.75, curl * 1.2
        p0 = (bx, -0.34)
        p1 = (bx + 0.01 * i * (1 - curl), p0[1] - L * 0.45 * math.cos(c1))
        p2 = (p1[0], p1[1] - L * 0.3 * math.cos(c1 + c2))
        p3 = (p2[0], p2[1] - L * 0.25 * math.cos(c1 + c2 + c3))
        w = 0.205 if i in (1, 2) else 0.19
        capsule([p0, p1, p2, p3], w + 0.05, dark)
        capsule([p0, p1, p2, p3], w, skin)
        if curl > 0.45:
            kx, ky = P_(p1[0], p1[1])
            r = w * k * 0.42
            d.ellipse([kx - r, ky - r, kx + r, ky + r], fill=mix(skin, (255, 236, 226), 0.35 * curl))
        else:
            nx, ny = P_(p3[0], p3[1] - 0.03)
            r = w * k * 0.32
            d.ellipse([nx - r, ny - r * 1.2, nx + r, ny + r * 1.2], fill=mix(skin, (255, 230, 226), 0.45))
        d.line([P_(bx - 0.06, p0[1] + 0.12), P_(bx + 0.06, p0[1] + 0.12)], fill=shade(skin, 0.85),
               width=max(1, int(0.02 * k)))
    # soft side shading (light from the left)
    alpha = lay.getchannel("A")
    grad = Image.linear_gradient("L").rotate(90 if side > 0 else -90).resize(lay.size)
    grad = grad.point(lambda v: int(v * 0.38))
    sh = Image.new("RGBA", lay.size, (40, 20, 30, 255))
    lay2 = lay.copy()
    lay2.paste(sh, (0, 0), ImageChops.multiply(alpha, grad))
    lay2.putalpha(alpha)
    lay2 = lay2.rotate(-math.degrees(rot), resample=Image.BICUBIC)
    lay2 = lay2.resize((size // ss, size // ss), Image.LANCZOS)
    p.im.alpha_composite(lay2, (int(x - lay2.width / 2), int(y - lay2.height / 2)))


def blink(t, period=3.7, seed=0.0):
    return 1.0 if ((t + seed) % period) < 0.11 else 0.0


def mouth_at(t):
    env = TL["mouth"]
    i = int(t * FPS)
    v = env[i] if 0 <= i < len(env) else 0
    for q in (0.8, 0.5, 0.25):
        if v > q * 0.85:
            return {0.8: 0.9, 0.5: 0.6, 0.25: 0.3}[q]
    return 0.0


def breathe(t, amp=3.0):
    return amp * math.sin(t * 2 * math.pi * 0.25)


def shake(t, amp, seed=1):
    rng = np.random.default_rng(int(t * FPS) * 7 + seed)
    return rng.uniform(-amp, amp), rng.uniform(-amp, amp)


# ====================================================================== backgrounds
@lru_cache(1)
def bg_gate():
    im = vgrad((8, 12, 20), (28, 34, 46))
    p = pen(im)
    p.d.rectangle([0, 330, W, 1520], fill=(54, 58, 64))
    rng = np.random.default_rng(1)
    st = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(st)
    for _ in range(40):
        x, y = rng.uniform(0, W), rng.uniform(340, 1500)
        ds.ellipse([x - 60, y, x + 60, y + rng.uniform(80, 300)], fill=(20, 22, 26, 60))
    im.alpha_composite(blur(st, 14))
    for x in range(0, W, 180):
        p.d.line([(x, 330), (x, 1520)], fill=(44, 48, 54), width=4)
    for i in range(14):  # barbed wire coils
        cx = i * 82 + 20
        p.d.ellipse([cx - 52, 250, cx + 52, 350], outline=(90, 94, 100), width=4)
    p.d.line([(0, 300), (W, 300)], fill=(70, 74, 80), width=5)
    p.d.rectangle([120, 520, 960, 1520], fill=(26, 28, 32))  # gate opening (dark interior)
    p.d.rectangle([0, 1520, W, H], fill=(16, 18, 22))
    sl = Image.new("RGBA", im.size, (0, 0, 0, 0))  # floodlight cone
    ImageDraw.Draw(sl).polygon([(170, 220), (230, 220), (900, 1920), (-200, 1920)], fill=(200, 220, 255, 34))
    im.alpha_composite(blur(sl, 30))
    glow(im, 200, 215, 260, (220, 235, 255), 0.9, 2.2)
    p.d.rectangle([160, 200, 240, 232], fill=(230, 240, 255))
    ref = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ref).rectangle([150, 1540, 260, 1920], fill=(180, 200, 240, 60))
    im.alpha_composite(blur(ref, 18))
    return im


def gate_leaves(im, gap):
    p = pen(im)
    lw = (840 - gap) / 2
    for x0, x1 in ((120, 120 + lw), (960 - lw, 960)):
        p.d.rectangle([x0, 520, x1, 1520], fill=(60, 64, 70))
        for x in np.arange(x0 + 40, x1, 70):
            p.d.line([(x, 520), (x, 1520)], fill=(44, 48, 54), width=6)
        for y in (640, 1000, 1360):
            p.d.rectangle([x0, y, x1, y + 26], fill=(70, 74, 80))
    if gap > 2:
        p.d.rectangle([540 - gap / 2, 520, 540 + gap / 2, 1520], fill=(150, 170, 190))
    p.d.rectangle([470, 560, 610, 610], fill=(200, 200, 190))
    p.d.text((540, 585), "JVA", font=font(F_BLACK, 34), fill=(40, 40, 44), anchor="mm")


@lru_cache(8)
def rain_layer(i, n=140, alpha=90, slant=12, ln=70):
    rng = np.random.default_rng(100 + i)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        d.line([(x, y), (x - slant, y + ln)], fill=(200, 215, 240, alpha), width=2)
    return lay


def rain(im, t, n=140, alpha=90):
    im.alpha_composite(rain_layer(int(t * FPS) % 6, n, alpha))


@lru_cache(1)
def bg_night_street():
    im = vgrad((6, 8, 16), (24, 26, 36))
    p = pen(im)
    p.d.rectangle([0, 1180, W, H], fill=(22, 24, 30))
    for x in (120, 520, 900):
        p.d.rectangle([x, 380, x + 140, 1180], fill=(16, 18, 26))
        for wy in range(420, 1150, 90):
            for wx in (x + 20, x + 80):
                if (wx * wy) % 7 < 3:
                    p.d.rectangle([wx, wy, wx + 30, wy + 40], fill=(90, 80, 50))
    rng = np.random.default_rng(5)
    bokeh(im, rng, 18, [(255, 170, 80), (255, 210, 140)], 12, 28, (0, 300, W, 1150), 90)
    return blur(im, 6)


@lru_cache(1)
def car_crash_img():
    im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    p = pen(im, 2)
    s = 2
    body = [(130, 1260), (160, 1150), (330, 1120), (430, 1010), (690, 1000), (820, 1100), (930, 1120),
            (980, 1090), (1000, 1160), (980, 1270), (900, 1300), (200, 1300)]
    p.d.polygon([(x * s, y * s) for x, y in body], fill=(110, 22, 24))
    p.d.polygon([(x * s, y * s) for x, y in [(160, 1150), (330, 1120), (820, 1100), (930, 1120), (960, 1160), (170, 1185)]],
                fill=(160, 40, 40))
    p.d.polygon([(x * s, y * s) for x, y in [(450, 1025), (560, 1020), (560, 1105), (380, 1110)]], fill=(30, 40, 56))
    p.d.polygon([(x * s, y * s) for x, y in [(580, 1020), (680, 1018), (790, 1100), (580, 1105)]], fill=(30, 40, 56))
    p.d.line([(x * s, y * s) for x, y in [(930, 1120), (955, 1140), (940, 1165), (975, 1180), (950, 1215)]],
             fill=(60, 10, 12), width=10)
    for cx in (300, 800):
        p.d.ellipse([(cx - 75) * s, (1220) * s, (cx + 75) * s, (1370) * s], fill=(12, 12, 14))
        p.d.ellipse([(cx - 38) * s, (1257) * s, (cx + 38) * s, (1333) * s], fill=(90, 94, 100))
    p.d.line([(1010 * s, 1320 * s), (985 * s, 820 * s), (930 * s, 560 * s)], fill=(70, 74, 82), width=40)
    p.d.ellipse([140 * s, 1150 * s, 190 * s, 1185 * s], fill=(255, 236, 190))
    return im.resize((W, H), Image.LANCZOS)


@lru_cache(1)
def bg_table():
    im = Image.new("RGBA", (W, H), (70, 44, 28, 255))
    p = pen(im)
    for y in range(-40, H, 150):
        p.d.rectangle([0, y, W, y + 6], fill=(52, 32, 20))
    rng = np.random.default_rng(2)
    for _ in range(120):
        y = rng.uniform(0, H)
        p.d.line([(0, y), (W, y + rng.uniform(-20, 20))], fill=(80, 52, 34), width=2)
    glow(im, 540, 820, 900, (255, 200, 130), 0.55, 1.6)
    # stethoscope
    p.d.line(bez((80, 1380), (300, 1700), (620, 1560), 30), fill=(40, 40, 46), width=22, joint="curve")
    p.d.ellipse([600, 1520, 700, 1610], fill=(170, 176, 186))
    p.d.ellipse([620, 1540, 680, 1590], fill=(120, 126, 136))
    return im


@lru_cache(1)
def polaroid():
    pw, ph = 640, 760
    im = Image.new("RGBA", (pw, ph), (244, 240, 228, 255))
    photo = vgrad((150, 186, 214), (196, 206, 196), 560, 560)
    pp = pen(photo)
    pp.d.rectangle([0, 330, 560, 560], fill=(120, 140, 110))
    pp.d.rectangle([40, 120, 300, 360], fill=(214, 206, 190))
    for x in range(60, 300, 50):
        pp.d.rectangle([x, 150, x + 25, 200], fill=(150, 170, 190))
    put(photo, 300, 230, who="du23", outfit="coat", expr="happy", r=105, look=(0, 0), stetho=True)
    photo = Image.blend(photo, Image.new("RGBA", photo.size, (230, 200, 150, 255)), 0.18)
    im.paste(photo, (40, 40))
    d = ImageDraw.Draw(im)
    d.text((pw / 2, 680), "Medizin, 3. Semester – bald Arzt!", font=font(F_HAND, 46), fill=(40, 40, 70), anchor="mm")
    sh = Image.new("RGBA", (pw + 60, ph + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([30, 36, pw + 30, ph + 36], fill=(0, 0, 0, 120))
    sh = blur(sh, 14)
    sh.alpha_composite(im, (30, 30))
    return sh.rotate(-5, expand=True, resample=Image.BICUBIC)


@lru_cache(2)
def bg_lobby(dark=False):
    im = vgrad((214, 228, 236), (172, 190, 204)) if not dark else vgrad((60, 74, 84), (30, 38, 46))
    p = pen(im)
    col = (240, 248, 252) if not dark else (90, 110, 120)
    for x in range(-40, W, 230):
        p.d.rectangle([x, 120, x + 200, 980], fill=col)
    p.d.rectangle([0, 1100, W, H], fill=(196, 204, 210) if not dark else (40, 48, 56))
    rng = np.random.default_rng(8)
    bokeh(im, rng, 14, [(255, 255, 255), (200, 230, 255)], 20, 46, (0, 100, 1080, 900), 120)
    if dark:
        p.d.ellipse([80, 520, 330, 1500], fill=(220, 226, 232))  # far white coat silhouette
        p.d.ellipse([150, 380, 260, 500], fill=(190, 160, 120))
    im = blur(im, 16)
    if not dark:
        p = pen(im)
        p.d.rectangle([500, 150, 1050, 250], fill=(40, 70, 110))
        p.d.text((775, 200), "NEUROCHIRURGIE", font=font(F_BLACK, 46), fill=(240, 246, 250), anchor="mm")
        im = blur(im, 2)
    return im


@lru_cache(1)
def glass_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, w_ in ((-200, 140), (260, 60), (700, 180)):
        d.polygon([(x0, H), (x0 + w_, H), (x0 + w_ + 700, 0), (x0 + 700, 0)], fill=(220, 236, 255, 26))
    d.rectangle([0, 0, 40, H], fill=(30, 36, 40, 200))
    return blur(lay, 3)


@lru_cache(2)
def bg_hall(cold=True):
    im = vgrad((70, 84, 80), (30, 36, 36)) if cold else vgrad((104, 78, 58), (40, 30, 24))
    p = pen(im)
    if cold:
        p.d.rectangle([380, 90, 700, 130], fill=(220, 240, 230))
        glow(im, 540, 110, 700, (200, 240, 220), 0.35, 1.5)
        p.d.rectangle([0, 1250, W, H], fill=(36, 34, 32))
        p.d.rectangle([820, 300, 1000, 1250], fill=(58, 48, 40))
    else:
        glow(im, 200, 500, 900, (255, 190, 120), 0.45, 1.5)
        p.d.rectangle([700, 300, 1080, 1300], fill=(80, 60, 46))
    return blur(im, 18)


@lru_cache(1)
def bg_door_frame():
    im = bg_hall(True).copy()
    p = pen(im)
    p.d.rectangle([0, 0, 170, H], fill=(36, 26, 20))
    p.d.rectangle([910, 0, W, H], fill=(36, 26, 20))
    p.d.rectangle([150, 0, 190, H], fill=(70, 52, 40))
    p.d.rectangle([890, 0, 930, H], fill=(70, 52, 40))
    return im


@lru_cache(1)
def kids_photo():
    fw, fh = 700, 560
    im = Image.new("RGBA", (fw, fh), (92, 62, 40, 255))
    ph = vgrad((170, 210, 236), (150, 190, 120), fw - 80, fh - 80)
    pp = pen(ph)
    pp.d.rectangle([0, 300, fw, fh], fill=(110, 160, 90))
    put(ph, 220, 210, who="du23", outfit="hoodie", expr="happy", r=78)
    put(ph, 400, 250, who="teen", outfit="teenhood", expr="happy", r=70)
    q = pen(ph)
    hand(q, 345, 330, 46, 0.4, (238, 198, 168), rot=0.3)
    ph = Image.blend(ph, Image.new("RGBA", ph.size, (236, 210, 160, 255)), 0.25)
    im.paste(ph, (40, 40))
    return im


@lru_cache(1)
def bg_wait():
    im = vgrad((176, 192, 186), (128, 142, 138))
    p = pen(im)
    p.d.rectangle([600, 120, 1040, 640], fill=(230, 230, 214))
    for i in range(11):
        p.d.rectangle([600, 140 + i * 46, 1040, 162 + i * 46], fill=(200, 196, 180))
    p.d.rectangle([0, 1320, W, H], fill=(110, 114, 112))
    for x in range(-60, W, 260):
        p.d.rounded_rectangle([x, 1060, x + 230, 1400], 40, fill=(52, 92, 120))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for i in range(6):
        ld.polygon([(600, 160 + i * 80), (600, 190 + i * 80), (0, 900 + i * 140), (0, 850 + i * 140)],
                   fill=(255, 246, 220, 40))
    im.alpha_composite(blur(lay, 8))
    return blur(im, 10)


@lru_cache(1)
def family_photo():
    fw, fh = 520, 420
    im = Image.new("RGBA", (fw, fh), (230, 222, 206, 255))
    ph = vgrad((250, 214, 160), (130, 170, 110), fw - 48, fh - 48)
    put(ph, 160, 160, who="son", outfit="shirt", expr="happy", r=70)
    put(ph, 320, 175, who="gf", outfit="dress", expr="happy", r=64)
    q = pen(ph)
    q.d.ellipse([280, 300, 400, 400], fill=(196, 150, 160))
    hand(q, 335, 320, 40, 0.15, (240, 204, 178), rot=1.2)
    im.paste(ph, (24, 24))
    return im


# ====================================================================== color grading / finishing
LOOKS = {
    "night": dict(sat=0.7, tint_s=(0, 10, 22), tint_h=(0, 6, 14), con=1.12, bright=0.95),
    "flash": dict(sat=0.25, tint_s=(18, 8, 0), tint_h=(26, 14, -6), con=1.18, bright=0.95),
    "warm": dict(sat=0.9, tint_s=(10, 2, -4), tint_h=(18, 8, -8), con=1.08, bright=1.0),
    "cold": dict(sat=0.75, tint_s=(-4, 8, 16), tint_h=(0, 4, 10), con=1.1, bright=1.0),
    "clinic": dict(sat=0.8, tint_s=(-2, 6, 10), tint_h=(6, 6, 6), con=1.06, bright=1.03),
}


def grade(img, look):
    L = LOOKS[look]
    a = np.asarray(img.convert("RGB"), np.float32) / 255
    lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    a = lum + (a - lum) * L["sat"]
    a = (a - 0.5) * L["con"] + 0.5
    a = a + np.array(L["tint_s"], np.float32) / 255 * (1 - lum) ** 2 + np.array(L["tint_h"], np.float32) / 255 * lum ** 2
    return np.clip(a * L["bright"], 0, 1)


@lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
    return (1 - np.clip(d - 0.55, 0, 1) ** 1.5 * 0.75)[..., None].astype(np.float32)


@lru_cache(6)
def grain(i):
    rng = np.random.default_rng(50 + i)
    g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                   np.float32) / 255 - 0.5
    return g[..., None]


# ====================================================================== shots
def S_gate_wide(t, d):
    im = bg_gate().copy()
    gap = 300 * (1 - ease(t / 0.5))
    gate_leaves(im, gap)
    if gap > 1:
        glow(im, 540, 1000, 500, (190, 210, 240), 0.5 * gap / 300)
    put(im, 540, 980 + breathe(t, 2), who="du", outfit="jacket", expr="serious", r=150, look=(0, -0.1),
        blink=blink(t, 3.3), rim=(170, 200, 255))
    rain(im, t, 160, 80)
    return im, "night"


def S_gate_cu(t, d):
    im = blur(bg_gate(), 16)
    put(im, 540, 740 + breathe(t), who="du", outfit="jacket", expr="serious", r=360, look=(0.15, -0.15),
        blink=blink(t, 3.1, 1.2), rim=(170, 200, 255), ext=(2.0, 1.4, 2.0, 2.6))
    rain(im, t, 120, 60)
    return im, "night"


def S_wheel(t, d):
    im = canvas((6, 8, 14))
    rng = np.random.default_rng(int(t * 12))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for i in range(10):
        x = (W + 200) - ((t * 1400 + i * 260) % (W + 400))
        ld.ellipse([x - 40, 300 + (i % 3) * 120, x + 40, 380 + (i % 3) * 120], fill=(255, 170, 70, 150))
    im.alpha_composite(blur(lay, 18))
    p = pen(im)
    p.d.polygon([(0, 0), (150, 0), (0, 900)], fill=(14, 14, 18))
    p.d.polygon([(W, 0), (930, 0), (W, 900)], fill=(14, 14, 18))
    jx, jy = shake(t, 6)
    put(im, 540 + jx, 700 + jy, who="teen", outfit="teenhood", expr="fear", r=230, pupil=0.65, look=(0, -0.2),
        blink=0, rim=(255, 170, 90), ext=(2.2, 1.4, 2.2, 3.0))
    p.d.rectangle([0, 1180, W, H], fill=(16, 18, 24))
    glow(im, 540, 1300, 400, (60, 140, 255), 0.35)
    p.d.arc([150 + jx, 1060 + jy, 930 + jx, 1700 + jy], 190, 350, fill=(26, 26, 30), width=70)
    for hx, rot in ((280, -0.4), (800, 0.4)):
        hand(p, hx + jx, 1170 + jy, 130, 0.8, (238, 198, 168), rot=rot, side=1 if hx < 540 else -1,
             sleeve=(150, 46, 44))
    if t > d * 0.6:
        glow(im, 1080, 300, 700, (40, 90, 255), 0.6 * (0.5 + 0.5 * math.sin(t * 30)))
    return im, "flash"


def S_crash(t, d):
    im = bg_night_street().copy()
    jx, jy = shake(t, 22 * max(0, 1 - t / 0.5))
    im.alpha_composite(car_crash_img(), (int(jx), int(jy)))
    for i in range(6):
        u = (t * 0.5 + i / 6) % 1
        glow(im, 960 + 60 * math.sin(i + t), 1120 - u * 500, 60 + u * 90, (180, 180, 190), 0.35 * (1 - u))
    on = math.sin(t * 22) > 0
    glow(im, 0 if on else W, 700, 900, (40, 90, 255) if on else (255, 40, 50), 0.55)
    rng = np.random.default_rng(4)
    p = pen(im)
    for _ in range(40):
        x, y = rng.uniform(600, 1080), rng.uniform(1300, 1420)
        p.d.polygon([(x, y), (x + 8, y - 5), (x + 12, y + 6)], fill=(210, 230, 255))
    rain(im, t, 100, 70)
    if t < 0.12:
        im = Image.blend(im, canvas((255, 255, 255)), 0.85)
    return im, "flash"


def S_photo(t, d):
    im = bg_table().copy()
    pol = polaroid()
    im.alpha_composite(pol, (int(540 - pol.width / 2), int(840 - pol.height / 2)))
    return im, "warm"


def S_cuffs(t, d):
    im = bg_night_street().copy()
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    put(back, 220, 600, who="teen", outfit="teenhood", expr="shame", r=90, look=(0.8, 0.3), blink=blink(t, 2.9))
    back = ImageChops.multiply(back, Image.new("RGBA", (W, H), (120, 120, 150, 255)))
    im.alpha_composite(blur(back, 6))
    cop = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    put(cop, 880, 640, who="cop", outfit="police", expr="serious", r=170, look=(-0.8, 0.3))
    im.alpha_composite(blur(cop, 3))
    put(im, 500, 760 + breathe(t, 2), who="du23", outfit="hoodie", expr="shame", r=210, look=(0, 0.9), tilt=0.6,
        blink=blink(t, 2.6, 0.7), rim=(90, 140, 255), ext=(2.2, 1.4, 2.2, 3.2))
    hand(pen(im), 720, 1060, 120, 0.35, (222, 180, 148), rot=2.5, side=-1, sleeve=(40, 56, 86))
    on = math.sin(t * 18) > 0
    glow(im, W if on else 0, 500, 900, (40, 90, 255) if on else (255, 40, 50), 0.45)
    return im, "flash"


def S_bars(t, d):
    im = canvas((10, 10, 14))
    glow(im, 300, 300, 900, (120, 120, 110), 0.4)
    put(im, 540, 760, who="du23", outfit="hoodie", expr="sad", r=330, look=(0, 0.1), blink=blink(t, 3.5, 2.0),
        tears=1, ext=(2.0, 1.4, 2.0, 2.6))
    k = ease(t / 0.32)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    off = (1 - k) * 1100
    for i in range(6):
        x = 60 + i * 200 + off
        ld.rectangle([x, 0, x + 46, H], fill=(48, 50, 56, 255))
        ld.rectangle([x + 6, 0, x + 14, H], fill=(140, 144, 150, 255))
    ld.rectangle([off, 380, W + off, 420], fill=(48, 50, 56, 255))
    im.alpha_composite(lay)
    return im, "flash"


def S_lobby_bro(t, d):
    im = bg_lobby().copy()
    put(im, 540, 760 + breathe(t, 2), who="bro", outfit="coat", expr="confident", r=240, look=(-0.2, 0),
        blink=blink(t, 3.4), ext=(2.3, 1.4, 2.3, 3.6))
    return im, "clinic"


def S_watch(t, d):
    im = bg_lobby(True).copy()
    put(im, 640, 760 + breathe(t, 2), who="du", outfit="scrubs", expr="sad", r=250, look=(-0.9, 0.05),
        turn=-0.4, blink=blink(t, 3.0, 0.4), ext=(2.3, 1.4, 2.3, 3.6))
    im.alpha_composite(glass_layer())
    return im, "cold"


def S_door(t, d):
    im = bg_door_frame().copy()
    flick = 1.0 if int(t * 11) % 9 else 0.5
    glow(im, 540, 110, 600, (210, 255, 230), 0.25 * flick)
    jx, jy = shake(t, 2.5)
    put(im, 520 + jx, 760 + jy, who="bro", outfit="wool", expr="despair", r=190, look=(0.1, 0.7), tilt=0.4,
        pale=1, blink=blink(t, 2.8), rim=(170, 230, 210), ext=(2.3, 1.4, 2.3, 4.2))
    p = pen(im)  # over-the-shoulder silhouette of DU (foreground, out of focus)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lp = pen(lay)
    lp.d.ellipse([760, 820, 1240, 1380], fill=(30, 22, 18, 255))
    lp.d.polygon([(600, H), (700, 1420), (900, 1300), (1300, 1300), (1300, H)], fill=(34, 40, 42, 255))
    im.alpha_composite(blur(lay, 16))
    return im, "cold"


def S_bro_pale(t, d):
    im = bg_hall(True).copy()
    jx, jy = shake(t, 1.8)
    put(im, 540 + jx, 730 + jy, who="bro", outfit="wool", expr="fear", r=380, look=(0.1, 0.4), pale=1, tears=1,
        red_eyes=1, blink=blink(t, 2.6), rim=(170, 230, 210), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "cold"


def S_hands(t, d):
    im = canvas((40, 44, 52))
    p = pen(im)
    glow(im, 540, 300, 1000, (150, 200, 185), 0.3)
    p.d.rectangle([0, 0, W, H], fill=(44, 48, 56, 0))
    p.d.polygon([(0, 0), (380, 0), (470, H), (0, H)], fill=(58, 62, 72))
    p.d.polygon([(W, 0), (700, 0), (610, H), (W, H)], fill=(52, 56, 66))
    p.d.line([(540, 0), (540, H)], fill=(30, 32, 38), width=10)
    skin = (226, 206, 186)
    jx, jy = shake(t, 6, 3)
    hand(p, 470 + jx, 900 + jy, 250, 0.25, skin, rot=0.55, side=1, sleeve=(62, 66, 74))
    jx2, jy2 = shake(t, 6, 9)
    hand(p, 640 + jx2, 940 + jy2, 250, 0.72, shade(skin, 0.97), rot=-0.7, side=-1, sleeve=(56, 60, 68))
    return im, "cold"


def S_bro_shame(t, d):
    im = bg_hall(True).copy()
    jx, jy = shake(t, 1.5)
    put(im, 540 + jx, 730 + jy, who="bro", outfit="wool", expr="shame", r=380, look=(0.4, 0.95), tilt=0.7, pale=1,
        tears=2, red_eyes=1, blink=blink(t, 2.3), rim=(170, 230, 210), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "cold"


def S_du_shock(t, d):
    im = bg_hall(False).copy()
    put(im, 540, 730 + breathe(t, 2), who="du", outfit="hoodie", expr="shock", r=380, look=(-0.3, 0.1),
        pupil=0.72, blink=blink(t, 4.0, 1.0), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "warm"


def S_bro_speak(t, d):
    im = bg_hall(True).copy()
    ta = t + SHOT_T0[0]
    look_up = ta > T("bro", "du", 1) - 0.2
    jx, jy = shake(t, 1.2)
    put(im, 540 + jx, 730 + jy, who="bro", outfit="wool", expr="despair", r=380,
        look=(0, -0.05) if look_up else (0.3, 0.8), tilt=0.0 if look_up else 0.4, pale=1,
        tears=3 if look_up else 2, red_eyes=1, flush=1, mouth=mouth_at(ta), blink=blink(t, 2.9, 0.5),
        rim=(170, 230, 210), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "cold"


def S_du_silent(t, d):
    im = bg_hall(False).copy()
    put(im, 540, 730 + breathe(t, 2), who="du", outfit="hoodie", expr="torn", r=380, look=(0.85, 0.05), turn=0.2,
        tears=1, red_eyes=1, blink=blink(t, 3.6, 1.7), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "warm"


def S_kids(t, d):
    im = bg_hall(False).copy()
    p = pen(im)
    p.d.rectangle([0, 0, W, H], fill=(70, 50, 40))
    glow(im, 300, 400, 1000, (255, 190, 120), 0.4)
    p.d.rectangle([0, 1220, W, 1300], fill=(60, 40, 28))
    kp = kids_photo()
    z = 1.0 + 0.05 * ease(t / d)
    kp2 = kp.resize((int(kp.width * z * 1.25), int(kp.height * z * 1.25)), Image.BILINEAR)
    im.alpha_composite(kp2, (int(540 - kp2.width / 2), int(880 - kp2.height / 2)))
    return im, "warm"


def S_du_down(t, d):
    im = bg_hall(False).copy()
    put(im, 540, 730 + breathe(t, 2), who="du", outfit="hoodie", expr="torn", r=380, look=(0.2, 0.9), tilt=0.5,
        tears=1, red_eyes=1, blink=blink(t, 3.2, 0.3), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "warm"


def mom_with_photo(im, x, y, r, t, **kw):
    put(im, x, y, who="mom", outfit="cardigan", r=r, **kw)
    fp = family_photo()
    s = r / 150 * 0.62
    fp2 = fp.resize((int(fp.width * s), int(fp.height * s)), Image.BILINEAR).rotate(4, expand=True,
                                                                                     resample=Image.BICUBIC)
    im.alpha_composite(fp2, (int(x - fp2.width / 2), int(y + 1.75 * r)))
    p = pen(im)
    for sx in (-1, 1):
        hand(p, x + sx * fp2.width * 0.45, y + 1.75 * r + fp2.height * 0.55, 0.5 * r, 0.55, (226, 190, 166),
             rot=-sx * 1.2, side=-sx, sleeve=(178, 156, 128))


def S_wait(t, d):
    im = bg_wait().copy()
    ta = t + SHOT_T0[0]
    turned = ta > T("mom") - 0.6
    put(im, 290, 760 + breathe(t, 2), who="du", outfit="scrubs", expr="torn", r=150, look=(0.9, 0.1), turn=0.4,
        blink=blink(t, 3.4))
    mom_with_photo(im, 740, 740 + breathe(t + 1, 2), 150, t, expr="grief", tears=3, red_eyes=1, flush=1,
                   turn=-0.5 if turned else 0, look=(-0.9, 0) if turned else (0, 0.9), tilt=0 if turned else 0.5,
                   blink=blink(t, 2.9, 1.1))
    return im, "clinic"


def S_mom_speak(t, d):
    im = bg_wait().copy()
    ta = t + SHOT_T0[0]
    jx, jy = shake(t, 1.0)
    put(im, 540 + jx, 730 + jy, who="mom", outfit="cardigan", expr="grief", r=380, look=(-0.55, -0.05), turn=-0.3,
        tears=3, red_eyes=1, flush=1, mouth=mouth_at(ta), blink=blink(t, 3.1, 0.6), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "clinic"


def S_photo_chest(t, d):
    im = canvas((150, 124, 96))
    p = pen(im)
    p.d.rectangle([0, 0, W, H], fill=(178, 156, 128))
    p.d.polygon([(380, 0), (700, 0), (540, 700)], fill=(236, 230, 220))
    glow(im, 300, 300, 900, (255, 240, 210), 0.3)
    fp = family_photo()
    jx, jy = shake(t, 3)
    s = 1.55
    fp2 = fp.resize((int(fp.width * s), int(fp.height * s)), Image.BICUBIC).rotate(3, expand=True,
                                                                                    resample=Image.BICUBIC)
    im.alpha_composite(fp2, (int(540 - fp2.width / 2 + jx), int(800 - fp2.height / 2 + jy)))
    for sx in (-1, 1):
        hand(p, 540 + sx * fp2.width * 0.47 + jx, 880 + jy, 170, 0.55, (226, 190, 166), rot=-sx * 1.25, side=-sx,
             sleeve=(178, 156, 128))
    return im, "clinic"


def S_du_speechless(t, d):
    im = bg_wait().copy()
    put(im, 540, 730 + breathe(t, 2), who="du", outfit="scrubs", expr="torn", r=380, look=(0.7, 0.05), turn=0.25,
        tears=2, red_eyes=1, mouth=0.12, blink=blink(t, 4.5, 2.0), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "clinic"


def S_bro_final(t, d):
    im = bg_hall(True).copy()
    jx, jy = shake(t, 1.6)
    put(im, 540 + jx, 730 + jy, who="bro", outfit="wool", expr="despair", r=380, look=(0, 0), pale=1, tears=3,
        red_eyes=1, flush=1, mouth=0.15, blink=blink(t, 3.0), rim=(170, 230, 210), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "cold"


def S_mom_final(t, d):
    im = bg_wait().copy()
    jx, jy = shake(t, 1.0)
    put(im, 540 + jx, 700 + jy, who="mom", outfit="cardigan", expr="grief", r=330, look=(0.2, 0.85), tilt=0.5,
        tears=3, red_eyes=1, flush=1, blink=blink(t, 2.7), ext=(2.0, 1.4, 2.0, 3.0))
    fp = family_photo()
    fp2 = fp.resize((int(fp.width * 1.05), int(fp.height * 1.05)), Image.BILINEAR).rotate(-4, expand=True)
    im.alpha_composite(fp2, (int(540 - fp2.width / 2), 1180))
    return im, "clinic"


def S_du_tears(t, d):
    im = bg_wait().copy()
    put(im, 540, 730 + breathe(t, 2), who="du", outfit="scrubs", expr="torn", r=380, look=(0.05, 0.1), tears=3,
        red_eyes=1, flush=1, blink=blink(t, 3.8, 0.9), ext=(2.0, 1.4, 2.0, 2.6))
    return im, "clinic"


def S_fist(t, d):
    im = canvas((52, 104, 112))
    p = pen(im)
    p.d.rectangle([0, 0, W, H], fill=(46, 92, 100))
    glow(im, 400, 400, 900, (220, 240, 255), 0.25)
    p.d.rectangle([0, 1100, W, H], fill=(40, 70, 90))
    p.d.polygon([(0, 1300), (380, 980), (520, 1080), (160, H), (0, H)], fill=(52, 104, 112))
    curl = ease(t / (d * 0.8))
    jx, jy = shake(t, 2.5 * curl, 5)
    hand(p, 560 + jx, 860 + jy, 300, curl, (226, 182, 150), rot=0.15, side=1, sleeve=(52, 104, 112))
    return im, "cold"


def S_du_ecu(t, d):
    im = canvas((20, 26, 32))
    glow(im, 300, 500, 1000, (90, 120, 150), 0.5)
    z = 1 + 0.03 * ease(t / d)
    put(im, 540, 640 + breathe(t, 1.5), who="du", outfit="scrubs", expr="torn", r=int(470 * z),
        look=(0, 0), tears=3, red_eyes=1, flush=1, blink=blink(t, 5.0, 2.5), rim=(140, 180, 230),
        ext=(1.8, 1.2, 1.8, 1.6))
    return im, "cold"


def S_black(t, d):
    im = canvas((0, 0, 0))
    a = clamp01((t - 0.15) / 0.5)
    if a > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(lay)
        dr.text((W / 2, 860), "WAS WÜRDEST", font=font(F_BLACK, 92), fill=(255, 255, 255, int(255 * a)), anchor="mm")
        dr.text((W / 2, 980), "DU TUN?", font=font(F_BLACK, 92), fill=(255, 255, 255, int(255 * a)), anchor="mm")
        im.alpha_composite(lay)
    return im, None


SHOT_T0 = [0.0]


def build_shots():
    s = []

    def add(t, fn):
        s.append((t, fn))

    add(0.0, S_gate_wide)
    add(T("n1", "um") - 0.1, S_gate_cu)
    add(T("n2") - 0.15, S_wheel)
    add(T("n2", "23") - 0.05 if any(norm(w["text"]) == "23" for w in SEG["n2"]["words"]) else T("n2") + 0.9, S_crash)
    add(T("n2", "du", 1) - 0.1, S_photo)
    add(T("n2", "doch") - 0.1, S_cuffs)
    add(T("n2", "zerstörte") - 0.05, S_bars)
    add(T("n3") - 0.15, S_lobby_bro)
    add(T("n3", "neurochirurg") + 0.15, S_watch)
    add(T("n4") - 0.2, S_door)
    add(T("n4", "kreidebleich") - 0.08, S_bro_pale)
    add(T("n4", "zitternd") - 0.08, S_hands)
    add(T("n4", "bei") - 0.1, S_bro_shame)
    add(T("n4", "ein") - 0.1 if False else T("n4", "patient") - 0.35, S_du_shock)
    add(T("bro") - 0.25, S_bro_speak)
    add(T("bro", end=True) + 0.1, S_du_silent)
    add(T("n5", "könnte") - 0.1, S_kids)
    add(T("n5", "aber") - 0.1, S_du_down)
    add(T("n5", end=True) + 0.1, S_wait)
    add(T("mom") + 0.6, S_mom_speak)
    add(T("mom", "seine") - 0.08, S_photo_chest)
    add(T("mom", "bitte") - 0.15, S_mom_speak)
    add(T("mom", end=True) + 0.1, S_du_speechless)
    add(T("n7a") - 0.05, S_bro_final)
    add(T("n7a", "jetzt") - 0.1, S_mom_final)
    add(T("n7a", "familie") - 0.05, S_du_tears)
    add(T("n7b") - 0.1, S_fist)
    add(T("n7b", "oder") - 0.15, S_du_ecu)
    add(T("n7b", end=True) + 0.25, S_black)
    return s


def shot_at(t):
    i = max(j for j, (t0, _) in enumerate(SHOTS) if t0 <= t or j == 0)
    t0 = SHOTS[i][0]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TL["total"]
    return SHOTS[i][1], t0, t1


# ====================================================================== subtitles / overlays
def sub_chunks():
    out = []
    for s in TL["segs"]:
        cur = []
        for w in s["words"]:
            cur.append(w)
            txt = " ".join(x["text"] for x in cur)
            if w["text"][-1:] in ".?!…," or len(txt) > 24:
                out.append((s["role"], cur))
                cur = []
        if cur:
            out.append((s["role"], cur))
    res = []
    for i, (role, ch) in enumerate(out):
        t0 = ch[0]["start"] - 0.05
        t1 = ch[-1]["end"] + 0.25
        if i + 1 < len(out):
            t1 = min(t1 + 0.3, out[i + 1][1][0]["start"] - 0.05)
        res.append((t0, t1, role, " ".join(x["text"] for x in ch)))
    return res


@lru_cache(64)
def sub_img(text, role):
    f = font(F_SUB_I if role == "dia" else F_SUB, 58)
    txt = f"„{text}“" if role == "dia" and False else text
    tw = int(f.getlength(txt))
    im = Image.new("RGBA", (tw + 60, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (255, 232, 160) if role == "dia" else (255, 255, 255)
    d.text((34, 59), txt, font=f, fill=(0, 0, 0, 150), anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0, 150))
    d.text((30, 55), txt, font=f, fill=col, anchor="lm", stroke_width=6, stroke_fill=(10, 10, 12))
    return im


SUBS = []


def draw_subs(im, t):
    global SUBS
    if not SUBS:
        SUBS = sub_chunks()
    for t0, t1, role, text in SUBS:
        if t0 <= t < t1:
            s = sub_img(text, role)
            a = clamp01((t - t0) / 0.08)
            if a < 1:
                s = s.copy()
                s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(s, (int(W / 2 - s.width / 2), 1330))
            return


@lru_cache(1)
def title_img():
    im = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    txt = "E I N   Z W E I T E S   M A L"
    d.text((W / 2 + 3, 83), txt, font=font(F_BLACK, 46), fill=(0, 0, 0, 160), anchor="mm")
    d.text((W / 2, 80), txt, font=font(F_BLACK, 46), fill=(240, 240, 236), anchor="mm")
    return im


def render_frame(i):
    t = i / FPS
    fn, t0, t1 = shot_at(t)
    SHOT_T0[0] = t0
    lt, d = t - t0, t1 - t0
    im, look = fn(lt, d)
    if look:
        z = 1 + 0.025 * (lt / max(d, 0.1))          # subtle, constant push-in
        if z > 1.001:
            big = im.resize((int(W * z), int(H * z)), Image.BILINEAR)
            ox, oy = (big.width - W) // 2, int((big.height - H) * 0.4)
            im = big.crop((ox, oy, ox + W, oy + H))
        a = grade(im, look)
        a = a * vignette() + grain(i % 6) * (0.09 if look == "flash" else 0.05)
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    if 0.7 < t < 3.0:
        tt = title_img().copy()
        a = min(clamp01((t - 0.7) / 0.4), clamp01((3.0 - t) / 0.4))
        tt.putalpha(tt.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(tt, (0, 200))
    draw_subs(im, t)
    return im.convert("RGB").tobytes()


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
    return sum(h * np.sin(2 * np.pi * freq * (k + 1) * t) for k, h in enumerate(harm)) * env(n, a, dcy)


def piano(freq, dur=3.0, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(4 * np.pi * freq * t) * np.exp(-t * 2.5)
         + 0.15 * np.sin(6 * np.pi * freq * t) * np.exp(-t * 4))
    return s * env(n, 0.006, 1.1) * vel


def reverb(x, rng, sec=2.2, wet=0.4):
    n = int(sec * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 2.6)
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    nf = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return x * (1 - wet) + y * wet * 2.5


def music(total):
    """Dark piano that slowly builds into a swell (strings pad + low pulse) towards the final question."""
    rng = np.random.default_rng(3)
    n = int(total * SR) + SR
    out = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731
    prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]  # Am F C G
    beat = 60 / 66
    t, i = 0.0, 0
    build_t = SEG["mom"]["start"]
    while t < total - END_HOLD:
        bar, st = divmod(i, 4)
        root, ch = prog[bar % 4]
        s0 = int(t * SR)
        g = 0.6 + 0.4 * clamp01((t - 10) / 30)
        note = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12][st]
        seg = piano(hz(note), 3.0, 0.3 * g)
        if st == 0:
            seg = seg + piano(hz(root), 4.0, 0.55 * g)[:len(seg)]
        seg = seg[:max(0, n - s0)]
        out[s0:s0 + len(seg)] += seg
        t += beat
        i += 1
    # string pad swell from the mother's line to the end
    tt = np.arange(n) / SR
    sw = np.clip((tt - build_t) / (total - END_HOLD - build_t), 0, 1) ** 1.5
    sw[tt > total - END_HOLD] = 0
    pad = np.zeros(n)
    for f in (110, 164.8, 220, 261.6, 329.6):
        ph = rng.uniform(0, 6.28)
        pad += np.sin(2 * np.pi * f * tt + ph + 0.3 * np.sin(2 * np.pi * 0.2 * tt)) * (1 / (1 + f / 300))
    out += pad * sw * 0.18
    return reverb(out, rng)


def add(*sigs):
    out = np.zeros(max(len(x) for x in sigs))
    for x in sigs:
        out[:len(x)] += x
    return out


def build_audio():
    total = TL["total"]
    rng = np.random.default_rng(11)
    n = int((total + 1) * SR)
    sfx = np.zeros(n)

    def put_(sig, t, g=1.0):
        i = int(max(0, t) * SR)
        sig = sig[:max(0, n - i)]
        sfx[i:i + len(sig)] += sig * g

    shot_t = {fn.__name__: t0 for t0, fn in SHOTS}
    # rain at the gate and in flashbacks
    r_end = shot_t["S_lobby_bro"]
    rn = int(r_end * SR)
    put_(bandnoise(rn, 1200, 9000, rng) * np.minimum(1, np.linspace(0, 8, rn)) * np.minimum(1, np.linspace(6, 0, rn)),
         0, 0.10)
    # gate slam
    put_(add(tone(42, 1.2, 0.35, (1, 0.5, 0.2)), bandnoise(int(0.6 * SR), 60, 2500, rng) * env(int(0.6 * SR), 0.001, 0.06)),
         0.45, 0.9)
    for f in (233, 377, 610):
        put_(tone(f, 1.6, 0.6, (1,)), 0.45, 0.05)
    # car: engine + crash
    put_(tone(70, 1.3, 2.0, (1, 0.6, 0.3)) * np.linspace(0.4, 1, int(1.3 * SR)), shot_t["S_wheel"], 0.15)
    tc = shot_t["S_crash"]
    put_(bandnoise(int(1.0 * SR), 40, 4000, rng) * env(int(1.0 * SR), 0.001, 0.2), tc, 0.9)
    put_(tone(50, 0.8, 0.25, (1, 0.4)), tc, 0.9)
    for k in range(10):
        put_(tone(rng.uniform(2600, 5400), 0.3, 0.07, (1,)), tc + 0.05 + k * 0.04, 0.1)
    for k in range(6):
        put_(tone(720 if k % 2 else 960, 0.4, 0.6, (1, 0.2)), shot_t["S_cuffs"] - 0.6 + k * 0.38, 0.04)
    put_(bandnoise(int(0.08 * SR), 2000, 8000, rng) * env(int(0.08 * SR), 0.0005, 0.02), shot_t["S_cuffs"] + 0.35, 0.5)
    put_(bandnoise(int(0.08 * SR), 2000, 8000, rng) * env(int(0.08 * SR), 0.0005, 0.02), shot_t["S_cuffs"] + 0.5, 0.5)
    tb = shot_t["S_bars"] + 0.3
    put_(add(tone(55, 1.4, 0.4, (1, 0.5)), bandnoise(int(0.5 * SR), 200, 5000, rng) * env(int(0.5 * SR), 0.001, 0.05)), tb, 0.8)
    for f in (311, 523, 830):
        put_(tone(f, 1.8, 0.7, (1,)), tb, 0.05)
    # hospital hum + knock at the door
    hn = int((shot_t["S_door"] - shot_t["S_lobby_bro"]) * SR)
    put_(bandnoise(hn, 80, 600, rng) * 0.5, shot_t["S_lobby_bro"], 0.05)
    for k in range(3):
        put_(add(tone(90, 0.25, 0.05, (1, 0.6, 0.3)), bandnoise(int(0.1 * SR), 100, 1500, rng) * env(int(0.1 * SR), 0.0005, 0.02)),
             shot_t["S_door"] - 0.55 + k * 0.17, 0.5)
    # heartbeat under the final montage
    hb = shot_t["S_bro_final"]
    k = 0
    while hb + k * 0.82 < total - END_HOLD - 0.3:
        b = hb + k * 0.82
        put_(tone(48, 0.3, 0.08, (1, 0.5)), b, 0.55)
        put_(tone(44, 0.3, 0.08, (1, 0.5)), b + 0.2, 0.4)
        k += 1
    put_(tone(36, 2.5, 0.9, (1, 0.4, 0.15)), shot_t["S_du_ecu"], 0.55)
    mus = music(total)[:n]
    # duck music under the voice
    v = decode(BUILD / "voice.wav")
    ve = np.zeros(n)
    m = min(n, len(v))
    ve[:m] = np.abs(v[:m])
    k_ = int(0.25 * SR)
    ve = np.convolve(ve, np.ones(k_) / k_, mode="same")
    duck = 1 - 0.55 * np.clip(ve / (ve.max() + 1e-9) * 3, 0, 1)
    mix_ = sfx * 0.7 + mus * 0.16 * duck
    fe = int((total - END_HOLD + 0.2) * SR)
    mix_[fe:] *= np.linspace(1, 0, n - fe) ** 2
    write_wav(BUILD / "bed.wav", mix_)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(BUILD / "voice.wav"), "-i", str(BUILD / "bed.wav"),
                    "-filter_complex", "[0:a]apad[v];[v][1:a]amix=inputs=2:normalize=0:duration=longest,"
                    f"atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "2",
                    str(BUILD / "mix.wav")], check=True)


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    prep_audio()
    init()
    nfr = int(math.ceil(TL["total"] * FPS))
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "times":
        print("tempo narrator", round(TL["tempo_nar"], 3), "total", round(TL["total"], 2))
        for t0, fn in SHOTS:
            print(f"{t0:6.2f} {fn.__name__}")
        return
    if cmd == "preview":
        (BUILD / "stills").mkdir(exist_ok=True)
        for tt in [float(x) for x in sys.argv[2:]]:
            Image.frombytes("RGB", (W, H), render_frame(int(tt * FPS))).save(BUILD / "stills" / f"z{tt:05.1f}.png")
        return
    build_audio()
    out = ROOT / os.environ.get("VIDEO_OUT", "ein-zweites-mal.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(BUILD / "mix.wav"), "-c:v", "libx264", "-preset",
                           "slow", "-crf", "23", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a",
                           "192k", "-movflags", "+faststart", "-t", f"{nfr / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(nfr), chunksize=8)):
            ff.stdin.write(buf)
            if i % 150 == 0:
                print(f"frame {i}/{nfr}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out, f"{nfr / FPS:.2f}s")


if __name__ == "__main__":
    main()
