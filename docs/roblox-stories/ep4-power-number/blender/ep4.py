"""Rule Town EP4 — "Everyone Is Born With a Power Number... Mine FELL OVER"

Reuses the character / town kit from EP3 (../../ep3-draw-town/blender/ruletown.py).
Usage:  python ep4.py <shot 1-9> <out_dir> [--preview] [--still F] [--save f.blend]
"""
import math, random, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep3-draw-town", "blender"))
import bpy
from ruletown import (mat, hexc, box, empty, key, set_interp, pop_in, vanish, avatar, walk, laugh,
                      scared_face, happy_face, spud, wag, trot, world_setup, town, camera, aim, cam_move,
                      shake, make_pip, make_mayor, setup_render, _mats, FPS, YELLOW)

SHOT_SECONDS = {1: 4.2, 2: 4.2, 3: 4.4, 4: 4.6, 5: 3.4, 6: 3.6, 7: 3.8, 8: 4.6, 9: 4.6}
RED_SKY, BLUE_SKY = "#ff5a3c", "#8fd3ff"

# ------------------------------------------------------------------ props
def numtag(name, text, follow, z=2.4, color="#ffffff", size=1.1, strength=2.0, sideways=False):
    """Floating 3D power number. Copies the head's position but stays facing the -Y camera side."""
    holder = empty(name + "_tag")
    c = holder.constraints.new('COPY_LOCATION'); c.target = follow; c.use_offset = True
    holder.location = (0, 0, z)
    col = hexc(color)
    m = mat("num_" + color, tuple(v * 0.6 for v in col), 0.4, emit=col, strength=strength)
    sh = mat("numshadow", (0.02, 0.02, 0.03), 0.6)
    objs = []
    for i, (mm, off) in enumerate(((m, (0, 0, 0)), (sh, (0.07, 0.12, -0.07)))):
        bpy.ops.object.text_add()
        t = bpy.context.active_object; t.name = f"{name}_num{i}"
        t.data.body = text; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
        t.data.size = size; t.data.extrude = 0.09; t.data.bevel_depth = 0.025
        t.data.materials.append(mm)
        t.parent = holder; t.location = off
        t.rotation_euler = (math.radians(90), math.radians(90 if sideways else 0), 0)
        objs.append(t)
    return holder

def spin(tag, f, deg):
    """Rotate the number in its own plane (0 = upright, 90 = fallen over)."""
    for t in tag.children:
        key(t, f, rot=(90, deg, 0))

def sit(P):
    key(P["legL"], 1, rot=(-90, 0, 0)); key(P["legR"], 1, rot=(-90, 0, 0))
    r = P["root"]; key(r, 1, loc=(r.location.x, r.location.y, -1.5))

def sad_face(P, f):
    key(P["mouth"], f, scale=(0.6, 1, 1))
    key(P["head"], f, rot=(12, 0, 0))

def make_brick(loc, rot=0):
    return avatar("Brick", hexc("#c0392b"), hexc("#2b2d42"), loc, face_rot=rot, hair=hexc("#1b1b1b"), scale=1.35)

def kid(name, shirt, loc, rot=0, hair=None):
    return avatar(name, hexc(shirt), hexc("#3d405b"), loc, face_rot=rot, hair=hexc(hair) if hair else None)

def meteor(loc, r=4.0):
    root = empty("Meteor", loc)
    rock = mat("meteor", hexc("#3a2216"), 0.9, emit=hexc("#ff5a10"), strength=0.0)
    nt = rock.node_tree; bs = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 6
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[1].position = 0.62
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 9
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs[0], bs.inputs["Emission Strength"])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r)
    m = bpy.context.active_object; m.name = "meteor_rock"; m.parent = root
    tex = bpy.data.textures.new("lumps", 'CLOUDS'); tex.noise_scale = 0.9
    d = m.modifiers.new("disp", 'DISPLACE'); d.texture = tex; d.strength = r * 0.35
    m.data.materials.append(rock)
    fire = mat("fire", hexc("#ffb020"), 0.5, emit=hexc("#ffb020"), strength=8)
    bpy.ops.mesh.primitive_cone_add(radius1=r * 1.05, depth=r * 4, vertices=24)
    tr = bpy.context.active_object; tr.name = "meteor_trail"; tr.parent = root
    tr.data.materials.append(fire); tr["depth"] = r * 4
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 0))
    L = bpy.context.active_object; L.data.energy = 60000; L.data.color = (1, 0.45, 0.15); L.parent = root
    L.data.shadow_soft_size = r
    return root, m, tr, L

def trail_dir(tr, direction):
    """Point the fire trail away from the direction of travel."""
    from mathutils import Vector
    v = Vector(direction).normalized()
    tr.location = v * -tr["depth"] * 0.42
    tr.rotation_euler = (-v).to_track_quat('Z', 'Y').to_euler()

def sky_to(f, hex_color, strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*hexc(hex_color), 1); bg.inputs[0].keyframe_insert("default_value", frame=f)
    bg.inputs[1].default_value = strength; bg.inputs[1].keyframe_insert("default_value", frame=f)

def shake_at(c, f0, f1, base, amt=0.25, seed=1):
    from mathutils import Vector
    random.seed(seed); base = Vector(base)
    for f in range(f0, f1 + 1, 2):
        c.location = base + Vector((random.uniform(-amt, amt), 0, random.uniform(-amt, amt)))
        c.keyframe_insert("location", frame=f)

def point_at(P, f, side="R"):
    key(P["arm" + side], f, rot=(-90, 0, 0))

def cheer(P, f):
    key(P["armL"], f, rot=(-170, 0, 10)); key(P["armR"], f, rot=(-170, 0, -10))

# ------------------------------------------------------------------ shots
CROWD = [("#e63946", "#2b2b2b"), ("#2a9d8f", "#6b3e26"), ("#f4a261", None), ("#8338ec", "#e9c46a"),
         ("#3a86ff", "#d62828"), ("#ff006e", "#2b2b2b"), ("#06d6a0", None)]
NUMS = ["12", "47", "31", "88", "25", "63", "19"]

def shot1(N):
    """HOOK: close on Pip's number... it tips over. Pull back: everyone laughs."""
    world_setup(); town(seed=3)
    p = make_pip((0, 0, 0), 0); sad_face(p, 70)
    tag = numtag("Pip", "8", p["head"], color="#5fd3ff", size=1.3)
    for f in range(1, 52, 8):
        spin(tag, f, 4 if (f // 8) % 2 else -4)          # wobbly...
    spin(tag, 56, 0); spin(tag, 62, 100); spin(tag, 66, 82); spin(tag, 70, 90)   # ...and it falls over
    spots = [(-4.6, 2.4), (4.4, 2.0), (-2.7, 5.2), (2.9, 5.6)]
    for i, (x, y) in enumerate(spots):
        k = kid(f"k1_{i}", CROWD[i][0], (x, y, 0), rot=math.degrees(math.atan2(-x, y)) * 0.6, hair=CROWD[i][1])
        numtag(f"k1_{i}", NUMS[i], k["head"], color="#ffe066", size=0.9)
        laugh(k, 70 + i * 2, N, period=6)
        if i < 2: point_at(k, 70, "R" if x < 0 else "L")
    c = camera((0, -7.5, 6.5), (0, 0, 6.3), lens=42)
    cam_move(c, 1, (0, -7.5, 6.5), (0, 0, 6.3)); cam_move(c, 64, (0, -7.0, 6.5), (0, 0, 6.3))
    cam_move(c, N, (0, -16, 5.2), (0, 0, 4.0))

def shot2(N):
    """Pan: normal kids get 12, 47... the Mayor got 500."""
    world_setup(); town(seed=5)
    a = kid("k2a", "#e63946", (-6, 0, 0), 10, "#2b2b2b"); b = kid("k2b", "#2a9d8f", (-2, 0.5, 0), 0, "#6b3e26")
    m = make_mayor((3.2, 0.3, 0), -10)
    ta = numtag("k2a", "12", a["head"], color="#ffe066"); tb = numtag("k2b", "47", b["head"], color="#ffe066")
    tm = numtag("May", "500", m["head"], z=3.5, color="#ffc22e", size=1.4, strength=3)
    pop_in(ta, 24); pop_in(tb, 44); pop_in(tm, 72, size=1.0, dur=10)
    happy_face(a, 26); happy_face(b, 46); happy_face(m, 74)
    key(m["armR"], 70, rot=(0, 0, 0)); key(m["armR"], 78, rot=(-165, 0, -15))
    key(m["root"], 76, loc=(3.2, 0.3, 0)); key(m["root"], 80, loc=(3.2, 0.3, 0.4)); key(m["root"], 84, loc=(3.2, 0.3, 0))
    c = camera((-6, -11, 5), (-6, 0, 5), lens=36)
    cam_move(c, 1, (-6.5, -11, 5), (-6, 0, 5.2)); cam_move(c, 36, (-3.5, -11, 5), (-3, 0, 5.2))
    cam_move(c, 58, (-1.5, -11, 5), (-1.5, 0, 5.2)); cam_move(c, N, (2.6, -12, 5.4), (2.8, 0, 5.6))

def shot3(N):
    """Brick got 9000. He shoves Pip."""
    world_setup(); town(seed=7)
    br = make_brick((1.7, 0.6, 0), -28)
    tb = numtag("Brick", "9000", br["head"], z=3.6, color="#ff3b30", size=1.25, strength=3.5)
    pop_in(tb, 38, dur=10)
    p = make_pip((-2.4, -0.9, 0), 32)
    numtag("Pip", "8", p["head"], color="#5fd3ff", size=1.5, sideways=True)
    # flex
    key(br["armL"], 40, rot=(0, 0, 0)); key(br["armR"], 40, rot=(0, 0, 0))
    key(br["armL"], 48, rot=(-170, 0, 30)); key(br["armR"], 48, rot=(-170, 0, -30))
    happy_face(br, 44); laugh(br, 50, 70, period=6)
    key(br["armL"], 72, rot=(-170, 0, 30)); key(br["armL"], 78, rot=(0, 0, 0))
    # shove
    shove = 82
    key(br["armR"], shove - 8, rot=(-170, 0, -30)); key(br["armR"], shove - 3, rot=(-40, 0, 0)); key(br["armR"], shove, rot=(-95, 0, 0))
    key(br["root"], shove - 3, loc=(1.7, 0.6, 0)); key(br["root"], shove, loc=(1.1, 0.2, 0))
    scared_face(p, shove)
    r = p["root"]
    key(r, shove, loc=(-2.4, -0.9, 0), rot=(0, 0, 32)); key(r, shove + 8, loc=(-3.6, 0.6, 0.4), rot=(-80, 0, 32))
    key(r, shove + 11, loc=(-3.7, 0.7, 0.9), rot=(-88, 0, 32))
    key(p["armL"], shove, rot=(0, 0, 0)); key(p["armL"], shove + 6, rot=(-150, 0, 20))
    key(p["armR"], shove, rot=(0, 0, 0)); key(p["armR"], shove + 6, rot=(-150, 0, -20))
    c = camera((0, -14, 4.5), (0, 0, 4.4), lens=30)
    cam_move(c, 1, (0.5, -14, 4.6), (0.3, 0, 4.6)); cam_move(c, N, (-0.4, -12.5, 4.2), (-0.6, 0, 4.0))
    shake_at(c, shove + 8, shove + 14, (-0.3, -12.7, 4.25), amt=0.18, seed=2)

def shot4(N):
    """Everyone called me Sideways. Spud never got a number."""
    world_setup(); town(seed=11)
    p = make_pip((0, 0, 0), 0); sit(p); sad_face(p, 1)
    t = numtag("Pip", "8", p["head"], color="#5fd3ff", size=1.5, sideways=True)
    for f in range(1, N, 12):
        spin(t, f, 90); spin(t, f + 6, 104)                # droopy number
    S = spud(loc=(1.9, -1.2, 0)); S["root"].rotation_euler.z = math.radians(-25)
    wag(S, 1, N)
    q = numtag("Spud", "?", S["root"], z=3.3, color="#ffffff", size=1.5, strength=1.5)
    pop_in(q, 66)
    key(S["root"], 74, rot=(0, 0, -25)); key(S["root"], 80, rot=(0, 16, -25)); key(S["root"], 90, rot=(0, 16, -25))
    for i, (x, y) in enumerate([(-5.2, 2.0), (-3.0, 4.4), (3.6, 4.8), (5.8, 2.6), (0.4, 6.2)]):
        k = kid(f"k4_{i}", CROWD[i + 1][0], (x, y, 0), rot=math.degrees(math.atan2(-x, y)) * 0.8, hair=CROWD[i + 1][1])
        numtag(f"k4_{i}", NUMS[i + 1], k["head"], color="#ffe066", size=0.9)
        point_at(k, 1, "R" if x < 0 else "L"); laugh(k, 1 + i * 3, N, period=6 + (i % 2) * 2)
    c = camera((0, -11, 3.4), (0.4, 0, 2.6), lens=32)
    cam_move(c, 1, (0, -11, 3.4), (0.4, 0, 2.8)); cam_move(c, N, (0.9, -8.6, 2.8), (0.9, 0, 2.4))

def shot5(N):
    """Then one day... the sky turned red. (from behind the crowd, looking up)"""
    world_setup(); town(seed=3)
    sky_to(1, BLUE_SKY); sky_to(12, BLUE_SKY); sky_to(32, RED_SKY, 0.8)
    M, rock, tr, L = meteor((-26, 85, 66), r=8)
    trail_dir(tr, (0.75, -0.35, -0.55))
    key(M, 1, loc=(-26, 85, 66)); key(M, N, loc=(2, 72, 46)); set_interp(M)
    key(L, 1, scale=1); L.data.energy = 0; L.data.keyframe_insert("energy", frame=10); L.data.energy = 60000; L.data.keyframe_insert("energy", frame=30)
    people = [("Pip", None, (0, 0)), ("Brick", None, (3.6, 1.2)), ("a", 0, (-3.5, 0.8)), ("b", 3, (-6.5, 2.5)), ("c", 4, (6.5, 2.8))]
    for name, ci, (x, y) in people:
        if name == "Pip":
            P = make_pip((x, y, 0), 180); numtag("Pip", "8", P["head"], color="#5fd3ff", size=1.5, sideways=True)
        elif name == "Brick":
            P = make_brick((x, y, 0), 175); numtag("Brick", "9000", P["head"], z=2.9, color="#ff3b30", size=1.2, strength=3.5)
        else:
            P = kid("k5" + name, CROWD[ci][0], (x, y, 0), 180, CROWD[ci][1]); numtag("k5" + name, NUMS[ci], P["head"], color="#ffe066", size=0.9)
        key(P["head"], 14, rot=(0, 0, 0)); key(P["head"], 26, rot=(-28, 0, 0))
    c = camera((0.5, -12, 2.2), (2, 30, 19), lens=28)
    cam_move(c, 1, (0.5, -12, 2.2), (2, 30, 17)); cam_move(c, N, (0.5, -13, 1.8), (2.5, 30, 21))
    shake_at(c, 30, N, (0.5, -12.5, 2.0), amt=0.08, seed=5)

def shot6(N):
    """Brick's number dropped to three. He ran first."""
    world_setup(sky=RED_SKY, strength=0.8, sun=3.0, sun_rot=(60, 0, -30)); town(seed=7)
    br = make_brick((0, 0, 0), 0)
    big = numtag("Brick9000", "9000", br["head"], z=2.9, color="#ff3b30", size=1.25, strength=3.5)
    three = numtag("Brick3", "3", br["head"], z=2.9, color="#ff3b30", size=0.8, strength=3.5)
    key(three, 1, scale=0.001)
    key(br["armL"], 1, rot=(-20, 0, 25)); key(br["armR"], 1, rot=(-20, 0, -25)); key(br["armL"], 50, rot=(-20, 0, 25)); key(br["armR"], 50, rot=(-20, 0, -25))
    scared_face(br, 8)
    key(br["head"], 1, rot=(-20, 0, 0)); key(br["head"], 10, rot=(-25, 0, 0))
    # number shrinks: 9000 -> 3
    key(big, 22, scale=1); key(big, 26, scale=1.15); key(big, 32, scale=0.001)
    pop_in(three, 33, size=1.0, dur=6)
    key(br["head"], 34, rot=(-25, 0, 0)); key(br["head"], 40, rot=(10, 0, 0))   # looks at his tiny number... gulp
    # turn and run
    r = br["root"]
    key(r, 50, loc=(0, 0, 0), rot=(0, 0, 0)); key(r, 56, loc=(0, 0, 0.5), rot=(0, 0, 140))
    key(r, N, loc=(13, 12, 0), rot=(0, 0, 140))
    walk(br, 56, N, period=6, amp=60)
    key(br["armL"], 55, rot=(-170, 0, 10)); key(br["armR"], 55, rot=(-170, 0, -10))
    M, rock, tr, L = meteor((-26, 60, 44), r=6); trail_dir(tr, (0.7, -0.4, -0.55))
    key(M, 1, loc=(-26, 60, 44)); key(M, N, loc=(-14, 52, 34)); set_interp(M)
    c = camera((0, -10.5, 7.0), (0, 0, 7.2), lens=40)
    cam_move(c, 1, (0, -10.5, 7.0), (0, 0, 7.2)); cam_move(c, 48, (0, -10, 7.0), (0, 0, 7.2))
    cam_move(c, N, (0, -13, 6.0), (2, 4, 5.0))

def shot7(N):
    """Everyone ran. I didn't. I just... put my hand up."""
    world_setup(sky=RED_SKY, strength=0.8, sun=2.5, sun_rot=(60, 0, -30)); town(seed=3)
    p = make_pip((0, 0, 0), 180)
    numtag("Pip", "8", p["head"], color="#5fd3ff", size=1.5, sideways=True)
    raise_f = 56
    key(p["armR"], raise_f - 6, rot=(0, 0, 0)); key(p["armR"], raise_f, rot=(-160, 0, -8))
    S = spud(loc=(1.8, -0.4, 0)); S["root"].rotation_euler.z = math.radians(180); wag(S, 1, N, period=6)
    random.seed(7)
    for i in range(7):
        x = -7 + i * 2.3; y0 = 5 + random.uniform(0, 4)
        k = kid(f"run{i}", CROWD[i][0], (x, y0, 0), 0 if i % 2 else 10 * (1 if x < 0 else -1), CROWD[i][1])
        numtag(f"run{i}", NUMS[i], k["head"], color="#ffe066", size=0.9)
        scared_face(k, 2); cheer(k, 1); walk(k, 1, N, period=8, amp=55)
        side = -1 if x < 0 else 1
        key(k["root"], 1, loc=(x, y0, 0)); key(k["root"], N, loc=(x + side * 7, y0 - 18, 0)); set_interp(k["root"])
    M, rock, tr, L = meteor((-22, 60, 44), r=6); trail_dir(tr, (0.55, -0.6, -0.5))
    key(M, 1, loc=(-22, 60, 44)); key(M, N, loc=(0, 30, 22)); set_interp(M)
    c = camera((3.4, -12.5, 1.6), (0, 15, 9), lens=26)
    cam_move(c, 1, (3.4, -12.5, 1.6), (-1, 15, 9)); cam_move(c, N, (2.8, -10.5, 1.4), (0, 15, 11))
    shake_at(c, 30, N, (3.1, -11.5, 1.5), amt=0.12, seed=6)

def shot8(N):
    """Impact! The meteor stops on Pip's hand and shatters. His 8 is INFINITY."""
    world_setup(sky=RED_SKY, strength=0.8, sun=2.5, sun_rot=(60, 0, -30)); town(seed=3)
    sky_to(1, RED_SKY, 0.8); sky_to(56, RED_SKY, 0.8); sky_to(80, BLUE_SKY, 1.0)
    p = make_pip((-3, 0, 0), 90)
    key(p["armR"], 1, rot=(-150, 0, 0)); key(p["armL"], 1, rot=(0, 0, 0))
    hit, burst, gold = 22, 50, 54
    blue = numtag("PipB", "8", p["head"], color="#5fd3ff", size=1.5, sideways=True)
    gld = numtag("PipG", "8", p["head"], z=3.0, color="#ffd23f", size=2.3, strength=6, sideways=True)
    key(gld, 1, scale=0.001); pop_in(gld, gold, size=1.0, dur=10); vanish(blue, gold - 3, dur=3)
    MX, MZ = 2.3, 10.0
    M, rock, tr, L = meteor((26, 2, 28), r=3.0); trail_dir(tr, (-1, 0, -0.75))
    key(M, 1, loc=(26, 2, 28)); key(M, hit, loc=(MX, 0, MZ))
    for i, f in enumerate(range(hit, burst, 3)):         # pushing... trembling
        key(M, f, loc=(MX + (0.25 if i % 2 else -0.15), 0, MZ + (0.15 if i % 2 else -0.1)))
    vanish(M, burst, dur=3)
    # shield flash at contact
    shield_m = mat("shield", hexc("#ffe27a"), 0.3, emit=hexc("#ffe27a"), strength=6)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.07, location=(-0.6, 0, 8.0))
    ring = bpy.context.active_object; ring.data.materials.append(shield_m); ring.rotation_euler = (math.radians(90), 0, 0)
    key(ring, 1, scale=0.001); pop_in(ring, hit, size=1.8, dur=4)
    for f in range(hit + 6, burst, 4):
        key(ring, f, scale=1.6 if (f // 4) % 2 else 2.0)
    key(ring, burst, scale=2.0); key(ring, burst + 6, scale=4); key(ring, burst + 9, scale=0.001)
    # shatter
    random.seed(9)
    for i in range(26):
        ch = box(f"chunk{i}", (random.uniform(.5, 1.3),) * 3, (MX, 0, MZ), mat("meteor", (0, 0, 0)), bevel=0.1)
        key(ch, 1, scale=0.001); key(ch, burst - 1, scale=0.001); key(ch, burst, scale=1)
        a, e = random.uniform(0, 2 * math.pi), random.uniform(-0.6, 1.0)
        d = random.uniform(10, 22)
        end = (MX + math.cos(a) * d, math.sin(a) * d * 0.6 + 4, max(0.4, MZ + e * d))
        key(ch, burst, loc=(MX, 0, MZ), rot=(0, 0, 0)); key(ch, burst + 24, loc=end, rot=(random.uniform(-400, 400), random.uniform(-400, 400), 0))
        key(ch, burst + 24, scale=1); key(ch, burst + 34, scale=0.001)
    L.data.energy = 60000; L.data.keyframe_insert("energy", frame=burst); L.data.energy = 0; L.data.keyframe_insert("energy", frame=burst + 10)
    scared_face(p, 3)
    key(p["mouth"], gold + 4, scale=(0.7, 1, 4.5)); key(p["mouth"], gold + 14, scale=(1.3, 1, 2.2))
    key(p["armR"], burst + 14, rot=(-150, 0, 0)); key(p["armR"], burst + 26, rot=(-20, 0, 0))
    c = camera((0, -19, 6), (-0.3, 0, 7.5), lens=28)
    cam_move(c, 1, (0, -19, 6), (-0.3, 0, 7.5))
    shake_at(c, hit, hit + 6, (0, -18.8, 6), amt=0.3, seed=8)
    shake_at(c, burst, burst + 14, (0, -18.2, 6), amt=0.5, seed=9)
    cam_move(c, burst + 16, (0, -18, 6), (-0.3, 0, 7.5))
    cam_move(c, N, (-2.6, -12, 6.4), (-2.9, 0, 7.0))

def shot9(N):
    """Everyone cheers... then Spud's number shows up: INFINITY + 1."""
    world_setup(); town(seed=13)
    p = make_pip((-1.8, 0, 0), 10); happy_face(p, 1); cheer(p, 1)
    numtag("Pip", "8", p["head"], z=2.8, color="#ffd23f", size=1.6, strength=5, sideways=True)
    for i, (x, y) in enumerate([(-6, 2.5), (-4.2, 4.6), (4.6, 4.2), (6.4, 2.0), (-1.0, 6.4)]):
        k = kid(f"k9_{i}", CROWD[i][0], (x, y, 0), rot=math.degrees(math.atan2(-x, y)) * 0.7, hair=CROWD[i][1])
        numtag(f"k9_{i}", NUMS[i], k["head"], color="#ffe066", size=0.9)
        cheer(k, 1); laugh(k, 1 + i * 2, 66, period=6)
    br = make_brick((2.4, 7.5, 0), -10)
    numtag("Brick", "3", br["head"], z=2.9, color="#ff3b30", size=0.9, strength=3)
    S = spud(loc=(1.9, -1.4, 0)); S["root"].rotation_euler.z = math.radians(-20); wag(S, 1, N)
    tag = empty("SpudTag")
    con = tag.constraints.new('COPY_LOCATION'); con.target = S["root"]; con.use_offset = True; tag.location = (0, 0, 3.6)
    rb = mat("rainbow", hexc("#ff4fd8"), 0.3, emit=hexc("#ff4fd8"), strength=6)
    for txt, x, sw, sz in (("8", -0.75, True, 1.5), ("+1", 0.95, False, 1.2)):
        bpy.ops.object.text_add(); t = bpy.context.active_object
        t.data.body = txt; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.size = sz
        t.data.extrude = 0.1; t.data.bevel_depth = 0.03; t.data.materials.append(rb)
        t.parent = tag; t.location = (x, 0, 0); t.rotation_euler = (math.radians(90), math.radians(90 if sw else 0), 0)
    key(tag, 1, scale=0.001); pop_in(tag, 40, size=1.0, dur=10)
    key(tag, 52, rot=(0, 0, 0)); key(tag, 60, rot=(0, -6, 0)); key(tag, 68, rot=(0, 6, 0)); key(tag, 76, rot=(0, 0, 0))
    key(S["root"], 38, loc=(1.9, -1.4, 0)); key(S["root"], 44, loc=(1.9, -1.4, 0.9)); key(S["root"], 50, loc=(1.9, -1.4, 0))
    # Pip notices
    key(p["head"], 56, rot=(0, 0, 0)); key(p["head"], 62, rot=(0, 0, 40))
    key(p["armL"], 60, rot=(-170, 0, 10)); key(p["armL"], 66, rot=(0, 0, 0))
    key(p["armR"], 60, rot=(-170, 0, -10)); key(p["armR"], 66, rot=(0, 0, 0))
    scared_face(p, 64)
    c = camera((0, -14, 5), (0, 0, 4), lens=30)
    cam_move(c, 1, (0, -14, 5), (0, 0, 4)); cam_move(c, 40, (0.6, -12, 4.6), (0.8, 0, 3.8))
    cam_move(c, N, (1.8, -7.2, 3.3), (1.9, 0, 3.0))

SHOTS = {i: globals()[f"shot{i}"] for i in range(1, 10)}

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
    build(shot)
    setup_render(out, "--preview" in argv)
    bpy.context.scene.render.use_overwrite = False   # resume: skip frames already rendered
    if "--save" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=argv[argv.index("--save") + 1])
    if "--still" in argv:
        f = int(argv[argv.index("--still") + 1])
        bpy.context.scene.frame_set(f)
        bpy.context.scene.render.filepath = os.path.join(out, f"still_{shot}_{f}.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
