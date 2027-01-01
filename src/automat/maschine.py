"""Blender: rendert die Maschine als Standbilder (Hebel in 9 Stellungen) -> build/m0..8.png
1 Einheit = 100 px im 1080x1920-Bild (Ebene y=0). python3 maschine.py [BREITE] [SAMPLES] [nur Bild i]"""
import os, sys, math
import bpy, bmesh, addon_utils
import numpy as np
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); a = [int(x) for x in sys.argv[1:]]
W = a[0] if a else 1350; SPP = a[1] if len(a) > 1 else 48; ONLY = a[2] if len(a) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); sc = bpy.context.scene; r = sc.render
r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, W * 16 // 9; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.use_persistent_data = True
P = lambda px, py, y=0.: Vector(((px - 540) / 100, y, (960 - py) / 100))


def mat(n, c, rough=.3, metal=0, emit=0, coat=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs
    p['Base Color'].default_value = (*c, 1); p['Roughness'].default_value = rough; p['Metallic'].default_value = metal; p['Coat Weight'].default_value = coat
    if emit: p['Emission Color'].default_value = (*c, 1); p['Emission Strength'].default_value = emit
    return m


RED = mat('r', (.55, .008, .03), .25, coat=1); DRED = mat('dr', (.16, .003, .02), .3, coat=1); GOLD = mat('g', (1, .58, .15), .2, 1); BLK = mat('b', (.004, .004, .006), .8)
CHR = mat('c', (.8, .8, .85), .12, 1); PLATE = mat('p', (.03, .006, .07), .3, coat=1); LAMP = mat('l', (1, .72, .3), .3, emit=.9)


def obj(n, me, m): o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); me.materials.append(m); return o


def box(x0, y0, x1, y1, front, depth, m, rad=.25, bev=.08):
    """abgerundete Platte im Pixelrechteck; front = y der Vorderseite (negativ = naeher)"""
    c = bpy.data.curves.new('x', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; s = c.splines.new('POLY'); w, h = (x1 - x0) / 200, (y1 - y0) / 200; pts = []
    for cx, cy, a0 in ((w - rad, h - rad, 0), (-w + rad, h - rad, 90), (-w + rad, -h + rad, 180), (w - rad, -h + rad, 270)):
        for k in range(9): t = math.radians(a0 + k * 11.25); pts.append((cx + rad * math.cos(t), cy + rad * math.sin(t)))
    s.points.add(len(pts) - 1); s.use_cyclic_u = True
    for q, (u, v) in zip(s.points, pts): q.co = (u, v, 0, 1)
    c.extrude = depth / 2 - bev; c.bevel_depth = bev; c.bevel_resolution = 4; c.offset = -bev
    o = obj('x', c, m); o.rotation_euler = (math.pi / 2, 0, 0); o.location = P((x0 + x1) / 2, (y0 + y1) / 2, front + depth / 2); return o


def ball(px, py, rad, m, y):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=rad); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = obj('b', me, m); o.location = P(px, py, y); return o


def cyl(rad, length, m):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=rad, radius2=rad, depth=length); me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); return obj('c', me, m)


import layout as L
box(60, 300, 960, 1440, .25, 2.2, RED, .7, .15); box(84, 460, 936, 1225, .12, .3, GOLD, .35); box(98, 474, 922, 1211, .06, .3, DRED, .28)
box(95, 318, 925, 446, .05, .5, GOLD, .5); box(111, 334, 909, 430, -.02, .4, PLATE, .42)
for k, y in enumerate(L.ROWS):
    x0, x1, h = L.X0, L.X1, L.RH / 2; box(x0 - 16, y - h - 16, x1 + 16, y + h + 16, -.02, .3, GOLD, .22); box(x0, y - h, x1, y + h, -.03, .3, BLK, .06, .01)
    box(x0 + 250, y - h - 45, x1 - 250, y - h - 2, -.12, .2, PLATE, .18, .04)
box(130, 1262, 890, 1400, .1, .3, GOLD, .3); box(146, 1278, 874, 1384, .05, .3, PLATE, .22)
box(20, 1430, 1000, 1492, -.5, 3, GOLD, .15)
for x, y in L.BULBS: ball(x, y, .105, LAMP, .0)
# Hebel: Drehpunkt rechts, dreht nach vorn unten
piv = P(988, 960, .9); q = cyl(.34, .5, GOLD); q.rotation_euler = (0, math.pi / 2, 0); q.location = piv - Vector((.12, 0, 0))
E_ = bpy.data.objects.new('e', None); sc.collection.objects.link(E_); E_.location = piv + Vector((.14, 0, 0))
arm = cyl(.085, 3.0, CHR); arm.parent = E_; arm.location = (0, 0, 1.5); kn = ball(540, 960, .33, RED, 0); kn.parent = E_; kn.location = (0, 0, 3.1)
# Raum
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, (960 - 1492) / 100)); bpy.context.object.data.materials.append(mat('t', (.02, .006, .045), .12))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 14, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(mat('w', (.05, .012, .12), .9))
g = np.random.default_rng(5)
for i in range(44):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=float(g.uniform(.2, .6))); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free()
    o = obj('k', me, mat(f'k{i}', [(1, .45, .1), (1, .1, .4), (.3, .25, 1)][i % 3], emit=float(g.uniform(.1, .45)))); o.location = (g.uniform(-9, 9), 13.5 - i * .02, g.uniform(-4, 15)); o.rotation_euler = (math.pi / 2, 0, 0)


def light(loc, size, e, c):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.size = size; o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)


light((-7, -13, 11), 5, 2300, (1, .95, .88)); light((11, -6, 3), 4, 1100, (1, .25, .6)); light((-11, -5, -1), 4, 900, (.3, .4, 1)); light((0, 9, 9), 6, 1500, (.7, .2, 1))
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; b = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.2, .12, .35, 1); b.inputs[1].default_value = .45
c = bpy.data.cameras.new('c'); D = 24; c.sensor_fit = 'HORIZONTAL'; c.lens = c.sensor_width * D / 10.8; o = bpy.data.objects.new('c', c); o.location = (0, -D, 0); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
for i in range(9):
    if ONLY is not None and i != ONLY: continue
    E_.rotation_euler = (math.radians(i * 15), 0, 0); r.use_border = i > 0; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .885, 1, .2, .75; r.filepath = f'{H}/build/m{i}.png'; bpy.ops.render.render(write_still=True); print('BILD', i, flush=True)
