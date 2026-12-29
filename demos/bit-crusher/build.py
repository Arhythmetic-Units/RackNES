"""Build Bit Crusher. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from math import exp, sin, tau
from pathlib import Path
from random import Random
import subprocess
import tempfile
import zlib

HERE = Path(__file__).resolve().parent


def samples():
    # Eight 1537-byte DMC hits, aligned to 25 address units. Rate index 14.
    rng = Random(6502)
    bank = bytearray()
    for k in range(8):
        data = bytearray(1600)
        level = 64
        for i in range(1537 * 8):
            t = i * 72 / 1789773
            n = rng.uniform(-1, 1)
            tone = lambda f: sin(tau * f * t)
            sound = (
                (n + .6*tone(187)) * exp(-17*t),
                sin(tau*(48*t + 2*(1-exp(-74*t)))) * exp(-11*t),
                (tone(391)+tone(637)+n*.4) * exp(-12*t),
                n * exp(-8*t) * (1 if t > .08 else (i//430) % 2),
                (tone(711)+tone(1043)+tone(1355)) * exp(-9*t),
                (tone(115)+tone(230)*n) * exp(-19*t),
                n * exp(-6*t) * (.6+.4*tone(23)),
                (tone(220 + 620*t) + n*.5) * exp(-14*t),
            )[k]
            if level < 64 + 52*max(-1, min(1, sound)):
                data[i//8] |= 1 << (i % 8)
                level += 2
            else:
                level -= 2
        bank.extend(data)
    return bank


def patterns():
    # Each track occupies a full page. Four consecutive patterns form a chain.
    grooves = [
        (0x1111, 0x1010, 0x4240, 0x5555, 0x8010),
        (0x1141, 0x1010, 0x2484, 0x555d, 0x4080),
        (0x2109, 0x1010, 0x8420, 0x4444, 0x1040),
        (0x4941, 0x1010, 0x2024, 0xdddd, 0x8200),
        (0x1011, 0x0010, 0x2248, 0x4949, 0x0400),
        (0x1111, 0x1110, 0x4444, 0xffff, 0x8888),
        (0x0401, 0x1000, 0x4080, 0x2222, 0x0010),
        (0x1249, 0x9080, 0x2244, 0x55df, 0x4820),
    ]
    for track in range(5):
        for page in range(16):
            mask = grooves[page//2][track]
            if page & 1:
                mask ^= (0x4000, 0x8000, 0x0082, 0x8800, 0x2000)[track]
            for step in range(16):
                hit = (mask >> step) & 1
                accent = 2 if step % 4 == 0 else 0
                lock = (step//2 % 4)*4 if track == 2 else 0
                yield hit * (1 + accent + lock + (32 if page & 1 and step == 15 else 0))


# Four-pixel alphabet adapted from Pulse Bay and Breakbeat Bandit.
FONT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ +1234', (
    '699f999', 'e99e99e', '7888887', 'e99999e', 'f88e88f', 'f88e888',
    '788b997', '999f999', 'e44444e', '1111196', '99aca99', '888888f',
    '9ff9999', '9ddbb99', '6999996', 'e99e888', '69999b7', 'e99ea99',
    '788611e', 'f444444', '9999996', '9999966', '9999ff9', '9966699',
    '9996444', 'f11248f', '0000000', '0044e44', '4c4444e', '691248f',
    'e11611e', '99f1111')))
pixels = [bytearray(256) for _ in range(240)]


def box(x, y, w, h, color):
    for row in pixels[y:y+h]:
        row[x:x+w] = bytes([color]) * w


def label(x, y, word, color=3, size=1, spacing=6):
    for char in word:
        for j, line in enumerate(FONT[char]):
            for i in range(4):
                if int(line, 16) & (8 >> i):
                    box(x+i*size, y+j*size, size, size, color)
        x += spacing * size


tiles = {}


def tile(x, y):
    data = bytes(sum((pixels[j][x+i] >> bit & 1) << (7-i) for i in range(8))
                 for bit in range(2) for j in range(y, y+8))
    return tiles.setdefault(data, len(tiles))


def art(tmp):
    FONT.update(zip('056789', ('6999996', 'f88e11e', '688e996',
                              'f112244', '6996996', '6997116')))
    box(0, 0, 256, 240, 0)
    label(17, 9, 'BIT CRUSHER', 3, 2, 5)
    label(154, 16, 'BPM', 2, spacing=8)
    for y in (28, 87, 187, 212):
        for x in range(16, 240, 8):
            for j in range(3):
                box(x+j, y+j, 4, 1, 2)
    for i, word in enumerate(('PRESS', 'HAMMER', 'GEAR', 'STEAM', 'SCRAP')):
        x = 24 + i*40
        box(x-3, 37, 30, 30, 1)
        box(x-1, 39, 26, 26, 0)
        box(x+10, 67, 4, 5, 1)
        label(x-2, 73, word, 3, spacing=5)
        label(24, 104+i*16, word, 3, spacing=7)
    for x in range(80, 208, 32):
        box(x, 97, 30, 2, 1)
        box(x, 97, 6, 2, 2)
    label(16, 221, 'A HIT   B ACCENT   SELECT EDIT', 3, spacing=7)
    screen = bytearray(tile(x, y) for y in range(0, 240, 8) for x in range(0, 256, 8))
    for y in range(8):
        for x in range(8):
            screen.append(0x55 if y in (1, 2) else 0xaa if y in (3, 4, 5) and 2 < x < 7 else 0)
    (tmp/'screen').write_bytes(screen)

    def glyph(c):
        box(0, 0, 8, 8, 0)
        label(2, 0, c)
        return tile(0, 0)

    (tmp/'digits').write_bytes(bytes(map(glyph, '0123456789')))
    names = ['TEMPO', 'SWING', 'KIT', 'PATTERN', 'TUNE', 'DECAY', 'CHAOS',
             'LENGTH', 'MUTE', 'SOUND', 'REPEAT', 'CHANCE', 'LOCK', 'STOP']
    names += ['FOUNDRY', 'ARCADE', 'SEWER', 'JUNKYARD', 'CIRCUIT', 'REACTOR', 'GHOST', 'MELTDOWN']
    names += ['FLOW', 'PAUSED', 'A NEW', 'B FLOW', 'B LOCK']
    (tmp/'names').write_bytes(bytes(glyph(c) for name in names for c in name.ljust(8)))
    cells = []
    for flags in range(16):
        box(0, 0, 8, 8, 3 if flags & 8 else 0)
        box(1, 1, 6, 6, 1)
        if flags & 1:
            box(1, 1, 6, 6, 3 if flags & 2 else 2)
        if flags & 4:
            box(0, 3, 8, 2, 3)
        if flags & 8:
            box(1, 1, 6, 1, 0)
            box(1, 6, 6, 1, 0)
        cells.append(tile(0, 0))
    (tmp/'cells').write_bytes(bytes(cells))
    frames = []
    for k in range(5):
        for active in range(2):
            box(0, 0, 24, 24, 0)
            c = 3 if active else 1
            if k == 0:
                box(8, 0, 8, 7+active*7, 1)
                box(3, 6+active*7, 18, 6, c)
                box(2, 20, 20, 3, 2)
            if k == 1:
                for i in range(16):
                    box(i+2, 17-i*(1-active), 3, 3, 1)
                box(13, 1+active*12, 8, 11, c)
                box(11, 21, 12, 3, 2)
            if k == 2:
                for y in range(24):
                    for x in range(24):
                        r = (x-12)**2+(y-12)**2
                        teeth = min(abs(x-12), abs(y-12)) < 3 if active else abs(abs(x-12)-abs(y-12)) < 4
                        if 12 < r < (132 if teeth else 65):
                            box(x, y, 1, 1, c)
            if k == 3:
                for i in range(3):
                    for j in range(5+active*9):
                        box(4+i*7+int(2*sin(j+i)), 16-j, 2, 1, c)
                box(2, 17, 20, 6, 2)
            if k == 4:
                for i in range(3):
                    box((i*8+active*4)%20, 9-i*active*4, 5, 6, c)
                box(0, 16, 24, 3, 2)
                for i in range(4):
                    box(1+i*6, 20, 4, 3, 1)
            frames.extend(tile(x, y) for y in (0, 8, 16) for x in (0, 8, 16))
    (tmp/'frames').write_bytes(bytes(frames))
    print(len(tiles), 'tiles')
    (tmp/'tiles').write_bytes(b''.join(tiles))


with tempfile.TemporaryDirectory() as folder:
    tmp = Path(folder)
    art(tmp)
    (tmp/'bank').write_bytes(samples())
    (tmp/'patterns').write_bytes(bytes(patterns()))
    obj = str(tmp/'crusher.o')
    subprocess.run(['ca65', '--bin-include-dir', folder, 'main.s', '-o', obj],
                   cwd=HERE, check=True)
    subprocess.run(['ld65', '-C', 'cartridge.cfg', obj, '-o', 'BitCrusher.nes'],
                   cwd=HERE, check=True)
    print('PRG + CHR CRC-32: %08X' % zlib.crc32((HERE/'BitCrusher.nes').read_bytes()[16:]))
