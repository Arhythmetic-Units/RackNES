"""Trash Dash title, readable counters and boss sprites. GPL-3.0-or-later."""
from PIL import Image, ImageDraw, ImageFilter
import art


def outlined(source):
    mask = source.point(lambda v: 255 if v else 0)
    out = Image.new('L', source.size)
    out.paste(1, mask=mask.filter(ImageFilter.MaxFilter(3)))
    out.paste(source, mask=mask)
    return out


def title_card(glyph, tile):
    canvas = Image.new('L', (256,240))
    def line(y, text, scale):
        width = len(text)*8*scale
        for i,c in enumerate(text):
            g = glyph(c).resize((8*scale,8*scale),Image.Resampling.NEAREST)
            canvas.paste(g,(128-width//2+i*8*scale,y))
    line(24,'TRASH DASH',3)
    for x in range(8,247,16):
        canvas.paste(art.grid(['..222...', '.23332..','2333332.', '.23332..','..222...']), (x,8))
    mascot = Image.new('L',(24,24))
    mascot.paste(art.tail(),(4,8))
    hero = art.raccoon(0)
    mascot.paste(hero,(8,0),hero.point(lambda x: 255 if x else 0))
    portrait = mascot.resize((72,72),Image.Resampling.NEAREST)
    d = ImageDraw.Draw(portrait)
    d.rectangle((34,24,64,34),1)
    for x in (40,56):
        d.ellipse((x-3,25,x+3,33),1)
        d.rectangle((x-2,26,x,28),3)
        d.point((x+2,31),3)
    d.ellipse((39,33,57,45),3)
    d.polygon([(44,35),(51,35),(48,38)],1)
    d.arc((43,37,48,41),0,180,1)
    d.arc((48,37,53,41),0,180,1)
    canvas.paste(portrait,(88,56))
    for x,y in [(40,64),(64,96),(32,112),(184,72),(208,104),(216,56)]:
        canvas.paste(cookie(),(x,y))
    line(144,'START',2)
    line(176,'SELECT 1P 2P',2)
    line(208,'A JUMP B DASH',2)
    tiles, table = [], bytearray()
    for y in range(0,240,8):
        for x in range(0,256,8):
            t = tile(canvas.crop((x,y,x+8,y+8)))
            if t not in tiles:
                tiles.append(t)
            table.append(tiles.index(t))
    for i in range(64):
        table.append(85*(i%4) if i<8 else 0)
    assert len(tiles)<=256
    return table,b''.join(tiles).ljust(4096,b'\0')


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
    elif kind == 1:  # Snow owl
        for x in (8,19):
            d.ellipse((x,26,x+6,31),2,1)
        d.ellipse((4,5,27,30),3,1,2)
        d.polygon([(4,11),(2,1),(14,6),(26,1),(26,12)],1)
        for x in (4,15):
            d.ellipse((x,7,x+11,18),2,1)
            d.ellipse((x+2,9,x+8,16),1)
            d.rectangle((x+3,10,x+4,12),3)
        d.polygon([(12,16),(18,16),(15,21)],1)
        for x,dx in [(6,-1),(24,1)]:
            d.polygon([(x,16),(x+dx*6,4 if pose else 24),(x+dx*5,27),(x,23)],2,1)
        d.line([(12,23),(15,25),(18,23)],2,2)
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


def game_banks(sprites, glyph, tile):
    def tiles(image):
        return [tile(image.crop((x,y,x+8,y+8))) for y in range(0,image.height,8)
                for x in range(0,image.width,8)]
    for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-'):
        im=Image.new('L',(8,16))
        im.paste(glyph(c).resize((8,14),Image.Resampling.NEAREST),(0,1))
        sprites[140+i*2:142+i*2]=tiles(outlined(im))
    for i,n in enumerate((137,136)):
        data=sprites[n]
        sprites[214+2*i:216+2*i]=[b'\0'*4+data[:4]+b'\0'*4+data[8:12],
                                    data[4:8]+b'\0'*4+data[12:]+b'\0'*4]
    sprites[218:222]=tiles(cookie())
    banks = bytearray(b''.join(sprites[128:192]))
    for kind in range(3):
        frames=tiles(boss(kind,0))+tiles(boss(kind,1))
        banks.extend(b''.join(sprites[192:224]+frames))
    return banks
