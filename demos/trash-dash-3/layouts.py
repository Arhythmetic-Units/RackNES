"""Pack three scrolling runs per bank. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from random import Random
from campaign import FAMILIES
from dens import DENS
from coast import PLANS as COAST
from heights import PLANS as HEIGHTS
from finale import PLANS as FINALE


# All coordinates are in 16-pixel cells. Ground runs and ledges are
# (left, width, top). Actor slots follow the non-boss manifest order.
OPENING={
    1: dict(
        idea="Follow the first cookie arc, then tap jump between the two high steps.",
        ground=[(33,5,12),(51,6,12),(77,4,12),(81,5,11),(86,4,12)],
        ledges=[(11,5,10),(43,4,10),(49,6,8),(88,6,8)],
        springs=[],foes=[21,39,58,83],bags=[(79,11)],
        cookies=[(7,12),(9,11),(11,9),(50,7),(54,7),(88,7),(93,7)]),
    2: dict(
        idea="Climb the tin steps and leap from the roof to the hanging boards.",
        ground=[(12,6,12),(29,4,12),(33,5,11),(38,4,10),(52,7,11),
                (72,4,12),(76,6,11),(86,5,10),(94,6,11)],
        ledges=[(12,5,9),(43,6,7),(51,4,8),(81,4,7),(89,6,6)],
        springs=[],foes=[18,31,40,53,74,87,98],
        cookies=[(29,11),(34,10),(38,9),(48,6),(81,6),(84,6)]),
    3: dict(
        idea="Ride the springs up and steer toward the next landing.",
        ground=[(34,6,12),(57,3,12),(82,5,11),(97,4,12)],
        ledges=[(16,4,7),(43,6,6),(51,4,8),(79,5,6),(89,5,8),(99,4,6)],
        springs=[12,38,75,94],foes=[18,30,41,54,61,79,88,101],
        cookies=[(14,9),(16,6),(48,5),(77,9),(80,5)])
}
PLANS=OPENING | COAST | HEIGHTS | FINALE


# Physics and animated terrain cues use the same set of course names.
FIELDS={'SYRUP SLICK':1, 'PAPER PLANES':2, 'HEADWIND':3, 'CROSS DRAFT':4,
        'THIN AIR':5, 'POLLINATION':6}


# Item keys occupy the same column table as encounter IDs. Most streets
# offer a single form. The runner can carry it into the next street.
BURGER, SODA, FEATHER, SOCK, MAGNET = range(1,6)
SPECIALS = {
    'SOCK HOP': BURGER, 'TIN ROOF': SOCK, 'LINT TRAP': FEATHER,
    'SOCK EXCHANGE': SOCK, 'LOST SOCKS': SOCK, 'SODA SURGE': SODA,
    'COLD COIL': MAGNET, 'THE LAST PICKUP': MAGNET,
}


def upgrade(street, plan):
    if street.name in SPECIALS:
        return SPECIALS[street.name]
    if street.id=='1' or street.boss:
        return BURGER
    if street.water:
        return MAGNET
    if street.name in FIELDS or any(x>=68 and y==15 for x,n,y in plan['ground']):
        return FEATHER
    if any(x>=68 and y<=10 for x,n,y in plan['ground']):
        return SOCK
    if any(x>=68 and n>=8 and y!=9 for x,n,y in plan['ledges']):
        return MAGNET
    return SODA


def layout(stage, street, room=0):
    cells=[bytearray(16) for _ in range(128)]
    colors=[bytearray(16) for _ in cells]
    keys=bytearray(128)

    def put(x,y,v,c):
        cells[x][y],colors[x][y]=v,c

    def art(x,y,start,width,height,color):
        for j in range(height):
            for i in range(width):
                put(x+i,y+j,start+i+j*width,color)

    def flagpole(x):
        art(x,4,38,3,2,3)
        for y in range(6,11):
            put(x,y,41,3)
        art(x,11,44,3,2,3)

    def spawn(x,y,kind,key=0):
        assert 0<=x<128 and 4<=y<14, (stage+1,x,y,kind)
        assert not cells[x][15], (stage+1,"duplicate actor",x,y,kind)
        assert cells[x][y] not in (1,2,3,5,8), (stage+1,"inside terrain",x,y,kind)
        cells[x][15]=kind*16+y
        keys[x]=key
        if kind==1:
            assert 4<=y<14
            put(x,y,7,3)

    field=0 if room else FIELDS.get(street.name,0)
    floor=[13]*128
    ship=street.ship
    opening=stage<3
    springs=set()
    if room==1:
        ledges,pads,treats=DENS[street.name]
        springs=set(pads)
    elif not room:
        plan=PLANS[stage+1]
        for x,n,y in plan['ground']:
            assert 0<x<x+n<=109 and (5<=y<=13 or y==15), (stage+1,x,n,y)
            floor[x:x+n]=[y]*n
        springs=set(plan['springs'])
        assert all(floor[x]<15 for x in springs), (stage+1,"floating spring")
        assert floor[64:69]==[13]*5, (stage+1,"checkpoint")

    # Randomness is confined to background details.
    decor=Random(37+stage)
    for x in range(1,121,12 if stage<3 else 9):
        art(x,decor.choice((7,7,8,9)),22,4,4,1)
    if ship:
        for x in range(16):
            put(x,0,9,0)
    art(4,1,10,4,3,0)
    if ship and not room:
        # The two outer stacks identify this district. Keep the signs
        # above clear deck, away from the stars and the last rotor line.
        cargo=(50,50,50,54,54,56,60,56)[street.world]
        tint=1 if street.world in (3,4,6) else 3
        for x in (4,23,68,102):
            art(x+2,4,52,2,1,3)
            art(x+2,5,58,2,1,3)
            for side in (x,x+4):
                for y in (4,5):
                    art(side,y,cargo,2,1,tint)
    elif room!=2:
        for x in range(12,107,32):
            art(x,4,50,6,2,1)
    for x in range(16,128):
        cells[x][:4]=cells[x%16][:4]
        colors[x][:4]=colors[x%16][:4]
    if ship or room==2:
        for x in range(0,125,4):
            art(x,7,22,4,4,1)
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
        if field==1 and h==13 and x not in springs:
            put(x,h-1,9,3)
        elif field>=2 and x in range(10,107,8):
            put(x,6,6 if field==3 else 9,1)
            if field==4:
                put(x,10,6,1)
        elif decor.randrange(7)==0 and x not in springs and not opening and not field and (
                ship or street.world not in (1,4,5,6)):
            put(x,h-1,6 if ship or x%2 else 9,1)
    if room==2:
        art(5,4,50,6,2,3)
    elif room==1:
        for x,n,y in ledges:
            assert 4<=x<x+n<=41 and 5<=y<=10
            for j in range(x,x+n):
                assert j not in springs and cells[j][y]!=5
                put(j,y,5,3)
        assert len(treats)==8
        for x,y in treats:
            assert 4<=x<=40
            spawn(x,y,1)
        flagpole(42)
    else:
        for x,n,y in plan['ledges']:
            assert 0<x<x+n<=109 and 4<=y<=12, (stage+1,x,n,y)
            for j in range(x,x+n):
                assert y<floor[j], (stage+1,"buried ledge",j,y)
                put(j,y,5,3)
        if ship:
            for x in range(1,9):
                put(x,6,5,3)
        if street.dock:
            for x in range(20,25):
                put(x,9,3 if x==22 else 5,3)
        put(64,9,62,3)
        put(64,10,41,3)
        put(64,11,41,3)
        put(64,12,63,3)
        flagpole(110)
        if opening:
            for x in range(103,106):
                put(x,9,5,3)
        # Introduce one ability at a time. Tin Roof has two different
        # practice spots, with a checkpoint between them.
        form=upgrade(street,plan)
        if opening:
            x=(28,70,6)[stage]
        else:
            x=5 if form==BURGER or street.dock or street.water else 68
        spawn(x,12,5,form)
        if street.name=='TIN ROOF':
            spawn(36,10,5,MAGNET)
        # Keep one authored rush at most. Prefer the middle of the run
        # and never stack it within a screen of the regular pickup.
        bags=[spot for spot in plan.get('bags',()) if abs(spot[0]-x)>=16]
        if bags:
            bx,by=min(bags,key=lambda pos:abs(pos[0]-54))
            spawn(bx,by,6)
        roster=[k for k in street.keys if FAMILIES[k]!='B']
        assert len(roster)==len(plan['foes']), (stage+1,len(roster),len(plan['foes']))
        for key,position in zip(roster,plan['foes']):
            family=FAMILIES[key]
            if family=='T':
                kind=13
            elif family=='P':
                kind={0x33:10,0x39:4,0x42:7,0x43:11,0x53:12,0x6e:7,0x6f:3,
                      0x71:4,0x77:3,0x7e:7,0x80:3,0x9e:12,0x9f:8}.get(key,2)
            elif family=='R':
                kind=10 if key>=0xa0 or key in (0x31,0x32,0x56,0x57) else 9
            elif family=='M':
                kind=8 if key in (0x73,0x74,0x83,0xaf,0x62,0x61) else 7 if key in (0x2b,0x64) else 9
            else:
                kind=12
            if isinstance(position,int):
                x=position
                y=8 if kind==13 else floor[x]-{3:3,8:5}.get(kind,1)
            else:
                x,y=position
            # Swimmers, bats, moving pads and the bobbing fish have no footing.
            if not street.water and kind not in (3,8,13) and key!=0x3b:
                assert cells[x][y+1] in (1,2,3,5,8), (stage+1,"unsupported",x,y)
            spawn(x,y,kind,key)
        for x,y in plan['cookies']:
            spawn(x,y,1)
        assert sorted(k for x,k in enumerate(keys)
                      if k and cells[x][15]>>4!=5)==sorted(roster)
        pickups=[x for x,c in enumerate(cells) if c[15]>>4 in (5,6)]
        assert 1<=len(pickups)<=2, (stage+1,pickups)
        if len(pickups)==2:
            assert pickups[1]-pickups[0]>=16, (stage+1,pickups)
        for x in springs:
            assert not any(t in (1,2,3,5) for t in cells[x][:floor[x]]), (stage+1,x)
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
                # Don't lead a player into a gap between the moving
                # platforms. Leave a landing below each note.
                if not any(t in (1,2,3,5,8) for t in col[y+1:15]):
                    continue
                if any(t in (1,2,3,5,7,8) for t in col[y-1:y+1]):
                    continue
                if col[15] and abs(col[15]%16-y)<2:
                    continue
                # Keep a cell of braking room on both sides of a
                # turret, vent or rotor anchored on this same row.
                if any(terrain[j*16+15]==12*16+y for j in (x-1,x+1)):
                    continue
                cost=(0 if col[y+1]==5 else 10)+abs(y-8)+abs(x-start-4)
                choices.append((cost,x,y))
        _,x,y=min(choices)
        yield x,y*16+3


def levels(streets):
    assert len(PLANS)==len(OPENING)+len(COAST)+len(HEIGHTS)+len(FINALE)==99
    assert set(PLANS)==set(range(1,100))
    assert len({p['idea'] for p in PLANS.values()})==99
    data=bytearray(40*8192)
    spots=[]
    courses=set()
    # Keep the original arena at slot 100. Dens start on the next
    # bank boundary in district and dock order.
    dens=sorted((s for s in streets if s.dock),key=lambda s:(s.world,s.dock))
    assert [2*s.world+s.dock for s in dens]==list(range(1,17))
    assert {s.name for s in dens}==set(DENS)
    rooms=list(enumerate(streets))+[(100,streets[-1])]+list(enumerate(dens,102))
    for i,s in rooms:
        page,slot=divmod(i,3)
        base=page*8192
        terrain,keys=layout(i,s,0 if i<99 else 2 if i==100 else 1)
        assert len(terrain)==2560
        if i!=100:
            # Compare playable tiles alone, without backdrop art or actor IDs.
            profile=bytes(t if t in (1,2,3,5,8) else 0 for j,t in enumerate(terrain[:2048])
                          if j%16!=15)
            assert profile not in courses, s.name
            courses.add(profile)
        if i<99:
            spots.append(list(note_spots(terrain)))
            if s.ship:
                for x in range(128):
                    cell=terrain[16*x+15]
                    if cell:
                        assert not 50<=terrain[16*x+cell%16]<=61, (s.name,x)
                for x,y in spots[-1]:
                    assert not 50<=terrain[16*x+y//16]<=61, (s.name,x)
        start=base+2560*slot
        data[start:start+2560]=terrain
        start=base+7680+128*slot
        data[start:start+128]=keys
    notes=[row[i] for i in range(3) for row in spots]
    return data,bytes(x for x,y in notes),bytes(y for x,y in notes)
