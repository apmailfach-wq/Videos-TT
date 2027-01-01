"""python3 film.py 75 105 -> Vorschau build/pN.jpg (FR=Bildordner) | python3 film.py -> echt-oder-kuchen-video.mp4"""
import os, sys, math, subprocess, functools
from PIL import Image, ImageDraw, ImageFont
import ablauf as A
H = os.path.dirname(os.path.abspath(__file__)); W, HH = 1080, 1920; FR = os.environ.get('FR', f'{H}/build/f')
font = functools.lru_cache(None)(lambda s: ImageFont.truetype(f'{H}/../../fonts/Unbounded_900Black.ttf', s)); EMO = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
YEL, PIN, INK, CY = (255, 214, 50), (255, 70, 135), (16, 30, 48), (150, 240, 250)


@functools.lru_cache(64)
def label(parts, size, w=1000):
    L = lambda s: sum(font(s).getlength(x) for x, _ in parts)
    while L(size) > w: size -= 1
    im = Image.new('RGBA', (1160, int(size * 1.9)), 0); d = ImageDraw.Draw(im); x = 580 - L(size) / 2; y = im.height / 2
    for s, c in parts: d.text((x, y), s, font=font(size), fill=INK, anchor='lm', stroke_width=max(8, size // 8), stroke_fill=INK); x += font(size).getlength(s)
    x = 580 - L(size) / 2
    for s, c in parts: d.text((x, y), s, font=font(size), fill=c, anchor='lm'); x += font(size).getlength(s)
    return im


@functools.lru_cache(16)
def emoji(e, s): m = Image.new('RGBA', (160, 160), 0); ImageDraw.Draw(m).text((80, 80), e, font=EMO, embedded_color=True, anchor='mm'); return m.crop(m.getbbox()).resize((s, s), Image.LANCZOS)


def put(im, la, y, sc=1., rot=0, x=540):
    if sc != 1: la = la.resize((max(1, int(la.width * sc)), max(1, int(la.height * sc))), Image.BICUBIC)
    if rot: la = la.rotate(rot, Image.BICUBIC, expand=True)
    im.paste(la, (int(x - la.width / 2), int(y - la.height / 2)), la)


pop = lambda u: 0 if u <= 0 else (min(1, u / .12) * (1 + .25 * math.sin(min(1, u / .22) * math.pi)))


def frame(f):
    t = f / A.FPS; i, u = A.runde(t); w = u - A.CUT; im = Image.open(f'{FR}/{f:04d}.jpg').convert('RGB').resize((W, HH), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA'); last = i == 4
    for k in range(5):                                                      # Zwischenstand
        x = 540 + (k - 2) * 84; done = k < i or (k == i and w > .25); d.ellipse((x - 31, 119, x + 31, 181), fill=INK + (230,), outline=(255, 255, 255) if k == i else CY + (150,), width=4)
        if done: put(im, emoji('🪙' if A.REAL[k] else '🍰', 42), 150, pop(w - .25) if k == i else 1, 0, x)
    if w < 0:
        put(im, label((('ECHT', YEL), (' ODER ', 'white'), ('KUCHEN?', PIN)), 92) if not last else label((('UND DAS ', 'white'), ('MESSER?', YEL)), 96), 262, 1 if i == 0 else pop(u - .05)); p = 1 - u / A.CUT
        d.rounded_rectangle((240, 340, 840, 370), 15, fill=INK + (230,)); c = YEL if p > .34 else (255, 60, 60)
        if p > .03: d.rounded_rectangle((246, 346, 246 + max(18, 588 * p), 364), 9, fill=c)
    elif not last: s = 'ECHT!' if A.REAL[i] else 'KUCHEN!'; put(im, label(((s, YEL if A.REAL[i] else PIN),), 158), 300, pop(w - .12), -4 if i % 2 else 4)
    elif w < 1.55:
        if w > .2: put(im, label((('AUCH KUCHEN!', PIN),), 130), 300, pop(w - .2), 3)
    else: put(im, label((('WIE VIELE HATTEST DU?', 'white'),), 90), 262, pop(w - 1.55)); put(im, label((("SCHREIB'S REIN!", YEL),), 100), 375, pop(w - 1.8))
    if -.01 <= w < .1 and A.REAL[i]: im = Image.blend(im, Image.new('RGB', im.size, 'white'), .35 * (1 - w / .1))
    return im


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for a in sys.argv[1:]: frame(int(a)).save(f'{H}/build/p{a}.jpg', quality=92)
        sys.exit()
    from multiprocessing import Pool
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(A.FPS), '-i', '-', '-i', f'{H}/build/mix.wav', '-vf', 'unsharp=5:5:0.5', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '256k', '-t', str(A.END), '-movflags', '+faststart', f'{H}/../../echt-oder-kuchen-video.mp4'], stdin=subprocess.PIPE)
    with Pool(4) as po:
        for im in po.imap(frame, range(A.FRAMES), 4): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
