"""Original 8x8 tile artwork for the Trash Dash marquee. GPL-3.0-or-later."""
from PIL import Image, ImageDraw, ImageFilter


def title_card(glyph, tile, player=False):
    canvas = Image.new('L', (256, 240))
    d = ImageDraw.Draw(canvas)
    # The stripes share tiles across both sides of the night sky.
    for x in (0, 176):
        for y, color in [(48, 2), (54, 3), (60, 3), (64, 3), (70, 2), (76, 1)]:
            d.rectangle((x, y, x+79, y+5), color)
    for x, y in ((16, 16), (56, 32), (200, 24), (232, 8), (24, 128),
                 (224, 128), (8, 176), (240, 176)):
        d.polygon([(x+3,y),(x+4,y+2),(x+7,y+3),(x+4,y+4),
                   (x+3,y+7),(x+2,y+4),(x,y+3),(x+2,y+2)], 3)

    # Draw at two pixels per step so the ears and mask read on a small panel.
    head = Image.new('L', (48, 40))
    h = ImageDraw.Draw(head)
    for x in (3, 32):
        h.rounded_rectangle((x,1,x+12,18), 4, 2, 1, 2)
        h.rounded_rectangle((x+3,5,x+9,16), 2, 1)
    h.rounded_rectangle((3,6,44,35), 13, 2, 1, 2)
    h.polygon([(18,8),(22,3),(23,6),(28,3),(27,9)], 1)
    h.polygon([(18,9),(22,6),(22,8),(26,6),(25,10)], 2)
    h.rounded_rectangle((1,17,46,35), 8, 3, 1, 2)
    h.rectangle((6,15,41,20), 2)
    for x in (5, 27):
        h.rounded_rectangle((x,14,x+15,26), 5, 1)
        h.line((x+5,11,x+8,11), 3)
    h.ellipse((16,21,31,31), 3)
    h.rounded_rectangle((20,21,27,24), 1, 1)
    h.line((21,22,23,22), 3)
    h.line([(19,26),(20,27),(22,27),(23,26),(24,26),(25,27),(27,27),(28,26)], 1)
    for x in (7, 32):
        h.rounded_rectangle((x,30,x+8,37), 3, 2, 1, 2)
        h.line((x+3,34,x+3,36), 1)
        h.line((x+5,34,x+5,36), 1)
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
        d.rounded_rectangle((20,168,235,191),6,outline=2,width=2)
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
        if y in (3,4) and not 5 <= x < 11:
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
        # Fixed IDs let the 6502 write a single title row between songs.
        assert len(tiles) <= 218, len(tiles)
        tiles.extend([bytes(16)]*(218-len(tiles)))
        tiles.extend(tile(glyph(c)) for c in ALPHABET)
    return table, b''.join(tiles).ljust(4096,b'\0')


ALPHABET = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-'
