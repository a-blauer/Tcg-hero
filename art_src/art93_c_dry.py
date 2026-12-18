# 0.92.2 new card pictures: the Sunscour Desert and the Barrens (Sand Skink, Prickle Walker, Sun Cobra, Dust Jackal, Dune Strider,
# Dome Tortoise, Sandstone Golem, Carrion Bird, Clay Basker, Tar Slime, Mesa Ram, Ossuary Walker).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP, bones_fg
from art93_c_meadow import dust_puffs, sock, slime_core
from art93_c_fungal import tortoise_draw


def ripples(s, mood, y0=70, biome='desert'):
    g = ground_ramp(biome, mood)
    for k, y in enumerate(range(y0, 205, 7)):
        s.fill((np.abs(s.yy - y - 2 * np.sin(s.xx * 0.12 + k)) < 0.6), g[-1])
        s.fill((np.abs(s.yy - y - 1 - 2 * np.sin(s.xx * 0.12 + k)) < 0.6), g[1])


def rocks_fg(s, f, mood, biome='desert', seed=6):
    pt = Painter(seed=seed, key=(-0.4, -0.8, 0.45))
    st = ramp('sandstone', None) if biome == 'desert' else ramp('barrens', None)
    for (x, y, r) in [(8, 102, 9), (22, 106, 6), (124, 104, 8)]:
        pt.add(blob([(x - r, y + 2), (x - r * 0.7, y - r * 0.6), (x + r * 0.2, y - r * 0.8), (x + r, y - r * 0.2), (x + r * 0.8, y + 2)]), st, thick=r * 0.5, flat=0.4)
    s.over(pt.render())


# ===================================================================== Sand Skink: swimming through the dune, only its back and head out
def skink_draw(f, rim):
    place(rot=0, cx=96, cy=56, k=1.4, dx=-12, dy=0)
    pt = Painter(rim_col=rim, seed=201, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0)
    bands = [(poly([(x - 2, 40), (x + 2, 40), (x + 2, 80), (x - 2, 80)]), dk, 0.1) for x in range(22, 96, 9)] if f.get('bands') else []
    pt.add(limb([(4, 70), (22, 64), (44, 60), (66, 62), (84, 58), (96, 54)], [3, 7, 11, 12, 11, 10], n=10), body, thick=5, marks=bands)
    pt.add(blob([(92, 50), (104, 48), (116, 52), (120, 56), (112, 60), (98, 60), (92, 56)]), body, thick=5,
           marks=[(blob([(100, 57), (118, 56), (112, 61), (100, 61)]), bel, 0.0)])
    pt.add(limb([(84, 60), (92, 66), (98, 64)], [4, 3, 2.4]), body, seam='all')                                    # a front foot paddling
    img = pt.render(); px = Px(img)
    eye_px(px, 106, 51, f, default=('cloth_brown', 0))
    px.line([(108, 57), (118, 56)], PAL.darker(body[0], 1))
    px.line([(120, 55), (124, 54), (126, 56)], C('petal_red', 3))                                                 # flicking tongue
    extras(px, f, spine=[(40, 54), (54, 54), (68, 55), (82, 52)], head=(104, 46), hscale=0.7)
    place()
    return px.img()


def sand_over(s, f, mood):
    """The sand the skink swims through: its lower body hidden by the dune surface and a bow wave."""
    g = ground_ramp('desert', mood)
    s.fill((s.yy >= 64 + 2 * np.sin(s.xx * 0.15)) & (s.xx < 100), g[3])
    s.fill((np.abs(s.yy - 64 - 2 * np.sin(s.xx * 0.15)) < 0.8) & (s.xx < 100), g[-1])
    for (x, y, rx) in [(96, 64, 10), (60, 66, 14)]:
        s.fill((np.abs(((s.xx - x) / rx) ** 2 + ((s.yy - y) / 2.5) ** 2 - 1) < 0.35), g[-1])
    ripples(s, mood, 74)


def sand_skink(fi, f):
    return card(f, 'desert', skink_draw, (98, 49), glow=(64, 56, 44), horizon_y=58, fg=sand_over, avoid=lambda x, y: 80 < x < 130 and 36 < y < 62)


# ===================================================================== Prickle Walker: following the rain on its root feet
def cactus_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=203, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); rb = R(f, 'rib', 0); sp = ramp(f.get('spine', 'fur_cream'), None); fl = R(f, 'flower', 0)
    ribs = [(poly([(x - 0.8, 0), (x + 0.8, 0), (x + 0.8, 110), (x - 0.8, 110)]), rb, 0.0) for x in (56, 62, 68, 74)]
    for (pts, w) in [([(56, 86), (50, 94), (44, 98)], [8, 6, 4]), ([(72, 86), (80, 92), (88, 98)], [8, 6, 4])]:
        pt.add(limb(pts, w), body, seam='all', bias=-0.06)
    pt.add(limb([(52, 50), (38, 50), (34, 38), (34, 26)], [10, 9, 9, 8]), body, bias=-0.1, marks=ribs, thick=4)
    pt.add(blob([(50, 90), (48, 40), (52, 18), (64, 10), (76, 18), (80, 40), (78, 90), (64, 94)]), body, thick=12, marks=ribs)
    pt.add(limb([(78, 58), (92, 58), (96, 44), (96, 32)], [10, 9, 9, 8]), body, marks=ribs, thick=4)
    img = pt.render(); px = Px(img)
    rng = np.random.RandomState(3)
    for i in range(46):                                                                                            # needles
        x = rng.uniform(30, 100); y = rng.uniform(10, 92)
        a_ = px.a[int(y + OY), int(x)]
        if a_[3] and tuple(a_[:3]) != tuple(PAL.darker(body[0], 1)):
            px.line([(x, y), (x + (1 if x > 64 else -1) * 2, y - 1)], sp[-1])
    q = Painter(seed=204)
    petals = None
    for k in range(6):
        a = k * math.pi / 3; e = ell(64 + 3.6 * math.cos(a), 8 + 2.4 * math.sin(a), 3, 2, math.degrees(a)); petals = e if petals is None else petals | e
    q.add(petals, fl, thick=1.6, seam=False); q.add(ell(64, 8, 1.8, 1.6), ramp('petal_yellow', None), thick=1, seam=False)
    paste_over(px, q.render())
    px.stamp(58, 34, ['kk', 'kw'], {'k': INK, 'w': WHITE}); px.stamp(68, 34, ['kk', 'kw'], {'k': INK, 'w': WHITE})
    px.line([(61, 42), (64, 43), (67, 42)], INK)
    extras(px, f, spine=None, head=(62, 4), hscale=0.8)
    place()
    return px.img()


def rain_bg(s, f, mood):
    """The rain cloud it follows: a dark cloud over the top, streaks falling."""
    c = C('cloth_gray', 2) if mood not in ('night', 'dusk') else C('cloth_navy', 1)
    for (x, y, r) in [(40, -8, 16), (64, -12, 20), (88, -8, 16), (52, 0, 12), (78, 0, 12)]:
        s.disc(x, y, r, c, ry=r * 0.6)
    rng = np.random.RandomState(3)
    for i in range(36):
        x = rng.uniform(26, 104); y = rng.uniform(4, 80)
        s.fill((np.abs(s.xx - x + (s.yy - y) * 0.2) < 0.5) & (s.yy > y) & (s.yy < y + 4), C('light_cool', 2))


def prickle_walker(fi, f):
    return card(f, 'desert', cactus_draw, (63, 36), glow=(64, 50, 42), horizon_y=62, shadow=(66, 98, 26, 3), bg=rain_bg, fg=rocks_fg,
                avoid=lambda x, y: 52 < x < 76 and 26 < y < 46)


# ===================================================================== Sun Cobra: hood flared, spitting its venom arc
def cobra_draw(f, rim):
    place(rot=0, cx=78, cy=60, k=0.92, dx=0, dy=10)
    pt = Painter(rim_col=rim, seed=205, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0); hd = R(f, 'hood', -1, default=f['body'])
    pt.add(limb([(10, 92), (30, 86), (52, 92), (74, 94), (88, 88), (86, 78)], [5, 10, 13, 14, 14, 14], n=8), body, thick=6,
           marks=[(ell(x, y, 2, 1.4), dk, 0.0) for (x, y) in [(24, 88), (40, 88), (58, 93), (76, 93)]])
    pt.add(limb([(86, 80), (81, 64), (78, 50), (78, 40)], [14, 14, 13, 12]), body, thick=5, seam=False,
           marks=[(limb([(84, 80), (77, 64), (73, 50), (75, 40)], [3.4, 3.4, 3, 3]), bel, 0.0, 0.06)])
    hood = blob([(74, 52), (65, 42), (61, 30), (62, 18), (68, 11), (80, 9), (90, 11), (96, 19), (96, 31), (92, 42), (84, 52)])
    pt.add(hood, hd, thick=5, flat=0.3, marks=[(blob([(64, 24), (69, 20), (72, 28), (67, 33)]), dk, 0.0), (blob([(94, 24), (89, 20), (86, 28), (91, 33)]), dk, 0.0),
                                                (blob([(74, 24), (86, 24), (84, 48), (76, 48)]), bel, 0.0, 0.08)])
    for y in (30, 36, 42): pt.parts[-1].marks.append((poly([(74, y), (86, y), (86, y + 0.9), (74, y + 0.9)]), [bel[0]] * 5, 0.0))
    # the head in front of the top of the hood, snout to the right, jaws open on the fangs
    pt.add(blob([(78, 20), (86, 24), (96, 24), (104, 28), (98, 31), (88, 30), (80, 27)]), body, thick=2.4, bias=-0.06)  # lower jaw
    pt.add(blob([(72, 14), (80, 9), (92, 10), (102, 15), (106, 20), (100, 23), (88, 23), (78, 22), (72, 19)]), body, thick=5)
    img = pt.render(); px = Px(img)
    eye_px(px, 89, 14, f, default=('petal_yellow', 3))
    px.line([(86, 13), (92, 12)], PAL.darker(body[0], 1))
    px.stamp(89, 23, ['mmmmmmmmmmm', '..mmmmmmmm.'], {'m': C('berry', 0)})
    for (x, y) in [(99, 23), (100, 24), (93, 24)]: px.dot(x, y, WHITE)                                                  # fangs
    px.dot(105, 19, INK)
    vn = C('magic_green', 4); vn2 = C('magic_green', 2)                                                               # the venom arc
    pts = [(104 + t * 1.2, 24 - 10 * math.sin(t / 18 * math.pi)) for t in range(0, 18)]
    px.line(pts, vn)
    for (x, y) in [(124, 22), (126, 26), (127, 20), (121, 28)]: px.dot(x, y, vn2)
    extras(px, f, spine=[(62, 26), (78, 12), (95, 26)], head=(84, 9), hscale=0.7)
    place()
    return px.img()


def sun_cobra(fi, f):
    return card(f, 'desert', cobra_draw, (88, 24), glow=(78, 40, 40), horizon_y=62, sun=(28, 18), fg=rocks_fg,
                avoid=lambda x, y: 56 < x < 100 and -4 < y < 46)


# ===================================================================== Dust Jackal: harrying with the pack across the dunes
def jackal_draw(f, rim):
    place(rot=0, cx=64, cy=58, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=207, back=(0.7, -0.6, -0.3))
    fur = R(f, 'body', main=True, shift=0); bel = R(f, 'belly'); dk = R(f, 'dark', 0); sd = R(f, 'saddle'); tp = R(f, 'tip', 0)
    st = R(f, 'stripes', 0) if f.get('stripes') else None
    pt.add(limb([(80, 54), (88, 66), (92, 76), (98, 79)], [8, 5.5, 4, 4]), fur, bias=-0.16)                       # far front leg, planted
    pt.add(limb([(44, 56), (52, 68), (44, 76), (50, 84)], [10, 6, 4, 3.6]), fur, bias=-0.16)                       # far hind leg, gathered under
    pt.add(limb([(34, 50), (24, 56), (14, 60), (6, 58)], [6, 9, 9, 5], n=10), fur, fur=0.16, flow=190, thick=4,
           marks=[(poly([(-10, 50), (10, 50), (10, 70), (-10, 70)]), tp, 0.3)])
    bm = [(blob([(84, 54), (82, 62), (68, 64), (52, 60), (64, 58), (78, 56)]), bel, 0.25, 0.1), (blob([(40, 46), (56, 40), (72, 42), (70, 50), (50, 52)]), sd, 0.3)]
    if st: bm += [(poly([(x - 2, 40), (x + 2, 40), (x, 54), (x - 4, 54)]), st, 0.2) for x in (46, 56, 66)]
    pt.add(blob([(34, 52), (40, 44), (56, 40), (72, 42), (84, 48), (86, 58), (74, 64), (56, 62), (40, 58)]), fur, thick=9, fur=0.12, flow=180, marks=bm)
    pt.add(blob([(36, 46), (48, 46), (52, 56), (44, 62), (34, 58)]), fur, thick=7)
    pt.add(limb([(40, 58), (46, 68), (36, 76), (42, 84)], [8, 5, 3.6, 3.4]), fur, seam='all')                     # near hind leg, gathered under
    pt.add(limb([(82, 52), (94, 60), (104, 66), (110, 66)], [9, 6, 4, 4]), fur)                                   # near front leg reaching
    pt.add(blob([(78, 44), (88, 40), (94, 44), (94, 54), (86, 58), (80, 52)]), fur, seam=False, cast=False,
           marks=[(blob([(94, 48), (92, 56), (86, 58), (86, 52)]), bel, 0.2, 0.1)])
    pt.add(tri((86, 40), (92, 39), (86, 24)), fur, bulge=0.6, cast=False, bias=-0.1, marks=[(tri((87.5, 39), (90.5, 39), (86.5, 30)), dk, 0.0)])
    pt.add(blob([(92, 50), (100, 51), (110, 52), (114, 54.5), (106, 56.5), (96, 56)]), fur, thick=2.4)
    pt.add(blob([(86, 42), (94, 39), (102, 41), (112, 46), (117, 49.5), (114, 52), (104, 52.5), (94, 53), (87, 50)]), fur, thick=5,
           marks=[(blob([(98, 50), (110, 50), (117, 50.5), (112, 53), (100, 53.5)]), bel, 0.0)])
    pt.add(tri((90, 40), (97, 39), (93, 23)), fur, bulge=0.6, marks=[(tri((91.5, 39), (95.5, 39), (93, 30)), bel, 0.0)])
    img = pt.render(); px = Px(img)
    px.line([(96, 52.5), (101, 52.5)], PAL.darker(fur[0], 1))
    px.stamp(101, 52, ['mmmmmmmmmm.', '.mmttttmm..', '...tttt....'], {'m': C('berry', 0), 't': C('cloth_pink', 3)})        # panting, tongue out
    for (x, y) in [(110, 52), (104, 52)]: px.dot(x, y, WHITE)
    px.stamp(115.5, 48, ['kk', 'kk'], {'k': INK})
    eye_px(px, 98, 44, f, default=('petal_yellow', 2))
    extras(px, f, spine=[(48, 42), (58, 40), (68, 41)], head=(92, 38), hscale=0.8)
    place()
    return px.img()


def pack_bg(s, f, mood):
    sil = PAL.darker(mood_cols('desert', mood)['mid'], 2)
    for (x0, y0, k) in [(20, 56, 0.6), (110, 55, 0.5)]:
        s.fill((((s.xx - x0) / (7 * k)) ** 2 + ((s.yy - y0 + 4 * k) / (2.6 * k)) ** 2) <= 1, sil)
        s.fill((((s.xx - x0 - 7 * k) / (3 * k)) ** 2 + ((s.yy - y0 + 6 * k) / (2 * k)) ** 2) <= 1, sil)
        s.fill((np.abs(s.xx - x0 - 7 * k) < 0.7) & (s.yy > y0 - 10 * k) & (s.yy < y0 - 6 * k), sil)
        for lx in (-5, -2, 2, 5): s.fill((np.abs(s.xx - x0 - lx * k) < 0.6) & (s.yy > y0 - 2 * k) & (s.yy < y0 + 1), sil)


def dust_jackal(fi, f):
    return card(f, 'desert', jackal_draw, (98, 44), glow=(64, 50, 40), horizon_y=60, shadow=(62, 86, 36, 3), bg=pack_bg,
                fg=lambda s, f_, m: (dust_puffs(s, [(18, 84, 9), (8, 86, 6)], m), rocks_fg(s, f_, m)), avoid=lambda x, y: 88 < x < 118 and 36 < y < 56)


# ===================================================================== Dune Strider: outrunning the sandstorm
def strider_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=0.92, dx=0, dy=12)
    pt = Painter(rim_col=rim, seed=209, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); lg = R(f, 'legs', -1); wg = R(f, 'wing'); we = R(f, 'wing_edge', -1, default='petal_white')
    nk = R(f, 'neck', -1, default=f.get('legs')); bk = R(f, 'beak', -1); tl = R(f, 'tail', -1, default='petal_white')
    pt.add(limb([(58, 56), (62, 64), (55, 72), (62, 92)], [9, 5, 3.8, 3.2]), lg, bias=-0.14, thick=1.6)
    pt.add(blob([(24, 40), (16, 34), (12, 42), (18, 50), (28, 50)]), tl, thick=3, fur=0.25, flow=180)
    pt.add(blob([(26, 46), (34, 34), (52, 30), (68, 34), (74, 44), (66, 54), (46, 56), (30, 54)]), body, thick=12, fur=0.2, flow=180)
    pt.add(blob([(34, 42), (46, 34), (64, 38), (60, 48), (40, 50)]), wg, thick=4, fur=0.2, flow=200,
           marks=[(poly([(30, 40), (40, 38), (40, 52), (30, 52)]), we, 0.3)])
    pt.add(limb([(50, 56), (52, 64), (44, 70), (28, 76)], [9.5, 5.4, 4, 3.2]), lg, thick=1.6, seam='all')
    pt.add(limb([(68, 38), (76, 26), (82, 14), (86, 6)], [6, 4.6, 4, 4]), nk, seam=False, cast=False)
    pt.add(ell(88, 4, 5, 4), nk, thick=3, cast=False)
    pt.add(blob([(91, 3), (99, 4), (100, 6), (92, 7)]), bk, thick=1.2, cast=False)
    img = pt.render(); px = Px(img)
    eye_px(px, 87, 2, f, default=('cloth_brown', 0))
    for (x, y) in [(70, 93), (26, 77)]: px.stamp(x, y - 1, ['ll.', '.ll'], {'l': lg[1]})
    extras(px, f, spine=[(44, 32), (54, 30)], head=(86, 0), hscale=0.6)
    place()
    return px.img()


def sandstorm_bg(s, f, mood):
    g = ground_ramp('desert', mood)
    for (x, y, r) in [(-4, 30, 26), (10, 10, 22), (4, 52, 20), (24, 40, 14)]:
        s.disc(x, y, r, g[3], ry=r * 0.8); s.disc(x + 4, y - 4, r * 0.6, g[4], ry=r * 0.5)
    rng = np.random.RandomState(5)
    for i in range(30):
        x = rng.uniform(0, 70); y = rng.uniform(-10, 90); L = rng.uniform(6, 14)
        s.fill((s.xx > x) & (s.xx < x + L) & (np.abs(s.yy - y) < 0.5), g[-1])


def dune_strider(fi, f):
    return card(f, 'desert', strider_draw, (85, 19), glow=(64, 44, 44), horizon_y=62, shadow=(56, 93, 26, 2.6), bg=sandstorm_bg,
                fg=lambda s, f_, m: dust_puffs(s, [(28, 80, 8), (70, 94, 6)], m), avoid=lambda x, y: 76 < x < 102 and 10 < y < 28)


# ===================================================================== Dome Tortoise: a little garden of the desert on its shell
def dome_draw(f, rim):
    g = dict(f); g['bracket'] = None
    img = tortoise_draw(g, rim, garden=False)
    place(rot=0, cx=64, cy=62, k=1.0)
    px = Px(img); gd = R(f, 'garden', -1, default='leaf'); fl = R(f, 'flower', -1, default='leaf_blossom')
    q = Painter(seed=210, key=(-0.4, -0.8, 0.45))
    q.add(limb([(56, 42), (56, 24)], [7, 6]), gd, thick=3, seam=False)                                               # a little cactus
    q.add(limb([(56, 34), (48, 32), (48, 26)], [4, 3.6, 3.4]), gd, thick=2, seam=False)
    q.add(limb([(56, 30), (64, 28), (64, 22)], [4, 3.6, 3.4]), gd, thick=2, seam=False)
    for (x, y) in [(40, 46), (74, 44), (84, 50)]:
        q.add(ell(x, y, 5, 3), gd, thick=2, seam=False, fur=0.3)
    paste_over(px, q.render())
    for (x, y) in [(56, 22), (40, 43), (74, 41)]: px.stamp(x - 1, y - 1, ['.f.', 'fyf', '.f.'], {'f': fl[2], 'y': C('petal_yellow', 4)})
    place()
    return px.img()


def dome_tortoise(fi, f):
    return card(f, 'desert', dome_draw, (112, 54), glow=(64, 58, 46), horizon_y=62, shadow=(60, 96, 46, 3.5), fg=rocks_fg,
                avoid=lambda x, y: 100 < x < 126 and 44 < y < 66)


# ===================================================================== Sandstone Golem: a quake fist out of the ruins
def golem_core(pt, st, sm, cx=64, slam=True):
    """A blocky stone golem: legs like stacked boulders, a deep chest, a small head sunk between huge shoulders, arms built of
    boulders down to heavy knuckled fists, one fist slammed down."""
    kn = lambda x0, y0, x1, y1, n=3: [(poly([(x0 + (x1 - x0) * k / n - 0.6, y0), (x0 + (x1 - x0) * k / n + 0.6, y0),
                                             (x0 + (x1 - x0) * k / n + 0.6, y1), (x0 + (x1 - x0) * k / n - 0.6, y1)]), sm, 0.0) for k in range(1, n)]
    pt.add(blob([(cx - 20, 78), (cx - 21, 98), (cx - 3, 98), (cx - 4, 78)]), st, bias=-0.14, flat=0.4, thick=7)
    pt.add(blob([(cx + 4, 78), (cx + 3, 98), (cx + 21, 98), (cx + 20, 78)]), st, flat=0.4, thick=7,
           marks=[(poly([(cx + 2, 88), (cx + 22, 87), (cx + 22, 88.4), (cx + 2, 89.4)]), sm, 0.0)])
    pt.add(blob([(cx - 20, 86), (cx - 24, 50), (cx - 16, 34), (cx + 16, 34), (cx + 24, 50), (cx + 20, 86), (cx, 90)]), st, thick=14, flat=0.35,
           marks=[(poly([(cx - 24, 58), (cx + 24, 56), (cx + 24, 58), (cx - 24, 60)]), sm, 0.0), (poly([(cx - 1, 34), (cx + 1, 34), (cx + 1, 88), (cx - 1, 88)]), sm, 0.0)])
    pt.add(blob([(cx - 9, 34), (cx - 10, 20), (cx - 4, 14), (cx + 6, 14), (cx + 10, 20), (cx + 9, 34)]), st, thick=6, flat=0.35)
    # far arm: shoulder boulder, upper arm, a forearm widening to the fist
    pt.add(ell(cx - 34, 50, 8, 10), st, flat=0.35, bias=-0.08, thick=7)
    pt.add(blob([(cx - 42, 58), (cx - 29, 58), (cx - 28, 72), (cx - 44, 72)]), st, flat=0.35, bias=-0.08, thick=7, seam='all')
    pt.add(blob([(cx - 48, 72), (cx - 28, 70), (cx - 26, 86), (cx - 30, 90), (cx - 46, 90), (cx - 50, 84)]), st, flat=0.35, bias=-0.08, thick=8,
           seam='all', marks=kn(cx - 48, 72, cx - 27, 80, 4))
    pt.add(ell(cx - 26, 32, 12, 10), st, flat=0.35, thick=8)                                                          # shoulders
    pt.add(ell(cx + 26, 32, 12, 10), st, flat=0.35, thick=8)
    # near arm slammed down
    pt.add(ell(cx + 35, 48, 8, 10), st, flat=0.35, thick=7, seam='all')
    pt.add(blob([(cx + 30, 56), (cx + 42, 56), (cx + 46, 74), (cx + 32, 76)]), st, flat=0.35, thick=7, seam='all')
    pt.add(blob([(cx + 28, 76), (cx + 50, 74), (cx + 53, 90), (cx + 49, 96), (cx + 32, 96), (cx + 27, 88)]), st, flat=0.35, thick=9,
           seam='all', marks=kn(cx + 28, 76, cx + 51, 86, 4))


def sandgolem_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=211, key=(-0.4, -0.8, 0.45))
    st = R(f, 'stone', main=True); sm = R(f, 'seam', -1, default=f['stone'])
    golem_core(pt, st, sm)
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') else C('magic_teal', 3)
    px.stamp(59, 22, ['eee.eee', 'ehe.ehe'], {'e': ey, 'h': WHITE})
    for (x, y) in [(52, 44), (70, 46), (58, 68), (72, 70)]:                                                            # carved glyphs
        px.stamp(x, y, ['k.k', '.k.', 'kkk'], {'k': PAL.darker(st[1], 1)})
    extras(px, f, spine=[(54, 14), (64, 12), (74, 14)], head=None)
    place()
    return px.img()


def quake_fg(s, f, mood, cx=105, cy=96):
    for ang in (-170, -140, -30, -10, 10, 160):
        a = math.radians(ang); x, y = cx, cy
        for k in range(9):
            x += math.cos(a) * 2.2; y += abs(math.sin(a)) * 0.5
            s.shade((np.abs(s.xx - x) < 0.7) & (np.abs(s.yy - y) < 0.7), 2)
    dust_puffs(s, [(cx - 12, cy, 9), (cx + 12, cy + 1, 8)], mood)


def ruins_bg(s, f, mood):
    st = ramp('sandstone', None)
    for (x, h_) in [(14, 30), (30, 18), (118, 26)]:
        s.fill((np.abs(s.xx - x) < 5) & (s.yy > 62 - h_) & (s.yy < 64), st[2]); s.fill((np.abs(s.xx - x + 3) < 1.4) & (s.yy > 62 - h_) & (s.yy < 64), st[3])


def sandstone_golem(fi, f):
    return card(f, 'desert', sandgolem_draw, (63, 23), glow=(64, 52, 50), horizon_y=62, bg=ruins_bg,
                fg=lambda s, f_, m: quake_fg(s, f_, m), avoid=lambda x, y: 52 < x < 76 and 14 < y < 30)


# ===================================================================== Carrion Bird: wings spread to the sun on a dead branch, waiting
def vulture_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=213, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); lg = R(f, 'legs', -1); wg = R(f, 'wing'); nk = R(f, 'neck', -1, default='skin_1')
    bk = R(f, 'beak', -1, default='fur_cream'); rf = R(f, 'ruff', -1, default='fur_cream'); tl = R(f, 'tail', -1, default=f['body'])
    for side in (-1, 1):
        dl = -0.08 if side < 0 else 0
        pts = [(64 + side * 8, 40), (64 + side * 24, 30), (64 + side * 46, 26)]
        for k in range(6):
            t = k / 5.0; pts += [(64 + side * (60 - 22 * t), 34 + 26 * t), (64 + side * (52 - 22 * t), 36 + 22 * t)]
        pts += [(64 + side * 14, 62), (64 + side * 10, 54)]
        pt.add(poly(pts), wg, thick=5, bias=dl, marks=[(limb([(64 + side * 14, 38), (64 + side * 44, 30)], [6, 4]), PAL_STEP(wg)[::-1][::-1], 0.0, 0.08)])
    pt.add(blob([(56, 64), (60, 74), (68, 74), (72, 64)]), tl, thick=2.4)
    pt.add(blob([(52, 52), (54, 38), (64, 34), (74, 38), (76, 52), (72, 66), (64, 70), (56, 66)]), body, thick=10,
           marks=[(blob([(56, 54), (72, 54), (70, 66), (58, 66)]), bel, 0.2)])
    pt.add(blob([(50, 40), (56, 32), (64, 30), (72, 32), (78, 40), (70, 44), (58, 44)]), rf, thick=3, fur=0.35, flow=90)  # the ruff
    pt.add(limb([(64, 36), (67, 29), (73, 26)], [7, 5.6, 5]), nk, seam=False, cast=False)                             # bald neck, hunched forward
    pt.add(blob([(68, 22), (74, 19), (80, 21), (82, 26), (78, 30), (71, 30)]), nk, thick=4, cast=False)               # the bare head
    pt.add(blob([(80, 22), (86, 23), (90, 27), (89, 31), (86, 29), (80, 28)]), bk, thick=2, cast=False)              # hooked beak
    for x in (58, 70):
        pt.add(limb([(x, 66), (x - 0.5, 74), (x, 79)], [4.4, 3.4, 3]), lg, thick=1.4, cast=False)
    img = pt.render(); px = Px(img)
    for x in (58, 70):                                                                                                  # talons round the branch
        px.line([(x - 3, 80), (x - 1, 79), (x + 1, 79), (x + 3, 80)], PAL.darker(lg[0], 1)); px.dot(x - 3, 81, INK); px.dot(x + 3, 81, INK)
    eye_px(px, 75, 22, f, default=('petal_red', 2))
    px.line([(73, 21), (77, 20)], PAL.darker(nk[0], 1))
    if f.get('beak_tip'): px.stamp(88, 29, ['kk', 'k.'], {'k': C(f['beak_tip'], 0)})
    extras(px, f, spine=None, head=(74, 18), hscale=0.6)
    place()
    return px.img()


def deadtree_bg(s, f, mood):
    pt = Painter(seed=214)
    bk = ramp('bark_pale', None) if mood not in ('night', 'dusk') else ramp('bark', None)
    pt.add(limb([(70, 108), (66, 90), (64, 80)], [8, 6, 5]), bk, thick=3)
    pt.add(limb([(10, 82), (40, 80), (64, 80), (100, 76), (126, 70)], [3, 4, 5, 4, 2]), bk, thick=2)
    pt.add(limb([(100, 76), (112, 64), (116, 54)], [3, 2.4, 1.6]), bk, thick=1.4)
    s.over(pt.render())


def carrion_bird(fi, f):
    return card(f, 'barrens', vulture_draw, (78, 24), glow=(64, 48, 46), horizon_y=62, sun=(22, 20), fg=deadtree_bg,
                avoid=lambda x, y: 62 < x < 92 and 14 < y < 34)


# ===================================================================== Clay Basker: frill out on the hot red rock, snapping
def clay_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=215, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0); dw = R(f, 'dewlap', 0)
    pt.add(limb([(40, 70), (32, 78), (26, 84)], [6, 4.6, 4]), body, bias=-0.14)
    pt.add(limb([(78, 68), (86, 76), (92, 82)], [6, 4.6, 4]), body, bias=-0.14)
    bands = [(poly([(x - 2, 50), (x + 2, 50), (x + 2, 80), (x - 2, 80)]), dk, 0.1) for x in range(30, 90, 9)] if f.get('bands') else []
    pt.add(limb([(2, 84), (16, 78), (32, 72), (52, 66), (72, 64), (86, 60)], [2, 5, 9, 12, 12, 11], n=10), body, thick=5,
           marks=bands + [(limb([(20, 82), (40, 76), (60, 72), (80, 68)], [3, 4, 4, 4]), bel, 0.0, 0.06)])
    pt.add(limb([(46, 72), (40, 82), (34, 88)], [7, 5, 4.4]), body, seam='all')
    pt.add(limb([(80, 66), (90, 74), (98, 80)], [7, 5, 4.4]), body, seam='all')
    pt.add(blob([(84, 50), (96, 46), (108, 48), (118, 52), (118, 56), (106, 58), (92, 60), (84, 58)]), body, thick=5)          # head
    pt.add(blob([(92, 58), (104, 60), (116, 58), (110, 64), (98, 64)]), body, thick=2.4, bias=-0.06)                            # jaw open
    pt.add(blob([(86, 50), (90, 38), (96, 34), (98, 46), (100, 60), (96, 70), (88, 72), (84, 62)]), dw, thick=3, seam='all')   # the fanned dewlap
    img = pt.render(); px = Px(img)
    eye_px(px, 100, 49, f, default=('cloth_yellow', 3))
    px.stamp(104, 57.5, ['mmmmmmmmmmmm', '.mmmmmmmmm..'], {'m': C('berry', 0)})
    for x in range(105, 117, 3): px.dot(x, 57, WHITE)
    for (x, y) in [(88, 44), (92, 40), (94, 52)]: px.dot(x, y, dw[-1])
    extras(px, f, spine=[(40, 66), (52, 62), (64, 60), (76, 58)], head=(102, 44), hscale=0.8)
    place()
    return px.img()


def redrock_bg(s, f, mood):
    pt = Painter(seed=216, key=(-0.4, -0.8, 0.45))
    rk = ramp('rust', None) if mood not in ('pale',) else ramp('stone_warm', None)
    pt.add(blob([(-6, 108), (-2, 86), (30, 76), (90, 74), (126, 80), (140, 108)]), rk, thick=10, flat=0.4)
    s.over(pt.render())
    for (x, y) in [(20, 88), (100, 84)]:
        s.fill((np.abs(s.yy - y - (s.xx - x) * 0.1) < 0.5) & (np.abs(s.xx - x) < 6), PAL.darker(rk[2], 1))


def clay_lizard(fi, f):
    return card(f, 'barrens', clay_draw, (100, 50), glow=(64, 56, 44), horizon_y=62, sun=(26, 18), bg=redrock_bg,
                avoid=lambda x, y: 84 < x < 120 and 40 < y < 64)


# ===================================================================== Tar Slime: a sticky mire grab, bones caught inside
def tar_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=217, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True, shift=-2); bn = R(f, 'bone', -1); shn = R(f, 'sheen', 0, default=f['body'])
    for (a, b) in [((32, 80), (8, 92)), ((96, 80), (122, 90))]:                                                       # tar reaching out along the ground
        pt.add(limb([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 4), b], [12, 8, 5]), body, thick=4, bias=-0.04)
    slime_core(pt, None, body, body, cx=64, cy=74, w=36, h=26, squash=0.25)
    img = pt.render(); px = Px(img)
    q = Painter(seed=218, key=(-0.4, -0.8, 0.45))
    q.add(limb([(72, 58), (80, 46), (84, 40)], [3, 3, 3]), bn, thick=1.4, seam=False); q.add(ell(85, 39, 2.6, 2.4), bn, thick=1.2, seam=False)   # a bone stuck in it
    q.add(ell(44, 78, 4, 3), bn, thick=1.6, seam=False)
    paste_over(px, q.render())
    px.stamp(40, 60, ['.ww', 'ww.', 'w..'], {'w': shn[-1]}); px.stamp(86, 64, ['w', 'w'], {'w': shn[-1]})
    ey = C(*f['eye']) if f.get('eye') else C('fur_cream', 3)
    px.stamp(54, 70, ['ee', 'ee'], {'e': ey}); px.stamp(70, 70, ['ee', 'ee'], {'e': ey})
    px.stamp(56, 78, ['mmmmmmmmmm', '.mmmmmmmm.'], {'m': C(f.get('mouth', 'berry'), 1)})
    for (x, y) in [(12, 92), (118, 90), (30, 94), (96, 94)]: px.line([(x, y), (x, y + 4)], body[1])
    extras(px, f, spine=[(48, 52), (64, 48), (80, 52)], head=None)
    place()
    return px.img()


def tar_slime(fi, f):
    return card(f, 'barrens', tar_draw, (62, 70), glow=(64, 62, 46), horizon_y=62, sun=(24, 18), fg=bones_fg, shadow=(64, 98, 40, 3),
                avoid=lambda x, y: 48 < x < 80 and 62 < y < 84)


# ===================================================================== Mesa Ram: leaping the gap between cliffs
def ibex_draw(f, rim):
    place(rot=-10, cx=64, cy=56, k=1.0, dx=0, dy=4)
    pt = Painter(rim_col=rim, seed=219, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0); hf = R(f, 'hoof', 0); hr = R(f, 'horn', -1)
    from art93_c_zfix import ridges
    # far legs: the foreleg folded under the chest, the hind leg thrown back off the cliff
    pt.add(limb([(80, 54), (83, 63), (92, 61), (88, 68)], [9, 5.4, 4, 3.6]), body, bias=-0.16); pt.add(ell(87.5, 69.5, 2.8, 2, 30), hf, cast=False, bias=-0.12)
    pt.add(limb([(42, 52), (35, 60), (25, 62), (14, 66)], [12, 7, 4.2, 3.6]), body, bias=-0.16); pt.add(ell(12.5, 66.5, 2.8, 2, -20), hf, cast=False, bias=-0.12)
    pt.add(ell(31, 44, 3, 4, 30), dk, thick=2, cast=False)                                                              # short tail
    pt.add(blob([(32, 50), (36, 41), (52, 36), (70, 36), (84, 41), (90, 52), (80, 62), (56, 62), (40, 60)]), body, thick=11, fur=0.1, flow=180,
           marks=[(blob([(86, 54), (80, 64), (58, 64), (46, 60), (62, 58), (78, 56)]), bel, 0.25, 0.08)])
    pt.add(blob([(32, 42), (46, 42), (50, 54), (42, 62), (32, 58)]), body, thick=8, fur=0.1, seam='all')               # the haunch
    pt.add(limb([(38, 56), (31, 65), (20, 67), (8, 71)], [12, 7.5, 4.4, 3.8]), body, seam='all'); pt.add(ell(6.5, 71.5, 3, 2.1, -20), hf, cast=False)
    pt.add(limb([(86, 54), (89, 64), (99, 62), (95, 70)], [10, 5.8, 4.2, 3.8]), body, seam='all'); pt.add(ell(94.5, 71.5, 3, 2.1, 30), hf, cast=False)
    # neck, head and beard
    pt.add(limb([(80, 46), (88, 36), (94, 29)], [13, 10, 8]), body, seam=False, cast=False)
    pt.add(blob([(88, 26), (96, 21), (104, 24), (110, 30), (108, 35), (100, 35), (93, 33)]), body, thick=5,
           marks=[(blob([(103, 29), (110, 30), (107, 35), (101, 34)]), dk, 0.0)])
    pt.add(blob([(96, 33), (102, 34), (100, 42), (97, 40)]), dk, thick=1.6, cast=False, fur=0.2, flow=90)               # beard
    pt.add(tri((90, 26), (94, 27), (84, 30)), body, bulge=0.5, cast=False)                                              # ear
    img = pt.render(); px = Px(img)
    # the long swept-back horns: the far one behind, the near one ringed with ridges
    q = Painter(seed=5)
    hb = [(96, 23), (90, 12), (80, 6), (70, 7), (63, 12)]; ha = [(93, 24), (86, 13), (76, 8), (66, 10), (60, 16)]
    q.add(limb(hb, [5, 4.4, 3.6, 2.6, 1.4]), hr, thick=1.6, seam=False, bias=-0.16)
    q.add(limb(ha, [6, 5.4, 4.4, 3.2, 1.6]), hr, thick=1.8, seam=False)
    paste_over(px, q.render())
    ridges(px, ha, [6, 5.4, 4.4, 3.2, 1.6], PAL.darker(hr[1], 1), every=2, n=6, start=1, skip_end=4)
    eye_px(px, 98, 26, f, default=('petal_yellow', 2))
    px.dot(109, 31, INK)
    extras(px, f, spine=[(48, 40), (58, 38), (68, 38)], head=None)
    place()
    return px.img()


def cliffs_bg(s, f, mood):
    pt = Painter(seed=220, key=(-0.4, -0.8, 0.45))
    rk = ramp('barrens', None) if mood not in ('night', 'dusk') else [PAL.darker(c, 1) for c in ramp('barrens', None)]
    pt.add(poly([(-10, 72), (26, 70), (32, 76), (30, 140), (-10, 140)]), rk, thick=12, flat=0.5)
    pt.add(poly([(100, 68), (140, 66), (140, 140), (104, 140), (98, 80)]), rk, thick=12, flat=0.5)
    s.over(pt.render())
    s.fill((s.xx > 32) & (s.xx < 98) & (s.yy > 72), PAL.darker(mood_cols('barrens', mood)['far'], 1))


def mesa_ram(fi, f):
    return card(f, 'barrens', ibex_draw, (98, 26), glow=(64, 46, 44), horizon_y=60, sun=(22, 18), bg=cliffs_bg,
                avoid=lambda x, y: 86 < x < 112 and 16 < y < 38)


# ===================================================================== Ossuary Walker: the bone giant, its fist raised for the grave quake
def colossus_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=221, key=(-0.4, -0.8, 0.45))
    bn = R(f, 'bone', main=True); gl = R(f, 'glow', 0); hr = R(f, 'horn', -1, default=f['bone'])
    for (pts, w) in [([(56, 66), (50, 82), (48, 98)], [7, 5, 6]), ([(72, 66), (78, 82), (80, 98)], [7, 5, 6])]:
        pt.add(limb(pts, w), bn, seam='all')
    pt.add(limb([(64, 70), (64, 30)], [5, 6]), bn, thick=2)                                                             # spine
    pt.add(ell(64, 66, 12, 6), bn, thick=3)                                                                             # pelvis
    for i, y in enumerate((36, 42, 48, 54)):                                                                           # ribs
        w = 16 - i * 1.5
        pt.add(limb([(64 - w, y + 4), (64 - w * 0.6, y - 2), (64, y)], [2.6, 2.6, 2]), bn, thick=1.2, seam='all')
        pt.add(limb([(64, y), (64 + w * 0.6, y - 2), (64 + w, y + 4)], [2, 2.6, 2.6]), bn, thick=1.2, seam='all')
    pt.add(blob([(42, 30), (52, 26), (76, 26), (86, 30), (80, 34), (48, 34)]), bn, thick=3)                             # collar
    pt.add(limb([(46, 30), (34, 44), (26, 58)], [6, 5, 4.5]), bn, seam='all', bias=-0.06)
    pt.add(ell(24, 62, 5, 5), bn, thick=3, bias=-0.06)
    pt.add(limb([(82, 30), (96, 22), (104, 8)], [6, 5, 4.5]), bn, seam='all')                                           # fist raised
    pt.add(ell(105, 4, 6, 6), bn, thick=3)
    pt.add(blob([(54, 26), (52, 14), (58, 6), (70, 6), (76, 14), (74, 26), (64, 28)]), bn, thick=6)                       # skull
    img = pt.render(); px = Px(img)
    horns(px, hr, (56, 10), (44, -2), w=3.6, back=((72, 10), (84, -2)))
    q = Painter(seed=222, outline=False, amb=0.7); q.add(ell(64, 46, 7, 8), gl, thick=3, seam=False, cast=False); paste_over(px, q.render())
    ey = C(*f['eye']) if f.get('eye') else gl[-1]
    px.stamp(57, 14, ['kkk.kkk', 'kek.kek', 'kkk.kkk'], {'k': INK, 'e': ey})
    px.stamp(60, 22, ['wkwkwkw'], {'w': bn[-1], 'k': INK})
    extras(px, f, spine=None, head=None)
    place()
    return px.img()


def bone_colossus(fi, f):
    return card(f, 'barrens', colossus_draw, (63, 15), glow=(64, 44, 48), horizon_y=62, sun=(22, 20), shadow=(64, 99, 30, 3),
                fg=lambda s, f_, m: (quake_fg(s, f_, m, 64, 99), bones_fg(s, f_, m)), avoid=lambda x, y: 50 < x < 78 and 6 < y < 26)


CARDS = {'sand_skink': sand_skink, 'prickle_walker': prickle_walker, 'sun_cobra': sun_cobra, 'dust_jackal': dust_jackal, 'dune_strider': dune_strider,
         'dome_tortoise': dome_tortoise, 'sandstone_golem': sandstone_golem, 'carrion_bird': carrion_bird, 'clay_lizard': clay_lizard,
         'tar_slime': tar_slime, 'mesa_ram': mesa_ram, 'bone_colossus': bone_colossus}
