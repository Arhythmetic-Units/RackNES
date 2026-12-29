"""Build Breakbeat Bandit. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from math import exp, pi, sin, tanh
from pathlib import Path
from random import Random
import subprocess
import tempfile
import zlib

HERE = Path(__file__).resolve().parent
# Two bars of eighth notes. Lowercase hits are ghost notes.
HITS = 'KHSKHKSHKhSHKkSS'
RATE = 1789773 / 72
LENGTH = 16 * 59 + 1  # DMC length register, padded to 15 address units


def drums(tmp):
    rng = Random(1979)
    bank = bytearray()
    levels = []
    for index, hit in enumerate(HITS):
        dac = 64
        data = bytearray(960)
        peaks = [0] * 7
        last = 0
        for i in range(LENGTH * 8):
            t = i / RATE
            noise = rng.uniform(-1, 1)
            metal = noise - last
            last = noise
            # A short cymbal on every chop, with occasional open hats.
            sound = metal * exp(-t * (13 if index in (7, 11) else 46)) * .65
            if hit.upper() == 'K':
                phase = (49 + index % 3) * t + 2.5 * (1 - exp(-60*t))
                sound += 1.8 * sin(2*pi*phase) * exp(-15*t) + noise * exp(-350*t)
            if hit == 'S':
                body = sin(2*pi*(174 + index)*t) + .4*sin(2*pi*331*t)
                sound += body * exp(-29*t) + 1.55 * noise * exp(-17*t)
            if index in (1, 6, 9, 14, 15) and t > .092:
                sound += noise * exp(-33*(t-.092))
            target = 64 + (23 if hit.islower() else 48) * tanh(sound)
            if dac < target:
                data[i//8] |= 1 << (i % 8)
                dac += 2
            else:
                dac -= 2
            column = i * 7 // (LENGTH * 8)
            peaks[column] = max(peaks[column], abs(dac-64))
        levels.extend(peaks)
        bank.extend(data)
    (tmp/'drums').write_bytes(bank)
    (tmp/'hits').write_bytes(bytes('KSH'.index(h.upper()) for h in HITS))
    return levels


# Four-pixel lettering adapted from Pulse Bay.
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


def panel(tmp, levels):
    FONT.update(zip('056789', ('6999996', 'f88e11e', '688e996',
                               'f112244', '6996996', '6997116')))
    for y, word in [(16, 'BREAKBEAT'), (40, 'BANDIT')]:
        label(19, y+3, word, 1, 3)
        label(16, y, word, 3 if y == 16 else 2, 3)
    # Mask and striped cap.
    for j, row in enumerate([
            '    222222    ', '  2222222222  ', ' 223333333322 ',
            '22222222222222', ' 111111111111 ', ' 133311113331 ',
            '  1331111331  ', '   11111111   ', '    222222    ',
            '    233332    ', '     2222     ']):
        for i, value in enumerate(row):
            if value != ' ':
                box(176+i*4, 16+j*4, 4, 4, int(value))
    for i, level in enumerate(levels):
        h = min(6, 1 + level//8)
        box(16+i*2, 104-h*4, 1, 8*h, 3 if i//7 % 2 else 2)
    for i in range(16):
        box(16+i*14, 136, 12, 4, 2 if i%4 == 0 else 1)
    for i, word in enumerate(['BPM', 'RATE', 'MIX', 'SLICE']):
        label(24+i*56, 160, word, 2)
    box(16, 192, 224, 1, 1)
    label(16, 200, 'A  CHOP     B  ROLL     SELECT  MIX')
    label(16, 216, 'LR SLICE    UD RATE     START   RUN', 2)
    table = bytearray(tile(x, y) for y in range(0, 240, 8) for x in range(0, 256, 8))
    table.extend(bytes([0]*16 + [0x55]*16 + [0xaa]*16 + [0xff]*16))
    (tmp/'screen').write_bytes(table)
    box(16, 216, 224, 8, 0)
    label(16, 216, 'UP NEW      DOWN FLOW + LOCK', 3)
    help_row = bytes(tile(x, 216) for x in range(16, 240, 8))
    (tmp/'help').write_bytes(help_row)
    digits = []
    for char in '0123456789':
        box(0, 0, 8, 8, 0)
        label(2, 0, char)
        digits.append(tile(0, 0))
    (tmp/'digits').write_bytes(bytes(digits))
    modes = []
    for word in ('BASE', 'LOCK', 'FLOW'):
        box(0, 0, 32, 8, 0)
        label(2, 0, word, spacing=8)
        modes.extend(tile(i*8, 0) for i in range(4))
    (tmp/'modes').write_bytes(bytes(modes))
    (tmp/'tiles').write_bytes(b''.join(tiles))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        panel(tmp, drums(tmp))
        obj = str(tmp/'bandit.o')
        subprocess.run(['ca65', '--bin-include-dir', folder, 'main.s', '-o', obj],
                       cwd=HERE, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', obj, '-o', 'BreakbeatBandit.nes'],
                       cwd=HERE, check=True)
        print('PRG + CHR CRC-32: %08X' % zlib.crc32((HERE/'BreakbeatBandit.nes').read_bytes()[16:]))
