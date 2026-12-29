"""Build Chaos Cartridge. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
from math import sin, pi, exp
import subprocess
import tempfile
import zlib

HERE = Path(__file__).resolve().parent
# Each hex digit is one row of a four-column glyph.
FONT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ +1234', (
    '699f999', 'e99e99e', '7888887', 'e99999e', 'f88e88f', 'f88e888',
    '788b997', '999f999', 'e44444e', '1111196', '99aca99', '888888f',
    '9ff9999', '9ddbb99', '6999996', 'e99e888', '69999b7', 'e99ea99',
    '788611e', 'f444444', '9999996', '9999966', '9999ff9', '9966699',
    '9996444', 'f11248f', '0000000', '0044e44', '4c4444e', '691248f',
    'e11611e', '99f1111')))
FONT.update(dict(zip("056789-", ("6999996", "f88e11e", "688e996", "f112244",
                                "6996996", "6997116", "000f000"))))


def graphics(tmp):
    tiles = [bytes(16)] * 256

    def tile(index, rows, ink):
        tiles[index] = bytes(rows if ink & 1 else [0]*8) + bytes(rows if ink & 2 else [0]*8)

    for char, rows in FONT.items():
        tile(ord(char), [int(c, 16)*8 for c in rows]+[0], 3)
    tile(1, [128]+[0]*7, 1)
    tile(2, [255]+[0]*7, 2)
    tile(3, [128]*8, 2)
    tile(4, [0, 0, 24, 60, 60, 24, 0, 0], 2)
    tile(5, [0, 24, 60, 126, 126, 60, 24, 0], 3)
    tile(6, [0]+[126]*6+[0], 2)
    tile(7, [0, 0, 0, 24, 24, 0, 0, 0], 1)
    tile(8, [0, 64, 96, 112, 96, 64, 0, 0], 2)
    for i in range(9):
        tile(10+i, [0]+[255 ^ (255 >> i)]*6+[0], 2)

    screen = bytearray(1024)

    def put(x, y, data):
        start = y*32+x
        screen[start:start+len(data)] = data

    for i, char in enumerate("CHAOS LAB"):
        rows = [int(''.join(bit*2 for bit in f'{int(c,16):04b}'), 2)
                for c in FONT[char] for _ in range(2)] + [0, 0]
        for j in range(2):
            index = 96+2*i+j
            tile(index, rows[j*8:j*8+8], 3 if i < 5 else 2)
            put(2+i, 1+j, [index])
    put(19, 2, b'SYSTEM  1-8')
    for y in (5, 22):
        put(2, y, [2]*28)
    for y in range(6, 22):
        put(2, y, [1]*24+[3])
    for i, name in enumerate("XYZW"):
        put(28, 6+i*4, name.encode())
    put(2, 26, b'A HOLD   B SEED   START EDIT')
    put(2, 28, b'SEL AUDIO      L-R SYSTEM')
    for i in range(64):
        screen[960+i] = 0xaa if i < 8 else 0xff if i >= 48 else 0x55 if i%8 >= 6 else 0
    # A reference bifurcation plot. The live marker uses the cartridge's
    # fixed-point map, so short cycles can differ from this reference.
    diagram = [bytearray(8) for _ in range(384)]
    for x in range(192):
        v = .314
        for i in range(260):
            v *= (2+2*x/191)*(1-v)
            if i >= 180:
                y = int((1-v)*127)
                diagram[y//8*24+x//8][y%8] |= 128 >> (x%8)
    plot = bytearray()
    for rows in diagram:
        data = bytes(rows)+bytes(8)
        if data not in tiles:
            tiles[tiles.index(bytes(16), 115)] = data
        plot.append(tiles.index(data) or 1)
    assert max(plot) < 224
    # Four independent phosphor dots per background tile.
    for mask in range(16):
        tile(224+mask, [0, (0x60 if mask & 1 else 0) | (6 if mask & 2 else 0),
                        0, 0, 0, (0x60 if mask & 4 else 0) | (6 if mask & 8 else 0),
                        0, 0], 1)
    (tmp/'plot').write_bytes(plot)
    (tmp/'screen').write_bytes(screen)
    (tmp/'tiles').write_bytes(b''.join(tiles))


def tables(tmp):
    scales = ((0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), (0, 2, 4, 5, 7, 9, 11),
              (0, 2, 3, 5, 7, 8, 10), (0, 2, 4, 7, 9), (0, 3, 5, 7, 10),
              (0, 2, 3, 5, 7, 9, 10), (0, 2, 4, 6, 8, 10), (0, 2, 3, 7, 8))
    notes = []
    for scale in scales:
        for x in range(32):
            octave, degree = divmod(x*3*len(scale)//32, len(scale))
            notes.append(48+12*octave+scale[degree])
    (tmp/'notes').write_bytes(bytes(notes))
    periods = [round(1789773/(16*440*2**((n-69)/12)))-1 for n in range(36, 100)]
    periods += [round(1500*2**(-x/49)) for x in range(256)]
    (tmp/'periods').write_bytes(bytes(p & 255 for p in periods)+bytes(p >> 8 for p in periods))
    (tmp/'sine').write_bytes(bytes(round(100*sin(x*pi/128)) & 255 for x in range(256)))
    # Integrate a falling-frequency oscillator and track it with a DPCM DAC.
    dac = 64
    sample = bytearray(321)
    for i in range(len(sample)*8):
        t = i/16884
        target = 64+29*exp(-23*t)*sin(2*pi*(51*t+3*(1-exp(-59*t))))
        if dac < target:
            sample[i//8] |= 1 << (i%8)
            dac += 2
        else:
            dac -= 2
    (tmp/'kick').write_bytes(sample)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        graphics(tmp)
        tables(tmp)
        rom = HERE/'ChaosCartridge.nes'
        subprocess.run(['ca65', '--bin-include-dir', folder, 'main.s', '-o', tmp/'lab.o'],
                       cwd=HERE, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', tmp/'lab.o', '-o', rom],
                       cwd=HERE, check=True)
        print(f'PRG + CHR CRC-32 {zlib.crc32(rom.read_bytes()[16:]):08X}')
