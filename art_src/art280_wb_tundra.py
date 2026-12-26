"""1.18.0: the Frostreach's small places (art280_wilds_b.py, art280_wb_kit.py): a snowball that got away, a family of snow, a hot hut and the boots outside it, a
camp of sled dogs, an igloo with a chimney (the third), a drawing made with skates, the northern lights hung out to dry, shelves of frozen words, a mammoth in a scarf, and ice cream."""
from art280_wb_kit import *
from art280_wb_steppe import hat

SN = 'snow'
def snowbank(p, cx, f, rx, ry, seed=0): return p.bank(SN, cx, f + 1, rx, ry, lo=5, hi=7, seed=seed)      # (snow on snow has no hard edge)
def snowline(p, m, d=2, seed=1, lo=5):
    """Snow along the top of a part: a soft layer that follows its upper edge, thicker here and there."""
    f = p.field(seed, 5, 2); t = p.none()
    for k in range(d + 1): t |= (m | t) & ~p.move(m, 0, k + 1) if k < d else (m & ~p.move(m, 0, k + 1) & (f > .2))
    p.flat(t, SN, 6); p.flat(t & ~p.move(t, 0, -1), SN, 4); p.flat(t & ~p.move(t, 0, 1) & (p.xx < p.w * .62), SN, 7); return t


# ------------------------------------------------------------------ the snowball
def goat_head(p, x, y):
    """A goat's face, 20 x 20 about x, y, looking out of whatever it is in. It is not upset."""
    for sg in (-1, 1): h = p.stroke([(x + sg * 3, y - 6), (x + sg * 6, y - 11), (x + sg * 10, y - 11)], 1.7, .8); p.seam(h, 'bark', 0); p.lay(h, 'bark_pale', p.tubef(h), lo=1, hi=4)
    for sg in (-1, 1): e = p.poly([(x + sg * 4, y - 4), (x + sg * 11, y - 3), (x + sg * 9, y), (x + sg * 4, y - 1)]); p.seam(e, 'bark', 0); p.flat(e, 'fur_cream', 2 if sg > 0 else 3)
    m = p.blob([(x - 5, y - 6), (x + 5, y - 6), (x + 6, y), (x + 4, y + 7), (x, y + 9), (x - 4, y + 7), (x - 6, y)], 2); p.seam(m, 'bark', 0); p.lay(m, 'fur_cream', p.ballf(x - 2, y - 4, 9, 13), lo=1, hi=4)
    for sg in (-1, 1): p.flat(p.rect(x + sg * 3 - 1, y - 3, x + sg * 3 + 1, y - 1), 'gold', 3); p.px(x + sg * 3 - (sg > 0), y - 2, 'ink', 0)
    p.flat(p.ell(x, y + 6, 3, 2.4), 'bark_pale', 3); p.px(x - 2, y + 5, 'ink', 1); p.px(x + 1, y + 5, 'ink', 1); p.flat(p.line((x - 1, y + 8), (x + 2, y + 7)), 'ink', 1); b = p.poly([(x - 2, y + 9), (x + 2, y + 9), (x, y + 13)]); p.flat(b, 'fur_cream', 2); p.flat(p.line((x + 2, y + 7), (x + 7, y + 9)), 'leaf_dark', 3)      # (a bit of pine, for the road)


def clumps(p, pts):
    """Snow pressed up against what is stuck in it."""
    for x, y, r in pts: m = p.ell(x, y, r, r * .72) & p.on; p.flat(m, SN, 6); p.flat(m & ~p.move(m, 0, -1), SN, 4)


@pad('wb_snowball', 144, 120, foot=[6, 2])
def _(p):
    """It was a small one when it started. It has since been through two farms and a crossroads."""
    f = p.h - 4; c = 70; cy = f - 45
    # what stands out behind it
    q = p.stroke([(38, f - 62), (20, f - 100)], 2., 1.8, False); p.seam(q, 'wood', 0); p.lay(q, 'wood', p.tubef(q), lo=1, hi=4); b = p.poly([(5, f - 107), (34, f - 112), (36, f - 99), (7, f - 94)]); p.seam(b, 'wood', 0); p.lay(b, 'wood_light', .8 - (p.xx - 5) * .008, lo=1, hi=3)
    for i, ch in enumerate('SLOW'): p.write(9 + i * 6 - (i > 3), f - 105 - i, ch, 'ink', 1)
    for k, (w, l) in enumerate(((13, 11), (10, 9), (7, 8))):          # a young pine, on its side
        x0 = 112 + k * 8; y0 = f - 66 - k * 6; tri = p.poly([(x0 - w * .5, y0 - w * .9), (x0 + w * .55, y0 + w * .8), (x0 + l * 1.35, y0 - l * .95)]); p.seam(tri, 'leaf_dark', 0); p.lay(tri, 'leaf_dark', .85 - (p.xx - x0 + 8) * .02 - (p.yy - y0 + 8) * .02, lo=1, hi=4); p.flat(tri & p.poly([(x0 - w * .5, y0 - w * .9), (x0 - w * .1, y0 - w * .4), (x0 + l * 1.35, y0 - l * .95)]), SN, 6)
    for x, h in ((3, 20), (12, 23), (21, 19)): k = p.poly([(x, f - 26 + (20 - h)), (x + 3, f - 30 + (20 - h)), (x + 6, f - 26 + (20 - h)), (x + 6, f - 4), (x, f - 4)]); p.seam(k, 'wood', 0); p.lay(k, 'wood_light', .8 - (p.xx - x) * .06, lo=1, hi=3)
    r_ = p.rect(0, f - 20, 34, f - 17) | p.rect(0, f - 11, 34, f - 8); p.seam(r_, 'wood', 0); p.flat(r_, 'wood', 3)
    # the ball
    m = p.ell(c, cy, 50, 47) & (p.yy < f + 1); n = p.field(5, 6, 4); p.seam(m, SN, 1); p.lay(m, SN, p.ballf(c - 16, cy - 20, 66, 64, .30) + .05 * n, lo=3, hi=7, cuts=[.44, .60, .76, .92], clean=12)
    for r0, a0, a1 in ((43, 2.2, 4.4), (42, -.9, 1.0), (35, .4, 2.4), (34, 3.0, 5.2), (26, 3.1, 5.6), (25, -.2, 1.6), (17, .9, 3.6), (9, 3.6, 6.4)):      # the way it was rolled
        pts = [(c + 4 + r0 * 1.05 * math.cos(a0 + (a1 - a0) * i / 14), cy + 2 + r0 * math.sin(a0 + (a1 - a0) * i / 14)) for i in range(15)]; q = p.path_(curve_pts([(int(x), int(y)) for x, y in pts])) & m; p.step(q, -1, lo=2); p.step(p.move(q, 0, 1) & m & ~q, 1, hi=7)
    # what it picked up
    W = p.ell(100, f - 27, 13, 13); p.seam(W, 'iron', 0); p.flat(W, 'iron', 3); p.flat(p.ell(100, f - 27, 11, 11), SN, 4); [p.flat(p.line((100, f - 27), (int(100 + 11 * math.cos(z)), int(f - 27 + 11 * math.sin(z)))), 'wood', 3) for z in np.arange(8) * math.pi / 4 + .3]; p.flat(p.ell(100, f - 27, 11, 11) & ~p.ell(100, f - 27, 9, 9), 'wood', 3); p.flat(p.ell(100, f - 27, 3), 'iron', 4); clumps(p, [(91, f - 17, 8), (109, f - 19, 6), (100, f - 14, 7)])
    B = p.rrect(62, f - 27, 78, f - 9, 2); p.seam(B, 'wood', 0); p.cyl(B, 'wood', 62, 78, lo=1, hi=4); [p.flat(p.rect(62, y, 78, y + 2) & B, 'iron', 3) for y in (f - 24, f - 14)]; clumps(p, [(64, f - 9, 7), (76, f - 10, 7), (70, f - 28, 6)])      # half a barrel
    goat_head(p, 46, f - 48); clumps(p, [(38, f - 42, 5), (46, f - 37, 6), (54, f - 41, 5)])
    q = p.stroke([(92, f - 60), (108, f - 97)], 1.5, 1.4, False); p.seam(q, 'wood', 0); p.lay(q, 'wood_light', p.tubef(q), lo=1, hi=3); z = p.poly([(103, f - 98), (108, f - 96), (114, f - 95), (117, f - 104), (113, f - 112), (106, f - 108)]); p.seam(z, 'iron', 0); p.lay(z, 'iron', .8 - (p.xx - 103) * .03, lo=2, hi=5); p.flat(p.line((109, f - 98), (112, f - 108)), 'iron', 2); clumps(p, [(92, f - 59, 5)])      # a spade
    p.stick(hat('straw'), 56, f - 107); clumps(p, [(61, f - 90, 4), (75, f - 90, 4)])
    x = 72; m2 = p.rrect(x - 8, f - 75, x + 9, f - 61, 4) & (p.yy < f - 62); p.seam(m2, 'cloth_blue', 0); p.lay(m2, 'cloth_blue', .8 - (p.xx - x + 7) * .03, lo=1, hi=3); p.flat(p.rect(x - 4, f - 70, x + 5, f - 69), 'ink', 1); p.flat(p.rect(x + 9, f - 77, x + 11, f - 68), 'cloth_red', 2); p.flat(p.rect(x + 9, f - 77, x + 14, f - 73), 'cloth_red', 3); clumps(p, [(x - 4, f - 61, 6), (x + 6, f - 60, 6)])      # somebody's mailbox
    [snowbank(p, x, f, a, b) for x, a, b in ((30, 16, 7), (62, 20, 4), (104, 18, 6), (128, 10, 4))]; p.shadow(70, f + 1, 44, 1.6)


@pad('wb_snowtrack', 176, 104, lies=True)
def _(p):
    """The way it came: no wider than a hand up there, and wide as a road down here."""
    n = p.field(7, 5, 3); u = np.clip(p.xx / 176, 0, 1); mid = 7 + 55 * u ** 1.15; half = 1.6 + 33 * u ** 1.5; d = (p.yy - mid) / half + .10 * n; m = np.abs(d) < 1; p.flat(m, SN, 5, line=False); p.flat(m & (d < -.72), SN, 3, line=False); p.flat(m & (d > .80), SN, 7, line=False)
    for k, o in enumerate((-.45, -.12, .22, .52)): q = m & (np.abs((p.yy - mid) / half - o - .03 * np.sin(p.xx * .16 + k)) < .55 / np.maximum(half, 1)); p.flat(q & (np.floor(p.xx / 9 + k * .7) % 3 != 0), SN, 4, line=False)
    e = p.grow(m, 1) & ~m & (n > .1); p.flat(e, SN, 7, line=False)
    for x, y, a in ((58, 44, .5), (96, 14, -.4)): q = p.stroke([(x, y), (x + 11 * math.cos(a), y + 11 * math.sin(a))], 1.6, 1.2, False); p.seam(q, 'wood', 1); p.flat(q, 'wood_light', 2)      # bits of a fence
    p.noline[:] = True


CB = 'crystal_blue'


# ------------------------------------------------------------------ the snow family
def ball(p, x, y, r, ry=None): m = p.ell(x, y, r, ry or r * .92) & (p.yy < p.h - 3); p.seam(m, SN, 1); p.ball(m, SN, x - r * .35, y - r * .4, r * 1.35, r * 1.3, lo=3, hi=7); return m
def face(p, x, y, s=1, up=1, mouth='smile'):
    for d in (-3, 2): p.flat(p.rect(x + d * s, y - 2 * up, x + d * s + 2, y - 2 * up + 2), 'coal', 1)
    p.flat(p.poly([(x - 1, y + 1 * up), (x + 2, y + 1 * up), (x + 7 * s, y + 3 * up)]) | p.rect(x, y + up, x + 3, y + 2 * up if up > 0 else y), 'cloth_orange', 2); [p.px(x + d, y + (5 if abs(d) < 3 else 4) * up, 'coal', 1) for d in (-4, -2, 0, 2, 4)]


@pad('wb_snow_pa', 60, 78, foot=[1, 1])
def _(p):
    """The father. That is a real hat."""
    f = p.h - 4; ball(p, 30, f - 11, 16); ball(p, 30, f - 32, 12); ball(p, 30, f - 49, 9.6); face(p, 30, f - 49); [p.flat(p.rect(29, y, 31, y + 2), 'coal', 1) for y in (f - 38, f - 32, f - 26)]
    for q in ([(19, f - 35), (10, f - 40), (4, f - 47)], [(41, f - 35), (50, f - 38), (56, f - 46)]): p.flat(p.line(*q), 'bark', 2); x, y = q[-1]; p.flat(p.line((x, y), (x - 2, y - 3)) | p.line((x, y), (x + 3, y - 2)), 'bark', 2)
    s = p.poly([(20, f - 42), (40, f - 42), (41, f - 38), (19, f - 38)]) | p.rect(35, f - 40, 40, f - 26); p.seam(s, 'cloth_green', 0); p.flat(s, 'cloth_green', 3); p.flat(s & (((p.xx + p.yy).astype(int)) % 6 < 2), 'cloth_white', 3); p.stick(hat('bowler'), 18, f - 71); snowbank(p, 30, f, 20, 3.4); p.shadow(30, f + 1, 14, 1.6)


@pad('wb_snow_ma', 54, 66, foot=[1, 1])
def _(p):
    """The mother: twigs for hair, a string of red berries."""
    f = p.h - 4; ball(p, 27, f - 10, 14.4); ball(p, 27, f - 28, 10.6); [p.flat(p.line((27 + a, f - 50), (27 + b, f - 59)), 'bark', 3 - (a % 2)) for a, b in ((-6, -10), (-3, -5), (0, 0), (3, 5), (6, 11))]; ball(p, 27, f - 43, 8.6); face(p, 27, f - 43, .9); k = p.curve((18, f - 35), (27, f - 30), (36, f - 35)); [p.flat(p.ell(x + .5, y + .5, 1.4), 'petal_red', 2) for x, y in ((18, f - 35), (21, f - 33), (24, f - 31), (28, f - 31), (31, f - 32), (34, f - 34))]
    for q in ([(17, f - 29), (8, f - 26), (4, f - 30)], [(37, f - 29), (46, f - 33), (50, f - 39)]): p.flat(p.line(*q), 'bark', 2)
    snowbank(p, 27, f, 18, 3); p.shadow(27, f + 1, 13, 1.6)


@pad('wb_snow_kid', 40, 48, foot=[1, 1])
def _(p):
    """The oldest, in a bucket."""
    f = p.h - 4; ball(p, 20, f - 8, 10.6); ball(p, 20, f - 23, 8); face(p, 20, f - 23, .8); q = p.poly([(12, f - 30), (28, f - 30), (26, f - 41), (14, f - 41)]); p.seam(q, 'iron', 0); p.cyl(q, 'iron', 12, 28, lo=1, hi=5); p.flat(p.rect(12, f - 31, 28, f - 29), 'iron', 4); [p.flat(p.line(*z), 'bark', 2) for z in (((10, f - 12), (3, f - 18)), ((30, f - 12), (37, f - 19)))]; snowbank(p, 20, f, 13, 2.6); p.shadow(20, f + 1, 14, 2)


@pad('wb_snow_head', 40, 46, foot=[1, 1])
def _(p):
    """The youngest is standing on her head."""
    f = p.h - 4; ball(p, 20, f - 32, 7); ball(p, 20, f - 20, 8.4); ball(p, 20, f - 7, 7.6); [p.flat(p.rect(20 + d, f - 7, 22 + d, f - 5), 'coal', 1) for d in (-4, 2)]; p.flat(p.poly([(19, f - 8), (22, f - 8), (28, f - 10)]) | p.rect(19, f - 9, 22, f - 8), 'cloth_orange', 2); [p.px(20 + d, f - 11 - (abs(d) < 3), 'coal', 1) for d in (-4, -2, 0, 2)]
    for q in ([(12, f - 17), (6, f - 8), (5, f - 2)], [(28, f - 17), (34, f - 8), (35, f - 2)]): p.flat(p.line(*q), 'bark', 2)
    for x, d in ((17, -3), (23, 3)): p.flat(p.rect(x - 1, f - 42, x + 1, f - 37), 'bark', 2); b = p.poly([(x - 2, f - 43), (x + 2, f - 43), (x + 2 + max(d, 0), f - 40), (x - 2 + min(d, 0), f - 40)]); p.flat(b, 'leather', 2)
    snowbank(p, 20, f, 13, 2.6); p.shadow(20, f + 1, 8, 1.6)


@pad('wb_snow_dog', 46, 36, foot=[1, 1])
def _(p):
    """The dog, with a stick for a tail and another in his mouth."""
    f = p.h - 4; b = p.rrect(10, f - 17, 32, f - 3, 6); [p.ball(p.rect(x, f - 7, x + 5, f + 1), SN, x + 1, f - 7, 5, 8, lo=3, hi=6) for x in (11, 25)]; p.seam(b, SN, 1); p.ball(b, SN, 16, f - 14, 17, 11, lo=3, hi=7); ball(p, 33, f - 19, 7.4, 6.8); s = p.ell(39, f - 17, 4, 3); p.ball(s, SN, 38, f - 18, 5, 4, lo=4, hi=7); p.flat(p.rect(41, f - 19, 44, f - 17), 'coal', 1); [p.flat(p.rect(x, f - 22, x + 2, f - 20), 'coal', 1) for x in (31, 36)]; [p.flat(p.poly([(x, f - 25), (x + 2, f - 31), (x + 5, f - 24)]), 'bark', 3) for x in (27, 34)]; p.flat(p.line((10, f - 14), (4, f - 22)), 'bark', 2); p.flat(p.rect(33, f - 14, 46, f - 12), 'wood', 3); snowbank(p, 22, f, 18, 2.6); p.shadow(24, f + 1, 18, 2)


# ------------------------------------------------------------------ the hot hut
@pad('wb_sauna', 116, 108, foot=[6, 2], lights=[['window', 80, 72, 1.3], ['campfire', 48, 82, .7]])
def _(p):
    """A hut of round logs with no reason to be this warm. The snow on its roof has given up."""
    f = p.h - 4; w = p.rect(16, 50, 100, f + 1)
    for y in range(50, f, 8): l = p.rect(12, y, 104, y + 8) & (p.yy < f + 1); p.lay(l, 'wood', .95 - (p.yy - y) / 9 - (p.xx - 12) * .002, lo=1, hi=5, cuts=[.18, .40, .62, .84]); p.flat(p.rect(12, y + 7, 104, y + 8) & (p.yy < f + 1), 'wood', 0); [(p.flat(p.ell(x, y + 4, 3.6, 4) & (p.yy < f + 1), 'wood_light', 2), p.flat(p.ell(x, y + 4, 2, 2.2) & (p.yy < f + 1), 'wood_light', 4), p.flat((p.grow(p.ell(x, y + 4, 3.6, 4)) & ~p.ell(x, y + 4, 3.6, 4)) & p.on & (p.yy < f + 1), 'wood', 0)) for x in (12, 104)]
    p.step(p.rect(12, 50, 104, 58), -1, lo=0); ch = p.rect(76, 12, 90, 40); p.cyl(ch, 'stone', 76, 90, lo=1, hi=4); [p.flat(p.rect(76, y, 90, y + 1) & ch, 'stone', 1) for y in range(18, 40, 5)]; p.flat(p.rect(74, 10, 92, 14), 'stone', 4); p.flat(p.rect(74, 13, 92, 14), 'stone', 1)
    roof = p.poly([(4, 56), (30, 20), (86, 20), (112, 56)]); p.seam(roof, 'wood_dark', 0); p.lay(roof, 'wood_dark', .8 - (p.xx - 58) * .004, lo=1, hi=3); [p.flat(p.line((int(58 + (x - 58) * .52), 20), (x, 56)) & roof, 'wood_dark', 0) for x in range(12, 112, 11)]
    s = p.poly([(4, 52), (28, 17), (70, 16), (74, 24), (64, 30), (68, 38), (54, 41), (46, 50), (34, 47), (22, 55), (10, 53)]); p.seam(s, SN, 1); p.lay(s, SN, .98 - (p.yy - 16) * .009 - (p.xx - 20) * .002, lo=4, hi=7); s2 = p.poly([(94, 34), (108, 52), (104, 55), (98, 48), (90, 50), (88, 40)]); p.seam(s2, SN, 1); p.lay(s2, SN, .6, lo=4, hi=6)              # what is left of the snow
    for x, l in ((14, 6), (21, 9), (30, 5), (92, 8), (100, 6)): p.flat(p.poly([(x, 56), (x + 3, 56), (x + 1.4, 56 + l)]), 'ice', 3); p.px(x, 57, 'foam', 2)
    d = p.rect(38, 66, 58, f + 1); p.flat(p.grow(d, 2, True) & (p.yy < f + 1), 'wood_light', 2); p.flat(d, 'ember', 1); p.flat(p.rect(41, 68, 58, f + 1), 'ember', 2); p.lay(p.rect(44, 72, 58, f - 2), 'fire', 1 - np.hypot(p.xx - 52, (p.yy - 90) * .7) / 16, lo=1, hi=4); o = p.poly([(38, 66), (27, 69), (27, f + 3), (38, f + 1)]) & (p.yy < f + 1); p.seam(o, 'wood', 0); p.lay(o, 'wood', .6, lo=3, hi=3); [p.flat(p.line((x, 68), (x, f)) & o, 'wood', 1) for x in (30, 34)]; p.flat(p.rect(28, 82, 30, 86), 'iron', 4)
    q = p.rect(70, 66, 90, 80); p.flat(p.grow(q, 2, True), 'wood_light', 2); p.flat(p.grow(q), 'wood', 0); p.flat(q, 'light_warm', 0); p.flat(p.rect(70, 66, 90, 70), 'light_warm', 1); p.flat(p.rect(79, 66, 81, 80) | p.rect(70, 72, 90, 73), 'wood', 2); snowline(p, p.rect(67, 82, 93, 85), 2)
    for x, c in ((95, 'cloth_red'), (101, 'cloth_white')): p.flat(p.rect(x, 64, x + 1, 66), 'iron', 4); p.flat(p.rect(x - 2, 66, x + 4, 84), c, 3); p.flat(p.rect(x - 2, 80, x + 4, 82), 'cloth_blue', 3); p.flat(p.rect(x + 2, 66, x + 4, 84), c, 2)
    [snowbank(p, x, f, a, b) for x, a, b in ((14, 12, 7), (82, 22, 6), (106, 8, 5))]; st = p.rect(36, f - 3, 62, f + 1); p.flat(st, 'stone', 4); p.flat(st & (p.yy > f - 1), 'stone', 2); p.shadow(56, f + 1, 44, 1.6)


def boot(p, x, f, s, c, flip=False):
    """One boot from the side, s times ten pixels tall."""
    h = 10 * s; w = 4.4 * s; sg = -1 if flip else 1; m = p.poly([(x, f - h), (x + sg * w, f - h), (x + sg * w, f - h * .42), (x + sg * w * 2.1, f - h * .26), (x + sg * w * 2.2, f + 1), (x, f + 1)]); p.seam(m, c, 0); p.lay(m, c, .85 - (p.yy - f + h) / h * .5, lo=1, hi=3); p.flat(m & (p.yy > f - .6), 'bark_dark', 1); t = p.rect(min(x, x + sg * w), f - h - 1, max(x, x + sg * w), f - h + 1.4 * s); p.flat(t, 'fur_cream', 3)


@pad('wb_boots', 88, 24, foot=[5, 1])
def _(p):
    """Five pairs, side by side: big ones, two small ones, one with bells on."""
    f = p.h - 4
    for x, s, c in ((4, 1.3, 'leather'), (13, 1.3, 'leather'), (27, .9, 'cloth_red'), (34, .9, 'cloth_red'), (44, 1.1, 'cloth_blue'), (52, 1.1, 'cloth_blue'), (64, .7, 'cloth_green'), (70, .7, 'cloth_green')): boot(p, x, f, s, c)
    [p.px(x, f - 5, 'gold', 4) for x in (32, 39)]; snowbank(p, 40, f, 38, 1.8); p.shadow(42, f + 1, 38, 1.6)


@pad('wb_bigboots', 64, 48, foot=[3, 1])
def _(p):
    """And one more pair. Nobody has come out to say whose they are."""
    f = p.h - 4; boot(p, 6, f, 3.3, 'bark'); boot(p, 30, f, 3.3, 'bark'); [p.flat(p.rect(x + 2, y, x + 13, y + 1), 'straw', 2) for x in (6, 30) for y in (f - 24, f - 18)]; [p.flat(p.rect(x, f - 2, x + 28, f + 1) & p.on, 'bark_dark', 1) for x in (6, 30)]; q = p.rect(38, f - 11, 44, f - 6); p.flat(q, 'cloth_blue', 3); snowbank(p, 30, f, 28, 3); p.shadow(32, f + 1, 28, 2.4)


# ------------------------------------------------------------------ the dog camp
def husky(name, coat, lo, hi, pale='cloth_white', flip=False):
    @pad(name, 42, 26, foot=[1, 1])
    def _(p):
        """Asleep, nose under tail, in a hole just the size of a dog."""
        f = p.h - 4; h = p.ell(21, f - 2, 18, 6) & (p.yy < f + 1); p.flat(h, SN, 3); p.flat(h & ~p.move(h, 0, 2), SN, 2); b = p.ell(21, f - 7, 13.4, 8) & (p.yy < f); p.seam(b, coat, 0); p.lay(b, coat, p.ballf(16, f - 12, 17, 12) + .08 * p.field(3, 3, 2), lo=lo, hi=hi)
        t = p.stroke([(33, f - 6), (28, f - 2), (17, f - 2), (12, f - 5)], 3.6, 2.2); p.seam(t, coat, 0); p.lay(t, coat, p.tubef(t), lo=lo, hi=hi); p.flat(p.ell(12, f - 5, 2.4, 2), pale, 3); H = p.ell(11, f - 9, 5.6, 4.8); p.seam(H, coat, 0); p.lay(H, coat, p.ballf(9, f - 11, 7, 6), lo=lo, hi=hi); p.flat(p.ell(10, f - 7, 3.6, 2.4), pale, 3); [p.flat(p.poly([(x, f - 12), (x + 1.5, f - 17), (x + 4, f - 12)]), coat, lo) for x in (7, 12)]; p.flat(p.rect(8, f - 10, 11, f - 9), 'ink', 1); p.flat(p.rect(5, f - 8, 7, f - 6), 'ink', 1)
        e = p.ell(21, f + .5, 19, 3) & (p.yy > f - 1.6) & (p.yy < f + 1); p.flat(e, SN, 6); p.flat(e & (p.yy > f), SN, 4); w = b & ~p.move(b, 0, 2) & (p.field(6, 4, 2) > .1) & (p.xx > 14); p.flat(w, SN, 6)
        if flip:
            for q in ('r', 's', 'a', 'noline'): setattr(p, q, getattr(p, q)[:, ::-1].copy())
husky('wb_husky_a', 'slate', 1, 4); husky('wb_husky_b', 'fur_fox', 1, 4, flip=True); husky('wb_husky_c', 'cloth_white', 1, 3)


def husky_up(p, tail=None):
    f = p.h - 4; c = 'slate'; t = p.stroke([(27, f - 6), *(tail or ((32, f - 12), (29, f - 19)))], 2.8, 2.); p.lay(t, c, p.tubef(t), lo=1, hi=4) if tail else None; b = p.blob([(9, f + 1), (9, f - 12), (13, f - 22), (21, f - 22), (27, f - 12), (28, f + 1)], 2) & (p.yy < f + 1); p.lay(b, c, p.ballf(13, f - 18, 17, 20), lo=1, hi=4); k = p.blob([(12, f - 20), (20, f - 20), (20, f - 6), (15, f - 2), (11, f - 8)], 2); p.flat(k, 'cloth_white', 3); [p.flat(p.rect(x, f - 9, x + 4, f + 1), 'cloth_white', 3 - i) for i, x in enumerate((11, 17))]; p.flat(p.rect(15, f - 9, 16, f + 1), c, 1)
    H = p.ell(16, f - 27, 8, 7); p.seam(H, c, 0); p.lay(H, c, p.ballf(13, f - 30, 10, 9), lo=1, hi=4); [p.flat(p.poly([(x, f - 32), (x + d, f - 40), (x + 5, f - 32)]), c, s) for x, d, s in ((9, 1, 3), (18, 4, 1))]; p.flat(p.ell(16, f - 24, 6, 4) | p.ell(12.5, f - 29, 2, 1.6) | p.ell(19.5, f - 29, 2, 1.6), 'cloth_white', 3); [p.flat(p.rect(x, f - 28, x + 2, f - 26), CB, 2) for x in (12, 18)]; [p.px(x, f - 28, 'ink', 0) for x in (13, 18)]; p.flat(p.rect(14, f - 25, 18, f - 23), 'ink', 1); p.flat(p.rect(15, f - 21, 18, f - 17), 'cloth_pink', 2); s = p.rect(9, f - 21, 24, f - 18) & ~p.rect(15, f - 21, 18, f - 17); p.flat(s, 'cloth_red', 2); snowbank(p, 18, f, 14, 2); p.shadow(18, f + 1, 10, 1.6)


@pad('wb_husky_up', 36, 44, foot=[1, 1])
def _(p):
    """The one that is supposed to be on watch."""
    husky_up(p)
@part('wb_husky_up', 0, 0, 36, 44, 3, [[0, 2.4], [1, .1], [2, .13], [1, .1], [0, .12], [1, .1], [2, .13], [1, .1], [0, .12], [1, .1], [2, .13], [1, .1], [0, 3.6]])
def _(p, k): husky_up(p, (((31, p.h - 16), (27, p.h - 23)), ((32, p.h - 16), (30, p.h - 23)), ((32.5, p.h - 15), (32, p.h - 21)))[k])      # his tail, now and then


@pad('wb_dogsled', 104, 56, foot=[5, 1])
def _(p):
    """A sled packed by somebody who has done it a thousand times: a stove, a tent, a drum of fish, a lantern on the back."""
    f = p.h - 4; r = p.curve((8, f - 12), (4, f - 6), (12, f - 1), (92, f - 1)) | p.curve((8, f - 13), (4, f - 7), (12, f - 2), (92, f - 2)); p.flat(r, 'wood_light', 3); p.flat(p.line((12, f), (94, f)), 'wood_light', 1); [p.lay(p.rect(x, f - 11, x + 3, f - 1), 'wood', .6, lo=2, hi=3) for x in (22, 48, 76)]; d = p.poly([(8, f - 14), (88, f - 15), (90, f - 11), (12, f - 10)]); p.seam(d, 'wood', 0); p.lay(d, 'wood', .9 - (p.yy - f + 15) * .14, lo=2, hi=4)
    h = p.stroke([(88, f - 12), (92, f - 28), (100, f - 38)], 1.6, 1.4, False); p.lay(h, 'wood', .7, lo=2, hi=4); p.flat(p.line((90, f - 20), (78, f - 15)), 'wood', 2)
    for x, y, w, t, c, s in ((20, f - 31, 24, 17, 'cloth_brown', 1), (60, f - 34, 22, 20, 'wood_light', 1)): m = p.rrect(x, y, x + w, y + t, 2); p.seam(m, c, 0); p.lay(m, c, .9 - (p.xx - x) / w * .4 - (p.yy - y) / t * .2, lo=1, hi=3)
    p.flat(p.rect(60, f - 28, 82, f - 26) | p.rect(60, f - 20, 82, f - 18), 'iron', 2); b = p.xx * 0 > 1; m = p.ell(52, f - 23, 10, 9.6) & (p.yy < f - 14); p.seam(m, 'cloth_blue', 0); p.lay(m, 'cloth_blue', p.ballf(48, f - 28, 13, 12), lo=1, hi=3); p.flat(p.curve((44, f - 27), (52, f - 25), (60, f - 27)) & m, 'cloth_blue', 0); k = p.poly([(22, f - 38), (42, f - 37), (43, f - 31), (20, f - 31)]); p.seam(k, 'cloth_red', 0); p.lay(k, 'cloth_red', .8, lo=2, hi=3); [p.flat(p.rect(x, f - 38, x + 2, f - 31) & k, 'cloth_yellow', 3) for x in (27, 35)]
    for a, b_ in (((22, f - 15), (40, f - 39)), ((44, f - 15), (24, f - 39)), ((46, f - 14), (62, f - 35)), ((62, f - 14), (46, f - 30))): p.flat(p.line(a, b_) & p.on, 'straw', 2)
    p.flat(p.rect(96, f - 35, 97, f - 31), 'iron', 2); p.flat(p.rect(93, f - 31, 100, f - 22), 'iron', 1); p.flat(p.rect(94, f - 30, 99, f - 23), 'light_warm', 2); snowline(p, p.rect(20, f - 39, 44, f - 34) & p.on, 1); snowline(p, p.rect(60, f - 35, 82, f - 30) & p.on, 1, 3); p.shadow(50, f + 1, 44, 2.4)


@pad('wb_dogbowls', 66, 22, foot=[4, 1])
def _(p):
    """Four bowls, each with a picture so there is no arguing: a fish, a bone, a star, and one that is just a dumpling."""
    f = p.h - 4
    for i, (x, c) in enumerate(((10, 'cloth_blue'), (25, 'cloth_red'), (40, 'cloth_green'), (55, 'cloth_yellow'))):
        m = p.poly([(x - 7, f - 9), (x + 7, f - 9), (x + 5, f + 1), (x - 5, f + 1)]); p.seam(m, c, 0); p.cyl(m, c, x - 7, x + 7, lo=1, hi=3); p.flat(p.ell(x, f - 9, 7, 2), c, 3); p.flat(p.ell(x, f - 9, 5.4, 1.3), 'bark', 2); w = 'cloth_white'
        p.art(x - 4, f - 6, (('.#..#...', '########', '.#..#...'), ('#......#', '.######.', '#......#'), ('...##...', '.######.', '..#..#..'), ('..####..', '.######.', '..####..'))[i], {'#': (w, 4)})
    p.shadow(33, f + 1, 29, 1.8)


# ------------------------------------------------------------------ the third igloo
def dome(p, cx, f, rx, ry, cut=None):
    m = p.ell(cx, f, rx, ry) & (p.yy < f + 1); m = m if cut is None else m & cut; p.lay(m, SN, p.ballf(cx - rx * .3, f - ry * .6, rx * 1.35, ry * 1.25, .2), lo=3, hi=7, clean=9)
    n = 6; ys = [f - ry * math.sin(k * math.pi / 2 / n * .98) for k in range(n)]
    for k, y in enumerate(ys[1:], 1): w = rx * math.sqrt(max(0, 1 - ((f - y) / ry) ** 2)); q = p.curve((cx - w, y), (cx, y + (n - k) * .8 + 2), (cx + w, y)) & m; p.flat(q, 'ice', 1); p.flat(p.move(q, 0, 1) & m, SN, 7)
    for k in range(n):
        a = f if k == 0 else ys[k]; b = ys[k + 1] if k + 1 < n else f - ry
        for j in range(-6, 7):
            t = (j + (k % 2) * .5) / 6.2
            if abs(t) > 1: continue
            wa, wb = [rx * math.sqrt(max(0, 1 - ((f - z) / ry) ** 2)) for z in (a, b)]; p.flat(p.line((int(cx + math.sin(t * 1.5) * wa), int(a + 3 - k * .4)), (int(cx + math.sin(t * 1.5) * wb), int(b + 4 - k * .4))) & m, 'ice', 1)
    return m


@pad('wb_igloo', 124, 90, foot=[6, 2], lights=[['window', 58, 74, 1.4], ['candle', 58, 62, 1.1]])
def _(p):
    """An igloo with a brick chimney, a mat and a lamp. The roof has begun to drip, but only a little."""
    f = p.h - 4; c = 62; ch = p.rect(82, 10, 96, 50); p.cyl(ch, 'clay', 82, 96, lo=1, hi=4); [p.flat(p.rect(82, y, 96, y + 1), 'clay', 0) for y in range(15, 50, 5)]; [p.flat(p.rect(x, y, x + 1, y + 5) & ch, 'clay', 0) for i, y in enumerate(range(15, 48, 5)) for x in ((86, 92) if i % 2 else (89,))]; k = p.rect(80, 8, 98, 13); p.seam(k, 'clay', 0); p.flat(k, 'clay', 4); snowline(p, k, 2)
    m = dome(p, c, f, 52, 62); p.flat(p.ell(89, 43, 10, 4) & m, SN, 3)
    t = p.ell(50, f, 21, 27) & (p.yy < f + 1); p.seam(t, 'ice', 1); p.lay(t, SN, p.ballf(42, f - 18, 28, 30, .2), lo=3, hi=7); 
    for a in np.arange(-1.3, 1.4, .43): p.flat(p.line((int(50 + 14 * math.sin(a)), int(f - 19 * math.cos(a))), (int(50 + 21 * math.sin(a)), int(f - 27 * math.cos(a)))) & t, 'ice', 1)
    o = p.ell(50, f, 14, 20) & (p.yy < f + 1); p.flat(p.grow(o) & t, 'ice', 0); p.flat(o, 'ember', 1); p.lay(p.ell(50, f + 2, 12, 17) & (p.yy < f + 1), 'light_warm', .3 + (p.yy - f + 16) / 24, lo=0, hi=1); d = p.poly([(50, f - 20), (64, f - 8), (64, f + 1), (56, f + 1), (54, f - 12)]) & o; p.flat(d, 'cloth_red', 2); p.flat(d & (p.xx < 58), 'cloth_red', 3)      # a curtain, pulled back
    for x, l in ((30, 6), (74, 7), (95, 5)): y = f - 62 * math.sqrt(1 - ((x - c) / 52) ** 2) + 9; p.flat(p.poly([(x - 1, y), (x + 2, y), (x + .5, y + l)]), 'ice', 3)
    p.flat(p.rect(71, f - 34, 78, f - 33), 'iron', 2); p.flat(p.rect(72, f - 33, 78, f - 24), 'iron', 1); p.flat(p.rect(73, f - 32, 77, f - 25), 'light_warm', 2); q = p.poly([(36, f - 2), (66, f - 2), (68, f + 1), (34, f + 1)]); p.flat(q, 'cloth_blue', 2); p.flat(p.rect(34, f - 1, 68, f), 'cloth_yellow', 3)
    snowbank(p, 14, f, 13, 6); snowbank(p, 104, f, 14, 7); p.shadow(c, f + 1, 44, 1.4)


@pad('wb_igloo_old', 100, 52, foot=[5, 1])
def _(p):
    """What is left of the second one: half the wall, the hole where the pipe went, a sheet of ice where the floor was."""
    f = p.h - 4; e = p.ell(52, f - 5, 44, 8) & (p.yy < f + 1); p.flat(e, 'ice', 2); p.flat(e & ~p.move(e, 0, 2), 'ice', 1); [p.flat(p.rect(x, y, x + l, y + 1) & e, 'foam', 1) for x, y, l in ((40, f - 8, 12), (62, f - 5, 9), (30, f - 3, 8))]
    cut = p.yy > f - 34 + 5 * np.sin(p.xx * .21) + np.abs(p.xx - 34) * .42; dome(p, 50, f - 4, 42, 46, cut & (p.xx < 80)); r = p.on & ~p.move(p.on, 0, 1) & (p.yy > f - 40) & (p.yy < f - 9); p.flat(r & (p.r == RN.index(SN)), SN, 7)
    s = p.rect(64, f - 34, 69, f - 5); p.seam(s, 'iron', 0); p.cyl(s, 'iron', 64, 69, lo=1, hi=5); b = p.rrect(58, f - 16, 76, f - 3, 2); p.seam(b, 'iron', 0); p.cyl(b, 'iron', 58, 76, lo=1, hi=4); p.flat(p.rect(63, f - 11, 71, f - 6), 'ink', 1); p.flat(p.rect(62, f - 36, 71, f - 33), 'iron', 4); snowline(p, p.rect(62, f - 36, 71, f - 33), 1)      # the stove, which was the trouble
    [p.ball(p.rrect(x, f - 6 + d, x + 9, f + 1, 1), SN, x + 2, f - 5, 9, 8, lo=3, hi=7) for x, d in ((82, 0), (4, 1), (88, 3))]; snowbank(p, 16, f, 13, 3.4); p.shadow(52, f + 1, 34, 1.4)


@pad('wb_stove', 40, 48, foot=[1, 1])
def _(p):
    """The first one: a stove, standing by itself in a ring of ice."""
    f = p.h - 4; e = p.ell(20, f - 3, 18, 5) & (p.yy < f + 1); p.flat(e, 'ice', 2); p.flat(e & ~p.move(e, 0, 1), 'ice', 1); [p.flat(p.rect(x, f - 3, x + 3, f - 1), 'iron', 1) for x in (11, 26)]; b = p.rrect(9, f - 18, 31, f - 3, 2); p.seam(b, 'iron', 0); p.cyl(b, 'iron', 9, 31, lo=1, hi=4); p.flat(p.rect(7, f - 20, 33, f - 17), 'iron', 4); p.flat(p.rect(14, f - 13, 26, f - 6), 'ink', 1); s = p.rect(18, f - 42, 23, f - 20); p.seam(s, 'iron', 0); p.cyl(s, 'iron', 18, 23, lo=1, hi=5); p.flat(p.rect(16, f - 43, 25, f - 40), 'iron', 3); snowline(p, p.rect(7, f - 20, 33, f - 17), 2); snowline(p, p.rect(16, f - 43, 25, f - 40), 1); p.shadow(20, f + 1, 15, 2)


RN = list(RAMPS)


# ------------------------------------------------------------------ the skater's drawing
@pad('wb_skatepond', 200, 124, lies=True)
def _(p):
    """A pond, and on it, in one line that never lifts, a swan."""
    c, d = 100, 62; n = p.field(4, 6, 3); m = p.blob([(8, 60), (18, 28), (52, 12), (100, 6), (150, 12), (186, 34), (194, 66), (176, 96), (130, 114), (80, 118), (34, 104), (12, 84)], 2); b = p.grow(m, 3); p.flat(b & ~m, SN, 3, line=False); p.flat(b & ~p.grow(m, 1) & (n > -.2), SN, 5, line=False); D = ndimage.distance_transform_edt(m); p.lay(m, 'ice', 1 - D / 60 + .05 * n, lo=2, hi=3, cuts=[.62], clean=16); p.flat(m & ~p.move(m, 0, 3), 'ice', 1, line=False); p.noline |= m
    for x, y, l in ((24, 74, 22), (150, 30, 18), (160, 92, 16), (54, 24, 14), (96, 104, 20)): z = p.poly([(x, y), (x + l, y - 7), (x + l + 4, y - 6), (x + 4, y + 1)]) & m; p.flat(z, 'ice', 4, line=False)
    def cut_(pts, w=1): q = p.path_(curve_pts(pts)) & m; q = q | p.move(q, 0, 1) if w > 1 else q; p.flat(p.move(q, 1, 1) & m, 'ice', 1, line=False); p.flat(q, 'foam', 2, line=False)
    cut_([(28, 92), (56, 97), (100, 98), (140, 90), (160, 72), (166, 56), (150, 62), (134, 60), (120, 70), (100, 76), (86, 70), (82, 54), (90, 40), (92, 28), (84, 19), (72, 19), (64, 27), (54, 31), (66, 32), (74, 31), (80, 36), (76, 48), (66, 62), (62, 78), (72, 90), (92, 95)], 2)
    cut_([(98, 74), (116, 62), (138, 48), (160, 42)]); cut_([(106, 82), (124, 72), (146, 60)]); cut_([(114, 88), (130, 80), (148, 72)]); cut_([(26, 100), (44, 103), (62, 100), (80, 104), (98, 101), (116, 104), (134, 99)]); q = p.ell(74, 24, 1.6, 1.4); p.flat(q, 'ice', 0, line=False)
    for x, y in ((34, 76), (40, 79), (33, 81)): e = p.ell(x + .5, y + .5, 2.6, 1.9); p.flat(p.move(e, 1, 1), 'ice', 1, line=False); p.flat(e, 'gold', 3, line=False); p.flat(e & (p.xx + p.yy < x + y + 1), 'gold', 5, line=False)                       # somebody's lucky coins, down in the ice
    p.noline[:] = True


@pad('wb_skates', 32, 46, foot=[1, 1])
def _(p):
    """A pair of skates hung up by their laces, still wet."""
    f = p.h - 4; m = p.rect(13, 6, 18, f + 1); p.cyl(m, 'wood', 13, 18, lo=1, hi=4); snowline(p, p.rect(11, 5, 20, 8), 2); p.flat(p.line((15, 11), (9, 18)) | p.line((16, 11), (23, 20)), 'cloth_white', 3)
    for x, y, sg in ((8, 28, -1), (24, 30, 1)): a = p.poly([(x - 3, y - 10), (x + 3, y - 10), (x + 3, y - 3), (x + sg * 8, y - 1), (x + sg * 8, y + 2), (x - sg * 3, y + 2)]); p.seam(a, 'cloth_red', 0); p.lay(a, 'cloth_red', .8 - (p.yy - y + 10) * .05, lo=1, hi=3); p.flat(p.rect(x - 3, y - 11, x + 3, y - 9), 'fur_cream', 3); p.flat(p.rect(min(x - sg * 4, x + sg * 9), y + 4, max(x - sg * 4, x + sg * 9), y + 5), 'steel', 5); [p.px(x + sg * t, y + 3, 'steel', 2) for t in (-1, 5)]
    snowbank(p, 16, f, 11, 3); p.shadow(16, f + 1, 10, 1.8)


# ------------------------------------------------------------------ hanging out the lights
SHEETS_ = ((24, 26, 50, ('magic_green', 'magic_teal')), (54, 28, 46, ('magic_teal', 'magic_green')), (86, 26, 48, ('magic_blue', 'magic_violet')), (116, 24, 52, ('magic_pink', 'magic_violet')))
LINE_ = curve_pts([(16, 12), (48, 19), (82, 21), (116, 19), (148, 12)])


@pad('wb_lightline', 164, 88, foot=[9, 1], legs=[-4, 4], lights=[['glowshroom', 38, 44, 1.5], ['glowshroom', 68, 48, 1.5], ['magic', 98, 48, 1.5], ['magic', 128, 44, 1.4]])
def _(p):
    """A washing line with the northern lights on it: four lengths, still a little damp, letting go of their color."""
    f = p.h - 4; p.flat(p.path_(LINE_), 'cloth_white', 2)
    for x, sg in ((15, -1), (148, 1)):
        m = p.rect(x - 2, 8, x + 3, f - 2); p.seam(m, 'wood', 0); p.cyl(m, 'wood', x - 2, x + 3, lo=1, hi=4); a = p.rect(x - 8, 10, x + 9, 14); p.seam(a, 'wood', 0); p.lay(a, 'wood', .8, lo=2, hi=4); snowline(p, a | p.rect(x - 2, 7, x + 3, 10), 2, x); snowbank(p, x, f, 11, 4)
    p.shadow(16, f + 1, 10, 1.8); p.shadow(149, f + 1, 10, 1.8)
@part('wb_lightline', 22, 8, 120, 70, 8, .19, line=False)
def _(p, n):                                                           # a slow wave runs through them from left to right, and their colors run up and down with it
    Y = {x: y for x, y in LINE_}; ph = n / 8 * 2 * math.pi
    for i, (x0, w, l, R_) in enumerate(SHEETS_):
        for x in range(x0, x0 + w):
            u = x - x0; y0 = Y.get(x, 18) + 1; hem = y0 + l + 3.0 * math.sin(u * .55 + i * 1.3 - ph) + 1.6 * math.sin(u * 1.3 + i); fold = math.sin(u * .55 + i * 1.3 + .8 - ph); up = .07 * math.sin(ph + i * 1.7 + u * .12)
            for y in range(int(y0), int(hem)):
                t = (y - y0) / l; r_ = R_[0] if t < .55 + up + .10 * fold else R_[1]; s = 4 if t < .10 else 3 if t < .34 + up + .08 * fold else 2 if t < .74 + up + .1 * fold else 1
                if fold < -.55 and s > 1: s -= 1
                p.r[min(p.h - 1, y), x] = RN.index(r_); p.s[min(p.h - 1, y), x] = s; p.a[min(p.h - 1, y), x] = 255
        [p.flat(p.rect(x, Y.get(x, 18) - 2, x + 2, Y.get(x, 18) + 4), 'wood_light', 3) for x in (x0 + 2, x0 + w - 4)]


@pad('wb_lightbasket', 42, 36, foot=[1, 1], lights=[['glowshroom', 21, 12, .9]])
def _(p):
    """A basket of it, folded."""
    f = p.h - 4
    for y, c, s, x0, x1 in ((f - 19, 'magic_green', 3, 9, 33), (f - 23, 'magic_teal', 3, 8, 32), (f - 27, 'magic_violet', 3, 11, 33)): q = p.rrect(x0, y, x1, y + 5, 2); p.seam(q, c, 0); p.flat(q, c, s); p.flat(p.rect(x0 + 2, y, x1 - 4, y + 1), c, 4); p.flat(p.rect(x0 + 1, y + 4, x1 - 1, y + 5) & q, c, 1)
    b = p.poly([(5, f - 15), (37, f - 15), (33, f + 1), (9, f + 1)]); p.seam(b, 'straw', 0); p.lay(b, 'straw', .8 - (p.xx - 5) * .012, lo=1, hi=3); [p.flat(p.rect(x + (j % 2) * 3, y, x + 2 + (j % 2) * 3, y + 3) & b, 'straw', 1) for j, y in enumerate(range(f - 12, f, 3)) for x in range(6, 38, 6)]; p.flat(p.rect(4, f - 16, 38, f - 13), 'straw', 3); p.flat(p.rect(4, f - 14, 38, f - 13), 'straw', 1); snowbank(p, 21, f, 17, 1.8); p.shadow(21, f + 1, 16, 2)


# ------------------------------------------------------------------ the frozen words
def bubble(p, x, y, kind, ramp='cloth_white'):
    """Something somebody said, 11 x 9, frozen as it left the mouth."""
    m = p.rrect(x, y, x + 11, y + 7, 2) | p.poly([(x + 2, y + 6), (x + 5, y + 6), (x + 2, y + 10)]); p.flat(m, ramp, 3); p.flat(m & (p.yy > y + 5.9), ramp, 2); q = ('ink', 2) if ramp in ('cloth_white', 'cloth_yellow') else ('cloth_white', 4)
    G = {'!': ('.#.', '.#.', '.#.', '...', '.#.'), '?': ('##.', '..#', '.#.', '...', '.#.'), '.': ('.......', '.......', '#..#..#'), 'h': ('.#.#.', '#####', '.###.', '..#..'), 'n': ('..##', '..#.', '..#.', '###.', '##..'), 'z': ('###..', '..#..', '.#.##', '###.#'), 'w': ('##.##.#', '.......', '#.##.##')}[kind]
    p.art(x + (11 - len(G[0])) // 2, y + 1 + (5 - len(G)) // 2, G, {'#': q})


@pad('wb_wordshelves', 136, 94, foot=[8, 1], lights=[['crystal', 68, 46, 1.4]])
def _(p):
    """Shelves of ice blocks, and in each block something that somebody said on a very cold day."""
    f = p.h - 4; r = p.rng; xs = [(8, 14), (47, 6), (87, 10)]; W_ = [('!', 'cloth_red'), ('.', 'cloth_white'), ('?', 'cloth_white'), ('h', 'cloth_pink'), ('w', 'cloth_white'), ('n', 'cloth_teal'), ('w', 'cloth_yellow'), ('z', 'cloth_blue'), ('.', 'cloth_white'), ('?', 'cloth_yellow'), ('w', 'cloth_white'), ('!', 'cloth_white'), ('h', 'cloth_red')]; k = 0
    for i, (x0, y0) in enumerate(xs):                                 # three cases, side by side
        w = 39; O = p.rect(x0, y0, x0 + w + 1, f + 1); p.lay(O, 'ice', .78 - (p.xx - x0) / w * .3, lo=1, hi=3); n = (f - y0 - 4) // 19
        for j in range(n):
            y = y0 + 4 + j * 19; b = p.rect(x0 + 3, y, x0 + w - 2, y + 16); p.flat(b, CB, 0); p.flat(p.rect(x0 + 3, y, x0 + w - 2, y + 2), 'cloth_navy', 0)
            for u in range(2):
                x = x0 + 4 + u * 17; e = p.rect(x, y + 2, x + 15, y + 16); k += 1
                if (i, j, u) in ((1, 2, 1), (2, 0, 0)): p.flat(p.ell(x + 7, y + 15.4, 6, 1.2) & b, 'water', 5); continue      # one has gone to be thawed, one has thawed by itself
                p.flat(e, 'ice', 2); p.flat(p.rect(x, y + 2, x + 15, y + 4), 'ice', 4); p.flat(p.rect(x + 13, y + 4, x + 15, y + 16), 'ice', 1); p.flat(p.rect(x, y + 4, x + 1, y + 16), 'ice', 3); q = W_[(k * 4 + i) % 13]; bubble(p, x + 2, y + 5, q[0], q[1]); p.flat(p.line((x + 3, y + 4), (x + 1, y + 9)), 'foam', 2)
            p.flat(p.rect(x0 + 1, y + 16, x0 + w, y + 17), 'ice', 4); p.flat(p.rect(x0 + 1, y + 18, x0 + w, y + 19), 'ice', 1)
        p.flat(p.rect(x0, y0, x0 + 1, f + 1), 'ice', 4); p.flat(p.rect(x0 + w, y0, x0 + w + 1, f + 1), 'ice', 0); snowline(p, p.rect(x0, y0, x0 + w + 1, y0 + 4), 3, i + 2); [p.flat(p.poly([(x, y0 + 5), (x + 3, y0 + 5), (x + 1.5, y0 + 5 + l)]), 'ice', 4) for x, l in ((x0 + 1, 5), (x0 + 18, 7), (x0 + 35, 4))]
    [snowbank(p, x, f, a, b) for x, a, b in ((12, 11, 5), (66, 14, 3), (126, 9, 6))]; p.shadow(66, f + 1, 54, 1.6)


@pad('wb_thawdesk', 60, 52, foot=[2, 1], lights=[['candle', 44, 12, 1.1]])
def _(p):
    """A desk, a candle, one block coming slowly out of the ice, a bowl for the drips, a book to write it down in."""
    f = p.h - 4; [p.cyl(p.rect(x, f - 14, x + 4, f + 1), 'wood', x, x + 4, lo=1, hi=4) for x in (6, 48)]; t = p.rect(3, f - 18, 56, f - 13); p.seam(t, 'wood', 0); p.lay(t, 'wood', .95 - (p.yy - f + 18) / 6, lo=2, hi=5)
    b = p.blob([(8, f - 17), (8, f - 34), (13, f - 39), (30, f - 39), (33, f - 34), (32, f - 17)], 1) & (p.yy < f - 17); p.seam(b, 'ice', 0); p.flat(b, 'ice', 2); p.flat(b & (p.yy < f - 35), 'ice', 4); p.flat(b & (p.xx > 29), 'ice', 1); q = p.rrect(11, f - 33, 28, f - 22, 2) | p.poly([(14, f - 23), (18, f - 23), (14, f - 18)]); p.flat(p.grow(q) & b, 'ice', 1); p.flat(q, 'cloth_white', 4); p.write(13, f - 31, 'WHAT', 'ink', 2) if False else [p.flat(p.rect(x, y, x + w_, y + 1), 'ink', 2) for x, y, w_ in ((14, f - 30, 5), (20, f - 30, 6), (14, f - 27, 3), (18, f - 27, 7))]
    p.flat(p.line((10, f - 34), (9, f - 26)), 'foam', 2); p.flat(p.ell(45, f - 19, 5, 2), 'brass', 3); p.flat(p.rect(43, f - 30, 47, f - 19), 'cloth_white', 4); p.flat(p.rect(46, f - 30, 47, f - 19), 'cloth_white', 1); p.flat(p.ell(45, f - 34, 1.9, 3.4), 'fire', 4); p.px(45, f - 33, 'fire', 5); o = p.ell(20, f - 5, 8, 6) & (p.yy > f - 7) & (p.yy < f + 1); p.seam(o, 'copper', 0); p.cyl(o, 'copper', 12, 28, lo=1, hi=4); p.flat(p.ell(20, f - 7, 8, 2), 'copper', 4); p.flat(p.ell(20, f - 7, 6, 1.3), 'water', 5)
    z = p.poly([(34, f - 21), (41, f - 21), (40, f - 18), (33, f - 18)]); p.flat(z, 'ui_paper', 4); p.flat(p.rect(35, f - 20, 39, f - 19), 'ui_paper', 1); snowbank(p, 30, f, 25, 1.8); p.shadow(30, f + 1, 26, 2)


# ------------------------------------------------------------------ the mammoth
@pad('wb_mammoth', 152, 118, foot=[7, 2])
def _(p):
    """A mammoth, asleep on his feet, snow on his back, in a scarf that took one person eleven winters."""
    f = p.h - 4; R_ = 'fur_fox'; n = p.field(3, 2, 5); dk = 'bark'
    for x, w in ((36, 13), (96, 13)): l = p.poly([(x, f - 40), (x + w, f - 40), (x + w + 1, f + 1), (x - 1, f + 1)]); p.lay(l, dk, .5 + .1 * n, lo=1, hi=2)                                  # the far legs
    b = p.blob([(14, f - 34), (16, f - 62), (32, f - 78), (56, f - 80), (76, f - 86), (94, f - 88), (108, f - 72), (112, f - 44), (104, f - 26), (80, f - 24), (56, f - 22), (30, f - 24)], 2); p.lay(b, R_, p.ballf(48, f - 74, 76, 58, .20) + .13 * n, lo=0, hi=3, cuts=[.22, .46, .74], clean=5)
    for x in range(20, 108, 5):                                       # the long coat, hanging in locks
        y = f - 24 + 4 * math.sin(x * .7); l = 9 + (x * 7) % 9; q = p.poly([(x - 3, y - 6), (x + 4, y - 6), (x + 2, y + l - 6), (x, y + l)]); p.lay(q, R_, .5 - (x - 20) * .003 + .1 * ((x // 5) % 2), lo=0, hi=2)
    for x, w in ((20, 15), (80, 15)): l = p.poly([(x, f - 34), (x + w, f - 34), (x + w + 1, f + 1), (x - 1, f + 1)]); p.seam(l, R_, 0); p.lay(l, R_, p.cylf(x - 2, x + w) + .12 * n - .1, lo=0, hi=3); [p.flat(p.ell(x + 3 + k * 4.4, f - .5, 2, 2) & (p.yy < f + 1), 'bark_pale', 3) for k in range(3)]
    # the head, low, the trunk curled round, the tusks
    H = p.blob([(92, f - 74), (100, f - 90), (114, f - 96), (126, f - 88), (132, f - 70), (130, f - 52), (118, f - 44), (102, f - 48)], 2); p.seam(H, R_, 0); p.lay(H, R_, p.ballf(106, f - 86, 32, 36, .22) + .12 * n, lo=0, hi=3, cuts=[.2, .44, .72], clean=5)
    k = p.poly([(104, f - 94), (110, f - 101), (118, f - 101), (124, f - 93), (114, f - 90)]); p.lay(k, R_, .7 + .2 * n, lo=1, hi=3)
    T = p.stroke([(126, f - 60), (130, f - 40), (128, f - 20), (134, f - 8), (143, f - 12), (142, f - 20)], 7.6, 3.2); p.seam(T, R_, 0); p.lay(T, R_, p.tubef(T, 2.6) + .05 * n, lo=0, hi=3); path = curve_pts([(126, f - 60), (130, f - 40), (128, f - 20), (134, f - 8)]); [p.flat(p.line((x - 6, y), (x + 6, y + 1)) & T, R_, 0) for x, y in path[8::7]]
    for pts, a, c0 in (([(118, f - 48), (112, f - 28), (122, f - 14), (140, f - 24), (146, f - 42)], 4.2, 0), ([(130, f - 50), (134, f - 34), (144, f - 28), (149, f - 40)], 3.4, 1)): q = p.stroke(pts, a, 1.2); p.seam(q, 'fur_cream', 0); p.lay(q, 'fur_cream', p.tubef(q, 2.4) - c0 * .14, lo=1, hi=4)
    e = p.blob([(92, f - 78), (104, f - 78), (106, f - 62), (98, f - 52), (90, f - 60)], 2); p.seam(e, R_, 0); p.lay(e, R_, .46 + .14 * n, lo=0, hi=2); p.flat(p.curve((117, f - 70), (120, f - 68), (124, f - 70)), 'ink', 1); p.flat(p.line((116, f - 74), (124, f - 75)), R_, 0)
    # the scarf, twice round and down to the ground, with a fringe
    S = p.blob([(84, f - 82), (94, f - 58), (108, f - 42), (124, f - 42), (124, f - 33), (106, f - 32), (88, f - 48), (74, f - 78)], 2) & ~p.ell(98, f - 72, 6, 5); S |= p.poly([(84, f - 48), (100, f - 38), (96, f - 6), (80, f - 8)]); p.seam(S, 'cloth_red', 0); sw = p.ballf(88, f - 70, 54, 60, .3); p.lay(S, 'cloth_red', sw, lo=1, hi=3); band = (np.floor((p.yy * 1.0 + (p.xx - 84) * .5) / 6).astype(int) % 3 == 0); p.lay(S & band, 'cloth_white', sw, lo=1, hi=3); p.step(S & ((p.xx.astype(int) + p.yy.astype(int) * 2) % 5 == 0), -1, lo=1)
    [p.flat(p.rect(x, f - 8, x + 2, f - 2), 'cloth_white' if (x // 3) % 2 else 'cloth_red', 3 if (x // 3) % 2 else 2) for x in range(80, 97, 3)]
    # snow on his back and his head, a tail
    top = b & ~p.move(b, 0, 7) & (p.xx < 88); t = top & (p.field(9, 6, 3) > -.75) | (b & ~p.move(b, 0, 4) & (p.xx < 90)); p.lay(t, SN, .95 - (p.xx - 20) * .004, lo=5, hi=7); p.flat(t & ~p.move(t, 0, -1), SN, 3); kt = k & ~p.move(k, 0, 4); p.flat(kt, SN, 6); q = p.stroke([(16, f - 56), (8, f - 46), (9, f - 32)], 2.4, 1.6); p.seam(q, R_, 0); p.lay(q, R_, p.tubef(q), lo=0, hi=2); B = Pad(12, 11); 
    B.ball(B.ell(5, 6.4, 3.8, 2.8), 'cloth_red', 3, 5, 5, 4, lo=1); B.flat(B.ell(8.2, 4, 2.1), 'bark_pale', 2); B.px(9, 3, 'ink', 0); B.px(10, 4, 'gold', 3); B.ink(); p.stick(B, 50, f - 91)
    [snowbank(p, x, f, a, b_) for x, a, b_ in ((26, 14, 5), (58, 20, 3), (92, 16, 4), (134, 14, 3))]; [p.shadow(x, f + 1, 8, 1.8) for x in (28, 43, 88, 103)]


@pad('wb_yarn', 56, 50, foot=[2, 1])
def _(p):
    """The next ball of wool, and needles as long as oars."""
    f = p.h - 4
    for a, b in (((8, 4), (40, f - 6)), ((46, 4), (20, f - 4))): m = p.stroke([a, b], 1.4, 1.2, False); p.lay(m, 'wood_light', .8, lo=2, hi=4); p.ball(p.ell(a[0], a[1], 3), 'cloth_yellow', a[0] - 1, a[1] - 1, 4, 4, lo=2)
    m = p.ell(28, f - 14, 16, 15); p.seam(m, 'cloth_red', 0); p.ball(m, 'cloth_red', 22, f - 20, 22, 20, lo=1, hi=3)
    for k in range(5): p.flat(p.curve((13 + k * 3, f - 16 + k * 3), (26 + k * 2, f - 24 + k * 4), (42 - k, f - 18 + k * 3)) & m, 'cloth_red', 1); p.flat(p.curve((18 + k * 5, f - 28), (24 + k * 4, f - 14), (20 + k * 5, f - 1)) & m & (p.yy < f - 12), 'cloth_red', 3)
    p.flat(p.curve((42, f - 5), (50, f - 2), (46, f), (36, f)), 'cloth_red', 2); snowbank(p, 28, f, 18, 2.4); p.shadow(28, f + 1, 20, 2.4)


# ------------------------------------------------------------------ ice cream
@pad('wb_icecream', 96, 94, foot=[4, 1])
def _(p):
    """A cart of ice cream, six kinds, freshly painted, in the coldest place there is."""
    f = p.h - 4; x0, x1 = 16, 80; b = p.rrect(x0, f - 36, x1, f - 8, 3); p.lay(b, 'cloth_white', .82 - (p.xx - x0) * .005, lo=2, hi=4); [p.flat(p.rect(x, f - 36, x + 8, f - 8) & b, 'cloth_pink', 3 if x < 56 else 2) for x in range(x0 + 8, x1, 16)]; q = p.rrect(34, f - 30, 62, f - 13, 2); p.seam(q, 'cloth_teal', 0); p.flat(q, 'cloth_teal', 4)
    p.flat(p.poly([(43, f - 23), (53, f - 23), (48, f - 14)]), 'wheat', 3); p.flat(p.line((45, f - 21), (49, f - 16)) | p.line((51, f - 21), (47, f - 16)), 'wheat', 1); p.flat(p.ell(48, f - 24.5, 5, 4) & (p.yy < f - 22), 'cloth_pink', 3); p.px(48, f - 29, 'petal_red', 2)
    c = p.rect(x0 - 3, f - 42, x1 + 3, f - 35); p.seam(c, 'cloth_teal', 0); p.lay(c, 'cloth_teal', .9 - (p.yy - f + 42) / 8, lo=2, hi=4)
    for i, (x, r_) in enumerate(((22, 'cloth_pink'), (32, 'bark'), (42, 'petal_yellow'), (52, 'magic_green'), (62, 'cloth_white'), (72, 'crystal_violet'))): p.flat(p.ell(x, f - 42, 4.6, 2), 'steel', 2); e = p.ell(x, f - 44, 4, 3.6) & (p.yy < f - 41); p.seam(e, r_, 0); p.ball(e, r_, x - 1, f - 46, 5, 5, lo=1 if r_ != 'cloth_white' else 2, hi=4)
    for x in (x0 + 1, x1 - 4): p.cyl(p.rect(x, 26, x + 3, f - 42), 'brass', x, x + 3, lo=1, hi=5)
    a = p.poly([(8, 28), (16, 10), (80, 10), (88, 28)]); p.seam(a, 'cloth_pink', 0); p.lay(a, 'cloth_white', .9 - (p.yy - 10) / 30, lo=2, hi=4)
    for k in range(8):
        xa, xb = 16 + k * 8, 24 + k * 8; ya, yb = 8 + k * 10, 18 + k * 10
        if k % 2 == 0: p.lay(p.poly([(xa, 10), (xb, 10), (yb, 28), (ya, 28)]), 'cloth_pink', .9 - (p.yy - 10) / 30 - k * .03, lo=1, hi=3)
        e = p.ell((ya + yb) / 2, 28, 5, 5) & (p.yy > 27.5); p.flat(e, 'cloth_pink' if k % 2 == 0 else 'cloth_white', 2)
    snowline(p, p.poly([(14, 14), (17, 8), (79, 8), (82, 14)]) & (p.yy < 14), 3, 5); p.flat(p.rect(86, f - 40, 88, f - 34), 'brass', 3); p.ball(p.ell(87, f - 32, 3.4, 3), 'brass', 86, f - 33, 4, 4, lo=1)
    for x in (30, 66): W = p.ell(x, f - 7, 7.6); p.seam(W, 'iron', 0); p.flat(W, 'iron', 3); p.flat(p.ell(x, f - 7, 6), 'cloth_red', 2); [p.flat(p.line((x, f - 7), (int(x + 5 * math.cos(t)), int(f - 7 + 5 * math.sin(t)))), 'cloth_white', 3) for t in np.arange(.2, 6.2, 1.05)]; p.flat(p.ell(x, f - 7, 1.8), 'brass', 4)
    m = p.stroke([(x1, f - 26), (92, f - 28)], 1.4, 1.4, False); p.lay(m, 'wood', .7, lo=2, hi=4); snowbank(p, 48, f, 38, 2.4); p.shadow(48, f + 1, 32, 1.8)


@pad('wb_conesign', 34, 58, foot=[1, 1])
def _(p):
    """A cone the height of a child, on a stand, so you cannot miss it."""
    f = p.h - 4; c = 17; p.flat(p.rect(c - 1, f - 14, c + 2, f + 1), 'wood', 3); p.flat(p.ell(c + .5, f - .5, 8, 2.4) & (p.yy < f + 1), 'wood', 2); m = p.poly([(7, 24), (28, 24), (c + 1, f - 10)]); p.lay(m, 'wheat', .9 - (p.xx - 7) * .03, lo=1, hi=4); [p.flat(p.line((x, 24), (x + 10, 42)) & m, 'wheat', 1) for x in range(-4, 30, 6)]; [p.flat(p.line((x, 24), (x - 10, 42)) & m, 'wheat', 1) for x in range(8, 44, 6)]
    for x, y, r_, q in ((11, 21, 7, 'cloth_pink'), (24, 21, 7, 'cloth_white'), (17.5, 11, 8, 'magic_green')): e = p.ell(x, y, r_, r_ * .9); p.seam(e, q, 0); p.ball(e, q, x - 2, y - 3, r_ * 1.3, r_ * 1.2, lo=1 if q != 'cloth_white' else 2, hi=4)
    p.flat(p.ell(18, 3, 2.4), 'petal_red', 2); p.px(17, 2, 'petal_red', 4); p.flat(p.line((19, 1), (22, 0)), 'leaf', 2); snowbank(p, c, f, 11, 2); p.shadow(c, f + 1, 10, 1.8)


@pad('wb_queue', 84, 30, foot=[5, 1])
def _(p):
    """A rope for people to stand behind while they wait."""
    f = p.h - 4
    for a, b in ((8, 41), (42, 75)): q = p.stroke([(a, f - 17), ((a + b) // 2, f - 9), (b, f - 17)], 1.4); p.lay(q, 'cloth_red', p.tubef(q), lo=1, hi=3)
    for x in (7, 41, 75): p.cyl(p.rect(x - 1, f - 19, x + 2, f), 'brass', x - 1, x + 2, lo=2, hi=5); p.ball(p.ell(x + .5, f - 20, 2.6), 'brass', x, f - 21, 3, 3, lo=2); p.flat(p.ell(x + .5, f - .4, 5, 1.8) & (p.yy < f + 1), 'brass', 2); snowbank(p, x, f, 7, 1.6)
    [p.shadow(x, f + 1, 5, 1.6) for x in (7, 41, 75)]
