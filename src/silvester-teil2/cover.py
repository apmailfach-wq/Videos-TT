"""Cover / thumbnail for part 2 (1080x1920). Text kept inside the 3:4 profile-grid crop (y 240..1680)."""
import sys
from PIL import Image, ImageDraw
import render as R

R.init()
bg = R.make_bg(True)
d = ImageDraw.Draw(bg)

# fireworks in the sky
for x, y, r, cols, seed in [(200, 420, 190, (R.GOLD, R.PINK), 1), (880, 360, 170, (R.TEAL, R.GOLD), 2),
                            (560, 300, 120, (R.PINK, R.VIOLET), 3)]:
    b = R.burst(r, cols, seed=seed)
    bg.alpha_composite(b, (x - r, y - r))

# TEIL 2 pill
f = R.font(R.F_HEAD, 54)
tw = f.getlength("TEIL 2")
d.rounded_rectangle([540 - tw / 2 - 40, 560, 540 + tw / 2 + 40, 650], radius=45, fill=R.RED)
d.text((540, 606), "TEIL 2", font=f, fill=R.PAPER, anchor="mm")


def big(text, y, size, col):
    fh = R.font(R.F_HEAD, size)
    while fh.getlength(text) > 1000:
        size -= 4
        fh = R.font(R.F_HEAD, size)
    d.text((540, y), text, font=fh, fill=col, anchor="ms", stroke_width=6, stroke_fill=(15, 18, 22))


big("RAKETE TRIFFT", 800, 118, R.PAPER)
big("NACHBARS AUTO", 930, 118, R.PAPER)
big("WER ZAHLT?", 1090, 150, (255, 226, 0))

# car hit by a rocket
car = R.car_flat(R.ORANGE, 620)
bg.alpha_composite(car, (540 - car.width // 2, 1180))
rk = R.rocket(90).rotate(-125, expand=True, resample=Image.BICUBIC)
bg.alpha_composite(rk, (90, 1080))
hit = R.burst(150, (R.GOLD, R.RED), seed=7)
bg.alpha_composite(hit, (470 - 150, 1290 - 150))
em = R.emoji_img("😱", 190)
bg.alpha_composite(em, (820, 1110))

out = R.ROOT / "cover-teil2.png"
bg.convert("RGB").save(out)
print(out)
