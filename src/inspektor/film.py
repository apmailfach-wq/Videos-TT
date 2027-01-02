"""Episode 1, all movement. film.py <out dir> <worker> <workers> [t,t,t]: renders frames (15 per second)."""
import math, os, sys, time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Quaternion as Q, Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parent))
import szene as Z

FPS, END = 15, 15.0
CUT = dict(B=2.6, C=6.0, D=8.4, E=10.5, F=12.2)
rad = math.radians
c01 = lambda x: max(0., min(1., x))
sm = lambda x: (lambda k: k * k * (3 - 2 * k))(c01(x))
mix = lambda a, b, k: a + (b - a) * k
O = Z.build()
S, M, T = O["S"], O["man"], O["trex"]
X, xn = Z.load("xbot")
xa = next(o for o in xn if o.type == "ARMATURE")
walk = next(a for a in bpy.data.actions if a.name.startswith("walk"))


class Rig:
    """Own forward kinematics for rotations, so that poses can be mixed and bent."""
    def __init__(s, root, arm):
        s.root, s.arm, s.P = root, arm, list(arm.pose.bones)
        bpy.context.view_layer.update()
        s.A = (root.matrix_world.inverted() @ arm.matrix_world).to_quaternion()
        s.R = {b.name: b.bone.matrix_local.to_quaternion() for b in s.P}
        s.up = {b.name: b.parent.name if b.parent else None for b in s.P}
        for b in s.P:
            b.rotation_mode = "QUATERNION"

    def sample(s):
        return {b.name: (b.matrix_basis.to_quaternion(), b.location.copy()) for b in s.P}

    def find(s, k):
        return next(b.name for b in s.P if k in b.name)

    def apply(s, pose, bend=()):
        """bend: (bone, axis in root space, degrees); children follow."""
        G = {}
        B = {}
        for k, ax, d in bend:
            B.setdefault(s.find(k), []).append(s.A.inverted() @ Q(V(ax), rad(d)) @ s.A)
        for b in s.P:
            n, u = b.name, s.up[b.name]
            pre = (G[u] @ s.R[u].inverted() if u else Q()) @ s.R[n]
            g = pre @ pose[n][0]
            for r in B.get(n, ()):
                g = r @ g
            G[n] = g
            b.rotation_quaternion = pre.inverted() @ g
            b.location = pose[n][1]


rm, rt, rx = Rig(M["root"], M["arm"]), Rig(T["root"], T["arm"]), Rig(X, xa)


def strip(rig, act, a, b, step=1.):
    ad = rig.arm.animation_data
    ad.action = act
    if ad.action_slot is None and len(act.slots):
        ad.action_slot = act.slots[0]
    L = []
    f = a
    while f <= b + 1e-6:
        S.frame_set(int(f), subframe=f - int(f))
        L.append(rig.sample() if rig is not rx else {p.name: p.matrix.to_quaternion() for p in rig.P})
        f += step
    ad.action = None
    return L


def at(L, x, loop=False):
    n = len(L)
    x = x % (n - 1) if loop else max(0, min(n - 1.001, x))
    i = int(x)
    k = x - i
    return {b: (p[0].slerp(L[i + 1][b][0], k), p[1].lerp(L[i + 1][b][1], k)) for b, p in L[i].items()}


IDLE, TR = strip(rm, M["act"], 0, 225), strip(rt, T["act"], 1, 246)
WX = strip(rx, walk, 0, 23.2, 23.2 / 24)
WALK = []
for g in WX:                                               # mixamo walk onto the man
    D = {n.split(":")[1]: rx.A @ q @ rx.R[n].inverted() @ rx.A.inverted() for n, q in g.items()}
    G, p = {}, {}
    for b in rm.P:
        n, u = b.name, rm.up[b.name]
        k = n.split(":")[-1].rsplit("_", 1)[0]
        pre = (G[u] @ rm.R[u].inverted() if u else Q()) @ rm.R[n]
        G[n] = rm.A.inverted() @ D[k] @ rm.A @ rm.R[n] if k in D else pre
        p[n] = (pre.inverted() @ G[n], IDLE[0][n][1])
    WALK.append(p)
for o in [X] + xn:
    o.hide_render = True

# ---- ticket; it sticks to the snout: a point of the skull in the rest pose
me = T["mesh"]
hb = T["arm"].pose.bones[rt.find("head1_head")]
gi = me.vertex_groups[hb.name].index
rel = T["arm"].matrix_world.inverted() @ me.matrix_world
for b in rt.P:
    b.matrix_basis = Matrix()
bpy.context.view_layer.update()
sk = [(T["root"].matrix_world.inverted() @ me.matrix_world @ v.co, v.co) for v in me.data.vertices if any(g.group == gi and g.weight > .8 for g in v.groups)]
front = min(p.y for p, _ in sk)
near = [q for q in sk if front + 22 < q[0].y < front + 60]
zm = sum(q[0].z for q in near) / len(near)
tip = max((q for q in near if q[0].z > zm), key=lambda q: q[0].x)     # side of the snout that camera 2 sees
SNOUT = hb.bone.matrix_local.inverted() @ rel @ tip[1]
zet = Z.box((.26, .36, .004), (0, 0, 0), Z.mat("zettel", (.95, .93, .6), .8, emit=.12))
bpy.ops.object.select_all(action="DESELECT")
zet.select_set(True)
bpy.ops.object.transform_apply(scale=True)
SHUT = -44
for w_, h_, y_, c_ in ((.26, .07, .145, (.75, .03, .02)), (.2, .018, .06, (.03, .03, .03)), (.2, .018, .015, (.03, .03, .03)), (.14, .018, -.03, (.03, .03, .03)), (.11, .05, -.11, (.75, .03, .02))):
    for z_ in (.003, -.003):
        Z.box((w_, h_, .002), (0 if w_ != .14 else -.03, y_, z_), Z.mat("druck", c_, .8), parent=zet)
MP, MY = V((-2.05, .15, 0)), rad(128)                     # where he stands
TP, TY = V((2.55, 3.55, 0)), rad(-52)
CAM4 = ((-5.6, -7.4, 5.2), (.0, 1.2, 2.05), 29)
CAM2 = ((2.5, -4.3, 2.5), (-1.35, .75, 1.6), 28)


def snout():
    return T["arm"].matrix_world @ hb.matrix @ SNOUT


def set_ik(w, left, right):
    for s_, p in (("Left", left), ("Right", right)):
        Z.reach(M, s_, p).influence = w


def frame(t):
    i = M["arm"]
    shot = "A"
    for k, v in CUT.items():
        if t >= v:
            shot = k
    sway = math.sin(t * 1.9)
    mp, my, w, wf, lean, head, hy = MP.copy(), MY, 0., 0., 0., 0., 0.
    left, right, ik = V((.1, -.33, 1.13)), V((-.13, -.3, 1.18)), 1.
    tp, ty, tf, bend, jaw = TP.copy(), TY, 120., [], 0.
    paper = None
    cam = CAM4
    scr = V((.018 * math.sin(t * 23), 0, .014 * math.sin(t * 31)))
    if shot == "A":
        st = V((-2.95, -2.0, 0))
        mp = MP.lerp(st, c01((CUT["B"] - .2 - t) / (CUT["B"] - .2)))
        d = MP - st
        my = mix(MY, math.atan2(d.x, -d.y), sm((CUT["B"] - .05 - t) / .5))
        w = sm((CUT["B"] + .05 - t) / .4)
        wf = t * 17.5
        head = -14 * sm((t - 1.2) / .6)
        right = V((-.25, -.05, .88))
        tf = np.interp(t, [0, .9, 1.7, 2.6], [62, 72, 79, 84])
        bend = [("head1_neck", (1, 0, 0), 1.2 * math.sin(t * 46) * (t < 1.8))]
        jaw = 3 * math.sin(t * 40) * (t < 1.8) - 20 * sm((t - 1.8) / .5)
    elif shot == "B":
        u = t - CUT["B"]
        ro = sm(u / .18) * (1 - sm((u - 1.45) / .3))      # roar right into his face
        tf = np.interp(u, [0, .4, 1.5, 2.1, 3.4], [116, 123, 127, 129, 131])
        lo = mix(14, 24, ro) + 9 * sm((u - 2.2) / .6)
        bend = [("loResSpine2", (1, 0, 0), lo * .35), ("loResSpine3", (1, 0, 0), lo * .35), ("head1_neck", (1, 0, 0), lo * .55 + 1.3 * ro * math.sin(t * 47)), ("head1_head", (1, 0, 0), -lo * .9 - 14 * ro + 20 * sm((u - 2.2) / .6))]
        jaw = 6 * ro + 2.5 * ro * math.sin(t * 61) + SHUT * (1 - ro)
        lean = -9 * ro + 1.5 * ro * math.sin(t * 50)
        head = -10 * (1 - sm((u - 2.2) / .5)) + 12 * sm((u - 2.35) / .3) * (1 - sm((u - 3.0) / .25))
        pt = sm((u - 1.95) / .35)                          # points at the symbol on the ground
        right = V((-.16, -.27, 1.12)).lerp(V((-.2, -.56 - .035 * math.sin(u * 15) * pt, .93 + .05 * math.sin(u * 15))), pt)
        cam = CAM2
    elif shot == "C":
        u = t - CUT["C"]
        tf = 127 + 3 * math.sin(u * 1.2)
        dn = sm(u / .7)                                    # it looks down at the symbol, caught
        bend = [("loResSpine3", (1, 0, 0), 7 * dn), ("head1_neck", (1, 0, 0), 9 * dn), ("head1_head", (1, 0, 0), 12 * dn), ("head1_neck", (0, 0, 1), 9 * math.sin(u * 2.6) * dn)]
        jaw = SHUT
        head = 10
        right = V((-.02, -.36, 1.15)) + scr
    elif shot == "D":
        u = t - CUT["D"]
        tf = 129
        rec = sm((u - .98) / .08) * (1 - sm((u - 1.15) / .5))
        lo = 30 - 7 * rec
        bend = [("loResSpine2", (1, 0, 0), lo * .35), ("loResSpine3", (1, 0, 0), lo * .35), ("head1_neck", (1, 0, 0), lo * .55), ("head1_head", (1, 0, 0), -lo * .5), ("head1_head", (0, 1, 0), 13 * sm((u - 1.45) / .25))]
        jaw = SHUT
        cam = CAM2
        tp = TP + V((.05, -.95, 0))
        paper = "hand" if u < 1.0 else "nose"
        if u < .25:
            paper = None
    elif shot == "E":
        u = t - CUT["E"]
        ty = rad(-52 + 168)
        tp = V((3.1, 3.4, 0)) + V((math.sin(ty), -math.cos(ty), 0)) * (2.2 * u)
        tf = 1 + (u * 13 + 6) % 35
        bend = [("loResSpine3", (1, 0, 0), 12), ("head1_neck", (1, 0, 0), 20), ("tail1_Joint1", (1, 0, 0), -9)]
        jaw = SHUT
        paper = "nose"
        right = V((-.02, -.36, 1.15)) + scr * (u < 1.0)
        head = 8 - 14 * sm((u - .9) / .3)
    else:
        u = t - CUT["F"]
        k = sm((u - .15) / .75)
        c = V(CAM4[0]) - MP
        goal = math.atan2(c.x, -c.y)
        my = mix(MY, goal, k)
        w = .55 * math.sin(math.pi * c01((u - .1) / .85))
        wf = u * 26
        head = mix(-4, -27, sm((u - .55) / .4)) + 30 * sm((u - 1.45) / .25) * (1 - sm((u - 2.25) / .2))
        wr = sm((u - 1.5) / .2)
        hy = -26 * k * (1 - sm((u - 1.45) / .25) + sm((u - 2.25) / .2))        # eyes into the lens
        right = V((-.2, -.27, 1.18)).lerp(V((-.1, -.33, 1.24)) + scr, wr)
        tp = V((60, 60, 0))
        z = sm((u - .5) / .9)
        cam = (CAM4[0], tuple(V(CAM4[1]).lerp(MP + V((0, 0, 1.47)), z)), mix(30, 128, z))
    # T-Rex
    T["root"].location, T["root"].rotation_euler.z = tp, ty
    rt.apply(at(TR, tf - 1), list(bend) + [("Jaw", (1, 0, 0), jaw)])
    for b in rt.P:
        if "tongue_00" in b.name:
            b.scale = (max(.02, 1 - sm(-jaw / 16)),) * 3
    bpy.context.view_layer.update()
    # the man
    M["root"].location, M["root"].rotation_euler.z = mp, my
    bpy.context.view_layer.update()
    a, b = at(IDLE, 97 + 7 * math.sin(t * .8), True), at(WALK, wf, True)
    P = {n: (a[n][0].slerp(b[n][0], w), a[n][1]) for n in a}
    P = {n: (IDLE[0][n][0].slerp(q[0], .5) if w < .01 and any(k in n for k in ("Spine", "Neck", "Head")) else q[0], q[1]) for n, q in P.items()}
    if shot == "D":
        u = t - CUT["D"]
        g = M["root"].matrix_world.inverted() @ snout() * .68
        back = V((-.16, -.3, 1.25))
        right = V((-.02, -.33, 1.18)).lerp(back, sm(u / .3)).lerp(g + V((0, .06, .0)), sm((u - .72) / .25)).lerp(back + V((0, 0, -.2)), sm((u - 1.18) / .4))
        lean = 9 * sm((u - .7) / .25) * (1 - sm((u - 1.2) / .4))
    rm.apply(P, [("Spine_", (1, 0, 0), lean), ("Neck", (1, 0, 0), head * .4), ("Head_", (1, 0, 0), head * .6), ("Head_", (0, 0, 1), hy), ("Spine2", (0, 0, 1), 1.5 * sway)])
    set_ik(ik, left, right)
    Z.hold(M, 16 if shot == "F" else -32)
    M["stift"].hide_render = paper == "hand"
    for o in [zet] + list(zet.children):
        o.hide_render = paper is None
    if paper == "hand":
        h = next(p for p in i.pose.bones if p.name.startswith("mixamorig:RightHand_"))
        zet.matrix_world = Matrix.Translation(i.matrix_world @ h.tail + V((0, 0, .07))) @ Matrix.Rotation(my, 4, "Z") @ Matrix.Rotation(rad(70 + 12 * math.sin(t * 20)), 4, "X")
    elif paper == "nose":
        zet.matrix_world = Matrix.Translation(snout() + Matrix.Rotation(ty, 3, "Z") @ V((.15, -.03, .09))) @ Matrix.Rotation(ty - .5, 4, "Z") @ Matrix.Rotation(rad(58), 4, "Y") @ Matrix.Rotation(1.35, 4, "Z")
    j = .004 * math.sin(t * 7)
    Z.look(O["cam"], cam[0], V(cam[1]) + V((j, 0, j)), cam[2])
    O["ir"].location = V(cam[0]) + V((0, .1, .12))
    O["ir"].rotation_euler = O["cam"].rotation_euler
    bpy.context.view_layer.update()


if __name__ == "__main__":
    out, k, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    S.render.threads_mode, S.render.threads = "FIXED", 2
    test = len(sys.argv) > 4
    S.cycles.samples = 10 if test else 12
    if test:
        S.render.resolution_percentage = 62
    L = [(f"v{i:02d}", float(x)) for i, x in enumerate(sys.argv[4].split(","))] if test else [(f"{i:05d}", i / FPS) for i in range(int(END * FPS))]
    for name, t in L[k::n]:
        p = out / f"{name}.png"
        if p.exists() and not test:
            continue
        q = time.time()
        frame(t)
        S.render.filepath = str(out / f"tmp{k}.png")
        bpy.ops.render.render(write_still=True)
        os.replace(out / f"tmp{k}.png", p)
        print("BILD", name, t, round(time.time() - q, 1), [round(x, 2) for x in snout()], flush=True)
