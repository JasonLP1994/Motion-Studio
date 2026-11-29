"""Weapon titles final pass: the line (blueprint) render laid ON TOP of the footage in chosen sections only (the footage\nis never dimmed): cartridge, bullet flight and rifle shots, a faint layer in the swirl, a flash on each rifle lock, and\nlines over the emblem that a bright scan line wipes away as the lime hits. Then an old-TV finish over everything.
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
    jitter_chance=0.06, jitter_px=10, roll_period=120, roll_gain=0.05, grain=5.0, vignette=0.38, corner_r=60, seed=3,
)
COMP, LINES, OUT = sys.argv[1:4]
F0, F1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 900)
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
rng = np.random.RandomState(CFG["seed"])
NF = 901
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


for f in range(F0, F1 + 1):
    cp = os.path.join(COMP, f"f_{f:04d}.png")
    if not os.path.exists(cp): continue
    img = np.asarray(Image.open(cp).convert("RGB")).astype(np.float32) / 255
    lp = os.path.join(LINES, f"l_{f:04d}.png")
    ln = np.asarray(emblem_transform(Image.open(lp).convert("RGB"), f)).astype(np.float32)[..., :1] / 255 if os.path.exists(lp) else np.zeros((H, W, 1), np.float32)
    l = line_amount(f)
    a0, a1, a2 = CFG["scan"]
    if a0 <= f < a2:                                    # lines over the emblem; a bright scan line wipes them away
        sx = -1 if f < a1 else int(W * (f - a1) / (a2 - a1))
        keep = (xx >= sx)[..., None].astype(np.float32) * min(1, (f - a0 + 1) / 6)
        img = img + ln * 0.85 * keep
        if sx >= 0:
            img = img + np.exp(-((xx - sx) / 6.0) ** 2)[..., None].astype(np.float32) * 0.9
    else:
        img = img + ln * l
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
