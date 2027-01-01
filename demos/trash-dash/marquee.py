"""Original 8x8 tile artwork for the Trash Dash marquee. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw, ImageFilter
from menutype import action, keycap, lettering, rule, tracks, transport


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
        for y in (168,191):
            rule(canvas,y,24,231)
        tracks(canvas,200)
        transport(canvas,216)
    else:
        # Keep the moving raccoons on the selected side of the switch.
        action(canvas,32,144,'Start','Story')
        action(canvas,144,144,'B','Jukebox')
        action(canvas,80,192,'A','Quick run')
        rule(canvas,161)
        lettering(canvas,48,176,'Solo')
        keycap(canvas,104,176,'Select')
        lettering(canvas,176,176,'Co-op')
        # The menu looks over Clover Run at dusk.
        for x,h in ((0,32),(24,24),(56,16),(88,8),(112,16),(144,8),
                    (168,16),(208,24),(232,32)):
            y=240-h
            d.rounded_rectangle((x-8,y,x+31,248),12,1,2)
            d.line((x+5,y+4,x+12,y+4),3)
            d.line((x+2,y+6,x+4,y+6),3)
        for x in range(0,256,16):
            d.rectangle((x,232,x+15,239),1)
            d.line((x,232,x+15,232),2)
            d.line((x+3,234,x+7,234),3)
        for x,y in ((24,200),(72,208),(184,200),(208,208),(232,192)):
            d.line((x-2,y,x+2,y),2)
            d.line((x,y-2,x,y+2),3)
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
        if y in (10,11):
            return 0 if player else 2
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
