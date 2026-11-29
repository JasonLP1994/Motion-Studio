"""Weapon title look-dev: CC0 Poly Haven combat props in a black void, lit by hidden strip softboxes for hard
rim highlights on metal, 85 mm macro lens at f/1.8. Saves a .blend for scripts/denoise/oidn_render.py.
  blender -b -P scripts/blender/weapon_lookdev.py -- <out.blend>
"""
import bpy, sys, math
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
M = "tools/models/polyhaven/"
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def imp(name, loc, rot, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{M}{name}/{name}_2k.gltf")
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); S.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.location, root.rotation_euler, root.scale = loc, [math.radians(a) for a in rot], (scale,) * 3
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in new:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print(f"{name}: size {tuple(round(v, 3) for v in (mx - mn))} centre {tuple(round(v, 3) for v in (mn + mx) / 2)}")
    return root

pistol = imp("service_pistol", (0, 0, 0), (90, 0, 15))
rifle = imp("bolt_action_rifle_7_62", (0.05, 0.55, 0.02), (90, 0, -20))
knife = imp("fish_knife", (-0.28, 0.25, -0.06), (90, 20, 60))
grenade = imp("stick_grenade", (0.32, 0.35, -0.05), (70, 0, 120))
ammo = imp("ammo_box", (-0.15, 1.1, -0.2), (90, 0, 30))

# black void, no visible lights; hidden strip softboxes raking from behind + a low frontal kicker
w = bpy.data.worlds.new("void"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
def strip(name, loc, rot, size, energy):
    L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y = size; L.energy = energy
    o = bpy.data.objects.new(name, L); S.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    o.visible_camera = False; o.visible_glossy = True
strip("rim_L", (-0.9, 0.9, 0.5), (60, 0, -135), (0.08, 1.4), 90)
strip("rim_R", (0.9, 0.8, 0.45), (60, 0, 135), (0.08, 1.4), 90)
strip("top", (0, 0.3, 1.2), (0, 0, 0), (1.2, 0.06), 45)
strip("kick", (0.2, -1.2, -0.3), (110, 0, 10), (0.6, 0.05), 6)

cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); S.collection.objects.link(cam); S.camera = cam
cd.lens = 85; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.8; cd.clip_start = 0.01
cam.location = (0.22, -0.62, 0.12)
tgt = bpy.data.objects.new("aim", None); S.collection.objects.link(tgt); tgt.location = (0.02, 0.0, 0.0)
tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
cd.dof.focus_object = tgt

S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 64
S.render.resolution_x, S.render.resolution_y = 1920, 1080
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"
S.frame_start = S.frame_end = 1
S.use_nodes = True                                           # compositor on (oidn_render reads its glare nodes)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
