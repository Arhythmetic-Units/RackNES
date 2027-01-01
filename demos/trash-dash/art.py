"""Trash Dash pixel art. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from PIL import Image, ImageDraw


def grid(rows):
    image = Image.new('L', (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == image.width, row
        for x, value in enumerate(row):
            if value != '.':
                image.putpixel((x, y), int(value))
    return image


def raccoon(step):
    head = [
        '................',
        '................',
        '..111......111..',
        '.12221111112221.',
        '.12112222221121.',
        '.11222222222211.',
        '..1223332233321.',
        '.12233113311331.',
        '.12311111111131.',
        '1231131111311131',
        '1231111331111331',
        '1233113333113321',
        '.12333311333321.',
        '..1233333333321.',
        '...12331133321..',
        '...12211111121..',
    ]
    body = [
        ['..122233333221..', '..112123332111..', '..111133333111..', '..122233333221..',
         '..122223332221..', '...1122222211...', '...1111111111...', '...1111..1111...'],
        ['....122333211...', '...12223332111..', '..11122333211...', '..11.1223321....',
         '....1122222111..', '...11211111111..', '..1111..........', '...11...........'],
        ['....12233321....', '....12233321....', '....12211321....', '....12211121....',
         '.....1222221....', '.....112211.....', '......11111.....', '......11111.....'],
        ['..111223332111..', '..112223332211..', '....12233321....', '....12233321....',
         '...1122222211...', '...1111111111...', '................', '................']
    ]
    if step:
        # Look into the run. The frame is mirrored when heading left.
        head[6:] = [
            '..1222333322331.',
            '.122233113331131',
            '.122331111111111',
            '1223311311111311',
            '1223311111331111',
            '1222331133331131',
            '.12233333311331.',
            '..1223333333331.',
            '...12233331131..',
            '...1111222211...',
        ]
    return grid(head+body[step])


def plump_raccoon(step, compact=False):
    """Burger form. Keep the feet on the same baseline as the small form."""
    head = [
        '....111..........111....',
        '...122211......112221...',
        '...123221111111122321...',
        '...121122222222221121...',
        '...112222222222222211...',
        '...122233332233332221...',
        '..12223311333311332221..',
        '..12233111111111133221..',
        '.1223111311111131113221.',
        '.1223111111331111113221.',
        '.1233311133333311133321.',
        '.1233333333113333333321.',
        '..12333331333313333321..',
        '..12233333111133333221..',
    ]
    belly = [
        '..12221122333322112221..',
        '.1222111333333331112221.',
        '.1222213333333333122221.',
        '.1222233333333333322221.',
        '.1222233333333333322221.',
        '..12222333333333322221..',
        '...122222333333222221...',
        '....1122222222222211....',
    ]
    feet = [
        ['....1111111111111111....', '....11111......11111....'],
        ['..11111111111111111111..', '..11111..........11111..'],
        ['......111111111111......', '.......1111..1111.......'],
        ['...111111111111111111...', '........................'],
    ]
    if step:
        # Turn the mask toward the run, leaving a round cheek behind it.
        for y in range(5, 14):
            row = head[y]
            head[y] = row[:5] + '2' + row[5:18] + row[19:]
        belly[0:3] = [
            '..12222211333333221121..',
            '.1222221113333333311121.',
            '.1222222133333333331221.',
        ]
    if step == 2:
        # Squash on the planted foot.
        head = ['.'*24] + head
        belly.pop(4)
    elif step == 3:
        belly[0:3] = [
            '.1112222233333332222111.',
            '.1111222333333333221111.',
            '..12222333333333332221..',
        ]
    rows = head + belly + feet[step]
    assert len(rows) == 24 and all(len(row) == 24 for row in rows)
    if compact:
        # Two players and the four-tile boss share eight slots per scanline.
        keep = (1, 2, 3, 5, 7, 8, 9, 11, 12, 14, 15, 16, 18, 20, 21, 22)
        rows = [''.join(row[i] for i in keep) for row in rows]
    return grid(rows)


def tail():
    return grid(['..111...', '.13331..', '1333331.', '1333331.',
                 '1111111.', '1111111.', '1222221.', '1222221.',
                 '.111111.', '.1111111', '..122222', '..122222',
                 '..112222', '...11111', '.....111', '........'])


def enemy(kind, alt=False):
    if kind == 0:  # Ladybug in a dotted shell, facing left.
        rows = ['................', '..1...1.........', '...1.1..........',
                '....111111111...', '...11222112221..', '..1112221122221.',
                '.13311222222221.', '.131111221122221', '.131111221122221',
                '.133111222222111', '..1111111111111.', '...11111111111..',
                '....1...1...1...', '...11..11..11...', '................','................']
        if alt:
            rows[13] = '....11..11..11..'
    elif kind == 1:  # Two wing poses, banded abdomen, stinger.
        rows = ['......11..11....','.....13311331...','.....13311331...',
                '..1...133331....','...1...1111.....','....11111111....',
                '..11222112211...', '.1222221122111..', '.121122112211211',
                '.12112211221111.', '.1222221122111..','..11111111111...',
                '....1....1......','................','................','................']
        if alt:
            rows[:4] = ['................']*4
            rows[4:7] = ['...1....111111..','....11113333331.','..112221111111..']
    else:  # Thornback. The long spines are the danger cue.
        rows = ['........1.......','....1..121...1..','...121.121..121.',
                '...121122111221.', '...12222221221..','...1222222222111',
                '..11212212212221','.13311222222211.','13333112222221..',
                '131331112222221.', '1313333112222221','1133333312222111',
                '.1333333311111..','..11111111111...', '...11....11.....',
                '...11....11.....']
        if alt:
            rows[9:11] = ['133331112222221.', '1113333112222221']
    return grid(rows)


def grove(theme):
    """A four-by-four-cell tree with its own crown and bark per biome."""
    im = Image.new('L', (64, 64))
    d = ImageDraw.Draw(im)
    d.polygon([(21,63),(26,57),(28,27),(37,27),(39,57),(45,63)], 1)
    d.line([(30,61),(32,40),(22,30)], 2, 3)
    d.line([(34,51),(36,40),(47,32)], 1, 5)
    d.line((36,55,36,60), 2, 2)
    if theme == 1:
        # Pine with snow shelves.
        for y, half in [(43,28),(32,22),(21,16)]:
            points = [(32,y-21),(32+half,y),(41,y-3),(36,y+3),
                      (27,y),(22,y+3),(19,y-3),(32-half,y)]
            d.polygon(points, 1)
            d.polygon([(32,y-20),(32+half-5,y-5),(33,y-9),
                       (22,y-3),(32-half+7,y-7)], 2)
            d.polygon([(32,y-20),(39,y-12),(32,y-14),(25,y-10)], 3)
    elif theme == 2:
        # Shelf mushrooms with pinprick lights.
        for x, y, r in [(33,29,26),(16,42,15),(49,45,13)]:
            d.ellipse((x-r,y-7,x+r,y+5),1)
            d.ellipse((x-r+3,y-4,x+r-3,y+2),3)
            d.pieslice((x-r,y-r,x+r,y+r),180,360,2,1,2)
            for i in range(-1,2):
                u,v = x+i*r//2,y-r//2+abs(i)*3
                d.ellipse((u-2,v-3,u+2,v+1),3)
    else:
        # Round, overlapping clusters. Offset the highlights toward the sun.
        for x,y,r in [(15,32,14),(47,32,15),(32,33,15),(20,20,12),(43,19,12),(31,14,13)]:
            d.ellipse((x-r,y-r,x+r,y+r),1)
            d.ellipse((x-r+1,y-r+1,x+r-2,y+r-5),2)
            d.arc((x-r+3,y-r+3,x+r-4,y+r-4),195,279,3,3)
            for u,v in [(x+3,y-2),(x-5,y+4)]:
                d.line((u-1,v,u+1,v+1),3,2)
                d.line((u+2,v+1,u+4,v-1),3,2)
    return im


def sky(theme):
    im = Image.new('L', (64, 48))
    d = ImageDraw.Draw(im)
    if theme in (1,3):
        d.ellipse((13,4,50,41), 2)
        d.ellipse((14,4,47,37), 3)
        if theme == 3:
            d.ellipse((23,1,55,31), 0)
        else:
            for x,y,r in [(24,15,4),(31,12,2),(39,25,3),(23,28,2)]:
                d.ellipse((x-r,y-r,x+r,y+r),2)
        return im
    for x,y,r in [(10,32,8),(20,28,12),(32,22,17),(47,27,12),(55,33,7)]:
        d.ellipse((x-r,y-r,x+r,y+r),2)
    for x,y,r in [(10,30,7),(20,25,11),(32,20,16),(47,25,11),(55,31,6)]:
        d.ellipse((x-r,y-r,x+r,y+r),3)
    d.rectangle((8,30,55,36),3)
    return im


def metatiles(theme):
    out = []

    def new(fill=0):
        im = Image.new('L', (16,16),fill)
        out.append(im)
        return ImageDraw.Draw(im)

    def cut(im):
        for y in range(0, im.height, 16):
            for x in range(0, im.width, 16):
                out.append(im.crop((x,y,x+16,y+16)))

    new()
    for top in (True,False):
        d = new(1)
        for x,y in [(2,3),(9,1),(12,7),(5,10),(1,14),(13,13)]:
            d.line((x,y,x+2,y),2)
            d.point((x+1,y+1),2)
        if top:
            d.rectangle((0,0,15,6),2)
            d.rectangle((0,0,15,2),3)
            for x in (0,6,11):
                d.polygon([(x,6),(x+4,6),(x+2,9)],2)
                d.line((x,2,x+2,4),3)
    # Golden den board and cracked planks for a belly flop.
    d = new()
    d.rounded_rectangle((0,0,15,15),3,1)
    d.rounded_rectangle((1,1,14,13),2,2)
    d.line((3,1,12,1),3)
    d.polygon([(7,2),(9,6),(13,7),(9,9),(7,13),(5,9),(2,7),(5,6)],1)
    d.polygon([(7,3),(8,6),(11,7),(8,8),(7,11),(6,8),(4,7),(6,6)],3)
    d = new()
    d.rounded_rectangle((0,0,15,15),2,1)
    d.rectangle((1,1,14,12),2)
    d.line((1,1,14,1),3)
    d.line((1,7,14,7),1)
    d.polygon([(6,0),(9,0),(7,5),(12,4),(9,10),(11,15),(5,15),
               (8,8),(3,9)],1)
    d.line((9,0,8,3),3)
    d.line((12,5,10,9),3)
    d.line((3,9,5,9),3)
    # Suspended timber bridge, brass fasteners.
    d = new()
    d.rounded_rectangle((0,0,15,15),2,1)
    d.rectangle((1,1,14,11),2)
    d.line((1,1,14,1),3)
    d.line((1,7,14,7),1)
    for x in (2,12):
        d.rectangle((x,4,x+1,5),1)
        d.line((x,4,x+1,4),3)
    d = new()
    d.ellipse((0,6,9,15),1)
    d.ellipse((6,4,15,15),2)
    d.arc((7,5,14,14),200,300,3,2)
    d = new()
    d.line((7,5,7,9),3)
    d.line((5,7,9,7),3)
    d = new()
    d.rectangle((1,13,14,15),1)
    d.line([(3,6),(12,8),(3,10),(12,12)],3,2)
    d.rounded_rectangle((0,0,15,5),2,2,1)
    d.line((2,2,13,2),3)
    d = new()
    d.line((7,9,7,15),1,2)
    d.ellipse((2,12,6,14),2)
    d.ellipse((5,5,11,11),3)
    d.rectangle((7,7,9,9),1)
    cut(sky(theme))
    cut(grove(theme))
    # Tree hollow with a lit doorway.
    im = Image.new('L',(48,64))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2,0,45,76),21,1)
    for i in (5,9,37,41):
        d.line((i,20,i,63),2,2)
    d.rounded_rectangle((10,13,37,80),14,2)
    d.rounded_rectangle((13,16,34,78),12,3)
    for i in (20,27):
        d.line((i,29,i,63),2,1)
    d.rectangle((27,43,30,46),1)
    d.ellipse((19,4,28,13),3)
    cut(im)
    im = Image.new('L',(96,32))
    d = ImageDraw.Draw(im)
    for x in range(96):
        y = 1+round(18*((x-48)/48)**2)
        for i in range(3):
            d.line((x,y+i*4,x,y+i*4+3),i+1)
    cut(im)
    d = new()
    d.line((3,0,3,15),3,2)
    d.polygon([(5,1),(15,5),(5,10)],2)
    d = new()
    d.line((3,0,3,15),3,2)
    assert len(out)==64
    return out


def burger():
    return grid([
        '................', '.....111111.....', '...1122322211...',
        '..123322223221..', '.12322232222221.', '.12223222223221.',
        '1222222222222221', '1111111111111111', '1333233333332231',
        '.11122111331111.', '1111122111111111', '1111111111111111',
        '.12333333333321.', '.12222222222221.', '..111111111111..',
        '................'
    ])


def soda():
    return grid([
        '......1111..11..', '...111333111131.', '..13333113331.1.',
        '...111111111....', '..13222222221...', '..13222223321...',
        '..13222333221...', '..13223332221...', '..13233333321...',
        '..13222333221...', '..13223332221...', '..13223222221...',
        '..12222222221...', '...111111111....', '...133333331....',
        '....1111111.....'
    ])


def feather():
    return grid([
        '...........1111.', '.........113331.', '.......11333321.',
        '......133332321.', '.....1333323221.', '.....133323221..',
        '....133323211...', '....1332331221..', '...1332322221...',
        '...132322221....', '...12322111.....', '..132111........',
        '.1321...........', '1311............', '11..............',
        '................'
    ])


def trash():
    return grid([
        '....11....11....', '....12111121....', '.....122221.....',
        '......1331......', '.....112211.....', '....12212221....',
        '...1222121221...', '..123221221221..', '.12322122211221.',
        '.12322122221221.', '1322212222221221', '1322212222221221',
        '1222112222222221', '.12212222222121.', '..111111111111..',
        '................'
    ])


def critter(kind, pose):
    """Two poses per woodland creature, including the gap puffer."""
    im = Image.new("L", (16, 16))
    d = ImageDraw.Draw(im)
    if kind == 'f':  # Pond frog. Folded haunches, then trailing toes.
        y = 2 if pose else 5
        for x in (2, 9):
            d.ellipse((x, y-2, x+4, y+3), 3, 1)
            d.line((x+2, y, x+2, y+1), 1)
        d.rounded_rectangle((1,y+2,14,y+8), 3, 2, 1)
        d.line([(4,y+4),(6,y+5),(9,y+5),(11,y+4)], 1)
        d.line((5,y+6,10,y+6),3)
        for x in (0,11):
            d.ellipse((x,y+6,x+4,y+9),2,1)
            dx = 3 if x == 0 else 1
            d.line((x+dx,y+9,x+dx,14),1,2)
            d.line((x,15,x+4,15),1)
    elif kind == 'v':  # Cave bat with a scalloped wing and two fangs.
        for x in (4,9):
            d.polygon([(x,2),(x+3,6),(x,9)],2,1)
        d.ellipse((4,5,11,14),2,1)
        for x in (6,9):
            d.line((x,7,x,9),3)
            d.point((x,11),3)
        tip = 1 if pose else 13
        for side in (0,1):
            wing = [(5,7),(0,tip),(0,10),(2,9),(3,12),(5,10)]
            d.polygon([(15-x if side else x,y) for x,y in wing],2,1)
    elif kind == 'k':  # Crayfish. Claws go up just before it skitters.
        d.rounded_rectangle((2,7,13,13),3,2,1)
        for x in (5,9):
            d.rectangle((x,4,x+2,9),3,1)
            d.point((x+1,6),1)
        for side in (0,1):
            claw = [(0,5),(1,3),(2,6),(4,4),(4,8),(2,10),(0,8)]
            d.polygon([(15-x if side else x,y+(0 if pose else 3)) for x,y in claw],2,1)
        for x in (3,6,10,13):
            d.line((x,13,x+(1 if pose else -1),15),1,2)
        d.line((6,11,9,11),1)
    elif kind == 'j':  # Puffer. Fins pull in at the top of the jump.
        for x in (0, 11):
            y = 4 if pose else 9
            d.ellipse((x,y,x+4,y+5),3,1)
        d.ellipse((2,1,13,14),2,1)
        d.ellipse((4,8,11,13),3)
        for x in (4,9):
            d.rectangle((x,4,x+2,7),3,1)
        d.ellipse((6,8,9,11),2,1)
        d.point((3,8),1)
        d.point((12,8),1)
    else:  # Thorn bulb opens into a soft flower between defensive cycles.
        if pose:
            for x in (2,7,12):
                d.polygon([(x-2,9),(x,0),(x+3,9)],3,1)
        else:
            for x,y in [(3,4),(7,2),(11,4)]:
                d.ellipse((x-2,y-2,x+2,y+2),3,1)
            d.ellipse((5,3,9,7),2,1)
        d.ellipse((1,6,14,15),2,1)
        for x in (5,9):
            d.rectangle((x,9,x+1,11),3)
        d.line((6,13,9,13),1)
    return im
