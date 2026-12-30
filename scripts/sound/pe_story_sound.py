"""Sound for the Phillips English story Short (30 s), timed from src/pe-story/config.json + layers.json.
Bed: a soft plucked arpeggio synthesised in numpy (100 bpm, C - G - Am - F), a sub on each bar, a quiet shaker.
Hits: real recordings from the bundled CC0 library (.claude/skills/sound-effects/sfx), one per visible action:
camera whips, paper slides, each ransom letter landing, pops, stamps, tape, the brand reveal.
Then loudness-normalised to about -14 LUFS with a true-peak-safe limiter.

  python3 scripts/sound/pe_story_sound.py public/pe-story/pe-story-sound-v1.wav
"""
import json, os, subprocess, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LIB = os.path.join(ROOT, ".claude/skills/sound-effects/sfx")
CFG = json.load(open(os.path.join(ROOT, "src/pe-story/config.json")))
MAN = json.load(open(os.path.join(ROOT, "src/pe-story/layers.json")))
OUT = sys.argv[1]
SR = 48000; DUR = CFG["output"]["seconds"]; L = int(SR * (DUR + 0.5))
mix = np.zeros((L, 2)); rng = np.random.default_rng(7)
db = lambda d: 10 ** (d / 20)


def load(rel, rate=1.0):
    p = os.path.join(LIB, rel)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(int(SR / rate)), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)   # resampled = pitch shift by `rate`


def place(x, t, gain_db, pan=0.0):
    i = int(t * SR)
    if i >= L: return
    n = min(len(x), L - i)
    g = db(gain_db); lp, rp = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    mix[i:i + n, 0] += x[:n, 0] * g * lp * 1.414; mix[i:i + n, 1] += x[:n, 1] * g * rp * 1.414


# ---------------- bed
BPM = 100; beat = 60 / BPM
NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)
chords = [[60, 64, 67, 72], [55, 62, 67, 71], [57, 60, 64, 69], [53, 57, 60, 65]]   # C G Am F
roots = [36, 43, 45, 41]
t = np.arange(L) / SR


def pluck(f, dur=0.9, bright=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    env = np.exp(-tt * 5.5) * np.clip(tt / 0.004, 0, 1)
    s = sum((a * bright ** k) * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate([1, 0.42, 0.18, 0.08]))
    return np.stack([s * env, s * env], 1)


bars = int(DUR / (4 * beat)) + 1
for b in range(bars):
    ch = chords[b % 4]; t0 = b * 4 * beat
    pattern = [ch[0], ch[1], ch[2], ch[3], ch[2], ch[1], ch[2], ch[3]]
    for k, n in enumerate(pattern):
        tk = t0 + k * beat / 2
        if tk > DUR - 1.2: break
        place(pluck(NOTE(n), 0.9, 0.9), tk, -21 + (2 if k == 0 else 0), pan=(-0.25 if k % 2 else 0.25))
    if t0 < DUR - 1.2:                                                     # soft sub on the bar
        n = int(4 * beat * SR); tt = np.arange(n) / SR
        sub = np.sin(2 * np.pi * NOTE(roots[b % 4]) * tt) * np.exp(-tt * 0.9) * np.clip(tt / 0.02, 0, 1)
        place(np.stack([sub, sub], 1), t0, -17)
    for k in range(8):                                                     # shaker on the off-beats
        tk = t0 + k * beat / 2 + beat / 4
        if tk > DUR - 1.2: break
        n = int(0.06 * SR); nz = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 60)
        nz = np.diff(np.concatenate([[0], nz]))                            # brighter
        place(np.stack([nz, nz], 1), tk, -38, pan=0.3)
# final chord rings out under the brand
for n in [48, 60, 64, 67, 72, 76]:
    place(pluck(NOTE(n), 3.2, 0.85), DUR - 2.4, -19)

# ---------------- hits
swoosh = load("transition/fs-786514-swoosh-v2.ogg")
slide = load("whoosh/fs-683101-quick-woosh.ogg")
plop = load("pop/fs-447910-plop.ogg")
tick = load("click/kenney-interface-tick-001.ogg")
thud = load("impact/kenney-impact-impactsoft-heavy-000.ogg")
chop = load("whoosh/fs-127197-fast-simple-chop-5-aif.ogg")
ding = load("ding/fs-349504-triangle-open-04.ogg")
for s in CFG["sections"][1:]:
    place(swoosh, s["t0"] - CFG["camera"]["moveIn"] * 0.6, -14)
letters = 0
for l in MAN["layers"]:
    a, tl = l["anim"], l["t"]
    if a in ("slide-l", "slide-r"): place(slide, tl, -22, pan=(-0.4 if a == "slide-l" else 0.4))
    elif a == "drop":
        letters += 1
        rate = 0.85 + 0.3 * rng.random()
        place(load("pop/fs-447910-plop.ogg", rate) if letters % 2 else load("click/kenney-interface-tick-001.ogg", rate), tl + 0.09, -20)
    elif a == "pop": place(plop, tl, -13)
    elif a == "stamp": place(thud, tl, -9)
    elif a == "tape": place(chop, tl, -24)
end = [s for s in CFG["sections"] if s["id"] == "end"][0]
place(ding, end["t0"] + 0.25, -14)

mix[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))[:, None]
mix = mix[:int(DUR * SR)]
tmp = OUT.replace(".wav", "_raw.wav")
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
import wave
with wave.open(tmp, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
# loudness: measure, gain to -14 LUFS, then a true-peak-safe limiter (as earlier videos)
meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float([ln for ln in meas.splitlines() if ln.strip().startswith("I:")][-1].split()[1])
gain = -14.0 - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.5:attack=1:release=60:level=false",
                "-ar", str(SR), OUT], check=True)
os.remove(tmp)
print(f"raw {I:.1f} LUFS, gain {gain:+.1f} dB ->", OUT)
