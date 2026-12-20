"""Cover / thumbnail for part 2 (1080x1920). Text kept inside the 3:4 profile-grid crop (y 240..1680)."""
import sys
from PIL import Image, ImageDraw
import render as R

R.init()
bg = R.make_bg(True)
d = ImageDraw.Draw(bg)

# night sky: stars + clock instead of fireworks
import random
rnd = random.Random(4)
for _ in range(70):
    x, y, r = rnd.randint(20, 1060), rnd.randint(60, 520), rnd.choice([2, 3, 3, 4, 5])
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(120, 255)))
clk = R.clock_card("00:00")
bg.alpha_composite(clk, (540 - clk.width // 2, 200))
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


big("SILVESTER-", 800, 130, R.PAPER)
big("SCHADEN", 940, 130, R.PAPER)
big("WER ZAHLT?", 1090, 150, (255, 226, 0))

# damaged car + mailbox
car = R.car_flat(R.ORANGE, 560)
bg.alpha_composite(car, (430 - car.width // 2, 1200))
st = R.stamp("DELLE", R.RED, 60).rotate(8, expand=True, resample=Image.BICUBIC)
bg.alpha_composite(st, (430 - st.width // 2, 1250))
mb = R.mailbox(230, 300)
bg.alpha_composite(mb, (760, 1130))
st2 = R.stamp("KAPUTT", R.RED, 44).rotate(-12, expand=True, resample=Image.BICUBIC)
bg.alpha_composite(st2, (760, 1230))
out = R.ROOT / "cover-teil2-clean.png"
bg.convert("RGB").save(out)
print(out)
