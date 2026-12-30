# Sound for "You own nine sauces and no dinner." Usage: python sauce_sound.py <out.wav>
# The idea: the jars are the instrument. Nine rising glass notes, one as the focus lands on each. The
# tenth is missing: the focus lands on the food and there is only the fridge. The door is the downbeat
# and the same nine notes come back as a tune.
import sys
import kit
from kit import *

kit.FPS = 24
JARS = [8 + 13 * i for i in range(9)]
TYPE, BACK, SHUT = 138, 200, 216
SCALE = ['C4', 'D4', 'E4', 'G4', 'A4', 'C5', 'D5', 'E5', 'G5']
m = Mix(13.0)


def glass(freq, d=1.1, full=0.5):
    """A fingernail on a jar: a clear tone, two uneven partials, and a small knock from what is inside."""
    t = tt(d)
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.34)
    s += 0.34 * np.sin(2 * np.pi * freq * 2.71 * t + 0.4) * np.exp(-t / 0.13)
    s += 0.15 * np.sin(2 * np.pi * freq * 5.15 * t) * np.exp(-t / 0.045)
    s += 0.35 * full * np.sin(2 * np.pi * freq * 0.5 * t) * np.exp(-t / 0.05)
    s[:int(0.004 * SR)] += noise(0.004, 2500, 9000)[:int(0.004 * SR)] * 0.25
    return fade(s, 0.0012, 0.05)


# the fridge: a low hum with a little air in it, muffled the moment the door shuts
t = np.arange(m.n) / SR
hum = 0.55 * np.sin(2 * np.pi * 60 * t) + 0.8 * np.sin(2 * np.pi * 120 * t + 0.4) + 0.30 * np.sin(2 * np.pi * 180 * t) + 0.16 * np.sin(2 * np.pi * 240 * t + 1)
air = band(rs.randn(m.n), 180, 1500)
open_ = np.clip(1 - (t - m.at(SHUT)) / 0.03, 0, 1)
level = (0.020 + 0.012 * np.clip((t - m.at(JARS[-1])) / 1.0, 0, 1)) * (0.12 + 0.88 * open_) * np.minimum(1, t / 0.05)
m.L += (hum + 0.9 * air) * level; m.R += (hum + 0.9 * np.roll(air, 900)) * level

for i, (f, n_) in enumerate(zip(JARS, SCALE)):
    m.put(glass(NOTE[n_], full=0.9 - i * 0.05), m.at(f), 0.20, pan=-0.35 + 0.02 * i)

# typing, barely there
for k in range(0, 40, 2):
    m.put(tick(1500 + rs.uniform(-200, 300), 0.02, 0.003), m.at(TYPE + 1 + k * 0.9 + rs.uniform(-0.2, 0.2)), 0.035, pan=rs.uniform(-0.2, 0.2))

# step back, door, and the jars complaining about it
m.put(whoosh((SHUT - BACK) / 24, 160, 1300, 1.4), m.at(BACK), 0.10, pan=0.25)
m.put(thunk(0.34, 105, 44), m.at(SHUT), 0.62)
m.put(noise(0.10, 120, 700) * np.exp(-tt(0.10) / 0.025), m.at(SHUT) + 0.012, 0.30)
for k in range(6):
    m.put(glass(rs.uniform(1500, 2600), 0.12, 0) * 0.7, m.at(SHUT) + 0.035 + 0.028 * k + rs.uniform(0, 0.012), 0.050 * 0.78 ** k, pan=rs.uniform(-0.4, 0.4))

# the same nine notes, in the order a tune would use them
TUNE = ['E4', 'G4', 'C4', 'D4', 'A4', 'C5', 'G5', 'E5', 'D5']
STEP = 6.5 / 24
for i, n_ in enumerate(TUNE):
    at = m.at(SHUT) + STEP * (i + 1)
    m.put(pluck(NOTE[n_], 0.6, 0.35), at, 0.17, pan=-0.25 if i % 2 else 0.25)
    m.put(glass(NOTE[n_], 0.8, 0), at, 0.085, pan=0.25 if i % 2 else -0.25)
for j, b in enumerate(['C2', 'F2', 'G2']):
    x = tt(0.7); m.put(fade(np.sin(2 * np.pi * NOTE[b] * x) * np.exp(-x / 0.26), 0.004, 0.05), m.at(SHUT) + STEP * 4 * j + (0 if j else 0.02), 0.22)
END = m.at(SHUT) + STEP * 10
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], 13.0 - END, 0.03, 1.2), END, 0.12)
m.put(glass(NOTE['C5'], 1.2, 0), END, 0.10)
m.save(sys.argv[1])
