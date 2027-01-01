"""Shared NES menu lettering. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from tiles import glyph, tile
from visuals import outlined


# A five-pixel x-height keeps ascenders, descenders and counters distinct
# in the eight scanlines available for each line of map dialogue.
SMALL = dict(zip('abcdefghijklmnopqrstuvwxyz', (
    '2054545478','7f44444438','3844444420','384444447f','3854545418',
    '087e090102','18a4a4a47c','7f04040478','00447d4000','4080847d00',
    '7f10284400','00417f4000','7c04180478','7c04040478','3844444438',
    'fc24242418','18242424fc','7c08040408','4854545424','043f444420',
    '3c4040207c','1c2040201c','3c4030403c','4428102844','1ca0a0a07c',
    '4464544c44')))


def typeface(c):
    if c not in SMALL:
        return glyph(c)
    im=Image.new('L',(8,8))
    for x,bits in enumerate(bytes.fromhex(SMALL[c])):
        for y in range(8):
            if bits & (1<<y):
                im.putpixel((1+x,y),3)
    return im


def lettering(im,x,y,message):
    for c in message:
        im.paste(typeface(c),(x,y))
        x+=8


def keycap(im,x,y,key):
    """An inverted controller label contained within one tile row."""
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x,y,x+8*len(key)-1,y+7),2,3)
    for i,c in enumerate(key):
        mask=typeface(c).point(lambda v:255 if v else 0)
        if key in ('A','B'):
            mask=Image.new('L',(8,8))
            pen=ImageDraw.Draw(mask)
            if key=='A':
                pen.line([(2,6),(2,2),(3,1),(4,1),(5,2),(5,6)],255)
                pen.line((2,4,5,4),255)
            else:
                pen.line([(2,1),(2,6),(4,6),(5,5),(5,4),(4,3),(5,2),(4,1),(2,1)],255)
                pen.line((2,3,4,3),255)
        im.paste(0,(x+8*i,y,x+8*i+8,y+8),mask)


def action(im,x,y,key,label):
    keycap(im,x,y,key)
    lettering(im,x+8*(len(key)+1),y,label)


def rule(im,y,left=16,right=239):
    d=ImageDraw.Draw(im)
    d.line((left,y,right,y),1)
    for x in (left,right-7):
        d.line((x,y,x+7,y),2)


def tracks(im,y,skip=False):
    """Pair the D-pad axes with their jukebox steps."""
    d=ImageDraw.Draw(im)
    axes = ((40,False),(152,True)) if skip else ((88,False),)
    for x,vertical in axes:
        for i in (0,1):
            arrow=Image.new('L',(8,8))
            pen=ImageDraw.Draw(arrow)
            pen.rounded_rectangle((0,0,7,7),2,3)
            pen.polygon([(2,3),(4,1),(4,6),(2,4)],0)
            im.paste(arrow.rotate(180*i-90*vertical),(x+i*8,y))
        lettering(im,x+24,y,'Skip 10' if vertical else 'Track')


def transport(im,y):
    action(im,48,y,'A','Replay')
    action(im,160,y,'B','Back')


def play(im,y):
    action(im,32,y,'Start','Play')
    action(im,144,y,'B','Jukebox')


def control_strip(key,label):
    """Dark backing keeps a row readable against any course palette."""
    strip=Image.new('L',(64,8),1)
    pen=ImageDraw.Draw(strip)
    width=6*len(key)+3
    pen.rounded_rectangle((0,0,width,7),2,2)
    for word,x,ink in ((key,2,1),(label,62-len(label)*6,3)):
        for c in word:
            mask=typeface(c).crop((1,0,7,8)).point(lambda v:255 if v else 0)
            strip.paste(ink,(x,0,x+6,8),mask)
            x+=6
    return strip


def pause_page(rom,bank,names=''):
    """Fit five controller strips and the pause lettering in one R4 page."""
    alphabet=sorted(set('PAUSEDENS'+names)-{' '})
    tiles=[tile(outlined(glyph(c))) for c in alphabet]
    def encode(text):
        return bytes(128+alphabet.index(c) if c!=' ' else 0 for c in text)

    rows=bytearray()
    for key,label in [('Start','Play'),('B','Mute'),('B','Unmute'),
                      ('A','Retry'),('Sel','Title' if names else 'Map')]:
        # Six-pixel advances keep even the longest row within eight sprites.
        strip=control_strip(key,label)
        for x in range(0,64,8):
            rows.append(128+len(tiles))
            tiles.append(tile(strip.crop((x,0,x+8,8))))
    # The pause screen also needs six heading letters, four den letters,
    # four control rows, four tall digits, a slash and an optional crown.
    for i in range(0,len(names),16):
        assert len(names[i:i+16].replace(' ',''))+6+4+32+10 <= 63
    assert len(tiles)<=64
    assert not any(rom[bank*1024:(bank+1)*1024])
    rom[bank*1024:(bank+1)*1024]=b''.join(tiles).ljust(1024,b'\0')
    return rows+encode(' PAUSED '+('  DENS  ' if names else 'DENS    ')+names)
