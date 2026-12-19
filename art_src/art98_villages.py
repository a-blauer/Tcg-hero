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
FOLK = {
    'meadow':   dict(face=('cloth_red', 3), walls='planks', thatch=('straw', 3), hall='long', crest='antlers', round='wattle'),
    'forest':   dict(face=('cloth_teal', 3), walls='logs', thatch=('bark', 3), hall='long', crest='antlers', round='wattle'),
    'autumn':   dict(face=('cloth_orange', 3), walls='planks', thatch=('straw', 3), hall='long', crest='sheaf', round='wattle'),
    'coast':    dict(face=('cloth_black', 3), walls='planks', thatch=('reed', 3), hall='long', crest='anchor', round='wattle'),
    'swamp':    dict(face=('magic_green', 3), walls='daub', thatch=('reed', 3), hall='long', crest='skull', round='wattle'),
    'fungal':   dict(face=('cloth_purple', 3), walls='daub', thatch=('cloth_purple', 3), hall='cap', round='cap'),
    'steppe':   dict(face=('cloth_red', 3), walls='hide', thatch=('fur_cream', 3), hall='yurt', round='yurt'),
    'desert':   dict(face=('cloth_navy', 3), walls='daub', thatch=('cloth_orange', 3), hall='flat', round='adobe'),
    'barrens':  dict(face=('fur_cream', 3), walls='daub', thatch=('cloth_gray', 3), hall='flat', round='beehive'),
    'volcanic': dict(face=('fire', 4), walls='daub', thatch=('cloth_black', 3), hall='flat', round='beehive'),
    'crystal':  dict(face=('crystal_blue', 4), walls='daub', thatch=('slate', 3), hall='long', crest='picks', round='beehive'),
    'tundra':   dict(face=('cloth_blue', 3), walls='logs', thatch=('fur_cream', 3), hall='long', crest='tusks', round='yurt'),
}
VSTYLES = list(FOLK)


def hall(style):
    """The chief's longhouse: walls on a footing of field stone, a great roof of the zone's own covering, a porch on carved posts, the
    clan's face on the gable, pelts nailed to the walls, and antlers over it all."""
    S = STYLES[style]; F = FOLK[style]
    if F['hall'] != 'long': return {'flat': hall_flat, 'yurt': hall_yurt, 'cap': hall_cap}[F['hall']](style)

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
            patch = {'meadow': r2, 'forest': ('leaf_dark', 3), 'swamp': ('leaf_dark', 3), 'tundra': ('snow', 4), 'crystal': ('slate', 2), 'coast': ('cloth_white', 2)}.get(style, r2)
            v._set(pm & (Z >= top - 3), patch, nrm=(np.sign(X - 56) * .54, np.zeros_like(X), np.ones_like(X)))
        crest(v, F['crest'], 56, y1 + 4, 66)                               # on the gable's peak: what the clan hangs there
        # the porch: a deck in front of the door on carved posts, under its own small roof
        v.box(36, y1, 0, 76, y1 + 18, 4, rail, seam=('x', 5))
        for x in (38, 72): v.cyl(x, y1 + 15, 2.4, 4, 30, post); v.box(x - 3, y1 + 13, 18, x + 3, y1 + 17, 22, S['tie'])
        v.box(34, y1 + 2, 30, 78, y1 + 19, 33, rf); v.box(34, y1 + 17, 29, 78, y1 + 19, 31, dk(rf))
        v.box(50, y1, 5, 62, y1 + 1, 26, ('ink', 1)); v.box(48, y1, 26, 64, y1 + 2, 29, rail)       # the door, under the clan's face
        goblin_face(v, 56, y1 + 4, 50, F['face'], 1.4)                     # on the gable's end, under the antlers
        for x in (16, 88): v.box(x, y1, 18, x + 12, y1 + 1, 28, ('ink', 1)); v.box(x - 1, y1, 17, x + 13, y1 + 2, 18, rail)      # windows
        if style == 'coast':                                               # nets hung to dry, floats knotted in them
            for x in (14, 84):
                for k in range(5): v.box(x + k * 3, y1, 4, x + k * 3 + 1, y1 + 1, 16, ('straw', 2)); v.box(x, y1, 4 + k * 3, x + 13, y1 + 1, 5 + k * 3, ('straw', 2))
                v.ell(x + 2, y1 + 1, 16, 1.8, 1.4, 1.8, ('cloth_red', 3)); v.ell(x + 11, y1 + 1, 16, 1.8, 1.4, 1.8, ('cloth_white', 3))
        elif style == 'crystal':                                           # crystals the clan prizes, set by the door in iron cradles
            for x in (20, 90): v.box(x - 4, y1, 0, x + 4, y1 + 6, 4, ('iron', 2)); v.rod((x, y1 + 3, 3), (x - 1, y1 + 3, 16), 2.4, ('crystal_blue', 4), glow=True); v.rod((x + 2, y1 + 3, 3), (x + 4, y1 + 3, 10), 1.6, ('crystal_blue', 3), glow=True)
        else:
            pelt(v, 18, y1 + 1, 6, 8, ('fur_fox', 3) if style != 'swamp' else ('leather', 3)); pelt(v, 86, y1 + 1, 6, 9, ('fur_cream', 3))
        if style == 'tundra':                                              # snow lying along the eaves and the footing
            v.box(x0 - 6, y1 + 3, 35, x1 + 6, y1 + 5, 37, ('snow', 4)); v.box(x0 - 2, y1 + 1, 5, x1 + 2, y1 + 4, 7, ('snow', 4))
        for x in (44, 52, 60, 68): v.ell(x, y1 + 18, 26, 1.6, 1.2, 1.6, ('fur_cream', 3)); v.box(x, y1 + 18, 28, x + 1, y1 + 19, 30, S['tie'])      # charms of bone on the porch's eave
    return fn


def crest(v, kind, cx, y, z):
    """What a clan hangs on its hall's gable: antlers, a sheaf and a sickle, an anchor, a crocodile's skull, crossed picks round a
    crystal, or a mammoth's tusks."""
    bone = ('fur_cream', 3)
    if kind == 'antlers':
        for dx in (-1, 1):
            v.rod((cx, y, z), (cx + dx * 8, y + 1, z + 10), 1.0, bone); v.rod((cx + dx * 5, y + 1, z + 6), (cx + dx * 3, y + 1, z + 13), .9, bone)
    elif kind == 'sheaf':                                                  # a sheaf of the stolen wheat, bound, with a sickle through it
        for dx in range(-4, 5, 2): v.rod((cx + dx * .4, y + 1, z), (cx + dx * 1.4, y + 1, z + 14), .9, ('wheat', 3 if dx % 4 else 4))
        v.box(cx - 3, y, z + 4, cx + 3, y + 2, z + 6, ('straw', 2))
        for k in range(7):
            a = math.radians(200 - k * 24); v.box(cx + 7 * math.cos(a) - .6, y + 2, z + 8 + 7 * math.sin(a) - .6, cx + 7 * math.cos(a) + .6, y + 3, z + 8 + 7 * math.sin(a) + .6, ('iron', 4))
    elif kind == 'anchor':                                                 # an anchor hauled up off a wreck
        ir = ('iron', 2); v.rod((cx, y + 1, z), (cx, y + 1, z + 14), 1.1, ir); v.rod((cx - 5, y + 1, z + 11), (cx + 5, y + 1, z + 11), .9, ir)
        v.ell(cx, y + 1, z + 15.5, 1.8, 1, 1.8, ir)
        for dx in (-1, 1): v.rod((cx, y + 1, z), (cx + dx * 6, y + 1, z + 4), 1.0, ir); v.rod((cx + dx * 6, y + 1, z + 4), (cx + dx * 7, y + 1, z + 7), .9, ir)
    elif kind == 'skull':                                                  # a crocodile's long skull, its teeth showing
        v.ell(cx, y + 1, z + 4, 4.5, 2.2, 3.4, bone); v.ell(cx, y + 3, z + 1, 2.4, 3.6, 1.6, bone)
        for ex in (-2, 2): v.box(cx + ex - .8, y + 1.5, z + 5, cx + ex + .8, y + 2.5, z + 6.5, ('magic_green', 4), glow=True)
        for k in range(-2, 3): v.box(cx + k * 1.0 - .4, y + 5.6, z - .5, cx + k * 1.0 + .4, y + 6.4, z + 1, ('fur_cream', 4))
    elif kind == 'picks':                                                  # two picks crossed behind a crystal
        for dx in (-1, 1):
            v.rod((cx - dx * 7, y + 1, z), (cx + dx * 6, y + 1, z + 13), .9, ('wood', 3)); v.rod((cx + dx * 3, y + 1, z + 13), (cx + dx * 9, y + 1, z + 11), 1.0, ('iron', 4))
        v.rod((cx, y + 2, z + 1), (cx, y + 2, z + 12), 2.2, ('crystal_blue', 4), glow=True)
    elif kind == 'tusks':                                                  # a mammoth's tusks, curving up and in
        for dx in (-1, 1):
            pts = [(cx + dx * 2, y + 1, z), (cx + dx * 8, y + 1, z + 4), (cx + dx * 10, y + 1, z + 10), (cx + dx * 7, y + 1, z + 15)]
            for a, b in zip(pts, pts[1:]): v.rod(a, b, 1.5, bone)


def banner_pair(v, xs, y, z0, cloth, mark):
    """Two long cloths hung down a wall's face from its top, each with the clan's mark sewn on it."""
    for x in xs:
        v.box(x, y, z0 - 22, x + 8, y + 1, z0, cloth); v.box(x + 1, y, z0 - 25, x + 3, y + 1, z0 - 22, cloth); v.box(x + 5, y, z0 - 25, x + 7, y + 1, z0 - 22, cloth)
        v.box(x + 2, y, z0 - 13, x + 6, y + .9 + 1, z0 - 6, mark); v.box(x - 1, y, z0, x + 9, y + 2, z0 + 1, ('wood_dark', 3))


def dome(v, cx, cy, z, rx, ry, rz, col):
    """The top half of an ellipsoid sitting at height z: a mushroom's cap, a dome."""
    X, Y, Z = v._grid()
    msk = (((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - z) / rz) ** 2 <= 1.0) & (Z >= z)
    v._set(msk, col, False, ((X - cx) / (rx * rx), (Y - cy) / (ry * ry), (Z - z) / (rz * rz)))


def hall_flat(style):
    """The hall where they build flat: a long block of mud brick (or cut stone, or basalt) with a parapet, a second storey over one end
    for the chief, a deep doorway under an awning on poles, the clan's cloths hung down the front, and fire bowls either side of the door."""
    S = STYLES[style]; F = FOLK[style]

    def fn(v):
        wl = lt(S['wall']) if style in ('barrens', 'volcanic') else S['wall']; rf = S['roof']; post = S['post']; rail = S['rail']
        win = ('fire', 3) if style == 'volcanic' else ('ink', 1)
        x0, x1, y0, y1 = 8, 104, 12, 56
        sm = ('z', 6) if style != 'desert' else ('z', 9)
        v.box(x0 - 2, y0 - 2, 0, x1 + 2, y1 + 2, 4, dk(wl), seam=('x', 8))
        v.box(x0, y0, 4, x1, y1, 34, wl, seam=sm)
        v.box(x0 - 1, y0 - 1, 34, x1 + 1, y1 + 1, 37, dk(wl)); v.box(x0 + 2, y0 + 2, 37, x1 - 2, y1 - 2, 37, wl)
        for x in range(x0, x1, 7): v.box(x, y1 - 2, 37, x + 4, y1 + 1, 41, dk(wl)); v.box(x, y0 - 1, 37, x + 4, y0 + 2, 41, dk(wl))
        tx0, tx1 = x1 - 36, x1 - 4                                          # the chief's storey, over the east end
        v.box(tx0, y0 + 4, 37, tx1, y1 - 8, 58, wl, seam=sm); v.box(tx0 - 1, y0 + 3, 58, tx1 + 1, y1 - 7, 61, dk(wl))
        for x in range(tx0, tx1, 6): v.box(x, y1 - 9, 61, x + 3, y1 - 7, 64, dk(wl))
        for x in (tx0 + 4, tx1 - 10): v.box(x, y1 - 8, 44, x + 6, y1 - 7, 53, win, glow=style == 'volcanic'); v.box(x - 1, y1 - 8, 53, x + 7, y1 - 6, 55, rail)
        banner_pair(v, (tx0 + 12,), y1 - 8, 57, S['cloth'], S['mark'])
        v.box(tx0 + 2, y1 - 8, 39, tx1 - 2, y1 - 6, 41, rail)
        for x in range(x0 + 4, x1 - 2, 12): v.box(x, y1, 30, x + 2, y1 + 4, 32, rail)        # the beam ends through the wall
        v.box(42, y1, 4, 70, y1 + 1, 30, dk(wl)); v.box(46, y1, 4, 66, y1 + 1, 26, ('ink', 1))      # the deep doorway
        v.box(44, y1, 26, 68, y1 + 2, 30, rail)
        v.box(34, y1 + 1, 28, 78, y1 + 16, 30, rf); v.box(34, y1 + 14, 25, 78, y1 + 16, 28, dk(rf))        # the awning on poles
        for x in (36, 75): v.cyl(x, y1 + 14, 1.4, 0, 28, post)
        for x in (24, 88): v.box(x - 4, y1 + 4, 0, x + 4, y1 + 10, 2, ('stone', 2)); v.cyl(x, y1 + 7, 3.6, 2, 12, ('iron', 2), taper=-.3)   # fire bowls
        for x in (24, 88): v.ell(x, y1 + 7, 13, 3, 2.4, 3, ('fire', 3), glow=True); v.ell(x, y1 + 7, 15, 1.6, 1.4, 2.4, ('fire', 4), glow=True)
        banner_pair(v, (16, 86) if style != 'desert' else (14, 30), y1, 33, S['cloth'], S['mark'])
        for x in (12, 26, 82, 96): v.box(x, y1, 14, x + 6, y1 + 1, 22, win, glow=style == 'volcanic'); v.box(x - 1, y1, 22, x + 7, y1 + 2, 23, rail)
        v.cyl(tx0 + 6, y0 + 12, 1, 61, 84, post); v.box(tx0 + 7, y0 + 12, 74, tx0 + 21, y0 + 13, 83, S['cloth']); v.box(tx0 + 12, y0 + 12.5, 77, tx0 + 16, y0 + 13.5, 80, S['mark'])
        if style == 'desert':                                              # rugs laid out on the roof to air, jars along the parapet
            for (rx, ry, c) in ((16, 18, ('cloth_red', 3)), (36, 26, ('cloth_navy', 3)), (52, 16, ('cloth_yellow', 3))):
                v.box(rx, ry, 37, rx + 14, ry + 10, 38, c); v.box(rx + 1, ry + 1, 38, rx + 13, ry + 2, 38.5, dk(c)); v.box(rx + 1, ry + 8, 38, rx + 13, ry + 9, 38.5, dk(c))
            for x in (18, 28, 50): v.cyl(x, y1 - 5, 2.6, 37, 43, ('clay', 3)); v.cyl(x, y1 - 5, 1.6, 43, 45, ('clay', 2))
        elif style == 'volcanic':                                          # a chimney over the forge room, glowing at its mouth
            v.box(24, 20, 37, 34, 28, 56, wl, seam=sm); v.box(23, 19, 56, 35, 29, 58, dk(wl)); v.box(26, 22, 57, 32, 26, 58.5, ('fire', 4), glow=True)
        elif style == 'barrens':                                           # a heap of bones on the roof, picked clean
            for (bx, by) in ((20, 22), (26, 28), (40, 20), (34, 30)): v.rod((bx, by, 38), (bx + 6, by + 2, 39), 1.0, ('fur_cream', 3))
            v.ell(30, 24, 39, 2.4, 2, 2.2, ('fur_cream', 3))
        if style == 'barrens':                                             # skulls set along the parapet, a ribcage arch over the door
            for x in range(x0 + 2, x1, 7): v.ell(x + 2, y1 - .5, 42.5, 2, 1.8, 1.8, ('fur_cream', 3)); v.box(x + 1, y1 + 1, 42, x + 2, y1 + 1.6, 43, ('ink', 1)); v.box(x + 3, y1 + 1, 42, x + 4, y1 + 1.6, 43, ('ink', 1))
            for k in range(5): v.rod((44 + k * 6, y1 + 2, 30), (56, y1 + 2, 38), .9, ('fur_cream', 3))
        elif style == 'volcanic':                                          # horns on the corners, a lava-red seam glowing through the brick
            for x, d in ((x0, -1), (x1, 1)): v.rod((x, y1, 40), (x + d * 5, y1 + 2, 50), 1.3, ('obsidian', 3)); v.rod((x + d * 5, y1 + 2, 50), (x + d * 3, y1 + 3, 55), 1.0, ('obsidian', 4))
            v.box(x0, y1, 8, x1, y1 + .9 + .2, 9, ('lava', 4), glow=True)
        elif style == 'desert':                                            # a painted band of the clan's blue under the parapet, rugs over the sill
            v.box(x0, y1, 31, x1, y1 + 1, 33, S['mark'])
            for x, c in ((82, ('cloth_red', 3)), (96, ('cloth_yellow', 3))): v.box(x - 1, y1 + 1, 10, x + 7, y1 + 2, 22, c); v.box(x, y1 + 1, 11, x + 6, y1 + 2.2, 12, dk(c))
    return fn


def hall_yurt(style):
    """The khan's great tent: a broad drum of felt over a lattice, a domed roof on its ring of poles, bands of red cloth round it, a
    painted door frame, and the horsetail standards of the war band planted either side of the door (in the snow country: fur over
    all of it, and tusks over the door)."""
    S = STYLES[style]; F = FOLK[style]

    def fn(v):
        rf = S['roof']; r2 = S['roof2']; post = S['post']; rail = S['rail']
        cx, cy, R, Ry = 56, 34, 48, 26
        v.cyl(cx, cy, R, 0, 28, rf, ry=Ry)
        for z in (8, 20): v.cyl(cx, cy, R + .4, z, z + 2, r2, ry=Ry + .4)
        for k in range(26):                                                # the dome, stepping in, a darker line every few courses
            f = 1.0 - (k / 26) ** 1.4
            v.cyl(cx, cy, max(4, R * f), 28 + k, 29 + k, rf if k % 5 else dk(rf), ry=max(3, Ry * f))
        v.cyl(cx, cy, 6, 54, 58, rail, ry=4); v.cyl(cx, cy, 4, 57, 59, dk(rail), ry=3)
        for a in range(0, 360, 30):                                        # the ropes that hold the felt down
            t = math.radians(a); x = cx + math.cos(t) * R; y = cy + math.sin(t) * Ry
            if y > cy - 4: v.rod((x, y, 26), (cx + math.cos(t) * 8, cy + math.sin(t) * 5, 52), .8, ('leather', 2))
        v.cut(44, cy + Ry - 6, 0, 68, cy + Ry + 4, 24)                      # the door, in a painted frame
        v.box(42, cy + Ry - 2, 0, 70, cy + Ry, 26, ('cloth_red', 3) if style == 'steppe' else ('wood_dark', 3)); v.box(46, cy + Ry - 2, 0, 66, cy + Ry - .5, 22, ('ink', 1))
        for x in (46, 62): v.box(x, cy + Ry - 2, 6, x + 4, cy + Ry + .5, 18, S['mark'])
        if style == 'steppe':                                              # the horsetail standards: a spear, a brass ball, the tails hanging
            for x in (28, 84):
                v.cyl(x, cy + Ry + 6, 1.2, 0, 62, post); v.ell(x, cy + Ry + 6, 62, 2, 2, 2, ('brass', 4))
                for dx in (-2, 0, 2): v.rod((x, cy + Ry + 6, 56), (x + dx * 1.4, cy + Ry + 7, 40), 1.0, ('hair_black', 2) if dx else ('fur_cream', 3))
            for x in (34, 78): v.box(x - 4, cy + Ry + 2, 0, x + 4, cy + Ry + 6, 6, ('wood', 3)); v.box(x - 3, cy + Ry + 3, 6, x + 3, cy + Ry + 5, 8, ('cloth_red', 3))
        else:
            crest(v, 'tusks', cx, cy + Ry, 26)
            v.cyl(cx, cy, R + .6, 26, 29, ('snow', 4), ry=Ry + .6)
    return fn


def hall_cap(style):
    """The spore-lord's hall: a great mushroom grown hollow, its fat stem walled with clay, windows glowing green, a vast spotted cap
    over all, and two smaller caps grown up against it as towers."""
    S = STYLES[style]; F = FOLK[style]

    def fn(v):
        wl = S['wall']; rf = S['roof']; r2 = S['roof2']; rail = S['rail']
        def cap(cx, cy, r, ry, z, h, stem_r, stem_ry):
            v.cyl(cx, cy, stem_r, 0, z, wl, ry=stem_ry, taper=-.15)
            v.cyl(cx, cy, r - 1, z - 2, z, dk(rf, 2), ry=ry - 1)           # the gills, a dark rim under the cap
            dome(v, cx, cy, z, r, ry, h, rf)
        cap(56, 32, 42, 26, 46, 22, 30, 18)
        cap(20, 38, 15, 11, 36, 11, 7, 6); cap(94, 40, 14, 10, 30, 10, 7, 6)
        for (x, y, r) in ((40, 22, 4), (66, 18, 5), (78, 32, 3.5), (50, 40, 3), (30, 34, 3.5), (58, 50, 4), (20, 26, 2.5), (96, 30, 2.5)):
            X, Y, Z = v._grid(); top = 46 + 22 * np.sqrt(np.clip(1 - ((X - 56) / 42.) ** 2 - ((Y - 32) / 26.) ** 2, 0, 1))
            v._set((((X - x) / r) ** 2 + ((Y - y) / (r * .8)) ** 2 <= 1) & (Z >= top - 2) & (v.m >= 0), r2)
        v.box(48, 48, 0, 64, 50, 22, ('ink', 1)); v.box(46, 48, 22, 66, 51, 25, rail)       # the door, under the gill rim
        for x in (38, 72): v.box(x, 47, 14, x + 6, 48.5, 22, ('magic_green', 4), glow=True); v.box(x - 1, 47.5, 13, x + 7, 49.5, 14, rail)
        v.box(18, 43.5, 12, 22, 45, 18, ('magic_green', 4), glow=True); v.box(92, 45.5, 10, 96, 47, 16, ('magic_green', 4), glow=True)
        for (x, y, z, r) in ((14, 34, 42, 2.4), (24, 32, 44, 2), (90, 38, 36, 2.2), (98, 40, 34, 1.8)): v.ell(x, y, z, r, r * .8, 1.4, r2)
        goblin_face(v, 56, 52, 32, F['face'], 1.0)
        for x in (32, 80):                                                 # spore lamps on stalks either side
            v.cyl(x, 60, 1, 0, 20, ('bark_dark', 2)); v.ell(x, 60, 21, 3.4, 3, 2, ('magic_pink', 3)); v.ell(x, 60, 19, 2, 2, 1.4, ('magic_green', 4), glow=True)
    return fn


def round_yurt(style):
    """A felt tent on a lattice: a low drum, a shallow dome, a painted door, a smoke hole with its flap."""
    S = STYLES[style]

    def fn(v):
        rf = S['roof']; r2 = S['roof2']
        v.cyl(24, 22, 19, 0, 14, rf, ry=15); v.cyl(24, 22, 19.3, 6, 8, r2, ry=15.3)
        for k in range(14):
            f = 1.0 - (k / 14) ** 1.3; v.cyl(24, 22, max(2.5, 19 * f), 14 + k, 15 + k, rf if k % 4 else dk(rf), ry=max(2, 15 * f))
        v.cyl(24, 22, 3.5, 27, 30, S['rail'], ry=2.6)
        v.cut(20, 33, 0, 28, 40, 11); v.box(19, 35, 0, 29, 37, 12, S['rail']); v.box(21, 35, 0, 27, 36.5, 10, ('ink', 1))
        if style == 'tundra': v.cyl(24, 22, 19.5, 13, 15, ('snow', 4), ry=15.5); v.ell(30, 18, 24, 5, 4, 2, ('snow', 4))
        else: v.box(20, 36.4, 4, 21, 37, 8, S['mark']); v.box(27, 36.4, 4, 28, 37, 8, S['mark'])
    return fn


def round_cap(style):
    """A home grown from a mushroom: a clay-walled stem, a spotted cap, a round door, a window glowing."""
    S = STYLES[style]

    def fn(v):
        wl = S['wall']; rf = S['roof']
        v.cyl(24, 24, 12, 0, 23, wl, ry=10, taper=-.12); v.cyl(24, 24, 19, 21, 23, dk(rf, 2), ry=15)
        dome(v, 24, 24, 23, 21, 17, 13, rf)
        for (x, y, r) in ((16, 18, 3), (30, 14, 3.5), (34, 28, 2.5), (20, 30, 2.4), (26, 22, 2)): v.ell(x, y, 34, r, r * .8, 1.5, S['roof2'])
        v.ycyl(32, 35, 24, 6, 5, ('ink', 1)); v.box(19, 33, 0, 29, 35, 6, ('ink', 1))
        v.box(31, 31.5, 12, 35, 33, 17, ('magic_green', 4), glow=True)
    return fn


def round_beehive(style):
    """A round house of stones laid dry, each ring a little further in till it closes in a dome: a low door with a big lintel stone,
    and what the clan sets over it."""
    S = STYLES[style]

    def fn(v):
        wl = lt(S['wall']) if style in ('barrens', 'volcanic') else S['wall']
        for k in range(26):
            f = 1.0 - (k / 26) ** 1.8 * .85
            v.cyl(24, 24, 17 * f, k, k + 1, wl if k % 4 else dk(wl), ry=15 * f)
        v.cut(20, 34, 0, 28, 42, 12); v.box(19, 36, 0, 29, 38, 12, dk(wl)); v.box(21, 36, 0, 27, 37.5, 10, ('ink', 1)); v.box(17, 35, 12, 31, 39, 15, ('stone', 2))
        if style == 'barrens': v.ell(24, 38, 16.5, 2.4, 1.8, 2.2, ('fur_cream', 3)); v.box(22.6, 39.6, 16.5, 23.6, 40.2, 17.5, ('ink', 1)); v.box(24.4, 39.6, 16.5, 25.4, 40.2, 17.5, ('ink', 1))
        elif style == 'volcanic': v.box(21, 37.5, 2, 27, 38.2, 9, ('fire', 3), glow=True); v.cyl(24, 24, 2.5, 25, 30, ('obsidian', 2))
        else: v.box(22, 38, 13, 26, 39.5, 15, S['mark'], glow=True)
    return fn


def round_adobe(style):
    """A round house of mud brick with a flat roof and a parapet, a rug hung for a door, a ladder to the roof where they sleep in the heat."""
    S = STYLES[style]

    def fn(v):
        wl = S['wall']
        v.cyl(24, 22, 16, 0, 22, wl, ry=14); v.cyl(24, 22, 16.4, 19, 22, dk(wl), ry=14.4); v.cyl(24, 22, 14, 21, 22, lt(wl), ry=12)
        for a in range(0, 360, 40):
            t = math.radians(a); v.box(24 + math.cos(t) * 15 - 1.5, 22 + math.sin(t) * 13 - 1.5, 22, 24 + math.cos(t) * 15 + 1.5, 22 + math.sin(t) * 13 + 1.5, 25, dk(wl))
        v.box(20, 35, 0, 28, 37, 14, S['cloth']); v.box(20, 36.5, 0, 28, 37, 2, dk(S['cloth'])); v.box(22, 36.6, 6, 26, 37.2, 10, S['mark'])
        for z in range(3, 22, 4): v.box(36, 34, z, 42, 36, z + 1, ('wood', 3))
        v.rod((36, 35, 0), (36, 34, 24), .8, ('wood', 3)); v.rod((42, 35, 0), (42, 34, 24), .8, ('wood', 3))
    return fn


def hut_round(style):
    """A round house: a drum of woven wattle (or of bark slabs), a cone of thatch with the zone's covering tied over its top, a low door."""
    S = STYLES[style]; F = FOLK[style]
    if F['round'] != 'wattle': return {'yurt': round_yurt, 'cap': round_cap, 'beehive': round_beehive, 'adobe': round_adobe}[F['round']](style)

    def fn(v):
        wall = ('wood_light', 3) if F['walls'] == 'planks' else (S['post2'] if F['walls'] == 'logs' else S['wall'])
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
        post = S['post']; rail = S['rail']
        wall = ('wood_light', 3) if F['walls'] == 'planks' else (S['post2'] if F['walls'] in ('logs', 'hide') else S['wall'])
        for x, y in ((8, 10), (40, 10), (8, 36), (40, 36)): v.cyl(x, y, 2.2, 0, 22, post); v.cyl(x, y, 4, 20, 22, ('stone', 3))    # stone caps against the rats
        v.box(4, 6, 22, 44, 40, 26, rail, seam=('x', 4))
        v.box(6, 8, 26, 42, 38, 42, wall, seam=('x', 5) if F['walls'] == 'planks' else ('z', 4))
        if F['hall'] == 'flat':                                            # a flat roof with a lip, as they build in the dry country
            v.box(4, 6, 42, 44, 40, 46, dk(wall)); v.box(7, 9, 46, 41, 37, 46, wall)
            for x in range(4, 44, 7): v.box(x, 38, 46, x + 3, 40, 49, dk(wall))
        else:
            gable(v, 2, 46, 4, 42, 42, 14, S['roof'], end=dk(wall), overhang=0)
            if style == 'tundra': v.box(2, 40, 44, 46, 43, 46, ('snow', 4))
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
        if style == 'steppe':                                              # rope strung between pegs, as the horsemen pen their herds
            for i in range(0, L + 1, 8):
                p = min(L - 1.5, i + 1.5); px, py = (p, 8) if along == 'x' else (8, p)
                v.cyl(px, py, 1.3, 0, 14, S['post']); v.ell(px, py, 14, 1.5, 1.5, 1, ('cloth_red', 3))
            for z in (6, 11):
                if along == 'x': v.box(0, 7.5, z, L, 8.5, z + 1, ('leather', 2))
                else: v.box(7.5, 0, z, 8.5, L, z + 1, ('leather', 2))
            return
        if style == 'desert':                                              # a low wall of mud brick, its top rounded by the wind
            if along == 'x': v.box(0, 5, 0, L, 11, 10, ('sandstone', 3), seam=('x', 5)); v.box(0, 5, 10, L, 11, 11, ('sandstone', 4))
            else: v.box(5, 0, 0, 11, L, 10, ('sandstone', 3), seam=('y', 5)); v.box(5, 0, 10, 11, L, 11, ('sandstone', 4))
            return
        for i in range(0, L + 1, 5):
            p = min(L - 1.5, i + 1.5)
            if along == 'x': v.cyl(p, 8, 1.2, 0, 15, S['post'])
            else: v.cyl(8, p, 1.2, 0, 15, S['post'])
        cols = {'meadow': (('wood_light', 3), ('bark_pale', 3)), 'autumn': (('wood_light', 3), ('straw', 3)), 'coast': (('straw', 2), ('straw', 3)),
                'swamp': (('reed', 2), ('reed', 3)), 'steppe': (('leather', 2), ('leather', 3)), 'barrens': (('fur_cream', 2), ('bark_dark', 2)),
                'volcanic': (('iron', 2), ('iron', 3)), 'crystal': (('iron', 3), ('wood_dark', 3)), 'fungal': (('bark_dark', 2), ('clay', 3))}.get(style, (S['rail'], S['post2']))
        tops = {'barrens': ('fur_cream', 3), 'fungal': ('magic_pink', 3), 'tundra': ('snow', 4), 'coast': ('cloth_red', 3), 'volcanic': ('iron', 4)}
        if style in tops:                                                  # what sits on the posts: skulls, caps, snow, floats, spikes
            for i in range(0, L + 1, 10):
                p = min(L - 1.5, i + 1.5); px, py = (p, 8) if along == 'x' else (8, p)
                if style == 'volcanic': v.rod((px, py, 15), (px, py, 20), .7, tops[style])
                elif style == 'fungal': v.ell(px, py, 16, 2.6, 2.4, 1.4, tops[style])
                else: v.ell(px, py, 16, 1.8, 1.7, 1.6, tops[style])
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


# ==================================================================== the other zones' own pieces

@model('stook', 1, 1, 26)
def _(v):
    """Sheaves of the reaped wheat stood up against each other to dry, tied at the top."""
    for k in range(6):
        a = k / 6 * math.tau; v.rod((8 + math.cos(a) * 5, 8 + math.sin(a) * 4, 0), (8 + math.cos(a) * 1, 8 + math.sin(a) * 1, 20), 1.8, ('wheat', 3 if k % 2 else 4))
    v.cyl(8, 8, 2.6, 14, 16, ('straw', 2)); v.ell(8, 8, 22, 2.6, 2.4, 3, ('wheat', 4))


@model('pumpkin_pile', 2, 1, 18, foot=[2, 1])
def _(v):
    """The harvest they took: pumpkins and gourds heaped against an upturned cart wheel."""
    for (x, y, z, r, c) in ((7, 9, 4, 5.5, ('cloth_orange', 3)), (16, 7, 4, 6, ('cloth_orange', 4)), (24, 9, 3.6, 5, ('cloth_orange', 3)),
                            (11, 6, 9, 4.4, ('cloth_orange', 4)), (20, 6, 9.5, 4.6, ('cloth_orange', 3)), (28, 12, 2.2, 3, ('cloth_yellow', 3)), (3, 12, 2, 2.6, ('leaf', 3))):
        v.ell(x, y, z, r, r * .85, r * .8, c); v.cyl(x, y, .9, z + r * .7, z + r * .7 + 2.5, ('leaf_dark', 3))
    v.ycyl(1, 3, 28, 9, 7, ('wood', 3)); v.ycyl(1, 3, 28, 9, 5.5, ('ink', 1)); v.ycyl(1, 3, 28, 9, 1.4, ('wood', 2))


@model('fish_rack', 2, 1, 30, foot=[2, 1])
def _(v):
    """Fish split and hung on a frame of poles to dry in the wind, a basket of more under it."""
    for x in (2, 30): v.rod((x, 4, 0), (x, 8, 26), 1.1, ('bark_pale', 3)); v.rod((x, 12, 0), (x, 8, 26), 1.1, ('bark_pale', 3))
    for z in (24, 14): v.xcyl(1, 31, 8, z, .9, ('bark_pale', 2))
    for z in (24, 14):
        for x in range(5, 29, 4):
            v.box(x, 7.5, z - 9, x + 2.4, 9, z, ('silver', 3) if (x // 4) % 2 else ('stone_warm', 4)); v.box(x - .5, 7.5, z - 11, x + 3, 9, z - 9, ('silver', 2))
    v.cyl(16, 12, 4, 0, 5, ('straw', 2)); v.ell(16, 12, 5, 3.4, 3.4, 1.4, ('silver', 3))


@model('cannon', 2, 1, 16, foot=[2, 1])
def _(v):
    """A ship's gun dragged ashore on its carriage, its mouth to the sea, a stack of shot by it."""
    v.box(6, 4, 2, 24, 13, 7, ('wood', 3), seam=('x', 6))
    for x in (8, 22): v.ycyl(2, 15, x, 3, 3, ('wood_dark', 3)); v.ycyl(1.6, 15.4, x, 3, 1, ('iron', 3))
    v.rod((4, 8.5, 10), (28, 8.5, 12), 3.6, ('iron', 2)); v.rod((24, 8.5, 11.6), (30, 8.5, 12.4), 4.2, ('iron', 3)); v.ell(4, 8.5, 10, 2.6, 2.6, 2.6, ('iron', 2))
    for (x, y, z) in ((2, 12, 1.4), (5, 13, 1.4), (3.5, 12.5, 3.6)): v.ell(x, y, z, 1.6, 1.6, 1.6, ('iron', 1))


@model('anchor', 1, 1, 28)
def _(v):
    """A great anchor stood up in the sand, chain heaped at its foot."""
    ir = ('iron', 2)
    v.rod((8, 8, 2), (8, 8, 24), 1.5, ir); v.rod((2, 8, 20), (14, 8, 20), 1.1, ir); v.ell(8, 8, 26, 2.2, 1.4, 2.2, ir)
    for dx in (-1, 1): v.rod((8, 8, 2), (8 + dx * 6, 8, 7), 1.4, ir); v.rod((8 + dx * 6, 8, 7), (8 + dx * 7, 8, 11), 1.1, ir)
    for k in range(6): v.cyl(5 + k, 12, 1.6, 0, 1.4, ('iron', 3))


@model('bottle_tree', 1, 1, 46)
def _(v):
    """A dead tree the witches have hung with bottles: green glass glowing on every twig, to catch what wanders by at night."""
    v.cyl(8, 8, 2.4, 0, 22, ('bark_dark', 2), taper=.3)
    for (a, b) in (((8, 8, 18), (2, 9, 30)), ((8, 8, 20), (14, 7, 34)), ((8, 8, 22), (8, 8, 42)), ((5, 8.5, 26), (1, 9, 38)), ((11, 7.5, 28), (15, 8, 40))):
        v.rod(a, b, .9, ('bark_dark', 2))
    for (x, y, z, c) in ((2, 9, 28, ('magic_green', 4)), (14, 7, 31, ('magic_teal', 4)), (8, 8, 38, ('magic_green', 4)), (1, 9, 35, ('magic_teal', 3)), (15, 8, 37, ('magic_green', 3)), (5, 8.5, 24, ('magic_green', 3))):
        v.box(x - .5, y, z - 1, x + .5, y + 1, z + 1, ('reed', 2)); v.ell(x, y + .5, z - 3, 1.3, 1.1, 2, c, glow=True)


@model('eel_trap', 1, 1, 14)
def _(v):
    """Woven reed traps for eels, long and narrow, stacked to dry."""
    for (y, z) in ((5, 2.6), (11, 2.6), (8, 7.4)):
        v.rod((2, y, z), (14, y, z), 2.6, ('reed', 2)); v.rod((14, y, z), (15.5, y, z), 1.4, ('reed', 3))
        for x in (4, 8, 12): v.rod((x, y - .2, z - 2.7), (x, y + .2, z + 2.7), .5, ('reed', 4))


@model('cap_basket', 1, 1, 16)
def _(v):
    """Baskets of picked caps, one of them glowing."""
    for (x, y, c, g) in ((5, 6, ('cloth_purple', 3), False), (11, 9, ('magic_green', 4), True)):
        v.cyl(x, y, 4, 0, 6, ('straw', 2)); v.cyl(x, y, 4.3, 5, 6, ('straw', 3))
        for (dx, dy) in ((-1.4, -1), (1.4, -.6), (0, 1.4)): v.ell(x + dx, y + dy, 7, 2.2, 2, 1.4, c, glow=g)
    v.ell(3, 13, 1.4, 2.4, 2, 1.4, ('cloth_purple', 3))


@model('tail_standard', 1, 1, 56)
def _(v):
    """A war band's standard: a spear with a brass ball, black and white horsetails hanging from a ring under it."""
    v.cyl(8, 9, 1.2, 0, 52, ('wood', 3)); v.rod((8, 9, 52), (8, 9, 56), .8, ('iron', 4)); v.ell(8, 9, 47, 2.2, 2.2, 2.2, ('brass', 4))
    v.cyl(8, 9, 4, 43, 44.5, ('brass', 3))
    for k in range(8):
        a = k / 8 * math.tau; v.rod((8 + math.cos(a) * 3.6, 9 + math.sin(a) * 3, 43), (8 + math.cos(a) * 5, 9 + math.sin(a) * 4, 26), .9, ('hair_black', 2) if k % 2 else ('fur_cream', 3))
    v.cyl(8, 9, 2.6, 0, 2, ('stone', 3))


@model('saddle_rail', 2, 1, 20, foot=[2, 1])
def _(v):
    """A rail where the riders hang their saddles and blankets."""
    for x in (3, 29): v.cyl(x, 8, 1.4, 0, 14, ('wood', 3))
    v.xcyl(1, 31, 8, 13, 1.3, ('wood_dark', 3))
    for (x, c) in ((9, ('leather', 3)), (22, ('leather', 2))):
        v.ell(x, 8, 14, 4.4, 3.6, 2.4, c); v.box(x - 3, 6, 5, x + 3, 10, 13, ('cloth_red', 3) if x < 16 else ('cloth_yellow', 3)); v.box(x - 1, 9.6, 8, x + 1, 10.4, 12, ('brass', 4))


@model('stall_desert', 2, 2, 34, foot=[2, 1])
def _(v):
    """A market stall: a counter of planks under a striped awning on four poles, pots and rolled rugs for sale."""
    for x, y in ((2, 8), (30, 8), (2, 26), (30, 26)): v.cyl(x, y, 1, 0, 28, ('wood', 3))
    for k in range(8): v.box(1 + k * 4, 6, 28, 5 + k * 4, 28, 30, ('cloth_orange', 3) if k % 2 else ('cloth_white', 3))
    v.box(1, 26, 24, 31, 28, 28, ('cloth_orange', 2))
    v.box(4, 18, 0, 28, 25, 10, ('wood', 3), seam=('x', 6))
    for (x, c) in ((7, ('clay', 3)), (13, ('clay', 4)), (19, ('copper', 3))): v.cyl(x, 21, 2.4, 10, 15, c); v.cyl(x, 21, 1.4, 15, 17, c)
    for (y, c) in ((10, ('cloth_red', 3)), (13, ('cloth_navy', 3))): v.xcyl(4, 28, y, 2.4, 2.4, c)
    v.ell(25, 21, 12, 2.6, 2.4, 2, ('cloth_yellow', 4))


@model('water_jars', 1, 1, 18)
def _(v):
    """Tall clay jars for water, stoppered, in the shade of a hide."""
    for (x, y, h) in ((5, 6, 13), (11, 6, 11), (8, 11, 12)):
        v.cyl(x, y, 3, 0, h, ('clay', 3), taper=.2); v.cyl(x, y, 1.6, h, h + 2, ('clay', 2)); v.cyl(x, y, 1.2, h + 2, h + 3, ('wood', 3))
        v.cyl(x, y, 3.1, h - 4, h - 3, ('clay', 2))


@model('skull_heap', 1, 1, 22)
def _(v):
    """A heap of skulls stacked into a cone, the top one crowned with a ring of bone."""
    for (x, y, z, r) in ((4, 8, 2, 2.6), (8, 6, 2, 2.6), (12, 8, 2, 2.6), (8, 11, 2, 2.6), (6, 8, 6.5, 2.5), (10, 8, 6.5, 2.5), (8, 9, 11, 2.6), (8, 8, 15, 2.4)):
        v.ell(x, y, z, r, r * .9, r * .85, ('fur_cream', 3))
        v.box(x - 1.2, y + r * .8, z, x - .2, y + r * .8 + .8, z + 1, ('ink', 1)); v.box(x + .2, y + r * .8, z, x + 1.2, y + r * .8 + .8, z + 1, ('ink', 1))
    for k in range(6): a = k / 6 * math.tau; v.rod((8 + math.cos(a) * 2, 8 + math.sin(a) * 2, 17), (8 + math.cos(a) * 2.6, 8 + math.sin(a) * 2.6, 21), .7, ('fur_cream', 4))


@model('anvil_block', 1, 1, 20, glow=True)
def _(v):
    """An anvil on a block of basalt, a blade glowing on it, tongs and a hammer laid by."""
    v.box(3, 5, 0, 13, 12, 8, ('basalt', 3)); v.box(2, 6, 8, 14, 11, 11, ('iron', 2)); v.box(4, 7, 11, 13, 10, 13, ('iron', 3)); v.rod((13, 8.5, 12), (16, 8.5, 11.5), 1.1, ('iron', 3))
    v.box(5, 8, 13, 12, 9, 13.8, ('fire', 4), glow=True)
    v.rod((1, 12, 1), (6, 13, 2), .7, ('iron', 3)); v.box(10, 12, 0, 15, 14, 2, ('iron', 2)); v.rod((10, 13, 1), (6, 14, 1), .7, ('wood', 3))


@model('slag_heap', 1, 1, 16, glow=True)
def _(v):
    """A heap of slag from the furnaces, black and broken, still glowing where it cracked."""
    v.ell(8, 8, 2, 7, 6, 7, ('obsidian', 2)); v.ell(5, 9, 5, 3.4, 3, 3, ('basalt', 2)); v.ell(11, 7, 6, 3, 3, 3.4, ('obsidian', 3))
    for (x, y, z) in ((6, 12.5, 4), (10, 12, 6), (8, 11, 8)): v.box(x, y, z, x + 2, y + 1, z + 1, ('lava', 4), glow=True)


@model('sluice', 3, 1, 22, foot=[3, 1])
def _(v):
    """A sluice for washing the crystal gravel: a long box of planks on trestles, sloping, water running down its riffles into a tub."""
    for x in (6, 24, 42): v.box(x - 1, 6, 0, x + 1, 11, 6 + (48 - x) // 6, ('wood_dark', 3))
    for x in range(2, 46):
        z = 7 + (46 - x) // 6
        v.box(x, 5, z, x + 1, 12, z + 1, ('wood', 3)); v.box(x, 5, z + 1, x + 1, 6, z + 4, ('wood', 2)); v.box(x, 11, z + 1, x + 1, 12, z + 4, ('wood', 2))
        v.box(x, 6, z + 1, x + 1, 11, z + 1.8, ('water', 4) if x % 5 else ('wood_dark', 3))
    v.cyl(2, 8.5, 4, 0, 6, ('wood', 3)); v.cyl(2, 8.5, 3.2, 5, 6, ('water', 4))
    for x in (16, 30): v.box(x, 6.5, 12, x + 1.5, 7.5, 13.2, ('crystal_blue', 4), glow=True)


@model('sled_tundra', 2, 1, 20, foot=[2, 1])
def _(v):
    """A dog sled loaded with furs and lashed bundles, its runners curling up at the front."""
    for y in (4, 13):
        v.box(2, y - 1, 0, 28, y + 1, 1.4, ('wood_dark', 3)); v.rod((28, y, .7), (31, y, 4), .9, ('wood_dark', 3)); v.rod((31, y, 4), (30, y, 7), .8, ('wood_dark', 3))
        for x in (5, 14, 23): v.box(x, y - 1, 1, x + 1.5, y + 1, 6, ('wood', 3))
    v.box(3, 3, 6, 27, 14, 8, ('wood', 3), seam=('x', 4))
    v.ell(10, 8.5, 11, 6, 5, 3.5, ('fur_cream', 3)); v.ell(20, 8.5, 11, 5.4, 4.6, 4, ('leather', 3)); v.box(19, 3, 9, 21, 14, 15, ('leather', 2))
    for x in (3, 4): v.rod((x, 4, 6), (x - 1, 4, 16), .8, ('wood_dark', 3)); v.rod((x, 13, 6), (x - 1, 13, 16), .8, ('wood_dark', 3))
    v.box(1, 4, 15, 3, 13, 16.5, ('wood_dark', 3))


@model('ice_hole', 1, 1, 12, solid=0)
def _(v):
    """A hole cut in the ice for fishing, the cut blocks stacked by it, a line on a stick over the water."""
    v.box(1, 3, 0, 15, 14, .6, ('snow', 4)); v.cyl(7, 9, 4, 0, 1, ('water', 2), ry=3); v.cyl(7, 9, 4.5, 0, .8, ('ice', 4), ry=3.5)
    v.box(11, 3, 0, 15, 7, 4, ('ice', 3)); v.box(12, 4, 4, 15, 7, 6, ('ice', 4))
    v.rod((1, 12, 0), (8, 10, 9), .7, ('wood', 3)); v.box(8, 9.5, 1, 8.6, 10, 9, ('straw', 4))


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
