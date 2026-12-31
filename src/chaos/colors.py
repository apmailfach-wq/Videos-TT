"""Schwein mit Partyhut -> Farbe je Kugel anhand ihrer Endposition"""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import timeline as T
H = os.path.dirname(os.path.abspath(__file__))


def picture():
    K = 2048 / 600
    im = Image.open(f'{H}/schwein.jpg').convert('RGB').crop([int(v * K) for v in (212, 45, 412, 285)]).resize((1000, 1200), Image.LANCZOS)
    im = ImageEnhance.Color(ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.25)).enhance(1.15)).enhance(1.6)
    o = Image.open(f'{H}/hut.png').convert('RGBA'); o = o.resize((620, 620), Image.LANCZOS).rotate(12, Image.BICUBIC, expand=True)
    im.paste(o, (int(500 - o.width / 2), int(195 - o.height / 2)), o)
    return im


def ball_colors(e):
    im = picture(); im.save(f'{H}/build/schwein.png'); a = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), float) / 255
    h = np.percentile(e[:, 1], 99.5) - T.FLOOR; x = (e[:, 0] / T.W + .5) * 999; y = (1 - (e[:, 1] - T.FLOOR) / h) * 1199
    return a[y.clip(0, 1199).astype(int), x.clip(0, 999).astype(int)]
