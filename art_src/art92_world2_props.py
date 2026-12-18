# 0.92.0: the Tidelands' standing things (world-2), redrawn to the art guide with the shared kit: the coast's palms, driftwood, shells,
# dune grass, sea shrubs, beach rocks, coconuts and rowboats; Mirefen's willows, snags, lilies, rushes, bog shrubs and mossy rocks;
# Sporehollow's giant caps, glowshrooms and witchlight flowers; the three zones' camp tents and banners and their dungeon mouths.
# Each old cell keeps its place and size in data/props.json; new cells (a second palm and willow, the swamp snag, a rush clump) go in the
# world-2 band of props.png (y 2600 on). Light from the top left, 3-5 tones a material, a 1 px selective outline in a dark step of each
# part's own colour, a soft contact shadow where it meets the ground. Run from art_src:  python3 art92_world2_props.py [names]
from art92_world2_common import *

PROPS = load_props()


def bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def setpx(c, x, y, mat, l, fid=None, layer=-1):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < c.w and 0 <= y < c.h:
        c.m[y, x] = mat; c.l[y, x] = l
        if fid is not None: fid[y, x] = layer


def layer_edges(c, fid, mat, dl=-0.30):
    """Where a part lies over the one behind it (a higher layer number is nearer), the part behind is drawn a step darker along the
    seam, so overlapping leaves and fronds read as layers."""
    sep = np.zeros(fid.shape, bool)
    for (dy, dx) in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        nb = np.roll(np.roll(fid, dy, 0), dx, 1)
        sep |= (fid >= 0) & (nb >= 0) & (nb > fid)
    c.l[sep & (c.m == mat)] += dl


# ================================================================ the Saltwind Coast
def frond(c, mat, fid, layer, p0, p1, p2, width, light, notch=5):
    """A palm frond as a solid, tapering leaf along a curve: a lit band along its top (the midrib side), the body a step down, and its
    lower edge notched every few pixels where the leaflets part."""
    n = 50; pts = [bez(p0, p1, p2, i / (n - 1)) for i in range(n)]
    top = []; low = []
    for i in range(n):
        t = i / (n - 1); x, y = pts[i]
        x2, y2 = pts[min(i + 1, n - 1)]; x1, y1 = pts[max(i - 1, 0)]
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        if ny > 0: nx, ny = -nx, -ny
        wd = width * (math.sin(math.pi * min(1.0, 0.12 + t * 0.95)) ** 0.7)
        top.append((x + nx * 0.8, y + ny * 0.8)); low.append((x - nx * wd, y - ny * wd + wd * 0.25))
    m = c.poly(top + low[::-1])
    band = c.poly(top + [(x - (tx - x) * 1.2, y - (ty - y) * 1.2) for (x, y), (tx, ty) in zip(pts[::-1], top[::-1])])
    for msk, li in ((m & ~band, light - 0.18), (band & m, light + 0.10)):
        c.m[msk] = mat; c.l[msk] = li; fid[msk] = layer
    for i in range(6, n - 4, notch):                     # where the leaflets part: a notch up from the lower edge, and a dark cut above it
        x, y = low[i]
        for k in range(2):
            xx, yy = int(round(x + (pts[i][0] - x) * 0.18 * k)), int(round(y + (pts[i][1] - y) * 0.18 * k))
            if 0 <= xx < c.w and 0 <= yy < c.h and fid[yy, xx] == layer:
                if k == 0: c.m[yy, xx] = -1; fid[yy, xx] = -1
                else: c.l[yy, xx] = light - 0.42


def palm(variant=0):
    """A coconut palm: a ringed trunk curving up out of the sand, a crown of long fronds that arch and droop, coconuts under it.
    variant 0 leans right; 1 is taller and leans left, its crown cocked the other way (each lit from the top left: never a mirror)."""
    w, h = 60, 78; c = Canvas(w, h, PAL, 3 + variant); fid = np.full((h, w), -1)
    bk = c.material('bark'); lf = c.material('leaf'); nut = c.material('wood')
    if variant == 0:
        foot = (26, 75); top = (33, 24)
        trunk = [(foot[0], foot[1]), (foot[0] + 1, 62), (foot[0] + 4, 46), (top[0], top[1] + 2)]
    else:
        foot = (33, 75); top = (26, 20)
        trunk = [(foot[0], foot[1]), (foot[0] - 1, 60), (foot[0] - 4, 42), (top[0], top[1] + 2)]
    rowx = {}
    for (x, y) in curve_pts(trunk): rowx.setdefault(y, x)
    for y, x in rowx.items():
        f = (foot[1] - y) / (foot[1] - top[1]); half = 3 if f < 0.45 else 2
        ring = ((y + 1) // 2) % 3 == 0
        for dx in range(-half - (1 if ring else 0), half + 1):          # each ring stands out a pixel on the lit side: a segmented trunk
            xx = x + dx
            if 0 <= xx < w: c.m[y, xx] = bk; c.l[y, xx] = 0.70 if dx < 0 else (0.28 if ring else 0.44)
    for dx in range(-5, 6):
        for dy in range(0, 3):
            if abs(dx) <= 3 + dy and 0 <= foot[0] + dx < w: c.m[foot[1] - 2 + dy, foot[0] + dx] = bk; c.l[foot[1] - 2 + dy, foot[0] + dx] = 0.66 if dx < -1 else (0.28 if dx > 2 else 0.46)
    cx, cy = top; s = 1 if variant == 0 else -1
    back = [((cx, cy), (cx - 7, cy - 15), (cx - 17, cy - 12), 4.5, 0.58), ((cx, cy), (cx + 7, cy - 14), (cx + 18, cy - 11), 4.5, 0.46)]
    front = [((cx, cy), (cx - 14, cy - 10), (cx - 27, cy + 7), 5.5, 0.80), ((cx, cy), (cx + 14, cy - 10), (cx + 26, cy + 8), 5.5, 0.54),
             ((cx, cy), (cx - 10, cy - 2), (cx - 15, cy + 19), 4.5, 0.66), ((cx, cy), (cx + 10, cy - 2), (cx + 14, cy + 20), 4.5, 0.42),
             ((cx, cy), (cx - 2 * s, cy - 13), (cx - 5 * s, cy - 20), 3.5, 0.86 if s > 0 else 0.74)]
    if variant == 1:                                     # the other palm: one frond falls long toward us, one top frond curls back
        front[2] = ((cx, cy), (cx - 11, cy - 1), (cx - 18, cy + 17), 5.0, 0.68)
        front.insert(4, ((cx, cy), (cx + 4, cy + 1), (cx + 7, cy + 14), 4.0, 0.50))
    if variant == 1:                                     # the older palm keeps two dead fronds, hanging brown under the green
        dd = c.material('straw')
        for k, (p0, p1, p2) in enumerate((((cx, cy + 2), (cx + 7, cy + 4), (cx + 9, cy + 17)), ((cx, cy + 2), (cx - 5, cy + 5), (cx - 7, cy + 16)))):
            frond(c, dd, fid, 5 + k, p0, p1, p2, 3.0, 0.42 if k == 0 else 0.56)
    for k, (p0, p1, p2, wd, li) in enumerate(back): frond(c, lf, fid, k, p0, p1, p2, wd, li)
    for k, (p0, p1, p2, wd, li) in enumerate(front): frond(c, lf, fid, 10 + k, p0, p1, p2, wd, li)
    knot = c.ellipse(cx, cy + 1.5, 4.0, 2.6)                          # the crown the fronds spring from, over their bases
    c.m[knot] = lf; c.l[knot] = 0.36; fid[knot] = 30; c.l[knot & c.ellipse(cx - 1, cy + 0.5, 2.5, 1.4)] = 0.56
    for (nx, ny) in ((cx - 2.5, cy + 4.5), (cx + 2.5, cy + 4.5), (cx, cy + 6.5)):     # coconuts hanging under it
        msk = c.ellipse(nx, ny, 2.3, 2.1); c.m[msk] = nut; c.l[msk] = 0.38; c.l[msk & c.ellipse(nx - 0.8, ny - 0.8, 1.2, 1.0)] = 0.72; fid[msk] = 31
    layer_edges(c, fid, lf)
    steps = {lf: ([0.40, 0.56, 0.72], 2), bk: ([0.30, 0.46, 0.60], 2), nut: ([0.5], 1)}
    if variant == 1: steps[dd] = ([0.34, 0.50], 0)
    return finish(c, (foot[0] + 0.5, 75.5, 9, 2.4), min_patch=3, steps=steps)


def driftwood():
    """A forked branch the sea has bleached and smoothed, lying in the sand: grey-brown wood lit along its top, its ends snapped."""
    w, h = 24, 12; c = Canvas(w, h, PAL, 5); bk = c.material('bark_pale')
    for (pts, th) in (([(2, 8), (8, 7), (14, 7), (21, 5)], 3), ([(13, 7), (17, 3), (20, 2)], 2), ([(6, 8), (5, 10)], 1)):
        for (px, py) in curve_pts(pts):
            for k in range(th):
                yy = py + k - th // 2
                if 0 <= yy < h: c.m[yy, px] = bk; c.l[yy, px] = 0.82 if k == 0 else (0.30 if k == th - 1 else 0.52)
    c.step(2, 8, bk, 2); c.step(21, 5, bk, 2); c.step(20, 2, bk, 2)               # snapped ends, pale wood
    for x in (9, 10): c.step(x, 7, bk, 1)                                         # a split along the grain
    return finish(c, (12, 9.5, 10, 1.8), steps={bk: ([0.40, 0.66], 2)})


def shell():
    """A spiral conch lying on its side: pink lip, cream whorls lit from the top left, its point to the right."""
    rows = [". . . o o o . . . .",
            ". . o W w w o o . .",
            ". o W w P p w s o .",
            "o W w P p d p s s o",
            "o w P P p d d s o .",
            ". o p p d d o o . .",
            ". . o o o o . . . .",
            ". . . . . . . . . .",
            ". . . . . . . . . ."]
    lg = {'o': ('cloth_pink', 0), 'W': ('fur_cream', 3), 'w': ('fur_cream', 2), 's': ('fur_cream', 1), 'P': ('cloth_pink', 3), 'p': ('cloth_pink', 2), 'd': ('cloth_pink', 1)}
    return grid(rows, lg, (5, 7.0, 4.0, 1.3))


def seagrass():
    """Marram grass on the dunes: a tuft of long pale blades, bending with the wind, a seed head or two above them."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . . . . . . o . . . . . . .",
            ". . . . o . . o S o . . . . . .",
            ". . . o L o . o S o . . o . . .",
            ". . . o G o . o s o . o L o . .",
            ". o . . . G o . o . o G o . . .",
            "o L o . o G o . v . . G o . o .",
            ". o G o . o G v G o G o . o L o",
            ". . . G o o G g G G g o o G o .",
            ". . . o G g G g g G g G g o . .",
            ". . . o g g g g g g g g o . . .",
            ". . . . o v v g g v v o . . . .",
            ". . . . . o o o o o o . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('reed', 0), 'L': ('reed', 4), 'G': ('reed', 3), 'g': ('reed', 2), 'v': ('reed', 1), 'S': ('straw', 3), 's': ('straw', 2)}
    return grid(rows, lg, (8, 12.5, 5.5, 1.4))


def bush_sea():
    """A sea-buckthorn shrub of the dunes: grey-green leaves in rounded clumps, and clusters of bright orange berries."""
    w, h = 28, 22; c = Canvas(w, h, PAL, 13); lf = c.material('leaf_teal'); br = c.material('cloth_orange')
    lobes = [(14, 6, 6, 4.5), (7.5, 9.5, 5, 4.5), (20.5, 9.5, 5, 4.5), (10, 14, 6.5, 5), (18, 14, 6.5, 5), (5, 15.5, 3, 3), (23, 15.5, 3, 3)]
    foliage(c, lobes, lf, (14, 11), (13, 10), rim=0.30)
    for (lx, ly, rx, ry) in lobes[:5]:
        gx, gy = int(lx - rx * 0.45), int(ly - ry * 0.45)
        for (dx, dy) in ((0, 0), (1, 0), (1, -1)):
            if c.m[gy + dy, gx + dx] == lf: c.step(gx + dx, gy + dy, lf, 4)
    for (bx, by) in ((9, 10), (16, 8), (20, 13), (12, 15), (6, 14)):
        c.step(bx, by, br, 4); c.step(bx + 1, by, br, 3); c.step(bx, by + 1, br, 3); c.step(bx + 1, by + 1, br, 2)
    return finish(c, (14, 19.5, 11, 2.6), steps={lf: ([0.36, 0.56, 0.80], 1)})


def rock_beach():
    """A pale sea boulder on the sand: three crisp faces lit from the top left, barnacles crusting its shaded foot and a strand of
    weed at its base, so it reads as the shore's own rock."""
    w, h = 30, 24; c = Canvas(w, h, PAL, 19); st = c.material('stone_warm'); sa = c.material('salt'); wd = c.material('leaf_teal')
    top = [(4, 12), (8, 6), (14, 3), (21, 4), (25, 8), (21, 11), (12, 12)]
    front = [(2, 21), (3, 15), (4, 12), (12, 12), (21, 11), (21, 21)]
    side = [(21, 21), (21, 11), (25, 8), (28, 14), (27, 21)]
    facets(c, [(top, (-0.3, -0.92, 0.5)), (front, (-0.2, 0.2, 1.0)), (side, (0.95, 0.05, 0.4))], st)
    c.add(c.rect(0, 18, w, h) & (c.m == st), -0.16)
    for (x, y) in ((10, 12), (11, 13), (11, 14), (12, 15)): c.step(x, y, st, 1)          # a crack down the front, with its lit lip
    for (x, y) in ((9, 13), (10, 14), (10, 15)): c.step(x, y, st, 4)
    c.step(11, 5, st, -1); c.step(12, 5, st, -1); c.step(10, 6, st, -1)
    for (bx, by) in ((16, 17), (23, 15)):                                                  # barnacles on the shaded foot: two small crusts
        for (dx, dy, k) in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 2), (2, 2, 1), (3, 2, 1)): c.step(bx + dx, by + dy, sa, k)
    for (x, y, k) in ((3, 20, 2), (4, 19, 2), (4, 20, 1), (5, 20, 1), (25, 20, 2), (26, 19, 1), (26, 20, 1)): c.step(x, y, wd, k)
    return finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.40, 0.66], 2)})


def crop_coconut():
    """Coconuts fallen in the sand under a palm, ready to pick up: two husks and one split open on its white meat."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . o o o . . . . . . . . . .",
            ". . o H h h o . . . o o o . . .",
            ". o H h h d o . . o H h h o . .",
            ". o h h d d o o o H h h d o . .",
            ". o h d d d o W w o h d d o . .",
            ". . o d d o W w w o d d d o . .",
            ". . . o o o w w s o d d o . . .",
            ". . . . . o o s s o o o . . . .",
            ". . . . . . o o o . . . . . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('wood', 0), 'H': ('wood', 4), 'h': ('wood', 3), 'd': ('wood', 2), 'W': ('fur_cream', 4), 'w': ('fur_cream', 3), 's': ('fur_cream', 1)}
    return grid(rows, lg, (8, 11.0, 6.5, 1.5))


def rowboat():
    """A wooden rowboat drawn up on the shore, seen from above and a little in front: a long hull with both ends raised to points, the
    dark inside of it above, its near side a curve of planks under the lit gunwale, a thwart across, and an oar shipped inside."""
    w, h = 46, 22; c = Canvas(w, h, PAL, 23); wd = c.material('wood'); dk = c.material('wood_dark'); oar = c.material('wood_light')
    yy, xx = np.mgrid[0:h, 0:w]
    outer = np.zeros((h, w), bool); opening = np.zeros((h, w), bool); X0, X1 = 2, 44
    for x in range(X0, X1 + 1):
        t = (x - X0) / (X1 - X0); e = abs(t - 0.5) * 2
        top = 7.0 - 2.0 * e ** 2.2                                               # the sheer: both ends rise
        bot = top + 11.5 * math.sin(math.pi * t) ** 0.85                         # the belly: deep amidships, closing to a point at each end
        if bot - top >= 1: outer[int(round(top)):int(round(bot)) + 1, x] = True
        if 0.07 < t < 0.93:
            o0 = top + 1.4; o1 = top + 1.4 + 5.6 * math.sin(math.pi * (t - 0.07) / 0.86) ** 0.9
            if o1 - o0 >= 1: opening[int(round(o0)):int(round(o1)), x] = True
    c.fill(outer, wd, 0.50); c.l[outer & (yy >= 14)] = 0.36; c.l[outer & (yy >= 16)] = 0.26                # the near side: planks going into shade
    c.m[opening] = dk; c.l[opening] = 0.24; c.l[opening & (yy <= 7)] = 0.08                               # inside: the far wall in deep shade, the floor below it
    near = outer & ~opening & (np.roll(opening, 1, 0) | np.roll(opening, 2, 0)); c.l[near] = 0.82        # the near gunwale catches the light
    for x in (14, 30): c.l[opening & (xx == x) & (yy >= 8)] = 0.10                                         # ribs
    th = opening & (xx >= 21) & (xx <= 23) & (yy >= 7); c.m[th] = wd; c.l[th] = 0.40                       # the thwart, in the boat's shade
    for (px, py) in line_pts(8, 11, 37, 6): c.m[py, px] = oar; c.l[py, px] = 0.56                         # an oar shipped along the boat, its blade over the bow
    bl = c.ellipse(40, 5.4, 2.6, 1.1); c.m[bl] = oar; c.l[bl] = 0.66
    return finish(c, (23.5, 18.6, 20, 2.8), steps={wd: ([0.30, 0.42, 0.60], 1), dk: ([0.20, 0.40], 0), oar: ([0.5, 0.62], 1)}, lit_lighter=False)


# ================================================================ Mirefen
def willow(variant=0):
    """A weeping willow of the fen: a dome of dark, misty leaves with curtains of fronds hanging round it in clumps, each clump lit on
    its left and falling to a point, the trunk forking up into it. The curtains stop clear of the sway line, so they move with the crown.
    0: a tall, round tree. 1: an old one, wider and lower, its trunk leaning and split, its curtains longer on the lit side."""
    w, h = 60, 80; c = Canvas(w, h, PAL, 31 + variant); fid = np.full((h, w), -1)
    bk = c.material('bark_dark'); lf = c.material('leaf_dark')
    if variant == 0:
        tx0, tx1, lean = 26, 34, 0
        lobes = [(30, 12, 13, 8), (18, 17, 11, 8), (42, 17, 11, 8), (10, 26, 8, 8), (50, 26, 8, 8), (24, 24, 12, 9), (37, 24, 12, 9), (22, 7, 6, 4), (35, 6, 6, 4), (46, 11, 5, 4), (12, 13, 5, 4)]
        dome_c, dome_r, rim_y = (30, 22), (26, 16), 25
        clumps = [(4, 3, 14), (8, 4, 20), (13, 4, 24), (18, 3, 17), (22, 4, 26), (27, 3, 19), (31, 4, 25), (36, 3, 18), (40, 4, 24), (45, 4, 20), (50, 3, 16), (54, 3, 11)]
    else:
        tx0, tx1, lean = 23, 31, -3
        lobes = [(27, 15, 14, 8), (14, 20, 12, 8), (41, 19, 13, 8), (6, 28, 6, 7), (53, 28, 6, 7), (21, 26, 13, 8), (36, 27, 13, 8), (19, 11, 6, 4), (32, 9, 7, 4), (45, 13, 6, 4), (8, 18, 5, 4)]
        dome_c, dome_r, rim_y = (29, 24), (28, 14), 28
        clumps = [(2, 4, 22), (7, 4, 25), (12, 3, 23), (16, 4, 24), (21, 3, 20), (25, 4, 23), (30, 3, 16), (34, 4, 19), (39, 3, 14), (43, 4, 17), (48, 4, 13), (53, 4, 10)]
    body = c.poly([(tx0 + lean, 48), (tx1 + lean, 48), (tx1 + 1, 72), (tx1 + 4, 77), (tx0 - 4, 77), (tx0 - 1, 72)])
    c.cylinder(body, bk, tx0 - 4, tx1 + 4, amb=0.22)
    for (bx0, by0, bx1, by1) in ((tx0 + 2 + lean, 50, tx0 - 7 + lean, 36), (tx1 - 2 + lean, 50, tx1 + 6 + lean, 35)):
        for (px, py) in line_pts(bx0, by0, bx1, by1):
            for dx in (0, 1, 2): c.m[py, px + dx] = bk; c.l[py, px + dx] = 0.55 - 0.12 * dx
    if variant == 1:                                                   # the old tree's split: a dark cleft up the trunk, and a root
        for y in range(56, 72): c.step(tx0 + 4 - (y - 56) // 8, y, bk, 0)
        for (px, py) in line_pts(tx1 + 2, 74, tx1 + 9, 77): c.m[py, px] = bk; c.l[py, px] = 0.4; c.m[py - 1, px] = bk; c.l[py - 1, px] = 0.55
    for gy in range(56, 74, 5): c.step(tx0 + 2, gy, bk, 1); c.step(tx0 + 2, gy + 1, bk, 1)
    dome = foliage(c, lobes, lf, dome_c, dome_r, rim=0.22); fid[dome] = 0
    for k, (x0, n, ln) in enumerate(clumps):                           # each clump: n strands side by side, the middle ones longest
        y0 = rim_y + int(5 * math.sin(math.pi * x0 / 56)) - 4
        li = 0.80 - 0.52 * x0 / 56
        for j in range(n):
            mid = (n - 1) / 2.0; L = int(round(ln * (1.0 - 0.28 * abs(j - mid) / max(1.0, mid))))
            for y in range(y0, min(54, y0 + L) + 1):
                setpx(c, x0 + j, y, lf, li + (0.12 if j == 0 else (-0.10 if j == n - 1 else 0.0)), fid, 1 + k % 2)
    layer_edges(c, fid, lf, -0.26)
    return finish(c, (28 + lean, 77.5, 14, 3.0), min_patch=3, steps={lf: ([0.34, 0.50, 0.66, 0.82], 1), bk: ([0.34, 0.52], 1)})


def snag():
    """A dead tree standing in the fen: a black, wet trunk snapped off high up, its broken top pale and splintered, a knot hole, two
    bare limbs with grey moss hanging from them in beards, a shelf fungus, and roots gripping the mud."""
    w, h = 48, 64; c = Canvas(w, h, PAL, 41); bk = c.material('bark_dark'); ms = c.material('grass_swamp'); fu = c.material('cloth_orange'); pw = c.material('bark_pale')
    yy, xx = np.mgrid[0:h, 0:w]
    body = c.poly([(18, 16), (21, 12), (23, 15), (25, 11), (28, 15), (29, 30), (30, 54), (34, 60), (13, 60), (17, 54)])
    c.cylinder(body, bk, 15, 31, amb=0.20)
    top = c.poly([(18, 16), (21, 12), (23, 15), (25, 11), (28, 15), (28, 17), (18, 17)]); c.m[top] = pw; c.l[top] = 0.70     # splintered, pale
    for (x0, y0, x1, y1, th) in ((19, 30, 9, 21, 3), (9, 21, 5, 14, 2), (28, 25, 38, 17, 3), (38, 17, 43, 12, 2), (29, 40, 35, 37, 2)):
        for (px, py) in line_pts(x0, y0, x1, y1):
            for dy in range(th): c.m[py + dy, px] = bk; c.l[py + dy, px] = 0.60 - 0.16 * dy
    for (x0, x1) in ((14, 6), (32, 41), (20, 15)):                       # roots spreading into the mud
        for (px, py) in line_pts(x0, 57, x1, 61): c.m[py, px] = bk; c.l[py, px] = 0.36; c.m[py - 1, px] = bk; c.l[py - 1, px] = 0.56
    hole = c.ellipse(24.5, 34, 1.8, 2.6); c.m[hole] = bk; c.l[hole] = 0.0        # a knot hole
    for gy in range(20, 52, 7):
        for k in range(4): c.step(20, gy + k, bk, 1)
    # moss beards hanging from the limbs: masses three or four wide, ragged at the foot, lit on the left
    for (x, y, wd, ln) in ((8, 21, 4, 11), (13, 25, 3, 8), (4, 15, 3, 7), (33, 21, 4, 12), (38, 17, 3, 9), (42, 13, 2, 6), (31, 40, 3, 6)):
        for j in range(wd):                                           # strands, each a pixel wide, joined at the top, ragged at the foot
            L = ln - (3 if j % 2 else 0) - (2 if j == wd - 1 else 0)
            for k in range(max(2, L)):
                c.m[y + k, x + j] = ms; c.l[y + k, x + j] = 0.90 if j == 0 else 0.74
        for j in range(wd): c.m[y, x + j] = ms; c.l[y, x + j] = 0.60
    shelf = c.poly([(26, 45), (31, 44), (32, 46), (27, 47)]); c.m[shelf] = fu; c.l[shelf] = 0.6; c.l[shelf & (yy == 44)] = 0.8   # a shelf fungus
    return finish(c, (23.5, 60.8, 12, 2.4), min_patch=3, steps={bk: ([0.10, 0.30, 0.48], 0), ms: ([0.66, 0.84], 5), pw: ([0.5], 2), fu: ([0.7], 2)})


def reeds_rush():
    """A clump of soft rush at the water's edge: dense straight stems, the tallest with a brown flower tuft partway up."""
    rows = [". . . . . . . o . . . . . . . .",
            ". . . . . o . o . . . . . . . .",
            ". . . . o L o L o . o . . . . .",
            ". . . . o G o G o o L o . . . .",
            ". . o . o G o G o o G o . . . .",
            ". o L o o G o G o o G o o . . .",
            ". o G o o G C c o o G o L o . .",
            ". o G o o G c G o o G o G o . .",
            ". . . G o G o G o o G o G o . .",
            ". . o G o G g G o G g o G o . .",
            ". . o G G g G G g G G G . . . .",
            ". . . o G g g G g g G g o . . .",
            ". . . o g g g g g g g g o . . .",
            ". . . o g g v v g g v o . . . .",
            ". . . . o o o o o o o . . . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('reed', 0), 'L': ('reed', 3), 'G': ('reed', 2), 'g': ('reed', 1), 'v': ('reed', 1), 'C': ('bark', 3), 'c': ('bark', 2)}
    return grid(rows, lg, (8, 14.5, 5.5, 1.4))


def lily():
    """A lily pad lying on still water, its notch to the front, with a pink lotus open on it."""
    rows = [". . . . o o o . . . . . . .",
            ". . . o P P p o . . . . . .",
            ". o o P W P P p o o o . . .",
            "o L L o P p p o G G g o . .",
            "o L G G o o o G G G g g o .",
            "o G G G G G G G g g g g o .",
            ". o G g g G g . o g g o . .",
            ". . o o g g o . . o o . . .",
            ". . . . o o . . . . . . . .",
            ". . . . . . . . . . . . . ."]
    lg = {'o': ('leaf', 0), 'L': ('leaf', 5), 'G': ('leaf', 4), 'g': ('leaf', 3), 'W': ('petal_white', 4), 'P': ('leaf_blossom', 4), 'p': ('leaf_blossom', 3)}
    return grid(rows, lg)


def bush_swamp():
    """A bog shrub: dark, ferny fronds springing from a clump, their tips lighter, lit from the top left. Mirefen and Sporehollow."""
    w, h = 28, 22; c = Canvas(w, h, PAL, 43); lf = c.material('leaf_dark'); fid = np.full((h, w), -1)
    base = c.ellipse(14, 16, 9, 4.5); c.sphere(base, lf, 12, 14, 10, 6, amb=0.15, k=0.6)
    fr = [((14, 17), (6, 10), (2, 13), 3.0, 0.62), ((14, 17), (22, 10), (26, 13), 3.0, 0.42), ((14, 17), (9, 4), (5, 4), 3.0, 0.70),
          ((14, 17), (19, 4), (23, 4), 3.0, 0.50), ((14, 17), (14, 2), (13, 1), 3.0, 0.66), ((14, 17), (4, 15), (1, 18), 2.5, 0.52),
          ((14, 17), (24, 15), (27, 18), 2.5, 0.36)]
    for k, (p0, p1, p2, wd, li) in enumerate(fr): frond(c, lf, fid, k, p0, p1, p2, wd, li, notch=3)
    layer_edges(c, fid, lf, -0.22)
    return finish(c, (14, 19.5, 11, 2.6), min_patch=3, steps={lf: ([0.36, 0.52, 0.70], 2)})


def rock_mud():
    """A swamp boulder: dark wet slate sunk in the mud, moss lying thick over its lit top and creeping down its face in tongues, mud
    splashed up round its foot."""
    w, h = 30, 24; c = Canvas(w, h, PAL, 47); st = c.material('slate'); ms = c.material('leaf_dark'); md = c.material('mud')
    yy, xx = np.mgrid[0:h, 0:w]
    top = [(4, 12), (8, 6), (14, 3), (21, 4), (25, 8), (21, 11), (12, 12)]
    front = [(2, 21), (3, 15), (4, 12), (12, 12), (21, 11), (21, 21)]
    side = [(21, 21), (21, 11), (25, 8), (28, 14), (27, 21)]
    facets(c, [(top, (-0.3, -0.92, 0.5)), (front, (-0.2, 0.2, 1.0)), (side, (0.95, 0.05, 0.4))], st)
    moss = c.poly(top) & ~c.poly([(17, 9), (21, 6), (24, 8), (20, 11)])                       # the top under moss, a patch of stone showing through
    for (x, y0, ln) in ((5, 12, 3), (8, 12, 5), (11, 12, 2), (15, 11, 4), (18, 11, 2), (22, 10, 4), (25, 9, 3)):     # tongues creeping down the face
        moss |= (xx == x) & (yy >= y0) & (yy < y0 + ln); moss |= (xx == x + 1) & (yy >= y0) & (yy < y0 + ln - 1)
    moss &= c.m >= 0
    c.m[moss] = ms; c.l[moss] = 0.62; c.l[moss & (yy <= 6)] = 0.80; c.l[moss & (yy >= 12)] = 0.48
    foot = c.poly([(2, 19), (28, 19), (27, 21), (3, 21)]) & (c.m >= 0); c.m[foot] = md; c.l[foot] = 0.4; c.l[foot & (yy == 19)] = 0.55
    return finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.40, 0.66], 1), ms: ([0.55, 0.74], 3), md: ([0.5], 2)}, lit_lighter=False)


# ================================================================ Sporehollow
def shroomtree(variant=0):
    """A giant mushroom of Sporehollow. 0: a broad rust-orange parasol with pale spots, its gills glowing cyan underneath; 1: a taller violet
    bell, its gills glowing lilac. Pale stalk with a ragged ring, a bulb at the foot, mycelium creeping out over the moss."""
    w, h = 48, 64; c = Canvas(w, h, PAL, 51 + variant)
    cap_r, gill_r = ('copper', 'magic_teal') if variant == 0 else ('cloth_purple', 'magic_violet')
    cp = c.material(cap_r); gl = c.material(gill_r); stl = c.material('fur_cream'); my = c.material('fur_cream')
    yy, xx = np.mgrid[0:h, 0:w]
    if variant == 0:
        sx0, sx1, s_top = 21, 27, 24; cap_c, cap_rx, cap_ry, cap_top, cap_bot = (24, 22), 22.5, 15, 7, 24
    else:
        sx0, sx1, s_top = 21, 27, 28; cap_c, cap_rx, cap_ry, cap_top, cap_bot = (24, 24), 17.5, 22, 3, 27
    # the stalk, a little wider at the foot, a bulb
    stalk = c.poly([(sx0, s_top), (sx1, s_top), (sx1 + 1, 55), (sx1 + 3, 59), (sx0 - 3, 59), (sx0 - 1, 55)])
    c.cylinder(stalk, stl, sx0 - 3, sx1 + 3, amb=0.28)
    bulb = c.ellipse(24, 58.5, 7.5, 3.2); c.sphere(bulb, stl, 21, 56, 8, 4, amb=0.25)
    ring = c.poly([(sx0 - 3, s_top + 6), (sx1 + 3, s_top + 6), (sx1 + 2, s_top + 9), (sx0 - 2, s_top + 9)])
    c.cylinder(ring, stl, sx0 - 3, sx1 + 3, amb=0.3, base=-0.05)
    for x in range(sx0 - 2, sx1 + 3, 2): c.step(x, s_top + 9, stl, 1)           # the ring's ragged hem
    # mycelium threads creeping out from the foot
    for (x0, x1, y) in ((16, 9, 60), (31, 39, 60), (18, 13, 61)):
        for (px, py) in line_pts(x0, y, x1, y + 1): c.m[py, px] = my; c.l[py, px] = 0.5
    # the cap: a dome (0 flatter), its underside of gills a band of glow
    capm = c.ellipse(cap_c[0], cap_c[1], cap_rx, cap_ry) & (yy < cap_bot)
    if variant == 0: capm &= ~c.ellipse(cap_c[0], cap_bot + 9, cap_rx - 2, 12)
    c.sphere(capm, cp, cap_c[0] - 6, cap_top + 4, cap_rx + 4, (cap_bot - cap_top) * 1.1, amb=0.18)
    gills = (c.ellipse(cap_c[0], cap_bot - 1, cap_rx - 1.5, 3.2) & (yy >= cap_bot - 1)) & ~capm
    c.m[gills] = gl; c.l[gills] = 0.62; c.l[gills & (yy >= cap_bot + 1)] = 0.40
    c.l[gills & (np.abs(xx - cap_c[0]) < 4)] = 0.30                               # where the stalk meets the gills, in shade
    # pale spots on the cap, big near the lit side
    spots = [(16, 12, 2.6, 1.8), (26, 9, 2.0, 1.4), (33, 14, 2.2, 1.6), (10, 18, 1.6, 1.2), (21, 17, 1.6, 1.1)] if variant == 0 else \
            [(18, 10, 2.4, 1.8), (27, 7, 1.8, 1.3), (30, 15, 2.2, 1.6), (14, 19, 1.6, 1.3), (22, 20, 1.5, 1.1)]
    for (sx, sy, rx, ry) in spots:
        m = c.ellipse(sx, sy, rx, ry) & capm; c.m[m] = stl; c.l[m] = 0.86; c.l[m & c.ellipse(sx + rx * 0.5, sy + ry * 0.5, rx * 0.7, ry * 0.6)] = 0.62
    return finish(c, (24, 61.0, 12, 2.6), steps={cp: ([0.36, 0.56, 0.78], 1), gl: ([0.5], 2), stl: ([0.40, 0.62], 2)})


def glowshrooms():
    """Glowcaps: a cluster of mushrooms with luminous cyan caps on pale stems, the biggest in front, its cap lit brightest on the left.
    Harvested for food; they give off a little light of their own."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . . . o o o o . . . . . . .",
            ". . . . o C C C c o . . . . . .",
            ". . o o C C C c c c o . o o . .",
            ". o C C c c c c c c o o C c o .",
            "o C C c c o o d d o o C c c d o",
            "o c c d o . o W w o . o d d o .",
            ". o o o W o o W w o . o w o . .",
            ". . . o W w o W w o . o w o . .",
            ". . . o W w o W w o o o w o . .",
            ". . . . o o W W w s o w s o . .",
            ". . . . . o o o o o o o o . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('magic_teal', 0), 'C': ('magic_teal', 4), 'c': ('magic_teal', 3), 'd': ('magic_teal', 1), 'W': ('fur_cream', 3), 'w': ('fur_cream', 2), 's': ('fur_cream', 1)}
    return grid(rows, lg, (8, 11.5, 5.5, 1.4))


def flower_glow():
    """Witchlight: pale bells that glow at dusk, three on arching stems over a rosette of leaves."""
    rows = [". . . . . . . . . . . .",
            ". . . . o o . . . . . .",
            ". . . o B b o . o o . .",
            ". . o B b b o o B b o .",
            ". o o b d o v o b d o .",
            "o B b o o v . . o o v .",
            "o b d o . v . . . v . .",
            ". o o v . v . . v . . .",
            ". . . . v v . v . . . .",
            ". . . G g v v g G . . .",
            ". . . . G g g G . . . .",
            ". . . . . . . . . . . ."]
    lg = {'o': ('magic_blue', 0), 'B': ('light_magic', 0), 'b': ('magic_teal', 3), 'd': ('magic_teal', 2), 'v': ('leaf_dark', 2), 'G': ('leaf_dark', 4), 'g': ('leaf_dark', 3)}
    return grid(rows, lg, (6, 10.5, 3.5, 1.2))



# ================================================================ camps: tents, banners, dungeon mouths
def tent_coast():
    """The harpooners' tent on the beach: a ridge tent of cream sailcloth with navy stripes, its front laced open on a dark inside, the far
    slope of the roof in shade, guy ropes pegged into the sand and a red pennant on the pole."""
    w, h = 44, 40; c = Canvas(w, h, PAL, 61); cv = c.material('cloth_white'); st = c.material('cloth_navy'); dk = c.material('ink')
    wd = c.material('wood'); pn = c.material('cloth_red')
    yy, xx = np.mgrid[0:h, 0:w]
    front = c.poly([(4, 37), (18, 9), (32, 37)]); side = c.poly([(18, 9), (33, 6), (42, 33), (32, 37)])
    c.face(side, cv, (0.85, -0.35, 0.4), amb=0.25); c.face(front, cv, (-0.35, -0.2, 0.9), amb=0.35)
    c.l[front & (xx > 18 + (yy - 9) * 0.0) & (yy > 14)] -= 0.08
    # stripes: across the front, and along the far slope
    for y0 in (20, 30):
        c.m[front & (yy >= y0) & (yy < y0 + 2)] = st
    sb = side & (((xx - 18) * 0.25 + yy - 9) % 9 < 2) & (yy > 10)
    c.m[sb] = st; c.l[sb] = 0.36
    door = c.poly([(13, 37), (18, 21), (23, 37)]); c.m[door] = dk; c.l[door] = 0.4
    flap = c.poly([(18, 21), (23, 37), (26, 37)]); c.m[flap] = cv; c.l[flap] = 0.62
    for (x0, y0, x1, y1) in ((18, 1, 18, 10),):                                     # the pole, and its pennant
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = wd; c.l[py, px] = 0.6
    pen = c.poly([(19, 1), (26, 3), (19, 5)]); c.m[pen] = pn; c.l[pen] = 0.7; c.l[pen & (yy >= 4)] = 0.45
    for (x0, y0, x1, y1) in ((10, 25, 1, 38), (38, 22, 43, 35)):                     # guy ropes to pegs
        for (px, py) in line_pts(x0, y0, x1, y1):
            if c.m[py, px] < 0: c.m[py, px] = wd; c.l[py, px] = 0.55
    return finish(c, (22, 37.5, 19, 2.8), steps={cv: ([0.45, 0.62, 0.80], 1), st: ([0.45], 1), dk: ([0.5], 1), wd: ([0.5], 1), pn: ([0.55], 2)})


def tent_swamp():
    """A fen hunters' hut: hides stitched over bent poles in a low dome, a cap of reed thatch on top with the pole ends crossing through
    it, a hide flap pinned back from a dark doorway, and a string of bones by the door."""
    w, h = 44, 40; c = Canvas(w, h, PAL, 63); hd = c.material('leather'); th = c.material('straw'); dk = c.material('ink'); pl = c.material('bark'); bn = c.material('fur_cream')
    yy, xx = np.mgrid[0:h, 0:w]
    dome = c.ellipse(22, 31, 20, 22) & (yy <= 37)
    c.sphere(dome, hd, 15, 20, 22, 20, amb=0.25)
    for (x0, y0, x1, y1) in ((12, 16, 9, 36), (22, 12, 22, 37), (32, 16, 35, 36)):    # seams between the hides
        for (px, py) in curve_pts([(x0, y0), ((x0 + x1) / 2 + (1 if x0 < 22 else -1), (y0 + y1) / 2), (x1, y1)]):
            if dome[py, px]: c.l[py, px] -= 0.2
    cap = c.ellipse(22, 15, 13, 7) & (yy <= 19)
    c.sphere(cap, th, 18, 10, 14, 8, amb=0.3)
    for x in range(10, 35, 3):                                                       # the thatch's hanging fringe
        for y in (19, 20):
            if dome[y, x]: c.m[y, x] = th; c.l[y, x] = 0.4
    for (x0, y0, x1, y1) in ((17, 10, 13, 3), (27, 10, 31, 3)):                       # pole ends crossing through the cap
        for (px, py) in line_pts(x0, y0, x1, y1): c.m[py, px] = pl; c.l[py, px] = 0.6
    door = c.ellipse(19, 34, 5, 8) & (yy <= 37); c.m[door] = dk; c.l[door] = 0.4
    flap = c.poly([(24, 27), (28, 30), (27, 37), (24, 37)]); c.m[flap] = hd; c.l[flap] = 0.7
    for (bx, by) in ((29, 26), (30, 29), (29, 32)):                                    # bones on a string
        c.m[by, bx] = bn; c.l[by, bx] = 0.8; c.m[by, bx + 1] = bn; c.l[by, bx + 1] = 0.6
    return finish(c, (22, 37.5, 20, 2.8), steps={hd: ([0.36, 0.54, 0.72], 1), th: ([0.42, 0.62], 1), dk: ([0.5], 1), pl: ([0.5], 2), bn: ([0.7], 2)})


def tent_fungal():
    """A spore-farmer's tent: walls of teal cloth under a roof that is a giant mushroom cap, violet with pale spots, its rim of gills
    glowing faintly; a dark doorway with the cloth tied back, and two small caps growing at its foot."""
    w, h = 52, 42; c = Canvas(w, h, PAL, 65); cp = c.material('cloth_purple'); gl = c.material('magic_violet'); cl = c.material('cloth_teal')
    dk = c.material('ink'); sp = c.material('fur_cream'); tl = c.material('magic_teal')
    yy, xx = np.mgrid[0:h, 0:w]
    wall = c.poly([(9, 22), (43, 22), (45, 39), (7, 39)]); c.cylinder(wall, cl, 7, 45, amb=0.3)
    for x in (17, 26, 35): c.l[wall & (xx == x)] -= 0.18                               # the cloth's folds
    cap = c.ellipse(26, 18, 25, 15) & (yy <= 22)
    c.sphere(cap, cp, 19, 8, 26, 16, amb=0.2)
    rim = c.ellipse(26, 22, 23, 2.6) & (yy >= 21) & ~cap; c.m[rim] = gl; c.l[rim] = 0.5
    for (sx, sy, rx, ry) in ((15, 11, 2.4, 1.6), (25, 7, 2.0, 1.4), (34, 12, 2.2, 1.5), (8, 17, 1.5, 1.2), (42, 17, 1.6, 1.2), (22, 15, 1.5, 1.1)):
        m = c.ellipse(sx, sy, rx, ry) & cap; c.m[m] = sp; c.l[m] = 0.85
    door = c.poly([(21, 39), (21, 30), (23, 27), (29, 27), (31, 30), (31, 39)]); c.m[door] = dk; c.l[door] = 0.4
    tie = c.poly([(31, 27), (34, 30), (33, 39), (31, 39)]); c.m[tie] = cl; c.l[tie] = 0.62
    for (x, y) in ((12, 37), (39, 36)):                                                # little caps at the foot
        m = c.ellipse(x, y, 2.2, 1.4); c.m[m] = tl; c.l[m] = 0.75; c.m[y + 1, x] = sp; c.l[y + 1, x] = 0.6; c.m[y + 2, x] = sp; c.l[y + 2, x] = 0.5
    return finish(c, (26, 39.5, 22, 2.8), steps={cp: ([0.34, 0.52, 0.74], 1), gl: ([0.5], 2), cl: ([0.40, 0.60], 1), dk: ([0.5], 1), sp: ([0.6], 2), tl: ([0.6], 3)})


ANCHOR = [". . W W W W . .", ". . W . . W . .", ". . W W W W . .", ". W W W W W W .", ". . . W W . . .", ". . . W W . . .", ". . . W W . . .", "W . . W W . . W", "W W . W W . W W", ". W W W W W W .", ". . W W W W . ."]
REEDS = [". W . . W . . .", ". W . . W . W .", ". W . . W . W .", ". W W . W . W .", ". . W . W W W .", ". . W W W W . .", ". . . W W . . .", ". . . . W . . .", ". . . . W . . .", ". . . . W . . .", ". . . . . . . ."]   # 0.92.0: three rushes bound at the foot (stepped strokes: no checkers)
SHROOM = [". . W W W W . .", ". W W W W W W .", "W W d W W d W W", "W W W W W W W W", ". . . W W . . .", ". . . W W . . .", ". . . W W . . .", ". . W W W W . .", ". . . . . . . .", ". . . . . . . .", ". . . . . . . ."]
def banner(cloth, emblem, ecol, trim):
    """A camp banner on a pole: a cross-bar with knobbed ends, the cloth hanging in two tails, a pale emblem on it, lit from the left."""
    w, h = 18, 42; c = Canvas(w, h, PAL, 67); wd = c.material('wood'); cl = c.material(cloth); tr = c.material(trim)
    yy, xx = np.mgrid[0:h, 0:w]
    pole = c.rect(3, 2, 5, 40); c.cylinder(pole, wd, 3, 5, amb=0.3)
    knob = c.ellipse(4, 2, 1.6, 1.6); c.m[knob] = tr; c.l[knob] = 0.8
    bar = c.rect(3, 6, 17, 8); c.m[bar] = wd; c.l[bar] = 0.66; c.l[bar & (yy == 7)] = 0.42
    cloth_m = c.poly([(6, 8), (16, 8), (16, 30), (13, 27), (11, 30), (9, 27), (6, 30)])
    c.fill(cloth_m, cl, 0.56); c.l[cloth_m & (xx <= 7)] = 0.74; c.l[cloth_m & (xx >= 15)] = 0.38
    c.l[cloth_m & ((xx == 11) | (xx == 12)) & (yy >= 9)] -= 0.08                       # a soft fold down the middle
    hem = cloth_m & (yy >= 9) & (yy <= 9); c.m[hem] = tr; c.l[hem] = 0.7
    em = [r.split() for r in emblem]; ec = PAL.col(*ecol)
    for j, row in enumerate(em):
        for i, ch in enumerate(row):
            if ch == 'W': c.put(7 + i, 12 + j, ec)
            elif ch == 'd': c.put(7 + i, 12 + j, PAL.darker(ec, 2))
    return finish(c, (4.5, 40.0, 4, 1.4), steps={wd: ([0.5], 1), cl: ([0.46, 0.66], 1), tr: ([0.6], 2)})


def mouth(kind):
    """The way down into a zone's dungeon, a dark opening in a mound of its own rock. coast: a sea cave in blue slate with wet steps going
    down, a smugglers' lantern on a bracket, a barrel and a coil of rope; swamp: a hole in a mud bank bound with roots, reeds at its feet,
    planks laid over the wet; fungal: a mound of dark rock grown over with moss, two great caps arching over the door and glowcaps beside it."""
    w, h = 76, 60; c = Canvas(w, h, PAL, 71); yy, xx = np.mgrid[0:h, 0:w]
    rock_r = {'coast': 'slate', 'swamp': 'mud', 'fungal': 'basalt'}[kind]
    rk = c.material(rock_r); dk = c.material('ink'); wd = c.material('wood')
    mound = c.ellipse(38, 44, 36, 34) & (yy <= 57)
    # the mound as boulders, lit from the top left
    bl = [(14, 40, 12, 10), (26, 26, 13, 11), (40, 20, 14, 11), (54, 27, 13, 11), (64, 41, 11, 10), (8, 52, 7, 6), (70, 52, 6, 6), (38, 33, 14, 9)]
    for (bx, by, rx, ry) in bl:
        m = c.ellipse(bx, by, rx, ry) & mound
        c.sphere(m, rk, bx - rx * 0.35, by - ry * 0.45, rx * 1.2, ry * 1.2, amb=0.18)
    arch = c.ellipse(38, 50, 12, 16) & (yy <= 57); c.m[arch] = dk; c.l[arch] = 0.10                # the opening
    rimm = (grow(arch, 1) & ~arch & mound); c.l[rimm & (yy < 46)] += 0.18                           # its lit lip
    for k, y in enumerate((55, 52, 49)):                                                             # steps going down into the dark: only their lit nosings show, dimmer as they go
        st = c.rect(30 + k * 2, y, 47 - k * 2, y + 1) & arch; c.m[st] = rk; c.l[st] = 0.52 - 0.14 * k
    if kind == 'coast':
        sa = c.material('salt'); lt = c.material('fire'); rp = c.material('straw')
        for (bx, by) in ((14, 46), (60, 47), (22, 35), (55, 38)):
            for (dx, dy, k) in ((0, 0, 3), (1, 0, 2), (0, 1, 1), (2, 1, 2)): c.step(bx + dx, by + dy, sa, k)
        for (px, py) in line_pts(52, 30, 58, 30): c.m[py, px] = wd; c.l[py, px] = 0.6                 # the lantern's bracket
        lan = c.rect(56, 31, 60, 36); c.m[lan] = wd; c.l[lan] = 0.4
        fl = c.rect(57, 32, 59, 35); c.m[fl] = lt; c.l[fl] = 0.95                                     # its flame, bright: it gives the light
        bar = c.ellipse(64, 53, 4, 4.5) & (yy <= 57); c.cylinder(bar, wd, 60, 68, amb=0.3)
        for y in (51, 55): c.l[bar & (yy == y)] -= 0.25
        coil = c.ellipse(11, 55, 4, 2.2); c.m[coil] = rp; c.l[coil] = 0.6; c.l[c.ellipse(11, 55, 1.6, 0.8)] = 0.3
        steps = {rk: ([0.30, 0.48, 0.66], 1), dk: ([0.5], 1), wd: ([0.36, 0.56], 1), sa: ([0.5], 2), lt: ([0.9], 4), rp: ([0.45], 2)}
    elif kind == 'swamp':
        rt = c.material('bark_pale'); rd = c.material('reed'); ms = c.material('grass_swamp')
        for (pts) in ([(20, 24), (28, 30), (30, 38)], [(56, 24), (48, 31), (47, 38)], [(8, 44), (14, 40), (24, 42)]):
            for (px, py) in curve_pts(pts):
                if mound[py, px]: c.m[py, px] = rt; c.l[py, px] = 0.62; c.m[py + 1, px] = rt; c.l[py + 1, px] = 0.36
        for (x, y) in ((22, 14), (40, 9), (56, 16), (12, 30), (66, 33)):                               # moss on the tops
            m = c.ellipse(x, y, 6, 2.6) & mound; c.m[m] = ms; c.l[m] = 0.66; c.l[m & (yy > y)] = 0.46
        for (x0, ht) in ((6, 10), (9, 13), (12, 9), (63, 11), (66, 14), (69, 9)):                     # reeds at its feet
            for y in range(57 - ht, 57): c.m[y, x0] = rd; c.l[y, x0] = 0.7 if y < 57 - ht + 3 else 0.5
        pk = c.rect(30, 56, 47, 58); c.m[pk] = wd; c.l[pk] = 0.6; c.l[pk & (yy == 57)] = 0.4
        steps = {rk: ([0.30, 0.48, 0.66], 1), dk: ([0.5], 1), wd: ([0.5], 1), rt: ([0.5], 1), rd: ([0.6], 2), ms: ([0.55], 4)}
    else:
        ms = c.material('moss_fungal'); cp = c.material('cloth_purple'); cp2 = c.material('copper'); gl = c.material('magic_teal'); stl = c.material('fur_cream')
        for (x, y, rx) in ((20, 17, 9), (40, 11, 10), (58, 19, 8), (10, 36, 6), (68, 38, 6)):        # moss over the mound's tops
            m = c.ellipse(x, y, rx, rx * 0.5) & mound; c.m[m] = ms; c.l[m] = 0.86; c.l[m & (yy > y + 1)] = 0.66
        for (sx, top, rx, ry, mat) in ((22, 22, 10, 6, cp), (54, 20, 11, 7, cp2)):                      # two great caps arching over the door
            stalk = c.rect(sx - 2, top + 3, sx + 2, 50); c.cylinder(stalk, stl, sx - 2, sx + 2, amb=0.3)
            cap = c.ellipse(sx, top + 2, rx, ry) & (yy <= top + 4); c.sphere(cap, mat, sx - rx * 0.4, top - 2, rx + 2, ry + 3, amb=0.2)
            g = c.ellipse(sx, top + 5, rx - 1.5, 1.6) & ~cap & (yy >= top + 4); c.m[g] = gl; c.l[g] = 0.6
            for (dx, dy) in ((-4, -1), (3, -2), (-1, 1)):
                m = c.ellipse(sx + dx, top + dy, 1.4, 1.0) & cap; c.m[m] = stl; c.l[m] = 0.86
        for (x, y) in ((28, 54), (31, 56), (47, 55), (50, 53)):                                       # glowcaps by the door: they give the light
            m = c.ellipse(x, y, 2.0, 1.3); c.m[m] = gl; c.l[m] = 0.9; c.m[y + 1, x] = stl; c.l[y + 1, x] = 0.6
        steps = {rk: ([0.30, 0.48, 0.66], 2), dk: ([0.5], 1), ms: ([0.75], 5), cp: ([0.36, 0.56], 1), cp2: ([0.36, 0.56], 1), gl: ([0.5, 0.8], 2), stl: ([0.45], 2)}
    return finish(c, (38, 57.5, 34, 3.0), steps=steps)


def shroom_lamp():
    """What lights the Mycelium Deeps: a cluster of tall glowcaps standing up from a root of mycelium, their caps luminous cyan and the
    biggest at the top, so a cave wall has a pool of cold light by it the way a camp has a torch."""
    w, h = 16, 32; c = Canvas(w, h, PAL, 73); stl = c.material('fur_cream'); gl = c.material('magic_teal'); ms = c.material('moss_fungal')
    yy, xx = np.mgrid[0:h, 0:w]
    base = c.ellipse(8, 28, 6, 2.6); c.m[base] = ms; c.l[base] = 0.62; c.l[base & (yy >= 29)] = 0.44
    for (x, top, cap_r) in ((8, 5, 4.2), (4, 15, 2.8), (12, 12, 3.0)):
        st_ = c.rect(x - 1 if x == 8 else x, top + 2, x + 1 if x == 8 else x + 1, 28); c.m[st_] = stl; c.l[st_] = 0.70; c.l[st_ & (xx > x)] = 0.46
        cap = c.ellipse(x, top + 1, cap_r, cap_r * 0.62) & (yy <= top + 2); c.m[cap] = gl; c.l[cap] = 0.86; c.l[cap & (xx > x + 1)] = 0.66
        g = c.ellipse(x, top + 2.6, cap_r - 1, 0.9) & ~cap & (yy >= top + 2); c.m[g] = gl; c.l[g] = 0.50
    return finish(c, (8, 29.5, 6, 1.6), steps={stl: ([0.55], 2), gl: ([0.6, 0.8], 2), ms: ([0.5], 4)})


def d_netrack():
    """A fisherman's drying rack by the lighthouse and the wreck: a net hung over a pole between two A-frame trestles, its mesh drawn on
    purpose, two floats knotted into it. The trestles and the pole are thin, so they are their own dark lines."""
    w, h = 26, 24; c = Canvas(w, h, PAL, 75); nt = c.material('cloth_brown'); ck = c.material('straw'); fl = c.material('cloth_red')
    yy, xx = np.mgrid[0:h, 0:w]
    netm = c.poly([(6, 5), (20, 5), (19, 15), (16, 18), (13, 16), (9, 18), (6, 15)])
    c.fill(netm, nt, 0.62); c.l[netm & (xx > 15)] = 0.46
    mesh = netm & (((xx + yy) % 3 == 0) | ((xx - yy) % 3 == 0)); c.l[mesh] -= 0.22             # the mesh: a pattern on purpose, inside the net
    for (fx_, fy_, mat_) in ((11, 8, fl), (17, 13, ck)):                                       # 0.92.0: floats knotted into it, a red one and a cork one (no fish: two pale
        flt = c.ellipse(fx_, fy_, 1.6, 1.4); c.m[flt] = mat_; c.l[flt] = 0.72                 # blobs side by side read as a pair of eyes)
    img = finish(c, (13, 21.5, 11, 2.2), steps={nt: ([0.40, 0.56], 1), ck: ([0.6], 2), fl: ([0.6], 2)})
    a = img.load(); wl = PAL.ramp('wood')
    for (x0, x1) in ((2, 7), (19, 24)):                                                       # the trestles: lit leg, shaded leg
        for (px, py) in line_pts(x0, 21, (x0 + x1) // 2, 3): a[px, py] = tuple(wl[1]) + (255,)
        for (px, py) in line_pts(x1, 21, (x0 + x1) // 2, 3): a[px, py] = tuple(wl[0]) + (255,)
    for x in range(1, 26): a[x, 3] = tuple(wl[1]) + (255,); a[x, 4] = tuple(wl[0]) + (255,)  # the pole across them
    return img

# ================================================================ the pieces and where they go
NEW = {   # new cells in the world-2 band: key -> (template entry for its flags, extra fields)
    'tree_palm1': ('tree_palm0', {}), 'tree_willow1': ('tree_willow0', {}), 'tree_snag0': ('tree_dead0', {}), 'reeds_rush': ('reeds', {}),
    'shroom_lamp': ('lantern_post', {'light': 'glowshroom'}),
}
PIECES = {
    'tree_palm0': lambda: palm(0), 'tree_palm1': lambda: palm(1), 'driftwood': driftwood, 'shell': shell, 'seagrass': seagrass,
    'bush_sea': bush_sea, 'rock_beach': rock_beach, 'crop_coconut': crop_coconut, 'rowboat': rowboat,
    'tree_willow0': lambda: willow(0), 'tree_willow1': lambda: willow(1), 'tree_snag0': snag, 'reeds_rush': reeds_rush, 'lily': lily,
    'bush_swamp': bush_swamp, 'rock_mud': rock_mud,
    'tree_shroomtree0': lambda: shroomtree(0), 'tree_shroomtree1': lambda: shroomtree(1), 'glowshrooms': glowshrooms, 'flower_glow': flower_glow,
    'tent_coast': tent_coast, 'tent_swamp': tent_swamp, 'tent_fungal': tent_fungal,
    'banner_coast': lambda: banner('cloth_navy', ANCHOR, ('cloth_white', 3), 'brass'), 'banner_swamp': lambda: banner('cloth_green', REEDS, ('cloth_yellow', 3), 'bark_pale'),
    'banner_fungal': lambda: banner('cloth_purple', SHROOM, ('fur_cream', 3), 'magic_teal'),
    'mouth_coast': lambda: mouth('coast'), 'mouth_swamp': lambda: mouth('swamp'), 'mouth_fungal': lambda: mouth('fungal'),
    'shroom_lamp': shroom_lamp, 'd_netrack': d_netrack,
}
LIGHTS = {'tree_shroomtree0': 'glowshroom', 'tree_shroomtree1': 'magic'}      # atlas "light" fields: what each glows with
GROUND_OF = {'tree_palm0': 'sand', 'tree_palm1': 'sand', 'driftwood': 'sand', 'shell': 'sand', 'seagrass': 'sand', 'bush_sea': 'sand', 'rock_beach': 'sand',
             'crop_coconut': 'sand', 'rowboat': 'sand', 'lily': 'water'}


def ground_col(k):
    g = GROUND_OF.get(k)
    if g == 'sand': return PAL.col('sand', 4)
    if g == 'water': return PAL.col('water', 4)
    if k.startswith(('tree_shroom', 'glow', 'flower_glow')): return PAL.col('moss_fungal', 4)
    return PAL.col('grass_swamp', 4)


def band_layout():
    """Where each new cell of this generator goes in the band (a fixed order, so the same place every run)."""
    b = Band(0, BAND_Y)
    sizes = {k: PIECES[k]().size for k in NEW}
    for k in NEW: b.place(k, *sizes[k])
    return b


def install(only=None):
    atlas = open_atlas(ATLAS_PATH)
    props = load_props(); items = []; before = Image.open('/home/claude/ag/base94/tcg-tamer/' + ATLAS_PATH).convert('RGBA') if os.path.exists('/home/claude/ag/base94/tcg-tamer/' + ATLAS_PATH) else None
    band = band_layout(); atlas = open_atlas(ATLAS_PATH, band.bottom() + 1)
    pairs = []
    for k, fn in PIECES.items():
        if only and k not in only: continue
        im = fn()
        if k in NEW:
            x, y = band.places[k]; tmpl, extra = NEW[k]
            props[k] = prop_entry(props.get(k) or PROPS[tmpl], x, y, im, **extra)
        m = props[k]
        assert im.size == (m['w'], m['h']), (k, im.size, (m['w'], m['h']))
        put_cell(atlas, im, m['x'], m['y'])
        if k in LIGHTS: m['light'] = LIGHTS[k]
        check(k, im)
        old = None
        if before is not None and k in PROPS and k not in NEW:
            o = PROPS[k]; old = before.crop((o['x'], o['y'], o['x'] + o['w'], o['y'] + o['h']))
        pairs.append((k, old, im))
    atlas.save(P(ATLAS_PATH)); save_props(props)
    for grp, keys in (('coast', ['tree_palm0', 'tree_palm1', 'driftwood', 'shell', 'seagrass', 'bush_sea', 'rock_beach', 'crop_coconut', 'rowboat', 'd_netrack']),
                      ('swamp', ['tree_willow0', 'tree_willow1', 'tree_snag0', 'reeds_rush', 'lily', 'bush_swamp', 'rock_mud']),
                      ('fungal', ['tree_shroomtree0', 'tree_shroomtree1', 'glowshrooms', 'flower_glow', 'shroom_lamp']),
                      ('camps', ['tent_coast', 'tent_swamp', 'tent_fungal', 'banner_coast', 'banner_swamp', 'banner_fungal', 'mouth_coast', 'mouth_swamp', 'mouth_fungal'])):
        sel = [p for p in pairs if p[0] in keys]
        if sel: sheet_pair(sel, os.path.join(PREVIEW, 'w2_props_%s.png' % grp), scale=4, cols=3, bg=ground_col(sel[0][0]), title='%s: before | after, 4x' % grp)
    return pairs


if __name__ == '__main__':
    install(sys.argv[1:] or None)
