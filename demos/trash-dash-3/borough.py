"""Road atlas and two-frame street murals. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw
from tiles import FONT, glyph, tile
import sleeve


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
# Crumbs writes one line on arrival, after the first clear and at the truck.
QUEST = ['Weeks alone in my bin','We broke into the market',
         'The tide brought us a boot','Some nights I go quiet',
         'We raided the dead letters','The pier froze over',
         'We dug up a whole garden','Tonight I knocked on her bin']
CHASE = ['Lint got me with a red sock','Pop Top stole an orange',
         'Yellow rubber and my size','Lint sits with me anyway',
         'A blue envelope for Lint','Zip Tie found a purple sled',
         'Violets in a cracked sink','We tailed the last truck']
BOARD = ['Steal it back off the truck','We pinched the whole crate',
         'The other boot is on deck','We split a green apple',
         'I slipped the sock inside','Four tails on one sled',
         'We stole the sink too','One last raid before dawn']
assert all(len(page)==8 and all(len(line)<=28 for line in page)
           for page in (QUEST,CHASE,BOARD))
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
    if w<8:
        a,b=DYES[w]
        return bytes([15,2,33,48, 15,a,b,55, 15,6,38,55, 15,1,33,60])
    return sleeve.COLORS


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


def landmark(w,f):
    """A different skyline and working storefront in every neighborhood."""
    im=Image.new('L',(64,32),3)
    d=ImageDraw.Draw(im)
    d.rectangle((0,24,63,31),1)
    d.line((0,24,63,24),0)
    for x in (1,45):
        d.ellipse((x,17,x+17,27),2,0)
        d.arc((x+3,19,x+14,25),185,270,3,2)
    if w==0:
        # Twin front loaders with tumbling socks.
        d.rectangle((9,6,54,28),2,0,2)
        for x in (12,33):
            d.rectangle((x,10,x+18,26),3,0)
            d.ellipse((x+3,12,x+15,24),1,0,2)
            d.arc((x+5,14,x+13,22),35+180*f,160+180*f,3,2)
            d.rectangle((x+15,11,x+16,12),2)
        d.rounded_rectangle((6,2,57,9),3,1,0)
        lettering(im,16,2,'WASH')
        for x,y in ((0,9),(55,12),(60,4)):
            d.ellipse((x,y-2*f,x+3,y+3-2*f),3,1)
    elif w==1:
        d.rectangle((9,9,54,28),1,0)
        for i in range(8):
            x=8+i*6
            d.polygon([(x,11),(x+5,11),(x+5,14),(x+2,17),(x,14)],3 if i%2 else 2,0)
            d.ellipse((x,19+i%2,x+5,24),2+(i+f)%2,0)
        d.polygon([(6,11),(15,2),(48,2),(57,11)],2,0)
        d.rectangle((6,24,57,28),2,0)
    elif w==2:
        d.polygon([(22,27),(26,9),(37,9),(41,27)],2,0,2)
        d.rectangle((24,16,39,19),3,0)
        d.rectangle((24,5,39,11),0)
        d.rectangle((27,6,36,9),3 if f else 2)
        d.polygon([(21,5),(31,0),(42,5)],1,0)
        d.line((31,22,31,26),0,3)
        for x in (4,45):
            d.line((x,7+f*3,x+4,10+f*3,x+8,7+f*3),0)
    elif w==3:
        d.rounded_rectangle((12,8,51,29),6,2,0,2)
        d.rectangle((8,4+f*3,55,10+f*3),1,0,2)
        d.arc((23,0+f*3,40,8+f*3),180,360,0,2)
        for x in (22,36):
            d.ellipse((x,13,x+5,20),0)
            d.point((x+1,15),3)
        d.arc((28,18,35,23),0,180,0)
    elif w==4:
        d.polygon([(3,12+f*3),(60,1),(30,27+f),(23,18+f)],2,0,2)
        d.line((23,18+f,60,1,17,15+f),0)
        d.line((16,15+f,16,24,23,18+f),1,2)
    elif w==5:
        d.pieslice((10,5,52,46),180,360,3,0,2)
        for y in (13,19,25):
            d.line((15,y,46,y),1)
        for x in range(19,46,8):
            d.line((x,14,x,18),1)
        d.rounded_rectangle((25,17,38,28),4,0,2,2)
        for x,y in ((4,6),(54,10),(47,2)):
            d.line((x-2,y+f,x+2,y+f),1)
            d.line((x,y-2+f,x,y+2+f),1)
    elif w==6:
        d.pieslice((8,3,55,46),180,360,2,0,2)
        d.arc((19,3,44,45),180,360,0)
        d.line((31,3,31,22),0)
        d.rectangle((7,22,56,28),1,0)
        for x in (15,24,33,42):
            d.ellipse((x,15+f,x+6,21+f),3,0)
            d.point((x+3,18+f),1)
    else:
        for x in (10,41):
            d.rectangle((x,5,x+12,28),1,0,2)
            d.line((x+3,7,x+9,7),3)
            for y in (11,18):
                d.rectangle((x+4,y,x+8,y+2),2+f)
        d.rectangle((20,12,43,29),2,0,2)
        d.arc((25,17,38,33),180,360,0,3)
        d.polygon([(26,10),(24,1),(30,6),(32,1),(35,6),(40,1),(38,10)],2,0)
    return im


def marker(street):
    return street.id if len(street.id)<=2 else street.id[0]


def mural(w,title,streets,edges,f):
    im=Image.new('L',(256,240))
    d=ImageDraw.Draw(im)
    ink=[[0]*16 for _ in range(16)]
    def center(y,msg):
        lettering(im,8*((33-len(msg))//2),y,msg)
    # Keep each live label inside its own PPU attribute band. The
    # destination and the controller strip stay put when a gate opens.
    ink[1]=[2]*16
    ink[11]=[3]*16
    ink[13]=[3]*16
    ink[14]=[2]*16
    center(16,str(w+1)+'  '+title)
    center(192,QUEST[w])
    for x,key,action in ((16,'A','Run'),(64,'Start','Crew'),(152,'Select','City')):
        d.rounded_rectangle((x,224,x+8*len(key)-1,231),2,3)
        for i,c in enumerate(key):
            mask=typeface(c).point(lambda v:255 if v else 0)
            if key=='A':
                mask=Image.new('L',(8,8))
                pen=ImageDraw.Draw(mask)
                pen.line([(2,6),(2,2),(3,1),(4,1),(5,2),(5,6)],255)
                pen.line((2,4,5,4),255)
            im.paste(0,(x+8*i,224,x+8*i+8,232),mask)
        lettering(im,x+8*(len(key)+1),224,action)
    for y in (10,26,179,204,218):
        d.line((16,y,239,y),1)
    for x in (16,232):
        for y in (10,26,179,204,218):
            d.line((x,y,x+7,y),2)
    for x,sign in ((16,1),(239,-1)):
        d.polygon([(x,184),(x+6*sign,187),(x,191)],2+f)
    occupied=set()
    paths=[path for district,path in edges if district==w]
    for path in paths:
        for (x,y),(u,v) in zip(path,path[1:]):
            for a in range(min(x,u),max(x,u)+1,16):
                for b in range(min(y,v),max(y,v)+1,16):
                    occupied.add((a//16,b//16))
    a,b=LANDMARKS[w]
    blocks={(i,j) for i in range(a,a+4) for j in range(b,b+2)}
    assert not blocks&occupied
    # Islands taper at the corners. Crossings use rope bridges.
    for j in range(2,11):
        river=(5,8,6,9,10,8,4,7)[w]+int(j<5)-int(j>7)
        for i in range(16):
            x,y=i*16,j*16
            coast=i in (0,15) or j in (2,10) or (i in (1,14) and j in (3,9))
            water=(coast or i==river or (w==2 and i==river-1))
            if water:
                ink[j][i]=3
                d.rectangle((x,y,x+15,y+15),1)
                for k in (3,11):
                    u=x+1+((k//8)^f)*5
                    d.line((u,y+k,u+3,y+k-1,u+6,y+k),2)
                    d.point((u+3,y+k-1),3)
                if (i,j) in occupied:
                    d.rectangle((x,y,x+15,y+15),0)
                    for k in range(1,15,4):
                        d.rectangle((x+k,y+1,x+k+2,y+14),2)
                continue
            ink[j][i]=1
            d.rectangle((x,y,x+15,y+15),3)
            if (i,j) in occupied or (i,j) in blocks:
                continue
            n=(i+2*j+w)%9
            if n in (0,1,2,6):
                d.ellipse((x+1,y+10,x+14,y+14),2)
                plant(d,x,y,f^(i%2),w)
            elif n in (4,5):
                ink[j][i]=2
                d.rectangle((x+2,y+5,x+13,y+14),2,0)
                d.polygon([(x,y+7),(x+7,y),(x+15,y+7)],1,0)
                d.line((x+3,y+5,x+7,y+1),2)
                d.rectangle((x+5,y+9,x+9,y+14),0)
                d.point((x+8,y+11),3)
                d.rectangle((x+10,y+9,x+11,y+10),3-f)
            else:
                for k in (2,10):
                    d.line((x+k,y+k+1,x+k+1,y+k+2,x+k+3,y+k),2)
    for path in paths:
        for width,color in ((9,0),(7,2),(3,3)):
            d.line(path,color,width)
        for (x,y),(u,v) in zip(path,path[1:]):
            for xx in range(min(x,u),max(x,u)+1,8):
                for yy in range(min(y,v),max(y,v)+1,8):
                    d.rectangle((xx-1,yy-1,xx+1,yy+1),0)
    for i,j in blocks:
        ink[j][i]=2
    im.paste(landmark(w,f),(a*16,b*16))
    for s in streets:
        if s.world!=w:
            continue
        x,y=s.x-8,s.y-8
        ink[y//16][x//16]=2 if s.goal or s.boss else 0
        d.rectangle((x,y,x+15,y+15),0)
        d.rounded_rectangle((x,y,x+15,y+15),4,1,3)
        d.line((x+3,y+13,x+12,y+13),2)
        if s.goal==1:
            d.polygon([(x+2,y+4),(x+5,y+7),(x+8,y+2),(x+10,y+7),
                       (x+13,y+4),(x+11,y+11),(x+4,y+11)],3,0)
        else:
            label=marker(s)
            lettering(im,x+8-4*len(label),y+4,label)
    return im,ink


def pack(frames,index):
    # Build paired tile IDs. Swapping CHR banks animates the whole atlas
    # without spending any nametable bandwidth during the frame.
    pairs=[]
    lookup={}
    if index<8:
        for j in range(123):
            data=tile(typeface(chr(j))) if chr(j) not in "-:" else bytes(16)
            pairs.append((data,data))
            lookup[pairs[-1]]=j
    # Only live ASCII labels need fixed slots. Reuse blank control
    # codes and punctuation for scenery, preserving the space tile.
    free=[i for i in reversed(range(len(pairs))) if i!=32 and not any(pairs[i][0])]
    if pairs:
        lookup[(bytes(16),bytes(16))]=32
    table=bytearray()
    for y in range(0,240,8):
        for x in range(0,256,8):
            pair=tuple(tile(im.crop((x,y,x+8,y+8))) for im,_ in frames)
            if pair not in lookup:
                if free:
                    slot=free.pop()
                    lookup[pair]=slot
                    pairs[slot]=pair
                else:
                    lookup[pair]=len(pairs)
                    pairs.append(pair)
            table.append(lookup[pair])
    if index<8:
        # Co-op poses use the fourth page. Keep the map key and barriers
        # immediately below it at fixed indices in both animation banks.
        assert len(pairs)<=180, (index,len(pairs))
        pairs.extend([(bytes(16),)*2]*(180-len(pairs)))
        pairs.extend((t,t) for t in road_icons())
    ink=frames[0][1]
    for y in range(0,16,2):
        for x in range(0,16,2):
            table.append(sum(ink[y+j][x+i]<<(i*2+j*4) for i in range(2) for j in range(2)))
    return table,[b''.join(p).ljust(4096,b'\0') for p in zip(*pairs)]


def road_cells(w,streets,edges):
    """Return the 16-pixel blocks between stops, including bends once."""
    nodes={(s.x,s.y):i for i,s in enumerate(streets) if s.world==w}
    occupied=set(nodes)
    for district,path in edges:
        if district!=w:
            continue
        cells=[]
        for (x,y),(u,v) in zip(path,path[1:]):
            for a in range(min(x,u),max(x,u)+1,16):
                for b in range(min(y,v),max(y,v)+1,16):
                    if (a,b) not in (path[0],path[-1]) and (a,b) not in cells:
                        assert (a,b) not in occupied
                        cells.append((a,b))
                        occupied.add((a,b))
        assert cells
        yield nodes[path[0]],nodes[path[-1]],cells


def road_icons():
    arrow=Image.new('L',(8,8))
    d=ImageDraw.Draw(arrow)
    d.polygon([(0,4),(3,0),(4,0),(7,4)],3)
    d.rectangle((3,4,4,7),3)
    for angle in (0,180,90,270):
        yield tile(arrow.rotate(angle))
    plate=Image.new('L',(16,16),3)
    d=ImageDraw.Draw(plate)
    d.ellipse((6,6,9,9),0)
    yield from quarters(plate)

    # A light cross on black remains legible over water and at night.
    # Four tiles share one address. The bottom pair is one PPU row lower.
    plate=Image.new('L',(16,16),3)
    d=ImageDraw.Draw(plate)
    d.rounded_rectangle((2,2,13,13),3,0)
    for left,right in ((5,10),(10,5)):
        d.line((left,5,right,10),3,2)
    yield from quarters(plate)


def quarters(plate):
    for y in (0,8):
        for x in (0,8):
            yield tile(plate.crop((x,y,x+8,y+8)))


def blocked_roads(w,streets,edges):
    data=bytearray()
    for a,b,cells in road_cells(w,streets,edges):
        # Put the barrier first, then fill the remaining stretch with dots.
        cells.insert(0,cells.pop(len(cells)//2))
        data.extend((a,b,2*len(cells)))
        for x,y in cells:
            addr=0x2000+(y//8-1)*32+x//8-1
            data.extend(addr.to_bytes(2,'big'))
    assert len(data)<256
    return data+b'\xff'


def directions(streets):
    """Three caption rows per destination, using the actual campaign gates."""
    result=bytearray()
    for s in streets:
        gates=s.requires
        top='LOCKED / '+s.name
        line=detail=''
        if gates==(250,):
            line='Beat all six roads'
            detail='in Washday Row'
        elif gates==(251,):
            line='Raise all 8 district flags'
            detail='Beat each flag road'
        elif gates and gates[0]>=240:
            a,b=[t.id for t in streets if t.world==s.world and t.dock]
            line=f'Finish a den in {a} or {b}'
            detail='Hold Down on a star board'
        elif len(gates)==2:
            a,b=[streets[i] for i in gates]
            line=f'Beat {a.id} or {b.id}'
            detail=f'{a.name.title()} / {b.name.title()}'
        elif gates:
            target=streets[gates[0]]
            line='Beat '+target.name.title()
            detail='Look for '+marker(target)+' on the map'
        for text,width in ((top,24),(line,28),(detail,28)):
            assert len(text)<=width,text
            assert set(text)<=set(FONT)-set('-:')|set(SMALL)|{' '},text
            result.extend(text.center(width).encode())
    return result
