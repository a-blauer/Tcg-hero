# 0.92.0: the High Reaches' standing things, redrawn to the art guide with the shared kit: Emberfall's obsidian and lava rock, vents, burnt
# trees and yams; the Glimmer Highlands' crystals, glimmer rock, crystal trees, starfruit and mine carts (the glow flowers are world-2's); Frostreach's snowy
# rocks, ice spikes, snow pines, frost grass and frostberry bushes; and each zone's tents and banners. Each keeps its atlas cell (place and
# size in data/props.json), so nothing in the game moves; whatever gives off light names its light in data/props.json ("light").
# Light from the top left, 3-5 tones per material, a 1 px selective outline in a dark step of the part's own colour, a soft contact shadow.
# Run from art_src:  python3 art92_world4_props.py [ids...]
import math, random
import numpy as np
from art92_world4_kit import *

PROPS = load_json('data/props.json')
ATLAS = P('assets/world/props.png')
TOP, FRONT, SIDE = (-0.3, -0.92, 0.5), (-0.2, 0.2, 1.0), (0.95, 0.05, 0.4)

def rock3(c, mat, top, front, side, amb=0.14, foot_dark=-0.14, foot_y=18):
    m = facets(c, [(top, TOP), (front, FRONT), (side, SIDE)], mat, amb=amb)
    c.add(c.rect(0, foot_y, c.w, c.h) & (c.m == mat), foot_dark)
    return m

# ================================================================ rocks
def rock_obsidian(seed=71):
    """Obsidian: a chunk of black volcanic glass broken along curved planes: deep violet black, with the face that turns to the light only a
    step paler, and sharp bright streaks along the lit edges and across the faces where the glass shines."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); ob = c.material('obsidian')
    faces = [([(3, 20), (2, 13), (6, 7), (11, 5), (13, 11), (9, 20)], (-0.75, -0.45, 0.5)),       # the lit face on the left
             ([(9, 20), (13, 11), (11, 5), (17, 2), (22, 8), (21, 20)], (-0.1, -0.35, 0.95)),      # the front face, half turned
             ([(21, 20), (22, 8), (17, 2), (24, 6), (27, 12), (26, 20)], (0.9, -0.1, 0.4))]         # the far side, in shade (narrow: black glass, not coal)
    facets(c, faces, ob, amb=0.08)
    c.add(c.rect(0, 17, w, h) & (c.m == ob), -0.10)
    for pts in ([(3, 13), (6, 8), (10, 6)], [(12, 6), (16, 3)], [(13, 12), (12, 17)], [(22, 9), (21, 14)]):      # light running along the edges
        for (x, y) in line_pts(*pts[0], *pts[-1]): c.step(x, y, ob, 4)
    for (x, y) in ((5, 14), (6, 13), (7, 13), (8, 12), (14, 12), (15, 11), (16, 11)): c.step(x, y, ob, 3)       # a ripple of shine across a face
    for (x, y) in ((6, 8), (7, 7), (16, 3), (15, 4), (3, 13)): c.put(x, y, ('light_magic', 1))                    # the glints along its sharpest edges
    for (x0, y0, x1, y1) in ((13, 11, 17, 18), (8, 12, 10, 18)):                                                  # fracture lines across the glass
        for (x, y) in line_pts(x0, y0, x1, y1): c.step(x, y, ob, 1)
    img = finish(c, (15, 21.5, 13.5, 2.6), steps={ob: ([0.12, 0.62], 1)})      # few pixels in the blackest step: coal's seams must stay the blackest thing in Emberfall (_nodes91)
    return img

def rock_ash(seed=73):
    """Ash rock: a boulder of pale grey pumice thrown out by the mountain, in three planes, pitted all over with gas holes (a dark pit, lit on
    its lower lip, a few of them rusted red inside). Pale, so it reads on the dark ash ground beside the black obsidian."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); ash = c.material('ash'); rd = c.material('barrens')
    top = [(3, 12), (5, 7), (10, 4), (16, 5), (21, 3), (26, 7), (22, 12), (12, 12)]; front = [(2, 21), (2, 15), (3, 12), (12, 12), (22, 12), (22, 21)]; side = [(22, 21), (22, 12), (26, 7), (28, 13), (27, 21)]
    rock3(c, ash, top, front, side, amb=0.30)
    for k, (x, y) in enumerate(((7, 14), (12, 17), (16, 14), (20, 18), (5, 18), (24, 15), (9, 8), (18, 8), (14, 10), (25, 10))):
        if c.m[y, x] < 0: continue
        pit = (rd, 1) if k % 3 == 0 else (ash, 1)
        c.step(x, y, *pit); c.step(x + 1, y, *pit); c.step(x, y + 1, ash, 6); c.step(x + 1, y + 1, ash, 6)
    img = finish(c, (15, 21.5, 13.5, 2.6), steps={ash: ([0.45, 0.62, 0.80], 3)})
    return img

def rock_glim(seed=79):
    """Glimmer rock: a low heap of blue-grey stones with a small fan of blue and pink crystal grown out from between them, catching the
    light; plainer and smaller than a prism vein (which is all the colours of the rainbow and glows)."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); sl = c.material('slate'); cb = c.material('crystal_blue'); cp = c.material('crystal_pink')
    stone(c, sl, 3, 8, 21, 13, amb=0.12, td=0.42)
    gm = np.zeros((h, w), bool)
    for (x0, yb, cw, ch, lean, m) in ((5, 13, 3, 6, -3.0, cb), (8, 12, 4, 10, -1.2, cb), (12, 12, 4, 8, 0.8, cp), (16, 13, 3, 5, 2.6, cb)):
        gm |= crystal_point(c, m, x0, yb, cw, ch, lean=lean)
    anchor(c, gm, sl)
    stone(c, sl, 1, 15, 10, 7, amb=0.12, td=0.40)
    stone(c, sl, 17, 14, 12, 8, amb=0.12, td=0.40)
    anchor(c, crystal_point(c, cp, 19, 16, 3, 5, lean=1.8), sl)
    for (x, y) in ((9, 4), (13, 6)):
        if c.m[y, x] >= 0: c.put(x, y, ('foam', 2))
    return finish(c, (15, 21.5, 13.5, 2.6), steps={sl: ([0.38, 0.62], 1), cb: ([0.40, 0.62], 2), cp: ([0.40, 0.62], 2)})

def rock_snow(seed=83):
    """A granite boulder with snow lying on its top: the snow follows the rock's top face and hangs a little over its front edge in soft
    scallops, brightest on its top left, less of it on the shaded side; the bare grey front shows below with a crack; drifts at its foot."""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); sn = c.material('snow')
    top = [(4, 12), (7, 6), (13, 3), (20, 3), (25, 7), (21, 11), (12, 12)]; front = [(2, 21), (3, 15), (4, 12), (12, 12), (21, 11), (21, 21)]; side = [(21, 21), (21, 11), (25, 7), (28, 13), (27, 21)]
    rock3(c, st, top, front, side, amb=0.12)
    yy, xx = np.mgrid[0:h, 0:w]
    edge = 12.0 + 1.6 * np.sin(xx * 0.9 + 0.5) + 0.8 * np.sin(xx * 1.7)
    cap = (yy <= edge) & (c.m == st) & ~((xx >= 22) & (yy > 9 + (xx - 22) * 0.6))
    c.sphere(cap, sn, 11, 4, 15, 8, amb=0.40)
    drift = c.ellipse(6, 20.5, 5.5, 1.8) | c.ellipse(25, 20.8, 3.5, 1.4)
    c.sphere(drift & (c.m < 0) | drift & (yy >= 20), sn, 6, 19, 8, 3, amb=0.3)
    for (x, y) in ((9, 18), (15, 16), (16, 17)): c.step(x, y, st, 1)             # a crack in the bare stone
    return finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.38, 0.62], 1), sn: ([0.42, 0.60, 0.76], 4)})

def icespike(seed=89):
    """Ice spikes: three shards of clear blue ice pushed up out of the snow, the middle one tallest, each lit on its left face with a
    bright edge; a little snow banked round their foot."""
    w, h = 18, 26; c = Canvas(w, h, PAL, seed); ic = c.material('ice'); sn = c.material('snow')
    for (x0, yb, cw, ch, lean) in ((2, 23, 5, 11, -1.5), (11, 23, 5, 13, 1.2), (6, 23, 6, 21, 0.0)):
        crystal_point(c, ic, x0, yb, cw, ch, lean=lean, facets_light=((-0.6, -0.55, 0.6), (0.25, -0.2, 1.0), (0.95, 0.0, 0.3)))
    base = c.ellipse(9, 22.5, 8, 2.4); c.sphere(base, sn, 7, 21, 9, 3, amb=0.35)
    for (x, y) in ((8, 6), (8, 7), (8, 8), (8, 10)): c.put(x, y, ('foam', 1))
    img = finish(c, (9, 23.5, 7.5, 1.8), steps={ic: ([0.38, 0.56, 0.78], 1), sn: ([0.5, 0.7], 4)})
    return img

def crystal_cluster(ramp, seed, glint=('foam', 2)):
    """A cluster of crystal points standing out of a little rock: the biggest in the middle, smaller ones leaning out, each lit on its left
    face, with a glint near its tip."""
    w, h = 22, 26; c = Canvas(w, h, PAL, seed); cr = c.material(ramp); sl = c.material('slate')
    base = c.ellipse(11, 22, 9, 3.2); c.sphere(base, sl, 8, 20, 10, 4, amb=0.2)
    pts = ((2, 22, 5, 10, -2.4), (14, 22, 5, 12, 2.0), (6, 22, 6, 20, -0.4), (11, 22, 5, 15, 0.9), (16, 23, 4, 6, 2.6))
    for (x0, yb, cw, ch, lean) in pts: crystal_point(c, cr, x0, yb, cw, ch, lean=lean)
    for (x, y) in ((7, 5), (12, 10), (4, 14)): c.put(x, y, glint)
    img = finish(c, (11, 23.5, 9.5, 2.0), steps={cr: ([0.36, 0.55, 0.76], 1), sl: ([0.4, 0.6], 1)})
    return img

def crystal_c(seed=97): return crystal_cluster('crystal_blue', seed)
def crystal_p(seed=101): return crystal_cluster('crystal_pink', seed)

def vent(seed=103):
    """A vent: a low cone of crusted rock round a hole full of glowing melt, yellow sulphur caked on one lip (light: "lava")."""
    rows = [". . . . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . . . .",
            ". . . . . . o o o o o o . . . . . .",
            ". . . . o o 4 4 4 4 3 3 o o . . . .",
            ". . . o 4 4 2 1 1 1 1 2 3 3 o . . .",
            ". . o 4 3 1 e E E E e 1 1 y y o . .",
            ". . o 3 2 1 E H H H E e 1 y Y y o .",
            ". o 3 3 2 2 1 e E E e 1 2 2 y y o .",
            ". o 2 2 2 2 1 1 1 1 1 2 2 2 2 2 o .",
            ". . o 1 1 2 2 2 2 2 2 2 2 1 1 o . .",
            ". . . o o 1 1 1 1 1 1 1 1 o o . . .",
            ". . . . . o o o o o o o o . . . . ."]
    lg = {'o': ('basalt', 0), '1': ('basalt', 1), '2': ('basalt', 2), '3': ('basalt', 3), '4': ('basalt', 4),
          'e': ('ember', 2), 'E': ('ember', 3), 'H': ('fire', 4), 'y': ('gold', 2), 'Y': ('gold', 3)}
    return grid(rows, lg)

# ================================================================ small plants (pixel by pixel)
def frostgrass(seed=107):
    """Frost grass: a tuft of blue-green blades, each tip white with rime, outlined like the meadow's tufts so it reads on snow."""
    rows = [". . . . . . . o . . . . . . . .",
            ". . . . o . o W o . . o . . . .",
            ". . . o W o o W o . o W o . . .",
            ". . . o W o o L o . o W o . . .",
            ". . . o L o o G o . o L o . . .",
            ". . o o G g o G g o o G o o . .",
            ". o W o G g o G g o L g o W o .",
            ". o W g G g o G g o G g o W o .",
            ". . o G G g g G g g G g G g o .",
            ". . o G g g g G g g G g g o . .",
            ". . o G g g g g g g g g g o . .",
            ". . o v g v g v g v g v g o . .",
            ". . . o o o o o o o o o o . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('leaf_teal', 0), 'W': ('snow', 7), 'L': ('leaf_teal', 4), 'G': ('leaf_teal', 3), 'g': ('leaf_teal', 2), 'v': ('leaf_teal', 1)}
    return grid(rows, lg, (8, 12.5, 6.0, 1.5))

def crop_yam(seed=109):
    """Yams: heart-shaped leaves on purple stems over a mound of dark soil, and the round purple shoulder of a fat yam showing in it."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . o o . . . . o o . . . . .",
            ". . o L G o . . o L G o . . . .",
            ". o L G G g o o L G G g o . . .",
            ". o G G g g o o G G g g o o . .",
            ". . o g g o p p o g g o o L o .",
            ". o o o o p o o p o o o L G g o",
            "o L G o . p . . p . . o G g g o",
            "o G g g o p . . p . . . o g o .",
            ". o g o k p R R p R k . . o . .",
            ". . o k R R r r R r r k . . . .",
            ". . k s R r r r r r d s k . . .",
            ". k s s s d d d d d s s s k . .",
            ". . k k k k k k k k k k k . . ."]
    lg = {'o': ('leaf', 0), 'L': ('leaf', 5), 'G': ('leaf', 4), 'g': ('leaf', 3), 'p': ('cloth_purple', 2),
          'R': ('berry', 3), 'r': ('berry', 2), 'd': ('berry', 1), 's': ('soil', 4), 'k': ('soil', 0)}
    return grid(rows, lg, (8, 12.5, 6.0, 1.4))

def crop_starfruit(seed=113):
    """Starfruit: a small bush of teal leaves hung with ripe yellow star-shaped fruit, each fruit lit on its upper left."""
    rows = [". . . . . . . . . . . . . . . .",
            ". . . . . o o o o o . . . . . .",
            ". . . o o L L G G G o o . . . .",
            ". . o L G G y G G g g g o . . .",
            ". o L G G y Y y G g g g g o . .",
            ". o G G G g y g g g y g g o . .",
            "o L G y g g g g g y Y y g g o .",
            "o G y Y y g g g g g y g g g o .",
            "o G g y g g g y g g g g g o . .",
            ". o g g g g y Y y g g g o . . .",
            ". . o o g g g y g g o o . . . .",
            ". . . . o o b b o o . . . . . .",
            ". . . . . . b b . . . . . . . .",
            ". . . . . . b b . . . . . . . .",
            ". . . . . . . . . . . . . . . ."]
    lg = {'o': ('leaf_teal', 0), 'L': ('leaf_teal', 4), 'G': ('leaf_teal', 3), 'g': ('leaf_teal', 2), 'y': ('magic_gold', 2), 'Y': ('magic_gold', 4), 'b': ('bark', 2)}
    return grid(rows, lg, (8, 13.5, 4.5, 1.3))

# ================================================================ bushes
def bush_frost(seed=131):
    """A frostberry bush: dark evergreen leaves in rounded lobes with snow lying on the upper ones, and clusters of pale blue berries."""
    w, h = 28, 22; c = Canvas(w, h, PAL, seed); lf = c.material('leaf_dark'); sn = c.material('snow'); br = c.material('crystal_blue')
    lobes = [(14, 7, 6, 4.5), (7.5, 10, 5, 5), (20.5, 10, 5, 5), (10, 14, 6.5, 5), (18, 14, 6.5, 5), (5, 15, 3, 3.5), (23, 15, 3, 3.5)]
    foliage(c, lobes, lf, (14, 11), (13, 10), rim=0.30)
    for (lx, ly, rx, ry) in lobes[:3]:                                          # snow lying on the top of the upper lobes
        cap = c.ellipse(lx - 0.5, ly - ry * 0.55, rx * 0.8, ry * 0.42) & (c.m == lf)
        c.sphere(cap, sn, lx - 2, ly - ry, rx, ry * 0.8, amb=0.45)
    for (bx, by) in ((8, 13), (15, 10), (19, 15), (12, 16), (22, 12)):
        c.step(bx, by, br, 4); c.step(bx + 1, by, br, 3); c.step(bx, by + 1, br, 3); c.step(bx + 1, by + 1, br, 2)
    return finish(c, (14, 19.5, 11, 2.6), steps={lf: ([0.36, 0.56, 0.80], 2), sn: ([0.55, 0.75], 5)})

# ================================================================ trees
def snowpine(seed, tiers, lean=0.0, w=46, h=82):
    """A snow pine: a straight dark trunk and six tiers of drooping boughs, each lit from the top left, with snow lying on the top of every
    tier where it shows below the tier above (white where the light falls on it, blue in its shade) and a little snow banked at the foot.
    The lowest boughs stop above the sway cut (22 px over the foot) so the crown moves as one piece."""
    c = Canvas(w, h, PAL, seed); lf = c.material('leaf_dark'); bk = c.material('bark_dark'); sn = c.material('snow')
    foot = h - 3; cx = w / 2.0
    tr = c.poly([(cx - 3, foot - 30), (cx + 3, foot - 30), (cx + 3.5, foot - 4), (cx + 6, foot), (cx - 6, foot), (cx - 3.5, foot - 4)])
    c.cylinder(tr, bk, cx - 6, cx + 6, amb=0.2)
    for (x0, y0, x1, y1) in ((cx - 3, foot - 14, cx - 7, foot - 17), (cx + 3, foot - 9, cx + 6, foot - 11)):      # stubs of old lower branches
        for (x, y) in line_pts(x0, y0, x1, y1): c.m[y, x] = bk; c.l[y, x] = 0.45
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    masks = []; hems = []
    for i, (ya, yb, hw) in enumerate(tiers):
        t = np.clip((yy - ya) / max(1.0, yb - ya), 0, 1); off = lean * (foot - yy) / foot
        edge = yb - 1.6 * np.abs(np.sin((xx - cx) * 0.55 + i * 1.3)) - 0.6           # the scalloped hem of the boughs
        m = (yy >= ya) & (yy <= edge) & (np.abs(xx - cx - off) <= hw * t ** 0.85 + 0.6)
        masks.append(m); hems.append(edge)
    for i, m in enumerate(masks):                                                     # bottom tier first; each upper tier lies over the one below
        ya, yb, hw = tiers[i]; above = np.zeros_like(m)
        for j in range(i + 1, len(masks)): above |= masks[j]
        vis = m & ~above
        lit = 0.22 + 0.58 * np.clip(0.5 - (xx - cx) / (2.2 * hw + 1), 0, 1)
        c._put(m, lf, lit)
        c.l[m & (yy > hems[i] - 2.0)] -= 0.24                                          # the shade under the hem
        top_vis = np.full(w, 10 ** 6)                                                 # in each column, where this tier first shows
        for x in range(w):
            ys = np.nonzero(vis[:, x])[0]
            if len(ys): top_vis[x] = ys.min()
        for x in range(w):
            if top_vis[x] >= h: continue
            ys = np.nonzero(vis[:, x])[0]; span = ys.max() - ys.min() + 1; depth = max(2, int(round(span * 0.42)))
            for y in range(int(top_vis[x]), int(top_vis[x]) + depth):
                if vis[y, x]: c.m[y, x] = sn; c.l[y, x] = 0.45 + 0.5 * float(np.clip(0.55 - (x - cx) / (2.0 * hw + 1), 0, 1))
    bank = c.ellipse(cx - 1, foot - 1.0, 11, 3.6) | c.ellipse(cx + 5, foot - 0.5, 6, 2.4); c.sphere(bank, sn, cx - 5, foot - 3, 12, 4.5, amb=0.35)
    img = finish(c, (cx, foot + 0.5, 13.0, 2.8), steps={lf: ([0.30, 0.52], 1), sn: ([0.55, 0.75], 4), bk: ([0.36, 0.6], 1)}, min_patch=3)
    return img

def tree_snowpine0(): return snowpine(137, [(35, 56, 21), (26, 46, 18), (18, 37, 14), (11, 28, 11), (6, 19, 7), (2, 11, 4)])
def tree_snowpine1(): return snowpine(139, [(37, 56, 20), (28, 47, 17), (20, 39, 14), (13, 30, 11), (7, 21, 7), (2, 12, 4)], lean=1.5)

def tree_charred0(seed=149):
    """A burnt tree: a charred black trunk forking into two broken limbs that reach out and fork again, its crown snapped off short, the
    bark cracked with the fire still smouldering in a few of the cracks, a hollow burnt into its foot, and ash heaped round it."""
    w, h = 48, 64; c = Canvas(w, h, PAL, seed); ch = c.material('coal'); em = c.material('ember'); ash = c.material('ash')
    foot = h - 3; cx = 24
    def limb(pts, w0, w1):
        n = len(pts) - 1
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
            for k in range(L + 1):
                t = k / L; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t; ww = w0 + (w1 - w0) * ((i + t) / n)
                m = c.ellipse(x, y, ww / 2 + 0.3, ww / 2 + 0.3); c.cylinder(m, ch, x - ww / 2 - 0.5, x + ww / 2 + 0.5, amb=0.18)
    trunk = c.poly([(cx - 3.5, 22), (cx + 3.5, 21), (cx + 4.5, foot - 9), (cx + 6, foot - 4), (cx + 10, foot), (cx - 10, foot), (cx - 6, foot - 4), (cx - 5, foot - 9)])
    c.cylinder(trunk, ch, cx - 10, cx + 10, amb=0.18)
    limb([(cx - 1, 27), (cx - 7, 19), (cx - 11, 12), (cx - 13, 6)], 5.0, 1.6)         # the big limb up to the left
    limb([(cx - 7, 19), (cx - 13, 17), (cx - 18, 12), (cx - 20, 9)], 2.6, 1.2)          # its fork, reaching out
    limb([(cx - 11, 12), (cx - 8, 8)], 1.8, 1.2)                                       # a short twig off it
    limb([(cx + 1, 25), (cx + 6, 17), (cx + 8, 10), (cx + 7, 4)], 4.4, 1.6)           # the right limb, curving back in
    limb([(cx + 6, 17), (cx + 12, 14), (cx + 17, 13), (cx + 20, 10)], 2.4, 1.2)       # its fork, out to the right
    limb([(cx + 1, 22), (cx + 1, 15)], 4.0, 3.4)                                       # the crown, snapped off short
    limb([(cx - 4, 38), (cx - 8, 37)], 2.4, 2.0)                                       # a broken stub low on the trunk
    for (x, y) in ((cx, 14), (cx + 2, 14), (cx + 1, 13)): c.m[y, x] = -1                # the snapped crown's jagged end
    hol = c.ellipse(cx - 1, foot - 6, 2.6, 3.6); c.fill(hol, ch, 0.0)
    for (gx, gy) in ((cx - 1, foot - 5), (cx - 1, foot - 4), (cx, foot - 4)): c.step(gx, gy, em, 2)      # embers in the hollow
    for pts in ([(cx - 3, 34), (cx - 2, 38), (cx - 3, 42)], [(cx + 2, 44), (cx + 3, 48)], [(cx - 1, 26), (cx, 30)]):      # cracks still alight
        for (x, y) in line_pts(*pts[0], *pts[-1]): c.step(x, y, em, 3)
        for (x, y) in line_pts(*pts[0], *pts[-1])[1:-1]: c.step(x + 1, y, em, 2)
    pile = c.ellipse(cx, foot - 0.5, 14, 2.8); c.sphere(pile & (c.m < 0) | (pile & (c.l < 0.2) & (c.m == ch) & (c.rect(0, foot - 2, w, h))), ash, cx - 4, foot - 2, 15, 4, amb=0.4)
    img = finish(c, (cx, foot + 0.5, 13.0, 2.8), steps={ch: ([0.36, 0.62], 1), ash: ([0.55, 0.75], 4)}, min_patch=3)
    return img

def tree_crystaltree0(seed=151):
    """A crystal tree: a trunk of grey petrified wood that splits into three limbs, carrying a full round crown of crystal, blue on the lit
    side and violet and pink in the shade, every point pointing out from the crown's middle and lit on its left face, with glints
    (light: "crystal")."""
    w, h = 48, 64; c = Canvas(w, h, PAL, seed); bk = c.material('slate'); cb = c.material('crystal_blue'); cv = c.material('crystal_violet'); cp = c.material('crystal_pink')
    foot = h - 3; cx = 24
    trunk = c.poly([(cx - 2.5, 30), (cx + 2.5, 30), (cx + 3.5, foot - 5), (cx + 8, foot), (cx - 8, foot), (cx - 3.5, foot - 5)])
    c.cylinder(trunk, bk, cx - 8, cx + 8, amb=0.25)
    for pts2 in ([(cx - 1, 35), (cx - 8, 28), (cx - 13, 25)], [(cx + 1, 34), (cx + 8, 29), (cx + 13, 26)], [(cx, 31), (cx + 1, 24), (cx, 20)]):
        for (x, y) in line_pts(*pts2[0], *pts2[1]) + line_pts(*pts2[1], *pts2[2]):
            for dx in (0, 1): c.m[y, x + dx] = bk; c.l[y, x + dx] = 0.66 if dx == 0 else 0.40
    # the crown: a fan of crystal points rising from where the limbs end, tallest in the middle, leaning out toward the sides
    fan = [(-17, 27, 3, 8, cb), (17, 28, 3, 8, cp), (-13, 25, 4, 12, cb), (13, 26, 4, 12, cp), (-8, 24, 4, 16, cb), (9, 25, 4, 15, cv),
           (-4, 23, 5, 20, cb), (4, 23, 5, 19, cv), (0, 22, 5, 23, cb)]
    for (d, yb, cw, chh, mat) in fan:
        crystal_point(c, mat, cx + d - cw / 2.0, yb, cw, chh, lean=d * 0.32, facets_light=((-0.6, -0.55, 0.6), (0.2, -0.2, 1.0), (0.95, 0.0, 0.35)))
    for (x, y) in ((cx - 1, 4), (cx - 11, 12), (cx - 5, 7)): c.put(x, y, ('foam', 2))
    img = finish(c, (cx, foot + 0.5, 12.0, 2.6), steps={bk: ([0.38, 0.6], 1), cb: ([0.40, 0.66], 1), cv: ([0.40, 0.66], 1), cp: ([0.40, 0.66], 1)}, min_patch=3)
    return img

# ================================================================ camp gear
def minecart(seed=157):
    """A mine cart: a tub of planks bound in iron, on two iron wheels, heaped with blue and pink crystal."""
    w, h = 28, 22; c = Canvas(w, h, PAL, seed); wd = c.material('wood'); ir = c.material('iron'); cb = c.material('crystal_blue'); cp = c.material('crystal_pink')
    d = -2                                                                          # raised so its wheels stand on the foot row (h - 3)
    load = [(5, 10, cb, 4, 7, -1.0), (9, 10, cp, 4, 8, 0.2), (13, 10, cb, 5, 9, 0.6), (18, 10, cp, 4, 6, 1.4), (21, 10, cb, 3, 5, 1.8)]
    for (x0, yb, mat, cw, chh, ln) in load: crystal_point(c, mat, x0, yb + 1 + d, cw, chh, lean=ln)
    tub = c.poly([(3, 9 + d), (25, 9 + d), (23, 18 + d), (5, 18 + d)]); c.face(tub, wd, (-0.15, 0.1, 1.0), amb=0.3)
    for y in (12 + d, 15 + d): c.add(c.rect(0, y, w, y + 1) & (c.m == wd), -0.25)  # the seams between the planks
    rim = c.rect(3, 9 + d, 25, 10 + d); c.fill(rim & (c.m == wd), ir, 0.75)
    for x in (5, 22): c.fill(c.rect(x, 10 + d, x + 2, 18 + d) & (c.m == wd), ir, 0.45)      # iron straps at the corners
    for wx in (8, 20):
        wh = c.ellipse(wx, 18.5 + d, 2.8, 2.8); c.sphere(wh, ir, wx - 1, 17.5 + d, 3.4, 3.4, amb=0.15); c.step(wx, 18 + d, ir, 4)
    img = finish(c, (14, 20.5 + d, 12.0, 1.8), steps={wd: ([0.42, 0.62], 1), ir: ([0.36, 0.56, 0.72], 1), cb: ([0.40, 0.6, 0.8], 1), cp: ([0.40, 0.6, 0.8], 1)})
    return img

def tent_tundra(seed=163):
    """The trolls' tent: a cone of pale hides on crossed poles, sewn in strips with a band of dark fur round its middle, the door flap tied
    back on a dark inside, and snow banked round its foot."""
    w, h = 44, 40; c = Canvas(w, h, PAL, seed); hd = c.material('fur_cream'); fu = c.material('leather'); pl = c.material('wood_dark'); sn = c.material('snow')
    cx = 22; foot = 37
    for (x0, y0, x1, y1) in ((cx - 1, 9, cx - 6, 1), (cx + 1, 9, cx + 6, 1), (cx, 9, cx, 2)):      # pole ends crossing over the top
        for (x, y) in line_pts(x0, y0, x1, y1): c.m[y, x] = pl; c.l[y, x] = 0.5
    cone = c.poly([(cx - 3, 8), (cx + 3, 8), (cx + 17, foot), (cx - 17, foot)])
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    c._put(cone, hd, 0.25 + 0.6 * np.clip(0.55 - (xx - cx) / 34.0, 0, 1))
    for k in (-9, 8):                                                                 # the seams between the hides, running up to the top
        for (x, y) in line_pts(cx + k * 0.17, 9, cx + k, foot - 1):
            if c.m[y, x] == hd: c.l[y, x] -= 0.18
    band = cone & (yy > 20) & (yy < 24); c.m[band] = fu; c.l[band] = c.l[band] * 0.9
    door = c.poly([(cx - 1, 22), (cx + 1, 22), (cx + 6, foot), (cx - 6, foot)]); c.fill(door, fu, 0.0)
    flap = c.poly([(cx + 1, 22), (cx + 6, foot), (cx + 9, foot), (cx + 4, 26)]); c.fill(flap & cone, hd, 0.36)
    bank = c.ellipse(cx - 9, foot - 0.5, 9, 2.4) | c.ellipse(cx + 12, foot - 0.5, 7, 2.2); c.sphere(bank, sn, cx - 10, foot - 2, 12, 3.5, amb=0.35)
    img = finish(c, (cx, foot + 0.5, 18.5, 2.6), steps={hd: ([0.36, 0.52, 0.70], 1), fu: ([0.25, 0.5], 1), pl: ([0.4], 1), sn: ([0.5, 0.7], 4)}, min_patch=3)
    return img

def tent_volcanic(seed=167):
    """The ash goblins' shrine tent: dark red hides stretched in panels over a frame of great curved bones, each panel one flat tone (the
    lit ones on the left), the rib ends standing above the roof, a band of ochre paint round the hem, and a low dark door."""
    w, h = 44, 40; c = Canvas(w, h, PAL, seed); hd = c.material('cloth_red'); bn = c.material('fur_cream'); pa = c.material('cloth_orange')
    cx = 22; foot = 37
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    dome = (((xx - cx) / 19.0) ** 2 + ((yy - foot) / 26.0) ** 2 <= 1.0) & (yy <= foot)
    ribs_x = (-12, -5, 5, 12)
    def rib_x(bx, y):                                                                # where a rib crosses row y
        t = np.clip((foot - y) / 32.0, 0, 1); return cx + bx * (1.08 - 0.82 * t ** 1.4)
    panel = np.zeros((h, w), int)
    for bx in ribs_x: panel += (xx > rib_x(bx, yy)).astype(int)
    tones = [0.82, 0.62, 0.46, 0.30, 0.18]                                            # one flat tone a panel, lit from the left
    c._put(dome, hd, np.take(tones, panel))
    for bx in ribs_x:                                                                # the bone ribs, standing proud of the hide and above it
        for y in range(5, foot + 1):
            x = int(round(rib_x(bx, y + 0.5) - 0.5))
            for d in (0, 1):
                if 0 <= x + d < w and (dome[y, x + d] or y < 14): c.m[y, x + d] = bn; c.l[y, x + d] = 0.82 if bx < 0 else 0.55
    hem = dome & (yy > foot - 5) & (yy < foot - 2) & (c.m == hd); c.m[hem] = pa; c.l[hem] = np.where(xx < cx, 0.75, 0.45)[hem]
    door = c.ellipse(cx, foot, 5, 9) & (yy <= foot); c.fill(door, hd, 0.0)
    img = finish(c, (cx, foot + 0.5, 19.0, 2.6), steps={hd: ([0.12, 0.38, 0.54, 0.72], 0), bn: ([0.45, 0.66], 2), pa: ([0.6], 2)})
    return img

def tent_crystal(seed=173):
    """The shard goblins' miners' tent: a ridge tent of pale canvas seen end on (it stands out on the violet ground), its side wall running back to the right, two timber poles
    with brass caps, the front flaps open on a dark inside, guy ropes pegged out, the canvas patched once."""
    w, h = 44, 40; c = Canvas(w, h, PAL, seed); cv = c.material('cloth_white'); pt = c.material('cloth_purple'); wd = c.material('wood'); br = c.material('brass'); rp = c.material('straw')
    cx = 18; foot = 37
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    side = c.poly([(cx, 8), (cx + 9, 5), (cx + 24, foot - 3), (cx + 15, foot)]); c.face(side, cv, (0.85, -0.35, 0.4), amb=0.22)
    face = c.poly([(cx, 8), (cx + 15, foot), (cx - 15, foot)])
    c._put(face, cv, 0.38 + 0.5 * np.clip(0.5 - (xx - cx) / 30.0, 0, 1))
    patch = c.rect(cx + 15, 24, cx + 19, 28) & side; c.m[patch] = pt; c.l[patch] = 0.55
    dk = c.material('ink'); door = c.poly([(cx, 15), (cx + 5, foot), (cx - 5, foot)]); c.fill(door, dk, 0.5)
    for (x, y) in line_pts(cx, 15, cx - 7, foot - 1): c.m[y, x] = cv; c.l[y, x] = 0.95                # the left flap, tied back: its edge in the light
    for (x, y) in line_pts(cx, 15, cx + 7, foot - 1): c.m[y, x] = cv; c.l[y, x] = 0.30
    for (x0, y0) in ((cx, 6), (cx + 9, 3)):
        for (x, y) in line_pts(x0, y0 + 2, x0, y0 + 5): c.m[y, x] = wd; c.l[y, x] = 0.6
        c.fill(c.rect(x0 - 1, y0, x0 + 2, y0 + 2), br, 0.85)
    for (x0, y0, x1, y1) in ((cx - 12, 30, cx - 17, foot), (cx + 22, 26, cx + 25, foot - 1)):
        for (x, y) in line_pts(x0, y0, x1, y1):
            if 0 <= x < w and c.m[y, x] < 0: c.m[y, x] = rp; c.l[y, x] = 0.45
    img = finish(c, (cx + 5, foot + 0.5, 19.0, 2.6), steps={cv: ([0.20, 0.40, 0.62], 0), dk: ([0.9], 1), pt: ([0.5], 2), wd: ([0.5], 2), br: ([0.6], 3), rp: ([0.5], 1)}, min_patch=3)
    return img

def banner(seed, cloth, emblem_rows, emblem_legend):
    """A banner: a dark pole with a brass cap, a crossbar, and a hanging cloth with a swallow-tailed foot, lit on its left half and folded
    once down its middle, with a plain emblem stitched on it (never a letter or a rune)."""
    w, h = 18, 42; c = Canvas(w, h, PAL, seed); pl = c.material('wood_dark'); cl = c.material(cloth); br = c.material('brass')
    foot = h - 3; px = 3
    c.cylinder(c.rect(px, 3, px + 2, foot + 1), pl, px - 0.5, px + 2.5, amb=0.3)
    c.fill(c.rect(px, 1, px + 2, 3), br, 0.85)
    c.fill(c.rect(px + 2, 5, w - 2, 7), pl, 0.55)
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    cloth_m = (xx >= px + 3) & (xx <= w - 3) & (yy >= 7) & (yy <= 27 + np.abs(xx - (px + 3 + (w - 3)) / 2.0) * 0.7)
    lit = np.where(xx < (px + 3 + w - 3) / 2.0, 0.78, 0.42) - (yy - 7) * 0.006
    c._put(cloth_m, cl, lit)
    rows = [r.split() for r in emblem_rows]; ex = int(round((px + 3 + w - 3) / 2.0 - len(rows[0]) / 2.0)) + 1; ey = 11
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.': c.put(ex + i, ey + j, emblem_legend[ch])
    img = finish(c, (px + 1.5, foot + 0.5, 4.0, 1.4), steps={pl: ([0.45], 1), cl: ([0.5, 0.7], 1), br: ([0.6], 3)})
    return img

def banner_volcanic(): return banner(179, 'cloth_red', [". . y . .", ". y y . .", ". y Y y .", "y Y H Y y", "y Y H Y y", ". y y y ."], {'y': ('fire', 2), 'Y': ('fire', 3), 'H': ('fire', 4)})
def banner_crystal(): return banner(181, 'cloth_teal', [". . B . .", ". B B b .", ". B B b .", ". B B b .", ". B b b .", ". . b . ."], {'B': ('crystal_pink', 4), 'b': ('crystal_pink', 2)})
def banner_tundra(): return banner(191, 'cloth_navy', [". . . . .", ". . W . .", ". W W w .", "W W w w w", ". . . . ."], {'W': ('snow', 7), 'w': ('snow', 4)})

# ================================================================ what inks are ground from (the pigment rocks and plants of the richest zones)
# Lapis, carmine, saffron and jet grow only in the High Reaches (DB.PIGMENT_TIER by danger: levels 7 and up); azurite, madder and sulphur
# in the middle zones and in a few patches here too. Each shows its colour at a glance.
def pig_azurite(seed=301):
    """Azurite: a grey boulder banded with azure blue, the bands curving across its faces like the layers of an agate."""
    w, h = 28, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); az = c.material('crystal_blue')
    top = [(3, 11), (6, 6), (11, 3), (17, 2), (23, 5), (21, 10), (12, 11)]; front = [(2, 21), (2, 15), (3, 11), (12, 11), (21, 10), (21, 21)]; side = [(21, 21), (21, 10), (23, 5), (26, 11), (25, 21)]
    rock3(c, st, top, front, side, amb=0.12)
    yy, xx = np.mgrid[0:h, 0:w]
    s2 = yy * 0.9 + (xx - 13) * 0.45 + 2.0 * np.sin(xx * 0.35)
    band = ((s2 % 7.0) < 2.6) & (c.m == st); c.m[band] = az
    img = finish(c, (14, 21.5, 12.5, 2.4), steps={st: ([0.40, 0.66], 1), az: ([0.42, 0.66], 1)})
    return img

def gem_chunk(c, mat, x, y, w, h, lean=0.0):
    """An angular chunk of gem stone set in rock: a lit top (a skewed quad), a front a step down, a shaded right side."""
    d = max(2, h // 3)
    top = [(x, y + d), (x + 1 + lean, y), (x + w + lean, y), (x + w, y + d)]
    front = [(x, y + d), (x + w, y + d), (x + w - 1, y + h), (x + 1, y + h)]
    side = [(x + w, y + d), (x + w + lean, y), (x + w + 2 + lean, y + d - 1), (x + w + 1, y + h - 1), (x + w - 1, y + h)]
    for pts, lv in ((top, 0.92), (front, 0.55), (side, 0.22)): c.fill(c.poly(pts), mat, lv)

def pig_lapis(seed=303):
    """Lapis: chunks of deep ultramarine stone broken out of a grey boulder, each lit on its top and shaded on its right, flecked with
    gold (the pyrite in it)."""
    w, h = 28, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); la = c.material('cloth_blue'); go = c.material('gold')
    stone(c, st, 1, 7, 25, 15, amb=0.20, td=0.42)
    for (x, y, cw, ch, ln) in ((4, 7, 5, 8, -0.6), (10, 3, 6, 10, 0.3), (16, 8, 5, 7, 0.8), (8, 13, 4, 5, 0.0)):
        gem_chunk(c, la, x, y, cw, ch, ln)
    for (x, y) in ((6, 10), (12, 6), (14, 9), (18, 12), (9, 16), (11, 10)):
        if c.m[y, x] == la: c.step(x, y, go, 4)
    return finish(c, (14, 21.5, 12.5, 2.4), steps={st: ([0.42, 0.66], 2), la: ([0.35, 0.68], 1)})

def pig_jet(seed=307):
    """Jet: a clutch of smooth black stones, glossy, each with a bright gleam on its upper left, bedded in a pale sandstone so they read
    against any ground; quite unlike the matte seams of coal."""
    w, h = 28, 24; c = Canvas(w, h, PAL, seed); jt = c.material('coal'); st = c.material('stone_warm')
    stone(c, st, 1, 9, 26, 13, amb=0.30, td=0.40)
    for (x, y, rx, ry) in ((8, 12, 4.6, 3.6), (18, 11, 5.4, 4.2), (13, 8, 4.4, 3.4), (14, 15, 4.4, 3.0), (22, 16, 3.0, 2.4)):
        e = c.ellipse(x, y, rx, ry); c.sphere(e, jt, x - rx * 0.5, y - ry * 0.6, rx * 1.15, ry * 1.15, amb=0.0, k=0.95)
        gx, gy = int(x - rx * 0.45), int(y - ry * 0.55); c.put(gx, gy, ('foam', 1)); c.put(gx + 1, gy, ('coal', 4)); c.put(gx, gy + 1, ('coal', 4))
    return finish(c, (14, 21.5, 12.5, 2.4), steps={jt: ([0.30, 0.55, 0.78], 1), st: ([0.45, 0.66], 2)})

def pig_sulphur(seed=311):
    """Sulphur: a pale rock caked with lumps of bright yellow crust, each lit on its top."""
    w, h = 28, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone_warm'); su = c.material('petal_yellow')
    top = [(3, 13), (6, 8), (12, 6), (18, 6), (24, 9), (21, 13), (12, 13)]; front = [(2, 21), (2, 16), (3, 13), (12, 13), (21, 13), (21, 21)]; side = [(21, 21), (21, 13), (24, 9), (26, 14), (25, 21)]
    rock3(c, st, top, front, side, amb=0.14)
    rocks_ = [(9, 8, 4.5, 3.2), (17, 7, 4, 3), (13, 12, 4, 2.6), (22, 12, 2.6, 2.2), (6, 15, 2.6, 2.0)]
    for (x, y, rx, ry) in rocks_:
        e = c.ellipse(x, y, rx, ry); c.sphere(e, su, x - rx * 0.4, y - ry * 0.6, rx * 1.2, ry * 1.3, amb=0.25)
    return finish(c, (14, 21.5, 12.5, 2.4), steps={st: ([0.40, 0.66], 1), su: ([0.40, 0.62, 0.80], 1)})

def pig_carmine(seed=313):
    """Carmine: a dark wet rock with crimson shells clinging to it, each a little cone lit on its left, with a pale lip."""
    w, h = 28, 22; c = Canvas(w, h, PAL, seed); sl = c.material('slate'); sh = c.material('petal_red')
    top = [(3, 11), (6, 6), (12, 4), (18, 4), (24, 7), (21, 11), (12, 11)]; front = [(2, 19), (2, 14), (3, 11), (12, 11), (21, 11), (21, 19)]; side = [(21, 19), (21, 11), (24, 7), (26, 12), (25, 19)]
    rock3(c, sl, top, front, side, amb=0.10, foot_y=16)
    for (x, y, r) in ((8, 7, 3.0), (15, 6, 3.2), (21, 9, 2.6), (11, 13, 2.8), (18, 14, 2.6), (6, 15, 2.2)):
        e = c.ellipse(x, y, r, r * 0.85); c.sphere(e, sh, x - r * 0.5, y - r * 0.5, r * 1.3, r * 1.2, amb=0.25)
        c.step(int(x), int(y), sh, 1)                                                # the shell's dark opening
    return finish(c, (14, 19.5, 12.5, 2.2), steps={sl: ([0.38, 0.62], 1), sh: ([0.42, 0.66], 2)})

def pig_madder(seed=317):
    """Madder: a leafy green shrub of whorled leaves with its red roots showing at its foot."""
    rows = [". . . . . . . . . . . . . . . . . . . . . . . .",
            ". . . . . . . . . o o . . o o . . . . . . . . .",
            ". . . . . . o o o L G o o L G o o o . . . . . .",
            ". . . . . o L G G G g o L G G g G g o . . . . .",
            ". . . . o L G G g g o L G G g g g g o . . . . .",
            ". . . o L G G g g o L G G g g o g g g o . . . .",
            ". . . o G G g g o L G g g g o o L G g o . . . .",
            ". . o L G g g o o G G g g o L G G g g g o . . .",
            ". . o G g g o L G G g g o L G G g g g d o . . .",
            ". . . o g o L G G g g g o G G g g g d o . . . .",
            ". . . o o L G G g g g d o G g g g d o . . . . .",
            ". . . . o G G g g g d o g g g d d o . . . . . .",
            ". . . . o g g g g d o o g g d o o . . . . . . .",
            ". . . . . o g g d o v v o d o . . . . . . . . .",
            ". . . . . . o o o . v v . o . . . . . . . . . .",
            ". . . . . . . . . . v v . . . . . . . . . . . .",
            ". . . . . . . k R R r v r R k . . . . . . . . .",
            ". . . . . . k R r k r R r k r R k . . . . . . .",
            ". . . . . k R r k . k r k . k r R k . . . . . .",
            ". . . . . . k k . . . k . . . k k . . . . . . .",
            ". . . . . . . . . . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . . . . . . . . . ."]
    lg = {'o': ('leaf', 0), 'L': ('leaf', 5), 'G': ('leaf', 4), 'g': ('leaf', 3), 'd': ('leaf', 2), 'v': ('bark', 2), 'R': ('petal_red', 3), 'r': ('petal_red', 2), 'k': ('petal_red', 0)}
    return grid(rows, lg, (11, 19.5, 8.0, 1.6))

def pig_saffron(seed=319):
    """Saffron: a clump of purple crocus flowers on a tuft of grassy leaves, each cup lit on its left, red threads showing in its middle."""
    rows = [". . . . . . . . . . . . . . . . . . . . . . . .",
            ". . . . o o o o . . . . . . . o o o o . . . . .",
            ". . . o V V v v o . o o o o o V V v v o . . . .",
            ". . . o V r r v o o V V v v o V r r v o . . . .",
            ". . . o V V r v o o V r r v o V V r v o . . . .",
            ". . . . o d d o . o V V r v o o d d o . . . . .",
            ". . . . . o g o . . o d d o . . o g o . . . . .",
            ". . . . . o g o . . . o g o . . o g o . . . . .",
            ". . . . . o g o . . . o g o . . o g o . . . . .",
            ". . . . . o g o . . . o g o . . o g o . . . . .",
            ". . . o o . o g o . o g o . . o g o . o o . . .",
            ". . o L G o o g o . o g o . o g o o L G o . . .",
            ". . o G G g o g o o g g o . o g o G G g o . . .",
            ". . . o G g g o g o g o . o g o g G g o . . . .",
            ". . . o G G g g o g g o o g g g G G g o . . . .",
            ". . . . o G G g g g g g g g g G G g o . . . . .",
            ". . . . . o o G G G G G G G G G o o . . . . . .",
            ". . . . . . . o o o o o o o o o . . . . . . . .",
            ". . . . . . . . . . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . . . . . . . . . .",
            ". . . . . . . . . . . . . . . . . . . . . . . ."]
    lg = {'o': ('leaf', 0), 'V': ('petal_violet', 4), 'v': ('petal_violet', 3), 'd': ('petal_violet', 2), 'r': ('petal_red', 2), 't': ('petal_yellow', 3), 'g': ('leaf', 2), 'G': ('leaf', 4), 'L': ('leaf', 5)}
    img = grid(rows, lg)
    a = img.load()
    for y in range(img.height):                                                       # the flower cups' outlines are violet, not green
        for x in range(img.width):
            if a[x, y][3] and a[x, y][:3] == tuple(PAL.col('leaf', 0)) and y <= 7 and any(0 <= x + dx < img.width and 0 <= y + dy < img.height and a[x + dx, y + dy][3] and a[x + dx, y + dy][:3] in (tuple(PAL.col('petal_violet', k)) for k in (2, 3, 4)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                a[x, y] = PAL.col('petal_violet', 0) + (255,)
    img = dechecker(fit(img, 24, 22, foot_y=19))
    return contact_shadow(img, 12, 19.5, 8.0, 1.6, pal=PAL)

PIECES = {'rock_obsidian': rock_obsidian, 'rock_ash': rock_ash, 'rock_glim': rock_glim, 'rock_snow': rock_snow, 'icespike': icespike,
          'crystal_c': crystal_c, 'crystal_p': crystal_p, 'vent': vent, 'frostgrass': frostgrass, 'crop_yam': crop_yam, 'crop_starfruit': crop_starfruit,
          'bush_frost': bush_frost, 'tree_snowpine0': tree_snowpine0, 'tree_snowpine1': tree_snowpine1,
          'tree_charred0': tree_charred0, 'tree_crystaltree0': tree_crystaltree0, 'minecart': minecart, 'tent_tundra': tent_tundra,
          'tent_volcanic': tent_volcanic, 'tent_crystal': tent_crystal, 'banner_volcanic': banner_volcanic, 'banner_crystal': banner_crystal,
          'banner_tundra': banner_tundra, 'pig_azurite': pig_azurite, 'pig_lapis': pig_lapis, 'pig_jet': pig_jet, 'pig_sulphur': pig_sulphur,
          'pig_carmine': pig_carmine, 'pig_madder': pig_madder, 'pig_saffron': pig_saffron}
LIGHTS = {'vent': 'lava', 'crystal_c': 'crystal', 'crystal_p': 'magic', 'tree_crystaltree0': 'crystal'}      # (flower_glow is world-2's: it grows in Sporehollow too)
PARTS = {}

def build(only=None):
    out = []
    for k, fn in PIECES.items():
        if only and k not in only: continue
        im = fn(); m = PROPS[k]
        if im.size != (m['w'], m['h']): raise SystemExit('%s is %s, its cell is %dx%d' % (k, im.size, m['w'], m['h']))
        out.append((k, im))
    return out

def install(only=None):
    items = build(only); paste_cells(ATLAS, dict(items), PROPS)
    props = load_json('data/props.json')
    for k, kind in LIGHTS.items():
        if not only or k in only: props[k]['light'] = kind
    save_props_json(props)
    check_all(items, parts=PARTS)
    sheet(items, os.path.join(PREVIEW4, 'w4_props.png'), scale=4, cols=7, bg=PAL.col('ash', 3))
    import art92_world4_nodes as N                                                    # the zones' plain rocks are here: the node test (_nodes91) again, with them in
    ok, close, lines = N.node_test(); print('node test (as _nodes91), with this file\'s rocks:', 'PASS' if ok else 'FAIL', close)
    return items

if __name__ == '__main__':
    import sys
    install(sys.argv[1:] or None)
