"""1.18.0: the Sunscar Dunes' small places (art280_wilds_b.py, art280_wb_kit.py): a stone hand holding a bath for birds, a wall one of whose lions has walked off, carpets
tied to a rail, a door that is only painted, a pool people take for a mirage, lunch fried on a rock, an hourglass as tall as a house, a nose, a cactus wedding, the top floor of a
tower the sand has swallowed."""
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


# ------------------------------------------------------------------ lunch rock
@pad('wb_lunchrock', 132, 86, foot=[7, 1])
def _(p):
    """A brass lens on a stand, noon in it, and a flat black rock with four eggs on it, done to a turn."""
    f = p.h - 4; T = p.poly([(60, f - 24), (74, f - 30), (112, f - 30), (127, f - 23), (118, f - 14), (68, f - 14)]); S = p.poly([(60, f - 24), (68, f - 14), (118, f - 14), (127, f - 23), (125, f - 4), (114, f + 1), (70, f + 1), (61, f - 6)])
    p.lay(S, 'basalt', .7 - (p.xx - 62) / 90, lo=1, hi=4); p.flat(p.line((68, f - 14), (69, f)) & S, 'basalt', 1); p.flat(p.line((118, f - 14), (116, f)) & S, 'basalt', 1); [p.flat(p.line(*q) & S, 'basalt', 0) for q in (((84, f - 14), (82, f - 6), (86, f)), ((104, f - 14), (106, f - 5)))]; p.lay(T, 'basalt', .9 - (p.xx - 60) / 260, lo=4, hi=5, cuts=[.72]); p.flat(T & ~p.move(T, 0, -1), 'basalt', 5)
    q = p.ell(86, f - 22, 15, 5.4) & T; p.flat(q, 'ember', 1); p.flat(p.ell(86, f - 22, 10, 3.6) & T, 'ember', 2)                 # where the light falls
    for x, y in ((79, f - 24), (91, f - 21), (100, f - 26), (108, f - 20)): e = p.blob([(x - 7, y), (x - 3, y - 3), (x + 3, y - 3.4), (x + 7, y - 1), (x + 5, y + 3), (x - 2, y + 3)], 2); p.flat(e, 'cloth_white', 4); p.flat(e & ~p.move(e, 0, -1), 'cloth_white', 1); p.flat(p.ell(x, y - .6, 2.8, 1.9), 'petal_yellow', 2); p.px(x - 1, y - 2, 'petal_yellow', 4)
    for x, y in ((70, f - 19), (115, f - 24)): b = p.stroke([(x - 4, y), (x, y - 2), (x + 4, y)], 1.5); p.flat(b, 'cloth_red', 2); p.flat(b & (p.yy < y - 1), 'cloth_pink', 3)
    # the beam, from the glass to the rock
    B = p.poly([(30, 14), (50, 34), (98, f - 22), (76, f - 24)]); p.glaze(B, 'light_warm', 2, .62) 
    # the lens in its ring, on a post that can be cranked round after the sun
    for q, r_ in (([(38, 34), (38, f - 4)], 2.2), ([(38, f - 14), (24, f)], 1.7), ([(38, f - 14), (52, f)], 1.7)): m = p.stroke(q, r_); p.lay(m, 'wood', p.tubef(m), lo=1, hi=4)
    p.lay(p.rrect(33, 36, 44, 43, 1), 'brass', p.cylf(32, 44), lo=1, hi=4); L_ = p.ell(38, 21, 20, 17.5, .62); g = p.ell(38, 21, 17.2, 14.8, .62); p.lay(L_, 'brass', p.ballf(30, 12, 26, 24), lo=1, hi=5); p.flat(p.grow(g) & ~g, 'brass', 0); p.lay(g, 'ice', p.ballf(30, 12, 24, 22, .2), lo=1, hi=4); p.flat(p.poly([(28, 14), (34, 9), (38, 9), (28, 20)]) & g, 'foam', 2); p.flat(p.poly([(41, 30), (48, 23), (49, 25), (44, 31)]) & g, 'ice', 4)
    [p.ball(p.ell(x, y, 2.2), 'brass', x - 1, y - 1, 3, 3, lo=2) for x, y in ((21, 12), (55, 31))]; p.shadow(38, f + 1, 18, 2.4); p.shadow(93, f + 1, 32, 3)


@pad('wb_spices', 40, 34, foot=[2, 1])
def _(p):
    """A crate for a kitchen: salt, two peppers, a stack of plates, bread under a cloth."""
    f = p.h - 4; m = p.rect(4, 18, 36, f + 1); p.lay(m, 'wood', .8 - (p.xx - 4) * .014, lo=2, hi=4); [p.flat(p.rect(4, y, 36, y + 1), 'wood', 1) for y in (22, 26)]; p.flat(p.rect(4, 15, 36, 19), 'wood_light', 3); p.flat(p.rect(4, 18, 36, 19), 'wood_light', 1)
    for x, r, h in ((7, 'cloth_white', 6), (12, 'cloth_red', 5), (16, 'bark', 5)): p.cyl(p.rect(x, 16 - h, x + 4, 17), r, x, x + 4, lo=1, hi=4); p.flat(p.rect(x, 15 - h, x + 4, 16 - h), 'iron', 4)
    [p.flat(p.ell(26, 16 - k * 1.6, 5.4, 1.7), 'cloth_white', 2 + k % 2) for k in range(5)]; q = p.ell(33, 14, 4.4, 4) & (p.yy < 17); p.flat(q, 'cloth_blue', 3); p.flat(q & ((p.xx.astype(int) + p.yy.astype(int)) % 4 < 2), 'cloth_white', 3); p.shadow(20, f + 1, 17, 2)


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


# ------------------------------------------------------------------ the top floor
@pad('wb_towertop', 104, 104, foot=[5, 2], lights=[['window', 44, 66, 1.3], ['candle', 66, 60, .8]])
def _(p):
    """All that still stands out of the sand of a tower sixty feet high: a roof, one room, a window that has to do for a door."""
    f = p.h - 4; c = 52; R_ = 'sandstone'; m = p.rect(c - 34, 30, c + 34, f + 1); p.cyl(m, R_, c - 36, c + 34, lo=1, hi=4)
    for j, y in enumerate(range(36, f, 8)): p.flat(p.curve((c - 34, y), (c, y + 5), (c + 34, y)) & m, R_, 1); [p.flat(p.line((c + int(33 * math.sin(a)), int(y + 5 * math.cos(a))), (c + int(33 * math.sin(a)), int(y + 5 * math.cos(a)) + 7)) & m, R_, 1) for a in np.arange(-1.4 + (j % 2) * .2, 1.4, .42)]
    b = p.rect(c - 38, 20, c + 38, 31) | (p.ell(c, 31, 38, 6) & (p.yy > 30)); p.seam(b, R_, 0); p.cyl(b, R_, c - 38, c + 38, lo=2, hi=5); q = p.ell(c, 20, 38, 9); p.flat(q, R_, 1); p.lay(p.ell(c, 21, 33, 6.8), 'sand', .7, lo=3, hi=5)
    for x in range(-34, 35, 17): a = x / 38; y = 20 + 9 * math.sqrt(max(0, 1 - a * a)); z = p.rect(c + x - 5, int(y) - 9, c + x + 5, int(y) + 1); p.seam(z, R_, 0); p.cyl(z, R_, c - 38, c + 38, lo=2, hi=5); p.flat(p.rect(c + x - 5, int(y) - 9, c + x + 5, int(y) - 7), R_, 5)      # its battlements
    for x in (-24, 24): a = x / 38; y = 20 - 9 * math.sqrt(1 - a * a); p.flat(p.rect(c + x - 4, int(y) - 7, c + x + 4, int(y) + 1), R_, 3)
    # washing across the roof, a pot of basil
    p.flat(p.rect(c - 28, 1, c - 26, 20) | p.rect(c + 26, 1, c + 28, 20), 'wood', 2); p.flat(p.curve((c - 27, 2), (c, 5), (c + 27, 2)), 'cloth_white', 2)
    for x, w, h, r in ((c - 22, 8, 9, 'cloth_red'), (c - 11, 6, 7, 'cloth_white'), (c - 2, 10, 10, 'cloth_blue'), (c + 11, 5, 6, 'cloth_yellow'), (c + 18, 6, 9, 'cloth_white')): y = 4; z = p.rect(x, y, x + w, y + h); p.flat(z, r, 3); p.flat(z & (p.xx > x + w - 2), r, 2)
    # the window that is a door now: a mat, a step ladder laid flat, a lamp beside it
    w = p.rect(c - 18, 58, c + 2, 84) | (p.ell(c - 8, 58, 10, 9) & (p.yy < 59)); p.flat(p.grow(w, 2, True), 'stone_warm', 4); p.flat(p.grow(w, 2, True) & (p.xx > c + 2), 'stone_warm', 2); p.flat(p.grow(w), 'stone_warm', 1); p.flat(w, 'light_warm', 0); p.flat(w & (p.yy < 60), 'light_warm', 1); p.flat(p.rect(c - 9, 48, c - 7, 84) & w, 'wood', 2); p.flat(p.rect(c - 18, 66, c + 2, 68), 'wood', 2)
    p.flat(p.rect(c - 18, 48, c - 14, 84) & w, 'cloth_teal', 2); p.flat(p.rect(c - 2, 48, c + 2, 84) & w, 'cloth_teal', 1); p.flat(p.ell(c - 12, 62, 1.6, 2), 'bark', 1); s = p.rect(c - 22, 84, c + 6, 88); p.seam(s, 'stone_warm', 0); p.flat(s, 'stone_warm', 4); p.flat(s & (p.yy > 86), 'stone_warm', 2)
    p.flat(p.rect(c - 21, 78, c - 12, 84), 'clay', 3); p.flat(p.rect(c - 21, 78, c - 12, 80), 'clay', 4); [p.flat(p.ell(x, y, 2.4, 2.2), 'leaf', s_) for x, y, s_ in ((c - 20, 76, 2), (c - 16, 75, 4), (c - 13, 77, 3))]; [p.px(x, y, 'petal_red', 3) for x, y in ((c - 19, 74), (c - 15, 73), (c - 13, 75))]
    p.flat(p.rect(c + 13, 54, c + 14, 58), 'iron', 2); p.flat(p.rect(c + 11, 58, c + 17, 65), 'iron', 1); p.flat(p.rect(c + 12, 59, c + 16, 64), 'light_warm', 2); b_ = p.rect(c + 20, 62, c + 28, 71); p.flat(b_, 'cloth_blue', 2); p.flat(p.rect(c + 20, 62, c + 28, 64), 'cloth_blue', 3); p.flat(p.rect(c + 22, 65, c + 26, 66), 'ink', 1); p.flat(p.rect(c + 28, 58, c + 29, 65), 'cloth_red', 2); p.flat(p.rect(c + 28, 58, c + 32, 61), 'cloth_red', 2)      # a letter box, its flag up
    p.bank('desert', c - 26, f + 1, 24, 15, lo=2, hi=6); p.bank('desert', c + 26, f + 1, 24, 19, lo=2, hi=6, seed=3); p.bank('desert', c - 4, f + 1, 22, 5, lo=2, hi=6); [p.flat(p.curve((x, y), (x + 10, y - 2), (x + 20, y)) & (p.r == p_i('desert')), 'desert', 2) for x, y in ((8, f - 3), (66, f - 5), (72, f - 11))]; r = p.ell(c - 7, f - 1, 9, 2.6); p.flat(r, 'cloth_red', 2); p.flat(r & ~p.ell(c - 7, f - 1, 7, 1.7), 'cloth_yellow', 3); p.shadow(c, f + 1, 46, 3)
