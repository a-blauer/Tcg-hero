# 0.92.0 (cards1): Emberleaf Vale's card pictures (CARD_ART_BRIEFS.md section F, 65-72): maples and gold trees, harvested fields,
# pumpkins, hay, the Roofless Chapel, amber afternoons and orange sunsets. pic(form_index, f) -> (tall picture, focus).
import math
import numpy as np
from art92_cards1_kit import *            # noqa: F401,F403
from art92_cards1_scene import *          # noqa: F401,F403
from art92_cards1_meadow import eye, face_layer, epic_air, deer_leg, antler, hoof, dust, flying_bits, thistle_tuft
from art92_cards1_thorn import owl_creature
import art92_cr1_hare as HARE, art92_cr1_odd as ODD, art92_cr1_deer as DEER, art92_cr1_boar as BOAR, art92_cr1_plants as PL
import art92_cr1_birds as BIRDS, art92_cr1_canine as CAN, art92_cr1_folk as FOLK

LEAVES = ['leaf_autumn', 'leaf_red', 'leaf_gold']


def vale_scene(t, hz=70, maples=((12, 34, 30), (108, 38, 34)), canopy_y=None, chapel=None, far_trees=True, seed=2):
    """Emberleaf Vale: a warm sky, far gold trees, maples, harvested ground."""
    s = Scene(t); sky(s, hz)
    if far_trees:
        treeline(s, roll(hz - 1, 3, 0.09, seed), 'leaf_autumn' if t['name'] not in ('night', 'dusk') else 'bark_dark', 2 if t['name'] not in ('night',) else 1, seed=seed + 3, lobe=4.5)
    if chapel: chapel_ruin(s, chapel[0], hz + 1, chapel[1], chapel[2], t, far=1 if t['name'] not in ('night', 'dusk') else 0)
    hills(s, roll(hz + 2, 2, 0.07, seed + 1), C(*lift(t, ('grass_autumn', 4 if t['name'] not in ('night', 'dusk') else 1))))
    gr = 'grass_autumn'; gf = 3 if t['name'] not in ('night', 'dusk') else 0
    s.band(hz + 3, 210, C(*lift(t, (gr, gf + 1))))
    s.fill(ridge_mask(PC(), lambda x: hz + 3) & ~ridge_mask(PC(), roll(hz + 9, 2, 0.08, seed)), C(*lift(t, (gr, gf + 2))))
    for (x, h, w) in maples: maple(s, x, hz + 6, h, w, t, seed=int(x) + seed, far=0 if t['name'] not in ('night',) else 1)
    if canopy_y is not None: canopy(s, lambda x: canopy_y + 5 * math.sin(x * 0.1 + seed), t, 'leaf_red' if t['name'] not in ('night',) else 'bark_dark', 1, seed=seed + 9, lobe=8, dl=0.05)
    calm_bottom(s, 112, 2)
    return s


def leaf_pile(s, t, x0, x1, y_top, y_bot, seed=1, n=90, key=None, out=True, base=False):
    """A pile of fallen leaves: many overlapping leaf shapes in autumn colours, the top ones lit, an outline round the heap
    (base: a dark mound of leaves under them first, so no ground shows through)."""
    c = PC(key=key or t['key'], seed=seed); rng = np.random.RandomState(seed)
    mats = [c.mat(r, 3, 1) for r in LEAVES]
    if base:
        bm = c.mat('leaf_autumn', 2, 0); cx_ = (x0 + x1) / 2.0
        mound = c.poly([(x0, y_bot + 4), (x0 + (x1 - x0) * 0.12, y_top + (y_bot - y_top) * 0.45), (cx_, y_top + 3), (x1 - (x1 - x0) * 0.12, y_top + (y_bot - y_top) * 0.45), (x1, y_bot + 4)])
        c.paint(mound, bm, 0.3)
    for i in range(n):
        x = x0 + rng.rand() * (x1 - x0); yy = y_top + (y_bot - y_top) * (rng.rand() ** 0.7)
        cx = (x0 + x1) / 2; top = y_top + abs(x - cx) / ((x1 - x0) / 2) * (y_bot - y_top) * 0.6
        if yy < top: continue
        leaf_shape(c, x, yy, 10 + rng.rand() * 5, 4 + rng.rand() * 1.5, rng.rand() * 360, mats[i % 3], lit=0.35 + 0.4 * (1 - (yy - y_top) / max(1, y_bot - y_top)))
    img = single(c, 3) if out else render(c, 3); s.over(img); return c.m >= 0


# =========================================================================== 65. Leaf Hare: hiding in a leaf pile, one eye on us
def leaf_hare_creature(f, t):
    """Close: the head and its two leaf-shaped ears out of the pile, 3/4 facing left, one big side eye on us."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    c = PC(key=key); bd = c.mat(f['body'], 3, first); ei = c.mat(f['ear_in'], 3, None)
    ear = c.poly([(100, 42), (106, 26), (116, 8), (120, 18), (114, 34), (108, 46)]); c.form(ear, bd, sigma=2, amb=amb, dl=dl - 0.15)   # far ear: a pointed leaf
    c.paint(ear & c.poly([(103, 40), (108, 26), (116, 13), (115, 25), (109, 40)]), ei, 0.55)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    head = c.ellipse(98, 58, 19, 16) | c.ellipse(80, 64, 10, 9)
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl); c.paint(head & (c.ellipse(80, 70, 10, 4) | c.ellipse(96, 72, 14, 4)), bl, L, dl + 0.12)
    if f.get('leaf'):
        pass
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); ei = c.mat(f['ear_in'], 3, None)
    ear = c.poly([(86, 46), (82, 28), (82, 8), (90, -2), (96, 12), (96, 30), (94, 46)])                       # near ear: a pointed leaf, sun through it
    c.form(ear, bd, sigma=2.4, amb=amb, dl=dl)
    c.paint(ear & c.poly([(88, 44), (85.5, 28), (86, 10), (90, 3), (93, 14), (93, 30), (91.5, 44)]), ei, 0.7)
    if f.get('crystals'):
        cm = c.mat(f['crystals'], 3, None)
        for (x0, y0) in ((104, 44), (110, 48)): c.form(c.poly([(x0 - 2.5, y0 + 2), (x0 + 1, y0 - 7), (x0 + 3, y0 + 2)]), cm, sigma=0.8, dl=0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(80, 48), (76, 39), (83, 46)]), hn, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=-0.4, col='light_warm' if t['name'] == 'gold' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    eye(d, 83, 51, ec, 5, 6, glint=C('petal_white', 4))                                                        # one eye watching us
    d.dots([(82, 50), (83, 49), (84, 49), (85, 49), (86, 49), (87, 50)], PAL.darker(C(f['body'], first + 1), 2))
    d.dots([(70, 61), (71, 61), (70, 62), (71, 62)], C(*f['nose']))
    mid = C(f['dark'], 1)
    d.line([(90, 44), (88, 24), (89, 4)], mid); d.line([(104, 42), (110, 26), (117, 12)], mid)                   # the leaves' midribs
    d.line([(74, 66), (64, 64)], C('petal_white', 3)); d.line([(74, 67), (65, 70)], C('petal_white', 3))
    return face_layer(img, d)


def leaf_hare(fi, f, base='gold'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = vale_scene(t, hz=64, maples=((16, 44, 36), (60, 40, 30), (124, 46, 34)), canopy_y=2, far_trees=True, seed=4)
    for (xt, wt, xb, wb) in ((40, 10, 70, 26), (96, 8, 112, 20)):
        if t['name'] in ('gold', 'day', 'dawn'): shaft(s, xt, wt, xb, wb, -22, 104, 1)
    leaf_pile(s, t, 40, 140, 60, 106, seed=2, n=80, base=True)
    s.over(leaf_hare_creature(f, t))
    leaf_pile(s, t, 46, 140, 72, 110, seed=3, n=60)                                                       # leaves over its chin and body: it is hidden
    fl = PC(key=t['key']); fm = [fl.mat(r, 3, 1) for r in LEAVES]
    for i, (x, y, a) in enumerate(((10, 96, 30), (22, 100, 200), (34, 94, 120), (4, 104, 300), (46, 102, 80))): leaf_shape(fl, x, y, 12, 5, a, fm[i % 3], lit=0.5)
    s.over(single(fl, 2))
    img = falling_leaves(s.img(), [(30, 20), (14, 50), (44, 40), (70, 14), (118, 20), (60, 70)], [C(*c_) for c_ in AUTUMN_LEAF])
    img = epic_air(img, kind, 31, 84, 54, 14, 12)
    return snap(img), (84, 54)


# =========================================================================== 66. Acorn Squirrel: holding up the acorn it dug up
def squirrel_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    c = PC(key=key); tl = c.mat(f['tail'], 3, f.get('tail_first', 1))
    tail = c.limbm(c.curve([(74, 76), (92, 62), (94, 38), (80, 16), (62, 8), (46, 14)], 6), [16, 18, 18, 16, 13, 9])   # the bushy S of a tail, up and over
    c.form(tail, tl, sigma=4, amb=amb, dl=dl - 0.04)
    for k_ in range(6): c.l[c.rell(82 - k_ * 6, 30 - k_ * 2 + abs(k_ - 3) * 3, 1.0, 6, 60 - k_ * 25) & tail] -= 0.22   # strands
    if f.get('tail_tip'): c.paint(tail & c.ellipse(46, 14, 8, 6), c.mat(f['tail_tip'], 3, None), 0.6)
    if f.get('fins'):
        fm = c.mat(f['fins'], 3, None)
        for (x0, y0, a) in ((92, 50, -20), (90, 34, -60), (78, 18, -100)):
            r = math.radians(a); c.form(c.poly([(x0 - 2, y0), (x0 + math.cos(r) * 9, y0 + math.sin(r) * 9), (x0 + 2, y0 + 2)]), fm, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 1))
    body = c.ellipse(64, 70, 15, 16) | c.ellipse(64, 58, 11, 10)                                             # pear-shaped, widest at the hips
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl); c.paint(body & c.ellipse(64, 70, 9, 13), bl, L, dl + 0.1)
    for x in (52, 76): c.form(c.ellipse(x, 84, 8, 4), bd, amb=amb, dl=dl - 0.04)                              # the big hind feet, flat
    for x in (55, 73): c.form(c.ellipse(x, 76, 7, 8), bd, amb=amb, dl=dl)                                     # the haunches
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 1)); ac = c.mat(f['acorn'], 3, f.get('acorn_first', 2)); cp = c.mat(f['cap'], 3, None)
    head = c.ellipse(64, 44, 11.5, 10)
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl); c.paint(head & c.ellipse(64, 50, 7, 4), bl, L, dl + 0.12)
    for side in (-1, 1):
        ear = c.poly([(64 + side * 6, 37), (64 + side * 9, 26), (64 + side * 11, 36)]); c.form(ear, bd, sigma=1, amb=amb, dl=dl)
        c.form(c.ellipse(64 + side * 9.5, 25.5, 2.2, 3), bd, sigma=0.8, dl=dl - 0.1)                           # the ear tufts
    for side in (-1, 1): c.form(c.limbm([(64 + side * 8, 58), (64 + side * 7, 50), (64 + side * 4, 33)], [5, 4.2, 3.6]), bd, amb=amb, dl=dl)   # both arms up
    c.ball(c.ellipse(64, 30, 5.5, 6.5), ac, 62, 28, 6.5, 7, amb=0.35)                                         # ONE acorn, held up in both hands
    c.form(c.ellipse(64, 25, 6.5, 3), cp, sigma=1.0); c.form(c.rect(63.5, 19.5, 65, 23), cp, sigma=0.6)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(58, 36), (56, 29), (61, 35)]) | c.poly([(67, 35), (72, 29), (70, 36)]), hn, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=rim_of(t))
    d = PC(key=key); ec = C('ink', 0)
    for ex in (57, 68):
        d.dots([(ex, 42), (ex + 1, 42), (ex + 2, 42), (ex, 43), (ex + 1, 43), (ex + 2, 43), (ex, 44), (ex + 1, 44), (ex + 2, 44)], ec); d.dot(ex, 42, C('petal_white', 4))
    d.dots([(63, 48), (64, 48), (65, 48)], C('ink', 1)); d.dots([(62, 49), (66, 49)], C('soil', 2))             # a little dirt on its nose
    d.dots([(63, 50), (64, 51), (65, 50)], C('ink', 2))
    return face_layer(img, d)


def acorn_squirrel(fi, f, base='overcast'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = Scene(t); s.band(-30, 210, C(*lift(t, ('grass_autumn', 2 if t['name'] not in ('night', 'dusk') else 0))))
    c = PC(key=t['key'], seed=2); rm = c.mat('bark', 3, 1)                                                     # the roots of a big oak
    for pts, w in (([(-6, 10), (20, 22), (30, 50), (22, 90)], 12), ([(140, 4), (112, 18), (104, 48)], 11), ([(130, 70), (110, 96), (118, 130)], 9)):
        c.form(c.limbm(c.curve(pts, 8), [w, w * 0.8, w * 0.6]), rm, sigma=3)
    s.over(single(c, 3))
    leaf_pile(s, t, -6, 140, -10, 210, seed=5, n=120, out=False)
    hole = PC(key=t['key']); dm = hole.mat('dirt', 3, 2)
    hole.form(hole.ellipse(64, 92, 14, 5) & ~hole.ellipse(64, 93, 9, 3), dm, sigma=1.5); s.over(single(hole, 2))
    s.fill(ellipse_mask(W, H, 64, 93 + OY, 9, 3), C('soil', 1))
    caps = PC(key=t['key']); cm = caps.mat('bark', 3, 2)
    for (x, y) in ((22, 96), (104, 100), (96, 88)): caps.form(caps.ellipse(x, y, 3.5, 2.2), cm, sigma=0.8)
    s.over(single(caps, 1))
    s.set(shadow_on(s.img(), 64, 87, 22, 3.5, k=1))
    s.over(squirrel_creature(f, t))
    img = epic_air(s.img(), kind, 32, 63, 44, 12, 10)
    return snap(img), (63, 44)


# =========================================================================== 67. Maple Stag: charging downhill through falling maple leaves
def leaf5(c, cx, cy, r, m):
    """A five-pointed maple leaf hanging from (cx, cy - r)."""
    leaf = c.blank()
    for k_ in range(5):
        aa = math.radians(90 + (k_ - 2) * 48)
        leaf |= c.poly([(cx, cy - r * 0.2), (cx + math.cos(aa + 0.4) * r * 0.7, cy + math.sin(aa + 0.4) * r * 0.7), (cx + math.cos(aa) * r * 1.15, cy + math.sin(aa) * r * 1.15), (cx + math.cos(aa - 0.4) * r * 0.7, cy + math.sin(aa - 0.4) * r * 0.7)])
    leaf |= c.ellipse(cx, cy + r * 0.2, r * 0.45, r * 0.45)
    c.form(leaf, m, sigma=1.0, dl=0.05); return leaf


def maple_stag_creature(f, t):
    """Charging downhill toward us and to our left, the camera low and a little to its right: the head down, the red antlers lowered
    and thrust forward, the dark ruff, the chest nearest; a gallop: the near foreleg reaching forward, the far one under the chest,
    the hind legs gathered under the body behind."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    deer_leg(c, [(86, 56), (94, 66), (86, 78)], [8, 4.6, 3.8], bd, hf, dl=dl - 0.22)                          # far hind, gathered under
    deer_leg(c, [(68, 66), (73, 77), (77, 88)], [7, 4.4, 3.8], bd, hf, dl=dl - 0.2)                           # far fore, under the chest
    c.form(c.poly([(54, 44), (60, 34), (60, 46)]), bd, sigma=1, dl=dl - 0.15, amb=amb)                         # far ear
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    body = c.ellipse(64, 58, 14, 13) | c.rell(82, 51, 17, 11, -22) | c.ellipse(98, 44, 10, 9.5)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl); c.paint(body & c.rell(78, 62, 16, 4.5, -22), bl, L, dl + 0.06)
    c.paint(body & c.ellipse(105, 42, 4.5, 6), bl, L, dl + 0.16)                                               # the pale rump
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 2, None)
        for x0 in (78, 86, 94): c.paint(body & c.poly([(x0, 36 + (94 - x0) * 0.3), (x0 + 2.6, 36 + (94 - x0) * 0.3), (x0 - 1, 50 + (94 - x0) * 0.3), (x0 - 3.6, 50 + (94 - x0) * 0.3)]), sm, 0.45)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, y0, h0) in ((78, 41, 6), (86, 38, 6), (94, 35, 5)): c.form(c.poly([(x0 - 2.5, y0 + 1), (x0 + 1, y0 - h0), (x0 + 2.5, y0 + 1)]), sp, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    c.form(c.rell(96, 52, 8, 10, -15), bd, amb=amb, dl=dl)                                                    # the near haunch
    deer_leg(c, [(96, 56), (106, 66), (98, 80)], [8, 4.8, 4], bd, hf, dl=dl)                                 # near hind, hock back, gathered
    deer_leg(c, [(58, 66), (48, 74), (40, 82)], [8, 5, 4.2], bd, hf, dl=dl)                                  # near fore, reaching forward
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None); rf = c.mat(f.get('ruff', f['dark']), 3, None)
    ruff = c.limbm([(62, 50), (54, 50)], [15, 12])
    for k_ in range(5): ruff |= c.poly([(52 + k_ * 3.5, 54), (53.5 + k_ * 3.5, 62 - (k_ % 2) * 3), (55 + k_ * 3.5, 54)])
    c.form(ruff, rf, amb=amb, dl=dl)                                                                         # the dark shaggy ruff down the neck
    head = c.rell(46, 54, 7.5, 6.5, -30) | c.poly([(42, 52), (34, 62), (32, 66), (38, 67), (48, 60)])         # the long head, lowered, muzzle toward us
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl + 0.03); c.paint(head & c.poly([(32, 66), (38, 62), (46, 60), (40, 67)]), bl, L, dl + 0.1)
    ear = c.poly([(50, 50), (60, 44), (62, 46), (52, 53)]); c.form(ear, bd, sigma=1, amb=amb, dl=dl)
    c.paint(ear & c.poly([(52, 50), (59, 46), (60, 47), (53, 51.5)]), bl, 0.5)
    layers.append(layer(c))
    c = PC(key=key); an = c.mat(f['antler'], 3, f.get('antler_first', 1)); lv = c.mat(f['leaves'], 3, None)
    antler(c, (46, 47), [(38, 40), (28, 36), (14, 30)], [(0.3, (34, 30)), (0.6, (22, 26)), (0.88, (12, 38))], an, w0=3.4, w1=1.6, dl=0.05)   # thrust forward, lowered
    antler(c, (52, 46), [(56, 36), (64, 26), (76, 20)], [(0.3, (66, 32)), (0.6, (62, 16)), (0.88, (82, 26))], an, w0=3.2, w1=1.5, dl=0.0)
    for (x, y) in ((22, 26), (34, 30), (62, 16), (66, 32)): leaf5(c, x, y + 4.5, 3.6, lv)                    # a maple leaf on two tines each side
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.7, dy=-0.7, col='light_warm' if t['name'] == 'gold' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(43, 54), (44, 54), (43, 55), (44, 55), (45, 55)], ec); d.dot(43, 54, C('petal_white', 4))
    d.dots([(41, 53), (42, 52), (43, 52), (44, 52), (45, 53)], PAL.darker(C(f['body'], first), 1))
    d.dots([(32, 65), (33, 65), (32, 66), (33, 66)], C('ink', 1))
    return face_layer(img, d)


def maple_stag(fi, f, base='gold'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    if t['name'] == 'gold': t['key'] = (-0.3, -0.6, 0.75)                                                      # backlit by the low sun behind-left
    s = vale_scene(t, hz=60, maples=((8, 50, 40), (40, 44, 34), (96, 46, 36), (128, 52, 40)), canopy_y=6, seed=7)
    wall = PC(key=t['key'], seed=3); wm = wall.mat('stone_warm', 3, 1)
    for i in range(9): wall.form(wall.rell(78 + i * 7, 74 - i * 1.4, 4.5, 3, -10), wm, sigma=1)                 # an old stone wall down the slope
    s.over(single(wall, 2))
    dust(s, t, [(102, 84, 7), (112, 80, 5)], ramp='grass_autumn', step_=6)
    s.set(shadow_on(s.img(), 72, 89, 34, 3.5, k=1))
    s.over(maple_stag_creature(f, t))
    img = falling_leaves(s.img(), [(12, 30), (30, 60), (104, 36), (118, 64), (20, 84), (110, 88), (90, 26), (8, 60), (124, 44)], [C(*c_) for c_ in AUTUMN_LEAF])
    img = epic_air(img, kind, 33, 42, 56, 14, 12)
    return snap(img), (42, 56)


# =========================================================================== 68. Harvest Boar: rooting in a pumpkin patch at dawn
def turnip(c, x, y, r, bulb_m, top_m, ang=0):
    """A turnip flipped into the air: a white-and-violet bulb and a tuft of leaves."""
    a = math.radians(ang - 90); c.ball(c.ellipse(x, y, r, r * 1.1), bulb_m, x - r * 0.4, y - r * 0.4, r * 1.2, r * 1.2, amb=0.35)
    for da in (-25, 0, 25):
        rr = math.radians(ang - 90 + da); c.form(c.limbm([(x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(rr) * (r + 6), y + math.sin(rr) * (r + 6))], [2.2, 1.2]), top_m, sigma=0.6)


def harvest_boar_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    deer_leg(c, [(42, 66), (40, 76), (42, 84)], [7, 5, 4.4], bd, hf, dl=dl - 0.2)
    deer_leg(c, [(70, 70), (72, 79), (74, 85)], [7, 5, 4.4], bd, hf, dl=dl - 0.2)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    body = c.rell(56, 60, 24, 14, 8) | c.ellipse(72, 58, 14, 15)                                              # heavy in front, the back highest at the shoulders
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl); c.paint(body & c.rell(58, 71, 20, 4, 8), bl, L, dl + 0.06)
    if f.get('saddle'): c.paint(body & c.rell(60, 52, 14, 6, 8), c.mat(f['saddle'], 3, None), L, dl - 0.05)
    if f.get('spots'):
        sm = c.mat(f['spots'], 2, None)
        for (x0, y0) in ((48, 58), (56, 54), (62, 62), (44, 64)): c.paint(body & c.ellipse(x0, y0, 2.6, 2), sm, 0.45)
    rm = c.mat(f['ridge'], 3, f.get('ridge_first', 1))                                                        # the bristle ridge along the spine
    for k_ in range(9):
        x0 = 36 + k_ * 5.2; y0 = 49 - k_ * 0.8 + (2 if k_ > 6 else 0)
        c.form(c.poly([(x0 - 2.6, y0 + 2), (x0 + 1.4, y0 - 4.5 - (k_ % 2)), (x0 + 2.6, y0 + 2)]), rm, sigma=0.8)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    deer_leg(c, [(48, 68), (46, 78), (48, 86)], [8, 5.5, 4.8], bd, hf, dl=dl)
    deer_leg(c, [(78, 68), (80, 78), (82, 86)], [8, 5.5, 4.8], bd, hf, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None); dsc = c.mat(f['disc'], 3, None); tk = c.mat(f['tusk'], 3, len(PAL.ramp(f['tusk'])) - 3)
    head = c.poly([(78, 50), (90, 52), (100, 76), (96, 82), (84, 78), (76, 64)]) | c.ellipse(82, 58, 9, 9)      # the big low wedge of a head, snout down in the soil
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl); c.paint(head & c.rell(90, 74, 5, 8, -25), bl, L, dl + 0.1)
    c.form(c.poly([(80, 50), (82, 41), (86, 50)]), bd, sigma=0.8, amb=amb, dl=dl)                             # an upright pointed ear
    c.form(c.rell(98, 81, 4, 2.5, -25), dsc, sigma=0.8)
    c.form(c.limbm(c.curve([(92, 78), (96, 74), (95, 69)], 5), [2.8, 2.0, 1.0]), tk, sigma=0.6, dl=0.1)       # the lower tusk, curving up and back
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(84, 50), (86, 43), (88, 51)]), hn, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.9, dy=-0.4, col='light_warm' if t['name'] in ('dawn', 'gold') else None, up=2, width=1))
    d = PC(key=key)
    d.dots([(84, 56), (85, 57), (86, 57), (87, 56)], C('ink', 1))                                              # a contented, closed eye
    return face_layer(img, d)


def harvest_boar(fi, f, base='dawn'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = vale_scene(t, hz=60, maples=((120, 30, 26),), seed=8)
    hay_bale(s, 18, 66, 14, 11, t)
    sc = PC(key=t['key']); pm = sc.mat('wood_dark', 2, 1)                                                     # a scarecrow post, far
    sc.form(sc.rect(97, 44, 99, 64), pm, sigma=0.8); sc.form(sc.rect(92, 49, 105, 51), pm, sigma=0.8); s.over(single(sc, 1))
    fence(s, [(-4, 70, 12), (20, 70, 12), (44, 70, 12)], (4, 9), t, ramp='wood', first=1)
    mist(s, lambda x: 58 + 2 * math.sin(x * 0.06), 12, 1)
    pk = PC(key=t['key'], seed=3); pm = pk.mat('cloth_orange', 3, 1); sm = pk.mat('leaf_dark', 2, 2)
    for (x, y, r) in ((12, 92, 8), (114, 90, 9), (100, 72, 5), (30, 74, 5), (126, 76, 6)): pumpkin(pk, x, y, r * 1.2, r, pm, sm)
    s.over(single(pk, 3))
    soil = PC(key=t['key']); so = soil.mat('soil', 3, 3); soil.form(soil.ellipse(98, 86, 16, 4.5), so, sigma=1.5); s.over(single(soil, 2))
    s.set(shadow_on(s.img(), 64, 86, 30, 3.5, k=1))
    s.over(harvest_boar_creature(f, t))
    fly = PC(key=t['key']); bm = fly.mat('cloth_white', 3, 1); tm = fly.mat('leaf', 3, 2); pm2 = fly.mat('cloth_orange', 3, 1); sm2 = fly.mat('leaf_dark', 2, 2)
    turnip(fly, 108, 58, 3.4, bm, tm, 20); turnip(fly, 96, 48, 3.0, bm, tm, -30)
    pumpkin(fly, 116, 72, 4.5, 3.8, pm2, sm2)                                                                  # a small pumpkin flipped up, whole
    s.over(single(fly, 2))
    flying_bits(s, t, [(104, 66), (110, 78), (92, 60)], 'soil', 3, seed=8, size=1.5)
    img = epic_air(s.img(), kind, 34, 86, 60, 12, 12)
    return snap(img), (86, 60)


# =========================================================================== 69. Gourd Golem: guarding the field gate at night
def golem_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    vr, vf = f['vine'], f.get('vine_first', 1)
    c = PC(key=key); vn = c.mat(vr, 3, vf)
    for side in (-1, 1):                                                                                       # legs of twisted vine, root-spread feet
        x = 64 + side * 8
        c.form(c.limbm(c.curve([(x, 72), (x + side * 2, 82), (x + side * 1, 92)], 6), [7, 6, 5.5]), vn, sigma=1.6, amb=amb, dl=dl)
        for da in (-40, 0, 40):
            r = math.radians(90 + side * 20 + da); c.form(c.limbm([(x + side, 92), (x + side + math.cos(r) * 7, 92 + math.sin(r) * 3 + 2)], [3, 1.6]), vn, sigma=0.8, dl=dl)
    for side in (-1, 1):                                                                                       # arms of vine spread wide to block the way
        pts = c.curve([(64 + side * 12, 50), (64 + side * 26, 46), (64 + side * 40, 50), (64 + side * 50, 44)], 6)
        c.form(c.limbm(pts, [7, 6, 5, 4.5]), vn, sigma=1.6, amb=amb, dl=dl)
        hx, hy = 64 + side * 50, 44
        for da in (-50, -10, 30):                                                                              # three vine fingers
            r = math.radians((0 if side > 0 else 180) + side * da); c.form(c.limbm([(hx, hy), (hx + math.cos(r) * 7, hy + math.sin(r) * 7)], [3, 1.8]), vn, sigma=0.8, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); bdm = c.mat(f['body'], 3, f.get('body_first', 1))
    body = c.ellipse(64, 62, 12, 15); c.paint(body, bdm, c.shade(body, amb=amb, bounce=0.3), dl)                 # the smaller, taller gourd of a body
    for k_ in (-6, 0, 6): c.l[c.rell(64 + k_, 62, 1.0, 13, k_ * 1.5) & body] -= 0.2
    layers.append(layer(c))
    c = PC(key=key); lfm = c.mat(f['leaf'], 3, f.get('leaf_first', 1))
    for side in (-1, 1): leaf_shape(c, 64 + side * 12, 48, 16, 6, 90 - side * 70 - 20, lfm, lit=0.5 + 0.1 * side)    # a broad leaf at each shoulder
    layers.append(layer(c))
    c = PC(key=key); hd = c.mat(f['head'], 3, f.get('head_first', 1)); st = c.mat(f['vine'], 3, vf); gl = c.mat(f['glow'], 2, f.get('glow_first', 3))
    head = pumpkin(c, 64, 46, 20, 13.5, hd, st, lobes=6)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, h0) in ((54, 5), (74, 5)): c.form(c.poly([(x0 - 2.5, 21 + abs(x0 - 64) * 0.1), (x0, 21 - h0), (x0 + 2.5, 21 + abs(x0 - 64) * 0.1)]), sp, sigma=0.8, dl=0.1)
    face = c.poly([(50, 28), (59, 31), (57, 36), (51, 34)]) | c.poly([(78, 28), (69, 31), (71, 36), (77, 34)])   # two slanted triangle eyes
    grin = c.poly([(48, 38), (52, 40), (55, 38), (58, 41), (61, 38), (64, 41), (67, 38), (70, 41), (73, 38), (76, 40), (80, 38), (76, 44), (64, 46), (52, 44)])
    c.paint((face | grin) & head, gl, 0.6); c.paint((face | grin) & head & c.rect(0, 30, 134, 43), gl, 0.95)    # candlelight blazing through
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col='light_cool' if t['name'] == 'night' else None, up=2, width=1))
    return img


def gourd_golem(fi, f, base='night'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = vale_scene(t, hz=66, maples=(), chapel=(96, 22, 28), seed=9)
    if t['name'] in ('night', 'dusk'): sun_disc(s, 30, 16, 7, C('light_cool', 2), C('light_cool', 1))
    stubble(s, 70, 104, t, 'grass_autumn', 2 if t['name'] in ('night', 'dusk') else 4)
    pk = PC(key=t['key'], seed=3); pm = pk.mat('cloth_orange', 3, 1); sm = pk.mat('leaf_dark', 2, 2)
    for (x, y, r) in ((8, 96, 7), (122, 98, 8), (30, 78, 4), (102, 76, 4.5)): pumpkin(pk, x, y, r * 1.2, r, pm, sm)
    s.over(single(pk, 3))
    gate = PC(key=t['key']); gm = gate.mat('wood_dark', 3, 1)
    for x in (12, 116): gate.form(gate.rect(x - 3, 32, x + 3, 96), gm, sigma=1.5)                                # the gate posts, either side
    for y in (56, 72): gate.form(gate.seg((-4, y + 2), (9, y), 3), gm, sigma=1); gate.form(gate.seg((119, y), (138, y + 2), 3), gm, sigma=1)
    s.over(single(gate, 3))
    for (x, y) in ((12, 28), (116, 28)):                                                                         # lanterns on the posts
        s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, 12, 10), 1))
        lp = PC(key=t['key']); fm = lp.mat('fire', 3, 2); im = lp.mat('iron', 2, 1)
        lp.form(lp.rect(x - 3, y - 4, x + 3, y + 3), im, sigma=1); lp.paint(lp.rect(x - 2, y - 3, x + 2, y + 2), fm, 0.9); s.over(single(lp, 1))
    s.set(steps(s.img(), ellipse_mask(W, H, 64, 46 + OY, 44, 34), 1))                                           # its own face light on the field
    s.set(shadow_on(s.img(), 64, 95, 26, 3, k=1))
    s.over(golem_creature(f, t))
    if t['name'] in ('night', 'dusk'):
        s.set(motes(s.img(), [(24, 60), (44, 84), (96, 62), (110, 86), (36, 40)], [C('magic_gold', 4), C('magic_green', 4)], 'big'))
    img = epic_air(s.img(), kind, 35, 64, 36, 18, 12)
    return snap(img), (64, 36)


# =========================================================================== 70. Russet Owl: on the chapel's bell beam as a storm rolls in
def ember_owl(fi, f, base='storm'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = Scene(t); sky(s, 80)
    cl = PC(key=t['key'], seed=8); r_, f_ = lift(t, t['cloud']); cm = cl.mat(r_, 3, max(1, min(len(PAL.ramp(r_)) - 3, f_ - 1)))
    for i, (x, y, w, h) in enumerate(((24, 10, 44, 12), (90, 4, 50, 13), (60, 24, 40, 9))): blob_cloud(cl, x, y, w, h, cm, i + 3)
    s.over(render(cl, 4))
    if t['name'] == 'storm':                                                                                     # lightning in the distance
        bolt = [(112, 20), (108, 34), (114, 38), (106, 56), (110, 60), (104, 74)]
        for i in range(len(bolt) - 1):
            for px, py in line_pts(bolt[i][0], bolt[i][1] + OY, bolt[i + 1][0], bolt[i + 1][1] + OY): s.a[py, px, :3] = C('light_cool', 2); s.a[py, px + 1, :3] = C('petal_white', 3)
    s.band(80, 210, C(*lift(t, ('grass_autumn', 2 if t['name'] not in ('night', 'dusk') else 0))))
    ch = PC(key=t['key'], seed=3); sm = ch.mat('stone_warm', 3, 1)                                              # the ruined chapel's stones, framing
    ch.plane(ch.poly([(-4, -30), (22, -30), (24, 40), (18, 110), (-4, 110)]), sm, (0.3, -0.2, 0.9))
    ch.plane(ch.poly([(112, -30), (140, -30), (140, 110), (116, 110), (110, 44)]), sm, (-0.5, -0.2, 0.8))
    for (x, y) in ((4, 20), (12, 44), (6, 70), (120, 10), (126, 40), (118, 76)): ch.l[ch.rect(x, y, x + 9, y + 1) & (ch.m >= 0)] -= 0.25
    s.over(single(ch, 3))
    bm = PC(key=t['key']); wd = bm.mat('wood_dark', 3, 1); br = bm.mat('brass', 3, 1)
    bm.form(bm.rect(14, 52, 120, 58), wd, sigma=1.5)                                                            # the bell beam
    bm.form(bm.rect(62, 58, 66, 62), wd, sigma=0.8)
    bell = bm.poly([(56, 80), (58, 66), (64, 61), (70, 66), (72, 80)]) | bm.ellipse(64, 80, 9, 2.6)
    bm.form(bell, br, sigma=2)
    s.over(single(bm, 2))
    t2 = dict(t); t2['rim'] = (0.6, -0.8, 'light_cool')
    owl = owl_perched(f, t2)
    s.over(owl)
    img = epic_air(s.img(), kind, 36, 64, 30, 14, 12)
    return snap(img), (64, 30)


def owl_perched(f, t):
    """The owl perched on the beam, body facing right, head swivelled to stare at us; feathers ruffled by the wind."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    c = PC(key=key); wg = c.mat(f['wing'], 3, f.get('wing_first', 1)); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 1)); ft = c.mat(f['feet'], 2, None)
    body = c.ellipse(64, 40, 13, 14); L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.ellipse(68, 43, 8, 10), bl, L, dl + 0.06)
    if f.get('bars'):
        bm = c.mat(f['bars'], 2, None)
        for yy in (38, 43, 48): c.paint(body & c.rell(68, yy, 6, 0.8, 0) & c.ellipse(68, 43, 8, 10), bm, 0.45)
    wing = c.poly([(56, 30), (52, 40), (50, 52), (56, 54), (70, 46), (66, 34)])
    for k_ in range(3): wing |= c.rell(50 + k_ * 2, 50 + k_ * 1.5, 2.2, 5, 20)                                    # ruffled wing tips
    c.form(wing, wg, sigma=2.5, amb=amb, dl=dl)
    for x in (60, 68):                                                                                         # two feet gripping the beam
        for dx in (-2, 0, 2): c.form(c.limbm([(x, 50), (x + dx, 54)], [2, 1.6]), ft, sigma=0.6)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, y0) in ((54, 30), (52, 36)): c.form(c.poly([(x0, y0 - 2), (x0 - 6, y0), (x0, y0 + 2)]), sp, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 1)); dk = c.mat(f['dark'], 2, None)
    c.form(c.poly([(52, 18), (44, 2), (57, 13)]) | c.poly([(76, 18), (84, 2), (71, 13)]), bd, sigma=1.0, dl=dl)  # two long tufts, set wide, leaning out
    head = c.ellipse(64, 22, 13, 11); c.paint(head, bd, c.shade(head, amb=amb), dl)
    disc = c.ellipse(58.5, 23, 6.5, 7) | c.ellipse(69.5, 23, 6.5, 7); c.paint(disc, bl, c.shade(disc, amb=amb), dl - 0.02)
    c.paint(c.ellipse(58.5, 23, 6.5, 7) & ~c.ellipse(58.5, 23, 5.5, 6) | c.ellipse(69.5, 23, 6.5, 7) & ~c.ellipse(69.5, 23, 5.5, 6), dk, 0.3)
    layers.append(layer(c))
    img = creature(layers, rim=rim_of(t))
    d = PC(key=key); ec = C(*f['eye'])
    for ex in (56, 67):
        for dx in range(4):
            for dy in range(4):
                if (dx in (0, 3)) and (dy in (0, 3)): continue
                d.dot(ex + dx, 21 + dy, ec)
        d.dots([(ex + 1, 22), (ex + 2, 22), (ex + 1, 23), (ex + 2, 23)], C('ink', 0)); d.dot(ex + 1, 22, C('petal_white', 4))
    d.dots([(63, 26), (64, 26), (63, 27), (64, 27), (64, 28)], C(f['beak'], 2))
    return face_layer(img, d)


# =========================================================================== 71. Bramble Fox: mid-pounce into a pile of leaves
def bramble_fox_creature(f, t):
    """Mid-pounce, arched high: the hips up at the left with the hind legs pushed out behind, the back curving over and down to a
    nose-first dive at the lower right, both forelegs together reaching down to the pile, the brush raised stiff behind."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    socks = f.get('socks', f['dark'])
    c = PC(key=key); bd = c.mat(f['body'], 3, first); sk = c.mat(socks, 2, None)
    c.form(c.limbm([(44, 42), (34, 50), (26, 52)], [7, 5, 4]), bd, amb=amb, dl=dl - 0.2)                     # far hind, pushed out behind
    c.form(c.limbm([(26, 52), (19, 50)], [4, 3.4]), sk, sigma=1, dl=-0.15)
    c.form(c.limbm([(80, 62), (88, 72), (92, 80)], [6.5, 5, 4.2]), sk, sigma=1, dl=-0.15)                     # far fore, reaching down
    layers.append(layer(c))
    c = PC(key=key); tl = c.mat(f['body'], 3, first); tp = c.mat(f['tip'], 2, None)
    tail = c.limbm(c.curve([(44, 32), (38, 22), (30, 12), (22, 6)], 6), [9, 13, 13, 8])                       # the brush, raised stiff
    L = c.shade(tail, amb=amb); c.paint(tail, tl, L, dl); c.paint(tail & c.rell(23, 7, 7, 6, -40), tp, L, dl + 0.05)   # the white tip
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    body = c.ellipse(48, 38, 11, 10) | c.limbm(c.curve([(50, 36), (62, 32), (74, 42), (80, 54)], 6), [15, 15, 15, 13]) | c.ellipse(78, 52, 11, 11)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & (c.limbm(c.curve([(54, 44), (64, 41), (72, 48), (74, 58)], 6), [6, 7, 7, 6]) | c.ellipse(80, 60, 7, 6)), bl, L, dl + 0.08)
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 2, None)
        for (x0, y0) in ((52, 28), (60, 25), (68, 28)): c.paint(body & c.rell(x0, y0, 1.6, 6, 20), sm, 0.45)
    if f.get('crystals'):
        cm = c.mat(f['crystals'], 3, None)
        for (x0, y0) in ((54, 26), (62, 24), (70, 28)): c.form(c.poly([(x0 - 2.5, y0 + 2), (x0, y0 - 6), (x0 + 2.5, y0 + 2)]), cm, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); sk = c.mat(socks, 2, None)
    c.form(c.ellipse(46, 42, 9, 9), bd, amb=amb, dl=dl)                                                        # near haunch
    c.form(c.limbm([(44, 46), (36, 54), (28, 57)], [7, 5.5, 4.4]), bd, amb=amb, dl=dl)                        # near hind, pushed out behind
    c.form(c.limbm([(28, 57), (20, 56)], [4.4, 3.6]), sk, sigma=1, dl=dl)
    c.form(c.limbm([(76, 60), (82, 72)], [7, 5.4]), bd, amb=amb, dl=dl)                                       # near fore, with the other, reaching down
    c.form(c.limbm([(82, 72), (85, 83)], [5.4, 4.6]), sk, sigma=1, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None); dk = c.mat(f['dark'], 2, None)
    for pts in ([(84, 52), (82, 38), (92, 48)], [(94, 52), (98, 39), (101, 52)]):
        ear = c.poly(pts); c.form(ear, bd, sigma=1.2, amb=amb, dl=dl)
    head = c.ellipse(92, 61, 11, 10) | c.poly([(96, 63), (108, 77), (104, 80), (88, 69)])                     # nose-first, down and to the right
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl); c.paint(head & c.poly([(86, 67), (94, 71), (105, 79), (102, 81), (90, 73)]), bl, L, dl + 0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(88, 52), (89, 44), (92, 52)]), hn, sigma=0.8)
    if f.get('burrs'):                                                                                            # small green burrs on the back and tail
        bu = c.mat(f['burrs'], 3, None)
        for (x0, y0) in ((52, 26), (60, 23), (68, 27), (38, 20), (32, 12)): c.ball(c.ellipse(x0, y0, 2, 2), bu, x0 - 0.5, y0 - 0.5, 2.4, 2.4, amb=0.4)
    layers.append(layer(c))
    img = creature(layers, rim=rim_of(t))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(94, 60), (95, 60), (95, 61), (96, 61), (94, 61)], ec); d.dot(94, 60, C('petal_white', 4))
    d.dots([(106, 79), (107, 79), (107, 80)], C('ink', 1))
    return face_layer(img, d)


def thorn_fox(fi, f, base='day'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = vale_scene(t, hz=60, maples=((14, 30, 26), (124, 36, 30)), seed=11)
    gr = PC(key=t['key'], seed=4); gm = gr.mat('wheat', 3, 1)                                                     # tall dry grass along the field edge
    for i in range(46):
        x = i * 3 + (i % 3); h = 12 + (i * 7) % 9; tuft(gr, x, 74, h, gm, lean=0.1 * math.sin(i), n=2, spread=1.0)
    s.over(render(gr, 1))
    leaf_pile(s, t, 76, 134, 82, 104, seed=6, n=60)
    s.set(shadow_on(s.img(), 70, 98, 22, 3, k=1))
    s.over(bramble_fox_creature(f, t))
    img = falling_leaves(s.img(), [(108, 76), (118, 70), (96, 72), (124, 80)], [C(*c_) for c_ in AUTUMN_LEAF])
    img = epic_air(img, kind, 37, 95, 64, 12, 10)
    return snap(img), (95, 63)


# =========================================================================== 72. Field Warden: crows bursting from its coat under the harvest moon
def crow(c, x, y, s_, m, beak_m, up=True, flip=1):
    """A crow in flight, seen from the side: a body, a round head with ONE beak toward its flight, two long fingered wings (both up or
    both down), a fanned tail. flip: 1 flies right, -1 left."""
    f = flip; k = s_
    body = c.rell(x, y, 4.2 * k, 2.0 * k, -15 * f) | c.ellipse(x + f * 4.2 * k, y - 1.2 * k, 2.0 * k, 1.9 * k)
    body |= c.poly([(x - f * 3.5 * k, y), (x - f * 7.5 * k, y - 1.5 * k), (x - f * 7.5 * k, y + 2.2 * k), (x - f * 3.5 * k, y + 1.2 * k)])   # the fanned tail
    for near, dy_ in ((False, -0.6), (True, 0.0)):                                                   # far wing, then near wing
        tip = (x - f * 2.0 * k, y + (-8.5 if up else 6.5) * k + dy_ * k); tip2 = (x + f * 1.5 * k, y + (-7.5 if up else 6.0) * k)
        w = c.poly([(x - f * 2.0 * k, y), tip, (tip[0] + f * 1.4 * k, tip[1] + (1.2 if up else -1.2) * k), tip2, (x + f * 2.2 * k, y)])
        body |= w
    c.form(body, m, sigma=0.9)
    c.form(c.poly([(x + f * 5.8 * k, y - 1.8 * k), (x + f * 8.6 * k, y - 1.0 * k), (x + f * 5.8 * k, y - 0.4 * k)]), beak_m, sigma=0.5)


def warden_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    c = PC(key=key); lg = c.mat(f['legs'], 3, f.get('legs_first', 0)); st = c.mat(f['straw'], 3, 1)
    for side in (-1, 1):                                                                                       # two legs in ragged trousers, straw at the ankles
        x = 64 + side * 8; c.form(c.poly([(x - 5, 72), (x + 5, 72), (x + 5 + side, 96), (x - 4 + side, 96)]), lg, sigma=2, amb=amb, dl=dl)
        for d_ in (-3, 0, 3): c.form(c.limbm([(x + d_, 95), (x + d_ * 1.6 + side, 101)], [2, 1.2]), st, sigma=0.5)
    layers.append(layer(c))
    c = PC(key=key); po = c.mat(f['pole'], 3, 1); cl = c.mat(f['cloth'], 3, f.get('cloth_first', 1)); pa = c.mat(f['patch'], 3, None); st = c.mat(f['straw'], 3, 1)
    c.form(c.rect(8, 42, 120, 47), po, sigma=1.2)                                                             # the crossbar through the sleeves
    for side in (-1, 1):                                                                                       # two arms straight out, straw at the cuffs
        c.form(c.poly([(64 + side * 10, 40), (64 + side * 44, 40), (64 + side * 46, 50), (64 + side * 12, 54)]), cl, sigma=2.5, amb=amb, dl=dl)
        for d_ in (-3, 0, 3): c.form(c.limbm([(64 + side * 46, 45 + d_), (64 + side * 53, 45 + d_ * 1.8)], [2, 1.2]), st, sigma=0.5)
    coat = c.poly([(50, 38), (78, 38), (82, 74), (74, 78), (64, 74), (54, 78), (46, 74)])
    c.paint(coat, cl, c.shade(coat, amb=amb), dl)
    c.paint(coat & c.rect(54, 56, 62, 63), pa, 0.45); c.paint(c.rect(24, 42, 30, 48) & (c.m == cl), pa, 0.45)  # patches
    layers.append(layer(c))
    c = PC(key=key); sk = c.mat(f['sack'], 3, f.get('sack_first', 0)); ht = c.mat(f['hat'], 3, f.get('hat_first', 1)); rp = c.mat(f['straw'], 3, 1)
    head = c.ellipse(64, 29, 9.5, 9); c.paint(head, sk, c.shade(head, amb=amb), dl)
    c.form(c.rect(57, 36, 71, 39), rp, sigma=0.8)                                                             # tied at the neck
    brim = c.ellipse(64, 20, 21, 4.5); c.form(brim, ht, sigma=1.5, amb=amb, dl=dl)
    crown = c.poly([(54, 20), (60, 6), (66, 0), (72, -2), (70, 4), (74, 20)]); c.form(crown, ht, sigma=2, amb=amb, dl=dl)   # pointed, bent at the tip
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.6, dy=-0.8, col='cloth_orange' if t['name'] == 'night' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye']); ec2 = C(f['eye'][0], max(0, f['eye'][1] - 1))
    for ex in (59, 67):                                                                                        # two round glowing eyes
        d.dots([(ex, 27), (ex + 1, 27), (ex, 28), (ex + 1, 28), (ex - 1, 28), (ex + 2, 28), (ex, 29), (ex + 1, 29)], ec2); d.dots([(ex, 28), (ex + 1, 28)], ec)
    sc = PAL.darker(C(f['sack'], 2), 2)
    for x in range(59, 70): d.dot(x, 33, sc)
    for x in range(60, 69, 2): d.dot(x, 32, sc); d.dot(x, 34, sc)                                                # the stitched mouth
    return face_layer(img, d)


def scarecrow(fi, f, base='night'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = Scene(t); sky(s, 78)
    if t['name'] in ('night', 'dusk', 'gold'): sun_disc(s, 104, 18, 18, C('cloth_orange', 3) if t['name'] != 'gold' else C('petal_yellow', 4), C('cloth_orange', 2) if t['name'] != 'gold' else C('light_warm', 2))   # the huge harvest moon
    hills(s, roll(78, 3, 0.06, 1.0), C(*lift(t, ('grass_autumn', 1 if t['name'] in ('night', 'dusk') else 4))))
    s.band(80, 210, C(*lift(t, ('grass_autumn', 2 if t['name'] in ('night', 'dusk') else 5))))
    stubble(s, 80, 104, t, 'grass_autumn', 3 if t['name'] in ('night', 'dusk') else 5)
    mist(s, lambda x: 90 + 2 * math.sin(x * 0.07), 10, 1)
    s.over(warden_creature(f, t))
    cw = PC(key=t['key'], seed=3); cm = cw.mat(f.get('crow', 'cloth_black'), 3, 1); bm = cw.mat('brass', 2, 2)
    for i, (x, y, s_, up) in enumerate(((78, 56, 1.4, True), (92, 44, 1.2, False), (36, 50, 1.2, True), (100, 30, 1.0, True), (84, 24, 1.0, False), (112, 40, 0.9, True), (118, 14, 0.8, False))):
        crow(cw, x, y, s_, cm, bm, up=up, flip=1 if x > 60 else -1)
    s.over(single(cw, 1, rim=dict(dx=0.7, dy=-0.7, col='cloth_orange' if t['name'] == 'night' else None, up=2, width=1)))
    img = epic_air(s.img(), kind, 38, 64, 28, 14, 12)
    return snap(img), (64, 28)


import art92_cr1_folk as _F
PICS = {'leaf_hare': (leaf_hare, HARE.LEAFH_FORMS), 'acorn_squirrel': (acorn_squirrel, ODD.SQUIRREL_FORMS), 'maple_stag': (maple_stag, DEER.MAPLE_FORMS),
        'harvest_boar': (harvest_boar, BOAR.HARVEST_FORMS), 'gourd_golem': (gourd_golem, PL.GOLEM_FORMS), 'ember_owl': (ember_owl, BIRDS.EOWL_FORMS),
        'thorn_fox': (thorn_fox, CAN.BFOX_FORMS), 'scarecrow': (scarecrow, _F.WARDEN_FORMS)}


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or PICS):
        fn, forms = PICS[sid]; tall = [fn(i, f)[0] for i, f in enumerate(forms)]
        sh = crop_rows(tall); sh.save(os.path.join(PREV, '%s_rows.png' % sid)); print(sid, 'ok')
