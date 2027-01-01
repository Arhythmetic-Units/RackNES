"""Street manifests and map connections. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from pathlib import Path
from dataclasses import dataclass

ROOT = Path(__file__).resolve().parent
# Space separates gates. A slash offers alternate approaches.
ROUTES = ['1 2/3 F1 S','1 2/3 F1 4/5 S','1 2/3 F1 4 5/6 F2 7/9 S',
          '1 2/3 F1 5/4 F2 S','1 2/3 F1 Lift 4/5 F2 8/9 S',
          '1 2/3 F1 4/5 F2 6/7 F3 8/10 S','1 2/3 F1 4/5 6 F2 9/8 S',
          'T1 Barge Jet 1/2 F1 T2 Final']
EXTRA = ['4 5 6','Spill Heap','8','6','6 7','9','7','H1 H2 H3']
FAMILIES = {int(k,16):line[0] for line in (ROOT/'families.txt').read_text().splitlines()
            for k in line.split()[1:]}


@dataclass
class Street:
    world: int
    id: str
    name: str
    keys: list
    song: int = 0
    dock: int = 0
    goal: int = 0
    requires: tuple = ()
    x: int = 0
    y: int = 0

    @property
    def boss(self):
        return next((k for k in self.keys if FAMILIES[k]=='B'),0)

    @property
    def water(self):
        return (self.world,self.id) in [(2,'1'),(2,'5'),(2,'F2'),(5,'9'),(6,'4')]

    @property
    def ship(self):
        return self.id in ('S','Final','Jet','T1','T2','Barge')

    @property
    def theme(self):
        return 3 if self.ship else 2 if self.id.startswith('F') else int(self.water)


def campaign():
    streets, worlds = [], []
    for line in (ROOT/'streets.txt').read_text().splitlines():
        if not line:
            continue
        if '|' not in line:
            worlds.append(line[3:].upper())
            continue
        title, codes = line.split(' | ')
        ident, name = title.split(' ',1)
        keys = []
        for token in codes.split():
            key, _, count = token.partition('x')
            keys += [int(key,16)]*int(count or 1)
        streets.append(Street(len(worlds)-1,ident,name,keys))
    assert len(streets)==99
    assert [sum(FAMILIES[k]==family for s in streets for k in s.keys)
            for family in 'PRMHTB']==[449,243,396,271,125,26]
    for w,path in enumerate(ROUTES):
        nodes = {s.id:i for i,s in enumerate(streets) if s.world==w}
        def node(ident):
            return streets[nodes[ident]]
        prev = ()
        gates = path.split()
        for j,gate in enumerate(gates):
            opts = gate.split('/')
            for n,key in enumerate(opts):
                s = node(key)
                s.x = 20+8*round(26*j/(len(gates)-1))
                s.y = 92 + (2*n-len(opts)+1)*16
                s.requires = prev
            prev = tuple(nodes[k] for k in opts)
        node(gates[-1]).goal = 1
        for d,k in enumerate(next(g for g in reversed(gates) if '/' in g).split('/')):
            node(k).dock = d+1
        options = EXTRA[w].split()
        for j,k in enumerate(options):
            s = node(k)
            s.requires = (240+w,) if not j else (nodes[options[j-1]],)
        node(options[0] if w==0 else options[-1]).goal = 2
        side = options+[k for k in nodes if k not in options and k not in path.replace('/',' ').split()]
        for j,k in enumerate(side):
            s = node(k)
            s.x,s.y = 20+j*40,148
            if k=='Bonus':
                s.requires = (250,)
            if k=='Cut':
                s.requires = (251,)
            if k in ('G1','G2'):
                s.requires = (nodes['3' if k=='G1' else '8'],)
            if k=='Patrol':
                s.requires = (nodes[gates[0]],)
        for k,i in nodes.items():
            s = streets[i]
            s.song = (72 if s.ship else 96 if s.boss else 88)+w
            assert s.x and s.y and len(s.name)<=20
    return streets, worlds
