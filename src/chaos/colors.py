"""Ziege mit Partyhut -> Farbe je Kugel anhand ihrer Endposition"""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import timeline as T
H = os.path.dirname(os.path.abspath(__file__))


def picture():
    K = 1152 / 600
    im = Image.open(f'{H}/ziege.jpg').convert('RGB').crop([int(v * K) for v in (10, 88, 520, 700)]).resize((1000, 1200), Image.LANCZOS)
    im = ImageEnhance.Color(ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.25)).enhance(1.18)).enhance(1.4)
    o = Image.open(f'{H}/hut.png').convert('RGBA'); o = o.resize((400, 400), Image.LANCZOS).rotate(-3, Image.BICUBIC, expand=True)
    im.paste(o, (int(502 - o.width / 2), int(250 - o.height / 2)), o)
    return im


def ball_colors(e):
    im = picture(); im.save(f'{H}/build/motiv.png'); a = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), float) / 255
    h = np.percentile(e[:, 1], 99.5) - T.FLOOR; x = (e[:, 0] / T.W + .5) * 999; y = (1 - (e[:, 1] - T.FLOOR) / h) * 1199
    return a[y.clip(0, 1199).astype(int), x.clip(0, 999).astype(int)]
