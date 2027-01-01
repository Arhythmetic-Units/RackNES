"""Hootermatic 3000. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from tiles import glyph, tile, icon
from visuals import outlined


def cab(closed):
    """A flying crusher with piston jaws and a little owl in the cab."""
    im = Image.new('L', (32, 32))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 27, 24), 5, 2, 1)
    d.rounded_rectangle((7, 6, 24, 17), 2, 1, 3)
    d.polygon([(9, 1), (13, 4), (15, 0), (18, 4), (22, 1), (20, 6), (11, 6)], 2, 1)
    for x in (9, 17):
        d.ellipse((x, 9, x+5, 14), 2)
        d.rectangle((x+1, 10, x+3, 13), 1)
        d.point((x+1, 10), 3)
    d.line((8, 7, 15, 10, 23, 7), 3)
    d.polygon([(14, 13), (17, 13), (15, 16)], 2)
    jaw = 26 if closed else 30
    for x in (0, 26):
        d.rectangle((x, 11, x+5, 24), 1, 2)
        for y in (13, 16, 19):
            d.line((x+1, y, x+4, y), 3)
        d.rectangle((x+2, 23, x+3, jaw), 3)
    d.rectangle((3, 18, 28, 21), 1, 2)
    for x in range(6, 28, 5):
        d.polygon([(x-2, 21), (x+2, 21), (x, 25)], 3)
        d.polygon([(x-2, jaw-1), (x+2, jaw-1), (x, jaw-4)], 2)
    d.rectangle((1, jaw-1, 30, jaw+1), 2, 1)
    return im


def install(rom):
    # The solo and compact R5 pages are packed together by team_captains.
    # Arena labels occupy the street icon slots, leaving the digits intact.
    base = 255*1024
    rom[base:base+512] = rom[40*1024:40*1024+512]
    for bank, name in ((34, 'HOOT'), (255, 'PAD RUN')):
        for i, c in enumerate(name):
            pos = bank*1024+(20+i)*16
            rom[pos:pos+16] = tile(outlined(glyph(c)))
    pos = base+23*16
    rom[pos:pos+16] = icon('00033000 00033000 01222210 12333321 12000021 13000031 01300310 00100100')
    pos = base+27*16
    rom[pos:pos+16] = icon('00131000 00133100 11123310 13333331 13333331 11123310 00133100 00131000')
    block = Image.new('L', (16, 16))
    d = ImageDraw.Draw(block)
    d.rectangle((0, 2, 15, 15), 1, 2)
    d.polygon([(3, 0), (6, 2), (8, 0), (10, 2), (12, 0), (12, 4), (3, 4)], 2)
    for x in (2, 9):
        d.line((x, 6, x+3, 9), 3)
        d.line((x, 9, x+3, 6), 3)
        d.rectangle((x, 13, x+3, 14), 2)
    d.polygon([(6, 10), (9, 10), (8, 12)], 2)
    for image in (block, cab(False), cab(True)):
        for y in range(0, image.height, 8):
            for x in range(0, image.width, 8):
                pos += 16
                rom[pos:pos+16] = tile(image.crop((x, y, x+8, y+8)))
    assert pos+16 == len(rom)
