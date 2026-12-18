"""Voices (ElevenLabs-Takes in voices/, sonst edge-tts) + synthesized sound effects -> build/blinzeln/audio.wav, timings.json, envelope.json."""
import asyncio, json, os, ssl, subprocess, sys
from pathlib import Path

import numpy as np
import edge_tts
import edge_tts.communicate as _ec

PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
_ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_ca):
    _ec._SSL_CTX = ssl.create_default_context(cafile=_ca)

OUT = Path(__file__).resolve().parents[2] / "build" / "blinzeln"
OUT.mkdir(parents=True, exist_ok=True)
SR, DUR, FPS = 48000, 25.0, 30

CHEF, KEVIN = "de-DE-ConradNeural", "de-DE-FlorianMultilingualNeural"   # wie in der Serie (weihnachtsgeld)
# start, voice, text, rate, pitch, volume, post-fx
LINES = [
    (0.10, CHEF, "Wer blinzelt, arbeitet an Heiligabend.", "+22%", "-6Hz", "+0%", "strict"),
    (5.45, CHEF, "Ich sehe dich.", "-18%", "-10Hz", "-10%", "low"),
    (10.70, CHEF, "Trockene Augen, hm?", "+0%", "+4Hz", "+0%", "plain"),
    (18.35, CHEF, "KEVIN!", "+10%", "+18Hz", "+50%", "shout"),
    (19.30, KEVIN, "Ich hab doch gar nicht mitgespielt!", "+18%", "+14Hz", "+20%", "plain"),
    (21.40, CHEF, "Und du… hast auch geblinzelt.", "-12%", "-6Hz", "-20%", "whisper"),
]


VOICES = Path(__file__).resolve().parent / "voices"      # ElevenLabs-Takes: c1 c2 c3 c4 k1 c5 (.mp3)
IDS = ["c1", "c2", "c3", "c4", "k1", "c5"]
MAXLEN = {"c1": 3.5, "c2": 2.9, "c3": 2.3, "c4": 0.95, "k1": 2.0, "c5": 2.55}   # Platz im Timing
EL_FX = {
    "strict": "highpass=f=60,acompressor=threshold=-20dB:ratio=2.5:makeup=2",
    "low": "highpass=f=55,acompressor=threshold=-24dB:ratio=2:makeup=3",
    "plain": "highpass=f=60",
    "shout": "highpass=f=90,acompressor=threshold=-20dB:ratio=4:makeup=2,aecho=0.8:0.5:45:0.18",
    "whisper": "highpass=f=150,acompressor=threshold=-34dB:ratio=3:makeup=6",
}


def guess_words(x, text):
    """Word timings from the audio itself: spread words (by letters) over the voiced parts."""
    hop = SR // 100
    e = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x) - hop, hop)])
    voiced = e > max(0.02, 0.12 * e.max())
    cum = np.cumsum(voiced) / max(1, voiced.sum())
    toks = text.split(" ")
    w = np.array([max(2, sum(c.isalnum() for c in t)) for t in toks], float)
    starts = np.concatenate([[0], np.cumsum(w)[:-1]]) / w.sum()
    ends = np.cumsum(w) / w.sum()
    def at(frac):
        return float(np.searchsorted(cum, frac + 1e-6) * hop / SR)
    return [{"text": t, "start": 0.0 if i == 0 else at(a), "end": at(b)} for i, (t, a, b) in enumerate(zip(toks, starts, ends))]


async def synth(i, voice, text, rate, pitch, vol):
    mp3 = OUT / f"line{i}.mp3"
    words = []
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=vol,
                                boundary="WordBoundary", proxy=PROXY)
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"], "start": ch["offset"] / 1e7,
                              "end": (ch["offset"] + ch["duration"]) / 1e7})
    return mp3, words


FX = {
    "strict": "highpass=f=70,acompressor=threshold=-18dB:ratio=3,volume=1.1",
    "low": "highpass=f=60,lowpass=f=6000,volume=0.9",
    "plain": "highpass=f=70",
    "shout": "highpass=f=120,acompressor=threshold=-24dB:ratio=6:makeup=4,"
             "aecho=0.8:0.6:45:0.25,volume=1.4",
    "whisper": "highpass=f=400,lowpass=f=7000,acompressor=threshold=-30dB:ratio=4:makeup=3,volume=0.7",
}


def decode(mp3, fx):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mp3), "-af", fx + ",silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.05",
                                   "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).copy()


def whisperize(x):
    """Breathy whisper: replace voiced carrier with noise shaped by the speech envelope."""
    n = len(x)
    env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, mode="same"))
    rng = np.random.default_rng(3)
    noise = rng.standard_normal(n).astype(np.float32)
    # crude band-pass of noise via spectral shaping
    F = np.fft.rfft(noise); fr = np.fft.rfftfreq(n, 1 / SR)
    F *= np.exp(-((fr - 3500) / 2500) ** 2); noise = np.fft.irfft(F, n)
    noise /= np.abs(noise).max() + 1e-9
    return 0.55 * x + 0.9 * noise * env * 3.0

# ------------------------------------------------------------ sound effects
rng = np.random.default_rng(7)

def tlen(s): return int(s * SR)

def heartbeat_thump(amp=1.0):
    n = tlen(0.16); t = np.arange(n) / SR
    f = 55 * np.exp(-t * 6)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * (1 - np.exp(-t * 400))

def blow(d=0.85):
    n = tlen(d); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    F *= 1 / (1 + (fr / 900) ** 2); x = np.fft.irfft(F, n)
    x /= np.abs(x).max()
    env = np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.25) * (0.8 + 0.2 * np.sin(t * 40))
    return 0.6 * x * env

def whoosh(d=1.2, up=True):
    n = tlen(d); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    F *= np.exp(-((fr - 2500) / 2000) ** 2); x = np.fft.irfft(F, n); x /= np.abs(x).max()
    env = (t / d) ** 2.5 if up else np.exp(-t * 5)
    env = env * np.minimum(1, (d - t) / 0.08)
    return 0.35 * x * env

def klack():
    n = tlen(0.12); t = np.arange(n) / SR
    click = rng.standard_normal(n) * np.exp(-t * 260)
    body = np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) + 0.6 * np.sin(2 * np.pi * 950 * t) * np.exp(-t * 60)
    return 0.95 * (0.5 * click + body) / 1.6

def thud(amp=1.0, f0=90):
    n = tlen(0.35); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-t * 4)) / SR) * np.exp(-t * 14)
    crack = rng.standard_normal(n) * np.exp(-t * 45)
    F = np.fft.rfft(crack); fr = np.fft.rfftfreq(n, 1 / SR); F *= 1 / (1 + (fr / 1500) ** 2)
    crack = np.fft.irfft(F, n); crack /= np.abs(crack).max()
    return amp * (0.8 * tone + 0.45 * crack)

def tick(loud=False):
    n = tlen(0.09); tt = np.arange(n) / SR
    f = 900 if loud else 2400
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * (60 if loud else 120)) + 0.4 * rng.standard_normal(n) * np.exp(-tt * 400)
    return (0.6 if loud else 0.32) * x

def boom():
    n = tlen(1.2); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tt * 2.5)) / SR) * np.exp(-tt * 3.2)
    hit = rng.standard_normal(n) * np.exp(-tt * 30)
    return 0.95 * x + 0.35 * hit

def pling():
    n = tlen(0.6); t = np.arange(n) / SR
    return 0.22 * (np.sin(2 * np.pi * 2093 * t) + 0.5 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 7)


def add(buf, x, at, gain=1.0):
    i = int(at * SR)
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += gain * x[:j - i]


async def main():
    voice_ch = {"chef": np.zeros(tlen(DUR), np.float32), "kevin": np.zeros(tlen(DUR), np.float32)}
    timings = []
    for i, (st, voice, text, rate, pitch, vol, fx) in enumerate(LINES):
        el = VOICES / f"{IDS[i]}.mp3"
        if el.exists():
            x = decode(el, EL_FX[fx]); tempo = 1.0
            if len(x) / SR > MAXLEN[IDS[i]]:          # zu lang -> leicht schneller, Tonhöhe bleibt
                tempo = min(1.35, len(x) / SR / MAXLEN[IDS[i]])
                x = decode(el, EL_FX[fx] + f",atempo={tempo:.3f}")
            wj = el.with_suffix(".json")
            if wj.exists():                            # echte Wortzeiten von ElevenLabs
                ws = json.loads(wj.read_text()); o = ws[0]["start"]
                words = [{"text": w["text"], "start": (w["start"] - o) / tempo, "end": (w["end"] - o) / tempo} for w in ws]
            else:
                words = guess_words(x, text)
        else:
            mp3, words = await synth(i, voice, text, rate, pitch, vol)
            x = decode(mp3, FX[fx])
            if fx == "whisper":
                x = whisperize(x)
        x = x / (np.abs(x).max() + 1e-9) * (0.95 if fx == "shout" else 0.8 if fx != "whisper" else 0.6)
        # word timing relative to trimmed clip: shift by first word offset
        off = words[0]["start"] if words and not el.exists() else 0.0
        for w in words:
            w["start"] = max(0.0, w["start"] - off); w["end"] -= off
        who = "kevin" if voice == KEVIN else "chef"
        add(voice_ch[who], x, st)
        d = len(x) / SR
        timings.append({"start": st, "duration": d, "words": words, "who": who})
        print(i, who, f"{st:.2f} -> {st + d:.2f}", text)
    (OUT / "timings.json").write_text(json.dumps(timings, ensure_ascii=False, indent=1))

    # mouth envelope per frame
    env = {}
    for who, ch in voice_ch.items():
        hop = SR // FPS
        rms = np.array([np.sqrt(np.mean(ch[k * hop:(k + 1) * hop] ** 2)) for k in range(int(DUR * FPS))])
        rms = np.convolve(rms, [0.25, 0.5, 0.25], mode="same")
        m = np.clip(rms / (np.percentile(rms[rms > 0.01], 90) + 1e-9), 0, 1.2) if (rms > 0.01).any() else rms
        m[rms < 0.012] = 0
        env[who] = [round(float(v), 3) for v in m]
    (OUT / "envelope.json").write_text(json.dumps(env))
    # timeline for the canvas renderer (scene.js of the Chef & Kevin series)
    ids = ["c1", "c2", "c3", "c4", "k1", "c5"]
    tl_lines = []
    for lid, (st, voice, text, *_), tm in zip(ids, LINES, timings):
        toks = text.split(" ")
        ws = tm["words"]
        if len(ws) != len(toks):
            ws = [{"text": tk, "start": tm["duration"] * 0.85 * k / len(toks)} for k, tk in enumerate(toks)]
        tl_lines.append({"id": lid, "speaker": "mit" if voice == KEVIN else "chef", "text": text,
                         "start": st, "end": st + tm["duration"],
                         "words": [{"text": w["text"], "start": round(st + w["start"], 3)} for w in ws]})
    tl = {"fps": FPS, "total": DUR, "freeze": 99.0, "lines": tl_lines, "env": {"chef": env["chef"], "mit": env["kevin"]}}
    (OUT / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False))

    # sfx
    fx = np.zeros(tlen(DUR), np.float32)
    BLOW, KEVIN_BLINK, BOX_FALL, WINK, YELL = 8.55, 16.42, 18.62, 23.95, 18.35
    t = 2.0
    while t < KEVIN_BLINK - 0.05:
        rate = 1.0 if t < 9.4 else 1 / 1.65
        a = 0.55 if t < 9.4 else 0.75
        add(fx, heartbeat_thump(a), t)
        add(fx, heartbeat_thump(a * 0.65), t + 0.22 * min(1, rate * 1.2))
        t += rate
    add(fx, whoosh(0.3, up=True), BLOW - 0.35, 0.5)          # inhale
    add(fx, blow(0.9), BLOW + 0.1, 0.9)
    add(fx, whoosh(1.4, up=True), BLOW + 0.25, 0.9)          # snowflake approaching
    add(fx, whoosh(0.7, up=False), 12.75, 0.5)               # camera pull back
    add(fx, klack(), KEVIN_BLINK, 1.0)
    add(fx, whoosh(0.35, up=False), YELL, 0.6)
    for k, (dt, a, f0) in enumerate(((0.55, 0.9, 85), (0.7, 0.7, 110), (0.82, 1.0, 75), (0.95, 0.6, 120), (1.1, 0.8, 95))):
        add(fx, thud(a, f0), BOX_FALL + dt, 0.75)
    add(fx, whoosh(0.3, up=False), 19.05, 0.4)               # pan to Kevin
    add(fx, pling(), WINK + 0.1, 1.0)
    add(fx, boom(), 0.0, 1.0)                                  # hook
    for k, ts in enumerate(range(2, 17)):                      # countdown ticks 15 ... 1
        add(fx, tick(loud=ts >= 14), ts + 0.02, 1.0)
    add(fx, boom(), 23.6, 0.55)                                # question slams in
    add(fx, whoosh(0.25, up=False), 24.2, 0.4)
    # silence after the klack: duck all fx between blink+0.15 and yell except klack tail
    mix = voice_ch["chef"] + voice_ch["kevin"] + fx
    mix = np.tanh(mix * 1.1) * 0.92
    raw = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(str(OUT / "audio.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(raw.tobytes())
    print("audio ->", OUT / "audio.wav")

asyncio.run(main())
