"""0.97.0: the hostiles' outposts in the wild zones. Every zone is held by its own poachers or wreckers now, and what they have built
stands across the country: walled camps with towers and gates, their huts, the racks where they hang what they have taken, the carts
and cages they carry it off in, and the jars they seal the wild creatures' souls into (break one and the essence is yours again).

Drawn with the art guide's renderer (art92_cityin_vox.py): solid models of 1 px cubes, lit from the top left, every colour a step of a
palette ramp, the kit's selective outline and a soft contact shadow. One tile is 16 cubes, so a model's footprint is its size in tiles.

Each zone builds in its own way (STYLES): Greenmeadow's goblins drive stakes, Thornwood's cut logs, the coast's pirates use driftwood
and sailcloth, the swamp's witches bind reeds, and so on. The kit's pieces (a wall, its side, a corner tower, a gate, a hut and a
drying rack) are drawn once for every style; the zones' own great pieces follow.

New cells go into a band of assets/world/props.png from y BAND_Y down (the atlas grows to fit), and data/props.json gets an entry for
each.   Run from art_src:   ARTKIT=/root/artkit python3 art97_outposts.py [names]        sheet: ... art97_outposts.py sheet [names]
"""
import sys, os, json, math, random
import numpy as np
from PIL import Image
from art92_cityin_vox import Vox, M, shade, look, PAL, P, mid

PREVIEW = os.environ.get('PREVIEW', '/tmp/peek97')
os.makedirs(PREVIEW, exist_ok=True)
ATLAS = P('assets/world/props.png')
BAND_Y = 4424                     # below the interiors' band (which ends at 4417)

MODELS = {}                       # name -> (fn, tw, th, h, meta)


def model(name, tw, th, h, foot=None, solid=1, glow=False, light=None, harvest=None, hp=0):
    def deco(fn):
        MODELS[name] = (fn, tw, th, h, {'foot': foot, 'solid': solid, 'glow': glow, 'light': light, 'harvest': harvest, 'hp': hp})
        return fn
    return deco


def dk(c, k=1): return shade(c, -k)
def lt(c, k=1): return shade(c, k)


# ==================================================================== the zones' ways of building
# post: the stakes or uprights; post2: a second wood for variety; rail: the cross rails and beams; tie: rope or lashing; roof: what a hut is
# covered with; roof2: its trim or patches; wall: a hut's walls; cloth: a banner's or awning's cloth; mark: the sign on it; tip: what
# tops a stake; spoil: what hangs on the racks.
STYLES = {
    'meadow':   dict(post=('bark', 3), post2=('bark_pale', 3), rail=('wood', 3), tie=('leather', 2), roof=('cloth_green', 3), roof2=('cloth_yellow', 3),
                     wall=('wood_light', 3), cloth=('cloth_green', 3), mark=('cloth_yellow', 4), tip='point', spoil='pelt', ground='soil'),
    'forest':   dict(post=('bark_dark', 3), post2=('bark', 3), rail=('wood_dark', 3), tie=('leather', 2), roof=('leather', 3), roof2=('cloth_brown', 3),
                     wall=('bark', 3), cloth=('cloth_teal', 3), mark=('cloth_white', 4), tip='point', spoil='pelt', ground='soil'),
    'autumn':   dict(post=('wood', 3), post2=('bark_pale', 3), rail=('wood_dark', 3), tie=('straw', 3), roof=('straw', 3), roof2=('wheat', 3),
                     wall=('wood_light', 3), cloth=('cloth_red', 3), mark=('cloth_yellow', 4), tip='point', spoil='sheaf', ground='soil'),
    'coast':    dict(post=('bark_pale', 3), post2=('wood_light', 3), rail=('wood', 3), tie=('straw', 3), roof=('cloth_white', 3), roof2=('cloth_red', 3),
                     wall=('wood', 3), cloth=('cloth_black', 3), mark=('cloth_white', 4), tip='flat', spoil='net', ground='sand'),
    'swamp':    dict(post=('reed', 3), post2=('bark_dark', 3), rail=('bark_dark', 2), tie=('reed', 2), roof=('reed', 3), roof2=('leaf_dark', 3),
                     wall=('mud', 4), cloth=('cloth_purple', 3), mark=('magic_green', 3), tip='tuft', spoil='herb', ground='mud'),
    'fungal':   dict(post=('fur_cream', 3), post2=('clay', 3), rail=('bark_dark', 2), tie=('cloth_purple', 2), roof=('cloth_purple', 3), roof2=('magic_pink', 3),
                     wall=('clay', 3), cloth=('cloth_purple', 3), mark=('magic_green', 3), tip='cap', spoil='spore', ground='soil'),
    'steppe':   dict(post=('wood', 3), post2=('bark_pale', 3), rail=('wood_dark', 3), tie=('leather', 2), roof=('fur_cream', 3), roof2=('cloth_red', 3),
                     wall=('leather', 3), cloth=('cloth_red', 3), mark=('cloth_yellow', 4), tip='hide', spoil='pelt', ground='soil'),
    'desert':   dict(post=('sandstone', 3), post2=('wood_light', 3), rail=('wood', 3), tie=('straw', 3), roof=('cloth_orange', 3), roof2=('cloth_white', 3),
                     wall=('sandstone', 3), cloth=('cloth_orange', 3), mark=('cloth_navy', 3), tip='flat', spoil='relic', ground='sand'),
    'barrens':  dict(post=('fur_cream', 2), post2=('bark_pale', 2), rail=('bark_dark', 2), tie=('leather', 2), roof=('cloth_gray', 3), roof2=('cloth_black', 3),
                     wall=('stone', 2), cloth=('cloth_black', 3), mark=('fur_cream', 3), tip='skull', spoil='bone', ground='soil'),
    'volcanic': dict(post=('basalt', 3), post2=('obsidian', 2), rail=('iron', 2), tie=('iron', 3), roof=('cloth_black', 3), roof2=('cloth_red', 3),
                     wall=('basalt', 3), cloth=('cloth_red', 3), mark=('fire', 4), tip='spike', spoil='scale', ground='soil'),
    'crystal':  dict(post=('slate', 3), post2=('wood_dark', 3), rail=('iron', 3), tie=('iron', 3), roof=('slate', 3), roof2=('wood_dark', 3),
                     wall=('stone', 3), cloth=('cloth_navy', 3), mark=('crystal_blue', 4), tip='flat', spoil='crystal', ground='soil'),
    'tundra':   dict(post=('wood_dark', 3), post2=('bark_pale', 3), rail=('wood', 2), tie=('leather', 2), roof=('fur_cream', 3), roof2=('leather', 3),
                     wall=('ice', 2), cloth=('cloth_blue', 3), mark=('cloth_white', 4), tip='point', spoil='pelt', ground='snow'),
}


# ==================================================================== parts

# 1.7.0: what a roof is laid with, by its color: each kind has its own pattern, worked out along the slope (d: how far down from the ridge) and
# along the ridge (t).
COVER = {'cloth_green': 'shingle', 'leather': 'shingle', 'bark': 'shingle', 'cloth_purple': 'shingle', 'cloth_orange': 'tile', 'straw': 'thatch', 'wheat': 'thatch', 'reed': 'thatch', 'slate': 'slate',
         'cloth_white': 'plank', 'fur_cream': 'hide', 'cloth_gray': 'slate', 'cloth_black': 'slate'}
MOSS = {'cloth_green': 'leaf', 'leather': 'leaf_dark', 'reed': 'leaf_dark'}
def rnd(*a):
    """A number from 0 to 1 for each cell, always the same one."""
    q = np.zeros_like(np.asarray(a[0], float)) + 3.7
    for i, k in enumerate(a): q = q * 1.37 + np.asarray(k, float) * (12.9898 + 21.3 * i)
    q = np.sin(q) * 43758.5453; return q - np.floor(q)
def blobs(x, y, s, seed=0.):
    """Soft patches about s across."""
    gx, gy = np.floor(x / s), np.floor(y / s); fx, fy = x / s - gx, y / s - gy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    f = lambda a, b: rnd(gx + a, gy + b, np.zeros_like(gx) + seed); return (f(0, 0) * (1 - fx) + f(1, 0) * fx) * (1 - fy) + (f(0, 1) * (1 - fx) + f(1, 1) * fx) * fy
def cover(kind, d, t, side, small=False):
    """How many steps lighter or darker than its middle tone each bit of a roof is."""
    q = np.zeros(d.shape, int); s_ = np.asarray(side, float)
    if kind in ('shingle', 'slate', 'tile'):
        c, w = {'shingle': (6, 7), 'slate': (5, 6), 'tile': (6, 5)}[kind]; c -= small; k = np.floor(d / c); o = t + k * (w // 2 + 1) + (rnd(k, s_) * 3).astype(int); i = np.floor(o / w); h = rnd(k, i, s_)
        q[h < .2] = -1; q[h > .84] = 1; q[(d % c) < 1] += 1 if kind == 'tile' else 0; q[(o % w) < 1] = -1; q[(d % c) >= c - 1] = -2; q[((d % c) >= c - 2) & (h > .7)] = -1
    elif kind == 'thatch':
        c = 9 if small else 11; k = np.floor((d + rnd(np.floor(t)) * 3) / c); h = rnd(np.floor(t), k, s_); q[h < .3] = -1; q[h > .72] = 1; e = (d + rnd(np.floor(t)) * 3) % c; q[e >= c - 1.6] = -2; q[(e >= c - 3) & (h < .5)] = -1
    elif kind == 'plank':
        w = 5; i = np.floor(t / w); cut = np.floor(rnd(i, s_) * 24) + 8; h = rnd(i, s_, np.floor((d + cut) / 26)); q[h < .3] = -1; q[h > .8] = 1; q[(t % w) < 1] = -2; q[((d + cut) % 26) < 1] = -2; q[((d + cut) % 26 < 3) & ((d + cut) % 26 >= 2) & (np.floor(t) % w == 2)] = -2
    elif kind == 'hide':
        a, b = np.floor((t + rnd(np.floor(d / 13)) * 7) / 14), np.floor(d / 13); h = rnd(a, b, s_); q[h < .4] = -1; q[h > .82] = 1; u, w = (t + rnd(b) * 7) % 14, d % 13
        q[(u < 1) | (w >= 12)] = -2; q[((u >= 1) & (u < 3) & (np.floor(d) % 4 == 0)) | ((w >= 10) & (w < 12) & (np.floor(t) % 4 == 0))] = -2
    q[blobs(d + s_ * 40, t, 13, 5.) < .3] -= 1
    return q
def lay_cover(v, m, col, d, t, side, nrm, moss=None, snow=False, small=False):
    kind = COVER.get(col[0], 'shingle'); q = cover(kind, d, t, side, small); base = min(col[1], 2)
    for k in range(-3, 2): v._set(m & (q == k), shade((col[0], base + 1), k - 1 + (1 if kind in ('hide', 'plank') else 0)), nrm=nrm)
    if moss:
        n = blobs(d + np.asarray(side, float) * 31, t, 9, 2.); 
        for a, b in ((.7, 1), (.76, 2), (.86, 3)): v._set(m & (n + (rnd(np.floor(d), np.floor(t)) - .5) * .1 > a), (moss, b + (1 if moss == 'leaf' else 0)), nrm=nrm)
    if snow:
        n = blobs(d, t, 11, 7.) + np.clip(1 - d / 9, 0, 1) * .7 + (rnd(np.floor(d), np.floor(t)) - .5) * .06
        for a, b in ((.72, 4), (.8, 6)): v._set(m & (n > a), ('snow', b), nrm=nrm)

def gable(v, x0, x1, y0, y1, z0, rise, col, end=None, overhang=0):
    """A pitched roof with its ridge running front to back (along y): two slopes, the left one in the light, and the gable end facing
    the viewer filled with `end` (the hut's own wall stuff). Each slope keeps its true normal, so it shades as one surface.
    1.7.0: laid with shingles, thatch, slates, boards or hides, with a cap along its ridge, moss or snow on it, and a barge board on its gable."""
    X, Y, Z = v._grid(); cx = (x0 + x1) / 2.0; half = (x1 - x0) / 2.0
    roof_h = z0 + rise * (1.0 - np.abs(X - cx) / half); d = np.abs(X - cx); t = Y - y0
    m = (X >= x0) & (X < x1) & (Y >= y0 - overhang) & (Y < y1 + overhang) & (Z >= z0) & (Z < roof_h)
    shell = m & (Z >= roof_h - 3); f = .74 * rise / half
    nrm = (np.sign(X - cx) * f, np.zeros_like(X), np.ones_like(X))
    lay_cover(v, shell, col, d, t, X > cx, nrm, MOSS.get(col[0]), col[0] == 'fur_cream' and v.W < 200 and rise > 13 and end is not None and end[0] in ('ice', 'wood_dark', 'bark', 'wood'), half < 26)
    ridge = shell & (d < 2.2); v._set(ridge, shade(col, 0), nrm=(np.sign(X - cx) * .2, np.zeros_like(X), np.ones_like(X))); v._set(ridge & (np.floor(t) % 7 == 0), shade(col, -2), nrm=nrm)
    v._set(shell & (d >= half - 1.2), shade(col, -2), nrm=nrm)               # the eave's edge
    if end is not None:
        inner = (X >= x0 + 2) & (X < x1 - 2) & (Y >= y1 - 2) & (Y < y1) & (Z >= z0) & (Z < roof_h - 2)
        v._set(inner, end); v._set(inner & (np.floor(X) % 6 == 0), dk(end))
        v._set((X >= x0) & (X < x1) & (Y >= y1 + overhang - 1) & (Y < y1 + overhang) & (Z >= roof_h - 3) & (Z < roof_h), shade(('wood_dark', 3) if col[0] not in ('slate',) else ('iron', 3), 0))


def pyramid(v, cx, cy, r, z0, rise, col):
    """A round roof coming to a point, laid in rings (1.7.0: it was four flat sides, which read as a cut-off square from above)."""
    X, Y, Z = v._grid(); r = r + 1.5; rise = rise + 6; dx, dy = X - cx, Y - cy; d = np.sqrt(dx * dx + dy * dy); h = z0 + rise * (1.0 - d / r); m = (d <= r) & (Z >= z0) & (Z < h); a = np.arctan2(dy, dx)
    nrm = (dx / np.maximum(d, .5) * .9, dy / np.maximum(d, .5) * .9, np.ones_like(X)); lay_cover(v, m, col, d, a * 9 + 40, np.zeros_like(X), nrm, MOSS.get(col[0]), col[0] == 'fur_cream', True)
    v._set(m & (d >= r - 1.2), shade(col, -2), nrm=nrm); v.cyl(cx, cy, 1.6, z0 + rise - 3, z0 + rise + 3, ('wood_dark', 2))


def flat_roof(v, x0, x1, y0, y1, z, col, seed=1.):
    """The top of a flat roof: clay smoothed by hand and cracked by the sun, or slabs of cut stone, with what is kept up there."""
    X, Y, Z = v._grid(); m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1) & (Z >= z - 1) & (Z < z) & (v.m >= 0); q = np.zeros(X.shape, int)
    if col[0] == 'sandstone': n = blobs(X, Y, 11, seed); q[n < .34] = -1; q[n > .74] = 1; c = np.abs(blobs(X, Y, 8, seed + 3) - .5); q[(c < .022) & (blobs(X, Y, 17, seed + 5) > .5)] = -2
    else: k = np.floor((Y - y0) / 7); o = X - x0 + k * 5; h = rnd(k, np.floor(o / 9)); q[h < .3] = -1; q[h > .8] = 1; q[(o % 9 < 1) | ((Y - y0) % 7 < 1)] = -2
    for k in range(-2, 2): v._set(m & (q == k), shade(col, k))


def masonry(v, ramp_, w=9, h=6):
    """Cut the plain faces of one stone into courses of blocks, each its own shade, with gaps between them and a chip here and there."""
    X, Y, Z = v._grid(); top = np.zeros(v.m.shape, bool); top[:, :, :-1] = v.m[:, :, 1:] < 0; top[:, :, -1] = True; k = np.where(top, np.floor(Y / 7) + 40, np.floor(Z / h)); o = np.where(top, X, X + Y) + k * (w // 2 + 1); b = np.floor(o / w); r = rnd(k, b, np.zeros_like(X) + 9); line_ = np.where(top, Y % 7 < 1, Z % h < 1)
    for t in (2, 3, 4):
        m = v.m == mid((ramp_, t)); keep = v.n.copy()
        for q, d in ((r < .26, -1), (r > .82, 1), ((o % w < 1) | line_, -2), ((o % w < 2.2) & (Z % h < 2.2) & ~top & (r > .4) & (r < .52), -1)): v._set(m & q, shade((ramp_, t), d))
        v.n[m] = keep[m]


def stake(v, x, y, z0, z1, r, col, tip, seed=0):
    """One stake of a palisade, driven into the ground, with what tops it."""
    v.cyl(x, y, r, z0, z1, col)
    t = z1
    if tip == 'point':
        for k in range(int(r) + 2):
            rr = max(.6, r - k * .9); v.cyl(x, y, rr, t + k, t + k + 1, col)
    elif tip == 'tuft':                                                    # reeds bound in a bundle, their heads splayed
        for dx, dy in ((-1, 0), (1, 0), (0, 0)): v.rod((x, y, t), (x + dx * 1.6, y + dy, t + 3), .7, lt(col))
    elif tip == 'cap':                                                     # a stalk crowned with a small cap
        v.ell(x, y, t + 1, r + 1.6, r + 1.2, 1.6, ('cloth_purple', 3))
    elif tip == 'skull':
        v.ell(x, y, t + 2, 2.0, 1.8, 2.0, ('fur_cream', 3)); v.box(int(x) - 1, int(y) + 1, t + 1, int(x), int(y) + 2, t + 2, ('ink', 1)); v.box(int(x) + 1, int(y) + 1, t + 1, int(x) + 2, int(y) + 2, t + 2, ('ink', 1))
    elif tip == 'spike':
        for k in range(4): v.cyl(x, y, max(.6, r - k * .6), t + k, t + k + 1, ('iron', 3))
    elif tip == 'hide':                                                    # a strip of hide tied round the head
        v.cyl(x, y, r + .4, t - 4, t - 2, ('leather', 3))
        for k in range(int(r) + 1): v.cyl(x, y, max(.6, r - k), t + k, t + k + 1, col)


def palisade(v, style, along='x', length=48, depth=16, h=30, seed=1):
    """A run of stakes with two rails behind them, all along x (a wall seen from the front) or along y (its side)."""
    S = STYLES[style]; rnd = random.Random(seed); post = S['post']; post2 = S['post2']; tip = S['tip']
    mid = depth / 2.0 if along == 'x' else 8.0
    r = 2.6 if tip != 'tuft' else 2.2
    step = 5
    n = int(length // step)
    for i in range(n):
        p = step * i + step / 2.0
        hh = h - rnd.randint(0, 4) - (2 if i % 3 == 1 else 0)
        col = post if (i * 7 + seed) % 5 else post2
        if along == 'x': stake(v, p, mid, 0, hh, r, col, tip)
        else: stake(v, mid, p, 0, hh, r, col, tip)
    rail = S['rail']
    for z in (9, h - 9):                                                   # the rails, behind the stakes
        if along == 'x': v.box(0, int(mid) - 4, z, length, int(mid) - 2, z + 2, rail)
        else: v.box(int(mid) - 4, 0, z, int(mid) - 2, length, z + 2, rail)
    tie = S['tie']
    for i in range(0, n, 2):                                               # lashings where stake meets rail
        p = step * i + step / 2.0
        for z in (9, h - 9):
            if along == 'x': v.box(int(p) - 1, int(mid) + 1, z, int(p) + 2, int(mid) + 3, z + 2, tie)
            else: v.box(int(mid) + 1, int(p) - 1, z, int(mid) + 3, int(p) + 2, z + 2, tie)


@model('_dummy', 1, 1, 8)
def _(v): v.box(0, 0, 0, 2, 2, 2, ('wood', 3))


def wall(style):
    def fn(v): palisade(v, style, 'x', 48, 16, 30, seed=hash(style) % 97)
    return fn


def wallv(style):
    def fn(v): palisade(v, style, 'y', 48, 48, 30, seed=hash(style) % 89 + 3)
    return fn


def tower(style):
    """A watchtower at a corner of the wall: four legs braced across, a platform with a rail, a roof over it, a ladder up the front."""
    S = STYLES[style]

    def fn(v):
        post = S['post']; rail = S['rail']; roof = S['roof']; tie = S['tie']
        for x, y in ((5, 5), (27, 5), (5, 27), (27, 27)): v.cyl(x, y, 2.4, 0, 46, post)
        for z in (12, 28):                                                 # cross braces on the front and the sides
            v.rod((5, 28.5, z), (27, 28.5, z + 12), 1.0, rail); v.rod((27, 28.5, z), (5, 28.5, z + 12), 1.0, rail)
            v.rod((28.5, 5, z), (28.5, 27, z + 12), 1.0, rail)
        v.box(1, 1, 44, 31, 31, 47, rail, seam=('x', 4))                   # the platform, planked
        for x in range(2, 31, 4):                                          # its rail
            v.box(x, 1, 47, x + 2, 3, 55, post); v.box(x, 29, 47, x + 2, 31, 55, post)
        for y in range(2, 31, 4): v.box(1, y, 47, 3, y + 2, 55, post); v.box(29, y, 47, 31, y + 2, 55, post)
        v.box(1, 29, 53, 31, 31, 55, rail); v.box(1, 1, 53, 31, 3, 55, rail); v.box(1, 1, 53, 3, 31, 55, rail); v.box(29, 1, 53, 31, 31, 55, rail)
        for x, y in ((3, 3), (29, 3), (3, 29), (29, 29)): v.cyl(x, y, 1.2, 55, 64, post)
        if style in ('steppe', 'tundra', 'forest', 'barrens', 'swamp', 'fungal'): pyramid(v, 16, 16, 17, 63, 14, roof)      # a peaked roof
        else: gable(v, -1, 33, 0, 32, 63, 11, roof, end=S['rail'], overhang=1)                                                     # a pitched one
        for z in range(4, 44, 5): v.box(13, 30, z, 19, 32, z + 1, rail)     # the ladder
        v.box(12, 30, 0, 13, 32, 46, post); v.box(19, 30, 0, 20, 32, 46, post)
        v.box(4, 4, 44, 6, 6, 48, tie)
    return fn


def gate(style):
    """The gate: two tall posts and a beam across with the camp's sign hung from it. It stands open: you walk under it."""
    S = STYLES[style]

    def fn(v):
        post = S['post']; rail = S['rail']; cl = S['cloth']; mk = S['mark']
        for x in (5, 59): v.cyl(x, 8, 3.2, 0, 50, post)
        for x in (5, 59): v.cyl(x, 8, 2.2, 50, 53, post)
        v.box(0, 5, 44, 64, 11, 49, rail)
        v.box(24, 9, 30, 40, 10, 44, cl)                                   # a hide sign hung from the beam
        v.box(30, 10, 34, 34, 11, 40, mk); v.box(28, 10, 36, 36, 11, 38, mk)
        v.box(26, 8, 43, 27, 10, 46, S['tie']); v.box(37, 8, 43, 38, 10, 46, S['tie'])
        for x in (2, 8, 56, 62): v.cyl(x, 8, 1.2, 49, 51, post)
        if S['tip'] == 'skull' or style in ('meadow', 'forest', 'steppe'):  # trophies along the beam
            for x in (14, 50): v.ell(x, 10, 41, 2, 1.6, 2, ('fur_cream', 3)); v.box(x - 1, 11, 40, x, 12, 41, ('ink', 1))
    return fn


def hut(style):
    """A hut for the camp's folk: walls of the zone's own stuff under a roof that is all its own, a door, and a lamp by it."""
    S = STYLES[style]

    def fn(v):
        wl = S['wall']; rf = S['roof']; r2 = S['roof2']; post = S['post']; dkc = ('ink', 1)
        if style in ('steppe', 'tundra'):                                  # a round tent of felt and fur
            v.cyl(32, 24, 22, 0, 20, rf, ry=18)
            for k in range(16): v.cyl(32, 24, max(1.0, 22 - k * 1.45), 20 + k, 21 + k, rf if k % 4 else dk(rf), ry=max(1.0, 18 - k * 1.2))
            v.cyl(32, 24, 22.4, 14, 16, r2, ry=18.4)
            v.cut(27, 30, 0, 37, 44, 14); v.box(27, 41, 0, 37, 42, 14, dkc)
            v.rod((32, 24, 34), (28, 22, 42), 1, post); v.rod((32, 24, 34), (36, 22, 42), 1, post)
            return
        if style == 'fungal':                                              # a hollowed giant cap: a stem house with a domed cap roof
            v.cyl(32, 24, 17, 0, 22, wl, ry=14)
            v.ell(32, 24, 26, 30, 22, 13, rf); v.cut(0, 0, 0, 64, 48, 21)
            v.cyl(32, 24, 17, 0, 21, wl, ry=14)
            for x, y in ((18, 16), (44, 18), (30, 10), (40, 30), (22, 30)): v.ell(x, y, 36, 3, 2.5, 1.5, r2)
            v.box(28, 37, 0, 36, 39, 13, dkc); v.box(27, 37, 13, 37, 39, 14, post)
            return
        x0, x1, y0, y1 = 6, 58, 10, 40
        v.box(x0, y0, 0, x1, y1, 22, wl, seam=('z', 5) if style in ('meadow', 'autumn', 'forest', 'coast', 'crystal') else None)
        for x in (x0, x1 - 3):
            v.box(x, y0, 0, x + 3, y1, 23, post)
        v.box(x0, y1 - 3, 0, x1, y1, 2, dk(wl))
        if style in ('desert', 'volcanic', 'barrens'):                     # a flat roof with a parapet, an awning over the door
            v.box(x0 - 1, y0 - 1, 22, x1 + 1, y1 + 1, 25, dk(wl)); flat_roof(v, x0 + 1, x1 - 1, y0 + 1, y1 - 1, 25, wl)
            for x in range(x0, x1 + 1, 6): v.box(x, y1 - 1, 25, x + 3, y1 + 1, 28, dk(wl))
            v.box(x0 - 1, y0 - 1, 25, x1 + 1, y0 + 1, 27, dk(wl)); v.box(x0 - 1, y0 - 1, 25, x0 + 1, y1, 27, dk(wl)); v.box(x1 - 1, y0 - 1, 25, x1 + 1, y1, 27, dk(wl))
            v.cyl(16, 18, 3.4, 25, 31, ('clay', 3), taper=-.25); v.cyl(16, 18, 2.2, 31, 32, ('ink', 1)); v.box(36, 14, 25, 50, 24, 26, S['cloth']); v.box(38, 14, 25, 40, 24, 26.4, S['mark'])
            v.box(20, y1 + 1, 16, 44, y1 + 8, 17, rf); v.box(20, y1 + 6, 0, 21, y1 + 8, 16, S['rail']); v.box(43, y1 + 6, 0, 44, y1 + 8, 16, S['rail'])
        else:                                                              # a pitched roof, its eaves well over the walls, the gable end to the front
            gable(v, x0 - 4, x1 + 4, y0 - 2, y1 + 2, 21, 20, rf, end=dk(wl), overhang=0)
            if style in ('swamp', 'autumn'):                               # shaggy thatch eaves
                for x in range(x0 - 4, x1 + 4, 3): v.box(x, y1 + 1, 19, x + 2, y1 + 3, 22, dk(rf))
        v.box(27, y1, 0, 37, y1 + 1, 15, dkc)                              # the door
        v.box(26, y1, 15, 38, y1 + 2, 17, S['rail'])
        v.box(12, y1, 9, 20, y1 + 1, 15, ('ink', 1)); v.box(44, y1, 9, 52, y1 + 1, 15, ('ink', 1))      # windows, shuttered dark
        v.box(12, y1, 8, 20, y1 + 2, 9, S['rail']); v.box(44, y1, 8, 52, y1 + 2, 9, S['rail'])
    return fn


def rack(style):
    """A drying rack: two posts and a bar, hung with what they have taken from the zone."""
    S = STYLES[style]

    def fn(v):
        post = S['post']; rail = S['rail']; sp = S['spoil']
        for x in (3, 29): v.cyl(x, 8, 1.8, 0, 30, post)
        v.xcyl(1, 31, 8, 28, 1.4, rail)
        if sp == 'pelt':
            for i, x in enumerate((6, 14, 22)):
                c = (('fur_fox', 3), ('fur_cream', 3), ('fur_fox', 2))[i]
                v.box(x, 8, 12, x + 6, 10, 27, c); v.box(x + 1, 8, 10, x + 5, 10, 12, c)
                v.box(x - 1, 8, 22, x, 10, 26, c); v.box(x + 6, 8, 22, x + 7, 10, 26, c)
        elif sp == 'net':
            for x in range(4, 29, 3): v.box(x, 8, 10, x + 1, 9, 28, ('straw', 3))
            for z in range(12, 28, 3): v.box(4, 8, z, 29, 9, z + 1, ('straw', 2))
            for x, z in ((9, 18), (20, 14)): v.ell(x, 9.5, z, 2.5, 1.2, 1.5, ('water_teal', 5))
        elif sp == 'herb':
            for x in range(5, 28, 4): v.box(x, 7, 15, x + 2, 10, 27, ('leaf_dark', 3)); v.box(x, 7, 26, x + 2, 10, 28, ('straw', 3))
        elif sp == 'spore':
            for x in range(6, 28, 5): v.ell(x, 8.5, 20, 2.2, 1.8, 6, ('magic_pink', 3) if x % 2 else ('cloth_purple', 3))
        elif sp == 'bone':
            for x in range(6, 28, 5): v.box(x, 8, 14, x + 2, 10, 27, ('fur_cream', 3)); v.ell(x + 1, 9, 13, 2, 1.5, 1.5, ('fur_cream', 3))
        elif sp == 'scale':
            for i, x in enumerate(range(6, 28, 6)): v.box(x, 8, 13, x + 4, 9, 27, ('lava', 3) if i % 2 else ('obsidian', 3))
        elif sp == 'crystal':
            v.box(4, 4, 0, 28, 14, 6, S['rail'])
            for x in (8, 15, 22): v.box(x, 7, 6, x + 4, 11, 14, ('crystal_blue', 3), glow=False)
        elif sp == 'relic':
            v.box(4, 4, 0, 28, 14, 6, S['rail'])
            for x, c in ((8, ('gold', 3)), (16, ('sandstone', 2)), (23, ('copper', 3))): v.cyl(x + 1.5, 9, 2.5, 6, 13, c)
        elif sp == 'sheaf':
            for x in range(5, 28, 5): v.box(x, 7, 14, x + 3, 10, 28, ('wheat', 3)); v.box(x, 7, 19, x + 3, 10, 21, ('straw', 2))
    return fn


# shared camp kit
@model('jar_soul', 1, 1, 22, solid=1, glow=True, light='magic', harvest='soul', hp=1)
def _(v):
    """A soul jar: a fat clay jar with a glass belly, its lid tied down with cord and sealed with wax, a wild creature's soul glowing
    inside. The poachers fill them; break one and the essence is free to be made into a card."""
    v.cyl(8, 8, 5.5, 0, 2, ('clay', 2))
    v.ell(8, 8, 8, 7.2, 6.6, 7.2, ('ice', 2)); v.cut(0, 0, 0, 16, 16, 1)     # a belly of thick green-grey glass
    v.ell(8, 9.2, 8, 5.4, 5.6, 5.4, ('magic_teal', 3), glow=True)          # the soul inside, pressing against the glass
    v.ell(7, 13.2, 9, 2.6, 1.6, 2.8, ('magic_teal', 4), glow=True)
    v.ell(5.5, 13.4, 11, 1.0, 1.0, 1.0, ('light_cool', 2), glow=True)
    for z in (4, 12): v.cyl(8, 8, 7.0 if z == 12 else 6.8, z, z + 1, ('clay', 3))      # clay bands round it
    v.cyl(8, 8, 3.6, 13, 16, ('clay', 3)); v.cyl(8, 8, 4.4, 16, 18, ('clay', 2))
    v.cyl(8, 8, 3.0, 18, 19, ('cloth_red', 3))
    v.box(7, 3, 15, 9, 14, 16, ('straw', 3))


@model('cage_beast', 2, 1, 30)
def _(v):
    """A poacher's cage of lashed poles on a sledge, a wild creature caught inside it, ears down."""
    wd = ('bark', 3); wd2 = ('wood_dark', 3)
    v.box(1, 2, 0, 31, 15, 3, wd2)
    v.ell(16, 9, 8, 7, 4.2, 5, ('fur_fox', 3)); v.ell(10, 10.5, 11, 3.6, 3, 3.2, ('fur_fox', 3))
    v.ell(8, 11, 14.5, 1, 1, 2, ('fur_fox', 2)); v.ell(12, 11, 14.5, 1, 1, 2, ('fur_fox', 2))
    v.box(8, 13, 11, 9, 14, 12, ('ink', 1)); v.box(11, 13, 11, 12, 14, 12, ('ink', 1)); v.ell(21, 10, 6, 3, 2, 2, ('fur_cream', 3))
    for x in range(2, 31, 5):
        v.box(x, 13, 3, x + 1, 15, 24, wd); v.box(x, 2, 3, x + 2, 4, 24, wd)
    for y in (2, 13): v.box(1, y, 22, 31, y + 2, 25, wd2)
    for x in (1, 29): v.box(x, 2, 22, x + 2, 15, 25, wd2)
    for x in range(2, 31, 6): v.box(x, 2, 24, x + 2, 15, 25, wd)          # the lid: poles across, open between them
    v.box(14, 14, 14, 18, 16, 18, ('iron', 3))


@model('soul_bench', 3, 1, 30, foot=[3, 1], glow=True, light='magic')
def _(v):
    """Where the souls are jarred: a trestle table with a row of empty jars, a funnel over a glowing bowl, a pot of wax and a coil of cord."""
    wd = ('wood', 3); wd2 = ('wood_dark', 3)
    for x in (4, 40): v.rod((x, 4, 0), (x + 3, 12, 12), 1.1, wd2); v.rod((x + 3, 4, 0), (x, 12, 12), 1.1, wd2)
    v.box(1, 2, 12, 47, 14, 15, wd, seam=('x', 6))
    for i, x in enumerate((6, 12, 18)):                                   # empty jars, corked, waiting
        v.cyl(x, 6, 2.6, 15, 22, ('ice', 3)); v.cyl(x, 6, 1.5, 22, 24, ('wood_light', 3))
    v.cyl(29, 8, 4.5, 15, 18, ('clay', 2)); v.cyl(29, 8, 3.6, 17, 18, ('magic_teal', 4), glow=True)
    v.cyl(29, 8, 1.0, 18, 24, ('iron', 3)); v.cyl(29, 8, 3.2, 24, 27, ('iron', 3), taper=-.6)
    v.cyl(39, 6, 2.6, 15, 19, ('cloth_red', 2)); v.cyl(39, 6, 2.0, 19, 20, ('cloth_red', 3))
    v.ell(40, 11, 16, 3, 2, 1, ('straw', 3))


@model('cart_cages', 3, 2, 34, foot=[3, 1])
def _(v):
    """A handcart piled with small cages for carrying creatures off, its shafts down on the ground."""
    wd = ('wood', 3); wd2 = ('wood_dark', 3)
    v.box(4, 8, 8, 40, 28, 11, wd, seam=('x', 4))
    v.box(4, 8, 11, 6, 28, 16, wd2); v.box(38, 8, 11, 40, 28, 16, wd2)
    for y in (6, 28): v.ycyl(y, y + 2, 20, 7, 7, wd2); v.ycyl(y, y + 2, 20, 7, 2, ('iron', 3))
    v.rod((40, 12, 9), (48, 10, 1), 1, wd2); v.rod((40, 24, 9), (48, 26, 1), 1, wd2)
    for (x, y, z, w) in ((7, 11, 11, 14), (22, 11, 11, 14), (13, 13, 22, 13)):
        v.box(x, y, z, x + w, y + 13, z + 11, ('ink', 1))
        for xx in range(x, x + w + 1, 3): v.box(xx, y + 12, z, xx + 1, y + 13, z + 11, ('bark', 3))
        v.box(x, y, z + 10, x + w + 1, y + 13, z + 11, ('bark', 3))
        v.ell(x + w / 2.0, y + 8, z + 3, 3, 2.5, 2.4, ('fur_cream', 3) if x != 22 else ('fur_fox', 3))


@model('snare', 1, 1, 10, solid=0)
def _(v):
    """A snare set on a run: a bent sapling held down by a trigger peg, the noose laid open on the grass."""
    v.rod((4, 6, 0), (6, 7, 9), .8, ('bark', 3)); v.rod((6, 7, 9), (12, 9, 3), .7, ('straw', 3))
    for a in range(10):
        t = a / 10 * math.tau; v.box(int(11 + 3 * math.cos(t)), int(11 + 2 * math.sin(t)), 0, int(11 + 3 * math.cos(t)) + 1, int(11 + 2 * math.sin(t)) + 1, 1, ('straw', 3))
    v.box(11, 8, 0, 13, 10, 3, ('wood', 3))


@model('crate_stack', 2, 1, 30, foot=[2, 1])
def _(v):
    """Crates of stolen goods stacked by a wall, one with its lid off and straw spilling out."""
    for (x, y, z, s) in ((1, 3, 0, 13), (16, 2, 0, 14), (6, 4, 13, 12)):
        v.box(x, y, z, x + s, y + 11, z + s, ('wood', 3), seam=('x', 4))
        v.box(x, y + 10, z, x + s, y + 11, z + s, ('wood', 3), seam=('z', 4))
        v.box(x, y + 10, z + 1, x + s, y + 11, z + 2, ('wood_dark', 2)); v.box(x, y + 10, z + s - 2, x + s, y + 11, z + s - 1, ('wood_dark', 2))
    v.box(17, 3, 14, 29, 12, 15, ('straw', 3)); v.box(19, 5, 15, 27, 10, 16, ('straw', 4))


@model('bonfire', 2, 2, 26, solid=1, glow=True, light='campfire')
def _(v):
    """The camp's great fire, built up on a ring of stones, with a spit over it."""
    for k in range(12):
        a = k / 12 * math.tau; v.ell(16 + 11 * math.cos(a), 16 + 9 * math.sin(a), 1.5, 2.4, 2.2, 1.8, ('stone', 3))
    for a in range(5):
        t = a / 5 * math.tau; v.rod((16 + 7 * math.cos(t), 16 + 5 * math.sin(t), 1), (16, 16, 9), 1.3, ('bark_dark', 3))
    v.ell(16, 16, 7, 5.5, 4.5, 5, ('fire', 3), glow=True); v.ell(16, 17, 12, 3.2, 2.6, 4.5, ('fire', 4), glow=True); v.ell(16, 18, 16, 1.6, 1.2, 2.6, ('fire', 5), glow=True)
    for x in (4, 28): v.rod((x, 16, 0), (x, 16, 20), 1, ('wood_dark', 3))
    v.xcyl(3, 30, 16, 20, 1, ('iron', 3))


# ==================================================================== the zones' own great pieces
# ---- Thornwood: the loggers
@model('log_pile', 3, 2, 30, foot=[3, 2])
def _(v):
    """Felled trunks stacked between stakes, their cut ends to the viewer, rings and all."""
    for x in (3, 45): v.cyl(x, 16, 2, 0, 28, ('bark_dark', 3))
    for row, (z, n) in enumerate(((5, 5), (13, 4), (21, 3))):
        for i in range(n):
            cx = 7 + i * 9 + row * 4.5
            v.ycyl(2, 28, cx, z, 4.6, ('bark', 3)); v.ycyl(28, 30, cx, z, 4.6, ('wood_light', 4)); v.ycyl(28, 30, cx, z, 2.2, ('wood_light', 3))


@model('saw_bench', 3, 1, 26, foot=[3, 1])
def _(v):
    """A sawhorse with a trunk across it, half cut through, the long saw still in the cut and a heap of sawdust under it."""
    for x in (8, 38):
        v.rod((x - 4, 3, 0), (x, 8, 12), 1.2, ('wood_dark', 3)); v.rod((x + 4, 3, 0), (x, 8, 12), 1.2, ('wood_dark', 3))
        v.rod((x - 4, 13, 0), (x, 8, 12), 1.2, ('wood_dark', 3)); v.rod((x + 4, 13, 0), (x, 8, 12), 1.2, ('wood_dark', 3))
    v.xcyl(1, 47, 8, 16, 4.4, ('bark', 3)); v.ycyl(3, 13, 46.5, 16, 4.4, ('wood_light', 4))
    v.box(24, 3, 12, 26, 13, 22, ('steel', 3)); v.box(23, 6, 21, 27, 10, 25, ('wood', 3))
    v.ell(25, 9, 0, 6, 4, 1.5, ('wood_light', 3))


@model('web_frame', 2, 1, 40, foot=[2, 1])
def _(v):
    """Where the goblins farm the web lurkers' silk: a frame of poles with a great web strung across it and a creature wrapped in it."""
    for x in (2, 30): v.cyl(x, 8, 1.6, 0, 38, ('bark_dark', 3))
    v.box(1, 7, 36, 32, 9, 38, ('bark_dark', 3))
    silk = ('cloth_white', 2)
    for k in range(8):                                                     # the spokes, out to the frame
        a = k / 8 * math.tau
        for t in range(2, 15):
            x = int(round(16 + math.cos(a) * t)); z = int(round(21 + math.sin(a) * t))
            if 3 <= x <= 29 and 1 <= z <= 35: v.box(x, 8, z, x + 1, 9, z + 1, silk)
    for r in (5, 9, 13):                                                   # and the spiral, as three loops
        for k in range(int(r * 6)):
            a = k / (r * 6) * math.tau; x = int(round(16 + math.cos(a) * r)); z = int(round(21 + math.sin(a) * r))
            if 3 <= x <= 29: v.box(x, 8, z, x + 1, 9, z + 1, silk)
    v.ell(21, 9.5, 14, 3.0, 2.2, 5.5, ('cloth_white', 3)); v.ell(21, 11, 17, 1.2, 1, 1.2, ('fur_fox', 3))


# ---- Emberleaf: the reavers who burned the farms
@model('ruin_cottage', 4, 3, 44, foot=[4, 2])
def _(v):
    """A farmhouse burned to its walls: the stone shell standing, the roof fallen in, charred rafters left against the sky."""
    st = ('stone_warm', 3); ch = ('coal', 2)
    x0, x1, y0, y1 = 6, 58, 8, 40
    v.box(x0, y0, 0, x1, y1, 24, st, seam=('z', 6)); v.cut(x0 + 4, y0 + 4, 2, x1 - 4, y1 - 4, 30)
    v.box(x0 + 4, y0 + 4, 0, x1 - 4, y1 - 4, 2, ch)
    for x, top in ((x0, 30), (x0 + 12, 22), (x1 - 14, 20), (x1 - 4, 28)): v.cut(x, y1 - 4, top - 8, x + 8, y1, 40)
    v.cut(x0 + 20, y1 - 4, 14, x0 + 34, y1, 30); v.cut(26, y1 - 4, 0, 36, y1, 16)
    v.box(x0, y0 + 16, 24, x0 + 4, y0 + 22, 38, st); v.box(x0 + 1, y0 + 17, 38, x0 + 3, y0 + 21, 41, st)        # the chimney stack still standing
    for (a, b) in (((12, 12, 26), (40, 34, 10)), ((22, 10, 30), (48, 26, 4)), ((30, 14, 34), (54, 12, 22))):
        v.rod(a, b, 1.4, ch)
    for x, y in ((18, 22), (40, 20), (30, 30)): v.ell(x, y, 3, 3, 2.5, 2, ('ember', 2), glow=True)
    v.box(12, y1, 4, 18, y1 + 1, 12, ('ink', 1)); v.box(44, y1, 4, 50, y1 + 1, 12, ('ink', 1))


@model('mill_burnt', 4, 3, 96, foot=[4, 2])
def _(v):
    """The Cinder Mill: a tall stone tower mill, its cap burned away, two sails left, broken and black, the door kicked in."""
    st = ('stone_warm', 3); ch = ('coal', 2)
    v.cyl(32, 24, 15, 0, 62, st, taper=.25)
    for z in range(6, 60, 9): v.cyl(32, 24, 15.2 - z * .06, z, z + 1, ('stone_warm', 2))
    v.cyl(32, 24, 11, 60, 66, ch)
    v.box(26, 34, 0, 38, 40, 14, ('ink', 1)); v.box(28, 37, 0, 36, 40, 12, ('ink', 1))
    v.ycyl(36, 42, 32, 52, 2.4, ('coal', 3))
    v.rod((32, 41, 52), (8, 41, 84), 1.6, ch); v.rod((32, 41, 52), (52, 41, 30), 1.6, ch)
    for t in range(1, 6):
        x = 32 - 4.8 * t; z = 52 + 6.4 * t; v.box(int(x) - 2, 41, int(z) - 1, int(x) + 3, 42, int(z) + 1, ('wood_dark', 2))
    for x, y, z in ((24, 30, 64), (40, 20, 66)): v.ell(x, y, z, 2.5, 2, 1.5, ('ember', 2), glow=True)
    v.box(4, 38, 0, 16, 46, 5, ('cloth_brown', 3)); v.box(6, 40, 5, 14, 44, 8, ('cloth_brown', 3))


@model('crow_perch', 1, 1, 56)
def _(v):
    """A gibbet the Crow Callers set their birds on: a tall post with an arm, three crows along it and one more on top."""
    v.cyl(5, 8, 1.6, 0, 50, ('wood_dark', 3)); v.box(5, 7, 44, 16, 9, 46, ('wood_dark', 3))
    for x, z in ((9, 46), (14, 46), (5, 50)):
        v.ell(x, 8.5, z + 2.2, 1.8, 1.4, 2.2, ('cloth_black', 3)); v.ell(x + 1, 9, z + 4.4, 1.1, 1, 1.1, ('cloth_black', 3)); v.box(x + 2, 9, z + 4, x + 3, 10, z + 5, ('gold', 4))
    v.box(14, 7, 34, 15, 9, 44, ('straw', 3)); v.ell(14.5, 8, 32, 2, 1.5, 2.5, ('cloth_brown', 3))


# ---- the Tidelands: the pirates
@model('ship_moored', 9, 4, 80, foot=[8, 2])
def _(v):
    """The pirates' sloop at its mooring: a black hull with a red stripe, a deck of planks, a hatch, a single mast with its sail furled and
    a black flag at the top, a gangplank down to the jetty on its near side."""
    W = 144; X, Y, Z = v._grid()
    cx = 72.0; half = 66.0
    u = np.clip((X - cx) / half, -1, 1)                                   # -1 the stern (left), +1 the bow (right): the bow comes to a point
    beam = np.where(u > 0, 15.0 * np.clip(1 - u ** 1.5, 0, 1) ** 0.7, 15.0 * np.clip(1 - (-u) ** 4, 0, 1) ** 0.5); keel = 2 + 6 * np.abs(u) ** 2
    hull = (np.abs(Y - 32) <= beam * np.clip((Z - keel) / 14.0 + .55, 0, 1)) & (Z >= keel) & (Z < 20)
    v._set(hull, ('cloth_black', 2), nrm=(np.zeros_like(X), (Y - 32) / 15.0, np.ones_like(X) * .4))
    v._set(hull & (Z >= 14) & (Z < 16), ('cloth_red', 2), nrm=(np.zeros_like(X), (Y - 32) / 15.0, np.ones_like(X) * .4))
    deck = (np.abs(Y - 32) <= beam - 1.5) & (Z >= 18) & (Z < 20) & (np.abs(X - cx) < half - 2)
    v._set(deck, ('wood', 3))
    for x in range(14, 132, 6): v.box(x, 20, 19, x + 1, 45, 20, ('wood', 2))
    v.box(40, 27, 20, 54, 37, 23, ('wood_dark', 3))
    v.cyl(78, 32, 2.0, 20, 78, ('wood_dark', 3))
    v.xcyl(52, 104, 33, 58, 2.6, ('cloth_white', 3)); v.xcyl(60, 96, 33, 70, 1.4, ('wood_dark', 3))
    v.box(80, 32, 70, 92, 33, 77, ('cloth_black', 2)); v.box(84, 32, 72, 87, 33, 75, ('cloth_white', 4))
    v.box(14, 24, 20, 34, 40, 28, ('wood_dark', 3)); v.box(16, 26, 28, 32, 38, 29, ('wood', 3))
    v.rod((132, 32, 20), (143, 32, 30), 1.2, ('wood_dark', 3))
    v.box(60, 46, 4, 70, 64, 6, ('wood', 3))
    for x in (60, 69): v.box(x, 46, 6, x + 1, 64, 9, ('wood_dark', 3))


@model('pier', 3, 2, 22, solid=0)
def _(v):
    """A length of jetty on piles: planks across two beams, a mooring post at its end."""
    for x in (3, 21, 39):
        for y in (3, 28): v.cyl(x, y, 2, 0, 12, ('bark_dark', 3))
    v.box(0, 2, 10, 48, 30, 13, ('wood', 3), seam=('x', 4))
    v.cyl(44, 28, 2.4, 13, 21, ('bark_dark', 3)); v.cyl(44, 28, 2.8, 17, 18, ('straw', 3))


@model('ruin_wall', 3, 1, 44, foot=[3, 1])
def _(v):
    """A length of an old fort's curtain wall, its top broken away, weed in the gaps, the sea having had it for years."""
    st = ('stone', 3)
    v.box(0, 3, 0, 48, 14, 34, st, seam=('z', 5))
    for x in range(0, 48, 8): v.box(x, 12, 0, x + 1, 14, 34, ('stone', 2))
    for x, top in ((0, 34), (8, 26), (16, 30), (24, 18), (32, 22), (40, 32)): v.cut(x, 0, top, x + 8, 16, 44)
    for x, z in ((6, 30), (30, 16), (42, 28)): v.box(x, 13, z, x + 3, 15, z + 2, ('leaf_dark', 3))
    for x, z in ((10, 4), (36, 6)): v.ell(x, 14, z, 2, 1, 2, ('water_teal', 4))


@model('ruin_keep', 3, 3, 76, foot=[3, 3])
def _(v):
    """The Drowned Fort's keep: a square stone tower half fallen, one corner still to its battlements, the rest open to the sky."""
    st = ('stone', 3)
    v.box(2, 2, 0, 46, 46, 48, st, seam=('z', 6)); v.cut(6, 6, 2, 42, 42, 80)
    v.box(6, 6, 0, 42, 42, 2, ('stone', 2))
    v.box(2, 2, 48, 18, 18, 66, st, seam=('z', 6)); v.cut(6, 6, 48, 18, 18, 80)
    for x in range(2, 18, 5): v.box(x, 2, 66, x + 3, 6, 70, st)
    for x, top in ((18, 40), (26, 28), (34, 36)): v.cut(x, 42, top, x + 8, 46, 80)
    v.cut(18, 42, 0, 28, 46, 20)
    v.box(30, 24, 2, 38, 34, 8, ('stone', 2)); v.box(10, 30, 2, 16, 36, 5, ('stone', 2))
    masonry(v, 'stone'); v.box(26, 45, 24, 34, 47, 28, ('leaf_dark', 3)); v.box(28, 45, 14, 31, 47, 24, ('leaf_dark', 2)); v.box(8, 45, 34, 12, 47, 46, ('ink', 1)); v.box(36, 45, 14, 40, 47, 26, ('ink', 1)); v.ell(8, 44, 1, 6, 4, 3, ('leaf_dark', 3)); v.ell(40, 45, 1, 5, 3, 2, ('stone', 2)); v.box(3, 45, 48, 14, 47, 50, ('leaf_dark', 3))


@model('beacon_false', 2, 2, 48, solid=1, glow=True, light='brazier')
def _(v):
    """The wreckers' false beacon: a fire basket on a tall tripod, lit on the cliff to draw ships onto the rocks."""
    for a in range(3):
        t = a / 3 * math.tau + .5; v.rod((16 + 11 * math.cos(t), 16 + 9 * math.sin(t), 0), (16, 16, 34), 1.3, ('wood_dark', 3))
    v.cyl(16, 16, 6, 34, 40, ('iron', 2)); v.cut(12, 12, 38, 20, 20, 41)
    v.ell(16, 17, 42, 5, 4, 4, ('fire', 3), glow=True); v.ell(16, 18, 45, 2.6, 2, 3.5, ('fire', 5), glow=True)


# ---- the Mire: the bog witches
@model('cauldron', 2, 2, 30, solid=1, glow=True, light='magic')
def _(v):
    """A witch's cauldron on three legs over a peat fire, green and bubbling, a bone ladle over its rim."""
    for a in range(3):
        t = a / 3 * math.tau; v.rod((16 + 9 * math.cos(t), 16 + 7 * math.sin(t), 0), (16 + 7 * math.cos(t), 16 + 5 * math.sin(t), 8), 1, ('iron', 2))
    v.ell(16, 17, 3, 6, 4.5, 2.5, ('fire', 3), glow=True)
    X, Y, Z = v._grid(); pot = ((X - 16) ** 2 / 100 + (Y - 16) ** 2 / 72 + (Z - 14) ** 2 / 64 <= 1) & (Z >= 7) & (Z < 20)
    v._set(pot, ('iron', 2), nrm=((X - 16) / 100, (Y - 16) / 72, (Z - 14) / 64))
    v.cyl(16, 16, 9.2, 18, 20, ('iron', 3), ry=8.2); v.cyl(16, 16, 7.6, 18, 20, ('magic_green', 3), glow=True, ry=6.8)
    for x, y in ((13, 14), (19, 17), (16, 19)): v.ell(x, y, 20.5, 1.6, 1.3, 1.2, ('magic_green', 4), glow=True)
    v.rod((22, 12, 19), (30, 6, 28), .9, ('fur_cream', 3))


@model('pump_rig', 3, 3, 70, foot=[3, 2])
def _(v):
    """A drainage pump the witches set to empty the bog: a frame of black timber, a great beam rocking on a post, the pump's iron barrel
    sunk in the mud and a wooden trough running the water off."""
    wd = ('bark_dark', 3); ir = ('iron', 2)
    for x, y in ((6, 8), (42, 8), (6, 40), (42, 40)): v.cyl(x, y, 2, 0, 40, wd)
    for z in (14, 38): v.box(4, 6, z, 46, 10, z + 2, wd); v.box(4, 38, z, 46, 42, z + 2, wd); v.box(4, 6, z, 8, 42, z + 2, wd); v.box(42, 6, z, 46, 42, z + 2, wd)
    v.cyl(24, 24, 3, 0, 56, wd)
    v.rod((2, 24, 52), (46, 24, 62), 2.0, wd)
    v.cyl(36, 24, 5, 0, 22, ir); v.cyl(36, 24, 6, 20, 23, ir); v.rod((36, 24, 22), (44, 24, 60), .9, ir)
    v.box(30, 38, 8, 34, 48, 11, ('wood', 2)); v.box(29, 46, 0, 35, 48, 10, ('wood', 2))
    v.ell(32, 46, 1, 4, 2, 1, ('water_swamp', 5))
    v.box(4, 24, 50, 7, 27, 56, ('stone', 3))


@model('totem_hex', 1, 1, 46)
def _(v):
    """A hex totem the bog witches plant at the edge of their ground: a post wound with reeds, a skull, and charms that glow."""
    v.cyl(8, 8, 2, 0, 38, ('bark_dark', 3))
    for z in range(6, 34, 6): v.cyl(8, 8, 2.4, z, z + 2, ('reed', 2))
    v.ell(8, 8.5, 41, 3, 2.6, 3, ('fur_cream', 3)); v.box(6, 11, 40, 7, 12, 42, ('magic_green', 4), glow=True); v.box(9, 11, 40, 10, 12, 42, ('magic_green', 4), glow=True)
    for x, z in ((4, 30), (12, 26)): v.ell(x, 9, z, 1.2, 1, 1.6, ('magic_green', 3), glow=True); v.box(x, 8, z + 1, x + 1, 9, z + 6, ('reed', 2))


# ---- the Sporelands: the spore farmers
@model('spore_bed', 3, 2, 22, foot=[3, 1])
def _(v):
    """A raised bed of black mulch in a plank frame, planted in rows with purple spore caps grown from the creatures' remains."""
    v.box(1, 2, 0, 47, 30, 5, ('wood_dark', 3)); v.box(3, 4, 4, 45, 28, 6, ('soil', 1))
    r = random.Random(4)
    for row, y in enumerate((8, 15, 22)):
        for i in range(6):
            x = 6 + i * 7 + (row % 2) * 3; h = r.randint(3, 6)
            v.cyl(x, y, 1, 6, 6 + h, ('fur_cream', 3)); v.ell(x, y, 6 + h + 1, 3, 2.4, 1.8, ('cloth_purple', 3) if (i + row) % 3 else ('magic_pink', 3))


@model('spore_vat', 2, 2, 40, solid=1, glow=True, light='magic')
def _(v):
    """A tall vat of cask staves where the spores are brewed, a ladder up its side, pink mist spilling over its rim."""
    v.cyl(16, 16, 12, 0, 32, ('wood', 3)); v.cyl(16, 16, 12.3, 4, 6, ('iron', 2)); v.cyl(16, 16, 12.3, 24, 26, ('iron', 2))
    v.cyl(16, 16, 10.5, 30, 32, ('magic_pink', 3), glow=True)
    for x, y, z in ((11, 14, 33), (20, 18, 34), (15, 20, 35)): v.ell(x, y, z, 3, 2.5, 2, ('magic_pink', 4), glow=True)
    for z in range(3, 30, 4): v.box(27, 25, z, 31, 27, z + 1, ('wood_dark', 3))
    v.box(27, 25, 0, 28, 27, 32, ('wood_dark', 3)); v.box(30, 25, 0, 31, 27, 32, ('wood_dark', 3))


# ---- the Windsteppe: the Khan's raiders
@model('yurt_great', 5, 4, 64, foot=[5, 3])
def _(v):
    """The Khan's own tent: a great round tent of red felt over a lattice, ringed with a band of gold cloth, horse tails on the poles at
    its crown and a carved door."""
    v.cyl(40, 32, 34, 0, 26, ('cloth_red', 3), ry=26)
    for k in range(22): v.cyl(40, 32, max(1.0, 34 - k * 1.5), 26 + k, 27 + k, ('cloth_red', 3) if k % 5 else ('cloth_red', 2), ry=max(1.0, 26 - k * 1.15))
    v.cyl(40, 32, 34.4, 18, 22, ('gold', 3), ry=26.4); v.cyl(40, 32, 34.4, 4, 5, ('gold', 3), ry=26.4)
    v.box(33, 54, 0, 47, 60, 20, ('wood_dark', 3)); v.box(35, 58, 0, 45, 60, 17, ('ink', 1))
    for x in (32, 48): v.cyl(x, 58, 1.4, 0, 22, ('gold', 3))
    for dx in (-5, 0, 5):
        v.cyl(40 + dx, 32, .9, 46, 62, ('wood_dark', 3)); v.ell(40 + dx, 32.5, 56, 1.6, 1.2, 5, ('fur_cream', 2))


@model('corral', 4, 3, 26, foot=None, solid=0)
def _(v):
    """A corral of lashed rails where the raiders pen the creatures they have run down, two of them inside with their heads low."""
    wd = ('wood', 3)
    for x in range(2, 64, 10):
        for y in (3, 44): v.cyl(x, y, 1.6, 0, 18, wd)
    for y in range(3, 45, 10):
        for x in (2, 62): v.cyl(x, y, 1.6, 0, 18, wd)
    for z in (7, 14):
        v.box(1, 2, z, 63, 4, z + 2, wd); v.box(1, 43, z, 63, 45, z + 2, wd); v.box(1, 2, z, 3, 45, z + 2, wd); v.box(61, 2, z, 63, 45, z + 2, wd)
    for (x, y, c) in ((22, 20, ('fur_fox', 3)), (42, 28, ('fur_cream', 3))):
        v.ell(x, y, 8, 8, 5, 5, c); v.ell(x - 8, y + 2, 6, 3.5, 3, 3, c)
        for lx in (x - 4, x + 4): v.box(int(lx), y + 2, 0, int(lx) + 2, y + 4, 5, c)
    v.box(28, 42, 0, 38, 45, 3, ('wood_dark', 3))


@model('war_drum', 2, 2, 34)
def _(v):
    """A war drum of hide stretched over a hollow log, on a stand, with two bone beaters laid across it."""
    for x in (4, 28): v.rod((x, 8, 0), (x, 16, 16), 1.2, ('wood_dark', 3)); v.rod((x, 24, 0), (x, 16, 16), 1.2, ('wood_dark', 3))
    v.cyl(16, 16, 11, 14, 26, ('wood', 3)); v.cyl(16, 16, 11.4, 24, 26, ('fur_cream', 3)); v.cyl(16, 16, 11.4, 15, 17, ('cloth_red', 3))
    v.rod((9, 12, 27), (22, 20, 27), .9, ('fur_cream', 2)); v.rod((10, 20, 27), (23, 12, 27), .9, ('fur_cream', 2))


# ---- the Sunscorch: the diggers
def pit(v, rock):
    """An open dig seen from above: no walls stand up out of the ground. What shows is the far wall of the pit dropping away under its lip,
    the floor of old paving at the bottom, the shoring timbers, a ladder down and a sieve frame left at the edge."""
    a, b, c = (rock, 2), (rock, 1), (rock, 3)
    v.box(8, 10, 0, 72, 58, 1, b, seam=('x', 8))                         # the floor
    X, Y, Z = v._grid(); fl = (Z < 1) & (v.m >= 0); k = np.floor((Y - 10) / 8); o = X + k * 6; h = rnd(k, np.floor(o / 11)); d_ = np.minimum(np.minimum(X - 8, 71 - X), np.minimum(Y - 10, 57 - Y)); n = blobs(X, Y, 10, 4.) - np.clip(d_ / 22, 0, .5)      # old paving, half under the dirt still
    v._set(fl & (h < .4), a); v._set(fl & (h > .85), c); v._set(fl & ((o % 11 < 1) | ((Y - 10) % 8 < 1)), (rock, 1)); v._set(fl & (n > .3), ('soil', 3)); v._set(fl & (n > .3) & (rnd(X, Y) > .9), ('soil', 4)); v._set(fl & (n > .3) & (n < .34), ('soil', 2))
    v.box(8, 8, 0, 72, 10, 12, a)                                          # the far wall, under the lip
    for x in range(8, 72, 9): v.box(x, 8, 0, x + 1, 10, 12, (rock, 1))
    v.box(7, 8, 0, 8, 58, 12, a); v.box(72, 8, 0, 73, 58, 12, a)           # the side walls, seen edge on
    for x in range(12, 70, 16): v.box(x, 10, 0, x + 2, 12, 12, ('wood', 3))     # shoring against the far wall
    v.box(12, 22, 1, 18, 34, 5, c); v.box(44, 30, 1, 54, 40, 7, c)         # old stones turned up
    for z in range(2, 12, 3): v.box(62, 11, z, 68, 12, z + 1, ('wood', 3))
    v.box(62, 10, 0, 63, 12, 13, ('wood_dark', 3)); v.box(67, 10, 0, 68, 12, 13, ('wood_dark', 3))
    v.box(24, 58, 0, 40, 64, 3, ('wood', 3)); v.box(26, 59, 3, 38, 63, 4, ('straw', 2))


@model('dig_pit', 5, 4, 16, foot=None, solid=0)
def _(v): pit(v, 'sandstone')


@model('dig_pit_slate', 5, 4, 16, foot=None, solid=0)
def _(v): pit(v, 'slate')


@model('winch', 2, 2, 56, foot=[2, 1])
def _(v):
    """A digger's winch: a tall A-frame of poles over the pit's edge, a rope from its pulley down to a full basket."""
    wd = ('wood', 3)
    v.rod((3, 4, 0), (16, 14, 50), 1.4, wd); v.rod((29, 4, 0), (16, 14, 50), 1.4, wd); v.rod((16, 28, 0), (16, 14, 50), 1.4, wd)
    v.ycyl(12, 17, 16, 48, 2.5, ('iron', 3)); v.box(16, 16, 14, 17, 17, 47, ('straw', 3))
    v.cyl(16, 17, 5, 8, 14, ('straw', 3)); v.cyl(16, 17, 4, 13, 15, ('sandstone', 3))
    v.xcyl(4, 28, 8, 10, 2, ('wood_dark', 3))


@model('stall_cages', 4, 2, 52, foot=[4, 1])
def _(v):
    """A creature trader's stall: an awning of striped cloth on poles over a counter stacked with small cages, a creature in each."""
    wd = ('wood', 3)
    for x in (3, 61): v.cyl(x, 6, 1.6, 0, 44, wd); v.cyl(x, 28, 1.6, 0, 40, wd)
    for k in range(8):
        v.box(0, k * 4, 40 + (8 - k) // 2, 64, k * 4 + 4, 42 + (8 - k) // 2, ('cloth_orange', 3) if k % 2 else ('cloth_white', 3))
    v.box(4, 18, 0, 60, 30, 12, ('wood', 3), seam=('x', 7))
    for i, x in enumerate((7, 21, 35, 49)):
        z = 12; v.box(x, 18, z, x + 11, 28, z + 10, ('ink', 1))
        for xx in range(x, x + 12, 3): v.box(xx, 27, z, xx + 1, 28, z + 10, ('bark', 3))
        v.box(x, 18, z + 9, x + 12, 28, z + 10, ('bark', 3))
        v.ell(x + 5.5, 24, z + 3, 3, 2.2, 2.4, (('fur_fox', 3), ('fur_cream', 3), ('magic_teal', 3), ('leaf', 3))[i])


# ---- the Ashen Barrens: the grave robbers
@model('grave_open', 2, 1, 22, foot=None, solid=0)
def _(v):
    """A grave dug open: the hole, its headstone knocked aslant, the spoil heaped beside it and a spade left in it."""
    v.box(2, 2, 0, 30, 15, 3, ('soil', 3)); v.cut(6, 4, 1, 22, 13, 4); v.box(6, 4, 0, 22, 13, 1, ('ink', 1))
    v.rod((25, 6, 2), (28, 8, 18), 2.2, ('stone', 3))
    v.ell(26, 12, 3, 4, 3, 3, ('soil', 3))
    v.rod((10, 8, 0), (13, 11, 16), .8, ('wood', 3)); v.box(9, 7, 0, 12, 10, 4, ('iron', 3))


@model('spoil_heap', 2, 2, 20, foot=[2, 1])
def _(v):
    """A heap of grave dirt with bones and a broken coffin lid thrown on it."""
    v.ell(16, 18, 2, 14, 11, 10, ('soil', 3)); v.cut(0, 0, 0, 32, 32, 2)
    v.box(8, 14, 9, 22, 20, 11, ('wood_dark', 2))
    for x, y, z in ((10, 24, 6), (20, 22, 8), (14, 18, 11)): v.rod((x, y, z), (x + 4, y + 1, z + 1), .8, ('fur_cream', 3))
    v.ell(22, 26, 5, 2, 1.8, 2, ('fur_cream', 3))


@model('bone_cart', 3, 2, 30, foot=[3, 1])
def _(v):
    """A dead-cart heaped with bones and skulls, its shafts down."""
    wd = ('bark_dark', 3)
    v.box(4, 8, 8, 40, 28, 18, wd, seam=('x', 4)); v.cut(6, 10, 10, 38, 26, 19)
    for y in (6, 28): v.ycyl(y, y + 2, 20, 7, 7, wd)
    r = random.Random(7)
    for i in range(14):
        x = r.uniform(9, 35); y = r.uniform(12, 24); z = r.uniform(14, 20)
        if i % 4 == 0: v.ell(x, y, z + 1, 2.2, 2, 2.2, ('fur_cream', 3))
        else: v.rod((x, y, z), (x + r.uniform(-4, 4), y + r.uniform(-2, 2), z + 1), .9, ('fur_cream', 3))
    v.rod((40, 12, 9), (48, 10, 1), 1, wd); v.rod((40, 24, 9), (48, 26, 1), 1, wd)


# ---- the Cinderpeaks: the pyre cult
@model('chained_drake', 4, 3, 46, foot=[3, 2])
def _(v):
    """A young drake chained to an iron stake by the neck and a hind leg, wings bound, head low: what the cult keeps for its fires."""
    sc = ('leaf_red', 3); bel = ('cloth_orange', 3)
    v.ell(30, 26, 10, 14, 9, 8, sc); v.ell(30, 30, 6, 11, 5, 4, bel)
    v.rod((18, 26, 12), (8, 30, 16), 3.2, sc); v.ell(6, 32, 15, 5, 4, 4, sc); v.box(2, 34, 14, 4, 36, 16, ('fire', 4), glow=True)
    v.box(4, 34, 18, 6, 35, 19, ('fire', 4), glow=True)
    v.rod((42, 26, 10), (58, 22, 4), 2.6, sc); v.rod((58, 22, 4), (62, 14, 2), 1.6, sc)
    for lx, ly in ((22, 34), (38, 34), (24, 20), (40, 20)): v.box(lx, ly, 0, lx + 3, ly + 3, 6, sc)
    v.ell(30, 24, 18, 10, 6, 3, ('leaf_red', 2)); v.box(24, 20, 17, 36, 30, 18, ('iron', 2))
    for x, y, z in ((6, 30, 12), (38, 34, 2)):
        v.rod((x, y, z), (16, 44, 2), .8, ('iron', 2))
    v.cyl(16, 44, 1.8, 0, 14, ('iron', 3))


@model('forge_great', 4, 3, 72, foot=[4, 2], glow=True, light='brazier')
def _(v):
    """The cult's forge: a stone hearth with a roaring fire, a tall chimney, a bellows at its side and an anvil before it."""
    st = ('basalt', 4)
    v.box(6, 8, 0, 46, 34, 22, st, seam=('z', 6)); v.box(4, 6, 22, 48, 36, 25, ('basalt', 3))
    v.cut(14, 26, 4, 38, 36, 18); v.box(14, 26, 4, 38, 30, 18, ('fire', 3), glow=True); v.ell(26, 30, 8, 9, 3, 5, ('fire', 4), glow=True)
    v.box(18, 12, 25, 32, 26, 70, st, seam=('z', 6)); v.box(17, 11, 66, 33, 27, 70, ('basalt', 3))
    masonry(v, 'basalt', 8, 6); v.box(12, 34, 18, 40, 36, 21, ('iron', 3)); v.box(17, 25, 40, 33, 27, 43, ('iron', 2)); [v.box(x, 34, 1, x + 3, 36, 4, ('fire', 4), glow=True) for x in (17, 24, 31)]
    v.box(48, 14, 10, 60, 28, 16, ('leather', 3)); v.box(56, 16, 16, 62, 26, 18, ('wood', 3))
    v.box(22, 40, 0, 32, 46, 8, ('iron', 2)); v.box(18, 40, 8, 36, 46, 12, ('iron', 3)); v.box(34, 41, 9, 40, 45, 11, ('iron', 3))


@model('chain_post', 1, 1, 30)
def _(v):
    """An iron stake with a heavy chain coiled at its foot."""
    v.cyl(8, 8, 2, 0, 26, ('iron', 2)); v.cyl(8, 8, 3, 24, 28, ('iron', 3))
    for k in range(10):
        a = k / 10 * math.tau; v.ell(8 + 5 * math.cos(a), 9 + 4 * math.sin(a), 1, 1.4, 1.2, 1, ('iron', 3))


# ---- the Crystal Reaches: the miners
@model('crane_mine', 4, 3, 110, foot=[3, 2])
def _(v):
    """A mining crane: a lattice tower of iron-bound timber, a long jib out over the cut, a bucket hanging on its chain, a windlass at its foot."""
    wd = ('wood_dark', 3); ir = ('iron', 3)
    for x, y in ((10, 14), (26, 14), (10, 30), (26, 30)): v.box(x, y, 0, x + 3, y + 3, 84, wd)
    for z in range(6, 84, 12):
        v.box(10, 14, z, 29, 17, z + 2, ir); v.box(10, 30, z, 29, 33, z + 2, ir)
        v.rod((11, 31, z), (27, 31, z + 12), .8, wd)
    v.box(6, 10, 84, 34, 38, 88, wd)
    v.rod((18, 24, 88), (62, 24, 100), 1.8, wd); v.rod((18, 24, 88), (2, 24, 92), 1.6, wd); v.box(0, 18, 86, 8, 30, 96, ('stone', 3))
    v.box(61, 24, 30, 62, 25, 99, ('iron', 2))
    v.cyl(61.5, 24.5, 5, 22, 30, ir); v.cyl(61.5, 24.5, 4, 29, 31, ('crystal_blue', 4))
    v.xcyl(30, 44, 40, 6, 3.4, wd); v.box(30, 36, 0, 32, 44, 8, wd); v.box(42, 36, 0, 44, 44, 8, wd)


@model('claim_stake', 1, 1, 30)
def _(v):
    """A claim stake: a post driven into the crystal ground with a ragged pennant and a tally of notches."""
    v.cyl(5, 8, 1.4, 0, 28, ('wood_dark', 3))
    v.box(6, 8, 20, 14, 9, 27, ('cloth_navy', 3)); v.box(14, 8, 22, 16, 9, 25, ('cloth_navy', 3))
    for z in (6, 9, 12): v.box(4, 9, z, 6, 10, z + 1, ('wood_light', 4))


@model('crystal_heap', 2, 1, 22, foot=[2, 1], glow=True, light='crystal')
def _(v):
    """Raw crystal broken out of the cut and heaped for carting, still glowing faintly."""
    v.ell(16, 9, 2, 14, 6, 6, ('slate', 3)); v.cut(0, 0, 0, 32, 16, 2)
    for x, z, h, c in ((8, 4, 10, ('crystal_blue', 3)), (16, 6, 14, ('crystal_violet', 3)), (24, 4, 9, ('crystal_blue', 4)), (12, 8, 8, ('crystal_pink', 3))):
        v.cyl(x, 9, 2.4, z, z + h, c, taper=.7, glow=True)


# ---- the Frostfangs: the trolls
@model('barrow_mound', 4, 3, 36, foot=[4, 2])
def _(v):
    """A barrow: a long mound of turf and snow with a stone-framed door in its end, the door stone dragged aside by the diggers."""
    X, Y, Z = v._grid()
    m = ((X - 32) ** 2 / 900 + (Y - 22) ** 2 / 360 + Z ** 2 / 400 <= 1)
    v._set(m, ('snow', 5), nrm=((X - 32) / 900, (Y - 22) / 360, Z / 400))
    v._set(m & (Z < 6), ('stone', 3), nrm=((X - 32) / 900, (Y - 22) / 360, Z / 400))
    v.box(26, 36, 0, 38, 42, 16, ('stone', 3)); v.box(28, 38, 0, 36, 43, 13, ('ink', 1))
    v.box(40, 40, 0, 50, 46, 10, ('stone', 2))
    for x in (24, 38): v.box(x, 38, 0, x + 2, 43, 18, ('stone', 2))


@model('try_pot', 2, 2, 30, solid=1, glow=True, light='campfire')
def _(v):
    """A sealers' try-pot: a great iron pot set in a ring of stones over a fire, rendering fat, with a long ladle."""
    for k in range(10):
        a = k / 10 * math.tau; v.ell(16 + 12 * math.cos(a), 16 + 10 * math.sin(a), 3, 3, 2.6, 3, ('stone', 3))
    v.ell(16, 18, 3, 6, 4, 2.4, ('fire', 3), glow=True)
    X, Y, Z = v._grid(); pot = ((X - 16) ** 2 / 81 + (Y - 16) ** 2 / 64 + (Z - 12) ** 2 / 64 <= 1) & (Z >= 6) & (Z < 18)
    v._set(pot, ('iron', 2), nrm=((X - 16) / 81, (Y - 16) / 64, (Z - 12) / 64))
    v.cyl(16, 16, 8.4, 16, 18, ('iron', 3), ry=7.4); v.cyl(16, 16, 7, 16, 18, ('straw', 4), ry=6)
    v.rod((22, 12, 17), (31, 4, 26), .9, ('wood', 3))


for _s in STYLES:
    model('wall_' + _s, 3, 1, 40, foot=[3, 1])(wall(_s))
    model('wallv_' + _s, 1, 3, 40, foot=[1, 3])(wallv(_s))
    model('tower_' + _s, 2, 2, 78, foot=[2, 2])(tower(_s))
    model('gate_' + _s, 4, 1, 58, solid=0)(gate(_s))
    model('hut_' + _s, 4, 3, 44, foot=[4, 2])(hut(_s))
    model('rack_' + _s, 2, 1, 34, foot=[2, 1])(rack(_s))


# ==================================================================== building and installing
def build(names=None):
    out = {}
    for name, (fn, tw, th, h, meta) in MODELS.items():
        if name.startswith('_') or (names and name not in names): continue
        v = Vox(tw, th, h); fn(v); out[name] = v.render()
    return out


def layout(items, width=512, pad=1):
    """Shelf-packs the new cells from BAND_Y down, in the order given (sorted by height, so the rows are tight). Deterministic."""
    out = {}; x = 0; y = BAND_Y; row_h = 0
    for name, w, h in items:
        if x + w > width: x = 0; y += row_h + pad; row_h = 0
        out[name] = (x, y); x += w + pad; row_h = max(row_h, h)
    return out, y + row_h


def install():
    imgs = build()
    items = sorted([(k, im.width, im.height) for k, im in imgs.items()], key=lambda t: (-t[2], t[0]))
    pos, end = layout(items)
    a = Image.open(ATLAS).convert('RGBA')
    a = a.crop((0, 0, a.width, BAND_Y))                                  # this band is drawn fresh every time
    big = Image.new('RGBA', (a.width, end + 1)); big.paste(a, (0, 0)); a = big
    props = json.load(open(P('data/props.json')))
    for k in [k for k in props if props[k].get('band') == 97]: del props[k]
    for k, im in imgs.items():
        x, y = pos[k]; a.alpha_composite(im, (x, y)); meta = MODELS[k][4]
        props[k] = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'solid': meta['solid'], 'harvest': meta['harvest'], 'hp': meta['hp'], 'sway': False,
                    'glow': meta['glow'], 'foot': meta['foot'], 'band': 97}
        if meta['light']: props[k]['light'] = meta['light']
    a.save(ATLAS)
    json.dump(props, open(P('data/props.json'), 'w'))
    print('installed %d cells, atlas now %d tall' % (len(imgs), a.height))


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'sheet':
        names = args[1:] or None; imgs = build(names)
        look(list(imgs.items()), os.path.join(PREVIEW, 'outposts.png'), scale=3, bg=PAL.col('grass_meadow', 4), cols=6)
        print(os.path.join(PREVIEW, 'outposts.png'))
    else:
        install()
