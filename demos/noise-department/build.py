"""Build Noise Department with Python and cc65. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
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


# The compact lettering and tile encoder are adapted from Pulse Bay.
def panel():
    label(18, 18, 'NOISE', 3, 3)
    label(18, 44, 'DEPARTMENT', 2, 2)
    # Twin electrodes and a bubbling glass retort.
    for x in (158, 235):
        box(x, 31, 5, 26, 1)
        for y in range(32, 54, 5):
            box(x-3, y, 11, 2, 2)
        box(x-2, 24, 9, 7, 3)
    for y in range(24, 58):
        w = min(22, 7+max(0, y-36))
        box(199-w, y, 2*w, 1, 3)
        box(201-w, y, 2*w-4, 1, 2 if y >= 44 else 0)
    box(189, 22, 20, 3, 3)
    box(176, 56, 46, 3, 3)
    for x, y in [(198, 13), (202, 18), (196, 33), (202, 41), (190, 50), (206, 46)]:
        box(x, y, 3, 3, 3)
    for y in (64, 200):
        box(16, y, 224, 2, 1)
        for x in range(16, 240, 8):
            box(x, y, 4, 2, 2)
    for i, name in enumerate(['EFFECT', 'PITCH', 'DECAY', 'SWEEP', 'REPEAT', 'MUTATE']):
        label(32, 80+16*i, name)
    label(32, 184, 'LEVEL', 2)
    label(18, 212, 'A FIRE    B BURST    START AUTO', 3)


tiles = {}


def tile(x, y):
    data = bytes(sum((pixels[j][x+i] >> bit & 1) << (7-i) for i in range(8))
                 for bit in range(2) for j in range(y, y+8))
    return tiles.setdefault(data, len(tiles))


def assets(tmp):
    panel()
    table = bytes(tile(x, y) for y in range(0, 240, 8) for x in range(0, 256, 8))
    (tmp/'screen').write_bytes(table + bytes([0]*16+[0x55]*8+[0xaa]*16+
                                              [0xfa]*8+[0x5f]*8+[0x55]*8))
    labels = []
    for name in ['LASER', 'BLAST', 'JUMP', 'POWER UP', 'ENGINE', 'STEPS',
                 'THUNDER', 'BUBBLES', 'ROBOT']:
        box(0, 0, 80, 8, 0)
        label(1, 0, name, 2, spacing=8)
        labels.extend(tile(i*8, 0) for i in range(10))
    for color in [0, 1, 2, 3]:
        box(0, 0, 8, 8, 0)
        box(0, 1, 6, 6, color)
        labels.append(tile(0, 0))
    for letter in 'FLOW':
        box(0, 0, 8, 8, 0)
        label(1, 0, letter)
        labels.extend([0, tile(0, 0)])
    (tmp/'labels').write_bytes(bytes(labels))
    (tmp/'tiles').write_bytes(b''.join(tiles))


def patches(tmp):
    # Each page holds 32 frames of pitch, pulse level, noise level and duty.
    # Generate the contours offline so playback is fixed-cost on the NES.
    data = bytearray()
    for effect in range(9):
        frames = []
        for t in range(32):
            fade = 15-t//2
            pop = max(0, 15-3*(t % 8))
            pitch, pulse, hiss, duty = [
                (94-2*t, fade, max(0, 9-3*t), 0x30),
                (53-t//2, fade//3, fade, 0xb0),
                (55+t, fade, 0, 0x70),
                (58+5*(t//4), fade, 0, 0xb0),
                (40+t//2+t%3, fade, fade//2, 0x70),
                (53-t%16, pop//2 if t%16 < 5 else 0,
                 pop if t%16 < 5 else 0, 0x30),
                (42-t//4, 0, max(fade//2, fade-3*(t%5)), 0x30),
                (62+4*(t%8)+t//4, pop, 0, 0xb0),
                (51+(t//3*17)%29, fade if t%3 != 2 else 0, 2, 0x30+64*(t//3%3))
            ][effect]
            frames.append((pitch, pulse, hiss, duty))
        for column in zip(*frames):
            data.extend(column)
        data.extend(bytes(128))
    (tmp/'patches').write_bytes(data)
    periods = [round(1789773/(16*440*2**((n-69)/12)))-1 for n in range(128)]
    (tmp/'periods').write_bytes(bytes(p & 255 for p in periods) +
                                bytes(min(7, p >> 8) for p in periods))
    (tmp/'bend').write_bytes(bytes(((i-8)*t//16) & 255
                                   for i in range(16) for t in range(16)))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        assets(tmp)
        patches(tmp)
        obj = str(tmp/'noise.o')
        subprocess.run(['ca65', '--bin-include-dir', folder, 'main.s', '-o', obj],
                       cwd=HERE, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', obj, '-o', 'NoiseDepartment.nes'],
                       cwd=HERE, check=True)
