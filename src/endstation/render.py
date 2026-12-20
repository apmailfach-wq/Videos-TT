"""Render endstation-fuehrerschein.mp4 (1080x1920, 30 fps): schedule, captions, lip sync, sound design."""
import json
import math
import os
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "fuehrerschein"))
STYLE = os.environ.get("STYLE", "2d")
if STYLE == "2d":
    import scenes2d as S  # noqa: E402
else:
    import shots as S  # noqa: E402
from flat import ease_io  # noqa: E402
from core import (F_INTER, FPS, H, ROOT, W, WHITE, YELLOW, bloom, clamp01, ease_out, font, paste_c,
                  vignette_img, zoom_frame)  # noqa: E402

BUILD = ROOT / "build" / "endstation"
OUT = ROOT / os.environ.get("VIDEO_OUT", "endstation-fuehrerschein.mp4")
TL = json.loads((BUILD / "timeline.json").read_text())
LINES = {l["id"]: l for l in TL["lines"]}
TOTAL = TL["total"]
NFRAMES = int(math.ceil(TOTAL * FPS))
SR = 48000


def st(i):
    return LINES[i]["start"]


def en(i):
    return LINES[i]["start"] + LINES[i]["speech"]


def wd(i, word, occ=0):
    n = 0
    for w in LINES[i]["words"]:
        if w["text"].strip(".,:!?…—").lower().startswith(word.lower()):
            if n == occ:
                return st(i) + w["start"]
            n += 1
    raise KeyError((i, word))


# ------------------------------------------------------------------ schedule
GATES = {}
def build_schedule():
    sch = []

    def add(fn, a, b, punch=True, whoosh=True, name=""):
        sch.append(dict(fn=fn, a=a, b=b, punch=punch, whoosh=whoosh, name=name or getattr(fn, "__name__", "?")))

    a2 = st("e1") - 0.25
    add(S.shot_tunnel_rush, 0.0, a2, punch=False, whoosh=False)
    a3 = st("e2") - 0.1
    t_dir = wd("e1", "Direkt") - a2
    t_turn = wd("e1", "biegt") - a2
    GATES["turn"] = a2 + t_turn
    add(lambda lt, d, T: S.shot_street(lt, d, T, t_direkt=t_dir, t_turn=t_turn), a2, a3, name="street")
    a4 = en("e2") + 0.05
    t_bis, t_platt, t_pol = wd("e2", "Bis") - a3, wd("e2", "platt") - a3, wd("e2", "Polizei") - a3
    stops = lambda lt, d, T: S.shot_stops(lt, d, T, t_bis, t_platt, t_pol)  # noqa: E731
    add(stops, a3, a4, name="stops")
    a5 = wd("e3", "gewartet") - 0.05
    add(lambda lt, d, T: S.shot_freeze(lt, d, T, src=lambda: stops(a4 - a3 - 0.01, a4 - a3, a4)), a4, a5,
        punch=False, whoosh=False, name="freeze")
    a6 = st("oma1") - 0.35
    add(S.shot_platform_wait, a5, a6, name="platform_wait")
    a7 = st("fah1") - 0.1
    add(lambda lt, d, T: S.shot_car_arrive(lt, d, T, t_door=0.3), a6, a7, name="car_arrive")
    a8 = st("oma2") - 0.08
    add(S.shot_close("fahrer", bg="interior", worried=True, sweat=True), a7, a8, name="close_fahrer")
    a9 = en("oma2") - 0.05
    add(S.shot_close("oma", arm_r=-100, zoom=0.08), a8, a9, name="close_oma")
    a10 = st("durch") + 0.45
    add(S.shot_slide_over, a9, a10, name="slide_over")
    a11 = st("kon1") - 0.25
    t_slam = wd("durch", "Kofferraum") + 0.5 - a10
    hop_dt = max(0.12, min(0.32, (t_slam - 0.1) / len(S.CROWD)))
    add(lambda lt, d, T: S.shot_squeeze(lt, d, T, t_slam=t_slam, hop_dt=hop_dt), a10, a11, name="squeeze")
    a12 = st("pol") - 0.2
    add(lambda lt, d, T: S.shot_interior(lt, d, T, t_kon1=st("kon1") - a11, t_fah2=st("fah2") - a11,
                                         t_kon2=st("kon2") - a11, t_quiet=en("kon2") + 0.1 - a11),
        a11, a12, name="interior")
    a13 = st("oma3") - 0.2
    add(S.shot_cop, a12, a13, name="cop")
    a14 = st("e4") - 0.2
    add(S.shot_close("oma", arm_r=-95, extra=S._watch, zoom=0.04, x=440), a13, a14, name="oma_watch")
    a15 = st("navi2") - 0.4
    add(S.shot_tow, a14, a15, name="tow")
    a16 = TL["total"] - 0.3
    add(S.shot_black_navi, a15, a16, punch=False, whoosh=False, name="black_navi")
    add(lambda lt, d, T: S.shot_tunnel_rush(lt, d, T, title=False, navi=False), a16, TOTAL, punch=False,
        name="loop")
    return sch


SCH = build_schedule()


def shot_at(T):
    cur = SCH[0]
    for s in SCH:
        if T >= s["a"]:
            cur = s
    return cur


# ------------------------------------------------------------------ lip sync
ENV = {}


def load_envs():
    for l in TL["lines"]:
        with wave.open(l["wav"]) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        hop = SR // FPS
        n = len(a) // hop
        rms = np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1))
        ENV[l["id"]] = rms / (rms.max() + 1e-6)


def mouth(who, T):
    for l in TL["lines"]:
        if l["speaker"] == who and l["start"] <= T < l["start"] + l["dur"]:
            e = ENV[l["id"]]
            i = int((T - l["start"]) * FPS)
            if 0 <= i < len(e):
                return float(np.clip(e[i] * 1.5, 0, 1))
    return 0.0


# ------------------------------------------------------------------ captions (big, yellow)
CAP_NAME = {"oma": "OMA", "fahrer": "FAHRER", "durch": "DURCHSAGE", "kontr": "KONTROLLEUR", "pol": "POLIZIST"}
TAG_COL = {"oma": (200, 130, 255), "fahrer": (180, 186, 205), "durch": (255, 255, 255), "kontr": (255, 90, 90),
           "pol": (110, 170, 255)}
NO_CAPS = {"navi1", "navi2"}


def build_caps():
    caps = []
    for l in TL["lines"]:
        if l["id"] in NO_CAPS:
            continue
        words = [dict(text=w["text"], a=l["start"] + w["start"], b=l["start"] + w["end"]) for w in l["words"]]
        script_words = l["text"].replace("…", "").split()
        chunk, j = [], 0
        for w in words:
            if chunk and (len(chunk) >= 3 or sum(len(x["text"]) for x in chunk) + len(w["text"]) > 16):
                caps.append((l, chunk))
                chunk = []
            chunk.append(w)
            j += len(w["text"].split())
            if j - 1 < len(script_words) and script_words[j - 1][-1] in ",.:!?":
                caps.append((l, chunk))
                chunk = []
        if chunk:
            caps.append((l, chunk))
    out = []
    for i, (l, ch) in enumerate(caps):
        nxt = caps[i + 1][1][0]["a"] if i + 1 < len(caps) else TOTAL
        out.append(dict(line=l, words=ch, a=ch[0]["a"], b=min(nxt, ch[-1]["b"] + 0.45)))
    return out


CAPS = build_caps()


@lru_cache(maxsize=4096)
def cap_img(ci, act):
    c = CAPS[ci]
    spk = c["line"]["speaker"]
    f = font(F_INTER, 92)
    sp = f.getlength(" ")
    texts = [w["text"].upper() for w in c["words"]]
    ws = [f.getlength(t) for t in texts]
    tw = sum(ws) + sp * (len(ws) - 1)
    hh = 160 + (62 if spk in CAP_NAME else 0)
    im = Image.new("RGBA", (int(tw + 80), hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = hh - 80
    if spk in CAP_NAME:
        tag = CAP_NAME[spk]
        tf = font(F_INTER, 34)
        tl = tf.getlength(tag)
        d.rounded_rectangle([im.width / 2 - tl / 2 - 18, 6, im.width / 2 + tl / 2 + 18, 54], radius=24,
                            fill=TAG_COL[spk])
        d.text((im.width / 2, 30), tag, font=tf, fill=(10, 10, 20), anchor="mm")
    x = 40
    for i, (t, ww) in enumerate(zip(texts, ws)):
        d.text((x, y), t, font=f, fill=YELLOW, anchor="lm",
               stroke_width=12, stroke_fill=(0, 0, 0))
        x += ww + sp
    return im


def draw_caps(frame, T):
    for ci, c in enumerate(CAPS):
        if c["a"] <= T < c["b"]:
            act = max([i for i, w in enumerate(c["words"]) if T >= w["a"]] or [0])
            img = cap_img(ci, act)
            p = clamp01((T - c["a"]) / 0.12)
            sc = (0.8 + 0.2 * ease_out(p) + 0.05 * math.sin(p * math.pi)) * min(1.0, 1010 / img.width)
            paste_c(frame, img, W / 2, 1590, sc)
            return


# ------------------------------------------------------------------ frame
VIG = None


def init():
    global VIG
    load_envs()
    S.CTX["mouth"] = mouth
    VIG = vignette_img()
    if STYLE == "2d":
        S.init_caps(TL, TOTAL)


OWN_CAMERA = {"shot_tunnel_rush", "street", "loop", "black_navi"}
LINE_STARTS = [l["start"] for l in TL["lines"]]


def render_frame(fi):
    T = fi / FPS
    s = shot_at(T)
    lt = T - s["a"]
    f = s["fn"](lt, s["b"] - s["a"], T)
    if f.size != (W, H):
        f = f.resize((W, H))
    if s["punch"] and lt < 0.18:
        f = zoom_frame(f, 1 + 0.06 * (1 - ease_out(lt / 0.18)))
    if STYLE == "2d" and s["name"] not in OWN_CAMERA:
        # never a still frame: slow push-in over every shot + a small punch on every new spoken line
        z = 1 + 0.05 * ease_io(clamp01(lt / max(0.5, s["b"] - s["a"])))
        for ls in LINE_STARTS:
            d = T - ls
            if 0 <= d < 0.22 and ls - s["a"] > 0.3:
                z *= 1 + 0.035 * (1 - ease_out(d / 0.22))
        f = zoom_frame(f, z)
    if STYLE == "2d":
        out = f.convert("RGBA")
        S.overlay(out, T, s["name"])
        S.draw_caps(out, T)
        return out.convert("RGB").tobytes()
    out = bloom(f, 0.7, 170).convert("RGBA")
    out.alpha_composite(VIG)
    draw_caps(out, T)
    return out.convert("RGB").tobytes()


# ------------------------------------------------------------------ audio
def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def tone(f, dur, a=0.002, d=0.2):
    n = int(dur * SR)
    ph = 2 * np.pi * np.cumsum(np.full(n, f)) / SR
    return np.sin(ph) * env(n, a, d)


def noise(dur, rng):
    return rng.standard_normal(int(dur * SR))


def lowpass(x, alpha):
    from scipy.signal import lfilter  # noqa
    return lfilter([alpha], [1, alpha - 1], x)


def fx_whoosh(rng):
    n = int(0.38 * SR)
    u = np.linspace(0, 1, n)
    return lowpass(noise(0.38, rng), 0.12) * np.sin(np.pi * u) ** 1.4 * 2.2


def fx_rumble(dur, rng, f0=38):
    n = int(dur * SR)
    t = np.arange(n) / SR
    eng = np.sin(2 * np.pi * (f0 + 6 * np.sin(t * 2)) * t) * 0.5
    return (eng + lowpass(noise(dur, rng), 0.02) * 2.5) * np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.2)


def fx_engine(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(55 + 15 * np.sin(t * 1.3)) / SR
    return (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.12 * np.minimum(1, t / 0.3)


def fx_bump(rng):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (55 + 70 * np.exp(-t * 30)) * t) * env(n, 0.001, 0.1) * 1.3 + noise(
        0.3, rng) * env(n, 0.0005, 0.015) * 0.5


def fx_pop_tyre(rng):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    bang = noise(0.6, rng) * env(n, 0.0005, 0.04) * 1.6
    hiss = (noise(0.6, rng) - lowpass(noise(0.6, rng), 0.3)) * env(n, 0.02, 0.35) * 0.5
    return bang + hiss + np.sin(2 * np.pi * 70 * t) * env(n, 0.001, 0.08)


def fx_scratch(rng):
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    f = 300 + 900 * np.abs(np.sin(2 * np.pi * 3.2 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sign(np.sin(ph)) * 0.25 + noise(0.55, rng) * 0.35) * env(n, 0.005, 0.25)


def fx_screech(rng):
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(2400 + 300 * np.sin(2 * np.pi * 9 * t)) / SR
    return (np.sin(ph) * 0.35 + noise(0.7, rng) * 0.12) * env(n, 0.01, 0.4)


def fx_door(rng):
    return fx_bump(rng) * 0.8


def fx_gong():
    return (tone(784, 1.0, d=0.5) * 0.5 + np.concatenate([np.zeros(int(0.35 * SR)), tone(622, 0.9, d=0.5)])[
        :int(1.0 * SR)] * 0.5) * 0.7


def fx_pop():
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(700 + 1200 * t / t[-1]) / SR) * env(n, 0.002, 0.03) * 0.7


def fx_slam(rng):
    return fx_bump(rng) * 1.4 + np.concatenate([noise(0.05, rng) * 0.6, np.zeros(int(0.25 * SR))])[
        :int(0.3 * SR)]


def fx_cricket(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    chirp = (np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 30 * t) > 0) * ((t * 1.6) % 1 < 0.25))
    return chirp * 0.08


def fx_siren(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.where((t * 1.6) % 1 < 0.5, 466, 622)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * 0.3 * np.minimum(1, t / 0.3)


def fx_winch(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(120 + 30 * t) / SR
    return (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.1 * np.minimum(1, t / 0.2)


def fx_beep(f=1500, dur=0.09):
    return tone(f, dur, d=1.0) * 0.3


def fx_hit():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (40 + 60 * np.exp(-t * 8)) * t) * env(n, 0.002, 0.5)


def music(total, gates):
    """Dark, driving pulse (part 1) / lighter comedy bounce (part 2)."""
    rng = np.random.default_rng(5)
    n = int(total * SR) + SR
    out = np.zeros(n)
    bpm = 110
    bs = 60 / bpm
    kn = int(0.28 * SR)
    kt = np.arange(kn) / SR
    kick = np.sin(2 * np.pi * (45 + 110 * np.exp(-kt * 28)) * kt) * env(kn, 0.001, 0.14)
    hat = np.diff(rng.standard_normal(int(0.03 * SR) + 1)) * env(int(0.03 * SR), 0.0005, 0.008) * 0.3
    snap = lowpass(rng.standard_normal(int(0.12 * SR)), 0.5) * env(int(0.12 * SR), 0.001, 0.04) * 0.5
    t, i = 0.0, 0
    split = gates["part2"]

    def put(sig, at, g=1.0):
        seg = sig[: max(0, n - at)]
        out[at:at + len(seg)] += seg * g
    while t < total:
        s0 = int(t * SR)
        put(kick, s0, 0.9)
        if t < split:  # tense: pulsing low drone notes
            L = int(bs * SR)
            bt = np.arange(L) / SR
            f = [41.2, 41.2, 43.65, 38.9][(i // 4) % 4]
            put(np.sin(2 * np.pi * f * bt) * np.exp(-bt / 0.4) * 0.4, s0)
            for k in range(4):
                put(hat, s0 + int(k * bs / 4 * SR), 0.6)
        else:  # bouncy comedy: plucks + snaps
            if i % 2 == 1:
                put(snap, s0, 0.8)
            notes = [261.6, 329.6, 392.0, 329.6, 293.7, 349.2, 440.0, 349.2]
            fq = notes[i % 8]
            L = int(bs / 2 * SR)
            bt = np.arange(L) / SR
            pl = (np.sin(2 * np.pi * fq * bt) + 0.3 * np.sin(4 * np.pi * fq * bt)) * np.exp(-bt / 0.09) * 0.25
            put(pl, s0)
            put(pl * 0.6, s0 + L)
            for k in range(2):
                put(hat, s0 + int(k * bs / 2 * SR), 0.5)
        t += bs
        i += 1
    tt = np.arange(n) / SR
    g = np.ones(n)
    for a, b in gates["mute"]:
        g[(tt >= a) & (tt < b)] = 0.0
    return out * g


def build_audio(path):
    rng = np.random.default_rng(7)
    n = int((TOTAL + 1) * SR)
    voice = np.zeros(n)
    for l in TL["lines"]:
        with wave.open(l["wav"]) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if l["speaker"] == "durch":  # PA: band-limited + small echo
            a = lowpass(a - lowpass(a, 0.05), 0.5) * 1.6
            e = np.zeros(len(a) + int(0.12 * SR))
            e[:len(a)] += a
            e[int(0.12 * SR):] += a * 0.35
            a = e
        if l["speaker"] == "navi":
            a = a * 1.25
        i = int(l["start"] * SR)
        seg = a[: n - i]
        voice[i:i + len(seg)] += seg
    sfx = np.zeros(n)

    def put(sig, T, g=1.0):
        i = int(max(0, T) * SR)
        seg = sig[: max(0, n - i)]
        sfx[i:i + len(seg)] += seg * g

    sch = {s["name"]: s for s in SCH}
    for s in SCH:
        if s["whoosh"]:
            put(fx_whoosh(rng), s["a"] - 0.15, 0.25)
    put(fx_hit(), 0.0, 0.9)
    put(fx_screech(rng), 0.0, 0.55)
    put(fx_whoosh(rng), 0.3, 0.9)
    for k in range(10):  # sparks crackle
        put(fx_pop(), 0.05 + k * 0.13 + rng.uniform(0, 0.05), 0.35)
    put(fx_rumble(sch["street"]["a"], rng), 0.0, 0.5)
    for k in range(3):
        put(fx_beep(1300), 0.55 + k * 0.18 - 0.4, 0.8)
    st2 = sch["street"]["a"]
    put(fx_engine(sch["stops"]["a"] - st2), st2, 1.0)
    put(fx_bump(rng), GATES["turn"], 1.0)
    put(fx_bump(rng), GATES["turn"] + 0.8, 1.0)
    put(fx_screech(rng), GATES["turn"] + 0.75, 0.5)
    put(fx_whoosh(rng), GATES["turn"] + 0.9, 0.8)
    a3 = sch["stops"]["a"]
    put(fx_rumble(sch["stops"]["b"] - a3, rng, 44), a3, 0.45)
    put(fx_pop_tyre(rng), wd("e2", "platt"), 1.0)
    put(fx_hit(), wd("e2", "Polizei") + 0.15, 0.6)
    put(fx_scratch(rng), sch["freeze"]["a"], 1.0)
    for x in (sch["freeze"]["a"] + 0.12, sch["freeze"]["a"] + 0.3):
        put(fx_bump(rng), x + 0.05, 1.0)
    put(fx_engine(1.0), sch["platform_wait"]["b"] - 0.8, 0.8)
    put(fx_screech(rng), sch["car_arrive"]["a"] + 0.05, 0.8)
    put(fx_door(rng), sch["car_arrive"]["a"] + 0.32, 0.9)
    put(fx_door(rng), sch["slide_over"]["a"] + 0.6, 0.8)
    put(fx_gong(), st("durch") - 0.45, 0.6)
    sq = sch["squeeze"]
    tt = sq["a"]
    k = 0
    hop_dt = max(0.12, min(0.32, (wd("durch", "Kofferraum") + 0.4 - sq["a"]) / len(S.CROWD)))
    while k < len(S.CROWD):
        put(fx_pop(), tt + hop_dt, 0.9)
        tt += hop_dt
        k += 1
    put(fx_slam(rng), wd("durch", "Kofferraum") + 0.5, 1.2)
    put(fx_pop(), st("kon1") - 0.25, 0.8)
    put(fx_cricket(st("pol") - en("kon2") - 0.4), en("kon2") + 0.2, 1.0)
    put(fx_siren(st("oma3") - st("pol") + 0.3), sch["cop"]["a"], 0.5)
    put(fx_pop(), st("oma3") + 0.2, 0.7)
    put(fx_winch(2.0), sch["tow"]["a"] + 0.3, 1.0)
    put(fx_hit(), sch["tow"]["a"] + 0.15, 0.7)
    put(fx_hit(), sch["black_navi"]["a"], 0.6)
    tb = sch["black_navi"]["a"] + 0.15
    for k in range(16):
        put(fx_beep(2000, 0.02), tb + k * 0.09, 0.25)
    for k in range(3):  # error pings while the navi flashes red
        put(fx_beep(880, 0.12), sch["black_navi"]["a"] + 1.75 + k * 0.25, 0.6)
    put(fx_winch(sch["loop"]["a"] - sch["black_navi"]["a"]), sch["black_navi"]["a"], 0.6)
    put(fx_hit(), sch["loop"]["a"], 0.5)
    gates = dict(part2=sch["freeze"]["b"],
                 mute=[(sch["freeze"]["a"], sch["freeze"]["b"]), (en("kon2") + 0.05, st("pol") - 0.2),
                       (sch["loop"]["a"], TOTAL + 1)])
    mus = music(TOTAL, gates)
    venv = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    duck = 1 - np.clip(venv * 12, 0, 0.7)
    mix = voice + sfx * 0.55 + mus[:n] * 0.25 * duck
    mix *= np.minimum(1, (n - np.arange(n)) / (0.3 * SR))
    mix /= max(1e-6, np.abs(mix).max()) / 0.95
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32000).astype(np.int16).tobytes())


SCENES = [  # (shot names, label) -> cut list for the AI clips
    (("shot_tunnel_rush",), "1  Tunnel (KI-Clip 1)"),
    (("street",), "2  Auto auf die Gleise (KI-Clip 2)"),
    (("stops",), "3  Haltestellen + Reifen (KI-Clip 3)"),
    (("freeze",), "4a Standbild + 'FREI ERFUNDEN' (mache ich)"),
    (("platform_wait",), "4b Bahnsteig, Oma wartet (KI-Clip 4)"),
    (("car_arrive",), "5a Auto hält, Oma reißt Tür auf (KI-Clip 5a)"),
    (("close_fahrer",), "5b Fahrer: 'Ich … äh …' (KI-Clip 5b)"),
    (("close_oma",), "5c Oma: 'Rutsch rüber!' (KI-Clip 5c)"),
    (("slide_over",), "5d Fahrer rutscht rüber (KI-Clip 5d)"),
    (("squeeze",), "6  Alle quetschen sich rein (KI-Clip 6)"),
    (("interior",), "7  Kontrolleur (KI-Clip 7a + 7b)"),
    (("cop",), "8a Polizist nimmt den Führerschein (KI-Clip 8a)"),
    (("oma_watch",), "8b Oma schaut auf die Uhr (KI-Clip 8b)"),
    (("tow",), "9  Abschleppen (KI-Clip 9)"),
    (("black_navi",), "10 Schwarzbild + Navi (mache ich)"),
    (("loop",), "Loop: zurück auf Clip 1"),
]


def cut_list():
    by = {s["name"]: s for s in SCH}
    return [(by[n[0]]["a"], by[n[0]]["b"], label) for n, label in SCENES]


def export_audio():
    raw = BUILD / "mix_raw.wav"
    build_audio(raw)
    wav = ROOT / "endstation-tonspur.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11,volume=2.6dB,alimiter=limit=0.84:level=false", "-ar", "48000", "-t", f"{TOTAL:.3f}", str(wav)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "aac", "-b:a", "192k",
                    str(ROOT / "endstation-tonspur.m4a")], check=True)
    for a, b, label in cut_list():
        print(f"{a:6.2f}-{b:6.2f}  ({b - a:4.2f}s)  {label}")


def render_guide():
    """Low-cost preview: scene label + timecode + captions on dark frames, with the final audio."""
    from core import F_BLACK, text_img
    out = ROOT / "endstation-schnittvorlage.mp4"
    cuts = cut_list()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(ROOT / "endstation-tonspur.wav"), "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "26", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cache = {}
    for fi in range(NFRAMES):
        T = fi / FPS
        a, b, label = [c for c in cuts if c[0] <= T][-1]
        if label not in cache:
            bg = Image.new("RGBA", (W, H), (22, 22, 30, 255))
            paste_c(bg, text_img(label, 64, WHITE, F_INTER, max_w=950), W / 2, 700)
            cache[label] = bg
        f = cache[label].copy()
        d = ImageDraw.Draw(f)
        d.text((W / 2, 420), f"{T:05.2f} s", font=font(F_BLACK, 90), fill=YELLOW, anchor="mm")
        d.rectangle([90, 1000, 90 + 900 * (T - a) / max(0.01, b - a), 1020], fill=YELLOW)
        draw_caps(f, T)
        ff.stdin.write(f.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", out)


def main():
    init()
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        (BUILD / "stills").mkdir(exist_ok=True)
        for t in [float(x) for x in sys.argv[2:]]:
            Image.frombytes("RGB", (W, H), render_frame(int(t * FPS))).save(BUILD / "stills" / f"t{t:05.1f}.png")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "shots":
        for s in SCH:
            print(f'{s["a"]:6.2f}-{s["b"]:6.2f} {s["name"]}')
        return
    if len(sys.argv) > 1 and sys.argv[1] in ("audio", "guide"):
        export_audio()
        if sys.argv[1] == "guide":
            render_guide()
        return
    export_audio()
    audio = ROOT / "endstation-tonspur.wav"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(audio), "-vf", "setsar=1", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt",
           "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t",
           f"{NFRAMES / FPS:.3f}", "-shortest", str(OUT)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(NFRAMES), chunksize=4)):
            ff.stdin.write(buf)
            if i % 300 == 0:
                print(f"frame {i}/{NFRAMES}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", OUT, f"{NFRAMES / FPS:.2f}s")


if __name__ == "__main__":
    main()
