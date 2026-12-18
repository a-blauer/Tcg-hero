# 0.92.2: creature card pictures in the new shared style (art93_kit). One function per species: (form index, form) -> (tall image,
# focus). Run from art_src:  python3 art93_cards.py [ids...] [--only=0] [--preview]
import math, os, sys, json
import numpy as np
from PIL import Image
from art93_kit import *              # noqa: F401,F403
import art93_kit as K

# ===================================================================== moods (the hour a form is painted at)
MOODS = {
    'base':   dict(sky=[('light_warm', 2), ('petal_yellow', 4), ('petal_yellow', 3), ('cloth_orange', 3)], sun=('petal_white', 4),
                   far=('leaf_autumn', 2), mid=('leaf_red', 1), rim=('petal_yellow', 4), key=(-0.45, -0.6, 0.66)),
    'wild':   dict(sky=[('cloth_purple', 2), ('petal_violet', 2), ('magic_pink', 2), ('cloth_orange', 2)], sun=('cloth_orange', 4),
                   far=('cloth_purple', 1), mid=('berry', 1), rim=('cloth_orange', 4), key=(-0.5, -0.55, 0.66)),
    'pale':   dict(sky=[('light_cool', 2), ('cloth_white', 3), ('cloth_white', 4), ('salt', 4)], sun=('petal_white', 4),
                   far=('stone', 3), mid=('stone', 2), rim=('petal_white', 4), key=(-0.45, -0.6, 0.66)),
    'night':  dict(sky=[('cloth_navy', 0), ('cloth_navy', 1), ('cloth_blue', 1), ('cloth_blue', 2)], sun=('snow', 7),
                   far=('cloth_navy', 1), mid=('slate', 0), rim=('light_cool', 2), key=(-0.45, -0.6, 0.66)),
    'gilded': dict(sky=[('cloth_yellow', 3), ('petal_yellow', 4), ('light_warm', 2), ('light_warm', 1)], sun=('petal_white', 4),
                   far=('leaf_gold', 2), mid=('leaf_gold', 1), rim=('petal_white', 4), key=(-0.45, -0.6, 0.66)),
}


def mood_for(f):
    k = kind_of(f['name'])
    return {'base': 'base', 'wild': 'wild', 'pale': 'pale', 'gilded': 'gilded'}.get(k, 'night'), k


def col(spec):
    return C(*spec)


# ===================================================================== Bramble Fox (thorn_fox): the thorn pounce at the forest edge
def fox_creature(f, mood):
    M = MOODS[mood]
    place(rot=9, cx=64, cy=45, k=0.96, dx=1, dy=4)
    pt = Painter(back=(0.8, -0.5, -0.3), rim_col=col(M['rim']), seed=7)
    fur = ramp(f['body'], f.get('first'))
    belly = ramp(f['belly'], None)
    dark = ramp(f['socks'], None)
    tipr = ramp(f['tip'], None)
    sock_f = poly([(97, 60), (124, 60), (124, 96), (99, 96)])
    # far legs (behind the body, in its shadow)
    pt.add(limb([(82, 53), (89, 64), (100, 73), (107, 77)], [10, 6, 4.5, 4.5]), fur, bias=-0.14, fur=0.06, flow=60, marks=[(sock_f, dark, 0.2)])
    pt.add(limb([(48, 45), (41, 56), (29, 61), (19, 60)], [12, 7, 4.5, 4]), fur, bias=-0.14, fur=0.06, flow=200,
           marks=[(poly([(4, 52), (25, 52), (25, 72), (4, 72)]), dark, 0.2)])
    pt.add(ell(108, 78, 3.6, 2.2, 20), dark, bias=-0.1, cast=False)
    pt.add(ell(18, 60, 3.4, 2.1, -10), dark, bias=-0.1, cast=False)
    # the tail, a big brush streaming up behind
    tail = limb([(37, 36), (28, 30), (18, 23), (11, 16), (7, 10)], [8, 12.5, 14, 12.5, 7], n=10)
    pt.add(tail, fur, fur=0.16, flow=215, thick=6, marks=[(poly([(0, -12), (17, -12), (15, 14), (0, 21)]), tipr, 0.35)])
    # body: deep chest, tucked waist, round haunch, the spine arched
    body = blob([(31, 34), (40, 28), (52, 26), (66, 28), (79, 34), (88, 40), (95, 49), (94, 59), (87, 64), (78, 62), (68, 57),
                 (57, 53), (47, 51), (38, 48), (31, 42)])
    bmarks = [(blob([(97, 49), (96, 60), (87, 65), (76, 62), (64, 56), (70, 55), (82, 56), (90, 52)]), belly, 0.3, 0.14)]
    if f.get('stripes'):
        st = ramp(f['stripes'], None)
        for x in (44, 54, 64, 74):
            bmarks.append((poly([(x - 2, 22), (x + 3, 22), (x + 1, 38), (x - 3, 38)]), st, 0.2))
    pt.add(body, fur, fur=0.14, flow=195, thick=10, marks=bmarks)
    # near hind leg: the big thigh over the haunch, then shin and long foot kicked out behind
    pt.add(blob([(35, 33), (47, 35), (51, 44), (45, 53), (35, 55), (28, 49), (29, 39)]), fur, fur=0.12, flow=210, thick=8)
    pt.add(limb([(34, 51), (24, 54), (14, 52), (7, 48)], [7, 5, 4.5, 4.5]), fur, fur=0.06, flow=190, seam='all',
           marks=[(poly([(0, 40), (16, 42), (16, 64), (0, 64)]), dark, 0.2)])
    pt.add(ell(6.5, 47.5, 3.6, 2.4, -25), dark, cast=False)
    # neck (no seam with the body: one animal)
    pt.add(blob([(82, 37), (92, 39), (100, 47), (100, 58), (92, 63), (85, 57)]), fur, fur=0.1, flow=150, seam=False, cast=False,
           marks=[(blob([(102, 50), (100, 61), (90, 64), (87, 58), (95, 55)]), belly, 0.25, 0.14)])
    # near front leg reaching for the ground, paw open
    pt.add(limb([(87, 52), (94, 62), (104, 70), (112, 73)], [11, 7, 5, 5]), fur, fur=0.06, flow=40, marks=[(sock_f, dark, 0.2)])
    pt.add(ell(113, 73.5, 4, 2.4, 15), dark, cast=False)
    # far ear, head, near ear
    pt.add(tri((90.5, 44), (98.5, 41), (91.5, 25)), fur, bulge=0.6, cast=False, bias=-0.1,
           marks=[(poly([(84, 14), (100, 14), (100, 33), (84, 33)]), dark, 0.0)])
    head = blob([(91, 45), (96, 39.5), (104, 40), (110, 46), (117, 53), (122, 57), (120, 61), (113, 62), (104, 61.5), (97, 59.5), (92, 53)])
    pt.add(head, fur, fur=0.05, flow=20, thick=7,
           marks=[(blob([(93, 54), (101, 56.5), (110, 58), (118, 59.5), (115, 63), (104, 63.5), (96, 62)]), belly, 0.0)])
    pt.add(tri((97.5, 44), (108, 44.5), (105, 24.5)), fur, bulge=0.6,
           marks=[(poly([(94, 14), (116, 14), (116, 32), (94, 32)]), dark, 0.0),
                  (tri((100, 42.5), (105.5, 43), (104.4, 31)), belly, 0.0)])
    img = pt.render()
    px = Px(img); ink = C('ink', 0)
    # eye: amber almond, dark pupil, a catchlight; nose; the mouth line
    iris = C('petal_yellow', 3) if f['eye'][0] == 'ink' else C(*f['eye'])
    px.stamp(104, 47, ['.kkkk.', 'kwyykk', '.kkkkk'], {'k': ink, 'w': C('petal_white', 4), 'y': iris})
    px.stamp(120.5, 55.5, ['kk.', 'kkk'], {'k': ink})
    px.line([(110, 60), (114, 60), (119, 59)], C(f['socks'], 0))
    # burrs caught in the coat: small spiky seed heads (Frost: ice crystals grown along the spine instead)
    if f.get('crystals'):
        cr_ = ramp(f['crystals'], None)
        for (x, y, h_) in [(46, 27, 6), (55, 25, 8), (64, 27, 7), (73, 31, 6), (24, 24, 5), (16, 18, 4)]:
            q = Painter(seed=3); q.add(poly([(x - 2, y + 1), (x + 2, y + 1), (x + 1.2, y - h_), (x + 0.2, y - h_ + 1)]), cr_, thick=1.2, seam=False)
            qa = np.array(q.render()); px.a = np.where(qa[..., 3:4] > 0, qa, px.a)
    else:
        br = ramp(f.get('burrs', 'leaf'), None)
        for (x, y) in [(55, 30), (68, 33), (42, 37), (21, 25), (13, 19), (79, 39), (38, 50)]:
            px.stamp(x - 1, y - 1, ['d.d', '.mh', 'dmd'], {'d': br[0], 'm': br[1], 'h': br[3]})
    place()
    return px.img(), pt


def forest_edge(f, mood, seed=3):
    M = MOODS[mood]; s = Scene()
    sky = [col(c_) for c_ in M['sky']]
    s.vgrad(-22, 66, sky, top=True, wob=1.5)
    sun = col(M['sun'])
    s.glow(110, 16, [26, 18], [sky[-1], sky[-2] if mood != 'night' else col(('cloth_blue', 2))])
    s.disc(110, 16, 9, sun)
    rng = np.random.RandomState(seed)
    far = col(M['far']); mid = col(M['mid'])
    # far tree line: one soft silhouette
    s.ridge(lambda x: 52 - 5 * abs(math.sin(x * 0.10 + 1.0)) - 2.5 * math.sin(x * 0.31), far)
    # nearer crowns: clusters of round masses, lit on top
    midL = PAL.lighter(mid, 1)
    for i in range(10):
        x = 2 + i * 14.5 + rng.randint(-3, 3); r = 8 + rng.randint(0, 6); y = 58 - r * 0.6
        s.disc(x, y, r, mid, ry=r * 0.85); s.disc(x - r * 0.25, y - r * 0.3, r * 0.55, midL, ry=r * 0.45)
    s.ridge(lambda x: 62 + 1.2 * math.sin(x * 0.2), PAL.darker(mid, 1))
    # the meadow, lit from the sun: wavy bands, tufts and fallen leaves
    g = ramp('wheat', None) if mood in ('base', 'gilded') else ramp('grass_autumn', None) if mood == 'wild' else (ramp('stone', None) if mood == 'pale' else ramp('grass_forest', None))
    s.vgrad(64, 202, [g[3], g[2], g[3], g[2], g[1], g[2], g[1], g[0]], wob=1.2, seed=seed)
    for i in range(70):
        x = rng.uniform(0, 134); y = rng.uniform(66, 200); h = 1 + int((y - 60) / 30)
        c_ = g[min(4, 2 + (i % 3))] if i % 2 else g[max(0, 1 - (i % 2))]
        s.fill((np.abs(s.xx - x) < 0.6) & (s.yy > y - h) & (s.yy <= y), c_)
    lv = [C('leaf_autumn', 3), C('leaf_red', 3), C('leaf_gold', 3)] if mood in ('base', 'wild', 'gilded') else [C('leaf_dark', 3)]
    for i in range(40):
        x = rng.uniform(0, 134); y = rng.uniform(68, 200)
        s.fill((np.abs(s.xx - x) < 1.1) & (np.abs(s.yy - y) < 0.6), lv[i % len(lv)])
    return s


def bramble(s, f, mood):
    """Foreground bramble at the bottom right: arching thorny canes, leaves, berries."""
    pt = Painter(rim_col=None, seed=2)
    cane = ramp('bark_dark', None)
    lf = ramp('leaf_red', None) if mood in ('base', 'wild') else ramp('leaf_dark', None)
    for pts, w in (([(86, 106), (94, 92), (106, 86), (120, 87), (136, 94)], 2.8), ([(104, 106), (112, 94), (124, 90), (137, 95)], 2.5)):
        pt.add(limb(pts, [w, w * 0.8]), cane, thick=1.5, seam=False)
    for (x, y, a) in [(96, 91, -30), (108, 87, 10), (120, 88, 30), (114, 95, -40), (128, 92, 20), (100, 98, 50), (90, 100, -20)]:
        pt.add(ell(x, y, 4.8, 2.5, a), lf, thick=2, seam=False)
    img = pt.render(); px = Px(img)
    for (x, y) in [(99, 88), (104, 86), (116, 85), (125, 89), (110, 93)]:
        px.dots([(x, y - 1), (x + 1, y - 2)], C('bark_pale', 3))
    for (x, y) in [(105, 92), (118, 91), (123, 96)]:
        px.dots([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], C('petal_red', 2)); px.dot(x, y, C('petal_red', 4))
    s.over(px.img())


def thorn_fox(fi, f):
    mood, kind = mood_for(f)
    s = forest_edge(f, mood)
    s.ground_shadow(62, 90, 32, 3.5)
    cr, pt = fox_creature(f, mood)
    s.over(cr)
    bramble(s, f, mood)
    img = s.img()
    img = epic_air(img, kind, avoid=lambda x, y: 88 < x < 122 and 38 < y < 66)
    return img, (106, 48)


def epic_air(img, kind, avoid=None, seed=5):
    if kind in ('base', 'wild', 'pale'):
        pts = scatter(0, -22, 134, 202, 10, 14, seed, avoid)               # a few drifting leaves / motes, sparse
        return motes(img, pts, [C('leaf_autumn', 4), C('cloth_orange', 3)], 'diag')
    if kind == 'gilded':
        pts = scatter(0, -22, 134, 202, 26, 10, seed, avoid)
        return motes(img, pts, [C('magic_gold', 4), C('magic_gold', 3), C('gold', 5)], 'plus')
    pts = scatter(0, -22, 134, 202, 26, 10, seed, avoid)
    cols = {'frost': [C('snow', 7), C('ice', 4)], 'storm': [C('magic_gold', 4), C('light_cool', 2)],
            'ember': [C('fire', 4), C('ember', 3)], 'bloom': [C('leaf_blossom', 5), C('magic_green', 4)]}.get(kind, [C('light_cool', 2), C('snow', 7)])
    return motes(img, pts, cols, 'plus')


# ===================================================================== Elder Bear: the ground pound in the old forest
def bear_creature(f, mood):
    M = MOODS[mood]
    place(rot=0, cx=100, cy=60, k=1.1, dx=-4, dy=-2)
    pt = Painter(back=(0.5, -0.85, -0.3), rim_col=col(M['rim']), rim_thr=0.35, seed=11)
    fur = ramp(f['body'], f.get('first'))
    bel = ramp(f['belly'], 1)
    muz = ramp(f['muzzle'], 1)
    dk = ramp(f['dark'], None)
    clr = ramp(f['claw'], None)
    stripes = ramp(f['stripes'], None) if f.get('stripes') else None
    # far legs: short, massive
    pt.add(limb([(38, 62), (40, 80), (42, 91)], [19, 15, 14]), fur, bias=-0.16, fur=0.1, flow=95)
    pt.add(blob([(33, 91), (38, 88), (46, 88), (51, 92), (50, 95), (32, 95)]), fur, bias=-0.16, cast=False, fur=0.08, flow=0, marks=[(poly([(28, 93.5), (56, 93.5), (56, 99), (28, 99)]), dk, 0.0)])
    pt.add(limb([(62, 56), (62, 77), (60, 90)], [21, 16, 15]), fur, bias=-0.16, fur=0.1, flow=95)
    pt.add(blob([(51, 90), (56, 87), (64, 87), (69, 91), (68, 95), (50, 95)]), fur, bias=-0.16, cast=False, fur=0.08, flow=0, marks=[(poly([(46, 93.5), (72, 93.5), (72, 99), (46, 99)]), dk, 0.0)])
    # the body: the hump of muscle over the shoulders, the back falling to a low round rump, long fur hanging under the belly
    body = blob([(7, 56), (9, 42), (19, 32), (35, 28), (49, 22), (60, 17), (72, 19), (83, 30), (90, 46), (88, 62), (80, 71),
                 (70, 73), (62, 70), (54, 74), (44, 71), (36, 74), (24, 71), (12, 67)])
    bm = [(blob([(89, 48), (88, 63), (80, 72), (66, 74), (50, 75), (36, 75), (40, 66), (60, 64), (78, 58)]), bel, 0.4, 0.12)]
    if stripes:
        for x in (24, 36, 48, 60):
            bm.append((poly([(x - 2, 16), (x + 3, 16), (x + 1, 42), (x - 3, 42)]), stripes, 0.3))
    pt.add(body, fur, fur=0.18, flow=160, thick=18, marks=bm)
    # near hind leg: a great round thigh, a thick lower leg, a wide flat paw
    pt.add(blob([(9, 44), (27, 40), (38, 52), (37, 70), (24, 77), (11, 70), (6, 57)]), fur, fur=0.16, flow=110, thick=13)
    pt.add(limb([(27, 70), (30, 83), (32, 91)], [20, 16, 15.5]), fur, fur=0.12, flow=95, seam='all')
    pt.add(blob([(21, 91), (27, 87), (37, 87), (43, 92), (42, 96), (20, 96)]), fur, cast=False, fur=0.08, flow=0, marks=[(poly([(16, 94.5), (48, 94.5), (48, 99), (16, 99)]), dk, 0.0)])
    # the thick neck and the lowered head (it roars at whatever stands in front of it)
    pt.add(blob([(75, 25), (88, 33), (97, 46), (97, 60), (87, 67), (79, 55)]), fur, fur=0.16, flow=140, seam=False, cast=False)
    pt.add(ell(87, 35.5, 5.4, 5.2), fur, bias=-0.1, cast=False, bulge=0.7, marks=[(ell(87.6, 36.4, 2.6, 2.6), muz, 0.0, -0.1)])   # far ear
    # lower jaw, dropped open (drawn before the skull, which overlaps its root)
    pt.add(blob([(98, 57), (106, 58), (114, 62), (118, 66.5), (114, 69), (105, 67), (98, 63)]), fur, thick=4, fur=0.06, flow=0,
           marks=[(blob([(104, 60), (114, 62), (119, 66.5), (114, 69.5), (106, 67)]), muz, 0.0, 0.1)])
    head = blob([(85, 47), (88, 39), (95, 35), (103, 36), (108, 41.5), (115, 44.5), (121.5, 48), (122, 53), (118, 55.5), (110, 56.5),
                 (102, 57.5), (93, 59), (87, 55)])
    pt.add(head, fur, fur=0.1, flow=10, thick=10, cast=False,
           marks=[(blob([(107, 42.5), (115, 44.5), (122.5, 48), (122.5, 54.5), (114, 56.5), (106, 57.5), (103, 50)]), muz, 0.15, 0.16)])
    pt.add(ell(95.5, 34, 5.8, 5.6), fur, cast=False, bulge=0.7, marks=[(ell(96.2, 35, 2.8, 2.8), muz, 0.0, -0.08)])                # near ear
    # near front leg: the slam, slanting forward, paw flat on the cracking ground
    pt.add(limb([(73, 36), (81, 57), (88, 76), (91, 88)], [29, 22, 18, 17]), fur, fur=0.14, flow=110, thick=12)
    pt.add(blob([(80, 89), (86, 85), (96, 85), (103, 90), (103, 95.5), (79, 96)]), fur, cast=False, fur=0.08, flow=0,
           marks=[(poly([(76, 94.5), (108, 94.5), (108, 99), (76, 99)]), dk, 0.0)])
    # moss and ferns on the old back
    if f.get('moss'):
        ms = ramp(f['moss'], None); mm = None
        for (x, y, rx, ry) in [(36, 28, 7, 3.5), (47, 23.5, 7, 4), (58, 19, 8, 4.5), (69, 20, 7, 4), (78, 26, 5, 3.5), (24, 33, 5, 3)]:
            e = ell(x, y, rx, ry, -20 if x < 55 else 15); mm = e if mm is None else (mm | e)
        pt.add(mm, ms, fur=0.25, flow=0, thick=3.5, bias=0.06, seam=False)
    img = pt.render()
    px = Px(img); ink = C('ink', 0)
    if f.get('fins'):
        fr = ramp(f['fins'], None)
        for (x, y, h_) in [(30, 30, 6), (42, 25, 8), (54, 19, 10), (65, 18, 9), (76, 24, 7)]:
            q = Painter(seed=3); q.add(poly([(x - 3, y + 2), (x + 3, y + 2), (x + 1.6, y - h_), (x + 0.2, y - h_ + 1)]), fr, thick=1.5, seam=False)
            qa = np.array(q.render()); px.a = np.where(qa[..., 3:4] > 0, qa, px.a)
    if f.get('moss'):
        ms = ramp(f['moss'], None)
        for (x, y) in [(32, 25), (44, 20), (55, 15), (66, 16), (75, 21)]:                         # fern fronds sticking up
            px.line([(x, y), (x - 1, y - 3), (x + 1, y - 5)], ms[3]); px.dot(x - 2, y - 2, ms[2]); px.dot(x + 1, y - 3, ms[2])
        for (x, y) in [(50, 19), (63, 14)]:                                                        # two little toadstools
            px.stamp(x - 1, y - 3, ['.rr.', 'rwrr', '.cc.', '.c..'], {'r': C('petal_red', 2), 'w': C('petal_white', 4), 'c': C('petal_white', 3)})
    # eye: small and fierce under a heavy brow, a glint; an old scar across it; grizzled hairs on the muzzle
    iris = C(*f['eye']) if f['eye'][0] != 'ink' else C('petal_yellow', 2)
    px.line([(100, 40), (103, 39.5), (106, 41.5)], fur[0])
    px.stamp(102, 41, ['kkk', 'kyw', 'kkk'], {'k': ink, 'y': iris, 'w': C('petal_white', 4)})
    px.line([(100, 36.5), (106, 46.5)], muz[-1])
    for (x, y) in [(110, 47), (113, 49), (116, 48), (109, 51), (112, 52), (118, 51)]: px.dot(x, y, C('hair_gray', 4))
    # the big nose; the roar: dark mouth between the jaws, a red tongue, fangs above and below
    px.stamp(119, 46.5, ['.kkk', 'kkkk', 'kkkk', '.kk.'], {'k': ink})
    px.stamp(102, 57, ['dddddddddddddd..', '.ddmmmmmmmdddd..', '..dddmmmmmmddd..', '....dddddddddd..', '........ddd.....'],
             {'d': C('berry', 0), 'm': C('petal_red', 1)})
    w_ = C('petal_white', 4)
    px.stamp(114, 56, ['w', 'w', 'w'], {'w': w_}); px.stamp(106, 57, ['w', 'w'], {'w': w_})
    px.stamp(113, 60.5, ['w', 'w'], {'w': w_}); px.stamp(106, 59.5, ['w'], {'w': w_})
    # claws: pale hooks at the front of each near paw
    for (x, y) in [(98, 94), (101, 94), (103.5, 93), (37, 94), (40, 94), (42.5, 93)]:
        px.stamp(x, y, ['cc', '.d'], {'c': clr[-1], 'd': clr[1]})
    place()
    return px.img(), pt


def old_forest(f, mood, seed=5):
    """The old forest: huge trunks, a bright gap behind, light falling through."""
    M = MOODS[mood]; s = Scene(); rng = np.random.RandomState(seed)
    sky = [col(c_) for c_ in M['sky']]
    s.vgrad(-22, 70, sky, top=True, wob=1.5)
    far = col(M['far']); mid = col(M['mid'])
    tr = ramp('bark', None) if mood not in ('pale', 'night') else ramp('stone', None) if mood == 'pale' else ramp('slate', None)
    lf = ramp('leaf_dark', None) if mood in ('base', 'gilded') else ramp('leaf_teal', None) if mood == 'pale' else ramp('cloth_navy', None)
    # far trunks, pale with distance
    for x, w_ in ((14, 6), (40, 5), (70, 7), (104, 5), (124, 6)):
        s.fill((np.abs(s.xx - x) < w_ / 2) & (s.yy < 80), far)
    # canopy: dark leaf masses across the top
    for i in range(12):
        x = -4 + i * 12.5 + rng.randint(-3, 3); r = 10 + rng.randint(0, 7)
        s.disc(x, -6 + rng.randint(0, 10), r, lf[1], ry=r * 0.8); s.disc(x - 3, -9 + rng.randint(0, 8), r * 0.6, lf[2], ry=r * 0.5)
    # light shafts from the upper left (one step lighter where they fall)
    for x0 in (30, 52, 80):
        m = (s.xx > x0 + (s.yy + 22) * 0.55) & (s.xx < x0 + 7 + (s.yy + 22) * 0.62) & (s.yy < 92)
        s.shade(m, -1)
    # near trunks framing the scene, roots spreading
    for x, w_ in ((3, 10), (129, 9)):
        m = (np.abs(s.xx - x) < w_ / 2 + np.maximum(0, s.yy - 70) * 0.25) & (s.yy < 96)
        s.fill(m, tr[1]); s.fill(m & (s.xx < x - w_ / 2 + 3 + np.maximum(0, s.yy - 70) * 0.1), tr[2])
    # the forest floor
    g = ramp('grass_forest', None) if mood not in ('pale', 'night') else ramp('stone', None) if mood == 'pale' else ramp('grass_forest', None)
    s.vgrad(74, 202, [g[3], g[2], g[3], g[2], g[1], g[2], g[1], g[0]], wob=1.2, seed=seed)
    for i in range(60):
        x = rng.uniform(0, 134); y = rng.uniform(76, 200); h = 1 + int((y - 70) / 30)
        s.fill((np.abs(s.xx - x) < 0.6) & (s.yy > y - h) & (s.yy <= y), g[4] if i % 2 else g[1])
    return s


def ground_pound(s, cx=88, cy=97, mood='base'):
    """Cracks running out from the paw, chunks of earth thrown up, dust."""
    rng = np.random.RandomState(4)
    for ang in (-170, -140, -20, 10, 30, 160, 190):
        a = math.radians(ang); L = rng.uniform(14, 26); pts = []
        x, y = cx, cy
        for k in range(6):
            x += math.cos(a) * L / 6 + rng.uniform(-1, 1); y += abs(math.sin(a)) * L / 18 + rng.uniform(-0.4, 0.6); pts.append((x, y))
        for (x0, y0), (x1, y1) in zip([(cx, cy)] + pts[:-1], pts):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for k in range(n + 1):
                t = k / max(1, n); X, Y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                s.shade((np.abs(s.xx - X) < 0.7) & (np.abs(s.yy - Y) < 0.7), 2)
    pt = Painter(seed=9)
    rk = ramp('stone', None)
    for (x, y, r_, a_) in [(100, 76, 3.4, 20), (110, 86, 2.6, -30), (60, 84, 2.4, 40), (94, 68, 2.0, 0), (118, 74, 2.0, 60), (64, 72, 1.8, -10)]:
        q = [(x + r_ * math.cos(math.radians(a_ + d)), y + r_ * 0.85 * math.sin(math.radians(a_ + d))) for d in (0, 70, 150, 215, 290)]
        pt.add(poly(q), rk, thick=max(1.2, r_ * 0.7), seam=False, flat=0.5)
    for (x, y, r_) in [(70, 95, 9), (80, 92, 7), (102, 92, 9), (114, 95, 7), (92, 89, 6)]:     # dust: the ground's own light, raised
        s.shade(((s.xx - x) / r_) ** 2 + ((s.yy - y) / (r_ * 0.6)) ** 2 <= 1, -1)
        s.shade(((s.xx - x + 1) / (r_ * 0.55)) ** 2 + ((s.yy - y + 1) / (r_ * 0.33)) ** 2 <= 1, -1)
    return None, pt.render()


def elder_bear(fi, f):
    mood, kind = mood_for(f)
    s = old_forest(f, mood)
    s.ground_shadow(52, 97, 56, 5)
    cr, pt = bear_creature(f, mood)
    s.over(cr)
    dust, rocks = ground_pound(s, mood=mood)
    s.over(rocks)
    img = s.img()
    img = epic_air(img, kind, avoid=lambda x, y: 80 < x < 124 and 28 < y < 72)
    return img, (100, 44)


# ===================================================================== Cackle Hound (laughing_hyena): the cackle on the rock
def hyena_creature(f, mood):
    M = MOODS[mood]
    place(rot=0, cx=64, cy=52, k=1.12, dx=-2, dy=0)
    pt = Painter(back=(0.55, -0.8, -0.3), rim_col=col(M['rim']), rim_thr=0.35, seed=21)
    fur = ramp(f['body'], max(0, f.get('first', 2) - 1))
    bel = ramp(f['belly'], max(0, f.get('belly_first', 3) - 1))
    dk = ramp(f['dark'], max(0, f.get('dark_first', 2) - 2))
    sk = ramp(f['socks'], max(0, f.get('socks_first', 2) - 2))
    mn = ramp(f['mane'], max(0, f.get('mane_first', 2) - 2))
    mz = ramp(f['muzzle'], max(0, f.get('muzzle_first', 2) - 2))
    tp_ = ramp(f['tip'], max(0, f.get('tip_first', 2) - 2))
    spr = ramp(f['spots'], max(0, f.get('dark_first', 2) - 2)) if f.get('spots') else None
    st = ramp(f['stripes'], None) if f.get('stripes') else None
    pat = spr or st
    def spots(pts, r=2.0):
        out = []
        for (x, y) in pts:
            out.append((ell(x, y, r, r * 0.8, 20), pat, 0.25) if spr else (poly([(x - 1.2, y - 4), (x + 1.4, y - 4), (x + 0.8, y + 4), (x - 1.6, y + 4)]), pat, 0.2))
        return out
    lowleg = lambda y0: poly([(0, y0 + 9), (134, y0 + 9), (134, 120), (0, 120)])
    # far legs
    pt.add(limb([(38, 52), (33, 66), (36, 80), (37, 86)], [12, 7, 5, 5]), fur, bias=-0.14, fur=0.06, flow=100,
           marks=[(lowleg(72), sk, 0.15)] + (spots([(36, 60)], 1.6) if pat else []))
    pt.add(limb([(66, 47), (68, 64), (70, 76), (71, 82)], [11, 7, 5.5, 5]), fur, bias=-0.14, fur=0.06, flow=95,
           marks=[(lowleg(70), sk, 0.15)])
    pt.add(ell(38.5, 86.5, 4, 2), sk, bias=-0.1, cast=False); pt.add(ell(72.5, 82.5, 4, 2), sk, bias=-0.1, cast=False)
    # the short tail with its black brush
    pt.add(limb([(27, 46), (22, 51), (20, 57), (20.5, 62)], [4, 3.5, 5, 6]), fur, fur=0.12, flow=100, thick=2.5,
           marks=[(poly([(10, 55.5), (30, 55.5), (30, 72), (10, 72)]), tp_, 0.35)])
    # body: high powerful shoulders, the back sloping down to low hindquarters
    body = blob([(25, 48), (29, 41), (40, 38), (54, 32), (66, 26), (76, 28), (82, 38), (82, 50), (76, 58), (62, 58), (48, 56),
                 (38, 58), (28, 56)])
    bm = [(blob([(82, 46), (78, 58), (64, 60), (50, 58), (40, 60), (46, 53), (64, 54), (76, 50)]), bel, 0.3, 0.08)]
    if pat: bm += spots([(36, 46), (46, 42), (56, 38), (66, 33), (44, 51), (58, 47), (70, 42), (52, 52), (74, 48), (30, 50)])
    pt.add(body, fur, fur=0.14, flow=170, thick=12, marks=bm)
    # near hind leg: a short strong thigh, the hock bent, the foot planted lower on the rock
    pt.add(limb([(32, 47), (31, 58), (26, 70), (29, 82), (30, 86)], [15, 11, 6, 5, 5]), fur, fur=0.1, flow=100, thick=7,
           marks=[(lowleg(74), sk, 0.15)] + (spots([(30, 54), (34, 49)], 1.8) if pat else []))
    pt.add(ell(31.5, 86.5, 4.2, 2.1), sk, cast=False)
    # the thick neck rising to the thrown-back head
    neck = blob([(66, 26), (75, 20), (84, 19), (90, 26), (88, 36), (82, 44), (74, 40)])
    pt.add(neck, fur, fur=0.12, flow=240, seam=False, cast=False,
           marks=[(blob([(88, 28), (86, 38), (81, 45), (78, 40), (84, 32)]), bel, 0.2, 0.06)] + (spots([(76, 28), (80, 34)], 1.6) if pat else []))
    # the mane: a dark ragged crest from the crown down the neck and over the withers
    crest = None
    for (x, y, a) in [(58, 30.5, -30), (63, 27.5, -35), (68, 24, -40), (72.5, 20.5, -45), (77, 17.5, -50), (81, 15.5, -55)]:
        e = ell(x, y, 3.2, 1.6, a); crest = e if crest is None else crest | e
    pt.add(crest, mn, fur=0.25, flow=135, thick=1.6, seam=False, cast=False, bias=0.2)
    # near front leg, braced on the higher rock
    pt.add(limb([(75, 44), (77, 60), (79, 74), (80, 81)], [12, 8, 6, 5.5]), fur, fur=0.06, flow=95, thick=6,
           marks=[(lowleg(68), sk, 0.15)] + (spots([(76, 52)], 1.6) if pat else []))
    pt.add(ell(81.5, 81.5, 4.2, 2.1), sk, cast=False)
    # far ear, lower jaw, skull and upper muzzle, near ear: the head thrown back, jaws wide in a cackle
    pt.add(ell(89, 12.5, 3.4, 4.0, 15), fur, bias=-0.1, cast=False, bulge=0.7, marks=[(ell(89.2, 13, 1.6, 2.2, 15), dk, 0.0)])
    pt.add(blob([(90, 25), (97, 23), (102.5, 21.5), (104, 24), (100, 27.5), (93, 29)]), fur, thick=3, fur=0.04, flow=0,
           marks=[(blob([(95.5, 23.5), (102.5, 21.5), (104.5, 24), (100, 28), (96, 28)]), mz, 0.0)])
    pt.add(ell(86, 21.5, 7.5, 7, -30), fur, fur=0.06, flow=230, thick=6)
    pt.add(blob([(87, 15.5), (93, 11.5), (98.5, 9), (102, 9.5), (102.5, 12.5), (99, 16), (93, 20), (88.5, 21)]), fur, thick=3.6, fur=0.04,
           flow=0, marks=[(blob([(94, 11), (98.5, 8.5), (102.5, 9.5), (103, 13), (99, 16.5), (95, 17)]), mz, 0.0)])
    pt.add(ell(81, 14, 3.8, 4.6, -25), fur, cast=False, bulge=0.7, marks=[(ell(81.2, 14.6, 1.8, 2.6, -25), dk, 0.0)])
    img = pt.render()
    px = Px(img); ink = C('ink', 0)
    if f.get('horns'):
        hr = ramp(f['horns'], None)
        q = Painter(seed=3)
        q.add(limb([(84, 11), (82, 5), (84, 0)], [2.4, 1.8, 1.0]), hr, thick=1.2, seam=False)
        q.add(limb([(89, 9), (89, 3), (92, -1)], [2.2, 1.6, 0.9]), hr, thick=1.2, seam=False, bias=-0.1)
        qa = np.array(q.render()); px.a = np.where(qa[..., 3:4] > 0, qa, px.a)
    # mouth: dark inside between the jaws, a pink tongue, small fangs; the nose at the tip; eye squeezed in glee
    px.stamp(92, 16, ['.....ddd', '...dddmd', '..ddmmmd', '.ddmmmd.', 'ddddd...'], {'d': C('berry', 0), 'm': C('petal_red', 2)})
    w_ = C('petal_white', 4)
    px.dot(99, 15, w_); px.dot(96, 17, w_); px.dot(100, 22, w_); px.dot(97, 23, w_)
    px.stamp(101.5, 8.5, ['kk', 'kk'], {'k': ink})
    eye = C(*f['eye']) if f['eye'][0] != 'ink' else C('petal_yellow', 2)
    px.stamp(87, 17, ['.kk', 'kye', 'k..'], {'k': ink, 'y': eye, 'e': ink})
    place()
    return px.img(), pt


def barrens_rock(f, mood, seed=8):
    """Badlands at the turn of the day: far mesas, the pack calling on a ridge, a cracked rock outcrop in front."""
    M = MOODS[mood]; s = Scene(); rng = np.random.RandomState(seed)
    sky = [col(c_) for c_ in M['sky']]
    s.vgrad(-22, 62, sky, top=True, wob=1.5)
    s.glow(26, 30, [24, 17], [sky[-1], sky[-2] if mood != 'night' else col(('cloth_blue', 2))])
    s.disc(26, 30, 10, col(M['sun']))
    far = col(M['far']); mid = col(M['mid'])
    # mesas: flat tops, steep sides
    s.ridge(lambda x: 50 - (12 if 40 < x < 70 else 0) - (7 if 96 < x < 128 else 0) + 2 * math.sin(x * 0.3), far)
    # the pack on the near ridge, small and dark against the sky: two more hyenas
    rr = ramp('barrens', None) if mood not in ('pale', 'night') else ramp('stone', None)
    s.ridge(lambda x: 60 - 5 * math.exp(-((x - 112) / 18) ** 2) + 1.2 * math.sin(x * 0.4), rr[1])
    for (x0, y0, k) in [(104, 54, 1.0), (118, 54.5, 0.85)]:
        sil = PAL.darker(rr[1], 2)
        s.fill((((s.xx - x0) / (6 * k)) ** 2 + ((s.yy - y0 + 3.5 * k) / (2.6 * k)) ** 2 <= 1), sil)
        s.fill((((s.xx - x0 - 6 * k) / (2.4 * k)) ** 2 + ((s.yy - y0 + 7 * k) / (2.2 * k)) ** 2 <= 1), sil)            # head up
        s.fill((np.abs(s.xx - x0 - 7.5 * k) < 1.2 * k) & (s.yy > y0 - 11 * k) & (s.yy < y0 - 7 * k) & (s.xx > x0 + 6 * k), sil)  # muzzle raised
        for lx in (-4, -1.5, 2.5, 4.5):
            s.fill((np.abs(s.xx - x0 - lx * k) < 0.6) & (s.yy > y0 - 2 * k) & (s.yy < y0 + 1), sil)
    g = ramp('barrens', None) if mood not in ('pale', 'night') else ramp('stone', None)
    s.vgrad(62, 202, [g[4], g[3], g[4], g[3], g[2], g[3], g[2], g[1]], wob=1.2, seed=seed)
    # the rock the hound stands on: stepped slabs, lit tops, cracks
    pt = Painter(seed=12, back=(0.5, -0.85, -0.3))
    rk = ramp('sandstone', None) if mood not in ('pale', 'night') else ramp('stone', None)
    pt.add(poly([(14, 98), (16, 88), (26, 84.5), (46, 85), (58, 84), (64, 80.5), (88, 80.5), (100, 84), (108, 96), (112, 112), (10, 112)]),
           rk, thick=8, flat=0.6)
    img = pt.render(); px = Px(img)
    for pts in ([(40, 90), (44, 97), (42, 104)], [(78, 86), (74, 94), (77, 102)], [(96, 90), (99, 98)]):
        px.line(pts, PAL.darker(rk[1], 1))
    px.line([(26, 85), (46, 85.5)], rk[-1]); px.line([(64, 81), (88, 81)], rk[-1])
    return s, px.img()


def laughing_hyena(fi, f):
    mood, kind = mood_for(f)
    s, rock = barrens_rock(f, mood)
    s.over(rock)
    cr, pt = hyena_creature(f, mood)
    s.over(cr)
    img = s.img()
    img = epic_air(img, kind, avoid=lambda x, y: 76 < x < 112 and 4 < y < 30)
    return img, (94, 18)


# ===================================================================== registry and output
import art92_cr1_canine as CAN, art92_cr1_heavy as HEAVY, art92_cr3_canids as CAN3
CARDS = {'thorn_fox': (thorn_fox, CAN.BFOX_FORMS), 'elder_bear': (elder_bear, HEAVY.BEAR_FORMS),
         'laughing_hyena': (laughing_hyena, CAN3.HYENA_FORMS)}


def build(sid, only=None):
    fn, forms = CARDS[sid]; tall = []; foc = None
    for i, f in enumerate(forms):
        if only is not None and i != only:
            tall.append(Image.new('RGBA', (W, H), (0, 0, 0, 255))); continue
        im, fo = fn(i, f); tall.append(im); foc = foc or fo
    return crop_rows(tall), row_focus(*foc), tall


def preview(sid, tall, path, scale=3, only=None):
    ims = tall if only is None else [tall[only]]
    w = sum(im.width for im in ims) + 6 * (len(ims) - 1)
    out = Image.new('RGBA', (w, H), (30, 30, 34, 255)); x = 0
    for im in ims: out.alpha_composite(im, (x, 0)); x += im.width + 6
    out.resize((out.width * scale, out.height * scale), Image.NEAREST).save(path)


if __name__ == '__main__':
    args = sys.argv[1:]; ids = [a for a in args if not a.startswith('--')] or list(CARDS)
    only = next((int(a.split('=')[1]) for a in args if a.startswith('--only=')), None)
    install = '--install' in args
    for sid in ids:
        sh, focus, tall = build(sid, only)
        preview(sid, tall, '/tmp/cardfix/%s_new.png' % sid, 3, only)
        for i, im in enumerate(tall):
            if only is None or i == only:
                im.crop(WIN[3]).resize((134 * 4, 104 * 4), Image.NEAREST).save('/tmp/cardfix/%s_z%d.png' % (sid, i))
        if install and only is None:
            sh.save(P('assets/card_art/%s.png' % sid))
            d = json.load(open(P('data/card_art.json'))); d[sid] = {'focus': focus, 'credit': ''}
            open(P('data/card_art.json'), 'w').write(json.dumps(d, indent=1) + '\n')
        print(sid, 'done')
