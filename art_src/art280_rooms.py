"""1.18.0: a room of its own for every shop in town. New furniture (in2_*, small solid models as in art92_cityin_props.py) in a band of props.png of its
own, and a floor for each room painted whole (assets/interior/house_floors.png, data/house_floors.json), laid by ShopRoom._house. Where everything
stands is World.HOUSE_PLAN and HOUSE_DRESS.
    python3 art280_rooms.py look      draws the furniture to /tmp/rooms/furn.png and the floors to /tmp/rooms/floors.png
    python3 art280_rooms.py           installs both"""
import sys, json, random, math
import numpy as np
from PIL import Image
import art92_cityin_props as PR
from art92_cityin_props import table, stool, mug, card, lamp, WD, OAK, PINE, IRON, BRASS, PAPER, GLASS, CARDC
from art92_cityin_vox import Vox, mid, shade, RAMPS, P, load_json
F, FOOT, LIGHT = {}, {}, {}
INK_ = ('ink', 1)
def furn(name, tw, th, h, light=None):
    def deco(fn):
        v = Vox(tw, th, h); fn(v); F[name] = v; FOOT[name] = (tw, th)
        if light: LIGHT[name] = light
        return fn
    return deco


# ------------------------------------------------------------------ Crumb & Kettle
@furn('in2_dough', 3, 1, 24)
def _(v):
    """The baker's table: a marble top white with flour, dough being rolled, a bowl, eggs in a dish, a sack of flour leaning at its end."""
    v.box(2, 4, 0, 40, 13, 9, OAK, seam=('x', 10)); v.box(1, 3, 9, 41, 15, 12, ('marble', 3)); v.box(5, 6, 11, 26, 13, 12, ('cloth_white', 4), flat=True)
    v.ell(12, 9.5, 12, 6, 3.4, 2.2, ('fur_cream', 3)); v.xcyl(17, 26, 9, 13.5, 1.5, ('wood_light', 3)); v.box(15, 8, 13, 17, 10, 14, ('wood', 3)); v.box(26, 8, 13, 28, 10, 14, ('wood', 3))
    v.cyl(34, 8, 3.8, 12, 16, ('cloth_teal', 3), taper=-.2); v.cyl(34, 8, 2.8, 15, 16, ('wheat', 4)); v.ell(43.5, 10, 5, 3.4, 3.4, 5.4, ('fur_cream', 3)); v.box(42, 9, 10, 45, 11, 12, ('cloth_red', 3))


@furn('in2_menu', 1, 1, 22)
def _(v):
    """A chalk board on two legs by the door: a bun, a cup and a line of sums, no words."""
    v.box(2, 9, 0, 4, 11, 20, OAK); v.box(12, 9, 0, 14, 11, 20, OAK); v.box(2, 8, 4, 14, 11, 21, OAK); v.box(3, 10, 5, 13, 12, 20, ('ui_slate', 2), flat=True)
    for x0, z0, x1, z1 in ((5, 14, 11, 16), (6, 16, 10, 17), (5, 8, 9, 11), (9, 9, 10, 10)): v.box(x0, 11, z0, x1, 12, z1, ('cloth_white', 4), flat=True)
    v.box(5, 11, 6, 11, 12, 7, ('cloth_yellow', 3), flat=True)


@furn('in2_wedding', 1, 1, 34)
def _(v):
    """A three-story cake under its own little stand: sugar roses, a gold ribbon round each layer."""
    v.cyl(8, 9, 4.4, 0, 2, ('wood', 2)); v.box(7, 8, 2, 9, 10, 9, BRASS); v.cyl(8, 9, 6.4, 9, 11, ('marble', 4))
    for r, z0, z1, c in ((5.6, 11, 17, ('cloth_white', 4)), (4.0, 17, 22, ('cloth_pink', 4)), (2.6, 22, 26, ('cloth_white', 4))): v.cyl(8, 9, r, z0, z1, c); v.cyl(8, 9, r + .3, z0, z0 + 1, ('gold', 4))
    for x, y, z in ((4, 13, 17), (11, 12, 17), (6, 12, 22), (8, 9, 27)): v.ell(x, y, z, 1.4, 1.4, 1.4, ('petal_red', 3))


@furn('in2_breadcart', 3, 1, 42)
def _(v):
    """A handcart of today's bread under a striped awning."""
    for x in (8, 40): v.ycyl(12, 14, x, 5, 4.8, ('wood', 2)); v.ycyl(13, 15, x, 5, 1.4, BRASS)
    v.box(2, 4, 6, 46, 13, 9, OAK); v.box(2, 12, 9, 46, 13, 13, ('wood', 4)); v.box(2, 4, 9, 46, 5, 20, OAK)
    for x in (2, 45): v.box(x, 4, 9, x + 1, 5, 34, ('wood', 2)); v.box(x, 12, 9, x + 1, 13, 32, ('wood', 2))
    for k, x in enumerate(range(5, 42, 6)):
        if k % 2: v.rod((x, 6, 11), (x + 1, 10, 21), 1.7, ('wheat', 4))
        else: v.ell(x + 2, 9, 12, 3.2, 2.6, 2.4, ('wheat', 3))
    for k in range(8): v.box(1 + k * 6, 2, 34, 7 + k * 6 - (2 if k == 7 else 0), 9, 36, ('cloth_teal', 3) if k % 2 else ('cloth_white', 4)); v.box(1 + k * 6, 9, 32, 7 + k * 6 - (2 if k == 7 else 0), 15, 34, ('cloth_teal', 3) if k % 2 else ('cloth_white', 4)); v.box(2 + k * 6, 14, 30, 6 + k * 6 - (1 if k == 7 else 0), 15, 32, ('cloth_teal', 3) if k % 2 else ('cloth_white', 4))


# ------------------------------------------------------------------ The Green Bottle
@furn('in2_herbbed', 3, 2, 22)
def _(v):
    """A raised bed of herbs under the glass: four rows, each another plant, little labels at their ends."""
    v.box(1, 3, 0, 47, 30, 7, ('wood', 2), seam=('x', 12)); v.box(1, 3, 7, 47, 30, 8, ('wood', 4)); v.box(3, 5, 6, 45, 28, 8, ('soil', 2))
    r = random.Random(8)
    for row, (c, f, h) in enumerate(((('leaf_dark', 4), ('petal_violet', 3), 6), (('leaf', 3), None, 4), (('leaf_teal', 3), ('petal_white', 3), 5), (('reed', 3), ('petal_yellow', 3), 4))):
        y = 8 + row * 6
        for x in range(6, 42, 5): v.ell(x + r.random(), y, 8 + h * .5, 2.5, 2.0, h * .62, c); v.box(x, y, 8 + h, x + 1, y + 1, 9 + h, f) if f and (x // 5 + row) % 2 == 0 else None
        v.box(43, y, 8, 45, y + 1, 12, ('wood_light', 3))


@furn('in2_pitcher', 2, 2, 46)
def _(v):
    """A pitcher plant as tall as you are, in a great glazed pot."""
    v.cyl(16, 18, 10, 0, 11, ('cloth_purple', 3), taper=-.2); v.cyl(16, 18, 10.6, 10, 13, ('cloth_purple', 4)); v.cyl(16, 18, 9, 12, 13, ('soil', 1))
    for a, b, r in (((16, 18, 12), (9, 17, 24), 1.3), ((16, 18, 12), (24, 18, 22), 1.3), ((16, 18, 12), (16, 16, 30), 1.5)): v.rod(a, b, r, ('leaf_dark', 3))
    for x, y, z, s in ((8, 18, 24, 1.0), (25, 19, 21, .9), (16, 17, 32, 1.25)):
        v.ell(x, y, z, 4.2 * s, 3.8 * s, 6.4 * s, ('leaf', 3)); v.ell(x, y + 1.6, z + 3.4 * s, 3.6 * s, 3 * s, 2.4 * s, ('petal_red', 2)); v.ell(x, y + 2.4, z + 3.4 * s, 2.4 * s, 2.6 * s, 1.4 * s, ('petal_red', 0)); v.ell(x, y - 1, z + 7.4 * s, 4 * s, 3 * s, 1.5 * s, ('leaf', 4))
    for x, y, z in ((6, 22, 14), (26, 23, 14), (16, 25, 14)): v.ell(x, y, z, 5, 2.6, 1.8, ('leaf', 4))


@furn('in2_still', 2, 1, 42, 'candle')
def _(v):
    """A copper still: a fat boiler over a flame, its long neck, a coil in a tub, a drop at a time into a flask."""
    v.box(3, 4, 0, 17, 14, 4, ('stone', 3)); v.box(7, 12, 1, 13, 15, 4, ('fire', 4), glow=True); v.ell(10, 9, 13, 7.4, 6, 9, ('copper', 3)); v.cyl(10, 9, 7.6, 11, 12, ('copper', 4)); v.cyl(10, 9, 2.6, 20, 29, ('copper', 3)); v.ell(10, 9, 30, 3.6, 3.4, 3, ('copper', 4))
    v.rod((11, 9, 31), (22, 9, 34), 1.2, ('copper', 3)); v.rod((22, 9, 34), (24, 9, 18), 1.1, ('copper', 3)); v.cyl(24, 9, 5.4, 4, 18, OAK); v.cyl(24, 9, 5.7, 6, 7, IRON); v.cyl(24, 9, 5.7, 14, 15, IRON); v.cyl(24, 9, 4.6, 17, 18, ('water', 4)); v.box(18, 3, 0, 31, 14, 4, ('stone', 3))
    v.cyl(16.5, 14, 1.8, 0, 4, ('ice', 4)); v.cyl(16.5, 14, 1.3, 0, 3, ('magic_green', 3))


@furn('in2_glowlog', 1, 1, 24, 'glowshroom')
def _(v):
    """A glass bell over a log with mushrooms that give a light of their own."""
    v.cyl(8, 9, 6.4, 0, 3, ('wood', 2)); v.xcyl(4, 12, 9, 5, 2.2, ('bark', 3))
    for x, y, z, r in ((6, 10, 10, 2.4), (10, 9, 12, 2.6), (8, 12, 8, 1.7)): v.box(int(x), int(y), 5, int(x) + 1, int(y) + 1, int(z), ('fur_cream', 4)); v.ell(x + .5, y + .5, z, r, r * .9, r * .7, ('magic_teal', 3), glow=True)
    for x in (2, 13): v.box(x, 9, 3, x + 1, 10, 17, ('ice', 4), flat=True)
    v.cyl(8, 9, 1.6, 20, 22, BRASS); v.box(3, 9, 17, 5, 10, 19, ('ice', 4), flat=True); v.box(11, 9, 17, 13, 10, 19, ('ice', 4), flat=True); v.box(5, 9, 19, 11, 10, 20, ('ice', 4), flat=True)


# ------------------------------------------------------------------ Hammer & Tongs
@furn('in2_triphammer', 3, 2, 46)
def _(v):
    """A trip hammer: an oak beam on a frame, a great iron head over its block, a cog wheel to lift it."""
    for x in (28, 38):
        for y in (8, 20): v.box(x, y, 0, x + 4, y + 4, 30, ('wood', 2))
    v.box(26, 7, 28, 44, 25, 32, OAK); v.rod((35, 16, 34), (8, 16, 24), 3.0, ('wood', 3)); v.rod((35, 16, 34), (45, 16, 38), 2.8, ('wood', 3)); v.box(4, 11, 15, 13, 22, 28, ('iron', 3)); v.box(5, 12, 13, 12, 21, 15, ('steel', 4)); v.box(4, 11, 24, 13, 22, 25, ('iron', 4))
    v.box(2, 10, 0, 15, 24, 8, ('stone', 3)); v.box(4, 12, 8, 13, 22, 11, IRON); v.box(6, 14, 11, 11, 19, 13, ('ember', 3), glow=True)
    v.ycyl(24, 28, 35, 14, 9, ('wood', 3)); v.ycyl(26, 29, 35, 14, 2.4, IRON)
    for k in range(8): a = k * math.pi / 4; v.box(35 + math.cos(a) * 9.4 - 1.5, 24, 14 + math.sin(a) * 9.4 - 1.5, 35 + math.cos(a) * 9.4 + 1.5, 28, 14 + math.sin(a) * 9.4 + 1.5, ('wood', 4))


@furn('in2_bellows', 2, 1, 26)
def _(v):
    """The big bellows, its leather folded, its nozzle to the fire, a chain to pull."""
    v.box(2, 5, 0, 4, 13, 12, ('wood', 2)); v.box(26, 5, 0, 28, 13, 16, ('wood', 2))
    for k in range(4): v.box(6, 4 + (k % 2), 6 + k * 3, 26 - (k % 2), 14 - (k % 2), 9 + k * 3, ('leather', 3) if k % 2 == 0 else ('leather', 2))
    v.box(4, 4, 4, 28, 14, 6, OAK); v.box(4, 4, 18, 28, 14, 20, OAK); v.xcyl(0, 5, 9, 8, 1.7, IRON); v.box(14, 8, 20, 16, 10, 24, IRON); v.box(12, 8, 23, 18, 10, 25, ('wood', 4))


@furn('in2_swordstone', 1, 1, 36)
def _(v):
    """The best blade he ever made, stood in a block of stone. It is not for sale."""
    v.box(2, 4, 0, 14, 14, 7, ('stone', 3)); v.box(4, 6, 7, 12, 12, 11, ('stone', 4)); v.box(7, 8, 11, 9, 10, 27, ('steel', 4)); v.box(7, 9, 11, 8, 10, 27, ('steel', 3), flat=True); v.box(4, 8, 27, 12, 10, 29, ('gold', 4)); v.box(7, 8, 29, 9, 10, 33, ('leather', 2)); v.ell(8, 9, 34, 1.8, 1.6, 1.6, ('crystal_blue', 3))


@furn('in2_ingots', 2, 1, 20)
def _(v):
    """Bars of iron, copper and gold, stacked on a pallet."""
    v.box(1, 4, 0, 31, 14, 2, ('wood', 2)); r = [(('iron', 4), 3), (('copper', 3), 12), (('gold', 4), 21)]
    for c, x in r:
        for z in range(3 if c[0] != 'gold' else 2):
            for k in range(2 if z % 2 == 0 else 1): v.box(x + (k * 4 if z % 2 == 0 else 2), 5 + (z % 2), 2 + z * 3, x + 4 + (k * 4 if z % 2 == 0 else 2) - (0 if z % 2 == 0 else -1), 13 - (z % 2), 5 + z * 3, c)


# ------------------------------------------------------------------ Needle & Rivet
def booth(v, c):
    v.box(1, 3, 0, 31, 5, 44, ('wood', 2)); v.box(1, 3, 0, 3, 14, 44, OAK); v.box(29, 3, 0, 31, 14, 44, OAK); v.box(0, 2, 42, 32, 15, 45, ('wood', 4)); v.xcyl(3, 29, 13, 39.5, .8, BRASS)
    for k in range(9): x = 4 + k * 2.8; v.box(x, 12 + (k % 2), 3, x + 2.8, 14 + (k % 2), 39, c if k % 2 else shade(c, 1))
    v.box(4, 13, 3, 29, 15, 5, ('gold', 4)); v.box(4, 13, 20, 7, 16, 22, ('gold', 4))
@furn('in2_booth', 2, 1, 48)
def _(v): "A fitting booth with a rose curtain."; booth(v, ('cloth_pink', 3))
@furn('in2_booth_b', 2, 1, 48)
def _(v): "A fitting booth with a teal curtain."; booth(v, ('cloth_teal', 3))


@furn('in2_loom', 3, 1, 42)
def _(v):
    """A standing loom with a cloth half woven on it, blue on cream."""
    for x in (2, 43): v.box(x, 6, 0, x + 3, 12, 38, OAK)
    v.box(1, 6, 36, 47, 12, 40, OAK); v.xcyl(4, 44, 9, 5, 2.4, ('wood', 4)); v.box(1, 4, 0, 47, 14, 2, ('wood', 2))
    for x in range(7, 42, 2): v.box(x, 9, 20, x + 1, 10, 36, ('cloth_white', 4), flat=True)
    v.box(6, 8, 6, 42, 11, 20, ('cloth_blue', 3))
    for z in (8, 12, 16): v.box(6, 10, z, 42, 11, z + 1, ('cloth_yellow', 3), flat=True)
    for x in range(9, 40, 6): v.box(x, 10, 10, x + 2, 11, 12, ('cloth_white', 4), flat=True); v.box(x + 3, 10, 14, x + 5, 11, 16, ('cloth_white', 4), flat=True)
    v.box(4, 11, 20, 44, 13, 22, ('wood', 4)); v.box(20, 12, 22, 27, 14, 24, ('wood', 3))


@furn('in2_threemirror', 3, 1, 42)
def _(v):
    """Three gilt mirrors set at angles, to see yourself from behind."""
    v.box(1, 3, 0, 47, 14, 3, ('marble', 3)); 
    for x0, x1, y in ((3, 15, 7), (16, 32, 4), (33, 45, 7)): v.box(x0, y, 3, x1, y + 3, 36 if x0 != 16 else 40, ('gold', 3)); v.box(x0 + 2, y + 2, 6, x1 - 2, y + 4, 33 if x0 != 16 else 37, ('ice', 4), flat=True); v.box(x0 + 3, y + 3, 20, x0 + 5, y + 4, 30, ('cloth_white', 4), flat=True); v.box(x0 + 6, y + 3, 24, x0 + 7, y + 4, 32, ('cloth_white', 4), flat=True)
    v.ell(24, 6, 40, 4, 1.6, 2.4, ('gold', 4))


@furn('in2_shoes', 2, 1, 24)
def _(v):
    """A low rack of boots and slippers."""
    v.box(1, 4, 0, 31, 13, 2, ('wood', 2)); v.box(1, 4, 10, 31, 13, 12, OAK); v.box(1, 4, 0, 3, 13, 20, ('wood', 2)); v.box(29, 4, 0, 31, 13, 20, ('wood', 2))
    C_ = [('leather', 3), ('cloth_red', 3), ('cloth_black', 3), ('cloth_green', 3), ('leather', 2), ('cloth_blue', 3), ('cloth_white', 3)]
    for j, z in enumerate((2, 12)):
        for k, x in enumerate(range(5, 26, 7)): c = C_[(k + j * 3) % 7]; v.box(x, 6, z, x + 2, 9, z + 6, c); v.box(x, 6, z, x + 2, 12, z + 2, c); v.box(x + 3, 6, z, x + 5, 9, z + 6, c); v.box(x + 3, 6, z, x + 5, 12, z + 2, c)


# ------------------------------------------------------------------ the Collectors' Exchange
@furn('in2_vault', 3, 1, 52)
def _(v):
    """The strong room's door: a wheel of steel in a frame of brass rivets."""
    v.box(1, 2, 0, 47, 8, 48, ('iron', 3)); v.box(3, 7, 2, 45, 9, 46, ('steel', 3)); v.ycyl(8, 12, 24, 24, 17.5, ('steel', 4)); v.ycyl(11, 13, 24, 24, 14.5, ('steel', 3)); v.ycyl(12, 14, 24, 24, 5, BRASS)
    for k in range(4): a = k * math.pi / 4 + .39; v.rod((24 - math.cos(a) * 9, 14, 24 - math.sin(a) * 9), (24 + math.cos(a) * 9, 14, 24 + math.sin(a) * 9), .9, BRASS)
    for x, z in ((6, 5), (41, 5), (6, 42), (41, 42), (6, 24), (41, 24)): v.box(x, 8, z, x + 2, 10, z + 2, BRASS)
    for z in (14, 30): v.box(40, 9, z, 47, 13, z + 5, ('iron', 4))


@furn('in2_globe', 1, 1, 26)
def _(v):
    """A globe on a stand, its brass ring."""
    v.cyl(8, 9, 4, 0, 2, ('wood', 2)); v.box(7, 8, 2, 9, 10, 9, OAK); v.ell(8, 9, 15.5, 6.2, 5.4, 6.2, ('water', 4)); v.box(1, 9, 15, 15, 10, 16, BRASS)
    for x, z, w, h in ((4, 16, 4, 3), (8, 11, 4, 3), (9, 18, 3, 2)):
        for dx in range(w):
            for dz in range(h):
                ys = np.nonzero(v.m[x + dx, :, z + dz] >= 0)[0]
                if len(ys): v.m[x + dx, ys[-1], z + dz] = mid(('leaf', 3))
    v.box(7, 8, 21, 9, 10, 24, BRASS)


@furn('in2_album', 1, 1, 24)
def _(v):
    """A reading stand with a collector's album open on it."""
    v.cyl(8, 9, 4, 0, 2, WD); v.box(7, 8, 2, 9, 10, 12, WD)
    for k in range(5): v.box(1, 6 + k * 2, 14 - k, 15, 8 + k * 2, 16 - k, ('leather', 2)); v.box(2, 6 + k * 2, 15 - k, 14, 8 + k * 2, 17 - k, ('ui_paper', 4), flat=True)
    for x, k, c in ((3, 1, 0), (5, 1, 2), (9, 1, 1), (11, 1, 4), (3, 3, 3), (5, 3, 1), (9, 3, 0), (11, 3, 2)): v.box(x, 6 + k * 2, 16 - k, x + 2, 8 + k * 2, 17 - k + (0 if k else 0), CARDC[c], flat=True)


@furn('in2_island', 4, 2, 26, 'lamp')
def _(v):
    """A glass island in the middle of the floor: the best of the collection, lit from within."""
    v.box(2, 5, 0, 62, 28, 9, WD, seam=('x', 15)); v.box(1, 4, 9, 63, 29, 11, ('wood_dark', 3)); v.box(3, 6, 10, 61, 27, 11, ('cloth_blue', 2), flat=True)
    for k in range(7): card(v, 5 + k * 8, 9, 11, CARDC[k % 5]); card(v, 7 + k * 8, 19, 11, CARDC[(k + 2) % 5])
    for x in (1, 62): v.box(x, 4, 11, x + 1, 5, 20, BRASS); v.box(x, 28, 11, x + 1, 29, 20, BRASS)
    v.box(1, 4, 19, 63, 5, 20, BRASS); v.box(1, 28, 19, 63, 29, 20, BRASS); v.box(1, 4, 19, 2, 29, 20, BRASS); v.box(62, 4, 19, 63, 29, 20, BRASS); v.box(6, 28, 13, 14, 29, 15, ('ice', 4), flat=True); v.box(48, 28, 15, 56, 29, 17, ('ice', 4), flat=True); v.box(30, 16, 19, 34, 18, 21, ('light_warm', 2), glow=True)


@furn('in2_slabs', 2, 1, 40)
def _(v):
    """A stand of cards in sealed cases, one above another."""
    v.box(1, 3, 0, 31, 13, 3, WD); v.box(1, 5, 3, 31, 9, 37, WD)
    for j in range(3):
        v.box(1, 8, 3 + j * 11, 31, 12, 5 + j * 11, ('wood_dark', 3))
        for k in range(3): x = 3 + k * 9; v.box(x, 8, 5 + j * 11, x + 8, 10, 14 + j * 11, ('ice', 4), flat=True); v.box(x + 1, 9, 6 + j * 11, x + 7, 11, 13 + j * 11, CARDC[(k + j * 2) % 5], flat=True); v.box(x + 2, 10, 9 + j * 11, x + 6, 11, 12 + j * 11, ('ui_paper', 4), flat=True)


# ------------------------------------------------------------------ the Gilded Hand
@furn('in2_piano', 3, 1, 34, 'candle')
def _(v):
    """An old upright piano, two candles on it."""
    v.box(2, 3, 0, 46, 9, 26, ('wood_dark', 2)); v.box(1, 2, 26, 47, 11, 28, ('wood_dark', 3)); v.box(2, 9, 11, 46, 15, 14, ('wood_dark', 2)); v.box(4, 10, 14, 44, 15, 15, ('cloth_white', 4), flat=True)
    for x in range(6, 43, 3): v.box(x, 10, 14, x + 1, 13, 15, INK_, flat=True) if (x // 3) % 7 not in (2, 6) else None
    for x in (3, 43): v.box(x, 12, 0, x + 2, 15, 11, ('wood_dark', 3))
    v.box(8, 9, 17, 22, 10, 24, ('wood', 3)); v.box(26, 9, 17, 40, 10, 24, ('wood', 3)); v.box(18, 9, 15, 30, 11, 21, PAPER, flat=True); v.box(20, 10, 17, 28, 11, 18, INK_, flat=True); v.box(20, 10, 19, 26, 11, 20, INK_, flat=True)
    for x in (6, 41): v.cyl(x + .5, 7, 1.0, 28, 31, ('cloth_white', 4)); v.box(x, 7, 31, x + 1, 8, 33, ('fire', 5), glow=True)


@furn('in2_stairs', 3, 2, 76)
def _(v):
    """The stairs up to the bunk rooms, through a doorway in the wall, with a newel post and a rail."""
    v.box(1, 0, 40, 47, 2, 74, ('wood_dark', 3)); v.box(4, 0, 40, 44, 3, 71, ('ink', 1), flat=True)
    for k in range(9): v.box(4, 28 - k * 3, 0, 44, 31 - k * 3, 4 + k * 5, OAK); v.box(4, 28 - k * 3, 3 + k * 5, 44, 31 - k * 3, 4 + k * 5, ('wood', 4)); v.box(14, 28 - k * 3, 3 + k * 5, 34, 31 - k * 3, 4 + k * 5 + (0), ('cloth_red', 3))
    for x in (1, 44): v.box(x, 27, 0, x + 3, 31, 18, ('wood_dark', 3)); v.ell(x + 1.5, 29, 19.5, 2.2, 2.2, 2.2, BRASS); v.rod((x + 1.5, 28, 17), (x + 1.5, 6, 53), 1.0, ('wood_dark', 3))


@furn('in2_darts', 1, 1, 42)
def _(v):
    """A dartboard on a post."""
    v.box(6, 6, 0, 10, 9, 26, ('wood', 2)); v.box(1, 6, 20, 15, 10, 38, WD); v.ycyl(9, 11, 8, 29, 7.2, INK_)
    for r, c in ((6.4, ('cloth_white', 3)), (4.8, ('cloth_green', 3)), (3.2, ('cloth_white', 3)), (1.6, ('cloth_red', 3))): v.ycyl(10, 12, 8, 29, r, c)
    v.rod((5, 11, 31), (4, 15, 33), .5, BRASS); v.rod((9, 11, 28), (10, 15, 29), .5, ('cloth_blue', 3))


# ------------------------------------------------------------------ the Heroes' Guild
@furn('in2_longtable', 6, 2, 24, 'candle')
def _(v):
    """The guild's long table: a map with its markers, plates and mugs left from breakfast, a helmet, two candles."""
    table(v, 1, 4, 95, 29, 13, ('wood', 2), thick=3, leg=3); v.box(26, 8, 13, 66, 26, 14, ('ui_paper', 3), flat=True)
    for x0, y0, x1, y1, c in ((29, 10, 42, 17, ('leaf', 3)), (44, 11, 58, 22, ('sand', 3)), (30, 19, 42, 25, ('water', 4)), (58, 9, 64, 15, ('snow', 3))): v.box(x0, y0, 13, x1, y1, 14, c, flat=True)
    for x, y, c in ((36, 13, ('cloth_red', 2)), (50, 16, ('cloth_red', 2)), (60, 12, ('cloth_blue', 2))): v.box(x, y, 14, x + 2, y + 2, 18, c)
    for x, y in ((10, 12), (16, 22), (84, 11), (78, 22)): v.cyl(x, y, 3.2, 13, 14, ('silver', 4))
    mug(v, 20, 13, 13, ('clay', 4)); mug(v, 74, 14, 13, ('clay', 4)); mug(v, 87, 20, 13); v.ell(8, 21, 16, 3.4, 3, 3.2, ('steel', 4)); v.box(5, 23, 15, 11, 24, 16, INK_, flat=True)
    for x in (23, 69): v.cyl(x + .5, 9, 1.8, 13, 14, BRASS); v.cyl(x + .5, 9, 1.0, 14, 18, ('cloth_white', 4)); v.box(x, 9, 18, x + 1, 10, 20, ('fire', 5), glow=True)


@furn('in2_board', 3, 1, 44)
def _(v):
    """The contract board: bills pinned one over another, a wax seal on the ones that pay well."""
    for x in (4, 41): v.box(x, 7, 0, x + 3, 11, 40, ('wood', 2))
    v.box(1, 6, 10, 47, 11, 38, OAK); v.box(3, 10, 12, 45, 12, 36, ('bark_pale', 3), flat=True); v.box(0, 4, 38, 48, 13, 41, ('wood', 4))
    for x, z, w, h, c in ((5, 26, 9, 8, 0), (16, 24, 8, 10, 1), (27, 27, 8, 7, 0), (37, 24, 7, 10, 0), (6, 14, 8, 9, 0), (17, 13, 9, 8, 0), (29, 14, 7, 10, 1), (38, 13, 6, 8, 0)):
        v.box(x, 11, z, x + w, 13, z + h, ('ui_paper', 4), flat=True); [v.box(x + 1, 12, z + 2 + k * 2, x + w - 1 - k, 13, z + 3 + k * 2, ('ui_paper', 1), flat=True) for k in range(max(1, h // 3))]; v.box(x + w // 2, 12, z + h - 2, x + w // 2 + 2, 14, z + h, ('cloth_red', 2) if c else BRASS)


@furn('in2_target', 1, 1, 30)
def _(v):
    """A straw target on a tripod, two arrows in it."""
    v.rod((3, 12, 0), (7, 8, 24), .9, ('wood', 3)); v.rod((13, 12, 0), (9, 8, 24), .9, ('wood', 3)); v.rod((8, 4, 0), (8, 7, 24), .9, ('wood', 2))
    v.ycyl(8, 11, 8, 17, 7.4, ('straw', 3))
    for r, c in ((6.4, ('cloth_white', 4)), (4.8, ('cloth_blue', 3)), (3.0, ('cloth_red', 3)), (1.4, ('cloth_yellow', 4))): v.ycyl(10, 12, 8, 17, r, c)
    v.rod((9, 11, 18), (12, 15, 21), .5, ('wood', 4)); v.box(12, 14, 20, 14, 16, 23, ('cloth_red', 3)); v.rod((6, 11, 15), (5, 15, 17), .5, ('wood', 4))


@furn('in2_skull', 3, 1, 36)
def _(v):
    """The skull of the dragon the guild was founded over, on a stone plinth."""
    BO, B2 = ('bark_pale', 5), ('bark_pale', 3); v.box(3, 3, 0, 45, 14, 7, ('stone_warm', 3)); v.box(1, 2, 7, 47, 15, 9, ('stone_warm', 4)); v.box(18, 13, 2, 30, 15, 6, BRASS)
    v.ell(24, 8, 19, 9, 5.4, 7.6, BO); v.box(18, 7, 9, 30, 14, 15, BO); v.ell(24, 11, 15, 6, 4, 4.4, BO)
    for sg in (-1, 1):
        v.ell(24 + sg * 4.6, 12.4, 20, 2.6, 2.4, 2.2, INK_); v.box(24 + sg * 2 - .5, 13, 13, 24 + sg * 2 + 1, 16, 15, INK_, flat=True); v.rod((24 + sg * 8, 7, 23), (24 + sg * 17, 6, 27), 2.0, B2); v.rod((24 + sg * 17, 6, 27), (24 + sg * 20, 6, 34), 1.5, BO); v.rod((24 + sg * 7, 8, 16), (24 + sg * 13, 8, 14), 1.4, B2)
    for x in range(19, 30, 3): v.box(x, 13, 9, x + 1, 15, 11, ('salt', 4), flat=True)


# ------------------------------------------------------------------ Vellum & Vane
@furn('in2_wheel', 3, 1, 50)
def _(v):
    """The prize wheel. It has never been seen to stop on the crown."""
    v.box(6, 5, 0, 10, 12, 26, ('wood_dark', 3)); v.box(38, 5, 0, 42, 12, 26, ('wood_dark', 3)); v.box(3, 3, 0, 45, 14, 3, ('wood_dark', 2)); v.ycyl(8, 11, 24, 27, 20, ('gold', 3))
    C_ = [('cloth_purple', 3), ('cloth_red', 3), ('cloth_navy', 3), ('cloth_yellow', 3), ('cloth_purple', 3), ('cloth_teal', 3), ('cloth_navy', 3), ('cloth_red', 3)]
    X, Y, Z = v._grid(); d = np.sqrt((X - 24) ** 2 + (Z - 27) ** 2); a = np.mod(np.arctan2(Z - 27, X - 24) / (2 * math.pi) + 1 / 16, 1)
    for k, c in enumerate(C_): v._set((d < 17.4) & (Y >= 10) & (Y < 12) & (a >= k / 8) & (a < (k + 1) / 8), c, flat=True)
    v._set((d < 17.4) & (Y >= 11) & (Y < 12) & (np.abs(np.mod(a * 8 + .5, 1) - .5) < .06), ('gold', 4), flat=True); v.ycyl(11, 14, 24, 27, 3.4, ('gold', 4))
    for k in range(8): b = (k + .5) * math.pi / 4 - math.pi / 8 * 1; v.box(24 + math.cos(b) * 18.6 - 1, 10, 27 + math.sin(b) * 18.6 - 1, 24 + math.cos(b) * 18.6 + 1, 12, 27 + math.sin(b) * 18.6 + 1, ('light_warm', 2), glow=True)
    v.box(22, 11, 45, 26, 14, 49, ('cloth_red', 3)); v.box(23, 11, 43, 25, 14, 45, ('cloth_red', 3))


@furn('in2_standee', 1, 1, 42)
def _(v):
    """A card as tall as a man on a stand, a crown on its face."""
    v.box(2, 6, 0, 14, 12, 3, ('wood_dark', 2)); v.box(1, 7, 3, 15, 10, 38, ('gold', 3)); v.box(2, 9, 4, 14, 11, 37, ('cloth_purple', 2), flat=True); v.box(3, 10, 16, 13, 11, 34, ('cloth_navy', 3), flat=True)
    v.box(4, 10, 20, 12, 12, 24, ('gold', 4), flat=True); [v.box(x, 10, 24, x + 2, 12, 28, ('gold', 4), flat=True) for x in (4, 7, 10)]; v.box(4, 10, 7, 12, 11, 9, ('ui_paper', 3), flat=True); v.box(4, 10, 11, 10, 11, 12, ('ui_paper', 3), flat=True)


@furn('in2_dueltable', 4, 2, 32, 'candle')
def _(v):
    """1.24.0: the back table of the Gilded Hand, where whoever has the next travel tool plays for it: longer than the others, a red cloth with a gold
    fringe hanging down its front, a green playmat, a deck at each end, two brass candlesticks and, at the back between them, a purple cushion. What lies on
    the cushion (the tool) is put there by World._duel_table."""
    table(v, 8, 5, 56, 27, 11)
    v.box(8, 26, 5, 56, 28, 11, ('cloth_red', 2)); v.box(8, 27, 4, 56, 28, 5, ('gold', 3))
    for x in range(9, 56, 3): v.box(x, 27, 3, x + 1, 28, 4, ('gold', 3))
    v.box(8, 5, 11, 56, 27, 12, ('cloth_red', 3), flat=True); v.box(8, 26, 11, 56, 27, 12, ('gold', 3), flat=True); v.box(8, 5, 11, 56, 6, 12, ('gold', 2), flat=True)
    v.box(13, 12, 12, 51, 25, 13, ('cloth_green', 2), flat=True); v.box(13, 12, 12, 51, 13, 13, ('gold', 3), flat=True); v.box(13, 24, 12, 51, 25, 13, ('gold', 3), flat=True); v.box(31, 13, 12, 33, 24, 13, ('cloth_green', 1), flat=True)
    v.box(14, 14, 13, 18, 19, 16, ('cloth_blue', 3)); v.box(46, 18, 13, 50, 23, 16, ('cloth_purple', 3))
    for i, (x, y) in enumerate(((20, 14), (25, 14), (35, 14), (40, 14), (20, 19), (25, 19), (35, 19), (40, 19))): card(v, x, y, 13, CARDC[(i * 2 + 1) % len(CARDC)])
    v.box(25, 6, 12, 39, 11, 14, ('cloth_purple', 2)); v.box(26, 7, 14, 38, 11, 15, ('cloth_purple', 3))
    for x in (25, 38): v.box(x, 10, 12, x + 1, 11, 14, ('gold', 4), flat=True)
    for x in (18, 46):
        v.cyl(x, 8, 2.2, 12, 13, BRASS); v.box(x - 1, 7, 13, x + 1, 9, 18, BRASS); v.cyl(x, 8, 1.8, 18, 19, BRASS); v.box(x - 1, 7, 19, x + 1, 9, 23, ('fur_cream', 4)); v.box(x - 1, 7, 23, x + 1, 9, 26, ('light_warm', 2), glow=True)
    stool(v, 3, 17, 10, seat=('cloth_red', 3)); stool(v, 61, 17, 10, seat=('cloth_purple', 3))


@furn('in2_showtable', 4, 2, 24)
def _(v):
    """The show table: black lacquer and gold, green felt, a match laid out for whoever stops to watch, a chair at each end."""
    v.box(12, 8, 0, 52, 26, 3, ('cloth_black', 2)); v.box(20, 12, 3, 44, 22, 9, ('cloth_black', 3)); v.box(7, 5, 9, 57, 29, 12, ('cloth_black', 3)); v.box(7, 28, 9, 57, 29, 12, ('gold', 3)); v.box(9, 7, 11, 55, 27, 12, ('cloth_green', 3), flat=True)
    for k in range(4): card(v, 13 + k * 10, 9, 12, CARDC[k]); card(v, 13 + k * 10, 19, 12, CARDC[(k + 2) % 5])
    for x in (0, 58): v.box(x, 13, 0, x + 6, 21, 7, ('cloth_black', 3)); v.box(x, 13, 7, x + 6, 21, 9, ('cloth_red', 3)); v.box(x if x == 0 else x + 4, 13, 9, x + 2 if x == 0 else x + 6, 21, 20, ('cloth_black', 3))


@furn('in2_drape', 2, 1, 52)
def _(v):
    """A violet drape gathered back with a gold cord."""
    v.box(0, 5, 48, 32, 9, 51, ('gold', 3))
    for k in range(11):
        x = 1 + k * 2.8
        for z in range(2, 48): w = 1 if z > 22 else 1; sh = (0 if z > 26 else (26 - z) * .10) if z > 10 else 1.6; xx = x + (16 - x) * (.10 * sh); v.box(xx, 5 + (k % 2), z, xx + 2.8, 8 + (k % 2), z + 1, ('cloth_purple', 3) if k % 2 else ('cloth_purple', 2))
    v.box(4, 7, 21, 28, 10, 24, ('gold', 4)); v.box(1, 5, 0, 31, 9, 2, ('gold', 3))


# ==================================================================== the floors
T = 16
def ramp(n): return [tuple(c) for c in RAMPS[n]]
def C3(n, i): r = ramp(n); return r[max(0, min(len(r) - 1, i))]
class Floor:
    """One room's floor, painted whole."""
    def __init__(s, w, h, seed=1): s.w, s.h = w * T, h * T; s.a = np.zeros((s.h, s.w, 3), np.uint8); s.y, s.x = np.mgrid[0:s.h, 0:s.w]; s.r = np.random.RandomState(seed)
    def put(s, m, c): s.a[m] = c
    def box(s, x0, y0, x1, y1): return (s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1)
    def ell(s, cx, cy, rx, ry): return ((s.x + .5 - cx) / rx) ** 2 + ((s.y + .5 - cy) / ry) ** 2 <= 1
    def checker(s, m, n, a, b, line=None, tone=.12):
        k = (s.x // n + s.y // n) % 2 == 0; s.put(m & k, a[0]); s.put(m & ~k, b[0])
        for gy in range(s.h // n + 1):                                # a tile here and there of the next tone, whole
            for gx in range(s.w // n + 1):
                if s.r.rand() < tone: q = s.box(gx * n, gy * n, gx * n + n, gy * n + n) & m; s.put(q & k, a[1]); s.put(q & ~k, b[1])
        if line: s.put(m & ((s.x % n == n - 1) | (s.y % n == n - 1)), line)
    def planks(s, m, tones, line, hgt=8, lmin=34, lmax=70, nails=None):
        for j in range(0, s.h, hgt):
            x = -s.r.randint(0, lmax)
            while x < s.w:
                L = s.r.randint(lmin, lmax); c = tones[s.r.randint(len(tones))]; q = s.box(x, j, x + L, j + hgt) & m; s.put(q, c[1]); s.put(q & (s.y == j), c[2]); s.put(q & (s.y == j + hgt - 1), line); s.put(q & (s.x == x + L - 1), line)
                g = j + 2 + s.r.randint(max(1, hgt - 4)); a = x + s.r.randint(3, 12); s.put(s.box(a, g, a + s.r.randint(8, 20), g + 1) & q, c[0])
                if nails: s.put((s.box(x + 1, j + 2, x + 2, j + 3) | s.box(x + L - 3, j + 2, x + L - 2, j + 3)) & m, nails)
                x += L
    def herring(s, m, tones, line, w=6, l=24):
        """Parquet laid as a herringbone."""
        u, v = s.x, s.y; k = (u // w + v // w); n = l // w; q = np.mod(u // w - v // w, 2 * n); hz = q < n
        idx = np.where(hz, v // w * 7 + (u // w - v // w) // (2 * n) * 13, u // w * 5 + (u // w - v // w) // (2 * n) * 11 + 3); t = np.mod(idx * 2654435761 % 97, len(tones))
        for i, c in enumerate(tones): s.put(m & (t == i), c)
        e = np.where(hz, s.y % w == w - 1, s.x % w == w - 1) | np.where(hz, (q == n - 1) & (s.x % w == w - 1), (q == 2 * n - 1) & False) | (~hz & (q == n) & False); s.put(m & e, line)
    def flags(s, m, tones, line, n=24, moss=None):
        """Flagstones of several sizes on a grid of eight."""
        G_ = 8; gw, gh = s.w // G_ + 1, s.h // G_ + 1; own = -np.ones((gh, gw), int); k = 0
        for gy in range(gh):
            for gx in range(gw):
                if own[gy, gx] >= 0: continue
                a, b = [(3, 2), (2, 2), (4, 2), (2, 3), (3, 3), (4, 3)][s.r.randint(6)]
                while a > 1 and (gx + a > gw or (own[gy, gx:gx + a] >= 0).any()): a -= 1
                b = min(b, gh - gy); own[gy:gy + b, gx:gx + a] = k; k += 1
        o = own[np.minimum(s.y // G_, gh - 1), np.minimum(s.x // G_, gw - 1)]; t = s.r.randint(len(tones), size=k)
        for i, c in enumerate(tones): s.put(m & (t[o] == i), c[0])
        up = np.zeros_like(m); up[1:] = o[1:] != o[:-1]; lf = np.zeros_like(m); lf[:, 1:] = o[:, 1:] != o[:, :-1]; dn = np.roll(up, 1, 0); dn[0] = False
        for i, c in enumerate(tones): s.put(m & dn & (t[o] == i), c[1])
        s.put(m & (up | lf), line)
        if moss:
            for _ in range(int(s.w * s.h / 5200)): cx, cy = s.r.randint(s.w), s.r.randint(s.h); s.put(m & (up | lf | dn) & s.ell(cx, cy, 13, 9), moss[0]); s.put(m & up & s.ell(cx, cy, 8, 6), moss[1])
    def blotch(s, m, cx, cy, rx, ry, c, share=1.0, seed=3):
        """A soft-edged patch: whole in the middle, broken into clumps at its edge."""
        r = np.random.RandomState(seed); g = r.rand(s.h // 4 + 2, s.w // 4 + 2); n = g[s.y // 4, s.x // 4] * .5 + r.rand(s.h // 2 + 2, s.w // 2 + 2)[s.y // 2, s.x // 2] * .2
        d = ((s.x - cx) / rx) ** 2 + ((s.y - cy) / ry) ** 2; s.put(m & (d + n * .9 < share), c)
    def rug(s, x0, y0, x1, y1, field, rim, thread, fig=None, fringe=None):
        x0, y0, x1, y1 = [int(q) for q in (x0, y0, x1, y1)]; m = s.box(x0, y0, x1, y1); s.put(s.box(x0 + 1, y1, x1 + 1, y1 + 2) & True, tuple(int(v * .72) for v in s.a[min(s.h - 1, y1), min(s.w - 1, x0 + 2)]))
        s.put(m, rim); s.put(s.box(x0 + 2, y0 + 2, x1 - 2, y1 - 2), thread); s.put(s.box(x0 + 3, y0 + 3, x1 - 3, y1 - 3), rim); s.put(s.box(x0 + 6, y0 + 6, x1 - 6, y1 - 6), thread); s.put(s.box(x0 + 7, y0 + 7, x1 - 7, y1 - 7), field)
        if fig:
            for cy in range(y0 + 15, y1 - 8, 14):
                for cx in range(x0 + 15 + (7 if ((cy - y0 - 15) // 14) % 2 else 0), x1 - 8, 14): s.put(np.abs(s.x - cx) + np.abs(s.y - cy) <= 3, fig[0]); s.put(np.abs(s.x - cx) + np.abs(s.y - cy) <= 1, fig[1])
        if fringe:
            for y in range(y0, y1, 2): s.put(s.box(x0 - 2, y, x0, y + 1) | s.box(x1, y, x1 + 2, y + 1), fringe)
    def oval(s, cx, cy, rx, ry, cols, fringe=None):
        if fringe: th = np.arctan2((s.y - cy) / ry, (s.x - cx) / rx); s.put(s.ell(cx, cy, rx + 2.5, ry + 2.5) & (np.mod(th * 34, 1) < .5), fringe)
        s.put(s.ell(cx + 1, cy + 2, rx, ry) & ~s.ell(cx, cy, rx, ry), tuple(int(v * .7) for v in s.a[int(cy), 2])); st = [1, .93, .84, .78, .5, .44, .2]
        for k, c in zip(st, cols): s.put(s.ell(cx, cy, rx * k, ry * k), c)
    def mat(s, dx, field, rim, fig=None):
        """The mat inside the door, two tiles wide, running out under it."""
        x0, x1 = dx * T - T, dx * T + T; y0 = s.h - 26; s.put(s.box(x0, y0, x1, s.h), rim); s.put(s.box(x0 + 2, y0 + 2, x1 - 2, s.h), field)
        if fig: 
            for k in range(0, 32, 8): s.put(s.box(x0 + 2 + k, y0 + 2, min(x1 - 2, x0 + 6 + k), s.h), fig)
    def star(s, cx, cy, r, a, b, line, n=8):
        th = np.arctan2(s.y + .5 - cy, s.x + .5 - cx); d = np.hypot(s.x + .5 - cx, s.y + .5 - cy)
        for k in range(n):
            q = k * 2 * math.pi / n; R = r if k % 2 == 0 else r * .62; da = np.mod(th - q + math.pi, 2 * math.pi) - math.pi; w = r * .17; px = d * np.cos(da); py = d * np.sin(da); m = (px > 0) & (np.abs(py) < w * (1 - px / R)) & (px < R); s.put(m & (py < 0), a); s.put(m & (py >= 0), b); s.put((px > 0) & (px < R) & (np.abs(np.abs(py) - w * (1 - px / R)) < .8), line)
    def shade_edges(s, cuts=()):
        """The shade at the foot of the back wall and along the left one, where the light does not reach."""
        a = s.a.astype(np.float32); solid = np.zeros((s.h, s.w), bool)
        for x, y, w, h in cuts: solid |= s.box(x * T, y * T, (x + w) * T, (y + h) * T)
        up = solid.copy(); up[0] = True; d = np.full((s.h, s.w), 99); run = np.full(s.w, 99)
        for y in range(s.h): run = np.where(up[y], 0, run + 1); d[y] = run
        a *= np.where(d < 3, .62, np.where(d < 7, .80, np.where(d < 10, .92, 1)))[..., None]; lf = np.full((s.h, s.w), 99); run = np.zeros(s.h, int)
        for x in range(s.w): run = np.where(solid[:, x] | (x == 0), 0, run + 1); lf[:, x] = run
        a *= np.where(lf < 2, .72, np.where(lf < 4, .88, 1))[..., None]; s.a = np.clip(a, 0, 255).astype(np.uint8); return s
def tri(n, i): return (C3(n, i - 1), C3(n, i), C3(n, i + 1))
CUTS = load_json('data/house_plans.json')
SIZE = {k: tuple(v['size']) for k, v in CUTS.items()}
def floor_bakery():
    f = Floor(*SIZE['bakery'], 3); al = f.box(0, 0, f.w, f.h); f.checker(al, 16, (C3('fur_cream', 2), C3('fur_cream', 1)), (C3('leaf_teal', 3), C3('leaf_teal', 2)), C3('stone_warm', 3), .14); f.a = (f.a * .55 + np.array(C3('stone_warm', 4)) * .45).astype(np.uint8)
    k = f.box(8.5 * T, 0, f.w, 5 * T); f.flags(k, [(C3('clay', 2), C3('clay', 3)), (C3('clay', 3), C3('clay', 4)), (C3('clay', 2), C3('clay', 3))], C3('clay', 1)); f.put(f.box(8.5 * T - 3, 0, 8.5 * T, 5 * T + 3) | f.box(8.5 * T - 3, 5 * T, f.w, 5 * T + 3), C3('brass', 3)); f.put(f.box(8.5 * T - 3, 0, 8.5 * T - 2, 5 * T + 3) | f.box(8.5 * T - 3, 5 * T + 2, f.w, 5 * T + 3), C3('brass', 1))
    for i, (x, y, a, b) in enumerate(((13.2, 2.3, 20, 9), (15.0, 3.2, 12, 5), (19.0, 1.4, 14, 7), (10.2, 3.4, 9, 4))): f.blotch(k, x * T, y * T, a, b, C3('fur_cream', 3), 1.0, i + 3)
    f.oval(4.4 * T, 5.2 * T, 34, 22, [C3('cloth_teal', 1), C3('cloth_yellow', 3), C3('cloth_teal', 2), C3('cloth_yellow', 3), C3('cloth_teal', 3), C3('cloth_teal', 2)], C3('cloth_yellow', 3)); f.mat(CUTS['bakery']['door'], C3('cloth_white', 3), C3('cloth_teal', 1), C3('cloth_teal', 2)); return f
def floor_apoth():
    f = Floor(*SIZE['apoth'], 5); al = f.box(0, 0, f.w, f.h); f.flags(al, [(C3('moss_fungal', 5), C3('moss_fungal', 6)), (C3('moss_fungal', 4), C3('moss_fungal', 5)), (C3('stone', 3), C3('stone', 4)), (C3('moss_fungal', 5), C3('moss_fungal', 6))], C3('moss_fungal', 2), moss=(C3('leaf', 1), C3('leaf', 2)))
    cx, cy = CUTS['apoth']['ring']; cx *= T; cy *= T
    for r, c in ((52, 'ink:1'), (51, 'gold:3'), (49, 'cloth_green:1'), (43, 'gold:2'), (42, 'cloth_purple:2'), (30, 'gold:3'), (29, 'stone:2'), (27, 'stone:3')): n, i = c.split(':'); f.put(f.ell(cx, cy, r, r * .74), C3(n, int(i)))
    th = np.arctan2((f.y - cy) / .74, f.x - cx); d = np.hypot(f.x - cx, (f.y - cy) / .74)
    f.put((d > 43.5) & (d < 48.5) & (np.mod(th / (2 * math.pi) * 36, 1) < .5), C3('leaf_teal', 3)); f.put((d > 31) & (d < 41) & (np.abs(np.mod(th / (2 * math.pi) * 12, 1) - .5) * 12 < (41 - d) * .5 - .2), C3('petal_violet', 3)); f.put((d > 27) & (d < 29.4) & (np.mod(th / (2 * math.pi) * 20, 1) < .12), C3('stone', 1)); f.blotch(al, cx, cy, 17, 11, C3('ember', 0), 1.0, 4)
    f.mat(CUTS['apoth']['door'], C3('cloth_green', 2), C3('cloth_green', 0), C3('cloth_green', 3)); return f
def floor_smith():
    f = Floor(*SIZE['smith'], 7); x1 = 10.5 * T; L = f.box(0, 0, x1, f.h); R_ = ~L; f.put(L, C3('bark', 3)); 
    for i in range(26): f.blotch(L, f.r.randint(0, int(x1)), f.r.randint(0, f.h), 8 + f.r.randint(16), 5 + f.r.randint(8), C3('bark', 2 + 2 * (i % 2)) if i % 5 else C3('stone_warm', 2), 1.0, i + 1)
    for i, (x, y, a, b) in enumerate(((4.3, .4, 44, 20), (4.4, 1.6, 26, 12))): f.blotch(L, x * T, y * T, a, b, C3('coal', 1 + i), 1.0, 40 + i)
    cx, cy = 5.0 * T, 5.4 * T
    for k in range(22):                                               # a ring of stones round the anvil
        a = k * 2 * math.pi / 22; q = f.ell(cx + math.cos(a) * 46, cy + math.sin(a) * 32, 6.4, 4.8); f.put(q, C3('stone', 1)); f.put(f.ell(cx + math.cos(a) * 46 - .4, cy + math.sin(a) * 32 - .8, 5.2, 3.6), C3('stone', 3 + (k % 3 == 0)))
    for _ in range(26): x, y = f.r.randint(20, int(x1) - 20), f.r.randint(8, f.h - 8); f.put(f.box(x, y, x + 2, y + 1) & L, C3('ember', 2 + f.r.randint(2)))
    f.planks(R_, [tri('wood', 2), tri('wood', 3), tri('wood_dark', 3)], C3('wood_dark', 0), 8, 30, 64, C3('iron', 2)); f.put(f.box(x1, 0, x1 + 7, f.h), C3('stone', 3)); f.put(f.box(x1, 0, x1 + 1, f.h) | f.box(x1 + 6, 0, x1 + 7, f.h), C3('stone', 1)); f.put(f.box(x1 + 1, 0, x1 + 7, f.h) & (f.y % 15 == 0), C3('stone', 1)); f.put(f.box(x1 + 1, 0, x1 + 6, f.h) & (f.y % 15 == 1), C3('stone', 4))
    f.mat(CUTS['smith']['door'], C3('iron', 2), C3('iron', 1)); dx = CUTS['smith']['door'] * T; [f.put(f.box(dx - 13 + k * 4, f.h - 23, dx - 11 + k * 4, f.h), C3('iron', 4)) for k in range(7)]; return f
def floor_outfit():
    f = Floor(*SIZE['outfit'], 9); al = f.box(0, 0, f.w, f.h); f.herring(al, [C3('wood_light', 2), C3('wood_light', 3), C3('wood', 4), C3('wood_light', 2)], C3('wood', 2)); b = ~f.box(9, 9, f.w - 9, f.h - 9); f.put(b, C3('wood_dark', 2)); f.put(~f.box(7, 7, f.w - 7, f.h - 7) & f.box(5, 5, f.w - 5, f.h - 5), C3('cloth_pink', 2)); f.put(~f.box(9, 9, f.w - 9, f.h - 9) & f.box(8, 8, f.w - 8, f.h - 8), C3('wood_dark', 0))
    cx, cy = CUTS['outfit']['ring']; cx *= T; cy *= T
    for r, k, c in ((40, 0, 'ink:1'), (39, 0, 'wood:3'), (39, -3, 'wood:4'), (34, -3, 'cloth_white:2'), (33, -3, 'cloth_pink:3'), (22, -3, 'cloth_white:3'), (21, -3, 'cloth_pink:2')): n, i = c.split(':'); f.put(f.ell(cx, cy + k, r, r * .52), C3(n, int(i)))
    f.oval(5.6 * T, 7.3 * T, 44, 24, [C3('cloth_purple', 1), C3('cloth_yellow', 3), C3('cloth_pink', 3), C3('cloth_purple', 2), C3('cloth_pink', 3), C3('cloth_white', 3), C3('cloth_pink', 2)], C3('cloth_yellow', 3)); f.mat(CUTS['outfit']['door'], C3('cloth_pink', 2), C3('cloth_purple', 1), C3('cloth_pink', 3)); return f
def floor_exchange():
    f = Floor(*SIZE['exchange'], 11); al = f.box(0, 0, f.w, f.h); f.herring(al, [C3('wood_dark', 3), C3('wood_dark', 2), C3('wood', 2), C3('wood_dark', 3)], C3('wood_dark', 1), 6, 30); f.rug(2.2 * T, 2.6 * T, f.w - 2.2 * T, f.h - 1.4 * T, C3('cloth_navy', 2), C3('cloth_blue', 1), C3('gold', 3), (C3('cloth_blue', 2), C3('gold', 2)), C3('gold', 4)); f.a = f.a
    f.mat(CUTS['exchange']['door'], C3('cloth_blue', 2), C3('gold', 2)); return f
def floor_tavern():
    f = Floor(*SIZE['tavern'], 13); al = f.box(0, 0, f.w, f.h); f.planks(al, [tri('wood', 2), tri('wood', 3), tri('wood_dark', 3), tri('wood', 2)], C3('wood_dark', 0), 11, 46, 96, C3('wood_dark', 1))
    x0, y0, x1, y1 = [q * T for q in CUTS['tavern']['stage']]; st = f.box(x0, y0, x1, y1)                       # the stage: boards laid the other way, a lit edge, a riser with footlights
    for x in range(int(x0), int(x1), 7): q = f.box(x, y0, x + 7, y1); f.put(q, C3('wood_light', 1 + (x // 7) % 2)); f.put(f.box(x + 6, y0, x + 7, y1), C3('wood', 1))
    f.put(f.box(x0, y1 - 3, x1, y1), C3('wood_light', 4)); f.put(f.box(x0, y1, x1, y1 + 9), C3('cloth_red', 1)); f.put(f.box(x0, y1, x1, y1 + 1) | f.box(x0, y1 + 8, x1, y1 + 9), C3('ink', 1)); f.put(f.box(x0, y1 + 9, x1, y1 + 12), C3('wood_dark', 0))
    for x in range(int(x0) + 8, int(x1) - 4, 12): f.put(f.ell(x, y1 + 4.5, 2.6, 2.6), C3('gold', 2)); f.put(f.ell(x, y1 + 4, 1.6, 1.6), C3('light_warm', 2))
    f.mat(CUTS['tavern']['door'], C3('cloth_red', 1), C3('gold', 1), C3('cloth_red', 2)); return f
def floor_guild():
    f = Floor(*SIZE['guild'], 15); al = f.box(0, 0, f.w, f.h); f.flags(al, [(C3('stone_warm', 3), C3('stone_warm', 4)), (C3('stone_warm', 2), C3('stone_warm', 3)), (C3('stone_warm', 3), C3('stone_warm', 4))], C3('stone_warm', 1))
    cx, cy = CUTS['guild']['ring']; cx *= T; cy *= T
    for r, c in ((44, 'ink:1'), (43, 'stone_warm:4'), (38, 'gold:2'), (36.5, 'cloth_navy:2')): n, i = c.split(':'); f.put(f.ell(cx, cy, r, r * .8), C3(n, int(i)))
    m = f.a.copy(); f.star(cx, cy, 34, C3('gold', 4), C3('gold', 2), C3('ink', 1)); 
    x0, y0, x1, y1 = [q * T for q in CUTS['guild']['pit']]; P_ = f.box(x0, y0, x1, y1); f.put(f.box(x0 - 4, y0 - 4, x1 + 4, y1 + 4), C3('wood_dark', 1)); f.put(f.box(x0 - 3, y0 - 3, x1 + 3, y1 + 3), C3('wood', 3)); f.put(f.box(x0 - 3, y0 - 3, x1 + 3, y0 - 2) | f.box(x0 - 3, y1, x1 + 3, y1 + 1), C3('wood', 4)); f.put(P_, C3('sand', 3)); f.put(f.box(x0, y0, x1, y0 + 2), C3('sand', 1))
    for i in range(9): f.blotch(P_, f.r.randint(x0, x1), f.r.randint(y0, y1), 12, 6, C3('sand', 2 + 2 * (i % 2)), 1.0, 70 + i)
    for i in range(14): x, y = f.r.randint(x0 + 4, x1 - 6), f.r.randint(y0 + 4, y1 - 5); f.put(f.box(x, y, x + 3, y + 2) & P_, C3('sand', 1))
    f.mat(CUTS['guild']['door'], C3('cloth_blue', 2), C3('gold', 2), C3('cloth_blue', 1)); return f
def floor_rival():
    f = Floor(*SIZE['rival'], 17); al = f.box(0, 0, f.w, f.h); f.checker(al, 16, (C3('obsidian', 2), C3('obsidian', 3)), (C3('cloth_purple', 1), C3('petal_violet', 0)), None, .18); f.put(al & ((f.x % 16 == 15) | (f.y % 16 == 15)), C3('obsidian', 1)); f.put(al & (f.x % 16 == 15) & (f.y % 16 == 15), C3('gold', 3)); f.put(((f.x + f.y) % 16 < 2) & (f.x % 16 < 9) & (f.y % 16 < 9) & ((f.x // 16 + f.y // 16) % 2 == 1), C3('cloth_purple', 2))
    x0, y0, x1, y1 = [q * T for q in CUTS['rival']['stage']]; f.put(f.box(x0 - 2, y0, x1 + 2, y1 + 9), C3('ink', 1)); f.put(f.box(x0, y0, x1, y1), C3('cloth_red', 1)); f.put(f.box(x0 + 3, y0 + 3, x1 - 3, y1 - 3), C3('gold', 3)); f.put(f.box(x0 + 5, y0 + 5, x1 - 5, y1 - 5), C3('cloth_red', 2)); f.put(f.box(x0, y1, x1, y1 + 8), C3('gold', 1)); f.put(f.box(x0, y1, x1, y1 + 1), C3('gold', 4)); f.put(f.box(x0, y1 + 1, x1, y1 + 8) & (f.x % 12 < 1), C3('gold', 0))
    f.mat(CUTS['rival']['door'], C3('cloth_purple', 1), C3('gold', 2)); dx = CUTS['rival']['door'] * T; cy = f.h - 12
    for k in (-1, 0, 1): f.put(f.box(dx + k * 6 - 2, cy - 6, dx + k * 6 + 2, cy + 2), C3('gold', 3))
    f.put(f.box(dx - 8, cy, dx + 8, cy + 4), C3('gold', 3)); return f
FLOORS = {k[6:]: v for k, v in list(globals().items()) if k.startswith('floor_')}


# ==================================================================== laying them down
BAND = (6840, 7160)
def furniture():
    out = {}
    for n, v in F.items():
        info = {}; im = v.turned(0).render(info=info); d = {}
        if n in LIGHT and 'glow' in info: gx, gy, _ = info['glow']; d = {'light': LIGHT[n], 'lx': int(round(gx)), 'ly': int(round(gy - info['top']))}
        out[n] = (im, d)
    out['in2_rug'] = (PR.rug_img(96, 64, ('cloth_navy', 2), ('cloth_navy', 1), ('gold', 3)), {'solid': False}); FOOT['in2_rug'] = (6, 4)      # 1.24.0: under the back table of the Gilded Hand
    import art282_beasts as B                                         # the ball the Great Scarab rolls, an eighth of a turn apart (BossFight._turn)
    for k in range(8): C = B.Canvas(144); B.G, was = 999.0, B.G; B.sunball(C, B.FM['desert'], (72, 100), 15.5, k * math.pi / 4); B.G = was; im = C.image().crop((55, 83, 89, 117)); out['sunball_%d' % k] = (im, {'solid': False}); FOOT['sunball_%d' % k] = (1, 1)
    for k, (im, ft) in B.ring_props().items(): out[k] = (im, {}); FOOT[k] = ft      # what stands in the rings of the Broodmother and the Tide Queen
    return out
def floors(): return {k: Image.fromarray(fn().shade_edges(CUTS[k].get('cut', ())).a, 'RGB') for k, fn in FLOORS.items()}
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'look':
        it = furniture() if len(sys.argv) < 3 or sys.argv[2] == 'furn' else {}; per, cw, ch = 8, 104, 70; 
        if it:
            W = Image.new('RGB', (per * cw, (len(it) + per - 1) // per * ch), (120, 100, 86))
            for i, (n, (im, d)) in enumerate(it.items()): W.paste(im, (i % per * cw + (cw - im.width) // 2, i // per * ch + ch - im.height - 3), im)
            W.resize((W.width * 2, W.height * 2), Image.NEAREST).save('/tmp/rooms/furn.png'); print(W.size, list(it))
        fl = floors() if len(sys.argv) < 3 or sys.argv[2] == 'floors' else {}
        if fl:
            cw = max(i.width for i in fl.values()) + 8; ch = max(i.height for i in fl.values()) + 8; W = Image.new('RGB', (cw * 3, ch * 3), (20, 16, 26))
            for i, (n, im) in enumerate(fl.items()): W.paste(im, (i % 3 * cw + 4, i // 3 * ch + 4))
            W.save('/tmp/rooms/floors.png'); print(W.size, list(fl))
        sys.exit()
    props = load_json('data/props.json'); atlas = Image.open(P('assets/world/props.png')).convert('RGBA'); it = furniture(); used = [m for k, m in props.items() if k not in it and m['y'] < BAND[1] and m['y'] + m['h'] > BAND[0]]
    assert not used, ('the band is taken', used[:3])
    if atlas.height < BAND[1]: big = Image.new('RGBA', (atlas.width, BAND[1]), (0, 0, 0, 0)); big.paste(atlas, (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, BAND[1] - BAND[0])), (0, BAND[0])); x, y, rowh = 0, BAND[0], 0
    for n in sorted(it, key=lambda q: (-it[q][0].height, q)):
        im, d = it[n]
        if x + im.width > atlas.width: x = 0; y += rowh + 1; rowh = 0
        assert y + im.height <= BAND[1], 'the furniture no longer fits in its band'
        atlas.alpha_composite(im, (x, y)); props[n] = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'solid': True, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': list(FOOT[n]), 'tw': FOOT[n][0], 'th': FOOT[n][1], **d}; x += im.width + 1; rowh = max(rowh, im.height)
    atlas.save(P('assets/world/props.png')); json.dump(props, open(P('data/props.json'), 'w')); print(len(it), 'pieces, rows used', y + rowh - BAND[0])
    fl = floors(); w = max(i.width for i in fl.values()); W = Image.new('RGB', (w, sum(i.height for i in fl.values())), (0, 0, 0)); at = {}; y = 0
    for n, im in fl.items(): W.paste(im, (0, y)); at[n] = [0, y, im.width, im.height]; y += im.height
    W.save(P('assets/interior/house_floors.png')); json.dump(at, open(P('data/house_floors.json'), 'w')); print(W.size, 'floors')
