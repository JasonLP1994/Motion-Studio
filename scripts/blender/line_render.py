"""Line (blueprint) render of a scene: every surface black, only white Freestyle edges (silhouettes, creases,
borders), same cameras and animation, no motion blur. Frames that already exist are skipped (resumable).
  blender -b <file.blend> -P scripts/blender/line_render.py -- <out_dir> [comma frame list file] [--pct 100]
"""
import bpy, sys, os

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; LIST = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else None
PCT = int(argv[argv.index("--pct") + 1]) if "--pct" in argv else 100
os.makedirs(OUT, exist_ok=True)
S = bpy.context.scene; VL = bpy.context.view_layer

# black emission override: no shading, only lines
m = bpy.data.materials.new("lines_black"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0, 0, 0, 1); o = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(em.outputs[0], o.inputs[0]); VL.material_override = m
for ob in S.objects:                                   # lights off (emission black anyway), keep render fast
    if ob.type == "LIGHT": ob.hide_render = True
S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
S.cycles.samples = 1; S.cycles.max_bounces = 0; S.render.use_motion_blur = False; S.cycles.use_denoising = False; VL.cycles.denoising_store_passes = False
S.render.resolution_percentage = PCT; S.render.film_transparent = False
S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
S.use_nodes = False
S.render.use_freestyle = True; S.render.line_thickness_mode = "ABSOLUTE"; S.render.line_thickness = 1.25
VL.use_freestyle = True
fs = VL.freestyle_settings; fs.crease_angle = 2.2  # ~126 deg
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("lines")
ls.select_by_visibility = True; ls.visibility = "VISIBLE"
ls.select_silhouette = ls.select_border = ls.select_crease = True; ls.select_external_contour = True
if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("white_lines")
ls.linestyle.color = (1, 1, 1); ls.linestyle.thickness = 1.25; ls.linestyle.alpha = 1.0
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGB"

frames = [int(x) for x in open(LIST).read().split(",")] if LIST else list(range(S.frame_start, S.frame_end + 1))
for f in frames:
    path = os.path.join(OUT, f"l_{f:04d}.png")
    if os.path.exists(path): continue
    S.frame_set(f); S.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("LINE frame", f, "done", flush=True)
print("LINE ALL DONE")
