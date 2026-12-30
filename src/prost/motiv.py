"""Muetze + Bierkrug in 3D (transparent) und Montage auf das Rentierfoto -> build/rentier.png"""
import sys, os, math, random
import bpy, bmesh, addon_utils
import numpy as np
from mathutils import Vector, noise
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{H}/build', exist_ok=True)
SZ = int(sys.argv[1]) if len(sys.argv) > 1 else 1024
SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 96
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles')
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.render.resolution_x = sc.render.resolution_y = SZ
sc.view_settings.view_transform = 'Standard'


def mat(name, c, rough=.5, emit=0, sss=0, bump=0, scale=30, sheen=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.1, .04, .02)
    p.inputs['Sheen Weight'].default_value = sheen
    if emit: p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = emit
    if bump:
        t = m.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .03
        t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], p.inputs['Normal'])
    return m


SKIN = mat('skin', (.86, .46, .32), .42, sss=.15); BLUSH = mat('blush', (.85, .23, .17), .45, sss=.15)
RED = mat('red', (.62, .012, .015), .7, bump=.35, scale=45, sheen=.08); FUR = mat('fur', (.93, .92, .9), .9, bump=.9, scale=26)
HAIR = mat('hair', (.9, .89, .87), .6); EYE = mat('eye', (.95, .95, .95), .12); IRIS = mat('iris', (.03, .16, .42), .1)
BLACK = mat('black', (.004, .004, .005), .1); GLOVE = mat('glove', (.20, .062, .018), .42, bump=.3, scale=50)
MOUTH = mat('mouth', (.12, .01, .012), .5); GOLD = mat('gold', (.9, .55, .08), .25)
BUL = [mat(f'b{i}', c, .5, 1.25) for i, c in enumerate([(1, .55, .05), (1, .12, .25), (.08, .4, 1), (.1, 1, .3)])]


def link(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def ball(loc, r, m, scale=(1, 1, 1), rot=(0, 0, 0), sub=4):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); o = link('ball', bm, m)
    o.location, o.scale, o.rotation_euler = loc, scale, rot; return o


def blend(parts, m, res=.05):
    """Metaball-Verschmelzung per Voxel-Remesh. parts: (a, b, ra, rb) Kapseln."""
    bm = bmesh.new()
    for a, b, ra, rb in parts:
        a, b = Vector(a), Vector(b); k = max(2, int((b - a).length / (min(ra, rb) * .22)) + 1)
        for i in range(k):
            f = i / (k - 1); s = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=ra + (rb - ra) * f)
            bmesh.ops.translate(bm, verts=s['verts'], vec=a.lerp(b, f))
    o = link('blend', bm, m)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = res; r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 5; s.factor = .5
    return o


def strands(name, roots, m, w):
    """Haarstraehnen: roots = Liste von (Punktliste, Breite)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 2
    for pts, k in roots:
        s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            s.points[i].co = (*p, 1); s.points[i].radius = k * math.sin(math.pi * min(1, .25 + .75 * i / (len(pts) - 1))) + .05
    cu.materials.append(m); o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)


# Muetze
HUT = blend([((0, .1, .95), (.1, .15, 1.65), 1.16, .86), ((.1, .15, 1.65), (.75, .1, 2.15), .84, .5),
       ((.75, .1, 2.15), (1.5, -.1, 1.75), .5, .32), ((1.5, -.1, 1.75), (1.78, -.3, .95), .32, .2)], RED, .06)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=4); cut = link('cut', bm, RED); cut.location = (0, 0, -1.14); cut.hide_render = True
q = HUT.modifiers.new('c', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.object = cut; q.solver = 'EXACT'
band = []
for i in range(40):
    a = 2 * math.pi * i / 40; band.append(Vector((math.sin(a) * 1.2, -math.cos(a) * 1.13 + .03, .86 - .05 * math.cos(a))))
for i, p in enumerate(band): ball(p, .26 + .02 * random.random(), FUR, sub=3)
ball((1.8, -.38, .66), .36, FUR)


# Bierkrug bei x = 20
MX = 20
def cyl(r1, r2, z0, z1, m, seg=48, y=0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=z1 - z0)
    o = link('cyl', bm, m); o.location = (MX, y, (z0 + z1) / 2); b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .06; b_.segments = 4; b_.limit_method = 'ANGLE'; return o
BEER = mat('beer', (.80, .24, .008), .08, emit=.22); GL = mat('gl', (.82, .9, .95), .04); FOAM = mat('foam', (.98, .96, .9), .8, bump=.6, scale=9)
cyl(1.0, 1.0, -1.3, 1.0, BEER); cyl(1.12, 1.08, -1.62, -1.28, GL)
for i in range(12):
    a = 2 * math.pi * i / 12; ball((MX + math.sin(a) * .98, -math.cos(a) * .98, -.15), .2, BEER, (1, .55, 5.2))
for i in range(90):
    a, r = random.random() * 6.283, random.random() ** .5 * .95; ball((MX + math.sin(a) * r, -math.cos(a) * r, 1.08 + .32 * (1 - r) + random.random() * .12), random.uniform(.2, .36), FOAM, sub=3)
for z in (.75, .35, -.05): ball((MX - .55 + z * .2, -.98, z), .17, FOAM, (.8, .5, 1.6), sub=3)
bm = bmesh.new(); V = []
for i in range(25):
    a = -math.pi / 2 + math.pi * i / 24; V.append([bm.verts.new((MX + .95 + math.cos(a) * (.8 + .16 * math.cos(k)), .16 * math.sin(k), -.2 + math.sin(a) * (.78 + .16 * math.cos(k)))) for k in [j * 6.2832 / 14 for j in range(14)]])
for i in range(24):
    for j in range(14): bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][(j + 1) % 14], V[i][(j + 1) % 14]))
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); link('griff', bm, GL)


def light(loc, size, e, c, tgt=(0, 0, 0)):
    for dx in (0, MX):
        l = bpy.data.lights.new('l', 'AREA'); l.size, l.energy, l.color = size, e, c; o = bpy.data.objects.new('l', l); L0 = Vector(loc) + Vector((dx, 0, 0))
        o.location = L0; o.rotation_euler = (Vector((dx, 0, 0)) + Vector(tgt) - L0).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)


# Foto: Gegenlicht von hinten rechts, weicher Himmel von vorn
light((3, 5, 6), 2, 900, (1, .95, .85)); light((-3, -7, 4), 5, 170, (.9, .95, 1)); light((4, -4, 2), 2, 70, (1, .95, .9))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.7, .8, 1, 1); b.inputs[1].default_value = .45
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 5; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
for n, x, z in (('muetze', .35, 1.35), ('krug', MX + .3, 0)):
    co.location = (x, -20, z + (2.5 if n == 'krug' else 6)); co.rotation_euler = (Vector((x, 0, z)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{H}/build/{n}.png'; bpy.ops.render.render(write_still=True)
