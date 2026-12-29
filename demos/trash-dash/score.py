"""Trash Dash score and instrument data. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from math import exp, pi, sin


# One line per course. Each phrase is two bars of (sixteenth, MIDI pitch,
# length). The third and fourth phrases answer the first two.
PHRASES = [
    [(0,64,3),(3,67,1),(6,69,4),(12,67,2),(15,64,3),(20,62,2),(23,60,4)],
    [(2,62,2),(5,64,3),(10,67,3),(14,71,2),(18,69,4),(24,64,2),(26,62,3)],
    [(0,64,5),(7,67,1),(9,71,3),(14,69,3),(19,67,3),(24,62,5)],
    [(3,67,3),(7,65,2),(10,62,2),(15,60,4),(20,64,2),(23,62,2),(26,60,4)],
]
# The bass progression and the response notes are independent of the lead.
BASS = [
    (36,41,38,43,33,40,41,43), (41,38,36,43,41,40,38,43),
    (33,38,41,40,33,36,38,40), (38,43,36,41,38,40,41,43),
    (41,40,33,36,38,41,40,40), (33,36,38,40,41,38,36,40)
]
# Degrees above middle C in the white-key scale, negative degrees wrap down.
MELODIES = [
    None,
    [(0,5,2),(4,4,2),(7,2,4),(12,0,2),(16,1,5),(23,3,2),(26,2,3)],
    [(2,2,5),(9,0,2),(12,-1,4),(19,-2,4),(25,0,2),(28,1,2)],
    [(0,1,1),(3,3,2),(6,5,2),(10,4,3),(16,2,2),(20,1,3),(26,4,3)],
    [(0,5,3),(6,2,4),(13,3,2),(16,2,5),(22,0,2),(25,-1,4)],
    [(0,-2,2),(3,0,2),(6,2,3),(10,1,1),(12,0,2),(16,2,3),(22,4,2),(26,2,4)]
]


def pitch(degree):
    return 60 + 12*(degree//7) + (0, 2, 4, 5, 7, 9, 11)[degree%7]


def timer(note, divisor=16):
    return round(1789773/(divisor*440*2**((note-69)/12)))-1


def song(theme):
    melody = {}
    for phrase in range(4):
        if theme == 0:
            notes = PHRASES[phrase]
        else:
            first = [0, 2, -1, 0][phrase]
            second = [0, -2, 1, -3][phrase]
            notes = [(at, pitch(d + (first if at < 16 else second)), length)
                     for at, d, length in MELODIES[theme]]
        for at, note, length in notes:
            for age in range(length):
                melody[32*phrase+at+age] = (note, age)
    rows = []
    for step in range(128):
        bar, s = divmod(step, 16)
        root = BASS[theme][bar]
        lead, age = melody.get(step, (60, 7))
        # Short chord answers in the spaces between lead phrases.
        third = 3 if root in (33,38,40) else 4
        answer = {2:7, 7:third, 11:12, 14:7}.get(s)
        bass = {0:0, 6:7, 9:12, 12:7, 15:0} if theme%2 == 0 else {0:0, 5:12, 8:7, 12:0}
        low = next((bass[i] for i in range(s, max(-1, s-4), -1) if i in bass), None)
        a = timer(lead)
        b = timer(root+12+(answer or 0))
        c = timer(root+(low or 0), 32)
        drum = 9 if s in (4, 12) else 3 if s in (2, 6, 10, 14) else 0
        if theme == 2 and bar%2 == 0:
            drum = 0
        kick = s in [(0, 7, 10), (0, 6, 8), (0, 10), (0, 5, 10), (0, 7, 8), (0, 3, 8, 11)][theme]
        # Spare high bits encode sustain age, articulation and rests.
        rows.append((a&255, (a>>8) | age<<4, b&255, (b>>8) | (128 if answer else 0),
                     c&255, (c>>8) | (128 if low is None else 0), drum, int(kick)))
    return bytes(v for column in zip(*rows) for v in column)


def effects():
    # Each effect owns a 24-frame slot. Pitch sweeps only change the low
    # timer byte while in the same octave, keeping the pulse phase continuous.
    sounds = [
        [(n, v) for n, v in zip([52,54,56,58,60,61,62,62,62], [3,4,4,4,3,3,2,1,1])],
        [(76,v) for v in (4,4,3,2)] + [(81,v) for v in (4,3,3,2,2,1,1)],
        [(n,v) for n,v in zip([55,51,47,44,42,41,40], [6,6,5,4,3,2,1])],
        [(n,v) for n in [60,64,67,72] for v in [5,4,3,2,1]],
        [(n,v) for n in [57,53,48] for v in [5,5,4,3,2,1]],
        [(n,v) for n in [67,72,76] for v in [4,3,2,1]],
        [(n,v) for n in [60,64,67,69,72] for v in [5,4,3,2]],
        [(n,v) for n in [55,52,48,43] for v in [6,5,4,3,2]],
        [(n,v) for n,v in zip([69,67,64,60,57,55], [3,4,4,3,2,1])],
        [(n,v) for n,v in zip([48,55,43,50,39,42], [5,4,4,3,2,1])]
    ]
    rows = [(0,0,0)]*256
    for slot, sound in enumerate(sounds):
        for i, (note, volume) in enumerate(sound):
            value = timer(note)
            rows[slot*24+i+1] = (value&255, 8+(value>>8), 0xb0+volume)
    return bytes(v for column in zip(*rows) for v in column)


def kick():
    data = bytearray(641)
    level = 64
    for i in range(len(data)*8):
        t = i*54/1789773
        target = 64 + 27*exp(-23*t)*sin(2*pi*(53*t+1.5*(1-exp(-56*t))))
        if level < target:
            data[i//8] |= 1 << (i%8)
            level += 2
        else:
            level -= 2
    return data
