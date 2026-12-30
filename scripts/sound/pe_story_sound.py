"""Sound for the Phillips English story Short (30 s), timed from src/pe-story/config.json + layers.json.
Follows notes/checks.md: calm warm pad + gentle piano (synthesised, no beat); recorded effects only on important\nmoments: a quiet whoosh when the camera travels to a new section, a soft swoosh into a soft bell on the 4 key reveals.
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


# ---------------- bed: calm and warm (notes/checks.md: soft pad + gentle piano, no beat, little top end)
NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)
chords = [[48, 55, 60, 64], [43, 50, 55, 59], [45, 52, 57, 60], [41, 48, 53, 57]]   # C G Am F, low voicings
bar = 3.6                                                                        # slow: one chord every 3.6 s
t = np.arange(L) / SR
pad = np.zeros(L)
for i in range(int(DUR / bar) + 2):
    t0 = i * bar; ch = chords[i % 4]
    env = np.clip((t - t0) / 1.2, 0, 1) * np.clip((t0 + bar + 1.2 - t) / 1.2, 0, 1)   # slow cross-fade between chords
    if env.max() == 0: continue
    for n in ch:
        f = NOTE(n)
        pad += env * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t + 1.0) + 0.15 * np.sin(2 * np.pi * 2 * f * t))
pad *= 0.5 + 0.5 * np.clip(t / 1.5, 0, 1)                                          # gentle fade-in
k = int(0.0025 * SR); pad = np.convolve(pad, np.ones(k) / k, mode="same")          # warm: roll off the top
place(np.stack([pad, pad], 1) / 8, 0, -12)


def piano(f, dur=3.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    env = np.exp(-tt * 1.6) * np.clip(tt / 0.008, 0, 1)
    x = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 3)) * env
    return np.stack([x, x], 1)


mel = [72, 67, 69, 65, 72, 71, 69, 67]                                            # one soft note per chord + a reply
for i in range(int(DUR / bar)):
    t0 = i * bar
    if t0 > DUR - 3: break
    place(piano(NOTE(mel[i % 8])), t0 + 0.05, -20, pan=-0.15)
    place(piano(NOTE(mel[(i + 3) % 8] - 12)), t0 + bar / 2, -25, pan=0.15)
for n in [48, 60, 64, 67, 72]:                                                    # final chord under the logo
    place(piano(NOTE(n), 3.5), DUR - 3.4, -19)

# ---------------- effects: few and purposeful (recorded, never UI blips)
quiet = load("transition/fs-816262-broomstick-whoosh-3-quiet-okm1.ogg")
swoosh = load("whoosh/fs-169867-swoosh.ogg")
bell = load("ding/fs-571513-soft-notifications-bell-ding-d.ogg")
for s_ in CFG["sections"][1:]:                                                     # new section = the camera travels
    place(quiet, s_["t0"] - CFG["camera"]["moveIn"] * 0.6, -14)
# key reveals: soft air swoosh into a soft bell, when the last piece of the key word lands
KEYS = [("hook", "1 TEACHER"), ("danang", "150+"), ("uk", "1,000+"), ("end", None)]
for sid, text in KEYS:
    sec = [x for x in CFG["sections"] if x["id"] == sid][0]
    if text:
        L_ = [l for l in sec["layers"] if l.get("text") == text][0]
        n = len(text.replace(" ", "")) if L_["type"] == "ransom" else 1
        tk = sec["t0"] + L_["at"] + (n - 1) * 0.07 + (0.12 if L_["type"] == "ransom" else 0.1)
    else:
        tk = sec["t0"] + [l for l in sec["layers"] if l["type"] == "photo"][0]["at"] + 0.1
    place(swoosh, tk - 0.28, -19)
    place(bell, tk, -10)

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
