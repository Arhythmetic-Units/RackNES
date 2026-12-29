"""Build Raster Dreams with NumPy and cc65. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
import subprocess
import tempfile
import zlib

import numpy as np

HERE = Path(__file__).resolve().parent
TAU = 2 * np.pi
# Tile centers on a 64 by 60 torus. Keep all 5x5 creatures clear of seams.
SITES = [(39, 25), (49, 9), (18, 12), (6, 26),
         (23, 38), (10, 52), (39, 51), (57, 37)]


def creature(i, t):
    """Each drifting shrine has its own silhouette and a slowly opening eye."""
    y, x = np.mgrid[-20:20, -20:20]
    a = np.arctan2(y, x)
    r = np.hypot(x, y)
    w = TAU*t/32
    if i == 0:  # Moth
        shell = np.hypot(x, 1.55*y) < 14 + 5*np.cos(a*4+.18*np.sin(w))
        ribs = (np.hypot(abs(x)-10, y)*1.4 + np.sin(w)*2) % 6 < 1.4
    elif i == 1:  # Nautilus
        shell = r < 16 + 2*np.sin(7*a+w)
        ribs = (r + 3*a/np.pi - w*6/TAU) % 6 < 2
    elif i == 2:  # Jellyfish
        shell = ((np.hypot(x, y+2)<16) & (y<3)) | ((abs(x)<14) & (y>=3)
                 & ((x+np.sin(y/4+w)*2) % 6 < 2) & (y<16+3*np.cos(x)))
        ribs = (x*x + (y+2)**2) % 47 < 13
    elif i == 3:  # Cathedral
        shell = (abs(x)<15) & (abs(y)<12+6*np.cos(x*.9+w))
        ribs = (abs(x) % 5 == 0) | (abs(y) % 7 == 0)
    elif i == 4:  # Orbital
        shell = (r<11) | (abs(np.hypot(x, 2*y+x*np.sin(w))-17)<1)
        ribs = (r % 5 < 1.5)
    elif i == 5:  # Flower
        shell = r < 14+5*np.sin(a*8+w)
        ribs = np.cos(a*8+w) > .5
    elif i == 6:  # Obelisk
        shell = abs(x)*1.2 + abs(y) < 17 + np.cos(w)*2
        ribs = (abs(x)*1.2 + abs(y)) % 5 < 2
    else:  # Eclipse
        shell = (r<18) & ((np.hypot(x-6*np.sin(w), y-8)>12) | (r<8))
        ribs = (r+np.sin(w)*2) % 4 < 1
    edge = shell & ~(np.roll(shell, 1, 0) & np.roll(shell, 1, 1))
    eye = (x/7)**2 + (y/(3.3+1.7*np.cos(w)))**2 < 1
    pupil = (x-round(2*np.sin(w)))**2 + y*y < 5
    return np.select([pupil, eye, edge, shell & ribs, shell], [0, 3, 2, 2, 1])


def landscape(tmp):
    rng = np.random.default_rng(1985)
    y, x = np.mgrid[0:60, 0:64]
    field = (np.sin(TAU*x/32 + np.cos(TAU*y/20)) + np.cos(TAU*y/30)
             + .5*np.sin(TAU*(x/16+y/20)))
    # Related patches of luminous plankton, with open black water between.
    tiles = rng.integers(0, 16, field.shape)
    # Marching squares gives the currents continuous contours across tiles
    # and both wrap seams. Leave islands of open water between the bands.
    for level in (-1.35, -.32, .58, 1.52):
        inside = (field > level).astype(int)
        code = (inside + 2*np.roll(inside, -1, 1) + 4*np.roll(inside, -1, 0)
                + 8*np.roll(inside, (-1, -1), (0, 1)))
        border = (code != 0) & (code != 15)
        tiles[border] = 16 + code[border]
    tiles[(field > 1.6) & (tiles < 16)] += 24
    for i, (u, v) in enumerate(SITES):
        tiles[v-2:v+3, u-2:u+3] = 40 + 25*i + np.arange(25).reshape(5, 5)
    maps = bytearray()
    for top in (0, 30):
        for left in (0, 32):
            maps.extend(tiles[top:top+30, left:left+32].astype('u1').tobytes())
            for j in range(8):
                for k in range(8):
                    maps.append(((j//3 + k//3 + top//30 + left//32) % 4)*85)
    (tmp/'maps').write_bytes(maps)
    (tmp/'sites').write_bytes(bytes([4*x+2 for x, y in SITES] +
                                    [round((8*y+4)*256/480) for x, y in SITES]))
    base = np.zeros((256, 8, 8), dtype='u1')
    for i in range(16):
        base[i, rng.integers(8), rng.integers(8)] = i % 3 + 1
    y, x = np.mgrid[-3:5, -3:5]
    base[248] = 3 * (abs(x)+abs(y) <= 1)
    base[249] = 3 * (abs(x)+abs(y) == 3)
    base[250] = np.where((abs(x)+abs(y) < 4), 3, 0)
    base[251] = 2 * ((x == 0) | (y == 0))
    base[252] = 3 * (x*x+y*y <= 1)
    base[253, 3, 3] = 2
    base[254] = 3 * (abs(x)+abs(y) == 2)
    base[255] = 1 * (abs(x)+abs(y) == 1)
    frames = []
    u, v = (x+3.5)/8, (y+3.5)/8
    for t in range(32):
        bank = base.copy()
        for i in range(1, 16):
            nw, ne, sw, se = [(i >> k) & 1 for k in range(4)]
            f = ((nw*(1-u)+ne*u)*(1-v) + (sw*(1-u)+se*u)*v)
            ripple = .08*np.sin(TAU*(t/32+u+v))
            bank[16+i] = np.select([abs(f-.5)<.08, abs(f-.23-ripple)<.06],
                                   [2, 1])
        for i in range(8):
            path = y - 2*np.sin(x/4 + TAU*(i/8 + t/32))
            bank[32+i] = (abs(path)<.7) & ((x+i) % 3 != 0)
        for i in range(8):
            art = creature(i, (t+3*i) % 32)
            bank[40+25*i:65+25*i] = art.reshape(5, 8, 5, 8).transpose(0, 2, 1, 3).reshape(25, 8, 8)
        frames.append(np.packbits(np.concatenate((bank & 1, bank >> 1), axis=1), axis=-1))
    (tmp/'graphics').write_bytes(np.array(frames).tobytes())


# Entries follow SITES order. Each row is one creature's six entrances in
# a 16-second cycle. Each column of the arrangement has three available
# parts, so seven nonempty combinations fit in the cartridge per second.
PARTS = (
    (50, 57, 52, 50, 53, 57),  # Moth: bowed fifths
    (69, 64, 62, 67, 65, 64),  # Nautilus: falling glass
    (74, 76, 81, 79, 76, 74),  # Jellyfish: droplets
    (38, 36, 33, 38, 34, 36),  # Cathedral: low organ
    (57, 60, 62, 64, 60, 57),  # Orbital: two beating oscillators
    (65, 69, 67, 64, 62, 65),  # Flower: reversed chimes
    (45, 43, 41, 45, 48, 43),  # Obelisk: plucked bass
    (62, 67, 69, 72, 69, 67),  # Eclipse: distant answering voice
)


def instrument(i, note, t):
    """Independent envelopes leave room for the pulse-channel compass."""
    x = 440 * 2**((note-69)/12) * TAU*t
    sin = np.sin
    arc = sin(np.pi*t/t[-1])
    if i == 0:
        return arc * (3.4*sin(x) + 1.4*sin(1.5*x))
    if i == 1:
        return 5*arc**.5 * np.exp(-2*t) * (sin(x) + .43*sin(2.71*x))
    if i == 2:
        drops = np.exp(-((t-.28)/.1)**2) + .48*np.exp(-((t-.64)/.14)**2)
        return 2.7*drops*sin(x + .6*sin(17*t))
    if i == 3:
        return arc**.65 * (3.9*sin(x) + 1.2*sin(2*x))
    if i == 4:
        return 2.4*arc*(sin(x) + sin(x + 5*t))
    if i == 5:
        return 3.2*arc**.5 * t * (sin(x) + .6*sin(2.005*x))
    if i == 6:
        return 6.5*arc**.4 * np.exp(-2.8*t) * (sin(x) + .3*sin(3*x))
    return 3*arc**2 * sin(x + 1.3*sin(11*t))


def score(tmp, seconds):
    """Index by the score position and the actual set of awakened creatures."""
    lookup = bytearray()
    samples = bytearray()
    visits = [0]*8
    for bar in range(16):
        voices = [(bar*3+j) % 8 for j in range(3)]
        layers = []
        for i in voices:
            layers.append(instrument(i, PARTS[i][visits[i]], seconds))
            visits[i] += 1
        for awake in range(256):
            mix = sum(1 << j for j, i in enumerate(voices) if awake & (1 << i))
            lookup.append(7*bar + mix - 1 if mix else 255)
        for mix in range(1, 8):
            wave = sum(layer for j, layer in enumerate(layers) if mix & (1 << j))
            # Error feedback retains low-level partials below one DAC step.
            level, error, bits = 12, 0., []
            for sample in np.clip(wave, -10, 10):
                error += 12 + sample - level
                up = level < 12 + sample + .65*error
                bits.append(up)
                level += 2 if up else -2
                assert 0 <= level <= 127
            assert level == 12
            samples.extend(np.packbits(bits, bitorder='little').tobytes())
            samples.extend(bytes(15))
    assert visits == [len(part) for part in PARTS]
    (tmp/'mixes').write_bytes(lookup)
    return samples.ljust(60*8192, b'\0')


def build(tmp, sonar=False):
    landscape(tmp)
    wave = np.sin(np.arange(256)*TAU/256)
    radii = np.arange(1, 33)[:, None] * 3
    (tmp/'orbits').write_bytes(np.rint(radii*wave).astype('i1').tobytes())
    (tmp/'sine').write_bytes(np.rint(127.5+127.5*wave).astype('u1').tobytes())
    # Two soft, inharmonic swells. Each starts and ends at the same DAC level.
    samples = bytearray()
    n = np.arange(4081*8)
    seconds = n * 54 / 1789773
    for root in (73.42, 110):
        angle = TAU*root*seconds
        swell = np.sin(np.pi*n/len(n))**2
        tone = 4*np.sin(angle) + 2*np.sin(angle*1.502) + np.sin(angle*2.011)
        level, bits = 12, []
        for sample in 12 + swell*tone:
            bits.append(level < sample)
            level += 2 if bits[-1] else -2
        samples.extend(np.packbits(bits, bitorder='little').tobytes())
        samples.extend(bytes(15))
    (tmp/'swells').write_bytes(samples)
    obj = tmp/'raster.o'
    output = HERE/('RasterDreamsSonar.nes' if sonar else 'RasterDreams.nes')
    prefix = b'' if sonar else score(tmp, seconds)
    options = ['-D', 'SONAR'] if sonar else []
    cfg = 'sonar.cfg' if sonar else 'cartridge.cfg'
    for command in (['ca65', *options, '--bin-include-dir', tmp, 'main.s', '-o', obj],
                    ['ld65', '-C', cfg, obj, '-o', tmp/'rom']):
        subprocess.run(command, cwd=HERE, check=True)
    # The first 60 physical banks all play through the same $c000 window.
    data = (tmp/'rom').read_bytes()
    rom = data[:16] + prefix + data[16:]
    assert len(rom) == 16 + 16384*rom[4] + 8192*rom[5]
    output.write_bytes(rom)
    print(f'{output.name} PRG + CHR CRC-32 {zlib.crc32(rom[16:]):08X}')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        build(Path(folder), sonar=True)
        build(Path(folder))
