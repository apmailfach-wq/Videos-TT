"""The Inspector, episode 1: a car park at night, filmed by a surveillance camera. Blender (bpy) + Cycles.
build() returns the objects; models and textures live in build/insp (sources: README.md)."""
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector as V

B = Path(__file__).resolve().parents[2] / "build" / "insp"
TREX, MAN, CAR = "c0fb01a0e2a1425188cf246dcdd9e94c", "8347f5cd40574e578d7c88d9efbb92dd", "67c84e4d30ae42fda22c0a0c7526df26"


def mat(name, col, rough=.6, metal=0., emit=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1)
        p.inputs["Emission Strength"].default_value = emit
    return m


def pbr(name, asset, rep, wet=False, tint=1.):
    m = mat(name, (1, 1, 1))
    t, L = m.node_tree.nodes, m.node_tree.links
    p = t["Principled BSDF"]
    co, mp = t.new("ShaderNodeTexCoord"), t.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / rep,) * 3
    L.new(co.outputs["Object"], mp.inputs[0])
    im = {}
    for k in ("Diffuse", "nor_gl", "Rough"):
        q = im[k] = t.new("ShaderNodeTexImage")
        q.image = bpy.data.images.load(str(B / "tex" / f"{asset}_{k}.jpg"))
        q.projection, q.projection_blend = "BOX", .2
        if k != "Diffuse":
            q.image.colorspace_settings.name = "Non-Color"
        L.new(mp.outputs[0], q.inputs[0])
    g = t.new("ShaderNodeMixRGB")
    g.blend_type = "MULTIPLY"
    g.inputs[0].default_value = 1
    g.inputs[2].default_value = (tint,) * 3 + (1,)
    L.new(im["Diffuse"].outputs[0], g.inputs[1])
    L.new(g.outputs[0], p.inputs["Base Color"])
    n = t.new("ShaderNodeNormalMap")
    L.new(im["nor_gl"].outputs[0], n.inputs["Color"])
    L.new(n.outputs[0], p.inputs["Normal"])
    if wet:                                               # damp asphalt with puddles
        z, r = t.new("ShaderNodeTexNoise"), t.new("ShaderNodeMapRange")
        z.inputs["Scale"].default_value = .35
        z.inputs["Detail"].default_value = 5
        L.new(co.outputs["Object"], z.inputs["Vector"])
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = .47, .58
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .07, .62
        L.new(z.outputs["Fac"], r.inputs["Value"])
        L.new(r.outputs[0], p.inputs["Roughness"])
        s = t.new("ShaderNodeMapRange")
        s.inputs["From Min"].default_value, s.inputs["From Max"].default_value = .47, .55
        s.inputs["To Min"].default_value = .1
        L.new(z.outputs["Fac"], s.inputs["Value"])
        L.new(s.outputs[0], n.inputs["Strength"])
    else:
        L.new(im["Rough"].outputs[0], p.inputs["Roughness"])
    return m


def load(uid):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(B / "mod" / f"{uid}.glb"))
    new = [o for o in bpy.data.objects if o not in old]
    for o in [o for o in new if o.name.startswith("Icosphere")]:
        new.remove(o)
        bpy.data.objects.remove(o)
    r = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(r)
    for o in new:
        if o.parent is None:
            o.parent = r
    return r, new


def box(size, at, m, rot=0., parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale, o.location, o.rotation_euler = size, at, (0, 0, rot)
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def rest_z(o):
    """Height in the rest pose as an attribute, for sharp borders in the material."""
    a = o.data.attributes.new("rz", "FLOAT", "POINT")
    Z = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    a.data.foreach_set("value", Z)
    return Z


def bands(m, edges, col, emit=0., rough=.4):
    """Paint col where rz lies in one of the ranges."""
    t, L = m.node_tree.nodes, m.node_tree.links
    p = t["Principled BSDF"]
    a = t.new("ShaderNodeAttribute")
    a.attribute_name = "rz"
    s = None
    for lo, hi in edges:
        c = t.new("ShaderNodeMath")
        c.operation = "COMPARE"
        c.inputs[1].default_value, c.inputs[2].default_value = (lo + hi) / 2, (hi - lo) / 2
        L.new(a.outputs["Fac"], c.inputs[0])
        if s:
            d = t.new("ShaderNodeMath")
            d.operation = "MAXIMUM"
            L.new(s, d.inputs[0])
            L.new(c.outputs[0], d.inputs[1])
            s = d.outputs[0]
        else:
            s = c.outputs[0]
    b = p.inputs["Base Color"]
    x = t.new("ShaderNodeMixRGB")
    if b.links:
        L.new(b.links[0].from_socket, x.inputs[1])
    else:
        x.inputs[1].default_value = b.default_value
    x.inputs[2].default_value = (*col, 1)
    L.new(s, x.inputs[0])
    L.new(x.outputs[0], b)
    if emit:
        e = t.new("ShaderNodeMath")
        e.operation = "MULTIPLY"
        e.inputs[1].default_value = emit
        L.new(s, e.inputs[0])
        L.new(e.outputs[0], p.inputs["Emission Strength"])
        p.inputs["Emission Color"].default_value = (*col, 1)


def man():
    r, new = load(MAN)
    arm = next(o for o in new if o.type == "ARMATURE")
    k = {o.name.split(".")[0]: o for o in new if o.type == "MESH"}
    act = arm.animation_data.action
    slot = arm.animation_data.action_slot
    top, body = k["Object_91"], k["Object_93"]
    rest_z(body)
    bands(body.data.materials[0], [(-1, .17)], (.012, .011, .01), rough=.5)        # shoes
    # the vest: the torso part of the jacket, a little larger
    bpy.context.view_layer.update()
    Z = rest_z(top)
    v = top.copy()
    v.data = top.data.copy()
    bpy.context.scene.collection.objects.link(v)
    G = {g.index: g.name for g in v.vertex_groups}
    keep = []
    for q in v.data.vertices:
        w = sum(g.weight for g in q.groups if any(s in G[g.group] for s in ("Spine", "Hips", "Neck")))
        keep.append(w > .42)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(v.data)
    bm.verts.ensure_lookup_table()
    for q in bm.verts:
        q.co += q.normal * .022 / v.matrix_world.to_scale().x
    bmesh.ops.delete(bm, geom=[q for q in bm.verts if not keep[q.index]], context="VERTS")
    bm.to_mesh(v.data)
    bm.free()
    lo, hi = min(Z), max(Z)
    m = mat("vest", (1., .13, .008), .7, emit=0)
    v.data.materials.clear()
    v.data.materials.append(m)
    bands(m, [(lo + .2, lo + .285), (lo + .42, lo + .505)], (.82, .84, .8), emit=.55)
    d = v.modifiers.new("dick", "SOLIDIFY")
    d.thickness = .01
    r.scale = (.68,) * 3
    return dict(root=r, arm=arm, act=act, slot=slot, vest=v, top=top)


def trex():
    r, new = load(TREX)
    arm = next(o for o in new if o.type == "ARMATURE")
    m = next(o for o in new if o.type == "MESH")
    r.scale = (.0088,) * 3
    p = m.data.materials[0].node_tree.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = .5
    return dict(root=r, arm=arm, mesh=m, act=arm.animation_data.action)


def cars():
    r, new = load(CAR)
    r.scale = (.77,) * 3
    bpy.context.view_layer.update()
    low = min((o.matrix_world @ V(c)).z for o in new if o.type == "MESH" for c in o.bound_box)
    hub = bpy.data.objects.new("car", None)
    bpy.context.scene.collection.objects.link(hub)
    r.parent = hub
    r.location.z = -low
    return hub, [r] + new


def copy_tree(hub, parts, at, rot, tint):
    M = {}
    for o in [hub] + parts:
        c = o.copy()
        M[o] = c
        bpy.context.scene.collection.objects.link(c)
    for o, c in M.items():
        if o.parent in M:
            c.parent = M[o.parent]
            c.matrix_parent_inverse = o.matrix_parent_inverse
        for s in c.material_slots:
            if s.material and s.material.name.startswith("Material") and tint:
                s.link = "OBJECT"
                m = s.material = o.data.materials[0].copy()
                t, L = m.node_tree.nodes, m.node_tree.links
                b = t["Principled BSDF"].inputs["Base Color"]
                h = t.new("ShaderNodeMixRGB")
                h.blend_type, h.inputs[0].default_value, h.inputs[2].default_value = "MULTIPLY", 1, (*tint, 1)
                if b.links:
                    L.new(b.links[0].from_socket, h.inputs[1])
                L.new(h.outputs[0], b)
    M[hub].location, M[hub].rotation_euler = (*at, 0), (0, 0, rot)
    return M[hub]


def decal(path, w, h, at, rot):
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object
    o.scale, o.location, o.rotation_euler = (w, h, 1), (*at, .006), (0, 0, rot)
    m = mat("decal", (.62, .62, .6), .7)
    t, L = m.node_tree.nodes, m.node_tree.links
    i = t.new("ShaderNodeTexImage")
    i.image = bpy.data.images.load(str(path))
    L.new(i.outputs["Alpha"], t["Principled BSDF"].inputs["Alpha"])
    o.data.materials.append(m)
    return o


def paint():
    """Worn road paint: bay lines and the wheelchair symbol (own drawing)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    rg = np.random.default_rng(3)

    def worn(a):
        n = np.asarray(Image.fromarray((rg.random((a.height // 6, a.width // 6)) * 255).astype("u1")).resize(a.size, 3).filter(ImageFilter.GaussianBlur(2)), float) / 255
        f = np.asarray(Image.fromarray((rg.random((a.height, a.width)) * 255).astype("u1")).filter(ImageFilter.GaussianBlur(1)), float) / 255
        A = np.asarray(a, float) / 255 * np.clip((n * .6 + f * .6 - .36) * 6, 0, 1) * .9
        return Image.merge("RGBA", [Image.new("L", a.size, 255)] * 3 + [Image.fromarray((A * 255).astype("u1"))])
    a = Image.new("L", (600, 700))
    d = ImageDraw.Draw(a)
    d.ellipse((225, 40, 305, 120), fill=255)
    d.line([(265, 150), (280, 340), (420, 340), (475, 520)], fill=255, width=46, joint="curve")
    d.line([(272, 225), (400, 225)], fill=255, width=40)
    d.line([(470, 515), (530, 495)], fill=255, width=40)
    d.arc((110, 260, 420, 570), 20, 262, fill=255, width=40)
    a.save(B / "tex" / "roll0.png")
    worn(a).save(B / "tex" / "roll.png")
    worn(Image.new("L", (60, 1400), 255)).save(B / "tex" / "linie.png")


def sign():
    """Parking sign with the wheelchair symbol."""
    from PIL import Image
    a = Image.open(B / "tex" / "roll0.png").resize((360, 420))
    im = Image.new("RGB", (512, 512), (12, 62, 150))
    im.paste((245, 245, 245), (76, 46), a)
    im.save(B / "tex" / "schild.png")
    m = mat("schild", (1, 1, 1), .35)
    i = m.node_tree.nodes.new("ShaderNodeTexImage")
    i.image = bpy.data.images.load(str(B / "tex" / "schild.png"))
    p = m.node_tree.nodes["Principled BSDF"]
    m.node_tree.links.new(i.outputs[0], p.inputs["Base Color"])
    m.node_tree.links.new(i.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = .25
    grey = mat("mast", (.35, .36, .37), .35, .8)
    bpy.ops.mesh.primitive_cylinder_add(radius=.035, depth=2.7, location=(-.35, 5.1, 1.35))
    bpy.context.object.data.materials.append(grey)
    box((.74, .02, .74), (-.35, 5.07, 2.35), grey, -.25)
    bpy.ops.mesh.primitive_plane_add(size=.7, location=(-.355, 5.045, 2.35), rotation=(math.pi / 2, 0, -.25))
    bpy.context.object.data.materials.append(m)


def lamp(at, power, col, size=.25, aim=None, spot=None, blend=.5):
    L = bpy.data.lights.new("l", "SPOT" if spot else "POINT")
    L.energy, L.color, L.shadow_soft_size = power, col, size
    if spot:
        L.spot_size, L.spot_blend = math.radians(spot), blend
    o = bpy.data.objects.new("l", L)
    o.location = at
    if aim:
        o.rotation_euler = (V(aim) - V(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def look(cam, at, to, lens):
    cam.location = at
    cam.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens


def reach(M, side, w, pole=(0, 0, 0)):
    """Put one wrist at w, given in the man's own space (x to his left, -y forward, metres)."""
    a = M["arm"]
    b = next(p for p in a.pose.bones if p.name.startswith(f"mixamorig:{side}ForeArm"))
    c = b.constraints.get("IK")
    if not c:
        c = b.constraints.new("IK")
        c.name, c.chain_count = "IK", 2
        for n in ("t", "p"):
            e = bpy.data.objects.new(f"{side}{n}", None)
            bpy.context.scene.collection.objects.link(e)
            e.parent = M["root"]
            M[side + n] = e
        c.target, c.pole_target = M[side + "t"], None
    M[side + "t"].location = V(w) / .68
    return c


def board(M):
    """Clipboard in the left hand, pen in the right one."""
    g = bpy.data.objects.new("brett", None)
    bpy.context.scene.collection.objects.link(g)
    box((.24, .33, .008), (0, 0, 0), mat("brett", (.16, .075, .03), .5), parent=g)
    box((.205, .28, .006), (0, -.01, .008), mat("papier", (.82, .82, .78), .8), parent=g)
    box((.1, .03, .02), (0, .15, .012), mat("klemme", (.7, .7, .7), .25, 1), parent=g)
    p = bpy.data.objects.new("stift", None)
    bpy.context.scene.collection.objects.link(p)
    box((.011, .011, .15), (0, 0, .03), mat("stift", (.02, .03, .2), .3), parent=p)
    M["brett"], M["stift"] = g, p


def hold(M, tilt=-32):
    """Board lies on the left forearm/hand, pen sits in the right hand. Call after every frame change."""
    bpy.context.view_layer.update()
    a = M["arm"]
    H = {s: a.matrix_world @ next(p for p in a.pose.bones if p.name.startswith(f"mixamorig:{s}Hand_")).tail for s in ("Left", "Right")}
    w = M["root"].rotation_euler.z
    M["brett"].matrix_world = Matrix.Translation(H["Left"] + Matrix.Rotation(w, 3, "Z") @ V((-.07, -.05, .035))) @ Matrix.Rotation(w + math.pi, 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
    M["stift"].matrix_world = Matrix.Translation(H["Right"]) @ Matrix.Rotation(w, 4, "Z") @ Matrix.Rotation(.5, 4, "X")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    O = dict(S=S)
    paint()
    bpy.ops.mesh.primitive_plane_add(size=90)
    bpy.context.object.data.materials.append(pbr("boden", "asphalt_02", 3.2, wet=True, tint=.6))
    wall = pbr("wand", "concrete_wall_008", 4, tint=.55)
    box((90, .4, 11), (-8, 15, 5.5), wall)
    box((90, 1.1, .35), (-8, 14.6, 11.1), mat("dach", (.05, .05, .055), .6))
    door = mat("tor", (.12, .13, .14), .45, .6)
    for i in range(16):                                   # roller door
        for x in (-5, -11.5, -17):
            box((3.6, .08, .17), (x, 14.76, .12 + i * .2), door)
    for x in (-8.2, -14.2):                               # wall lamps
        box((.35, .2, .14), (x, 14.7, 3.9), mat("leuchte", (1, .9, .7), emit=14))
        lamp((x, 14.3, 3.7), 90, (1, .85, .6), .1)
    box((90, .35, .16), (-8, 13.4, .08), mat("bord", (.3, .3, .3), .9))
    for x in (-7.6, -4.9, -2.2, .5, 3.2, 5.9, 8.6):       # parking bays
        decal(B / "tex" / "linie.png", .12, 5, (x, 10.6), 0)
    for x in (-1.5, 2.6):
        decal(B / "tex" / "linie.png", .13, 5.6, (x, 2.6), 0)
    decal(B / "tex" / "roll.png", 2.1, 2.5, (.35, 1.75), 0)
    sign()
    hub, parts = cars()
    hub.location, hub.rotation_euler = (-6.3, 10.4, 0), (0, 0, .03)
    copy_tree(hub, parts, (4.6, 10.7), math.pi - .04, (.75, .35, .3))
    copy_tree(hub, parts, (7.3, 10.3), .05, (.9, .9, .95))
    copy_tree(hub, parts, (-5.2, 3.2), .04, (.35, .38, .42))
    O["man"], O["trex"] = man(), trex()
    board(O["man"])
    W = bpy.data.worlds.new("w")
    S.world = W
    W.use_nodes = True
    t, L = W.node_tree.nodes, W.node_tree.links
    e = t.new("ShaderNodeTexEnvironment")
    e.image = bpy.data.images.load(str(B / "tex" / "night.hdr"))
    L.new(e.outputs[0], t["Background"].inputs[0])
    t["Background"].inputs[1].default_value = .25
    lamp((3.6, 5.5, 8.5), 2600, (1, .72, .42), .3, (1.5, 2, 0), 140, .6)            # street lamp
    lamp((-5, 14.1, 4.1), 160, (.8, .9, 1), .15)                                      # lamp over the door
    O["ir"] = lamp((-6.2, -8.4, 6.3), 900, (.9, .95, 1), .08, (0, 1, 1), 75, .8)     # light of the camera
    cam = O["cam"] = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    S.collection.objects.link(cam)
    S.camera = cam
    cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 24
    look(cam, (-6.2, -8.6, 6.2), (.6, 1.4, 1.75), 27)
    S.render.engine = "CYCLES"
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 5
    S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
    S.render.use_persistent_data = True
    S.render.resolution_x, S.render.resolution_y = 540, 960
    S.view_settings.view_transform = "AgX"
    S.render.image_settings.file_format = "PNG"
    return O
