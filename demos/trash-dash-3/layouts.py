"""Pack three scrolling runs per bank. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from random import Random
from campaign import FAMILIES


def layout(stage, street, room=0):
    rng=Random(871+stage)
    cells=[bytearray(16) for _ in range(128)]
    colors=[bytearray(16) for _ in cells]
    keys=bytearray(128)

    def put(x,y,v,c):
        cells[x][y],colors[x][y]=v,c

    def art(x,y,start,width,height,color):
        for j in range(height):
            for i in range(width):
                put(x+i,y+j,start+i+j*width,color)

    def spawn(x,y,kind,key=0):
        assert not cells[x][15] and cells[x][y] not in (1,2,3,5,8)
        cells[x][15]=kind*16+y
        keys[x]=key
        if kind==1:
            assert 4<=y<14
            put(x,y,7,3)

    floor=[13]*128
    ship=street.ship
    springs=set()
    if not room:
        for j in range(8):
            x=10+j*12+rng.randrange(4)
            if 18<=x<=25 or 55<=x<=69:
                continue
            if (j+stage)%3==0 and not street.water:
                gap=2 if street.world<3 else 3
                if stage and x>=26 and not 68<=x<=78:
                    floor[x:x+gap]=[15]*gap
                    springs.add(x-3)
                elif stage:
                    floor[x:x+3]=[12]*3
            else:
                height=1+rng.randrange(2)
                floor[x:x+4]=[13-height]*4
        if street.world==5 and street.id=='F1':
            floor[68:76]=[13]*8
        for x in (21,22,23,64,65,66,67):
            floor[x]=13
    # Separate skyline decoration from the obstacle random stream.
    decor=Random(37+stage)
    for x in range(1,121,7):
        art(x,decor.choice((7,7,8,9)),22,4,4,1)
    art(4,1,10,4,3,0)
    for x in range(13,120,24):
        art(x,4,50,6,2,1)
    for x in range(16,128):
        cells[x][:4]=cells[x%16][:4]
        colors[x][:4]=colors[x%16][:4]
    if ship or room==2:
        for x in range(0,125,4):
            art(x,7,22,4,4,1)
    if stage==0:
        floor=[13]*128
        for x,h in ((30,12),(39,11),(73,12),(89,11),(96,12)):
            floor[x:x+4]=[h]*4
        springs={26,56,85}
    for x,h in enumerate(floor):
        if h==15:
            continue
        for y in range(h,15):
            put(x,y,2 if y>h else 8 if x in springs else 1,2)
        for base in range(10,13):
            if base<h and cells[x][base] in (34,35,36,37):
                for y in range(base+1,h):
                    put(x,y,cells[x][base],1)
                break
        if decor.randrange(4)==0 and x not in springs:
            put(x,h-1,6 if x%2 else 9,1)
    if room==2:
        art(4,4,50,6,2,3)
    elif room==1:
        for x in range(6,39,2):
            spawn(x,12-(x//6)%3,1)
        art(41,9,38,3,4,3)
    else:
        for x in range(9,103,10):
            if x in (19,59,69):
                continue
            # Stagger the height of the upper route across each district.
            phrase=((9,8,7,8),(8,9,8,7),(7,9,7,9),(9,9,7,7))[stage%4]
            y=phrase[(x//10+street.world)%4]
            for j in range(3+rng.randrange(3)):
                if len(street.keys)>=20 and x!=99:
                    continue
                if not any(s-1<=x+j<=s+4 for s in springs):
                    put(x+j,y,5,3)
        if stage==0:
            # A gentle ascent, a sheltered checkpoint and a last staircase.
            for x in range(8,105):
                for y in range(7,10):
                    if cells[x][y]==5:
                        put(x,y,0,0)
            for x,y,n in ((10,10,4),(15,8,3),(29,7,5),(38,8,3),
                          (49,10,4),(54,8,2),(59,6,4),(73,9,4),
                          (79,7,3),(88,7,4),(98,9,5)):
                for i in range(n):
                    put(x+i,y,5,3)
        if ship:
            for x in range(1,9):
                put(x,6,5,3)
        # Dedicated obstacle phrases. All street geometry is packed
        # before generating actor placement and cookie trails.
        if street.id in ('Lift','6') and street.world in (3,4):
            for j in range(4):
                for x in range(28+j*4,31+j*4):
                    put(x,10-2*j,5,3)
        if street.id=='7' and street.world==6:
            for x in range(25,99,8):
                put(x,10,5,3)
        if street.water:
            for x in (12,25,38,51,77,90):
                for y in range(4,7+x%3):
                    put(x,y,2,2)
                for y in range(10,13):
                    put(x+4,y,2,2)
        for x in range(20,25):
            put(x,9,3 if x==22 and street.dock else 5,3)
        art(66,11,62,1,2,3)
        art(109,9,38,3,4,3)
        spawn(5,12,5)
        spawn(68,12,5)
        # In the last district the heaviest crossfires have a
        # ground-level trash bag. Commit to the lower lane to take it.
        if street.world==7 and street.id in ('T1','F1','Barge','T2'):
            spawn(6,12,6)
            spawn(69,12,6)
        spawn(46,12 if floor[46]==13 else 5,6)
        pool=[x for x in range(8,108) if x not in (21,22,23,46,63,64,65,66,67,68)
              and x not in springs and floor[x]<15]
        roster=[k for k in street.keys if FAMILIES[k]!='B']
        rng.shuffle(roster)
        if stage==0:
            roster.sort(key=lambda k:k!=0x72)
        if stage==0 or len(roster)>=20:
            pool=[x for x in pool if x>12 and not 69<=x<=74]
        for n,key in enumerate(roster):
            x=pool[int((n+0.5)*len(pool)/len(roster))]
            y=floor[x]-1
            family=FAMILIES[key]
            if family=='T':
                kind=13
                y=8
            elif family=='P':
                kind={0x33:10,0x39:4,0x42:7,0x43:11,0x53:12,0x6e:7,0x6f:3,
                      0x71:4,0x77:3,0x7e:7,0x80:3,0x9e:12,0x9f:8}.get(key,2)
            elif family=='R':
                kind=10 if key>=0xa0 or key in (0x31,0x32,0x56,0x57) else 9
            elif family=='M':
                kind=8 if key in (0x73,0x74,0x83,0xaf,0x62,0x61) else 7 if key in (0x2b,0x64) else 9
            else:
                kind=12
            # Stack dense waves on two raised runs. A low lane stays
            # clear beneath the gantries. Keep flying foes airborne.
            if (len(roster)>=20 or ship) and not street.water and kind not in (3,8,13):
                lane=(n+1)%(3 if len(roster)>=29 else 2)
                if lane and x not in range(19,26) and x not in range(60,70):
                    y=8 if lane==1 else 5
                    if any(s-1<=x<=s+3 for s in springs):
                        y=floor[x]-1
                    for xx in range(x-1,x+2):
                        if y>8 or any(s-1<=xx<=s+3 for s in springs):
                            continue
                        if not cells[xx][15] or cells[xx][15]%16!=y+1:
                            put(xx,y+1,5,3)
            if kind==13:
                y=(6,8,10)[n%3]
            if kind in (3,8):
                y-=4 if kind==8 else 2
            if street.water and family!='T':
                y=rng.randrange(4,12)
            while cells[x][y] in (1,2,3,5,8):
                y-=1
            spawn(x,y,kind,key)
        for x in range(4,109,2):
            if not cells[x][15] and x!=66:
                # Trace suspended runs and show a safe arc across gaps.
                ledges=[j for j in range(6,11) if cells[x][j]==5]
                if ledges and (x//12+stage)%3!=1:
                    y=ledges[0]-1
                elif any(h==15 for h in floor[x-2:x+3]):
                    y=9 if floor[x]==15 else 10
                elif x-2 in springs or x-4 in springs:
                    y=7 if x-4 in springs else 9
                else:
                    y=floor[x]-1
                while cells[x][y] in (1,2,5,8):
                    y-=1
                if y<4:
                    continue
                spawn(x,y,1)
        assert sorted(k for k in keys if k)==sorted(roster)
        for column in cells:
            if column[15]:
                assert column[column[15]%16] not in (1,2,3,5,8)
    attrs=bytes(sum(colors[x+i][y+j]<<(i*2+j*4) for i in range(2) for j in range(2))
                for x in range(0,128,2) for y in range(0,16,2))
    return b''.join(cells)+attrs,keys


def levels(streets):
    data=bytearray(40*8192)
    for i,s in enumerate(streets+[streets[0],streets[-1]]):
        page,slot=divmod(i,3)
        base=page*8192
        terrain,keys=layout(i,s,max(0,i-98))
        assert len(terrain)==2560
        start=base+2560*slot
        data[start:start+2560]=terrain
        start=base+7680+128*slot
        data[start:start+128]=keys
    return data
