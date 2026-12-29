# Sound for "Day 8 of 'cooking more.'" Usage: python doorbell_sound.py <out.wav>
# The idea: the doorbell is the only instrument for half the film, a little flatter every night.
# The punchline is the ring that does not come. Then a pan.
import sys
from kit import *

RINGS = [4, 50, 82, 108, 130, 148, 164]
BLINK, REST, WARM, VIEW, SIGN = 176, 196, 214, 250, 340
m = Mix(13.0)

# a quiet night outside: crickets, until the pan takes over
t = np.arange(m.n) / SR
chirp = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 1.7 * t) > 0.55)
night = np.clip(1 - (t - m.at(WARM)) / 1.5, 0, 1)
m.L += chirp * 0.012 * night; m.R += chirp * 0.009 * night

# seven deliveries: the same two notes, sagging, with a bag landing after each
for i, f in enumerate(RINGS):
    cents = -14 * i
    k = 2 ** (cents / 1200)
    m.put(bell(NOTE['E5'] * k, NOTE['C5'] * k, 0.9 if i > 2 else 1.1), m.at(f), 0.26 - i * 0.012, pan=0.35)
    m.put(noise(0.14, 400, 3200) * np.exp(-tt(0.14) / 0.04), m.at(f + 9), 0.14, pan=-0.1)      # paper
    m.put(thunk(0.2, 80, 50), m.at(f + 10), 0.42)

# the porch light blinks, a night passes
m.put(tick(1500, 0.03, 0.006), m.at(BLINK), 0.22, pan=0.5)
m.put(tick(1900, 0.03, 0.006), m.at(BLINK + 9), 0.22, pan=0.5)

# the rest: one soft wooden tick where the bell should be, then nothing
m.put(pluck(NOTE['C4'], 0.25, bright=0.05, decay=0.05), m.at(REST), 0.12)

# a pan, somewhere inside. It comes up slowly and stays.
sz = sizzle(13.0 - m.at(WARM))
env = np.minimum(1, tt(len(sz) / SR) / 1.2) * np.minimum(1, (len(sz) / SR - tt(len(sz) / SR)) / 0.8)
m.put(sz * env, m.at(WARM), 0.085, pan=-0.45)
m.put(ping(1800, 0.6, 0.2), m.at(WARM + 20), 0.07, pan=-0.5)                                   # a lid

# the window opens up on dinner, and now there is a tune
m.put(whoosh(0.5, 300, 2400), m.at(VIEW), 0.10, pan=-0.3)
for j, n_ in enumerate(['E5', 'G5', 'C6']):
    m.put(pluck(NOTE[n_], 0.7, 0.4), m.at(VIEW + 10 + j * 5), 0.22, pan=-0.2 + j * 0.2)
m.tune(m.at(VIEW) + 0.9, m.at(SIGN) - 0.05, ['C4', 'E4', 'G4', 'E4', 'A4', 'G4', 'E4', 'G4'], 0.17, bass=['C2', 'A1', 'F2', 'G2'])

# the mat, a chord, and the porch light goes out
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], 13.0 - m.at(SIGN + 2)), m.at(SIGN + 2), 0.085)
m.put(tick(1400, 0.04, 0.008), m.at(384), 0.25, pan=0.5)
m.save(sys.argv[1])
