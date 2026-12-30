"""Abstimmungsbild build/frage.png und Lautstaerke-Huelle build/env.npy (steuert den Mund)"""
import os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import timeline as T
H = os.path.dirname(os.path.abspath(__file__)); B = f'{H}/build'; os.makedirs(B, exist_ok=True)
F = f'{H}/../../fonts/Unbounded_900Black.ttf'
yy = np.linspace(0, 1, 1024)[:, None, None]
p = Image.fromarray((np.array([10, 14, 48]) * (1 - yy) + np.array([52, 16, 78]) * yy).repeat(1024, 1).astype('uint8'))
d = ImageDraw.Draw(p); rng = np.random.default_rng(2)
for cx, cy, R, c in ((150, 120, 170, (255, 190, 40)), (880, 130, 190, (255, 60, 110)), (520, 60, 130, (60, 170, 255)), (60, 470, 140, (90, 240, 130)), (970, 480, 150, (255, 150, 30))):
    for i in range(20):
        a = 2 * math.pi * i / 20
        for j in range(4, 12):
            f = j / 11; r = 2 + 5 * f; x, y = cx + math.cos(a) * R * f, cy + math.sin(a) * R * f; d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def fit(txt, cx, cy, w, col, st=14):
    s = 10
    while ImageFont.truetype(F, s + 1).getlength(txt) < w: s += 1
    d.text((cx, cy), txt, font=ImageFont.truetype(F, s), fill=col, anchor='mm', stroke_width=st, stroke_fill=(8, 8, 26))


fit('WILLST DU', 512, 150, 640, 'white')
for y, c, t, w in ((370, (22, 165, 80), 'FEIERN', 700), (800, (222, 32, 48), 'BÖLLERN?', 760)):
    d.rounded_rectangle((70, y - 125, 954, y + 125), 60, fill=c, outline='white', width=14); fit(t, 512, y - 4, w, 'white', 0)
fit('ODER', 512, 585, 250, (255, 205, 30))
p.save(f'{B}/frage.png')

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/stimme.mp3', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, 'f4'); env = np.zeros(T.FRAMES); step = 48000 // T.FPS
for a, b, t0 in T.VOICE:
    for k in range(int((b - a) * T.FPS)):
        q = v[int(a * 48000) + k * step:][:step]; f = round(t0 * T.FPS) + k
        if len(q) and f < T.FRAMES: env[f] = np.sqrt((q ** 2).mean())
np.save(f'{B}/env.npy', np.clip(env / np.percentile(env[env > 0], 92), 0, 1))
