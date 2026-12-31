"""Blender/Cycles. python3 scene.py START ENDE [SCHRITT] [BREITE] [SAMPLES] [THREADS]  (LIST=1,2,3 OUT=ordner fuer Tests)"""
import os, sys, math, time
import bpy, bmesh, addon_utils
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import timeline as T, colors
arg = [int(x) for x in sys.argv[1:]] + [None] * 6
F0, F1, STEP, W, SPP, THR = arg[0], arg[1], arg[2] or 1, arg[3] or 720, arg[4] or 4, arg[5] or 4
OUT = os.environ.get('OUT', f'{H}/build/f'); os.makedirs(OUT, exist_ok=True)
FONT = f'{H}/../../fonts/Unbounded_900Black.ttf'
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles')
sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, W * 16 // 9
r.threads_mode = 'FIXED'; r.threads = THR; r.use_persistent_data = True
cy = sc.cycles; cy.samples = SPP; cy.use_adaptive_sampling = False; cy.use_denoising = True
cy.denoising_quality = 'FAST'; cy.denoising_prefilter = 'FAST'
cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.sample_clamp_indirect = 2
sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
ss = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
V3 = lambda x, z, y=0.: Vector((float(x), float(y), float(z)))          # Bildebene x/z, Tiefe y


# ---------- Material ----------
def mat(name, c, rough=.4, metal=0, emit=0, alpha=1, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Alpha'].default_value = alpha; p.inputs['Coat Weight'].default_value = coat
    if emit: p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = emit
    return m


def ball_mat():
    m = mat('ball', (1, 1, 1), .34, coat=.18); t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    a, b = t.nodes.new('ShaderNodeAttribute'), t.nodes.new('ShaderNodeAttribute')
    a.attribute_name, b.attribute_name = 'col', 'em'; a.attribute_type = b.attribute_type = 'INSTANCER'
    t.links.new(a.outputs['Color'], p.inputs['Base Color']); t.links.new(a.outputs['Color'], p.inputs['Emission Color'])
    t.links.new(b.outputs['Fac'], p.inputs['Emission Strength']); return m


BALL = ball_mat(); GOLD = mat('gold', (1, .6, .16), .22, 1); GREEN = mat('green', (.006, .05, .016), .06, coat=1)
LABEL = mat('label', (.92, .86, .7), .5); CORK = mat('cork', (.55, .33, .16), .8); RED = mat('red', (.6, .01, .03), .4)
TABLE = mat('table', (.012, .010, .026), .16); GLASS = mat('glass', (.02, .02, .03), .03, alpha=.03)


def add(name, me, m, parent=None):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m: me.materials.append(m)
    if parent: o.parent = parent
    return o


def box(name, c, s, m, bev=.0, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = (v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=3, affect='EDGES', profile=.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [bool(bev)] * len(me.polygons))
    o = add(name, me, m, parent); o.location = c; return o


def lathe(name, prof, m, parent, seg=64):
    bm = bmesh.new(); R = [[bm.verts.new((q * math.cos(2 * math.pi * k / seg), q * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] for q, z in prof]
    for a, b in zip(R, R[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return add(name, me, m, parent)


# Flasche: Oeffnung im Ursprung, Koerper entlang +Z
BOT = bpy.data.objects.new('bot', None); sc.collection.objects.link(BOT)
pr = [(.17, .02), (.205, .02), (.215, .1), (.19, .16), (.19, .55)] + [(.19 + .33 * float(ss(k / 12)), .55 + .75 * k / 12) for k in range(1, 13)] + [(.525, 1.5), (.525, 2.75), (.48, 2.85), (.001, 2.85)]
lathe('glas', pr, GREEN, BOT); lathe('folie', [(.212, .13), (.205, .2), (.205, .6), (.262, .85), (.262, .86), (.2, .86)], GOLD, BOT)
lathe('etikett', [(.531, 1.62), (.531, 2.45)], LABEL, BOT); lathe('e1', [(.534, 1.62), (.534, 1.69)], GOLD, BOT); lathe('e2', [(.534, 2.38), (.534, 2.45)], GOLD, BOT)
cu = bpy.data.curves.new('t', 'FONT'); cu.body = '2027'; cu.font = bpy.data.fonts.load(FONT); cu.size = .27; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .004
cu.materials.append(RED); tx = bpy.data.objects.new('t', cu); sc.collection.objects.link(tx); tx.parent = BOT; tx.location = (0, -.56, 2.03); tx.rotation_euler = (math.pi / 2, math.pi / 2, 0)
COR = bpy.data.objects.new('cor', None); sc.collection.objects.link(COR)
lathe('korken', [(.001, -.30), (.17, -.30), (.215, -.25), (.215, -.08), (.165, 0), (.155, .16), (.001, .16)], CORK, COR); lathe('kappe', [(.001, -.315), (.14, -.31), (.15, -.295)], GOLD, COR)

# Kasten
w2, d = T.W / 2, T.D; zc = (T.FLOOR + T.TOP) / 2; hh = T.TOP - T.FLOOR; e = .07; dep = .2
box('u', V3(0, T.FLOOR - e / 2), (T.W + 2 * e, dep, e), GOLD, .015)
for s in (-1, 1): box('s', V3(s * (w2 + e / 2), zc), (e, dep, hh + e), GOLD, .015)
box('rueck', V3(0, zc, .055), (T.W, .02, hh), mat('rueck', (.006, .006, .016), .7))
box('vorn', V3(0, zc, -.06), (T.W, .006, hh), GLASS)
box('sockel', V3(0, T.FLOOR - .16), (4.5, .8, .18), mat('sockel', (.02, .012, .05), .2, coat=1), .04)
box('tisch', V3(0, T.FLOOR - .30, 0), (60, 40, .1), TABLE)
WALL = mat('wand', (.02, .012, .06), .9); box('wand', V3(0, 0, 9), (60, .1, 40), WALL)
rng = np.random.default_rng(8)
for i in range(46):                                    # Bokeh-Lichter
    c = [(1, .5, .12), (1, .12, .35), (.25, .3, 1), (1, .75, .35)][i % 4]
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=float(rng.uniform(.12, .34))); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    o = add('bokeh', me, mat(f'bk{i}', c, emit=float(rng.uniform(.12, .5)), alpha=.55)); o.location = V3(rng.uniform(-5, 5), rng.uniform(-2.4, 7), 8.6 - i * .01); o.rotation_euler = (math.pi / 2, 0, 0)


# ---------- Instanzen ----------
def ico(name, rad, sub):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=rad); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = add(name, me, BALL); o.hide_render = True; return o


KUG = ico('kugel', d / 2, 3)


def instancer(name):
    o = add(name, bpy.data.meshes.new(name), BALL); g = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    for k in ('INPUT', 'OUTPUT'): g.interface.new_socket('Geometry', in_out=k, socket_type='NodeSocketGeometry')
    nn = lambda t: g.nodes.new(t); i, ou, ip, inf, sa = nn('NodeGroupInput'), nn('NodeGroupOutput'), nn('GeometryNodeInstanceOnPoints'), nn('GeometryNodeObjectInfo'), nn('GeometryNodeInputNamedAttribute')
    sa.data_type = 'FLOAT_VECTOR'; sa.inputs['Name'].default_value = 'scl'; ln = g.links.new; inf.inputs['Object'].default_value = KUG
    ln(i.outputs[0], ip.inputs['Points']); ln(inf.outputs['Geometry'], ip.inputs['Instance']); ln(next(s for s in sa.outputs if s.enabled and s.name == 'Attribute'), ip.inputs['Scale']); ln(ip.outputs[0], ou.inputs[0])
    o.modifiers.new('g', 'NODES').node_group = g; return o


INS = instancer('kugeln')


def fill(pos, col, scl, em):
    me = INS.data; me.clear_geometry(); n = len(pos); INS.hide_render = n == 0
    if not n: return
    me.vertices.add(n); me.vertices.foreach_set('co', pos.astype('f').ravel())
    for k, v, dim in (('scl', np.repeat(scl[:, None], 3, 1), 3), ('col', col, 3), ('em', em, 1)):
        a = me.attributes.new(k, 'FLOAT_VECTOR' if dim == 3 else 'FLOAT', 'POINT'); a.data.foreach_set('vector' if dim == 3 else 'value', np.ascontiguousarray(v, 'f').ravel())
    me.update()


# ---------- Licht, Kamera ----------
def light(loc, size, e_, c, tgt=(0, 0, 0), typ='AREA'):
    l = bpy.data.lights.new('l', typ); l.energy = e_; l.color = c
    if typ == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); return o


light((-3.5, -7, 5), 3, 520, (1, .95, .88)); light((5, -3, 1.5), 2, 230, (1, .2, .5)); light((-5, -2.5, -1), 2, 200, (.2, .4, 1)); light((0, -6, 7), 2, 160, (1, .8, .5), (0, 0, 2.5))
BL = light((0, -1, 0), .3, 0, (1, .55, .18), typ='POINT'); FW = light((0, 3, 2), .5, 0, (1, .6, .3), typ='POINT')
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.12, .10, .28, 1); bg.inputs[1].default_value = .5
cam = bpy.data.cameras.new('c'); CAM = bpy.data.objects.new('c', cam); sc.collection.objects.link(CAM); sc.camera = CAM; cam.sensor_fit = 'HORIZONTAL'; cam.lens = 70

BL.data.specular_factor = FW.data.specular_factor = .15
# ---------- Bewegungsdaten ----------
SIM = np.load(f'{H}/build/sim.npz')['p']; EN = SIM[-1].astype(float); N = len(EN)
_c = colors.ball_colors(EN); _g = _c.mean(1, keepdims=True); COL = lin(np.clip(_g + (_c - _g) * 1.25, 0, 1)); RG = np.random.default_rng(3); RN = RG.normal(0, 1, (N, 3)); RU = RG.random((N, 4))


def glyph_targets():
    im = Image.new('L', (1000, 1100), 0); dr = ImageDraw.Draw(im)
    for s, y in (('20', 285), ('27', 800)): dr.text((500, y), s, font=ImageFont.truetype(FONT, 560), fill=255, anchor='mm')
    a = np.asarray(im) > 128; ys, xs = np.nonzero(a); x0, x1 = xs.min(), xs.max(); sc_ = 4.05 / (x1 - x0); cy_ = (ys.min() + ys.max()) / 2; pts = []; lay = 0
    while sum(map(len, pts)) < N and lay < 8:
        g = []; row = 0
        for z in np.arange(-3, 3, d * .866):
            for x in np.arange(-2.1, 2.1, d) + (row % 2) * d / 2 + (lay % 2) * d * .3:
                u, v = int(x / sc_ + (x0 + x1) / 2), int(cy_ - z / sc_)
                if 0 <= u < 1000 and 0 <= v < 1100 and a[v, u]: g.append((x, -.55 + lay * d * .85, z + .0))
            row += 1
        pts.append(np.array(g)); lay += 1
    P = np.concatenate(pts)[:N]; k = N - len(P)
    if k: an = RG.random(k) * 6.283; P = np.r_[P, np.c_[2.2 * np.cos(an), RG.normal(-.5, .2, k), 2.4 * np.sin(an)]]
    return P


G = glyph_targets(); P0 = np.c_[EN[:, 0], np.zeros(N), EN[:, 1]]
G = G[np.argsort(G[:, 2] + .001 * G[:, 0])]; o_ = np.argsort(P0[:, 2]); q_ = np.empty_like(G); q_[o_] = G; G = q_       # unten -> unten
f_ = np.clip((G[:, 2] + 2.2) / 4.4, 0, 1)[:, None]; GC = lin(np.array([1, .30, .52])) * (1 - f_) + lin(np.array([1, .80, .20])) * f_; GC = GC * (.75 + .5 * RU[:, 3:4])
ENV = np.load(f'{H}/build/env.npy') if os.path.exists(f'{H}/build/env.npy') else np.zeros(T.FRAMES)
slow = lambda t: (min(t, .1) + max(0, min(t, T.POUR - T.POP) - .1) * .22 + max(0, t - (T.POUR - T.POP)))


def bottle(t):
    m, dr = T.mouth(t); off = 3.4 * float(ss((t - T.POUR_END - .35) / .5) * (1 - ss((t - T.SUCK + .7) / .6)))
    p = V3(m[0], m[1]) - V3(dr[0], dr[1]) * off
    if t < T.POP: k = (t / T.POP) ** 2 * .035; p += V3(math.sin(t * 71) * k, math.sin(t * 93 + 1) * k)
    a = max(0, t - T.POP); p -= V3(dr[0], dr[1]) * (.22 * math.exp(-slow(a) * 7) if t >= T.POP and t < T.POUR_END else 0)
    if t > T.PLUG: p -= V3(dr[0], dr[1]) * .16 * math.exp(-(t - T.PLUG) * 9) * float(ss((T.END - t) / .2))
    return p, V3(dr[0], dr[1])


def setup(t):
    f = round(t * T.FPS); push = float(ss((t - T.REVEAL + .3) / 1.2) * (1 - ss((t - T.FLY) / .8)))
    sl = float(ss((t - T.POP) / .5) * (1 - ss((t - T.POUR + .3) / .7))); hold = float(ss((t - T.FORM + .4) / .8) * (1 - ss((t - T.SUCK) / .8)))
    az = .34 * sl + .26 * math.sin((t - T.FORM) * 1.5) * hold; dist = 10.4 - 1.5 * sl - .55 * push + .3 * hold; tz = .42 + .9 * sl - .30 * push - .3 * hold; tx_ = -.5 * sl
    sh = 0.
    for b in T.BLASTS + [T.POP, T.FLY]:
        if t >= b: sh += .10 * math.exp(-(t - b) * 8)
    tgt = Vector((tx_ + sh * math.sin(t * 97), 0, tz + sh * math.sin(t * 83 + 2))); cp = tgt + Vector((math.sin(az) * dist, -math.cos(az) * dist, .5 + .8 * sl))
    CAM.location = cp; CAM.rotation_euler = (tgt - cp).to_track_quat('-Z', 'Y').to_euler()
    bp, bd = bottle(t); BOT.location = bp; BOT.rotation_euler = (-bd).to_track_quat('Z', 'Y').to_euler()
    ax = math.atan2(-bd.x, -bd.z); BOT.rotation_euler = (0, ax, 0)
    # Korken
    COR.hide_render = False; kids = COR.children; vis = True
    if t < T.POP or t >= T.PLUG: COR.location = bp; COR.rotation_euler = (0, ax, 0)
    else:
        u = slow(t - T.POP) / .42 if t < T.PLUG - .4 else (T.PLUG - t) / .4; vis = u < 1
        e_ = u ** .8; tg = cp + Vector((.45, .4, -.35)); COR.location = bp.lerp(tg, min(1, e_)) + Vector((0, 0, .5 * math.sin(math.pi * min(1, u)))); COR.rotation_euler = (u * 7, ax + u * 5, u * 3)
    for k in kids: k.hide_render = not vis
    # Kugeln
    P, C, S_, E_ = [], [], [], []
    def put(p, c, s, e_): P.append(p); C.append(np.broadcast_to(c, p.shape)); S_.append(np.broadcast_to(s, len(p))); E_.append(np.broadcast_to(e_, len(p)))
    if T.POP <= t < T.FLY:
        q = SIM[min(f, len(SIM) - 1)]; ok = ~np.isnan(q[:, 0]); q = q[ok]; pz = np.zeros(len(q)); out = q[:, 1] > T.TOP
        pz[out] = RN[ok][out, 1] * .06; pz += -.10 * ENV[min(f, T.FRAMES - 1)] * (t > T.REVEAL) * np.exp(-((q[:, 0] + .32) / .5) ** 2 - ((q[:, 1] + 1.85) / .3) ** 2) * 2.2
        put(np.c_[q[:, 0], pz, q[:, 1]], COL[ok], 1., .22 + .18 * float(ss((t - T.REVEAL + .4) / .5)))
    elif T.FLY <= t < T.PLUG:
        a = t - T.FLY; q = np.clip((a - .35 * RU[:, 0] - .25 * (1 - (P0[:, 2] + 2.5) / 4.2)) / 1.15, 0, 1); e_ = ss(q)[:, None]
        arc = np.sin(np.pi * q)[:, None]; p = P0 * (1 - e_) + G * e_ + arc * (RN * (.75, .9, .65) + (0, -1.1, .9)); c = COL * (1 - e_) + GC * e_
        pu = max(0, t - T.FORM) % T.BEAT; amp = float(hold); p[:, 1] -= amp * .22 * np.exp(-((np.hypot(G[:, 0], G[:, 2]) - pu * 5.5) / .35) ** 2)
        s = np.ones(N)
        if t > T.SUCK:
            z = np.clip((t - T.SUCK - 1.0 * RU[:, 1] ** .8) / .5, 0, 1); k = (z ** 2)[:, None]; m = np.array(bp); sw = np.sin(np.pi * z)[:, None]; an = RU[:, 2] * 6.28 + z * 6
            p = p * (1 - k) + m * k + sw * np.c_[np.cos(an), np.sin(an), np.sin(an + 1)] * .35; s = np.where(z >= 1, 0, 1 - .4 * z)
        ok = s > 0; put(p[ok], c[ok], s[ok], .32)
    a = t - T.POP                                       # Schaumspritzer
    if 0 <= a < 2.2:
        b = slow(a); K = 420; g = np.random.default_rng(2); dr = np.array(bd); v = dr * g.uniform(1.5, 9, K)[:, None] + g.normal(0, 1.5, (K, 3)); b0 = b - g.uniform(0, .10, K); o = b0 > 0; b0 = b0[o, None]
        s = g.uniform(.35, 1.5, K)[o] * np.clip(1.15 - b0[:, 0] / .75, 0, 1); put(np.array(bp) + v[o] * b0 - np.array([0, 0, 4.9]) * b0 ** 2, np.array([.95, .9, .75]), s, .35)
    BL.data.energy = 0
    for i, b in enumerate(T.BLASTS):                    # Boeller im Kasten
        a = t - b; bx = (-.9, .95, -.1, .3)[i]
        if 0 <= a < .7:
            g = np.random.default_rng(i); K = 260; v = g.normal(0, 1, (K, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; R = 1.7 * (1 - math.exp(-6 * a)); p = np.array([bx, -.25, T.FLOOR + .5]) + v * (R * g.uniform(.6, 1, K)[:, None]) * (1, .5, 1)
            put(p, np.array([1, .45, .08]), 1.7 * (1 - a / .7), 9.); BL.location = V3(bx, T.FLOOR + .8, -1.3); BL.data.energy = 1700 * math.exp(-a * 8)
    if abs(t - T.POP) < .5 and t >= T.POP: BL.location = bp + Vector((0, -.8, 0)); BL.data.energy = 500 * math.exp(-(t - T.POP) * 7)
    FW.data.energy = 0
    for i, (x, z, c) in enumerate([(-2.2, 3.4, (1, .5, .1)), (2.3, 2.6, (1, .1, .3)), (-2.6, 1.0, (.2, .4, 1)), (2.6, 4.2, (.2, 1, .4)), (0, 4.6, (1, .75, .3)), (-1.9, 3.9, (1, .15, .6)), (2.4, 1.2, (1, .6, .15))]):
        a = t - T.FORM + .6 - i * T.BEAT                # Feuerwerk hinter der Zahl
        if 0 <= a < 1.2 and t < T.SUCK + .8:
            g = np.random.default_rng(i + 20); K = 90; v = g.normal(0, 1, (K, 3)); v /= np.linalg.norm(v, axis=1)[:, None]
            for tl in (0, .05, .10, .15):
                b = max(0, a - tl); p = np.array([x * 1.25, 4.5, z * 1.15]) + v * 1.75 * (1 - math.exp(-3.6 * b)) - np.array([0, 0, .8]) * b * b; put(p, np.array(c), (1.7 - tl * 7) * (1 - a / 1.2), 5.)
            FW.location = (x, 2.5, z); FW.data.energy += 500 * math.exp(-a * 5); FW.data.color = c
    if P: fill(np.concatenate(P), np.concatenate(C), np.concatenate(S_), np.concatenate(E_))
    else: fill(np.zeros((0, 3)), None, None, None)


if __name__ == '__main__':
    todo = [int(x) for x in os.environ['LIST'].split(',')] if 'LIST' in os.environ else range(F0, F1, STEP)
    for f in todo:
        fn = f'{OUT}/{f:04d}.jpg'
        if os.path.exists(fn) and 'LIST' not in os.environ: continue
        t0 = time.time(); setup(f / T.FPS); cy.seed = f; r.filepath = f'{OUT}/tmp{f:04d}.jpg'; bpy.ops.render.render(write_still=True); os.rename(r.filepath, fn)
        print('FRAME', f, round(time.time() - t0, 1), flush=True)
