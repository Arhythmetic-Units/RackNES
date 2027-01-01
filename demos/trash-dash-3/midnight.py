"""Illustrations for The Midnight Pickup. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw

import art
import band
import neighbors
import storyart


# The first ink doubles as type on black. Use the lineup's teal, red,
# amber and violet so the crew keeps its colors in the story.
PALETTE=bytes((15,12,44,48, 15,6,22,48, 15,6,39,55, 15,3,36,48))


def stamp(im,shape,x,y,flip=False):
    if flip:
        shape=shape.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    im.paste(shape,(x,y),shape.point(lambda v:255 if v else 0))


def runner(im,n,x,y,flip=False):
    stamp(im,band.tail(n).resize((12,24),0),x+(28 if flip else -8),y+22,flip)
    stamp(im,band.jacket(n,2).resize((32,16),0),x,y+32,flip)
    stamp(im,band.head(n,2).resize((32,32),0),x,y,flip)


def bin_at(d,x,y):
    d.rectangle((x+3,y+3,x+44,y+19),1,0)
    for v in (x+9,x+38):
        d.ellipse((v-3,y+18,v+3,y+24),1,0)
        d.line((v-1,y+21,v+1,y+21),3)
    for v in range(x+8,x+41,5):
        d.line((v,y+7,v,y+16),2,2)
    d.rounded_rectangle((x,y,x+47,y+5),1,2,0)
    d.line((x+3,y+1,x+43,y+1),3)


def truck(d,x,y):
    # The diagonal brows and amber headlights belong to the same fleet.
    d.polygon([(x,y),(x+22,y),(x+22,y+2),(x+29,y+2),
               (x+34,y+9),(x+34,y+14),(x+2,y+14)],1,0)
    d.line((x+2,y+1,x+21,y+1),2)
    d.polygon([(x+24,y+4),(x+28,y+4),(x+31,y+8),(x+24,y+8)],3)
    d.line((x+31,y+11,x+33,y+11),2)
    for u in (x+8,x+27):
        d.ellipse((u-3,y+12,u+3,y+18),0,1)
        d.line((u-1,y+15,u+1,y+15),3)
    for u in (x+5,x+13):
        d.ellipse((u,y+4,u+6,y+10),2)
        d.rectangle((u+2,y+6,u+4,y+8),0)
    d.line([(x+3,y+3),(x+12,y+6),(x+20,y+3)],0,2)
    d.line((x-4,y+5,x,y+5),2)


def wheels(d):
    # The cart is going much too fast to stop at the curb.
    for x in (41,88):
        d.ellipse((x-4,49,x+4,57),1,3)
        d.line((x-1,53,x+1,53),3)
    d.line([(15,27),(25,27),(34,49),(94,49)],2,3)
    d.line([(28,32),(102,32),(95,45),(32,45)],3,2)
    for x in range(35,95,6):
        d.line((x,34,x+2,44),2)
    d.line((31,39,97,39),2)
    for x,y in ((6,22),(14,38),(9,44),(18,51)):
        d.line((x,y,x+11,y),2)


def square_owl(d):
    # Two rollers squeeze the crown out of one side. Hoot is still dizzy.
    for x in (26,80):
        d.rectangle((x,0,x+21,21),1,2)
        d.ellipse((x,10,x+21,31),1,3)
        d.ellipse((x+5,15,x+16,26),2,0)
        d.line((x+7,22,x+14,19),1,2)
    d.rectangle((48,22,79,53),1,2)
    d.line((50,24,77,24),3)
    for x in (51,65):
        d.ellipse((x,29,x+11,40),3)
        d.line([(x+2,37),(x+2,32),(x+8,32),(x+8,37),
                (x+5,37),(x+5,35)],0,2)
    d.polygon([(60,40),(67,40),(64,46)],3,0)
    for x in (53,68):
        d.rectangle((x,50,x+6,54),2,0)
    storyart.crown(d,89,44)
    for x,dx in ((41,-6),(85,6)):
        for y in (34,38,42):
            d.line((x,y,x+dx,y+y-38),3,2)


def panel(index):
    im=Image.new('L',(128,64))
    d=ImageDraw.Draw(im)
    attrs=Image.new('L',(16,16))
    def ink(x,y,w,h,color):
        attrs.paste(color,(x,y+2,x+w,y+h+2))

    for x,y in ((12,14),(28,4),(50,4),(116,24),(95,4)):
        d.line((x-1,y,x+1,y),2)
        d.line((x,y-2,x,y+2),3)
    d.line((0,57,127,57),1,3)
    for x in range(0,128,16):
        d.line((x,57,x+7,57),2)
    if index in (0,8):
        # Bookend the story by trading places at the laundromat.
        returning=index==8
        ink(10,1,5,6,3)
        ink(6,1,4,4,1)
        x=80 if returning else 16
        stamp(im,band.head(2 if returning else 0,0).resize((32,32),0),x,5)
        bin_at(d,x-8,32)
        runner(im,0 if returning else 2,16 if returning else 80,8,not returning)
        stamp(im,neighbors.sock().resize((24,24),0),52,10,returning)
        for y in (16,21):
            x=53 if returning else 74
            d.line((x,y,x+(-5 if returning else 5),y+1),3)
        for x,y in ((53,30),(71,35)):
            d.line((x,y,x-1,y+2),3)
    elif index==1:
        # Rubber bumpers on a telescoping grabber just miss the runners.
        ink(12,3,4,4,3)
        for x in (8,96):
            stamp(im,band.head(2 if x==96 else 0,0).resize((24,24),0),x,33)
        bin_at(d,40,18)
        for x in range(57,71,6):
            d.line((x,0,x,9),2,3)
        for dx in (-1,1):
            d.line([(64,8),(64+dx*22,8),(64+dx*30,20),
                    (64+dx*26,33),(64+dx*21,33)],1,5)
            d.line((64+dx*22,8,64+dx*29,20),3)
        d.ellipse((56,2,72,17),1,2)
        d.ellipse((61,7,67,13),3,0)
        for x in (45,54,73,82):
            d.line((x,45,x,50),2)
    elif index==2:
        ink(0,0,16,6,2)
        d.ellipse((40,1,86,47),3,2)
        for x in range(0,128,8):
            y=48+(x//8%3)*3
            d.rectangle((x,y,x+6,56),1)
            d.line((x+1,y+1,x+3,y+1),3)
        for x,y in ((6,25),(46,12),(88,25)):
            truck(d,x,y)
    elif index==3:
        ink(3,0,5,4,1)
        ink(8,0,5,4,2)
        for n,x in ((1,30),(3,66)):
            stamp(im,band.head(n,0).resize((32,32),0),x,1)
        wheels(d)
    elif index==4:
        ink(8,2,6,5,2)
        storyart.penny(d,67,17)
        d.rounded_rectangle((20,9,55,53),3,2,3)
        d.rectangle((23,12,52,50),0)
        d.rounded_rectangle((31,6,44,14),2,1,3)
        for y in (19,30,41):
            d.line([(26,y+2),(29,y+5),(34,y)],2,2)
            d.line((38,y+2,48,y+2),3)
            d.line((38,y+5,45,y+5),1)
    elif index==5:
        ink(6,2,4,5,3)
        ink(11,5,2,2,2)
        square_owl(d)
    elif index==6:
        ink(5,0,6,4,2)
        d.ellipse((43,6,84,47),2)
        for y in (18,24,29):
            d.line((40,y,87,y),0,2)
        d.rectangle((40,32,87,47),0)
        stamp(im,band.head(0,0).resize((32,32),0),8,25)
        stamp(im,band.head(2,0).resize((32,32),0),88,25,True)
        ink(11,3,4,4,3)
        bin_at(d,40,32)
    else:
        ink(5,0,6,5,2)
        ink(11,1,4,4,3)
        ink(1,5,14,2,2)
        storyart.penny(d,46,4)
        stamp(im,band.head(0,0).resize((24,24),0),16,15)
        stamp(im,band.head(2,0).resize((24,24),0),89,15,True)
        d.rectangle((10,39,117,55),1,0)
        for x in (15,31,87,103):
            storyart.cookie(d,x,42)
        for x in (43,65):
            stamp(im,art.burger().resize((20,20),0),x,36)
    return im.resize((256,128),0),attrs


def cards():
    return storyart.pack(panel(i) for i in range(9))
