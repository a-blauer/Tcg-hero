"""0.98.0: where the outposts' village maps (data/villages/<key>.txt) are drawn. Each village is set out by hand here, piece by piece and
path by path, on a grid of tiles, and written out as the map the game reads (Outpost.load_village): one grid for the ground, one for what
stands on it and who lives there. The legend is Outpost.V_THINGS / V_GROUND (art_src/village_preview.py has the same).

Run from art_src:   python3 villages98.py [key ...]        then   python3 village_preview.py <key>   to look at one.
"""
import sys, os, math

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


class Map:
    def __init__(s, key, w, h, name, chief=None, legend=None):
        s.key, s.w, s.h, s.name, s.chief = key, w, h, name, chief
        s.g = [[' '] * w for _ in range(h)]; s.t = [[' '] * w for _ in range(h)]; s.legend = legend or {}

    # ---- ground
    def fill(s, ch, x0, y0, x1, y1):
        for y in range(max(0, y0), min(s.h, y1 + 1)):
            for x in range(max(0, x0), min(s.w, x1 + 1)): s.g[y][x] = ch

    def ell(s, ch, cx, cy, rx, ry, rough=0.0, seed=0):
        for y in range(s.h):
            for x in range(s.w):
                n = (math.sin(x * 1.7 + seed) + math.cos(y * 1.3 + seed * 2)) * rough
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0 + n: s.g[y][x] = ch

    def path(s, ch, pts, r=1.0):
        """A path along a line of points, r tiles either side of its middle."""
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = max(1, int(math.hypot(bx - ax, by - ay) * 3))
            for i in range(L + 1):
                t = i / L; px = ax + (bx - ax) * t; py = ay + (by - ay) * t
                for y in range(int(py - r - 1), int(py + r + 2)):
                    for x in range(int(px - r - 1), int(px + r + 2)):
                        if 0 <= x < s.w and 0 <= y < s.h and (x - px) ** 2 + (y - py) ** 2 <= r * r: s.g[y][x] = ch

    def rows(s, ch, rows):
        """Ground drawn by hand: rows of text from the top left, a space leaves the tile as it is."""
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != ' ': s.g[dy][dx] = ch if c == 'x' else c

    # ---- what stands
    def put(s, ch, *pts):
        for x, y in pts: s.t[y][x] = ch

    def line(s, ch, x0, y0, x1, y1, step):
        """A row of the same piece, every `step` tiles from one end to the other (a wall, a fence)."""
        n = max(abs(x1 - x0), abs(y1 - y0)) // step
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i * step // max(1, n * step); y = y0 + (y1 - y0) * i * step // max(1, n * step)
            s.t[y][x] = ch

    def write(s):
        out = ['# %s. Drawn by art_src/villages98.py: edit it there.' % s.name, 'name ' + s.name]
        if s.chief: out.append('chief ' + s.chief)
        for k, v in s.legend.items(): out.append('legend %s %s' % (k, v))
        out.append('ground'); out += ['|' + ''.join(r) + '|' for r in s.g]
        out.append('things'); out += ['|' + ''.join(r) + '|' for r in s.t]
        os.makedirs(os.path.join(ROOT, 'data', 'villages'), exist_ok=True)
        open(os.path.join(ROOT, 'data', 'villages', s.key + '.txt'), 'w').write('\n'.join(out) + '\n')
        print('wrote', s.key, s.w, 'x', s.h)


MAPS = {}


def village(fn):
    MAPS[fn.__name__] = fn
    return fn


# ============================================================================ GREENMEADOW: the Hedge Goblins

@village
def meadow_lookout():
    """The Goblin Lookout: the hedge goblins' chief town, in a hollow under a ridge of rock. A stockade on three sides with towers at its
    corners and either side of the gate; one street up from the gate to the chief's longhouse on its terrace, the clan's fire in the
    square half way; the trappers' huts and the soul bench to the west, the storehouse, the pen and the garden to the east, homes in
    the two south corners. Laid out clean: grass between the yards, each house with only what it needs beside it."""
    m = Map('meadow_lookout', 64, 48, 'The Goblin Lookout', chief='f2 Chief Nettlegrin')
    m.fill('.', 0, 0, 63, 47)
    # the ridge behind it: rock along the north, ragged at its foot, with trees on top
    m.rows('#', [
        '      xxxxxxx         xxxxxxxxxx               xxxxxxx          ',
        '   xxxxxxxxxxxxx   xxxxxxxxxxxxxxxxxx      xxxxxxxxxxxxxxxx     ',
        '  xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   ',
        ' xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx ',
        ' xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx ',
        '  xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  ',
        '   xxxxxxxx xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx xxxxxxxx   ',
        '     xxxx     xxxxxx  xxxxxxxxxxxxxxxxxxxxxx  xxxxx     xxxx     ',
        '                         xxxxxxxxxxxxxxxx                       ',
    ])
    m.fill('o', 24, 10, 38, 18)                                    # the chief's terrace
    # the streets: one up from the gate to the terrace, one across past the square, a lane to each yard
    m.path(':', [(31.5, 47), (31.5, 19)], 1.5)
    m.ell(':', 31.5, 26, 5.5, 3.2)                                  # the square round the fire
    m.path(':', [(9, 30), (20, 31), (31.5, 30), (43, 31), (54, 30)], 0.9)
    m.path(':', [(9, 19.5), (16, 20.5), (24, 19.5)], 0.8); m.path(':', [(39, 19.5), (47, 20.5), (55, 19.5)], 0.8)
    m.path(':', [(15, 19.5), (15, 30)], 0.7); m.path(':', [(48, 19.5), (48, 30)], 0.7)
    m.fill(',', 41, 23, 56, 26)                                     # the pen's trodden yard
    m.fill(',', 41, 33, 47, 36)                                     # the garden's beds
    m.fill(',', 7, 38, 56, 39)                                      # along the foot of the wall
    # ---- the stockade
    m.put('T', (5, 10), (57, 10), (5, 39), (57, 39), (28, 39), (34, 39))
    for y in range(13, 38, 3): m.put('V', (5, y), (58, y))
    for x in range(8, 27, 3): m.put('W', (x, 39))
    for x in range(38, 56, 3): m.put('W', (x, 39))
    m.put('G', (31, 39))
    # ---- the chief's terrace and longhouse
    m.put('L', (31, 15)); m.put('C', (36, 16)); m.put('B', (31, 18))
    m.put('U', (25, 13), (38, 13)); m.put('u', (26, 17), (37, 17))
    # ---- the square: the fire, the totem, the benches round it
    m.put('O', (31, 26)); m.put('I', (31, 23)); m.put('e', (27, 26), (35, 26))
    # ---- west: the trappers' two huts, the soul bench, the round houses
    m.put('H', (11, 17), (19, 17)); m.put('D', (15, 22)); m.put('t', (22, 18))
    m.put('J', (11, 26)); m.put('j', (8, 25), (14, 25), (9, 28), (13, 28)); m.put('X', (20, 26))
    m.put('R', (11, 36), (19, 36)); m.put('p', (15, 33))
    # ---- east: the storehouse, a hut, the pen with its cages, the garden
    m.put('S', (44, 17)); m.put('y', (48, 17)); m.put('H', (53, 17))
    m.put('P', (49, 25)); m.put('x', (43, 25), (55, 25))
    for x in range(41, 48): m.put('f', (x, 32)); m.put('f', (x, 37))
    for y in range(33, 37): m.put('F', (40, y)); m.put('F', (48, y))
    m.t[32][44] = ' '
    for x in (42, 44, 46):
        for y in (34, 36): m.put('m', (x, y))
    m.put('R', (52, 36)); m.put('w', (52, 32)); m.put('l', (37, 36))
    # ---- outside: trees on the ridge and round the wall, the way in
    m.put('A', (2, 0), (16, 0), (35, 0), (44, 0), (60, 0)); m.put('a', (19, 0), (40, 0), (57, 0))
    m.put('A', (1, 16), (62, 23), (1, 30), (62, 33), (1, 43), (62, 44)); m.put('a', (2, 37), (61, 40))
    m.put('^', (2, 11), (60, 12))
    m.put('i', (28, 42), (35, 42))
    m.put('a', (7, 21), (40, 23), (24, 34))                        # a few old trees left standing for shade
    # ---- who lives here
    m.put('s', (29, 37), (34, 37), (27, 18), (36, 18))
    m.put('g', (12, 21), (17, 28), (10, 32), (17, 33), (27, 29), (36, 29), (44, 21), (51, 21), (52, 28), (44, 29), (50, 34), (22, 22))
    m.put('M', (46, 26), (53, 27))
    m.put('E', (31, 47))
    return m


@village
def meadow_hedgerow():
    """Hedge Row: the goblin trappers' hamlet in the old hedges. Lines of hedge and oak cut the ground into small fields, the way the farms
    once did; every run through them is snared. A brook runs across the middle under two plank bridges. The head trapper's lodge stands in
    the middle field with the fire in front of it, the trappers' yards in the field to the west, the store and the pen to the east, and
    the homes south of the brook."""
    m = Map('meadow_hedgerow', 60, 46, 'Hedge Row', chief='f2 Snarejack', legend={'a': 'tree_oak1', 'A': 'tree_oak0'})
    m.fill('.', 0, 0, 59, 45)
    # the brook, and its banks of soft ground
    brook = [(4, 30), (8, 29), (12, 31), (19, 30), (26, 28), (33, 28), (40, 29), (47, 27), (54, 26)]
    m.path(',', brook, 2.0); m.ell(',', 4, 30, 4.2, 3.2, 0.1, 1); m.ell(',', 54, 26, 5.2, 3.4, 0.1, 2)
    m.path('~', brook, 1.3); m.ell('~', 4, 30, 3.2, 2.2, 0.1, 1); m.ell('~', 54, 26, 4.2, 2.5, 0.1, 2)      # a spring pond it rises from, a pool it runs out into
    # the ways through: in from the south over the bridge, up to the fire; a lane to each field
    m.path(':', [(30, 45), (30, 37), (30, 30), (30, 22)], 1.2)
    m.ell(':', 30, 20, 4.5, 2.4)
    m.fill('o', 25, 12, 35, 16)                                     # the lodge's yard, laid with flags
    m.path(':', [(26, 20), (19, 18), (11, 16)], 0.8); m.path(':', [(34, 20), (41, 18), (48, 15)], 0.8)
    m.path(':', [(30, 35), (21, 36), (13, 36)], 0.8); m.path(':', [(30, 35), (39, 36), (47, 36)], 0.8)
    m.fill(',', 46, 18, 54, 21)                                     # the pen's yard
    m.fill(',', 26, 38, 34, 41)                                     # the garden
    for x in range(28, 33): m.g[29][x] = '='; m.g[30][x] = '='; m.g[28][x] = '=' if m.g[28][x] == '~' else m.g[28][x]
    # ---- the hedges: oak and bush in lines, the old field bounds, with gaps where the ways go through
    def hedge(pts, gaps=(), seed=0):
        for i, (x, y) in enumerate(pts):
            if any(a <= (x if len(set(p[1] for p in pts)) == 1 else y) <= b for a, b in gaps): continue
            ch = 'A' if (i + seed) % 3 == 0 else ('a' if (i + seed) % 3 == 1 else 'z')
            if m.t[y][x] == ' ' and m.g[y][x] != '~': m.t[y][x] = ch
    hedge([(x, 2) for x in range(2, 59, 4)], seed=1)
    hedge([(1, y) for y in range(6, 44, 4)], gaps=[(13, 17)], seed=2); hedge([(58, y) for y in range(6, 44, 4)], gaps=[(11, 15)], seed=3)
    hedge([(20, y) for y in range(6, 25, 3)], gaps=[(15, 20)], seed=4); hedge([(40, y) for y in range(6, 25, 3)], gaps=[(14, 19)], seed=5)
    hedge([(x, 34) for x in range(4, 24, 3)], gaps=[(11, 15)], seed=6); hedge([(x, 34) for x in range(37, 58, 3)], gaps=[(44, 48)], seed=7)
    # ---- the head trapper's lodge and the fire
    m.put('L', (30, 12)); m.put('C', (35, 13)); m.put('B', (30, 15)); m.put('U', (24, 11), (36, 11)); m.put('u', (25, 15), (35, 15))
    m.put('O', (30, 20)); m.put('e', (26, 21), (34, 21)); m.put('I', (30, 17))
    # ---- the trappers' field, west: two huts with their racks, the soul bench, the cages
    m.put('H', (7, 10), (15, 10)); m.put('r', (4, 13)); m.put('D', (15, 13))
    m.put('J', (10, 21)); m.put('j', (7, 20), (13, 20), (8, 23), (12, 23)); m.put('x', (4, 25), (16, 24))
    # ---- the store and the pen, east
    m.put('S', (46, 10)); m.put('y', (51, 10)); m.put('H', (55, 10))
    m.put('P', (50, 21)); m.put('x', (44, 21), (56, 21))
    # ---- the homes, south of the brook
    m.put('R', (7, 39), (14, 40), (21, 39)); m.put('p', (10, 43)); m.put('l', (4, 43))
    m.put('H', (46, 40)); m.put('R', (39, 39), (54, 39)); m.put('w', (50, 43))
    for x in range(26, 35): m.put('f', (x, 37)); m.put('f', (x, 42))
    for y in range(38, 42): m.put('F', (25, y)); m.put('F', (35, y))
    m.t[42][30] = ' '; m.g[42][30] = ':'; m.t[37][30] = ' '
    for x in (27, 29, 31, 33):
        for y in (39, 41): m.put('m', (x, y))
    m.put('i', (28, 44), (32, 44))
    # ---- who lives here
    m.put('s', (28, 31), (32, 31), (28, 43), (32, 43))
    m.put('g', (9, 16), (13, 25), (6, 18), (45, 14), (52, 24), (46, 24), (10, 37), (18, 37), (42, 37), (51, 37), (26, 23), (34, 23))
    m.put('M', (48, 24), (5, 22))
    m.put('E', (30, 45))
    return m



@village
def meadow_orchard():
    """The Cider Orchard: a farm the goblins burned to drive its creatures out, and kept. The east half of the orchard is black stumps
    and charred trees; the west half still blossoms in its old rows. The farm's long barn is the chief's hall now, the cider press works
    for the goblins, barrels and apples everywhere, the souls jarred in the press yard. A pond with a jetty below, tents pitched between
    the trees, and the orchard's old fence round it, broken where they came through."""
    m = Map('meadow_orchard', 62, 44, 'The Cider Orchard', chief='f2 Old Grubbins', legend={'A': 'tree_blossom0', 'a': 'tree_oak1', '7': 'tree_charred0',
        'Q': 'cider_press', 'Y': 'apple_crates', '8': 'barrel_stack'})
    m.fill('.', 0, 0, 61, 43)
    m.ell(',', 46, 14, 12, 8, 0.1, 3)                               # the burned half: bare ash and earth
    m.fill('o', 24, 9, 36, 14)                                      # the barn's yard
    m.ell('~', 50, 35, 6, 3.6, 0.1, 6)                              # the pond
    for x in range(44, 51): m.g[35][x] = '='; m.g[36][x] = '='     # the jetty out into it
    m.path(':', [(31, 43), (31, 33), (30, 15)], 1.3)
    m.ell(':', 30, 25, 5, 2.6)                                      # the feast fire's ring
    m.path(':', [(25, 25), (18, 23)], 0.9); m.path(':', [(31, 33), (20, 35), (11, 35)], 0.8); m.path(':', [(31, 33), (40, 35), (44, 35)], 0.8)
    m.path(':', [(35, 15), (44, 17), (52, 16)], 0.7)
    m.ell(',', 18.5, 25, 5.2, 4.2, 0.08, 2)                          # the press yard
    # ---- the orchard's fence, all round, broken where they came through
    for x in range(2, 60):
        if x not in (29, 30, 31, 32, 33, 15, 16, 47, 48, 49) and (x * 7) % 11 != 3: m.put('f', (x, 42))
        if x not in (12, 13, 14, 41, 42, 43) and (x * 5) % 13 != 4: m.put('f', (x, 2))
    for y in range(3, 42):
        if y not in (20, 21, 22) and (y * 3) % 10 != 7: m.put('F', (1, y))
        if y not in (24, 25, 26) and (y * 7) % 9 != 5: m.put('F', (60, y))
    # ---- the west half: the old rows still in blossom, one tent pitched under them
    for y in (6, 11, 16):
        for x in range(5, 21, 5): m.put('A' if (x + y) % 3 else 'a', (x, y))
    m.put('N', (13, 9))
    # ---- the east half: burned, black trees and stumps in what were its rows
    for (x, y) in ((40, 7), (48, 7), (56, 7), (44, 12), (52, 12), (40, 17), (56, 17)): m.put('7', (x, y))
    for (x, y) in ((44, 7), (52, 7), (40, 12), (56, 12), (48, 12), (52, 17)): m.put('&', (x, y))
    m.put('T', (57, 26)); m.put('x', (45, 23), (49, 23))
    # ---- the farm: the long barn is the chief's hall, the war chest in its yard
    m.put('L', (30, 12)); m.put('C', (35, 13)); m.put('B', (30, 16)); m.put('U', (24, 10), (36, 10)); m.put('u', (25, 14), (35, 14))
    m.put('8', (21, 12)); m.put('w', (40, 14))
    # ---- the press yard: the press, its barrels and apples, the souls jarred beside it
    m.put('Q', (18, 22)); m.put('Y', (22, 23)); m.put('8', (15, 25))
    m.put('J', (19, 27)); m.put('j', (16, 27), (22, 27), (17, 29), (21, 29))
    # ---- the feast fire
    m.put('O', (30, 25)); m.put('e', (26, 25), (34, 25)); m.put('I', (30, 22))
    # ---- homes south: round houses by the pond and in the west corner, a hut, the hides
    m.put('R', (8, 36), (16, 37), (40, 32)); m.put('H', (23, 38)); m.put('p', (12, 32)); m.put('D', (5, 40)); m.put('l', (36, 39))
    m.put('i', (28, 43), (34, 43))
    # ---- who lives here
    m.put('s', (28, 40), (34, 40), (56, 28), (26, 15))
    m.put('g', (9, 13), (16, 7), (17, 24), (24, 30), (31, 28), (36, 27), (46, 20), (52, 10), (11, 39), (21, 34), (41, 36), (40, 10))
    m.put('M', (10, 21), (50, 20))
    m.put('E', (31, 43))
    return m


# ============================================================================ THORNWOOD: the Thorn Goblins

FOREST = {'A': 'tree_darkoak0', 'a': 'tree_darkoak1', 'z': 'bush_dark', 'Z': 'fern', 'v': 'glowshrooms', '7': 'tree_dead0', 'q': 'web_frame',
          '5': 'saw_pit', '6': 'lumber_stack', '9': 'log_sled', 'Y': 'cocoon_rack', 'Q': 'silk_spools', 'x': 'cage_spider', '8': 'cage_beast', '&': 'stump'}


@village
def forest_thornkeep():
    """Thornkeep: the Thorn Goblins' hold on a knoll in the old wood. A ring of rock stands round the top of the knoll with one way up,
    from the south, through the gate; a log hall and the chief's stockade inside, the bunk huts and the store, the tannery racks and the
    pen where they keep the lurkers they have caught; and the dark wood right up to the rock all round."""
    m = Map('forest_thornkeep', 62, 46, 'Thornkeep', chief='f2 Warlord Briarback', legend=dict(FOREST))      # outside the rock the wood is left as it grows
    m.ell('#', 31, 21, 27, 18.5, 0.04, 2)                           # the knoll's rock ring ...
    m.ell('.', 31, 21, 24.5, 16, 0.05, 3)                           # ... and its grassy top
    m.path(':', [(31, 45), (31, 38), (31, 30), (31, 20)], 1.2)       # the way up through the gap in the rock
    m.path(',', [(31, 45), (31, 36)], 2.2)
    m.fill('o', 24, 7, 38, 15)
    m.ell(':', 31, 25, 6, 3.4); m.path(':', [(25, 25), (15, 22), (10, 18)], 0.9); m.path(':', [(37, 25), (47, 22), (51, 17)], 0.9)
    m.path(':', [(26, 29), (18, 32)], 0.8); m.path(':', [(36, 29), (44, 32)], 0.8)
    # ---- the gate in the gap, and the towers on the rock either side
    m.put('G', (31, 39)); m.put('T', (28, 36), (34, 36), (8, 21), (54, 21), (36, 6))
    # ---- the hall on its flags, the war chest, the clan's banners and totems
    m.put('L', (31, 12)); m.put('C', (36, 13)); m.put('B', (31, 16)); m.put('n', (24, 8), (38, 8)); m.put('I', (27, 16), (35, 16)); m.put('u', (25, 14), (37, 14))
    m.put('O', (31, 25)); m.put('e', (27, 25), (35, 25)); m.put('U', (26, 22), (36, 22))
    # ---- west: bunk huts, the tannery, the soul bench
    m.put('H', (12, 13), (19, 12)); m.put('R', (11, 28)); m.put('r', (10, 16), (14, 17)); m.put('D', (19, 16)); m.put('K', (22, 14)); m.put('l', (9, 24))
    m.put('J', (15, 22)); m.put('j', (12, 21), (18, 21), (13, 24), (17, 25)); m.put('8', (14, 31)); m.put('p', (16, 28))
    m.put('R', (20, 34))
    # ---- east: the store, the pen of caught lurkers, the log stack, the cages
    m.put('S', (45, 11)); m.put('y', (50, 12)); m.put('P', (49, 19)); m.put('x', (44, 21), (54, 17)); m.put('6', (51, 25))
    m.put('H', (48, 31)); m.put('R', (41, 33)); m.put('p', (45, 33))
    # ---- the wood round the knoll
    for (x, y) in ((1, 2), (6, 1), (12, 0), (19, 1), (42, 0), (49, 1), (56, 2), (60, 6), (61, 13), (60, 22), (61, 30), (59, 37), (54, 42), (47, 44), (40, 43),
                   (22, 43), (15, 44), (8, 42), (2, 37), (0, 29), (1, 21), (0, 13), (3, 7), (25, 0), (37, 1)):
        m.put('A' if (x + y) % 3 else 'a', (x, y))
    for (x, y) in ((4, 4), (58, 9), (57, 40), (5, 40), (35, 44), (27, 44), (20, 2), (44, 3)): m.put('z', (x, y))
    for (x, y) in ((3, 16), (59, 26), (10, 43), (52, 44), (28, 1), (34, 2)): m.put('v', (x, y))
    m.put('i', (29, 41), (33, 41))
    # ---- what makes it lived in: tents for those without a hut, the drill yard, wood, and what is left lying about
    m.put('N', (38, 31), (25, 33))
    # ---- who lives here
    m.put('s', (30, 36), (32, 36), (8, 23), (54, 23), (34, 7))
    m.put('g', (12, 18), (17, 26), (13, 30), (22, 32), (27, 28), (35, 28), (45, 15), (52, 22), (47, 29), (43, 35), (21, 19), (41, 23))
    m.put('M', (49, 23), (39, 20))
    m.put('E', (31, 45))
    return m


@village
def forest_logging():
    """The Loggers' Camp: a wide clear-cut in the wood, the stumps left in rows where the old trees were felled. Saw benches and stacks of
    planks along the haul road, sleds of logs waiting, the foreman's lodge on the rise to the north, the bunk huts round the cook fire,
    and a brook down the east side the logs are floated on."""
    m = Map('forest_logging', 64, 44, "The Loggers' Camp", chief='f2 Foreman Gnashtooth', legend=dict(FOREST))
    m.fill('.', 0, 0, 63, 43)
    m.ell(',', 32, 22, 29, 19, 0.06, 5)                             # the clear-cut, its ground torn up
    m.ell('.', 12, 33, 6, 4, 0.1, 1); m.ell('.', 50, 9, 5, 3, 0.1, 2)
    brook = [(56, 0), (55, 8), (57, 16), (55, 24), (56, 32), (54, 43)]
    m.path(',', brook, 2.6); m.path('~', brook, 1.2)
    m.path(':', [(31, 43), (31, 30), (30, 18), (31, 11)], 1.4)       # the haul road
    m.path(':', [(30, 22), (44, 24), (53, 25)], 1.1); m.path(':', [(30, 26), (18, 27), (9, 24)], 0.9)
    for y in (24, 25, 26): 
        for x in (54, 55, 56, 57): m.g[y][x] = '='
    m.fill('o', 24, 6, 38, 12)
    # ---- the foreman's lodge on the rise
    m.put('L', (31, 9)); m.put('C', (36, 10)); m.put('B', (31, 13)); m.put('n', (24, 6), (38, 6)); m.put('u', (25, 11), (37, 11)); m.put('I', (27, 13), (35, 13))
    # ---- along the haul road: saw benches, planks, sleds of logs
    m.put('5', (25, 18), (37, 17), (24, 32)); m.put('6', (20, 20), (41, 20), (38, 33)); m.put('9', (27, 22), (35, 23), (34, 36)); m.put('l', (20, 15), (42, 14), (45, 29), (17, 35))
    m.put('K', (23, 24), (39, 26)); m.put('c', (36, 29), (37, 30)); m.put('h', (26, 36))
    # ---- the bunk huts round the cook fire, west
    m.put('H', (8, 17), (15, 15)); m.put('R', (6, 26), (12, 30)); m.put('O', (12, 23)); m.put('e', (9, 22), (15, 22), (12, 26)); m.put('p', (18, 24)); m.put('D', (4, 21))
    m.put('b', (3, 17), (19, 17)); m.put('J', (17, 31)); m.put('j', (14, 33), (20, 33), (15, 35), (19, 35)); m.put('8', (5, 33), (8, 35)); m.put('r', (3, 29))
    # ---- east, by the brook: the store, the pen, the log landing
    m.put('S', (47, 13)); m.put('y', (51, 14)); m.put('P', (47, 36)); m.put('x', (51, 34), (52, 38)); m.put('6', (50, 21)); m.put('9', (51, 29)); m.put('l', (53, 18))
    m.put('H', (44, 9)); m.put('R', (49, 6)); m.put('p', (44, 18)); m.put('d', (42, 37))
    # ---- the wood round it
    for (x, y) in ((1, 1), (8, 0), (15, 1), (47, 0), (61, 2), (63, 10), (62, 20), (61, 30), (62, 40), (2, 40), (8, 43), (16, 42), (46, 43), (0, 9), (1, 18),
                   (0, 27), (1, 34), (60, 36), (22, 0), (40, 0), (24, 43), (38, 43)):
        m.put('A' if (x + y) % 3 else 'a', (x, y))
    for (x, y) in ((5, 3), (59, 4), (4, 38), (58, 42), (19, 41), (43, 41)): m.put('z', (x, y))
    # ---- the stumps, in the rows they were felled
    for y in range(4, 42, 4):
        for x in range(4, 52, 5):
            xx = x + (y // 4) % 2 * 2
            if abs(xx - 31) < 4 or m.g[y][xx] in ':~' or any(m.t[yy][xx2] != ' ' for yy in range(max(0, y - 2), min(m.h, y + 3)) for xx2 in range(max(0, xx - 2), min(m.w, xx + 3))): continue
            if (xx * 3 + y) % 7 in (0, 3): continue
            m.put('&', (xx, y))
    m.put('i', (29, 41), (33, 41))
    # ---- who lives here
    m.put('s', (29, 39), (33, 39), (53, 23), (27, 6))
    m.put('g', (10, 19), (16, 19), (8, 29), (17, 28), (26, 20), (36, 20), (28, 30), (40, 30), (46, 16), (49, 26), (46, 32), (22, 36), (35, 15))
    m.put('M', (47, 39), (11, 36))
    m.put('E', (31, 43))
    return m


@village
def forest_webwood():
    """The Webwood: where the goblins farm the wood's lurkers for silk, in a clearing they burned out of the trees. Web frames in long rows
    like a vineyard, the lurkers kept in cages and a great pen, racks of cocoons curing, the spinning hall where the silk is wound, and
    the dead trees round the edge hung with old web. The living wood stands back from it all round."""
    m = Map('forest_webwood', 60, 44, 'The Webwood', chief='f2 Silkmother Vesk', legend=dict(FOREST))
    m.fill('.', 0, 0, 59, 43)
    m.ell(',', 30, 22, 26, 18, 0.06, 7)                             # burned out of the wood: bare, ashy ground
    m.ell('.', 30, 22, 24, 16, 0.08, 8)
    m.fill(',', 8, 24, 26, 36)                                      # the web rows' ground
    m.path(':', [(30, 43), (30, 32), (30, 16)], 1.2); m.ell(':', 30, 19, 5, 2.6)
    m.path(':', [(25, 19), (14, 16), (8, 13)], 0.9); m.path(':', [(35, 19), (45, 17), (50, 14)], 0.9); m.path(':', [(30, 30), (40, 33), (48, 33)], 0.9)
    for x in range(10, 26, 3): m.path(':', [(x, 25), (x, 36)], 0.45)
    m.fill('o', 24, 5, 36, 11)
    # ---- the spinning hall, its yard, the war chest
    m.put('L', (30, 9)); m.put('C', (35, 10)); m.put('B', (30, 13)); m.put('Y', (23, 9), (37, 9)); m.put('Q', (25, 12), (35, 12)); m.put('u', (24, 7), (36, 7))
    m.put('O', (30, 19)); m.put('e', (26, 19), (34, 19), (30, 22)); m.put('I', (30, 16))
    # ---- the web rows, south-west
    for x in range(9, 26, 3):
        for y in (27, 31, 35): m.put('q', (x, y))
    # ---- the lurkers: cages and the great pen, east
    m.put('P', (46, 28)); m.put('x', (41, 24), (44, 23), (52, 24), (52, 31), (42, 36), (45, 37)); m.put('Y', (49, 34)); m.put('Q', (40, 30))
    # ---- homes, west and east
    m.put('H', (9, 12), (16, 9)); m.put('R', (5, 19)); m.put('p', (13, 19)); m.put('b', (4, 14), (20, 12)); m.put('D', (18, 15))
    m.put('H', (48, 13)); m.put('R', (54, 18), (43, 11)); m.put('S', (52, 8)); m.put('p', (47, 19)); m.put('k', (53, 12))
    m.put('J', (35, 25)); m.put('j', (32, 24), (38, 24), (33, 27), (37, 27)); m.put('Y', (40, 20))
    # ---- the dead trees round the clearing's edge, hung with old web, and the living wood behind them
    for (x, y) in ((6, 6), (13, 3), (48, 3), (55, 6), (57, 14), (57, 26), (55, 34), (49, 40), (12, 40), (5, 34), (3, 25), (3, 12)):
        m.put('7', (x, y))
    for (x, y) in ((8, 4), (52, 5), (56, 22), (4, 30), (51, 38), (9, 38)): m.put('q', (x, y))
    for (x, y) in ((0, 0), (5, 1), (19, 0), (26, 1), (36, 0), (42, 1), (58, 1), (59, 10), (59, 19), (58, 30), (59, 39), (55, 43), (43, 43), (18, 43), (5, 43),
                   (0, 39), (1, 30), (0, 20), (0, 8)):
        m.put('A' if (x + y) % 3 else 'a', (x, y))
    for (x, y) in ((2, 3), (57, 3), (2, 42), (57, 42), (26, 43), (34, 43)): m.put('z', (x, y))
    m.put('i', (28, 41), (32, 41)); m.put('v', (7, 22), (53, 27), (21, 5), (40, 39))
    m.put('N', (38, 39)); m.put('Q', (27, 31))
    # ---- who lives here
    m.put('s', (28, 39), (32, 39), (24, 12), (36, 13))
    m.put('g', (10, 15), (15, 18), (7, 22), (12, 29), (20, 33), (27, 24), (37, 22), (45, 16), (52, 21), (49, 32), (40, 34), (16, 37))
    m.put('M', (46, 31), (44, 26), (15, 26))
    m.put('E', (30, 43))
    return m


if __name__ == '__main__':
    for k in (sys.argv[1:] or MAPS.keys()): MAPS[k]().write()
