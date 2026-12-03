"""Phillips Digital liquid titles soundtrack (45 s), only real recorded CC0 sounds from the sound-effects library: deep
drone bed, a soft hit as each shot begins, low swells under each coating, pitched-down plops as drips, a key tick per
story word, a pour (slowed muffled swoosh + plop patter), a riser into the basin and the biggest hit as it fills.
Frames match scripts/blender/liquid_titles.py and scripts/post/liquid_comp.py.
  tools/ai-venv/bin/python scripts/sound/liquid_sound.py <out_raw.wav>
"""
import sys, subprocess, wave, json
import numpy as np
from scipy import signal

SR, FPS, NF = 48000, 30, 1350
LIB = ".claude/skills/sound-effects/sfx/"
N = int(SR * NF / FPS) + SR * 3
MIX = np.zeros((N, 2)); rng = np.random.RandomState(9)
OUT = lambda f: f

F = dict(
    plop="pop/fs-447910-plop.ogg", mpop="pop/fs-258269-mouth-pop.ogg", popin="pop/fs-824189-pop-in-sfx.ogg",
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
    tick2="tick/fs384187.ogg", ping="ui-blip/kenney-digital-pepsound1.ogg", ping2="ui-blip/kenney-digital-twotone1.ogg", lock="ui-blip/kenney-digital-threetone1.ogg", phaser="riser/kenney-digital-phaserup2.ogg", data="typing/fs-511418-data-reveal-sound.ogg", select="click/kenney-interface-select-001.ogg",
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


# bed: room tone two octaves down + a lower octave, ducks before the final hit
amb = proc(load("amb"), rate=0.25, lp=420); bed = np.vstack([amb] * (N // len(amb) + 1))[:N]
env = np.interp(np.arange(N) / SR * FPS + 1, [1, 40, 1180, 1205, 1211, 1260, 1350, 1390], [0, 0.9, 1.0, 0.35, 0.1, 0.6, 0.5, 0])
MIX += bed * env[:, None] * 10 ** (-1 / 20)
# each shot: a soft low hit as it begins, a slow swell under the coating
for f in (1, 196, 391, 586, 781, 1021):
    cue("soft0", f + 2, -16, align="peak", rate=0.55, rev=0.5, rev_t=2.5)
    cue("rise_echo", f + 150, -24, align="end", rate=0.6, lp=1800, trim=(2.0, None))
# drips: pitched-down plops (varied)
for k, f in enumerate((140, 168, 318, 346, 372, 500, 538, 905, 948, 985)):
    cue(("plop", "mpop", "popin")[k % 3], f, -15, rate=random_rate if False else (0.55 + 0.1 * (k % 3)), lp=2500, rev=0.45, rev_t=1.8, pan=rng.uniform(-0.4, 0.4))
# story words: a quiet key tick as each types on
for f in (30, 225, 420, 615, 820):
    for k in range(0, 10, 2): cue(("tick", "tick2")[(k // 2) % 2], f + k, -26, hp=1500, pan=-0.3)
# the pour into the basin: slowed muffled swoosh bed + plop patter, then it stops
for f in range(1026, 1180, 26): cue("sw1", f, -18, rate=0.3, lp=1200, fade=0.3)
for k, f in enumerate(range(1032, 1180, 7)): cue(("plop", "mpop")[k % 2], f, -24, rate=0.45 + 0.08 * (k % 4), lp=1800, pan=rng.uniform(-0.2, 0.3))
cue("rise_sub", 1211, -12, align="end", rev=0.4)
# the basin fills into the logo: the biggest hit and a long ring, then a soft key for the wordmark
cue("lfx1", 1211, -3, align="peak", decay=1.5); cue("cin", 1211, -7, align="peak", trim=(0.9, None), decay=1.2, rev=0.5, rev_t=3.2)
cue("tri", 1213, -15, rate=0.5, hp=300, rev=0.65, rev_t=3.2)
cue("select", 1250, -20, rev=0.4)

mix = MIX[: int(SR * NF / FPS) + SR // 2]; mix = mix / np.abs(mix).max() * 0.7
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("saved", sys.argv[1], f"{len(mix) / SR:.2f}s")
