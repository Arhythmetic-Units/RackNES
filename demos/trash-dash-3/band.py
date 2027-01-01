"""The Midnight Crew's MMC3 sprite pages. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from itertools import combinations
from PIL import Image, ImageDraw
import art
from tiles import tile


def fox(n,pose):
    # Pointed ears and a white bib leave the eyes clear of the cheek
    # tufts. The first eight rows are shared by both street expressions.
    ears=[
        '.11..........11.',
        '.121........121.',
        '.1321......1231.',
        '.13321111112331.',
        '.12322222222321.',
        '.12222222222221.',
        '..122222222221..',
        '.12222222222221.',
    ]
    if n==3:
        # Zip Tie's ears sweep back around a pale lightning blaze.
        ears=[
            '11............11',
            '121..........121',
            '1231111111111321',
            '.12322223322321.',
            '.12322233222321.',
            '..122233332221..',
            '..122222322221..',
            '.12222232222221.',
        ]
    else:
        # A little crimped bottle cap between Pop Top's ears.
        ears[1:5]=[
            '.121..1111..121.',
            '.13211332211231.',
            '.13312222221331.',
            '.12321111112321.',
        ]
    cheeks=[
        '1122312222312211',
        '1322112222112231',
        '1332222332222331',
        '.13333311333331.',
        '..113133331311..',
        '...1331111331...',
        '....12233221....',
        '.....111111.....',
    ]
    if pose==2:
        cheeks=[
            '1122223122221311',
            '1322221122221111',
            '1332222233322231',
            '.13333333113331.',
            '..113331333331..',
            '...1333311131...',
            '....12223321....',
            '.....111111.....',
        ]
    elif pose==1:
        cheeks[:3]=[
            '1122212222122211',
            '1322121221212231',
            '1332222332222331',
        ]
    return art.grid(ears+cheeks)


def head(n,pose):
    if n in (1,3):
        return fox(n,pose)
    im=art.raccoon(int(pose==2)).crop((0,0,16,16))
    if n==2:
        # Lint wears a daisy over the near ear even in her glide.
        im.paste(art.grid([
            '..131..',
            '.13331.',
            '1332331',
            '.13231.',
            '..131..',
        ]),(0,0))
    return im


def jacket(n,pose):
    if n==2 and pose>=2:
        return art.raccoon(pose-1).crop((0,16,16,24))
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
        elif n==1:  # Pop Top cups both paws under his chin.
            for x in (2,10):
                d.rounded_rectangle((x,2-pose*2,x+3,5-pose*2),1,1)
                d.line((x+1,3-pose*2,x+2,3-pose*2),3)
        elif n==2:  # Oversized sleeves sway out.
            for x in (2-pose,10+pose):
                d.rounded_rectangle((x,pose,x+3,5-pose),1,2,1)
                d.line((x+1,4-pose,x+2,4-pose),3)
        else:  # Zip Tie leans into the next sprint.
            d.line((1,3-pose,6,1),1,2)
            d.line((10,3,14,1+pose),1,2)
            d.line((6,0,9,0,7,3),3)
    else:
        for x in (0,12):
            y=(0,0,2,3)[n] if pose==4 else (0 if (x==0)==(pose==2) else 3)
            d.rounded_rectangle((x,y,x+3,y+2),1,3,1)
        if n==1 and pose==4:
            d.rectangle((11,0,14,3),3,1)
        if n==3:
            d.line((0,1,6,1),3)
    return im


def tail(n):
    if n in (0,2):
        return art.tail()
    # A single white tip instead of the raccoons' black rings.
    return art.grid([
        '1.......',
        '11......',
        '131.....',
        '13311...',
        '133331..',
        '1333331.',
        '1233231.',
        '12222221',
        '12222221',
        '.1222221',
        '.1222221',
        '..122221',
        '...12221',
        '....1221',
        '.....111',
        '........',
    ])


def full(n,stride):
    # Spend the bottom of the cheeks on a big round potbelly. The
    # player's feet and collision probes remain in the same places.
    im=Image.new('L',(16,24))
    if n in (0,2):
        # The cheek row shares the eyebrow tiles of the running pose.
        im=art.plump_raccoon(1,True)
        im.paste(head(n,2).crop((0,0,16,13)))
        im.paste(art.grid(['...122333333321.']),(0,13))
        if not stride:
            im.paste(art.plump_raccoon(0,True).crop((0,16,16,24)),(0,16))
        return im
    d=ImageDraw.Draw(im)
    for x,y in (((0,20),(11,22)) if stride else ((3,22),(9,22))):
        d.rectangle((x,y,x+4,y+1),1)
        d.line((x+1,y,x+3,y),3)
    d.ellipse((0,12,15,22),2,1)
    d.ellipse((3,13,13,21),3)
    d.line((8,19,9,19),2)
    d.arc((3,13,13,21),35,130,2)
    im.paste(head(n,2).crop((0,0,16,13)))
    d.line((8,13,10,13),1)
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
