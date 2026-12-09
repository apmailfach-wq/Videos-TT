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
import bgs as B  # noqa: E402
import chars as _chars  # noqa: E402
from body import figure, photo_hold  # noqa: E402


def place(cam_, X, Z, scale=1.0):
    """Screen x, floor y and head radius for a figure standing at world (X, Z) in a bgs camera."""
    f = cam_["f"]
    return (cam_["cx"] + f * (X - cam_.get("camx", 0.0)) / Z, cam_["cy"] + f * cam_["eye"] / Z,
            0.25 * f / Z * scale)


def chairs(im, view, xs, z, col=(30, 92, 176)):
    cs = B.Scene(ss=1, **view)
    cs.im, cs.d = im, ImageDraw.Draw(im)
    for x0 in xs:
        B.chair(cs, x0, z, col)


def put(base, x, y, **spec):
    """chars.put, but the torso always reaches the bottom frame edge (no floating busts)."""
    r = spec.get("r", 150)
    ext = list(spec.get("ext", (2.3, 1.5, 2.3, 4.2)))
    ext[3] = max(ext[3], min(9.4, (base.height - y) / r + 0.1))
    spec["ext"] = tuple(round(v, 2) for v in ext)
    return _chars.put(base, x, y, **spec)

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "zweites"
EL = BUILD / "el"
W, H, FPS, SR = 1080, 1920, 30, 48000
MAXLEN = 56.8
F_SUB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SUB_I = "/usr/share/fonts/opentype/inter/Inter-BoldItalic.otf"
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_HAND = str(ROOT / "fonts" / "Caveat_700Bold.ttf")

SEGS = [  # key, ElevenLabs generation id, role, silence before
    ("n1", "rn7f8XnkCcIjB1ktghs2", "nar", 0.17),
    ("n2", "6oZ5Vk7aXZ3gxnJGmcOw", "nar", 0.1),
    ("n3", "Bwwx0PiW1yvazL4Mifof", "nar", 0.07),
    ("n3b", "FWTTMPHCRI9FfoYtNHsZ", "nar", 0.07),
    ("n4", "HnNnTOJHYUCvfBRFKBXf", "nar", 0.1),
    ("bro", "aRy8pkBzXqm3jNJnRIAd", "dia", 0.12),
    ("n5", "81yNXzmc03Jix26y9E7s", "nar", 0.17),
    ("mom", "0olPo1REp9sDclkYnPCa", "dia", 0.23),
    ("mom2", "AAfrwxGyJoPf2Bnwu52h", "dia", 0.15),
    ("bro2", "hpEuhKrPZMLXcNG79O8z", "dia", 0.12),
    ("n7a", "jL5j1iSB2n6lLDV7cvKw", "nar", 0.2),
    ("n7b", "hCsa6EZYExM6UW9PWoVV", "nar", 0.9),
]
END_HOLD = 1.0
DROP = {"n7a": [(3, 3), (8, 12)], "mom": [(14, 17)], "n2": [(9, 15)], "bro": [(13, 19)]}   # clauses that repeat what was already said
TEMPO_DIA = 1.1
CAP = {"nar": 0.16, "dia": 0.26}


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
    tn = max(1.0, min(1.4, nar / (MAXLEN - fixed - dia / TEMPO_DIA)))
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
BG_VER = "v3"
BG_SPECS = {
    "prison": ("prison", "wide"), "prison_t": ("prison", "tele"), "cell_t": ("cell", "tele"),
    "cell": ("cell", "wide"), "cell_l": ("cell", "wide_l"), "street": ("street", "wide"), "street_t": ("street", "tele"), "table": ("table",),
    "lobby": ("lobby", False, "wide"), "lobby_dt": ("lobby", True, "tele"),
    "stair": ("stairwell", "wide"), "stair_t": ("stairwell", "tele"), "apt_t": ("apartment", "tele"),
    "icu": ("icu", "wide"), "icu_t": ("icu", "tele"), "icu_l": ("icu", "tele_l"), "icu_r": ("icu", "tele_r"),
    "icu_n": ("icu", "tele", True),
}


def bg_path(key):
    return BUILD / "bgs" / f"{key}_{BG_VER}.png"


def make_bg(key):
    path = bg_path(key)
    if not path.exists():
        fn, *args = BG_SPECS[key]
        im = getattr(B, fn)(*args).copy()
        if key == "prison_t":
            B.prison_gate(im, 0.0, "tele")
        path.parent.mkdir(parents=True, exist_ok=True)
        im.convert("RGB").save(path)
    return key


@lru_cache(None)
def BGI(key, r=0):
    im = Image.open(bg_path(make_bg(key))).convert("RGBA")
    return blur(im, r) if r else im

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


@lru_cache(1)
def glass_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, w_ in ((-200, 140), (260, 60), (700, 180)):
        d.polygon([(x0, H), (x0 + w_, H), (x0 + w_ + 700, 0), (x0 + 700, 0)], fill=(220, 236, 255, 26))
    d.rectangle([0, 0, 40, H], fill=(30, 36, 40, 200))
    return blur(lay, 3)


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
    ph = Image.blend(ph, Image.new("RGBA", ph.size, (236, 210, 160, 255)), 0.25)
    im.paste(ph, (40, 40))
    return im


@lru_cache(1)
def family_photo():
    fw, fh = 520, 420
    im = Image.new("RGBA", (fw, fh), (230, 222, 206, 255))
    ph = vgrad((250, 214, 160), (130, 170, 110), fw - 48, fh - 48)
    put(ph, 160, 160, who="son", outfit="shirt", expr="happy", r=70)
    put(ph, 320, 175, who="gf", outfit="dress", expr="happy", r=64)
    q = pen(ph)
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
# Every shot returns (image, look, cam). cam = (zoom, fx, fy): the frame is cropped around (fx, fy) at that zoom,
# which gives slow cinematic push-ins, pull-backs and pans.
def cam(t, d, z0, z1, f0=(0.5, 0.45), f1=None):
    k = ease(clamp01(t / max(d, 0.1)))
    f1 = f1 or f0
    return (lerp(z0, z1, k), lerp(f0[0], f1[0], k), lerp(f0[1], f1[1], k))


def hook_frame(k, t):
    """Flash-forward cold open: the three faces of the dilemma, hard cuts."""
    if k == 0:
        im = BGI("stair_t", 4).copy()
        jx, jy = shake(t, 1.5)
        put(im, 540 + jx, 930 + jy, who="bro", outfit="wool", expr="despair", r=220, pale=1, tears=3, red_eyes=1,
            flush=1, mouth=0.35, look=(0, -0.05), rim=(170, 230, 210))
        return im, "cold"
    if k == 1:
        im = BGI("icu_l", 4).copy()
        mom_with_photo(im, 540, 900, 200, t, expr="grief", tears=3, red_eyes=1, flush=1, look=(0, 0), mouth=0.3)
        return im, "clinic"
    if k == 2:
        im = BGI("prison").copy()
        B.prison_gate(im, 0.0)
        x, fy, r = place(B.PRISON_CAMS["wide"], 0.0, 2.6, 1.25)
        figure(im, x, fy, r, walk=1, phase=t * 6.5, who="du", outfit="jacket", expr="serious", look=(0, -0.1),
               rim=(170, 200, 255), t=t)
        rain(im, t, 160, 80)
        return im, "night"
    im = BGI("icu_n", 5).copy()
    put(im, 540, 920, who="du", outfit="scrubs", expr="torn", r=240, tears=3, red_eyes=1, flush=1, look=(0, 0),
        rim=(140, 180, 230))
    return im, "cold"


HOOK_CUT = 0.3


def S_hook(t, d):
    k = min(3, int(t / HOOK_CUT))
    im, look = hook_frame(k, t)
    lt = t - k * HOOK_CUT
    if lt < 0.07:
        im = Image.blend(im, canvas((255, 255, 255)), 0.7 * (1 - lt / 0.07))
    return im, look, (1.12 - 0.08 * lt / HOOK_CUT, 0.5, 0.45)


def S_gate_wide(t, d):
    im = BGI("prison").copy()
    gap = 2.4 * (1 - ease(t / 0.45))
    B.prison_gate(im, gap)
    Z = 5.0 - 1.15 * t                        # walks out of the gate towards the camera
    x, fy, r = place(B.PRISON_CAMS["wide"], 0.15 * math.sin(t * 1.3), Z, 1.25)
    figure(im, x, fy, r, walk=1, phase=t * 6.5, who="du", outfit="jacket", expr="serious", look=(0, -0.1),
           blink=blink(t, 3.3), rim=(170, 200, 255), t=t)
    rain(im, t, 160, 80)
    jx, jy = shake(t, 10 * max(0, 1 - t / 0.35))
    z, fx, fy = cam(t, d, 1.0, 1.14, (0.5, 0.5), (0.5, 0.47))
    return im, "night", (z, fx + jx / W, fy + jy / H)


def S_gate_cu(t, d):
    im = BGI("prison_t", 3).copy()
    put(im, 540, 900 + breathe(t), who="du", outfit="jacket", expr="serious", r=190, look=(0.15, -0.15),
        blink=blink(t, 3.1, 1.2), rim=(170, 200, 255))
    rain(im, t, 120, 60)
    return im, "night", cam(t, d, 1.04, 1.16, (0.42, 0.45), (0.55, 0.43))


def S_wheel(t, d):
    im = canvas((8, 9, 14))
    st = BGI("street", 7)
    off = int((t * 900) % 400)
    win = st.crop((140 + off // 4, 520, 940 + off // 4, 1100)).resize((900, 650))
    m = Image.new("L", (900, 650), 0)
    ImageDraw.Draw(m).rounded_rectangle([60, 40, 840, 600], 120, fill=255)
    im.paste(win, (90, 160), m.filter(ImageFilter.GaussianBlur(10)))
    pr = pen(im)
    for hx in (300, 780):   # rear headrests
        pr.d.rounded_rectangle([hx - 120, 620, hx + 120, 860], 60, fill=(22, 22, 28))
    pr.d.rectangle([0, 840, W, H], fill=(16, 16, 20))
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
    put(im, 540 + jx, 800 + jy, who="teen", outfit="teenhood", expr="fear", r=190, pupil=0.65, look=(0, -0.2),
        blink=0, rim=(255, 170, 90))
    p.d.rectangle([0, 1250, W, H], fill=(16, 18, 24))
    glow(im, 540, 1360, 400, (60, 140, 255), 0.35)
    cx_, cy_, R_ = 540 + jx, 1440 + jy, 330
    p.d.arc([cx_ - R_, cy_ - R_, cx_ + R_, cy_ + R_], 180, 360, fill=(26, 26, 30), width=58)
    p.d.arc([cx_ - R_ + 20, cy_ - R_ + 20, cx_ + R_ - 20, cy_ + R_ - 20], 200, 340, fill=(54, 54, 60), width=6)
    p.d.rectangle([cx_ - 30, cy_ - R_ + 20, cx_ + 30, cy_], fill=(22, 22, 26))
    from body import _cap
    sleeve, sl_d = (150, 46, 44), (104, 30, 30)
    skin = (238, 198, 168)
    for s in (-1, 1):                      # hands at "10 and 2", elbows wide apart
        a = math.radians(150 if s < 0 else 30)
        gx, gy = cx_ + math.cos(a) * R_, cy_ - math.sin(a) * R_
        shx, shy = 540 + s * 300 + jx, 1170 + jy
        ex, ey = 540 + s * 500 + jx, 1400 + jy
        col = sleeve if s < 0 else sl_d
        _cap(p.d, (shx, shy), (ex, ey), 150, 130, shade(col, 0.7))
        _cap(p.d, (shx, shy), (ex, ey), 136, 116, col)
        _cap(p.d, (ex, ey), (gx + s * 20, gy + 30), 128, 104, shade(col, 0.7))
        _cap(p.d, (ex, ey), (gx + s * 20, gy + 30), 114, 92, col)
        p.d.ellipse([gx - 62, gy - 52, gx + 62, gy + 62], fill=skin if s < 0 else shade(skin, 0.88))
        for f in range(4):                 # knuckles wrapped over the rim
            fx_ = gx - 42 + f * 28
            p.d.ellipse([fx_ - 16, gy - 58, fx_ + 16, gy - 26], fill=shade(skin, 0.95 - 0.04 * f))
            p.d.line([(fx_ + 14, gy - 50), (fx_ + 14, gy - 30)], fill=shade(skin, 0.72), width=3)
    if t > d * 0.6:
        glow(im, 1080, 300, 700, (40, 90, 255), 0.6 * (0.5 + 0.5 * math.sin(t * 30)))
    return im, "flash", cam(t, d, 1.0, 1.1, (0.5, 0.45))


def S_crash(t, d):
    im = BGI("street").copy()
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
    return im, "flash", cam(t, d, 1.18, 1.0, (0.55, 0.6), (0.5, 0.5))


def S_photo(t, d):
    im = BGI("table").copy()
    pol = polaroid()
    im.alpha_composite(pol, (int(540 - pol.width / 2), int(840 - pol.height / 2)))
    return im, "warm", cam(t, d, 1.0, 1.15, (0.5, 0.44), (0.5, 0.4))


def S_cuffs(t, d):
    im = BGI("street_t", 3).copy()
    vc = B.VIEWS["street"]["tele"]
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x, fy, r = place(vc, -0.9, 9.0)
    figure(back, x, fy, r, who="teen", outfit="teenhood", expr="shame", look=(0.8, 0.3), blink=blink(t, 2.9),
           arms="wring", tremble=2, t=t)
    back = ImageChops.multiply(back, Image.new("RGBA", (W, H), (120, 120, 150, 255)))
    im.alpha_composite(blur(back, 3))
    X = 1.5 - 0.55 * t                                   # walked to the police car, cuffed
    x, fy, r = place(vc, X + 0.85, 5.4)
    figure(im, x, fy, r, walk=0.8, phase=t * 6 + 1.5, dir=-1, who="cop", outfit="police", expr="serious", t=t)
    x, fy, r = place(vc, X, 5.0)
    figure(im, x, fy, r, walk=0.8, phase=t * 6, dir=-1, arms="cuffed", who="du23", outfit="hoodie", expr="shame",
           look=(-0.6, 0.9), tilt=0.6, blink=blink(t, 2.6, 0.7), rim=(90, 140, 255), t=t)
    on = math.sin(t * 18) > 0
    glow(im, W if on else 0, 500, 900, (40, 90, 255) if on else (255, 40, 50), 0.45)
    return im, "flash", cam(t, d, 1.12, 1.2, (0.6, 0.5), (0.5, 0.5))


def S_bars(t, d):
    im = BGI("cell_l").copy()
    x, fy, r = place(B.VIEWS["cell"]["wide_l"], -1.12, 1.85)
    figure(im, x, fy, r * 0.95, sit=1, arms="knees", who="du23", outfit="hoodie", expr="sad", look=(0.2, 0.6),
           tilt=0.5, blink=blink(t, 3.5, 2.0), tears=1, t=t)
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
    return im, "flash", cam(t, d, 1.05, 1.15, (0.45, 0.5))


def S_lobby_bro(t, d):
    im = BGI("lobby").copy()
    vc = B.VIEWS["lobby"]["wide"]
    x, fy, r = place(vc, 2.6 - 0.9 * t, 6.0)               # colleague in the background
    figure(im, x, fy, r, walk=1, phase=t * 6.2 + 2, dir=-1, who="mom", outfit="scrubs", expr="neutral",
           skin=(214, 170, 140), t=t)
    x, fy, r = place(vc, -1.5 + 0.85 * t, 2.7)
    figure(im, x, fy, r, walk=1, phase=t * 6.5, dir=1, who="bro", outfit="coat", expr="confident",
           blink=blink(t, 3.4), t=t)
    return im, "clinic", cam(t, d, 1.1, 1.18, (0.38, 0.5), (0.6, 0.5))


def S_watch(t, d):
    im = BGI("lobby_dt", 3).copy()
    put(im, 700, 900 + breathe(t, 2), who="du", outfit="scrubs", expr="sad", r=190, look=(-0.9, 0.05),
        turn=-0.4, blink=blink(t, 3.0, 0.4))
    im.alpha_composite(glass_layer())
    return im, "cold", cam(t, d, 1.0, 1.1, (0.62, 0.45), (0.58, 0.45))


def S_job(t, d):
    """The younger brother takes the older one into his clinic as a scrub nurse."""
    im = BGI("lobby").copy()
    vc = B.VIEWS["lobby"]["wide"]
    x, fy, r = place(vc, -0.15 - 0.25 * ease(clamp01(t / 1.2)), 2.4)
    figure(im, x, fy, r, who="bro", outfit="coat", expr="happy", look=(0.8, 0.0), turn=0.35,
           blink=blink(t, 3.4), t=t)
    wk = clamp01(1 - (t - 1.0) / 0.25)
    x2, fy2, r2 = place(vc, 1.35 - 0.45 * ease(clamp01(t / 1.2)), 2.4)
    figure(im, x2, fy2, r2, walk=wk, phase=t * 6.2, dir=-1 if wk > 0.3 else 0, who="du", outfit="scrubs",
           expr="happy" if t > 1.2 else "neutral", look=(-0.8, 0.0), turn=-0.4, blink=blink(t, 3.1, 0.6), t=t)
    return im, "clinic", cam(t, d, 1.12, 1.25, (0.5, 0.48), (0.52, 0.45))


def S_door(t, d):
    im = BGI("stair", 1).copy()
    pf = pen(im)
    pf.d.rectangle([0, 0, 150, H], fill=(58, 40, 28))
    pf.d.rectangle([930, 0, W, H], fill=(58, 40, 28))
    pf.d.rectangle([0, 0, W, 90], fill=(58, 40, 28))
    pf.d.rectangle([130, 90, 175, H], fill=(96, 70, 50))
    pf.d.rectangle([905, 90, 950, H], fill=(96, 70, 50))
    flick = 1.0 if int(t * 11) % 9 else 0.5
    glow(im, 540, 110, 600, (210, 255, 230), 0.25 * flick)
    ta = t + SHOT_T0[0]
    tremble = 1.0 + 2.5 * clamp01((ta - T("n4", "zitternd") + 0.2) / 0.4)
    jx, jy = shake(t, 0.4 * tremble)
    x, fy, r = place(B.VIEWS["stair"]["wide"], -0.05, 1.9)
    figure(im, x + jx, fy, r, arms="wring", tremble=1.6 * tremble, who="bro", outfit="wool",
           expr="fear" if ta > T("n4", "kreidebleich") - 0.1 else "despair", look=(0.1, 0.4), tilt=0.3, pale=1,
           tears=1, red_eyes=1, blink=blink(t, 2.8), rim=(170, 230, 210), t=t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lp = pen(lay)
    lp.d.ellipse([780, 860, 1240, 1400], fill=(30, 22, 18, 255))
    lp.d.polygon([(640, H), (720, 1440), (900, 1320), (1300, 1320), (1300, H)], fill=(34, 40, 42, 255))
    im.alpha_composite(blur(lay, 14))
    return im, "cold", cam(t, d, 1.0, 1.3, (0.5, 0.5), (0.5, 0.4))


def S_two_door(t, d):
    im = BGI("stair").copy()
    vc = B.VIEWS["stair"]["wide"]
    x, fy, r = place(vc, -0.5, 2.1)
    figure(im, x, fy, r, arms="wring", tremble=1.5, who="bro", outfit="wool", expr="shame", look=(0.6, 0.6),
           tilt=0.5, turn=0.35, pale=1, tears=2, red_eyes=1, blink=blink(t, 2.3), rim=(170, 230, 210), t=t)
    x, fy, r = place(vc, 0.62, 1.45)
    figure(im, x, fy, r, who="du", outfit="hoodie", expr="serious", look=(-0.9, 0.1), turn=-0.5,
           blink=blink(t, 3.6, 0.8), t=t)
    return im, "cold", cam(t, d, 1.1, 1.2, (0.48, 0.5), (0.52, 0.48))


def S_du_shock(t, d):
    im = BGI("apt_t", 3).copy()
    put(im, 540, 880 + breathe(t, 2), who="du", outfit="hoodie", expr="shock", r=210, look=(-0.3, 0.1),
        pupil=0.72, blink=blink(t, 4.0, 1.0))
    return im, "warm", cam(t, d, 1.0, 1.18, (0.5, 0.45), (0.5, 0.42))


def S_bro_speak(t, d):
    im = BGI("stair_t", 3).copy()
    ta = t + SHOT_T0[0]
    look_up = ta > T("bro", "sag") - 0.2
    jx, jy = shake(t, 1.2)
    put(im, 540 + jx, 860 + jy, who="bro", outfit="wool", expr="despair", r=215,
        look=(0, -0.05) if look_up else (0.3, 0.8), tilt=0.0 if look_up else 0.4, pale=1,
        tears=3 if look_up else 2, red_eyes=1, flush=1, mouth=mouth_at(ta), blink=blink(t, 2.9, 0.5),
        rim=(170, 230, 210))
    return im, "cold", cam(t, d, 1.0, 1.2, (0.45, 0.47), (0.5, 0.42))


def S_du_silent(t, d):
    im = BGI("apt_t", 3).copy()
    put(im, 540, 880 + breathe(t, 2), who="du", outfit="hoodie", expr="torn", r=205, look=(0.85, 0.05), turn=0.2,
        tears=1, red_eyes=1, blink=blink(t, 3.6, 1.7))
    return im, "warm", cam(t, d, 1.08, 1.14, (0.55, 0.45))


def S_kids(t, d):
    im = BGI("apt_t", 10).copy()
    kp = kids_photo()
    kp2 = kp.resize((int(kp.width * 1.25), int(kp.height * 1.25)), Image.BILINEAR)
    im.alpha_composite(kp2, (int(540 - kp2.width / 2), int(880 - kp2.height / 2)))
    return im, "warm", cam(t, d, 1.0, 1.15, (0.5, 0.46))


def S_du_down(t, d):
    im = BGI("apt_t", 3).copy()
    put(im, 540, 880 + breathe(t, 2), who="du", outfit="hoodie", expr="torn", r=200, look=(0.2, 0.9), tilt=0.5,
        tears=1, red_eyes=1, blink=blink(t, 3.2, 0.3))
    return im, "warm", cam(t, d, 1.16, 1.0, (0.5, 0.44), (0.5, 0.47))


def mom_with_photo(im, x, y, r, t, **kw):
    global SUB_Y
    SUB_Y = 1730                     # subtitles go below the photo in these shots
    put(im, x, y, who="mom", outfit="cardigan", r=r, **kw)
    photo_hold(im, x, y + 2.75 * r, family_photo(), 2.15 * r, (232, 192, 166), (178, 156, 128),
               ((x - 1.62 * r, y + 1.9 * r), (x + 1.62 * r, y + 1.9 * r)), rot=4, t=t, tremble=1.0)


def S_wait(t, d):
    im = BGI("icu").copy()
    vc = B.VIEWS["icu"]["wide"]
    ta = t + SHOT_T0[0]
    turned = ta > T("mom") - 0.6
    chairs(im, vc, (-1.48, -0.9, -0.32), 2.35)
    x, fy, r = place(vc, -0.62, 2.2)
    figure(im, x, fy, r, sit=1, arms="photo", photo=family_photo(), who="mom", outfit="cardigan", expr="grief",
           tears=3, red_eyes=1, flush=1, turn=0.45 if turned else 0, look=(0.9, -0.2) if turned else (0, 0.9),
           tilt=0 if turned else 0.5, blink=blink(t, 2.9, 1.1), mouth=mouth_at(ta), t=t)
    wk = clamp01(1 - (t - 1.3) / 0.25)                      # DU walks in from the right and stops
    X = 2.3 - 1.6 * ease(clamp01(t / 1.5))
    x, fy, r = place(vc, X, 2.45)
    figure(im, x, fy, r, walk=wk, phase=t * 6.2, dir=-1 if wk > 0.3 else 0, who="du", outfit="scrubs",
           expr="torn", look=(-0.9, 0.3), turn=-0.45, blink=blink(t, 3.4), t=t)
    return im, "clinic", cam(t, d, 1.08, 1.25, (0.55, 0.5), (0.5, 0.47))


def S_mom_speak(t, d):
    im = BGI("icu_l", 3).copy()
    ta = t + SHOT_T0[0]
    jx, jy = shake(t, 1.0)
    mom_with_photo(im, 540 + jx, 820 + jy, 210, t, expr="grief", look=(-0.55, -0.05), turn=-0.3, tears=3,
                   red_eyes=1, flush=1, mouth=mouth_at(ta), blink=blink(t, 3.1, 0.6))
    return im, "clinic", cam(t, d, 1.0, 1.15, (0.5, 0.45), (0.5, 0.42))


def S_photo_chest(t, d):
    im = canvas((150, 124, 96))
    p = pen(im)
    p.d.rectangle([0, 0, W, H], fill=(178, 156, 128))
    p.d.polygon([(380, 0), (700, 0), (540, 700)], fill=(236, 230, 220))
    glow(im, 300, 300, 900, (255, 240, 210), 0.3)
    photo_hold(im, 540, 780, family_photo(), 780, (232, 192, 166), (178, 156, 128), rot=3, t=t, tremble=2.0)
    return im, "clinic", cam(t, d, 1.0, 1.12, (0.5, 0.42))


def S_du_speechless(t, d):
    im = BGI("icu_r", 3).copy()
    put(im, 540, 880 + breathe(t, 2), who="du", outfit="scrubs", expr="shock" if t < 1.4 else "torn", r=205,
        look=(0.7, 0.05), turn=0.25, pupil=0.75 if t < 1.4 else 1.0, tears=2, red_eyes=1, mouth=0.12,
        blink=blink(t, 4.5, 2.0))
    return im, "clinic", cam(t, d, 1.0, 1.1, (0.48, 0.45))


def S_bro_final(t, d):
    im = BGI("stair_t", 3).copy()
    jx, jy = shake(t, 1.6)
    put(im, 540 + jx, 860 + jy, who="bro", outfit="wool", expr="despair", r=205, look=(0, 0), pale=1, tears=3,
        red_eyes=1, flush=1, mouth=0.15, blink=blink(t, 3.0), rim=(170, 230, 210))
    return im, "cold", cam(t, d, 1.0, 1.15, (0.55, 0.46), (0.5, 0.43))


def S_bro_plea(t, d):
    """The surgeon breaks down: 'Hilf mir ein letztes Mal, Großer … ich flehe dich an!'"""
    im = BGI("stair_t", 3).copy()
    ta = t + SHOT_T0[0]
    sob = 1.0 + 1.5 * clamp01((ta - T("bro2", "ich") + 0.15) / 0.3)
    jx, jy = shake(t, 1.3 * sob)
    hy = 860 + jy + 6 * math.sin(t * 2 * math.pi * 2.2) * (sob - 1)      # sobbing shoulders
    put(im, 540 + jx, hy, who="bro", outfit="wool", expr="despair", r=215, look=(0, -0.08), tilt=0.15, pale=1,
        tears=3, red_eyes=1, flush=1, mouth=mouth_at(ta), blink=blink(t, 2.6, 0.4), rim=(170, 230, 210))
    return im, "cold", cam(t, d, 1.02, 1.28, (0.5, 0.46), (0.5, 0.4))


def S_mom_final(t, d):
    im = BGI("icu_l", 3).copy()
    jx, jy = shake(t, 1.0)
    mom_with_photo(im, 540 + jx, 820 + jy, 200, t, expr="grief", look=(0.2, 0.85), tilt=0.5, tears=3, red_eyes=1,
                   flush=1, blink=blink(t, 2.7))
    return im, "clinic", cam(t, d, 1.05, 1.12, (0.5, 0.48))


def S_du_tears(t, d):
    im = BGI("icu_r", 3).copy()
    put(im, 540, 860 + breathe(t, 2), who="du", outfit="scrubs", expr="torn", r=225, look=(0.05, 0.1), tears=3,
        red_eyes=1, flush=1, blink=blink(t, 3.8, 0.9))
    return im, "clinic", cam(t, d, 1.0, 1.15, (0.5, 0.44), (0.5, 0.41))


def S_alone(t, d):
    im = BGI("icu").copy()
    vc = B.VIEWS["icu"]["wide"]
    im = Image.blend(im, canvas((40, 52, 70)), 0.35)
    chairs(im, vc, (-0.86, -0.28, 0.3), 2.65, (26, 74, 140))
    sit = ease(clamp01((t - 0.35) / 0.9))
    x, fy, r = place(vc, 0.0, 2.5)
    figure(im, x, fy, r, sit=sit, arms="knees" if sit > 0.5 else "hang", who="du", outfit="scrubs", expr="torn",
           look=(0, 0.3 + 0.4 * sit), tilt=0.3 + 0.4 * sit, tears=2, red_eyes=1, blink=blink(t, 3.4, 0.5),
           rim=(140, 180, 230), t=t)
    return im, "cold", cam(t, d, 1.0, 1.25, (0.5, 0.52), (0.5, 0.5))


def S_du_ecu(t, d):
    im = BGI("icu_n", 5).copy()
    put(im, 540, 800 + breathe(t, 1.5), who="du", outfit="scrubs", expr="torn", r=290,
        look=(0, 0), tears=3, red_eyes=1, flush=1, blink=blink(t, 5.0, 2.5), rim=(140, 180, 230))
    return im, "cold", cam(t, d, 1.0, 1.12, (0.5, 0.42))


def S_black(t, d):
    im = canvas((0, 0, 0))
    a = clamp01((t - 0.05) / 0.3)
    if a > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(lay)
        al = int(255 * a)
        dr.text((W / 2, 560), "WAS WÜRDEST", font=font(F_BLACK, 96), fill=(255, 255, 255, al), anchor="mm")
        dr.text((W / 2, 675), "DU TUN?", font=font(F_BLACK, 96), fill=(255, 255, 255, al), anchor="mm")
        lay.alpha_composite(choice_pill("A", "IHN RETTEN", (214, 40, 48), a), (int(W / 2 - 330), 790))
        lay.alpha_composite(choice_pill("B", "DIE WAHRHEIT", (34, 120, 220), a), (int(W / 2 - 330), 940))
        dr.text((W / 2, 1140), "Schreib A oder B in die Kommentare ↓", font=font(F_SUB, 46),
                fill=(255, 255, 255, int(al * 0.9)), anchor="mm")
        im.alpha_composite(lay)
    return im, None, None


def choice_pill(letter, text, col, a=1.0):
    im = Image.new("RGBA", (660, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    al = int(255 * a)
    d.rounded_rectangle([0, 0, 659, 119], 60, fill=(20, 20, 24, int(al * 0.85)), outline=col + (al,), width=6)
    d.ellipse([14, 14, 106, 106], fill=col + (al,))
    d.text((60, 60), letter, font=font(F_BLACK, 62), fill=(255, 255, 255, al), anchor="mm")
    d.text((140, 60), text, font=font(F_BLACK, 58), fill=(255, 255, 255, al), anchor="lm")
    return im


SHOT_T0 = [0.0]


def build_shots():
    s = []

    def add(t, fn):
        s.append((t, fn))

    add(0.0, S_hook)
    add(4 * HOOK_CUT, S_gate_wide)
    add(T("n1", "um") - 0.1, S_gate_cu)
    add(T("n2") - 0.15, S_wheel)
    add(T("n2", "23") - 0.05 if any(norm(w["text"]) == "23" for w in SEG["n2"]["words"]) else T("n2") + 0.9, S_crash)
    add(T("n2", "du", 1) - 0.1, S_photo)
    add(T("n2", "doch") - 0.1, S_cuffs)
    add(T("n2", "zerstörte") - 0.05, S_bars)
    add(T("n3") - 0.15, S_lobby_bro)
    add(T("n3", "neurochirurg") + 0.15, S_watch)
    add(T("n3b") - 0.1, S_job)
    add(T("n4") - 0.2, S_door)
    add(T("n4", "bei") - 0.1, S_two_door)
    add(T("n4", "patient") - 0.35, S_du_shock)
    add(T("bro") - 0.25, S_bro_speak)
    add(T("bro", end=True) + 0.1, S_du_silent)
    add(T("n5", "könnte") - 0.1, S_kids)
    add(T("n5", "aber") - 0.1, S_du_down)
    add(T("n5", end=True) + 0.1, S_wait)
    add(T("mom", "seine") - 0.08, S_photo_chest)
    add(T("mom", "bitte") - 0.15, S_mom_speak)
    add(T("mom2", "nur") - 0.1, S_du_speechless)
    add(T("bro2") - 0.15, S_bro_plea)
    add(T("n7a") - 0.05, S_bars)
    add(T("n7a", "jetzt") - 0.1, S_mom_final)
    add(T("n7a", "familie") - 0.05, S_du_tears)
    add(T("n7b") - 0.1, S_alone)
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


SUB_Y = 1330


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
            im.alpha_composite(s, (int(W / 2 - s.width / 2), SUB_Y))
            return


HOOKS = [  # (start, end, lines) – big kicker text over the cold open
    (0.0, 2.6, [("5 JAHRE KNAST", (235, 40, 46)), ("FÜR SEINEN BRUDER.", (255, 255, 255))]),
    (2.6, 4.65, [("JETZT VERLANGT ER", (255, 255, 255)), ("ES NOCHMAL.", (235, 40, 46))]),
]


@lru_cache(4)
def hook_img(i):
    lines = HOOKS[i][2]
    im = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (txt, col) in enumerate(lines):
        f = font(F_BLACK, 92 if k == 0 else 84)
        y = 90 + k * 120
        for dx, dy in ((0, 7), (4, 7), (-4, 7)):
            d.text((W / 2 + dx, y + dy), txt, font=f, fill=(0, 0, 0, 170), anchor="mm")
        d.text((W / 2, y), txt, font=f, fill=col, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    return im


def draw_hook(im, t):
    for i, (t0, t1, _) in enumerate(HOOKS):
        if t0 <= t < t1:
            h = hook_img(i)
            u = t - t0
            sc = 1.0 + 0.12 * (1 - ease(clamp01(u / 0.15)))     # punch-in
            a = min(1.0, clamp01((t1 - t) / 0.15))
            if sc > 1.001:
                h = h.resize((int(h.width * sc), int(h.height * sc)), Image.BILINEAR)
            if a < 1:
                h = h.copy()
                h.putalpha(h.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(h, (int(W / 2 - h.width / 2), int(345 - h.height / 2)))


def draw_choices(im, t):
    """A/B options pop up while the narrator asks the final question (comment bait)."""
    end = SHOTS[-1][0]
    for t0, letter, text, col, y in ((T("n7b", "retten"), "A", "IHN RETTEN", (214, 40, 48), 250),
                                     (T("n7b", "wahrheit"), "B", "DIE WAHRHEIT", (34, 120, 220), 400)):
        if t0 - 0.1 <= t < end:
            u = clamp01((t - t0 + 0.1) / 0.15)
            p = choice_pill(letter, text, col, u)
            sc = 0.8 + 0.2 * ease(u)
            p = p.resize((int(p.width * sc), int(p.height * sc)), Image.BILINEAR)
            im.alpha_composite(p, (int(W / 2 - p.width / 2), int(y - p.height / 2 + 60)))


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
    global SUB_Y
    SUB_Y = 1330
    im, look, cm = fn(lt, d)
    if cm:
        z, fx, fy = cm
        z *= 1 + 0.004 * math.sin(t * 0.9)           # tiny hand-held breathing of the camera
        fx += 0.002 * math.sin(t * 0.7 + 1)
        fy += 0.002 * math.sin(t * 0.6)
        if z > 1.001:
            bw, bh = int(W * z), int(H * z)
            big = im.resize((bw, bh), Image.BICUBIC)
            ox = int(min(max(fx * bw - W / 2, 0), bw - W))
            oy = int(min(max(fy * bh - H * 0.45, 0), bh - H))
            im = big.crop((ox, oy, ox + W, oy + H))
    if look:
        a = grade(im, look)
        a = a * vignette() + grain(i % 6) * (0.09 if look == "flash" else 0.05)
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    draw_hook(im, t)
    draw_choices(im, t)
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
    # cold open: hard hits on every flash cut + riser
    for k in range(4):
        put_(add(tone(38, 0.9, 0.3, (1, 0.5, 0.25)), bandnoise(int(0.25 * SR), 80, 6000, rng) *
                 env(int(0.25 * SR), 0.0005, 0.04)), k * HOOK_CUT, 0.75)
    put_(bandnoise(int(1.2 * SR), 300, 8000, rng) * np.linspace(0, 1, int(1.2 * SR)) ** 2, 0.0, 0.12)
    # gate slam
    tg = shot_t["S_gate_wide"]
    put_(add(tone(42, 1.2, 0.35, (1, 0.5, 0.2)), bandnoise(int(0.6 * SR), 60, 2500, rng) * env(int(0.6 * SR), 0.001, 0.06)),
         tg + 0.4, 0.95)
    for f in (233, 377, 610):
        put_(tone(f, 1.6, 0.6, (1,)), tg + 0.4, 0.05)
    # whoosh + ding when the A/B options pop
    for tt in (T("n7b", "retten"), T("n7b", "wahrheit")):
        put_(tone(880, 0.6, 0.25, (1, 0.5)), tt - 0.1, 0.06)
        put_(bandnoise(int(0.3 * SR), 1000, 7000, rng) * np.linspace(1, 0, int(0.3 * SR)), tt - 0.25, 0.05)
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
    hb = shot_t["S_bro_plea"]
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
    with Pool(min(len(BG_SPECS), os.cpu_count())) as pool:   # pre-build all backgrounds once
        pool.map(make_bg, list(BG_SPECS))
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
