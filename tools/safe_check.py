#!/usr/bin/env python3
"""TikTok safe-zone check for a finished video.

Grabs frames across the whole video, draws the safe area (10% left/right, 12% top,
20% bottom) as a red frame and puts them into one contact sheet.

usage: python3 tools/safe_check.py video.mp4 [out.png] [--n 18]
"""
import argparse
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw

W, H = 1080, 1920
SAFE = (int(W * 0.10), int(H * 0.12), int(W * 0.90), int(H * 0.80))


def duration(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                   '-of', 'csv=p=0', path])
    return float(out)


def size(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                                   'stream=width,height', '-of', 'csv=p=0', path]).decode().strip()
    return tuple(int(v) for v in out.split(','))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--n', type=int, default=18)
    a = ap.parse_args()
    w, h = size(a.video)
    if (w, h) != (W, H):
        print(f'WARNING: video is {w}x{h}, TikTok needs {W}x{H}')
    d = duration(a.video)
    times = [d * (i + 0.5) / a.n for i in range(a.n)]
    tw, th = 270, 480
    cols = 6
    rows = (a.n + cols - 1) // cols
    sheet = Image.new('RGB', (tw * cols, (th + 30) * rows), 'white')
    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate(times):
            fp = os.path.join(tmp, f'{i}.png')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', a.video,
                            '-frames:v', '1', fp], check=True)
            im = Image.open(fp).convert('RGB')
            dr = ImageDraw.Draw(im, 'RGBA')
            x0, y0, x1, y1 = SAFE
            for box in ((0, 0, W, y0), (0, y1, W, H), (0, y0, x0, y1), (x1, y0, W, y1)):
                dr.rectangle(box, fill=(255, 0, 0, 70))
            dr.rectangle(SAFE, outline=(255, 0, 0, 255), width=6)
            im = im.resize((tw, th))
            x, y = (i % cols) * tw, (i // cols) * (th + 30)
            sheet.paste(im, (x, y))
            ImageDraw.Draw(sheet).text((x + 6, y + th + 6), f'{t:5.2f}s', fill=(0, 0, 0))
    out = a.out or os.path.splitext(a.video)[0] + '-safecheck.png'
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    main()
