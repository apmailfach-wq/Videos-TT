"""Overlay, sound and export for src/ei2: python3 render.py -> ei2-video.mp4"""
import importlib.util
import json
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import ton2 as ton

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
B = ROOT / "build" / "ei2"
FR = Path(os.environ.get("FRAMES", B / "frames"))
MK, FPS, TOTAL = json.load(open(B / "marks.json")), 30, json.load(open(B / "data.json"))["total"]
spec = importlib.util.spec_from_file_location("torr", ROOT / "src" / "tor" / "render.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)                         # text(), chip(), pop()


def crack_chip(im, n, k):
    g = Image.new("RGBA", (330, 112), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([3, 3, 326, 108], 30, fill=(255, 250, 240, 255), outline=R.INK, width=7)
    for i in range(3):
        x = 66 + i * 99
        on = i < n
        d.ellipse([x - 29, 18, x + 29, 94], fill=(246, 205, 165) if not on else (225, 60, 48), outline=R.INK, width=5)
        if on:
            d.line([(x - 6, 24), (x + 8, 40), (x - 9, 54), (x + 7, 68), (x - 2, 84)], fill=R.INK, width=6)
    R.paste(im, g, 540, 372, k, 0)


def finish(i):
    t = i / FPS
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    if t < MK["LOOK"]:
        R.text(im, 540, 232, "WILL HE SURVIVE?", 76, R.WHITE, 1, 15)
    if t > MK["S2"]:
        n = 1 if t >= MK["HIT"] else 0
        a = t - (MK["HIT"] if n else MK["S2"])
        if t < MK["LOOK"]:
            crack_chip(im, n, 1 + .5 * max(0, 1 - a / .25) if n else R.pop(a))
    if t > 19.1:
        R.text(im, 540, 1480, "PART 2?", 170, R.YEL, R.pop(t - 19.1), 20, -3)
    return im.tobytes()


if __name__ == "__main__":
    wav = B / "sound.f32"
    ton.mix(TOTAL, MK).tofile(wav)
    out = ROOT / "ei2-video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", str(wav), "-af", f"volume={os.environ.get('VOL', '-.8')}dB,aresample=192000,alimiter=limit=0.7:level=false,aresample=48000", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(finish(i))
    p.stdin.close()
    p.wait()
    print("done", out)
