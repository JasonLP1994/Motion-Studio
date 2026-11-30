"""Weapon title sequence soundtrack (30 s), only real recorded CC0 sounds from the sound-effects skill library:
dark bed, slide/scope sweeps, a tick as each annotation draws on, impacts on cuts, the bullet pass, a riser into the
swirl, a metal clank as each rifle locks, rapid clicks as the cartridges fill the p., a big hit when the lime lights.
  tools/ai-venv/bin/python scripts/sound/weapon_titles_sound.py <out_raw.wav>
"""
import sys, subprocess, wave
import numpy as np
from scipy import signal

SR, FPS = 48000, 30
# the final edit stretches two sections for the kaleidoscopes (must match scripts/post/weapon_tv.py segments)
# mirror transitions: each shot's last 20 frames play over 50 (must match scripts/post/weapon_tv.py cuts/tail/tail_out)
CUTS, TAIL, TAIL_OUT = [91, 151, 211, 271, 331], 20, 50
SEGMENTS, _p = [], 1
for _c in CUTS:
    SEGMENTS += [(_p, _c - TAIL - 1, _c - TAIL - _p), (_c - TAIL, _c - 1, TAIL_OUT)]; _p = _c
SEGMENTS.append((_p, 900, 900 - _p + 1))
def OUT(f):
    """source frame -> output frame in the stretched edit"""
    o = 1
    for a0, a1, n in SEGMENTS:
        if f <= a1: return o + (f - a0) * (n - 1) / max(1, a1 - a0) if f >= a0 else o
        o += n
    return o + (f - 900)
NF = sum(n for _, _, n in SEGMENTS)
LIB = ".claude/skills/sound-effects/sfx/"
N = int(SR * NF / FPS) + SR * 3
MIX = np.zeros((N, 2)); rng = np.random.RandomState(5)

F = dict(
    amb="ambience/fs-426767-apartment-room-tone-wav.ogg",
    cin="impact/fs-177242-cinematic-impact.ogg", dram="impact/fs-222517-dramatic-hit.ogg", bay="impact/fs-347561-micheal-bay-hit.ogg",
    drum="impact/fs524817.ogg", punch0="impact/kenney-impact-impactpunch-heavy-000.ogg", punch1="impact/kenney-impact-impactpunch-heavy-001.ogg",
    soft0="impact/kenney-impact-impactsoft-heavy-000.ogg", soft1="impact/kenney-impact-impactsoft-heavy-001.ogg",
    lfx0="impact/kenney-sci-lowfrequency-explosion-000.ogg", lfx1="impact/kenney-sci-lowfrequency-explosion-001.ogg",
    scary1="riser/fs-396161-scary-hits-risers-001.ogg", scary2="riser/fs-396160-scary-hits-risers-002.ogg",
    rise_sub="riser/fs867126.ogg", rise_echo="riser/fs-464250-echo-chromatic-riser-wav.ogg", power1="riser/kenney-digital-powerup1.ogg",
    power2="riser/kenney-digital-powerup2.ogg",
    noise0="glitch/kenney-sci-computernoise-000.ogg", noise1="glitch/kenney-sci-computernoise-001.ogg", noise2="glitch/kenney-sci-computernoise-002.ogg",
    glitch="glitch/kenney-interface-glitch-002.ogg", touch="glitch/fs-144546-touchs-wav.ogg", holo="transition/fs-856168-cyberpunk-glitch-hologram-tran.ogg",
    chop="whoosh/fs-127197-fast-simple-chop-5-aif.ogg", sw1="whoosh/fs-169867-swoosh.ogg", sw2="whoosh/fs-264777-swoosh.ogg",
    quick="whoosh/fs-683101-quick-woosh.ogg", wh1="whoosh/fs393811.ogg", wh2="whoosh/fs810485.ogg", wh3="whoosh/fs830856.ogg",
    woosh="transition/fs-683096-woosh.ogg", swv2="transition/fs-786514-swoosh-v2.ogg", broom="transition/fs-816262-broomstick-whoosh-3-quiet-okm1.ogg",
    tri="ding/fs-349504-triangle-open-04.ogg", glass1="ding/kenney-interface-glass-001.ogg", glass2="ding/kenney-interface-glass-002.ogg",
    toggle="click/kenney-interface-toggle-002.ogg", click="click/kenney-interface-click-001.ogg", tick="tick/fs528561.ogg",
    tick2="tick/fs384187.ogg", data="typing/fs-511418-data-reveal-sound.ogg", select="click/kenney-interface-select-001.ogg",
)

_cache = {}


def load(key):
    if key not in _cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", LIB + F[key], "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        _cache[key] = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    return _cache[key].copy()


def proc(x, rate=1.0, lp=None, hp=None, rev=0.0, rev_t=1.6, trim=None, fade=0.01, rev_only=False, decay=None):
    if trim: x = x[int(trim[0] * SR): int((trim[0] + trim[1]) * SR) if trim[1] else None]
    if decay:                                                          # natural fade from the hit (tames 4 s sustains)
        pk = np.argmax(np.abs(x).sum(1)); e = np.ones(len(x)); e[pk:] = np.exp(-np.arange(len(x) - pk) / (decay * SR)); x = x * e[:, None]
    if rate != 1.0: x = signal.resample(x, int(len(x) / rate))          # tape-style pitch: <1 lower and longer
    if lp: x = signal.sosfilt(signal.butter(4, lp, "low", fs=SR, output="sos"), x, axis=0)
    if hp: x = signal.sosfilt(signal.butter(2, hp, "high", fs=SR, output="sos"), x, axis=0)
    nf = min(len(x) // 2, int(fade * SR))
    if nf: x[-nf:] *= np.linspace(1, 0, nf)[:, None]
    if rev:
        n = int(rev_t * SR); ir = rng.randn(n, 2) * np.exp(-6.9 * np.arange(n) / n)[:, None]
        ir = signal.sosfilt(signal.butter(2, 5000, "low", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
        wet = np.stack([signal.fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1)
        x = np.vstack([x, np.zeros((n - 1, 2))]); x = (0 if rev_only else x) + wet * rev
    return x


def place(x, frame, db=0.0, pan=0.0, align="start"):
    t = (OUT(frame) - 1) / FPS
    if align == "peak": t -= np.argmax(np.abs(x).sum(1)) / SR
    elif align == "end": t -= len(x) / SR
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x)); g = 10 ** (db / 20)
    MIX[i:j, 0] += x[: j - i, 0] * g * np.sqrt(1 - pan); MIX[i:j, 1] += x[: j - i, 1] * g * np.sqrt(1 + pan)


def cue(key, frame, db=0.0, pan=0.0, align="start", **kw): place(proc(load(key), **kw), frame, db, pan, align)



# bed: room tone two octaves down, dips to near silence before the lime hit
amb = proc(load("amb"), rate=0.25, lp=600); bed = np.vstack([amb] * (N // len(amb) + 1))[:N]
env = np.interp(np.arange(N) / SR * FPS + 1, [OUT(x) for x in (1, 30, 600, 740, 750, 752, 800, 900)] + [NF + 40], [0, 0.8, 1.0, 1.0, 0.1, 0.1, 0.7, 0.6, 0])
MIX += bed * env[:, None] * 10 ** (-7 / 20)

# annotation ticks: a small precise click as each leader starts to draw, and soft key ticks while the label types
for f, pan in [(12, 0.3), (34, -0.3), (98, 0.3), (158, 0.3), (168, -0.3), (285, 0.3), (340, -0.3), (405, 0.3)]:
    cue("select", f, -16, pan=pan, hp=800)
    for k in range(3): cue("tick" if k % 2 else "tick2", f + 10 + k * 3, -30, pan=pan, hp=1500)

# shot A: highlight runs along the slide
cue("broom", 2, -15, rate=0.35, lp=2500, pan=-0.4)
# cuts: a low soft hit + short air on each cut
for f, key in [(91, "soft0"), (151, "punch1"), (211, "soft1"), (271, "soft0"), (331, "punch0"), (451, "soft1")]:
    cue(key, f, -14, align="peak", rate=0.7, rev=0.35); cue("wh1", f, -24, align="peak", lp=3000)
# B1: the round turning; B2: the bullet passing in slow motion
cue("tri", 100, -18, rate=0.6, hp=1200, rev=0.5)
cue("quick", 180, -7, rate=0.33, lp=2500, align="peak", rev=0.3); cue("sw1", 165, -13, rate=0.4, lp=1800)
# C1 scope glint, C2 blade scrape
cue("glass1", 232, -16, rate=0.5, rev=0.6); cue("chop", 280, -9, rate=0.35, hp=900, rev=0.3)
# D: latch snap + sub
cue("toggle", 400, -12, rate=0.6, rev=0.25); cue("soft1", 400, -18, rate=0.6, align="peak")
# E: riser into the swirl, cut dead as the locks begin
cue("scary2", 640, -10, align="end", trim=(0, 3.25), fade=0.005)
cue("rise_sub", 520, -18, rate=0.5, rev=0.4)
# F: each rifle locks with a heavy metal clank (pitch varied); then cartridges click in like a data fill
for i in range(7):
    cue(("punch0", "punch1")[i % 2], 646 + i * 5, -10, align="peak", rate=0.9 + 0.06 * (i % 3), pan=(i - 3) * 0.12, rev=0.3)
    cue("drum", 646 + i * 5, -18, align="peak", rate=1.4, hp=600)
cue("data", 684, -9, rate=0.8, hp=500); cue("data", 712, -10, rate=0.9, hp=500)
for k in range(24): cue(("tick", "tick2", "click")[k % 3], 684 + int(k * 2.4), -17, pan=rng.uniform(-0.5, 0.5), hp=1200)
# G: the lime lights: the biggest hit, a low ring, then the name
cue("lfx1", 752, -2, align="peak", decay=1.4); cue("bay", 752, -4, align="peak", trim=(1.45, None), decay=1.1, rev=0.5, rev_t=3.0)
cue("tri", 754, -16, rate=0.5, hp=300, rev=0.6, rev_t=3.0)
cue("select", 792, -20, rev=0.4)

# old-TV layer (TV=1): a burst of static as each shot opens as a blueprint, a sweep under the scan line
import os
if os.environ.get("TV") == "1":
    for f in [91, 151, 211, 560, 728]:                   # where the line overlay comes in
        cue(("noise0", "noise1", "noise2")[f % 3], f, -17, trim=(0, 0.22), hp=600, fade=0.08, pan=rng.uniform(-0.3, 0.3))
    for f in [646 + 5 * i for i in range(7)]: cue("glitch", f, -24, trim=(0, 0.08), hp=900)
    cue("rise_echo", 752, -14, align="end", trim=(4.6, None), hp=400, fade=0.005)
# kaleidoscopes (frames given in OUTPUT frames: place via KO so they are not remapped)
def KO(o, key, db, **kw):
    x = proc(load(key), **{k: v for k, v in kw.items() if k not in ("align", "pan")}); t = (o - 1) / FPS
    if kw.get("align") == "end": t -= len(x) / SR
    i = max(0, int(t * SR)); j = min(N, i + len(x)); g = 10 ** (db / 20); MIX[i:j] += x[: j - i] * g
for _c in CUTS:                                       # each fold: a rising shimmer into the cut, a swish on the cut
    oc = OUT(_c)
    KO(oc, "rise_echo", -17, align="end", rate=1.6, hp=900, rev=0.5, trim=(3.4, None))
    KO(oc - 1, "holo", -16)

mix = MIX[: int(SR * NF / FPS) + SR // 2]
mix = mix / np.abs(mix).max() * 0.7
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("saved", sys.argv[1], f"{len(mix) / SR:.2f}s")
