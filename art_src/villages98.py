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
    corners and either side of the gate; the chief's longhouse up on a cobbled terrace against the rock, the clan's fire and totem in the
    square below it; the trappers' yards to the west, where the souls are jarred; homes, gardens, the storehouse and the pen to the east."""
    m = Map('meadow_lookout', 64, 48, 'The Goblin Lookout', chief='f2 Chief Nettlegrin')
    m.fill('.', 0, 0, 63, 47)
    # the ridge behind it: rock along the north, ragged at its foot, with trees on top and boulders fallen from it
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
    for x in range(64): m.g[0][x] = '.' if m.g[0][x] == ' ' else m.g[0][x]
    # inside the stockade: trodden ground round the huts, grass where nobody walks
    m.ell(',', 15, 18, 8.5, 4, 0.12, 1)                              # the trappers' yards, trodden bare
    m.ell(',', 15, 28, 6.5, 3.2, 0.12, 2)                               # round the soul bench and the cages
    m.ell(',', 15, 35, 9, 2.6, 0.1, 4)                              # the homes in the south-west corner
    m.ell(',', 49, 17, 6.5, 3.2, 0.12, 5)                               # the storehouse yard
    m.ell(',', 50, 24, 4.5, 2.4, 0.1, 6)                                # the pen
    m.ell(',', 48, 35, 9, 2.6, 0.1, 7)                              # the homes in the south-east corner
    m.ell(',', 31, 37, 7, 2, 0.1, 8)                                # inside the gate
    m.fill('o', 24, 10, 38, 19)                                  # the chief's terrace
    m.rows(' ', [])
    m.path(':', [(31.5, 47), (31.5, 40), (31.5, 32)], 1.6)          # in at the gate, up to the square
    m.path(':', [(31.5, 22), (31.5, 19.5)], 1.6)                    # the steps up to the terrace
    m.ell(':', 31.5, 27, 6, 3.8)                                    # the square round the fire
    m.ell(',', 31.5, 27, 3, 1.8)
    m.path(':', [(25, 27), (18, 24), (12, 22)], 1.0)                # to the trappers' yards
    m.path(':', [(38, 27), (45, 24), (50, 20)], 1.0)                # to the storehouse and the pen
    m.path(':', [(26, 30), (20, 33), (15, 35)], 0.8); m.path(':', [(37, 30), (44, 33), (50, 35)], 0.8)
    m.fill(',', 41, 27, 47, 32)                                     # the garden's beds
    m.fill(',', 7, 38, 56, 39)
    # ---- the stockade
    m.put('T', (5, 10), (57, 10), (5, 39), (57, 39), (28, 39), (34, 39))
    for y in range(13, 38, 3): m.put('V', (5, y), (58, y))
    for x in range(8, 27, 3): m.put('W', (x, 39))
    for x in range(38, 56, 3): m.put('W', (x, 39))
    m.put('G', (31, 39))
    # ---- the chief's terrace and longhouse
    m.put('L', (31, 16))
    m.put('U', (25, 14), (38, 14)); m.put('u', (26, 18), (37, 18)); m.put('I', (28, 21), (35, 21))
    m.put('C', (36, 17)); m.put('B', (31, 19))
    m.put('n', (24, 11), (38, 11)); m.put('k', (27, 12)); m.put('b', (36, 12), (37, 13))
    # ---- the square
    m.put('O', (31, 27)); m.put('I', (31, 24)); m.put('e', (27, 27), (35, 27), (31, 30))
    m.put('U', (24, 25), (39, 25)); m.put('d', (25, 30))
    # ---- the trappers' yards, west: two huts, each with its own yard of racks and traps, the soul bench under its awning, the cages waiting by the wall
    m.put('H', (11, 17), (19, 16))
    m.put('r', (8, 20), (12, 20)); m.put('t', (9, 14), (14, 15)); m.put('b', (13, 14)); m.put('K', (8, 17))
    m.put('D', (18, 19)); m.put('K', (22, 18)); m.put('l', (23, 15)); m.put('t', (21, 20)); m.put('$', (7, 22), (8, 23))
    m.put('o', (15, 22)); m.put('e', (13, 23))
    m.put('N', (11, 26)); m.put('J', (16, 26)); m.put('j', (14, 25), (19, 25), (18, 27), (13, 28), (20, 27)); m.put('k', (8, 26)); m.put('c', (21, 25))
    m.put('x', (8, 29), (8, 31), (11, 31)); m.put('X', (15, 30)); m.put('h', (19, 30), (20, 31)); m.put('q', (22, 29))
    m.put('R', (10, 36), (18, 36)); m.put('p', (14, 34)); m.put('b', (7, 34), (21, 35)); m.put('l', (23, 33)); m.put('e', (14, 37))
    m.put('N', (24, 36)); m.put('c', (26, 35))
    # ---- homes, gardens, the storehouse and the pen, east
    m.put('S', (45, 15)); m.put('y', (49, 15), (42, 17)); m.put('k', (52, 15)); m.put('q', (47, 16), (53, 13)); m.put('b', (55, 14), (55, 15))
    m.put('H', (52, 19)); m.put('K', (55, 19)); m.put('r', (48, 19))
    m.put('P', (50, 24)); m.put('x', (45, 22), (55, 23)); m.put('h', (46, 24)); m.put('c', (54, 25))
    for x in range(41, 48): m.put('f', (x, 26)); m.put('f', (x, 33))
    for y in range(27, 33): m.put('F', (40, y)); m.put('F', (48, y))
    m.t[33][44] = ' '; m.g[33][44] = ':'
    for x in (42, 44, 46):
        for y in (28, 30, 32): m.put('m', (x, y))
    m.put('d', (45, 29)); m.put('w', (52, 29)); m.put('b', (53, 30)); m.put('N', (54, 32))
    m.put('R', (51, 36), (44, 37)); m.put('l', (39, 36)); m.put('K', (55, 34)); m.put('e', (47, 37)); m.put('p', (55, 37))
    m.put('d', (37, 32), (38, 34)); m.put('u', (28, 33), (35, 33))
    m.put('N', (41, 21)); m.put('c', (43, 22))
    m.put('v', (25, 34), (38, 31), (8, 11), (52, 11), (22, 31), (40, 24)); m.put('%', (7, 12), (56, 21), (24, 22), (39, 18)); m.put('z', (56, 26), (7, 35))
    # ---- outside: the rocks fallen from the ridge, the trees on it, and the way in from the south
    m.put('A', (2, 0), (16, 0), (35, 0), (44, 0), (60, 0)); m.put('a', (19, 0), (40, 0), (57, 0)); m.put('^', (5, 8), (21, 8), (44, 8), (58, 8), (13, 7), (53, 7))
    m.put('^', (2, 11), (60, 12), (3, 22), (61, 27), (1, 33), (62, 18))
    m.put('A', (1, 16), (62, 23), (0, 28), (63, 33), (1, 43), (62, 44)); m.put('a', (2, 38), (61, 40)); m.put('z', (3, 19), (61, 15), (2, 30), (60, 36))
    m.put('i', (28, 42), (35, 42)); m.put('$', (24, 44), (40, 43), (20, 42)); m.put('z', (22, 45), (42, 46)); m.put('v', (26, 46), (38, 45), (18, 44), (45, 45))
    # ---- who lives here
    m.put('s', (29, 37), (34, 37), (27, 19), (36, 19))
    m.put('g', (12, 22), (17, 28), (20, 33), (28, 29), (35, 29), (44, 19), (50, 27), (46, 35), (52, 32), (23, 23), (10, 33))
    m.put('M', (47, 21), (53, 27))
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
    m.path(',', brook, 2.4); m.ell(',', 4, 30, 4.5, 3.4, 0.1, 1); m.ell(',', 54, 26, 5.5, 3.6, 0.1, 2)
    m.path('~', brook, 1.3); m.ell('~', 4, 30, 3.2, 2.2, 0.1, 1); m.ell('~', 54, 26, 4.2, 2.5, 0.1, 2)      # a spring pond it rises from, a pool it runs out into
    # the ways through: in from the south, over the bridge, up to the fire; and the gaps in the hedges
    m.path(':', [(30, 45), (30, 37), (30, 30), (30, 23)], 1.1)
    m.ell(',', 30, 19, 7, 3.5, 0.1, 2); m.ell(':', 30, 20, 4, 2)
    m.fill('o', 25, 12, 35, 16)                                     # the lodge's yard, laid with flags
    m.path(':', [(24, 20), (20, 18), (12, 15)], 0.9); m.path(':', [(36, 20), (40, 16), (47, 13)], 0.9)
    m.path(':', [(30, 34), (22, 36), (14, 35)], 0.8); m.path(':', [(30, 34), (38, 36), (46, 35)], 0.8); m.path(':', [(14, 35), (13, 30), (12, 26)], 0.8)
    m.ell(',', 11, 12, 8, 5, 0.12, 3); m.ell(',', 48, 14, 7, 5, 0.12, 4); m.ell(',', 13, 39, 9, 3.5, 0.12, 5); m.ell(',', 46, 39, 9, 3.5, 0.12, 6)
    m.fill(',', 26, 37, 34, 41)                                     # the garden
    for x in range(28, 33): m.g[29][x] = '='; m.g[30][x] = '='; m.g[28][x] = '=' if m.g[28][x] == '~' else m.g[28][x]
    for x in range(11, 16):
        for y in (29, 30, 31, 32): m.g[y][x] = '='
    # ---- the hedges: oak and bush in lines, the old field bounds, with gaps where the ways go through
    def hedge(pts, gaps=(), seed=0):
        for i, (x, y) in enumerate(pts):
            if any(a <= (x if len(set(p[1] for p in pts)) == 1 else y) <= b for a, b in gaps): continue
            ch = 'A' if (i * 7 + seed) % 5 == 0 else ('a' if (i * 7 + seed) % 5 == 3 else ('Z' if (i + seed) % 3 == 0 else 'z'))
            if m.t[y][x] == ' ' and m.g[y][x] != '~': m.t[y][x] = ch
    hedge([(x, 3) for x in range(1, 59, 2)], seed=1)
    hedge([(1, y) for y in range(5, 44, 2)], gaps=[(13, 17)], seed=2); hedge([(58, y) for y in range(5, 44, 2)], gaps=[(11, 15)], seed=3)
    hedge([(20, y) for y in range(5, 26, 2)], gaps=[(15, 20)], seed=4); hedge([(40, y) for y in range(5, 26, 2)], gaps=[(14, 19)], seed=5)
    hedge([(x, 34) for x in range(3, 24, 2)], gaps=[(12, 16)], seed=6); hedge([(x, 34) for x in range(37, 58, 2)], gaps=[(43, 47)], seed=7)
    # ---- the head trapper's lodge and the fire
    m.put('L', (30, 12)); m.put('C', (35, 13)); m.put('B', (30, 15)); m.put('U', (24, 11), (36, 10)); m.put('u', (25, 15), (35, 15))
    m.put('O', (30, 20)); m.put('e', (26, 20), (34, 20), (30, 23)); m.put('I', (27, 17), (33, 17)); m.put('k', (24, 13)); m.put('b', (37, 12), (37, 13))
    m.put('i', (22, 22), (38, 22)); m.put('t', (23, 24), (37, 24))
    # ---- the trappers' field, west: two huts, racks of pelts, the soul bench, the cages, snares laid ready
    m.put('H', (7, 9), (15, 9)); m.put('r', (4, 12), (10, 13)); m.put('D', (15, 13)); m.put('t', (5, 7), (11, 7), (18, 8)); m.put('K', (18, 11)); m.put('l', (4, 18))
    m.put('J', (11, 19)); m.put('j', (8, 18), (14, 18), (9, 21), (16, 21), (12, 22)); m.put('N', (17, 17))
    m.put('x', (4, 23), (7, 24), (10, 25)); m.put('X', (16, 25)); m.put('$', (3, 16), (6, 15), (18, 22), (13, 27), (5, 27))
    # ---- the store and the pen, east
    m.put('S', (46, 9)); m.put('y', (51, 9), (43, 12)); m.put('k', (54, 10)); m.put('q', (49, 11), (55, 13)); m.put('b', (42, 8))
    m.put('P', (50, 19)); m.put('x', (45, 17), (55, 22)); m.put('h', (44, 20), (45, 21)); m.put('N', (54, 15)); m.put('d', (43, 23), (46, 24))
    m.put('$', (41, 25), (45, 25), (49, 23))
    # ---- the homes, south of the brook
    m.put('R', (6, 38), (14, 40), (21, 38)); m.put('p', (10, 37)); m.put('b', (4, 41), (18, 41)); m.put('K', (24, 41)); m.put('D', (8, 43)); m.put('l', (3, 36))
    m.put('H', (46, 39)); m.put('R', (39, 38), (54, 38)); m.put('w', (50, 42)); m.put('p', (42, 42)); m.put('e', (52, 43)); m.put('b', (57, 41)); m.put('r', (36, 42))
    for x in range(26, 35): m.put('f', (x, 36)); m.put('f', (x, 42))
    for y in range(37, 42): m.put('F', (25, y)); m.put('F', (35, y))
    m.t[42][30] = ' '; m.g[42][30] = ':'; m.t[36][30] = ' '
    for x in (27, 29, 31, 33):
        for y in (38, 40): m.put('m', (x, y))
    m.put('d', (30, 39))
    # ---- out round it
    m.put('v', (3, 44), (12, 44), (44, 44), (55, 45), (22, 6), (36, 6), (24, 27), (36, 26)); m.put('%', (21, 26), (39, 32), (9, 33), (52, 31)); m.put('^', (2, 1), (57, 1), (29, 1))
    m.put('i', (28, 44), (32, 44))
    # ---- who lives here
    m.put('s', (28, 31), (32, 31), (28, 43), (32, 43))
    m.put('g', (9, 15), (13, 24), (6, 20), (45, 13), (52, 22), (47, 25), (10, 40), (19, 39), (43, 39), (51, 40), (26, 21), (34, 22))
    m.put('M', (48, 22), (5, 25))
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
    m.ell(',', 46, 15, 14, 10, 0.15, 3)                             # the burned half: bare ash and earth
    m.ell(',', 30, 12, 9, 4.5, 0.1, 1)                              # the farm yard in front of the barn
    m.ell(',', 22, 25, 9, 5, 0.12, 2)                               # the press yard
    m.ell(',', 12, 36, 9, 4, 0.12, 4); m.ell(',', 44, 35, 7, 3, 0.1, 5)
    m.ell('~', 50, 36, 6, 3.6, 0.1, 6)                              # the pond
    for x in range(43, 51): m.g[36][x] = '='; m.g[37][x] = '='     # the jetty out into it
    m.path(':', [(31, 43), (31, 34), (30, 26), (30, 16)], 1.1)
    m.path(':', [(30, 26), (22, 24)], 0.9); m.path(':', [(31, 34), (20, 36), (12, 36)], 0.8); m.path(':', [(31, 34), (40, 36), (44, 36)], 0.8)
    m.path(':', [(30, 16), (40, 18), (50, 16)], 0.7)
    # ---- the orchard's fence, all round, broken where they came through
    for x in range(2, 60):
        if x not in (29, 30, 31, 32, 33, 15, 16, 47, 48, 49) and (x * 7) % 11 != 3: m.put('f', (x, 42))
        if x not in (12, 13, 14, 41, 42, 43) and (x * 5) % 13 != 4: m.put('f', (x, 2))
    for y in range(3, 42):
        if y not in (20, 21, 22) and (y * 3) % 10 != 7: m.put('F', (1, y))
        if y not in (24, 25, 26) and (y * 7) % 9 != 5: m.put('F', (60, y))
    # ---- the west half: the old rows still in blossom, the goblins' tents pitched between them
    for y in (6, 11, 16):
        for x in range(4, 20, 4): m.put('A' if (x + y) % 3 else 'a', (x, y))
    m.put('N', (6, 8), (14, 13)); m.put('b', (9, 9), (17, 14)); m.put('h', (11, 18)); m.put('Y', (6, 18)); m.put('$', (3, 13), (19, 8))
    # ---- the east half: burned, the stumps and the black trees
    for (x, y) in ((40, 6), (48, 6), (56, 7), (44, 10), (52, 11), (40, 14), (57, 14), (48, 19), (55, 21), (42, 22)): m.put('7', (x, y))
    for (x, y) in ((36, 8), (44, 6), (52, 6), (40, 10), (56, 11), (48, 14), (44, 18), (52, 17), (58, 18), (38, 20), (51, 22)): m.put('&', (x, y))
    m.put('T', (56, 26)); m.put('x', (46, 25), (49, 26)); m.put('X', (53, 24)); m.put('i', (43, 13), (51, 9))
    # ---- the farm: the long barn is the chief's hall, its yard with the war chest and the clan's flags
    m.put('L', (30, 11)); m.put('C', (35, 12)); m.put('B', (30, 14)); m.put('U', (24, 9), (36, 9)); m.put('I', (26, 15), (34, 15))
    m.put('8', (22, 12)); m.put('b', (37, 10), (38, 11)); m.put('w', (40, 13)); m.put('u', (25, 13), (35, 14))
    # ---- the press yard: the press, the barrels and apples, the souls jarred, the feast fire
    m.put('Q', (20, 22)); m.put('Y', (15, 22), (24, 21)); m.put('8', (13, 25), (17, 29)); m.put('b', (25, 23), (26, 24), (11, 22))
    m.put('J', (21, 27)); m.put('j', (18, 26), (24, 26), (19, 29), (25, 29), (22, 30)); m.put('k', (14, 28)); m.put('c', (27, 28))
    m.put('O', (34, 25)); m.put('e', (31, 24), (37, 24), (34, 28)); m.put('p', (38, 28)); m.put('I', (34, 22))
    # ---- homes and work south: round huts by the pond and the west corner, a rack, a log pile, the hides
    m.put('R', (7, 36), (15, 37), (40, 33)); m.put('H', (23, 38)); m.put('p', (11, 33)); m.put('D', (5, 40)); m.put('l', (19, 41)); m.put('K', (27, 40))
    m.put('r', (36, 40)); m.put('b', (3, 37), (26, 36)); m.put('e', (40, 40)); m.put('N', (38, 31), (58, 10), (46, 29)); m.put('c', (40, 30)); m.put('h', (7, 30)); m.put('t', (38, 38)); m.put('%', (55, 33), (56, 39), (46, 40), (53, 40))
    # ---- out round it
    m.put('v', (8, 26), (4, 30), (28, 40), (58, 30), (36, 2), (21, 4)); m.put('z', (3, 26), (58, 34), (24, 2)); m.put('i', (28, 43), (34, 43))
    # ---- who lives here
    m.put('s', (28, 41), (34, 41), (56, 28), (26, 14))
    m.put('g', (9, 13), (14, 9), (18, 24), (24, 31), (31, 27), (37, 26), (46, 21), (52, 13), (11, 38), (21, 35), (41, 37), (40, 10))
    m.put('M', (10, 20), (50, 20))
    m.put('E', (31, 43))
    return m


if __name__ == '__main__':
    for k in (sys.argv[1:] or MAPS.keys()): MAPS[k]().write()
