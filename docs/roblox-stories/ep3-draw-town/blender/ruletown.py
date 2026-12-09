"""Rule Town EP3 — procedural Blender scene builder + shot animations.

Usage (Blender 4.x/5.x, or the `bpy` Python module):
    blender -b -P ruletown.py -- <shot 1-8> <out_dir> [--preview] [--save file.blend]
    python ruletown.py <shot> <out_dir>          (with `pip install bpy`)

Every shot is built from scratch so each can be rendered or opened separately.
Characters face -Y (toward the default camera side). 1 unit ~ one block.
"""
import math, random, sys, os
import bpy
from mathutils import Vector, Matrix, Euler

FPS = 24
SHOT_SECONDS = {1: 3.6, 2: 3.4, 3: 4.6, 4: 4.4, 5: 3.0, 6: 4.6, 7: 4.4, 8: 4.0}

# ---------------------------------------------------------------- basics
_mats = {}
def mat(name, rgb, rough=0.55, emit=None, strength=0.0):
    key = name
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    _mats[key] = m
    return m

def hexc(h):
    h = h.lstrip('#')
    srgb = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)

def box(name, size, loc=(0, 0, 0), material=None, pivot=None, parent=None, bevel=0.06):
    """Box of size (x,y,z). pivot: offset of the origin inside the box, e.g. (0,0,0.5)= top centre."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.data.transform(Matrix.Diagonal((*size, 1)))
    if pivot:
        o.data.transform(Matrix.Translation((-pivot[0]*size[0], -pivot[1]*size[1], -pivot[2]*size[2])))
    if bevel:
        mod = o.modifiers.new("bev", "BEVEL"); mod.width = min(bevel, min(size) * 0.3); mod.segments = 2
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    o.location = loc
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o

def key(o, f, loc=None, rot=None, scale=None, interp=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        o.scale = s; o.keyframe_insert("scale", frame=f)

def set_interp(o, kind="LINEAR"):
    ad = o.animation_data
    if ad and ad.action:
        try:
            curves = ad.action.fcurves
        except AttributeError:  # Blender 5 layered actions
            curves = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in curves:
            for kp in fc.keyframe_points:
                kp.interpolation = kind

def pop_in(o, f, size=1.0, dur=8):
    key(o, f - 1, scale=0.001)
    key(o, f, scale=0.001)
    key(o, f + int(dur * .6), scale=size * 1.2)
    key(o, f + dur, scale=size)

def vanish(o, f, dur=5):
    key(o, f, scale=o.scale[:])
    key(o, f + 2, scale=tuple(s * 1.2 for s in o.scale))
    key(o, f + dur, scale=0.001)

# ---------------------------------------------------------------- characters
SKIN = hexc("#ffcf9e")

def avatar(name, shirt, pants, loc=(0, 0, 0), face_rot=0, hair=None, hat=False, moustache=False, scale=1.0):
    root = empty(name, loc)
    root.rotation_euler = (0, 0, math.radians(face_rot))
    root.scale = (scale,) * 3
    ms, mp, msk = mat(name + "_shirt", shirt), mat(name + "_pants", pants), mat("skin", SKIN)
    black = mat("black", (0.01, 0.01, 0.01), 0.4)
    P = {"root": root}
    P["legL"] = box(name + "_legL", (0.95, 1, 2), (-0.5, 0, 2), mp, pivot=(0, 0, 0.5), parent=root)
    P["legR"] = box(name + "_legR", (0.95, 1, 2), (0.5, 0, 2), mp, pivot=(0, 0, 0.5), parent=root)
    P["torso"] = box(name + "_torso", (2, 1, 2), (0, 0, 3), ms, parent=root)
    P["armL"] = box(name + "_armL", (0.95, 1, 2), (-1.5, 0, 3.95), msk, pivot=(0, 0, 0.47), parent=root)
    P["armR"] = box(name + "_armR", (0.95, 1, 2), (1.5, 0, 3.95), msk, pivot=(0, 0, 0.47), parent=root)
    # sleeves
    for side, arm in (("L", P["armL"]), ("R", P["armR"])):
        box(name + "_sleeve" + side, (1.0, 1.05, 0.8), (0, 0, -0.4), ms, parent=arm, bevel=0.04)
    head = empty(name + "_head", (0, 0, 4.0), root)
    P["head"] = head
    box(name + "_headbox", (1.25, 1.2, 1.2), (0, 0, 0.62), msk, parent=head, bevel=0.15)
    P["eyeL"] = box(name + "_eyeL", (0.14, 0.05, 0.26), (-0.26, -0.61, 0.75), black, parent=head, bevel=0)
    P["eyeR"] = box(name + "_eyeR", (0.14, 0.05, 0.26), (0.26, -0.61, 0.75), black, parent=head, bevel=0)
    P["mouth"] = box(name + "_mouth", (0.42, 0.05, 0.08), (0, -0.61, 0.38), black, parent=head, bevel=0)
    if hair:
        box(name + "_hair", (1.35, 1.3, 0.9), (0, 0.05, 1.45), mat(name + "_hairm", hair), parent=head, bevel=0.1)
        box(name + "_hairback", (1.35, 0.35, 1.3), (0, 0.55, 0.85), mat(name + "_hairm", hair), parent=head, bevel=0.1)
    if hat:
        hm = mat("hat", (0.02, 0.02, 0.025), 0.35)
        hatroot = empty(name + "_hat", (0, 0, 1.22), head)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.95, depth=0.1, location=(0, 0, 0)); brim = bpy.context.active_object
        brim.data.materials.append(hm); brim.parent = hatroot; brim.location = (0, 0, 0.05)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=1.1, location=(0, 0, 0)); top = bpy.context.active_object
        top.data.materials.append(hm); top.parent = hatroot; top.location = (0, 0, 0.6)
        band = bpy.ops.mesh.primitive_cylinder_add(radius=0.62, depth=0.18); band = bpy.context.active_object
        band.data.materials.append(mat("hatband", hexc("#b3262e"))); band.parent = hatroot; band.location = (0, 0, 0.2)
        P["hat"] = hatroot
    if moustache:
        P["moustache"] = box(name + "_stache", (0.8, 0.12, 0.2), (0, -0.63, 0.5), mat("stache", hexc("#3b2414")), parent=head, bevel=0.05)
        P["mouth"].location.z = 0.3
    return P

def pose_arm(P, f, side, ang_x=0, ang_y=0):
    arm = P["arm" + side]
    key(arm, f, rot=(ang_x, ang_y, 0))

def walk(P, f0, f1, period=10, amp=35, bob=0.15):
    f = f0; s = 1
    while f <= f1:
        key(P["legL"], f, rot=(amp * s, 0, 0)); key(P["legR"], f, rot=(-amp * s, 0, 0))
        key(P["armL"], f, rot=(-amp * s, 0, 0)); key(P["armR"], f, rot=(amp * s, 0, 0))
        s = -s; f += period // 2

def laugh(P, f0, f1, period=6):
    torso_root = P["root"]
    base = torso_root.location.copy()
    f = f0; up = True
    while f <= f1:
        key(torso_root, f, loc=(base.x, base.y, base.z + (0.35 if up else 0)))
        key(P["head"], f, rot=(-18 if up else -5, 0, 0))
        up = not up; f += period // 2
    key(P["mouth"], f0, scale=(1, 1, 1)); key(P["mouth"], f0 + 2, scale=(1.1, 1, 4))

def scared_face(P, f):
    key(P["mouth"], f - 1, scale=(1, 1, 1)); key(P["mouth"], f + 2, scale=(0.7, 1, 4.5))
    key(P["eyeL"], f - 1, scale=(1, 1, 1)); key(P["eyeL"], f + 2, scale=(1.4, 1, 1.4))
    key(P["eyeR"], f - 1, scale=(1, 1, 1)); key(P["eyeR"], f + 2, scale=(1.4, 1, 1.4))

def happy_face(P, f):
    key(P["mouth"], f, scale=(1.3, 1, 2.2))

def blink(P, f):
    for e in ("eyeL", "eyeR"):
        key(P[e], f, scale=(1, 1, 1)); key(P[e], f + 2, scale=(1, 1, 0.1)); key(P[e], f + 4, scale=(1, 1, 1))

def paper(P, side="R", drawing_color=None):
    """Sheet of paper held up in front of the chest."""
    pm = mat("paper", (0.95, 0.95, 0.92), 0.8)
    sheet = box(P["root"].name + "_paper", (1.6, 0.05, 1.2), (0, -0.85, 3.3), pm, parent=P["root"], bevel=0)
    if drawing_color:
        box(P["root"].name + "_scribble", (0.9, 0.02, 0.5), (0, -0.04, 0), mat("ink" + str(drawing_color), drawing_color), parent=sheet, bevel=0)
    key(P["armL"], 1, rot=(-70, 0, 15)); key(P["armR"], 1, rot=(-70, 0, -15))
    return sheet

def spud(name="Spud", loc=(0, 0, 0)):
    root = empty(name, loc)
    pot = mat("potato", hexc("#b98a4e"), 0.8)
    spot = mat("potspot", hexc("#8a6334"), 0.9)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12)
    body = bpy.context.active_object; body.name = name + "_body"
    body.scale = (1.0, 1.35, 0.8); body.location = (0, 0, 1.15); body.parent = root
    body.data.materials.append(pot)
    bpy.ops.object.shade_smooth()
    for i, (x, y, z) in enumerate([(0.5, 0.2, 1.75), (-0.6, 0.6, 1.6), (0.3, 0.9, 1.65)]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(x, y, z)); s = bpy.context.active_object
        s.scale = (1, 1, 0.4); s.data.materials.append(spot); s.parent = root
    black = mat("black", (0.01, 0.01, 0.01), 0.4)
    white = mat("white", (0.95, 0.95, 0.95), 0.3)
    parts = {"root": root, "body": body}
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0.32 * sx, -1.15, 1.45)); w = bpy.context.active_object
        w.data.materials.append(white); w.parent = root
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0.32 * sx, -1.33, 1.45)); p = bpy.context.active_object
        p.data.materials.append(black); p.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0, -1.38, 1.18)); n = bpy.context.active_object
    n.data.materials.append(black); n.parent = root
    tongue = box(name + "_tongue", (0.25, 0.1, 0.3), (0, -1.28, 0.9), mat("tongue", hexc("#ff6b8b")), parent=root, bevel=0.05)
    legs = []
    for x, y in ((-0.55, -0.6), (0.55, -0.6), (-0.55, 0.6), (0.55, 0.6)):
        legs.append(box(name + "_leg", (0.3, 0.3, 0.75), (x, y, 0.75), pot, pivot=(0, 0, 0.5), parent=root, bevel=0.08))
    tail = box(name + "_tail", (0.18, 0.18, 0.6), (0, 1.3, 1.3), pot, pivot=(0, 0, -0.5), parent=root, bevel=0.06)
    tail.rotation_euler = (math.radians(-40), 0, 0)
    for side in (-1, 1):
        ear = box(name + "_ear", (0.3, 0.12, 0.45), (0.55 * side, -0.6, 2.0), spot, parent=root, bevel=0.05)
        ear.rotation_euler = (0, math.radians(25 * side), 0)
    parts.update(legs=legs, tail=tail, tongue=tongue)
    return parts

def wag(S, f0, f1, period=4):
    f, s = f0, 1
    while f <= f1:
        key(S["tail"], f, rot=(-40, 35 * s, 0)); s = -s; f += period // 2

def trot(S, f0, f1, period=6, amp=35):
    f, s = f0, 1
    while f <= f1:
        for i, l in enumerate(S["legs"]):
            key(l, f, rot=(amp * s * (1 if i in (0, 3) else -1), 0, 0))
        s = -s; f += period // 2

def unicorn(loc=(0, 0, 0)):
    root = empty("Unicorn", loc)
    w, pink, gold = mat("uniw", (0.95, 0.95, 0.97), 0.5), mat("unipink", hexc("#ff7ac8")), mat("gold", hexc("#ffd23f"), 0.3)
    box("uni_body", (1.3, 2.6, 1.3), (0, 0, 2.0), w, parent=root)
    box("uni_neck", (0.8, 0.8, 1.4), (0, -1.2, 2.9), w, parent=root)
    box("uni_head", (0.9, 1.4, 0.9), (0, -1.6, 3.6), w, parent=root)
    box("uni_mane", (0.3, 1.6, 1.6), (0, -0.7, 3.2), pink, parent=root)
    box("uni_tail", (0.3, 0.4, 1.4), (0, 1.45, 1.8), pink, parent=root)
    bpy.ops.mesh.primitive_cone_add(radius1=0.18, depth=0.9, location=(0, -1.9, 4.4)); h = bpy.context.active_object
    h.data.materials.append(gold); h.parent = root; h.rotation_euler = (math.radians(-25), 0, 0)
    black = mat("black", (0.01, 0.01, 0.01))
    for sx in (-1, 1):
        box("uni_eye", (0.06, 0.15, 0.2), (0.46 * sx, -1.85, 3.75), black, parent=root, bevel=0)
    # only THREE legs
    for x, y in ((-0.4, -0.9), (0.4, -0.9), (-0.4, 0.9)):
        box("uni_leg", (0.4, 0.4, 1.4), (x, y, 1.4), w, pivot=(0, 0, 0.5), parent=root)
    return root

def race_car(loc=(0, 0, 0)):
    root = empty("Car", loc)
    red, dark, glass = mat("carred", hexc("#e53935"), 0.25), mat("tyre", (0.02, 0.02, 0.02), 0.8), mat("glass", hexc("#9ad4ff"), 0.1)
    box("car_body", (1.6, 3.2, 0.7), (0, 0, 0.7), red, parent=root)
    box("car_cabin", (1.3, 1.4, 0.6), (0, 0.2, 1.3), glass, parent=root)
    box("car_spoiler", (1.6, 0.3, 0.15), (0, 1.6, 1.4), red, parent=root)
    for x in (-0.85, 0.85):
        for y in (-1.0, 1.0):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=0.35, location=(x, y, 0.42), rotation=(0, math.pi / 2, 0))
            t = bpy.context.active_object; t.data.materials.append(dark); t.parent = root
    return root

def eraser(loc=(0, 0, 0)):
    root = empty("Eraser", loc)
    box("er_pink", (0.9, 0.55, 0.45), (0, -0.35, 0), mat("erpink", hexc("#ff8fb1"), 0.7), parent=root, bevel=0.1)
    box("er_sleeve", (0.95, 0.6, 0.5), (0, 0.3, 0), mat("erblue", hexc("#2f6fe0"), 0.4), parent=root, bevel=0.05)
    return root

def robot(loc=(0, 0, 0)):
    root = empty("Robot", loc)
    steel, dark = mat("steel", hexc("#8d96a8"), 0.35), mat("steeldark", hexc("#4a5263"), 0.4)
    eye = mat("roboteye", (0.05, 0, 0), 0.3, emit=(1, 0.05, 0.02), strength=0.0)
    R = {"root": root, "eye_mat": eye}
    R["legL"] = box("rb_legL", (2.2, 2.2, 7), (-2.0, 0, 7), dark, pivot=(0, 0, 0.5), parent=root, bevel=0.2)
    R["legR"] = box("rb_legR", (2.2, 2.2, 7), (2.0, 0, 7), dark, pivot=(0, 0, 0.5), parent=root, bevel=0.2)
    upper = empty("rb_upper", (0, 0, 7), root); R["upper"] = upper
    box("rb_body", (7, 4, 6), (0, 0, 3), steel, parent=upper, bevel=0.3)
    box("rb_chest", (3, 0.2, 2), (0, -2.05, 3.5), mat("chestlight", (0.1, 0.1, 0.1), emit=(1, 0.6, 0.1), strength=3), parent=upper, bevel=0)
    box("rb_head", (4, 3.5, 3), (0, 0, 7.6), steel, parent=upper, bevel=0.3)
    R["eye"] = box("rb_eye", (3, 0.3, 0.6), (0, -1.8, 7.8), eye, parent=upper, bevel=0.1)
    box("rb_antenna", (0.2, 0.2, 1.6), (0, 0, 9.8), dark, parent=upper, bevel=0)
    R["armL"] = box("rb_armL", (1.8, 1.8, 6), (-4.5, 0, 5.4), dark, pivot=(0, 0, 0.45), parent=upper, bevel=0.2)
    R["armR"] = box("rb_armR", (1.8, 1.8, 6), (4.5, 0, 5.4), dark, pivot=(0, 0, 0.45), parent=upper, bevel=0.2)
    return R

# ---------------------------------------------------------------- world
def world_setup(sky="#8fd3ff", strength=1.0, sun=4.0, sun_rot=(50, 10, 30)):
    w = bpy.data.worlds.new("W") if not bpy.context.scene.world else bpy.context.scene.world
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*hexc(sky), 1); bg.inputs[1].default_value = strength
    bpy.ops.object.light_add(type='SUN', rotation=[math.radians(a) for a in sun_rot])
    s = bpy.context.active_object; s.data.energy = sun; s.data.angle = math.radians(8)
    return s

def town(seed=3, plaza=True):
    random.seed(seed)
    grass, stone, trunk, leaf = mat("grass", hexc("#6cc24a"), 0.9), mat("stone", hexc("#c9c3b8"), 0.8), mat("trunk", hexc("#7a4b26")), mat("leaf", hexc("#3fa34d"), 0.8)
    bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.active_object; g.data.materials.append(grass)
    if plaza:
        bpy.ops.mesh.primitive_cylinder_add(radius=16, depth=0.1, location=(0, 0, 0.05), vertices=48)
        bpy.context.active_object.data.materials.append(stone)
    colors = ["#ff6f61", "#ffd166", "#06d6a0", "#118ab2", "#ef476f", "#f4a261", "#9b5de5", "#00bbf9"]
    for i in range(12):
        ang = math.radians(-60 + i * 30 + random.uniform(-6, 6))
        r = random.uniform(26, 34)
        x, y = math.sin(ang) * r, math.cos(ang) * r
        if y < -6:
            continue
        hgt = random.uniform(6, 10)
        hs = box(f"house{i}", (7, 7, hgt), (x, y, hgt / 2), mat(f"hc{i%8}", hexc(colors[i % 8]), 0.7))
        hs.rotation_euler.z = -ang
        roof = box(f"roof{i}", (7.6, 7.6, 1.2), (x, y, hgt + 0.6), mat("roof", hexc("#5b3a29"), 0.8))
        roof.rotation_euler.z = -ang
        for wx in (-1.8, 1.8):
            win = box(f"win{i}", (1.4, 0.2, 1.4), (0, 0, 0), mat("window", hexc("#cfefff"), 0.1), bevel=0)
            win.parent = hs; win.location = (wx, -3.52, hgt * 0.15)
    for i in range(8):
        x, y = random.uniform(-24, 24), random.uniform(14, 24)
        box("trunk", (0.8, 0.8, 3), (x, y, 1.5), trunk)
        box("leaves", (3.2, 3.2, 3.2), (x, y, 4.4), leaf, bevel=0.3)

def stage(loc=(0, 0, 0)):
    box("stage", (8, 5, 1.2), (loc[0], loc[1], 0.6), mat("stagewood", hexc("#a0522d"), 0.7))
    box("stagerug", (6, 3.5, 0.05), (loc[0], loc[1], 1.22), mat("rug", hexc("#b3262e"), 0.9), bevel=0)

def camera(loc, target, lens=35):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.active_object
    c.data.lens = lens
    aim(c, target)
    bpy.context.scene.camera = c
    return c

def aim(c, target):
    d = Vector(target) - c.location
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def cam_move(c, f, loc, target):
    c.location = loc; aim(c, target)
    c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)

def shake(c, f0, f1, amt=0.25, seed=1):
    random.seed(seed)
    base = c.location.copy()
    for f in range(f0, f1 + 1, 2):
        c.location = base + Vector((random.uniform(-amt, amt), 0, random.uniform(-amt, amt)))
        c.keyframe_insert("location", frame=f)

def crowd(n, center, radius, seed, face_target=(0, -30, 0)):
    random.seed(seed)
    shirts = ["#e63946", "#2a9d8f", "#f4a261", "#8338ec", "#3a86ff", "#ff006e", "#06d6a0"]
    out = []
    for i in range(n):
        a = random.uniform(0, 2 * math.pi)
        x, y = center[0] + math.cos(a) * radius * random.uniform(.6, 1), center[1] + math.sin(a) * radius * random.uniform(.6, 1)
        rot = math.degrees(math.atan2(face_target[0] - x, -(face_target[1] - y)))
        out.append(avatar(f"kid{seed}_{i}", hexc(random.choice(shirts)), hexc("#3d405b"), (x, y, 0), face_rot=rot,
                          hair=hexc(random.choice(["#2b2b2b", "#6b3e26", "#e9c46a", "#d62828"])) if random.random() < .6 else None,
                          scale=random.uniform(.9, 1.0)))
    return out

# ---------------------------------------------------------------- shots
YELLOW, BLUE = hexc("#ffd23f"), hexc("#2f5fb3")

def make_pip(loc, rot=0):
    return avatar("Pip", YELLOW, BLUE, loc, face_rot=rot, hair=hexc("#5a3a22"))

def make_mags(loc, rot=0):
    return avatar("Mags", hexc("#2ec4b6"), hexc("#3d405b"), loc, face_rot=rot, hair=hexc("#8e44ec"))

def make_mayor(loc, rot=0):
    return avatar("Mayor", hexc("#6c7280"), hexc("#454a55"), loc, face_rot=rot, hat=True, moustache=True)

def shot1(N):
    world_setup(); town()
    kid = avatar("Jax", hexc("#e63946"), hexc("#3d405b"), (1.5, 0, 0), face_rot=0, hair=hexc("#2b2b2b"))
    paper(kid, drawing_color=hexc("#e53935"))
    make_pip((-3.2, 2.5, 0), 15); make_mags((-5.8, 3.5, 0), 20)
    crowd(4, (4, 6), 4, seed=11)
    car = race_car((1.5, -2.8, 0)); car.rotation_euler.z = math.radians(90)
    pop_in(car, 22, size=1.4, dur=8)
    key(car, 34, loc=(1.5, -2.8, 0)); key(car, N, loc=(22, -4.5, 0)); set_interp(car)
    key(car, 22, rot=(0, 0, 90)); key(car, N, rot=(0, 0, 75))
    happy_face(kid, 30)
    c = camera((-2, -20, 5.5), (0, 0, 3.2), lens=30)
    cam_move(c, 1, (-2, -20, 5.5), (0, 0, 3.2)); cam_move(c, N, (-1, -15, 4.6), (0.5, 0, 3.0))

def shot2(N):
    world_setup(); town(seed=5)
    m = make_mags((-2, 0, 0), 10)
    paper(m, drawing_color=hexc("#ff7ac8"))
    u = unicorn((2.2, -1, 0)); u.rotation_euler.z = math.radians(-60)
    pop_in(u, 10, dur=8)
    # hop in a circle, tilting because of the missing leg
    for i, f in enumerate(range(20, N + 1, 8)):
        a = -60 + (f - 20) * 4
        key(u, f, loc=(2.2, -1, 0), rot=(0, 12 if i % 2 else -6, a))
        key(u, f + 4, loc=(2.2, -1, 1.0), rot=(0, 6, a + 16))
    # facepalm at ~55%
    fp = int(N * .55)
    key(m["armR"], fp - 4, rot=(-70, 0, -15)); key(m["armR"], fp + 4, rot=(-150, 0, 25))
    key(m["head"], fp - 4, rot=(0, 0, 0)); key(m["head"], fp + 4, rot=(18, 0, 0))
    c = camera((0, -15, 4.5), (0.2, 0, 3.2), lens=38)
    cam_move(c, 1, (0, -15, 4.5), (0.2, 0, 3.0)); cam_move(c, N, (0.5, -13, 4.2), (0.4, 0, 3.0))

def shot3(N):
    world_setup(); town(seed=7)
    p = make_pip((-1.8, 0, 0), 15)
    paper(p, drawing_color=hexc("#b98a4e"))
    S = spud(loc=(1.6, -1.8, 0)); S["root"].rotation_euler.z = math.radians(-15)
    pop_in(S["root"], 12, dur=8)
    wag(S, 20, N); trot(S, 26, 40)
    key(S["root"], 26, loc=(1.6, -1.8, 0)); key(S["root"], 32, loc=(1.6, -1.8, 0.8)); key(S["root"], 38, loc=(1.6, -1.8, 0))
    kids = crowd(4, (1, 5), 4.5, seed=21, face_target=(0, -2, 0))
    for k in kids:
        laugh(k, 28, N, period=random.choice([6, 8]))
    happy_face(p, 14)
    c = camera((0, -12, 3.6), (0, 0, 2.6), lens=34)
    cam_move(c, 1, (0, -12, 3.6), (0, 0, 2.6)); cam_move(c, N, (0.6, -9.5, 3.0), (0.5, 0, 2.3))

def shot4(N):
    world_setup(sky="#ffb37a", strength=0.9, sun=3.0, sun_rot=(70, 0, -30)); town(seed=9)
    stage((0, 0, 0))
    m = make_mayor((0, -0.5, 1.2), 0)
    sheet = paper(m, drawing_color=hexc("#8d96a8"))
    key(m["armR"], 1, rot=(-70, 0, -15)); key(m["armR"], 14, rot=(-160, 0, -10))
    key(m["armL"], 1, rot=(-70, 0, 15))
    key(sheet, 1, loc=(0, -0.85, 3.3)); key(sheet, 14, loc=(1.6, -0.4, 6.6))
    key(m["armL"], 14, rot=(-30, 0, 10))
    R = robot((0, 8, -30)); R["root"].scale = (1.6,) * 3
    key(R["root"], 18, loc=(0, 8, -30)); key(R["root"], int(N * .7), loc=(0, 8, 0))
    em = R["eye_mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    em.default_value = 0; em.keyframe_insert("default_value", frame=int(N * .72))
    em.default_value = 30; em.keyframe_insert("default_value", frame=int(N * .78))
    happy_face(m, 5)
    c = camera((3.5, -14, 1.0), (0, 2, 7), lens=22)
    cam_move(c, 1, (3.5, -14, 1.0), (0, 2, 5)); cam_move(c, N, (3.5, -15, 0.8), (-0.5, 6, 11))

def shot5(N):
    world_setup(sky="#ff9a6b", strength=0.8, sun=3.0, sun_rot=(65, 0, -30)); town(seed=9)
    R = robot((0, 14, 0)); R["root"].scale = (1.3,) * 3
    key(R["eye"], 1, scale=1)
    R["eye_mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 30
    # stomp forward
    for i, f in enumerate(range(1, N + 1, 12)):
        y = 14 - i * 3.2
        key(R["root"], f, loc=(0, y, 0))
        key(R["legL"], f, rot=(25 if i % 2 else -25, 0, 0)); key(R["legR"], f, rot=(-25 if i % 2 else 25, 0, 0))
        key(R["upper"], f, rot=(0, 5 if i % 2 else -5, 0))
        key(R["armL"], f, rot=(-30 if i % 2 else 20, 0, 0)); key(R["armR"], f, rot=(20 if i % 2 else -30, 0, 0))
    # kids flee toward camera
    random.seed(5)
    shirts = ["#e63946", "#2a9d8f", "#f4a261", "#8338ec", "#3a86ff", YELLOW]
    for i in range(6):
        x = -6 + i * 2.4 + random.uniform(-.5, .5); y0 = 4 + random.uniform(0, 3)
        k = avatar(f"run{i}", hexc(shirts[i]) if isinstance(shirts[i], str) else shirts[i], hexc("#3d405b"), (x, y0, 0), face_rot=0)
        scared_face(k, 2)
        key(k["root"], 1, loc=(x, y0, 0)); key(k["root"], N, loc=(x * 1.3, y0 - 13, 0)); set_interp(k["root"])
        walk(k, 1, N, period=8, amp=50)
        key(k["armL"], 1, rot=(-170, 0, 10)); key(k["armR"], 1, rot=(-170, 0, -10))
    car = race_car((5, 6, 0))
    key(car, 10, loc=(5, 6, 0), rot=(0, 0, 0)); key(car, N, loc=(9, 1, 9), rot=(200, 90, 300))
    c = camera((0, -14, 3), (0, 4, 6), lens=26)
    shake(c, 1, N, amt=0.22)
    aim(c, (0, 4, 6)); c.keyframe_insert("rotation_euler", frame=1)

def shot6(N):
    world_setup(sky="#ffb37a", strength=0.9, sun=3.0, sun_rot=(65, 0, -30)); town(seed=9)
    R = robot((0, 8, 0))
    R["eye_mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 30
    key(R["armR"], 1, rot=(-60, 0, 0)); key(R["armL"], 1, rot=(-20, 0, 0))
    p = make_pip((-5, -4, 0), 25)
    paper(p, drawing_color=hexc("#ff8fb1"))
    # quick scribble motion
    for f in range(1, 14, 2):
        key(p["armR"], f, rot=(-70, 0, -15 + (12 if f % 4 == 1 else -12)))
    S = spud(loc=(-2.5, -5, 0)); S["root"].rotation_euler.z = math.radians(-30)
    E = eraser((-3.5, -5.2, 0.5)); pop_in(E, 14, dur=7)
    t_grab, t_run_end = 24, int(N * .55)
    key(E, t_grab, loc=(-3.5, -5.2, 0.5)); key(E, t_grab + 4, loc=(-2.5, -6.4, 1.0))
    # Spud runs a loop between the legs, eraser in mouth (follows)
    path = [(-2.5, -5, 0), (-1, 4, 0), (2, 9, 0), (3.5, 7, 0), (0.5, 2, 0)]
    fr = [t_grab + 4, t_grab + 10, t_grab + 16, t_grab + 21, t_run_end]
    for (x, y, z), f in zip(path, fr):
        key(S["root"], f, loc=(x, y, z)); key(E, f, loc=(x, y - 1.4, 1.0))
    trot(S, t_grab, t_run_end, period=4, amp=50); wag(S, t_grab, N)
    # legs erased one by one
    vanish(R["legL"], t_grab + 12, dur=4); vanish(R["legR"], t_grab + 19, dur=4)
    fall = t_grab + 22
    key(R["upper"], fall, loc=(0, 0, 7), rot=(0, 0, 0))
    key(R["upper"], fall + 8, loc=(0, 0, 0.5), rot=(0, 0, 0))
    key(R["upper"], fall + 14, loc=(0, 1, 2.6), rot=(70, 0, 8))
    key(R["upper"], fall + 18, loc=(0, 1.5, 2.4), rot=(88, 0, 10))
    key(R["eye"], fall + 18, scale=1); key(R["eye"], fall + 24, scale=(1, 1, 0.1))
    happy_face(p, fall + 18)
    key(S["root"], N, loc=(0.5, 2, 0))
    c = camera((-14, -20, 7), (0, 3, 4), lens=26)
    cam_move(c, 1, (-11, -16, 4), (-3, -4, 2.5)); cam_move(c, t_grab + 6, (-12, -18, 6), (-1, 2, 3.5))
    cam_move(c, fall + 10, (-6, -22, 7), (0, 3, 4)); cam_move(c, N, (-5, -21, 6), (0, 3, 3))
    shake(c, fall + 8, fall + 16, amt=0.4, seed=4)

def shot7(N):
    world_setup(); town(seed=13)
    stage((0, 2, 0))
    m = make_mayor((0, 1.5, 1.2), 0)
    kids = []
    random.seed(31)
    for i, (x, y) in enumerate([(-6.5, -3), (-4.5, -4.5), (5.0, -3.5), (6.8, -2), (7.5, 0.5), (-7.5, 0)]):
        rot = math.degrees(math.atan2(0 - x, -(3 - y)))
        kids.append(avatar(f"fan{i}", hexc(["#e63946", "#2a9d8f", "#f4a261", "#8338ec", "#3a86ff", "#ff006e"][i]), hexc("#3d405b"), (x, y, 0), face_rot=rot,
                           hair=hexc(["#2b2b2b", "#6b3e26", "#e9c46a", "#d62828", "#2b2b2b", "#6b3e26"][i])))
    for k in kids:
        key(k["armL"], 1, rot=(-170, 0, 10)); key(k["armR"], 1, rot=(-170, 0, -10)); happy_face(k, 1)
        laugh(k, 1, int(N * .5), period=6)
    p = make_pip((-4, -1.5, 0), 20); happy_face(p, 1)
    key(p["armR"], 1, rot=(-170, 0, -10))
    S = spud(loc=(2.6, -0.6, 1.2)); S["root"].rotation_euler.z = math.radians(30)
    wag(S, 1, N)
    E = eraser((1.9, -1.6, 2.4)); E.rotation_euler.z = math.radians(30)
    hit1, hit2 = int(N * .45), int(N * .7)
    key(S["root"], hit1 - 8, loc=(2.6, -0.6, 1.2)); key(S["root"], hit1 - 3, loc=(1.2, 0.8, 4.6)); key(S["root"], hit1 + 4, loc=(2.6, -0.6, 1.2))
    key(E, hit1 - 8, loc=(1.9, -1.6, 2.4)); key(E, hit1 - 3, loc=(0.4, 0.9, 6.3)); key(E, hit1 + 4, loc=(1.9, -1.6, 2.4))
    vanish(m["hat"], hit1 - 2, dur=4)
    key(E, hit2 - 5, loc=(1.9, -1.6, 2.4)); key(E, hit2 - 1, loc=(0.4, 0.4, 5.7)); key(E, hit2 + 4, loc=(1.9, -1.6, 2.4))
    vanish(m["moustache"], hit2, dur=4)
    scared_face(m, hit1); key(m["armL"], hit1, rot=(0, 0, 0)); key(m["armL"], hit1 + 4, rot=(-160, 0, 20))
    key(m["armR"], hit1, rot=(0, 0, 0)); key(m["armR"], hit1 + 4, rot=(-160, 0, -20))
    c = camera((0, -19, 8), (0, 1, 4), lens=32)
    cam_move(c, 1, (0, -19, 8), (0, 0, 3.5)); cam_move(c, hit1 - 6, (0.4, -15, 7.5), (0.5, 1, 4.5))
    cam_move(c, N, (0.5, -10, 6.6), (0.3, 1.5, 5.6))

def shot8(N):
    world_setup(); town(seed=13)
    S = spud(loc=(0, 0, 0)); S["root"].rotation_euler.z = math.radians(70)
    key(S["root"], 1, rot=(0, 0, 70)); key(S["root"], 16, rot=(0, 0, 70)); key(S["root"], 24, rot=(0, 0, 0))
    wag(S, 1, N, period=4)
    E = eraser((0, -1.9, 1.2)); E.rotation_euler.z = math.radians(90)
    key(E, 1, loc=(1.5, -1.0, 1.2), rot=(0, 0, 160)); key(E, 24, loc=(0, -1.9, 1.2), rot=(0, 0, 90))
    t = int(N * .62)
    key(S["root"], t, loc=(0, 0, 0)); key(S["root"], N, loc=(0, -2.6, 0.6))
    key(E, t, loc=(0, -1.9, 1.2)); key(E, N, loc=(0, -4.7, 1.55), scale=1.0)
    # head tilt "?"
    key(S["root"], int(N * .4), rot=(0, 0, 0)); key(S["root"], int(N * .48), rot=(0, 14, 0)); key(S["root"], t, rot=(0, 0, 0))
    c = camera((0, -6.5, 1.6), (0, 0, 1.3), lens=40)
    cam_move(c, 1, (0, -7.5, 1.8), (0, 0, 1.3)); cam_move(c, N, (0, -6.0, 1.5), (0, 0, 1.35))

SHOTS = {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8}

# ---------------------------------------------------------------- render
def setup_render(out_dir, preview=False, w=540, h=960):
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 50 if preview else 100
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 8 if preview else 16
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.15
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = os.path.join(out_dir, "f_")

def build(shot):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    N = round(SHOT_SECONDS[shot] * FPS)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, N
    SHOTS[shot](N)
    return N

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    shot, out = int(argv[0]), argv[1]
    preview = "--preview" in argv
    build(shot)
    setup_render(out, preview)
    if "--save" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=argv[argv.index("--save") + 1])
    if "--still" in argv:
        f = int(argv[argv.index("--still") + 1])
        bpy.context.scene.frame_set(f)
        bpy.context.scene.render.filepath = os.path.join(out, f"still_{shot}_{f}.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
