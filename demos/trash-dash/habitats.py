"""Original scenery for Trash Dash. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw

# Each course gets 64 metatiles. The first ten retain their physics IDs.
MINES = (1, 7)
KEEPS = (2, 5, 8)
REEF = 4


def paint(tiles, level):
    def canvas(slot, width=1, height=1, fill=0):
        image = Image.new('L', (16*width, 16*height), fill)
        panels.append((slot, image))
        return ImageDraw.Draw(image)

    panels = []
    if level in (0,3,6):
        image = Image.new('L',(64,64))
        for i in range(16):
            image.paste(tiles[22+i], (16*(i%4),16*(i//4)))
        panels.append((22,image))
        understory(level, ImageDraw.Draw(image), canvas)
    elif level in MINES:
        # Hanging facets and a fan of luminous quartz.
        d = canvas(10, 4, 3)
        for x, length in [(0,24), (9,14), (18,42), (32,19), (45,32), (55,12)]:
            d.polygon([(x,0),(x+11,0),(x+4,length)],1)
            d.polygon([(x+8,0),(x+11,0),(x+4,length)],2)
            d.line((x+4,length-4,x+4,length),3)
        d = canvas(22, 4, 4)
        if level == 7:
            # Basalt vents and lava streams in Cinder Pit and Ash Falls.
            for x,y in ((14,32),(47,21),(30,12)):
                d.polygon([(x-26,63),(x-7,y),(x+7,y),(x+26,63)],1)
                d.polygon([(x+4,y),(x+7,y),(x+26,63),(x+17,63)],2)
                d.ellipse((x-7,y-2,x+7,y+2),2)
                d.line((x-4,y,x+4,y),3)
                stream = [(x-3,y+1),(x-7,y+10),(x-5,y+14),(x-12,y+25)]
                d.line(stream,2,4)
                d.line(stream,3)
                for u,v in ((-5,-7),(1,-10),(4,-5)):
                    d.rectangle((x+u,y+v,x+u+1,y+v+1),2)
        else:
            for x,y,lean in [(9,27,-8),(40,17,12),(26,5,-2),(19,35,-9),(34,39,10)]:
                tip = x+lean
                d.polygon([(x,63),(tip,y+10),(tip+6,y),(tip+13,y+10),(x+13,63)],1)
                d.polygon([(tip+6,y),(tip+13,y+10),(x+13,63),(x+6,63)],2)
                d.line([(tip+1,y+10),(tip+6,y),(tip+11,y+9)],3,2)
                d.line((tip+6,y+4,x+6,54),3)
        # Low mine shaft with tapered supports and riveted lintel.
        d = canvas(38,3,4)
        d.rectangle((3,14,44,63),1)
        d.rectangle((10,22,37,63),0)
        for x in (3,38):
            d.rectangle((x,16,x+6,63),2,1)
            d.line((x+1,16,x+1,62),3)
        d.rectangle((0,10,47,20),2,1)
        for x in (5,40):
            d.ellipse((x,13,x+3,16),3)
        d.polygon([(17,31),(30,41),(17,51)],3)
        d = canvas(6)
        for x in (0,6,10):
            d.polygon([(x,15),(x+2,6+x%4),(x+5,15)],2,1)
        d = canvas(9)
        for x,y in ((1,7),(6,5),(10,8)):
            d.ellipse((x,y,x+4,y+4),2,1)
        for x in (2,10):
            d.ellipse((x,12,x+3,15),2,1)
        d.polygon([(0,8),(15,8),(12,13),(3,13)],2,1)
        d.line((1,9,14,9),3)
    elif level == REEF:
        # Schools of fish, air bubbles and giant swaying kelp.
        d = canvas(10,4,3)
        for x,y in [(2,20),(20,9),(27,30),(42,15)]:
            d.polygon([(x,y),(x+6,y+3),(x,y+8)],1)
            d.ellipse((x+4,y,x+16,y+8),1)
            d.line((x+7,y+1,x+12,y+1),2)
            d.point((x+13,y+3),3)
        # A porthole hatch into the dry chamber.
        d = canvas(38,3,4)
        d.rounded_rectangle((1,5,46,75),18,1)
        d.rounded_rectangle((5,9,42,72),15,2)
        d.ellipse((10,14,37,41),3,1,2)
        d.ellipse((14,18,33,37),0,1)
        d.line((18,25,22,21),3,2)
        for x in (8,37):
            for y in (40,50,60):
                d.ellipse((x,y,x+2,y+2),1)
        d.rectangle((14,48,33,51),1)
        d = canvas(7)
        for x,y,r in ((2,10,4),(7,1,7)):
            d.ellipse((x,y,x+r,y+r),outline=2)
            d.point((x+2,y+1),3)
        d = canvas(22,4,4)
        for x,h in [(9,32),(26,5),(43,19),(53,38)]:
            for y in range(63,max(11,h),-9):
                sign = 1 if (63-y)%18 else -1
                d.polygon([(x,y),(x+8*sign,y-4),(x+9*sign,y-12),(x,y-7)],2,1)
                d.line((x,y,x+6*sign,y-8),3)
            d.line((x,63,x,h),1,2)
        d = canvas(6)
        for x,y in [(2,7),(8,3),(13,9)]:
            d.line([(7,15),(x,12),(x,y)],2,3)
            d.ellipse((x-1,y-1,x+1,y+1),3)
        d = canvas(9)
        d.pieslice((0,4,15,18),180,360,2,1)
        d.polygon([(0,11),(15,11),(10,15),(5,15)],2,1)
        for x in (3,7,11):
            d.line((x,7,7,14),1)
            d.point((x,6),3)
        d = canvas(50,6,2)
        for x in range(0,96,16):
            d.arc((x-8,-8,x+8,8),0,180,3,2)
            d.arc((x,-4,x+16,12),0,180,2,2)
            d.polygon([(x,10),(x+7,10),(x-4,31)],1)
    elif level in KEEPS:
        # A window, a hanging standard and a portcullis.
        d = canvas(22,4,4)
        d.rounded_rectangle((11,0,52,81),20,1)
        d.rounded_rectangle((16,5,47,79),16,2)
        d.rounded_rectangle((20,10,43,82),12,1)
        for x in range(22,44,8):
            d.line((x,24,x,63),2,2)
        for y in (28,46):
            d.rectangle((16,y,47,y+2),2)
        if level == 2:
            for y in (14,32,50):
                d.polygon([(31,y),(38,y+4),(38,y+11),(31,y+15),(24,y+11),(24,y+4)],3,1)
        elif level == 5:
            for x in (23,31,39):
                d.polygon([(x-4,16),(x+3,16),(x,35 if x==31 else 26)],3)
        else:
            for x in range(20,43,5):
                d.polygon([(x,63),(x+3,42+x%9),(x+5,63)],3)
        d = canvas(10,4,3)
        d.rectangle((8,2,55,5),2,1)
        for x in (7,52):
            d.ellipse((x,0,x+5,6),3,1)
        d.polygon([(18,5),(45,5),(45,46),(32,37),(18,46)],2,1)
        d.line((21,6,21,39),3)
        d.line((42,6,42,39),3)
        if level == 5:
            for x,y in ((7,0),(0,8),(6,6),(6,-6)):
                d.line((32-x,21-y,32+x,21+y),3,2)
        elif level == 2:
            d.polygon([(32,12),(40,17),(40,26),(32,31),(24,26),(24,17)],3,1)
        else:
            d.polygon([(24,16),(29,21),(32,12),(36,21),(40,16),(38,29),(26,29)],3,1)
        d = canvas(38,3,4)
        d.rounded_rectangle((0,1,47,87),23,2,1,2)
        d.rounded_rectangle((6,8,41,85),17,1)
        d.rounded_rectangle((10,12,37,78),13,0)
        for x in range(11,38,6):
            d.polygon([(x,13),(x+5,13),(x+2,32)],2)
        d.polygon([(18,37),(30,45),(18,53)],3)
        d = canvas(6)
        d.rectangle((6,9,9,15),1)
        d.polygon([(3,9),(7,1),(8,6),(12,4),(11,11),(5,11)],2)
        d.polygon([(6,10),(8,6),(10,10)],3)
        d = canvas(9)
        d.rectangle((0,12,15,15),1)
        d.rectangle((3,6,12,15),1)
        d.line((4,6,11,6),2)
    else:
        return tiles

    if level in MINES + KEEPS + (REEF,):
        terrain(level, canvas)
    for slot, image in panels:
        for y in range(0,image.height,16):
            for x in range(0,image.width,16):
                tiles[slot] = image.crop((x,y,x+16,y+16))
                slot += 1
    return tiles


def understory(level, d, canvas):
    """Keep the center of each grove panel clear for the existing trunk."""
    if level == 0:
        for x in (0,44):
            for y in (54,60):
                d.rectangle((x,y,x+19,y+2),1)
            for u in (x+2,x+12):
                d.polygon([(u,63),(u,51),(u+3,48),(u+6,51),(u+6,63)],2,1)
                d.line((u+1,52,u+1,61),3)
                d.point([(u+3,55),(u+3,61)],1)
        d = canvas(9)
        d.line([(9,15),(7,13),(7,8)],1,2)
        for x,y in ((1,5),(5,1),(9,5),(5,9)):
            d.ellipse((x,y,x+5,y+5),2,1)
            d.line((x+2,y+1,x+3,y+1),3)
    elif level == 3:
        for x,y in ((10,42),(52,36)):
            d.rectangle((x-1,y+13,x+2,63),1)
            for row in (y+10,y+5,y):
                d.polygon([(x-9,row+9),(x,row),(x+9,row+9)],1)
                d.line([(x-5,row+6),(x,row+1),(x+5,row+6)],2,2)
                d.line((x-2,row+3,x,row+1),3)
    else:
        for x,y in ((9,55),(49,59),(57,54)):
            d.rectangle((x-2,y,x+2,63),2,1)
            d.pieslice((x-6,y-6,x+6,y+6),180,360,2,1)
            d.rectangle((x-2,y-4,x,y-3),3)
            d.point((x+3,y-2),3)


def terrain(level, canvas):
    for slot in (1,2):
        d = canvas(slot, fill=1)
        if level in KEEPS:
            for y in (1,9):
                for x in range(-8 if y==9 else 0,16,16):
                    d.rounded_rectangle((x,y,x+14,y+6),1,2)
                    d.line((x+2,y,x+12,y),3 if level==5 else 2)
                    d.line((x+2,y+6,x+12,y+6),1)
        else:
            for x,y in [(2,4),(11,2),(7,11),(0,13)]:
                d.polygon([(x,y),(x+3,y-1),(x+4,y+2),(x,y+3)],2)
        if slot==1:
            d.rectangle((0,0,15,4),2)
            d.line((0,0,15,0),3,2)
            if level==REEF:
                for x in (0,6,11):
                    d.ellipse((x,1,x+5,6),3)
    if level in KEEPS:
        d = canvas(5)
        d.rounded_rectangle((0,0,15,15),2,2,1)
        d.rectangle((2,2,13,12),outline=3)
        d.polygon([(7,4),(11,7),(7,11),(4,7)],1)
    if level in KEEPS:
        # Upper galleries, separate from the solid masonry.
        d = canvas(51,5,2)
        for x in range(0,80,16):
            d.rectangle((x,0,x+14,5),1)
            d.line((x,6,x+15,6),2)
        for x in (0,64):
            d.polygon([(x,7),(x+15,7),(x+8,24)],1)
            d.line((x+4,11,x+11,11),2)
        if level == 5:
            for x in range(16,64,8):
                d.polygon([(x,7),(x+6,7),(x+1,12+x%13)],2)
    # A strip at the bottom of the pits. The scrolling map repeats it.
    if level != REEF:
        d = canvas(50)
        d.rectangle((0,6,15,15),1)
        for x in (-4,4,12):
            d.ellipse((x,3,x+8,10),2)
            d.line((x+2,4,x+6,4),3)


def swimmer(pose):
    image = Image.new('L', (16,16))
    d = ImageDraw.Draw(image)
    for x in (2,6,10,13):
        dx = 1 if (x+pose)%2 else -1
        d.line([(x,8),(x-dx,11),(x+dx,14)],3,2)
    d.rounded_rectangle((1,1+pose,14,10),5,2,1)
    d.rectangle((1,7,14,10),2,1)
    d.line((4,3+pose,7,3+pose),3)
    for x in (5,10):
        d.line((x,5+pose,x,8),1,2)
    return image


def ember(pose):
    image = Image.new('L', (16,16))
    d = ImageDraw.Draw(image)
    d.ellipse((1,4,14,15),2,1)
    tip = 8 if pose else 4
    d.polygon([(1,9),(1,3),(5,7),(tip,0),(10,6),(14,3),(14,10)],2,1)
    d.polygon([(4,12),(7,5),(8,10),(11,8),(10,13),(7,14)],3)
    return image
