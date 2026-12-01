"""Military title opener terrain (45 s, 1350 frames @ 30 fps): a procedural heightfield drawn as thin white contour
lines on dark grey (lines come from the stored true elevation, so they stay correct while the map is flat), which rises
from a flat map into 3D relief. One camera: top-down glide -> tilt into low perspective -> low orbit -> back to
top-down. Emission-only shading (no lights needed). ANN_* empties mark lock-on targets for the HUD.
  blender -b -P scripts/blender/terrain_titles.py -- <out.blend>
"""
import bpy, sys, math
import numpy as np
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
CFG = dict(
    frames=1350, fps=30, size=60.0, res=420, amp=9.0, seed=12,
    contour_every=0.12, line_frac=0.075, frac_range=(0.02, 0.16), index_every=5, line_col=(0.92, 0.93, 0.92), index_gain=1.6, ground=(0.016, 0.017, 0.019),
    rise=(780, 900),                                      # flat map -> 3D relief
    targets=[  # id, x, y (terrain coords), lock frames for the HUD
        ("T1", -6.0, 4.0, 470, 560), ("T2", 5.5, -3.0, 560, 650), ("T3", 2.0, 7.5, 640, 715),
        ("T4", -3.0, -6.0, 930, 1040), ("CTR", 0.0, 0.0, 1180, 1350)],
)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = CFG["fps"]; S.frame_start, S.frame_end = 1, CFG["frames"]
rng = np.random.RandomState(CFG["seed"])

# ---------------- heightfield: fBm value noise + two ridges, smooth and readable as contours
n = CFG["res"]; L = CFG["size"]
xs = np.linspace(-L / 2, L / 2, n); X, Y = np.meshgrid(xs, xs)
def vnoise(freq):
    g = rng.rand(freq + 3, freq + 3)
    u = (X / L + 0.5) * freq; v = (Y / L + 0.5) * freq
    i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - i, v - j
    fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    a, b, c, d = g[j, i], g[j, i + 1], g[j + 1, i], g[j + 1, i + 1]
    return a + (b - a) * fu + (c - a) * fv + (a - b - c + d) * fu * fv
H = sum(vnoise(f) * w for f, w in ((3, 1.0), (6, 0.5), (12, 0.25), (24, 0.12)))
H = (H - H.min()) / (H.max() - H.min())
H += 0.35 * np.exp(-((X - 4) ** 2 + (Y - 6) ** 2) / 40) + 0.3 * np.exp(-((X + 8) ** 2 + (Y + 5) ** 2) / 60)
H = (H - H.min()) / (H.max() - H.min())

# ---------------- mesh with a stored elevation attribute and a "relief" shape key
verts = [(float(X[j, i]), float(Y[j, i]), 0.0) for j in range(n) for i in range(n)]
faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
me = bpy.data.meshes.new("terrain"); me.from_pydata(verts, [], faces); me.update()
ob = bpy.data.objects.new("terrain", me); S.collection.objects.link(ob)
att = me.attributes.new("h", "FLOAT", "POINT"); hv = (H.ravel() * CFG["amp"]).astype(np.float32)
att.data.foreach_set("value", hv)
# line width scales with the local slope, so lines stay hairlines on flats and saddles (no white blobs)
gy, gx = np.gradient(H * CFG["amp"], xs, xs); G = np.sqrt(gx ** 2 + gy ** 2)
fr = np.clip(CFG["line_frac"] * G / np.median(G), *CFG["frac_range"]).astype(np.float32)
me.attributes.new("lw", "FLOAT", "POINT").data.foreach_set("value", fr.ravel())
ob.shape_key_add(name="Basis"); sk = ob.shape_key_add(name="relief")
co = np.array(verts, np.float32); co[:, 2] = hv; sk.data.foreach_set("co", co.ravel())
for p in me.polygons: p.use_smooth = True
r0, r1 = CFG["rise"]
sk.value = 0.0; sk.keyframe_insert("value", frame=r0); sk.value = 1.0; sk.keyframe_insert("value", frame=r1)

# ---------------- contour material: thin lines at every contour_every of true elevation, every Nth brighter
m = bpy.data.materials.new("contours"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
a = N("ShaderNodeAttribute"); a.attribute_name = "h"
def math_(op, x, y=None):
    mm = N("ShaderNodeMath"); mm.operation = op
    Lk(x, mm.inputs[0]) if not isinstance(x, (int, float)) else setattr(mm.inputs[0], "default_value", x)
    if y is not None: Lk(y, mm.inputs[1]) if not isinstance(y, (int, float)) else setattr(mm.inputs[1], "default_value", y)
    return mm.outputs[0]
aw = N("ShaderNodeAttribute"); aw.attribute_name = "lw"
def line(every, scale):
    """1 on a contour, falling to 0 within (slope-scaled width) of the gap: constant-looking hairlines"""
    f = math_("FRACT", math_("DIVIDE", a.outputs["Fac"], every))
    d = math_("MINIMUM", f, math_("SUBTRACT", 1.0, f))
    return math_("SUBTRACT", 1.0, math_("MINIMUM", math_("DIVIDE", d, math_("MULTIPLY", aw.outputs["Fac"], scale)), 1.0))
minor = line(CFG["contour_every"], 1.0)
major = line(CFG["contour_every"] * CFG["index_every"], 1.6 / CFG["index_every"])
mask = math_("MAXIMUM", math_("MULTIPLY", minor, 0.7), math_("MULTIPLY", major, CFG["index_gain"]))
em = N("ShaderNodeEmission"); em.inputs[0].default_value = (*CFG["line_col"], 1); Lk(mask, em.inputs[1])
base = N("ShaderNodeEmission"); base.inputs[0].default_value = (*CFG["ground"], 1); base.inputs[1].default_value = 1.0
add = N("ShaderNodeAddShader"); Lk(base.outputs[0], add.inputs[0]); Lk(em.outputs[0], add.inputs[1])
out = N("ShaderNodeOutputMaterial"); Lk(add.outputs[0], out.inputs[0]); me.materials.append(m)

# ---------------- world: near-black haze for depth in the low shots
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.013, 0.015, 1)
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 12; S.cycles.max_bounces = 0; S.cycles.use_denoising = False
S.render.resolution_x, S.render.resolution_y = 1920, 1080
S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4; S.use_nodes = True
# distance fade: mist pass mixed in the compositor so far terrain melts into the background
S.world.mist_settings.start = 12; S.world.mist_settings.depth = 30; bpy.context.view_layer.use_pass_mist = True
tree = S.node_tree; tree.nodes.clear(); rl = tree.nodes.new("CompositorNodeRLayers"); mix = tree.nodes.new("CompositorNodeMixRGB")
mix.inputs[2].default_value = (0.012, 0.013, 0.015, 1); comp = tree.nodes.new("CompositorNodeComposite")
tree.links.new(rl.outputs["Mist"], mix.inputs[0]); tree.links.new(rl.outputs["Image"], mix.inputs[1]); tree.links.new(mix.outputs[0], comp.inputs[0])

# ---------------- camera path: (frame, position, look-at, lens)
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); S.collection.objects.link(cam); S.camera = cam
cd.clip_start = 0.1; cd.clip_end = 200
aim = bpy.data.objects.new("aim", None); S.collection.objects.link(aim)
tr = cam.constraints.new("TRACK_TO"); tr.target = aim; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
KEYS = [
    (1, (-8, -6, 30), (-8, -5.8, 0), 50), (360, (-1, 1, 28), (-1, 1.2, 0), 50),          # top-down glide over the map
    (420, (-2, -6, 24), (0, 2, 0), 45), (600, (5, -16, 11), (2, 4, 0.5), 35),          # tilt into a low, gliding perspective
    (720, (10, -12, 9.5), (1, 5, 1.0), 35), (780, (10, -10, 9.5), (0, 4, 1.5), 32),
    (900, (8, -17, 10.5), (-1, 2, 3.0), 28), (1080, (-14, -12, 11), (0, 2, 3.0), 28),  # low orbit above the rising relief
    (1140, (-6, -6, 18), (0, 0, 2.0), 40), (1260, (0, -0.05, 30), (0, 0, 2.0), 50), (1350, (0, -0.05, 27), (0, 0, 2.0), 50)]
for f, p, l, lens in KEYS:
    cam.location = p; cam.keyframe_insert("location", frame=f); aim.location = l; aim.keyframe_insert("location", frame=f)
    cd.lens = lens; cd.keyframe_insert("lens", frame=f)
for idb in (cam, aim, cd):
    for fc in idb.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.easing = "EASE_IN_OUT"

# ---------------- HUD lock targets: empties riding the surface (z follows the rise)
for tid, tx, ty, f0, f1 in CFG["targets"]:
    i = int(np.argmin(np.abs(xs - tx))); j = int(np.argmin(np.abs(xs - ty))); hz = float(H[j, i] * CFG["amp"])
    e = bpy.data.objects.new("ANN_" + tid, None); S.collection.objects.link(e)
    e["f0"], e["f1"], e["label"], e["dx"], e["dy"] = f0, f1, f"{tid} // ELEV {int(hz * 40)} M", 140, -90
    for fr, val in ((r0, 0.0), (r1, 1.0)):
        e.location = (tx, ty, hz * val); e.keyframe_insert("location", frame=fr)
S.render.use_overwrite = False; S.render.use_placeholder = True   # resumable: skip frames already on disk
S.render.image_settings.file_format = "PNG"
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
