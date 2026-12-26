"""1.18.0: the landing yards of the Windsweep Steppe, the Sunscorch and the Bone Barrens (see art280_yards.py)."""
from art280_yards import *

OAK, OAKL, FELT, FELTD, CRIM, SKY, SUN = ('wood', 3), ('wood_light', 3), ('fur_cream', 3), ('fur_cream', 2), ('cloth_red', 3), ('cloth_blue', 3), ('cloth_yellow', 3)

# ==================================================================== the Windsweep Steppe
def carpet(g, x0, y0, x1, y1, A='cloth_red', B='cloth_navy', C='cloth_yellow', seed=1, axis='y', kind='diamond', on=None):
    """A woven carpet laid on the ground: a dark border, a pattern that repeats, a fringe at both ends."""
    m = (g.X > x0) & (g.X < x1) & (g.Y > y0) & (g.Y < y1); m &= on if on is not None else g.all; g.add(shift(m, 1, 2) & ~m, -1.0); X, Y = g.X - (x0 + x1) / 2., g.Y - (y0 + y1) / 2.; W, H = (x1 - x0) / 2., (y1 - y0) / 2.
    if axis == 'x': X, Y, W, H = Y, X, H, W
    g.put(m, A, 3); bd = np.minimum(W - np.abs(X), H - np.abs(Y)); g.put(m & (bd < 5), B, 3); g.put(m & (bd < 1.2), B, 1); g.put(m & (bd >= 2) & (bd < 3.4) & (np.floor((X + Y) / 2.).astype(int) % 2 == 0), C, 3); g.put(m & (bd >= 5) & (bd < 6), C, 2); inn = m & (bd >= 6); p = 2.0 * min(W - 6, 11)
    if kind == 'diamond':
        v = np.abs(((Y + p * 50) % p) - p / 2.) + np.abs(X) * p / (2 * max(1., W - 7)); g.put(inn & (v < p * .46) & (v > p * .34), C, 3); g.put(inn & (v < p * .26), B, 3); g.put(inn & (v < p * .12), 'petal_white', 3); g.put(inn & (v > p * .84), B, 2)
    elif kind == 'zigzag': v = (Y + np.abs(((X + 60) % 10) - 5)) % 12; g.put(inn & (v < 3), C, 3); g.put(inn & (v >= 3) & (v < 5), B, 3); g.put(inn & (v >= 5) & (v < 6), 'petal_white', 3)
    else: v = np.hypot(((X + 40) % 12) - 6, ((Y + 48) % 12) - 6); g.put(inn & (v < 4.4), B, 3); g.put(inn & (v < 3), C, 3); g.put(inn & (v < 1.4), A, 1)
    g.add(m & (g.n(14, seed + 80) > .64), -.5); f = (np.floor((g.X if axis == 'y' else g.Y) / 2.).astype(int) % 2 == 0)
    if axis == 'y': e = (g.X > x0 + 1) & (g.X < x1 - 1) & (((g.Y <= y0) & (g.Y > y0 - 3)) | ((g.Y >= y1) & (g.Y < y1 + 3)))
    else: e = (g.Y > y0 + 1) & (g.Y < y1 - 1) & (((g.X <= x0) & (g.X > x0 - 3)) | ((g.X >= x1) & (g.X < x1 + 3)))
    g.put(e & f & (on if on is not None else g.all), 'fur_cream', 3); return m
def ribbon(v, pts, cols, w=3, d=1):
    """A ribbon in the wind, drawn through points in the plane that faces you."""
    for (x0, y, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(z1 - z0)) * 1.4))
        for i in range(n): t = i / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; v.box(x, y, z - w / 2., x + 1, y + d, z + w / 2., cols)
def ger(v, cx, cy, z, r, wall=18, dome=13, door=True, ry=None, band=CRIM, open_=False):
    """A round felt tent: lattice wall under felt, ropes round it, a crown to let the smoke out."""
    ry = ry or r * .72; v.cyl(cx, cy, r, z, z + wall, FELT, ry=ry); v.cyl(cx, cy, r + .6, z + wall - 6, z + wall - 1, band, ry=ry + .6)
    for i in range(int(r * 1.5)): a = i / (r * 1.5) * math.pi; x, y = cx + math.cos(a) * (r + .8), cy + math.sin(a) * (ry + .8); v.box(x - .8, y - 1, z + wall - 5 + (i % 2) * 2, x + .8, y + .8, z + wall - 3 + (i % 2) * 2, ('cloth_yellow', 3))
    v.cyl(cx, cy, r + .5, z + 3, z + 4.4, OAK, ry=ry + .5); v.cone(cx, cy, r + 2, z + wall, z + wall + dome, FELT, ry=ry + 1.4, r1=5); v.cyl(cx, cy, 5, z + wall + dome - 1, z + wall + dome + 2, CRIM, ry=3.6); v.cyl(cx, cy, 3.4, z + wall + dome + 1, z + wall + dome + 2.6, ('wood_dark', 1), ry=2.4)
    for i in range(7): a = (i + .5) / 7. * math.pi; v.rod((cx + math.cos(a) * 5, cy + math.sin(a) * 3.6, z + wall + dome), (cx + math.cos(a) * (r + 2), cy + math.sin(a) * (ry + 1.4), z + wall), .72, ('straw', 2), shaded=False)
    if door:
        f = cy + ry; v.box(cx - 7, f - 3, z, cx + 7, f + 1.6, z + wall - 1, SUN); v.box(cx - 5.4, f - 2, z, cx + 5.4, f + 2.2, z + wall - 2.6, ('wood_dark', 1) if open_ else SKY)
        if not open_: v.box(cx - .5, f - 1, z, cx + .5, f + 2.8, z + wall - 2.6, ('cloth_navy', 2)); v.decal(cx - 3, f + 2, z + 6, [".y.", "yry", ".y."], {'y': ('cloth_yellow', 4), 'r': CRIM}); v.decal(cx + 3, f + 2, z + 6, [".y.", "yry", ".y."], {'y': ('cloth_yellow', 4), 'r': CRIM})
@prop('steppe_pole', room=(3, 3, 0, 0), h=112, anim=4, fps=5.0)
def _(v, k):
    """The wind pole: a horse's tail at the top, long ribbons under it."""
    v.cyl(0, -7, 5, 0, 3, ('stone', 3), ry=4); v.cyl(0, -7, 3.6, 3, 6, ('stone', 4), ry=3); v.cyl(0, -7, 1.8, 6, 98, ('wood', 3)); ph = k / 4. * TAU
    for z in range(12, 90, 12): v.cyl(0, -7, 2.4, z, z + 3, [CRIM, SUN, SKY][z // 12 % 3])
    v.ball(0, -7, 100, 2.6, ('brass', 4)); v.rod((0, -7, 101), (0, -7, 107), 1.0, ('brass', 4), r2=.7); v.cyl(0, -7, 4.6, 93, 95, ('brass', 3), ry=3.4)
    for i in range(9): a = i / 9. * TAU; v.line3([(math.cos(a) * 4, -7 + math.sin(a) * 3, 93), (math.cos(a) * 4.6 + math.sin(ph) * .8, -7 + math.sin(a) * 3.4, 86), (math.cos(a) * 3.4 + 1.4 + math.sin(ph) * 1.4, -7 + math.sin(a) * 3, 79)], .9, ('hair_black', 2) if i % 2 else ('hair_black', 3), shaded=False)
    for j, (z, L, c) in enumerate(((88, 40, CRIM), (83, 34, SUN), (78, 38, SKY), (73, 28, ('petal_white', 3)))): ribbon(v, [(1 + i * L / 9., -6 + j * .4, z - i * i * .28 + math.sin(i * .95 - ph + j * .8) * (1.0 + i * .34)) for i in range(10)], c, 3 if j % 2 == 0 else 2.4)
@prop('steppe_awning', foot=(4, 1), room=(1, 1, 1, 0), h=72)
def _(v):
    """A long felt awning, rugs and cushions under it."""
    for x in (-28, 28): v.post(x, -2, 0, 42, ('wood', 3), 1.4, ('brass', 4)); v.rope((x, -2, 41), (x + (8 if x > 0 else -8), 4, 0), 1, ('straw', 3), .7)
    v.box(-29, -24, 0, 29, -22, 34, ('leather', 2)); 
    for x in range(-26, 27, 13): v.slab([(x, 8), (x + 5, 14), (x, 20), (x - 5, 14)], 'y', -22, -21, ('leather', 4)); v.slab([(x, 11), (x + 2.4, 14), (x, 17), (x - 2.4, 14)], 'y', -21, -20.4, CRIM)
    v.cloth(lambda x, y: 34 + (y + 25) * .34 - 2.2 * math.sin((x + 32) / 64. * math.pi) , -32, -25, 32, 1, [('leather', 3), ('leather', 3), CRIM, ('leather', 3)], 2, stripe=8)
    for x in range(-32, 32, 4): z = 42.4 - 2.2 * math.sin((x + 32) / 64. * math.pi); v.slab([(x, z), (x + 4, z), (x + 2, z - 5)], 'y', 0, 1.4, SUN if x // 4 % 2 else CRIM)
    v.box(-24, -13, 0, 24, 0, 1, CRIM); v.box(-24, -13, 0, 24, -12, 1.4, SUN); v.box(-24, -1, 0, 24, 0, 1.4, SUN)
    for x, c in ((-16, SKY), (0, CRIM), (15, SUN)): v.ell(x, -8, 4, 7.6, 4.6, 4, c, z0=1); v.box(x - 1, -4.6, 3, x + 1, -3, 5, ('petal_white', 3), flat=True)
@prop('steppe_wool', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    """Wool, pressed and roped."""
    for x, y, z in ((-8, -7, 0), (8, -8, 0), (0, -8, 11)):
        for dx in (-3.6, 0, 3.6): v.ell(x + dx, y, z + 6, 4.4, 5, 5.6, ('petal_white', 3), z0=z)
        for dx in (-3, 3): v.box(x + dx - .6, y - 5, z, x + dx + .6, y + 5.4, z + 12, ('leather', 2))
        for i in range(5): v.ball(x - 5 + i * 2.6, y + 3.4, z + 3 + (i * 5 % 7), 1.5, ('petal_white', 4))
@prop('steppe_saddles', foot=(3, 1), room=(0, 0, 0, 0), h=40)
def _(v):
    for x in (-21, 21): v.rod((x, -11, 0), (x, -7, 20), 1.2, OAK); v.rod((x, -3, 0), (x, -7, 20), 1.2, OAK)
    v.rod((-23, -7, 19), (23, -7, 19), 1.4, OAK)
    for x, c, b in ((-12, CRIM, SUN), (2, SKY, ('petal_white', 3)), (15, ('leather', 3), CRIM)): v.box(x - 5, -9, 10, x + 5, -4, 21, c); v.box(x - 5, -4.6, 10, x + 5, -3.4, 12, b); v.ell(x, -6.6, 22, 5, 3.4, 2.4, ('leather', 3)); v.ball(x - 4.4, -6.4, 25, 1.7, ('leather', 2)); v.ball(x + 4.4, -6.4, 24, 1.5, ('leather', 2)); v.rod((x, -3.4, 12), (x, -3, 5), .72, ('leather', 2), shaded=False); v.box(x - 1.6, -3.4, 3, x + 1.6, -2.4, 5, ('iron', 4))
@prop('steppe_fire', room=(1, 1, 0, 0), h=40, light='campfire')
def _(v):
    """A bronze bowl of fire on three legs."""
    for a in (.15, .5, .85): v.rod((math.cos(a * math.pi) * 8, -7 + math.sin(a * math.pi) * 4, 0), (math.cos(a * math.pi) * 4, -7 + math.sin(a * math.pi) * 2, 10), 1.1, ('brass', 2))
    v.ell(0, -7, 15, 8, 5.4, 6, ('brass', 3), z1=15); v.cyl(0, -7, 8.4, 14, 16, ('brass', 4), ry=5.8); v.cyl(0, -7, 6.8, 15, 16.4, ('ember', 2), ry=4.4, glow=True)
    for x, h, r in ((-3.4, 24, 2.4), (0, 31, 3), (3.4, 26, 2.2), (1, 22, 2.4)): v.cone(x, -7, r, 15, h, ('fire', 3), ry=r * .8, glow=True); v.cone(x, -6.4, r * .55, 15, h - 5, ('fire', 5), ry=r * .5, glow=True)
@prop('steppe_sign', room=(1, 1, 0, 0), h=52)
def _(v):
    """A drum skin on a lance, a blimp painted on it, ribbons under."""
    v.cyl(0, -7, 1.6, 0, 44, OAK); v.cone(0, -7, 2, 44, 50, ('steel', 4), r1=.2); v.ycyl(-7, -4, 0, 28, 13, CRIM); v.ycyl(-4, -3, 0, 28, 11, FELT); icon(v, .5, -3, 22, 'big', SKY, CRIM, ('wood', 1), stripe=SUN)
    for i in range(12): a = i / 12. * TAU; v.box(math.cos(a) * 12 - .6, -4, 28 + math.sin(a) * 12 - .6, math.cos(a) * 12 + .8, -2.8, 28 + math.sin(a) * 12 + .8, ('brass', 4), flat=True)
    for x, c in ((-6, SUN), (0, SKY), (6, CRIM)): v.rod((x, -5, 16), (x * 1.2, -5, 6 + abs(x) * .4), .9, c, shaded=False)
    v.tuft(0, -3, 5, ('grass_steppe', 5), seed=3)
@prop('steppe_lamp', room=(1, 1, 0, 0), h=52, light='lantern')
def _(v):
    """A post with a horse's head, a lantern in its teeth."""
    v.cyl(0, -7, 1.7, 0, 34, OAK); v.cyl(0, -7, 2.4, 10, 13, CRIM); v.cyl(0, -7, 2.4, 26, 28, SUN); v.line3([(0, -7, 33), (1, -7, 38), (3, -7, 42)], 2.8, OAK, r2=2.4); v.rod((3, -7, 42), (9, -7, 39), 2.2, OAK, r2=1.5); v.rod((2, -7, 44), (1.4, -7, 47), 1, OAK)
    for i in range(4): v.box(-1.6 + i * .6, -8, 35 + i * 2.6, .6 + i * .6, -6, 38 + i * 2.6, ('leather', 2))
    v.decal(5, -5, 41, ["k"], {'k': INK}); v.rod((9, -7, 38), (9, -7, 35), .72, ('straw', 3), shaded=False); v.lantern(9, -7, 26, 5, 7, ('brass', 3)); v.tuft(-2, -4, 4, ('grass_steppe', 5), seed=5)
@prop('steppe_windbreak', foot=(4, 1), room=(1, 1, 1, 0), h=60)
def _(v):
    """A screen of hides set round against the wind."""
    P = [(math.cos(t) * 31, -4 - math.sin(t) * 19) for t in np.linspace(0, math.pi, 12)]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(P, P[1:])):
        c = [('leather', 3), FELT, ('leather', 2), ('fur_fox', 3), FELTD][i % 5]
        for j in range(12): t = j / 12.; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; h = 32 + 2 * math.cos(t * TAU); v.box(x, y - 1, 1 + (j % 5 == 0), x + 1.6, y + 1, h, c); 
        v.rod((x0, y0 + 1, 0), (x0, y0 + 1, 37), 1.1, OAK)
    v.box(-20, -13, 0, 20, -5, 6, ('leather', 2)); v.ell(-10, -9, 7, 9, 5, 3.4, FELT, z0=5); v.ell(9, -9, 7, 9, 5, 3.4, CRIM, z0=5); v.rod((-31, -3, 0), (-31, -3, 37), 1.2, OAK); v.rod((31, -3, 0), (31, -3, 37), 1.2, OAK)
    for x in (-31, 31): v.ball(x, -3, 38, 1.8, ('brass', 4)); ribbon(v, [(x, -3, 35), (x + 4, -3, 33), (x + 9, -3, 34)], CRIM, 2)
@prop('steppe_ger', foot=(4, 1), room=(1, 1, 2, 0), h=72)
def _(v):
    ger(v, 0, -18, 0, 28, 26, 15, False, 17); f = -1; v.box(-12, f - 4, 0, 12, f, 27, SUN); v.box(-10, f - 5, 0, 10, f + .6, 25, ('wood_dark', 1)); v.box(-10, -5, 0, 10, 1.4, 7, ('leather', 3)); v.box(-11, -5, 7, 11, 2, 9, CRIM); v.box(-11, 1, 7, 11, 2.4, 8, SUN); v.slab([(-12, 27), (12, 27), (15, 36), (-15, 36)], 'y', -2, 0, CRIM); v.ball(-7, 0, 22, 1.6, ('light_warm', 2), glow=True)
@prop('steppe_target', foot=(2, 1), room=(0, 0, 0, 0), h=44)
def _(v):
    for x in (-10, 10): v.rod((x, -3, 0), (x * .5, -9, 34), 1.2, OAK)
    v.rod((0, -14, 0), (0, -9, 32), 1.2, OAK); 
    for r, c, y in ((13, ('wheat', 3), -7), (11, ('petal_white', 3), -4), (8, SKY, -3.4), (5, CRIM, -2.8), (2, SUN, -2.2)): v.ycyl(y - 3 if r == 13 else y - 1, y, 0, 18, r, c)
    for x, z in ((3, 21), (-4, 15), (1, 17)): v.rod((x, -2, z), (x + 3, 3, z + 2), .72, OAKL, shaded=False); v.box(x + 2, 2, z + 1, x + 4, 4, z + 4, ('petal_white', 4))
@prop('steppe_kite', room=(3, 3, 0, 0), h=128, anim=4, fps=3.0, noshade=True)
def _(v, k):
    """A kite in the shape of an eagle, up on its string."""
    ph = k / 4. * TAU; dx, dz = math.sin(ph) * 2.4, math.cos(ph) * 1.8; v.cyl(0, -7, 3.4, 0, 4, ('stone', 3), ry=2.8); v.cyl(0, -7, 1.6, 4, 15, OAK); v.cyl(0, -7, 2.6, 8, 11, ('straw', 3)); cx, cz = 14 + dx, 100 + dz; v.thread([(0 + (cx - 0) * t, -7, 11 + (cz - 15) * t - 5 * 4 * t * (1 - t)) for t in [i / 24. for i in range(25)]], ('straw', 2))
    for s in (-1, 1):
        for i in range(22): u = i / 21.; z = cz + math.sin(u * 2.4 + ph * .5) * 4 * u; h = 12 * (1 - u * .55); c = [CRIM, SUN, ('petal_white', 3), SKY][int(u * 3.99)]; v.box(cx + s * (3 + i) - .5, -7, z - h * .6, cx + s * (3 + i) + .6, -6, z + h * .4, c)
    v.slab([(cx - 4, cz + 6), (cx, cz + 11), (cx + 4, cz + 6), (cx + 3, cz - 8), (cx, cz - 12), (cx - 3, cz - 8)], 'y', -7, -5.4, ('leather', 3)); v.slab([(cx - 2, cz - 10), (cx + 2, cz - 10), (cx + 7, cz - 20), (cx, cz - 17), (cx - 7, cz - 20)], 'y', -7, -5.6, SUN); v.decal(cx, -5, cz + 5, ["w.w", ".y."], {'w': ('petal_white', 4), 'y': ('brass', 4)})
    ribbon(v, [(cx + math.sin(i * .8 - ph) * (1 + i * .4), -7, cz - 18 - i * 3) for i in range(8)], CRIM, 2)
HOOF = '-.-|-.-|.-.'
STEPS_ = [('4.4|.3.', 'grass_steppe'), ('5.|.5', 'grass_steppe'), ('.4|43', 'wheat'), ('5.5|.4.|.3.', 'wheat')]
def trod(g, m, seed=1, k=-.5):
    g.turf(m, 'steppe', k); g.patches(m, 26, seed, .36, .64); w = m & (g.n(16, seed + 1) > .60); g.turf(w, 'path', .5); g.rim(w, 'dirt', 3.5, broken=.45, seed=seed); g.fringe(w, 'steppe', seed + 2, 2, .55)

@makes('steppe', 0)
def _(Y):
    """The herders' ring: a round tent on a wagon to board from, a tall pole of ribbons, carpets laid out over the trampled grass."""
    g = Y.g; X, Yy = g.warp(9, 1); R1 = np.hypot((X - 14) / 142., (Yy + 6) / 86.); R2 = np.hypot((X - 14) / 70., (Yy + 34) / 50.); F = (R1 < 1) & (g.Y < 56); trod(g, F, 2); ring = (R1 > .72) & (R1 < .96) & (g.Y < 34); g.turf(ring, 'path'); g.patches(ring, 18, 3); g.rim(ring, 'dirt', 3, broken=.35); g.fringe(ring, 'steppe', 4, 3, .55); g.strew(ring, [(HOOF, 'dirt')], 60, 5, gap=11)
    way = g.mouth([(8, 70), (8, 40)], 46, 34, 5, 6); g.turf(way, 'path'); g.rim(way, 'dirt', 3, broken=.4); carpet(g, -7, 13, 24, 52, 'cloth_red', 'cloth_navy', 'cloth_yellow', 7); carpet(g, 62, 10, 104, 34, 'cloth_blue', 'cloth_brown', 'petal_white', 8, 'x', 'zigzag'); carpet(g, -92, 16, -48, 40, 'cloth_yellow', 'cloth_red', 'cloth_navy', 9, 'x', 'dots')
    g.strew(F & ~ring & ~way & g.isr('grass_steppe'), STEPS_, 60, 10, gap=12); g.kind('path', ring | way)
    d = Y.model(-64, -64, 112, 16, 90); zb = 12
    for x in (-22, 6, 34, 58): d.wheel(x, -34, 8, 8, OAK, ('wood_dark', 3)); d.wheel(x, -5, 8, 8, OAKL, ('wood_dark', 3), CRIM, 3, 6)
    d.box(-34, -33, 8, 72, -6, 11, ('wood', 2)); d.deck(-36, -35, 74, -5, 13, OAKL, 3, 6, 'x', CRIM); d.box(-36, -5.4, 11, 74, -4, 13, SUN)
    for x in range(-34, 74, 6): d.box(x, -5, 10, x + 3, -3.6, 12, SKY)
    ger(d, -8, -20, 13, 23, 19, 13, True, 14); d.steps(0, 17, -5, 2, 5, 5, OAKL); d.rail((20, -6, 13), (73, -6, 13), 8, CRIM, 9); d.rail((73, -34, 13), (73, -6, 13), 8, CRIM, 9)
    d.sack(30, -26, 13, 4.4, 8, ('straw', 4)); d.sack(38, -28, 13, 4, 7, ('fur_cream', 3)); d.post(72, -8, 13, 46, OAK, 1.3, ('brass', 4)); d.lantern(72, -6, 34, 5, 6, ('brass', 3))
    Y.set_dock(d); Y.moor(58, -36, 'r', -4); Y.nose((126, -92), 2, 'hide'); Y.put('steppe_pole', 126, -10); Y.lamp('lantern', 72, -43); Y.wall((-3, -1), (-2, -1), (3, -1), (4, -1), (-3, -2), (-2, -2), (3, -2), (4, -2))
    Y.put('steppe_awning', -98, 4); Y.put('steppe_wool', 96, 20); Y.put('steppe_saddles', -154, 8); Y.put('steppe_fire', 56, 48); Y.put('steppe_sign', -47, 31); Y.put('steppe_wool', 128, 24, True); Y.put('steppe_lamp', -142, 30, True); Y.smoke('sparks', 56, 22, 1.0)
    Y.who(-98, 5, 'villager_m13', ['Sit, sit. The tea is hot and the blimp is late.', 'We move the ring every spring. The blimp always finds us.'], 'the herder', sit=True); Y.who(38, 18, 'villager_m34', ['The tent goes nowhere, but it has wheels, just in case.', 'Wool for the city. They make hats out of it. Small ones.'], 'the porter')

@makes('steppe', 1)
def _(Y):
    """The cairn: flat stones piled in steps by everybody who ever passed, lines of flags running out from its pole."""
    g = Y.g; cx, cy = 16, -14; F = g.ell(cx, cy + 14, 134, 86, 11, 21, 2.3); trod(g, F, 22); R_ = np.hypot(g.X - cx, (g.Y - cy) * 1.38) + (g.n(24, 23) - .5) * 9; ring = (R_ > 52) & (R_ < 84); g.turf(ring, 'path'); g.patches(ring, 18, 24); g.rim(ring, 'dirt', 3, broken=.3); g.fringe(ring, 'steppe', 25, 3, .55); g.tracks([(cx + math.cos(t) * 68, cy + math.sin(t) * 68 / 1.38) for t in np.linspace(.2, TAU, 34)], '-|-', 8, 6, on=ring)
    way = g.mouth([(124, 68), (92, 46), (50, 24), (10, 13)], 36, 28, 5, 26); g.turf(way, 'path'); g.rim(way, 'dirt', 3, broken=.4); g.patches(way, 16, 27); r = np.random.RandomState(3)
    for i in range(46):                                                          # white stones, laid in a slow spiral
        t = i * .30; q = 92 + i * .72; x, y = cx + math.cos(t) * q, cy + math.sin(t) * q / 1.38
        if (way | ~F)[min(g.h - 1, max(0, int(y - g.y0))), min(g.w - 1, max(0, int(x - g.x0)))]: continue
        g.stamp(x, y, ['.44.|4443|.33.|.--.', '.43|4443|.332|.--', '44|43|--'][i % 3], ['petal_white', 'stone', 'petal_white'][i % 3])
    g.strew(F & ~ring & ~way, STEPS_, 60, 28, gap=12); g.kind('path', ring | way)
    d = Y.model(-112, -96, 144, 48, 130); S = ('stone_warm', 3); q = np.random.RandomState(6)
    def pile(r0, ry0, z0, z1, n):                                                # courses of flat stones
        z = z0
        while z < z1:
            h = min(z1 - z, q.randint(3, 5)); m = int(r0 * 1.25)
            d.cyl(cx, cy, r0 - 1, z, z + h, dk(S), ry=ry0 - 1)
            for i in range(m): a = (i + q.uniform(-.3, .3)) / m * TAU; w = q.uniform(3.4, 5.4); c = [S, ('stone', 3), ('stone_warm', 4), ('stone', 4), dk(S)][q.randint(5)]; x, y = cx + math.cos(a) * (r0 - 2), cy + math.sin(a) * (ry0 - 2); d.ell(x, y, z + h / 2., w, 3.4, h / 2. + .3, c, z0=z)
            z += h
        d.cyl(cx, cy, r0 - 2, z1 - 1, z1, ('stone_warm', 4), ry=ry0 - 2)
        for i in range(int(r0 * .8)): a = q.uniform(0, TAU); e = math.sqrt(q.rand()) * .8; d.ell(cx + math.cos(a) * r0 * e, cy + math.sin(a) * ry0 * e, z1 - .4, q.uniform(2.6, 5), q.uniform(2, 3.4), 1.2, [('stone', 4), ('stone_warm', 4), S][q.randint(3)])
    pile(35, 18, 0, 10, 0); pile(27, 13.6, 10, 20, 1); pile(19, 9.6, 20, 30, 2); d.steps(0, 17, -9, 5, 4, 3, ('stone_warm', 4)); d.cyl(cx + 1, cy - 1, 2, 30, 92, OAK); d.ball(cx + 1, cy - 1, 94, 2.6, ('brass', 4)); d.cyl(cx + 1, cy - 1, 3, 60, 72, SKY); d.cyl(cx + 1, cy - 1, 3.4, 64, 66, ('cloth_blue', 4)); d.cyl(cx + 1, cy - 1, 3, 84, 87, CRIM)
    for i, (x, y, s_) in enumerate(((-92, 30, 5), (-70, -66, 4), (124, 34, 6), (112, -70, 4))):            # the lines of flags
        a = (cx + 1, cy - 1, 88); L = 13; b = (x, y, 2); d.rope(a, b, s_, ('straw', 3), .7, n=16); d.cyl(x, y, 1.4, 0, 5, OAK)
        for j in range(1, L):
            t = j / float(L); px, py, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - s_ * 4 * t * (1 - t); c = [SKY, ('petal_white', 3), CRIM, ('cloth_green', 3), SUN][j % 5]; d.box(px - 2.4, py, pz - 6, px + 2.6, py + 1, pz, c); d.box(px - 2.4, py, pz - 7, px, py + 1, pz - 6, dk(c))
    d.deck(30, -26, 56, -10, 30, OAKL, 3, 5, 'x', CRIM); d.post(54, -11, 0, 28, OAK, 1.6); d.post(54, -24, 0, 28, OAK, 1.6); d.post(54, -11, 30, 54, OAK, 1.2, ('brass', 4)); d.lantern(54, -9, 42, 5, 6, ('brass', 3))
    Y.set_dock(d); Y.moor(80, -46, 'l', 0); Y.nose((17, -106), 1, 'hide'); Y.rope((-60, -49), (164, -34), 5, 'hide'); g.stamp(164, -32, '.3.|.2.|121', 'wood'); Y.lamp('lantern', 54, -54); Y.wall((3, -1), (3, -2), (-2, -1), (-2, -2))
    Y.put('steppe_windbreak', -86, 58); Y.put('steppe_fire', -36, 62); Y.put('steppe_wool', 92, 8); Y.put('steppe_sign', 60, 66); Y.put('steppe_lamp', 130, 44); Y.put('steppe_lamp', -50, -34, True); Y.put('steppe_target', -110, -20); Y.smoke('sparks', -36, 36, 1.0)
    Y.who(-96, 57, 'villager_m22', ['Add a stone before you go. Then you come back.', 'My great-grandfather put down the first one. He says.'], 'the traveler', sit=True); Y.who(46, 18, 'villager_m41', ['Left foot first on the stones. It is only polite.', 'When the flags snap, hold on to your hat and your lunch.'], 'the porter')

@makes('steppe', 2)
def _(Y):
    """The great drum: they beat it to call the blimp down, then climb on it. Kites up, arrows flying, hides on the grass."""
    g = Y.g; cx, cy = 16, -6; F = g.ell(cx, cy + 6, 138, 90, 10, 41, 2.3); trod(g, F, 42, 0.0); r = np.hypot(g.X - cx, (g.Y - cy) * 1.36); a = np.arctan2((g.Y - cy) * 1.36, g.X - cx); rays = 18; sec = np.abs(((a / TAU * rays) % 1) - .5) * 2; sun = F & (r < 108 + 14 * (np.floor(a / TAU * rays).astype(int) % 2)) & (r > 56) & (sec < .5 * (1 - (r - 56) / 90.) + .12); g.turf(sun, 'path', .5); g.rim(sun, 'dirt', 3.5, broken=.3); g.fringe(sun, 'steppe', 43, 2, .45)      # the sun, trodden into the grass
    disc = F & (r + (g.n(16, 44) - .5) * 7 < 56); g.turf(disc, 'path'); g.patches(disc, 18, 45); g.rim(disc, 'dirt', 3, broken=.2); g.fringe(disc, 'steppe', 46, 3, .5); way = g.mouth([(-104, -52), (-62, -22), (-20, 6), (8, 12)], 36, 28, 5, 47); g.turf(way, 'path'); g.rim(way & ~disc & ~sun, 'dirt', 3, broken=.4)
    for i, (x, y, w, h, c) in enumerate(((-58, 44, 22, 13, 'leather'), (72, 46, 20, 12, 'fur_cream'), (112, 10, 20, 12, 'fur_fox'), (6, 62, 21, 12, 'fur_cream'))):       # hides spread out
        m = (g.ell(x, y, w * .72, h * .8, 1.6, 48 + i, 2.6, 9) | g.line([(x - w, y - h * .8), (x - w * .4, y)], 6) | g.line([(x + w, y - h * .8), (x + w * .4, y)], 6) | g.line([(x - w, y + h * .8), (x - w * .4, y)], 6) | g.line([(x + w, y + h * .8), (x + w * .4, y)], 6) | g.line([(x, y - h), (x, y - h * 1.5)], 5)); g.add(shift(m, 1, 1) & ~m, -1.0); g.put(m, c, 3); g.put(m & ~shift(m, 0, 1), c, 4); g.put(m & ~shift(m, 0, -1), c, 1); g.put(m & (np.abs(g.X - x) < 1.2), c, 2); g.add(m & (g.n(8, 52 + i, 1) > .62), .5)
    g.strew(F & ~disc & ~sun & ~way, STEPS_, 50, 56, gap=12); g.kind('path', disc | way)
    d = Y.model(-64, -64, 128, 16, 120); dx, dy, h = 16, -17, 28
    d.cyl(dx, dy, 34, 0, h, ('wood', 3), ry=16.6); d.cyl(dx, dy, 35, 0, 4, CRIM, ry=17.4); d.cyl(dx, dy, 35.4, h - 5, h - 1, CRIM, ry=17.6)
    n = 26
    for i in range(n):                                                           # its lacing
        a0, a1, a2 = (i / n) * math.pi, ((i + .5) / n) * math.pi, ((i + 1) / n) * math.pi; f = lambda t, z: (dx + math.cos(t) * 35, dy + math.sin(t) * 17.4, z); d.rod(f(a0, h - 5), f(a1, 4), .8, ('fur_cream', 3), shaded=False); d.rod(f(a1, 4), f(a2, h - 5), .8, ('fur_cream', 2), shaded=False)
    for i in range(17): t = (i + .5) / 17. * math.pi; d.box(dx + math.cos(t) * 35 - 1, dy + math.sin(t) * 17.2, h - 4, dx + math.cos(t) * 35 + 1, dy + math.sin(t) * 17.2 + 1.4, h - 2, ('brass', 4))
    d.cyl(dx, dy, 34.6, h - 1, h + 1, ('fur_cream', 4), ry=17); sl, (X, Yy, Z) = d._sub(dx - 35, dy - 18, h, dx + 35, dy + 18, h + 1); q = np.hypot((X - dx) / 34.6, (Yy - dy) / 17.); a = np.arctan2((Yy - dy) / 17., (X - dx) / 34.6); d._put(sl, (q < .80) & (q > .72), CRIM, flat=True); d._put(sl, (q < .60 + .10 * (np.floor(a / TAU * 16).astype(int) % 2)) & (q > .34) & (np.abs(((a / TAU * 8) % 1) - .5) < .30), SKY, flat=True); d._put(sl, (q < .28), SUN, flat=True); d._put(sl, (q < .16), CRIM, flat=True)
    d.steps(0, 17, -3, 3, 7, 4, OAKL); d.deck(44, -26, 76, -8, h, OAKL, 3, 5, 'x', CRIM); d.post(73, -10, 0, h - 2, OAK, 1.6); d.post(73, -24, 0, h - 2, OAK, 1.6); d.rail((48, -9, h), (75, -9, h), 8, CRIM, 9)
    for x, z in ((-14, 9), (-18, 9)): d.rod((x, -1, 1), (x + 5, -2, 24), 1.2, OAKL); d.ball(x + 5.4, -2, 26, 3.2, FELT); d.cyl(x + 5.2, -2, 1.7, 21, 23, CRIM)
    d.post(74, -10, h, h + 26, OAK, 1.3, ('brass', 4)); d.lantern(74, -8, h + 14, 5, 6, ('brass', 3))
    Y.set_dock(d); Y.moor(100, -52, 'r', 0); Y.nose((166, -40), 4, 'hide'); Y.put('steppe_lamp', 168, -4, True); Y.lamp('lantern', 74, -53); Y.wall((3, -1), (3, -2), (4, -1), (4, -2), (-2, -1), (-2, -2))
    Y.put('steppe_ger', -92, 14); Y.put('steppe_kite', -34, -62); Y.put('steppe_kite', 128, 62); Y.put('steppe_target', -136, -18); Y.put('steppe_fire', 58, 34); Y.put('steppe_sign', -44, 26); Y.put('steppe_wool', 96, 12); Y.put('steppe_saddles', -58, 72); Y.put('steppe_lamp', -120, 46); Y.smoke('sparks', 58, 8, 1.0)
    Y.who(-92, 16, 'villager_m28', ['One beat for a storm, two for supper, three for the blimp.', "That kite is my grandson's. It has been up since Tuesday."], 'the traveler', sit=True); Y.who(40, 18, 'villager_m02', ['Yes, you walk on the drum. No, you do not jump.', 'They hear it in the desert when the wind is right.'], 'the porter')


# ==================================================================== the Sunscorch
MUDB, MUDL, SAND_, CREAM, TURQ, TERRA = ('sandstone', 3), ('sandstone', 4), ('sandstone', 4), ('cloth_white', 3), ('cloth_teal', 3), ('cloth_orange', 3)
def brickwork(v, x0, y0, z0, x1, y1, z1, col=MUDB, seed=1, course=4, long=9, worn=.12):
    """A block of mud brick: courses ruled on its faces, a brick here and there darker or gone."""
    v.box(x0, y0, z0, x1, y1, z1, col); r = np.random.RandomState(seed); j = 0; z = z0
    while z < z1:
        v.box(x0, y1 - 1, z, x1, y1, z + 1, dk(col)); x = x0 + (j % 2) * long / 2. - long
        while x < x1:
            if x > x0: v.box(x, y1 - 1, z, x + 1, y1, min(z1, z + course), dk(col))
            if r.rand() < worn and x > x0 and x + long < x1: v.box(x + 1, y1 - 1, z + 1, x + long, y1, min(z1, z + course), dk(col) if r.rand() < .6 else lt(col))
            x += long
        z += course; j += 1
def shade_sail(v, A, B, C, cols, sag=5, D=None):
    """A sail stretched between three posts (or four)."""
    P = [A, B, C] + ([D] if D else [])
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    def h(x, y):
        def tri(a, b, c):
            det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]); l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / det; l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / det; l3 = 1 - l1 - l2
            return None if min(l1, l2, l3) < 0 else l1 * a[2] + l2 * b[2] + l3 * c[2] - sag * 27 * l1 * l2 * l3 * .5 - sag * (l1 * l2 + l2 * l3 + l3 * l1) * .8
        q = tri(A, B, C); return q if q is not None or not D else tri(A, C, D)
    v.cloth(h, min(xs), min(ys), max(xs) + 1, max(ys) + 1, cols, 1.6, stripe=7)
@prop('desert_hand', foot=(2, 1), room=(1, 1, 1, 0), h=84)
def _(v):
    """A stone hand, all that shows of something buried here. Its fingers hold the ring."""
    S = ('sandstone', 3); v.ell(0, -8, 0, 19, 11, 7, ('desert', 4), z0=0); v.cyl(0, -9, 9, 2, 20, S, ry=6.4, taper=-.12); v.box(-11, -14, 18, 11, -4, 38, S); v.ell(0, -9, 22, 12, 6.4, 10, S); v.ell(0, -8, 36, 12, 5.4, 6, S)
    for x, h, b in ((-8.6, 58, -2), (-3, 66, -.6), (2.8, 64, .6), (8.4, 56, 2)): v.line3([(x, -9, 36), (x + b * .6, -8, 46), (x + b, -6, h - 5), (x + b * .8, -2, h)], 3.2, S, r2=2.6); v.cyl(x + b * .7, -7, 3.3, 47, 48, dk(S), ry=3)
    v.line3([(10, -8, 26), (17, -6, 33), (18, -5, 42), (15, -3, 47)], 3.4, S, r2=2.8); v.noisy(S, 5, .5, 6); 
    for a, b, c, d in ((-8, 28, 3, 22), (-2, 36, 4, 31), (-10, 12, -4, 6)): v.thread([(a, -3, b), (a * .5 + c * .5, -3, (b + d) / 2. - 1), (c, -3, d)], dk(S, 2))
    v.ycyl(-4, -2, 0, 49, 6.4, ('brass', 4)); v.cutaway(-3.4, -5, 45.6, 3.4, -1, 52.4); v.ell(-12, -2, 0, 8, 4, 4, ('desert', 5), z0=0); v.ell(13, -1, 0, 7, 3, 3, ('desert', 4), z0=0)
@prop('desert_jars', foot=(2, 1), room=(0, 0, 1, 0), h=40)
def _(v):
    def jar(x, y, r, h, c, band): v.ell(x, y, h * .48, r, r * .74, h * .5, c, z0=0); v.cyl(x, y, r * .5, h * .86, h * 1.08, c, ry=r * .36); v.cyl(x, y, r * .66, h * 1.06, h * 1.16, lt(c), ry=r * .46); v.cyl(x, y, r + .3, h * .52, h * .60, band, ry=r * .76); [v.line3([(x + s * r * .5, y, h * 1.0), (x + s * r * 1.05, y, h * .96), (x + s * r * .9, y, h * .74)], .8, c, shaded=False) for s in (-1, 1)]
    jar(-8, -9, 7, 22, ('clay', 3), TURQ); jar(8, -10, 6.4, 18, TERRA, CREAM); jar(0, -4, 5, 12, ('clay', 4), ('cloth_navy', 3)); v.drum(12, -3, 3.4, 0, 6, ('straw', 3)); v.ball(12, -3, 6, 2.6, ('leather', 2))
@prop('desert_spice', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    """Baskets of spice, heaped to a point."""
    for x, y, c, h in ((-9, -9, ('cloth_orange', 3), 9), (1, -10, ('cloth_red', 3), 8), (11, -9, ('cloth_yellow', 3), 9), (-4, -4, ('leaf_autumn', 3), 7), (7, -4, ('leaf', 4), 7)): v.drum(x, y, 5, 0, 6, ('straw', 2)); v.drum(x, y, 5.4, 2, 3.4, ('straw', 3)); v.drum(x, y, 5.6, 5, 6.6, ('straw', 4)); v.cone(x, y, 4.6, 6, 6 + h, c, ry=3)
@prop('desert_dates', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    for x, z in ((-8, 0), (8, 0), (0, 10)):
        v.box(x - 7, -12, z, x + 7, -3, z + 8, ('wood', 2)); 
        for q in (0, 4): v.box(x - 7, -3.6, z + q, x + 7, -2, z + q + 3, OAKL)
        for i in range(9): v.ell(x - 5 + (i % 5) * 2.5, -9 + (i // 5) * 3.4, z + 8.6, 1.6, 1.3, 1.6, ('leather', 2) if i % 3 else ('leather', 3))
    for i in range(5): v.rod((0, -8, 19), (-10 + i * 5, -7 + (i % 2) * 2, 22 - abs(i - 2) * 1.4), .9, ('leaf', 3), r2=.72, shaded=False)
@prop('desert_brazier', room=(1, 1, 0, 0), h=40, light='brazier')
def _(v):
    v.cyl(0, -7, 5.4, 0, 2, ('brass', 2), ry=3.8); v.cyl(0, -7, 1.7, 2, 13, ('brass', 3)); v.ball(0, -7, 8, 2.6, ('brass', 4)); v.ell(0, -7, 19, 7.6, 5.2, 6, ('brass', 3), z1=19); v.cyl(0, -7, 8, 18, 20, ('brass', 4), ry=5.6); v.cyl(0, -7, 6.4, 19, 20.4, ('ember', 2), ry=4.2, glow=True)
    for x, h, r in ((-3.2, 27, 2.2), (0, 33, 2.8), (3.2, 28, 2.1)): v.cone(x, -7, r, 19, h, ('fire', 3), ry=r * .8, glow=True); v.cone(x, -6.4, r * .5, 19, h - 5, ('fire', 5), ry=r * .5, glow=True)
@prop('desert_basin', foot=(3, 1), room=(0, 0, 1, 1), h=36)
def _(v):
    """A tiled basin with a small jet of water in the middle."""
    v.slab([(-22, -9), (-15, -17), (15, -17), (22, -9), (22, -5), (15, 2), (-15, 2), (-22, -5)], 'z', 0, 7, CREAM); v.slab([(-19, -9), (-13, -15), (13, -15), (19, -9), (19, -6), (13, -.6), (-13, -.6), (-19, -6)], 'z', 6, 8, ('water_teal', 5)); v.cyl(0, -8, 5, 6, 12, CREAM, ry=3.4); v.cyl(0, -8, 6.6, 12, 14, TURQ, ry=4.4); v.cyl(0, -8, 5.4, 13, 14.4, ('water_teal', 6), ry=3.4)
    for s in (-1, 0, 1): v.line3([(0, -8, 14), (s * 2, -7, 22), (s * 4.6, -6, 14)], .8, ('water_teal', 7), shaded=False)
    for i, x in enumerate(range(-14, 15, 7)): v.decal(x, 2, 1, [".t.", "tot", ".t."], {'t': TURQ, 'o': TERRA})
@prop('desert_pavilion', foot=(4, 1), room=(1, 1, 1, 0), h=80, light='lamp', lit=(0, -8, 35), far=.8)
def _(v):
    """An alcove of mud brick, arched, cool inside."""
    brickwork(v, -30, -24, 0, 30, -1, 52, MUDB, 4); v.cutaway(-19, -18, 0, 19, 2, 30); arch = [(-19, 0), (19, 0), (19, 30), (15, 38), (8, 43), (0, 45), (-8, 43), (-15, 38), (-19, 30)]
    g = v._sub(-20, -18, 28, 20, 0, 46); sl, (X, Y, Z) = g; m = (np.hypot(X / 19., (Z - 28) / 17.) < 1) & (Y > -17); v.m[sl][m] = -1; v.box(-19, -20, 0, 19, -17, 46, ('cloth_teal', 1)); 
    for i in range(5): v.decal(-14 + i * 7, -17, 24, [".c.", "coc", ".c."], {'c': ('cloth_teal', 3), 'o': SUN})
    for t in np.linspace(0, math.pi, 22): v.box(math.cos(t) * 20.4 - 1.4, -2, 28 + math.sin(t) * 18.4 - 1.4, math.cos(t) * 20.4 + 1.4, .4, 28 + math.sin(t) * 18.4 + 1.4, CREAM if int(t * 7) % 2 else TURQ)
    for x in (-21, 18.6): v.box(x, -2, 0, x + 2.4, .4, 28, CREAM)
    for x in range(-30, 30, 10): v.box(x, -24, 52, x + 6, -1, 57, MUDB)
    v.box(-18, -13, 0, 18, -3, 8, MUDL); v.box(-18, -13, 8, 18, -2, 10, TERRA); 
    for x, c in ((-11, SUN), (0, CRIM), (11, TURQ)): v.ell(x, -8, 12, 5.4, 3.4, 3, c, z0=10)
    v.box(-30, -24, 46, 30, 0, 48, MUDL); v.rod((0, -8, 45), (0, -8, 40), .72, ('brass', 3), shaded=False); v.lantern(0, -8, 32, 5, 7, ('brass', 3))
@prop('desert_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    """A slab of mud brick, a blimp set in it in blue tile."""
    brickwork(v, -14, -10, 0, 14, -4, 12, MUDB, 7); v.box(-13, -10, 12, 13, -4, 32, CREAM); v.box(-13, -5, 12, 13, -3.6, 14, TURQ); v.box(-13, -5, 30, 13, -3.6, 32, TURQ); v.box(-14, -11, 32, 14, -3, 35, MUDL); v.slab([(-14, 35), (14, 35), (8, 40), (-8, 40)], 'y', -11, -4, MUDB); icon(v, .5, -4, 16, 'big', ('cloth_blue', 3), ('cloth_teal', 3), ('leather', 1), stripe=SUN); v.ell(-10, -2, 0, 7, 3, 3, ('desert', 5), z0=0); v.ell(10, -2, 0, 5, 2.4, 2, ('desert', 4), z0=0)
@prop('desert_lamp', room=(1, 1, 0, 0), h=52, light='lamp')
def _(v):
    """A pierced brass lamp on a chain."""
    v.cyl(0, -7, 1.7, 0, 38, ('wood_dark', 3)); v.cyl(0, -7, 3, 0, 3, MUDL); v.line3([(0, -7, 37), (4, -7, 41), (9, -7, 40)], 1.2, ('brass', 3)); v.thread([(9, -7, 39), (9, -7, 34)], ('brass', 2)); v.cone(9, -7, 3.4, 31, 35, ('brass', 4), ry=2.6, r1=.6); v.cyl(9, -7, 3.6, 25, 31, ('light_warm', 2), glow=True, ry=2.8); v.ell(9, -7, 25, 3.4, 2.6, 3, ('brass', 3))
    for x in (6, 8.6, 11): v.box(x, -5, 25, x + .8, -3.6, 31, ('brass', 2))
    for z in (12, 14, 26): v.cyl(0, -7, 2.3, z, z + 1.4, TERRA if z != 14 else TURQ)
@prop('desert_fallen', foot=(4, 1), room=(1, 1, 1, 0), h=64)
def _(v):
    """The top of the obelisk where it fell, a cloth stretched from it for shade."""
    S = ('sandstone', 3); v.slab([(-36, 0), (20, 0), (20, 22), (-36, 26)], 'y', -26, -12, S); v.slab([(20, 0), (20, 22), (36, 9)], 'y', -26, -12, ('gold', 3)); 
    for x in range(-30, 18, 12): v.box(x, -12.6, 5, x + 7, -11.4, 20, dk(S)); v.box(x + 1, -12, 6, x + 6, -11, 19, ('sandstone', 2))
    v.ell(-24, -12, 0, 16, 6, 6, ('desert', 4), z0=0); v.ell(26, -11, 0, 14, 5, 5, ('desert', 5), z0=0)
    for x in (-20, 17): v.post(x, 0, 0, 42, ('wood_dark', 3), 1.2, ('brass', 4))
    v.cloth(lambda x, y: 25 + (y + 24) * .70 - 2 * math.sin((x + 24) / 44. * math.pi), -24, -24, 21, 1, [TERRA, CREAM], 1.6, stripe=6); v.box(-14, -9, 0, 12, -2, 6, ('leather', 3)); v.box(-15, -10, 6, 13, -1, 8, CRIM); v.ell(-7, -6, 9, 5, 3, 2.6, SUN, z0=8)
@prop('desert_column', room=(0, 0, 1, 0), h=72)
def _(v): S = ('sandstone', 4); v.box(-8, -14, 0, 8, -1, 4, dk(S)); v.cyl(0, -7.5, 6.4, 4, 44, S, ry=5); [v.rod((math.cos(a) * 6.2, -7.5 + math.sin(a) * 4.8, 5), (math.cos(a) * 6.2, -7.5 + math.sin(a) * 4.8, 40), .72, dk(S), shaded=False) for a in np.linspace(.12, .88, 6) * math.pi]; v.cyl(0, -7.5, 7.2, 4, 7, S, ry=5.6); v.cyl(0, -7.5, 7, 22, 23, dk(S), ry=5.4); v.slab([(-7, 40), (-3, 50), (2, 45), (5, 47), (7, 40)], 'y', -12, -4, S); v.ell(-5, -2, 0, 7, 3, 3, ('desert', 5), z0=0)
@prop('desert_drums', foot=(3, 1), room=(0, 0, 0, 0), h=36)
def _(v):
    """What fell off the columns."""
    S = ('sandstone', 4); v.ycyl(-12, -3, -12, 7, 7.4, S); v.ycyl(-3, -2, -12, 7, 5.6, lt(S)); v.ycyl(-2, -1.6, -12, 7, 1.6, dk(S, 2)); v.cyl(6, -7, 7, 0, 9, S, ry=5); v.box(0, -12, 9, 13, -2, 12, dk(S)); v.box(1, -12, 12, 12, -3, 13, S); v.ell(19, -4, 0, 5, 3, 4, dk(S), z0=0); v.ell(-4, -1, 0, 9, 3, 3, ('desert', 5), z0=0)
@prop('desert_cat', room=(0, 0, 1, 0), h=48)
def _(v):
    """A stone cat on a block. Somebody still puts milk out for it."""
    S = ('basalt', 4); v.box(-7, -13, 0, 7, -1, 8, ('sandstone', 3), seam=('z', 4)); v.ell(0, -8, 14, 5, 4.6, 8, S); v.box(-4, -5, 8, -1, -2, 19, S); v.box(1, -5, 8, 4, -2, 19, S); v.ball(0, -6, 26, 4.4, S); 
    for s in (-1, 1): v.slab([(s * 4, 28), (s * 1, 29), (s * 3.4, 34)], 'y', -7, -5, S); v.box(s * 2 - .6, -3, 26, s * 2 + .6, -1.6, 27, ('gold', 5), flat=True)
    v.cyl(0, -6, 4.4, 20, 22, ('gold', 4), ry=3.6); v.drum(5, -1.6, 2.4, 8, 9.6, CREAM)
@prop('desert_tent', foot=(4, 1), room=(1, 1, 1, 0), h=72)
def _(v):
    """A striped cloth from the wall to two poles, rugs, a water pipe nobody is using."""
    for x in (-28, 28): v.post(x, -2, 0, 42, ('wood_dark', 3), 1.4, ('brass', 4))
    v.cloth(lambda x, y: 50 - (y + 26) * .30 - 2.4 * math.sin((x + 32) / 64. * math.pi), -32, -25, 32, 1, [TURQ, CREAM], 2, stripe=8); brickwork(v, -31, -26, 0, 31, -23, 46, MUDB, 9)
    for x in range(-32, 32): z = 42 - 2.4 * math.sin((x + 32) / 64. * math.pi); v.box(x, 0, z - 4 - (x // 4) % 2, x + 1, 1.4, z, TURQ if ((x + 32) // 8) % 2 == 0 else CREAM)
    v.box(-23, -13, 0, 23, 0, 1, CRIM); v.box(-23, -2, 0, 23, 0, 1.4, SUN)
    for x, c in ((-15, TERRA), (-1, SUN), (12, TURQ)): v.ell(x, -8, 4, 7, 4.4, 4, c, z0=1)
    v.cyl(21, -9, 2.4, 1, 6, ('cloth_blue', 3), ry=2); v.cyl(21, -9, 1, 6, 16, ('brass', 4)); v.ball(21, -9, 17, 1.8, ('brass', 3))
@prop('desert_trough', foot=(3, 1), room=(0, 0, 0, 0), h=28)
def _(v): v.box(-22, -12, 0, 22, -2, 9, ('sandstone', 3), seam=('x', 11)); v.cutaway(-19, -10, 6, 19, -4, 10); v.box(-19, -10, 5, 19, -4, 7, ('water_teal', 5)); v.box(-10, -8, 6.4, -2, -7, 7.4, ('water_teal', 7), flat=True); v.box(4, -6, 6.4, 13, -5, 7.4, ('water_teal', 7), flat=True); v.box(-23, -13, 8, 23, -11, 10, ('sandstone', 4)); v.box(-23, -3, 8, 23, -1, 10, ('sandstone', 4))
DUST = [('5.|.5', 'desert'), ('.3|33', 'sandstone'), ('4.4|.4.', 'desert'), ('.4.|434|.2.', 'sandstone')]
def dunes(g, m, seed=1, k=0.0): g.turf(m, 'desert', k); g.ripples(m, seed, 12, (-.5, .5), 3, .48, .12); g.patches(m, 34, seed + 1, .36, .66)
def drift(g, m, seed=1):
    """Sand blown over a floor: it thins out at its edge."""
    g.turf(m, 'desert', .5); g.ripples(m, seed, 9, (-.5, .5), 2, .4, .16); e = g.edge(m, 0, -1) | g.edge(m, -1, 0); g.add(e, -.5); g.add(shift(m, 0, 1) & ~m, -.5); s_ = grow(m, 4) & ~m & (g.n(4, seed + 5, 1) > .62); g.turf(s_, 'desert')

@makes('desert', 0)
def _(Y):
    """The terrace: mud brick in two steps, sails for shade, a floor of tile going under the sand, and a stone hand to tie up to."""
    g = Y.g; F = g.ell(20, 8, 142, 88, 12, 1, 2.3); dunes(g, F, 2); cx, cy = 10, 34; X, Yy = g.X - cx, g.Y - cy; fl = g.rect(-86, -4, 106, 76, 3) & (g.n(26, 3) + (1 - np.hypot(X / 104., Yy / 52.)) * .9 > .46)
    t = 8; ii, jj = np.floor(X / t).astype(int), np.floor(Yy / t).astype(int); fx, fy = X - ii * t, Yy - jj * t; g.put(fl, 'sandstone', 4); chk = (ii + jj) % 2 == 0; g.put(fl & chk, 'cloth_white', 2); tone = np.array([[rnd(i, j, 3) for i in range(80)] for j in range(80)])[(jj + 40) % 80, (ii + 40) % 80]; g.add(fl & (tone > .72), -.5); g.add(fl & (tone < .16), .5)
    r = np.hypot(X, Yy); a = np.arctan2(Yy, X); st = np.abs(((a / TAU * 8) % 1) - .5) * 2                      # the star in the middle of the floor
    star = fl & (r < 17 + 19 * (1 - st) ** 1.0); g.put(fl & (r < 42), 'cloth_teal', 2); g.put(fl & (r < 42) & (r > 39), 'cloth_white', 3); g.put(fl & (r < 39) & (np.floor(a / TAU * 48).astype(int) % 2 == 0) & (r > 35.5), 'cloth_orange', 3); g.put(star, 'cloth_white', 3); g.put(fl & (r < 12 + 16 * (1 - st)), 'cloth_orange', 3); g.put(fl & (r < 10), 'cloth_navy', 3); g.put(fl & (r < 6 + 1.6 * (np.floor(a / TAU * 16).astype(int) % 2)), 'cloth_yellow', 3); g.put(fl & (r < 2.6), 'cloth_orange', 3)
    grid = fl & ((fx < 1) | (fy < 1)); g.add(grid, -1.0); g.add(fl & ~grid & ((fx < 2) | (fy < 2)) & ~((fx > 7) | (fy > 7)), .5); lost = fl & (tone > .93); g.put(lost, 'desert', 3); g.add(lost & (fy < 3), -.5); g.rim(fl, 'sandstone', 2, broken=.1)
    dr = fl & ((g.n(24, 5) > .60) | (np.hypot(X / 92., Yy / 44.) + (g.n(18, 6) - .5) * .5 > 1)); drift(g, dr, 7); g.kind('tile', fl & ~dr); g.strew(F & ~fl, DUST, 50, 8, gap=14); way = g.mouth([(-130, 26), (-70, 14), (-24, 12)], 36, 22, 5, 9) & ~fl; g.turf(way, 'path', .5); g.rim(way, 'dirt', 3.5, broken=.4); g.kind('path', way)
    d = Y.model(-64, -80, 128, 16, 130); z1, z2 = 10, 26
    brickwork(d, -30, -54, 0, 82, -3, z1, MUDB, 11); d.box(-31, -55, z1 - 2, 83, -2, z1, MUDL); brickwork(d, 14, -54, z1, 82, -20, z2, MUDB, 12); d.box(13, -55, z2 - 2, 83, -19, z2, MUDL); 
    for x in range(-28, 82, 8): d.box(x, -53, z1 - 1, x + 7, -4, z1, MUDL if (x // 8) % 2 else CREAM) if x < 12 else None
    d.steps(0, 17, -4, 2, 5, 4, MUDL); d.stair_x(-6, -36, -22, 5, 3.4, 4, MUDL, 1, z1); 
    for i, x in enumerate(range(20, 80, 12)): d.decal(x, -19, z1 + 5, ["..t..", ".tot.", "tooot", ".tot.", "..t.."], {'t': TURQ, 'o': (TERRA, SUN)[i % 2]})
    for x, y, z, h in ((-27, -50, z1, 62), (18, -50, z2, 52), (79, -51, z2, 50), (79, -22, z2, 40), (-27, -7, z1, 46), (36, -8, z1, 48)): d.rod((x, y, z), (x, y, z + h), 1.5, ('wood_dark', 3)); d.ball(x, y, z + h + 1, 1.8, ('brass', 4))
    shade_sail(d, (-27, -50, z1 + 60), (18, -50, z2 + 50), (-27, -7, z1 + 44), [TERRA, TERRA, SUN], 6); shade_sail(d, (18, -50, z2 + 50), (36, -8, z1 + 46), (-27, -7, z1 + 38), [CREAM, CREAM, ('cloth_white', 2)], 6)
    for x, c in ((28, CRIM), (40, SUN)): d.ell(x, -28, z2 + 2, 6, 4, 3, c, z0=z2)
    d.drum(72, -44, 4, z2, z2 + 9, ('clay', 3)); d.drum(72, -44, 4.4, z2 + 8, z2 + 10, ('clay', 4)); d.drum(64, -48, 3.4, z2, z2 + 7, TERRA); d.rod((79, -22, z2 + 38), (74, -20, z2 + 38), 1, ('brass', 3), shaded=False); d.lantern(73, -20, z2 + 27, 5, 7, ('brass', 3)); d.box(-29, -52, z1, -16, -40, z1 + 8, MUDB); d.ell(-22, -46, z1 + 9, 6, 4, 3, TURQ, z0=z1 + 8)
    Y.set_dock(d); Y.moor(92, -70, 'r', -10); Y.nose((158, -61), 5, 'gilt'); Y.put('desert_hand', 158, -10); Y.lamp('lamp', 73, -51); Y.wall((-2, -1), (-2, -2), (-2, -3), (3, -1), (3, -2), (4, -1), (4, -2), (-1, -3), (0, -3), (1, -3), (2, -3), (3, -3), (4, -3))
    Y.put('wagon', 152, 64); Y.put('desert_pavilion', -66, -18); Y.put('desert_jars', 100, 4); Y.put('desert_spice', 68, 6); Y.put('desert_dates', 130, 14); Y.put('desert_basin', -74, 60); Y.put('desert_brazier', -30, 42); Y.put('desert_brazier', 62, 64); Y.put('desert_sign', -140, 22); Y.put('desert_lamp', 102, 60, True)
    Y.who(-70, -16, 'villager_m18', ['Shade is worth more than gold out here. This is free.', 'They say the rest of him is still down there. Lying on his back.'], 'the traveler', sit=True); Y.who(40, 20, 'villager_m24', ['Hold the rail. The bricks are older than they look.', 'Cinnamon goes in the front. The whole blimp smells wonderful.'], 'the porter')

@makes('desert', 1)
def _(Y):
    """The broken obelisk: its foot is the landing, its gilded top lies in the sand, and a spring keeps two palms alive."""
    g = Y.g; F = g.ell(6, 2, 144, 88, 12, 21, 2.3); dunes(g, F, 22); P = g.ell(-88, -58, 34, 20, 5, 23, 2.2); gr = grow(P, 13) & (g.n(12, 24) > .34) | grow(P, 8); g.turf(gr & F, 'meadow'); g.rim(gr & F, 'grass_meadow', 2, broken=.2); pave = g.poly([(118, -10), (96, 34), (44, 46), (-30, 44), (-54, 20), (-40, -6), (60, -14), (100, -28)], 8, 25)
    g.stones(pave, g.grid(pave, 27, 19, 26, .5, .3, 2, 5.0), 'sandstone', 4, 27, (-.5, 0, 0, .5), ('desert', 2.5), gap=.22, share=.5, crack=.35); dr = pave & (g.n(20, 28) > .60); drift(g, dr, 29); g.kind('tile', pave & ~dr)
    w = g.tiles(P, .5); g.wet(P, edge=4); g.kind('meadow', gr & F & ~P); g.strew(gr & g.isr('grass_meadow'), [('4.4.|.33.', 'leaf'), ('.a.|aba|.2.', 'leaf', 'petal_red'), ('.4..|43.4|.33.', 'reed')], 26, 30, gap=8); g.strew(F & ~pave & g.isr('desert'), DUST, 60, 31, gap=14)
    d = Y.model(-64, -80, 128, 16, 140); S, SL = ('sandstone', 3), ('sandstone', 4); cx, cy = 14, -20
    for x0, y0, x1, y1, z0, z1 in ((-22, -44, 50, 0, 0, 8), (-12, -38, 40, -7, 8, 16), (-4, -33, 32, -12, 16, 24)): d.box(x0, y0, z0, x1, y1, z1, S, seam=('x', 18)); d.box(x0 - .6, y0, z1 - 2, x1 + .6, y1 + .6, z1, SL)
    d.steps(1, 17, -13, 4, 6, 4, SL)
    for z in range(24, 90):
        k = (z - 24) / 66.; w_ = 11.4 - 3.0 * k; dd = 7.6 - 2 * k; x1 = cx + w_ - max(0, z - 74) * 1.35; 
        if x1 > cx - w_: d.box(cx - w_, cy - dd, z, x1, cy + dd, z + 1, S)
    d.thread([(cx - 5, cy + 6.8, 28), (cx - 4.4, cy + 6, 66)], dk(S)); d.thread([(cx + 5, cy + 6.8, 28), (cx + 4.4, cy + 6, 66)], dk(S)); d.decal(cx, cy + 7, 47, [".ggg.", "ggggg", "ggggg", ".ggg."], {'g': ('gold', 3)})
    for z in (40, 54, 68): k = (z - 24) / 66.; w_ = 11.6 - 3.0 * k; dd = 7.8 - 2 * k; d.box(cx - w_, cy - dd, z, cx + w_, cy + dd + .6, z + 1.4, dk(S))
    for i in range(4): k = 52 / 66.; d.box(cx - 10, cy - 7, 71 + i * 2, cx + (9 if 71 + i * 2 < 75 else 4), cy + 7.6, 72.4 + i * 2, ('straw', 3) if i % 2 else ('straw', 4))
    d.noisy(S, 6, .4, 7); d.deck(28, -36, 76, -14, 24, ('wood_dark', 4), 3, 5, 'x', ('wood_dark', 3)); 
    for x in (60, 73): d.post(x, -16, 0, 22, ('wood_dark', 3), 1.7); d.post(x, -34, 0, 22, ('wood_dark', 3), 1.7)
    d.rail((36, -14.6, 24), (75, -14.6, 24), 8, ('wood_dark', 3), 9); d.post(74, -16, 24, 50, ('wood_dark', 3), 1.3, ('brass', 4)); d.lantern(74, -14, 38, 5, 7, ('brass', 3)); d.ell(-20, -2, 0, 15, 5, 5, ('desert', 5), z0=0); d.ell(46, -2, 0, 13, 4, 4, ('desert', 4), z0=0); d.barrel(66, -30, 24, 4, 8, OAKL, ('brass', 3))
    Y.set_dock(d); Y.moor(98, -52, 'l', 4); Y.nose((22, -93), 2, 'gilt'); Y.rope((-60, -49), (180, -34), 5, 'gilt'); g.stamp(180, -32, '.3.|.2.|121', 'wood'); Y.lamp('lamp', 74, -57); Y.wall((-2, -1), (-2, -2), (3, -1), (3, -2), (4, -1), (4, -2), (-1, -3), (0, -3), (1, -3), (2, -3))
    Y.put('desert_fallen', -86, 44); Y.put('tree_palm1', -122, -34); Y.put('tree_palm0', -52, -66); Y.put('desert_trough', -78, -14); Y.put('desert_jars', 98, -8); Y.put('desert_dates', 78, 6); Y.put('desert_spice', 90, 48); Y.put('desert_sign', 62, 66); Y.put('desert_brazier', -32, 28); Y.put('desert_brazier', 122, 46)
    Y.who(-90, 45, 'villager_m36', ['It fell the day after they finished it. That is the story, anyway.', 'The spring is sweet. The camels think so, too.'], 'the traveler', sit=True); Y.who(42, 18, 'villager_m20', ['Four big steps, then the planks. Easy.', 'If the sand starts singing, we leave early.'], 'the porter')

@makes('desert', 2)
def _(Y):
    """The gate with no temple: two columns and a beam at the top of a stair, and the blimp waiting right behind it."""
    g = Y.g; F = g.ell(18, 10, 142, 90, 12, 41, 2.3); dunes(g, F, 42); court = g.rect(-92, -52, 126, 78, 2) & (g.n(30, 43) + (1 - np.hypot((g.X - 17) / 118., (g.Y - 13) / 72.)) * .8 > .44); t = 14; ii, jj = np.floor((g.X - 17) / t).astype(int), np.floor((g.Y - 6) / t).astype(int); fx, fy = g.X - 17 - ii * t, g.Y - 6 - jj * t; tone = np.array([[rnd(i, j, 8) for i in range(60)] for j in range(60)])[(jj + 30) % 60, (ii + 30) % 60]
    g.put(court, 'sandstone', 4); g.add(court & (tone > .66), -.5); g.add(court & (tone < .2), .5); edge = court & ((ii == -7) | (ii == 6) | (jj == 4)); g.put(edge, 'cloth_teal', 2); g.put(edge & (np.hypot(fx - 7, fy - 7) < 4.6), 'cloth_white', 3); g.put(edge & (np.hypot(fx - 7, fy - 7) < 2.4), 'cloth_orange', 3); aisle = court & (np.abs(g.X - 17) < 14) & (g.Y > 0); g.put(aisle, 'cloth_white', 2); g.put(aisle & (np.abs(np.abs(g.X - 17) - 11) < 1.2), 'cloth_teal', 3)
    ln = court & ((fx < 1) | (fy < 1)) & ~aisle; g.add(ln, -1.5); g.add(court & ~aisle & ~ln & ((fx < 2) | (fy < 2)), .5); g.put(aisle & (fy < 1), 'cloth_white', 1); gone = court & (tone > .91); g.put(gone, 'desert', 3); g.add(gone & (fy < 4), -.5); r = np.random.RandomState(6)
    for i in range(9): g.crack(court, r.uniform(-80, 110), r.uniform(-30, 70), r.uniform(0, TAU), r.uniform(20, 44), 44 + i, d=-1.5)
    dr = court & ((g.n(22, 45) > .61) | (np.hypot((g.X - 17) / 106., (g.Y - 13) / 62.) + (g.n(18, 46) - .5) * .5 > 1)) & ~(np.hypot(g.X - 12, (g.Y - 14) * 1.4) < 26); drift(g, dr, 47); g.rim(court & ~dr, 'sandstone', 2, broken=.3); g.kind('tile', court & ~dr); g.strew(F & ~court, DUST, 44, 48, gap=14); way = g.mouth([(-100, 94), (-60, 58), (-24, 26)], 34, 20, 5, 49) & ~court; g.turf(way, 'path', .5); g.rim(way, 'dirt', 3.5, broken=.4); g.kind('path', way)
    d = Y.model(-64, -80, 128, 16, 140); S, SL = ('sandstone', 3), ('sandstone', 4); z = 20
    for i in range(5): d.box(-26 + i * 1.6, -50, i * 4, 60 - i * 1.6, -2 - i * 5, i * 4 + 4, S, seam=('x', 17, i * 8)); d.box(-26 + i * 1.6, -50, i * 4 + 3, 60 - i * 1.6, -2 - i * 5, i * 4 + 4, SL)
    def column(x, y, z0, h, broken=0):
        d.box(x - 9, y - 7, z0, x + 9, y + 7, z0 + 4, S); d.cyl(x, y, 7.4, z0 + 4, z0 + 7, SL, ry=5.8); d.cyl(x, y, 6.6, z0 + 7, z0 + h, SL, ry=5.2, taper=.10)
        for a in np.linspace(.10, .90, 7) * math.pi: d.rod((x + math.cos(a) * 6.5, y + math.sin(a) * 5.1, z0 + 8), (x + math.cos(a) * 6, y + math.sin(a) * 4.7, z0 + h - 2), .72, S, shaded=False)
        for q in range(z0 + 24, z0 + h - 4, 18): d.cyl(x, y, 6.8, q, q + 1, S, ry=5.4)
        if broken: d.slab([(x - 7, z0 + h - 1), (x - 3, z0 + h + 9), (x + 1, z0 + h + 3), (x + 5, z0 + h + 6), (x + 7, z0 + h - 1)], 'y', y - 4, y + 5, SL)
        else:
            for q in range(9): d.cyl(x, y, 6.6 + q * .55, z0 + h + q, z0 + h + q + 1, TURQ if q % 3 else SUN, ry=5.2 + q * .4)
            d.box(x - 12, y - 8, z0 + h + 9, x + 12, y + 8, z0 + h + 12, SL)
    column(-10, -36, z, 62); column(44, -36, z, 62); zt = z + 62 + 12; d.box(-24, -45, zt, 58, -28, zt + 11, S, seam=('x', 27)); d.box(-26, -46, zt + 11, 60, -27, zt + 14, SL); d.slab([(46, zt + 14), (58, zt + 14), (60, zt), (52, zt + 5)], 'y', -29, -27.6, dk(S))
    d.decal(17, -27, zt + 1, ["g.....................g", "gg......ggggggg......gg", "ggggg..gg.ooo.gg..ggggg", "..ggggggg.ooo.ggggggg..", "....ggggg.ooo.ggggg....", "........ggggggg........", ".........g...g........."], {'g': ('gold', 3), 'o': TERRA}); 
    for x in range(-20, 58, 11): d.box(x, -28, zt + 11.6, x + 5, -26.6, zt + 13, TURQ, flat=True)
    d.noisy(S, 9, .4, 7); d.rod((-10, -29, z + 50), (-10, -26, z + 50), 1, ('brass', 3)); d.lantern(-10, -26, z + 38, 5, 7, ('brass', 3)); d.rod((44, -29, z + 50), (44, -26, z + 50), 1, ('brass', 3)); d.lantern(44, -26, z + 38, 5, 7, ('brass', 3)); d.ell(-26, -4, 0, 13, 5, 6, ('desert', 5), z0=0); d.ell(60, -4, 0, 14, 5, 5, ('desert', 4), z0=0)
    Y.set_dock(d); Y.moor(16, -60, 'r', -36); Y.nose((104, -84), 5, 'gilt'); Y.rope((-57, -49), (-66, -82), 4, 'gilt'); Y.lamp('lamp', -10, -68); Y.lamp('lamp', 44, -68); Y.wall((-2, -1), (-2, -2), (3, -1), (3, -2), (-1, -3), (0, -3), (1, -3), (2, -3))
    Y.put('desert_column', -66, -30); Y.put('desert_column', 104, -34); Y.put('desert_drums', -124, 46); Y.put('desert_cat', -40, 10); Y.put('desert_cat', 74, 10, True); Y.put('desert_tent', 114, 44); Y.put('desert_jars', 98, 78); Y.put('desert_spice', 128, 72); Y.put('desert_sign', -34, 82); Y.put('desert_brazier', -46, 36); Y.put('desert_lamp', 156, 46, True); Y.put('desert_dates', 60, 74)
    Y.who(106, 45, 'villager_m39', ['A gate with nothing behind it. Then the blimp comes, and there is something.', 'I left milk for the cat. It was gone in the morning. It is stone, you know.'], 'the traveler', sit=True); Y.who(44, 20, 'villager_m10', ['Up the steps and through the gate. It feels grand every time.', 'Wipe your boots. Sand gets into everything on board.'], 'the porter')


# ==================================================================== the Bone Barrens
BONE, BONED, CLOAK, RUSTY = ('fur_cream', 3), ('fur_cream', 2), ('cloth_purple', 2), ('rust', 3)
def rib(v, x0, y, x1, z1, r=3.4, lean=0.0, way=1, z0=0, col=BONE):
    """A great rib: out of the ground at x0, out a little farther, then over to (x1, z1), thinner toward its end."""
    n = 14; w = abs(x1 - x0); P = []
    for i in range(n + 1): t = i / n; a = t * math.pi / 2; P.append((x0 + way * (w * (1 - math.cos(a)) - 9 * math.sin(t * math.pi) * (1 - t)), y + lean * t, z0 + (z1 - z0) * math.sin(a)))
    v.line3(P, r, col, r2=r * .5)
def candle(v, x, y, z, h=5, col=('petal_white', 3)): v.cyl(x, y, 1.2, z, z + h, col, ry=1); v.cyl(x, y, .8, z + h, z + h + 2.6, ('fire', 5), glow=True, ry=.7)
def bigskull(v, x, y, z, r, horns=None, col=BONE):
    """A skull that looks right at you."""
    v.ell(x, y, z + r * 1.05, r, r * .74, r * .80, col); v.box(x - r * .52, y - r * .1, z, x + r * .52, y + r * .62, z + r * .62, col); f = y + r * .60
    v.decal(x, f, z + r * .10, {5: ["kk.kk", "kk.kk", "..k..", "w.w.w"], 7: [".kk.kk.", "kkk.kkk", ".kk.kk.", "...k...", ".w.w.w."]}.get(7 if r > 6 else 5), {'k': ('wood_dark', 0), 'w': dk(col, 2)})
    if horns:
        for s_ in (-1, 1): v.line3([(x + s_ * r * .7, y, z + r * 1.5), (x + s_ * r * 1.5, y, z + r * 1.7), (x + s_ * r * 1.9, y, z + r * 2.5)], r * .24, horns, r2=.7)
@prop('barrens_skull', foot=(4, 1), room=(2, 2, 1, 0), h=88, light='torch', lit=(0, -3, 16), far=.7)
def _(v):
    """The skull of something that could have swallowed a wagon. There is a bench in it now."""
    g = v._sub(-34, -26, 0, 34, 0, 62); sl, (X, Y, Z) = g; m = ((X / 31.) ** 2 + ((Y + 13) / 13.) ** 2 + ((Z - 34) / 25.) ** 2 <= 1) & (Z > 16); nr = (X / 31., (Y + 13) / 13., (Z - 34) / 25.); v._put(sl, m, BONE, nrm=nr); w = 21 - (Z < 6) * 2; m = (np.abs(X) < w) & (np.abs(Y + 11) < 9) & (Z < 26); v._put(sl, m, BONED, nrm=(X / 40., X * 0 + .8, X * 0 + .3)); v.noisy(BONE, 4, .4, 8)
    v.cutaway(-14, -14, 0, 14, 2, 22); v.box(-14, -16, 0, 14, -13, 23, ('wood_dark', 1)); v.box(-13, -10, 0, 13, -2, 7, ('wood_dark', 3)); v.box(-14, -11, 7, 14, -1, 9, ('cloth_red', 2), seam=('x', 9))
    for i in range(7): x = -12.6 + i * 4.2; h = (4, 6, 5)[i % 3]; v.slab([(x - 1.7, 23), (x + 1.7, 23), (x + .2, 23 - h)], 'y', -3.4, -1.4, ('petal_white', 3))
    e = ["..kkkkkk..", ".kkkkkkkk.", "kkkkkkkkkk", "kkkkkkkkk.", ".kkkkkkk..", "..kkkk...."]; v.decal(-12, -1, 33, e, {'k': ('wood_dark', 0)}); v.decal(12, -1, 33, e, {'k': ('wood_dark', 0)}, True); v.decal(0, -1, 26, ["..kk..", ".kkkk.", "kk..kk"], {'k': ('wood_dark', 1)}); v.decal(-11, -1, 35, ["ff", "ff"], {'f': ('fire', 4)}); v.decal(13, -1, 35, ["ff", "ff"], {'f': ('fire', 4)})
    for s_ in (-1, 1): v.line3([(s_ * 24, -13, 50), (s_ * 38, -12, 54), (s_ * 45, -11, 66), (s_ * 42, -10, 78)], 5, BONED, r2=1.2); candle(v, s_ * 17, -3, 26, 5)
    v.thread([(4, -4, 57), (2, -2, 50), (6, -1, 46), (4, 0, 42)], dk(BONE, 2)); v.ell(-22, -3, 0, 9, 4, 4, ('barrens', 4), z0=0); v.ell(24, -2, 0, 7, 3, 3, ('barrens', 3), z0=0)
@prop('barrens_cart', foot=(3, 1), room=(1, 1, 0, 0), h=40)
def _(v):
    """A handcart of bones for the fertilizer mill."""
    v.wheel(-10, -3, 7, 7, ('wood_dark', 3), ('iron', 2)); v.wheel(12, -3, 7, 7, ('wood_dark', 3), ('iron', 2)); v.box(-19, -14, 8, 19, -4, 11, ('wood_dark', 3)); 
    for x in range(-18, 20, 6): v.rod((x, -4, 10), (x - .6, -3.4, 20), .9, ('wood_dark', 3), shaded=False)
    v.rod((-19, -3.6, 19), (19, -3.6, 19), 1, ('wood_dark', 4)); r = np.random.RandomState(4)
    for i in range(13): x, a = r.uniform(-14, 14), r.uniform(-.7, .7); y, z = r.uniform(-12, -6), 13 + r.uniform(0, 9); v.bone((x - 6 * math.cos(a), y, z - 3 * math.sin(a)), (x + 6 * math.cos(a), y, z + 3 * math.sin(a)), .9, BONE if i % 3 else BONED)
    v.skull(-6, -8, 20, 3.4, BONE); v.skull(8, -9, 19, 3, BONED, ('fur_cream', 2)); v.rod((19, -5, 10), (30, -4, 14), 1, ('wood_dark', 3)); v.rod((19, -13, 10), (30, -12, 14), 1, ('wood_dark', 3))
@prop('barrens_urns', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    for x, y, r, h, c in ((-9, -9, 6, 17, ('slate', 3)), (3, -10, 5.4, 14, ('clay', 2)), (11, -6, 4.4, 11, ('slate', 2)), (-2, -4, 4.4, 10, ('basalt', 3))): v.ell(x, y, h * .46, r, r * .72, h * .48, c, z0=0); v.cyl(x, y, r * .55, h * .8, h, c, ry=r * .4); v.cyl(x, y, r * .8, h, h + 1.6, lt(c), ry=r * .56); v.ball(x, y, h + 3, 1.4, lt(c)); v.cyl(x, y, r + .3, h * .42, h * .5, BONE, ry=r * .74)
@prop('barrens_candles', room=(0, 0, 0, 0), h=28, light='candle')
def _(v):
    """Skulls in a heap, the wax of a hundred candles over them."""
    bigskull(v, -3, -9, 0, 4.4); bigskull(v, 4, -8, 0, 4); bigskull(v, 0, -8, 7, 4.2); candle(v, -4, -8, 8, 5); candle(v, 5, -8, 7, 4); candle(v, 0, -8, 14, 6); candle(v, -7, -3, 0, 4); candle(v, 7, -3, 0, 3)
    for x, z in ((-2, 13), (2, 12), (-5, 7)): v.box(x, -4.6, z - 3, x + 1, -3.6, z, ('petal_white', 3))
@prop('barrens_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    """A shoulder blade on a thigh bone, a blimp scratched into it."""
    v.bone((0, -7, 0), (0, -7, 18), 1.8, BONED, 3.4); v.slab([(-13, 32), (-8, 38), (6, 38), (14, 30), (10, 20), (2, 14), (-4, 15), (-11, 22)], 'y', -7, -4, BONE); v.slab([(-13, 32), (-11, 22), (-4, 15), (2, 14), (3, 15.4), (-3, 16.6), (-9.6, 23), (-11.4, 32)], 'y', -4.6, -3.6, BONED); icon(v, 1, -4, 21, 'big', RUSTY, ('leather', 2), ('wood_dark', 1), stripe=('leaf_autumn', 4)); v.rod((-3, -4, 15), (3, -4, 18), .8, ('leather', 2), shaded=False); v.rod((3, -4, 15), (-3, -4, 18), .8, ('leather', 2), shaded=False)
@prop('barrens_lamp', room=(1, 1, 0, 0), h=56, light='candle', far=1.8)
def _(v):
    """A rib in the ground, a horned skull hung from it with a candle inside."""
    v.line3([(-5, -7, 0), (-7, -7, 14), (-5, -7, 30), (1, -7, 40), (8, -7, 43)], 2.4, BONE, r2=1.1); v.thread([(8, -7, 42), (8, -7, 37)], ('iron', 3)); bigskull(v, 8, -7, 24, 5.4, BONED); v.box(5.6, -3.6, 28, 7.2, -2.6, 30, ('fire', 5), glow=True); v.decal(8, -3, 28, ["ff.ff", "gf.fg"], {'f': ('fire', 5), 'g': ('fire', 3)}); v.ell(-5, -4, 0, 6, 3, 3, ('barrens', 4), z0=0)
@prop('barrens_pillar', room=(1, 1, 1, 0), h=108)
def _(v):
    """A grave pillar, leaning, a ring let into it."""
    S = ('basalt', 3); 
    for z in range(0, 88): k = z / 88.; w = 8.6 - 2.6 * k; x = -4 + 9 * k; v.box(x - w, -13, z, x + w, -2.6 - 2 * k, z + 1, S if z % 22 else dk(S))
    v.slab([(-1.4, 88), (11, 88), (8, 97), (3, 97)], 'y', -13, -5, lt(S)); v.noisy(S, 7, .5, 7); bigskull(v, 3.4, -4.6, 68, 4.6); v.box(-2, -3.4, 40, 4, -1.6, 46, ('iron', 3)); v.ycyl(-3, -1, 1, 37, 4, ('iron', 4)); v.cutaway(-.8, -4, 35, 2.8, 0, 39); v.thread([(-7, -3, 20), (-3, -3, 28), (-5, -3, 34), (-1, -3, 50)], ('basalt', 1)); v.ell(-6, -4, 0, 13, 6, 5, ('barrens', 4), z0=0)
@prop('barrens_chapel', foot=(4, 1), room=(1, 1, 1, 0), h=84, light='candle', lit=(-25, -8, 9), far=1.3)
def _(v):
    """What is left of a chapel wall, with one pew."""
    S = ('basalt', 3); top = lambda x: 58 - abs(x + 6) * .5 + 5 * math.sin(x * .5) - (16 if x > 18 else 0)
    for x in range(-30, 30): v.box(x, -20, 0, x + 1, -13, top(x), S)
    for z in range(5, 60, 6):
        for x in range(-30, 30): 
            if z < top(x): v.box(x, -13.6, z, x + 1, -12.6, z + 1, dk(S))
        for x in range(-30 + (z // 6 % 2) * 6, 30, 12): 
            if z < top(x): v.box(x, -13.6, z, x + 1, -12.6, min(z + 6, top(x)), dk(S))
    g = v._sub(-11, -21, 18, 11, -11, 52); sl, (X, Y, Z) = g; m = np.where(Z < 34, np.abs(X) < 10, np.hypot(X / 10., (Z - 34) / 15.) < 1); v.m[sl][m] = -1; v.box(-10, -21, 18, 10, -19, 50, ('cloth_purple', 1)); 
    for a in range(-9, 10, 6): v.box(a, -19, 18, a + 1, -17.6, 48 - abs(a) * .7, ('iron', 2))
    for i, (a, b, c) in enumerate(((-6, 24, ('petal_red', 3)), (0, 28, ('petal_yellow', 3)), (5, 24, ('petal_blue', 3)), (-5, 36, ('petal_violet', 3)), (4, 38, ('petal_red', 3)))): v.box(a - 2, -19, b, a + 3, -18.4, b + 7, c)
    v.box(-20, -10, 0, 20, -8, 17, ('wood_dark', 3)); v.box(-20, -9, 6, 20, -1, 8, ('wood_dark', 4), seam=('y', 4)); v.box(-20, -9, 0, -18, -2, 6, ('wood_dark', 3)); v.box(18, -9, 0, 20, -2, 6, ('wood_dark', 3)); candle(v, -24, -9, 0, 7); candle(v, -27, -7, 0, 5); candle(v, 25, -8, 0, 6)
    v.box(20, -12, 0, 27, -6, 6, S); v.box(24, -5, 0, 30, -1, 4, dk(S))
@prop('barrens_raven', room=(0, 0, 0, 0), h=36)
def _(v):
    S = ('basalt', 3); v.slab([(-7, 0), (7, 0), (7, 13), (4, 17), (-4, 17), (-7, 13)], 'y', -9, -4, S); v.decal(0, -3, 5, ["..s..", ".sss.", "sssss", ".s.s."], {'s': dk(S, 2)}); v.ell(1, -7, 22, 4, 2.6, 3.4, ('cloth_black', 3)); v.ball(-2.4, -7, 26, 2.6, ('cloth_black', 3)); v.rod((-4, -6, 26), (-7.4, -6, 25), .9, ('iron', 3), r2=.72); v.slab([(4, 22), (9, 18), (8, 21)], 'y', -8, -6, ('cloth_black', 2)); v.decal(-3, -5, 26, ["r"], {'r': ('petal_red', 4)}); v.ell(-3, -3, 0, 7, 3, 2.4, ('barrens', 4), z0=0)
@prop('barrens_digtent', foot=(4, 1), room=(1, 1, 1, 0), h=72, light='lamp', lit=(0, -4, 35), far=.8)
def _(v):
    """A digger's tent, its front tied open: a table of finds, a stool."""
    C_ = ('cloth_brown', 4); 
    for x in range(-30, 31): z = 50 - abs(x) * 1.10; v.box(x, -26, max(0, z - 2), x + 1, -1, z, C_ if (abs(x) // 10) % 2 == 0 else ('cloth_white', 2))
    v.slab([(-28, 0), (28, 0), (28, 17), (0, 47), (-28, 17)], 'y', -26, -24, ('leather', 1)); v.box(-30, -26, 0, -28, -1, 19, C_); v.box(28, -26, 0, 30, -1, 19, C_); v.post(0, -2, 0, 52, ('wood', 3), 1.3); v.rod((0, -27, 50), (0, 0, 50), 1.1, ('wood', 3))
    v.slab([(-28, 0), (-20, 0), (-24, 22), (-28, 18)], 'y', -2, 0, C_); v.slab([(28, 0), (20, 0), (24, 22), (28, 18)], 'y', -2, 0, C_); v.box(4, -15, 8, 22, -5, 10, OAKL); v.box(5, -14, 0, 7, -12, 8, OAK); v.box(19, -7, 0, 21, -5, 8, OAK); v.skull(9, -10, 10, 3, BONE); v.bone((13, -9, 11), (20, -8, 11), .9, BONE); v.box(-20, -11, 6, -3, -3, 8, OAKL); v.box(-19, -10, 0, -17, -4, 6, OAK); v.box(-6, -10, 0, -4, -4, 6, OAK); v.lantern(0, -4, 32, 4, 6)
@prop('barrens_finds', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    """Crates of straw, something very old in each."""
    v.crate(-15, -12, 0, 14, 10, 9); v.crate(1, -13, 0, 14, 10, 9, ('wood', 4), ('wood', 2))
    for i in range(9): v.rod((-14 + i * 1.5, -5 - (i % 3) * 2, 9), (-15 + i * 1.6, -4, 11 + i % 2), .72, ('straw', 4), shaded=False); v.rod((2 + i * 1.4, -5 - (i % 3) * 2, 9), (1.4 + i * 1.6, -4, 11 + i % 2), .72, ('straw', 3), shaded=False)
    v.ell(-8, -8, 12, 5, 3.4, 4.4, BONE); v.decal(-8, -4, 11, ["kk.kk", "..k.."], {'k': ('wood_dark', 1)}); g = v._sub(3, -11, 9, 14, -5, 21); sl, (X, Y, Z) = g; d = np.hypot(X - 8, Z - 15); a = np.arctan2(Z - 15, X - 8); v._put(sl, (d < 5.4) & (np.abs(Y + 8) < 2), ('stone_warm', 3)); v._put(sl, (d < 5.4) & (np.abs(Y + 8) < 2) & ((d - a * 2.4 / TAU) % 2.4 < .9), ('stone_warm', 1))
GRIT = [('.4.|343|.1.', 'barrens'), ('5.|.4', 'barrens'), ('44|3.', 'fur_cream'), ('.3|33', 'barrens')]
def waste(g, m, seed=1, k=0.0): g.turf(m, 'barrens', k); g.patches(m, 30, seed, .36, .66)
def bones(g, m, n, seed=1): g.strew(m, [('4....4|.4334.|4....3', 'fur_cream'), ('44...|.343.|...33', 'fur_cream'), ('.44.|4..3|.33.', 'fur_cream'), ('4.4|343|.3.', 'fur_cream'), ('.444.|4k4k4|.444.|.3.3.', 'fur_cream')], n, seed, gap=22)

@makes('barrens', 0)
def _(Y):
    """The ribs: the blimp rides at rest inside a chest as wide as a hall. The spine makes the steps."""
    g = Y.g; F = g.ell(16, 0, 146, 90, 12, 1, 2.3); waste(g, F, 2); dst = g.ell(16, 4, 92, 56, 10, 3); g.turf(dst, 'path', .5); g.patches(dst, 20, 4); g.rim(dst, 'dirt', 3, broken=.35); r = np.random.RandomState(4)
    pts = [(104, 74), (70, 52), (40, 32), (10, 16)]; D, T, Q = g.along(pts); L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); k = np.floor(T / 11.).astype(int); f = T - k * 11                  # the tail: bone after bone set in the ground, the way in
    w = 11 - 4.5 * (1 - T / L); vb = (D < w * .62) & (f > 1) & (f < 9.4) & (T > 2) & (T < L - 2); wing = (D < w) & (f > 3.4) & (f < 7) & (T > 2) & (T < L - 2); m = vb | wing; g.add(shift(m, 1, 2) & ~m, -1.0); g.put(m, 'fur_cream', 3); g.put(m & (f < 3.4), 'fur_cream', 4); g.put(m & (f > 7.6), 'fur_cream', 2); g.put(m & ~shift(m, 0, -1), 'fur_cream', 1); g.put(vb & (D < 1.6) & (f > 3) & (f < 8), 'fur_cream', 2)
    for i in range(7): g.crack(F & ~dst, r.uniform(-110, 130), r.uniform(-60, 80), r.uniform(0, TAU), r.uniform(26, 52), 10 + i, d=-1.5)
    g.strew(F, GRIT, 70, 5, gap=12); bones(g, F & ~grow(m, 6), 12, 6); g.kind('path', dst)
    Bk = Y.model(-80, -96, 128, 16, 150); d = Y.model(-80, -96, 128, 16, 150)
    for y, k_ in ((-70, .93), (-48, 1.0)):                                       # the far ribs, behind the blimp
        rib(Bk, 24 - 76 * k_, y, 22, 116 * k_, 4, 0, 1, 0, BONED); rib(Bk, 24 + 76 * k_, y, 26, 116 * k_, 4, 0, -1, 0, BONED); Bk.ell(24, y, 116 * k_, 7, 5, 5, BONED); Bk.slab([(20, 116 * k_), (28, 116 * k_), (24, 116 * k_ + 12)], 'y', y - 2, y + 2, BONED)
    for y, k_ in ((-26, 1.0), (-5, .95)):
        rib(d, 24 - 78 * k_, y, 22, 120 * k_, 4.6, 0, 1); rib(d, 24 + 78 * k_, y, 26, 120 * k_, 4.6, 0, -1); d.ell(24, y, 120 * k_, 8, 5.4, 6, BONE); d.slab([(19, 120 * k_ + 2), (29, 120 * k_ + 2), (24, 120 * k_ + 15)], 'y', y - 2, y + 2.4, lt(BONE))
        for s_ in (-1, 1): d.ell(24 + s_ * 78 * k_, y, 0, 12, 6, 6, ('barrens', 4), z0=0)
    z = 14; d.deck(-10, -34, 60, -10, z, BONED, 3, 8, 'x', BONED)
    for x in range(-8, 60, 9): d.ell(x + 4, -11, z - 1, 4.6, 3.4, 3.6, BONE)
    for x in (-8, 24, 56): d.bone((x, -13, 0), (x, -13, z - 2), 2.2, BONED, 4)
    for i in range(3): zz = 4.6 * (i + 1); y = -1 - i * 4; d.ell(8.5, y - 1, zz - 2.4, 10 - i * .6, 3.6, 3, BONE); d.ell(8.5, y - 1, zz - .6, 6, 2.6, 1.4, lt(BONE)); d.box(-2, y - 3, 0, 19, y, zz - 3, BONED) if i else None
    for x in (-8, 58): d.bone((x, -12, z), (x, -12, z + 13), 1.3, BONE, 2.6)
    d.rope((-8, -12, z + 11), (0, -11, z + 9), 1, ('leather', 3), .8); d.rope((18, -11, z + 9), (58, -12, z + 11), 4, ('leather', 3), .8); d.bone((0, -11, z), (0, -11, z + 11), 1.1, BONE, 2.2); d.bone((18, -11, z), (18, -11, z + 11), 1.1, BONE, 2.2); bigskull(d, 58, -11, z + 13, 4.6); d.decal(58, -8, z + 17, ["f...f"], {'f': ('fire', 5)}); candle(d, 58, -11, z + 21, 4); bigskull(d, -8, -11, z + 13, 4.6); candle(d, -8, -11, z + 21, 4)
    Y.set_dock(d); Y.set_back(Bk); Y.moor(30, -40, 'r', -14); Y.rope((40, -66), (92, -104), 3, 'hide'); Y.rope((-40, -66), (-32, -110), 3, 'hide'); Y.lamp('candle', 58, -49); Y.lamp('candle', -8, -49); Y.wall((-5, -1), (-4, -1), (5, -1), (6, -1), (-5, -2), (-4, -2), (5, -2), (6, -2))
    Y.put('barrens_skull', -106, 58); Y.put('barrens_cart', 156, 34); Y.put('barrens_urns', -76, 22); Y.put('barrens_candles', -40, 26); Y.put('barrens_candles', 92, 74); Y.put('barrens_sign', 68, 84); Y.put('barrens_lamp', -46, 74, True); Y.put('barrens_lamp', 140, -22); Y.put('barrens_finds', -100, -8)
    Y.who(-106, 60, 'villager_m31', ['It has all its teeth. I counted, to pass the time.', 'No, it is not going to close. I asked the same thing.'], 'the traveler', sit=True); Y.who(44, 18, 'villager_m45', ['Everybody ducks going under. Nobody has ever hit their head.', 'Bones for the garden, two crowns a cart. Roses love them.'], 'the porter')

@makes('barrens', 1)
def _(Y):
    """The crypt: a tomb with its roof long gone makes the stage, two leaning grave pillars hold the chains."""
    g = Y.g; F = g.ell(14, 6, 138, 86, 12, 21, 2.3); waste(g, F, 22, -.5); pl = g.poly([(-62, -20), (-40, -44), (76, -44), (92, -10), (88, 36), (50, 54), (-20, 56), (-58, 34)], 7, 23)
    g.stones(pl, g.grid(pl, 22, 16, 24, .3, .25, 1, 6.0), 'basalt', 3.5, 25, (-.5, 0, 0, .5), ('barrens', 1.5), gap=.18, share=.45, crack=.4); lost = pl & (g.n(16, 26) > .66); g.turf(lost, 'barrens'); g.rim(lost, 'barrens', 2, broken=.4); g.kind('tile', pl & ~lost); r = np.random.RandomState(7)
    for i, (x, y) in enumerate(((-96, 30), (-100, 62), (104, -30), (116, 40), (90, 66), (-82, -30))):       # graves sunk into the clay
        m = g.rect(x - 8, y - 13, x + 8, y + 13, 3, 1, 27 + i); g.add(shift(m, 1, 2) & ~m, -1.0); g.put(m, 'basalt', 3 + (i % 2) * .5); g.put(g.edge(m, 0, 1) | g.edge(m, 1, 0), 'basalt', 4.5); g.put(g.edge(m, 0, -1) | g.edge(m, -1, 0), 'basalt', 1.5); q = g.rect(x - 5, y - 10, x + 5, y + 10, 2); g.rim(q, 'basalt', 2); g.stamp(x, y + 2, ['.444.|44444|4k4k4|.444.|.4.4.', '..4..|.444.|44444|..4..|..4..'][i % 2].replace('k', '1'), 'fur_cream' if i % 2 == 0 else 'basalt'); g.crack(m, x - 6, y - 8, .8, 22, 33 + i, d=-1.5, lit=0)
    way = g.mouth([(116, 66), (86, 46), (46, 26), (12, 13)], 36, 24, 5, 34); g.turf(way & ~pl, 'path', -.5); g.rim(way & ~pl, 'dirt', 2.5, broken=.4); g.strew(F, GRIT, 50, 35, gap=14); bones(g, F & ~pl, 7, 36); g.kind('path', way & ~pl)
    d = Y.model(-64, -80, 128, 16, 90); S, SL = ('basalt', 3), ('basalt', 4); z = 20
    d.box(-20, -44, 0, 56, -4, z, S)
    for q in range(5, z, 6): d.box(-20, -5, q, 56, -3.4, q + 1, dk(S))
    for x in range(-12, 56, 11): d.box(x, -5, 0, x + 1, -3.4, z, dk(S)) if not 0 <= x < 18 else None
    d.box(-22, -46, z - 3, 58, -2, z, SL); d.steps(0, 17, -8, 4, 5, 4, SL)
    for x in (24, 42): g0 = d._sub(x - 6, -5, 2, x + 6, -2, 16); sl, (X, Yy, Z) = g0; m = np.where(Z < 9, np.abs(X - x) < 5, np.hypot((X - x) / 5., (Z - 9) / 6.) < 1); d._put(sl, m & (Yy > -4), ('wood_dark', 1)); [d.box(x + q, -3.4, 3, x + q + 1, -2, 14, ('iron', 3)) for q in (-3, 0, 3)]
    for x in range(-18, 57, 6): 
        if not -1 < x < 18: d.rod((x, -5, z), (x, -5, z + 11), .8, ('iron', 2), shaded=False); d.cone(x, -5, 1.4, z + 11, z + 14, ('iron', 3), r1=.3)
    for a, b in ((-20, -2), (19, 56)): d.box(a, -5.6, z + 8, b, -4.4, z + 9.4, ('iron', 2)); d.box(a, -5.6, z + 3, b, -4.4, z + 4, ('iron', 2))
    for x, h in ((-17, 26), (53, 16)): d.box(x - 5, -42, z, x + 5, -34, z + h, S); d.slab([(x - 5, z + h), (x - 2, z + h + 6), (x + 2, z + h + 2), (x + 5, z + h)], 'y', -42, -34, S)
    d.cyl(-9, -30, 5, z, z + 3, SL, ry=3.6); candle(d, -9, -30, z + 3, 7); candle(d, -5, -28, z, 5); candle(d, 46, -30, z, 6); candle(d, 50, -28, z, 4); bigskull(d, 1, -7, z, 4.4); bigskull(d, 17, -7, z, 4.4); candle(d, 1, -7, z + 8, 4); candle(d, 17, -7, z + 8, 4); d.noisy(S, 5, .5, 8)
    Y.set_dock(d); Y.moor(34, -62, 'l', -30); Y.put('barrens_pillar', -52, -14); Y.put('barrens_pillar', 118, -10, True); Y.nose((-52, -50), 5, 'chain'); Y.rope((-60, -49), (117, -50), 5, 'chain'); Y.lamp('candle', 1, -38, .8); Y.lamp('candle', 17, -38, .8); Y.lamp('candle', -8, -62, .8); Y.lamp('candle', 48, -58, .8); Y.wall((-2, -1), (-2, -2), (3, -1), (3, -2), (-1, -3), (0, -3), (1, -3), (2, -3), (-2, -3), (3, -3))
    Y.put('barrens_chapel', -84, 26); Y.put('barrens_raven', -34, 30); Y.put('barrens_raven', 100, 14, True); Y.put('barrens_candles', 60, 46); Y.put('barrens_urns', 76, 4); Y.put('barrens_lamp', -28, 66, True); Y.put('barrens_lamp', 134, 46); Y.put('barrens_sign', 92, 80)
    Y.who(-84, 28, 'villager_m48', ['Whoever they were, they built good benches.', 'The ravens say something every time it lands. Always the same word.'], 'the traveler', sit=True); Y.who(44, 18, 'villager_m07', ['Do not lean on the pillars. I know they look solid.', 'Urns are packed in straw. Please do not ask what is in them.'], 'the porter')

@makes('barrens', 2)
def _(Y):
    """The dig: a stage over the pit where they are taking a sea beast out of the rock, a crane, crates of straw."""
    g = Y.g; F = g.ell(10, 10, 142, 88, 12, 41, 2.3); waste(g, F, 42); yd = g.poly([(-70, -28), (-20, -44), (60, -40), (96, -6), (70, 50), (0, 58), (-70, 44)], 9, 43); g.turf(yd, 'path', .5); g.patches(yd, 22, 44); g.rim(yd, 'dirt', 3, broken=.35)
    pit = g.ell(112, 30, 44, 34, 6, 45, 2.3); ln = [0, 5, 11]                       # the pit, three steps down
    for i, q in enumerate(ln): m = shrink(pit, q) if q else pit; g.turf(m, 'barrens', -.5 - i * .5); g.rim(m, 'barrens', 5 - i, 'tl', broken=.1); lip = m & ~shift(m, 0, 4); g.put(lip, 'barrens', 2 - i * .5); g.put(m & ~shift(m, 0, 5) & ~lip, 'barrens', 1)
    fl = shrink(pit, 13); x0, y0 = 112, 34; q = np.hypot(g.X - x0, (g.Y - y0) * 1.05); a = np.arctan2(g.Y - y0, g.X - x0); sp = (q - a * 6.6 / TAU) % 6.6; am = (q < 19) & fl; g.put(am, 'stone_warm', 3); g.put(am & (sp < 1.6), 'stone_warm', 1); g.put(am & (sp >= 1.6) & (sp < 3.2), 'stone_warm', 4); g.put(am & (sp > 2) & (np.floor(a / TAU * (10 + np.floor(q / 6.6) * 8)) % 2 == 0) & (sp < 6), 'stone_warm', 2); g.put(g.edge(am, 0, -1), 'stone_warm', 0); g.r[am & (g.n(9, 46) > .74)] = ID['barrens']
    fx, fy = -74, 66; X, Yy = g.X - fx, g.Y - fy + 4 * np.sin((g.X - fx) / 22.)                    # and the backbone of a long fish, still in the ground
    bed = g.ell(fx, fy, 52, 17, 4, 47, 2.4); g.turf(bed, 'barrens', -1.0); g.rim(bed, 'barrens', 2, broken=.2); sp = bed & (np.abs(Yy) < 2.2) & (np.abs(X) < 44); g.put(sp, 'fur_cream', 3); g.put(sp & (np.floor(X / 3.).astype(int) % 2 == 0), 'fur_cream', 2); rb = bed & (np.abs(Yy) < 11 * np.sqrt(np.clip(1 - (X / 40.) ** 2, 0, 1))) & (np.floor((X + np.abs(Yy) * .5) / 1.5).astype(int) % 4 == 0) & (X > -34) & (X < 28); g.put(rb & ~sp, 'fur_cream', 3); hd = bed & (((X + 40) / 9.) ** 2 + (Yy / 7.) ** 2 < 1); g.put(hd, 'fur_cream', 3); g.put(hd & (np.hypot(X + 42, Yy + 1) < 2), 'wood_dark', 1); tl = bed & (X > 34) & (np.abs(Yy) < (X - 32) * .8) & (np.floor(Yy / 2.).astype(int) % 2 == 0); g.put(tl, 'fur_cream', 2)
    for x, y in ((-122, 50), (-26, 50), (-122, 84), (-24, 84)): g.stamp(x, y, '.3.|.2.|121', 'wood')
    for a_, b_ in (((-122, 46), (-26, 46)), ((-122, 80), (-24, 80)), ((-122, 46), (-122, 80)), ((-26, 46), (-24, 80))): s_ = g.line([a_, b_], 1.0); g.add(shift(s_, 0, 1) & ~s_, -1.0); g.put(s_, 'straw', 3); g.put(s_ & (g.n(5, 60, 1) > .62), 'straw', 2)
    pl = g.line([(84, 8), (58, 14), (30, 16)], 11); planking(g, pl, 48, 'y'); g.strew(F & ~pit & ~bed, GRIT, 60, 49, gap=13); bones(g, F & ~pit & ~bed & ~yd, 6, 50); g.kind('path', yd | pl)
    d = Y.model(-64, -80, 160, 32, 130); z = 32; W_ = ('wood_dark', 3); WL = ('wood_dark', 4)
    for x in (-12, 20, 52, 80):
        for y in (-5, -32): d.post(x, y, 0, z - 3, W_, 1.9)
    d.rod((-12, -4, 4), (20, -4, z - 5), 1.1, W_, shaded=False); d.rod((52, -4, 4), (20, -4, z - 5), 1.1, W_, shaded=False); d.rod((80, -4, 4), (52, -4, z - 5), 1.1, W_, shaded=False); d.deck(-15, -35, 84, -3, z, WL, 3, 6, 'x', W_); d.ladder(8, 1, 0, z + 4, W_, 11, 4); d.rail((-14, -4, z), (0, -4, z), 9, W_, 7); d.rail((17, -4, z), (50, -4, z), 9, W_, 8)
    d.post(66, -20, z, z + 44, W_, 2.4); d.rod((66, -20, z + 42), (112, -4, z + 54), 2.0, WL); d.rod((66, -20, z + 20), (92, -11, z + 47), 1.2, W_); d.rod((66, -20, z + 43), (48, -24, z + 34), 1.4, W_); d.box(42, -29, z + 26, 53, -20, z + 36, ('stone', 3)); d.ycyl(-5, -1, 112, z + 52, 3.4, ('iron', 3)); d.rope((112, -2, z + 50), (112, 6, 42), 0, ('straw', 3), .8, n=2)
    d.wheel(66, -12, z + 14, 11, W_, WL, ('iron', 3), 2, 6); d.xcyl(60, 73, -16, z + 14, 3.6, ('straw', 3)); d.rope((66, -16, z + 17), (66, -19, z + 42), 0, ('straw', 3), .8, n=2)
    d.box(100, 0, 34, 124, 14, 36, WL); d.rod((102, 2, 36), (112, 6, 43), .8, ('straw', 3), shaded=False); d.rod((122, 2, 36), (112, 6, 43), .8, ('straw', 3), shaded=False); bigskull(d, 112, 7, 36, 7.4, BONED)
    d.crate(-10, -28, z, 11, 9, 9); d.barrel(6, -26, z, 4.4, 9, W_, ('iron', 3)); d.post(-13, -5, z, z + 26, W_, 1.3); d.rod((-13, -5, z + 25), (-19, -4, z + 25), .9, W_, shaded=False); d.lantern(-19, -4, z + 14, 5, 6)
    Y.set_dock(d); Y.moor(28, -72, 'r', -30); Y.nose((111, -92), 3); Y.rope((-60, -49), (-94, -40), 6); Y.put('barrens_lamp', -98, -8, True); Y.lamp('lantern', -19, -51); Y.wall((-2, -1), (3, -1), (3, -2), (4, -1), (4, -2), *[(x, y) for x in range(5, 9) for y in (1, 2, 3)], (6, 0), (7, 0), (9, 2))
    Y.put('barrens_digtent', -66, 14); Y.put('barrens_finds', 34, 66); Y.put('barrens_finds', 58, 74, True); Y.put('barrens_cart', 14, 92); Y.put('barrens_urns', -116, 26); Y.put('barrens_sign', -28, -48); Y.put('barrens_lamp', -10, 52)
    Y.who(-76, 15, 'villager_m42', ['This was all sea once. That one was the size of a barn.', 'Brush, do not dig. Brush. How many times.'], 'the digger', sit=True); Y.who(42, 16, 'villager_m25', ['Up the ladder. The crane does the heavy ones, not you.', 'That skull is going to the city. It has its own seat.'], 'the porter')
