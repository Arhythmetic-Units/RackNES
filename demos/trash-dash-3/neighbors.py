"""Three inks and a transparent backdrop. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
import art
from tiles import tile, icon

# The two poses share eyes and outlines. Legs, wings and claws express
# motion. A jagged silhouette always means "do not stomp".
def critter(kind,pose,world):
    im=Image.new('L',(16,16))
    d=ImageDraw.Draw(im)
    def feet(y):
        for x in (2+pose,9-pose):
            d.rounded_rectangle((x,y,x+4,15),1,2,1)
    def eyes(y):
        for x in (4,9):
            d.rectangle((x,y,x+2,y+4),3)
            d.rectangle((x,y+1,x+1,y+3),1)
            d.point((x,y+1),3)
        d.point((7,y+4),1)
        d.point((8,y+4),1)
    if kind=='moth':
        for x in (0,10):
            y=1+pose*5
            d.rounded_rectangle((x,y,x+5,y+7),2,3,1)
            d.ellipse((x+1,y+2,x+4,y+5),2)
        d.ellipse((3,4,12,14),2,1)
        d.line((4,11,11,11),1)
        d.line((4,1,7,5,11,1),1)
        eyes(6)
    elif kind=='bat':
        for k in (0,1):
            pts=[(0,2+pose*7),(5,6),(5,14-pose*4),(2,11+pose*3),(0,12+pose*3)]
            d.polygon([(15-x if k else x,y) for x,y in pts],2,1)
        d.polygon([(3,1),(7,4),(9,4),(12,1),(13,10),(10,14),(5,14),(2,10)],2,1)
        eyes(6)
        for x in (6,9):
            d.line((x,11,x,12),3)
    elif kind=='frog':
        feet(12)
        d.ellipse((1,4+pose,14,14),2,1)
        for x in (2,8):
            d.ellipse((x,1+pose,x+5,8+pose),3,1)
            d.rectangle((x+1,3+pose,x+2,5+pose),1)
            d.point((x+1,3+pose),3)
        d.ellipse((4,9,11,13),3)
        d.line((4,8,6,10,9,10,11,8),1)
        if pose:
            d.line((0,10,1,14),1,2)
            d.line((15,10,14,14),1,2)
    elif kind=='crab':
        feet(12)
        d.rounded_rectangle((2,5,13,13),3,2,1)
        for x in (0,11):
            y=1+pose*3
            d.polygon([(x,y),(x+2,y+3),(x+4,y),(x+4,y+6),(x,y+6)],2,1)
        eyes(6)
        d.line((6,11,9,11),3)
    elif kind=='bulb':
        d.ellipse((0,11,7,15),2,1)
        d.ellipse((8,11,15,15),2,1)
        if pose:
            for x in (1,6,11):
                d.polygon([(x,6),(x+1,0),(x+4,6)],3,1)
        else:
            d.ellipse((4,0,11,6),3,1)
        d.ellipse((1,3,14,13),2,1)
        eyes(6)
    elif kind=='thorn':
        feet(12)
        d.polygon([(0,11),(2,7),(1,2),(5,5),(8,0),(10,5),(14,2),
                   (13,7),(15,11),(12,14),(3,14)],2,1)
        d.line((7,4,8,2,9,4),3)
        d.ellipse((2,6+pose,13,13),1)
        eyes(7+pose)
    elif kind=='puff':
        d.ellipse((1,1,14,14),2,1)
        for x in (0,12):
            d.ellipse((x,7-pose*3,x+3,11-pose*3),3,1)
        d.arc((3,3,12,12),180,255,3)
        eyes(5)
        d.rectangle((6,10,9,12),3,1)
    else:
        feet(12)
        y=3+pose
        d.rounded_rectangle((1,y,14,14),5,2,1)
        if world in (2,5):
            d.ellipse((3,1,12,6),3,1)
        elif world in (1,3,7):
            d.rectangle((2,1+pose,13,4+pose),1)
            d.line((3,2+pose,10,2+pose),3)
        else:
            for x in (1,10):
                d.polygon([(x,y+3),(x,pose),(x+4,y)],2,1)
                d.point((x+1,pose+2),3)
        d.ellipse((4,9,11,13),3)
        eyes(y+2)
        d.line((6,y+6,9,y+6),1)
    return b''.join(tile(im.crop((x,y,x+8,y+8))) for y in (0,8) for x in (0,8))


def sock():
    return art.grid([
        '.......11111111.', '.......13333331.', '.......13222231.',
        '.......11111111.', '........122221..', '........122221..',
        '........122221..', '.......1222331..', '.....112222331..',
        '...11222222221..', '..13322222221...', '.13332222211....',
        '.133322211......', '..122211........', '...111..........',
        '................'
    ])


def magnet():
    return art.grid([
        '................', '.111111..111111.', '.133331..133331.',
        '.133331..133331.', '.111111..111111.', '.132221..132221.',
        '.132221..132221.', '.132221..132221.', '.132221..132221.',
        '.13222111122221.', '.12222222222221.', '..122222222221..',
        '...1222222221...', '....11222211....', '......1111......',
        '................'
    ])


def pickups(rom):
    def stamp(bank, slot, image):
        start=bank*1024+slot*16
        rom[start:start+64]=b''.join(tile(image.crop((x,y,x+8,y+8)))
                                     for y in (0,8) for x in (0,8))
    # The street cast uses district-specific kits instead of the common
    # kit at 0 and 120. Keep the map's original bank and icons intact.
    page=6*1024
    rom[page:page+1024]=rom[4096:5120]
    rom[page+32*16:page+34*16]=rom[page+14*16:page+16*16]  # Den arrow and slash.
    stamp(6,0,sock())
    stamp(6,12,magnet())
    stamp(5,120-64,art.feather())
    # The street HUD never spells J, K or X. Reuse those glyph pairs
    # for the can and two badges without touching the map's lettering.
    stamp(32,158-128,art.soda())
    pos=32*1024+(186-128)*16
    rom[pos:pos+32]=(
        icon('00011111 00013331 00012210 00012210 01122310 13222100 13211000 01100000')+
        icon('11100111 13100131 11100111 12100121 12100121 12211221 01222210 00111100'))


def cast(rom):
    # R2 and R3 carry the common cast, R4 holds the third common pose.
    for i,name in enumerate(('kit','moth','thorn')):
        for pose in range(2):
            bank,slot=((5,56),(5,60),(32,0))[i] if not pose else (4,i*4)
            start=bank*1024+slot*16
            rom[start:start+64]=critter(name,pose,0)
    for w in range(4):
        for pose in range(2):
            start=4096+16*(36+w*8+pose*4)
            rom[start:start+64]=critter('kit',pose,(0,1,2,7)[w])
    for bank in range(8,16):
        start=bank*1024
        rom[start:start+1024]=rom[40*1024:41*1024]
        for i,name in enumerate(('frog','bat','crab','bulb')):
            for pose in range(2):
                pos=start+512+128*i+64*pose
                rom[pos:pos+64]=critter(name,pose,bank-8)
    for pose,pos in enumerate((4096+92*16,32*1024+4*16)):
        rom[pos:pos+64]=critter('puff',pose,2)
    # The compact player poses leave these low sprite slots for the map.
    for i,rows in enumerate((
            '00011100 00133310 00131310 00133222 13333100 13333310 01333100 00111000',
            '00111100 01300310 01000010 11111111 12233221 12211221 12211221 11111111',
            '00033000 00322300 33222233 32233223 01222210 03222230 03211230 31000013',
            '11110000 13321100 13222211 13222110 12211000 11100000 00000000 00000000')):
        start=4096+(32+i)*16
        rom[start:start+16]=icon(rows)
    pickups(rom)
