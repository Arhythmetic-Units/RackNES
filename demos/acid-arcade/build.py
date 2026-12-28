"""Build the three Acid Arcade cartridges. SPDX-License-Identifier: GPL-3.0-or-later"""
from math import sin, atan2, hypot, pi
from pathlib import Path
import runpy
import subprocess
import tempfile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
moth = runpy.run_path(str(HERE.parent / 'hex-moth' / 'build.py'))
# Five by seven, columns packed from top to bottom.
FONT = {
    'A':'7e0909097e','B':'7f49494936','C':'3e41414122','D':'7f4141221c',
    'E':'7f49494941','F':'7f09090901','G':'3e41415172','H':'7f0808087f',
    'I':'00417f4100','J':'204040403f','K':'7f08142241','L':'7f40404040',
    'M':'7f020c027f','N':'7f0408107f','O':'3e4141413e','P':'7f09090906',
    'Q':'3e4151215e','R':'7f09192946','S':'2649494932','T':'01017f0101',
    'U':'3f4040403f','V':'1f2040201f','W':'7f2018207f','X':'6314081463',
    'Y':'0304780403','Z':'6151494543','0':'3e5149453e','1':'00427f4000',
    '2':'6249514926','3':'2249494936','4':'1814127f10','5':'2f49494931',
    '6':'3e49494932','7':'0101710907','8':'3649494936','9':'264949493e',
    '-':'0808080808','/':'6010080403',':':'0036360000'
}


def glyph(c):
    im = Image.new('L', (8, 8))
    for x, bits in enumerate(bytes.fromhex(FONT.get(c, ''))):
        for y in range(7):
            if bits & (1 << y):
                im.putpixel((1+x, y), 3)
                im.putpixel((2+x, y), 3)
    return im


def icon(rows):
    im = Image.new('L', (8, 8))
    im.putdata([int(v) for row in rows.split() for v in row])
    return moth['tile'](im)


def landscape(game, phase):
    im = Image.new('L', (256, 240))
    d = ImageDraw.Draw(im)
    if game == 0:
        im.paste(moth['scene'](phase), (64, 40))
    # Repeat a small animated texture around the playfield.
    for y in range(32, 208, 8):
        for x in range(0, 256, 8):
            if game == 0 and 64 <= x < 192 and y < 136:
                continue
            if game == 0:
                if (x//8*7 + y//8*13) % 17 == 0:
                    d.line((x, y+3, x+6, y+3), 1)
                    d.line((x+3, y, x+3, y+6), 2 if phase == 2 else 1)
                elif (x+y*3) % 40 == 0:
                    d.point((x+phase*2, y+2), 2)
            elif game == 1:
                # Liquid interference field, centered on the net.
                for j in range(8):
                    for i in range(8):
                        u, v = (x+i) % 80-40, (y+j) % 80-40
                        wave = hypot(u, v)+3*sin(4*atan2(v, u)+phase*pi/2)
                        if int(wave+phase*2) % 16 in (0, 1):
                            im.putpixel((x+i, y+j), 1)
                if x == 128:
                    d.line((128, y, 128, y+3), 2)
            else:
                for i in range(8):
                    u = (x+i+phase*4)*pi/32
                    h = round(12*sin(u)+6*sin(3*u))
                    for edge in range(3):
                        for k in (0, 1, 2):
                            v = 49+h+edge*6+k
                            if y <= v < y+8 or y <= 239-v < y+8:
                                im.putpixel((x+i, v if y <= v < y+8 else 239-v), edge+1)
                if 80 <= y <= 152 and (x+3*y) % 56 == 0:
                    d.line((x+6-phase*2, y+3, x+7-phase*2, y+3), 1)
    if game == 2:
        # The sun spins behind the flight path. Leave the pilots in clear sky.
        for y in range(80, 160):
            for x in range(104, 184):
                u, v = x-144, y-120
                r = hypot(u, v)
                if r < 38:
                    z = r/6 + atan2(v, u)*3/pi + phase/2
                    if r < 11:
                        value = 3 if abs(v) < 3 and abs(u) < 5 else 2
                    elif r > 35:
                        value = 2
                    else:
                        value = (0, 1, 1, 2)[int(z*2+10) % 4]
                    im.putpixel((x, y), value)
    for y in (26, 208):
        d.line((0, y, 255, y), 2, 2)
    for x in range(0, 256, 8):
        for y in (0, 232):
            d.polygon([(x, y+7), (x+7, y), (x+7, y+3), (x+3, y+7)], 2)
    return im


def graphics(game, title):
    sprites = b''.join(map(icon, [
        '00033000 00033000 00322300 10322301 13333331 33311333 31022013 00011000',
        '00033000 00322300 03211230 32100123 32100123 03211230 00322300 00033000',
        '00033000 00033000 00033000 00033000 00022000 00022000 00011000 00011000',
        '00333300 03222230 32332223 32332223 32222223 32222113 03221130 00333300',
        '03333330 03222210 03233210 03233210 03233210 03233210 03222210 03333330',
        '33333333 32322221 32322221 32322221 32322221 32322221 32322221 11111111',
        '00333300 03222230 32223323 33223323 32222223 03233230 00333300 00200200',
        '30000003 03033030 00300300 03033030 03033030 00300300 03033030 30000003',
        '33000033 03000030 00300300 00033000 00033000 00300300 03000030 33000033',
        '00000000 00000000 00022000 00211200 00211200 00022000 00000000 00000000'
    ])).ljust(4096, b'\0')
    banks = [bytearray(b''.join(moth['tile'](glyph(chr(i))) for i in range(91)))
             for _ in range(4)]
    # Reclaim the non-printing codes for background art.
    free = [i for i in range(256) if chr(i) not in FONT and i != 32]
    table = bytearray(1024)
    frames = [landscape(game, p) for p in range(4)]
    unique = {}
    for y in range(30):
        for x in range(32):
            box = (8*x, 8*y, 8*x+8, 8*y+8)
            key = tuple(moth['tile'](im.crop(box)) for im in frames)
            if key not in unique:
                n = free.pop()
                unique[key] = n
                for b, data in zip(banks, key):
                    b.extend(bytes(4096-len(b)))
                    b[n*16:n*16+16] = data
            table[y*32+x] = unique[key]
    for y in range(16):
        for x in range(16):
            color = (x//2 + y//2) % 4
            table[960+8*(y//2)+x//2] |= color << (4*(y%2)+2*(x%2))

    def text(row, col, line):
        pos = row*32+col
        table[pos:pos+len(line)] = line.encode()

    text(2, 2, 'P1 00' if game == 1 else 'PT 00')
    text(2, 16-len(title)//2, title)
    text(2, 25, 'P2 00' if game == 1 else 'HP 03')
    hint = ['MOVE LR   A FIRE   B FOCUS', 'MOVE UD   A BOOST   B SLOW',
            'HOLD A TO RISE   DODGE BARS'][game]
    text(27, 16-len(hint)//2, hint)
    return table, b''.join(b+sprites for b in banks)


def soundtrack(game):
    # 16 bars. Chopped breakbeat, four-on-the-floor, and half-time triplets.
    rows = []
    for step in range(256):
        bar, s = divmod(step, 16)
        root = [33, 38, 35][game] + [
            [0, 1, 0, -2, 3, 1, 7, -5], [0, -3, 5, 7, 0, 9, 5, 2],
            [0, 3, 8, 5, 0, 10, 8, 7]][game][bar % 8]
        riff = [[0, 12, 7, 13, 0, 3, 7, 15, 12, 7, 6, 3, 0, 10, 1, 7],
                [4, 7, 9, 16, 12, 7, 4, 2, 4, 12, 14, 9, 7, 4, 2, 7],
                [12, 7, 3, 14, 10, 7, 15, 12, 7, 10, 19, 15, 12, 14, 10, 7]][game]
        fill = bar % 4 == 3 and s >= 12
        kick = s in [(0, 3, 6, 10, 11, 14), (0, 4, 8, 12), (0, 7, 10)][game]
        snare = s in ((4, 12) if game != 2 else (8,)) or fill
        for tick in range(6):
            t = tick % (2 if game == 2 else 3) if fill else tick
            note = riff[(s+4*(bar%2)) % 16]
            octave = 12 if (fill and tick > 2) or (bar >= 8 and s%3 == 0) else 0
            bass = root + (12 if s in (3, 7, 14) else 0)
            notes = (root+24+note+octave, root+12+riff[(s-3) % 16],
                     bass+(12-5*t if kick and t < 3 else 0))
            a, b, c = [round(1789773/((32 if i == 2 else 16)*440*2**((n-69)/12)))-1
                       for i, n in enumerate(notes)]
            lead = [11, 9, 7, 5, 3, 2][t] if fill or s%4 != game else 0
            echo = [7, 6, 5, 4, 3, 2][tick] if bar % 4 or s%2 else 0
            noise = ([15, 12, 10, 8, 5, 3] if snare else [7, 3, 1, 0, 0, 0])[t]
            rows.append([0x30 | (((game+bar//4)%3)<<6) | lead, a&255, a>>8,
                         0x70 | echo, b&255, b>>8, c&255, c>>8, 0x30 | noise,
                         0x87 if fill else 8 if snare else 2+s%3,
                         int(kick and tick == 0), step%4])
    return bytes(v for column in zip(*rows) for v in column)


def build(game, title):
    table, tiles = graphics(game, title)
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        for name, data in [('map', table), ('tiles', tiles), ('song', soundtrack(game)),
                           ('kick', moth['kick_sample']()),
                           ('wave', bytes(round(124+46*sin(2*pi*i/256)) for i in range(256)))]:
            (tmp/name).write_bytes(data)
        subprocess.run(['ca65', '-D', f'GAME={game}', '--bin-include-dir', folder,
                        'main.s', '-o', str(tmp/'game.o')], cwd=HERE, check=True)
        subprocess.run(['ld65', '-C', 'cartridge.cfg', str(tmp/'game.o'), '-o',
                        title.title().replace(' ', '')+'.nes'], cwd=HERE, check=True)


if __name__ == '__main__':
    for i, name in enumerate(['HEX MOTH DX', 'LAVA RALLY', 'DREAM DIVE']):
        build(i, name)
