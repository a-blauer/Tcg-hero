"""0.92.0 (cityin): the furniture of the city's shops, the tavern, the guild and the workshops you own: the in_* pieces and the rugs in
assets/world/props.png, redrawn as small solid models with the fixtures' renderer (art92_cityin_vox.py), so they share the fixtures' light,
palette, outlines and contact shadows. Each stands on its footprint exactly as a fixture does (its foot on the picture's row h - 2); the
rugs are flat weaves drawn from above, the size of their footprint. They are laid in this task's band of props.png (city-in, from y 4100)
and their data/props.json entries point there; the old cells are cleared. Every other prop is left as it is.
Run from art_src:   python3 art92_cityin_props.py        (a 4x sheet goes to PREVIEW/cityin_props.png)
"""
import os, json, random, math
import numpy as np
from art92_cityin_vox import Vox, M, mid, shade, look, PAL, RAMPS, report, report_line, P, PREVIEW, Image, load_json

BAND = (4100, 4400)
WD, OAK, PINE, IRON, BRASS, PAPER, GLASS = ('wood_dark', 2), ('wood', 3), ('wood_light', 2), ('iron', 3), ('brass', 4), ('ui_paper', 4), ('ice', 3)
CARDC = [('rarity_mythic', 2), ('rarity_rare', 2), ('rarity_epic', 2), ('rarity_uncommon', 2), ('berry', 3)]
F = {}


FOOT = {}
def furn(name, tw, th, h):
    def deco(fn):
        v = Vox(tw, th, h); fn(v); F[name] = v; FOOT[name] = (tw, th); return fn
    return deco


def table(v, x0, y0, x1, y1, top, col=OAK, thick=3, leg=2):
    for lx in (x0 + 1, x1 - 1 - leg):
        for ly in (y0 + 1, y1 - 1 - leg): v.box(lx, ly, 0, lx + leg, ly + leg, top - thick, shade(col, -1))
    v.box(x0 + 1, y0 + 1, top - thick - 2, x1 - 1, y1 - 1, top - thick, shade(col, -1)); v.box(x0, y0, top - thick, x1, y1, top, col)


def stool(v, cx, cy, h=9, seat=('cloth_red', 3)):
    for dx, dy in ((-2, -2), (1, -2), (-2, 1), (1, 1)): v.box(cx + dx, cy + dy, 0, cx + dx + 1, cy + dy + 1, h - 2, ('wood', 2))
    v.cyl(cx, cy, 3.4, h - 2, h, seat)


def mug(v, x, y, z, col=('cloth_white', 3)):
    v.cyl(x, y, 1.6, z, z + 3, col); v.cyl(x, y, 1.0, z + 2, z + 3, ('bark', 2)); v.box(int(x) + 1, int(y), z + 1, int(x) + 2, int(y) + 1, z + 2, col)


def card(v, x, y, z, c):
    v.box(x, y, z, x + 4, y + 5, z + 1, PAPER, flat=True); v.box(x + 1, y + 1, z, x + 3, y + 3, z + 1, c, flat=True)


def lamp(v, x, y, z, shade_col=('cloth_green', 3)):
    """A banker's lamp: a brass foot and stem, a coloured glass shade, its light under it."""
    v.cyl(x, y, 1.8, z, z + 1, BRASS); v.box(int(x), int(y), z + 1, int(x) + 1, int(y) + 1, z + 6, BRASS)
    v.box(int(x) - 3, int(y) - 1, z + 6, int(x) + 4, int(y) + 2, z + 8, shade_col); v.box(int(x) - 2, int(y), z + 5, int(x) + 3, int(y) + 2, z + 6, ('light_warm', 2), glow=True)


# ------------------------------------------------------------------ the tavern
@furn('in_table_tavern', 2, 2, 18)
def _(v):
    """A round oak table on a stout pedestal with two stools, two mugs and a hand of cards left mid-game."""
    v.cyl(16, 16, 2.2, 0, 10, ('wood', 2)); v.cyl(16, 16, 6, 0, 2, ('wood', 2)); v.cyl(16, 16, 12.5, 10, 13, OAK, ry=10.5)
    mug(v, 10, 12, 13); mug(v, 22, 19, 13, ('clay', 4)); card(v, 14, 13, 13, CARDC[1]); card(v, 18, 12, 13, CARDC[4])
    stool(v, 3, 17); stool(v, 29, 17)


@furn('in_table_tea', 2, 2, 18)
def _(v):
    """A little round tea table under a white cloth: a teapot, two cups, a plate of biscuits."""
    v.cyl(16, 16, 1.8, 0, 9, ('wood', 2)); v.cyl(16, 16, 5, 0, 1, ('wood', 2)); v.cyl(16, 16, 11.5, 9, 11, OAK, ry=9.5)
    v.cyl(16, 16, 12, 6, 11, ('cloth_white', 3), ry=10); v.cut(0, 0, 0, 32, 32, 6)
    v.ell(15, 14, 13, 3, 2.6, 2.4, ('cloth_teal', 3)); v.box(18, 14, 12, 20, 15, 14, ('cloth_teal', 3)); v.box(14, 14, 15, 16, 15, 16, ('cloth_teal', 4))
    v.cyl(9, 18, 1.4, 11, 13, ('cloth_white', 4)); v.cyl(23, 17, 1.4, 11, 13, ('cloth_white', 4)); v.cyl(20, 20, 2.4, 11, 12, ('cloth_white', 4)); v.box(19, 19, 12, 22, 21, 13, ('wheat', 3))


@furn('in_table_map', 4, 2, 20)
def _(v):
    """The guild's map table: a long heavy table with a map of the realm spread on it, markers on the map and a candle stand."""
    table(v, 1, 3, 63, 29, 13, ('wood', 2), thick=3, leg=3)
    v.box(6, 6, 13, 58, 26, 14, ('ui_paper', 3), flat=True)
    for (x0, y0, x1, y1, c) in ((10, 9, 26, 17, ('cloth_blue', 3)), (28, 10, 46, 22, ('leaf', 3)), (14, 18, 26, 24, ('clay', 3)), (46, 8, 54, 14, ('cloth_white', 2))):
        v.box(x0, y0, 13, x1, y1, 14, c, flat=True)
    for (x, y, c) in ((20, 12, ('cloth_red', 2)), (36, 16, ('cloth_red', 2)), (49, 11, ('cloth_blue', 2))): v.box(x, y, 14, x + 2, y + 2, 17, c)
    v.cyl(56, 23, 1.6, 14, 15, BRASS); v.cyl(56, 23, 1.0, 15, 19, ('cloth_white', 4)); v.box(56, 23, 19, 57, 24, 21, ('fire', 5), glow=True)


@furn('in_stool', 1, 1, 14)
def _(v):
    """A tall bar stool with a red leather seat."""
    for dx, dy in ((-3, -3), (2, -3), (-3, 2), (2, 2)): v.box(8 + dx, 8 + dy, 0, 9 + dx, 9 + dy, 10, ('wood', 2))
    v.box(5, 5, 4, 11, 11, 5, ('wood', 2)); v.cyl(8.5, 8.5, 4, 10, 12, ('cloth_red', 3))


@furn('in_bench', 2, 1, 14)
def _(v):
    """A plain oak bench, its seat boards lit along the top."""
    for x in (3, 26):
        v.box(x, 5, 0, x + 3, 12, 7, ('wood', 2))
    v.box(1, 4, 7, 31, 13, 9, OAK, seam=('y', 3)); v.box(5, 7, 3, 27, 9, 4, ('wood', 2))


@furn('in_kegs', 2, 1, 26)
def _(v):
    """Kegs on a timber cradle, their ends to the room, a brass tap in each."""
    v.box(2, 3, 0, 30, 14, 3, ('wood', 2))
    for k, (cx, cz) in enumerate(((9, 9), (23, 9), (16, 19))):
        v.ycyl(3, 13, cx, cz, 6.0, OAK); v.ycyl(4, 5, cx, cz, 6.3, IRON); v.ycyl(10, 11, cx, cz, 6.3, IRON); v.ycyl(12, 13, cx, cz, 5.0, ('wood', 4))
        v.box(cx - 1, 13, cz - 3, cx + 1, 15, cz - 1, BRASS)


# ------------------------------------------------------------------ comfortable things
@furn('in_armchair', 1, 1, 24)
def _(v):
    """A wingback armchair in red velvet: a high back with wings either side, rolled arms, a plump seat, short turned legs."""
    R = ('cloth_red', 3)
    for x in (2, 13):
        for y in (3, 13): v.box(x, y, 0, x + 1, y + 1, 3, ('wood_dark', 2))
    v.box(2, 3, 3, 14, 14, 8, R)                                                                             # the seat's base
    v.box(3, 6, 8, 13, 14, 10, ('cloth_red', 4))                                                             # the cushion
    v.box(2, 2, 8, 14, 6, 22, R); v.box(4, 2, 20, 12, 5, 23, R)                                              # the high back, rounded at the top
    v.box(1, 3, 8, 3, 9, 21, R); v.box(13, 3, 8, 15, 9, 21, R)                                               # the wings
    v.box(1, 8, 8, 3, 14, 13, R); v.box(13, 8, 8, 15, 14, 13, R)                                             # the arms, rolled at the front
    v.ycyl(13, 14, 2, 12, 1.6, ('cloth_red', 4)); v.ycyl(13, 14, 14, 12, 1.6, ('cloth_red', 4))
    v.box(5, 4, 12, 11, 5, 19, ('cloth_red', 2), flat=True)                                                   # a buttoned panel


@furn('in_plant', 1, 1, 28)
def _(v):
    """A tall potted plant: a glazed pot and a leafy fig, its leaves in clusters lit from the top left."""
    v.cyl(8, 9, 4.2, 0, 8, ('cloth_teal', 3), taper=-.15); v.cyl(8, 9, 4.6, 7, 9, ('cloth_teal', 4)); v.cyl(8, 9, 3.6, 8, 9, ('wood_dark', 1))
    v.box(7, 8, 9, 9, 10, 16, ('bark', 3))
    for (cx, cy, cz, r, t) in ((8, 9, 15, 5.2, 3), (4.5, 9, 19, 3.6, 3), (11.5, 9.5, 19.5, 3.6, 4), (8, 10, 22.5, 3.6, 4), (6, 8, 24.5, 2.4, 5)):
        v.ell(cx, cy, cz, r, r * .8, r * .85, ('leaf', t))


# ------------------------------------------------------------------ the bakery
@furn('in_cakes', 3, 1, 24)
def _(v):
    """The bakery's glass case of cakes: a panelled oak base, a glass front and top, cakes on two tiers."""
    v.box(1, 2, 0, 47, 15, 10, OAK, seam=('x', 12)); v.box(1, 2, 10, 47, 15, 11, ('wood', 4))
    for x in (1, 46): v.box(x, 2, 11, x + 1, 15, 21, ('wood', 4))                                            # the case's corner posts and rim; its glass is clear
    v.box(1, 2, 20, 47, 3, 21, ('wood', 4)); v.box(1, 14, 20, 47, 15, 21, ('wood', 4)); v.box(2, 14, 12, 46, 15, 13, ('ice', 4)); v.box(5, 14, 16, 9, 15, 19, ('ice', 4), flat=True)
    cakes = [('cloth_pink', 4), ('wheat', 3), ('cloth_white', 4), ('berry', 3), ('cloth_yellow', 4), ('wood', 4)]
    for k, x in enumerate(range(6, 44, 7)):
        c = cakes[k % len(cakes)]; v.cyl(x, 8, 2.6, 11, 15, c); v.cyl(x, 8, 2.6, 15, 16, ('cloth_white', 4)); v.box(x, 8, 16, x + 1, 9, 17, ('berry', 3))


@furn('in_cooling', 2, 1, 36)
def _(v):
    """A tall cooling rack of fresh loaves: three slatted shelves on an oak frame."""
    for x in (2, 28): v.box(x, 4, 0, x + 2, 12, 32, OAK)
    r = random.Random(3)
    for z in (6, 16, 26):
        v.box(2, 4, z - 1, 30, 12, z, ('wood', 4))
        for x in range(5, 27, 6): v.ell(x + 2, 8, z + 1.8, 2.8, 2.6, 2.0, r.choice((('wheat', 3), ('wheat', 2), ('leaf_autumn', 3))))


@furn('in_sacks', 1, 1, 18)
def _(v):
    """Two canvas flour sacks, tied at the neck, a red stripe round each, leaning together."""
    for (cx, cy, h) in ((5.5, 8, 13), (10.5, 10, 11)):
        v.cyl(cx, cy, 3.4, 0, h - 3, ('cloth_white', 2)); v.cyl(cx, cy, 2.6, h - 3, h - 1, ('cloth_white', 2), taper=.4); v.cyl(cx, cy, 1.2, h - 1, h + 1, ('straw', 2))
        v.cyl(cx, cy, 3.5, 4, 6, ('cloth_red', 2))


@furn('in_basket', 1, 1, 12)
def _(v):
    """A wicker basket heaped with bread rolls."""
    v.cyl(8, 9, 5.2, 0, 5, ('straw', 2), taper=-.2); v.cyl(8, 9, 5.6, 4, 5, ('straw', 3))
    for (x, y) in ((6, 8), (10, 8), (8, 11), (8, 6)): v.ell(x, y, 6, 2.2, 2, 1.6, ('wheat', 3))


@furn('in_counter_bakery', 4, 1, 26)
def _(v):
    """The bakery counter: a cream-painted front with panels, an oak top, a glass dome of pastries, a till and a lamp."""
    v.box(1, 3, 0, 63, 14, 12, ('cloth_white', 3), seam=('x', 16)); v.box(0, 2, 12, 64, 15, 15, OAK)
    v.cyl(16, 8.5, 6, 15, 16, ('wood', 4)); v.ell(16, 8.5, 16, 5.4, 4.4, 5, GLASS); v.ell(14, 8.5, 17, 1.8, 1.8, 1.4, ('cloth_pink', 4)); v.ell(18, 9, 17, 1.8, 1.8, 1.4, ('wheat', 3))
    v.box(36, 5, 15, 44, 11, 20, BRASS); v.box(37, 5, 20, 43, 8, 23, BRASS); v.box(38, 8, 20, 42, 11, 21, ('brass', 3))
    lamp(v, 54, 8, 15, ('cloth_orange', 3))


# ------------------------------------------------------------------ the apothecary
@furn('in_cauldron', 2, 2, 22)
def _(v):
    """A big iron cauldron on three legs over a small fire, a green brew bubbling in it, a ladle hooked on its rim."""
    for (x, y) in ((9, 12), (23, 12), (16, 24)): v.box(x - 1, y - 1, 0, x + 1, y + 1, 5, ('iron', 2))
    v.box(10, 14, 0, 22, 22, 2, ('ember', 3), glow=True); v.box(13, 16, 2, 19, 20, 4, ('fire', 4), glow=True)
    v.ell(16, 17, 9, 11, 9, 7, ('iron', 2)); v.cut(0, 0, 13, 32, 32, 22); v.cyl(16, 17, 11, 12, 13, ('iron', 3))
    v.cyl(16, 17, 9.2, 12, 13, ('magic_green', 2), glow=True); v.ell(13, 15, 13, 1.6, 1.6, 1, ('magic_green', 4), glow=True); v.ell(19, 19, 13, 1.2, 1.2, .8, ('magic_green', 3), glow=True)
    v.rod((24, 16, 13), (28, 12, 20), .7, ('wood', 4))


@furn('in_alchemy', 3, 1, 26)
def _(v):
    """An alchemist's bench: an alembic on a burner, flasks of coloured brews, a rack of test tubes, a mortar."""
    table(v, 1, 3, 47, 14, 12, ('wood', 2))
    v.cyl(9, 8.5, 2, 12, 14, IRON); v.box(8, 8, 14, 10, 9, 15, ('fire', 5), glow=True); v.ell(9, 8.5, 18, 3.6, 3, 3.4, ('ice', 4)); v.ell(9, 8.5, 17, 2.8, 2.4, 2, ('crystal_pink', 3))
    v.rod((10, 8.5, 21), (16, 8.5, 22), .6, ('ice', 4)); v.rod((16, 8.5, 22), (19, 8.5, 16), .6, ('ice', 4))
    for k, (x, c) in enumerate(((22, ('magic_green', 2)), (27, ('crystal_blue', 3)), (32, ('crystal_violet', 3)))):
        v.cyl(x, 8.5, 2.2, 12, 16, c); v.cyl(x, 8.5, 1, 16, 19, ('ice', 4)); v.box(x, 8, 19, x + 1, 9, 20, ('wood', 4))
    v.box(37, 6, 12, 45, 11, 13, ('wood', 3)); [v.box(38 + k * 2, 7, 13, 39 + k * 2, 8, 17, ('ice', 4)) for k in range(4)]
    v.cyl(42, 12, 2.2, 12, 14, ('stone', 3))


@furn('in_herbrack', 2, 1, 36)
def _(v):
    """A drying rack of herbs: bunches hung upside down from three rails, jars of dried leaves on its foot."""
    for x in (2, 28): v.box(x, 6, 0, x + 2, 10, 34, ('wood', 2))
    r = random.Random(5)
    for z in (32, 22):
        v.box(2, 7, z, 30, 9, z + 2, ('wood', 3))
        for x in range(5, 28, 5):
            c = r.choice((('leaf', 3), ('leaf_dark', 4), ('straw', 3), ('petal_violet', 3), ('leaf_autumn', 3)))
            v.box(x, 8, z - 1, x + 1, 9, z, ('straw', 2)); v.ell(x + .5, 8.5, z - 4.5, 2, 1.8, 3.4, c)
    v.box(2, 6, 0, 30, 10, 2, ('wood', 2))
    for k, x in enumerate((7, 14, 21)): v.cyl(x, 8, 2.2, 2, 8, ('ice', 4)); v.cyl(x, 8, 1.6, 2, 6, [('leaf', 3), ('straw', 3), ('cloth_red', 3)][k])


@furn('in_jars', 1, 1, 22)
def _(v):
    """A little shelf of glass jars: powders and leaves, each a different colour, cork stoppers."""
    v.box(1, 4, 0, 15, 12, 2, ('wood', 2)); v.box(1, 4, 9, 15, 12, 10, ('wood', 3)); v.box(1, 4, 0, 2, 12, 18, ('wood', 2)); v.box(14, 4, 0, 15, 12, 18, ('wood', 2))
    for z0 in (2, 10):
        for k, x in enumerate((4, 8, 12)):
            c = [('cloth_red', 3), ('cloth_yellow', 3), ('cloth_green', 3), ('crystal_blue', 3), ('petal_violet', 3), ('cloth_orange', 3)][k + (z0 // 10) * 3]
            v.cyl(x, 8, 1.8, z0, z0 + 5, ('ice', 4)); v.cyl(x, 8, 1.3, z0, z0 + 4, c); v.box(x - 1, 7, z0 + 5, x + 1, 9, z0 + 6, ('wood_light', 3))


@furn('in_counter_apoth', 4, 1, 26)
def _(v):
    """The apothecary's counter: a green-painted front of little drawers, an oak top, a brass scale, jars, a lamp."""
    v.box(1, 3, 0, 63, 14, 12, ('cloth_green', 2)); v.box(0, 2, 12, 64, 15, 15, OAK)
    for x in range(4, 60, 8):
        for z in (3, 8): v.box(x, 13, z, x + 6, 14, z + 3, ('cloth_green', 3)); v.box(x + 2, 14, z + 1, x + 4, 15, z + 2, BRASS)
    v.box(12, 7, 15, 22, 10, 16, BRASS); v.box(16, 8, 16, 18, 9, 22, BRASS); v.box(11, 8, 22, 23, 9, 23, BRASS)
    v.cyl(12, 8.5, 2.4, 19, 20, BRASS); v.cyl(22, 8.5, 2.4, 19, 20, BRASS)
    for k, x in enumerate((30, 35, 40)): v.cyl(x, 8.5, 2, 15, 20, ('ice', 4)); v.cyl(x, 8.5, 1.4, 15, 19, [('crystal_pink', 3), ('magic_green', 2), ('crystal_blue', 3)][k])
    lamp(v, 54, 8, 15)


# ------------------------------------------------------------------ the smithy
@furn('in_anvil', 2, 1, 20)
def _(v):
    """An anvil on an oak stump, a hammer laid on its face."""
    v.cyl(16, 9, 6, 0, 9, ('bark', 3)); v.cyl(16, 9, 5.6, 8, 9, ('wood', 4))
    v.box(12, 7, 9, 21, 12, 11, ('iron', 2)); v.box(13, 8, 11, 20, 11, 13, ('iron', 2)); v.box(9, 7, 13, 23, 12, 16, IRON); v.box(6, 8, 13, 9, 11, 15, IRON); v.box(4, 9, 14, 6, 10, 15, IRON)
    v.box(15, 9, 16, 19, 11, 18, ('iron', 2)); v.rod((19, 10, 17), (25, 11, 16.5), .6, ('wood', 4))


@furn('in_quench', 1, 1, 18)
def _(v):
    """A quench tub of water, iron-hooped, tongs leaning in it."""
    v.cyl(8, 9, 5.4, 0, 10, OAK); v.cyl(8, 9, 5.7, 2, 3, IRON); v.cyl(8, 9, 5.7, 7, 8, IRON); v.cyl(8, 9, 4.6, 9, 10, ('water', 4))
    v.rod((10, 8, 9), (12, 5, 17), .55, ('iron', 4)); v.rod((11, 8, 9), (13, 5, 17), .55, ('iron', 4))


@furn('in_weapons', 3, 1, 34)
def _(v):
    """A weapon rack: swords, an axe and spears standing in an oak frame, a shield leaning at its end."""
    v.box(1, 4, 0, 47, 12, 3, ('wood', 2)); v.box(1, 6, 22, 47, 10, 24, OAK); v.box(1, 6, 0, 3, 10, 24, OAK); v.box(45, 6, 0, 47, 10, 24, OAK)
    for k, x in enumerate(range(6, 42, 5)):
        if k % 4 == 3: v.box(x, 7, 3, x + 1, 9, 30, ('wood', 4)); v.box(x - 1, 7, 30, x + 2, 9, 33, ('steel', 4))       # a spear
        elif k % 4 == 1: v.box(x, 7, 3, x + 1, 9, 22, ('wood', 4)); v.box(x - 2, 7, 18, x, 9, 23, ('steel', 4))         # an axe
        else: v.box(x, 7, 6, x + 2, 9, 26, ('steel', 4)); v.box(x - 1, 7, 4, x + 3, 9, 6, BRASS); v.box(x, 7, 2, x + 2, 9, 4, ('leather', 2))   # a sword, point up
    v.ell(44, 12, 9, 4, 1.6, 6, ('cloth_blue', 3)); v.ell(44, 13, 9, 1.4, 1, 1.4, BRASS)


@furn('in_armor', 1, 1, 32)
def _(v):
    """A suit of plate on a stand: helm, breastplate, pauldrons, a plume."""
    v.cyl(8, 9, 4, 0, 2, ('wood', 2)); v.box(7, 8, 2, 9, 10, 10, ('wood', 2))
    v.box(4, 6, 10, 12, 12, 21, ('steel', 4)); v.box(5, 6, 10, 11, 12, 12, ('steel', 3))                       # breastplate
    v.ell(3.5, 9, 20, 2.4, 3, 2, ('steel', 4)); v.ell(12.5, 9, 20, 2.4, 3, 2, ('steel', 4))                    # pauldrons
    v.ell(8, 9, 24.5, 3, 3, 3.2, ('steel', 4)); v.box(6, 11, 23, 10, 12, 24, ('ink', 2), flat=True)           # helm and its visor slit
    v.box(7, 8, 27, 9, 10, 31, ('cloth_red', 3))


@furn('in_grind', 2, 1, 24)
def _(v):
    """A grindstone on an oak frame, a treadle and a crank, a trough of water under the wheel."""
    v.box(4, 4, 0, 6, 12, 12, ('wood', 2)); v.box(24, 4, 0, 26, 12, 12, ('wood', 2)); v.box(4, 4, 10, 26, 12, 12, OAK)
    v.box(9, 5, 2, 21, 11, 6, OAK); v.box(10, 6, 5, 20, 10, 6, ('water', 4))
    v.ycyl(6, 10, 15, 14, 7, ('stone_warm', 3)); v.ycyl(9, 10, 15, 14, 2, ('iron', 4)); v.rod((15, 11, 14), (21, 13, 19), .6, ('iron', 4))


@furn('in_coal', 1, 1, 14)
def _(v):
    """A bin of coal, heaped, a small shovel in it."""
    v.box(2, 4, 0, 14, 13, 6, ('wood', 2)); v.cut(3, 5, 2, 13, 12, 6)
    for (x, y, z, r) in ((6, 8, 5, 2.4), (10, 8, 5.5, 2.6), (8, 10, 6.5, 2.2), (6, 11, 5, 2), (11, 11, 5, 1.8)): v.ell(x, y, z, r, r, r * .8, ('coal', 3))
    v.rod((11, 8, 7), (13, 5, 12), .55, ('wood', 4))


@furn('in_counter_smith', 4, 1, 26)
def _(v):
    """The smith's counter: a stone base with an oak top, a sword on display, a helm, an iron lamp."""
    v.box(1, 3, 0, 63, 14, 12, ('stone', 3)); v.box(0, 2, 12, 64, 15, 15, OAK)
    j = mid(('stone', 2))
    for z in (4, 8): v.m[1:63, 13, z] = j
    v.box(8, 8, 15, 30, 10, 16, ('steel', 4)); v.box(30, 7, 15, 32, 11, 16, BRASS); v.box(32, 8, 15, 37, 10, 16, ('leather', 2))
    v.ell(44, 8.5, 17.5, 3.6, 3, 3, ('steel', 4)); v.box(42, 11, 17, 47, 12, 18, ('ink', 2), flat=True)
    lamp(v, 55, 8, 15, ('iron', 3))


# ------------------------------------------------------------------ the outfitter
def mannequin(v, col, dress):
    v.cyl(8, 9, 3.6, 0, 2, ('wood', 2)); v.box(7, 8, 2, 9, 10, 10, ('wood', 2))
    if dress:
        for z in range(8, 22): hw = 2.6 + (21 - z) * .22; v.box(int(round(8 - hw)), 7, z, int(round(8 + hw)), 12, z + 1, col)
    else:
        v.box(4, 7, 10, 12, 12, 22, col); v.box(7, 11, 12, 9, 12, 20, shade(col, -1)); v.box(3, 7, 13, 4, 11, 21, col); v.box(12, 7, 13, 13, 11, 21, col)
    v.box(5, 7, 21, 11, 12, 24, ('fur_cream', 3)); v.ell(8, 9.5, 26.5, 2.4, 2.2, 2.6, ('fur_cream', 3)); v.box(7, 9, 24, 9, 10, 25, ('fur_cream', 3))
    v.box(6, 8, 22, 10, 12, 23, shade(col, 1))


@furn('in_mannequin', 1, 1, 32)
def _(v):
    """A dress form wearing a green gown, on a turned stand."""
    mannequin(v, ('cloth_green', 3), True)


@furn('in_mannequin_b', 1, 1, 32)
def _(v):
    """A dress form wearing a tailored coat."""
    mannequin(v, ('cloth_brown', 3), False)


@furn('in_sewing', 3, 1, 24)
def _(v):
    """A sewing table: an iron sewing machine, a bolt of cloth unrolled across it, spools of thread, scissors."""
    table(v, 1, 3, 47, 14, 12, ('wood', 3))
    v.box(8, 5, 12, 22, 12, 13, ('cloth_pink', 3)); v.box(12, 6, 13, 20, 10, 15, ('cloth_black', 3)); v.box(18, 6, 15, 20, 10, 20, ('cloth_black', 3)); v.box(12, 7, 19, 20, 9, 21, ('cloth_black', 3))
    v.box(13, 7, 15, 14, 8, 16, BRASS, flat=True); v.ycyl(6, 10, 21, 17, 1.6, BRASS)
    for k, (x, c) in enumerate(((28, ('cloth_red', 3)), (32, ('cloth_blue', 3)), (36, ('cloth_yellow', 3)))): v.cyl(x, 8, 1.4, 12, 16, c); v.cyl(x, 8, 1.8, 15, 16, ('wood', 4))
    v.box(40, 8, 12, 44, 9, 13, ('steel', 4)); v.box(41, 9, 12, 42, 11, 13, ('steel', 4))


@furn('in_bolts', 2, 1, 36)
def _(v):
    """A tall rack of cloth bolts on end, every colour the outfitter sells."""
    v.box(1, 3, 0, 31, 13, 2, ('wood', 2)); v.box(1, 3, 0, 3, 6, 34, ('wood', 2)); v.box(29, 3, 0, 31, 6, 34, ('wood', 2)); v.box(1, 3, 15, 31, 13, 17, OAK)
    cols = [('cloth_red', 3), ('cloth_blue', 3), ('cloth_yellow', 3), ('cloth_green', 3), ('cloth_purple', 3), ('cloth_white', 3), ('cloth_teal', 3), ('cloth_orange', 3)]
    for z0 in (2, 17):
        for k, x in enumerate(range(5, 28, 4)): v.box(x, 6, z0, x + 3, 12, z0 + 12 - (k % 2) * 2, cols[(k + z0) % len(cols)])


@furn('in_mirror', 1, 1, 34)
def _(v):
    """A tall standing mirror in a gilt oval frame on a little stand."""
    v.box(3, 8, 0, 13, 11, 2, ('wood', 2)); v.box(7, 9, 2, 9, 10, 6, ('wood', 2))
    v.ell(8, 9.5, 18, 5, 1.6, 12, ('gold', 3)); v.ell(8, 10.5, 18, 3.8, 1, 10.6, ('ice', 4), flat=True)
    v.box(5, 11, 22, 7, 12, 26, ('cloth_white', 4), flat=True)


@furn('in_hats', 1, 1, 34)
def _(v):
    """A hat stand with three hats on its pegs."""
    v.cyl(8, 9, 3.6, 0, 2, ('wood', 2)); v.box(7, 8, 2, 9, 10, 28, ('wood', 2))
    for (x, z, c) in ((3, 22, ('cloth_navy', 3)), (13, 18, ('cloth_red', 2)), (8, 29, ('cloth_brown', 3))):
        v.cyl(x, 9, 3.2, z, z + 1, c); v.cyl(x, 9, 2, z + 1, z + 4, c); v.box(x - 2, 10, z + 1, x + 2, 11, z + 2, ('cloth_yellow', 3))


@furn('in_counter_outfit', 4, 1, 26)
def _(v):
    """The outfitter's counter: a rose front with a brass rail, folded shirts, a tape measure, a lamp with a pink shade."""
    v.box(1, 3, 0, 63, 14, 12, ('cloth_pink', 3)); v.box(0, 2, 12, 64, 15, 15, OAK); v.box(1, 13, 3, 63, 15, 4, BRASS)
    for k, (x, c) in enumerate(((8, ('cloth_blue', 3)), (17, ('cloth_white', 3)), (26, ('cloth_green', 3)))): v.box(x, 6, 15, x + 7, 11, 17, c); v.box(x, 6, 17, x + 7, 11, 18, shade(c, 1))
    v.cyl(38, 8.5, 2.6, 15, 17, ('cloth_yellow', 3)); v.box(40, 8, 15, 46, 9, 16, ('cloth_yellow', 3))
    lamp(v, 55, 8, 15, ('cloth_pink', 3))


# ------------------------------------------------------------------ the card exchange
@furn('in_cardcase', 3, 1, 24)
def _(v):
    """A glass card case: a walnut base, a sloped glass top, rows of cards laid out under it."""
    v.box(1, 3, 0, 47, 14, 10, WD, seam=('x', 16)); v.box(1, 3, 10, 47, 14, 11, ('wood_dark', 3))
    for k, x in enumerate(range(5, 42, 6)): card(v, x, 6, 11, CARDC[k % 5])
    for x in (1, 46): v.box(x, 3, 11, x + 1, 14, 16, ('wood_dark', 3))                                        # a walnut rim round clear glass
    v.box(1, 3, 15, 47, 4, 16, ('wood_dark', 3)); v.box(1, 13, 15, 47, 14, 16, ('wood_dark', 3)); v.box(4, 13, 12, 10, 14, 14, ('ice', 4), flat=True)


@furn('in_pedestal', 1, 1, 30)
def _(v):
    """A marble pedestal with a rare card standing under a glass dome."""
    v.box(3, 5, 0, 13, 13, 2, ('marble', 3)); v.box(4, 6, 2, 12, 12, 17, ('marble', 3)); v.box(3, 5, 17, 13, 13, 19, ('marble', 4))
    v.box(6, 9, 19, 10, 10, 25, PAPER); v.box(7, 10, 20, 9, 11, 24, ('rarity_epic', 2), flat=True)
    v.ell(8, 9, 21, 4, 3.6, 6, GLASS); v.cut(5, 7, 19, 11, 12, 25); v.box(6, 9, 19, 10, 10, 25, PAPER); v.box(7, 10, 20, 9, 11, 24, ('rarity_epic', 2), flat=True)


@furn('in_rope', 1, 1, 20)
def _(v):
    """A brass stanchion with a loop of red velvet rope."""
    v.cyl(8, 9, 3.4, 0, 2, BRASS); v.box(7, 8, 2, 9, 10, 15, BRASS); v.ell(8, 9, 16, 1.8, 1.8, 1.8, BRASS)
    v.rod((9, 9, 13), (15, 9, 10), .7, ('cloth_red', 3)); v.rod((7, 9, 13), (1, 9, 10), .7, ('cloth_red', 3))


@furn('in_packs', 2, 1, 36)
def _(v):
    """A tall shelf of sealed booster packs, face out, in rows."""
    v.box(1, 3, 0, 31, 13, 34, WD); v.cut(3, 6, 2, 29, 13, 32)
    for z0 in (2, 12, 22): v.box(3, 6, z0 - 1, 29, 13, z0, ('wood_dark', 3))
    for z0 in (2, 12, 22):
        for k, x in enumerate(range(4, 27, 5)): v.box(x, 9, z0, x + 4, 11, z0 + 8, ('silver', 3)); v.box(x, 10, z0 + 2, x + 4, 11, z0 + 6, CARDC[(k + z0) % 5], flat=True)


@furn('in_counter_exchange', 4, 1, 26)
def _(v):
    """The exchange's counter: a walnut front with brass corners, a set of scales for weighing card lots, a ledger, a lamp."""
    v.box(1, 3, 0, 63, 14, 12, WD, seam=('x', 16)); v.box(0, 2, 12, 64, 15, 15, ('wood', 2)); v.box(1, 13, 0, 3, 15, 12, BRASS); v.box(61, 13, 0, 63, 15, 12, BRASS)
    v.box(8, 5, 15, 22, 12, 16, ('leather', 2)); v.box(9, 6, 16, 21, 11, 17, ('ui_paper', 4)); v.box(15, 6, 16, 16, 11, 17, ('ui_paper', 2))
    v.box(30, 7, 15, 40, 10, 16, BRASS); v.box(34, 8, 16, 36, 9, 22, BRASS); v.box(29, 8, 22, 41, 9, 23, BRASS); v.cyl(30, 8.5, 2.4, 19, 20, BRASS); v.cyl(40, 8.5, 2.4, 19, 20, BRASS)
    lamp(v, 54, 8, 15)


# ------------------------------------------------------------------ the tavern's bar and the guild
@furn('in_counter_tavern', 6, 1, 28)
def _(v):
    """The Gilded Hand's bar: a long panelled oak front, a polished top with a brass foot rail, taps, mugs and a candle."""
    v.box(1, 3, 0, 95, 14, 12, OAK, seam=('x', 12)); v.box(0, 2, 12, 96, 15, 15, ('wood', 4)); v.box(1, 15, 2, 95, 16, 3, BRASS)
    for x in (20, 28, 36): v.box(x, 4, 15, x + 2, 6, 22, BRASS); v.box(x, 6, 20, x + 2, 9, 22, BRASS)
    for k, x in enumerate((50, 56, 70, 78)): mug(v, x, 8 + (k % 2), 15, ('cloth_white', 3) if k % 2 else ('clay', 4))
    v.cyl(88, 8.5, 1.6, 15, 16, BRASS); v.cyl(88, 8.5, 1.0, 16, 20, ('cloth_white', 4)); v.box(88, 8, 20, 89, 9, 22, ('fire', 5), glow=True)


@furn('in_counter_guild', 4, 1, 28)
def _(v):
    """The guild's desk: a stone-and-oak front with the guild's blue, a ledger of contracts, a quill, a bell, a lamp."""
    v.box(1, 3, 0, 63, 14, 12, ('stone_warm', 3)); v.box(0, 2, 12, 64, 15, 15, OAK); v.box(20, 13, 2, 44, 15, 11, ('cloth_blue', 3)); v.box(30, 14, 4, 34, 15, 9, ('gold', 3), flat=True)
    v.box(8, 5, 15, 24, 12, 16, ('leather', 2)); v.box(9, 6, 16, 23, 11, 17, ('ui_paper', 4)); v.rod((22, 8, 17), (26, 5, 22), .5, ('cloth_white', 4))
    v.cyl(38, 8.5, 2.2, 15, 16, ('wood', 2)); v.ell(38, 8.5, 17, 1.8, 1.8, 1.8, BRASS)
    lamp(v, 54, 8, 15, ('cloth_blue', 3))


@furn('in_chest', 1, 1, 16)
def _(v):
    """A small iron-bound chest, its lid shut, a brass lock."""
    v.box(1, 5, 0, 15, 13, 7, ('wood', 3)); v.box(1, 5, 7, 15, 13, 10, ('wood', 4))
    for x in (3, 12): v.box(x, 4, 0, x + 1, 14, 11, IRON)
    v.box(7, 13, 4, 9, 14, 8, BRASS, flat=True); v.box(1, 13, 6, 15, 14, 7, ('wood', 2))


@furn('in_dummy', 1, 1, 30)
def _(v):
    """A training dummy: a post on a cross foot, a burlap body bound with rope, a bar for arms, a stuffed sack for a head."""
    v.box(3, 8, 0, 13, 10, 1, ('wood', 2)); v.box(7, 4, 0, 9, 14, 1, ('wood', 2)); v.box(7, 8, 1, 9, 10, 12, ('wood', 2))
    v.cyl(8, 9, 3.6, 12, 22, ('cloth_brown', 3)); v.cyl(8, 9, 3.7, 14, 15, ('straw', 2)); v.cyl(8, 9, 3.7, 19, 20, ('straw', 2))
    v.box(1, 8, 19, 15, 10, 21, ('wood', 3))
    v.ell(8, 9, 25, 3, 2.8, 3, ('cloth_white', 2)); v.box(7, 8, 22, 9, 10, 23, ('straw', 2))


@furn('in_trophy', 1, 1, 30)
def _(v):
    """A tournament cup on a marble plinth."""
    v.box(3, 5, 0, 13, 13, 12, ('marble', 3)); v.box(2, 4, 12, 14, 14, 14, ('marble', 4)); v.box(5, 12, 5, 11, 13, 9, BRASS, flat=True)
    v.cyl(8, 9, 2.6, 14, 15, ('gold', 3)); v.box(7, 8, 15, 9, 10, 18, ('gold', 3)); v.ell(8, 9, 22, 4, 3.4, 4, ('gold', 3)); v.cut(0, 0, 24, 16, 16, 30); v.cyl(8, 9, 3.4, 24, 25, ('gold', 4))
    for sx in (-1, 1): v.rod((8 + sx * 4, 9, 23), (8 + sx * 6, 9, 21), .6, ('gold', 3))


@furn('in_banner', 1, 1, 36)
def _(v):
    """A guild banner on a pole: blue with a gold border and the lion's head."""
    v.cyl(8, 9, 3, 0, 2, ('iron', 3)); v.box(7, 8, 2, 9, 10, 34, ('wood', 2)); v.box(2, 8, 32, 14, 10, 33, BRASS)
    for z in range(12, 32): hw = 5 if z > 16 else max(1, 5 - (16 - z)); v.box(8 - hw, 10, z, 8 + hw, 11, z + 1, ('cloth_blue', 3))
    v.box(4, 10, 29, 12, 11, 30, ('gold', 3), flat=True); v.box(6, 10, 21, 10, 11, 26, ('gold', 3), flat=True)


# ------------------------------------------------------------------ 1.2.0: the Champions' Hall
def cup(v, cx, cy, z, col):
    v.cyl(cx, cy, 2.4, z, z + 1, col); v.box(int(cx) - 1, int(cy) - 1, z + 1, int(cx) + 1, int(cy) + 1, z + 4, col); v.ell(cx, cy, z + 7, 3.6, 3.0, 3.6, col)
    v.cut(int(cx) - 5, int(cy) - 5, z + 9, int(cx) + 5, int(cy) + 5, z + 12); v.cyl(cx, cy, 3.0, z + 9, z + 10, shade(col, 1))


@furn('in_playtable', 3, 2, 20)
def _(v):
    """A tournament table: a green playmat ruled down the middle, a deck at each end, cards laid out on both sides, a numbered marker, two stools."""
    table(v, 8, 6, 40, 26, 11)
    v.box(10, 8, 11, 38, 24, 12, ('cloth_green', 3), flat=True); v.box(23, 8, 11, 25, 24, 12, ('cloth_green', 2), flat=True)
    v.box(10, 8, 11, 38, 9, 12, ('gold', 3), flat=True); v.box(10, 23, 11, 38, 24, 12, ('gold', 3), flat=True)
    v.box(11, 10, 12, 14, 15, 15, ('cloth_blue', 3)); v.box(34, 17, 12, 37, 22, 15, ('cloth_red', 3))
    for i, (x, y) in enumerate(((16, 10), (16, 17), (27, 10), (27, 17), (31, 10))): card(v, x, y, 12, CARDC[i % len(CARDC)])
    v.box(23, 6, 11, 25, 8, 18, BRASS); v.box(21, 6, 16, 27, 7, 20, PAPER, flat=True)
    stool(v, 3, 16, seat=('cloth_blue', 3)); stool(v, 45, 16, seat=('cloth_red', 3))


@furn('in_bracket', 4, 1, 42)
def _(v):
    """The bracket board: eight names down the left, four, two, and the champion's plate in gold on the right, on a dark board under a gilt rail."""
    for x in (6, 56): v.box(x, 7, 0, x + 2, 10, 12, WD); v.box(x - 2, 5, 0, x + 4, 12, 2, WD)
    v.box(2, 8, 12, 62, 10, 39, WD); v.box(4, 10, 14, 60, 11, 37, ('ink', 3), flat=True); v.box(1, 7, 39, 63, 11, 41, ('gold', 3))
    for z in (34, 32, 29, 27, 24, 22, 19, 17): v.box(6, 11, z, 17, 12, z + 1, PAPER, flat=True)
    for z in (33, 28, 23, 18): v.box(22, 11, z, 32, 12, z + 1, PAPER, flat=True)
    for z in (30, 20): v.box(37, 11, z, 47, 12, z + 1, PAPER, flat=True)
    v.box(51, 11, 24, 59, 12, 27, ('gold', 4), flat=True)
    for (x, z0, z1) in ((19, 32, 35), (19, 27, 30), (19, 22, 25), (19, 17, 20), (34, 28, 34), (34, 18, 24), (49, 20, 31)): v.box(x, 11, z0, x + 1, 12, z1, ('stone', 3), flat=True)


@furn('in_counter_arena', 4, 1, 28)
def _(v):
    """The registration desk: marble, the Ring's blue and red cloth across its front with a gilt cup between them, the entry ledger, a cup, a lamp."""
    v.box(1, 3, 0, 63, 14, 12, ('marble', 3)); v.box(0, 2, 12, 64, 15, 15, OAK)
    v.box(6, 13, 2, 29, 15, 11, ('cloth_blue', 3)); v.box(35, 13, 2, 58, 15, 11, ('cloth_red', 3)); v.box(30, 14, 3, 34, 15, 10, ('gold', 3), flat=True)
    v.box(8, 5, 15, 24, 12, 16, ('leather', 2)); v.box(9, 6, 16, 23, 11, 17, ('ui_paper', 4)); v.rod((22, 8, 17), (26, 5, 22), .5, ('cloth_white', 4))
    cup(v, 38, 8, 15, ('gold', 3)); lamp(v, 54, 8, 15, ('cloth_red', 3))


@furn('in_podium', 3, 1, 34)
def _(v):
    """The prizes on show: three marble steps, first in the middle and highest, with a gold cup, a silver and a bronze."""
    v.box(1, 3, 0, 15, 14, 9, ('marble', 3)); v.box(17, 3, 0, 31, 14, 15, ('marble', 4)); v.box(33, 3, 0, 47, 14, 6, ('marble', 3))
    v.box(21, 14, 5, 27, 15, 11, ('gold', 3), flat=True); v.box(5, 14, 2, 11, 15, 6, ('stone', 4), flat=True); v.box(37, 14, 1, 43, 15, 4, ('clay', 3), flat=True)
    cup(v, 24, 8, 15, ('gold', 3)); cup(v, 8, 8, 9, ('stone', 4)); cup(v, 40, 8, 6, ('clay', 3))


@furn('in_banner_red', 1, 1, 36)
def _(v):
    """The Ring's red banner on a pole, to hang across the hall from the blue."""
    v.cyl(8, 9, 3, 0, 2, ('iron', 3)); v.box(7, 8, 2, 9, 10, 34, ('wood', 2)); v.box(2, 8, 32, 14, 10, 33, BRASS)
    for z in range(12, 32): hw = 5 if z > 16 else max(1, 5 - (16 - z)); v.box(8 - hw, 10, z, 8 + hw, 11, z + 1, ('cloth_red', 3))
    v.box(4, 10, 29, 12, 11, 30, ('gold', 3), flat=True); v.box(6, 10, 21, 10, 11, 26, ('gold', 3), flat=True)


# ------------------------------------------------------------------ the workshops
@furn('in_bales', 2, 1, 20)
def _(v):
    """Bales of fresh paper, strapped, stacked two high."""
    for (x0, z0, c) in ((2, 0, ('ui_paper', 4)), (16, 0, ('ui_paper', 3)), (8, 8, ('ui_paper', 4))):
        v.box(x0, 4, z0, x0 + 13, 13, z0 + 8, c, seam=('z', 2)); v.box(x0 + 3, 4, z0, x0 + 4, 13, z0 + 8, ('straw', 2)); v.box(x0 + 9, 4, z0, x0 + 10, 13, z0 + 8, ('straw', 2))


@furn('in_vats', 2, 1, 22)
def _(v):
    """Two vats of ink, cyan and magenta, with a paddle across one."""
    for (cx, c) in ((9, ('cloth_teal', 3)), (23, ('cloth_pink', 3))):
        v.cyl(cx, 9, 6, 0, 13, OAK); v.cyl(cx, 9, 6.3, 3, 4, IRON); v.cyl(cx, 9, 6.3, 10, 11, IRON); v.cyl(cx, 9, 5, 12, 13, c)
    v.rod((5, 9, 14), (13, 8, 14), .6, ('wood', 4))


# ------------------------------------------------------------------ rugs: woven, seen from above, the size of their footprint
def rug_img(w, h, field, border, motif, seed=1, oval=False):
    """A rug lying flat: a field, a border band a step darker with a woven line, a simple repeated figure in the field, fringe at the ends."""
    a = np.zeros((h, w, 4), np.uint8); F_ = [tuple(c) for c in RAMPS[field[0]]]; B_ = [tuple(c) for c in RAMPS[border[0]]]; M_ = [tuple(c) for c in RAMPS[motif[0]]]
    yy, xx = np.mgrid[0:h, 0:w]
    inside = np.ones((h, w), bool) if not oval else (((xx + .5 - w / 2) / (w / 2)) ** 2 + ((yy + .5 - h / 2) / (h / 2)) ** 2 <= 1.0)
    a[inside, :3] = F_[field[1]]; a[inside, 3] = 255
    if not oval:
        band = inside & ((xx < 5) | (xx >= w - 5) | (yy < 4) | (yy >= h - 4)) & (yy >= 2) & (yy < h - 2)
        a[band, :3] = B_[border[1]]
        line = inside & (((xx == 2) | (xx == w - 3)) & (yy >= 4) & (yy < h - 4) | ((yy == 5) | (yy == h - 6)) & (xx >= 5) & (xx < w - 5))
        a[line, :3] = M_[motif[1]]
        for x in range(1, w - 1, 2): a[0:2, x, :3] = B_[max(1, border[1] - 1)]; a[h - 2:h, x, :3] = B_[max(1, border[1] - 1)]       # fringe
        a[0:2, 0::2, 3] = 0; a[h - 2:h, 0::2, 3] = 0; a[0:2, 1::2, 3] = 255; a[h - 2:h, 1::2, 3] = 255
        for cy in range(12, h - 8, 12):
            for cx in range(14, w - 10, 12):
                for d in range(-3, 4):
                    hw = 3 - abs(d)
                    a[cy + d, cx - hw:cx + hw + 1, :3] = M_[max(1, motif[1] - 1)] if abs(d) == 3 or hw == 0 else F_[min(len(F_) - 1, field[1] + 1)]
    else:
        ring = inside & ~(((xx + .5 - w / 2) / (w / 2 - 3)) ** 2 + ((yy + .5 - h / 2) / (h / 2 - 3)) ** 2 <= 1.0)
        a[ring, :3] = B_[border[1]]
        for (px, py, r) in ((w * .35, h * .4, 2.5), (w * .62, h * .55, 2), (w * .5, h * .3, 1.5)):
            m = ((xx - px) ** 2 + (yy - py) ** 2 <= r * r) & inside; a[m, :3] = M_[motif[1]]
    return Image.fromarray(a, 'RGBA')


RUGS = {'rug_red': lambda: rug_img(64, 48, ('cloth_red', 2), ('cloth_red', 1), ('gold', 3)),
        'rug_blue': lambda: rug_img(64, 48, ('cloth_blue', 2), ('cloth_navy', 2), ('cloth_white', 3)),
        'rug_green': lambda: rug_img(48, 32, ('cloth_green', 2), ('cloth_green', 1), ('cloth_yellow', 3)),
        'rug_hide': lambda: hide_rug()}


def hide_rug(w=40, h=32):
    """A hide rug: the pelt laid flat, its outline wavy with four legs and a neck, cream with two large brown patches, its edge a step darker."""
    a = np.zeros((h, w, 4), np.uint8); yy, xx = np.mgrid[0:h, 0:w]; cx, cy = w / 2 - .5, h / 2 - .5
    body = ((xx - cx) / 13.0) ** 2 + ((yy - cy) / 9.5) ** 2 <= 1.0
    for (lx, ly, ex, ey) in ((-9, -6, -15, -12), (9, -6, 15, -12), (-9, 6, -15, 12), (9, 6, 15, 12)):        # four legs, splayed
        for t in np.linspace(0, 1, 12):
            px, py = cx + lx + (ex - lx) * t, cy + ly + (ey - ly) * t; r = 2.6 - t
            body |= (xx - px) ** 2 + (yy - py) ** 2 <= r * r
    body |= ((xx - cx) / 3.0) ** 2 + ((yy - (cy - 12)) / 4.0) ** 2 <= 1.0                                    # the neck
    body &= (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
    fur = [tuple(c) for c in RAMPS['fur_cream']]; br = [tuple(c) for c in RAMPS['cloth_brown']]
    a[body, :3] = fur[2]; a[body, 3] = 255
    edge = body & ~(np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1))
    a[edge, :3] = fur[1]
    for (px, py, rx, ry) in ((cx - 4, cy - 2, 5, 3.5), (cx + 6, cy + 3, 4, 3)):
        m = body & ~edge & (((xx - px) / rx) ** 2 + ((yy - py) / ry) ** 2 <= 1.0); a[m, :3] = br[3]
    return Image.fromarray(a, 'RGBA')


LIGHT_KIND = {'in_counter_bakery': 'lamp', 'in_counter_apoth': 'lamp', 'in_counter_smith': 'lamp', 'in_counter_outfit': 'lamp', 'in_counter_exchange': 'lamp',
              'in_counter_guild': 'lamp', 'in_counter_arena': 'lamp', 'in_counter_tavern': 'candle', 'in_cauldron': 'glowshroom', 'in_table_map': 'candle', 'in_alchemy': 'candle', 'in_playtable': 'candle'}


# ==================================================================== packing into this task's band
def main():
    props = load_json('data/props.json'); atlas = Image.open(P('assets/world/props.png')).convert('RGBA')
    items = {}; lights = {}
    for k, v in F.items():
        info = {}; items[k] = v.turned(0).render(info=info)
        if k in LIGHT_KIND and 'glow' in info:
            gx, gy, n = info['glow']; lights[k] = {'light': LIGHT_KIND[k], 'lx': int(round(gx)), 'ly': int(round(gy - info['top']))}
    for k, fn in RUGS.items(): items[k] = fn()
    for k in F:                                                       # a new piece gets its entry here
        if k not in props: props[k] = {'x': 0, 'y': 0, 'w': 1, 'h': 1, 'solid': True, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': [FOOT[k][0], FOOT[k][1]], 'tw': FOOT[k][0], 'th': FOOT[k][1]}
    missing = [k for k in props if (k.startswith('in_') or k.startswith('rug_')) and k not in items]
    assert not missing, missing
    need = BAND[1]
    if atlas.height < need:
        big = Image.new('RGBA', (atlas.width, need), (0, 0, 0, 0)); big.paste(atlas, (0, 0)); atlas = big
    for k in items:                                                   # clear the old cells, and this band, before laying the new ones
        if k in props:
            m = props[k]
            if m['y'] < BAND[0]: atlas.paste(Image.new('RGBA', (m['w'], m['h'])), (m['x'], m['y']))
    atlas.paste(Image.new('RGBA', (atlas.width, BAND[1] - BAND[0])), (0, BAND[0]))
    names = sorted(items, key=lambda n: (-items[n].height, n)); x = 0; y = BAND[0]; rowh = 0
    for n in names:
        im = items[n]
        if x + im.width > atlas.width: x = 0; y += rowh + 1; rowh = 0
        assert y + im.height <= BAND[1], 'the furniture no longer fits in the band'
        atlas.alpha_composite(im, (x, y)); props[n].update({'x': x, 'y': y, 'w': im.width, 'h': im.height}); x += im.width + 1; rowh = max(rowh, im.height)
        for f in ('light', 'lx', 'ly'): props[n].pop(f, None)
        props[n].update(lights.get(n, {}))
    atlas.save(P('assets/world/props.png')); json.dump(props, open(P('data/props.json'), 'w'))
    for n in names: print(report_line(report(items[n], PAL, 'decal' if n.startswith('rug_') else ('small' if items[n].width * items[n].height <= 400 else 'sprite'), n)))
    look([(n, items[n]) for n in names], os.path.join(PREVIEW, 'cityin_props.png'), scale=4, cols=8, bg=PAL.col('bark', 3))
    print(len(names), 'pieces, band rows used', y + rowh - BAND[0])


if __name__ == '__main__':
    main()
