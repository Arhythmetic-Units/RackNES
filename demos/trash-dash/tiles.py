"""Encode Trash Dash graphics. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image

def tile(im):
    return bytes(sum(((im.getpixel((x, y)) >> plane) & 1) << (7-x)
                     for x in range(8)) for plane in range(2) for y in range(8))


# Five by seven, columns packed from top to bottom.
FONT = {
    'A':'7e0909097e','B':'7f49494936','C':'3e41414122','D':'7f4141221c',
    'E':'7f49494941','F':'7f09090901','G':'3e41415172','H':'7f0808087f',
    'I':'00417f4100','J':'204040403f','K':'7f08142241','L':'7f40404040',
    'M':'7f020c027f','N':'7f0408107f','O':'3e4141413e','P':'7f09090906',
    'Q':'3e4151215e','R':'7f09192946','S':'2649494932','T':'01017f0101',
    'U':'3f4040403f','V':'1f2040201f','W':'7f2018207f','X':'6314081463',
    'Y':'0304780403','Z':'6151494543','0':'3e5149453e','1':'00427f4000',
    '2':'4261514946','3':'2249494936','4':'1814127f10','5':'2f49494931',
    '6':'3e49494932','7':'0101710907','8':'3649494936','9':'264949493e',
    '-':'0808080808','/':'6010080403',':':'0036360000'
}


def glyph(c):
    im = Image.new('L', (8, 8))
    for x, bits in enumerate(bytes.fromhex(FONT.get(c, ''))):
        for y in range(7):
            if bits & (1 << y):
                im.putpixel((1+x, y), 3)
                im.putpixel((2+x, y), 3)
    return im


def icon(rows):
    im = Image.new('L', (8, 8))
    im.putdata([int(v) for row in rows.split() for v in row])
    return tile(im)
