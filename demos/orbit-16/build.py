#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
"""Generate Orbit 16 graphics and tuning tables, then assemble an NROM-128."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent

# Five by seven lettering, one hex pair per row.
font = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', """
0e11111f111111 1e11111e11111e 0f10101010100f 1e11111111111e
1f10101e10101f 1f10101e101010 0f10101311110f 1111111f111111
0e04040404040e 0702020212120c 11121418141211 1010101010101f
111b1515111111 11191513111111 0e11111111110e 1e11111e101010
0e11111115120d 1e11111e141211 0f10100e01011e 1f040404040404
1111111111110e 11111111110a04 1111111515150a 11110a040a1111
11110a04040404 1f01020408101f 0e11131519110e 040c040404040e
0e11010204081f 1e01010601111e 02060a121f0202 1f10101e01011e
0e10101e11110e 1f010204080808 0e11110e11110e 0e11110f01010e
""".split()))
font[' '] = '00' * 7
font['/'] = '01010204081010'


def graphics():
    tiles = [bytes(16)]
    screen = bytearray(1024)

    def tile(rows, ink):
        data = bytes(row if ink & bit else 0 for bit in (1, 2) for row in rows)
        tiles.append(data)
        return len(tiles) - 1

    # Reserve fixed IDs for the sequencer and cursor.
    for color in (1, 2, 3):
        tile([0, 126, 126, 126, 126, 126, 126, 0], color)
    tile([0, 24, 60, 126, 255, 255, 0, 0], 3)
    tile([0, 96, 112, 120, 124, 126, 127, 127], 3)
    tile([0, 0, 0, 24, 24, 0, 0, 0], 1)
    tile([24, 24, 24, 24, 24, 24, 24, 24], 3)
    tile([0, 0, 0, 255, 0, 0, 0, 0], 1)

    tile([127, 127, 126, 124, 120, 112, 96, 0], 3)

    def glyph(c):
        return [v << 2 for v in bytes.fromhex(font[c])] + [0]

    # Upper halves use ASCII, lower halves use ASCII + 64.
    tiles.extend([bytes(16)] * (32 - len(tiles)))
    for half in range(2):
        for n in range(32, 96):
            rows = glyph(chr(n) if chr(n) in font else ' ')
            bold = [r | (r >> 1) for r in rows for _ in range(2)]
            tile(bold[8*half:8*half+8], 2)

    def unique(rows, ink):
        index = tile(rows, ink)
        first = tiles.index(tiles[index])
        if first != index:
            tiles.pop()
        return first

    def put(x, y, text, color):
        for i, c in enumerate(text):
            rows = glyph(c)
            if color == 3:
                rows = [r | (r >> 1) for r in rows for _ in range(2)]
                screen[32*(y+1)+x+i] = unique(rows[8:], color)
            screen[32*y+x+i] = unique(rows[:8], color)

    for i, c in enumerate('ORBIT 16'):
        rows = [sum(3 << (2*b) for b in range(8) if row & (1 << b))
                for row in glyph(c) for _ in range(2)]
        for j in range(4):
            part = rows[8*(j//2):8*(j//2+1)]
            screen[32*(2+j//2)+8+2*i+j%2] = unique(
                [(r >> (8 if j%2 == 0 else 0)) & 255 for r in part],
                2 if i < 5 else 3)
    for y in (7, 17):
        screen[32*y+3:32*y+29] = bytes([8])*26
    for i, label in enumerate(('TEMPO', 'SCALE', 'PULSE', 'DENSITY')):
        put(6, 18+2*i, label, 3)
    put(4, 27, 'A NEW   B LOCK   SEL KIT', 2)
    assert len(tiles) <= 256
    return screen, b''.join(tiles).ljust(8192, b'\0')


def build():
    screen, tiles = graphics()
    assert len(tiles) == 8192 and len(screen) == 1024
    # Pulse periods for MIDI C3 to B6. Triangle sounds an octave lower.
    periods = [round(1789773 / (16*440*2**((m-69)/12))) - 1 for m in range(48, 96)]
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        (tmp/'screen').write_bytes(screen)
        (tmp/'tiles').write_bytes(tiles)
        (tmp/'periods').write_bytes(bytes(p >> shift & 255
                                         for shift in (0, 8) for p in periods))
        subprocess.run(['ca65', '--bin-include-dir', folder, 'main.s',
                        '-o', tmp/'main.o'], cwd=ROOT, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', tmp/'main.o',
                        '-o', 'Orbit16.nes'], cwd=ROOT, check=True)


if __name__ == '__main__':
    build()
