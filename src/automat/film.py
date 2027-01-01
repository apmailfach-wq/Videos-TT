"""python3 film.py 30 60 -> Vorschaubilder build/pN.jpg | python3 film.py -> dein-2027-video.mp4 (Hauptordner)"""
import os, sys, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import layout as L
H = os.path.dirname(os.path.abspath(__file__)); W, HH = 1080, 1920
font = functools.lru_cache(None)(lambda s: ImageFont.truetype(f'{H}/../../fonts/Unbounded_900Black.ttf', s)); EMO = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
CREAM, INK, YEL, PIN = (255, 244, 222), (28, 10, 48), (255, 210, 50), (255, 75, 140); ss = lambda x: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, x)))
WW = L.X1 - L.X0; CELL = L.RH


def fit(s, size, w):
    while font(size).getlength(s) > w: size -= 1
    return font(size)


def cell(e, s, k, bg=CREAM):
    im = Image.new('RGB', (WW, CELL), bg); d = ImageDraw.Draw(im); col = ((190, 110, 0), (205, 15, 70), (80, 40, 190))[k]
    if e:
        m = Image.new('RGBA', (160, 140), 0); ImageDraw.Draw(m).text((80, 70), e, font=EMO, embedded_color=True, anchor='mm'); m = m.crop(m.getbbox()); m.thumbnail((122, 122)); im.paste(m, (88 - m.width // 2, CELL // 2 + 8 - m.height // 2), m)
        d.text((168 + (WW - 190) / 2, CELL / 2 + 8), s, font=fit(s, 66, WW - 196), fill=INK, anchor='mm')
    else: d.text((WW / 2, CELL / 2 + 6), s, font=font(120), fill=col, anchor='mm')
    return np.asarray(im, 'f4') / 255


CELLS = [[cell(*w, k) for w in L.WORDS[k]] for k in range(3)]; JOKE = [cell(*w, k) for k, w in enumerate(L.JOKE)]; GOLD = [cell(*w, k, (255, 196, 40)) for k, w in enumerate(L.GOLDEN)]
g = np.random.default_rng(27); N2 = L.FRAMES // 2; SEQ = []
for k in range(3):                                      # jede Runde alle Woerter einmal, keine direkte Wiederholung
    s = []
    while len(s) < N2 + 20:
        p = list(g.permutation(len(L.WORDS[k])))
        if s and p[0] in s[-2:]: continue
        s += p
    SEQ.append(s)
yy = (np.arange(CELL) + .5) / CELL * 2 - 1; SHADE = (np.sqrt(np.clip(1 - (yy * .93) ** 2, 0, 1)) ** .75)[:, None, None]; SHADE = .22 + .82 * SHADE
xx = np.linspace(0, 1, WW)[None, :, None]; GL = np.clip(1 - abs((xx + (yy[:, None, None]) * .06) - .16) / .035, 0, 1) * .10 + np.clip(1 - abs((xx + (yy[:, None, None]) * .06) - .23) / .012, 0, 1) * .08


def drum(k, f):
    """Fensterinhalt: Trommelabschnitt; waehrend der Fahrt je 2 Bilder ein lesbares Ergebnis"""
    t = f / L.FPS; go = L.GO + .06 * k; st = L.STOPS[k]; i = f // 2; w = lambda j: CELLS[k][SEQ[k][j]]; off = 0.
    if st <= t < go: a, b, c = w(i + 1), JOKE[k], w(i); off = .35 * math.exp(-(t - st) * 13) * math.cos((t - st) * 34) - .10 * ss((t - go + .25) / .2)
    else: gold = i == L.GOLD // 2; a, b, c = (GOLD[k],) * 3 if gold else (w(i + 1), w(i), w(max(0, i - 1))); off = .05 if f % 2 else -.03
    strip = np.concatenate([a, b, c]); y0 = CELL - off * CELL; src = y0 + CELL / 2 + np.arcsin(yy * .93) / math.asin(.93) * CELL * .60  # Woelbung
    lo = np.clip(src.astype(int), 0, 3 * CELL - 2); fr = (src - lo)[:, None, None]; out = strip[lo] * (1 - fr) + strip[lo + 1] * fr
    flash = .5 * math.exp(-(t - st) * 9) if st <= t < go else 0.
    return np.clip(out * SHADE + GL + flash, 0, 1)


def put_glow(base, layer, r, amt):
    gl = np.asarray(layer.convert('RGB').resize((W // 4, HH // 4)).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, HH), Image.BILINEAR), 'f4') / 255; return 1 - (1 - base) * (1 - np.clip(gl * amt, 0, 1))


def machine():
    full = Image.open(f'{H}/build/m0.png').convert('RGB').resize((W, HH), Image.LANCZOS); out = [np.asarray(full, 'f4') / 255]
    q = out[0][338:428, 116:904]; l = q.max(2, keepdims=True); q *= np.minimum(1, (.30 + .15 * l) / np.maximum(l, .01))      # Lichtfleck im Schild daempfen
    for i in range(1, 9):
        m = np.asarray(Image.open(f'{H}/build/m{i}.png').convert('RGBA').resize((W, HH), Image.LANCZOS), 'f4') / 255; A = m[..., 3:]; out.append(out[0] * (1 - A) + m[..., :3] * A)
    return out


M = machine(); py, px = np.mgrid[0:220, 0:220] - 110.; SPOT = np.exp(-(px ** 2 + py ** 2) / 420)[..., None] * np.array([1, .62, .2]) * .75 + np.exp(-(px ** 2 + py ** 2) / 70)[..., None] * .6


@functools.lru_cache(8)
def signs(on, spin, lab):
    im = Image.new('RGB', (W, HH)); d = ImageDraw.Draw(im); d.text((510, 383), 'DEIN 2027', font=font(92), fill=(255, 236, 190), anchor='mm')
    s = lab; c = YEL if on else (215, 150, 30); d.text((510, 1331), s, font=fit(s, 66, 690), fill=c, anchor='mm')
    for k, y in enumerate(L.ROWS): d.text((510, y - L.RH / 2 - 23), L.LABELS[k], font=font(33), fill=YEL, anchor='mm')
    return im


def caption(im, s, y, size, col, sc, rot=0):
    if sc <= 0: return
    f_ = fit(s, size, 980); la = Image.new('RGBA', (1200, 260), 0); ImageDraw.Draw(la).text((600, 130), s, font=f_, fill=col, anchor='mm', stroke_width=13, stroke_fill=(20, 6, 36))
    la = la.resize((int(1200 * sc), int(260 * sc)), Image.BICUBIC).rotate(rot, Image.BICUBIC); im.paste(la, (540 - la.width // 2, y - la.height // 2), la)


J = L.STOPS[2]; G1 = 3.0
TXT = [(-1, G1, 'DRÜCK PAUSE!', 160, 112, YEL, 0), (-1, G1, 'DAS WIRD DEIN JAHR', 268, 70, 'white', 0), (G1, L.STOPS[0], 'NUR 1 JAHR IST GOLD', 160, 84, YEL, 0), (G1 + .2, L.STOPS[0], "FINDEST DU'S?", 268, 80, 'white', 0),
       (J + .15, L.GO, 'OH NEIN!', 205, 150, PIN, -3), (L.GO, L.ASK, 'SCHNELL, PAUSE!', 205, 100, YEL, 0), (L.ASK, L.END, 'WAS HAST DU?', 160, 100, 'white', 0), (L.ASK + .4, L.END, 'AB IN DIE KOMMENTARE!', 268, 74, PIN, 0)]


def frame(f):
    t = f / L.FPS; u = t - L.PULL; k = 8 * ss(u / .35) if u < .45 else 8 * (1 - ss((u - .45) / .45)); base = M[int(round(k))].copy(); spin = not L.STOPS[2] <= t < L.GO
    for i, y in enumerate(L.ROWS): base[int(y - L.RH / 2):int(y + L.RH / 2), L.X0:L.X1] = drum(i, f) * (1 if t > .0 else 1)
    # Schilder decken die Fensteroberkante ab -> Original wieder einsetzen
    for y in L.ROWS: a, b = int(y - L.RH / 2 - 46), int(y - L.RH / 2 - 1); base[a:b] = M[int(round(k))][a:b]
    step = f // (3 if spin else 8)
    for n, (x, y) in enumerate(L.BULBS):
        on = (n + step) % 3 == 0 if spin else (n + step) % 2 == 0; s = 1. if on else .12; x0, y0 = x - 110, y - 110; cx = max(0, -x0), min(220, W - x0); reg = base[y0:y0 + 220, x0 + cx[0]:x0 + cx[1]]; reg[:] = 1 - (1 - reg) * (1 - np.clip(SPOT[:, cx[0]:cx[1]] * s, 0, 1))
    sg = signs((f // 8) % 2 == 0, spin, 'TIPP AUFS BILD!' if spin else 'NOCH MAL!'); base = put_glow(base, sg, 22, .9); a = np.asarray(sg, 'f4') / 255; m = a.max(2, keepdims=True); base = base * (1 - m) + a * m
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype('uint8'))
    z = 1 + .018 * math.exp(-((t / L.BEAT) % 1) * 5) * spin + .02 + .055 * ss((t - J) / .25) * (1 - ss((t - L.GO + .1) / .35)); sh = sum(9 * math.exp(-(t - q) * 11) for q in L.STOPS + (L.GO,) if t >= q)
    w, h = W / z, HH / z; cx, cy = 525 + sh * math.sin(t * 91) * .6, 880 + sh * math.cos(t * 73); cx = min(max(cx, w / 2), W - w / 2); cy = min(max(cy, h / 2), HH - h / 2)
    if z > 1.0005: im = im.resize((W, HH), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    for a, b, s, y, size, col, r in TXT:
        if a <= t < b: p = min(1, max(0, (t - a) / .16)); caption(im, s, y, size, col, (.6 + .4 * p + .12 * math.sin(p * math.pi)) * (1 + .03 * math.sin(t * 12.566) * spin), r)
    return im


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for a in sys.argv[1:]: frame(int(a)).save(f'{H}/build/p{a}.jpg', quality=92)
        sys.exit()
    from multiprocessing import Pool
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(L.FPS), '-i', '-', '-i', f'{H}/build/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '30', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '256k', '-t', str(L.END), '-movflags', '+faststart', f'{H}/../../dein-2027-video.mp4'], stdin=subprocess.PIPE)
    with Pool(4) as po:
        for im in po.imap(frame, range(L.FRAMES), 4): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
