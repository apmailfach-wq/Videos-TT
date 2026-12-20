"""Rendert das komplette Bundesland-Ranking-Video mit Sound."""
import math, os, subprocess, sys, wave
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import W, H, OUT, LANDER, CX, CY, RINGS, BALL_R, FPS, font, emoji, text_c, ball_img, F_HEAD, F_B
from sim import simulate

SEED = int(os.environ.get("SEED", 49))
SPEED = float(os.environ.get("SPEED", 1.0))
OUTRO = 3.2
SR = 44100
frames, events, hits = simulate(SEED, tail=36)
S, SCY = 1.0, 866
def sp(x, y): return CX + (x - CX) * S, SCY + (y - CY) * S
BR = round(BALL_R * S)
N_SIM = len(frames)
N_MAIN = int(N_SIM / SPEED)
N = N_MAIN + int(OUTRO * FPS)
ev_by_frame = {f: (i, r) for f, i, r in events if r != 1}
WIN_I = events[-1][1]
FINAL_TWO = sorted(events, key=lambda e: e[2])[:2]   # Platz 1 und 2
T_FINAL = sorted(f for f, i, r in events if r == 3)[0]  # ab hier nur noch 2 drin


def sim_idx(j): return min(N_SIM - 1, int(j * SPEED))


def ranks_at(f): return {r: i for (ef, i, r) in events if ef <= f and r != 1}


def draw_rings_fast(img, gaps, pulse):
    pad = int(RINGS[-1] * S) + 50
    box = (CX - pad, SCY - pad, CX + pad, SCY + pad)
    lay = Image.new("RGBA", (2 * pad, 2 * pad)); d = ImageDraw.Draw(lay)
    for k, Rr in enumerate(RINGS):
        Rr = Rr * S
        g = math.degrees(gaps[k]); gw = math.degrees(R.GAP)
        p = pulse.get(k, 0)
        d.arc([pad - Rr, pad - Rr, pad + Rr, pad + Rr], g + gw, g - gw + 360, fill=R.RING_COL[k], width=int(12 + 8 * p))
    glow = lay.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(glow, box[:2]); img.alpha_composite(glow, box[:2]); img.alpha_composite(lay, box[:2])


def render_frame(j):
    if j < N_MAIN:
        f = sim_idx(j); fr = frames[f]
        pulse = {}
        for back in range(6):
            for (_, k) in hits[max(0, f - back)]:
                pulse[k] = max(pulse.get(k, 0), 1 - back / 6)
        img = R.BG.copy().convert("RGBA")
        draw_rings_fast(img, fr["gaps"], pulse)
        for i, (x, y, out, rank, lvl) in enumerate(fr["balls"]):
            if math.hypot(x - CX, y - CY) < RINGS[-1] + 75:
                X, Y = sp(x, y)
                img.alpha_composite(ball_img(i, BR), (int(X - BR), int(Y - BR)))
        rk = ranks_at(f)
        R.header(img, 16 - len(rk))
        # letztes Ereignis innerhalb 1.3 s -> Banner + Highlight
        recent = [(ef, i, r) for ef, i, r in events if r != 1 and ef <= f and f - ef < int(1.3 * FPS * SPEED)]
        hl = None
        d = ImageDraw.Draw(img)
        if recent:
            ef, i, r = recent[-1]; hl = r
            age = (f - ef) / (FPS * SPEED)
            s = min(1, age / 0.12)
            bw = int(760 * (0.6 + 0.4 * s)); bx = (W - bw) // 2; by = 1238
            d.rounded_rectangle([bx, by, bx + bw, by + 60], 22, fill="#e30613", outline="#fff", width=4)
            if s > .6:
                tx = f"RAUS! PLATZ {r}: {LANDER[i][1].upper()}"; fs = 34
                while d.textlength(tx, font=font(F_HEAD, fs)) > 720: fs -= 1
                text_c(d, by + 32, tx, font(F_HEAD, fs))
        elif f >= T_FINAL:
            a, b = LANDER[FINAL_TWO[0][1]][1].upper(), LANDER[FINAL_TWO[1][1]][1].upper()
            names = sorted([a, b])
            blink = (j // 8) % 2 == 0
            d.rounded_rectangle([140, 1238, 940, 1298], 22, fill="#ffd400" if blink else "#ffb000", outline="#fff", width=4)
            tx = f"FINALE: {names[0]} vs {names[1]}"; fs = 34
            while d.textlength(tx, font=font(F_HEAD, fs)) > 740: fs -= 1
            text_c(d, 1269, tx, font(F_HEAD, fs), fill="#111")
        R.ranking(img, rk, hl)
        return img.convert("RGB")
    # Outro: Sieger
    t = (j - N_MAIN) / FPS
    fr = frames[-1]
    rk = {r: i for (_, i, r) in events}
    img = R.BG.copy().convert("RGBA")
    draw_rings_fast(img, fr["gaps"], {})
    R.header(img, 1)
    R.ranking(img, rk, 1)
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse([CX - 450, SCY - 410, CX + 450, SCY + 410], fill=int(200 * min(1, t / .25)))
    m = m.filter(ImageFilter.GaussianBlur(60))
    img.paste(Image.new("RGBA", (W, H), (5, 8, 20, 255)), (0, 0), m)
    s = min(1, t / .35); s = 1 + 0.15 * math.sin(s * math.pi) if s < 1 else 1
    s *= min(1, t / .35) ** .5
    r = max(10, int(150 * s))
    img.alpha_composite(ball_img(WIN_I, r), (CX - r, SCY - 20 - r))
    if t > .35:
        k = min(1, (t - .35) / .25)
        img.alpha_composite(emoji("👑", int(150 * k) + 1), (CX - int(75 * k), SCY - 330 + int(60 * (1 - k))))
    d = ImageDraw.Draw(img)
    if t > .5:
        text_c(d, SCY + 205, f"PLATZ 1: {LANDER[WIN_I][1].upper()}", font(F_HEAD, 58), fill="#ffd400", stroke=6)
    if t > 1.0:
        fb = font(F_B, 38); tx = "Ossis vs. Wessis – wer hat recht?"
        tw = d.textlength(tx, font=fb); x = (W - tw - 54) // 2
        d.text((x, SCY + 282), tx, font=fb, fill="#fff", anchor="lm", stroke_width=3, stroke_fill="#000")
        img.alpha_composite(emoji("👇", 48), (int(x + tw + 8), SCY + 258))
    return img.convert("RGB")


# ---------------- Audio ----------------
def tone(freq, dur, vol, decay=30, kind="sine"):
    t = np.arange(int(SR * dur)) / SR
    w = np.sin(2 * np.pi * freq * t)
    if kind == "bell":
        w = w + 0.5 * np.sin(2 * np.pi * freq * 2.01 * t) + 0.25 * np.sin(2 * np.pi * freq * 3.02 * t)
    return vol * w * np.exp(-decay * t) * np.minimum(1, t * 400)


def build_audio(path):
    total = N / FPS + 0.5
    a = np.zeros(int(SR * total))
    def add(sig, t0):
        i = int(t0 * SR); e = min(len(a), i + len(sig)); a[i:e] += sig[:e - i]
    scale = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.7, 1318.5]
    last = -1
    for f, hs in enumerate(hits):
        if not hs: continue
        t = f / FPS / SPEED
        if t - last < 0.045: continue
        last = t
        k = hs[0][1]
        add(tone(scale[(k * 2 + f) % len(scale)], 0.18, 0.16, decay=26, kind="bell"), t)
    rng = np.random.default_rng(1)
    for f, i, r in events:
        if r == 1: continue
        t = f / FPS / SPEED
        n = rng.standard_normal(int(SR * .35)); env = np.linspace(0, 1, len(n)) ** 2 * np.exp(-np.linspace(0, 6, len(n)))
        sw = np.convolve(n, np.ones(30) / 30, "same") * env * 0.5
        add(sw, t - 0.1)
        add(tone(330, .5, .35, decay=7) + tone(247, .5, .25, decay=7), t)
    # Herzschlag im Finale
    tf = T_FINAL / FPS / SPEED; te = N_MAIN / FPS
    bt = tf
    while bt < te:
        add(tone(55, .25, .9, decay=18), bt); add(tone(50, .2, .6, decay=20), bt + .22); bt += .75
    # Fanfare
    for k, fr in enumerate([523.25, 659.25, 783.99, 1046.5]):
        add(tone(fr, 2.2, .3, decay=1.6, kind="bell"), te + 0.05 + k * .09)
    a = np.tanh(a * 1.2) * 0.8
    pcm = (a * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    wav = OUT / "audio.wav"; build_audio(wav)
    out = OUT / f"bundesland-ranking-seed{SEED}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for k, im in enumerate(p.imap(render_frame, range(N), chunksize=8)):
            ff.stdin.write(im.tobytes())
            if k % 300 == 0: print(k, "/", N, flush=True)
    ff.stdin.close(); ff.wait()
    print(out, N / FPS)
