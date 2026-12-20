from PIL import Image, ImageDraw, ImageFilter
import video as V
from render import W, H, OUT, font, F_HEAD, F_B, emoji, text_c
img = V.render_frame(int(1.2 * V.FPS)).convert("RGBA")
dim = Image.new("RGBA", (W, H), (5, 8, 20, 120)); img.alpha_composite(dim)
d = ImageDraw.Draw(img)
d.rounded_rectangle([90, 560, 990, 1120], 40, fill=(10, 14, 30, 225), outline="#ffd400", width=6)
text_c(d, 660, "OSSIS", font(F_HEAD, 110), fill="#ffd400", stroke=8)
text_c(d, 775, "vs.", font(F_HEAD, 70), stroke=6)
text_c(d, 890, "WESSIS", font(F_HEAD, 110), fill="#ffffff", stroke=8)
text_c(d, 1030, "Platz 1 wird euch wütend machen", font(F_B, 44), fill="#ffffff", stroke=3)
img.alpha_composite(emoji("😳", 110), (850, 500)); img.alpha_composite(emoji("🔥", 110), (120, 500))
img.convert("RGB").save(OUT / "cover-ossis-wessis.png")
