"""The Midnight Crew's MMC3 sprite pages. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from itertools import combinations
from PIL import Image, ImageDraw
import art
from tiles import tile


def head(n,pose):
    # Share the first game's mask and turned cheek with Crumbs.
    if n==0:
        return art.raccoon(int(pose==2)).crop((0,0,16,16))
    im=Image.new('L',(16,16))
    d=ImageDraw.Draw(im)
    active=pose==1
    look=int(pose==2)
    for x in (1,10):
        d.polygon([(x,7),(x,1),(x+2,0),(x+5,5),(x+5,7)],2,1)
        d.point((x+2,3),3)
    d.ellipse((0,3,15,15),2,1)
    d.polygon([(1,10),(7,7),(14,10),(12,13),(9,14),(6,14),(3,13)],3)
    for x in (5+look,10+look):
        d.ellipse((x-3,6,x+3,11),1)
        if n==3:
            d.line((x-2,7,x+2,7),2)
            d.line((x+active,8,x-1+active,9),3)
        elif active and n!=2:
            d.line([(x-1,9),(x,8),(x+1,9)],3)
        else:
            d.rectangle((x,7,x+1,9),3)
            d.point((x+1,9),1)
    d.line((7+look,11,8+look,11),1)
    d.point((8+look,12),1)
    if n==1:
        d.pieslice((2,0,13,9),180,360,2,1)
        d.rectangle((0,4,12,5),1)
        d.line((1,4,10,4),3)
        d.point((8,2),3)
    elif n==2:
        for x,y in ((1,4),(3,2),(5,4),(3,6)):
            d.ellipse((x-1,y-1,x+1,y+1),3)
        d.rectangle((3,4,4,5),1)
        if active:
            d.point((14,2),3)
            d.point((13,4),3)
    else:
        d.polygon([(8,0),(11,0),(8,3),(10,3),(6,6),(7,4),(5,4)],3)
        d.line((2,6,14,6),1)
    return im


def jacket(n,pose):
    im=Image.new('L',(16,8))
    d=ImageDraw.Draw(im)
    # Alternate planted and extended feet. Zip Tie kicks further back.
    legs=(((4,6),(9,6)),((4,6),(9,6)),((0 if n==3 else 1,4),(11,6)),
          ((5,6),(8,4)),((2,4),(10,5)))[pose]
    for x,y in legs:
        d.rectangle((x,y,x+4,y+1),1)
        d.line((x+1,y,x+3,y),3)
    d.rounded_rectangle((3,0,12,5),2,2,1)
    d.line((7,1,7,4),3)
    if pose==4 and n==1:
        d.rectangle((1,0,4,2),3,1)
        d.line((10,4,14,6),1,2)
    if pose<2:
        if n==0:  # Spin a cookie, then take a bite.
            x,y=(9,0) if pose else (10,2)
            d.ellipse((x,y,x+5,y+5),3,1)
            d.point((x+2,y+2),1)
            d.point((x+4,y+3),1)
        elif n==1:  # Trade strokes on a can.
            d.rectangle((5,2,10,5),1,3)
            for x,k in ((1,pose),(14,1-pose)):
                d.line((x,3*k,6 if x==1 else 9,2),3)
        elif n==2:  # Oversized sleeves sway out.
            for x in (2-pose,10+pose):
                d.rounded_rectangle((x,pose,x+3,5-pose),1,2,1)
                d.line((x+1,4-pose,x+2,4-pose),3)
        else:  # Patch cable and spark.
            d.arc((2,0,11,5),0,180,3)
            d.rectangle((10,1,13,3),1)
            if pose:
                d.line((14,0,14,3),3)
                d.line((13,1,15,1),3)
    else:
        for x in (0,12):
            y=(0,0,2,3)[n] if pose==4 else (0 if (x==0)==(pose==2) else 3)
            d.rounded_rectangle((x,y,x+3,y+2),1,3,1)
        if n==2 and pose==4:
            d.line((0,1,15,1),3,2)
        if n==1 and pose==4:
            d.rectangle((11,0,14,3),3,1)
        if n==3:
            d.line((0,1,6,1),3)
    return im


def tail(n):
    im=Image.new('L',(8,16))
    d=ImageDraw.Draw(im)
    d.polygon([(0,2),(2,0),(5,0),(7,3),(6,8),(7,14),(4,13),(1,9)],2,1)
    for y in ((3,7),(2,5,8),(4,9),(2,6,10))[n]:
        end=y+(2 if n==3 else 0)
        d.line((1,y,6,end),3,2)
        d.line((1,y+2,6,end+2),1)
    if n==2:
        d.ellipse((0,0,6,4),3,1)
    return im


def full(n,stride):
    # Spend the bottom of the cheeks on a big round potbelly. The
    # player's feet and collision probes remain in the same places.
    im=Image.new('L',(16,24))
    if n==0:
        # The cheek row shares the eyebrow tiles of the running pose.
        im=art.plump_raccoon(1,True)
        im.paste(head(0,2).crop((0,0,16,13)))
        im.paste(art.grid(['...122333333321.']),(0,13))
        if not stride:
            im.paste(art.plump_raccoon(0,True).crop((0,16,16,24)),(0,16))
        return im
    im.paste(head(n,2))
    d=ImageDraw.Draw(im)
    d.rectangle((0,12,15,23),0)
    for x,y in (((0,20),(11,22)) if stride else ((3,22),(9,22))):
        d.rectangle((x,y,x+4,y+1),1)
        d.line((x+1,y,x+3,y),3)
    d.ellipse((0,10,15,22),2,1)
    d.ellipse((3,13,13,21),3)
    d.line((8,19,9,19),2)
    d.arc((3,13,13,21),35,130,2)
    d.line((5,13,10,13),1)
    d.polygon([(2,10),(6,11),(9,10),(14,10),(12,12),(8,13),(4,12)],3)
    d.line((8,11,10,11),1)
    d.point((9,12),1)
    for x,y in ((0,16+2*stride),(12,18-2*stride)):
        d.rounded_rectangle((x,y,x+3,y+2),1,1)
        d.line((x+1,y+1,x+2,y+1),3)
    return im


def pack(frames):
    return b''.join(tile(im.crop((x,y,x+8,y+8))) for im in frames
                    for y in range(0,im.height,8) for x in range(0,im.width,8))


def runner(n):
    # Offsets 0/2 hold fat strides, 4/6 alternate cheeks. The walking
    # head at 8 and feet at 16/18 are also used on the district maps.
    frames=[full(n,i).crop((0,16,16,24)) for i in range(2)]
    frames.extend([head(n,1).crop((0,8,16,16)),full(n,0).crop((0,8,16,16)),head(n,2)])
    return pack(frames+[jacket(n,i) for i in range(5)]+[tail(n)])


def install(rom):
    # Each pair uses 48 tiles. Keep the street enemies at both ends.
    # The endings bring all four runners together. Store their two
    # six-tile poses consecutively, independent of either player's pick.
    quartet=bytearray()
    for n in range(4):
        for pose in range(2):
            quartet.extend(pack([head(n,pose),jacket(n,4 if pose else 0)]))
    assert len(quartet)==48*16
    assert not any(rom[91*1024:92*1024])
    rom[91*1024:92*1024]=quartet.ljust(1024,b'\0')
    pages={}
    for (a,b),bank in zip(combinations(range(4),2),(27,31,39,47,51,55)):
        page=bytearray(rom[5120:6144])
        for n,start in ((a,4),(b,32)):
            data=runner(n)
            assert len(data)==24*16
            page[start*16:(start+24)*16]=data
        pos=bank*1024
        assert not any(rom[pos:pos+1024])
        rom[pos:pos+1024]=page
        pages[a,b]=pages[b,a]=bank
    for n in range(4):
        pages[n,n]=pages[n,(n+1)%4]
    return bytes(pages[a,b] for a in range(4) for b in range(4))
