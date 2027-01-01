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
import visuals
from tiles import glyph, tile
import percussion
from album import album
from album import CLUB
import studio
import neighbors
import borough
import sleeve
import lineup
import band
from layouts import levels, FIELDS, PLANS


def build():
    streets,worlds=campaign()
    tunes,tracks,styles=album(streets)
    chrrom=bytearray(original.graphics()[0]).ljust(256*1024,b'\0')
    studio.captains(chrrom)
    neighbors.cast(chrrom)
    assert not any(chrrom[7*1024:8*1024])
    chrrom[7*1024:8*1024]=sleeve.thief()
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
    # A two-line prompt uses the same sixteen sprite slots as the HUD.
    # Keep the street actors, soda and badges in both R4 banks.
    prompt=chrrom[32*1024:33*1024]
    for i in range(26):
        pos=16*(12+i if i<18 else 16+i)
        prompt[pos:pos+16]=tile(visuals.outlined(glyph(chr(65+i))))
    assert not any(chrrom[95*1024:96*1024])
    chrrom[95*1024:96*1024]=prompt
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
        'duets':band.install(chrrom),
        'fields':bytes(FIELDS.get(s.name,0) for s in streets),
        'levels':terrain+tracks,'noteX':note_x,'noteY':note_y,
        'boarding':''.join(line.center(28) for line in borough.BOARD).encode(),
        'chase':''.join(line.center(32) for line in borough.CHASE).encode(),
        'roads':roads,'hints':hints,'moves':moves,'flips':bytes(flips),
        'atlasColors':b''.join(borough.palette(i) for i in range(9))+lineup.COLORS+studio.SKIES,
        'teamPages':studio.team_captains(chrrom),
        'tiles':chrrom,'screens':screens.ljust(16384,b'\0')+labels.encode().ljust(8192,b'\0'),
        'kick':percussion.kit(),'effects':effects,
        'starts':bytes(starts[:-1]+[87]),'ends':bytes(starts[1:-1]+[87,99]),
        'home':bytes(starts),
        'families':bytes(ord(FAMILIES.get(i,' ')) for i in range(256)),
        'next':bytes(next((j for j,t in enumerate(streets) if i in t.requires and
                          t.id not in ('Patrol','G1','G2')),255)
                     for i in range(99)),
        'scenery':bytes(120+16*s.world+8*s.ship for s in streets),
        'tints':bytes(16*(s.world+8*s.ship) for s in streets),
        'colors':b''.join(studio.palette(w,ship) for ship in (0,1) for w in range(8)),
        'realms':bytes(s.world for s in streets),
        'courses':bytes(int(s.id)-1 if s.id.isdigit() else 0 for s in streets),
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
