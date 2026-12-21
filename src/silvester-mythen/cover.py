"""Cover for the 5-Silvester-Mythen video (1080x1920). Text inside the 3:4 grid crop (y 240..1680)."""
import random
from PIL import Image, ImageDraw
import render as R

R.init()
bg = R.make_bg(True)
d = ImageDraw.Draw(bg)
rnd = random.Random(4)
for _ in range(70):
    x, y, r = rnd.randint(20, 1060), rnd.randint(60, 560), rnd.choice([2, 3, 3, 4, 5])
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(120, 255)))
for (x, y, s, seed) in [(230, 380, 200, 3), (850, 330, 170, 7)]:
    b = R.burst(s, seed=seed)
    bg.alpha_composite(b, (x - b.width // 2, y - b.height // 2))


def big(text, y, size, col):
    fh = R.font(R.F_HEAD, size)
    while fh.getlength(text) > 1000:
        size -= 4
        fh = R.font(R.F_HEAD, size)
    d.text((540, y), text, font=fh, fill=col, anchor="ms", stroke_width=6, stroke_fill=(15, 18, 22))


big("5 SILVESTER-", 760, 120, R.PAPER)
big("MYTHEN", 900, 150, R.PAPER)
big("Nr. 3: bis 50.000 € Bußgeld", 1020, 70, (255, 226, 0))
st = R.stamp("FALSCH!", R.RED, 120, fill=True).rotate(-9, expand=True, resample=Image.BICUBIC)
bg.alpha_composite(st, (540 - st.width // 2, 1120))
for i, (em, lab) in enumerate([("🗓️", "Feiertag?"), ("🔞", "ab 16?"), ("🐕", "nur Spaß?")]):
    c = R.emoji_card(em, lab, 260, 300).rotate((-6, 0, 6)[i], expand=True, resample=Image.BICUBIC)
    bg.alpha_composite(c, (200 + i * 340 - c.width // 2, 1350))
out = R.ROOT / "cover-silvester-mythen.png"
bg.convert("RGB").save(out)
print(out)
