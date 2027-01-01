"""Background panels for the five middle worlds. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from tiles import tile


def grove(d):
    # A lantern house inside a hollow trunk.
    d.polygon([(4,63),(17,49),(20,26),(43,26),(47,54),(58,63)],1)
    for x in (21,26,37,42):
        d.line([(x,31),(x,53),(x+(5 if x>32 else -5),63)],2,2)
    for x,y,r in ((15,22,13),(47,22,14),(31,15,15),(32,29,12)):
        d.ellipse((x-r,y-r,x+r,y+r),2,1,2)
        d.arc((x-r+4,y-r+4,x+r-4,y+r-4),196,277,3,2)
    d.ellipse((24,37,39,52),3,1,2)
    d.line((32,38,32,51),1,2)
    d.line((25,45,38,45),1,2)


def ruins(d):
    # Broken colonnade with a spiral shell half buried in the sand.
    for x,y in ((4,19),(35,4)):
        d.rectangle((x+4,y+6,x+19,63),2,1)
        for i in (7,12,17):
            d.line((x+i,y+7,x+i,63),1,2)
        d.rectangle((x,y,x+23,y+7),2,1)
        d.line((x+2,y+2,x+21,y+2),3)
    d.polygon([(0,63),(11,55),(28,59),(55,47),(63,57),(63,63)],1)
    d.ellipse((16,37,41,62),2,1,2)
    d.arc((20,41,37,57),91,360,3,2)
    d.arc((24,45,37,57),0,300,1,2)
    d.arc((24,45,32,53),180,440,1,2)


def observatory(d):
    # This panel repeats several times per screen. Leave the moon in
    # the sky tiles and connect the watchtowers with arched galleries.
    for x,y in ((10,54),(33,47)):
        d.rectangle((x,y,x+22,63),1)
        d.rounded_rectangle((x+5,y+4,x+17,73),6,0)
        d.line((x,y,x+22,y),2)
    d.point([(50,11),(57,17)],3)
    stars = [(8,21),(17,17),(13,8)]
    d.line(stars,2)
    for x,y in stars:
        d.line((x-1,y,x+1,y),3)
        d.line((x,y-1,x,y+1),3)
    for x,y in ((1,53),(24,31),(46,45)):
        d.rectangle((x+3,y,x+14,63),1)
        d.polygon([(x,y),(x+9,y-17),(x+17,y)],2,1)
        d.line((x+4,y-3,x+9,y-14),3)
        d.line((x+9,y-17,x+9,y-23),2)
        d.line((x+9,y-23,x+15,y-22),3,2)
        for row in range(y+4,61,9):
            d.rectangle((x+7,row,x+10,row+4),3)


def foundry(d):
    for x,y in ((3,29),(20,6),(43,19)):
        d.rectangle((x+2,y,x+14,63),1)
        d.rectangle((x+4,y,x+8,63),2)
        for row in range(y,64,16):
            d.rectangle((x,row,x+16,row+5),2,1)
            d.line((x+2,row+2,x+12,row+2),3)
    for x,y in ((16,49),(44,40)):
        for u,v in ((0,13),(9,9),(13,0),(9,-9)):
            d.line((x-u,y-v,x+u,y+v),1,5)
        d.ellipse((x-11,y-11,x+11,y+11),2,1,2)
        d.ellipse((x-6,y-6,x+6,y+6),1)
        d.ellipse((x-2,y-2,x+2,y+2),3)


def summit(d):
    for x,y in ((17,25),(47,14),(29,3)):
        d.polygon([(x-24,63),(x,y),(x+25,63)],1)
        d.polygon([(x,y),(x+25,63),(x+9,63),(x-1,y+13)],2)
        d.polygon([(x-8,y+21),(x,y),(x+8,y+20),(x+1,y+14),
                   (x-2,y+19),(x-4,y+15)],3)
    for x,y in ((10,40),(53,34)):
        for row in range(y,55,7):
            d.polygon([(x-9,row+10),(x,row-6),(x+9,row+10)],1)
            d.line([(x-6,row+5),(x,row-5),(x+5,row+3)],3,2)


def install(rom, biomes, scenery):
    """Reuse each habitat's collision tiles. Replace the distant 4x4 panel."""
    banks = {}
    pages = []
    for level, biome in enumerate(biomes):
        world = level//4
        base = scenery[biome]
        if world not in range(2,7) or level in (10,13):
            pages.append(base)
            continue
        key = world, biome
        if key not in banks:
            page = 70 + len(banks)*4
            assert page+4 <= 128
            banks[key] = page
            image = Image.new('L',(64,64))
            (grove,ruins,observatory,foundry,summit)[world-2](ImageDraw.Draw(image))
            data = rom[base*1024:(base+4)*1024]
            for i in range(16):
                left, top = (i%4)*16, (i//4)*16
                pos = (22+i)*64
                data[pos:pos+64] = b''.join(
                    tile(image.crop((x,y,x+8,y+8)))
                    for y in (top,top+8) for x in (left,left+8))
            rom[page*1024:(page+4)*1024] = data
        pages.append(banks[key])
    return pages
