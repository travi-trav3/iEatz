# Sound for "You train hard, then eat cereal for dinner." Usage: python gym_sound.py <out.wav>
# The idea: reps. Everything from the gym lands heavy and on the beat, each a little lighter. The beat after the towel is empty.
# Then the cereal: thin, dry, and off the beat, a rattle that runs away across the floor. Quiet. The phone lands on one clean note and the tune starts from it.
import sys
import kit
from kit import *

kit.FPS = 24
BELT, SHAKER, TOWEL, CEREAL, PHONE, CRANE, CARD, LAST, T = 13, 26, 39, 64, 100, 140, 162, 250, 302 / 24
GOAL = 'gain muscle'
m = Mix(T); r2 = np.random.RandomState(8)
air = band(rs.randn(m.n), 90, 900); m.L += air * 0.004; m.R += np.roll(air, 700) * 0.004


def rep(at, gain, f0, pan, body=0.30):
    """A weight on a tiled floor: the thud, the room under it, a slap of contact."""
    m.put(thunk(0.42, f0, 40), at, gain, pan); x = tt(0.6); m.put(fade(np.sin(2 * np.pi * NOTE['C2'] * x) * np.exp(-x / 0.16), 0.002, 0.05), at, gain * 0.75)
    m.put(noise(0.12, 120, 1400) * np.exp(-tt(0.12) / 0.022), at, gain * body, pan)


rep(1 / 24, 0.95, 120, -0.1); m.put(noise(0.25, 300, 2600) * np.exp(-tt(0.25) / 0.06), 1 / 24, 0.10)                     # the bag: the heaviest, with canvas giving way
rep(m.at(BELT), 0.85, 128, -0.5, 0.45)                                                                                     # the belt, and its buckle
for k, (d, f) in enumerate(((0.0, 2950), (0.055, 2380), (0.13, 3300))): m.put(ping(f, 0.25, 0.045), m.at(BELT) + d, 0.11 / (k + 1), -0.5)
rep(m.at(SHAKER), 0.62, 150, -0.25, 0.3); x = tt(0.22); m.put(fade((np.sin(2 * np.pi * 410 * x) + 0.6 * np.sin(2 * np.pi * 905 * x)) * np.exp(-x / 0.035), 0.001, 0.02), m.at(SHAKER), 0.30, -0.25)
for k in range(7): d = 0.05 + 0.072 * k ** 1.02; m.put(ping(3900 + 260 * (k % 3), 0.09, 0.014) + 0.5 * tick(1500, 0.09, 0.010), m.at(SHAKER) + d, 0.085 * 0.78 ** k, -0.25)        # the wire ball settling as it wobbles
rep(m.at(TOWEL), 0.34, 105, 0.1, 0.0); m.put(noise(0.30, 120, 900) * np.exp(-tt(0.30) / 0.07), m.at(TOWEL), 0.55, 0.15); m.put(whoosh(0.28, 300, 1800), m.at(TOWEL) - 0.24, 0.09, 0.1)
# the beat that should be next (frame 52) is empty. The cereal comes after it.
c = m.at(CEREAL); m.put(noise(0.14, 350, 3200) * np.exp(-tt(0.14) / 0.018), c, 0.34, 0.45); x = tt(0.16); m.put(np.sin(2 * np.pi * 240 * x) * np.exp(-x / 0.022), c, 0.34, 0.45)
for k in range(150):                                                                                                       # a box of hoops, shaken once
    d = r2.exponential(0.085) + 0.004; n_ = r2.uniform(0.005, 0.013); m.put(noise(n_, 2200, 9000) * np.exp(-tt(n_) / 0.003), c + d, 0.20 * r2.uniform(0.3, 1.0), 0.45)
for k in range(24):                                                                                                        # the ones that got out: each bounces a few times, sooner and softer
    t0, p, g = c + r2.uniform(0.34, 0.62), r2.uniform(-0.2, 0.9), r2.uniform(0.05, 0.12); gap = r2.uniform(0.09, 0.20); f = r2.uniform(1700, 3600)
    for j in range(6):
        m.put(tick(f, 0.02, 0.0032) + 0.35 * noise(0.02, 1500, 7000) * np.exp(-tt(0.02) / 0.003), t0, g * 0.62 ** j, p); t0 += gap; gap *= 0.62
# the phone: a hard little slap, and the first clean note in the film
p = m.at(PHONE); m.put(clack(0.16), p, 0.26); m.put(tick(1250, 0.03, 0.005), p + 0.16, 0.12)
m.put(pluck(NOTE['C5'], 1.3, 0.28, 0.42), p, 0.46); m.put(pluck(NOTE['C6'], 0.9, 0.0, 0.25), p, 0.10)
for k, ch in enumerate(GOAL):
    if ch == ' ': continue
    x = tt(0.03); m.put(tick(1450 + 240 * ((k * 7) % 5), 0.03, 0.004) + 0.8 * np.sin(2 * np.pi * 230 * x) * np.exp(-x / 0.007), m.at(PHONE + 10 + (k + 1) / 1.1), 0.060 + 0.012 * ((k * 3) % 4), 0.1 * ((k % 3) - 1))
m.put(pluck(NOTE['G4'], 0.8, 0.2, 0.26), m.at(CRANE), 0.20, -0.3); m.put(pluck(NOTE['A4'], 0.8, 0.2, 0.26), m.at(CRANE + 6), 0.20, 0.3); m.put(pluck(NOTE['D5'], 0.8, 0.2, 0.26), m.at(CRANE + 12), 0.22, -0.2)
m.put(whoosh(0.85, 250, 1500, 1.5), m.at(CRANE), 0.06)
# the card: paper on tile, and the tune lands with it
m.put(whoosh(0.30, 600, 3600), m.at(CARD - 7), 0.08); m.put(noise(0.10, 500, 5200) * np.exp(-tt(0.10) / 0.014), m.at(CARD), 0.26); m.put(thunk(0.18, 130, 85), m.at(CARD), 0.22)
STEP = 6.28 / 24
m.tune(m.at(CARD), m.at(LAST) - 0.06, ['C5', 'G4', 'E5', 'D5', 'C5', 'A4', 'G4', 'E4', 'G4', 'A4', 'C5', 'D5', 'E5', 'D5'], 0.22, step=STEP, bass=['C2', 'A1', 'F2', 'G2'])
# the last shot: one more rep, on the beat, and the chord
rep(m.at(LAST), 0.50, 118, 0.0, 0.15)
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], T - m.at(LAST), 0.04, 1.3), m.at(LAST), 0.14)
for k, n_ in enumerate(('E4', 'G4', 'C5')): m.put(pluck(NOTE[n_], 1.0, 0.25, 0.32), m.at(LAST + 6 * k), 0.24, (-0.3, 0.3, 0)[k])
for k in range(3): m.put(tick(2600, 0.02, 0.0035), m.at(LAST + 26) + 0.11 * k * (1 - 0.14 * k), 0.10 * 0.6 ** k, 0.5)      # one hoop falls off the box
m.save(sys.argv[1])
