"""1.18.0: the landing yards of the Greenmeadow, the Elderwood and the Harvest Fields (see art280_yards.py)."""
from art280_yards import *

HAY, STRAW, OAK, OAKL = ('wheat', 3), ('straw', 3), ('wood', 3), ('wood_light', 3)

def bale(v, x0, y0, z0, x1, y1, z1, col=HAY, twine=('leather', 2), seed=1):
    """A bale of hay, two strings round it, a few ends sticking out."""
    v.box(x0, y0, z0, x1, y1, z1, col); w = x1 - x0; d = y1 - y0; r = np.random.RandomState(seed)
    for k in (.28, .72):
        if w >= d: v.box(x0 + w * k, y0, z0, x0 + w * k + 1, y1 + .6, z1 + .6, twine)
        else: v.box(x0, y0 + d * k, z0, x1 + .6, y0 + d * k + 1, z1 + .6, twine)
    for _ in range(int(w * (z1 - z0) / 14)):
        a, c = r.uniform(x0, x1 - 2), r.uniform(z0 + 1, z1 - 1); v.box(a, y1 - 1, c, a + 3, y1, c + 1, lt(col) if r.rand() < .5 else dk(col))
    for _ in range(int(w * d / 26)): a, c = r.uniform(x0, x1 - 3), r.uniform(y0, y1 - 1); v.box(a, c, z1 - 1, a + 3, c + 1, z1, lt(col) if r.rand() < .6 else dk(col))
def hayheap(v, cx, cy, z, rx, ry, h, seed=1, col=HAY):
    """Loose hay in a heap: strands run down it."""
    v.ell(cx, cy, z, rx, ry, h, col, z0=z); r = np.random.RandomState(seed)
    for _ in range(int(rx * h / 4)):
        a = r.uniform(.05, .95) * math.pi; e = r.uniform(.15, .9); x, zz = cx + math.cos(a) * rx * .96 * math.cos(e * 1.3), z + h * .98 * math.sin(e * 1.45); y = cy + ry * .97 * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2 - ((zz - z) / h) ** 2)); s = 1 if x > cx else -1
        v.rod((x, y, zz), (x + s * r.uniform(1, 2.6), y + .6, max(z, zz - r.uniform(2, 4))), .72, lt(col) if r.rand() < .55 else dk(col), shaded=False)
def thatch(v, x0, x1, y0, y1, z0, rise, col=STRAW, over=3, seed=1):
    """A thatched roof, its ridge along x: a thick ragged eave, the ridge bound with rods."""
    m = (y0 + y1) / 2.0; h = (y1 - y0) / 2.0; r = np.random.RandomState(seed)
    for y in range(int(y0), int(y1)):
        d = abs(y + .5 - m); z = z0 + rise * (1 - (d / h) ** 1.25); k = int(d); v.box(x0 - over, y, z - 4, x1 + over, y + 1, z + 1, col if k % 5 else dk(col))
    for _ in range(int((x1 - x0) * h / 9)):                                    # stalks
        x = r.uniform(x0 - over, x1 + over - 1); d = r.uniform(1, h - 1); y = m + d; z = z0 + rise * (1 - (d / h) ** 1.25); v.box(x, y, z, x + 1, y + 2.4, z + 1, lt(col) if r.rand() < .5 else dk(col))
    for x in range(int(x0 - over), int(x1 + over)):                             # the ragged lower edge
        q = int(r.randint(0, 3)); v.box(x, y1 - 1, z0 - 5 - q, x + 1, y1 + 1, z0 - 1, col if (x // 2) % 3 else dk(col))
    v.box(x0 - over, m - 2, z0 + rise - 1, x1 + over, m + 2, z0 + rise + 2, dk(col))
    for x in range(int(x0 - over), int(x1 + over), 4): v.box(x, m + 1, z0 + rise - 2, x + 1, m + 3, z0 + rise + 2, ('wood', 2)); v.box(x + 2, m + 1, z0 + rise - 1, x + 3, m + 3, z0 + rise + 1, lt(col))

def cabbage(v, x, y, z, r, col=('leaf', 3)):
    v.ell(x, y, z + r * .5, r * 1.1, r * .8, r * .6, dk(col)); v.ball(x, y, z + r * .9, r * .82, col); v.ball(x - r * .2, y, z + r * 1.25, r * .45, lt(col))
def dove(v, x, y, z, way=1, col=('petal_white', 4)):
    v.ell(x, y, z + 2, 2.6, 1.5, 1.7, col); v.ball(x + way * 2.4, y, z + 4, 1.3, col); v.box(x - way * 4, y - .5, z + 2, x - way * 2, y + .5, z + 3, dk(col)); v.box(x + way * 3.4, y, z + 3.6, x + way * 4.4, y + 1, z + 4.4, ('petal_yellow', 3), flat=True)

# ==================================================================== the Greenmeadow
@prop('meadow_windsock', room=(1, 3, 0, 0), h=92, anim=4, fps=4.0)
def _(v, k):
    v.cyl(0, -7, 4.6, 0, 3, ('stone', 4)); v.cyl(0, -7, 3.2, 3, 5, ('stone', 3))
    for z in range(5, 78): v.cyl(0, -7, 1.7, z, z + 1, ('petal_red', 3) if (z - 5) // 9 % 2 else ('petal_white', 3))
    v.cyl(0, -7, 2.4, 78, 80, ('brass', 4)); v.ell(0, -7, 82, 2, 2, 2.2, ('brass', 4)); v.rod((0, -7, 74), (5, -7, 74), .8, ('iron', 4), shaded=False)
    ph = k / 4. * TAU
    for i in range(34):                                                        # the sock: red and white rings, narrower and lower toward its end
        u = i / 33.; r = 5.2 - 2.6 * u; z = 73 - u * u * 9 + math.sin(u * 5.0 - ph) * 2.0 * u; y = -7 + math.cos(u * 4.0 - ph) * 1.2 * u; v.xcyl(5 + i, 6 + i, y, z, r, ('petal_red', 3) if (i // 6) % 2 == 0 else ('petal_white', 3))
@prop('meadow_scarecrow', room=(2, 2, 0, 0), h=60)
def _(v):
    """A scarecrow that thinks it can fly: goggles, a scarf, and wings of lath and sailcloth."""
    v.cyl(0, -7, 1.3, 0, 30, ('wood', 2)); v.rod((-24, -8, 31), (24, -8, 31), 1.0, ('wood', 2))
    for s in (-1, 1):                                                          # the wings: cloth on ribs, longest by the arm
        for i in range(20):
            x = s * (6 + i); k = 9 - (i / 19.) ** 2 * 5; v.box(min(x, x + s), -8.6, 31 - k, max(x, x + s), -7.6, 31, ('petal_white', 3) if i % 5 else ('wood_light', 3))
        v.rod((s * 25, -8, 31), (s * 6, -8, 22), .8, ('wood_light', 3), shaded=False)
    v.ell(0, -7, 23, 5.4, 3.8, 9, ('cloth_blue', 3)); v.box(-5, -9, 13, 5, -4, 17, ('cloth_blue', 2)); v.box(-1, -3.4, 17, 0, -2.8, 28, ('cloth_blue', 1))
    for z in (19, 23): v.box(1, -3.4, z, 2, -2.8, z + 1, ('brass', 4), flat=True)
    for q in range(-4, 5): v.rod((q, -6, 14), (q * 1.3, -5, 9.6 + abs(q) * .5), .72, HAY if q % 2 else lt(HAY), shaded=False)
    v.ell(0, -7, 37, 5.6, 4, 4.4, ('wheat', 4)); v.box(-3, -2.8, 33.6, 3, -2, 34.4, ('leather', 1), flat=True); v.box(-4, -2.8, 34.4, -3, -2, 35.2, ('leather', 1), flat=True); v.box(3, -2.8, 34.4, 4, -2, 35.2, ('leather', 1), flat=True)
    v.ell(0, -7.6, 39.4, 6, 4, 3.4, ('leather', 3), z0=39.4); v.box(-6, -8, 35, -4.8, -4, 41, ('leather', 2)); v.box(4.8, -8, 35, 6, -4, 41, ('leather', 2))
    for s in (-1, 1): v.box(s * 2.5 - 2, -3, 36.4, s * 2.5 + 2, -1.6, 40, ('brass', 3)); v.box(s * 2.5 - 1, -2, 37.2, s * 2.5 + 1, -.8, 39.2, ('water', 6), flat=True)
    v.ell(0, -6, 31.6, 4.6, 4, 1.8, ('petal_red', 3))
    for i in range(12): z = 30.4 - i * .3 + math.sin(i * .6); v.box(3 + i, -5.4 + math.sin(i * .7), z - 1.6, 4 + i, -4.4 + math.sin(i * .7), z + 1.4, ('petal_red', 3) if (i // 3) % 2 == 0 else ('petal_red', 4))
@prop('meadow_shed', foot=(4, 1), room=(1, 1, 1, 0), h=72)
def _(v):
    """Where you wait: an open cart shed under thatch, a bench along its front."""
    v.box(-31, -24, 0, 31, -21, 44, OAK, seam=('x', 5)); v.box(-31, -24, 14, 31, -20, 16, ('wood', 2)); v.box(-31, -22, 0, -29, -4, 30, dk(OAK), seam=('y', 4)); v.box(29, -22, 0, 31, -4, 30, dk(OAK), seam=('y', 4))
    for x in (-30, 30): v.post(x, -3, 0, 42, ('wood', 2), 1.8); v.rod((x, -3, 32), (x - math.copysign(8, x), -3, 41), 1.0, ('wood', 2))
    v.wheel(17, -21, 13, 9, ('wood', 3), ('wood_dark', 3)); bale(v, -28, -20, 0, -14, -12, 8, seed=9); bale(v, -27, -20, 8, -15, -13, 15, seed=11); v.rod((4, -20, 30), (4, -19, 14), .8, OAKL, shaded=False)
    for q in (-3, 0, 3): v.rod((4 + q, -19, 34), (4 + q, -19, 29), .72, ('iron', 3), shaded=False)
    v.rod((1, -19, 29), (7, -19, 29), .72, ('iron', 3), shaded=False)
    v.box(-22, -9, 0, -19, -3, 6, dk(OAK)); v.box(19, -9, 0, 22, -3, 6, dk(OAK)); v.box(-24, -10, 6, 24, -2, 8, OAKL, seam=('y', 4))            # the bench
    v.box(-32, -4, 40, 32, -2, 43, OAK); thatch(v, -31, 31, -27, 1, 45, 13, seed=4)
    for x, y, z in ((-20, -5, 51), (-15, -7, 53), (18, -4, 50)): v.ell(x, y, z, 3, 2, 1.6, ('leaf', 3)); v.ell(x + 1, y + 1, z + 1, 1, 1, .8, ('petal_white', 4))
@prop('meadow_churns', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    for x, y, t in ((-10, -10, 0), (1, -10, 0), (-5, -4, 1)):
        v.drum(x, y, 4.6, 0, 11, ('steel', 3)); v.drum(x, y, 5, 0, 1.4, ('steel', 2)); v.drum(x, y, 5, 8, 9, ('steel', 2)); v.cone(x, y, 4.6, 11, 14, ('steel', 3), ry=2.8, r1=2.4); v.drum(x, y, 2.2, 14, 16, ('steel', 2)); v.drum(x, y, 3.8, 16, 17.6, ('steel', 4))
        for s in (-1, 1): v.line3([(x + s * 3.4, y + 1.4, 13), (x + s * 5.6, y + 1.4, 12.4), (x + s * 5, y + 1.4, 9)], .72, ('steel', 4), shaded=False)
    v.drum(10, -5, 5.2, 0, 6, ('straw', 2)); v.drum(10, -5, 5.8, 2, 3, ('straw', 3)); v.drum(10, -5, 5.8, 5, 6.4, ('straw', 4))
    for a, b, c in ((-2.8, -1.4, 4), (.6, -2, 3), (3.2, -.4, 4), (-.4, .8, 4)): v.ball(10 + a, -5 + b, 7, 2.1, ('petal_white', c))
    v.line3([(4.8, -5, 6), (6.6, -5, 11), (10, -5, 13), (13.4, -5, 11), (15.2, -5, 6)], .8, ('straw', 2), shaded=False)
def fruitbox(v, x, y, z, w, fruit, seed=1, leaf=True, h=9, d=11, col=OAKL, frame=OAK):
    """A slatted box, fruit heaped in it."""
    v.box(x, y, z, x + w, y + d, z + h, ('wood', 2))
    for q in range(0, int(h) - 3, 5): v.box(x, y + d - 1, z + q, x + w, y + d + .6, z + q + 4, col)
    for a in (x, x + w - 2): v.box(a, y + d - 1, z, a + 2, y + d + 1, z + h, frame)
    n = max(2, int(w // 5))
    for j in range(2):
        for i in range(n - j):
            a = x + 2.8 + j * 2.4 + i * (w - 5.6) / max(1, n - 1); b = y + 3 + (1 - j) * 5; c = shade(fruit, 1 if rnd(seed, i, j) > .7 else 0); v.ball(a, y + 3 + j * 5, z + h + .6, 3.2, c)
            if leaf and rnd(seed, i, j, 4) > .5: v.box(a, y + 3 + j * 5, z + h + 2.6, a + 1, y + 4 + j * 5, z + h + 3.8, ('leaf', 4), flat=True)
@prop('meadow_apples', foot=(2, 1), room=(0, 0, 1, 0), h=40)
def _(v): fruitbox(v, -16, -12, 0, 15, ('petal_red', 3), 3); fruitbox(v, 1, -12, 0, 15, ('leaf', 4), 5); fruitbox(v, -8, -12, 12, 15, ('petal_red', 3), 8)
@prop('meadow_sign', foot=(2, 1), room=(0, 0, 0, 0), h=44)
def _(v):
    for x in (-10, 10): v.post(x, -7, 0, 32, ('wood', 2), 1.6, ('wood', 4))
    blimp_sign(v, 0, -5, 14, 26, 15, OAKL, ('wood', 2), ('leaf', 3), fin=('petal_yellow', 3)); v.box(-15, -8, 31, 15, -4, 33, ('wood', 3)); v.tuft(-10, -4, 5, seed=2, flowers=(('petal_white', 4), ('petal_yellow', 3))); v.tuft(10, -4, 5, seed=5, flowers=(('petal_white', 4),))
@prop('meadow_lamp', room=(0, 0, 0, 0), h=48, light='lantern')
def _(v):
    v.cyl(0, -7, 1.5, 0, 34, ('wood', 2)); v.rod((0, -7, 33), (6, -7, 35), 1.0, ('wood', 2)); v.rod((0, -7, 27), (4, -7, 34), .8, ('wood', 2), shaded=False); v.rod((5, -7, 34), (5, -7, 31), .72, ('iron', 3), shaded=False); v.lantern(5, -7, 23, 5, 6)
    v.cyl(-4, -6, 3, 0, 5, ('clay', 3)); v.cyl(-4, -6, 3.4, 4, 5.4, ('clay', 4)); v.tuft(-4, -6, 4, z=5, seed=3, flowers=(('petal_yellow', 3), ('petal_white', 4)))
@prop('meadow_barrow', foot=(2, 1), room=(0, 1, 0, 0), h=32)
def _(v):
    v.wheel(-13, -8, 4.4, 4.4, ('wood', 3)); v.box(-10, -12, 6, 8, -3, 13, OAK, seam=('z', 3)); v.box(-9, -11, 9, 7, -4, 13, ('soil', 3)); v.rod((-13, -8, 5), (-9, -8, 6), 1, ('wood', 2)); v.rod((8, -11, 8), (20, -11, 11), .9, ('wood', 2), shaded=False); v.rod((8, -4, 8), (20, -4, 11), .9, ('wood', 2), shaded=False); v.rod((6, -4, 6), (8, -4, 0), .9, ('wood', 2), shaded=False)
    for i, (x, y) in enumerate(((-3, -10), (4, -9.6), (-6, -6), (1, -5.6))): cabbage(v, x, y, 13, 3.4)

@makes('meadow', 0)
def _(Y):
    """The mown field: striped like a lawn, a chalk ring where the blimp comes down, a hay wagon to climb, a windsock on a painted pole."""
    Y.open = False; g = Y.g; F = g.rect(-168, -116, 176, 70, 40, 7, 3); g.turf(F, 'meadow')
    v = g.Y + (g.n(24, 9) - .5) * 5; band = np.floor(v / 15.).astype(int) % 2 == 0; g.add(F & band, .5); g.add(F & ~band, -.5); e = F & (band != shift(band, 0, 1)); tuft = np.random.RandomState(4).rand(1, g.w) > .55; g.add(e & tuft, .5)
    g.fringe(~F & grow(F, 5), seed=3); 
    edge = grow(F, 3) & ~F; g.turf(edge, 'meadow', -1.0); g.add(edge & (g.n(6, 5, 1) > .5), .5)              # the tall grass it stops at
    tr = [(-190, 22), (-120, 30), (-60, 26), (8, 16), (70, 14), (112, -14), (150, -84), (196, -150)]; D, T, Q = g.along(tr, 4, 6); road = (D < 13) & F
    wheel = road & (np.abs(D - 7) < 3.2 + g.n(9, 7, 1) * 1.6); g.turf(wheel, 'path'); g.rim(wheel, 'dirt', 3, broken=.35); g.add(road & ~wheel, -.5)
    for m_ in (g.mouth([(-196, 24), (-134, 27)], 34, 20, 4, 11), g.mouth([(206, -160), (152, -86)], 40, 22, 4, 12)): m_ &= grow(F, 4); g.turf(m_, 'path'); g.rim(m_, 'dirt', 3, broken=.3)
    foot = g.ell(9, 10, 26, 12, 4, 5); g.turf(foot, 'path'); g.rim(foot, 'dirt', 3); g.fringe(foot, seed=6)
    r = np.hypot(g.X - 28, g.Y + 26); a = np.arctan2(g.Y + 26, g.X - 28); ring = (np.abs(r - 88) < 1.8) & (np.floor(a * 88 / 11.) % 5 != 0) & F & ~grow(wheel, 1); g.put(ring & (g.n(5, 8, 1) > .22), 'petal_white', 3); g.put(ring & (r > 88.6) & (g.n(5, 8, 1) > .22), 'petal_white', 2)
    for x0 in (-148, 146):                                                  # two chalk bars, a landing mark at either end
        for q in (-1, 1): b = g.rect(x0 - 14, -26 + q * 9 - 2, x0 + 14, -26 + q * 9 + 2) & F & (g.n(5, 8, 1) > .2); g.put(b, 'petal_white', 3); g.put(b & ~shift(b, 0, -1), 'petal_white', 2)
    k = 0
    for t in np.arange(0, TAU, TAU / 34):                                    # whitewashed stones round the edge
        c, s_ = math.cos(t), math.sin(t); n = 4.0; q = (abs(c / 176) ** n + abs(s_ / 98) ** n) ** (-1 / n); x, y = 4 + c * q, -23 + s_ * q; k += 1
        if abs(y - 24) < 26 and x < -100 or (x > 120 and y < -70): continue
        g.stamp(x, y, ['.344.|34443|23432|.222.|.---', '.443|4443|3432|.22.|--.', '.344|3443|2332|.---'][k % 3], 'petal_white', on=grow(F, 6))
    g.strew(edge & (g.n(20, 3) > .5), [('.a.|aba|.a.|.2.', 'grass_meadow', 'petal_white'), ('.a.|a3a|.2.', 'grass_meadow', 'petal_yellow'), ('a|2', 'grass_meadow', 'petal_blue')], 26, 5, gap=16)
    g.strew(F & ~road & ~ring, [('4.4|.4.', 'wheat'), ('44', 'wheat'), ('4..|.44', 'wheat'), ('5.|.5', 'grass_meadow')], 90, 8, gap=13)
    d = Y.model(); y0, y1 = -25, -8                                          # the wagon
    for x in (-5, 37): d.wheel(x, y0 - 1, 8, 8, ('wood', 3), ('wood_dark', 3)); d.wheel(x, y1, 8, 8, ('wood_light', 3), ('wood_dark', 3), w=3)
    d.box(-15, y0 + 2, 7, 47, y1 - 2, 10, ('wood', 2)); d.deck(-17, y0, 49, y1, 13, OAKL, 3, 5, 'x', OAK)
    for x in range(-16, 49, 9):                                             # the racks at either side
        if not 0 <= x < 16: d.rod((x, y1 - .5, 12), (x - 1, y1 + 1.4, 24), .9, ('wood', 2), shaded=False)
        d.rod((x, y0 + .5, 12), (x - 1, y0 - 1, 22), .9, ('wood', 2), shaded=False)
    for z in (18, 23): d.box(-18, y1 + .4, z, -1, y1 + 1.8, z + 2, OAKL); d.box(17, y1 + .4, z, 48, y1 + 1.8, z + 2, OAKL)
    hayheap(d, -9, -16, 13, 10, 8, 15, 5); hayheap(d, 42, -17, 13, 7, 7, 8, 6)
    bale(d, 0, -8, 0, 17, 0, 9, seed=2); bale(d, 1, 0, 0, 16, 8, 5, seed=3)
    d.post(48, -9, 0, 40, ('wood', 2), 1.4); d.rod((48, -9, 39), (53, -9, 40), .9, ('wood', 2), shaded=False); d.lantern(53, -9, 29, 5, 6); d.rod((53, -9, 37), (53, -9, 40), .72, ('iron', 2), shaded=False)
    Y.set_dock(d); Y.moor(34, -26, 'r', 2); Y.lamp('lantern', 53, -41)
    Y.put('meadow_windsock', 110, -6); Y.nose((110, -80), 1); Y.rope((-60, -49), (-62, -12), 5); g.stamp(-62, -10, '.3.|.2.|121', 'wood')
    Y.put('meadow_shed', -112, -18); Y.put('meadow_sign', -72, 50); Y.put('meadow_lamp', -72, -2); Y.put('meadow_churns', 76, -4); Y.put('meadow_apples', 84, 44); Y.put('meadow_scarecrow', 146, 40); Y.put('meadow_lamp', 112, 48, True)
    Y.who(-118, -16, 'villager_m03', ['I sit here even when I have nowhere to go.', 'The hay wagon is the best seat in the meadow.'], 'the traveler', sit=True)
    Y.who(54, 16, 'villager_m17', ['Eggs go on first. Then people. Then the churns.', 'Watch the windsock. When it stands straight out, hold your hat.'], 'the porter')

@prop('meadow_hives', foot=(3, 1), room=(0, 0, 1, 0), h=40)
def _(v):
    v.box(-23, -13, 5, 23, -3, 7, OAKL, seam=('y', 5)); 
    for x in (-20, 0, 20): v.box(x - 1, -12, 0, x + 1, -10, 5, OAK); v.box(x - 1, -5, 0, x + 1, -3, 5, OAK)
    for x, k in ((-15, 0), (0, 1), (15, 2)):                                   # straw skeps, coil on coil
        for i in range(6): r = 6.4 * math.sqrt(max(0.05, 1 - (i / 6.4) ** 2)); v.cyl(x, -8, r, 7 + i * 2, 9 + i * 2, STRAW if i % 2 else lt(STRAW), ry=r * .66)
        v.box(x - 1.4, -4.4, 7, x + 1.6, -3, 10, ('leather', 1), flat=True)
    for x, y, z in ((-9, -3, 16), (6, -3, 21), (21, -4, 14)): v.box(x, y, z, x + 2, y + 1, z + 1, ('petal_yellow', 3), flat=True); v.box(x, y, z + 1, x + 1, y + 1, z + 2, ('petal_white', 4), flat=True)
@prop('meadow_honey', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    v.crate(-15, -12, 0, 17, 10, 9)
    for i, (x, y) in enumerate(((-11, -9), (-5, -9), (1, -9), (-8, -5), (-2, -5))): v.drum(x, y, 2.5, 9, 13, ('gold', 4)); v.drum(x, y, 2.7, 13, 14.6, ('petal_white', 3) if i % 2 else ('petal_red', 3))
    v.drum(9, -6, 6, 0, 5, ('petal_yellow', 3)); v.drum(9, -6, 5.4, 5, 10, ('petal_yellow', 2)); v.slab([(9, -6), (16, -8), (15, -2)], 'z', 6, 11, ('petal_yellow', 4))       # two cheeses, one cut
@prop('meadow_balehut', foot=(4, 1), room=(0, 0, 1, 0), h=72)
def _(v):
    """A place to wait, built of bales, with a sheet over it."""
    for z in (0, 9, 18, 27): 
        for i in range(3): bale(v, -30 + i * 20 + (z // 9 % 2) * 4 - 2, -24, z, -12 + i * 20 + (z // 9 % 2) * 4 - 2, -15, z + 9, seed=z + i)
    for z in (0, 9, 18): bale(v, -31, -15, z, -21, -2, z + 9, seed=40 + z); bale(v, 21, -15, z, 31, -2, z + 9, seed=50 + z)
    bale(v, -20, -12, 0, -1, -3, 8, seed=60); bale(v, 1, -12, 0, 20, -3, 8, seed=61)
    for x in (-29, 29): v.post(x, -3, 27, 44, ('wood', 2), 1.4)
    v.cloth(lambda x, y: 44 + 5 * math.sin((x + 34) / 68. * math.pi) - (y + 26) * .10 + math.sin(x * .5) * .5, -34, -26, 34, 1, [('petal_red', 3), ('petal_white', 3)], 2, stripe=8)
    for x in range(-34, 34): v.box(x, 0, 38 + (x // 4) % 2 + 4 * math.sin((x + 34) / 68. * math.pi), x + 1, 1, 42 + 5 * math.sin((x + 34) / 68. * math.pi), ('petal_red', 2) if ((x + 34) // 8) % 2 == 0 else ('petal_white', 2))
@prop('meadow_arrow', room=(1, 1, 0, 0), h=48)
def _(v):
    """A finger post with a blimp on it."""
    v.post(0, -6, 0, 36, ('wood', 2), 1.5, ('wood', 4)); v.slab([(-14, 18), (10, 18), (16, 25), (10, 32), (-14, 32)], 'y', -6, -4, OAKL); v.slab([(-14, 18), (10, 18), (16, 25), (15, 25), (10, 19), (-14, 19)], 'y', -4.5, -3.6, OAK); icon(v, -1, -3.6, 21, 'small', ('petal_red', 3))
    v.tuft(0, -4, 6, seed=4, n=9, flowers=(('petal_yellow', 3), ('petal_blue', 3), ('petal_white', 4)))
@prop('meadow_arbor', foot=(3, 1), room=(1, 1, 1, 0), h=72)
def _(v):
    """A garden seat under an arch of roses."""
    for x in (-21, 21):
        for y in (-16, -4): v.box(x - 1, y - 1, 0, x + 1, y + 1, 40, ('petal_white', 2))
        for z in range(6, 40, 6): v.box(x - .5, -16, z, x + .5, -4, z + 1, ('petal_white', 3))
    v.box(-20, -17, 0, 20, -16, 34, ('petal_white', 1)); 
    for i in range(-20, 21, 5): v.box(i, -16, 8, i + 1, -15, 40, ('petal_white', 3))
    for z in (14, 22, 30): v.box(-20, -16, z, 20, -15, z + 1, ('petal_white', 3))
    v.box(-17, -11, 6, 17, -3, 8, OAKL, seam=('y', 4)); v.box(-16, -9, 0, -14, -4, 6, OAK); v.box(14, -9, 0, 16, -4, 6, OAK)
    r = np.random.RandomState(8)
    for i in range(38):                                                        # the rose, thick over the top and down both sides
        t = i / 37. * math.pi; x = -math.cos(t) * 23; z = 34 + math.sin(t) * 16; y = -10 + r.uniform(-6, 6); q = r.uniform(3.4, 5); v.ball(x, y, z, q, ('leaf', 3) if r.rand() < .7 else ('leaf', 2))
    for x in (-22, 22):
        for z in range(6, 34, 5): v.ball(x + r.uniform(-1, 1), -4 + r.uniform(-2, 1), z, 2.8 + r.rand(), ('leaf', 3))
    for i in range(26):
        t = r.rand() * math.pi; x = -math.cos(t) * 24; z = 35 + math.sin(t) * 17 + r.uniform(-3, 2); v.ball(x, -2.6 + r.uniform(-1, 1), z, 1.7, ('petal_red', 3) if r.rand() < .6 else ('leaf_blossom', 4))
@prop('meadow_pump', room=(1, 1, 0, 0), h=40)
def _(v):
    v.box(-12, -12, 0, 10, -2, 3, ('stone', 3), seam=('x', 7)); v.drum(1, -7, 3.6, 3, 5, ('iron', 3)); v.drum(1, -7, 2.4, 5, 19, ('leaf_teal', 2)); v.drum(1, -7, 3, 11, 12.4, ('leaf_teal', 3)); v.drum(1, -7, 3.2, 19, 21, ('leaf_teal', 3)); v.ball(1, -7, 22, 1.6, ('brass', 4))
    v.line3([(-1, -6, 14), (-6, -6, 14.4), (-8, -6, 11)], 1.2, ('leaf_teal', 2)); v.line3([(1, -7, 20), (6, -7, 22), (10, -7, 18), (11, -7, 11)], .9, ('iron', 3), shaded=False); v.ball(11, -7, 10, 1.3, ('petal_red', 3))
    v.drum(-8, -5, 4, 3, 8, OAKL); v.drum(-8, -5, 4.4, 5, 6, ('iron', 3)); v.drum(-8, -5, 3.2, 7, 8.4, ('water', 5))

@makes('meadow', 1)
def _(Y):
    """The rick: tall grass with one long swirl cut into it, a round haystack in the middle and a stage of planks at its side."""
    Y.open = False; g = Y.g; cx, cy = 20, -18; F = g.ell(cx, cy, 150, 112, 9, 21, 2.2); g.turf(F, 'meadow', -1.0); r = np.random.RandomState(3)
    tall = F.copy(); R0 = np.hypot((g.X - cx), (g.Y - cy) * 1.32); A = np.arctan2((g.Y - cy) * 1.32, g.X - cx); sp = (R0 + (g.n(26, 31) - .5) * 7) / 27. - A / TAU; band = (sp - np.floor(sp)); cut = (band < .46) & F & (R0 < 142); mid_ = g.ell(cx, cy, 58, 46, 5, 22); way = g.mouth([(150, 66), (108, 48), (60, 22), (10, 10)], 40, 22, 4, 23); cut |= mid_ | (way & grow(F, 6)); cut &= F | way
    tall &= ~cut; up = shift(cut, 0, 0)
    blade = (r.rand(g.h, g.w) < .22) & tall                                     # the standing grass: tips in the light, its foot dark where it meets the cut
    for i, d in ((0, 1.5), (1, 1.0), (2, .5)): g.add(shift(blade, 0, i) & tall, d)
    foot = tall & shift(cut, 0, -1) | tall & shift(cut, 0, -2) & (g.n(3, 5, 1) > .4); g.add(foot, -1.5); lip = cut & shift(tall, 0, 1); g.turf(cut, 'meadow', .5); g.add(lip, -1.0); g.add(cut & shift(tall, 1, 0), -.5)
    lay = cut & ((np.floor(R0 / 3.).astype(int) % 2) == 0) & (g.n(10, 33, 1) > .42) & ~way; g.add(lay, .5)              # the swathes lie the way the scythe went
    g.turf(way, 'path'); w2 = way & g.isr('dirt'); g.strew(way & (np.abs(g.X - 60) > 20), [('4.4.4|.343.|..2..', 'grass_meadow'), ('.5.4|4343|.22.', 'grass_meadow'), ('.4.|434', 'grass_meadow')], 12, 28, gap=14); g.rim(w2, 'dirt', 3, broken=.4); ft = g.ell(9, 9, 25, 11, 4, 24); g.turf(ft, 'path'); g.rim(ft, 'dirt', 3); g.fringe(ft, seed=25)
    g.strew(cut & ~way & ~ft, [('4.4|.4.', 'wheat'), ('.44|4..', 'wheat'), ('55', 'grass_meadow'), ('3', 'wheat')], 70, 26, gap=11)
    g.strew(tall, [('.a.|aba|.a.|.2.', 'grass_meadow', 'petal_white'), ('.d.|ded|.2.', 'grass_meadow', 'petal_red'), ('d.|.d|1.', 'grass_meadow', 'petal_blue'), ('.d.|d5d|.2.', 'grass_meadow', 'petal_yellow')], 46, 27, gap=17)
    d = Y.model(h=150); z = 24                                              # the rick, its cap of thatch, a pole through it with a weathercock
    d.cyl(-1, -20, 19, 0, 32, HAY, ry=12); 
    for q in (8, 16, 24): d.cyl(-1, -20, 19.6, q, q + 1.4, ('leather', 2), ry=12.6)
    rr = np.random.RandomState(12)
    for _ in range(90): a = rr.uniform(.05, .95) * math.pi; x, y = -1 + math.cos(a) * 19, -20 + math.sin(a) * 12; q = rr.uniform(2, 31); d.box(x, y, q, x + 1, y + 1, q + 2.6, lt(HAY) if rr.rand() < .6 else dk(HAY))
    for q in range(22): k = q / 21.; d.cyl(-1, -20, 23 * (1 - k) ** .85 + 1, 31 + q, 32 + q, STRAW if q % 5 else dk(STRAW), ry=15 * (1 - k) ** .85 + .8)
    for _ in range(80): a = rr.uniform(.04, .96) * math.pi; k = rr.rand() ** 1.4; x, y = -1 + math.cos(a) * 23 * (1 - k) ** .85, -20 + math.sin(a) * 15 * (1 - k) ** .85; d.box(x, y, 32 + k * 21 - 2, x + 1, y + 1.4, 32 + k * 21 + .6, lt(STRAW) if rr.rand() < .6 else dk(STRAW))
    for a in np.linspace(.03, .97, 26): d.box(-1 + math.cos(a * math.pi) * 22.6, -20 + math.sin(a * math.pi) * 14.8, 28 - rr.randint(0, 3), 0 + math.cos(a * math.pi) * 22.6 + 1, -19 + math.sin(a * math.pi) * 14.8, 32, STRAW if rr.rand() < .6 else dk(STRAW))
    d.cyl(-1, -20, 1.3, 52, 78, ('wood', 2)); d.rod((-8, -20, 70), (6, -20, 70), .72, ('iron', 3), shaded=False); d.slab([(-7, 76), (-4, 80), (-2, 78), (2, 78), (3, 83), (6, 83), (7, 81), (5, 80), (4, 76), (0, 74), (-4, 75)], 'y', -20.6, -19.4, ('brass', 4)); d.box(4, -21, 83, 6, -19, 85, ('petal_red', 3))
    d.deck(19, -29, 72, -8, z, OAKL, 3, 5, 'x', OAK)
    for x in (22, 46, 69):
        for y in (-27, -10): d.post(x, y, 0, z - 2, ('wood', 2), 1.6)
    d.rod((22, -9, 3), (46, -9, z - 3), .9, OAK, shaded=False); d.rod((46, -9, z - 3), (69, -9, 3), .9, OAK, shaded=False)
    d.stair_x(-14, -8, 1, 6, 4, 5.4, OAKL, 1); d.rail((19, -8.4, z), (71, -8.4, z), 8, OAK, 9); d.rail((71, -28, z), (71, -9, z), 8, OAK, 9)
    d.rod((-13, 0, 12), (18, 0, 33), .9, OAKL, shaded=False); d.post(-13, 0, 4, 12, OAK, 1); d.post(18, 0, z, 33, OAK, 1); bale(d, 52, -8, 0, 68, 0, 9, seed=71)
    d.post(71, -9, z, 50, ('wood', 2), 1.3); d.rod((71, -9, 49), (76, -9, 49), .8, ('wood', 2), shaded=False); d.lantern(76, -9, 39, 5, 6); d.rod((76, -9, 46), (76, -9, 49), .72, ('iron', 2), shaded=False)
    Y.set_dock(d); Y.moor(60, -42, 'l', 6); Y.lamp('lantern', 76, -50); Y.nose((-1, -92), 1); Y.rope((-60, -49), (150, -34), 6); g.stamp(150, -32, '.3.|.2.|121', 'wood'); Y.wall((3, -1), (3, -2), (4, -1), (4, -2))
    Y.put('meadow_balehut', -84, 8); Y.put('meadow_hives', 142, 22); Y.put('meadow_hives', -70, -62, True); Y.put('meadow_honey', 92, 16); Y.put('meadow_arrow', 84, 66, True); Y.put('meadow_lamp', -34, 30, True); Y.put('meadow_churns', 100, -14)
    Y.who(-94, 10, 'villager_m08', ['My bales, my shelter. You can sit in it, though.', 'It took us three days to mow this pattern. You only see it from up there.'], 'the farmer', sit=True); Y.who(46, 16, 'villager_m21', ['Mind the bees. They were here before the blimp.', 'Honey for Inkhaven, twelve jars. I counted them twice.'], 'the porter')

@makes('meadow', 2)
def _(Y):
    """The kitchen garden: beds in rows, brick paths between them, and a dovecote with a gallery round it where the blimp ties up."""
    g = Y.g; F = g.rect(-108, -92, 152, 66, 12, 5, 41)
    beds = [(-98, -84, -34, -48), (-98, -38, -44, -8), (72, -84, 142, -56), (84, -46, 142, -16), (64, 26, 142, 56), (-34, 30, 46, 58)]
    for i, b in enumerate(beds):
        m = g.rect(*b, 5, 2, 50 + i, 12); g.turf(m, 'soil'); rows = np.floor((g.Y - b[1]) / 8.).astype(int); f = (g.Y - b[1]) - rows * 8; g.add(m & (f < 2), .5); g.add(m & (f >= 6), -1.0); g.rim(m, 'wood', 3); e = g.edge(m, 0, -1); g.put(e, 'wood', 2); g.put(shift(e, 0, 1) & ~m, 'wood', 1); g.put(g.edge(m, 0, 1), 'wood', 4)
        crop = [('.5.5.|54645|.343.', 'leaf'), ('5.5|464|.3.', 'leaf'), ('.4.4|.535|..3.', 'leaf_teal'), ('.565.|56765|45654|.343.', 'leaf'), ('4.4.4|.434.|.d.d.', 'leaf', 'petal_red'), ('.4.|434|.b.', 'leaf', 'petal_yellow')][i]
        for y in np.arange(b[1] + 7, b[3] - 1, 8):
            for x in np.arange(b[0] + 6, b[2] - 4, 9 if i != 3 else 11):
                if rnd(i, x, y) > .1: g.stamp(x + int(rnd(i, x, y, 2) * 2), y, crop[0], crop[1], crop[2] if len(crop) > 2 else None)
    path = g.line([(-84, 84), (-84, 14), (8, 14)], 21) | g.line([(8, 14), (118, 8), (156, 8)], 17) | g.line([(-28, 14), (-28, -90)], 13) | g.line([(63, 8), (63, -90)], 13) | g.ell(16, -10, 56, 32) ; path &= grow(F, 22) & ~grow(sum([g.rect(*b, 3) for b in beds]) > 0, 2)
    g.bricks(path, 'clay', 3.5, 8, 4, 7, (-.5, 0, 0, .5), ('clay', 2)); e = g.rim(path, 'clay', 2); g.add(shift(path, 0, 1) & ~path, -1.0); g.patches(path, 26, 43, .4, .62); g.fringe(path, seed=44, thick=.35, long=2)
    g.strew(path, [('44|.4', 'grass_meadow'), ('4', 'grass_meadow'), ('.3|33', 'soil')], 34, 45, gap=12)
    m_ = g.mouth([(-84, 96), (-84, 62)], 34, 20, 4, 46); g.turf(m_ & ~path, 'path'); g.strew(F & ~path & ~g.on, [('.a.|aba|.2.', 'grass_meadow', 'petal_white'), ('5.5|.4.', 'grass_meadow')], 20, 47, gap=16)
    d = Y.model(h=150); wall_, z = ('petal_white', 3), 34                    # the dovecote
    d.cyl(20, -17, 17, 0, 58, wall_, ry=13); d.noisy(wall_, 5, .5, 7); d.cyl(20, -17, 18, 0, 5, ('stone', 3), ry=14); d.cyl(20, -17, 18, 56, 59, OAK, ry=14)
    for i, (a, q) in enumerate([(.27, 48), (.50, 48), (.73, 48), (.38, 40), (.62, 40)]):
        x, y = 20 + math.cos(a * math.pi) * 17, -17 + math.sin(a * math.pi) * 13; d.box(x - 1.6, y - 1, q, x + 1.6, y + .8, q + 4, ('leather', 1), flat=True); d.box(x - 2.4, y - 1, q - 1, x + 2.4, y + 2, q, OAKL)
    for q in range(24): k = q / 23.; d.cyl(20, -17, 23 * (1 - k) + .8, 59 + q, 60 + q, ('petal_red', 2) if (q // 3) % 2 else ('petal_red', 3), ry=17 * (1 - k) + .6)
    d.cyl(20, -17, 1, 82, 90, ('iron', 3)); d.ball(20, -17, 91, 2, ('brass', 4))
    d.box(14, -6, 0, 26, -2, 20, OAK); d.box(16, -3, 0, 24, -1.6, 18, ('wood', 2), seam=('x', 3)); d.box(22, -1.8, 8, 23, -1, 9, ('brass', 4), flat=True)
    ring = [(20 + math.cos(a) * 26, -17 + math.sin(a) * 19) for a in np.linspace(0, TAU, 28)][:-1]; d.slab(ring, 'z', z - 3, z, OAKL); d.cyl(20, -17, 17, z - 3, 58, wall_, ry=13); 
    for i, (a, q) in enumerate([(.27, 48), (.50, 48), (.73, 48), (.38, 40), (.62, 40)]):
        x, y = 20 + math.cos(a * math.pi) * 17, -17 + math.sin(a * math.pi) * 13; d.box(x - 1.5, y - 1, q, x + 1.5, y + 1, q + 4, ('wood_dark', 1), flat=True); d.box(x - .5, y - 1, q + 4, x + .5, y + 1, q + 5, ('wood_dark', 1), flat=True); d.box(x - 2.4, y - 1, q - 1, x + 2.4, y + 2, q, OAKL)
    d.cyl(20, -17, 18, 56, 59, OAK, ry=14); d.deck(38, -27, 74, -10, z, OAKL, 3, 5, 'x', OAK); d.post(72, -12, 0, z - 2, ('wood', 2), 1.6); d.post(72, -25, 0, z - 2, ('wood', 2), 1.6); d.rod((72, -12, 16), (60, -12, z - 3), 1, OAK, shaded=False)
    d.stair_x(-14, -4, 4, 8, 4.25, 5.4, OAKL, 1, solid=False); d.rod((-14, 3, 1), (30, 3, z - 1), 1.1, OAK, shaded=False); d.rod((-13, 3, 11), (30, 3, z + 9), .9, OAKL, shaded=False)
    for x in (-13, 1, 15, 29): q = (x + 14) / 44. * z; d.post(x, 3, q, q + 10, OAK, 1)
    d.post(29, 2, 0, z - 4, ('wood', 2), 1.4); d.rail((31, 1, z), (46, -5, z), 8, OAK, 8); d.rail((46, -9.4, z), (73, -9.4, z), 8, OAK, 9); d.rail((-5, -10, z), (3, -2, z), 8, OAK, 7)
    dove(d, 6, -4, 57); dove(d, 33, -4, 60, -1); dove(d, 27, -2, 41, 1); dove(d, 58, -9, z + 8, -1); d.post(73, -11, z, 60, ('wood', 2), 1.2); d.lantern(73, -11, 60, 5, 6)
    Y.set_dock(d); Y.moor(80, -50, 'r', 8); Y.lamp('lantern', 73, -74); Y.put('meadow_lamp', 150, -4, True); Y.nose((149, -38), 3); Y.wall((3, -1), (3, -2), (4, -1), (4, -2))
    Y.put('meadow_arbor', -64, 6); Y.put('meadow_pump', 74, 30); Y.put('meadow_barrow', -58, 40); Y.put('meadow_apples', 130, 6); Y.put('meadow_sign', -112, 34); Y.put('meadow_honey', 92, 12); Y.put('meadow_scarecrow', 112, -62); Y.put('meadow_lamp', -106, 78)
    Y.who(-64, 8, 'villager_b', ['Those doves know when it is coming. They all face north.', 'I planted these roses the year the first blimp came.'], 'the gardener', sit=True); Y.who(40, 14, 'villager_m30', ['Straight up the stairs, and please do not feed the doves.', 'Cabbages on board, then you. The cabbages paid first.'], 'the porter')


# ==================================================================== the Elderwood
BARK, MOSS = ('bark', 3), ('leaf_dark', 4)
@prop('forest_leanto', foot=(3, 1), room=(1, 1, 1, 0), h=72)
def _(v):
    """A lean-to of poles and slabs of bark, a log to sit on, moss on the roof."""
    for x in (-21, 21): v.rod((x, -3, 0), (x, -3, 44), 1.4, ('bark', 3)); v.rod((x, -3, 40), (x + (3 if x > 0 else -3), -3, 46), 1.1, ('bark', 3))
    v.box(-20, -22, 0, 20, -19, 36, ('bark_dark', 2), seam=('x', 6)); v.rod((-26, -3, 43), (26, -3, 43), 1.5, ('bark', 3))
    for i in range(9):                                                         # slabs of bark from the front pole down to the back
        x = -27 + i * 6; c = [('bark', 3), ('bark', 2), ('bark_pale', 2), ('bark', 3)][i % 4]
        for y in range(-23, 1): z = 45 - (-y) * .22 + (i % 2) * .8; v.box(x, y, z - 1, x + 6, y + 1, z + 1.6, c if (y + i) % 7 else dk(c))
    for i, (x, y, r) in enumerate(((-22, -6, 5), (-16, -14, 6), (10, -10, 5), (22, -17, 5), (18, -3, 3.4))): v.ell(x, y, 46 - (-y) * .22, r, r * .8, 2, MOSS if i % 2 else dk(MOSS))
    v.xcyl(-18, 18, -7, 5, 4, ('bark', 3)); v.ell(-18, -7, 5, 1.4, 3.6, 3.6, ('wood_light', 3)); v.box(-17, -10, 8, 18, -4, 9.4, ('wood_light', 3)); v.rod((14, -17, 0), (15, -18, 26), .9, ('wood', 3), shaded=False); v.ell(-12, -18, 6, 5, 3, 6, ('leaf_red', 2))
@prop('forest_wood', foot=(2, 1), room=(0, 0, 1, 0), h=36)
def _(v):
    """Firewood, tied in bundles for the city's stoves."""
    for (x, z) in ((-8, 6), (8, 6), (0, 17)):
        for i, (a, b) in enumerate(((-4.4, -2.6), (0, -3.6), (4.4, -2.6), (-4.4, 2), (0, 1), (4.4, 2), (-2, 4.6), (2.4, 4.4))): c = [('bark', 3), ('bark_pale', 3), ('bark', 2)][i % 3]; v.ycyl(-13, -2, x + a, z + b, 2.5, c); v.ycyl(-2, -1, x + a, z + b, 1.7, ('wood_light', 4) if i % 2 else ('wood_light', 3))
        v.box(x - 7, -9, z + 6.4, x + 7, -7, z + 7.6, ('straw', 3))
@prop('forest_baskets', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    def basket(x, y, r, h): 
        v.drum(x, y, r, 0, h, ('straw', 2)); 
        for q in range(1, int(h), 3): v.drum(x, y, r + .5, q, q + 1.4, ('straw', 3))
        v.drum(x, y, r + .8, h - 1, h + .8, ('straw', 4))
    basket(-9, -7, 6, 8); basket(5, -10, 5.4, 7); basket(9, -3, 4.4, 5)
    for a, b, c in ((-12, -8, 'petal_red'), (-7, -9, 'bark_pale'), (-9, -5, 'petal_red')): v.drum(a, b, 1.1, 8, 11, ('petal_white', 2)); v.ell(a, b, 11, 2.9, 2.2, 1.8, (c, 3)); v.box(a - 1, b + 1.4, 11.6, a, b + 2.4, 12.4, ('petal_white', 4), flat=True)
    for i in range(9): v.ball(5 + math.cos(i * 2.4) * 3.2 * (i > 0), -10 + math.sin(i * 2.4) * 2, 8.4 + (i == 0), 1.7, ('berry', 3) if i % 3 else ('petal_blue', 3))
    for i in range(6): v.ball(9 + math.cos(i * 1.9) * 2.2 * (i > 0), -3 + math.sin(i * 1.9) * 1.4, 6 + (i == 0), 1.6, ('wood', 3) if i % 2 else ('bark_pale', 3))
@prop('forest_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    """A slice of a log on a post, a blimp burned into it."""
    v.bark(0, -7, 2.6, 0, 16, ('bark', 3), ribs=5); v.slice_(0, -5, 27, 13); icon(v, .5, -4, 21, 'big', ('bark', 3), ('bark', 2), ('bark_dark', 1), stripe=('bark_pale', 4)); v.tuft(-3, -4, 4.6, ('leaf_dark', 4), seed=3); v.ell(9, -6, 37, 5, 2.2, 2, MOSS); v.ell(5, -5, 39, 3, 2, 1.6, lt(MOSS))
@prop('forest_lamp', room=(1, 1, 0, 0), h=56, light='lantern')
def _(v):
    v.line3([(0, -7, 0), (-1, -7, 14), (1, -7, 28), (-1, -7, 38), (3, -7, 44), (9, -7, 45)], 1.9, ('bark', 3), r2=1.0); v.line3([(0, -7, 26), (-5, -7, 33), (-6, -7, 38)], 1.0, ('bark', 2), r2=.7); v.ell(-7, -7, 40, 4, 2.6, 3, ('leaf_dark', 3)); v.ell(-5, -6, 42, 2.4, 1.6, 1.8, ('leaf_dark', 4))
    v.rod((8, -7, 44), (8, -7, 39), .72, ('straw', 3), shaded=False); v.lantern(8, -7, 31, 5, 6); v.tuft(-1, -4, 4, ('leaf_dark', 4), seed=6); v.ell(-1.6, -5.4, 12, 1.6, 1.2, 3, MOSS)
@prop('forest_block', foot=(2, 1), room=(0, 0, 0, 0), h=36)
def _(v):
    """A chopping block, the axe left in it."""
    v.bark(-6, -8, 7, 0, 10, ('bark', 3), ry=5); v.cyl(-6, -8, 6, 9, 10.6, ('wood_light', 4), ry=4.2); v.cyl(-6, -8, 3, 10, 11, ('wood_light', 3), ry=2); v.rod((-4, -7, 13), (7, -7, 25), .9, ('wood', 3), shaded=False); v.slab([(-8, 9), (-3, 14), (-2, 10), (-5, 7)], 'y', -8, -6, ('steel', 4))
    for x, y, a in ((9, -5, .2), (6, -10, -.3), (12, -9, .6)): v.rod((x - 4, y, 1.6), (x + 4, y + a * 4, 1.6), 1.7, ('bark', 3)); v.ball(x - 4, y, 1.6, 1.5, ('wood_light', 4))
@prop('forest_hollowlog', foot=(4, 1), room=(1, 1, 1, 0), h=60)
def _(v):
    """A length of the felled trunk, hollow, with a bench cut into it: out of the rain."""
    v.xcyl(-36, 36, -14, 19, 19, ('bark', 3)); r = np.random.RandomState(4)
    for i in range(26): a = r.uniform(-.2, .95) * math.pi * .5; x = r.uniform(-35, 20); v.rod((x, -14 + math.cos(a) * 19, 19 + math.sin(a) * 19), (x + r.uniform(8, 16), -14 + math.cos(a) * 19, 19 + math.sin(a) * 19), .8, dk(('bark', 3)) if r.rand() < .6 else lt(('bark', 3)), shaded=False)
    v.cutaway(-24, -16, 4, 24, 8, 32); v.box(-25, -17, 3, 25, -15, 33, ('bark_dark', 2), seam=('z', 6)); v.box(-25, -15, 0, 25, -2, 4, ('wood', 2))
    for x in (-25, 24): v.box(x, -14, 3, x + 1.6, 4.4, 33, ('wood_light', 3))
    v.box(-25, 1, 32, 25, 4.6, 34, ('wood_light', 3)); v.box(-19, -10, 4, 19, -3, 11, ('wood', 2)); v.box(-20, -11, 10, 20, -2, 12, ('wood_light', 4), seam=('y', 4))
    v.xcyl(-39, -36, -14, 19, 18, ('wood_light', 3)); v.rod((24, -18, 34), (30, -17, 46), 4, ('bark', 3), r2=3); v.ell(30, -17, 46, 3, 2.2, 1, ('wood_light', 4))
    for x, y, q in ((-20, -8, 7), (-6, -14, 8), (12, -10, 8), (28, -14, 6), (-31, -6, 5)): v.ell(x, y, 19 + math.sqrt(max(0, 19 ** 2 - (y + 14) ** 2)), q, q * .7, 2.4, MOSS if x % 4 else dk(MOSS))
    for x in (-32, 30): v.tuft(x, -1, 5, ('leaf_dark', 4), seed=x + 40)
    for x, z in ((31, 20), (34, 14)): v.ell(x, 3, z, 4, 3, 1.6, ('fur_cream', 3), z0=z); v.ell(x, 3.4, z, 3.6, 2.6, .8, ('bark_pale', 4))
@prop('forest_planks', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    for z in range(5):
        for i in range(3): c = [('wood_light', 4), ('wood_light', 3), ('wood', 4)][(z + i) % 3]; v.box(-15 + (z % 2), -13 + i * 4, 2 + z * 3, 15 + (z % 2), -9.4 + i * 4, 4.4 + z * 3, c)
        for x in (-10, 8): v.box(x, -13, z * 3 + 1 if z else 0, x + 2, -1, 2 + z * 3, ('wood', 2))
@prop('forest_hut', foot=(3, 1), room=(1, 1, 1, 0), h=80)
def _(v):
    """A hunters' shelter: poles set in a ring, boughs of fir laid over them, a hide for a door drawn back."""
    r = np.random.RandomState(9)
    for i in range(9): a = i / 9. * TAU + .2; v.rod((math.cos(a) * 24, -14 + math.sin(a) * 13, 0), (math.cos(a) * -4, -14 - math.sin(a) * 3, 64), 1.2, ('bark', 3))
    for z in range(6, 54, 4):
        k = 1 - z / 62.; n = int(26 * k) + 5
        for i in range(n):
            a = i / n * TAU + z; x, y = math.cos(a) * 25 * k, -14 + math.sin(a) * 14 * k
            if abs(x) < 10 and y > -14 and z < 33: continue
            v.rod((x, y, z + 5), (x * 1.16 + r.uniform(-1, 1), -14 + (y + 14) * 1.16 + .6, z - 4), 1.5, [('leaf_dark', 3), ('leaf_dark', 2), ('leaf_dark', 4)][r.randint(3)], r2=.8)
    v.slab([(-10, 0), (10, 0), (6, 34), (-6, 34)], 'y', -13, -11, ('bark_dark', 1)); v.box(-8, -10, 0, 9, -4, 7, ('bark', 2)); v.box(-9, -11, 6, 10, -3, 8.4, ('fur_fox', 3))
    v.slab([(9, 2), (15, 2), (8, 34), (5, 34)], 'y', -1, 1, ('leather', 3)); v.slab([(-12, 2), (-9, 2), (-5, 34), (-7, 34)], 'y', -1, 1, ('leather', 3))
@prop('forest_pelts', foot=(3, 1), room=(0, 0, 0, 0), h=48)
def _(v):
    """Hides stretched to dry, ready to go."""
    for x in (-21, 0, 21): v.rod((x, -6, 0), (x, -6, 32), 1.2, ('bark', 3))
    v.rod((-23, -6, 30), (23, -6, 30), 1.1, ('bark', 3)); 
    for x, c in ((-10.5, ('fur_fox', 3)), (10.5, ('fur_cream', 3))):
        v.slab([(x - 7, 26), (x - 5, 20), (x - 8, 12), (x - 5, 7), (x - 2, 10), (x + 2, 10), (x + 5, 7), (x + 8, 12), (x + 5, 20), (x + 7, 26), (x + 2, 28), (x - 2, 28)], 'y', -7, -5, c); v.slab([(x - 3, 23), (x - 3, 13), (x + 3, 13), (x + 3, 23)], 'y', -5.5, -4.5, lt(c))
        for a, b in ((-7, 26), (7, 26), (-8, 12), (8, 12)): v.rod((x + a, -5, b), (x + (a / 7.) * 10, -5, b + (4 if b > 20 else -2)), .72, ('straw', 3), shaded=False)
@prop('forest_hoop', room=(1, 1, 0, 0), h=48)
def _(v):
    """A hide laced into a hoop, a blimp painted on it."""
    v.rod((-6, -7, 0), (-1, -7, 42), 1.3, ('bark', 3)); v.rod((6, -7, 0), (1, -7, 42), 1.3, ('bark', 3)); v.ycyl(-6, -4, 0, 25, 13, ('bark', 2)); v.ycyl(-5, -3.4, 0, 25, 11.4, ('fur_cream', 3)); icon(v, .5, -3.4, 19, 'big', ('petal_red', 3), ('leather', 2), ('leather', 1))
    for i in range(10): a = i / 10. * TAU; v.box(math.cos(a) * 11.6 - .5, -4, 25 + math.sin(a) * 11.6 - .5, math.cos(a) * 11.6 + 1, -2.6, 25 + math.sin(a) * 11.6 + 1, ('straw', 4), flat=True)
    for x, c in ((-9, 'petal_blue'), (9, 'petal_red')): v.rod((x, -5, 16), (x * 1.1, -5, 8), .8, (c, 3), shaded=False)
LEAFS = [('.4.|343|.2.', 'leaf_autumn'), ('43|.3', 'leaf_autumn'), ('.4|33', 'leaf_gold'), ('4.|34', 'leaf_red'), ('34', 'bark')]
def forest_floor(g, m, seed=1, soil='soil', litter=60):
    g.turf(m, soil); g.patches(m, 22, seed, .38, .62); g.rim(m, 'soil', 1.5, broken=.25, seed=seed); g.fringe(m, 'forest', seed, 3, .6); g.strew(m, LEAFS, litter, seed, gap=10)
def logslice(g, x, y, r, seed=1):
    """A slice of a log set in the ground for a step."""
    m = g.ell(x, y, r, r * .9, 1.2, seed, size=9); g.add(shift(m, 1, 1) & ~m, -1.0); g.put(m, 'bark', 2); q = g.ell(x, y, r - 1.6, r * .9 - 1.6, 1.0, seed, size=9); g.put(q, 'wood_light', 3); d = np.hypot(g.X - x, (g.Y - y) / .9) + (g.n(9, seed) - .5) * 2.4; g.put(q & (d % 3 < 1), 'wood_light', 2); g.put(q & (g.edge(q, 0, 1) | g.edge(q, 1, 0)), 'wood_light', 4)
    if seed % 3 == 0: g.crack(q, x, y, seed, r - 1, seed, 'wood', 1, lit=0)

@makes('forest', 0)
def _(Y):
    """The great oak: a deck round its trunk, a basket on ropes to go up in, a door at its foot."""
    g = Y.g; cx, cy = 16, -16; a = np.arctan2(g.Y - cy, g.X - cx); r = np.hypot(g.X - cx, (g.Y - cy) * 1.25)
    star = r + 9 * np.sin(a * 7 + 1.2) + 4 * np.sin(a * 11) + (g.n(22, 3) - .5) * 16; F = (star < 74) | g.mouth([(-90, 4), (-50, 6), (10, 8)], 34, 24, 4, 5) | g.ell(-52, 44, 40, 22, 6, 8); forest_floor(g, F, 4, litter=70); moss_ = g.ell(cx, cy, 58, 44, 8, 9) & (g.n(13, 10) > .52) & F; g.turf(moss_, 'forest', .5); g.fringe(~moss_ & F & grow(moss_, 3), 'forest', 12, 2, .5)
    rr = np.random.RandomState(2)                                               # the roots, running out over the ground
    for i in range(13):
        t = -.12 * math.pi + i / 12. * 1.24 * math.pi if i < 9 else rr.uniform(-1, -.1) * math.pi; x, y = cx + math.cos(t) * 24, cy + math.sin(t) * 18; w = rr.uniform(5, 7.4); L = rr.uniform(38, 66); q = t
        pts = [(x, y)]
        for _ in range(int(L / 8)): q += rr.uniform(-.34, .34); x += math.cos(q) * 8; y += math.sin(q) * 6.6; pts.append((x, y))
        D, T, Q = g.along(pts); wide = w * (1 - T / L) * .5 + .6; m = D < wide; g.add(shift(m, 1, 2) & ~m, -1.0); g.put(m, 'bark', 3); g.put(m & (Q < 0) & (D > wide * .35), 'bark', 4); g.put(m & (Q > 0) & (D > wide * .35), 'bark', 2); g.put(m & (np.floor(T / 5.) % 3 == 0) & (D < 1), 'bark', 2)
    for i, (x, y, s_) in enumerate(((-84, 6, 9), (-62, 2, 8), (-41, 9, 9), (-22, 4, 8), (-34, 28, 7), (-50, 42, 9), (-70, 50, 7), (54, 26, 8), (72, 36, 7))): logslice(g, x, y, s_, i + 3)
    g.strew(g.ell(cx, cy, 96, 72) & ~F, LEAFS + [('.a.|aba|.2.', 'grass_forest', 'petal_white'), ('5.5|.4.', 'grass_forest')], 40, 14, gap=14); g.kind('soil', F)
    d = Y.model(-112, -80, 176, 32, 212); B = ('bark', 3); z = 44
    for t in [q * math.pi for q in (.02, .11, .21, .31, .69, .79, .89, .98)]: i = int(t * 9); ln = 13 + 7 * rnd(i, 2); d.line3([(cx + math.cos(t) * 17, cy + math.sin(t) * 13, 15), (cx + math.cos(t) * 23, cy + math.sin(t) * 18, 6), (cx + math.cos(t + .1) * (24 + ln), cy + math.sin(t + .1) * (17 + ln * .7), 0)], 4.6, B if i % 2 else dk(B), r2=1.4)
    d.bark(cx, cy, 20, 0, 150, B, ry=15, taper=.30, seed=3, ribs=17, moss=MOSS)
    d.slab([(cx - 7, 0), (cx + 7, 0), (cx + 7, 16), (cx + 4, 21), (cx, 23), (cx - 4, 21), (cx - 7, 16)], 'y', cy + 12, cy + 16, ('wood', 3)); d.slab([(cx - 5, 0), (cx + 5, 0), (cx + 5, 15), (cx + 3, 19), (cx, 21), (cx - 3, 19), (cx - 5, 15)], 'y', cy + 15, cy + 17, ('leaf_red', 2)); d.box(cx - 2, cy + 16, 12, cx + 2, cy + 17.6, 16, ('light_warm', 2), glow=True); d.box(cx + 3, cy + 17, 7, cx + 4, cy + 18, 8, ('brass', 4), flat=True)
    for i in range(12): t = (i + .5) / 12. * TAU; d.rod((cx + math.cos(t) * 17, cy + math.sin(t) * 12, z - 20), (cx + math.cos(t) * 34, cy + math.sin(t) * 24, z - 3), 1.3, ('wood', 2))
    ring = [(cx + math.cos(t) * 39, cy + math.sin(t) * 28) for t in np.linspace(0, TAU, 33)][:-1]; d.slab(ring, 'z', z - 3, z - 1, OAK); d.slab(ring, 'z', z - 1, z, OAKL)
    for t in np.linspace(0, TAU, 40): d.rod((cx + math.cos(t) * 20, cy + math.sin(t) * 15, z - .5), (cx + math.cos(t) * 38, cy + math.sin(t) * 27, z - .5), .72, OAK, shaded=False)
    d.bark(cx, cy, 20 * .91, z, 150, B, ry=15 * .91, taper=.22, seed=8, ribs=15, moss=None)
    P = [(cx + math.cos(t) * 37.5, cy + math.sin(t) * 26.5) for t in np.linspace(0, TAU, 25)][:-1]
    for i, (x, y) in enumerate(P):
        x2, y2 = P[(i + 1) % len(P)]; d.post(x, y, z, z + 9, OAK, 1)
        if not (x > 48 and y < -8): d.rod((x, y, z + 9), (x2, y2, z + 9), .9, OAKL, shaded=False); d.rod((x, y, z + 5), (x2, y2, z + 5), .72, OAK, shaded=False)
    d.deck(52, -30, 70, -16, z, OAKL, 2, 5, 'y', OAK)                           # the plank across to the blimp
    d.line3([(6, -10, 96), (-2, -4, 86), (-24, -2, 83)], 2.2, B, r2=1.2)
    for x in (-14.6, -2): d.rod((x, 4, 12), (x, 4, 81), .8, ('straw', 3), shaded=False)
    d.ycyl(1, 5, -8.3, 81, 4, ('wood', 2)); d.ycyl(4, 6, -8.3, 81, 1.4, ('iron', 3)); d.drum(-8.3, 3, 9, 0, 9, ('straw', 2), .62)      # the basket
    for q in (1, 4, 7): d.drum(-8.3, 3, 9.5, q, q + 1.4, ('straw', 3), .62)
    d.drum(-8.3, 3, 10, 9, 10.6, ('straw', 4), .62); d.drum(-8.3, 3, 7.8, 9.4, 11, ('wood', 2), .62)
    for t0, t1, zz in ((.96, 1.5, 118), (.1, -.5, 122), (.55, .2, 126)): d.line3([(cx + math.cos(t0 * math.pi) * 13, cy + 6, zz - 14), (cx + math.cos(t0 * math.pi) * 30, cy + 8, zz + 2), (cx + math.cos(t0 * math.pi) * 48, cy + 8, zz + 8)], 4.4, B, r2=1.8)
    d.crown(cx, cy, 158, 58, 26, 28, ('leaf_dark', 3), 46, (11, 17), 5, ('leaf_dark', 5))
    for x, zz in ((-30, 118), (56, 122), (22, 116)): d.rod((x, 0, zz + 16), (x, 0, zz + 7), .72, ('straw', 3), shaded=False); d.lantern(x, 0, zz, 5, 6)
    Y.set_dock(d); Y.moor(102, -60, 'r', 22)
    for x, zz in ((-30, 118), (56, 122), (22, 116)): Y.lamp('lantern', x, -zz - 3, .8)
    Y.nose((190, -46), 6, 'vine'); Y.rope((-26, -10), (54, -61), 2, 'vine'); Y.put('forest_lamp', 190, -8, True); Y.wall((-2, -2), (3, -1), (3, -2))
    Y.put('forest_leanto', -72, 76); Y.put('forest_wood', 82, 14); Y.put('forest_baskets', 114, 20); Y.put('forest_sign', -46, -32); Y.put('forest_lamp', -132, 20); Y.put('forest_lamp', -34, 68, True); Y.put('forest_block', 88, 52)
    Y.who(-78, 78, 'villager_d', ['Going up in the basket is the best part.', 'Nobody knows how old this oak is. Older than Inkhaven, for sure.'], 'the traveler', sit=True); Y.who(44, 30, 'villager_m12', ['Hop in the basket. I turn the crank and up you go.', 'The door? That is my office. Mind the roots.'], 'the porter')

@makes('forest', 1)
def _(Y):
    """The stump: as wide as a room, steps cut into it, sawdust all round, and the trunk that stood on it lying alongside."""
    g = Y.g; cx, cy = 15, -14; F = g.ell(cx + 4, cy + 14, 104, 74, 10, 31, 2.3) | g.mouth([(128, -22), (84, 10), (20, 14)], 36, 26, 5, 32); forest_floor(g, F, 33, litter=26)
    dust = g.ell(cx, cy + 6, 66, 48, 9, 34) & (g.n(9, 35) > .36); dust2 = g.ell(cx, cy + 6, 92, 66, 9, 36) & (g.n(8, 37) > .60) & F; g.put(dust | dust2, 'wood_light', 3); g.patches(dust | dust2, 14, 38, .4, .6); g.put(g.edge(dust, 0, -1), 'wood_light', 2); g.add(shift(dust, 0, 1) & ~dust & ~dust2, -.5)
    g.strew(F, [('45|.3', 'wood_light'), ('54|3.', 'wood_light'), ('.4|54', 'wood_light'), ('3.|.4', 'bark')], 110, 39, gap=8)
    for i, (x, y, r) in enumerate(((112, -10, 9), (92, 4, 8), (72, 10, 9), (52, 18, 8), (34, 20, 7))): logslice(g, x, y, r, i + 5)
    g.kind('soil', F); d = Y.model(h=140); h = 30; B = ('bark', 3)
    for i in range(11): t = (.0 + i / 10.) * math.pi; ln = 8 + 6 * rnd(i, 4); d.line3([(cx + math.cos(t) * 27, cy + math.sin(t) * 18, 12), (cx + math.cos(t) * 32, cy + math.sin(t) * 22, 5), (cx + math.cos(t) * (32 + ln), cy + math.sin(t) * (22 + ln * .5), 0)], 5, B if i % 2 else dk(B), r2=1.6)
    d.bark(cx, cy, 31, 0, h, B, ry=21, seed=5, ribs=23, moss=MOSS); d.cyl(cx, cy, 31, h - 2, h, ('bark', 2), ry=21)
    g2 = d._sub(cx - 32, cy - 22, h - 1, cx + 32, cy + 22, h + 1); sl, (X, Yy, Z) = g2; q = np.hypot((X - cx - 3) / 29.4, (Yy - cy + 1) / 19.6); wob = q + .02 * np.sin(np.arctan2(Yy - cy, X - cx) * 5) + .012 * np.sin(np.arctan2(Yy - cy, X - cx) * 9); inside = (np.hypot((X - cx) / 29.2, (Yy - cy) / 19.4) < 1) & (Z >= h - 1) & (Z < h); d._put(sl, inside, ('wood_light', 4), flat=True); d._put(sl, inside & ((wob * 13) % 1 < .26), ('wood_light', 3), flat=True); d._put(sl, inside & (q < .07), ('wood', 3), flat=True); d._put(sl, inside & (np.abs((X - cx) * .5 + (Yy - cy) * .9 - 2) < .7) & (X > cx - 4), ('wood', 3), flat=True)
    d.cutaway(-1, -4, 0, 18, 16, h + 1); d.steps(-1, 18, -13, 5, 6, 5, ('wood_light', 4)); d.box(-2.4, -4, 0, -1, 6, 20, ('wood', 2)); d.box(18, -4, 0, 19.4, 6, 20, ('wood', 2))
    for x, y, zz, r in ((-14, 0, 15, 6), (-10, 3, 9, 5), (-17, -3, 21, 4.4), (43, -3, 12, 5)): d.ell(x, y, zz, r, r * .7, 2, ('fur_cream', 3), z0=zz); d.ell(x, y + .4, zz + .4, r * .8, r * .55, 1.2, ('bark_pale', 4))
    d.rail((21, -31, h), (45, -18, h), 8, OAK, 8); d.rail((-13, -22, h), (4, -34, h), 8, OAK, 8); d.post(45, -10, h, h + 30, ('bark', 3), 1.5); d.rod((45, -10, h + 28), (51, -10, h + 28), .9, ('bark', 3), shaded=False); d.lantern(51, -10, h + 17, 5, 6); d.rod((51, -10, h + 24), (51, -10, h + 28), .72, ('iron', 2), shaded=False)
    Y.set_dock(d); Y.moor(40, -48, 'l', 14); Y.lamp('lantern', 51, -61); Y.put('forest_hollowlog', -92, 4); Y.nose((-60, -34), 6, 'vine'); Y.rope((-60, -49), (128, -46), 4, 'vine'); g.stamp(128, -44, '.3.|.2.|121', 'bark')
    Y.put('forest_planks', 78, -10); Y.put('forest_planks', 88, -34); Y.put('forest_block', 62, 48); Y.put('forest_wood', -44, 56); Y.put('forest_sign', 118, 34); Y.put('forest_lamp', -54, 32); Y.put('forest_baskets', -8, 60)
    Y.who(-100, 6, 'villager_c', ['It fell in a storm. We only cut it up.', 'I counted the rings once. I lost my place at four hundred.'], 'the woodcutter', sit=True); Y.who(48, 28, 'villager_m40', ['Boards for the Card Hall. They go on first.', 'Up the steps. They are cut deep, you will not slip.'], 'the porter')

@makes('forest', 2)
def _(Y):
    """The lookout: a hunters' tower of lashed poles among the pines, a fire in a ring of stones, a road of split logs."""
    g = Y.g; F = g.poly([(-84, 60), (-60, 20), (-36, -40), (20, -62), (84, -48), (112, 0), (96, 48), (30, 70), (-30, 58), (-66, 84)], 9, 51); g.turf(F, 'forest', -.5); needles = F & (g.n(11, 52) > .40); g.put(needles, 'bark', 3); g.patches(needles, 12, 53, .42, .58); g.add(needles & (g.n(4, 54, 1) > .62), .5); g.rim(needles, 'bark', 2, broken=.45, seed=5); g.strew(F, [('4..|.4.|..3', 'bark_pale'), ('..4|.3.', 'bark_pale'), ('44.|..3', 'leaf_autumn'), ('.3|4.', 'bark')], 150, 55, gap=7)
    pts = [(-104, 70), (-70, 44), (-34, 20), (8, 10)]; D, T, Q = g.along(pts); w = 13; road = D < w; k = np.floor(T / 7.).astype(int); f = T - k * 7; ln = np.array([w - 2.5 * rnd(i, 8) for i in range(k.max() + 1)])[k]; logs = (D < ln) & (T > 0) & (T < sum(math.dist(a, b) for a, b in zip(pts, pts[1:])))       # split logs, side by side
    g.turf(grow(logs, 2), 'soil', -.5); g.put(logs, 'bark_pale', 3); g.put(logs & (f < 1), 'bark', 1); g.put(logs & (f >= 1) & (f < 2.2), 'bark_pale', 4); g.put(logs & (f > 5.4), 'bark', 3); g.put(logs & (D > ln - 1.4), 'wood_light', 3); tone = np.array([rnd(i, 21) for i in range(k.max() + 1)])[k]; g.add(logs & (tone > .7), -.5); g.fringe(logs, 'forest', 56, 2, .4)
    pit = g.ell(66, 30, 20, 15, 2, 57); g.turf(pit, 'soil', -1.0); g.rim(pit, 'soil', 1, broken=.2); g.kind('soil', F); g.kind('path', logs)
    g.stones(g.ell(66, 30, 24, 18) & ~g.ell(66, 30, 12, 8), g.ringed(66, 30, 13, 18, 7, 9, 5), 'stone', 3.5, 6, (-.5, 0, .5))
    d = Y.model(-80, -80, 128, 16, 150); z = 64; B = ('bark', 3)
    for (x, y, a, b) in ((-15, -2, -5, -10), (47, -2, 37, -10), (-15, -34, -5, -28), (47, -34, 37, -28)): d.rod((x, y, 0), (a, b, z + 40), 2.0, B if y > -10 else dk(B)); d.cyl(x, y, 3, 0, 1, ('stone', 3))
    for zz in (18, 42):
        k = zz / 104.; x0, x1, y0 = -15 + 10 * k, 47 - 10 * k, -2 - 8 * k; d.rod((x0 - 3, y0 + 1, zz), (x1 + 3, y0 + 1, zz), 1.3, ('bark', 3)); 
        for x in (x0, x1): d.box(x - 2, y0, zz - 2, x + 2, y0 + 3, zz + 2, ('straw', 3))
    d.rod((-13, -1, 20), (39, -6, 60), 1.1, dk(B)); d.rod((45, -1, 20), (-6, -6, 60), 1.1, dk(B))
    d.deck(-12, -34, 62, -3, z, ('bark_pale', 4), 3, 5, 'x', ('bark', 3)); d.ladder(8, 2, 0, z + 4, ('bark', 3), 10, 4)
    d.rail((-11, -4, z), (2, -4, z), 9, B, 7); d.rail((14, -4, z), (61, -4, z), 9, B, 9); d.rail((-11, -33, z), (-11, -5, z), 9, B, 9)
    for i in range(3):                                                          # the roof: three skirts of fir
        rr = np.random.RandomState(60 + i); zz = z + 34 + i * 10; k = 1 - i * .27
        for t in np.linspace(0, TAU, int(46 * k)): d.rod((16 + math.cos(t) * 10 * k, -19 + math.sin(t) * 8 * k, zz + 12), (16 + math.cos(t) * 36 * k, -19 + math.sin(t) * 23 * k, zz - 2 + rr.uniform(-1.5, 1.5)), 2.0, [('leaf_dark', 3), ('leaf_dark', 2), ('leaf_dark', 4)][rr.randint(3)], r2=1.0)
    d.rod((16, -19, z + 60), (16, -19, z + 76), 1, B); d.flag(17, -19, z + 76, 14, 9, [('petal_red', 3), ('petal_red', 3), ('petal_white', 3)])
    d.rod((56, -4, z), (56, -4, z + 30), 1.2, B); d.rod((56, -4, z + 28), (61, -4, z + 28), .8, B, shaded=False); d.lantern(61, -4, z + 17, 5, 6); d.rod((61, -4, z + 24), (61, -4, z + 28), .72, ('iron', 2), shaded=False)
    Y.set_dock(d); Y.moor(92, -84, 'r', 40); Y.lamp('lantern', 61, -88); Y.nose((166, -44), 5, 'vine'); Y.put('forest_lamp', 166, -10, True); Y.wall((3, -1), (3, -2))
    Y.put('campfire', 66, 36); Y.put('forest_hut', 112, 4); Y.put('forest_pelts', -54, -6); Y.put('forest_hoop', -90, 26); Y.put('forest_wood', 30, 62); Y.put('forest_baskets', 72, 66); Y.smoke('smoke', 66, 6, 1.0)
    Y.who(100, 26, 'villager_f', ['You can see three landings from the top. On a clear day, four.', 'Shh. There was a stag by the pines a minute ago.'], 'the hunter', sit=True); Y.who(34, 16, 'villager_m26', ['Climb slowly and hold on with both hands.', 'Hides to Inkhaven, coal to the forge, you to wherever you like.'], 'the porter')


# ==================================================================== the Harvest Fields
RED, TRIM, PUMP = ('cloth_red', 2), ('petal_white', 2), ('leaf_autumn', 4)
def pumpkin(v, x, y, z, r, col=PUMP, stem=True, squash=.80, deep=None, n=None):
    """A pumpkin: one round body, its ribs running from the stem to the foot, a dimple at the top."""
    rx, ry, rz = r, deep or r * .72, r * squash; n = n or (14 if r > 12 else 12 if r > 6 else 9); g = v._sub(x - rx - 2, y - ry - 2, z, x + rx + 2, y + ry + 2, z + rz * 2 + 2); sl, (X, Y, Z) = g; cz = z + rz * .94
    U, W, Q = (X - x) / rx, (Y - y) / ry, (Z - cz) / rz; ph = np.arctan2(W, U); rib = np.abs(np.cos(ph * n / 2.)); rho = np.hypot(U, W); lim = (.93 + .08 * rib) ** 2; dim = .22 * np.exp(-(rho / .30) ** 2); m = rho ** 2 + (Q + np.where(Q > 0, dim, 0)) ** 2 <= lim; nr = (U / rx * .9, W / ry, Q / rz)
    v._put(sl, m, col, nrm=nr); v._put(sl, m & (rib < (.30 if r > 12 else .36)), dk(col), nrm=nr); v._put(sl, m & (rib < (.12 if r > 12 else .16)), dk(col, 2), nrm=nr); v._put(sl, m & (rib > .90) & (U < .35) & (Q > -.2), lt(col), nrm=nr)
    if stem: t = z + rz * 1.72; v.line3([(x, y, t), (x + r * .05, y, t + r * .22), (x + r * .24, y, t + r * .36)], max(.8, r * .12), ('leaf', 2)); v.ell(x, y, t + .4, max(1.4, r * .26), max(1., r * .18), max(.8, r * .08), ('leaf', 3))
FACE = ["d2d...d2d", "222d.d222", "dddd.dddd", ".........", "2dd2d2dd2", "d2222222d", ".dd2d2dd."]; FACE5 = ["2d.d2", "dd.dd", ".....", "2d2d2", "d222d"]
def carved(v, x, y, z, r):
    """The face of a lantern cut into it, lit from within."""
    pumpkin(v, x, y, z, r, ('leaf_autumn', 3)); q = FACE if r >= 6 else FACE5; v.box(x - 1, y - 1, z + r, x + 1, y + 1, z + r + 1, ('light_warm', 2), glow=True); v.decal(x, y + r * .72, z + r * .8 * .94 - len(q) / 2. + (3 if r >= 6 else 2), q, {'2': ('petal_yellow', 4), '1': ('fire', 3), 'd': ('leaf_red', 0)})
def sheaf(v, x, y, h=20, col=('wheat', 4), seed=1, r=3.4):
    q = np.random.RandomState(seed)
    for i in range(17): a = q.rand() * TAU; e = q.rand(); v.rod((x + math.cos(a) * r * e, y + math.sin(a) * r * .6 * e, 0), (x + math.cos(a) * r * 1.5 * e + q.uniform(-.6, .6), y + math.sin(a) * r * .8 * e, h * q.uniform(.8, 1.06)), .8, [dk(col), col, col, lt(col)][q.randint(4)], shaded=False)
    v.cyl(x, y, r * .95, h * .44, h * .44 + 2, ('leather', 3), ry=r * .7)
@prop('autumn_booth', foot=(3, 1), room=(1, 1, 1, 0), h=72)
def _(v):
    """The cider booth: benches under a shingle roof, a sheaf at each post."""
    v.box(-22, -22, 0, 22, -19, 40, ('wood', 3), seam=('x', 6)); v.box(-22, -20, 26, 22, -15, 28, OAKL); 
    for i in range(6): v.drum(-17 + i * 7, -17, 2.4, 28, 33, [('clay', 3), ('clay', 4), ('gold', 3)][i % 3]); v.drum(-17 + i * 7, -17, 1.2, 33, 35, OAKL)
    for x in (-22, 22): v.post(x, -3, 0, 41, ('wood', 2), 1.7)
    v.xcyl(8, 19, -14, 6, 5.6, OAKL); v.xcyl(10, 11, -14, 6, 6, ('iron', 3)); v.xcyl(16, 17, -14, 6, 6, ('iron', 3)); v.box(-19, -10, 6, 6, -3, 8, OAKL, seam=('y', 4)); v.box(-18, -9, 0, -16, -4, 6, ('wood', 2)); v.box(3, -9, 0, 5, -4, 6, ('wood', 2))
    for i in range(7): y = -24 + i * 4; z = 40 + (i if i < 4 else 6 - i) * 4.0; v.box(-28, y, z - 2, 28, y + 4, z + 2.4, ('petal_red', 1) if i % 2 else ('clay', 2), seam=('x', 7, i * 3))
    v.box(-29, -11, 53, 29, -8, 55.4, ('clay', 3)); v.rod((-25, 0, 40), (25, 0, 40), 1.4, ('wood', 3)); sheaf(v, -24, -1, 24, seed=3); sheaf(v, 24, -1, 24, seed=4)
@prop('autumn_cider', foot=(2, 1), room=(0, 0, 1, 0), h=40)
def _(v):
    for x, y, z in ((-8, -7, 0), (7, -8, 0), (-1, -9, 13)): v.barrel(x, y, z, 6.4, 12, ('wood_light', 3), ('iron', 3)); 
    for x, y, z in ((-8, -1.6, 4), (7, -2.6, 4), (-1, -3.6, 17)): v.ball(x, y, z + 2, 2, ('petal_red', 3)); v.box(x, y + 1, z + 4, x + 1, y + 2, z + 5, ('leaf', 4), flat=True)
@prop('autumn_pumpkins', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v): pumpkin(v, -8, -8, 0, 7.4); pumpkin(v, 7, -9, 0, 6.4, ('leaf_autumn', 3)); pumpkin(v, 1, -3, 0, 4.4, ('leaf_gold', 3)); pumpkin(v, -1, -9, 9, 5.4, ('leaf_autumn', 4))
@prop('autumn_corn', foot=(2, 1), room=(0, 0, 1, 0), h=32)
def _(v):
    v.box(-15, -13, 0, 3, -3, 8, ('wood', 2)); 
    for z in (0, 4): v.box(-15, -3.6, z, 3, -2, z + 3, OAKL)
    for i in range(6): x = -13 + i * 2.8; v.rod((x, -9, 9), (x + 2, -4, 10 + (i % 2)), 1.7, ('petal_yellow', 3) if i % 3 else ('petal_yellow', 2)); v.rod((x, -9, 9), (x - .6, -11, 10), 1.6, ('leaf', 4))
    v.sack(10, -8, 0, 5, 10, ('straw', 4)); v.sack(12, -3, 0, 3.6, 7, ('straw', 3)); v.box(7, -4, 4, 12, -3.4, 7, ('leaf_autumn', 3), flat=True)
@prop('autumn_sign', room=(1, 1, 0, 0), h=48)
def _(v):
    v.post(-9, -7, 0, 38, ('wood', 2), 1.6, ('wood', 4)); v.rod((-9, -7, 35), (13, -7, 35), 1.1, ('wood', 2)); v.rod((-9, -7, 27), (-2, -7, 35), .9, ('wood', 2), shaded=False)
    for x in (-3, 9): v.rod((x, -6, 35), (x, -6, 31), .72, ('iron', 3), shaded=False)
    v.box(-8, -7, 17, 14, -5, 31, OAKL); v.box(-8, -7, 30, 14, -5, 31, lt(OAKL)); v.box(-8, -5.4, 17, 14, -4.6, 18, ('wood', 3)); icon(v, 3.5, -5, 18, 'big', ('leaf_autumn', 4), ('petal_red', 3), ('wood', 1)); pumpkin(v, -4, -3, 0, 4, ('leaf_autumn', 4)); sheaf(v, -11, -4, 15, seed=5, r=2.6)
@prop('autumn_lantern', room=(0, 0, 0, 0), h=40, light='torch')
def _(v): v.bark(0, -7, 4, 0, 15, ('bark', 3), ry=3, ribs=6); v.cyl(0, -7, 4.4, 14, 15.6, ('wood_light', 3), ry=3.2); carved(v, 0, -7, 15.6, 6.6); v.tuft(-3, -3, 4, ('leaf_gold', 3), seed=2); v.tuft(4, -3, 3, ('leaf_gold', 2), seed=5)
@prop('autumn_roller', foot=(2, 1), room=(1, 1, 0, 0), h=32)
def _(v):
    """The stone roller that treads the grain out, its shaft for the ox."""
    v.xcyl(-14, 10, -8, 7, 7, ('stone_warm', 3)); 
    for x in range(-13, 10, 4): v.xcyl(x, x + 1, -8, 7, 7.4, ('stone_warm', 2))
    for x in (-16, 11): v.box(x, -9, 5, x + 2, 1, 9, ('wood', 2))
    v.rod((-15, 1, 7), (12, 1, 7), 1.1, ('wood', 3)); v.rod((-2, 1, 7), (16, 1, 3), 1.2, ('wood', 3)); v.rod((16, 1, 3), (24, 1, 1), 1.1, ('wood', 3))
@prop('autumn_tools', room=(1, 0, 0, 0), h=40)
def _(v):
    for i, x in enumerate((-6, 0, 6)): v.rod((x - 1, -4, 0), (x * .35, -7, 26), .9, ('wood_light', 3), shaded=False)
    for k in (-2, 0, 2): v.rod((-2.1 + k * .8, -7, 26), (-2.6 + k * 1.3, -7, 33), .72, ('iron', 3), shaded=False)
    v.rod((-5, -7, 26.5), (1, -7, 26.5), .72, ('iron', 3), shaded=False); v.box(-3, -7, 27, 4, -6, 29, ('wood', 2)); v.rod((2.4, -7, 26), (7, -6, 17), 1.2, ('wood', 3)); v.rod((-8, -8, 14), (8, -8, 14), 1, ('wood', 2)); v.post(-8, -8, 0, 15, ('wood', 2), 1.2); v.post(8, -8, 0, 15, ('wood', 2), 1.2)
@prop('autumn_bigpumpkin', foot=(4, 1), room=(1, 1, 1, 0), h=84, light='lamp', lit=(21, 1, 30))
def _(v):
    """The pumpkin that won the fair: big enough to wait inside."""
    x, y, z, r, rz = 0, -14, 0, 34, 27; pumpkin(v, x, y, z, r, PUMP, False, rz / 34., 17, 16)
    v.line3([(x, y, z + rz * 1.62), (x + 1, y, z + rz * 1.9), (x + 5, y, z + rz * 2.14), (x + 11, y, z + rz * 2.18)], 4.0, ('leaf', 2), r2=2.4); v.ell(x, y, z + rz * 1.66, 9, 6, 2.6, ('leaf', 3))
    v.cutaway(-15, -10, 0, 13, 12, 26); v.slab([(-16, 0), (14, 0), (14, 26), (10, 31), (-12, 31), (-16, 26)], 'y', -12, -9, ('leaf_red', 1)); v.box(-15, -9, 0, 13, 4, 3, ('leaf_autumn', 2)); v.box(-13, -9, 3, 11, -1, 8, ('wood', 2)); v.box(-14, -10, 8, 12, 0, 10, OAKL, seam=('y', 4))
    v.ycyl(-8, 1, 21.5, 30, 5, ('leaf_red', 1)); v.ycyl(-8, 1.6, 21.5, 30, 3.8, ('light_warm', 1), glow=True); v.box(21, 0, 26, 22, 2.6, 34, ('leaf_autumn', 2)); v.box(17.6, 0, 29.6, 25.4, 2.6, 30.6, ('leaf_autumn', 2)); v.line3([(10, -14, 54), (24, -10, 50), (33, -6, 38), (36, -2, 16), (42, 0, 1)], 1.2, ('leaf', 3)); v.ell(27, -7, 49, 6, 4, 2, ('leaf', 3)); v.ell(37, -1, 18, 4.4, 2.6, 2.6, ('leaf', 4)); v.ball(-9, -8, 24, 1.6, ('light_warm', 2), glow=True)
@prop('autumn_stook', room=(1, 1, 0, 0), h=48)
def _(v):
    q = np.random.RandomState(7)
    for i in range(30): a = q.uniform(-.1, 1.1) * math.pi; e = q.uniform(.7, 1); v.rod((math.cos(a) * 11 * e, -8 + math.sin(a) * 7 * e, 0), (math.cos(a) * 2 + q.uniform(-1, 1), -8 + math.sin(a) * 1.4, 30 + q.uniform(-2, 4)), 1.0, [('wheat', 2), ('wheat', 3), ('wheat', 4), ('straw', 3)][q.randint(4)], r2=.72, shaded=False)
    for i in range(9): a = i / 9. * TAU; v.rod((math.cos(a) * 1.6, -8, 32), (math.cos(a) * 7, -7 + math.sin(a) * 3, 36 + math.sin(a * 2) * 2), .8, ('wheat', 4) if i % 2 else ('wheat', 3), shaded=False)
    v.cyl(0, -8, 3.6, 25, 27, ('leaf_red', 3), ry=2.6)
@prop('autumn_stooktent', foot=(4, 1), room=(1, 1, 1, 0), h=84, light='lamp', lit=(0, -10, 28), far=.8)
def _(v):
    """Corn stalks leaned together, big enough to sit in."""
    q = np.random.RandomState(3)
    for ring_ in range(3):
        for i in range(56):
            a = i / 56. * TAU + ring_ * .06; x, y = math.cos(a) * 30, -13 + math.sin(a) * 14
            if abs(x) < 15 and y > -13: continue
            v.rod((x + q.uniform(-1, 1), y, 0), (math.cos(a) * 3, -13 + math.sin(a) * 2, 58 + q.uniform(-2, 3)), 1.5, [('wheat', 2), ('wheat', 3), ('wheat', 4), ('straw', 3), ('straw', 2)][q.randint(5)], r2=.8)
    v.slab([(-15, 0), (15, 0), (4, 42), (-4, 42)], 'y', -17, -15, ('wood_dark', 1))
    for s in (-1, 1): v.rod((s * 17, 0, 0), (s * 3, -9, 50), 1.6, ('wheat', 4), r2=1.0)
    for i in range(13): a = i / 13. * TAU; v.rod((math.cos(a) * 2, -13, 60), (math.cos(a) * 11, -12 + math.sin(a) * 5, 66 + math.sin(a * 3) * 2), .9, ('wheat', 4) if i % 2 else ('wheat', 3), shaded=False)
    v.cyl(0, -13, 5, 51, 54, ('leaf_red', 3), ry=3.6); bale(v, -11, -11, 0, 11, -2, 9, seed=5); v.rod((0, -10, 40), (0, -10, 33), .72, ('straw', 2), shaded=False); v.lantern(0, -10, 25, 4, 6, ('brass', 3))
@prop('autumn_rollsign', foot=(2, 1), room=(0, 0, 0, 0), h=36)
def _(v):
    """A roll of hay with a blimp painted on its end."""
    v.ycyl(-15, -2, 0, 14, 14, ('wheat', 3)); v.ycyl(-2, -1, 0, 14, 12.6, ('wheat', 4)); g = v._sub(-14, -1.6, 0, 14, 0, 28); sl, (X, Yy, Z) = g; d = np.hypot(X, Z - 14); a = np.arctan2(Z - 14, X); v._put(sl, (Yy < -1) & (Yy >= -2) & (d < 12.4) & ((d - a * 3.2 / TAU) % 3.2 < 1), ('wheat', 3), flat=True); icon(v, .5, -1, 8, 'big', ('petal_red', 3), ('leaf_autumn', 4), ('wood', 1)); v.tuft(-12, -2, 4, ('leaf_gold', 3), seed=4); v.tuft(12, -2, 4, ('leaf_gold', 3), seed=6)
def millstone(g, x, y, r, seed=1, ramp='stone', k=3.5, on=None):
    """An old millstone laid flat for a paver: a hole in the middle, grooves running out from it."""
    q = np.hypot(g.X - x, g.Y - y); a = np.arctan2(g.Y - y, g.X - x) + seed; m = (q <= r) & (on if on is not None else g.all); g.add(shift(m, 1, 1) & ~m, -1.0); g.put(m, ramp, k); n = 10; sec = (a / TAU * n) % 1; off = np.abs(((sec - .5) * TAU / n) * q + q * .22); g.put(m & (off < .7) & (q > r * .28) & (q < r - 1.6), ramp, k - 1); g.put(m & (q > r - 1.2) & (g.Y - y + (g.X - x) > 0), ramp, k - 1.5); g.put(m & (q > r - 1.2) & (g.Y - y + (g.X - x) <= 0), ramp, k + .5); g.put(q <= r * .2, 'soil', 1.5)
    if seed % 3 == 0: g.crack(m, x, y, seed, r * 1.2, seed, ramp, k - 2, lit=0)
CHAFF = [('4.4|.5.', 'wheat'), ('.45|4..', 'wheat'), ('55', 'wheat'), ('5.|.4', 'wheat'), ('4', 'wheat')]

@makes('autumn', 0)
def _(Y):
    """The threshing yard: a round stone floor under the grain, and the red barn with its ramp: the blimp ties up at the hay door."""
    g = Y.g; cx, cy, r0 = -92, 18, 50; F = g.poly([(-30, -44), (60, -40), (82, 0), (70, 46), (20, 58), (-44, 64), (-96, 70), (-146, 40), (-142, -14), (-96, -36)], 9, 61); g.turf(F, 'soil'); g.patches(F, 26, 62, .4, .6); g.rim(F, 'soil', 1.5, broken=.2); g.fringe(F, 'autumn', 63, 3, .6)
    m_ = g.mouth([(140, 100), (76, 44), (12, 12)], 36, 30, 4, 64); g.turf(m_, 'path'); g.rim(m_ & ~F, 'dirt', 3, broken=.3); g.patches(m_, 20, 65); g.fringe(m_ & ~F, 'autumn', 66, 3, .5); g.ruts([(140, 100), (76, 44), (24, 14)], m_, 14, 2.6, -1.0, 4)
    fl = g.ell(cx, cy, r0 + 3); g.turf(fl, 'soil', -1.0); g.stones(g.ell(cx, cy, r0 + 2), [(cx, cy, 7, 7, 0, 2.2)] + g.ringed(cx, cy, 8, r0 - 8, 9.6, 13, 6), 'stone_warm', 3.5, 7, (-.5, 0, 0, .5), ('soil', 1.5), crack=.08); g.stones(fl, g.ringed(cx, cy, r0 - 8, r0, 8, 16, 9), 'stone_warm', 3, 8, (-.5, 0), ('soil', 1.5))
    q = np.hypot(g.X - cx, g.Y - cy); a = np.arctan2(g.Y - cy, g.X - cx); straw = (q < r0 - 9) & (q > 14) & (np.sin(a * 2 + 1.0) > -.35) & (g.n(8, 67) > .40); g.put(straw, 'wheat', 3); g.add(straw & (np.floor(q / 2.6).astype(int) % 2 == 0) & (g.n(7, 68, 1) > .4), .5); g.add(straw & (np.floor((q + 1) / 5.).astype(int) % 3 == 0), -.5); e = g.edge(straw, 0, -1); g.put(e, 'wheat', 2)
    g.strew(F | m_ | fl, CHAFF, 150, 69, gap=8); g.strew(F & ~fl, LEAFS, 24, 70, gap=16); g.kind('soil', F); g.kind('tile', fl); g.kind('path', m_)
    d = Y.model(-64, -96, 128, 16, 150); x0, x1, y0, y1, zf = -36, 48, -80, -34, 14; xm = (x0 + x1) / 2.
    d.box(x0, y0, 0, x1, y1, zf, ('stone_warm', 3)); 
    for z in range(0, zf, 5): d.box(x0, y1 - 1, z, x1, y1 + .6, z + 1, ('stone_warm', 2)); 
    for i in range(14): z = 5 * (i % 3); d.box(x0 + 3 + i * 6, y1 - 1, z, x0 + 4 + i * 6, y1 + .6, z + 5, ('stone_warm', 2))
    d.box(x0, y0, zf, x1, y1, zf + 28, RED, seam=('x', 5)); hip = [(x0, zf + 28), (x1, zf + 28), (x1 - 13, zf + 50), (xm, zf + 62), (x0 + 13, zf + 50)]; d.slab(hip, 'y', y0, y1, RED)
    for x in range(int(x0), int(x1), 5): 
        zz = zf + 28 + (min(x - x0, x1 - x) / 13. * 22 if min(x - x0, x1 - x) < 13 else 22 + (min(x - x0, x1 - x) - 13) / 29. * 12); d.box(x, y1 - 1, zf + 28, x + 1, y1, min(zz, zf + 61) - 1, dk(RED))
    for (a_, b_) in zip([(x0 - 4, zf + 24), (x0 + 11, zf + 51), (xm, zf + 65)], [(x0 + 11, zf + 51), (xm, zf + 65), None][:2]):        # the roof, both slopes: shingles in courses
        for s_ in (0, 1):
            n = int(math.dist(a_, b_) / 1.0)
            for i in range(n + 1):
                t = i / n; x = a_[0] + (b_[0] - a_[0]) * t; z = a_[1] + (b_[1] - a_[1]) * t; x = x if s_ == 0 else 2 * xm - x; d.box(x - 1, y0 - 3, z - 3, x + 1, y1 + 4, z, ('clay', 2) if i % 4 else ('clay', 1), seam=('y', 6, (i // 4) * 3))
            d.box((a_[0] if s_ == 0 else 2 * xm - a_[0]) - 1, y1 + 3, a_[1] - 3, (a_[0] if s_ == 0 else 2 * xm - a_[0]) + 1, y1 + 5, a_[1], TRIM)
            for i in range(n + 1): t = i / n; x = a_[0] + (b_[0] - a_[0]) * t; z = a_[1] + (b_[1] - a_[1]) * t; x = x if s_ == 0 else 2 * xm - x; d.box(x - 1, y1 + 3, z - 3, x + 1, y1 + 5, z + .6, TRIM)
    d.box(xm - 2, y0 - 3, zf + 63, xm + 2, y1 + 5, zf + 66, ('clay', 3))
    for x in (x0, x1 - 2): d.box(x, y1 - 1, zf, x + 2, y1 + 1, zf + 27, TRIM)
    d.box(x0, y1 - 1, zf + 26, x1, y1 + 1, zf + 28, TRIM); d.box(-10, y1 - 4, zf, 26, y1, zf + 24, ('wood_dark', 1)); d.box(-12, y1 - 1, zf + 23, 28, y1 + 1, zf + 25, TRIM)
    for s_, a_ in ((-1, -12), (1, 26)):                                          # the doors, folded back
        d.box(a_, y1, zf, a_ + 2, y1 + 1.6, zf + 24, TRIM)
        b_ = a_ - 14 if s_ < 0 else a_ + 2; d.box(b_, y1, zf, b_ + 14, y1 + 1.4, zf + 23, lt(RED), seam=('x', 4)); d.rod((b_ + 1, y1 + 2, zf + 2), (b_ + 13, y1 + 2, zf + 21), .9, TRIM, shaded=False); d.rod((b_ + 13, y1 + 2, zf + 2), (b_ + 1, y1 + 2, zf + 21), .9, TRIM, shaded=False)
    hayheap(d, 18, y1 - 1, zf, 7, 3, 9, 3); d.lantern(-3, y1 - 1, zf + 13, 4, 5); d.box(xm - 7, y1 - 1, zf + 34, xm + 7, y1 + 1, zf + 49, TRIM); d.box(xm - 5, y1, zf + 35, xm + 5, y1 + 1.6, zf + 48, ('wood_dark', 1)); hayheap(d, xm, y1 + 1, zf + 35, 5, 2, 6, 5)
    d.rod((xm, y1 - 2, zf + 56), (xm, y1 + 12, zf + 56), 1.6, ('wood', 2)); d.ycyl(y1 + 9, y1 + 11, xm, zf + 52, 2.4, ('iron', 3)); d.rod((xm, y1 + 10, zf + 50), (xm, y1 + 10, zf + 30), .72, ('straw', 3), shaded=False); bale(d, xm - 6, y1 + 6, zf + 22, xm + 6, y1 + 14, zf + 30, seed=14)
    for i in range(34):                                                          # the ramp
        z = zf * (i + 1) / 34.; y = 0 - i; d.box(-9, y - 1, 0, 25, y, z, ('stone_warm', 3) if i % 6 else ('stone_warm', 2)); d.box(-7, y - 1, z - 1, 23, y, z + .4, ('dirt', 4) if i % 6 else ('dirt', 3)); d.box(-11, y - 1, 0, -8, y, z + 3, ('stone_warm', 4) if (i // 5) % 2 else ('stone_warm', 3)); d.box(24, y - 1, 0, 27, y, z + 3, ('stone_warm', 4) if (i // 5) % 2 else ('stone_warm', 3))
    for x in (-9.5, 25.5): d.cyl(x, -2, 3, 0, 9, ('stone_warm', 3), ry=2.4); carved(d, x, -2, 9, 4.6)
    zg = 34; d.deck(48, -70, 98, -50, zg, OAKL, 3, 5, 'x', OAK); d.box(46, -66, zg, 49, -54, zg + 20, ('wood_dark', 1))
    for x in (66, 95): d.post(x, -52, 0, zg - 2, ('wood', 2), 1.7); d.post(x, -68, 0, zg - 2, ('wood', 2), 1.7)
    d.rod((66, -51, zg - 14), (80, -51, zg - 3), 1, OAK, shaded=False); d.rod((95, -51, zg - 14), (81, -51, zg - 3), 1, OAK, shaded=False); d.rail((49, -51, zg), (97, -51, zg), 8, OAK, 8); d.rail((97, -69, zg), (97, -51, zg), 8, OAK, 9)
    d.cyl(xm, y0 + 14, .9, zf + 64, zf + 78, ('iron', 3)); d.slab([(xm - 8, zf + 75), (xm - 3, zf + 78), (xm + 3, zf + 77), (xm + 5, zf + 81), (xm + 8, zf + 79), (xm + 6, zf + 75), (xm + 3, zf + 74), (xm + 3, zf + 71), (xm - 3, zf + 74)], 'y', y0 + 13, y0 + 15, ('rust', 3))
    Y.set_dock(d); Y.moor(104, -84, 'r', 60); Y.lamp('candle', -9, -16, 1.2); Y.lamp('candle', 26, -16, 1.2); Y.lamp('lantern', -3, -64, .8); Y.nose((178, -44), 4); g.stamp(178, -42, '.3.|.2.|121', 'wood')
    Y.wall(*[(x, y) for x in range(-3, 3) for y in (-3, -4, -5)], *[(x, y) for x in (3, 4, 5) for y in (-4, -5)])
    Y.put('autumn_booth', -72, -36); Y.put('autumn_roller', -96, 22); Y.put('autumn_cider', 62, -18); Y.put('autumn_pumpkins', 66, 14); Y.put('autumn_corn', 92, -8); Y.put('autumn_sign', 58, 62); Y.put('autumn_lantern', -34, 34); Y.put('autumn_lantern', -138, 34); Y.put('autumn_tools', -132, -8); Y.put('autumn_stook', -148, 10); Y.put('autumn_stook', -118, -30)
    Y.who(-80, -34, 'villager_e', ['The cider is for the trip. That is what I keep telling myself.', 'They land by the hay door, so everyone gets off with straw in their hair.'], 'the traveler', sit=True); Y.who(44, 20, 'villager_m09', ['Up the ramp, through the barn, out the side. Watch the bale.', 'Twenty sacks of grain and you. I only have to carry the sacks.'], 'the porter')

@makes('autumn', 1)
def _(Y):
    """The old mill's stones: the worn ones piled up for steps, the broken ones laid for a path, and a pumpkin the size of a hut."""
    g = Y.g; F = g.ell(6, 8, 122, 70, 11, 81, 2.4); patch = g.poly([(-116, -34), (-50, -56), (-34, 0), (-46, 52), (-110, 44)], 7, 82) | g.poly([(64, -58), (116, -44), (124, 6), (84, 8), (66, -18)], 7, 83); g.turf(patch, 'soil'); g.patches(patch, 18, 84); f = (g.Y + g.X * .12 + (g.n(22, 85) - .5) * 6) / 11.; f = f - np.floor(f); g.add(patch & (f < .2), .5); g.add(patch & (f > .72), -1.0); g.rim(patch, 'soil', 1.5, broken=.25); g.fringe(patch, 'autumn', 86, 3, .55)
    way = [(112, 66), (84, 48), (60, 34), (36, 24), (12, 16)]; tr = g.line(way, 26, 5, 87) | g.ell(12, 6, 46, 26, 5, 88); g.turf(tr, 'path'); g.rim(tr, 'dirt', 3, broken=.3); g.patches(tr, 18, 89); g.fringe(tr, 'autumn', 90, 3, .55); g.turf(g.mouth([(130, 84), (100, 58)], 36, 28, 4, 91), 'path')
    for i, (x, y, r) in enumerate(((96, 58, 11), (70, 40, 10), (47, 29, 9), (27, 20, 8), (8, 14, 9), (-14, 20, 8), (-30, 34, 9))): millstone(g, x, y, r, i + 2)
    rr = np.random.RandomState(9)                                               # vines over the beds, small pumpkins on them
    for i in range(9):
        x, y = [(-104, -20), (-90, 10), (-104, 30), (-70, -40), (-62, -8), (-66, 34), (78, -46), (104, -34), (92, -8)][i]; q = rr.rand() * TAU; pts = [(x, y)]
        for _ in range(9): q += rr.uniform(-.9, .9); x += math.cos(q) * 5; y += math.sin(q) * 4; pts.append((x, y))
        D, T, Q = g.along(pts); v_ = (D < .9) & patch; g.put(v_, 'leaf', 2)
        for j, (a, b) in enumerate(pts[1::2]): g.stamp(a, b + 2, ['.44.|4553|3443|.32.', '.4.|454|343', '.45.|4543|.33.'][j % 3], 'leaf', on=patch)
        a, b = pts[4]; g.stamp(a + 3, b + 3, '..e...|.4544.|454443|344432|.3332.', 'leaf_autumn', 'leaf', on=patch) if i % 2 else g.stamp(a - 2, b + 2, '.e..|4543|3432', 'leaf_autumn', 'leaf', on=patch)
    g.strew(F & ~patch & ~tr, LEAFS, 70, 92, gap=11); g.strew(tr, CHAFF, 20, 93, gap=12); g.kind('path', tr); g.kind('soil', patch)
    d = Y.model(h=130); cx, cy = 14, -16; S = ('stone', 3)
    for i, (r, ry, z0, z1) in enumerate(((31, 16, 0, 8), (25, 12.6, 8, 16), (19, 9.6, 16, 24))):
        ox = (0, -2, 1)[i]; d.cyl(cx + ox, cy, r, z0, z1, S if i % 2 == 0 else ('stone', 4), ry=ry); d.cyl(cx + ox, cy, r + .5, z0 + 3, z0 + 5, ('iron', 2), ry=ry + .5); sl, (X, Yy, Z) = d._sub(cx - r - 3, cy - ry - 1, z1 - 1, cx + r + 3, cy + ry + 1, z1); q = np.hypot((X - cx - ox) / r, (Yy - cy) / ry); a = np.arctan2((Yy - cy) / ry, (X - cx - ox) / r) + i; sec = (a / TAU * 12) % 1; d._put(sl, (q < .96) & (q > .2) & (np.abs((sec - .5) * TAU / 12 * q * r + q * r * .2) < .8), dk(S), flat=True)
    d.cyl(cx + 1, cy - 1, 2.4, 24, 60, ('wood', 2)); d.cyl(cx + 1, cy - 1, 3, 40, 42, ('iron', 3)); d.cyl(cx + 1, cy - 1, 3, 56, 58, ('iron', 3)); d.rod((cx + 1, cy - 1, 58), (cx - 11, cy, 60), 1.1, ('wood', 2)); d.rod((cx - 10, cy, 59), (cx - 10, cy, 55), .72, ('straw', 3), shaded=False); carved(d, cx - 10, cy + 1, 44, 5); d.deck(28, -28, 52, -14, 24, OAKL, 2, 5, 'x', OAK); d.post(50, -15, 0, 22, ('wood', 2), 1.5); d.post(50, -26, 0, 22, ('wood', 2), 1.5)
    d.steps(0, 16, -3, 2, 4, 5, ('wood_light', 3)); d.wheel(-20, -3, 11, 11, ('stone', 3), ('stone', 2), ('wood_dark', 1), w=3, spokes=10)
    Y.set_dock(d); Y.moor(66, -42, 'l', 6); Y.lamp('torch', 4, -66); Y.nose((14, -72), 1); Y.rope((-60, -49), (146, -32), 5); g.stamp(146, -30, '.3.|.2.|121', 'wood')
    Y.put('autumn_bigpumpkin', -78, 18); Y.put('autumn_pumpkins', 84, 0); Y.put('autumn_pumpkins', -42, 62, True); Y.put('autumn_cider', 104, 22); Y.put('autumn_rollsign', 26, 66); Y.put('autumn_lantern', 122, 46); Y.put('autumn_lantern', -26, 6); Y.put('autumn_corn', 110, -10, True); Y.put('autumn_stook', -124, -20)
    Y.who(-79, 20, 'villager_g', ['Best Pumpkin, three years running. Now it has a door.', 'It smells like pie in here. All the time.'], 'the traveler', sit=True); Y.who(46, 14, 'villager_m33', ['The mill wore them out. They are fine for steps.', 'Pumpkins ride in the back. They roll.'], 'the porter')

@makes('autumn', 2)
def _(Y):
    """The stubble field: rows of cut corn, shocks standing in line, and a tall crib full of cobs with a landing at its top door."""
    g = Y.g; F = g.poly([(-96, -30), (-60, -78), (40, -92), (132, -74), (150, 10), (120, 64), (20, 74), (-70, 66), (-104, 30)], 10, 101); g.turf(F, 'soil', .5); g.patches(F, 28, 102, .4, .6); v = (g.Y * .94 - g.X * .34 + (g.n(40, 103) - .5) * 9); row = np.floor(v / 10.).astype(int); f = v - row * 10
    lane = g.line([(-84, 16), (-40, 22), (8, 12), (60, 16), (112, 6)], 24, 5, 104) | g.ell(14, 0, 54, 28, 5, 105); fld = F & ~lane; g.add(fld & (f < 2), .5); g.add(fld & (f >= 2) & (f < 4), -.5)
    g.rim(F, 'soil', 2, broken=.2); g.fringe(F, 'autumn', 106, 3, .6); u = g.X * .94 + g.Y * .34; c = np.floor(u / 7.).astype(int); uu = u - c * 7
    st = fld & (f >= 1) & (f < 5) & (uu >= 2) & (uu < 4) & (g.n(9, 107, 1) > .30); g.put(st & (f < 3), 'wheat', 4); g.put(st & (f >= 3), 'wheat', 2); g.add(shift(st, 1, 1) & fld & ~st, -.5)              # stubble, row on row
    g.turf(lane, 'path'); g.rim(lane, 'dirt', 3, broken=.35); g.patches(lane, 20, 108); mat = lane & (g.n(10, 109) > .50); g.put(mat, 'wheat', 3); g.add(mat & (g.n(5, 110, 1) > .55), .5); g.put(g.edge(mat, 0, -1), 'wheat', 2); g.strew(lane | F, CHAFF, 130, 111, gap=9); g.strew(F, LEAFS, 20, 112, gap=20); g.kind('soil', F); g.kind('path', lane)
    d = Y.model(-64, -64, 128, 16, 150); z0, z1 = 12, 66; xm, ym = 6, -18
    for x in (-10, 22):
        for y in (-30, -6): d.cyl(x, y, 3.4, 0, 7, ('stone_warm', 3)); d.cyl(x, y, 5, 7, 9, ('stone_warm', 4)); d.box(x - 1.6, y - 1.6, 9, x + 1.6, y + 1.6, 13, ('wood', 2))
    for z in range(z0, z1):                                                       # the crib: narrow at the foot, wider at the top, cobs between the slats
        k = (z - z0) / float(z1 - z0); hw, hd = 18 + 6 * k, 13 + 2 * k; slat = (z - z0) % 6 < 3; d.box(xm - hw, ym - hd, z, xm + hw, ym + hd, z + 1, OAKL if slat else ('petal_yellow', 2))
    rr = np.random.RandomState(8)
    for z in range(z0 + 3, z1, 6):
        k = (z - z0) / float(z1 - z0); hw, hd = 18 + 6 * k, 13 + 2 * k
        for i in range(int(hw * 2 / 5)): x = xm - hw + 3 + i * 5 + rr.uniform(-.6, .6); d.box(x, ym + hd - 1, z, x + 4, ym + hd, z + 3, [('petal_yellow', 3), ('petal_yellow', 2), ('gold', 3), ('petal_yellow', 3)][rr.randint(4)], flat=True); d.box(x + 4, ym + hd - 1, z, x + 5, ym + hd, z + 3, ('leaf_autumn', 1), flat=True)
    for s_ in (-1, 1): d.rod((xm + s_ * 18, ym + 13.4, z0), (xm + s_ * 24, ym + 15.4, z1), 1.3, ('wood', 2))
    d.rod((xm, ym + 13.6, z0), (xm, ym + 15.6, z1), 1.1, ('wood', 2)); d.box(xm - 26, ym - 16, z1, xm + 26, ym + 16, z1 + 2, ('wood', 2))
    for i in range(29):                                                           # its roof
        t = i / 28.; hw = 30 * (1 - t); d.box(xm - hw, ym - 19, z1 + 1 + t * 26, xm + hw, ym + 19, z1 + 2 + t * 26, ('wheat', 2) if i % 5 else ('wood', 2)); 
        for s_ in (-1, 1): d.box(xm + s_ * hw - 2, ym - 19, z1 + t * 26, xm + s_ * hw + 2, ym + 19, z1 + 2.4 + t * 26, STRAW if i % 4 else dk(STRAW))
    d.slab([(xm - 26, z1 + 2), (xm + 26, z1 + 2), (xm, z1 + 25)], 'y', ym + 16, ym + 18, ('wood', 3)); 
    for x in range(int(xm) - 22, int(xm) + 22, 5): d.box(x, ym + 17, z1 + 2, x + 1, ym + 18.6, z1 + 24 - abs(x - xm) * .92, ('wood', 2))
    d.box(xm - 5, ym + 17, z1 + 4, xm + 5, ym + 19, z1 + 15, ('wood_dark', 1)); d.box(xm - 6, ym + 17, z1 + 14, xm + 6, ym + 19.4, z1 + 16, OAKL)
    zd = 50; d.deck(28, -31, 76, -7, zd, OAKL, 3, 5, 'x', OAK)
    for x in (46, 73): d.rod((x, -9, 0), (x, -9, zd - 2), 1.6, ('wood', 2)); d.rod((x, -29, 0), (x, -29, zd - 2), 1.6, ('wood', 2))
    d.rod((46, -8, 8), (73, -8, 32), 1, OAK, shaded=False); d.rod((73, -8, 8), (46, -8, 32), 1, OAK, shaded=False)
    n = 10; d.stair_x(-24, -3, 5, n, 5, 5.4, OAKL, 1, solid=False); d.rod((-24, 4, 0), (30, 4, zd - 2), 1.2, OAK, shaded=False); d.rod((-22, 4, 12), (30, 4, zd + 9), .9, OAKL, shaded=False)
    for i in (0, 3, 6, 9): x = -22 + i * 5.6; q = (i + .6) * 5; d.post(x, 4, q, q + 10, OAK, 1)
    d.deck(28, -8, 44, 5, zd, OAKL, 3, 5, 'x', OAK); d.post(42, 3, 0, zd - 2, ('wood', 2), 1.5); d.rail((31, 4, zd), (43, 4, zd), 9, OAK, 6); d.rail((44, -8, zd), (75, -8, zd), 9, OAK, 8); d.post(74, -9, zd, zd + 26, ('wood', 2), 1.3); d.rod((74, -9, zd + 25), (74, -4, zd + 25), .8, ('wood', 2), shaded=False); carved(d, 74, -6, zd + 10, 5)
    Y.set_dock(d); Y.moor(98, -72, 'r', 30); Y.lamp('torch', 74, -72); Y.nose((172, -30), 4); Y.wall((3, -1), (3, -2), (4, -1), (4, -2), (-2, -1), (-2, 0)); g.stamp(172, -28, '.3.|.2.|121', 'wood')
    Y.put('autumn_stooktent', -72, -10); Y.put('autumn_rollsign', -84, 56)
    for x, y in ((112, -44), (136, -16), (-20, -64), (24, -78), (142, 40), (100, 62)): Y.put('autumn_stook', x, y, x % 3 == 0)
    Y.put('autumn_corn', 88, 10); Y.put('autumn_corn', 62, 34, True); Y.put('autumn_lantern', -36, 44); Y.put('autumn_lantern', 112, 22); Y.put('autumn_tools', -100, 26)
    Y.who(-73, -8, 'villager_h', ['I came to hide from the wind and fell asleep. Did I miss it?', 'You can hear the mice in here. They sound busy.'], 'the traveler', sit=True); Y.who(54, 18, 'villager_m27', ['Fifty steps up. Well, ten. It feels like fifty with a sack.', 'The crows know the timetable better than I do.'], 'the porter')
