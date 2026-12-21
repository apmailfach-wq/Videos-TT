"""Cartoon drawing kit (pycairo): primitives, characters, props, backgrounds.

All characters are drawn in a local coordinate system with the origin at the
feet (ground contact), y pointing down, facing +x.  `face=-1` mirrors them.
"""
import math
import random

import cairo

TAU = 2 * math.pi
OUT = (0.11, 0.07, 0.06)


# ----------------------------------------------------------------- helpers
def C(h, a=1.0):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(ch * 2 for ch in h)
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, k):
    return tuple(a + (b - a) * k for a, b in zip(c1, c2))


def src(ctx, c):
    if len(c) == 4:
        ctx.set_source_rgba(*c)
    else:
        ctx.set_source_rgb(*c)


def fs(ctx, fill, lw=6, out=OUT):
    """Fill current path, then stroke it with the outline colour."""
    src(ctx, fill)
    ctx.fill_preserve()
    src(ctx, out)
    ctx.set_line_width(lw)
    ctx.stroke()


def ell(ctx, cx, cy, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def poly(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


def limb(ctx, pts, w, color, lw=6):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    poly(ctx, pts, close=False)
    src(ctx, OUT)
    ctx.set_line_width(w + 2 * lw)
    ctx.stroke_preserve()
    src(ctx, color)
    ctx.set_line_width(w)
    ctx.stroke()


def ik(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    d = max(min(d, l1 + l2 - 1e-3), abs(l1 - l2) + 1e-3)
    ang = math.atan2(dy, dx)
    cos_a = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    A = math.acos(max(-1.0, min(1.0, cos_a)))
    k = ang + bend * A
    return (a[0] + l1 * math.cos(k), a[1] + l1 * math.sin(k))


def fk(s, sa, ea, l1, l2):
    """Arm forward kinematics. Angles in degrees from straight down, + = forward."""
    a1 = math.radians(sa)
    e = (s[0] + l1 * math.sin(a1), s[1] + l1 * math.cos(a1))
    a2 = math.radians(sa + ea)
    h = (e[0] + l2 * math.sin(a2), e[1] + l2 * math.cos(a2))
    return e, h, sa + ea


def shade_path(ctx, path, edge_x, y0, y1, a=0.13):
    """Cel shadow: darken the part of `path` left of a curved edge."""
    ctx.save()
    ctx.new_path()
    ctx.append_path(path)
    ctx.clip()
    ctx.new_path()
    ctx.move_to(edge_x - 2000, y1 - 50)
    ctx.line_to(edge_x, y1 - 50)
    ctx.curve_to(edge_x + 30, (y0 + y1) / 2, edge_x - 10, y0, edge_x + 20, y0 + 50)
    ctx.line_to(edge_x - 2000, y0 + 50)
    ctx.close_path()
    ctx.set_source_rgba(0.15, 0.05, 0.1, a)
    ctx.fill()
    ctx.restore()


def shadow(ctx, x, y, rx, a=0.28):
    ctx.save()
    g = cairo.RadialGradient(x, y, 0, x, y, rx)
    g.add_color_stop_rgba(0, 0, 0, 0, a)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.translate(x, y)
    ctx.scale(1, 0.22)
    ctx.translate(-x, -y)
    ctx.set_source(g)
    ctx.arc(x, y, rx, 0, TAU)
    ctx.fill()
    ctx.restore()


def text(ctx, s, x, y, size, color, weight=cairo.FONT_WEIGHT_BOLD, align=0.5,
         font='DejaVu Sans', outline=None, ow=0):
    ctx.save()
    m = ctx.get_matrix()
    if m.xx * m.yy - m.xy * m.yx < 0:  # mirrored character: keep text readable
        ctx.translate(x, 0)
        ctx.scale(-1, 1)
        ctx.translate(-x, 0)
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    ctx.move_to(x - ext.width * align - ext.x_bearing, y)
    ctx.text_path(s)
    if outline:
        src(ctx, outline)
        ctx.set_line_width(ow)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    src(ctx, color)
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------ character styles
KEVIN = dict(
    skin=C('#f2c09a'), hair=C('#4a2816'), hair_style='kevin',
    top=C('#f5891f'), top_kind='hoodie', bottom=C('#35589a'), bottom_kind='jeans',
    shoe=C('#fbfbfb'), shoe_accent=C('#e2392f'),
    thigh=132, shin=128, hip_w=40, torso=205, shoulder_w=80, upper=108, fore=100,
    leg_w=46, arm_w=38, head_rx=104, head_ry=114, neck=26, stubble=True, detail=2,
    eye_scale=1.0,
)

OPA = dict(
    skin=C('#f0b897'), hair=C('#f4f1ea'), hair_style='opa',
    top=C('#c9a86b'), top_kind='cardigan', bottom=C('#6b4a33'), bottom_kind='cord',
    shoe=C('#7a2f2f'), shoe_accent=C('#d9b36a'), shoe_kind='slipper',
    thigh=58, shin=54, hip_w=40, torso=150, shoulder_w=70, upper=70, fore=64,
    leg_w=40, arm_w=32, head_rx=92, head_ry=96, neck=8, detail=2, belly=True,
    eye_scale=0.9, glasses=True, mustache=True, badge='ZEITAMT',
)


def person_style(seed, **kw):
    """Random crowd/extra style."""
    r = random.Random(seed)
    skins = ['#f6cfae', '#e9b48c', '#c98d64', '#8d5a3b', '#f3c6a5', '#b07850']
    hairs = ['#2a1a12', '#6b3d1f', '#d9a441', '#1b1b1b', '#9a4a1e', '#8c8c8c']
    tops = ['#3d7dd8', '#2fae7a', '#d94f4f', '#7d4fd9', '#e0b23a', '#25a0b8', '#e36fa5', '#556070']
    bottoms = ['#2d3548', '#4a4f5c', '#6a4b34', '#26446e', '#3a3a3a']
    st = dict(
        skin=C(r.choice(skins)), hair=C(r.choice(hairs)),
        hair_style=r.choice(['short', 'long', 'bun', 'cap', 'curly', 'short']),
        top=C(r.choice(tops)), top_kind=r.choice(['tshirt', 'shirt', 'tshirt', 'jacket']),
        bottom=C(r.choice(bottoms)), bottom_kind='jeans',
        shoe=C(r.choice(['#2b2b2b', '#5a3a22', '#efefef'])), shoe_accent=C('#888888'),
        thigh=r.uniform(118, 136), shin=r.uniform(115, 130), hip_w=36,
        torso=r.uniform(185, 210), shoulder_w=r.uniform(64, 78), upper=100, fore=94,
        leg_w=38, arm_w=32, head_rx=82, head_ry=90, neck=26, detail=1, eye_scale=0.8,
        cap=C(r.choice(tops)),
    )
    st.update(kw)
    return st


def _expr_defaults(expr):
    # eyes: 'open', 'wide', 'smug', 'closed', 'squeeze', 'half'
    # brows: (left_angle, right_angle, raise)  angle + = inner end down (angry)
    # mouth: (width, smile, base_open)
    E = {
        'neutral': ('open', (0, 0, 0), (40, 6, 0.0)),
        'grin': ('open', (-6, -6, 6), (70, 22, 0.15)),
        'shout': ('wide', (14, 14, 4), (64, 6, 0.55)),
        'laugh': ('closed', (-10, -10, 10), (78, 20, 0.6)),
        'smug': ('smug', (-4, 14, 4), (62, 20, 0.0)),
        'shock': ('wide', (-18, -18, 26), (40, -4, 0.35)),
        'nervous': ('open', (-20, -20, 14), (52, -10, 0.05)),
        'panic': ('wide', (-26, -26, 30), (58, -14, 0.7)),
        'amazed': ('wide', (-14, -14, 22), (60, 16, 0.3)),
        'calm': ('half', (0, 0, 0), (40, 4, 0.0)),
        'smirk': ('half', (6, -6, 4), (48, 14, 0.0)),
        'sneeze': ('squeeze', (18, 18, -4), (46, -4, 0.7)),
        'talk': ('open', (-4, -4, 4), (40, 6, 0.4)),
        'chew': ('open', (0, 0, 0), (36, 4, 0.35)),
        'bored': ('half', (4, 4, -4), (36, -2, 0.0)),
        'glare': ('half', (26, 26, -10), (34, -14, 0.0)),
        'surprised': ('wide', (-14, -14, 18), (30, 0, 0.45)),
        'sip': ('closed', (-6, -6, 8), (20, 0, 0.0)),
        'wink': ('wink', (4, -10, 6), (50, 18, 0.0)),
    }
    return E.get(expr, E['neutral'])


# ----------------------------------------------------------------- hands
def _capsule(ctx, x0, y0, x1, y1, r):
    """Rounded finger segment as a closed path."""
    ang = math.atan2(y1 - y0, x1 - x0)
    ctx.new_sub_path()
    ctx.arc(x1, y1, r, ang - math.pi / 2, ang + math.pi / 2)
    ctx.arc(x0, y0, r, ang + math.pi / 2, ang + 3 * math.pi / 2)
    ctx.close_path()


def _merged(ctx, build, fill, lw):
    """Fill several overlapping shapes as one silhouette with a single clean outline."""
    ctx.new_path()
    build()
    src(ctx, OUT)
    ctx.set_line_width(lw * 2)
    ctx.stroke()
    build()
    src(ctx, fill)
    ctx.fill()


def _crease(ctx, pts, lw, a=0.85):
    ctx.new_path()
    poly(ctx, pts, close=False)
    src(ctx, OUT[:3] + (a,))
    ctx.set_line_width(lw * 0.7)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def hand(ctx, u, skin, lw, pose='relax', spread=0.0):
    """Cartoon hand (3 fingers + thumb). Local frame: wrist at origin, +y along the
    fingers, +x = thumb side.  u ~ wrist radius.
    poses: relax, grip (wrapped around a held prop), fist, point, open."""
    shade = mix(skin, (0.45, 0.15, 0.1, 1), 0.18)
    if pose == 'hidden':   # hand is covered by a held prop (glove puppet etc.)
        return
    if pose == 'open':
        sp = 0.35 + 0.25 * spread
        fingers = [(-sp * 1.15, 2.35), (-sp * 0.35, 2.55), (sp * 0.45, 2.45)]

        def b():
            ell(ctx, 0, 0.95 * u, 0.92 * u, 0.85 * u)
            for ang, ln in fingers:
                x1, y1 = math.sin(ang) * ln * u, 0.9 * u + math.cos(ang) * ln * u * 0.62
                _capsule(ctx, math.sin(ang) * 0.5 * u, 1.1 * u, x1, y1, 0.27 * u)
            _capsule(ctx, 0.6 * u, 0.7 * u, 1.45 * u, 0.25 * u, 0.28 * u)  # thumb out
        _merged(ctx, b, skin, lw)
        _crease(ctx, [(-0.25 * u, 1.35 * u), (-0.05 * u, 1.05 * u)], lw, 0.5)
        return
    if pose == 'relax':
        def b():
            ell(ctx, 0, 0.95 * u, 0.9 * u, 0.88 * u)
            _capsule(ctx, -0.55 * u, 1.2 * u, -0.62 * u, 1.95 * u, 0.29 * u)
            _capsule(ctx, -0.02 * u, 1.3 * u, -0.05 * u, 2.15 * u, 0.3 * u)
            _capsule(ctx, 0.48 * u, 1.25 * u, 0.42 * u, 2.0 * u, 0.28 * u)
            _capsule(ctx, 0.65 * u, 0.65 * u, 0.98 * u, 1.35 * u, 0.27 * u)  # thumb
        _merged(ctx, b, skin, lw)
        _crease(ctx, [(-0.3 * u, 1.55 * u), (-0.3 * u, 2.0 * u)], lw)
        _crease(ctx, [(0.22 * u, 1.6 * u), (0.22 * u, 2.0 * u)], lw)
        return
    # grip / fist / point share a closed fist
    ext = pose == 'point'

    def b():
        ell(ctx, 0.05 * u, 0.95 * u, 1.0 * u, 0.95 * u)
        if ext:
            _capsule(ctx, 0.25 * u, 1.3 * u, 0.3 * u, 2.75 * u, 0.29 * u)
    _merged(ctx, b, skin, lw)
    # curled fingers seen from the front: three rolls wrapping around the prop
    n = 2 if ext else 3
    for k in range(n):
        y = (0.55 + 0.42 * k) * u + (0.42 * u if ext else 0)
        rrect(ctx, -1.05 * u, y, 1.6 * u, 0.5 * u, 0.25 * u)
        fs(ctx, skin if k % 2 == 0 else mix(skin, shade, 0.4), lw * 0.85)
    # thumb across the front
    ctx.new_path()
    _capsule(ctx, 0.85 * u, 0.35 * u, 0.25 * u, 0.75 * u, 0.27 * u)
    fs(ctx, skin, lw * 0.85)
    ctx.new_path()



# ------------------------------------------------------------------ figure
def figure(ctx, st, x=0, y=0, s=1.0, face=1, walk=None, stride=55, lift=26,
           arm_b=(8, 18), arm_f=(-8, 18), lean=0.0, head_tilt=0.0, turn=0.0,
           expr='neutral', mouth=0.0, look=(0, 0), blink=0.0, sweat=0.0,
           hold_b=None, hold_f=None, feet=None, bob=True, squash=1.0, mouth_item=None,
           brow_extra=0.0, under_layer=None, hand_b=None, hand_f=None, head_extra=None):
    """Draw a full character. arm_* = (shoulder_deg, elbow_deg)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s * squash)
    lw = 6 if st.get('detail', 1) >= 2 else 5

    th, sh = st['thigh'], st['shin']
    leg = th + sh - 6
    body_bob = 0.0
    if walk is not None:
        fx_f = stride * math.sin(walk)
        fx_b = -fx_f
        lf_f = max(0.0, math.cos(walk)) * lift
        lf_b = max(0.0, -math.cos(walk)) * lift
        if bob:
            body_bob = -abs(math.cos(walk)) * 7
        feet_pts = ((fx_b - 6, -lf_b), (fx_f + 6, -lf_f))
    elif feet is not None:
        feet_pts = feet
    else:
        feet_pts = ((-st['hip_w'] * 0.55, 0), (st['hip_w'] * 0.55, 0))

    hip_y = -leg + body_bob
    ctx.translate(0, 0)

    # lean around hips
    def lean_tf():
        ctx.translate(0, hip_y)
        ctx.rotate(math.radians(lean))
        ctx.translate(0, -hip_y)

    hb = (-st['hip_w'] * 0.45, hip_y)
    hf = (st['hip_w'] * 0.45, hip_y)
    sh_y = hip_y - st['torso']
    sbx, sfx = -st['shoulder_w'] * 0.92, st['shoulder_w'] * 0.92

    def draw_leg(hp, ft, near):
        ank = (ft[0] - 2, ft[1] - 34)          # leg ends at the ankle, inside the shoe
        knee = ik(hp, ank, th, sh - 34, -1)
        col = st['bottom']
        if near and st.get('zigzag'):            # cartoon-broken leg: lightning bolt hip -> ankle, foot backwards
            dx, dy = ank[0] - hp[0], ank[1] - hp[1]
            ln = math.hypot(dx, dy) + 1e-6
            px, py = -dy / ln, dx / ln
            z = st['zigzag'] * 80
            pts = [hp]
            for f, o in ((0.26, 1.0), (0.52, -1.0), (0.78, 0.8)):
                pts.append((hp[0] + dx * f + px * z * o, hp[1] + dy * f + py * z * o))
            pts.append(ank)
            limb(ctx, pts, st['leg_w'], col, lw)
            ctx.save()                           # pain marks at the bends
            src(ctx, C('#e2392f'))
            ctx.set_line_width(5)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for kx, ky in pts[1:4]:
                for a_ in (-0.5, 0.2, 0.9):
                    ctx.move_to(kx + math.cos(a_) * 34, ky - math.sin(a_) * 34 - 4)
                    ctx.line_to(kx + math.cos(a_) * 52, ky - math.sin(a_) * 52 - 4)
            ctx.stroke()
            ctx.restore()
            ctx.save()                           # foot points backwards
            ctx.translate(ft[0], 0)
            ctx.scale(-1, 1)
            ctx.translate(-ft[0], 0)
            draw_shoe(ft, near)
            ctx.restore()
            return
        if st.get('bottom_kind') == 'skirt':
            col = st.get('legs', st['skin'])
        if not near:
            col = mix(col, (0, 0, 0, 1), 0.12)
        limb(ctx, [hp, knee, ank], st['leg_w'] * (0.9 if st.get('bottom_kind') == 'skirt' else 1.0), col, lw)
        if st.get('bottom_kind') == 'cord':  # corduroy ribs
            ctx.save()
            src(ctx, mix(col, (0, 0, 0, 1), 0.25))
            ctx.set_line_width(2)
            for k in (0.3, 0.6):
                px = hp[0] + (knee[0] - hp[0]) * k
                py = hp[1] + (knee[1] - hp[1]) * k
                ctx.move_to(px - 10, py)
                ctx.line_to(px + 10, py)
            ctx.stroke()
            ctx.restore()
        draw_shoe(ft, near)

    def draw_shoe(ft, near):
        fx, fy = ft
        col = st['shoe'] if near else mix(st['shoe'], (0, 0, 0, 1), 0.12)
        if st.get('shoe_kind') == 'slipper':
            ctx.new_path()
            ctx.move_to(fx - 34, fy)
            ctx.curve_to(fx - 38, fy - 30, fx - 20, fy - 44, fx + 6, fy - 42)
            ctx.curve_to(fx + 40, fy - 38, fx + 62, fy - 20, fx + 60, fy)
            ctx.close_path()
            fs(ctx, col, lw)
            ctx.new_path()
            ctx.move_to(fx + 6, fy - 38)
            ctx.curve_to(fx + 30, fy - 34, fx + 48, fy - 22, fx + 54, fy - 8)
            src(ctx, st['shoe_accent'])
            ctx.set_line_width(7)
            ctx.stroke()
            return
        if st.get('shoe_kind') == 'oxford':   # polished leather dress shoe
            ctx.new_path()
            ctx.move_to(fx - 34, fy - 8)
            ctx.line_to(fx - 34, fy)
            ctx.line_to(fx - 14, fy)
            ctx.line_to(fx - 14, fy - 8)
            ctx.close_path()
            fs(ctx, C('#2a1a10'), lw * 0.7)          # heel block
            ctx.new_path()
            ctx.move_to(fx - 34, fy - 8)
            ctx.curve_to(fx - 38, fy - 30, fx - 34, fy - 44, fx - 26, fy - 46)
            ctx.curve_to(fx - 6, fy - 42, fx + 12, fy - 44, fx + 24, fy - 40)
            ctx.curve_to(fx + 46, fy - 30, fx + 70, fy - 20, fx + 72, fy - 8)
            ctx.curve_to(fx + 72, fy - 2, fx + 66, fy, fx + 58, fy)
            ctx.line_to(fx - 10, fy)
            ctx.close_path()
            fs(ctx, col, lw * 0.9)
            ctx.move_to(fx - 12, fy - 4)
            ctx.line_to(fx + 64, fy - 4)
            src(ctx, C('#2a1a10'))
            ctx.set_line_width(5)
            ctx.stroke()
            ctx.move_to(fx + 30, fy - 36)                 # toe-cap seam
            ctx.curve_to(fx + 26, fy - 24, fx + 32, fy - 12, fx + 38, fy - 8)
            src(ctx, mix(col, (0, 0, 0, 1), 0.4))
            ctx.set_line_width(3)
            ctx.stroke()
            for k in range(2):
                ctx.move_to(fx + 2 + k * 9, fy - 42)
                ctx.line_to(fx + 10 + k * 9, fy - 38)
            ctx.stroke()
            ctx.new_path()                                 # polish shine
            ctx.move_to(fx + 40, fy - 26)
            ctx.curve_to(fx + 52, fy - 24, fx + 60, fy - 18, fx + 64, fy - 12)
            src(ctx, (1, 1, 1, 0.55))
            ctx.set_line_width(5)
            ctx.stroke()
            return
        light = sum(col[:3]) / 3 > 0.6
        sole = mix(col, (0.18, 0.18, 0.2, 1), 0.35) if light else mix(col, (0.92, 0.9, 0.86, 1), 0.75)
        # sole: flat bottom, rounded toe, small heel
        ctx.new_path()
        ctx.move_to(fx - 36, fy - 14)
        ctx.line_to(fx + 58, fy - 14)
        ctx.curve_to(fx + 68, fy - 14, fx + 70, fy, fx + 58, fy)
        ctx.line_to(fx - 32, fy)
        ctx.curve_to(fx - 38, fy, fx - 40, fy - 14, fx - 36, fy - 14)
        ctx.close_path()
        fs(ctx, sole, lw * 0.8)
        # upper: heel counter, collar around the ankle, tongue, long toe box
        ctx.new_path()
        ctx.move_to(fx - 36, fy - 12)
        ctx.curve_to(fx - 40, fy - 30, fx - 38, fy - 50, fx - 30, fy - 56)
        ctx.curve_to(fx - 12, fy - 52, fx + 10, fy - 54, fx + 26, fy - 60)
        ctx.curve_to(fx + 32, fy - 50, fx + 34, fy - 42, fx + 40, fy - 36)
        ctx.curve_to(fx + 56, fy - 30, fx + 66, fy - 22, fx + 64, fy - 12)
        ctx.close_path()
        fs(ctx, col, lw * 0.9)
        # toe cap seam
        ctx.new_path()
        ctx.move_to(fx + 40, fy - 13)
        ctx.curve_to(fx + 38, fy - 24, fx + 44, fy - 32, fx + 50, fy - 32)
        src(ctx, mix(col, (0, 0, 0, 1), 0.35))
        ctx.set_line_width(3)
        ctx.stroke()
        # laces
        ctx.set_line_width(4)
        src(ctx, mix(col, (0, 0, 0, 1), 0.5) if light else (0.95, 0.95, 0.95, 1))
        for k in range(3):
            x0 = fx + 4 + k * 10
            ctx.move_to(x0, fy - 50 + k * 6)
            ctx.line_to(x0 + 12, fy - 46 + k * 6)
        ctx.stroke()
        if st.get('detail', 1) >= 2:  # sporty side stripe
            ctx.new_path()
            ctx.move_to(fx - 26, fy - 22)
            ctx.curve_to(fx - 6, fy - 20, fx + 12, fy - 28, fx + 30, fy - 40)
            src(ctx, st['shoe_accent'])
            ctx.set_line_width(7)
            ctx.stroke()

    def draw_arm(sp, ang, near, hold, pose=None):
        e, h, a2 = fk(sp, ang[0], ang[1], st['upper'], st['fore'])
        col = st['top'] if near else mix(st['top'], (0, 0, 0, 1), 0.12)
        if st.get('top_kind') == 'tshirt':
            mid = (sp[0] + (e[0] - sp[0]) * 0.55, sp[1] + (e[1] - sp[1]) * 0.55)
            limb(ctx, [sp, e, h], st['arm_w'] * 0.82, st['skin'], lw)
            limb(ctx, [sp, mid], st['arm_w'] * 1.05, col, lw)
        else:
            limb(ctx, [sp, e, h], st['arm_w'], col, lw)
            # cuff
            cx = e[0] + (h[0] - e[0]) * 0.86
            cy = e[1] + (h[1] - e[1]) * 0.86
            ctx.save()
            ctx.translate(cx, cy)
            ctx.rotate(-math.radians(a2))
            rrect(ctx, -st['arm_w'] * 0.62, -8, st['arm_w'] * 1.24, 16, 6)
            fs(ctx, mix(col, (0, 0, 0, 1), 0.15), lw * 0.8)
            ctx.restore()
        # hand
        ctx.save()
        ctx.translate(*h)
        ctx.rotate(-math.radians(a2))
        u = st['arm_w'] * 0.7
        if pose is None:
            pose = 'grip' if hold is not None else ('open' if abs(ang[0]) > 115 else 'relax')
        skin = st['skin'] if near else mix(st['skin'], (0, 0, 0, 1), 0.08)
        if hold is not None and getattr(hold, 'upright', False):
            # prop stays vertical in world space (cups etc.); the fist wraps around it
            ctx.translate(0, 0.9 * u)
            ctx.rotate(math.radians(a2) - math.radians(lean))
            hold(ctx)
            ctx.translate(0, -0.95 * u)
            hand(ctx, u, skin, lw * 0.8, pose)
        else:
            if hold is not None:
                hold(ctx)
            hand(ctx, u, skin, lw * 0.8, pose)
        ctx.restore()

    # --- back leg + back arm
    ctx.save()
    draw_leg(hb, feet_pts[0], False)
    ctx.restore()

    ctx.save()
    lean_tf()
    draw_arm((sbx * 0.55, sh_y + 18), arm_b, False, hold_b, hand_b)
    ctx.restore()

    draw_leg(hf, feet_pts[1], True)

    ctx.save()
    lean_tf()
    draw_torso(ctx, st, hip_y, sh_y, lw)
    # head
    head_cy = sh_y - st['neck'] - st['head_ry'] * 0.82
    ctx.save()
    ctx.translate(0, sh_y)
    ctx.rotate(math.radians(head_tilt))
    ctx.translate(0, -sh_y)
    draw_head(ctx, st, 0, head_cy, expr, mouth, look, blink, sweat, turn, lw, mouth_item, brow_extra)
    if head_extra is not None:
        head_extra(ctx, 0, head_cy, st['head_rx'], st['head_ry'], lw)
    ctx.restore()
    draw_arm((sfx * 0.72, sh_y + 18), arm_f, True, hold_f, hand_f)
    ctx.restore()
    ctx.restore()


def draw_torso(ctx, st, hip_y, sh_y, lw):
    sw = st['shoulder_w']
    kind = st.get('top_kind')
    top = st['top']
    bw = sw * 0.92
    if st.get('belly'):
        ctx.new_path()
        ctx.move_to(-sw, sh_y + 20)
        ctx.curve_to(-sw - 4, sh_y - 8, sw + 4, sh_y - 8, sw, sh_y + 20)
        ctx.curve_to(sw + 46, sh_y + 70, sw + 44, hip_y + 10, sw * 0.6, hip_y + 22)
        ctx.line_to(-sw * 0.8, hip_y + 22)
        ctx.curve_to(-sw - 20, hip_y, -sw - 10, sh_y + 70, -sw, sh_y + 20)
        ctx.close_path()
        path = ctx.copy_path()
        fs(ctx, top, lw)
        shade_path(ctx, path, -sw * 0.4, hip_y + 30, sh_y - 20)
        if kind == 'cardigan':
            # shirt v-neck + buttons
            ctx.move_to(-20, sh_y + 4)
            ctx.line_to(10, sh_y + 70)
            ctx.line_to(36, sh_y + 4)
            ctx.close_path()
            fs(ctx, C('#f2efe6'), lw * 0.7)
            ctx.move_to(10, sh_y + 70)
            ctx.curve_to(30, sh_y + 110, 40, hip_y - 20, 30, hip_y + 20)
            src(ctx, OUT)
            ctx.set_line_width(lw * 0.7)
            ctx.stroke()
            for k in range(3):
                by = sh_y + 92 + k * 30
                bx = 18 + k * 7
                ell(ctx, bx + 14, by, 7, 7)
                fs(ctx, C('#7a5a2e'), 3)
            if st.get('badge'):
                rrect(ctx, -sw * 0.82, sh_y + 34, 64, 30, 5)
                fs(ctx, C('#ffffff'), 3)
                text(ctx, st['badge'], -sw * 0.82 + 32, sh_y + 55, 13, C('#1d3b8a'))
            # pocket
            rrect(ctx, -sw * 0.75, hip_y - 52, 46, 40, 8)
            fs(ctx, mix(top, (0, 0, 0, 1), 0.1), lw * 0.6)
        return
    # generic torso: rounded trapezoid
    ctx.new_path()
    ctx.move_to(-sw, sh_y + 26)
    ctx.curve_to(-sw, sh_y - 4, -sw * 0.6, sh_y - 10, 0, sh_y - 10)
    ctx.curve_to(sw * 0.6, sh_y - 10, sw, sh_y - 4, sw, sh_y + 26)
    ctx.line_to(bw, hip_y + 18)
    ctx.curve_to(bw, hip_y + 30, -bw, hip_y + 30, -bw, hip_y + 18)
    ctx.close_path()
    path = ctx.copy_path()
    fs(ctx, top, lw)
    shade_path(ctx, path, -sw * 0.35, hip_y, sh_y)
    dark = mix(top, (0, 0, 0, 1), 0.18)
    if kind == 'hoodie':
        # hood collar
        ctx.new_path()
        ctx.move_to(-sw * 0.62, sh_y + 2)
        ctx.curve_to(-sw * 0.5, sh_y + 46, sw * 0.5, sh_y + 46, sw * 0.62, sh_y + 2)
        ctx.curve_to(sw * 0.4, sh_y - 22, -sw * 0.4, sh_y - 22, -sw * 0.62, sh_y + 2)
        fs(ctx, dark, lw * 0.8)
        # strings
        src(ctx, C('#fff4e0'))
        ctx.set_line_width(6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for sx in (-16, 16):
            ctx.move_to(sx, sh_y + 30)
            ctx.line_to(sx + sx * 0.2, sh_y + 86)
        ctx.stroke()
        # kangaroo pocket
        ctx.new_path()
        ctx.move_to(-bw * 0.62, hip_y - 8)
        ctx.line_to(-bw * 0.42, hip_y - 66)
        ctx.line_to(bw * 0.42, hip_y - 66)
        ctx.line_to(bw * 0.62, hip_y - 8)
        ctx.close_path()
        fs(ctx, mix(top, (1, 1, 1, 1), 0.06), lw * 0.7)
        # waistband
        rrect(ctx, -bw - 2, hip_y + 4, 2 * bw + 4, 22, 10)
        fs(ctx, dark, lw * 0.7)
    elif kind in ('shirt', 'apron'):
        ctx.move_to(-22, sh_y - 6)
        ctx.line_to(0, sh_y + 24)
        ctx.line_to(22, sh_y - 6)
        src(ctx, OUT)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
        if kind == 'apron':
            rrect(ctx, -bw * 0.8, sh_y + 60, bw * 1.6, hip_y - sh_y + 10, 14)
            fs(ctx, st.get('apron', C('#d23b3b')), lw * 0.7)
            text(ctx, st.get('apron_txt', ''), 0, sh_y + 120, 26, C('#ffffff'))
    elif kind == 'suit':
        ctx.move_to(-26, sh_y - 6)
        ctx.line_to(0, sh_y + 70)
        ctx.line_to(26, sh_y - 6)
        ctx.close_path()
        fs(ctx, C('#f5f5f5'), lw * 0.7)
        ctx.move_to(0, sh_y + 10)
        ctx.line_to(-9, sh_y + 60)
        ctx.line_to(0, sh_y + 76)
        ctx.line_to(9, sh_y + 60)
        ctx.close_path()
        fs(ctx, st.get('tie', C('#c43a3a')), lw * 0.5)
        for sx in (-1, 1):
            ctx.move_to(sx * 28, sh_y - 4)
            ctx.line_to(sx * 4, sh_y + 92)
        src(ctx, OUT)
        ctx.set_line_width(lw * 0.8)
        ctx.stroke()
        if st.get('pocket'):  # pocket square + buttons
            ctx.new_path()
            ctx.move_to(-bw * 0.72, sh_y + 58)
            ctx.line_to(-bw * 0.6, sh_y + 44)
            ctx.line_to(-bw * 0.5, sh_y + 54)
            ctx.line_to(-bw * 0.4, sh_y + 46)
            ctx.line_to(-bw * 0.36, sh_y + 58)
            ctx.close_path()
            fs(ctx, st['pocket'], lw * 0.4)
            ctx.move_to(-bw * 0.76, sh_y + 58)
            ctx.line_to(-bw * 0.32, sh_y + 58)
            src(ctx, OUT)
            ctx.set_line_width(lw * 0.5)
            ctx.stroke()
            for k in range(2):
                ell(ctx, 6, sh_y + 108 + k * 34, 5, 5)
                fs(ctx, C('#1a1a1a'), 2)
    elif kind == 'jacket':
        ctx.move_to(0, sh_y)
        ctx.line_to(0, hip_y + 22)
        src(ctx, OUT)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
        ell(ctx, 0, sh_y + 6, 26, 14)
        fs(ctx, dark, lw * 0.6)
    elif kind == 'dress':
        pass
    if st.get('bottom_kind') == 'skirt':
        ctx.new_path()
        ctx.move_to(-bw, hip_y + 10)
        ctx.line_to(-bw - 26, hip_y + 110)
        ctx.line_to(bw + 26, hip_y + 110)
        ctx.line_to(bw, hip_y + 10)
        ctx.close_path()
        fs(ctx, st['bottom'], lw)


def draw_hair_back(ctx, st, cx, cy, rx, ry, lw):
    hs = st.get('hair_style')
    if hs == 'long':
        ctx.new_path()
        ctx.move_to(cx - rx * 1.05, cy - ry * 0.2)
        ctx.curve_to(cx - rx * 1.25, cy + ry * 0.9, cx - rx * 0.9, cy + ry * 1.35, cx - rx * 0.4, cy + ry * 1.2)
        ctx.line_to(cx + rx * 0.4, cy + ry * 1.2)
        ctx.curve_to(cx + rx * 0.9, cy + ry * 1.35, cx + rx * 1.25, cy + ry * 0.9, cx + rx * 1.05, cy - ry * 0.2)
        ctx.close_path()
        fs(ctx, st['hair'], lw)
    elif hs == 'bun':
        ell(ctx, cx - rx * 0.2, cy - ry * 1.08, rx * 0.42, ry * 0.36)
        fs(ctx, st['hair'], lw)
    elif hs == 'ponytail':
        hair = st['hair']
        dark = mix(hair, (0, 0, 0, 1), 0.25)
        # Pferdeschwanz hinten am Hinterkopf, schwingt leicht
        sw = st.get('pony_swing', 0.0)
        ctx.save()
        ctx.translate(cx - rx * 0.78, cy - ry * 0.55)
        ctx.rotate(0.35 + sw)
        ctx.new_path()
        ctx.move_to(-rx * 0.16, 0)
        ctx.curve_to(-rx * 0.5, ry * 0.4, -rx * 0.42, ry * 1.0, -rx * 0.12, ry * 1.25)
        ctx.curve_to(rx * 0.05, ry * 1.0, rx * 0.22, ry * 0.5, rx * 0.16, 0)
        ctx.close_path()
        fs(ctx, hair, lw)
        for k in range(2):
            ctx.move_to(-rx * 0.05 + k * rx * 0.08, ry * 0.1)
            ctx.curve_to(-rx * 0.25 + k * rx * 0.1, ry * 0.5, -rx * 0.2 + k * rx * 0.1, ry * 0.9,
                         -rx * 0.1 + k * rx * 0.05, ry * 1.1)
            src(ctx, dark)
            ctx.set_line_width(lw * 0.45)
            ctx.stroke()
        rrect(ctx, -rx * 0.2, -ry * 0.06, rx * 0.4, ry * 0.12, 6)
        fs(ctx, st.get('tie', C('#e36fa5')), lw * 0.7)
        ctx.restore()
    elif hs == 'oma_bun':
        hair = st['hair']
        dark = mix(hair, (0, 0, 0, 1), 0.25)
        bx, by = cx - rx * 0.12, cy - ry * 1.1
        ell(ctx, bx, by, rx * 0.4, ry * 0.34)
        fs(ctx, hair, lw)
        for k in range(3):
            ctx.new_path()
            ctx.arc(bx, by, rx * (0.12 + 0.09 * k), math.radians(160 + 40 * k), math.radians(380 + 40 * k))
            src(ctx, dark)
            ctx.set_line_width(lw * 0.5)
            ctx.stroke()
    elif hs == 'perm':
        # Oma-Dauerwelle: Lockenwolke rund um den Oberkopf bis zu den Ohren
        hair = st['hair']
        pts = []
        for i in range(13):
            a = math.radians(160 + i * 18.3)
            pts.append((cx + math.cos(a) * rx * 1.02, cy - ry * 0.18 + math.sin(a) * ry * 1.08))
        for (x, y) in pts:
            ell(ctx, x, y, rx * 0.34, ry * 0.32)
            fs(ctx, hair, lw * 0.8)
        for (x, y) in pts:
            ell(ctx, x, y, rx * 0.34 - lw, ry * 0.32 - lw)
            src(ctx, hair)
            ctx.fill()
        ell(ctx, cx, cy - ry * 0.35, rx * 1.05, ry * 0.95)
        src(ctx, hair)
        ctx.fill()


def draw_hair_front(ctx, st, cx, cy, rx, ry, lw):
    hs = st.get('hair_style')
    hair = st['hair']
    if hs == 'kevin':
        pts = []
        n = 15
        for i in range(n + 1):
            a = math.radians(196 + (344 - 196) * i / n)
            rr = 1.16 if i % 2 == 0 else 0.96
            if i == 7:
                rr = 1.32
            pts.append((cx + math.cos(a) * rx * rr, cy - ry * 0.08 + math.sin(a) * ry * rr))
        ctx.new_path()
        ctx.move_to(cx - rx * 1.0, cy - ry * 0.05)
        for p in pts:
            ctx.line_to(*p)
        ctx.line_to(cx + rx * 1.0, cy - ry * 0.05)
        # fringe across forehead
        ctx.curve_to(cx + rx * 0.7, cy - ry * 0.55, cx + rx * 0.3, cy - ry * 0.35, cx + rx * 0.12, cy - ry * 0.52)
        ctx.curve_to(cx - rx * 0.1, cy - ry * 0.32, cx - rx * 0.5, cy - ry * 0.5, cx - rx * 0.62, cy - ry * 0.36)
        ctx.curve_to(cx - rx * 0.86, cy - ry * 0.4, cx - rx * 0.96, cy - ry * 0.2, cx - rx * 1.0, cy - ry * 0.05)
        ctx.close_path()
        fs(ctx, hair, lw)
        # shine
        ctx.new_path()
        ctx.move_to(cx - rx * 0.4, cy - ry * 0.86)
        ctx.curve_to(cx - rx * 0.1, cy - ry * 0.98, cx + rx * 0.2, cy - ry * 0.98, cx + rx * 0.4, cy - ry * 0.86)
        src(ctx, mix(hair, (1, 1, 1, 1), 0.25))
        ctx.set_line_width(8)
        ctx.stroke()
        # cowlick
        ctx.new_path()
        ctx.move_to(cx + rx * 0.02, cy - ry * 1.2)
        ctx.curve_to(cx + rx * 0.1, cy - ry * 1.55, cx + rx * 0.5, cy - ry * 1.45, cx + rx * 0.32, cy - ry * 1.28)
        src(ctx, OUT)
        ctx.set_line_width(lw + 4)
        ctx.stroke_preserve()
        src(ctx, hair)
        ctx.set_line_width(4)
        ctx.stroke()
    elif hs == 'kevin_natural':
        # natural short haircut: soft rounded volume, gentle waves, fringe swept to one side
        ctx.new_path()
        ctx.move_to(cx - rx * 1.02, cy + ry * 0.08)                      # left sideburn
        n = 10
        for i in range(n + 1):
            a = math.radians(188 + (352 - 188) * i / n)
            rr = 1.12 + 0.05 * math.sin(i * 1.9) + (0.06 if 3 <= i <= 6 else 0.0)
            x, y = cx + math.cos(a) * rx * rr, cy - ry * 0.05 + math.sin(a) * ry * rr
            if i == 0:
                ctx.line_to(x, y)
            else:
                pa = math.radians(188 + (352 - 188) * (i - 0.5) / n)
                pr = rr + 0.06
                ctx.curve_to(px, py, cx + math.cos(pa) * rx * pr, cy - ry * 0.05 + math.sin(pa) * ry * pr, x, y)
            px, py = x, y
        ctx.line_to(cx + rx * 1.02, cy + ry * 0.08)                      # right sideburn
        ctx.curve_to(cx + rx * 0.95, cy - ry * 0.3, cx + rx * 0.85, cy - ry * 0.5, cx + rx * 0.62, cy - ry * 0.56)
        # fringe: three soft locks swept to the left
        ctx.curve_to(cx + rx * 0.4, cy - ry * 0.5, cx + rx * 0.2, cy - ry * 0.42, cx + rx * 0.02, cy - ry * 0.3)
        ctx.curve_to(cx - rx * 0.1, cy - ry * 0.45, cx - rx * 0.28, cy - ry * 0.48, cx - rx * 0.42, cy - ry * 0.36)
        ctx.curve_to(cx - rx * 0.56, cy - ry * 0.48, cx - rx * 0.78, cy - ry * 0.42, cx - rx * 0.9, cy - ry * 0.18)
        ctx.curve_to(cx - rx * 0.96, cy - ry * 0.05, cx - rx * 1.0, cy + ry * 0.04, cx - rx * 1.02, cy + ry * 0.08)
        ctx.close_path()
        fs(ctx, hair, lw)
        # strand lines following the sweep
        dk = mix(hair, (0, 0, 0, 1), 0.35)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k, (x0, y0, x1, y1) in enumerate(((0.55, -1.0, 0.05, -0.42), (0.2, -1.12, -0.36, -0.46),
                                             (-0.2, -1.05, -0.78, -0.3))):
            ctx.move_to(cx + rx * x0, cy + ry * y0)
            ctx.curve_to(cx + rx * (x0 - 0.15), cy + ry * (y0 + 0.25), cx + rx * (x1 + 0.2), cy + ry * (y1 - 0.2),
                         cx + rx * x1, cy + ry * y1)
        src(ctx, dk)
        ctx.set_line_width(4)
        ctx.stroke()
        # soft shine
        ctx.new_path()
        ctx.move_to(cx - rx * 0.35, cy - ry * 0.98)
        ctx.curve_to(cx - rx * 0.05, cy - ry * 1.1, cx + rx * 0.25, cy - ry * 1.08, cx + rx * 0.45, cy - ry * 0.95)
        src(ctx, mix(hair, (1, 1, 1, 1), 0.28))
        ctx.set_line_width(8)
        ctx.stroke()
    elif hs == 'opa':
        # bald shine
        ctx.new_path()
        ctx.arc(cx - rx * 0.25, cy - ry * 0.62, rx * 0.22, math.radians(200), math.radians(300))
        src(ctx, (1, 1, 1, 0.65))
        ctx.set_line_width(9)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
        # white tufts
        for sx in (-1, 1):
            for k, (ox, oy, r) in enumerate(((1.0, -0.2, 0.26), (1.08, 0.05, 0.24), (0.98, 0.28, 0.2))):
                ell(ctx, cx + sx * rx * ox, cy + ry * oy, rx * r, ry * r)
                fs(ctx, hair, lw * 0.8)
    elif hs == 'gent':
        # silver, neatly combed side parting with volume swept to one side; grey temples
        ctx.new_path()
        ctx.move_to(cx - rx * 1.03, cy + ry * 0.12)
        ctx.curve_to(cx - rx * 1.12, cy - ry * 0.9, cx - rx * 0.6, cy - ry * 1.28, cx + rx * 0.05, cy - ry * 1.22)
        ctx.curve_to(cx + rx * 0.75, cy - ry * 1.2, cx + rx * 1.15, cy - ry * 0.85, cx + rx * 1.03, cy + ry * 0.12)
        ctx.line_to(cx + rx * 0.92, cy + ry * 0.1)
        ctx.curve_to(cx + rx * 0.9, cy - ry * 0.35, cx + rx * 0.7, cy - ry * 0.62, cx + rx * 0.3, cy - ry * 0.7)
        ctx.curve_to(cx - rx * 0.05, cy - ry * 0.74, cx - rx * 0.3, cy - ry * 0.62, cx - rx * 0.38, cy - ry * 0.78)
        ctx.curve_to(cx - rx * 0.6, cy - ry * 0.6, cx - rx * 0.85, cy - ry * 0.4, cx - rx * 0.92, cy + ry * 0.1)
        ctx.close_path()
        fs(ctx, hair, lw)
        # parting line and combed strands
        dk = mix(hair, (0, 0, 0, 1), 0.3)
        ctx.new_path()
        ctx.move_to(cx - rx * 0.38, cy - ry * 0.8)
        ctx.curve_to(cx - rx * 0.42, cy - ry * 1.0, cx - rx * 0.35, cy - ry * 1.12, cx - rx * 0.25, cy - ry * 1.2)
        src(ctx, dk)
        ctx.set_line_width(4)
        ctx.stroke()
        for k in range(4):
            o = k * 0.17
            ctx.move_to(cx - rx * (0.22 - o), cy - ry * (1.12 - o * 0.25))
            ctx.curve_to(cx + rx * (0.15 + o), cy - ry * (1.12 - o * 0.2), cx + rx * (0.5 + o * 0.6),
                         cy - ry * (0.95 - o * 0.4), cx + rx * (0.65 + o * 0.35), cy - ry * (0.62 - o * 0.6))
        src(ctx, mix(hair, (0, 0, 0, 1), 0.18))
        ctx.set_line_width(3)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(cx - rx * 0.1, cy - ry * 1.08)
        ctx.curve_to(cx + rx * 0.2, cy - ry * 1.15, cx + rx * 0.45, cy - ry * 1.05, cx + rx * 0.6, cy - ry * 0.9)
        src(ctx, (1, 1, 1, 0.55))
        ctx.set_line_width(7)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    elif hs in ('short', 'cap', 'curly'):
        if hs == 'curly':
            for i in range(9):
                a = math.radians(190 + i * 20)
                ell(ctx, cx + math.cos(a) * rx * 0.92, cy - ry * 0.05 + math.sin(a) * ry * 0.95, rx * 0.3, ry * 0.3)
                fs(ctx, hair, lw * 0.8)
        else:
            ctx.new_path()
            ctx.move_to(cx - rx * 1.02, cy)
            ctx.curve_to(cx - rx * 1.1, cy - ry * 1.35, cx + rx * 1.1, cy - ry * 1.35, cx + rx * 1.02, cy)
            ctx.curve_to(cx + rx * 0.7, cy - ry * 0.55, cx - rx * 0.5, cy - ry * 0.6, cx - rx * 1.02, cy)
            ctx.close_path()
            fs(ctx, hair, lw)
        if hs == 'cap':
            ctx.new_path()
            ctx.move_to(cx - rx * 1.02, cy - ry * 0.35)
            ctx.curve_to(cx - rx * 1.0, cy - ry * 1.3, cx + rx * 1.0, cy - ry * 1.3, cx + rx * 1.02, cy - ry * 0.35)
            ctx.close_path()
            fs(ctx, st.get('cap', C('#dd3333')), lw)
            ctx.new_path()
            ctx.move_to(cx + rx * 0.3, cy - ry * 0.38)
            ctx.curve_to(cx + rx * 1.2, cy - ry * 0.5, cx + rx * 1.6, cy - ry * 0.3, cx + rx * 1.5, cy - ry * 0.25)
            ctx.line_to(cx + rx * 0.3, cy - ry * 0.3)
            ctx.close_path()
            fs(ctx, st.get('cap', C('#dd3333')), lw)
    elif hs in ('ponytail', 'bob'):
        dark = mix(hair, (0, 0, 0, 1), 0.25)
        # glatt zurückgekämmt, Seitenscheitel mit Pony-Strähne über der Stirn, Ohren frei
        ctx.new_path()
        ctx.move_to(cx - rx * 1.03, cy - ry * 0.05)
        ctx.curve_to(cx - rx * 1.12, cy - ry * 1.38, cx + rx * 1.12, cy - ry * 1.38, cx + rx * 1.03, cy - ry * 0.05)
        ctx.curve_to(cx + rx * 0.95, cy - ry * 0.35, cx + rx * 0.8, cy - ry * 0.5, cx + rx * 0.55, cy - ry * 0.55)
        # Pony fällt schräg von rechts nach links
        ctx.curve_to(cx + rx * 0.2, cy - ry * 0.45, cx - rx * 0.2, cy - ry * 0.3, cx - rx * 0.55, cy - ry * 0.28)
        ctx.curve_to(cx - rx * 0.8, cy - ry * 0.3, cx - rx * 0.95, cy - ry * 0.2, cx - rx * 1.03, cy - ry * 0.05)
        ctx.close_path()
        fs(ctx, hair, lw)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(4):
            f = k / 3
            ctx.move_to(cx + rx * (0.35 - 0.1 * f), cy - ry * 1.0)
            ctx.curve_to(cx + rx * (0.1 - 0.3 * f), cy - ry * (0.85 - 0.1 * f), cx - rx * (0.2 + 0.4 * f),
                         cy - ry * (0.6 - 0.1 * f), cx - rx * (0.45 + 0.4 * f), cy - ry * (0.38 - 0.25 * f))
            src(ctx, dark)
            ctx.set_line_width(lw * 0.45)
            ctx.stroke()
        ctx.move_to(cx + rx * 0.1, cy - ry * 1.08)
        ctx.curve_to(cx + rx * 0.4, cy - ry * 1.1, cx + rx * 0.65, cy - ry * 0.98, cx + rx * 0.8, cy - ry * 0.8)
        src(ctx, (1, 1, 1, 0.45))
        ctx.set_line_width(lw * 1.2)
        ctx.stroke()
        if hs == 'bob':
            dark = mix(hair, (0, 0, 0, 1), 0.25)
            # zwei offene Seitensträhnen bis knapp über die Schultern, nach außen geschwungen
            for sx in (-1, 1):
                ctx.new_path()
                ctx.move_to(cx + sx * rx * 0.55, cy - ry * 0.85)
                ctx.curve_to(cx + sx * rx * 1.4, cy - ry * 0.7, cx + sx * rx * 1.32, cy + ry * 0.5,
                             cx + sx * rx * 1.45, cy + ry * 1.08)
                ctx.curve_to(cx + sx * rx * 1.15, cy + ry * 1.2, cx + sx * rx * 0.88, cy + ry * 1.05,
                             cx + sx * rx * 0.86, cy + ry * 0.6)
                ctx.curve_to(cx + sx * rx * 0.84, cy + ry * 0.1, cx + sx * rx * 0.86, cy - ry * 0.3,
                             cx + sx * rx * 0.55, cy - ry * 0.85)
                ctx.close_path()
                fs(ctx, hair, lw)
                ctx.move_to(cx + sx * rx * 1.0, cy - ry * 0.3)
                ctx.curve_to(cx + sx * rx * 1.1, cy + ry * 0.2, cx + sx * rx * 1.05, cy + ry * 0.6,
                             cx + sx * rx * 1.15, cy + ry * 0.95)
                src(ctx, dark)
                ctx.set_line_width(lw * 0.45)
                ctx.stroke()
    elif hs == 'oma_bun':
        dark = mix(hair, (0, 0, 0, 1), 0.25)
        # Haarmasse: oben voll, an den Seiten wellig bis über die Ohren, Scheitel leicht seitlich
        ctx.new_path()
        ctx.move_to(cx - rx * 1.08, cy + ry * 0.22)
        ctx.curve_to(cx - rx * 1.22, cy - ry * 1.4, cx + rx * 1.22, cy - ry * 1.4, cx + rx * 1.08, cy + ry * 0.22)
        # rechte Seite: Wellen nach oben zum Ansatz
        ctx.curve_to(cx + rx * 0.98, cy + ry * 0.02, cx + rx * 1.0, cy - ry * 0.12, cx + rx * 0.9, cy - ry * 0.22)
        ctx.curve_to(cx + rx * 0.8, cy - ry * 0.3, cx + rx * 0.86, cy - ry * 0.42, cx + rx * 0.7, cy - ry * 0.5)
        # Stirn-Haaransatz mit sanften Wellen
        ctx.curve_to(cx + rx * 0.45, cy - ry * 0.62, cx + rx * 0.3, cy - ry * 0.5, cx + rx * 0.1, cy - ry * 0.6)
        ctx.curve_to(cx - rx * 0.1, cy - ry * 0.7, cx - rx * 0.35, cy - ry * 0.55, cx - rx * 0.6, cy - ry * 0.5)
        ctx.curve_to(cx - rx * 0.86, cy - ry * 0.42, cx - rx * 0.8, cy - ry * 0.3, cx - rx * 0.9, cy - ry * 0.22)
        ctx.curve_to(cx - rx * 1.0, cy - ry * 0.12, cx - rx * 0.98, cy + ry * 0.02, cx - rx * 1.08, cy + ry * 0.22)
        ctx.close_path()
        fs(ctx, hair, lw)
        # Strähnen vom Scheitel nach hinten/zur Seite
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        px = cx + rx * 0.15
        for k in range(-4, 5):
            if k == 0:
                continue
            sx = 1 if k > 0 else -1
            f = abs(k) / 4
            ctx.move_to(px + sx * rx * 0.05, cy - ry * (1.02 - 0.05 * f))
            ctx.curve_to(px + sx * rx * (0.3 + 0.4 * f), cy - ry * (1.05 - 0.15 * f),
                         px + sx * rx * (0.55 + 0.35 * f), cy - ry * (0.8 - 0.3 * f),
                         cx + sx * rx * (0.55 + 0.45 * f), cy - ry * (0.5 - 0.6 * f))
            src(ctx, dark)
            ctx.set_line_width(lw * (0.5 if abs(k) % 2 else 0.35))
            ctx.stroke()
        # Glanzlicht
        ctx.move_to(cx - rx * 0.55, cy - ry * 0.92)
        ctx.curve_to(cx - rx * 0.35, cy - ry * 1.08, cx - rx * 0.1, cy - ry * 1.12, cx + rx * 0.05, cy - ry * 1.1)
        src(ctx, (1, 1, 1, 0.75))
        ctx.set_line_width(lw * 1.2)
        ctx.stroke()
    elif hs == 'perm':
        # Lockenpony über der Stirn
        dark = mix(hair, (0, 0, 0, 1), 0.18)
        for row, (rad, n, a0, a1, r) in enumerate(((0.98, 7, 205, 335, 0.27), (0.74, 5, 218, 322, 0.24))):
            for i in range(n):
                a = math.radians(a0 + (a1 - a0) * i / (n - 1))
                x = cx + math.cos(a) * rx * rad * 1.05
                y = cy - ry * 0.12 + math.sin(a) * ry * rad
                ell(ctx, x, y, rx * r, ry * r * 0.95)
                fs(ctx, hair, lw * 0.8)
                ctx.new_path()
                ctx.arc(x, y, rx * r * 0.45, math.radians(200), math.radians(360))
                src(ctx, dark)
                ctx.set_line_width(lw * 0.5)
                ctx.stroke()
    elif hs in ('long', 'bun'):
        ctx.new_path()
        ctx.move_to(cx - rx * 1.05, cy + ry * 0.1)
        ctx.curve_to(cx - rx * 1.15, cy - ry * 1.38, cx + rx * 1.15, cy - ry * 1.38, cx + rx * 1.05, cy + ry * 0.1)
        ctx.curve_to(cx + rx * 0.9, cy - ry * 0.6, cx + rx * 0.2, cy - ry * 0.7, cx - rx * 0.2, cy - ry * 0.45)
        ctx.curve_to(cx - rx * 0.6, cy - ry * 0.6, cx - rx * 0.95, cy - ry * 0.4, cx - rx * 1.05, cy + ry * 0.1)
        ctx.close_path()
        fs(ctx, hair, lw)


def draw_head(ctx, st, cx, cy, expr, mouth, look, blink, sweat, turn, lw, mouth_item, brow_extra):
    rx, ry = st['head_rx'], st['head_ry']
    skin = st['skin']
    det = st.get('detail', 1)
    eyes_kind, brows, mshape = _expr_defaults(expr)

    # neck
    rrect(ctx, cx - rx * 0.28, cy + ry * 0.55, rx * 0.56, ry * 0.5, 12)
    fs(ctx, mix(skin, (0, 0, 0, 1), 0.12), lw)

    draw_hair_back(ctx, st, cx, cy, rx, ry, lw)
    # ears
    for sx in (-1, 1):
        ell(ctx, cx + sx * rx * 0.97, cy + ry * 0.08, rx * 0.17, ry * 0.2)
        fs(ctx, skin, lw)
    # skull
    ctx.new_path()
    ctx.move_to(cx - rx, cy)
    ctx.curve_to(cx - rx, cy - ry * 1.32, cx + rx, cy - ry * 1.32, cx + rx, cy)
    ctx.curve_to(cx + rx, cy + ry * 0.78, cx + rx * 0.45, cy + ry * 1.02, cx, cy + ry * 1.02)
    ctx.curve_to(cx - rx * 0.45, cy + ry * 1.02, cx - rx, cy + ry * 0.78, cx - rx, cy)
    ctx.close_path()
    path = ctx.copy_path()
    fs(ctx, skin, lw)
    pass  # Kino: kein Gesichtsschatten
    # cheek shading
    ell(ctx, cx - rx * 0.62, cy + ry * 0.4, rx * 0.2, ry * 0.12)
    src(ctx, (0.95, 0.45, 0.4, 0.22))
    ctx.fill()
    ell(ctx, cx + rx * 0.72, cy + ry * 0.4, rx * 0.18, ry * 0.12)
    ctx.fill()
    if st.get('wrinkles'):
        wc = mix(skin, (0.35, 0.15, 0.1, 1), 0.45)
        src(ctx, wc)
        ctx.set_line_width(lw * 0.55)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        fo_ = 14 + turn * 30
        if st.get('wrinkles', 0) >= 2:
            # Stirnfalten
            for k in range(3):
                yy = cy - ry * (0.3 + 0.08 * k)
                w = rx * (0.32 - 0.05 * k)
                ctx.move_to(cx + fo_ - w, yy + 3)
                ctx.curve_to(cx + fo_ - w * 0.4, yy - 6, cx + fo_ + w * 0.4, yy + 6, cx + fo_ + w, yy - 3)
                ctx.stroke()
            # Tränensäcke
            es_ = st.get('eye_scale', 1.0)
            for sx in (-0.38, 0.36):
                exx = cx + fo_ + sx * rx
                ctx.new_path()
                ctx.arc(exx, cy - ry * 0.05, 33 * es_ * ry / 114 + 9, math.radians(30), math.radians(150))
                ctx.stroke()
            # Mundwinkel-/Kinnfalten
            for sx in (-1, 1):
                mx = cx + fo_ + sx * rx * 0.3
                ctx.move_to(mx, cy + ry * 0.72)
                ctx.line_to(mx + sx * rx * 0.04, cy + ry * 0.86)
                ctx.stroke()
            # Halsfalten
            for k in range(2):
                yy = cy + ry * (1.08 + 0.1 * k)
                ctx.move_to(cx - rx * 0.18, yy)
                ctx.curve_to(cx - rx * 0.05, yy + 6, cx + rx * 0.05, yy + 6, cx + rx * 0.18, yy)
                ctx.stroke()
        # Lachfalten neben dem Mund
        for sx in (-1, 1):
            mx = cx + fo_ + sx * rx * 0.42
            ctx.move_to(mx + sx * rx * 0.02, cy + ry * 0.28)
            ctx.curve_to(mx + sx * rx * 0.12, cy + ry * 0.45, mx + sx * rx * 0.08, cy + ry * 0.6, mx, cy + ry * 0.68)
            ctx.stroke()
            # Krähenfüße
            ex0 = cx + fo_ + sx * rx * 0.72
            for k in (-1, 0, 1):
                ctx.move_to(ex0, cy - ry * 0.05 + k * ry * 0.07)
                ctx.line_to(ex0 + sx * rx * 0.12, cy - ry * 0.05 + k * ry * 0.11)
                ctx.stroke()
    if st.get('pearls'):
        for k in range(11):
            u = -1 + k / 5
            px = cx + u * rx * 0.5
            py = cy + ry * 1.22 + (1 - u * u) * ry * 0.2
            ell(ctx, px, py, rx * 0.075, rx * 0.075)
            fs(ctx, C('#fbf8f0'), lw * 0.5)

    if st.get('stubble'):
        ctx.new_path()
        ctx.move_to(cx - rx * 0.86, cy + ry * 0.35)
        ctx.curve_to(cx - rx * 0.6, cy + ry * 1.0, cx + rx * 0.6, cy + ry * 1.0, cx + rx * 0.86, cy + ry * 0.35)
        ctx.curve_to(cx + rx * 0.4, cy + ry * 0.62, cx - rx * 0.4, cy + ry * 0.62, cx - rx * 0.86, cy + ry * 0.35)
        src(ctx, (0.3, 0.2, 0.15, 0.09))
        ctx.fill()

    draw_hair_front(ctx, st, cx, cy, rx, ry, lw)

    fo = 14 + turn * 30  # feature offset towards facing direction
    es = st.get('eye_scale', 1.0)
    ey = cy - ry * 0.05
    ex = [cx + fo - rx * 0.38, cx + fo + rx * 0.36]

    # eyes
    for i, ex_ in enumerate(ex):
        erx, ery = 27 * es * rx / 104, 33 * es * ry / 114
        kind = eyes_kind
        if kind == 'wink':
            kind = 'closed' if i == 1 else 'half'
        if blink > 0.5 and kind in ('open', 'wide', 'half', 'smug'):
            kind = 'closed'
        if kind in ('open', 'wide', 'smug', 'half'):
            k = 1.25 if kind == 'wide' else 1.0
            ell(ctx, ex_, ey, erx * (1.08 if kind == 'wide' else 1.0), ery * k)
            fs(ctx, C('#ffffff'), lw * 0.8)
            pr = (9 if kind == 'wide' else 12.5) * es * rx / 104
            px = ex_ + look[0] * erx * 0.45
            py = ey + look[1] * ery * 0.4
            ctx.save()
            ell(ctx, ex_, ey, erx * 1.08, ery * k)
            ctx.clip()
            ell(ctx, px, py, pr * 1.6, pr * 1.6)
            src(ctx, C('#5a3a22') if not st.get('glasses') else C('#3a5a7a'))
            ctx.fill()
            ell(ctx, px, py, pr, pr)
            src(ctx, C('#140d0a'))
            ctx.fill()
            ell(ctx, px + pr * 0.5, py - pr * 0.55, pr * 0.45, pr * 0.45)
            src(ctx, C('#ffffff'))
            ctx.fill()
            if kind in ('smug', 'half'):
                cover = 0.52 if kind == 'smug' else 0.48
                ctx.rectangle(ex_ - erx * 1.3, ey - ery * 1.4, erx * 2.6, ery * (0.4 + 2 * cover))
                src(ctx, mix(skin, (0, 0, 0, 1), 0.06))
                ctx.fill()
            ctx.restore()
            if kind in ('smug', 'half'):
                cover = 0.52 if kind == 'smug' else 0.48
                ly = ey - ery + ery * 2 * cover
                ctx.move_to(ex_ - erx * 1.05, ly + 2)
                ctx.curve_to(ex_ - erx * 0.4, ly - 4, ex_ + erx * 0.4, ly - 4, ex_ + erx * 1.05, ly + 2)
                src(ctx, OUT)
                ctx.set_line_width(lw)
                ctx.stroke()
            # re-stroke outline
            ell(ctx, ex_, ey, erx * (1.08 if kind == 'wide' else 1.0), ery * k)
            src(ctx, OUT)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
            if st.get('lashes') and kind not in ('smug', 'half'):
                sgn = -1 if i == 0 else 1
                for q in range(3):
                    a = math.radians(-60 - q * 22) if sgn > 0 else math.radians(-120 + q * 22)
                    x0 = ex_ + math.cos(a) * erx * 1.0
                    y0 = ey + math.sin(a) * ery * k
                    ctx.move_to(x0, y0)
                    ctx.line_to(x0 + math.cos(a) * 14, y0 + math.sin(a) * 14)
                ctx.set_line_width(lw * 0.7)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.stroke()
        elif kind == 'closed':
            ctx.new_path()
            ctx.move_to(ex_ - erx, ey + 4)
            ctx.curve_to(ex_ - erx * 0.5, ey - ery * 0.8, ex_ + erx * 0.5, ey - ery * 0.8, ex_ + erx, ey + 4)
            src(ctx, OUT)
            ctx.set_line_width(lw * 1.1)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
        elif kind == 'squeeze':
            sgn = 1 if i == 0 else -1
            ctx.new_path()
            ctx.move_to(ex_ - erx * sgn, ey - ery * 0.5)
            ctx.line_to(ex_ + erx * 0.8 * sgn, ey)
            ctx.line_to(ex_ - erx * sgn, ey + ery * 0.5)
            src(ctx, OUT)
            ctx.set_line_width(lw * 1.1)
            ctx.stroke()

    if st.get('glasses'):
        for ex_ in ex:
            ell(ctx, ex_, ey, 38 * es, 38 * es)
            src(ctx, (0.8, 0.9, 1.0, 0.18))
            ctx.fill_preserve()
            src(ctx, st.get('glasses_col', C('#3b2a1a')))
            ctx.set_line_width(st.get('glasses_lw', 6))
            ctx.stroke()
            ctx.move_to(ex_ - 18 * es, ey - 20 * es)
            ctx.line_to(ex_ - 4 * es, ey - 30 * es)
            src(ctx, (1, 1, 1, 0.7))
            ctx.set_line_width(4)
            ctx.stroke()
        ctx.move_to(ex[0] + 38 * es, ey - 4)
        ctx.curve_to(ex[0] + 46 * es, ey - 14, ex[1] - 46 * es, ey - 14, ex[1] - 38 * es, ey - 4)
        src(ctx, st.get('glasses_col', C('#3b2a1a')))
        if st.get('glasses_chain'):
            # Brillenkette
            for ex_, sx in ((ex[0], -1), (ex[1], 1)):
                ctx.move_to(ex_ + sx * 38 * es, ey)
                ctx.curve_to(ex_ + sx * 70 * es, ey + ry * 0.5, ex_ + sx * 60 * es, ey + ry * 1.0,
                             ex_ + sx * 40 * es, ey + ry * 1.15)
                ctx.save()
                ctx.set_dash([4, 7])
                ctx.set_line_width(4)
                ctx.stroke()
                ctx.restore()
        ctx.set_line_width(5)
        ctx.stroke()

    # brows
    bl, br, braise = brows
    braise += brow_extra
    for i, ex_ in enumerate(ex):
        ang = bl if i == 0 else br
        sgn = 1 if i == 0 else -1  # inner end is toward the centre
        by = ey - 33 * es * ry / 114 - 16 - braise
        L = 28 * rx / 104
        ix, ox = ex_ + sgn * L * 0.9, ex_ - sgn * L
        iy = by + ang * 0.7
        oy = by - ang * 0.25
        if st.get('mustache') and not st.get('normal_brows'):  # bushy old-man brows
            # big fluffy brows sticking out sideways
            for k in range(4):
                t = k / 3
                bx = ix - sgn * (t * 62)
                byy = iy - 14 - t * 16 + ang * 0.3 * (1 - t)
                ell(ctx, bx, byy, 20 + 4 * t, 13 + 2 * t, -sgn * 0.35)
                fs(ctx, C('#f7f5f0'), 3)
        else:
            ctx.move_to(ox, oy)
            ctx.curve_to(ox + (ix - ox) * 0.4, oy - 8, ox + (ix - ox) * 0.7, iy - 6, ix, iy)
            src(ctx, st['hair'] if st.get('hair_style') not in ('opa',) else C('#ddd'))
            ctx.set_line_width(13 if det >= 2 else 9)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke_preserve()
            src(ctx, OUT)
            ctx.set_line_width(2)
            ctx.stroke()

    # nose
    nx = cx + fo + rx * 0.02
    ny = cy + ry * 0.28
    if st.get('mustache'):
        ell(ctx, nx, ny - 4, rx * 0.24, ry * 0.2)
        fs(ctx, C('#f09a86'), lw)
    else:
        ctx.new_path()
        ctx.move_to(nx - 4, ny - ry * 0.22)
        ctx.curve_to(nx + 22 * rx / 104, ny - 4, nx + 18 * rx / 104, ny + 10, nx - 6, ny + 8)
        src(ctx, mix(skin, (0.6, 0.25, 0.15, 1), 0.35))
        ctx.set_line_width(lw * 0.85)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    # mouth
    mw, smile, base = mshape
    mw *= rx / 104
    op = max(base, mouth) if expr not in ('smug', 'calm', 'smirk', 'bored', 'neutral', 'sip') else mouth
    mx = cx + fo + rx * 0.02
    my = cy + ry * 0.62
    if st.get('mustache'):
        my += 8
    oh = op * 62 * ry / 114
    if oh < 4:
        ctx.new_path()
        ctx.move_to(mx - mw / 2, my - smile * 0.3)
        ctx.curve_to(mx - mw / 4, my + smile * 0.7, mx + mw / 4, my + smile * 0.7, mx + mw / 2, my - smile * 0.5)
        src(ctx, OUT)
        ctx.set_line_width(lw)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    else:
        ctx.new_path()
        ctx.move_to(mx - mw / 2, my - smile * 0.25)
        ctx.curve_to(mx - mw / 3, my - 6 - smile * 0.1, mx + mw / 3, my - 6 - smile * 0.1, mx + mw / 2, my - smile * 0.35)
        ctx.curve_to(mx + mw / 2.2, my + oh, mx - mw / 2.2, my + oh, mx - mw / 2, my - smile * 0.25)
        ctx.close_path()
        path = ctx.copy_path()
        src(ctx, C('#5c1717'))
        ctx.fill()
        ctx.save()
        ctx.append_path(path)
        ctx.clip()
        ell(ctx, mx + 4, my + oh * 0.85, mw * 0.32, oh * 0.4)
        src(ctx, C('#e56a6a'))
        ctx.fill()
        ctx.rectangle(mx - mw / 2, my - 30, mw, 30 + min(12, oh * 0.28))
        src(ctx, C('#ffffff'))
        ctx.fill()
        ctx.restore()
        ctx.append_path(path)
        src(ctx, OUT)
        ctx.set_line_width(lw)
        ctx.stroke()
    if mouth_item is not None:
        ctx.save()
        ctx.translate(mx, my)
        mouth_item(ctx)
        ctx.restore()

    if st.get('mustache'):
        lift = op * 26
        ctx.new_path()
        mx0, my0 = mx, my - 10 - lift
        ctx.move_to(mx0, my0 - 14)
        ctx.curve_to(mx0 - 40, my0 - 34, mx0 - 90, my0 - 10, mx0 - 96, my0 + 26)
        ctx.curve_to(mx0 - 70, my0 + 10, mx0 - 40, my0 + 20, mx0, my0 + 8)
        ctx.curve_to(mx0 + 40, my0 + 20, mx0 + 70, my0 + 10, mx0 + 96, my0 + 26)
        ctx.curve_to(mx0 + 90, my0 - 10, mx0 + 40, my0 - 34, mx0, my0 - 14)
        ctx.close_path()
        fs(ctx, st.get('mustache_col', C('#f8f6f1')), lw)
        for k in (-50, -25, 25, 50):
            ctx.move_to(mx0 + k, my0 - 8)
            ctx.line_to(mx0 + k * 1.15, my0 + 8)
        src(ctx, (0.6, 0.6, 0.6, 0.6))
        ctx.set_line_width(2)
        ctx.stroke()
        # wrinkles
        for sx in (-1, 1):
            ctx.move_to(cx + fo + sx * rx * 0.62, cy - ry * 0.55)
            ctx.line_to(cx + fo + sx * rx * 0.48, cy - ry * 0.52)
        src(ctx, (0.4, 0.2, 0.15, 0.5))
        ctx.set_line_width(3)
        ctx.stroke()

    if sweat > 0:
        for k, (ox, oy, sz) in enumerate(((rx * 0.95, -ry * 0.5, 1.0), (-rx * 0.9, -ry * 0.3, 0.75), (rx * 0.75, -ry * 0.85, 0.6))):
            if sweat < (k + 1) / 3.2:
                continue
            sx_, sy_ = cx + ox, cy + oy + (sweat * 30 % 30)
            r = 14 * sz
            ctx.new_path()
            ctx.move_to(sx_, sy_ - r * 2.2)
            ctx.curve_to(sx_ + r * 1.2, sy_ - r * 0.4, sx_ + r, sy_ + r, sx_, sy_ + r)
            ctx.curve_to(sx_ - r, sy_ + r, sx_ - r * 1.2, sy_ - r * 0.4, sx_, sy_ - r * 2.2)
            fs(ctx, C('#8fd3ff'), 4)


# -------------------------------------------------------------------- props
def fries(ctx, s=1.0, n_eaten=0):
    ctx.save()
    ctx.scale(s, s)
    r = random.Random(7)
    for i in range(9 - n_eaten):
        x = -30 + i * 7.5 + r.uniform(-3, 3)
        h = r.uniform(50, 80)
        a = r.uniform(-0.25, 0.25)
        ctx.save()
        ctx.translate(x, -30)
        ctx.rotate(a)
        rrect(ctx, -6, -h, 12, h + 10, 3)
        fs(ctx, C('#ffd54a'), 3)
        ctx.restore()
    ctx.new_path()
    ctx.move_to(-46, -40)
    ctx.line_to(46, -40)
    ctx.line_to(24, 50)
    ctx.line_to(-24, 50)
    ctx.close_path()
    fs(ctx, C('#e23b2e'), 5)
    ell(ctx, 0, 0, 16, 16)
    src(ctx, C('#ffffff'))
    ctx.fill()
    ctx.restore()


def upright(fn):
    """Mark a hold-callback so the held prop stays vertical instead of following the forearm."""
    fn.upright = True
    return fn


def coffee(ctx, s=1.0, steam=0.0, frozen_steam=False):
    ctx.save()
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-34, -60)
    ctx.line_to(34, -60)
    ctx.line_to(26, 50)
    ctx.line_to(-26, 50)
    ctx.close_path()
    fs(ctx, C('#fbfbf6'), 5)
    ctx.new_path()
    ctx.move_to(-32, -24)
    ctx.line_to(32, -24)
    ctx.line_to(29, 18)
    ctx.line_to(-29, 18)
    ctx.close_path()
    fs(ctx, C('#9b6a3f'), 4)
    rrect(ctx, -40, -76, 80, 18, 7)
    fs(ctx, C('#ffffff'), 5)
    if steam > 0 or frozen_steam:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-14, 6, 22):
            ctx.move_to(k, -84)
            ph = steam * 6 + k
            for j in range(1, 7):
                ctx.line_to(k + 9 * math.sin(ph + j * 0.9), -84 - j * 16)
            src(ctx, (1, 1, 1, 0.75))
            ctx.set_line_width(7)
            ctx.stroke()
    ctx.restore()


def sunglasses(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    for sx in (-1, 1):
        rrect(ctx, sx * 52 - 40, -22, 80, 44, 16)
        fs(ctx, C('#141414'), 5)
        ctx.move_to(sx * 52 - 26, -12)
        ctx.line_to(sx * 52 - 6, -12)
        src(ctx, (1, 1, 1, 0.5))
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.move_to(-12, -8)
    ctx.line_to(12, -8)
    src(ctx, OUT)
    ctx.set_line_width(6)
    ctx.stroke()
    ctx.restore()


def hourglass(ctx, s=1.0, sand=1.0, t=0.0, glow=0.0, running=True):
    """Golden hourglass centred at origin, height ~200*s. sand = fraction left in the top."""
    ctx.save()
    ctx.scale(s, s)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 10, 0, 0, 230)
        g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.55 * glow)
        g.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
        ctx.set_source(g)
        ctx.arc(0, 0, 230, 0, TAU)
        ctx.fill()
    H, Wb = 86, 60
    # glass
    def bulbs():
        ctx.new_path()
        ctx.move_to(-Wb, -H)
        ctx.curve_to(-Wb, -H * 0.3, -8, -14, -7, 0)
        ctx.curve_to(-8, 14, -Wb, H * 0.3, -Wb, H)
        ctx.line_to(Wb, H)
        ctx.curve_to(Wb, H * 0.3, 8, 14, 7, 0)
        ctx.curve_to(8, -14, Wb, -H * 0.3, Wb, -H)
        ctx.close_path()
    bulbs()
    src(ctx, (0.85, 0.95, 1.0, 0.35))
    ctx.fill()
    # sand
    ctx.save()
    bulbs()
    ctx.clip()
    sand_c = C('#f2c14e')
    if sand > 0.005:
        top_level = -6 - (H - 10) * (sand ** 0.8)
        ctx.rectangle(-Wb, top_level, 2 * Wb, -6 - top_level)
        src(ctx, sand_c)
        ctx.fill()
    pile = (1 - sand)
    if pile > 0.005:
        ph = (H - 6) * (pile ** 0.8)
        ctx.new_path()
        ctx.move_to(-Wb, H)
        ctx.line_to(-Wb, H - ph * 0.6)
        ctx.curve_to(-Wb * 0.4, H - ph * 0.8, -10, H - ph * 1.05, 0, H - ph * 1.08)
        ctx.curve_to(10, H - ph * 1.05, Wb * 0.4, H - ph * 0.8, Wb, H - ph * 0.6)
        ctx.line_to(Wb, H)
        ctx.close_path()
        src(ctx, sand_c)
        ctx.fill()
    if running and 0.002 < sand:
        ctx.rectangle(-2.5, -4, 5, H)
        src(ctx, sand_c)
        ctx.fill()
        for k in range(4):
            yy = ((t * 380 + k * 25) % (H - 10))
            ell(ctx, (k - 1.5) * 1.5, yy, 3, 3)
            ctx.fill()
    ctx.restore()
    bulbs()
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    # highlight
    ctx.move_to(-Wb * 0.7, -H * 0.85)
    ctx.curve_to(-Wb * 0.72, -H * 0.5, -Wb * 0.5, -H * 0.3, -Wb * 0.35, -H * 0.22)
    src(ctx, (1, 1, 1, 0.75))
    ctx.set_line_width(6)
    ctx.stroke()
    # frame posts + caps
    gold, gold_d = C('#e8b33a'), C('#a8741a')
    for sx in (-1, 1):
        rrect(ctx, sx * (Wb + 10) - 7, -H - 4, 14, 2 * H + 8, 6)
        fs(ctx, gold_d, 4)
    for sy in (-1, 1):
        rrect(ctx, -Wb - 26, sy * (H + 6) - 11, 2 * Wb + 52, 22, 10)
        fs(ctx, gold, 5)
        ctx.move_to(-Wb - 14, sy * (H + 6) - 4)
        ctx.line_to(Wb + 6, sy * (H + 6) - 4)
        src(ctx, (1, 1, 1, 0.55))
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()


# products --------------------------------------------------------------
def champagne(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-10, -120)
    ctx.line_to(10, -120)
    ctx.line_to(12, -70)
    ctx.curve_to(30, -50, 30, -40, 30, -20)
    ctx.line_to(30, 70)
    ctx.curve_to(30, 80, -30, 80, -30, 70)
    ctx.line_to(-30, -20)
    ctx.curve_to(-30, -40, -30, -50, -12, -70)
    ctx.close_path()
    fs(ctx, C('#1f5a3a'), 5)
    rrect(ctx, -13, -128, 26, 44, 6)
    fs(ctx, C('#e8b33a'), 4)
    rrect(ctx, -24, -6, 48, 44, 5)
    fs(ctx, C('#f6ecd2'), 4)
    text(ctx, 'BRUT', 0, 22, 15, C('#7a5a1a'))
    ctx.restore()


def steak(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -70, -40, 140, 80, 18)
    fs(ctx, C('#e8edf2'), 5)
    ctx.new_path()
    ctx.move_to(-56, -10)
    ctx.curve_to(-60, -40, 30, -44, 52, -20)
    ctx.curve_to(70, 10, 40, 32, -10, 30)
    ctx.curve_to(-50, 30, -54, 14, -56, -10)
    ctx.close_path()
    fs(ctx, C('#c8323a'), 4)
    ctx.move_to(-40, -6)
    ctx.curve_to(-10, -20, 20, 10, 40, -6)
    src(ctx, (1, 0.9, 0.9, 0.8))
    ctx.set_line_width(6)
    ctx.stroke()
    rrect(ctx, 20, 18, 48, 22, 4)
    fs(ctx, C('#ffd93b'), 3)
    ctx.restore()


def lobster(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    red = C('#e0442f')
    for sx in (-1, 1):
        ell(ctx, sx * 70, -60, 34, 22, sx * 0.6)
        fs(ctx, red, 5)
        ctx.move_to(sx * 30, -20)
        ctx.line_to(sx * 58, -44)
        src(ctx, OUT)
        ctx.set_line_width(14)
        ctx.stroke()
        ctx.move_to(sx * 30, -20)
        ctx.line_to(sx * 58, -44)
        src(ctx, red)
        ctx.set_line_width(8)
        ctx.stroke()
    ell(ctx, 0, 0, 34, 54)
    fs(ctx, red, 5)
    for k in range(3):
        ell(ctx, 0, 56 + k * 18, 26 - k * 5, 12)
        fs(ctx, red, 4)
    for sx in (-1, 1):
        ell(ctx, sx * 12, -36, 7, 7)
        fs(ctx, C('#ffffff'), 3)
    ctx.restore()


def tvbox(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -120, -75, 240, 150, 10)
    fs(ctx, C('#2d6fd2'), 5)
    rrect(ctx, -96, -56, 160, 96, 6)
    fs(ctx, C('#111827'), 4)
    g = cairo.LinearGradient(-96, -56, 64, 40)
    g.add_color_stop_rgba(0, 0.3, 0.8, 1, 0.9)
    g.add_color_stop_rgba(1, 0.9, 0.3, 0.9, 0.9)
    rrect(ctx, -88, -48, 144, 80, 4)
    ctx.set_source(g)
    ctx.fill()
    text(ctx, '8K', 92, 10, 34, C('#ffffff'))
    ctx.restore()


def goldbox(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -60, -40, 120, 80, 10)
    fs(ctx, C('#e8b33a'), 5)
    ctx.rectangle(-8, -40, 16, 80)
    src(ctx, C('#c0392b'))
    ctx.fill()
    ctx.rectangle(-60, -6, 120, 12)
    ctx.fill()
    ell(ctx, -14, -46, 16, 10, -0.4)
    fs(ctx, C('#c0392b'), 4)
    ell(ctx, 14, -46, 16, 10, 0.4)
    fs(ctx, C('#c0392b'), 4)
    ctx.restore()


def watermelon(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    ell(ctx, 0, 0, 70, 54)
    fs(ctx, C('#2e9a48'), 5)
    for k in (-40, -14, 12, 38):
        ctx.move_to(k, -50)
        ctx.curve_to(k + 10, -10, k - 6, 20, k + 4, 50)
    src(ctx, C('#1d6b30'))
    ctx.set_line_width(7)
    ctx.stroke()
    ctx.restore()


def cheese(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-70, 30)
    ctx.line_to(70, 30)
    ctx.line_to(60, -30)
    ctx.line_to(-70, -10)
    ctx.close_path()
    fs(ctx, C('#ffcf3f'), 5)
    for (x, y, r) in ((-30, 6, 10), (20, 0, 8), (44, 16, 6)):
        ell(ctx, x, y, r, r * 0.8)
        src(ctx, C('#e0a91f'))
        ctx.fill()
    ctx.restore()


ITEMS = [champagne, steak, lobster, tvbox, goldbox, watermelon, cheese]


def cart(ctx, x, y, s=1.0, contents=(), face=1, wheel=0.0):
    """Shopping cart. Origin at ground below the basket centre."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)
    steel, steel_d = C('#c8d0da'), C('#8b95a3')
    # contents behind front grid
    for (fn, ox, oy, sc, rot) in contents:
        ctx.save()
        ctx.translate(ox, oy)
        ctx.rotate(rot)
        fn(ctx, sc)
        ctx.restore()
    # basket
    ctx.new_path()
    ctx.move_to(-170, -330)
    ctx.line_to(190, -330)
    ctx.line_to(150, -120)
    ctx.line_to(-140, -120)
    ctx.close_path()
    src(ctx, (0.85, 0.9, 0.95, 0.18))
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    src(ctx, steel)
    ctx.set_line_width(8)
    ctx.stroke()
    ctx.set_line_width(4)
    src(ctx, steel_d)
    for k in range(1, 9):
        xt = -170 + k * 40
        xb = -140 + k * 32.2
        ctx.move_to(xt, -330)
        ctx.line_to(xb, -120)
    for k in range(1, 4):
        yy = -330 + k * 52
        fr = (yy + 330) / 210
        ctx.move_to(-170 + 30 * fr, yy)
        ctx.line_to(190 - 40 * fr, yy)
    ctx.stroke()
    # handle
    ctx.move_to(-170, -330)
    ctx.line_to(-230, -380)
    src(ctx, OUT)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    src(ctx, steel)
    ctx.set_line_width(8)
    ctx.stroke()
    rrect(ctx, -262, -398, 56, 26, 12)
    fs(ctx, C('#d6322e'), 5)
    # frame + wheels
    ctx.move_to(-130, -120)
    ctx.line_to(-120, -30)
    ctx.line_to(140, -30)
    ctx.line_to(150, -120)
    src(ctx, OUT)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    src(ctx, steel)
    ctx.set_line_width(8)
    ctx.stroke()
    for wx in (-110, 130):
        ell(ctx, wx, -14, 18, 18)
        fs(ctx, C('#2b2b2b'), 5)
        ctx.move_to(wx, -14)
        ctx.line_to(wx + 12 * math.cos(wheel), -14 + 12 * math.sin(wheel))
        src(ctx, C('#888'))
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()


def pigeon(ctx, x, y, s=1.0, flap=0.0, face=1):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)
    grey, dark = C('#9aa3ad'), C('#5f6873')
    w = math.sin(flap) * 0.9
    for sgn, col in ((-1, dark), (1, grey)):
        ctx.save()
        ctx.rotate(sgn * 0.1)
        ctx.new_path()
        ctx.move_to(-10, -6)
        ctx.curve_to(-40, -60 - 40 * w, -100, -70 - 60 * w, -120, -50 - 70 * w)
        ctx.curve_to(-80, -20, -40, 0, -10, 6)
        ctx.close_path()
        fs(ctx, col, 4)
        ctx.restore()
    ell(ctx, 0, 0, 50, 26)
    fs(ctx, grey, 4)
    ell(ctx, 44, -18, 20, 18)
    fs(ctx, C('#6d8f8a'), 4)
    ctx.move_to(62, -18)
    ctx.line_to(78, -12)
    ctx.line_to(62, -10)
    fs(ctx, C('#f0a030'), 3)
    ell(ctx, 48, -22, 4, 4)
    src(ctx, OUT)
    ctx.fill()
    ctx.move_to(-48, 0)
    ctx.line_to(-80, -10)
    ctx.line_to(-80, 12)
    ctx.close_path()
    fs(ctx, dark, 4)
    ctx.restore()


def dog(ctx, x, y, s=1.0, jump=0.0, face=1):
    ctx.save()
    ctx.translate(x, y - jump)
    ctx.scale(s * face, s)
    col = C('#c98a4b')
    for lx, ang in ((-50, 0.8), (-36, 0.6), (40, -0.7), (54, -0.9)):
        ctx.save()
        ctx.translate(lx, -50)
        ctx.rotate(ang * (1 if jump > 0 else 0.1))
        rrect(ctx, -9, 0, 18, 52, 9)
        fs(ctx, col, 4)
        ctx.restore()
    ell(ctx, 0, -64, 70, 32)
    fs(ctx, col, 5)
    ctx.move_to(-66, -72)
    ctx.curve_to(-100, -110, -96, -120, -84, -128)
    src(ctx, OUT)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    src(ctx, col)
    ctx.set_line_width(7)
    ctx.stroke()
    ell(ctx, 74, -100, 36, 30)
    fs(ctx, col, 5)
    ell(ctx, 104, -92, 20, 14)
    fs(ctx, C('#e7c39a'), 4)
    ell(ctx, 120, -96, 7, 6)
    src(ctx, OUT)
    ctx.fill()
    ell(ctx, 60, -126, 14, 26, -0.4)
    fs(ctx, C('#8a5a2e'), 4)
    ell(ctx, 82, -108, 5, 6)
    src(ctx, OUT)
    ctx.fill()
    # tongue
    ell(ctx, 106, -74, 8, 12)
    fs(ctx, C('#ef6f8a'), 3)
    ctx.restore()


def droplets(ctx, x, y, s=1.0, face=1, seed=3):
    r = random.Random(seed)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)
    for i in range(22):
        a = r.uniform(-0.45, 0.45)
        d = r.uniform(20, 170)
        ell(ctx, math.cos(a) * d, math.sin(a) * d, r.uniform(3, 8), r.uniform(3, 8))
        src(ctx, (0.75, 0.9, 1.0, 0.9))
        ctx.fill_preserve()
        src(ctx, (0.3, 0.5, 0.7, 0.8))
        ctx.set_line_width(1.5)
        ctx.stroke()
    ctx.restore()


def coffee_splash(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(0, 0)
    ctx.curve_to(30, -60, 90, -70, 120, -30)
    ctx.curve_to(100, -40, 70, -20, 60, 10)
    ctx.curve_to(40, 30, 10, 20, 0, 0)
    fs(ctx, C('#7a4a26'), 4)
    for (dx, dy, r) in ((140, -50, 9), (160, -20, 6), (120, 20, 7), (90, -90, 5)):
        ell(ctx, dx, dy, r, r)
        fs(ctx, C('#7a4a26'), 3)
    ctx.restore()


def balloon(ctx, x, y, s=1.0, col=None):
    col = col or C('#ff4d6d')
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(0, 60)
    ctx.curve_to(10, 120, -10, 180, 6, 240)
    src(ctx, OUT)
    ctx.set_line_width(3)
    ctx.stroke()
    ell(ctx, 0, 0, 50, 62)
    fs(ctx, col, 5)
    ell(ctx, -16, -22, 10, 16, -0.4)
    src(ctx, (1, 1, 1, 0.6))
    ctx.fill()
    ctx.restore()


def icecream(ctx, x, y, s=1.0, sep=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-26, 0)
    ctx.line_to(26, 0)
    ctx.line_to(0, 80)
    ctx.close_path()
    fs(ctx, C('#d8a25a'), 4)
    ell(ctx, 0, -16 - sep, 32, 30)
    fs(ctx, C('#ff9ec4'), 4)
    ctx.restore()
