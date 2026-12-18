# 0.92.0 (cards1): Thornwood's card pictures (CARD_ART_BRIEFS.md section F, 9-16): the old forest, its canopy, shafts of light, ferns,
# mossy roots and blue nights. Each species: pic(form_index, f) -> the tall picture (134 x 224) of that form and its focus point.
import math
import numpy as np
from art92_cards1_kit import *            # noqa: F401,F403
from art92_cards1_scene import *          # noqa: F401,F403
from art92_cards1_meadow import eye, face_layer, epic_air, deer_leg, bramble, flying_bits
import art92_cr1_canine as CAN, art92_cr1_plants as PL, art92_cr1_birds as BIRDS, art92_cr1_bugs as BUGS, art92_cr1_odd as ODD, art92_cr1_heavy as HEAVY


def forest_scene(t, hz=70, trunks=((14, 9), (46, 6), (104, 11), (126, 7)), shafts=((30, 10, 58, 22),), floor=None, canopy_y=16, far_trunks=True, seed=3):
    """The old forest: a misty far wall of trunks, nearer dark trunks, the canopy along the top, a mossy floor, shafts of light."""
    s = Scene(t); fr, ff = t['forest']; lr, lf = t['leaf']
    night = t['name'] in ('night', 'dusk')
    far = C(*lift(t, (fr, min(7, ff + 3)))); far2 = C(*lift(t, (fr, min(7, ff + 2))))
    s.band(-30, 210, far)
    if far_trunks:
        rng = np.random.RandomState(seed)
        for i in range(9):                                                                     # the far trunks: flat, pale with mist
            x = 6 + i * 15 + rng.rand() * 6; w = 3 + rng.rand() * 3
            s.fill(rect_mask(W, H, int(x), 0, int(x + w), int(hz + OY + 2)), far2)
    canopy(s, lambda x: canopy_y + 5 * math.sin(x * 0.09 + seed) + 3 * math.sin(x * 0.23), t, lr, max(1, lf - 1), seed=seed + 7, lobe=8)
    gr = PC(); ground_m = ridge_mask(gr, lambda x: hz + 1.5 * math.sin(x * 0.07 + seed))
    s.fill(ground_m, C(*lift(t, (fr, ff + 1))))
    s.fill(ground_m & ~ridge_mask(gr, lambda x: hz + 5 + 2 * math.sin(x * 0.05 + seed + 1)), C(*lift(t, (fr, ff + 2))))
    for (x, w) in trunks: trunk(s, x, hz + 3, w, -30, t, ramp='bark_dark', first=1 if not night else 0, seed=int(x))
    for (xt, wt, xb, wb) in shafts:
        if not night: shaft(s, xt, wt, xb, wb, -22, hz + 14, 1)
    calm_bottom(s, 112, 2)
    return s


def fern_bank(s, t, specs, ramp=None, first=None, seed=1, out=True):
    """A bank of ferns: specs [(x, y, length, angle, flip)], outlined, lit from the key."""
    c = PC(key=t['key'], seed=seed); r = ramp or ('leaf' if t['name'] not in ('night', 'dusk') else 'leaf_dark'); n = len(PAL.ramp(r))
    m = c.mat(r, 3, first if first is not None else (2 if t['name'] not in ('night', 'dusk') else 1))
    for (x, y, L, a, fl) in specs: fern(c, x, y, L, a, m, curl=0.5, flip=fl)
    img = single(c, 3) if out else render(c, 3); s.over(img); return img


# =========================================================================== 9. Moss Wolf: stalking low out of the ferns
def wolf_creature(f, t):
    """Stalking low, 3/4 front, facing right: the head level with the shoulders, a deep chest under a thick ruff, the near forepaw
    raised mid-step (bent at the wrist), the far forepaw planted; the body runs back into the ferns (its hind legs among them)."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    socks = f.get('socks', f['body'])
    c = PC(key=key); bd = c.mat(f['body'], 3, first); sk = c.mat(socks, 3, first)
    c.form(c.limbm([(76, 66), (75, 78), (76, 86)], [7, 5, 4.4]), sk, dl=dl - 0.2, amb=amb)               # far foreleg, planted
    c.form(c.ellipse(78, 87.5, 4.5, 2.4), sk, sigma=0.8, dl=dl - 0.2)
    c.form(c.limbm([(48, 66), (46, 78), (48, 86)], [8, 5, 4.4]), bd, dl=dl - 0.22, amb=amb)              # a hind leg among the ferns
    c.form(c.poly([(96, 42), (99, 28), (105, 41)]), bd, sigma=1.4, dl=dl - 0.15, amb=amb)              # far ear
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    body = c.rell(60, 56, 19, 11.5, 4) | c.ellipse(78, 58, 12.5, 12.5) | c.ellipse(46, 58, 9, 10)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl); c.paint(body & c.rell(64, 67, 18, 4, 4), bl, L, dl + 0.08)
    if f.get('saddle'): c.paint(body & c.rell(58, 48, 16, 4.5, 4), c.mat(f['saddle'], 3, None), L, dl - 0.05)
    if f.get('moss'):
        mm = c.mat(f['moss'], 3, None)
        for (x0, y0, r0) in ((76, 46, 4.5), (68, 45, 4.2), (60, 45, 4), (52, 46, 3.8), (44, 48, 3.4)): c.form(c.ellipse(x0, y0, r0 * 1.2, r0 * 0.8), mm, sigma=1.2, dl=0.05)
    if f.get('fins'):
        fm = c.mat(f['fins'], 3, None)
        for (x0, h0) in ((52, 6), (60, 7), (68, 7)): c.form(c.poly([(x0 - 3, 46), (x0 + 1, 46 - h0), (x0 + 3, 46)]), fm, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)                  # the thick neck ruff
    ruff = c.ellipse(88, 56, 10, 11.5)
    for k_ in range(5): ruff |= c.poly([(81 + k_ * 3, 64), (82.5 + k_ * 3, 69 - (k_ % 2) * 2), (84 + k_ * 3, 64)])
    L = c.shade(ruff, amb=amb); c.paint(ruff, bd, L, dl); c.paint(ruff & c.ellipse(92, 62, 7, 8), bl, L, dl + 0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); sk = c.mat(socks, 3, first)                    # the near foreleg, raised mid-step
    up = c.limbm([(86, 64), (90, 73)], [8, 5.5]); dn = c.limbm([(90, 73), (96, 76)], [5.5, 4.6])
    c.form(up, bd, amb=amb, dl=dl); c.form(dn, sk, amb=amb, dl=dl); c.form(c.ellipse(97.5, 77, 3.6, 2.5), sk, sigma=0.8, dl=dl)
    layers.append(layer(c))
    # -- the head, level with the shoulders: rounded ears, pale cheeks, the muzzle toward the right and a little to us
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    ear = c.poly([(91, 46), (92, 31), (100, 44)]); c.form(ear, bd, sigma=1.4, amb=amb, dl=dl); c.paint(ear & c.poly([(93, 44), (93.5, 35), (97.5, 44)]), bl, 0.4)
    head = c.ellipse(100, 52, 11, 9.5) | c.poly([(104, 48), (118, 52), (119, 56), (106, 60)])
    L = c.shade(head, amb=amb, bounce=0.12); c.paint(head, bd, L, dl)
    c.paint(head & (c.ellipse(104, 59, 9, 4) | c.poly([(106, 56), (119, 55), (116, 59), (106, 60)])), bl, L, dl + 0.12)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(96, 44), (95, 36), (99.5, 43)]), hn, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.6, dy=-1.0, col='magic_green' if t['name'] == 'day' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(106, 49), (107, 49), (108, 49), (106, 50), (107, 50), (108, 50)], ec); d.dot(108, 49, C('ink', 0)); d.dot(106, 49, C('petal_white', 4))
    d.dots([(104, 48), (105, 47), (106, 47), (107, 47), (108, 47), (109, 48)], PAL.darker(C(f['body'], first), 2))   # a hard stare
    d.dots([(98, 49), (99, 49)], ec)                                                                    # the far eye past the brow
    d.dots([(118, 52), (119, 52), (119, 53), (120, 53)], C('ink', 1))
    d.line([(108, 58), (117, 57)], PAL.darker(C(f['belly'], 1), 1))
    return face_layer(img, d)


def moss_wolf(fi, f, base='day'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = forest_scene(t, hz=72, trunks=((10, 10), (40, 7), (118, 12)), shafts=((20, 12, 52, 26),), seed=4)
    lc = PC(key=t['key']); lm = lc.mat('bark_dark', 3, 1); mm = lc.mat('leaf', 3, 2)                  # a fallen log behind, mossed
    log = lc.rell(70, 76, 50, 5, -3); lc.form(log, lm, sigma=2); lc.form(log & lc.rell(70, 72, 46, 2.5, -3), mm, sigma=1)
    s.over(single(lc, 3))
    fern_bank(s, t, [(30, 86, 22, -150, -1), (36, 86, 24, -110, 1), (44, 88, 20, -60, 1), (22, 88, 18, -100, -1)], seed=2)
    s.set(shadow_on(s.img(), 88, 88, 16, 2.5, k=1))
    s.over(wolf_creature(f, t))
    fern_bank(s, t, [(2, 106, 30, -60, 1), (14, 106, 28, -80, 1), (26, 106, 30, -40, 1), (50, 108, 26, -100, -1), (64, 108, 22, -70, 1), (122, 108, 22, -120, -1), (132, 108, 26, -100, -1),
                     (40, 94, 22, -70, 1), (52, 96, 20, -105, -1), (30, 96, 22, -55, 1), (60, 98, 16, -85, 1)], seed=3)       # the body runs back into the ferns (0.92.1: lower, so its legs and stride show)
    img = epic_air(s.img(), kind, 21, 106, 51, 14, 10)
    return snap(img), (106, 51)


# =========================================================================== 10. Capling: dancing in a fairy ring under the moon
def capling_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    c = PC(key=key); st = c.mat(f['stalk'], 3, f.get('stalk_first', 1))
    for (pts) in ([(55, 62), (46, 52), (42, 44)], [(73, 62), (82, 52), (86, 44)]):                    # two stubby arms, raised
        c.form(c.limbm(pts, [5.5, 4.6, 4.2]), st, sigma=1.3, amb=amb, dl=dl)
    for (x, y) in ((57, 79), (71, 79)): c.form(c.ellipse(x, y, 5, 3), st, sigma=1.0, amb=amb, dl=dl - 0.05)   # two short feet
    stalk = c.poly([(53, 76), (54, 56), (74, 56), (75, 76)]) | c.ellipse(64, 76, 11.5, 4)
    c.paint(stalk, st, c.shade(stalk, amb=amb), dl)
    layers.append(layer(c))
    c = PC(key=key); cp = c.mat(f['cap'], 3, f.get('cap_first', 1)); gl = c.mat(f['gill'], 2, f.get('gill_first', 1)); wt = c.mat(f['wart'], 2, None)
    gills = c.ellipse(64, 50, 23, 6.5); c.paint(gills, gl, 0.55 + dl)                               # the pale gills under the rim, lit by the spores
    for k_ in range(-10, 11, 3): c.l[c.rell(64 + k_ * 1.9, 51, 0.5, 4.5, k_ * 3) & gills] -= 0.25
    cap = c.ellipse(64, 40, 25, 14) & ~c.rect(0, 49, 134, 300) | c.ellipse(64, 47, 25, 3.5)
    L = c.shade(cap, amb=amb); c.paint(cap, cp, L, dl)
    for (x, y, r) in ((54, 33, 2.6), (64, 30, 3), (75, 34, 2.4), (47, 41, 2), (82, 41, 2.2), (60, 40, 1.8), (70, 39, 2)):
        c.ball(c.ellipse(x, y, r, r * 0.8), wt, x - 0.6, y - 0.6, r + 0.6, r, amb=0.45)
    if f.get('spots2'):
        for (x, y) in ((58, 36), (70, 34)): c.paint(cap & c.ellipse(x, y, 2.2, 1.6), c.mat(f['spots2'], 2, None), 0.4)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, h0) in ((52, 5), (64, 7), (76, 5)): c.form(c.poly([(x0 - 2.5, 30 + abs(x0 - 64) * 0.25), (x0, 30 - h0 + abs(x0 - 64) * 0.25), (x0 + 2.5, 30 + abs(x0 - 64) * 0.25)]), sp, sigma=0.8, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(53, 30), (50, 22), (57, 28)]) | c.poly([(71, 28), (78, 22), (75, 30)]), hn, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.7, dy=-0.7, col='light_cool' if t['name'] == 'night' else None, up=2, width=1))
    d = PC(key=key); ink = C('ink', 1)
    for ex in (59, 68):
        d.dots([(ex, 60), (ex + 1, 60), (ex, 61), (ex + 1, 61), (ex, 62), (ex + 1, 62)], ink); d.dot(ex, 60, C('petal_white', 4))
    d.dots([(62, 66), (63, 67), (64, 67), (65, 67), (66, 66)], C('ink', 2))                          # a happy mouth
    d.dots([(56, 64), (57, 64), (71, 64), (72, 64)], C('cloth_pink', 3))
    return face_layer(img, d)


def tiny_mushroom(c, x, y, r, cap_m, stem_m):
    c.form(c.rect(x - 0.6, y - r * 1.4, x + 1.0, y + 0.4), stem_m, sigma=0.6)
    c.form(c.ellipse(x + 0.2, y - r * 1.4, r, r * 0.6) & ~c.rect(0, y - r * 1.2, 134, 300), cap_m, sigma=0.8)


def capling(fi, f, base='night'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = Scene(t); fr, ff = t['forest']
    s.band(-30, 210, C(*lift(t, (fr, ff + 2))))
    c = PC(key=t['key'], seed=4); moss = c.mat(t['leaf'][0], 3, max(1, t['leaf'][1])); lit = c.mat('leaf_autumn' if t['name'] != 'night' else 'bark', 3, 1)
    rng = np.random.RandomState(7)
    for i in range(46):                                                                              # leaf litter and moss on the floor
        x, y = rng.rand() * 140 - 3, rng.rand() * 220 - 24
        if (x - 64) ** 2 / 34 ** 2 + (y - 64) ** 2 / 22 ** 2 < 1: continue
        if i % 3 == 0: c.form(c.ellipse(x, y, 5 + rng.rand() * 4, 3 + rng.rand() * 2), moss, sigma=1.4, dl=-0.1)
        else: leaf_shape(c, x, y, 6 + rng.rand() * 3, 2.4, rng.rand() * 360, lit, lit=0.45)
    s.over(render(c, 3))
    lg = PC(key=t['key']); lm = lg.mat('bark_dark', 3, 1); mm = lg.mat(t['leaf'][0], 3, max(1, t['leaf'][1]))
    log = lg.rell(66, -4, 74, 11, 4); lg.form(log, lm, sigma=3); lg.form(log & lg.rell(64, -11, 70, 4, 4), mm, sigma=1.4)
    s.over(single(lg, 3))
    ring = PC(key=t['key']); rc = ring.mat('fur_cream', 3, 1); rs = ring.mat('cloth_white', 2, 1)
    for i in range(14):
        a = i / 14.0 * math.tau + 0.2; x, y = 64 + math.cos(a) * 50, 68 + math.sin(a) * 24
        tiny_mushroom(ring, x, y, 3.2 + 0.8 * math.sin(i * 2.3), rc, rs)
    s.over(single(ring, 1))
    sp = PC(key=t['key']); spm = sp.mat('magic_green', 2, 3)                                         # the spore cloud, puffing from under the cap
    for (x, y, r) in ((36, 50, 6), (30, 40, 4.5), (92, 48, 6), (100, 38, 4.5), (44, 30, 4), (86, 28, 4)):
        sp.form(sp.ellipse(x, y, r, r * 0.85), spm, sigma=r * 0.5, dl=0.15)
    s.over(render(sp, 3))
    s.set(steps(s.img(), ellipse_mask(W, H, 64, 74 + OY, 34, 12), 1))                                # the spores' glow round its feet
    s.set(shadow_on(s.img(), 64, 82, 16, 3, k=1))
    s.over(capling_creature(f, t))
    s.set(motes(s.img(), scatter_pts(20, 10, 114, 80, 16, 9, 5, avoid=lambda p: abs(p[0] - 64) < 26 and abs(p[1] - 52) < 28), [C('magic_green', 4), C('magic_green', 3)], 'dot'))
    img = epic_air(s.img(), kind, 22, 64, 56, 22, 26)
    return snap(img), (64, 58)


# =========================================================================== 11. Bark Stumpkin: a stomp that cracks the earth
def stumpkin_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    bk_r, bf = f['bark'], f.get('bark_first', 1)
    c = PC(key=key); bk = c.mat(bk_r, 3, bf)
    for pts in ([(78, 84), (90, 92), (98, 95)], [(70, 86), (74, 96)]):                                 # the planted roots, splayed
        c.form(c.limbm(pts, [8, 5.5, 3]), bk, sigma=1.6, amb=amb, dl=dl - 0.12)
    layers.append(layer(c))
    c = PC(key=key); bk = c.mat(bk_r, 3, bf); dk = c.mat(f['dark'], 2, f.get('dark_first', 0) + 1); wd = c.mat(f['wood'], 3, f.get('wood_first', 1))
    body = c.poly([(42, 26), (86, 26), (90, 86), (38, 86)]) | c.ellipse(64, 86, 26, 6)
    L = c.shade(body, amb=amb, sigma=8); c.paint(body, bk, L, dl)
    for k_ in range(7):                                                                              # deep bark furrows down the trunk
        x0 = 44 + k_ * 6.5 + (k_ % 2) * 1.5
        if 52 < x0 < 76: continue
        for yy in range(28, 88):
            xx = x0 + 0.08 * (yy - 28) * (1 if x0 > 64 else -1) + 0.7 * math.sin(yy * 0.3 + k_)
            if body[int(yy + OY), int(xx)]: c.l[int(yy + OY), int(xx)] -= 0.35
    c.paint(c.ellipse(64, 26, 22, 3.6), wd, 0.7)                                                     # the pale sawn rim, seen from below
    layers.append(layer(c))
    c = PC(key=key); mm = c.mat(f['moss'], 3, f.get('moss_first', 2))
    moss = c.ellipse(64, 23, 24, 5)
    for k_ in range(9): moss |= c.ellipse(44 + k_ * 5, 26.5 + (k_ % 2), 2.6, 3.2)                      # moss hanging over the rim
    c.form(moss, mm, sigma=1.6, dl=0.05)
    if f.get('fins'):
        fm = c.mat(f['fins'], 3, None)
        for (x0, h0) in ((54, 6), (64, 8), (74, 6)): c.form(c.poly([(x0 - 3, 20), (x0, 20 - h0), (x0 + 3, 20)]), fm, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bk = c.mat(bk_r, 3, bf)                                                          # the arms: branch stubs, raised
    c.form(c.limbm([(40, 46), (28, 36), (24, 24)], [8, 6, 5]), bk, sigma=1.6, amb=amb, dl=dl)
    c.form(c.limbm([(88, 46), (100, 36), (104, 24)], [8, 6, 5]), bk, sigma=1.6, amb=amb, dl=dl)
    for (x, y, a) in ((24, 24, -110), (104, 24, -70)):
        for da in (-25, 25):
            r = math.radians(a + da); c.form(c.limbm([(x, y), (x + math.cos(r) * 5, y + math.sin(r) * 5)], [3, 2]), bk, sigma=0.8, dl=dl)
    c.form(c.limbm([(46, 84), (34, 92), (24, 96)], [9, 6, 4]), bk, sigma=1.6, amb=amb, dl=dl)          # the stomping root, slammed down
    layers.append(layer(c))
    img = creature(layers, rim=rim_of(t))
    d = PC(key=key); hole = C(f['dark'], 0); hole2 = C(f['dark'], 1)
    for (ex, ey) in ((54, 46), (73, 46)):                                                              # knot-hole eyes, fierce
        for (dx, dy) in ((0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (-1, 2), (3, 2), (0, 3), (1, 3), (2, 3)): d.dot(ex + dx, ey + dy, hole)
        d.dot(ex + 1, ey + 1, C('petal_yellow', 3) if t['name'] in ('night', 'dusk') else C('wood_light', 3))
    d.dots([(51, 43), (52, 43), (53, 44), (54, 44), (55, 45)], hole2); d.dots([(77, 43), (76, 43), (75, 44), (74, 44), (73, 45)], hole2)
    for x in range(56, 73): d.dot(x, 58 + (0 if 58 < x < 70 else 1), hole)                          # the split mouth, roaring
    for x in range(58, 71): d.dot(x, 59, hole); d.dot(x, 60, hole2 if 60 < x < 68 else hole)
    for (x, a, L) in ((59, -125, 9), (68, -60, 9)):                                                    # two bare forked twigs from the rim
        r = math.radians(a); ex, ey = x + math.cos(r) * L, 21 + math.sin(r) * L
        d.line([(x, 21), (ex, ey)], C(f['twig'], 1), w=2)
        for da in (-30, 30):
            r2 = math.radians(a + da); d.line([(ex, ey), (ex + math.cos(r2) * 4, ey + math.sin(r2) * 4)], C(f['twig'], 2))
    return face_layer(img, d)


def bark_stumpkin(fi, f, base='overcast'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = forest_scene(t, hz=86, trunks=((8, 9), (30, 6), (100, 7), (124, 10)), shafts=(), canopy_y=8, seed=6)
    for (x, y) in ((22, 90), (108, 90)):                                                              # other stumps, far
        c = PC(key=t['key']); m = c.mat('bark', 2, 2); c.form(c.rect(x - 4, y - 7, x + 4, y), m, sigma=1.5); c.paint(c.ellipse(x, y - 7, 4, 1.4), c.mat('wood_light', 2, 2), 0.6)
        s.over(single(c, 2))
    if t['name'] in ('overcast', 'day'): s.set(steps(s.img(), ellipse_mask(W, H, 64, 22 + OY, 26, 8), 1))    # the patch of sun on the moss top
    cr = PC(); cracks = cr.blank()
    for pts in ([(26, 97), (16, 99), (6, 103), (-2, 104)], [(24, 96), (14, 92), (4, 93)], [(30, 98), (26, 104), (22, 110)], [(22, 98), (12, 108)]):   # cracks from the stomp
        for i in range(len(pts) - 1): cracks |= cr.seg(pts[i], pts[i + 1], 1.4)
    s.fill(cracks, C(*lift(t, ('soil', 1))))
    for r in (10, 16):                                                                                 # the earth rippling out
        ring = ellipse_mask(W, H, 26, 97 + OY, r * 1.6, r * 0.45) & ~ellipse_mask(W, H, 26, 97 + OY, r * 1.6 - 1.5, r * 0.45 - 0.8)
        s.set(steps(s.img(), ring, 1))
    s.set(shadow_on(s.img(), 64, 92, 32, 4, k=1))
    s.over(stumpkin_creature(f, t))
    s.set(falling_leaves(s.img(), [(14, 76), (34, 70), (8, 62), (42, 80), (20, 52)], [C('leaf_autumn', 3), C('leaf', 3), C('leaf_gold', 2)]))
    flying_bits(s, t, [(18, 84), (38, 78), (12, 74)], 'soil', 3, seed=3, size=1.6)
    img = epic_air(s.img(), kind, 23, 64, 50, 16, 14)
    return snap(img), (64, 50)


# =========================================================================== 12. Hollow Owl: swooping straight out of the glowing hollow tree
def owl_creature(f, t, warm=True):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    wf = f.get('wing_first', 1)
    c = PC(key=key); wg = c.mat(f['wing'], 3, wf); bl = c.mat(f['belly'], 2, f.get('belly_first', 1))
    for side in (-1, 1):                                                                                # wings fully spread, braking: fingered tips
        sx = 64 + side * 10; pts = [(sx, 40), (64 + side * 30, 24), (64 + side * 52, 18), (64 + side * 70, 28), (64 + side * 64, 44), (64 + side * 40, 56), (sx, 58)]
        wing = c.poly(pts)
        for k_ in range(6):                                                                             # primaries: separate feather tips
            wing |= c.rell(64 + side * (50 + k_ * 3.5), 28 + k_ * 3.4, 2.6, 7, side * (30 + k_ * 9))
        for k_ in range(5): wing |= c.ellipse(64 + side * (22 + k_ * 8), 56 - k_ * 2.5, 4.5, 4)          # the scalloped trailing edge
        L = c.shade(wing, amb=amb, sigma=5, bounce=0.35 if warm else 0.0); c.paint(wing, wg, L, dl)
        c.paint(wing & c.poly([(sx, 46), (64 + side * 30, 36), (64 + side * 46, 40), (64 + side * 30, 54), (sx, 56)]), bl, L, dl - 0.02)   # the pale underwing
        for k_ in range(4): c.l[c.rell(64 + side * (30 + k_ * 8), 38 + k_ * 1.5, 0.8, 9, side * 20) & wing] -= 0.2
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 1)); ft = c.mat(f['feet'], 2, None)
    body = c.ellipse(64, 54, 12, 15); L = c.shade(body, amb=amb, bounce=0.3 if warm else 0)
    c.paint(body, bd, L, dl); c.paint(body & c.ellipse(64, 58, 9, 12), bl, L, dl + 0.05)
    if f.get('bars'):
        bm = c.mat(f['bars'], 2, None)
        for yy in (52, 57, 62): c.paint(body & c.rell(64, yy, 7, 0.8, 0) & c.ellipse(64, 58, 9, 12), bm, 0.45)
    for x in (58, 70):                                                                                  # feathered legs thrown forward, talons spread
        c.form(c.ellipse(x, 68, 4, 4.5), bl, sigma=1.2, dl=dl)
        for k_, da in enumerate((-50, -15, 15, 50)):
            r = math.radians(90 + da); ex, ey = x + math.cos(r) * 6, 71 + math.sin(r) * 6
            c.form(c.limbm([(x, 71), (ex, ey), (ex + math.cos(r) * 1.5 - 1 * (1 if da < 0 else -1), ey + 2)], [2.2, 1.6, 1.0]), ft, sigma=0.6)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 1)); dk = c.mat(f['dark'], 2, None)
    tufts = c.poly([(50, 26), (44, 12), (56, 22)]) | c.poly([(78, 26), (84, 12), (72, 22)])
    c.form(tufts, bd, sigma=1.2, dl=dl)
    head = c.ellipse(64, 33, 15, 12.5); c.paint(head, bd, c.shade(head, amb=amb, bounce=0.2 if warm else 0), dl - 0.05)
    disc = c.ellipse(58, 34, 7, 7.5) | c.ellipse(70, 34, 7, 7.5)
    c.paint(disc, bl, c.shade(disc, amb=amb), dl - 0.02)
    c.paint(c.ellipse(58, 34, 7, 7.5) & ~c.ellipse(58, 34, 6, 6.5) | c.ellipse(70, 34, 7, 7.5) & ~c.ellipse(70, 34, 6, 6.5), dk, 0.3)   # the disc's rim
    if f.get('moss'):
        mm = c.mat(f['moss'], 3, None); c.form(c.ellipse(64, 22.5, 8, 2.6), mm, sigma=1.0)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col='light_cool' if t['name'] == 'night' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for ex in (55, 67):                                                                                  # two big round eyes, forward
        for dx in range(5):
            for dy in range(5):
                if (dx in (0, 4)) and (dy in (0, 4)): continue
                d.dot(ex + dx, 31 + dy, ec)
        d.dots([(ex + 1, 32), (ex + 2, 32), (ex + 1, 33), (ex + 2, 33), (ex + 3, 33), (ex + 2, 34)], C('ink', 0)); d.dot(ex + 1, 32, C('petal_white', 4))
    d.dots([(63, 37), (64, 37), (63, 38), (64, 38), (64, 39)], C(f['beak'], 2))                          # the hooked beak, down
    return face_layer(img, d)


def hollow_owl(fi, f, base='night'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = forest_scene(t, hz=84, trunks=((6, 8), (126, 9)), shafts=(), canopy_y=-4, seed=8)
    if t['name'] in ('night', 'dusk'): sun_disc(s, 64, 30, 24, C('light_cool', 2) if t['name'] == 'night' else C('cloth_pink', 3), C('light_cool', 1) if t['name'] == 'night' else C('crystal_violet', 3))
    elif t['name'] == 'gold': sun_disc(s, 64, 30, 22, C('petal_yellow', 4), C('light_warm', 2))
    trunk(s, 64, 120, 30, 60, t, ramp='bark_dark', first=1, seed=9)                                       # the Hollow King's trunk, its hollow lit inside
    hollow = ellipse_mask(W, H, 64, 92 + OY, 9, 12)
    s.fill(hollow, C('fire', 3)); s.fill(ellipse_mask(W, H, 64, 95 + OY, 6, 8), C('fire', 4))
    s.set(steps(s.img(), ellipse_mask(W, H, 64, 90 + OY, 22, 16) & ~hollow, 1))
    s.over(owl_creature(f, t))
    img = epic_air(s.img(), kind, 24, 64, 34, 18, 12)
    return snap(img), (64, 34)


# =========================================================================== 13. Thorn Spider: in its web among the thorns, shooting silk
def line4(x0, y0, x1, y1):
    """A 1 px line whose steps are 4-connected (a corner pixel at each diagonal step): a thread laid this way never forms a 2 x 2
    checker with the ground behind it (a 45-degree 1 px line does at every step)."""
    pts = line_pts(x0, y0, x1, y1); out = [pts[0]]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa != xb and ya != yb: out.append((xb, ya))
        out.append((xb, yb))
    return out


def web(s, hub, spokes, rings, col, bead):
    """An orb web: spokes from the hub to anchor points, a spiral of threads between them, dew beads on the lines."""
    hx, hy = hub
    for (ax, ay) in spokes:
        for px, py in line4(hx, hy + OY, ax, ay + OY):
            if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = col
    angs = sorted([math.atan2(ay - hy, ax - hx) for ax, ay in spokes]); n = len(angs)
    for r in rings:
        for i in range(n):
            a0, a1 = angs[i], angs[(i + 1) % n] + (math.tau if i == n - 1 else 0)
            p0 = (hx + math.cos(a0) * r, hy + math.sin(a0) * r * 0.9); p1 = (hx + math.cos(a1) * r, hy + math.sin(a1) * r * 0.9)
            for j, (px, py) in enumerate(line4(p0[0], p0[1] + OY, p1[0], p1[1] + OY)):
                if 0 <= px < W and 0 <= py < H:
                    s.a[py, px, :3] = col
                    if j == 3 and bead is not None: s.a[py, px, :3] = bead


def spider_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    lgc = f['leg']
    legs_far = [[(88, 40), (98, 26), (110, 30), (116, 40)], [(90, 42), (104, 34), (116, 42), (122, 52)], [(88, 44), (100, 46), (108, 58), (112, 70)], [(86, 46), (92, 54), (96, 66), (96, 78)]]
    legs_near = [[(80, 40), (72, 26), (62, 22), (54, 26)], [(80, 42), (68, 36), (58, 40), (50, 48)], [(80, 46), (70, 50), (62, 60), (60, 72)], [(82, 47), (78, 58), (74, 70), (76, 82)]]
    c = PC(key=key); lg = c.mat(lgc, 3, first)
    for pts in legs_far: c.form(c.limbm(pts, [3.2, 2.6, 2.0, 1.4]), lg, sigma=0.8, dl=dl - 0.18)
    layers.append(layer(c))
    c = PC(key=key); ab = c.mat(f['abdomen'], 3, f.get('ab_first', 1)); pt = c.mat(f['pat'], 2, f.get('pat_first', 1))
    abd = c.ellipse(97, 30, 15, 13); L = c.shade(abd, amb=amb); c.paint(abd, ab, L, dl)
    for (x, y, r) in ((92, 28, 2.8), (100, 34, 2.4), (104, 26, 2.2)): c.paint(abd & c.ellipse(x, y, r, r * 0.8), pt, 0.6)
    if f.get('thorns'):
        th = c.mat(f['thorns'], 3, None)
        for (x0, y0, a) in ((88, 19, -120), (95, 17, -95), (102, 17, -75), (109, 21, -50)):
            r = math.radians(a); c.form(c.poly([(x0 - 2, y0 + 1), (x0 + math.cos(r) * 7, y0 + math.sin(r) * 7), (x0 + 2, y0 + 1)]), th, sigma=0.8, dl=0.05)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, y0, a) in ((90, 19, -110), (98, 17, -90), (106, 19, -65)):
            r = math.radians(a); c.form(c.poly([(x0 - 2.5, y0 + 1), (x0 + math.cos(r) * 8, y0 + math.sin(r) * 8), (x0 + 2.5, y0 + 1)]), sp, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); fg = c.mat(f['fang'], 2, None)
    ceph = c.ellipse(82, 44, 8, 7); c.paint(ceph, bd, c.shade(ceph, amb=amb), dl)
    for (x, a) in ((78, 110), (84, 70)):                                                               # two pale fangs, curved in
        r = math.radians(a); c.form(c.limbm([(x, 49), (x + math.cos(r) * 4, 49 + math.sin(r) * 4)], [2.2, 1.2]), fg, sigma=0.6)
    for (x0, a) in ((77, 140), (87, 40)):                                                              # two short feelers beside the fangs
        r = math.radians(a); c.form(c.limbm([(x0, 47), (x0 + math.cos(r) * 5, 47 + math.sin(r) * 5)], [2.0, 1.6]), bd, sigma=0.6, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); lg = c.mat(lgc, 3, first)
    for pts in legs_near: c.form(c.limbm(pts, [3.6, 3.0, 2.2, 1.6]), lg, sigma=0.8, dl=dl)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.6, dy=-0.8, col='cloth_pink' if t['name'] != 'night' else 'light_cool', up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(79, 41), (80, 41), (79, 42), (80, 42), (84, 41), (85, 41), (84, 42), (85, 42)], ec)        # two big eyes, two small above
    d.dots([(80, 39), (84, 39)], ec); d.dots([(79, 41), (84, 41)], C('petal_white', 4))
    return face_layer(img, d)


def thorn_spider(fi, f, base='fog'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = Scene(t); bg = lift(t, (t['far'][0], t['far'][1])); s.band(-30, 210, C(*bg))
    c = PC(key=t['key'], seed=3); m = c.mat('leaf_dark', 3, 3)
    rng = np.random.RandomState(5); lobes = [(rng.rand() * 140 - 3, rng.rand() * 220 - 24 + OY, 9 + rng.rand() * 6, 7 + rng.rand() * 5) for i in range(26)]
    foliage(c, lobes, m, (67, 60 + OY), (90, 90), rim=0.2, big_k=0.3)
    s.over(steps(render(c, 4), np.ones((H, W), bool), 2 if t['name'] == 'fog' else 1))              # the far thicket, soft in the mist
    mist(s, lambda x: 40 + 6 * math.sin(x * 0.05), 30, 1)
    br = PC(key=t['key']); st = br.mat('berry', 3, 0); lm = br.mat('leaf_dark', 3, 2)
    bramble(br, [(-4, 4), (30, 2), (60, 10), (96, 2), (138, 6)], st, leaf_m=lm, leaves=((20, 4, 80), (76, 6, 100), (118, 4, 60)))
    bramble(br, [(-4, 96), (20, 90), (40, 98), (70, 94)], st, leaf_m=lm, leaves=((30, 94, 120),))
    bramble(br, [(130, 104), (124, 70), (132, 40)], st, leaf_m=lm, leaves=((126, 80, 160),))
    s.over(single(br, 2))
    web(s, (86, 42), [(20, 6), (52, 4), (96, 6), (126, 10), (130, 46), (128, 78), (100, 92), (60, 94), (24, 92), (6, 50)], (8, 14, 20, 27, 34, 42),
        C('petal_white', 2), C('mithril', 5))
    sk = C('petal_white', 3)                                                                           # the thick strand of silk shot toward us
    for px, py in curve_pts([(74, 52 + OY), (52, 70 + OY), (26, 86 + OY), (8, 98 + OY)]):
        for d in (0, 1):
            if 0 <= px + d < W and 0 <= py < H: s.a[py, px + d, :3] = sk
    s.over(spider_creature(f, t))
    img = epic_air(s.img(), kind, 25, 82, 42, 12, 10)
    return snap(img), (82, 42)


# =========================================================================== 14. Fern Raptor: bursting out of a wall of ferns mid-sprint
def raptor_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    cl = f['claw']
    c = PC(key=key); bd = c.mat(f['body'], 3, first); cm = c.mat(cl, 2, None)
    c.form(c.limbm([(58, 58), (52, 66), (57, 73), (52, 77)], [8, 5, 3.2, 3]), bd, amb=amb, dl=dl - 0.2)  # far leg raised: thigh fwd, shin back, foot fwd
    for da in (-20, 10, 40): r = math.radians(180 + da); c.form(c.limbm([(52, 77), (52 + math.cos(r) * 4, 77 + math.sin(r) * 4)], [1.8, 1.2]), cm, sigma=0.6, dl=-0.15)
    c.form(c.limbm([(46, 56), (42, 60), (38, 59)], [3, 2.4, 2]), bd, amb=amb, dl=dl - 0.2)              # far arm
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 2)); sr = c.mat(f['stripe'], 2, f.get('stripe_first', 1))
    body = c.rell(64, 52, 18, 10, -6) | c.limbm([(78, 48), (100, 44), (122, 40), (140, 38)], [14, 9, 5, 2])
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl); c.paint(body & c.rell(64, 60, 15, 4, -6), bl, L, dl + 0.08)
    for x0 in (58, 66, 74, 86, 98, 110): c.paint(body & c.poly([(x0, 38), (x0 + 3, 38), (x0 + 1, 50 - (x0 - 58) * 0.08), (x0 - 2, 50 - (x0 - 58) * 0.08)]) & ~c.rell(64, 60, 15, 4, -6), sr, 0.45)
    if f.get('crystals'):
        cm2 = c.mat(f['crystals'], 3, None)
        for (x0, y0) in ((70, 42), (80, 40), (92, 38)): c.form(c.poly([(x0 - 2.5, y0 + 1), (x0, y0 - 7), (x0 + 2.5, y0 + 1)]), cm2, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); fr = c.mat(f['frond'], 3, f.get('frond_first', 2))                                 # the fern crest from crown down the back
    for k_, (x0, y0) in enumerate(((36, 30), (42, 34), (48, 38), (56, 41), (64, 41), (72, 40), (80, 40))):
        fern(c, x0, y0, 9 - k_ * 0.5, -120 + k_ * 6, fr, lit=0.55, curl=-0.5, n=4, leaflet=2.2)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first', 2)); cm = c.mat(cl, 2, None)
    c.form(c.ellipse(66, 59, 8, 9), bd, amb=amb, dl=dl)                                                  # near thigh
    c.form(c.limbm([(68, 64), (74, 74), (66, 84), (60, 90)], [7, 4.6, 3.4, 3.2]), bd, amb=amb, dl=dl)  # near leg planted: shin back, foot forward
    for da in (-12, 8, 26): r = math.radians(180 + da); c.form(c.limbm([(60, 90), (60 + math.cos(r) * 5, 90 + math.sin(r) * 2)], [2.0, 1.4]), cm, sigma=0.6)
    c.form(c.limbm([(48, 56), (44, 62), (39, 62)], [3.6, 2.8, 2.2]), bd, amb=amb, dl=dl)                 # near arm, three claws
    neck = c.limbm([(54, 48), (44, 40), (38, 40)], [10, 8, 8])
    head = c.ellipse(36, 41, 7, 6.5) | c.poly([(34, 36), (16, 42), (14, 46), (22, 49), (36, 47)])
    hm = neck | head; L = c.shade(hm, amb=amb); c.paint(hm, bd, L, dl + 0.05)
    c.paint(hm & c.poly([(14, 46), (36, 46), (40, 44), (50, 52), (36, 49), (22, 50)]), bl, L, dl + 0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(32, 36), (33, 28), (37, 35)]), hn, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=rim_of(t))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(31, 39), (32, 39), (31, 40), (32, 40)], ec); d.dot(31, 39, C('petal_white', 4)); d.dots([(30, 38), (31, 38), (32, 38), (33, 38)], PAL.darker(C(f['body'], first), 1))
    d.dots([(16, 43), (17, 43)], C('ink', 1))
    jaw = PAL.darker(C(f['body'], first), 2)
    for x in range(17, 34): d.dot(x, 46 - (x - 17) * 0.06, jaw)                                          # the jaw line, open a crack
    for x in range(19, 32, 3): d.dot(x, 47, C('salt', 3))                                                # teeth
    return face_layer(img, d)


def fern_raptor(fi, f, base='day'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = forest_scene(t, hz=82, trunks=((22, 9), (60, 6), (96, 8)), shafts=((14, 14, 34, 26),), seed=9)
    fern_bank(s, t, [(90, 92, 26, -140, -1), (104, 92, 30, -100, 1), (118, 92, 28, -70, 1), (130, 92, 24, -110, -1), (96, 94, 20, -60, 1), (112, 94, 22, -130, -1)], seed=4)
    s.set(shadow_on(s.img(), 62, 91, 20, 2.5, k=1))
    s.over(raptor_creature(f, t))
    fly = PC(key=t['key']); fm = fly.mat('leaf', 3, 2)                                                    # torn fronds flying
    for (x, y, a) in ((86, 30, 30), (98, 60, -40), (76, 20, 160), (106, 34, 80)): fern(fly, x, y, 8, a, fm, curl=0.3, n=3, leaflet=2)
    s.over(single(fly, 2))
    fern_bank(s, t, [(0, 108, 22, -60, 1), (10, 108, 18, -90, 1), (124, 108, 24, -110, -1), (134, 108, 20, -130, -1)], seed=5)
    img = epic_air(s.img(), kind, 26, 30, 41, 14, 10)
    return snap(img), (30, 41)


# =========================================================================== 15. Elder Bear: rearing and roaring before its den
def bear_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    for x in (48, 80):                                                                                   # hind legs planted, flat feet (heel and all)
        c.form(c.limbm([(x, 80), (x + (2 if x > 64 else -2), 94)], [16, 13]), bd, amb=amb, dl=dl - 0.06)
        c.form(c.ellipse(x + (2 if x > 64 else -2), 97, 9, 4), bd, sigma=1.4, amb=amb, dl=dl - 0.1)
    body = c.ellipse(64, 66, 27, 30) | c.ellipse(64, 44, 25, 16)
    L = c.shade(body, amb=amb, sigma=8); c.paint(body, bd, L, dl); c.paint(body & c.ellipse(64, 70, 15, 20), bl, L, dl + 0.04)
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 2, None)
        for x0 in (44, 52, 76, 84): c.paint(body & c.rell(x0, 58, 1.8, 10, (x0 - 64) * 0.5) & ~c.ellipse(64, 70, 15, 20), sm, 0.45)
    if f.get('fins'):
        fm = c.mat(f['fins'], 3, None)
        for (x0, h0) in ((48, 7), (80, 7)): c.form(c.poly([(x0 - 3, 33), (x0, 33 - h0), (x0 + 3, 33)]), fm, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); cw = c.mat(f['claw'], 3, None)
    for side in (-1, 1):                                                                                  # forepaws raised, claws spread
        sx = 64 + side * 22; px, py = 64 + side * 48, 14
        c.form(c.limbm([(sx, 42), (64 + side * 36, 28), (px, py + 4)], [15, 12, 10]), bd, amb=amb, dl=dl)
        c.form(c.ellipse(px, py, 8, 7), bd, amb=amb, dl=dl)
        for k_ in range(5):                                                                               # five long claws on every paw
            a = math.radians(-90 + side * (-50 + k_ * 22)); bx, by = px + math.cos(a) * 6, py + math.sin(a) * 6
            c.form(c.limbm([(bx, by), (bx + math.cos(a) * 6, by + math.sin(a) * 6)], [2.6, 1.2]), cw, sigma=0.6, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); mz = c.mat(f['muzzle'], 3, None); mm = c.mat(f.get('moss', 'leaf'), 3, None)
    if f.get('moss'):
        c.form(c.ellipse(64, 33, 26, 6) | c.ellipse(46, 34, 9, 5) | c.ellipse(82, 34, 9, 5), mm, sigma=2, dl=0.05)   # moss on the hump behind the head
    for x in (49, 79): c.form(c.ellipse(x, 14, 5, 5), bd, sigma=1.4, amb=amb, dl=dl)                   # small round ears, set wide
    head = c.ellipse(64, 24, 15, 13); c.paint(head, bd, c.shade(head, amb=amb), dl)
    muz = c.ellipse(64, 31, 9, 8); c.paint(muz, mz, c.shade(muz, amb=amb), dl + 0.05)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.8, dy=-0.6, col='cloth_orange' if t['name'] in ('dusk', 'gold') else None, up=2, width=2))
    d = PC(key=key); ec = C(*f['eye'])
    for ex in (57, 69): d.dots([(ex, 20), (ex + 1, 20), (ex, 21), (ex + 1, 21)], ec); d.dot(ex, 20, C('petal_white', 4))
    d.dots([(55, 18), (56, 18), (57, 19), (72, 18), (71, 18), (70, 19)], PAL.darker(C(f['body'], first), 2))
    d.dots([(62, 26), (63, 26), (64, 26), (65, 26), (66, 26), (63, 27), (64, 27), (65, 27)], C('ink', 1))   # the black nose
    mouth = [(x, y) for x in range(59, 70) for y in range(30, 37) if ((x - 64) / 5.5) ** 2 + ((y - 33.5) / 3.6) ** 2 <= 1]
    d.dots(mouth, C('berry', 0)); d.dots([(61, 31), (67, 31), (61, 36), (67, 36)], C('salt', 3))           # open, roaring: four fangs
    d.dots([(62, 35), (63, 35), (64, 35), (65, 35), (66, 35)], C('berry', 2))
    return face_layer(img, d)


def elder_bear(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = forest_scene(t, hz=92, trunks=((4, 10), (130, 10)), shafts=(), canopy_y=-10, seed=10)
    den = PC(key=t['key']); rm = den.mat('bark_dark', 3, 1)                                              # the den: a dark mouth under huge roots
    s.fill(ellipse_mask(W, H, 64, 92 + OY, 52, 46) & rect_mask(W, H, 0, 0, W, 92 + OY), C('ink', 1))
    for (pts, w) in (([(-6, 30), (20, 40), (30, 70), (26, 96)], 9), ([(140, 26), (110, 40), (100, 70), (106, 96)], 9), ([(10, 20), (50, 34), (80, 30), (124, 16)], 8), ([(40, 96), (34, 60), (20, 46)], 5)):
        den.form(den.limbm(den.curve(pts, 8), [w, w * 0.8, w * 0.6]), rm, sigma=2)
    s.over(single(den, 3))
    s.set(shadow_on(s.img(), 64, 99, 30, 3.5, k=1))
    s.over(bear_creature(f, t))
    img = epic_air(s.img(), kind, 27, 64, 24, 16, 12)
    return snap(img), (64, 24)


# =========================================================================== 16. Gloom Bat: hanging from a branch under a crescent moon
def bat_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    wf = f.get('wing_first', 1)
    c = PC(key=key); wg = c.mat(f['wing'], 3, wf); bd = c.mat(f['body'], 3, first)
    # the wing unfolding to the right as it lets go: arm, long finger bones, a scalloped membrane between them
    sh = (70, 26); el = (84, 34); wr = (96, 30)
    tips = [(122, 18), (124, 40), (112, 58), (90, 60)]
    mem = c.poly([sh, wr, tips[0], (116, 30), tips[1], (114, 50), tips[2], (100, 56), tips[3], (76, 44)])
    for (a, b) in ((tips[0], tips[1]), (tips[1], tips[2]), (tips[2], tips[3])):
        mem &= ~c.ellipse((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2 + 2, 5, 4)
    c.form(mem, wg, sigma=4, amb=amb, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first)
    for ft in ((60, 12), (66, 12)): c.form(c.limbm([(ft[0], 20), ft], [3, 2.2]), bd, sigma=0.6, dl=dl)     # two small feet gripping the branch
    body = c.ellipse(63, 32, 9.5, 13); c.paint(body, bd, c.shade(body, amb=amb), dl)
    layers.append(layer(c))
    c = PC(key=key); wg = c.mat(f['wing'], 3, wf)                                                            # the other wing wrapped round it like a cloak
    cloak = c.poly([(58, 18), (48, 26), (44, 44), (50, 56), (62, 58), (60, 40)])
    c.form(cloak, wg, sigma=3, amb=amb, dl=dl)
    for k_ in range(3): c.l[c.limbm([(56 - k_ * 3, 22 + k_ * 2), (50 - k_ * 2, 50 + k_ * 2)], [1, 1]) & cloak] -= 0.25
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); wg = c.mat(f['wing'], 3, wf)
    head = c.ellipse(64, 50, 9, 8) | c.ellipse(64, 43, 5, 4)                                                 # the head hanging down, snout up toward the body
    c.paint(head, bd, c.shade(head, amb=amb), dl)
    ears = c.poly([(56, 54), (54, 68), (61, 56)]) | c.poly([(67, 56), (74, 68), (72, 54)])                   # two big pointed ears, pointing down
    c.form(ears, bd, sigma=1.4, amb=amb, dl=dl); c.paint(ears & (c.poly([(57, 56), (56, 64), (59.5, 57)]) | c.poly([(68.5, 57), (72, 64), (71, 56)])), wg, 0.45)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(59, 56), (60, 62), (62, 56)]) | c.poly([(66, 56), (68, 62), (69, 56)]), hn, sigma=0.6)
    if f.get('moss'):
        mm = c.mat(f['moss'], 3, None); c.form(c.ellipse(63, 22, 6, 2.6), mm, sigma=0.8)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.6, dy=-0.8, col='light_cool' if t['name'] == 'night' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for ex in (59, 67):                                                                                       # red shining eyes: the brightest point
        d.dots([(ex, 48), (ex + 1, 48), (ex, 49), (ex + 1, 49)], ec); d.dot(ex + 1, 49, C('magic_red', 4) if f['eye'][0] == 'magic_red' else C('petal_white', 4))
    d.dots([(63, 44), (64, 44)], C('ink', 1)); d.dots([(62, 46), (63, 47), (64, 47), (65, 46)], C('ink', 2))
    d.dots([(62, 47), (65, 47)], C('salt', 3))                                                               # two tiny fangs
    return face_layer(img, d)


def gloom_bat(fi, f, base='night'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = forest_scene(t, hz=96, trunks=((10, 8), (118, 10)), shafts=(), canopy_y=-14, seed=12)
    if t['name'] in ('night', 'dusk'):
        moon = ellipse_mask(W, H, 30, 24 + OY, 11, 11) & ~ellipse_mask(W, H, 35, 21 + OY, 10, 10)               # a crescent moon
        s.fill(moon, C('light_cool', 2)); s.set(motes(s.img(), [(14, 8), (50, 6), (96, 12), (106, 30), (20, 44), (84, 6)], [C('petal_white', 3)], 'dot'))
        s.set(motes(s.img(), [(30, 86), (54, 92), (84, 84), (104, 94), (18, 96)], [C('magic_gold', 4), C('magic_green', 4)], 'big'))   # fireflies, low
    elif t['name'] == 'gold': sun_disc(s, 30, 26, 9, C('petal_yellow', 4), C('light_warm', 2))
    br = PC(key=t['key']); bm = br.mat('bark_dark', 3, 1); lm = br.mat(t['leaf'][0], 3, max(1, t['leaf'][1]))
    br.form(br.limbm(br.curve([(-6, 14), (30, 8), (62, 12), (96, 6), (140, 12)], 8), [8, 6, 5, 6, 7]), bm, sigma=1.6)
    br.form(br.limbm(br.curve([(96, 6), (112, -4), (124, -14)], 6), [5, 3]), bm, sigma=1.0)
    for (x, y, a) in ((20, 6, 200), (44, 14, 120), (84, 4, 300), (108, 12, 60)): leaf_shape(br, x, y, 10, 4, a, lm, lit=0.5)
    s.over(single(br, 3))
    s.over(bat_creature(f, t))
    img = epic_air(s.img(), kind, 28, 64, 48, 12, 10)
    return snap(img), (64, 48)


PICS = {'moss_wolf': (moss_wolf, CAN.WOLF_FORMS), 'capling': (capling, PL.CAP_FORMS), 'bark_stumpkin': (bark_stumpkin, PL.STUMPKIN_FORMS),
        'hollow_owl': (hollow_owl, BIRDS.HOWL_FORMS), 'thorn_spider': (thorn_spider, BUGS.TSPIDER_FORMS), 'fern_raptor': (fern_raptor, ODD.RAPTOR_FORMS),
        'elder_bear': (elder_bear, HEAVY.BEAR_FORMS), 'gloom_bat': (gloom_bat, ODD.BAT_FORMS)}


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or PICS):
        fn, forms = PICS[sid]; tall = [fn(i, f)[0] for i, f in enumerate(forms)]
        sh = crop_rows(tall); sh.save(os.path.join(PREV, '%s_rows.png' % sid)); print(sid, 'ok')
