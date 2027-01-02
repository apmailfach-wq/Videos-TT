import math, sys, time
import bpy
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import szene as Z
out, n, f, view = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
O = Z.build(); S = O["S"]; M, T = O["man"], O["trex"]
M["root"].location = (-1.3, -.3, 0); M["root"].rotation_euler.z = math.radians(118)
T["root"].location = (2.5, 3.5, 0); T["root"].rotation_euler.z = math.radians(-50)
Z.reach(M, "Left", (.1, -.34, 1.12)); Z.reach(M, "Right", (-.13, -.3, 1.16))
S.cycles.samples = n; S.render.threads_mode = "FIXED"; S.render.threads = 2
S.frame_set(f); Z.hold(M)
a = M["arm"]
if view == "nah":
    print({b.name[10:]: tuple(round(x, 2) for x in M["root"].matrix_world.inverted() @ a.matrix_world @ b.tail * .68) for b in a.pose.bones if any(k in b.name for k in ("ForeArm", "Head_", "LeftHand_"))})
    Z.look(O["cam"], (.9, -1.9, 2.1), (-1.25, -.25, 1.05), 34); S.render.resolution_y = 720
else:
    Z.look(O["cam"], (-5.6, -7.4, 5.2), (.1, 1.0, 1.95), 30); O["ir"].location = (-5.6, -7.2, 5.3)
t = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print("SEC", time.time() - t)
