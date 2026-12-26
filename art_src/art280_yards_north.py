"""1.18.0: the landing yards of the Emberlands, the Glimmer Highlands and the Frostreach (see art280_yards.py)."""
from art280_yards import *

IRON, IROND, BRASSY, BASALT, ASHY, HOT = ('iron', 3), ('iron', 2), ('brass', 3), ('basalt', 3), ('ash', 4), ('lava', 4)

# ==================================================================== the Emberlands
def rivets(v, x0, x1, y, zs, every=5, col=('iron', 5)):
    for z in zs:
        for x in range(int(x0), int(x1), every): v.box(x, y, z, x + 1, y + 1, z + 1, col, flat=True)
def ore(v, x, y, z, w, d, seed=1, n=9):
    r = np.random.RandomState(seed)
    for i in range(n): a, b, q = x + r.uniform(0, w), y + r.uniform(0, d), r.uniform(1.8, 3); v.ball(a, b, z + q * .5, q, [BASALT, ('basalt', 2), ('ash', 4)][i % 3]); (v.box(a - .6, b + q * .5, z + q * .5, a + 1, b + q * .8, z + q * .5 + 1.4, ('lava', 4), glow=True) if i % 2 == 0 else None)
@prop('volcanic_lamp', room=(1, 1, 0, 0), h=52, light='brazier')
def _(v):
    """A cage of fire on an iron post."""
    v.box(-5, -11, 0, 5, -3, 3, BASALT); v.cyl(0, -7, 1.6, 3, 32, IRON); v.cyl(0, -7, 2.4, 14, 16, IROND); v.ell(0, -7, 34, 5, 3.8, 4, IROND, z1=34)
    for x, h, r in ((-2, 41, 2), (0, 46, 2.6), (2.2, 42, 1.9)): v.cone(x, -7, r, 33, h, ('fire', 3), ry=r * .8, glow=True); v.cone(x, -6.4, r * .5, 33, h - 4, ('fire', 5), ry=r * .5, glow=True)
    for x in (-5, -2, 1.4, 4.2): v.rod((x, -4.4, 33), (x * 1.05, -4.4, 42), .72, IROND, shaded=False)
    v.rod((-5.4, -4.4, 42), (5.4, -4.4, 42), .72, IRON, shaded=False)
@prop('volcanic_hood', foot=(4, 1), room=(1, 1, 1, 0), h=96, light='hearth')
def _(v):
    """An old forge's hood with the fire still in. The warmest bench north of Inkhaven."""
    for x in (-28, 28): v.box(x - 3, -8, 0, x + 3, -2, 40, BASALT, seam=('z', 8)); v.box(x - 4, -9, 0, x + 4, -1, 4, ('basalt', 4))
    v.box(-31, -24, 0, 31, -20, 40, ('basalt', 2), seam=('z', 8))
    for i in range(20): k = i / 20.; w = 33 * (1 - k) + 8 * k; v.box(-w, -25 + 7 * k, 38 + i, w, -1 - 8 * k, 39 + i, ('copper', 2) if i not in (3, 4, 16) else ('copper', 3))
    v.box(-34, -25, 35, 34, 0, 39, ('copper', 3)); rivets(v, -32, 34, -.4, (37,), 6, ('brass', 5)); v.box(-8, -18, 58, 8, -9, 78, ('copper', 2)); v.box(-9, -19, 76, 9, -8, 80, IRON); v.decal(-14, -4, 47, ["pp..", "ppp.", ".ppp", "..pp"], {'p': ('leaf_teal', 3)}); v.decal(17, -6, 52, ["pp", ".p"], {'p': ('leaf_teal', 3)})
    v.box(-9, -20, 0, 9, -14, 8, ('basalt', 3)); v.box(-8, -19, 7, 8, -13.6, 11, ('ember', 2), glow=True)
    for x, h, r in ((-5, 20, 2.6), (0, 26, 3.4), (5, 21, 2.6)): v.cone(x, -16, r, 9, h, ('fire', 3), ry=r * .7, glow=True); v.cone(x, -15, r * .5, 9, h - 5, ('fire', 5), ry=r * .4, glow=True)
    for a, b in ((-24, -11), (11, 24)): v.box(a, -11, 0, b, -2, 7, BASALT); v.box(a - 1, -12, 7, b + 1, -1, 9, ('basalt', 5))
@prop('volcanic_orecart', foot=(2, 1), room=(1, 1, 0, 0), h=32)
def _(v):
    for x in (-8, 8): v.wheel(x, -2, 4, 4, IRON, IROND, ('iron', 4)); 
    v.slab([(-15, 5), (15, 5), (18, 18), (-18, 18)], 'y', -13, -2.4, ('rust', 2)); v.box(-18, -13.6, 17, 18, -1.8, 19, IRON); rivets(v, -14, 15, -2.2, (8, 14), 7, ('iron', 4)); ore(v, -13, -12, 19, 26, 7, 4, 12)
@prop('volcanic_ingots', foot=(2, 1), room=(0, 0, 1, 0), h=28)
def _(v):
    """Ingots, the top ones still glowing."""
    for z in range(4):
        n = 4 - z
        for i in range(n):
            x = -14 + z * 3.6 + i * 7.2; c = [IRON, ('copper', 3), ('iron', 4), ('fire', 3)][z]; v.slab([(x, z * 5), (x + 6.6, z * 5), (x + 5.4, z * 5 + 4.6), (x + 1.2, z * 5 + 4.6)], 'y', -13, -3, c, glow=(z == 3)); 
            if z == 3: v.box(x + 1.4, -12, z * 5 + 4, x + 5, -4, z * 5 + 5, ('fire', 5), glow=True)
@prop('volcanic_coal', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    v.box(-15, -13, 0, 15, -2, 10, ('wood_dark', 2), seam=('z', 5)); 
    for x in (-15, -1, 13): v.box(x, -3, 0, x + 2, -1.4, 12, IRON)
    r = np.random.RandomState(6)
    for i in range(20): v.ball(r.uniform(-12, 12), r.uniform(-11, -4), 11 + 3 * math.sin(i * 1.1), r.uniform(2, 3.2), ('coal', 3) if i % 3 else ('coal', 2))
    v.rod((4, -6, 13), (13, -8, 27), .9, ('wood', 3), shaded=False); v.slab([(1, 9), (7, 12), (5, 17), (0, 14)], 'y', -6, -5, IRON)
@prop('volcanic_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    """An iron plate with a blimp cut out of it, a fire behind."""
    for x in (-12, 12): v.box(x - 1.4, -9, 0, x + 1.4, -5, 34, IRON); v.box(x - 3, -10, 0, x + 3, -4, 3, BASALT)
    v.box(-14, -8, 13, 14, -5, 32, IROND); v.box(-14, -5.6, 13, 14, -4.4, 14, IRON); v.box(-14, -5.6, 31, 14, -4.4, 32, ('iron', 4)); icon(v, .5, -4, 16, 'big', ('fire', 4), ('fire', 3), ('ember', 2), stripe=('fire', 5)); [v.decal(x, -4, z, ["i"], {'i': ('iron', 5)}) for x in (-12, 12) for z in (15, 30)]; v.box(-1, -9, 24, 1, -8, 26, ('fire', 4), glow=True)
@prop('volcanic_furnace', foot=(4, 1), room=(1, 1, 1, 0), h=96, light='hearth')
def _(v):
    """A brick furnace, a seat built into its warm side."""
    B = ('clay', 2); v.box(-30, -26, 0, 4, -3, 44, B)
    for z in range(0, 44, 5):
        v.box(-30, -4, z, 4, -2.4, z + 1, dk(B)); 
        for x in range(-30 + (z // 5 % 2) * 5, 4, 10): v.box(x, -4, z, x + 1, -2.4, z + 5, dk(B))
    for i in range(16): k = i / 16.; v.box(-30 + 9 * k, -26 + 5 * k, 44 + i, 4 - 9 * k, -3 - 5 * k, 45 + i, B if i % 5 else dk(B))
    v.box(-20, -20, 58, -6, -9, 82, B, seam=('z', 5)); v.box(-22, -22, 80, -4, -7, 84, ('clay', 3)); g = v._sub(-24, -8, 4, -2, 0, 26); sl, (X, Y, Z) = g; m = np.where(Z < 14, np.abs(X + 13) < 9, np.hypot((X + 13) / 9., (Z - 14) / 9.) < 1); v._put(sl, m & (Y < -2), ('basalt', 1)); m = np.where(Z < 13, np.abs(X + 13) < 7, np.hypot((X + 13) / 7., (Z - 13) / 7.) < 1); v._put(sl, m & (Y < -2) & (Z > 5), ('lava', 4), glow=True)
    for x, h in ((-17, 14), (-13, 19), (-9, 15)): v.cone(x, -3, 2.6, 5, h, ('fire', 4), ry=1.6, glow=True); v.cone(x, -2.4, 1.2, 5, h - 4, ('fire', 5), ry=1, glow=True)
    for x in (-22, -5): v.box(x, -3, 4, x + 2, -1.4, 15, IRON)
    v.box(4, -24, 0, 30, -20, 34, BASALT, seam=('z', 7)); v.box(5, -12, 0, 29, -3, 7, BASALT); v.box(4, -13, 7, 30, -2, 9, ('basalt', 5)); v.box(26, -20, 0, 30, -12, 34, BASALT); v.slab([(4, 34), (32, 34), (32, 38), (4, 42)], 'y', -25, -2, ('rust', 2)); v.post(29, -3, 9, 36, IRON, 1.2)
@prop('volcanic_tools', foot=(2, 1), room=(0, 0, 0, 0), h=44)
def _(v):
    for x in (-13, 13): v.post(x, -7, 0, 30, IRON, 1.3)
    v.rod((-14, -7, 28), (14, -7, 28), 1, IRON); v.rod((-14, -7, 13), (14, -7, 13), .9, IRON)
    v.rod((-8, -6, 6), (-8, -6, 27), .9, ('wood', 3), shaded=False); v.box(-11, -7, 24, -5, -4, 29, ('iron', 4)); v.rod((-2, -6, 27), (-3, -6, 8), .8, ('iron', 4), shaded=False); v.rod((0, -6, 27), (1, -6, 8), .8, ('iron', 4), shaded=False); v.rod((7, -6, 5), (7, -6, 28), .9, ('wood', 3), shaded=False); v.slab([(3, 24), (11, 26), (10, 30), (4, 28)], 'y', -7, -5, IRON); v.box(-6, -5, 0, 5, -1, 5, ('wood_dark', 3)); v.box(-5, -4.4, 4, 4, -1.6, 5.4, ('water', 4))
@prop('volcanic_cabin', foot=(4, 1), room=(1, 1, 1, 0), h=88, light='lamp', lit=(4, -1, 33), far=.8)
def _(v):
    """A hut of riveted plates, a stove going inside."""
    v.box(-29, -24, 0, 29, -4, 38, ('rust', 2)); v.box(-29, -5, 0, 29, -3.4, 2, IROND)
    for x in (-29, -10, 9, 27): v.box(x, -5, 0, x + 2, -3, 38, IRON); rivets(v, x, x + 1, -2.6, range(3, 38, 6), 3, ('iron', 5))
    v.box(-7, -5, 0, 7, -2.6, 30, IROND); v.box(-5, -4, 0, 5, -2, 28, ('basalt', 1)); v.box(-25, -5, 15, -13, -2.6, 28, IRON); v.box(-24, -4, 16, -14, -2, 27, ('light_warm', 1), glow=True); v.box(-19.4, -3, 16, -18.4, -1.6, 27, IRON); v.box(-24, -3, 21, -14, -1.6, 22, IRON)
    for y in range(-27, 0): z = 38 + (1 - abs(y + 13.5) / 13.5) * 10; v.box(-33, y, z - 2, 33, y + 1, z + 1, ('rust', 3) if y % 6 else ('rust', 1), seam=('x', 8))
    v.cyl(19, -15, 3, 46, 66, IRON, ry=2.4); v.cyl(19, -15, 4.4, 64, 66, IROND, ry=3.4); v.box(10, -10, 6, 28, -1, 8, ('wood_dark', 4), seam=('y', 4)); v.box(12, -4, 0, 14, -2, 6, IRON); v.box(24, -4, 0, 26, -2, 6, IRON); v.lantern(4, -1, 30, 4, 5)
def cinder(g, m, seed=1, k=0.0): g.turf(m, 'volcanic', k); g.patches(m, 26, seed, .36, .64)
def ashdrift(g, m, spots, seed=1):
    """Ash blown in from the fields, lying in low drifts (only where Emberfall has its ash fields)."""
    if skin('volcanic', 'sand') == 'sand': return
    q = g.none.copy()
    for i, (x, y, a, b) in enumerate(spots): q |= g.ell(x, y, a, b, 5, seed + i, 2.0, 16)
    q &= m; g.add(shift(q, 1, 2) & ~q & m, -.5); g.turf(q, 'sand'); g.add(g.edge(q, 0, 1), .5); g.add(g.edge(q, 0, -1) & (g.n(6, seed, 1) > .35), -1.0)
SLAG = [('.4.|343|.1.', 'ash'), ('5.|.4', 'ash'), ('.3|33', 'basalt'), ('.a.|aba|.1.', 'ash', 'ember'), ('.4..|45.4|.33.', 'basalt'), ('a|1', 'ash', 'lava')]
def glowcrack(g, m, x, y, a, n, seed=1):
    q = g.crack(m, x, y, a, n, seed, 'lava', 3, lit=0, fork=.05); e = grow(q, 1) & m & ~q; g.put(e & (g.n(5, seed + 3, 1) > .3), 'ash', 1); g.put(q & (g.n(6, seed + 2, 1) > .5), 'lava', 4); g.put(q & (g.n(4, seed + 4, 1) > .8), 'lava', 5); return q

@makes('volcanic', 0)
def _(Y):
    """The grate: an iron floor over a crack with lava in it, the blimp chained down at four corners."""
    g = Y.g; F = g.ell(20, 6, 146, 88, 11, 1, 2.3); cinder(g, F, 2); fis = g.line([(-58, -62), (-14, -38), (34, -30), (80, -36), (126, -60)], 27, 8, 3, 18)
    hx_ = g.rect(-74, -6, 112, 66, 20, 9, 4) & (g.n(22, 5) > .30); who = g.hexes(hx_, 11, 'basalt', 3.5, 6, (-.5, 0, 0, .5), ('basalt', 1), 1.4, .55, 1.0, -1.0, (8, 14)); body = who >= 0; j = grow(body, 3) & ~body & hx_; near = np.clip(1 - (g.Y + 6) / 46., 0, 1); g.put(j & (g.n(9, 7) < near * .75), 'lava', 3); g.put(j & (g.n(9, 7) < near * .45), 'lava', 4)
    g.kind('tile', body); w = g.wet(fis, 'lava', .5, 5); hot = grow(w, 14) & ~grow(w, 5); g.put(hot & g.on & (g.n(7, 8, 1) > .45), 'ash', 2); g.put(hot & g.on & (g.n(6, 9, 1) > .72), 'ember', 1); r = np.random.RandomState(5)
    for x, y, a in ((-60, -22, .9), (-30, -12, 1.8), (70, -10, 1.2), (104, -26, .6), (-78, -38, 2.4)): glowcrack(g, F & g.on, x, y, a, r.uniform(26, 44), int(x) + 200)
    g.strew(F & g.on & ~hx_, SLAG, 70, 10, gap=12)
    for x, y in ((-6, 14),):                                                     # an iron step plate before the stair
        m = g.rect(-8, 2, 26, 22, 2); g.add(shift(m, 1, 2) & ~m, -1.0); g.put(m, 'iron', 3); g.put(g.edge(m, 0, 1) | g.edge(m, 1, 0), 'iron', 4); g.put(g.edge(m, 0, -1) | g.edge(m, -1, 0), 'iron', 1); q = m & (((np.floor(g.X).astype(int) + np.floor(g.Y).astype(int) * 2) % 8 == 0)); g.put(q, 'iron', 4); [g.stamp(a, b, '5', 'iron') for a in (-5, 22) for b in (5, 19)]
    d = Y.model(-64, -80, 128, 16, 70); z = 13
    for x in (-18, 18, 52, 84):
        for y in (-52, -5): d.box(x - 2.4, y - 2, 0, x + 2.4, y + 2, z - 1, IRON); d.box(x - 4, y - 3, 0, x + 4, y + 3, 3, BASALT)
    d.box(-22, -56, z - 4, 90, -3, z, IROND); d.box(-19, -53, z - 1, 87, -6, z, HOT, glow=True)
    for x in range(-19, 88, 4): d.box(x, -53, z - 1, x + 2, -6, z + .6, IRON)
    for y in range(-53, -5, 6): d.box(-19, y, z - 1, 87, y + 1.6, z + .6, ('iron', 4))
    d.box(-22, -56, z - 1, 90, -53, z + 1, ('iron', 4)); d.box(-22, -6, z - 1, 90, -3, z + 1, ('iron', 4)); d.box(-22, -56, z - 1, -19, -3, z + 1, ('iron', 4)); d.box(87, -56, z - 1, 90, -3, z + 1, ('iron', 4)); rivets(d, -20, 90, -3, (z - 2,), 8); d.box(32, -56, z, 35, -3, z + 1, ('iron', 4))
    d.steps(0, 17, -4, 2, 5, 4, ('iron', 4)); 
    for x in (-20, -2, 19, 42, 65, 88): d.post(x, -4.6, z, z + 12, IRON, 1.3, BRASSY)
    for a, b in ((-20, -2), (19, 42), (42, 65), (65, 88)): d.chain((a, -4.6, z + 11), (b, -4.6, z + 11), 4, IRON)
    d.post(88, -54, z, z + 12, IRON, 1.3, BRASSY); d.chain((88, -54, z + 11), (88, -5, z + 11), 3, IRON); d.post(-20, -54, z, z + 34, IRON, 1.6); d.rod((-20, -54, z + 33), (-13, -52, z + 33), 1, IRON); d.lantern(-12, -52, z + 21, 6, 8, IROND, ('fire', 4)); d.barrel(76, -46, z, 4.6, 10, ('rust', 3), IRON)
    Y.set_dock(d); Y.moor(38, -58, 'r', -28); Y.lamp('lantern', -12, -90); Y.lamp('lava', 34, -34, .8); Y.rope((44, -30), (114, -31), 6, 'chain'); Y.rope((-44, -30), (-47, -27), 6, 'chain'); Y.rope((57, -49), (128, -78), 5, 'chain'); Y.rope((-57, -49), (-66, -86), 5, 'chain') 
    for x, y in ((114, -28), (-47, -24), (128, -74), (-66, -82)): Y.put('volcanic_block', x, y)
    Y.wall((-2, -1), (3, -1), (4, -1), (5, -1), (-2, -2), (3, -2), (4, -2), (5, -2)); Y.put('volcanic_hood', -80, 26); Y.put('volcanic_orecart', 114, 6); Y.put('volcanic_ingots', 78, 8); Y.put('volcanic_coal', 122, 28); Y.put('volcanic_sign', -40, 46); Y.put('volcanic_lamp', 60, 40); Y.put('volcanic_lamp', -140, 44); Y.smoke('sparks', 34, -20, 1.0)
    Y.who(-97, 28, 'villager_a', ['Left side for feet, right side for hands. Then swap.', 'If the grate glows, you wait. If it does not, you wait faster.'], 'the traveler', sit=True); Y.who(42, 16, 'villager_m37', ['Do not drop anything through the grate. You will not get it back.', 'Four chains. It used to be three.'], 'the porter')
@prop('volcanic_block', room=(0, 0, 0, 0), h=24)
def _(v): v.box(-7, -13, 0, 7, -1, 9, BASALT, seam=('z', 4)); v.box(-8, -14, 7, 8, 0, 10, ('basalt', 4)); v.box(-4, -9, 10, 4, -4, 12, IRON); v.ycyl(-8, -5, 0, 14, 4, ('iron', 4)); v.cutaway(-1.6, -9, 12.4, 1.6, -4, 15.6)

@makes('volcanic', 1)
def _(Y):
    """The great anvil: big enough to land on. Whoever used it left the hammer."""
    g = Y.g; F = g.ell(12, 6, 138, 86, 11, 21, 2.3); cinder(g, F, 22); pl = g.rect(-66, -46, 98, 58, 4); t = 26; ii, jj = np.floor((g.X + 66 + (np.floor((g.Y + 46) / 21.).astype(int) % 2) * 13) / t).astype(int), np.floor((g.Y + 46) / 21.).astype(int); fx, fy = (g.X + 66 + (jj % 2) * 13) - ii * t, g.Y + 46 - jj * 21; tone = np.array([[rnd(i, j, 5) for i in range(30)] for j in range(30)])[(jj + 9) % 30, (ii + 9) % 30]; edge = np.hypot((g.X - 16) / 88., (g.Y - 6) / 58.) + tone * .34; pl &= edge < 1.12
    g.put(pl, 'iron', 2); g.add(pl & (tone > .7), .5); g.add(pl & (tone < .22), -.5); g.put(pl & (tone > .84), 'rust', 1.5); g.add(pl & (fy < 1), 1.0); g.add(pl & (fx < 1), .5); g.put(pl & ((fy >= 20) | (fx >= 25)), 'iron', .5); riv = pl & (((np.abs(fx - 3) < .6) | (np.abs(fx - 22) < .6)) & ((np.abs(fy - 3) < .6) | (np.abs(fy - 17) < .6))); g.put(riv, 'iron', 4); g.put(shift(riv, 0, 1), 'iron', 1); g.rim(pl, 'iron', .5); g.add(shift(pl, 1, 2) & ~pl, -1.0)
    sc = pl & (np.hypot(g.X - 14, (g.Y - 0) * 1.5) + (g.n(12, 23) - .5) * 26 < 58); g.add(sc, -.5); g.put(sc & (g.n(5, 24, 1) > .80), 'ember', 1); g.kind('tile', pl)
    way = g.mouth([(112, 14), (72, 14), (20, 13)], 38, 26, 5, 25) & ~pl; g.turf(way, 'path', -.5); g.rim(way, 'dirt', 2.5, broken=.4); g.kind('path', way); r = np.random.RandomState(3)
    for x, y, a in ((-92, -20, .3), (-70, 62, -.4), (104, 54, 2.8), (60, -66, .2)): glowcrack(g, F & ~pl & ~way, x, y, a, r.uniform(26, 44), int(x) + 230)
    ashdrift(g, F & ~pl & ~way, ((-106, -34, 30, 9), (-34, 82, 38, 9), (66, -70, 34, 9), (118, 70, 26, 8), (-60, -66, 22, 6)), 260)
    g.strew(F & ~pl & ~way, SLAG, 70, 26, gap=12); g.strew(pl, [('a|1', 'iron', 'ember'), ('.b.|bab|.1.', 'ash', 'ember'), ('4.|.3', 'ash')], 26, 27, gap=16)
    d = Y.model(-96, -64, 128, 16, 100); S, SL = ('iron', 3), ('iron', 5); y0, y1 = -30, -8
    d.slab([(-24, 0), (54, 0), (50, 8), (40, 12), (-10, 12), (-20, 8)], 'y', y0 - 2, y1 + 2, S); d.slab([(-4, 12), (34, 12), (28, 20), (36, 26), (-6, 26), (2, 20)], 'y', y0 + 3, y1 - 3, ('iron', 2)); d.slab([(-26, 26), (62, 26), (62, 40), (-26, 40)], 'y', y0, y1, S); d.box(-26, y0, 38, 62, y1, 40, SL); d.box(-26, y1 - 1, 26, 62, y1 + .6, 27, IROND)
    sl, (X, Yy, Z) = d._sub(-66, y0 - 1, 20, -25, y1 + 1, 42); u = np.clip((-25 - X) / 40., 0, 1); ry = 11 * (1 - u ** 1.8) + .6; rz = 7 * (1 - u ** 1.9) + .8; cz = 39.6 - rz + 1.5 * u; d._put(sl, ((Yy - (y0 + y1) / 2.) / ry) ** 2 + ((Z - cz) / rz) ** 2 <= 1, S, nrm=(-.5 * u, (Yy - (y0 + y1) / 2.) / ry, (Z - cz) / rz))                             # the horn
    d.box(46, -22, 39, 52, -16, 41, ('basalt', 1)); d.box(-14, y1, 30, -2, y1 + 1, 36, ('iron', 4)); rivets(d, -20, 60, y1 + .6, (28,), 9)
    for i, (z, c) in enumerate(((0, IRON), (8, ('copper', 3)), (16, IRON), (24, ('copper', 3)), (32, IRON))):                         # ingots for a stair
        d.slab([(-2, z), (19, z), (17.6, z + 8), (-.6, z + 8)], 'y', -12 + 0, 4 - i * 3.4, c); d.box(-.6, -12, z + 7, 17.6, 4 - i * 3.4, z + 8, lt(c))
    d.rail((22, y1 - 1, 40), (60, y1 - 1, 40), 8, ('copper', 3), 9); d.rail((-24, y1 - 1, 40), (-4, y1 - 1, 40), 8, ('copper', 3), 9)
    d.rod((78, -14, 0), (92, -20, 78), 3, ('wood', 3)); d.box(76, -30, 60, 108, -10, 78, IRON); d.box(74, -31, 62, 78, -9, 76, ('iron', 4)); d.box(106, -31, 62, 110, -9, 76, ('iron', 4)); d.cyl(92, -20, 3, 77, 82, ('wood', 3)); rivets(d, 80, 106, -9.6, (64, 74), 8)
    d.post(60, y0 + 2, 40, 66, IRON, 1.4); d.rod((60, y0 + 2, 65), (55, y0 + 3, 65), 1, IRON); d.lantern(54, y0 + 4, 53, 5, 7, IROND, ('fire', 4))
    Y.set_dock(d); Y.moor(20, -72, 'l', -30); Y.lamp('lantern', 54, -82); Y.nose((-60, -44), 4, 'chain'); Y.rope((-57, -49), (91, -94), 2, 'chain'); Y.wall((-2, -1), (-2, -2), (3, -1), (3, -2), (4, -1), (4, -2), (-3, -1), (-3, -2), (-4, -2))
    Y.put('volcanic_furnace', -88, 40); Y.put('volcanic_tools', -34, 26); Y.put('volcanic_ingots', 62, 24); Y.put('volcanic_coal', -44, 62); Y.put('volcanic_orecart', 88, 56); Y.put('volcanic_sign', 142, 42); Y.put('volcanic_lamp', 50, 62); Y.put('volcanic_lamp', 118, -20); Y.smoke('smoke', -101, -34, 1.2); Y.smoke('sparks', -101, 22, .6)
    Y.who(-71, 42, 'villager_m46', ['Nobody has ever met whoever swung that hammer. I like it that way.', 'My coffee stays hot if I leave it on the bricks.'], 'the smith', sit=True); Y.who(42, 18, 'villager_m04', ['Climb the ingots. They are cold. Mostly.', 'It rings when the blimp touches down. Cover your ears.'], 'the porter')

@makes('volcanic', 2)
def _(Y):
    """The slag lift: a tower of girders with a cage in it, rails running in, the slag still glowing where they tip it."""
    g = Y.g; F = g.poly([(-126, 30), (-96, -40), (-20, -74), (80, -72), (136, -20), (126, 54), (50, 86), (-60, 84)], 11, 41); cinder(g, F, 42); r = np.random.RandomState(8)
    pool = g.poly([(66, 18), (100, -4), (132, 8), (138, 40), (104, 58), (72, 48)], 6, 43, 14); g.put(grow(pool, 4), 'ash', 1); g.put(pool, 'lava', 2); crust = pool & (g.n(9, 44) > .44); g.put(crust, 'basalt', 2); g.add(crust & (g.n(6, 45, 1) > .6), .5); hot = pool & ~grow(crust, 1); g.put(hot, 'lava', 4); g.put(shrink(hot, 1), 'lava', 5); g.put(g.edge(crust, 0, 1), 'basalt', 4)                       # slag, skinning over
    pts = [(-150, 64), (-96, 60), (-50, 44), (-8, 20)]; D, T, Q = g.along(pts); L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); on_ = (T > 1) & (T < L - 1); bal = (D < 12 + (g.n(6, 46, 1) - .5) * 4) & on_; g.put(bal, 'ash', 3.5); g.add(bal & (g.n(4, 47, 1) > .55), .5); g.add(bal & (g.n(4, 48, 1) > .62), -1.0); k = np.floor(T / 7.).astype(int); f = T - k * 7; tie = (D < 10) & (f < 3) & on_; g.put(tie, 'wood_dark', 2); g.put(tie & (f < 1), 'wood_dark', 3); g.put(tie & (f > 2), 'wood_dark', 0.5); rail = (np.abs(D - 6) < 1.1) & on_; g.put(rail, 'iron', 4); g.put(shift(rail, 0, 1) & ~rail & bal, 'iron', 1)             # the rails
    way = g.mouth([(-140, 70), (-100, 62)], 40, 26, 4, 49) & ~bal; g.turf(way, 'path', -.5); g.kind('path', bal | way); ap = g.ell(12, 14, 44, 20, 5, 50) & ~bal; g.stones(ap, g.grid(ap, 13, 10, 51), 'basalt', 3.5, 52, (-.5, 0, .5), ('ash', 1.5)); g.strew(F & ~pool & ~bal & ~ap, SLAG, 80, 53, gap=11)
    for x, y, a in ((-80, -30, .4), (30, -64, .1), (110, -40, 1.4), (20, 74, 3.0)): glowcrack(g, F & ~pool & ~bal, x, y, a, r.uniform(26, 44), int(x) + 260)
    ashdrift(g, F & ~pool & ~bal & ~way & ~ap, ((-14, 78, 40, 9), (104, -48, 32, 9), (-104, -6, 24, 7), (76, 74, 24, 7), (-40, -58, 26, 7)), 280)
    d = Y.model(-64, -64, 144, 16, 156); z, H_ = 48, 116; G_ = IRON
    for x0, y0 in ((-14, -4), (46, -4), (-14, -30), (46, -30)): sx = 1 if x0 < 0 else -1; d.rod((x0, y0, 0), (x0 + sx * 13, y0 + (3 if y0 < -10 else -3), H_), 2.0, G_ if y0 > -10 else IROND); d.box(x0 - 4, y0 - 3, 0, x0 + 4, y0 + 3, 4, BASALT)
    lv = [4, 30, 54, 76, 96, H_]; ex = lambda q: (-14 + 13 * q / H_, 46 - 13 * q / H_)
    for a, b in zip(lv, lv[1:]):
        (a0, a1), (b0, b1) = ex(a), ex(b); d.rod((a0, -5, b), (a1, -5, b), 1.3, ('iron', 4))
        if a != 4: d.rod((a0, -5, a), (b1, -6, b), .9, G_, shaded=False); d.rod((a1, -5, a), (b0, -6, b), .9, G_, shaded=False)
    d.ycyl(-20, -14, 16, H_ + 10, 12, IROND); d.wheel(16, -14, H_ + 10, 12, ('iron', 4), G_, BRASSY, 3, 8); d.box(4, -22, H_, 28, -8, H_ + 3, G_); d.rod((8, -12, H_), (16, -12, H_ + 11), 1.4, G_); d.rod((24, -12, H_), (16, -12, H_ + 11), 1.4, G_)
    d.rod((5, -12, H_ + 10), (5, -12, 26), .72, ('iron', 4), shaded=False); d.rod((27, -12, H_ + 10), (27, -12, 70), .72, ('iron', 4), shaded=False); d.box(21, -16, 58, 33, -8, 72, BASALT); d.box(21, -9, 64, 33, -7.4, 66, G_)
    d.box(-6, -12, 0, 17, -1, 2, ('iron', 4)); d.box(-6, -12, 24, 17, -1, 26, ('copper', 3)); [d.rod((x, -1.6, 2), (x, -1.6, 24), .8, G_, shaded=False) for x in (-6, 16)]; [d.rod((x, -12, 2), (x, -12, 24), .8, IROND, shaded=False) for x in (-6, 0, 6, 11, 16)]; d.box(-6, -12, 9, 17, -11, 10, G_)              # the cage
    d.deck(30, -30, 84, -6, z, ('iron', 4), 3, 4, 'x', G_); d.box(30, -6.6, z - 3, 84, -5, z, ('rust', 3)); d.post(80, -8, 0, z - 3, G_, 1.8); d.post(80, -28, 0, z - 3, IROND, 1.8); d.rod((80, -8, z - 18), (62, -8, z - 4), 1, G_, shaded=False); d.rail((34, -7, z), (83, -7, z), 9, ('rust', 3), 8); d.rail((83, -29, z), (83, -7, z), 9, ('rust', 3), 9); rivets(d, 32, 84, -4.6, (z - 2,), 7)
    d.slab([(46, 30), (92, 14), (92, 10), (46, 26)], 'y', -4, 6, ('rust', 2)); d.slab([(48, 31), (92, 15.4), (92, 14), (48, 29)], 'y', -2, 4, ('lava', 4), glow=True); d.post(88, 0, 0, 12, G_, 1.4); d.post(82, -8, z, z + 28, G_, 1.3); d.lantern(82, -6, z + 16, 5, 7, IROND, ('fire', 4))
    Y.set_dock(d); Y.moor(104, -78, 'r', 0); Y.lamp('lantern', 82, -73); Y.lamp('lava', 104, 28, 1.0); Y.nose((172, -40), 5, 'chain'); Y.put('volcanic_block', 172, -36); Y.wall((3, -1), (3, -2), (4, -1), (4, -2), (5, 0), (5, 1), (6, 0), (6, 1), (7, 0), (7, 1), (5, 2), (6, 2), (7, 2))
    Y.put('volcanic_cabin', -80, -8); Y.put('volcanic_orecart', -40, 42); Y.put('volcanic_coal', 52, 60); Y.put('volcanic_ingots', 48, 22); Y.put('volcanic_sign', -86, 30); Y.put('volcanic_lamp', -38, 6); Y.put('volcanic_lamp', 60, 78); Y.put('volcanic_tools', -124, 12); Y.smoke('smoke', -61, -72, .9); Y.smoke('sparks', 104, 30, 1.0)
    Y.who(-61, -6, 'villager_m15', ['Stand where it is black. Never where it is red.', 'I got soot in my sandwich again. It is mostly sandwich.'], 'the miner', sit=True); Y.who(34, 26, 'villager_m01', ['Into the cage. It rattles, that is how you know it works.', 'Going up: you. Going down: a very large rock. That is the whole trick.'], 'the porter')


# ==================================================================== the Glimmer Highlands
CRY = [('crystal_violet', 3), ('crystal_blue', 3), ('crystal_pink', 3)]; SILV, LILAC = ('silver', 3), ('crystal_violet', 3)
def shard(v, x, y, z, r, h, col, lean=(0, 0), glow=False, sides=6, tip=.24):
    """A crystal: a six-sided column with a slanted point, one side in the light, one in shade."""
    n = max(4, int(h)); 
    for i in range(n):
        t = i / float(n); k = 1.0 if t < 1 - tip else max(.08, (1 - t) / tip); cx, cy = x + lean[0] * t, y + lean[1] * t; rr = r * (1 - .18 * t) * k; off = (1 - k) * r * .25
        pts = [(cx + off + rr * math.cos(a * TAU / sides + .3), cy + rr * .74 * math.sin(a * TAU / sides + .3)) for a in range(sides)]; v.slab(pts, 'z', z + h * t, z + h * (t + 1. / n) + .5, col, glow)
    f = y + r * .62; m = lambda t: (x + lean[0] * t, f + lean[1] * t, z + h * t); a, b = m(.04), m(1 - tip)
    v.thread([(a[0] - r * .34, a[1], a[2]), (b[0] - r * .28, b[1], b[2])], lt(col)); 
    if r > 2.4: v.thread([(a[0] - r * .34 - 1, a[1], a[2]), (b[0] - r * .28 - 1, b[1], b[2] - 1)], lt(col)); v.thread([(a[0] + r * .46, a[1] - .4, a[2]), (b[0] + r * .40, b[1] - .4, b[2])], dk(col)); 
def cluster(v, x, y, r, h, seed=1, cols=CRY, n=6):
    q = np.random.RandomState(seed)
    for i in range(n): a = (i + .5) / n * math.pi * 1.0; e = .25 + .75 * abs(math.cos(a)); L = h * (1.1 - .6 * e) * q.uniform(.8, 1.1); shard(v, x + math.cos(a) * r * .55, y - 3 + math.sin(a) * r * .3, 0, max(1.6, r * .26 * q.uniform(.8, 1.2)), L, cols[(i + seed) % len(cols)], (math.cos(a) * r * .5, 0))
@prop('crystal_lamp', room=(1, 1, 0, 0), h=52, light='crystal', far=1.4)
def _(v):
    """A lump of light held in a silver claw."""
    v.cyl(0, -7, 5, 0, 2, SILV, ry=3.8); v.cyl(0, -7, 1.4, 2, 28, SILV); v.ball(0, -7, 14, 2.2, ('silver', 4)); 
    for a in (.1, .5, .9): v.line3([(0, -7, 27), (math.cos(a * math.pi) * 5, -7 + math.sin(a * math.pi) * 3, 31), (math.cos(a * math.pi) * 4.6, -7 + math.sin(a * math.pi) * 2.8, 36)], .9, SILV, shaded=False)
    shard(v, 0, -7, 29, 4, 17, ('crystal_blue', 4), glow=True)
@prop('crystal_geode', foot=(4, 1), room=(1, 1, 1, 0), h=80, light='magic', lit=(0, -8, 26))
def _(v):
    """Half of a geode, taller than a door. Sit down inside and it hums."""
    R0 = ('slate', 3); g = v._sub(-36, -28, 0, 36, 0, 66); sl, (X, Y, Z) = g; d = (X / 34.) ** 2 + ((Y + 10) / 17.) ** 2 + ((Z - 24) / 36.) ** 2; nr = (X / 34., (Y + 10) / 17., (Z - 24) / 36.); v._put(sl, (d <= 1) & (Y < -5), R0, nrm=nr); v._put(sl, (d <= 1) & (Y < -5) & (Y >= -7), ('petal_white', 2)); q = (X / 29.) ** 2 + ((Z - 24) / 31.) ** 2
    m = v.m[sl]; m[(q <= 1) & (Y > -16)] = -1; v._put(sl, (q <= 1.02) & (Y >= -18) & (Y < -16), ('crystal_violet', 2)); v._put(sl, (q <= 1.04) & (q > .80) & (Y >= -18) & (Y < -5), ('crystal_violet', 3)); r = np.random.RandomState(5)
    for i in range(34):
        a = r.uniform(-.08, 1.08) * math.pi; e = r.uniform(.72, .96); x, z = math.cos(a) * 29 * e, 24 + math.sin(a) * 31 * e; c = CRY[r.randint(3)]; L = r.uniform(5, 10); v.rod((x, -13 + r.uniform(-2, 5), z), (x - math.cos(a) * L, -9 + r.uniform(-1, 3), z - math.sin(a) * L), r.uniform(1.4, 2.4), c if r.rand() < .6 else lt(c), r2=.7, shaded=False)
    v.box(-19, -13, 0, 19, -2, 7, ('crystal_violet', 2)); v.box(-20, -14, 7, 20, -1, 9, ('petal_white', 3), seam=('x', 10)); v.ell(-28, -5, 0, 10, 5, 7, R0, z0=0); v.ell(28, -5, 0, 9, 5, 6, R0, z0=0); v.noisy(R0, 5, .5, 7); v.ball(0, -14, 40, 2, ('crystal_pink', 4), glow=True)
@prop('crystal_lenses', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    """Lenses in a padded box, a brass ring round each."""
    v.box(-15, -13, 0, 15, -2, 8, ('cloth_purple', 2)); v.box(-15, -3, 0, 15, -1.6, 2, SILV); v.box(-15, -3, 6, 15, -1.6, 8, SILV); 
    for x in (-15, 13): v.box(x, -3, 0, x + 2, -1.4, 8, SILV)
    v.box(-13, -12, 7, 13, -4, 9, ('petal_violet', 4))
    for x, r, c in ((-8, 5.4, ('crystal_blue', 4)), (3, 4.4, ('crystal_pink', 4)), (10.5, 3.2, ('crystal_blue', 4))): v.ycyl(-9, -7, x, 9 + r, r, ('brass', 4)); v.ycyl(-8, -6.4, x, 9 + r, r - 1.3, c); v.decal(x - r * .3, -6, 9 + r + r * .2, ["w", "w"], {'w': ('petal_white', 4)})
@prop('crystal_shards', foot=(2, 1), room=(0, 0, 1, 0), h=36, light='crystal')
def _(v):
    v.crate(-15, -12, 0, 18, 10, 9, ('wood_light', 3), SILV); 
    for i, (x, y, r, h) in enumerate(((-11, -8, 2.4, 13), (-6, -9, 3, 17), (-1, -7, 2.4, 12))): shard(v, x, y, 7, r, h, CRY[i], ((x + 6) * .3, 0), glow=(i == 1))
    v.drum(10, -7, 4.4, 0, 9, SILV); v.drum(10, -7, 4.8, 8, 10, ('silver', 4)); v.ball(10, -7, 11, 3.2, ('crystal_pink', 3))
@prop('crystal_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    """A pane of crystal, a blimp cut into it."""
    for x in (-12, 12): v.box(x - 1, -8, 0, x + 1, -5, 36, SILV); v.ball(x, -6.5, 37, 1.8, ('crystal_pink', 4))
    v.box(-11, -8, 13, 11, -5, 33, ('crystal_blue', 3)); v.thread([(-9, -4, 17), (-3, -4, 31)], ('crystal_blue', 4)); v.thread([(-8, -4, 16), (-1, -4, 32)], ('crystal_blue', 4)); v.box(-12, -8, 12, 12, -4.4, 14, SILV); v.box(-12, -8, 32, 12, -4.4, 34, SILV); icon(v, .5, -4, 16, 'big', ('crystal_violet', 2), ('crystal_pink', 3), ('crystal_violet', 1), stripe=('petal_white', 4)); cluster(v, -10, -2, 5, 8, 3, n=3)
@prop('crystal_prism', room=(0, 0, 0, 0), h=36, light='crystal')
def _(v): v.box(-6, -12, 0, 6, -2, 12, ('marble', 3), seam=('z', 6)); v.box(-7, -13, 11, 7, -1, 13, ('marble', 4)); v.slab([(-6, 13), (6, 13), (0, 25)], 'y', -11, -4, ('crystal_blue', 4), glow=True); v.decal(-1, -3, 15, ["...w...", "..w....", "..w....", ".w....."], {'w': ('petal_white', 4)})
@prop('crystal_cluster', foot=(2, 1), room=(1, 1, 0, 0), h=44, light='crystal')
def _(v): cluster(v, 0, -6, 15, 32, 4, n=8); v.box(-1, -6, 8, 1, -5, 9, ('crystal_pink', 4), glow=True)
@prop('crystal_jar', foot=(3, 1), room=(1, 1, 1, 0), h=84, light='magic')
def _(v):
    """A glass bell over a bench. You can hear your own heart in there."""
    v.cyl(0, -11, 26, 0, 4, SILV, ry=13); v.cyl(0, -11, 24, 3, 5, ('petal_violet', 4), ry=11.6); v.box(-15, -13, 5, 15, -5, 12, ('cloth_purple', 3), seam=('x', 10)); v.box(-15, -16, 5, 15, -13, 24, ('cloth_purple', 2), seam=('x', 10)); v.box(-16, -17, 23, 16, -12, 25, SILV)
    for a in np.linspace(0, math.pi, 7): v.line3([(math.cos(a) * 24, -11 + math.sin(a) * 11.4 * (1 if a not in (0, math.pi) else 1), 4), (math.cos(a) * 24.4, -11 + math.sin(a) * 11.6, 34), (math.cos(a) * 19, -11 + math.sin(a) * 9, 50), (math.cos(a) * 9, -11 + math.sin(a) * 4, 59), (0, -11, 62)], .8, SILV if a in (0, math.pi) else ('silver', 2), shaded=False) if abs(a - math.pi / 2) > .3 else None
    v.cyl(0, -11, 24.6, 32, 34, SILV, ry=11.8); v.cutaway(-21, -16, 31, 21, 6, 35); v.ball(0, -11, 64, 3, ('crystal_pink', 4), glow=True); v.cyl(0, -11, 4, 60, 62, SILV, ry=3)
    for p in ([(-20, 0, 12), (-21, 0, 26), (-19, 0, 38)], [(-17, 0, 40), (-13, 0, 48)], [(-17, 0, 14), (-18, 0, 24)], [(18, 0, 34), (15, 0, 42)]): v.thread(p, ('crystal_blue', 4))
@prop('crystal_canopy', foot=(4, 1), room=(1, 1, 1, 0), h=76, light='crystal')
def _(v):
    """Panes of crystal like petals on brass stems."""
    for x in (-26, 0, 26): v.line3([(x, -18, 0), (x, -18, 26), (x * 1.02, -14, 44)], 1.3, ('brass', 3))
    for i, (x, w) in enumerate(((-26, 15), (0, 15), (26, 15))):
        c = CRY[i]
        for y in range(-26, 2):
            t = (y + 26) / 28.; hw = w * math.sin(min(1, .25 + t * .95) * math.pi * .62) ** .8 if t < .9 else w * (1 - t) * 9; z = 46 + 5 * t - 4 * t * t; v.box(x - hw, y, z - 1, x + hw, y + 1, z + 1, c); v.box(x - .6, y, z, x + .6, y + 1, z + 1.4, ('brass', 4)); v.box(x - hw * .5, y, z, x - hw * .5 + 1, y + 1, z + 1.2, lt(c))
    v.box(-22, -12, 0, -19, -3, 6, ('marble', 3)); v.box(19, -12, 0, 22, -3, 6, ('marble', 3)); v.box(-24, -13, 6, 24, -2, 8, ('marble', 4), seam=('x', 16)); v.rod((13, -14, 44), (13, -12, 36), .72, ('brass', 3), shaded=False); shard(v, 13, -11, 27, 2.6, 9, ('crystal_blue', 4), glow=True)
SPARK = [('.4.|434|.4.', 'crystal_blue'), ('4|2', 'crystal_pink'), ('.4|43|3.', 'crystal_violet'), ('4', 'petal_white'), ('.4.|342|.2.', 'crystal_pink'), ('5.|.4', 'ground_crystal')]
def heath(g, m, seed=1, k=0.0): g.turf(m, 'crystal', k); g.patches(m, 28, seed, .36, .66)

@makes('crystal', 0)
def _(Y):
    """The hexagons: slabs of lit crystal rising to the blimp, more of them set in the ground, the light running along the joints."""
    g = Y.g; F = g.ell(16, 4, 142, 88, 11, 1, 2.3); heath(g, F, 2, -.5); cx, cy = 16, 6; rr = np.hypot(g.X - cx, (g.Y - cy) * 1.25) + (g.n(22, 3) - .5) * 26; out = g.line([(62, 40), (100, 50), (138, 70)], 27, 3, 9); hxm = ((rr < 84) & F) | out; who = g.hexes(hxm, 15, 'marble', 2.5, 4, (-.5, 0, .5), ('ground_crystal', 1), 2.4, .55, 1.0, -1.0, (8, 14)); body = who >= 0; j = grow(body, 3) & ~body & ((rr < 92) | grow(out, 4)); g.put(j, 'crystal_violet', 1)                    # (a few loose slabs lead out to the road)
    a = np.arctan2(g.Y - cy, g.X - cx); lit = j & (rr < 40 + 40 * np.abs(np.sin(a * 3))); g.put(lit, 'crystal_blue', 3); g.put(lit & (rr < 34), 'crystal_blue', 4); u = np.unique(who[body])
    for n_, i in enumerate(u):                                                   # some slabs are crystal through and through
        m = who == i; q = rnd(n_, 12)
        if q < .34:
            c = ['crystal_violet', 'crystal_blue', 'crystal_pink'][n_ % 3]; e = g.edge(m, 0, 1) | g.edge(m, 1, 0); f = g.edge(m, 0, -1) | g.edge(m, -1, 0); ys, xs = np.nonzero(m); x0, y0 = xs.mean(), ys.mean(); X, Yy = np.meshgrid(np.arange(g.w) - x0, np.arange(g.h) - y0); g.put(m, c, 2); g.put(m & (Yy < -np.abs(X) * .6), c, 3); g.put(m & (X < -np.abs(Yy) * 1.6), c, 3); g.put(m & (Yy > np.abs(X) * .6), c, 1 if c == 'crystal_blue' else 1.5); g.put(e, c, 4); g.put(f & ~e, c, 1)
    floor = g.none.copy()                                                       # the loose slabs are only paint: the ground under them stays open land, and the road's way with it
    for i in u:
        m = who == i
        if (m & (rr < 84) & F).sum() >= .55 * m.sum(): floor |= m
    g.kind('tile', floor); g.strew(F & ~j & ~body, SPARK, 60, 5, gap=12); r = np.random.RandomState(4)
    for x, y, ang in ((-96, -20, .4), (110, 48, 3.4), (-84, 56, -.5), (90, -58, 2.0)): g.crack(F & ~body & ~j, x, y, ang, 34, int(x) + 300, 'crystal_blue', 3, lit=0)
    d = Y.model(-64, -80, 128, 16, 120)
    def slab_(x, y, r, z0, z1, c, verts=False):
        pts = [(x + r * math.cos(k * TAU / 6), y + r * .58 * math.sin(k * TAU / 6)) for k in range(6)]; d.slab(pts, 'z', z0, z1 - 2, dk(c)); d.slab(pts, 'z', z1 - 2, z1, c); p2 = [(x + (r - 2.4) * math.cos(k * TAU / 6), y + (r - 2.4) * .58 * math.sin(k * TAU / 6)) for k in range(6)]; d.slab(p2, 'z', z1 - 1, z1, lt(c)); 
        for k in range(6): (ax, ay), (bx, by) = p2[k], p2[(k + 1) % 6]; d.thread([(ax, ay, z1), (bx, by, z1)], ('petal_white', 4)) if k in (3, 4) else None
        if verts: d.thread([(pts[2][0], pts[2][1], z0 + 1), (pts[2][0], pts[2][1], z1 - 2)], lt(c)); d.thread([(pts[1][0], pts[1][1], z0 + 1), (pts[1][0], pts[1][1], z1 - 2)], lt(c))
    slab_(44, -28, 34, 0, 30, LILAC); slab_(24, -13, 20, 0, 18, ('crystal_blue', 3)); slab_(8, -5, 14, 0, 9, ('crystal_pink', 3), True); d.thread([(61, -10.4, 2), (61, -10.4, 27)], lt(LILAC))
    for x, y, r, h, c, ln, gl in ((-12, -30, 6, 62, 0, (-6, 0), False), (-20, -24, 4, 34, 2, (-8, 0), False), (84, -34, 7, 78, 1, (7, 0), False), (92, -26, 4.4, 44, 0, (9, 0), False), (76, -24, 3.4, 26, 2, (2, 0), True), (-4, -22, 3, 22, 1, (0, 0), True)): shard(d, x, y, 0, r, h, lt(CRY[c]) if gl else CRY[c], ln, gl)
    d.post(66, -20, 30, 54, SILV, 1.2); shard(d, 66, -20, 53, 3, 10, ('crystal_blue', 4), glow=True)
    Y.set_dock(d); Y.moor(38, -72, 'r', -40); Y.nose((90, -106), 3, 'wire'); Y.rope((-57, -49), (-18, -84), 3, 'wire'); Y.lamp('crystal', 66, -76); Y.lamp('crystal', 77, -40, .8); Y.lamp('crystal', -4, -34, .7); Y.wall((-2, -1), (-2, -2), (4, -2), (5, -1), (5, -2))
    Y.put('crystal_geode', -102, 14); Y.put('crystal_lenses', 122, -10); Y.put('crystal_shards', 150, 4); Y.put('crystal_prism', -44, 8); Y.put('crystal_sign', -56, 66); Y.put('crystal_lamp', 70, 62); Y.put('crystal_lamp', -128, 40); Y.put('crystal_cluster', -18, 88); Y.smoke('motes', 40, -40, .7)
    Y.who(-102, 15, 'villager_m03', ['Hum a note and it hums back. A little bit higher.', 'The light in the floor gets brighter when the blimp is close.'], 'the traveler', sit=True); Y.who(44, 20, 'villager_m21', ['Pink, blue, purple. Watch the edges, they are sharp.', 'Lenses for the watchmaker. I carry those myself.'], 'the porter')

@makes('crystal', 1)
def _(Y):
    """The forks: two crystals split like tuning forks, the blimp humming between them, rings raked in the dust as the sound goes out."""
    g = Y.g; F = g.ell(14, 6, 140, 88, 11, 21, 2.3); heath(g, F, 22, -.5); D = g.ell(16, 6, 122, 74, 8, 23, 2.3); g.put(D, 'salt', 2); g.patches(D, 30, 24, .4, .62); cs = [(16, -6, 1.0), (-62, 40, .9), (92, 44, .9)]; v = np.full(g.X.shape, 1e9)
    for x, y, k in cs: q = np.hypot(g.X - x, (g.Y - y) * 1.3) / k; v = np.minimum(v, q + (0 if (x, y) == (16, -6) else 16))
    w = (v + (g.n(40, 25) - .5) * 5) % 7.0; g.put(D & (w < 1.4), 'salt', 1); g.put(D & (w >= 1.4) & (w < 3), 'salt', 3); g.rim(D, 'crystal_violet', 1); g.add(shift(~D & F, 0, 1) & D, -1.0)
    for x, y in ((-62, 40), (92, 44)): g.stones(g.ell(x, y, 16, 12), [(x - 5, y, 7, 5, .2, 2.2), (x + 6, y + 3, 5, 4, -.3, 2.2), (x + 2, y - 5, 4, 3, 0, 2.2)], 'slate', 3.5, 27, (0, .5), share=.3)
    way = g.mouth([(112, 60), (76, 30), (30, 14), (8, 13)], 30, 24, 4, 26); st = g.stones(way & D, g.scattered(way & D, (15, 20), (11, 14), 14, 28, 1.05), 'marble', 3, 29, (-.5, 0, .5)); g.kind('tile', D); g.strew(F & ~D, SPARK, 60, 30, gap=12)
    d = Y.model(-80, -80, 128, 16, 150)
    for (x, c, ln) in ((-44, ('crystal_blue', 3), -3), (80, ('crystal_violet', 3), 3)):                 # the forks
        shard(d, x, -18, 0, 9, 40, c, (ln * .3, 0), tip=.05); 
        for s_ in (-1, 1): 
            for i in range(7): t = i / 6.; d.ell(x + s_ * (3 + 8 * t), -18, 36 + 8 * t * t, 4.6, 4, 4, c)
            shard(d, x + s_ * 11, -18, 40, 4.6, 74 - 6 * (s_ == 1), c, (s_ * 2, 0), tip=.10)
        d.cyl(x + ln * .2, -18, 10, 0, 5, SILV, ry=6.6); d.cyl(x + ln * .2, -18, 9.4, 20, 23, SILV, ry=6.4); d.ell(x, -14, 0, 14, 7, 4, ('slate', 3), z0=0)
    z = 16
    for i, (r, zz) in enumerate(((36, 6), (29, 11), (22, z))): d.cyl(18, -17, r, zz - 6 if i else 0, zz, ('marble', 3), ry=r * .48); d.cyl(18, -17, r + .4, zz - 1.4, zz, ('silver', 4), ry=r * .48 + .3)
    d.cyl(18, -17, 15, z, z + .6, ('crystal_violet', 3), ry=7); d.cyl(18, -17, 8, z, z + 1, ('crystal_pink', 4), ry=3.8)
    for x, r in ((-9, 5), (44, 5.6), (52, 4)): d.ell(x, -6, 9, r, r * .7, r * .9, ('brass', 4), z0=6, z1=9); d.cyl(x, -6, r, 8, 9.4, ('brass', 5), ry=r * .7); d.cyl(x, -6, r - 1.2, 9, 9.8, ('brass', 1), ry=r * .7 - 1)              # singing bowls
    Y.set_dock(d); Y.moor(18, -44, 'l', -8); Y.rope((57, -49), (-31, -96), 2, 'wire'); Y.rope((-57, -49), (69, -96), 2, 'wire'); Y.lamp('crystal', -44, -78, .8); Y.lamp('crystal', 80, -78, .8); Y.wall((-4, -1), (-3, -1), (-2, -1), (-4, -2), (-3, -2), (3, -1), (3, -2), (4, -1), (4, -2), (5, -1), (5, -2))
    Y.put('crystal_jar', -98, 12); Y.put('crystal_lenses', 114, 8); Y.put('crystal_shards', 62, 12); Y.put('crystal_sign', 60, 74); Y.put('crystal_lamp', -34, 58); Y.put('crystal_lamp', 128, 48); Y.put('crystal_cluster', -120, -26); Y.put('crystal_cluster', 118, -34); Y.put('crystal_prism', -44, 24)
    Y.who(-98, 14, 'villager_m17', ['It is so quiet in here that I can hear my soup from breakfast.', 'They rake the rings every morning. Walk on the stones, please.'], 'the traveler', sit=True); Y.who(48, 20, 'villager_m30', ['Wait for the note to stop, then step on.', 'If you feel it in your teeth, it is working.'], 'the porter')

@makes('crystal', 2)
def _(Y):
    """The dial: a needle of crystal whose shadow tells the hour, brass in the ground for the numbers, a stair winding up it."""
    g = Y.g; cx, cy = 14, 2; F = g.ell(cx, cy + 4, 138, 90, 11, 41, 2.2); heath(g, F, 42, -.5); r = np.hypot(g.X - cx, (g.Y - cy) * 1.36); a = np.arctan2((g.Y - cy) * 1.36, g.X - cx); disc = (r < 104) & F; g.put(disc, 'marble', 2.5); sec = np.floor(a / TAU * 24).astype(int) % 24; ring = np.floor(r / 13.).astype(int); fr = r - ring * 13; nseg = np.maximum(6, ring * 7); sg = a / TAU * nseg + ring * .37; si = np.floor(sg).astype(int); fs = (sg - si) * TAU / nseg * r
    tone = np.array([[rnd(i, j, 6) for i in range(140)] for j in range(12)])[np.clip(ring, 0, 11), (si + 70) % 140]; g.add(disc & (tone > .7), -.5); g.add(disc & (tone < .24), .5); jt = disc & ((fr < 1) | (fs < 1)); g.put(jt, 'ground_crystal', 1.5); g.add(disc & ~jt & ((fr < 2) | (fs < 2)), .5)
    band = (r >= 80) & (r < 97) & F; g.put(band, 'ground_crystal', 2); g.put(band & ((r < 81.4) | (r >= 95.4)), 'brass', 4); tk = np.abs(((a / TAU * 12 + .5) % 1) - .5) * TAU / 12 * r; g.put(band & (tk < 2.6) & (r > 83) & (r < 94), 'brass', 4); g.put(band & (tk < 1) & (r > 84) & (r < 93), 'brass', 5); t2 = np.abs(((a / TAU * 48 + .5) % 1) - .5) * TAU / 48 * r; g.put(band & (t2 < .8) & (r > 90) & (r < 94) & (tk >= 2.6), 'brass', 3)
    for i in range(8): tt = i / 8. * TAU + TAU / 16; g.stamp(cx + math.cos(tt) * 88.5, cy + math.sin(tt) * 88.5 / 1.36 + 2, '..4..|.343.|43a34|.343.|..4..', 'crystal_blue', 'petal_white')
    for tt, L in ((.18, 70), (.42, 62), (.66, 70), (.90, 62)):                  # rays inlaid between the hours
        m = g.along([(cx, cy), (cx + math.cos(tt * math.pi) * 90, cy + math.sin(tt * math.pi) * 90 / 1.36)]); q = disc & (m[0] < 3.4 * (1 - m[1] / 90.)) & (r > 26) & (r < 78); g.put(q, 'crystal_violet', 2); g.put(q & (m[2] > 0), 'crystal_violet', 3)
    m = g.along([(cx, cy - 6), (cx + 74, cy + 30)]); shd = disc & (m[0] < 7 * (1 - m[1] / 90.)) & (r < 78); g.add(shd, -1.5); g.rim(disc | band, 'ground_crystal', .5); br = (g.n(20, 43) > .74) & (r > 50) & disc; g.turf(br, 'crystal', -.5); g.rim(br, 'ground_crystal', 1.5, broken=.3); g.kind('tile', (disc | band) & ~br); g.strew(F & ~disc & ~band, SPARK, 60, 44, gap=11)
    way = g.mouth([(-128, -50), (-100, -36)], 34, 26, 4, 45) & ~disc & ~band; g.turf(way, 'path', -.5); g.rim(way, 'dirt', 2.5, broken=.4)
    d = Y.model(-64, -64, 128, 16, 156); nx, ny = 14, -18; z = 48; shard(d, nx, ny, 0, 11, 150, ('crystal_blue', 3), (0, 0), tip=.42); d.cyl(nx, ny, 17, 0, 5, ('marble', 3), ry=11); d.cyl(nx, ny, 17.4, 4, 6, ('brass', 4), ry=11.4); d.cyl(nx, ny, 14, 6, 9, ('brass', 3), ry=9)
    B = ('brass', 4); n = 15
    for i in range(n):                                                           # the stair, once round
        t = math.pi * (.98 - i * .135); zz = 7 + i * 2.9; x, y = nx + math.cos(t) * 21, ny + math.sin(t) * 14
        d.slab([(nx + math.cos(t - .10) * 12, ny + math.sin(t - .10) * 8), (nx + math.cos(t - .10) * 27, ny + math.sin(t - .10) * 17), (nx + math.cos(t + .10) * 27, ny + math.sin(t + .10) * 17), (nx + math.cos(t + .10) * 12, ny + math.sin(t + .10) * 8)], 'z', zz - 2, zz, B); d.post(nx + math.cos(t) * 26, ny + math.sin(t) * 16.4, zz, zz + 9, ('brass', 3), .8)
        if i: t0 = math.pi * (.98 - (i - 1) * .135); d.rod((nx + math.cos(t0) * 26, ny + math.sin(t0) * 16.4, zz + 6), (nx + math.cos(t) * 26, ny + math.sin(t) * 16.4, zz + 9), .8, B, shaded=False)
    d.deck(24, -31, 80, -9, z, ('marble', 4), 3, 8, 'x', ('brass', 3)); d.line3([(76, -12, 0), (76, -12, 30), (68, -12, z - 3)], 1.4, ('brass', 3)); d.line3([(76, -28, 0), (76, -28, 30), (68, -28, z - 3)], 1.4, ('brass', 3)); d.rail((34, -10, z), (79, -10, z), 9, ('brass', 3), 9); d.rail((79, -30, z), (79, -10, z), 9, ('brass', 3), 9)
    d.cyl(nx, ny, 11.4, 84, 87, B, ry=8.6); d.cyl(nx, ny, 9, 104, 106, B, ry=7); d.rod((nx - 9, ny + 4, 85), (nx - 22, ny + 6, 85), 1, B); shard(d, nx - 22, ny + 6, 69, 3, 12, ('crystal_pink', 4), glow=True); d.rod((nx - 22, ny + 6, 84), (nx - 22, ny + 6, 80), .72, B, shaded=False); d.post(78, -11, z, z + 26, ('brass', 3), 1.2); shard(d, 78, -11, z + 25, 3, 10, ('crystal_blue', 4), glow=True)
    Y.set_dock(d); Y.moor(104, -78, 'r', 0); Y.nose((172, -40), 5, 'wire'); Y.put('crystal_lamp', 172, -2, True); Y.lamp('crystal', nx - 22, ny + 6 - 74, .9); Y.lamp('crystal', 78, -11 - z - 29, .9); Y.wall((3, -1), (3, -2), (4, -1), (4, -2), (-2, -1), (-2, -2))
    Y.put('crystal_canopy', -86, 34); Y.put('crystal_lenses', 92, 14); Y.put('crystal_shards', 72, 32); Y.put('crystal_sign', -46, -60); Y.put('crystal_lamp', -30, 74); Y.put('crystal_prism', 44, 62); Y.put('crystal_cluster', 132, 44); Y.put('crystal_lamp', 120, 72, True); Y.smoke('motes', 14, -60, .7)
    Y.who(-92, 35, 'villager_m08', ['It is a quarter past the shadow. The blimp comes at half.', 'On cloudy days nobody is late, because nobody knows.'], 'the traveler', sit=True); Y.who(42, 18, 'villager_m40', ['Once round the needle and you are there.', 'I set my watch by it, and it by my watch. We mostly agree.'], 'the porter')


# ==================================================================== the Frostreach
SNOW, SNOWD, ICE, ICED, DEEP = ('snow', 6), ('snow', 4), ('ice', 3), ('ice', 2), ('water', 3)
def snowcap(v, x, y, z, rx, ry, h=2.4, col=SNOW): v.ell(x, y, z, rx, ry, h, col, z0=z - .5)
def iceblock(v, x0, y0, z0, x1, y1, z1, col=ICE, seed=1):
    """A block of ice: a pale rim, a crack or two, light in it."""
    v.box(x0, y0, z0, x1, y1, z1, col); v.box(x0, y1 - .6, z1 - 1, x1, y1 + .4, z1, lt(col)); v.box(x0, y0, z1 - 1, x1, y1, z1, lt(col)); v.box(x0, y1 - .6, z0, x0 + 1, y1 + .4, z1, lt(col)); w, h = x1 - x0, z1 - z0
    if w > 7 and h > 5: q = rnd(seed, 3); v.decal(x0 + w * (.3 + q * .4), y1, z0 + h * .35, [["..w", ".w.", "w.."], [".w", "w."], ["w..", ".w."]][seed % 3], {'w': ('ice', 4)})
def firepot(v, x, y, z, s=1.0):
    v.ell(x, y, z + 5 * s, 6 * s, 4.4 * s, 5 * s, ('iron', 3), z1=z + 5 * s); v.cyl(x, y, 6.4 * s, z + 4 * s, z + 6 * s, ('iron', 4), ry=4.6 * s); v.cyl(x, y, 5 * s, z + 5 * s, z + 6.4 * s, ('ember', 2), ry=3.4 * s, glow=True)
    for a, h, r in ((-2.4, 13, 1.9), (0, 18, 2.5), (2.6, 14, 1.8)): v.cone(x + a * s, y, r * s, z + 5 * s, z + h * s, ('fire', 3), ry=r * .8 * s, glow=True); v.cone(x + a * s, y + .6, r * .5 * s, z + 5 * s, z + (h - 4) * s, ('fire', 5), ry=r * .5 * s, glow=True)
@prop('tundra_brazier', room=(1, 1, 0, 0), h=40, light='brazier')
def _(v):
    for a in (.15, .5, .85): v.rod((math.cos(a * math.pi) * 7, -7 + math.sin(a * math.pi) * 4, 0), (math.cos(a * math.pi) * 4, -7 + math.sin(a * math.pi) * 2, 12), 1.1, ('iron', 3))
    firepot(v, 0, -7, 9, 1.15); snowcap(v, -7, -3, 1, 4, 2.4, 1.6); snowcap(v, 7, -2, 1, 3.4, 2, 1.4)
@prop('tundra_windbreak', foot=(4, 1), room=(1, 1, 1, 0), h=64)
def _(v):
    """Blocks of snow against the wind, furs on the bench."""
    for z in range(0, 40, 8):
        for i in range(6):
            x = -31 + i * 11 - (z // 8 % 2) * 5; 
            if z > 24 and i in (0, 5): continue
            a, b = max(-31, x), min(31, x + 10.4); v.box(a, -24, z, b, -16, z + 7.4, SNOW if (i + z) % 3 else ('snow', 5)); v.box(a, -17, z + 7, b, -15.6, z + 8, ('snow', 3))
    for z in range(0, 24, 8): v.box(-31, -16, z, -23, -3, z + 7.4, ('snow', 5) if z % 16 else SNOW); v.box(23, -16, z, 31, -3, z + 7.4, SNOW if z % 16 else ('snow', 5)); v.box(-31, -4, z + 7, -23, -2.6, z + 8, ('snow', 3)); v.box(23, -4, z + 7, 31, -2.6, z + 8, ('snow', 3))
    snowcap(v, -14, -20, 40, 15, 4.6, 3); snowcap(v, 12, -20, 40, 12, 4.6, 2.4); snowcap(v, -27, -9, 24, 5, 7, 2.4); snowcap(v, 27, -9, 24, 5, 7, 2.4); v.box(-20, -13, 0, 20, -4, 7, ('wood_dark', 3)); v.ell(-9, -8, 8, 11, 5, 3, ('fur_fox', 3), z0=6); v.ell(10, -8, 8, 10, 5, 3, ('fur_cream', 3), z0=6)
    for x in range(-19, 20, 3): v.rod((x, -3.6, 7), (x + .4, -3, 4), .72, ('fur_fox', 2) if x < 1 else ('fur_cream', 2), shaded=False)
@prop('tundra_sled', foot=(3, 1), room=(1, 1, 0, 0), h=36)
def _(v):
    """A dog sled, loaded and roped. The dogs are having lunch."""
    for y in (-12, -3): v.line3([(-22, y, 1), (14, y, 1), (21, y, 4), (24, y, 10)], 1.0, ('wood_light', 3), shaded=False)
    for x in (-18, -4, 10): v.box(x, -12, 1, x + 2, -3, 6, OAKW)
    v.box(-21, -13, 6, 14, -2, 8, OAKW, seam=('y', 3)); v.ell(-10, -8, 12, 9, 5, 6, ('leather', 3), z0=8); v.box(-1, -12, 8, 12, -4, 17, ('wood', 3), seam=('z', 4)); v.ell(-10, -8, 17, 6, 4, 2.4, ('fur_cream', 3)); 
    for x in (-14, -6, 5): v.rod((x, -13, 8), (x, -8, 19), .72, ('straw', 3), shaded=False); v.rod((x, -8, 19), (x, -2.4, 8), .72, ('straw', 3), shaded=False)
    v.rod((-21, -12, 7), (-25, -12, 22), 1, OAKW); v.rod((-21, -3, 7), (-25, -3, 22), 1, OAKW); v.rod((-25, -13, 22), (-25, -2, 22), 1, OAKW); snowcap(v, 6, -8, 17, 5, 3.4, 1.6)
OAKW = ('wood', 3)
@prop('tundra_furs', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    for i, (z, c) in enumerate(((0, ('fur_fox', 3)), (5, ('fur_cream', 3)), (10, ('leather', 3)), (15, ('fur_cream', 2)))): v.ell(-4, -8, z + 3, 12 - i, 6, 3.6, c, z0=z); v.box(-15 + i, -4, z, 7 - i, -2.6, z + 4, dk(c)); 
    for x in (-10, 1): v.box(x, -13, 0, x + 1.4, -2, 19, ('straw', 2))
    v.barrel(11, -6, 0, 4.6, 10, ('wood_dark', 3), ('iron', 4)); snowcap(v, 11, -6, 10, 4, 3, 1.6)
@prop('tundra_fish', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    """A block of ice with the catch still in it."""
    iceblock(v, -15, -12, 0, 3, -2, 15, ('ice', 3), 4); 
    for z, w in ((4, 1), (10, -1)): v.decal(-6, -2, z - 1, ["...dd.....", "d.dbbbbd..", "ddbbbbbkd.", "d.dbbbbd..", "...dd....."], {'d': ('water', 3), 'b': ('water', 5), 'k': INK}, w < 0)
    v.box(5, -12, 0, 15, -3, 8, OAKW, seam=('z', 4)); 
    for i in range(4): v.ell(7 + i * 2.2, -8, 9, 1.4, 3.4, 1.8, ('steel', 4) if i % 2 else ('water', 5))
    snowcap(v, -6, -7, 15, 8, 4, 1.8)
@prop('tundra_sign', room=(1, 1, 0, 0), h=56)
def _(v):
    """A pair of skis stuck in the snow, a board between them."""
    for s, c in ((-1, ('petal_red', 3)), (1, ('cloth_blue', 3))): v.rod((s * 8, -8, 0), (s * -4, -8, 44), 1.5, c); v.rod((s * -4, -8, 44), (s * -5.4, -6.6, 49), 1.2, lt(c))
    v.box(-13, -6, 11, 13, -4, 27, ('wood_light', 3)); v.box(-13, -5, 11, 13, -3.6, 12, OAKW); icon(v, .5, -4, 13, 'big', ('cloth_blue', 3), ('cloth_navy', 3), ('wood', 1)); v.ell(0, -5, 28, 13, 2.6, 2, SNOW, z0=27); snowcap(v, -8, -5, 1, 7, 3, 3); snowcap(v, 8, -5, 1, 6, 3, 2.4)
@prop('tundra_lamp', room=(1, 1, 0, 0), h=48, light='lantern')
def _(v):
    """A lantern frozen into a pillar of ice."""
    iceblock(v, -6, -12, 0, 6, -2, 10, ('ice', 2), 2); iceblock(v, -5, -11, 10, 5, -3, 19, ('ice', 3), 5); v.box(-4, -10, 19, 4, -4, 21, ('iron', 3)); v.box(-3, -9.4, 21, 3, -4.6, 29, ('light_warm', 2), glow=True); 
    for x in (-3.6, 2.6): v.box(x, -5, 21, x + 1, -4, 29, ('iron', 2))
    v.box(-4.4, -10.4, 29, 4.4, -3.6, 31, ('iron', 3)); snowcap(v, 0, -7, 31, 4.6, 3.6, 3); snowcap(v, -6, -2, 1, 6, 3, 2.4); snowcap(v, 6, -1.6, 1, 4, 2.4, 1.8)
    for x, h in ((-4, 3), (-1, 5), (3, 4)): v.box(x, -3, 19 - h, x + 1, -2, 19, ('ice', 4))
@prop('tundra_harpoon', room=(1, 1, 0, 0), h=64)
def _(v):
    """A harpoon driven into the ice, a coil of rope round it."""
    v.rod((-2, -7, 0), (3, -7, 46), 1.3, OAKW); v.slab([(2, 46), (0, 50), (4, 59), (7, 50), (4.6, 46)], 'y', -8, -6, ('steel', 4)); v.slab([(0, 50), (-2, 47), (1.6, 48)], 'y', -8, -6, ('steel', 3)); 
    for z in (12, 14, 16, 18): v.cyl(-2 + 5 * z / 46., -7, 3.2, z, z + 1.6, ('straw', 3) if z % 4 else ('straw', 4), ry=2.4)
    v.decal(-1, -1, 0, ["w..w.w", ".ww.w.", "..ww.."], {'w': ('ice', 4)})
@prop('tundra_igloo', foot=(4, 1), room=(1, 1, 1, 0), h=64, light='candle', lit=(0, -4, 13), far=1.4)
def _(v):
    """Snow blocks laid in a dome, a tunnel to crawl in by, furs just inside."""
    g = v._sub(-33, -30, 0, 33, 4, 42); sl, (X, Y, Z) = g; q = (X / 31.) ** 2 + ((Y + 14) / 14.) ** 2 + (Z / 36.) ** 2; nr = (X / 31., (Y + 14) / 14., Z / 36.); v._put(sl, q <= 1, SNOW, nrm=nr); a = np.arctan2(Y + 14, X); row = np.floor(Z / 6.).astype(int); v._put(sl, (q <= 1) & ((Z % 6 < 1) | (((a * 9 + row * .5) % 1) < .10)), ('snow', 3), nrm=nr)
    v.cutaway(-13, -10, 0, 13, 5, 24); g = v._sub(-14, -16, 0, 14, 1, 28); sl, (X, Y, Z) = g; arch = np.where(Z < 14, np.abs(X), np.hypot(X, Z - 14)); v._put(sl, (arch <= 13.4) & (arch > 10), ('snow', 5), nrm=(X / 20., X * 0 + .6, X * 0 + .4)); v._put(sl, (arch <= 13.4) & (arch > 10) & (Y > -.8), ('snow', 7)); v._put(sl, (arch <= 10) & (Y < -12), ('cloth_navy', 2)); m = v.m[sl]; m[(arch <= 10) & (Y >= -12)] = -1
    v.box(-9, -11, 0, 9, -2, 5, ('snow', 5)); v.ell(0, -6, 6, 10, 5, 3, ('fur_fox', 3), z0=4); v.ball(-5, -10, 21, 1.6, ('light_warm', 2), glow=True); snowcap(v, -28, -4, 1, 8, 4, 4); snowcap(v, 27, -4, 1, 7, 3.4, 3)
@prop('tundra_snowman', room=(0, 0, 0, 0), h=48)
def _(v):
    """On guard. He has a bucket on his head and a broom."""
    v.ell(0, -7, 7, 7.6, 5.6, 7, SNOW, z0=0); v.ell(0, -7, 17, 5.8, 4.4, 5.4, SNOW); v.ell(0, -7, 26, 4.8, 3.6, 4.4, SNOW); v.cone(0, -7, 5, 29, 37, ('iron', 3), ry=3.8, r1=3.8); v.cyl(0, -7, 5.4, 29, 30.4, ('iron', 4), ry=4); v.ell(0, -6.4, 21.6, 5, 4, 1.7, ('petal_red', 3)); v.box(2, -3, 14, 4, -1.8, 21, ('petal_red', 3))
    v.decal(0, -4, 26, ["k..k"], {'k': INK}); v.rod((0, -4, 25.4), (2.4, -1, 25), 1, ('leaf_autumn', 4), r2=.72); v.decal(0, -3, 14, ["k", ".", "k"], {'k': INK}); v.rod((-5, -7, 19), (-9, -5, 16), .8, ('bark', 2), shaded=False); v.rod((5, -7, 19), (9, -5, 22), .8, ('bark', 2), shaded=False); v.rod((-9, -4, 0), (-9, -4, 28), .9, OAKW, shaded=False); v.slab([(-12, 0), (-6, 0), (-7.6, 8), (-10.4, 8)], 'y', -5, -3, ('straw', 3))
@prop('tundra_tent', foot=(4, 1), room=(1, 1, 1, 0), h=84, light='lamp', lit=(0, -1, 18), far=.8)
def _(v):
    """A tent of hides, a stove inside, its flap tied back."""
    for i in range(36):
        k = i / 36.; r = 29 * (1 - k * .86); v.cyl(0, -14, r, i * 1.5, i * 1.5 + 1.6, ('leather', 3) if (i // 9) % 2 == 0 else ('fur_cream', 2), ry=r * .48)
    for a in np.linspace(.1, .9, 6): v.rod((math.cos(a * math.pi) * 29, -14 + math.sin(a * math.pi) * 14, 0), (math.cos(a * math.pi) * 4, -14 + math.sin(a * math.pi) * 2, 54), .8, ('leather', 2), shaded=False)
    for a in (-.5, 0, .5): v.rod((a * 6, -14, 50), (a * 20, -14, 68), 1.1, OAKW)
    v.slab([(-10, 0), (10, 0), (3, 32), (-3, 32)], 'y', -4, -.6, ('wood_dark', 1)); v.box(-7, -3, 0, 7, 1, 6, ('fur_fox', 2)); v.box(-8, -3, 6, 8, 2, 8.4, ('fur_fox', 3)); v.slab([(10, 1), (18, 1), (5, 34), (3, 32)], 'y', -1, 1, ('fur_cream', 3)); v.box(-3, -2, 16, 2, -.2, 21, ('fire', 3), glow=True); snowcap(v, -24, -4, 1, 9, 4, 4); snowcap(v, 25, -4, 1, 8, 3.6, 3)
FLAKE = [('5.|.5', 'snow'), ('.4.|4.4', 'snow'), ('45|.4', 'snow'), ('.4..|45.4', 'ice'), ('3', 'ice')]
def ice(g, m, seed=1):
    """A sheet of clear ice: blue in its depth, scratched, snow blown over it in streaks."""
    g.put(m, 'ice', 2); q = g.n(34, seed); g.add(m & (q > .58), .5); g.add(m & (q > .72), .5); g.add(m & (q < .36), -.5); r = np.random.RandomState(seed); ys, xs = np.nonzero(m)
    for i in range(int(len(xs) / 900)):
        j = r.randint(len(xs)); x, y = xs[j] + g.x0, ys[j] + g.y0; L = r.uniform(5, 18); s_ = g.line([(x, y), (x + L, y - L * .45)], 1.0) & m; g.put(s_, 'ice', 3.5); 
        if i % 4 == 0: g.put(shift(s_, 2, 2) & m, 'ice', 3)
    u = (g.X * .9 + g.Y * .44); v = g.Y - g.X * .45; st = m & (np.sin(v * .22 + g.n(30, seed + 1) * 6) > .86) & (g.n(16, seed + 2) > .5); g.put(st, 'snow', 5); e = grow(~m, 2) & m; g.put(e & (g.n(8, seed + 3, 1) > .35), 'ice', 3.5); g.put(g.edge(m, 0, 1), 'ice', 1); g.put(shift(g.edge(m, 0, 1), 0, 1) & m, 'ice', 1.5)
def bank(g, m, seed=1, wide=9):
    """The snow that was shoveled off it, heaped along the edge of m."""
    b = grow(m, wide) & ~m; b &= g.n(14, seed) + (g.n(6, seed + 1, 1) - .5) * .3 > .34; g.put(b, 'snow', 7); g.put(b & grow(m, 2), 'snow', 5); low = b & ~shift(b, 0, -2); g.put(low, 'snow', 4); g.put(b & ~shift(b, 0, -1), 'snow', 3); g.put(g.edge(b, 0, 1), 'snow', 7); g.add(shift(b, 1, 2) & ~b & g.on & ~m, -.5); return b
def drifts(g, m, seed=1, k=0.0): g.turf(m, 'tundra', k); g.patches(m, 34, seed, .36, .66)

@makes('tundra', 0)
def _(Y):
    """The ice: a frozen pond swept clean to land on, fires round it, and a hut on runners pulled up for a platform."""
    g = Y.g; F = g.ell(16, 8, 146, 90, 12, 1, 2.3); drifts(g, F, 2); I = g.ell(26, 6, 108, 62, 12, 3, 2.3); ice(g, I, 4)
    for x, y, s_, a in ((70, 42, 1.0, .2), (-30, 46, .8, 2.9), (92, 6, .7, .4)):          # what swims under it
        X, Yy = (g.X - x) * math.cos(a) + (g.Y - y) * math.sin(a), -(g.X - x) * math.sin(a) + (g.Y - y) * math.cos(a); fish = ((X / (17 * s_)) ** 2 + (Yy / (5.4 * s_)) ** 2 < 1) | ((X < -12 * s_) & (X > -25 * s_) & (np.abs(Yy) < (-X - 12 * s_) * .62)); g.add(fish & I, -1.0); g.add(((X / (11 * s_)) ** 2 + (Yy / (3 * s_)) ** 2 < 1) & I, -.5)
    r = np.random.RandomState(6)
    for i in range(4): q = g.crack(I, r.uniform(-50, 110), r.uniform(-30, 50), r.uniform(0, TAU), 44, 20 + i, 'ice', 4, lit=0, fork=.05); g.add(shift(q, 0, 1) & I & ~q, -.5)
    b = bank(g, I, 7, 10); way = g.mouth([(-118, 20), (-70, 14), (-24, 12), (12, 12)], 34, 26, 5, 8); g.turf(way, 'tundra', -.5); g.add(way & (g.n(6, 9, 1) > .6), -.5); g.tracks([(-116, 14), (-60, 12), (-4, 14)], '-|-', 7, 7, on=way); D, T, Q = g.along([(-116, 24), (-66, 20), (-20, 18)]); g.put(way & (np.abs(D - 5) < .8), 'snow', 4)
    chalk = I & (np.abs(np.hypot(g.X - 30, (g.Y - 4) * 1.4) - 62) < 1.5) & (g.n(5, 10, 1) > .28) & ~way; g.put(chalk, 'petal_red', 3); g.kind('ice', I & ~way); g.strew(F & ~I & ~b & ~way, FLAKE, 60, 11, gap=12)
    d = Y.model(-64, -64, 128, 16, 110); W_, WL = ('wood', 3), ('wood', 4); z = 12
    for y in (-34, -5): d.line3([(-30, y, 2), (74, y, 2), (84, y, 6), (88, y, 13)], 2.0, ('wood_light', 3)); d.line3([(-28, y, 0), (76, y, 0)], 1.2, ('steel', 4), shaded=False)
    for x in (-20, 10, 40, 66): d.box(x - 1.4, -34, 2, x + 1.4, -4, z - 2, dk(W_))
    d.deck(-26, -37, 78, -3, z, W_, 3, 5, 'x', dk(W_)); d.box(-22, -34, z, 20, -11, z + 27, ('cloth_blue', 3), seam=('x', 5))
    for x in (-22, 18): d.box(x, -12, z, x + 2, -10, z + 27, ('petal_white', 3))
    d.box(4, -12, z, 16, -10, z + 20, ('petal_white', 3)); d.box(5.4, -11, z, 14.6, -9.4, z + 18.6, W_, seam=('x', 3)); d.box(12, -10, z + 8, 13, -8.6, z + 10, ('brass', 4), flat=True); d.box(-18, -12, z + 8, -4, -10, z + 20, ('petal_white', 3)); d.box(-17, -11, z + 9, -5, -9.4, z + 19, ('light_warm', 1), glow=True); d.box(-11.6, -10, z + 9, -10.6, -8.6, z + 19, ('petal_white', 3)); d.box(-17, -10, z + 13.6, -5, -8.6, z + 14.6, ('petal_white', 3))
    for y in range(-38, -6): t = abs(y + 22.5) / 16.; zz = z + 26 + (1 - t) * 11; d.box(-26, y, zz, 24, y + 1, zz + 3, SNOW if y > -36 else SNOWD); d.box(-26, y, zz - 1.6, 24, y + 1, zz, W_) 
    for x in range(-25, 24, 4): h = 2 + (x * 7) % 5; d.box(x, -7.4, z + 26 - h, x + 1.4, -6.2, z + 27, ('ice', 4))
    d.cyl(12, -27, 3, z + 34, z + 50, ('iron', 3), ry=2.4); d.cyl(12, -27, 4, z + 49, z + 51, ('iron', 4), ry=3); d.steps(0, 17, -4, 2, 5, 4, W_); d.rail((26, -4, z), (77, -4, z), 9, WL, 9); d.rail((77, -36, z), (77, -4, z), 9, WL, 9)
    d.barrel(30, -30, z, 4.6, 9, ('wood_dark', 3), ('iron', 4)); d.ell(44, -28, z + 3, 8, 5, 4, ('fur_fox', 3), z0=z); d.post(76, -5, z, z + 32, W_, 1.3); d.rod((76, -5, z + 31), (82, -4, z + 31), .9, W_); d.lantern(82, -4, z + 20, 5, 6, ('iron', 3))
    Y.set_dock(d); Y.moor(54, -40, 'r', -10); Y.lamp('lantern', 82, -39); Y.lamp('window', -11, -36, .8); Y.nose((158, -47), 4); Y.put('tundra_harpoon', 156, -6); Y.smoke('smoke', 12, -90, .9); Y.wall((-2, -1), (-2, -2), (3, -1), (3, -2), (4, -1), (4, -2), (5, -1))
    Y.put('tundra_windbreak', -124, -14); Y.put('tundra_sled', 104, 26); Y.put('tundra_furs', 80, 12); Y.put('tundra_fish', 118, 54); Y.put('tundra_sign', -64, 70); Y.put('tundra_brazier', -38, 46); Y.put('tundra_brazier', 62, 66); Y.put('tundra_brazier', 128, -20); Y.put('tundra_brazier', -88, -40); Y.put('tundra_lamp', -120, 50)
    Y.who(-133, -12, 'villager_m13', ['The furs are for sitting on. Everybody asks.', 'Something went by under the ice just now. It was in no hurry.'], 'the traveler', sit=True); Y.who(44, 16, 'villager_m12', ['Walk like a duck. Nobody falls who walks like a duck.', 'In spring we pull the hut off. We only forgot once.'], 'the porter')

@makes('tundra', 1)
def _(Y):
    """The fishing hole: a stage of ice blocks beside open water, harpoons to tie up to, a snow house to wait in."""
    g = Y.g; F = g.ell(10, 8, 142, 90, 12, 21, 2.3); drifts(g, F, 22); I = g.poly([(-84, -30), (-20, -50), (70, -48), (112, -10), (104, 44), (40, 70), (-50, 66), (-96, 30)], 9, 23); ice(g, I, 24); H = g.ell(80, 34, 21, 15, 4, 25, 2.2, 14); lip = grow(H, 4) & ~H; g.put(lip, 'ice', 4); g.put(lip & shift(H, 0, 4), 'ice', 3); g.put(grow(H, 5) & ~grow(H, 4) & I, 'ice', 1); g.put(H, 'water', 1.5); g.put(H & shift(H, 0, 5) & (g.n(8, 26, 1) > .5), 'water', 2.5); g.put(H & ~shift(H, 0, 4), 'ice', 1.5); g.put(H & ~shift(H, 0, 2), 'ice', 2.5)
    for x, y, s_ in ((72, 36, '55..|..55'), (88, 40, '55.'), (80, 29, '.55|5..')): g.stamp(x, y, s_, 'water')
    for x, y in ((70, 32), (90, 34), (80, 42)): g.stamp(x, y, '.44.|4443|.33.', 'ice')          # bits of ice afloat
    r = np.random.RandomState(9)
    for a in (.3, 1.4, 2.4, 3.6, 4.7, 5.6): q = g.crack(I & ~grow(H, 5), 80 + math.cos(a) * 26, 34 + math.sin(a) * 20, a, r.uniform(30, 54), int(a * 10) + 30, 'ice', 4, lit=0, fork=.08); g.add(shift(q, 0, 1) & I & ~q, -.5)
    b = bank(g, I, 27, 8); way = g.mouth([(120, -40), (92, -20), (50, 8), (10, 12)], 34, 24, 5, 28); g.put(way & I & (g.n(7, 29, 1) > .40), 'snow', 5); g.turf(way & ~I, 'tundra', -.5); g.tracks([(116, -36), (74, -4), (20, 14)], '-|-', 7, 7, on=way); g.kind('ice', I & ~H); g.strew(F & ~I & ~b, FLAKE, 60, 31, gap=12)
    d = Y.model(-64, -64, 128, 16, 110); z = 24
    for j, (x0, y0, x1, y1, z0, z1) in enumerate(((-20, -44, 56, -2, 0, 8), (-20, -44, 56, -8, 8, 16), (-20, -44, 56, -14, 16, 24))):
        x = x0 - (j % 2) * 8
        while x < x1: a, b_ = max(x0, x), min(x1, x + 15); iceblock(d, a, y1 - 12, z0, b_ - .6, y1, z1, ('ice', 2 if (int(x) // 15 + j) % 3 else 3), int(x) + j * 3 + 40) if b_ - a > 2 else None; x += 15.6
        d.box(x0, y0, z0, x1, y1 - 11, z1, ('ice', 3))
    d.box(-20, -44, z - 1, 56, -14, z, ('ice', 3)); d.cutaway(0, -15, 0, 18, 0, z + 1); d.steps(0, 18, -15, 3, 8, 5, ('snow', 6)); d.deck(-14, -40, 74, -20, z + 2, ('wood', 3), 2, 5, 'x', ('wood_dark', 3)); d.post(71, -22, 0, z, ('wood_dark', 3), 1.8); d.post(71, -38, 0, z, ('wood_dark', 3), 1.8); d.rail((58, -21, z + 2), (73, -21, z + 2), 9, ('wood', 3), 7)
    snowcap(d, -14, -10, 17, 8, 5, 3); snowcap(d, 46, -11, 17, 11, 5, 3); snowcap(d, -20, -2, 1, 9, 3.4, 3); snowcap(d, 57, -2, 1, 9, 3.4, 3)
    d.rod((-12, -36, z), (-14, -36, z + 48), 1.5, ('wood', 3)); d.slab([(-15, z + 48), (-17, z + 52), (-13.6, z + 60), (-10.4, z + 52), (-12.4, z + 48)], 'y', -37, -35, ('steel', 4)); firepot(d, 44, -30, z + 2, .9); d.post(72, -21, z + 2, z + 32, ('wood', 3), 1.3); d.rod((72, -21, z + 31), (77, -20, z + 31), .9, ('wood', 3)); d.lantern(78, -20, z + 19, 5, 6, ('iron', 3))
    for i, x in enumerate((-8, -2, 4)): d.rod((x, -38, z + 2), (x + 2, -38, z + 26), .8, ('wood_light', 3), shaded=False)
    Y.set_dock(d); Y.moor(50, -54, 'l', -14); Y.lamp('lantern', 78, -64); Y.lamp('brazier', 44, -66, .8); Y.nose((-13, -108), 1); Y.rope((-57, -49), (136, -54), 4); Y.put('tundra_harpoon', 134, -8); Y.wall((3, -1), (3, -2), (4, -1), (4, -2), (-2, -1), (-2, -2), (4, 1), (5, 1), (4, 2), (5, 2), (-1, -3), (0, -3), (1, -3), (2, -3))
    Y.put('tundra_igloo', -92, 20); Y.put('tundra_harpoon', -36, 38); Y.put('tundra_harpoon', 116, 62); Y.put('tundra_fish', 62, 74); Y.put('tundra_fish', 118, 14, True); Y.put('tundra_brazier', -44, -22); Y.put('tundra_sign', -28, 78); Y.put('tundra_lamp', 104, 88); Y.put('tundra_sled', -100, 70)
    Y.who(-92, 22, 'villager_m22', ['Warmer than it looks. Do not lick the walls.', 'He has been fishing since Sunday. He says it is about the quiet.'], 'the traveler', sit=True); Y.who(46, 18, 'villager_m09', ['Big steps, and mind the hole. The hole does not mind you.', 'Fish on the left side, people on the right. Please do not swap.'], 'the porter')

@makes('tundra', 2)
def _(Y):
    """The snow tower: somebody's fort, grown up. A stair of ice goes round it, and two snowmen stand guard."""
    g = Y.g; F = g.ell(14, 6, 140, 90, 12, 41, 2.3); drifts(g, F, 42); cx, cy = 16, 0; tr = g.ell(cx, cy + 6, 74, 44, 7, 43) | g.mouth([(-112, 52), (-70, 36), (-24, 16), (10, 12)], 34, 28, 5, 44); g.turf(tr, 'tundra', -.5); g.add(tr & (g.n(5, 45, 1) > .56), -.5); g.rim(tr, 'snow', 3.5, 'tl', broken=.3); g.rim(tr, 'snow', 7, 'br', broken=.3); r = np.random.RandomState(12)
    for i in range(7): x, y, a = r.uniform(-40, 80), r.uniform(10, 46), r.uniform(0, TAU); g.tracks([(x, y), (x + math.cos(a) * 44, y + math.sin(a) * 24)], '-|-', 7, 6, on=tr)
    wl = np.hypot((g.X - cx) / 112., (g.Y - cy - 6) / 74.) + (g.n(20, 46) - .5) * .06; a = np.arctan2(g.Y - cy, g.X - cx); wall_ = (np.abs(wl - 1) < .075) & ~grow(tr, 4) & (g.n(26, 47) > .30)        # a low ring of snow blocks, trodden down in places
    g.add(shift(wall_, 2, 4) & ~wall_ & F, -1.0); g.put(wall_, 'snow', 6); sg = np.floor(a / TAU * 54); fs = a / TAU * 54 - sg; g.put(wall_ & (fs < .10), 'snow', 3); lo = wall_ & ~shift(wall_, 0, -4); g.put(lo, 'snow', 4); g.put(lo & (fs < .10), 'snow', 2); g.put(wall_ & ~shift(wall_, 0, -1), 'snow', 2.5); g.put(g.edge(wall_, 0, 1), 'snow', 7)
    D, T, Q = g.along([(-120, 84), (-40, 62), (60, 72), (150, 40)]); g.put(F & (np.abs(D - 5) < 1.0) & ~wall_, 'snow', 4); g.put(F & (np.abs(D - 5) < 1.0) & (Q > 0) & ~wall_, 'snow', 3.5)              # a sled went by
    g.strew(F & ~tr & ~wall_, FLAKE, 70, 48, gap=12); d = Y.model(-64, -64, 128, 16, 140); x0, y0 = 14, -18; h = 54
    sl, (X, Yy, Z) = d._sub(x0 - 26, y0 - 18, 0, x0 + 26, y0 + 18, h); k = 1 - .10 * Z / h; q = np.hypot((X - x0) / (22 * k), (Yy - y0) / (14 * k)); a = np.arctan2((Yy - y0) / 14., (X - x0) / 22.); row = np.floor(Z / 6.).astype(int); nr = ((X - x0) / 22., (Yy - y0) / 14., X * 0 + .1); d._put(sl, q <= 1, SNOW, nrm=nr); jt = (Z % 6 < 1) | (((a / TAU * 20 + row * .5) % 1) < .07); d._put(sl, (q <= 1) & jt, ('snow', 3), nrm=nr); tone = ((np.floor(a / TAU * 20 + row * .5) * 7 + row * 5) % 6 == 0); d._put(sl, (q <= 1) & tone & ~jt, ('snow', 5), nrm=nr)
    for i in range(13): t = i / 13. * TAU; d.box(x0 + math.cos(t) * 20 - 3, y0 + math.sin(t) * 12.4 - 2, h, x0 + math.cos(t) * 20 + 3, y0 + math.sin(t) * 12.4 + 2, h + 8, SNOW); d.box(x0 + math.cos(t) * 20 - 3, y0 + math.sin(t) * 12.4 + 1, h, x0 + math.cos(t) * 20 + 3, y0 + math.sin(t) * 12.4 + 2.4, h + 1, ('snow', 3))
    d.box(x0 - 5, y0 + 12, 30, x0 + 5, y0 + 14.6, 42, ('ice', 2)); d.box(x0 - 4, y0 + 13, 31, x0 + 4, y0 + 15.4, 41, ('light_warm', 1), glow=True); d.box(x0 - .5, y0 + 14, 31, x0 + .5, y0 + 16, 41, ('ice', 3))
    n = 12
    for i in range(n):                                                           # the stair of ice
        t = (1.02 - i * .098) * math.pi; zz = 4 + i * 3.7; x, y = x0 + math.cos(t) * 27, y0 + math.sin(t) * 17; d.slab([(x0 + math.cos(t + .17) * 19, y0 + math.sin(t + .17) * 12), (x0 + math.cos(t + .17) * 34, y0 + math.sin(t + .17) * 21), (x0 + math.cos(t - .17) * 34, y0 + math.sin(t - .17) * 21), (x0 + math.cos(t - .17) * 19, y0 + math.sin(t - .17) * 12)], 'z', max(0, zz - 9), zz, ('ice', 2 + i % 2)); d.slab([(x0 + math.cos(t + .17) * 19, y0 + math.sin(t + .17) * 12), (x0 + math.cos(t + .17) * 34, y0 + math.sin(t + .17) * 21), (x0 + math.cos(t - .17) * 34, y0 + math.sin(t - .17) * 21), (x0 + math.cos(t - .17) * 19, y0 + math.sin(t - .17) * 12)], 'z', zz - 1, zz, ('ice', 4))
    zd = 46; d.deck(32, -31, 82, -9, zd, ('wood', 3), 3, 5, 'x', ('wood_dark', 3)); 
    for x in (52, 78): d.post(x, -11, 0, zd - 2, ('wood_dark', 3), 1.7); d.post(x, -29, 0, zd - 2, ('wood_dark', 3), 1.7)
    d.rod((52, -10, zd - 16), (65, -10, zd - 3), 1, ('wood_dark', 3), shaded=False); d.rod((78, -10, zd - 16), (66, -10, zd - 3), 1, ('wood_dark', 3), shaded=False); d.rail((44, -10, zd), (81, -10, zd), 9, ('wood', 3), 9); d.rail((81, -30, zd), (81, -10, zd), 9, ('wood', 3), 9); snowcap(d, 60, -26, zd, 9, 4, 3)
    d.post(x0 - 4, y0 - 4, h - 2, h + 46, ('wood', 3), 1.4); d.ball(x0 - 4, y0 - 4, h + 47, 2, ('brass', 4)); d.flag(x0 - 3, y0 - 4, h + 45, 22, 13, [('cloth_blue', 3), ('petal_white', 3), ('cloth_blue', 3)], 1.6); d.post(80, -11, zd, zd + 26, ('wood', 3), 1.2); d.rod((80, -11, zd + 25), (85, -10, zd + 25), .9, ('wood', 3)); d.lantern(86, -10, zd + 13, 5, 6, ('iron', 3)); snowcap(d, -14, -4, 1, 9, 4, 4); snowcap(d, 40, 0, 1, 8, 3, 3)
    Y.set_dock(d); Y.moor(108, -76, 'r', 0); Y.lamp('lantern', 86, -73); Y.lamp('window', x0, y0 + 15 - 36, .8); Y.nose((176, -47), 4); Y.put('tundra_harpoon', 174, -6); Y.wall((3, -1), (3, -2), (4, -1), (4, -2), (-2, -1), (-2, -2))
    Y.put('tundra_tent', -84, 4); Y.put('tundra_snowman', -34, 42); Y.put('tundra_snowman', 58, 42, True); Y.put('tundra_sled', 104, 16); Y.put('tundra_furs', 86, 48); Y.put('tundra_brazier', 74, 6); Y.put('tundra_sign', -44, 84); Y.put('tundra_lamp', 20, 80); Y.put('tundra_lamp', -146, 26); Y.put('tundra_fish', 126, 60)
    Y.who(-84, 6, 'villager_m44', ['We built it as kids and never stopped. That is the truth.', 'The one on the left is Harold. Be nice to Harold.'], 'the traveler', sit=True); Y.who(40, 22, 'villager_m23', ['Salt on every step, but hold the wall anyway.', 'If a snowball hits you, that was not me.'], 'the porter')
