"""Background music v2: lo-fi electric piano + music box with tape wobble; the track itself "breaks" at the flip.

Same timing as the video (30 fps): cold open 0-3 s, flip at 4.0 s, song corruption appears at ~15.1 s, end card 26.5 s.
At 0 s and 4.0 s, short stretches of the mix get bit 14 of each 16-bit sample flipped (the same bit the video flips).
At 4.0 s and 15.1 s, a stutter repeats one slice like "song! song! song!". Everything is synthesized here.
"""
import sys
import wave

import numpy as np
from scipy import signal

SR = 48000
BEAT = 0.5  # 120 BPM, drums in half time (lo-fi feel at 60)
DUR, OUT = float(sys.argv[1]), sys.argv[2]
FLIP, SONG_BREAK, END = 4.0, 15.1, DUR - 3.0
rng = np.random.default_rng(3)
N = int(DUR * SR)
mix = np.zeros((2, N))


def m2f(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    x = x[: N - i] * gain
    mix[0, i : i + len(x)] += x * np.sqrt(0.5 * (1 - pan))
    mix[1, i : i + len(x)] += x * np.sqrt(0.5 * (1 + pan))


def lp(x, fc):
    b, a = signal.butter(2, fc / (SR / 2))
    return signal.lfilter(b, a, x)


def hp(x, fc):
    b, a = signal.butter(2, fc / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def epiano(f, dur, vel=0.7):
    """two-operator FM electric piano: bright bell attack that mellows, a little tine"""
    n = int((dur + 0.6) * SR)
    t = np.arange(n) / SR
    idx = (1.2 + 2.2 * vel) * np.exp(-t / 0.35)
    tone = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    tine = 0.12 * vel * np.sin(2 * np.pi * f * 14 * t) * np.exp(-t / 0.02)
    e = np.exp(-t / 1.6) * np.minimum(1, t / 0.004)
    e[int(dur * SR):] *= np.exp(-np.arange(n - int(dur * SR)) / SR / 0.12)
    return lp((tone + tine) * e, 3500)


def musicbox(f):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in [(1, 1, 0.9), (2.76, 0.35, 0.25), (5.4, 0.18, 0.08), (8.9, 0.08, 0.03)])
    return x * np.minimum(1, t / 0.002)


def kick():
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    f = 45 + 70 * np.exp(-t / 0.04)
    return lp(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16), 900)


def snare():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.04)
    noise = lp(hp(rng.standard_normal(n), 1500), 6000) * np.exp(-t / 0.09)
    return 0.4 * body + 0.6 * noise


def hat():
    n = int(0.06 * SR)
    return hp(rng.standard_normal(n), 8000) * np.exp(-np.arange(n) / SR / 0.015)


def sub(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return lp(np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.02) * np.exp(-t / 1.2), 300)


# harmony: Am9  Fmaj7  Cmaj7  G6, one per bar (2 s)
chords = [[57, 60, 64, 67, 71], [53, 57, 60, 64], [48, 55, 59, 64], [55, 59, 62, 64]]
roots = [33, 29, 36, 31]
melody = [  # (beat within the 16-beat loop, midi): a short pentatonic music-box tune
    (0, 76), (1.5, 74), (2, 72), (3, 69), (4, 72), (5.5, 74), (6, 76), (8, 79), (9, 76), (10, 74), (11.5, 72), (12, 74), (14, 69)]
bar = 4 * BEAT
for b in range(int(np.ceil(DUR / bar))):
    t0 = b * bar
    ch = chords[b % 4]
    strum = [0, 0.018, 0.034, 0.05, 0.064]
    for k, m in enumerate(ch):  # chord on 1, a softer push on the "and" of 3
        add(epiano(m2f(m), 1.3, 0.6), t0 + strum[k], 0.085, pan=-0.25 + 0.12 * k)
        add(epiano(m2f(m), 0.6, 0.35), t0 + 2.5 * BEAT + strum[k], 0.05, pan=-0.25 + 0.12 * k)
    if FLIP <= t0 < END:
        add(sub(m2f(roots[b % 4]), bar), t0, 0.5)
        add(kick(), t0, 0.55)
        add(kick(), t0 + 1.75 * BEAT, 0.3)
        add(snare(), t0 + 2 * BEAT, 0.16)
        for h in range(8):  # swung 8ths
            add(hat(), t0 + h * BEAT / 2 + (0.06 if h % 2 else 0), 0.05 if h % 2 else 0.07, pan=0.3)
# music box enters after the flip, plays the tune every 8 s
for loop in range(int(DUR // 8) + 1):
    for beat, m in melody:
        t = FLIP + loop * 8 + beat * BEAT
        if t < END + 1.0:
            add(musicbox(m2f(m)), t, 0.07, pan=0.35)
# end card: one last chord, let it ring
for k, m in enumerate(chords[0]):
    add(epiano(m2f(m), 2.5, 0.5), END + 0.02 * k, 0.08)

# tape wobble: slow wow + faster flutter, applied by resampling the whole mix
t = np.arange(N) / SR
drift = 0.0022 * np.sin(2 * np.pi * 0.55 * t) + 0.0006 * np.sin(2 * np.pi * 6.3 * t)
pos = np.clip(np.cumsum(1 + drift) - 1, 0, N - 1)
mix = np.stack([np.interp(pos, np.arange(N), ch) for ch in mix])
mix += 0.004 * lp(rng.standard_normal((2, N)), 4000)  # tape hiss
crackle = np.zeros(N)
crackle[rng.integers(0, N, int(DUR * 6))] = rng.uniform(-1, 1, int(DUR * 6))
mix += 0.08 * lp(crackle, 3000)


def stutter(at, slice_s, reps, decay=0.85):
    """repeat the slice before `at`, each copy a bit quieter: the audio version of "song! song! song!" """
    i, n = int(at * SR), int(slice_s * SR)
    piece = mix[:, i - n : i].copy() * np.hanning(n) ** 0.15
    for r in range(reps):
        j = i + r * n
        if j + n <= N:
            mix[:, j : j + n] = piece * decay ** r + mix[:, j : j + n] * 0.25


stutter(FLIP, BEAT / 4, 6)
stutter(SONG_BREAK, BEAT / 2, 4, 0.8)

# normalize, then flip bit 14 of the 16-bit samples in two short stretches (the cold-open glitch and the flip)
mix = np.tanh(mix * 1.4) / 1.4
mix *= 0.38 / np.max(np.abs(mix))
pcm = (mix * 32767).astype(np.int16)
for at, length in [(0.0, 0.12), (FLIP, 0.09)]:
    i, n = int(at * SR), int(length * SR)
    hit = rng.random((2, n)) < 0.08  # 8% of samples in the stretch
    seg = pcm[:, i : i + n].view(np.uint16)
    seg[hit] ^= 1 << 14
    pcm[:, i : i + n] = (pcm[:, i : i + n] * 0.4).astype(np.int16)  # keep the crunch, not the volume spike
fade = np.clip((DUR - t) / 1.5, 0, 1)
pcm = (pcm * fade).astype("<i2")
with wave.open(OUT, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.T.copy().tobytes())
print(f"wrote {OUT}: {DUR}s")
