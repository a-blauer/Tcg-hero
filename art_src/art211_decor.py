"""1.10.1: the decorations' third sheet: larger, better pieces for every set, a set of its own for monster hunters (the Monster Museum), and
pieces to stand in for the crates, bales and brooms that were never decorations. Drawn with the art guide's renderer like the two sheets
before it (art92_cityin_decor.py, art93_decor.py) and loaded after them.
   python3 art211_decor.py            writes assets/buildings/decor3.png and data/decor3_atlas.json
   python3 art211_decor.py sheet [names]        a sheet to look at, /tmp/dec3.png"""
import art93_decor as B
from art93_decor import *
from art92_cityin_decor import rug
D2.clear()
TAU_ = 2 * math.pi
G = lambda v: v._grid()
def table(v, cx, cy, r, z, top=OAK, leg=WALNUT, ry=None):
    ry = ry or r * .86; v.cyl(cx, cy, 2.2, 1, z - 2, leg); v.cyl(cx, cy, 4.4, 0, 2, leg); v.cyl(cx, cy, r, z - 2, z, top, ry=ry); v.cyl(cx, cy, r - 1, z - 1, z, lt(top), ry=ry - 1)
def stool(v, cx, cy, col, z=9):
    legs4(v, int(cx - 3), int(cy - 3), int(cx + 3), int(cy + 3), z - 2, WALNUT, 1); v.cyl(cx, cy, 3.8, z - 2, z + 1, col)
def book(v, x, y, z, w, d, h, c): v.box(x, y, z, x + w, y + d, z + h, c); v.box(x + 1, y + d - 1, z, x + w, y + d, z + h, PAPER)
def framed(v, x0, z0, rows, pal, wood=GOLD2):
    w, h = len(rows[0]), len(rows); v.box(x0, 0, z0, x0 + w + 2, 2, z0 + h + 2, wood); v.box(x0 + 1, 0, z0 + 1, x0 + w + 1, 2, z0 + h + 1, PAPER); v.paint('f', x0 + 1, z0 + h, rows, pal)

# ==================================================================== COZY TAVERN
@piece('d_tavern_table', 3, 2, 34)
def _(v):
    stool(v, 6, 17, RED); stool(v, 42, 17, RED); table(v, 24, 16, 12, 14, OAK)
    for x, y, c in ((18, 14, 'rarity_rare'), (22, 18, 'rarity_epic'), (27, 13, 'rarity_mythic'), (31, 18, 'rarity_uncommon')): v.box(x, y, 14, x + 3, y + 4, 15, PAPER); v.box(x + 1, y + 1, 14, x + 2, y + 3, 15, (c, 2), flat=True)
    v.cyl(24, 10, 1.8, 14, 15, BRASS); candle(v, 24, 10, 15, 4)
    for x, y in ((16, 20), (32, 10)): v.box(x, y, 14, x + 3, y + 3, 18, '#a86a2a'); v.box(x, y, 17, x + 3, y + 3, 18, '#f8f0d8')
@piece('d_boar_head', 2, 1, 44, 'wall')
def _(v):
    X, Y, Z = G(v); v._set((np.abs(X - 16) + np.abs(Z - 22) * .8 < 13.5) & (np.abs(X - 16) < 10.5) & (Z > 9) & (Z < 34) & (Y < 2), WALNUT); v._set((np.abs(X - 16) + np.abs(Z - 22) * .8 < 11.5) & (np.abs(X - 16) < 9) & (Z > 11) & (Z < 32) & (Y < 3), OAK)
    f = ('bark', 2); v.ell(16, 5, 24, 7.4, 5, 7.4, f); v.ell(16, 9, 19, 4, 4, 4, f); v.ell(16, 12, 18, 3, 1.6, 2.6, ('cloth_pink', 2))
    for s in (-1, 1):
        v.rod((16 + s * 5, 4, 29), (16 + s * 8, 4, 34), 1.4, ('bark', 1)); v.rod((16 + s * 3, 11, 16), (16 + s * 6, 12, 18), 1, CREAM); v.rod((16 + s * 6, 12, 18), (16 + s * 6, 12, 22), .8, CREAM)
        v.box(16 + s * 4 - 1, 9, 25, 16 + s * 4 + 1, 11, 27, '#1a1418', flat=True); v.box(16 + s * 1.5 - .5, 13, 18, 16 + s * 1.5 + .5, 14, 19, '#5a2a30', flat=True)
    for i, x in enumerate((12, 14, 16, 18, 20)): v.rod((x, 4, 30), (x + (x - 16) * .3, 4, 34 + (2 - abs(i - 2))), .8, LEAF3)
@piece('d_wine_rack', 2, 1, 44)
def _(v):
    v.box(1, 3, 0, 31, 13, 36, WALNUT); v.box(3, 9, 3, 29, 13, 34, DARKW); v.box(0, 2, 36, 32, 14, 38, OAK)
    for r in range(4):
        v.box(3, 9, 3 + r * 8, 29, 13, 4 + r * 8, WALNUT)
        for c in range(4): ycyl(v, 6.5 + c * 6.5, 7 + r * 8, 2.4, 8, 13, [('leaf_dark', 2), ('cloth_red', 1), ('leaf', 2), ('cloth_navy', 2)][(r + c * 3) % 4]); ycyl(v, 6.5 + c * 6.5, 7 + r * 8, 1.0, 12, 14, PALE)
    v.box(6, 6, 38, 9, 9, 43, ('leaf_dark', 2)); v.box(7, 7, 43, 8, 8, 44, PALE); v.cyl(16, 8, 1.6, 38, 39, GLASS); v.cyl(16, 8, .8, 39, 41, GLASS); v.cyl(16, 8, 2, 41, 44, ('cloth_red', 2)); v.box(21, 5, 38, 27, 11, 40, '#e8c060')
# ==================================================================== FOREST GROVE
@piece('d_koi_pond', 3, 2, 34)
def _(v):
    X, Y, Z = G(v); e = np.hypot((X - 24) / 23, (Y - 17) / 14); v._set((e < 1) & (Z < 5), STONE); v._set((e < .82) & (Z < 5) & (Z >= 1), '#2a6a8a'); v.m[(e < .82) & (Z >= 4)] = -1
    for a in range(18):
        t = a * TAU_ / 18; v.ell(24 + math.cos(t) * 21, 17 + math.sin(t) * 12.6, 4, 2.6 + a % 3 * .4, 2.2, 2.4, [STONE, STONE2, '#c4c0b8'][a % 3])
    for x, y, c in ((17, 14, '#f0823a'), (27, 20, '#f4ecd8'), (32, 13, '#e8503a')): v.box(x, y, 3, x + 5, y + 2, 4, c, flat=True); v.box(x - 1, y, 3, x, y + 1, 4, c, flat=True); v.box(x + 4, y, 3, x + 5, y + 1, 4, '#2a2028', flat=True)
    for x, y, r in ((14, 20, 3), (35, 18, 3.4), (22, 11, 2.4)): v.cyl(x, y, r, 3, 4, LEAF2)
    v.ell(35, 18, 5, 1.8, 1.8, 1.6, ('petal_violet', 3)); v.ell(35, 18, 6, .9, .9, 1, ('petal_yellow', 3))
    v.rod((40, 6, 0), (40, 6, 17), 1.3, ('reed', 3)); v.rod((41, 6, 15), (31, 8, 12), 1.1, ('reed', 3)); v.rod((31, 8.5, 11), (31, 9, 4), .6, '#9ad4f0')
    for x, h in ((5, 16), (8, 21), (11, 14)): v.rod((x, 5, 3), (x - 1, 4, h), .7, LEAF); v.ell(x - 1, 4, h, 1.2, 1.2, 2.2, WALNUT)
@piece('d_mushroom_lamp', 1, 1, 40)
def _(v):
    v.cyl(8, 8, 6, 0, 3, '#5a4a34'); v.ell(8, 8, 3, 5.6, 5.6, 1.6, LEAF3)
    for x, y, h, r, c in ((8, 8, 24, 6, ('magic_teal', 2)), (4, 11, 13, 3.4, ('magic_teal', 3)), (12, 11, 10, 2.8, ('magic_teal', 3))):
        v.rod((x, y, 3), (x + .5, y, h - 2), 1.4 if h > 20 else 1, CREAM); X, Y, Z = G(v); v._set((((X - x) / r) ** 2 + ((Y - y) / r) ** 2 + ((Z - h + 1) / (r * .72)) ** 2 <= 1) & (Z >= h - 1), c, glow=True)
        for a in range(4): v.ell(x + math.cos(a * 1.6 + h) * r * .55, y + math.sin(a * 1.6 + h) * r * .55, h - 1 + r * .5, .9, .9, .9, ('petal_white', 4), glow=True)
@piece('d_flower_arch', 3, 1, 50)
def _(v):
    X, Y, Z = G(v)
    for x in (4, 40):
        for y in (4, 10): v.box(x, y, 0, x + 2, y + 2, 30, PALE)
        for z in range(4, 30, 6): v.box(x, 4, z, x + 2, 12, z + 1, PALE)
    arc = (np.abs(np.hypot((X - 23) / 19, (Z - 28) / 17) - 1) < .07) & (Z > 28) & (Y > 4) & (Y < 12); v._set(arc, PALE); r = random.Random(4)
    for i in range(46):
        t = r.uniform(0, 1); 
        if t < .28: x, z = 5 + r.uniform(-1.5, 2), 3 + t / .28 * 26
        elif t > .72: x, z = 41 + r.uniform(-1.5, 2), 3 + (1 - t) / .28 * 26
        else: a = math.pi * (1 - (t - .28) / .44); x, z = 23 + math.cos(a) * 19, 28 + math.sin(a) * 17
        y = r.uniform(5, 12); v.ell(x, y, z, r.uniform(1.8, 3), 2, r.uniform(1.8, 2.8), [LEAF, LEAF2, LEAF3][i % 3])
        if i % 2 == 0: v.ell(x + r.uniform(-1, 1), 12, z + r.uniform(-1, 1), 1.5, 1.3, 1.5, [('petal_red', 3), ('petal_white', 3), ('cloth_pink', 3)][i % 3 if i % 4 else 0])
# ==================================================================== SEASIDE
@piece('d_treasure_chest', 2, 1, 32)
def _(v):
    v.box(3, 4, 0, 29, 14, 9, OAK, seam=('x', 6)); v.box(4, 5, 9, 28, 13, 10, DARKW)
    for x in (3, 15, 27): v.box(x, 4, 0, x + 2, 15, 9, BRASS)
    v.box(3, 4, 8, 29, 14, 9, BRASS); X, Y, Z = G(v); lid = (((Y - 4) / 5) ** 2 + ((Z - 14) / 9) ** 2 <= 1) & (Y < 5) & (X > 3) & (X < 29); v._set(lid, OAK); v.box(3, 2, 9, 29, 5, 21, OAK, seam=('x', 6)); v.box(4, 4, 11, 28, 5, 20, '#7a1e2a')
    for x in (3, 15, 27): v.box(x, 1, 9, x + 2, 5, 22, BRASS)
    r = random.Random(2)
    for i in range(30): v.ell(r.uniform(6, 26), r.uniform(6, 12), 9 + r.uniform(0, 3.4) * (1 - abs(i % 11 - 5) / 9), 1.6, 1.6, 1, [GOLD, '#fff0a0', GOLD2][i % 3], glow=i % 5 == 0)
    v.ell(10, 10, 12, 1.6, 1.6, 1.6, '#e84a6a', glow=True); v.ell(20, 11, 12, 1.5, 1.5, 1.5, '#4ac8e8', glow=True); v.rod((15, 8, 10), (17, 8, 17), 1, GOLD); v.cyl(17, 8, 2.4, 16, 18, GOLD); v.box(14, 14, 3, 18, 15, 7, GOLD)
@piece('d_ship_bottle', 2, 1, 38)
def _(v):
    legs4(v, 3, 3, 29, 13, 15, WALNUT, 2); v.box(2, 2, 15, 30, 14, 17, OAK); v.box(6, 6, 17, 9, 11, 20, WALNUT); v.box(20, 6, 17, 23, 11, 20, WALNUT)
    X, Y, Z = G(v); b = (((X - 14) / 11) ** 2 + ((Y - 8) / 6) ** 2 + ((Z - 26) / 7.5) ** 2 <= 1); v._set(b, '#bfe4f2'); v._set(b & (Z < 23), '#2f7aa8'); v.xcyl(24, 29, 8, 26, 2.2, '#bfe4f2'); v.xcyl(28, 31, 8, 26, 2.2, PALE)
    f = {'h': '#6a3a22', 's': '#f8f4e4', 'r': RED, 'm': '#5a3a26'}
    v.paint('f', 7, 32, ['......r.....', '......m.....', '...ss.ssss..', '..sss.sssss.', '..sss.ssssss', '...ss.sssss.', '......m.....', '.hhhhhhhhhh.', '..hhhhhhhh..'], f)
@piece('d_jelly_lamps', 2, 1, 60, 'over')
def _(v):
    for i, (x, z, c) in enumerate(((7, 38, ('magic_blue', 3)), (17, 32, ('magic_pink', 3)), (26, 40, ('magic_teal', 3)))):
        drop(v, x, 8, z + 6, 60, IRON); X, Y, Z = G(v); v._set((((X - x) / 4.6) ** 2 + ((Y - 8) / 4.6) ** 2 + ((Z - z) / 5.6) ** 2 <= 1) & (Z >= z - 1), c, glow=True)
        for k in range(4): xx = x - 3 + k * 2; v.rod((xx, 8, z - 1), (xx + math.sin(k * 2 + i) * 1.4, 8, z - 7 - k % 2 * 3), .6, c, glow=True)
# ==================================================================== ARCANE LIBRARY
@piece('d_telescope', 2, 2, 46)
def _(v):
    for a in (0.5, 2.6, 4.7): v.rod((16, 16, 20), (16 + math.cos(a) * 11, 16 + math.sin(a) * 9, 0), 1.1, WALNUT)
    v.cyl(16, 16, 2.6, 18, 23, BRASS); v.rod((9, 18, 20), (20, 14, 32), 2.4, BRASS); v.rod((20, 14, 32), (27, 12, 40), 3.4, ('cloth_navy', 3)); v.rod((26, 12.4, 39), (28, 11.6, 41), 3.8, BRASS); v.rod((7, 19, 18), (9, 18, 20), 1.6, IRON); v.rod((12, 15, 27), (18, 13, 34), 1, GOLD)
    book(v, 21, 22, 0, 7, 6, 3, '#6a3a8a'); book(v, 22, 23, 3, 6, 5, 2, '#2f6a8a')
@piece('d_floating_books', 2, 1, 60, 'over')
def _(v):
    for x, z, c, t in ((5, 36, '#8a2f4a', 0), (17, 42, '#2f5a9a', 1), (22, 32, '#3a7a4a', 0)):
        v.box(x, 6, z, x + 8, 11, z + 1, c); v.box(x + 1, 6, z + 1, x + 7, 11, z + 3, PAPER); v.rod((x - 1, 8, z + 3), (x + 3, 8, z + 2), .8, PAPER); v.rod((x + 9, 8, z + 3), (x + 5, 8, z + 2), .8, PAPER)
        for k in range(3): v.ell(x + 1 + k * 3, 12, z - 3 - (k + t) % 2 * 2, .8, .8, .8, ('magic_violet', 4), glow=True)
        drop(v, x + 4, 8, z + 3, 60, ('magic_violet', 2))
@piece('d_rune_circle', 3, 3, 4, 'rug')
def _(v):
    v.cyl(24, 24, 23, 0, 1, '#2a2348', ry=22); X, Y, Z = G(v); d = np.hypot(X - 24, (Y - 24) * 1.04); gl = ('magic_violet', 4)
    for r in (21, 15): v._set((np.abs(d - r) < .7) & (Z < 1), gl, glow=True)
    for q in range(2):                                                # two squares laid across one another
        for k in range(4):
            t0 = q * math.pi / 4 + k * math.pi / 2; t1 = t0 + math.pi / 2; p, e = (24 + math.cos(t0) * 15, 24 + math.sin(t0) * 14.4), (24 + math.cos(t1) * 15, 24 + math.sin(t1) * 14.4)
            for i in range(60): u = i / 59; v.box(p[0] + (e[0] - p[0]) * u, p[1] + (e[1] - p[1]) * u, 0, p[0] + (e[0] - p[0]) * u + 1, p[1] + (e[1] - p[1]) * u + 1, 1, gl, glow=True)
    v._set((d < 4) & (Z < 1), ('magic_blue', 3), glow=True)
    for k in range(10): t = k * math.pi / 5; x, y = 24 + math.cos(t) * 18, 24 + math.sin(t) * 17.3; v.box(x - 1, y - 1, 0, x + 1, y + 1, 1, ('magic_blue', 4), glow=True)
# ==================================================================== CLOCKWORK WORKSHOP
@piece('d_gramophone', 1, 1, 44)
def _(v):
    legs4(v, 3, 4, 13, 13, 12, WALNUT, 2); v.box(2, 3, 12, 14, 14, 18, OAK); v.box(3, 13, 13, 13, 14, 17, WALNUT); v.cyl(8, 9, 4.4, 18, 19, SLATE); v.cyl(8, 9, 1.2, 18, 19, RED); v.rod((13, 6, 18), (12, 6, 25), .9, BRASS)
    for i in range(9): t = i / 8; v.ell(12 - t * 4, 6 + t * 5, 25 + t * 7, 1.2 + t * 4.6, 1.2 + t * 1.6, 1.2 + t * 4.2, BRASS if i < 8 else GOLD)
    v.ell(8, 12.6, 32, 4, 1.4, 3.6, '#7a4a1a')
@piece('d_model_railway', 3, 2, 34)
def _(v):
    legs4(v, 2, 3, 46, 29, 11, WALNUT, 3); v.box(1, 2, 11, 47, 30, 14, OAK); v.box(2, 3, 13, 46, 29, 14, LEAF2); X, Y, Z = G(v); e = np.hypot((X - 24) / 18, (Y - 16) / 9.6); v._set((np.abs(e - 1) < .13) & (Z >= 13) & (Z < 14), '#8a7a64'); v._set((np.abs(e - 1.0) < .05) & (Z >= 14) & (Z < 15), IRON)
    v.ell(34, 10, 14, 9, 7, 10, LEAF); v.ell(30, 9, 14, 6, 5, 7, LEAF3); v.ell(36, 9, 22, 3.6, 3, 2.6, '#f4f4f8'); v.box(39, 12, 14, 43, 17, 19, STONE2); v.box(40, 14, 14, 43, 18, 18, '#241c24')
    for x, c, w in ((12, RED, 6), (19, NAVY, 5), (25, ('leaf', 2), 5)): v.box(x, 24, 15, x + w, 28, 19, c); v.box(x + 1, 24, 14, x + w - 1, 28, 15, IRON); v.box(x + 1, 27, 17, x + w - 1, 28, 18, '#ffe9a0', flat=True)
    v.cyl(13.5, 26, 1, 19, 22, SLATE); v.ell(12, 26, 24, 1.8, 1.6, 1.4, '#e8e4ec'); v.ell(9, 26, 26, 2.2, 1.8, 1.6, '#e8e4ec')
    for x, y in ((8, 16), (20, 14), (24, 18)): v.cyl(x, y, .8, 14, 16, WALNUT); v.ell(x, y, 18, 2, 2, 2.6, LEAF3)
    v.box(14, 12, 14, 19, 16, 17, CREAM); v.box(13, 11, 17, 20, 17, 18, RED)
# ==================================================================== ROYAL COURT
@piece('d_grand_piano', 3, 2, 42)
def _(v):
    b = '#241c28'; hi = '#4a3f52'; X, Y, Z = G(v); body = (X > 3) & (X < 43) & (Y > 4) & (Y < 22) & ~((X > 26) & (Y < 4 + (X - 26) * .55)); v._set(body & (Z >= 13) & (Z < 19), b); v._set(body & (Z >= 18) & (Z < 19), '#7a4a26')
    for x, y in ((6, 19), (39, 19), (20, 6)): v.rod((x, y, 0), (x, y, 13), 1.3, b)
    v.box(4, 21, 13, 34, 27, 16, b); v.box(5, 22, 16, 33, 26, 17, CREAM); [v.box(6 + i * 2, 22, 17, 7 + i * 2, 24, 18, b) for i in range(13) if i % 7 not in (2, 6)]; v.box(4, 20, 16, 34, 22, 20, b); v.box(12, 20, 20, 26, 21, 26, PAPER); [v.box(14, 20, 22 + k, 24, 21, 23 + k, '#8a8690', flat=True) for k in (0, 2)]
    v.rod((36, 14, 19), (36, 9, 30), .7, BRASS); lid = body & (np.abs(Z - (20 + (22 - Y) * 1.0)) < .9); v._set(lid & (Y < 20), hi, flat=True); v.box(12, 28, 0, 14, 30, 8, b); v.box(24, 28, 0, 26, 30, 8, b); v.box(11, 27, 8, 27, 31, 11, VELVET)
@piece('d_marble_bust', 1, 1, 44)
def _(v):
    m = '#ece8e4'; v.box(3, 4, 0, 13, 13, 3, STONE2); v.box(4, 5, 3, 12, 12, 18, STONE); v.box(3, 4, 18, 13, 13, 20, STONE2); v.ell(8, 8.5, 22, 5, 3.4, 4, m); v.cyl(8, 8.5, 1.9, 24, 29, m); v.ell(8, 8.6, 32, 3.8, 3.6, 4.6, m); v.ell(8, 11.8, 31, 1, 1.2, 1.4, m)
    for a in range(7): t = a * math.pi / 6; v.ell(8 + math.cos(t) * 3.6, 8, 33.5 + math.sin(t) * 3.4, 1.5, 2.4, 1.4, '#d4cec8')
    for x in (6, 9): v.box(x, 11, 32, x + 1, 13, 33, '#8a8690', flat=True)
    for a in range(5): t = .3 + a * .62; v.ell(8 + math.cos(t) * 4.6, 9, 33 + math.sin(t) * 4, 1.3, 1, .9, GOLD)
# ==================================================================== HALL OF FAME
@piece('d_giant_card', 2, 1, 52)
def _(v):
    v.box(6, 5, 0, 26, 12, 3, WALNUT); v.rod((16, 4, 2), (16, 6, 18), 1, WALNUT); v.box(3, 7, 3, 29, 9, 45, GOLD2); v.box(4, 8, 4, 28, 9, 44, GOLD); v.box(6, 8, 6, 26, 9, 42, '#2b2536')
    rows = ['ssssssssssssssssss', 'sssssssssssYYsssss', 'ssssssrsssYYYYssss', 'sssssrrrsssYYsssss', 'srsssrrrrsssssssrs', 'srrssrrRrrsssssrrs', 'srrrrrrRRrrrrrrrrs', 'ssrrrrrRRRrrrrrrss', 'sssrrrRRRRrrrrrsss', 'ssssrrrRRRRrrrssss', 'ggsssrrRRRrrrssssg', 'gggggsrrRrrsssgggg', 'GGgggggrrrrggggGGG', 'GGGGgggggggggGGGGG']
    v.paint('f', 7, 38, rows, {'s': '#6a9ad8', 'Y': '#fff0a0', 'r': '#b8304a', 'R': '#f0823a', 'g': LEAF2, 'G': LEAF3}); v.box(6, 8, 21, 26, 9, 24, GOLD); v.box(8, 8, 39, 20, 9, 41, CREAM); v.ell(24, 9, 40, 1.8, 1, 1.8, '#4a8ae8', glow=True)
    for z, w in ((18, 14), (15, 16), (12, 10)): v.box(8, 8, z, 8 + w, 9, z + 1, '#d1c5ad')
    v.ell(8, 9, 8, 1.8, 1, 1.8, '#f08a2a'); v.ell(24, 9, 8, 1.8, 1, 1.8, '#d83a5a')
@piece('d_prize_machine', 2, 1, 50)
def _(v):
    r = '#c02f45'; v.box(4, 2, 0, 28, 14, 14, r); v.box(5, 3, 14, 27, 5, 36, '#8ab0d0'); v.box(5, 5, 14, 27, 13, 15, '#5a78a8')
    for x in (4, 26): v.box(x, 2, 14, x + 2, 14, 36, r)
    v.box(3, 1, 36, 29, 15, 42, r); v.box(5, 14, 37, 27, 15, 41, GOLD, glow=True); v.paint('f', 8, 40, ['r.rrr.rrr.r.rrr.', 'r.r.r.r.r.r.r.r.', 'r.rrr.r.r.r.rrr.'], {'r': r}); r2 = random.Random(6)
    for i in range(16):
        x, y, z = r2.uniform(8, 24), r2.uniform(7, 12), 15 + r2.uniform(0, 5); c = [('cloth_pink', 3), ('petal_yellow', 3), ('leaf', 4), ('cloth_blue', 3), ('cloth_purple', 3)][i % 5]; v.ell(x, y, z, 2.4, 2, 2.2, c); v.box(x - 1, y + 2, z, x, y + 3, z + 1, '#1a1418', flat=True)
    v.rod((17, 8, 36), (17, 8, 28), .7, IRON); [v.rod((17, 8, 28), (17 + s * 2.4, 9, 24), .7, IRON) for s in (-1, 1)]
    v.box(6, 13, 3, 14, 15, 10, '#3a2430'); v.box(18, 13, 8, 26, 15, 11, SLATE); v.rod((20, 15, 11), (20, 15, 14), .7, IRON); v.ell(20, 15, 14, 1.3, 1.2, 1.3, GOLD); v.ell(24, 15, 11, 1.1, 1, 1.1, '#4ae08a', glow=True)
@piece('d_pennants', 3, 1, 40, 'wall')
def _(v):
    v.rod((2, 1, 18), (46, 1, 18), .7, WALNUT)
    for i, c in enumerate((('cloth_red', 2), ('cloth_blue', 2), ('cloth_yellow', 2), ('cloth_green', 2), ('cloth_purple', 2))):
        X, Y, Z = G(v); x0 = 4 + i * 8.4; v._set((X > x0) & (X < x0 + 7) & (Z < 18) & (Z > 4 + np.abs(X - x0 - 3.5) * 1.6) & (Y < 2), c); v.box(x0 + 2, 1, 11, x0 + 5, 2, 14, CREAM, flat=True); v.box(x0 + 3, 1, 10, x0 + 4, 2, 15, CREAM, flat=True)
# ==================================================================== WINTERFEST
@piece('d_ice_sculpture', 2, 1, 46)
def _(v):
    i1, i2 = ('ice', 3), ('ice', 4); v.box(3, 3, 0, 29, 14, 7, '#d8e8f4'); v.box(5, 4, 7, 27, 13, 9, i1); v.ell(17, 8, 15, 9, 4.4, 6, i1); v.rod((9, 8, 16), (7, 8, 28), 2, i2)
    for k in range(6): t = k / 5; v.ell(7 + math.sin(t * 3.1) * 4 + t * 2, 8, 28 + math.sin(t * 2.6) * 7, 1.9, 1.7, 1.9, i2)
    v.rod((10, 8, 28), (13, 9, 26), 1, ('gold', 3))
    for k in range(5): v.rod((18, 6, 17), (22 + k * 1.4, 4 + k * .4, 32 - k * 3.4), 1.5, i2 if k % 2 else i1)
    v.rod((25, 8, 16), (30, 8, 22), 1.3, i2)
    for x, z in ((14, 19), (22, 14), (8, 24)): v.box(x, 12, z, x + 1, 13, z + 2, '#ffffff', glow=True)
@piece('d_snowman', 1, 1, 42)
def _(v):
    s = '#f2f4fa'; v.ell(8, 8.5, 6, 6.6, 5.8, 6.4, s); v.ell(8, 8.5, 16, 5, 4.6, 5, s); v.ell(8, 8.5, 25, 4.2, 4, 4.2, s); v.cyl(8, 8.5, 5, 28, 29, SLATE); v.cyl(8, 8.5, 3.4, 29, 34, SLATE); v.cyl(8, 8.5, 3.6, 29, 31, RED)
    v.cyl(8, 8.5, 4.6, 20, 22, RED); v.box(10, 12, 13, 12, 14, 21, RED); v.rod((8, 12, 25), (9, 15, 24), .9, '#f0823a')
    for x in (6, 9): v.box(x, 12, 26, x + 1, 13, 28, '#1a1418', flat=True)
    for z in (13, 16): v.box(8, 13, z, 9, 14, z + 1, '#1a1418', flat=True)
    v.rod((4, 9, 17), (.5, 10, 13), .7, WALNUT); v.rod((12, 9, 17), (15.5, 10, 14), .7, WALNUT)
@piece('d_stockings', 2, 1, 40, 'wall')
def _(v):
    v.rod((2, 1, 18), (30, 1, 18), .7, WALNUT)
    for i, c in enumerate((('cloth_red', 2), ('cloth_green', 2), ('cloth_red', 2), ('cloth_blue', 2))): x = 4 + i * 7; v.box(x, 0, 8, x + 4, 2, 16, c); v.box(x, 0, 5, x + 6, 2, 9, c); v.box(x - .4, 0, 15, x + 4.4, 3, 18, '#f4f4f8'); v.box(x + 4, 1, 5, x + 6, 2, 8, '#f4f4f8', flat=True)
# ==================================================================== HARVEST
@piece('d_harvest_table', 3, 1, 34)
def _(v):
    legs4(v, 2, 3, 46, 14, 11, WALNUT, 3); v.box(1, 2, 11, 47, 15, 13, OAK); v.box(17, 2, 12, 31, 16, 13, '#c0583a'); v.box(17, 15, 7, 31, 16, 13, '#c0583a')
    v.cyl(8, 8, 4.4, 13, 15, STONE2); v.cyl(8, 8, 4, 15, 17, '#d8923a'); [v.box(5 + k * 2, 5, 17, 6 + k * 2, 12, 18, '#f0c070') for k in range(4)]
    v.ell(24, 8, 17, 5, 4.4, 4.4, '#e8803a'); [v.rod((24 + a, 8, 13.6), (24 + a * .5, 8, 21), .7, '#c05a20') for a in (-3, 3)]; v.rod((24, 8, 21), (25, 8, 23), .8, LEAF3)
    v.xcyl(35, 44, 9, 15, 2.4, '#c8843a'); [v.box(37 + k * 3, 7, 17, 38 + k * 3, 11, 18, '#f0d090') for k in range(3)]; candle(v, 14, 7, 13, 5); candle(v, 34, 6, 13, 5); v.ell(15, 12, 14, 1.4, 1.4, 1.4, RED); v.ell(33, 12, 14, 1.4, 1.4, 1.4, '#8ab03a')
@piece('d_jack_lantern', 1, 1, 26)
def _(v):
    for a in range(6): t = a * math.pi / 3; v.ell(8 + math.cos(t) * 2.6, 8 + math.sin(t) * 2, 7, 4.4, 4.2, 6.6, '#e87a2a' if a % 2 else '#d0641e')
    v.rod((8, 8, 13), (9.5, 8, 17), 1.1, LEAF3); g = {'g': '#ffe070'}
    v.paint('f', 3, 11, ['.gg...gg..', 'ggg...ggg.', '..........', 'g.gg.gg.g.', 'gggggggggg', '.gg.gg.gg.'], g, glow=True)
@piece('d_sunflowers', 1, 1, 40)
def _(v):
    v.cyl(8, 8, 4.4, 0, 9, ('cloth_blue', 2), taper=-.25); v.cyl(8, 8, 4.8, 8, 10, ('cloth_blue', 3)); v.box(4, 11, 4, 12, 13, 5, CREAM)
    for x, y, h, dx in ((6, 7, 27, -2.6), (10, 7, 31, 2), (8, 10, 22, 0)):
        v.rod((x, y, 9), (x + dx, y, h), .8, LEAF); v.ell(x + dx * .6, y + 1, h * .6, 2.2, 1, 1.2, LEAF2); X, Y, Z = G(v); d = np.hypot(X - x - dx, Z - h); v._set((d < 4.4) & (np.abs(Y - y - 1) < 1), '#f4c430'); v._set((d < 2.1) & (np.abs(Y - y - 1.6) < 1), '#5a3420')
@piece('d_apple_tree', 1, 1, 50)
def _(v):
    v.box(2, 3, 0, 14, 14, 9, WOOD, seam=('x', 4)); v.box(3, 4, 8, 13, 13, 9, '#4a3426'); v.rod((8, 8, 8), (8, 8, 24), 1.6, WALNUT); v.rod((8, 8, 19), (4, 8, 26), 1, WALNUT); v.rod((8, 8, 20), (12, 8, 27), 1, WALNUT)
    leafball(v, 8, 8, 32, 7, LEAF, 3, None, 8)
    for x, y, z in ((4, 13, 29), (9, 14, 33), (12, 12, 28), (6, 12, 37), (12, 11, 36)): v.ell(x, y, z, 1.4, 1.4, 1.5, RED)
# ==================================================================== OLD PRINT SHOP
@piece('d_antique_press', 2, 2, 50)
def _(v):
    k = '#2e2a34'; g = BRASS; v.box(3, 8, 0, 8, 25, 4, k); v.box(24, 8, 0, 29, 25, 4, k)
    for x in (4, 24): v.box(x, 13, 0, x + 4, 19, 36, k); v.box(x, 18, 8, x + 4, 19, 30, IRON)
    v.box(3, 12, 34, 29, 20, 39, k); v.ell(16, 16, 40, 8, 4, 4.4, k); v.box(10, 19, 35, 22, 20, 38, g); v.ell(16, 16, 45, 2.4, 2, 2.4, g); v.cyl(16, 16, 2, 22, 34, IRON); v.box(9, 11, 20, 23, 21, 23, k)
    v.box(8, 5, 11, 24, 28, 14, WALNUT); v.box(9, 6, 14, 23, 24, 15, STEEL); v.box(11, 9, 15, 21, 22, 16, PAPER); v.paint('t', 12, 11, ['rr.bb.gg', 'rr.bb.gg', 'rr.bb.gg'], {'r': ('rarity_mythic', 2), 'b': ('rarity_rare', 2), 'g': ('rarity_uncommon', 2)})
    v.rod((18, 19, 29), (30, 22, 27), 1, IRON); v.ell(30, 22, 27, 1.7, 1.7, 1.7, RED)
@piece('d_card_tower', 1, 1, 46)
def _(v):
    legs4(v, 2, 3, 14, 13, 13, WALNUT, 2); v.box(1, 2, 13, 15, 14, 15, OAK); cs = (('rarity_rare', 2), ('rarity_mythic', 2), ('rarity_epic', 2), ('rarity_uncommon', 2)); n = 0
    for lv in range(4):
        z = 15 + lv * 7; m = 3 - lv if lv < 3 else 0
        for i in range(max(1, m)):
            x = 8 - m * 2.4 + i * 4.8 if m else 5.6
            for s in (0, 1): v.rod((x + s * 4.4, 8, z), (x + 2.2, 8, z + 6), .75, CREAM if s else cs[n % 4]); n += 1
            for y in (6, 10): [v.rod((x + s * 4.4, y, z), (x + 2.2, y, z + 6), .75, CREAM if s else cs[n % 4]) for s in (0, 1)]
        v.box(8 - max(1, m) * 2.4, 6, z + 6, 8 + max(1, m) * 2.4, 11, z + 7, CREAM)
@piece('d_type_case', 2, 1, 40, 'wall')
def _(v):
    v.box(2, 0, 4, 30, 3, 20, WALNUT); v.box(3, 2, 5, 29, 3, 19, DARKW); r = random.Random(1)
    for c in range(6):
        for q in range(3): x, z = 4 + c * 4.3, 6 + q * 4.5; v.box(x, 1, z, x + 3.4, 3, z + 3.4, [STEEL, '#b8c4cc', '#8a96a4'][(c + q) % 3]); v.box(x + 1, 2, z + 1, x + 2, 3, z + 3, '#2a2634', flat=True); v.box(x + 1 + (c + q) % 2, 2, z + 1, x + 3, 3, z + 2, '#2a2634', flat=True)
@piece('d_ink_shelf', 2, 1, 40, 'wall')
def _(v):
    v.box(1, 0, 6, 31, 5, 8, OAK); v.box(3, 0, 4, 5, 3, 6, WALNUT); v.box(27, 0, 4, 29, 3, 6, WALNUT)
    for i, c in enumerate(('#2fb8d8', '#d83a8a', '#f0c830', '#2a2634', '#4aa85a')): x = 5 + i * 5.5; v.cyl(x, 2.6, 2.3, 8, 13, c); v.cyl(x, 2.6, 1.3, 13, 15, GLASS); v.cyl(x, 2.6, 1.5, 15, 17, PALE); v.box(x - 1, 4, 9, x + 1, 5, 12, PAPER, flat=True)
@piece('d_drying_line', 3, 1, 60, 'over')
def _(v):
    wire(v, 2, 46, 8, 50, 5, .5, ('cloth_brown', 3))
    for i, c in enumerate(('rarity_rare', 'rarity_mythic', 'rarity_epic', 'rarity_uncommon', 'rarity_rare')):
        x = 6 + i * 8; z = 47 - 5 * (1 - ((x + 2 - 24) / 22) ** 2) + 2; v.box(x, 8, z - 9, x + 6, 9, z, PAPER); v.box(x + 1, 8, z - 6, x + 5, 9, z - 1, (c, 2), flat=True); v.box(x + 2, 7, z - 1, x + 4, 10, z + 2, WOOD)
# ==================================================================== MONSTER MUSEUM
@piece('d_dragon_skull', 3, 1, 46, 'wall')
def _(v):
    b = ('fur_cream', 3); dkb = ('fur_cream', 1); X, Y, Z = G(v); v._set((np.hypot((X - 24) / 15, (Z - 21) / 14) < 1) & (Y < 2), WALNUT); v.ell(24, 5, 25, 9, 5, 7.4, b); v.ell(24, 9, 17, 5.6, 5, 5, b); v.ell(24, 12, 12, 4.4, 3.4, 3, b)
    for s in (-1, 1):
        v.ell(24 + s * 4.6, 9, 24, 2.6, 2, 2.2, '#241a22'); v.ell(24 + s * 1.9, 14, 14, 1, 1, 1.1, '#241a22'); v.rod((24 + s * 7, 4, 29), (24 + s * 14, 4, 36), 2, ('bark_pale', 2)); v.rod((24 + s * 14, 4, 36), (24 + s * 20, 4, 35), 1.5, ('bark_pale', 2)); v.rod((24 + s * 20, 4, 35), (24 + s * 22.5, 4, 40), 1, b)
        v.rod((24 + s * 8, 5, 22), (24 + s * 13, 4, 18), 1.4, b)
        for k in range(3): v.rod((24 + s * (1 + k * 1.5), 13 - k * 1.6, 11), (24 + s * (1 + k * 1.5), 13 - k * 1.6, 7), .7, '#ffffff')
        v.ell(24 + s * 4.6, 10, 24, .9, .9, .9, ('ember', 3), glow=True)
@piece('d_slime_lamp', 1, 1, 36)
def _(v):
    v.cyl(8, 8, 5.4, 0, 3, WALNUT); v.cyl(8, 8, 5.8, 3, 5, BRASS); v.cyl(8, 8, 5, 5, 25, '#8ae88a', glow=True); v.ell(8, 8, 25, 5, 5, 3.4, '#c8f8c0', glow=True); v.cyl(8, 8, 2.6, 28, 31, BRASS)
    for x, z, r in ((6, 10, 2.2), (10, 15, 1.7), (7, 20, 1.5)): v.ell(x, 12, z, r, 1.6, r, '#3aa85a', glow=True)
    for x in (5, 9): v.box(x, 13, 16, x + 1, 14, 18, '#1a3a22', flat=True)
    v.box(6, 13, 14, 9, 14, 15, '#1a3a22', flat=True)
@piece('d_geode', 2, 1, 36)
def _(v):
    v.box(5, 4, 0, 27, 13, 4, WALNUT); v.ell(16, 6, 17, 12, 6.4, 13.6, '#5a5466'); X, Y, Z = G(v); d = np.hypot((X - 16) / 9.4, (Z - 17) / 11); v.m[(d < 1) & (Y > 8)] = -1; v._set((d < 1) & (Y > 6) & (Y < 8), ('crystal_violet', 1)); v._set((np.abs(d - 1.06) < .09) & (Y > 7) & (Y < 11), '#d8d0e0'); r = random.Random(3)
    for i in range(24): a, q = r.uniform(0, 6.28), r.uniform(.2, .95); x, z = 16 + math.cos(a) * 9 * q, 17 + math.sin(a) * 10.6 * q; v.rod((x, 7, z), (x - (x - 16) * .3, 11, z - (z - 17) * .3), 1.1, [('crystal_violet', 3), ('crystal_violet', 4), ('crystal_pink', 3)][i % 3], glow=True)
@piece('d_fossil', 2, 1, 40, 'wall')
def _(v):
    v.box(3, 0, 3, 29, 3, 20, STONE2); v.box(4, 2, 4, 28, 3, 19, '#c4b49a'); X, Y, Z = G(v); r = np.hypot(X - 15, Z - 11.5); a = np.arctan2(Z - 11.5, X - 15); s = (r / 2.5 - a / (2 * math.pi)) % 1; v._set((r < 7.2) & (s < .42) & (Y >= 2) & (Y < 4), '#6a5240'); v.rod((23, 3, 6), (26, 3, 17), .7, '#6a5240'); [v.rod((22.4 + k * .6, 3, 8 + k * 3), (26 + k * .4, 3, 7 + k * 3), .6, '#6a5240') for k in range(3)]
@piece('d_dragon_egg', 1, 1, 40)
def _(v):
    v.box(3, 4, 0, 13, 13, 3, WALNUT); v.cyl(8, 8.5, 2.4, 3, 13, WALNUT); v.cyl(8, 8.5, 5.4, 13, 15, BRASS)
    for a in range(9): t = a * .7; v.rod((8 + math.cos(t) * 5, 8.5 + math.sin(t) * 5, 15), (8 + math.cos(t + 1) * 5, 8.5 + math.sin(t + 1) * 5, 17), 1, PALE)
    X, Y, Z = G(v); e = ((X - 8) / 4.8) ** 2 + ((Y - 8.5) / 4.6) ** 2 + ((Z - 23.5) / (7.6 + 0 * Z)) ** 2 <= 1; v._set(e, ('ember', 2), nrm=((X - 8) / 23, (Y - 8.5) / 21, (Z - 23.5) / 57)); sc = ((np.floor(Z / 3) % 2 * 1.5 + X) % 3 < 1.1) & (Z % 3 < 1.2); v._set(e & sc, ('fire', 3)); v.ell(6, 12.4, 27, 1.2, 1, 1.4, ('fire', 4), glow=True)
@piece('d_skeleton', 4, 2, 52)
def _(v):
    b = ('fur_cream', 3); s = ('fur_cream', 2); v.box(2, 7, 0, 62, 27, 4, WALNUT); v.box(3, 8, 3, 61, 26, 4, OAK); v.box(22, 26, 1, 42, 28, 4, BRASS)
    pts = [(6, 17, 24), (14, 17, 22), (22, 17, 26), (31, 17, 28), (40, 17, 28), (47, 17, 33), (51, 17, 39)]
    for p, q in zip(pts, pts[1:]): v.rod(p, q, 1.6, b)
    for i in range(12): t = i / 11; x = 8 + t * 40; z = 24 + 5 * math.sin(t * 2.2) + (4 if t > .85 else 0); v.rod((x, 17, z), (x - 1, 17, z + 3.4), .8, b)
    for i in range(6):
        x = 24 + i * 3.2; h = 11 - abs(i - 2.6) * 1.1
        for y in (12, 22): v.rod((x, 17, 27), (x + .6, y, 24), .8, b); v.rod((x + .6, y, 24), (x + 1, y + (2 if y < 17 else -2), 26 - h), .8, s if y < 17 else b)
    for x, y in ((20, 13), (20, 21), (41, 13), (41, 21)): v.rod((x, 17 + (y - 17) * .4, 26), (x - 2, y, 15), 1.2, b); v.rod((x - 2, y, 15), (x + 1, y, 5), 1, b); v.rod((x - 1, y, 5), (x + 3, y + 1, 4.6), 1, b)
    v.ell(54, 17, 41, 5, 3.6, 4, b); v.rod((56, 17, 39), (62, 17, 36), 2, b); v.rod((54, 17, 36), (61, 17, 32.6), 1.2, b); [v.rod((57 + k * 1.8, 19, 36), (57 + k * 1.8, 19, 34), .6, '#ffffff') for k in range(3)]; v.box(54, 19, 41, 57, 21, 44, '#241a22', flat=True); [v.rod((51, y, 44), (46, y, 49), 1, s) for y in (15, 19)]
    v.rod((31, 17, 4), (31, 17, 27), .7, IRON); v.rod((12, 17, 4), (12, 17, 22), .7, IRON)
@piece('d_beast_rug', 3, 2, 4, 'rug')
def _(v):
    X, Y, Z = G(v); v._set((np.hypot((X - 24) / 22, (Y - 16) / 13.6) < 1) & (Z < 1), ('leaf_dark', 2)); v._set((np.hypot((X - 24) / 20, (Y - 16) / 12) < 1) & (Z < 1), ('leaf', 2)); v._set((np.hypot((X - 24) / 7, (Y - 19) / 4.6) < 1) & (Z < 1), CREAM)
    for x, y in ((14, 14), (20, 9.6), (28, 9.6), (34, 14)): v._set((np.hypot((X - x) / 2.8, (Y - y) / 2.6) < 1) & (Z < 1), CREAM)
@piece('d_paper_dragon', 4, 1, 60, 'over')
def _(v):
    c, g = ('cloth_red', 2), GOLD
    for i in range(20):
        t = i / 19; x = 7 + t * 48; z = 40 + math.sin(t * 9) * 4; v.ell(x, 8, z, 3.6 - t * .0, 3.4, 3.6, c if i % 3 else g, glow=i % 3 == 0)
        if i % 2 == 0: v.rod((x, 8, z + 3), (x + 1, 8, z + 6), .9, g)
    v.ell(58, 8, 44, 5, 4.4, 4.4, c); v.box(60, 5, 40, 64, 12, 43, c); v.ell(59, 12, 46, 1.4, 1.2, 1.4, '#fff8d0', glow=True); v.rod((56, 8, 48), (52, 8, 53), 1, g); v.rod((62, 11, 42), (58, 12, 37), .8, g); [v.rod((6, 8, 41), (1, 8, 41 + k * 4), 1, g) for k in (-1, 0, 1)]
    for x in (14, 34, 54): drop(v, x, 8, 47, 60, IRON)
@piece('d_plush_shelf', 2, 1, 40, 'wall')
def _(v):
    v.box(1, 0, 5, 31, 6, 7, OAK); v.box(3, 0, 3, 5, 3, 5, WALNUT); v.box(27, 0, 3, 29, 3, 5, WALNUT)
    for x, c, e in ((6, ('leaf', 4), 0), (13, ('cloth_orange', 3), 1), (20, ('cloth_purple', 3), 2), (27, ('cloth_blue', 3), 1)):
        v.ell(x, 3, 11, 3, 2.6, 4, c)
        if e == 1: [v.rod((x + s * 1.8, 3, 14), (x + s * 2.4, 3, 18), .9, c) for s in (-1, 1)]
        if e == 2: [v.ell(x + s * 2.4, 3, 15, 1.4, 1.2, 1.4, c) for s in (-1, 1)]
        for s in (-1.4, 1): v.box(x + s, 5, 12, x + s + 1, 6, 13, '#1a1418', flat=True)
        v.ell(x, 5, 9, 1.5, .9, 1.4, CREAM)
# ==================================================================== pieces of no set
@piece('d_chess_table', 2, 1, 32)
def _(v):
    v.cyl(16, 8, 2, 1, 14, WALNUT); v.cyl(16, 8, 5, 0, 2, WALNUT); v.box(8, 1, 14, 24, 15, 16, OAK); [v.box(10 + a * 2, 3 + b * 2, 15, 12 + a * 2, 5 + b * 2, 16, CREAM if (a + b) % 2 else '#3a2a34') for a in range(6) for b in range(5)]
    for x, y, h, c in ((11, 4, 4, '#3a2a34'), (13, 6, 3, '#3a2a34'), (11, 9, 6, '#3a2a34'), (21, 5, 6, CREAM), (19, 9, 3, CREAM), (21, 12, 4, CREAM)): v.cyl(x, y, 1.1, 16, 16 + h, c); v.ell(x, y, 16 + h, 1, 1, 1, c)
    for x, c in ((3, RED), (29, NAVY)): stool(v, x, 8, c, 9)
@piece('d_beanbag', 1, 1, 24)
def _(v): c = ('cloth_teal', 2); v.ell(8, 8.5, 5, 7.4, 6.6, 5.4, c); v.ell(8, 5.4, 11, 6, 3.6, 5.6, c); v.ell(8, 10, 8.4, 4.6, 3.6, 1.6, ('cloth_teal', 3)); v.ell(8, 4.4, 16.4, 1.4, 1.2, 1.2, ('cloth_teal', 1))
P4 = {'s': '#8ac8f0', 'S': '#c8e8f8', 'y': '#fff0a0', 'g': '#5aa84a', 'G': '#2f7a3a', 'w': '#f8f8fc', 'b': '#3a7ab8', 'B': '#2a5a8a', 'd': '#e0b060', 'D': '#b87a3a', 'r': '#c05a3a', 'm': '#8a86a0', 'M': '#5a5670', 'o': '#f0a050', 'k': '#4a3426'}
def scene(name, rows):
    @piece(name, 2, 1, 40, 'wall')
    def _(v): framed(v, 4, 4, rows, P4)
scene('d_paint_green', ['ssssssssssssssssyyss', 'ssSSSssssssssssyyyys', 'sSSSSSssssSSssssyyss', 'ssssssssGGsssssssGGs', 'sssGGssGGGGsssssGGGG', 'gggGGGgGGGGggggggGGG', 'ggggggggkkgggggggkkg', 'gggggSSgggggrggggggg', 'ggggSbbSggggggggrggg', 'gggSbbbbSSgggrgggggg', 'ggSbbbbbbbSSgggggggg', 'gSbbbbbbbbbbSSgggggg'])
scene('d_paint_tide', ['ooooooooooooooooooso', 'oooooooyyyyooooooooo', 'ooooooyyyyyyoooossss', 'ssssssyyyyyyssssssss', 'bbbbbyyyyyyyybbbbbbb', 'bBbbbbbyyyybbbbbwbbb', 'bbbbBbbbyybbbbbwwwbb', 'bbbbbbbbyybbbbkkkkkb', 'dbbbBbbbybbbbbbbbbbb', 'dddbbbbbbbbbbBbbbbbd', 'ddddddbbbbbbbbbbdddd', 'dddddddddbbbdddddddd'])
scene('d_paint_dry', ['ssssssssssssssssssss', 'sssyysssssssssssssss', 'ssyyyysssssssrrrssss', 'sssyyssssssssrrrrrss', 'ssssssrrrssssrrrrrss', 'dddddrrrrrdddrrrrrrd', 'ddddddDDDddddddDDDdd', 'dDDddddddddGdddddddd', 'dddddddGddGGGddddDDd', 'ddddddGGGddGdddddddd', 'DDddddddGddddddddddd', 'DDDDDdddddddDDDDdddd'])
scene('d_paint_high', ['MMMMMMyMMMMMMMMMyMMM', 'MMMMMMMMMMwMMMMMMMMM', 'MyMMMMMMMwwwMMMMMMMM', 'MMMMMwMMwwwwwMMMwMMM', 'MMMMwwwmwwwwwwMwwwMM', 'MMMmwwwwmmwwmmmwwwmM', 'MMmmmwmmmmmmmmmmwmmm', 'mmmmmmmmmmmmmmmmmmmm', 'wwwGwwwwwwwwwwwGwwww', 'wwGGGwwwGwwwwwGGGwww', 'wGGGGGwGGGwwwGGGGGww', 'wwwkwwwwkwwwwwwkwwww'])
@piece('d_stained_glass', 2, 1, 46, 'wall')
def _(v):
    X, Y, Z = G(v); o = (np.abs(X - 16) < 11) & (Z > 5) & ((Z < 28) | (np.hypot((X - 16) / 11, (Z - 28) / 12) < 1)); i = (np.abs(X - 16) < 9.4) & (Z > 7) & ((Z < 28) | (np.hypot((X - 16) / 9.4, (Z - 28) / 10.4) < 1)); v._set(o & (Y < 3), STONE2); cols = ['#e84a6a', '#4a8ae8', '#f0c040', '#4ab86a', '#9a6ae0', '#f08a3a']
    a = np.arctan2(Z - 24, X - 16); r = np.hypot(X - 16, Z - 24)
    for k in range(6): v._set(i & (Y >= 1) & (Y < 3) & (np.floor((a + math.pi) / (math.pi / 3)).astype(int) % 6 == k), cols[k], glow=True)
    v._set(i & (Y >= 1) & (Y < 3) & (r < 4.6), '#fff0a0', glow=True); lead = i & (Y >= 2) & (Y < 3) & ((np.abs(r - 5) < .55) | (np.abs(r - 11) < .5) | ((np.abs(np.sin(a * 3)) * r < .6) & (r > 5))); v._set(lead, '#2a2634', flat=True)
@piece('d_big_rug', 4, 3, 4, 'rug')
def _(v):
    rug(v, 2, 3, 62, 45, ('cloth_red', 1), ('cloth_navy', 2), None, False, CREAM); v.box(7, 8, 0, 57, 40, 1, ('cloth_navy', 3)); v.box(9, 10, 0, 55, 38, 1, ('cloth_red', 2)); X, Y, Z = G(v); d = np.abs(X - 32) / 17 + np.abs(Y - 24) / 11
    v._set((d < 1) & (Z < 1), ('gold', 2)); v._set((d < .86) & (Z < 1), ('cloth_navy', 2)); v._set((d < .5) & (Z < 1), ('gold', 3)); v._set((d < .32) & (Z < 1), ('cloth_red', 2)); [v._set((np.abs(X - x) + np.abs(Y - y) < 3.4) & (Z < 1), ('gold', 3)) for x in (14, 50) for y in (15, 33)]
@piece('d_cactus', 1, 1, 34)
def _(v):
    pot(v, 8, 8, 4.8, 8, '#c86a3a'); c = ('leaf', 2); v.cyl(8, 8, 3, 8, 24, c); v.ell(8, 8, 24, 3, 3, 3, c); v.rod((8, 8, 14), (13, 8, 15), 1.5, c); v.rod((13, 8, 15), (13, 8, 21), 1.5, c); v.rod((8, 8, 11), (3, 8, 12), 1.4, c); v.rod((3, 8, 12), (3, 8, 17), 1.4, c); [v.box(x, 10, z, x + 1, 12, z + 1, CREAM, flat=True) for x, z in ((6, 12), (9, 15), (7, 19), (9, 22))]; v.ell(8, 9, 27, 1.8, 1.6, 1.4, ('petal_red', 3))
@piece('d_palm', 1, 1, 52)
def _(v):
    v.cyl(8, 8, 5.4, 0, 10, ('ui_slate', 3), taper=-.2); v.cyl(8, 8, 4.6, 9, 10, '#4a3426'); v.rod((8, 8, 9), (8.6, 8, 28), 1.3, WOOD); [v.box(7, 7, z, 10, 10, z + 1, WALNUT) for z in range(12, 28, 4)]
    for k in range(9):
        a = k * TAU_ / 9 + .2; L = 7
        for i in range(8): t = i / 7; v.ell(8.6 + math.cos(a) * L * t, 8 + math.sin(a) * L * t * .9, 29 + 9 * t - 11 * t * t + (3 if k % 2 else 0), 1.3, 1.3, .9, [LEAF, LEAF2, LEAF3][k % 3])
# ==================================================================== outside, and in the window
@piece('d_cafe_table', 2, 1, 46, 'street')
def _(v):
    table(v, 16, 8, 6.4, 13, STONE, IRON); v.rod((16, 8, 13), (16, 8, 30), .8, WALNUT); X, Y, Z = G(v); a = np.arctan2(Y - 8, X - 16); cone = (np.hypot((X - 16) / 15, (Y - 8) / 8) < (40 - Z) / 11) & (Z >= 29) & (Z < 40); v._set(cone, CREAM); v._set(cone & (np.floor((a + math.pi) / (math.pi / 4)).astype(int) % 2 == 0), RED); v.ell(16, 8, 40, 1.2, 1.2, 1.4, GOLD)
    stool(v, 4, 9, WALNUT, 9); stool(v, 28, 9, WALNUT, 9); v.cyl(13, 10, 1.2, 13, 16, CREAM); v.cyl(19, 10, 1.6, 13, 14, PAPER)
@piece('d_light_tree', 1, 1, 52, 'street')
def _(v):
    v.cyl(8, 8, 5, 0, 8, ('ui_slate', 2)); v.rod((8, 8, 8), (8, 8, 22), 1.3, WALNUT); leafball(v, 8, 8, 30, 6.4, LEAF, 5, None, 8); r = random.Random(8)
    for i in range(12): t = i * .9; v.ell(8 + math.cos(t) * 5.6, 8 + abs(math.sin(t)) * 6, 24 + i * 1.1, 1, 1, 1, FLAME, glow=True)
@piece('d_stone_guardian', 1, 1, 42, 'street')
def _(v):
    s, k = STONE, STONE2; v.box(2, 3, 0, 14, 14, 9, k); v.box(1, 2, 9, 15, 15, 11, s); v.ell(8, 8, 17, 4.6, 4.4, 6.4, s); v.ell(8, 10, 27, 4, 4, 3.8, s); v.ell(8, 13, 25.6, 2.2, 1.8, 1.6, s); [v.rod((8 + q * 3, 12, 11), (8 + q * 3, 11, 18), 1.4, s) for q in (-1, 1)]; [v.rod((8 + q * 2.6, 9, 29), (8 + q * 4.4, 8, 34), 1, k) for q in (-1, 1)]
    for q in (-1, 1):
        [v.rod((8 + q * 3, 6, 21), (8 + q * (6.4 - i * .8), 4, 31 - i * 4), 1.1, k) for i in range(3)]; v.box(8 + q * 2 - .5, 13, 27, 8 + q * 2 + .5, 14, 29, ('magic_blue', 4), glow=True)
@pane_pic('d_win_plush')
def _(v):
    v.box(2, 6, 0, 44, 10, 1, ('wood', 3))
    for i, c in enumerate((('leaf', 4), ('cloth_orange', 3), ('cloth_pink', 3), ('cloth_blue', 3), ('petal_yellow', 3))):
        x = 6 + i * 8; v.ell(x, 8, 4.6, 3, 2, 3.8, c); [v.rod((x + s * 1.8, 8, 7), (x + s * 2.4, 8, 10), .8, c) for s in (-1, 1)] if i % 2 else [v.ell(x + s * 2, 8, 8, 1.3, 1, 1.3, c) for s in (-1, 1)]
        [v.box(x + s, 9, 5, x + s + 1, 10, 6, '#1a1418', flat=True) for s in (-1.4, .8)]
B.LIGHT_KIND.update({'d_mushroom_lamp': 'glowshroom', 'd_jelly_lamps': 'magic', 'd_slime_lamp': 'glowshroom', 'd_geode': 'magic', 'd_jack_lantern': 'candle', 'd_stained_glass': 'magic', 'd_light_tree': 'candle', 'd_harvest_table': 'candle', 'd_tavern_table': 'candle', 'd_rune_circle': 'magic', 'd_prize_machine': 'candle', 'd_paper_dragon': 'candle'})
def save():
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
    atlas.save(P('assets/buildings/decor3.png')); json.dump(meta, open(P('data/decor3_atlas.json'), 'w')); print(len(D2), 'pieces', len(names), 'views', atlas.size)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        only = sys.argv[2:]; its = []
        for n in D2:
            if only and n not in only: continue
            vs = views(n); its += [(k, vs[k][0]) for k in sorted(vs)][: 4 if only else 1]
        S = 3; W = 1500; x = y = row = 0; im = Image.new('RGB', (W, 3000), (122, 92, 70))
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        for k, q in its:
            q = q.resize((q.width * S, q.height * S), 0); w = max(q.width, 70)
            if x + w > W: x = 0; y += row + 14; row = 0
            im.paste(q, (x, y), q); d.text((x, y + q.height), k.replace('d_', ''), fill=(255, 240, 200)); x += w + 8; row = max(row, q.height)
        im.crop((0, 0, W, y + row + 14)).save('/tmp/dec3.png'); print(len(its), y + row)
    else: save()
