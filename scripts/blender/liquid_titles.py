"""Phillips Digital liquid titles (45 s, 1350 frames @ 30 fps): the Daredevil-titles grammar in brand colours.
Glossy lime liquid coats dark charcoal objects in a black void, one per shot: lightbulb (IDEA), camera (CAPTURE),
pens (DESIGN), laptop (BUILD), a city of drawer-module towers (WORLDS), then a pour floods a basin around a raised
dark "p." so it becomes the logo seen from above. Liquid = coating shader (fill front from the object's top,
rivulets ahead, glossy bead at the edge) + slow-motion drops; no fluid simulation. All numbers in CFG.
  blender -b -P scripts/blender/liquid_titles.py -- <out.blend>
"""
import bpy, sys, os, math, random
from mathutils import Vector, Euler, Matrix

OUT = sys.argv[sys.argv.index("--") + 1]
M = "tools/models/polyhaven/"
CFG = dict(
    frames=1350, fps=30, seed=4,
    lime=(0.42, 0.86, 0.04), charcoal=(0.025, 0.026, 0.028),
    shots=[  # name, first frame, last frame
        ("BULB", 1, 195), ("CAMERA", 196, 390), ("PENS", 391, 585), ("LAPTOP", 586, 780), ("CITY", 781, 1020), ("BASIN", 1021, 1350)],
    edge=0.045, streak=0.32,                         # fill-front softness, how far rivulets run ahead (fraction of height)
)
random.seed(CFG["seed"])
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; VL = bpy.context.view_layer
S.render.fps = CFG["fps"]; S.frame_start, S.frame_end = 1, CFG["frames"]
R = lambda *a: Euler([math.radians(x) for x in a])


def link(tree, a, b): tree.links.new(a, b)


def liquid_bsdf(nt):
    q = nt.nodes.new("ShaderNodeBsdfPrincipled")
    q.inputs["Base Color"].default_value = (*CFG["lime"], 1); q.inputs["Roughness"].default_value = 0.07
    q.inputs["Coat Weight"].default_value = 1.0; q.inputs["Coat Roughness"].default_value = 0.02
    q.inputs["Subsurface Weight"].default_value = 0.15; q.inputs["Subsurface Radius"].default_value = (0.2, 0.4, 0.05)
    return q


def coat_material(mat, ref, keep_texture=True):
    """wrap a material: darken its own look to charcoal satin, mix in the lime liquid below a fill front measured
    from `ref` (an empty at the object's top, scaled to its height; front 0 = dry, 1 = fully coated)"""
    m = mat.copy(); nt = m.node_tree; N = nt.nodes
    P = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    O = next((n for n in N if n.type == "OUTPUT_MATERIAL"), None)
    if P is None or O is None: return mat
    bc = P.inputs["Base Color"]
    if bc.is_linked and keep_texture:
        src = bc.links[0].from_socket; hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.15
        hs.inputs["Value"].default_value = 0.22; link(nt, src, hs.inputs["Color"]); link(nt, hs.outputs[0], bc)
    else:
        bc.default_value = (*CFG["charcoal"], 1)
    P.inputs["Roughness"].default_value = max(0.35, P.inputs["Roughness"].default_value) if not P.inputs["Roughness"].is_linked else 0.4
    # fill-front mask in the reference empty's space: hft = distance below the top, in heights
    tc = N.new("ShaderNodeTexCoord"); tc.object = ref
    sep = N.new("ShaderNodeSeparateXYZ"); link(nt, tc.outputs["Object"], sep.inputs[0])
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (14, 14, 0.6); link(nt, tc.outputs["Object"], mp.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 3; link(nt, mp.outputs[0], nz.inputs["Vector"])
    def mth(op, a, b=None, clamp=False):
        x = N.new("ShaderNodeMath"); x.operation = op; x.use_clamp = clamp
        (link(nt, a, x.inputs[0]) if not isinstance(a, (int, float)) else setattr(x.inputs[0], "default_value", a))
        if b is not None: (link(nt, b, x.inputs[1]) if not isinstance(b, (int, float)) else setattr(x.inputs[1], "default_value", b))
        return x.outputs[0]
    hft = mth("MULTIPLY", sep.outputs["Z"], -1.0)
    hft = mth("SUBTRACT", hft, mth("MULTIPLY", mth("SUBTRACT", nz.outputs["Fac"], 0.42), CFG["streak"]))   # rivulets run ahead
    fr = N.new("ShaderNodeAttribute"); fr.attribute_type = "OBJECT"; fr.attribute_name = "front"
    mask = mth("DIVIDE", mth("SUBTRACT", fr.outputs["Fac"], hft), CFG["edge"], clamp=True)
    bead = mth("MULTIPLY", mth("MULTIPLY", mask, mth("SUBTRACT", 1.0, mask)), 4.0)                     # raised leading edge
    bh = mth("ADD", mth("MULTIPLY", mask, 0.5), mth("MULTIPLY", bead, 0.8))
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.004
    link(nt, bh, bump.inputs["Height"])
    q = liquid_bsdf(nt); link(nt, bump.outputs[0], q.inputs["Normal"])
    mix = N.new("ShaderNodeMixShader"); link(nt, mask, mix.inputs[0])
    surf = O.inputs["Surface"].links[0].from_socket if O.inputs["Surface"].is_linked else P.outputs[0]
    link(nt, surf, mix.inputs[1]); link(nt, q.outputs[0], mix.inputs[2]); link(nt, mix.outputs[0], O.inputs["Surface"])
    return m


def bounds(objs):
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx


def coat_objects(objs, name, f0, f1, ease=1.0):
    """give a group of meshes the coat, with a fill front animating 0 -> 1.05 between f0 and f1"""
    VL.update(); mn, mx = bounds(objs); h = max(1e-3, mx.z - mn.z)
    ref = bpy.data.objects.new("coatref_" + name, None); S.collection.objects.link(ref)
    ref.location = ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z); ref.scale = (h, h, h)
    cache = {}
    for o in objs:
        if o.type != "MESH": continue
        for slot in o.material_slots:
            if slot.material is None: continue
            if slot.material.name not in cache: cache[slot.material.name] = coat_material(slot.material, ref)
            slot.material = cache[slot.material.name]
        if not o.material_slots:
            base = bpy.data.materials.new("charcoal"); base.use_nodes = True
            base.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*CFG["charcoal"], 1)
            base.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
            o.data.materials.append(coat_material(base, ref, keep_texture=False))
        o["front"] = 0.0; o.keyframe_insert('["front"]', frame=f0)
        o["front"] = 1.05; o.keyframe_insert('["front"]', frame=f1)
    return mn, mx


def drops(name, origin, n, f0, f1, spread=0.03, fall=0.35, size=0.006):
    """slow-motion lime drops that fall from origin between f0 and f1"""
    dm = bpy.data.materials.new("drop_" + name); dm.use_nodes = True; nt = dm.node_tree
    for nd in list(nt.nodes):
        if nd.type == "BSDF_PRINCIPLED": nt.nodes.remove(nd)
    q = liquid_bsdf(nt); link(nt, q.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=size * random.uniform(0.7, 1.3))
        d = bpy.context.active_object; d.name = f"drop_{name}{i}"; d.data.materials.append(dm); bpy.ops.object.shade_smooth()
        d.scale = (1, 1, 1.5); s0 = random.randint(f0, max(f0, f1 - 30)); p = Vector(origin) + Vector((random.uniform(-spread, spread), random.uniform(-spread, spread), 0))
        d.hide_render = True; d.keyframe_insert("hide_render", frame=s0 - 1); d.hide_render = False; d.keyframe_insert("hide_render", frame=s0)
        d.location = p; d.keyframe_insert("location", frame=s0); d.location = p - Vector((0, 0, fall)); d.keyframe_insert("location", frame=s0 + 34)
        for fc in d.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                if fc.data_path == "location": k.interpolation = "QUAD"; k.easing = "EASE_IN"


def asset(name, loc, rot=(0, 0, 0), size=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{M}{name}/{name}_2k.gltf")
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("root_" + name, None); S.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    VL.update(); mn, mx = bounds(new); c = (mn + mx) / 2
    for o in new:
        if o.parent is root: o.location -= Vector((c.x, c.y, mn.z))
    if size: root.scale = (size / max(mx - mn),) * 3
    root.location = loc; root.rotation_euler = R(*rot); VL.update()
    print(f"asset {name}: size {tuple(round(v, 3) for v in (mx - mn))}")
    return [o for o in new if o.type == "MESH"]


def strip(name, loc, rot, size, energy):
    L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y = size; L.energy = energy
    o = bpy.data.objects.new(name, L); S.collection.objects.link(o); o.location = loc; o.rotation_euler = R(*rot); o.visible_camera = False
    return o


def rig(o, s=1.0, e=1.0, top=True, kick=True):
    o = Vector(o)
    strip("rimL", o + Vector((-0.9, 0.8, 0.6)) * s, (55, 0, -135), (0.06 * s, 1.2 * s), 70 * e * s * s)
    strip("rimR", o + Vector((0.9, 0.7, 0.5)) * s, (55, 0, 135), (0.06 * s, 1.2 * s), 70 * e * s * s)
    if top: strip("top", o + Vector((0.1, 0.2, 1.3)) * s, (0, 0, 15), (0.9 * s, 0.05 * s), 40 * e * s * s)
    if kick: strip("kick", o + Vector((0.3, -1.3, 0.1)) * s, (95, 0, 12), (0.5 * s, 0.04 * s), 6 * e * s * s)


def camera(name, lens, fstop, keys, focus):
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); S.collection.objects.link(cam)
    cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.clip_start = 0.01
    aim = bpy.data.objects.new(name + "_aim", None); S.collection.objects.link(aim)
    tr = cam.constraints.new("TRACK_TO"); tr.target = aim; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for f, p, l in keys:
        cam.location = p; cam.keyframe_insert("location", frame=f); aim.location = l; aim.keyframe_insert("location", frame=f)
    fo = bpy.data.objects.new(name + "_focus", None); S.collection.objects.link(fo); fo.location = focus; cd.dof.focus_object = fo
    for ob in (cam, aim):
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.easing = "EASE_IN_OUT"
    return cam


sh = {n: (a, b) for n, a, b in CFG["shots"]}; cams = {}
# ---------------- 1 IDEA: lightbulb
P1 = Vector((0, 0, 0)); objs = asset("lightbulb_01", P1, size=0.12); mn, mx = coat_objects(objs, "bulb", sh["BULB"][0] + 25, sh["BULB"][1] + 10)
rig(P1 + Vector((0, 0, 0.06)), 0.25); drops("bulb", (mn.x + mx.x) / 2 + 0.005, 3, 120, 195) if False else drops("bulb", ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z), 4, 120, 195, spread=0.008, fall=0.18, size=0.004)
c = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, (mn.z + mx.z) / 2))
cams["BULB"] = camera("BULB", 85, 2.2, [(1, c + Vector((0.16, -0.46, 0.10)), c + Vector((0, 0, 0.02))), (195, c + Vector((-0.07, -0.40, 0.05)), c)], c)
# ---------------- 2 CAPTURE: camera
P2 = Vector((10, 0, 0)); objs = asset("Camera_01", P2, (0, 0, 20), size=0.16)
for o in [o for o in objs if "strap" in o.name]: bpy.data.objects.remove(o)
objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Camera_01")]; mn, mx = coat_objects(objs, "camera", sh["CAMERA"][0] + 15, sh["CAMERA"][1] - 20)
rig(P2 + Vector((0, 0, 0.06)), 0.32); drops("camera", (P2.x, mn.y + 0.02, mn.z), 5, 300, 390, spread=0.05, fall=0.2, size=0.005)
c = (mn + mx) / 2
cams["CAMERA"] = camera("CAMERA", 70, 5.6, [(196, c + Vector((0.20, -0.36, 0.08)), c), (390, c + Vector((0.05, -0.30, 0.03)), c + Vector((0, 0, -0.01)))], Vector((c.x, mn.y + 0.012, c.z)))   # focus on the lens front (v1 focused in front of it: all soft)
# ---------------- 3 DESIGN: pens
P3 = Vector((20, 0, 0)); objs = asset("stationery_supplies", P3, (0, 0, 0), size=0.22)
cup = next(o for o in objs if "pencilcup" in o.name); VL.update(); cmn, cmx = bounds([cup]); cc = (cmn + cmx) / 2
for i, o in enumerate(o for o in objs if "pen" in o.name and "cup" not in o.name):
    VL.update(); mw = o.matrix_world.copy(); k = max(range(3), key=lambda j: o.dimensions[j])
    lc = sum((Vector(c) for c in o.bound_box), Vector()) / 8; L = (mw.to_3x3() @ Vector([1.0 if j == k else 0.0 for j in range(3)]) * o.dimensions[k]).length
    ax = (mw.to_3x3() @ Vector([1.0 if j == k else 0.0 for j in range(3)])).normalized()
    a = 2 * math.pi * i / 7; t = math.radians(random.uniform(6, 16))
    d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
    r3 = ax.rotation_difference(d).to_matrix() @ mw.to_3x3()
    tgt = cc + Vector((0.012 * math.cos(a), 0.012 * math.sin(a), (cmx.z - cmn.z) * 0.1 + L * 0.5 * random.uniform(0.85, 1.1)))
    o.matrix_world = Matrix.Translation(tgt) @ r3.to_4x4() @ Matrix.Translation(-lc)
for o in [o for o in objs if "eraser" in o.name]: bpy.data.objects.remove(o)
objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("stationery_supplies")]; mn, mx = coat_objects(objs, "pens", sh["PENS"][0] + 15, sh["PENS"][1] - 20)
rig(P3 + Vector((0, 0, 0.08)), 0.4); drops("pens", ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z + 0.01), 5, 480, 585, spread=0.06, fall=0.15, size=0.004)
c = (mn + mx) / 2
cams["PENS"] = camera("PENS", 60, 2.6, [(391, c + Vector((-0.16, -0.42, 0.10)), c + Vector((0, 0, 0.02))), (585, c + Vector((0.10, -0.38, 0.04)), c)], c)
# ---------------- 4 BUILD: laptop
P4 = Vector((30, 0, 0)); objs = asset("classic_laptop", P4, (0, 0, -20), size=0.35); mn, mx = coat_objects(objs, "laptop", sh["LAPTOP"][0] + 15, sh["LAPTOP"][1] - 25)
rig(P4 + Vector((0, 0, 0.1)), 0.55); c = (mn + mx) / 2
cams["LAPTOP"] = camera("LAPTOP", 50, 2.8, [(586, c + Vector((0.32, -0.42, 0.22)), c), (780, c + Vector((-0.10, -0.40, 0.12)), c + Vector((0, 0, -0.02)))], c)
# ---------------- 5 WORLDS: a city of drawer-module towers
P5 = Vector((50, 0, 0)); f0, f1 = sh["CITY"]
for gx in range(-3, 4):
    for gy in range(-3, 4):
        h = random.uniform(1.2, 4.6) * (1.25 if abs(gx) + abs(gy) < 2 else 1.0); w = random.uniform(0.6, 0.9)
        bpy.ops.mesh.primitive_cube_add(size=1, location=P5 + Vector((gx * 1.15, gy * 1.15, h / 2)))
        t = bpy.context.active_object; t.name = f"tower_{gx}_{gy}"; t.scale = (w, w, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bv = t.modifiers.new("bev", "BEVEL"); bv.width = 0.025; bv.segments = 2
        parts = [t]
        for k in range(random.randint(3, 7)):                        # protruding drawer modules on the front faces
            mz = random.uniform(0.2, h - 0.3); mw = random.uniform(0.2, w * 0.7); depth = random.uniform(0.04, 0.12)
            bpy.ops.mesh.primitive_cube_add(size=1, location=t.location + Vector((random.uniform(-0.15, 0.15), -w / 2 - depth / 2, mz - h / 2)))
            d = bpy.context.active_object; d.scale = (mw, depth, random.uniform(0.12, 0.4)); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            d.modifiers.new("bev", "BEVEL").width = 0.012; parts.append(d)
        delay = int((gy + 3) * 18 + random.uniform(0, 30))
        coat_objects(parts, t.name, f0 + delay, f0 + delay + 230)
bpy.ops.mesh.primitive_plane_add(size=40, location=P5); fl = bpy.context.active_object; fm = bpy.data.materials.new("floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1); fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25
fl.data.materials.append(fm)
rig(P5 + Vector((0, 0, 2)), 4.5, e=0.8)
cams["CITY"] = camera("CITY", 35, 5.6, [(781, P5 + Vector((-4.0, -15.5, 3.4)), P5 + Vector((0, 0, 2.0))), (1020, P5 + Vector((3.0, -12.5, 2.4)), P5 + Vector((0, 1, 2.3)))], P5 + Vector((0, -3, 2)))
# ---------------- 6 the "p." basin: a pour floods around the raised dark p. -> the logo from above
P6 = Vector((110, 0, 0)); bf, bl = sh["BASIN"]                 # far from the city floor (it reached x=70)
dark = bpy.data.materials.new("basin_dark"); dark.use_nodes = True; bp = dark.node_tree.nodes["Principled BSDF"]
bp.inputs["Base Color"].default_value = (0.006, 0.006, 0.007, 1); bp.inputs["Roughness"].default_value = 0.9; bp.inputs["Specular IOR Level"].default_value = 0.1
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1.32, depth=0.06, location=P6 + Vector((0, 0, -0.03))); bpy.context.active_object.data.materials.append(dark)
bpy.ops.mesh.primitive_torus_add(major_radius=1.30, minor_radius=0.05, major_segments=128, location=P6 + Vector((0, 0, 0.05))); bpy.context.active_object.data.materials.append(dark)
fnt = bpy.data.fonts.load(os.path.abspath("public/fonts/Inter-Bold.otf")); cu = bpy.data.curves.new("p", "FONT"); cu.body = "p."; cu.font = fnt
cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = 1.5; cu.extrude = 0.18; cu.bevel_depth = 0.01
pt = bpy.data.objects.new("p_logo", cu); S.collection.objects.link(pt); pt.location = P6 + Vector((-0.08, 0, 0.18)); pt.rotation_euler = R(0, 0, -8)
pt.data.materials.append(dark)
bpy.ops.mesh.primitive_circle_add(vertices=128, radius=1.27, fill_type="NGON", location=P6 + Vector((0, 0, -0.02)))
liq = bpy.context.active_object; liq.name = "basin_liquid"
sub = liq.modifiers.new("sub", "SUBSURF"); sub.levels = 3; sub.render_levels = 3; sub.subdivision_type = "SIMPLE"
lm = bpy.data.materials.new("basin_lime"); lm.use_nodes = True; nt = lm.node_tree
for nd in list(nt.nodes):
    if nd.type == "BSDF_PRINCIPLED": nt.nodes.remove(nd)
q = liquid_bsdf(nt); link(nt, q.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); liq.data.materials.append(lm)
fill0, fill1 = bf + 30, bf + 190
liq.location.z = P6.z - 0.02; liq.keyframe_insert("location", frame=fill0); liq.location.z = P6.z + 0.27; liq.keyframe_insert("location", frame=fill1)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.035, depth=4, location=P6 + Vector((0.75, 0.5, 2.0)))   # the pour
pour = bpy.context.active_object; pour.name = "pour"; pour.data.materials.append(lm)
pour.scale = (1, 1, 0.0); pour.keyframe_insert("scale", frame=bf + 5)
pour.scale = (1, 1, 1); pour.keyframe_insert("scale", frame=bf + 30); pour.keyframe_insert("scale", frame=fill1 - 30)
pour.scale = (0.2, 0.2, 1); pour.location.z = P6.z + 2.0; pour.keyframe_insert("location", frame=fill1 - 30); pour.keyframe_insert("scale", frame=fill1 - 10)
pour.location.z = P6.z + 6.5; pour.keyframe_insert("location", frame=fill1 + 10); pour.scale = (0.0, 0.0, 1); pour.keyframe_insert("scale", frame=fill1 + 10)
rig(P6 + Vector((0, 0, 0.4)), 2.2, e=0.3, top=False, kick=False)
cams["BASIN"] = camera("BASIN", 45, 4.0, [(bf, P6 + Vector((1.2, -4.4, 1.3)), P6 + Vector((0, 0, 0.2))), (bf + 200, P6 + Vector((0.0, -1.6, 6.4)), P6 + Vector((0, -0.2, 0))),
                                             (bf + 250, P6 + Vector((0.0, -0.40, 9.6)), P6 + Vector((0, -0.36, 0))), (bl, P6 + Vector((0.0, -0.38, 9.2)), P6 + Vector((0, -0.34, 0)))], P6)
# end height 9.2-9.6 m: the whole rim stays ~100 px inside the top edge and clears the wordmark (v1 at 7 m cropped it)

# ---------------- world, film
w = bpy.data.worlds.new("void"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.002, 0.002, 0.0025, 1)
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 32; S.cycles.use_denoising = False
S.cycles.max_bounces = 6; S.cycles.glossy_bounces = 4; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"; S.use_nodes = True
for name, f0, f1 in CFG["shots"]:
    S.timeline_markers.new(name, frame=f0).camera = cams[name]
S.camera = cams["BULB"]; S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT, "objects", len(S.objects))
