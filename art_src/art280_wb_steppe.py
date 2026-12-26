"""1.18.0: the Stormcrag Steppe's small places (art280_wilds_b.py, art280_wb_kit.py): an orchard of hats, a race nobody has finished,
jars of lightning, a harp for the wind, the loom the steppe comes off, a ship on wheels, the chalk horse, a giant's footprint, a herd of clouds, the weathervanes that never agree."""
from art280_wb_kit import *

# ------------------------------------------------------------------ hats (also for the snowmen and the cactus wedding)
def hat(kind, lean=0.):
    """One hat, its brim on the row 15 of a 24 x 20 Pad, its middle at 12. lean: how far its top leans over (pixels a row)."""
    p = Pad(24, 20); c = 12
    if kind == 'straw':
        p.ball(p.ell(c, 14, 9, 2.8), 'wheat', c - 3, 13, 11, 4, lo=2); p.ball(p.ell(c, 11.5, 5, 4) & (p.yy < 14), 'wheat', c - 2, 9, 6, 6, lo=2); p.flat(p.rect(c - 5, 12, c + 5, 14), 'cloth_red', 2); p.px(c - 4, 12, 'cloth_red', 3); p.flat(p.ell(c, 15.4, 8, 1.2) & (p.yy > 15), 'wheat', 2)
    elif kind == 'top':
        p.ball(p.ell(c, 14.5, 7.5, 2), 'cloth_black', c - 3, 13, 9, 3, lo=1); p.cyl(p.rect(c - 5, 4, c + 5, 14), 'cloth_black', c - 5, c + 5, lo=1); p.flat(p.ell(c, 4.5, 5, 1.6), 'cloth_black', 3); p.flat(p.rect(c - 5, 11, c + 5, 13), 'cloth_red', 2); p.px(c - 4, 11, 'cloth_red', 3); p.px(c - 3, 11, 'cloth_red', 3)
    elif kind == 'wizard':
        p.ball(p.ell(c, 14.5, 9, 2.4), 'cloth_purple', c - 3, 13, 10, 4, lo=1); m = p.poly([(c - 5, 14), (c - 2, 6), (c + 1, 1), (c + 6, 2), (c + 3, 5), (c + 5, 14)]); p.lay(m, 'cloth_purple', p.cylf(c - 5, c + 6) + .06, lo=1); p.flat(p.rect(c - 5, 12, c + 6, 14) & p.on, 'gold', 3); p.px(c, 8, 'gold', 5); p.px(c - 1, 8, 'gold', 4); p.px(c, 7, 'gold', 4); p.px(c + 1, 8, 'gold', 4); p.px(c, 9, 'gold', 4)
    elif kind == 'beanie':
        p.ball(p.ell(c, 12, 6, 6.4) & (p.yy < 13), 'cloth_blue', c - 2, 9, 7, 8, lo=1); p.lay(p.rrect(c - 7, 12, c + 7, 16, 1), 'cloth_blue', .5 + .3 * (p.xx.astype(int) % 2 == 0) - .02 * (p.xx - c), lo=2, clean=0); p.ball(p.ell(c, 5, 2.4), 'cloth_white', c - 1, 4, 3, 3, lo=1)
    elif kind == 'cap':
        p.ball(p.ell(c - 1, 12, 7, 5) & (p.yy < 14.5), 'cloth_red', c - 4, 9, 8, 7, lo=1); p.flat(p.poly([(c + 2, 13), (c + 11, 14), (c + 10, 16), (c + 1, 16)]), 'cloth_red', 1); p.flat(p.rect(c - 1, 7, c + 1, 8), 'cloth_red', 4)
    elif kind == 'chef':
        for x, y, r in ((c - 4, 7, 3.8), (c + 4, 7, 3.8), (c, 5.5, 4.4)): p.ball(p.ell(x, y, r), 'cloth_white', x - 1, y - 2, r + 1.5, r + 1.5, lo=1)
        p.cyl(p.rect(c - 5, 9, c + 5, 16), 'cloth_white', c - 6, c + 5, lo=1); p.flat(p.rect(c - 5, 11, c + 5, 12), 'cloth_white', 1)
    elif kind == 'crown':
        p.cyl(p.rect(c - 6, 10, c + 6, 15), 'gold', c - 6, c + 6, lo=1); [p.flat(p.poly([(x - 2, 11), (x, 5), (x + 2, 11)]), 'gold', s) for x, s in ((c - 5, 5), (c, 4), (c + 5, 3))]; p.flat(p.rect(c - 6, 14, c + 6, 15), 'gold', 2); p.px(c - 4, 12, 'petal_red', 2); p.px(c, 12, 'crystal_blue', 3); p.px(c + 4, 12, 'petal_red', 2)
    elif kind == 'bowler':
        p.ball(p.ell(c, 14.5, 7.5, 2), 'bark', c - 3, 13, 9, 3, lo=1); p.ball(p.ell(c, 11, 5.4, 5.6) & (p.yy < 14), 'bark', c - 2, 8, 7, 7, lo=1); p.flat(p.rect(c - 5, 12, c + 5, 13.9), 'bark', 0)
    elif kind == 'sombrero':
        p.ball(p.ell(c, 14, 11, 3), 'cloth_orange', c - 4, 13, 13, 4, lo=1); p.flat(p.ell(c, 14, 11, 3) & ~p.ell(c, 13.4, 10, 2.4), 'cloth_yellow', 3); p.ball(p.ell(c, 10, 4.4, 5) & (p.yy < 13.5), 'cloth_orange', c - 2, 7, 6, 7, lo=1); [p.px(c - 4 + 2 * k, 12, 'cloth_yellow', 3) for k in range(5)]
    elif kind == 'tricorne':
        p.lay(p.poly([(c - 10, 11), (c - 4, 8), (c, 7), (c + 4, 8), (c + 10, 11), (c + 5, 15), (c, 16), (c - 5, 15)]), 'cloth_navy', p.ballf(c - 3, 9, 11, 7), lo=1); p.flat(p.line((c - 10, 11), (c - 5, 14), (c, 15), (c + 5, 14), (c + 9, 11)), 'gold', 3); p.ball(p.ell(c, 8, 4.4, 3), 'cloth_navy', c - 2, 6, 5, 4, lo=2); p.px(c - 1, 12, 'cloth_white', 4); p.px(c, 12, 'cloth_white', 3)
    elif kind == 'feather':
        p.lay(p.poly([(c - 8, 14), (c - 5, 8), (c, 6), (c + 5, 9), (c + 10, 15), (c - 8, 16)]), 'cloth_green', p.ballf(c - 3, 8, 10, 9), lo=1); p.flat(p.line((c - 7, 13), (c, 14), (c + 7, 13)), 'cloth_green', 0); p.flat(p.line((c - 1, 12), (c - 5, 4), (c - 7, 2)), 'petal_red', 3); p.flat(p.line((c, 12), (c - 4, 5), (c - 6, 2)), 'petal_red', 2)
    elif kind == 'helm':
        p.ball(p.ell(c, 10, 5.8, 6.4) & (p.yy < 16), 'steel', c - 2, 7, 7, 8, lo=1); p.flat(p.rect(c - 5, 10, c + 6, 11), 'ink', 0); p.flat(p.rect(c, 4, c + 1, 16), 'steel', 4); [p.px(c + 2 + 2 * k, 13, 'ink', 1) for k in range(2)]; p.lay(p.stroke([(c, 4), (c + 4, 1), (c + 8, 4)], 1.6, 1.), 'cloth_red', .6, lo=2, hi=3)
    elif kind == 'bonnet':
        p.ball(p.ell(c, 10, 7, 6.6), 'cloth_pink', c - 2, 7, 8, 8, lo=1); p.flat(p.ell(c + 1, 12, 4.4, 4.2), 'cloth_pink', 0); p.flat(p.grow(p.ell(c + 1, 12, 4.4, 4.2)) & ~p.ell(c + 1, 12, 4.4, 4.2), 'cloth_white', 3); p.flat(p.line((c - 2, 16), (c - 3, 19)) | p.line((c + 3, 16), (c + 5, 19)), 'cloth_blue', 3)
    elif kind == 'night':
        m = p.stroke([(c - 4, 11), (c, 5), (c + 6, 5), (c + 9, 11)], 5.2, 1.4) & (p.yy < 14); p.lay(m, 'cloth_white', p.tubef(m), lo=1); p.flat(m & (((p.xx - p.yy * .6).astype(int) // 3) % 2 == 0), 'cloth_teal', 3); p.flat(p.rrect(c - 9, 12, c + 2, 16, 1), 'cloth_white', 3); p.ball(p.ell(c + 9, 12, 2), 'cloth_white', c + 8, 11, 3, 3, lo=2)
    elif kind == 'fez':
        p.cyl(p.poly([(c - 6, 15), (c - 4, 6), (c + 4, 6), (c + 6, 15)]), 'cloth_red', c - 6, c + 6, lo=1); p.flat(p.ell(c, 6, 4, 1.4), 'cloth_red', 3); p.flat(p.line((c, 5), (c + 5, 7), (c + 6, 11)), 'gold', 4); p.flat(p.rect(c + 5, 11, c + 7, 13), 'gold', 3)
    if lean:
        for q in ('r', 's', 'a'):
            o = getattr(p, q); n = np.full_like(o, -1 if q == 'r' else 0)
            for y in range(p.h):
                k = int(round((15 - y) * lean)); n[y] = np.roll(o[y], k)
                if k > 0: n[y, :k] = -1 if q == 'r' else 0
                elif k < 0: n[y, k:] = -1 if q == 'r' else 0
            setattr(p, q, n)
    p.ink(); return p


def foliage(p, pts, r0, seed=1):
    """Sprays of leaves along the boughs, behind the hats."""
    f = p.field(seed, 3, 2)
    for x, y in pts: q = p.ell(x, y, r0 * 1.2, r0) & (p.ell(x, y, r0 * .8, r0 * .7) | (f > -.3)); p.step(p.move(q, 1, 1) & ~q & p.on, -1, lo=0); p.lay(q, 'leaf', p.ballf(x - r0 * .4, y - r0 * .5, r0 * 1.5, r0 * 1.4) + .14 * f, lo=1, hi=5)


@pad('wb_hattree', 116, 108, foot=[1, 1], still=True)
def _(p):
    """A hat tree in full fruit: every kind there is, ripe on the bough."""
    f = p.h - 4; wood = []
    B = [([(48, f), (46, f - 16), (49, f - 32), (57, f - 44)], 5.8, 3.8), ([(57, f - 44), (70, f - 53), (86, f - 55), (100, f - 62)], 3.4, 1.0), ([(56, f - 42), (58, f - 58), (68, f - 72), (82, f - 80)], 3.2, .9), ([(50, f - 34), (39, f - 48), (25, f - 54), (13, f - 52)], 2.8, .9),
         ([(50, f - 32), (64, f - 36), (78, f - 34), (92, f - 38)], 2.6, .8), ([(39, f - 48), (37, f - 62), (43, f - 74)], 1.9, .8), ([(58, f - 58), (50, f - 70), (52, f - 82)], 1.8, .8), ([(78, f - 54), (86, f - 66), (96, f - 74)], 1.6, .8), ([(47, f - 20), (35, f - 28), (25, f - 28)], 1.9, .8)]
    foliage(p, [(30, f - 60), (52, f - 62), (74, f - 60), (92, f - 64), (64, f - 74), (44, f - 72), (82, f - 40), (30, f - 34), (68, f - 44), (86, f - 78), (46, f - 50)], 8.6, 5)
    for x, d in ((37, -1), (41, -1), (55, 1), (61, 1)): m = p.stroke([(48 + d * 3, f - 5), (x + 2 * -d, f - 2), (x, f)], 2.6, 1.); p.tube(m, 'bark', lo=1, hi=4)
    for pts, a, b in reversed(B): m = p.stroke(pts, a, b); p.seam(m, 'leaf', 0); p.lay(m, 'bark', p.tubef(m, 2.6), lo=1, hi=4); wood.append(m)
    m = wood[-1]
    for k, (x, y, l) in enumerate(((44, f - 6, 8), (49, f - 14, 9), (46, f - 24, 7), (51, f - 30, 6))): p.flat(p.line((x, y), (x + 1, y - l)) & m, 'bark', 1)
    p.flat(p.ell(47, f - 19, 1.6, 2.4), 'bark', 0); foliage(p, [(20, f - 60), (104, f - 68), (58, f - 86), (76, f - 86), (36, f - 80), (98, f - 44), (18, f - 34), (62, f - 32)], 4.6, 9)
    H = [('straw', 102, f - 60, .2), ('top', 83, f - 82, -.2), ('wizard', 52, f - 84, .15), ('beanie', 13, f - 49, 0), ('chef', 39, f - 74, -.15), ('crown', 97, f - 75, .1), ('bowler', 91, f - 37, 0), ('sombrero', 27, f - 53, -.1), ('tricorne', 69, f - 72, .15), ('feather', 74, f - 32, 0), ('helm', 58, f - 58, 0), ('fez', 24, f - 27, -.2), ('night', 85, f - 54, 0), ('cap', 66, f - 46, .1), ('bonnet', 38, f - 46, 0)]
    for k, x, y, l in H: q = hat(k, l); p.flat(p.rect(x, y - 16, x + 1, y - 10), 'leaf', 1); p.stick(q, x - 12, y - 14); [p.px(x + a, y + b, 'leaf', c) for a, b, c in ((-1, -13 if k != 'top' else -14, 4), (-2, -13 if k != 'top' else -14, 3), (1, -13 if k != 'top' else -14, 2))] if k in ('straw', 'top', 'bowler', 'beanie', 'fez', 'chef') else None
    p.done = False; p.shadow(48, f + 1, 20, 3.4)


@pad('wb_hatsapling', 52, 66, foot=[1, 1])
def _(p):
    """A young one, tied to a stake. Berets, by the look of it, and one early top hat."""
    f = p.h - 4; p.flat(p.rect(33, f - 34, 35, f + 1), 'wood_light', 3); p.flat(p.rect(34, f - 34, 35, f + 1), 'wood_light', 1); foliage(p, [(16, f - 40), (36, f - 44), (26, f - 52), (14, f - 28)], 7, 3); m = p.stroke([(25, f), (24, f - 20), (27, f - 42)], 2.4, 1.2); p.seam(m, 'leaf', 0); p.lay(m, 'bark', p.tubef(m), lo=1, hi=4)
    for a, b in (((24, f - 22), (12, f - 32)), ((26, f - 34), (40, f - 42))): q = p.stroke([a, b], 1.3, .8, False); p.lay(q, 'bark', p.tubef(q), lo=1, hi=4)
    p.flat(p.rect(24, f - 26, 35, f - 24), 'straw', 2); foliage(p, [(20, f - 56), (42, f - 50)], 4, 8)
    for x, y, c, s in ((11, f - 28, 'cloth_blue', 1), (41, f - 38, 'cloth_red', 1), (19, f - 42, 'cloth_green', .8)): e = p.ell(x, y, 6 * s, 3 * s) | p.ell(x - 1, y - 2 * s, 5 * s, 2.6 * s); p.seam(e, c, 0); p.lay(e, c, p.ballf(x - 2, y - 3, 8 * s, 6 * s), lo=1, hi=3); p.flat(p.rect(x - 1, y - 6 * s, x, y - 4 * s), c, 1)
    p.stick(hat('top', .1), 17, f - 64); m = p.ell(26, f, 13, 3.4) & (p.yy < f + 1); p.lay(m, 'soil', p.ballf(20, f - 3, 16, 5), lo=2, hi=5); p.shadow(26, f + 1, 13, 2)


@pad('wb_hatbasket', 48, 48, foot=[2, 1])
def _(p):
    """This morning's picking."""
    f = p.h - 4; [p.stick(hat(k, l), x, y) for k, x, y, l in (('bowler', 4, 6, .1), ('straw', 20, 4, -.1), ('fez', 13, 10, 0), ('beanie', 21, 12, .1), ('feather', 3, 14, 0))]
    b = p.poly([(5, f - 16), (43, f - 16), (39, f + 1), (9, f + 1)]); p.seam(b, 'straw', 0); p.lay(b, 'straw', .8 - (p.xx - 5) * .012, lo=1, hi=3); [p.flat(p.rect(x + (j % 2) * 3, y, x + 2 + (j % 2) * 3, y + 3) & b, 'straw', 1) for j, y in enumerate(range(f - 13, f, 3)) for x in range(6, 44, 6)]; r = p.rect(3, f - 17, 45, f - 13); p.seam(r, 'straw', 0); p.flat(r, 'straw', 3); p.flat(p.rect(3, f - 14, 45, f - 13), 'straw', 1); p.done = False; p.shadow(24, f + 1, 19, 2)


for _n, _k in (('wb_hat_straw', 'straw'), ('wb_hat_top', 'top'), ('wb_hat_bonnet', 'bonnet')):
    @pad(_n, 24, 21, solid=False)
    def _(p, k=_k): p.stick(hat(k, .3 if k in ('top', 'bonnet') else 0), 0, 2); p.shadow(12, 18, 9, 2)


@vox('wb_mirror', 1, 1, 34)
def _(v):
    """A standing glass somebody brought out here to try them on."""
    v.box(2, 6, 0, 4, 14, 2, ('wood', 2)); v.box(12, 6, 0, 14, 14, 2, ('wood', 2)); v.box(3, 9, 2, 4, 11, 20, ('wood', 3)); v.box(12, 9, 2, 13, 11, 20, ('wood', 3)); X, Y, Z = v._grid(); d = ((X - 8) / 5.6) ** 2 + ((Z - 18) / 12.5) ** 2; b = (Y >= 9) & (Y < 12)
    v._set((d <= 1) & b, ('gold', 3)); v._set((d <= .74) & (Y >= 11) & (Y < 13), ('ice', 3), flat=True); v._set((d <= .74) & (Y >= 12) & (Y < 13) & (np.abs(X - Z * .5 + 3) < 1.1), ('salt', 4), flat=True); v._set((d <= .74) & (Y >= 12) & (Y < 13) & (np.abs(X - Z * .5 - .4) < .6), ('salt', 4), flat=True); v.ell(8, 10, 31, 1.6, 1.4, 1.6, ('gold', 4))


# ------------------------------------------------------------------ the race
@pad('wb_finish', 128, 84, foot=[7, 1], legs=[-3, 3])
def _(p):
    """The finish line: two striped poles, a faded banner between them, strings of flags down to pegs either side."""
    f = p.h - 4
    for sg, x0 in ((-1, 22), (1, 105)):                               # the strings, their flags, the pegs
        e = (x0 + sg * 19, f - 1); pts = curve_pts([(x0, 11), (x0 + sg * 8, 40), e]); p.flat(p.curve((x0, 11), (x0 + sg * 8, 40), e), 'straw', 1); p.flat(p.rect(e[0] - 1, f - 4, e[0] + 1, f + 1), 'wood', 3)
        for i, k in enumerate(range(8, len(pts) - 8, 9)): x, y = pts[k]; p.flat(p.poly([(x, y), (x + 1, y + 6), (x + sg * 6 + 1, y + 4)]), ('cloth_red', 'cloth_yellow', 'cloth_blue', 'cloth_green')[i % 4], 3 if sg < 0 else 2)
    for x in (22, 105):
        m = p.rect(x - 3, 8, x + 3, f + 1); p.cyl(m, 'cloth_white', x - 4, x + 3, lo=1); q = m & (((p.yy + (p.xx - x) * .7).astype(int) // 7) % 2 == 0); p.cyl(q, 'cloth_red', x - 4, x + 3, lo=1); p.flat(p.rect(x - 4, f - 3, x + 4, f + 1), 'wood', 2); p.flat(p.rect(x - 4, f - 3, x + 4, f - 2), 'wood', 4); p.ball(p.ell(x, 6, 3.4), 'gold', x - 1, 4.5, 4, 4, lo=2)
    top = lambda x: 13 + 3.0 * (1 - ((x - 63.5) / 39) ** 2); T = top(p.xx); m = (p.xx > 25) & (p.xx < 102) & (p.yy > T) & (p.yy < T + 21); fold = .5 + .12 * np.sin(p.xx * .28 + 1) - .1 * (p.xx - 64) / 40
    p.lay(m, 'cloth_white', fold, lo=1, hi=3, cuts=[.40, .56]); r = (p.yy - T).astype(int); k = (p.xx - 25).astype(int)
    for a in (0, 17): q = m & (r >= a) & (r < a + 4); p.flat(q, 'cloth_white', 3); p.flat(q & ((k // 4 + (r - a) // 2) % 2 == 0), 'cloth_black', 2)
    x = 43
    for ch in 'FINISH':
        g = FONT[ch]
        for j, row in enumerate(g):
            for i, c in enumerate(row):
                if c == '#': p.flat(p.rect(x + i * 2, int(top(x + i * 2)) + 6 + j * 2, x + i * 2 + 2, int(top(x + i * 2)) + 8 + j * 2), 'cloth_red', 2)
        x += len(g[0]) * 2 + 2
    p.clear(p.poly([(88, 40), (92, 31), (94, 40)]) | p.poly([(30, 40), (32, 33), (35, 40)])); p.flat(p.rect(31, 20, 38, 27) & m, 'cloth_blue', 3); p.flat((p.rect(31, 20, 38, 27) & ~p.rect(32, 21, 37, 26)) & m, 'cloth_blue', 1)      # nine years of weather, and a patch
    for x, y in ((25, 15), (25, 33), (101, 15), (101, 33)): p.flat(p.rect(x - 1, y, x + 2, y + 1), 'straw', 2)
    p.shadow(22, f + 1, 6, 2); p.shadow(105, f + 1, 6, 2)


@vox('wb_judge', 2, 1, 30)
def _(v):
    """The judge's table: a glass that has been turned many times, a bell, a cup for the winner, the book of times."""
    v.box(2, 3, 0, 4, 5, 11, ('wood', 2)); v.box(28, 3, 0, 30, 5, 11, ('wood', 2)); v.box(2, 13, 0, 4, 15, 11, ('wood', 2)); v.box(28, 13, 0, 30, 15, 11, ('wood', 2)); v.box(1, 2, 11, 31, 16, 13, ('wood', 4)); v.box(1, 15, 3, 31, 16, 11, ('cloth_white', 3)); v.box(1, 15, 6, 31, 16, 8, ('cloth_red', 3), flat=True)
    v.cyl(6, 8, 3, 13, 14, ('wood_dark', 3)); v.cyl(6, 8, 3, 24, 25, ('wood_dark', 3)); v.ell(6, 8, 16.6, 2.6, 2.4, 2.8, ('sand', 4)); v.ell(6, 8, 21.4, 2.6, 2.4, 2.8, ('ice', 4)); [v.box(x, 8, 14, x + 1, 9, 24, ('wood_dark', 3)) for x in (3, 9)]
    v.cyl(26, 8, 2.6, 13, 14, ('gold', 3)); v.cyl(26, 8, 1, 14, 17, ('gold', 3)); v.cyl(26, 8, 3.6, 17, 23, ('gold', 4), taper=-.25); v.cyl(26, 8, 2.6, 22, 23, ('gold', 1)); v.box(21, 8, 18, 23, 9, 21, ('gold', 3)); v.box(29, 8, 18, 31, 9, 21, ('gold', 3))
    v.box(11, 7, 13, 21, 14, 14, ('leather', 2)); v.box(12, 8, 14, 20, 13, 15, ('ui_paper', 4), flat=True); v.box(16, 8, 14, 17, 13, 15, ('ui_paper', 1), flat=True); [v.box(13, 9 + k, 14, 15, 10 + k, 15, ('ui_paper', 1), flat=True) for k in (0, 2)]


@pad('wb_odds', 44, 46, foot=[2, 1])
def _(p):
    """What people think of the runners' chances. It has not been wiped in nine years."""
    f = p.h - 4
    for a, b in ((9, 14), (34, 29)): q = p.stroke([(a, f), (b, 8)], 1.5, 1.4, False); p.seam(q, 'wood', 0); p.cyl(q, 'wood', min(a, b) - 1, max(a, b) + 2, lo=2, hi=4)
    b = p.rrect(4, 6, 40, f - 7, 1); p.seam(b, 'wood', 0); p.lay(b, 'wood', .9 - (p.xx - 4) * .006, lo=2, hi=5); s = p.rect(6, 8, 38, f - 9); p.flat(s, 'slate', 1); p.flat(s & (p.yy < 9), 'slate', 0); p.flat(p.rect(3, f - 9, 41, f - 6), 'wood', 3); p.flat(p.rect(3, f - 9, 41, f - 8), 'wood', 5)
    p.write(9, 10, 'TO WIN', 'foam', 1); p.flat(p.rect(9, 16, 35, 17), 'slate', 3)
    for k, (c, l, n) in enumerate((('cloth_red', 8, '2'), ('cloth_blue', 6, '3'), ('cloth_yellow', 9, '9'))):
        y = 19 + k * 5; p.flat(p.rect(9, y, 12, y + 3), c, 3); p.flat(p.rect(14, y + 1, 14 + l, y + 2), 'slate', 5); [p.px(27 + i * 2, y + 1, 'foam', 1) for i in range((2, 1, 4)[k])]
    p.flat(p.rect(34, f - 10, 37, f - 8), 'cloth_white', 4); p.shadow(21, f + 1, 15, 1.8)


# ------------------------------------------------------------------ lightning in jars
def bolt(p, pts, ramp='magic_blue', halo=2):
    m = p.line(*pts); g = p.grow(m); p.flat(g & p.on, ramp, halo); p.flat(m, ramp, 4); return m


def glowjar(p, x, y, ramp, k=0, w=8, h=11, full=True):
    """A corked jar with something alive in it, its foot at y."""
    m = p.rrect(x, y - h, x + w, y, 2); p.flat(p.grow(m), 'cloth_navy', 0); p.flat(p.rect(x + 1, y - h - 3, x + w - 1, y - h + 1), 'cloth_navy', 0); p.flat(p.rect(x + 2, y - h - 3, x + w - 2, y - h), 'bark_pale', 3); p.flat(p.rect(x + w - 3, y - h - 3, x + w - 2, y - h), 'bark_pale', 1)
    if full:
        p.flat(m, ramp, 2); p.flat(m & (p.xx > x + w - 2), ramp, 1); p.flat(m & (p.yy > y - 2), ramp, 1)
        z = (((3, 1), (5, 3), (2, 5), (5, 7), (3, 9)), ((5, 1), (2, 4), (4, 5), (3, 9)), ((2, 1), (4, 3), (5, 6), (3, 7), (4, 9)))[k % 3]; q = p.line(*[(x + a, y - h + b) for a, b in z]); p.flat(p.grow(q) & m, ramp, 3); p.flat(q & m, ramp, 4); [p.px(x + a, y - h + b, 'foam', 2) for a, b in z[1:3]]
    else: p.flat(m, 'ice', 2); p.flat(m & (p.xx > x + w - 2), 'ice', 1)
    p.flat(p.rect(x + 1, y - h + 2, x + 2, y - h + 6) & m, 'foam', 2 if full else 1)


@pad('wb_rod', 64, 124, foot=[3, 2], lights=[['crystal', 32, 60, 1.3]])
def _(p):
    """A mast on three legs, spikes at its top to call the lightning, plates to slow it down and a glass globe to keep it in."""
    f = p.h - 4; c = 32
    for x0, y0, x1, w in ((c, f - 12, c, 2.2), (c - 23, f - 2, c - 5, 2.8), (c + 23, f - 2, c + 5, 2.8)): m = p.stroke([(x0, y0), (x1, 74)], w, w * .85); p.lay(m, 'wood', p.tubef(m, 2.2) - (.18 if x0 == c else 0), lo=1, hi=4); q = p.rrect(x0 - 5, y0 - 2, x0 + 5, y0 + 3, 1); p.lay(q, 'stone', .8 - (p.yy - y0) * .12, lo=1, hi=4)
    m = p.stroke([(c - 17, f - 17), (c + 17, f - 17)], 1.6); p.cast(m, 0, 2); p.lay(m, 'wood', p.tubef(m, 2.2), lo=1, hi=4); [p.flat(p.rect(x - 2, f - 19, x + 2, f - 15), 'straw', 2) for x in (c - 17, c + 17)]
    m = p.poly([(c - 13, 70), (c + 13, 70), (c + 8, 78), (c - 8, 78)]); p.cyl(m, 'copper', c - 13, c + 13, lo=1, hi=4); p.flat(p.rect(c - 14, 69, c + 14, 71), 'copper', 4); p.flat(p.rect(c + 4, 69, c + 14, 71), 'copper', 2); p.flat(p.line((c - 10, 75), (c + 10, 75)), 'copper', 1)
    g = p.ell(c, 56, 14.5); d = np.hypot(p.xx - c, p.yy - 57); p.lay(g, 'magic_blue', 1 - d / 17, lo=0, hi=3, cuts=[.16, .4, .74]); p.flat(g & ~p.ell(c, 56, 13.4), 'cloth_navy', 2); p.flat(p.rim(g, 'tl') & (p.xx < c) & (p.yy < 56), 'magic_blue', 4)
    for z in ([(c, 44), (c - 5, 49), (c - 1, 52), (c - 6, 58), (c - 2, 61), (c - 4, 68)], [(c - 1, 52), (c + 5, 54), (c + 3, 58), (c + 9, 61)], [(c, 44), (c + 4, 47), (c + 8, 48)]): q = p.line(*z); p.flat(p.grow(q) & g, 'magic_blue', 3); p.flat(q & g, 'foam', 2)
    p.flat(p.rect(c - 9, 47, c - 6, 50) | p.rect(c - 11, 50, c - 9, 55), 'foam', 1); p.flat(p.rect(c - 7, 40, c + 7, 43), 'copper', 3); p.flat(p.rect(c - 7, 40, c + 7, 41), 'copper', 4); p.flat(p.rect(c + 3, 41, c + 7, 43), 'copper', 1)
    p.flat(p.rect(c - 1, 8, c + 2, 40), 'copper', 3); p.flat(p.rect(c - 1, 8, c, 40), 'copper', 4); p.flat(p.rect(c + 1, 8, c + 2, 40), 'copper', 1)
    for k, y in enumerate((36, 31, 26, 21)): w = 7 - k; p.lay(p.ell(c + .5, y, w, 1.9), 'cloth_white', p.cylf(c - w, c + w), lo=1, hi=4); p.flat(p.ell(c + .5, y + 1, w, 1.4) & (p.yy > y + 1), 'cloth_white', 0)
    p.ball(p.ell(c + .5, 12, 4.4), 'copper', c - 1, 10, 5, 5, lo=1); [p.flat(p.line((c + (d_ > 0), 9), (c + (d_ > 0) + d_, y)), 'copper', 4 if d_ < 1 else 2) for d_, y in ((-9, 4), (0, 1), (9, 4), (-5, 2), (5, 2))]
    p.flat(p.curve((c + 9, 74), (c + 19, 88), (c + 22, f - 14), (c + 29, f - 1)), 'copper', 1); b = p.rrect(c - 24, 92, c - 13, 104, 1); p.flat(b, 'ui_paper', 3); p.flat(b & ~p.rrect(c - 23, 93, c - 14, 103, 1), 'ui_paper', 0); p.flat(p.line((c - 18, 94), (c - 21, 98), (c - 17, 98), (c - 19, 101)), 'cloth_red', 2)
    p.shadow(c, f + 1, 27, 3.4)


@pad('wb_jars', 66, 48, foot=[3, 1], lights=[['crystal', 32, 26, 1.1]])
def _(p):
    """The shelf of full jars: last week's storm, corked. One is missing."""
    f = p.h - 4; p.flat(p.rect(5, 6, 61, f - 3), 'wood_dark', 0)
    for y in (24, 41): p.flat(p.rect(3, y, 63, y + 3), 'wood', 3); p.flat(p.rect(3, y, 63, y + 1), 'wood', 4); p.flat(p.rect(3, y + 2, 63, y + 3), 'wood', 1)
    p.flat(p.rect(3, 3, 63, 7), 'wood', 4); p.flat(p.rect(3, 5, 63, 7), 'wood', 2)
    for x in (3, 60): p.flat(p.rect(x, 3, x + 3, f + 1), 'wood', 3); p.flat(p.rect(x + 2, 3, x + 3, f + 1), 'wood', 1)
    R_ = ('magic_blue', 'magic_blue', 'magic_violet', 'magic_blue', 'magic_teal', 'magic_blue', 'magic_violet', 'magic_blue', 'magic_blue', 'magic_blue')
    for j, y in enumerate((24, 41)):
        for i in range(5):
            if (i, j) == (3, 1): p.flat(p.ell(45, 40.4, 4, 1) & (p.yy < 41), 'wood_dark', 2); continue
            glowjar(p, 8 + i * 11, y, R_[i + j * 5], i + j)
    p.shadow(33, f + 1, 29, 2)


@pad('wb_empties', 32, 28, foot=[1, 1])
def _(p):
    """A crate of empty jars, waiting for weather."""
    f = p.h - 4; [glowjar(p, x, y, 'ice', 0, 7, 9, False) for x, y in ((5, 15), (13, 15), (21, 15), (9, 18), (17, 18))]
    p.lay(p.rect(3, 14, 29, f + 1), 'wood', .85 - (p.xx - 3) * .016, lo=2, hi=4); [p.flat(p.rect(3, y, 29, y + 1), 'wood', 1) for y in (17, 21)]; [p.flat(p.rect(x, 14, x + 2, f + 1), 'wood', s) for x, s in ((3, 4), (27, 2))]; p.shadow(16, f + 1, 14, 2)


@pad('wb_scorch', 72, 46, lies=True)
def _(p):
    """Where it came down before there was a mast: a burn in the shape of a fern."""
    r = random.Random(12); cx, cy = 36, 23
    def grow_(x, y, a, l, d):
        for k in range(int(l)):
            a += r.uniform(-.24, .24); x += math.cos(a); y += math.sin(a) * .66
            if not (2 < x < 70 and 2 < y < 44): return
            (p.flat(p.rect(int(x), int(y), int(x) + (2 if d > 1 else 1), int(y) + 1), 'soil', 0 if d > 1 else 1, line=False))
            if d and r.random() < .20: grow_(x, y, a + r.choice([-1, 1]) * r.uniform(.5, .9), l * r.uniform(.35, .6), d - 1)
    for k in range(9): grow_(cx, cy, k * 6.283 / 9 + r.uniform(-.2, .2), r.uniform(18, 30), 2)
    q = p.ell(cx, cy, 7, 4.4); p.flat(q, 'coal', 1, line=False); p.flat(p.ell(cx - 1, cy - 1, 4, 2.2), 'coal', 2, line=False); [p.px(x, y, 'ember', 2) for x, y in ((33, 24), (34, 24), (39, 22), (37, 25))]; p.glaze(p.ell(cx, cy, 14, 9), 'shadow', 0)


# ------------------------------------------------------------------ the harp
@pad('wb_harp', 104, 102, foot=[5, 1])
def _(p):
    """Two tusks taller than a house, a carved bar across them, nine strings: the wind plays it."""
    f = p.h - 4; c = 52; sh = []
    for sg in (-1, 1):
        m = p.stroke([(c + sg * 26, f - 2), (c + sg * 38, f - 24), (c + sg * 43, f - 50), (c + sg * 36, f - 74), (c + sg * 17, f - 91)], 5.6, 1.9); sh.append(m)
        p.lay(m, 'fur_cream', p.tubef(m, 2.6), lo=1, hi=4)
        for k, y in enumerate((f - 18, f - 26, f - 34)): p.flat(m & (np.abs(p.yy - y - (p.xx - c) * sg * .12) < 1.6), 'cloth_red' if k % 2 == 0 else 'gold', 2 if k % 2 == 0 else 3); p.step(m & (np.abs(p.yy - y - (p.xx - c) * sg * .12) < 1.6) & (p.xx > c + sg * 40), -1)
        for y in (f - 44, f - 66): p.flat(m & (np.abs(p.yy - y) < .6), 'fur_cream', 1)
    bar = p.stroke([(c - 42, f - 66), (c - 20, f - 70), (c, f - 71), (c + 20, f - 70), (c + 42, f - 66)], 2.9); p.cast(bar, 1, 2); p.lay(bar, 'wood', p.tubef(bar, 2.4), lo=1, hi=4); p.seam(bar, 'wood', 0)
    for k, x in enumerate(range(c - 24, c + 25, 6)):                  # the strings, and the pegs they are wound on
        p.flat(p.rect(x, f - 68, x + 1, f - 13), 'gold', 5 if k % 2 == 0 else 4, line=False); p.flat(p.rect(x - 1, f - 73, x + 2, f - 69), 'gold', 3); p.px(x - 1, f - 73, 'gold', 5)
    base = p.rrect(c - 31, f - 13, c + 31, f + 1, 4); p.cyl(base, 'wood', c - 40, c + 40, lo=1, hi=4); p.lay(base & (p.yy < f - 9), 'wood', .9, lo=4, hi=4); p.flat(p.line((c - 29, f - 9), (c + 29, f - 9)), 'wood', 1); p.flat(p.line((c - 29, f - 2), (c + 29, f - 2)) & base, 'wood', 1)
    for x in (c - 18, c, c + 18): p.flat(p.ell(x + .5, f - 5, 4.4, 2.4), 'ink', 1); p.flat(p.ell(x + .5, f - 5, 4.4, 2.4) & ~p.ell(x + .5, f - 5.6, 4.4, 2.4), 'wood', 4)
    for sg in (-1, 1):                                                # bells, and strips of cloth that stream with the wind
        x, y = c + sg * 41, f - 63; p.flat(p.rect(x, y, x + 1, y + 6), 'straw', 1); p.ball(p.poly([(x - 2, y + 11), (x - 1, y + 6), (x + 2, y + 6), (x + 3, y + 11)]), 'brass', x - 1, y + 6, 4, 6, lo=2); p.px(x, y + 12, 'brass', 1)
    p.bank('grass_steppe', c - 32, f + 1, 11, 4, lo=2, hi=5); p.bank('grass_steppe', c + 33, f + 1, 11, 4, lo=2, hi=5)
    for x in (c - 38, c - 27, c + 28, c + 40): p.tuft(x, f, h=8)
    p.shadow(c, f + 1, 42, 3.4)
def stream(p, x, y, l, r, ph, h=4, a=2.8, w=.36):
    """A strip of cloth fast at x, y, streaming to the right: all the one way, the wind's. ph: how far the wave has run."""
    m = p.none()
    for i in range(l): b = y + min(1., i / 7) * a * math.sin(i * w - ph) + i * .12; m |= p.rect(int(x + i), int(b), int(x + i) + 1, int(b) + (h if i < l * .6 else h - 1 if i < l - 3 else max(1, h - 2)))
    p.lay(m, r, .5 + .45 * np.cos((p.xx - x) * w - ph), lo=2, hi=3, clean=0); return m
@part('wb_harp', 20, 10, 84, 18, 8, .1)
def _(p, k): f = p.h - 4; c = 52; ph = k / 8 * 2 * math.pi; stream(p, c - 29, f - 80, 26, 'cloth_red', ph); stream(p, c + 27, f - 80, 23, 'cloth_blue', ph + 1.1)


# ------------------------------------------------------------------ the grass loom
@vox('wb_felttent', 5, 4, 66, foot=[5, 3], lights=[['candle', 41, 78, 1.2]])
def _(v):
    """A round tent of white felt, blue thread round it, its door flap tied back."""
    cx, cy = 40, 31
    v.cyl(cx, cy, 32, 0, 22, ('cloth_white', 3), ry=25)
    for k in range(17): v.cyl(cx, cy, max(1., 32.6 - k * 1.72), 22 + k, 23 + k, ('cloth_white', 4) if k % 6 != 5 else ('cloth_white', 2), ry=max(1., 25.4 - k * 1.33))
    v.cyl(cx, cy, 32.5, 15, 20, ('cloth_blue', 3), ry=25.5); v.cyl(cx, cy, 32.6, 17, 18, ('cloth_yellow', 3), ry=25.6); v.cyl(cx, cy, 32.4, 3, 5, ('straw', 2), ry=25.4); v.cyl(cx, cy, 6.4, 38, 41, ('wood', 3), ry=5); v.cyl(cx, cy, 4.6, 41, 43, ('wood', 4), ry=3.8)
    v.box(32, 52, 0, 48, 58, 19, ('wood', 3)); v.box(34, 56, 0, 46, 58, 17, ('ember', 1), glow=True); v.box(35, 57, 8, 45, 58, 17, ('fire', 2), glow=True); v.box(38, 57, 0, 42, 58, 8, ('ink', 1), flat=True)
    for k in range(5): v.box(46 + k, 57 - k // 2, 1, 48 + k, 60 - k // 2, 18 - k * 2, ('cloth_white', 3 - k % 2))
    v.box(33, 58, 0, 47, 63, 1, ('cloth_red', 3)); v.cyl(66, 24, 2.2, 20, 38, ('iron', 3)); v.cyl(66, 24, 3, 37, 39, ('iron', 2))


def _woven(p, x, y, x0, x1):
    """One stitch of the steppe: the color of the cloth at x, y (y down from the loom), or None for the plain ground of it."""
    u = x - x0; w = x1 - x0
    if u < 3 or u >= w - 3: return ('cloth_red', 2) if (y // 3) % 2 else ('cloth_yellow', 3)
    if u in (4, w - 5): return ('grass_meadow', 1)
    return None


@pad('wb_loom', 132, 96, foot=[8, 1])
def _(p):
    """A loom as wide as a house, strung with grass. What comes off it is the steppe."""
    f = p.h - 4; x0, x1 = 22, 110
    for x in range(x0, x1, 2): p.flat(p.rect(x, 22, x + 1, f - 22), 'straw' if x % 4 else 'grass_meadow', 3 if x % 4 else 5)                                   # the warp
    c = p.rect(x0, f - 34, x1, f - 2)
    for y in range(int(f - 34), int(f - 2)):
        for x in range(x0, x1):
            k = _woven(p, x, y, x0, x1); q = k or ('grass_meadow', 4 + ((x // 2 + y) % 3 == 0) - ((x // 2 + y) % 5 == 0)); p.r[y, x] = RNAMES_.index(q[0]); p.s[y, x] = q[1]; p.a[y, x] = 255
    for i, x in enumerate(range(x0 + 12, x1 - 6, 13)): q = ('petal_red', 'petal_white', 'petal_yellow', 'petal_blue')[i % 4]; [p.flat(p.rect(x + a, f - 18 + b, x + a + 2, f - 16 + b), q, 3) for a, b in ((0, -3), (0, 3), (-3, 0), (3, 0))]; p.flat(p.rect(x, f - 18, x + 2, f - 16), 'petal_yellow' if q != 'petal_yellow' else 'cloth_orange', 3)
    for i, x in enumerate(range(x0 + 5, x1 - 6, 6)): p.flat(p.line((x, f - 29), (x + 3, f - 26), (x + 6, f - 29)), 'grass_meadow', 2)
    e = p.rect(x0, f - 36, x1, f - 34); [p.flat(p.line((x, f - 34), (x + (x % 3) - 1, f - 37 - x % 4)), 'grass_meadow', 5) for x in range(x0 + 1, x1, 3)]            # the blades she has not beaten down yet
    for x in (12, 114): m = p.rect(x, 10, x + 7, f + 1); p.seam(m, 'wood', 0); p.cyl(m, 'wood', x, x + 7, lo=1, hi=4); p.ball(p.ell(x + 3.5, 8, 4.4, 3.4), 'wood', x + 2, 6, 5, 4, lo=2, hi=4); [p.flat(p.rect(x, y, x + 7, y + 2), 'cloth_red' if y != 40 else 'cloth_yellow', 2 if y != 40 else 3) for y in (34, 40, 46)]
    for y, t in ((16, 6), (42, 3), (50, 3)): m = p.rect(8 if t == 6 else 16, y, 125 if t == 6 else 117, y + t); p.cast(m, 0, 2); p.seam(m, 'wood', 0); p.lay(m, 'wood', .95 - (p.yy - y) / (t + 2), lo=1, hi=5)
    for i, x in enumerate(range(26, 108, 12)): m = p.rrect(x, 11, x + 7, 16, 1); r_ = ('grass_meadow', 'wheat', 'cloth_red', 'grass_meadow', 'petal_blue', 'wheat', 'grass_meadow')[i % 7]; p.seam(m, r_, 0); p.flat(m, r_, 4 if r_ != 'cloth_red' else 3); p.flat(p.rect(x, 14, x + 7, 16), r_, 2)      # spools
    m = p.poly([(72, 53), (90, 53), (94, 56), (90, 59), (72, 59), (68, 56)]); p.seam(m, 'wood_light', 0); p.lay(m, 'wood_light', .8, lo=2, hi=4); p.flat(p.rect(76, 55, 86, 57), 'grass_meadow', 5); p.shadow(15, f + 1, 8, 2); p.shadow(117, f + 1, 8, 2)


RNAMES_ = list(RAMPS)


@pad('wb_weave', 150, 110, lies=True)
def _(p):
    """The finished end of it: cloth where it leaves the loom, grass by the time it reaches your feet."""
    x0, x1 = 31, 119; n = p.field(11, 5, 3); s = p.soft(4, 5); r = p.rng; y_, x_ = np.mgrid[0:p.h, 0:p.w]; t = y_ / p.h; grow_ = 26 * t ** 1.6; body = (x_ > x0 - grow_ - 3 * (s - .5) * t * 6) & (x_ < x1 + grow_ + 3 * (s - .5) * t * 6) & (t + (s - .5) * .30 + n * .06 < .97)
    p.lay(body, 'grass_meadow', .52 + .22 * (s - .5) + .10 * n * (t > .3), lo=2, hi=6, clean=5)
    for y in range(p.h):
        for x in range(p.w):
            if not body[y, x]: continue
            q = 1 - t[y, x] * 2.1 + (s[y, x] - .5) * .5                   # how much of it is still cloth
            if q <= 0: continue
            k = _woven(p, x, y, x0, x1) if x0 <= x < x1 else None
            if k and (q > .35 or (x + y * 3) % 5 < 2): p.r[y, x] = RNAMES_.index(k[0]); p.s[y, x] = k[1]
            elif q > .30 and x0 <= x < x1: p.s[y, x] = 4 + ((x // 2 + y) % 3 == 0) - ((x // 2 + y) % 5 == 0)
    for j, y in enumerate(range(8, p.h - 6, 15)):                        # the flowers: in rows at first, then wherever they like
        for i in range(6):
            loose = min(1., max(0., (y - 14) / 52)); x = x0 + 13 + i * 13 + (j % 2) * 6 - 3; x += r.uniform(-16, 16) * loose; yy = y + r.uniform(-7, 7) * loose; c = ('petal_red', 'petal_white', 'petal_yellow', 'petal_blue')[(i + j) % 4]; x, yy = int(x), int(yy)
            if not (0 <= yy < p.h and 0 <= x < p.w and body[yy, x]): continue
            if loose < .3: [p.flat(p.rect(x + a, yy + b, x + a + 2, yy + b + 2), c, 3) for a, b in ((0, -3), (0, 3), (-3, 0), (3, 0))]; p.flat(p.rect(x, yy, x + 2, yy + 2), 'petal_yellow' if c != 'petal_yellow' else 'cloth_orange', 3)
            else: [p.px(x + a, yy + b, c, 3 if a + b < 1 else 2) for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1))]; p.px(x, yy, 'petal_yellow', 3); p.px(x, yy + 2, 'leaf', 2); p.px(x, yy + 3, 'leaf', 2)
    for k in range(120):                                              # and blades, more and more of them
        x, y = r.randrange(4, p.w - 4), r.randrange(30, p.h - 3)
        if body[y, x] and r.random() < t[y, x] * 1.4: p.flat(p.line((x, y), (x + r.choice([-1, 0, 1]), y - r.choice([2, 3, 4]))), 'grass_meadow', r.choice([2, 5, 6, 6]))
    e = body & ~p.move(body, 0, -1) & (t > .5); p.flat(e & (n > -.4), 'grass_meadow', 2); p.noline[:] = True


@pad('wb_grasshanks', 46, 34, foot=[2, 1])
def _(p):
    """Her wool: hanks of long grass, a bowl of petals, a pair of shears."""
    f = p.h - 4
    for x, y, c in ((5, f - 15, 'wheat'), (16, f - 17, 'grass_meadow'), (28, f - 15, 'wheat')): m = p.rrect(x, y, x + 12, y + 15, 3); p.seam(m, c, 0); p.lay(m, c, .85 - (p.xx - x) / 16, lo=2, hi=5); [p.flat(p.line((x + a, y + 2), (x + a - 1, y + 13)) & m, c, 2) for a in (3, 6, 9)]; p.flat(p.rect(x, y + 6, x + 12, y + 8), 'cloth_red', 2)
    o = p.ell(35, f - 3, 8, 5) & (p.yy > f - 5) & (p.yy < f + 1); p.seam(o, 'clay', 0); p.cyl(o, 'clay', 27, 43, lo=1, hi=4); p.flat(p.ell(35, f - 5, 8, 2.4), 'clay', 4); [p.flat(p.ell(x, y, 1.6, 1.2), c, 3) for x, y, c in ((31, f - 6, 'petal_red'), (34, f - 5, 'petal_white'), (37, f - 6, 'petal_blue'), (40, f - 5, 'petal_yellow'), (35, f - 7, 'petal_red'))]; p.shadow(23, f + 1, 20, 2)


# ------------------------------------------------------------------ the land ship
@pad('wb_landship', 124, 112, foot=[6, 1])
def _(p):
    """A boat on wheels with a sail the size of a house. One wheel found a hole in the ground."""
    f = p.h - 4; T = lambda x, y: (x + (f - y) * .06, y + (x - 60) * .055)      # she lists a little, down by the bow
    P_ = lambda *q: p.poly([T(x, y) for x, y in q])
    # the mast and the sail, full of wind
    m = p.stroke([T(52, f - 30), T(52, f - 104)], 2.2, 1.4); p.cyl(m, 'wood', 52, 60, lo=1, hi=4)
    sail = p.blob([T(50, f - 98), T(66, f - 96), T(92, f - 82), T(108, f - 58), T(106, f - 40), T(84, f - 36), T(56, f - 40), T(60, f - 66)], 2); q = p.ballf(66, f - 82, 58, 56, .3); p.lay(sail, 'cloth_white', q, lo=1, hi=3)
    st = np.floor((p.xx * .34 + p.yy * .94 + 9 * ((p.xx - 80) / 40) ** 2) / 9) % 2 == 0; p.lay(sail & st, 'cloth_orange', q, lo=1, hi=3)
    for pts in ([T(62, f - 88), T(74, f - 72), T(72, f - 42)], [T(82, f - 86), T(94, f - 66), T(92, f - 40)]): p.step(p.curve(*[tuple(map(int, t)) for t in pts]) & sail, -1, lo=1)
    for x, y, w, h, c in ((74, f - 66, 9, 8, 'cloth_blue'), (92, f - 54, 7, 7, 'cloth_green')): a = p.rect(x, y, x + w, y + h); p.flat(a, c, 3); p.flat(a & ~p.rect(x + 1, y + 1, x + w - 1, y + h - 1), c, 1)
    p.flat(p.line(*[tuple(map(int, T(*t))) for t in ((104, f - 42), (112, f - 24))]) | p.line(*[tuple(map(int, T(*t))) for t in ((52, f - 100), (12, f - 34))]) | p.line(*[tuple(map(int, T(*t))) for t in ((52, f - 90), (24, f - 32))]), 'straw', 1)
    # the wheels on the far side, then the hull
    for x, y in ((38, f - 7), (88, f - 5)): p.flat(p.ell(x, y, 7, 7), 'bark_dark', 1)
    hull = p.blob([T(8, f - 40), T(12, f - 34), T(60, f - 30), T(104, f - 34), T(120, f - 42), T(112, f - 24), T(98, f - 13), T(28, f - 12), T(14, f - 22)], 1); p.lay(hull, 'wood', .86 - (p.yy - (f - 36)) / 40 - (p.xx - 60) * .0016, lo=1, hi=4, cuts=[.2, .46, .7])
    deck = p.poly([T(10, f - 37), T(20, f - 40), T(60, f - 37), T(104, f - 41), T(118, f - 42), T(104, f - 34), T(60, f - 30), T(14, f - 33)]); p.flat(deck, 'wood_dark', 1); p.flat(p.poly([T(12, f - 36), T(60, f - 32), T(104, f - 36), T(118, f - 42), T(118, f - 39), T(104, f - 32), T(60, f - 28.4), T(12, f - 32)]) & (hull | deck), 'cloth_teal', 3); p.flat(p.poly([T(12, f - 33.6), T(60, f - 29.6), T(104, f - 33), T(104, f - 32), T(60, f - 28.4), T(12, f - 32)]) & hull, 'cloth_teal', 1)
    for k in (0, 1): p.flat(p.line(*[tuple(map(int, T(*t))) for t in ((14 + k * 6, f - 26 + k * 6), (60, f - 23 + k * 6), (108 - k * 6, f - 26 + k * 6))]) & hull, 'wood', 1)
    for x, k in ((34, 0), (70, 1), (94, 0), (50, 1)): a, b = T(x, f - 27 + k * 6); p.flat(p.rect(int(a), int(b), int(a) + 1, int(b) + 6) & hull, 'wood', 1)
    a, b = T(105, f - 29); p.flat(p.ell(a, b, 2.4), 'gold', 3); p.flat(p.ell(a, b, 1.2), 'ink', 1)      # her name plate, too worn to read
    c0 = p.rrect(*[int(t) for t in (*T(20, f - 48), *T(38, f - 38))], 1); p.lay(c0, 'wood_light', .8 - (p.xx - 22) * .02, lo=1, hi=3); p.flat(c0 & (p.yy < T(20, f - 48)[1] + 3), 'cloth_red', 2); a, b = T(28, f - 43); p.flat(p.rect(int(a), int(b), int(a) + 4, int(b) + 3), 'ink', 1)      # the cabin
    for x, r, g in ((30, 9.4, 0), (66, 9.4, 1), (98, 8.6, 2)):            # the wheels on this side: the one at the bow is in the hole, and its rim is cracked
        cx, cy = x + .5, f - r + (4 if g == 2 else .4); W = p.ell(cx, cy, r); p.cast(W, 2, 2); p.flat(W, 'iron', 3); p.flat(W & (p.xx + p.yy > cx + cy + 3), 'iron', 2); p.flat(p.ell(cx, cy, r - 1.8), 'wood', 3); p.flat(p.ell(cx, cy, r - 3.2), 'bark_dark', 1)
        for k in range(8): t = k * math.pi / 4 + .2 + g; p.flat(p.line((int(cx), int(cy)), (int(cx + math.cos(t) * (r - 2)), int(cy + math.sin(t) * (r - 2)))) & p.ell(cx, cy, r - 1.4), 'wood', 4 if math.sin(t) < .2 else 2)
        p.flat(p.ell(cx, cy, 2.2), 'iron', 4); p.flat(p.ell(cx + .6, cy + .6, 1.1), 'iron', 1); e = p.grow(W) & ~W; p.flat(e & p.on, 'iron', 0)
    p.flat(p.line((91, f - 8), (94, f - 6), (93, f - 3)), 'ink', 1); p.clear((p.yy > f + 1)); h = p.ell(99, f + .5, 14, 3.2) & (p.yy > f - 2); p.flat(h & (p.yy < f + 1), 'soil', 1); [p.ball(p.ell(x, f - 1, r_, r_ * .8) & (p.yy < f + 1), 'soil', x - 1, f - 3, r_ + 1, r_ + 1, lo=2, hi=5) for x, r_ in ((112, 4), (118, 2.6), (84, 2.6))]
    p.shadow(60, f + 1, 52, 3.2)
@part('wb_landship', 54, 0, 34, 20, 8, .1)
def _(p, k):                                                           # her flag, the way the sail is blown
    ph = k / 8 * 2 * math.pi; m = p.none()
    for i in range(20): b = 5 + min(1., i / 6) * 1.7 * math.sin(i * .44 - ph) - i * .05; h = 7.6 - i * .2; m |= p.rect(59 + i, int(b), 60 + i, int(b + h)) & ~((p.xx > 74) & (np.abs(p.yy - b - h / 2) < (i - 14) * .42))
    p.lay(m, 'cloth_red', .5 + .42 * np.cos((p.xx - 59) * .44 - ph), lo=1, hi=3, clean=0)


# ------------------------------------------------------------------ the chalk horse
@pad('wb_chalkhorse', 150, 78, lies=True)
def _(p):
    """A horse cut into the turf, down to the chalk, long before anybody wrote anything down. It has five legs."""
    S = p.none()
    S |= p.stroke([(8, 26), (22, 18), (44, 20), (66, 30), (90, 30), (108, 22), (118, 12)], 1.8, 5.2)                       # tail, back and neck in one sweep
    S |= p.stroke([(46, 21), (66, 31), (88, 31)], 4.6, 5.6)
    S |= p.stroke([(118, 12), (128, 12), (138, 19)], 5., 2.2) | p.stroke([(138, 20), (143, 21)], 1.8, 1.2) | p.stroke([(134, 24), (140, 25)], 1.4)     # the head, and its beak of a mouth
    S |= p.stroke([(117, 8), (113, 2)], 1.6, 1.) | p.stroke([(122, 7), (120, 1)], 1.6, 1.)
    S |= p.stroke([(92, 36), (112, 40), (124, 52), (138, 54)], 3.4, 1.4)                                                    # legs: two in front, one that starts nowhere, two behind
    S |= p.stroke([(84, 42), (92, 56), (104, 66), (116, 66)], 3., 1.4) | p.stroke([(68, 44), (70, 58), (62, 70), (72, 73)], 2.8, 1.3)
    S |= p.stroke([(50, 32), (38, 44), (40, 58), (28, 66)], 3.4, 1.4) | p.stroke([(40, 30), (24, 38), (16, 50), (4, 52)], 3.2, 1.3)
    e = p.ell(126, 14, 1.8); S &= ~p.ell(126, 14, 2.6); S |= p.ell(126, 14, 1.)
    n = p.field(4, 4, 2); S |= p.grow(S) & (n > .72); edge = p.grow(S) & ~S
    p.flat(edge, 'grass_steppe', 1, line=False); p.lay(S, 'salt', .62 + .3 * p.field(9, 5, 3), lo=2, hi=4, cuts=[.40, .86], clean=8); p.noline[:] = True
    p.flat(S & (p.move(edge, 0, 1) | p.move(edge, 1, 0)), 'salt', 1, line=False); p.flat(p.move(S, 0, 1) & ~S, 'grass_steppe', 5, line=False)      # the lip of the turf shades the chalk; the near lip catches the light


@vox('wb_chalkpail', 1, 1, 22)
def _(v):
    """A pail of fresh chalk, and a brush as old as the arm that swings it."""
    v.cyl(8, 9, 5, 0, 8, ('wood', 3), taper=-.15); v.cyl(8, 9, 5.2, 2, 3, ('iron', 3)); v.cyl(8, 9, 4.4, 7, 8, ('salt', 3)); v.ell(8, 9, 8, 3.6, 3.2, 2.4, ('salt', 4)); v.rod((13, 13, 0), (11, 8, 20), .8, ('wood_light', 3)); v.box(10, 11, 0, 16, 15, 3, ('wood', 2)); v.box(10, 11, 0, 16, 15, 1, ('straw', 3))


# ------------------------------------------------------------------ the footprint
@pad('wb_footprint', 128, 84, foot=[7, 4], sunk=True)
def _(p):
    """A bare foot forty feet long came down here once. It has rained since: a pond in the shape of it, a pool for each toe."""
    f = p.h - 4; sole = p.blob([(7, 54), (9, 38), (22, 32), (36, 36), (50, 45), (62, 41), (72, 26), (86, 23), (95, 34), (97, 50), (92, 66), (76, 73), (56, 70), (40, 72), (20, 72), (9, 66)], 2)
    toes = [p.ell(108, 23, 10, 9.4, -.25), p.ell(115, 40, 7, 6.6), p.ell(114, 54, 6.4, 6), p.ell(109, 66, 5.8, 5.2), p.ell(100, 75, 5, 4.2)]; A = sole.copy(); small = p.none()
    for t in toes: A |= t
    for t in toes[1:]: small |= t
    lip = p.grow(A, 3) & ~A; n = p.field(3, 4, 2); lip |= p.grow(A, 5) & ~A & (n > .3); p.lay(lip, 'soil', .62 - .3 * (p.yy > 50) + .1 * n, lo=3, hi=6, clean=5)
    p.lay(A, 'soil', .3, lo=1, hi=3); deep = lambda n: (A & ~small & p.move(A & ~small, 0, n)) | (small & p.move(small, 0, max(1, n // 2)));  bank = A & ~deep(6); p.lay(bank, 'soil', .7 - .02 * p.yy + .1 * n, lo=1, hi=3); p.flat(bank & ~p.move(A, 0, 1), 'soil', 5)      # the far bank, down to the water
    w = deep(6) & p.move(A, 1, 0); d = ndimage.distance_transform_edt(w); p.lay(w, 'water_teal', 1 - d / 13., lo=2, hi=5, cuts=[.22, .55, .86], clean=8)
    p.flat(w & ~p.move(w, 0, 1), 'water_teal', 1); p.flat(w & ~p.move(w, 0, -1), 'water_teal', 7)
    for x, y, l in ((20, 46, 9), (34, 58, 7), (62, 42, 12), (72, 58, 6), (48, 50, 5), (104, 27, 6), (112, 42, 5), (111, 56, 5), (84, 40, 7)): p.flat(p.rect(x, y, x + l, y + 1) & w, 'water_teal', 7); p.flat(p.rect(x + 2, y + 2, x + l - 2, y + 3) & w, 'water_teal', 5)
    # a toy boat out on the heel, two ducks in the arch, one small duck in the smallest toe there is room for
    b = Pad(18, 18); b.flat(b.poly([(2, 12), (16, 12), (13, 16), (5, 16)]), 'cloth_red', 2); b.flat(b.rect(2, 12, 16, 13), 'cloth_red', 3); b.flat(b.rect(8, 2, 9, 12), 'wood', 2); b.flat(b.poly([(9, 2), (15, 11), (9, 11)]), 'cloth_white', 3); b.flat(b.poly([(7, 4), (7, 11), (3, 11)]), 'cloth_white', 2); b.ink(); p.stick(b, 22, 38); p.flat(p.rect(22, 55, 40, 56) & w, 'water_teal', 7)
    def duck(x, y, flip, small=False):
        k = Pad(14, 12)
        if small: k.ball(k.ell(6, 8, 3.4, 2.4), 'petal_yellow', 5, 7, 4, 3, lo=2); k.flat(k.ell(8.5, 5, 1.8), 'petal_yellow', 3); k.px(9, 4, 'ink', 0); k.px(11, 5, 'cloth_orange', 2)
        else: k.ball(k.ell(6, 8, 5, 3), 'cloth_white', 4, 6, 6, 4, lo=1); k.flat(k.poly([(0, 5), (3, 6), (2, 8)]), 'cloth_white', 2); k.flat(k.ell(10, 4.5, 2.4), 'leaf_dark', 3); k.flat(k.rect(8, 6, 11, 7), 'cloth_white', 4); k.px(10, 4, 'ink', 0); k.flat(k.rect(12, 5, 14, 6), 'cloth_yellow', 2); k.flat(k.rect(4, 7, 8, 8), 'bark', 3)
        k.ink(); p.stick(k, x, y, flip); p.flat(p.rect(x + 1, y + 11, x + 12, y + 12) & w, 'water_teal', 7)
    duck(66, 44, False); duck(82, 50, True); duck(101, 14, True, True)
    for x, y in ((14, 42), (46, 46), (30, 74), (66, 74), (90, 31)):                                             # reeds, where the bank is low
        for k in range(4): a = x + k * 2; l = 9 + (k * 5 + x) % 5; p.flat(p.line((a, y), (a + (k > 1), y - l)), 'reed', 1 + k % 3); (p.flat(p.rect(a + (k > 1), y - l - 3, a + 1 + (k > 1), y - l + 1), 'bark', 2) if k % 2 == 0 else None)
    p.noline |= lip


# ------------------------------------------------------------------ the gopher
def mound(p, cx, f, rx, ry, seed=1):
    m = p.ell(cx, f + 1, rx, ry) & (p.yy < f + 1); p.lay(m, 'grass_meadow', p.ballf(cx - rx * .3, f - ry * .6, rx * 1.3, ry * 1.2, .28) + .05 * p.field(seed, 4, 2), lo=2, hi=6, clean=6); return m


def gopher(p, y=0, shut=False):
    """Somebody in a top hat, as far out of the hole as y says (0: all the way)."""
    f = p.h - 4 + y; b = p.rrect(13, f - 23, 22, f - 10, 4); p.lay(b, 'fur_fox', p.ballf(15, f - 20, 7, 11), lo=2, hi=4); p.flat(p.ell(17.5, f - 13, 2.6, 2.6), 'fur_cream', 3); [p.px(x, f - 19, 'fur_fox' if shut else 'ink', 1 if shut else 0) for x in (15, 19)]; p.flat(p.rect(16, f - 18, 19, f - 16), 'fur_cream', 3); p.px(17, f - 18, 'ink', 1); p.flat(p.rect(17, f - 16, 18, f - 14), 'cloth_white', 4); p.px(13, f - 22, 'fur_fox', 2); p.px(21, f - 22, 'fur_fox', 2)
    p.flat(p.rrect(14, f - 28, 21, f - 23, 1), 'cloth_black', 2); p.flat(p.rect(12, f - 23, 23, f - 22), 'cloth_black', 3); p.flat(p.rect(14, f - 24, 21, f - 23), 'cloth_red', 2)


@pad('wb_gopher', 34, 36, foot=[1, 1])
def _(p):
    """A hole in the top of a mound. Somebody keeps coming up to see who is stamping about."""
    f = p.h - 4; mound(p, 17, f, 15, 13, 3); p.flat(p.ell(17, f - 11, 6.4, 2.4), 'soil', 0); p.flat(p.ell(17.5, f - 11, 6, 2) & (p.yy > f - 11), 'soil', 3); p.tuft(5, f, n=3, h=5); p.shadow(17, f + 1, 15, 2)
@part('wb_gopher', 0, 0, 34, 25, 6, [[0, 2.8], [1, .13], [0, 1.7], [2, .08], [3, .08], [4, .9], [5, 2.6], [4, 1.3], [3, .1], [2, .08]])
def _(p, k):
    f = p.h - 4
    if k < 5: gopher(p, (0, 0, 6, 11, 16)[k], k == 1)
    p.clear((p.yy > f - 11) | ((p.yy > f - 12) & ~p.ell(17.5, f - 11, 6, 2)))


# ------------------------------------------------------------------ the cloud herd
def fluff(p, puffs, cx, cy, ramp='snow', lo=3, hi=7, line=2, base=0.):
    """A small cloud: round puffs on a flat belly. puffs: (x, y, radius across, radius down), the middle at cx, cy."""
    m = p.none()
    for x, y, a, b in puffs: m |= p.ell(cx + x, cy + y, a, b)
    bot = max(y + b for x, y, a, b in puffs); m &= p.yy < cy + bot - 1.5; p.seam(m, ramp, line); w = max(abs(x) + a for x, y, a, b in puffs); top = min(y - b for x, y, a, b in puffs)
    L = np.zeros((p.h, p.w))
    for x, y, a, b in puffs: e = p.ell(cx + x, cy + y, a, b); L = np.where(e, np.maximum(L, p.ballf(cx + x - a * .3, cy + y - b * .35, a * 1.3, b * 1.3, .2)), L)
    p.lay(m, ramp, L * .72 + .26 - (p.yy - cy - top) / (bot - top) * .30 + base, lo=lo, hi=hi, clean=8); return m


def collar(p, x, y, w=7, ramp='cloth_red'):
    """A ribbon round the front of it, and a bell: they are easily lost."""
    b = p.curve((x - w, y - 2), (x, y + 1), (x + w, y - 2)); b = (b | p.move(b, 0, 1)) & p.on; p.flat(b, ramp, 2); p.flat(b & ~p.move(b, 0, 1), ramp, 3); g = p.poly([(x - 2, y + 6), (x - 1.4, y + 2), (x + 2.4, y + 2), (x + 3, y + 6)]); p.seam(g, 'gold', 0); p.flat(g, 'gold', 4); p.flat(g & (p.xx > x + 1), 'gold', 2); p.px(x, y + 6, 'gold', 1)


def cloud(name, w, h, puffs, ribbon, dark=False, when=((0, .5), (1, .3), (2, .3), (3, .6), (2, .3), (1, .3)), **q):
    """One of the herd. Only its shadow is on the ground; it hangs a hand over it, up and down a little. ribbon: (x, y, width, ramp) from its middle."""
    @pad(name, w, h, foot=[2, 1], **q)
    def _(p): e = max(abs(x) + a for x, y, a, b in puffs); f = p.h - 4; p.glaze(p.ell(w / 2, f - 4, e * .86, 4.6), 'shadow', 0); p.noline[:] = True
    @part(name, 0, 0, w, h - 4, 4, [list(k) for k in when])
    def _(p, k):
        cx, cy = w // 2, h // 2 - 3 - k
        fluff(p, puffs, cx, cy, *(('slate', 1, 4, 0, -.06) if dark else ()))
        if dark: bolt(p, [(cx + 4, cy + 11), (cx, cy + 16), (cx + 5, cy + 16), (cx + 1, cy + 23)], 'magic_blue', 3) if k in (1, 2) else None
        collar(p, cx + ribbon[0], cy + ribbon[1], *ribbon[2:])
cloud('wb_cloud_a', 64, 60, [(-17, 4, 11, 8), (-9, -6, 11, 10), (5, -9, 13, 12), (17, 0, 11, 9), (2, 4, 16, 8)], (-16, 4, 7, 'cloth_red'))                            # the old one: big, never in a hurry
cloud('wb_cloud_b', 52, 52, [(-12, 3, 9, 7), (-4, -5, 10, 9), (8, -2, 10, 9), (0, 4, 14, 6)], (10, 4, 6, 'cloth_blue'), when=((3, .4), (2, .3), (1, .3), (0, .5), (1, .3), (2, .3)))
cloud('wb_cloud_d', 68, 52, [(-21, 3, 9, 6), (-11, -2, 11, 9), (3, -5, 11, 10), (15, 0, 11, 8), (23, 4, 7, 5), (0, 4, 20, 6)], (-14, 5, 6, 'cloth_green'), when=((1, .3), (2, .3), (3, .6), (2, .3), (1, .3), (0, .5)))
cloud('wb_cloud_c', 40, 46, [(-7, 2, 7, 5), (1, -3, 8, 7), (8, 2, 6, 5)], (-6, 3, 5, 'cloth_yellow'), when=((0, .2), (1, .14), (2, .14), (3, .3), (2, .14), (1, .14)))      # the small one: he only drizzles
cloud('wb_cloud_dark', 60, 62, [(-15, 4, 11, 8), (-8, -5, 11, 10), (6, -8, 12, 11), (16, 1, 11, 9), (1, 4, 16, 8)], (-16, 4, 6, 'cloth_purple'), dark=True, when=((0, 1.6), (1, .1), (0, .1), (2, .12), (3, .9), (0, .4)), lights=[['crystal', 34, 46, .8]])      # and the one who rained on a wedding. He is not sorry


def hurdle(p, x0=4, x1=52, seed=1):
    """A length of woven fence, four stakes and the withies between."""
    f = p.h - 4
    for k, y in enumerate((f - 17, f - 11, f - 5)): q = p.path_([(x, int(round(y + 1.5 * math.sin((x - x0) * .21 + k * math.pi)))) for x in range(x0, x1)]); q = q | p.move(q, 0, 1) | p.move(q, 0, 2); p.seam(q, 'bark', 0); p.lay(q, 'bark_pale', p.tubef(q, 2.) - .06 * k, lo=1, hi=3)
    for x in np.linspace(x0 + 2, x1 - 3, 4): s = p.rect(int(x), f - 21, int(x) + 3, f + 1); p.seam(s, 'bark', 0); p.flat(s, 'bark', 4); p.flat(p.rect(int(x) + 2, f - 21, int(x) + 3, f + 1), 'bark', 2); p.px(int(x), f - 21, 'bark_pale', 4)


@pad('wb_hurdle', 56, 30, foot=[3, 1])
def _(p): hurdle(p); f = p.h - 4; [p.tuft(x, f, n=3, h=5) for x in (10, 38)]; p.shadow(28, f + 1, 24, 1.8)


@pad('wb_hurdle_crook', 56, 56, foot=[3, 1])
def _(p):
    """The same, and his crook leaning on it, with a hook wide enough for a cloud."""
    hurdle(p); f = p.h - 4; q = p.stroke([(40, f), (33, f - 36)], 1.4, 1.3, False); h = p.stroke([(33, f - 36), (30, f - 47), (18, f - 49), (13, f - 40), (18, f - 34)], 1.4, 1.2); m = q | h; p.seam(m, 'wood', 0); p.lay(m, 'wood_light', p.tubef(m), lo=1, hi=4); p.tuft(12, f, n=3, h=5); p.shadow(28, f + 1, 24, 1.8)


@pad('wb_raintrough', 56, 28, foot=[3, 1])
def _(p):
    """What the small one is good for: it is never empty."""
    f = p.h - 4
    for x in (10, 42): p.flat(p.poly([(x - 3, f + 1), (x, f - 5), (x + 4, f - 5), (x + 7, f + 1)]), 'wood', 1)
    b = p.poly([(3, f - 14), (53, f - 14), (48, f - 2), (8, f - 2)]); p.seam(b, 'wood', 0); p.lay(b, 'wood', .84 - (p.yy - f + 14) / 26 - (p.xx - 3) * .003, lo=1, hi=4); [p.flat(p.line((x, f - 14), (x + (28 - x) // 9, f - 2)) & b, 'wood', 1) for x in (18, 38)]; e = p.ell(28, f - 14, 25, 4); p.seam(e, 'wood', 0); p.flat(e, 'wood', 5); w = p.ell(28, f - 13.6, 22, 2.8); p.lay(w, 'water_teal', .9 - (p.xx - 6) / 60, lo=3, hi=6); [p.flat(p.rect(x, y, x + l, y + 1) & w, 'foam', 1) for x, y, l in ((14, f - 15, 6), (30, f - 13, 8))]; p.shadow(28, f + 1, 24, 1.8)


@pad('wb_puddle', 40, 16, lies=True)
def _(p): m = p.ell(20, 8, 17, 5.4) | p.ell(30, 10, 8, 3.4) | p.ell(9, 6, 7, 3); p.flat(p.grow(m), 'grass_steppe', 1, line=False); p.lay(m, 'water_teal', .8 - (p.yy - 3) / 16, lo=2, hi=5); [p.flat(p.rect(x, y, x + l, y + 1) & m, 'foam', 1, line=False) for x, y, l in ((10, 6, 6), (22, 9, 7))]; p.noline[:] = True


# ------------------------------------------------------------------ the weather committee
def turned(p, c, k):
    """A flat thing on a post at the column c, turned about it: k is how wide it looks, from 1 to -1 (looking the other way). It darkens as it comes round edge on."""
    q = Pad(p.w, p.h)
    for x in range(p.w):
        u = int(math.floor((x + .5 - c) / k + c))
        if 0 <= u < p.w: q.r[:, x], q.s[:, x], q.a[:, x] = p.r[:, u], p.s[:, u], p.a[:, u]
    if abs(k) < .5: q.step(q.on, -1)
    return q


TURNS = (1., .74, .32, -.32, -.74, -1.)                              # the pictures of one that turns; and three ways to go about it
def restless(a, b, r=0): w = [[0, a], [1, .08], [2, .07], [3, .07], [4, .09], [5, .3], [4, .12], [5, b], [4, .09], [3, .07], [2, .07], [1, .08], [0, .24], [1, .12]]; return [[5 - k if r else k, s] for k, s in w]


def topper(kind, k=1.):
    """What turns at the top of a weathervane, 34 x 24, its pivot at (17, 20), looking right."""
    p = Pad(34, 24)
    if kind == 'cock':
        b = p.blob([(6, 12), (12, 13), (18, 11), (23, 5), (27, 6), (26, 12), (22, 18), (14, 19), (9, 16)], 2); p.lay(b, 'copper', p.ballf(14, 8, 16, 12), lo=1, hi=4)
        for k in range(4): p.flat(p.curve((10, 13 + k), (5 - k, 9 - k), (2 + k * 2, 3 + k)), 'copper', 4 - k % 2 - (k > 2))
        p.flat(p.poly([(22, 5), (23, 1), (25, 3), (27, 1), (28, 5)]), 'cloth_red', 2); p.flat(p.poly([(27, 7), (31, 9), (27, 9)]), 'gold', 3); p.px(25, 7, 'ink', 0); p.flat(p.rect(26, 10, 27, 13), 'cloth_red', 2); p.flat(p.curve((12, 14), (17, 16), (21, 14)), 'copper', 1)
    elif kind == 'fish':
        b = p.ell(18, 11, 11, 5); p.lay(b, 'cloth_teal', p.ballf(15, 8, 12, 7), lo=1, hi=4); p.flat(p.poly([(8, 11), (1, 5), (3, 11), (1, 17)]), 'cloth_teal', 2); p.px(25, 9, 'ink', 0); p.flat(p.line((21, 7), (20, 11), (21, 15)), 'cloth_teal', 1); p.flat(p.poly([(13, 7), (18, 2), (20, 7)]), 'cloth_teal', 2); [p.px(x, y, 'cloth_teal', 1) for x, y in ((11, 11), (14, 10), (17, 12), (14, 13))]
    elif kind == 'pig':
        b = p.ell(16, 11, 9.4, 6); p.lay(b, 'iron', p.ballf(12, 7, 11, 8), lo=1, hi=4); p.lay(p.ell(25, 10, 4.4, 4), 'iron', .6, lo=3, hi=3); p.flat(p.rect(28, 9, 31, 13), 'iron', 4); p.px(26, 9, 'ink', 0); p.flat(p.poly([(21, 7), (23, 3), (25, 7)]), 'iron', 2); [p.flat(p.rect(x, 15, x + 3, 20), 'iron', 2) for x in (9, 14, 21)]; p.flat(p.curve((7, 9), (4, 7), (5, 5), (3, 4)), 'iron', 3)
    elif kind == 'hare':
        b = p.blob([(4, 14), (10, 8), (18, 8), (25, 6), (30, 8), (27, 12), (20, 14), (10, 16)], 2); p.lay(b, 'brass', p.ballf(12, 6, 18, 11), lo=1, hi=4); p.flat(p.line((24, 6), (17, 1)) | p.line((25, 6), (20, 1)), 'brass', 4); p.px(27, 8, 'ink', 0); p.flat(p.line((7, 15), (1, 18)) | p.line((9, 15), (4, 19)), 'brass', 2); p.flat(p.line((22, 13), (29, 16)) | p.line((20, 13), (27, 18)), 'brass', 3)
    elif kind == 'moon':
        b = p.ell(17, 10, 9) & ~p.ell(21, 9, 7.4); p.lay(b, 'silver', p.ballf(12, 5, 11, 11), lo=1, hi=4); p.flat(p.poly([(25, 5), (26, 8), (29, 8), (27, 10), (28, 13), (25, 11), (22, 13), (23, 10), (21, 8), (24, 8)]), 'gold', 4)
    p = turned(p, 17, k) if k != 1 else p; p.flat(p.rect(16, 17, 18, 24), 'iron', 3); p.ink(); return p


def vane(name, kind, h, when):
    @pad(name, 38, h, foot=[1, 1])
    def _(p):
        f = p.h - 4; c = 19; p.flat(p.rect(c - 1, 18, c + 1, f - 3), 'iron', 3); p.flat(p.rect(c, 22, c + 1, f - 3), 'iron', 2); p.flat(p.rect(c - 7, 29, c + 7, 30), 'iron', 3)
        for x in (c - 8, c + 7): p.flat(p.ell(x, 29.5, 1.6), 'iron', 4)
        p.ball(p.ell(c, 25, 2.2), 'gold', c - 1, 24, 3, 3, lo=2); [p.ball(p.ell(c + x, f - y, r_, r_ * .8) & (p.yy < f + 1), 'stone', c + x - 1, f - y - 2, r_ + 1, r_ + 1, lo=1, hi=4) for x, y, r_ in ((-4, 1, 3.6), (4, 1, 3.4), (0, 3, 3.6))]; p.shadow(c, f + 1, 9, 2)
    @part(name, 0, 0, 38, 25, 6, when, line=False)
    def _(p, k): p.stick(topper(kind, TURNS[k]), 2, 0)
vane('wb_vane_fish', 'fish', 58, restless(3.4, 2.2)); vane('wb_vane_hare', 'hare', 54, restless(1.7, 1.2)); vane('wb_vane_moon', 'moon', 62, restless(5.2, 3.1, 1))
vane('wb_vane_pig', 'pig', 50, [[5, 6.2], [4, .14], [5, .5], [4, .14]])         # the pig says north


def cock():
    """The chairman himself, 52 x 36, his post at the column 25: twice as grand as the others."""
    P2 = Pad(52, 36); s = 1.5
    e = P2.blob([(x * s, y * s) for x, y in ((6, 12), (12, 13), (18, 11), (23, 5), (27, 6), (26, 12), (22, 18), (14, 19), (9, 16))], 2); P2.lay(e, 'copper', P2.ballf(20, 11, 24, 17), lo=1, hi=4)
    for k, (mx, my, ex, ey) in enumerate(((13, 6, 19, 1), (8, 8, 11, 1), (4, 12, 4, 3), (3, 17, 0, 9), (4, 21, 0, 17))): t_ = P2.stroke([(15 - (k > 3), 18 + k), (mx, my), (ex, ey)], 1.9, .9); P2.seam(t_, 'copper', 0); P2.lay(t_, 'copper', P2.tubef(t_, 2.4), lo=1, hi=4)
    P2.flat(P2.poly([(33, 8), (34, 2), (37, 5), (39, 1), (41, 4), (43, 3), (42, 9)]), 'cloth_red', 2); P2.flat(P2.poly([(34, 6), (35, 3), (37, 6)]), 'cloth_red', 3); P2.flat(P2.poly([(41, 10), (47, 13), (41, 14)]), 'gold', 3); P2.flat(P2.rect(37, 10, 39, 12), 'ink', 0); P2.px(37, 10, 'foam', 2); P2.flat(P2.poly([(38, 15), (41, 15), (40, 20)]), 'cloth_red', 2)
    P2.flat(P2.poly([(17, 20), (30, 19), (24, 26), (15, 25)]), 'copper', 2); [P2.flat(P2.line((17 + k * 3, 21), (15 + k * 3, 25)), 'copper', 1) for k in range(4)]; P2.flat(P2.poly([(17, 19), (30, 18), (30, 20), (17, 21)]), 'copper', 4); return P2


@pad('wb_vane_cock', 64, 100, foot=[1, 1])
def _(p):
    """The chairman: a copper cock on a tall post, the four winds on arms below him, a cairn to hold him up."""
    f = p.h - 4; c = 32
    p.flat(p.rect(c - 1, 26, c + 2, f - 10), 'iron', 3); p.flat(p.rect(c + 1, 26, c + 2, f - 10), 'iron', 1); p.flat(p.rect(c - 1, 26, c, f - 10), 'iron', 4)
    p.flat(p.rect(c - 18, 44, c + 19, 46), 'iron', 3); p.flat(p.rect(c - 18, 45, c + 19, 46), 'iron', 1); p.flat(p.line((c, 45), (c - 9, 52)) | p.line((c, 45), (c + 9, 38)), 'iron', 2)
    for x, y, ch in ((c - 23, 42, 'W'), (c + 20, 42, 'E'), (c - 13, 52, 'S'), (c + 9, 33, 'N')): p.write(x, y, ch, 'gold', 4)
    for y in (31, 50): p.ball(p.ell(c + .5, y, 3), 'gold', c - 1, y - 2, 4, 4, lo=2)
    for x, y, a, b_ in ((-11, 2, 6.6, 5), (10, 2, 7, 5), (0, 3, 6, 5.4), (-5, 9, 5.6, 4.6), (6, 9, 5.4, 4.4), (0, 14, 4.8, 4)): g = p.ell(c + x, f - y, a, b_) & (p.yy < f + 1); p.ball(g, 'stone', c + x - 2, f - y - 3, a * 1.3, b_ * 1.3, lo=1, hi=5); p.flat((p.grow(g) & ~g) & p.on & (p.yy > f - y - 1), 'stone', 0)
    p.shadow(c, f + 1, 18, 3)
@part('wb_vane_cock', 2, 0, 60, 37, 6, restless(4.6, 3.6), line=False)
def _(p, k): q = turned(cock(), 25, TURNS[k]); q.flat(q.rect(24, 27, 26, 36), 'iron', 3); q.ink(); p.stick(q, 7, 0)


@vox('wb_minutes', 1, 1, 18)
def _(v):
    """A small table, a book of minutes held open by a stone."""
    v.cyl(8, 9, 1.6, 0, 10, ('wood', 2)); v.cyl(8, 9, 4, 0, 2, ('wood', 2)); v.cyl(8, 9, 7, 10, 12, ('wood', 4)); v.box(3, 6, 12, 13, 13, 13, ('leather', 2)); v.box(4, 7, 13, 12, 12, 14, ('ui_paper', 4), flat=True); v.box(8, 7, 13, 9, 12, 14, ('ui_paper', 1), flat=True); [v.box(5, 8 + k, 13, 7, 9 + k, 14, ('ui_paper', 1), flat=True) for k in (0, 2)]; v.ell(10.5, 10, 14.5, 1.6, 1.4, 1.2, ('stone', 4))
