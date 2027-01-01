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
        if len(street.keys)>=29:
            # Keep the three stacked routes distinct. A spring and its
            # mandatory headroom would force a whole wave onto the road.
            springs.clear()
            floor=[13]*128
        if street.world==5 and street.id=='F1':
            floor[68:76]=[13]*8
        for x in (21,22,23,64,65,66,67):
            floor[x]=13
    # Separate skyline decoration from the obstacle random stream.
    decor=Random(37+stage)
    for x in range(1,121,12 if stage<3 else 9):
        art(x,decor.choice((7,7,8,9)),22,4,4,1)
    art(4,1,10,4,3,0)
    for x in range(12,107,32):
        art(x,4,50,6,2,1)
    for x in range(16,128):
        cells[x][:4]=cells[x%16][:4]
        colors[x][:4]=colors[x%16][:4]
    if ship or room==2:
        for x in range(0,125,4):
            art(x,7,22,4,4,1)
    # The opening fork gets three composed courses. The ground route
    # always works without a shield, a dash or a particular runner.
    opening=stage<3
    if opening:
        floor=[13]*128
        terraces=(
            ((33,5,12),(51,6,12),(77,4,12),(81,5,11),(86,4,12)),
            ((12,6,12),(29,4,12),(33,5,11),(38,4,10),(52,7,11),
             (72,4,12),(76,6,11),(86,5,10),(94,6,11)),
            ((34,6,12),(57,3,12),(82,5,11),(97,4,12)))
        for x,n,h in terraces[stage]:
            floor[x:x+n]=[h]*n
        springs=(set(),set(),{12,38,75,94})[stage]
    # Each neighborhood teaches a different high route. The final
    # measure leaves a runway for a jump at the bell.
    motif=(int(street.id) if street.id.isdigit() else stage)%3
    if not room and not opening and not street.water and not ship and len(street.keys)<20:
        if street.world==0:
            springs.update((26,56,85))
        elif street.world==1:
            for x in (31,79):
                floor[x:x+6]=[12,11,11,11,11,12]
        elif street.world==3:
            for x in (28,77):
                floor[x:x+9]=[12,12,11,11,10,10,11,12,12]
        elif street.world==4:
            springs.update((26,54,78,94))
        elif street.world==5:
            floor[84:93]=[12]*9
        elif street.world==6:
            springs.update((27,76))
        springs={x for x in springs if floor[x]<15}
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
        if decor.randrange(7)==0 and x not in springs and not opening:
            put(x,h-1,6 if x%2 else 9,1)
    if room==2:
        art(4,4,50,6,2,3)
    elif room==1:
        for x in range(6,39,2):
            spawn(x,12-(x//6)%3,1)
        art(41,9,38,3,4,3)
    else:
        if opening:
            # Sock Hop teaches a low hop then repeats the arc over a
            # walker. Tin Roof links staircases. Lint Trap's launch pads
            # first offer a safe preview, then a choice of two landings.
            ledges=(
                ((11,10,5),(43,10,4),(49,8,6),(88,8,6)),
                ((12,9,5),(43,7,6),(51,8,4),(81,7,4),(89,6,6)),
                ((16,7,4),(43,6,6),(51,8,4),(79,6,5),(89,8,5),(99,6,4)))
            for x,y,n in ledges[stage]:
                for i in range(n):
                    put(x+i,y,5,3)
        elif not street.water and not ship and len(street.keys)<20:
            # (offset, row, length) in the two long sections. Rotate
            # the answer between streets so the return is a new jump.
            patterns=(
                ((1,9,3),(6,7,5),(14,8,3),(19,6,4),(25,8,3)),
                ((0,8,7),(9,9,3),(14,7,7),(24,9,4)),
                ((0,9,4),(6,7,2),(11,6,3),(16,7,2),(21,9,5)),
                ((0,7,6),(9,6,6),(18,7,6)),
                ((1,6,3),(8,5,3),(15,7,3),(23,5,4)),
                ((0,8,9),(13,7,5),(22,9,6)),
                ((0,8,3),(5,6,5),(12,8,3),(17,6,5),(25,9,3)),
                ((0,7,3),(6,9,4),(13,7,4),(19,9,4),(25,7,3)))
            for x in range(9,13+motif):
                put(x,9-motif,5,3)
            for start,shift in ((27,0),(75,motif+1)):
                for offset,y,width in patterns[(street.world+shift)%8]:
                    for x in range(start+offset,start+offset+width):
                        if any(k-1<=x<=k+4 for k in springs):
                            continue
                        put(x,min(y,floor[x]-4),5,3)
        else:
            for x in (9,29,39,49,79,89,99):
                y=((9,8,7,8),(8,9,8,7),(7,9,7,9),(9,9,7,7))[stage%4][(x//10+street.world)%4]
                for j in range(3+rng.randrange(3)):
                    if len(street.keys)>=20 and x!=99:
                        continue
                    if not any(k-1<=x+j<=k+4 for k in springs):
                        put(x+j,y,5,3)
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
        for x in range(20,25) if street.dock else ():
            put(x,9,3 if x==22 and street.dock else 5,3)
        art(66,11,62,1,2,3)
        art(109,9,38,3,4,3)
        if not street.boss and not street.water:
            for x in range(103,106):
                put(x,9,5,3)
        if opening:
            spawn((28,7,6)[stage],12,5)
        else:
            spawn(5,12,5)
        spawn(70 if opening else 68,12,5)
        # Incinerator and the last district's heaviest crossfires have a
        # trash bag above the shield. Jump to take the magnet route.
        if ((street.world==7 and street.id in ('T1','F1','Barge','T2'))
                or (street.world==4 and street.id=='F2')):
            spawn(9,10,6)
            spawn(72,10,6)
        if not opening:
            spawn(46,12 if floor[46]==13 else 5,6)
        pool=[x for x in range(8,108) if x not in (21,22,23,46,63,64,65,66,67,68)
              and x not in springs and floor[x]<15 and not cells[x][15]]
        roster=[k for k in street.keys if FAMILIES[k]!='B']
        if opening:
            pool=((21,39,58,83),(18,31,40,53,74,87,98),
                  (18,30,41,54,61,79,88,101))[stage]
            assert len(pool)==len(roster)
        else:
            rng.shuffle(roster)
        if len(roster)>=20:
            pool=[x for x in pool if x>12 and not 69<=x<=74]
        elif not opening:
            # Separate encounters with space to recover at the flag,
            # inspect the den door and line up the bell jump.
            pool=[x for x in pool if 12<=x<=100 and not 60<=x<=71
                  and not (street.dock and 18<=x<=25)]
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
                if lane and not (street.dock and 19<=x<=25):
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
                if len(roster)>=29:
                    # Flying patrols weave through gaps between the decks.
                    y=(6,9,4)[n%3]
                else:
                    y-=4 if kind==8 else 2
            if street.water and family!='T':
                y=rng.randrange(4,12)
            while cells[x][y] in (1,2,3,5,8):
                y-=1
            spawn(x,y,kind,key)
        if opening:
            trails=(
                ((5,12),(7,12),(9,11),(11,9),(15,9),(19,11),(22,10),(24,11),
                 (33,11),(35,11),(43,9),(45,9),(50,7),(54,7),(63,12),
                 (77,11),(81,9),(85,9),(88,7),(93,7)),
                ((9,11),(12,8),(16,8),(22,8),(29,11),(34,10),(38,9),
                 (43,6),(48,6),(56,10),(72,11),(76,10),(81,6),(84,6),
                 (89,5),(94,5),(99,10)),
                ((9,12),(14,9),(16,6),(19,6),(22,8),(35,11),(40,9),
                 (43,5),(48,5),(52,7),(58,11),(73,12),(77,9),(80,5),
                 (83,5),(89,7),(93,7),(96,9),(99,5)))
            for x,y in trails[stage]:
                spawn(x,y,1)
        for x in range(4,103,2) if not opening else ():
            # Small phrases, not a dotted stripe. Mark takeoff and
            # landing even when the regular trail falls silent.
            near_gap=any(h==15 for h in floor[x-2:x+3])
            if not near_gap and x-2 not in springs and x-4 not in springs:
                if (x//2+stage)%8>=3 or 60<=x<=70:
                    continue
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
        if not street.water and not street.boss:
            for x,y in ((103,8),(105,8),(107,7)):
                if not cells[x][15] and cells[x][y] not in (1,2,3,5,8):
                    spawn(x,y,1)
        assert sorted(k for k in keys if k)==sorted(roster)
        for column in cells:
            if column[15]:
                assert column[column[15]%16] not in (1,2,3,5,8)
    attrs=bytes(sum(colors[x+i][y+j]<<(i*2+j*4) for i in range(2) for j in range(2))
                for x in range(0,128,2) for y in range(0,16,2))
    return b''.join(cells)+attrs,keys


def note_spots(terrain):
    # Prefer a clear landing above an elevated route. Keep flight
    # space above each pickup and stay out of the parallax split.
    for start in (10,44,87):
        choices=[]
        for x in range(start,start+10):
            col=terrain[x*16:x*16+16]
            for y in range(5,11):
                if any(t in (1,2,3,5,7,8) for t in col[y-1:y+1]):
                    continue
                if col[15] and abs(col[15]%16-y)<2:
                    continue
                cost=(0 if col[y+1]==5 else 10)+abs(y-8)+abs(x-start-4)
                choices.append((cost,x,y))
        _,x,y=min(choices)
        yield x,y*16+3


def levels(streets):
    data=bytearray(40*8192)
    spots=[]
    for i,s in enumerate(streets+[streets[0],streets[-1]]):
        page,slot=divmod(i,3)
        base=page*8192
        terrain,keys=layout(i,s,max(0,i-98))
        assert len(terrain)==2560
        if i<99:
            spots.append(list(note_spots(terrain)))
        start=base+2560*slot
        data[start:start+2560]=terrain
        start=base+7680+128*slot
        data[start:start+128]=keys
    notes=[row[i] for i in range(3) for row in spots]
    return data,bytes(x for x,y in notes),bytes(y for x,y in notes)
