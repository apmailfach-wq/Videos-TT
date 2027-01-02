"""New beginning: dark car park, the T-Rex comes closer with every flicker (A), roars at his back, he says: wait (B).
film2.py <out> <worker> <workers> [t,t]. 6.2 s; then follows film.py from 4.45 s on."""
import math, os, sys, time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parent))
import film as F
from film import IDLE, M, MP, MY, O, S, T, TP, TR, TY, WALK, Z, at, c01, hb, mix, rad, rm, rt, set_ik, sm, zet

END, B0 = 6.2, 3.2
ON = [(0, .7), (.95, 1.5), (1.72, 1.79), (1.92, 2.85)]                 # light on
LAMPS = [(o.data, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT" and o.data.energy > 500]
BG = S.world.node_tree.nodes["Background"].inputs[1]
glow = Z.mat("auge", (1, .62, .08), emit=30)
EYES = []


def eyes():
    """Eye positions: seen from camera 4 in frame 0 of film.py (pixels of the 540x960 picture)."""
    F.frame(0.)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = O["cam"]
    fr = cam.data.view_frame(scene=S)
    tl, br = V((min(p.x for p in fr), max(p.y for p in fr), fr[0].z)), V((max(p.x for p in fr), min(p.y for p in fr), fr[0].z))
    for px, py in ((280, 262), (372, 260)):
        d = cam.matrix_world.to_3x3() @ V((mix(tl.x, br.x, px / 540), mix(tl.y, br.y, py / 960), tl.z))
        ok, p, n, _, o, _ = S.ray_cast(dg, cam.matrix_world.translation, d.normalized())
        print("AUGE", ok, o.name if o else "", [round(x, 2) for x in p])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, segments=16, ring_count=8)
        e = bpy.context.object
        e.data.materials.append(glow)
        EYES.append((e, (T["arm"].matrix_world @ hb.matrix).inverted() @ (p + n.normalized() * .01)))


def frame(t):
    a = t < B0
    lit = 1. if not a else float(any(x <= t < y for x, y in ON))
    my = MY + math.pi
    w, wf, lean, head, jaw, bend = 0., 0., 0., 10., F.SHUT, []
    left, right = V((.1, -.33, 1.13)), V((-.02, -.36, 1.15)) + V((.018 * math.sin(t * 23), 0, .014 * math.sin(t * 31)))
    tp, ty, cam = TP.copy(), TY, F.CAM4
    if a:
        if t < .85:
            tp, ty, tf = V((4.0, 8.3, 0)), rad(-38), 150 + t * 6
        elif t < 1.65:
            tp, ty, tf = V((2.9, 6.3, 0)), rad(-44), 12 + t * 3
        else:
            u = t - 1.65
            tf = 124 + 2 * math.sin(u * 2)
            k = sm(u / 1.3)
            bend = [("loResSpine3", (1, 0, 0), 4), ("head1_neck", (1, 0, 0), 2 + 4 * k), ("head1_head", (1, 0, 0), 4)]
            jaw = F.SHUT + 34 * k
    else:
        u = t - B0
        cam = F.CAM2
        ro = sm(u / .1) * (1 - sm((u - 1.5) / .1))
        tf = 127.
        lo = mix(16, 22, ro)
        bend = [("loResSpine2", (1, 0, 0), lo * .35), ("loResSpine3", (1, 0, 0), lo * .35), ("head1_neck", (1, 0, 0), lo * .55 + 1.6 * ro * math.sin(t * 47)), ("head1_head", (1, 0, 0), -lo * .9 - 14 * ro), ("head1_head", (0, 1, 0), 15 * sm((u - 1.85) / .25) * (1 - sm((u - 2.5) / .4)))]
        jaw = mix(F.SHUT, 6 + 3 * math.sin(t * 61), ro)
        lean = 7 * ro + 1.5 * ro * math.sin(t * 50)
        up = sm((u - 1.15) / .22) * (1 - sm((u - 2.1) / .25))       # one moment, please
        right = right.lerp(V((-.34, -.16, 1.78)), up)
        k = sm((u - 2.2) / .7)
        my = MY + math.pi * (1 - k)
        w, wf = .6 * math.sin(math.pi * c01((u - 2.2) / .75)), u * 26
        head = mix(10, -10, k)
        right = right.lerp(V((-.16, -.27, 1.12)), k)
    for d, e in LAMPS:
        d.energy = e * mix(.012, 1, lit)
    BG.default_value = .25 * mix(.08, 1, lit)
    T["root"].location, T["root"].rotation_euler.z = tp, ty
    rt.apply(at(TR, tf - 1), bend + [("Jaw", (1, 0, 0), jaw)])
    for b in rt.P:
        if "tongue_00" in b.name:
            b.scale = (max(.02, 1 - sm(-jaw / 16)),) * 3
    M["root"].location, M["root"].rotation_euler.z = MP, my
    x, y = at(IDLE, 97 + 7 * math.sin(t * .8), True), at(WALK, wf, True)
    P = {n: (x[n][0].slerp(y[n][0], w), x[n][1]) for n in x}
    rm.apply(P, [("Spine_", (1, 0, 0), lean), ("Neck", (1, 0, 0), head * .4), ("Head_", (1, 0, 0), head * .6)])
    set_ik(1., left, right)
    if a:
        right = V((-.1, -.33, 1.24)) + V((.018 * math.sin(t * 23), 0, .014 * math.sin(t * 31)))
        set_ik(1., left, right)
    Z.hold(M, 16 if a else -32)
    M["stift"].hide_render = False
    for o in [zet] + list(zet.children):
        o.hide_render = True
    bpy.context.view_layer.update()
    for e, p in EYES:
        e.location = T["arm"].matrix_world @ hb.matrix @ p
        e.hide_render = lit > .5
    j = .004 * math.sin(t * 7)
    Z.look(O["cam"], cam[0], V(cam[1]) + V((j, 0, j)), cam[2])
    O["ir"].location = V(cam[0]) + V((0, .1, .12))
    O["ir"].rotation_euler = O["cam"].rotation_euler
    bpy.context.view_layer.update()


if __name__ == "__main__":
    out, k, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    eyes()
    test = len(sys.argv) > 4
    S.render.threads_mode, S.render.threads = "FIXED", 2
    S.cycles.samples = 10 if test else 12
    S.render.resolution_percentage = 62 if test else 100
    L = [(f"v{i:02d}", float(x)) for i, x in enumerate(sys.argv[4].split(","))] if test else [(f"{i:05d}", i / 15) for i in range(round(END * 15))]
    for name, t in L[k::n]:
        p = out / f"{name}.png"
        if p.exists() and not test:
            continue
        frame(t)
        S.render.filepath = str(out / f"tmp{k}.png")
        bpy.ops.render.render(write_still=True)
        os.replace(out / f"tmp{k}.png", p)
        print("BILD", name, t, flush=True)
