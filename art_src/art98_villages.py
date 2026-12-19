"""0.98.0: the outposts grown into villages. Each of the hostiles' outposts is now a village drawn tile by tile (data/villages/*.txt):
a chief's hall, homes of more than one kind, a storehouse, the yards where they work, fenced gardens, a pen, fires to cook at, and the
small things that say who lives there and what they do. These are the pieces the villages need that the 0.97.0 kit (art97_outposts.py)
does not have, zone by zone.

Drawn with the art guide's renderer (art92_cityin_vox.py), in the zones' own ways of building (art97_outposts.STYLES): solid models of
1 px cubes lit from the top left, every colour a step of a palette ramp. One tile is 16 cubes.

New cells go into band 98 of assets/world/props.png, below band 97 (which art97_outposts.py draws fresh from its own top: run it first,
then this). data/props.json gets an entry for each, with "band": 98.
Run from art_src:   ARTKIT=/root/artkit python3 art98_villages.py            sheet: ... art98_villages.py sheet [names]
"""
import sys, os, json, math, random
import numpy as np
from PIL import Image
from art92_cityin_vox import Vox, M, shade, look, PAL, P
from art97_outposts import STYLES, gable, pyramid, stake

PREVIEW = os.environ.get('PREVIEW', '/tmp/peek98')
os.makedirs(PREVIEW, exist_ok=True)
ATLAS = P('assets/world/props.png')
BAND = 98
MODELS = {}


def model(name, tw, th, h, foot=None, solid=1, glow=False, light=None, harvest=None, hp=0):
    def deco(fn):
        MODELS[name] = (fn, tw, th, h, {'foot': foot, 'solid': solid, 'glow': glow, 'light': light, 'harvest': harvest, 'hp': hp})
        return fn
    return deco


def dk(c, k=1): return shade(c, -k)
def lt(c, k=1): return shade(c, k)


def band_y():
    """Band 98 starts one row under the last cell of band 97."""
    props = json.load(open(P('data/props.json')))
    return max(int(m['y']) + int(m['h']) for m in props.values() if m.get('band') == 97) + 2


# ==================================================================== small helpers

def thatch_cone(v, cx, cy, r, z0, rise, col, ry=None, rows=4):
    """A cone of thatch: courses of straw or cloth stepping in, a darker line every `rows`, the eaves shaggy."""
    ry = ry or r
    for k in range(int(rise)):
        f = 1.0 - k / rise
        v.cyl(cx, cy, max(.8, r * f), z0 + k, z0 + k + 1, col if k % rows else dk(col), ry=max(.8, ry * f))
    for a in range(0, 360, 20):                                            # the eaves, hanging ragged
        t = math.radians(a); x = cx + math.cos(t) * r * .96; y = cy + math.sin(t) * ry * .96
        v.box(x - 1, y - 1, z0 - 2, x + 1, y + 1, z0, dk(col))


def pelt(v, x, y, z, w, col):
    """A stretched pelt hung flat, legs out, seen from the front."""
    v.box(x, y, z, x + w, y + 2, z + 14, col); v.box(x + 1, y, z - 2, x + w - 1, y + 2, z, col)
    v.box(x - 1, y, z + 9, x, y + 2, z + 13, col); v.box(x + w, y, z + 9, x + w + 1, y + 2, z + 13, col)
    v.box(x - 1, y, z + 1, x, y + 2, z + 4, col); v.box(x + w, y, z + 1, x + w + 1, y + 2, z + 4, col)
    v.box(x + w // 2 - 1, y, z + 14, x + w // 2 + 1, y + 2, z + 16, dk(col))


def goblin_face(v, cx, y, cz, col, s=1.0):
    """A goblin's face carved and painted on a front face (y): wide ears, two eyes, a toothy grin."""
    v.box(cx - 5 * s, y, cz - 4 * s, cx + 5 * s, y + 1, cz + 4 * s, col)
    v.box(cx - 9 * s, y, cz + 1 * s, cx - 5 * s, y + 1, cz + 3 * s, col); v.box(cx + 5 * s, y, cz + 1 * s, cx + 9 * s, y + 1, cz + 3 * s, col)
    for ex in (-3, 2): v.box(cx + ex * s, y + .5, cz + 1 * s, cx + (ex + 1.5) * s, y + 1.5, cz + 2.5 * s, ('magic_gold', 4))
    v.box(cx - 3 * s, y + .5, cz - 2.5 * s, cx + 3 * s, y + 1.5, cz - 1.5 * s, ('ink', 1))
    for tx in (-2, 1): v.box(cx + tx * s, y + .5, cz - 1.5 * s, cx + (tx + 1) * s, y + 1.5, cz - .5 * s, ('fur_cream', 4))


# ==================================================================== GREENMEADOW: the Hedge Goblins' villages

# what each zone's folk are, for the pieces every village has: their clan face (goblin folk) or a painted mark, and how their walls are made
FOLK = {'meadow': dict(face=('cloth_red', 3), walls='planks', thatch=('straw', 3)), 'forest': dict(face=('cloth_teal', 3), walls='logs', thatch=('bark', 3))}
VSTYLES = list(FOLK)


def hall(style):
    """The chief's longhouse: walls on a footing of field stone, a great roof of the zone's own covering, a porch on carved posts, the
    clan's face on the gable, pelts nailed to the walls, and antlers over it all."""
    S = STYLES[style]; F = FOLK[style]

    def fn(v):
        wl = S['wall']; rf = S['roof']; r2 = S['roof2']; post = S['post']; rail = S['rail']
        x0, x1, y0, y1 = 8, 104, 10, 58
        v.box(x0 - 2, y0 - 2, 0, x1 + 2, y1 + 2, 5, ('stone', 3), seam=('x', 7))      # the footing
        if F['walls'] == 'logs':                                           # walls of whole logs laid one on another, their ends crossing at the corners
            for k, z in enumerate(range(5, 36, 4)):
                c = post if k % 2 else S['post2']
                v.xcyl(x0, x1, y1 - 2, z + 2, 2.2, c); v.xcyl(x0, x1, y0 + 2, z + 2, 2.2, c)
                v.box(x0, y0 + 2, z, x1, y1 - 2, z + 4, dk(c))
                for x in (x0 - 2, x1 - 2): v.box(x, y1 - 4, z + 1, x + 4, y1 + 1, z + 3, ('wood_light', 4))
        else:
            v.box(x0, y0, 5, x1, y1, 36, wl, seam=('z', 5))
            for x in (x0, x0 + 24, x0 + 48, x0 + 72, x1 - 4): v.box(x, y0, 4, x + 4, y1 + 1, 38, post)       # its frame
        v.box(x0, y1 - 1, 34, x1, y1 + 1, 38, rail)
        gable(v, x0 - 6, x1 + 6, y0 - 4, y1 + 4, 36, 30, rf, end=dk(wl), overhang=0)
        X, Y, Z = v._grid()                                                # patches on the roof: thatch showing through, or moss
        top = 36 + 30 * (1 - np.abs(X - 56) / 56.0)
        for (px, py, pr) in ((30, 22, 6), (82, 34, 7), (60, 16, 5)):
            pm = (np.abs(X - px) < pr) & (np.abs(Y - py) < pr - 1) & (v.m >= 0) & (Z > 40)
            v._set(pm & (Z >= top - 3), r2 if style == 'meadow' else ('leaf_dark', 3), nrm=(np.sign(X - 56) * .54, np.zeros_like(X), np.ones_like(X)))
        for dx in (-1, 1):                                                 # antlers on the gable's peak
            v.rod((56, y1 + 4, 66), (56 + dx * 8, y1 + 5, 76), 1.0, ('fur_cream', 3)); v.rod((56 + dx * 5, y1 + 5, 72), (56 + dx * 3, y1 + 5, 79), .9, ('fur_cream', 3))
        # the porch: a deck in front of the door on carved posts, under its own small roof
        v.box(36, y1, 0, 76, y1 + 18, 4, rail, seam=('x', 5))
        for x in (38, 72): v.cyl(x, y1 + 15, 2.4, 4, 30, post); v.box(x - 3, y1 + 13, 18, x + 3, y1 + 17, 22, S['tie'])
        v.box(34, y1 + 2, 30, 78, y1 + 19, 33, rf); v.box(34, y1 + 17, 29, 78, y1 + 19, 31, dk(rf))
        v.box(50, y1, 5, 62, y1 + 1, 26, ('ink', 1)); v.box(48, y1, 26, 64, y1 + 2, 29, rail)       # the door, under the clan's face
        goblin_face(v, 56, y1 + 4, 50, F['face'], 1.4)                     # on the gable's end, under the antlers
        for x in (16, 88): v.box(x, y1, 18, x + 12, y1 + 1, 28, ('ink', 1)); v.box(x - 1, y1, 17, x + 13, y1 + 2, 18, rail)      # windows
        pelt(v, 18, y1 + 1, 6, 8, ('fur_fox', 3)); pelt(v, 86, y1 + 1, 6, 9, ('fur_cream', 3))
        for x in (44, 52, 60, 68): v.ell(x, y1 + 18, 26, 1.6, 1.2, 1.6, ('fur_cream', 3)); v.box(x, y1 + 18, 28, x + 1, y1 + 19, 30, S['tie'])      # charms of bone on the porch's eave
    return fn


def hut_round(style):
    """A round house: a drum of woven wattle (or of bark slabs), a cone of thatch with the zone's covering tied over its top, a low door."""
    S = STYLES[style]; F = FOLK[style]

    def fn(v):
        wall = ('wood_light', 3) if F['walls'] == 'planks' else S['post2']
        v.cyl(24, 24, 17, 0, 18, wall, ry=15)
        for a in range(0, 360, 30):                                        # the stakes the wattle is woven round
            t = math.radians(a); v.cyl(24 + math.cos(t) * 16.6, 24 + math.sin(t) * 14.6, 1.2, 0, 19, S['post'])
        for z in (5, 11): v.cyl(24, 24, 17.3, z, z + 1, dk(wall), ry=15.3)
        thatch_cone(v, 24, 24, 21, 18, 22, F['thatch'], ry=19)
        v.cyl(24, 24, 9, 30, 36, S['roof'], ry=8, taper=.6)                 # the top, tied over
        v.cyl(24, 24, 9.4, 30, 31, S['tie'], ry=8.4)
        v.cyl(24, 24, 1.5, 38, 44, S['post'])
        v.box(19, 38, 0, 29, 40, 12, ('ink', 1)); v.box(18, 38, 12, 30, 41, 14, S['rail'])
        v.box(10, 36, 7, 14, 38, 12, ('ink', 1))
    return fn


def store(style):
    """The storehouse on stilts, out of the damp and the rats' reach: a box on four posts with a pitched roof, a ladder up to its door,
    and sacks of what was taken stacked under it."""
    S = STYLES[style]; F = FOLK[style]

    def fn(v):
        post = S['post']; rail = S['rail']; wall = ('wood_light', 3) if F['walls'] == 'planks' else S['post2']
        for x, y in ((8, 10), (40, 10), (8, 36), (40, 36)): v.cyl(x, y, 2.2, 0, 22, post); v.cyl(x, y, 4, 20, 22, ('stone', 3))    # stone caps against the rats
        v.box(4, 6, 22, 44, 40, 26, rail, seam=('x', 4))
        v.box(6, 8, 26, 42, 38, 42, wall, seam=('x', 5) if F['walls'] == 'planks' else ('z', 4))
        gable(v, 2, 46, 4, 42, 42, 14, S['roof'], end=dk(wall), overhang=0)
        v.box(20, 38, 26, 28, 39, 38, ('ink', 1)); v.box(19, 38, 38, 29, 40, 40, rail)
        for z in range(3, 24, 4): v.box(20, 44, z, 28, 46, z + 1, rail)     # the ladder
        v.rod((20, 44, 0), (20, 39, 24), .9, post); v.rod((28, 44, 0), (28, 39, 24), .9, post)
        for x, y, c in ((12, 22, ('straw', 3)), (16, 26, ('cloth_brown', 3)), (34, 24, ('straw', 2))):
            v.ell(x, y, 4, 4.5, 3.5, 4, c)
    return fn


def fence(style, along):
    """A fence: stakes with withies woven between them, waist high (Thornwood's: split rails with thorn brush stuffed under them)."""
    S = STYLES[style]

    def fn(v):
        L = 16
        for i in range(0, L + 1, 5):
            p = min(L - 1.5, i + 1.5)
            if along == 'x': v.cyl(p, 8, 1.2, 0, 15, S['post'])
            else: v.cyl(8, p, 1.2, 0, 15, S['post'])
        cols = (('wood_light', 3), ('bark_pale', 3)) if style == 'meadow' else (S['rail'], S['post2'])
        for k, z in enumerate((4, 8, 12)):
            c = cols[k % 2]
            if along == 'x': v.box(0, 7, z, L, 9, z + 2, c)
            else: v.box(7, 0, z, 9, L, z + 2, c)
        if style == 'forest':                                              # thorn brush along the foot
            for k in range(5):
                p = 1.5 + k * 3.2
                if along == 'x': v.rod((p, 8, 0), (p + 2.5, 10, 6), .8, ('leaf_dark', 2)); v.rod((p + 1, 8, 0), (p - 1, 6, 5), .8, ('bark_dark', 3))
                else: v.rod((8, p, 0), (10, p + 2.5, 6), .8, ('leaf_dark', 2)); v.rod((8, p + 1, 0), (6, p - 1, 5), .8, ('bark_dark', 3))
    return fn


@model('trap_pile', 1, 1, 14)
def _(v):
    """Steel jaw traps heaped by a hut, their chains tangled."""
    for (x, y, z, r) in ((6, 8, 1, 4.5), (11, 6, 2, 4), (8, 11, 4, 4)):
        v.cyl(x, y, r, z, z + 1.5, ('iron', 3)); v.cyl(x, y, r - 1.6, z, z + 1.5, ('ink', 1) if z < 3 else ('iron', 2))
        for t in range(0, 360, 45):
            a = math.radians(t); v.box(x + math.cos(a) * r - .5, y + math.sin(a) * r - .5, z + 1, x + math.cos(a) * r + .5, y + math.sin(a) * r + .5, z + 2.5, ('iron', 4))
    for k in range(6): v.box(3 + k * 2, 13, 0, 4 + k * 2, 14, 1, ('iron', 2))


def spit(style):
    """The cooking fire: a ring of stones, a spit on two forked sticks with something turning on it, and a pot steaming at the side."""
    S = STYLES[style]

    def fn(v):
        for k in range(9):
            a = k / 9 * math.tau; v.ell(13 + 8 * math.cos(a), 9 + 5 * math.sin(a), 1.5, 2.4, 1.8, 1.8, ('stone', 3))
        v.ell(13, 9, 2, 5, 3, 2, ('fire', 3), glow=True); v.ell(13, 9, 4, 3, 2, 3, ('fire', 4), glow=True)
        for x in (3, 23):
            v.cyl(x, 9, 1, 0, 15, S['post']); v.rod((x, 9, 14), (x - 2, 9, 18), .8, S['post']); v.rod((x, 9, 14), (x + 2, 9, 18), .8, S['post'])
        v.xcyl(1, 26, 9, 16, .9, ('wood_dark', 3))
        v.ell(13, 9, 15, 5.5, 3, 3, ('fur_fox', 2)); v.ell(8, 9, 16, 2, 2, 2, ('fur_fox', 2))
        v.cyl(28, 9, 3.6, 0, 6, ('iron', 2)); v.cyl(28, 9, 2.8, 5, 6, ('cloth_green', 4)); v.cyl(28, 9, 4.2, 5, 6, ('iron', 3))
    return fn


@model('chop_block', 1, 1, 22)
def _(v):
    """A chopping block: a broad stump with an axe sunk in it and split logs leaning against it."""
    v.cyl(8, 8, 5.5, 0, 8, ('bark', 3)); v.cyl(8, 8, 4.4, 7, 8, ('wood_light', 4))
    v.rod((8, 8, 8), (5, 9, 18), .9, ('wood', 3)); v.box(6, 7, 7, 11, 10, 10, ('iron', 3))
    for x, c in ((2, ('wood_light', 3)), (13, ('wood_light', 4))): v.rod((x, 13, 0), (x + 1, 11, 8), 1.3, c)


@model('hide_line', 3, 1, 34, foot=[3, 1])
def _(v):
    """A drying line between two posts, hides pegged along it in the wind."""
    S = STYLES['meadow']
    for x in (2, 46): v.cyl(x, 8, 1.6, 0, 30, S['post'])
    v.xcyl(1, 47, 8, 28, .8, S['tie'])
    for x, w, c in ((6, 8, ('fur_fox', 3)), (17, 9, ('fur_cream', 3)), (29, 7, ('fur_fox', 2)), (38, 6, ('leather', 3))):
        pelt(v, x, 8, 11, w, c); v.box(x + w // 2 - 1, 8, 27, x + w // 2 + 1, 10, 29, ('wood_light', 4))


@model('totem_goblin', 1, 1, 52)
def _(v):
    """The clan totem: a post carved into three goblin faces one over another, painted, with feathers and a skull at the top."""
    v.cyl(8, 8, 4.2, 0, 44, ('bark_pale', 3)); v.cyl(8, 8, 4.6, 0, 3, ('bark', 3))
    for z, c in ((10, ('cloth_red', 3)), (22, ('cloth_green', 3)), (34, ('cloth_yellow', 3))):
        goblin_face(v, 8, 12, z, c, .55)
        v.box(1, 6, z - 3, 15, 10, z - 2, dk(('bark_pale', 3)))
    v.ell(8, 9, 47, 3.2, 3, 3, ('fur_cream', 3)); v.box(6, 11.5, 46, 7, 12.5, 47, ('ink', 1)); v.box(9, 11.5, 46, 10, 12.5, 47, ('ink', 1))
    for dx, c in ((-3, ('cloth_red', 4)), (3, ('cloth_teal', 3)), (0, ('cloth_yellow', 4))): v.rod((8, 8, 44), (8 + dx, 8, 52), .9, c)


@model('loot_pile', 2, 1, 22, foot=[2, 1])
def _(v):
    """What they have taken from the farms and the road: grain sacks, a crate of card packs, a dented shield, a copper pot."""
    for x, y, c in ((6, 8, ('straw', 3)), (11, 6, ('cloth_brown', 3)), (8, 10, ('straw', 2))): v.ell(x, y, 5, 5, 4, 5, c)
    v.box(16, 3, 0, 28, 13, 9, ('wood', 3), seam=('x', 4))
    for k, c in enumerate((('cloth_red', 3), ('cloth_blue', 3), ('cloth_yellow', 4), ('cloth_green', 3))): v.box(17 + k * 3, 4, 9, 19 + k * 3, 9, 13, c)
    v.ycyl(12, 14, 24, 8, 5.5, ('iron', 3)); v.ycyl(13, 14.5, 24, 8, 2, ('brass', 3))
    v.cyl(4, 12, 3, 0, 5, ('copper', 3))


@model('bench_log', 2, 1, 12, solid=0)
def _(v):
    """A split log on two short stumps: where they sit round the fire."""
    for x in (5, 27): v.cyl(x, 8, 3, 0, 5, ('bark', 3))
    v.xcyl(1, 31, 8, 7, 3.4, ('bark', 3)); v.box(1, 5, 9, 31, 11, 10, ('wood_light', 3))


@model('cabbages', 1, 1, 10, solid=0, harvest='food', hp=1)
def _(v):
    """A row of cabbages in turned soil."""
    v.box(0, 3, 0, 16, 13, 1, ('soil', 2))
    for x in (4, 12):
        v.ell(x, 8, 3, 3.6, 3.4, 3, ('leaf', 3)); v.ell(x, 8, 5, 2.2, 2, 2, ('leaf', 4))


@model('chest_war', 2, 1, 22)
def _(v):
    """The chief's war chest: a big iron-banded chest on feet, the clan's face on its lid, a heavy lock."""
    v.box(2, 3, 2, 30, 14, 14, ('wood_dark', 3), seam=('x', 6))
    X, Y, Z = v._grid(); lid = (X >= 2) & (X < 30) & (Y >= 3) & (Y < 14) & ((Z - 14) ** 2 / 25 + (Y - 8.5) ** 2 / 36 <= 1) & (Z >= 14)
    v._set(lid, ('wood_dark', 3), nrm=(np.zeros_like(X), (Y - 8.5) / 36, (Z - 14) / 25))
    for x in (4, 15, 26): v.box(x, 2, 2, x + 2, 15, 20, ('iron', 3))
    for x in (3, 27): v.box(x, 4, 0, x + 2, 13, 2, ('iron', 2))
    v.box(14, 14, 8, 18, 15.5, 14, ('brass', 4)); v.box(15, 15, 9, 17, 16, 11, ('ink', 1))
    goblin_face(v, 9, 14, 9, ('cloth_red', 3), .35); goblin_face(v, 23, 14, 9, ('cloth_red', 3), .35)


@model('chest_war_open', 2, 1, 26, solid=0)
def _(v):
    """The war chest, thrown open and empty."""
    v.box(2, 3, 2, 30, 14, 14, ('wood_dark', 3), seam=('x', 6)); v.box(4, 5, 4, 28, 12, 14, ('ink', 1))
    v.box(2, 1, 14, 30, 4, 26, ('wood_dark', 3))
    for x in (4, 15, 26): v.box(x, 1, 2, x + 2, 15, 14, ('iron', 3)); v.box(x, 0, 14, x + 2, 4, 26, ('iron', 3))
    for x in (3, 27): v.box(x, 4, 0, x + 2, 13, 2, ('iron', 2))


@model('goblin_flag', 1, 1, 46)
def _(v):
    """A tall staff with the clan's ragged green flag and a string of small skulls and teeth."""
    v.cyl(4, 8, 1.3, 0, 44, ('bark', 3))
    v.box(5, 8, 28, 15, 9, 42, ('cloth_green', 3)); v.box(5, 8, 24, 11, 9, 28, ('cloth_green', 3)); v.box(11, 8, 26, 13, 9, 28, ('cloth_green', 2))
    v.box(8, 8.5, 33, 12, 9.5, 37, ('cloth_yellow', 4))
    for z in (14, 18, 22): v.ell(4, 10, z, 1.4, 1.2, 1.4, ('fur_cream', 3))


def pen(style):
    """A pen of lashed poles where caught creatures wait for the cages: a gate tied shut, a trough, straw on the ground."""
    S = STYLES[style]

    def fn(v):
        v.box(2, 2, 0, 62, 46, 1, ('straw', 2))
        for x in range(2, 63, 6):
            for y in (2, 45): v.cyl(x, y, 1.3, 0, 20, S['post'])
        for y in range(2, 46, 6):
            for x in (2, 61): v.cyl(x, y, 1.3, 0, 20, S['post'])
        for z in (7, 15):
            v.box(1, 1, z, 63, 3, z + 2, S['rail']); v.box(1, 1, z, 3, 47, z + 2, S['rail']); v.box(61, 1, z, 63, 47, z + 2, S['rail'])
            v.box(1, 44, z, 26, 46, z + 2, S['rail']); v.box(38, 44, z, 63, 46, z + 2, S['rail'])
        for z in (6, 13): v.box(26, 44, z, 38, 45, z + 3, ('wood_light', 3))  # the gate, tied
        v.box(31, 44, 4, 33, 46, 18, S['tie'])
        v.box(8, 8, 0, 24, 12, 5, ('wood', 2)); v.box(9, 9, 4, 23, 11, 5, ('water', 4))
    return fn


@model('cider_press', 2, 2, 40, foot=[2, 1])
def _(v):
    """The orchard's cider press, taken over by the goblins: a heavy oak frame with a great wooden screw, a slatted basket of crushed
    apples under it, and the juice running out of the spout into a tub."""
    wd = ('wood_dark', 3); oak = ('wood', 3)
    v.box(2, 6, 0, 30, 28, 4, oak, seam=('x', 5))
    for x in (4, 26): v.box(x, 14, 4, x + 3, 19, 34, wd)
    v.box(2, 13, 32, 30, 20, 37, wd)
    for z in range(10, 32, 3): v.cyl(16, 16.5, 2.4, z, z + 2, ('wood_light', 3)); v.cyl(16, 16.5, 1.6, z + 2, z + 3, dk(('wood_light', 3)))
    v.rod((6, 16.5, 34), (26, 16.5, 34), 1.0, ('iron', 3))
    v.cyl(16, 16.5, 9, 4, 11, ('wood_light', 3))                             # the basket of slats, crushed apples heaped in it
    for k in range(14):
        a = k / 14 * math.tau; v.box(16 + 9 * math.cos(a) - .6, 16.5 + 9 * math.sin(a) - .6, 4, 16 + 9 * math.cos(a) + .6, 16.5 + 9 * math.sin(a) + .6, 11, ('wood_dark', 2))
    v.ell(16, 16.5, 11, 7.6, 7.6, 2.2, ('cloth_red', 2)); v.box(9, 11, 12, 23, 22, 14, ('wood', 4))
    v.box(14, 25, 4, 18, 30, 6, ('wood', 3)); v.cyl(16, 30, 4.5, 0, 6, ('wood', 2)); v.cyl(16, 30, 3.6, 5, 6, ('wheat', 4))


@model('apple_crates', 2, 1, 18, foot=[2, 1], harvest=None)
def _(v):
    """Crates of windfall apples stacked by the press, more spilled on the ground."""
    for x, z in ((2, 0), (16, 0), (8, 8)):
        v.box(x, 3, z, x + 13, 13, z + 8, ('wood_light', 3), seam=('x', 4))
        for ax in range(x + 2, x + 12, 3):
            for ay in (5, 8, 11): v.ell(ax + 1, ay, z + 8, 1.9, 1.7, 1.6, ('cloth_red', 3) if (ax * 3 + ay) % 4 else ('leaf', 4))
    for ax, ay in ((30, 13), (28, 15), (1, 15)): v.ell(ax, ay, 1, 1.5, 1.5, 1.4, ('cloth_red', 3))


@model('barrel_stack', 2, 1, 30, foot=[2, 1])
def _(v):
    """Cider barrels on their sides, three below and two above, on a rack of beams."""
    v.box(0, 4, 0, 32, 6, 2, ('wood_dark', 3)); v.box(0, 12, 0, 32, 14, 2, ('wood_dark', 3))
    for x, z in ((6, 7), (16, 7), (26, 7), (11, 17), (21, 17)):
        v.ycyl(2, 15, x, z, 5.2, ('wood', 3)); v.ycyl(2, 15, x, z, 2.2, ('wood_dark', 2))
        for y in (4, 12): v.ycyl(y, y + 1, x, z, 5.5, ('iron', 3))


# ==================================================================== THORNWOOD: the Thorn Goblins, felling the old wood and farming its lurkers for silk

@model('saw_pit', 3, 1, 30, foot=[3, 1])
def _(v):
    """A saw bench: a log up on two trestles, a long two-handed saw half way through it, sawdust heaped under."""
    for x in (8, 38):
        v.rod((x - 4, 4, 0), (x, 8, 14), 1.1, ('wood_dark', 3)); v.rod((x + 4, 4, 0), (x, 8, 14), 1.1, ('wood_dark', 3))
        v.rod((x - 4, 12, 0), (x, 8, 14), 1.1, ('wood_dark', 3)); v.rod((x + 4, 12, 0), (x, 8, 14), 1.1, ('wood_dark', 3))
    v.xcyl(1, 47, 8, 18, 4.4, ('bark', 3)); v.ycyl(3.6, 12.4, 1.2, 18, 4.4, ('wood_light', 4)); v.ycyl(3.6, 12.4, 46.6, 18, 4.4, ('wood_light', 4))
    v.box(26, 7, 8, 28, 9, 26, ('iron', 4)); v.box(25, 6, 24, 29, 10, 28, ('wood', 3)); v.box(25, 6, 6, 29, 10, 9, ('wood', 3))
    v.ell(26, 10, 1, 7, 3.5, 2, ('wood_light', 4))


@model('lumber_stack', 3, 2, 34, foot=[3, 1])
def _(v):
    """Sawn planks stacked to dry under a lean-to of hides on two posts."""
    for k in range(6):
        z = k * 3; c = ('wood_light', 3) if k % 2 else ('wood_light', 4)
        v.box(4, 12, z, 44, 26, z + 2, c); v.box(4, 12, z + 2, 44, 26, z + 3, ('wood_dark', 2))
    for x in (6, 22, 40): v.box(x, 10, 0, x + 2, 28, 1, ('bark_dark', 3))
    for x in (3, 45): v.cyl(x, 26, 1.6, 0, 30, ('bark_dark', 3))
    v.box(0, 4, 30, 48, 28, 32, ('leather', 3)); v.box(0, 26, 27, 48, 28, 30, ('leather', 2))
    for x in range(2, 47, 8): v.box(x, 4, 32, x + 1, 28, 33, ('leather', 2))


@model('cocoon_rack', 2, 1, 36, foot=[2, 1], glow=True, light='magic')
def _(v):
    """A rack of spun cocoons: silk the lurkers were made to spin, hung on a beam to cure, glowing faintly."""
    for x in (3, 29): v.cyl(x, 8, 1.6, 0, 34, ('bark_dark', 3))
    v.xcyl(1, 31, 8, 32, 1.4, ('bark', 3))
    for x, z, h in ((8, 18, 7), (14, 20, 6), (20, 17, 8), (26, 19, 6)):
        v.box(x, 8, z + h, x + 1, 9, 32, ('cloth_white', 4))
        v.ell(x + .5, 8.5, z + h / 2, 2.6, 2.4, h / 2 + .5, ('cloth_white', 4)); v.ell(x + .5, 9.8, z + h / 2, 1.2, 1.0, h / 3, ('magic_teal', 4), glow=True)


@model('silk_spools', 1, 1, 20, glow=True)
def _(v):
    """A spool stand: wound silk on wooden spools, the thread catching the light."""
    v.box(2, 4, 0, 14, 12, 2, ('wood', 3))
    for x, z, c in ((4, 2, ('cloth_white', 4)), (10, 2, ('magic_teal', 4)), (7, 9, ('cloth_white', 4))):
        v.ycyl(5, 11, x + 1, z + 3, 3.2, c); v.ycyl(4.5, 5.5, x + 1, z + 3, 3.8, ('wood_light', 3)); v.ycyl(10.5, 11.5, x + 1, z + 3, 3.8, ('wood_light', 3))


@model('log_sled', 2, 1, 18, foot=[2, 1])
def _(v):
    """A sled for dragging logs out of the wood, loaded and chained."""
    v.box(2, 4, 0, 30, 6, 3, ('wood_dark', 3)); v.box(2, 11, 0, 30, 13, 3, ('wood_dark', 3)); v.rod((2, 5, 1), (0, 5, 5), 1, ('wood_dark', 3)); v.rod((2, 12, 1), (0, 12, 5), 1, ('wood_dark', 3))
    for y, z in ((6, 6), (11, 6), (8.5, 11)): v.xcyl(3, 31, y, z, 3.2, ('bark', 3)); v.ycyl(y - 3, y + 3, 30, z, 3.0, ('wood_light', 4))
    v.box(14, 3, 3, 16, 14, 15, ('iron', 3))


@model('cage_spider', 2, 1, 32)
def _(v):
    """A cage of thick poles with a caught lurker inside, its legs pressed against the bars, webbing strung across the lid."""
    v.box(1, 2, 0, 31, 15, 3, ('wood_dark', 3))
    v.ell(16, 9, 9, 6, 4, 4.5, ('cloth_black', 3)); v.ell(10, 10, 9, 3, 3, 3, ('cloth_black', 3))
    for (dx, dy) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        v.rod((16 + dx * 4, 9, 9), (16 + dx * 12, 9 + dy * 4, 4), .9, ('cloth_black', 2)); v.rod((16 + dx * 2, 9, 9), (16 + dx * 9, 9 + dy * 5, 15), .9, ('cloth_black', 2))
    for x in (8, 11): v.box(x, 12.5, 10, x + 1, 13.5, 11, ('magic_red', 4))
    for x in range(2, 31, 5): v.box(x, 13, 3, x + 1, 15, 25, ('bark_dark', 3)); v.box(x, 2, 3, x + 2, 4, 25, ('bark_dark', 3))
    for y in (2, 13): v.box(1, y, 23, 31, y + 2, 26, ('bark', 3))
    for x in (1, 29): v.box(x, 2, 23, x + 2, 15, 26, ('bark', 3))
    for k in range(4): v.rod((2 + k * 9, 3, 26), (8 + k * 7, 14, 26), .7, ('cloth_white', 4))


for _s in VSTYLES:
    model('hall_' + _s, 7, 5, 84, foot=[7, 3])(hall(_s))
    model('hut_round_' + _s, 3, 3, 50, foot=[3, 2])(hut_round(_s))
    model('store_' + _s, 3, 3, 62, foot=[3, 2])(store(_s))
    model('fence_' + _s, 1, 1, 18, foot=[1, 1])(fence(_s, 'x'))
    model('fencev_' + _s, 1, 1, 18, foot=[1, 1])(fence(_s, 'y'))
    model('spit_' + _s, 2, 1, 26, glow=True, light='campfire')(spit(_s))
    model('pen_' + _s, 4, 3, 26, foot=[4, 3])(pen(_s))

# ==================================================================== building and installing
def build(names=None):
    out = {}
    for name, (fn, tw, th, h, meta) in MODELS.items():
        if names and name not in names: continue
        v = Vox(tw, th, h); fn(v); out[name] = v.render()
    return out


def layout(items, y0, width=512, pad=1):
    out = {}; x = 0; y = y0; row_h = 0
    for name, w, h in items:
        if x + w > width: x = 0; y += row_h + pad; row_h = 0
        out[name] = (x, y); x += w + pad; row_h = max(row_h, h)
    return out, y + row_h


def install():
    imgs = build(); y0 = band_y()
    items = sorted([(k, im.width, im.height) for k, im in imgs.items()], key=lambda t: (-t[2], t[0]))
    pos, end = layout(items, y0)
    a = Image.open(ATLAS).convert('RGBA')
    a = a.crop((0, 0, a.width, y0))                                       # this band is drawn fresh every time
    big = Image.new('RGBA', (a.width, end + 1)); big.paste(a, (0, 0)); a = big
    props = json.load(open(P('data/props.json')))
    for k in [k for k in props if props[k].get('band') == BAND]: del props[k]
    for k, im in imgs.items():
        x, y = pos[k]; a.alpha_composite(im, (x, y)); meta = MODELS[k][4]
        props[k] = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'solid': meta['solid'], 'harvest': meta['harvest'], 'hp': meta['hp'], 'sway': False,
                    'glow': meta['glow'], 'foot': meta['foot'], 'band': BAND}
        if meta['light']: props[k]['light'] = meta['light']
    a.save(ATLAS)
    json.dump(props, open(P('data/props.json'), 'w'))
    print('installed %d cells from y %d, atlas now %d tall' % (len(imgs), y0, a.height))


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'sheet':
        names = args[1:] or None; imgs = build(names)
        look(list(imgs.items()), os.path.join(PREVIEW, 'villages.png'), scale=3, bg=PAL.col('grass_meadow', 4), cols=5)
        print(os.path.join(PREVIEW, 'villages.png'))
    else:
        install()
