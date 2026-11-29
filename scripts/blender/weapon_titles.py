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
        ("A_PISTOL", 1), ("B_BULLETS", 91), ("C1_SCOPE", 211), ("C2_KNIFE", 271), ("D_GRENADE", 331),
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

# ---------------- B: bullets tumble in the void, casings fall past the lens, rack focus to the rifle bolt behind
PB = Vector((20, 0, 0)); rig(PB, 0.7)
for i in range(16):
    p = PB + Vector((random.uniform(-0.28, 0.28), random.uniform(-0.15, 0.25), random.uniform(-0.12, 0.16)))
    e = inst(CART, p, (random.uniform(0, 360), random.uniform(0, 360), random.uniform(0, 360)), name=f"B_cart{i}")
    r0 = e.rotation_euler.copy(); key(e, 91, loc=p, rot=r0)
    key(e, 210, loc=p + Vector((random.uniform(-0.02, 0.02), 0, -0.07)), rot=Euler([r0.x + random.uniform(0.6, 1.6), r0.y + random.uniform(0.3, 1.2), r0.z]))
for i in range(10):
    x = random.uniform(-0.18, 0.18); y = random.uniform(-0.42, -0.22); f0 = 95 + i * 11
    e = inst(CASE, PB + Vector((x, y, 0.32)), (random.uniform(0, 360),) * 3, name=f"B_case{i}")
    key(e, f0, loc=PB + Vector((x, y, 0.32)), rot=e.rotation_euler.copy())
    key(e, f0 + 22, loc=PB + Vector((x * 1.2, y, -0.32)), rot=Euler([e.rotation_euler.x + 6, e.rotation_euler.y + 3, 0]))
for o in [o for o in S.objects if o.name.startswith("B_case")]:
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
rifleB = inst(A["bolt_action_rifle_7_62"], PB + Vector((0.1, 0.55, 0.0)))
cams["B_BULLETS"] = camera("B_BULLETS", 85, 1.8,
    [(91, PB + Vector((0.05, -0.75, 0.04)), PB + Vector((0, 0, 0))), (210, PB + Vector((-0.04, -0.66, 0.06)), PB + Vector((0, 0.1, 0.0)))],
    [(91, PB + Vector((0, -0.05, 0))), (165, PB + Vector((0, -0.02, 0))), (200, PB + Vector((0.1, 0.55, 0.02)))])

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
cams["F_LOCK"] = camera("F_LOCK", 40, 5.6, [(601, O + Vector((-0.5, -5.2, -0.2)), C0), (750, O + Vector((0.0, -7.4, 0.0)), C0)], [(601, C0)])
cams["G_EMBLEM"] = camera("G_EMBLEM", 40, 5.6, [(751, O + Vector((0.0, -6.9, 0.0)), C0 + Vector((0, 0, -0.12))), (900, O + Vector((0.0, -6.4, 0.0)), C0 + Vector((0, 0, -0.12)))], [(751, C0)])

for name, f0 in CFG["shots"]:
    S.timeline_markers.new(name, frame=f0).camera = cams[name]
S.camera = cams["A_PISTOL"]
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT, "objects", len(S.objects))
