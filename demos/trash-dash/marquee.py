"""Original 8x8 tile artwork for the Trash Dash marquee. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw, ImageFilter


def title_card(glyph, tile, player=False):
    canvas = Image.new('L', (256, 240))
    d = ImageDraw.Draw(canvas)
    # The runner lands on a rainbow just above the wordmark.
    for y, color in [(64,1),(68,2),(72,3),(76,2)]:
        d.rectangle((0,y,255,y+3),color)
    for x, y in ((16,16),(56,32),(88,8),(176,16),(224,32),(232,8),
                 (24,128),(224,128),(8,176),(240,176)):
        d.polygon([(x+3,y),(x+4,y+2),(x+7,y+3),(x+4,y+4),
                   (x+3,y+7),(x+2,y+4),(x,y+3),(x+2,y+2)], 3)

    # Sloping block letters with a deep shadow and a bright upper edge.
    letters = dict(T=[31,31,14,14,14,14,14], R=[30,31,27,31,30,27,27],
                   A=[14,31,27,31,31,27,27], S=[15,31,24,14,3,31,30],
                   H=[27,27,27,31,31,27,27], D=[30,31,27,27,27,31,30])
    logo = Image.new('L', canvas.size)
    pen = ImageDraw.Draw(logo)
    for i, letter in enumerate('TRASHDASH'):
        for row, bits in enumerate(letters[letter]):
            for col in range(5):
                if bits & (16 >> col):
                    x = 16 + 24*i + 4*col + 6-row + (4 if i>=5 else 0)
                    y = 84 + 5*row
                    pen.rectangle((x,y,x+3,y+4), 3 if row<3 else 2)
    mask = logo.point(lambda v: 255 if v else 0)
    border = mask.filter(ImageFilter.MaxFilter(5))
    canvas.paste(1, (0,4,256,244), border)
    canvas.paste(1, mask=border)
    canvas.paste(logo, mask=mask)

    def text(x, y, label, scale=1):
        for i, c in enumerate(label):
            image = glyph(c).resize((8*scale,8*scale), Image.Resampling.NEAREST)
            canvas.paste(image, (x+i*8*scale,y))

    if player:
        text(72, 144, 'JUKEBOX', 2)
        d.line((24,168,231,168),2)
        d.line((24,191,231,191),2)
        text(48, 200, 'LEFT  TRACKS  RIGHT')
        text(56, 216, 'A REPLAY    B BACK')
    else:
        text(40, 144, 'PRESS START', 2)
        text(48, 176, '1P', 2)
        text(176, 176, '2P', 2)
        text(104, 180, 'SELECT')
        text(88, 208, 'B  JUKEBOX')
        for x in (32, 184):
            for j in range(5):
                d.rectangle((x+j*8,210,x+j*8+4,212), 2)
    tiles, table = [], bytearray()
    for y in range(0,240,8):
        for x in range(0,256,8):
            data = tile(canvas.crop((x,y,x+8,y+8)))
            if data not in tiles:
                tiles.append(data)
            table.append(tiles.index(data))
    assert len(tiles) <= 256, len(tiles)
    def palette(x,y):
        if y == 4:
            return (3,1,2,1)[x//4]
        if 5 <= y < 8:
            return 1 if x < 9 else 3
        if y == 9:
            return 1
        return 0 if y < 12 else 2
    for y in range(0,16,2):
        for x in range(0,16,2):
            table.append(sum(palette(x+i,y+j) << (2*i+4*j)
                             for i in range(2) for j in range(2)))
    if player:
        # Reuse letters from the controls to leave room for the mascot.
        for c in ALPHABET:
            data = tile(glyph(c))
            if data not in tiles:
                tiles.append(data)
        assert len(tiles) <= 256, len(tiles)
    return table, b''.join(tiles).ljust(4096,b'\0')


ALPHABET = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-'
