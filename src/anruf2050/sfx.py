"""Sound design + mix for 'Anruf aus 2050'.

    python3 sfx.py [voice.mp3]   -> build/anruf2050/audio.wav (voice from 0.0 s + quiet SFX bed)

Without a voice file only the SFX bed is written (for previews).
"""
import subprocess
import sys

import numpy as np

from common import ROOT, DUR

SR = 48000
N = int(DUR * SR)
T = np.arange(N) / SR
rng = np.random.default_rng(7)
D = 5.9   # dream insert after 16.7 s (see splice.py)
BUILD = ROOT / "build" / "anruf2050"


def env(t0, a, d, s=0.0, r=0.0, hold=0.0):
    """Simple AD(S)R envelope starting at t0."""
    e = np.zeros(N)
    x = T - t0
    e += np.where((x >= 0) & (x < a), x / max(a, 1e-4), 0)
    e += np.where((x >= a) & (x < a + d), 1 - (1 - s) * (x - a) / max(d, 1e-4), 0)
    e += np.where((x >= a + d) & (x < a + d + hold), s, 0)
    e += np.where((x >= a + d + hold) & (x < a + d + hold + r), s * (1 - (x - a - d - hold) / max(r, 1e-4)), 0)
    return e


def lowpass(x, cut):
    k = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x)
    acc = 0.0
    # vectorised one-pole via lfilter-like cumulative trick is overkill; use FFT filter instead
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cut) ** 4)
    return np.fft.irfft(X, len(x))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / np.sqrt(1 + (f / hi) ** 4))
    return np.fft.irfft(X, len(x))


def window(a, b, fi=0.05, fo=0.05):
    return np.clip(np.minimum((T - a) / fi, (b - T) / fo), 0, 1)


def build_bed():
    L = np.zeros(N)
    R = np.zeros(N)
    # --- deep bass drone (whole video, swells, dips in the black moment, out at the end)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * T)
    drone = (np.sin(2 * np.pi * 41.2 * T) + 0.6 * np.sin(2 * np.pi * 61.8 * T + 0.4 * np.sin(2 * np.pi * 0.2 * T))
             + 0.3 * np.sin(2 * np.pi * 82.4 * T * (1 + 0.002 * np.sin(2 * np.pi * 0.07 * T))))
    air = lowpass(rng.normal(0, 1, N), 220) * 0.6
    dr = (drone * 0.22 + air * 0.25) * lfo
    dr *= np.clip(T / 1.2, 0, 1) * np.clip((27.5 + D - T) / 1.5, 0.15, 1)
    dr *= 1 - 0.5 * window(20.2 + D, 22.5 + D)
    L += dr
    R += dr * 0.95
    # --- phone vibration at the start (0–1.5 s) and softly again at the end
    def buzz(t0, t1, vol):
        g = window(t0, t1, 0.01, 0.01) * ((T % 0.6) < 0.42)
        b = np.sign(np.sin(2 * np.pi * 155 * T)) * 0.5 + np.sin(2 * np.pi * 310 * T) * 0.3
        return lowpass(b, 900) * g * vol
    v = buzz(0.0, 1.5, 0.22) + buzz(25.4 + D, 25.75 + D, 0.07) + buzz(27.0 + D, 27.35 + D, 0.06)
    L += v
    R += v
    # --- tap on 'Annehmen' + gold flash whoosh
    tap = lowpass(rng.normal(0, 1, N), 2500) * env(1.52, 0.002, 0.05) * 0.5
    L += tap
    R += tap
    for tb, vol in ((1.75, 0.35), (4.1, 0.18), (7.2, 0.18), (9.3, 0.16), (11.4, 0.16), (13.5, 0.16), (15.0, 0.18)):
        sweep = bandpass(rng.normal(0, 1, N), 300, 6000) * env(tb - 0.35, 0.33, 0.45) * vol
        shimmer = np.sin(2 * np.pi * (1800 + 900 * (T - tb)) * T) * env(tb, 0.01, 0.6) * vol * 0.12
        L += sweep + shimmer
        R += sweep * 0.8 + shimmer
    # --- particles forming '2050': rising sparkle
    sp = bandpass(rng.normal(0, 1, N), 4000, 12000) * env(2.0, 0.8, 0.4) * 0.12
    L += sp
    R += sp
    # --- face scan 'Biep' at 12.6 s
    biep = np.sin(2 * np.pi * 1760 * T) * env(12.6, 0.004, 0.02, 1.0, 0.03, 0.1) * 0.18
    biep += np.sin(2 * np.pi * 2350 * T) * env(12.76, 0.004, 0.02, 1.0, 0.03, 0.08) * 0.14
    L += biep
    R += biep
    # --- licence cracks + shatter
    for tc in (15.22, 15.4, 15.55, 15.7):
        c = bandpass(rng.normal(0, 1, N), 2000, 9000) * env(tc, 0.001, 0.04) * 0.35
        L += c
        R += c
    sh = bandpass(rng.normal(0, 1, N), 1500, 14000) * env(15.8, 0.005, 1.0) * 0.3
    L += sh
    R += sh * 0.9
    # --- heartbeat 17–18 s
    for tb0 in (17.0, 17.18, 17.72, 17.9):
        tb = tb0 + D
        amp = 0.55 if tb0 in (17.0, 17.72) else 0.38
        hb = np.sin(2 * np.pi * 52 * (T - tb)) * env(tb, 0.008, 0.16) * amp
        hb += lowpass(rng.normal(0, 1, N), 120) * env(tb, 0.005, 0.08) * amp * 0.6
        L += hb
        R += hb
    # --- radio static / interference 20–22.5 s (and fading under the outro)
    st = bandpass(rng.normal(0, 1, N), 900, 7000)
    crack = (rng.random(N) < 0.0009) * rng.normal(0, 6, N)
    crack = bandpass(crack, 500, 8000)
    gate = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 7.3 * T) + np.sin(2 * np.pi * 3.1 * T))
    stw = window(19.9 + D, 22.5 + D, 0.3, 0.2) * gate * 0.13 + window(22.5 + D, 24.9 + D, 0.01, 0.3) * 0.05
    L += (st + crack) * stw
    R += (st * 0.9 + crack) * stw
    whine = np.sin(2 * np.pi * (950 + 300 * np.sin(2 * np.pi * 0.8 * T)) * T) * window(20.4 + D, 22.3 + D, 0.2, 0.2) * 0.03
    L += whine
    R += whine
    # --- German busy tone (425 Hz, 480 ms on / 480 ms off) from 24.9 s
    tb = 24.9 + D
    on = ((T - tb) % 0.96 < 0.48) & (T >= tb) & (T < tb + 0.96 * 3)
    busy = np.sin(2 * np.pi * 425 * T) * on * 0.14
    busy = lowpass(busy, 3400)
    L += busy
    R += busy
    # --- dream insert: flash whoosh, dreamy shimmer pad, REC blip, play click, soft projector rattle
    tb = 16.7
    sweep = bandpass(rng.normal(0, 1, N), 300, 6000) * env(tb - 0.35, 0.33, 0.45) * 0.16
    L += sweep
    R += sweep * 0.8
    pw = window(16.8, 22.6, 0.8, 0.6)
    trem = 0.7 + 0.3 * np.sin(2 * np.pi * 0.5 * T)
    pad = sum(np.sin(2 * np.pi * f * T + k) for k, f in enumerate((220.0, 277.2, 329.6, 440.0, 554.4)))
    pad = lowpass(pad, 1800) * pw * trem * 0.035
    sparkle = bandpass(rng.normal(0, 1, N), 5000, 12000) * pw * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * T)) * 0.03
    L += pad + sparkle
    R += pad * 0.9 + sparkle
    for tr, f in ((16.95, 1320), (17.15, 1320)):
        blip = np.sin(2 * np.pi * f * T) * env(tr, 0.003, 0.02, 1.0, 0.02, 0.05) * 0.08
        L += blip
        R += blip
    click = bandpass(rng.normal(0, 1, N), 1500, 6000) * env(19.2, 0.001, 0.03) * 0.25
    L += click
    R += click
    rattle = bandpass(rng.normal(0, 1, N), 800, 4000) * (np.sin(2 * np.pi * 24 * T) > 0.6) * window(21.0, 22.5, 0.3, 0.4) * 0.05
    L += rattle
    R += rattle
    return np.stack([L, R], 1)


def load_voice(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    out = np.zeros((N, 2))
    n = min(N, len(v))
    out[:n] = v[:n]
    return out


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    bed = build_bed()
    bed /= max(1e-6, np.abs(bed).max())
    bed *= 0.32
    if len(sys.argv) > 1:
        voice = load_voice(sys.argv[1])
        vpk = np.abs(voice).max()
        voice *= 0.89 / max(vpk, 1e-6)
        # duck the bed while the voice speaks
        lvl = np.abs(voice).mean(1)
        k = int(SR * 0.08)
        lvl = np.convolve(lvl, np.ones(k) / k, "same")
        duck = 1 - 0.45 * np.clip(lvl / 0.05, 0, 1)
        mix = voice + bed * duck[:, None]
    else:
        mix = bed
    mix /= max(1.0, np.abs(mix).max() / 0.97)
    pcm = (mix * 32767).astype(np.int16)
    tmp = BUILD / "audio_raw.wav"
    import wave
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    af = "loudnorm=I=-14:TP=-1.0:LRA=11" if len(sys.argv) > 1 else "anull"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af", af,
                    "-ar", str(SR), str(BUILD / "audio.wav")], check=True)
    print("wrote", BUILD / "audio.wav", "(with voice)" if len(sys.argv) > 1 else "(SFX only)")


if __name__ == "__main__":
    main()
