"""Midnight Pickup sleeve. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
import art
from tiles import glyph, tile, icon

# Chrome, tangerine, brass and the blue-black of a rack panel.
COLORS=bytes([15,12,44,48, 15,6,38,55, 15,7,39,56, 15,1,17,33])


def thief():
    # A ringtail taking off across the roofs with Lint's stolen sock.
    # Four tiles change as the hind paws tuck under him.
    im=Image.new('L',(64,56))
    d=ImageDraw.Draw(im)
    d.polygon([(26,34),(16,28),(14,18),(7,12),(1,14),(0,28),(4,38),
               (13,45),(26,46)],1)
    for points in ([(2,20),(10,16),(14,21),(1,26)],
                   [(2,32),(15,26),(18,30),(5,38)],
                   [(12,43),(20,31),(24,34),(19,45)]):
        d.polygon(points,2)
        d.line(points[:2],3)
    d.ellipse((16,27,46,49),2,1,2)
    d.ellipse((25,34,43,47),3,1)
    d.ellipse((17,36,29,48),2,1)
    d.ellipse((30,35,41,42),1)
    d.line((33,37,38,37),2,2)
    # Enlarge the original runner's white cheeks and rounded ears.
    face=art.raccoon(1).crop((0,2,16,16)).resize((48,35),0)
    im.paste(face,(13,1),face.point(lambda v:255 if v else 0))
    d.line([(38,30),(41,32),(46,32),(49,30)],1,2)
    # Only the two columns below the muzzle use the red sprite palette.
    d.polygon([(48,32),(57,32),(57,40),(63,42),(63,47),(51,47)],1)
    d.polygon([(49,33),(56,33),(56,41),(62,43),(62,46),(52,46)],2)
    d.line((49,34,56,34),3,2)
    d.rectangle((60,43,62,46),3)
    data=bytearray()
    for step in (0,1):
        d.rectangle((16,48,47,55),0)
        for x in ((17,38),(24,32))[step]:
            d.rounded_rectangle((x,48,x+9,54),2,1)
            d.line((x+4,52,x+8,52),3)
        for y in range(48 if step else 0,56,8):
            for x in range(16,48,8) if step else range(0,64,8):
                data.extend(tile(im.crop((x,y,x+8,y+8))))
    lamps=icon('00000000 00222200 02000020 02000020 02000020 02000020 00222200 00000000')
    lamps+=icon('00222200 02332220 23332222 23222222 22222222 22222222 02222220 00222200')
    data[56*16:56*16]=lamps
    assert len(data)==62*16
    return data.ljust(1024,b'\0')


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
                row[i]=3 if i in (0,1,2,13,14,15) else 2 if j==11 and i in (3,4,5,10,11,12) else 0
            elif j==12:
                row[i]=2

    def text(x,y,s):
        for i,c in enumerate(s):
            im.paste(glyph(c),(x+i*8,y))

    text(64,16,'ARHYTHMETIC UNITS')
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
    text(48,104,'THE MIDNIGHT PICKUP')
    # Crumbs peers over a dumpster as the apartments light up.
    for i,h in enumerate((4,6,5,3,4,2,1,1,1,1,2,4,3,6,4,5)):
        x=i*16
        y=168-h*8
        d.rectangle((x,y,x+15,167),1)
        d.line((x,y,x+15,y),2)
        for v in range(y+3,168,8):
            for u in (x+3,x+10):
                d.rectangle((u,v,u+2,v+3),3 if (u//8+v//8+f)%4==0 else 0)
    d.ellipse((58,112,79,133),3)
    d.ellipse((64,109,82,128),0)
    for x in (12,46,86,174,197,234):
        y=113+x%7
        d.line((x-2,y,x+2,y),2+f)
        d.line((x,y-2,x,y+2),2+f)
    # A string of laundry hangs between two rooftop water towers.
    for x in (16,208):
        d.rectangle((x,135,x+30,162),1,2)
        d.polygon([(x-2,135),(x+15,125),(x+32,135)],2,3)
        for u in range(x+4,x+30,6):
            d.line((u,137,u,161),2)
        for y in (140,155):
            d.line((x,y,x+30,y),3)
    for a,b,c in ((48,72,96),(160,184,208)):
        d.line((a,135,b,142,c,135),3)
        for x in (a+8,a+24):
            y=140
            d.rectangle((x,y,x+10,y+13+f),2)
            d.line((x,y,x+10,y),3)
            d.line((x+3,y+4,x+3,y+11),1)
    d.rectangle((0,166,255,185),1)
    d.line((0,166,255,166),3,2)
    for y in (170,178):
        for x in range(-8 if y==178 else 0,256,16):
            d.rectangle((x,y,x+14,y+5),2)
            d.line((x+1,y+1,x+6,y+1),1)
    d.line((16,186,239,186),2)
    def key(x,s):
        width=len(s)*8
        d.rounded_rectangle((x-4,193,x+width+3,205),3,3)
        for j,c in enumerate(s):
            im.paste(0,(x+8*j,196,x+8*j+8,204),glyph(c).point(lambda v:255 if v else 0))
    key(32,'START')
    text(80,196,'PLAY')
    key(144,'B')
    text(160,196,'JUKEBOX')
    text(64,216,'SELECT  1P   2P')
    return im,ink
