"""NES counter chips and result cards. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from tiles import tile
from menutype import typeface, control_strip


def stamp(im,x,y,c,ink=3,size=(8,8)):
    mask=typeface(c).resize(size,0).point(lambda v:255 if v else 0)
    im.paste(ink,(x,y,x+size[0],y+size[1]),mask)


def caption(im,x,y,text,ink=3):
    for c in text:
        stamp(im,x,y,c,ink)
        x+=8


def chip(label):
    im=Image.new('L',(8,16))
    d=ImageDraw.Draw(im)
    d.rectangle((0,1,7,14),1)
    d.line((1,1,6,1),2)
    if label==':':
        for y in (5,9):
            d.rectangle((3,y,4,y+1),2)
    elif label=='-':
        d.line((2,8,5,8),2,2)
    elif label=='heart':
        d.polygon([(0,5),(2,4),(4,6),(6,4),(7,5),(7,8),(4,11),(0,8)],2)
        d.point((2,5),3)
    elif label=='cookie':
        d.ellipse((0,4,7,11),2)
        d.point([(2,6),(5,7),(3,9)],1)
        d.line((2,5,4,5),3)
    else:
        stamp(im,0,4,label,3,(8,10))
    return im


def install(sprites):
    # Paired tiles run down each column, just like the tall hazard markers.
    def pairs(first,im):
        for x in range(0,im.width,8):
            for y in (0,8):
                sprites[first]=tile(im.crop((x,y,x+8,y+8)))
                first+=1
    for i,c in enumerate([*'0123456789-','heart','cookie']):
        pairs(192+2*i,chip(c))
    pairs(188,chip(':'))
    # 158-161 and 186-187 belong to TD3's soda and badges.
    for first,label in ((140,'Demo'),(150,'Ouch'),(162,'Trash'),(174,'Boss')):
        width=8*len(label)
        im=Image.new('L',(width,16))
        d=ImageDraw.Draw(im)
        d.rectangle((0,1,width-1,14),1)
        d.line((1,1,width-2,1),2)
        caption(im,0,4,label)
        pairs(first,im)


def page(rom,bank,copy=False):
    start=bank*1024
    assert not any(rom[start:start+1024])
    if copy:
        rom[start:start+1024]=rom[32*1024:33*1024]
    return memoryview(rom)[start:start+1024]


def markers(rom,labels):
    # Mirror the street actors and badges. Only the lettering changes.
    data=page(rom,114,True)
    slots=iter([*range(140,158,2),*range(162,186,2)])
    ids={}
    def symbol(c,lead=False):
        key=(c,lead)
        if key not in ids:
            first=next(slots)
            ids[key]=first
            if lead or c=='*':
                im=chip(' ')
                d=ImageDraw.Draw(im)
                if lead:
                    d.line((0,8,1,8),2)
                    stamp(im,2,4,c,3,(6,10))
                else:
                    d.polygon([(0,5),(2,7),(4,4),(5,7),(7,5),(6,10),(1,10)],2)
                    d.line((1,11,6,11),3)
            else:
                im=chip(c)
            pos=16*(first-128)
            data[pos:pos+32]=b''.join(tile(im.crop((0,y,8,y+8))) for y in (0,8))
        return ids[key]

    # The final tile selects the marker bank, so duplicate suffix digits
    # there even though ordinary one-digit roads use the base page.
    heads=bytes(symbol(s[0],True) if len(s)==2 else 212 for s in labels)
    tails=bytes(192+2*int(s) if len(s)==1 and s.isdigit() else symbol(s[-1])
                for s in labels)
    return heads,tails


def cards(rom,sequel=False):
    def store(data,first,im):
        raw=b''.join(tile(im.crop((x,y,x+8,y+8)))
                     for y in range(0,im.height,8) for x in range(0,im.width,8))
        pos=16*(first-128)
        data[pos:pos+len(raw)]=raw

    # The flagpole slide still needs the runner badges and prize cookie.
    data=page(rom,107 if sequel else 25,True)
    im=Image.new('L',(64,16))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,63,19),4,1)
    d.line((6,1,57,1),2)
    d.polygon([(4,8),(7,8),(9,10),(14,4),(16,5),(9,14)],2)
    caption(im,19,5,'CLEAR')
    store(data,140,im)
    store(data,162,control_strip('Sel','Hold'))

    for win in ([False] if sequel else [False,True]):
        data=page(rom,111 if sequel else 27 if win else 26)
        height=48 if win else 56
        im=Image.new('L',(64,height))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((0,0,63,height-1),5,1,2)
        # Ears, mask and nose. Closed eyes on a loss, a crown on a win.
        d.polygon([(19,4),(26,6),(36,6),(44,4),(41,12),(45,15),
                   (35,20),(28,20),(18,15),(22,12)],3)
        d.polygon([(20,13),(26,10),(31,13),(37,10),(43,13),
                   (37,17),(31,15),(26,17)],1)
        for x in (25,36):
            if win:
                d.line((x,12,x,14),3,2)
            else:
                d.line((x-1,14,x+2,14),2)
        d.rectangle((30,17,33,18),1)
        if win:
            d.polygon([(25,3),(29,6),(32,2),(35,6),(39,3),(38,8),(26,8)],2)
        for x in (6,49):
            for y in (10,14):
                d.line((x,y,x+8,y),2)
        for i,c in enumerate('YOU WIN' if win else 'GAMEOVER'):
            x=4+8*i if win else 2+7*i+(4 if i>=4 else 0)
            stamp(im,x,24 if sequel else 21,c,3,(8,12))
        if sequel:
            d.line((5,38,58,38),2)
        elif not win:
            im.paste(control_strip('A','Retry').crop((0,0,62,8)),(1,34))
        strip=control_strip('Start','Map' if sequel else 'Title')
        im.paste(strip.crop((0,0,62,8)),(1,height-12))
        store(data,128,im)
        if win:
            im=Image.new('L',(32,8),1)
            caption(im,0,0,'DENS')
            store(data,184,im)


def classic_prompts(rom):
    """Pair the pickup silhouette with a control and a single action."""
    import art

    def star(d,x,y):
        d.polygon([(x+dx,y+dy) for dx,dy in
                   [(6,0),(8,4),(13,5),(9,8),(10,13),(6,10),
                    (2,13),(3,8),(0,5),(5,4)]],2)

    def panel(icon,key,word):
        im=Image.new('L',(56 if icon=='trash' else 64,16),1)
        d=ImageDraw.Draw(im)
        if icon=='den':
            star(d,2,1)
        else:
            im.paste(getattr(art,icon)().point(lambda v:v or 1))
        x=18
        for c in key:
            if c=='*':
                star(d,x,1)
                x+=3
            else:
                d.rounded_rectangle((x,2,x+10,13),3,2)
                if c=='v':
                    d.rectangle((x+4,4,x+6,8),1)
                    d.polygon([(x+1,7),(x+9,7),(x+5,11)],1)
                else:
                    stamp(im,x+2,4,c,1)
            x+=12
        if icon=='burger':
            # Show the impact on the floor after the jump and Down press.
            d.line((44,14,61,14),3)
            d.polygon([(45,6),(50,10),(52,4),(55,10),(60,6),(57,12),(48,12)],2)
        if icon=='soda':
            d.line((34,7,44,7),2,2)
            d.line((40,4,44,7,40,10),2,2)
            d.ellipse((48,2,59,13),outline=3)
            d.line((51,5,53,4),3,2)
        if icon=='feather':
            # Two ascending chevrons echo the two A presses.
            for dx,dy in ((44,9),(53,4)):
                d.line((dx,dy+3,dx+4,dy,dx+8,dy+3),3,2)
        for c in word:
            mask=typeface(c).crop((1,0,7,8)).point(lambda v:255 if v else 0)
            im.paste(3,(x+2,4,x+8,12),mask)
            x+=6
        assert x+2<=im.width
        return im

    def store(data,first,im):
        pos=16*(first-128)
        raw=b''.join(tile(im.crop((x,y,x+8,y+8)))
                     for x in range(0,im.width,8) for y in (0,8))
        data[pos:pos+len(raw)]=raw

    # A team wipe costs one life. Use the same heart as the lives counter.
    loss=Image.new('L',(32,16))
    for x,label in enumerate((' ',' ','-','1')):
        loss.paste(chip(label),(8*x,0))
    heart=chip('heart').crop((0,3,8,13)).resize((14,12),0)
    loss.paste(heart,(1,2))
    store(memoryview(rom)[32*1024:33*1024],150,loss)

    # Each bank retains the animated actors and badges. Leave 158-161
    # untouched. The final column of Trash Mode is the live seconds digit.
    for bank,left,right in [(7,panel('den','v','Hold'),panel('trash','*','Run')),
                            (126,panel('burger','Av',''),panel('soda','B','')),
                            (127,panel('feather','AA',''),None)]:
        data=page(rom,bank,True)
        for first,im in ((140,left),(162,right)):
            if im is not None:
                store(data,first,im)
