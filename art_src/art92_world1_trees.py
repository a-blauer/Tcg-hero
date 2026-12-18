# 0.92.0: the trees of region 1 (world1), redrawn to the art guide: Thornwood's dark oaks and pines, Emberleaf Vale's orange oak, red maples and
# golden birch. Each keeps its cell (60 x 80, the pines 46 x 82). Light from the top left; a crown is leaf lobes lit as one ball (kit foliage),
# the trunk a cylinder with hand-placed grooves and knots; a 1 px selective outline; a soft contact shadow. The crown stays above the wind's cut
# (22 px over the foot) so it sways in one piece over a still trunk.  Run from art_src:  python3 art92_world1_trees.py [names...]
from art92_world1_common import *

LEAF7 = [0.30, 0.47, 0.64, 0.82, 0.99]            # 7-step foliage ramps (leaf, leaf_dark): lit side steps 4-5, step 6 only at the brightest
LEAF6 = ([0.36, 0.56, 0.78, 1.02], 1)             # 6-step (leaf_autumn): its palest step only as glints
LEAF5 = ([0.34, 0.58, 0.90], 1)                   # 5-step (leaf_red, leaf_gold): the lightest step only where the light is strongest
DARK7 = [0.34, 0.54, 0.74, 0.94, 1.10]            # Thornwood's dark crowns: deep, the palest step only as hand-placed glints
GOLD5 = ([0.42, 0.70, 1.05], 1)                   # the birch: amber in its shade, its palest gold only as glints
def MAPLE(): return [PAL.col('leaf_red', 0), PAL.col('leaf_red', 1), PAL.col('leaf_red', 2), PAL.col('leaf_red', 3), PAL.col('leaf_autumn', 4)]      # red, lit to orange (not pink)

def trunk(c, mat, x0, x1, top, bottom, flare=3, roots=()):
    """A trunk lit across its width, widening into a root flare at the foot; roots: [(x_end, dy)] short runners along the ground, each a low
    hump two pixels high that tapers out (lit on its top, in shade on its far side)."""
    body = c.poly([(x0, top), (x1, top), (x1 + 1, bottom - 5), (x1 + flare, bottom), (x0 - flare, bottom), (x0 - 1, bottom - 5)])
    c.cylinder(body, mat, x0 - flare, x1 + flare, amb=0.22)
    for (xe, dy) in roots:
        left = xe < x0; xs = x0 - flare + 1 if left else x1 + flare - 1
        pts = [(xs, bottom - 3), (xe, bottom - 1 + dy), (xe, bottom + dy), (xs, bottom)] if left else [(xs, bottom - 3), (xs, bottom), (xe, bottom + dy), (xe, bottom - 1 + dy)]
        m = c.poly(pts) & (c.m < 0); c.face(m, mat, (-0.5 if left else 0.7, -0.45, 0.6), amb=0.16)
    return body

def grooves(c, mat, xs, top, bottom, k=-0.24, seed=0):
    """Bark: a few dark vertical grooves that wander a pixel now and then (never noise)."""
    for n, gx in enumerate(xs):
        for gy in range(top, bottom):
            xx = gx + (1 if ((gy + seed) // 7 + n) % 3 == 0 else 0)
            if 0 <= xx < c.w and c.m[gy, xx] == mat: c.l[gy, xx] += k

def knot(c, mat, x, y):
    c.step(x, y, mat, 1); c.step(x + 1, y, mat, 1); c.step(x, y - 1, mat, 3)

def glints(c, mat, lobes, center, n=6, step=-1):
    """Small 3-pixel leaf shapes on the lit upper left of the front lobes, a step lighter than where they sit."""
    pts = [(int(lx - rx * 0.35), int(ly - ry * 0.45)) for (lx, ly, rx, ry) in lobes if lx <= center[0] + 4 and ly <= center[1] + 2]
    for (gx, gy) in pts[:n]:
        for (dx, dy) in ((0, 0), (1, 0), (0, 1)):
            if 0 <= gx + dx < c.w and 0 <= gy + dy < c.h and c.m[gy + dy, gx + dx] == mat: c.step(gx + dx, gy + dy, mat, step)

def gaps(c, mat, bark, spots):
    """Dark gaps in a crown where a branch shows through: a short branch line in the deepest leaf shade."""
    for (x0, y0, x1, y1) in spots:
        for (px, py) in line_pts(x0, y0, x1, y1):
            if c.m[py, px] == mat: c.m[py, px] = bark; c.l[py, px] = 0.28

def lower(lobes, dy): return [(x, y + dy, rx, ry) for (x, y, rx, ry) in lobes]

def broadleaf(seed, lobes, center, radius, leaf, bark, cuts, w=60, h=80, trunk_x=(26, 34), trunk_top=52, roots=(), branches=(), rim=0.22,
              n_glint=6, moss=None, extra=None, shadow_r=13.0):
    c = Canvas(w, h, PAL, seed); b = c.material(bark); lf = c.material(leaf)
    trunk(c, b, trunk_x[0], trunk_x[1], trunk_top, h - 3, roots=roots)
    for (bx0, by0, bx1, by1) in branches:                                  # branches reaching up into the crown, seen in its gaps
        for (px, py) in line_pts(bx0, by0, bx1, by1):
            for dx in (0, 1): c.m[py, px + dx] = b; c.l[py, px + dx] = 0.45 if dx == 0 else 0.3
    foliage(c, lobes, lf, center, radius, rim=rim)
    c.add(c.rect(0, trunk_top, w, trunk_top + 6) & (c.m == b), -0.30)    # the crown's shade on the top of the trunk
    grooves(c, b, (trunk_x[0] + 2, trunk_x[1] - 2), trunk_top + 6, h - 6, seed=seed)
    knot(c, b, trunk_x[0] + 3, trunk_top + 13)
    glints(c, lf, lobes, center, n_glint)
    if moss is not None:                                                   # moss on the shaded foot of the trunk
        mo = c.material(moss[0])
        for (x, y, s) in moss[1]: c.step(x, y, mo, s)
    if extra: extra(c, b, lf)
    return finish(c, (w / 2.0, h - 3.0, shadow_r, 3.2), steps={lf: cuts, b: ([0.36, 0.58, 0.80], 1)})

# ---------------------------------------------------------------- Thornwood: dark oaks (deep blue-green crowns, near-black bark, moss at the foot)
def tree_darkoak0():
    lobes = [(30, 10, 14, 9), (16, 16, 11, 9), (44, 15, 12, 9), (8, 27, 8, 8), (52, 26, 7, 8), (22, 24, 13, 10), (39, 24, 13, 10),
             (12, 36, 10, 8), (48, 36, 10, 8), (30, 33, 15, 10), (20, 43, 11, 6), (40, 43, 11, 6)]
    moss = ('leaf_dark', [(x, y, 3 if y < 72 else 2) for (x, y) in ((25, 69), (25, 70), (24, 71), (25, 71), (24, 72), (23, 72), (22, 73), (23, 73), (24, 73), (21, 74), (22, 74), (20, 75), (21, 75))])
    return broadleaf(41, lower(lobes, 6), (30, 31), (28, 24), 'leaf_dark', 'bark_dark', DARK7, trunk_x=(25, 35), trunk_top=51,
                     roots=((20, 0), (40, 0)), branches=[(28, 51, 20, 41), (32, 51, 41, 40)], moss=moss, shadow_r=14.0)

def tree_darkoak1():
    lobes = [(27, 9, 12, 8), (40, 12, 11, 9), (15, 19, 10, 9), (47, 23, 9, 9), (28, 21, 13, 10), (9, 31, 8, 7), (41, 32, 12, 9),
             (19, 36, 11, 8), (33, 41, 12, 7), (49, 37, 7, 6), (13, 41, 7, 5)]
    moss = ('leaf_dark', [(x, y, 3 if y < 73 else 2) for (x, y) in ((26, 70), (26, 71), (25, 72), (26, 72), (24, 73), (25, 73), (23, 74), (24, 74), (22, 75), (23, 75))])
    def stub(c, b, lf):                                                    # a broken-off branch stub on the trunk's left, lit on its top
        for (x, y, s) in ((24, 61, 3), (23, 61, 3), (22, 61, 2), (22, 62, 1), (23, 62, 1)): c.step(x, y, b, s)
    return broadleaf(43, lower(lobes, 7), (29, 32), (27, 23), 'leaf_dark', 'bark_dark', DARK7, trunk_x=(26, 34), trunk_top=53,
                     roots=((20, 0), (40, 0)), branches=[(29, 53, 21, 44), (31, 53, 37, 42)], moss=moss, extra=stub)

# ---------------------------------------------------------------- Thornwood: pines (tiers of drooping boughs over a short red-brown trunk)
def pine(seed, tiers, w=46, h=82, leaf='leaf_dark', trunk_x=(20, 26), trunk_top=54, period=5.0):
    """tiers: [(top_y, bottom_y, half_width, cx_shift)] from the crown down. Each tier is a skirt of boughs: a cone lit from the top left,
    its top in the shade of the tier above, its lower edge drooping in tips (a scallop every 5 px) with a dark underside, and two lit bough
    tips on its sunny side."""
    c = Canvas(w, h, PAL, seed); b = c.material('bark'); lf = c.material(leaf)
    trunk(c, b, trunk_x[0], trunk_x[1], trunk_top, h - 3, flare=2, roots=((trunk_x[0] - 4, 0), (trunk_x[1] + 4, 0)))
    for gy in range(trunk_top + 5, h - 6, 6): knot(c, b, trunk_x[1] - 2, gy) if (gy // 6) % 2 else None      # a pine's bark: a few scale marks, not grooves
    cx0 = w / 2.0; tier = np.full((h, w), -1)
    yy, xx = np.mgrid[0:h, 0:w]; X = xx + 0.5; Y = yy + 0.5
    for k, (ty, by, hw, sh) in enumerate(tiers):
        cx = cx0 + sh
        t = np.clip((Y - ty) / max(1.0, by - ty), 0, 1)
        half = 1.0 + (hw - 1.0) * (t ** 0.8)
        sc = 1.7 * (0.5 - 0.5 * np.cos((X - cx) * 2 * math.pi / period + 1.3 * k)) + 1.5 * (np.abs(X - cx) / max(1.0, hw)) ** 2
        inside = (np.abs(X - cx) <= half) & (Y >= ty) & (Y <= by + sc)
        nx = np.clip((X - cx) / np.maximum(half, 1.0), -1, 1); nz = np.sqrt(np.clip(1 - nx * nx, 0, 1)) * 0.9
        n = np.stack([nx, np.full_like(nx, -0.7), nz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        lit = 0.10 + 0.74 * np.clip(n @ LIGHT, 0, 1)
        lit = lit - 0.10 * np.clip((Y - (by + sc - 1.2)) / 1.0, 0, 1)    # the drooping tips' underside
        if k > 0:                                                          # the tier above shades this one's top
            pby = tiers[k - 1][1]; lit = lit - 0.34 * np.clip((pby + 4.5 - Y) / 4.0, 0, 1)
        m = inside & (c.m != lf)
        c.m[m] = lf; c.l[m] = lit[m]; tier[m] = k
    # where a tier's drooping edge lies over the tier below, a dark line: the shadow right under the boughs (an inner line in the darker part)
    under = (tier[1:, :] > tier[:-1, :]) & (tier[:-1, :] >= 0)
    edge = np.zeros_like(under, shape=(h, w)); edge[1:, :] = under
    edge2 = np.zeros_like(edge); edge2[1:, :] = edge[:-1, :]; edge2 &= (c.m == lf)        # two rows deep, so the line reads as shade, not a scratch
    c.l[edge | edge2] = 0.20
    return finish(c, (w / 2.0, h - 3.0, 11.0, 2.8), steps={lf: ([0.10, 0.40, 0.60, 0.80, 1.2], 1), b: ([0.36, 0.58, 0.80], 1)})

def tree_pine0():
    return pine(51, [(2, 13, 5, 0), (8, 23, 9, 0), (15, 33, 13, 0), (23, 43, 17, 0), (31, 53, 21, 0)])

def tree_pine1():
    return pine(53, [(3, 15, 5, 0), (10, 26, 10, 0), (18, 36, 14, 1), (26, 45, 17, 0), (35, 53, 19, -1)], period=6.0)

# ---------------------------------------------------------------- Emberleaf Vale: an orange oak, two red maples, a golden birch
def tree_autumn0():
    lobes = [(30, 12, 13, 9), (18, 18, 11, 9), (42, 18, 11, 9), (10, 29, 8, 8), (50, 29, 8, 8), (24, 26, 12, 10), (37, 26, 12, 10),
             (15, 39, 10, 7), (45, 39, 10, 7), (30, 40, 13, 8)]
    return broadleaf(61, lower(lobes, 6), (30, 32), (27, 24), 'leaf_autumn', 'bark', LEAF6, trunk_x=(26, 34), trunk_top=52,
                     roots=((20, 0), (40, 0)), branches=[(29, 52, 22, 42), (31, 52, 39, 43)])

def maple(seed, lobes, center, radius, tx=(26, 34), top=52, branches=(), extra=None, rim=0.26):
    return broadleaf(seed, lobes, center, radius, MAPLE(), 'bark', LEAF5, trunk_x=tx, trunk_top=top, roots=((tx[0] - 6, 0), (tx[1] + 6, 0)),
                     branches=branches, rim=rim, extra=extra)

def tree_maple0():
    """A red maple: a broad crown of many small lobes (its edge finely scalloped), wider than it is tall, lit to orange on its sunny side."""
    lobes = [(30, 10, 9, 6), (19, 13, 8, 6), (41, 13, 8, 6), (10, 20, 7, 6), (50, 20, 7, 6), (24, 19, 10, 8), (37, 19, 10, 8),
             (6, 29, 6, 6), (54, 29, 6, 6), (16, 28, 10, 8), (44, 28, 10, 8), (30, 27, 11, 8), (11, 37, 8, 6), (49, 37, 8, 6),
             (23, 37, 10, 7), (37, 37, 10, 7), (30, 43, 10, 5)]
    return maple(71, lower(lobes, 5), (30, 29), (28, 22), tx=(27, 33), branches=[(29, 52, 21, 41), (31, 52, 40, 41)])

def tree_maple1():
    """The other maple: a taller crown that leans a little east, with a lit lobe on its crown already turned to orange."""
    lobes = [(31, 7, 8, 6), (22, 12, 8, 6), (40, 12, 8, 6), (15, 19, 8, 7), (47, 20, 7, 6), (29, 17, 11, 8), (10, 28, 6, 6),
             (40, 26, 10, 8), (20, 28, 10, 8), (51, 30, 6, 6), (31, 31, 11, 8), (13, 37, 8, 6), (45, 38, 9, 6), (26, 41, 10, 6), (38, 43, 8, 4)]
    def turned(c, b, lf):
        au = c.material('leaf_autumn'); m = c.ellipse(24, 15, 6, 4) & (c.m == lf) & (c.l > 0.55)
        c.m[m] = au; c.l[m] = 0.40 + 0.25 * (c.l[m] - 0.55) / 0.45
    return maple(73, lower(lobes, 6), (30, 30), (26, 24), tx=(26, 34), top=53, branches=[(29, 53, 21, 44), (31, 53, 38, 42)], extra=turned)

def tree_gold0():
    """The Goldwood's birch: a tall oval crown of golden lobes over a slim pale trunk banded with dark marks."""
    lobes = [(30, 8, 9, 7), (21, 14, 9, 8), (39, 14, 9, 8), (30, 20, 11, 9), (15, 25, 7, 8), (45, 25, 7, 8), (23, 31, 10, 9), (37, 31, 10, 9),
             (30, 38, 11, 8), (19, 40, 7, 5), (41, 40, 7, 5)]
    def marks(c, b, lf):                                                   # birch bark: short dark dashes across the pale trunk
        dk = c.material('bark_dark')
        for (x0, y, n) in ((27, 57, 3), (30, 61, 2), (27, 65, 2), (29, 69, 3), (27, 73, 2), (31, 58, 2), (31, 66, 2)):
            for i in range(n):
                if c.m[y, x0 + i] == b: c.m[y, x0 + i] = dk; c.l[y, x0 + i] = 0.35
    return broadleaf(81, lower(lobes, 6), (30, 27), (24, 25), 'leaf_gold', 'bark_pale', GOLD5, trunk_x=(27, 33), trunk_top=50,
                     roots=((23, 0), (37, 0)), branches=[(29, 50, 23, 40), (31, 50, 37, 39)], extra=marks, rim=0.24, n_glint=0)

PIECES = {'tree_darkoak0': tree_darkoak0, 'tree_darkoak1': tree_darkoak1, 'tree_pine0': tree_pine0, 'tree_pine1': tree_pine1,
          'tree_autumn0': tree_autumn0, 'tree_maple0': tree_maple0, 'tree_maple1': tree_maple1, 'tree_gold0': tree_gold0}

def build(only=None):
    out = {}
    for k, fn in PIECES.items():
        if only and k not in only: continue
        out[k] = fn()
    return out

def install(only=None):
    imgs = build(only); props = load_json('data/props.json')
    for k, im in imgs.items(): paste_cell(k, im, props)
    save_atlas()
    return imgs

if __name__ == '__main__':
    only = sys.argv[1:] or None
    imgs = install(only) if os.environ.get('W1_NO_INSTALL', '') != '1' else build(only)
    report_all(list(imgs.items()))
    grounds = {'tree_darkoak0': 'grass_forest', 'tree_darkoak1': 'grass_forest', 'tree_pine0': 'grass_forest', 'tree_pine1': 'grass_forest'}
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'trees_forest.png'), scale=4, cols=4, bg=PAL.col('grass_forest', 4))
    sheet(list(imgs.items()), os.path.join(PREVIEW, 'trees_autumn.png'), scale=4, cols=4, bg=PAL.col('grass_autumn', 4))
