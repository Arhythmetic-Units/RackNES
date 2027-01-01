"""Checkpoint cans and finish dumpsters. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from tiles import tile
import art


def checkpoint():
    im = Image.new('L',(16,32))
    d = ImageDraw.Draw(im)
    d.rectangle((2,1,4,17),3,1)
    d.polygon([(5,2),(15,2),(12,6),(15,10),(5,10)],1)
    d.polygon([(5,3),(13,3),(10,6),(13,9),(5,9)],2)
    d.line((6,4,6,8),3)
    d.rounded_rectangle((5,14,10,19),1,1)
    d.line((6,15,9,15),3)
    d.polygon([(1,19),(14,19),(12,31),(3,31)],2,1)
    for x in (5,8,11):
        d.line((x,21,x,28),1)
        d.line((x-1,21,x-1,27),3)
    d.rounded_rectangle((0,16,15,20),2,1,1)
    d.line((2,17,12,17),3)
    return im


def goal(biome,claimed):
    # The mast below the finial repeats to span the gap between panels.
    im = Image.new('L',(48,64))
    d = ImageDraw.Draw(im)
    d.rectangle((11,6,15,44),2,1)
    d.line((12,7,12,40),3)
    d.ellipse((10,0,16,6),3,1)
    d.polygon([(16,6),(45,6),(39,16),(45,26),(16,26)],2,1,2)
    d.line((18,8,40,8),3)
    if claimed:
        d.ellipse((23,16,32,22),1)
        for x,y in ((20,14),(24,10),(29,10),(33,14)):
            d.ellipse((x,y,x+2,y+3),1)
    else:
        # Hoot's mask flies until a runner crosses the line.
        d.polygon([(19,10),(27,13),(36,10),(35,19),(28,23),(20,19)],1)
        for x in (21,29):
            d.ellipse((x,13,x+5,18),3)
            d.rectangle((x+2,15,x+3,17),1)
        d.polygon([(26,19),(29,19),(28,21)],2)
    for x in (7,34):
        d.ellipse((x,56,x+6,63),1)
        d.line((x+2,60,x+4,60),3)
    d.polygon([(2,40),(45,40),(41,58),(6,58)],2,1,2)
    d.line((5,43,8,55),3,2)
    d.line((39,55,42,43),1,2)
    d.line((10,56,38,56),3)
    for x in (11,15,32,36):
        d.line((x,45,x,53),1,2)
    # Salvaged panels, from wooden slats to riveted sheet metal.
    if biome in (1,7):
        for x in (9,35):
            d.rectangle((x,44,x+4,54),1)
            d.point([(x+2,46),(x+2,52)],3)
    elif biome in (3,6):
        for y in (46,51):
            d.line((8,y,38,y),1)
    elif biome == 4:
        for x,y in ((9,47),(13,50),(32,46),(34,51)):
            d.ellipse((x,y,x+4,y+4),3,1)
    d.rounded_rectangle((18,43,30,55),1,1)
    d.polygon([(24,44),(26,47),(29,48),(27,50),(27,53),
               (24,52),(21,53),(21,50),(19,48),(22,47)],3)
    d.rectangle((1,39,46,42),2,1)
    d.line((3,40,44,40),3)
    if claimed:
        d.rectangle((3,33,44,39),1)
        d.line((5,34,42,34),2)
    else:
        d.polygon([(0,39),(5,33),(42,33),(47,39)],2,1)
        d.line((5,34,40,34),3)
        for x in range(8,42,6):
            d.line((x,35,x-1,37),1,2)
        if biome == 5:
            d.line((5,34,42,34),3,3)
            for x in (7,10,30,39):
                d.polygon([(x,34),(x+3,34),(x,39+x%4)],3)
    return im


def panels(im):
    return b''.join(tile(im.crop((x+i,y+j,x+i+8,y+j+8)))
                    for y in range(0,im.height,16) for x in range(0,im.width,16)
                    for j in (0,8) for i in (0,8))


def install(rom,scenery,biomes):
    # Preserve the door art for dens and arena entrances. Only the upper
    # half of the pattern table (R1) changes when the dumpster opens.
    pages = {}
    result = []
    for level,base in enumerate(scenery):
        start = (base+2)*1024
        rom[start+30*64:start+32*64] = panels(checkpoint())
        if level%4 == 3:
            result.append(base+2)
            continue
        if base not in pages:
            bank = 192+4*len(pages)
            assert bank+4 <= 256
            pages[base] = bank
            for claimed in (False,True):
                offset = (bank+2*claimed)*1024
                assert not any(rom[offset:offset+2048])
                data = rom[start:start+2048]
                data[6*64:18*64] = panels(goal(biomes[level],claimed))
                rom[offset:offset+2048] = data
        result.append(pages[base])
    # Keep tiles 188-189 for clock separators. The small burger faces
    # fit before the cookie, with room for two partners across the bin.
    flip = Image.Transpose.FLIP_TOP_BOTTOM
    jump = art.plump_raccoon(3,True)
    poses = [art.raccoon(3).transpose(flip), jump, jump.transpose(flip),
             art.plump_raccoon(0,True).crop((0,0,16,16))]
    poses = b''.join(tile(im.crop((x,y,x+8,y+8))) for im in poses
                     for y in range(0,im.height,8) for x in (0,8))
    pos = 25*1024+(170-128)*16
    rom[pos:pos+18*16] = poses[:18*16]
    rom[25*1024:25*1024+64] = poses[18*16:]
    return result
