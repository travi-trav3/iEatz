# Sound for "You only know one way to cook an egg." Usage: python egg_sound.py <out.wav>
# The idea: the carton is a xylophone. Every scrambled pair plays the same note. The fourth pair is the first
# new note in the film, the fifth answers it, and those two open the tune. The last two eggs finish it.
import sys
import kit
from kit import *

kit.FPS = 24
P2, P3, P4, P5 = 34, 55, 130, 192
L2, L3, C1, C2 = P2 + 9, P3 + 9, P4 + 12, P5 + 13
TYPE, OFF, END, T = 87, 120, 278, 318 / 24
WORDS = 'eggs, canned tomatoes,\nonion, potatoes, parsley'
m = Mix(T); t = np.arange(m.n) / SR

air = band(rs.randn(m.n), 200, 1800)                                  # a quiet room, so the gaps are not dead
m.L += air * 0.0035; m.R += np.roll(air, 900) * 0.0035


def bar(note, at, gain, pan=0.0):
    """One bar of the carton: a hollow wooden note with the shell's tap on top."""
    m.put(pluck(NOTE[note], 0.7, 0.38, 0.20), at, gain, pan)
    m.put(pluck(NOTE[note] / 2, 0.4, 0.0, 0.09), at, gain * 0.45, pan)
    x = tt(0.03); m.put(np.sin(2 * np.pi * 2700 * x) * np.exp(-x / 0.0035) + noise(0.03, 1800, 7000) * np.exp(-x / 0.002) * 0.5, at, gain * 0.35, pan)


def paper(at, gain, pan, d=0.10, lo=900, hi=5200):
    m.put(noise(d, lo, hi) * np.sin(np.pi * tt(d) / d) ** 2, at, gain, pan)


def card(at, pan):
    """Stiff card dropping into pressed pulp: the slide, then a soft knock."""
    for k in range(3):
        paper(at - 0.20 + 0.06 * k, 0.05 + 0.02 * k, pan)
    m.put(noise(0.10, 220, 1700) * np.exp(-tt(0.10) / 0.016), at, 0.30, pan); m.put(thunk(0.18, 125, 82), at, 0.22, pan)


# the same note, three times, two eggs each. The first one is heard on the opening frame.
for f, lab, pan in ((1, None, -0.3), (P2, L2, -0.3), (P3, L3, 0.3)):
    bar('E4', m.at(f), 0.30, pan); bar('E4', m.at(f + 3), 0.24, pan)
    if lab:
        m.put(noise(0.06, 300, 2400) * np.exp(-tt(0.06) / 0.010), m.at(lab), 0.24, pan); paper(m.at(lab - 3), 0.035, pan, 0.12)
# typing, one soft key a letter (the picture shows floor(2.1 * frames) letters)
for k, ch in enumerate(WORDS):
    if ch in ' \n': continue
    at = m.at(TYPE + 8 + (k + 1) / 2.1); x = tt(0.03)
    m.put(tick(1500 + 260 * ((k * 7) % 5), 0.03, 0.004) + 0.8 * np.sin(2 * np.pi * 240 * x) * np.exp(-x / 0.007), at, 0.050 + 0.012 * ((k * 3) % 4), pan=0.10 * ((k % 3) - 1))
# the labels are swept off
for k in range(3):
    paper(m.at(OFF + 2.5 * k), 0.11, -0.3 + 0.3 * k, 0.20, 700, 4200)
# a new note, and the tune opens on the card
bar('A4', m.at(P4), 0.30, -0.3); bar('A4', m.at(P4 + 3), 0.24, -0.3)
card(m.at(C1), -0.25)
STEP = 6.25 / 24
m.tune(m.at(C1), m.at(P5) - 0.02, ['C4', 'E4', 'G4', 'A4', 'G4', 'E4', 'D4', 'G4'], 0.15, step=STEP, bass=['C2', 'F2'])
bar('D5', m.at(P5), 0.30, 0.3); bar('D5', m.at(P5 + 3), 0.24, 0.3)
card(m.at(C2), 0.25)
m.tune(m.at(C2), m.at(END) - 0.06, ['E4', 'G4', 'C5', 'E5', 'D5', 'C5', 'A4', 'D5'], 0.18, step=STEP, bass=['A1', 'F2', 'G2'])
# the camera arrives at the last two eggs: two notes and the chord they belong to
bar('G4', m.at(END), 0.28, -0.1); bar('C5', m.at(END + 4), 0.32, 0.2)
m.put(chord([('C3', 1.0), ('G3', 0.7), ('E4', 0.6), ('G4', 0.45), ('D5', 0.3)], T - m.at(END + 4), 0.04, 1.2), m.at(END + 4), 0.12)
m.save(sys.argv[1])
