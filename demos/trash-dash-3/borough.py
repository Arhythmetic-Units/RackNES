"""Road atlas and two-frame street murals. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw, ImageFilter
from tiles import glyph, tile


# A-G west to east, 1-5 north to south. The slash paths form square
# loops so that every junction can be navigated with a single D-pad tap.
BLOCKS = [
    '1:B2 2:D2 3:B4 F1:D4 S:G4 Patrol:A2 4:B1 5:D1 6:F1 Bonus:G1',
    '1:B4 2:B2 3:D4 F1:D2 4:F2 5:D1 S:F1 Patrol:A4 Spill:A2 Heap:A1',
    '1:A2 2:A4 3:C2 F1:C4 4:D4 5:D2 6:E4 F2:E2 7:E1 9:G2 S:G1 Patrol:A1 8:C1',
    '1:F4 2:F2 3:D4 F1:D2 5:B2 4:D1 F2:B1 S:A1 Patrol:G4 6:F1',
    '1:B1 2:B2 3:C1 F1:C2 Lift:D2 4:E2 5:D3 F2:E3 8:E4 9:G3 S:G4 Patrol:A1 6:B4 7:A4',
    '1:B1 2:B2 3:C1 F1:C2 4:D2 5:C3 F2:D3 6:E3 7:D4 F3:E4 8:E5 10:G4 S:G5 Patrol:A1 9:D1',
    '1:A2 2:A3 3:C2 F1:C3 4:D3 5:C4 6:D4 F2:F3 9:F1 8:G3 S:G1 Patrol:A1 7:A4 G1:C1 G2:G4',
    'T1:A3 Barge:B1 Jet:C1 1:E1 2:C2 F1:E2 T2:E4 Final:G4 H1:A4 H2:B4 H3:C4 Cut:G1',
]
# Side paths attach to the nearest main road.
SPURS = ['1-4 6-Bonus','2-Spill','3-8','2-6','2-6','3-9','2-7','T1-H1 1-Cut']
QUEST = ['THE DRUMS ARE GONE','BELLS LOST AT THE STALLS','HORNS OVERBOARD',
         'BASS IN THE BIN','FLUTES ON THE WIND','KEYS FROZEN IN ICE',
         'REEDS UNDER THE VINES','STOP THE COLLECTOR']
CHASE = ['FOLLOW THE SOCK TRAIL','CHASE THE CART','DIVE FOR THE DOCK',
         'CROSS THE CRUSHERS','RIDE THE LIFT','BEAT THE THAW',
         'FIND THE GREENHOUSE','BREACH THE DEPOT']
LANDMARKS = [(9,5),(9,7),(10,7),(2,7),(10,3),(10,4),(6,3),(10,5)]
# Ink, ground, light. Four background palettes share midnight blue.
DYES = [(0x19,0x2a),(0x14,0x25),(0x11,0x2c),(0x16,0x27),
        (0x12,0x31),(0x21,0x3c),(0x0a,0x2a),(0x15,0x26)]


def atlas(streets):
    edges=[]
    moves=[bytearray([255]*99) for _ in range(4)]
    for w,blocks in enumerate(BLOCKS):
        ids={s.id:i for i,s in enumerate(streets) if s.world==w}
        assert set(ids)=={pair.split(':')[0] for pair in blocks.split()}
        for pair in blocks.split():
            key,cell=pair.split(':')
            s=streets[ids[key]]
            s.x=24+32*(ord(cell[0])-65)
            s.y=(40 if w==5 else 56)+32*(int(cell[1])-1)
        roads=[(j,i) for i in ids.values() for j in streets[i].requires if j<99]
        roads.extend(tuple(ids[k] for k in spur.split('-')) for spur in SPURS[w].split())
        for a,b in roads:
            p,q=streets[a],streets[b]
            dx,dy=q.x-p.x,q.y-p.y
            # Draw a bend at the horizontal destination for offset spurs.
            bend=(q.x,p.y)
            if w==7 and p.id=='T1' and q.id=='Barge':
                bend=(p.x,q.y)
            path=[(p.x,p.y),bend,(q.x,q.y)]
            edges.append((w,path))
            for i,j,points in [(a,b,path),(b,a,path[::-1])]:
                x,y=points[0]
                u,v=next(t for t in points if t!=(x,y))
                direction=0 if v<y else 1 if v>y else 2 if u<x else 3
                assert moves[direction][i]==255,(w,streets[i].id,streets[j].id,direction)
                moves[direction][i]=j
        # Simulate the frontier from home. Every regular stop must be
        # reachable before secrets, and every side trip after all rescues.
        home=ids['1' if w<7 else 'T1']
        reached={home}
        for secrets in (False,True):
            pending=True
            while pending:
                pending=False
                for current in tuple(reached):
                    for table in moves:
                        dest=table[current]
                        if dest==255 or dest in reached:
                            continue
                        gates=streets[dest].requires
                        if any(g in reached or (secrets and g>=240) for g in gates):
                            reached.add(dest)
                            pending=True
            assert any(streets[i].goal==1 for i in reached)
        assert reached==set(ids.values())
    return edges,b''.join(moves)


def palette(w):
    a,b=DYES[w%8]
    return bytes([15,2,33,48, 15,a,b,57, 15,6,39,55, 15,12,28,60])


def lettering(im,x,y,message):
    for c in message:
        im.paste(glyph(c),(x,y))
        x+=8


def plant(d,x,y,f,w):
    # Swaying pair of leaves and blinking eyes.
    u=x+5+3*f
    d.line((x+7,y+13,u,y+6),2,2)
    d.ellipse((x+1,y+8+f,x+6,y+11+f),2,1)
    d.ellipse((x+9,y+9-f,x+14,y+12-f),3,1)
    if w==5:
        d.polygon([(u+1,y),(u+6,y+7),(u-4,y+7)],3,2)
    elif w in (1,3,7):
        d.rectangle((u-4,y+1,u+5,y+8),2,1)
        d.line((u-5,y+1,u+6,y+1),3)
    else:
        d.ellipse((u-4,y,u+5,y+9),2,1)
        d.line((u-1,y+1,u+2,y+1),3)
    for i in (u-1,u+2):
        d.line((i,y+4,i,y+6-f),0)


def mural(w,title,streets,edges,f):
    im=Image.new('L',(256,240))
    d=ImageDraw.Draw(im)
    ink=[[0]*16 for _ in range(16)]
    def center(y,msg):
        lettering(im,8*((33-len(msg))//2),y,msg)
    center(16,str(w+1)+'  '+title)
    center(192,QUEST[w])
    center(216,'A GO   START CREW   SEL CITY')
    for y in (32,168,208):
        d.line((8,y,247,y),1)
        d.line((16,y+2,239,y+2),2)
    for j in range(2,11):
        for i in range(16):
            x,y=i*16,j*16
            ink[j][i]=1
            # Canals and piers frame the district.
            if j in (2,10) or i in (0,15) or i==[9,6,7,10,5,9,8,11][w]:
                ink[j][i]=3
                d.rectangle((x,y,x+15,y+15),1)
                for k in (3,11):
                    u=x+2+(k//8^f)*5
                    d.line((u,y+k,u+5,y+k),2)
                    d.point((u+6,y+k-1),3)
            else:
                d.rectangle((x,y,x+15,y+15),1)
                d.line((x+4,y+6,x+5,y+7,x+7,y+5),2)
                d.point((x+11,y+12),2)
    occupied=set()
    for district,path in edges:
        if district!=w:
            continue
        for (x,y),(u,v) in zip(path,path[1:]):
            for a in range(min(x,u),max(x,u)+1,16):
                for b in range(min(y,v),max(y,v)+1,16):
                    occupied.add((a//16,b//16))
        for width,color in ((9,0),(7,2),(3,3)):
            d.line(path,color,width)
        for (x,y),(u,v) in zip(path,path[1:]):
            for a in range(min(x,u),max(x,u)+1,8):
                for b in range(min(y,v),max(y,v)+1,8):
                    d.rectangle((a-1,b-1,a+1,b+1),1)
    for j in range(3,10):
        for i in range(1,15):
            if (i,j) in occupied or ink[j][i]==3:
                continue
            x,y=i*16,j*16
            n=(3*i+5*j+w)%11
            if n in (1,4,7):
                plant(d,x,y,f^(i%2),w)
            elif n in (2,3):
                ink[j][i]=2
                d.rectangle((x+2,y+5,x+13,y+14),0)
                d.rectangle((x+3,y+6,x+12,y+13),2)
                d.polygon([(x,y+6),(x+7,y),(x+15,y+6)],3,0)
                d.rectangle((x+6,y+9,x+9,y+14),0)
                d.point((x+8,y+11),3)
    # A balloon tug hovers over the neighborhood. Its load bobs and
    # the rotor alternates with the canal and orchard.
    a,b=LANDMARKS[w]
    for j in range(b,b+2):
        for i in range(a,a+4):
            assert (i,j) not in occupied,(w,i,j)
            ink[j][i]=2
    x,y=a*16,b*16
    d.rectangle((x,y,x+63,y+31),0)
    for k in range(4):
        u=x+9+k*12
        d.line((u,y+8,u+3,y+19),3)
        d.ellipse((u-5,y+f,u+5,y+11+f),2,1)
        d.line((u-3,y+4+f,u-1,y+2+f),3,2)
    d.polygon([(x+6,y+16),(x+43,y+16),(x+43,y+28),(x+13,y+28)],2,3)
    for k in range(3):
        d.line((x+14+k*7,y+24,x+18+k*7,y+20),1,3)
    d.polygon([(x+44,y+12),(x+52,y+12),(x+61,y+22),(x+61,y+28),(x+44,y+28)],3)
    d.polygon([(x+46,y+14),(x+51,y+14),(x+56,y+20),(x+46,y+20)],1)
    for k in (16,26,48):
        d.ellipse((x+k,y+25,x+k+6,y+31),0,2)
    d.line((x+2,y+15+10*f,x+7,y+25-10*f),3,2)
    for s in streets:
        if s.world!=w:
            continue
        x,y=s.x-8,s.y-8
        ink[y//16][x//16]=2 if s.goal or s.boss else 0
        d.rectangle((x,y,x+15,y+15),0)
        d.rounded_rectangle((x,y,x+15,y+15),4,1,3)
        d.line((x+3,y+13,x+12,y+13),2)
        if s.goal==1:
            d.rectangle((x+2,y+5,x+9,y+10),2,3)
            d.rectangle((x+10,y+7,x+13,y+10),3)
            for k in (4,10):
                d.rectangle((x+k,y+11,x+k+1,y+12),0)
        else:
            label=s.id if s.id.isdigit() else s.id[0]
            lettering(im,x+8-4*len(label),y+4,label)
    return im,ink


def cover(f):
    im=Image.new('L',(256,240))
    d=ImageDraw.Draw(im)
    ink=[[0]*16 for _ in range(16)]
    for j in range(16):
        for i in range(16):
            ink[j][i]=2 if j in (1,2,3,4,11) else 3 if j==13 else 0
    for x in range(0,256,16):
        h=96+16*((x//16*7)%4)
        d.rectangle((x,h,x+14,175),1)
        for y in range(h+4,168,8):
            for k in (2,9):
                d.rectangle((x+k,y,x+k+2,y+3),2 if (y//8+x//16+f)%4==0 else 0)
    # Headphones and a striped mask, leaning over the turntables.
    d.arc((84,77,171,161),180,360,3,4)
    for side in (0,1):
        def poly(points,c):
            d.polygon([(255-x if side else x,y) for x,y in points],c)
        poly([(92,119),(96,84),(123,108)],3)
        poly([(97,114),(99,93),(115,108)],1)
    d.ellipse((89,96,166,157),2,0,3)
    for side in (0,1):
        x=79 if not side else 161
        d.rounded_rectangle((x,113,x+15,143),5,1,0,2)
        d.rectangle((x+4,117,x+11,139),3,2,2)
        x=94 if not side else 128
        d.ellipse((x,113,x+33,140),0)
        d.ellipse((x+10,119,x+21,133),3)
        d.rectangle((x+15,122,x+20,131),0)
        d.point((x+16,124),3)
    d.ellipse((111,131,144,151),3)
    d.ellipse((121,132,134,139),0)
    d.rectangle((72,151,183,175),0)
    for x in (78,142):
        d.ellipse((x,154,x+35,166),1,3)
        d.ellipse((x+11,157,x+23,162),2)
        d.line((x+4,158+f*4,x+9,158+f*4),3)
    for x in (118,124,130,136):
        d.line((x,155,x,167),1)
        y=158+((x//6+f)%2)*5
        d.rectangle((x-1,y,x+1,y+2),3)
    # Slanted lettering with a dark extrusion and highlights.
    for word,x,y,scale in [('TRASH',32,16,3),('DASH',48,48,3),('3',172,16,6)]:
        mask=Image.new('L',(8*len(word),8))
        lettering(mask,0,0,word)
        mask=mask.resize((mask.width*scale,8*scale),0)
        face=Image.new('L',im.size)
        for j in range(mask.height):
            face.paste(mask.crop((0,j,mask.width,j+1)),(x+(mask.height-j)//8,y+j))
        outline=face.filter(ImageFilter.MaxFilter(3))
        im.paste(1,(2,2,258,242),outline.point(lambda a:255 if a else 0))
        im.paste(0,(0,0,256,240),outline.point(lambda a:255 if a else 0))
        for j in range(7*scale):
            stripe=face.crop((0,y+j,256,y+j+1))
            im.paste(3 if j<4*scale else 2,(0,y+j,256,y+j+1),stripe.point(lambda a:255 if a else 0))
    for x in (16,48,192,224):
        for y in (88,112):
            if y==112 and x in (16,224):
                continue
            d.line((x-2,y,x+2,y),3)
            d.line((x,y-2,x,y+2),3)
    lettering(im,48,176,'THE MIDNIGHT PICKUP')
    lettering(im,32,192,'START PLAY     B JUKEBOX')
    lettering(im,64,216,'SELECT  1P   2P')
    return im,ink


def pack(frames,index):
    # Build paired tile IDs. Swapping CHR banks animates the whole atlas
    # without spending any nametable bandwidth during the frame.
    pairs=[]
    lookup={}
    if index<8:
        lock=Image.new('L',(16,16))
        d=ImageDraw.Draw(lock)
        d.rounded_rectangle((3,0,12,11),4,0,2,2)
        d.rectangle((2,6,13,14),2,0)
        d.rectangle((7,9,8,12),0)
        for j in range(96):
            if j<4:
                x,y=j%2*8,j//2*8
                data=tile(lock.crop((x,y,x+8,y+8)))
            else:
                data=tile(glyph(chr(j)))
            pairs.append((data,data))
            lookup[pairs[-1]]=j
    table=bytearray()
    for y in range(0,240,8):
        for x in range(0,256,8):
            pair=tuple(tile(im.crop((x,y,x+8,y+8))) for im,_ in frames)
            if pair not in lookup:
                lookup[pair]=len(pairs)
                pairs.append(pair)
            table.append(lookup[pair])
    ink=frames[0][1]
    for y in range(0,16,2):
        for x in range(0,16,2):
            table.append(sum(ink[y+j][x+i]<<(i*2+j*4) for i in range(2) for j in range(2)))
    return table,[b''.join(p).ljust(4096,b'\0') for p in zip(*pairs)]
