# Sound for "The groceries are home. Dinner is not decided." Usage: python receipt_sound.py <out.wav>
# The idea: the printer is the instrument. Every line it prints is a zip, the paper feed is the bed,
# and the notes that play as the receipt is read are the scale the tune is then built from.
import sys
from kit import *

ITEM_AT = [22, 31, 40, 49, 58, 67, 76]
STAMP, BAND, CHIP_AT, COUPON_AT, TEAR = 116, 166, [172, 179, 186, 193, 200, 207, 214], [244, 264, 284], 322
SCROLLS = [(94, 118), (150, 168), (222, 242), (252, 300), (300, 318)]
m = Mix(13.0)


def zip_(n=7, gap=0.022, lo=1800, hi=5200):
    out = np.zeros(int(SR * (n * gap + 0.03)))
    for j in range(n):
        k = tt(0.016); i = int(j * gap * SR)
        out[i:i + len(k)] += band(rs.randn(len(k)), lo, hi) * np.exp(-k / 0.005)
    return out


# the paper feed: a motor under every camera move
for a, b in SCROLLS:
    d = (b - a) / FPS; x = tt(d)
    feed = (np.sin(2 * np.pi * 92 * x) * 0.6 + noise(d, 250, 1100) * 0.5) * np.sin(np.pi * x / d) ** 0.6
    m.put(feed, m.at(a), 0.07)

# the hook is already printed: one zip to open, then a line at a time
m.put(zip_(12), 0.02, 0.11)
for f in ITEM_AT + [84, 90]:
    m.put(zip_(), m.at(f), 0.12, pan=rs.uniform(-0.2, 0.2))

# 6:40: a stamp, a clock, one cricket, and no music
m.put(thunk(0.25, 110, 48), m.at(STAMP), 0.75)
for j in range(3):
    m.put(tick(2600 if j % 2 else 2200, 0.02, 0.003), m.at(STAMP + 8) + j * 0.33, 0.16, pan=0.3)
x = tt(0.5)
m.put(np.sin(2 * np.pi * 4300 * x) * (np.sin(2 * np.pi * 36 * x) > 0.2) * np.sin(np.pi * x / 0.5), m.at(STAMP + 16), 0.035, pan=-0.5)

# the scan: a beep, then one rising note for every line that is read
b = tt(0.09)
m.put(fade(np.sin(2 * np.pi * 1250 * b), 0.003, 0.01), m.at(BAND), 0.13)
m.put(fade(np.sin(2 * np.pi * 1660 * b), 0.003, 0.01), m.at(BAND) + 0.11, 0.13)
SCALE = ['C4', 'D4', 'E4', 'G4', 'A4', 'C5', 'D5']
for j, f in enumerate(CHIP_AT):
    m.put(pluck(NOTE[SCALE[j]], 0.5, 0.35), m.at(f), 0.24, pan=(-0.25 if j % 2 == 0 else 0.25))
    m.put(tick(3000, 0.012, 0.003), m.at(f), 0.06)

# the same six notes, now a tune, while the dinners print
m.tune(m.at(224), m.at(TEAR) - 0.05, ['C4', 'E4', 'G4', 'A4', 'C5', 'A4', 'G4', 'D4'], 0.18, bass=['C2', 'A1', 'F2', 'G2'])
for j, f in enumerate(COUPON_AT):
    m.put(zip_(9), m.at(f), 0.10)
    m.put(pluck(NOTE[['E5', 'G5', 'C6'][j]], 0.7, 0.45), m.at(f + 3), 0.24, pan=(-0.2, 0.0, 0.2)[j])

# the tear, and it rings out
t = tt(0.28)
m.put(band(rs.randn(len(t)), 900, 6500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * t))) * np.sin(np.pi * t / 0.28) ** 0.5, m.at(TEAR), 0.20)
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], 13.0 - m.at(TEAR + 6)), m.at(TEAR + 6), 0.085)
m.save(sys.argv[1])
