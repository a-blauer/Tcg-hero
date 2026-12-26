"""1.18.0: the Stormcrag Steppe's small places (art280_wilds_b.py, art280_wb_kit.py): the tree where every hat the wind takes ends up, a race nobody has finished,
jars of lightning, a harp for the wind, the cheese tent, a ship on wheels, the chalk horse, a giant's footprint, the burrow town, the weathervanes that never agree."""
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


@pad('wb_hattree', 112, 106, foot=[1, 1], still=True)
def _(p):
    """The thorn tree that catches every hat the wind takes: bent over by the wind, one on nearly every branch."""
    f = p.h - 4; wood = []
    B = [([(45, f), (43, f - 16), (46, f - 32), (55, f - 44)], 5.6, 3.6), ([(55, f - 44), (68, f - 53), (84, f - 55), (98, f - 62)], 3.4, 1.0), ([(54, f - 42), (56, f - 58), (66, f - 72), (80, f - 80)], 3.2, .9), ([(47, f - 34), (36, f - 48), (22, f - 54), (10, f - 52)], 2.8, .9),
         ([(47, f - 32), (62, f - 36), (76, f - 34), (90, f - 38)], 2.6, .8), ([(36, f - 48), (34, f - 62), (40, f - 74)], 1.9, .8), ([(56, f - 58), (48, f - 70), (50, f - 82)], 1.8, .8), ([(76, f - 54), (84, f - 66), (94, f - 74)], 1.6, .8), ([(44, f - 20), (32, f - 28), (22, f - 28)], 1.9, .8)]
    for x, d in ((34, -1), (38, -1), (52, 1), (58, 1)): m = p.stroke([(45 + d * 3, f - 5), (x + 2 * -d, f - 2), (x, f)], 2.6, 1.); p.tube(m, 'bark', lo=1, hi=4)
    for pts, a, b in reversed(B): m = p.stroke(pts, a, b); p.lay(m, 'bark', p.tubef(m, 2.6), lo=1, hi=4); wood.append(m)
    m = wood[-1]
    for k, (x, y, l) in enumerate(((41, f - 6, 8), (46, f - 14, 9), (43, f - 24, 7), (48, f - 30, 6))): p.flat(p.line((x, y), (x + 1, y - l)) & m, 'bark', 1)
    p.flat(p.ell(44, f - 19, 1.6, 2.4), 'bark', 0)                    # a hollow where a branch broke off
    r = p.rng
    for pts, a, b in B[1:]:                                           # thorns, pairs of them, along every bough
        path = curve_pts(pts)
        for k in range(6, len(path) - 2, 7): x, y = path[k]; d = r.choice([-1, 1]); p.flat(p.line((x, y - 1), (x + d, y - 4)), 'bark', 3); p.flat(p.line((x + 2, y + 1), (x + 2 + d, y + 3)), 'bark', 1)
    H = [('straw', 98, f - 60, .2), ('top', 80, f - 80, -.2), ('wizard', 50, f - 82, .15), ('beanie', 10, f - 50, 0), ('chef', 38, f - 72, -.15), ('crown', 94, f - 73, .1), ('bowler', 88, f - 37, 0), ('sombrero', 24, f - 52, -.1), ('tricorne', 66, f - 71, .15), ('feather', 70, f - 33, 0), ('helm', 57, f - 57, 0), ('fez', 21, f - 27, -.2), ('night', 82, f - 53, 0), ('cap', 62, f - 47, .1), ('bonnet', 35, f - 46, 0)]
    for k, x, y, l in H: q = hat(k, l); p.stick(q, x - 12, y - 14)
    p.done = False; p.shadow(46, f + 1, 20, 3.4)


for _n, _k in (('wb_hat_straw', 'straw'), ('wb_hat_top', 'top'), ('wb_hat_bonnet', 'bonnet'), ('wb_hat_cap', 'cap')):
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
    for x, y, l, r in ((c - 29, f - 80, 26, 'cloth_red'), (c + 27, f - 80, 23, 'cloth_blue')):      # all the one way: the wind's
        m = p.none()
        for i in range(l): b = y + 2.6 * math.sin(i * .36) + i * .12; m |= p.rect(int(x + i), int(b), int(x + i) + 1, int(b) + (4 if i < l * .6 else 3 if i < l - 3 else 2))
        p.lay(m, r, .5 + .45 * np.cos((p.xx - x) * .36), lo=2, hi=3, clean=0)
    p.drift('grass_steppe', c - 32, f + 1, 11, 4, lo=2, hi=5); p.drift('grass_steppe', c + 33, f + 1, 11, 4, lo=2, hi=5)
    for x in (c - 38, c - 27, c + 28, c + 40): p.tuft(x, f, h=8)
    p.shadow(c, f + 1, 42, 3.4)


# ------------------------------------------------------------------ goats and cheese
def goat(coat='fur_cream', kid=False, lo=1):
    """A goat, side on, looking right. 34 x 32, its feet on row 29."""
    p = Pad(34, 32); f = 30; dark = 'bark_dark'
    if kid:
        for x, d in ((9, 1), (12, 0), (18, 0), (21, 1)): p.flat(p.rect(x, f - 8, x + 2, f), coat, 2 - d + (lo > 1)); p.flat(p.rect(x, f - 1, x + 2, f), dark, 1)
        b = p.ell(15.5, f - 11, 7.6, 4.6); p.lay(b, coat, p.ballf(13, f - 13, 9, 6), lo=lo, hi=3); n = p.stroke([(20, f - 12), (23, f - 18)], 2.6, 2.2); p.lay(n, coat, p.tubef(n), lo=lo, hi=3); h = p.ell(24.5, f - 19, 3.6, 2.8) | p.rect(26, f - 19, 30, f - 16); p.lay(h, coat, p.ballf(23, f - 20, 5, 4), lo=lo, hi=3)
        p.px(26, f - 20, 'ink', 0); p.px(29, f - 18, dark, 1); p.flat(p.line((22, f - 21), (20, f - 23)), dark, 3); p.flat(p.rect(21, f - 19, 23, f - 18), coat, 1); p.flat(p.line((8, f - 13), (6, f - 15)), coat, 3); p.flat(p.ell(13, f - 12, 2.6, 1.8) & b, 'fur_fox', 2)
    else:
        for x, d in ((7, 1), (11, 0), (20, 0), (24, 1)): p.lay(p.poly([(x - 1, f - 12), (x + 3, f - 12), (x + 2.6, f), (x + .2, f)]), coat, .8 - d * .5 - .02 * (p.yy - f), lo=lo, hi=3); p.flat(p.rect(x, f - 2, x + 3, f), dark, 1)
        b = p.blob([(5, f - 17), (10, f - 20), (20, f - 19), (26, f - 20), (28, f - 14), (25, f - 9), (12, f - 9), (5, f - 11)], 2); p.lay(b, coat, p.ballf(12, f - 18, 15, 9), lo=lo, hi=3); p.flat(b & (p.yy > f - 10) & (((p.xx.astype(int) * 3) % 5) < 3), coat, 1)
        n = p.poly([(22, f - 19), (26, f - 27), (31, f - 25), (29, f - 13)]); p.lay(n, coat, p.ballf(24, f - 24, 9, 11), lo=lo, hi=3); h = p.poly([(25, f - 28), (29, f - 29), (34, f - 24), (33, f - 21), (29, f - 21), (25, f - 24)]); p.lay(h, coat, p.ballf(26, f - 28, 9, 8), lo=lo, hi=3)
        p.px(29, f - 26, 'ink', 0); p.px(32, f - 23, dark, 1); p.flat(p.rect(30, f - 21, 32, f - 17), 'fur_cream', 3); p.flat(p.rect(24, f - 26, 27, f - 24), coat, 1)
        p.flat(p.curve((27, f - 29), (24, f - 31), (19, f - 29), (17, f - 26)) | p.curve((26, f - 29), (23, f - 30), (20, f - 28)), 'bark_pale', 3); p.flat(p.line((5, f - 17), (3, f - 20), (4, f - 21)), coat, 3); p.flat(p.poly([(8, f - 19), (15, f - 20), (17, f - 14), (10, f - 12)]) & b, 'fur_fox', 2)
    p.ink(); return p


@vox('wb_cheesetent', 5, 4, 66, foot=[5, 3], lights=[['candle', 41, 102, 1.2]], room=24, post=lambda p: p.stick(goat(), 23, p.h - 104))
def _(v):
    """A herder's round tent of white felt, blue thread round it, its door flap tied back. There is a goat on the roof. Nobody put it there."""
    cx, cy = 40, 31
    v.cyl(cx, cy, 32, 0, 22, ('cloth_white', 3), ry=25)
    for k in range(17): v.cyl(cx, cy, max(1., 32.6 - k * 1.72), 22 + k, 23 + k, ('cloth_white', 4) if k % 6 != 5 else ('cloth_white', 2), ry=max(1., 25.4 - k * 1.33))
    v.cyl(cx, cy, 32.5, 15, 20, ('cloth_blue', 3), ry=25.5); v.cyl(cx, cy, 32.6, 17, 18, ('cloth_yellow', 3), ry=25.6); v.cyl(cx, cy, 32.4, 3, 5, ('straw', 2), ry=25.4); v.cyl(cx, cy, 6.4, 38, 41, ('wood', 3), ry=5); v.cyl(cx, cy, 4.6, 41, 43, ('wood', 4), ry=3.8)
    v.box(32, 52, 0, 48, 58, 19, ('wood', 3)); v.box(34, 56, 0, 46, 58, 17, ('ember', 1), glow=True); v.box(35, 57, 8, 45, 58, 17, ('fire', 2), glow=True); v.box(38, 57, 0, 42, 58, 8, ('ink', 1), flat=True)
    for k in range(5): v.box(46 + k, 57 - k // 2, 1, 48 + k, 60 - k // 2, 18 - k * 2, ('cloth_white', 3 - k % 2))
    v.box(33, 58, 0, 47, 63, 1, ('cloth_red', 3)); v.cyl(66, 24, 2.2, 20, 38, ('iron', 3)); v.cyl(66, 24, 3, 37, 39, ('iron', 2))


@vox('wb_cheeses', 3, 1, 32)
def _(v):
    """A bench of cheeses under a checkered cloth: wheels, a wedge cut out, a red one, a blue one that is meant to be blue."""
    for x in (2, 44): v.box(x, 4, 0, x + 2, 6, 24, ('wood', 2)); v.box(x, 12, 0, x + 2, 14, 10, ('wood', 2))
    v.box(1, 9, 9, 47, 16, 11, ('wood', 4)); v.box(1, 3, 18, 47, 10, 20, ('wood', 4)); v.box(1, 3, 4, 47, 4, 20, ('wood', 2))
    for x in range(1, 47, 4): v.box(x, 15, 5, min(47, x + 4), 16, 11, ('cloth_red', 3) if (x // 4) % 2 else ('cloth_white', 3), flat=True)
    v.cyl(8, 12.5, 5, 11, 15, ('cloth_yellow', 3), ry=3.6); v.cyl(8, 12.5, 4.2, 14, 15, ('cloth_yellow', 4), ry=3); v.cyl(20, 12.5, 5, 11, 16, ('cloth_orange', 3), ry=3.6); v.cut(20, 11, 12, 26, 17, 17); v.box(20, 11, 11, 25, 12, 16, ('cloth_yellow', 4)); v.ell(32, 12.5, 14, 3.6, 3.2, 3.4, ('cloth_red', 3)); v.cyl(41, 12.5, 4.4, 11, 15, ('cloth_white', 3), ry=3.4); [v.box(x, y, 14, x + 1, y + 1, 15, ('cloth_blue', 3), flat=True) for x, y in ((38, 11), (40, 13), (42, 11), (43, 13), (41, 15))]
    v.cyl(9, 6.5, 5.4, 20, 25, ('cloth_yellow', 3), ry=3.2); v.cyl(9, 6.5, 4.6, 25, 29, ('cloth_orange', 3), ry=2.8); v.cyl(22, 6.5, 5, 20, 24, ('straw', 3), ry=3.2); v.box(31, 4, 20, 44, 9, 21, ('wood_light', 3)); v.rod((33, 7, 22), (39, 7, 22), .8, ('steel', 4)); v.rod((39, 7, 22), (43, 7, 22), .9, ('wood', 2)); v.box(34, 5, 21, 38, 8, 24, ('cloth_yellow', 4))


@pad('wb_kid', 34, 40, foot=[1, 1])
def _(p):
    """A kid that has found something to stand on, too."""
    q = Pad(24, 14); q.cyl(q.rect(2, 4, 22, 13), 'wood_light', 2, 22, lo=1); q.ball(q.ell(12, 4.5, 10, 3), 'wood_light', 8, 3, 13, 5, lo=2); q.flat(q.rect(2, 6, 22, 7) | q.rect(2, 11, 22, 12), 'iron', 2); q.ink(); p.stick(q, 5, 24); p.stick(goat('fur_cream', True), 0, 0); p.shadow(17, 38, 12, 2)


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
    p.lay(p.poly([T(52, f - 104), T(36, f - 107), T(40, f - 102), T(35, f - 98), T(52, f - 97)]), 'cloth_red', .5 + .3 * np.sin(p.xx * .5), lo=2, hi=3)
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


# ------------------------------------------------------------------ the burrow town
def door(p, x, y, c, w=5, h=7, lit=False):
    """A door as tall as your thumb, its foot at y."""
    p.flat(p.rrect(x - 1, y - h - 1, x + w + 1, y, 2), 'wood_light', 2); p.flat(p.rrect(x, y - h, x + w, y, 1), c, 2); p.flat(p.rect(x, y - h + 1, x + 1, y), c, 3); p.px(x + w - 2, y - 3, 'gold', 4); p.flat(p.rect(x - 1, y, x + w + 1, y + 1), 'stone_warm', 4)
def win(p, x, y, w=3, h=3): p.flat(p.rect(x - 1, y - 1, x + w + 1, y + h + 1), 'wood_light', 1); p.flat(p.rect(x, y, x + w, y + h), 'light_warm', 1); p.flat(p.rect(x + w // 2, y, x + w // 2 + 1, y + h), 'wood', 1)
def pot(p, x, y): p.flat(p.rect(x, y - 5, x + 3, y), 'clay', 3); p.flat(p.rect(x - 1, y - 6, x + 4, y - 5), 'clay', 4); p.flat(p.rect(x + 2, y - 5, x + 3, y), 'clay', 2)


@pad('wb_burrowtown', 116, 72, foot=[7, 2], lights=[['candle', 26, 48, .9], ['candle', 60, 28, .9], ['candle', 92, 46, .9]])
def _(p):
    """A mound no higher than your chest, with two streets, eleven front doors, a town hall and washing out."""
    f = p.h - 4; m = p.blob([(4, f + 2), (8, 52), (20, 36), (36, 24), (54, 14), (72, 16), (88, 28), (102, 42), (111, 56), (114, f + 2)], 2) & (p.yy < f + 1); n = p.field(2, 4, 2)
    p.lay(m, 'grass_meadow', p.ballf(44, 34, 74, 58, .28) + .05 * n, lo=2, hi=6, clean=9)
    for k in range(70): x, y = p.rng.randrange(6, 110), p.rng.randrange(16, f); q = p.line((x, y), (x + p.rng.choice([-1, 0, 1]), y - 2)) & m; p.step(q, p.rng.choice([-1, 1, 1]), lo=1)
    def street(pts, w):
        q = p.stroke(pts, w) & m; p.flat(p.move(q, 0, 1) & m, 'soil', 3); p.lay(q, 'dirt', .6 + .2 * n, lo=4, hi=6)
    street([(6, f - 8), (30, f - 12), (56, f - 9), (84, f - 11), (110, f - 5)], 1.8); street([(22, 41), (42, 40), (64, 37), (84, 39), (98, 44)], 1.7); street([(22, 41), (14, 48), (12, 56), (20, f - 10)], 1.3); street([(98, 44), (106, 52), (100, f - 9)], 1.3); street([(58, 37), (52, 30), (62, 24)], 1.2)
    # the lower street
    for x, c, w in ((18, 'cloth_red', 1), (34, 'cloth_blue', 1), (52, 'cloth_green', 0), (70, 'cloth_orange', 1), (87, 'cloth_teal', 1)): door(p, x, f - 13 + abs(x - 52) // 18, c); (win(p, x + 9, f - 19 + abs(x - 52) // 18) if w else None)
    # the upper street
    for x, y, c, w in ((26, 39, 'cloth_purple', 1), (43, 38, 'cloth_yellow', 0), (74, 36, 'cloth_red', 1), (88, 39, 'cloth_blue', 0)): door(p, x, y, c); (win(p, x + 9, y - 6) if w else None)
    # the town hall: a gable, two windows, a clock, a flag
    p.lay(p.rect(53, 17, 69, 28), 'stone_warm', .8 - (p.xx - 53) * .03, lo=2, hi=4); p.lay(p.poly([(50, 18), (61, 7), (72, 18)]), 'cloth_red', .9 - (p.xx - 50) * .035, lo=1, hi=3); door(p, 58, 28, 'wood_dark', 5, 6); win(p, 54, 20, 2, 3); win(p, 66, 20, 2, 3); p.flat(p.ell(61, 14, 2.6), 'cloth_white', 4); p.px(61, 13, 'ink', 1); p.px(61, 12, 'ink', 1); p.px(62, 14, 'ink', 1)
    p.flat(p.rect(61, 0, 62, 8), 'wood', 3); p.flat(p.poly([(62, 0), (70, 2), (62, 5)]), 'cloth_yellow', 3)
    for x, y in ((39, 31), (83, 27), (29, 27 + 6), (97, 38)): pot(p, x, y)
    # washing on a line, a barrel, a lamp, three flower beds
    p.flat(p.rect(30, 25, 31, 32) | p.rect(45, 18, 46, 25), 'wood', 2); p.flat(p.line((30, 25), (45, 18)), 'cloth_white', 2)
    for x, y, c in ((32, 25, 'cloth_red'), (35, 24, 'cloth_white'), (38, 22, 'cloth_blue'), (41, 21, 'cloth_yellow')): p.flat(p.rect(x, y, x + 2, y + 3), c, 3)
    for x, y, c in ((44, f - 6, 'petal_red'), (64, f - 5, 'petal_yellow'), (80, f - 6, 'petal_violet'), (100, f - 3, 'petal_red')): [p.px(x + k * 2, y + (k % 2), c, 3 - k % 2) for k in range(4)]; [p.px(x + 1 + k * 2, y + 1, 'leaf', 3) for k in range(3)]
    for x in (8, 30, 66, 106): p.tuft(x, f, n=4, h=6)
    p.shadow(58, f + 1, 54, 3)


def mound(p, cx, f, rx, ry, seed=1):
    m = p.ell(cx, f + 1, rx, ry) & (p.yy < f + 1); p.lay(m, 'grass_meadow', p.ballf(cx - rx * .3, f - ry * .6, rx * 1.3, ry * 1.2, .28) + .05 * p.field(seed, 4, 2), lo=2, hi=6, clean=6); return m


@pad('wb_burrow_a', 40, 28, foot=[1, 1], lights=[['candle', 26, 17, .7]])
def _(p): f = p.h - 4; mound(p, 20, f, 17, 17); door(p, 12, f, 'cloth_green', 6, 8); win(p, 24, f - 8, 3, 3); pot(p, 27, f - 13); p.tuft(6, f, n=3, h=5); p.tuft(33, f, n=3, h=5); p.shadow(20, f + 1, 17, 2)


@pad('wb_burrow_b', 34, 36, foot=[1, 1])
def _(p):
    """Somebody has come up to see who is stamping about."""
    f = p.h - 4; mound(p, 17, f, 15, 13, 3); p.flat(p.ell(17, f - 11, 6.4, 2.4), 'soil', 0)
    b = p.rrect(13, f - 23, 22, f - 10, 4); p.lay(b, 'fur_fox', p.ballf(15, f - 20, 7, 11), lo=2, hi=4); p.flat(p.ell(17.5, f - 13, 2.6, 2.6), 'fur_cream', 3); p.px(15, f - 19, 'ink', 0); p.px(19, f - 19, 'ink', 0); p.flat(p.rect(16, f - 18, 19, f - 16), 'fur_cream', 3); p.px(17, f - 18, 'ink', 1); p.flat(p.rect(17, f - 16, 18, f - 14), 'cloth_white', 4); p.px(13, f - 22, 'fur_fox', 2); p.px(21, f - 22, 'fur_fox', 2)
    p.flat(p.ell(17.5, f - 11, 6, 2) & (p.yy > f - 11), 'soil', 3); p.flat(p.rrect(14, f - 28, 21, f - 23, 1), 'cloth_black', 2); p.flat(p.rect(12, f - 23, 23, f - 22), 'cloth_black', 3); p.flat(p.rect(14, f - 24, 21, f - 23), 'cloth_red', 2); p.tuft(5, f, n=3, h=5); p.shadow(17, f + 1, 15, 2)


@pad('wb_burrow_field', 48, 30, foot=[2, 1])
def _(p):
    """Their field: four rows of barley, a scarecrow the size of a spoon."""
    f = p.h - 4; q = p.poly([(5, f - 11), (43, f - 11), (47, f + 1), (1, f + 1)]); p.flat(q, 'soil', 3); [p.flat(p.rect(2, y, 46, y + 1) & q, 'soil', 1) for y in (f - 8, f - 5, f - 2)]
    for j, y in enumerate((f - 8, f - 5, f - 2, f + 1)): [(p.px(x, y - 2, 'leaf', 3), p.px(x, y - 3, 'wheat', 3), p.px(x, y - 4, 'wheat', 4), p.px(x + 1, y - 4, 'wheat', 3)) for x in range(6 - j, 43 + j, 4) if abs(x - 25) > 4 or j != 1]
    x, y = 24, f - 5; p.flat(p.rect(x, y - 15, x + 1, y), 'wood', 3); p.flat(p.rect(x - 5, y - 10, x + 6, y - 9), 'wood', 3); p.flat(p.rect(x - 2, y - 10, x + 3, y - 4), 'cloth_blue', 3); p.flat(p.ell(x + .5, y - 13, 2.4), 'straw', 3); p.flat(p.rect(x - 3, y - 16, x + 4, y - 15), 'bark', 3); p.flat(p.rect(x - 1, y - 18, x + 2, y - 16), 'bark', 3)


# ------------------------------------------------------------------ the weather committee
def topper(kind):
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
    p.flat(p.rect(16, 17, 18, 24), 'iron', 3); p.ink(); return p


def vane(name, kind, h, flip=False, lean=0):
    @pad(name, 38, h, foot=[1, 1])
    def _(p):
        f = p.h - 4; c = 19; p.stick(topper(kind), c - 17, 0, flip); p.flat(p.rect(c - 1, 22, c + 1, f - 3), 'iron', 3); p.flat(p.rect(c, 22, c + 1, f - 3), 'iron', 2); p.flat(p.rect(c - 7, 29, c + 7, 30), 'iron', 3)
        for x in (c - 8, c + 7): p.flat(p.ell(x, 29.5, 1.6), 'iron', 4)
        p.ball(p.ell(c, 25, 2.2), 'gold', c - 1, 24, 3, 3, lo=2); [p.ball(p.ell(c + x, f - y, r_, r_ * .8) & (p.yy < f + 1), 'stone', c + x - 1, f - y - 2, r_ + 1, r_ + 1, lo=1, hi=4) for x, y, r_ in ((-4, 1, 3.6), (4, 1, 3.4), (0, 3, 3.6))]; p.shadow(c, f + 1, 9, 2)
vane('wb_vane_fish', 'fish', 58); vane('wb_vane_pig', 'pig', 50, True); vane('wb_vane_hare', 'hare', 54); vane('wb_vane_moon', 'moon', 62, True)


@pad('wb_vane_cock', 64, 100, foot=[1, 1])
def _(p):
    """The chairman: a copper cock on a tall post, the four winds on arms below him, a cairn to hold him up."""
    f = p.h - 4; c = 32
    q = topper('cock'); b = Pad(68, 48);
    p.flat(p.rect(c - 1, 26, c + 2, f - 10), 'iron', 3); p.flat(p.rect(c + 1, 26, c + 2, f - 10), 'iron', 1); p.flat(p.rect(c - 1, 26, c, f - 10), 'iron', 4)
    p.flat(p.rect(c - 18, 44, c + 19, 46), 'iron', 3); p.flat(p.rect(c - 18, 45, c + 19, 46), 'iron', 1); p.flat(p.line((c, 45), (c - 9, 52)) | p.line((c, 45), (c + 9, 38)), 'iron', 2)
    for x, y, ch in ((c - 23, 42, 'W'), (c + 20, 42, 'E'), (c - 13, 52, 'S'), (c + 9, 33, 'N')): p.write(x, y, ch, 'gold', 4)
    for y in (31, 50): p.ball(p.ell(c + .5, y, 3), 'gold', c - 1, y - 2, 4, 4, lo=2)
    big = q                                                           # the cock himself, twice as grand: drawn again at his full size
    P2 = Pad(52, 36); s = 1.5
    e = P2.blob([(x * s, y * s) for x, y in ((6, 12), (12, 13), (18, 11), (23, 5), (27, 6), (26, 12), (22, 18), (14, 19), (9, 16))], 2); P2.lay(e, 'copper', P2.ballf(20, 11, 24, 17), lo=1, hi=4)
    for k, (mx, my, ex, ey) in enumerate(((13, 6, 19, 1), (8, 8, 11, 1), (4, 12, 4, 3), (3, 17, 0, 9), (4, 21, 0, 17))): t_ = P2.stroke([(15 - (k > 3), 18 + k), (mx, my), (ex, ey)], 1.9, .9); P2.seam(t_, 'copper', 0); P2.lay(t_, 'copper', P2.tubef(t_, 2.4), lo=1, hi=4)
    P2.flat(P2.poly([(33, 8), (34, 2), (37, 5), (39, 1), (41, 4), (43, 3), (42, 9)]), 'cloth_red', 2); P2.flat(P2.poly([(34, 6), (35, 3), (37, 6)]), 'cloth_red', 3); P2.flat(P2.poly([(41, 10), (47, 13), (41, 14)]), 'gold', 3); P2.flat(P2.rect(37, 10, 39, 12), 'ink', 0); P2.px(37, 10, 'foam', 2); P2.flat(P2.poly([(38, 15), (41, 15), (40, 20)]), 'cloth_red', 2)
    P2.flat(P2.poly([(17, 20), (30, 19), (24, 26), (15, 25)]), 'copper', 2); [P2.flat(P2.line((17 + k * 3, 21), (15 + k * 3, 25)), 'copper', 1) for k in range(4)]; P2.flat(P2.poly([(17, 19), (30, 18), (30, 20), (17, 21)]), 'copper', 4); P2.flat(P2.rect(24, 27, 26, 36), 'iron', 3); P2.ink(); p.stick(P2, c - 25, 0)
    for x, y, a, b_ in ((-11, 2, 6.6, 5), (10, 2, 7, 5), (0, 3, 6, 5.4), (-5, 9, 5.6, 4.6), (6, 9, 5.4, 4.4), (0, 14, 4.8, 4)): g = p.ell(c + x, f - y, a, b_) & (p.yy < f + 1); p.ball(g, 'stone', c + x - 2, f - y - 3, a * 1.3, b_ * 1.3, lo=1, hi=5); p.flat((p.grow(g) & ~g) & p.on & (p.yy > f - y - 1), 'stone', 0)
    p.shadow(c, f + 1, 18, 3)


@vox('wb_minutes', 1, 1, 18)
def _(v):
    """A small table, a book of minutes held open by a stone."""
    v.cyl(8, 9, 1.6, 0, 10, ('wood', 2)); v.cyl(8, 9, 4, 0, 2, ('wood', 2)); v.cyl(8, 9, 7, 10, 12, ('wood', 4)); v.box(3, 6, 12, 13, 13, 13, ('leather', 2)); v.box(4, 7, 13, 12, 12, 14, ('ui_paper', 4), flat=True); v.box(8, 7, 13, 9, 12, 14, ('ui_paper', 1), flat=True); [v.box(5, 8 + k, 13, 7, 9 + k, 14, ('ui_paper', 1), flat=True) for k in (0, 2)]; v.ell(10.5, 10, 14.5, 1.6, 1.4, 1.2, ('stone', 4))
