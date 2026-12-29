"""Build the RackNES launcher with cc65. SPDX-License-Identifier: GPL-3.0-or-later"""
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
# Five-bit rows, indexed by ASCII so the host can supply cartridge names.
FONT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+-/', (
    '0e11111f111111','1e11111e11111e','0f10101010100f','1e11111111111e',
    '1f10101e10101f','1f10101e101010','0f10101711110f','1111111f111111',
    '0e04040404040e','0702020212120c','11121418141211','1010101010101f',
    '111b1515111111','11191513111111','0e11111111110e','1e11111e101010',
    '0e11111115120d','1e11111e141211','0f10100e01011e','1f040404040404',
    '1111111111110e','11111111110a04','1111111515150a','11110a040a1111',
    '11110a04040404','1f01020408101f','0e11131519110e','040c040404040e',
    '0e11010204081f','1e01010e01011e','02060a121f0202','1f10101e01011e',
    '0e10101e11110e','1f010204080808','0e11110e11110e','0e11110f01010e',
    '0004041f040400','0000001f000000','01010204081010')))


def assets(folder):
    tiles = [bytes(16) for _ in range(96)]
    screen = bytearray(1024)

    def put(x, y, rows, color):
        bits = bytes(rows)
        tile = b''.join(bits if color & bit else bytes(8) for bit in (1, 2))
        if tile not in tiles:
            tiles.append(tile)
        screen[y*32+x] = tiles.index(tile)

    def text(y, label):
        start = y*32 + (32-len(label))//2
        screen[start:start+len(label)] = label.encode()

    for char, data in FONT.items():
        bits = bytes(v << 2 for v in bytes.fromhex(data)) + b'\0'
        tiles[ord(char)] = bits*2
    # Double-height logotype with a contrasting NES suffix.
    for i, char in enumerate('RACKNES'):
        rows = [sum(3 << (12-2*j) for j in range(5) if v & (16 >> j))
                for v in bytes.fromhex(FONT[char])+b'\0' for _ in range(2)]
        for y in (0, 1):
            for x in (0, 1):
                put(9+2*i+x, 2+y, [(v >> (8-8*x)) & 255 for v in rows[8*y:8*y+8]],
                    3 if i < 4 else 2)
    text(5, 'ARHYTHMETIC UNITS')
    text(24, 'UP / DOWN     A / START')
    text(26, '   MOVE         PLAY   ')
    text(28, 'DROP A ROM TO LOAD')
    for x in range(3, 29):
        for y in (7, 22):
            put(x, y, [0, 0, 0, 255, 0, 0, 0, 0], 1)
    for x in (3, 4, 5, 6, 25, 26, 27, 28):
        put(x, 3, [0, 0, 0, 255, 0, 0, 0, 0] if x not in (4, 26) else
            [60, 36, 36, 231, 0, 0, 0, 0], 2)
    for x, y in [(3, 10), (27, 12), (5, 20), (28, 18), (6, 5), (25, 6)]:
        put(x, y, [0, 0, 16, 56, 16, 0, 0, 0], 1)
    put(4, 14, [128, 224, 248, 254, 248, 224, 128, 0], 2)
    put(27, 14, [2, 14, 62, 254, 62, 14, 2, 0], 2)
    screen[960:] = bytes([0]*16 + [0x55]*8 + [0xa5]*8 + [0x55]*16 +
                         [0xff]*8 + [0x55]*8)
    (folder/'tiles').write_bytes(b''.join(tiles))
    (folder/'screen').write_bytes(screen)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        assets(Path(tmp))
        obj = str(Path(tmp)/'launcher.o')
        subprocess.run(['ca65', '--bin-include-dir', tmp, 'main.s', '-o', obj],
                       cwd=HERE, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', obj, '-o', 'Launcher.nes'],
                       cwd=HERE, check=True)
