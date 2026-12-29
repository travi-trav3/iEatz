# Sound for "The spinach had a deadline.", made entirely in code so it can go to any platform:
# no library track, no sample, nothing to licence. Usage: python spinach_sound.py <out.wav>
# Every cue is placed from the film's own frame numbers, so sound and picture cannot drift.
import sys, wave
import numpy as np

SR = 48000
FPS = 30
DUR = 13.0
CUT1, CUT2, REWIND, RECEIPT, PAYOFF, CLOSE = 56, 118, 186, 202, 244, 324   # frames, from SpinachDeadline.jsx
t_of = lambda frame: frame / FPS
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rs = np.random.RandomState(11)


def put(sig, at, gain=1.0, pan=0.0):
    """Mix a mono signal in at `at` seconds. pan: -1 left .. 1 right."""
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0:
        return
    sig = sig[: N - i] if i >= 0 else sig[-i:]
    i = max(i, 0)
    L[i:i + len(sig)] += sig * gain * np.sqrt((1 - pan) / 2)
    R[i:i + len(sig)] += sig * gain * np.sqrt((1 + pan) / 2)


def tt(d):
    return np.arange(int(SR * d)) / SR


def band(noise, lo, hi):
    """Band-limit noise with a soft-edged filter in the frequency domain."""
    X = np.fft.rfft(noise); f = np.fft.rfftfreq(len(noise), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) * 1 / (1 + (f / hi) ** 6)
    return np.fft.irfft(X * m, len(noise))


def fade(sig, a=0.004, r=0.01):
    n = len(sig); e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] = np.linspace(1, 0, nr)
    return sig * e


NOTE = {n: 440 * 2 ** ((i - 9) / 12 + (o - 4)) for o in range(1, 7) for i, n in enumerate(
    [f'{k}{o}' for k in ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']])}


def pluck(freq, d=0.5, bright=0.3):
    """A soft wooden pluck, like a marimba: a pure tone with a quick knock on top."""
    t = tt(d)
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.16)
    s += bright * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t / 0.025)
    s += 0.12 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t / 0.09)
    return fade(s, 0.002, 0.03)


def thunk(d=0.28):
    """A fridge door shutting: a low drop and the seal catching."""
    t = tt(d)
    f = 95 * np.exp(-t / 0.09) + 42
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.075)
    click = band(rs.randn(len(t)), 150, 900) * np.exp(-t / 0.012) * 0.5
    return fade(s + click, 0.001, 0.02)


def pop_open(d=0.16):
    """The seal letting go, then the bulb ticking on."""
    t = tt(d)
    f = 120 + 160 * (t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045) * 0.6
    tick = np.zeros(len(t)); k = int(0.07 * SR)
    tk = tt(0.02); tick[k:k + len(tk)] = np.sin(2 * np.pi * 2300 * tk) * np.exp(-tk / 0.004) * 0.35
    return fade(s + tick, 0.002, 0.02)


def whoosh(d, lo, hi, shape=2.0):
    t = tt(d)
    env = np.sin(np.pi * t / d) ** shape
    return band(rs.randn(len(t)), lo, hi) * env


# ---- the room: a fridge hum, only while the door is open ----
t = np.arange(N) / SR
hum = 0.6 * np.sin(2 * np.pi * 60 * t) + 0.3 * np.sin(2 * np.pi * 120 * t) + 0.12 * np.sin(2 * np.pi * 180 * t)
hum += band(rs.randn(N), 200, 1200) * 0.05
open_env = np.ones(N)
for cut in (CUT1, CUT2):
    a, b = int((t_of(cut) - 0.12) * SR), int((t_of(cut) + 0.16) * SR)
    open_env[a:b] = 0.0
open_env[int(t_of(CLOSE + 8) * SR):] = 0.0
k = np.hanning(int(0.08 * SR)); k /= k.sum()
open_env = np.convolve(open_env, k, mode='same')
L += hum * open_env * 0.030; R += hum * open_env * 0.030

# ---- the door: it is the cut ----
put(pop_open(), 0.0, 0.55)
for cut in (CUT1, CUT2):
    put(thunk(), t_of(cut) - 0.04, 0.9)
    put(pop_open(), t_of(cut) + 0.09, 0.5)
put(thunk(0.34), t_of(CLOSE + 7), 0.95)

# ---- the tune: bright on Jan 1, thinner on Jan 4, gone on Jan 9, back with a bass for the recipes ----
STEP = 0.2667   # one eighth note, 112 beats a minute


def phrase(start, end, notes, gain, bass=None):
    i = 0; at = start
    while at < end - 0.05:
        n = notes[i % len(notes)]
        if n:
            put(pluck(NOTE[n]), at, gain, pan=(-0.28 if i % 2 else 0.28))
        if bass and i % 4 == 0:
            b = NOTE[bass[(i // 4) % len(bass)]]
            tb = tt(0.6)
            put(fade(np.sin(2 * np.pi * b * tb) * np.exp(-tb / 0.22), 0.004, 0.05), at, gain * 1.1)
        at += STEP; i += 1


phrase(0.14, t_of(CUT1) - 0.1, ['C4', 'E4', 'G4', 'C5', 'G4', 'E4'], 0.20)
phrase(t_of(CUT1) + 0.22, t_of(CUT2) - 0.1, ['A3', None, 'E4', 'A4', None, 'C4'], 0.15)
# Jan 9: the tune gives up. Two notes down, then only the fridge and the fly.
put(pluck(NOTE['G3'], 0.7, 0.15), t_of(CUT2) + 0.28, 0.24)
put(pluck(NOTE['C#3'], 0.9, 0.1), t_of(CUT2) + 0.62, 0.26)
phrase(t_of(PAYOFF) + 0.02, t_of(CLOSE) - 0.05, ['C4', 'G4', 'E4', 'G4', 'C5', 'G4', 'E4', 'G4'], 0.21, bass=['C2', 'C2', 'F2', 'G2'])

# ---- takeout slides in ----
put(whoosh(0.36, 300, 1600), t_of(CUT1 + 6), 0.16, pan=-0.3)
tb = tt(0.12)
put(fade(np.sin(2 * np.pi * 110 * tb) * np.exp(-tb / 0.03), 0.001, 0.02), t_of(CUT1 + 17), 0.35)

# ---- the fly ----
fd = t_of(REWIND) - t_of(CUT2 + 14)
tf = tt(fd)
f0 = 190 + 22 * np.sin(2 * np.pi * 7.5 * tf) + 30 * np.sin(2 * np.pi * 0.9 * tf)
ph = 2 * np.pi * np.cumsum(f0) / SR
buzz = sum(np.sin(h * ph) / h for h in range(2, 9))
am = (0.55 + 0.45 * np.sin(2 * np.pi * 1.3 * tf)) * np.minimum(1, tf / 0.25) * np.minimum(1, (fd - tf) / 0.2)
panf = np.sin(2 * np.pi * 0.6 * tf) * 0.7
i0 = int(t_of(CUT2 + 14) * SR)
L[i0:i0 + len(tf)] += buzz * am * 0.035 * np.sqrt((1 - panf) / 2)
R[i0:i0 + len(tf)] += buzz * am * 0.035 * np.sqrt((1 + panf) / 2)

# ---- January rewinds: a rising sweep and a swell ----
rd = t_of(RECEIPT) - t_of(REWIND)
tr = tt(rd)
fr = 220 * (8 ** (tr / rd))
sweep = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * tr)) * (tr / rd) ** 1.5
put(fade(sweep, 0.01, 0.03), t_of(REWIND), 0.13)
put(whoosh(rd, 500, 5000, 3.0), t_of(REWIND), 0.10)
put(pluck(NOTE['C5'], 0.5)[::-1], t_of(RECEIPT) - 0.5, 0.16)

# ---- the receipt prints, then the tick ----
for j in range(10):
    tk = tt(0.018)
    put(band(rs.randn(len(tk)), 1800, 5200) * np.exp(-tk / 0.006), t_of(RECEIPT) + 0.03 + j * 0.034, 0.10)
td = tt(0.9)
ding = (np.sin(2 * np.pi * NOTE['E6'] * td) + 0.45 * np.sin(2 * np.pi * NOTE['B6'] * td)) * np.exp(-td / 0.22)
put(fade(ding, 0.002, 0.05), t_of(RECEIPT + 14), 0.16)

# ---- three recipes land ----
for j, n in enumerate(['C5', 'E5', 'G5']):
    put(pluck(NOTE[n], 0.6, 0.45), t_of(PAYOFF + 4 + j * 7), 0.26, pan=(-0.2, 0.0, 0.2)[j])
    put(whoosh(0.16, 400, 2500), t_of(PAYOFF + 1 + j * 7), 0.06)

# ---- end card: one warm chord that rings out ----
cd = DUR - t_of(CLOSE + 10)
tc = tt(cd)
chord = sum(np.sin(2 * np.pi * NOTE[n] * tc) * g for n, g in [('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)])
chord *= np.minimum(1, tc / 0.12) * np.exp(-tc / 1.1) * np.minimum(1, (cd - tc) / 0.35)
put(chord, t_of(CLOSE + 10), 0.085)

# ---- out: gentle limiter, 16 bit stereo ----
mix = np.stack([L, R], axis=1)
mix = np.tanh(mix * 1.6) / 1.6
mix[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
peak = np.abs(mix).max()
mix = mix / peak * 0.7
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print(f'wrote {sys.argv[1]}: {DUR}s, peak before normalise {peak:.3f}')
