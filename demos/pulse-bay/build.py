"""Build Pulse Bay with Python and cc65. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
import random
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
# Each hex digit is one row of a four-column glyph.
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


def panel():
    rng = random.Random(8)
    for _ in range(18):
        box(rng.randrange(12, 244), rng.randrange(12, 62), 1, 1, 1)
    for y in range(-27, 20):
        radius = int((27**2 - y*y)**0.5)
        if y < -4 or y % 6 < 4:
            box(192-radius, 46+y, 2*radius, 1, 3 if y < -4 else 2)
    for x in range(12, 244):
        height = max(0, 23-abs(x-149), 32-abs(x-235), 11-abs(x-163))
        box(x, 72-height//2, 1, height//2, 1)
    box(12, 72, 232, 1, 2)
    for y in range(75, 89, 3):
        for _ in range(4):
            box(rng.randrange(12, 230), y, rng.randrange(3, 14), 1, 1)
        width = 28-(y-75)
        box(192-width+rng.randrange(-4, 5), y, width*2, 1, 2)
    for x, y, word in [(16, 16, 'PULSE'), (16, 40, 'BAY')]:
        label(x+2, y+2, word, 1, 3)
        label(x, y, word, 3, 3)
    label(78, 50, 'SYNTH', 2)
    label(16, 96, 'SELECT', 2)
    label(144, 96, 'START', 2)
    for i, note in enumerate('CDEGAC'):
        x = 11 + i*40
        box(x, 128, 34, 66, 1)
        box(x+1, 129, 32, 62, 0)
        label(x+11, 152, note, 3, 3)
        label(x+18-3*len(KEYS[i]), 176, KEYS[i], 2)
    label(16, 208, '1P  LEAD + LOOP', 3)
    label(144, 208, '2P  BASS + KIT', 3)


KEYS = ['LEFT', 'DOWN', 'UP', 'RIGHT', 'B', 'A']
tiles = {}


def tile(x, y):
    data = bytes(sum((pixels[j][x+i] >> bit & 1) << (7-i) for i in range(8))
                 for bit in range(2) for j in range(y, y+8))
    return tiles.setdefault(data, len(tiles))


def assets(tmp):
    panel()
    table = bytearray(tile(x, y) for y in range(0, 240, 8) for x in range(0, 256, 8))
    # Sunset, status strip, keys and footer use separate background palettes.
    table.extend(bytes([0]*16 + [0x50]*8 + [0x55]*8 + [0xaa]*16 + [0xfa]*8 + [0xff]*8))
    (tmp/'screen').write_bytes(table)
    rows = []
    for word in ['SQUARE', 'REED  ', 'PIN   ', 'PLUCK ', 'READY ', 'REC   ', 'PLAY  ']:
        box(0, 0, 48, 8, 0)
        label(2, 0, word, spacing=8)
        rows.extend(tile(i*8, 0) for i in range(6))
    for color in [1, 2, 3, 0]:
        box(0, 0, 8, 8, 0)
        box(0, 1, 7, 5, color)
        rows.append(tile(0, 0))
    (tmp/'labels').write_bytes(bytes(rows))
    (tmp/'tiles').write_bytes(b''.join(tiles))
    periods = [0] + [round(1789773/(16*440*2**((n-69)/12)))-1
                     for n in (60, 62, 64, 67, 69, 72)]
    (tmp/'pitch').write_bytes(bytes(p & 255 for p in periods) +
                              bytes(p >> 8 for p in periods))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        assets(tmp)
        obj = str(tmp/'pulse.o')
        subprocess.run(['ca65', '--bin-include-dir', folder, 'main.s', '-o', obj],
                       cwd=HERE, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', obj, '-o', 'PulseBay.nes'],
                       cwd=HERE, check=True)
