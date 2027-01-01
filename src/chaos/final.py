"""Texte + Encoding -> ../../ziege-2027-video.mp4 (python3 final.py [FRAME ...] = Vorschau)"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import timeline as T
H = os.path.dirname(os.path.abspath(__file__)); FR = os.environ.get('FR', f'{H}/build/f'); W, HH = 1080, 1920
FB = f'{H}/../../fonts/Unbounded_900Black.ttf'; INK = (14, 8, 34); YEL = (255, 210, 50); PIN = (255, 95, 150)
CNT = (~np.isnan(np.load(f'{H}/build/sim.npz')['p'][:, :, 0])).sum(1)
ease = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))


def text(im, s, cx, cy, size, fill, k=1., rot=0, maxw=980):
    size = int(size * k)
    if size < 8: return
    f = ImageFont.truetype(FB, size)
    while f.getlength(s) > maxw * max(k, .2): size -= 1; f = ImageFont.truetype(FB, size)
    st = max(2, size // 9); L = Image.new('RGBA', (int(f.getlength(s) + 2 * st + 30), int(size * 1.6 + 2 * st)))
    ImageDraw.Draw(L).text((L.width / 2, L.height / 2), s, font=f, fill=fill, anchor='mm', stroke_width=st, stroke_fill=INK)
    if rot: L = L.rotate(rot, Image.BICUBIC, expand=True)
    im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)


TXT = [(0, T.POP, 'PASS GENAU', 540, 900, 118, 'white', 0), (0, T.POP, 'AUF!', 540, 1050, 170, YEL, 0),
       (2.55, 4.15, 'DAS IST', 560, 1230, 90, 'white', 0), (2.9, 4.15, 'KEIN ZUFALL', 560, 1350, 110, YEL, -3),
       (T.POUR_END - .1, T.BLASTS[-1] + .5, 'NUR CHAOS?', 540, 300, 118, 'white', 0),
       (T.BLASTS[-1] + .8, T.REVEAL - .1, 'WARTE …', 540, 300, 118, YEL, 0),
       (14.05, 16.4, 'MÄÄÄH!', 540, 300, 170, YEL, -3), (16.55, 18.3, 'FROHES NEUES JAHR!', 540, 300, 100, YEL, 0),
       (18.5, 21.2, '2027 IST DAS', 540, 215, 78, 'white', 0), (19.3, 21.2, 'JAHR DER ZIEGE!', 540, 325, 104, YEL, 0),
       (21.65, 22.65, 'WER IST DEINE ZIEGE?', 540, 1545, 80, 'white', 0), (22.65, 23.5, 'MARKIER SIE!', 540, 1545, 100, PIN, 0)]


def frame(i):
    t = i / T.FPS; im = Image.open(f'{FR}/{i:04d}.jpg').convert('RGB').resize((W, HH), Image.LANCZOS)
    for a, b, s, x, y, z, c, r in TXT:
        if a <= t < b:
            k = 1 if a == 0 else min(1, (t - a) / .1) * (1 + .22 * math.exp(-(t - a) * 11)); k *= 1 - ease((t - b + .12) / .12); text(im, s, x, y, z, c, k, r)
    if T.POUR + 1.1 < t < T.POUR_END - .1:
        n = f'{CNT[i]:,}'.replace(',', '.'); text(im, 'KUGELN', 830, 185, 40, 'white', maxw=400); text(im, n, 830, 275, 96, YEL, maxw=460)
    for b in (T.POP, *T.BLASTS, T.FLY):                      # kurzer Lichtblitz
        if 0 <= t - b < .1: im = Image.blend(im, Image.new('RGB', im.size, (255, 225, 170)), .42 * (1 - (t - b) / .1))
    return im


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for x in sys.argv[1:]: frame(int(x)).save(f'{H}/build/p{int(x):04d}.jpg')
        sys.exit()
    from multiprocessing import Pool
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(T.FPS), '-i', '-', '-i', f'{H}/build/mix.wav',
                          '-vf', 'unsharp=5:5:0.5', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p', '-af', 'volume=-0.5dB,lowpass=f=15000,aresample=192000,alimiter=limit=0.77:level=false:attack=2:release=60,aresample=48000', '-ar', '48000',
                          '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-movflags', '+faststart', '-t', str(T.END), f'{H}/../../ziege-2027-video.mp4'], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for im in pool.imap(frame, range(T.FRAMES), chunksize=4): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
