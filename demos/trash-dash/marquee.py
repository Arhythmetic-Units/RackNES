"""Original 8x8 tile artwork for the Trash Dash marquee. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw, ImageFilter


def title_card(glyph, tile, player=False):
    canvas = Image.new('L', (256, 240))
    d = ImageDraw.Draw(canvas)
    # The stripes share tiles across both sides of the night sky.
    for x in (0, 176):
        for y, color in [(48, 2), (54, 3), (60, 3), (64, 3), (70, 2), (76, 1)]:
            d.rectangle((x, y, x+79, y+5), color)
    for x, y in ((16, 16), (56, 32), (192, 16), (232, 8), (24, 128),
                 (224, 128), (8, 176), (240, 176)):
        d.polygon([(x+3,y),(x+4,y+2),(x+7,y+3),(x+4,y+4),
                   (x+3,y+7),(x+2,y+4),(x,y+3),(x+2,y+2)], 3)

    # Draw at two pixels per step so the ears and mask read on a small panel.
    head = Image.new('L', (48, 40))
    h = ImageDraw.Draw(head)
    # A curled ringed tail peeks out from behind the right cheek.
    tail = Image.new('L', (24,32))
    t = ImageDraw.Draw(tail)
    t.line([(1,28),(12,23),(16,14),(14,7)],1,15)
    t.ellipse((7,0,21,14),1)
    t.polygon([(6,17),(11,11),(22,16),(18,23)],2)
    t.polygon([(0,24),(5,21),(12,30),(5,31),(0,31)],2)
    t.line([(9,5),(11,3),(14,3)],2)
    canvas.paste(tail.resize((40,48),Image.Resampling.NEAREST),(176,32))
    d.rectangle((216,48,223,79),0)

    for x in (2,31):
        h.ellipse((x,0,x+14,15),2,1,2)
        h.ellipse((x+3,3,x+11,12),3)
        h.ellipse((x+5,5,x+10,12),1)
    h.rounded_rectangle((2,6,45,35),14,2,1,2)
    h.polygon([(18,8),(21,3),(23,6),(28,3),(27,9)],1)
    h.polygon([(18,10),(21,6),(23,8),(26,6),(25,11)],2)
    h.rounded_rectangle((0,18,47,35),8,3,1,2)
    # White brow ridges frame the black mask, tapering out into cheek fur.
    for side in (0,1):
        def patch(points, color):
            h.polygon([(47-x if side else x,y) for x,y in points],color)
        patch([(3,18),(9,12),(15,11),(22,17),(24,22),(13,21)],3)
        patch([(1,22),(10,15),(15,14),(21,18),(24,19),(24,23),
               (19,26),(11,28),(4,26),(7,24)],1)
    h.ellipse((16,21,31,32),3)
    h.rounded_rectangle((20,21,27,24),1,1)
    h.line((21,22,23,22),3)
    h.line([(19,26),(21,28),(23,27),(24,27),(26,28),(28,26)],1)
    for x in (7,32):
        h.rounded_rectangle((x,30,x+8,37),3,2,1,2)
        h.line((x+3,34,x+3,36),1)
        h.line((x+5,34,x+5,36),1)
    canvas.paste(head.resize((96,80), Image.Resampling.NEAREST), (80,8))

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
        if y in (3,4) and not 5 <= x < 14:
            return 1 if y == 3 else 2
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
