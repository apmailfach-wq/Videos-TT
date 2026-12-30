"""Rentierfoto (CC0) + Muetze + Bierkrug -> build/rentier.png"""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); B = f'{H}/build'
K = 2048 / 1100
box = [int(v * K) for v in (105, 224, 585, 704)]
im = Image.open(f'{H}/rentier.jpg').convert('RGB').crop(box).resize((1024, 1024), Image.LANCZOS)
x = np.asarray(im, float) / 255
Y = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(22)), float)[..., None] / 255
x = x ** (1 - .62 * np.clip(1 - Y * 1.75, 0, 1))                    # Schatten im Gesicht aufhellen
im = ImageEnhance.Color(Image.fromarray((x * 255).clip(0, 255).astype('uint8'))).enhance(1.3)
im = Image.fromarray((np.asarray(im, float) * (1.07, 1.0, .92)).clip(0, 255).astype('uint8'))


def put(name, cx, cy, size, rot, shadow=(8, 16)):
    global im
    o = Image.open(f'{B}/{name}.png').convert('RGBA').resize((size, size), Image.LANCZOS).rotate(rot, Image.BICUBIC, expand=True)
    p = (int(cx - o.width / 2), int(cy - o.height / 2))
    sh = Image.new('L', im.size, 0); sh.paste(o.split()[3], (p[0] + shadow[0], p[1] + shadow[1])); sh = sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .5))
    im = Image.composite(Image.new('RGB', im.size, (10, 12, 22)), im, sh)
    im.paste(o, p, o)


put('muetze', 566, 430, 590, 3)
put('krug', 850, 775, 540, 8)
im.save(f'{B}/rentier.png')
