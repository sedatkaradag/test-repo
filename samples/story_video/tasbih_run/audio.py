"""Sound for the tasbih run, all synthesized (no music): wind, soft steps on the clouds, a whoosh on each jump,
a poof and a soft bell on each landing (brighter every 10, a short arpeggio at 25/50/75), a warm swell, birds and
a stream after 100. Timing mirrors page.html (T0, STEP, JUMP, stride rate). python3 audio.py OUT.wav"""
import sys, numpy as np, soundfile as sf

SR = 48000
T0, STEP, N, JUMP = 3.85, 1.0, 100, 0.62
T100 = T0 + (N - 1) * STEP
END = T100 + 4.9
STRIDE = 1.45                       # stride pairs per second (page.html: p = t * 1.45)
rng = np.random.default_rng(3)
n = int(END * SR) + SR
out = np.zeros((n, 2))

def lp(x, a):                        # one-pole low-pass
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y

def lp_fast(x, cutoff):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, cutoff, fs=SR, output="sos"), x)

def bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); j = min(n, i + len(sig))
    if j <= i: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    out[i:j, 0] += sig[:j - i] * gain * l * 1.41; out[i:j, 1] += sig[:j - i] * gain * r * 1.41

def env(length, a, d):
    t = np.arange(int(length * SR)) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def air_at(t):
    if t < T0 - JUMP or t >= T100: return 0.0
    k = 1 if t < T0 else min(N, int((t - T0) // STEP) + 2)
    tL = T0 + (k - 1) * STEP; tJ = tL - JUMP
    if t < tJ: return 0.0
    u = (t - tJ) / JUMP; return float(np.sin(np.pi * min(1, u * 1.05)) ** 0.6)

# wind bed, louder while in the air, fading out on the meadow
tt = np.arange(n) / SR
noise = rng.standard_normal(n)
wind = lp_fast(noise, 380) * 0.9 + bp(noise, 300, 1200) * 0.25
air = np.interp(tt, np.arange(0, END + 1, 0.01), [air_at(x) for x in np.arange(0, END + 1, 0.01)])
wmod = 0.55 + 0.25 * np.sin(tt * 0.7) + 0.2 * np.sin(tt * 0.23 + 1)
fade = np.clip(1 - (tt - T100) / 2.5, 0.25, 1)
w = wind * wmod * (0.35 + 0.9 * air) * fade
out[:, 0] += w * 0.9; out[:, 1] += np.roll(w, 900) * 0.9

def step_puff(grass=False):
    L = 0.12
    s = rng.standard_normal(int(L * SR)) * env(L, 0.004, 0.03)
    s = lp_fast(s, 1800 if grass else 700) * (1.4 if grass else 2.2)
    if grass: s += bp(rng.standard_normal(int(L * SR)), 2500, 7000) * env(L, 0.002, 0.02) * 0.6
    th = np.sin(2 * np.pi * 85 * np.arange(int(L * SR)) / SR) * env(L, 0.002, 0.035) * 0.5
    return s + th

def whoosh(L=0.6):
    m = int(L * SR); x = rng.standard_normal(m); t = np.arange(m) / SR
    lo = bp(x, 200, 900); hi = bp(x, 900, 3500)
    shape = np.sin(np.pi * t / L) ** 1.6
    mix = (t / L)
    return (lo * (1 - mix) + hi * mix) * shape * 1.3

def poof():
    L = 0.35; x = rng.standard_normal(int(L * SR))
    return lp_fast(x, 900) * env(L, 0.006, 0.07) * 2.0 + np.sin(2 * np.pi * 70 * np.arange(int(L * SR)) / SR) * env(L, 0.003, 0.06) * 0.7

def bell(f, L=1.4, bright=1.0):
    t = np.arange(int(L * SR)) / SR
    s = (np.sin(2 * np.pi * f * t) + 0.35 * bright * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.25)
         + 0.18 * bright * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / 0.12))
    return s * env(L, 0.003, 0.45)

PENTA = [523.25, 587.33, 659.25, 783.99, 880.0]   # C D E G A

# hook: steps on the first cloud
t = 0.15
while t < T0 - JUMP:
    add(step_puff(), t, 0.22, -0.15 if int(t * 10) % 2 else 0.15); t += 1 / (2 * STRIDE)
for k in range(1, N + 1):
    tL = T0 + (k - 1) * STEP; tJ = tL - JUMP
    add(whoosh(JUMP + 0.1), tJ - 0.05, 0.10)
    if k < N:
        add(poof(), tL, 0.30)
    else:
        add(step_puff(grass=True), tL, 0.35)
    f = PENTA[(k - 1) % 5] if k % 10 else 1046.5
    add(bell(f, bright=1.4 if k % 10 == 0 else 1.0), tL + 0.01, 0.10 if k % 10 else 0.14, pan=0.1 * np.sin(k))
    if k in (25, 50, 75):
        for j, ff in enumerate((523.25, 659.25, 783.99, 1046.5)): add(bell(ff, 1.8), tL + 0.08 + j * 0.09, 0.07)
    # steps between this landing and the next take-off
    if k < N:
        ts, te = tL + 0.06, tL + STEP - JUMP
        while ts < te - 0.05:
            add(step_puff(), ts, 0.16); ts += 1 / (2 * STRIDE)

# 100: warm swell (C major add9), birds, stream, a few grass steps
L = 6.0; t = np.arange(int(L * SR)) / SR
sw = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((130.81, .5), (196.0, .35), (261.63, .35), (329.63, .25), (392.0, .2), (587.33, .12)))
sw *= np.minimum(1, t / 0.9) * np.exp(-np.maximum(0, t - 1.2) / 1.8)
add(sw, T100 - 0.05, 0.16)
for j, ff in enumerate((523.25, 659.25, 783.99, 1046.5, 1318.5)): add(bell(ff, 2.2), T100 + 0.05 + j * 0.11, 0.08)
ts = T100 + 0.3
for i in range(4): add(step_puff(grass=True), ts, 0.25 * (1 - i * 0.2)); ts += 0.34 + i * 0.05
stream = bp(rng.standard_normal(int((END - T100 + 1) * SR)), 900, 5000)
stream *= np.minimum(1, np.arange(len(stream)) / SR / 1.5) * (0.6 + 0.4 * np.sin(np.arange(len(stream)) / SR * 3.1) ** 2)
add(stream, T100 + 0.2, 0.035)
def chirp(f0, f1, L):
    t = np.arange(int(L * SR)) / SR; f = f0 + (f1 - f0) * t / L
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / L) ** 2
for i, tb in enumerate(np.arange(T100 + 0.6, END - 0.3, 0.42)):
    if rng.random() < 0.65:
        f0 = 2600 + rng.random() * 1400
        for r in range(1 + int(rng.random() * 3)):
            add(chirp(f0, f0 * (1.25 + rng.random() * 0.3), 0.06 + rng.random() * 0.04), tb + r * 0.09, 0.05, pan=rng.uniform(-0.6, 0.6))

# fade in/out, normalize
fi = int(0.25 * SR); out[:fi] *= np.linspace(0, 1, fi)[:, None]
fo_s = int((END - 1.2) * SR); fo_e = int(END * SR)
out[fo_s:fo_e] *= np.linspace(1, 0, fo_e - fo_s)[:, None]; out[fo_e:] = 0
out = out[:int(END * SR)]
out /= np.max(np.abs(out)) / 0.89
sf.write(sys.argv[1], out, SR)
print("audio", round(len(out) / SR, 2), "s")
