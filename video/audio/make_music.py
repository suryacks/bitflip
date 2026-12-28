"""Synthesize the video's background music and sound effects (all generated here, no samples, no licensing).

120 BPM, A minor (Am F C G). Quiet pad + pluck arpeggio for the cold open, a glitch hit at the bit flip (4.0 s),
then a light beat until the end card, where it thins out and fades. Writes public/music.wav (48 kHz stereo).
"""
import sys
import wave

import numpy as np
from scipy import signal

SR = 48000
BPM = 120
BEAT = 60 / BPM
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 29.0
FLIP = 4.0  # seconds: the bit flips on screen
END = DUR - 3.0  # end card starts here: drop the beat
WHOOSH = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else []
rng = np.random.default_rng(7)
N = int(DUR * SR)
L = np.zeros(N)
R = np.zeros(N)


def m2f(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    x = x[: N - i] * gain
    L[i : i + len(x)] += x * np.sqrt(0.5 * (1 - pan))
    R[i : i + len(x)] += x * np.sqrt(0.5 * (1 + pan))


def env(n, a, d):
    """attack a seconds, then exponential decay with time constant d seconds"""
    t = np.arange(n) / SR
    e = np.exp(-t / d)
    na = max(1, int(a * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def lowpass(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2))
    return signal.lfilter(b, a, x)


def highpass(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def pluck(f, dur=0.5, bright=3000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 7))
    return lowpass(x * env(n, 0.003, 0.16), bright)


def pad(freqs, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):  # detuned saw-ish stack
            ff = f * 2 ** (det / 12 * 0.1)
            x += signal.sawtooth(2 * np.pi * ff * t + rng.uniform(0, 6)) * 0.33
    x = lowpass(x, 1100)
    e = np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.5)
    return x * np.clip(e, 0, 1) / len(freqs)


def kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 48 + 90 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.11)


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    return highpass(rng.standard_normal(n), 7000) * env(n, 0.0005, 0.06 if open_ else 0.012)


def bass(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    return lowpass(x * env(n, 0.005, 0.35), 500)


def glitch(dur=0.35):
    """bit-crushed noise + square chirps: the 'flip' sound"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * (1800 - 1500 * t / dur) * t)) * 0.4
    x += rng.standard_normal(n) * 0.5
    hold = 12  # sample-and-hold: crunchy digital texture
    x = np.repeat(x[::hold], hold)[:n]
    gate = (np.floor(t * 40) % 2 == 0).astype(float) * 0.6 + 0.4
    return lowpass(x * gate * env(n, 0.001, dur / 3), 6000)


def boom():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    f = 38 + 60 * np.exp(-t / 0.08)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.45)


def whoosh(dur=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    # sweep a band-pass up by filtering in blocks
    out = np.zeros(n)
    blk = 1024
    for i in range(0, n, blk):
        fc = 400 + 5000 * (i / n) ** 1.5
        b, a = signal.butter(2, [fc * 0.7 / (SR / 2), min(0.99, fc * 1.3 / (SR / 2))], "band")
        out[i : i + blk] = signal.lfilter(b, a, x[i : i + blk])
    return out * np.sin(np.pi * t / dur) ** 2


chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
roots = [45, 41, 36, 43]
bar = 4 * BEAT
nbars = int(np.ceil(DUR / bar))
for b in range(nbars):
    t0 = b * bar
    ch = chords[b % 4]
    add(pad([m2f(m) for m in ch], bar + 0.4), t0, 0.16)
    # arpeggio: 8th notes up/down through the chord, an octave up
    seq = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[2], ch[1]]
    for i, m in enumerate(seq):
        t = t0 + i * BEAT / 2
        if t >= DUR - 0.3 or FLIP - 0.25 <= t < FLIP:  # a breath right before the flip
            continue
        bright = 1800 if t < FLIP else 3200
        add(pluck(m2f(m + 12), 0.45, bright), t, 0.09 if t < FLIP else 0.11, pan=0.35 * np.sin(i))
    if FLIP <= t0 < END:
        for beat in range(4):
            t = t0 + beat * BEAT
            add(kick(), t, 0.5)
            add(hat(), t + BEAT / 2, 0.05, pan=0.3)
            add(hat(), t + BEAT / 4 * 3, 0.025, pan=-0.3)
        add(bass(m2f(roots[b % 4]), bar), t0, 0.32)
        add(bass(m2f(roots[b % 4]), BEAT * 1.5), t0 + BEAT * 2.5, 0.22)

# sound effects
add(glitch(0.4), 0.0, 0.32)  # cold open: broken output
add(glitch(0.5), FLIP, 0.42)
add(boom(), FLIP, 0.55)
for t in WHOOSH:
    add(whoosh(), t - 0.3, 0.07)

# master: gentle fade in/out, soft clip, normalize to a quiet bed
t = np.arange(N) / SR
fade = np.clip(t / 0.05, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
mix = np.stack([L, R]) * fade
mix = np.tanh(mix * 1.2) / 1.2
mix *= 0.5 / np.max(np.abs(mix))  # peaks at about -6 dBFS
rms = 20 * np.log10(np.sqrt(np.mean(mix ** 2)))
pcm = (mix.T * 32767).astype("<i2")
with wave.open(sys.argv[3] if len(sys.argv) > 3 else "public/music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"wrote {DUR:.1f}s, RMS {rms:.1f} dBFS")
