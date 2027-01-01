"""The Midnight Pickup. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from soundtrack import Tune, SCALES
from score import timer

# Each street has a two-part call. First half on beat one, reply after
# the syncopation. The second statement inverts or sequences the call.
BOOK = [
    ('Wash', 62, 'mix', 'strut', '16452451', '315683 553286 135432 841356 352671 536824'),
    ('Till', 57, 'dorian', 'skip', '14671451', '165323 371523 864256 534712 632124'),
    ('Glass', 60, 'lydian', 'tide', '14253651', '358765 642573 813542 357842 132567 753214 251376 463821 538426'),
    ('Tub', 58, 'mix', 'march', '17541541', '153152 376531 884215 352475 325163 135863'),
    ('Ink', 65, 'major', 'drip', '13642551', '358243 746315 284253 135685 216357 653284 578423 584327 875632'),
    ('Rime', 61, 'minor', 'glass', '16437541', '835621 147365 536142 764352 161423 572348 843272 352417 562134 634517'),
    ('Reed', 59, 'dorian', 'skip', '14732541', '136478 236315 371421 567283 658374 421356 851375 314265 582346'),
    ('Dawn', 60, 'minor', 'forge', '17461351', '131528 587216'),
]
# Independent contours for vehicle, captain, hideout and works.
SUITES = [
    '115358 517635 138632 157813 251843 365384 578231 175146',
    '841251 363521 517513 885313 717643 525371 312517 875131',
    '351286 532176 875342 562318 136534 713586 567238 365421',
    '161532 713418 651376 823715 414732 682534 263475 515781',
]
RHYTHMS = [(0,3,6,8,11,14), (1,4,6,9,12,15), (0,2,5,8,10,13),
           (0,4,7,9,11,12), (2,3,6,10,12,14), (0,3,5,7,10,14),
           (0,2,6,8,9,13), (0,1,4,7,11,13)]
FINALE = [('MIDNIGHT PICKUP','358621','strut',7), ('EMPTY PAWS','653172','drip',9),
          ('BAG OF TRICKS','153858','forge',6), ('STREET CLEAR','156835','skip',6),
          ('HOMECOMING','351685','march',7), ('LAST CHANCE','764213','glass',10),
          ('FIRST LIGHT','853625','tide',8), ('FULL PARADE','135862','strut',6)]


def arrange(name, world, hook, style, tempo, variation, minor=False):
    _, key, mode, _, chords, _ = BOOK[world]
    if minor:
        mode, chords = 'minor', '17641451'
    notes = list(map(int, hook))
    bars = []
    for n, root in enumerate(map(int, (chords[:4] + chords[6:]))):
        rhythm = RHYTHMS[(variation + (n % 3 if n else 0)) % 8]
        line = ['.'] * 16
        contour = [notes, notes[3:]+notes[:3], notes[::-1],
                   [root,root+2,5,3,2,5], notes[1:]+notes[:1], [5,3,4,2,1,8]][n]
        for j, at in enumerate(rhythm):
            if (n == 3 and j > 2) or (n == 5 and j == 5):
                continue
            pitch = contour[j]
            if n in (1,2,4):
                pitch = 1 + (pitch + root - 2) % 7
            line[at] = str(pitch)
            end = rhythm[j+1] if j < 5 else 16
            length = 5 if style in ('glass','tide') or (n == 5 and j == 4) else 2 + j%2
            for i in range(at+1,min(at+length,end)):
                line[i] = '-'
        bars.append(''.join(line))
    return Tune(name, tempo, key, mode, style, chords, '|'.join(bars),
                (0x70,0xb0,0x30)[variation%3])


def album(streets):
    songs = []
    for w,(label,_,_,groove,_,hooks) in enumerate(BOOK):
        call = hooks.split()[0]
        songs.append(arrange(label+' Alley',w,call,'drip',9,w))
        songs.append(arrange(label+' Parade',w,call[2:]+call[:2],groove,7,w+1))
    for street in streets:
        if street.id.isdigit():
            w = street.world
            i = int(street.id)-1
            groove = BOOK[w][3] if i%2 == 0 else ('strut','glass','skip','forge')[i//2%4]
            street.song = len(songs)
            songs.append(arrange(street.name,w,BOOK[w][-1].split()[i],groove,
                                 9 if street.water else 6+(i+w)%3,i+2*w))
    for j,line in enumerate(SUITES):
        for w,hook in enumerate(line.split()):
            suffix = ('Fleet','Duel','Den','Works')[j]
            songs.append(arrange(BOOK[w][0]+' '+suffix,w,hook,
                                 ('march','forge','tide','glass')[j],(7,6,10,8)[j],w+2*j,j in (1,3)))
    for i,(name,hook,style,tempo) in enumerate(FINALE):
        songs.append(arrange(name,(0,1,4,3,4,5,6,0)[i],hook,style,tempo,i))
    styles = [STYLES[i//2] for i in range(16)]
    for s in streets:
        if s.id.isdigit():
            styles.append(STYLES[(s.world + (int(s.id)%3==0))%8])
    styles.extend(STYLES*4)
    styles.extend(('garage','deep','juke','house','liquid','dub','breaks','jungle'))
    tracks = [mix(s,styles[i],i) for i,s in enumerate(songs)]
    assert len(songs) == len(set(tracks)) == 112
    assert all(len(t)==1024 for t in tracks)
    return songs,b''.join(tracks),styles


# Sixteenths at NTSC speed. Phrase B changes the kick pattern. The fifth
# bar pulls the floor out before the full drum kit returns.
CLUB = {
    # frames, kicks A/B, clap, hats, bass gates, upper chord stabs
    'house': (7,(0,4,8,12),(0,4,8,12,15),(4,12),(2,6,10,14),(2,6,10,13),(2,6,11)),
    'garage': (7,(0,7,10),(0,3,9,14),(4,12),(2,5,6,10,13,15),(1,7,10,14),(3,6,13)),
    'liquid': (5,(0,10),(0,7,10,15),(4,12),(2,6,8,11,14),(0,6,10),(2,11)),
    'dub': (6,(0,6),(0,3,11,14),(8,),(2,6,10,14,15),(0,3,6,9,11,13),(5,14)),
    'breaks': (6,(0,3,10),(0,6,9,14),(4,12),(2,5,8,11,14),(0,5,10,14),(3,7,15)),
    'deep': (8,(0,4,8,12),(0,4,8,12),(4,12),(2,6,10,14,15),(1,6,9,14),(3,10)),
    'juke': (6,(0,3,6,10,13),(0,2,5,8,11,14),(4,10,12),(1,5,7,9,13,15),(0,3,6,10,13),(2,8,14)),
    'jungle': (5,(0,7,10),(0,3,10,13),(4,12),(2,5,6,9,11,14),(0,7,10),(6,13)),
}
STYLES = tuple(CLUB)


def mix(tune, style, number):
    period, ka, kb, snares, hats, gates, stabs = CLUB[style]
    scale = SCALES[tune.mode]
    def note(degree):
        octaves,index=divmod(degree-1,7)
        return tune.key+12*octaves+scale[index]
    phrases=tune.melody.split('|')
    phrases[4:4]=phrases[:2]
    rows=[]
    for bar,chord in enumerate(tune.chords):
        root=int(chord)
        kicks=kb if bar%4 in (1,3) else ka
        drop=bar==4
        fill=bar==7
        for step,symbol in enumerate(phrases[bar]):
            # The triangle carries the riff. A pair of quiet pulses
            # doubles the sub at a slight detune or answers with a short
            # minor ninth voicing. The break leaves room for the kit.
            last=max((g for g in gates if g<=step),default=-8)
            sub=note(root)-24
            while sub>38:
                sub-=12
            if last>=10 and bar%2:
                sub+=(7,-2,3,5)[number%4]
            glide=fill and step>=13
            if glide:
                sub+=(1,3,5)[step-13]
            c=timer(sub,32)
            low=step-last<(5 if style in ('jungle','liquid','dub') else 3)
            kick=step in kicks and not drop
            if kick and style in ('house','deep','garage'):
                low=False
            chop=step in stabs and (bar%2 or step==stabs[0])
            if drop:
                chop=step in (2,10)
            if chop:
                degree=int(symbol) if symbol.isdigit() else 1+(bar+number)%7
                a=timer(sub+15+(degree%2)*7)
                b=timer(sub+22+(degree%2)*4)
                age=0
                stab=True
            else:
                # Narrow reese layer. Let the kick through before opening
                # the pulse pair. Shorter gates in the second half.
                a=timer(sub+12)
                b=a+3+(number%3)
                wobble=(step%(4 if bar<4 else 2))==0
                age=1 if low and not drop and not kick else 7
                if style=='dub' and wobble and not drop:
                    age=0
                stab=age<7 and style in ('dub','jungle','liquid','breaks')
            noise=9 if step in snares else 3 if step in hats else 0
            if style in ('jungle','liquid','breaks') and step in (7,13):
                noise=6
            if fill and step>=12:
                noise=(9,6,3,9)[step-12]
            if drop:
                low=False
                noise=3 if step in (10,12,14,15) else 0
            if number<16 and number%2==0:
                stab=False
                if bar%2==0:
                    noise=0
            if number in range(88,96):
                kick=False
            assert all(8<=t<2048 for t in (a,b,c))
            rows.append((a&255,a>>8|age<<4,b&255,b>>8|128*stab,
                         c&255,c>>8|128*(not low),noise,int(kick)))
    return bytes(v for column in zip(*rows) for v in column)
