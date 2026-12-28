"""Build Hex Moth, an original NTSC CNROM cartridge. SPDX-License-Identifier: GPL-3.0-or-later"""
from math import exp, pi, sin, cos
from pathlib import Path
from struct import pack

from PIL import Image, ImageDraw, ImageOps


def scene(phase):
    # One wing and half a skull, reflected across the vertical seam.
    half = Image.new('L', (64, 96))
    d = ImageDraw.Draw(half)
    flap = [0, 6, 15, 8][phase]
    tip = 2 + flap
    d.polygon([(54, 42), (28, 15), (1, tip), (6, 39), (17, 54),
               (6, 84-flap), (27, 72), (33, 91-flap), (57, 54)], 2)
    d.polygon([(51, 43), (25, 17), (4, tip+4), (12, 39), (26, 54),
               (13, 77-flap), (37, 61), (34, 84-flap), (53, 53)], 1)
    for i in range(3):
        d.line([(49, 47+i*3), (8+i*4, tip+8+i*5)], 2, 2)
        d.line([(45, 51+i*3), (19+i*8, 69-flap//2)], 2, 2)
    y = 32 + flap//2
    d.polygon([(8, y-6), (22, y-10), (38, y+5), (23, y+10)], 0)
    d.ellipse((15, y-6, 29, y+7), 3)
    d.ellipse((19, y-5, 25, y+5), 2)
    d.line((22, y-3, 22, y+3), 0, 2)
    d.line([(59, 34), (45, 9), (33, 4)], 3, 2)
    d.rectangle((31, 2, 35, 6), 2)
    d.line([(56, 62), (47, 76), (49+phase*2, 88), (44+phase*3, 95)], 2, 3)
    d.polygon([(64, 22), (50, 24), (38, 37), (42, 59), (51, 64),
               (54, 74+flap//2), (64, 76+flap//2)], 0, 1, 3)
    d.polygon([(64, 25), (52, 27), (42, 39), (45, 56), (53, 61),
               (56, 70), (64, 70)], 3)
    d.polygon([(64, 29), (56, 35), (64, 41)], 2)
    d.polygon([(46, 40), (62, 47), (58, 56), (49, 54)], 0)
    d.rectangle((52+phase, 47, 55+phase, 51), 2)
    d.polygon([(64, 54), (60, 60), (64, 60)], 0)
    for x in (55, 59, 63):
        d.rectangle((x, 64, x+1, 71+flap//3), 0)
    frame = Image.new('L', (128, 96))
    frame.paste(half)
    frame.paste(ImageOps.mirror(half), (64, 0))
    if phase == 2:
        # Tear only the monster, leaving the playfield in sync.
        for y, dx, height in [(22, 5, 2), (46, -7, 4), (51, 4, 2), (72, 6, 3)]:
            frame.paste(frame.crop((0, y, 128, y+height)), (dx, y))
        draw = ImageDraw.Draw(frame)
        draw.ellipse((45, 39, 82, 59), 0, 2, 2)
        draw.ellipse((54, 40, 73, 58), 3)
        draw.ellipse((60, 40, 67, 58), 0)
        draw.rectangle((64, 43, 67, 46), 2)
    return frame


def tile(im):
    return bytes(sum(((im.getpixel((x, y)) >> plane) & 1) << (7-x)
                     for x in range(8)) for plane in range(2) for y in range(8))


def graphics():
    banks = [bytearray() for _ in range(4)]
    table = bytearray(1024)
    index = {}

    def add(images):
        key = tuple(map(tile, images))
        if key not in index:
            index[key] = len(index)
            for bank, data in zip(banks, key):
                bank.extend(data)
        return index[key]

    def icon(rows):
        im = Image.new('L', (8, 8))
        im.putdata([int(p) for row in rows for p in row.ljust(8, '0')])
        return add([im]*4)

    icon(['']*8)
    frames = [scene(i) for i in range(4)]
    for y in range(12):
        for x in range(16):
            box = (8*x, 8*y, 8*x+8, 8*y+8)
            table[32*(7+y)+8+x] = add([im.crop(box) for im in frames])

    # Tiny arcade marquee, health meter and receding runway.
    letters = dict(H='5557555', E='7446447', X='5552555', M='5777555',
                   O='7555557', T='7222222')
    for i, c in enumerate('HEX MOTH'):
        if c != ' ':
            table[64+3+i] = icon([''.join('33' if int(v) & b else '00'
                                           for b in (4, 2, 1)) for v in letters[c]])
    bar = icon(['', '222222', '333333', '222222', '222222', '111111'])
    table[64+14:64+29] = bytes([bar])*15
    star = icon(['', '0001', '0002', '0123210', '0002', '0001'])
    dot = icon(['', '0011'])
    for i in range(93):
        x, y = (i*13+3) % 32, (i*7+i//5) % 17+4
        if not table[y*32+x]:
            table[y*32+x] = star if i % 5 == 0 else dot
    # Project a road into a repeating 64-pixel strip. The horizontal lines
    # accelerate toward the player as the animation advances.
    roads = []
    for phase in range(4):
        road = Image.new('L', (64, 64))
        d = ImageDraw.Draw(road)
        for i in range(-4, 5):
            d.line((32+8*i, 0, 32+32*i, 63), 1)
        for i in range(6):
            y = round(64*((i+phase/4)/6)**2)
            d.line((0, y, 63, y), 2 if i == 0 else 1)
        roads.append(road)
    for y in range(8):
        for x in range(8):
            box = (8*x, 8*y, 8*x+8, 8*y+8)
            n = add([road.crop(box) for road in roads])
            for j in range(4):
                table[(22+y)*32+8*j+x] = n
    for i in range(64):
        table[960+i] = 0x55 if i < 8 else 0xaa if i >= 40 else 0
    sprites = [
        icon(['00033', '00033', '003223', '10322301', '13333331',
              '33311333', '31022013', '00011']),
        icon(['00022', '002332', '0231132', '23100132', '23100132',
              '0231132', '002332', '00022']),
        icon(['00033']*6),
        icon(['0022022', '02222222', '02233222', '0022222', '000222', '00002']),
    ]
    assert len(index) <= 256, len(index)
    return table, b''.join(b.ljust(8192, b'\0') for b in banks), sprites


def score():
    # Six video frames per sixteenth. Two-bar drum cells under a 16-bar form.
    rows = []
    for step in range(256):
        bar, s = divmod(step, 16)
        root = 33 + [0, 0, 1, -2, 0, 3, 1, -5, 5, 1, 0, 7, 0, -2, 1, 0][bar]
        fill = bar % 4 == 3 and s >= 12
        sparse = 8 <= bar < 10
        kick = s in ([0, 10] if sparse else [0, 3, 7, 10, 14] if bar % 2 else [0, 6, 8, 11])
        snare = s in (4, 12) or fill
        lead = [12, 19, 24, 13, 12, 27, 19, 18, 24, 12, 13, 31, 27, 19, 13, 7][s]
        for t in range(6):
            tick = t % 3 if fill else t
            bass = root + [0, 0, 12, 0, 0, 7, 0, 13][s % 8]
            notes = [root+lead+12+(12 if fill and t >= 3 else 0),
                     bass+12+(7 if sparse else 0), bass+(12-t*4 if kick and t < 3 else 0)]
            periods = [round(1789773 / ((32 if i == 2 else 16)*440*2**((n-69)/12)))-1
                       for i, n in enumerate(notes)]
            a, b, c = periods
            volume = [9, 7, 5, 4, 2, 1][tick] if fill or s % 3 != 1 else 0
            if bar in (0, 1, 10) and s % 4 != 2:
                volume = 0
            noise = ([15, 12, 9, 6, 4, 2] if snare else [7, 3, 1, 0, 0, 0])[tick]
            rows.append([0x30 | ((bar//2 % 3) << 6) | volume, a & 255, a >> 8,
                         0xb0 | ([10, 9, 7, 6, 4, 2][t] if s % 4 != 1 else 0),
                         b & 255, b >> 8, c & 255, c >> 8, 0x30 | noise,
                         0x89 if fill else 8 if snare else 2+s % 3,
                         int(kick and t == 0), (step + (tick//2 if fill else 0)) % 4])
    return bytes(v for column in zip(*rows) for v in column)


def kick_sample():
    # One-bit delta modulation of a downward sine sweep with a sharp transient.
    level = 64
    data = bytearray(641)
    for i in range(len(data)*8):
        t = i*54/1789773
        target = 64 + 54*exp(-22*t)*sin(2*pi*(47*t+2.8*(1-exp(-70*t))))
        if level < target:
            data[i//8] |= 1 << (i % 8)
            level += 2
        else:
            level -= 2
    return data


def program(ship, orb, bolt, heart):
    # Emit 6502 instructions directly. Zero page $00..$17 holds score pointers,
    # $20..$26 hold time, pad, ship X, animation, repeat start, scratch and page.
    code = bytearray()
    labels = {}
    branches = []

    def emit(*values):
        code.extend(values)

    def label(name):
        labels[name] = len(code)

    def branch(opcode, name):
        emit(opcode, 0)
        branches.append((len(code)-1, name))

    def write(addr, value):
        emit(0xa9, value, 0x8d, addr & 255, addr >> 8)  # LDA #value / STA abs

    def wait(name):
        label(name)
        emit(0x2c, 2, 0x20)  # BIT PPUSTATUS
        branch(0x10, name)  # BPL

    emit(0x78, 0xd8, 0xa2, 0xff, 0x9a, 0xe8)  # SEI CLD LDX #$ff TXS INX
    for addr in (0x2000, 0x2001, 0x4010, 0x4015):
        write(addr, 0)
    write(0x4017, 0x40)
    emit(0x2c, 2, 0x20)
    wait('warm')
    label('clear')
    emit(0xa9, 0, 0x95, 0, 0xa9, 0xff, 0x9d, 0, 2, 0xe8)
    branch(0xd0, 'clear')
    wait('ready')
    write(0x2006, 0x20)
    write(0x2006, 0)
    for page in range(4):
        label(page)
        emit(0xbd, 0, 0x88+page, 0x8d, 7, 0x20, 0xe8)
        branch(0xd0, page)
    for addr, value in [(0x4015, 15), (0x4001, 8), (0x4005, 8), (0x4008, 0xff),
                        (0x400f, 8), (0x4010, 15), (0x4011, 64),
                        (0x4012, 0x80), (0x4013, 40), (0x22, 124)]:
        write(addr, value)
    for i in range(12):
        write(i*2+1, 0x90+6*i)

    wait('frame')
    write(0x2003, 0)
    write(0x4014, 2)
    emit(0xa5, 0x23, 0x8d, 0xff, 0x87)  # bank select against $ff for bus conflicts
    write(0x2006, 0x3f)
    write(0x2006, 0)
    emit(0xa5, 0x26, 0x29, 3, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0xaa)
    emit(0xa0, 32)
    label('palette')
    emit(0xbd, 0, 0x8c, 0x8d, 7, 0x20, 0xe8, 0x88)
    branch(0xd0, 'palette')
    write(0x2000, 0)  # Restore nametable zero after palette addressing.
    emit(0xa5, 0x21, 0x29, 2)
    branch(0xf0, 'scroll')
    emit(0xa5, 0x20, 0x29, 7)
    label('scroll')
    emit(0x8d, 5, 0x20)
    write(0x2005, 0)
    write(0x2001, 0x1e)

    # Read A through Right, rotating bit zero into the high end of the pad.
    write(0x4016, 1)
    write(0x4016, 0)
    emit(0xa2, 8)
    label('pad')
    emit(0xad, 0x16, 0x40, 0x4a, 0x66, 0x21, 0xca)
    branch(0xd0, 'pad')
    emit(0xa4, 0x20, 0xa5, 0x21, 0x29, 2)
    branch(0xd0, 'repeat')
    emit(0x84, 0x24)
    branch(0xf0, 'play')  # STA/STY preserve Z
    label('repeat')
    emit(0x98, 0x38, 0xe5, 0x24, 0x29, 15, 0x18, 0x65, 0x24, 0xa8)
    label('play')
    for i, reg in enumerate([0, 2, 3, 4, 6, 7, 10, 11, 12, 14]):
        emit(0xb1, i*2)  # LDA (pointer),Y
        if reg in (3, 7, 11):
            # Avoid resetting oscillator phase on every frame.
            emit(0x09, 8, 0xc5, 0x30+i)
            branch(0xf0, f'same{i}')
            emit(0x85, 0x30+i)
        emit(0x8d, reg, 0x40)
        label(f'same{i}')
    emit(0xb1, 20)
    branch(0xf0, 'animate')
    write(0x4015, 15)
    write(0x4015, 31)
    label('animate')
    emit(0xb1, 22, 0x85, 0x23)

    # Auto-pilot, with left/right overrides. A takes over pulse one.
    emit(0xa5, 0x21, 0x29, 0xc0)
    branch(0xf0, 'auto')
    branch(0x30, 'right')
    emit(0xa5, 0x22, 0xc9, 12)
    branch(0x90, 'fire')
    emit(0xc6, 0x22, 0xc6, 0x22)
    branch(0xb0, 'fire')
    label('right')
    emit(0xa5, 0x22, 0xc9, 236)
    branch(0xb0, 'fire')
    emit(0xe6, 0x22, 0xe6, 0x22)
    branch(0x90, 'fire')
    label('auto')
    emit(0xa6, 0x20, 0xbd, 0, 0xf0, 0x85, 0x22)
    label('fire')
    emit(0xa5, 0x21, 0x29, 1)
    branch(0xf0, 'normal')
    write(0x4000, 0x78)
    emit(0xa5, 0x20, 0x29, 15, 0x0a, 0x0a, 0x09, 0x20, 0x8d, 2, 0x40)
    write(0x4003, 8)
    write(0x32, 8)
    label('normal')
    write(0x200, 202)
    write(0x201, ship)
    write(0x202, 0)
    emit(0xa5, 0x22, 0x8d, 3, 2)
    for i in range(3):
        base = 0x204+4*i
        write(base, 218)
        write(base+1, heart)
        write(base+2, 1)
        write(base+3, 17+10*i)

    # Three rotating rings of eight shots and a stream of player tracers.
    emit(0xa2, 0)
    label('rings')
    emit(0x8a, 0x0a, 0x0a, 0x0a, 0x18, 0x65, 0x20, 0xa8)
    for i in range(3):
        offset = 16+32*i
        for axis in (0, 1):
            emit(0xb9, 0, 0xf1+2*i+axis, 0x9d, offset+3*axis, 2)
        emit(0xa9, orb, 0x9d, offset+1, 2, 0xa9, i, 0x9d, offset+2, 2)
    emit(0xe8, 0xe8, 0xe8, 0xe8, 0xe0, 32)
    branch(0xd0, 'rings')
    for i in range(8):
        base = 0x270+i*4
        emit(0xa5, 0x20, 0x0a, 0x0a, 0x18, 0x69, 16*i, 0x29, 127,
             0x85, 0x25, 0xa9, 200, 0x38, 0xe5, 0x25, 0x8d, base & 255, 2)
        write(base+1, bolt)
        emit(0xa5, 0x21, 0x29, 1, 0x8d, (base+2) & 255, 2,
             0xa5, 0x22, 0x8d, (base+3) & 255, 2)
    emit(0xe6, 0x20)
    branch(0xd0, 'next')
    emit(0xe6, 0x26, 0xa5, 0x26, 0xc9, 6)
    branch(0x90, 'page')
    write(0x26, 0)
    label('page')
    for i in range(12):
        emit(0xa5, 0x26, 0x18, 0x69, 0x90+6*i, 0x85, 2*i+1)
    label('next')
    emit(0x4c, *pack('<H', 0x8000+labels['frame']))
    for pos, name in branches:
        code[pos] = pack('b', labels[name]-pos-1)[0]
    return code


def build():
    table, chr_data, sprites = graphics()
    prg = bytearray([255])*32768

    def put(offset, data, limit):
        assert offset+len(data) <= limit
        prg[offset:offset+len(data)] = data

    put(0, program(*sprites), 0x7ff)
    put(0x800, table, 0xc00)
    for i, (dark, hot, light) in enumerate([(0x13, 0x25, 0x3c), (0x12, 0x2b, 0x39),
                                            (0x14, 0x26, 0x37), (0x11, 0x23, 0x34)]):
        put(0xc00+32*i, bytes([15, dark, hot, light, 15, dark, hot, 48,
                               15, 2, dark, hot, 15, 1, 2, 3,
                               15, 17, 44, 48, 15, 5, 37, 55,
                               15, 19, 40, 48, 15, 1, 2, 3]), 0xd00)
    put(0x1000, score(), 0x5800)
    put(0x6000, kick_sample(), 0x7000)
    for j in range(256):
        angle = 2*pi*j/256
        prg[0x7000+j] = round(124+72*sin(angle)+21*sin(3*angle))
        for ring in range(3):
            a = angle*(1 if ring != 1 else -2)+ring*.4
            prg[0x7100+512*ring+j] = round(102+(59+12*ring)*sin(a))
            prg[0x7200+512*ring+j] = round(124+(76+18*ring)*cos(a))
    prg[-6:] = pack('<HHH', 0x8000, 0x8000, 0x8000)
    return b'NES\x1a\x02\x04\x30'+bytes(9)+prg+chr_data


if __name__ == '__main__':
    Path(__file__).with_name('HexMoth.nes').write_bytes(build())
