"""Midnight Pickup sleeve. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from menutype import action, keycap, lettering, rule
from tiles import icon

# Chrome, tangerine, brass and violet rooftops.
COLORS=bytes([15,12,44,48, 15,6,38,55, 15,7,39,56, 15,3,20,36])


def title_sprites(mascot):
    # Keep the Solo and Co-op lamps at sprite indices 56 and 57.
    lamps=icon('00000000 00222200 02000020 02000020 02000020 02000020 00222200 00000000')
    lamps+=icon('00222200 02332220 23332222 23222222 22222222 22222222 02222220 00222200')
    assert len(mascot)==1024 and not any(mascot[52*16:])
    mascot[56*16:58*16]=lamps
    return mascot


# Chisel-cut letters, each on the same 32-pixel pitch for CHR reuse.
FORMS={
    'T':('1111111','1111111','0011100','0011100','0011100','0011100','0011100'),
    'R':('1111110','1111111','1100011','1111111','1111100','1101110','1100111'),
    'A':('0011100','0111110','1110111','1100011','1111111','1111111','1100011'),
    'S':('0111111','1111111','1100000','1111110','0000111','1111111','1111110'),
    'H':('1100011','1100011','1100011','1111111','1111111','1100011','1100011'),
    'D':('1111100','1111110','1100111','1100111','1100111','1111110','1111100'),
}


def stamp(im,c,x,y,scale):
    pattern=FORMS[c]
    for depth in (4,0):
        for row,line in enumerate(pattern):
            for dy in range(scale):
                v=row*scale+dy
                u=x+(7*scale-v)//5
                for j,b in enumerate(line):
                    if b=='0':
                        continue
                    color=1 if depth else (3 if v<11 or v==13 or v==26 else 2)
                    im.paste(color,(u+j*scale,y+v+depth,u+(j+1)*scale,y+v+depth+1))


def cover(f):
    im=Image.new('L',(256,240))
    d=ImageDraw.Draw(im)
    ink=[[0]*16 for _ in range(16)]
    for j,row in enumerate(ink):
        for i in range(16):
            if 2<=j<6:
                row[i]=2 if i>=11 else int(j>=4)
            elif 7<=j<=11:
                row[i]=2 if j==11 else 3 if i<4 or i>=12 else 0
            elif j==12:
                row[i]=2

    lettering(im,64,16,'Arhythmetic Units')
    for x in (36,208):
        d.ellipse((x,15,x+8,20),2)
        for u in (0,4,8):
            d.rectangle((x+u-1,10+int(u!=4),x+u,12+int(u!=4)),3)
    for i,c in enumerate('TRASH'):
        stamp(im,c,12+32*i,32,4)
    for i,c in enumerate('DASH'):
        stamp(im,c,44+32*i,64,4)
    # An oversized brass 3 with a notched waist and a pinstripe.
    shape=[(191,32),(234,32),(242,40),(239,55),(232,60),
           (237,65),(234,81),(225,89),(177,89),(180,75),(216,75),
           (218,67),(193,67),(196,54),(220,54),(222,46),(186,46)]
    d.polygon([(x,y+5) for x,y in shape],1)
    d.polygon(shape,2)
    d.polygon([(191,32),(234,32),(242,40),(239,51),(221,51),(222,46),(186,46)],3)
    d.line([(196,55),(222,55),(238,52)],3)
    d.line([(179,87),(224,87),(231,81)],3)
    d.line([(232,35),(238,41),(237,47)],2,2)
    d.line([(181,77),(213,77)],3,2)
    for j in range(3):
        d.rectangle((12+j*4,68+8*j,39,71+8*j),2)
    lettering(im,48,96,'The Midnight Pickup')
    # Leave open sky behind Crumbs and his floating heart.
    for x,h in ((0,4),(16,5),(32,3),(48,2),(64,1),
                (176,1),(192,2),(208,4),(224,3),(240,5)):
        y=168-h*8
        d.rectangle((x,y,x+15,167),1)
        d.line((x,y,x+15,y),2)
        for v in range(y+3,168,8):
            for u in (x+3,x+10):
                if (u//8+v//8+f)%4==0:
                    d.rectangle((u,v,u+2,v+3),3)
    d.ellipse((64,119,85,140),3)
    d.ellipse((71,116,88,135),0)
    for x,y in ((12,120),(48,128),(88,115),(181,140),(202,122),(228,115)):
        size=2+(f^(x//8%2))
        d.line((x-size,y,x+size,y),2+f)
        d.line((x,y-size,x,y+size),2+f)
    d.rectangle((0,166,255,181),1)
    for y,color in ((166,3),(169,2),(176,2),(179,3)):
        d.line((0,y,255,y),color,2)
    action(im,16,192,'Start','Story')
    action(im,112,192,'A','Run')
    action(im,168,192,'B','Jukebox')
    rule(im,207)
    d.line((32+f*24,207,47+f*24,207),3)
    keycap(im,32,216,'Select')
    lettering(im,104,216,'Solo')
    lettering(im,168,216,'Co-op')
    return im,ink
