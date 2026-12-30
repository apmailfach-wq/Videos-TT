"""Blender/Cycles-Render. python3 render3d.py START ENDE [SCHRITT] [BREITE] [SAMPLES] [THREADS]"""
import os, sys, math, time
import bpy, bmesh, addon_utils
import numpy as np
from PIL import Image
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import timeline as T
B = f'{H}/build'
arg = [int(x) for x in sys.argv[1:]] + [None] * 6
F0, F1 = arg[0], arg[1]
STEP, W, SPP, THR = arg[2] or 1, arg[3] or 720, arg[4] or 16, arg[5] or 4
OUT = os.environ.get('OUT', f'{B}/f'); os.makedirs(OUT, exist_ok=True)

S, HT = 4.0, 0.62                       # Kantenlaenge / Hoehe des Blocks
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('cycles')
sc = bpy.context.scene; r = sc.render
r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, W * 16 // 9
r.threads_mode = 'FIXED'; r.threads = THR; r.use_persistent_data = True
cy = sc.cycles; cy.samples = SPP; cy.use_adaptive_sampling = False; cy.use_denoising = True
cy.denoising_quality = os.environ.get('DQ', 'FAST'); cy.denoising_prefilter = 'FAST'
cy.max_bounces = 2; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.sample_clamp_indirect = 2
cy.caustics_reflective = cy.caustics_refractive = False
sc.view_settings.view_transform = 'Standard'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97


# ---------- Farben je Level (linear gemittelt) ----------
def lin(p):
    x = np.asarray(Image.open(p).convert('RGB'), float) / 255
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)


def pyramid(p):
    im = lin(p)[::-1]                    # y nach oben
    g = im.mean(2, keepdims=True); im = np.clip(g + (im - g) * 1.3, 0, 1)
    return [im.reshape(ny, 1024 // ny, nx, 1024 // nx, 3).mean((1, 3))
            for nx, ny in map(T.grid, range(15))]


_y, _x = np.mgrid[0:128, 0:128]; _x = (_x + .5) / 128; _y = (_y + .5) / 128
def _b(x, y, rx, ry, a, p=2): return a * np.exp(-(np.abs((_x - x) / rx) ** p + np.abs((_y - y) / ry) ** p))
# Relief: Schnauze, Muetze und Bierkrug ragen aus dem Bild
POP = (_b(.55, .24, .17, .26, .28, 3) + _b(.57, .13, .09, .10, .26)).ravel()
HUT = _b(.53, .59, .19, .13, .40, 4).ravel()
KRUG = _b(.82, .235, .155, .185, .85, 6).ravel()
ENV = np.load(f'{B}/env.npy')
PA, PB = pyramid(f'{B}/rentier.png'), pyramid(f'{B}/frage.png')


# ---------- Materialien ----------
class N:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.t = s.m.node_tree; s.p = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')

    def __call__(s, typ, *inp, **kw):
        n = s.t.nodes.new('ShaderNode' + typ)
        for k, v in kw.items(): setattr(n, k, v)
        for i, v in enumerate(inp): s.set(n.inputs[i], v)
        return n

    def set(s, sock, v):
        if v is None: return
        if hasattr(v, 'outputs'): v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else: sock.default_value = v

    def math(s, op, a, b=None): return s('Math', a, b, operation=op)
    def vm(s, op, a, b): return s('VectorMath', a, b, operation=op)

    def mix(s, f, a, b):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'
        s.set(n.inputs[0], f); s.set(n.inputs[6], a); s.set(n.inputs[7], b)
        return n.outputs[2]


def at(m, name, out='Fac', typ='INSTANCER'):
    return m('Attribute', attribute_name=name, attribute_type=typ).outputs[out]


m = N('jelly')
off = m.vm('MULTIPLY', at(m, 'lp', 'Vector', 'GEOMETRY'), (1 / S, 1 / S, 0))
uv = m.vm('ADD', at(m, 'uvc', 'Vector'), off)
tex = [m('TexImage', uv, image=bpy.data.images.load(f'{B}/{k}.png'), extension='EXTEND') for k in ('rentier', 'frage')]
img = m.mix(at(m, 'pic'), tex[0].outputs[0], tex[1].outputs[0])
col = m.mix(at(m, 'sharp'), at(m, 'col', 'Color'), img)
heat = at(m, 'heat')
nz = m('SeparateXYZ', m('NewGeometry').outputs['Normal']).outputs[2]
side = m.math('SUBTRACT', 1.0, m.math('POWER', m.math('MAXIMUM', nz, 0.0), 6.0))
glow = m.math('MULTIPLY', m.math('MULTIPLY', heat, side), 7.0)
m.set(m.p.inputs['Base Color'], col)
m.set(m.p.inputs['Roughness'], at(m, 'rough'))
m.p.inputs['Coat Weight'].default_value = .5; m.p.inputs['Coat Roughness'].default_value = .06
em = m.vm('ADD', m.vm('SCALE', col, None), m.vm('SCALE', (1, .16, .015), None))
for l, s_ in zip(list(em.inputs)[:2], (m.math('ADD', .12, m.math('MULTIPLY', at(m, 'sharp'), .16)), glow)):
    m.set(l.links[0].from_node.inputs['Scale'], s_)
m.set(m.p.inputs['Emission Color'], em); m.p.inputs['Emission Strength'].default_value = 1
JELLY = m.m

m = N('wood')
co = m('TexCoord').outputs['Object']
gr = m('TexNoise', m.vm('MULTIPLY', co, (1.1, 14, 3))); gr.inputs['Detail'].default_value = 8
rmp = m('ValToRGB', gr.outputs[0]); e = rmp.color_ramp.elements
e[0].position, e[0].color = .3, (.16, .06, .025, 1); e[1].position, e[1].color = .72, (.42, .19, .08, 1)
m.set(m.p.inputs['Base Color'], rmp.outputs[0]); m.p.inputs['Roughness'].default_value = .38
WOOD = m.m
m = N('floor'); m.p.inputs['Base Color'].default_value = (.86, .87, .9, 1)
m.p.inputs['Roughness'].default_value = .9; FLOOR = m.m
m = N('steel'); m.p.inputs['Metallic'].default_value = 1; m.p.inputs['Roughness'].default_value = .22
m.p.inputs['Base Color'].default_value = (.55, .57, .62, 1)
STEEL = m.m
m = N('grip'); m.p.inputs['Base Color'].default_value = (.01, .01, .012, 1)
m.p.inputs['Roughness'].default_value = .35; GRIP = m.m


# ---------- Geometrie ----------
def add(name, me, mat):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    me.materials.append(mat); return o


def rbox(name, dx, dy, dz, rad, seg, mat, vertical_only=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = (v.co.x * dx, v.co.y * dy, v.co.z * dz)
    if vertical_only:
        ed = [q for q in bm.edges if abs(q.verts[0].co.z - q.verts[1].co.z) > 1e-6]
        bmesh.ops.bevel(bm, geom=ed, offset=rad, segments=8, affect='EDGES', profile=.5)
        rad = .05
        ed = [q for q in bm.edges if abs(q.verts[0].co.z - q.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=ed, offset=rad, segments=3, affect='EDGES', profile=.5)
    else:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=rad, segments=seg, affect='EDGES', profile=.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    c = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', c)
    me.attributes.new('lp', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', c)
    return add(name, me, mat)


TPL = []
for L in range(15):
    nx, ny = T.grid(L); dx, dy = S / nx, S / ny; q = min(dx, dy)
    gap = min(.05, .1 * q)
    o = rbox(f'tpl{L}', dx - gap, dy - gap, HT, min(.13, .19 * q), 4 if L < 9 else 2, JELLY)
    o.hide_render = True; TPL.append(o)
SP = rbox('sp', .13, .075, .012, .002, 1, JELLY); SP.hide_render = True


def instancer(name):
    o = add(name, bpy.data.meshes.new(name), JELLY)
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    nn = lambda t: g.nodes.new(t)
    i, ou, ip, inf = nn('NodeGroupInput'), nn('NodeGroupOutput'), nn('GeometryNodeInstanceOnPoints'), nn('GeometryNodeObjectInfo')
    ra, sa, eu = nn('GeometryNodeInputNamedAttribute'), nn('GeometryNodeInputNamedAttribute'), nn('FunctionNodeEulerToRotation')
    for a, k in ((ra, 'rot'), (sa, 'scl')):
        a.data_type = 'FLOAT_VECTOR'; a.inputs['Name'].default_value = k
    first = lambda n: next(s for s in n.outputs if s.enabled and s.name == 'Attribute')
    ln = g.links.new
    ln(i.outputs[0], ip.inputs['Points']); ln(inf.outputs['Geometry'], ip.inputs['Instance'])
    ln(first(ra), eu.inputs[0]); ln(eu.outputs[0], ip.inputs['Rotation']); ln(first(sa), ip.inputs['Scale'])
    ln(ip.outputs[0], ou.inputs[0])
    md = o.modifiers.new('g', 'NODES'); md.node_group = g
    return o, inf


INST = [instancer('ia'), instancer('ib'), instancer('is')]
KEYS = dict(rot=3, scl=3, uvc=3, col=3, pic=1, sharp=1, heat=1, rough=1)


def fill(k, tpl, d):
    o, inf = INST[k]; me = o.data; me.clear_geometry()
    o.hide_render = d is None or not len(d['pos'])
    if o.hide_render: return
    n = len(d['pos']); inf.inputs['Object'].default_value = tpl
    me.vertices.add(n); me.vertices.foreach_set('co', d['pos'].astype('f').ravel())
    for key, dim in KEYS.items():
        v = np.broadcast_to(np.asarray(d.get(key, 0), 'f'), (n, 3) if dim == 3 else (n,))
        a = me.attributes.new(key, 'FLOAT_VECTOR' if dim == 3 else 'FLOAT', 'POINT')
        a.data.foreach_set('vector' if dim == 3 else 'value', np.ascontiguousarray(v).ravel())
    me.update()


board = rbox('board', 5.0, 5.0, .34, .42, 4, WOOD, True); board.location.z = -.17
fl = bpy.data.meshes.new('fl'); fl.from_pydata([(-40, -40, -.36), (40, -40, -.36), (40, 40, -.36), (-40, 40, -.36)], [], [(0, 1, 2, 3)])
add('fl', fl, FLOOR)

# Messer: Klinge entlang +X, Schneide bei z=0
knife = bpy.data.objects.new('knife', None); sc.collection.objects.link(knife)
prof = [(-2.6, 0), (1.5, 0), (2.3, .12), (2.95, .42), (3.3, .82), (2.4, .98), (-2.6, 1.02)]
bm = bmesh.new()
rows = [[bm.verts.new((x, s_ * (.0 if zz < .5 and k < 5 else .035), zz)) for k, (x, zz) in enumerate(prof)] for s_ in (-1, 1)]
bm.faces.new(rows[0][::-1]); bm.faces.new(rows[1])
for i in range(7):
    j = (i + 1) % 7; bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
bmesh.ops.triangulate(bm, faces=list(bm.faces))
me = bpy.data.meshes.new('blade'); bm.to_mesh(me); bm.free()
blade = add('blade', me, STEEL); blade.parent = knife
grip = rbox('grip', 2.3, .24, .5, .1, 4, GRIP); grip.location = (-3.95, 0, .72); grip.parent = knife
bol = rbox('bol', .22, .2, .56, .05, 3, WOOD); bol.data.materials.clear()
mm = N('bolster'); mm.p.inputs['Metallic'].default_value = 1; mm.p.inputs['Roughness'].default_value = .25
bol.data.materials.append(mm.m); bol.location = (-2.72, 0, .74); bol.parent = knife


# ---------- Licht & Kamera ----------
def light(name, loc, size, power, col, target=(0, 0, 0)):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return l


key = light('key', (-4.5, 1.5, 7.5), 2.2, 620, (1, .95, .88))
rim = light('rim', (4.5, 6.5, 4), 3, 110, (.55, .7, 1))
pol = [light('red', (-7, 1, 2.6), 2, 0, (1, .22, .03)), light('blue', (7, 1, 2.6), 2, 0, (.12, .2, 1))]
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (.93, .96, 1, 1); bg.inputs[1].default_value = .62
cam = bpy.data.cameras.new('c'); co_ = bpy.data.objects.new('c', cam); sc.collection.objects.link(co_); sc.camera = co_
cam.sensor_fit = 'HORIZONTAL'; cam.lens = 65


ss = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
spring = lambda a, f=5.5, k=9: np.exp(-k * np.maximum(a, 0)) * np.sin(2 * np.pi * f * np.maximum(a, 0) / 2)


def centers(L):
    nx, ny = T.grid(L)
    X, Y = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny)
    return np.stack([X, Y, 0 * X], -1).reshape(-1, 3)


def base(L, uvc):
    p = (uvc - .5) * S; p = p.copy(); p[:, 2] = HT / 2
    return dict(pos=p, uvc=uvc, scl=np.ones((len(p), 3)), rot=np.zeros((len(p), 3)),
                rough=.1 + .025 * L, sharp=0., pic=0., heat=0.)


def confetti(b, seed):
    if not 0 <= b < 2.6: return []
    K = 260; rng = np.random.default_rng(seed + 7); sg = np.where(np.arange(K) % 2, 1, -1)
    p0 = np.c_[sg * 2.7, rng.uniform(-2.6, -1.4, K), np.full(K, .1)]
    v = np.c_[-sg * rng.uniform(.3, 4.6, K), rng.uniform(1, 8.5, K), rng.uniform(4.5, 9.5, K)]
    dr = (1 - np.exp(-1.6 * b)) / 1.6
    p = p0 + v * dr - np.array([0, 0, 2.6]) * b * b; p[:, :2] += .12 * np.sin(b * 7 + rng.uniform(0, 6, (K, 2)))
    pal = np.array([[.95, .05, .07], [1, .62, .02], [.02, .5, .16], [.03, .2, .85], [.9, .08, .45], [1, .85, .3]])
    rot = rng.uniform(0, 6, (K, 3)) + rng.uniform(-9, 9, (K, 3)) * b
    fade = np.clip((2.6 - b) / .4, 0, 1); o = p[:, 2] > -.3
    return [np.c_[p, np.full(K, fade), rot, pal[rng.integers(0, 6, K)]][o]]


def state(t):
    sp = []
    if t >= T.MERGE:
        a = t - T.MERGE; p = min(1, a / .8); L = round(T.CUTS * (1 - p))
        u = centers(L); d = base(L, u); k = ss(p * 1.3)
        d['col'] = (PB[L] * (1 - k) + PA[L] * k).reshape(-1, 3)
        d['sharp'] = float(1 - ss(a / .15)); d['pic'] = 1.
        q = .22 * spring(a - .72, 5, 7) + .10 * math.sin(math.pi * p) * (p < 1)
        q *= ss((T.END - t) / .12)
        d['scl'][:, 2] = 1 + q; d['scl'][:, :2] = 1 - .3 * q; d['pos'][:, :2] *= 1 - .3 * q
        d['pos'][:, 2] = HT / 2 * (1 + q)
        return L, d, None, sp
    if t >= T.REVEAL:
        L = T.CUTS; u = centers(L); d = base(L, u); d['col'] = PA[L].reshape(-1, 3)
        d['sharp'] = float(ss((t - T.REVEAL) / .25))
        a = t - T.REVEAL
        f = min(int(t * T.FPS), len(ENV) - 1); talk = ENV[f] * (t < T.FLIP)
        out = 1 - ss((t - T.FLIP + .25) / .25)
        grow = ss(a / .35) + .25 * spring(a - .2, 4, 6)
        cheer = ss((t - T.PROST) / .12) + .55 * spring(t - T.PROST - .1, 4, 5)       # Krug stoesst bei Prost vor
        mouth = np.exp(-((u[:, 0] - .58) / .07) ** 2 - ((u[:, 1] - .085) / .035) ** 2)
        ex = (POP * grow + HUT * grow + KRUG * cheer) * out - .22 * talk * mouth
        ex = ex + .12 * np.exp(-((np.hypot(u[:, 0] - .5, u[:, 1] - .5) - a * 1.5) / .06) ** 2)
        d['scl'][:, 2] = 1 + ex / HT; d['pos'][:, 2] = (HT + ex) / 2
        d['scl'][:, :2] = 1 + .105 * d['sharp']                  # Fugen schliessen -> Foto wird scharf
        if t >= T.FLIP:
            dist = np.hypot(u[:, 0], u[:, 1] - 0) / 1.4142
            jit = (np.sin(u[:, 0] * 911 + u[:, 1] * 577) * 4375.5) % 1
            q = np.clip((t - T.FLIP - dist * .95 - jit * .06) / .72, 0, 1)
            e = ss(q); arc = np.sin(np.pi * q)
            d['rot'][:, 0] = 2 * np.pi * e
            d['pos'][:, 2] = HT / 2 + arc * (1.0 + .5 * jit)
            d['scl'][:, 2] = 1 - .93 * ss(np.minimum(q, 1 - q) * 6)
            d['pic'] = (q > .5).astype(float)
            d['sharp'] = 1.
            for t0, x0 in ((T.JA, .639), (T.NEIN, .219)):
                b = .5 * spring(t - t0, 3, 4) * (t > t0)
                on = (abs(u[:, 1] - x0) < .13) & (abs(u[:, 0] - .5) < .44)
                d['pos'][on, 2] += max(b, 0) ; d['scl'][on, 2] *= 1 + max(b, 0)
            if t >= T.POSTER:
                w = ENV[f] * .10 * np.exp(-((u[:, 1] - .85) / .08) ** 2) * (.6 + .4 * np.sin(u[:, 0] * 25 + t * 14))
                d['pos'][:, 2] += w
        for k0, t0 in enumerate((T.PROST, T.FLIP + .5, T.NEIN + .1)): sp += confetti(t - t0, k0)
        return L, d, None, sp
    c = min(T.CUTS - 1, int((t - T.CUT0) // T.CUT_LEN)) if t >= T.CUT0 else -1
    if c < 0:
        d = base(0, centers(0)); d['col'] = PA[0].reshape(-1, 3); return 0, d, None, sp
    ax, ts = T.cut_times(c); ts = np.array(ts)
    u = centers(c); d = base(c, u); d['col'] = PA[c].reshape(-1, 3)
    n = len(ts); i = np.minimum((u[:, ax] * n).astype(int), n - 1); alive = ts[i] > t
    A = {k: (v[alive] if isinstance(v, np.ndarray) and v.ndim else v) for k, v in d.items()}
    A['heat'] = 0.
    u2 = centers(c + 1); n2 = 2 * n; j = np.minimum((u2[:, ax] * n2).astype(int), n2 - 1)
    age = t - ts[j // 2]; on = age >= 0
    E = base(c + 1, u2); nx, ny = T.grid(c); nx2, ny2 = T.grid(c + 1)
    par = PA[c].repeat(2, axis=1 - ax).reshape(-1, 3); own = PA[c + 1].reshape(-1, 3)
    k = ss(age / .16)[:, None]; E['col'] = par * (1 - k) + own * k
    amp = min(.5, .12 + .02 * c); sq = amp * spring(age)
    E['scl'][:, 2] = 1 + sq; E['scl'][:, ax] = 1 - .35 * np.maximum(sq, 0)
    E['pos'][:, 2] = HT / 2 * (1 + sq)
    E = {k: (v[on] if isinstance(v, np.ndarray) and v.ndim else v) for k, v in E.items()}
    return c, A, E, sp


def pose_knife(t):
    """Position der Klinge; ausserhalb der Schnitte schwebt sie zur naechsten Achse."""
    def at_cut(c, tt):
        ax, ts = T.cut_times(c); n = len(ts); s = ts[0] - T.SWEEP * .5 / n
        p = (tt - s) / T.SWEEP; m_ = min(n, 8)
        ph = np.clip(p, 0, 1) * m_
        if n <= 8:                       # einzelne Hiebe genau auf der Linie
            i = min(int(ph), n - 1); f = ph - i
            z = 1.9 * abs(2 * f - 1) ** 1.5 * (1 / (1 + .55 * (n - 1)))
            nxt = (i + .5 + (ss((f - .6) / .4) * .5 if i < n - 1 else 0) - (ss((.4 - f) / .4) * .5 if i else 0)) / n
        else:
            nxt = np.clip(p, 0, 1); z = .3 * abs(math.cos(math.pi * ph))
        return ax, (nxt - .5) * S, z + .1, p
    if t < T.CUT0 - .55 or t > T.CUT0 + T.CUTS * T.CUT_LEN + .1: return None
    c = int(np.clip((t - T.CUT0) // T.CUT_LEN, 0, T.CUTS - 1))
    ax, x, z, p = at_cut(c, t)
    out = max(0, -p, p - 1)
    k = ss(out * T.SWEEP / .22)
    z += 1.0 * k
    side_ = 1 if p > .5 else -1
    x += side_ * 1.6 * k * (1 if ax else 1)
    if t < T.CUT0: z += 6 * ss((T.CUT0 + .1 - t) / .6)
    if c == T.CUTS - 1 and p > 1: z += 14 * max(0, p - 1); x += 9 * max(0, p - 1)
    if ax == 0: return (x, -.25, z), (0, 0, math.pi / 2)
    return (.2, x, z), (0, 0, math.pi)


def setup(t):
    L, A, E, sp = state(t)
    fill(0, TPL[L], A); fill(1, TPL[min(L + 1, 14)], E)
    fill(2, SP, None if not sp else (lambda q: dict(pos=q[:, :3], scl=np.repeat(q[:, 3:4], 3, 1), rot=q[:, 4:7], col=q[:, 7:10], rough=.4))(np.concatenate(sp)))
    k = pose_knife(t)
    for o in (blade, grip, bol): o.hide_render = k is None
    if k: knife.location, knife.rotation_euler = k
    # Kamera: langsamer Push-in, beim Verschmelzen zurueck -> Loop
    push = ss((t - T.CUT0) / (T.REVEAL + .6 - T.CUT0)) * (1 - ss((t - T.MERGE) / (T.END - T.MERGE)))
    sway = math.sin(2 * math.pi * t / T.END)
    shake = 0.
    if T.CUT0 <= t < T.REVEAL:
        c = min(T.CUTS - 1, int((t - T.CUT0) // T.CUT_LEN)); ts = np.array(T.cut_times(c)[1])
        past = ts[ts <= t]
        if len(past): shake = .05 * math.exp(-(t - past[-1]) * 14) / (1 + .4 * c)
    dist = 11.6 - .6 * push; el = math.radians(56 + 15 * push); az = math.radians(6 * sway - 5 * (1 - push))
    tgt = Vector((0, .55 + float(shake), 0))
    push, dist, el = float(push), float(dist), float(el); az = float(az)
    p = tgt + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    co_.location = p; co_.rotation_euler = (tgt - p).to_track_quat('-Z', 'Y').to_euler()
    # Blaulicht
    on = ss((t - T.FLIP) / .3) * (1 - ss((t - T.MERGE) / .5)); ph = (t - T.FLIP) / T.BEAT % 1
    hold = 1 - .72 * ss((t - T.POSTER) / .6)
    pol[0].energy = 0 * on * hold * math.exp(-3 * ph); pol[1].energy = 0 * on * hold * math.exp(-3 * ((ph + .5) % 1))
    dim = 1 - 0 * on * (1 - .6 * ss((t - T.POSTER) / .6)); key.energy = 620 * dim; rim.energy = 110 * dim


if __name__ == '__main__':
    todo = [int(x) for x in os.environ['LIST'].split(',')] if 'LIST' in os.environ else range(F0, F1, STEP)
    for f in todo:
        fn = f'{OUT}/{f:04d}.jpg'
        if os.path.exists(fn) and not os.environ.get('OUT'): continue
        t0 = time.time(); setup(f / T.FPS); cy.seed = f
        r.filepath = f'{OUT}/tmp{f:04d}.jpg'; bpy.ops.render.render(write_still=True); os.rename(r.filepath, fn)
        print('FRAME', f, round(time.time() - t0, 1), flush=True)
