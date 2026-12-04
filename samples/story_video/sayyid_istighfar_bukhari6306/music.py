"""An ambient pad in A minor for the story + music reel (our own synthesis, no samples): slow chords, a soft sub,
high glints, a long synthetic reverb; a riser and low hits at the given moments."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
NOTE = {"E2": 82.41, "F2": 87.31, "G2": 98.0, "B2": 123.47, "F3": 174.61, "B3": 246.94, "A1": 55.0, "A2": 110.0, "C3": 130.81, "D3": 146.83, "E3": 164.81, "G3": 196.0, "A3": 220.0, "C4": 261.63,
        "D4": 293.66, "E4": 329.63, "G4": 392.0, "A4": 440.0, "C5": 523.25, "D5": 587.33, "E5": 659.25, "G5": 783.99, "A5": 880.0}
CHORDS = {"Am": ["A2", "E3", "A3", "C4", "E4"], "C": ["C3", "G3", "C4", "E4", "G4"], "Dsus": ["D3", "A3", "D4", "E4", "A4"],
          "Am9": ["A2", "E3", "A3", "C4", "E4", "G4"], "F": ["F2", "C3", "F3", "A3", "C4", "E4"], "G": ["G2", "D3", "G3", "B3", "D4"],
          "Esus": ["E2", "B2", "E3", "A3", "B3"]}


def saw(f, n, rng, detune=0.0):
    t = np.arange(n) / SR
    ph = rng.uniform(0, 2 * np.pi)
    out = np.zeros(n)
    k = 1
    while k * f < 3000 and k <= 30:
        out += np.sin(2 * np.pi * k * f * (1 + detune) * t + ph * k) / k
        k += 1
    return out


def lowpass(x, fc):
    return sosfilt(butter(2, fc / (SR / 2), "low", output="sos"), x)


def reverb(x, secs=4.0, wet=0.45, seed=5):
    rng = np.random.default_rng(seed)
    L = int(secs * SR)
    ir = rng.standard_normal(L) * np.exp(-np.arange(L) / SR * (6.9 / secs))
    ir = lowpass(ir, 5000)
    ir /= np.sqrt((ir ** 2).sum())
    y = fftconvolve(x, ir)[:len(x)]
    return (1 - wet) * x + wet * y * 3


def pad(sections, total, bright):
    """sections: [(t0, t1, chord)], crossfaded; bright(t) -> filter cutoff in Hz (array function)."""
    rng = np.random.default_rng(11)
    n = int(total * SR)
    out = np.zeros(n)
    for i, (t0, t1, ch) in enumerate(sections):
        a, b = int(max(0, t0 - 1.5) * SR), int(min(total, t1 + 2.5) * SR)
        m = b - a
        seg = np.zeros(m)
        for nm in CHORDS[ch]:
            f = NOTE[nm]
            for d in (-0.004, 0.0, 0.005):
                seg += saw(f, m, rng, d) * (0.6 if f < 120 else 1.0) / 3
        tt = np.arange(m) / SR
        env = np.clip(tt / 2.0, 0, 1) * np.clip((m / SR - tt) / 2.5, 0, 1)
        out[a:b] += seg * env
    # a slowly moving low-pass: split into blocks and filter each with the cutoff of its time
    blk = int(0.25 * SR)
    res = np.zeros(n)
    for s in range(0, n, blk):
        fc = float(bright(s / SR))
        e = min(n, s + blk + int(0.05 * SR))
        y = lowpass(out[max(0, s - int(0.05 * SR)):e], fc)
        res[s:min(n, s + blk)] = y[(s - max(0, s - int(0.05 * SR))):(s - max(0, s - int(0.05 * SR))) + min(blk, n - s)]
    # sub
    t = np.arange(n) / SR
    sub = np.zeros(n)
    for t0, t1, ch in sections:
        root = NOTE[CHORDS[ch][0]] / 2
        m = (t >= t0 - 1) & (t < t1 + 1)
        sub[m] += np.sin(2 * np.pi * root * t[m]) * 0.5
    sub = lowpass(sub, 120)
    return res + sub


def glints(total, times, seed=21):
    """soft bell-like high notes (pentatonic A C D E G)"""
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    out = np.zeros(n)
    names = ["E5", "A4", "C5", "D5", "G5", "A5", "E5"]
    for i, t0 in enumerate(times):
        f = NOTE[names[i % len(names)]]
        L = int(3.0 * SR)
        tt = np.arange(L) / SR
        s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 3)) * np.exp(-tt * 1.4) * np.clip(tt / 0.01, 0, 1)
        a = int(t0 * SR)
        out[a:a + L] += s[:max(0, min(L, n - a))] * rng.uniform(0.5, 1.0)
    return out


def riser(total, t_hit, dur, seed=3):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    out = np.zeros(n)
    L = int(dur * SR)
    x = rng.standard_normal(L)
    y = np.zeros(L)
    parts = 24
    for k in range(parts):
        lo = 250 * (1.12 ** k)
        sos = butter(2, [lo / (SR / 2), min(lo * 2.0, 16000) / (SR / 2)], "band", output="sos")
        sl = slice(k * L // parts, (k + 1) * L // parts)
        y[sl] = sosfilt(sos, x)[sl]
    y *= (np.linspace(0, 1, L) ** 2.2) / (np.abs(y).max() + 1e-9)
    a = int((t_hit - dur) * SR)
    out[max(0, a):a + L] += y[max(0, -a):]
    return out


def hit(total, t0, seed=4):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    out = np.zeros(n)
    L = int(3.5 * SR)
    t = np.arange(L) / SR
    s = np.sin(2 * np.pi * (52 * t - 9 * t * t)) * np.exp(-t * 1.6)
    s += 0.4 * lowpass(rng.standard_normal(L), 300) * np.exp(-t * 5)
    a = int(t0 * SR)
    out[a:a + L] += s[:max(0, min(L, n - a))] / np.abs(s).max()
    return out


def bed(total, sections, bright, glint_times, hits):
    p = pad(sections, total, bright)
    p /= np.abs(p).max()
    g = glints(total, glint_times)
    g /= (np.abs(g).max() + 1e-9)
    mix = p + 0.22 * g
    mix = reverb(mix, 4.5, 0.5)
    for t_hit, rise in hits:
        if rise:
            r = riser(total, t_hit, rise)
            mix += 0.3 * reverb(r, 2.5, 0.4) / (np.abs(r).max() + 1e-9)
        h = hit(total, t_hit)
        mix += 1.6 * reverb(h, 3.0, 0.3)
    return (mix / np.abs(mix).max()).astype(np.float32)
