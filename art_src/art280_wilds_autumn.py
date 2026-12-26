"""1.18.0: Emberleaf Vale's small places: see art280_wilds_a.py."""
from art280_wilds_a import *
zone('autumn')
D_, W_, L_ = ('wood', 2), ('wood', 3), ('wood_light', 3)


# ------------------------------------------------------------------ the Straw Band
def strawman(coat, hat, hatband, arms, flip=False, lean=0):
    """A scarecrow, 34 by 50, its foot at the bottom: a sack head with a stitched smile, a coat too big for it, straw at the cuffs. arms: ((elbow, hand), (elbow, hand))."""
    p = Pic(34, 52); p.box(15, 36, 18, 52, 'wood:2'); p.box(15, 36, 16, 52, 'wood:3'); b = Pic(34, 52)
    b.poly([(11, 20), (23, 20), (26, 40), (8, 40)], (coat, 3)); b.poly([(18, 20), (23, 20), (26, 40), (19, 40)], (coat, 2)); b.line([(17, 21), (17, 39)], (coat, 1)); b.px([(16, 26), (16, 31), (16, 36)], 'gold:4'); b.box(9, 34, 13, 37, 'cloth_yellow:3'); b.px([(9, 34), (12, 36)], 'cloth_yellow:1'); b.edge('ink:1'); p.put(b, 0, 0)
    for x in range(8, 27, 2): p.px([(x, 40), (x + (x % 4 == 0), 41), (x, 42)] if x % 4 else [(x, 40), (x, 41)], 'straw:%d' % (3 + (x % 4 == 0)))
    for (sx, e, h) in ((12, *arms[0]), (22, *arms[1])):
        a = Pic(34, 52); a.line([(sx - 1, 22), (e[0] - 1, e[1] - 1), (h[0] - 1, h[1] - 1)], (coat, 3), w=4); a.line([(sx - 1, 22), (e[0] - 1, e[1] - 1), (h[0] - 1, h[1] - 1)], (coat, 4)); a.edge('ink:1'); p.put(a, 0, 0); dx, dy = h[0] - e[0], h[1] - e[1]; l = max(1, math.hypot(dx, dy)); [p.px([(h[0] + dx / l * k + j * dy / l, h[1] + dy / l * k - j * dx / l)], 'straw:%d' % (3 + (k + j) % 2)) for k in (2, 3, 4) for j in (-1, 0, 1)]
    h = Pic(34, 52); h.mask(h.ell(17, 13, 6.6, 6.4), 'fur_cream:3'); h.mask(h.ell(15.5, 11.5, 4.4, 4), 'fur_cream:4'); h.mask(h.ell(20, 16, 3, 3) & h.ell(17, 13, 6.6, 6.4), 'fur_cream:2'); h.px([(14, 12), (14, 13), (20, 12), (20, 13)], 'ink:0'); h.px([(13, 16), (14, 17), (15, 17), (16, 18), (17, 18), (18, 18), (19, 17), (20, 17), (21, 16)], 'ink:2'); h.px([(15, 16), (17, 17), (19, 16)], 'ink:2'); h.edge('ink:1'); p.put(h, 0, 0); p.px([(12, 19), (14, 20), (16, 20), (19, 20), (21, 19), (23, 20)], 'straw:4')
    t = Pic(34, 52); t.mask(t.ell(17, 8, 10.4, 2.8), (hat, 3)); t.mask(t.ell(17, 5, 5.6, 4.4), (hat, 3)); t.mask(t.ell(15.5, 4.4, 3.4, 3), (hat, 4)); t.box(12, 6, 23, 8, (hatband, 3)); t.edge('ink:1'); p.put(t, 0, 0)
    return Pic(0, 0, p.im.transpose(Image.FLIP_LEFT_RIGHT)) if flip else p
def fiddler():
    p = strawman('cloth_green', 'straw', 'cloth_red', (((7, 28), (11, 21)), ((28, 27), (24, 23)))); q = Pic(34, 52); q.mask(q.ell(9, 20, 4, 2.8), 'wood:3'); q.mask(q.ell(4.5, 22, 3.2, 2.6), 'wood:3'); q.px([(8, 19), (4, 21)], 'wood:4'); q.line([(12, 19), (15, 17)], 'ink:1', w=1); q.edge('ink:1'); p.put(q, 0, 0); p.line([(1, 14), (25, 25)], 'wood_light:4'); p.line([(1, 15), (25, 26)], 'wood:1'); return p
def tuba():
    p = strawman('cloth_blue', 'cloth_brown', 'cloth_yellow', (((8, 30), (14, 33)), ((27, 29), (22, 31)))); q = Pic(34, 52); q.line([(21, 34), (26, 32), (27, 24), (27, 14)], 'gold:3', w=4); q.line([(12, 34), (21, 36)], 'gold:3', w=4); q.line([(12, 34), (11, 27), (15, 25)], 'gold:3', w=2); q.poly([(21, 14), (32, 14), (30, 4), (24, 4)][::-1], 'gold:3'); q.mask(q.ell(27, 6, 6, 4), 'gold:4'); q.mask(q.ell(27, 6, 4, 2.4), 'gold:1'); q.line([(21, 34), (26, 32), (27, 24), (27, 14)], 'gold:5'); q.line([(12, 34), (20, 36)], 'gold:5'); q.edge('ink:1'); p.put(q, 0, 0); return p
def drummer():
    p = strawman('cloth_red', 'cloth_navy', 'cloth_white', (((6, 28), (9, 33)), ((28, 27), (25, 32)))); q = Pic(34, 52); x, y = q.grid(); q.mask((np.abs(x - 17) < 11) & (y > 38) & (y < 48 + 2.6 * np.sqrt(np.clip(1 - ((x - 17) / 11) ** 2, 0, 1))), 'cloth_white:3'); q.mask((np.abs(x - 17) < 11) & (y > 38) & (y < 51) & (np.mod(x - 6, 6) < 3) & q.solid(), 'cloth_red:3'); q.mask(q.ell(17, 38.5, 11, 3.4), 'fur_cream:4'); q.box(6, 40, 28, 41, 'brass:3') if False else None; q.edge('ink:1'); p.put(q, 0, 0); p.line([(9, 34), (15, 37)], 'wood_light:4', w=2); p.line([(25, 33), (20, 37)], 'wood_light:4', w=2); return p
@piece('wa_strawband', (5, 2))
def _():
    """A small stage with an awning, and three scarecrows on it who are giving it everything."""
    v = Vox(7, 2, 78); v.box(4, 4, 0, 108, 31, 11, D_, seam=('x', 9)); v.box(3, 3, 11, 109, 32, 14, L_, seam=('y', 7)); v.box(40, 31, 0, 72, 32, 0, D_)
    for x in (5, 103): v.box(x, 5, 14, x + 4, 9, 70, W_); v.box(x, 27, 14, x + 4, 31, 66, W_)
    v.box(9, 5, 14, 103, 7, 60, ('cloth_navy', 2)); p = done(v, shadow=False); X, Y = spot(v, p, 56, 6, 38); q = Pic(p.w, p.h); xx, yy = q.grid(); d = np.hypot(xx - X, yy - Y); th = np.arctan2(yy - Y, xx - X); q.mask((d < 26) & (np.mod(th * 14 / (2 * math.pi), 1) < .5) & (yy < Y + 20), 'gold:2'); q.mask(d < 12, 'gold:4'); a = np.array(q.im); base = np.array(p.im); navy = {col('cloth_navy:%d' % i) for i in range(5)}; ok = np.array([[tuple(int(v_) for v_ in c[:3]) in navy for c in r] for r in base]); a[~ok] = 0; p.put(Image.fromarray(a), 0, 0)      # a painted sun on the back cloth
    f = p.h - 13 - 12
    for m, x, dy in ((fiddler(), 6, 0), (drummer(), 40, -5), (tuba(), 73, 0)): p.shade(x + 17, f + dy + 1, 9, 2); p.put(m, x, f + dy - 51)
    c = Pic(p.w, p.h + 0); top = p.h - 31 - 66 - 1
    for k in range(18):                                                   # the awning, striped, with a scalloped edge
        x0 = 1 + k * 6.2; cc = ('cloth_red', 3) if k % 2 else ('cloth_white', 4); c.poly([(x0 + 4 - k * .3 + 1, top), (x0 + 10 - k * .3 + 1, top), (x0 + 6, top + 17), (x0, top + 17)], cc); c.poly([(x0, top + 17), (x0 + 6, top + 17), (x0 + 5, top + 23), (x0 + 1, top + 23)], (cc[0], cc[1] - 1))
    c.edge('ink:1'); r = Pic(p.w, p.h + 26); r.put(p, 0, 26); r.put(c, 0, 22); 
    for k in range(9): x = 10 + k * 11.6; y = r.h - 14 + 3.4 * math.sin(k * 1.4) * 0 + (2 if k % 2 else 0); r.poly([(x, y - 1), (x + 7, y - 1), (x + 3.5, y + 6)], ('cloth_yellow', 'cloth_teal', 'cloth_orange')[k % 3] + ':3')
    r.shade(56, r.h - 2, 52, 3); return r.trim()
def crow(back=True, hat=None):
    p = asc("""
...###....
..#kk##...
..#kKk#...
..#kkk#...
.##kkk##..
#kkkKkkk#.
#kkKkKkk#.
#kkkKkkk#.
.#kkkkk#..
..##k##...
...#k#....
...###....
""" if back else """
...####...
..#kkkk#..
.#kwkwk#..
.#kkoko#..
..#kook#..
.#kkkkk##.
#kkKkkKkk#
#kkkkkkkk#
.#kkkkkk#.
..#kkkk#..
...o..o...
..........
""", {'k': 'hair_black:1', 'K': 'hair_black:3', 'w': 'cloth_white:4', 'o': 'gold:3', '#': 'ink:0'})
    if hat: q = Pic(12, 17); q.put(p, 0, 5); q.box(2, 5, 9, 7, (hat, 3)); q.box(3, 1, 8, 5, (hat, 3)); q.box(3, 3, 8, 4, 'cloth_white:3'); q.edge('ink:0'); return q
    return p
@piece('wa_crowbench', (3, 1))
def _():
    """The audience: a bench of crows, their backs to you, but for one."""
    v = Vox(3, 1, 16); v.box(2, 5, 6, 46, 12, 9, L_); [v.box(x, 6, 0, x + 3, 11, 6, D_) for x in (6, 38)]; b = done(v); p = Pic(b.w, b.h + 14); p.put(b, 0, 14)
    for x, k, h in ((3, 1, None), (14, 1, 'cloth_red'), (25, 0, None), (36, 1, None)): c = crow(bool(k), h); p.put(c, x, 14 + 5 - c.h + 5)
    return p.trim()


# ------------------------------------------------------------------ the High Dive
LEAVES = (('leaf_autumn', 3), ('leaf_autumn', 4), ('leaf_red', 3), ('leaf_gold', 3), ('leaf_autumn', 2), ('leaf_gold', 2), ('leaf_red', 2))
def leaf(p, x, y, c, k=0):
    """One fallen leaf, three or four pixels."""
    f = ([(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 1), (1, 1), (1, 0), (2, 0)], [(0, 0), (1, 0), (1, 1), (2, 1)], [(1, 0), (0, 1), (1, 1), (2, 1)])[k % 4]; p.px([(x + a, y + b) for a, b in f], c); p.px([(x + f[1][0], y + f[1][1])], c, 1)
@piece('wa_leafpile', (5, 2))
def _():
    """A heap of leaves as big as a cottage, and the last diver's boots."""
    p = Pic(120, 86); x, y = p.grid(); r = random.Random(7); m = p.solid(); q = Pic(120, 86); q.poly(chaikin([(2, 82), (6, 70), (16, 58), (24, 40), (38, 24), (56, 17), (72, 22), (88, 36), (98, 56), (112, 70), (118, 82), (98, 85), (60, 84), (22, 86)], 3), 'leaf_autumn:2'); m = q.solid()
    lx = -(x - 58) / 58 * .5 - (y - 52) / 40 * .5; rnd = np.sqrt(np.clip(1 - ((x - 60) / 62) ** 2 - ((y - 78) / 66) ** 2, 0, 1)); lit = lx * .8 + rnd * .5; q.mask(m & (lit > .25), 'leaf_autumn:3'); q.mask(m & (lit > .62), 'leaf_autumn:4'); q.mask(m & (lit < -.05), 'leaf_autumn:1'); at = [(a, b) for b, a in zip(*np.nonzero(m))]
    for k in range(560):
        a, b = r.choice(at); l = lit[b, a]; c, s = r.choice(LEAVES); s = max(0, min(len(RAMPS[c]) - 1, s + (1 if l > .5 else 0) - (1 if l < 0 else 0) - (1 if l < -.2 else 0))); leaf(q, a - 1, b, (c, s), k)
    a = np.array(q.im); out = ~shift(m, 0, 0); e = np.zeros_like(m); [e.__ior__(shift(m, dy, dx)) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))]; keep = m | (e & (np.sin(x * 2.3) + np.sin(y * 3.1) > .2)); a[~keep] = 0; q.im = Image.fromarray(a); q.edge('leaf_autumn:0')
    for bx, by, an in ((74, 22, .25), (86, 26, .62)):                     # two boots, soles up
        b = Pic(120, 86); b.poly(turn([(-4, 12), (4, 12), (4, 0), (-4, 0)], an, bx, by), 'cloth_navy:2'); b.poly(turn([(-4, 2), (4, 2), (4, -8), (-4, -8)], an, bx, by), 'leather:3'); b.poly(turn([(-4, -5), (9, -5), (9, -9), (-4, -10)], an, bx, by), 'leather:3'); b.poly(turn([(-5, -9), (10, -9), (10, -11), (-5, -12)], an, bx, by), 'leather:1'); b.poly(turn([(-4, 2), (-2, 2), (-2, -8), (-4, -8)], an, bx, by), 'leather:4'); b.poly(turn([(-5, 4), (5, 4), (5, 1), (-5, 1)], an, bx, by), 'leather:4'); b.edge('ink:1'); q.put(b, 0, 0)
    for k in range(70): a = r.randrange(66, 98); b = r.randrange(30, 42); leaf(q, a, b, r.choice(LEAVES), k)
    big = (("..a..", ".aaa.", "aaAaa", ".aAa.", "..b.."), (".aa..", "aaaa.", "aAAaa", ".aaab"), ("..aa.", ".aAaa", "aaAa.", "baa.."))
    for k in range(46):                                                   # some of them lie near enough to see their shape
        a, b = r.choice(at); l = lit[b, a]
        if 64 < a < 100 and b < 44 or a < 8 or a > 112 or b < 24 or b > 80: continue
        c, s = r.choice((('leaf_red', 3), ('leaf_gold', 3), ('leaf_autumn', 4), ('leaf_red', 2), ('leaf_gold', 4))); s = max(1, s - (1 if l < .1 else 0) - (1 if l < -.15 else 0)); q.put(asc(big[k % 3][0] and '\n'.join(big[k % 3]), {'a': (c, s), 'A': (c, max(0, s - 1)), 'b': 'wood:1'}).edge((c, 0) if l > -.1 else 'ink:2'), a - 3, b - 3)
    for k in range(30): leaf(q, r.randrange(2, 116), r.choice((83, 84, 82)), r.choice(LEAVES), k)
    return q.trim()
def turn(pts, a, cx, cy): c, s = math.cos(a), math.sin(a); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
@piece('wa_diveboard', None, legs=(-1,))
def _():
    v = Vox(4, 1, 86); [v.box(x, y, 0, x + 3, y + 3, 72, W_ if y > 6 else D_) for x in (3, 20) for y in (2, 12)]
    for z in (18, 42): v.box(3, 13, z, 23, 15, z + 2, D_)
    v.rod((5, 14, 20), (21, 14, 42), .9, W_); v.box(1, 1, 70, 25, 16, 73, L_, seam=('x', 6)); v.box(3, 2, 73, 5, 4, 84, W_); v.box(3, 13, 73, 5, 15, 84, W_); v.box(3, 2, 82, 5, 15, 84, L_); v.box(18, 5, 73, 63, 12, 75, ('cloth_teal', 4)); v.box(18, 5, 74, 63, 12, 75, ('cloth_white', 4)); [v.box(x, 5, 74, x + 3, 12, 75, ('cloth_teal', 3)) for x in range(22, 62, 8)]
    p = done(v); ladder(p, 8, p.h - 4, 8, p.h - 4 - 70, w=8, c='wood_light'); return p.trim()
@flat('wa_leafscatter')
def _():
    p = Pic(180, 70); r = random.Random(4)
    for k in range(150): a, q = r.uniform(0, 6.28), r.random() ** .5; leaf(p, 90 + math.cos(a) * 86 * q, 35 + math.sin(a) * 32 * q, r.choice(LEAVES), k)
    return p.trim(False)


# ------------------------------------------------------------------ a Shed Too Small
@piece('wa_pumpkinshed', (5, 2))
def _():
    """A prize pumpkin that went on growing after they shut the door. It wears the roof now."""
    p = Pic(128, 118); O = 'leaf_autumn'; b = Pic(128, 118); x, y = b.grid()
    for q, lean, X in ((((2, 112), (4, 60), (22, 56), (30, 112)), -1, 8), (((94, 112), (102, 56), (120, 62), (123, 112)), 1, 104)): b.poly(q, 'wood:2')
    for k in range(5): b.line([(6 + k * 5.4, 58 - k * .6), (5 + k * 6, 112)], 'wood:0'); b.line([(103 + k * 4.4, 57 + k * 1.2), (97 + k * 6, 112)], 'wood:0'); b.line([(7 + k * 5.4, 60), (6 + k * 6, 112)], 'wood:3'); b.line([(104 + k * 4.4, 60 + k), (98 + k * 6, 112)], 'wood:3')
    for X, Y in ((3, 58), (9, 54), (15, 57), (20, 52), (103, 54), (109, 58), (114, 55), (119, 60)): b.poly([(X - 2, Y + 4), (X, Y - 3), (X + 2, Y + 4)], 'wood:3')
    b.edge('ink:1'); p.put(b, 0, 0)
    g = Pic(128, 118); cy = 76                                            # the pumpkin: ribs from behind to the front
    for dx, rx, s in ((-34, 16, 2), (34, 16, 1), (-23, 18, 3), (23, 18, 2), (-11, 17, 3), (12, 17, 3), (0, 15, 4)):
        q = g.ell(62 + dx, cy, rx, 37 - abs(dx) * .12); g.mask(q, (O, max(1, s - 1))); g.mask(g.ell(62 + dx - 2, cy - 2, rx - 3, 34 - abs(dx) * .12), (O, s)); g.mask(g.ell(62 + dx - 4, cy - 10, max(2, rx - 9), 17), (O, min(4, s + 1))); e = q & ~(shift(q, 0, 1) & shift(q, 0, -1)); g.mask(e, (O, 0 if s < 3 else 1))
    g.mask(g.solid() & (y > 106), (O, 1), over=True); g.mask(g.solid() & (y > 110), (O, 0), over=True); a = np.array(g.im); a[113:] = 0; g.im = Image.fromarray(a); g.edge('leaf_autumn:0'); p.put(g, 0, 0)
    f = Pic(128, 118)                                                     # what is left of the front: a door off its hinge, boards, a window frame round nothing but pumpkin
    f.poly([(10, 114), (13, 68), (31, 71), (27, 115)], 'cloth_teal:2'); f.poly([(13, 68), (31, 71), (31, 73), (13, 70)], 'cloth_teal:4'); [f.line([(14 + k * 5, 70 + k), (12 + k * 5, 113)], 'cloth_teal:1') for k in (1, 2)]; f.line([(12, 82), (30, 84)], 'wood:3', w=2); f.line([(11, 102), (28, 104)], 'wood:3', w=2); f.px([(27, 94), (27, 95), (28, 94)], 'gold:4')
    f.edge('ink:1'); p.put(f, 0, 0); f = Pic(128, 118); f.poly([(33, 108), (93, 101), (94, 106), (34, 113)], 'wood:3'); f.line([(33, 108), (93, 101)], 'wood:4'); f.poly([(88, 98), (99, 92), (101, 96), (90, 102)], 'wood_light:3'); f.poly([(30, 113), (52, 114), (52, 117), (30, 116)], 'wood:2'); f.edge('ink:1'); p.put(f, 0, 0)
    w = Pic(128, 118); w.poly([(78, 66), (97, 63), (99, 82), (80, 85)], 'wood_light:3'); w.poly([(81, 69), (94, 67), (96, 79), (83, 81)], (O, 3)); w.line([(88, 67), (90, 81)], 'wood_light:2', w=2); w.line([(81, 75), (96, 73)], 'wood_light:2', w=2); w.edge('ink:1'); p.put(w, 0, 0)
    r = Pic(128, 118)                                                     # its hat
    r.poly([(24, 48), (44, 14), (92, 20), (106, 56)], 'cloth_red:2'); r.poly([(24, 48), (44, 14), (58, 15.6), (46, 50)], 'cloth_red:3')
    for k in range(5): t = k / 5; y0, y1 = 14 + 34 * t, 20 + 36 * t; r.line([(44 - 20 * t, y0 + 6), (92 + 14 * t, y1 + 7)], 'cloth_red:0'); [r.px([(X_, y0 + 6 + j * .9 - q) for q in range(1, 6) for X_ in (44 - 20 * t + 5 + j * 9 + (k % 2) * 4,) if X_ < 90 + 14 * t], 'cloth_red:1') for j in range(9)]
    r.poly([(24, 48), (106, 56), (107, 60), (23, 52)], 'wood:3'); r.line([(24, 48), (106, 56)], 'wood_light:4'); r.box(80, 6, 88, 21, 'clay:3'); r.box(80, 6, 82, 21, 'clay:4'); r.box(78, 4, 90, 8, 'clay:2'); r.line([(52, 13), (50, 2)], 'iron:3', w=1); r.poly([(44, 4), (56, 1), (52, 5)], 'gold:4'); r.edge('ink:1'); p.put(r, 0, 0)
    s = Pic(128, 118); s.line([(67, 40), (71, 30), (78, 27)], 'leaf:1', w=4) if False else None
    for X, Y, n in ((36, 112, 10), (70, 113, 14), (90, 112, 8)): p.curve([(X, Y), (X + n / 2, Y - 4), (X + n, Y - 1), (X + n + 3, Y + 2)], 'leaf:2')
    leafy(p, [(42, 113, 6, 4), (76, 114, 7, 4), (99, 114, 6, 3)], 'leaf', 5, rough=.3); p.shade(62, 114.5, 56, 3); return p.trim()


# ------------------------------------------------------------------ the Spare Moon
@piece('wa_sparemoon', None, 'lamp', (34, 46), 1.5, legs=(1, 2))
def _():
    """A full moon of paper and lath, hung from a crane, patched in two places."""
    p = Pic(104, 122); v = Vox(6, 1, 104); [v.rod(a, b, 1.7, W_) for a, b in (((82, 13, 0), (88, 8, 96)), ((92, 13, 0), (88, 8, 96)), ((86, 2, 0), (88, 8, 94)))]; v.box(80, 12, 30, 95, 14, 33, D_); v.box(82, 11, 62, 92, 13, 65, D_); v.box(40, 7, 95, 94, 10, 99, W_); v.rod((86, 9, 78), (66, 9, 95), 1.3, D_); v.ycyl(5, 12, 46, 94, 3.4, ('iron', 3)); v.box(84, 13, 12, 92, 16, 20, ('iron', 3)); m = done(v); p.put(m, 2, 122 - m.h)
    q = Pic(104, 122); q.line([(48, 26), (48, 40)], 'straw:2'); q.line([(48, 24), (90, 100)], 'straw:2'); p.under(q.im, 0, 0) if False else p.put(q, 0, 0); g = Pic(104, 122); x, y = g.grid(); cx, cy = 40, 58; d = np.hypot(x - cx, y - cy); g.mask(d < 33, 'light_warm:2'); g.mask((d < 33) & (np.hypot(x - cx + 6, y - cy + 6) > 34), 'gold:4'); g.mask((d < 33) & (np.hypot(x - cx + 10, y - cy + 10) > 41), 'cloth_yellow:2'); g.mask((d < 31) & (np.hypot(x - cx + 14, y - cy + 15) < 13), 'cloth_white:4')
    for a, b, r in ((-17, 11, 5), (14, 16, 6.4), (18, -12, 4), (-6, -22, 3.4), (2, 24, 3)): g.mask(g.ell(cx + a, cy + b, r, r * .92) & (d < 32), 'gold:4'); g.mask(g.ell(cx + a + 1, cy + b + 1, r - 1.2, r * .92 - 1.2) & (d < 32), 'wheat:4')
    for k in range(-2, 3): X = np.abs(x - cx - k * 13 * np.sqrt(np.clip(1 - ((y - cy) / 33) ** 2, 0, 1))) < .55; g.mask(X & (d < 32.5) & (np.mod(y, 4) < 2.2), 'wheat:4') if k else None      # its seams
    for a, s in ((-9, 1), (11, -1)): g.curve([(cx + a - 5, cy - 3), (cx + a, cy), (cx + a + 5, cy - 3)], 'wood:2', w=1); g.curve([(cx + a - 5, cy - 2), (cx + a, cy + 1), (cx + a + 5, cy - 2)], 'wood:2')
    g.curve([(cx - 5, cy + 11), (cx + 1, cy + 14), (cx + 7, cy + 10)], 'wood:2'); g.curve([(cx - 5, cy + 12), (cx + 1, cy + 15), (cx + 7, cy + 11)], 'wood:2'); g.mask(g.ell(cx - 15, cy + 6, 3.4, 2.4) | g.ell(cx + 18, cy + 5, 3.4, 2.4), 'fire:3' if False else 'cloth_orange:4')
    g.poly([(cx + 14, cy - 24), (cx + 24, cy - 20), (cx + 21, cy - 11), (cx + 12, cy - 15)], 'cloth_blue:4'); g.px([(cx + 15, cy - 22), (cx + 18, cy - 21), (cx + 21, cy - 19), (cx + 20, cy - 14), (cx + 17, cy - 14), (cx + 14, cy - 17)], 'cloth_blue:2'); g.poly([(cx - 25, cy + 14), (cx - 16, cy + 18), (cx - 20, cy + 25), (cx - 26, cy + 20)], 'cloth_red:4'); g.px([(cx - 23, cy + 16), (cx - 19, cy + 18), (cx - 21, cy + 22)], 'cloth_red:2'); g.edge('wood:1'); p.put(g, 0, 0)
    h = Pic(104, 122); h.box(cx + 4, 20, cx + 12, 28, 'iron:3'); h.box(cx + 4, 20, cx + 12, 22, 'iron:5'); h.edge('ink:1'); p.put(h, 0, 0); ladder(p, 58, 118, 46, 84, w=8, c='wood_light'); p.shade(42, 118, 24, 2.6); return p.trim()
@piece('wa_moonbits', (1, 1), 'candle', (14, 10), solid=False)
def _():
    """A crate of spare stars."""
    v = Vox(2, 1, 14); v.box(3, 3, 0, 29, 15, 10, W_, seam=('x', 9)); v.box(5, 5, 8, 27, 13, 10, ('ink', 1), flat=True); v.box(3, 14, 3, 29, 15, 5, D_); p0 = done(v); p = Pic(p0.w, p0.h + 10); p.put(p0, 0, 10)
    for x, y, r in ((9, 9, 5.4), (19, 8.4, 6.4), (26, 11, 4.4)):
        s = Pic(p.w, p.h); s.poly([(x + math.cos(-1.57 + k * math.pi / 5) * (r if k % 2 == 0 else r * .46), y + math.sin(-1.57 + k * math.pi / 5) * (r if k % 2 == 0 else r * .46)) for k in range(10)], 'light_warm:2'); s.mask(s.solid() & (s.grid()[0] > x + 1) & (s.grid()[1] > y), 'gold:4'); s.edge('wood:1'); p.put(s, 0, 0)
    f = Pic(p.w, p.h); f.put(p0, 0, 10); a = np.array(f.im); a[:p.h - 15] = 0; f.im = Image.fromarray(a); p.put(f, 0, 0); return p.trim()


# ------------------------------------------------------------------ the Pumpkin Range
def pumpkin(p, cx, cy, r, s=3, stem=True):
    O = 'leaf_autumn'; q = Pic(p.w, p.h)
    for dx, k in ((-.62, s - 1), (.62, s - 2), (-.3, s), (.34, s - 1), (0, s)): e = q.ell(cx + dx * r, cy, r * .52, r * .86); q.mask(e, (O, max(1, k))); q.mask(q.ell(cx + dx * r - .8, cy - 1, r * .3, r * .6), (O, min(4, k + 1)))
    if stem: q.box(cx - 1, cy - r * .86 - 3, cx + 1, cy - r * .7, 'leaf:2'); q.px([(cx + 1, cy - r * .86 - 3)], 'leaf:3')
    q.edge((O, 0)); return p.put(q, 0, 0)
@piece('wa_catapult', (3, 1))
def _():
    """A pumpkin thrower: a beam on a frame, a box of stones, a pumpkin in the spoon."""
    v = Vox(5, 1, 74); [v.box(6, y, 0, 72, y + 3, 5, W_ if y > 6 else D_) for y in (1, 12)]
    for y in (1, 12): c = W_ if y > 6 else D_; v.rod((26, y + 1.5, 4), (44, y + 1.5, 44), 1.5, c); v.rod((62, y + 1.5, 4), (44, y + 1.5, 44), 1.5, c); v.box(41, y, 40, 48, y + 3, 47, ('iron', 3))
    v.box(8, 2, 4, 12, 14, 10, D_); v.ycyl(0, 16, 44.5, 43.5, 1.7, ('iron', 4)); v.rod((8, 8, 14), (64, 8, 60), 2.0, ('wood_light', 3)); v.box(57, 3, 44, 72, 13, 58, D_); v.box(57, 12, 44, 72, 14, 58, W_, seam=('x', 5)); [v.ell(x, 8, 59, 3.4, 3, 2.6, ('stone', 3)) for x in (61, 67)]; v.ell(8, 8, 13, 6, 5, 2.4, ('wood', 3))
    [v.ycyl(13, 16, x, 5, 5, ('wood', 2)) or v.ycyl(14, 16.5, x, 5, 1.6, ('iron', 4)) for x in (14, 64)]; m = done(v); p = Pic(m.w, m.h); p.put(m, 0, 0); x, y = spot(v, m, 8, 12, 19); pumpkin(p, x + 1, y - 1, 8); p.line([(x + 2, y + 6), (22, p.h - 9)], 'straw:3'); return p.trim()
@piece('wa_target', (3, 1))
def _():
    """A barn door with a painted target. There is not a mark on it."""
    v = Vox(4, 1, 60); [v.box(x, 7, 0, x + 4, 11, 56, D_) for x in (4, 56)]; v.box(3, 8, 6, 61, 12, 52, ('cloth_white', 3), seam=('x', 7)); v.box(2, 11, 6, 62, 13, 9, W_); v.box(2, 11, 49, 62, 13, 52, W_); [v.box(x, 6, 0, x + 10, 14, 3, D_) for x in (1, 53)]; p = done(v); cx, cy = spot(v, p, 31, 11, 29); cx += .5; x, y = p.grid(); d = np.hypot(x - cx, y - cy)
    for r, c in ((19, 'cloth_red:3'), (14.6, 'cloth_white:4'), (10.4, 'cloth_red:3'), (6, 'cloth_white:4'), (2.6, 'cloth_red:2')): p.mask(d < r, c)
    p.mask((d < 19) & (np.mod(x - 5, 7) < 1), 'cloth_red:1', over=True) if False else None; p.mask((np.abs(d - 19.4) < .6), 'cloth_red:1'); return p.trim()
@flat('wa_splat_a')
def _():
    p = Pic(46, 30); O = 'leaf_autumn'; r = random.Random(5); q = Pic(46, 30); q.poly(chaikin([(6, 16), (3, 9), (12, 10), (17, 4), (24, 9), (33, 5), (35, 12), (43, 14), (36, 19), (38, 26), (27, 22), (19, 27), (15, 21), (5, 23)], 2), (O, 3)); q.mask(q.ell(23, 15, 9, 5) & q.solid(), (O, 4)); q.edge((O, 1)); p.put(q, 0, 0)
    for x, y in ((13, 12), (30, 11), (24, 19)): c = Pic(46, 30); c.poly([(x - 4, y), (x, y - 4), (x + 5, y - 2), (x + 3, y + 3)], (O, 2)); c.line([(x - 4, y), (x, y - 4), (x + 5, y - 2)], (O, 4)); c.edge((O, 0)); p.put(c, 0, 0)
    p.px([(r.randrange(8, 38), r.randrange(8, 23)) for _k in range(9)], 'fur_cream:4'); p.px([(22, 14), (23, 14), (23, 13)], 'leaf:2'); return p.trim(False)
@flat('wa_splat_b')
def _():
    p = Pic(34, 24); O = 'leaf_autumn'; q = Pic(34, 24); q.poly(chaikin([(4, 13), (8, 7), (15, 8), (20, 3), (24, 9), (31, 11), (26, 16), (25, 21), (16, 18), (8, 20)], 2), (O, 3)); q.mask(q.ell(16, 13, 6, 3.4) & q.solid(), (O, 4)); q.edge((O, 1)); p.put(q, 0, 0); c = Pic(34, 24); c.poly([(12, 11), (17, 6), (22, 9), (20, 14)], (O, 2)); c.line([(12, 11), (17, 6), (22, 9)], (O, 4)); c.edge((O, 0)); p.put(c, 0, 0); p.px([(9, 13), (13, 16), (22, 16), (26, 12)], 'fur_cream:4'); return p.trim(False)


# ------------------------------------------------------------------ Left Shoes
@piece('wa_foxlog', (5, 1))
def _():
    """A fallen giant of a tree, hollow, with a mat at its door and a fox at home."""
    p = Pic(118, 66); x, y = p.grid(); BK = 'bark:%d'; q = Pic(118, 66); q.poly(chaikin([(18, 14), (40, 9), (74, 12), (104, 17), (113, 26), (114, 44), (106, 56), (80, 60), (40, 61), (20, 58)], 2), BK % 3); m = q.solid(); v = (y - 12) / 48 + (x - 60) * .0006; g = np.sin(y * .85 + np.sin(x * .07) * 2.2); q.mask(m & (v < .24), BK % 4); q.mask(m & (v > .52), BK % 2); q.mask(m & (v > .82), BK % 1); q.mask(m & (g > .86), BK % 1); q.mask(m & (g < -.9) & (v < .5), BK % 5); q.mask(q.ell(80, 34, 7, 5) & m, BK % 1); q.mask(q.ell(80, 35, 5, 3), 'ink:1'); q.edge('bark:0'); p.put(q, 0, 0)
    b = Pic(118, 66); b.poly([(92, 16), (98, 2), (104, 3), (101, 18)], BK % 3); b.poly([(100, 6), (108, 1), (110, 3), (102, 10)], BK % 2); b.edge('bark:0'); p.under(b.im, 0, 0)
    e = Pic(118, 66); d = np.hypot((x - 24) / 21, (y - 35) / 27) + np.sin(np.arctan2(y - 35, x - 24) * 6) * .02; e.mask(d < 1, BK % 2); e.mask(d < .93, 'wood_light:3'); e.mask((d < .93) & (x + y < 46), 'wood_light:4'); e.mask((d < .84) & (d > .79), 'wood_light:2'); e.mask(d < .72, 'bark:1'); e.mask(d < .66, 'ink:0'); e.edge('bark:0'); p.put(e, 0, 0)
    f = Pic(0, 0, beast('burrow_fox', 11)); t = Pic(118, 66); t.put(f, 24 - f.w / 2 + 2, 30); a = np.array(t.im); a[(d > .66) & (y < 46)] = 0; a[57:] = 0; t.im = Image.fromarray(a); p.put(t, 0, 0)
    leafy(p, [(44, 13, 11, 5), (58, 12, 10, 5), (52, 9, 7, 4)], 'leaf', 4, rough=.25, line=False)
    for X, Y, s in ((74, 20, 5), (84, 23, 6), (68, 25, 4)): c = Pic(118, 66); c.mask(c.ell(X, Y, s, s * .6) & (c.grid()[1] < Y + 1), 'cloth_orange:3'); c.mask(c.ell(X - 1, Y - 1, s * .6, s * .3), 'cloth_orange:4'); c.edge('bark:0'); p.put(c, 0, 0)      # bracket mushrooms
    r = random.Random(3); [leaf(p, r.randrange(30, 108), r.randrange(11, 18), r.choice(LEAVES), k) for k in range(12)]; [leaf(p, r.randrange(44, 112), 60, r.choice(LEAVES), k) for k in range(9)]; p.shade(66, 60, 46, 3); return p.trim()
SHOE = """
..aaa.....
..aAa.....
..aAa.....
..aaa.....
..aaaaa...
.aaaaaaaa.
.aAAaaaaaa
.ssssssss.
"""
@piece('wa_shoerow', (1, 1), solid=False)
def _():
    """Seven left shoes, in order of size."""
    p = Pic(96, 20); x = 1
    def shoe(kind, a, A, s): return asc({'boot': SHOE, 'shoe': "..aa......\n.aaaaaa...\n.aAAaaaaa.\naaaaaaaaaa\n.ssssssss.", 'slip': "...aaaaa..\n.AAaaaaaa.\naaaaaaaaaa\n.ssssssss.", 'clog': ".aa....aa.\n.aaaaaaaaa\n.aAAaaaaaa\n.aaaaaaaa.\n.ss....ss.", 'tiny': ".aa...\n.aaaa.\naAaaaa\n.ssss."}[kind], {'a': a, 'A': A, 's': s}, 'ink:1')
    for k, a, A, s in (('boot', 'leather:3', 'leather:4', 'leather:1'), ('boot', 'cloth_red:3', 'cloth_red:4', 'ink:2'), ('clog', 'wood_light:3', 'wood_light:4', 'wood:2'), ('shoe', 'cloth_black:2', 'cloth_black:4', 'wood:3'), ('slip', 'cloth_blue:3', 'cloth_blue:4', 'cloth_white:3'), ('shoe', 'cloth_green:3', 'cloth_green:4', 'wood:2'), ('tiny', 'cloth_pink:3', 'cloth_pink:4', 'cloth_white:3')): q = shoe(k, a, A, s); p.put(q, x, 17 - q.h); x += q.w + 1
    p.shade(x / 2, 16, x / 2 - 1, 1.6); return p.trim()


# ------------------------------------------------------------------ the Leaf Gallery
@piece('wa_gallery', (5, 1), 'lamp', (57, 34), .95)
def _():
    """A red wall in the woods, hung with leaves in gold frames. One of the frames is still empty."""
    v = Vox(7, 1, 74); v.box(3, 5, 0, 109, 9, 64, ('cloth_red', 1)); v.box(1, 4, 62, 111, 11, 67, W_); v.box(1, 4, 0, 111, 11, 5, D_); [v.box(x, 3, 0, x + 5, 12, 69, W_) for x in (0, 107)]; [v.box(x, 8, 5, x + 1, 10, 62, ('cloth_red', 2), flat=True) for x in range(9, 106, 4)]; p = done(v); X0, Y0 = spot(v, p, 0, 9, 62)
    LF = {'maple': ("...a...", "a.aaa.a", "aaaAaaa", ".aaAaa.", "aaaAaaa", ".a.A.a.", "...b..."), 'oak': ("...aa..", ".aaaaa.", "..aAaa.", ".aaAa..", "aaaAaaa", "..aAa..", "...b..."), 'birch': ("...a...", "..aaa..", ".aaAaa.", ".aaAaa.", "..aAa..", "...b..."), 'fan': (".aaaaa.", "aaAaAaa", "aaaAaaa", ".aaAaa.", "..aAa..", "...b..."), 'long': ("..a..", ".aaa.", ".aAa.", "aaAaa", ".aAa.", ".aAa.", "..b.."), 'bitten': ("..aa...", ".aaa.a.", "aaA.aaa", "a..Aaa.", "aaaAa..", "..aA...", "...b...")}
    def frame(x, y, w, h, lf=None, c=('leaf_red', 3), paper='ui_paper:4'):
        q = Pic(p.w, p.h); q.box(x, y, x + w, y + h, 'gold:3'); q.box(x, y, x + w, y + 1, 'gold:5'); q.box(x, y, x + 1, y + h, 'gold:4'); q.box(x + w - 1, y, x + w, y + h, 'gold:1'); q.box(x, y + h - 1, x + w, y + h, 'gold:1'); q.box(x + 2, y + 2, x + w - 2, y + h - 2, paper); q.box(x + 2, y + 2, x + w - 2, y + 3, 'ui_paper:2')
        if lf: l = asc('\n'.join(LF[lf]), {'a': c, 'A': (c[0], c[1] - 1), 'b': 'wood:1'}); q.put(l, x + (w - l.w) // 2, y + (h - l.h) // 2)
        q.edge('ink:1'); p.put(q, 0, 0); p.box(x + w / 2 - 3, y + h + 3, x + w / 2 + 3, y + h + 5, 'brass:4')
    for a in ((X0 + 9, Y0 + 11, 15, 16, 'maple', ('leaf_red', 3)), (X0 + 9, Y0 + 37, 13, 13, 'birch', ('leaf_gold', 3)), (X0 + 30, Y0 + 8, 13, 14, 'long', ('leaf_autumn', 3)), (X0 + 29, Y0 + 32, 17, 18, 'oak', ('leaf_autumn', 2)), (X0 + 51, Y0 + 13, 20, 22, 'maple', ('leaf_autumn', 4)), (X0 + 52, Y0 + 44, 14, 11, 'fan', ('leaf_gold', 3)), (X0 + 78, Y0 + 9, 14, 14, 'bitten', ('leaf', 3)), (X0 + 75, Y0 + 33, 17, 17, None), (X0 + 96, Y0 + 24, 11, 13, 'long', ('leaf_red', 2))): frame(*a)
    for x in (22, 57, 92): q = Pic(p.w, p.h); q.line([(X0 + x, Y0 - 2), (X0 + x, Y0 + 2)], 'brass:3', w=2); q.box(X0 + x - 5, Y0 + 2, X0 + x + 7, Y0 + 5, 'brass:3'); q.box(X0 + x - 5, Y0 + 2, X0 + x + 7, Y0 + 3, 'brass:4'); q.edge('ink:1'); q.box(X0 + x - 4, Y0 + 5, X0 + x + 6, Y0 + 6, 'light_warm:2'); p.put(q, 0, 0)
    return p.trim()
@piece('wa_galleryrope', (3, 1))
def _():
    p = Pic(60, 28)
    for x in (6, 30, 54): q = Pic(60, 28); q.box(x - 1, 5, x + 1, 23, 'brass:3'); q.box(x - 1, 5, x, 23, 'brass:4'); q.mask(q.ell(x, 4, 2.4, 2.4), 'gold:4'); q.mask(q.ell(x, 24, 4.4, 1.8), 'brass:2'); q.edge('brass:0'); p.put(q, 0, 0)
    q = Pic(60, 28)
    for a in (6, 30): q.line([(a + 2 + i, 8 + 6 * math.sin(i / 20 * math.pi)) for i in range(21)], 'cloth_red:3', w=2); q.line([(a + 2 + i, 8 + 6 * math.sin(i / 20 * math.pi)) for i in range(21)], 'cloth_red:4')
    q.edge('cloth_red:0'); p.put(q, 0, 0); p.shade(30, 25, 26, 1.6); return p.trim()


# ------------------------------------------------------------------ the Smallest Maze
def corn(seed, w=20, h=48):
    """A tile of standing corn, dry, so close that nobody walks or looks through it."""
    p = Pic(w, h); r = random.Random(seed); x, y = p.grid(); tops = [13 + r.randrange(-2, 3) for _k in range(w)]; m = (y > np.array(tops)[None, :]) & (y < h - 3) & (x > 1) & (x < w - 1); p.mask(m, 'grass_autumn:1')
    for k in range(1, w - 1):                                             # the depth of it: upright strokes, darker toward the ground
        s_ = (2, 3, 1, 2, 3, 2, 1, 3)[(k * 5 + seed) % 8]; p.mask(m & (np.floor(x) == k) & (y < 30 + (k * 7 + seed) % 9), 'grass_autumn:%d' % s_)
    for k, X in enumerate((3, 9, 15)):
        X += r.randrange(-1, 2); t = 9 + r.randrange(0, 4); p.box(X, t, X + 2, h - 3, 'straw:3'); p.box(X, t, X + 1, h - 3, 'straw:4'); p.px([(X + 1, h - 4), (X, h - 4), (X + 1, h - 5)], 'straw:1')
        p.px([(X, t - 1), (X + 1, t - 2), (X - 1, t - 2), (X + 2, t - 3), (X, t - 3), (X + 1, t - 4), (X - 2, t - 1), (X + 3, t - 1), (X - 1, t - 4)], 'wheat:3'); p.px([(X, t - 2), (X + 1, t - 3)], 'wheat:5')
        for j in range(3):                                                # long leaves, folded over
            Y = t + 7 + j * 9 + (k * 3) % 5; d = 1 if (j + k + seed) % 2 else -1; o = X + (1 if d > 0 else 0); p.px([(o + d, Y), (o + d * 2, Y - 1), (o + d * 3, Y - 1), (o + d * 4, Y), (o + d * 5, Y + 1), (o + d * 5, Y + 2)], 'straw:%d' % (4 if d < 0 else 3)); p.px([(o + d, Y + 1), (o + d * 2, Y), (o + d * 3, Y), (o + d * 4, Y + 1), (o + d * 4, Y + 2), (o + d * 5, Y + 3)], 'straw:2')
        if (k + seed) % 2 == 0: Y = t + 13; q = Pic(w, h); q.box(X + 1, Y, X + 5, Y + 7, 'gold:4'); q.px([(X + 1, Y + 1), (X + 3, Y + 1), (X + 2, Y + 3), (X + 4, Y + 3), (X + 1, Y + 5), (X + 3, Y + 5)], 'gold:3'); q.px([(X + 1, Y + 7), (X + 2, Y + 8), (X + 3, Y + 8), (X + 4, Y + 7), (X + 5, Y + 6)], 'leaf:2'); q.edge('wood:1'); p.put(q, 0, 0)
    a = np.array(p.im); a[:, 0] = 0; a[:, -1] = 0; p.im = Image.fromarray(a); return p.edge('wood:0')
@piece('wa_corn_a', (1, 1))
def _(): return corn(3).trim()
@piece('wa_corn_b', (1, 1))
def _(): return corn(8).trim()
@piece('wa_mazearch', None, legs=(-2, 2))
def _():
    """The way in: sheaves tied into an arch, a board with the maze drawn on it."""
    p = Pic(96, 80)
    for sd in (0, 1):
        q = Pic(96, 80)
        for k in range(9): x = 6 + k * 2.2; q.line([(x, 76), (x + (k - 4) * .5 + 2, 40), (x + 4 + (k - 4) * .3, 16)], 'straw:%d' % (2 + k % 3), w=2)
        for k in range(7): x = 11 + k * 2.6; q.line([(x, 18), (x + (k - 3) * 1.7, 5 + abs(k - 3))], 'wheat:%d' % (3 + k % 2))
        q.box(8, 44, 27, 48, 'cloth_red:3'); q.box(8, 44, 27, 45, 'cloth_red:4'); q.poly([(24, 47), (31, 50), (29, 56), (24, 49)], 'cloth_red:3'); q.edge('wood:0'); p.put(q.im.transpose(Image.FLIP_LEFT_RIGHT) if sd else q, 0, 0)
    b = Pic(96, 80); b.box(14, 14, 82, 36, 'wood:3'); b.box(14, 14, 82, 16, 'wood:4'); b.box(14, 34, 82, 36, 'wood:1'); b.box(37, 17, 59, 34, 'ui_paper:4')
    for a in (((39, 19), (57, 19), (57, 32), (42, 32), (42, 22), (54, 22), (54, 29), (45, 29), (45, 25), (50, 25)),): b.line(a, 'ink:2')
    b.px([(50, 25), (51, 25), (50, 26)], 'cloth_red:3'); [pumpkin(b, x, 26, 6) for x in (25, 71)]; b.edge('wood:0'); p.put(b, 0, 0); p.shade(16, 76, 13, 2.2); p.shade(80, 76, 13, 2.2); return p.trim()
@piece('wa_goldcorn', (1, 1), 'candle', (10, 10), .7)
def _():
    """First prize."""
    v = Vox(1, 1, 16); v.box(2, 3, 0, 14, 14, 4, ('stone', 3)); v.box(3, 4, 4, 13, 13, 10, ('wood', 2)); v.box(2, 3, 10, 14, 14, 12, ('wood', 4)); v.box(5, 13, 6, 11, 14, 8, ('brass', 4)); m = done(v); p = Pic(22, m.h + 20); p.put(m, 2, 20); q = Pic(22, m.h + 20); q.mask(q.ell(11, 14, 3.4, 8.6), 'gold:4'); q.px([(9 + (j % 2) * 2 + i * 2 - (j % 2), 8 + j * 2) for j in range(7) for i in range(3)], 'gold:3'); q.px([(10, 7), (9, 9), (9, 11)], 'gold:5'); q.poly([(6, 12), (9, 23), (12, 24), (8, 18)], 'leaf:3'); q.poly([(16, 12), (13, 23), (10, 24), (14, 18)], 'leaf:4'); q.edge('wood:0'); p.put(q, 0, 0); return p.trim()


# ------------------------------------------------------------------ the Story Fire
@piece('wa_storychair', (1, 1))
def _():
    """The good chair: high-backed, an owl carved over it, a blanket on its arm."""
    v = Vox(2, 1, 52); [v.box(x, y, 0, x + 3, y + 3, 12, D_) for x in (4, 25) for y in (2, 12)]; v.box(4, 2, 10, 28, 15, 13, W_); v.box(6, 3, 13, 26, 14, 15, ('cloth_purple', 3)); v.box(4, 1, 13, 28, 4, 42, W_); v.box(7, 3, 16, 25, 5, 36, ('cloth_purple', 2)); v.box(3, 1, 40, 29, 5, 43, D_); v.ell(4.5, 3, 45, 2.4, 2, 3, W_); v.ell(27.5, 3, 45, 2.4, 2, 3, W_); [v.box(x, 3, 13, x + 3, 15, 23, W_) or v.box(x - 1, 3, 22, x + 4, 16, 24, ('wood', 4)) for x in (4, 25)]
    v.box(24, 6, 18, 31, 16, 25, ('cloth_orange', 3)); [v.box(24, 15, z, 31, 16, z + 1, ('cloth_yellow', 4), flat=True) for z in (19, 22)]; p0 = done(v); p = Pic(p0.w, p0.h + 8); p.put(p0, 0, 8); x, y = spot(v, p0, 15, 4, 44); y += 8
    p.put(asc("""
w.......w
ww.www.ww
wWWwwwWWw
wW#WwW#Ww
wwWWoWWww
.wwwowww.
.wWWWWWw.
..wWWWw..
""", {'w': 'wood:3', 'W': 'wood_light:4', 'o': 'gold:3'}, 'ink:1'), x - 5, y - 8); return p.trim()
@piece('wa_rocker', (1, 1))
def _():
    v = Vox(2, 1, 34); [v.rod((4, y, 4), (28, y, 1.5), 1.1, D_) or v.rod((28, y, 1.5), (31, y, 4), 1.1, D_) for y in (3, 13)]; [v.box(x, y, 2, x + 2, y + 2, 12, W_) for x in (8, 23) for y in (2, 12)]; v.box(7, 2, 11, 26, 15, 13, ('wood', 4)); [v.box(x, 2, 13, x + 2, 4, 31, W_) for x in (8, 12, 16, 20, 23)]; v.box(7, 1, 29, 26, 4, 32, D_); v.box(8, 4, 13, 25, 14, 14, ('cloth_teal', 3)); [v.box(x, 3, 19, x + 2, 15, 21, ('wood', 4)) for x in (7, 24)]; return done(v).trim()
@piece('wa_kitchenchair', (1, 1))
def _():
    v = Vox(2, 1, 32); [v.box(x, y, 0, x + 2, y + 2, 11, ('cloth_blue', 2)) for x in (8, 22) for y in (3, 12)]; v.box(7, 2, 11, 25, 15, 13, ('cloth_blue', 3)); [v.box(x, 2, 13, x + 2, 4, 29, ('cloth_blue', 3)) for x in (8, 22)]; [v.box(8, 2, z, 24, 4, z + 3, ('cloth_blue', 4)) for z in (18, 25)]; [v.box(x, 1 + (k % 2) * 0, 20 + (k % 2), x + 3, 6, 30, c) for k, (x, c) in enumerate(((9, ('cloth_red', 3)), (12, ('cloth_white', 3)), (15, ('cloth_yellow', 3)), (18, ('cloth_green', 3)), (21, ('cloth_red', 3))))]; return done(v).trim()
@piece('wa_bearchair', (1, 1))
def _():
    """A small chair, taken: a stuffed bear."""
    v = Vox(1, 1, 22); [v.box(x, y, 0, x + 1, y + 1, 7, D_) for x in (3, 12) for y in (4, 12)]; v.box(2, 3, 7, 14, 14, 8, W_); v.box(2, 3, 8, 14, 5, 18, W_); m = done(v); b = asc("""
.bb...bb.
.bBbbbBb.
..bbbbb..
..b#b#b..
..bBBBb..
...b#b...
.bbbbbbb.
bbbBBBbbb
b.bBBBb.b
..bbbbb..
.bbb.bbb.
.bB...Bb.
""", {'b': 'cloth_brown:3', 'B': 'fur_cream:2'}, 'ink:1'); p = Pic(m.w, m.h + 2); p.put(m, 0, 2); p.put(b, m.w / 2 - 5.5, m.h - 21); p.px([(7, m.h - 13), (9, m.h - 13), (8, m.h - 13)], 'cloth_red:3'); return p.trim()
@piece('wa_storyfire', (1, 1), 'campfire', (21, 22), 1.15)
def _():
    p = Pic(48, 46); q = Pic(48, 46); q.mask(q.ell(23, 35, 19, 7.6), 'coal:1'); q.mask(q.ell(23, 35, 14, 5), 'ember:1'); p.put(q, 0, 0); r = random.Random(2)
    def stones(L):
        for a in L: x, y = 23 + math.cos(a) * 18, 35 + math.sin(a) * 6.8; s = Pic(48, 46); s.mask(s.ell(x, y - 1, 4.4, 3.4), 'stone_warm:2'); s.mask(s.ell(x - .8, y - 2, 3, 2), 'stone_warm:4'); s.edge('ink:1'); p.put(s, 0, 0)
    stones((3.5, 4.1, 4.7, 5.3, 5.9)); l = Pic(48, 46); l.line([(12, 36), (32, 28)], 'bark:3', w=4); l.line([(34, 37), (15, 28)], 'bark:2', w=4); l.line([(12, 36), (32, 28)], 'bark:4'); l.edge('bark:0'); p.put(l, 0, 0)
    f = Pic(48, 46); f.poly(chaikin([(12, 35), (10, 25), (15, 27), (15, 14), (20, 19), (23, 4), (28, 16), (33, 11), (32, 24), (37, 22), (35, 35), (23, 39)], 2), 'fire:2'); f.poly(chaikin([(15, 35), (14, 27), (18, 28), (19, 18), (23, 11), (27, 20), (30, 18), (30, 28), (33, 28), (31, 35), (23, 38)], 2), 'fire:3'); f.poly(chaikin([(18, 35), (18, 29), (21, 27), (23, 19), (26, 27), (29, 29), (28, 35), (23, 37)], 2), 'fire:4'); f.mask(f.ell(23, 32, 3, 3.4), 'fire:5'); f.edge('fire:1'); p.put(f, 0, 0); stones((.2, .85, 1.5, 2.1, 2.8)); p.shade(23, 40, 20, 3); return p.trim()


# ------------------------------------------------------------------ Departures
GOOSE = """
.........##.....
........#kk#....
.......#kkkk#...
.......#k#wkko..
.......#kwwk#...
.......#kk##....
.......#kk#.....
.......#kk#.....
.###...#kk#.....
#GGG###gkkg#....
.#GGGGGGgggb#...
.#gGGgGGGggbb#..
..#ggGGgGGgbb#..
...#wwggggbb#...
....#wwwbbb#....
.....##o##o#....
.......o..o.....
......oo.oo.....
"""
GP = {'k': 'hair_black:1', 'w': 'cloth_white:4', 'g': 'bark_pale:1', 'G': 'bark_pale:2', 'b': 'bark_pale:4', 'o': 'gold:2', '#': 'ink:1'}
def goose(extra=None, neck=0):
    """neck 0: as it stands; 1: the head up and forward; 2: looking down at the grass."""
    rows = GOOSE.strip('\n').split('\n'); p = Pic(26, 26)
    if neck == 0: p.put(asc(GOOSE, GP), 4, 6)
    elif neck == 1: p.put(asc('\n'.join(rows[8:]), GP), 4, 14); p.put(asc('\n'.join(rows[:9]), GP), 4, 5)
    else: b = asc('\n'.join(rows[8:]), GP); p.put(b, 4, 14); q = Pic(26, 26); q.px([(x, y) for x, y in ((11, 13), (12, 13), (11, 14), (12, 14))], GP['k']); q.edge('ink:1'); p.put(q, 0, 0); h = asc("....\n.kk.\nkkkk\nk#wk\nkwwk\n.kko\n..oo", GP, 'ink:1'); p.put(h, 15, 11)
    if extra: extra(p, neck)
    return p
def scarf(p, n):
    y = 13 - (n == 1)
    if n != 2: p.box(12, y, 15, y + 2, 'cloth_red:3'); p.box(9, y + 1, 12, y + 3, 'cloth_red:2'); p.px([(8, y + 3), (8, y + 4), (9, y + 4)], 'cloth_red:3')
    else: p.box(12, 13, 15, 15, 'cloth_red:3')
def goggles(p, n):
    if n == 2: return
    y = 9 - (n == 1); p.box(12, y, 17, y + 1, 'leather:3'); p.box(14, y - 1, 17, y + 2, 'gold:4'); p.px([(15, y)], 'ice:4'); p.px([(15, y + 1)], 'ice:3'); p.box(11, y - 3, 16, y - 1, 'leather:3'); p.px([(12, y - 4), (13, y - 4), (14, y - 4)], 'leather:4'); p.px([(11, y - 1), (11, y)], 'leather:2')
def bundle(p, n): p.line([(5, 9), (13, 17)], 'wood_light:3'); q = Pic(26, 26); q.mask(q.ell(4, 9, 3.4, 3.2), 'cloth_blue:3'); q.px([(3, 8), (5, 10), (3, 11)], 'cloth_white:4'); q.px([(6, 6), (7, 6), (6, 5)], 'cloth_blue:4'); q.edge('ink:1'); p.put(q, 0, 0)
GT = [[0, 2.1], [1, .5], [0, 1.4], [2, .9], [0, .3], [2, .7], [0, 2.6]]
def flock(extra=None): return [goose(extra, k) for k in range(3)]
@move('wa_goose', GT)
def _(): return flock()
@move('wa_goose_scarf', GT)
def _(): return flock(scarf)
@move('wa_goose_lead', [[0, 1.6], [1, .8], [0, .6], [1, .3], [0, 2.4]])
def _(): return flock(goggles)
@move('wa_goose_pack', GT)
def _(): return flock(bundle)
@move('wa_windsock', .16)
def _():
    out = []
    for f in range(4):
        p = Pic(52, 74); p.box(8, 8, 11, 70, 'wood:3'); p.box(8, 8, 9, 70, 'wood:4'); p.mask(p.ell(9.5, 7, 2.4, 2.4), 'gold:4'); p.edge('wood:0'); q = Pic(52, 74); x, y = q.grid(); u = (x - 12) / 36; c = 14 + u * 5 + np.sin(u * 5.2 - f * math.pi / 2) * 2.6 * u; w = 6.4 - 3.4 * u; m = (u > 0) & (u < 1) & (np.abs(y - c) < w); b = np.mod(np.floor(u * 6), 2) == 0
        q.mask(m & b, 'cloth_orange:3'); q.mask(m & ~b, 'cloth_white:4'); q.mask(m & b & (y - c < -w * .35), 'cloth_orange:4'); q.mask(m & b & (y - c > w * .4), 'cloth_orange:2'); q.mask(m & ~b & (y - c > w * .4), 'cloth_white:2'); q.edge('ink:1'); p.put(q, 0, 0); p.box(8, 9, 13, 11, 'iron:3'); p.box(8, 18, 13, 20, 'iron:3'); p.shade(9.5, 71, 5, 1.6); out.append(p)
    return out
@flat('wa_runway')
def _():
    """A strip of mown grass with a white line down the middle and an arrow at its end."""
    p = Pic(236, 60); x, y = p.grid(); e = np.sin(x * .17) * 1.3 + np.sin(x * .06 + 1) * 1.4; m = (np.abs(y - 30) < 25 + e * .7) & (x > 5 + np.sin(y * .4) * 2) & (x < 231 + np.sin(y * .5) * 2); lf = TR.leaf_field(236, 60, 7, (6, 1), 236 * 60 // 14); b = np.mod(np.floor(y / 9), 2) == 0; G = 'grass_autumn:%d'
    p.mask(m, G % 5); p.mask(m & b, G % 4); p.mask(m & (lf > .6), G % 6); p.mask(m & (lf < -.7), G % 3); p.mask(m & shift(~m, 1, 0), G % 2); p.mask(m & shift(~m, -1, 0), G % 7); w = (np.abs(y - 30) < 2) & (np.mod(x - 14, 26) < 15) & (x > 14) & (x < 178); a = ((np.abs(y - 30) < 2) & (x > 184) & (x < 206)) | ((x > 204) & (x < 220) & (np.abs(y - 30) < (220 - x) * .72)); p.mask((w | a) & (lf > -.85), 'cloth_white:3'); p.mask((w | a) & (lf > .3), 'cloth_white:4'); return p.trim(False)
@piece('wa_departures', (1, 1))
def _():
    """A board on two posts: a goose, an arrow, the sun."""
    v = Vox(3, 1, 44); [v.box(x, 8, 0, x + 3, 11, 38, W_) for x in (6, 39)]; v.box(2, 9, 14, 46, 12, 40, ('wood_dark', 2)); v.box(3, 11, 15, 45, 13, 39, ('ui_slate', 2), flat=True); v.box(1, 8, 39, 47, 14, 42, W_); v.box(1, 9, 13, 47, 13, 15, W_); p = done(v); x, y = spot(v, p, 4, 12, 37)
    g = asc("""
.......ww......
......wwww.....
.......w.......
w..w...w.......
wwwwwwww.......
.wwwwwww.......
..wwwww........
""", {'w': 'cloth_white:4'}); p.put(g, x + 1, y + 2); q = Pic(p.w, p.h); q.box(x + 16, y + 5, x + 23, y + 7, 'cloth_white:4'); q.poly([(x + 22, y + 2), (x + 27, y + 6), (x + 22, y + 9)], 'cloth_white:4'); X, Y = x + 34, y + 6; q.mask(q.ell(X, Y, 3.6, 3.6), 'gold:4'); [q.px([(X + math.cos(a) * 5.4, Y + math.sin(a) * 5.4), (X + math.cos(a) * 6.2, Y + math.sin(a) * 6.2)], 'gold:4') for a in np.arange(0, 6.28, .785)]; p.put(q, 0, 0)
    for k, c in enumerate(('cloth_green:4', 'cloth_red:4')): yy = y + 14 + k * 5; p.box(x + 1, yy, x + 14, yy + 1, 'cloth_white:2'); p.box(x + 1, yy + 2, x + 9, yy + 3, 'cloth_white:1'); p.box(x + 18, yy, x + 24, yy + 1, 'cloth_white:2'); p.box(x + 32, yy - 1, x + 37, yy + 2, c)
    return p.trim()
@piece('wa_goosebags', (1, 1), solid=False)
def _():
    """What a goose packs: a trunk, a hatbox, a small red case, and a tag on each."""
    p = Pic(34, 34)
    def case(x, y, w, h, c, strap):
        q = Pic(34, 34); q.box(x, y, x + w, y + h, (c, 3)); q.box(x, y, x + w, y + 2, (c, 4)); q.box(x, y + h - 2, x + w, y + h, (c, 2)); q.box(x + w - 2, y + 2, x + w, y + h, (c, 2)); [q.box(X, y, X + 2, y + h, strap) for X in (x + 3, x + w - 5)]; q.px([(x + w // 2 - 1, y + h // 2), (x + w // 2, y + h // 2)], 'gold:4'); q.edge('ink:1'); p.put(q, 0, 0)
    case(3, 20, 17, 11, 'leather', 'leather:1'); q = Pic(34, 34); q.box(9, 17, 15, 18, 'leather:1'); q.px([(9, 18), (14, 18), (9, 19), (14, 19)], 'leather:1'); p.put(q, 0, 0); q = Pic(34, 34); q.box(7, 10, 18, 17, 'cloth_white:4'); q.mask(q.ell(12.5, 17, 5.6, 1.9), 'cloth_white:4'); g = q.solid(); x, y = q.grid(); q.mask(g & (np.mod(x - 7, 4) < 2), 'cloth_teal:3'); q.mask(g & (x > 15) & (np.mod(x - 7, 4) < 2), 'cloth_teal:2'); q.mask(g & (x > 15) & (np.mod(x - 7, 4) >= 2), 'cloth_white:2'); q.mask(q.ell(12.5, 10, 7, 2.8), 'cloth_teal:2'); q.mask(q.ell(12.5, 9, 7, 2.6), 'cloth_teal:4'); q.mask(q.ell(12.5, 9, 4.6, 1.4), 'cloth_teal:3'); q.edge('ink:1'); q.px([(10, 6), (10, 5), (11, 4), (12, 4), (13, 4), (14, 5), (14, 6)], 'straw:3'); p.put(q, 0, 0)
    case(20, 23, 11, 8, 'cloth_red', 'cloth_red:1'); q = Pic(34, 34); q.box(24, 20, 28, 21, 'cloth_red:1'); q.px([(24, 21), (27, 21)], 'cloth_red:1'); q.poly([(21, 25), (25, 27), (24, 31), (20, 29)], 'ui_paper:4'); q.edge('ink:1'); p.put(q, 0, 0); p.px([(22, 28), (23, 28)], 'ui_paper:1'); p.shade(17, 31.5, 14, 1.8); return p.trim()
