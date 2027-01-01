"""Trash Dash counters and boss sprites. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw, ImageFilter


def outlined(source):
    mask = source.point(lambda v: 255 if v else 0)
    out = Image.new('L', source.size)
    out.paste(1, mask=mask.filter(ImageFilter.MaxFilter(3)))
    out.paste(source, mask=mask)
    return out


def cookie():
    im=Image.new('L',(16,16))
    d=ImageDraw.Draw(im)
    d.ellipse((1,1,14,14),2,1)
    d.arc((2,2,13,13),175,285,3,2)
    for x,y in [(6,5),(10,4),(4,9),(9,10),(12,8)]:
        d.rectangle((x,y,x+1,y+1),1)
    return im


def boss(kind, pose):
    im=Image.new('L',(32,32))
    d=ImageDraw.Draw(im)
    if kind == 0:  # Stag beetle
        for x in (4,13,23):
            d.rounded_rectangle((x,24,x+6,31),2,1)
        d.ellipse((6,5,31,28),2,1,2)
        d.arc((10,8,29,26),205,310,3,2)
        d.polygon([(8,21),(0,12),(0,3),(4,10),(7,7),(6,14),(11,15)],1)
        d.ellipse((4,13,21,28),1)
        d.line((21,12,26,23),1,2)
        for x in (7,14):
            d.rectangle((x,18,x+3,23),3)
            d.rectangle((x,19,x+1,22),2)
        if pose:
            d.line((5,16,18,19),2,2)
    elif kind == 1:  # King Hoot
        # The three inks are black, amber and cream. Keep both poses
        # inside the same four sprite columns, even with wings raised.
        d.ellipse((6,12,25,30),1)
        d.ellipse((10,18,21,28),3)
        for x in (8,17):
            d.rounded_rectangle((x,27,x+6,31),2,2,1)
            d.line((x+3,30,x+3,31),1)
        for x,dx in ((8,-1),(23,1)):
            tip = 4 if pose else 23
            # Light the outside feathers against Ember Keep's black sky.
            wing = [(x,17),(x+dx*8,tip),(x+dx*7,tip+8),
                    (x+dx*5,tip+6),(x+dx*4,27),(x,24)]
            d.polygon(wing,1,2)
            d.line(wing[:2],3)
            d.line((x+dx*2,21,x+dx*6,tip+3),2)
            d.line((x+dx*2,24,x+dx*3,22),2)
        d.ellipse((4,6,27,23),1)
        for x in (5,16):
            d.ellipse((x,10,x+10,20),3)
            d.ellipse((x+1,10,x+9,19),2)
            d.ellipse((x+2,12,x+7,18),1)
            d.rectangle((x+3,13,x+4,14),3)
        for x,dx in ((3,1),(28,-1)):
            d.polygon([(x,4),(x+dx*12,11),(x+dx*12,15),(x+dx*2,10)],1)
            d.line((x+dx*2,7,x+dx*11,12),3)
        d.polygon([(12,18),(15,23),(19,18),(16,16)],2,1)
        d.line([(13,24),(15,25),(18,24)],2)
        # Crooked tin crown with three teeth and a dark rivet.
        d.polygon([(8,2),(13,4),(15,0),(18,3),(22,0),(21,8),(10,9)],2,1)
        d.line((11,7,20,6),3)
        d.rectangle((15,5,16,7),1)
    else:  # Briar boar
        for x in (5,19):
            d.rectangle((x,25,x+6,31),1)
        d.rounded_rectangle((3,9,30,28),8,2,1,2)
        for x in range(5,29,6):
            d.polygon([(x-4,12),(x+2,1 if pose else 7),(x+5,12)],1)
            if pose:
                d.line((x+1,5,x-1,9),3)
        d.rounded_rectangle((0,19,12,27),3,3,1)
        for x in (3,8):
            d.line((x,22,x,24),1,2)
        d.rectangle((10,14,15,18),1)
        d.point((11,15),3)
        d.polygon([(11,25),(17,18),(16,25)],3,1)
        d.line((20,14,23,18),1,2)
    return im


def game_banks(sprites, tile):
    from scoreboard import install
    def tiles(image):
        return [tile(image.crop((x,y,x+8,y+8))) for y in range(0,image.height,8)
                for x in range(0,image.width,8)]
    install(sprites)
    sprites[218:222]=tiles(cookie())
    banks = bytearray(b''.join(sprites[128:192]))
    for kind in range(3):
        frames=tiles(boss(kind,0))+tiles(boss(kind,1))
        banks.extend(b''.join(sprites[192:224]+frames))
    return banks
