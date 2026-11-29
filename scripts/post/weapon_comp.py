"""Weapon title comp pass: black-and-white grade that keeps the brand lime (re-coloured to the exact #C7F944),
thin white technical annotations tracked to the 3D parts, and the two text cards. Frames in -> frames out.
  tools/ai-venv/bin/python scripts/post/weapon_comp.py <in_dir> <out_dir> <annotations.json> [first last]
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CFG = dict(
    lime=(199, 249, 68),
    drop_from=640, drop_full=750, drop_px=40, shrink=0.07,
    line=(240, 240, 236), line_w=2, dot_r=4, ring_r=11,
    draw_frames=9, type_cps=2.2, fade_frames=6, label_size=22, label_track=3,
    font_mono="public/fonts/LiberationMono-Bold.ttf", font_head="public/fonts/Inter-Bold.otf",
    cards=[  # text, first, last, size, tracking px, anchor ("bl" bottom-left or "c" centre), y
        dict(text="PHILLIPS DIGITAL PRESENTS", f0=14, f1=82, size=24, track=10, where="bl", y=960, font="mono"),
        dict(text="PHILLIPS DIGITAL", f0=792, f1=900, size=58, track=18, where="c", y=968, font="head"),
    ],
)
IN, OUT, ANN = sys.argv[1:4]
F0, F1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 900)
os.makedirs(OUT, exist_ok=True)
A = json.load(open(ANN))["frames"]
# each annotation is drawn only during its longest run of frames where the part AND its label are on screen
MARGIN = 70
def _onscreen(r):
    lx = r["x"] + r["dx"]; ly = r["y"] + r["dy"]
    return all(MARGIN < v < 1920 - MARGIN for v in (r["x"], lx)) and all(MARGIN < v < 1080 - MARGIN for v in (r["y"], ly))
runs = {}
for fs in sorted(A, key=int):
    for r in A[fs]:
        f = int(fs); runs.setdefault(r["id"], []).append((f, _onscreen(r)))
WIN = {}
for aid, seq in runs.items():
    best, cur = None, None
    for f, ok in seq:
        if ok: cur = (cur[0], f) if cur and cur[1] == f - 1 else (f, f)
        if ok and (best is None or cur[1] - cur[0] > best[1] - best[0]): best = cur
    if best and best[1] - best[0] >= 14: WIN[aid] = best
print("annotation windows:", WIN)
mono = ImageFont.truetype(CFG["font_mono"], CFG["label_size"])
fonts = {"mono": lambda s: ImageFont.truetype(CFG["font_mono"], s), "head": lambda s: ImageFont.truetype(CFG["font_head"], s)}


def grade(img, f=900):
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255
    g = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1e-4)
    hue = (a[..., 1] >= a[..., 0]) & (a[..., 0] > a[..., 2] * 1.2) & (a[..., 1] > a[..., 2] * 1.5)
    keep = np.clip((sat - 0.25) / 0.2, 0, 1) * hue * (g > 0.12) * (f >= 750)
    if (keep > 0.9).sum() > 500:
        ref = np.percentile(g[keep > 0.9], 80)
        col = np.array(CFG["lime"], np.float32)[None, None] / 255 * np.clip(g / ref, 0, 1.15)[..., None]
    else:
        col = g[..., None]; keep = keep * 0
    o = np.repeat(g[..., None], 3, 2) * (1 - keep[..., None]) + col * keep[..., None]
    return Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8))


def tracked_text(d, xy, text, font, fill, track):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + track
    return x


def text_w(d, text, font, track):
    return sum(d.textlength(c, font=font) + track for c in text) - track


def annotate(img, f):
    rows = A.get(str(f), [])
    if not rows: return img
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for r in rows:
        if r["id"] not in WIN or not (WIN[r["id"]][0] <= f <= WIN[r["id"]][1]): continue
        age, left = f - WIN[r["id"]][0], WIN[r["id"]][1] - f
        a = min(1.0, left / CFG["fade_frames"]) if left < CFG["fade_frames"] else 1.0
        col = (*CFG["line"], int(235 * a))
        p = min(1.0, age / CFG["draw_frames"]); p = 1 - (1 - p) ** 3          # ease out
        x0, y0 = r["x"], r["y"]; ex, ey = x0 + r["dx"] * 0.55, y0 + r["dy"]; lx = x0 + r["dx"]
        d.ellipse([x0 - CFG["dot_r"], y0 - CFG["dot_r"], x0 + CFG["dot_r"], y0 + CFG["dot_r"]], fill=col)
        if age < 6:                                                            # target ring tightens onto the part
            rr = CFG["ring_r"] + (6 - age) * 5
            d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], outline=col, width=1)
        if r["id"] == "speed":                                                 # dashed trajectory along the bullet's axis
            other = [q for q in rows if q["id"] == "fmj"]
            ym = (y0 + other[0]["y"]) / 2 if other else y0 + 35
            xs = min([q["x"] for q in rows if q["id"] in ("speed", "fmj")]) - 260
            x = xs
            while x > 0:
                d.line([(x, ym), (max(0, x - 18), ym)], fill=(*CFG["line"], int(140 * a)), width=1); x -= 32
        seg1 = min(1.0, p * 2); seg2 = max(0.0, p * 2 - 1)
        d.line([(x0, y0), (x0 + (ex - x0) * seg1, y0 + (ey - y0) * seg1)], fill=col, width=CFG["line_w"])
        if seg2 > 0: d.line([(ex, ey), (ex + (lx - ex) * seg2, ey)], fill=col, width=CFG["line_w"])
        if p >= 1:
            n = int(max(0, age - CFG["draw_frames"]) * CFG["type_cps"])
            txt = r["label"][:n]
            tw = text_w(d, r["label"], mono, CFG["label_track"])
            tx = lx + 10 if r["dx"] >= 0 else lx - 10 - tw
            tracked_text(d, (tx, ey - CFG["label_size"] - 6), txt, mono, col, CFG["label_track"])
    out = img.convert("RGBA"); out.alpha_composite(ov); return out.convert("RGB")


def cards(img, f):
    d = None
    for c in CFG["cards"]:
        if not (c["f0"] <= f <= c["f1"]): continue
        a = min(1.0, (f - c["f0"]) / 10, (c["f1"] - f) / 10 if c["f1"] < 900 else 1.0)
        if d is None: ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        fnt = fonts[c["font"]](c["size"]); col = (240, 240, 236, int(255 * a))
        tw = text_w(d, c["text"], fnt, c["track"])
        x = 120 if c["where"] == "bl" else (img.width - tw) / 2
        tracked_text(d, (x, c["y"] - c["size"]), c["text"], fnt, col, c["track"])
    if d is None: return img
    out = img.convert("RGBA"); out.alpha_composite(ov); return out.convert("RGB")


for f in range(F0, F1 + 1):
    src = os.path.join(IN, f"f_{f:04d}.png")
    if not os.path.exists(src): continue
    img = Image.open(src)
    if img.size != (1920, 1080): img = img.resize((1920, 1080), Image.LANCZOS)
    if f >= CFG["drop_from"]:                                             # ease the emblem down so the ring clears the top edge
        k = min(1.0, (f - CFG["drop_from"]) / (CFG["drop_full"] - CFG["drop_from"])); k = k * k * (3 - 2 * k)
        off = int(round(CFG["drop_px"] * k))
        k2 = min(1.0, max(0.0, (f - 751) / 149)); sc = 1 - CFG["shrink"] * k2      # counter the final push-in
        w2, h2 = int(img.width * sc), int(img.height * sc)
        small = img.resize((w2, h2), Image.LANCZOS) if sc < 1 else img
        moved = Image.new("RGB", img.size, (0, 0, 0)); moved.paste(small, ((img.width - w2) // 2, (img.height - h2) // 2 + off)); img = moved
    img = cards(annotate(grade(img, f), f), f)
    img.save(os.path.join(OUT, f"f_{f:04d}.png"))
print("comp done ->", OUT)
