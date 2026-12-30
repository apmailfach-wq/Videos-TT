"""Zaehler, Texte, Untertitel + Encoding -> ../../rentier-prost-video.mp4 (python3 final.py [FRAME ...] = Vorschau)"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import timeline as T
H = os.path.dirname(os.path.abspath(__file__)); W, HH = 1080, 1920
FB, FM = (f'{H}/../../fonts/Unbounded_{x}.ttf' for x in ('900Black', '700Bold'))
font = lambda s, f=FB: ImageFont.truetype(f, max(4, int(s)))
FR = os.environ.get('FR', f'{H}/build/f')
INK = (18, 18, 24)
PAL = [(80, 210, 110), (70, 200, 235), (110, 130, 250), (170, 100, 250), (235, 70, 215), (250, 70, 130), (250, 90, 80), (250, 170, 50), (235, 215, 50), (90, 220, 90)]
f_ = lambda n: f'{n:,}'.replace(',', '.')
ease = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))


def text(im, s, cx, cy, size, fill, stroke=0, sf=INK, rot=0, fnt=FB):
    f = font(size, fnt); w = f.getlength(s); L = Image.new('RGBA', (int(w + 2 * stroke + 40), int(size * 1.7 + 2 * stroke)))
    ImageDraw.Draw(L).text((L.width / 2, L.height / 2), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sf)
    if rot: L = L.rotate(rot, Image.BICUBIC, expand=True)
    im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)


def pill(im, s, cy, size, bg, fg, k=1.):
    f = font(size, FM)
    while f.getlength(s) > 880: size -= 1; f = font(size, FM)
    size *= k; f = font(size, FM); w = f.getlength(s); d = ImageDraw.Draw(im)
    d.rounded_rectangle((540 - w / 2 - 34 * k, cy - size * .95, 540 + w / 2 + 34 * k, cy + size * .95), size * .9, fill=bg)
    d.text((540, cy), s, font=f, fill=fg, anchor='mm')


# (von, bis, Text, Hintergrund, Schrift)
TXT = [(0, 2.85, 'WER GUCKT DICH GLEICH AN?', INK, 'white'),
       (T.CUT0 + 4 * T.CUT_LEN, T.CUT0 + 6 * T.CUT_LEN, 'ERKENNST DU IHN SCHON?', INK, 'white'),
       (T.CUT0 + 8 * T.CUT_LEN, T.CUT0 + 10 * T.CUT_LEN, 'TIPP: ER HAT DURST', INK, (255, 205, 40)),
       (T.PROST, T.FLIP + .15, 'PROST!', (222, 32, 48), 'white'),
       (T.JA - .5, T.MERGE, "SCHREIB'S IN DIE KOMMENTARE", INK, 'white')]
marks = [T.cut_times(c)[1][-1] for c in range(T.CUTS)]


def frame(i):
    t = i / T.FPS
    im = Image.open(f'{FR}/{i:04d}.jpg').convert('RGB').resize((W, HH), Image.LANCZOS)
    n, c = T.cubes(t), T.cuts(t); lv = math.log2(n)
    text(im, 'SCHNITTE', 285, 215, 38, INK, fnt=FM); text(im, 'WÜRFEL', 735, 215, 38, INK, fnt=FM)
    last = max([x for a in range(T.CUTS) for x in T.cut_times(a)[1] if x <= t], default=-9)
    b = 1 + .13 * math.exp(-(t - last) * 9) if t < T.REVEAL else 1
    first = max([T.cut_times(a)[1][0] for a in range(T.CUTS) if T.cut_times(a)[1][0] <= t], default=-9)
    text(im, str(c), 285, 312, 104 * (1 + .2 * math.exp(-(t - first) * 9)), INK)
    text(im, f_(n), 735, 312, (112 - 9 * max(0, len(f_(n)) - 3)) * b, PAL[int(lv * .7) % 10], 9)
    m = max([x for x in marks if x <= t], default=-9); a = t - m
    if a < .55:
        k = min(1, a / .08) * (1 + .3 * math.exp(-a * 14)) * (1 - ease((a - .4) / .15))
        if k > .1: text(im, '×2', 965, 205, 74 * k, (255, 214, 30), max(2, int(9 * k)), rot=-14)
    for a0, a1, s, bg, fg in TXT:
        if a0 <= t < a1:
            k = 1 if a0 == 0 else min(1, (t - a0) / .1) * (1 + .18 * math.exp(-(t - a0) * 12))
            k *= 1 - ease((t - a1 + .12) / .12)
            if k > .15: pill(im, s, 475, 74 if s == 'PROST!' else 46, bg, fg, k)
    if T.POSTER + .3 <= t < T.MERGE:
        text(im, 'Böllern nur 31.12. + 1.1. · ab 18 · mit CE-Zeichen', 540, 552, 29, INK, fnt=FM)
    return im


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for x in sys.argv[1:]: frame(int(x)).save(f'{H}/build/p{int(x):04d}.jpg')
        sys.exit()
    from multiprocessing import Pool
    out = f'{H}/../../rentier-prost-video.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(T.FPS), '-i', '-', '-i', f'{H}/build/mix.wav',
                          '-vf', 'unsharp=5:5:0.5', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', '48000',
                          '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(T.END), out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for im in pool.imap(frame, range(T.FRAMES), chunksize=4): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
