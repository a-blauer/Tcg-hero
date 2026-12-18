"""0.93.0: the decorations' second sheet, for the decorating rework. Drawn with the art guide's renderer (art92_cityin_vox.py) like the
first sheet (art92_cityin_decor.py), and loaded after it: a key drawn here takes the place of the same key there.

  * WALL ROWS. A room's back wall now takes pieces in two rows, one at eye level and one above it. A row is 17 px of wall, from 3 px
    over the skirting: the eye-level row runs from z 3 to z 20 of a model, the high row is the same picture lifted 18 px. Every wall
    piece that was taller than a row is drawn again to fit one (shields, charts, shelves, clocks, posters...); the few that are a
    feature of a wall in their own right (the tapestry, the banner, the trellis, the mirror, the wheel, the basket) stay tall and take
    both rows. Pieces short enough already are only lowered into the row.
  * THE PRINT SHOP. What used to stand along the walls of the back room, the loft and the rooms upstairs whether you wanted it or not
    (the case of boxed cards, the tool rail, the orders board, the jar shelf, card boxes, paper rolls, the broom, the mop, the crate of
    card stock and the cat asleep on its chair) is now a set of decorations of its own, to put where you like.
  * FREESTANDING WALLS. A display wall, a half wall and a pillar stand on the floor and take wall pieces on their fronts; a lattice
    screen divides a room.
  * OVERHEAD. String lights, paper lanterns, bunting, a chandelier, a hanging fern, a card mobile and hanging banners, drawn at the
    height they hang (no contact shadow: the game lays a soft one on the floor under them).
  * THE STREET. Planters, a topiary, a bench, a chalk board, a street lamp, a flower barrel, a fern urn, a card spinner and the
    bargain crate, for the pavement in front of the shop; and, for the shop window, a window box, a card display, window paint,
    curtains and a string of lights, drawn to sit in a pane.
  * A WALL SCONCE, as a wall piece of its own.

Writes assets/buildings/decor2.png and data/decor2_atlas.json (keys '<piece>_<turn>'; wall and window pieces one view; overhead
pieces carry "over": true).   Run from art_src:   python3 art93_decor.py      python3 art93_decor.py sheet [names]   (a 3x sheet)
"""
import sys, os, json, random, math
import numpy as np
from PIL import Image
import art92_cityin_decor as A
from art92_cityin_decor import (Vox, shade, look, PAL, report, report_line, P, PREVIEW, pot, legs4, flame, candle, leafball,
                                frame_rows, wall_board, cog, ycyl, dk, lt, WOOD, DARKW, IRON, BRASS, PAPER, GLASS, PALE, STEEL, RED,
                                FELT, SLATE, OAK, WALNUT, PINE, LEAF, LEAF2, LEAF3, STONE, STONE2, GOLD, GOLD2, COPPER, VELVET, NAVY,
                                CANDLE, FLAME, CREAM)

D2 = {}            # name -> (model, spot)
LO, HI = 3, 20     # the eye-level row: z 3 up to (not including) 20


def piece(name, tw, th, h=40, spot='floor'):
    def deco(fn):
        v = Vox(tw, th, h); fn(v); D2[name] = (v, spot); return fn
    return deco


def zrange(v):
    zs = np.nonzero((v.m >= 0).any(axis=(0, 1)))[0]; return int(zs[0]), int(zs[-1]) + 1


def lower(v):
    """Move a wall piece's model down into the eye-level row, centred in it."""
    z0, z1 = zrange(v); ext = z1 - z0
    assert ext <= HI - LO, 'too tall for a row: %d' % ext
    dz = LO + (HI - LO - ext) // 2 - z0
    for a in (v.m, v.n, v.cap, v.glow, v.flat):
        a[...] = np.roll(a, dz, axis=2)
    return v


# ==================================================================== wall pieces lowered into the row as they are
for nm in ('d_antlers', 'd_lantern_hook', 'd_drying_herbs', 'd_porthole', 'd_garland', 'd_wreath', 'd_wall_shelf'):
    v, sp = A.D[nm]; D2[nm] = (lower(v.copy()), 'wall')


# ==================================================================== wall pieces drawn again to fit one row
@piece('d_shields', 2, 1, 40, 'wall')
def _(v):
    """Two kite shields side by side on crossed spears."""
    v.rod((5, 1.5, 4), (27, 1.5, 19), .8, WALNUT); v.rod((27, 1.5, 4), (5, 1.5, 19), .8, WALNUT)
    for x, z in ((4, 3), (27, 3)): v.box(x, 1, z, x + 1, 2, z + 2, ('iron', 4))                         # the spear heads, just showing at the foot
    X, Y, Z = v._grid()
    for cx, body in ((10, ('cloth_blue', 2)), (22, ('cloth_red', 2))):
        rim = (((X - cx) / 5.6) ** 2 + ((Z - 12) / 7.4) ** 2 <= 1) & (Z >= 4) & (Y >= 2) & (Y < 4)
        v._set(rim, ('brass', 3)); face = (((X - cx) / 4.4) ** 2 + ((Z - 12.4) / 6.2) ** 2 <= 1) & (Z >= 5) & (Y >= 3) & (Y < 5); v._set(face, body)
        v.box(cx - 3, 4, 13, cx + 3, 5, 14, shade(body, 1)); v.box(cx, 4, 7, cx + 1, 5, 18, shade(body, 1))   # a cross on its face
        v.ell(cx + .5, 5, 13.5, 1.3, .8, 1.3, ('brass', 4))


@piece('d_plaque', 1, 1, 40, 'wall')
def _(v):
    """A champion's plaque: a gold cup on wine-red velvet in a walnut frame, a gold name plate under it."""
    v.box(3, 0, 3, 13, 3, 20, WALNUT); v.box(4, 2, 4, 12, 4, 19, ('cloth_red', 1))
    v.cyl(8, 3.5, 1, 11, 14, GOLD); v.cyl(8, 3.5, 2.6, 14, 18, GOLD, taper=-.3); v.box(6, 3, 10, 10, 5, 11, GOLD)
    v.paint('f', 5, 8, ['gggggg', 'g....g', 'gggggg'], {'g': GOLD})


@piece('d_fish_net', 2, 1, 40, 'wall')
def _(v):
    """A fishing net hung from a pole, gathered at the ends, with floats and a starfish caught in it."""
    rope = ('straw', 3)
    v.box(1, 0, 18, 31, 3, 20, WALNUT); v.box(0, 1, 17, 2, 3, 20, ('wood_dark', 1)); v.box(30, 1, 17, 32, 3, 20, ('wood_dark', 1))
    for i in range(8):
        x = 3 + i * 3.7; low = 5 + abs(i - 3.5) * 1.1
        v.box(int(x), 1, int(low), int(x) + 1, 2, 18, rope)
    for z in range(7, 18, 3):
        dip = lambda x: abs(x - 16) * .08
        for x in range(3, 30): v.box(x, 1, int(z + dip(x)), x + 1, 2, int(z + dip(x)) + 1, rope)
    for x, z, c in ((7, 11, ('cloth_red', 3)), (24, 14, ('cloth_white', 4)), (13, 15, ('cloth_yellow', 3)), (27, 8, ('cloth_red', 3))):
        v.ell(x, 2.6, z, 1.7, 1.3, 1.7, c)
    v.paint('f', 16, 11, ['..s..', 'sssss', '.sss.', 's...s'], {'s': ('cloth_orange', 3)})


@piece('d_sea_chart', 2, 1, 40, 'wall')
def _(v):
    """A sea chart on two rods: islands, a reef, a sea serpent's coil and a red X."""
    wall_board(v, 3, 29, 4, 19, ('ui_paper', 3))
    v.paint('f', 4, 18, frame_rows(24, 14, 'k'), {'k': ('wood_light', 2)})
    v.paint('f', 6, 16, ['...ggg.........ggg......',
                         '..ggggg.......ggggg.....',
                         '...gg.....bbb...gg......',
                         '.........bbbbb......o...',
                         '..x.......bbb...........',
                         '..................gg....',
                         '.gg....r.........gggg...',
                         'gggg..............gg....',
                         '.gg.......ggg......x....',
                         '.........gggg...........'], {'g': ('leaf', 3), 'b': ('cloth_blue', 3), 'x': ('cloth_red', 2), 'r': ('slate', 2), 'o': ('gold', 4)})
    v.rod((2, 1.5, 3.5), (30, 1.5, 3.5), .8, WALNUT); v.rod((2, 1.5, 19.5), (30, 1.5, 19.5), .8, WALNUT)


@piece('d_scroll_rack', 2, 1, 40, 'wall')
def _(v):
    """A walnut rack of pigeonholes, three rows of rolled scrolls, some tied with red ribbon."""
    v.box(2, 0, 3, 30, 5, 20, WALNUT)
    for z0 in (4, 9, 14):
        v.cut(3, 2, z0, 29, 5, z0 + 4)
        for x in range(4, 28, 3):
            v.rod((x + 1, 2, z0 + 2), (x + 1, 5.5, z0 + 2), 1.3, ('ui_paper', 4) if (x + z0) % 4 else ('ui_paper', 3))
            if (x + z0) % 3 == 0: v.paint('f', x, z0 + 2, ['r'], {'r': ('cloth_red', 2)})
    v.box(2, 0, 19, 30, 6, 20, ('wood_dark', 3))


@piece('d_potion_shelf', 2, 1, 40, 'wall')
def _(v):
    """Two short shelves of potions, some of them glowing."""
    for z in (4, 12):
        v.box(2, 0, z, 30, 5, z + 1, WALNUT); v.box(3, 0, z - 1, 5, 2, z, WALNUT); v.box(27, 0, z - 1, 29, 2, z, WALNUT)
    r = random.Random(8)
    for z in (5, 13):
        x = 4
        while x < 27:
            c = r.choice((('berry', 3), ('rarity_uncommon', 2), ('rarity_epic', 2), ('crystal_blue', 3), ('gold', 4)))
            h = r.randint(3, 5) if z == 5 else r.randint(3, 6)
            v.cyl(x + 1, 2.5, 1.5, z, z + h, c, glow=r.random() < .4); v.box(x + 1, 2, z + h, x + 2, 3, z + h + 1, ('wood', 2))
            x += r.choice((3, 4))


@piece('d_gear_clock', 2, 1, 40, 'wall')
def _(v):
    """A clock face with its works showing: brass and copper cogs turning round it."""
    cog(v, 7, 0, 2, 14, 4.4, COPPER, 9); cog(v, 25, 0, 2, 7, 3.6, BRASS, 7); cog(v, 25.5, 0, 2, 16, 2.6, dk(COPPER), 6)
    X, Y, Z = v._grid(); v._set((np.hypot(X - 16, Z - 11.5) < 7.2) & (Y >= 1) & (Y < 4), ('iron', 2))
    v._set((np.hypot(X - 16, Z - 11.5) < 6.0) & (Y >= 3) & (Y < 5), ('ui_paper', 4))
    v.paint('f', 16, 16, ['k', 'k', 'k', 'k', 'k'], {'k': ('wood_dark', 0)}); v.paint('f', 16, 12, ['kkk'], {'k': ('wood_dark', 0)})
    for a in range(12): v.paint('f', int(16 + np.cos(a * np.pi / 6) * 5.0), int(11.5 + np.sin(a * np.pi / 6) * 5.0), ['d'], {'d': ('iron', 3)})


@piece('d_gauge_panel', 2, 1, 40, 'wall')
def _(v):
    """A riveted plate of pressure gauges with a pipe through it and a red valve wheel."""
    v.box(3, 0, 3, 29, 3, 20, ('slate', 2))
    for x in range(4, 29, 4): v.paint('f', x, 19, ['r'], {'r': ('brass', 4)}); v.paint('f', x, 4, ['r'], {'r': ('brass', 4)})
    X, Y, Z = v._grid()
    for cx, cz, r in ((10, 12.5, 4.4), (21, 13, 3.4)):
        v._set((np.hypot(X - cx, Z - cz) < r + 1) & (Y >= 2) & (Y < 4), ('brass', 3)); v._set((np.hypot(X - cx, Z - cz) < r) & (Y >= 3) & (Y < 5), ('ui_paper', 4))
        v.paint('f', int(cx), int(cz) + 2, ['k', 'k'], {'k': ('cloth_red', 2)})
    v.rod((3, 3, 7), (0, 3, 7), 1.2, COPPER); v.rod((29, 3, 6), (32, 3, 6), 1.2, COPPER); v.rod((14, 3, 6), (27, 3, 6), 1.0, COPPER)
    v.cyl(24, 4.5, 2.4, 7, 8, ('cloth_red', 2), ry=1.2); v.box(23.5, 3, 6, 24.5, 5, 9, ('cloth_red', 1))


@piece('d_framed_card', 1, 1, 40, 'wall')
def _(v):
    """A rare card in a gilt frame on a cream mount."""
    v.box(3, 0, 3, 13, 2, 20, GOLD2); v.box(4, 1, 4, 12, 3, 19, PAPER); v.box(5, 2, 8, 11, 4, 18, ('rarity_epic', 2))
    v.paint('f', 5, 17, ['..yy..', '.yyyy.', 'yyyyyy', '.y..y.'], {'y': ('gold', 4)})
    v.paint('f', 5, 6, ['kkkkk.', 'kkk...'], {'k': ('slate', 2)}); v.box(7, 1, 20, 9, 2, 21, GOLD2)


@piece('d_poster', 1, 1, 40, 'wall')
def _(v):
    """A tournament poster: a red band, the champion's crest and a gold foot (no words)."""
    v.box(2, 0, 3, 14, 1, 20, ('ui_paper', 3))
    v.paint('f', 2, 19, ['rrrrrrrrrrrr', 'rrrrrrrrrrrr', 'rrrrrrrrrrrr', '............', '...bbbbbb...', '..bbyyyybb..', '..byykkyyb..',
                         '..byyyyyyb..', '..bbyyyybb..', '...bbbbbb...', '............', '..rrrrrrrr..', '............', 'gggggggggggg',
                         'gggggggggggg', '............'],
            {'r': ('cloth_red', 2), 'b': ('cloth_blue', 3), 'y': ('gold', 4), 'k': ('slate', 2), 'g': ('gold', 3)})
    for x in (2, 13): v.paint('f', x, 19, ['p'], {'p': ('silver', 3)})


@piece('d_neon_sign', 3, 1, 40, 'wall')
def _(v):
    """A glowing sign in bent tube: two cards fanned out and a star between them."""
    v.box(2, 0, 3, 46, 2, 20, ('ink', 2))
    p, y, b = ('magic_pink', 3), ('fire', 4), ('crystal_blue', 4)
    v.paint('f', 2, 19, frame_rows(44, 16, 'p'), {'p': p}, glow=True)
    rows = ['....yyyyyyy.........yyyyyyy....',
            '....y.....y....b....y.....y....',
            '....y..b..y...bbb...y..y..y....',
            '....y.bbb.y..bbbbb..y.yyy.y....',
            '....y..b..y....b....y..y..y....',
            '....y.....y.........y.....y....',
            '....yyyyyyy.........yyyyyyy....']
    v.paint('f', 7, 16, rows, {'y': y, 'b': b}, glow=True)
    v.paint('f', 10, 7, ['b.b.b.b.b.b.b.b.b.b.b.b.b.b'], {'b': b}, glow=True)


@piece('d_corn_sheaf', 1, 1, 40, 'wall')
def _(v):
    """Three ears of corn tied with a red ribbon, husks spread."""
    for x, c in ((5, ('gold', 4)), (8, ('cloth_orange', 3)), (11, ('gold', 3))):
        v.rod((8, 2, 18), (x, 2.5, 5), 1.6, c); v.speck(x, [shade(c, -1)], x - 2, 0, 4, x + 3, 5, 18, .4)
        v.rod((8, 2, 19), (x + (x - 8) * .7, 3, 13), .5, ('straw', 3))
    v.box(6, 1, 16, 10, 4, 19, ('cloth_red', 2)); v.box(5, 3, 14, 7, 4, 16, ('cloth_red', 2)); v.box(9, 3, 14, 11, 4, 16, ('cloth_red', 2))


@piece('d_wall_clock', 1, 1, 40, 'wall')
def _(v):
    """A round walnut wall clock with a short pendulum."""
    X, Y, Z = v._grid(); r = np.hypot(X - 8, Z - 13.5)
    v._set((r <= 5.6) & (Y >= 0) & (Y < 3), WALNUT); v._set((r <= 4.4) & (Y >= 2) & (Y < 4), CREAM)
    v.paint('f', 8, 16, ['k', 'k', 'k'], {'k': ('wood_dark', 0)}); v.paint('f', 8, 13, ['kk'], {'k': ('wood_dark', 0)})
    for a in range(4): v.paint('f', int(8 + np.cos(a * np.pi / 2) * 3.6), int(13.5 + np.sin(a * np.pi / 2) * 3.6), ['d'], {'d': ('wood', 2)})
    v.box(7, 0, 4, 9, 2, 8, WALNUT); v.ell(8, 2, 4.5, 1.8, 1, 1.6, BRASS)


@piece('d_realm_map', 2, 1, 40, 'wall')
def _(v):
    """A map of the realm on two rods: mountains in the north, the lakes, the desert, the forests and the town marked in red."""
    wall_board(v, 3, 29, 4, 19, ('ui_paper', 3))
    v.paint('f', 5, 18, ['.....mmm............',
                         '....mmmmm....sss.....',
                         '...gg.mm....sssss....',
                         '..gggg........ss..ww.',
                         '..ggggg..r.......www.',
                         '...gggggrrr....yyyyw.',
                         '....ggggg.r...yyyyyy.',
                         '..b...gg.....yyyyy...',
                         '.bbb..........yyy....',
                         '..b......x...........',
                         '......ggggg..........',
                         '.....ggggggg.........',
                         '......ggg.....ggg....'],
            {'m': ('stone', 3), 's': ('cloth_blue', 3), 'g': ('leaf', 3), 'r': ('cloth_red', 2), 'w': ('cloth_white', 4), 'y': ('sandstone', 3), 'b': ('cloth_blue', 3), 'x': ('cloth_red', 2)})
    v.rod((2, 2, 3.5), (30, 2, 3.5), 1, WALNUT); v.rod((2, 2, 19.5), (30, 2, 19.5), 1, WALNUT)


@piece('d_window_box', 2, 1, 40, 'wall')
def _(v):
    """A painted window: blue frame, sky in the glass, and a box of flowers on its sill."""
    v.box(4, 0, 8, 28, 3, 20, ('cloth_navy', 3)); v.box(5, 2, 9, 27, 4, 19, ('ice', 3), flat=True)
    v.box(15, 2, 9, 17, 4, 19, ('cloth_navy', 3)); v.box(5, 2, 14, 27, 4, 15, ('cloth_navy', 3))
    v.paint('f', 6, 18, ['ww...', 'w....'], {'w': ('petal_white', 4)})
    v.box(3, 0, 3, 29, 6, 8, ('clay', 3)); v.box(4, 1, 7, 28, 5, 8, ('wood_dark', 1))
    r = random.Random(11)
    for i in range(12):
        x = 5 + i * 2; v.ell(x, 4, 9, 1.6, 1.6, 1.6, r.choice((LEAF, LEAF2)))
        v.box(x, 4, 10, x + 1, 5, 11, r.choice((('petal_red', 3), ('petal_yellow', 3), ('petal_white', 4), ('petal_violet', 3))))


@piece('d_wall_sconce', 1, 1, 40, 'wall')
def _(v):
    """A brass wall lamp: a back plate, an arm, a glass shade with the flame in it."""
    v.box(7, 0, 4, 9, 1, 12, BRASS); v.box(7, 1, 7, 9, 4, 9, BRASS)
    v.cyl(8, 3.5, 2.6, 9, 16, ('light_warm', 2), glow=True); v.cyl(8, 3.5, 3.0, 16, 18, BRASS); v.cyl(8, 3.5, 1.6, 8, 9, BRASS)
    v.box(7, 3, 11, 9, 5, 14, ('fire', 5), glow=True)


# ==================================================================== the Print Shop: what stood along the workroom walls
@piece('d_card_case', 2, 1, 40, 'wall')
def _(v):
    """A shallow walnut case with two glass-fronted shelves of boxed cards."""
    BOXES = [('cloth_red', 2), ('cloth_blue', 3), ('cloth_yellow', 3), ('cloth_green', 3), ('cloth_purple', 3), ('cloth_orange', 3)]
    v.box(1, 0, 3, 31, 4, 20, ('wood_dark', 2)); v.cut(2, 2, 4, 30, 4, 11); v.cut(2, 2, 12, 30, 4, 19)
    v.box(2, 1, 4, 30, 2, 19, ('wood_dark', 1))
    r = random.Random(4)
    for z0, top in ((4, 11), (12, 19)):
        x = 3
        while x < 28:
            w = r.choice((3, 3, 4)); hh = r.choice((5, 6, 7))
            if x + w > 29: break
            v.box(x, 2, z0, x + w, 4, min(top, z0 + hh), BOXES[r.randrange(len(BOXES))]); x += w + (1 if r.random() < 0.4 else 0)
    v.box(1, 3, 11, 31, 4, 12, ('wood_dark', 2))


@piece('d_tool_pegs', 2, 1, 40, 'wall')
def _(v):
    """Tools on a peg rail: a saw, a mallet, a square and a coil of twine."""
    v.box(2, 0, 15, 30, 2, 17, ('wood_dark', 2))
    v.box(4, 1, 8, 11, 2, 14, ('steel', 4)); v.box(11, 1, 11, 13, 2, 15, ('wood', 3))
    v.box(15, 1, 7, 18, 2, 10, ('wood', 2)); v.box(16, 1, 10, 17, 2, 15, ('wood', 3))
    v.box(20, 1, 8, 21, 2, 15, ('iron', 4)); v.box(20, 1, 8, 24, 2, 9, ('iron', 4))
    v.cyl(27.5, 1.5, 2.2, 9, 14, ('straw', 2))


@piece('d_orders_board', 2, 1, 40, 'wall')
def _(v):
    """A cork board of orders and notes, pinned up anyhow."""
    v.box(2, 0, 3, 30, 2, 20, ('wood', 2)); v.box(3, 1, 4, 29, 2, 19, ('leather', 4), flat=True)
    for (x, z, w, h, c) in ((5, 11, 6, 6, ('ui_paper', 4)), (12, 12, 5, 5, ('cloth_yellow', 4)), (19, 9, 7, 8, ('ui_paper', 3)), (7, 5, 7, 5, ('cloth_pink', 4)), (17, 5, 6, 3, ('ui_paper', 4))):
        v.box(x, 1, z, x + w, 2, z + h, c, flat=True); v.box(x + w // 2, 1, z + h - 1, x + w // 2 + 1, 2, z + h, ('cloth_red', 2), flat=True)


@piece('d_stock_shelf', 2, 1, 40, 'wall')
def _(v):
    """A small wall shelf: jars of pigment, a trailing plant and a stack of three books."""
    v.box(2, 0, 6, 30, 5, 8, OAK); v.box(4, 0, 4, 6, 3, 6, OAK); v.box(26, 0, 4, 28, 3, 6, OAK)
    for k, c in enumerate((('crystal_blue', 3), ('cloth_orange', 3))): v.cyl(6 + k * 5, 2.5, 1.8, 8, 13, c); v.cyl(6 + k * 5, 2.5, 1.3, 13, 14, ('wood_light', 3))
    v.cyl(18, 2.5, 2.4, 8, 12, ('clay', 3)); v.ell(18, 2.5, 14, 3.4, 2.4, 2.6, ('leaf', 4)); v.box(19, 3, 5, 21, 5, 12, ('leaf', 3))
    for k, c in enumerate((('cloth_red', 2), ('cloth_navy', 3), ('cloth_green', 2))): v.box(23, 1, 8 + k * 2, 29, 4, 10 + k * 2, c)


@piece('d_proof_frame', 1, 1, 40, 'wall')
def _(v):
    """The first card your press ever printed, framed: a plain oak frame, a cream mount, the card's picture."""
    v.box(2, 0, 3, 14, 2, 20, ('wood', 3)); v.box(4, 1, 5, 12, 2, 18, PAPER, flat=True)
    v.box(5, 1, 10, 11, 2, 16, ('rarity_rare', 2), flat=True); v.box(5, 1, 7, 11, 2, 8, ('ui_paper', 2), flat=True); v.box(5, 1, 6, 9, 2, 7, ('ui_paper', 2), flat=True)
    v.paint('f', 6, 15, ['.ww.', 'wwww', '.ww.'], {'w': ('crystal_blue', 4)})


@piece('d_card_boxes', 2, 1, 30)
def _(v):
    """Card boxes stacked up, not quite square, the lid off the top one."""
    cs = [('cloth_blue', 3), ('cloth_red', 2), ('cloth_yellow', 3), ('cloth_green', 3), ('wood_light', 3)]
    for i, (x0, y0, z0, w, d, h) in enumerate(((3, 4, 0, 10, 9, 6), (14, 4, 0, 10, 9, 6), (5, 5, 6, 10, 8, 6), (16, 5, 6, 8, 8, 5), (7, 5, 12, 9, 7, 5))):
        v.box(x0, y0, z0, x0 + w, y0 + d, z0 + h, cs[i % len(cs)]); v.box(x0, y0 + d - 1, z0 + 1, x0 + w, y0 + d, z0 + 2, ('ui_paper', 3), flat=True)
    v.box(17, 9, 11, 25, 13, 12, ('wood_light', 4))


@piece('d_paper_rolls', 2, 1, 24)
def _(v):
    """Rolls of paper stood on end, and one lying in front."""
    for k, x in enumerate((6, 12, 18)): v.cyl(x, 6, 2.8, 0, 16 - k * 2, ('ui_paper', 4)); v.cyl(x, 6, 1.0, 15 - k * 2, 16 - k * 2, ('wood_light', 2))
    v.xcyl(4, 26, 12, 3, 2.8, ('ui_paper', 3))


@piece('d_broom', 1, 1, 36)
def _(v):
    """A broom stood up in its holder, a dustpan beside it."""
    v.box(5, 6, 0, 11, 10, 2, ('wood_dark', 2)); v.box(7, 7, 2, 9, 9, 3, ('wood_dark', 1))
    v.rod((8, 8, 32), (8, 8, 9), .55, ('wood', 4)); v.box(5, 6, 2, 11, 10, 9, ('straw', 3), seam=('x', 2)); v.box(6, 6, 9, 10, 10, 10, ('cloth_red', 2))
    v.box(11, 10, 0, 16, 14, 1, IRON); v.box(11, 10, 1, 12, 14, 3, IRON); v.box(15, 11, 1, 16, 13, 2, IRON)


@piece('d_mop_bucket', 1, 1, 36)
def _(v):
    """A mop in its bucket."""
    v.cyl(8, 9, 4.0, 0, 7, IRON); v.cyl(8, 9, 3.2, 6, 7, ('water', 4)); v.rod((8, 9, 4), (10, 6, 30), .9, ('wood', 4)); v.ell(8, 9, 6.5, 3, 3, 1.6, ('cloth_white', 2))


@piece('d_blank_crate', 1, 1, 22)
def _(v):
    """An open crate of blank card stock, waiting to be printed."""
    v.box(1, 3, 0, 15, 14, 10, ('wood_light', 3), seam=('z', 4)); v.cut(3, 5, 3, 13, 12, 10); v.box(3, 5, 2, 13, 12, 3, ('wood_light', 1))
    v.box(4, 6, 3, 12, 11, 8, PAPER); v.box(4, 6, 8, 12, 11, 9, ('ui_paper', 3))


@piece('d_cat_chair', 2, 1, 32)
def _(v):
    """A little wooden chair with a ginger cat curled up asleep on its seat."""
    for x in (5, 17):
        for y in (5, 13): v.box(x, y, 0, x + 2, y + 2, 9, ('wood', 2))
    v.box(4, 4, 9, 20, 16, 11, ('wood', 3)); v.box(4, 4, 11, 6, 6, 24, ('wood', 3)); v.box(18, 4, 11, 20, 6, 24, ('wood', 3)); v.box(4, 4, 20, 20, 6, 24, ('wood', 3))
    v.box(6, 4, 14, 18, 5, 16, ('wood', 2))
    F = ('fur_fox', 3); Fd = ('fur_fox', 2)
    v.ell(13, 9.5, 13.2, 5.6, 4.2, 2.6, F); v.ell(8, 11, 13.6, 2.8, 2.6, 2.4, F)
    v.box(6, 11, 15, 7, 12, 17, Fd); v.box(9, 11, 15, 10, 12, 17, Fd); v.box(7, 13, 13, 9, 14, 14, ('fur_fox', 1), flat=True)
    v.rod((18.5, 12.5, 11.8), (10, 13.6, 11.8), .7, Fd)
    for x in (12, 15): v.box(x, 7, 15, x + 1, 11, 16, Fd, flat=True)


# ==================================================================== freestanding walls: they take wall pieces on their fronts
def wall_face(v, x0, x1, z1, base=('wood_dark', 2), face=('fur_cream', 2), rail=True):
    """A freestanding wall from x0 to x1, z1 tall and only a hand thick, so that from above its top is a slim moulded cap and not a slab:
    a walnut plinth, a plastered face (front plane at y 16) framed in walnut, a rail between the two rows, and the cap."""
    v.box(x0, 10, 0, x1, 16, 3, base); v.box(x0, 15, 2, x1, 16, 3, shade(base, 1))                    # the plinth, its top edge lit
    v.box(x0, 11, 3, x1, 16, z1 - 3, face)                                                          # the face
    v.box(x0, 11, 3, x0 + 1, 16, z1 - 3, base); v.box(x1 - 1, 11, 3, x1, 16, z1 - 3, base)          # framed at each end
    if rail and z1 > 30: v.box(x0, 11, 20, x1, 16, 21, ('wood', 3)); v.box(x0, 15, 20, x1, 16, 21, ('wood', 4))     # a rail between the two rows
    v.box(x0 - 1, 9, z1 - 3, x1 + 1, 16, z1, base); v.box(x0 - 1, 9, z1 - 1, x1 + 1, 16, z1, shade(base, 1))      # the cap, a little proud, lit along its top


@piece('d_display_wall', 3, 1, 46, 'part')
def _(v):
    """A freestanding display wall, three tiles long and as tall as the shop's own: walnut posts, a cream plastered face, a rail
    between its two rows of wall pieces and a moulded cap."""
    wall_face(v, 3, 45, 42)
    for x in (1, 45): v.box(x, 9, 0, x + 2, 16, 43, ('wood_dark', 2)); v.box(x, 9, 43, x + 2, 16, 44, ('wood_dark', 3)); v.box(x, 15, 0, x + 2, 16, 43, ('wood_dark', 3))


@piece('d_half_wall', 2, 1, 26, 'part')
def _(v):
    """A half wall, waist high: a walnut wainscot with two sunk panels, a broad rail on top; it takes eye-level wall pieces."""
    v.box(1, 10, 0, 31, 16, 2, ('wood_dark', 1)); v.box(1, 11, 2, 31, 16, 21, ('wood_dark', 2))
    for x0 in (3, 17): v.box(x0, 15, 5, x0 + 12, 16, 17, ('wood_dark', 3)); v.box(x0 + 1, 15, 6, x0 + 11, 16, 16, ('wood_dark', 2))
    v.box(0, 9, 21, 32, 16, 23, ('wood', 3)); v.box(0, 9, 22, 32, 16, 23, ('wood', 4))


@piece('d_pillar', 1, 1, 48, 'part')
def _(v):
    """A square plastered pillar on a walnut base, with a capital: it takes one wall piece in each row."""
    v.box(1, 6, 0, 15, 16, 3, ('wood_dark', 2)); v.box(1, 15, 2, 15, 16, 3, ('wood_dark', 3))
    v.box(2, 7, 3, 14, 16, 39, ('fur_cream', 2)); v.box(2, 7, 3, 3, 16, 39, ('fur_cream', 1)); v.box(13, 7, 3, 14, 16, 39, ('fur_cream', 1))
    v.box(2, 7, 20, 14, 16, 21, ('wood', 3)); v.box(2, 15, 20, 14, 16, 21, ('wood', 4))
    v.box(1, 6, 39, 15, 16, 42, ('wood_dark', 2)); v.box(1, 6, 41, 15, 16, 42, ('wood_dark', 3)); v.box(0, 5, 42, 16, 16, 44, ('wood_dark', 3))


@piece('d_lattice_screen', 2, 1, 40)
def _(v):
    """A lattice screen in pale wood on two feet, ivy climbing it from a trough at its foot."""
    for x in (2, 29): v.box(x, 6, 0, x + 1, 10, 1, PINE); v.box(x, 7, 0, x + 1, 9, 36, ('wood_light', 3))
    v.box(2, 7, 35, 30, 9, 36, ('wood_light', 3))
    X, Y, Z = v._grid(); lat = ((np.abs(((X + Z) % 6) - 3) < .6) | (np.abs(((X - Z) % 6) - 3) < .6)) & (X > 3) & (X < 29) & (Z > 5) & (Z < 35) & (Y >= 7.5) & (Y < 8.5)
    v._set(lat, ('wood_light', 3))
    v.box(4, 5, 0, 28, 11, 5, ('wood', 2)); v.box(5, 6, 4, 27, 10, 5, ('wood_dark', 1))
    r = random.Random(6)
    for i in range(30):
        x = r.uniform(5, 27); z = r.uniform(6, 30 - abs(x - 16) * .5)
        v.ell(x, 9.5, z, 1.5, 1.0, 1.3, r.choice((LEAF, LEAF2, LEAF3)))


# ==================================================================== overhead: drawn at the height they hang
def wire(v, x0, x1, y, z_end, sag, r=.5, col=('iron', 2)):
    """A line strung from x0 to x1 at z_end, sagging by `sag` in the middle; returns its height at x."""
    zf = lambda x: z_end - sag * math.sin(math.pi * (x - x0) / max(1, x1 - x0))
    for x in range(int(x0), int(x1)): v.box(x, y, int(round(zf(x))), x + 1, y + 1, int(round(zf(x))) + 1, col)
    return zf


def drop(v, x, y, z0, z1, col=('iron', 2)):
    v.box(x, y, z0, x + 1, y + 1, z1, col)


@piece('d_string_lights', 4, 1, 60, 'over')
def _(v):
    """A string of warm bulbs strung across the room."""
    zf = wire(v, 1, 63, 8, 50, 6)
    for x in (1, 62): drop(v, x, 8, 50, 60)
    for i, x in enumerate(range(4, 62, 5)):
        z = int(round(zf(x))); v.box(x, 8, z - 1, x + 1, 9, z, ('iron', 2))
        v.ell(x + .5, 8.5, z - 2.5, 1.3, 1.3, 1.5, ('fire', 4) if i % 2 else ('light_warm', 3), glow=True)


@piece('d_paper_lanterns', 3, 1, 60, 'over')
def _(v):
    """Round paper lanterns on a line, red, orange and gold, lit from inside."""
    zf = wire(v, 1, 47, 8, 52, 3)
    for x in (1, 46): drop(v, x, 8, 52, 60)
    for x, c in ((8, ('cloth_red', 3)), (19, ('cloth_orange', 3)), (30, ('cloth_yellow', 3)), (40, ('cloth_red', 3))):
        z = int(round(zf(x))); drop(v, x, 8, z - 3, z)
        v.ell(x + .5, 8.5, z - 7, 3.4, 3.4, 4.0, c, glow=True)
        v.cyl(x + .5, 8.5, 1.8, z - 4, z - 3, ('wood_dark', 2)); v.cyl(x + .5, 8.5, 1.8, z - 11, z - 10, ('wood_dark', 2))
        for k in (-2, 0, 2): v.box(x + k, 11, z - 9, x + k + 1, 12, z - 5, shade(c, -1), glow=True)


@piece('d_bunting', 4, 1, 60, 'over')
def _(v):
    """A line of cloth pennants in bright colours."""
    zf = wire(v, 1, 63, 8, 52, 5, col=('straw', 3))
    for x in (1, 62): drop(v, x, 8, 52, 60, ('straw', 3))
    cols = (('cloth_red', 2), ('cloth_yellow', 3), ('cloth_blue', 3), ('cloth_green', 3), ('cloth_purple', 3))
    for i, x0 in enumerate(range(3, 59, 6)):
        c = cols[i % len(cols)]; ztop = int(round(zf(x0 + 2.5)))
        for k in range(5):
            h = 6 - abs(k - 2) * 2 - (1 if k in (0, 4) else 0) + 1
            v.box(x0 + k, 8, ztop - h, x0 + k + 1, 9, ztop, c)


@piece('d_chandelier', 2, 2, 64, 'over')
def _(v):
    """A brass ring of candles on three chains."""
    for a in range(3):
        ang = a * 2 * math.pi / 3 + .4; x, y = 16 + math.cos(ang) * 8, 16 + math.sin(ang) * 6
        v.rod((16, 16, 56), (x, y, 44), .5, BRASS)
    drop(v, 16, 16, 56, 64, BRASS)
    X, Y, Z = v._grid(); ring = (np.abs(np.hypot((X - 16) / 9.5, (Y - 16) / 7.0) - 1) < .1) & (Z >= 42) & (Z < 44)
    v._set(ring, BRASS); v.ell(16, 16, 41, 2.2, 2.2, 3, BRASS)
    for a in range(6):
        ang = a * math.pi / 3; x, y = 16 + math.cos(ang) * 9.5, 16 + math.sin(ang) * 7.0
        v.cyl(x, y, 1.2, 43, 44, BRASS); candle(v, x, y, 44, 3)


@piece('d_hanging_fern', 1, 1, 60, 'over')
def _(v):
    """A fern in a woven basket hung on three cords."""
    for x, y in ((4, 8), (12, 8), (8, 12)): v.rod((8, 9, 58), (x, y, 41), .5, ('straw', 2))
    drop(v, 8, 9, 58, 60, ('straw', 2))
    v.cyl(8, 9, 4.6, 36, 41, ('straw', 3), taper=-.3); v.cyl(8, 9, 3.8, 40, 41, ('wood_dark', 1))
    leafball(v, 8, 9, 42, 5, LEAF2, 4, rz=2.6)
    for x, z in ((3, 31), (5, 29), (11, 30), (13, 33), (8, 31)): v.rod((x + (8 - x) * .3, 11, 38), (x, 12, z), .6, LEAF)


@piece('d_card_mobile', 2, 1, 60, 'over')
def _(v):
    """Big cut-out cards turning slowly on threads from a crossbar."""
    v.box(2, 8, 50, 30, 9, 51, WALNUT); drop(v, 16, 8, 51, 60)
    for x, z, c in ((4, 38, ('rarity_rare', 2)), (11, 42, ('rarity_epic', 2)), (19, 36, ('rarity_mythic', 2)), (26, 41, ('rarity_uncommon', 2))):
        drop(v, x + 2, 8, z + 8, 50, ('ui_paper', 2))
        v.box(x, 8, z, x + 5, 9, z + 8, ('ui_paper', 4)); v.box(x + 1, 8, z + 3, x + 4, 9, z + 7, c, flat=True); v.box(x + 1, 8, z + 1, x + 4, 9, z + 2, ('ui_paper', 2), flat=True)


@piece('d_hanging_banners', 3, 1, 60, 'over')
def _(v):
    """Three long banners on a rod: royal blue, crimson and gold, each with a crest."""
    v.rod((1, 8, 54), (47, 8, 54), .8, GOLD2)
    for x in (1, 46): drop(v, x, 8, 54, 60, GOLD2)
    for x0, c in ((5, ('cloth_navy', 3)), (19, ('cloth_red', 2)), (33, ('cloth_purple', 3))):
        v.box(x0, 8, 36, x0 + 10, 9, 54, c)
        X, Y, Z = v._grid(); v.m[(np.abs(X - (x0 + 4.5)) + (40 - Z) * 1.0 > 4.5) & (Z < 40) & (X >= x0) & (X < x0 + 10) & (Y >= 8) & (Y < 9)] = -1
        v.paint('f', x0, 53, ['gggggggggg'], {'g': GOLD})
        v.paint('f', x0 + 3, 49, ['.gg.', 'gggg', '.gg.', '.gg.'], {'g': GOLD})


# ==================================================================== the street: for the pavement in front of the shop
@piece('d_planter_box', 2, 1, 32, 'street')
def _(v):
    """A long painted planter of flowers and low greenery."""
    v.box(1, 3, 0, 31, 14, 10, ('cloth_green', 2), seam=('x', 6)); v.box(0, 2, 9, 32, 15, 11, ('wood', 3)); v.box(2, 4, 10, 30, 13, 11, ('wood_dark', 1))
    r = random.Random(3)
    for i in range(9):
        x = 4 + i * 3; leafball(v, x, 8.5, 13, 2.6, r.choice((LEAF, LEAF2)), i, rz=2.2)
    for i in range(10):
        x = r.uniform(3, 29); y = r.uniform(5, 12)
        v.ell(x, y, 15.5, 1.1, 1.1, 1.0, r.choice((('petal_red', 3), ('petal_yellow', 3), ('petal_white', 4), ('petal_violet', 3))))


@piece('d_topiary', 1, 1, 40, 'street')
def _(v):
    """A clipped ball of box on a stem, in a square stone planter."""
    v.box(2, 3, 0, 14, 15, 9, ('stone', 3)); v.box(1, 2, 8, 15, 16, 10, ('stone', 4)); v.box(3, 4, 9, 13, 14, 10, ('wood_dark', 1))
    v.cyl(8, 9, 1.0, 10, 18, ('bark', 2)); leafball(v, 8, 9, 24, 6.6, LEAF2, 5, rz=6.2)


@piece('d_street_bench', 2, 1, 30, 'street')
def _(v):
    """A park bench: cast iron ends and oak slats."""
    for x in (3, 27):
        v.box(x, 5, 0, x + 2, 7, 9, ('iron', 2)); v.box(x, 12, 0, x + 2, 14, 9, ('iron', 2)); v.box(x, 5, 9, x + 2, 14, 10, ('iron', 2)); v.box(x, 4, 10, x + 2, 6, 20, ('iron', 2))
    for y in (7, 9, 11): v.box(1, y, 9, 31, y + 2, 10, ('wood', 3))
    for z in (13, 16): v.box(1, 4, z, 31, 5, z + 2, ('wood', 3))


@piece('d_chalk_board', 1, 1, 34, 'street')
def _(v):
    """An A-frame chalk board with today's card drawn on it."""
    v.box(2, 9, 0, 14, 11, 26, ('wood', 3)); v.box(3, 10, 2, 13, 12, 24, ('slate', 1), flat=True)
    v.box(2, 4, 0, 3, 6, 24, ('wood', 2)); v.box(13, 4, 0, 14, 6, 24, ('wood', 2))
    v.paint('f', 4, 22, ['.wwwww..', '.w...w..', '.w.y.w..', '.w...w..', '.wwwww..', '........', 'yyy.yy..', '........', 'ww.www..', '........', '.wwww...'],
            {'w': ('cloth_white', 4), 'y': ('gold', 4)})


@piece('d_street_lamp', 1, 1, 64, 'street')
def _(v):
    """A cast-iron street lamp: a fluted post on a round foot, a lantern on top, lit at dusk."""
    v.cyl(8, 9, 3.2, 0, 3, ('iron', 2)); v.cyl(8, 9, 2.2, 3, 6, ('iron', 2)); v.cyl(8, 9, 1.1, 6, 46, ('iron', 2))
    v.cyl(8, 9, 2.2, 45, 47, ('iron', 2)); v.box(5, 6, 47, 11, 12, 55, ('light_warm', 2), glow=True)
    for x in (5, 10): v.box(x, 6, 47, x + 1, 12, 55, ('iron', 2))
    v.box(4, 5, 55, 12, 13, 57, ('iron', 2)); v.cyl(8, 9, 2.4, 57, 59, ('iron', 2)); v.box(7, 8, 59, 9, 10, 61, ('iron', 3))
    v.box(7, 8, 49, 9, 10, 53, ('fire', 5), glow=True)


@piece('d_flower_barrel', 1, 1, 30, 'street')
def _(v):
    """Half a barrel spilling over with flowers."""
    v.cyl(8, 9, 5.6, 0, 9, OAK); v.cyl(8, 9, 6.0, 2, 3, IRON); v.cyl(8, 9, 6.0, 7, 8, IRON); v.cyl(8, 9, 4.8, 8, 9, ('wood_dark', 1))
    leafball(v, 8, 9, 12, 5.2, LEAF2, 8, ('petal_red', 3), rz=3.6)
    for x, z in ((3, 6), (13, 7)): v.box(x, 13, z, x + 1, 14, 10, LEAF)


@piece('d_fern_urn', 1, 1, 34, 'street')
def _(v):
    """A stone urn on a foot with a fern in it."""
    v.cyl(8, 9, 3.6, 0, 2, ('stone', 3)); v.cyl(8, 9, 1.8, 2, 5, ('stone', 3)); v.cyl(8, 9, 5.0, 5, 12, ('stone', 3), taper=-.25)
    v.cyl(8, 9, 5.4, 11, 13, ('stone', 4)); v.cyl(8, 9, 4.4, 12, 13, ('wood_dark', 1))
    for a in range(7):
        ang = a * 2 * math.pi / 7; v.rod((8, 9, 13), (8 + math.cos(ang) * 7, 9 + math.sin(ang) * 4, 20 + (a % 3) * 3), 1.0, LEAF2 if a % 2 else LEAF)
    leafball(v, 8, 9, 17, 3.4, LEAF2, 2, rz=3)


@piece('d_card_spinner', 1, 1, 46, 'street')
def _(v):
    """A wire spinner rack of single cards, turning on its post."""
    v.cyl(8, 9, 4.6, 0, 2, ('iron', 2)); v.cyl(8, 9, .9, 2, 42, ('iron', 3)); v.ell(8, 9, 43, 1.4, 1.4, 1.4, ('cloth_red', 2))
    cols = (('rarity_rare', 2), ('rarity_epic', 2), ('rarity_uncommon', 2), ('berry', 3), ('rarity_mythic', 2))
    for k, z in enumerate((10, 19, 28, 37)):
        v.box(3, 4, z - 1, 13, 14, z, ('iron', 3))
        for j, x in enumerate((3, 7, 11)):
            c = cols[(k + j) % len(cols)]; v.box(x - 1, 13, z, x + 2, 14, z + 5, ('ui_paper', 4)); v.box(x - 1, 13, z + 2, x + 2, 14, z + 4, c, flat=True)


@piece('d_bargain_crate', 1, 1, 28, 'street')
def _(v):
    """A crate of bargain cards stood on end, a price card on its front."""
    v.box(1, 3, 0, 15, 14, 10, ('wood_light', 3), seam=('z', 4)); v.cut(3, 5, 3, 13, 12, 10); v.box(3, 5, 2, 13, 12, 3, ('wood_light', 1))
    cols = (('berry', 3), ('cloth_blue', 3), ('gold', 4), ('rarity_uncommon', 2), ('rarity_epic', 2))
    for i in range(5): v.box(3 + i * 2, 6 + (i % 2), 3, 5 + i * 2, 8 + (i % 2), 13 - (i % 2), cols[i])
    v.box(5, 14, 3, 11, 15, 8, ('ui_paper', 4), flat=True); v.box(6, 14, 5, 10, 15, 6, ('cloth_red', 2), flat=True)


# ==================================================================== the shop window: one pane each
def pane_pic(name, w=40):
    """A picture laid over a pane of the shop window, front only: a model 3 px deep, 13 tall, w across."""
    def deco(fn):
        v = Vox(3, 1, 16); fn(v); D2[name] = (v, 'window'); return fn
    return deco


@pane_pic('d_win_cards')
def _(v):
    """Cards set out on little stands behind the glass, the rarest in the middle."""
    v.box(2, 6, 0, 44, 10, 1, ('wood', 3))
    cols = (('rarity_uncommon', 2), ('rarity_rare', 2), ('rarity_epic', 2), ('rarity_mythic', 2), ('rarity_epic', 2), ('rarity_rare', 2), ('rarity_uncommon', 2))
    for i, c in enumerate(cols):
        x = 4 + i * 6; h = 7 if i == 3 else 6
        v.box(x + 1, 8, 1, x + 3, 9, 2, ('wood', 2)); v.box(x, 7, 2, x + 4, 8, 2 + h, ('ui_paper', 4)); v.box(x + 1, 7, 4, x + 3, 8, 1 + h, c, flat=True)
        if i == 3: v.box(x, 7, 2 + h, x + 4, 8, 3 + h, ('gold', 4), glow=True)


@pane_pic('d_win_paint')
def _(v):
    """Window paint: a gold star in the middle and swirls in the corners, painted on the glass."""
    g, w = ('gold', 4), ('cloth_white', 4)
    rows = ['ww...................................ww.',
            'w.....................................w.',
            '..................gg....................',
            '.................gggg...................',
            '..............gggggggggg................',
            '................gggggg..................',
            '...............gg....gg.................',
            '........................................',
            'w.....................................w.',
            'ww...................................ww.']
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.': v.box(i + 3, 8, 11 - j, i + 4, 9, 12 - j, g if ch == 'g' else w, flat=True)


@pane_pic('d_win_holly')
def _(v):
    """Winter paint: holly and berries along the top of the glass, snow in the corners."""
    for i in range(40):
        z = 11 - int(1.5 * math.sin(i * .5) + 1.5)
        v.box(i + 3, 8, z, i + 4, 9, z + 1, ('leaf_dark', 3) if i % 3 else ('leaf', 3), flat=True)
        if i % 5 == 2: v.box(i + 3, 8, z - 1, i + 4, 9, z, ('cloth_red', 2), flat=True)
    for x in (3, 4, 5, 41, 42, 43): v.box(x, 8, 0, x + 1, 9, 2 if x in (3, 43) else 1, ('cloth_white', 4), flat=True)


@pane_pic('d_win_curtains')
def _(v):
    """Velvet curtains tied back at the sides of the pane, a valance across the top."""
    c = ('cloth_red', 2)
    for x0, s in ((3, 1), (36, -1)):
        for k in range(7):
            x = x0 + k; v.box(x, 8, 0 if k < 2 or k > 4 else 3, x + 1, 9, 12, shade(c, 1) if k % 2 else c)
        v.box(x0 + 1, 9, 5, x0 + 6, 10, 6, ('gold', 4))
    v.box(3, 9, 10, 43, 10, 12, shade(c, -1)); v.box(3, 9, 12, 43, 10, 13, ('gold', 3))


@pane_pic('d_win_lights')
def _(v):
    """A string of small lights along the top of the pane."""
    for i in range(40):
        z = 11 - int(round(1.6 * math.sin(math.pi * (i % 20) / 20)))
        v.box(i + 3, 8, z, i + 4, 9, z + 1, ('iron', 2))
        if i % 4 == 1: v.box(i + 3, 8, z - 1, i + 4, 9, z, (('fire', 4), ('magic_pink', 3), ('crystal_blue', 4), ('rarity_uncommon', 3))[(i // 4) % 4], glow=True)


@pane_pic('d_win_flowers')
def _(v):
    """A window box of flowers, for the street side under the pane."""
    v.box(4, 4, 0, 42, 10, 5, ('cloth_green', 2), seam=('x', 6)); v.box(3, 3, 4, 43, 11, 6, ('wood', 3)); v.box(5, 5, 5, 41, 9, 6, ('wood_dark', 1))
    r = random.Random(2)
    for i in range(13):
        x = 6 + i * 3; leafball(v, x, 7, 7.5, 2.0, r.choice((LEAF, LEAF2)), i, rz=1.8)
        v.box(x, 7, 9, x + 1, 9, 10, r.choice((('petal_red', 3), ('petal_yellow', 3), ('petal_white', 4), ('petal_violet', 3), ('petal_blue', 3))))


# ==================================================================== packing
LIGHT_KIND = {'d_lantern_hook': 'lamp', 'd_neon_sign': 'magic', 'd_garland': 'candle', 'd_wall_sconce': 'lamp', 'd_string_lights': 'candle',
              'd_paper_lanterns': 'candle', 'd_chandelier': 'candle', 'd_street_lamp': 'street_lamp', 'd_win_lights': 'candle'}
TURNS = {'wall': (0,), 'part': (0,), 'window': (0,), 'rug': (0, 1)}


def views(name):
    v, spot = D2[name]; turns = TURNS.get(spot, (0, 1, 2, 3)); out = {}
    for k in turns:
        t = v.turned(k); info = {}; im = t.render(shadow=spot in ('floor', 'part', 'street'), info=info); pad = 0
        if spot in ('wall', 'window'):
            a = np.array(im)[:, :, 3]; rows = np.nonzero(a.any(axis=1))[0]; pad = im.height - 1 - int(rows[-1]); im = im.crop((0, 0, im.width, im.height - pad))
        extra = {}
        if name in LIGHT_KIND and 'glow' in info:
            gx, gy, n = info['glow']; extra = {'light': LIGHT_KIND[name], 'lx': int(round(gx)), 'ly': int(round(gy - info['top']))}
        if spot == 'over':                                           # where its cords leave the top of the picture: the game runs them on up to the ceiling
            a = np.array(im)[:, :, 3]; top = int(np.nonzero(a.any(axis=1))[0][0]); xs = list(np.nonzero(a[top] > 0)[0]); hooks = []
            for x in xs:
                if not hooks or x - hooks[-1][-1] > 1: hooks.append([x])
                else: hooks[-1].append(x)
            extra['over'] = True; extra['hooks'] = [int(round(sum(h) / len(h))) for h in hooks]; extra['hy'] = top
        out[f'{name}_{k}'] = (im, t.tw, t.th, pad, extra)
    return out


def sheet_of(only=None, sc=3):
    names = [n for n in D2 if not only or n in only]; items = []
    for n in names:
        vs = views(n)
        for k in sorted(vs): items.append((k, vs[k][0]))
    look(items, os.path.join(PREVIEW, 'decor2.png'), scale=sc, cols=8); print(len(names), 'pieces ->', os.path.join(PREVIEW, 'decor2.png'))


def write():
    imgs = {}
    for n in D2: imgs.update(views(n))
    names = sorted(imgs, key=lambda n: (-imgs[n][0].height, n)); W = 1024; x = y = rowh = 0; meta = {}
    for n in names:
        im, tw, th, pad, extra = imgs[n]
        if x + im.width > W: x = 0; y += rowh; rowh = 0
        meta[n] = dict(x=x, y=y, w=im.width, h=im.height, tw=tw, th=th); x += im.width; rowh = max(rowh, im.height)
        if pad: meta[n]['pad'] = pad
        meta[n].update(extra)
    atlas = Image.new('RGBA', (W, y + rowh), (0, 0, 0, 0))
    for n in names: atlas.paste(imgs[n][0], (meta[n]['x'], meta[n]['y']))
    atlas.save(P('assets/buildings/decor2.png')); json.dump(meta, open(P('data/decor2_atlas.json'), 'w'))
    for n in names:
        im = imgs[n][0]; print(report_line(report(im, PAL, 'small' if im.width * im.height <= 400 else 'sprite', n)))
    print(len(D2), 'pieces,', len(names), 'views,', atlas.size)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        sheet_of(sys.argv[2:] or None); sys.exit()
    write()
