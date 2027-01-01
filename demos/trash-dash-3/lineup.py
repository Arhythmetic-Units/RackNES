"""Crew selection art. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
import band
from tiles import glyph, tile

COLORS=bytes([2,12,44,48, 15,6,38,48, 15,3,36,48, 15,15,39,48])


def label(im,x,y,s,color=3):
    for c in s:
        im.paste(color,(x,y,x+8,y+8),glyph(c).point(lambda v:255 if v else 0))
        x+=8


def face(n):
    # Use the actual street pixels at twice their native size.
    return band.head(n,0).resize((32,32),0)


def backdrop(d):
    # The gap around the lineup looks down on Washday Row.
    for x,y in ((11,11),(51,11),(203,11),(243,11),
                (11,51),(27,83),(11,91),(139,43),(219,83),(235,99)):
        d.line((x-2,y,x+2,y),3)
        d.line((x,y-2,x,y+2),3)
    d.point([(21,58),(36,43),(245,70),(223,57),(29,95),
             (229,89),(93,43),(187,43),(75,11),(171,11)],2)
    d.ellipse((224,40,243,59),3)
    d.ellipse((220,37,238,54),0)
    for x,y in ((0,120),(16,104),(224,120),(240,96)):
        d.rectangle((x,y,x+15,175),1)
        for v in range(y+5,172,8):
            for u in (x+2,x+10):
                d.rectangle((u,v,u+3,v+2),2 if (u//8+v//8)%4==0 else 0)
    for x,y in ((16,104),(240,96)):
        d.line((x+8,y-14,x+8,y),1,2)
        d.rectangle((x+4,y-4,x+11,y-1),1)
        d.rectangle((x+7,y-15,x+9,y-13),3)
    for x in (64,144):
        d.line((x+1,8,x+47,8),2)
        d.line((x+9,10,x+39,10),1)
    # Rack screws and rails frame the controller legends.
    d.rectangle((0,175,255,239),1)
    d.line((0,192,255,192),0,2)
    for x in (4,244):
        for y in (180,212):
            d.ellipse((x,y,x+6,y+6),0,2)
            d.line((x+2,y+4,x+4,y+2),2)
    d.line((0,231,255,231),2)


def panel():
    im=Image.new('L',(256,240))
    d=ImageDraw.Draw(im)
    ink=[[0]*16 for _ in range(16)]
    for y in (1,2):
        ink[y][8:]=[3]*8
    backdrop(d)
    # Slanted type with a two-tone chrome edge.
    for x,s in ((44,'SELECT'),(132,'RUNNER')):
        for i,c in enumerate(s):
            letter=glyph(c).resize((13,16),0)
            for j in range(16):
                u=x+i*13+(15-j)//4
                strip=letter.crop((0,j,13,j+1)).point(lambda v:255 if v else 0)
                im.paste(1,(u,21+j,u+13,22+j),strip)
                im.paste(3 if j<7 or j==9 else 2,(u,18+j,u+13,19+j),strip)
    for n,(name,skill) in enumerate(zip(('CRUMBS','POP TOP','LINT','ZIP TIE'),
                                        ('BALANCED','HIGH JUMP','HOLD A TO FLOAT','FASTEST RUN'))):
        y=48+n*32
        ink[y//16]=ink[y//16+1]=[n]*16
        d.rounded_rectangle((40,y,215,y+30),6,1)
        d.line((48,y,207,y),2)
        d.line((48,y+29,207,y+29),0)
        im.paste(face(n),(40,y))
        label(im,80,y+5,name)
        label(im,80,y+16,skill,2)
    for row in ink[3:11]:
        row[:2]=row[14:]=[3,3]

    def key(x,y,s):
        d.rounded_rectangle((x-3,y-2,x+8*len(s)+2,y+9),2,3)
        label(im,x,y,s,0)
    key(32,182,'SELECT')
    label(im,96,182,'BIN SHIELD')
    key(24,200,'PAD')
    label(im,56,200,'PICK')
    key(104,200,'A')
    label(im,120,200,'READY')
    key(176,200,'B')
    label(im,192,200,'BACK')
    for x in (24,176):
        d.line((x,220,x+55,220),2)
        d.line((x,222,x+55,222),1)
    return im,ink


def prompts():
    # The footer spans eight sprites. When just one pad is ready, name
    # the other pad instead of advertising an inactive Start button.
    data=bytearray()
    for msg in ('START','1P','2P','GO'):
        im=Image.new('L',(64,16))
        d=ImageDraw.Draw(im)
        if msg in ('START','GO'):
            d.rounded_rectangle((0,2,41,13),2,3)
            label(im,1,4,'START',0)
            label(im,48,4,'GO',2 if msg=='GO' else 3)
        else:
            label(im,0,4,msg,2)
            label(im,24,4,'TAP')
            d.rounded_rectangle((53,2,63,13),2,3)
            label(im,55,4,'A',0)
        for y in (0,8):
            for x in range(0,64,8):
                data.extend(tile(im.crop((x,y,x+8,y+8))))
    assert len(data)==1024
    return data


def indicators():
    data=bytearray()
    def append(im):
        for y in range(0,im.height,8):
            for x in range(0,im.width,8):
                data.extend(tile(im.crop((x,y,x+8,y+8))))
    for p in range(2):
        for ready in (False,True):
            im=Image.new('L',(32,16))
            d=ImageDraw.Draw(im)
            def point(x,y):
                return (31-x if p else x,y)
            d.polygon([point(x,y) for x,y in ((1,1),(23,1),(30,8),(23,14),(1,14))],2)
            label(im,14 if p else 2,4,str(p+1)+'P',1)
            if ready:
                d.line([point(x,y) for x,y in ((20,8),(23,11),(28,6))],1,3)
                d.line([point(x,y) for x,y in ((20,7),(23,10),(28,5))],3,2)
            append(im)
    for active in (False,True):
        im=Image.new('L',(32,16))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((0,1,31,13),4,2 if active else 1,2)
        label(im,8 if active else 4,4,'ON' if active else 'OFF',1 if active else 3)
        append(im)
    for h in (4,8,12,16):
        im=Image.new('L',(8,16))
        for y in range(16-h,16,4):
            ImageDraw.Draw(im).rectangle((1,y,6,y+2),3 if y==16-h else 2)
        append(im)
    # Cookie, spring arrows, feather and lightning bolt.
    for n in range(4):
        im=Image.new('L',(16,8))
        d=ImageDraw.Draw(im)
        if n==0:
            d.ellipse((4,0,11,7),2,3)
            d.point([(6,2),(9,3),(7,5)],1)
        elif n==1:
            for y in (0,4):
                d.line([(3,y+3),(7,y),(8,y),(12,y+3)],3 if y==0 else 2,2)
        elif n==2:
            d.polygon([(4,6),(6,2),(10,0),(14,0),(12,4),(8,6)],3)
            d.line((2,7,11,2),2)
            d.line((9,6,10,4),0)
        else:
            d.polygon([(8,0),(14,0),(9,3),(13,3),(3,7),(7,4),(2,4)],3)
        append(im)
    assert len(data)==1024
    return data
