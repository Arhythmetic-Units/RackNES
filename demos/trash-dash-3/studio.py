"""Night skyline, fleet and world quilts. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
import art
import goals
import visuals
from menutype import typeface, lettering, action, rule, tracks, transport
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


def pennants(frame,world):
    im=Image.new('L',(96,32))
    d=ImageDraw.Draw(im)
    d.line((0,1,23,6,48,8,72,6,95,1),1,2)
    for j in range(7):
        x=6+13*j
        y=8-2*abs(j-3)
        u=x+(2 if (frame+j)%2 else -2)
        if world==0:
            # Mismatched striped socks, cuff to toe.
            d.polygon([(x,y),(x+7,y),(u+7,y+13),(u-3,y+13),
                       (u-3,y+10),(u,y+9)],2+j%2,1)
            d.line((x+1,y+3,x+6,y+3),3-j%2,2)
            d.line((x+2,y-2,x+2,y+1),3)
        elif world in (1,3,7):
            d.line((x+3,y,u+3,y+4),1)
            d.rounded_rectangle((u,y+4,u+7,y+14),3,2,1)
            d.line((u+2,y+6,u+2,y+11),3,2)
            d.line((u+3,y+15,u+3,y+17),2)
        else:
            d.polygon([(x,y),(x+9,y),(u+3,y+12)],2+j%2,1)
            d.line((x+2,y+2,x+6,y+2),3-j%2)
    return im


def finish_flag(world,claimed):
    # Keep the pole aligned with the checkpoint and with the runner
    # sliding to the bottom. Tile 41 repeats below the pennant.
    im=goals.goal(world,claimed)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,15,32),0)
    d.rectangle((4,6,8,34),1)
    d.line((6,5,6,33),3,2)
    d.ellipse((1,0,11,10),2,1)
    d.rectangle((4,2,6,4),3)
    for y in (9,13):
        d.line((9,y,16,y),1)
    return im


def cargo(world):
    """Crumbs can see what Hoot took before he gets to the captain."""
    im=Image.new('L',(32,16))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,31,15),3,1,2)
    if world==0:
        for x in (6,17):
            d.polygon([(x+3,2),(x+9,2),(x+9,12),(x,12),(x,9),(x+3,8)],2)
            d.line((x+4,4,x+8,4),3)
            d.line((x+1,10,x+2,10),3)
    elif world==1:
        for x in (5,13,21):
            d.ellipse((x,5,x+6,11),2)
            d.point((x+1,7),3)
            d.line((x+3,4,x+6,2),3)
        d.rectangle((4,10,28,13),2,3)
    elif world==2:
        for x in (5,16):
            d.polygon([(x,3),(x+6,3),(x+6,8),(x+10,9),(x+10,12),(x,12)],2)
            d.line((x,3,x+6,3),3)
            d.line((x,12,x+10,12),3)
            d.line((x+1,5,x+1,8),3)
    elif world==3:
        # Two neighbors peering over the side of a crate.
        for x in (4,17):
            d.polygon([(x,2),(x+4,5),(x+7,5),(x+10,2),(x+10,11),(x,11)],2)
            for u in (x+2,x+7):
                d.rectangle((u,7,u+1,8),3)
            d.point((x+5,9),1)
        d.line((3,11,28,11),3,2)
    elif world==4:
        d.rectangle((6,3,25,12),3)
        d.line((6,3,15,9,25,3),1)
        d.rectangle((14,8,17,10),2)
    elif world==5:
        d.line((5,11,24,11,27,8,27,6),3,2)
        d.rectangle((4,4,22,6),2)
        for x in (8,18):
            d.line((x,7,x,10),2,2)
    elif world==6:
        for x in (9,15,21):
            d.line((x,8,x,5),2)
            d.ellipse((x-2,2,x+2,6),3)
            d.point((x,4),1)
        d.polygon([(4,8),(27,8),(23,12),(8,12)],2)
        d.line((3,8,28,8),3)
        d.line((17,8,15,10,17,11),1)
    else:
        d.rectangle((6,5,25,11),2)
        d.line((5,4,26,4),3,2)
        for x in (9,20):
            d.rectangle((x,12,x+2,13),3)
            d.line((x+1,7,x+1,10),1)
        d.ellipse((14,7,17,10),3)
    return im


def manifest(world):
    # The four outer plates can be stamped independently along a road.
    # Use all four in a single sign at the center of the shared arena.
    loads=((0,0,0,0) if world==0 else (1,3,7,0) if world in (1,3,7)
           else (2,4,5,6))
    im=Image.new('L',(96,32))
    for i,w in enumerate(loads):
        im.paste(cargo(w),((i%2)*64,(i//2)*16))
    d=ImageDraw.Draw(im)
    d.rectangle((32,0,63,31),2,1)
    d.polygon([(34,2),(48,7),(61,2),(59,15),(48,20),(36,15)],1)
    for x in (38,49):
        d.ellipse((x,7,x+8,14),3)
        d.rectangle((x+3,9,x+5,13),1)
    d.polygon([(45,15),(50,15),(48,18)],2)
    d.rectangle((32,21,63,30),1)
    lettering(im,32,22,'HOOT')
    return im


def deck(d,w,ship):
    # A straight, bright top always marks a landing. Keep the details
    # inside that edge so neighboring boards join cleanly.
    d.rectangle((0,0,15,15),2,1)
    d.rectangle((1,1,14,2),3)
    if ship or w==7:
        for x in range(-4,16,8):
            d.polygon([(x,11),(x+4,5),(x+7,5),(x+3,11)],1)
        d.line((1,13,14,13),1)
    elif w==1:
        for x in (1,8):
            d.rounded_rectangle((x,3,x+6,11),3,3,1)
        d.rectangle((1,3,14,6),3)
        d.line((4,4,4,7),2,2)
        d.line((11,4,11,7),2,2)
        d.rectangle((1,12,14,14),1)
    elif w==2:
        d.line((1,8,14,8),1)
        for y in (5,11):
            d.line((5,y,9,y),3)
            for x in (2,13):
                d.point((x,y),1)
    elif w==3:
        d.rectangle((1,5,14,13),1)
        for x in (3,7,11):
            d.rectangle((x,6,x+1,11),2)
            d.point((x,6),3)
    elif w==4:
        d.line([(1,13),(7,8),(14,13)],1)
        d.polygon([(1,3),(14,3),(8,10)],3,1)
        d.line((7,9,8,9),2)
    elif w==5:
        d.polygon([(1,3),(14,3),(9,7),(6,5),(3,9)],3)
        d.line((7,12,13,6),3)
        d.line((11,13,14,10),3)
    elif w==6:
        d.rectangle((1,4,14,14),1)
        for x in (1,8):
            d.polygon([(x,5),(x+6,5),(x+6,9),(x+2,13),(x,11)],2)
            d.line((x+1,7,x+3,9),3)
    else:
        for x in (3,12):
            d.ellipse((x-1,6,x+1,8),1)
            d.point((x,6),3)
        d.line((1,13,14,13),1)


def scenery(w,ship,frame):
    tiles=art.metatiles(w%3)
    # Pulse the five-point star in the center of the den platform.
    d=ImageDraw.Draw(tiles[3])
    d.rounded_rectangle((0,0,15,15),3,1,3 if frame else 2)
    d.polygon([(7,1),(10,5),(14,6),(11,10),(12,14),(7,12),
               (3,14),(4,9),(1,6),(6,5)],3 if frame else 2)
    tiles[7]=visuals.cookie()
    if frame:
        ImageDraw.Draw(tiles[7]).line((11,2,14,5),3,2)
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
    tiles[50:62]=cut(manifest(w) if ship else pennants(frame,w),16)
    for j in (1,2,5):
        t=tiles[j]
        d=ImageDraw.Draw(t)
        if j==5:
            deck(d,w,ship)
        elif ship:
            deck(d,0,False)
        elif w in (0,1,3,5,7):
            d.rectangle((0,0,15,15),1)
            for y in (0,8):
                d.rectangle((1+(y//2),y+1,13,y+6),2)
                d.line((3,y+2,8,y+2),1)
            if j==1:
                d.rectangle((0,0,15,3),3)
                for x in range(0,16,8):
                    d.polygon([(x,4),(x+7,4),(x+4,8)],3 if w==5 else 2)
    tiles[38:50]=cut(finish_flag(7 if ship else w,frame),16)
    post=Image.new('L',(16,32))
    d=ImageDraw.Draw(post)
    d.rectangle((4,3,8,31),1)
    d.line((6,4,6,30),3)
    d.ellipse((3,0,10,7),2,1)
    d.point((5,2),3)
    post.paste(goals.checkpoint().crop((0,16,16,32)),(0,16))
    tiles[62:64]=cut(post,16)
    for j in (6,9):
        d=ImageDraw.Draw(tiles[j])
        d.rectangle((0,0,15,15),0)
        if ship and j==9:
            # The top of a runner at the jump limit is scanline 16.
            # Leave the counter band clear between the hanging lamps.
            d.rectangle((0,0,15,6),1)
            d.line((0,7,15,7),2)
            d.rectangle((5,4,10,8),2)
            d.line((6,8,9,8),3)
            d.line((0,15,15,15),1)
            d.line((2+frame*6,15,7+frame*6,15),2)
        elif w==1 and not ship:
            d.rectangle((0,12,15,15),2)
            d.line((0,12,5,11+frame,10,13,15,12),3)
            d.ellipse((5,7-frame*2,8,10-frame*2),3)
        elif w in (4,5) and not ship:
            # Airflow chevrons. Frame two advances toward the tip.
            x=5+frame*3
            for dx in (-4,1):
                points=[(x+dx,4),(x+dx+4,8),(x+dx,12)]
                if j==6:
                    points=[(15-a,b) for a,b in points]
                d.line(points,2 if dx<0 else 3,2)
        elif w==6 and not ship:
            for x,y in ((3,3),(8,10),(13,5)):
                d.ellipse((x-1,y+frame*2,x+1,y+2+frame*2),3)
        elif w==0 and not ship:
            d.line((0,2,15,2),2)
            d.polygon([(2,3),(12,3),(14,12+frame),(4,13)],3 if j==9 else 2)
            d.line((5,5,7,11),1)
        else:
            d.rectangle((3,5,12,15),1)
            d.rectangle((2,4,13,6),2)
            d.line((5,8,5,13),3)
            d.line((9,8,9,13),2)
    return b''.join(tile(t) for im in tiles for t in cut(im))


# Screens 10-12 and the unlit district palette. The two horizons use
# four strips of 16-pixel attribute cells, each with its own window light.
SKIES=bytes([
    15,2,34,48, 15,3,37,55, 15,2,33,49, 15,12,27,57,
    15,1,17,33, 15,2,34,55, 15,4,36,55, 15,6,38,56,
    15,6,22,39, 15,9,42,48, 15,12,44,33, 15,3,36,53,
    15,1,17,48, 15,12,17,49, 15,2,38,55, 15,1,17,60,
])


def screen(index):
    canvas=Image.new('L',(256,240))
    d=ImageDraw.Draw(canvas)
    def text(y,label,size=1,x=None):
        x=(256-len(label)*8*size)//2 if x is None else x
        for c in label:
            canvas.paste(typeface(c).resize((8*size,8*size),0),(x,y))
            x+=8*size
    for y in (8,229):
        d.line((16,y,239,y),2)
    if index==10:
        text(32,'JUKEBOX',3)
        for x in range(32,224,8):
            # Mirror the peaks above the track name.
            column=min((x-32)//8,(216-x)//8)
            height=(1,2,3,2,4,5,3,2,4,3,1,2)[column]
            for i in range(height):
                y=110-4*i
                d.rectangle((x,y,x+4,y+2),3 if i==height-1 else 2)
        for x in (16,216):
            d.rounded_rectangle((x,144,x+23,167),4,1,2)
            d.ellipse((x+3,147,x+20,164),0,2)
            d.ellipse((x+8,152,x+15,159),3,1)
        lettering(canvas,48,72,'The Midnight Pickup')
        rule(canvas,119)
        rule(canvas,139)
        tracks(canvas,184,skip=True)
        transport(canvas,208)
    else:
        text(24,'AFTER RAIN' if index==12 else 'FIRST LIGHT',2)
        # Apartment windows reflected in a broken strip of canal water.
        for i,h in enumerate((3,5,4,6,3,4,2,1,2,4,5,3,6,4,5,3)):
            left=i*16
            roof=104-8*h
            d.rectangle((left,roof,left+15,103),1)
            d.line((left,roof,left+15,roof),2)
            for y in range(roof+3,103,8):
                for u in (left+3,left+10):
                    phase=(u//8+y//8)%3
                    light=2 if index==12 and phase==1 else 0
                    d.rectangle((u,y,u+2,y+3),3 if phase==0 else light)
            for j in range(4):
                u=left+(i*3+j*5)%9
                d.line((u,107+3*j,u+7-j,107+3*j),3-j//2)
        for x in (24,56,168,200):
            d.line((x,56,x,46),2)
            d.line((x-4,49,x+4,49),2)
        d.ellipse((108,50,147,89),3)
        if index==12:
            d.ellipse((116,46,151,81),0)
        else:
            for y in (78,83,88):
                d.line((108,y,147,y),0,2)
        d.line((16,168,239,168),2)
        if index==12:
            text(128,'On the nights I stay in')
            text(176,'Lint still throws that sock')
            text(192,'I throw it back')
        else:
            text(128,'We watched the sun come up')
            text(176,'Raise all eight flags')
            text(192,'Then raid the last truck')
        action(canvas,64,216,'Start','City map')
    # The jukebox writes track names using ASCII tile indices.
    tiles=[tile(glyph(chr(i))) for i in range(96)] if index==10 else []
    data=bytearray()
    for t in cut(canvas):
        v=tile(t)
        if v not in tiles:
            tiles.append(v)
        data.append(tiles.index(v))
    for y in range(0,16,2):
        for x in range(0,16,2):
            def color(a,b):
                if index!=10:
                    return a//4 if 3<=b<=7 else 1
                return (b//2)%4
            data.append(sum(color(x+i,y+j)<<(2*i+4*j) for i in range(2) for j in range(2)))
    return data,b''.join(tiles).ljust(4096,b'\0')


def captains(chrrom):
    import hoot
    # The upper 32 tiles hold two four-by-four poses for each captain.
    for w in range(7):
        start=(248+w)*1024
        chrrom[start:start+512]=chrrom[40*1024:40*1024+512]
        for pose in (0,1):
            im=Image.new('L',(32,32))
            d=ImageDraw.Draw(im)
            for x in (7,19):
                d.rounded_rectangle((x,24,x+6,31),2,3,1)
            d.ellipse((5,7,29,29),2,1,2)
            if w in (0,4):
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
            pos=start+512+pose*256
            chrrom[pos:pos+256]=b''.join(tile(t) for t in cut(im))

    hoot.install(chrrom)


def team_captains(rom):
    # Three columns leave room for both runners and the spring. Use the
    # unused last 1 KiB of six map tilesets, then four spare CHR pages.
    pages=(67,71,75,79,83,87,116,117,118,119)
    for bank,page in zip((*range(248,256),33,34),pages):
        src=bank*1024
        dest=page*1024
        assert not any(rom[dest:dest+1024])
        rom[dest:dest+512]=rom[src:src+512]
        for pose in (0,1):
            im=Image.new('L',(32,32))
            for i in range(16):
                start=src+512+256*pose+16*i
                for y in range(8):
                    for x in range(8):
                        v=sum(((rom[start+y+8*b]>>(7-x))&1)<<b for b in (0,1))
                        im.putpixel((8*(i%4)+x,8*(i//4)+y),v)
            small=im.resize((24,32),Image.Resampling.NEAREST)
            start=dest+512+256*pose
            rom[start:start+192]=b''.join(tile(t) for t in cut(small))
    return bytes(pages)
