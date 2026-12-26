"""1.18.0: the Bone Barrens' small places (art280_wilds_b.py, art280_wb_kit.py): a siege tower with vegetables on its top floor, a grave with a chair beside it, a dragon that
makes a good greenhouse, two old soldiers still arm wrestling for a hill, a gun with a nest in it, a house roofed in shields, a skeleton fishing where there was a lake, a
trebuchet with a swing on it, dice nobody could throw, and nine hundred letters."""
from art280_wb_kit import *
from art280_wb_steppe import hat

BO, B2 = 'fur_cream', 'bark_pale'
def bone(p, m, k=2.4, base=0., lo=2, hi=4): return p.lay(m, BO, p.tubef(m, k) + base, lo=lo, hi=hi)
def rubble(p, xs, f, ramp='barrens', r0=3.4):
    for i, x in enumerate(xs): r_ = r0 * (.7 + .5 * ((i * 7) % 5) / 5); g = p.ell(x, f - r_ * .5, r_ * 1.3, r_) & (p.yy < f + 1); p.ball(g, ramp, x - 1, f - r_, r_ * 1.6, r_ * 1.5, lo=1, hi=5)
def leaves(p, pts, r, ramp='leaf', seed=1, lo=1):
    """A mass of leaves: small clumps, back to front, lit from the top left."""
    m = p.none(); f = p.field(seed, 3, 2)
    for x, y in pts: q = p.ell(x, y, r * 1.15, r); q = q & ((p.ell(x, y, r * .8, r * .7)) | (f > -.35)); p.step(p.move(q, 0, 1) & ~q & m, -1, lo=lo - 1 if lo > 1 else 0); p.lay(q, ramp, p.ballf(x - r * .4, y - r * .5, r * 1.5, r * 1.4) + .12 * f, lo=lo); m |= q
    return m


# ------------------------------------------------------------------ the tower garden
@pad('wb_siegetower', 92, 132, foot=[4, 1], lights=[['lamp', 60, 74, .7]])
def _(p):
    """A siege tower that never got as far as the wall. There are tomatoes on its top floor, and beans down the front."""
    f = p.h - 4; X0, X1 = 18, 74; wd = 'wood'
    for x in (24, 68): p.flat(p.ell(x, f - 8, 8.4), 'bark_dark', 0)
    body = p.poly([(X0, f - 12), (X0 + 4, 32), (X1 - 4, 32), (X1, f - 12)]); p.flat(body, 'wood_dark', 0)
    lv = [(f - 14, f - 40), (f - 42, f - 66), (f - 68, 33)]
    for j, (b, t) in enumerate(lv):                                   # three floors of planks
        q = p.rect(0, t, p.w, b) & body
        for i, x in enumerate(range(X0, X1, 7)): z = p.rect(x, t, x + 6, b) & body; p.lay(z, wd, .78 - (x - X0) * .006 - .16 * ((i * 5 + j * 3) % 4 == 0), lo=1, hi=4, cuts=[.34, .56, .8]); p.flat(p.rect(x + 6, t, x + 7, b) & body, 'wood', 0)
        for x in range(X0 + 4, X1, 14): p.px(x, t + 3, 'iron', 4); p.px(x, b - 3, 'iron', 4)
    for y in (f - 41, f - 67): z = p.rect(X0 - 3, y - 3, X1 + 3, y + 2); p.cast(z, 0, 2); p.lay(z, wd, .92 - (p.xx - X0) * .005, lo=2, hi=5); p.flat(z & (p.yy > y + 1), wd, 1)
    # hides nailed over the lowest floor against fire; a doorway; a window with somebody's lamp in it
    for x, y, w, h, r in ((20, f - 38, 20, 22, 'leather'), (36, f - 36, 18, 21, 'fur_cream'), (56, f - 38, 17, 23, 'leather')): z = p.blob([(x, y), (x + w, y + 1), (x + w - 1, y + h * .7), (x + w * .7, y + h), (x + w * .5, y + h * .84), (x + w * .2, y + h), (x + 1, y + h * .7)], 2); p.cast(z, 1, 1); p.lay(z, r, .82 - (p.xx - x) / w * .4, lo=1, hi=3); p.flat(p.grow(z) & ~z & p.on & (p.yy > y + h * .5), 'wood', 0); [p.px(a, y + 1, 'iron', 4) for a in (x + 1, x + w - 2)]
    z = p.rect(24, f - 61, 36, f - 43); p.flat(p.grow(z), wd, 4); p.flat(z, 'ink', 1); z = p.rect(52, f - 60, 66, f - 48); p.flat(p.grow(z), wd, 4); p.flat(z, 'ember', 1); p.flat(p.rect(53, f - 59, 65, f - 49), 'light_warm', 0); p.flat(p.rect(58, f - 60, 60, f - 48), wd, 2); p.flat(p.rect(50, f - 47, 68, f - 44), 'clay', 3); leaves(p, [(53, f - 49), (59, f - 48), (65, f - 49)], 3, 'leaf', 3); [p.px(x, y, 'petal_red', 3) for x, y in ((52, f - 51), (58, f - 50), (64, f - 51), (66, f - 49))]
    # the drawbridge at the top, let down half way and used as a shelf for squashes
    z = p.poly([(28, f - 72), (64, f - 72), (66, f - 66), (26, f - 66)]); p.cast(z, 0, 3); p.lay(z, wd, .95, lo=4, hi=5); p.flat(z & (p.yy > f - 68), wd, 2); [p.flat(p.line((x, f - 72), (x - 1 + (x > 46) * 2, f - 88)), 'iron', 2) for x in (30, 62)]
    for x, r_, c in ((35, 4.4, 'cloth_orange'), (44, 3.4, 'cloth_yellow'), (53, 5, 'cloth_orange')): e = p.ell(x, f - 74, r_, r_ * .8); p.seam(e, c, 0); p.ball(e, c, x - 1, f - 76, r_ * 1.3, r_ * 1.2, lo=1, hi=3); p.flat(p.rect(x, f - 74 - r_, x + 1, f - 72 - r_), 'leaf', 2)
    z = p.rect(30, 40, 62, f - 74); p.flat(z & body & ~p.grow(p.ell(35, f - 74, 4.4, 3.5) | p.ell(53, f - 74, 5, 4) | p.ell(44, f - 74, 3.4, 2.8)), 'wood_dark', 0)
    # the garden: a box of earth all along the top, canes, tomatoes, a sunflower, beans hanging down
    z = p.rect(X0 - 2, 26, X1 + 2, 38); p.cast(z, 0, 2); p.lay(z, wd, .9 - (p.xx - X0) * .006, lo=2, hi=5); [p.flat(p.rect(x, 26, x + 1, 38), wd, 1) for x in range(X0 + 10, X1, 12)]; p.flat(p.rect(X0 - 2, 36, X1 + 2, 38), wd, 1); p.flat(p.rect(X0, 24, X1, 27), 'soil', 2)
    for x in (24, 33, 42): p.flat(p.line((x, 26), (x + 4, 8)) | p.line((x + 8, 26), (x + 4, 8)), 'wood_light', 2)
    leaves(p, [(24, 24), (30, 20), (28, 14), (36, 23), (38, 16), (44, 22), (46, 15), (50, 23), (33, 12)], 4.2, 'leaf', 5); [(p.flat(p.ell(x, y, 1.9), 'petal_red', 2), p.px(x - 1, y - 1, 'petal_red', 4)) for x, y in ((25, 22), (31, 24), (29, 16), (37, 21), (40, 25), (45, 18), (36, 13), (49, 21))]
    p.flat(p.line((66, 26), (66, 9)), 'leaf', 2); p.flat(p.poly([(66, 20), (59, 16), (62, 21)]) | p.poly([(66, 17), (73, 13), (71, 18)]), 'leaf', 3); [p.flat(p.ell(66 + 5.4 * math.cos(t), 7 + 5 * math.sin(t), 2.3, 2), 'petal_yellow', 2 + (math.sin(t) < 0)) for t in np.arange(0, 6.2, .7)]; p.flat(p.ell(66, 7, 3.2), 'bark', 2); p.px(65, 6, 'bark', 4)
    for x, y0, y1, s_ in ((19, 32, 74, 1), (22, 34, 58, 2), (72, 30, 88, 3), (69, 34, 62, 4)):                               # beans
        pts = curve_pts([(x, y0), (x + (-2 if s_ % 2 else 2), (y0 + y1) // 2), (x + (1 if s_ % 2 else -1), y1)]); p.flat(p.path_(pts), 'leaf', 1)
        for k in range(2, len(pts), 5): a, b = pts[k]; sg = 1 if (k // 5) % 2 else -1; p.flat(p.poly([(a, b), (a + sg * 5, b - 2), (a + sg * 4, b + 3)]), 'leaf', 2 + (k // 5 + s_) % 3)
        a, b = pts[-1]; p.flat(p.rect(a, b, a + 1, b + 4), 'leaf', 4)
    for x, y, sg in ((30, f - 24, -1), (47, f - 31, 1), (63, f - 19, 1), (43, f - 55, -1), (27, 46, -1), (57, 52, 1)):      # what it was shot with
        q = p.line((x, y), (x + sg * 6, y - 7)); p.flat(p.move(q, 1, 1) & p.on, 'wood_dark', 0); p.flat(q, 'wood_light', 3); [p.px(x + sg * (6 + a), y - 7 + b, c, 3) for a, b, c in ((0, -1, 'cloth_red'), (1, 0, 'cloth_red'), (1, -1, 'cloth_white'), (0, -2, 'cloth_red'), (2, -1, 'cloth_red'))]
    # the wheels it came on, a rope and a bucket
    z = p.rect(X0 - 4, f - 15, X1 + 4, f - 10); p.lay(z, wd, .8 - (p.xx - X0) * .005, lo=1, hi=4)
    for x in (22, 70):
        W = p.ell(x, f - 7.4, 8); p.seam(W, 'iron', 0); p.flat(W, 'iron', 2); p.flat(W & (p.xx + p.yy < x + f - 9), 'iron', 3); p.flat(p.ell(x, f - 7.4, 6.4), 'wood', 2); [p.flat(p.line((int(x - 6 * math.cos(t)), int(f - 7.4 - 6 * math.sin(t))), (int(x + 6 * math.cos(t)), int(f - 7.4 + 6 * math.sin(t)))), 'wood', 0) for t in (.4, 1.45, 2.5)]; p.flat(p.ell(x, f - 7.4, 2.2), 'iron', 4)
    p.flat(p.rect(X1 + 4, 34, X1 + 14, 36), wd, 3); p.flat(p.rect(X1 + 11, 36, X1 + 12, 84), 'straw', 2); p.cyl(p.poly([(X1 + 7, 84), (X1 + 16, 84), (X1 + 15, 94), (X1 + 8, 94)]), 'wood_light', X1 + 6, X1 + 16, lo=1, hi=3); p.flat(p.rect(X1 + 8, 82, X1 + 15, 84), 'leaf', 3); p.px(X1 + 10, 82, 'petal_red', 3); p.px(X1 + 13, 82, 'petal_red', 3)
    rubble(p, (12, 33, 50, 84), f); p.shadow(46, f + 1, 34, 3.4)


# ------------------------------------------------------------------ tea for two
@pad('wb_keptgrave', 48, 50, foot=[1, 1])
def _(p):
    """A headstone somebody washes. The flowers are this morning's."""
    f = p.h - 4; g = p.ell(24, f - 1, 21, 5) & (p.yy < f + 1); p.lay(g, 'grass_meadow', p.ballf(16, f - 5, 26, 9), lo=2, hi=6); m = p.rect(12, 16, 35, f - 2) | (p.ell(23.5, 16, 11.5, 11) & (p.yy < 17)); p.seam(m, 'stone', 0); p.lay(m, 'stone', .86 - (p.xx - 12) * .014 - (p.yy - 6) * .004, lo=2, hi=5); e = m & ~p.move(m, -3, 0); p.flat(e, 'stone', 1); p.flat(m & ~p.move(m, 1, 1), 'stone', 5)
    h = p.ell(20.4, 17, 3, 2.8) | p.ell(25.6, 17, 3, 2.8) | p.poly([(17.4, 18), (28.6, 18), (23, 24)]); p.flat(h, 'stone', 1); p.flat(h & ~p.move(h, 1, 1), 'stone', 0); [p.flat(p.rect(x, y, x + w, y + 1), 'stone', 1) for x, y, w in ((17, 28, 12), (19, 31, 8))]
    for k, (x, y, c) in enumerate(((11, f - 5, 'petal_yellow'), (15, f - 7, 'cloth_pink'), (19, f - 5, 'petal_white'), (24, f - 7, 'petal_red'), (28, f - 5, 'petal_yellow'), (32, f - 7, 'cloth_pink'), (36, f - 5, 'petal_white'), (22, f - 3, 'cloth_pink'), (13, f - 2, 'petal_white'), (33, f - 2, 'petal_red'))):
        p.flat(p.line((x, y), (x + (k % 3) - 1, f)), 'leaf', 2 + k % 2)
        for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)): p.px(x + a, y + b, c, 3 if a + b < 1 else 2)
        p.px(x, y, 'petal_yellow' if c != 'petal_yellow' else 'bark', 3 if c != 'petal_yellow' else 2)
    p.shadow(24, f + 1, 20, 2)


@vox('wb_teachair', 1, 1, 30)
def _(v):
    """A kitchen chair, carried out here once and never carried back."""
    for x in (2, 12): v.box(x, 4, 0, x + 2, 6, 26, ('wood', 3)); v.box(x, 13, 0, x + 2, 15, 10, ('wood', 3))
    v.box(2, 4, 10, 14, 15, 12, ('wood', 4)); [v.box(2, 4, z, 14, 6, z + 3, ('wood', 4)) for z in (17, 23)]; v.box(3, 6, 12, 13, 14, 14, ('cloth_red', 3)); v.box(3, 13, 12, 13, 14, 13, ('cloth_yellow', 3), flat=True)


@pad('wb_teatable', 40, 40, foot=[1, 1], lights=[['candle', 14, 8, .8]])
def _(p):
    """A small table with a cloth, a pot, a candle, and two cups."""
    f = p.h - 4; [p.flat(p.rect(x, 20, x + 2, f + (x in (9, 28))), 'wood', 2) for x in (9, 14, 24, 28)]; t = p.ell(19.5, 20, 15, 5.6); c = t | p.poly([(5, 20), (34, 20), (33, 27), (28, 25), (23, 29), (17, 25), (11, 28), (6, 25)]); p.lay(c, 'cloth_white', .8 - (p.xx - 6) * .012, lo=1, hi=3); p.flat(t, 'cloth_white', 3); p.flat(t & ~p.ell(19.5, 19.2, 14.4, 5), 'cloth_white', 1); [p.flat(p.rect(x, y, x + 2, y + 1), 'cloth_blue', 3) for x, y in ((8, 24), (13, 25), (18, 24), (23, 26), (29, 24))]
    b = p.ell(20, 15, 5, 4.2); p.seam(b, 'cloth_blue', 0); p.ball(b, 'cloth_blue', 18, 13, 6, 6, lo=1, hi=4); p.flat(p.line((25, 15), (28, 12)), 'cloth_blue', 2); p.flat(p.ell(20, 11, 1.4), 'cloth_blue', 4)
    for x, y in ((10, 19), (28, 20)): p.flat(p.ell(x, y + 1, 4, 1.4), 'cloth_white', 1); q = p.rect(x - 2, y - 3, x + 3, y + 1); p.flat(p.grow(q), 'cloth_navy', 1); p.flat(q, 'cloth_white', 4); p.flat(p.rect(x - 1, y - 3, x + 2, y - 2), 'bark', 3)
    p.flat(p.rect(13, 9, 15, 17), 'cloth_white', 4); p.flat(p.rect(12, 16, 16, 18), 'brass', 3); p.px(13, 8, 'fire', 5); p.px(14, 8, 'fire', 4); p.px(13, 7, 'fire', 4); p.shadow(19.5, f + 1, 13, 2)


# ------------------------------------------------------------------ the rib house
@pad('wb_ribhouse', 172, 104, foot=[10, 2], lights=[['glowshroom', 90, 66, 1.4], ['candle', 122, 66, 1.2], ['lamp', 24, 56, .7]])
def _(p):
    """A dragon came down here a long time ago. Somebody has put glass between his ribs and a door in his side, and it is always June in there."""
    f = p.h - 4; sp = [(38, 52), (54, 34), (80, 21), (106, 21), (130, 34), (148, 58), (160, f - 6), (168, f)]; path = curve_pts(sp); top = {}
    for x, y in path: top.setdefault(x, y)
    xs = [52, 68, 84, 100, 116, 132, 146]; T = np.array([top.get(int(x), 99) for x in range(p.w)]); in_ = (p.xx > 46) & (p.xx < 150) & (p.yy > T[None, :] + 2) & (p.yy < f - 6)
    p.lay(in_, 'cloth_teal', .34 + .2 * (p.yy < 60), lo=0, hi=1)
    leaves(p, [(54, f - 14), (62, f - 22), (72, f - 12), (56, f - 30), (100, f - 18), (92, f - 30), (108, f - 34), (118, f - 20), (128, f - 30), (138, f - 16), (144, f - 24), (112, f - 12), (98, f - 44), (122, f - 44), (70, f - 40), (130, f - 12)], 7.4, 'leaf', 4, lo=1); p.clear(p.on & ~in_ & (p.r == RN.index('leaf')))
    for x, y, r_, c in ((58, f - 24, 2.6, 'petal_red'), (70, f - 16, 2.4, 'cloth_orange'), (96, f - 24, 2.6, 'cloth_yellow'), (110, f - 28, 3, 'petal_red'), (124, f - 24, 2.4, 'cloth_yellow'), (136, f - 28, 2.6, 'cloth_pink'), (104, f - 42, 2.4, 'cloth_pink'), (142, f - 14, 2.4, 'petal_red'), (118, f - 14, 2.8, 'cloth_orange'), (92, f - 36, 2.2, 'cloth_violet' if 'cloth_violet' in RN else 'cloth_purple')): e = p.ell(x, y, r_) & in_; p.flat(e, c, 2); p.flat(e & (p.xx + p.yy < x + y), c, 3)
    for x0 in range(20, 190, 23): p.step(p.poly([(x0, f), (x0 + 8, f), (x0 + 44, 14), (x0 + 36, 14)]) & in_, 1); p.flat(p.line((x0 + 10, f), (x0 + 46, 14)) & in_, 'ice', 3)      # the glass catches the light
    for y in (f - 26, f - 46): p.flat(p.rect(0, y, p.w, y + 1) & in_, 'copper', 2)
    base = p.rect(46, f - 8, 152, f + 1); p.lay(base, 'stone_warm', .8 - (p.xx - 46) * .003, lo=1, hi=4); [p.flat(p.rect(x, f - 8 + (i % 2) * 4, x + 1, f - 4 + (i % 2) * 4), 'stone_warm', 0) for i, x in enumerate(range(50, 152, 6))]; p.flat(p.rect(46, f - 4, 152, f - 3), 'stone_warm', 1); p.flat(p.rect(46, f - 8, 152, f - 7), 'stone_warm', 5)
    for i, x in enumerate(xs):                                        # the ribs on this side
        y = top[x]; m = p.stroke([(x, y), (x - 7, y + 12), (x - 9, (y + f) // 2 + 4), (x - 5, f - 5), (x - 2, f)], 3.1, 2.); p.cast(m, 2, 1); p.seam(m, B2, 0); bone(p, m)
    s = p.stroke(sp, 4.4, 1.6); p.seam(s, B2, 0); bone(p, s); [(p.flat(p.ell(x, y, 1., 3.4) & s, B2, 2), p.flat(p.poly([(x + 2, y - 3), (x + 5, y - 10 + abs(i - 5)), (x + 6, y - 3)]) & ~s, BO, 3)) for i, (x, y) in enumerate(path[8:-20:9])]
    # the door
    d = p.rect(72, f - 30, 88, f + 1) | (p.ell(80, f - 30, 8, 7) & (p.yy < f - 29)); p.flat(p.grow(d, 2, True), 'wood_dark', 1); p.lay(d, 'cloth_green', .7 - (p.xx - 72) * .02, lo=1, hi=3); [p.flat(p.rect(x, f - 37, x + 1, f + 1) & d, 'cloth_green', 0) for x in (76, 80, 84)]; w = p.ell(80, f - 26, 4, 4); p.flat(p.grow(w), 'wood_light', 2); p.flat(w, 'light_warm', 1); p.flat(p.rect(80, f - 30, 81, f - 22), 'wood', 2); p.ball(p.ell(85, f - 14, 1.4), 'gold', 85, f - 15, 2, 2, lo=3); p.flat(p.rect(68, f - 2, 92, f + 1), 'stone_warm', 4); p.flat(p.rect(68, f, 92, f + 1), 'stone_warm', 2)
    # his skull, by the step, ferns growing out of one eye
    sk = p.blob([(4, f - 10), (10, f - 20), (22, f - 30), (36, f - 34), (48, f - 28), (50, f - 14), (40, f - 9), (22, f - 8), (10, f - 7)], 2); p.seam(sk, B2, 0); p.lay(sk, BO, p.ballf(26, f - 28, 32, 24), lo=2, hi=4); j = p.poly([(7, f - 6), (24, f - 5), (44, f - 7), (44, f + 1), (12, f + 1)]); p.seam(j, B2, 0); p.lay(j, BO, .55 - (p.yy - f + 6) * .05, lo=2, hi=4)
    for x in (12, 18, 24, 30): p.flat(p.poly([(x, f - 8), (x + 4, f - 8), (x + 2, f - 3)]), BO, 4); p.flat(p.line((x + 4, f - 8), (x + 2, f - 3)), B2, 1)
    e = p.ell(34, f - 21, 5.4, 4.6, -.3); p.flat(e, 'ink', 1); p.flat(p.ell(11, f - 15, 1.8, 1.3), 'ink', 1); p.flat(p.line((20, f - 27), (28, f - 22), (24, f - 14)) & sk, B2, 2)
    for a, b, c in (((46, f - 32), (54, f - 44), (52, f - 58)), ((38, f - 34), (42, f - 46), (38, f - 56))): m = p.stroke([a, b, c], 3., 1.); p.seam(m, B2, 0); bone(p, m, base=-.06)
    for k, (dx, l) in enumerate(((-7, 6), (-4, 9), (0, 10), (4, 8), (7, 5))): q = p.curve((34, f - 20), (34 + dx // 2, f - 22 - l), (34 + dx, f - 20 - l + abs(dx) // 2)); p.flat(q, 'leaf', 2 + k % 3); p.flat(p.move(q, 0, -1) & ~q, 'leaf', 3 + k % 2)
    p.flat(p.rect(24, f - 47, 25, f - 40) | p.line((25, f - 47), (37, f - 52)), 'iron', 2); p.flat(p.rect(22, f - 40, 28, f - 32), 'iron', 1); p.flat(p.rect(23, f - 39, 27, f - 33), 'light_warm', 2)
    rubble(p, (56, 104, 128, 160, 3), f); p.shadow(88, f + 1, 80, 3.4)


RN = list(RAMPS)


# ------------------------------------------------------------------ the last battle
def skeleton(cloth, helm=None, arm='cards', seat=True):
    """An old soldier sitting down, side on, looking right: 46 x 54, his feet on row 51."""
    p = Pad(48, 54); f = 51; c = 16
    leg = p.stroke([(c, f - 16), (c + 12, f - 16), (c + 13, f - 3)], 2.2, 1.8, False); bone(p, leg); p.flat(p.poly([(c + 10, f - 5), (c + 15, f - 5), (c + 20, f - 1), (c + 20, f + 1), (c + 10, f + 1)]), 'leather', 2); p.flat(p.rect(c + 10, f, c + 20, f + 1), 'leather', 0)
    t = p.poly([(c - 6, f - 31), (c + 5, f - 31), (c + 7, f - 15), (c + 10, f - 13), (c + 4, f - 9), (c - 1, f - 12), (c - 6, f - 8), (c - 7, f - 16)]); p.lay(t, cloth, .8 - (p.xx - c + 7) * .03, lo=1, hi=3); p.flat(p.rect(c - 7, f - 18, c + 8, f - 16) & t, 'leather', 1); [p.flat(p.line((c + 1, f - 28 + k * 3), (c + 6, f - 29 + k * 3)) & t, BO, 3) for k in range(3)]; p.flat(p.line((c - 3, f - 14), (c - 4, f - 10)) & t, cloth, 0)
    p.flat(p.rect(c - 2, f - 34, c + 2, f - 30), B2, 3); S = p.ell(c + 1, f - 40, 8, 7.4) | p.rrect(c, f - 39, c + 9, f - 31, 2); p.seam(S, B2, 0); p.lay(S, BO, p.ballf(c - 2, f - 44, 11, 12), lo=2, hi=4)
    p.flat(p.ell(c + 2.4, f - 39.4, 2.2, 2.4), 'ink', 1); p.flat(p.ell(c + 7.6, f - 39.4, 1.5, 2.2), 'ink', 1); p.flat(p.rect(c + 5, f - 37, c + 6, f - 35), 'ink', 1); p.flat(p.rect(c + 2, f - 33, c + 9, f - 32), B2, 1); [p.flat(p.rect(x, f - 34, x + 1, f - 31), B2, 1) for x in (c + 3, c + 5, c + 7)]
    if helm == 'kettle': h = p.ell(c + 1, f - 45, 8.4, 5.4) & (p.yy < f - 43); p.lay(h, 'iron', p.ballf(c - 2, f - 48, 10, 7), lo=1, hi=5); b = p.ell(c + 1, f - 43.6, 12, 2.2); p.lay(b, 'iron', p.ballf(c - 4, f - 45, 16, 4), lo=2, hi=5); p.flat(b & (p.yy > f - 43), 'iron', 1)
    if helm == 'crest': h = p.ell(c, f - 43, 9, 8) & (p.yy < f - 40) & ~p.rect(c + 1, f - 43, c + 12, f - 30); p.lay(h, 'brass', p.ballf(c - 3, f - 48, 11, 10), lo=1, hi=5); p.flat(p.rect(c - 8, f - 41, c - 3, f - 33) & ~p.rect(c - 4, f - 41, c + 9, f - 33), 'brass', 2); q = p.stroke([(c + 4, f - 51), (c - 4, f - 52), (c - 11, f - 45), (c - 12, f - 38)], 2.4, 1.2); p.seam(q, 'cloth_red', 0); p.lay(q, 'cloth_red', p.tubef(q), lo=1, hi=3)
    if arm == 'cards':
        a = p.stroke([(c - 1, f - 28), (c + 4, f - 20), (c + 13, f - 23)], 2., 1.6, False); p.seam(a, B2, 0); bone(p, a)
        for k, (dx, r_) in enumerate(((0, 'cloth_blue'), (3, 'cloth_red'), (6, 'cloth_yellow'))): q = p.poly([(c + 11 + dx, f - 32 + k), (c + 16 + dx, f - 31 + k * 2), (c + 14 + dx, f - 23 + k), (c + 10 + dx * .6, f - 24 + k)]); p.flat(p.grow(q), 'ink', 1); p.flat(q, 'ui_paper', 4); p.flat(p.thin(q), r_, 3)
        p.flat(p.ell(c + 14, f - 23, 2, 1.8), BO, 4)
    elif arm == 'chin': a = p.stroke([(c - 1, f - 27), (c + 9, f - 19), (c + 9, f - 29)], 2., 1.7, False); p.seam(a, B2, 0); bone(p, a)
    elif arm == 'down': a = p.stroke([(c - 1, f - 28), (c - 5, f - 20), (c + 4, f - 15)], 2., 1.6, False); p.seam(a, B2, 0); bone(p, a)      # (the hand that is not busy)
    elif arm == 'rod': a = p.stroke([(c - 1, f - 28), (c + 5, f - 20), (c + 13, f - 22)], 2., 1.6, False); p.seam(a, B2, 0); bone(p, a)
    p.ink(); return p


@pad('wb_bonematch', 116, 72, foot=[5, 1])
def _(p):
    """The war, down to the last two: an elbow each on a keg, a treaty under the elbows, and moss on both of them."""
    f = p.h - 4; c = 58
    for x, w, r_ in ((14, 20, 'wood'), (82, 20, 'stone')): m = p.rrect(x, f - 15, x + w, f + 1, 2); p.cyl(m, r_, x, x + w, lo=1, hi=4); p.flat(p.ell(x + w / 2, f - 15, w / 2, 3), r_, 4); (p.flat(p.rect(x, f - 11, x + w, f - 9), 'iron', 2), p.flat(p.rect(x, f - 4, x + w, f - 2), 'iron', 2)) if r_ == 'wood' else None      # a keg, and a piece of a column
    p.stick(skeleton('cloth_blue', 'kettle', 'down'), 7, f - 51); p.stick(skeleton('cloth_red', 'crest', 'down'), 61, f - 51, True)
    k = p.rrect(c - 14, f - 19, c + 14, f + 1, 3) | (p.ell(c, f - 9, 16, 11) & (p.yy < f + 1)); p.seam(k, 'wood', 0); p.cyl(k, 'wood', c - 17, c + 16, lo=1, hi=4); [p.flat(p.rect(x, f - 19, x + 1, f + 1) & k, 'wood', 1) for x in (c - 9, c - 3, c + 3, c + 9)]; [p.flat(p.rect(c - 18, y, c + 18, y + 2) & k, 'iron', 3) for y in (f - 16, f - 4)]; [p.flat(p.rect(c - 18, y + 1, c + 18, y + 2) & k, 'iron', 1) for y in (f - 16, f - 4)]
    q = p.ell(c, f - 19, 17, 5); p.seam(q, 'wood', 0); p.flat(q, 'wood', 4); p.flat(p.ell(c, f - 19, 14.6, 3.8), 'wood', 3); [p.flat(p.line((x, f - 23), (x, f - 16)) & p.ell(c, f - 19, 14.6, 3.8), 'wood', 2) for x in (c - 8, c, c + 8)]
    s = p.poly([(c - 5, f - 21), (c + 7, f - 20), (c + 8, f - 9), (c + 5, f - 7), (c - 3, f - 9)]); p.seam(s, 'ui_paper', 0); p.lay(s, 'ui_paper', .9 - (p.yy - f + 21) / 30, lo=2, hi=4); [p.flat(p.rect(c - 2, y, c + 4 - (i % 2) * 2, y + 1), 'ui_paper', 1) for i, y in enumerate((f - 18, f - 16, f - 14))]; p.flat(p.ell(c + 4, f - 10, 1.8, 1.8), 'cloth_red', 2)      # the treaty: nobody has signed it
    for x, y, n in ((c - 22, f - 16, 3), (c + 23, f - 17, 3), (27, f - 51, 4), (30, f - 50, 3)): [p.flat(p.ell(x + i * 2.2, y - (i % 2), 1.9, 1.5), 'moss_fungal', 3 + i % 2, line=False) for i in range(n)]
    w = p.line((c + 17, f - 20), (c + 27, f - 31)) | p.line((c + 14, f - 21), (c + 25, f - 36)) | p.line((c + 20, f - 26), (c + 22, f - 22)) | p.line((c + 22, f - 31), (c + 25, f - 26)); p.flat(w & ~p.on, 'cloth_white', 2, line=False)      # a web
    rubble(p, (6, 40, 78, 109), f, r0=2.6); p.shadow(c, f + 1, 48, 3)
@part('wb_bonematch', 26, 18, 64, 36, 3, [[1, 3.1], [0, .12], [1, .1], [0, .14], [1, .1], [2, .12], [1, .12], [2, .9], [1, .2], [0, 1.6], [1, .14], [2, .1], [1, 2.2]])
def _(p, k):                                                           # their hands: a hair this way, a hair that way, for two hundred years
    f = p.h - 4; c = 58; d = (-1.6, 0, 1.6)[k]; hx, hy = c + d, f - 35 + abs(d) * .3
    for sg in (-1, 1): u = p.stroke([(c + sg * 27, f - 28), (c + sg * 11, f - 21.4)], 2.1, 1.9, False); p.seam(u, B2, 0); bone(p, u); a = p.stroke([(c + sg * 11, f - 21.4), (hx + sg * 1.4, hy + 1)], 1.9, 1.7, False); p.seam(a, B2, 0); bone(p, a); p.ball(p.ell(c + sg * 11, f - 21.4, 2.6, 2.4), BO, c + sg * 11 - 1, f - 23, 3, 3, lo=2)
    h = p.ell(hx - 1.4, hy, 3.4, 3.6) | p.ell(hx + 1.6, hy - .6, 3.2, 3.6); p.seam(h, B2, 0); p.ball(h, BO, hx - 2, hy - 2, 6, 6, lo=2, hi=4); [p.flat(p.line((int(hx - 3 + i * 2), int(hy - 3)), (int(hx - 3 + i * 2), int(hy + 1))) & h, B2, 1) for i in range(4)]


# ------------------------------------------------------------------ the nesting gun
@pad('wb_greatgun', 142, 90, foot=[7, 1])
def _(p):
    """A bronze gun four men long. It was fired twice. There has been a family of birds in it ever since."""
    f = p.h - 4; A, B_ = (28, f - 26), (122, f - 66); ang = math.atan2(B_[1] - A[1], B_[0] - A[0]); ux, uy = math.cos(ang), math.sin(ang); nx, ny = uy, -ux; at = lambda t, o: (A[0] + ux * t + nx * o, A[1] + uy * t + ny * o)
    p.lay(p.poly([(6, f - 4), (14, f - 14), (60, f - 34), (78, f - 32), (70, f - 20), (30, f - 2), (10, f + 1)]), 'wood', .7 - (p.yy - f + 34) * .012, lo=1, hi=4); p.flat(p.line((14, f - 11), (66, f - 29)), 'wood', 1)
    g = p.poly([at(-4, 11), at(6, 14), at(40, 12.5), at(92, 9), at(104, 9), at(104, -9), at(92, -9), at(40, -12.5), at(6, -14), at(-4, -11)]) | p.ell(*at(-9, 0), 6, 6); o = ((p.xx - A[0]) * nx + (p.yy - A[1]) * ny); p.seam(g, 'copper', 0); p.lay(g, 'copper', .52 + o / 30, lo=1, hi=4, cuts=[.22, .46, .74])
    u = (p.xx - A[0]) * ux + (p.yy - A[1]) * uy; n = p.soft(7, 6); v = g & (n > .56) & (o < 6); p.lay(v, 'cloth_teal', .52 + o / 30, lo=1, hi=3)                # green where the rain sits
    for a, b in ((4, 9), (34, 39), (62, 66), (92, 104)): r_ = p.poly([at(a, 16 - a * .06), at(b, 16 - a * .06), at(b, -16 + a * .06), at(a, -16 + a * .06)]); p.seam(r_ & g if a < 90 else r_, 'copper', 0); p.lay(r_, 'copper', .62 + o / 26, lo=1, hi=4, cuts=[.2, .42, .7])
    x, y = at(50, 2); lh = p.ell(x, y, 5, 5); p.flat(lh, 'copper', 1); p.flat(p.ell(x - .5, y - .5, 4, 4), 'gold', 3); p.flat(p.ell(x - .5, y, 1.6, 2), 'copper', 0)
    x, y = at(103, 0); mz = p.ell(x + 1, y - .5, 4.6, 9.8, ang); p.flat(mz, 'copper', 4); p.flat(p.ell(x + 1.4, y - .4, 3.2, 7.8, ang), 'ink', 1)
    # the wheel
    cx, cy, R0 = 60, f - 19, 19.5; W = p.ell(cx, cy, R0); p.cast(W, 3, 2); p.seam(W, 'iron', 0); hole = p.ell(cx, cy, R0 - 5); ring = W & ~hole; p.lay(ring, 'wood', .6 - ((p.xx - cx) + (p.yy - cy)) / 60, lo=1, hi=4); p.flat(W & ~p.ell(cx, cy, R0 - 1.6), 'iron', 3); p.flat(W & ~p.ell(cx, cy, R0 - 1.6) & (p.xx + p.yy > cx + cy + 6), 'iron', 1); p.flat(p.grow(hole) & ~hole & W, 'wood', 0)
    for k in range(10): t = k * math.pi / 5 + .15; m = p.stroke([(cx + 3 * math.cos(t), cy + 3 * math.sin(t)), (cx + (R0 - 4) * math.cos(t), cy + (R0 - 4) * math.sin(t))], 1.3, 1.3, False); p.lay(m, 'wood', .8 if math.sin(t) < .3 else .45, lo=1, hi=4); p.flat(p.grow(m) & ~m & hole & p.on, 'wood', 0)
    p.ball(p.ell(cx, cy, 5), 'iron', cx - 2, cy - 2, 6, 6, lo=1, hi=5); p.flat(p.ell(cx, cy, 1.6), 'iron', 0)
    # the nest, and who lives in it
    x, y = at(105, -3); q = p.none(); r = p.rng
    for k in range(26): a = r.uniform(-9, 9); l = r.uniform(4, 8); s = p.line((int(x + a - l / 2), int(y + 3 + r.uniform(-3, 3))), (int(x + a + l / 2), int(y + 3 + r.uniform(-3, 3)))); p.flat(s, 'straw', 1 + k % 4); q |= s
    for dx, s_ in ((-6, 0), (0, 2), (6, 0)): h = p.ell(x + dx, y - 3 - s_, 3, 3); p.seam(h, 'bark', 0); p.flat(h, 'fur_fox', 3); p.flat(h & (p.xx > x + dx + 1), 'fur_fox', 2); p.px(x + dx - 1, y - 4 - s_, 'ink', 0); p.px(x + dx + 2, y - 4 - s_, 'ink', 0); p.flat(p.poly([(x + dx - 1, y - 5 - s_), (x + dx + 2, y - 5 - s_), (x + dx + .5, y - 9 - s_)]), 'petal_yellow', 2); p.px(x + dx, y - 6 - s_, 'petal_red', 2)
    for k in range(10): a = r.uniform(-9, 9); s = p.line((int(x + a - 3), int(y + 1 + r.uniform(0, 3))), (int(x + a + 3), int(y + 1 + r.uniform(0, 3)))); p.flat(s, 'straw', 2 + k % 3)
    for x_ in (84, 90, 96): p.tuft(x_, f, 'grass_steppe', n=4, h=8)
    [(p.flat(p.line((x_, f), (x_ + 1, f - h)), 'leaf', 2), p.flat(p.ell(x_ + 1.5, f - h - 1, 2.2, 1.8), c, 3), p.px(x_ + 1, f - h - 1, 'petal_yellow', 3)) for x_, h, c in ((34, 9, 'petal_red'), (40, 6, 'petal_white'), (80, 10, 'petal_white'), (87, 7, 'petal_red'))]; rubble(p, (10, 48, 74, 102), f); p.shadow(58, f + 1, 52, 3.4)


@pad('wb_balls', 38, 38, foot=[1, 1])
def _(p):
    """The shot that was left over, stacked, with a pot of something on top."""
    f = p.h - 4
    for y, xs in ((f - 4, (8, 18.5, 29)), (f - 12, (13.2, 23.8))):
        for x in xs: m = p.ell(x, y, 5.4); p.seam(m, 'iron', 0); p.ball(m, 'iron', x - 2, y - 2, 6.4, 6.4, lo=1, hi=4)
    m = p.poly([(13, f - 24), (24, f - 24), (22, f - 16), (15, f - 16)]); p.seam(m, 'clay', 0); p.cyl(m, 'clay', 13, 24, lo=1, hi=4); p.flat(p.rect(12, f - 25, 25, f - 23), 'clay', 4); leaves(p, [(15, f - 27), (21, f - 27), (18, f - 30)], 3.4); [p.px(x, y, 'cloth_pink', 3) for x, y in ((14, f - 28), (18, f - 31), (22, f - 28), (19, f - 27))]; p.shadow(18.5, f + 1, 16, 2)


# ------------------------------------------------------------------ the shield house
@pad('wb_shieldhouse', 122, 104, foot=[6, 2], lights=[['window', 34, 74, 1.2], ['window', 90, 74, 1.2]])
def _(p):
    """A cottage roofed with shields, no two alike, a helmet on the chimney to keep the rain out."""
    f = p.h - 4; w = p.rect(18, 56, 104, f + 1); p.lay(w, 'stone_warm', .82 - (p.xx - 18) * .004, lo=2, hi=3); r = p.rng
    for j, y in enumerate(range(56, f, 7)):
        x = 18 - (j % 2) * 6
        while x < 104: l = r.choice([9, 11, 13, 15]); q = p.rect(x, y, x + l, y + 7) & w; p.flat(q & ~p.move(q, -1, -1), 'stone_warm', 1); p.flat(q & p.rect(x + 1, y + 1, x + l - 2, y + 2), 'stone_warm', 4 if x < 62 else 3); x += l
    p.flat(p.rect(18, 56, 104, 62), 'stone_warm', 1)
    ch = p.rect(82, 10, 96, 40); p.cyl(ch, 'stone', 82, 96, lo=1, hi=4); [p.flat(p.rect(82, y, 96, y + 1), 'stone', 1) for y in range(16, 40, 6)]; h = p.ell(89, 9, 10, 8.4) & (p.yy < 12); p.seam(h, 'steel', 0); p.lay(h, 'steel', p.ballf(85, 4, 13, 11), lo=1, hi=5); p.flat(p.rect(78, 11, 100, 14), 'steel', 3); p.flat(p.rect(78, 13, 100, 14), 'steel', 1); p.flat(p.rect(88, 1, 90, 12), 'steel', 4); [p.px(x, 12, 'gold', 4) for x in (80, 85, 92, 97)]
    roof = p.poly([(8, 60), (24, 22), (98, 22), (114, 60)]); p.flat(roof, 'wood_dark', 0); C_ = ('cloth_red', 'cloth_blue', 'cloth_green', 'cloth_yellow', 'cloth_teal', 'cloth_purple', 'cloth_orange', 'steel', 'cloth_navy'); k = 0
    for j, y in enumerate((28, 38, 48, 57)):                          # the shields, a row over a row
        x0 = 27 - j * 4.4 - (j % 2) * 2; n = 6 + j + (j > 1)
        for i in range(n):
            x = x0 + i * (122 - 2 * x0) / (n - 1); R0 = 7.4; m = p.ell(x, y, R0, R0 * .92); c = C_[(k * 4 + j) % 9]; e = C_[(k * 4 + j + 3) % 9]; k += 1; p.seam(m, 'ink', 1); lt = p.ballf(x - 2, y - 3, R0 * 1.4, R0 * 1.4) - (x - 61) * .0022; hi = 4 if c == 'steel' else 3; p.lay(m, c, lt, lo=1 if c != 'steel' else 2, hi=hi)
            if k % 4 == 0: p.lay(m & (np.abs(p.xx - x) < 1.6), e, lt, lo=1, hi=3); p.lay(m & (np.abs(p.yy - y) < 1.6), e, lt, lo=1, hi=3)
            elif k % 4 == 1: p.lay(m & (np.abs(p.xx - x + p.yy - y) < 2.6), e, lt, lo=1, hi=3)
            elif k % 4 == 2: p.lay(m & (p.xx > x), e, lt, lo=1, hi=3)
            p.flat(m & ~p.ell(x, y, R0 - 1.3, R0 * .92 - 1.3), 'iron', 4); p.flat(m & ~p.ell(x, y, R0 - 1.3, R0 * .92 - 1.3) & (p.xx + p.yy > x + y + 1), 'iron', 2); p.flat(p.ell(x, y, 1.7), 'brass', 4); p.px(x + 1, y + 1, 'brass', 1)
    d = p.rect(52, 68, 70, f + 1) | (p.ell(61, 68, 9, 7) & (p.yy < 69)); p.flat(p.grow(d, 2, True), 'wood', 3); p.flat(p.grow(d), 'wood', 0); p.lay(d, 'wood_dark', .7 - (p.xx - 52) * .012, lo=1, hi=3); [p.flat(p.rect(x, 60, x + 1, f + 1) & d, 'wood_dark', 0) for x in (56, 61, 66)]; p.flat(p.rect(52, 74, 70, 76) | p.rect(52, 88, 70, 90), 'iron', 3); m = p.ell(61, 80, 3); p.flat(m, 'brass', 3); p.flat(p.ell(61, 80.5, 1.6), 'wood_dark', 1); p.flat(p.rect(48, f - 1, 74, f + 1), 'stone_warm', 4)
    for x in (28, 84): q = p.rect(x, 69, x + 13, 81); p.flat(p.grow(q, 2), 'wood', 3); p.flat(p.grow(q), 'wood', 0); p.flat(q, 'light_warm', 0); p.flat(p.rect(x, 69, x + 13, 72), 'light_warm', 1); p.flat(p.rect(x + 6, 69, x + 7, 81) | p.rect(x, 75, x + 13, 76), 'wood', 2); p.flat(p.rect(x - 2, 84, x + 15, 87), 'wood', 2); leaves(p, [(x + 1, 83), (x + 7, 82), (x + 12, 83)], 2.8, 'leaf', x); [p.px(x + a, 81 + a % 3, 'petal_red' if x < 50 else 'petal_yellow', 3) for a in (0, 4, 8, 12)]
    rubble(p, (16, 46, 78, 106), f, 'stone_warm', 3); p.shadow(61, f + 1, 50, 3)


@pad('wb_spearfence', 64, 36, foot=[4, 1])
def _(p):
    """Spears make a good fence. Nobody leans on it."""
    f = p.h - 4
    for i, x in enumerate((5, 13, 21, 29, 37, 45, 53)): h = (26, 28, 25, 27, 29, 26, 27)[i]; p.flat(p.rect(x + 1, f - h + 6, x + 3, f + 1), 'wood', 3); p.flat(p.rect(x + 2, f - h + 6, x + 3, f + 1), 'wood', 1); q = p.poly([(x - 1, f - h + 7), (x + 2, f - h - 1), (x + 5, f - h + 7), (x + 2, f - h + 9)]); p.flat(q, 'steel', 3); p.flat(q & (p.xx < x + 2), 'steel', 5)
    for y in (f - 15, f - 6): q = p.rect(2, y, 61, y + 3); p.cast(q, 0, 1); p.flat(q, 'wood', 3); p.flat(p.rect(2, y, 61, y + 1), 'wood', 4); p.flat(p.rect(2, y + 2, 61, y + 3), 'wood', 1); [p.flat(p.rect(x, y - 1, x + 4, y + 4), 'straw', 2) for x in (5, 29, 53)]
    p.shadow(32, f + 1, 28, 1.8)


def helmpot(name, col, flower):
    @pad(name, 28, 32, foot=[1, 1])
    def _(p):
        f = p.h - 4; [p.flat(p.line((14, f - 8), (x, f - 18 - (x % 3))), 'leaf', 2 + x % 2) for x in (8, 12, 16, 20)]; leaves(p, [(9, f - 13), (14, f - 15), (19, f - 13)], 3.6, 'leaf', 7)
        for x, y in ((8, f - 18), (13, f - 20), (19, f - 18), (15, f - 15), (10, f - 14)): [p.px(x + a, y + b, flower, 3 if a + b < 1 else 2) for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1))]; p.px(x, y, 'petal_yellow', 3)
        m = p.ell(14, f - 11, 9, 11) & (p.yy > f - 11) & (p.yy < f + 1); p.seam(m, col, 0); p.lay(m, col, p.ballf(10, f - 10, 11, 12), lo=1, hi=4); p.flat(p.rect(4, f - 11, 24, f - 8), col, 4); p.flat(p.rect(4, f - 9, 24, f - 8), col, 1); p.flat(p.rect(13, f - 8, 15, f), col, 1); [p.px(x, f - 10, 'gold', 4) for x in (7, 14, 21)]; p.shadow(14, f + 1, 9, 1.8)
helmpot('wb_helmpot_a', 'steel', 'petal_red'); helmpot('wb_helmpot_b', 'brass', 'petal_violet')


# ------------------------------------------------------------------ the angler
@pad('wb_angler', 132, 74, foot=[5, 1])
def _(p):
    """A pier, a rod, a float. The lake left about two hundred years ago. He is a patient man."""
    f = p.h - 4; y = f - 14; x0, x1 = 6, 84
    for x in (12, 38, 64, 80): p.cyl(p.rect(x - 2, y - 2, x + 3, f + 1), 'wood_dark', x - 2, x + 3, lo=1, hi=4)
    p.flat(p.line((14, y + 4), (36, f - 2)) | p.line((40, y + 4), (62, f - 2)), 'wood_dark', 1); d = p.poly([(x0 + 4, y - 7), (x1 - 2, y - 7), (x1, y), (x0, y)]); p.lay(d, 'wood', .86 - (p.xx - 40) * .002, lo=3, hi=5, cuts=[.5, .8]); [p.flat(p.line((x, y - 7), (x - 1, y)) & d, 'wood', 1) for x in range(x0 + 9, x1, 7)]; e = p.rect(x0, y, x1, y + 4); p.flat(e, 'wood', 2); p.flat(p.rect(x0, y, x1, y + 1), 'wood', 4); p.flat(p.rect(x0, y + 3, x1, y + 4), 'wood', 0); p.clear(p.rect(28, y - 7, 33, y + 4)); p.flat(p.rect(28, y - 6, 33, y + 3), 'ink', 1)      # one plank gone
    q = Pad(58, 62); q.stick(skeleton('cloth_teal', None, 'rod'), 4, 8); q.stick(hat('straw'), 9, 0); p.stick(q, 49, y - 55)
    rod = p.curve((78, y - 23), (96, y - 38), (112, y - 45), (122, y - 43)); p.seam(rod, 'bark', 0); p.flat(rod, 'wood_light', 3); p.flat(p.rect(122, y - 43, 123, f - 5), 'cloth_white', 2, line=False)
    b = p.poly([(30, y - 14), (42, y - 14), (40, y - 4), (32, y - 4)]); p.seam(b, 'iron', 0); p.cyl(b, 'iron', 30, 42, lo=1, hi=5); p.flat(p.ell(36, y - 14, 6, 1.8), 'iron', 1); [p.flat(m, BO, 3) for m in (p.line((33, y - 14), (31, y - 20)), p.line((38, y - 14), (41, y - 21)))]; p.flat(p.poly([(29, y - 23), (33, y - 23), (31, y - 19)]) | p.poly([(39, y - 24), (44, y - 23), (41, y - 20)]), BO, 4); p.flat(p.curve((30, y - 15), (36, y - 22), (42, y - 15)) & ~p.on, 'iron', 2)      # today's catch, long since only bones
    rubble(p, (4, 26, 52, 90), f, r0=2.4); p.shadow(46, f + 1, 40, 2.6); p.shadow(122, f + 1, 4, 1.4)
@part('wb_angler', 116, 60, 14, 14, 3, [[0, 6.4], [1, .1], [0, .16], [2, .1], [1, .12], [0, 9.2], [1, .12]])
def _(p, k): f = p.h - 4; y = f - 3 + (0, 1, 2)[k]; fl = p.ell(122.5, y, 2.6, 3) & (p.yy < f + 1); p.flat(fl, 'cloth_white', 4); p.flat(fl & (p.yy < y), 'cloth_red', 2)      # it moves, sometimes. There has been no water for two hundred years


@pad('wb_fishbones', 30, 16, solid=False)
def _(p): p.flat(p.line((6, 8), (22, 8)), BO, 3); [p.flat(p.line((x, 5 + abs(x - 14) // 4), (x - 1, 8)) | p.line((x - 1, 8), (x, 11 - abs(x - 14) // 4)), BO, 3) for x in (9, 13, 17)]; h = p.poly([(20, 5), (25, 6), (27, 8), (25, 10), (20, 11)]); p.flat(h, BO, 4); p.px(24, 7, 'ink', 0); p.flat(p.poly([(3, 4), (7, 8), (3, 12)]), BO, 3); p.shadow(15, 13, 11, 1.4)


# ------------------------------------------------------------------ the playground
@pad('wb_trebuchet', 148, 124, foot=[6, 1])
def _(p):
    """It used to throw rocks at a castle. The castle is gone, and there is a swing on it."""
    f = p.h - 4; W_ = 'wood'
    def beam(a, b, r_=2.6, d=0., ramp=W_): m = p.stroke([a, b], r_, r_, False); p.cast(m, 1, 2); p.seam(m, ramp, 0); p.lay(m, ramp, p.tubef(m, 2.4) - d, lo=1, hi=4); return m
    for a, b in (((36, f - 9), (58, 40)), ((92, f - 9), (66, 40))): beam(a, b, 2.4, .22)                                 # the far frame
    arm = p.stroke([(30, 66), (64, 38), (128, 8)], 4.0, 2.0, False)
    # the box of stones, painted by whoever plays here
    beam((30, 64), (30, 76), 1.4, .1, 'iron'); q = p.poly([(12, 74), (48, 74), (45, 100), (15, 100)]); p.seam(q, W_, 0); p.lay(q, 'wood_light', .85 - (p.xx - 12) * .012, lo=1, hi=3); [p.flat(p.rect(x, 74, x + 1, 100) & q, 'wood_light', 0) for x in (20, 29, 38)]; p.flat(p.rect(11, 73, 49, 77), 'iron', 3); p.flat(p.rect(11, 76, 49, 77), 'iron', 1)
    e = p.ell(24, 89, 7.4, 7.2); p.flat(e, 'petal_yellow', 2); p.flat(e & ~p.thin(e), 'petal_yellow', 0); p.flat(p.rect(21, 86, 23, 89) | p.rect(26, 86, 28, 89), 'ink', 1); p.flat(p.curve((20, 91), (24, 94), (29, 91)), 'ink', 1); [p.px(x, y, c, 3) for x, y, c in ((17, 81, 'petal_red'), (18, 82, 'petal_red'), (17, 83, 'petal_red'), (16, 82, 'petal_red'), (42, 95, 'petal_blue'), (43, 96, 'petal_blue'), (41, 96, 'petal_blue'), (42, 97, 'petal_blue'))]
    p.cast(arm, 1, 3); p.seam(arm, W_, 0); p.lay(arm, W_, p.tubef(arm, 2.6), lo=1, hi=4); [p.flat(p.ell(x, y, 4.6, 4.2, -.5) & p.grow(arm), 'straw', 2) for x, y in ((44, 54), (88, 27), (110, 16))]
    for a, b in (((22, f - 6), (60, 38)), ((104, f - 6), (66, 38))): beam(a, b, 3.)
    beam((36, f - 32), (92, f - 32), 2.2); p.ball(p.ell(63, 39, 6, 5.6), 'iron', 61, 37, 7, 7, lo=1, hi=5); p.flat(p.ell(63, 39, 2), 'iron', 0); b = p.rect(12, f - 9, 114, f - 2); p.cast(b, 0, 2); p.seam(b, W_, 0); p.lay(b, W_, .92 - (p.yy - f + 9) / 9 - (p.xx - 12) * .001, lo=1, hi=5); [p.flat(p.rect(x, f - 9, x + 2, f - 2), 'iron', 3) for x in (28, 62, 98)]
    for x in (22, 104): W = p.ell(x, f - 6, 7) & (p.yy < f + 1); p.seam(W, 'iron', 0); p.flat(W, 'iron', 3); p.flat(p.ell(x, f - 6, 5.2) & (p.yy < f + 1), W_, 3); p.flat(p.ell(x, f - 6, 2), 'iron', 4)
    for k, x in enumerate(range(66, 124, 9)): y = 38 - (x - 64) * .47 + 3; p.flat(p.poly([(x, y), (x + 6, y - 2.6), (x + 4, y + 6)]), ('cloth_blue', 'cloth_yellow', 'cloth_red', 'cloth_green')[k % 4], 3)                             # bunting along the arm
    rubble(p, (12, 46, 84, 116), f, r0=2.6); p.shadow(64, f + 1, 54, 3); p.shadow(117, f + 2, 13, 1.8)
@part('wb_trebuchet', 99, 10, 38, 114, 6, [[0, .34], [1, .16], [2, .13], [3, .13], [4, .16], [5, .36], [4, .16], [3, .13], [2, .13], [1, .16]])
def _(p, k):                                                           # Mila on it, toward us and away again: lower as she comes, higher as she goes
    f = p.h - 4; d = (4, 3, 0, -3, -6, -8)[k]; kid = Image.new('RGBA', (32, 44)); kid.paste(seated('child_b'), (0, 0)); kick = (2, 1, 0, 0, -1, -2)[k]
    if kick: a = np.array(kid); bot = kid.getbbox()[3]; feet = a[bot - 5:bot].copy(); a[bot - 5:] = 0; a[bot - 5 + kick:bot + kick] = feet; kid = Image.fromarray(a, 'RGBA')
    for x, y in ((108, 20), (126, 12)): p.flat(p.rect(x, y, x + 1, f - 20 + d), 'straw', 3); p.flat(p.rect(x + 1, y + 3, x + 2, f - 20 + d), 'straw', 1)
    s = p.rrect(103, f - 21 + d, 132, f - 16 + d, 1); p.seam(s, 'cloth_red', 0); p.lay(s, 'cloth_red', .9 - (p.yy - d - f + 21) / 6, lo=1, hi=3); return kid, 102, 75 + d


@pad('wb_shieldslide', 74, 56, foot=[4, 1])
def _(p):
    """A slide: a tower shield, laid against a barrel and polished by the seats of a great many pants."""
    f = p.h - 4; q = p.rect(50, 14, 68, f + 1); p.cyl(q, 'wood', 50, 68, lo=1, hi=4); [p.flat(p.rect(49, y, 69, y + 2), 'iron', 3) for y in (18, 34, f - 6)]; p.flat(p.ell(59, 14, 9, 3), 'wood', 4); [p.flat(p.rect(66, y, 72, y + 2), 'wood_light', 3) for y in (22, 30, 38, 46)]; p.flat(p.rect(70, 14, 72, f + 1), 'wood_light', 2)
    m = p.poly([(6, f - 1), (12, f - 9), (46, 12), (56, 10), (58, 15), (20, f), (8, f + 1)]); p.seam(m, 'steel', 0); p.lay(m, 'cloth_blue', .7 - (p.xx - 6) * .002, lo=2, hi=3); e = p.poly([(12, f - 7), (48, 13), (56, 12), (18, f - 1)]); p.flat(e, 'cloth_blue', 3); p.flat(p.poly([(20, f - 7), (48, 15), (50, 15), (24, f - 6)]), 'cloth_white', 4); p.flat(m & ~p.thin(m, 1), 'steel', 4); x, y = 33, 28; g = p.poly([(x, y - 5), (x + 5, y), (x, y + 6), (x - 5, y + 1)]); p.flat(g, 'gold', 4); p.flat(g & (p.xx > x), 'gold', 3)
    p.bank('barrens', 14, f + 1, 12, 3, lo=2, hi=6); p.shadow(38, f + 1, 32, 2.4)


@pad('wb_sandbox', 56, 28, foot=[3, 1])
def _(p):
    """A sandbox in a round shield, with helmets for pails. Somebody has built the castle again."""
    f = p.h - 4; o = p.ell(28, f - 6, 25, 8) & (p.yy < f + 1); p.seam(o, 'iron', 0); p.lay(o, 'iron', p.ballf(20, f - 12, 32, 12), lo=1, hi=5); s = p.ell(28, f - 7.4, 21.4, 5.8); p.lay(s, 'sand', .7 - (p.xx - 28) * .006, lo=3, hi=6); p.flat(s & ~p.move(s, 0, 1), 'sand', 2)
    for x, h in ((22, 9), (29, 13), (36, 9)): t = p.rect(x - 3, f - 7 - h, x + 4, f - 6); p.seam(t, 'sand', 1); p.cyl(t, 'sand', x - 3, x + 4, lo=2, hi=6); [p.flat(p.rect(a, f - 9 - h, a + 2, f - 7 - h), 'sand', 6 - (a > x)) for a in (x - 3, x + 2)]
    p.flat(p.rect(29, f - 25, 30, f - 20), 'wood', 2); p.flat(p.poly([(30, f - 25), (35, f - 23), (30, f - 21)]), 'cloth_red', 3); m = p.ell(45, f - 7, 4.6, 5) & (p.yy < f - 5); p.seam(m, 'steel', 0); p.ball(m, 'steel', 43, f - 10, 6, 6, lo=1, hi=5); p.flat(p.rect(10, f - 9, 17, f - 7), 'wood_light', 3); p.flat(p.rect(7, f - 10, 11, f - 6), 'steel', 3); p.shadow(28, f + 1, 24, 2.2)


# ------------------------------------------------------------------ the dice
def die(p, c, y, s, pips, tilt=0):
    """A die of old bone standing on its edge toward us: the top, a lit face and a dark one. c: its front edge, y: its top corner, s: half its width."""
    k = s * .46; h = s * 1.12; T_ = [(c - s, y + k + tilt), (c, y), (c + s, y + k - tilt), (c, y + k * 2)]; L_ = [(c - s, y + k + tilt), (c, y + k * 2), (c, y + k * 2 + h), (c - s, y + k + h + tilt)]; R_ = [(c, y + k * 2), (c + s, y + k - tilt), (c + s, y + k + h - tilt), (c, y + k * 2 + h)]
    a, b, d = p.blob([q for i in range(4) for q in (tuple(np.array(T_[i]) * .93 + np.array(T_[(i + 1) % 4]) * .07), tuple(np.array(T_[i]) * .07 + np.array(T_[(i + 1) % 4]) * .93))], 1), p.poly(L_), p.poly(R_); p.flat(p.poly(T_), BO, 4); p.lay(b, BO, .8 - (p.yy - y - k) / h * .3, lo=2, hi=3); p.lay(d, B2, .8 - (p.yy - y - k) / h * .3, lo=2, hi=3); p.flat(p.line(tuple(map(int, T_[0])), tuple(map(int, T_[3])), tuple(map(int, T_[2]))), BO, 4); p.flat(p.line((int(c), int(y + k * 2)), (int(c), int(y + k * 2 + h - 1))), BO, 4)
    def pip(q, u, v, face):                                           # u, v from 0 to 1 across the face
        A_, B2_, C2 = (np.array(z, float) for z in face); x, y_ = A_ + (B2_ - A_) * u + (C2 - A_) * v; m = p.ell(x, y_, s * .13, s * (.075 if q == 't' else .15), 0 if q == 't' else (.42 if q == 'l' else -.42)); p.flat(m, 'ink', 1); p.flat(m & ~p.move(m, 0, -1), B2, 1 if q == 'r' else 3)
    F_ = {'t': (T_[0], T_[1], T_[3]), 'l': (L_[0], L_[1], L_[3]), 'r': (R_[0], R_[1], R_[3])}; AT = {1: [(.5, .5)], 2: [(.26, .26), (.74, .74)], 3: [(.24, .24), (.5, .5), (.76, .76)], 4: [(.27, .27), (.73, .27), (.27, .73), (.73, .73)], 5: [(.25, .25), (.75, .25), (.25, .75), (.75, .75), (.5, .5)], 6: [(.28, .22), (.28, .5), (.28, .78), (.72, .22), (.72, .5), (.72, .78)]}
    for q, n in zip('tlr', pips): [pip(q, u, v, F_[q]) for u, v in AT[n]]
    p.flat(p.line((int(c - s * .7), int(y + k * 1.9)), (int(c - s * .5), int(y + k * 2 + h * .3)), (int(c - s * .62), int(y + k * 2 + h * .5))), B2, 1); return y + k * 2 + h


@pad('wb_die_a', 78, 80, foot=[4, 2])
def _(p):
    """A die as big as a hut. One."""
    f = p.h - 4; die(p, 39, 2, 33, (1, 3, 2)); p.clear(p.yy > f + 1); rubble(p, (6, 14, 24, 37, 50, 62, 72), f, r0=5); p.shadow(39, f + 1, 36, 3.6)


@pad('wb_die_b', 104, 72, foot=[5, 1])
def _(p):
    """The other one. Also one. There is a cart under it."""
    f = p.h - 4
    for x0, y0, x1, y1 in ((4, f - 4, 34, f - 12), (6, f - 12, 30, f - 6), (66, f - 6, 100, f - 14), (70, f - 14, 98, f - 4), (40, f - 2, 88, f - 4)): m = p.stroke([(x0, y0), (x1, y1)], 2.2, 2., False); p.seam(m, 'wood', 0); p.lay(m, 'wood', .7, lo=2, hi=4)
    die(p, 52, 2, 28, (1, 5, 4), 3); p.clear(p.yy > f + 1)
    for x, a in ((15, 0), (91, 1)):
        W = p.ell(x, f - 7, 8.6, 8.6 if a == 0 else 5) & (p.yy < f + 1); p.seam(W, 'iron', 0); p.flat(W, 'iron', 3); q = p.ell(x, f - 7, 6.6, 6.6 if a == 0 else 3.2) & (p.yy < f + 1); p.flat(q, 'bark_dark', 1); [p.flat(p.line((x, f - 7), (int(x + 7 * math.cos(t)), int(f - 7 + (7 if a == 0 else 3.4) * math.sin(t)))) & q, 'wood', 4 - (k > 2)) for k, t in enumerate(np.arange(.3, 6.2, 1.05))]; p.flat(p.ell(x, f - 7, 1.8), 'iron', 4)
    [p.ball(p.ell(x, y, 2.6), c, x - 1, y - 1, 3.4, 3.4, lo=1, hi=3) for x, y, c in ((30, f - 1, 'cloth_red'), (36, f, 'cloth_red'), (72, f, 'cloth_red'))]; rubble(p, (24, 44, 56, 80), f, r0=3.6); p.shadow(52, f + 1, 46, 3)


@pad('wb_tally', 40, 46, foot=[1, 1])
def _(p):
    """The score, cut into a slab taller than a door used to be. Somebody was winning."""
    f = p.h - 4; m = p.blob([(5, f + 2), (6, 14), (12, 5), (25, 4), (34, 11), (35, f + 2)], 2) & (p.yy < f + 1); p.lay(m, 'stone_warm', .8 - (p.xx - 6) * .016, lo=1, hi=4)
    for k, (x, y) in enumerate(((11, 13), (22, 13), (11, 23), (22, 23), (11, 33))): n = 4 if k < 4 else 2; [p.flat(p.rect(x + i * 2, y, x + 1 + i * 2, y + 7) & m, 'stone_warm', 0) for i in range(n)]; p.flat(p.line((x - 1, y + 6), (x + 7, y)) & m, 'stone_warm', 0) if n == 4 else None
    rubble(p, (6, 20, 33), f, r0=3); p.shadow(20, f + 1, 16, 2)


# ------------------------------------------------------------------ dead letters
def letter(p, x, y, w=8, h=5, tilt=0, seal=True): m = p.poly([(x, y + tilt), (x + w, y - tilt), (x + w, y + h - tilt), (x, y + h + tilt)]); p.seam(m, 'ui_paper', 0); p.flat(m, 'ui_paper', 3); p.flat(p.line((x, int(y + tilt)), (x + w // 2, y + h // 2), (x + w - 1, int(y - tilt))) & m, 'ui_paper', 1); (p.px(x + w // 2, y + h // 2, 'cloth_red', 2)) if seal else None


@pad('wb_mailwagon', 128, 96, foot=[6, 1], lights=[['lamp', 106, 34, .9]])
def _(p):
    """The post office of a war that is over: a wagon of pigeonholes, every one of them full."""
    f = p.h - 4; x0, x1 = 18, 104; b = p.rect(x0, 26, x1, f - 14); p.flat(b, 'wood_dark', 0)
    r = p.rng
    for j in range(4):
        for i in range(8):                                            # the pigeonholes
            x, y = x0 + 3 + i * 10.4, 31 + j * 10; q = p.rect(x, y, x + 9, y + 8); p.flat(q, 'wood_dark', 1); p.flat(p.rect(x, y, x + 9, y + 2), 'wood_dark', 0); n = r.choice([2, 3, 3, 4])
            for k in range(n): h = r.choice([4, 5, 6]); c = r.choice(['ui_paper', 'ui_paper', 'cloth_white', 'ui_paper', 'cloth_blue']); z = p.rect(x + 1 + k * 2, y + 8 - h, x + 2.6 + k * 2, y + 8); p.flat(z, c, 3 - k % 2)
    for y in range(29, f - 14, 10): z = p.rect(x0, y, x1, y + 2); p.flat(z, 'wood', 3); p.flat(p.rect(x0, y + 1, x1, y + 2), 'wood', 1)
    for i in range(9): x = x0 + 1 + i * 10.4; z = p.rect(x, 29, x + 1.6, f - 14); p.flat(z, 'wood', 3 if i < 6 else 2)
    fr = b & ~p.rect(x0 + 2, 29, x1 - 2, f - 17); p.lay(fr, 'wood', .82 - (p.xx - x0) * .004, lo=2, hi=4); p.flat(p.rect(x0 - 3, f - 17, x1 + 3, f - 12), 'wood', 3); p.flat(p.rect(x0 - 3, f - 17, x1 + 3, f - 16), 'wood', 5); p.flat(p.rect(x0 - 3, f - 13, x1 + 3, f - 12), 'wood', 1)
    # the roof, a curved one of green canvas, a post horn painted on a board
    m = p.poly([(12, 28), (14, 18), (24, 11), (98, 11), (108, 18), (110, 28)]); p.seam(m, 'cloth_green', 0); p.lay(m, 'cloth_green', .95 - (p.yy - 10) / 22, lo=1, hi=4); [p.flat(p.rect(x, 11, x + 1, 28) & m, 'cloth_green', 1) for x in (33, 52, 71, 90)]; [p.flat(p.poly([(x, 27), (x + 7, 27), (x + 3.5, 32)]), 'cloth_green', 2 + (i % 2)) for i, x in enumerate(range(12, 108, 7))]; q = p.rrect(48, 2, 74, 16, 2); p.seam(q, 'wood', 0); p.flat(q, 'ui_paper', 3); p.flat(q & ~p.thin(q), 'wood', 3)
    h = p.ell(60, 9, 4.6, 4) & ~p.ell(60, 9, 2.6, 2.2) | p.poly([(63, 6), (70, 4), (70, 9), (64, 8)]) | p.line((53, 12), (58, 12)); p.flat(h, 'gold', 2); p.flat(h & (p.yy < 8), 'gold', 3)
    p.flat(p.rect(107, 25, 108, 32) | p.rect(104, 25, 108, 26), 'iron', 2); p.flat(p.rect(104, 32, 111, 41), 'iron', 1); p.flat(p.rect(105, 33, 110, 40), 'light_warm', 2)
    for x in (32, 90): W = p.ell(x, f - 10, 11); p.cast(W, 2, 2); p.seam(W, 'iron', 0); p.flat(W, 'iron', 3); p.flat(W & (p.xx + p.yy > x + f - 6), 'iron', 2); q = p.ell(x, f - 10, 8.8); p.flat(q, 'wood', 3); q = p.ell(x, f - 10, 7); p.flat(q, 'bark_dark', 1); [p.flat(p.line((x, f - 10), (int(x + 8 * math.cos(t)), int(f - 10 + 8 * math.sin(t)))) & p.ell(x, f - 10, 8), 'wood', 4 if math.sin(t) < .3 else 2) for t in np.arange(.2, 6.2, .785)]; p.flat(p.ell(x, f - 10, 2.4), 'iron', 4)
    m = p.stroke([(14, f - 13), (2, f - 4)], 1.6, 1.4, False); p.lay(m, 'wood', .7, lo=2, hi=4)
    for x, y, t in ((44, f - 4, 1), (58, f - 5, 0), (52, f - 2, -1), (66, f - 2, 1), (74, f - 4, 0)): letter(p, x, y, tilt=t)
    p.shadow(62, f + 1, 50, 3)


@pad('wb_mailsack', 38, 36, foot=[1, 1])
def _(p):
    """A sack of them, that would not shut."""
    f = p.h - 4; m = p.blob([(5, f + 2), (4, f - 12), (10, f - 20), (26, f - 20), (33, f - 11), (32, f + 2)], 2) & (p.yy < f + 1); [letter(p, x, y, 8, 6, t) for x, y, t in ((9, f - 26, 1), (18, f - 27, -1), (13, f - 23, 0), (21, f - 23, 1))]; p.seam(m, 'cloth_brown', 0); p.lay(m, 'cloth_brown', p.ballf(13, f - 14, 20, 18), lo=2, hi=4); p.flat(p.curve((9, f - 18), (18, f - 16), (28, f - 18)), 'cloth_brown', 1); h = p.ell(18, f - 8, 4, 3.4) & ~p.ell(18, f - 8, 2.2, 1.8) | p.poly([(20, f - 11), (26, f - 12), (26, f - 8), (21, f - 9)]); p.flat(h, 'cloth_red', 2); letter(p, 27, f - 4, 8, 5, 1); p.shadow(18, f + 1, 15, 2)


@pad('wb_letters', 80, 40, solid=False)
def _(p):
    """What the wind has got at."""
    for x, y, t, w in ((8, 22, 1, 8), (20, 14, -1, 8), (24, 27, 0, 8), (34, 20, 1, 7), (33, 8, 0, 7), (43, 28, -1, 8), (46, 15, 1, 8), (56, 22, 0, 8), (60, 9, -1, 7), (68, 28, 1, 7), (15, 33, 0, 8), (50, 33, 1, 8)): letter(p, x, y, w, 5, t, (x + y) % 3 > 0)
