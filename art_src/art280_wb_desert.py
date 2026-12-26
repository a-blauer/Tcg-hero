"""1.18.0: the Sunscar Dunes' small places (art280_wilds_b.py, art280_wb_kit.py): a stone hand holding a bath for birds, a wall one of whose lions has walked off, carpets
tied to a rail, a door that is only painted, a pool people take for a mirage, a corn field that popped, an hourglass as tall as a house, a nose, a cactus wedding, and a dune
with a ski lift."""
from art280_wb_kit import *
from art280_wb_steppe import hat


def bird(col, flip=False, up=False):
    """A small bird, 11 x 9."""
    p = Pad(12, 11); p.ball(p.ell(5, 6.4, 3.8, 2.8), col, 3, 5, 5, 4, lo=1); p.flat(p.ell(8.2, 4, 2.1), col, 2); p.px(9, 3, 'ink', 0); p.flat(p.rect(10, 4, 12, 5), 'gold', 3); p.flat(p.poly([(0, 4), (3, 5), (2, 8)]), col, 1); p.px(5, 8, 'fur_cream', 3); p.px(6, 8, 'fur_cream', 3); p.px(7, 7, 'fur_cream', 3); p.ink(); return p


# ------------------------------------------------------------------ the open hand
@pad('wb_hand', 104, 112, foot=[4, 2])
def _(p):
    """A stone hand out of a dune, its palm up, full of water. The birds found it first."""
    f = p.h - 4; R_ = 'stone_warm'; fingers = [([(27, 62), (19, 44), (17, 28), (22, 17)], 7.2, 5.2), ([(41, 58), (36, 36), (36, 18), (41, 7)], 7.4, 5.4), ([(57, 58), (59, 36), (59, 19), (56, 8)], 7.2, 5.2), ([(71, 62), (78, 46), (79, 34)], 6.6, 5.8)]
    for k, (pts, a, b) in enumerate(fingers):
        m = p.stroke(pts, a, b); p.seam(m, R_, 0); p.lay(m, R_, p.tubef(m, 2.5) - (.05 * k), lo=1, hi=5)
        for i in ((1, 2) if k < 3 else (1,)): x, y = pts[i]; q = p.curve((x - 7, y + 2), (x, y + 4), (x + 7, y + 1)) & m; p.flat(q, R_, 1); p.step(p.move(q, 0, 1) & m, 1)
    e = p.poly([(72, 26), (88, 26), (88, 36), (82, 32), (78, 35), (74, 31), (70, 35)]); p.clear(e); q = p.poly([(73, 31), (78, 35), (82, 32), (86, 36), (84, 39), (73, 36)]) & p.on; p.flat(q, R_, 5)      # the little finger broke off long ago
    wrist = p.poly([(33, 78), (66, 78), (70, f + 2), (30, f + 2)]) & (p.yy < f - 3); p.cyl(wrist, R_, 28, 74, lo=1, hi=4); cup = p.blob([(14, 60), (22, 57), (50, 55), (78, 57), (86, 61), (83, 74), (70, 88), (50, 92), (30, 88), (17, 75)], 2); p.seam(cup, R_, 0); p.lay(cup, R_, p.ballf(40, 64, 46, 34, .24), lo=1, hi=4)
    rim = p.ell(50, 61, 35, 9); p.flat(rim, R_, 5); w = p.ell(50, 62, 31.5, 7); p.flat(p.ell(50, 61.2, 32, 7.4), R_, 1); d = ndimage.distance_transform_edt(w); p.lay(w, 'water_teal', 1 - d / 9., lo=3, hi=6, cuts=[.3, .6, .9]); [p.flat(p.rect(x, y, x + l, y + 1) & w, 'water_teal', 7) for x, y, l in ((30, 60, 9), (52, 58, 12), (44, 65, 7), (64, 63, 6))]
    th = p.stroke([(82, 78), (92, 66), (95, 52), (91, 43)], 8, 5.6); p.cast(th, -2, 2); p.seam(th, R_, 0); p.lay(th, R_, p.tubef(th, 2.5) - .08, lo=1, hi=5); q = p.curve((86, 57), (93, 60), (100, 56)) & th; p.flat(q, R_, 1)
    for z in ([(24, 70), (29, 74), (28, 80), (34, 84)], [(62, 72), (59, 78), (63, 82)], [(46, 84), (48, 92), (45, 98)]): p.flat(p.line(*z) & p.on, R_, 1)
    for x, y in ((21, 62), (24, 60), (76, 62)):                       # what the birds have sown
        for k in range(5): p.flat(p.line((x, y), (x - 4 + k * 2, y - 6 - (k % 2) * 3)), 'leaf', 2 + k % 3)
    p.flat(p.line((23, 64), (21, 72), (23, 80)), 'leaf', 3); p.flat(p.line((22, 64), (19, 70)), 'leaf', 2); [p.px(x, y, 'petal_red', 2) for x, y in ((20, 71), (23, 76), (24, 81))]
    p.stick(bird('cloth_blue'), 17, 5); p.stick(bird('cloth_red'), 48, 50, True); p.stick(bird('cloth_yellow'), 84, 32, True)
    p.bank('desert', 34, f + 1, 32, 12, lo=2, hi=6); p.bank('desert', 72, f + 1, 28, 9, lo=2, hi=6, seed=2); [p.flat(p.curve((x, y), (x + 9, y - 2), (x + 18, y)) & p.on, 'desert', 2) for x, y in ((12, f - 2), (40, f - 4), (68, f - 2))]
    p.shadow(51, f + 1, 46, 3.4)


@pad('wb_fingertips', 60, 34, foot=[3, 1])
def _(p):
    """The other hand is down there somewhere. It wears a ring."""
    f = p.h - 4; R_ = 'stone_warm'
    for k, (x, h, r) in enumerate(((11, 11, 5), (24, 18, 6), (38, 20, 6), (50, 13, 5.2))):
        m = p.stroke([(x, f + 3), (x + 1, f - h + r)], r + .8, r); p.seam(m, R_, 0); p.lay(m, R_, p.tubef(m, 2.5) - .04 * k, lo=1, hi=5); n = p.ell(x + 1.5, f - h + 3.4, r * .55, r * .62); p.flat(n, R_, 5); p.flat(n & ~p.move(n, 0, -1), R_, 2); q = p.curve((x - 6, f - h + r + 6), (x, f - h + r + 8), (x + 7, f - h + r + 6)) & m; p.flat(q, R_, 1)
        if k == 2: g = m & (p.yy > f - 7) & (p.yy < f - 2); p.lay(g, 'gold', p.tubef(m, 2.5), lo=2, hi=5); p.flat(g & (p.yy > f - 3), 'gold', 1); p.flat(p.ell(x + .5, f - 5, 3, 3), 'crystal_blue', 2); p.px(x - 1, f - 7, 'crystal_blue', 4); p.px(x, f - 7, 'crystal_blue', 4)
    p.clear(p.yy > f - 1); p.bank('desert', 18, f + 1, 17, 5, lo=2, hi=6); p.bank('desert', 43, f + 1, 16, 4.4, lo=2, hi=6); p.shadow(30, f, 26, 2)


# ------------------------------------------------------------------ the lion that left
def lion_shape(p, x, y):
    """A lion walking to the right: (all of him, his mane), 38 x 26 with his feet at y."""
    B = p.poly([(x + 6, y - 19), (x + 12, y - 21), (x + 24, y - 20), (x + 27, y - 9), (x + 24, y - 8), (x + 12, y - 9), (x + 7, y - 9)]); 
    for a, b, c, d in ((7, -12, 3, 0), (11, -11, 13, 0), (22, -10, 19, 0), (26, -11, 30, 0)): B |= p.poly([(x + a - 2, y + b), (x + a + 3, y + b), (x + c + 3, y), (x + c - 1, y)]) | p.rect(x + c - 1, y - 2, x + c + 5, y)
    B |= p.stroke([(x + 7, y - 18), (x + 1, y - 19), (x - 1, y - 25), (x + 3, y - 27)], 1.1) | p.ell(x + 3.5, y - 27.5, 2.2, 1.8)
    M = p.ell(x + 28, y - 19, 7.4, 8.4) | p.poly([(x + 22, y - 18), (x + 34, y - 14), (x + 27, y - 7)]); H = p.ell(x + 32, y - 21, 4.6, 4.4) | p.rect(x + 33, y - 21, x + 39, y - 17); return B | M | H, M, H
def lion(p, x, y):
    A, M, H = lion_shape(p, x, y); p.lay(A, 'gold', p.ballf(x + 14, y - 20, 26, 22), lo=2, hi=4); p.lay(M & ~H, 'cloth_orange', p.ballf(x + 25, y - 22, 9, 12), lo=1, hi=2); [p.flat(p.line((x + 24 + k * 3, y - 25), (x + 23 + k * 3, y - 9)) & M & ~H, 'cloth_orange', 0) for k in range(3)]
    p.px(x + 34, y - 22, 'ink', 0); p.px(x + 38, y - 20, 'ink', 1); p.flat(p.rect(x + 35, y - 18, x + 38, y - 17), 'gold', 1); p.flat(p.ell(x + 29.5, y - 26, 1.6), 'gold', 3); p.flat(p.curve((x + 13, y - 11), (x + 18, y - 9), (x + 23, y - 11)), 'gold', 1); p.flat(p.ell(x + 3.5, y - 27.5, 2.2, 1.8), 'cloth_orange', 1)


@pad('wb_tilewall', 152, 88, foot=[9, 1])
def _(p):
    """A wall of blue glazed brick from a gate that is gone, golden lions walking along it. One of them has walked off it."""
    f = p.h - 4; x0, x1 = 6, 146
    m = p.poly([(x0, 26), (12, 20), (22, 22), (30, 12), (48, 14), (56, 9), (84, 10), (92, 15), (110, 13), (118, 21), (132, 19), (140, 30), (x1, 34), (x1, f + 1), (x0, f + 1)]); b = p.rect(0, 26, 152, 30) | p.rect(0, f - 14, 152, f - 10)
    p.lay(m, 'cloth_blue', .62 - (p.xx - 76) * .0016 + .1 * (np.floor(p.yy / 4) * 7 % 5 / 5 - .4), lo=1, hi=2, cuts=[.62], clean=12)
    for j, y in enumerate(range(10, f, 4)): p.flat(p.rect(0, y, 152, y + 1) & m, 'cloth_blue', 0); [p.flat(p.rect(x, y, x + 1, y + 4) & m, 'cloth_blue', 0) for x in range(2 + (j % 2) * 5, 152, 10)]
    for k in range(26): x, y = p.rng.randrange(x0 + 2, x1 - 10), 11 + 4 * p.rng.randrange(0, 16); p.flat(p.rect(x // 10 * 10 + 3, y, x // 10 * 10 + 11, y + 1) & m, 'cloth_blue', 3)
    for y in (22, f - 15):                                            # two bands of daisies between gold lines
        q = p.rect(0, y, 152, y + 11) & m; p.flat(q, 'cloth_teal', 1); p.flat(p.rect(0, y, 152, y + 1) & m, 'gold', 4); p.flat(p.rect(0, y + 10, 152, y + 11) & m, 'gold', 2)
        for x in range(13, 146, 11):
            for a, c in ((0, -3), (0, 3), (-3, 0), (3, 0), (-2, -2), (2, -2), (-2, 2), (2, 2)): p.flat(p.rect(x + a, y + 5 + c, x + a + 1, y + 6 + c) & m & q, 'cloth_white', 3)
            p.flat(p.rect(x - 1, y + 4, x + 2, y + 7) & m & q, 'cloth_white', 4); p.flat(p.rect(x, y + 5, x + 1, y + 6) & m & q, 'gold', 3)
    top = m & ~p.move(m, 0, 2); p.flat(top, 'sandstone', 4); p.flat(p.move(top, 0, 2) & m & ~top, 'sandstone', 2); end = p.rect(x1 - 5, 0, 152, 90) & m; p.lay(end, 'sandstone', .4, lo=1, hi=3); [p.flat(p.rect(x1 - 5, y, x1, y + 1) & m, 'sandstone', 0) for y in range(34, f, 5)]
    lion(p, 13, f - 19); lion(p, 57, f - 19)
    A, M, H = lion_shape(p, 101, f - 19); p.flat(p.grow(A) & ~A, 'cloth_blue', 0); p.lay(A, 'sandstone', .5 + .1 * p.field(4, 5, 3), lo=2, hi=3, cuts=[.52], clean=8); [p.flat(p.rect(90, y, 146, y + 1) & A, 'sandstone', 1) for y in range(f - 45, f - 18, 5)]; [p.flat(p.rect(x + (j % 2) * 4, y, x + 1 + (j % 2) * 4, y + 5) & A, 'sandstone', 1) for j, y in enumerate(range(f - 45, f - 18, 5)) for x in range(98, 146, 8)]; p.flat(A & ~p.move(A, 1, 1), 'sandstone', 0)      # the bare brick where he was, sunk a little
    for x, y, w in ((34, 30, 9), (88, 50, 7), (60, 12, 8)): q = p.rect(x, y, x + w, y + 7) & m & (p.r == p_i('cloth_blue')); p.flat(q, 'sandstone', 2); p.flat(q & ~p.move(q, 1, 1), 'sandstone', 1)
    p.bank('desert', 26, f + 1, 24, 8, lo=2, hi=6); p.bank('desert', 128, f + 1, 22, 6, lo=2, hi=6); p.bank('desert', 74, f + 1, 22, 3.4, lo=2, hi=6); p.shadow(76, f + 1, 70, 3)
def p_i(n): return list(RAMPS).index(n)


@pad('wb_goldlion', 60, 38, foot=[3, 1])
def _(p):
    """He is asleep in the shade, made of forty golden tiles, each no bigger than a hand."""
    f = p.h - 4; b = p.blob([(4, f - 6), (7, f - 17), (20, f - 22), (34, f - 18), (41, f - 8), (38, f + 1), (6, f + 1)], 2) & (p.yy < f + 1); p.lay(b, 'gold', p.ballf(16, f - 16, 26, 20), lo=2, hi=4)
    for x in (12, 20, 28): p.flat(p.curve((x + 2, f - 22), (x, f - 12), (x + 3, f)) & b, 'gold', 1)
    p.flat(p.curve((4, f - 9), (20, f - 13), (38, f - 9)) & b, 'gold', 1); h = p.ell(13, f - 4, 10, 6.4) & (p.yy < f + 1); p.flat(p.grow(h) & ~h & b, 'gold', 0); p.lay(h, 'gold', p.ballf(10, f - 8, 12, 10), lo=2, hi=4)
    t = p.stroke([(5, f - 1), (1, f - 8), (7, f - 14), (14, f - 11)], 1.3); p.seam(t, 'gold', 0); p.flat(t, 'gold', 4); q = p.ell(15, f - 11, 3, 2.4); p.flat(q, 'cloth_orange', 1); w = p.stroke([(30, f - 1), (52, f - 1)], 2.8) & (p.yy < f + 1); p.flat(w, 'gold', 4); p.flat(w & (p.yy > f - 1), 'gold', 2); [p.flat(p.rect(x, f - 2, x + 1, f + 1), 'gold', 0) for x in (49, 52)]
    M = p.ell(41, f - 13, 12.4, 12); p.seam(M, 'cloth_orange', 0); p.lay(M, 'cloth_orange', p.ballf(36, f - 18, 15, 15), lo=1, hi=2)
    for k in range(14): t = k * 6.283 / 14; p.flat(p.line((int(41 + 7 * math.cos(t)), int(f - 13 + 7 * math.sin(t))), (int(41 + 13 * math.cos(t)), int(f - 13 + 12.6 * math.sin(t)))) & M, 'cloth_orange', 0)
    [(p.flat(p.ell(x, f - 19, 2.6), 'gold', 3), p.flat(p.ell(x, f - 18.6, 1.2), 'cloth_orange', 0)) for x in (34, 48)]
    H = p.rrect(34, f - 19, 49, f - 4, 4); p.flat(p.grow(H) & ~H & M, 'cloth_orange', 0); p.lay(H, 'gold', p.ballf(39, f - 15, 11, 12), lo=3, hi=5); z = p.ell(41.5, f - 7, 4.6, 3); p.flat(z, 'gold', 5); p.flat(p.poly([(39, f - 11), (44, f - 11), (41.5, f - 8)]), 'bark', 1); p.flat(p.rect(41, f - 8, 42, f - 6), 'bark', 1); p.flat(p.line((38, f - 5), (41, f - 6), (45, f - 5)), 'gold', 1)
    p.flat(p.line((35, f - 13), (36, f - 12), (38, f - 12)) | p.line((45, f - 12), (47, f - 12), (48, f - 13)), 'bark', 0); p.shadow(28, f + 1, 27, 2.4)


@pad('wb_pawprints', 176, 66, lies=True)
def _(p):
    """Four paws, no hurry, out of the wall and down to the shade."""
    path = curve_pts([(10, 8), (36, 24), (68, 26), (100, 40), (132, 38), (166, 54)])
    for i, k in enumerate(range(0, len(path) - 6, 13)):
        x, y = path[k]; a, b = path[k + 5]; L_ = math.hypot(a - x, b - y) or 1; ux, uy = (a - x) / L_, (b - y) / L_; nx, ny = -uy, ux; s = 4.2 if i % 2 else -4.2; cx, cy = x + nx * s + .5, y + ny * s + .5
        q = p.ell(cx - ux, cy - uy, 3.2, 2.6)
        for t, g in ((-3.2, 2.2), (-1.1, 3.9), (1.2, 3.9), (3.3, 2.2)): q |= p.ell(cx + ux * g + nx * t, cy + uy * g * .9 + ny * t, 1.15, 1.05)
        p.flat(q, 'desert', 1, line=False); p.flat(p.move(q, 1, 1) & ~q & (p.a == 0), 'desert', 6, line=False)


@pad('wb_tiles', 34, 22, foot=[1, 1])
def _(p):
    """Blue tiles somebody has picked out of the sand and stacked, meaning to put them back."""
    f = p.h - 4
    for x, n, c in ((4, 3, 'cloth_blue'), (14, 5, 'cloth_blue'), (24, 2, 'cloth_teal')):
        for k in range(n): y = f - k * 3; p.flat(p.rect(x + (k % 2), y - 2, x + 9 + (k % 2), y + 1), c, 1 + (k % 2)); p.flat(p.rect(x + (k % 2), y - 2, x + 9 + (k % 2), y - 1), c, 3)
        y = f - n * 3 + 1; p.flat(p.poly([(x + 1, y), (x + 3, y - 3), (x + 11, y - 3), (x + 9, y)]), c, 3 if n != 5 else 2); (p.px(x + 6, y - 2, 'gold', 4), p.px(x + 5, y - 2, 'gold', 3)) if n == 5 else None
    p.shadow(17, f + 1, 14, 1.8)


# ------------------------------------------------------------------ the carpet stop
def carpet(name, field, rim, fig, tie, wave=0., tongue=False):
    @pad(name, 60, 66, foot=[3, 1], bob=2)
    def _(p):
        """A carpet that hangs in the air at the height of a saddle, tied up by one corner."""
        T = lambda u, v: (8 + u * 44 - v * 2, 22 + v * 17 + 2.2 * math.sin(u * 5.2 + wave) * (1 - .3 * v))
        pts = [T(k / 14, 0) for k in range(15)] + [T(1 - k / 14, 1) for k in range(15)]; m = p.poly(pts); u = (p.xx - 7) / 44; v = (p.yy - 22 - 2.2 * np.sin(u * 5.2 + wave)) / 17; lt = .62 + .3 * np.cos(u * 5.2 + wave)
        under = p.move(m, 0, 2) & ~m; p.flat(under, rim, 0); p.lay(m, rim, lt, lo=2, hi=3); q = m & (u > .06) & (u < .95) & (v > .12) & (v < .86); p.lay(q, fig, lt, lo=2, hi=3); q2 = m & (u > .10) & (u < .91) & (v > .22) & (v < .76); p.lay(q2, field, lt, lo=1, hi=2)
        for k in range(3):
            a = .26 + k * .245; d = np.abs(u - a) * 2.4 + np.abs(v - .49) * 1.1; p.lay(q2 & (d < .30), fig, lt, lo=2, hi=3); p.lay(q2 & (d < .17), rim, lt, lo=1, hi=2)
        for k in range(8): x, y = T(0, k / 7); p.flat(p.rect(int(x) - 4, int(y), int(x) + 1, int(y) + 1), 'cloth_white', 3 - k % 2); x, y = T(1, k / 7); p.flat(p.rect(int(x), int(y), int(x) + 4, int(y) + 1), 'cloth_white', 3 - k % 2)
        for u_, v_ in ((0, 1), (1, 1)): x, y = T(u_, v_); p.flat(p.rect(int(x) - 1, int(y), int(x) + 2, int(y) + 3), 'gold', 3); p.flat(p.rect(int(x) - 1, int(y) + 3, int(x) + 2, int(y) + 6), 'gold', 2)      # tassels
        x, y = T(tie, 0); p.flat(p.curve((int(x), int(y)), (int(x) + 2, int(y) - 9), (30, 0)), 'straw', 2)
carpet('wb_carpet_red', 'cloth_red', 'cloth_yellow', 'cloth_navy', .3, .2); carpet('wb_carpet_blue', 'cloth_blue', 'cloth_teal', 'cloth_white', .6, 2.4); carpet('wb_carpet_green', 'cloth_purple', 'cloth_pink', 'cloth_yellow', .45, 4.)


@pad('wb_shade', 48, 16, lies=True)
def _(p): p.glaze(p.ell(24, 8, 21, 5.4), 'shadow', 0); p.a[p.ell(24, 8, 21, 5.4) & ~p.ell(24, 8, 17, 4)] = int(255 * SHADOW_ALPHA * .5)


@pad('wb_carpetrail', 172, 34, foot=[11, 1])
def _(p):
    """The hitching rail, polished by a great many knots."""
    f = p.h - 4
    for x in (8, 58, 113, 163): p.cyl(p.rect(x - 3, 6, x + 4, f + 1), 'wood', x - 3, x + 4, lo=1, hi=4); p.ball(p.ell(x + .5, 5, 4, 2.6), 'gold', x - 1, 4, 5, 4, lo=2); p.bank('desert', x, f + 1, 8, 3, lo=2, hi=6)
    r = p.rect(4, 12, 168, 18); p.cast(r, 0, 2); p.lay(r, 'wood', .95 - (p.yy - 12) / 7, lo=1, hi=4); p.flat(p.rect(4, 18, 168, 19) & p.on, 'wood', 0)
    for x in (18, 23, 84, 89, 148): p.flat(p.rect(x, 11, x + 3, 19), 'straw', 2); p.flat(p.rect(x, 11, x + 1, 19), 'straw', 3); p.flat(p.line((x + 1, 19), (x, 24)), 'straw', 2)
    p.shadow(86, f + 1, 78, 2)


@pad('wb_carpetroll', 50, 26, foot=[3, 1])
def _(p):
    """This one is rolled up, with a pillow. It was up late."""
    f = p.h - 4; m = p.rrect(12, f - 9, 46, f + 1, 3); p.lay(m, 'cloth_green', .95 - (p.yy - f + 9) / 11, lo=1, hi=3); [p.flat(p.rect(x, f - 9, x + 3, f + 1) & m, 'cloth_yellow', s) for x, s in ((17, 3), (39, 3))]; [p.flat(p.poly([(x, f - 4), (x + 3, f - 7), (x + 6, f - 4), (x + 3, f - 1)]) & m, 'cloth_red', 2) for x in (23, 31)]
    e = p.ell(13, f - 4, 4.4, 5); p.flat(e, 'cloth_green', 1); p.flat(e & ~p.ell(13, f - 4, 3.2, 3.8), 'cloth_yellow', 3); p.flat(p.ell(13.4, f - 4, 1.6, 2), 'cloth_red', 1); [p.flat(p.rect(46, y, 49, y + 1), 'cloth_white', 3) for y in range(f - 8, f + 1, 2)]
    q = p.ell(7, f - 1, 6, 3) & (p.yy < f + 1); p.ball(q, 'cloth_white', 5, f - 3, 7, 4, lo=2); p.write(20, 3, 'Z', 'cloth_white', 4) if 'Z' in FONT else None; p.shadow(27, f + 1, 22, 2)


@pad('wb_beater', 40, 42, foot=[1, 1])
def _(p):
    """A rack of what a carpet needs: a beater, a soft brush, a hard brush, a comb for the fringe."""
    f = p.h - 4; [p.cyl(p.rect(x, 8, x + 3, f + 1), 'wood', x, x + 3, lo=1, hi=4) for x in (5, 32)]; r = p.rect(3, 9, 37, 13); p.lay(r, 'wood', .9 - (p.yy - 9) / 6, lo=1, hi=4); p.lay(p.rect(5, f - 7, 35, f - 4), 'wood', .5, lo=1, hi=3)
    p.flat(p.rect(12, 12, 13, 24), 'straw', 1); [p.flat(p.ell(x, y, 3.4, 3.2) & ~p.ell(x, y, 2, 1.8), 'straw', 3) for x, y in ((10, 27), (15, 27), (12.5, 31))]; p.flat(p.rect(21, 12, 22, 20), 'wood_light', 2); p.flat(p.rect(19, 20, 24, 23), 'wood_light', 3); p.flat(p.rect(19, 23, 24, 26), 'cloth_white', 2); p.flat(p.rect(28, 12, 29, 18), 'wood_light', 2); p.flat(p.rect(26, 18, 31, 21), 'cloth_red', 2); [p.px(x, y, 'bark_pale', 3) for x in (26, 28, 30) for y in (21, 22, 23)]; p.shadow(20, f + 1, 16, 2)


# ------------------------------------------------------------------ the painted door
@pad('wb_sunkstair', 100, 84, foot=[6, 3], sunk=True)
def _(p):
    """A stair cut down into the rock, to a door. The door is paint: half of it is done, the other half is still charcoal."""
    f = p.h - 4; R_ = 'sandstone'; r = p.rng; pit = p.rect(17, 14, 83, f + 1)
    lip = p.blob([(9, 13), (13, 7), (30, 9), (46, 6), (60, 9), (78, 6), (89, 9), (92, 22), (88, 40), (92, 58), (89, f + 1), (9, f + 1), (12, 60), (8, 42), (12, 28)], 2) & (p.yy < f + 1); p.lay(lip, 'desert', .72 - (p.xx - 50) * .003 - (p.yy - 40) * .002 + .08 * p.field(5, 5, 3), lo=4, hi=7, clean=9); p.noline |= lip; p.flat(lip & ~p.move(lip, 0, -1), 'desert', 2, line=False); p.flat(lip & ~p.move(lip, -1, 0), 'desert', 2, line=False)      # the sand, dug out and thrown up round it
    p.flat(pit, R_, 0); wall = p.rect(17, 14, 83, 62); p.lay(wall, R_, .74 - (p.yy - 14) * .004, lo=1, hi=3, cuts=[.4, .72], clean=9); p.flat(p.rect(17, 14, 83, 17), R_, 0); p.flat(p.rect(17, 17, 83, 19), R_, 1)
    [p.flat(p.rect(17, y, 83, y + 1) & wall, R_, 1) for y in range(23, 62, 9)]; [p.flat(p.rect(x + (j % 2) * 7, y, x + 1 + (j % 2) * 7, y + 9) & wall, R_, 1) for j, y in enumerate(range(14, 62, 9)) for x in range(24, 82, 15)]
    p.flat(p.rect(17, 14, 20, f + 1), R_, 0); p.flat(p.rect(80, 14, 83, f + 1), R_, 1)
    # the plaster, and the door on it
    pl = p.rrect(29, 19, 71, 62, 2); p.flat(pl, 'cloth_white', 3); p.flat(p.rect(50, 19, 71, 62) & pl, 'cloth_white', 2); D = p.rect(35, 32, 65, 62) | (p.ell(50, 33, 15, 11) & (p.yy < 34)); A = p.grow(D, 3) & pl & ~D; L_ = p.xx < 50
    p.flat(D & L_, 'cloth_teal', 2); p.flat(D & L_ & (p.xx < 38), 'cloth_teal', 3); [p.flat(p.rect(x, 20, x + 1, 62) & D & L_, 'cloth_teal', 1) for x in (40, 45, 49)]; p.flat(A & L_, 'cloth_red', 2); [p.flat(A & L_ & (np.abs(np.arctan2(p.yy - 36, p.xx - 50) - t) < .10), 'cloth_yellow', 3) for t in (-3.05, -2.75, -2.45, -2.15, -1.85, -1.65)]
    for y in (40, 52): p.flat(p.rect(35, y, 48, y + 2) & D, 'gold', 3); p.flat(p.rect(35, y + 1, 48, y + 2) & D, 'gold', 1)
    e = (D & ~p.thin(D)) | (p.grow(D, 3) & ~p.grow(D, 2) & pl); p.flat(e & ~L_, 'cloth_gray', 1); [p.flat(p.rect(x, 24, x + 1, 62) & D & ~L_, 'cloth_gray', 2) for x in (55, 60)]; [p.flat(p.rect(50, y, 64, y + 1) & D, 'cloth_gray', 2) for y in (40, 42, 52, 54)]
    p.ball(p.ell(46.5, 48, 2), 'gold', 46, 47, 3, 3, lo=2); p.flat(p.ell(47.5, 50, 1.6, 1.6) & (p.yy > 49), 'cloth_teal', 0); p.flat(p.rect(49, 36, 53, 37) | p.rect(49, 44, 52, 45) | p.rect(49, 57, 54, 58), 'cloth_teal', 2)      # where the brush stopped
    sh = (p.rect(17, 14, 83, 24) | (p.rect(17, 14, 60, 62) & (p.xx < 27 + (62 - p.yy) * .08))) & p.on; p.step(sh, -1, lo=0)            # the shade of the edge above, which says how deep it is
    for k in range(6):                                                # the steps, down toward it, each darker than the one before
        y = f - 3 - k * 4; q = p.rect(20, y - 1, 80, y + 4); p.flat(q, R_, 4 - (k + 1) // 2); p.flat(p.rect(20, y - 1, 80, y), R_, 5 - (k + 1) // 2); p.flat(p.rect(20, y + 3, 80, y + 4), R_, max(0, 2 - k // 2))
    p.flat(p.rect(20, 62, 80, 64), R_, 0); [p.flat(p.ell(x, y, a, b), c, 3) for x, y, a, b, c in ((34, f - 4, 2.6, 1.4, 'cloth_teal'), (38, f - 9, 1.5, 1, 'cloth_teal'), (57, f - 6, 2, 1.2, 'cloth_red'), (60, f - 13, 1.4, .9, 'cloth_yellow'), (45, f - 15, 1.6, .9, 'cloth_red'))]
    for x, l, w in ((24, 9, 4), (62, 13, 5), (72, 6, 3)): q = p.poly([(x - w, 14), (x + w, 14), (x + 1, 14 + l), (x - 1, 14 + l)]); p.flat(q, 'desert', 4); p.flat(q & (p.xx < x), 'desert', 5)      # it runs back in, a little, all day
    for x in (17, 80): p.bank('desert', x + 1, f + 1, 9, 6, lo=3, hi=6)


@pad('wb_paints', 46, 26, foot=[2, 1])
def _(p):
    """Six pots, four brushes, one cloth that used to be white."""
    f = p.h - 4; c = p.poly([(5, f - 6), (39, f - 7), (43, f + 1), (2, f + 1)]); p.flat(c, 'cloth_white', 3); p.flat(c & (p.yy > f), 'cloth_white', 1); [p.flat(p.ell(x, y, a, a * .6) & c, r, 3) for x, y, a, r in ((12, f - 1, 2.4, 'cloth_teal'), (33, f - 2, 2, 'cloth_red'), (23, f, 1.6, 'cloth_yellow'))]
    for x, y, r in ((8, f - 5, 'cloth_teal'), (17, f - 7, 'cloth_red'), (26, f - 5, 'cloth_yellow'), (35, f - 7, 'cloth_blue')): m = p.rect(x - 4, y - 5, x + 4, y + 1) | (p.ell(x, y + .5, 4, 1.8) & (p.yy > y)); p.cyl(m, 'clay', x - 4, x + 4, lo=1, hi=4); p.flat(p.ell(x, y - 5, 4, 1.8), 'clay', 4); p.flat(p.ell(x, y - 5, 3, 1.2), r, 3); p.flat(p.rect(x - 4, y - 3, x - 2, y) | p.rect(x + 1, y - 4, x + 2, y - 1), r, 2)
    p.flat(p.line((19, f - 13), (24, f - 20)), 'wood_light', 3); p.flat(p.line((25, f - 20), (26, f - 21)), 'cloth_red', 2); p.flat(p.line((36, f - 13), (33, f - 19)), 'wood_light', 2); p.flat(p.line((10, f - 1), (20, f + 0)), 'wood_light', 2); p.shadow(23, f + 1, 21, 2)


def easel(name, draw):
    @pad(name, 40, 52, foot=[1, 1])
    def _(p):
        f = p.h - 4; [p.lay(p.stroke(q, 1.4), 'wood', .6 + (.2 if q[0][0] < 20 else -.2), lo=1, hi=4) for q in ([(20, 5), (20, f - 6)], [(18, 6), (7, f)], [(22, 6), (33, f)])]; b = p.rect(6, 11, 34, 34); p.cast(b, 1, 2); p.flat(b, 'ui_paper', 3); p.flat(b & ~p.rect(6, 11, 33, 33), 'ui_paper', 1); draw(p); p.lay(p.rect(4, 34, 36, 37), 'wood', .8, lo=2, hi=4); p.flat(p.rect(4, 36, 36, 37), 'wood', 1); p.shadow(20, f + 1, 15, 2)
def _nose_sketch(p): p.flat(p.curve((18, 14), (17, 22), (12, 28), (15, 30)) | p.curve((22, 14), (23, 22), (28, 28), (25, 30)) | p.curve((15, 30), (20, 31), (25, 30)), 'cloth_gray', 1); [p.flat(p.ell(x, 28.5, 1.6, 1), 'cloth_gray', 0) for x in (16.5, 23.5)]; p.flat(p.line((9, 13), (9, 31)), 'cloth_red', 2); p.flat(p.line((8, 13), (11, 13)) | p.line((8, 31), (11, 31)), 'cloth_red', 2); [p.flat(p.rect(29, y, 32, y + 1), 'cloth_gray', 2) for y in (15, 17, 19)]
easel('wb_easel_nose', _nose_sketch)


# ------------------------------------------------------------------ the pool that is really there
@pad('wb_pool', 132, 68, foot=[8, 3], sunk=True)
def _(p):
    """Clear water in a ring of stones, two lilies, a tiled step to put your feet on."""
    f = p.h - 4; w = p.blob([(10, 34), (18, 18), (42, 10), (70, 12), (96, 8), (118, 20), (124, 38), (110, 54), (82, 58), (54, 54), (28, 57), (12, 48)], 2); rim = p.grow(w, 5) & (p.yy < f + 1); p.lay(rim, 'sandstone', .5, lo=2, hi=4); r = p.rng
    for k in range(48):                                               # the stones round it, one after another
        t = k / 48 * 6.283; x = 67 + math.cos(t) * 90; y = 33 + math.sin(t) * 60; q = [(x + (67 - x) * i / 80, y + (33 - y) * i / 80) for i in range(80)]; z = next(((a, b) for a, b in q if 0 <= int(b) < p.h and 0 <= int(a) < p.w and p.grow(w, 3)[int(b), int(a)]), None)
        if z: a, b = z; e = p.ell(a, b, r.uniform(4, 5.4), r.uniform(2.8, 3.6)) & (p.yy < f + 1); p.flat(p.grow(e) & ~e & rim, 'sandstone', 1); p.ball(e, 'sandstone', a - 1, b - 2, 6, 4.6, lo=2, hi=5)
    p.flat(p.grow(w) & ~w, 'sandstone', 1); d = ndimage.distance_transform_edt(w); p.lay(w, 'water_teal', 1.02 - d / 24., lo=3, hi=7, cuts=[.2, .42, .66, .9], clean=10); p.flat(w & ~p.move(w, 0, 2), 'water_teal', 1)
    for x, y, l in ((30, 24, 14), (58, 20, 9), (84, 28, 16), (44, 38, 10), (68, 44, 14), (96, 42, 9), (24, 42, 8), (102, 20, 8)): p.flat(p.rect(x, y, x + l, y + 1) & w, 'foam', 1); p.flat(p.rect(x + 3, y + 2, x + l + 3, y + 3) & w, 'water_teal', 7)
    for x, y in ((92, 17), (36, 47)): q = p.ell(x, y, 6, 2.8) & ~p.poly([(x, y), (x + 7, y - 3), (x + 7, y)]); p.flat(q, 'leaf', 2); p.flat(q & (p.yy < y - .5), 'leaf', 3); p.flat(p.ell(x - 1, y - 2, 2, 1.8), 'cloth_pink', 3); p.px(x - 1, y - 3, 'cloth_pink', 4)
    s = p.poly([(56, 49), (78, 49), (80, f + 1), (54, f + 1)]); p.flat(s, 'cloth_white', 3); [p.flat(p.rect(x, y, x + 3, y + 3) & s, 'cloth_blue', 2 + (x // 3 + y // 3) % 2) for j, y in enumerate(range(50, f, 5)) for x in range(56 + (j % 2) * 4, 79, 8)]; p.flat(p.rect(54, f, 80, f + 1) & s, 'cloth_white', 1); p.shadow(67, f + 1, 58, 2)


@pad('wb_parasol', 72, 72, foot=[1, 1])
def _(p):
    """A striped parasol, its pole stuck in the sand by somebody who meant to stay."""
    f = p.h - 4; c = 36; p.flat(p.rect(c - 1, 22, c + 2, f + 1), 'wood_light', 3); p.flat(p.rect(c + 1, 22, c + 2, f + 1), 'wood_light', 1); m = p.blob([(4, 30), (10, 16), (24, 6), (c, 3), (48, 6), (62, 16), (68, 30), (52, 26), (c, 29), (20, 26)], 2); a = np.arctan2(p.xx - c, 46 - p.yy); k = np.floor((a + 1.5) / .334).astype(int); q = p.ballf(26, 12, 48, 30, .3)
    p.lay(m, 'cloth_white', q, lo=1, hi=4); p.lay(m & (k % 2 == 0), 'cloth_red', q, lo=1, hi=3); e = p.poly([(4, 28), (20, 24), (c, 27), (52, 24), (68, 28), (68, 34), (4, 34)]) & m & (p.yy > 25); p.step(e, -1, lo=1)
    [p.flat(p.poly([(x - 4, y), (x + 4, y), (x, y + 5)]), 'cloth_red' if i % 2 else 'cloth_white', 2 if i % 2 else 3) for i, (x, y) in enumerate(((9, 28), (18, 26), (27, 27), (36, 28), (45, 27), (54, 26), (63, 28)))]; p.ball(p.ell(c + .5, 2.6, 2.4), 'gold', c, 2, 3, 3, lo=2); p.bank('desert', c, f + 1, 9, 4, lo=2, hi=6); p.shadow(c, f + 1, 10, 2)


@pad('wb_deckchair', 38, 40, foot=[1, 1])
def _(p):
    """A deck chair, facing you."""
    f = p.h - 4; [p.lay(p.stroke(q, 1.3), 'wood_light', .75 - i * .1, lo=1, hi=3) for i, q in enumerate(([(8, 4), (5, f)], [(30, 4), (33, f)], [(9, 24), (3, f - 2)], [(29, 24), (35, f - 2)]))]
    for x0, y0, x1, y1, d in ((8, 5, 30, 24, 0), (7, 24, 31, 32, 1)): q = p.poly([(x0, y0), (x1, y0), (x1 + d, y1), (x0 - d, y1)]); p.flat(q, 'cloth_white', 3 - d * 0); [p.flat(p.rect(x, y0, x + 4, y1) & q, 'cloth_teal', 3 - d) for x in range(8, 32, 8)]
    p.flat(p.rect(7, 23, 31, 25), 'cloth_white', 1); p.lay(p.rect(5, 31, 33, 34), 'wood_light', .8, lo=1, hi=3); p.flat(p.rect(5, 33, 33, 34), 'wood_light', 0); p.lay(p.rect(6, 3, 32, 6), 'wood_light', .9, lo=1, hi=3); p.shadow(19, f + 1, 16, 2)


@pad('wb_drink', 24, 32, foot=[1, 1])
def _(p):
    """A small round table with a tall glass on it, a slice of something on the rim, and it is still cold."""
    f = p.h - 4; p.flat(p.rect(11, 18, 13, f), 'wood', 2); p.flat(p.ell(12, f - .5, 5, 1.6), 'wood', 2); p.flat(p.ell(12, 17, 9, 3.6), 'wood', 2); p.flat(p.ell(12, 16, 9, 3.4), 'wood_light', 3); m = p.poly([(8, 6), (15, 6), (14, 16), (9, 16)]); p.flat(p.grow(m), 'cloth_navy', 0); p.flat(m, 'cloth_orange', 3); p.flat(m & (p.yy < 9), 'cloth_red', 3); p.flat(m & (p.xx < 9.6), 'cloth_yellow', 4); p.flat(p.rect(10, 9, 12, 11), 'foam', 1); p.flat(p.line((12, 6), (15, 0)), 'cloth_white', 4); p.flat(p.ell(8, 5, 2.4), 'petal_yellow', 2); p.flat(p.ell(8, 5, 1.2), 'petal_yellow', 4); p.shadow(12, f + 1, 8, 1.8)


# ------------------------------------------------------------------ the popped field
def puff(p, x, y, r=2.6, k=0):
    """One piece of popcorn: three or four lobes and the brown of its skin."""
    m = p.none()
    for i, (dx, dy, s) in enumerate(((-1, .3, 1.), (1., -.4, .95), (.1, 1.1, .8), (.2, -1.2, .75))[:3 + k % 2]): m |= p.ell(x + dx * r * .75, y + dy * r * .7, r * s, r * s * .9)
    p.flat(p.grow(m) & ~m & p.on, 'wheat', 1); p.lay(m, 'cloth_white', p.ballf(x - r * .7, y - r * .7, r * 2.6, r * 2.4, .3), lo=2, hi=4, clean=0); p.px(x + (k % 3 - 1), y + 1, 'petal_yellow', 2 + k % 2)
    if k % 4 == 0: p.px(x + 1, y, 'wheat', 1)
    return m


def stalk(p, x, f, h, seed=0, popped=True):
    """A stalk of corn, and what the sun did to it."""
    r = random.Random(seed); s = p.stroke([(x, f), (x + r.uniform(-1.5, 1.5), f - h)], 1.6, 1.); p.seam(s, 'leaf', 0); p.lay(s, 'leaf', p.tubef(s), lo=2, hi=5)
    for i in range(4):
        y = f - 7 - i * (h - 12) / 4; d = -1 if (i + seed) % 2 else 1; l = 13 - i * 1.6; q = p.stroke([(x, y), (x + d * l * .55, y - 7), (x + d * l, y - 2 + r.uniform(-1, 2))], 1.5, .6); p.seam(q, 'leaf', 0); p.lay(q, 'leaf', p.tubef(q) - .08 * (d > 0), lo=1, hi=5)
    for i in range(3): p.flat(p.line((x, int(f - h)), (x + (i - 1) * 3, int(f - h - 6 + abs(i - 1)))), 'wheat', 3)
    for i, y in enumerate((f - h * .42, f - h * .70)):
        d = 1 if (i + seed) % 2 else -1; c = p.ell(x + d * 4, y, 2.6, 5, d * .35); p.seam(c, 'leaf', 0); p.flat(c, 'petal_yellow', 2); p.flat(c & (p.xx < x + d * 4), 'petal_yellow', 3)
        if popped: [puff(p, x + d * 4 + a_, y + b_, 2.3, i * 3 + j + seed) for j, (a_, b_) in enumerate(((-2, -4), (2, -2), (-2, 1), (1, 4)))]


@pad('wb_popheap', 136, 78, foot=[7, 2])
def _(p):
    """What became of the rest of the field. The wagon is under there."""
    f = p.h - 4; r = random.Random(11); c = 68
    for x, h, s in ((26, 40, 1), (104, 44, 4), (116, 34, 7)): stalk(p, x, f - 8, h, s)
    w = p.ell(110, f - 9, 12, 12) & (p.yy < f + 1); p.seam(w, 'iron', 0); p.flat(w, 'iron', 3); p.flat(p.ell(110, f - 9, 10, 10) & (p.yy < f + 1), 'wood_dark', 1); [p.flat(p.line((110, f - 9), (int(110 + 10 * math.cos(z)), int(f - 9 + 10 * math.sin(z)))) & p.ell(110, f - 9, 10, 10), 'wood', 3) for z in np.arange(8) * math.pi / 4 + .2]; p.flat(p.ell(110, f - 9, 2.6), 'iron', 4)
    top = lambda x: 50 * max(0., 1 - abs((x - c) / 60) ** 2.1) ** .72 + 2.4 * math.sin(x * .35)          # how high it lies
    body = p.none()
    for x in range(8, 129): body |= p.rect(x, f - top(x) + 2, x + 1, f + 1)
    p.lay(body, 'cloth_white', .6, lo=2, hi=2); pts = []
    for y in range(int(f - 54), int(f + 2), 5):
        for x in range(8, 130, 6):
            X = x + r.uniform(-1.6, 1.6) + (y // 5 % 2) * 3; Y = y + r.uniform(-1.2, 1.2)
            if Y > f - top(X) and 6 < X < 131: pts.append((Y, X))
    for i, (y, x) in enumerate(sorted(pts)): puff(p, x, min(y, f - 1.6), r.uniform(2.4, 3.2), i)
    u = np.clip((p.xx - 82) / 46, 0, 1) + np.clip((p.yy - f + 16) / 22, 0, 1) * .8; low = p.on & (p.r == list(RAMPS).index('cloth_white')); p.step(low & (u > .55), -1, lo=1)      # the far side of it is in the shade
    p.stick(__import__('art280_wb_steppe').hat('straw'), 50, f - 66); q = p.stroke([(84, f - 34), (99, f - 62)], 1.5, 1.4, False); p.seam(q, 'wood', 0); p.lay(q, 'wood_light', p.tubef(q), lo=1, hi=3); [puff(p, x, y, 2.6, k) for k, (x, y) in enumerate(((56, f - 49), (66, f - 48), (82, f - 34), (87, f - 32), (60, f - 47)))]      # his hat, and a rake
    p.shadow(c, f + 1, 56, 2.6)


@pad('wb_cornstalks', 92, 66, foot=[5, 1])
def _(p):
    """The end of the row. It was meant to be picked on Friday."""
    f = p.h - 4; [stalk(p, x, f, h, s, k) for x, h, s, k in ((12, 44, 2, True), (30, 50, 5, True), (47, 46, 3, False), (64, 52, 8, True), (80, 43, 9, True))]; n = p.field(4, 3, 2); p.clear(p.yy > f - 1); m = (p.yy > f - 5 - 1.5 * np.sin(p.xx * .37) - .9 * n) & (p.yy < f + 1 - 1.2 * (np.abs(p.xx - 46) > 38)) & (p.xx > 3 + n) & (p.xx < 89 + n); p.lay(m, 'dirt', .92 - (p.yy - f + 7) / 11 + .10 * n, lo=1, hi=5, clean=3); [puff(p, x, y, 2.4, i) for i, (x, y) in enumerate(((20, f - 2), (37, f - 1), (56, f - 2), (73, f - 1)))]; p.shadow(46, f + 1, 40, 1.8)


@pad('wb_popbox', 44, 58, foot=[2, 1])
def _(p):
    """A box of it. He had them made for apples."""
    f = p.h - 4; b = p.poly([(5, f - 30), (39, f - 30), (34, f + 1), (10, f + 1)]); p.seam(b, 'cloth_red', 0); k = np.floor((p.xx - 22) / (3.6 + (f - p.yy) * .030) + 20).astype(int) % 2 == 0; p.lay(b & k, 'cloth_red', .84 - (p.xx - 5) * .014, lo=1, hi=3); p.lay(b & ~k, 'cloth_white', .95 - (p.xx - 5) * .014, lo=1, hi=4)
    e = p.ell(22, f - 14, 10, 6.4); p.flat(p.grow(e), 'cloth_red', 1); p.flat(e, 'cloth_white', 4); p.write(17, f - 16, 'POP', 'cloth_red', 2); p.flat(p.rect(4, f - 31, 40, f - 28), 'cloth_red', 2); p.flat(p.rect(4, f - 31, 40, f - 30), 'cloth_red', 3); r = random.Random(4)
    for i, (x, y) in enumerate(((8, -32), (15, -33), (23, -33), (30, -33), (36, -32), (11, -36), (19, -38), (27, -38), (34, -36), (16, -41), (24, -43), (31, -40), (21, -46))): puff(p, x, f + y, 3.2, i)
    p.shadow(22, f + 1, 14, 2)


@pad('wb_popscatter', 100, 46, lies=True)
def _(p):
    """And what the wind has had."""
    r = random.Random(8); pts = [(r.uniform(6, 94), r.uniform(5, 40)) for _ in range(30)]
    for i, (x, y) in enumerate(sorted(pts, key=lambda q: q[1])): m = puff(p, x, y, r.uniform(2., 2.8), i); s = p.move(m, 1, 2) & ~p.on; p.flat(s, 'sand', 2, line=False)


# ------------------------------------------------------------------ the hourglass
@pad('wb_hourglass', 88, 124, foot=[4, 2])
def _(p):
    """An hourglass as tall as a house, three posts, a wheel to turn it by. There is about a quarter of an hour left in it, or a year."""
    f = p.h - 4; c = 44
    def disc(y, r, b=6): m = p.ell(c, y, r, r * .27) | p.rect(c - r, y, c + r, y + b) | (p.ell(c, y + b, r, r * .27) & (p.yy > y)); p.seam(m, 'wood_dark', 0); p.cyl(m, 'wood', c - r, c + r, lo=1, hi=4); q = p.rect(0, y + b * .45, p.w, y + b * .45 + 9) & m & ~p.ell(c, y, r, r * .27); p.lay(p.ell(c, y, r, r * .27), 'wood', .9 - (p.xx - c) * .006, lo=3, hi=5); e = m & ~p.ell(c, y, r, r * .27) & (np.abs(p.yy - (y + b * .5 + r * .27 * np.sqrt(np.clip(1 - ((p.xx - c) / r) ** 2, 0, 1)))) < 1.2); p.cyl(e, 'brass', c - r, c + r, lo=2, hi=5)
    disc(f - 14, 34, 7); p.cyl(p.rect(c - 2, 22, c + 2, f - 14), 'wood_dark', c - 2, c + 2, lo=1, hi=3)
    B = p.ell(c, 78, 23, 22) & (p.yy > 58); A = p.ell(c, 38, 23, 22) & (p.yy < 58); N = p.poly([(c - 8, 54), (c + 8, 54), (c + 3, 58), (c + 8, 62), (c - 8, 62), (c - 3, 58)]); G = (A | B | N) & (p.yy < f - 12) & (p.yy > 20); p.lay(G, 'ice', np.where(p.yy < 58, p.ballf(34, 28, 32, 32, .2), p.ballf(34, 68, 32, 32, .2)), lo=1, hi=3, cuts=[.36, .74])
    s1 = (p.ell(c, 38, 20.6, 20) | p.poly([(c - 6, 54), (c + 6, 54), (c + 2, 59), (c - 2, 59)])) & (p.yy > 47 + 2.2 * np.abs(p.xx - c) / 12) & (p.yy < 60); p.lay(s1, 'sand', .85 - (p.xx - c) * .018, lo=2, hi=6)
    s2 = p.ell(c, 78, 20.6, 20) & (p.yy > 71 + np.abs(p.xx - c) * .55); p.lay(s2, 'sand', .92 - (p.xx - c + 8) * .017, lo=2, hi=6); 
    for y in (29, 69): p.flat(p.stroke([(c - 16, y + 6), (c - 12, y - 2), (c - 6, y - 6)], 1.3) & G, 'foam', 2); p.flat(p.rect(c - 18, y + 9, c - 16, y + 13) & G, 'foam', 1)
    n = p.rrect(c - 7, 55, c + 7, 61, 1); p.seam(n, 'brass', 0); p.cyl(n, 'brass', c - 7, c + 7, lo=1, hi=5)
    for x in (c - 29, c + 26): m = p.rect(x, 16, x + 5, f - 10); p.seam(m, 'wood_dark', 0); p.cyl(m, 'wood', x, x + 5, lo=1, hi=4); [p.flat(p.rect(x, y, x + 5, y + 2), 'brass', 3) for y in (28, 56, 84)]; [p.flat(p.rect(x, y + 1, x + 5, y + 2), 'brass', 1) for y in (28, 56, 84)]
    disc(12, 34, 6); p.ball(p.ell(c, 7, 5, 4), 'brass', c - 2, 5, 6, 5, lo=1); p.bank('sand', c - 26, f + 1, 15, 8, lo=3, hi=7); p.bank('sand', c + 28, f + 1, 13, 6, lo=3, hi=7); p.shadow(c, f + 1, 40, 3.4)
@part('wb_hourglass', 38, 60, 12, 14, 4, .09, line=False)
def _(p, k):                                                           # the sand that falls, and the grains that jump where it lands
    c = 44; [p.px(c - 1 + (y * 5 + k) % 2, y, 'sand', 6 if (y - k) % 4 < 2 else 4) for y in range(61, 72)]; [p.px(c - 1, y, 'sand', 5) for y in range(61, 72) if (y - k) % 4 != 1]; [p.px(c + x, y, 'sand', 7) for x, y in (((-4, 71), (3, 70)), ((-3, 69), (4, 71)), ((2, 69), (-5, 72)), ((4, 72), (-2, 70)))[k]]


# ------------------------------------------------------------------ the nose
@pad('wb_nose', 84, 74, foot=[4, 1])
def _(p):
    """A nose, by itself, as big as a cart. There is a cat in one side of it."""
    f = p.h - 4; R_ = 'stone_warm'; m = p.blob([(30, 10), (38, 6), (47, 7), (53, 12), (55, 26), (62, 38), (74, 50), (77, 62), (70, f + 2), (14, f + 2), (6, 62), (9, 50), (22, 38), (29, 24)], 2) & (p.yy < f + 1)
    p.lay(m, R_, p.ballf(34, 38, 44, 40, .26) + .10 * ((p.xx > 34) & (p.xx < 44)), lo=1, hi=5); p.lay(p.poly([(46, 8), (53, 12), (55, 26), (62, 38), (58, 44), (50, 30)]) & m, R_, .3, lo=1, hi=3); br = m & (p.yy < 12 + 2 * np.sin(p.xx * .7)); p.flat(br, R_, 5); p.flat(p.move(br, 0, 1) & m & ~br, R_, 2)      # where it broke off
    for x, sg in ((24, -1), (58, 1)): w = p.stroke([(x - sg * 6, 46), (x + sg * 4, 47), (x + sg * 11, 55), (x + sg * 9, 64)], 1.); p.flat(w & m, R_, 1); q = p.ell(x + sg * 1, 60, 10.4, 7.4) & (p.yy < f + 1); p.flat(q, R_, 0); p.flat(p.ell(x + sg * 1, 61, 9, 6.2) & (p.yy < f + 1), 'ink', 1); p.flat(q & ~p.move(q, 0, 1), R_, 5)
    p.flat(p.poly([(17, 58), (18, 55), (20, 57)]) | p.poly([(24, 57), (26, 55), (27, 58)]), 'ink', 3)      # two eyes, two ears
    p.flat(p.line((48, 10), (45, 18), (49, 25), (46, 33)) & m, R_, 1); p.flat(p.line((66, 48), (62, 52)) & m, R_, 1); t = p.rect(5, 41, 79, 45) & p.grow(m); p.flat(t, 'cloth_yellow', 3); p.flat(t & (p.yy > 43.9), 'cloth_yellow', 1); [p.flat(p.rect(x, 41, x + 1, 43 + (i % 5 == 0)) & t, 'ink', 1) for i, x in enumerate(range(6, 79, 4))]      # the tape
    for x0, x1 in ((3, 14), (80, 70)): b = p.stroke([(x0, f), (x1, 40)], 1.6); p.seam(b, 'wood', 0); p.lay(b, 'wood', p.tubef(b), lo=1, hi=4)
    p.bank('desert', 12, f + 1, 13, 4, lo=2, hi=6); p.bank('desert', 72, f + 1, 13, 4, lo=2, hi=6); p.shadow(42, f + 1, 38, 3)
@part('wb_nose', 17, 57, 48, 7, 6, [[0, 2.8], [1, .13], [0, 1.9], [2, 2.6], [3, .14], [2, 1.1], [4, .12], [2, .8], [5, 1.6], [0, .7], [1, .13]], line=False)
def _(p, k):                                                           # somebody is at home on the left; now and then somebody looks out on the right, too
    L, R = ((1, 0), (0, 0), (1, 1), (1, 0), (0, 1), (0, 0))[k]
    for on_, xs in ((L, (20, 24)), (R, (57, 61))):
        if on_: [(p.px(x, 60, 'gold', 4), p.px(x, 61, 'gold', 3)) for x in xs]


# ------------------------------------------------------------------ the cactus wedding
def cactus(p, x, f, h=26, w=5, arms=True, hue='cloth_teal'):
    m = p.rrect(x - w, f - h, x + w + 1, f + 1, 4)
    if arms: m |= p.stroke([(x - w - 1, f - h * .42), (x - w - 5, f - h * .44), (x - w - 5, f - h * .72)], 2.1) | p.stroke([(x + w + 1, f - h * .32), (x + w + 5, f - h * .34), (x + w + 5, f - h * .60)], 2.1)
    p.seam(m, hue, 0); p.lay(m, hue, p.tubef(m, 2.6), lo=1, hi=4); [p.flat(p.rect(x + d, f - h + 3, x + d + 1, f) & m, hue, 1) for d in (-2, 2)]; [p.px(x + d, y, 'cloth_white', 4) for i, y in enumerate(range(int(f - h + 4), int(f - 2), 5)) for d in ((-4, 3) if i % 2 else (0, 4))]; return m


PAPER = ((19, 34, 4), (27, 20, 6), (37, 13, 4), (60, 13, 5), (70, 20, 7), (77, 34, 4))                 # the paper lanterns in the arch: where, and on how long a string
@pad('wb_wedding', 96, 88, foot=[5, 1], lights=[['candle', 20, 42, .8], ['candle', 32, 24, .9], ['candle', 65, 26, .9], ['candle', 77, 42, .8]])
def _(p):
    """An arch of palm and paper flowers, and under it two cacti, one in a veil and one in a top hat. Nobody has owned up to it."""
    f = p.h - 4; c = 48
    for sg in (-1, 1): m = p.stroke([(c + sg * 38, f), (c + sg * 38, 44), (c + sg * 28, 18), (c, 8)], 2.2, 1.8) & (p.yy < f - 2); p.lay(m, 'wood_light', p.tubef(m), lo=1, hi=3)
    path = curve_pts([(c - 38, f - 8), (c - 38, 44), (c - 28, 18), (c, 8), (c + 28, 18), (c + 38, 44), (c + 38, f - 8)]); r = p.rng
    for i, k in enumerate(range(0, len(path), 4)): x, y = path[k]; a = r.uniform(0, 6.28); [p.flat(p.line((x, y), (int(x + math.cos(t) * r.uniform(4, 7)), int(y + math.sin(t) * r.uniform(3, 6)))), 'leaf', 1 + (i + j) % 4) for j, t in enumerate((a, a + 2, a + 4.1))]
    for i, k in enumerate(range(3, len(path), 9)):
        x, y = path[k]; q = ('cloth_pink', 'cloth_white', 'cloth_red')[i % 3]; x += (-1, 1)[i % 2]
        for a, b in ((0, -2), (0, 2), (-2, 0), (2, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)): p.px(x + a, y + b, q, 3 - (a + b > 1))
        p.flat(p.rect(x, y, x + 1, y + 1), 'petal_yellow', 2)
    for i, (x, y, l) in enumerate(PAPER):
        p.flat(p.rect(x, y, x + 1, y + l), 'straw', 2); g = p.rrect(x - 2, y + l, x + 3, y + l + 7, 1); p.seam(g, 'cloth_orange', 1); p.flat(g, 'light_warm', 1); p.flat(p.rect(x - 1, y + l + 2, x + 2, y + l + 5), 'light_warm', 2); p.flat(p.rect(x - 1, y + l, x + 2, y + l + 1) | p.rect(x - 1, y + l + 6, x + 2, y + l + 7), ('cloth_red', 'cloth_pink')[i % 2], 2)
    b = p.poly([(c - 12, 11), (c, 20), (c + 12, 11), (c + 3, 14), (c - 3, 14)]); p.flat(b, 'cloth_white', 3); p.flat(p.ell(c, 14, 3), 'cloth_pink', 2)
    cactus(p, 32, f, 30, 6); cactus(p, 64, f, 34, 6)
    v = p.poly([(25, f - 32), (32, f - 37), (39, f - 32), (43, f - 6), (39, f - 2), (37, f - 26), (27, f - 26), (25, f - 2), (21, f - 6)]); p.lay(v, 'cloth_white', .9 - (p.xx - 22) * .03, lo=2, hi=4); [p.flat(p.ell(x, y, 1.6), q, 3) for x, y, q in ((27, f - 32, 'cloth_pink'), (31, f - 34, 'petal_yellow'), (36, f - 32, 'cloth_pink'))]; p.flat(p.ell(26, f - 14, 3.6, 3), 'leaf', 2); [p.px(x, y, q, 3) for x, y, q in ((24, f - 15, 'cloth_red'), (26, f - 16, 'cloth_pink'), (28, f - 14, 'cloth_white'), (26, f - 13, 'cloth_red'))]
    p.stick(hat('top'), 52, f - 48); w = p.poly([(58, f - 22), (64, f - 19), (58, f - 16)]) | p.poly([(70, f - 22), (64, f - 19), (70, f - 16)]); p.flat(w, 'cloth_red', 2); p.flat(p.rect(63, f - 20, 65, f - 18), 'cloth_red', 3); p.px(61, f - 12, 'gold', 4); p.px(64, f - 11, 'gold', 4)
    for x in (32, 64): p.flat(p.rect(x - 3, f - 27, x - 1, f - 25) | p.rect(x + 2, f - 27, x + 4, f - 25), 'ink', 0); p.flat(p.line((x - 2, f - 23), (x, f - 22), (x + 3, f - 23)), 'ink', 0)
    p.bank('desert', 32, f + 1, 10, 3, lo=2, hi=6); p.bank('desert', 64, f + 1, 10, 3, lo=2, hi=6); [p.bank('desert', x, f + 1, 7, 4, lo=2, hi=6) for x in (10, 86)]; p.shadow(c, f + 1, 42, 2.4)


def guest(name, h, what):
    @pad(name, 34, 44, foot=[1, 1])
    def _(p):
        f = p.h - 4; q = p.poly([(8, f - 8), (26, f - 8), (24, f + 1), (10, f + 1)]); cactus(p, 17, f - 7, h, 5, what != 'round')
        if what == 'round': b = p.ell(17, f - 14, 9, 8); p.seam(b, 'cloth_teal', 0); p.lay(b, 'cloth_teal', p.ballf(13, f - 18, 11, 10), lo=1, hi=4); [p.flat(p.curve((17 + d // 2, f - 21), (17 + d, f - 14), (17 + d // 2, f - 7)) & b, 'cloth_teal', 1) for d in (-5, 0, 5)]; p.flat(p.ell(17, f - 22, 2.6, 2), 'cloth_pink', 3); p.px(17, f - 23, 'petal_yellow', 3)
        p.cyl(q, 'clay', 8, 26, lo=1, hi=4); p.flat(p.rect(7, f - 9, 27, f - 6), 'clay', 4); p.flat(p.rect(7, f - 7, 27, f - 6), 'clay', 2); y = f - (h if what != 'round' else 14) + 1 + (0 if what == 'round' else 0)
        p.flat(p.rect(14, y, 16, y + 2) | p.rect(19, y, 21, y + 2), 'ink', 0)
        if what == 'bow': p.flat(p.poly([(11, f - h - 9), (17, f - h - 6), (11, f - h - 3)]) | p.poly([(23, f - h - 9), (17, f - h - 6), (23, f - h - 3)]), 'cloth_pink', 3); p.px(17, f - h - 6, 'cloth_pink', 1)
        if what == 'hat': p.stick(hat('straw'), 5, int(f - h - 20))
        p.shadow(17, f + 1, 11, 1.8)
guest('wb_guest_bow', 18, 'bow'); guest('wb_guest_hat', 15, 'hat'); guest('wb_guest_round', 14, 'round')


@pad('wb_aisle', 40, 78, lies=True)
def _(p):
    """A strip of red cloth, petals on it."""
    m = p.rect(5, 3, 35, 75); p.flat(m, 'cloth_red', 2); [p.flat(p.rect(x, 3, x + 2, 75), 'gold', 3) for x in (7, 31)]; p.flat(m & ((p.yy.astype(int) + 3) % 19 == 0), 'cloth_red', 1); [p.flat(p.rect(x, y, x + 1, y + 3), 'cloth_red', 2) for x in range(5, 35, 2) for y in (0, 75)]; r = p.rng
    for k in range(34): x, y = r.randrange(4, 34), r.randrange(4, 74); q = r.choice(('cloth_pink', 'cloth_white', 'cloth_pink')); p.px(x, y, q, 3); p.px(x + 1, y, q, 4)


# ------------------------------------------------------------------ the ski slope
def gate(p, x, y, c, l=9):
    """Two flags to ski between."""
    for d in (0, l): p.flat(p.rect(x + d, y - 10, x + d + 1, y), 'wood', 2, line=False); g = p.poly([(x + d + 1, y - 10), (x + d + 7, y - 8), (x + d + 1, y - 5)]); p.flat(g, c, 3, line=False); p.flat(g & (p.yy > y - 7.4), c, 2, line=False)


@pad('wb_skidune', 232, 104, foot=[13, 3])
def _(p):
    """The highest dune for a day's walk; all the way down it, in good style, the tracks of one pair of skis; and a lift: one chair, and somebody has to pull."""
    f = p.h - 4; X = 40; pk = (X + 116, f - 82); O = [(X - 8, f + 2), (X + 16, f - 7), (X + 40, f - 21), (X + 66, f - 43), (X + 84, f - 62), (X + 102, f - 78), pk, (X + 127, f - 77), (X + 143, f - 53), (X + 161, f - 24), (X + 186, f + 2)]
    m = p.blob(O, 2) & (p.yy < f + 1); ridge = curve_pts([pk, (X + 110, f - 62), (X + 124, f - 44), (X + 112, f - 22), (X + 128, f + 1)]); R_ = {}
    for x, y in ridge: R_.setdefault(int(y), x)
    edge = np.array([R_.get(y, 999 if y < pk[1] else X + 128) for y in range(p.h)])[:, None]; sun = m & (p.xx < edge); n = p.field(9, 7, 3)
    p.lay(m & ~sun, 'desert', .34 - (p.xx - X - 116) * .0016 + .06 * n, lo=1, hi=3, cuts=[.22, .36], clean=14); p.lay(sun, 'desert', 1.0 - (p.yy - f + 84) * .0040 - (X + 116 - p.xx) * .0009 + .07 * n, lo=4, hi=7, cuts=[.62, .78, .92], clean=16)
    p.flat(sun & (p.xx > edge - 2), 'desert', 7); p.flat(m & ~sun & (p.xx < edge + 2), 'desert', 2)
    for k in range(5): q = p.curve((X + 14 + k * 16, f - 5 - k * 5), (X + 40 + k * 14, f - 9 - k * 9), (X + 62 + k * 12, f - 4 - k * 11)) & p.thin(sun, 3); p.flat(q & (np.floor(p.xx / 11 + k) % 4 != 0), 'desert', 5)      # what the wind has drawn
    for k in range(4): q = p.curve((X + 130 + k * 7, f - 62 + k * 17), (X + 140 + k * 7, f - 52 + k * 16), (X + 148 + k * 9, f - 36 + k * 12)) & p.thin(m & ~sun, 2); p.flat(q, 'desert', 1 if k % 2 else 3)
    c = curve_pts([(X + x, f + y) for x, y in ((112, -76), (100, -65), (88, -58), (96, -48), (104, -40), (84, -33), (62, -27), (74, -18), (92, -11), (72, -5), (50, -1))])
    for d in (0, 4): q = p.path_([(x + d, y + d // 4) for x, y in c]) & m; p.flat(p.move(q, 0, 1) & m, 'desert', 7); p.flat(q, 'desert', 2)      # two lines, never crossing: he is quite good
    for x, y, col in ((85, -53, 'cloth_blue'), (99, -36, 'cloth_red'), (59, -22, 'cloth_blue'), (87, -7, 'cloth_red')): gate(p, X + x, f + y, col, 12)
    s = p.rect(X + 114, f - 97, X + 116, f - 80); p.seam(s, 'wood', 0); p.flat(s, 'wood', 3); g = p.poly([(X + 116, f - 97), (X + 128, f - 94), (X + 124, f - 92), (X + 128, f - 88), (X + 116, f - 88)]); p.seam(g, 'cloth_red', 0); p.lay(g, 'cloth_red', .8 - (p.xx - X - 116) * .03, lo=1, hi=3)      # the top
    cut = m & (p.yy > f - .5 - 1.6 * np.clip(np.sin(p.xx * .19) + .4 * np.sin(p.xx * .47), 0, 2)); p.clear(cut); p.noline |= p.on & (p.yy > f - 9)
    # the lift: a post at the foot, a post near the top, a rope round the two
    tx, ty = X + 98, f - 88; s = p.rect(tx - 1, ty, tx + 2, f - 71); p.seam(s, 'wood', 0); p.flat(s, 'wood', 3); c = 22
    for y0, y1 in ((-87, -92), (-71, -84)): p.flat(p.line((c, f + y0), (tx, f + y1)), 'ink', 1, line=False)
    w = p.ell(tx + .5, ty, 4, 4); p.seam(w, 'iron', 0); p.flat(w, 'iron', 3); p.flat(p.ell(tx + .5, ty, 1.6), 'iron', 5)
    p.cyl(p.rect(c - 2, f - 82, c + 3, f + 1), 'wood', c - 2, c + 3, lo=1, hi=5); p.seam(p.rect(c - 2, f - 82, c + 3, f + 1), 'wood', 0); q = p.stroke([(c + 3, f - 52), (c + 15, f - 66)], 1.5, 1.4, False); p.seam(q, 'wood', 0); p.lay(q, 'wood', p.tubef(q), lo=1, hi=4); a = p.rect(c - 5, f - 70, c + 26, f - 65); p.seam(a, 'wood', 0); p.lay(a, 'wood', .9 - (p.yy - f + 70) / 8, lo=2, hi=5)
    w = p.ell(c + .5, f - 79, 8, 8); p.seam(w, 'iron', 0); p.flat(w, 'iron', 3); p.flat(p.ell(c + .5, f - 79, 6, 6), 'wood', 2); [p.flat(p.line((c, f - 79), (int(c + 6 * math.cos(z)), int(f - 79 + 6 * math.sin(z)))), 'wood', 4) for z in np.arange(6) * math.pi / 3 + .3]; p.flat(p.ell(c + .5, f - 79, 2), 'iron', 5)
    b = p.rrect(2, f - 48, 19, f - 35, 1); p.seam(b, 'wood', 0); p.flat(b, 'cloth_white', 4); p.flat(b & ~p.thin(b), 'cloth_blue', 2); p.write(4, f - 44, 'LIFT', 'cloth_blue', 1)
    d = p.rrect(3, f - 31, 18, f - 15, 1); p.seam(d, 'wood', 0); p.flat(d, 'wood', 2); [(p.flat(p.rect(x, y, x + 5, y + 6), 'cloth_white', 4), p.flat(p.rect(x, y, x + 5, y + 3), 'cloth_blue', 3), p.flat(p.poly([(x, y + 3), (x + 2.5, y + 1), (x + 5, y + 3)]), 'foam', 2)) for x, y in ((4, f - 30), (11, f - 30), (4, f - 22), (11, f - 22))]      # brochures: a white mountain on every one
    p.bank('desert', c, f + 1, 12, 4, lo=2, hi=6); p.shadow(c, f + 1, 9, 1.6); p.shadow(X + 130, f + 1, 40, 1.8)
@part('wb_skidune', 24, 34, 40, 62, 5, [[0, .5], [1, .26], [2, .22], [3, .26], [4, .5], [3, .26], [2, .22], [1, .26]])
def _(p, k):                                                           # the chair, never quite still
    f = p.h - 4; d = (k - 2) * 1.3; x = 43 + d; p.flat(p.line((43, f - 64), (int(x - 7), f - 46)) | p.line((44, f - 64), (int(x + 8), f - 46)), 'iron', 2)
    bk = p.rect(x - 8, f - 46, x + 9, f - 31); p.seam(bk, 'wood', 0); [p.flat(p.rect(x - 8, y, x + 9, y + 3), 'cloth_red', 3 - (i > 1)) for i, y in enumerate((f - 46, f - 41, f - 36))]; s = p.rect(x - 9, f - 32, x + 10, f - 27); p.seam(s, 'wood', 0); p.lay(s, 'wood', .95 - (p.yy - f + 32) / 8, lo=2, hi=5); p.flat(p.rect(x - 8, f - 27, x - 7, f - 23) | p.rect(x + 8, f - 27, x + 9, f - 23), 'iron', 2)


@pad('wb_skis', 34, 54, foot=[1, 1])
def _(p):
    """Skis, poles, a wool hat. He will not need the hat."""
    f = p.h - 4
    for x, l in ((11, 0), (17, 1)): k = p.stroke([(x, f - 2), (x + l, f - 38), (x + l - 1, f - 45)], 2.1, 1.7); p.seam(k, 'cloth_blue', 0); p.lay(k, 'cloth_blue', p.tubef(k), lo=1, hi=4); p.flat(k & (np.abs(p.yy - f + 20) < 2.4), 'ink', 1); p.flat(k & (p.yy < f - 40), 'cloth_white', 3); p.flat(k & (np.abs(p.yy - f + 32) < 1), 'cloth_yellow', 3)
    for a, b in (((25, f - 1), (21, f - 31)), ((22, f - 1), (28, f - 31))): q = p.line(a, b); p.flat(q, 'iron', 4); p.flat(p.rect(b[0] - 1, b[1] - 3, b[0] + 2, b[1] + 1), 'ink', 1); p.flat(p.ell((a[0] * 5 + b[0]) / 6, f - 6, 2.6, 1.2) & ~q, 'iron', 2)
    p.stick(__import__('art280_wb_steppe').hat('beanie'), 3, f - 58); p.bank('desert', 17, f + 1, 14, 4, lo=2, hi=6); p.shadow(17, f + 1, 11, 1.6)
