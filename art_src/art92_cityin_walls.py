"""0.92.0 (cityin): the back wall of every shop in the city you can walk into, and of the workshops you buy (works), by day and by night:
assets/interior/walls.png and data/walls.json. Each wall is a small solid model the width of its room, drawn from the front with the
fixtures' renderer (art92_cityin_vox.py): its own face (plaster, brick, stone or boards) and its trade on it (the baker's oven and loaves,
the apothecary's drawers and bottles, the smith's forge and racks, the outfitter's rail and mirror, the exchange's cases of cards, the
tavern's fireplace and bar shelves, the guild's banners and crest, the rival's posters and boxes), windows with the day or the night in them,
and wall lamps, lit after dark. Each picture is 72 px tall, its foot on the room's floor line. walls.json keeps each picture's place and,
for the night pictures, where its lamps and fires are ("lamps": [[x, y, kind], ...] in the picture), so the game can light them.
Run from art_src:  python3 art92_cityin_walls.py      (a sheet goes to PREVIEW/cityin_walls.png)
"""
import os, json, random, math
import numpy as np
from art92_cityin_vox import Vox, M, mid, shade, look, PAL, RAMPS, report, report_line, P, PREVIEW, Image

ROOMS = {'bakery': 22, 'apoth': 20, 'smith': 20, 'outfit': 20, 'exchange': 22, 'tavern': 24, 'guild': 22, 'rival': 20, 'works': 18, 'arena': 30}
H = 74                 # model height (the picture keeps the bottom 72 rows: the wall's face and the top of its cap)
WD, OAK, PINE, IRON, BRASS, PAPER = ('wood_dark', 2), ('wood', 3), ('wood_light', 2), ('iron', 3), ('brass', 4), ('ui_paper', 4)


def fire_in(v, x0, x1, y, z0, z1, seed=3):
    """Flames in a fire's mouth: three or four tongues of different heights, each a clean shape, lit yellow at the root, orange above."""
    r = random.Random(seed); n = max(2, (x1 - x0) // 6)
    for i in range(n):
        cx = x0 + (i + .5) * (x1 - x0) / n + r.choice((-1, 0, 1)); hgt = (z1 - z0) * r.choice((.55, .7, .85))
        for z in range(z0, int(z0 + hgt)):
            k = (z - z0) / max(1, hgt); half = max(.5, 2.6 * (1 - k))
            v.box(int(round(cx - half)), y, z, int(round(cx + half)) + 1, y + 1, z + 1, ('fire', 5) if k < .35 else (('fire', 4) if k < .7 else ('fire', 3)), glow=True)


class Wall:
    """One wall being built: the model, the room's width, which variant (day or night), and where its lights are."""
    def __init__(s, tiles, night):
        s.w = tiles * 16 + 8; s.night = night; s.ox = 16 + 4          # model x of the picture's left edge is ox - 4 ... see pic()
        s.v = Vox((s.w + 32 + 15) // 16, 1, H); s.lights = []

    def X(s, px): return px + 16                                         # picture x -> model x

    # ---- the face
    def face(s, kind, ramp=None, dado=None):
        v = s.v; W = v.W
        if kind == 'plaster':
            v.box(0, 0, 0, W, 2, 66, (ramp or 'fur_cream', -2))
            v.box(0, 0, 64, W, 3, 67, (WD[0], 2)); v.box(0, 0, 63, W, 3, 64, (WD[0], 1))                       # the cornice
        elif kind == 'brick':
            v.box(0, 0, 0, W, 2, 66, (ramp or 'clay', 3))
            j = mid(((ramp or 'clay'), 2))
            for k, z in enumerate(range(0, 66, 5)):
                v.m[:, 1, z] = j
                off = 0 if k % 2 == 0 else 6
                for x in range(off, W, 12): v.m[x, 1, z:z + 5] = j
            v.box(0, 0, 63, W, 3, 67, ('wood_dark', 2))
        elif kind == 'stone':
            st = ramp or 'stone'
            v.box(0, 0, 0, W, 2, 66, (st, 3)); j = mid((st, 2)); r = random.Random(7)
            z = 0
            while z < 66:
                hgt = r.choice((7, 8, 9)); v.m[:, 1, z] = j; x = r.randrange(0, 14)
                while x < W: v.m[x, 1, z:z + hgt] = j; x += r.randrange(14, 24)
                z += hgt
            v.box(0, 0, 63, W, 3, 67, ('stone', 2))
        elif kind == 'boards':
            v.box(0, 0, 0, W, 2, 66, (ramp or 'wood', 2))
            for x in range(0, W, 8): v.m[x, 1, 0:66] = mid(((ramp or 'wood'), 1))
            for x in range(4, W, 16): v.m[x:x + 3, 1, 0:66] = mid(((ramp or 'wood'), 3))
            v.box(0, 0, 63, W, 3, 67, ('wood_dark', 2))
        if dado:
            r_, t_ = dado; v.box(0, 0, 0, W, 2, 18, (r_, t_)); v.box(0, 0, 18, W, 3, 20, OAK); v.box(0, 0, 17, W, 3, 18, ('wood', 2))
            for x in range(6, W, 16): v.box(x, 1, 5, x + 10, 2, 15, (r_, max(1, t_ - 1)))               # a sunk panel in every bay
        v.box(0, 0, 0, W, 3, 3, ('wood_dark', 2)); v.box(0, 0, 3, W, 3, 4, ('wood_dark', 3))                         # the skirting

    # ---- things on it
    def window(s, cx, z0=32, w=22, h=22, curtain=None):
        v = s.v; x0 = s.X(cx) - w // 2; x1 = x0 + w
        v.box(x0 - 2, 0, z0 - 2, x1 + 2, 4, z0, ('wood', 4)); v.box(x0 - 1, 0, z0, x1 + 1, 3, z0 + h + 1, ('wood', 3))
        sky = ('crystal_blue', 3) if not s.night else ('cloth_navy', 2)
        v.box(x0 + 1, 1, z0 + 1, x1 - 1, 3, z0 + h - 1, sky, flat=True)
        if not s.night:
            v.box(x0 + 3, 2, z0 + h - 6, x0 + 9, 3, z0 + h - 4, ('crystal_blue', 4), flat=True); v.box(x1 - 8, 2, z0 + 3, x1 - 3, 3, z0 + 5, ('leaf', 3), flat=True)
        else:
            v.box(x1 - 6, 2, z0 + h - 6, x1 - 5, 3, z0 + h - 5, ('light_warm', 2), glow=True)
        v.box((x0 + x1) // 2, 1, z0 + 1, (x0 + x1) // 2 + 1, 3, z0 + h - 1, ('wood', 3)); v.box(x0 + 1, 1, z0 + h // 2, x1 - 1, 3, z0 + h // 2 + 1, ('wood', 3))
        if curtain:
            for cxx in (x0 - 3, x1 - 1): v.box(cxx, 2, z0 - 1, cxx + 4, 5, z0 + h + 2, curtain)
            v.box(x0 - 4, 2, z0 + h + 2, x1 + 4, 4, z0 + h + 4, WD)

    def lamp(s, cx, z=40):
        v = s.v; x = s.X(cx)
        v.box(x - 1, 0, z - 2, x + 1, 4, z, BRASS); v.box(x - 1, 2, z, x + 1, 4, z + 2, BRASS)
        v.cyl(x, 4, 2.6, z + 2, z + 9, ('light_warm', 2) if s.night else ('ice', 4), glow=s.night); v.cyl(x, 4, 3.0, z + 9, z + 11, BRASS)
        if s.night: v.box(x - 1, 4, z + 4, x + 1, 6, z + 7, ('fire', 5), glow=True); s.lights.append((cx, z + 5, 'lamp'))

    def shelf(s, x0, x1, z, items, seed=1, depth=6):
        v = s.v; a, b = s.X(x0), s.X(x1); r = random.Random(seed)
        v.box(a, 0, z - 2, b, depth, z, OAK); v.box(a, 0, z - 4, a + 2, 3, z - 2, OAK); v.box(b - 2, 0, z - 4, b, 3, z - 2, OAK)
        x = a + 2
        while x < b - 3:
            kind = items[r.randrange(len(items))] if isinstance(items, list) else items; w = s.item(kind, x, z, r, depth)
            x += w + r.choice((0, 1, 1, 2))

    def item(s, kind, x, z, r, depth):
        v = s.v; y = 1
        if kind == 'loaf':
            c = r.choice((('wheat', 2), ('wheat', 3), ('leaf_autumn', 3))); v.ell(x + 3, 3, z + 2, 3.2, 2.4, 2.2, c); return 6
        if kind == 'bun':
            v.ell(x + 2, 3, z + 1.5, 2.2, 2, 1.7, ('wheat', 3)); return 4
        if kind == 'bottle':
            c = r.choice((('crystal_pink', 3), ('crystal_blue', 3), ('magic_green', 2), ('crystal_violet', 3), ('cloth_yellow', 3), ('berry', 3)))
            v.cyl(x + 1.5, 3, 1.6, z, z + 5, c); v.cyl(x + 1.5, 3, .8, z + 5, z + 7, c); v.box(x + 1, 2, z + 7, x + 2, 4, z + 8, ('wood_light', 3)); return 3
        if kind == 'jar':
            c = r.choice((('cloth_green', 3), ('cloth_orange', 3), ('cloth_red', 3), ('clay', 4)))
            v.cyl(x + 2, 3, 2.2, z, z + 5, ('ice', 4)); v.cyl(x + 2, 3, 1.6, z, z + 4, c); v.cyl(x + 2, 3, 2.3, z + 5, z + 6, ('wood', 3)); return 5
        if kind == 'cloth':
            c = r.choice((('cloth_red', 3), ('cloth_blue', 3), ('cloth_green', 3), ('cloth_yellow', 3), ('cloth_purple', 3), ('cloth_white', 3)))
            for k in range(r.choice((2, 3))): v.box(x, 1, z + k * 2, x + 7, 5, z + k * 2 + 2, c if k % 2 == 0 else shade(c, 1))
            return 7
        if kind == 'hat':
            c = r.choice((('cloth_brown', 3), ('cloth_navy', 3), ('cloth_red', 2), ('cloth_black', 3)))
            v.cyl(x + 3, 3, 3.2, z, z + 1, c); v.cyl(x + 3, 3, 2.0, z + 1, z + 4, c); v.box(x + 1, 4, z + 1, x + 5, 5, z + 2, ('cloth_yellow', 3)); return 7
        if kind == 'box':
            c = r.choice((('cloth_red', 2), ('cloth_blue', 3), ('cloth_yellow', 3), ('cloth_green', 3), ('cloth_purple', 3)))
            hh = r.choice((5, 6, 7)); v.box(x, 1, z, x + 4, 5, z + hh, c); v.box(x, 4, z + hh - 2, x + 4, 5, z + hh - 1, ('ui_paper', 3), flat=True); return 4
        if kind == 'book':
            c = r.choice((('cloth_red', 2), ('cloth_navy', 3), ('cloth_green', 2), ('leather', 3), ('cloth_purple', 2)))
            hh = r.choice((6, 7, 8)); v.box(x, 1, z, x + 2, 5, z + hh, c); return 2
        if kind == 'mug':
            v.cyl(x + 2, 3, 2.0, z, z + 4, ('cloth_white', 3)); v.box(x + 4, 3, z + 1, x + 5, 4, z + 3, ('cloth_white', 3)); return 6
        if kind == 'wine':
            c = r.choice((('leaf_dark', 3), ('berry', 2), ('cloth_brown', 3)))
            v.cyl(x + 1.5, 3, 1.6, z, z + 6, c); v.cyl(x + 1.5, 3, .8, z + 6, z + 9, c); return 4
        if kind == 'pack':
            c = r.choice((('rarity_rare', 2), ('rarity_epic', 2), ('rarity_mythic', 2), ('berry', 3)))
            v.box(x, 1, z, x + 4, 3, z + 7, ('silver', 3)); v.box(x, 2, z + 2, x + 4, 3, z + 5, c, flat=True); return 5
        return 4

    def pic(s):
        """The picture: the bottom 72 rows, the room's width (+8), cut from the middle of the model (so no outline at its ends)."""
        info = {}; im = s.v.turned(0).render(shadow=False, info=info); top = info['top']
        base = (1 - 0 + H + 1) - top                                                         # the wall's foot (y 1, z 0) in the picture
        im = im.crop((1 + 16, base - 71, 1 + 16 + s.w, base + 1))
        lamps = [[int(cx), int(71 - z), k] for (cx, z, k) in s.lights]
        return im, lamps


# ==================================================================== the walls
def bakery(w):
    """Warm plaster over a tiled dado; the brick bread oven to the right with its fire (0.92.0: off the middle, where the baker stands at the
    counter in front of it), shelves of loaves, copper pans hung up."""
    w.face('plaster', 'fur_cream', dado=('cloth_teal', 3)); v = w.v
    cx = w.X(262); v.box(cx - 22, 0, 0, cx + 22, 8, 44, ('clay', 3))                                      # the oven's brick front, a dome over its mouth
    for k, z in enumerate(range(0, 44, 5)):
        v.m[cx - 22:cx + 22, 7, z] = mid(('clay', 2))
        for x in range(cx - 22 + (0 if k % 2 else 5), cx + 22, 10): v.m[x, 7, z:z + 5] = mid(('clay', 2))
    v.box(cx - 24, 0, 44, cx + 24, 9, 48, ('stone_warm', 3)); v.box(cx - 8, 0, 48, cx + 8, 6, 62, ('clay', 3))     # its stone lintel, the flue going up
    v.cut(cx - 11, 4, 6, cx + 11, 9, 24)
    for z, (a, b) in ((24, (cx - 9, cx + 9)), (25, (cx - 6, cx + 6))): v.cut(a, 4, z, b, 9, z + 1)
    v.box(cx - 11, 3, 6, cx + 11, 4, 25, ('ember', 2), glow=True); v.box(cx - 10, 4, 6, cx + 10, 8, 8, ('ember', 3), glow=True)
    fire_in(v, cx - 10, cx + 10, 4, 8, 23)
    v.box(cx - 13, 0, 4, cx + 13, 10, 6, ('stone_warm', 4))                                                  # the hearth stone
    w.lights.append((262, 14, 'hearth'))
    for (x0, x1) in ((10, 120), (128, 230)):
        w.shelf(x0, x1, 30, ['loaf', 'loaf', 'bun'], seed=x0); w.shelf(x0, x1, 46, ['loaf', 'bun', 'loaf'], seed=x0 + 3)
    for px in (24, 300):
        for k in range(3): v.cyl(w.X(px + k * 8), 3, 3.2, 54, 55, ('copper', 3)); v.box(w.X(px + k * 8), 2, 55, w.X(px + k * 8) + 1, 3, 59, ('copper', 2))
    w.window(60, 52, 20, 10); w.window(180, 52, 20, 10); w.shelf(300, 352, 30, ['bun', 'loaf'], seed=41); w.window(334, 52, 18, 10)      # (1.18.0: two tiles wider)
    w.lamp(124); w.lamp(234)


def apoth(w):
    """Sage-green plaster over a dark dado; a tall cabinet of little drawers in the middle with brass pulls, shelves of coloured bottles
    either side, bunches of herbs hung drying along the top."""
    w.face('plaster', 'cloth_green', dado=('wood_dark', 2)); v = w.v; cx = w.X(164)
    v.box(cx - 24, 0, 0, cx + 24, 7, 56, WD); v.box(cx - 26, 0, 56, cx + 26, 8, 59, OAK)
    for row in range(6):
        for col in range(5):
            x0 = cx - 22 + col * 9; z0 = 4 + row * 8
            v.box(x0, 6, z0, x0 + 8, 7, z0 + 7, ('wood', 3)); v.box(x0 + 3, 7, z0 + 3, x0 + 5, 8, z0 + 4, BRASS)
    for (x0, x1) in ((42, 128), (200, 286)):
        w.shelf(x0, x1, 26, ['bottle', 'bottle', 'jar'], seed=x0); w.shelf(x0, x1, 40, ['jar', 'bottle', 'bottle'], seed=x0 + 5)
    r = random.Random(3)
    for px in list(range(46, 128, 14)) + list(range(206, 286, 14)):                                   # herbs drying on a line
        x = w.X(px); c = r.choice((('leaf', 3), ('leaf_dark', 4), ('straw', 3), ('petal_violet', 3)))
        v.box(x, 3, 58, x + 1, 4, 61, ('straw', 2)); v.ell(x + .5, 3.5, 55.5, 2.2, 1.6, 3.0, c)
    v.box(w.X(40), 2, 61, w.X(288), 3, 62, ('straw', 2))
    w.window(78, 46, 18, 10); w.window(250, 46, 18, 10); w.lamp(120, 44); w.lamp(208, 44)


def smith(w):
    """A smithy's stone wall: the forge to the left under its hood with the fire glowing (0.92.0: off the middle, where the smith stands at
    the counter in front of it), racks of blades and tools, two shields."""
    w.face('stone', 'stone'); v = w.v; cx = w.X(70)
    v.box(cx - 26, 0, 0, cx + 26, 12, 20, ('stone', 3)); v.box(cx - 28, 0, 20, cx + 28, 13, 22, ('stone', 4))        # the hearth and its slab
    v.box(cx - 18, 0, 22, cx + 18, 4, 34, ('coal', 1))                                                          # soot-black stone behind the fire
    v.box(cx - 17, 4, 22, cx + 17, 11, 23, ('ember', 3), glow=True); fire_in(v, cx - 15, cx + 15, 8, 23, 33, seed=5)   # the coals, the fire on them
    for z in range(34, 54):                                                                                    # the hood over it, narrowing to the flue
        k = (z - 34) / 20.0; hw = int(round(28 - 16 * k)); v.box(cx - hw, 0, z, cx + hw, int(round(12 - 7 * k)), z + 1, ('iron', 3))
    v.box(cx - 30, 0, 34, cx + 30, 13, 35, ('iron', 4)); v.box(cx - 12, 0, 54, cx + 12, 5, 64, ('iron', 2))      # the hood's rim, the flue
    w.lights.append((70, 27, 'hearth'))
    for (x0, x1) in ((114, 212), (226, 318)):                                                                   # a rack of blades and tools
        a, b = w.X(x0), w.X(x1); v.box(a, 0, 44, b, 4, 46, OAK); v.box(a, 0, 22, b, 4, 24, OAK)
        for k, x in enumerate(range(a + 4, b - 4, 8)):
            if k % 3 == 2: v.box(x, 2, 26, x + 4, 4, 30, IRON); v.box(x + 1, 2, 30, x + 3, 4, 42, OAK)       # a hammer
            else: v.box(x + 1, 2, 30, x + 3, 4, 46, ('steel', 4)); v.box(x - 1, 2, 28, x + 5, 4, 30, BRASS); v.box(x + 1, 2, 24, x + 3, 4, 28, ('leather', 2))   # a blade, hilt down
    for px, c in ((176, ('cloth_blue', 3)), (262, ('cloth_red', 2))):                                         # two shields
        x = w.X(px); v.ell(x, 4, 52, 6, 2, 7, c); v.ell(x, 4.5, 52, 2, 1.6, 2, BRASS)
    w.window(140, 50, 16, 10); w.window(300, 50, 16, 10); w.lamp(108, 52); w.lamp(219, 52)


def outfit(w):
    """Rose plaster with a white dado; a rail of coats and dresses on the left, a tall gilt mirror, shelves of folded cloth and hats on the right."""
    w.face('plaster', 'cloth_pink', dado=('cloth_white', 3)); v = w.v
    a, b = w.X(12), w.X(130); v.box(a, 2, 48, b, 4, 50, BRASS); v.box(a, 2, 20, a + 2, 4, 50, BRASS); v.box(b - 2, 2, 20, b, 4, 50, BRASS)
    r = random.Random(5)
    for x in range(a + 4, b - 6, 9):                                                                          # coats and dresses on hangers
        c = r.choice((('cloth_blue', 3), ('cloth_red', 3), ('cloth_green', 3), ('cloth_yellow', 3), ('cloth_purple', 3), ('cloth_brown', 3)))
        v.box(x + 3, 3, 46, x + 4, 4, 48, ('iron', 4)); dress = r.random() < 0.5
        for z in range(22 if dress else 28, 46):
            k = (46 - z) / 24.0; hw = 3 + (2.5 * k if dress else 0.5)
            v.box(int(round(x + 3.5 - hw)), 3, z, int(round(x + 3.5 + hw)), 6, z + 1, c)
    cx = w.X(164); v.box(cx - 9, 0, 6, cx + 9, 4, 52, ('gold', 3)); v.box(cx - 7, 1, 8, cx + 7, 5, 50, ('ice', 4), flat=True)
    v.box(cx - 5, 4, 40, cx - 2, 5, 46, ('cloth_white', 4), flat=True)
    w.shelf(196, 318, 26, ['cloth', 'cloth'], seed=7); w.shelf(196, 318, 42, ['hat'], seed=9)
    w.window(104, 54, 16, 8); w.window(250, 54, 16, 8); w.lamp(140, 50); w.lamp(188, 50)


def exchange(w):
    """Cool blue-grey plaster over a walnut dado: glass-fronted cases of cards and boxes along the wall, framed rare cards over them."""
    w.face('plaster', 'cloth_navy', dado=('wood_dark', 2)); v = w.v; r = random.Random(11)
    for x0 in (42, 110, 184, 252):
        a = w.X(x0); b = a + 66; v.box(a, 0, 18, b, 7, 44, WD); v.cut(a + 2, 4, 20, b - 2, 7, 30); v.cut(a + 2, 4, 32, b - 2, 7, 42)
        for z0 in (20, 32):
            x = a + 3
            while x < b - 6: x += w.item('pack' if r.random() < 0.5 else 'box', x, z0, r, 6) + 1
        v.box(a, 6, 30, b, 7, 32, WD)
    cards = [('rarity_rare', 2), ('rarity_epic', 2), ('rarity_mythic', 2), ('berry', 3), ('rarity_uncommon', 2)]
    k = 0
    for px in range(46, w.w - 40, 14):                                   # 0.92.0: a gallery of framed rare cards, frame to frame along the wall
        if any(abs(px - lx) < 9 for lx in (150, 210)): continue          # (the lamps hang between them)
        x = w.X(px); c = cards[k % 5]; k += 1
        v.box(x - 5, 0, 47, x + 5, 3, 61, ('gold', 3)); v.box(x - 4, 2, 48, x + 4, 3, 60, c, flat=True)      # the frame and the card's border
        v.box(x - 3, 2, 52, x + 3, 3, 59, ('ui_paper', 3), flat=True); v.box(x - 2, 2, 53, x + 2, 3, 57, shade(c, 1), flat=True)   # its picture
        v.box(x - 3, 2, 49, x + 3, 3, 51, ('ui_paper', 2), flat=True)                                         # the lines under it
    w.lamp(150, 44); w.lamp(210, 44)


def tavern(w):
    """The Gilded Hand: dark boards, a stone fireplace on the left with its fire, the bar's back shelves of bottles and mugs, barrels, antlers."""
    w.face('boards', 'wood'); v = w.v; cx = w.X(36)
    v.box(cx - 26, 0, 0, cx + 26, 10, 34, ('stone_warm', 3)); v.box(cx - 28, 0, 34, cx + 28, 12, 38, OAK); v.box(cx - 18, 0, 38, cx + 18, 8, 64, ('stone_warm', 3))
    j = mid(('stone_warm', 2))
    for z in range(0, 34, 6): v.m[cx - 26:cx + 26, 9, z] = j
    v.cut(cx - 15, 5, 4, cx + 15, 11, 26); v.box(cx - 15, 4, 4, cx + 15, 5, 26, ('ember', 1), glow=True)
    v.box(cx - 14, 5, 4, cx + 14, 9, 6, ('ember', 3), glow=True); v.box(cx - 10, 6, 6, cx + 10, 8, 8, ('bark', 3))
    fire_in(v, cx - 12, cx + 12, 7, 8, 24, seed=9)
    w.lights.append((36, 14, 'hearth'))
    for (x0, x1) in ((150, 380),):
        w.shelf(x0, x1, 30, ['wine', 'wine', 'mug'], seed=21); w.shelf(x0, x1, 46, ['wine', 'mug', 'wine'], seed=23)
    for k, px in enumerate((96, 116)):                                                                            # barrels on their sides, their ends to us: an iron hoop, the head, the bung
        x = w.X(px); v.ycyl(0, 9, x, 9, 8.8, IRON); v.ycyl(0, 9, x, 9, 7.6, OAK); v.ycyl(8, 9, x, 9, 7.6, ('wood', 4)); v.ycyl(8, 10, x, 9, 1.6, ('bark', 2))
        for z in (5, 9, 13): v.box(x - 7, 8, z, x + 7, 9, z + 1, ('wood', 3))
    x = w.X(106); v.box(x - 3, 0, 50, x + 3, 3, 58, OAK)                                                           # mounted antlers
    for sx in (-1, 1):
        v.rod((x + sx * 2, 3, 56), (x + sx * 9, 4, 62), .7, ('bark_pale', 4)); v.rod((x + sx * 6, 3.5, 59), (x + sx * 6, 4, 64), .6, ('bark_pale', 4))
    w.window(260, 54, 18, 8); w.lamp(80, 46); w.lamp(140, 46); w.lamp(330, 46)


def guild(w):
    """The guild hall: dressed stone, the guild's crest (a gold lion's head on a blue shield) between two long banners, weapon racks, a map board."""
    w.face('stone', 'stone_warm'); v = w.v; cx = w.X(180)
    v.ell(cx, 4, 42, 12, 2, 14, ('cloth_blue', 3)); v.box(cx - 12, 2, 42, cx + 12, 5, 56, ('cloth_blue', 3))       # the shield
    v.ell(cx, 5, 44, 6, 1.6, 6, ('gold', 3)); v.box(cx - 4, 5, 49, cx - 2, 7, 52, ('gold', 3)); v.box(cx + 2, 5, 49, cx + 4, 7, 52, ('gold', 3))   # the lion's head, its ears
    v.box(cx - 3, 6, 43, cx - 1, 7, 45, ('ink', 2), flat=True); v.box(cx + 1, 6, 43, cx + 3, 7, 45, ('ink', 2), flat=True); v.box(cx - 1, 6, 40, cx + 1, 7, 41, ('ink', 2), flat=True)
    for px, c in ((128, ('cloth_red', 2)), (232, ('cloth_red', 2))):                                              # banners
        x = w.X(px); v.box(x - 7, 2, 62, x + 7, 4, 63, BRASS)
        for z in range(22, 62):
            hw = 6 if z > 28 else (6 - (28 - z))
            if hw > 0: v.box(x - hw, 3, z, x + hw, 4, z + 1, c)
        v.box(x - 6, 3, 58, x + 6, 4, 59, ('gold', 3)); v.box(x - 2, 3, 40, x + 2, 4, 50, ('gold', 3))
    a = w.X(16); v.box(a, 0, 26, a + 80, 3, 54, ('wood', 2)); v.box(a + 2, 2, 28, a + 78, 3, 52, ('ui_paper', 3), flat=True)   # a map of the realm
    for (sx, sz, ex, ez, c) in ((8, 34, 30, 44, ('cloth_blue', 3)), (40, 30, 70, 48, ('leaf', 3)), (20, 46, 50, 50, ('clay', 3))):
        v.box(a + sx, 2, sz, a + ex, 3, ez, c, flat=True)
    v.box(a + 52, 2, 38, a + 54, 3, 40, ('cloth_red', 2), flat=True)
    b = w.X(270); v.box(b, 0, 44, b + 70, 4, 46, OAK)
    for k, x in enumerate(range(b + 6, b + 66, 12)): v.box(x, 2, 18, x + 2, 4, 44, ('steel', 4) if k % 2 else OAK); v.box(x - 2, 2, 40, x + 4, 4, 44, ('steel', 4) if k % 2 == 0 else IRON)
    w.lamp(100, 46); w.lamp(260, 46)


def rival(w):
    """The rival's shop: violet plaster, posters of their latest set, shelves of boxed cards, their sign of a crown on a card (no words)."""
    w.face('plaster', 'cloth_purple', dado=('cloth_navy', 2)); v = w.v; r = random.Random(13)
    for (x0, x1) in ((12, 126), (202, 316)):
        w.shelf(x0, x1, 26, ['box', 'pack'], seed=x0); w.shelf(x0, x1, 42, ['pack', 'box'], seed=x0 + 9)
    for k, px in enumerate((30, 70, 110, 218, 258, 298)):
        x = w.X(px); c = [('cloth_yellow', 3), ('cloth_teal', 3), ('cloth_red', 3)][k % 3]
        v.box(x - 7, 0, 50, x + 7, 2, 64, c, flat=True); v.box(x - 4, 1, 54, x + 4, 2, 61, ('rarity_epic', 2), flat=True); v.box(x - 6, 1, 51, x + 6, 2, 53, ('ink', 3), flat=True)
    cx = w.X(164); v.box(cx - 14, 0, 30, cx + 14, 3, 60, ('ui_paper', 4)); v.box(cx - 12, 2, 32, cx + 12, 3, 58, ('cloth_purple', 2), flat=True)
    v.box(cx - 8, 2, 40, cx + 8, 3, 46, ('gold', 3), flat=True)
    for k in range(3): v.box(cx - 8 + k * 7, 2, 46, cx - 6 + k * 7, 3, 51, ('gold', 3), flat=True)
    w.lamp(134, 44); w.lamp(194, 44)


def works(w):
    """A workshop you own: plain boards, high windows, a pipe along the top, a tool rail and a chalk board of the day's work."""
    w.face('boards', 'wood_light'); v = w.v
    v.xcyl(0, v.W, 4, 58, 2.2, ('iron', 3))
    for px in (40, 150, 260): w.window(px, 44, 22, 14)
    a = w.X(86); v.box(a, 0, 26, a + 40, 3, 46, OAK); v.box(a + 2, 2, 28, a + 38, 3, 44, ('slate', 2), flat=True)      # a chalk board: a card drawn on it and the day's batches
    v.box(a + 6, 2, 31, a + 15, 3, 42, ('cloth_white', 2), flat=True); v.box(a + 7, 2, 32, a + 14, 3, 41, ('slate', 2), flat=True); v.box(a + 8, 2, 36, a + 13, 3, 40, ('cloth_white', 2), flat=True)
    v.box(a + 19, 2, 32, a + 36, 3, 33, ('cloth_white', 3), flat=True)                                         # the day's batches, as bars (0.92.0: a tally read as letters)
    for k, hgt in enumerate((4, 7, 5, 9)): v.box(a + 20 + k * 4, 2, 33, a + 22 + k * 4, 3, 33 + hgt, ('cloth_white', 2 + k % 2), flat=True)
    b = w.X(196); v.box(b, 0, 40, b + 40, 3, 42, OAK)
    for k, x in enumerate(range(b + 4, b + 38, 9)): v.box(x, 1, 28, x + 2, 3, 40, OAK if k % 2 else ('iron', 4)); v.box(x - 1, 1, 26, x + 3, 3, 30, ('iron', 3))
    w.lamp(120, 50); w.lamp(230, 50)


def arena(w):
    """1.2.0: the Champions' Hall: pale dressed stone, a gilt cup on a blue shield in the middle, long banners in the two players' colors
    (blue and red, turn about) down the whole wall, and high windows between them."""
    w.face('stone', 'stone_warm'); v = w.v; cx = w.X(244)
    v.ell(cx, 4, 42, 14, 2, 16, ('cloth_blue', 3)); v.box(cx - 14, 2, 42, cx + 14, 5, 58, ('cloth_blue', 3))        # the shield
    v.box(cx - 7, 5, 46, cx + 7, 7, 55, ('gold', 3)); v.box(cx - 5, 5, 42, cx + 5, 7, 46, ('gold', 3)); v.box(cx - 2, 5, 36, cx + 2, 7, 42, ('gold', 2)); v.box(cx - 6, 5, 33, cx + 6, 7, 36, ('gold', 3))   # the cup: bowl, stem, foot
    v.box(cx - 10, 5, 49, cx - 7, 7, 53, ('gold', 2)); v.box(cx + 7, 5, 49, cx + 10, 7, 53, ('gold', 2)); v.box(cx - 6, 6, 53, cx + 6, 7, 54, ('gold', 5), flat=True)
    for k, px in enumerate((40, 112, 184, 304, 376, 448)):                                                     # the banners
        x = w.X(px); c = ('cloth_blue', 3) if k % 2 == 0 else ('cloth_red', 2); v.box(x - 8, 2, 62, x + 8, 4, 63, BRASS)
        for z in range(20, 62):
            hw = 7 if z > 27 else (7 - (27 - z))
            if hw > 0: v.box(x - hw, 3, z, x + hw, 4, z + 1, c)
        v.box(x - 7, 3, 57, x + 7, 4, 58, ('gold', 3)); v.box(x - 2, 3, 38, x + 2, 4, 48, ('gold', 3)); v.box(x - 4, 3, 44, x + 4, 4, 46, ('gold', 3))
    for px in (76, 148, 340, 412): w.window(px, 50, 18, 10)
    w.lamp(76, 40); w.lamp(148, 40); w.lamp(212, 46); w.lamp(276, 46); w.lamp(340, 40); w.lamp(412, 40)


def build(name, night):
    w = Wall(ROOMS[name], night)
    {'bakery': bakery, 'apoth': apoth, 'smith': smith, 'outfit': outfit, 'exchange': exchange, 'tavern': tavern, 'guild': guild, 'rival': rival, 'works': works, 'arena': arena}.get(name, generic)(w)
    return w


FACES = {'bakery': ('plaster', 'fur_cream', ('cloth_teal', 3)), 'apoth': ('plaster', 'cloth_green', ('wood_dark', 2)), 'smith': ('stone', 'stone', None), 'outfit': ('plaster', 'cloth_pink', ('cloth_white', 3)),
         'exchange': ('plaster', 'cloth_navy', ('wood_dark', 2)), 'tavern': ('boards', 'wood', None), 'guild': ('stone', 'stone_warm', None), 'rival': ('plaster', 'cloth_purple', ('cloth_navy', 2))}


def generic(w):
    w.face('plaster', 'fur_cream', dado=('wood_dark', 2)); w.window(60); w.window(w.w - 60); w.lamp(w.w // 2 - 30); w.lamp(w.w // 2 + 30)


def main():
    meta = {}; pics = []; y = 0
    for name in ROOMS:
        for night in (False, True):
            w = build(name, night); im, lamps = w.pic(); key = '%s_%s' % (name, 'night' if night else 'day')
            pics.append((key, im)); meta[key] = {'x': 0, 'y': y, 'w': im.width, 'h': im.height}
            if night: meta[key]['lamps'] = lamps
            y += im.height
    for name, face in FACES.items():                                      # 1.18.0: a plain stretch of each wall, for the corners cut off a room
        w = Wall(8, False); w.face(face[0], face[1], dado=face[2]); im, _ = w.pic(); key = name + '_face'; pics.append((key, im)); meta[key] = {'x': 0, 'y': y, 'w': im.width, 'h': im.height}; y += im.height
    W = max(im.width for _, im in pics); atlas = Image.new('RGBA', (W, y), (0, 0, 0, 0))
    for (k, im) in pics: atlas.paste(im, (0, meta[k]['y']))
    atlas.save(P('assets/interior/walls.png')); json.dump(meta, open(P('data/walls.json'), 'w'))
    look([(k, im) for k, im in pics], os.path.join(PREVIEW, 'cityin_walls.png'), scale=2, cols=2)
    print(len(pics), 'walls', atlas.size)


if __name__ == '__main__':
    main()
