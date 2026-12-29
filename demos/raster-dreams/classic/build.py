"""Build Raster Dreams with NumPy and cc65. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
import subprocess
import tempfile
import zlib

import numpy as np

HERE = Path(__file__).resolve().parent
TAU = 2 * np.pi


def scenes():
    """Eight looping phases per scene. Keep each animation on one nametable."""
    t, y, x = np.mgrid[0:8, -120:120, -128:128]
    rng = np.random.default_rng(1985)
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    p = t / 8
    stars = rng.random((240, 256)) < .006
    # Event Horizon. Receding octagonal ribs and spiral spokes.
    radius = np.maximum(abs(x), abs(y)) + .414 * np.minimum(abs(x), abs(y))
    z = np.log2(radius + 1) * 1.7 - p
    spoke = (a * 6 / np.pi + z) % 1
    yield np.select([radius < 10, z % 1 < .055, spoke < .055, z % 1 < .17,
                     (spoke < .5) & (z % 1 < .55)], [0, 3, 2, 2, 1])
    # Liquid Crystal. Intersecting waves with contour highlights.
    wave = (np.sin(x / 23) + np.sin(y / 19) + np.sin(r / 15) + np.cos((x + y) / 32))
    yield np.choose(np.floor(2*wave + t).astype(int) % 8, [0, 1, 2, 3, 2, 1, 1, 0])
    # Neon Grid. Striped sun, mountain silhouettes and moving ground plane.
    mountain = 6 + 12*np.sin(x/17) + 6*np.cos(x/6) + abs(x % 11 - 5)
    sun = (x*x + (y+36)**2 < 55**2) & ((y < -48) | (y % 9 > 2))
    h = np.maximum(y-18, 1)
    grid = ((x * 3 / (h+9) + .5) % 1 < 1.8/(h+9)) | ((155/(h+9)+p) % 1 < .09)
    yield np.select([y >= 19, y > mountain, sun, stars, y > -25],
                    [np.where(y < 23, 2, grid*2), 0, np.where(y < -42, 3, 2), 3, 0])
    # Phase Garden. Three lobed traces over a field of fine orbital paths.
    rose = r - 24*np.sin(a*6 + TAU*p)
    yield np.select([abs(rose-65)<2, abs(rose-51)<2, abs(rose-37)<2,
                     (r % 24 < 1) | stars], [3, 2, 1, 1])
    # Data Rain. Distinct glyphs on staggered columns.
    glyph = rng.integers(0, 2, (32, 8, 8))
    col = (x + 128)//8
    row = (y + 120)//8
    trail = (row - col*13 - t * (1 + col % 2)) % 8
    ink = glyph[(col*3+row-t) % 32, y % 8, x % 8] * (x % 8 < 5) * (y % 8 < 6)
    yield ink * np.choose(trail, [3, 0, 0, 0, 0, 1, 1, 2])
    # Vector Space. A rotating cube projected onto two oblique axes.
    cube = stars.astype(int) * np.ones_like(x)
    for i in range(4):
        angle = np.pi/2 * (i+p)
        u, v = 81*np.cos(angle), 35*np.sin(angle)
        dx, dy = -81*np.sin(angle)-u, 35*np.cos(angle)-v
        cube[(abs(x-u)<1.4) & (abs(y-v)<53)] = 2
        for offset, color in [(-52, 3), (52, 1)]:
            f = np.clip(((x-u)*dx+(y-v-offset)*dy)/(dx*dx+dy*dy), 0, 1)
            cube[np.hypot(x-u-f*dx, y-v-offset-f*dy)<1.6] = color
    yield cube
    # Feedback. Offset nesting rectangles.
    box = np.maximum(abs(x+18*np.sin(y/30)), abs(y))
    yield np.choose(np.floor(box / 4 - t).astype(int) % 8, [3, 2, 1, 0, 0, 0, 0, 1])
    # Signal Lost. Dropouts and tearing through a calibration target.
    shift = rng.integers(-5, 6, (8, 30))
    u = x + shift[t, row] * np.where(row % 6 == 0, 9, 1)
    target = np.hypot(u, y)
    yield np.select([row % 9 == 0, abs(target-86)<3, abs(y)<18,
                     target < 83, (u % 24 == 0) | (y % 24 == 0)],
                    [0, 3, (u//16) % 4, (u//6) % 2 + 1, 1])


def tile_set(frames):
    """Cluster entire animated tiles, so bank flips never require VRAM writes."""
    cells = frames.reshape(8, 30, 8, 32, 8).transpose(1, 3, 0, 2, 4).reshape(960, -1)
    tiles, ids = np.unique(cells, axis=0, return_inverse=True)
    # Farthest-first selection preserves fine outlines and rare details.
    distance = np.full(len(tiles), 1 << 30)
    index = np.zeros(len(tiles), dtype=int)
    chosen = []
    for i in range(min(252, len(tiles))):
        k = distance.argmax()
        chosen.append(tiles[k])
        error = np.square(tiles - tiles[k]).sum(axis=1)
        index[error < distance] = i
        distance = np.minimum(distance, error)
    # Pick the member nearest each cluster mean to avoid repeating outliers.
    for i in range(len(chosen)):
        if np.all(chosen[i] == chosen[i][0]):
            continue
        group = tiles[index == i].astype('i4')
        errors = group*len(group) - group.sum(axis=0)
        chosen[i] = group[np.square(errors).sum(axis=1).argmin()]
    bank = np.zeros((256, 8, 8, 8), dtype=np.uint8)
    bank[:len(chosen)] = np.array(chosen).reshape(-1, 8, 8, 8)
    y, x = np.mgrid[-3:5, -3:5]
    bank[252] = 3 * (x*x+y*y <= 2)
    bank[253] = np.where((x == 0) | (y == 0), 3, (abs(x)+abs(y)<3)*2)
    bank[254] = 3 * (abs(x)+abs(y) == 3)
    bank[255] = np.where(abs(x) < 1, 3, (abs(x) == 1)*1)
    pixels = bank.transpose(1, 0, 2, 3)
    planes = np.concatenate((pixels & 1, pixels >> 1), axis=2)
    return index[ids].astype('u1').tobytes(), np.packbits(planes, axis=-1).tobytes()


def build(tmp):
    maps, graphics = bytearray(), bytearray()
    for scene, frames in enumerate(scenes()):
        layout, banks = tile_set(frames.astype('i2'))
        maps.extend(layout)
        # Each attribute row covers four tile rows.
        for y in range(8):
            for x in range(8):
                group = (y if scene in (2, 4, 7) else int(np.hypot(x-3.5, y-3.5)))
                maps.append((group % 4)*85)
        graphics.extend(banks)
    (tmp/'maps').write_bytes(maps)
    (tmp/'graphics').write_bytes(graphics)
    wave = np.sin(np.arange(256)*TAU/256)
    radii = np.arange(1, 33)[:, None] * 3
    (tmp/'orbits').write_bytes(np.rint(radii*wave).astype('i1').tobytes())
    (tmp/'sine').write_bytes(np.rint(127.5+127.5*wave).astype('u1').tobytes())
    # A short, falling sine transient encoded as 1-bit delta modulation.
    n = np.arange(129*8)
    target = 64 + 30*np.exp(-n/300)*np.sin(17*np.log1p(n/72))
    level, bits = 64, []
    for sample in target:
        bits.append(level < sample)
        level += 2 if bits[-1] else -2
    (tmp/'hit').write_bytes(np.packbits(bits, bitorder='little').tobytes())
    obj = tmp/'raster.o'
    for command in (['ca65', '--bin-include-dir', tmp, 'main.s', '-o', obj],
                    ['ld65', '-C', 'cartridge.cfg', obj, '-o', '../RasterDreamsClassic.nes']):
        subprocess.run(command, cwd=HERE, check=True)
    rom = (HERE/'../RasterDreamsClassic.nes').read_bytes()
    print(f'PRG + CHR CRC-32 {zlib.crc32(rom[16:]):08X}')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        build(Path(folder))
