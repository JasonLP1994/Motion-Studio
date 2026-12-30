"""Phillips English story Short: paint the newspaper-collage world in code (claude-drawing `newscollage`, numpy + Pillow,
no image model) and export every pasted piece as its own transparent layer for Remotion to animate.

  python3 scripts/collage/pe_story_art.py [--only hook,route] [--preview]

Reads src/pe-story/config.json. Writes public/pe-story/board.jpg (one tall kraft board), public/pe-story/L_*.png
(cropped RGBA layers) and src/pe-story/layers.json (file, world x/y, size, section, start time, animation).
--preview also writes notes/frames/pe-story/section_<id>.jpg (board + all layers) for checking.

Layer extraction: every paint operation in newscollage is linear in the canvas (shadows multiply, paper is laid
`over`), so each operation is run twice, once over white and once over black, with the RNG and height map rewound.
alpha = 1 - (white - black); colour = black / alpha. Exact, including the soft drop shadows.
"""
import json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/claude-drawing/lib"))
os.environ.setdefault("INKPAINT_FONT_BRAND", os.path.join(ROOT, "public/fonts/Inter-Bold.otf"))
from newscollage import NewsCollage, Photo, Sheet, PAPER, NEWS, INK, PAPER_CORE, font, text_width, halftone  # noqa: E402

CFG = json.load(open(os.path.join(ROOT, "src/pe-story/config.json")))
COL = CFG["colours"]
W, H = CFG["output"]["width"], CFG["output"]["height"]
STEP = CFG["sectionStep"]
OUT = os.path.join(ROOT, "public/pe-story"); os.makedirs(OUT, exist_ok=True)
PREV = os.path.join(ROOT, "notes/frames/pe-story"); os.makedirs(PREV, exist_ok=True)
args = sys.argv[1:]
ONLY = args[args.index("--only") + 1].split(",") if "--only" in args else None
PREVIEW = "--preview" in args
col = lambda c: COL.get(c, c)
# ransom-letter clippings in the brand colours (paper, printed block, glyph colour or 'knock', extra)
STYLES = [(PAPER, None, COL["navy"], ""), (PAPER, COL["navy"], "knock", ""), (NEWS, None, INK, "text"),
          (PAPER, COL["tealDeep"], "knock", ""), ("#e9e2d0", None, COL["navy"], "tint"), (PAPER, None, COL["tealDeep"], ""),
          (NEWS, None, COL["navy"], ""), (PAPER, INK, "knock", "")]
FACES = ["didone", "slab", "poster", "serif_bold", "futura", "typewriter_bold", "clarendon", "grotesk"]


class Capture:
    """wraps a NewsCollage; cap(fn) runs fn over white and over black and stores the isolated RGBA layer"""

    def __init__(self, nc):
        self.nc, self.layers = nc, []

    def cap(self, fn):
        nc = self.nc
        base, hm = nc.img.copy(), nc.hmap.copy()
        st = nc.rng.bit_generator.state
        nc.img = np.ones_like(base); fn(); Wt = nc.img
        nc.rng.bit_generator.state = st; nc.hmap = hm.copy()
        nc.img = np.zeros_like(base); res = fn(); Bk = nc.img
        a = np.clip(1 - (Wt - Bk).mean(-1), 0, 1)
        rgb = np.where(a[..., None] > 1e-3, np.clip(Bk / np.maximum(a[..., None], 1e-3), 0, 1), 0)
        nc.img = base * (1 - a[..., None]) + rgb * a[..., None]           # keep a composite for the preview
        self.layers.append((rgb, a))
        return res


def ransom_letters(C, text, x, y, size, rot=0.0, seed=0, maxw=None):
    """newscollage.ransom, but every letter is captured as its own layer (so they can land one by one)"""
    nc = C.nc
    r = np.random.default_rng(seed); est = 0.0                         # fit the line inside the safe width first
    for ch in text:
        if ch == " ": est += size * 0.55; continue
        fl = FACES[int(r.integers(len(FACES)))]; r.integers(len(STYLES))
        x0b, _, x1b, _ = font(fl, size).getbbox(ch, anchor="ls"); est += (x1b - x0b) + size * 0.33 + 6
    size *= min(1.0, maxw / max(est, 1)) if maxw else 1.0
    r = np.random.default_rng(seed)
    t = np.deg2rad(rot); ux, uy, nx, ny = np.cos(t), -np.sin(t), np.sin(t), np.cos(t)
    pos, last, n = 0.0, None, 0
    for i, ch in enumerate(text):
        if ch == " ":
            pos += size * 0.55; continue
        fl = FACES[int(r.integers(len(FACES)))]
        st = STYLES[int(r.integers(len(STYLES)))]
        while st is last: st = STYLES[int(r.integers(len(STYLES)))]
        last = st
        sz = size * r.uniform(0.9, 1.1)
        holder = {}
        def make(ch=ch, sz=sz, fl=fl, st=st):
            s = nc.clipping(ch, sz, fl, *st); holder["w"] = s.w; return s
        b = r.uniform(-0.06, 0.06) * size; tilt = r.uniform(-6, 6)
        p0 = pos
        def do(make=make, p0=p0, b=b, tilt=tilt):
            s = make(); cxl = p0 + s.w / 2
            cx, cy = x + ux * cxl + nx * b, y + uy * cxl + ny * b - size * 0.35 * ny
            nc.paste(s, cx, cy, rot + tilt, 0.7)
        C.cap(do); n += 1
        pos += holder["w"] * (1 + r.uniform(-0.03, 0.02)) + 0.05 * size
    return n


def badge(nc, x, y, size, text):
    n = int(size); P = Photo(n, n, seed=31, backdrop=(0.96, 0.86), lift=10); c = n / 2
    P.disc(c, c, n * 0.42, height=10, albedo=0.55, metal=0.45, gloss=0.5)
    P.ring(c, c, n * 0.36, n * 0.42, z=10, height=5, albedo=0.7, metal=0.8, gloss=0.5)
    for i in range(24):
        a = np.deg2rad(i * 15)
        P.dome(c + np.cos(a) * n * 0.39, c + np.sin(a) * n * 0.39, n * 0.012, z=15, height=3, albedo=0.85, metal=0.8)
    P.text(text, c, c + n * 0.03, n * 0.34, "didone", 0.06, "mm")
    s = nc.print_photo(P, cell=5.5, ink=col("navy"))
    s.cutout(10, centre=(c, c))
    nc.paste(s, x, y, -6, 1.0)


def brand(nc, x, y, w, h, rot):
    """the Phillips English name block: navy paper, PHILLIPS in white and ENGLISH in teal (Inter Bold, as the intro)"""
    s = Sheet(w, h, col("navy"), 77, PAPER_CORE, "label")
    fs = h * 0.36
    mP = s.text_mask("PHILLIPS", w / 2, h * 0.47, fs, "brand", "ms", 0.06)
    mE = s.text_mask("ENGLISH", w / 2, h * 0.47 + fs * 1.02, fs, "brand", "ms", 0.06)
    s.paint(mP, "#ffffff", 0.97); s.paint(mE, col("teal"), 0.97)
    s.block(w * 0.5 - w * 0.13, h * 0.08, w * 0.5 + w * 0.13, h * 0.08 + h * 0.035, col("teal"))
    s.cut_rect(1.2, 2.4)
    nc.paste(s, x, y, rot, 1.1)


def photo_print(nc, L):
    """one of the user's own photos (inputs/website, read only) printed on photo paper with a white border:
    'halftone' = newspaper dots in one ink, 'colour' = a straight colour print. Cropped to w x h around focus."""
    im = Image.open(os.path.join(ROOT, L["src"])).convert("RGB")
    w, h, b = int(L["w"]), int(L["h"]), int(L.get("border", 14))
    iw, ih = w - 2 * b, h - 2 * b
    fx, fy = L.get("focus", [0.5, 0.4]); zoom = L.get("zoom", 1.0)
    sc = max(iw / im.width, ih / im.height) * zoom
    rw, rh = int(im.width * sc + 0.5), int(im.height * sc + 0.5)
    im = im.resize((rw, rh), Image.LANCZOS)
    x0 = int(np.clip(fx * rw - iw / 2, 0, rw - iw)); y0 = int(np.clip(fy * rh - ih / 2, 0, rh - ih))
    a = np.asarray(im.crop((x0, y0, x0 + iw, y0 + ih)), np.float32) / 255
    s = Sheet(w, h, L.get("paper", "#f4f1e8"), nc._seed(), PAPER_CORE, "photo")
    if L.get("mode", "halftone") == "colour":
        s.rgb[b:b + ih, b:b + iw] = a
    else:
        tone = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
        tone = np.clip((tone - 0.5) * L.get("contrast", 1.25) + 0.52 + L.get("lift", 0.0), 0, 1)
        full = np.ones((h, w), np.float32); full[b:b + ih, b:b + iw] = tone
        cov = halftone(full, L.get("cell", 5.0), 45.0, 0.06, nc._seed(), 0.4)
        s.ink(cov, col(L.get("ink", "ink")), 0.95, spread=0, mottle=0.1)
    if L.get("tear"): s.tear(L["tear"], depth=8, rim=6)
    s.cut_rect(1.2, 2.2)
    nc.paste(s, L["x"], L["y"], L.get("rot", 0), 1.2)


def draw_layer(C, L, idx):
    nc = C.nc; t = L["type"]
    if t == "news":
        def f():
            s = nc.newsprint(L["w"], L["h"], columns=L.get("columns", 3)); s.age(0.6)
            if L.get("tear"): s.tear(L["tear"])
            nc.paste(s, L["x"], L["y"], L.get("rot", 0))
        C.cap(f); return 1
    if t == "disc":
        C.cap(lambda: nc.disc(L["x"], L["y"], L["r"], col(L["colour"]))); return 1
    if t == "ransom":
        return ransom_letters(C, L["text"], L["x"], L["y"], L["size"], L.get("rot", 0), seed=1000 + idx, maxw=L.get("maxw", 920 - L["x"]))
    if t == "label":
        blk = col(L["block"]) if L.get("block") else None
        C.cap(lambda: nc.label(L["text"], L["x"], L["y"], L["size"], L.get("face", "typewriter"), L.get("fg", col("navy")) if L.get("fg") != "knock" else "knock",
                               L.get("bg", PAPER), L.get("rot", 0), block=blk)); return 1
    if t == "stamp":
        kw = dict(rot=L.get("rot", 0), colour=col(L.get("colour", "navy")), shape=L.get("shape", "box"))
        if L.get("shape") == "round": kw.update(r=L["r"], ring=L.get("ring"))
        C.cap(lambda: nc.stamp(L["x"], L["y"], [tuple(v) for v in L["lines"]], alpha=L.get("alpha", 1.0), **kw)); return 1
    if t == "tape":
        C.cap(lambda: nc.tape(L["x"], L["y"], L["len"], L.get("rot", 0))); return 1
    if t == "pen":
        def f():
            nc.pen(L["pts"], L.get("width", 3), col(L.get("colour", "navy")), 0.9, dash=L.get("dash"), dot=L.get("dot", 0))
            if L.get("arrow"):
                (x0, y0), (x1, y1) = L["pts"][-2], L["pts"][-1]; a = np.arctan2(y1 - y0, x1 - x0); k = 34
                for s in (2.6, -2.6):
                    nc.pen([(x1, y1), (x1 + np.cos(a + s) * k, y1 + np.sin(a + s) * k)], L.get("width", 3), col("navy"), 0.9, smooth=False)
        C.cap(f); return 1
    if t == "badge":
        C.cap(lambda: badge(nc, L["x"], L["y"], L["size"], L["text"])); return 1
    if t == "photo":
        C.cap(lambda: photo_print(nc, L)); return 1
    if t == "brand":
        C.cap(lambda: brand(nc, L["x"], L["y"], L["w"], L["h"], L.get("rot", 0))); return 1
    raise ValueError(t)


def crop(rgb, a, pad=2):
    ys, xs = np.where(a > 0.004)
    if len(ys) == 0: return None
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad + 1), max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad + 1)
    im = np.dstack([rgb[y0:y1, x0:x1], a[y0:y1, x0:x1, None]])
    return Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA"), x0, y0


secs = CFG["sections"]
HW = STEP * (len(secs) - 1) + H
man_path = os.path.join(ROOT, "src/pe-story/layers.json")
manifest = json.load(open(man_path)) if (ONLY and os.path.exists(man_path)) else {"board": "pe-story/board.jpg", "worldHeight": HW, "layers": []}
board_path = os.path.join(OUT, "board.jpg")
if not ONLY or not os.path.exists(board_path):
    nb = NewsCollage(W, HW, seed=2026); nb.board()
    Image.fromarray((np.clip(nb.img, 0, 1) * 255).astype(np.uint8)).save(board_path, quality=90)
    print("board", W, HW)
board = np.asarray(Image.open(board_path)).astype(np.float32) / 255

for si, sec in enumerate(secs):
    if ONLY and sec["id"] not in ONLY: continue
    manifest["layers"] = [l for l in manifest["layers"] if l["section"] != sec["id"]]
    y0w = si * STEP
    for f in os.listdir(OUT):
        if f.startswith(f"L_{sec['id']}_"): os.remove(os.path.join(OUT, f))
    nc = NewsCollage(W, H, seed=500 + si); C = Capture(nc)
    nc.img = board[y0w:y0w + H].copy()
    k = 0
    for li, L in enumerate(sec["layers"]):
        n0 = len(C.layers); n = draw_layer(C, L, si * 100 + li)
        for j in range(n):
            res = crop(*C.layers[n0 + j])
            if res is None: continue
            im, x0, yy0 = res; name = f"L_{sec['id']}_{k:02d}.png"; im.save(os.path.join(OUT, name))
            manifest["layers"].append(dict(file=f"pe-story/{name}", section=sec["id"], order=len(manifest["layers"]), x=int(x0), y=int(y0w + yy0),
                                           w=im.width, h=im.height, t=round(sec["t0"] + L["at"] + j * L.get("letterGap", 0.07), 3),
                                           anim=L.get("anim", {"ransom": "drop", "stamp": "stamp", "tape": "tape", "pen": "draw"}.get(L["type"], "pop")),
                                           type=L["type"]))
            k += 1
    if PREVIEW:
        Image.fromarray((np.clip(nc.img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(PREV, f"section_{sec['id']}.jpg"), quality=88)
    print("section", sec["id"], k, "layers")

order = {s["id"]: i for i, s in enumerate(secs)}
manifest["layers"].sort(key=lambda l: (order[l["section"]], l["order"]))
for i, l in enumerate(manifest["layers"]): l["order"] = i
json.dump(manifest, open(man_path, "w"), indent=1)
print("layers", len(manifest["layers"]), "->", man_path)
