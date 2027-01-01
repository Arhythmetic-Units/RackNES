"""Original Trash Dash arrangements. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from dataclasses import dataclass
from functools import lru_cache

import score


@dataclass(frozen=True)
class Tune:
    name: str
    speed: int  # NTSC frames per sixteenth
    key: int    # tonic, MIDI
    mode: str
    groove: str
    chords: str
    melody: str
    duty: int = 0xb0


# Each word is a bar. Numbers are scale degrees, 8 is the upper tonic,
# 0 the leading tone below the tonic. A dash sustains, a dot leaves space.
# The final two bars give the second pass a different cadence.
COURSES = [
    0,
    Tune('Geode Radio', 8, 62, 'dorian', 'drip', '14161542',
         '1-.5 ..63 2--. .1.. | ..46 -..5 ..2- .3.. | 1-.5 ..68 --.6 .5.. | 4--. ..3. 2--- .... | 8-.6 .5.. 3-.2 ..1. | .4.. 2--- ..0. ....', 0x70),
    Tune('Royal Jelly', 8, 60, 'major', 'strut', '16451425',
         '3-5. .6-. 5..3 2-.. | .1.3 6--. ..5. 3-.. | 4--. 6.8- ..6. 5.4. | 2-.. 5-.. 0.2- .... | 6-4. .2.. 4--. .3.. | 2-.5 --.. .7.. 8-..'),
    2,
    Tune('Glass Tides', 10, 60, 'lydian', 'tide', '13561251',
         '..5- ---6 8--- ...7 | 5--- ..3- ---2 .... | .2-- -4-- .5-- --.. | 3--- --.. ...2 1--. | 7--- ..6- .5-- -2.. | 3--- --.. 1--- ....'),
    Tune('Mirror Court', 9, 62, 'minor', 'glass', '16435741',
         '5--. 8.7. 5--- ..3. | 4-.. .3-- 1... 0-.. | 4--- ..6. 8-7. .6.. | 5--. 3--. .2.. .... | 6-.. 8--. .6.4 --.. | 3--- ..2- 1--- ....', 0x70),
    3,
    Tune('Smelter Shift', 7, 57, 'dorian', 'forge', '11471345',
         '1..1 .5-. ..3. 2-.. | ...3 1-.0 .1.. 5... | 4-.6 ..5. 4..1 .2-. | 0--- ..4. 2..0 .... | .4.5 6-.4 ..1. 4-.. | 5.2. ..0- .2.. 5...'),
    Tune('Black Iron', 7, 60, 'minor', 'march', '16541675',
         '1-.. 5..1 .8-- .7.. | 6--. .4.. 3..1 .4.. | 5.5. ..2. 0--- ..2. | .4-- .3.1 6-.. .... | 7--- 4..2 .4.. 7-.. | 5..2 .0.. 2--- .5..')
]

# Secondary themes come in on a bar line beyond the flag. The three
# outdoor courses keep their uninterrupted original arrangements.
RETURNS = [
    None,
    Tune('Prism Lift', 8, 62, 'dorian', 'drip', '34571421',
         '.3-5 7--. ..5. 3... | 4..6 .8-- --.. 5-.. | 2-5. .7.. 9-.. .7.. | 4--- .2-. ..0- .... | ..2- .4-6 9--. 8... | 5-3. ..2. 1--- ....', 0x70),
    Tune('Waxwork Waltz', 8, 60, 'major', 'strut', '45364151',
         '6..8 -6.. 4..3 .4.. | 5-.2 ..7- .5.. 2-.. | .3-5 ..7. 9--. .7.. | 8--. .6.3 --.. .... | 7-5. 2-.. .5.. 7-.. | 8--- ..5. 3.1- ....'),
    None,
    Tune('Sunken Lanterns', 10, 60, 'lydian', 'tide', '26152351',
         '6--- -.4. ..2- ---3 | 1--- ..3- ---6 .... | 8--- .7-- .5-- ..3. | 2--- --.. .4-- -5.. | ..7- ---9 7--- .5.. | 8--- --.. 5--- ....', 0x70),
    Tune('Polar Steps', 9, 62, 'minor', 'glass', '34671451',
         '.3-- .5.. 7--- .5.. | .6-- 4.3. 1--- .... | 1-.. 4-.6 --.. 8-.. | 7--. .4-- .2.. .... | 5--- 2.3. 5--. ..0. | 1--- .5-. 3--. ....'),
    None,
    Tune('Copper Wire', 7, 57, 'dorian', 'forge', '47134751',
         '6-.4 ..1. 4..6 .5.. | 2..0 .2.4 --.. .0.. | 1.3. ..5- .8.7 ..5. | 3--. .7.. 5--- .... | 2-.. 5.7- ...5 2... | 1..5 .3.. 1--- ....'),
    Tune('Furnace Crown', 7, 60, 'minor', 'march', '47654125',
         '4.1. .4.6 8-.. ..6. | 7-.4 ..2. 4-.. 0... | .6-- .4-3 ..1. .3.. | 2--- 0.2. ..5. .... | 6-.. 4..2 .4-- ..2. | 0.2. 5--- ..2. .0..', 0x70)
]

# Three displaced course themes survive in their respective dens.
DENS = [
    Tune('Dandelion Jar', 9, 60, 'major', 'skip', '14651421',
         '...3 5-.. 3..1 2... | 4-6. ..4. .1-- .... | 6..3 1-.. .3.. 6-.. | .5-2 .... 0.2. ....'),
    1,
    Tune('Beeswax Keys', 8, 62, 'mix', 'skip', '14516451',
         '1.3. ..5. 8-.. .3.. | ..4- 6.8. ..6- .... | 5..7 .5.. 2.5. ..2. | 3--- .... 1-.. ....', 0x70),
    Tune('Owl Post', 10, 60, 'minor', 'glass', '31674151',
         '7--- ...5 3--- .... | .1-- .3-- 5..3 .... | ..4- 6--- .4.. 1... | 2--. .... 0--- ....'),
    4,
    Tune('Snow Globe', 9, 64, 'major', 'tide', '15641451',
         '8-.. ..5- ..3- --.. | 2--. .5.. .7-- .... | 6-.. .3.. 1--- .3.. | 4--- ...6 8--- ....', 0x70),
    Tune('Cap Parade', 8, 58, 'mix', 'skip', '17451471',
         '5..3 .1.. ..5- 8... | 7.4. ..2- .4.. .... | 6-.. .4.1 .4.. .6.. | .5.. 2-.. 5-.. ....'),
    5,
    Tune('Coal Candy', 8, 60, 'dorian', 'drip', '31547321',
         '..3. .7-- ..5. 3... | 1--. 5..3 .1.. .... | 2.5. ..7. .9-- ..5. | 6--. .4.. 1--- ....')
]

GUARDIANS = [
    Tune('Horn Check', 7, 60, 'mix', 'strut', '11741475',
         '1..3 .5.. 1..3 .6.. | 5--- .3.. .1.0 .... | 4.2. ..0. 4..7 -... | 6--. 4.1. ..4. ....'),
    Tune('Night Hunter', 8, 62, 'minor', 'glass', '16543175',
         '5-8. ...7 5-.. ..3. | 4--. 1..4 .6-- .... | 2..5 7-.. .5.2 ..0. | 1--. ..6. 4--- ....', 0x70),
    Tune('Tusks', 7, 57, 'minor', 'march', '11761145',
         '1.1. .3.. 5-1. ..0. | 1..8 -5.. .3.. 1... | 0.2. .4.. 7-4. ..2. | 6--. 3.1. 4-.. ....')
]
FINALS = [
    Tune('Skid Marks', 6, 60, 'mix', 'forge', '47154175',
         '4..6 .8.6 ..4. .1.. | 7.4. .2.0 2... .4.. | 5-.8 .5.3 ..1. 3... | .2.5 7-.. 5.2. ....'),
    Tune('Whiteout', 7, 62, 'minor', 'march', '34751345',
         '7..5 3..7 .5-3 ..2. | 4.6. .8.6 ..4. .3.. | 2-.. 4..7 .9.7 ..4. | 5-2. ..0. 2--- ....', 0x70),
    Tune('Last Stampede', 6, 57, 'minor', 'forge', '61457145',
         '6.4. .1.. 6.4. .1.3 | 5..3 .1.0 .1.. 5... | 4.4. ..6. 8-.6 .4.. | 5.2. .0.. 2-.. 5.5.')
]
RUSH = [
    Tune('Bag of Tricks', 7, 62, 'major', 'skip', '14516451',
         '1.3. 5.8- .5.3 ..1. | 4..6 8.6. .4.1 .4.. | 2.5. .7.9 ..7. 5.2. | 3..5 8-.. 5.3. 1...'),
    Tune('Aurora Spin', 7, 60, 'lydian', 'glass', '25162351',
         '2.4. 6..9 .6.4 ..2. | 7..5 .2.4 5-.. .7.. | 8.5. 3..5 .8.. 5.3. | 6..3 1.3. ..6- ....', 0x70),
    Tune('Dumpster Disco', 6, 58, 'dorian', 'strut', '14751431',
         '5..8 .3.5 1.3. .5.. | 6.4. .1.4 ..6. .8.. | 7.4. 2.0. .4.. 7.4. | 5..2 .5.7 9-.. .5..')
]
TITLE = Tune('Midnight Delivery', 8, 60, 'major', 'skip', '16451345',
             '3..5 .8-- .6.. 5... | .3.1 --.. 6..5 .3.. | 4..6 8--- ..6. .4.3 | 2--. .7.5 --.. .... | 6--. .8.. 4..6 ..8. | .7.5 2--- ..0. ....')
WIN = Tune('Home Before Dawn', 9, 62, 'major', 'strut', '15463145',
           '8--- ..5. 3-.. .5.. | 7--. .5-- 2--- .... | 4.6. .8-- --.. 9.8. | 6--- 3--. .1.. .... | 4--. ..6. 8--- ...6 | 5--. .2-- .7-- ....')
LOSS = Tune('Lights Out', 10, 60, 'minor', 'tide', '64151111',
            '6--- .4-- ..3- --.. | 4--- ..3. 1--- .... | 3--- ..2- --.. 0... | 1--- ---1 ---- ....')

# A short, resolved tag for each of the nine course-clear countdowns.
TAGS = [
    '1.35 .8-- .5.. 8--.', '5..3 2.1- .5.8 ---.', '3.5. 6.8- .9.8 ---.',
    '8-5. 3..2 1--- ....', '5--. 7.9. 8--- -...', '1.3. 5-8. .5.8 ---.',
    '1.5. 3.6. 5..8 --..', '5.3. 1--. 0.1- --..', '1.35 8..9 8-5. 8---'
]

SCALES = {
    'major': (0,2,4,5,7,9,11), 'minor': (0,2,3,5,7,8,10),
    'lydian': (0,2,4,6,7,9,11), 'dorian': (0,2,3,5,7,9,10),
    'mix': (0,2,4,5,7,9,10)
}

# Triangle, answering pulse, kick, snare, closed hat. Relative chord
# degrees make the accompaniment follow the quality of each scale chord.
GROOVES = {
    'drip':  ('1--. ..5. .8-. ..5.', '.... 3..5 ...9 .3..', (0,9), (12,), (3,7,14)),
    'strut': ('1--. .5-. 8--. 5..3', '..3. ..5. ..3. .5..', (0,6,10), (4,12), (2,8,14)),
    'tide':  ('1--- --.. 5--- --..', '..3. .5.. ..9. ..5.', (0,), (), (6,14)),
    'glass': ('1--- ..5. 8--. ..5.', '...5 ..9. .3.. 5..9', (0,10), (12,), (2,6)),
    'forge': ('1-.8 ..5. 1-.1 .5..', '..5. .3.. ..5. ..3.', (0,3,8,11), (4,12), (2,6,10,14)),
    'march': ('1--. 1.5. 8--. 5.1.', '...3 ..5. .3.. .5.3', (0,4,8,10), (6,12), (2,14,15)),
    'skip':  ('1-.5 ..8- .5.. 3-5.', '...3 .5.. ..9. ..5.', (0,7,12), (4,), (2,10,14)),
    'tag':   ('1--. 5--- 8--- --..', '..3. ..5. ..3. ....', (0,8), (), ())
}


def voice(line):
    steps = []
    for symbol in line.replace(' ', ''):
        if symbol == '-':
            degree, age = steps[-1]
            assert degree is not None and age < 6
            steps.append((degree, age+1))
        elif symbol == '.':
            steps.append((None, 7))
        else:
            steps.append((int(symbol), 0))
    assert len(steps) == 16, line
    return steps


@lru_cache(None)
def render(tune):
    if isinstance(tune, int):
        return score.song(tune)

    def note(degree):
        octave, index = divmod(degree-1, 7)
        return tune.key + 12*octave + SCALES[tune.mode][index]

    line, reply, kicks, snares, hats = GROOVES[tune.groove]
    bass, answers = voice(line), voice(reply)
    melody = [voice(bar) for bar in tune.melody.split('|')]
    if len(melody) == 1:
        melody += [voice('.'*16)]*7
    elif len(melody) == 4:
        melody *= 2
    else:
        assert len(melody) == 6
        melody[4:4] = melody[:2]
    rows = []
    for bar, chord in enumerate(tune.chords):
        root = int(chord)
        for s, (degree, age) in enumerate(melody[bar]):
            low = bass[s][0]
            answer = answers[s][0]
            a = score.timer(note(degree if degree is not None else 1))
            b = score.timer(note(root+(answer or 1)-1)-12)
            c = score.timer(note(root+(low or 1)-1)-24, 32)
            assert all(8 <= n < 2048 for n in (a,b,c))
            noise = 9 if s in snares else 3 if s in hats else 0
            if bar and tune.groove == 'tag':
                low = answer = None
            rows.append((a&255, (a>>8) | age<<4, b&255, (b>>8) | (128 if answer else 0),
                         c&255, (c>>8) | (128 if low is None else 0), noise,
                         int(s in kicks and (not bar or tune.groove != 'tag'))))
    return bytes(v for column in zip(*rows) for v in column)


# Eight cues share a biome bank. The title or victory cue lives in the map.
PAGES = (0xa8,0xac,0xb0,0xb4,0xb8,0xbc,0xa0,0xa4,0x94)


def playlist(level):
    world, course = divmod(level, 3)
    # Keep the nine jukebox slots tied to their original courses.
    location = ("1-1","1-2","1-4","2-1","2-2","2-4","8-1","8-2","8-4")[level]
    tag = Tune(f'Clear {location}', 6, (60,62,60,57,60,62,62,57,60)[level],
               ('major','dorian','major','minor','lydian','minor','major','dorian','major')[level],
               'tag', '11111111', TAGS[level])
    return (COURSES[level], RETURNS[level], DENS[level],
            GUARDIANS[world] if course == 2 else None,
            FINALS[world] if course == 2 else None, RUSH[world], tag, LOSS,
            TITLE if level == 0 else WIN if level == 8 else None)


def install(level, data):
    assert len(data) == 16384
    for slot, tune in enumerate(playlist(level)):
        if tune is None:
            continue
        offset = (PAGES[slot]-128)*256
        music = render(tune)
        assert len(music) == 1024 and not any(data[offset:offset+1024])
        data[offset:offset+1024] = music
        if isinstance(tune, int):
            speed, duty = (9,8,10,8,9,7)[tune], 0xb0
        else:
            speed, duty = tune.speed, tune.duty
        assert 6 <= speed <= 10
        data[0xb00+slot] = speed
        data[0xb10+slot] = duty
    return data


def album():
    """One entry per score, grouped by course with the endings last."""
    archive = ('Clover Run', 'Hidden Timber', 'Moon Pines', 'Spore Leap',
               'Ice Shelf', 'Last Light')
    seen = set()
    for level in range(9):
        tracks = playlist(level)
        order = [0,1,2,5,3,4,6]
        if level == 0:
            order.insert(0,8)
        if level == 8:
            order.extend((7,8))
        for slot in order:
            tune = tracks[slot]
            if tune is None or tune in seen:
                continue
            seen.add(tune)
            name = archive[tune] if isinstance(tune,int) else tune.name
            yield level, slot, name, tune
