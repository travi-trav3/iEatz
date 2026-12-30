# Sound for "The groceries have been here since noon." Usage: python noon_sound.py <out.wav>
# The idea: the room tells the time. A bright room and a tick that slows as the light goes warm, then only
# the fridge. The cabinet light's click is the loudest thing in the film, and the tune starts on it.
import sys
import kit
from kit import *

kit.FPS = 24
SUNSET, DARK, CLICK, PRINT, T = 132, 146, 172, 237, 331 / 24
m = Mix(T)
t = np.arange(m.n) / SR
ease = lambda a, b: np.clip((t - a / 24) / ((b - a) / 24), 0, 1)

# day: air and a far-off street, bright at noon, dulling as the sun goes
day = 1 - ease(60, DARK)
bright, dull = band(rs.randn(m.n), 700, 5200), band(rs.randn(m.n), 120, 600)
m.L += bright * 0.011 * day ** 1.5 + dull * 0.012 * (0.3 + 0.7 * day); m.R += np.roll(bright, 1100) * 0.011 * day ** 1.5 + np.roll(dull, 800) * 0.012 * (0.3 + 0.7 * day)
# a few birds outside the window, early on
for f, p in ((9, 2900), (13, 3300), (38, 3100), (41, 2750), (44, 3200), (71, 2850)):
    x = tt(0.11); m.put(fade(np.sin(2 * np.pi * np.cumsum(p + 500 * np.sin(2 * np.pi * 13 * x)) / SR) * np.sin(np.pi * x / 0.11) ** 2, 0.01, 0.02), m.at(f), 0.022, pan=-0.75)
# evening crickets would say summer, so evening is only the fridge coming up underneath
hum = 0.5 * np.sin(2 * np.pi * 60 * t) + 0.8 * np.sin(2 * np.pi * 120 * t + 0.4) + 0.25 * np.sin(2 * np.pi * 180 * t) + 0.12 * np.sin(2 * np.pi * 240 * t)
lvl = 0.004 + 0.018 * ease(95, DARK + 6) - 0.014 * ease(CLICK, CLICK + 20)
m.L += hum * lvl; m.R += hum * lvl

# the clock: quick at noon, slower and lower as the light goes, then it is not there
at, gap, k = 2 / 24, 0.20, 0
while at < DARK / 24 - 0.1:
    p = at / (DARK / 24)
    m.put(tick(2300 - 900 * p, 0.03, 0.0045) + 0.5 * tick(760 - 200 * p, 0.03, 0.007), at, 0.20 - 0.05 * p, pan=0.45 if k % 2 else 0.35)
    m.put(pluck(NOTE['C5' if k % 2 else 'G4'] * 2 ** (-7 * p / 12), 0.2, 0.05, 0.04), at, 0.045 * (1 - p))
    gap = 0.20 + 0.75 * p ** 1.6; at += gap; k += 1


def switch():
    """A cabinet light: the button going in, the snap, the housing answering."""
    x = tt(0.30)
    s = 1.0 * np.sin(2 * np.pi * 1250 * x) * np.exp(-x / 0.007) + 0.7 * np.sin(2 * np.pi * 3100 * x) * np.exp(-x / 0.004)
    s += 0.9 * np.sin(2 * np.pi * 210 * x) * np.exp(-x / 0.028) + noise(0.30, 1200, 9000) * np.exp(-x / 0.0035) * 0.9
    return fade(s, 0.0004, 0.04)


m.put(switch(), m.at(CLICK), 0.55)
STEP = 6.5 / 24
A, B = ['C4', 'E4', 'G4', 'C5', 'A4', 'G4', 'E4', 'D4'], ['E4', 'G4', 'C5', 'E5', 'D5', 'C5', 'A4', 'G4']
m.tune(m.at(CLICK), m.at(PRINT) - 0.02, A, 0.15, step=STEP, bass=['C2', 'F2'])
for k_ in range(3):                                                  # the print slides in and settles against the bag
    m.put(noise(0.12, 900, 5200) * np.sin(np.pi * tt(0.12) / 0.12) ** 2, m.at(PRINT - 8 + k_ * 2.4), 0.07, pan=-0.6 + 0.15 * k_)
m.put(noise(0.09, 220, 1900) * np.exp(-tt(0.09) / 0.016), m.at(PRINT), 0.30, pan=-0.25)
m.put(thunk(0.18, 120, 80), m.at(PRINT), 0.20, pan=-0.25)
m.tune(m.at(PRINT), m.at(PRINT) + 8 * STEP - 0.02, B, 0.19, step=STEP, bass=['A1', 'G2'])
END = m.at(PRINT) + 8 * STEP
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], T - END, 0.04, 1.2), END, 0.12)
m.put(pluck(NOTE['C5'], 0.8, 0.3, 0.3), END, 0.16)
m.save(sys.argv[1])
