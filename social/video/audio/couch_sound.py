# Sound for "You both said there is nothing to eat." Usage: python couch_sound.py <out.wav>
# The idea: one note for each person, left and right, asked and answered and never settled. A television mutters under
# them. When the phone lights the television drops out, and a third note settles the other two. That chord opens the tune.
import sys
import kit
from kit import *

kit.FPS = 24
L1, L2, L3, L4, LIT, CARD, LAST, T = 14, 42, 70, 94, 116, 186, 282, 336 / 24
WORDS = 'tortillas, butter, honey,\ncinnamon, yogurt'
m = Mix(T); t = np.arange(m.n) / SR
air = band(rs.randn(m.n), 150, 1500); m.L += air * 0.003; m.R += np.roll(air, 900) * 0.003

# the television, heard through a wall of not listening: syllables with no words, in two voices
tv = np.zeros(m.n); k = 0.0; r2 = np.random.RandomState(5)
while k < T:
    f0 = 118 if int(k / 1.9) % 2 == 0 else 176
    d = r2.uniform(0.09, 0.22); x = tt(d); p = f0 * (1 + 0.10 * np.sin(2 * np.pi * x / d * r2.uniform(0.3, 0.9)) + r2.uniform(-0.08, 0.08)); ph = 2 * np.pi * np.cumsum(p) / SR
    v = sum(np.sin(n * ph) * np.exp(-((n * f0 - c) / 170) ** 2) for c in (r2.choice([420, 520, 640]), r2.choice([1000, 1250, 1600])) for n in range(1, 14)) + 0.5 * np.sin(ph)
    i = int(k * SR); e = v * np.sin(np.pi * x / d) ** 0.7; e = e[:max(0, m.n - i)]; tv[i:i + len(e)] += e; k += d + r2.uniform(0.01, 0.06) + (r2.uniform(0.2, 0.5) if r2.rand() < 0.14 else 0)
tv = band(tv, 130, 900); g = np.ones(m.n); a, b = int(m.at(LIT) * SR), int(m.at(LIT + 2) * SR); g[a:b] = np.linspace(1, 0, b - a); g[b:] = 0
m.L += tv * g * 0.040; m.R += np.roll(tv, 400) * g * 0.033


def voice(note, at, gain, pan):
    m.put(pluck(NOTE[note], 0.9, 0.26, 0.26), at, gain, pan); m.put(pluck(NOTE[note] / 2, 0.5, 0.0, 0.12), at, gain * 0.45, pan)


def slide(at, d, gain, p0, p1):
    """A heavy bowl over corduroy: a soft rasp, ribs ticking past quickly and then slower, moving across the room."""
    x = tt(d); env = np.exp(-x / (d * 0.5)) * np.minimum(1, x / 0.03) * np.minimum(1, (d - x) / 0.05); ribs = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(70 * np.exp(-x / (d * 0.55))) / SR); s = noise(d, 180, 1500) * env * ribs; pan = p0 + (p1 - p0) * (1 - (1 - x / d) ** 2); i = int(at * SR)
    m.L[i:i + len(s)] += s * gain * np.sqrt((1 - pan) / 2); m.R[i:i + len(s)] += s * gain * np.sqrt((1 + pan) / 2)


# E on the left, D on the right: next to each other, so it never rests. Each answer comes sooner.
for f, note, side in ((L1, 'E4', -1), (L2, 'D4', 1), (L3, 'E4', -1), (L4, 'D4', 1)):
    a = 1 if f == L1 else f                                                   # the first line is there when the film opens, and the bowl goes at L1
    voice(note, m.at(a), 0.34, side * 0.6); voice(note, m.at(a + 4), 0.20, side * 0.6)
    slide(m.at(f + 3), (15 if f < L3 else 13) / 24 + 0.1, 0.34, -side * -0.35, -side * 0.45)
# the phone: the room goes quiet, and the third note comes from the middle
bz = tt(0.16); m.put(np.sin(2 * np.pi * 165 * bz) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 42 * bz))) * np.sin(np.pi * bz / 0.16) ** 0.5, m.at(LIT - 1), 0.10)
voice('C5', m.at(LIT), 0.40, 0.0); voice('E4', m.at(LIT + 7), 0.20, -0.5); voice('D4', m.at(LIT + 10), 0.0, 0.5); voice('G4', m.at(LIT + 10), 0.20, 0.5)
m.put(chord([('C3', 1.0), ('G3', 0.6), ('E4', 0.4)], 2.2, 0.08, 0.9), m.at(LIT), 0.06)
for k_, ch in enumerate(WORDS):                                               # one soft tap a letter (the picture shows floor(1.9 * frames) letters)
    if ch in ' \n': continue
    x = tt(0.03); m.put(tick(1450 + 240 * ((k_ * 7) % 5), 0.03, 0.004) + 0.8 * np.sin(2 * np.pi * 230 * x) * np.exp(-x / 0.007), m.at(LIT + 14 + (k_ + 1) / 1.9), 0.050 + 0.012 * ((k_ * 3) % 4), pan=0.10 * ((k_ % 3) - 1))
# the card: air, a tap on the cushion, and the tune that the three notes were waiting for
m.put(whoosh(0.34, 500, 3200), m.at(CARD - 8), 0.07); m.put(thunk(0.2, 120, 80), m.at(CARD), 0.26); m.put(noise(0.08, 400, 2600) * np.exp(-tt(0.08) / 0.012), m.at(CARD), 0.22)
STEP = 6.25 / 24
m.tune(m.at(CARD), m.at(LAST) - 0.06, ['C5', 'E4', 'G4', 'D5', 'C5', 'A4', 'G4', 'E4'], 0.19, step=STEP, bass=['C2', 'F2', 'A1', 'G2'])
# the full bowl: two crunches, left then right, and the chord both notes belong to
def crunch(at, gain, pan):
    for j in range(16):
        o = r2.uniform(0, 0.16) ** 1.0; d = r2.uniform(0.008, 0.022); m.put(noise(d, 900, 7500) * np.exp(-tt(d) / 0.005), at + o, gain * r2.uniform(0.3, 1.0), pan)
voice('E4', m.at(LAST), 0.30, -0.5); voice('D5', m.at(LAST + 6), 0.26, 0.5); voice('C5', m.at(LAST + 12), 0.34, 0.0)
crunch(m.at(LAST + 20), 0.30, -0.5); crunch(m.at(LAST + 30), 0.28, 0.5)
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], T - m.at(LAST + 12), 0.04, 1.2), m.at(LAST + 12), 0.12)
m.save(sys.argv[1])
