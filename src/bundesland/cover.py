from PIL import Image, ImageDraw, ImageFilter
import video as V
from render import W, H, OUT, font, F_HEAD, F_B, emoji, text_c
img = V.render_frame(int(1.2 * V.FPS)).convert("RGBA")
dim = Image.new("RGBA", (W, H), (5, 8, 20, 120)); img.alpha_composite(dim)
d = ImageDraw.Draw(img)
d.rounded_rectangle([90, 560, 990, 1120], 40, fill=(10, 14, 30, 225), outline="#ffd400", width=6)
text_c(d, 665, "PLATZ 1", font(F_HEAD, 120), fill="#ffd400", stroke=8)
text_c(d, 790, "HÄTTE", font(F_HEAD, 90), stroke=6)
text_c(d, 900, "KEINER GEDACHT", font(F_HEAD, 74), stroke=6)
text_c(d, 1030, "16 Bundesländer – nur eins bleibt drin", font(F_B, 40), fill="#ffffff", stroke=3)
img.alpha_composite(emoji("😳", 110), (850, 500)); img.alpha_composite(emoji("🏆", 110), (120, 500))
img.convert("RGB").save(OUT / "cover-bundesland.png")
