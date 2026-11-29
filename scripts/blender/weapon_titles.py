"""Phillips Digital weapon title sequence (30 s, 900 frames @ 30 fps), black-and-white Punisher-style grammar:
macro rack-focus shots of CC0 Poly Haven weapons, tumbling bullets and falling casings, then every object swirls and
locks into the Phillips Digital "p." emblem (rifles = the ring, ~300 cartridges = the p.), which catches the brand
lime from a disc behind it. All words/timings in CFG. Grade to B&W (keeping lime) + text cards happen in the comp pass.
  blender -b -P scripts/blender/weapon_titles.py -- <out.blend>
"""
import bpy, sys, math, random
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1]
M = "tools/models/polyhaven/"
CFG = dict(
    frames=900, fps=30, res=(1920, 1080),
    shots=[  # name, first frame (markers bind cameras)
        ("A_PISTOL", 1), ("B1_ROUND", 91), ("B2_FLIGHT", 151), ("C1_SCOPE", 211), ("C2_KNIFE", 271), ("D_GRENADE", 331),
        ("E_DRIFT", 451), ("F_LOCK", 601), ("G_EMBLEM", 751)],
    emblem=dict(origin=(100.0, 0.0, 0.0), ring_r=1.22, rifles=7, glyph="p.", glyph_h=1.20, glyph_tilt=-8.0,
                glyph_font="public/fonts/Inter-Bold.otf", spacing=0.038, lock=(640, 742), settle=6),
    lime=(0.62, 0.96, 0.10), lime_on=(752, 772), lime_disc_r=1.17, lime_emit=0.75, cart_scale=3.0,
    seed=7,
)
random.seed(CFG["seed"])
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; VL = bpy.context.view_layer
S.render.fps = CFG["fps"]; S.frame_start, S.frame_end = 1, CFG["frames"]
R = lambda *a: Euler([math.radians(x) for x in a])


# ---------------- assets as instanceable collections, centred on their bounds
def asset(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{M}{name}/{name}_2k.gltf")
    new = [o for o in bpy.data.objects if o not in before]
    col = bpy.data.collections.new("A_" + name)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    VL.update()
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in new:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    col.instance_offset = (mn + mx) / 2
    col["size"] = list(mx - mn)
    print(f"asset {name}: size {tuple(round(v, 3) for v in (mx - mn))}")
    return col


def inst(col, loc, rot=(0, 0, 0), scale=1.0, name=None):
    e = bpy.data.objects.new(name or col.name, None); e.instance_type = "COLLECTION"; e.instance_collection = col
    e.location = loc; e.rotation_euler = R(*rot); e.scale = (scale,) * 3; S.collection.objects.link(e); return e


A = {n: asset(n) for n in ("service_pistol", "bolt_action_rifle_7_62", "fish_knife", "stick_grenade", "ammo_box")}


# ---------------- procedural cartridge (7.62-ish: brass case + copper bullet, tip along +Z) and empty casing
def mat(name, base, metal=1.0, rough=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    return m


def cartridge(name, with_bullet=True):
    col = bpy.data.collections.new(name)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0060, depth=0.051, location=(0, 0, 0.0255))
    case = bpy.context.active_object; case.data.materials.append(mat("brass", (0.80, 0.62, 0.32), 1.0, 0.22))
    bpy.ops.object.shade_smooth(); parts = [case]
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0064, depth=0.003, location=(0, 0, 0.0015))   # rim
    parts.append(bpy.context.active_object); parts[-1].data.materials.append(case.data.materials[0])
    if with_bullet:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.0042, location=(0, 0, 0.051))
        b = bpy.context.active_object; b.scale = (1, 1, 6.0); b.data.materials.append(mat("copper", (0.78, 0.42, 0.28), 1.0, 0.2))
        bpy.ops.object.shade_smooth(); parts.append(b)
        bpy.ops.object.select_all(action="DESELECT")
        # keep only the upper half of the stretched sphere (ogive), by moving it so its equator sits on the case mouth
        b.location.z = 0.051
    for p in parts:
        for c in list(p.users_collection): c.objects.unlink(p)
        col.objects.link(p)
    return col


CART = cartridge("C_cartridge"); CASE = cartridge("C_casing", with_bullet=False)


def bullet_only(name):
    """a fired bullet: flat-based copper slug with an ogive nose, tip along +Z"""
    col = bpy.data.collections.new(name); cu_m = mat("copper2", (0.78, 0.42, 0.28), 1.0, 0.18)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0039, depth=0.019, location=(0, 0, 0.0095))
    a = bpy.context.active_object; a.data.materials.append(cu_m); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.0039, location=(0, 0, 0.0185))   # its lower half stays inside the body
    b = bpy.context.active_object; b.scale = (1, 1, 4.6); b.data.materials.append(cu_m); bpy.ops.object.shade_smooth()
    for o in (a, b):
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    return col


SLUG = bullet_only("C_bullet")


def ann(aid, point, f0, f1, label, dx=120, dy=-80, parent=None):
    """an annotation anchor: the comp pass draws a dot here, a thin leader (dx, dy px) and the label"""
    e = bpy.data.objects.new("ANN_" + aid, None); S.collection.objects.link(e); e.location = point
    e["f0"], e["f1"], e["label"], e["dx"], e["dy"] = f0, f1, label, dx, dy
    if parent is not None:
        VL.update(); mw = e.matrix_world.copy(); e.parent = parent; e.matrix_world = mw
    return e

# ---------------- world, film
w = bpy.data.worlds.new("void"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 48
S.cycles.max_bounces = 6; S.cycles.glossy_bounces = 4; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y = CFG["res"]; S.render.resolution_percentage = 100
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
S.use_nodes = True


def strip(name, loc, rot, size, energy, parent=None, colour=(1, 1, 1)):
    L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y = size; L.energy = energy; L.color = colour
    o = bpy.data.objects.new(name, L); S.collection.objects.link(o); o.location = loc; o.rotation_euler = R(*rot)
    o.visible_camera = False
    return o


def rig(o, scale=1.0, e=1.0):
    """hidden raking strips from behind left/right + a top strip + a faint low kicker, around point o"""
    o = Vector(o)
    strip("rimL", o + Vector((-0.9, 0.9, 0.5)) * scale, (60, 0, -135), (0.08 * scale, 1.4 * scale), 90 * e * scale ** 2)
    strip("rimR", o + Vector((0.9, 0.8, 0.45)) * scale, (60, 0, 135), (0.08 * scale, 1.4 * scale), 90 * e * scale ** 2)
    strip("top", o + Vector((0, 0.3, 1.2)) * scale, (0, 0, 0), (1.2 * scale, 0.06 * scale), 45 * e * scale ** 2)
    strip("kick", o + Vector((0.2, -1.2, -0.3)) * scale, (110, 0, 10), (0.6 * scale, 0.05 * scale), 5 * e * scale ** 2)


def key(o, f, loc=None, rot=None, interp="BEZIER"):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)


def camera(name, lens, fstop, keys, focus_keys=None):
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); S.collection.objects.link(cam)
    cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.clip_start = 0.005; cd.sensor_width = 36
    aim = bpy.data.objects.new(name + "_aim", None); S.collection.objects.link(aim)
    tr = cam.constraints.new("TRACK_TO"); tr.target = aim; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for f, pos, look in keys:
        cam.location = pos; cam.keyframe_insert("location", frame=f); aim.location = look; aim.keyframe_insert("location", frame=f)
    fo = bpy.data.objects.new(name + "_focus", None); S.collection.objects.link(fo); cd.dof.focus_object = fo
    for f, p in (focus_keys or [(keys[0][0], keys[0][2])]):
        fo.location = p; fo.keyframe_insert("location", frame=f)
    for ob in (cam, aim, fo):
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.easing = "EASE_IN_OUT"
    return cam


def sweep(name, a, b, f0, f1, rot, size, energy):
    """a strip light travelling a -> b so a highlight runs along the metal"""
    o = strip(name, a, rot, size, energy)
    key(o, f0, loc=Vector(a)); key(o, f1, loc=Vector(b))
    return o


cams = {}
# ---------------- A: pistol macro, highlight runs along the slide, focus racks muzzle -> hammer
PA = Vector((0, 0, 0)); ps = Vector(A["service_pistol"]["size"])
inst(A["service_pistol"], PA)
rig(PA, 0.6, e=0.55)
sweep("A_sweep", PA + Vector((-0.6, -0.15, 0.35)), PA + Vector((0.6, -0.15, 0.35)), 1, 90, (25, 0, 0), (0.03, 0.5), 16)
top = PA + Vector((0, 0, ps.z * 0.30))
cams["A_PISTOL"] = camera("A_PISTOL", 100, 2.0,
    [(1, top + Vector((0.20, -0.30, 0.03)), top + Vector((0.06, 0, 0))), (90, top + Vector((-0.02, -0.27, 0.05)), top + Vector((-0.06, 0, 0)))],
    [(1, top + Vector((0.14, 0, 0))), (30, top + Vector((0.12, 0, 0))), (78, top + Vector((-0.13, 0, 0)))])

# ---------------- B1: one cartridge in extreme macro, turning on its axis; the lens glides base -> tip
PB = Vector((20, 0, 0)); rig(PB, 0.35, e=0.8)
hero = inst(CART, PB + Vector((-0.038, 0, 0)), name="B1_round"); hero.rotation_mode = "ZYX"
key(hero, 91, rot=Euler((0, math.radians(90), 0), "ZYX")); key(hero, 150, rot=Euler((0, math.radians(90), math.radians(140)), "ZYX"))
for fc in hero.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
sweep("B1_sweep", PB + Vector((-0.25, -0.08, 0.15)), PB + Vector((0.25, -0.08, 0.15)), 91, 150, (35, 0, 0), (0.015, 0.25), 6)
cams["B1_ROUND"] = camera("B1_ROUND", 100, 2.0,
    [(91, PB + Vector((-0.045, -0.15, 0.012)), PB + Vector((-0.025, 0, 0))), (150, PB + Vector((0.035, -0.14, 0.016)), PB + Vector((0.028, 0, 0)))],
    [(91, PB + Vector((-0.025, -0.006, 0))), (150, PB + Vector((0.028, -0.004, 0)))])

# ---------------- B2: the bullet in flight, extreme slow motion, side-tracking; thin shock rings peel off behind it
PB2 = Vector((30, 0, 0)); rig(PB2, 0.5, e=1.4)
sweep("B2_sweep", PB2 + Vector((-0.5, -0.06, 0.12)), PB2 + Vector((0.5, -0.06, 0.12)), 151, 210, (30, 0, 0), (0.02, 0.2), 10)
slug = inst(SLUG, PB2, scale=1.3, name="B2_slug"); slug.rotation_mode = "ZYX"
x0, x1 = -0.42, 0.42
key(slug, 151, loc=PB2 + Vector((x0, 0, 0)), rot=Euler((0, math.radians(90), 0), "ZYX"))
key(slug, 210, loc=PB2 + Vector((x1, 0, 0)), rot=Euler((0, math.radians(90), math.radians(4 * 360)), "ZYX"))
for fc in slug.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
bx = lambda f: x0 + (x1 - x0) * (f - 151) / 59
cams["B2_FLIGHT"] = camera("B2_FLIGHT", 100, 2.4,
    [(f, PB2 + Vector((bx(f) + 0.01, -0.24, 0.016)), PB2 + Vector((bx(f) + 0.024, 0, 0))) for f in range(151, 211, 10)] + [(210, PB2 + Vector((bx(210) + 0.01, -0.24, 0.016)), PB2 + Vector((bx(210) + 0.024, 0, 0)))],
    [(f, PB2 + Vector((bx(f) + 0.02, 0, 0))) for f in range(151, 211, 10)] + [(210, PB2 + Vector((bx(210) + 0.02, 0, 0)))])
for ob in (cams["B2_FLIGHT"], bpy.data.objects["B2_FLIGHT_aim"], bpy.data.objects["B2_FLIGHT_focus"]):
    for fc in ob.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ---------------- C: rifle scope glide, then knife edge
PC = Vector((40, 0, 0)); rs = Vector(A["bolt_action_rifle_7_62"]["size"])
inst(A["bolt_action_rifle_7_62"], PC); rig(PC, 1.0)
scope = PC + Vector((0, 0, rs.z * 0.30))
sweep("C_sweep", scope + Vector((0.7, -0.3, 0.3)), scope + Vector((-0.7, -0.3, 0.3)), 211, 270, (30, 0, 0), (0.03, 0.6), 40)
cams["C1_SCOPE"] = camera("C1_SCOPE", 100, 2.0,
    [(211, scope + Vector((0.30, -0.26, 0.02)), scope + Vector((0.12, 0, 0))), (270, scope + Vector((-0.12, -0.26, 0.04)), scope + Vector((-0.10, 0, 0)))],
    [(211, scope + Vector((0.12, 0, 0))), (270, scope + Vector((-0.10, 0, 0)))])
PK = Vector((40, 3, 0)); inst(A["fish_knife"], PK, (0, 90, 0)); rig(PK, 0.4)   # model stands blade-up: lay it flat
sweep("C2_sweep", PK + Vector((-0.3, -0.1, 0.2)), PK + Vector((0.3, -0.1, 0.2)), 271, 330, (35, 0, 0), (0.02, 0.3), 14)
cams["C2_KNIFE"] = camera("C2_KNIFE", 100, 2.2,
    [(271, PK + Vector((-0.10, -0.18, 0.02)), PK + Vector((-0.03, 0, 0))), (330, PK + Vector((0.06, -0.17, 0.03)), PK + Vector((0.04, 0, 0)))],
    [(271, PK + Vector((-0.04, 0, 0))), (330, PK + Vector((0.05, 0, 0)))])

# ---------------- D: grenade turning in the foreground, ammo box behind, slow orbit
PD = Vector((60, 0, 0)); inst(A["ammo_box"], PD, (0, 0, 25)); rig(PD, 0.8)
g = inst(A["stick_grenade"], PD + Vector((0.12, -0.38, 0.02)), (0, 0, 20), name="D_grenade")
key(g, 331, rot=R(0, 0, 20)); key(g, 450, rot=R(8, 0, 75))
cams["D_GRENADE"] = camera("D_GRENADE", 60, 2.4,
    [(331, PD + Vector((0.45, -0.95, 0.10)), PD + Vector((0.05, -0.2, 0.02))), (450, PD + Vector((-0.30, -1.0, 0.16)), PD + Vector((0.0, -0.1, 0.04)))],
    [(331, PD + Vector((0.12, -0.38, 0.02))), (395, PD + Vector((0.12, -0.38, 0.02))), (430, PD + Vector((0, 0, 0.05)))])

# ---------------- E/F/G: the emblem. Targets: rifles tangent on a ring; cartridges fill the "p." glyph, tip to camera.
E = CFG["emblem"]; O = Vector(E["origin"]); rig(O, 3.2, e=0.9)
fnt = bpy.data.fonts.load(E["glyph_font"]); cu = bpy.data.curves.new("glyph", "FONT"); cu.body = E["glyph"]; cu.font = fnt
cu.align_x = "CENTER"; cu.align_y = "CENTER"; gob = bpy.data.objects.new("glyph", cu); S.collection.objects.link(gob)
VL.update(); dg = bpy.context.evaluated_depsgraph_get(); gm = bpy.data.meshes.new_from_object(gob.evaluated_get(dg))
xs = [v.co.x for v in gm.vertices]; ys = [v.co.y for v in gm.vertices]
gs = E["glyph_h"] / (max(ys) - min(ys)); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
bvh = BVHTree.FromPolygons([v.co for v in gm.vertices], [p.vertices for p in gm.polygons])
targets = []; sp = E["spacing"] / gs; tilt = math.radians(E["glyph_tilt"])
yy = min(ys); row = 0
while yy <= max(ys):
    xx = min(xs) + (sp / 2 if row % 2 else 0)
    while xx <= max(xs):
        hit = bvh.ray_cast(Vector((xx, yy, 1)), Vector((0, 0, -1)))
        if hit[0] is not None:
            lx, lz = (xx - cx) * gs, (yy - cy) * gs
            rx, rz = lx * math.cos(tilt) - lz * math.sin(tilt), lx * math.sin(tilt) + lz * math.cos(tilt)
            targets.append(Vector((rx - 0.08, 0.0, rz)))
        xx += sp
    yy += sp * 0.87; row += 1
bpy.data.objects.remove(gob)
print("glyph cartridges:", len(targets))

lock0, lock1 = E["lock"]
objs = []  # (object, target loc, target rot, lock frame)
for i in range(E["rifles"]):
    a = 2 * math.pi * i / E["rifles"] + 0.3
    tl = O + Vector((E["ring_r"] * math.cos(a), 0.03, E["ring_r"] * math.sin(a)))
    tr = Euler((0, -(a + math.pi / 2), 0))                        # long axis tangent to the ring, side to camera
    e = inst(A["bolt_action_rifle_7_62"], tl, name=f"E_rifle{i}")
    objs.append((e, tl, tr, lock0 + 6 + i * 5))
order = sorted(range(len(targets)), key=lambda k: math.atan2(targets[k].z, targets[k].x))
for rank, k in enumerate(order):
    tl = O + targets[k]
    e = inst(CART, tl, scale=CFG["cart_scale"], name=f"E_cart{k}")
    objs.append((e, tl, Euler((math.radians(90), 0, 0)), lock0 + 44 + int((lock1 - lock0 - 50) * rank / max(1, len(order) - 1))))
# hero props drift through the foreground of the wide shot, then leave frame
for nm, off in (("service_pistol", (-1.6, -1.6, 0.4)), ("fish_knife", (1.4, -1.9, -0.5)), ("stick_grenade", (2.0, -1.2, 0.7)), ("ammo_box", (-2.2, -0.8, -0.8))):
    e = inst(A[nm], O + Vector(off), (random.uniform(-30, 30), random.uniform(0, 360), random.uniform(-30, 30)), name=f"E_hero_{nm}")
    key(e, 451, loc=O + Vector(off), rot=e.rotation_euler.copy())
    key(e, 640, loc=O + Vector(off) * 2.6 + Vector((0, -1.5, 0)), rot=Euler([x + random.uniform(0.8, 1.6) for x in e.rotation_euler]))

# swirl -> lock: orbit around the emblem centre with a shrinking radius, then ease into the target with a small settle
for e, tl, trot, fl in objs:
    th0 = random.uniform(0, 2 * math.pi); r0 = random.uniform(1.9, 3.6); dy = random.uniform(-1.4, 1.2)
    spin = Euler((random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(-6, 6)))
    rot0 = Euler((random.uniform(0, 6.3), random.uniform(0, 6.3), random.uniform(0, 6.3)))
    start = 451 if e.name.startswith("E_cart") is False else random.randint(451, 520)
    f = start
    while f < fl - 14:
        t = (f - 451) / max(1, fl - 451)
        th = th0 + t * 4.2; r = r0 * (1 - 0.45 * t)
        pos = O + Vector((r * math.cos(th), dy * (1 - 0.6 * t), r * math.sin(th) * 0.62))
        key(e, f, loc=pos, rot=Euler([rot0[j] + spin[j] * t for j in range(3)]))
        f += 12
    over = tl + Vector((0, -0.10, 0))
    key(e, fl, loc=over, rot=trot); key(e, fl + E["settle"], loc=tl, rot=trot)
    if start > 451:                                               # cartridges appear in the swirl over time
        e.hide_render = True; e.keyframe_insert("hide_render", frame=start - 1); e.hide_render = False; e.keyframe_insert("hide_render", frame=start)

# the lime: a disc behind the ring lights up once the emblem locks (dark "p." reads against a lime circle, like the logo)
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=CFG["lime_disc_r"], fill_type="NGON", location=O + Vector((0, 0.22, 0)), rotation=(math.radians(90), 0, 0))
disc = bpy.context.active_object; disc.name = "lime_disc"
dm = bpy.data.materials.new("lime"); dm.use_nodes = True; nt = dm.node_tree; nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*CFG["lime"], 1); outn = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(em.outputs[0], outn.inputs[0]); disc.data.materials.append(dm)
s_ = em.inputs[1]; l0, l1 = CFG["lime_on"]
s_.default_value = 0.0; s_.keyframe_insert("default_value", frame=l0); s_.default_value = CFG["lime_emit"]; s_.keyframe_insert("default_value", frame=l1)
sweep("G_sweep", O + Vector((-3.0, -1.6, 2.0)), O + Vector((3.0, -1.6, 2.0)), 760, 900, (40, 0, 0), (0.1, 3.0), 120)

C0 = O + Vector((0, 0, 0))
cams["E_DRIFT"] = camera("E_DRIFT", 35, 2.8, [(451, O + Vector((0.6, -2.4, 0.3)), C0 + Vector((0.4, 0, 0))), (600, O + Vector((0.1, -4.6, 0.2)), C0)], [(451, O + Vector((0.3, -0.6, 0))), (600, C0)])
cams["F_LOCK"] = camera("F_LOCK", 40, 5.6, [(601, O + Vector((-0.5, -5.2, -0.2)), C0), (750, O + Vector((0.0, -7.1, -0.26)), C0 + Vector((0, 0, -0.26)))], [(601, C0)])
cams["G_EMBLEM"] = camera("G_EMBLEM", 40, 5.6, [(751, O + Vector((0.0, -7.1, -0.26)), C0 + Vector((0, 0, -0.26))), (900, O + Vector((0.0, -6.75, -0.26)), C0 + Vector((0, 0, -0.26)))], [(751, C0)])

for name, f0 in CFG["shots"]:
    S.timeline_markers.new(name, frame=f0).camera = cams[name]
S.camera = cams["A_PISTOL"]

# ---------------- annotations: pick a point on screen at a frame; a ray from that camera pins the anchor to the surface hit
ANNS = [  # id, pick frame, screen x, y (0-1, top-left origin), first, last, label, leader dx, dy (px), follow object
    ("slide", 20, 0.42, 0.10, 12, 84, "SLIDE // 9 MM", 170, 120, None),
    ("trigger", 40, 0.74, 0.62, 34, 84, "TRIGGER // 4.5 LB", -200, 110, None),
    ("round", 100, 0.62, 0.45, 98, 146, "7.62 \u00d7 51 MM", 160, 150, "B1_round"),
    ("case", 112, 0.30, 0.52, 110, 146, "BRASS CASE", -170, 120, "B1_round"),
    ("speed", 160, 0.55, 0.50, 158, 206, "838 M/S", 160, -130, "B2_slug"),
    ("fmj", 170, 0.47, 0.51, 168, 206, "7.62 FMJ // 9.5 G", -190, 120, "B2_slug"),
    ("optic", 220, 0.62, 0.30, 218, 266, "OPTIC // 4\u00d7", 160, -110, None),
    ("edge", 285, 0.86, 0.44, 280, 326, "GRIP // WALNUT", 170, 120, None),
    ("fuse", 345, 0.80, 0.32, 340, 392, "FUSE // 4.5 S", -310, -60, None),
    ("ammo", 415, 0.70, 0.72, 405, 446, "7.62 \u00d7 54R // 440 RDS", 200, -130, None),
]
marks = sorted([(m.frame, m.camera) for m in S.timeline_markers], key=lambda t: t[0])
for aid, fp, sx, sy, f0, f1, label, dx, dy, follow in ANNS:
    S.frame_set(fp); VL.update(); dg = bpy.context.evaluated_depsgraph_get()
    cam = [c for fr, c in marks if fr <= fp][-1]
    vf = [cam.matrix_world @ v for v in cam.data.view_frame(scene=S)]   # tr, br, bl, tl
    org = cam.matrix_world.translation; hit = False
    for rad in [0.0] + [0.02 * k for k in range(1, 16)]:              # spiral out from the pick to the nearest surface
        for ang in ([0] if rad == 0 else range(0, 360, 30)):
            px = min(0.97, max(0.03, sx + rad * math.cos(math.radians(ang)) * 0.5625)); py = min(0.95, max(0.05, sy + rad * math.sin(math.radians(ang))))
            top = vf[3].lerp(vf[0], px); bot = vf[2].lerp(vf[1], px); pt = top.lerp(bot, py)
            hit, loc, nrm, idx, obj, mtx = S.ray_cast(dg, org, (pt - org).normalized())
            if hit: break
        if hit: break
    if not hit:
        print("annotation miss:", aid); continue
    ann(aid, loc + nrm * 0.0005, f0, f1, label, dx, dy, parent=bpy.data.objects[follow] if follow else None)
    print("annotation", aid, "on", obj.name if obj else "?")
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT, "objects", len(S.objects))

