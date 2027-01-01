"""Blender/Cycles: python3 szene.py START ENDE [SCHRITT] [BREITE] [SAMPLES] ; LIST=1,2 OUT=ordner fuer Tests"""
import os, sys, math, time
import bpy, bmesh, addon_utils
import numpy as np
from mathutils import Vector, Matrix
import ablauf as A
H = os.path.dirname(os.path.abspath(__file__)); a = [int(x) for x in sys.argv[1:]] + [None] * 5
F0, F1, STEP, W, SPP = a[0], a[1], a[2] or 1, a[3] or 720, a[4] or 6; OUT = os.environ.get('OUT', f'{H}/build/f'); os.makedirs(OUT, exist_ok=True)
FONT = f'{H}/../../fonts/Unbounded_900Black.ttf'
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'
r.resolution_x, r.resolution_y = W, W * 16 // 9; r.threads_mode = 'FIXED'; r.threads = 4; r.use_persistent_data = True; cy = sc.cycles; cy.samples = SPP; cy.use_adaptive_sampling = False
cy.use_denoising = True; cy.denoising_quality = 'FAST'; cy.denoising_prefilter = 'FAST'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.sample_clamp_indirect = 3
sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97
ss = lambda x: (lambda c: c * c * (3 - 2 * c))(min(1., max(0., x)))


def mat(n, c, rough=.4, metal=0, coat=0, sss=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs
    p['Base Color'].default_value = (*c, 1); p['Roughness'].default_value = rough; p['Metallic'].default_value = metal; p['Coat Weight'].default_value = coat; return m


def cake(n, layers, z0, z1, axis=2, pore=16):
    """Kuchenquerschnitt: waagerechte Schichten (Farbe, Anteil, ist Creme) in lokalen Koordinaten"""
    m = mat(n, (1, 1, 1), .85); t = m.node_tree; N = t.nodes.new; ln = t.links.new; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
    tc = N('ShaderNodeTexCoord'); se = N('ShaderNodeSeparateXYZ'); ln(tc.outputs['Object'], se.inputs[0]); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 3; ln(tc.outputs['Object'], no.inputs['Vector'])
    ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ln(no.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .05 * (z1 - z0) / 2; ln(se.outputs[axis], ad.inputs[2])
    mr = N('ShaderNodeMapRange'); ln(ad.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = z0; mr.inputs[2].default_value = z1
    def ramp(cols):
        q = N('ShaderNodeValToRGB'); q.color_ramp.interpolation = 'CONSTANT'; tot = sum(l[1] for l in layers); pos = 0; el = q.color_ramp.elements; el.remove(el[1])
        for i, (c, l) in enumerate(zip(cols, layers)):
            e = el[0] if i == 0 else el.new(pos / tot); e.position = pos / tot; e.color = (*c, 1); pos += l[1]
        ln(mr.outputs[0], q.inputs[0]); return q
    col = ramp([l[0] for l in layers]); cre = ramp([(1, 1, 1) if l[2] else (0, 0, 0) for l in layers])
    vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = pore; ln(tc.outputs['Object'], vo.inputs['Vector']); po = N('ShaderNodeMapRange'); ln(vo.outputs['Distance'], po.inputs[0]); po.inputs[1].default_value = .08; po.inputs[2].default_value = .42; po.inputs[3].default_value = .50; po.inputs[4].default_value = 1.08
    mx = N('ShaderNodeMix'); mx.data_type = 'FLOAT'; ln(cre.outputs[0], mx.inputs['Factor']); ln(po.outputs[0], mx.inputs[2]); mx.inputs[3].default_value = 1
    mu = N('ShaderNodeVectorMath'); mu.operation = 'SCALE'; ln(col.outputs[0], mu.inputs[0]); ln(mx.outputs[0], mu.inputs['Scale']); ln(mu.outputs[0], p.inputs['Base Color'])
    bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .03; ln(mx.outputs[0], bu.inputs['Height']); ln(bu.outputs[0], p.inputs['Normal']); return m


CR = (.95, .86, .70); FOND = mat('fondant', (.93, .88, .80), .55); STEEL = mat('stahl', (.92, .93, .96), .30, 1); EDGE = mat('schneide', (.95, .96, 1), .07, 1); WOODH = mat('griff', (.035, .016, .010), .35, coat=.6); REDH = mat('griffrot', (.55, .01, .02), .3, coat=1); GOLD = mat('gold', (1, .60, .14), .2, 1); GREEN = mat('gruen', (.008, .065, .02), .08, coat=1); LABEL = mat('etikett', (.93, .88, .74), .5)
TXR = mat('txr', (.55, .01, .03), .4); BLK = mat('schw', (.012, .012, .014), .3, coat=.5); WHT = mat('weiss', (.86, .86, .86), .32, coat=.5)


def obj(n, me, mats, par=None):
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    o.parent = par; return o


def tomesh(bm, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); me = bpy.data.meshes.new('m'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); return me


def bbox(c, s, bev=.0, seg=3, taper=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: k = 1 - taper * (v.co.z + .5); v.co = (v.co.x * s[0] * k, v.co.y * s[1] * (1 - taper * s[0] / s[1] * (v.co.z + .5)), v.co.z * s[2])
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=seg, affect='EDGES', profile=.5)
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=c); return bm


def lathe(prof, seg=72):
    bm = bmesh.new(); rings = [[bm.verts.new((q * math.cos(2 * math.pi * (k + .5) / seg), q * math.sin(2 * math.pi * (k + .5) / seg), z)) for k in range(seg)] for q, z in prof]
    for u, v in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((u[k], u[(k + 1) % seg], v[(k + 1) % seg], v[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); return bm


def half(bm0, side, cap, lift=0.):
    """Haelfte eines geschlossenen Koerpers an der Ebene x=0; Schnittflaeche bekommt Material 1"""
    bm = bm0.copy(); g = bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True, dist=1e-5)
    ed = [e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    if ed and cap:
        for f in bmesh.ops.holes_fill(bm, edges=ed, sides=0)['faces']: f.material_index = 1; f.smooth = False
    if lift: bmesh.ops.translate(bm, verts=[v for v in bm.verts if abs(v.co.x) < 1e-4], vec=(-side * lift, 0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); return bm


class Ding:
    def __init__(s, parts, inner=None, cakem=None):
        """parts: (bmesh, material, glatt, zu) ; inner: etwas kleinerer Vollkoerper mit Kuchenmaterial"""
        s.root = bpy.data.objects.new('ding', None); sc.collection.objects.link(s.root); s.h = []; s.all = []; s.xm = max(v.co.x for p in parts for v in p[0].verts)
        for side in (-1, 1):
            e = bpy.data.objects.new('h', None); sc.collection.objects.link(e); e.parent = s.root; s.h.append(e)
            for bm, m, smooth, cap in parts:
                b = half(bm, side, cap)
                if len(b.faces): me = bpy.data.meshes.new('m'); [setattr(f, 'smooth', smooth and f.material_index == 0) for f in b.faces]; b.to_mesh(me); s.all.append(obj('t', me, [m, FOND], e))
            if inner: b = half(inner, side, True, .004); me = bpy.data.meshes.new('m'); b.to_mesh(me); s.all.append(obj('k', me, [cakem, cakem], e))
    def show(s, v):
        for o in s.all: o.hide_render = not v


# ---------- Gegenstaende ----------
def wuerfel():
    P = []; u = .62; cs = dict(f=(.75, .01, .015), b=(.9, .22, .01), r=(.01, .09, .55), l=(.01, .32, .06), t=(.9, .62, .01)); M = {k: mat('w' + k, c, .22, coat=.6) for k, c in cs.items()}; WH = M['t']
    P.append((bbox((0, 0, .95), (1.9, 1.9, 1.9), .06), BLK, False, True)); rg = (-1, 0, 1); rn = np.random.default_rng(4); keys = list(cs)
    for i in rg:
        for j in rg:
            for k, (c, s_) in dict(f=((i * u, -.955, .95 + j * u), (.54, .05, .54)), r=((.955, i * u, .95 + j * u), (.05, .54, .54)), t=((i * u, j * u, 1.905), (.54, .54, .05)), b=((i * u, .955, .95 + j * u), (.54, .05, .54)), l=((-.955, i * u, .95 + j * u), (.05, .54, .54))).items():
                P.append((bbox(c, s_, .022, 2), M[keys[rn.integers(5)]], False, True))
    rb = [(.62, .02, .06), (.85, .25, .02), (.9, .65, .05), (.10, .5, .10), (.05, .25, .7), (.35, .07, .55)][::-1]; L = []
    for c in rb: L += [(c, 1., 0), (CR, .22, 1)]
    return Ding(P, bbox((0, 0, .95), (1.78, 1.78, 1.78), .03), cake('kw', L[:-1], .06, 1.84))


def flasche():
    k = .98; pr = [(.50, .0), (.525, .04), (.525, 1.35)] + [(.525 - .335 * ss(i / 12), 1.35 + .75 * i / 12) for i in range(1, 13)] + [(.19, 2.55), (.21, 2.56), (.21, 2.66), (.17, 2.68)]
    sh = lambda d, pad=0: lathe([(max(.02, q - d), z + (d if i == 0 else -d if i == len(pr) - 1 else 0)) for i, (q, z) in enumerate(pr)])
    fo = lathe([(.262, 2.0), (.215, 2.2), (.205, 2.52), (.225, 2.54), (.225, 2.69), (.10, 2.74)]); la = lathe([(.533, .38), (.533, 1.2)]); l1 = lathe([(.537, .38), (.537, .45)]); l2 = lathe([(.537, 1.13), (.537, 1.2)])
    L = []
    for i in range(7): L += [((.42, .012, .02), 1., 0), (CR, .22, 1)]
    return Ding([(sh(0), GREEN, True, True), (fo, GOLD, True, True), (la, LABEL, True, True), (l1, GOLD, True, True), (l2, GOLD, True, True)], sh(.045), cake('kf', L[:-1], .03, 2.66, pore=19))


def ball():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); pts = [e.verts[i].co.lerp(e.verts[1 - i].co, 1 / 3) for e in bm.edges for i in (0, 1)]; bm.free()
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=list(bm.verts)); bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=list(bm.verts), edges=list(bm.edges)); pa = {f.index: 0 for f in bm.faces}
    R = 1.0; c0 = Vector((0, 0, R)); M = Matrix.Rotation(.35, 3, 'X') @ Matrix.Rotation(.5, 3, 'Z'); bl, wh = bmesh.new(), bmesh.new()
    for f in bm.faces:                                   # jede Flaeche als gewoelbtes, leicht gepolstertes Feld
        ce = f.calc_center_median(); vs = [v.co.copy() for v in f.verts]; q = bl if len(vs) == 5 else wh; n = len(vs); G = 8; top = []
        ring = []
        for g in range(G + 1):
            rr = []
            for i in range(n):
                for s in range(6): e = vs[i].lerp(vs[(i + 1) % n], s / 6); d = ce.lerp(e, .975 * g / G).normalized(); h_ = R * (1.012 - .030 * (g / G) ** 8); rr.append(q.verts.new(M @ d * h_ + c0))
            ring.append(rr)
        m_ = len(ring[0]); [q.verts.remove(v) for v in ring[0]]; z = q.verts.new(M @ ce.normalized() * R * 1.012 + c0)
        for i in range(m_): q.faces.new((z, ring[1][i], ring[1][(i + 1) % m_]))
        for g in range(1, G):
            for i in range(m_): q.faces.new((ring[g][i], ring[g + 1][i], ring[g + 1][(i + 1) % m_], ring[g][(i + 1) % m_]))
    co = bmesh.new(); bmesh.ops.create_uvsphere(co, u_segments=72, v_segments=48, radius=.985); bmesh.ops.translate(co, verts=list(co.verts), vec=c0); inn = bmesh.new(); bmesh.ops.create_uvsphere(inn, u_segments=72, v_segments=48, radius=.925); bmesh.ops.translate(inn, verts=list(inn.verts), vec=c0)
    L = []
    for i in range(5): L += [((.11, .038, .014), 1., 0), ((.9, .45, .5) if i % 2 else CR, .26, 1)]
    return Ding([(bl, BLK, True, False), (wh, WHT, True, False), (co, mat('naht', (.05, .05, .05), .7), True, True)], inn, cake('kb', L[:-1], .09, 1.9))


def text(s, size, m, par, loc, rot):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(FONT); c.size = size; c.align_x = c.align_y = 'CENTER'; c.extrude = .012; c.materials.append(m); o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); o.parent = par; o.location = loc; o.rotation_euler = rot; return o


def klinge(cleaver=False):
    """Messer: Schneide unten bei z=0 in der yz-Ebene, Griff bei +y"""
    bm = bmesh.new()
    if cleaver: prof = [(-1.9, 0), (1.25, 0), (1.25, 1.05), (-1.9, 1.15)]
    else: prof = [(-2.3, .42), (-1.9, .16), (-1.3, .03), (-.5, 0), (1.25, .0), (1.25, .72), (-.6, .72), (-1.6, .62)]
    zt = [(.0015 if z < .01 or (not cleaver and i < 4) else .03) for i, (y, z) in enumerate(prof)]; A_, B_ = ([bm.verts.new((s * q, y, z)) for (y, z), q in zip(prof, zt)] for s in (-1, 1))
    bm.faces.new(A_); bm.faces.new(B_[::-1]); n = len(prof)
    for i in range(n): bm.faces.new((A_[i], A_[(i + 1) % n], B_[(i + 1) % n], B_[i]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return bm


def messer_obj(cleaver=False):
    e = bpy.data.objects.new('messer', None); sc.collection.objects.link(e); ob = [obj('kl', tomesh(klinge(cleaver), False), [STEEL], e)]; z = .6 if cleaver else .46
    ob.append(obj('gr', tomesh(bbox((0, 2.0, z), (.2, 1.5, .36), .08)), [REDH if cleaver else WOODH], e)); ob.append(obj('zw', tomesh(bbox((0, 1.27, z), (.15, .16, .44), .03)), [STEEL], e))
    for y in (1.6, 2.0, 2.4): bm = lathe([(.045, -.108), (.045, .108)], 20); bmesh.ops.rotate(bm, verts=list(bm.verts), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y')); bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0, y, z)); ob.append(obj('n', tomesh(bm), [STEEL], e))
    return e, ob


def messer_kuchen():
    """das Messer selbst als Kuchen: liegt flach, Griffmitte bei x=0"""
    def lay(bm): b = bm.copy(); bmesh.ops.transform(b, matrix=Matrix.Translation((2.0 * 1.35 - .1, .46 * 1.35, .30)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Identity(4) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Scale(1.35, 4), verts=list(b.verts)); return b
    K = Matrix(((0, -1.35, 0, 2.72), (0, 0, 1.35, -.62), (1.35, 0, 0, .29), (0, 0, 0, 1)))            # y->-x, z->y, x->z
    def lay(bm): b = bm.copy(); bmesh.ops.transform(b, matrix=K, verts=list(b.verts)); bmesh.ops.recalc_face_normals(b, faces=list(b.faces)); return b
    P = [(lay(klinge()), STEEL, False, False), (lay(bbox((0, 2.0, .46), (.40, 1.5, .44), .09)), WOODH, True, True), (lay(bbox((0, 1.27, .46), (.24, .16, .5), .03)), STEEL, True, True)]
    for y in (1.6, 2.35): bm = lathe([(.05, -.208), (.05, .208)], 20); bmesh.ops.rotate(bm, verts=list(bm.verts), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y')); bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0, y, .46)); P.append((lay(bm), STEEL, True, True))
    L = [((.85, .22, .32), 1, 0), (CR, .3, 1), ((.9, .62, .25), 1, 0), (CR, .3, 1), ((.85, .22, .32), 1, 0)]
    return Ding(P, lay(bbox((0, 2.0, .46), (.34, 1.42, .38), .06)), cake('km', L, .06, .52, pore=34))


D = [wuerfel(), None, flasche(), ball(), messer_kuchen()]
t_ = text('2027', .25, TXR, D[2].root, (0, 0, 0), (0, 0, 0)); t_.hide_render = True
BAR = bpy.data.objects.new('bar', None); sc.collection.objects.link(BAR); GB = mat('barren', (1, .52, .06), .30, .72); q_ = next(x for x in GB.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs; q_['Emission Color'].default_value = (1, .42, .03, 1); q_['Emission Strength'].default_value = .16
BO = [obj('b', tomesh(bbox((0, 0, .42), (1.5, 2.7, .84), .07, 4, .12)), [GB], BAR)]
for s_, sz, y in (('GOLD', .34, 0), ('999,9', .17, 0)): BO.append(text(s_, sz, mat('gt' + s_, (.16, .06, .004), .5), BAR, (.16 if s_ == 'GOLD' else -.28, 0, .842), (0, 0, math.pi / 2)))
K1, K1O = messer_obj(); K2, K2O = messer_obj(True)
# ---------- Kruemel + Funken ----------
RNG = np.random.default_rng(2); NK = 34; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); CRM = [mat(f'cr{i}', c, .9) for i, c in enumerate([(.85, .6, .1), (1, .5, .05), (.42, .012, .02), (.11, .038, .014), (.85, .22, .32)])]; bme = tomesh(bm); KR = []
for i in range(NK): o = obj('kr', bme.copy(), [CRM[0]]); KR.append((o, RNG.uniform(-1, 1, 3), RNG.random(3), RNG.uniform(.014, .045)))
FK = bpy.data.materials.new('funke'); FK.use_nodes = True; p_ = next(x for x in FK.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs; p_['Emission Color'].default_value = (1, .42, .05, 1); p_['Emission Strength'].default_value = 2.2
# ---------- Raum ----------
WM = mat('holz', (.5, .25, .1), .38, coat=.15); t = WM.node_tree; N = t.nodes.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.45, 3.2, 1); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 8; no.inputs['Distortion'].default_value = 1.1; cr = N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .3; cr.color_ramp.elements[0].color = (.20, .075, .025, 1); cr.color_ramp.elements[1].position = .72; cr.color_ramp.elements[1].color = (.62, .33, .13, 1)
t.links.new(tc.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs['Vector']); t.links.new(no.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
AZ = math.radians(48); brett = obj('brett', tomesh(lathe([(2.95, -.26), (3.05, -.2), (3.05, -.06), (2.97, 0)], 128)), [WM]); brett.data.polygons.foreach_set('use_smooth', [len(p.vertices) < 5 for p in brett.data.polygons]); brett.location = (.45, 0, 0)
BG = mat('grund', (.02, .30, .33), .6); bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.262)); bpy.context.object.data.materials.append(BG)


def light(loc, size, e, c, tgt=(0, 0, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.size = size; o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)


cv = lambda sx, d, z: (math.cos(AZ) * sx + math.sin(AZ) * d, math.sin(AZ) * sx - math.cos(AZ) * d, z)     # Bildschirm-rechts, zur Kamera, hoch
bpy.ops.mesh.primitive_plane_add(size=300, location=cv(0, -13, 0), rotation=(math.pi / 2, 0, AZ)); bpy.context.object.data.materials.append(BG)
light(cv(-5, 4, 7), 3.5, 900, (1, .96, .9)); light(cv(6, 2, 4), 2.5, 380, (1, .80, .62)); light(cv(1, -7, 6), 4, 620, (.75, .9, 1)); light(cv(0, 9, 4), 5, 420, (1, 1, 1), (0, 0, 2.5)); light(cv(0, -4, 12), 6, 1500, (.8, 1, 1), cv(0, -13, 5))
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; b = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.65, .85, .9, 1); b.inputs[1].default_value = .55
c = bpy.data.cameras.new('c'); CAM = bpy.data.objects.new('c', c); sc.collection.objects.link(CAM); sc.camera = CAM; c.sensor_fit = 'HORIZONTAL'; c.lens = 62
TOP = (1.95, .86, 2.75, 2.02, .62); ZT = (1.0, .75, 1.2, 1.0, .55); DIST = (8.9, 8.3, 9.5, 8.9, 10.4)


def setup(t):
    i, u = A.runde(t); tc_ = A.CUT; top = TOP[i]; real = A.REAL[i]; last = i == 4; w = u - tc_
    land = 0. if i == 0 and t < 1 else 7 * max(0, 1 - u / .2) ** 2; out = 0. if last else ss((u - 2.84) / .16)        # fallen herein / nach links hinaus
    sq = 0. if i == 0 else .10 * math.exp(-max(0, u - .2) * 11) * math.cos(max(0, u - .2) * 30) * (u > .2)
    for k, d in enumerate(D):
        if d: d.show(k == i)
    for o in BO: o.hide_render = i != 1
    th = .20                                               # Dauer des Schnitts
    hi = .45 if i == 2 else 1.; zk = top + hi + .07 * math.sin(t * 4) + .35 * (i != 2) * ss((u - 1.05) / .35) + (5 * (1 - ss((u - .12) / .26)) if i else 0) if w < 0 else None
    if w < 0 and w > -.09: zk = top + (zk - top) * (-w / .09)
    if real:
        if w >= 0: zk = top + 1.35 * (1 - math.exp(-w * 9)) + .25 * math.exp(-w * 5) * math.sin(w * 40) * .5
    elif w >= 0: zk = top * (1 - min(1, w / th)) if w < .34 else (top + 3.2) * ss((w - .34) / .45)
    act, ao = (K2, K2O) if last else (K1, K1O)
    for o in K1O: o.hide_render = last
    for o in K2O: o.hide_render = not last
    wob = .10 * math.exp(-w * 7) * math.sin(w * 70) if real and w > 0 else 0; act.location = (0, -.05 + .25 * (ss(w / th) if 0 < w < .34 else 0), zk); act.rotation_euler = (-.10 * (w < 0) * ss(-w / .2) + wob, wob * .7, 0)
    root = BAR if real else D[i].root; dx = cv(-9 * out, 0, 0); root.location = (dx[0], dx[1], land); press = .05 * math.exp(-abs(w) * 18) * (not real); root.scale = (1 + sq * .5 + press * .5, 1 + sq * .5 + press * .5, 1 - sq - press)
    if not real:
        d = D[i]; L_, R_ = d.h; k = ss((w - .05) / .2); v = max(0, w - .24)
        for e in (L_, R_): e.matrix_basis = Matrix.Identity(4)
        if last:
            g = ss((w - .2) / .5); L_.location = (-.22 * g, 0, 0); L_.rotation_euler = (0, 0, .10 * g); R_.location = (.62 * g, -.25 * g, 0); R_.rotation_euler = (0, 0, .55 * g)
        else:
            f_ = min(1, (v / .42) ** 2); ang = math.pi / 2 * f_
            if f_ >= 1: ang -= .10 * abs(math.sin((v - .42) * 14)) * math.exp(-(v - .42) * 8)
            pv = Vector((d.xm + .05 * k, 0, 0)); R_.matrix_basis = Matrix.Translation(pv + Vector((.12 * f_, 0, 0))) @ Matrix.Rotation(ang, 4, 'Y') @ Matrix.Translation(-Vector((d.xm, 0, 0))); L_.location = (-.10 * k, 0, 0); L_.rotation_euler = (0, 0, .12 * ss((w - .3) / .5))
    for n, (o, q, h, s) in enumerate(KR):
        o.hide_render = w < .04 or out > 0
        if o.hide_render: continue
        o.data.materials[0] = FK if real else CRM[i]; y0 = q[1] * (.9 if not last else .3)
        if real:
            v0 = Vector((q[0] * 4.5, q[1] * 3.5, 2.5 + 4 * h[0])); p = Vector((0, q[2] * .8, top)) + v0 * w - Vector((0, 0, 6 * w * w)); o.hide_render = bool(w > .45 + .3 * h[1]); o.location = p; o.scale = [s * .7] * 3
        else:
            tt = max(0, w - .04 - .1 * h[2]); z0 = top * h[1]; vz = 1.0 + 2 * h[0]; T_ = (vz + math.sqrt(vz * vz + 2 * 14 * z0)) / 14; tt = min(tt, T_); o.location = (q[0] * .25 + q[0] * 1.5 * tt, -abs(y0) * .6 - .35 - (.4 + 1.3 * h[2]) * tt, max(s * .6, z0 + vz * tt - 7 * tt * tt)); o.scale = (s, s * .8, s * .7)
    pu = ss((u - .9) / .55) * (1 - ss((w - .05) / .35)) * .5; aft = ss((w - .25) / .6) * (not real); sh = (.16 if real else .05) * math.exp(-max(0, w) * 10) * (w >= 0) + .05 * math.exp(-max(0, u - .2) * 14) * (u >= .2 and i > 0)
    dist = DIST[i] - pu - (5.3 * ss((w - .12) / .7) if last else 0) + .15 * math.cos(t * 2 * math.pi / A.END); el = math.radians(24 + 7 * aft); az = AZ + .05 * math.sin(t * 2 * math.pi / A.END * 2)
    tg = Vector((.55 * aft if not last else 1.35 * (1 - ss((w - .12) / .7)) - .02, 0, ZT[i] - .15 * aft + .25)) + Vector((sh * math.sin(t * 91), sh * math.cos(t * 77), sh * math.sin(t * 113))); cp = tg + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    CAM.location = cp; CAM.rotation_euler = (tg - cp).to_track_quat('-Z', 'Y').to_euler()


LST = [int(x) for x in os.environ['LIST'].split(',')] if os.environ.get('LIST') else range(F0, F1, STEP)
for f in LST:
    q = f'{OUT}/{f:04d}.jpg'
    if os.path.exists(q) and not os.environ.get('LIST'): continue
    t0 = time.time(); setup(f / A.FPS); r.filepath = q; bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
