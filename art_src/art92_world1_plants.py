# 0.92.0: region 1's small standing things (world1), redrawn to the art guide: Thornwood's dark bush, ferns, toadstools, stumps, mossy boulders
# and fallen logs; the farm's pumpkin and hay bale; the dye plants (marigold, woad, the charred soot stump); and the old stones of the
# downs (a standing stone, two menhirs, a cairn). Each keeps its cell. Hard things are flat faces lit once (crisp edges); soft things are
# rounded lobes; things too small to shade by form are drawn pixel by pixel. Run from art_src:  python3 art92_world1_plants.py [names...]
from art92_world1_common import *

# ---------------------------------------------------------------- Thornwood's undergrowth
def bush_dark(seed=91):
    """A dark, glossy forest bush: the meadow bush's build (layers of leaf lobes lit as one ball, a lit sprig on each) in the deep woods'
    blue-green, a little wider and lower, with two pale flower heads to tell it from the berry bush."""
    w, h = 28, 22; c = Canvas(w, h, PAL, seed); lf = c.material('leaf_dark')
    lobes = [(14, 6, 6, 4.5), (7.5, 9, 5, 5), (20.5, 9, 5, 5), (10, 14, 6.5, 5), (18, 14, 6.5, 5), (4.5, 15, 3, 3.5), (23.5, 15, 3, 3.5)]
    foliage(c, lobes, lf, (14, 11), (13, 10), rim=0.32)
    for (lx, ly, rx, ry) in lobes[:5]:
        gx, gy = int(lx - rx * 0.45), int(ly - ry * 0.45)
        for (dx, dy) in ((0, 0), (1, 0), (1, -1)):
            if c.m[gy + dy, gx + dx] == lf: c.step(gx + dx, gy + dy, lf, 5)
    return finish(c, (14, 19.5, 11, 2.6), steps={lf: ([0.36, 0.56, 0.80], 2)})

def _frond(c, mat, p0, p1, p2, maxw, teeth, k_light=0.0):
    """One fern frond: a tapered leaf along a curve (thin at the crown and the tip), its edge cut into teeth, the half facing up lit, the
    half facing down in shade, a dark midrib along the middle."""
    pts = []
    for i in range(61):
        t = i / 60.0; x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]; y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((t, x, y))
    yy, xx = np.mgrid[0:c.h, 0:c.w]; X = xx + 0.5; Y = yy + 0.5
    best = np.full((c.h, c.w), 99.0); up = np.zeros((c.h, c.w), bool); tt = np.zeros((c.h, c.w))
    for i in range(len(pts) - 1):
        t, x, y = pts[i]; _, x1, y1 = pts[i + 1]; dx, dy = x1 - x, y1 - y; n = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / n, dx / n
        if ny > 0: nx, ny = -nx, -ny                                   # the normal that points up
        d = np.hypot(X - x, Y - y); upd = d < best
        best[upd] = d[upd]; tt[upd] = t; up[upd] = (((X - x) * nx + (Y - y) * ny) > 0)[upd]
    width = maxw * np.sin(np.pi * np.clip(tt, 0, 1)) ** 0.9 + 0.55 * (np.abs(((tt * teeth) % 1.0) - 0.5) * 2 - 0.5)
    m = (best <= width) & (tt > 0.08)
    lit = np.where(up, 0.80, 0.50) + k_light
    lit = np.where(best < 0.55, 0.20, lit)
    c._put(m, mat, lit)
    return m

def _feather(c, mat, p0, p1, p2, wmax, teeth, k_light=0.0):
    """One fern frond as a feather: a tapered polygon around a curved midrib, its two edges cut into teeth (alternate points stand out),
    the half facing up and left lit, the other half in shade, the midrib dark."""
    n = 14; rib = []
    for i in range(n + 1):
        t = i / n; rib.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1], t))
    L, Rr = [], []
    for i, (x, y, t) in enumerate(rib):
        j = min(i + 1, n); k = max(i - 1, 0); dx, dy = rib[j][0] - rib[k][0], rib[j][1] - rib[k][1]; d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        wv = wmax * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.8 * (1.0 if t > 0.1 else t * 10)
        wv = wv * (1.55 if (i % 2 == 1 and 0.12 < t < 0.92) else 0.55)
        L.append((x + nx * wv, y + ny * wv)); Rr.append((x - nx * wv, y - ny * wv))
    poly = L + Rr[::-1]
    m = c.poly(poly)
    up = np.zeros((c.h, c.w), bool); rd = np.full((c.h, c.w), 99.0)
    yy, xx = np.mgrid[0:c.h, 0:c.w]; X = xx + 0.5; Y = yy + 0.5
    for i in range(n):
        x, y, t = rib[i]; x1, y1, _ = rib[i + 1]
        for (px, py) in line_pts(x, y, x1, y1):
            if 0 <= px < c.w and 0 <= py < c.h: rd[py, px] = 0
        dx, dy = x1 - x, y1 - y; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d
        if ny > 0 or (ny == 0 and nx > 0): nx, ny = -nx, -ny
        near = np.hypot(X - (x + x1) / 2, Y - (y + y1) / 2) < 2.6
        up[near] = (((X - x) * nx + (Y - y) * ny) > 0)[near]
    lit = np.where(up, 0.82, 0.52) + k_light
    lit = np.where(rd < 0.5, 0.22, lit)
    c._put(m | (rd < 0.5), mat, lit)

def fern(seed=92):
    """A fern: three fronds arching out of one crown (and two short ones low at the sides). Each is a dark midrib with leaflets set alternately
    left and right of it, a herringbone that reads as a fern even this small; the leaflets on the upper side are lit, the lower in shade."""
    w, h = 18, 14; c = Canvas(w, h, PAL, seed); lf = c.material('leaf')
    fronds = [((8.5, 12.5), (6.0, 5.0), (2.5, 2.0), 2), ((9.5, 12.5), (12.0, 5.0), (15.5, 2.0), 2), ((9.0, 12.5), (9.0, 6.0), (9.0, 0.5), 2),
              ((8.0, 12.5), (4.0, 10.0), (1.0, 10.5), 1), ((10.0, 12.5), (14.0, 10.0), (17.0, 10.5), 1)]
    for (p0, p1, p2, ln) in fronds:
        pts = []
        for i in range(31):
            t = i / 30.0; pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
        rib = []
        for k in range(len(pts) - 1):
            for q in line_pts(*pts[k], *pts[k + 1]):
                if not rib or rib[-1] != q: rib.append(q)
        for j, (x, y) in enumerate(rib):
            if 0 <= x < w and 0 <= y < h: c.m[y, x] = lf; c.l[y, x] = 0.40 if j > 2 else 0.25
        for j in range(2, len(rib) - 1, 2):                                 # leaflets, alternately to one side and the other
            (x, y), (x2, y2) = rib[j], rib[min(j + 1, len(rib) - 1)]
            dx, dy = x2 - x, y2 - y; nx, ny = -dy, dx
            if nx == 0 and ny == 0: continue
            side = 1 if (j // 2) % 2 == 0 else -1; L = ln if j < len(rib) * 0.6 else 1
            for k in range(1, L + 1):
                qx, qy = x + nx * side * k, y + ny * side * k
                if 0 <= qx < w and 0 <= qy < h and c.m[qy, qx] < 0:
                    up = (ny * side) < 0 or (ny == 0 and nx * side < 0)
                    c.m[qy, qx] = lf; c.l[qy, qx] = 0.84 if up else 0.52
    img = unchecker(c.render(steps={lf: ([0.30, 0.50, 0.75], 1)}))           # thin parts are their own line: no outline round the leaflets,
    a = np.array(img); op = a[..., 3] > 0; out = a.copy(); dk = tuple(PAL.col('leaf', 0))   # only a dark edge under each, on its shaded side
    for y in range(1, h):
        for x in range(w):
            if not op[y, x] and op[y - 1, x]: out[y, x, :3] = dk; out[y, x, 3] = 255
    return contact_shadow(Image.fromarray(out, 'RGBA'), 9, 12.5, 6.5, 1.5, pal=PAL)

def mushrooms(seed=93):
    """Two toadstools, drawn pixel by pixel: a tall one with a broad red dome of a cap, a pale spot or two on it and a band of gills under it,
    and a small one at its foot. Each part has its own outline (the cap's in deep red, the stems' in a dark cream)."""
    rows = [". . . . . o o o o o . . . . . .",
            ". . . o o R w w R r o o . . . .",
            ". . o R w w R R r w w r o . . .",
            ". o R R R R r r r r r d d o . .",
            ". o r r r r r r r r d d d o . .",
            ". o d d r r r r d d d d d o . .",
            ". . o q g g g g g g g q o . . .",
            ". . . . q s S S c q . . . . . .",
            ". . . . q s S S c q . o o o . .",
            ". . . . q s S S c q o R w r o .",
            ". . . . q s S S c q o r r d o .",
            ". . . q s s S S c c q q g q . .",
            ". . . q q q q q q q q s c q . .",
            ". . . . . . . . . . . q q . . ."]
    lg = {'o': ('berry', 0), 'R': ('berry', 3), 'r': ('berry', 2), 'd': ('berry', 1), 'w': ('fur_cream', 3),
          'q': ('fur_cream', 0), 'g': ('fur_cream', 1), 's': ('fur_cream', 4), 'S': ('fur_cream', 3), 'c': ('fur_cream', 2)}
    return grid(rows, lg, (8, 12.5, 6.5, 1.4))

def stump(seed=94):
    """A felled tree's stump: a pale sawn face with one ring and a split from the heart, bark down its sides, short roots in the ground."""
    rows = [". . . . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . . . .",
            ". . . . o o o o o o o o o o . . . .",
            ". . . o T T T T T T T T t t o . . .",
            ". . o T T t t t t t t T t t t o . .",
            ". . o T t T T T k t T k t t t o . .",
            ". . o t t t t t t t t t t t u o . .",
            ". . o B b b b b b b b d d d d o . .",
            ". . o B b b c b b b d d c d d o . .",
            ". . o B b b c b b b d d c d d o . .",
            ". o B B b b b b b b d d d d d d o .",
            "o B b b b b b b c b d d d c d d d o",
            "o o o o o o o o o o o o o o o o o o",
            ". . . . . . . . . . . . . . . . . ."]
    lg = {'o': ('bark', 0), 'T': ('wood_light', 4), 't': ('wood_light', 3), 'u': ('wood_light', 2), 'k': ('wood_light', 1),
          'B': ('bark', 4), 'b': ('bark', 3), 'd': ('bark', 2), 'c': ('bark', 1)}
    return grid(rows, lg, (9, 12.0, 8.0, 1.6))

def rock_moss(seed=95):
    """A grey boulder (the meadow rock's three faces) under cushions of bright moss: they crown its top and spill over the front edge in two
    rounded clumps, each lit on its upper left. Below the moss the bare stone keeps a crack."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); ms = c.material('leaf')
    top = [(4, 12), (7, 6), (13, 3), (20, 3), (25, 7), (21, 11), (12, 12)]
    front = [(2, 21), (3, 15), (4, 12), (12, 12), (21, 11), (21, 21)]
    side = [(21, 21), (21, 11), (25, 7), (28, 13), (27, 21)]
    facets(c, [(top, (-0.3, -0.92, 0.5)), (front, (-0.2, 0.2, 1.0)), (side, (0.95, 0.05, 0.4))], st)
    c.add(c.rect(0, 18, w, h) & (c.m == st), -0.16)
    lobes = [(15, 4.5, 6.5, 2.8), (9, 6.5, 4.5, 2.6), (21, 6.5, 4.2, 2.6), (12, 9, 5, 2.8), (18.5, 9.5, 3.5, 2.4), (7, 11.5, 2.6, 2.4), (15, 12.5, 2.8, 2.2)]
    foliage(c, lobes, ms, (14, 7), (11, 6), rim=0.28, amb=0.18)
    for (x, y) in ((11, 14), (11, 15), (12, 16), (12, 17), (11, 18)): c.step(x, y, st, 1)
    for (x, y) in ((10, 14), (10, 15), (11, 16)): c.step(x, y, st, 4)
    for (x, y) in ((24, 13), (25, 14), (25, 15)): c.step(x, y, st, 1)
    return finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.40, 0.70], 2), ms: ([0.34, 0.60, 0.92], 2)})

def fallen_log(seed=96):
    """A fallen trunk lying east to west: bark lit along its top with a few long grooves and a knot hole, its sawn end toward you on the left
    with rings, a broken branch stub standing up, and cushions of moss along its back."""
    w, h = 52, 22; c = Canvas(w, h, PAL, seed); b = c.material('bark'); wd = c.material('wood_light'); ms = c.material('leaf'); cp = c.material('wood')
    body = c.rrect(6, 7, 50, 20, 3)
    yy, xx = np.mgrid[0:h, 0:w]
    ny = np.clip((yy + 0.5 - 13.5) / 6.5, -1, 1); nz = np.sqrt(np.clip(1 - ny * ny, 0, 1))
    c._put(body, b, 0.16 + 0.84 * np.clip(-0.70 * ny + 0.46 * nz - 0.05, 0, 1))
    for gy, x0, x1 in ((11, 14, 27), (15, 22, 41), (17, 10, 20), (12, 33, 46)):              # long grooves, two pixels tall so they read as cut in
        for gx in range(x0, x1):
            for dy in (0, 1):
                if c.m[gy + dy, gx] == b: c.l[gy + dy, gx] -= 0.20 if dy == 0 else 0.10
    hole = c.ellipse(30.5, 14.5, 2.0, 1.4); c.l[hole & (c.m == b)] = 0.05
    c.l[c.ellipse(30.5, 13.0, 2.4, 0.9) & (c.m == b) & ~hole] += 0.15
    end = c.ellipse(6.5, 13.5, 4.5, 6.5); c.face(end, wd, (-0.9, -0.1, 0.5), amb=0.35)
    ring = c.ellipse(6.5, 13.5, 3.0, 4.6) & ~c.ellipse(6.5, 13.5, 2.0, 3.4) & end; c.l[ring] -= 0.28
    c.step(6, 13, wd, 1)
    stub = c.poly([(36, 8), (40, 8), (41, 3), (37, 3)]); c.cylinder(stub, b, 36, 41, amb=0.25)
    c.face(c.ellipse(39, 3, 2.2, 1.1), wd, (0, -1, 0.3), amb=0.45)
    lobes = [(15, 7.5, 5, 2.4), (22, 7, 4.5, 2.2), (19, 9, 4, 2.0), (11, 9, 3, 2.0), (27, 8.5, 3, 1.8)]
    foliage(c, lobes, ms, (19, 7), (10, 3), rim=0.25, amb=0.2)
    return finish(c, (28, 19.5, 23, 2.6), steps={b: ([0.36, 0.58, 0.80], 1), ms: ([0.36, 0.58, 0.82], 2), wd: ([0.42, 0.66], 2)})

# ---------------------------------------------------------------- the farm
def pumpkin(seed=97):
    """A pumpkin: a squat orange ball in ribs, lit on its left, a curled stalk and a leaf."""
    rows = [". . . . . . . . . . . . . .",
            ". . . . . . o s o . . . . .",
            ". . . . . o g s o o g o . .",
            ". . . o o o o S o g G g o .",
            ". . o P p o P p o P o o . .",
            ". o P p p d P p d p d d o .",
            ". o P p d d p p d p d d o .",
            ". o p p d d p d d d d k o .",
            ". o p d d k d d k d k k o .",
            ". . o d k k d k k k k o . .",
            ". . . o o o o o o o o . . .",
            ". . . . . . . . . . . . . ."]
    lg = {'o': ('leaf_autumn', 0), 'P': ('leaf_autumn', 4), 'p': ('leaf_autumn', 3), 'd': ('leaf_autumn', 2), 'k': ('leaf_autumn', 1),
          's': ('bark', 3), 'S': ('bark', 2), 'g': ('leaf', 3), 'G': ('leaf', 4)}
    return grid(rows, lg, (7, 10.5, 6.0, 1.5))

def hay_bale(seed=98):
    """A square bale of hay: a lit top, a front of straw laid lengthways, the cut end in shade, two bands of twine round it."""
    w, h = 24, 20; c = Canvas(w, h, PAL, seed); s = c.material('straw'); tw = c.material('leather')
    top = [(3, 6), (6, 3), (22, 3), (19, 6)]; front = [(2, 17), (2, 6), (19, 6), (19, 17)]; side = [(19, 17), (19, 6), (22, 3), (22, 14)]
    facets(c, [(top, (-0.2, -0.95, 0.4)), (front, (-0.25, 0.15, 1.0)), (side, (0.95, 0.05, 0.4))], s)
    for (y, x0, x1) in ((9, 4, 11), (11, 8, 17), (13, 3, 9), (15, 11, 18), (8, 13, 18), (14, 14, 16)):     # strands of straw along the front
        for x in range(x0, x1): c.l[y, x] -= 0.18
    for (y, x0, x1) in ((5, 8, 13), (4, 14, 19)):
        for x in range(x0, x1): c.l[y, x] -= 0.14
    for x0 in (7, 14):                                                     # twine: down the front and over the top
        for y in range(6, 17): c.m[y, x0] = tw; c.l[y, x0] = 0.55
        for (dx, y) in ((1, 5), (2, 4), (3, 3)): c.m[y, x0 + dx] = tw; c.l[y, x0 + dx] = 0.75
    return finish(c, (11, 17.5, 11, 2.2), steps={s: ([0.42, 0.66, 0.90], 1), tw: ([0.5, 0.7], 2)})

# ---------------------------------------------------------------- the dye plants: one for each ink (marigold yellow, woad blue, soot black)
def _flower_head(c, mat, cx, cy, r, light=0.75):
    m = c.ellipse(cx, cy, r, r * 0.85); c.sphere(m, mat, cx - 0.5, cy - 0.5, r + 0.8, r + 0.6, amb=0.3)
    return m

def pig_marigold(seed=99):
    """Marigolds: a bushy mound of dark feathery leaves with five round orange-gold heads standing out of it on short stalks."""
    w, h = 24, 22; c = Canvas(w, h, PAL, seed); lf = c.material('leaf'); pt = c.material('petal_yellow'); hr = c.material('leaf_autumn')
    foliage(c, [(8, 15.5, 4.5, 3), (16, 15.5, 4.5, 3), (12, 14, 5, 3.2), (5, 17.5, 3.5, 2.4), (19, 17.5, 3.5, 2.4), (12, 18, 6, 2.6)], lf, (12, 15), (10, 5), rim=0.30)
    for (x0, y0, x1, y1) in ((7, 13, 6, 10), (12, 12, 12, 7), (17, 13, 18, 10)):
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = lf; c.l[py, px] = 0.3
    for (x, y) in ((9, 11), (10, 11), (14, 11), (15, 11)):                                    # a pair of feathery leaves up each side of the middle stalk
        c.m[y, x] = lf; c.l[y, x] = 0.62
    for (cx, cy, r) in ((5.5, 8.0, 2.4), (12, 5.0, 2.8), (18.5, 8.0, 2.4)):                 # three heads, apart, so each reads as a flower
        _flower_head(c, pt, cx, cy, r)
        c.step(int(cx), int(cy), hr, 3); c.step(int(cx) - 1, int(cy), hr, 3)
    return finish(c, (12, 19.5, 9.5, 2.0), steps={lf: ([0.36, 0.56, 0.80], 1), pt: ([0.40, 0.64, 0.86], 1)})

def pig_woad(seed=100):
    """Woad: a rosette of long blue-green leaves spreading from its heart, and three stalks of small blue flowers standing above it."""
    w, h = 24, 22; c = Canvas(w, h, PAL, seed); lf = c.material('leaf_teal'); fl = c.material('petal_blue')
    leaves = [(7, 15.5, 4.5, 2.6), (17, 15.5, 4.5, 2.6), (12, 15, 3.5, 2.6), (12, 18, 7, 2.6)]
    foliage(c, leaves, lf, (12, 16), (10, 4), rim=0.30)
    for (x0, y0, x1, y1) in ((10, 14, 7, 6), (12, 13, 12, 4), (14, 14, 17, 7)):
        for (px, py) in line_pts(x0, y0, x1, y1):
            if c.m[py, px] < 0 or py < 13: c.m[py, px] = lf; c.l[py, px] = 0.32
    for (cx, cy) in ((7, 5.5), (12, 3.5), (17, 6.5)):
        for (dx, dy, r) in ((-1.0, 0.4, 1.3), (1.0, 0.4, 1.3), (0, -0.8, 1.4), (0, 1.5, 1.1)):
            m = c.ellipse(cx + dx + 0.5, cy + dy + 0.5, r, r); c.sphere(m, fl, cx - 0.5, cy - 0.5, 2.8, 2.8, amb=0.3)
    return finish(c, (12, 19.5, 9.5, 2.0), steps={lf: ([0.40, 0.70], 1), fl: ([0.40, 0.66, 0.90], 1)})

def pig_soot(seed=101):
    """A lightning-struck stump, burnt black: cracked charcoal with ash grey on its broken top and soot round its foot."""
    w, h = 26, 22; c = Canvas(w, h, PAL, seed); ch = c.material('coal'); ash = c.material('ash')
    body = c.poly([(8, 6), (11, 3), (13, 6), (15, 2), (18, 7), (18, 16), (21, 19), (5, 19), (8, 16)])
    c.cylinder(body, ch, 5, 21, amb=0.25)
    for (x0, y0, x1, y1) in ((10, 8, 9, 15), (14, 9, 15, 16), (12, 12, 12, 17)):            # deep cracks in the charcoal, lit on one edge
        for (px, py) in line_pts(x0, y0, x1, y1):
            if c.m[py, px] == ch: c.l[py, px] = 0.02
            if c.m[py, px - 1] == ch: c.l[py, px - 1] += 0.18
    for (x, y) in ((10, 4), (11, 4), (12, 5), (15, 3), (16, 4), (16, 5)):     # ash grey on the broken ends
        c.m[y, x] = ash; c.l[y, x] = 0.75
    pile = c.ellipse(13, 18.5, 10.5, 2.6) & (c.m < 0); c.sphere(pile, ash, 10, 17, 12, 4, amb=0.3)
    return finish(c, (13, 19.5, 12, 2.2), steps={ch: ([0.30, 0.55, 0.78], 1), ash: ([0.45, 0.70], 3)})

# ---------------------------------------------------------------- the old stones
def slab(c, mat, outline_pts, ridge_x, top_y, side_x):
    """A rough-hewn standing stone: its outline split into four planes lit once each: a bevel along the worn top (brightest), the front's
    left half (lit), its right half (a step down, past a wobbly ridge), and the narrow side in shade."""
    whole = c.poly(outline_pts)
    yy, xx = np.mgrid[0:c.h, 0:c.w]
    ridge = ridge_x + 0.8 * np.sin(yy * 0.45)
    top = whole & (yy < top_y + 0.35 * np.abs(xx - ridge_x))
    side = whole & (xx >= side_x) & ~top
    left = whole & (xx < ridge) & ~top & ~side; right = whole & ~top & ~side & ~left
    c.face(right, mat, (0.25, -0.05, 1.0), amb=0.22); c.face(left, mat, (-0.45, -0.15, 1.0), amb=0.22)
    c.face(side, mat, (0.95, 0.0, 0.35), amb=0.22); c.face(top, mat, (-0.35, -0.9, 0.5), amb=0.22)
    return whole

def crack(c, mat, pts):
    for (x, y) in pts: c.step(x, y, mat, 1)
    for (x, y) in pts[:max(2, len(pts) // 2)]: c.step(x - 1, y, mat, -2)

def base_moss(c, mat, lobes):
    foliage(c, lobes, mat, (sum(l[0] for l in lobes) / len(lobes), lobes[0][1] - 1), (8, 3), rim=0.25, amb=0.2)

def standing_stone(seed=102):
    """A weathered standing stone: a tall slab leaning a touch west, its top worn round, a crack down its face, a patch of grey-green lichen,
    and a cushion of moss at its foot."""
    w, h = 18, 34; c = Canvas(w, h, PAL, seed); st = c.material('stone'); ms = c.material('leaf_dark')
    slab(c, st, [(3, 31), (3, 10), (4, 6), (7, 3), (10, 2), (13, 4), (14, 8), (15, 13), (15, 31)], 8.5, 7.5, 13)
    c.add(c.rect(0, 27, w, h) & (c.m == st), -0.10)
    crack(c, st, [(9, 12), (9, 13), (10, 14), (10, 15), (10, 16), (9, 17), (9, 18)])
    for (x, y, s) in ((5, 19, 4), (6, 19, 5), (5, 20, 4), (6, 20, 4), (4, 21, 4), (5, 21, 3)): c.step(x, y, ms, s)
    base_moss(c, ms, [(6, 30.5, 3.5, 1.8), (11, 31, 3, 1.5)])
    return finish(c, (9, 31.5, 8, 2.2), steps={st: ([0.36, 0.56, 0.80], 1), ms: ([0.40, 0.62, 0.84], 2)})

def menhir(seed, broken=False):
    """A tall menhir in warm grey stone: four planes lit once each, a crack, lichen in two muted patches, moss in cushions round its foot.
    The broken one has lost its tip: a jagged top whose break is pale and fresh."""
    w, h = 24, 50; c = Canvas(w, h, PAL, seed); st = c.material('stone_warm'); ms = c.material('leaf_dark')
    if broken:
        pts = [(4, 47), (4, 15), (5, 10), (8, 8), (10, 10), (12, 6), (15, 8), (17, 7), (19, 12), (20, 18), (20, 47)]
        slab(c, st, pts, 11.5, 11.5, 17)
        for (x, y) in ((9, 9), (10, 10), (11, 9), (12, 7), (13, 7), (14, 8)): c.step(x, y, st, -1)
    else:
        pts = [(4, 47), (4, 13), (6, 7), (9, 3), (12, 1), (15, 4), (17, 9), (19, 14), (20, 20), (20, 47)]
        slab(c, st, pts, 11.0, 9.0, 17)
    c.add(c.rect(0, 41, w, h) & (c.m == st), -0.10)
    crack(c, st, [(10, 17), (10, 18), (11, 19), (11, 20), (11, 21), (10, 22), (10, 23), (11, 24)] if not broken else [(13, 14), (13, 15), (12, 16), (12, 17), (12, 18), (13, 19)])
    for (x, y, s) in ((6, 28, 4), (7, 28, 5), (6, 29, 4), (7, 29, 4), (8, 29, 4)): c.step(x, y, ms, s)
    base_moss(c, ms, [(7, 46.5, 4, 2.0), (13, 47, 3.5, 1.6), (17.5, 46.5, 2.5, 1.6)])
    return finish(c, (12, 47.5, 10, 2.4), steps={st: ([0.36, 0.56, 0.80], 1), ms: ([0.40, 0.62, 0.84], 2)})

def cairn(seed=103):
    """A cairn: flat stones of two kinds stacked by hand, each a slab with a lit top and a darker edge, no two the same width or quite
    in line; a small upright stone stands on the crown."""
    w, h = 30, 38; c = Canvas(w, h, PAL, seed); st = c.material('stone'); sw = c.material('stone_warm')
    stones = [(15, 31.5, 12, 3.6, st), (13.5, 26, 9.5, 3.2, sw), (16, 20.5, 9, 3.0, st), (13.5, 15.5, 7, 2.6, sw), (15.5, 11, 5.5, 2.3, st)]
    for (x, y, rx, ry, mt) in stones:                                      # bottom first: each sits on the one below
        m = c.ellipse(x, y, rx, ry)
        top = m & c.ellipse(x - 0.4, y - ry * 0.45, rx * 0.94, ry * 0.68)
        c.face(m & ~top, mt, (0.15, 0.4, 1.0), amb=0.2); c.face(top, mt, (-0.3, -0.95, 0.3), amb=0.3)
        c.add(m & ~top & c.rect(int(x + rx * 0.35), 0, w, h), -0.12)
    peb = c.ellipse(15.5, 7.5, 3.2, 2.4); c.sphere(peb, sw, 14.5, 6.5, 3.6, 2.8, amb=0.25)          # a round pebble set on the crown
    return finish(c, (15, 34.5, 13, 2.6), steps={st: ([0.38, 0.60, 0.82], 1), sw: ([0.38, 0.60, 0.82], 1)})

PIECES = {'bush_dark': bush_dark, 'fern': fern, 'mushrooms': mushrooms, 'stump': stump, 'rock_moss': rock_moss, 'fallen_log': fallen_log,
          'pumpkin': pumpkin, 'hay_bale': hay_bale, 'pig_marigold': pig_marigold, 'pig_woad': pig_woad, 'pig_soot': pig_soot,
          'standing_stone': standing_stone, 'menhir0': lambda: menhir(104), 'menhir1': lambda: menhir(105, True), 'cairn': cairn}

def build(only=None): return {k: fn() for k, fn in PIECES.items() if not only or k in only}

def install(only=None):
    imgs = build(only); props = load_json('data/props.json')
    for k, im in imgs.items(): paste_cell(k, im, props)
    save_atlas(); return imgs

if __name__ == '__main__':
    only = sys.argv[1:] or None
    imgs = install(only) if not FLAT else build(only)
    report_all(list(imgs.items()))
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'plants_forest.png'), scale=4, cols=8, bg=PAL.col('grass_forest', 4))
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'plants_autumn.png'), scale=4, cols=8, bg=PAL.col('grass_autumn', 4))
