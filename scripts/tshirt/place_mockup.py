"""Print a design onto a BLANK Printful tee mock-up (nothing to remove).
Finds the shirt (colour mask), its collar and chest width, upscales x4, then prints the
design at Printful's standard chest size, following the fabric's folds.

usage: python3 -I scripts/tshirt/place_mockup.py <blank.png> <design.png> <out.png> [width_frac] [drop_frac or -centre_frac] [collar_px]
"""
import sys
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter

BLANK, DES, OUT = sys.argv[1:4]
WF = float(sys.argv[4]) if len(sys.argv) > 4 else 0.56   # print width / chest width
DROP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.07  # gap below collar / chest width
im = Image.open(BLANK).convert('RGBA')
a = np.array(im).astype(np.float32)
rgb, al = a[..., :3], a[..., 3]
H, W = al.shape
mx, mn = rgb.max(2), rgb.min(2)
sat = (mx - mn) / np.maximum(mx, 1)
lum = rgb.mean(2)
# shirt colour = median of a central chest sample
c = rgb[int(H * 0.40):int(H * 0.50), int(W * 0.45):int(W * 0.55)].reshape(-1, 3)
shirt_col = np.median(c, 0)
dark = shirt_col.mean() < 100
shirt = (al > 200) & (sat < 0.22) & (np.abs(lum - shirt_col.mean()) < (55 if dark else 75))
# close small gaps from folds and shadows
sm = Image.fromarray(shirt.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
shirt = np.array(sm) > 0
# collar bottom: first row (from the top) where the centre column is shirt, after the neck
cx = W // 2
col = shirt[:, cx - 8:cx + 8].mean(1) > 0.8
# longest unbroken run of shirt down the centre (skips dark hair or beards on black shirts)
best, start, run_s = (0, 0), None, 0
for y in range(H):
    if col[y] and start is None:
        start = y
    if (not col[y] or y == H - 1) and start is not None:
        if y - start > best[0]:
            best = (y - start, start)
        start = None
collar = best[1]
# chest width: widest continuous shirt run through the centre, a bit below the armpits
ys = range(collar + int(H * 0.18), collar + int(H * 0.26))
widths = []
for y in ys:
    r = shirt[y]
    l = cx; rr = cx
    while l > 0 and r[l - 1]:
        l -= 1
    while rr < W - 1 and r[rr + 1]:
        rr += 1
    widths.append((rr - l, (l + rr) / 2))
chest, centre = sorted(widths)[len(widths) // 2]
pw = chest * WF
hem = best[1] + best[0]  # bottom of the shirt down the centre
if len(sys.argv) > 6:  # manual collar (mock-up pixels) when the neck opening can't be seen
    collar = float(sys.argv[6])
top = collar + chest * DROP
if DROP < 0:  # centre mode: print centred between collar and hem, at |DROP| of the way down
    ph = pw * (des_h_ratio := (lambda im_: im_.height / im_.width)(Image.open(DES).crop(Image.open(DES).getchannel('A').getbbox())))
    top = collar + (hem - collar) * abs(DROP) - ph / 2

# upscale x4
sess = ort.InferenceSession('tools/models/esrgan/model.onnx', providers=['CPUExecutionProvider'])
nm = sess.get_inputs()[0].name
T, P = 128, 12
src = np.pad(rgb / 255, ((P, P + T), (P, P + T), (0, 0)), mode='reflect').astype(np.float32)
res = np.zeros((H * 4, W * 4, 3), np.float32)
core = T - 2 * P
for yy in range(0, H, core):
    for xx in range(0, W, core):
        r_ = sess.run(None, {nm: src[yy:yy + T, xx:xx + T].transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
        ch, cw = min(core, H - yy), min(core, W - xx)
        res[yy * 4:(yy + ch) * 4, xx * 4:(xx + cw) * 4] = r_[P * 4:(P + ch) * 4, P * 4:(P + cw) * 4]
big = np.clip(res, 0, 1) * 255
big_al = np.array(Image.fromarray(al.astype(np.uint8)).resize((W * 4, H * 4), Image.LANCZOS)).astype(np.float32)
smask = np.array(Image.fromarray(shirt.astype(np.uint8) * 255).resize((W * 4, H * 4), Image.BILINEAR)
                 .filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[..., None] / 255

des = Image.open(DES)
des = des.crop(des.getchannel('A').getbbox())
dw = round(pw * 4)
des = des.resize((dw, round(des.height * dw / des.width)), Image.LANCZOS)
dx, dy = int(centre * 4 - dw / 2), int(top * 4)
MG = 40  # clear margin so the displacement never drags edge pixels
d = np.pad(np.array(des).astype(np.float32), ((MG, MG), (MG, MG), (0, 0)))
dx -= MG; dy -= MG
hh, ww = d.shape[:2]
hh = min(hh, big.shape[0] - dy)
d = d[:hh]
region = big[dy:dy + hh, dx:dx + ww].copy()
L = region.mean(2)  # shirt luminance under the print

# 1) displacement map (Photoshop Filter > Distort > Displace): blurred greyscale shirt
dmap = np.array(Image.fromarray(np.clip(L, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32)
dmap = (dmap - dmap.mean()) / max(dmap.std(), 1e-3)
AMT = 4.0  # px at 4x (subtle: strong warps tear lettering)
yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
sx = np.clip(xx - dmap * AMT, 0, ww - 1.001); sy = np.clip(yy - dmap * AMT, 0, hh - 1.001)
x0 = sx.astype(np.int32); y0 = sy.astype(np.int32); fx = (sx - x0)[..., None]; fy = (sy - y0)[..., None]
x1 = np.minimum(x0 + 1, ww - 1); y1 = np.minimum(y0 + 1, hh - 1)
d = (d[y0, x0] * (1 - fx) + d[y0, x1] * fx) * (1 - fy) + (d[y1, x0] * (1 - fx) + d[y1, x1] * fx) * fy
# 4a) tiny blur so edges sit in the fabric
d = np.array(Image.fromarray(np.clip(d, 0, 255).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
art, aa = d[..., :3] / 255, d[..., 3:] / 255 * smask[dy:dy + hh, dx:dx + ww]
sh = region / 255
Ln = (L / max(np.percentile(L, 90 if not dark else 50), 1))[..., None]  # shirt light relative to its normal level

if not dark:
    # 2) white shirt: Multiply the art onto the fabric
    comp = art * sh
    # 3) clipped shading: Multiply shadows (50%) + Screen highlights (20%)
    comp = comp * (1 - 0.5 * (1 - np.clip(Ln, 0, 1)))
else:
    # 2) dark shirt: art printed normally (white underbase), shaded by the fabric
    comp = art.copy()
    shadow = np.clip(Ln, 0.55, 1.0)
    comp = comp * (1 - 0.6 * (1 - shadow))                          # Multiply shadows (60%)
    hi = np.clip(Ln - 1.0, 0, 1)
    comp = 1 - (1 - comp) * (1 - 0.35 * hi)                          # Screen highlights
    comp = comp * 0.96                                               # DTG ink on black is slightly matte
# 4b) fabric texture back over the ink (high-pass of the shirt)
hp = (L - np.array(Image.fromarray(np.clip(L, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32))[..., None] / 255
comp = np.clip(comp + hp * 0.8, 0, 1)
big[dy:dy + hh, dx:dx + ww] = region * (1 - aa) + comp * 255 * aa
out = np.dstack([np.clip(big, 0, 255), big_al]).astype(np.uint8)
Image.fromarray(out).save(OUT)
print('wrote', OUT, 'shirt', 'black' if dark else 'white', 'collar', collar, 'chest', chest, 'print w', round(pw))
