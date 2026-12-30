# Sound for "Night four of chicken and rice." Usage: python chicken_sound.py <out.wav>
# The idea: one flat note, the same every night. The film has no tune until the three dinners land.
import sys
from kit import *

LAND = [6]; TAPS = [66, 84, 102, 120]
TYPE, SWEEP, DISH, SIGN = 132, 200, [212, 252, 292], 334
ITEMS = 'chicken · rice · bacon · potatoes · spinach · tomatoes · quinoa'
m = Mix(13.0)

# the same plate, the same note, four nights running. Each one a little duller.
for f in LAND:                                    # the fourth plate lands
    m.put(clack(), m.at(f) + 0.01, 0.6)
    m.put(pluck(NOTE['G3'], 0.7, bright=0.25, decay=0.2), m.at(f) + 0.02, 0.28)
for i, f in enumerate(TAPS):                      # the fork counts the nights: the same note, four times
    m.put(ping(), m.at(f) + 0.03, 0.11, pan=0.45)
    m.put(pluck(NOTE['G3'], 0.7, bright=0.22 - i * 0.05, decay=0.2), m.at(f) + 0.03, 0.30 - i * 0.02)

# the list gets typed: keys, and one rising note each time a word is finished
n = len(ITEMS); words = 0
for c in range(n):
    at = m.at(TYPE + 6) + c * (52 / FPS) / n
    if ITEMS[c] not in ' ·':
        m.put(noise(0.02, 1500, 6000) * np.exp(-tt(0.02) / 0.005), at, 0.08, pan=rs.uniform(-0.3, 0.3))
    if ITEMS[c] == '·' or c == n - 1:
        m.put(pluck(NOTE[['C4', 'D4', 'E4', 'G4', 'A4', 'C5', 'D5'][words]], 0.5), at, 0.20); words += 1

# the stack is swept off the table
m.put(whoosh(0.4, 300, 2600), m.at(SWEEP), 0.16, pan=-0.3)
for j in range(3):
    m.put(clack(0.15), m.at(SWEEP + 3 + j * 3), 0.22, pan=-0.2 - j * 0.2)

# three dinners, three different notes: the first tune in the film
for j, n_ in enumerate(['C5', 'E5', 'G5']):
    m.put(whoosh(0.22, 500, 3200), m.at(DISH[j] - 2), 0.09)
    m.put(pluck(NOTE[n_], 0.7, 0.45), m.at(DISH[j] + 3), 0.30, pan=(-0.2, 0.0, 0.2)[j])
m.tune(m.at(DISH[0]) + 0.3, m.at(SIGN) - 0.05, ['C4', 'G4', 'E4', 'G4', 'C5', 'G4', 'E4', 'G4'], 0.19, bass=['C2', 'C2', 'F2', 'G2'])

# the fork comes back, and it rings out
m.put(ping(2600, 0.5, 0.14), m.at(SIGN + 12), 0.14, pan=0.4)
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], 13.0 - m.at(SIGN + 2)), m.at(SIGN + 2), 0.085)
m.save(sys.argv[1])
