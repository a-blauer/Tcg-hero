# 0.92.0: region 1's dressing and dungeon pieces (world1): the bits that stand round its landmarks (a bench, a hand cart, a millstone, grain
# sacks, a signpost, a ruined column standing and one fallen), and the dungeons' own pieces: the three mouths (the Goblin Burrow's timbered
# door in a grassy knoll, the Thornroot Warren's hole under arching roots, the Harvest Barrow's stone portal in its burial mound), the barred
# gate before every dungeon's boss, and the Barrow's dry-stone pillars. Each keeps its cell. Run from art_src:  python3 art92_world1_dress.py
from art92_world1_common import *
from art92_world1_camp import pole, flame

def plank(c, mat, x0, y0, x1, y1, normal=(0, -1, 0.5), amb=0.3):
    m = c.rect(x0, y0, x1, y1); c.face(m, mat, normal, amb=amb); return m

# ---------------------------------------------------------------- dressing
def d_bench(seed=161):
    """A rustic bench: a thick plank seat on two splayed legs, the seat's top lit and its front edge in shade."""
    w, h = 22, 12; c = Canvas(w, h, PAL, seed); wd = c.material('wood')
    for (x0, x1) in ((4, 6), (15, 17)):
        leg = c.poly([(x0, 6), (x1, 6), (x1 + 1, 10), (x0 - 1, 10)]); c.cylinder(leg, wd, x0 - 1, x1 + 1, amb=0.2); c.add(leg, -0.15)
    plank(c, wd, 2, 3, 20, 5, (-0.1, -1, 0.4)); plank(c, wd, 2, 5, 20, 7, (0, 0.3, 1.0), amb=0.2)
    for x in (8, 13): c.step(x, 4, wd, 2)
    return finish(c, (11, 10.0, 9.5, 1.5), steps={wd: ([0.40, 0.62, 0.84], 1)})

def d_cart(seed=162):
    """A miller's hand cart: a plank bed on two spoked wheels, two sacks of grain in it and its handles reaching out to the right."""
    w, h = 30, 20; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); fe = c.material('iron'); sk = c.material('cloth_brown')
    bed = c.poly([(3, 7), (21, 7), (21, 12), (3, 12)]); c.face(bed, wd, (0, 0.2, 1.0), amb=0.3)
    plank(c, wd, 3, 6, 22, 7, (0, -1, 0.4))
    for y in (9,):
        for x in range(4, 21): c.l[y, x] -= 0.18
    for (x0, y0, x1, y1) in ((21, 8, 28, 5), (21, 10, 28, 7)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = wd; c.l[py, px] = 0.55
    for (cx, cy) in ((7, 14.5), (17, 14.5)):
        rim = c.ellipse(cx, cy, 3.6, 3.6) & ~c.ellipse(cx, cy, 2.4, 2.4); c.fill(rim, fe, 0.5); c.l[rim & c.rect(0, 0, int(cx), int(cy))] += 0.2
        hub = c.ellipse(cx, cy, 1.0, 1.0); c.fill(hub, fe, 0.7)
        for (dx, dy) in ((0, -2), (0, 2), (-2, 0), (2, 0)): c.m[int(cy + dy), int(cx + dx)] = wd; c.l[int(cy + dy), int(cx + dx)] = 0.4
    for (x, y, r) in ((8, 5, 3.6), (14, 4.6, 3.4)):
        m = c.ellipse(x, y, r, r * 0.85) & (c.m < 0) | (c.ellipse(x, y, r, r * 0.85) & (c.m == wd) & c.rect(0, 0, w, 7))
        c.sphere(m, sk, x - 1, y - 1, r + 0.8, r, amb=0.3)
    return finish(c, (14, 17.5, 12, 2.0), steps={wd: ([0.40, 0.62, 0.84], 1), sk: ([0.42, 0.68], 2), fe: ([0.5, 0.7], 2)})

def d_millstone(seed=163):
    """A spare millstone lying flat: a thick round stone with a square hole through its middle and its grinding grooves on top."""
    w, h = 20, 14; c = Canvas(w, h, PAL, seed); st = c.material('stone')
    side = c.ellipse(10, 8, 8.5, 4.5); c.face(side, st, (0.1, 0.5, 1.0), amb=0.2)
    top = c.ellipse(10, 6.5, 8.5, 3.8); c.face(top, st, (-0.3, -0.95, 0.4), amb=0.35)
    for (x0, y0, x1, y1) in ((4, 6, 8, 5), (12, 8, 16, 7), (6, 8, 9, 9), (12, 5, 15, 4)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.l[py, px] -= 0.15
    hole = c.rect(9, 6, 11, 8); c.fill(hole, st, 0.02)
    return finish(c, (10, 11.0, 8.5, 2.0), steps={st: ([0.36, 0.58, 0.80], 1)})

def d_sacks(seed=164):
    """Three sacks of grain slumped together, tied at their necks, the front one a shade paler."""
    w, h = 22, 14; c = Canvas(w, h, PAL, seed); sk = c.material('cloth_brown'); s2 = c.material('cloth_white'); rp = c.material('straw')
    for (x, y, rx, ry, mt) in ((7, 7, 5, 4.5, sk), (15, 7, 5, 4.5, sk), (11, 9, 5.5, 4.0, s2)):
        m = c.ellipse(x, y, rx, ry); c.sphere(m, mt, x - 1.5, y - 1.5, rx + 1, ry + 1, amb=0.3)
        for (dx, dy) in ((0, -ry), (1, -ry)):
            px, py = int(x + dx), int(y + dy)
            if 0 <= py < h: c.m[py, px] = rp; c.l[py, px] = 0.6
    return finish(c, (11, 12.0, 10, 1.8), steps={sk: ([0.42, 0.68], 2), s2: ([0.42, 0.68], 1)})

def d_signpost(seed=165):
    """A signpost: a post with two arrow boards pointing different ways, each with a band of paint across it (no letters)."""
    w, h = 18, 30; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); pt = c.material('cloth_white')
    pole(c, wd, 8, 10, 2, 28)
    a1 = c.poly([(3, 5), (14, 5), (16, 7.5), (14, 10), (3, 10)]); c.face(a1, wd, (-0.1, -0.2, 1.0), amb=0.35)
    a2 = c.poly([(15, 12), (5, 12), (2, 14.5), (5, 17), (15, 17)]); c.face(a2, wd, (0.2, -0.1, 1.0), amb=0.3)
    for x in range(5, 13): c.m[7, x] = pt; c.l[7, x] = 0.6
    for x in range(6, 14): c.m[14, x] = pt; c.l[14, x] = 0.5
    for (x, y) in ((9, 4), (9, 11)): c.step(x, y, wd, 1)
    return finish(c, (9, 28.0, 4, 1.2), steps={wd: ([0.40, 0.62, 0.84], 1), pt: ([0.55], 1)})

def d_column(seed=166):
    """A ruined column: a fluted shaft on a square base, broken off above the middle in a jagged edge, ivy climbing it."""
    w, h = 16, 34; c = Canvas(w, h, PAL, seed); mb = c.material('stone_warm'); iv = c.material('leaf_dark')
    base = c.rect(2, 28, 14, 32); c.face(base, mb, (-0.2, -0.3, 1.0), amb=0.3); plank(c, mb, 2, 27, 14, 28, (0, -1, 0.4))
    shaft = c.poly([(4, 27), (4, 8), (6, 6), (8, 8), (10, 5), (12, 7), (12, 27)]); c.cylinder(shaft, mb, 4, 12, amb=0.28)
    for x in (6, 9):                                                       # flutes
        for y in range(9, 27): c.l[y, x] -= 0.16
    top = c.poly([(4, 9), (6, 6), (8, 8), (10, 5), (12, 7), (12, 9)]) & shaft; c.l[top] += 0.15
    for (x, y) in ((4, 24), (5, 23), (4, 22), (5, 21), (6, 20), (5, 19), (4, 18), (5, 17), (6, 16), (11, 26), (12, 25), (11, 24)):
        c.m[y, x] = iv; c.l[y, x] = 0.55 if (x + y) % 3 else 0.75
    return finish(c, (8, 31.5, 7, 1.6), steps={mb: ([0.40, 0.60, 0.80], 1), iv: ([0.5, 0.7], 2)})

def d_column_fallen(seed=167):
    """A column fallen on its side: the fluted shaft lying east to west, its broken end jagged, its square base still on it."""
    w, h = 34, 14; c = Canvas(w, h, PAL, seed); mb = c.material('stone_warm')
    yy, xx = np.mgrid[0:h, 0:w]
    body = c.poly([(6, 3), (29, 3), (30, 5), (28, 7), (30, 9), (29, 11), (6, 11)])
    ny = np.clip((yy + 0.5 - 7) / 4.2, -1, 1); nz = np.sqrt(np.clip(1 - ny * ny, 0, 1))
    c._put(body, mb, 0.2 + 0.8 * np.clip(-0.7 * ny + 0.46 * nz, 0, 1))
    for y in (5, 9):
        for x in range(7, 28): c.l[y, x] -= 0.14
    base = c.rect(2, 2, 7, 12); c.face(base, mb, (-0.8, -0.2, 0.6), amb=0.3)
    brk = c.poly([(28, 3), (30, 5), (28, 7), (30, 9), (29, 11), (27, 11), (27, 3)]); c.l[brk & (c.m == mb)] += 0.12
    return finish(c, (16, 12.0, 15, 1.6), steps={mb: ([0.40, 0.60, 0.80], 1)})

# ---------------------------------------------------------------- the dungeons
def pillar_autumn(seed=171):
    """A pillar of the Harvest Barrow: rough stones laid dry, one on another, each a little different, under a broad lintel stone and on a
    footing slab; dark seams between the courses, a root or two come through from the mound above."""
    w, h = 16, 38; c = Canvas(w, h, PAL, seed); st = c.material('stone_warm'); rt = c.material('bark_dark')
    courses = [(31, 35, 2, 14), (25, 31, 3, 13), (19, 25, 3, 13), (13, 19, 4, 12), (7, 13, 3, 13)]
    for k, (y0, y1, x0, x1) in enumerate(courses):
        m = c.rrect(x0, y0, x1, y1, 1); c.face(m, st, (-0.35, -0.1, 1.0), amb=0.24); c.add(m & c.rect(int((x0 + x1) / 2) + 2, 0, w, h), -0.12)
        c.add(m & c.rect(0, y0, w, y0 + 1), 0.10)                          # each stone's top edge catches the light
        for x in range(x0, x1): c.m[y1 - 1, x] = st; c.l[y1 - 1, x] = 0.05 if k else c.l[y1 - 1, x]
        jx = (6, 9, 7, 10, 8)[k]                                           # a joint between two stones of the course, staggered like laid stone
        for y in range(y0 + 1, y1 - 1): c.l[y, jx] = 0.05
        c.l[y0 + 1, jx + 1] += 0.12
    cap = c.rrect(1, 3, 15, 7, 1); c.face(cap, st, (-0.3, -0.6, 0.8), amb=0.3); plank(c, st, 1, 2, 15, 3, (0, -1, 0.4), amb=0.35)
    for (x, y) in ((4, 7), (4, 8), (5, 9), (5, 10), (4, 11), (12, 7), (12, 8), (13, 9)): c.m[y, x] = rt; c.l[y, x] = 0.45
    return finish(c, (8, 35.5, 7, 1.8), steps={st: ([0.30, 0.52, 0.74], 1), rt: ([0.4], 1)})

def dgate(seed=172):
    """The barred gate before a dungeon's boss: an iron portcullis of round bars and riveted crossbands in a frame of dressed stone, its
    teeth sunk into the floor, a heavy lock plate in the middle."""
    w, h = 56, 44; c = Canvas(w, h, PAL, seed); st = c.material('stone'); fe = c.material('iron'); dk = c.material('ink'); lk = c.material('brass')
    back = c.rect(6, 6, 50, 42); c.fill(back, dk, 0.4)
    for (x0, x1) in ((1, 7), (49, 55)):                                    # the jambs, in blocks
        for k, y0 in enumerate(range(4, 42, 6)):
            m = c.rect(x0, y0, x1, min(42, y0 + 6)); c.face(m, st, (-0.4 if x0 < 10 else 0.5, -0.1, 1.0), amb=0.25); c.l[min(41, y0 + 5), x0:x1] = 0.05
    lint = c.rect(1, 1, 55, 7); c.face(lint, st, (-0.2, -0.5, 0.9), amb=0.3)
    for x in range(1, 55): c.l[6, x] = 0.05
    for x in (13, 27, 41): c.l[1:6, x] = 0.05
    for x in range(10, 48, 5):                                             # round bars, their teeth sunk into the floor
        m = c.rect(x, 7, x + 2, 42); c.cylinder(m, fe, x, x + 2, amb=0.3)
        c.m[42, x] = fe; c.l[42, x] = 0.4
    for y in (14, 26, 36):
        m = c.rect(7, y, 49, y + 2); c.face(m, fe, (0, -0.6, 0.8), amb=0.3)
        for x in range(9, 48, 5): c.step(x, y, fe, 5)
    plate = c.rrect(24, 22, 32, 30, 1); c.face(plate, fe, (-0.3, -0.3, 0.9), amb=0.45)         # the lock plate, iron like the rest
    c.step(28, 25, fe, 0); c.step(28, 26, fe, 0); c.step(27, 25, fe, 0)
    for (x, y) in ((25, 23), (30, 23), (25, 28), (30, 28)): c.step(x, y, lk, 3)              # brass rivets at its corners
    return finish(c, None, steps={st: ([0.36, 0.56, 0.78], 1), fe: ([0.36, 0.56, 0.78], 1), lk: ([0.45, 0.7], 2)})

def _mound(c, mat, cx, base, rx, ry, top_mat=None, top_k=0.0):
    m = c.ellipse(cx, base, rx, ry) & c.rect(0, 0, c.w, int(base))
    c.sphere(m, mat, cx - rx * 0.35, base - ry * 0.75, rx * 1.1, ry * 1.1, amb=0.25)
    return m

def _hole(c, dk, poly):
    m = c.poly(poly); yy, xx = np.mgrid[0:c.h, 0:c.w]
    c._put(m, dk, np.clip(0.18 + 0.30 * (yy - yy[m].min()) / max(1, (yy[m].max() - yy[m].min())), 0, 1) if m.any() else 0.2)
    return m

def mouth_meadow(seed=173):
    """The Goblin Burrow: a grassy knoll with a door dug into it, framed in rough timber, a dark way down, stones heaped either side."""
    w, h = 76, 60; c = Canvas(w, h, PAL, seed); gr = c.material('grass_meadow'); so = c.material('soil'); wd = c.material('wood'); dk = c.material('ink'); st = c.material('stone')
    knoll = _mound(c, so, 38, 57, 34, 44)
    yy, xx = np.mgrid[0:h, 0:w]
    turf = knoll & (yy < 30 + 3.0 * np.sin(xx * 0.33) + 2 * np.sin(xx * 0.9))
    c.sphere(turf, gr, 30, 14, 36, 30, amb=0.3)
    _hole(c, dk, [(28, 57), (28, 30), (31, 26), (45, 26), (48, 30), (48, 57)])
    for (x0, x1) in ((24, 28), (48, 52)): m = c.rect(x0, 26, x1, 57); c.cylinder(m, wd, x0, x1, amb=0.28)
    lint = c.rect(22, 22, 54, 27); c.face(lint, wd, (-0.1, -0.6, 0.8), amb=0.3)
    for x in range(22, 54, 6): c.l[22:27, x] -= 0.15
    for (x, y, r) in ((14, 53, 4), (19, 55, 3), (60, 54, 4), (56, 56, 3), (10, 56, 2.5)):
        m = c.ellipse(x, y, r, r * 0.75); c.sphere(m, st, x - 1, y - 1, r + 0.8, r, amb=0.3)
    return finish(c, None, steps={gr: ([0.40, 0.60, 0.80], 3), so: ([0.36, 0.56, 0.78], 2), wd: ([0.40, 0.62, 0.84], 1)})

def mouth_forest(seed=174):
    """The Thornroot Warren: a mound of dark earth and moss with great roots arching over a hole in its face, and the way down dark."""
    w, h = 76, 60; c = Canvas(w, h, PAL, seed); so = c.material('soil'); ms = c.material('leaf_dark'); rt = c.material('bark'); dk = c.material('ink')
    knoll = _mound(c, so, 38, 57, 35, 46)
    yy, xx = np.mgrid[0:h, 0:w]
    moss = knoll & (yy < 26 + 4.0 * np.sin(xx * 0.29 + 1) + 1.5 * np.sin(xx * 0.8))
    c.sphere(moss, ms, 30, 12, 36, 28, amb=0.3)
    _hole(c, dk, [(26, 57), (27, 34), (32, 28), (44, 28), (49, 34), (50, 57)])
    for (pts, wdt) in (([(8, 57), (14, 40), (24, 28), (38, 23), (52, 28), (62, 40), (68, 57)], 3), ([(20, 57), (22, 44), (30, 34)], 2), ([(56, 57), (54, 44), (47, 35)], 2)):
        path = []
        for k in range(len(pts) - 1): path += line_pts(*pts[k], *pts[k + 1])
        for (px, py) in path:
            for d in range(wdt):
                if 0 <= py - d < h: c.m[py - d, px] = rt; c.l[py - d, px] = 0.65 if d == wdt - 1 else (0.45 if d else 0.28)
    return finish(c, None, steps={so: ([0.36, 0.56, 0.78], 2), ms: ([0.40, 0.60, 0.80], 2), rt: ([0.36, 0.56, 0.78], 1)})

def _kerb(c, mat, stones):
    for (x, y, rx, ry) in stones:
        m = c.ellipse(x, y, rx, ry); c.sphere(m, mat, x - rx * 0.4, y - ry * 0.5, rx + 1.0, ry + 0.8, amb=0.28)

def _wheat_sheaf(c, sh, wh, x0, base, tall=14):
    """A sheaf of corn stood on end: straw stalks in a bundle (lit on the left), bound round the waist, the ears fanned out at the top."""
    rows = [". . e E e . .", ". e E e E e .", "e E e e E e e", ". e E e e e .", ". . s S s . .", ". s S s s s .", ". s S s s s .", ". b b b b b .",
            ". s S s s s .", ". s S s s s .", "s S s s s s s", "s S s s s s s", "s S s s s s s"][:tall]
    lg = {'e': (wh, 0.42), 'E': (wh, 0.78), 's': (sh, 0.50), 'S': (sh, 0.80), 'b': (sh, 0.10)}
    top = base - len(rows) + 1
    for j, row in enumerate(rows):
        for i, ch in enumerate(row.split()):
            if ch == '.': continue
            m, l = lg[ch]; c.m[top + j, x0 + i] = m; c.l[top + j, x0 + i] = l

def mouth_autumn(seed=175):
    """The Harvest Barrow: a long burial mound under autumn turf, kerbstones round its foot, its entrance a portal of three great stones (two
    uprights and a lintel) with steps going down into the dark behind them. A torch burns either side of the door (the mouth gives off
    torchlight at night) and sheaves of corn are propped against the mound as offerings; fallen leaves lie red and gold on the turf."""
    w, h = 76, 60; c = Canvas(w, h, PAL, seed); so = c.material('soil'); gr = c.material('grass_autumn'); st = c.material('stone_warm'); dk = c.material('ink')
    lf = c.material('leaf_autumn'); lr = c.material('leaf_red'); sh = c.material('straw'); wh = c.material('wheat'); wd = c.material('wood_dark'); fi = c.material('fire')
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    edge = 57.5 - 44 * np.clip(1 - ((X - 38) / 36.0) ** 2, 0, 1) ** 0.55 + 1.3 * np.sin(X * 0.42) + 0.9 * np.sin(X * 1.1 + 2)
    mound = (Y >= edge) & (Y <= 57.5) & (np.abs(X - 38) <= 36)
    nx = np.clip((X - 38) / 36, -1, 1); ny = np.clip((Y - 57) / 44, -1, 1)
    c.sphere(mound, so, 26, 30, 44, 34, amb=0.18)
    turf = mound & (Y < 41 + 2.2 * np.sin(X * 0.37 + 0.5) + 1.3 * np.sin(X * 0.95))
    c.sphere(turf, gr, 22, 14, 44, 34, amb=0.30)
    c.add(turf & (Y > 37 + 2.2 * np.sin(X * 0.37 + 0.5) + 1.3 * np.sin(X * 0.95)), -0.16)       # the turf's hanging edge is in its own shade
    _kerb(c, st, [(6, 55, 3.4, 2.4), (12, 56, 3.0, 2.2), (18, 56.5, 2.8, 2.0), (58, 56.5, 2.8, 2.0), (64, 56, 3.0, 2.2), (70, 55, 3.4, 2.4)])
    hole = c.rect(31, 31, 45, 58); c.fill(hole, dk, 0.10)
    for k, y in enumerate((49, 52, 55)):                                   # steps going down, the nearer ones in daylight
        c.fill(c.rect(31, y, 45, y + 1), st, 0.30 + 0.12 * k); c.fill(c.rect(31, y + 1, 45, y + 3), st, 0.12 + 0.08 * k)
    for (x0, x1, nl) in ((25, 31, (-0.55, -0.1, 0.85)), (45, 51, (0.55, -0.1, 0.85))):
        m = c.poly([(x0, 58), (x0 + 0.5, 31), (x1 - 0.5, 31), (x1, 58)]); c.face(m, st, nl, amb=0.24)
        c.add(m & c.rect(0, 31, w, 33), -0.18)
        for (cx, cy) in ((x0 + 2, 40), (x0 + 3, 41), (x0 + 3, 42)): c.step(cx, cy, st, 1)
    lint = c.poly([(21, 31), (22, 25), (54, 24), (55, 31)]); c.face(lint, st, (-0.15, -0.2, 1.0), amb=0.26)
    ltop = c.poly([(22, 25), (24, 22), (53, 21), (54, 24)]); c.face(ltop, st, (-0.3, -0.95, 0.3), amb=0.3)
    c.add(lint & c.rect(0, 29, w, 31), -0.14)
    for x0 in (16, 58):                                                    # torches either side of the door
        for (px, py) in line_pts(x0 + 1, 57, x0 + 1, 41): c.m[py, px] = wd; c.l[py, px] = 0.5
        c.fill(c.rrect(x0, 39, x0 + 3, 43, 1), c.material('leather'), 0.4)
        flame(c, fi, x0 + 1.5, 40.0, 8, 2.4, seed=x0 * 0.1)
    for (x, y, mt) in ((12, 34, lf), (19, 27, lr), (28, 19, lf), (41, 15, lr), (50, 18, lf), (60, 25, lr), (66, 32, lf), (8, 40, lr), (69, 40, lf), (35, 17, lf)):
        for (dx, dy, l) in ((0, 0, 0.7), (1, 0, 0.6), (0, 1, 0.45), (1, 1, 0.45)):
            if c.m[y + dy, x + dx] == gr: c.m[y + dy, x + dx] = mt; c.l[y + dy, x + dx] = l
    img = finish(c, None, steps={so: ([0.30, 0.50, 0.70], 2), gr: ([0.36, 0.52, 0.68, 0.86], 2), st: ([0.30, 0.50, 0.72], 1), fi: ([0.48, 0.66, 0.82], 2)})
    from art92_world1_plants import pumpkin                                # pumpkins left on the kerb as offerings
    pk = pumpkin().copy(); a = np.array(pk); a[a[..., 3] < 255] = 0; pk = Image.fromarray(a, 'RGBA')
    for (x, y) in ((3, 46), (60, 47)): img.alpha_composite(pk, (x, y))
    return img

PIECES = {'d_bench': d_bench, 'd_cart': d_cart, 'd_millstone': d_millstone, 'd_sacks': d_sacks, 'd_signpost': d_signpost, 'd_column': d_column,
          'd_column_fallen': d_column_fallen, 'pillar_autumn': pillar_autumn, 'dgate': dgate, 'mouth_meadow': mouth_meadow, 'mouth_forest': mouth_forest,
          'mouth_autumn': mouth_autumn}

def build(only=None): return {k: fn() for k, fn in PIECES.items() if not only or k in only}

def install(only=None):
    imgs = build(only); props = load_json('data/props.json')
    for k, im in imgs.items(): paste_cell(k, im, props)
    save_atlas(); return imgs

if __name__ == '__main__':
    only = sys.argv[1:] or None
    imgs = install(only) if not FLAT else build(only)
    report_all(list(imgs.items()), parts={'dgate': None})
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'dress.png'), scale=4, cols=6, bg=PAL.col('grass_autumn', 4))
