"""Build The Midnight Pickup. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
from campaign import campaign, ROOT, FAMILIES

# Reuse the original cartridge's sprite painters and APU instrument encoder.
sys.path.append(str(ROOT.parent/'trash-dash'))
import importlib.util
spec = importlib.util.spec_from_file_location("classic", ROOT.parent/"trash-dash"/"build.py")
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
import score
import scoreboard
from menutype import pause_page
import percussion
from album import album
from album import CLUB
import studio
import neighbors
import borough
import sleeve
import lineup
import band
import midnight
from layouts import levels, FIELDS, PLANS


# Identical truck scenery shares one animation pair. The five displaced
# pairs have room for nine illustrated pages and one spare 4 KiB page.
SHIP_PAGES = (128,144,160,144,160,160,160,144)
PICTURES = (176,180,192,196,208,212,224,228,240)


def install_story(chrrom):
    for w,base in enumerate(SHIP_PAGES):
        src=(128+16*w)*1024
        assert chrrom[src:src+8192]==chrrom[base*1024:base*1024+8192], w
    captions = [
        ('THE MIDNIGHT PICKUP', 'WEEKS ALONE IN MY BIN', 'THEN LINT THREW A WET SOCK'),
        ('GARBAGE NIGHT', 'I CLIMBED OUT TO TAKE AIM', 'A CLAW TOOK OUR WHOLE BIN'),
        ('HOOT AND CO / SANITATION', 'SPOTLESS STREETS BY DAWN', 'WHERE WOULD WE SLEEP'),
        ('A LIFT FROM TWO FOXES', 'CORK SAW OUR BIN', 'BOLT HAD A PLAN'),
        ('THE LOST AND FOUND', 'PENNY GAVE US A LIST', 'GET EVERYONE HOME BY DAWN'),
        ('HOOTERMATIC 3000', 'OUT CAME ONE SQUARE OWL', 'HE STILL ROLLED DOWNHILL'),
        ('HOME BEFORE BREAKFAST', 'MY BIN STILL SMELLED LIKE', 'WET SOCKS / HOME AT LAST'),
        ('THE GREAT GIVEBACK', 'EVERYTHING FOUND ITS WAY', 'HOME FOR THE FEAST'),
        ('BACK AT THE LAUNDROMAT', 'THIS TIME I KNOCKED', 'AND THREW THE SOCK FIRST'),
    ]
    tables,patterns=midnight.cards()
    assert len(captions)==len(PICTURES) and len(midnight.PALETTE)==16
    assert len(tables)==len(PICTURES)*1024 and len(patterns)==len(PICTURES)*4096
    result=bytearray(tables)
    for i,(heading,first,second) in enumerate(captions):
        pos=PICTURES[i]*1024
        chrrom[pos:pos+4096]=patterns[i*4096:(i+1)*4096]
        for y,text in ((2,heading),(20,first),(22,second),(26,'A NEXT   START SKIP')):
            assert len(text)<=28 and all(c in ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-/' for c in text)
            offset=i*1024+32*y
            result[offset:offset+32]=text.center(32).encode('ascii')
    return result


def build():
    streets,worlds=campaign()
    tunes,tracks,styles=album(streets)
    # Bank zero uses the shared tiles without the original game’s forest overlay.
    chrrom=bytearray(original.graphics(base_bank_zero=True)[0]).ljust(256*1024,b'\0')
    # Save the four original mascot pages before the atlas overwrites them.
    poses=chrrom[41*1024:45*1024]
    studio.captains(chrrom)
    neighbors.cast(chrrom)
    screens=bytearray()
    edges,moves=borough.atlas(streets)
    roads=bytearray(16)
    for w in range(8):
        roads[2*w:2*w+2]=len(roads).to_bytes(2,'little')
        roads.extend(borough.blocked_roads(w,streets,edges))
    hints=borough.directions(streets)
    assert len(hints)==99*80<=8192
    flips=[16,20,24,28,36,44,48,52,60]
    for i in range(13):
        if i<=8:
            frames=[sleeve.cover(f) if i==8 else borough.mural(i,worlds[i],streets,edges,f)
                    for f in range(2)]
            table,(graphics,other)=borough.pack(frames,i)
            if i<6:
                assert max(table[:960])<192  # R5 co-op poses share these pages
            base=flips[i]*1024
            chrrom[base:base+4096]=other
        elif i==9:
            table,(graphics,)=borough.pack([lineup.panel()],i)
        else:
            table,graphics=studio.screen(i)
        screens.extend(table)
        chrrom[65536+i*4096:65536+(i+1)*4096]=graphics
    # Two alternate district murals leave their fourth pages free.
    assert not any(chrrom[19*1024:20*1024])
    chrrom[19*1024:20*1024]=lineup.indicators()
    assert not any(chrrom[23*1024:24*1024])
    chrrom[23*1024:24*1024]=lineup.prompts()
    for w in range(8):
        for ship in (0,1):
            for frame in (0,1):
                pos=1024*(120+w*16+ship*8+frame*4)
                chrrom[pos:pos+4096]=studio.scenery(w,ship,frame)
    original.prompt_page(chrrom,95)
    scoreboard.cards(chrrom,sequel=True)
    # Match the crown on the map. In Neon Market, S is already Syrup Slick.
    labels=['*' if s.goal==1 else borough.marker(s) for s in streets]
    assert len(set(zip((s.world for s in streets),labels)))==len(streets)
    prefixes,courses=scoreboard.markers(chrrom,labels)
    pause=pause_page(chrrom,110)
    labels=''.join(f'{i+1:03} {t.name.upper()}'.center(24) for i,t in enumerate(tunes))
    labels+=''.join(s.name.center(24) for s in streets)
    labels+=''.join(style.upper().center(12) for style in styles)
    assert len(labels)==6408
    starts=[next(i for i,s in enumerate(streets) if s.world==w and s.id==key)
            for w,key in enumerate(['1']*7+['T1'])]
    # Keep repeated jumps, cookie pickups and dashes below the drums.
    effects=bytearray(score.effects())
    for slot in (0,1,8):
        for i in range(slot*24+1,slot*24+24):
            if effects[512+i]:
                effects[512+i]=0xb0+max(1,(effects[512+i]&15)//2) if i%24<=4 else 0
    terrain,note_x,note_y=levels(streets)
    game={
        'pictures':install_story(chrrom),'picturePages':bytes(PICTURES),
        'duets':band.install(chrrom),
        'fields':bytes(FIELDS.get(s.name,0) for s in streets),
        'pause':pause,'levels':terrain+tracks,'noteX':note_x,'noteY':note_y,
        'boarding':''.join(line.center(28) for line in borough.BOARD).encode(),
        'chase':''.join(line.center(32) for line in borough.CHASE).encode(),
        'roads':roads,'hints':hints,'moves':moves,'flips':bytes(flips),
        'atlasColors':b''.join(borough.palette(i) for i in range(9))+lineup.COLORS+studio.SKIES+midnight.PALETTE,
        'teamPages':studio.team_captains(chrrom),
        'tiles':chrrom,'screens':screens.ljust(16384,b'\0')+labels.encode().ljust(8192,b'\0'),
        'kick':percussion.kit(),'effects':effects,
        'starts':bytes(starts[:-1]+[87]),'ends':bytes(starts[1:-1]+[87,99]),
        'home':bytes(starts),
        'families':bytes(ord(FAMILIES.get(i,' ')) for i in range(256)),
        'next':bytes(next((j for j,t in enumerate(streets) if i in t.requires and
                          t.id not in ('Patrol','G1','G2')),255)
                     for i in range(99)),
        'scenery':bytes(SHIP_PAGES[s.world] if s.ship else 120+16*s.world for s in streets),
        'tints':bytes(16*(s.world+8*s.ship) for s in streets),
        'colors':b''.join(studio.palette(w,ship) for ship in (0,1) for w in range(8)),
        'realms':bytes(s.world for s in streets),
        'courses':courses,'prefixes':prefixes,
        'bosses':bytes(s.boss for s in streets),
        'docks':bytes(s.dock for s in streets),
        'goals':bytes(s.goal for s in streets),
        'water':bytes(s.water for s in streets),
        'songs':bytes(s.song for s in streets),
        'speed':bytes(CLUB[style][0] for style in styles),
        'swing':bytes(int(style in ('garage','deep','juke')) for style in styles),
        'duty':bytes(t.duty for t in tunes),
        'x':bytes(s.x-8 for s in streets),'y':bytes(s.y-25 for s in streets),
        'banks':bytes(i//3 for i in range(99)),
        'offsets':bytes(0x80+10*(i%3) for i in range(99)),
        'req1':bytes((s.requires+(255,))[0] for s in streets),
        'req2':bytes((s.requires+(255,255))[1] for s in streets),
        'entrance':bytes(22 if s.dock else 255 for s in streets),
    }
    # Spare pages in the sprite, title and pause banks (see menu.s).
    for i,page in enumerate((7,63,99,115)):
        pos=page*1024
        assert not any(chrrom[pos:pos+1024]), page
        chrrom[pos:pos+1024]=sleeve.title_sprites(poses[i*1024:(i+1)*1024])
    assert len(game['levels'])==54*8192
    with TemporaryDirectory() as folder:
        tmp=Path(folder)
        for name,data in game.items():
            (tmp/name).write_bytes(data)
        subprocess.run(['ca65','--bin-include-dir',folder,'-g','main.s','-o',str(tmp/'game.o')],
                       cwd=ROOT,check=True)
        subprocess.run(['ld65','-C','cartridge.cfg',str(tmp/'game.o'),'-o',str(tmp/'rom'),
                        '-Ln',str(tmp/'symbols'),'-m',str(tmp/'map')],cwd=ROOT,check=True)
        image=(tmp/'rom').read_bytes()
        assert len(image)==786448
        (ROOT/'TrashDash3.nes').write_bytes(image)
        reports=ROOT.parent.parent/'build'/'trash-dash-3'
        reports.mkdir(parents=True,exist_ok=True)
        for name in ('symbols','map'):
            (reports/name).write_bytes((tmp/name).read_bytes())
        (reports/'courses.txt').write_text(''.join(
            f"{i:02}  {s.name}  {PLANS[i]['idea']}\n" for i,s in enumerate(streets,1)))
        (reports/'tracks.txt').write_text('\n'.join(f'{i+1} {styles[i]} {t.name}' for i,t in enumerate(tunes)))
        print('99 stages, 112 tracks,',len(image),'bytes')


if __name__=='__main__':
    build()
