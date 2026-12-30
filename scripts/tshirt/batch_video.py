"""CultureJacked Etsy video, one script with a preset per design: 10 s, silent, 1080x1350.
Springy pop-in -> 2.5D depth push through focal points -> punch moment with a themed
effect -> flash cuts through tee mock-ups with a themed label.

usage: python3 -I scripts/tshirt/batch_video.py <art_light.png> <orig.png> <mockup_dir> <out.mp4> <preset> [stills]
presets: surveil | glitch | money | fight | saint
"""
import sys, os, subprocess
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ART, ORIG, MDIR, OUT, PRESET = sys.argv[1:6]
STILLS = len(sys.argv) > 6 and sys.argv[6] == 'stills'
OW, OH, FPS, NT, NA = 1080, 1350, 30, 300, 180
CREAM = (250, 238, 214)
ANTON = 'public/fonts/anton-latin-400-normal.woff2'
MONO = 'public/fonts/LiberationMono-Bold.ttf'
rng = np.random.default_rng(5)

# focal points are in ORIGINAL design pixels (designs are 1122x1402)
PRESETS = {
    'surveil': dict(keys=[(0, (561, 701), 1.0), (40, (561, 690), 1.04), (62, (533, 140), 1.7), (120, (463, 380), 2.2),
                          (150, (463, 380), 2.45), (172, (561, 701), 0.98)], hit=140, focus=(463, 380),
                    back=((20, 8, 8), (110, 20, 20)), label='ACCESS DENIED', lab_bg=(200, 30, 30)),
    'glitch': dict(keys=[(0, (561, 701), 1.0), (40, (561, 690), 1.04), (62, (660, 130), 1.7), (110, (630, 420), 2.0),
                         (150, (533, 1290), 1.75), (172, (561, 701), 0.98)], hit=150, focus=(533, 1300),
                   back=((10, 6, 26), (60, 10, 90)), label='CTRL+C  CTRL+V', lab_bg=(230, 40, 170)),
    'money': dict(keys=[(0, (561, 701), 1.0), (40, (561, 690), 1.04), (62, (561, 130), 1.7), (100, (380, 330), 2.1),
                        (140, (470, 800), 2.0), (172, (561, 701), 0.98)], hit=140, focus=(470, 800),
                  back=((10, 24, 14), (30, 90, 50)), label='DEAL OF THE CENTURY', lab_bg=(30, 110, 60)),
    'fight': dict(keys=[(0, (561, 701), 1.0), (40, (561, 690), 1.04), (62, (561, 130), 1.7), (95, (200, 510), 2.1),
                        (125, (760, 530), 2.1), (148, (561, 1050), 1.8), (172, (561, 701), 0.98)], hit=148, focus=(561, 1050),
                  back=((22, 12, 8), (120, 50, 20)), label='ROUND 1: FIGHT', lab_bg=(210, 60, 20)),
    'saint': dict(keys=[(0, (561, 701), 1.0), (40, (561, 690), 1.04), (62, (563, 350), 1.7), (110, (563, 576), 2.2),
                        (150, (563, 1214), 1.8), (172, (561, 701), 0.98)], hit=150, focus=(563, 1214),
                  back=((12, 14, 40), (60, 50, 20)), label='PRAISE BE', lab_bg=(30, 50, 140)),
}
CFG = PRESETS[PRESET]
F_HIT = CFG['hit']


def ease_io(t):
    t = min(max(t, 0.0), 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * t)


def spring(t):
    t = max(t, 0.0)
    return 1 - np.exp(-6 * t) * np.cos(9 * t)


def bilinear(img, xs, ys):
    h, w = img.shape[:2]
    xs = np.clip(xs, 0, w - 1.001); ys = np.clip(ys, 0, h - 1.001)
    x0 = xs.astype(np.int32); y0 = ys.astype(np.int32)
    fx = (xs - x0)[..., None]; fy = (ys - y0)[..., None]
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy)
            + (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)


qy, qx = np.mgrid[0:OH, 0:OW].astype(np.float32)
glow = np.exp(-(((qx - OW / 2) / (OW * 0.55)) ** 2 + ((qy - OH * 0.45) / (OH * 0.5)) ** 2))[..., None]
BACK = np.array(CFG['back'][0], np.float32) * (1 - glow) + np.array(CFG['back'][1], np.float32) * glow

art = Image.open(ART)
art = art.crop(art.getchannel('A').getbbox())
PW = 2000
art = art.resize((PW, round(art.height * PW / art.width)), Image.LANCZOS)
PH = art.height
a = np.array(art).astype(np.float32)
plate = np.dstack([a[..., :3] * (a[..., 3:] / 255), a[..., 3:] / 255])
orig = Image.open(ORIG).convert('RGB')
sess = ort.InferenceSession('tools/models/depth/model.onnx', providers=['CPUExecutionProvider'])
x = np.array(orig.resize((518, 518), Image.BICUBIC)).astype(np.float32) / 255
x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
dep = sess.run(None, {sess.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
dep = (dep - dep.min()) / (dep.max() - dep.min())
depth = np.array(Image.fromarray((dep * 255).astype(np.uint8)).resize((PW, PH), Image.BICUBIC)
                 .filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255 * plate[..., 3]
PAD = 700
plate = np.pad(plate, ((PAD, PAD), (PAD, PAD), (0, 0)))
depth = np.pad(depth, PAD)
SX, SY = PW / orig.width, PH / orig.height


def P(x_, y_):
    return (x_ * SX + PAD, y_ * SY + PAD)


KEYS = [(f, P(*c), z) for f, c, z in CFG['keys']] + [(NA, P(561, 701), 0.98)]


def cam(f):
    for (f0, c0, z0), (f1, c1, z1) in zip(KEYS, KEYS[1:]):
        if f <= f1:
            t = ease_io((f - f0) / (f1 - f0))
            return c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t, z0 * (z1 / z0) ** t
    return KEYS[-1][1][0], KEYS[-1][1][1], KEYS[-1][2]


BASE = OW * 0.94 / PW
fmono = ImageFont.truetype(MONO, 30)
fanton = ImageFont.truetype(ANTON, 50)

# effect assets
BILL = Image.new('RGBA', (120, 54), (0, 0, 0, 0))
bd = ImageDraw.Draw(BILL)
bd.rounded_rectangle([1, 1, 118, 52], 6, fill=(150, 196, 140, 255), outline=(40, 70, 40, 255), width=3)
bd.rounded_rectangle([10, 9, 109, 44], 4, outline=(60, 100, 60, 255), width=2)
bd.ellipse([44, 12, 76, 42], fill=(110, 160, 100, 255), outline=(40, 70, 40, 255), width=2)
bd.text((60, 27), '$', font=ImageFont.truetype(ANTON, 26), fill=(30, 60, 30, 255), anchor='mm')
N_B = 24
bills = np.c_[rng.uniform(-60, OW + 60, N_B), rng.uniform(-OH, 0, N_B), rng.uniform(3, 7, N_B),
              rng.uniform(0, 6.28, N_B), rng.uniform(0.85, 1.6, N_B)]
N_S = 60
sang = rng.uniform(0, 6.28, N_S); sspd = rng.uniform(10, 34, N_S)
FLASH_AT = [70, 92, 110, 128, 160]
FLASH_POS = [(150, 300), (980, 280), (120, 900), (1000, 880), (560, 200)]


def star(d, cx, cy, r, n=8, col=(255, 250, 235), a_=255):
    pts = []
    for i in range(n * 2):
        ang = i * np.pi / n + 0.2
        rr = r if i % 2 == 0 else r * 0.25
        pts.append((cx + np.cos(ang) * rr, cy + np.sin(ang) * rr))
    d.polygon(pts, fill=col[:3] + (int(a_),))


def money(img, f, sides=False, density=1.0):
    for i, (bx, by, sp, ph, sc) in enumerate(bills):
        if i / N_B > density or (sides and 230 < bx < 850):
            continue
        y = (by + f * sp * 3.2) % (OH + 300) - 150
        xx = bx + np.sin(f * 0.07 + ph) * 50
        rot = np.sin(f * 0.09 + ph) * 40 + ph * 30
        flip = abs(np.cos(f * 0.11 + ph)) * 0.7 + 0.3
        sp_ = BILL.resize((max(8, int(120 * sc)), max(4, int(54 * sc * flip))), Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(sp_, (int(xx - sp_.width / 2), int(y - sp_.height / 2)))


def rgb_split(img, amt):
    arr = np.array(img)
    out = arr.copy()
    out[..., 0] = np.roll(arr[..., 0], amt, axis=1)
    out[..., 2] = np.roll(arr[..., 2], -amt, axis=1)
    # displaced slices
    for _ in range(5):
        y0 = rng.integers(0, OH - 60); h = rng.integers(10, 50)
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], rng.integers(-60, 60), axis=1)
    return Image.fromarray(out)


def scene_a(f):
    cx, cy, z = cam(f)
    zz = BASE * z
    pop = spring(f / 22) if f < 40 else 1.0
    zz *= 0.55 + 0.45 * pop
    shake = np.zeros(2)
    if F_HIT <= f < F_HIT + 12:
        k = f - F_HIT
        zz *= 1 + 0.12 * (1 - k / 12) ** 2
        if PRESET == 'fight':
            shake = rng.normal(0, 24 * (1 - k / 12), 2)
    t = f / NA
    par = np.array([np.sin(t * np.pi * 2) * 20, np.cos(t * np.pi * 1.6) * 10]) * (z / 1.4)
    sx = cx + (qx - OW / 2 - shake[0]) / zz
    sy = cy + (qy - OH / 2 - shake[1]) / zz
    dd = bilinear(depth[..., None], sx, sy)[..., 0]
    sx = sx - par[0] * (dd - 0.45) / zz * 2.2
    sy = sy - par[1] * (dd - 0.45) / zz * 2.2
    s = bilinear(plate, sx, sy)
    out = s[..., :3] + BACK * (1 - s[..., 3:])
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')

    def scr(px, py):
        return OW / 2 + (px - cx) * zz + shake[0], OH / 2 + (py - cy) * zz + shake[1]

    lay = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
    gl = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
    d, g = ImageDraw.Draw(lay), ImageDraw.Draw(gl)
    if PRESET == 'surveil':
        yline = (f * 9) % (OH + 200) - 100
        g.rectangle([0, yline - 40, OW, yline + 40], fill=(255, 30, 30, 70))
        d.line([(0, yline), (OW, yline)], fill=(255, 60, 60, 220), width=4)
        m, L = 46, 70
        for (x0, y0, sx_, sy_) in [(m, m, 1, 1), (OW - m, m, -1, 1), (m, OH - m, 1, -1), (OW - m, OH - m, -1, -1)]:
            d.line([(x0, y0), (x0 + L * sx_, y0)], fill=CREAM, width=6); d.line([(x0, y0), (x0, y0 + L * sy_)], fill=CREAM, width=6)
        if (f // 15) % 2 == 0:
            d.ellipse([m + 30, m + 30, m + 58, m + 58], fill=(230, 30, 30, 255))
        d.text((m + 72, m + 28), 'REC', font=fmono, fill=CREAM)
        d.text((OW - m - 30, m + 28), f'CAM 04  {f // FPS:02d}:{f % FPS:02d}', font=fmono, fill=CREAM, anchor='ra')
        d.text((m + 30, OH - m - 64), 'IDENTITY: UNVERIFIED', font=fmono, fill=CREAM)
    if PRESET == 'fight':
        for ff, (px, py) in zip(FLASH_AT, FLASH_POS):
            k2 = f - ff
            if 0 <= k2 < 6:
                r = [170, 220, 180, 130, 80, 40][k2]
                star(d, px, py, r, 9); star(d, px, py, r * 0.45, 9, (255, 255, 255))
    if PRESET in ('fight', 'money', 'glitch') and F_HIT <= f < F_HIT + 26:
        kk = f - F_HIT
        X0, Y0 = scr(*P(*CFG['focus']))
        cols = {'fight': [(255, 200, 60), (255, 120, 30), CREAM], 'money': [(140, 220, 120), (255, 214, 110), CREAM],
                'glitch': [(255, 60, 200), (60, 240, 255), (240, 255, 80)]}[PRESET]
        for i in range(N_S):
            dist = sspd[i] * kk * 1.6
            X, Y = X0 + np.cos(sang[i]) * dist, Y0 + np.sin(sang[i]) * dist * 0.8 + kk * kk * 0.5
            star(d, X, Y, (16 - kk * 0.5), 4, cols[i % 3], 255 * (1 - kk / 26))
    if PRESET == 'saint':
        hx, hy = scr(*P(563, 560))
        for i in range(16):  # rotating golden rays from the halo
            ang = i * np.pi / 8 + f * 0.01
            pulse = 0.6 + 0.4 * np.sin(f * 0.12 + i)
            r0, r1 = 120 * zz / BASE * 0.5, 900 * zz / BASE * 0.5
            w = 0.07
            g.polygon([(hx + np.cos(ang - w) * r0, hy + np.sin(ang - w) * r0), (hx + np.cos(ang - w * 2.5) * r1, hy + np.sin(ang - w * 2.5) * r1),
                       (hx + np.cos(ang + w * 2.5) * r1, hy + np.sin(ang + w * 2.5) * r1), (hx + np.cos(ang + w) * r0, hy + np.sin(ang + w) * r0)],
                      fill=(255, 220, 120, int(60 * pulse)))
        for i, (px, py) in enumerate([(130, 120), (990, 140), (90, 700), (1030, 720), (300, 260), (820, 270), (563, 90)]):
            tw = max(0.0, np.sin(f * 0.2 + i * 1.9))
            if tw > 0.05:
                X, Y = scr(*P(px, py))
                star(d, X, Y, (16 + 22 * tw) * zz / BASE * 0.6, 4, (255, 236, 150), 255 * tw)
    if PRESET == 'saint' and F_HIT <= f < F_HIT + 26:
        kk = f - F_HIT
        X0, Y0 = scr(*P(*CFG['focus']))
        for i in range(N_S):
            dist = sspd[i] * kk * 1.6
            X, Y = X0 + np.cos(sang[i]) * dist, Y0 + np.sin(sang[i]) * dist * 0.8 + kk * kk * 0.5
            star(d, X, Y, (16 - kk * 0.5), 4, [(255, 220, 110), CREAM, (255, 180, 60)][i % 3], 255 * (1 - kk / 26))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8)))
    img.alpha_composite(lay)
    if PRESET == 'money' and f >= 50:
        money(img, f - 50, density=min(1.0, (f - 50) / 40))
    if PRESET == 'glitch' and (f % 34 in (0, 1, 2) or F_HIT <= f < F_HIT + 4):
        img = rgb_split(img.convert('RGB'), 14).convert('RGBA')
    if PRESET == 'glitch':
        sl = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        for yy in range(0, OH, 6):
            sd.line([(0, yy), (OW, yy)], fill=(0, 0, 0, 40))
        img.alpha_composite(sl)
    if PRESET == 'surveil' and F_HIT <= f < F_HIT + 6:
        img = rgb_split(img.convert('RGB'), 18).convert('RGBA')
    kk = f - F_HIT
    if 0 <= kk < 6:
        col = {'surveil': (255, 80, 80), 'glitch': (255, 120, 230), 'money': (200, 255, 190), 'fight': (255, 220, 150), 'saint': (255, 236, 170)}[PRESET]
        img = Image.blend(img, Image.new('RGBA', (OW, OH), col + (255,)), 0.4 * (1 - kk / 6))
    return img


MOCKS = ['seated.png', 'woman.png', 'flatlay.png', 'product.png']
SEG = [0, 30, 60, 90]
MIMG = None


def studio(W2, H2):
    yy2 = np.mgrid[0:H2, 0:W2][0].astype(np.float32)
    gg = (yy2 / H2)[..., None]
    b = np.array([214, 207, 196]) * (1 - gg) + np.array([178, 170, 158]) * gg
    return Image.fromarray(b.astype(np.uint8)).convert('RGBA')


def plate_b(name):
    up = Image.open(os.path.join(MDIR, name))
    W2, H2 = OW * 2, OH * 2
    bgp = studio(W2, H2)
    sc = min(W2 / up.width, H2 / up.height) * 1.02 if 'product' in name else max(W2 / up.width, H2 / up.height)
    r = up.resize((round(up.width * sc), round(up.height * sc)), Image.LANCZOS)
    bgp.alpha_composite(r, ((W2 - r.width) // 2, (H2 - r.height) // 2))
    return bgp


def scene_b(f):
    global MIMG
    if MIMG is None:
        MIMG = [plate_b(m) for m in MOCKS]
    k = f - NA
    idx = max(i for i, st in enumerate(SEG) if k >= st)
    seg_len = (SEG + [NT - NA])[idx + 1] - SEG[idx]
    t = (k - SEG[idx]) / seg_len
    z = 1.0 + 0.06 * ease_io(t)
    src = MIMG[idx]
    W2, H2 = src.size
    cw, ch = W2 / z, H2 / z
    x0, y0 = (W2 - cw) / 2, (H2 - ch) / 2
    img = src.transform((OW, OH), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
    if PRESET == 'money':
        money(img, f, sides=True, density=0.8)
    if k >= SEG[1] + 4:
        a_ = int(255 * ease_io((k - SEG[1] - 4) / 8))
        lay = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        tw = ld.textlength(CFG['label'], font=fanton)
        ld.rounded_rectangle([OW / 2 - tw / 2 - 40, 1218, OW / 2 + tw / 2 + 40, 1300], 14, fill=CFG['lab_bg'] + (a_,))
        ld.text((OW / 2, 1260), CFG['label'], font=fanton, fill=CREAM + (a_,), anchor='mm')
        img.alpha_composite(lay)
    for st in SEG:
        kk = k - st
        if 0 <= kk < 5:
            img = Image.blend(img, Image.new('RGBA', (OW, OH), (255, 250, 240, 255)), [0.9, 0.55, 0.28, 0.1, 0.03][kk])
    return img


def frame(f):
    return scene_a(f) if f < NA else scene_b(f)


if STILLS:
    for f in (10, 80, 120, F_HIT + 2, 200, 280):
        frame(f).convert('RGB').save(f'{OUT}_still_{f:03d}.jpg', quality=88)
    sys.exit()

ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                       '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                       '-movflags', '+faststart', '-an', OUT], stdin=subprocess.PIPE)
for f in range(NT):
    ff.stdin.write(frame(f).convert('RGB').tobytes())
ff.stdin.close(); ff.wait()
print('wrote', OUT)
