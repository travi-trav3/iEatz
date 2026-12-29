# Shared sound tools for the animated shorts. Everything is synthesised here: no samples, no library
# tracks, nothing to licence. Each film has its own script that places cues by frame number.
import wave
import numpy as np

SR = 48000
FPS = 30
rs = np.random.RandomState(11)
NOTE = {f'{k}{o}': 440 * 2 ** ((i - 9) / 12 + (o - 4)) for o in range(1, 8)
        for i, k in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}


def tt(d):
    return np.arange(int(SR * d)) / SR


def fade(sig, a=0.004, r=0.01):
    n = len(sig); e = np.ones(n)
    na, nr = max(1, min(n, int(a * SR))), max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr)
    return sig * e


def band(noise, lo, hi):
    X = np.fft.rfft(noise); f = np.fft.rfftfreq(len(noise), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) * 1 / (1 + (f / hi) ** 6)
    return np.fft.irfft(X * m, len(noise))


def noise(d, lo, hi):
    return band(rs.randn(int(SR * d)), lo, hi)


def pluck(freq, d=0.5, bright=0.3, decay=0.16):
    """A soft wooden pluck, like a marimba."""
    t = tt(d)
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t / decay)
    s += bright * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t / 0.025)
    s += 0.12 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t / 0.09)
    return fade(s, 0.002, 0.03)


def thunk(d=0.28, f0=95, floor=42):
    t = tt(d)
    f = f0 * np.exp(-t / 0.09) + floor
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.075)
    return fade(s + noise(d, 150, 900) * np.exp(-t / 0.012) * 0.5, 0.001, 0.02)


def whoosh(d, lo, hi, shape=2.0):
    t = tt(d)
    return noise(d, lo, hi) * np.sin(np.pi * t / d) ** shape


def tick(freq=2300, d=0.02, decay=0.004):
    t = tt(d)
    return np.sin(2 * np.pi * freq * t) * np.exp(-t / decay)


def clack(d=0.22):
    """Ceramic on a table: a dull knock with a short ring."""
    t = tt(d)
    s = 0.7 * np.sin(2 * np.pi * 880 * t) * np.exp(-t / 0.03) + 0.4 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t / 0.05)
    s += np.sin(2 * np.pi * 130 * t) * np.exp(-t / 0.04) * 0.9 + noise(d, 800, 5000) * np.exp(-t / 0.006) * 0.4
    return fade(s, 0.001, 0.02)


def ping(freq=3100, d=0.35, decay=0.09):
    """Metal on ceramic: a fork tap."""
    t = tt(d)
    return fade((np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2.76 * t)) * np.exp(-t / decay), 0.001, 0.02)


def bell(f1, f2, d=1.1):
    """A two-tone doorbell."""
    t = tt(d); half = int(0.42 * SR)
    def tone(f, n):
        x = np.arange(n) / SR
        return (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 2 * x) + 0.2 * np.sin(2 * np.pi * f * 3.01 * x)) * np.exp(-x / 0.35)
    s = np.zeros(len(t)); a = tone(f1, len(t)); b = tone(f2, len(t) - half)
    s += a; s[half:] += b
    return fade(s, 0.003, 0.05)


def sizzle(d):
    """A pan: hiss with crackle on top."""
    t = tt(d)
    hiss = noise(d, 2500, 9000) * (0.6 + 0.25 * np.sin(2 * np.pi * 0.7 * t))
    crack = np.zeros(len(t))
    for _ in range(int(d * 28)):
        i = rs.randint(0, len(t) - 400); k = np.arange(300) / SR
        crack[i:i + 300] += np.sin(2 * np.pi * rs.uniform(1800, 5200) * k) * np.exp(-k / 0.0012) * rs.uniform(0.4, 1.0)
    return hiss * 0.5 + crack * 0.6


def chord(notes, d, attack=0.12, decay=1.1):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * NOTE[n] * t) * g for n, g in notes)
    return s * np.minimum(1, t / attack) * np.exp(-t / decay) * np.minimum(1, (d - t) / 0.35)


class Mix:
    def __init__(self, dur):
        self.dur = dur; self.n = int(SR * dur)
        self.L = np.zeros(self.n); self.R = np.zeros(self.n)

    def put(self, sig, at, gain=1.0, pan=0.0):
        """Mix a mono signal in at `at` seconds. pan: -1 left .. 1 right."""
        i = int(at * SR)
        if i >= self.n or i + len(sig) <= 0:
            return
        if i < 0:
            sig = sig[-i:]; i = 0
        sig = sig[: self.n - i]
        self.L[i:i + len(sig)] += sig * gain * np.sqrt((1 - pan) / 2)
        self.R[i:i + len(sig)] += sig * gain * np.sqrt((1 + pan) / 2)

    def at(self, frame):
        return frame / FPS

    def tune(self, start, end, notes, gain, step=0.2667, bass=None):
        i = 0; t = start
        while t < end - 0.05:
            n = notes[i % len(notes)]
            if n:
                self.put(pluck(NOTE[n]), t, gain, pan=(-0.28 if i % 2 else 0.28))
            if bass and i % 4 == 0:
                b = NOTE[bass[(i // 4) % len(bass)]]; x = tt(0.6)
                self.put(fade(np.sin(2 * np.pi * b * x) * np.exp(-x / 0.22), 0.004, 0.05), t, gain * 1.1)
            t += step; i += 1

    def save(self, path):
        m = np.stack([self.L, self.R], axis=1)
        m = np.tanh(m * 1.6) / 1.6
        k = int(0.05 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
        peak = np.abs(m).max(); m = m / peak * 0.7
        with wave.open(path, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((m * 32767).astype('<i2').tobytes())
        print(f'wrote {path}: {self.dur}s')
