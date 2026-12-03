"""Liquid titles comp pass: re-colour the liquid to the exact brand lime (keeps shading), drifting smoke near the lens,
vignette + fine grain, the story words (IDEA / CAPTURE / DESIGN / BUILD / WORLDS) and the closing wordmark.
  tools/ai-venv/bin/python scripts/post/liquid_comp.py <in_dir> <out_dir> [first last] [--prefix f]
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

CFG = dict(
    lime=(199, 249, 68),
    words=[("IDEA", 30, 170), ("CAPTURE", 225, 365), ("DESIGN", 420, 560), ("BUILD", 615, 755), ("WORLDS", 820, 990)],
    word_size=30, word_track=16, word_pos=(120, 930), word_font="public/fonts/LiberationMono-Bold.ttf",
    mark=("PHILLIPS DIGITAL", 1250, 1350), mark_size=54, mark_track=18, mark_y=1000, mark_font="public/fonts/Inter-Bold.otf",
    smoke=0.10, vignette=0.42, grain=3.5, seed=2,
)
args = [a for a in sys.argv[1:] if not a.startswith("--")]
IN, OUT = args[0], args[1]; F0, F1 = (int(args[2]), int(args[3])) if len(args) > 3 else (1, 1350)
PRE = sys.argv[sys.argv.index("--prefix") + 1] if "--prefix" in sys.argv else "f"
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080; rng = np.random.RandomState(CFG["seed"])
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vig = (1 - CFG["vignette"] * np.clip(r - 0.5, 0, 1) ** 1.5)[..., None].astype(np.float32)
# smoke: two soft noise layers, made once, drifted per frame
def soft_noise(scale, seed):
    g = np.random.RandomState(seed).rand(H // scale + 2, W // scale + 2).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((W + 2 * scale * 8, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(scale * 0.8))
    return np.asarray(im).astype(np.float32) / 255
S1, S2 = soft_noise(90, 1), soft_noise(45, 2)
fw = ImageFont.truetype(CFG["word_font"], CFG["word_size"]); fm = ImageFont.truetype(CFG["mark_font"], CFG["mark_size"])


def grade(a):
    g = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1e-4)
    hue = (a[..., 1] >= a[..., 0] * 0.95) & (a[..., 1] > a[..., 2] * 1.4)
    keep = np.clip((sat - 0.18) / 0.2, 0, 1) * hue
    ref = 0.82
    col = np.array(CFG["lime"], np.float32)[None, None] / 255 * np.clip(g / ref, 0, 1.08)[..., None]
    out = a * (1 - keep[..., None]) + col * keep[..., None]
    neutral = np.repeat(g[..., None], 3, 2)                             # everything else (charcoal, white highlights): neutral
    return neutral * (1 - keep[..., None]) + col * keep[..., None]


def tracked(d, x, y, text, font, fill, track):
    for ch in text: d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + track
    return x


def text_w(d, text, font, track): return sum(d.textlength(c, font=font) + track for c in text) - track


for f in range(F0, F1 + 1):
    src = os.path.join(IN, f"{PRE}_{f:04d}.png")
    if not os.path.exists(src): continue
    img = Image.open(src).convert("RGB")
    if img.size != (W, H): img = img.resize((W, H), Image.LANCZOS)
    a = grade(np.asarray(img).astype(np.float32) / 255)
    off1 = int(f * 0.6) % (90 * 16); off2 = int(f * 1.3) % (45 * 16)
    smoke = S1[:, off1:off1 + W] * 0.6 + S2[:, off2:off2 + W] * 0.4
    a = a + (smoke[..., None] - 0.45).clip(0) * CFG["smoke"] * np.array([0.85, 0.9, 0.95], np.float32)
    a = a * vig + rng.randn(H, W, 1).astype(np.float32) * (CFG["grain"] / 255)
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); drew = False
    for word, w0, w1 in CFG["words"]:
        if w0 <= f <= w1:
            al = min(1.0, (f - w0) / 12, (w1 - f) / 12); n = len(word) if f - w0 > 10 else max(1, int((f - w0) * len(word) / 10))
            tracked(d, CFG["word_pos"][0], CFG["word_pos"][1], word[:n], fw, (236, 238, 232, int(235 * al)), CFG["word_track"]); drew = True
    t, m0, m1 = CFG["mark"]
    if m0 <= f <= m1:
        al = min(1.0, (f - m0) / 15); tw = text_w(d, t, fm, CFG["mark_track"])
        tracked(d, (W - tw) / 2, CFG["mark_y"] - CFG["mark_size"], t, fm, (240, 240, 236, int(255 * al)), CFG["mark_track"]); drew = True
    if drew: out = out.convert("RGBA"); out.alpha_composite(ov); out = out.convert("RGB")
    out.save(os.path.join(OUT, f"f_{f:04d}.png"))
print("comp done ->", OUT)
