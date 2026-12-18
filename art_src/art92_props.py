# 0.92.0: Greenmeadow's standing things, redrawn to the art guide with the shared kit: two oaks and a blossom tree, a bush and a berry
# bush, four kinds of flower, a tall tuft of grass, a plain rock, the iron ore node and a wheat crop. Each keeps its atlas cell (place and
# size in data/props.json), so nothing in the game moves. Light from the top left, 4-5 tones per material, a 1 px selective outline in
# a dark step of the part's own colour, and a soft contact shadow where it meets the ground. Run from art_src:  python3 art92_props.py
import math, random
import numpy as np
from art92_common import *

PROPS = load_json('data/props.json')
ATLAS = P('assets/world/props.png')

LEAF_CUTS = [0.30, 0.47, 0.64, 0.82, 0.99]      # foliage (7-step ramps): the lit side is steps 4-5; step 6 only where the light is strongest
def finish(c, shadow=None, margin=1, steps=None):
    """Render, outline, and lay a contact shadow (cx, cy, rx, ry) under it."""
    img = outline(c.render(steps=steps), PAL)
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img

# ---------------------------------------------------------------- trees
def trunk(c, mat, x0, x1, top, bottom, flare=3):
    """A trunk lit across its width, widening into roots at the foot."""
    cx = (x0 + x1) / 2.0
    body = c.poly([(x0, top), (x1, top), (x1 + 1, bottom - 4), (x1 + flare, bottom), (x0 - flare, bottom), (x0 - 1, bottom - 4)])
    c.cylinder(body, mat, x0 - flare, x1 + flare, amb=0.22)
    return body

def oak(seed, lobes, center, radius, leaf='leaf', bark='bark', w=60, h=80, trunk_x=(26, 34), trunk_top=44, petals=False, branches=(), rim=0.20):
    c = Canvas(w, h, PAL, seed); b = c.material(bark); lf = c.material(leaf)
    trunk(c, b, trunk_x[0], trunk_x[1], trunk_top, h - 3)
    for (bx0, by0, bx1, by1) in branches:                                   # branches reaching up into the crown, seen in its gaps
        for (px, py) in line_pts(bx0, by0, bx1, by1):
            for dx in (0, 1): c.m[py, px + dx] = b; c.l[py, px + dx] = 0.45 if dx == 0 else 0.3
    can = foliage(c, lobes, lf, center, radius, rim=rim)
    c.add(c.rect(0, trunk_top, w, trunk_top + 6) & (c.m == b), -0.28)       # the crown's shadow on the top of the trunk
    r = random.Random(seed)
    # hand-placed bark: two dark grooves and a knot
    for k, gx in enumerate((trunk_x[0] + 2, trunk_x[1] - 2)):
        for gy in range(trunk_top + 5 + k * 3, h - 6):
            xx = gx + (1 if (gy // 6 + k) % 3 == 0 else 0)
            if c.m[gy, xx] == b: c.l[gy, xx] -= 0.24
    kx, ky = trunk_x[0] + 3, trunk_top + 14; c.step(kx, ky, b, 1); c.step(kx + 1, ky, b, 2)
    # leaf glints on the lit upper left: small 2-3 px leaf shapes, a step lighter than the light they sit in
    lit_side = [(int(lx - rx * 0.35), int(ly - ry * 0.45)) for (lx, ly, rx, ry) in lobes if lx <= center[0] + 4 and ly <= center[1] + 2]
    for (gx, gy) in lit_side[:6]:
        for (dx, dy) in ((0, 0), (1, 0), (0, 1)):
            if 0 <= gx + dx < w and 0 <= gy + dy < h and c.m[gy + dy, gx + dx] == lf: c.step(gx + dx, gy + dy, lf, -1)
    if petals:                                                              # blossom: pale petals on the lit side
        pr = PAL.ramp('petal_white')
        for (gx, gy) in lit_side[:2]:
            if 0 <= gx + 2 < w and c.m[gy + 2, gx + 2] == lf: c.put(gx + 2, gy + 2, pr[3]); c.put(gx + 3, gy + 2, pr[3])
    img = finish(c, (w / 2.0, h - 3.0, 13.0, 3.2), steps={lf: LEAF_CUTS})
    return img                                                              # 0.92.0: no fallen petals at the foot: loose pixels read as stray bits

def _lower(lobes, dy): return [(x, y + dy, rx, ry) for (x, y, rx, ry) in lobes]
def tree_oak0():
    lobes = [(30, 13, 13, 10), (18, 19, 11, 9), (42, 19, 11, 9), (10, 30, 8, 8), (50, 30, 8, 8), (23, 27, 12, 10), (38, 27, 12, 10),
             (15, 40, 10, 7), (45, 40, 10, 7), (30, 41, 13, 8)]
    return oak(3, _lower(lobes, 6), (30, 33), (27, 24), trunk_top=52, branches=[(29, 52, 22, 42), (31, 52, 39, 43)])
def tree_oak1():
    lobes = [(27, 12, 12, 9), (39, 15, 11, 9), (16, 21, 10, 9), (47, 25, 9, 9), (28, 24, 13, 10), (10, 33, 8, 7), (40, 33, 12, 9),
             (20, 38, 11, 8), (33, 42, 12, 7), (49, 38, 7, 6)]
    return oak(5, _lower(lobes, 7), (29, 34), (27, 23), trunk_x=(25, 33), trunk_top=53, branches=[(28, 53, 20, 44), (30, 53, 36, 42)])
def tree_blossom0():
    lobes = [(30, 15, 14, 10), (17, 22, 11, 9), (43, 22, 11, 9), (12, 33, 9, 7), (48, 33, 9, 7), (30, 30, 16, 11), (22, 40, 11, 6), (38, 40, 11, 6)]
    return oak(7, _lower(lobes, 7), (30, 34), (26, 22), leaf="leaf_blossom", bark="bark_dark", petals=True, branches=[(29, 52, 22, 43), (31, 52, 38, 43)], rim=0.10)

# ---------------------------------------------------------------- bushes
def bush(berries=False, seed=11):
    w, h = 28, 22; c = Canvas(w, h, PAL, seed); lf = c.material('leaf')
    lobes = [(14, 6, 6, 4.5), (7.5, 9, 5, 5), (20.5, 9, 5, 5), (10, 14, 6.5, 5), (18, 14, 6.5, 5), (5, 15, 3, 3.5), (23, 15, 3, 3.5)]
    foliage(c, lobes, lf, (14, 11), (13, 10), rim=0.30)
    for (lx, ly, rx, ry) in lobes[:5]:                                   # on each lobe: a lit sprig of leaves top left, a dark gap bottom right
        gx, gy = int(lx - rx * 0.45), int(ly - ry * 0.45)
        for (dx, dy) in ((0, 0), (1, 0), (1, -1)):
            if c.m[gy + dy, gx + dx] == lf: c.step(gx + dx, gy + dy, lf, 5)
        pass
    if berries:
        br = c.material('berry')
        for (bx, by) in ((8, 11), (15, 9), (19, 14), (11, 15)):
            c.step(bx, by, br, 4); c.step(bx + 1, by, br, 3); c.step(bx, by + 1, br, 3); c.step(bx + 1, by + 1, br, 3)
    return finish(c, (14, 19.5, 11, 2.6), steps={lf: ([0.36, 0.56, 0.80], 2)})

# ---------------------------------------------------------------- small plants: drawn pixel by pixel (too small for shading by shape)
def grid(rows, legend, shadow=None):
    """A sprite from a picture in characters: each character is a palette colour from `legend` ({'r': ('petal_red', 3)}), '.' is empty.
    Thin stems are their own outline (a dark stalk is not outlined again); everything else is drawn with its outline in the picture."""
    h = len(rows); w = len(rows[0].split()); im = Image.new('RGBA', (w, h)); a = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row.split()):
            if ch != '.': a[x, y] = tuple(PAL.col(*legend[ch])) + (255,)
    if shadow: im = contact_shadow(im, *shadow, pal=PAL)
    return im

STEM = {'v': ('leaf', 1), 'g': ('leaf', 2), 'G': ('leaf', 4), 'L': ('leaf', 5)}
def flower(kind, seed=0):
    if kind == 'r':                                          # two poppies and a bud: red cups, a dark heart, lit on the left
        rows = [". . . . . . . . . . . .",
                ". . . . . . o o o . . .",
                ". . o o o . o R r o . .",
                ". o R r r o o r k d o .",
                ". o r k d o . o d d o .",
                ". . o d o . . . v o . .",
                ". . . v . . . . v . . .",
                ". . . v . . o . v . . .",
                ". . . v G G b . v . . .",
                ". . . v v g . . v . . .",
                ". . . . v v . v . . . .",
                ". . . . . . . . . . . ."]
        lg = dict(STEM, o=('petal_red', 0), R=('petal_red', 4), r=('petal_red', 3), d=('petal_red', 2), k=('ink', 2), b=('petal_red', 2))
    elif kind == 'y':                                        # buttercups: small, round, glossy
        rows = [". . . . . . . . . . . .",
                ". . . . . o o . . . . .",
                ". . o o . o Y y o . . .",
                ". o Y y o o y y o . . .",
                ". o y y o . o o . o o .",
                ". . o o . . v . o Y y o",
                ". . . v . . v . o y y o",
                ". . . v . . v . . o o .",
                ". . . v G . v . . v . .",
                ". . . . v G v . v . . .",
                ". . . . . v v v . . . .",
                ". . . . . . . . . . . ."]
        lg = dict(STEM, o=('petal_yellow', 0), Y=('petal_yellow', 4), y=('petal_yellow', 3), d=('petal_yellow', 2))
    elif kind == 'w':                                        # daisies: white rays round a yellow eye
        rows = [". . . . . . . . . . . .",
                ". . . o o . . . . . . .",
                ". . o W W o . . o o . .",
                ". o W c w s o o W W o .",
                ". o w s w s o W c w s o",
                ". . o s s o o w s s s o",
                ". . . o v . . o s s o .",
                ". . . . v . . . v o . .",
                ". . . . v . . . v . . .",
                ". . . . v G G v . . . .",
                ". . . . . v v . . . . .",
                ". . . . . . . . . . . ."]
        lg = dict(STEM, o=('petal_white', 0), W=('petal_white', 4), w=('petal_white', 3), s=('petal_white', 2), c=('petal_yellow', 3))
    else:                                                    # bellflowers: drooping blue bells on arched stems
        rows = [". . . . . . . . . . . .",                   # 0.92.0: one stem from the arch to the ground, so no part floats
                ". . . . v v v . . . . .",
                ". . . v . . v v v . . .",
                ". . o o . . v . o o . .",
                ". o B b o . v o B b o .",
                ". o b b d o v o b b d o",
                ". o d d d o v o d d d o",
                ". . o k o . v . o k o .",
                ". . . . . . v . . . . .",
                ". . . . . G v . . . . .",
                ". . . . . v v . . . . .",
                ". . . . . . . . . . . ."]
        lg = dict(STEM, o=('petal_blue', 0), B=('petal_blue', 4), b=('petal_blue', 3), d=('petal_blue', 2), k=('petal_blue', 1))
    return grid(rows, lg, (6, 10.5, 3.5, 1.2))

def tuft_grass(seed=13):
    """A tall tuft: one clump of blades, pointed tips, lit on the left."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . . . . . o . . . . . . . .",
            ". . . . o . o L o . . o . . . .",
            ". . . o L o o G o . o L o . . .",
            ". . . o G o o G g o o G o . . .",
            ". . o o G g o G g o o g o o . .",
            ". o L o G g o G g o G g o G o .",
            ". o G g G g o G g o G g o g o .",
            ". . o G G g g G g g G g G g o .",
            ". . o G g g g G g g G g g o . .",
            ". . o G g g g g g g g g g o . .",
            ". . o v g v g v g v g v g o . .",
            ". . . o o o o o o o o o o . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('leaf', 0), 'L': ('leaf', 5), 'G': ('leaf', 4), 'g': ('leaf', 3), 'v': ('leaf', 1)}      # round 2: a greener, deeper green than the pale reed it was
    return grid(rows, lg, (8, 12.5, 6.0, 1.5))

def reeds(seed=19):
    """Reeds at the water's edge: a fan of tall rushes, two brown seed heads (cattails) standing above them."""
    rows = [". . . . . . o . . . . . . . . .",
            ". . . . . o C o . . . . . . . .",
            ". . . . . o C o . . . o . . . .",
            ". . . . . o c o . . o C o . . .",
            ". . o . . o c o . . o C o . . .",
            ". o L o . . v . . . o c o . . .",
            ". o G o . . v . o . . v . . . .",
            ". . o G o . v o L o . v . . . .",
            ". . o G o . v o G o . v . o . .",
            ". . . o G o v G o . . v o L o .",
            ". . . o G g v G o . . v G g o .",
            ". . . . o G g G o . o G g o . .",
            ". . . . o G g g G o G g g o . .",
            ". . . . . o G g g G g g o . . .",
            ". . . . . o v g g g g v o . . .",
            ". . . . . . o o o o o o . . . .",
            ". . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('reed', 0), 'L': ('reed', 4), 'G': ('reed', 3), 'g': ('reed', 2), 'v': ('reed', 1), 'C': ('bark', 3), 'c': ('bark', 2)}
    return grid(rows, lg, (8, 15.5, 5.5, 1.5))

def wheat(seed=17):
    """Ripe wheat: three ears of grain on straw stalks. Round 2: each ear is a braid of plump kernels (lit on the left, in shade on the
    right) under long pale awns, on thin straw stalks with a leaf, so it reads as wheat and not as a yellow tuft."""
    rows = [". s . . . s . . . s . . . . . .",
            ". . s . s . . . s . . s . . . .",
            ". . o o . . . o o . s . . . . .",
            ". o W w o . o W w o . o o . . .",
            ". o W d o . o W d o o W w o . .",
            ". o W w o . o W w o o W d o . .",
            ". o w d o . o w d o o W w o . .",
            ". . o o . . . o o . o w d o . .",
            ". . . v . . . v . . . o o . . .",
            ". . . v . G . v . . . v . . . .",
            ". . . v G g . v . . v . . . . .",
            ". . . . v . . v . v g . . . . .",
            ". . . . v . . v . v G . . . . .",
            ". . . . . v . v v . . . . . . .",
            ". . . . . . v v . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('wheat', 1), 'W': ('wheat', 4), 'w': ('wheat', 3), 'd': ('wheat', 2), 's': ('straw', 1), 'v': ('straw', 1), 'G': ('reed', 3), 'g': ('reed', 2)}
    return grid(rows, lg, (8, 14.5, 5.0, 1.3))

# ---------------------------------------------------------------- rock and ore
def rock_stone(seed=19):
    """A plain grey boulder: three faces lit from the top left. Round 2: two things placed by hand so it is not a blank: a crack down
    its front (a dark line with a lit lip above it, so it reads as cut into the stone) and a tuft of moss on its crown."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); ms = c.material('leaf')
    top = [(4, 12), (7, 6), (13, 3), (20, 3), (25, 7), (21, 11), (12, 12)]
    front = [(2, 21), (3, 15), (4, 12), (12, 12), (21, 11), (21, 21)]
    side = [(21, 21), (21, 11), (25, 7), (28, 13), (27, 21)]
    facets(c, [(top, (-0.3, -0.92, 0.5)), (front, (-0.2, 0.2, 1.0)), (side, (0.95, 0.05, 0.4))], st)
    c.add(c.rect(0, 18, w, h) & (c.m == st), -0.16)
    for (x, y) in ((13, 12), (13, 13), (14, 14), (14, 15), (15, 16), (15, 17), (14, 18), (14, 19)): c.step(x, y, st, 1)      # the crack, down the front
    for (x, y) in ((12, 13), (12, 14), (13, 14), (13, 15), (14, 16)): c.step(x, y, st, 4)                                    # its lit lip
    for (x, y) in ((16, 5), (17, 6), (17, 7)): c.step(x, y, st, 2)                                                    # a short one over the top
    c.step(10, 5, st, -1); c.step(11, 5, st, -1); c.step(9, 6, st, -1)                                                # where the top catches the light
    for (x, y, k) in ((17, 3, 5), (18, 3, 5), (19, 3, 4), (16, 4, 4), (17, 4, 4), (18, 4, 3), (19, 4, 3), (20, 4, 3), (21, 5, 2), (18, 5, 2), (19, 5, 2)):
        c.step(x, y, ms, k)                                                                                            # a tuft of moss on the crown
    return finish(c, (15, 21.5, 13.5, 2.6))

def ore_iron(seed=23):
    """Iron ore. Round 2: grey stone (not the warm sandstone it was) laid in strata, with two rust-brown bands running across it where the
    iron has weathered, and dark round nodules of raw iron sitting in the bands, each catching a bead of light. It must not read as the
    plain rock (no bands, no nodules) nor as coal (black seams), mithril (pale blue) or adamant (violet): see the smoke section _nodes91."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); ru = c.material('rust'); fe = c.material('iron')
    top = [(3, 11), (6, 6), (11, 3), (18, 2), (24, 5), (22, 10), (12, 11)]
    front = [(2, 21), (2, 15), (3, 11), (12, 11), (22, 10), (22, 21)]
    side = [(22, 21), (22, 10), (24, 5), (28, 11), (27, 21)]
    facets(c, [(top, (-0.3, -0.92, 0.5)), (front, (-0.2, 0.2, 1.0)), (side, (0.95, 0.05, 0.4))], st, amb=0.12)
    c.add(c.rect(0, 18, w, h) & (c.m == st), -0.14)
    yy, xx = np.mgrid[0:h, 0:w]
    slope = yy + (xx - 15) * 0.18 + 0.9 * np.sin(xx * 0.55)                # the strata dip a little to the left and wander
    band = (((slope > 7.6) & (slope < 10.2 + 0.8 * np.sin(xx * 0.9 + 1.0))) | ((slope > 13.6) & (slope < 16.4 + 0.7 * np.sin(xx * 0.7)))) & (c.m == st)
    c.m[band] = ru                                                        # the bands keep the face's own light, so they turn with the rock
    for (nx, ny, rx, ry) in ((7, 9, 2.2, 1.5), (17, 8, 1.6, 1.3), (11, 15, 2.4, 1.6), (20, 15, 1.7, 1.4)):
        m = (c.ellipse(nx, ny, rx, ry) | c.ellipse(nx + rx * 0.7, ny + 0.6, rx * 0.6, ry * 0.8)) & (c.m >= 0)
        c.sphere(m, fe, nx - 0.8, ny - 0.8, rx + 1.4, ry + 1.2, amb=0.08)    # a lump of iron: dark, rounded, a little uneven
        c.step(int(round(nx - rx * 0.4)), int(round(ny - ry * 0.5)), fe, 5); c.step(int(round(nx - rx * 0.4)) + 1, int(round(ny - ry * 0.5)), fe, 4)      # light on its top
    return finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.40, 0.70], 2), ru: ([0.42, 0.72], 1), fe: ([0.35, 0.65], 1)})

PIECES = {'tree_oak0': tree_oak0, 'tree_oak1': tree_oak1, 'tree_blossom0': tree_blossom0, 'bush_green': lambda: bush(False), 'bush_berry': lambda: bush(True, 12),
          'grass': tuft_grass, 'flower_r': lambda: flower('r', 31), 'flower_y': lambda: flower('y', 32), 'flower_w': lambda: flower('w', 33), 'flower_b': lambda: flower('b', 34),
          'crop_wheat': wheat, 'reeds': reeds, 'rock_stone': rock_stone, 'ore_iron': ore_iron}

def install(only=None):
    atlas = Image.open(ATLAS).convert('RGBA'); rows = []; items = []
    for k, fn in PIECES.items():
        if only and k not in only: continue
        m = PROPS[k]; im = fn()
        assert im.size == (m['w'], m['h']), (k, im.size, (m['w'], m['h']))
        atlas.paste(Image.new('RGBA', im.size), (m['x'], m['y'])); atlas.alpha_composite(im, (m['x'], m['y']))
        r = report(im, PAL, 'small' if im.width * im.height <= 400 else 'sprite', k); rows.append(r); print(report_line(r)); items.append((k, im))
    atlas.save(ATLAS)
    sheet(items, os.path.join(PREVIEW, 'props_pilot.png'), scale=4, cols=7)
    sheet(items, os.path.join(PREVIEW, 'props_pilot_grass.png'), scale=4, cols=7, bg=PAL.col('grass_meadow', 4))
    return rows

if __name__ == '__main__':
    import sys
    install(sys.argv[1:] or None)
