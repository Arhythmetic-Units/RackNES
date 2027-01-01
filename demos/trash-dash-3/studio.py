"""Night skyline, fleet and world quilts. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from random import Random
import art
import visuals
from tiles import glyph, tile

# Sky, architecture, floor and pickups share a backdrop.
PALETTES = [
    (3, 2,17,48, 1,20,39, 15,21,55, 6,39,56),
    (15, 3,20,54, 2,28,44, 6,22,55, 5,37,56),
    (1, 2,17,49, 12,28,43, 15,25,57, 6,39,56),
    (12, 1,18,50, 3,21,54, 15,24,55, 6,39,56),
    (18, 2,34,48, 1,17,49, 3,20,53, 6,39,56),
    (2, 1,33,48, 12,28,49, 15,18,50, 6,39,56),
    (12, 1,26,57, 11,25,42, 15,24,56, 6,39,55),
    (6, 5,22,55, 15,23,39, 15,19,52, 7,39,56),
]


def palette(w, ship):
    bg,*colors = PALETTES[w]
    if ship:
        bg = 15
        colors[6:9] = [2, 17+w, 48]
    return bytes(c for j in range(4) for c in [bg,*colors[j*3:j*3+3]])


def cut(im,size=8):
    return [im.crop((x,y,x+size,y+size)) for y in range(0,im.height,size)
            for x in range(0,im.width,size)]


def truck(frame,world):
    im=Image.new('L',(96,32))
    d=ImageDraw.Draw(im)
    for x in range(12,80,15):
        d.line((x,10,x+4,18),2)
        d.ellipse((x-6,frame,x+6,12+frame),2,1)
        d.arc((x-4,2+frame,x+4,10+frame),180,265,3,2)
    d.polygon([(6,13),(69,13),(69,26),(14,26)],2,1)
    d.line((9,15,68,15),3)
    d.line((14,23,68,23),1)
    d.polygon([(70,10),(83,10),(90,20),(95,20),(95,26),(70,26)],3,1)
    d.polygon([(73,12),(81,12),(86,18),(73,18)],1)
    for x in (21,33,76):
        d.ellipse((x,23,x+8,31),1)
        d.ellipse((x+2,25,x+6,29),3,2)
    for x in range(15,64,7):
        d.line((x,21,x+4,17),1,2)
    d.rectangle((42,14,51,23),1)
    im.paste(glyph(str(world+1)),(43,15))
    d.line((3,11,3,25),2)
    d.line((0,13+frame*4,6,23-frame*4),3,2)
    return im


def scenery(w,ship,frame):
    tiles=art.metatiles(w%3)
    moon=Image.new('L',(64,48))
    d=ImageDraw.Draw(moon)
    d.ellipse((11,3,53,45),2,1)
    d.ellipse((14,4,52,42),3)
    for x,y in [(21,17),(27,12),(42,30)]:
        d.ellipse((x,y,x+4,y+4),2)
    for x,y in [(0,27),(34,34)]:
        d.rounded_rectangle((x,y,x+29,y+4),2,2)
        d.line((x+5,y+2,x+24,y+2),1)
    tiles[10:22]=cut(moon,16)
    city=Image.new('L',(64,64))
    d=ImageDraw.Draw(city)
    for x in range(0,64,16):
        y=8+((x//4+w*3)%7)*4
        d.rectangle((x,y,x+15,63),1)
        d.rectangle((x+4,y-5,x+12,y),1)
        d.line((x,y,x+15,y),2)
        for yy in range(y+5,64,9):
            for xx in (x+3,x+9):
                d.rectangle((xx,yy,xx+2,yy+4),3 if (xx+yy+w+frame)%6==0 else 2)
    if w in (2,6) and not ship:
        for x in (8,36,52):
            d.line((x,63,x,21),2,3)
            for y in range(24,56,9):
                d.ellipse((x-7,y,x,y+6),2,1)
                d.ellipse((x,y-5,x+8,y+2),3,1)
    if ship:
        d.rectangle((0,0,63,63),1)
        d.rectangle((0,0,63,4),2)
        for x in (0,32):
            d.ellipse((x+3,12,x+29,38),2,3,2)
            d.ellipse((x+7,16,x+25,34),1,3)
            d.arc((x+10,19,x+23,30),180,275,2,3)
            d.line((x,44,x+31,44),2)
            d.line((x+5,60,x+13,50),3 if frame else 2,4)
            d.line((x+20,60,x+28,50),2 if frame else 3,4)
    elif w==1:
        for x in range(0,64,8):
            d.polygon([(x,30),(x+7,30),(x+7,43),(x+4,47),(x,43)],2+(x//8)%2,1)
        d.rectangle((4,51,59,60),1,2)
        for x in range(8,58,9):
            d.rectangle((x,54,x+3,57),3 if frame else 2)
    elif w==4:
        d.polygon([(0,30),(28,3),(63,11),(35,42)],3,1)
        d.line([(0,30),(63,11),(17,36),(17,49),(27,39)],1,2)
    elif w==5:
        for x in range(0,64,8):
            d.polygon([(x,30),(x+7,30),(x+3,46+x%5)],3,2)
    elif w==3:
        d.rounded_rectangle((7,4,55,62),6,2,1,3)
        d.rectangle((3,8,59,15),3,1)
        for x in (16,30,44):
            d.line((x,24,x,54),1,4)
    elif w==7:
        for x in (4,24,44):
            d.rectangle((x,6,x+12,59),1)
            for y in (9,19,29,39,49):
                d.rectangle((x,y,x+12,y+4),2)
            d.ellipse((x+frame*3,0,x+8+frame*3,6),2)
    tiles[22:38]=cut(city,16)
    tiles[50:62]=cut(truck(frame,w),16)
    for j in (1,2,5):
        t=tiles[j]
        d=ImageDraw.Draw(t)
        if ship or j==5:
            d.rectangle((0,0,15,15),2,1)
            d.rectangle((1,1,14,2),3)
            for x in (3,12):
                d.ellipse((x-1,6,x+1,8),1)
                d.point((x,6),3)
            d.line((1,13,14,13),1)
        elif w in (0,1,3,5,7):
            d.rectangle((0,0,15,15),1)
            for y in (0,8):
                d.rectangle((1+(y//2),y+1,13,y+6),2)
                d.line((3,y+2,8,y+2),1)
            if j==1:
                d.rectangle((0,0,15,3),3)
                for x in range(0,16,8):
                    d.polygon([(x,4),(x+7,4),(x+4,8)],3 if w==5 else 2)
    # The exit is a lit lift with a chevron on its doors.
    lift=Image.new('L',(48,64))
    d=ImageDraw.Draw(lift)
    d.rounded_rectangle((0,0,47,68),6,1)
    d.rectangle((4,5,43,11),2)
    d.rectangle((7,15,40,63),3)
    d.rectangle((10,18,37,63),2)
    d.line((23,18,23,63),1,2)
    d.line([(17,27),(29,37),(17,47)],3,4)
    for x in range(8,42,8):
        d.rectangle((x,7,x+3,9),3 if frame else 1)
    tiles[38:50]=cut(lift,16)
    for j in (6,9):
        d=ImageDraw.Draw(tiles[j])
        d.rectangle((0,0,15,15),0)
        if w==0 and not ship:
            d.line((0,2,15,2),2)
            d.polygon([(2,3),(12,3),(14,12+frame),(4,13)],3 if j==9 else 2)
            d.line((5,5,7,11),1)
        else:
            d.rectangle((3,5,12,15),1)
            d.rectangle((2,4,13,6),2)
            d.line((5,8,5,13),3)
            d.line((9,8,9,13),2)
    return b''.join(tile(t) for im in tiles for t in cut(im))


def screen(title, index, streets):
    canvas=Image.new('L',(256,240))
    d=ImageDraw.Draw(canvas)
    def text(y,label,size=1,x=None):
        x=(256-len(label)*8*size)//2 if x is None else x
        for c in label:
            canvas.paste(glyph(c).resize((8*size,8*size),0),(x,y))
            x+=8*size
    for y in (8,229):
        d.line((16,y,239,y),2)
    if index<8:
        text(16,str(index+1)+'  '+title)
        for x in range(24,240,16):
            d.line((x,32,x+6,32),1)
        for x in range(16,238,24):
            d.line((x,122,x+8,122),1)
        text(192,'B   DOCK')
        text(200,'A ENTER   START CREW')
        text(216,'L R ROAD    U D DISTRICT')
        rng=Random(index)
        for i in range(12):
            x,y=8*rng.randint(2,29)+4,8*rng.randint(4,19)+4
            d.line((x-1,y,x+1,y),1)
            d.line((x,y-1,x,y+1),1)
        for s in streets:
            if s.world!=index:
                continue
            for prev in s.requires:
                if prev<99:
                    parent=streets[prev]
                    d.line((parent.x,parent.y,s.x,s.y),2,2)
        for s in streets:
            if s.world!=index:
                continue
            x,y=s.x,s.y
            d.rounded_rectangle((x-9,y-9,x+9,y+9),5,1,3 if s.goal else 2)
            label=s.id if len(s.id)<3 else s.id[0]
            text(y-4,label,1,x-4*len(label))
        d.line((18,166,237,166),1)
    elif index==8:
        text(16,'ARHYTHMETIC UNITS')
        text(40,'TRASH DASH',3)
        for x in (16,144):
            canvas.paste(truck(0,0),(x,80))
        text(78,'3',4)
        text(120,'THE MIDNIGHT PICKUP')
        text(176,'START  PLAY     B  JUKEBOX')
        text(208,'SELECT  1P   2P')
    elif index==9:
        text(24,'CHOOSE CREW',2)
        for r in range(4):
            d.line((20,82+32*r,232,82+32*r),1)
        for n,name in enumerate(('GRAY','CINNAMON','PETAL','RIVET')):
            text(65+n*32,name,1,72)
            text(65+n*32,('BALANCE','JUMP','FLOAT','SPEED')[n],1,160)
        text(180,'SELECT  BEAT SHIELD',1,32)
        text(200,'PAD TO PICK   A READY')
        text(216,'START GO      B BACK')
    elif index==10:
        text(32,'JUKEBOX',3)
        for x in range(32,224,8):
            y=112-4*(1+(x//8*5)%5)
            d.rectangle((x,y,x+4,112),2)
        text(76,'THE MIDNIGHT PICKUP')
        text(184,'LEFT RIGHT   UP DOWN 10')
        text(208,'A REPLAY    B BACK')
    else:
        text(24,'FULL PARADE' if index==12 else 'FIRST LIGHT',2)
        canvas.paste(truck(1,7),(80,72))
        text(128,'THE BAND IS HOME')
        text(176,'ALL FLOATS REPAIRED' if index==12 else 'FIND ALL EIGHT FLOATS')
        text(208,'START  RETURN TO CITY')
    tiles=[tile(glyph(chr(i))) for i in range(96)]
    data=bytearray()
    for t in cut(canvas):
        v=tile(t)
        if v not in tiles:
            tiles.append(v)
        data.append(tiles.index(v))
    for y in range(0,16,2):
        for x in range(0,16,2):
            def color(a,b):
                if index<8:
                    return (index+a//5+b//4)%3+1 if 2<=b<=9 else 0
                return (b//2)%4
            data.append(sum(color(x+i,y+j)<<(2*i+4*j) for i in range(2) for j in range(2)))
    return data,b''.join(tiles).ljust(4096,b'\0')


def captains(chrrom):
    # The upper 32 tiles hold two four-by-four poses for each captain.
    for w,kind in enumerate((1,0,2,0,1,2,0,1)):
        start=(248+w)*1024
        chrrom[start:start+512]=chrrom[40*1024:40*1024+512]
        for pose in (0,1):
            im=Image.new('L',(32,32))
            d=ImageDraw.Draw(im)
            for x in (7,19):
                d.rounded_rectangle((x,24,x+6,31),2,3,1)
            d.ellipse((5,7,29,29),2,1,2)
            if w in (0,4,7):
                for x in (1,23):
                    d.polygon([(x,17),(x+6,11 if pose else 3),(x+8,23),(x+1,25)],3,1)
                if w==4:
                    for x in (6,25):
                        d.ellipse((x-4,8,x+4,18),3,1)
                        d.ellipse((x-2,10,x+2,16),2)
                d.ellipse((6,3,25,20),3 if w==0 else 2,1,2)
                d.polygon([(9,13),(0,17),(13,19)],2,1)
            elif w in (2,6):
                for x in (1,23):
                    y=0 if pose else 7
                    d.line((x+4,22,x+4,y+5),1,3)
                    d.polygon([(x,y),(x+4,y+4),(x+8,y),(x+8,y+10),(x,y+10)],3,1)
                d.rectangle((10,7,21,18),2,1)
            else:
                for x in (6,20):
                    d.ellipse((x,2,x+8,12),2,1,2)
                    d.ellipse((x+3,5,x+5,9),3)
                d.ellipse((4,7,27,24),2,1)
                d.ellipse((2,15,19,24),3,1)
                d.ellipse((4,15,9,18),1)
                if w==5:
                    d.polygon([(21,23),(31,19),(28,30),(19,29)],3,1)
                if w==1:
                    d.rectangle((1,24,30,28),3,1)
                if w==3:
                    d.arc((19,6,31,30),270,100,3,2)
            for x in (10,17):
                d.ellipse((x-2,8,x+4,15),1)
                d.rectangle((x,10,x+1,12),3)
            if pose:
                d.line((7,7,16,10,23,6),1,2)
            if w==7:
                d.polygon([(8,6),(6,0),(12,4),(15,0),(18,4),(24,0),(22,6)],3,1)
            pos=start+512+pose*256
            chrrom[pos:pos+256]=b''.join(tile(t) for t in cut(im))


def costumes(chrrom):
    # Each district replaces the four compact critter slots. Keep HUD
    # glyphs in the first half of every page.
    for w in range(8):
        start=1024*(8+w)
        chrrom[start:start+1024]=chrrom[40*1024:41*1024]
        for i in range(4):
            for pose in (0,1):
                im=Image.new('L',(16,16))
                d=ImageDraw.Draw(im)
                y=3+pose
                d.rounded_rectangle((2,y,13,13),4,2,1)
                for x in (3,9):
                    d.rectangle((x+pose,13,x+3+pose,15),1)
                if i==1:
                    for x in (0,12):
                        d.polygon([(x,2+pose*6),(x+4,6),(x+3,11),(x,9)],3,1)
                if i==3:
                    for x in (2,7,11):
                        d.polygon([(x,7),(x+1,pose*4),(x+3,7)],3,1)
                elif w==0:
                    d.polygon([(3,8),(2,1),(6,4),(11,2),(12,7)],2,1)
                    d.line((3,4,10,4),3)
                elif w in (1,3,7):
                    d.rectangle((2,2,13,5),2,1)
                    d.line((3,3,11,3),3)
                    if w==7:
                        d.line((8,2,12,0),1,2)
                elif w in (2,6):
                    d.line((4,6,2,1),1,2)
                    d.line((11,6,13,1),1,2)
                elif w==4:
                    d.polygon([(1,6),(6,0),(14,5)],3,1)
                else:
                    d.ellipse((3,0,12,7),3,1)
                d.rectangle((3,6,12,10),1)
                for x in (5,9):
                    d.rectangle((x,7,x+1,9),3)
                if i==2:
                    d.rectangle((0,10,5,13),2,1)
                pos=start+512+128*i+64*pose
                chrrom[pos:pos+64]=b''.join(tile(t) for t in cut(im))
