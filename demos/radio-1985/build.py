"""Build Radio 1985 with Python and cc65. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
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


FONT.update(dict(zip('056789', ('69bd996', 'f88e11e', '688e996',
                                'f112244', '6996996', '6997116'))))
STATIONS = ['NIGHT DRIVE', 'BEACON', 'DUB HARBOR', 'DATA ERROR', 'FAR ORBIT', 'DAWN']
tiles = {}


def panel():
    rng = random.Random(1985)
    for _ in range(32):
        box(rng.randrange(12, 244), rng.randrange(8, 60), 1, 1, 1)
    # Moon, broadcast tower and skyline.
    for y in range(-14, 15):
        r = int((196-y*y)**0.5)
        box(173-r, 36+y, 2*r+1, 1, 3)
    for y in range(53):
        for side in (-1, 1):
            box(211+side*(y//5), 19+y, 2, 1, 2)
            if y % 10 == 0:
                box(211-y//5, 19+y, 2+y//5*2, 1, 2)
    for r in (8, 14, 20):
        for y in range(-r//2, r//2+1):
            for side in (-1, 1):
                box(211+side*round((r*r-y*y)**0.5), 19+y, 2, 1, 3)
    for x in range(8, 248, 8):
        h = rng.choice([8, 12, 16, 20])
        box(x, 80-h, 8, h, 1)
        for i in range(h//4-1):
            box(x+2, 82-h+i*4, 2, 1, rng.choice([0, 2, 3]))
    label(16, 14, 'RADIO', 3, 4)
    label(16, 48, '1985', 2, 2)
    label(76, 54, 'SHORTWAVE', 3)
    box(8, 79, 240, 1, 2)
    for x in range(32, 224, 4):
        box(x, 106 if x % 16 else 100, 1, 6 if x % 16 else 12, 1)
    for i in range(6):
        label(46+32*i, 89, str(i+1), 3)
        box(48+32*i, 99, 2, 13, 2)
    box(32, 127, 192, 1, 1)
    label(32, 160, 'DIAL', 2)
    label(128, 160, 'SIGNAL', 2)
    box(32, 182, 192, 1, 1)
    label(32, 196, 'L R  TUNE', 3)
    label(128, 196, 'UP DOWN  SEEK', 3)
    label(32, 212, 'A  HOLD', 2)
    label(128, 212, 'B  SQUELCH', 2)


def tile(x, y):
    data = bytes(sum((pixels[j][x+i] >> bit & 1) << (7-i) for i in range(8))
                 for bit in range(2) for j in range(y, y+8))
    return tiles.setdefault(data, len(tiles))


def assets(tmp):
    panel()
    table = bytearray(tile(x, y) for y in range(0, 240, 8) for x in range(0, 256, 8))
    table.extend(bytes([0]*16 + [0x50]*8 + [0x55]*8 + [0xaa]*16 + [0xff]*16))
    (tmp/'screen').write_bytes(table)
    rows = []
    for word in STATIONS + ['STATIC', 'MUTED']:
        box(0, 0, 96, 8, 0)
        label(2, 0, word, spacing=8)
        rows.extend(tile(i*8, 0) for i in range(12))
    for word in ['    ', 'HOLD', 'SQ  ', '0123456789']:
        box(0, 0, 80, 8, 0)
        label(2, 0, word, 2, spacing=8)
        rows.extend(tile(i*8, 0) for i in range(len(word)))
    for i in range(8):
        box(0, 0, 8, 8, 0)
        box(i, 0, 1, 8, 3)
        rows.append(tile(0, 0))
    for color in (1, 3):
        box(0, 0, 8, 8, 0)
        box(0, 0, 6, 7, color)
        rows.append(tile(0, 0))
    for level in range(9):
        box(0, 0, 8, 8, 0)
        box(0, 8-level, 6, level, 2 if level < 7 else 3)
        rows.append(tile(0, 0))
    (tmp/'labels').write_bytes(bytes(rows))
    (tmp/'tiles').write_bytes(b''.join(tiles))


def broadcast(tmp):
    # Two pulse lines, triangle (an octave below the pulse timer), noise.
    # One 256-byte page per station keeps tuning independent of song time.
    rng = random.Random(85)
    score = bytearray()
    morse = '000'.join('0'.join('111' if c == '-' else '1' for c in letter)
                       for letter in ['.-.', '.-', '-.-.', '-.-']).ljust(64, '0')
    for page in range(24):
        variant, station = divmod(page, 6)
        for t in range(64):
            bar, i = divmod(t, 16)
            if station == 0:
                root = [62, 58, 65, 60][bar]
                lead = [12, 0, 7, 15, 0, 19, 0, 10, 12, 0, 22, 0, 19, 15, 0, 7][i]
                notes = (root+lead if lead else 0, root+[3, 7, 10, 7][i//4],
                         root if i % 4 < 3 else 0, [12, 0, 3, 0, 8, 0, 3, 3][i % 8])
            elif station == 1:
                notes = (79 if morse[t] == '1' else 0, 0, 0, 0)
            elif station == 2:
                root = [55, 55, 60, 62][bar]
                notes = (root+15 if i in (2, 6, 14) else 0,
                         root+19 if i in (2, 5, 6, 9, 14) else 0,
                         root+[0, 7, 0, 10][i//4] if i not in (3, 6, 7, 12) else 0,
                         9 if i == 8 else 3 if i % 2 else 0)
            elif station == 3:
                notes = (rng.choice([0, 60, 72, 84, 87]), rng.randrange(52, 77),
                         51 if i % 3 else 0, rng.randrange(1, 16))
            elif station == 4:
                sweep = abs(16-t % 32)
                notes = (65+sweep, 84-sweep, 50+bar, 0)
            else:
                root = [60, 64, 57, 55][bar]
                notes = (root+[12, 16, 19, 23, 26, 23, 19, 16][i//2],
                         root+[7, 12][i//8], root, 0)
            # Four arrangements share bar boundaries and the same harmony.
            lead, reply, bass, drum = notes
            if station == 0:
                if variant & 1 and i % 4 == 1:
                    lead = root + rng.choice([7, 10, 15, 19])
                if variant & 2:
                    reply = root + [10, 7, 3, 7][i//4]
                    if i >= 13:
                        drum = [4, 7, 5][i-13]
            elif station == 2 and variant:
                if i == 10:
                    lead = root + [0, 12, 15, 19][variant]
                if variant == 2 and i in (3, 7, 11):
                    reply = root + 24
                if variant == 3 and i in (6, 7, 15):
                    bass = root + 7
            elif station == 4:
                lead += [0, 7, -5, 3][variant]
                reply -= [0, 5, 0, 7][variant]
            elif station == 5:
                if variant & 1:
                    lead = root + [19, 23, 26, 28, 23, 19, 16, 12][i//2]
                if variant & 2 and i % 4 == 3:
                    reply += 12
            assert not lead or 60 <= lead <= 93
            score.extend((lead, reply, bass, drum))
    (tmp/'score').write_bytes(score)
    periods = [0]*48 + [round(1789773/(16*440*2**((n-69)/12)))-1 for n in range(48, 96)]
    (tmp/'pitch').write_bytes(bytes(p & 255 for p in periods) +
                              bytes(p >> 8 for p in periods))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        assets(tmp)
        broadcast(tmp)
        obj = str(tmp/'radio.o')
        subprocess.run(['ca65', '--bin-include-dir', folder, 'main.s', '-o', obj],
                       cwd=HERE, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', obj, '-o', 'Radio1985.nes'],
                       cwd=HERE, check=True)
