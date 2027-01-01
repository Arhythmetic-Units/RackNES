"""The Missing Princess. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw

import art
from tiles import glyph, tile


# Midnight, Crumbs, Penny and Hoot. Black is shared between all four inks.
PALETTE = bytes((0x0f,0x02,0x12,0x30, 0x0f,0x0a,0x2a,0x30,
                 0x0f,0x16,0x27,0x37, 0x0f,0x14,0x28,0x30))


def crown(d,x,y):
    d.polygon([(x,y),(x+4,y+3),(x+7,y),(x+10,y+3),(x+13,y),
               (x+12,y+7),(x+1,y+7)],2,0)
    d.line((x+2,y+5,x+11,y+5),3)
    d.rectangle((x+6,y+4,x+7,y+5),1)


def crumbs(im,x,y,step=0,sleep=False):
    # Keep the game's mask, tail rings and ear silhouette at portrait size.
    head=art.raccoon(step)
    if sleep:
        head=head.crop((0,0,16,16))
        d=ImageDraw.Draw(head)
        for u in (3,10):
            d.line((u,9,u+2,9),3)
    else:
        tail=art.tail().resize((12,24),0)
        im.paste(tail,(x-8,y+22),tail.point(lambda v:255 if v else 0))
    hero=head.resize((32,head.height*2),0)
    im.paste(hero,(x,y),hero.point(lambda v:255 if v else 0))


def penny(d,x,y,surprised=False,crowned=True):
    # A white-tipped brush behind her skirt and two very tall ears.
    d.polygon([(x+20,y+27),(x+33,y+23),(x+41,y+13),(x+43,y+26),
               (x+37,y+34),(x+20,y+35)],2,0)
    d.polygon([(x+35,y+22),(x+41,y+15),(x+42,y+25),(x+38,y+23),
               (x+38,y+26)],3)
    for u in (x+8,x+18):
        d.rounded_rectangle((u,y+34,u+6,y+38),2,1,0)
    d.polygon([(x+10,y+21),(x+22,y+21),(x+29,y+35),(x+3,y+35)],1,0)
    d.line((x+7,y+33,x+25,y+33),3)
    d.ellipse((x+14,y+26,x+17,y+29),2)
    for side in (-1,1):
        u=x+16+side*13
        d.polygon([(u,y),(u+side,y+16),(u-side*12,y+11)],2,0)
        d.polygon([(u-side,y+4),(u-side,y+12),(u-side*7,y+10)],1)
    d.ellipse((x+2,y+7,x+30,y+25),2,0)
    d.polygon([(x,y+14),(x+15,y+19),(x+32,y+14),(x+25,y+23),
               (x+15,y+26),(x+6,y+23)],3,0)
    for u in (x+8,x+20):
        d.ellipse((u,y+12,u+3,y+17),0)
        d.point((u+1,y+13),3)
        d.line((u-2,y+18,u,y+18),1)
    d.polygon([(x+12,y+18),(x+17,y+18),(x+15,y+21)],0)
    if surprised:
        d.ellipse((x+14,y+22,x+16,y+24),0)
    else:
        d.arc((x+12,y+19,x+18,y+23),15,165,0)
    if crowned:
        crown(d,x+9,y+1)


def hoot(d,x,y):
    for side in (-1,1):
        def wing(u,v):
            return x+side*u,y+v
        d.polygon([wing(u,v) for u,v in
                   ((9,13),(22,8),(35,2),(33,10),(29,13),(34,12),
                    (30,19),(24,20),(29,22),(21,26),(10,25))],1,0)
        for j in (0,5,10):
            d.line([wing(22-j//2,12+j),wing(29-j//2,9+j)],0)
        d.ellipse((x+side*7-3,y+24,x+side*7+3,y+29),2,0)
    d.ellipse((x-15,y+6,x+15,y+26),1,0)
    for side in (-1,1):
        u=x+side*7
        d.ellipse((u-6,y+10,u+6,y+22),3)
        d.ellipse((u-5,y+10,u+5,y+20),2,0)
        d.ellipse((u-3,y+12,u+2,y+19),0)
        d.point((u-1,y+15),3)
        d.polygon([(x,y+15),(x+side*17,y+4),(x+side*13,y+12)],1,0)
    d.polygon([(x-3,y+18),(x+3,y+18),(x,y+24)],2,0)
    crown(d,x-7,y+1)


def cookie(d,x,y):
    d.ellipse((x,y,x+8,y+8),2,0)
    d.arc((x+1,y+1,x+7,y+7),170,270,3)
    d.point([(x+5,y+2),(x+3,y+4),(x+5,y+6)],0)


def burger(im,x,y):
    sandwich=art.burger().resize((32,32),0)
    im.paste(sandwich,(x,y),sandwich.point(lambda v:255 if v else 0))


def sack(d,x,y,torn=False):
    d.polygon([(x+3,y),(x+19,y),(x+15,y+6),(x+22,y+22),(x+20,y+27),
               (x+2,y+27),(x,y+22),(x+7,y+6)],1,0)
    d.line((x+6,y+6,x+16,y+6),3,2)
    cookie(d,x+7,y+13)
    if torn:
        d.polygon([(x+22,y+15),(x+15,y+19),(x+19,y+20),(x+12,y+24),
                   (x+23,y+26)],0)


def castle(d,x,y):
    for dx,h in ((-13,7),(12,7),(0,0)):
        u=x+dx
        d.rectangle((u-6,y+h+12,u+6,55),1,0)
        d.polygon([(u-8,y+h+13),(u,y+h),(u+8,y+h+13)],2,0)
        d.line((u-4,y+h+9,u,y+h+2),3)
        d.rounded_rectangle((u-1,y+h+16,u+1,y+h+21),1,3)


def panel(index):
    # At double size one 8x8 illustration cell occupies a 16x16 NES
    # attribute quadrant. Leave the top four and bottom ten tile rows free.
    im=Image.new('L',(128,64))
    d=ImageDraw.Draw(im)
    attrs=Image.new('L',(16,16))
    def ink(left,top,right,bottom,color):
        attrs.paste(color,(left,top+2,right,bottom+2))

    for x,y in ((10,14),(22,5),(53,24),(58,13),(78,21),(91,7),(114,25)):
        d.line((x-1,y,x+1,y),2)
        d.line((x,y-2,x,y+2),3)
        d.point((x+6,y+5),2)
    d.rectangle((0,56,127,60),1)
    for x in range(0,128,8):
        d.line((x,56,x+5,56),2)
    if index==0:  # Penny brings a midnight snack.
        ink(1,2,7,7,1)
        ink(7,2,15,7,2)
        crumbs(im,16,11,sleep=True)
        d.rectangle((12,39,52,54),1,0)
        d.rectangle((9,36,55,40),2,0)
        d.line((12,37,51,37),3)
        for x in (17,47):
            d.ellipse((x-2,52,x+2,56),2,0)
        for x in range(17,51,7):
            d.line((x,43,x,50),2)
        for x,y in ((43,10),(51,4)):
            d.line([(x,y),(x+4,y),(x,y+4),(x+4,y+4)],3)
        penny(d,74,17)
        sack(d,57,28)
    elif index==1:  # A trail of cookies falls out of her bag.
        ink(4,0,13,4,3)
        ink(1,4,12,8,2)
        d.rectangle((0,56,127,60),0)
        hoot(d,64,0)
        penny(d,49,28,True)
        for x in (56,70):
            d.line((x,27,x+1,31),2,2)
        for x,y in ((37,35),(24,42),(9,48)):
            cookie(d,x,y)
    elif index in (2,3):
        ink(1,1,6,7,1)
        ink(6,3,10,7,2)
        crumbs(im,16,8,1 if index==2 else 0)
        if index==2:
            castle(d,104,10)
            for x,y in ((49,47),(60,42),(71,36)):
                cookie(d,x,y)
        else:
            sack(d,62,26,True)
            cookie(d,84,48)
            cookie(d,100,48)
            ink(10,5,14,8,2)
    elif index==4:
        castle(d,27,13)
        ink(6,0,15,5,3)
        hoot(d,84,4)
        for x in (65,79,93):
            d.line((x,37,x-5,43),2)
    elif index==5:
        ink(4,0,13,4,3)
        ink(2,4,14,7,2)
        hoot(d,64,0)
        for x in (16,80):
            burger(im,x,28)
        for x in (48,60,71):
            cookie(d,x,46)
    elif index==6:
        ink(1,1,6,7,1)
        ink(8,2,14,6,2)
        crumbs(im,16,8,1)
        d.line((84,5,84,46),3)
        d.polygon([(85,6),(105,11),(85,16)],2)
        for x in (65,87):
            sack(d,x,21)
        d.polygon([(55,48),(118,48),(106,55),(65,55)],2,0)
        for x in range(67,108,8):
            d.ellipse((x,50,x+2,52),0)
        for x in range(48,119,8):
            d.line((x,59,x+4,59),3)
    elif index==7:  # The depot. A toy bear, ball and an old radio.
        ink(2,2,7,7,2)
        ink(7,4,10,7,1)
        d.rectangle((10,8,117,12),1,2)
        for x in (10,114):
            d.rectangle((x,13,x+3,56),1)
        for x in (20,40):
            d.ellipse((x,17,x+9,26),2,0)
            d.ellipse((x,41,x+9,53),2,0)
        d.ellipse((23,31,45,54),2,0)
        d.ellipse((20,19,49,42),2,0)
        d.ellipse((28,31,41,39),3)
        d.ellipse((32,32,37,35),0)
        for x in (27,40):
            d.ellipse((x,27,x+2,30),0)
        d.ellipse((56,35,76,55),3,0)
        d.arc((41,35,66,55),283,78,1,3)
        d.arc((67,35,91,55),102,256,1,3)
        d.line((84,35,104,16),3)
        d.rounded_rectangle((81,33,110,55),3,2,0)
        d.ellipse((84,38,98,51),1,3)
        d.rectangle((101,38,107,41),3)
        d.ellipse((101,45,106,50),1)
    elif index==8:
        for x in (36,91):
            for u,v in ((0,25),(18,18),(25,0),(18,-18)):
                d.line((x-u,31-v,x+u,31+v),1,8)
            d.ellipse((x-20,11,x+20,51),2,1,3)
            d.ellipse((x-12,19,x+12,43),0,1,3)
            d.ellipse((x-5,26,x+5,36),2,3)
        ink(7,3,9,4,2)
        crown(d,57,24)
        for y,dy in ((20,-7),(35,7)):
            for x in (-6,0,6):
                d.line((64+x,y,64+2*x,y+dy),3)
    elif index==9:
        for y in range(2,56,8):
            for x in range(24+(y//8%2)*8,104,16):
                d.rectangle((x,y,x+14,y+6),1)
        d.rounded_rectangle((40,4,87,60),22,0,2,2)
        ink(5,2,11,6,2)
        penny(d,44,16,crowned=False)
        d.line((83,11,83,37),3)
        d.polygon([(84,11),(105,16),(84,22)],2)
        d.rectangle((34,48,94,55),2,0)
        d.rectangle((41,56,86,61),1)
        d.line((37,49,91,49),3)
    elif index in (12,13):
        # Hoot's last dive. The crown bounces clear as the lid shuts.
        ink(4,0,13,4,3)
        ink(4,4,12,7,1)
        if index==12:
            owl=Image.new('L',im.size)
            hoot(ImageDraw.Draw(owl),64,0)
            im.paste(owl.transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,-30))
            d.line((30,32,44,4),2,3)
            d.line((32,32,46,4),3)
        else:
            crown(d,57,23)
            for x,dx in ((33,-1),(95,1)):
                for y in (21,28,35):
                    d.line((x,y,x+dx*7,y+(y-28)//2),3,2)
        d.rectangle((35,34,92,54),1,0)
        for x in (40,87):
            d.ellipse((x-3,50,x+3,56),2,0)
        for x in range(40,91,5):
            d.line((x,38,x,48),2,2)
        d.rounded_rectangle((31,32,96,36),1,2,0)
        d.line((34,33,93,33),3)
        if index==13:
            d.rectangle((34,30,93,32),2,0)
    else:
        ink(1,1,6,7,1)
        ink(6,2,15,7,2)
        crumbs(im,16,8)
        penny(d,73,17)
        burger(im,48,25)
        d.polygon([(64,21),(57,14),(57,10),(60,8),(64,11),
                   (68,8),(71,10),(71,14)],1)
        ink(7,1,9,3,2)
        d.line((59,12,60,11),3)
        if index==11:
            ink(3,1,5,2,3)
            crown(d,25,8)
    return im.resize((256,128),0),attrs


def cards():
    return pack(panel(i) for i in range(14))


def pack(panels):
    """One nametable and one 4 KiB pattern table per illustration."""
    tables=bytearray()
    patterns=bytearray()
    for i,(im,attrs) in enumerate(panels):
        # Leave tile 0 blank and map text directly to ASCII. Use the
        # nonprinting slots for picture tiles after the normal range fills.
        tiles=[tile(glyph(chr(c))) for c in range(91)]
        lookup={bytes(16):0}
        spare=list(range(31,0,-1))
        tables.extend(bytes(4*32))
        for y in range(0,128,8):
            for x in range(0,256,8):
                data=tile(im.crop((x,y,x+8,y+8)))
                if data not in lookup:
                    if len(tiles)<256:
                        lookup[data]=len(tiles)
                        tiles.append(data)
                    else:
                        assert spare, i
                        lookup[data]=spare.pop()
                        tiles[lookup[data]]=data
                tables.append(lookup[data])
        tables.extend(bytes(10*32))
        for y in range(0,16,2):
            for x in range(0,16,2):
                tables.append(sum(attrs.getpixel((x+u,y+v)) << (2*u+4*v)
                                  for u in range(2) for v in range(2)))
        assert len(tiles)<=256, (i,len(tiles))
        patterns.extend(b''.join(tiles).ljust(4096,b'\0'))
    return bytes(tables),bytes(patterns)
