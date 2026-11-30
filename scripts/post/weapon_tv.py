"""Weapon titles final pass: the line (blueprint) render laid ON TOP of the footage in chosen sections only (the footage\nis never dimmed): cartridge, bullet flight and rifle shots, a faint layer in the swirl, a flash on each rifle lock, and\nlines over the emblem that a bright scan line wipes away as the lime hits. Two stretched sections and the knife shot get a mirror (one half reflected across a\nthin white symmetry line). Then an old-TV finish over everything.
Old TV: brightness flicker with dips, scanlines, gate weave, line-jitter bands, a slow rolling bar, grain, curved
corners + vignette. Lime survives (all effects scale RGB together). All numbers in CFG.
  tools/ai-venv/bin/python scripts/post/weapon_tv.py <comp_dir> <lines_dir> <out_dir> [first last]
"""
import sys, os
import numpy as np
from PIL import Image

CFG = dict(
    overlays=[(91, 150, 0.85), (151, 210, 0.6), (211, 270, 0.7)],   # (first, last, peak opacity): lines ON TOP of the footage
    ramp=8,                                             # fade in/out frames for each overlay section
    swirl=(560, 640, 0.30), locks=[646 + 5 * i for i in range(7)], lock_flash=0.9, lock_decay=5,
    scan=(728, 740, 752),                               # lines over the emblem from, scan starts, scan ends (= lime hit)
    drop_from=640, drop_full=750, drop_px=40, shrink=0.07,   # must match weapon_comp.py so lines stay aligned
    flicker=0.05, dip_chance=0.035, dip=0.78, scan_period=3, scan_dark=0.86, weave_px=1.6,
    look_dir="renders/frames/weapons-look-v1",
    # mirror transitions at shot cuts: the outgoing shot's last `tail` frames slow down to `tail_out` frames while it
    # folds into symmetry; a short dissolve; the incoming shot starts mirrored and unfolds over `unfold` frames.
    cuts=[91, 151, 211, 271, 331], tail=20, tail_out=50, fold=30, dissolve=6, unfold=18,
    axis_line=0.75, axis_draw=12,                       # white symmetry line opacity and draw-on frames
    jitter_chance=0.06, jitter_px=10, roll_period=120, roll_gain=0.05, grain=5.0, vignette=0.38, corner_r=60, seed=3,
)
COMP, LINES, OUT = sys.argv[1:4]
F0, F1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 99999)
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
rng = np.random.RandomState(CFG["seed"])
NF = 1200
flick = 1 + CFG["flicker"] * np.convolve(rng.randn(NF + 8), np.ones(3) / 3, "same")[:NF]
dips = rng.rand(NF) < CFG["dip_chance"]; flick[dips] *= CFG["dip"]
weave = np.cumsum(rng.randn(NF, 2), 0); weave -= np.convolve(weave[:, 0], np.ones(15) / 15, "same")[:, None] * 0
weave = (weave - np.array([np.convolve(weave[:, k], np.ones(31) / 31, "same") for k in range(2)]).T)
weave = np.clip(weave, -1, 1) * CFG["weave_px"]
jit = rng.rand(NF) < CFG["jitter_chance"]
yy, xx = np.mgrid[0:H, 0:W]
scan_mask = np.where(yy % CFG["scan_period"] == 0, CFG["scan_dark"], 1.0).astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vig = (1 - CFG["vignette"] * np.clip(r - 0.55, 0, 1) ** 1.6).astype(np.float32)
cr = CFG["corner_r"]; cx = np.clip(np.maximum(cr - xx, xx - (W - 1 - cr)), 0, None); cy = np.clip(np.maximum(cr - yy, yy - (H - 1 - cr)), 0, None)
corner = np.clip(cr - np.sqrt(cx ** 2 + cy ** 2), 0, 1.5) / 1.5; corner[(cx == 0) | (cy == 0)] = 1
static_fx = (scan_mask * vig * corner)[..., None].astype(np.float32)


def emblem_transform(img, f):
    """the same ease-down + shrink weapon_comp.py applies from frame 640, so the line frames line up"""
    if f < CFG["drop_from"]: return img
    k = min(1.0, (f - CFG["drop_from"]) / (CFG["drop_full"] - CFG["drop_from"])); k = k * k * (3 - 2 * k)
    off = int(round(CFG["drop_px"] * k)); k2 = min(1.0, max(0.0, (f - 751) / 149)); sc = 1 - CFG["shrink"] * k2
    w2, h2 = int(W * sc), int(H * sc); small = img.resize((w2, h2), Image.LANCZOS) if sc < 1 else img
    out = Image.new("RGB", (W, H)); out.paste(small, ((W - w2) // 2, (H - h2) // 2 + off)); return out


def line_amount(f):
    """opacity of the line layer added on top of the footage (the footage itself is never dimmed)"""
    lines = 0.0
    for a0, a1, g in CFG["overlays"]:
        if a0 <= f <= a1: lines = max(lines, g * min(1, (f - a0 + 1) / CFG["ramp"], (a1 - f + 1) / CFG["ramp"]))
    s0, s1, g = CFG["swirl"]
    if s0 <= f < s1: lines = max(lines, g * min(1, (f - s0) / 15, (s1 - f) / 10))
    for lf in CFG["locks"]:
        if 0 <= f - lf < CFG["lock_decay"]: lines = max(lines, CFG["lock_flash"] * (1 - (f - lf) / CFG["lock_decay"]))
    return lines


dxc, dyc = xx - W / 2, yy - H / 2; RR = np.sqrt(dxc ** 2 + dyc ** 2).astype(np.float32); TH = np.arctan2(dyc, dxc).astype(np.float32)


def mirror(orig, clean_img, axis, keep):
    """reflect one half across a vertical line: the kept half stays original (labels intact), the other half is the
    flipped CLEAN frame (no backwards text)"""
    xa = axis * W; sx = np.round(2 * xa - xx[0]).astype(np.int32); inside = (sx >= 0) & (sx < W)
    flipped = clean_img[:, np.clip(sx, 0, W - 1)] * inside[None, :, None]          # beyond the frame edge -> black
    side = (xx[0] < xa) if keep == "right" else (xx[0] > xa)
    out = orig.copy(); out[:, side] = flipped[:, side]
    return out


def load(dirp, pre, f):
    pth = os.path.join(dirp, f"{pre}_{f:04d}.png")
    return Image.open(pth).convert("RGB") if os.path.exists(pth) else None


def overlaid(sf):
    """comp frame sf with the line overlay for that frame (footage never dimmed)"""
    img = np.asarray(load(COMP, "f", sf)).astype(np.float32) / 255
    li = load(LINES, "l", sf)
    ln = np.asarray(emblem_transform(li, sf)).astype(np.float32)[..., :1] / 255 if li is not None else np.zeros((H, W, 1), np.float32)
    a0, a1, a2 = CFG["scan"]
    if a0 <= sf < a2:                                   # lines over the emblem; a bright scan line wipes them away
        sx = -1 if sf < a1 else int(W * (sf - a1) / (a2 - a1))
        keep = (xx >= sx)[..., None].astype(np.float32) * min(1, (sf - a0 + 1) / 6)
        img = img + ln * 0.85 * keep
        if sx >= 0: img = img + np.exp(-((xx - sx) / 6.0) ** 2)[..., None].astype(np.float32) * 0.9
    else:
        img = img + ln * line_amount(sf)
    return np.clip(img, 0, 1), ln


def clean(sf, ln):
    """kaleidoscope source: the graded look frame WITHOUT annotations/cards (no mirrored text), plus the lines"""
    lk = load(CFG["look_dir"], "f", sf)
    g = np.asarray(lk.convert("L")).astype(np.float32)[..., None] / 255
    return np.clip(np.repeat(g, 3, 2) + ln * line_amount(sf), 0, 1)


def keep_side(sf):
    """the half that stays original: the brighter half of the clean frame (where the subject is)"""
    g = np.asarray(load(CFG["look_dir"], "f", sf).convert("L").resize((96, 54))).astype(np.float32)
    return "left" if g[:, :48].mean() > g[:, 48:].mean() else "right"


# edit list: each output frame is a list of layers (src frame float, mirror amount, keep side, weight)
edit, src, cuts = [], 1, CFG["cuts"]
ksides = {}
for i, c in enumerate(cuts + [901]):
    seg_end = c - 1                                     # last source frame of this shot
    has_tail = c != 901
    body_end = seg_end - CFG["tail"] if has_tail else 900
    start = src
    for sf in range(start, body_end + 1):
        k = sf - start
        layers = []
        if i > 0 and k < CFG["unfold"]:                 # incoming shot starts mirrored and unfolds
            amt = 1 - k / CFG["unfold"]; amt = amt * amt * (3 - 2 * amt)
            ks = ksides.setdefault(start, keep_side(start + 4))
            layers.append((sf, amt, ks, 1.0))
            if k < CFG["dissolve"]:                     # dissolve from the held, fully mirrored outgoing frame
                w = 1 - (k + 1) / (CFG["dissolve"] + 1)
                po = cuts[i - 1] - 1; pks = ksides[("out", po)]
                layers = [(sf, amt, ks, 1 - w), (po, 1.0, pks, w)]
        else:
            layers.append((sf, 0.0, None, 1.0))
        edit.append(layers)
    if has_tail:
        t0 = body_end + 1; ks = ksides.setdefault(("out", seg_end), keep_side(seg_end - 4))
        for j in range(CFG["tail_out"]):
            sfl = t0 + (seg_end - t0) * j / (CFG["tail_out"] - 1)
            amt = min(1.0, j / CFG["fold"]); amt = amt * amt * (3 - 2 * amt)
            edit.append([(sfl, amt, ks, 1.0)])
    src = c
TOTAL = len(edit); print("output frames:", TOTAL, "keep sides:", {str(k): v for k, v in ksides.items()})
F1 = min(F1, TOTAL)


def render_layer(sfl, amt, ks):
    s0 = int(np.floor(sfl)); s1 = min(900, s0 + 1); fr = sfl - s0
    img, ln = overlaid(s0)
    if fr > 1e-3:
        _, ln2 = overlaid(s1); ln = ln * (1 - fr) + ln2 * fr
    if amt > 0:
        base = clean(s0, ln)
        if fr > 1e-3: base = base * (1 - fr) + clean(s1, ln) * fr
        img = img * (1 - amt) + mirror(img, base, 0.5, ks) * amt
        reach = min(1.0, amt * 1.6) * (H / 2)          # the symmetry line grows from the centre with the fold
        y0, y1 = int(H / 2 - reach), int(H / 2 + reach); x0 = W // 2
        img[y0:y1, x0 - 1:x0 + 1] = np.maximum(img[y0:y1, x0 - 1:x0 + 1], CFG["axis_line"] * amt)
    return img


for f in range(F0, F1 + 1):
    img = sum(render_layer(sfl, amt, ks) * w for sfl, amt, ks, w in edit[f - 1])
    img = np.clip(img, 0, 1)
    # ---- old TV
    if jit[f]:
        y0 = rng.randint(0, H - 120); h = rng.randint(20, 110); img[y0:y0 + h] = np.roll(img[y0:y0 + h], rng.randint(-CFG["jitter_px"], CFG["jitter_px"]), axis=1)
    dx, dy = int(round(weave[f, 0])), int(round(weave[f, 1]))
    if dx or dy: img = np.roll(np.roll(img, dy, 0), dx, 1)
    roll = 1 + CFG["roll_gain"] * np.exp(-(((np.arange(H) - (f % CFG["roll_period"]) / CFG["roll_period"] * (H + 300) + 150) / 90.0) ** 2))
    img = img * roll[:, None, None].astype(np.float32) * flick[f] * static_fx
    img = img + rng.randn(H, W, 1).astype(np.float32) * (CFG["grain"] / 255)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f"f_{f:04d}.png"))
print("tv pass done ->", OUT)
