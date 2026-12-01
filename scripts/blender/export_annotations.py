"""Export screen positions of annotation anchors (empties named ANN_*) for every frame, using the camera each timeline
marker binds. Writes JSON: {"w":..,"h":..,"frames":{"<f>":[{"id","label","x","y","dx","dy","f0","f1"}]}}.
  blender -b <file.blend> -P scripts/blender/export_annotations.py -- <out.json>
"""
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view

OUT = sys.argv[sys.argv.index("--") + 1]
S = bpy.context.scene; W = S.render.resolution_x; H = S.render.resolution_y
marks = sorted([(m.frame, m.camera) for m in S.timeline_markers if m.camera], key=lambda t: t[0])
anns = [o for o in S.objects if o.name.startswith("ANN_")]
out = {"w": W, "h": H, "frames": {}}
for f in range(S.frame_start, S.frame_end + 1):
    live = [o for o in anns if o["f0"] <= f <= o["f1"]]
    if not live: continue
    S.frame_set(f)
    cam = ([c for fr, c in marks if fr <= f] or [S.camera])[-1]
    rows = []
    for o in live:
        co = world_to_camera_view(S, cam, o.matrix_world.translation)
        if co.z <= 0: continue
        rows.append(dict(id=o.name[4:], label=o["label"], x=round(co.x * W, 1), y=round((1 - co.y) * H, 1),
                         dx=o["dx"], dy=o["dy"], f0=o["f0"], f1=o["f1"]))
    out["frames"][str(f)] = rows
json.dump(out, open(OUT, "w"))
print("annotations:", len(anns), "anchors,", len(out["frames"]), "frames ->", OUT)
