"""Original orchestral background bed for the 08/12/2026 Japan economy bulletin.

Adapted from the house reference (make_music.py): D minor, ~60 bpm, string chords,
low strings, a sparse horn motif and timpani. Intensity follows the bulletin:
calm opener, rising for the GDP and trade figures, a peak at the forecast and the
defence debate, settling for the lighter stories and the outro.
Length = exact timeline length (sum of the scene clips), with a fade-out at the end.
Output: assets/audio/music-orchestral.wav at -16 LUFS. make_resolve_project.py is then
given a copy baked to about -30 LUFS (see the bake step in the run log).

Usage: python make_music.py
"""
import re, subprocess, math, wave
from pathlib import Path
import numpy as np, imageio_ffmpeg

ROOT = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100
rng = np.random.default_rng(7)
SCENES = 12


def dur(p):
    e = subprocess.run([FF, "-i", str(p)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


# scene boundaries on the timeline (clip = narration + 0.3 s, rounded up to whole 8 fps frames)
FPS = 8
clips = [math.ceil((dur(ROOT / f"assets/audio/scene-{i:02d}.mp3") + 0.3) * FPS) / FPS for i in range(1, SCENES + 1)]
starts = np.concatenate([[0], np.cumsum(clips)])
TOTAL = float(starts[-1])
N = int(TOTAL * SR)

# intensity per scene (0..1): opener, GDP, exports, consumption/capex, outlook, forecast,
# social media, car award, yen, defence, summary, outro
LEVEL = [0.5, 0.7, 0.6, 0.5, 0.55, 0.85, 0.4, 0.35, 0.6, 0.75, 0.5, 0.45]


def intensity(t):
    mids = (starts[:-1] + starts[1:]) / 2
    return np.interp(t, mids, LEVEL)


TAB = 4096
ph = np.arange(TAB) / TAB


def table(nh, rolloff=1.0):
    w = np.zeros(TAB)
    for k in range(1, nh + 1):
        w += np.sin(2 * np.pi * k * ph) / k ** rolloff
    return w / np.abs(w).max()


SAW = table(24)
HORN = table(8, 1.6)


def osc(freq, n, tab, vib=0.0, vib_rate=5.0, phase0=0.0):
    t = np.arange(n) / SR
    f = freq * (1 + vib * np.sin(2 * np.pi * vib_rate * t + rng.uniform(0, 6.28)))
    phase = (phase0 + np.cumsum(f) / SR) % 1.0
    return tab[(phase * TAB).astype(np.int32)]


def env(n, a, r):
    e = np.ones(n)
    na, nr = min(int(a * SR), n), min(int(r * SR), n)
    e[:na] = np.linspace(0, 1, na) ** 1.5
    e[n - nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


def note_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


PROG_A = [[50, 57, 62, 65], [46, 53, 58, 62], [41, 53, 57, 60], [48, 55, 60, 64]]   # Dm  Bb  F   C
PROG_B = [[50, 57, 62, 65], [43, 55, 58, 62], [46, 53, 58, 65], [45, 52, 57, 61]]   # Dm  Gm  Bb  A
CH = 4.0

L = np.zeros(N); R = np.zeros(N)


def add(sig, start, pan=0.0, gain=1.0):
    s = int(start * SR)
    e = min(N, s + len(sig))
    if e <= s:
        return
    sig = sig[: e - s] * gain
    L[s:e] += sig * math.cos((pan + 1) * math.pi / 4)
    R[s:e] += sig * math.sin((pan + 1) * math.pi / 4)


n_chords = int(math.ceil(TOTAL / CH))
for c in range(n_chords):
    t0 = c * CH
    prog = PROG_B if (c // 8) % 3 == 2 else PROG_A
    chord = prog[c % 4]
    n = int((CH + 1.6) * SR)
    lvl = float(intensity(np.array([t0 + 2]))[0])
    for i, m in enumerate(chord[1:]):
        for d, pan in ((-0.06, -0.5), (0.0, 0.0), (0.07, 0.5)):
            add(osc(note_hz(m + d), n, SAW, vib=0.0035) * env(n, 1.4, 1.8), t0, pan + 0.15 * (i - 1), 0.05)
    for d in (-0.05, 0.05):
        add(osc(note_hz(chord[0] - 12 + d), n, SAW, vib=0.002) * env(n, 1.0, 1.8), t0, -0.2, 0.08 * (0.6 + 0.6 * lvl))
    if lvl > 0.7:
        for d, pan in ((-0.08, -0.6), (0.08, 0.6)):
            add(osc(note_hz(chord[3] + 12 + d), n, SAW, vib=0.005) * env(n, 1.8, 1.8), t0, pan, 0.03 * (lvl - 0.6) / 0.4)

# horn motif at the opener (scene 1), the forecast (scene 6) and the outro (scene 12)
MOTIF = [(62, 1.0), (65, 1.0), (69, 2.0), (67, 1.0), (65, 1.0), (64, 1.0), (62, 3.0)]
for sc in (0, 5, 11):                 # 0-based scene index
    t = math.ceil((starts[sc] + 1.0) / CH) * CH
    for m, b in MOTIF:
        n = int((b + 0.4) * SR)
        sig = osc(note_hz(m - 12), n, HORN, vib=0.004) * env(n, 0.25, 0.5)
        add(sig, t, 0.25, 0.09)
        t += b


def timp(freq, length=2.5, g=1.0):
    n = int(length * SR)
    tt = np.arange(n) / SR
    f = freq * (1 + 0.08 * np.exp(-tt * 20))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.2)
    thump = rng.normal(0, 1, n) * np.exp(-tt * 35) * 0.3
    return (body + thump) * g


for c in range(0, n_chords, 4):
    lvl = float(intensity(np.array([c * CH]))[0])
    add(timp(note_hz(38), g=0.12 * lvl), c * CH, -0.1)
for sc in (5, 9):                     # forecast and defence: short roll into the scene
    t_end = starts[sc] + 0.2
    for k in range(14):
        add(timp(note_hz(38), 1.2, 0.03 + 0.07 * k / 13), t_end - 1.6 + k * 0.11, -0.1)

ir_n = int(2.8 * SR)
it = np.arange(ir_n) / SR
irL = rng.normal(0, 1, ir_n) * np.exp(-it * 2.6); irL[0] = 0
irR = rng.normal(0, 1, ir_n) * np.exp(-it * 2.6); irR[0] = 0
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())


def conv(x, ir, blk=1 << 20):
    nfft = 1 << int(math.ceil(math.log2(blk + len(ir))))
    H = np.fft.rfft(ir, nfft)
    out = np.zeros(len(x) + len(ir))
    for s in range(0, len(x), blk):
        seg = x[s:s + blk]
        y = np.fft.irfft(np.fft.rfft(seg, nfft) * H, nfft)[: len(seg) + len(ir)]
        out[s:s + len(y)] += y
    return out[: len(x)]


wetL, wetR = conv(L, irL), conv(R, irR)
L, R = 0.65 * L + 0.55 * wetL, 0.65 * R + 0.55 * wetR

fade = np.ones(N)
fade[: 2 * SR] = np.linspace(0, 1, 2 * SR)
fade[-5 * SR:] = np.linspace(1, 0, 5 * SR) ** 2
mix = np.stack([L * fade, R * fade], 1)
mix /= np.abs(mix).max() * 1.12

raw = ROOT / "assets/audio/_music_raw.wav"
pcm = (mix * 32767).astype("<i2")
with wave.open(str(raw), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
out = ROOT / "assets/audio/music-orchestral.wav"
subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(raw), "-af",
                "lowpass=f=5000,lowpass=f=5000,loudnorm=I=-16:TP=-1.5", "-ar", str(SR), str(out)], check=True)
raw.unlink()
print(out, f"{TOTAL:.2f}s")
