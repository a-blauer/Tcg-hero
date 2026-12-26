"""1.18.0: the landing yards of the Tidewater Coast, the Gloomfen and the Glowcap Deep (see art280_yards.py)."""
from art280_yards import *

OAK, OAKL, GRAY, GRAYL = ('wood', 3), ('wood_light', 3), ('bark_pale', 2), ('bark_pale', 3)
WHITE, NAVY, REDC = ('petal_white', 3), ('cloth_navy', 3), ('petal_red', 3)

# ==================================================================== the Tidewater Coast
def striped(v, x, y, r, z0, z1, band, a, b, ry=None, taper=0.0):
    for z in range(int(z0), int(z1)): k = 1 - taper * (z - z0) / float(z1 - z0); v.cyl(x, y, r * k, z, z + 1, a if (z - int(z0)) // band % 2 == 0 else b, ry=(ry or r) * k)
def net(v, x0, x1, z0, z1, y, sag=3, col=('leaf_teal', 2), mesh=4, floats=True):
    """A net hung along a rail: a slanting mesh, corks along its upper edge."""
    for x in range(int(x0), int(x1)):
        top = z1 - sag * math.sin((x - x0) / float(x1 - x0) * math.pi)
        for z in range(int(z0), int(top)):
            if (x + z) % mesh == 0 or (x - z) % mesh == 0: v.box(x, y, z, x + 1, y + 1, z + 1, col if (x + z) % 3 else lt(col))
        if floats and (x - int(x0)) % 6 == 2: v.ball(x, y + .6, top, 1.5, ('leaf_autumn', 4) if (x // 6) % 2 else WHITE)
@prop('coast_boat', foot=(4, 1), room=(1, 1, 1, 0), h=72, light='lamp', lit=(-13, -5, 31), far=.8)
def _(v):
    """An old rowing boat, keel up on four posts, makes a dry place to wait."""
    for x in (-25, 25): v.post(x, -3, 0, 40, GRAY, 1.7); v.post(x, -19, 0, 40, dk(GRAY), 1.7)
    v.box(-25, -21, 6, 25, -19, 40, GRAY, seam=('z', 6)); v.box(-19, -10, 6, 19, -3, 8, OAKL, seam=('y', 4)); v.box(-17, -9, 0, -15, -4, 6, GRAY); v.box(15, -9, 0, 17, -4, 6, GRAY)
    g = v._sub(-40, -26, 38, 40, 4, 58); sl, (X, Y, Z) = g; u = X / 38.; hw = np.clip(1 - np.abs(u) ** 2.6, 0, 1); d = 14.0 * hw + .1; top = 40 + 14 * np.sqrt(np.clip(1 - ((Y + 11) / np.maximum(d, .2)) ** 2, 0, 1)) * (.55 + .45 * hw); m = (np.abs(Y + 11) < d) & (Z >= 40) & (Z < top); nr = (X * .004, (Y + 11) / 14., (Z - 38) / 16.)
    v._put(sl, m, ('cloth_blue', 3), nrm=nr); k = np.floor((Z - 40) / 3.).astype(int); v._put(sl, m & (((Z - 40) % 3) < 1), ('cloth_blue', 2), nrm=nr); v._put(sl, m & (Z < 43), WHITE, nrm=nr); v.box(-37, -12, 52, 37, -10, 56, ('cloth_blue', 2))
    v.rod((-30, -1, 30), (14, -1, 44), .9, OAKL, shaded=False); v.box(12, -2, 42, 20, 0, 46, OAKL); net(v, 6, 24, 20, 36, -2, 2); v.ball(-22, -2, 33, 2.4, REDC); v.rod((-13, -5, 41), (-13, -5, 36), .72, ('brass', 3), shaded=False); v.lantern(-13, -5, 28, 4, 6, ('brass', 3))
@prop('coast_pots', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    """Lobster pots, with a claw through one of them."""
    for x, y, z in ((-8, -8, 0), (8, -9, 0), (0, -9, 11)):
        g = v._sub(x - 7, y - 5, z, x + 7, y + 5, z + 10); sl, (X, Y, Z) = g; m = ((X - x) / 7.) ** 2 + ((Z - z) / 9.6) ** 2 <= 1; m &= np.abs(Y - y) < 5; v._put(sl, m, ('wood_dark', 1)); rib = m & ((np.floor(Y - y + 5) % 9 == 8) | (np.floor(X - x + 21) % 4 == 0) | (np.floor(Z - z) % 4 == 0)); v._put(sl, rib, OAKL, nrm=((X - x) / 7., Y * 0 + .2, (Z - z) / 9.6)); v.box(x - 7, y + 4, z, x + 7, y + 5.6, z + 1.4, OAK)
    v.line3([(-6, -2, 4), (-9, -1, 7), (-12, -1, 6)], 1.1, REDC); v.ball(-12.6, -1, 7.4, 1.8, REDC); v.ball(12, -2, 2, 2, ('leaf_autumn', 4)); v.rope((1, -4, 20), (13, -2, 3), 2, ('straw', 3), .7)
@prop('coast_fish', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    """The morning's catch, on ice."""
    v.box(-15, -13, 0, 4, -2, 8, GRAYL); 
    for z in (0, 4): v.box(-15, -2.6, z, 4, -1.4, z + 3, WHITE if z else GRAYL)
    v.box(-14, -12, 7, 3, -3, 9, ('ice', 3)); 
    for i, x in enumerate((-11.6, -7.6, -3.6, .4)): c = [('steel', 4), ('water', 5), ('steel', 4), ('petal_red', 4)][i]; v.ell(x, -7, 9.4, 1.6, 4.2, 1.5, c); v.slab([(x - 1.8, -13), (x + 1.8, -13), (x, -10)], 'z', 9, 10.6, dk(c)); v.box(x - .5, -4.4, 10, x + .5, -3.4, 11, INK, flat=True)
    v.barrel(11, -7, 0, 5, 11, GRAYL, ('iron', 3)); 
    for a, c in ((-1.8, ('steel', 4)), (1.6, ('water', 5))): v.line3([(11 + a, -7, 10), (11 + a * 1.4, -7, 15)], 1.4, c); v.slab([(11 + a * 1.4 - 2.4, 18), (11 + a * 1.4 + 2.4, 18), (11 + a * 1.4, 14)], 'y', -8, -6.6, dk(c))
@prop('coast_nets', foot=(3, 1), room=(0, 0, 0, 0), h=40)
def _(v):
    for x in (-22, 0, 22): v.rod((x - 3, -11, 0), (x, -7, 28), 1.1, GRAY); v.rod((x + 3, -3, 0), (x, -7, 28), 1.1, GRAY)
    v.rod((-23, -7, 27), (23, -7, 27), 1.1, GRAYL); net(v, -21, -1, 5, 27, -5, 3); net(v, 1, 21, 8, 27, -5, 4, ('cloth_brown', 3)); v.ell(-14, -3, 1.6, 6, 3, 2.4, ('leaf_teal', 2)); v.ball(-9, -2, 1.6, 1.7, REDC)
@prop('coast_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    """A life ring on a post, a blimp in the middle of it."""
    v.post(0, -7, 0, 20, GRAY, 1.8); v.ycyl(-7, -4, 0, 27, 13, WHITE); g = v._sub(-14, -7, 13, 14, -3, 41); sl, (X, Y, Z) = g; d = np.hypot(X, Z - 27); a = np.arctan2(Z - 27, X); v._put(sl, (d <= 13) & (d > 9.6) & (Y < -4) & (np.floor(a / (TAU / 8) + .5).astype(int) % 2 == 0), REDC, nrm=(X * 0, Y * 0 + 1, (Z - 27) / 26.)); v._put(sl, (d <= 9.4) & (Y < -4.4), ('cloth_blue', 4)); icon(v, 1, -5, 22, 'small', REDC, ('petal_yellow', 3), ('wood', 1))
    for i in range(3): v.cyl(0, -7, 2.6, 4 + i * 2, 5.4 + i * 2, ('straw', 3))
    v.decal(-7, -2, 0, ["..f..", ".fef.", "fffff", ".f.f."], {'f': ('leaf_autumn', 4), 'e': ('leaf_autumn', 3)}); v.decal(6, -3, 0, [".pp.", "pqpq", ".qq."], {'p': ('petal_white', 4), 'q': ('crystal_pink', 3)})
@prop('coast_lamp', room=(1, 1, 0, 0), h=52, light='lamp')
def _(v):
    v.cyl(0, -7, 4, 0, 3, ('stone', 3)); v.cyl(0, -7, 1.7, 3, 34, GRAY); 
    for z in (6, 8, 10, 24, 26): v.cyl(0, -7, 2.4, z, z + 1.4, ('straw', 3))
    v.box(-3.4, -10, 34, 3.4, -4, 36, ('brass', 3)); v.box(-2.6, -9.4, 36, 2.6, -4.6, 43, ('light_warm', 2), glow=True); 
    for x in (-3, 2): v.box(x, -5, 36, x + 1, -4, 43, ('brass', 2))
    v.box(-3.4, -10, 43, 3.4, -4, 44, ('brass', 4)); v.cone(0, -7, 4, 44, 47, ('brass', 3), ry=3)
@prop('coast_bell', room=(1, 1, 0, 0), h=44)
def _(v):
    for x in (-8, 8): v.post(x, -7, 0, 28, GRAY, 1.5)
    v.box(-11, -9, 27, 11, -5, 30, GRAYL); v.cone(0, -7, 6.2, 14, 22, ('brass', 4), ry=4.6, r1=3); v.cyl(0, -7, 6.8, 13, 15, ('brass', 3), ry=5); v.ball(0, -7, 23, 3, ('brass', 4)); v.rod((0, -7, 25), (0, -7, 27), 1, ('iron', 3)); v.ball(0, -6, 11.6, 1.8, ('iron', 3)); v.rope((0, -6, 11), (4, -4, 4), 1, ('straw', 3), .7)
@prop('coast_flags', room=(1, 3, 0, 0), h=92, anim=4, fps=5.0)
def _(v, k):
    """A signal mast: a line of flags from the yard to the sand."""
    v.cyl(0, -7, 4, 0, 3, ('stone', 3)); v.cyl(0, -7, 1.7, 3, 78, WHITE); v.ball(0, -7, 79, 2.2, ('brass', 4)); v.rod((-12, -7, 62), (12, -7, 62), 1.0, GRAYL); ph = k / 4. * TAU
    v.rod((1, -7, 76), (40, -4, 6), .72, ('straw', 3), shaded=False); C_ = [[REDC, WHITE], [('petal_yellow', 3), NAVY], [WHITE, ('cloth_blue', 3)], [('petal_yellow', 3), REDC], [NAVY, WHITE]]
    for i in range(5):
        t = .12 + i * .165; x, y, z = 1 + 39 * t, -7 + 3 * t, 76 - 70 * t; a, b = C_[i]
        for j in range(9):
            w = math.sin(j * .7 - ph + i) * .9 * (j / 9.); 
            for q in range(7): c = [a if q < 3.5 else b, a if j < 4 else b, a if 2 <= q < 5 else b, a if (j < 5) == (q < 4) else b, b if 2 < q < 5 and 2 < j < 6 else a][i]; v.box(x + j, y + w, z - q - j * .1, x + j + 1, y + w + 1, z - q + 1 - j * .1, c)
@prop('coast_cannon', room=(0, 0, 0, 0), h=32)
def _(v):
    """An old cannon planted muzzle up, a ball in its mouth, to tie things to."""
    v.cyl(0, -7, 5.6, 0, 3, ('iron', 2), ry=4.2); v.cyl(0, -7, 5, 3, 20, ('iron', 3), ry=3.8, taper=.2)
    for z in (6, 14, 19): v.cyl(0, -7, 5.4 - z * .05, z, z + 1.6, ('iron', 4), ry=4.2 - z * .04)
    v.ball(0, -7, 22, 3.6, ('iron', 4)); 
    for i in range(3): v.cyl(0, -7, 6, 9 + i * 1.6, 10 + i * 1.6, ('straw', 3) if i % 2 else ('straw', 4), ry=4.6)
@prop('coast_rum', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    for x, y, z in ((-8, -7, 0), (7, -8, 0)): v.barrel(x, y, z, 6.6, 13, ('wood_dark', 3), ('brass', 3))
    v.xcyl(-9, 7, -9, 19, 6, ('wood_dark', 3)); 
    for x in (-7, 4): v.xcyl(x, x + 1.4, -9, 19, 6.5, ('brass', 3))
    v.decal(-8, -1, 4, [".ww.", "wkwk", "wwww", ".kk."], {'w': ('petal_white', 3), 'k': ('wood_dark', 1)}); v.ball(13, -3, 3, 3.4, ('bark', 3)); v.ball(15, -6, 2.6, 3, ('bark', 2)); v.box(12.4, -.6, 3, 13.4, 0, 4, INK, flat=True)
@prop('coast_sailtent', foot=(4, 1), room=(1, 1, 1, 0), h=68, light='lamp', lit=(1, -5, 30), far=.8)
def _(v):
    """A torn sail over crossed oars, two sea chests to sit on."""
    for x in (-27, 27): v.rod((x - 5, -4, 0), (x + 4, -4, 50), 1.2, OAKL); v.rod((x + 5, -4, 0), (x - 4, -4, 50), 1.2, OAKL)
    v.rod((-34, -20, 26), (34, -20, 26), 1, GRAY); v.box(-28, -21, 0, 28, -19, 24, ('bark_dark', 2), seam=('x', 7))
    v.cloth(lambda x, y: 45 + (y + 2) * .55 - 3.4 * math.sin((x + 34) / 68. * math.pi) if not (abs(x - 17) < 3 and -12 < y < -7) else None, -34, -24, 34, 1, [WHITE, WHITE, ('petal_white', 2)], 2, stripe=11)
    v.box(-9, -8, 39, 5, -7, 44, ('petal_white', 2)); v.slab([(-14, 46), (-4, 46), (-4, 39), (-14, 40)], 'y', -6, -5, ('petal_red', 2))
    v.rod((1, -5, 42), (1, -5, 35), .72, ('brass', 3), shaded=False); v.lantern(1, -5, 27, 4, 6, ('brass', 3))
    for x, c in ((-21, ('wood', 3)), (3, ('wood_dark', 3))): v.box(x, -11, 0, x + 18, -3, 7, c, seam=('z', 4)); v.box(x - .6, -11.6, 7, x + 18.6, -2.4, 10, lt(c)); v.box(x + 3, -3, 0, x + 5, -2, 10, ('brass', 3)); v.box(x + 13, -3, 0, x + 15, -2, 10, ('brass', 3)); v.box(x + 8, -3, 5, x + 10, -1.6, 8, ('brass', 4))
@prop('coast_figure', room=(1, 1, 0, 0), h=56)
def _(v):
    """A ship's figurehead, a sea horse with a crown, holding up the board."""
    v.cyl(0, -7, 4, 0, 4, GRAY); v.line3([(2, -7, 4), (5, -6, 8), (2, -6, 12), (-3, -6, 17), (-3, -6, 24), (0, -6, 30), (1, -6, 35)], 4, ('leaf_teal', 3), r2=2.8); v.ball(0, -5, 38, 3.8, ('leaf_teal', 3)); v.rod((-2, -4, 37), (-8, -3, 35), 1.6, ('leaf_teal', 4)); v.box(-2, -2.6, 38, -1, -1, 40, INK, flat=True)
    for i in range(4): v.slab([(3 + i * .4, 32 - i * 5), (7, 34 - i * 5), (3.4, 29 - i * 5)], 'y', -7, -5.4, ('gold', 4))
    for q in (-2, 0, 2): v.rod((q, -5, 41), (q * 1.3, -5, 45), .9, ('gold', 4), shaded=False)
    for z in (12, 17, 22): v.box(-4 if z > 12 else 0, -2.4, z, 2, -1.6, z + 1, ('gold', 4))
    v.box(-13, -3, 12, 12, -1, 27, OAKL); v.box(-13, -3, 26, 12, -1, 27, lt(OAKL)); v.box(-13, -1.6, 12, 12, -.6, 13, OAK); icon(v, 0, -1, 14, 'big', ('cloth_blue', 3), ('petal_white', 3), ('wood', 1))
@prop('coast_shell', foot=(4, 1), room=(1, 1, 1, 0), h=72)
def _(v):
    """A clam shell as tall as a hut: somebody put a bench in it."""
    g = v._sub(-34, -22, 0, 34, -4, 64); sl, (X, Y, Z) = g; a = np.arctan2(Z + 2, X); d = np.hypot(X, (Z + 2) * .92); R1 = 32 + 2.0 * np.abs(np.cos(a * 9)); q = np.cos(a * 9); depth = -18 + (d / 34.) ** 2 * 9; m = (d <= R1) & (Y > depth - 3) & (Y <= depth + q * .8) & (Z >= 0); nr = (X / 60., Y * 0 + .9, .25 + q * .3)
    v._put(sl, m, ('fur_cream', 3), nrm=nr); v._put(sl, m & (d > 24), ('crystal_pink', 4), nrm=nr); v._put(sl, m & (d > R1 - 3), ('fur_cream', 4), nrm=nr); v._put(sl, m & (np.abs(q) < .22), ('leaf_blossom', 2), nrm=nr)
    v.ell(0, -12, 0, 34, 12, 7, ('fur_cream', 3), z0=0); v.ell(0, -12, 3, 30, 9, 6, ('crystal_pink', 3), z0=2); v.box(-17, -10, 4, 17, -2, 9, OAKL, seam=('y', 4)); v.box(-15, -3, 0, -12, -1, 5, GRAY); v.box(12, -3, 0, 15, -1, 5, GRAY); v.decal(23, 0, 1, ["..f..", ".fef.", "fffff", ".f.f."], {'f': ('leaf_autumn', 4), 'e': ('leaf_autumn', 3)})
@prop('coast_racks', foot=(3, 1), room=(0, 0, 0, 0), h=40)
def _(v):
    for x in (-21, 21): v.post(x, -7, 0, 30, GRAY, 1.4)
    for z in (17, 29): v.rod((-22, -7, z), (22, -7, z), .9, GRAYL)
    for j, z in enumerate((28, 16)):
        for i in range(7): x = -17 + i * 5.7; c = [('steel', 4), ('fur_fox', 3), ('steel', 3)][(i + j) % 3]; v.ell(x, -6, z - 5, 1.5, 1, 4, c); v.slab([(x - 2, z - 11), (x + 2, z - 11), (x, z - 8)], 'y', -6.6, -5.6, dk(c)); v.rod((x, -6, z - 1), (x, -6, z + 1), .72, ('straw', 3), shaded=False)
@prop('coast_paddle', room=(1, 1, 0, 0), h=56)
def _(v):
    """Two paddles crossed, a board between them."""
    for s, c in ((-1, REDC), (1, ('cloth_blue', 3))): v.rod((s * 9, -7, 0), (s * -8, -7, 36), 1.2, OAKL); v.slab([(s * -7, 34), (s * -10.4, 38), (s * -13, 46), (s * -11, 48), (s * -8, 46), (s * -5.6, 38)], 'y', -8, -6, c)
    v.box(-12, -6, 10, 12, -4, 24, WHITE); v.box(-12, -5, 10, 12, -3.6, 11, ('petal_white', 1)); icon(v, .5, -4, 11, 'big', ('cloth_blue', 3), REDC, ('wood', 1)); v.decal(-9, -2, 0, [".pp.", "pqpq", ".qq."], {'p': ('petal_white', 4), 'q': ('crystal_pink', 3)})
SHELLS = [('.4.|434|.3.', 'crystal_pink'), ('44|33', 'petal_white'), ('.a.|aba|.a.', 'petal_white', 'petal_yellow'), ('4..|.43', 'fur_cream'), ('.4.|434|4.4', 'leaf_autumn'), ('3', 'crystal_pink'), ('4', 'petal_white')]
WEED = [('2.2|.2.|2..', 'leaf_teal'), ('.3.2|3.3.|.2..', 'leaf_teal'), ('22.|..2', 'leaf_dark')]
def beach(g, m, seed=1, shells=50):
    g.turf(m, 'sand'); g.ripples(m, seed, 13, (-.5, .5), 3, .5, .1); g.patches(m, 40, seed + 1, .36, .66); g.strew(m, SHELLS, shells, seed, gap=15)
def pool(g, m, seed=1, wide=7, weed=True):
    """The wet edge of a tide pool: darker sand, a line of froth and weed left by the last tide."""
    wet = grow(m, wide) & ~grow(m, 1); g.turf(wet, 'sand', -1.0); g.add(wet & (g.n(9, seed + 3, 1) > .55), -.5); line = grow(m, wide + 1) & ~grow(m, wide); g.put(line & (g.n(10, seed + 4, 1) > .42), 'petal_white', 3); near = grow(m, 3) & ~grow(m, 1); g.add(near, -.5)
    if weed: g.strew(grow(m, wide + 5) & ~grow(m, wide - 2), WEED, 26, seed, gap=12)
@makes('coast', 0)
def _(Y):
    """The pier: out on piles over a tide pool, a small lighthouse at its end."""
    g = Y.g; P = g.ell(42, -56, 96, 33, 6, 1, 2.3) & ~g.rect(-70, -26, 100, 40, 0, 3, 2) & (g.X > -46); land = (g.ell(20, -44, 156, 72, 9, 3, 2.4) | g.rect(-130, -40, 150, 18, 20, 5, 4)) & (g.Y < 17 + (g.n(20, 5) - .5) * 8); beach(g, land, 6, 60); P = g.cells_of(g.tiles(P, .55)); pool(g, P, 7); g.wet(P); g.kind('sand', land & ~P)
    g.strew(land & ~P & (g.Y > -24), [('.2.|...|2..', 'dirt'), ('3.|.2', 'stone')], 14, 8, gap=20)
    d = Y.model(-112, -96, 160, 16, 110); z = 12; B, BL = GRAY, GRAYL
    d.deck(-2, -46, 20, 0, z, BL, 3, 5, 'y', B); d.deck(-46, -66, 112, -46, z, BL, 3, 5, 'x', B)
    for x, y in ((0, -3), (18, -3), (0, -24), (18, -24), (-42, -49), (-20, -49), (46, -49), (78, -49), (108, -49), (-42, -64), (108, -64)): d.cyl(x, y, 2.4, 0, z + 5, dk(B)); d.cyl(x, y, 2.9, z + 4, z + 6, B); d.cyl(x, y, 2.9, 1, 3, ('leaf_teal', 2))
    d.steps(0, 18, 0, 2, 4, 5, BL); striped(d, -32, -57, 9, z, z + 34, 8, WHITE, REDC, 6.6, .22); d.cyl(-32, -57, 9, z + 34, z + 36, ('iron', 3), ry=6.6); d.cyl(-32, -57, 5, z + 36, z + 44, ('light_warm', 2), glow=True, ry=3.8)
    for x in (-37, -32, -27.5): d.box(x, -53.6, z + 36, x + 1, -52.6, z + 44, ('iron', 2))
    d.cyl(-32, -57, 7.4, z + 44, z + 46, ('iron', 3), ry=5.4); d.cone(-32, -57, 7, z + 46, z + 52, REDC, ry=5); d.ball(-32, -57, z + 53, 1.6, ('brass', 4)); d.box(-35, -51, z, -29, -49.8, z + 11, NAVY); d.box(-30.4, -50, z + 5, -29.6, -49.4, z + 6, ('brass', 4), flat=True)
    d.rail((20, -46.6, z), (110, -46.6, z), 8, BL, 11); d.rail((-22, -46.6, z), (-3, -46.6, z), 8, BL, 9)
    for x, c in ((34, REDC), (66, ('cloth_blue', 3)), (96, REDC)): d.ycyl(-46.4, -44.6, x, z + 4.6, 3.4, WHITE); d.ycyl(-45.6, -44.2, x, z + 4.6, 1.5, c)
    d.barrel(-12, -60, z, 4.4, 9, OAKL, ('iron', 3)); d.crate(-6, -65, z, 10, 8, 8)
    Y.set_dock(d); Y.moor(62, -68, 'r', -52); Y.nose((110, -68), 2); Y.rope((-57, -49), (-26, -104), 1); Y.lamp('lamp', -32, -109, 1.4)
    Y.put('coast_boat', -148, 8); Y.put('coast_nets', 106, -4); Y.put('coast_pots', 64, -6); Y.put('coast_fish', 152, 6); Y.put('coast_sign', -46, 8); Y.put('coast_flags', 134, -14); Y.put('coast_lamp', 88, 28); Y.put('coast_lamp', -62, 62, True); Y.put('coast_bell', -34, 60)
    Y.who(-156, 10, 'villager_i', ['The crab comes out when it rains.', 'You can see the light from the North Gate, if there is no fog.'], 'the traveler', sit=True); Y.who(42, 14, 'villager_m05', ['Fish first, so they are still cold in Inkhaven.', 'Out along the pier and turn right. Mind the gulls.'], 'the porter')

@makes('coast', 1)
def _(Y):
    """The wreck: the back half of a ship in the sand. Its deck is the landing, its broken mast is what the blimp is tied to."""
    g = Y.g; F = g.ell(16, 0, 150, 76, 12, 11, 2.3); beach(g, F, 12, 70); r = np.random.RandomState(5)
    drag = g.along([(-150, 40), (-96, 26), (-60, 4)]); g.add((drag[0] < 9 + g.n(10, 13) * 6) & F, -.5)                    # where she was carried in
    for i in range(13):                                                          # planks half under the sand
        x, y, a, L = r.uniform(-130, 140), r.uniform(-60, 60), r.uniform(-.5, .5), r.uniform(12, 26)
        if -60 < x < 110 and y < 26: continue
        m = g.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 5) & F; g.add(shift(m, 1, 1) & ~m, -1.0); g.put(m, 'bark_pale', 2); g.put(g.edge(m, 0, 1), 'bark_pale', 3); g.put(g.edge(m, 0, -1), 'wood_dark', 1); g.turf(m & (g.n(6, 20 + i, 1) > .60), 'sand')
    g.stones(g.poly([(120, -34), (80, -8), (52, 10), (20, 24), (-20, 26), (-20, 6), (60, -2), (104, -46)], 5, 14), g.grid(g.rect(-40, -60, 140, 40), 15, 11, 15, .35, .35), 'stone_warm', 3.5, 16, (-.5, 0, 0, .5), None, share=.7); g.kind('sand', F)
    g.tracks([(128, -24), (84, 14), (40, 26)], '-|-', 8, 6)
    d = Y.model(-80, -64, 128, 16, 130); H, HL, HD = ('wood_dark', 3), ('wood', 3), ('wood_dark', 2); zd = 24                       # the hull
    for x in range(-58, 74):
        u = (x + 58) / 132.; f = 1.0 if u > .16 else .55 + .45 * u / .16; y1 = -4 - (1 - f) * 10; cut = 0 if x < 58 else int((x - 58) * .9 + 3 * math.sin(x * 1.3)); top = zd + (18 if x < -20 else 0) - cut
        for z in range(0, max(1, top)): d.box(x, -30, z, x + 1, y1 - max(0, 5 - z) * .7, z + 1, H if z % 5 else HD)
        if x < 58: d.box(x, -30, zd - 1, x + 1, y1, zd, OAKL if (x // 5) % 2 else ('wood_light', 2)) if x >= -20 else None
    for x in range(-58, 60, 12): d.box(x, -5, 3, x + 1, -3.4, 5, HD)
    d.box(-58, -31, zd + 12, -20, -5, zd + 14, HL); d.box(-60, -32, zd + 18, -18, -4, zd + 20, HL); d.box(-59, -31, zd + 19, -19, -5, zd + 20.6, OAKL, seam=('y', 5)); d.box(-20, -4.6, zd, 58, -3, zd + 2, HL); d.box(-58, -4.4, 12, 56, -3.4, 14, ('brass', 2)); d.box(-20, -30, zd, -19, -5, zd + 18, HD)
    for x in (-53, -42, -31): d.box(x - .8, -5, zd + 1, x + 7.8, -3, zd + 11, ('brass', 3)); d.box(x, -4, zd + 2, x + 7, -2.6, zd + 10, ('light_warm', 1), glow=True); d.box(x + 3, -3.4, zd + 2, x + 4, -2, zd + 10, ('brass', 2)); d.box(x, -3.4, zd + 5, x + 7, -2, zd + 6, ('brass', 2))
    for x in (-59, -45, -32, -20): d.post(x + .6, -5, zd + 20, zd + 27, HL, 1)
    d.rod((-59, -5, zd + 27), (-19, -5, zd + 27), 1, OAKL, shaded=False); d.stair_x(-2, -26, -10, 5, 4, 3.6, HL, -1, zd)
    for i, x in enumerate((64, 74, 84, 94)): h = [34, 28, 20, 12][i]; d.line3([(x, -28, 0), (x + 1, -30, h * .7), (x + 2, -26, h)], 1.8, HL, r2=1.2); d.line3([(x + 2, -5, 0), (x + 4, -2, h * .6), (x + 2, -6, h * .92)], 1.8, HL, r2=1.2)
    d.box(56, -18, 0, 104, -14, 3, HD); d.cyl(34, -17, 3.4, zd, zd + 62, HL, taper=.18); d.cyl(34, -17, 9, zd + 40, zd + 42, HL, ry=6.6)
    for t in np.linspace(0, TAU, 13): d.rod((34 + math.cos(t) * 8.6, -17 + math.sin(t) * 6.2, zd + 42), (34 + math.cos(t) * 9.6, -17 + math.sin(t) * 7, zd + 50), .8, HL, shaded=False)
    d.cyl(34, -17, 9.8, zd + 49, zd + 51, OAKL, ry=7.2); d.cyl(34, -17, 8, zd + 42, zd + 51, HD, ry=5.6); d.cyl(34, -17, 3, zd + 42, zd + 64, HL)
    for q in range(3): d.rod((32 + q * 2, -16, zd + 63), (31 + q * 2.4, -16, zd + 66 + q % 2 * 2), .9, OAKL, shaded=False)
    d.flag(37, -16, zd + 62, 18, 12, [('cloth_black', 3)], 1.4); d.decal(47, -15, zd + 52, [".www.", "wkwkw", "wwwww", ".w.w."], {'w': ('petal_white', 3), 'k': ('cloth_black', 1)})
    d.slab([(0, 0), (16, 0), (16, 1), (0, 1)], 'y', 5, 6, HL)
    for i in range(16): z = zd * (i + 1) / 16.; d.box(1, 3 - i, z - 2, 15, 4 - i, z, OAKL if i % 4 else HL)
    d.post(56, -5, zd, zd + 22, HL, 1.3); d.lantern(56, -5, zd + 22, 5, 6, ('brass', 3))
    Y.set_dock(d); Y.moor(94, -50, 'l', 0); Y.lamp('window', -38, -30, 1.0); Y.lamp('lantern', 56, -53); Y.nose((36, -72), 1); Y.rope((-60, -49), (168, -30), 5, 'chain'); Y.wall(*[(x, y) for x in (-4, -3, -2, 3, 4, 5) for y in (-1, -2)])
    Y.put('coast_cannon', 168, -20); Y.put('coast_cannon', -50, 40); Y.put('coast_cannon', 120, 34); Y.put('coast_sailtent', -100, 44); Y.put('coast_rum', 60, 14); Y.put('coast_pots', 92, 14, True); Y.put('coast_figure', -34, 28); Y.put('coast_lamp', 72, 52); Y.put('coast_fish', 96, 56)
    Y.who(-90, 46, 'villager_j', ['She sank with forty barrels aboard. We found thirty-nine.', 'If you hear singing at night, that is only me.'], 'the old sailor', sit=True); Y.who(46, 24, 'villager_m14', ['Up the gangway. She has not moved in sixty years, she will hold.', 'Barrels and passengers. The barrels complain less.'], 'the porter')

@makes('coast', 2)
def _(Y):
    """The lookout: a blue hut on stilts at the end of a crooked boardwalk, and a shell to wait in."""
    g = Y.g; F = g.poly([(-116, -10), (-90, -52), (-10, -88), (90, -80), (136, -30), (124, 40), (60, 70), (-30, 62), (-100, 66)], 10, 21); beach(g, F, 22, 80)
    for a, b, wide in (((-108, 28), (-58, 28), 20), ((-60, 14), (-60, 40), 20), ((-60, 12), (12, 12), 22)):
        if a[0] == b[0]: m = g.rect(a[0] - wide / 2., a[1], a[0] + wide / 2., b[1])
        else: m = g.rect(a[0], a[1] - wide / 2., b[0], a[1] + wide / 2.)
        planking(g, m & F, int(b[0]) + 200, 'x' if a[0] == b[0] else 'y', long=60); g.kind('path', m)
    tp = [g.ell(96, 40, 24, 13, 4, 23), g.ell(-76, -34, 17, 9, 3, 24)]
    for i, m in enumerate(tp):                                                   # two rock pools, painted: a few stones round them
        g.turf(grow(m, 4), 'sand', -1.0); g.put(m, 'water_teal', 4); g.put(m & (g.edge(m, 0, 1) | shift(g.edge(m, 0, 1), 0, 1)), 'water_teal', 3); g.put(m & (g.n(7, 26 + i, 1) > .62), 'water_teal', 5); g.put(m & (g.n(5, 28 + i, 1) > .78), 'water_teal', 6); g.strew(m, [('.4.|434|4.4', 'leaf_autumn'), ('3.3|.3.', 'leaf_teal'), ('43', 'crystal_pink')], 5, 30 + i, gap=9); g.stones(grow(m, 9) & ~m, [(x, y, a, b, 0, 2.3) for x, y, a, b, *_ in g.ringed((96, -76)[i], (40, -34)[i], (15, 9)[i], (24, 15)[i], 8, 11, 31 + i)], 'stone', 3.5, 32, (-.5, 0, .5), share=.75)
    g.kind('sand', F); d = Y.model(-64, -64, 128, 16, 150); z = 44; B, BL = GRAY, GRAYL
    for x, y, lean in ((-12, -4, 4), (44, -4, -4), (-12, -32, 4), (44, -32, -4), (74, -8, 0), (74, -28, 0)): d.rod((x, y, 0), (x + lean, y, z - 2), 1.9, B if y > -10 else dk(B))
    d.rod((-11, -3, 8), (39, -3, z - 6), 1.1, dk(B)); d.rod((43, -3, 8), (-7, -3, z - 6), 1.1, dk(B)); d.deck(-14, -36, 78, 0, z, BL, 3, 5, 'x', B)
    d.box(-10, -33, z, 24, -10, z + 26, ('cloth_blue', 4), seam=('z', 4)); d.box(-10, -11, z, -8, -9.4, z + 26, WHITE); d.box(22, -11, z, 24, -9.4, z + 26, WHITE); d.box(8, -11, z, 19, -9, z + 20, WHITE); d.box(9.4, -10, z, 17.6, -8.6, z + 18.6, ('cloth_navy', 3), seam=('x', 3)); d.box(-6, -11, z + 8, 5, -9, z + 19, WHITE); d.box(-5, -10, z + 9, 4, -8.6, z + 18, ('light_warm', 1), glow=True); d.box(-1, -9.4, z + 9, 0, -8, z + 18, WHITE); d.box(-5, -9.4, z + 13, 4, -8, z + 14, WHITE)
    for i in range(18): t = abs(i - 8.5) / 9.; y = -36 + i * 1.7; d.box(-13, y, z + 25 + (1 - t) * 11, 27, y + 1.8, z + 28 + (1 - t) * 11, WHITE if (i // 3) % 2 else REDC)
    d.rail((-13, -1, z), (0, -1, z), 9, WHITE, 7); d.rail((17, -1, z), (77, -1, z), 9, WHITE, 10); d.rail((77, -35, z), (77, -1, z), 9, WHITE, 10); d.ladder(8, 3, 0, z + 4, BL, 11, 4)
    d.rod((52, -10, z), (54, -14, z + 14), .9, B, shaded=False); d.rod((58, -10, z), (54, -14, z + 14), .9, B, shaded=False); d.rod((54, -20, z), (54, -14, z + 14), .9, B, shaded=False); d.rod((47, -16, z + 13), (62, -11, z + 19), 1.8, ('brass', 4)); d.rod((60, -11.4, z + 18), (64, -10, z + 20), 2.4, ('brass', 3))
    d.post(27, -30, z, z + 52, WHITE, 1.2); d.flag(28, -30, z + 52, 16, 10, [('petal_yellow', 3), ('petal_yellow', 3), REDC, REDC]); d.post(74, -3, z, z + 24, B, 1.2); d.lantern(74, -3, z + 24, 5, 6, ('brass', 3))
    d.ycyl(0, 1.6, 36, z + 5, 4.4, WHITE); d.ycyl(1, 2.2, 36, z + 5, 2, NAVY)
    Y.set_dock(d); Y.moor(106, -68, 'r', 30); Y.lamp('lantern', 74, -75); Y.lamp('window', 0, -66, .8); Y.nose((172, -26), 5); Y.wall((3, -1), (3, -2), (4, -1), (4, -2)); Y.put('coast_lamp', 172, 4, True)
    Y.put('coast_shell', -54, 2); Y.put('coast_racks', 104, 0); Y.put('coast_pots', 62, 16); Y.put('coast_paddle', -112, 6); Y.put('coast_fish', 88, 62, True); Y.put('coast_lamp', -30, 44); Y.put('coast_nets', 28, 60)
    Y.who(-60, 4, 'villager_k', ['If you hold your ear to it, you hear the sea. The sea is right there, too.', 'I do not know what lived in this. I do not want to know.'], 'the traveler', sit=True); Y.who(44, 16, 'villager_m35', ['One hand for you, one for the ladder.', 'From up there you see the next blimp an hour before it lands.'], 'the porter')


# ==================================================================== the Gloomfen
ROT, REED, MOSSY = ('bark_dark', 3), ('reed', 3), ('leaf_dark', 3)
GLASS = [('magic_green', 3), ('fire', 4), ('magic_teal', 3), ('petal_red', 4), ('magic_gold', 3)]
def bottle(v, x, y, z, col, h=6, string=0):
    """A bottle with a light in it, hung by its neck."""
    if string: v.rod((x, y, z + h + 1), (x, y, z + h + 1 + string), .72, ('straw', 2), shaded=False)
    v.cyl(x, y, 1.9, z, z + h * .62, col, glow=True, ry=1.4); v.cyl(x, y, .9, z + h * .62, z + h, lt(col), glow=True, ry=.8); v.box(x - .8, y - .6, z + h, x + .8, y + .6, z + h + 1, ('wood_light', 3))
def beard(v, x, y, z, n, seed=1, col=('grass_swamp', 5)):
    """Gray moss hanging from a branch."""
    r = np.random.RandomState(seed)
    for i in range(n): a = x + (i - n / 2.) * 1.5; h = r.uniform(5, 14); v.rod((a, y, z), (a + r.uniform(-.8, .8), y, z - h), .8, [col, dk(col), lt(col)][r.randint(3)], shaded=False)
@prop('swamp_cypress', foot=(2, 1), room=(3, 3, 1, 0), h=152)
def _(v):
    """A dead cypress: a fluted foot, bare arms, moss and bottles hung in them."""
    for i in range(9): t = (i / 8.) * math.pi; v.line3([(math.cos(t) * 5, -8 + math.sin(t) * 4, 34), (math.cos(t) * 9, -8 + math.sin(t) * 6, 12), (math.cos(t) * (17 + 5 * rnd(i, 1)), -8 + math.sin(t) * 8.4, 0)], 3.4, ROT if i % 2 else dk(ROT), r2=1.6)
    v.bark(0, -8, 8, 10, 118, ROT, ry=6, taper=.62, seed=7, ribs=9, moss=MOSSY)
    for a in ([(0, -8, 78), (14, -7, 90), (30, -7, 94), (42, -7, 104)], [(0, -8, 94), (-16, -7, 104), (-30, -7, 104), (-40, -7, 112)], [(0, -8, 110), (7, -8, 124), (5, -8, 138)], [(30, -7, 94), (36, -7, 88), (44, -7, 87)], [(-16, -7, 104), (-20, -7, 116), (-17, -7, 124)], [(0, -8, 60), (-12, -7, 68), (-22, -7, 66)]): v.line3(a, 3.0 if len(a) == 4 else 2.0, ROT, r2=.9)
    beard(v, 22, -6, 92, 7, 1); beard(v, -26, -6, 103, 8, 2); beard(v, -18, -6, 66, 4, 3); beard(v, 38, -6, 99, 4, 4); 
    for i, (x, z, s_) in enumerate(((32, 78, 8), (-34, 88, 9), (16, 74, 6), (-10, 84, 8))): bottle(v, x, -5, z, GLASS[i], 6, s_)
@prop('swamp_porch', foot=(3, 1), room=(1, 1, 1, 0), h=68, light='glowshroom', lit=(13, -1, 28), far=1.3)
def _(v):
    """A porch of reeds on crooked legs."""
    for x, q in ((-22, 2), (22, -3)): v.line3([(x, -3, 0), (x + q, -3, 20), (x - q * .5, -3, 42)], 1.6, ROT)
    v.box(-21, -20, 0, 21, -18, 38, ('reed', 2)); r = np.random.RandomState(4)
    for x in range(-21, 21, 2): v.box(x, -18, 0, x + 1, -17, 36 + r.randint(0, 5), REED if r.rand() < .6 else lt(REED))
    v.box(-21, -18, 13, 21, -16.6, 15, ('straw', 2)); v.box(-21, -18, 27, 21, -16.6, 29, ('straw', 2)); v.box(-17, -11, 6, 17, -3, 8, ROT, seam=('y', 4)); v.box(-15, -9, 0, -13, -4, 6, dk(ROT)); v.box(13, -9, 0, 15, -4, 6, dk(ROT))
    for y in range(-22, 2):
        z = 42 + (1 - abs(y + 10) / 12.) * 11
        for x in range(-29, 29): 
            if y < 0 or r.rand() < .75: v.box(x, y, z - 3, x + 1, y + 1, z + r.rand() * 1.4, [REED, ('straw', 2), lt(REED), REED][(x * 3 + int(y / 5) * 7) % 4])
    for x in range(-29, 29): h = r.randint(2, 7); v.box(x, 0, 42 - h, x + 1, 1.6, 42, REED if x % 3 else ('straw', 2))
    bottle(v, -12, -1, 27, GLASS[1], 6, 5); bottle(v, 13, -1, 25, GLASS[0], 6, 7)
@prop('swamp_traps', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    """Eel traps: long wicker necks, a tail hanging out of one."""
    for x, z, a in ((-7, 0, 0), (7, 0, 1), (0, 9, 2)):
        for i in range(13): r = 4.6 if i < 8 else 4.6 - (i - 7) * .55; v.ycyl(-14 + i, -13 + i, x, z + 5, r, ('reed', 3) if i % 3 else ('reed', 2))
        v.ycyl(-1, 0, x, z + 5, 1.6, ('wood_dark', 1))
    v.line3([(7, -1, 5), (9, 0, 3), (12, 0, 4), (14, 0, 2)], 1.2, ('slate', 3)); v.ball(14, -9, 3, 3.4, ('leaf_dark', 3))
@prop('swamp_jars', foot=(2, 1), room=(0, 0, 1, 0), h=32, light='glowshroom')
def _(v):
    """Jars of bog lights on their way to somebody's window."""
    v.crate(-15, -11, 0, 19, 9, 8, ROT, dk(ROT)); 
    for i, (x, y) in enumerate(((-11.6, -6), (-5.6, -7), (.4, -6))): c = GLASS[(i * 2) % 3 if i != 3 else 4]; v.drum(x, y, 2.6, 8, 17, c, glow=True); v.drum(x, y, 1.7, 17, 18.4, ('wood_light', 3)); v.box(x - 2, y + 1, 9, x - 1, y + 2, 15, lt(c), glow=True)
    v.drum(10, -6, 4.6, 0, 9, ('clay', 2)); v.drum(10, -6, 5, 8, 10, ('clay', 3)); v.ball(10, -5, 11, 2.2, ('leaf', 4)); v.box(8.6, -3, 12, 9.4, -2, 13, INK, flat=True); v.box(11, -3, 12, 11.8, -2, 13, INK, flat=True)
@prop('swamp_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    v.line3([(1, -7, 0), (-1, -7, 14), (2, -7, 28), (0, -7, 38)], 1.8, ROT); v.slab([(-15, 17), (13, 14), (15, 28), (-13, 32)], 'y', -6, -4, ('bark_pale', 3)); v.slab([(-15, 17), (13, 14), (13, 15), (-15, 18.4)], 'y', -4.6, -3.6, ('bark_pale', 1)); icon(v, 0, -4, 17, 'big', ('leaf', 3), ('leaf_dark', 3), ('bark_dark', 1), stripe=('petal_yellow', 4)); v.ell(-9, -5, 31, 5, 2, 2, MOSSY); v.ell(-5, -4.6, 32, 3, 1.6, 1.4, lt(MOSSY)); v.tuft(0, -3, 5, ('reed', 3), seed=7)
    v.ball(9, -5, 30, 2.6, ('leaf', 4)); v.decal(9, -3, 31, ["w.w", "k.k"], {'w': ('petal_yellow', 4), 'k': INK})
@prop('swamp_lamp', room=(1, 1, 0, 0), h=52, light='glowshroom', far=1.7)
def _(v):
    v.line3([(-3, -7, 0), (-4, -7, 14), (-1, -7, 26), (-3, -7, 36), (2, -7, 42), (7, -7, 41)], 1.7, ROT, r2=1.0); v.line3([(-1, -7, 26), (-7, -7, 31)], .9, ROT); beard(v, -5, -6, 30, 3, 5); bottle(v, 7, -7, 27, GLASS[0], 8, 5); bottle(v, -7, -6, 21, GLASS[4], 5, 4); v.tuft(-3, -4, 5, ('reed', 3), seed=4)
@prop('swamp_bottletree', foot=(2, 1), room=(1, 1, 0, 0), h=84, light='glowshroom')
def _(v):
    """A small dead tree with a bottle on the end of every twig."""
    v.bark(0, -8, 4, 0, 34, ROT, ry=3.2, taper=.3, ribs=6, moss=MOSSY); tips = []
    for a in ([(0, -8, 28), (-9, -8, 40), (-19, -8, 44)], [(0, -8, 30), (10, -7, 42), (20, -7, 48)], [(0, -8, 33), (-3, -8, 50), (-10, -8, 62)], [(0, -8, 33), (6, -8, 54), (10, -8, 64)], [(-9, -8, 40), (-13, -7, 34), (-20, -7, 33)], [(10, -7, 42), (15, -6, 36), (22, -6, 37)], [(-3, -8, 50), (1, -8, 60), (0, -8, 68)], [(-9, -8, 40), (-14, -8, 52)], [(10, -7, 42), (14, -7, 56)]): v.line3(a, 1.9, ROT, r2=.8); tips.append(a[-1])
    for i, (x, y, z) in enumerate(tips): c = GLASS[i % 5]; v.cyl(x, y, 2, z, z + 5, c, glow=True, ry=1.5); v.cyl(x, y, .9, z - 2, z, lt(c), glow=True, ry=.8)
    for i in range(6): t = i / 5. * math.pi; v.line3([(math.cos(t) * 3, -8 + math.sin(t) * 2, 5), (math.cos(t) * 10, -8 + math.sin(t) * 5, 0)], 1.8, ROT, r2=.8)
@prop('swamp_cauldron', foot=(2, 1), room=(1, 1, 1, 0), h=44, light='campfire', at=(26, 30))
def _(v):
    """Soup for whoever is cold. Better not to ask what is in it."""
    for x in (-15, 15): v.rod((x, -8, 0), (x * .9, -8, 34), 1.3, ROT); v.rod((x + 3, -8, 36), (x * .9, -8, 31), .9, ROT)
    v.rod((-16, -8, 33), (16, -8, 33), 1.2, ROT); v.rod((-6, -8, 32), (-8, -8, 22), .72, ('iron', 3), shaded=False); v.rod((6, -8, 32), (8, -8, 22), .72, ('iron', 3), shaded=False)
    for x in (-8, -2, 5): v.cyl(x, -6, 2.4, 0, 6, ('fire', 3), glow=True, ry=2); v.cyl(x + 1, -5, 1.4, 4, 9, ('fire', 5), glow=True, ry=1.2)
    for a in (-1, 1): v.rod((-9, -4, 1.4), (9, -4 + a * 3, 2), 1.6, ROT)
    v.ell(0, -8, 16, 10.6, 7.4, 8, ('iron', 2)); v.cyl(0, -8, 9.6, 20, 23, ('iron', 3), ry=6.6); v.cyl(0, -8, 8, 21.6, 23, ('magic_green', 2), glow=True, ry=5.4); v.ball(-3, -8, 23, 1.7, ('magic_green', 3), glow=True); v.ball(3, -6, 23, 1.2, ('magic_green', 4), glow=True); v.rod((4, -9, 22), (12, -12, 34), .9, ('wood_light', 3), shaded=False)
@prop('swamp_hammock', foot=(4, 1), room=(1, 1, 1, 0), h=68, light='candle', lit=(20, -2, 31), far=1.4)
def _(v):
    """A patched tarp between two stumps, a plank and a hammock under it."""
    for x in (-28, 28): v.bark(x, -8, 3.4, 0, 46, ROT, ry=2.8, taper=.2, ribs=5, moss=MOSSY)
    v.cloth(lambda x, y: 47 + 3 * math.cos(x / 34. * 1.4) + (-(y + 9) * .24 if y > -9 else (y + 9) * .24), -34, -21, 34, 2, [('cloth_green', 2), ('cloth_green', 2), ('cloth_brown', 3), ('cloth_green', 3)], 2, stripe=9)
    for x in range(-34, 34, 3): v.rod((x, 1, 44), (x, 1.4, 40 + (x % 2) * 2), .8, ('cloth_green', 1), shaded=False)
    for i in range(-26, 27): z = 25 - 13 * math.cos(i / 26. * 1.45) + 1; v.box(i, -13, z, i + 1, -6, z + 1.4, ('cloth_red', 3) if (i // 4) % 2 else ('cloth_yellow', 3))
    v.box(-16, -5, 5, 16, 1, 7, ('bark_pale', 3), seam=('y', 3)); v.box(-14, -4, 0, -12, 0, 5, ROT); v.box(12, -4, 0, 14, 0, 5, ROT); bottle(v, 20, -2, 28, GLASS[4], 6, 9)
@prop('swamp_skull', foot=(4, 1), room=(1, 1, 1, 0), h=64, light='glowshroom', lit=(26, -2, 27), far=1.3)
def _(v):
    """The skull of a crocodile as long as a boat. Its jaws make a fine roof."""
    B = ('fur_cream', 3); g = v._sub(-42, -30, 0, 44, 6, 62); sl, (X, Y, Z) = g; u = np.clip((X + 38) / 78., 0, 1); lift = 27 + 9 * u                # the upper jaw: high at the back, long and flat, a bump for the nose
    top = np.where(u < .30, 21 + 3 * np.sin(u / .30 * math.pi), np.where(u < .84, 21 - (u - .30) / .54 * 13, 8 + 5 * np.sin((u - .84) / .16 * math.pi))); hw = np.where(u < .30, 14 + 2 * np.sin(u / .3 * math.pi), np.where(u < .84, 14 - (u - .30) / .54 * 5.5, 8.5 + 2.6 * np.sin((u - .84) / .16 * math.pi))) + .8 * np.cos(X * .75); end = (X >= -38 + ((Y + 12) / 16.) ** 2 * 5) & (X <= 40 - ((Y + 12) / 11.) ** 2 * 6)
    q = ((Y + 12) / hw) ** 2; m = end & (q < 1) & (Z >= lift) & (Z < lift + top * np.sqrt(np.clip(1 - q, 0, 1)) + 2.5); nr = (np.where(u < .3, (u - .15) * -1.2, .25), (Y + 12) / hw * .95, np.clip((Z - lift) / np.maximum(top, 1), 0, 1) + .25); v._put(sl, m, B, nrm=nr); v._put(sl, m & (Z < lift + 2.5), dk(B), nrm=nr); v._put(sl, m & (np.abs(Y + 12) < 1.2) & (u > .34) & (u < .8), dk(B), nrm=nr)
    hj = np.where(u < .84, 13 - u * 5.5, 9 - (u - .84) * 14); q = ((Y + 11) / np.maximum(hj, 1)) ** 2; m = (X >= -36) & (X <= 38 - ((Y + 11) / 10.) ** 2 * 5) & (q < 1) & (Z < 6.4 * np.sqrt(np.clip(1 - q, 0, 1)) + 2); v._put(sl, m, dk(B), nrm=(X * 0, (Y + 11) / 12., X * 0 + .6)); v._put(sl, m & (Z > 5.4), B, nrm=(X * 0, (Y + 11) / 14., X * 0 + .7))
    v.ell(-35, -10, 17, 6.4, 8.4, 16, dk(B), z0=0); v.ell(-35, -9, 30, 7, 8, 6, B); v.ell(-24, -5, 45, 6.4, 5, 5, lt(B)); v.ell(33, -7, 47, 4, 4, 2.6, lt(B))
    v.decal(-24, 1, 41, ["..kkk..", ".kkkkk.", "kkkkkk.", ".kkkkk.", "..kkk.."], {'k': ('wood_dark', 0)}); v.decal(34, 1, 45, [".kk", "kk."], {'k': ('wood_dark', 0)}); v.decal(-6, 1, 38, ["k.....", ".kk...", "...kkk"], {'k': dk(B, 2)})
    for i in range(10):
        x = -19 + i * 6; u_ = (x + 38) / 78.; zz = 27 + 9 * u_; s_ = (6, 9, 7)[i % 3]; v.slab([(x - 2, zz + 1), (x + 2, zz + 1), (x + .4, zz - s_)], 'y', -4.6, -2.4, ('petal_white', 3)); 
        if i in (7, 8): v.slab([(x + 1.4, 5), (x + 5, 5), (x + 3.2, 5 + s_ * .8)], 'y', -4.6, -2.4, ('petal_white', 3))
    v.box(-14, -9, 4, 22, -2, 8, ROT, seam=('y', 4)); v.ell(-6, -12, 49, 6, 4, 2, MOSSY); v.ell(6, -13, 47, 6, 3.4, 1.8, dk(MOSSY)); v.tuft(-34, 0, 5, ('reed', 3), seed=3); v.tuft(30, 0, 5, ('reed', 3), seed=5); bottle(v, 26, -2, 24, GLASS[0], 6, 9)
@prop('swamp_reeds', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    r = np.random.RandomState(6)
    for z in (0, 8):
        for i in range(20): y, zz = -11 + r.uniform(-1, 7), z + 2 + r.uniform(0, 5); v.rod((-15 + r.uniform(-1, 2), y, zz), (15 + r.uniform(-3, 1), y, zz), 1.1, [('reed', 3), ('reed', 2), ('reed', 4), ('straw', 3)][r.randint(4)])
        for x in (-8, 7): v.box(x, -12, z + .4, x + 2, -2, z + 8.4, ('leather', 3))
MUCK = [('4.4|.3.', 'reed'), ('.3|33', 'leaf_dark'), ('44|.3', 'grass_swamp'), ('3.|.4', 'bark')]
def bog(g, m, seed=1, k=0.0):
    g.turf(m, 'swamp', k); g.patches(m, 24, seed, .36, .62)
def mud(g, m, seed=1):
    g.put(m, 'mud', 3); g.patches(m, 18, seed, .40, .60); g.rim(m, 'mud', 1.5, broken=.25, seed=seed); g.fringe(m, 'swamp', seed, 3, .6)
def puddle(g, m):
    g.put(m, 'water_swamp', 3); g.put(m & shift(m, 0, 3) & shift(m, 2, 0) & shift(m, -2, 0) & (g.n(8, 3, 1) > .5), 'water_swamp', 4); g.put(g.edge(m, 0, 1), 'water_swamp', 1.5); g.put(shift(m, 0, 1) & ~m, 'water_swamp', 6)

@makes('swamp', 0)
def _(Y):
    """The long planks: a boardwalk over black water, two dead cypresses, and the blimp slung between them."""
    g = Y.g; W0 = g.ell(16, 34, 104, 40, 8, 1, 2.6) & (g.Y > -10); land = g.ell(12, 4, 150, 92, 10, 2, 2.4); bog(g, land, 3, .5); m0 = g.poly([(-150, -34), (-60, -44), (100, -40), (140, 0), (136, 80), (60, 96), (-60, 98), (-140, 70)], 10, 4); mud(g, m0 & ~grow(W0, 2), 5)
    W0 = g.wet(W0, 'water', .5, 5); near = grow(W0, 12) & ~grow(W0, 5); g.add(near & g.on, -.5); g.strew(grow(W0, 14) & ~grow(W0, 6), [('4.4.|.33.|.22.', 'reed'), ('.4..|43.4|.332|.22.', 'reed'), ('3.3|.2.', 'leaf_dark')], 46, 6, gap=9)
    g.strew(land & g.on & ~grow(W0, 14), MUCK, 60, 7, gap=12); g.kind('soil', m0 & ~W0)
    for i, (x, y, a, b) in enumerate(((-108, 40, 13, 7), (122, 54, 12, 6), (-92, -20, 11, 5))): puddle(g, g.ell(x, y, a, b, 3, 8 + i, 2.0, 12))
    walk = (g.rect(-104, -2, 122, 25) | g.rect(-20, -2, 52, 37)); q = walk & (g.n(30, 9, 1) > -.1); f = grow(q, 1); cut = [g.rect(-104 + i * 6, -8, -98 + i * 6, -2 + int(rnd(i, 3) * 4)) for i in range(40)]
    for c in cut: q &= ~c
    planking(g, q, 10, 'y', 'bark_pale', 2.0, 6, 70); g.put(q & (g.n(12, 11) > .66), 'bark_pale', 1.5); g.strew(q, [('33|.3', 'leaf_dark'), ('3.|33', 'leaf_dark'), ('.3|3.', 'grass_swamp')], 16, 12, gap=16)
    t = {(x, y) for x in range(-7, 8) for y in (0, 1)} | {(x, 2) for x in range(-1, 3)}; g.kind('road', t)
    for x in range(-100, 124, 22):                                               # the heads of the piles along both sides
        for y in (-1, 25): 
            if -20 < x < 52 and y == 25: continue
            g.stamp(x + 3, y + 1, '.44.|4333|3222|.11.', 'bark_pale')
    d = Y.model(-48, -64, 80, 16, 80); z = 14
    for x, y, q_ in ((-13, -3, 3), (22, -2, -2), (50, -3, -3), (-13, -29, 2), (50, -29, -2)): d.line3([(x, y, 0), (x + q_, y, 9), (x, y, z + (12 if x != 22 else 0))], 1.9, ROT)
    d.deck(-16, -32, 54, -4, z, ('bark_pale', 2), 3, 6, 'x', ROT); d.steps(0, 17, -5, 2, 5, 5, ('bark_pale', 2)); d.rope((-13, -3, z + 11), (1, -3, z + 9), 3, ('straw', 2), .8); d.rope((18, -3, z + 9), (50, -3, z + 11), 4, ('straw', 2), .8); d.post(1, -3, z, z + 10, ROT, 1.2); d.post(18, -3, z, z + 10, ROT, 1.2)
    d.line3([(50, -29, z), (52, -28, z + 24), (47, -26, z + 34), (40, -25, z + 35)], 1.6, ROT, r2=1); bottle(d, 40, -25, z + 20, GLASS[0], 7, 6); d.barrel(-8, -22, z, 4.4, 9, ROT, ('iron', 2)); d.ell(-9, -20, z + 9, 4, 3, 1.4, MOSSY)
    Y.dry = (17, 13); Y.set_dock(d); Y.moor(24, -38, 'r', -6); Y.put('swamp_cypress', -68, -12); Y.put('swamp_cypress', 112, -10, True); Y.nose((104, -92), 5, 'vine'); Y.rope((-57, -49), (-38, -106), 3, 'vine'); Y.lamp('glowshroom', 40, -54, 1.6); Y.lamp('glowshroom', -100, -104, .8); Y.lamp('glowshroom', 78, -92, .8); Y.lamp('glowshroom', -36, -92, .7)
    Y.put('swamp_porch', -114, 78); Y.put('swamp_traps', 142, 14); Y.put('swamp_jars', -94, -8); Y.put('swamp_sign', -122, 2); Y.put('swamp_lamp', -112, 34); Y.put('swamp_lamp', 130, 40, True); Y.put('swamp_reeds', 62, 100); Y.smoke('motes', 16, 40, .6)
    Y.who(-122, 80, 'villager_l', ['Do not whistle. Something out there whistles back.', 'My grandmother filled those bottles. Nobody has had to fill them since.'], 'the traveler', sit=True); Y.who(34, 24, 'villager_m16', ['Stay on the planks. I mean it.', 'Eels to Inkhaven. People pay good money for them. I do not ask.'], 'the porter')

@makes('swamp', 1)
def _(Y):
    """The lodge: a mound of sticks and mud to climb, a ring of bottle trees, soup on the fire."""
    g = Y.g; F = g.ell(10, 2, 120, 78, 11, 21, 2.3); bog(g, F, 22, .5); M_ = g.ell(18, 2, 86, 54, 10, 23, 2.2) | g.mouth([(108, -30), (70, -6), (12, 12)], 40, 30, 6, 24); mud(g, M_, 25); g.kind('soil', M_)
    for i, (x, y, a, b) in enumerate(((-34, 30, 13, 7), (70, 34, 15, 7), (-58, -30, 12, 6), (92, 14, 9, 5))): puddle(g, g.ell(x, y, a, b, 3, 26 + i, 2.0, 12))
    pts = [(112, -28), (86, -12), (56, 4), (24, 13), (2, 14)]; D, T, Q = g.along(pts); k = np.floor(T / 8.).astype(int); f = T - k * 8; q = (D < 11) & (f < 6.4) & (T > 0) & (T < 124); g.add(shift(q, 1, 2) & ~q, -1.0); g.put(q, 'bark_pale', 2); g.put(q & (f < 1), 'bark_pale', 3); g.put(q & (f > 5.4), 'bark_pale', 1); t = np.array([rnd(i, 7) for i in range(k.max() + 1)])[k]; g.add(q & (t > .7), -.5); g.r[q & (t < .10)] = ID['mud']; g.kind('path', q, .4)
    g.strew(F, MUCK, 80, 27, gap=11); g.tracks([(-60, 40), (-30, 14), (-6, 22)], '-.|--', 8, 7)
    for i, (x, y) in enumerate(((-84, 8), (-70, 44), (-20, 56), (40, 60), (-88, -34))): g.stamp(x, y, ['.44..|45543|.3332', '.444.|45554|43333|.222.', '44.|443|.22'][i % 3], 'stone', on=F)
    d = Y.model(-64, -64, 96, 16, 110); r = np.random.RandomState(8); cx, cy, h = 16, -16, 30
    d.ell(cx, cy, 0, 35, 17, h, ('mud', 3), z0=0); d.cyl(cx, cy, 17, h - 4, h, ('mud', 4), ry=9)
    for i in range(130):                                                         # sticks, every way
        a = r.uniform(-.05, 1.05) * math.pi; e = r.uniform(0, 1) ** .8; q = math.cos(e * 1.35); x, y, z = cx + math.cos(a) * 35 * q, cy + math.sin(a) * 17 * q, h * math.sin(e * 1.35); t = r.uniform(-1, 1); L = r.uniform(5, 13)
        d.rod((x - L / 2, y + .4, max(0, z - t * 3)), (x + L / 2, y + .8, max(0, z + t * 3)), r.uniform(.8, 1.5), [ROT, ('bark', 3), ('bark_pale', 2), ('bark', 2)][r.randint(4)])
    for i in range(5): z = 6 * (i + 1); y = 1 - i * 3.6; d.rod((0, y, z - 1.8), (18, y, z - 1.8), 2.3, ('bark_pale', 3)); d.ball(-.6, y, z - 1.8, 2.2, ('wood_light', 4)); d.ball(18.6, y, z - 1.8, 2.2, ('wood_light', 4))
    d.deck(cx - 16, cy - 11, 52, cy + 5, h + 2, ('bark_pale', 2), 2, 5, 'x', ROT); d.post(50, cy + 3, 0, h, ROT, 1.7); d.post(50, cy - 9, 0, h, ROT, 1.7); d.rail((22, cy + 4, h + 2), (51, cy + 4, h + 2), 8, ROT, 8)
    d.line3([(cx - 14, cy - 6, h), (cx - 18, cy - 6, h + 22), (cx - 12, cy - 6, h + 42), (cx - 15, cy - 6, h + 58)], 2.2, ROT, r2=1.2); d.line3([(cx - 13, cy - 6, h + 40), (cx - 24, cy - 5, h + 44), (cx - 30, cy - 5, h + 42)], 1.2, ROT); bottle(d, cx - 29, cy - 5, h + 26, GLASS[1], 8, 6); bottle(d, cx - 21, cy - 5, h + 28, GLASS[2], 6, 8); beard(d, cx - 25, cy - 4.6, h + 43, 4, 4); d.ell(34, 4, 6, 6, 4, 5, MOSSY); d.ell(-8, -2, 9, 6, 4, 5, MOSSY)
    Y.set_dock(d); Y.moor(66, -50, 'l', 0); Y.nose((2, -108), 2, 'vine'); Y.rope((-60, -49), (150, -28), 7, 'vine'); g.stamp(150, -26, '.3.|.2.|121', 'bark'); Y.lamp('glowshroom', -13, -78, 1.5); Y.wall((3, -1), (3, -2), (-2, -1), (-2, -2))
    Y.put('swamp_bottletree', -62, -16); Y.put('swamp_bottletree', -110, 44); Y.put('swamp_bottletree', 104, 66, True); Y.put('swamp_cauldron', -72, 24); Y.put('swamp_hammock', -56, 92); Y.put('swamp_sign', 116, 6); Y.put('swamp_jars', 72, 14); Y.put('swamp_traps', 58, 50, True); Y.put('swamp_lamp', 80, -34, True); Y.smoke('smoke', -72, -4, .8)
    Y.who(-64, 94, 'villager_m44', ['The soup is good. The green comes from the light.', 'Something big built that mound. It has not asked for it back.'], 'the traveler', sit=True); Y.who(36, 20, 'villager_m23', ['Step on the logs, not between them.', 'Count the trees. If there is one more than last time, walk faster.'], 'the porter')

@makes('swamp', 2)
def _(Y):
    """The raft: a floating stage on barrels at the edge of the pond, punts tied to it, and a skull to wait in."""
    g = Y.g; W0 = g.ell(54, 50, 84, 38, 8, 41, 2.4) & (g.Y > 0) & ~g.rect(-40, -20, 26, 30); land = g.ell(4, 6, 140, 88, 11, 42, 2.4); bog(g, land, 43, .5); m0 = g.poly([(-124, -60), (-40, -44), (70, -40), (120, -10), (130, 60), (60, 104), (-30, 92), (-92, 60)], 10, 44); mud(g, m0, 45); W0 = g.wet(W0, 'water', .5, 5)
    g.add((grow(W0, 12) & ~grow(W0, 5)) & g.on, -.5); g.strew(grow(W0, 15) & ~grow(W0, 6), [('4.4.|.33.|.22.', 'reed'), ('.4..|43.4|.332|.22.', 'reed'), ('3.3|.2.', 'leaf_dark')], 50, 46, gap=8); way = g.mouth([(-126, -76), (-70, -30), (-20, 6), (10, 12)], 36, 26, 5, 47); g.turf(way, 'path', -.5); g.rim(way, 'dirt', 2.5, broken=.35); g.patches(way, 16, 48); g.fringe(way, 'swamp', 49, 3, .5)
    g.strew(land & g.on & ~way & ~grow(W0, 15), MUCK, 70, 50, gap=11); g.kind('soil', m0 & ~W0); g.kind('path', way)
    for i, (x, y, a, b) in enumerate(((-84, 34, 14, 7), (-50, 66, 11, 5))): puddle(g, g.ell(x, y, a, b, 3, 51 + i, 2.0, 12))
    d = Y.model(-64, -64, 160, 80, 90); z = 10
    for x in (-11, 5, 21, 37, 53): d.ycyl(-31, -1, x, 5, 5.4, ('wood', 2)); d.ycyl(-26, -24, x, 5, 5.8, ('iron', 2)); d.ycyl(-9, -7, x, 5, 5.8, ('iron', 2)); d.ycyl(-1, 0, x, 5, 4, ('wood', 3))
    d.deck(-17, -33, 60, -2, z + 2, ('bark_pale', 3), 2, 6, 'x', ROT); d.steps(0, 17, -3, 1, 6, 5, ('bark_pale', 2)); d.box(-17, -3, z, 60, -1.6, z + 2, ('straw', 2))
    for x, y in ((-15, -5), (58, -5), (-15, -31), (58, -31)): d.post(x, y, 0, z + 14, ROT, 1.8); d.cyl(x, y, 2.6, z + 8, z + 10, ('straw', 3))
    d.rope((-15, -5, z + 11), (0, -4, z + 9), 2, ('straw', 2), .8); d.rope((18, -4, z + 9), (58, -5, z + 11), 4, ('straw', 2), .8); d.post(0, -4, z, z + 10, ROT, 1.2); d.post(18, -4, z, z + 10, ROT, 1.2)
    d.line3([(44, -28, z), (45, -28, z + 40), (40, -26, z + 48), (32, -26, z + 47)], 1.8, ROT, r2=1.1); bottle(d, 32, -26, z + 31, GLASS[0], 9, 7); d.barrel(-7, -24, z + 2, 4.4, 9, ROT, ('iron', 2)); d.crate(22, -29, z + 2, 10, 8, 8, ROT, dk(ROT))
    for bx, by, c in ((66, 40, ('leaf_dark', 3)), (98, 56, ('bark_pale', 2))):                              # the punts, on the water
        d.slab([(bx - 25, by - 5), (bx - 20, by - 8), (bx + 20, by - 8), (bx + 25, by - 5), (bx + 25, by + 3), (bx + 20, by + 6), (bx - 20, by + 6), (bx - 25, by + 3)], 'z', 0, 5, c)
        d.cutaway(bx - 20, by - 6, 2, bx + 20, by + 4, 6); d.box(bx - 20, by - 6, 1, bx + 20, by + 4, 2, dk(c, 2), seam=('x', 6)); d.box(bx - 9, by - 7, 3, bx - 4, by + 5, 5, lt(c)); d.box(bx + 8, by - 7, 3, bx + 13, by + 5, 5, lt(c)); d.rod((bx - 16, by - 2, 5), (bx + 28, by + 2, 6), .8, ('wood_light', 3), shaded=False)
    Y.set_dock(d); Y.moor(38, -42, 'r', -4); Y.nose((128, -48), 5, 'vine'); Y.put('swamp_lamp', 134, -2, True); Y.lamp('glowshroom', 32, -72, 1.6); Y.rope((-57, -49), (-58, -26), 6, 'vine'); g.stamp(-58, -24, '.3.|.2.|121', 'bark'); Y.wall((3, -1), (3, -2))
    Y.put('swamp_skull', -84, 24); Y.put('swamp_reeds', 80, -8); Y.put('swamp_traps', 104, 2); Y.put('swamp_sign', -112, -14); Y.put('swamp_jars', -36, -10); Y.put('swamp_lamp', -46, 66); Y.smoke('motes', 70, 50, .6)
    Y.who(-88, 26, 'villager_m47', ['It has been dead a hundred years. I still check first.', 'Sit down, there is room. Just do not touch the teeth.'], 'the traveler', sit=True); Y.who(40, 14, 'villager_m29', ['It moves a little when you step on. That is normal.', 'The punts go to the islands. Those trips are extra.'], 'the porter')


# ==================================================================== the Glowcap Deep
STEM, CAPV, CAPB, CAPR, GLOW = ('fur_cream', 2), ('cloth_purple', 3), ('cloth_blue', 3), ('petal_red', 3), ('magic_teal', 3)
def cap(v, x, y, z, r, h, col=CAPV, ry=None, spots=7, seed=1, gills=('petal_violet', 4), lip=2.0, spot=('petal_white', 3), glow=False, flat=0.0):
    """A mushroom's cap: domed, spotted, a pale lip round its edge and gills in the shade under it."""
    ry = ry or r * .72; v.cyl(x, y, r * .93, z - 1, z + 1, dk(gills), ry=ry * .93); v.cyl(x, y, r, z + 1, z + 1 + lip, gills if not glow else GLOW, ry=ry, glow=glow); g = v._sub(x - r - 1, y - ry - 1, z + lip, x + r + 1, y + ry + 1, z + lip + h + 2); sl, (X, Y, Z) = g; U, W, Q = (X - x) / r, (Y - y) / ry, (Z - z - lip) / h; rho = np.hypot(U, W)
    m = (np.where(rho < flat, 0, (rho - flat) / (1 - flat)) ** 2 + np.clip(Q, 0, 9) ** 2 <= 1) & (Q >= 0); nr = (U * .9, W * .9, Q * .9 + .12); v._put(sl, m, col, nrm=nr); q = np.random.RandomState(seed)
    got = []
    for i in range(spots * 12):
        a = q.uniform(0, TAU) if i else 1.3; e = math.sqrt(q.uniform(.02, .80)); u0, w0 = math.cos(a) * e, math.sin(a) * e; s_ = q.uniform(.10, .19) * (1.2 if r < 16 else 1)
        if len(got) >= spots or any(math.hypot(u0 - b[0], w0 - b[1]) < (s_ + b[2]) * 1.7 for b in got): continue
        got.append((u0, w0, s_)); v._put(sl, m & ((U - u0) ** 2 + ((W - w0) * 1.05) ** 2 < s_ ** 2) & (np.hypot(rho, Q) > .86), spot, nrm=nr)
def stem(v, x, y, r, z0, z1, col=STEM, bend=0.0, skirt=True, foot=1.35):
    n = max(3, int((z1 - z0) / 5)); f = lambda t: (x + bend * math.sin(t * math.pi), y, z0 + (z1 - z0) * t); v.line3([f(i / n) for i in range(n + 1)], r * foot, col, r2=r * .9)
    for i in range(3): a = (i + .5) / 3. * math.pi; v.rod((x + math.cos(a) * r * .9 + bend * .6, y + math.sin(a) * r * .8, z0 + 2), (x + math.cos(a) * r * .8 + bend * .9, y + math.sin(a) * r * .7, z1 - 4), .72, dk(col), shaded=False)
    if skirt: t = .72; a, b, c = f(t); v.cone(a, b, r * 1.9, c - 4, c + 1, lt(col), ry=r * 1.3, r1=r)
def capling(v, x, y, h, r, col, seed=1, bend=1.0):
    stem(v, x, y, max(1.1, r * .30), 0, h, STEM, bend, False); cap(v, x, y, h, r, r * .8, col, spots=3 if r > 4 else 1, seed=seed, lip=1)
@prop('fungal_lamp', room=(1, 1, 0, 0), h=56, light='glowshroom', far=1.5)
def _(v):
    """A tall curled stalk with a cap of light hanging from it."""
    v.line3([(-3, -7, 0), (-5, -7, 12), (-3, -7, 26), (2, -7, 38), (8, -7, 42), (12, -7, 38)], 2.2, ('leaf_teal', 2), r2=1.0); v.cone(12, -7, 6, 28, 36, GLOW, ry=4.4, r1=1.6, glow=True); v.cyl(12, -7, 6.2, 27, 28.6, ('magic_teal', 4), ry=4.6, glow=True); v.ball(12, -7, 25.6, 1.8, ('magic_teal', 4), glow=True); v.cyl(12, -7, 1.6, 35, 38, ('leaf_teal', 2)); capling(v, 3, -5, 6, 3.4, CAPB, 2); v.tuft(-4, -3, 4, ('leaf_teal', 3), seed=2)
@prop('fungal_hut', foot=(4, 1), room=(1, 1, 1, 0), h=88, light='glowshroom', far=1.2)
def _(v):
    """A cap as big as a roof, its stem hollowed out for a seat."""
    v.cyl(0, -13, 22, 0, 40, STEM, ry=12, taper=.06); 
    for i in range(12): a = (i + .5) / 12. * math.pi; v.rod((math.cos(a) * 22, -13 + math.sin(a) * 12, 1), (math.cos(a) * 20.6, -13 + math.sin(a) * 11.2, 38), .8, dk(STEM), shaded=False)
    v.cutaway(-15, -12, 0, 15, 4, 34); v.slab([(-16, 0), (16, 0), (16, 30), (10, 36), (-10, 36), (-16, 30)], 'y', -15, -12, ('petal_violet', 1)); v.box(-15, -9, 0, 15, -1, 7, ('leaf_blossom', 2)); v.box(-16, -10, 6, 16, 0, 9, ('petal_violet', 4), seam=('x', 8))
    for x in (-15, 13.6): v.box(x, -3, 0, x + 1.6, -.6, 32, lt(STEM))
    cap(v, 0, -13, 38, 40, 28, CAPV, 19, 10, 4); 
    for x, z in ((-9, 30), (9, 28)): v.rod((x, -8, 37), (x, -8, z), .72, STEM, shaded=False); v.ball(x, -8, z - 2, 2.2, ('magic_teal', 4), glow=True)
    capling(v, -26, -4, 8, 5, CAPB, 3); capling(v, 27, -3, 6, 4, CAPR, 5); v.tuft(24, 0, 4, ('leaf_teal', 3), seed=4)
@prop('fungal_spores', foot=(2, 1), room=(0, 0, 1, 0), h=32, light='glowshroom')
def _(v):
    """Sacks of spores, one of them leaking light."""
    v.sack(-9, -9, 0, 5.4, 11, ('cloth_purple', 3), ('straw', 2)); v.sack(3, -10, 0, 5, 10, ('petal_violet', 3), ('straw', 2)); v.sack(-3, -4, 0, 4.4, 7, ('cloth_blue', 3), ('straw', 2)); v.ball(5, -6, 6, 1.8, ('magic_teal', 4), glow=True)
    for x, y, q in ((6, -3, 1.6), (9, -2, 1.2), (3, -2, 1.1), (12, -4, 1.4)): v.ball(x, y, q * .6, q, ('magic_teal', 4), glow=True)
    v.drum(12, -8, 3.4, 0, 9, GLOW, glow=True); v.drum(12, -8, 3.7, 0, 1.4, ('leaf_teal', 2)); v.drum(12, -8, 3.6, 9, 11, ('wood_light', 3))
@prop('fungal_crate', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    v.crate(-15, -12, 0, 17, 10, 8, ('leaf_teal', 2), ('leaf_teal', 1)); 
    for x, y, c, q in ((-11, -8, CAPR, 1), (-5, -9, CAPB, 2), (0, -7, ('leaf_autumn', 4), 3)): v.cyl(x, y, 1.3, 7, 11, STEM); cap(v, x, y, 11, 4, 3.4, c, 3, 3, q, lip=1)
    stem(v, 10, -6, 3, 0, 5, STEM, 0, False); cap(v, 10, -6, 5, 6.4, 6, ('petal_yellow', 3), 4.6, 4, 7, lip=1)
@prop('fungal_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    """A shelf mushroom grown flat enough to paint on."""
    stem(v, 0, -7, 2.6, 0, 18, STEM, 2, False); v.ycyl(-8, -5, 0, 27, 13, CAPV); v.ycyl(-5, -4, 0, 27, 11.4, ('petal_violet', 4)); icon(v, .5, -4, 21, 'big', CAPB, CAPR, ('wood_dark', 1)); capling(v, 7, -4, 5, 3.4, CAPR, 3); capling(v, -7, -3, 4, 2.8, CAPB, 6); v.tuft(1, -2, 4, ('leaf_teal', 3), seed=5)
@prop('fungal_umbrella', foot=(3, 1), room=(2, 2, 1, 1), h=72, light='glowshroom', lit=(-20, -8, 36), far=1.3)
def _(v):
    """A wide flat cap with toadstools to sit on under it."""
    stem(v, 0, -14, 3.6, 0, 46, STEM, 3); cap(v, 1, -12, 46, 36, 13, CAPB, 17, 9, 6, flat=.1)
    for x, y, c in ((-15, -4, CAPR), (14, -4, ('petal_yellow', 3)), (0, 2, ('leaf_autumn', 4))): v.cyl(x, y, 3.4, 0, 6, STEM, ry=2.6); cap(v, x, y, 6, 7.4, 3, c, 5, 4, int(x) + 20, lip=1.4, flat=.4)
    for x in (-20, 21): v.rod((x, -8, 46), (x, -8, 38), .72, STEM, shaded=False); v.ball(x, -8, 36, 2.2, ('magic_teal', 4), glow=True)
@prop('fungal_puffs', foot=(2, 1), room=(0, 0, 0, 0), h=24, light='glowshroom')
def _(v):
    for x, y, r in ((-8, -8, 6.6), (5, -9, 5), (11, -4, 3.6), (0, -4, 3)): v.ball(x, y, r * .7, r, ('petal_white', 2)); v.ball(x - r * .3, y + r * .2, r * 1.05, r * .55, ('petal_white', 3)); v.cyl(x, y, 1, r * 1.35, r * 1.5, ('magic_teal', 4), glow=True)
    for x, z in ((-8, 13), (-6, 16), (6, 12), (11, 9)): v.box(x, -6, z, x + 1, -5, z + 1, ('magic_teal', 4), glow=True)
@prop('fungal_bells', foot=(2, 1), room=(1, 1, 0, 0), h=56, light='glowshroom')
def _(v):
    """Bell mushrooms, five on one root, a light in each."""
    for x, h, b, r in ((-10, 26, -3, 5), (-2, 40, 1, 6.4), (7, 30, 3, 5.4), (13, 17, 2, 4), (-15, 13, -2, 3.6)): stem(v, x, -8, 1.5, 0, h, ('leaf_teal', 3), b, False); v.cone(x, -8, r, h - r * .9, h + r * .9, GLOW, ry=r * .72, r1=r * .25, glow=True); v.cyl(x, -8, r + .4, h - r * .9 - 1, h - r * .9 + .6, ('magic_teal', 4), ry=r * .76, glow=True); v.cone(x, -8, r * .8, h, h + r * 1.1, ('leaf_teal', 3), ry=r * .6, r1=0)
MOLD = [('.4.|343|.2.', 'petal_violet'), ('4|2', 'magic_teal'), ('.4.|4.4', 'moss_fungal'), ('4.|.4', 'magic_teal'), ('.55.|5445|.22.', 'petal_violet'), ('5', 'magic_teal')]
def threads(g, m, x, y, n=9, L=80, seed=1, ramp='magic_teal', spread=(0, TAU)):
    """The roots of the mushrooms: threads of light that branch out through the ground."""
    r = np.random.RandomState(seed); q = np.zeros((g.h, g.w)); todo = [(x, y, spread[0] + (spread[1] - spread[0]) * (i + r.uniform(.2, .8)) / n, L * r.uniform(.7, 1.1), 3.0) for i in range(n)]
    while todo:
        x, y, a, l, w = todo.pop(); l0 = l
        while l > 0:
            ix, iy = int(math.floor(x - g.x0)), int(math.floor(y - g.y0)); k = w * (l / l0) ** .6
            if 0 <= ix < g.w - 1 and 0 <= iy < g.h - 1 and m[iy, ix]: q[iy, ix] = max(q[iy, ix], k + .4)
            if k > 1.7 and 0 <= ix < g.w - 1 and 0 <= iy < g.h - 1 and m[iy + 1, ix]: q[iy + 1, ix] = max(q[iy + 1, ix], k - 1)
            if r.rand() < .35: a += r.uniform(-.42, .42)
            if l > 14 and r.rand() < .055: todo.append((x, y, a + r.choice([-1, 1]) * r.uniform(.5, 1.1), l * .55, k * .7))
            x += math.cos(a); y += math.sin(a) * .9; l -= 1
    on_ = q > 0; g.put(grow(on_, 1) & m & ~on_, 'moss_fungal', 3); g.put(on_, ramp, 2); g.put(q > 1.6, ramp, 3); g.put(q > 2.5, ramp, 4); return on_
def deep(g, m, seed=1, k=-.5):
    g.turf(m, 'fungal', k); g.patches(m, 24, seed, .36, .62)

@makes('fungal', 0)
def _(Y):
    """The caps: three giant mushrooms, each taller than the last, for steps, and threads of light in the ground under them."""
    g = Y.g; F = g.ell(14, 0, 136, 84, 12, 1, 2.3); deep(g, F, 2); way = g.mouth([(-118, 62), (-70, 34), (-26, 16), (10, 12)], 36, 30, 6, 3); g.turf(way, 'path', -.5); g.rim(way, 'dirt', 2.5, broken=.4); g.patches(way, 18, 4); g.fringe(way, 'fungal', 5, 3, .55)
    dish = g.ell(14, 2, 76, 44, 8, 6); g.turf(dish & ~way, 'fungal', -1.5); g.add(dish & ~way & (g.n(10, 7) > .55), .5); g.rim(dish & ~way, 'moss_fungal', 1.5, broken=.3); g.fringe(dish & ~way, 'fungal', 8, 2, .5); threads(g, F & ~way, 14, -2, 13, 92, 9); threads(g, way, 14, 0, 7, 60, 10, spread=(.1, math.pi))
    g.strew(F & ~way, MOLD, 90, 11, gap=10); g.kind('path', way)
    for i, (x, y, a, b) in enumerate(((-72, -28, 14, 8), (100, 34, 16, 8), (-40, 58, 12, 6))): m = g.ell(x, y, a, b, 3, 12 + i, 2.0, 12); g.put(grow(m, 2), 'moss_fungal', 2.5); g.put(m, 'magic_teal', 2); g.put(m & (g.n(6, 15 + i, 1) > .5), 'magic_teal', 3); g.put(m & (g.n(5, 18 + i, 1) > .75), 'magic_teal', 4)
    d = Y.model(-64, -96, 128, 16, 130)
    stem(d, 40, -26, 11, 0, 34, STEM, 0, False, 1.2); cap(d, 40, -26, 32, 33, 9, CAPV, 19, 9, 5, flat=.55); stem(d, 12, -13, 7, 0, 18, STEM, 0, False, 1.2); cap(d, 12, -13, 17, 21, 6, CAPB, 12, 7, 8, flat=.45); stem(d, -8, -4, 5, 0, 7, STEM, 0, False, 1.2); cap(d, -8, -4, 6, 13, 4, CAPR, 7, 5, 12, flat=.4); d.cyl(8, 0, 6, 0, 3, STEM, ry=4); cap(d, 8, 0, 2, 9, 2.4, ('petal_yellow', 3), 5.4, 4, 3, flat=.4, lip=1.2)
    stem(d, 66, -34, 3.4, 40, 96, STEM, 4); cap(d, 66, -34, 96, 17, 12, CAPR, 10, 6, 3); d.rod((58, -30, 97), (58, -30, 88), .72, STEM, shaded=False); d.ball(58, -30, 85, 2.8, ('magic_teal', 4), glow=True); d.rod((75, -30, 97), (75, -30, 91), .72, STEM, shaded=False); d.ball(75, -30, 88, 2.4, ('magic_teal', 4), glow=True)
    for x, y, z_, r_ in ((-16, -14, 0, 4), (78, -8, 0, 5), (70, -4, 0, 3.4)): capling(d, x, y, 7 if r_ < 4 else 11, r_, CAPB if x < 0 else CAPR, int(r_ * 3))
    Y.set_dock(d); Y.moor(16, -68, 'l', -4); Y.nose((-84, -98), 5, 'vine'); Y.rope((-54, -49), (68, -122), 1, 'vine'); Y.lamp('glowshroom', 58, -115, .9); Y.lamp('glowshroom', 75, -118, .7)
    Y.put('fungal_lamp', -86, -58, True); Y.put('fungal_hut', -104, 0); Y.put('fungal_spores', 94, 6); Y.put('fungal_crate', 72, 22); Y.put('fungal_sign', -62, 60); Y.put('fungal_bells', 116, -20); Y.put('fungal_lamp', 66, 70, True); Y.put('fungal_puffs', -8, 66); Y.smoke('motes', 14, 10, .8)
    Y.who(-104, 2, 'villager_m11', ['It grew back once. The bench had to be cut again.', 'Is it morning? I never can tell down here.'], 'the traveler', sit=True); Y.who(44, 16, 'villager_m38', ['Yellow, red, blue, purple. Big steps now.', 'They bounce a little. Everybody likes the red one.'], 'the porter')

@makes('fungal', 1)
def _(Y):
    """The ring: a circle nobody planted, and the trunk of a dead giant with shelves growing up it like a stair."""
    g = Y.g; cx, cy = 14, 4; F = g.ell(cx, cy, 132, 86, 11, 21, 2.3); deep(g, F, 22); R_ = np.hypot(g.X - cx, (g.Y - cy) * 1.36) + (g.n(20, 23) - .5) * 9
    way = g.mouth([(122, -62), (88, -34), (50, 2), (14, 12)], 34, 26, 6, 24); inner = (R_ < 86) & ~way; g.turf(inner, 'fungal', -1.5); g.patches(inner, 16, 25); lush = (R_ >= 78) & (R_ < 98) & F; g.turf(lush, 'fungal', 1.0); g.add(lush & (g.n(6, 26, 1) > .5), .5); g.rim(lush & ~way, 'moss_fungal', 2, broken=.4)
    g.turf(way, 'path', -.5); g.rim(way, 'dirt', 2.5, broken=.4); g.patches(way, 16, 27); g.fringe(way, 'fungal', 28, 3, .55); r = np.random.RandomState(4)
    for i in range(27):                                                          # the ring itself, drawn small in the moss
        t = i / 27. * TAU + r.uniform(-.05, .05); q = 88 + r.uniform(-4, 4); x, y = cx + math.cos(t) * q, cy + math.sin(t) * q / 1.36
        g.stamp(x, y, ['..344..|.34aa3.|34a4433|3333a32|.11111.|...ed..|...ed..', '.344.|34a43|33332|.111.|..e..|..d..', '...44...|..34a3..|.344433.|3a433a32|.111111.|...ed...|...ed...|...dd...'][i % 3], ['petal_red', 'cloth_purple', 'cloth_blue'][i % 3], 'petal_white', on=F)
    threads(g, inner, cx, cy - 10, 9, 70, 29, 'magic_violet'); g.strew(F & ~way, MOLD, 80, 30, gap=10); g.kind('path', way)
    d = Y.model(-64, -64, 128, 16, 130); x0, y0 = 14, -18; h = 58; B = ('fur_cream', 1)
    d.cyl(x0, y0, 20, 0, h, B, ry=12, taper=.10); d.noisy(B, 4, .6, 6)
    for i in range(15): a = (i + .5) / 15. * math.pi; d.rod((x0 + math.cos(a) * 20, y0 + math.sin(a) * 12, 1), (x0 + math.cos(a + .05) * 18, y0 + math.sin(a + .05) * 10.8, h - 2), 1.0, dk(B) if i % 3 else lt(B), shaded=False)
    for i in range(6): t = i / 5. * math.pi; d.line3([(x0 + math.cos(t) * 18, y0 + math.sin(t) * 11, 9), (x0 + math.cos(t) * 27, y0 + math.sin(t) * 16, 0)], 4, B, r2=1.6)
    d.cyl(x0, y0, 18.4, h - 2, h, dk(B), ry=11); d.cyl(x0, y0, 15, h - 1, h + .6, ('petal_violet', 2), ry=8.6)
    for i in range(8):                                                           # the shelves
        t = (.98 - i * .135) * math.pi; z = 5 + i * 6.6; x, y = x0 + math.cos(t) * 23, y0 + math.sin(t) * 13.4; c = [('leaf_autumn', 4), ('petal_yellow', 3)][i % 2]; d.ell(x, y, z, 11, 7, 3.4, ('fur_cream', 3), z0=z - 3); d.ell(x, y, z + .6, 10.4, 6.6, 2.6, c, z0=z + .6); d.ell(x + .5, y - .6, z + 2, 6.4, 4, 1.6, lt(c), z0=z + 2)
    d.deck(30, -30, 72, -8, h, ('petal_violet', 3), 3, 6, 'x', ('petal_violet', 2)); d.cyl(66, -19, 4, 0, h - 3, STEM, ry=3); cap(d, 66, -19, h - 9, 14, 5, CAPV, 9, 0, 1, flat=.5); 
    for a, b in (((31, -8.6, h), (71, -8.6, h)), ((71, -29, h), (71, -9, h))): d.rail(a, b, 8, ('leaf_teal', 3), 8)
    d.line3([(8, -24, h), (4, -24, h + 18), (8, -24, h + 34)], 2.4, STEM, r2=1.6); cap(d, 9, -24, h + 34, 13, 9, CAPB, 8, 5, 4); d.rod((16, -20, h + 35), (16, -20, h + 27), .72, STEM, shaded=False); d.ball(16, -20, h + 24, 2.6, ('magic_teal', 4), glow=True)
    Y.set_dock(d); Y.moor(92, -76, 'l', 6); Y.nose((14, -112), 3, 'vine'); Y.rope((-60, -49), (164, -48), 7, 'vine'); Y.put('fungal_lamp', 170, -8, True); Y.lamp('glowshroom', 16, -103, .9); Y.wall((3, -1), (3, -2), (4, -1), (4, -2))
    Y.put('fungal_umbrella', -70, 40); Y.put('fungal_puffs', 84, 58); Y.put('fungal_puffs', -48, -28, True); Y.put('fungal_crate', 92, 6); Y.put('fungal_spores', 60, 14); Y.put('fungal_sign', 116, 26); Y.put('fungal_lamp', -26, 70); Y.put('fungal_bells', -84, -8)
    Y.who(-85, 38, 'villager_m32', ['Step over the ring, never on it. That is what my mother said.', 'They say if you fall asleep in the circle, you wake up in it. Of course you do.'], 'the traveler', sit=True); Y.who(42, 18, 'villager_m06', ['Up the shelves. The orange ones are the strong ones.', 'Hold your nose near the sacks. Trust me.'], 'the porter')

@makes('fungal', 2)
def _(Y):
    """The bell stalk: one tall mushroom, brackets winding up it, bells of light under its cap, a net of threads on the ground."""
    g = Y.g; cx, cy = 14, 0; F = g.poly([(-110, 10), (-80, -50), (-10, -76), (80, -70), (134, -20), (124, 44), (60, 80), (-20, 82), (-86, 70)], 11, 41); deep(g, F, 42); X, Yy = g.warp(5, 43, 20); r = 17.0                       # a net of light, every hole of it another shape
    pts = g.grid(F, 34, 28, 44, 1.6, .3, 3, 2.0); who, d1, d2 = g.cells([(p[0], p[1], 17, 14, 0, 2.0) for p in pts]); e = np.sqrt(d2) - np.sqrt(d1); net_ = (e < .13) & F; fade = np.hypot(g.X - cx, (g.Y - cy) * 1.4) + (g.n(18, 45) - .5) * 40
    g.put(grow(net_, 1) & F & ~net_, 'moss_fungal', 2.5); g.put(net_ & (fade < 150), 'magic_teal', 1); g.put(net_ & (fade < 96), 'magic_teal', 2); g.put(net_ & (fade < 52), 'magic_teal', 3); g.strew(net_ & (e < .05) & (fade < 120), [('.4.|444|.4.', 'magic_teal'), ('44|44', 'magic_teal')], 26, 46, gap=16)
    way = g.mouth([(-112, 88), (-72, 58), (-26, 26), (10, 12)], 34, 28, 6, 47); g.turf(way, 'path', -.5); g.rim(way, 'dirt', 2.5, broken=.4); g.patches(way, 16, 48); g.fringe(way, 'fungal', 49, 3, .55); g.strew(F & ~way, MOLD, 70, 50, gap=11); g.kind('path', way)
    d = Y.model(-64, -80, 128, 16, 156); x0, y0 = 16, -18; z = 56
    stem(d, x0, y0, 10, 0, 118, STEM, 0, False, 1.25)
    for i in range(7): t = i / 6. * math.pi; d.line3([(x0 + math.cos(t) * 9, y0 + math.sin(t) * 7, 12), (x0 + math.cos(t) * 21, y0 + math.sin(t) * 13, 0)], 3.6, STEM, r2=1.4)
    for i in range(9):                                                           # brackets, winding up
        t = (1.06 - i * .16) * math.pi; zz = 5 + i * 5.8; x, y = x0 + math.cos(t) * 17, y0 + math.sin(t) * 11.6; d.ell(x, y, zz, 9, 6, 3, ('fur_cream', 3), z0=zz - 2.4); d.ell(x, y, zz + .6, 8.6, 5.6, 2.4, CAPR, z0=zz + .6); d.ball(x - 2, y + 1, zz + 2.6, 1.4, ('petal_white', 3))
    ring = [(x0 + math.cos(t) * 42, y0 - 1 + math.sin(t) * 20) for t in np.linspace(0, TAU, 40)][:-1]; cap(d, x0, y0 - 1, z - 7, 43, 7, CAPV, 21, 0, 1, flat=.62, lip=1.6); d.slab(ring, 'z', z, z + 1, ('petal_violet', 3)); d.cyl(x0, y0, 9.4, z - 2, 118, STEM, ry=7.4)
    for i in range(24):
        t = i / 24. * TAU; x, y = x0 + math.cos(t) * 40, y0 - 1 + math.sin(t) * 18.6
        if .30 * math.pi < t < .80 * math.pi and i % 2 == 0 or True: d.post(x, y, z, z + 8, ('leaf_teal', 3), 1); t2 = (i + 1) / 24. * TAU; d.rod((x, y, z + 8), (x0 + math.cos(t2) * 40, y0 - 1 + math.sin(t2) * 18.6, z + 8), .9, ('leaf_teal', 4), shaded=False)
    cap(d, x0, y0, 114, 40, 24, CAPB, 20, 12, 7)
    for i, (a, L) in enumerate(((.12, 12), (.30, 17), (.5, 13), (.70, 18), (.88, 12))):
        x, y = x0 + math.cos(a * math.pi) * 33, y0 + math.sin(a * math.pi) * 16; d.rod((x, y, 114), (x, y, 114 - L), .72, STEM, shaded=False); d.cone(x, y, 4.2, 107 - L, 114 - L, GLOW, ry=3.2, r1=1.2, glow=True); d.cyl(x, y, 4.6, 106 - L, 107.4 - L, ('magic_teal', 4), ry=3.4, glow=True)
    Y.set_dock(d); Y.moor(104, -74, 'r', 10); Y.nose((178, -56), 4, 'vine'); Y.put('fungal_lamp', 172, -16)
    for a, L in ((.12, 12), (.5, 13), (.88, 12)): Y.lamp('glowshroom', x0 + math.cos(a * math.pi) * 33, y0 + math.sin(a * math.pi) * 16 - 110 + L, .7)
    Y.put('fungal_umbrella', -72, 6); Y.put('fungal_bells', 90, 30); Y.put('fungal_crate', 60, 34); Y.put('fungal_spores', 112, 4); Y.put('fungal_sign', -98, 48); Y.put('fungal_puffs', -30, 74); Y.put('fungal_lamp', 104, 76, True); Y.smoke('motes', 14, -20, .9)
    Y.who(-87, 4, 'villager_m19', ['When the bells swing, it is on its way.', 'I am saving this seat for my cat. She went up an hour ago.'], 'the traveler', sit=True); Y.who(46, 14, 'villager_m43', ['Round and round and up. Do not look down until you are up.', 'Glow jars ride with the lid on. We learned that one the hard way.'], 'the porter')
