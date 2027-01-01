"""Midnight Pickup sleeve. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from tiles import glyph, tile, icon

# Chrome, tangerine, brass and the blue-black of a rack panel.
COLORS=bytes([15,12,44,48, 15,6,38,55, 15,7,39,56, 15,1,17,33])


def dj():
    # Two 32x56 half-faces share one CHR page. The right ear and eye
    # are mirrored in OAM and can change expression independently.
    data=bytearray()
    for wink in (False,True):
        im=Image.new('L',(32,56))
        d=ImageDraw.Draw(im)
        d.polygon([(6,25),(8,4),(12,3),(24,13),(32,11),(32,53),
                   (22,52),(14,48),(8,45),(11,44),(4,39),(7,37)],1)
        d.polygon([(8,25),(10,5),(22,15),(30,13),(32,13),(32,52),
                   (19,49),(10,44),(14,43),(7,39)],2)
        d.polygon([(11,19),(12,9),(19,16)],1)
        d.polygon([(13,18),(13,13),(17,16)],3)
        d.line([(10,6),(18,13)],3,2)
        d.polygon([(18,18),(27,13),(31,13),(26,15),(27,17)],3)
        d.polygon([(8,30),(14,24),(22,23),(28,28),(31,31),(31,38),
                   (24,42),(15,41),(8,37)],1)
        d.polygon([(9,29),(17,21),(23,21),(26,25),(20,23),(16,24)],3)
        if wink:
            d.line([(16,34),(21,31),(24,34)],3,2)
        else:
            d.ellipse((16,26,25,37),3)
            d.ellipse((18,28,24,36),1)
            d.rectangle((19,28,21,30),3)
            d.rectangle((22,33,23,34),2)
        d.polygon([(9,39),(21,42),(28,37),(32,37),(32,51),(24,51),(16,47)],3)
        d.ellipse((22,37,41,49),3)
        d.ellipse((27,36,36,41),1)
        d.line((29,37,31,37),2)
        d.polygon([(25,42),(28,44),(32,43),(32,49),(29,48)],1)
        d.line((29,47,31,46),2)
        d.point((21,43),1)
        d.point((24,41),1)
        # Tufts of fur interrupt the silhouette beside each cheek.
        d.polygon([(10,31),(1,28),(6,36),(0,36),(11,45),(12,40)],1)
        d.polygon([(9,34),(4,31),(9,39),(4,38),(12,43)],2)
        for y in range(0,56,8):
            for x in range(0,32,8):
                data.extend(tile(im.crop((x,y,x+8,y+8))))
    # Indicator lamps occupy the same sprite page as the mask.
    data.extend(icon('00000000 00222200 02000020 02000020 02000020 02000020 00222200 00000000'))
    data.extend(icon('00222200 02332220 23332222 23222222 22222222 22222222 02222220 00222200'))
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

    # Arhythmetic Units patch points and diagonal cable.
    text(72,12,'ARHYTHMETIC UNITS')
    d.rectangle((48,8,63,23),outline=2)
    for x in (51,56,60):
        for y in (11,16,20):
            if x!=56 or y!=16:
                d.rectangle((x,y,x+1,y+1),3)
    d.line((52,12,60,20),3,2)
    for x in (16,216):
        for j in range(3):
            h=(3,7,5)[(j+f)%3]
            d.line((x+j*8,19,x+j*8+2,19,x+j*8+2,19-h,x+j*8+5,19-h,
                    x+j*8+5,19,x+j*8+7,19),2)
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
    text(48,100,'THE MIDNIGHT PICKUP')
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
    d.rectangle((0,168,255,183),1)
    d.rounded_rectangle((42,165,213,184),3,1,2)
    d.rounded_rectangle((38,163,217,171),3,2,3)
    for x in range(48,204,16):
        d.rectangle((x,174,x+7,182),0)
        d.line((x+8,174,x+8,182),2)
    for x in (16,220):
        d.ellipse((x,164,x+19,183),2,3)
        for u,v in ((4,8),(12,4),(11,13)):
            d.rectangle((x+u,164+v,x+u+2,166+v),0)
    for mirror in (False,True):
        def paw(points,c):
            d.polygon([(255-x if mirror else x,y) for x,y in points],c)
        paw([(126,153),(111,149),(96,153),(84,163),(84,170),(105,166),(128,166)],0)
        paw([(123,155),(110,152),(98,156),(87,165),(103,164),(108,160),(111,166),(127,166)],1)
        paw([(116,156),(110,154),(99,158),(95,162),(104,160)],2)
        x=80+4*f
        if mirror:
            x=240-x
        y=158 if mirror==bool(f) else 161
        d.rounded_rectangle((x-2,y-2,x+17,y+10),6,0)
        d.rounded_rectangle((x,y,x+15,y+8),4,3)
        for u in (5,10):
            d.line((x+u,y+5,x+u,y+8),1)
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
