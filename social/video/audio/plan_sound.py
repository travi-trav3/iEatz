# Sound for "Sunday you planned seven dinners. It is Wednesday." Usage: python plan_sound.py <out.wav>
# The idea: every excuse is a magnet click. The clicks start in time, crowd each other and fall out of it.
# Paper comes down, then nothing. One clean click as the new sheet goes up, and the tune starts in time.
import sys
import kit
from kit import *

kit.FPS = 24
NOTES, DROP, SHEET, T = [15, 46, 61, 73, 83, 90, 95], 122, 206, 13.5
m = Mix(T)


def click(f0=1700, body=170, hard=1.0):
    """A magnet snapping to a steel door: a hard tick, the door panel's dull answer, a trace of ring."""
    t = tt(0.26)
    s = 0.8 * np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.006) + 0.35 * np.sin(2 * np.pi * f0 * 2.4 * t) * np.exp(-t / 0.004)
    s += 0.9 * np.sin(2 * np.pi * body * t) * np.exp(-t / 0.030) + 0.25 * np.sin(2 * np.pi * body * 2.9 * t) * np.exp(-t / 0.055)
    s += noise(0.26, 1500, 8000) * np.exp(-t / 0.003) * 0.5 * hard
    return fade(s, 0.0006, 0.03)


def rustle(d, lo=900, hi=6500, rate=16):
    """Paper moving through air: noise that breathes in uneven puffs."""
    t = tt(d); k = int(d * rate) + 3
    e = np.interp(t, np.linspace(0, d, k), rs.uniform(0.15, 1.0, k))
    return fade(noise(d, lo, hi) * e * np.sin(np.pi * np.minimum(1, t / d)) ** 0.7, 0.004, 0.04)


t = np.arange(m.n) / SR                                              # the kitchen: barely a room
room = band(rs.randn(m.n), 90, 420) * 0.010 + 0.006 * np.sin(2 * np.pi * 120 * t)
quiet = 1 - 0.75 * np.clip((t - 6.3) / 0.3, 0, 1)
m.L += room * quiet; m.R += np.roll(room, 700) * quiet

# Sunday: the plan has a pulse, one soft wooden note a beat. It gives up as the notes pile on.
BEAT = 13 / 24
for i in range(9):
    at = 2 / 24 + i * BEAT
    m.put(pluck(NOTE[['C4', 'E4', 'G4', 'E4'][i % 4]] * 2 ** (-0.35 * max(0, i - 3) / 12), 0.5, 0.3), at, 0.17 * (1 - 0.085 * i), pan=0.15 * (-1) ** i)

for i, f in enumerate(NOTES):                                        # seven excuses, each a click and its own wrong note
    m.put(rustle(0.16), m.at(f - 4), 0.07, pan=[-0.4, 0.3, -0.1, -0.4, 0.3, -0.3, 0][i])
    m.put(click(1500 + 170 * (i * 3 % 5), 150 + 14 * (i * 2 % 5)), m.at(f), 0.34 + 0.02 * i, pan=[-0.4, 0.3, -0.1, -0.4, 0.3, -0.3, 0][i])
    m.put(pluck(NOTE[['C4', 'F4', 'D#4', 'A3', 'F#4', 'B3', 'C#4'][i]], 0.35, 0.2, 0.09), m.at(f), 0.10)

# everything lets go: magnets first, then the paper
for k in range(8):
    m.put(click(1900 + rs.uniform(-300, 500), 240), m.at(DROP) + k * 0.022 + rs.uniform(0, 0.012), 0.10, pan=rs.uniform(-0.6, 0.6))
for k in range(7):
    m.put(rustle(rs.uniform(0.45, 0.75), 600, 5200, 14), m.at(DROP) + 0.03 + 0.05 * k, 0.13, pan=rs.uniform(-0.6, 0.6))
for k in range(6):
    m.put(noise(0.07, 250, 2200) * np.exp(-tt(0.07) / 0.018), m.at(DROP) + 0.62 + 0.075 * k + rs.uniform(0, 0.04), 0.13 * 0.86 ** k, pan=rs.uniform(-0.6, 0.6))

# nothing. Then the sheet slides up the door, and one clean click.
m.put(rustle(14 / 24, 1200, 5000, 9), m.at(SHEET - 15), 0.09)
m.put(click(2050, 165, 0.8), m.at(SHEET), 0.50)
STEP = 6.5 / 24
m.tune(m.at(SHEET) + 2 * STEP, m.at(SHEET) + 14 * STEP - 0.01, ['C4', 'G4', 'E4', 'A4', 'C5', 'G4', 'D5', 'C5', 'E5', 'C5', 'A4', 'G4'], 0.19, step=STEP, bass=['C2', 'A1', 'G2'])
END = m.at(SHEET) + 14 * STEP
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], T - END, 0.05, 1.1), END, 0.12)
m.put(pluck(NOTE['C5'], 0.8, 0.3, 0.3), END, 0.16)
m.save(sys.argv[1])
