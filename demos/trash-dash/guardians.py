"""Trash Dash arena sprites. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw


def frog(d, attack):
    for x in (1, 20):
        d.ellipse((x, 16, x+10, 28), 2, 1, 2)
        d.rounded_rectangle((x, 27, x+9, 31), 2, 2, 1)
    d.ellipse((5, 10, 26, 30), 3, 1, 2)
    d.ellipse((1, 7, 27, 23), 2, 1, 2)
    for x in (3, 14):
        d.ellipse((x, 1, x+10, 12), 2, 1)
        d.ellipse((x+1, 3, x+8, 11), 3, 1)
        d.rectangle((x+2, 6, x+4, 9), 1)
    if attack:
        d.ellipse((3, 13, 21, 21), 1)
        d.arc((6, 17, 18, 21), 180, 360, 2, 2)
    else:
        d.arc((4, 10, 21, 18), 10, 170, 1, 2)
    for x in (8, 15):
        d.line((x, 22, x-2, 28), 1, 3)
        d.line((x-3, 28, x, 28), 2, 2)


def crab(d, attack):
    for x in (1, 6, 19, 24):
        d.line([(x+4, 23), (x+2, 26), (x, 30)], 1, 3)
        d.line((x+3, 25, x, 29), 2)
    d.ellipse((3, 9, 29, 27), 2, 1, 2)
    for x in (9, 16):
        d.rectangle((x+2, 9, x+4, 14), 1)
        d.ellipse((x, 3, x+6, 11), 3, 1)
        d.rectangle((x+1, 6, x+3, 9), 1)
    for x in (0, 22):
        y = 0 if attack else 9
        d.line((x+4, y+9, x+6, 21), 1, 3)
        d.polygon([(x, y), (x+5, y+6), (x+8, y+1), (x+9, y+9),
                   (x+5, y+13), (x, y+10)], 2, 1)
        d.line((x+2, y+5, x+2, y+9), 3, 2)
    d.ellipse((11, 15, 19, 23), 3, 1)
    d.arc((12, 16, 18, 22), 0, 90, 2, 2)


def bat(d, attack):
    for x, dx in ((8, -1), (23, 1)):
        y = 2 if attack else 13
        d.polygon([(x, 15), (x+dx*7, y), (x+dx*6, y+13),
                   (x+dx*4, y+11), (x, 25)], 2, 1)
        d.line((x, 19, x+dx*5, y+5), 1)
    d.ellipse((8, 10, 23, 30), 1)
    d.ellipse((11, 17, 20, 27), 2)
    for x in (8, 17):
        d.ellipse((x, 28, x+5, 31), 2, 1)
    d.polygon([(6, 0), (14, 8), (23, 0), (22, 16), (14, 22), (6, 16)], 1)
    for x in (8, 17):
        d.rectangle((x, 10, x+3, 14), 3)
        d.line((x, 9, x+4, 11), 2, 2)
        d.polygon([(x+1, 17), (x+4, 17), (x+3, 21)], 3)
    d.rectangle((12, 14, 15, 16), 2)


def dragon(d, attack):
    d.polygon([(13, 18), (28, 0 if attack else 10), (27, 14),
               (31, 14), (22, 24)], 2, 1)
    d.line((18, 18, 26, 9 if attack else 15), 1, 2)
    d.polygon([(16, 21), (27, 23), (31, 18), (29, 26), (20, 29)], 2, 1)
    d.ellipse((7, 11, 24, 29), 2, 1, 2)
    d.ellipse((9, 16, 17, 27), 3, 1)
    for x in (6, 17):
        d.rounded_rectangle((x, 26, x+6, 31), 2, 1)
        d.line((x+1, 29, x+3, 29), 3)
    d.polygon([(5, 11), (8, 1), (12, 6), (20, 0), (18, 11)], 3, 1)
    d.ellipse((4, 4, 19, 17), 2, 1, 2)
    d.rectangle((8, 8, 12, 13), 3)
    d.line((8, 7, 13, 10), 1, 2)
    d.rectangle((8, 10, 9, 13), 1)
    d.rounded_rectangle((0, 12, 12, 20), 3, 2, 1)
    d.point((3, 14), 1)
    d.line((1, 17, 9, 17), 1, 3 if attack else 1)
    d.line((5, 16, 5, 18), 3, 2)


def porcupine(d, attack):
    d.ellipse((2, 6, 29, 30), 1)
    for x in (4, 11, 18, 25):
        y = 0 if attack else 7
        d.polygon([(x-4, 14), (x+5, y), (x+4, 16)], 3, 1)
        d.line((x, 13, x+3, y+5), 2, 2)
    if attack:
        for x in (4, 12, 20):
            d.polygon([(x, 21), (x+3, 31), (x+8, 21)], 3, 1)
        d.arc((8, 10, 23, 24), 20, 320, 2, 2)
        d.arc((12, 13, 20, 20), 210, 540, 3, 2)
    else:
        for x in (6, 18):
            d.ellipse((x, 26, x+6, 31), 2, 1)
        d.ellipse((3, 11, 20, 26), 2, 1)
        d.ellipse((13, 10, 19, 16), 3, 1)
        d.ellipse((1, 18, 14, 25), 3, 1)
        d.ellipse((0, 18, 5, 22), 1)
        d.rectangle((7, 14, 10, 19), 1)
        d.point((8, 15), 3)


def banks(rom, tile):
    # R5 tiles 192..223 are shared with the HUD and pickup badges.
    data = bytearray()
    for draw in (frog, crab, bat, dragon, porcupine):
        data.extend(rom[33*1024:33*1024+512])
        for attack in (False, True):
            image = Image.new('L', (32, 32))
            draw(ImageDraw.Draw(image), attack)
            for y in range(0, 32, 8):
                for x in range(0, 32, 8):
                    data.extend(tile(image.crop((x, y, x+8, y+8))))
    assert len(data) == 5*1024
    return data
