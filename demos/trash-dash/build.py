"""Build Trash Dash from original source and pixel art. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw
import art
import habitats
import landmarks
import goals
import guardians
import visuals
import scoreboard
import storyart
import marquee
import score
from menutype import pause_page
import soundtrack
from tiles import glyph, icon, tile
from courses import BIOMES, BONUS, DENS, FINISH, STAGES

HERE = Path(__file__).resolve().parent


def graphics(*, base_bank_zero=False):
    sprites = [tile(glyph(chr(i))) for i in range(96)]
    frames = [art.raccoon(i) for i in range(4)]
    frames.extend(art.enemy(i) for i in range(3))
    frames.append(Image.new('L', (16, 16)))  # Reserved sprite slot.
    for image in frames:
        for y in range(0, image.height, 8):
            for x in range(0, 16, 8):
                sprites.append(tile(image.crop((x, y, x+8, y+8))))
    for shape in ['00111100 01322210 13221221 12122211 12222122 12122221 01221210 00111100',
                  '02200220 23322332 23222222 22222222 02222220 00222200 00022000 00000000',
                  '00033000 00033000 00022000 33222233 33222233 00022000 00033000 00033000']:
        sprites.append(icon(shape))
    sprites.extend(icon(s) for s in [
        '00111100 01233210 12311321 13131331 13123331 12333321 01233210 00111100',
        '01111100 01333310 01322231 01311110 01310000 01310000 01310000 01110000',
    ])
    for i in range(3):
        im = art.enemy(i, True)
        for j in range(4):
            x, y = 8*(j%2), 8*(j//2)
            sprites[4*i+j] = tile(im.crop((x,y,x+8,y+8)))
    for i, im in enumerate((art.burger(), art.trash())):
        for j in range(4):
            x, y = 8*(j%2), 8*(j//2)
            sprites[17+4*i+j] = tile(im.crop((x,y,x+8,y+8)))
    sprites[12] = tile(art.tail().crop((0,0,8,8)))
    sprites[13] = tile(art.tail().crop((0,8,8,16)))
    # Down marker under den entrances and slash in the den counter.
    sprites[14] = icon("00011000 00133100 00133100 11133111 13333331 01333310 00133100 00011000")
    sprites[15] = icon("00000110 00001310 00013110 00013100 00131000 01131000 01310000 01100000")
    # Snow owl quill and boar shockwave.
    sprites[25] = icon('00001110 00013331 00133321 01333210 01332110 01221000 12110000 11000000')
    sprites[26] = icon('00011000 01031010 01333130 01323310 13222331 13222231 13333331 01111110')
    sprites[27] = icon('00030000 00000000 00000300 00300300 00300000 00030000 00030000 00030000')
    sprites[28] = icon('00000000 00000000 03000000 00000030 00033000 00000000 00333330 00000000')
    sprites[16] = icon('00111100 01333210 13300221 13000021 12000031 12200321 01223210 00111100')
    sprites[30] = icon("00111100 01233210 01233210 01233210 01233210 01233210 00122100 00122100")
    sprites[31] = icon("00111100 00000000 00111100 01233210 01233210 00111100 00000000 00000000")
    sprites[29] = icon('00033000 30022003 23022032 22322322 22222222 23333332 02222220 00000000')
    # Unused sprite font space, before the regular hero at tile 96.
    slot = 32
    for compact in (False, True):
        for step in range(4):
            image = art.plump_raccoon(step, compact)
            for y in range(0, 24, 8):
                for x in range(0, image.width, 8):
                    sprites[slot] = tile(image.crop((x, y, x+8, y+8)))
                    slot += 1
    assert slot == 92
    # Four spare tiles after the plump forms and the reserved frame.
    for pose, slot in enumerate((92, 132)):
        image = art.critter('j', pose)
        for j in range(4):
            x, y = 8*(j%2), 8*(j//2)
            sprites[slot+j] = tile(image.crop((x,y,x+8,y+8)))
    title, title_tiles = marquee.title_card(glyph,tile)
    sprites.extend([bytes(16)]*(256-len(sprites)))
    # Every R5 bank carries the same soda and feather badges beside the cookie.
    sprites[222] = icon('01111110 01333310 01222310 01233210 01222310 01332210 01222210 01111110')
    sprites[223] = icon('00001111 00113321 01333221 01332110 01321210 01211100 13100000 11000000')
    # Preserve the compact co-op poses for boss arenas in bank 6. The
    # regular streets can reuse that space in bank 5 for two pickups.
    banks = bytearray(32 * 1024)
    banks[6144:7168] = b''.join(sprites[64:128])
    sprites[68:76] = [tile(im.crop((x,y,x+8,y+8))) for im in (art.soda(),art.feather())
                      for y in (0,8) for x in (0,8)]
    banks[4096:6144] = b''.join(sprites[:128])
    banks.extend(visuals.game_banks(sprites,tile))
    banks.extend(title_tiles)
    # Bank 40 replaces boss graphics only during side-scrolling play.
    assert len(banks) == 40 * 1024
    banks.extend(b''.join(sprites[192:224]))
    for kind in 'fvku':
        for pose in (0, 1):
            image = art.critter(kind, pose)
            for y in (0, 8):
                for x in (0, 8):
                    banks.extend(tile(image.crop((x, y, x+8, y+8))))
    # Each title pose occupies a 1 KiB sprite bank. Double the real
    # burger sprite pixel for pixel, including its striped tail.
    assert len(banks) == 41 * 1024
    for pose in range(4):
        frame = Image.new('L', (32,24))
        # Tuck the tail behind the belly. The upper three rows must
        # leave two OAM slots per scanline for the approaching cookie.
        frame.paste(art.tail().resize((8,12), Image.Resampling.NEAREST), (4,12))
        body = art.plump_raccoon(pose)
        frame.paste(body, (8,0), body.point(lambda v: 255 if v else 0))
        assert frame.crop((0,0,4,24)).getbbox() is None
        assert frame.crop((4,0,8,12)).getbbox() is None
        frame = frame.resize((64,48), Image.Resampling.NEAREST)
        for y in range(0,48,8):
            for x in range(0,64,8):
                banks.extend(tile(frame.crop((x,y,x+8,y+8))))
        heart = art.grid(['.11..11.', '12211221', '13222221', '12222221',
                          '.122221.', '..1221..', '...11...', '........'])
        heart = heart.resize((16,16), Image.Resampling.NEAREST)
        for y in (0,8):
            for x in (0,8):
                banks.extend(tile(heart.crop((x,y,x+8,y+8))))
        banks.extend(bytes(12*16))
    banks = banks.ljust(64 * 1024, b'\0')
    for level, bank in enumerate(SCENERY):
        tiles = art.metatiles(THEMES[level])
        if bank != 0 or not base_bank_zero:
            tiles = habitats.paint(tiles, level)
        data = b''.join(tile(im.crop((x,y,x+8,y+8))) for im in tiles
                        for y in (0,8) for x in (0,8))
        assert len(data) == 4096 and bank % 2 == 0
        banks[bank*1024:(bank+4)*1024] = data
    # Reef jellies replace bats. Embers use the vacant frog poses in
    # volcanic courses. Retain the HUD at the start of each bank.
    for bank, slot, draw in [(58,232,habitats.swimmer), (59,224,habitats.ember)]:
        offset = bank*1024
        banks[offset:offset+1024] = banks[40*1024:41*1024]
        pos = offset+(slot-192)*16
        for pose in (0,1):
            image = draw(pose)
            for y in (0,8):
                for x in (0,8):
                    banks[pos:pos+16] = tile(image.crop((x,y,x+8,y+8)))
                    pos += 16
    player, player_tiles = marquee.title_card(glyph, tile, player=True)
    banks[60*1024:] = player_tiles
    assert len(banks) == 64 * 1024
    return banks, title, player


def course(level):
    """Two scrolling stretches followed by a den and a locked boss arena."""
    rng = Random(400+level)
    cells = [bytearray(16) for _ in range(512)]
    colors = [bytearray(16) for _ in cells]

    def put(x, y, number, color):
        cells[x][y] = number
        colors[x][y] = color

    def stamp(x, y, w, h, start, color):
        for j in range(h):
            for i in range(w):
                put(x+i, y+j, start+j*w+i, color)

    floor = [13]*512
    objects, bridges, springs, roofs = [], [], [], []
    for section, line in enumerate(STAGES[level][1]+[""]*4+[BONUS[level]]):
        for token in line.split():
            split = next(i for i,c in enumerate(token) if c.islower())
            x = 64*section+int(token[:split])
            cmd = token[split]
            args = [int(d, 16) for d in token[split+1:]]
            if cmd == 'g':
                width = args[0]
                floor[x:x+width] = [15]*width
            elif cmd == 'r':
                height, width = args
                floor[x:x+width] = [13-height]*width
            elif cmd == 'a':
                height, width = args
                roofs.append((x,height,width))
            elif cmd == 's':
                springs.append(x)
            elif cmd == 'p':
                row, width = args
                bridges.append((x,row,width))
                if section == 6:
                    objects.append((x+1,1,row-2))
            else:
                kind = 'cbwhmtfvkujlde'.index(cmd)+1
                y = args[0] if args else floor[x]-{'w': 3, 'v': 5}.get(cmd, 1)
                objects.append((x,kind,y))
    pickups = sorted(x for x,kind,_ in objects if kind in (5,6,13,14))
    assert len(pickups) == 2 and pickups[1]-pickups[0] >= 16, (level,pickups)
    biome = BIOMES[level]
    theme = THEMES[biome]
    # Place only whole background pictures. Reserve the footprint of
    # foreground tiles before choosing sites, including the flag above
    # a dumpster and the return door in each den.
    door = 64 + FINISH[level] - 1
    occupied = {(64,11), (64,12)}
    for x,y,w in bridges:
        occupied.update((i,y) for i in range(x,x+w))
    for x,height,width in roofs:
        occupied.update((i,j) for i in range(x,x+width) for j in range(height))
    for x,top in [(door,9 if level%4 == 3 else 5), (425,9)]:
        occupied.update((i,j) for i in range(x,x+3) for j in range(top,13))

    pictures = []

    def scenery(x, y, w, h, start, color):
        area = {(i,j) for i in range(x,x+w) for j in range(y,y+h)}
        if occupied.intersection(area) or min(floor[x:x+w]) < y+h:
            return False
        stamp(x,y,w,h,start,color)
        pictures.append((x,y,w,h,start))
        occupied.update(area)
        return True

    for start, stop in [(0,144),(384,432),(448,464)]:
        for x in range(start,stop):
            for y in range(2,12):
                if rng.randrange(11)==0:
                    put(x,y,7,0)
        if biome in habitats.MINES:
            for x in range(start,stop-3,7):
                scenery(x,0,4,3,10,0)
        elif biome in habitats.KEEPS:
            for x in range(start+2,stop-3,13):
                scenery(x,2,4,3,10,0)
                if x+10 <= stop:
                    scenery(x+5,0,5,2,51,0)
        elif biome == habitats.REEF:
            for x in range(start,stop-5,6):
                scenery(x,0,6,2,50,0)
            for x in range(start+5,stop-3,17):
                scenery(x,3+(x%3),4,3,10,0)
        elif theme in (0,2):
            for x in range(start+1,stop-13,38):
                scenery(x+4,3,6,2,50,0)
                scenery(x,3,4,3,10,0)
                scenery(x+10,3,4,3,10,0)
                if x+26 < stop:
                    scenery(x+22,2+rng.randrange(3),4,3,10,0)
        else:
            for x in range(start+9,stop-3,64):
                scenery(x,2,4,3,10,0)
        x = start
        while x+4 <= stop:
            if (len(set(floor[x:x+4])) == 1 and 10 <= floor[x] <= 13
                    and scenery(x,floor[x]-4,4,4,22,1)):
                x += rng.choice((6,8,10))
            else:
                x += 1
    for x,y in enumerate(floor):
        if y == 15:
            if biome in habitats.MINES + habitats.KEEPS:
                put(x,14,50,0)
            continue
        if cells[x][y-1] in (0,7) and rng.randrange(3):
            put(x,y-1,rng.choice((6,6,9)),1)
        for j in range(y,15):
            put(x,j,1 if j == y else 2,2)
    for x,height,width in roofs:
        for i in range(x,x+width):
            assert floor[i] >= height+3
            for j in range(height):
                put(i,j,1 if j==height-1 else 2,2)
    for x,y,w in bridges:
        for i in range(x,x+w):
            put(i,y,5,3)
    for x in springs:
        assert floor[x] < 15
        put(x,floor[x],8,3)
    for x,kind,y in objects:
        assert cells[x][y] not in (1,2,5,8), (level,x,y)
        assert cells[x][15] == 0
        cells[x][15] = 16*kind+y
    # The star board is permanent. Down opens the den.
    dx, dy = DENS[level]
    assert cells[dx][dy] == 5
    put(dx,dy,3,3)
    put(64,11,62,3)
    put(64,12,63,3)
    assert floor[door:door+3] == [13]*3
    if level%4 == 3:
        stamp(door,9,3,4,38,3)
    else:
        # Keep the doorway trigger, but frame the crossing with a tall
        # standard and a wheeled dumpster in the local foliage palette.
        for x in range(door,door+3):
            for y in range(5,13):
                assert cells[x][y] not in (1,2,3,4,5,8)
                put(x,y,0,0)
        stamp(door,5,3,2,38,3)
        for y in range(7,11):
            put(door,y,41,3)
        stamp(door,11,3,2,44,1)
    stamp(425,9,3,4,38,3)
    # Catch new foreground features that cut through an existing picture.
    for x,y,w,h,start in pictures:
        for j in range(h):
            for i in range(w):
                assert cells[x+i][y+j] == start+j*w+i, (level,x,y,start)
    attrs = bytearray()
    for x in range(0,512,2):
        for y in range(0,16,2):
            attrs.append(sum(colors[x+i][y+j] << (2*i+4*j)
                             for i in range(2) for j in range(2)))
    # The run-out ends before column 144. Reuse the gap before the den
    # for pause rows, course metadata, music settings, attributes and cue 8.
    cells[144:384] = [bytes(16)] * 240
    data = bytearray(b''.join(cells))
    data[0xc00:0x1400] = attrs
    data[0xa20] = biome
    data[0xa40:0xa50] = palette(level)
    data[0xa50:0xa60] = bytes.fromhex(PALETTES[-1])
    return data


# Nine habitats followed by the title screen.
PALETTES = (
    "21253730210b1a392107193921062738",
    "0f0212320f0323340f0212310f062738",
    "0706173807061728070f173807062738",
    "01113130010c1c300102113101062738",
    "01112131010c1a2a01021c3801062738",
    "0201123102011131020f113002062738",
    "22253730220425342203143422062738",
    "0f0616280f0515260f0414350f062738",
    "0f0616280f0414260f0112310f062738",
    "0f0221300f0727380f01213c0f051536",
)


def palette(level):
    # Preserve high contrast at the platform edge and the amber den board.
    # Sky, distant detail, landmark and terrain each use a three-ink ramp.
    variants = {
        2:  "311121300c1a39071828",  6: "0f122330031332021231",
        8:  "291a39300b1939071929",  9: "211139300c1a39071939",
        10: "0f081928091a39071938", 11: "08091838091939071828",
        12: "111c2c300c2130081838", 13: "0f0121310c1c30021231",
        14: "0c011c31011231021c38", 15: "010c2130021c30021131",
        16: "13142337021235031434", 17: "23133530041337031434",
        18: "03021430011237011334", 19: "0f021337031235021234",
        20: "0f071837061728071837", 21: "06071738001627051636",
        22: "0f031434071837031337", 23: "07061838051738061637",
        24: "21113130011230011230", 25: "011131300c2130021231",
        26: "22113130011230021230", 27: "02012130011130011130",
        30: "06071637051628041535",
    }
    if level not in variants:
        return bytes.fromhex(PALETTES[BIOMES[level]])
    sky, *inks = bytes.fromhex(variants[level] + "062738")
    return bytes(v for i in range(0,12,3) for v in (sky,*inks[i:i+3]))


SCENERY = [0,12,20,8,28,46,16,50,54]
THEMES = [0,0,0,1,1,1,2,2,3]


def attract(filename):
    """Run lengths and controller masks from the first course of a tested replay."""
    rows = [tuple(map(int, line.split())) for line in (HERE/filename).read_text().splitlines()]
    start = next(i for i, (_, p1, _) in enumerate(rows) if p1 & 128)
    result = bytearray()
    for (frame, p1, p2), (following, _, _) in zip(rows[start:], rows[start+1:]):
        if not p1:
            break
        result.extend((following-frame, p1, p2))
    result.append(0)
    return result


def prompt_page(chrrom,bank):
    # A two-line prompt uses the same sixteen sprite slots as the HUD.
    # Keep the street actors, soda and badges in both R4 banks.
    prompt=chrrom[32*1024:33*1024]
    for i in range(26):
        pos=16*(12+i if i<18 else 16+i)
        prompt[pos:pos+16]=tile(visuals.outlined(glyph(chr(65+i))))
    assert not any(chrrom[bank*1024:(bank+1)*1024])
    chrrom[bank*1024:(bank+1)*1024]=prompt


def story_pages(chrdata):
    """Each illustration has its own 4 KiB background and ASCII captions."""
    pages, patterns = storyart.cards()
    lines = [
        ('THE MISSING PRINCESS', 'PRINCESS PENNY BROUGHT', 'MIDNIGHT COOKIES FOR CRUMBS'),
        ('TROUBLE OVER CLOVER RUN', 'KING HOOT SNATCHED PENNY', 'AND HER BAG OF COOKIES'),
        ('THE FIRST CLUE', 'ONE COOKIE AT EVERY TURN', 'PENNY LEFT A TRAIL'),
        ('A TORN BAG', 'WHITE FEATHERS IN THE SEAM', 'NEXT STOP / FROST HALL'),
        ('A NARROW ESCAPE', 'HOOT FLED OVER THE PINES', 'PENNY DROPPED A HONEYCOMB'),
        ('THE ROYAL PANTRY', 'EVERY EMPTY BIN IN TOWN', 'HAD FED ONE VERY FULL OWL'),
        ('DOWNRIVER', 'A BARGE FULL OF TREASURE', 'A COOKIE ON THE BOW'),
        ('THE LOST AND FOUND', 'MY BEAR AND YOUR OLD RADIO', 'HOOT HAD TAKEN EVERYTHING'),
        ('A JAM IN THE WORKS', 'PENNY FED HER TIN CROWN', 'TO THE GEARS OF THE MILL'),
        ('A SIGNAL FROM THE TOWER', 'THREE WAVES OF A BLUE FLAG', 'PENNY WAS IN EMBER KEEP'),
        ('YOU WIN', 'PENNY SPLIT THE LAST BURGER', 'WITH THE RESCUE CREW'),
        ('YOU WIN', 'ALL THE DENS ARE SAFE', 'A CROWN FOR CRUMBS'),
        ('ONE LAST DIVE', 'HOOT WANTED EVERY BIN', 'IN THE KINGDOM'),
        ('CLANG', 'PENNY LET HIM KEEP', 'THIS ONE'),
    ]
    assert len(pages) == len(lines)*1024 and len(patterns) == len(lines)*4096
    assert len(storyart.PALETTE) == 16
    assert len(patterns) <= 64*1024
    chrdata[128*1024:128*1024+len(patterns)] = patterns
    result = bytearray(pages)
    for i, (heading, first, second) in enumerate(lines):
        ending = i in (10,11)
        prompt = 'START TITLE' if ending else 'A NEXT   START SKIP'
        for y, text in ((2,heading), (20,first), (22,second),
                        (24,'DENS 00/32' if ending else ''), (26,prompt)):
            assert len(text) <= 28 and all(32 <= ord(c) <= 90 for c in text)
            pos = i*1024 + 32*y
            result[pos:pos+32] = text.center(32).encode('ascii')
    return result


def build():
    chrdata, title, player = graphics()
    scoreboard.cards(chrdata)
    chrdata.extend(guardians.banks(chrdata,tile))
    chrdata = chrdata.ljust(256*1024, b'\0')
    scenery = landmarks.install(chrdata, BIOMES, SCENERY)
    scoreboard.classic_prompts(chrdata)
    streets = goals.install(chrdata, scenery, BIOMES)
    font = [chrdata[i:i+16] for i in range(60*1024,64*1024,16)]
    album = list(soundtrack.album())
    assert len(album) == len({soundtrack.render(t) for _,_,_,t in album}) == 45
    labels = bytearray()
    for number, (_, _, name, _) in enumerate(album, 1):
        label = f'{number:02}  {name.upper()}'.center(24)
        assert len(label) == 24
        labels.extend(font.index(tile(glyph(c))) for c in label)
    names = ''.join(''.join(word.center(8) for word in name.upper().split())
                    for name, _ in STAGES)
    assert len(names) == 32*16 and len(STAGES) == len(BIOMES) == 32
    pause = pause_page(chrdata,24,names)
    # MMC3 R6 selects one 8 KiB map per course. R7 selects its shared
    # score in banks 32..40. Generate in CPU address order before splitting.
    scores = [soundtrack.install(i, bytearray(16384)) for i in range(9)]
    levels = bytearray()
    dens = set()
    for i, biome in enumerate(BIOMES):
        # Only keep themes supply both guardian cues.
        if i % 4 == 3:
            assert all(scores[biome][0xb03:0xb05]), STAGES[i][0]
        data = course(i)
        # Compare traversable geometry, ignoring cookies and scenery.
        den = bytes(t if t in (1,2,3,5,8) else 0
                    for j,t in enumerate(data[384*16:426*16]) if j%16 != 15)
        assert den not in dens, STAGES[i][0]
        dens.add(den)
        data[0xa21] = scenery[i]
        data[0xa22] = streets[i]
        data[0x9c8:0xa00] = pause[:56]
        data[0xa00:0xa10] = pause[56+i*16:72+i*16]
        data[0xb00:0xb20] = scores[biome][0xb00:0xb20]
        data[0x1400:0x1800] = scores[biome][0x1400:0x1800]
        levels.extend(data)
    for score_bank in scores:
        levels.extend(score_bank[8192:])
    assert len(levels) == 41*8192
    levels.extend(story_pages(chrdata))
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        for name, data in [('soloDemo',attract('clear.txt')), ('duoDemo',attract('coop.txt')),
                           ('player',bytes(player)), ('labels',labels),
                           ('stages',bytes(BIOMES.index(i) for i,_,_,_ in album)),
                           ('slots',bytes(slot for _,slot,_,_ in album)),
                           ('pages',bytes(soundtrack.PAGES)),
                           ('tiles',chrdata), ('title',title),
                           ('storyColors',storyart.PALETTE),
                           ('levels',levels), ('kick',score.kick()), ('effects',score.effects()),
                           ('finish',bytes(FINISH)), ('entrance',bytes(x for x,y in DENS)),
                           ('height',bytes(y*16-16 for x,y in DENS))]:
            (tmp/name).write_bytes(data)
        subprocess.run(['ca65','--bin-include-dir',folder,'main.s','-o',str(tmp/'game.o')],
                       cwd=HERE,check=True)
        subprocess.run(['ld65','-C','cartridge.cfg',str(tmp/'game.o'),'-o','TrashDash.nes'],
                       cwd=HERE,check=True)


if __name__ == '__main__':
    build()
