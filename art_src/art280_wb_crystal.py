"""1.18.0: the Glimmer Highlands' small places (art280_wilds_b.py, art280_wb_kit.py): a crystal ball a good deal too big, a telescope pointed the wrong way, a prism that spills a
rainbow, a tree kept whole in a crystal, a queen somebody is still carving, a stone with a window in it, a hotel for fireflies, a ballroom, a room in a geode, and not candy."""
from art280_wb_kit import *
from art280_wb_barrens import leaves

CB, CV, CP = 'crystal_blue', 'crystal_violet', 'crystal_pink'
def rock(p, pts, ramp='slate', lo=1, hi=4, seed=1):
    """A bed of broken rock along the foot of something."""
    for i, (x, y, a, b) in enumerate(pts): m = p.ell(x, y, a, b) & (p.yy < p.h - 3); p.seam(m, ramp, 0); p.ball(m, ramp, x - a * .3, y - b * .5, a * 1.3, b * 1.3, lo=lo, hi=hi)
def facet(p, m, ramp, cuts, lo=1):
    """A block of crystal cut by slanting lines into flat faces: cuts is a list of (x at the top, x at the foot, step)."""
    ys = np.nonzero(m.any(1))[0]; y0, y1 = ys[0], ys[-1]; t = (p.yy - y0) / max(1, y1 - y0); st = np.full(m.shape, cuts[0][2])
    for a, b, s in cuts[1:]: st = np.where(p.xx > a + (b - a) * t, s, st)
    for s in np.unique(st[m]): p.flat(m & (st == s), ramp, int(s))
    for a, b, s in cuts[1:]: q = p.line((int(a), int(y0)), (int(b), int(y1))) & p.thin(m); p.flat(q, ramp, min(len(RAMPS[ramp]) - 1, int(s) + 1))


# ------------------------------------------------------------------ the big crystal ball
BALL = (60, 52, 45)                                                    # where it is, and how big: she had asked for a small one
def swirl(p, n):
    """What goes on in it: mist going round, a few sparks. n: 0 to 1, once round."""
    cx, cy, r = BALL; x, y = (p.xx - cx) / r, (p.yy - cy) / r; q = np.hypot(x, y); th = np.arctan2(y, x); a = th + 2.6 * (1 - q) - n * 2 * math.pi; m = p.ell(cx, cy, r - 3, r - 3)
    v = .5 + .30 * np.sin(2 * a + 5 * q) + .16 * np.sin(3 * a - 7 * q + 1.3) + .10 * np.sin(a - 11 * q); v = v * (1 - .35 * np.clip(q, 0, 1) ** 2) + .10 * np.clip(-x - y, 0, 1)
    for lo_, hi_, ramp, s in ((-9, .24, CV, 0), (.24, .40, CV, 1), (.40, .54, 'magic_violet', 1), (.54, .68, 'magic_violet', 2), (.68, .82, 'magic_blue', 3), (.82, 9, 'magic_blue', 4)): p.flat(m & (v >= lo_) & (v < hi_), ramp, s, line=False)
    for k, (d, w) in enumerate(((.35, 0), (.62, 1.7), (.5, 3.1), (.75, 4.4), (.24, 5.2))): z = w + n * 2 * math.pi; i, j = int(cx + r * d * math.cos(z)), int(cy + r * d * math.sin(z)); p.px(i, j, 'foam', 2); [p.px(i + s_, j, 'magic_gold', 3) for s_ in (-1, 1)] if k % 2 else None


def glass(p):
    """The light on the outside of it."""
    cx, cy, r = BALL; q = p.stroke([(cx - 33, cy + 8), (cx - 33, cy - 14), (cx - 14, cy - 33)], 2.6, 1.2); p.flat(q, 'foam', 2, line=False); p.flat(p.ell(cx - 6, cy - 37, 2.6, 1.6), 'foam', 2, line=False); z = p.stroke([(cx + 14, cy + 36), (cx + 30, cy + 26), (cx + 37, cy + 10)], 1.7, .8); p.flat(z, CB, 4, line=False)


@pad('wb_bigball', 120, 122, foot=[5, 2], lights=[['magic', 60, 50, 1.8], ['crystal', 44, 38, 1.1]])
def _(p):
    """A crystal ball you could keep a horse in, on a cushion that was made for a crystal ball."""
    f = p.h - 4; cx, cy, r = BALL
    q = p.rrect(10, f - 14, 110, f + 1, 7) | (p.ell(60, f - 13, 47, 8) & (p.yy < f - 6)); p.seam(q, 'cloth_red', 0); p.lay(q, 'cloth_red', 1.02 - (p.yy - f + 20) / 30 - (p.xx - 10) * .0022, lo=1, hi=4); p.flat(p.line((11, f - 6), (60, f - 4), (109, f - 6)) & q, 'gold', 4); p.flat(p.line((11, f - 5), (60, f - 3), (109, f - 5)) & q, 'gold', 2)      # the cushion
    for x in (30, 60, 90): p.flat(p.line((x, f - 13), (x - (60 - x) // 12, f - 7)) & q, 'cloth_red', 1)
    for x, sg in ((8, -1), (112, 1)): e = p.ell(x, f - 4, 3, 3); p.seam(e, 'gold', 0); p.flat(e, 'gold', 4); [p.flat(p.line((x + d, f - 2), (x + d + sg, f)), 'gold', 3 + (d == 0)) for d in (-2, 0, 2)]      # and its tassels
    b = p.ell(cx, cy, r, r); p.seam(b, CV, 0); p.flat(b, CV, 1); e = b & ~p.ell(cx - 1.4, cy - 1.4, r - 1.6, r - 1.6); p.flat(e, CV, 2)
    g = (p.ell(60, f - 14, 31, 8) & (p.yy > f - 15)) | (p.ell(60, f - 16, 31, 6) & ~p.ell(60, f - 19, 30, 6) & (p.yy > f - 17)); p.seam(g, 'gold', 0); p.cyl(g, 'gold', 28, 92, lo=1, hi=5); [p.ball(p.ell(x, f - 9, 2.4, 2.4), CP, x - 1, f - 10, 3, 3, lo=1) for x in (38, 52, 68, 82)]      # the ring it sits in
    for x, sg in ((29, 1), (91, -1)): c = p.stroke([(x, f - 27), (x + sg * 1, f - 20), (x + sg * 6, f - 12)], 1.7, 3.); p.seam(c, 'gold', 0); p.lay(c, 'gold', p.tubef(c), lo=1, hi=5)
    p.shadow(60, f + 1, 50, 2.6)
@part('wb_bigball', 15, 7, 90, 90, 11, [[k, .17] for k in range(8)] * 3 + [[8, .3], [9, 2.4], [8, .3]], line=False)
def _(p, k):                                                           # round and round; and then, for a moment, soup
    swirl(p, (k if k < 8 else 0) / 8)
    if k >= 8:
        cx, cy, r = BALL; m = p.ell(cx, cy, 31, 29); p.flat(m, 'magic_violet', 1 if k == 8 else 2, line=False); p.flat(p.ell(cx, cy, 27, 25), 'magic_blue', 2 if k == 8 else 4, line=False)
        if k >= 9:
            b = p.ell(cx, cy + 2, 19, 15) & (p.yy > cy + 2); p.seam(b, 'cloth_white', 0); p.cyl(b, 'cloth_white', cx - 19, cx + 19, lo=2, hi=4); p.flat(p.rect(cx - 8, cy + 15, cx + 8, cy + 18), 'cloth_white', 2); e = p.ell(cx, cy + 2, 19, 5); p.flat(e, 'cloth_white', 4); p.flat(p.ell(cx, cy + 2, 16, 3.6), 'cloth_orange', 2); [p.flat(p.ell(x, y, 2, 1), c, 3) for x, y, c in ((cx - 7, cy + 2, 'leaf'), (cx + 3, cy + 1, 'cloth_yellow'), (cx + 9, cy + 3, 'leaf'), (cx - 1, cy + 4, 'cloth_yellow'))]
            s = p.stroke([(cx + 8, cy + 1), (cx + 21, cy - 15)], 1.3, 1.6, False); p.seam(s, 'iron', 0); p.flat(s, 'iron', 5); [p.flat(p.curve((x, cy - 4), (x + 3, cy - 9), (x - 1, cy - 14), (x + 2, cy - 19)), 'foam', 2, line=False) for x in (cx - 9, cx - 1)]
    glass(p)


@pad('wb_fortunesign', 46, 42, foot=[2, 1])
def _(p):
    """Her sign, and under it the price."""
    f = p.h - 4; [p.cyl(p.rect(x, 10, x + 4, f + 1), 'wood', x, x + 4, lo=1, hi=4) for x in (8, 33)]; b = p.rrect(2, 6, 43, f - 10, 2); p.seam(b, 'wood', 0); p.lay(b, 'cloth_purple', .85 - (p.xx - 2) * .008, lo=1, hi=3); p.flat(b & ~p.thin(b), 'gold', 3); p.write(7, 10, 'FORTUNES', 'magic_gold', 3)
    e = p.ell(15, 22, 4, 3); p.flat(e, 'foam', 2); p.flat(p.ell(15, 22, 1.8, 2), CB, 2); p.px(15, 22, 'ink', 0); o = p.ell(30, 22, 4, 4) & ~p.ell(32, 21, 3.4, 3.4); p.flat(o, 'magic_gold', 2); p.px(23, 21, 'magic_gold', 4); p.px(22, 22, 'magic_gold', 3); p.px(24, 22, 'magic_gold', 3); p.px(23, 23, 'magic_gold', 3); p.shadow(22, f + 1, 17, 1.8)


# ------------------------------------------------------------------ the wrong-way telescope
@pad('wb_scope', 100, 98, foot=[3, 1])
def _(p):
    """A very good telescope, pointed at the ground. There is a ladder up to the end you look through."""
    f = p.h - 4; A, B_ = (24, 14), (76, f - 20); L_ = math.hypot(B_[0] - A[0], B_[1] - A[1]); ux, uy = (B_[0] - A[0]) / L_, (B_[1] - A[1]) / L_; nx, ny = uy, -ux; at = lambda t, o: (A[0] + ux * t + nx * o, A[1] + uy * t + ny * o)
    for q in ([(48, 44), (30, f)], [(50, 44), (64, f)], [(49, 44), (47, f - 6)]): m = p.stroke(q, 2.2, 1.8, False); p.seam(m, 'wood', 0); p.lay(m, 'wood', p.tubef(m) - (.2 if q[1][0] == 47 else 0), lo=1, hi=4); p.ball(p.ell(q[1][0], q[1][1] - 1, 3, 2) & (p.yy < f + 1), 'brass', q[1][0] - 1, q[1][1] - 2, 4, 3, lo=2)
    o = (p.xx - A[0]) * nx + (p.yy - A[1]) * ny
    for a, b, r0, r1, r_ in ((-4, 6, 3.4, 3.4, 'iron'), (6, 30, 4.6, 4.6, 'brass'), (30, 58, 6.6, 6.6, 'cloth_navy'), (58, L_ + 2, 8.8, 10, 'brass')): m = p.poly([at(a, r0), at(b, r1), at(b, -r1), at(a, -r0)]); p.seam(m, r_, 0); p.lay(m, r_, .5 + o / (r1 * 2.6), lo=1, hi=5 if r_ in ('iron', 'brass') else 4)
    for t, r_ in ((29, 7.8), (57, 9.8), (L_ + 1, 11.4), (44, 7.4)): m = p.poly([at(t - 1.8, r_), at(t + 1.8, r_), at(t + 1.8, -r_), at(t - 1.8, -r_)]); p.seam(m, 'brass', 0); p.lay(m, 'brass', .56 + o / (r_ * 2.2), lo=1, hi=5)
    for t, q in ((36, 'gold'), (41, 'gold'), (50, 'gold')): x, y = at(t, 1); p.px(x, y, q, 5); p.px(x + 1, y, q, 4); p.px(x, y + 1, q, 4)                    # stars painted on the tube
    x, y = at(L_ + 3.4, 0); g = p.ell(x, y, 3, 10.4, math.atan2(uy, ux)); p.seam(g, 'brass', 0); p.flat(g, CB, 2); p.flat(g & (p.xx < x - 1), CB, 4); x, y = at(43, 7); m = p.ell(49, 45, 4.4); p.seam(m, 'iron', 0); p.ball(m, 'iron', 47, 43, 5.4, 5.4, lo=1, hi=5)
    for x in (8, 19): m = p.stroke([(x + 2, 30), (x - 2, f)], 1.3, 1.3, False); p.lay(m, 'wood_light', .7 if x < 10 else .4, lo=1, hi=3)                    # the ladder
    [p.flat(p.rect(9 - (y - 32) // 18, y, 22 - (y - 32) // 18, y + 2), 'wood_light', 3) for y in range(34, f - 4, 9)]; p.shadow(47, f + 1, 24, 2.6)


@pad('wb_beetle', 44, 28, solid=False, lights=[['crystal', 24, 14, .6]])
def _(p):
    """What he is looking at: a beetle, rolling a ball of light, with flags put out so nobody steps on her."""
    f = p.h - 4
    for x, y, c in ((5, f - 3, 'cloth_red'), (39, f - 4, 'cloth_yellow'), (10, 7, 'cloth_blue'), (33, 6, 'cloth_red')): p.flat(p.rect(x, y - 5, x + 1, y + 4), 'wood_light', 2); p.flat(p.poly([(x + 1, y - 5), (x + 6, y - 3), (x + 1, y - 1)]), c, 3)
@part('wb_beetle', 8, 8, 30, 20, 7, [[0, 1.6], [1, .28], [2, .28], [3, .28], [4, .34], [5, .4], [6, 1.1], [5, .07], [4, .07], [3, .07], [2, .07], [1, .07]])
def _(p, k):                                                           # she pushes it along; near the end it gets away from her and rolls back
    f = p.h - 4; d = k - 3; x = 26 + d; m = p.ell(x, f - 5, 6, 5.6); p.flat(m, 'magic_teal', 2); p.flat(p.ell(x - 1, f - 6, 4, 3.8), 'magic_teal', 3); an = -2.3 + k * .5; p.flat(p.ell(x + 2.9 * math.cos(an), f - 5 + 2.8 * math.sin(an), 1.8, 1.6), 'foam', 2)
    b = p.ell(17 + d, f - 3, 4.4, 3.2); p.seam(b, 'cloth_green', 0); p.lay(b, 'cloth_green', p.ballf(15 + d, f - 5, 6, 5), lo=1, hi=4); p.flat(p.line((13 + d, f - 3), (20 + d, f - 5)) & b, 'cloth_green', 0); p.flat(p.ell(20.5 + d, f - 3, 1.8, 1.8), 'ink', 2); [p.flat(p.line((q + d, f - 1), (q + d - (1 if (k + i) % 2 else 0), f + 1)), 'ink', 1) for i, q in enumerate((15, 18, 20))]; p.px(22 + d, f - 6 + k % 2, 'ink', 1); p.shadow(21 + d, f + 1, 11, 1.8)


# ------------------------------------------------------------------ the spilled rainbow
@pad('wb_prism', 56, 76, foot=[1, 1], lights=[['crystal', 28, 28, .9]])
def _(p):
    """A wedge of clear crystal wired onto a rock, by accident or very much on purpose."""
    f = p.h - 4; T = [(28, 8), (46, 42), (10, 42)]; m = p.poly(T); ray = p.poly([(0, 14), (0, 17), (22, 27), (22, 25)]); p.flat(ray & ~m, 'foam', 1, line=False)
    p.flat(m, 'ice', 3); p.flat(p.poly([(28, 8), (28, 34), (10, 42)]), 'ice', 4); p.flat(p.poly([(28, 34), (46, 42), (10, 42)]), 'ice', 2); p.flat(p.poly([(28, 8), (46, 42), (28, 34)]), CB, 3)
    for k, c in enumerate(('petal_red', 'cloth_orange', 'petal_yellow', 'leaf', 'petal_blue', 'petal_violet')): p.flat(p.poly([(26, 26 + k * .6), (40, 29 + k * 1.9), (41, 31 + k * 1.9), (26, 27 + k * .6)]) & m, c, 3)
    p.flat(p.line((28, 9), (28, 34)) | p.line((28, 34), (11, 41)) | p.line((28, 34), (45, 41)), 'foam', 2); p.flat(p.line((20, 28), (16, 36)), 'foam', 2)
    rock(p, [(14, f - 6, 9, 8), (42, f - 6, 9, 8), (28, f - 13, 13, 12), (20, f - 2, 8, 5), (36, f - 2, 8, 5)]); q = p.poly([(12, 40), (44, 40), (40, 46), (16, 46)]); p.seam(q, 'copper', 0); p.lay(q, 'copper', p.cylf(12, 44), lo=1, hi=4)
    for a, b, d, e in ((16, 44, 22, 62), (40, 44, 34, 63), (28, 45, 28, 60)): p.flat(p.line((a, b), (d, e)), 'copper', 3)
    p.shadow(28, f + 1, 22, 2.4)


@pad('wb_rainbow', 200, 96, lies=True)
def _(p):
    """What comes out of the other side, all over the ground. Whatever grows in a color has come up that color."""
    C_ = ('petal_red', 'cloth_orange', 'petal_yellow', 'leaf', 'petal_blue', 'petal_violet'); r = p.rng; O = (4, 6); n = 6
    for k in range(n):
        a0, a1 = [(196, 20 + (k + d) * 12) for d in (0, 1)]; b0, b1 = [(O[0], O[1] + (k + d) * .9) for d in (0, 1)]; m = p.poly([b0, a0, a1, b1]) & (p.xx < 190 - ((p.yy - 54) / 13) ** 2) & (p.xx > 14); p.glaze(m, C_[k], 3 if C_[k] != 'leaf' else 4, .50)
        for j in range(13):                                           # small flowers, in the color that falls on them
            t = .22 + .46 * (j + r.random()) / 13; x = O[0] + (192) * t; y0, y1 = b0[1] + (a0[1] - b0[1]) * t, b1[1] + (a1[1] - b1[1]) * t
            if y1 - y0 < 5: continue
            y = y0 + 2 + (y1 - y0 - 4) * r.random(); q = (int(x), int(y)); p.px(q[0], q[1] + 2, 'leaf_dark', 3); p.px(q[0], q[1] + 1, 'leaf_dark', 3)
            for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)): p.px(q[0] + a, q[1] + b, C_[k] if C_[k] != 'leaf' else 'magic_green', 3 if a + b < 1 else 2)
            p.px(q[0], q[1], 'petal_yellow' if k != 2 else 'cloth_orange', 4 if k != 2 else 2)
    p.noline[:] = True


# ------------------------------------------------------------------ the kept summer
@pad('wb_keptsummer', 112, 134, foot=[5, 2], lights=[['crystal', 56, 60, 1.5]])
def _(p):
    """An oak in full leaf, whole, in a crystal as clear as water. There is a swing on it. It has been June in there for a very long time."""
    f = p.h - 4; c = 56; O = [(24, 34), (44, 8), (62, 4), (86, 26), (94, 60), (90, f - 6), (78, f), (30, f), (18, f - 10), (16, 66)]; m = p.poly(O); p.lay(m, 'ice', .72 - (p.yy - 10) * .002, lo=2, hi=3, cuts=[.6], clean=9)
    # the tree
    t = p.poly([(50, f - 10), (53, f - 34), (52, f - 58), (61, f - 58), (61, f - 34), (65, f - 10), (70, f - 6), (45, f - 6)]); p.cyl(t, 'bark', 49, 65, lo=1, hi=4); [p.flat(q, 'bark', 1) for q in (p.line((55, f - 12), (56, f - 30)), p.line((59, f - 20), (58, f - 44)))]
    for a, b, d in (((56, f - 50), (40, f - 62), 2.4), ((57, f - 52), (74, f - 64), 2.4)): q = p.stroke([a, b], d, 1.4, False); p.lay(q, 'bark', p.tubef(q), lo=1, hi=4)
    g = p.ell(c, f - 5, 30, 6) & m; p.lay(g, 'grass_meadow', p.ballf(46, f - 9, 36, 10), lo=2, hi=6)
    leaves(p, [(40, 62), (72, 60), (56, 66), (34, 52), (77, 50), (45, 54), (65, 54), (37, 43), (74, 41), (50, 45), (63, 43), (43, 34), (68, 32), (55, 32), (60, 25), (50, 26)], 9.6, 'leaf', 8); [(p.flat(p.ell(x, y, 1.8), 'petal_red', 2), p.px(x - 1, y - 1, 'petal_red', 4)) for x, y in ((36, 58), (50, 62), (70, 58), (80, 46), (44, 42), (62, 34), (30, 46), (56, 52))]
    for x in (38, 46): p.flat(p.rect(x, f - 58, x + 1, f - 22), 'straw', 3)
    p.flat(p.rect(35, f - 22, 50, f - 19), 'wood_light', 3); p.flat(p.rect(35, f - 20, 50, f - 19), 'wood_light', 1); b = p.ell(74, f - 68, 3, 2.4); p.flat(b, 'cloth_blue', 3); p.px(77, f - 69, 'gold', 3); p.px(75, f - 69, 'ink', 0); [p.px(x, y, q, 3) for x, y, q in ((34, f - 9, 'petal_yellow'), (74, f - 9, 'petal_white'), (68, f - 5, 'petal_red'), (42, f - 6, 'petal_white'))]
    p.clear(p.on & ~m)
    # the crystal over it: its edges, the light down its faces
    for a, b in (((44, 8), (38, 40)), ((38, 40), (34, f)), ((62, 4), (72, 34)), ((72, 34), (76, f)), ((38, 40), (72, 34)), ((24, 34), (38, 40)), ((86, 26), (72, 34))): p.flat(p.line(a, b) & m, 'ice', 4)
    L_ = p.poly([(24, 34), (38, 40), (34, f), (30, f), (18, f - 10), (16, 66)]) & m; ic = p.r == list(RAMPS).index('ice'); p.flat(L_ & ic, 'ice', 4); p.step(L_ & ~ic, 1); R_ = p.poly([(86, 26), (72, 34), (76, f), (90, f - 6), (94, 60)]) & m; p.flat(R_ & (p.r == list(RAMPS).index('ice')), 'ice', 1); p.step(R_ & (p.r != list(RAMPS).index('ice')), -1, lo=0)
    p.flat(p.poly([(43, 46), (45, 46), (42, f - 34), (40, f - 34)]) & m, 'foam', 0); p.flat(p.line((26, 42), (22, 74)) | p.line((27, 42), (23, 70)), 'foam', 2); p.flat(p.line((46, 12), (43, 24)), 'foam', 2)
    p.gem((12, f), (4, f - 26), 5, CB); p.gem((98, f), (108, f - 34), 6, CV); p.gem((90, f), (98, f - 18), 4, CP); p.gem((22, f), (18, f - 18), 4, CV); rock(p, [(10, f - 1, 8, 5), (30, f, 9, 4), (54, f + 1, 10, 4), (78, f, 9, 4), (100, f - 1, 9, 5)]); p.shadow(c, f + 1, 50, 3.4)


# ------------------------------------------------------------------ the unfinished queen
@pad('wb_queen', 92, 132, foot=[4, 1], lights=[['magic', 44, 50, 1.2]])
def _(p):
    """She began at the crown and worked down. From the belt on there is still only rock."""
    f = p.h - 4; c = 42; V = CV; raw = p.poly([(18, f), (14, f - 34), (22, f - 52), (32, f - 58), (56, f - 58), (68, f - 46), (70, f - 18), (64, f)]); facet(p, raw, V, [(0, 0, 3), (30, 24, 2), (48, 46, 1), (62, 60, 0)]); [p.flat(p.line(*q) & raw, V, s) for q, s in ((((22, f - 52), (30, f - 36), (24, f)), 4), (((30, f - 36), (50, f - 40), (47, f)), 3), (((50, f - 40), (66, f - 46)), 2))]
    # the robe, from the shoulders down into the rock
    b = p.poly([(28, f - 54), (24, f - 70), (30, f - 84), (54, f - 84), (60, f - 70), (57, f - 54), (50, f - 50), (40, f - 53), (33, f - 49)]); p.seam(b, V, 0); p.lay(b, V, p.ballf(34, f - 78, 28, 34), lo=1, hi=4); [p.flat(p.curve((x, f - 82), (x - 1 + (x - c) // 4, f - 68), (x + (x - c) // 3, f - 52)) & b, V, 1) for x in (36, 42, 49)]; k = p.poly([(28, f - 84), (56, f - 84), (62, f - 74), (52, f - 78), (42, f - 72), (32, f - 78), (22, f - 74)]); p.seam(k, V, 0); p.lay(k, V, p.ballf(34, f - 86, 24, 14), lo=2, hi=4); p.ball(p.ell(c, f - 74, 2.6), 'gold', c - 1, f - 75, 3, 3, lo=3)
    # her head
    p.cyl(p.rect(c - 4, f - 92, c + 4, f - 82), V, c - 5, c + 4, lo=1, hi=3); h = p.ell(c, f - 101, 10.4, 10.6) | p.poly([(c - 10, f - 101), (c + 10, f - 101), (c + 13, f - 86), (c + 8, f - 84), (c - 8, f - 84), (c - 13, f - 86)]); p.seam(h, V, 0); p.lay(h, V, p.ballf(c - 4, f - 106, 14, 20), lo=1, hi=3); fc = p.rrect(c - 7, f - 105, c + 8, f - 90, 4); p.lay(fc, V, .9 - (p.xx - c + 7) * .035, lo=3, hi=4); p.flat(p.rect(c - 4, f - 99, c - 2, f - 97) | p.rect(c + 3, f - 99, c + 5, f - 97), V, 0); p.flat(p.rect(c, f - 97, c + 1, f - 94), V, 2); p.flat(p.rect(c - 1, f - 93, c + 3, f - 92), V, 1); p.flat(p.line((c - 6, f - 101), (c - 2, f - 101)) | p.line((c + 2, f - 101), (c + 6, f - 101)), V, 2)
    cr = p.poly([(c - 11, f - 106), (c - 12, f - 118), (c - 7, f - 112), (c - 4, f - 121), (c, f - 113), (c + 4, f - 121), (c + 7, f - 112), (c + 12, f - 118), (c + 11, f - 106)]); p.seam(cr, V, 0); p.lay(cr, CP, .9 - (p.xx - c + 11) * .03, lo=2, hi=4); p.flat(p.rect(c - 11, f - 108, c + 11, f - 106) & cr, CP, 1); [p.px(c + d, f - 110, 'foam', 2) for d in (-8, 0, 8)]
    # the arm she has done, and the one she has not come to yet
    a = p.stroke([(27, f - 78), (20, f - 66), (28, f - 58)], 4.2, 3.2, False); p.seam(a, V, 0); p.lay(a, V, p.tubef(a), lo=1, hi=4); q = p.poly([(58, f - 80), (68, f - 74), (66, f - 58), (58, f - 60)]); p.seam(q, V, 0); facet(p, q, V, [(0, 0, 2), (62, 62, 1)])
    # the scaffold
    for x in (72, 86): m = p.rect(x, 30, x + 3, f + 1); p.seam(m, 'wood', 0); p.cyl(m, 'wood', x, x + 3, lo=1, hi=4)
    for y in (46, 82): m = p.rect(64, y, 90, y + 3); p.cast(m, 0, 2); p.seam(m, 'wood', 0); p.lay(m, 'wood', .9 - (p.yy - y) * .2, lo=2, hi=5)
    [p.flat(p.rect(75, y, 86, y + 1), 'wood', 2) for y in range(90, f, 7)]; p.flat(p.line((75, 50), (86, 80)), 'wood', 2); p.flat(p.rect(76, 38, 79, 46), 'cloth_red', 2); p.flat(p.rect(80, 41, 87, 43), 'wood_light', 3); p.flat(p.rect(86, 39, 90, 46), 'iron', 3); p.gem((8, f), (4, f - 16), 3.4, V); p.gem((14, f), (18, f - 11), 2.6, V)
    [p.flat(p.poly([(x, f + 1), (x + 3, f - 3), (x + 5, f + 1)]), V, s) for x, s in ((6, 3), (24, 4), (34, 2), (58, 3), (76, 3), (84, 4))]; p.shadow(46, f + 1, 40, 3)


# ------------------------------------------------------------------ the window stone
@pad('wb_windowstone', 92, 112, foot=[4, 1], lights=[['crystal', 45, 50, 1.6]])
def _(p):
    """A standing stone with one side polished. What you see in it is not what is behind you."""
    f = p.h - 4; R_ = 'slate'; m = p.blob([(12, f + 4), (10, 40), (18, 14), (38, 3), (60, 5), (76, 22), (80, 54), (78, f + 4)], 2) & (p.yy < f + 1); p.lay(m, R_, .66 - (p.xx - 45) * .008 - (p.yy - 50) * .002 + .10 * p.field(4, 5, 4), lo=1, hi=4, clean=9); p.flat(m & ~p.move(m, 1, 1), R_, 5)
    for q in (((14, 60), (18, 74), (15, 90)), ((74, 40), (70, 52), (75, 66)), ((28, 98), (34, 106)), ((60, 98), (66, 104))): p.flat(p.line(*q) & m, R_, 0)
    w = p.blob([(22, 86), (20, 44), (27, 22), (40, 13), (56, 15), (67, 30), (69, 58), (66, 88), (44, 92)], 2); p.flat(p.grow(w, 2) & ~w, R_, 0); p.flat((p.grow(w, 3) & ~p.grow(w, 2)) & (p.xx + p.yy < 100), R_, 5)
    p.lay(w, CB, .9 - (p.yy - 14) / 60, lo=2, hi=4, cuts=[.44, .72]); [p.flat(p.ell(x, y, a, b) & w, 'foam', 2) for x, y, a, b in ((36, 30, 7, 2.6), (41, 27, 5, 3), (59, 38, 6, 2), (56, 36, 3.4, 2.2))]; s = p.ell(55, 24, 4.4); p.flat(s, 'light_warm', 2); p.flat(p.ell(55, 24, 3), 'petal_yellow', 4)
    sea = w & (p.yy > 52) & (p.yy < 70); p.lay(sea, 'water_teal', .9 - (p.yy - 52) / 26, lo=3, hi=6); sd = w & (p.yy > 68); p.lay(sd, 'sand', .9 - (p.yy - 68) / 50, lo=4, hi=7)
    for k, (x, y) in enumerate(curve_pts([(32, 78), (34, 62), (39, 46)])): p.flat(p.rect(x - 1, y, x + 2, y + 1) & w, 'bark_pale', 3 if k % 4 else 1)
    for ex, ey, s_ in ((26, 48, 3), (30, 40, 4), (40, 37, 4), (50, 41, 3), (52, 50, 2), (28, 56, 2)): p.flat(p.stroke([(39, 46), ((39 + ex) // 2, ey - 1), (ex, ey + 4)], 1.5, .7) & w, 'leaf', s_)
    b = p.poly([(50, 77), (62, 77), (60, 81), (52, 81)]) & w; p.flat(b, 'cloth_red', 3); p.flat(p.rect(56, 68, 57, 77), 'wood', 2); p.flat(p.poly([(57, 68), (63, 76), (57, 76)]) & w, 'cloth_white', 4); [p.px(x, y, 'cloth_pink', 3) for x, y in ((40, 84), (30, 86), (46, 80))]
    p.flat(p.line((27, 30), (23, 48)) | p.line((29, 28), (25, 46)), 'foam', 2); p.flat(p.line((64, 66), (62, 82)), 'foam', 1)
    p.gem((14, f), (4, f - 28), 5, CV); p.gem((22, f), (18, f - 16), 3.6, CB); p.gem((72, f), (86, f - 34), 5.4, CB); p.gem((66, f), (72, f - 18), 3.8, CP); p.gem((60, 8), (68, 0), 2.6, CV); rock(p, [(14, f, 9, 4), (32, f + 1, 9, 4), (54, f + 1, 9, 4), (74, f, 9, 4)]); p.shadow(45, f + 1, 38, 3)
@part('wb_windowstone', 20, 53, 50, 20, 6, [[0, .5], [1, .34], [2, .34], [3, .6], [4, .34], [5, .34]], line=False)
def _(p, k):                                                           # the sea in it comes in and goes out, and the light runs along the waves
    w = p.blob([(22, 86), (20, 44), (27, 22), (40, 13), (56, 15), (67, 30), (69, 58), (66, 88), (44, 92)], 2) & (p.yy < 73) & (p.yy > 53); tide = (0, .7, 1.6, 2.2, 1.4, .5)[k]; palm = p.none()
    for x, y in curve_pts([(32, 78), (34, 62), (39, 46)]): palm |= p.rect(x - 1, y, x + 2, y + 1)
    sh = 68 + tide + 1.6 * np.sin(p.xx * .22); s = w & (p.yy < sh); p.lay(s, 'water_teal', .9 - (p.yy - 52) / 26, lo=3, hi=6, clean=0); [p.flat(p.rect(x + (k * m) % 7, y, x + (k * m) % 7 + l, y + 1) & s, 'foam', 1) for x, y, l, m in ((24, 56, 8, 1), (44, 58, 10, 2), (30, 62, 7, 1), (54, 64, 8, 2))]
    p.flat(s & ~p.move(s, 0, -1) & (p.yy > 60), 'foam', 2); wet = w & ~s & (p.yy < 71.6); p.flat(wet, 'sand', 4); m = palm | p.rect(55, 67, 64, 77); p.clear(m)


@pad('wb_suitcases', 32, 34, foot=[1, 1])
def _(p):
    """One packed for snow, one packed for the sea."""
    f = p.h - 4
    for x, y, w, h, r_, s_ in ((3, f - 11, 24, 12, 'leather', 'brass'), (6, f - 21, 19, 10, 'cloth_teal', 'cloth_yellow')): m = p.rrect(x, y, x + w, y + h, 1); p.seam(m, r_, 0); p.lay(m, r_, .85 - (p.xx - x) / w * .4, lo=2, hi=4); [p.flat(p.rect(a, y, a + 2, y + h), s_, 3) for a in (x + 4, x + w - 6)]; p.flat(p.rect(x, y + 4, x + w, y + 5), r_, 1)
    p.flat(p.rect(11, f - 24, 20, f - 22) & ~p.rect(13, f - 23, 18, f - 22), 'leather', 1); p.stick(__import__('art280_wb_steppe').hat('straw'), 4, f - 38); p.shadow(15, f + 1, 13, 2)


# ------------------------------------------------------------------ the firefly hotel
@pad('wb_fireflyhotel', 132, 112, foot=[6, 2], lights=[['candle', 38, 74, 1.1], ['candle', 58, 50, 1.3], ['candle', 80, 74, 1.1], ['magic', 114, 62, .7]])
def _(p):
    """A grand hotel no taller than two people, for guests who bring their own light: five windows across, a striped awning, a red carpet the width of a hand."""
    f = p.h - 4; c = 59; x0, x1 = 16, 102; y1 = f - 5; y0 = f - 62
    q = p.rrect(8, y1 - 1, 110, f + 1, 1); p.lay(q, 'slate', .85 - (p.yy - y1) / 9 - (p.xx - 8) * .0016, lo=1, hi=5); p.flat(p.rect(8, y1 + 1, 110, y1 + 3) & q, 'slate', 1)                            # the step it stands on
    w = p.rect(x0, y0, x1, y1); p.seam(w, 'ui_walnut', 0); p.flat(w, 'cloth_white', 3); p.flat(p.rect(x0, y0, x0 + 3, y1), 'cloth_white', 4); p.flat(p.rect(x1 - 5, y0, x1, y1), 'cloth_white', 2)
    for y in (y0 + 19, y0 + 38): p.flat(p.rect(x0 - 1, y - 1, x1 + 1, y + 2), 'gold', 3); p.flat(p.rect(x0 - 1, y - 1, x1 + 1, y + 1), 'gold', 4); p.flat(p.rect(x0, y + 1, x1, y + 3), 'cloth_white', 2)      # a ledge between the floors
    def window(x, y, lit, who=0, drape='cloth_red'):
        z = p.rect(x - 1, y + 2, x + 11, y + 15) | (p.ell(x + 5, y + 5, 5.4, 5) & (p.yy < y + 4)); g = p.rect(x, y + 3, x + 10, y + 14) | (p.ell(x + 5, y + 5, 4.4, 4) & (p.yy < y + 4)); p.flat(z, 'copper', 1); p.flat(p.rect(x - 2, y + 13, x + 12, y + 15), 'copper', 3)
        if not lit: p.flat(g, 'cloth_navy', 1); p.flat(g & (p.xx + p.yy < x + y + 11) & (p.xx + p.yy > x + y + 7), 'cloth_navy', 3); p.flat(p.line((x + 5, y + 2), (x + 5, y + 13)), 'copper', 1); return
        p.flat(g, 'light_warm', 1); p.flat(g & p.ell(x + 5, y + 8, 3.6, 4.6), 'light_warm', 2); p.flat(g & (p.xx < x + 2), drape, 3); p.flat(g & (p.xx > x + 8), drape, 2); p.flat(g & (p.yy < y + 3), drape, 2)
        if who: p.art(x + 3, y + 6, ('k...k', '.k.k.', '.kkk.', '..k..', '.kkk.', '.ggg.', '..g..') if who == 1 else ('k.k..', '.kk..', '.kkk.', '..kkk', '...gg', '...gg'), {'k': ('ink', 1), 'g': ('magic_gold', 4)})                                          # a guest, looking out
        else: p.flat(p.line((x + 5, y + 3), (x + 5, y + 12)) & g, 'copper', 2)
    for r_, y in enumerate((y0 + 2, y0 + 21)):
        for k, x in enumerate((20, 37, 54, 71, 88)): window(x, y, (r_, k) not in ((0, 3), (1, 0)), {(0, 1): 1, (1, 3): 2, (1, 2): 1}.get((r_, k), 0), ('cloth_red', 'cloth_teal')[r_])
    for x in (54,): m = p.rect(x - 4, y0 + 33, x + 14, y0 + 35); p.seam(m, 'cloth_white', 2); p.flat(m, 'gold', 4); [p.flat(p.rect(a, y0 + 34, a + 1.5, y0 + 38), 'gold', 3) for a in range(x - 4, x + 14, 3)]                                    # the best room has a balcony
    for x in (20, 88): window(x, y0 + 39, True, 0, 'cloth_red')
    d = p.rect(c - 8, y1 - 14, c + 9, y1); p.flat(p.grow(d) & w, 'gold', 2); p.flat(d, 'cloth_teal', 2); p.flat(p.rect(c, y1 - 14, c + 1.5, y1), 'cloth_teal', 0); [p.flat(p.rect(a, y1 - 12, a + 5, y1 - 4), 'light_warm', 2) for a in (c - 6, c + 3)]; [p.px(a, y1 - 6, 'gold', 5) for a in (c - 1, c + 2)]
    aw = p.poly([(c - 11, y1 - 21), (c + 12, y1 - 21), (c + 17, y1 - 14), (c - 16, y1 - 14)]); p.cast(aw, 1, 3, -1); p.seam(aw, 'cloth_white', 0); [p.flat(aw & (np.floor((p.xx - c + 16) / 4).astype(int) % 2 == t_), ('cloth_white', 'cloth_red')[t_], 3) for t_ in (0, 1)]; p.flat(p.rect(c - 16, y1 - 15, c + 17, y1 - 13), 'cloth_red', 1)
    for x in range(int(c) - 14, int(c) + 16, 4): p.px(x, y1 - 13, 'cloth_red', 2); p.px(x + 1, y1 - 13, 'cloth_red', 2)
    for x in (c - 23, c + 18): p.flat(p.rect(x, y1 - 4, x + 6, y1 + 1), 'copper', 3); p.flat(p.rect(x + 3, y1 - 4, x + 6, y1 + 1), 'copper', 2); g = p.ell(x + 3, y1 - 8, 4, 4.4); p.seam(g, 'leaf', 0); p.ball(g, 'leaf', x + 2, y1 - 10, 5, 5, lo=2, hi=6)              # a round bush in a pot, either side
    k = p.poly([(c - 5, y1 - 1), (c + 6, y1 - 1), (c + 9, f + 1), (c - 8, f + 1)]); p.flat(k, 'cloth_red', 3); p.flat(k & ((p.xx < c - 5 - (p.yy - y1) * .5) | (p.xx > c + 5 + (p.yy - y1) * .5)), 'gold', 4); p.flat(k & (p.yy > y1 + 1) & (p.yy < y1 + 3), 'cloth_red', 1)
    # the roof: steep, of blue slate, with three round windows in it and a crest of small balls
    rf = p.poly([(x0 - 5, y0 + 1), (x0 + 3, y0 - 20), (x1 - 3, y0 - 20), (x1 + 5, y0 + 1)]); p.seam(rf, CV, 0); u = (p.xx - x0) / (x1 - x0); p.lay(rf, 'cloth_navy', .92 - u * .42 - np.clip((p.yy - y0 + 20) / 90, 0, .2), lo=1, hi=4)
    for i, y in enumerate(range(int(y0) - 17, int(y0), 4)): p.flat(rf & (np.floor(p.yy) == y), 'cloth_navy', 1); [p.px(x, y + s_, 'cloth_navy', 1) for x in range(int(x0) - 6 + (i % 2) * 4, int(x1) + 6, 8) for s_ in (1, 2, 3) if 0 <= y + s_ < p.h and rf[int(y + s_), int(x)]]
    p.flat(p.rect(x0 - 6, y0 - 1, x1 + 6, y0 + 2), 'gold', 3); p.flat(p.rect(x0 - 6, y0 - 1, x1 + 6, y0 + 1), 'gold', 4); p.flat(p.rect(x0 + 2, y0 - 22, x1 - 2, y0 - 19), 'gold', 3)
    for x in range(int(x0) + 5, int(x1) - 3, 8): p.flat(p.ell(x + .5, y0 - 24, 1.6, 1.6), 'gold', 4)
    for x, on_ in ((34, True), (59, True), (84, False)):
        z = p.ell(x, y0 - 9, 6.4, 6.4) | p.rect(x - 7, y0 - 9, x + 7, y0 - 2); p.seam(z, 'cloth_navy', 0); p.flat(z, 'cloth_white', 3); p.flat(z & (p.xx > x + 3), 'cloth_white', 2); g = p.ell(x, y0 - 9, 3.8, 3.8); p.flat(p.grow(g), 'copper', 1); p.flat(g, 'light_warm' if on_ else 'cloth_navy', 2 if on_ else 2); p.flat(p.line((x, int(y0) - 12), (x, int(y0) - 6)) & g, 'copper', 2 if on_ else 1)
        cap = (p.ell(x, y0 - 10, 8, 7.4) & ~p.ell(x, y0 - 9, 6.4, 6.4) & (p.yy < y0 - 9)); p.flat(cap, 'cloth_navy', 3)
    p.flat(p.rect(58, y0 - 38, 60, y0 - 20), 'gold', 3); fl = p.poly([(60, y0 - 38), (73, y0 - 36), (69, y0 - 33), (73, y0 - 29), (60, y0 - 28)]); p.seam(fl, 'cloth_red', 0); p.flat(fl, 'cloth_red', 3); p.flat(fl & (p.xx > 67), 'cloth_red', 2); o = p.ell(64.5, y0 - 33, 2.6) & ~p.ell(65.8, y0 - 33.6, 2.2); p.flat(o, 'magic_gold', 3)
    # its name, down the side
    z = p.rrect(105, y0 - 8, 118, y0 + 38, 2); [p.flat(p.rect(100, a, 107, a + 2), 'gold', 2) for a in (y0 - 2, y0 + 30)]; p.cast(z, 2, 1, -1); p.seam(z, 'cloth_navy', 0); p.flat(z, 'gold', 4); n = p.thin(z); p.flat(n, 'cloth_navy', 1); [p.write(110 if ch != 'X' else 110, y0 - 4 + i * 8, ch, 'magic_gold', 3) for i, ch in enumerate('HOTEL')]
    for x, y in ((6, 40), (12, 22), (24, 12), (46, 6), (88, 8), (103, 20), (126, 40), (122, 84), (4, 74), (128, 66)): p.flat(p.ell(x + .5, y + .5, 1.6, 1.6), 'magic_gold', 2, line=False); p.px(x, y, 'magic_gold', 4)
    p.shadow(59, f + 1, 54, 2.4)


@pad('wb_frontdesk', 50, 48, foot=[2, 1], lights=[['candle', 12, 20, .8]])
def _(p):
    """The front desk: a bell, a book to sign, a board of keys no longer than an eyelash."""
    f = p.h - 4; k = p.rect(24, 4, 46, 22); p.flat(p.rect(26, 20, 28, f - 14) | p.rect(42, 20, 44, f - 14), 'wood', 2); p.seam(k, 'wood', 0); p.flat(k, 'wood_dark', 2); p.flat(k & ~p.thin(k), 'wood', 4); [(p.px(x, y, 'gold', 4), p.px(x, y + 1, 'gold', 4), p.px(x + 1, y + 2, 'gold', 3), p.px(x, y + 3, 'gold', 3)) for i, (x, y) in enumerate((x, y) for y in (7, 14) for x in (28, 33, 38, 42)) if i != 5]
    b = p.rect(4, f - 15, 46, f + 1); p.lay(b, 'wood', .8 - (p.xx - 4) * .008, lo=1, hi=4); [p.flat(p.rect(x, f - 11, x + 10, f - 2), 'wood', 2) for x in (7, 20, 33)]; [p.flat(p.rect(x + 1, f - 10, x + 10, f - 2), 'wood', 3) for x in (7, 20, 33)]; t = p.rect(2, f - 18, 48, f - 14); p.seam(t, 'wood', 0); p.lay(t, 'wood', .95 - (p.yy - f + 18) / 6, lo=2, hi=5)
    p.flat(p.poly([(17, f - 20), (24, f - 21), (31, f - 20), (31, f - 17), (24, f - 18), (17, f - 17)]), 'ui_paper', 4); p.flat(p.rect(24, f - 21, 25, f - 17), 'ui_paper', 1); p.flat(p.rect(19, f - 19, 23, f - 18), 'ui_paper', 1); e = p.ell(39, f - 18, 4, 4) & (p.yy < f - 17); p.seam(e, 'brass', 0); p.ball(e, 'brass', 38, f - 21, 5, 5, lo=2, hi=5); p.flat(p.rect(39, f - 24, 40, f - 22), 'brass', 4)
    j = p.rrect(7, f - 27, 14, f - 18, 1); p.seam(j, 'gold', 0); p.flat(j, 'light_warm', 1); p.flat(p.ell(10.5, f - 22, 2, 2.4), 'light_warm', 2); p.flat(p.rect(7, f - 28, 14, f - 26), 'copper', 3); p.shadow(25, f + 1, 21, 2)


# ------------------------------------------------------------------ the ballroom
@pad('wb_dancefloor', 176, 112, lies=True)
def _(p):
    """A floor nobody laid: the rock itself, ground flat and polished by a great many shoes."""
    c, d = 88, 56; m = p.ell(c, d, 85, 53); th = np.arctan2((p.yy - d) / .62, p.xx - c); r_ = np.hypot(p.xx - c, (p.yy - d) / .62); p.flat(m, 'obsidian', 1, line=False); p.flat(p.ell(c, d, 83, 51), 'ground_crystal', 3, line=False)
    a = np.mod(th / (2 * math.pi) * 24, 1); k = np.floor(np.mod(th / (2 * math.pi), 1) * 24).astype(int); ring = p.ell(c, d, 83, 51) & ~p.ell(c, d, 68, 42); p.flat(ring & (k % 2 == 0), CV, 1, line=False); p.flat(ring & (k % 2 == 1), 'ground_crystal', 5, line=False)
    p.flat((p.ell(c, d, 69, 42.6) & ~p.ell(c, d, 66.6, 41)), CB, 3, line=False); p.flat((p.ell(c, d, 83, 51) & ~p.ell(c, d, 81.4, 49.8)), CB, 2, line=False); inn = p.ell(c, d, 66.6, 41); p.flat(inn, 'ground_crystal', 4, line=False); q = inn & ((((p.xx - c) * .62 + (p.yy - d)) // 9 + ((p.xx - c) * .62 - (p.yy - d)) // 9) % 2 == 0); p.flat(q, 'ground_crystal', 3, line=False)
    for n, R0, w, s1, s2, rr in ((8, 60, .30, 3, 1, CV), (8, 44, .36, 4, 2, CP), (8, 26, .5, 4, 2, CB)):
        for j in range(n):
            t = j * 2 * math.pi / n + (math.pi / n if R0 == 44 else 0); da = np.mod(th - t + math.pi, 2 * math.pi) - math.pi; u = r_ * np.cos(da); v = r_ * np.sin(da); s_ = (u > 0) & (u < R0) & (np.abs(v) < R0 * w * .5 * np.minimum(u / (R0 * .34), (1 - u / R0) / .66)); p.flat(s_ & (v < 0) & inn, rr, s1, line=False); p.flat(s_ & (v >= 0) & inn, rr, s2, line=False)
    p.flat(p.ell(c, d, 6, 3.8), 'foam', 1, line=False); p.flat(p.ell(c, d, 4, 2.6), CB, 4, line=False)
    for x, y, l in ((40, 30, 16), (52, 24, 10), (110, 78, 18), (124, 84, 10), (74, 88, 12)): z = p.poly([(x, y), (x + l, y - 5), (x + l + 3, y - 4), (x + 3, y + 1)]) & m; p.step(z, 1)      # its polish
    p.noline[:] = True


@pad('wb_chandelier', 136, 132, foot=[7, 1], legs=[-4, -3, 3, 4], lights=[['candle', 48, 76, 1.2], ['candle', 68, 80, 1.5], ['candle', 88, 76, 1.2], ['crystal', 14, 90, .9], ['magic', 122, 90, .9]])
def _(p):
    """Two great crystals that lean together overhead, and from where they meet, on forty feet of chain, a chandelier. The candles are lit. They always are."""
    f = p.h - 4; c = 68
    for sg, r_ in ((1, CV), (-1, CB)): p.gem((c + sg * 54, f - 2), (c - sg * 3, 6), 9, r_); p.gem((c + sg * 62, f), (c + sg * 58, f - 44), 5, CP if sg > 0 else CV); p.gem((c + sg * 44, f), (c + sg * 40, f - 28), 4.4, CB if sg > 0 else CP)
    rock(p, [(8, f - 1, 9, 6), (22, f, 10, 5), (114, f, 10, 5), (128, f - 1, 9, 6)])
    [p.flat(p.rect(c - (k % 2), 18 + k * 4, c + 1 + (k % 2), 21 + k * 4), 'gold', 4 - k % 2 * 2) for k in range(8)]
    hub = p.poly([(c - 2, 48), (c + 3, 48), (c + 5, 60), (c + 1, 92), (c, 92), (c - 4, 60)]); p.seam(hub, 'gold', 0); p.cyl(hub, 'gold', c - 5, c + 5, lo=1, hi=5)
    for y, w, d in ((62, 16, 5), (80, 30, 8)):                        # two tiers of arms
        for sg in (-1, 1):
            q = p.stroke([(c + sg * 2, y - 2), (c + sg * w * .5, y + d), (c + sg * w, y)], 1.3, 1.1); p.seam(q, 'gold', 0); p.lay(q, 'gold', p.tubef(q) + (.1 if sg < 0 else -.1), lo=2, hi=5)
        q = p.curve((c - w * .55, y + d - 1), (c, y + d + 4), (c + w * .55, y + d - 1)); p.flat(q, 'gold', 4); p.flat(p.move(q, 0, 1), 'gold', 2)
        for x in ((c - w, c + w, int(c - w * .52), int(c + w * .52)) if w > 20 else (c - w, c + w)):
            yy = y if abs(x - c) == w else y + d; p.flat(p.rect(x - 2, yy - 2, x + 3, yy), 'gold', 4); p.flat(p.rect(x, yy - 8, x + 1, yy - 2) | p.rect(x - 1, yy - 7, x + 1, yy - 2), 'cloth_white', 4); p.flat(p.ell(x + .5, yy - 10.5, 1.7, 2.6), 'fire', 4); p.px(x, yy - 10, 'fire', 5)
            for j in range(3): p.flat(p.rect(x, yy + 1 + j * 3, x + 1, yy + 3 + j * 3), (CB, 'foam', CP)[j], (3, 2, 3)[j])
        for j, a in enumerate(np.arange(-.8, .9, .27)): x = c + a * w; yy = y + d * (1 - a * a * .7) + 5; p.flat(p.poly([(x - 1, yy), (x + 1.4, yy), (x + .2, yy + 5)]), (CB, CV, CP)[j % 3], 3); p.px(x, yy, 'foam', 2)
    p.ball(p.ell(c + .5, 94, 3.4, 4), CB, c - 1, 92, 4, 5, lo=2); p.shadow(18, f + 1, 17, 2.4); p.shadow(118, f + 1, 17, 2.4)


@pad('wb_musicbox', 48, 56, foot=[1, 1], lights=[['magic', 26, 18, .7]])
def _(p):
    """A machine with a crystal horn. It has a key in its back and is never quite run down."""
    f = p.h - 4; b = p.rect(9, f - 15, 37, f + 1); p.lay(b, 'wood_dark', .8 - (p.xx - 9) * .016, lo=1, hi=4); p.flat(p.rect(7, f - 18, 39, f - 14), 'wood', 4); p.flat(p.rect(7, f - 15, 39, f - 14), 'wood', 1); p.flat(p.rect(7, f - 2, 39, f + 1), 'wood', 3); q = p.rect(13, f - 11, 33, f - 5); p.flat(q, 'gold', 2); p.flat(p.thin(q), 'wood_dark', 1); [p.flat(p.rect(x, f - 9, x + 1, f - 7), 'gold', 4) for x in range(15, 32, 3)]
    p.flat(p.ell(21, f - 19, 11, 3.2), 'ink', 2); p.flat(p.ell(21, f - 19.6, 10, 2.6), 'ink', 3); p.flat(p.ell(21, f - 19.6, 3, 1), 'cloth_red', 2); s = p.stroke([(34, f - 19), (36, f - 27), (30, f - 32)], 1.8, 2.4); p.seam(s, 'brass', 0); p.lay(s, 'brass', p.tubef(s), lo=2, hi=5)
    h = p.poly([(32, f - 30), (27, f - 35), (6, f - 40), (8, f - 48), (20, f - 51), (33, f - 48)]); p.seam(h, CV, 0); facet(p, h, CV, [(0, 0, 4), (16, 26, 3), (24, 29, 2), (30, 31, 1)]); m = p.ell(17, f - 45, 11.5, 5.4, -.3); p.seam(m, CV, 0); p.flat(m, CP, 3); p.flat(p.ell(17.6, f - 44.6, 9, 3.8, -.3), CV, 0); p.flat(p.ell(19, f - 44, 5, 2, -.3), 'obsidian', 1)
    p.flat(p.rect(38, f - 9, 42, f - 7), 'gold', 3); p.flat(p.ell(44, f - 11, 2.4, 2.4) | p.ell(44, f - 5, 2.4, 2.4), 'gold', 4); p.shadow(23, f + 1, 18, 2.2)


@pad('wb_slipper', 26, 22, solid=False, lights=[['crystal', 13, 10, .5]])
def _(p):
    """One. It would fit almost nobody."""
    f = p.h - 4; m = p.poly([(4, f - 9), (8, f - 10), (12, f - 4), (20, f - 4), (23, f - 1), (22, f + 1), (10, f + 1), (6, f - 3), (6, f + 1), (4, f + 1)]); p.flat(m, 'ice', 3); p.flat(m & (p.yy < f - 3) & (p.xx > 8), 'ice', 4); p.flat(p.poly([(6, f - 8), (8, f - 9), (12, f - 4), (9, f - 3)]), CB, 2); p.px(18, f - 4, 'foam', 2); p.px(19, f - 4, 'foam', 2); p.px(5, f - 8, 'foam', 2); p.px(15, f - 5, CP, 3); p.shadow(13, f + 1, 10, 1.6)


# ------------------------------------------------------------------ the geode room
@pad('wb_geoderoom', 136, 104, foot=[7, 2], lights=[['lamp', 94, 56, .9], ['magic', 40, 34, .9]])
def _(p):
    """Half of a geode as big as a barn, a bed made up in it, a lamp, a shelf of books. The walls are sharp."""
    f = p.h - 4; c = 68; R_ = 'slate'; O = p.blob([(6, f + 6), (4, 58), (14, 30), (36, 10), (66, 3), (98, 9), (122, 30), (132, 60), (130, f + 6)], 2) & (p.yy < f + 1); p.lay(O, R_, p.ballf(48, 34, 86, 78, .24) + .10 * p.field(3, 6, 4), lo=1, hi=4, clean=10); r = p.rng
    for k in range(9): x, y = r.randrange(10, 124), r.randrange(10, 90); p.flat(p.line((x, y), (x + r.choice([-4, 5]), y + 5), (x + r.choice([-3, 7]), y + 10)) & O, R_, 1)
    I = p.blob([(20, f + 8), (18, 62), (28, 38), (46, 23), (68, 18), (94, 23), (110, 40), (118, 64), (116, f + 8)], 2) & (p.yy < f + 1); p.flat(p.grow(I, 5) & O, 'salt', 2); p.flat(p.grow(I, 4) & O & ~p.grow(I, 2), CV, 3); p.flat(p.grow(I, 2) & O, CV, 1); p.flat(I, 'obsidian', 1)
    fl = I & (p.yy > 74); p.lay(fl, 'ground_crystal', .7 - (p.yy - 74) * .006, lo=2, hi=4); p.flat(p.rect(0, 74, p.w, 75) & I, 'obsidian', 0)
    E = [(x, y) for y, x in zip(*np.nonzero(I & ~p.thin(I))) if y < 76]; E.sort(key=lambda q: math.atan2(q[1] - 60, q[0] - c))
    for i in range(0, len(E), 6):                                     # the crystals all round, pointing in
        x, y = E[i]; d = math.hypot(c - x, 62 - y); l = (9, 14, 7, 11, 16, 8)[(i // 6) % 6]; ux, uy = (c - x) / d, (62 - y) / d; p.gem((x - ux * 3, y - uy * 3), (x + ux * l, y + uy * l), 3.4 + (l > 12), (CV, CV, CP, CV, CB)[(i // 6) % 5])
    # the room
    q = p.poly([(34, f - 14), (92, f - 14), (98, f - 2), (28, f - 2)]); p.flat(q, 'cloth_teal', 2); p.flat(q & ~p.thin(q, 2), 'cloth_yellow', 3); [p.flat(p.poly([(x, f - 8), (x + 6, f - 11), (x + 12, f - 8), (x + 6, f - 5)]) & q, 'cloth_red', 2) for x in (42, 58, 74)]
    b = p.rect(36, 58, 78, 84); p.seam(b, 'wood', 0); p.flat(p.rect(34, 52, 38, 88), 'wood', 3); p.flat(p.rect(76, 62, 80, 88), 'wood', 2); p.flat(p.rect(38, 78, 76, 84), 'wood', 2); p.flat(p.rect(38, 62, 76, 80), 'cloth_white', 3); w = p.ell(45, 65, 6, 3.6); p.seam(w, 'cloth_white', 0); p.flat(w, 'cloth_white', 4); k = p.poly([(51, 62), (76, 64), (77, 81), (52, 81)]); p.seam(k, 'cloth_blue', 0); p.flat(k, 'cloth_blue', 2)
    [p.flat(p.rect(x, y, x + 6, y + 5) & k, c_, 3) for x, y, c_ in ((52, 63, 'cloth_red'), (64, 64, 'cloth_yellow'), (58, 69, 'cloth_green'), (70, 70, 'cloth_red'), (52, 75, 'cloth_yellow'), (64, 76, 'cloth_pink'))]; p.flat(p.rect(51, 62, 53, 81) & k, 'cloth_white', 4)
    t = p.rect(86, 68, 102, 72); p.seam(t, 'wood', 0); p.flat(t, 'wood', 4); p.flat(p.rect(88, 72, 90, 86) | p.rect(98, 72, 100, 86), 'wood', 2); p.flat(p.rect(93, 60, 95, 68), 'brass', 3); h = p.poly([(88, 60), (91, 51), (97, 51), (100, 60)]); p.seam(h, 'cloth_yellow', 0); p.flat(h, 'light_warm', 2); p.flat(h & (p.xx > 96), 'light_warm', 0)
    s = p.rect(84, 38, 108, 41); p.seam(s, 'wood', 0); p.flat(s, 'wood', 4); [p.flat(p.rect(x, 38 - h_, x + 3, 38), c_, s_) for x, h_, c_, s_ in ((85, 8, 'cloth_red', 2), (88, 7, 'cloth_blue', 3), (91, 9, 'cloth_green', 2), (94, 6, 'cloth_yellow', 3), (98, 8, 'cloth_purple', 2))]; p.flat(p.rect(103, 34, 107, 38), 'clay', 3); p.flat(p.line((104, 34), (102, 29)) | p.line((105, 34), (107, 29)), 'leaf', 3)
    [p.flat(p.rect(x, f - 5, x + 5, f - 1), 'cloth_red', 2) for x in (84, 91)]; [p.flat(p.rect(x, f - 5, x + 3, f - 3), 'cloth_white', 4) for x in (84, 91)]                                    # slippers
    rock(p, [(8, f - 1, 9, 6), (128, f - 1, 9, 6), (22, f, 6, 3)]); p.gem((14, f), (6, f - 18), 3.6, CB); p.gem((122, f), (132, f - 22), 4, CP); p.shadow(c, f + 1, 62, 3.4)


# ------------------------------------------------------------------ not candy
@pad('wb_candyrock', 76, 66, foot=[3, 1], lights=[['magic', 38, 34, 1.]])
def _(p):
    """It is pink, it is clear, it looks like it would taste of strawberries. Somebody has taken a bite."""
    f = p.h - 4; P_ = CP
    for a, b, w in (((38, f - 4), (30, 8), 8.4), ((50, f - 4), (62, 18), 7.4), ((24, f - 4), (12, 28), 6.6), ((56, f - 2), (72, 38), 4.8), ((16, f - 2), (4, 44), 4.4), ((40, f - 2), (46, 32), 6.4), ((28, f - 1), (24, 42), 5)): p.gem(a, b, w, P_)
    b = p.ell(41, 13, 4.2) | p.ell(43, 19, 4.4) | p.ell(43, 25.5, 3.8); p.clear(b); e = p.grow(b, 2) & p.on & p.rect(30, 8, 46, 30); p.flat(e, P_, 1); p.flat(p.grow(b) & p.on & p.rect(30, 8, 46, 30), 'fur_cream', 4); [p.px(x, y, 'foam', 2) for x, y in ((32, 20), (31, 24), (44, 42), (20, 40), (56, 36))]
    rock(p, [(14, f - 1, 9, 5), (30, f, 9, 4), (46, f, 9, 4), (62, f - 1, 9, 5)]); p.shadow(38, f + 1, 32, 2.6)


def board(name, w, h, lines, tilt=0, ramp='wood_light'):
    @pad(name, w, h, foot=[1, 1])
    def _(p):
        f = p.h - 4; c = w // 2; m = p.rect(c - 2, 10, c + 2, f + 1); p.cyl(m, 'wood', c - 2, c + 2, lo=1, hi=4); B = p.poly([(3, 4 + tilt), (w - 3, 4 - tilt), (w - 3, 8 + len(lines) * 8 - tilt), (3, 8 + len(lines) * 8 + tilt)]); p.cast(B, 1, 2); p.seam(B, 'wood', 0); p.flat(B, ramp, 3); p.flat(B & ~p.move(B, 0, -2), ramp, 1); p.flat(B & ~p.move(B, 0, 1), ramp, 4)
        for k, t in enumerate(lines): l = sum(len(FONT[q][0]) + 1 if q in FONT else 2 for q in t) - 1; p.write(c - l / 2, 7 + k * 8, t, 'bark', 0)
        [p.px(x, 6, 'iron', 3) for x in (5, w - 6)]; p.shadow(c, f + 1, 8, 1.8)
board('wb_sign_candy', 40, 40, ('NOT', 'CANDY')); board('wb_sign_mean', 48, 32, ('WE MEAN IT',), 1)


@pad('wb_tooth', 20, 18, solid=False)
def _(p): f = p.h - 4; m = p.poly([(3, 3), (8, 4), (13, 2), (16, 5), (15, 9), (13, f + 1), (11, f + 1), (9.5, 9), (7, f + 1), (5, f + 1), (3, 8)]); p.flat(m, 'fur_cream', 4); p.flat(m & (p.xx > 12), 'fur_cream', 2); p.flat(p.rect(5, 4, 7, 7), 'foam', 2); p.shadow(9, f + 1, 7, 1.4)
