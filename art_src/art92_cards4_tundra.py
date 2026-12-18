# 0.92.0 (cards4): Frostreach's card pictures (CARD_ART_BRIEFS.md section F, 25-32). Each species: pic(form_index, f) -> (the tall
# picture, 134 x 224, of that form; the focus point in master coordinates). The creature is drawn in its brief's pose and camera, its
# colours the world sheet's (the form dicts of the region's creature rigs, art92_cr4_*.py), in its scene and light.
import math
import numpy as np
from art92_cards4_kit import *            # noqa: F401,F403
from art92_cards4_scene import *          # noqa: F401,F403
from art92_cards4_look import FROST, look


def frost_back(t, hz, pines_far=True, seed=1, mid_pines=None, peaks=None):
    """Frostreach's far land: sky, optional peaks, a ghostly far forest on the horizon, nearer pines where asked."""
    s = Scene(t); sky(s, hz, t['sky'], seed=seed)
    if peaks:
        mountains(s, peaks, hz + 1, t['far2'], shade=t['far'] if t['name'] != 'snow' else None, cap=t.get('cap'), cap_shade=t.get('cap_shade'), seed=seed)
    if pines_far:
        pine_row(s, lambda x: hz + 1, 12, 7, t['far'], seed=seed + 4, snow=None)
    if mid_pines:
        for (x, y, h, w) in mid_pines: pine(s, x, y, h, w, t['mid'], snow=t['mid_snow'], tiers=4 if h > 16 else 3)
    return s


# =========================================================================== 25. Snow Hare: frozen still in a drift, in falling snow
def hare_creature(f, t, ox=0.0):
    """The hare sitting low in a drift, 3/4 to us and facing left: the chest near us with its pale ruff, the back arching up to the big
    round haunch, the long hind foot under it, ears up with black tips, the near forepaw lifted. What is below the drift line is in the
    snow (the drift drawn over it in the scene hides it)."""
    key = t['key']; dl = t['dl']; amb = t['amb']; kind = form_kind(f['name'])
    body_r = f['body']; first = f.get('first', 3); X = lambda x: x + ox
    layers = []
    # far side: the far ear (the creature's right ear, ahead of the near one in this view) and the far forepaw (planted, in the snow)
    c = PC(key=key); bdf = c.mat(body_r, 3, first); tp = c.mat(f.get('tips', 'ink'), 2, 1)
    ear_f = c.rell(X(50.5), 17.5, 3.7, 11.5, -12)
    c.form(ear_f, bdf, dl=dl - 0.16, amb=amb)
    c.paint(ear_f & c.rect(0, 0, 134, 10.5), tp, 0.55)
    c.form(c.limbm([(X(71), 70), (X(70), 78), (X(69), 86)], [7, 6, 6]), bdf, dl=dl - 0.2, amb=amb)
    layers.append(layer(c))
    # the barrel and back, arching up from the shoulders to the hips; the tail puff at the rump
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    tl = c.mat(f.get('tail', 'petal_white'), 2, None)
    c.ball(c.ellipse(X(117), 58, 4.6, 4.4), tl, X(116), 56.5, 6, 6, amb=0.45)
    barrel = c.rell(X(88), 58, 22, 15.5, -14) | c.ellipse(X(76), 60, 13, 14)
    c.form(barrel, bd, amb=amb, dl=dl)
    if f.get('stripes'):                                                                                # Wildmark: dark bars over the back
        sm = c.mat(f['stripes'], 2, 1)
        for x0, y0 in ((80, 45.5), (88, 43.5), (96, 43.0)):
            c.paint(barrel & c.poly([(X(x0) - 1.6, y0 - 2), (X(x0) + 1.6, y0 - 2), (X(x0) - 0.5, y0 + 10), (X(x0) - 3.4, y0 + 9.5)]), sm, 0.55)
    if f.get('spikes'):                                                                                 # Ember: flame spikes down the back
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, y0, h0) in ((76, 47.5, 6), (84, 44.5, 7.5), (92, 43.5, 7.5), (100, 45, 6)):
            c.form(c.poly([(X(x0) - 3.4, y0 + 3), (X(x0) + 1.0, y0 - h0), (X(x0) + 3.4, y0 + 2.4)]), sp, dl=0.14, sigma=1.2)
    layers.append(layer(c))
    # the haunch: the big round thigh in front of the barrel (an inner line where it overlaps), the long hind foot under it
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    haunch = c.ellipse(X(102), 64, 14, 15) & ~c.rect(0, 84, 134, 120)
    c.form(haunch, bd, amb=amb, dl=dl - 0.02)
    foot = c.limbm([(X(108), 80), (X(96), 83), (X(84), 84)], [8, 7, 6.5])
    if f.get('socks'): sk = c.mat(f['socks'], 2, None); c.form(foot, sk, dl=dl)
    else: c.form(foot, bd, amb=amb, dl=dl - 0.06)
    layers.append(layer(c))
    # the chest and its pale ruff, nearest to us
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    chest = c.ellipse(X(66), 62, 14, 16.5) | c.ellipse(X(62), 50, 10, 9)
    L = c.shade(chest, amb=amb); c.paint(chest, bd, L, dl)
    ruff = chest & (c.ellipse(X(62), 66, 10.5, 12) | c.ellipse(X(58), 55, 7, 6.5))
    c.paint(ruff, bl, L, dl + 0.12)
    layers.append(layer(c))
    # the near forepaw, lifted and curled under the chest
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    fl = c.limbm([(X(60), 72), (X(56), 77.5), (X(52.5), 79.5)], [7.5, 6, 5.6])
    if f.get('socks'):
        sk = c.mat(f['socks'], 2, None); c.form(fl & c.rect(0, 76, 134, 90), sk, dl=dl); c.form(fl & ~c.rect(0, 76, 134, 90), bd, amb=amb, dl=dl)
    else: c.form(fl, bd, amb=amb, dl=dl)
    layers.append(layer(c))
    # the head: a round skull turned to us, fluffy cheeks, a blunt muzzle low and forward; the near ear rooted on the crown
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    tp = c.mat(f.get('tips', 'ink'), 2, 1); ei = c.mat(f.get('ear_in', 'cloth_pink'), 2, None)
    ear_n = c.rell(X(61), 16.5, 4.4, 12.5, 14)
    c.form(ear_n, bd, amb=amb, dl=dl + 0.02)
    c.paint(ear_n & c.rell(X(60.2), 18.5, 1.9, 8.5, 14), ei, 0.62)
    c.paint(ear_n & c.rect(0, 0, 134, 9.5), tp, 0.55)
    head = c.ellipse(X(56), 36, 12, 11) | c.ellipse(X(47.5), 42, 7.4, 6.2) | c.ellipse(X(59), 43, 10.5, 7.2)
    L = c.shade(head, amb=amb)
    c.paint(head, bd, L, dl)
    c.paint(head & (c.ellipse(X(46), 46.5, 6.5, 2.8) | c.ellipse(X(58), 48.5, 9.5, 3.4)), bl, L, dl + 0.14)       # pale chin and cheek
    if f.get('horns'):                                                                                  # Gilded: two short pale horns on the brow
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(X(51), 27.5), (X(49.5), 20.5), (X(53.5), 26.8)]) | c.poly([(X(56.5), 26.6), (X(57.5), 19.8), (X(59.5), 26.8)]), hn, sigma=1.0)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    # the face: the near eye with its glint and lid, the far eye's sliver past the bridge, the nose, the mouth
    d = PC(key=key); ec = C(*f['eye']); gl = C('petal_white', 4)
    eye(d, X(52), 32, ec, 4, 5, glint=gl)
    d.dots([(X(52), 31), (X(53), 31), (X(54), 31)], PAL.darker(C(body_r, min(first + 1, nsteps(body_r) - 1)), 2))
    d.dots([(X(43), 34), (X(43), 35), (X(43), 36)], ec)
    d.dots([(X(40), 41), (X(41), 41), (X(40), 42)], C(*f['nose']))
    d.dots([(X(41), 44), (X(42), 45)], PAL.darker(C(f['belly'], 2), 2))
    return over_layer(img, d)


def snow_hare(fi, f, base='snow'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 42; ox = 6
    s = frost_back(t, hz, seed=3)
    g = t['gnd']
    pine(s, 14, hz + 6, 30, 20, t['mid'], snow=t['mid_snow'], tiers=4)                       # nearer pines frame the left side
    pine(s, 30, hz + 3, 22, 14, t['mid'], snow=t['mid_snow'], tiers=4)
    pine(s, 2, hz + 9, 36, 22, t['mid'], snow=t['mid_snow'], tiers=4)
    snowfield(s, hz + 1, [g[0]], seed=2)
    mounds(s, [(28, hz + 12, 40, 6), (108, hz + 11, 34, 5), (70, hz + 20, 50, 7), (8, hz + 26, 30, 8), (124, hz + 28, 34, 8)], g[1], lit=t['crest'], shade=t['shade'])
    if t['name'] == 'night': aurora(s, 0, 134, -20, 12, 'magic_green', (0, 1, 2), seed=4, limit=~ridge_mask(lambda x: hz - 2))
    lifted(s, t)
    cr = hare_creature(f, t, ox)
    s.set(shadow_on(s.img(), 90, 85, 32, 3.0, k=1))
    s.over(cr)
    # the drift in front: it hides the hare's feet and lower body (it hides in the snow); its lit crest a step up; the hare's tracks
    gl_ = (lambda c_: PAL.lighter(c_, 1)) if t.get('pale') else (lambda c_: c_)
    lip = lambda x: 85.0 + 2.4 * math.sin(x * 0.055 + 0.4) + 1.0 * math.sin(x * 0.17)
    m = ridge_mask(lip)
    s.fill(m, gl_(g[2])); s.fill(m & ~ridge_mask(lambda x: lip(x) + 1.5), gl_(t['crest']))
    s.fill(m & E(26, 104, 40, 10), gl_(t['shade'])) if False else None
    for i, (x, y) in enumerate([(127, 101), (119, 97.5), (111, 94.5)]):
        for dx, dy in ((0, 0), (3.4, -1.2)): s.fill(E(x + dx, y + dy, 1.8, 0.9), gl_(t['shade']))
    stalks(s, [(10, 98, 16, -0.15), (13, 99, 11, 0.2), (17, 98, 8, 0.35), (121, 88, 9, 0.2)], C('straw', 1), C('wheat', 1))
    calm_bottom(s, 112, 1)
    av = lambda p: abs(p[0] - 54 - ox) < 14 and abs(p[1] - 36) < 13
    s.set(flakes(s.img(), (0, -20, 134, 200), 46, t['flake'], seed=5, min_d=9, avoid=av))
    return finish(s, t, kind, seed=7, avoid=av), (54 + ox, 38)


# =========================================================================== 26. Frost Lynx: mid-pounce off a snowy ledge, down toward us
def lynx_creature(f, t):
    """The lynx in the air, diving from the ledge at the upper left down toward us: the big head nearest (3/4 toward us, tipped down),
    the forelegs reaching out under it with the round paws spread, the body foreshortened behind it rising to the haunch, the hind legs
    stretched back to the ledge from the push-off, the short stub tail. Far legs a step darker."""
    key = t['key']; dl = t['dl']; amb = t['amb']; kind = form_kind(f['name'])
    body_r = f['body']; first = f.get('first', 3); bl_r = f['belly']; dk_r = f.get('dark', 'ink')
    sock = f.get('socks')
    def legm(c, pts, ws, mat, d_, low=None):
        m = c.limbm(pts, ws); c.form(m, mat, amb=amb, dl=d_)
        if sock and low is not None:
            sk = c.mat(sock, 2, f.get('socks_first')); c.form(m & low, sk, dl=d_)
        return m
    def paw(c, x, y, rx, ry, mat, d_, ang=0):
        m = c.rell(x, y, rx, ry, ang); c.form(m, c.mat(sock, 2, f.get('socks_first')) if sock else mat, amb=amb, dl=d_)
        return m
    layers = []
    # far legs: the far hind stretched back to the ledge, the far fore reaching down on the left of the head
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    legm(c, [(36, 28), (27, 24), (19, 23), (13, 22)], [9, 6, 5, 4.6], bd, dl - 0.2, low=c.rect(0, -30, 22, 60))
    paw(c, 11.5, 22, 4.0, 3.0, bd, dl - 0.2, ang=-10)
    legm(c, [(62, 52), (60, 63), (58, 72), (58, 77)], [10, 7, 6, 6], bd, dl - 0.2, low=c.rect(0, 68, 140, 100))
    paw(c, 58.5, 80, 6.0, 4.4, bd, dl - 0.2, ang=-6)
    layers.append(layer(c))
    # the stub tail, short and thick, its tip black
    c = PC(key=key); bd = c.mat(body_r, 3, first); dk = c.mat(dk_r, 2, f.get('dark_first'))
    tm = c.limbm([(33, 20), (27.5, 16), (24, 14.5)], [7, 6.4, 6]); c.form(tm, bd, amb=amb, dl=dl)
    c.paint(tm & c.rell(23.5, 14.2, 3.4, 3.8, -30), dk, 0.5)
    layers.append(layer(c))
    # the body: the haunch high at the back, the barrel and the deep chest coming toward us; the pale belly under it
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    body = c.ellipse(37, 25, 10.5, 9.5) | c.rell(50, 35, 14, 11.5, 35) | c.ellipse(63, 46, 14, 13.5)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & (c.rell(57, 50, 13, 6.5, 38)), bl, L, dl + 0.1)
    if f.get('spots'):
        sp = c.mat(f['spots'], 2, f.get('spots_first'))
        for (x0, y0, r0) in ((38, 22, 1.8), (44, 28, 1.7), (51, 30, 1.8), (48, 36, 1.6), (57, 36, 1.7), (40, 30, 1.4), (63, 39, 1.5), (55, 43, 1.4)):
            c.paint(body & c.rell(x0, y0, r0 * 1.3, r0, 35) & ~c.rell(57, 50, 13, 6.5, 38), sp, 0.5)
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 2, f.get('stripes_first'))
        for x0, y0 in ((38, 17), (45, 22), (52, 27), (59, 33)):
            c.paint(body & c.poly([(x0 - 1.4, y0 - 1.5), (x0 + 1.8, y0 - 2.5), (x0 + 0.2, y0 + 8), (x0 - 2.6, y0 + 8)]), sm, 0.5)
    if f.get('fins'):                                                                                   # Storm: fins along the spine
        fn = c.mat(f['fins'], 3, f.get('fins_first'))
        for (x0, y0, h0) in ((38, 16.5, 5), (45, 20, 6), (52, 25, 6), (59, 30.5, 5)):
            c.form(c.poly([(x0 - 3.5, y0 + 2.4), (x0 - 1.5, y0 - h0), (x0 + 2.5, y0 + 1.0)]), fn, dl=0.12, sigma=1.1)
    layers.append(layer(c))
    # the near hind leg: the thigh, the shin back to a high hock, the foot stretched out behind
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    c.form(c.ellipse(39, 30, 8.5, 8), bd, amb=amb, dl=dl)
    legm(c, [(37, 33), (28, 33), (20, 29.5), (14, 29)], [8.6, 6.2, 5.2, 5], bd, dl, low=c.rect(0, -30, 23, 60))
    paw(c, 12, 29, 4.5, 3.3, bd, dl, ang=-6)
    layers.append(layer(c))
    # the near foreleg: out from the chest under the jaw, the elbow, the forearm reaching to the big paw at the lower right
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    legm(c, [(72, 54), (80, 62), (88, 70), (94, 75)], [11, 8, 7, 6.6], bd, dl, low=c.rect(84, 66, 140, 100))
    paw(c, 97, 78, 7.4, 5.2, bd, dl + 0.04, ang=18)
    layers.append(layer(c))
    # the head, nearest, 3/4 toward us and tipped down: the round face, the cheek ruffs, the ears with their black tips
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first')); dk = c.mat(dk_r, 2, f.get('dark_first'))
    ear_n = c.poly([(67, 40), (68.5, 23), (78, 36)]); ear_f = c.poly([(84, 35), (91, 22.5), (93, 38)])
    c.form(ear_f, bd, amb=amb, dl=dl - 0.12); c.form(ear_n, bd, amb=amb, dl=dl)
    c.paint((ear_n & c.rect(0, -30, 140, 29)) | (ear_f & c.rect(0, -30, 140, 28.5)), dk, 0.5)
    skull = c.ellipse(80, 47, 13.5, 12.5)
    ruff = c.poly([(66, 48), (63, 56), (67, 55.5), (66, 60), (71, 57.5), (72, 62), (77, 59), (82, 62.5), (86, 59.5), (91, 62), (93, 57),
                   (97, 58.5), (96, 53), (100, 52), (94, 47)])
    head = skull | ruff
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl)
    c.paint(head & (ruff & ~c.ellipse(80, 45, 12, 9.5)), bl, L, dl + 0.14)                               # the pale ruff round the jaw
    c.paint(head & c.ellipse(87.5, 54, 6.4, 4.4), bl, L, dl + 0.16)                                       # the pale muzzle
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(74, 36.5), (73, 29.5), (77, 36)]) | c.poly([(84.5, 35.5), (86.5, 28.5), (88, 36)]), hn, sigma=1.0)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    # the face: two eyes (the far one smaller, nearer the edge), the pink nose, the mouth, the ear tufts as thin black lines, the toes
    d = PC(key=key); ec = C(*f['eye']) if f['eye'][0] != 'ink' else C('magic_gold', 2); gl = C('petal_white', 4)
    pupil = C('ink', 0); lid = PAL.darker(C(body_r, first), 2)
    for (ex, ey, w_) in ((74, 44, 5), (86, 43.5, 4)):
        eye(d, ex, ey, ec, w_, 4, round_=True)
        for yy in range(4): d.dot(ex + w_ // 2, ey + yy, pupil)
        d.dots([(ex + i, ey - 1) for i in range(w_)], lid)
    d.dot(75, 45, gl)
    d.dots([(86, 51), (87, 51), (88, 51), (87, 52)], C(*f.get('nose', ('cloth_pink', 2))))
    mc = PAL.darker(C(bl_r, 2), 2)
    d.line([(87, 53), (87, 55)], mc); d.dots([(85, 56), (86, 55.5), (88, 55.5), (89, 56)], mc)
    tuft = C(dk_r, f.get('dark_first') or 1)
    d.line([(68.5, 23), (68, 17)], tuft); d.line([(91, 22.5), (92.5, 17)], tuft)
    tc = PAL.darker(C(sock or body_r, 2), 2)
    for x0 in (94, 97.5, 101): d.line([(x0, 77), (x0 + 1, 81)], tc)
    for x0 in (56, 59.5): d.line([(x0, 79), (x0, 82)], tc)
    return over_layer(img, d)


def frost_lynx(fi, f, base='clear'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 80
    rk = t.get('rock', [C('slate', 1), C('slate', 2), C('slate', 3)])
    s = Scene(t); sky(s, hz, t['sky'], seed=6)
    if t['name'] in ('night', 'dusk'): stars(s, 24, (0, -20, 134, 40), t.get('star', [C('snow', 5)]), seed=3)
    mountains(s, [(30, 52, 30), (64, 44, 26), (118, 56, 24)], hz, t['far2'], shade=t['far'], cap=t.get('cap'), cap_shade=t.get('cap_shade'), seed=2)
    # the cliff on the right with its frozen waterfall: pale ice columns, their lit left edges, a deep blue gap behind
    cliff = POLY([(96, -24), (134, -24), (134, 104), (92, 104), (90, 70), (94, 40)])
    s.fill(cliff, rk[1]); s.fill(cliff & RECT(118, -24, 134, 104), rk[0])
    fall = POLY([(102, -24), (124, -24), (126, 92), (100, 92)])
    s.fill(fall, C('ice', 2))
    for i, x0 in enumerate((103, 108, 113, 118, 122)):
        s.fill(POLY([(x0, -24), (x0 + 3.5, -24), (x0 + 3 + (i % 2), 90 - (i % 3) * 6), (x0 + 1, 94 - (i % 3) * 6)]), C('ice', 3 + (i % 2)))
        s.fill(RECT(x0, -24, x0 + 1, 86 - (i % 3) * 6), C('foam', 0))
    snowfield(s, hz + 1, [t['gnd'][0], t['gnd'][1]], seed=4, bands=[hz + 9])
    mounds(s, [(70, hz + 6, 30, 5), (120, hz + 12, 26, 7)], t['gnd'][1], lit=t['crest'], shade=t['shade'])
    # the ledge at the upper left it leapt from: a rock face under a lip of snow
    ledge = POLY([(-4, 37), (12, 35), (26, 36.5), (36, 38), (40, 41), (34, 60), (24, 104), (-4, 104)])
    s.fill(ledge, rk[1]); s.fill(ledge & POLY([(14, 40), (40, 41), (24, 104), (10, 104)]), rk[0])
    s.fill(ledge & RECT(-4, 30, 140, 44) & ~POLY([(0, 44), (40, 44), (40, 60)]), rk[2])
    lip = POLY([(-4, 34), (10, 31.5), (24, 32.5), (36, 34.5), (42, 38), (37, 40.5), (24, 39), (10, 39.5), (-4, 40)])
    s.fill(lip, t['crest']); s.fill(lip & RECT(-4, 37.5, 140, 50), t['gnd'][1])
    lifted(s, t)
    # the frost mist it trails: a ribbon a step lighter from the ledge along its path, ice glints in it
    trail = POLY([(16, 36), (26, 18), (42, 10), (54, 18), (44, 16), (32, 22), (24, 36)])
    s.steps(trail, 1)
    cr = lynx_creature(f, t)
    s.set(shadow_on(s.img(), 80, 98, 26, 2.6, k=1))
    s.over(cr)
    calm_bottom(s, 112, 1)
    img = motes(s.img(), [(24, 16), (33, 11), (46, 8), (20, 26), (52, 13)], [C('foam', 1), C('light_cool', 2)], 'dot')
    img = motes(img, [(29, 21), (40, 12)], [C('foam', 1)], 'plus')
    s.set(img)
    av = lambda p: abs(p[0] - 80) < 16 and abs(p[1] - 47) < 15
    return finish(s, t, kind, seed=9, avoid=av), (80, 48)


# =========================================================================== 27. Tusk Seal: a walrus bellowing on an ice floe, guarding a gap
def seal_creature(f, t):
    """The walrus hauled up on the floe facing us and a little to the right: the huge chest raised on its fore flippers, the body
    receding behind it to the splayed hind flippers, the small round head up, the bristly whisker pads, the mouth open in a bellow and
    the two long tusks hanging straight down from the upper jaw."""
    key = t['key']; dl = t['dl']; amb = t['amb']; kind = form_kind(f['name'])
    body_r = f['body']; first = f.get('first', 2); bl_r = f['belly']
    layers = []
    # far side: the far hind flipper, the far fore flipper (planted on the ice, left of the chest)
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    c.form(c.poly([(18, 76), (6, 70), (2, 74), (10, 80), (20, 81)]), bd, amb=amb, dl=dl - 0.2)
    c.form(c.poly([(48, 74), (40, 84), (36, 89), (50, 88), (56, 80)]), bd, amb=amb, dl=dl - 0.18)
    layers.append(layer(c))
    # the body: the long barrel receding to the left, folded hide, the hind flipper; the pale belly under it
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    body = c.rell(42, 68, 30, 15, -8) | c.ellipse(20, 75, 12, 8) | c.poly([(14, 78), (2, 84), (6, 88), (20, 83)])
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.rell(40, 80, 28, 5, -4), bl, L, dl + 0.06)
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2, 1); c.paint(body & c.rell(40, 57, 22, 6, -8), sd, L, dl - 0.04)
    if f.get('fins'):
        fn = c.mat(f['fins'], 3, f.get('fins_first'))
        for (x0, y0, h0) in ((28, 60, 5), (36, 56.5, 6.5), (44, 54.5, 6.5)):
            c.form(c.poly([(x0 - 3.5, y0 + 2.4), (x0 - 1.0, y0 - h0), (x0 + 3, y0 + 1.5)]), fn, dl=0.12, sigma=1.1)
    for x0 in (30, 40, 50):                                                                             # folds in the hide
        c.paint(body & c.rell(x0, 68, 1.1, 9, 10) & ~c.rell(40, 80, 28, 5, -4), bd, 0.18)
    layers.append(layer(c))
    # the chest, raised high and nearest: one huge rounded mass, its folds and the pale bib of the throat
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    chest = c.ellipse(78, 60, 23, 22) | c.ellipse(80, 44, 16, 14)
    L = c.shade(chest, amb=amb); c.paint(chest, bd, L, dl)
    c.paint(chest & c.ellipse(80, 66, 15, 14), bl, L, dl + 0.04)
    for (x0, y0) in ((68, 56), (92, 57)):
        c.paint(chest & c.rell(x0, y0, 9, 1.0, -20 if x0 < 80 else 20) & ~c.ellipse(80, 66, 15, 14), bd, 0.2)
    layers.append(layer(c))
    # the near fore flipper, broad, turned out on the ice at the lower right
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    c.form(c.poly([(92, 70), (102, 80), (112, 88), (110, 91), (96, 90), (88, 82)]), bd, amb=amb, dl=dl)
    layers.append(layer(c))
    # the head: small and round on top of the chest; the big whisker pads; the open mouth below them
    c = PC(key=key); bd = c.mat(body_r, 3, first); mz = c.mat(f['muzzle'], 3, f.get('muzzle_first'))
    head = c.ellipse(81, 30, 12.5, 11)
    c.form(head, bd, amb=amb, dl=dl + 0.02)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(74, 22), (72, 15.5), (77, 21)]) | c.poly([(86, 21), (89, 14.5), (89.5, 22)]), hn, sigma=1.0)
    mouth = c.ellipse(81, 47.5, 6.5, 5.2)
    c.paint(mouth, c.mat('berry', 2, 1), 0.4)
    c.paint(mouth & c.ellipse(81, 50.5, 4.5, 2.4), c.mat('cloth_pink', 2, 2), 0.6)
    pads = c.ellipse(75, 40.5, 8, 6) | c.ellipse(87, 40.5, 8, 6)
    c.form(pads, mz, amb=0.35, dl=dl + 0.05, sigma=2.0)
    layers.append(layer(c))
    # the tusks: two long ivory tusks hanging from the upper jaw, out from under the pads
    c = PC(key=key); tk = c.mat(f['tusk'], 3, f.get('tusk_first'))
    for (x0, x1) in ((76.5, 74), (85.5, 88)):
        m = c.limbm([(x0, 45), ((x0 + x1) / 2.0, 57), (x1, 70)], [4.4, 3.6, 1.8]); c.form(m, tk, amb=0.4, dl=0.06)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    # small eyes high on the head, whisker bristles in rows on the pads, wet glints on the chest
    d = PC(key=key); ec = C(*f['eye'])
    for ex in (74, 86): d.dots([(ex, 29), (ex + 1, 29), (ex, 30), (ex + 1, 30)], ec)
    d.dot(74, 29, C('petal_white', 3)); d.dot(86, 29, C('petal_white', 3))
    bc = PAL.darker(C(f['muzzle'], f.get('muzzle_first', 3)), 2)
    for (x0, y0) in ((71, 39), (74, 41), (77, 39), (71, 43), (77, 43), (84, 39), (87, 41), (90, 39), (84, 43), (90, 43)): d.dot(x0, y0, bc)
    wet = PAL.lighter(C(body_r, first + 2), 1)
    d.dots([(70, 50), (71, 50), (72, 51)], wet); d.dots([(90, 26), (91, 26)], wet)
    return over_layer(img, d)


def tusk_seal(fi, f, base='gold'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 54
    s = Scene(t); sky(s, hz, t['sky'], seed=8)
    warm = t['name'] in ('gold',)
    if warm or t['name'] in ('clear', 'day', 'snow', 'storm'):
        disc(s, 22, hz - 9, 7, t.get('sun', C('fur_cream', 4)), halo=C('light_warm', 2) if warm else C('snow', 6))
    if t['name'] in ('night', 'dusk'): stars(s, 22, (0, -20, 134, hz - 10), t.get('star', [C('snow', 5)]), seed=5)
    mountains(s, [(4, hz - 9, 16), (52, hz - 6, 14)], hz, t['far2'], shade=t['far'], cap=t.get('cap'), cap_shade=t.get('cap_shade'))
    # the Icebound Ship far off: a dark hull locked in a ridge of ice, two bare masts
    shp = t['far'] if t['name'] != 'gold' else C('cloth_purple', 2)
    s.fill(POLY([(102, hz - 1), (104, hz - 7), (112, hz - 5), (126, hz - 9), (129, hz - 6), (128, hz - 1)]), shp)        # the hull, tipped in the ice
    s.fill(POLY([(97, hz - 6), (104, hz - 6.5), (104, hz - 5.5), (97, hz - 5.5)]), shp)                                    # the bowsprit
    s.line([(111, hz - 6), (109, hz - 22)], shp); s.line([(119, hz - 7), (118, hz - 19)], shp)                           # two bare masts, leaning
    s.line([(109, hz - 22), (103, hz - 7)], shp); s.line([(118, hz - 19), (126, hz - 9)], shp)                          # their stays
    s.fill(POLY([(98, hz + 1), (106, hz - 3), (124, hz - 2), (132, hz + 1)]), t['gnd'][1])                                # the ice ridge it is locked in
    # the sea: dark water with long level glints of the low sun; small floes drifting
    wat = [C('cloth_purple', 2), C('petal_violet', 2)] if warm else ([C('water', 1), C('water', 2)] if t['name'] in ('night', 'dusk') else [C('water', 4), C('water', 5)])
    s.band(hz, 210, wat[0]); s.fill(ridge_mask(lambda x: hz + 6 + math.sin(x * 0.08)), wat[1])
    gl = C('light_warm', 2) if warm else (C('snow', 4) if t['name'] in ('night', 'dusk') else C('foam', 1))
    glints(s, [(8, hz + 2), (20, hz + 4), (14, hz + 7), (28, hz + 3), (40, hz + 9), (96, hz + 3), (126, hz + 5)], gl, lens=(4, 6, 3))
    ice_top, ice_side = t['gnd'][1], t['shade']
    for (x0, y0, w0) in ((2, hz + 4, 22), (96, hz + 2, 18)):
        s.fill(POLY([(x0, y0), (x0 + w0, y0 - 1), (x0 + w0 + 2, y0 + 2), (x0 - 1, y0 + 3)]), ice_top)
        s.fill(RECT(x0, y0 + 2, x0 + w0 + 1, y0 + 4), ice_side)
    # the walrus's floe: a thick slab, its lit top and its blue cut edge at the water
    floe = POLY([(-4, 70), (30, 66), (80, 67), (126, 68), (138, 71), (138, 96), (-4, 96)])
    s.fill(floe, ice_top); s.fill(floe & ridge_mask(lambda x: 91 + math.sin(x * 0.2)), ice_side)
    s.fill(RECT(-4, 96, 138, 210), wat[0]); s.fill(ridge_mask(lambda x: 100 + 1.2 * math.sin(x * 0.07)), wat[1])
    glints(s, [(10, 99), (44, 101), (96, 98), (120, 103)], gl, lens=(5, 3))
    lifted(s, t)
    cr = seal_creature(f, t)
    s.set(shadow_on(s.img(), 56, 89, 50, 3.4, k=1))
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 81) < 18 and abs(p[1] - 40) < 20
    if kind == 'frost' or t['name'] in ('snow', 'storm'): s.set(flakes(s.img(), (0, -20, 134, 200), 30, t['flake'], seed=3, avoid=av))
    return finish(s, t, kind, seed=13, avoid=av), (81, 36)


# =========================================================================== 28. Ice Golem: slamming both fists into a frozen lake
LAKE = {'night': (C('water', 2), C('water', 3), C('leaf_teal', 1), C('slate', 3)), 'gold': (C('cloth_pink', 3), C('skin_1', 2), C('petal_violet', 3), C('fur_cream', 3)),
        'dusk': (C('adamant', 2), C('adamant', 3), C('cloth_pink', 2), C('petal_violet', 3)), 'day': (C('ice', 2), C('ice', 3), C('foam', 0), C('snow', 6)),
        'clear': (C('ice', 2), C('ice', 3), C('foam', 0), C('snow', 6)), 'snow': (C('ice', 1), C('ice', 2), C('snow', 4), C('snow', 5))}


def golem_creature(f, t):
    """The golem seen from above and in front, hunched over the ice: the back and shoulders of hewn blocks with ice spires growing from
    them (the tallest by the neck), the small block head low between the shoulders with its lit eye slot, the long arms coming down to
    the two square fists that strike the ice together, the dark short legs behind them."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    body_r = f['body']; first = f.get('first', 1); cr_r = f.get('crest', 'foam')
    TOP = (0.0, -0.9, 0.45); FRONT = (-0.15, -0.1, 1.0); LEFT = (-0.95, -0.2, 0.4); RIGHT = (0.95, -0.1, 0.4)
    layers = []
    # the spires, behind: grown out of the shoulders and the back (each rooted in a block, drawn first so the blocks cover their roots)
    c = PC(key=key); sp = c.mat(cr_r, 3, f.get('crest_first'))
    for (bx, by, tx, ty, w) in ((55, 27, 51, 0, 8), (79, 26, 84, 1, 8), (38, 31, 30, 12, 7), (96, 30, 105, 12, 7), (67, 24, 67, 9, 6), (46, 28, 41, 13, 5), (88, 27, 94, 13, 5)):
        c.shard(sp, (bx, by), (tx, ty), w, dl=0.08, amb=0.35)
    layers.append(layer(c))
    # the legs: short, dark old ice, behind the arms
    c = PC(key=key); lg = c.mat(body_r, 3, max(1, first - 1) if nsteps(body_r) > 4 else first)
    for (x0, x1) in ((54, 63), (71, 80)):
        c.plane(c.poly([(x0, 60), (x1, 60), (x1 + 1, 76), (x0 - 1, 76)]), lg, FRONT, amb=amb, dl=dl - 0.22)
    layers.append(layer(c))
    # the back and the torso: hewn blocks sitting askew; tops lit by the light from above, fronts a step down
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    back = c.poly([(48, 30), (58, 24), (78, 23), (88, 29), (86, 36), (50, 37)])
    c.plane(back, bd, TOP, amb=amb, dl=dl)
    torso = c.poly([(47, 36), (87, 35), (90, 52), (80, 64), (54, 64), (44, 52)])
    c.plane(torso, bd, FRONT, amb=amb, dl=dl - 0.06)
    c.plane(torso & c.poly([(47, 36), (60, 36), (58, 64), (54, 64), (44, 52)]), bd, LEFT, amb=amb, dl=dl)
    c.plane(c.poly([(56, 46), (78, 45), (76, 58), (58, 58)]), bd, FRONT, amb=amb, dl=dl + 0.1)        # the pale chest plate
    layers.append(layer(c))
    # the shoulders: two great rounded blocks
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    for pts, side in (([(28, 32), (46, 26), (54, 34), (50, 48), (32, 49), (26, 41)], LEFT), ([(80, 34), (88, 26), (106, 31), (108, 42), (102, 49), (84, 48)], RIGHT)):
        m = c.poly(pts); c.form(m, bd, depth=0.6, amb=amb, dl=dl, sigma=3)
        xs = [p[0] for p in pts]; cx_ = (min(xs) + max(xs)) / 2.0
        c.plane(m & c.rect(0, -30, 140, 33), bd, TOP, amb=amb, dl=dl + 0.04)
    layers.append(layer(c))
    # the arms: upper arm down from the shoulder, the forearm angled in to the fist
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    for pts in ([(36, 44), (33, 58), (44, 74)], [(98, 44), (101, 58), (90, 74)]):
        c.form(c.limbm(pts, [13, 11, 10]), bd, amb=amb, dl=dl - 0.04, sigma=3)
    layers.append(layer(c))
    # the head: a small block low between the shoulders, a dark eye slot
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    hd = c.poly([(58, 33), (76, 32), (78, 46), (67, 48), (56, 46)])
    c.plane(hd, bd, FRONT, amb=amb, dl=dl + 0.02); c.plane(hd & c.rect(0, -30, 140, 36), bd, TOP, amb=amb, dl=dl + 0.06)
    c.paint(c.poly([(59, 38.5), (75, 38), (75, 41.5), (59, 42)]), c.mat('ink', 2, 1), 0.3)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.shard(hn, (60, 34), (57, 26), 4); c.shard(hn, (74, 33), (78, 25), 4)
    layers.append(layer(c))
    # the fists: two square blocks striking the ice together
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    for (x0, x1) in ((38, 58), (76, 96)):
        fm = c.poly([(x0, 72), (x1, 71), (x1 + 1, 88), (x0 - 1, 89)])
        c.plane(fm, bd, FRONT, amb=amb, dl=dl + 0.04); c.plane(fm & c.rect(0, -30, 140, 76), bd, TOP, amb=amb, dl=dl + 0.1)
        for xx in (x0 + 5, x0 + 10, x0 + 15): c.paint(c.rect(xx, 77, xx + 1, 86), bd, 0.2)           # the knuckle seams
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.2)
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(61, 39), (62, 39), (61, 40), (62, 40)], ec); d.dots([(71, 39), (72, 39), (71, 40), (72, 40)], ec)
    return over_layer(img, d)


def ice_golem(fi, f, base='night'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 10
    lake = LAKE.get(t['name'], LAKE['night'])
    s = Scene(t); sky(s, hz, t['sky'], seed=4)
    if t['name'] == 'night':
        aurora(s, 0, 134, -22, 4, 'magic_green', (0, 1, 2), seed=7, limit=~ridge_mask(lambda x: hz))
        stars(s, 14, (0, -20, 134, -2), t['star'], seed=9, min_d=8)
    pine_row(s, lambda x: hz + 8, 15, 9, t['mid'], seed=11, snow=t['mid_snow'])
    s.band(hz + 8, 210, lake[0])
    for i, (x, y, w) in enumerate(((10, 24, 40), (80, 30, 36), (30, 44, 30), (110, 52, 28), (20, 70, 26), (118, 80, 22))):
        s.fill(E(x, y, w / 2.0, 2.2), lake[1])                                                        # the lake's paler reaches
    for (x, y, L) in ((14, 18, 14), (92, 22, 18), (40, 34, 10), (104, 40, 12)): s.line([(x, y), (x + L, y)], lake[2])   # the sky's reflection
    for (x, y, w, h) in ((4, 96, 24, 5), (124, 92, 20, 6), (8, 30, 14, 3), (128, 20, 14, 3)): s.fill(E(x, y, w / 2.0, h / 2.0), lake[3])   # snow on the ice
    # the crack: a star of bright lines from where the fists strike, out to the bottom edge; the ice round it lit from beneath
    cc = C('foam', 1) if t['name'] in ('night', 'dusk', 'snow') else C('foam', 2)
    if kind == 'ember': cc = C('fire', 4)
    for (ex, ey) in ((10, 104), (36, 106), (64, 108), (96, 106), (128, 104), (2, 92), (134, 90)):
        pts = [(67 + (ex - 67) * u + 2.5 * math.sin(u * 9 + ex), 90 + (ey - 90) * u) for u in np.linspace(0, 1, 6)]
        s.line(pts, cc)
    light_pool(s, 67, 92, 46, 14, k=2, rings=2)
    lifted(s, t)
    cr = golem_creature(f, t)
    s.over(cr)
    # the shards bursting up from the strike, in one fan, close to the fists
    sh = PC(key=t['key']); sm = sh.mat(f.get('crest', 'foam'), 3, f.get('crest_first'))
    for (bx, by, tx, ty, w) in ((40, 92, 30, 82, 4), (34, 96, 22, 92, 3.5), (96, 92, 106, 82, 4), (100, 96, 112, 93, 3.5), (62, 92, 58, 85, 3), (72, 92, 77, 85, 3)):
        sh.shard(sm, (bx, by), (tx, ty), w, amb=0.4)
    s.over(single(sh, 2))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 67) < 14 and abs(p[1] - 40) < 10
    return finish(s, t, kind, seed=5, avoid=av), (67, 42)


# =========================================================================== 29. Woolly Yak: leading the line over a pass in a blizzard
def shag_hem(x0, x1, y, depth=4.0, n=None, phase=0.0):
    """The ragged lower edge of a long coat: a zigzag of locks from x0 to x1 hanging to y."""
    n = n or max(3, int((x1 - x0) / 5)); pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / float(n); pts.append((x, y - (depth if i % 2 else 0) - 0.8 * math.sin(i * 1.7 + phase)))
    return pts


def yak_creature(f, t):
    """The yak coming toward us and a little to the left, head down into the wind: the great hump over the shoulders, the head low under
    it with the pale muzzle and the fringe over the brow, the white horns sweeping out and up, the beard at the chest, the long coat
    hanging in a ragged skirt with only the lower legs and dark hooves below it, the long tail swept back. Far legs a step darker."""
    key = t['key']; dl = t['dl']; amb = t['amb']; kind = form_kind(f['name'])
    body_r = f['body']; first = f.get('first', 2)
    layers = []
    # far legs (the far fore and the far hind), dark under the coat
    c = PC(key=key); lg = c.mat(f.get('skirt', body_r), 3, f.get('skirt_first')); hf = c.mat(f['hoof'], 2, f.get('hoof_first'))
    sk = c.mat(f['socks'], 2, f.get('socks_first')) if f.get('socks') else lg
    for (x, y0, y1) in ((70, 74, 90), (110, 70, 84)):
        c.form(c.limbm([(x, y0), (x, y1 - 2)], [7, 6]), sk, amb=amb, dl=dl - 0.22)
        c.form(c.ellipse(x, y1 - 1.2, 4, 2.2), hf, dl=dl - 0.2)
    # the tail, swept back by the wind
    tl = c.mat(f.get('tuft', body_r), 3, f.get('tuft_first'))
    c.form(c.limbm([(116, 50), (121, 58), (124, 68), (128, 76)], [4, 4, 5, 6]), lg, amb=amb, dl=dl - 0.1)
    c.form(c.poly([(124, 70), (132, 74), (134, 84), (126, 82)]), tl, amb=amb, dl=dl - 0.05)
    layers.append(layer(c))
    # the body: the barrel and rump receding to the right, the coat hanging from it in a ragged skirt
    c = PC(key=key); bd = c.mat(body_r, 3, first); sk_ = c.mat(f.get('skirt', body_r), 3, f.get('skirt_first'))
    body = c.ellipse(88, 52, 28, 19) | c.ellipse(106, 54, 15, 17)
    skirt = c.poly([(62, 56), (118, 54)] + shag_hem(118, 62, 80, 5, 11, 1.0)[::-1] if False else [(62, 56), (118, 54)] + list(reversed(shag_hem(62, 120, 80, 5, 11, 1.0))))
    L = c.shade(body | skirt, amb=amb)
    c.paint(skirt, sk_, L, dl - 0.06); c.paint(body, bd, L, dl)
    if f.get('spots'):
        sp = c.mat(f['spots'], 2, f.get('spots_first'))
        for (x0, y0, r0) in ((84, 44, 3), (96, 46, 3.4), (90, 56, 2.6), (104, 50, 3), (110, 60, 2.4)): c.paint(body & c.ellipse(x0, y0, r0 * 1.3, r0), sp, 0.5)
    if f.get('spikes'):
        spm = c.mat(f['spikes'], 3, f.get('spikes_first'))
        for (x0, y0, h0) in ((80, 35, 6), (90, 34, 7), (100, 36, 6.5), (110, 40, 5)):
            c.form(c.poly([(x0 - 3.4, y0 + 3), (x0 + 0.5, y0 - h0), (x0 + 3.4, y0 + 2.5)]), spm, dl=0.14, sigma=1.2)
    layers.append(layer(c))
    # near legs: the near hind (at the back, right) and the near fore (front, left): lower legs and hooves under the coat
    c = PC(key=key); lg = c.mat(f.get('skirt', body_r), 3, f.get('skirt_first')); hf = c.mat(f['hoof'], 2, f.get('hoof_first'))
    sk = c.mat(f['socks'], 2, f.get('socks_first')) if f.get('socks') else lg
    for (x, y0, y1) in ((52, 76, 95), (98, 74, 88)):
        c.form(c.limbm([(x, y0), (x, y1 - 2)], [8, 7]), sk, amb=amb, dl=dl - 0.04)
        c.form(c.ellipse(x, y1 - 1.2, 4.6, 2.4), hf, dl=dl)
        c.paint(c.rect(x - 0.5, y1 - 3, x + 0.5, y1), hf, 0.15)                                         # the split of the cloven hoof
    layers.append(layer(c))
    # the hump and the front of the coat: the great shoulder mass over the head, the coat falling from it to the knees
    c = PC(key=key); bd = c.mat(body_r, 3, first); sk_ = c.mat(f.get('skirt', body_r), 3, f.get('skirt_first'))
    hump = c.ellipse(64, 44, 22, 17) | c.ellipse(76, 40, 14, 12)
    front = c.poly([(44, 52), (84, 50), (82, 76)] + list(reversed(shag_hem(42, 82, 84, 5, 8, 0.3))))
    L = c.shade(hump | front, amb=amb)
    c.paint(front, sk_, L, dl - 0.04); c.paint(hump, bd, L, dl + 0.02)
    if f.get('spikes'):
        spm = c.mat(f['spikes'], 3, f.get('spikes_first'))
        for (x0, y0, h0) in ((60, 28.5, 6), (70, 27, 7)):
            c.form(c.poly([(x0 - 3.4, y0 + 3), (x0 + 0.5, y0 - h0), (x0 + 3.4, y0 + 2.5)]), spm, dl=0.14, sigma=1.2)
    layers.append(layer(c))
    # the head: low under the hump, broad, the pale muzzle, the fringe over the brow; the beard below; the horns
    c = PC(key=key); fc = c.mat(f.get('face', body_r), 3, f.get('face_first')); mz = c.mat(f['muzzle'], 3, f.get('muzzle_first'))
    tf = c.mat(f.get('tuft', body_r), 3, f.get('tuft_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    beard = c.poly([(38, 70), (52, 68), (56, 80), (50, 86), (46, 82), (42, 86), (38, 80)])
    c.form(beard, tf, amb=amb, dl=dl - 0.06)
    head = c.ellipse(46, 62, 11, 10) | c.ellipse(41, 70, 8.5, 6.5)
    L = c.shade(head, amb=amb); c.paint(head, fc, L, dl)
    c.paint(head & c.ellipse(39.5, 72, 7.4, 4.6), mz, L, dl + 0.16)
    fringe = c.poly([(36, 58), (40, 52), (48, 50), (56, 54), (54, 60), (50, 58), (46, 61), (42, 58), (38, 62)])
    c.form(fringe, tf, amb=amb, dl=dl + 0.04)
    for pts, w0 in (([(40, 54), (32, 52), (26, 46), (25, 40)], 4.4), ([(54, 54), (62, 52), (66, 46), (66, 41)], 4.0)):
        c.form(c.tube(pts, w0, 1.6), hn, amb=0.35, dl=0.04 if w0 > 4.2 else -0.08)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(41, 62), (42, 62), (41, 63)], ec); d.dots([(51, 61), (52, 61), (52, 62)], ec)
    nc = PAL.darker(C(f['muzzle'], f.get('muzzle_first', 3)), 2)
    d.dots([(36, 73), (37, 73)], nc); d.dots([(42, 73), (43, 73)], nc)
    sc_ = PAL.darker(C(body_r, first), 1)                                                               # locks: a few dark strands in the coat
    for (x0, y0, x1, y1) in ((70, 58, 68, 70), (76, 60, 75, 74), (92, 62, 91, 74), (102, 62, 102, 72), (58, 62, 57, 72)): d.line([(x0, y0), (x1, y1)], sc_)
    return over_layer(img, d)


def woolly_yak(fi, f, base='storm'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 58
    s = Scene(t); sky(s, hz, t['sky'], seed=2)
    mountains(s, [(20, 30, 34), (90, 24, 40), (134, 34, 26)], hz, t['far'], shade=None, cap=None)
    pine_row(s, lambda x: hz + 1, 14, 9, t['far2'], seed=5)
    snowfield(s, hz + 1, [t['gnd'][0], t['gnd'][1]], seed=3, bands=[hz + 22])
    # the second yak, dim behind in the snow: a flat silhouette a little darker than the land, hump, low head and horns, coming the same way
    dimc = PAL.darker(t['far2'], 1)
    s.fill(E(14, 54, 8, 5.5) | E(9, 53, 4.5, 4) | E(20, 56, 6, 4.5), dimc)
    s.fill(E(5, 57, 3, 2.6), dimc)
    s.fill(RECT(8, 58, 10, 63) | RECT(20, 58, 22, 62), dimc)
    s.line([(4, 55), (1, 52)], dimc); s.line([(7, 55), (9, 52)], dimc)
    # the cairn with its lantern, warm in the white: stacked stones and a small light
    st = [C('stone', 2), C('stone', 3), C('stone', 4)]
    for (x, y, rx, ry, k_) in ((17, 76, 8, 4, 0), (16.5, 70.5, 6.5, 3.2, 1), (17.5, 66, 5, 2.6, 0), (17, 62, 3.8, 2.2, 1)):
        s.fill(E(x, y, rx, ry), st[k_]); s.fill(E(x - rx * 0.25, y - ry * 0.4, rx * 0.6, ry * 0.5), st[k_ + 1])
    s.fill(RECT(16, 54, 18, 60), C('iron', 1)); s.fill(RECT(14.5, 52, 19.5, 54), C('iron', 2))
    s.fill(E(17, 57, 1.6, 1.8), C('light_warm', 1)); light_pool(s, 17, 57, 11, 9, k=1, rings=2)
    s.fill(E(17, 57, 0.8, 1.2), C('light_warm', 2))
    lifted(s, t)
    cr = yak_creature(f, t)
    s.set(shadow_on(s.img(), 76, 94, 44, 3.6, k=1))
    s.over(cr)
    # snow caked on its windward side: drifts of white on the left of the hump, head and coat (the wind blows from the left)
    a = np.array(s.img()); cm = mask_of(cr)
    caked = cm & (E(56, 34, 12, 6) | E(44, 52, 7, 3) | E(30, 44, 3, 2.5)) & ~E(66, 38, 16, 10)
    snowc = C('snow', 6) if not t.get('pale') else C('snow', 7)
    a[caked & (a[..., 3] > 0)] = list(snowc) + [255]; s.set(Image.fromarray(a, 'RGBA'))
    # breath steaming from the muzzle, blown back
    s.fill(E(31, 73, 3.6, 2.4) | E(27, 70.5, 2.8, 1.9), C('snow', 6))
    calm_bottom(s, 114, 1)
    img = s.img(); av = lambda p: abs(p[0] - 46) < 12 and abs(p[1] - 64) < 12
    for i, (x, y) in enumerate(scatter_pts(0, -20, 134, 200, 70, 7, 21, av)):                      # the blizzard: short slanting streaks
        for dd in range(3 if i % 3 else 4):
            xx, yy = int(x) + dd * 2, int(y) + dd + OY
            if 0 <= xx < W and 0 <= yy < H: img.putpixel((xx, yy), tuple(t['flake'][i % 2]) + (255,))
    s.set(img)
    return finish(s, t, kind, seed=17, avoid=av), (46, 64)


# =========================================================================== 30. Rime Wisp: circling a frozen pine at night, glaring
def rime_body(f, t, cx, cy, r):
    """The wisp's round body, 3/4 toward us and facing left: lit from inside (it is the light), its pale belly band, the cloud of snow
    lobes on its crown, the small fin before them, two narrow angry eyes under slanted brows; no mouth."""
    key = t['key']; dl = max(t['dl'], 0.0)
    c = PC(key=key); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    cl = c.mat(f['cloud'], 3, f.get('cloud_first')); fn = c.mat(f['fin'], 2, f.get('fin_first'))
    c.form(c.poly([(cx - 3, cy - r + 1), (cx - 1, cy - r - 8), (cx + 4, cy - r + 1)]), fn, amb=0.45, dl=dl)
    body = c.ellipse(cx, cy, r + 1.5, r)
    c.paint(body, bd, c.shade(body, amb=0.5) + 0.06, dl)
    c.paint(body & c.ellipse(cx - 1, cy + r * 0.78, r * 0.72, r * 0.32), bl, 0.7, dl)
    lobes = c.ellipse(cx + 3, cy - r + 1, 6, 4.6) | c.ellipse(cx + 9, cy - r + 3, 5, 4) | c.ellipse(cx - 3, cy - r + 0.5, 5, 4.2) | c.ellipse(cx + 13, cy - r + 6.5, 4, 3.4)
    c.form(lobes, cl, amb=0.42, dl=dl + 0.04, sigma=2.0)
    return c


def rime_wisp(fi, f, base='night'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 92
    s = Scene(t); sky(s, hz, t['sky'], seed=5)
    if t['name'] in ('night', 'dusk'): stars(s, 30, (0, -20, 134, 70), t.get('star', [C('snow', 5)]), seed=8, min_d=8)
    if t['name'] == 'night': aurora(s, 0, 60, -22, 0, 'magic_teal', (0, 1), seed=3)
    pine_row(s, lambda x: hz + 2, 40, 18, t['mid'], seed=7, snow=t['mid_snow'], hvar=0.5)
    snowfield(s, hz + 1, [t['gnd'][0]], seed=2)
    # the great pine, the low camera looking up its trunk: the trunk tapering up, boughs reaching over, snow on them
    bk = [C('bark_dark', 1), C('bark_dark', 2), C('bark_dark', 3)] if t['name'] in ('night', 'dusk') else [C('bark', 1), C('bark', 2), C('bark', 3)]
    trunk = POLY([(79, 110), (93, 110), (90, -24), (86, -24)])
    s.fill(trunk, bk[1]); s.fill(trunk & POLY([(86, 110), (93, 110), (90, -24), (88, -24)]), bk[0])
    big_pine(s, 88, 46, -30, 96, t['mid'], dark=PAL.darker(t['mid'], 1), snow=t['mid_snow'], snow_shade=PAL.darker(t['mid_snow'], 1), tiers=5)
    lifted(s, t)
    cx, cy, r = 40, 38, 13
    # the wisp's light: a pool of cold light round it on the trunk, the boughs and the snow
    light_pool(s, cx, cy, 58, 50, k=1, rings=3)
    # the tail: from the wisp's back round the trunk and down it, the part behind the trunk under it; frost where it passes
    bd_r = f['body']
    def tail_layer(pts, w0, w1, fluke=False):
        c = PC(key=t['key']); bd = c.mat(bd_r, 3, f.get('first'))
        m = c.tube(pts, w0, w1); c.paint(m, bd, c.shade(m, amb=0.5) + 0.05, max(t['dl'], 0.0))
        if fluke:
            e = pts[-1]; c.form(c.poly([(e[0] - 1, e[1] + 1), (e[0] + 7, e[1] - 6), (e[0] + 4, e[1] + 1), (e[0] + 9, e[1] + 4), (e[0], e[1] + 3)]), bd, amb=0.5)
        return c
    back = tail_layer([(91, 57), (93, 62), (86, 68), (78, 71)], 7.0, 6.0)
    s.over(single(back, 2))
    s.fill(trunk & (E(87, 53, 5, 3) | E(85, 70, 5, 3) | E(84, 86, 5, 3)), C('snow', 5) if t['name'] in ('night', 'dusk') else C('foam', 1))     # frost on the bark
    s.fill(trunk & (E(87, 53, 2, 1.2) | E(85, 86, 2, 1.2)), C('foam', 1))
    front = tail_layer([(50, 44), (64, 48), (78, 52), (91, 57)], 11.0, 7.4)
    front2 = tail_layer([(78, 71), (76, 77), (84, 82), (96, 86), (104, 83)], 6.0, 2.4, fluke=True)
    c = rime_body(f, t, cx, cy, r)
    cr = creature([layer(front), layer(front2), layer(c)], rim=dict(dx=0.9, dy=-0.3, col=None, up=1))
    d = PC(key=t['key']); ec = C(*f['eye']); brow = PAL.darker(C(bd_r, f.get('first', 2)), 2)
    for (ex, w_) in ((30, 4), (40, 4)):
        d.dots([(ex + i, 38) for i in range(w_)] + [(ex + i, 39) for i in range(w_)], ec)
    d.dots([(29, 35), (30, 35), (31, 36), (32, 36), (33, 37)], brow); d.dots([(44, 35), (43, 35), (42, 36), (41, 36), (40, 37)], brow)
    d.dot(31, 38, C('snow', 7) if f['eye'][0] != 'petal_yellow' else C('fire', 5)); d.dot(41, 38, C('snow', 7) if f['eye'][0] != 'petal_yellow' else C('fire', 5))
    cr = over_layer(cr, d)
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 40) < 18 and abs(p[1] - 36) < 16
    img = motes(s.img(), scatter_pts(20, 20, 120, 96, 10, 12, 4, av), [C('foam', 1), C('light_cool', 2)], 'dot')
    s.set(img)
    return finish(s, t, kind, seed=19, avoid=av), (38, 38)


# =========================================================================== 31. Snowcap Penguin: belly-sliding down the slope straight at us
def penguin_creature(f, t):
    """The penguin on its belly coming down the slope at us, a little turned: the head nearest at the lower left, raised, beak open in
    delight, white eye rings, the white throat on the snow; the dark torpedo of the back stretching away up the slope with the white
    belly along its underside; the flippers swept back along both sides; the two orange feet trailing at the far end. The snow cap sits
    on its crown."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    body_r = f['body']; first = f.get('first', 1)
    layers = []
    c = PC(key=key); bd = c.mat(body_r, 3, first); ac = c.mat(f['acc'], 3, f.get('acc_first'))
    for (x, y, ang) in ((100, 37, -30), (104, 44, -15)):                                              # the feet trailing behind, webbed
        c.form(c.rell(x, y, 5.0, 2.4, ang), ac, amb=amb, dl=dl - 0.06)
    c.form(c.poly([(72, 44), (88, 30), (96, 34), (82, 48)]), bd, amb=amb, dl=dl - 0.2)               # the far flipper, swept back
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 3, f.get('belly_first'))
    body = c.rell(76, 48, 26, 12, -28)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.rell(80, 56, 24, 6, -28), bl, L, dl + 0.08)                                       # the white belly along the underside
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    c.form(c.poly([(60, 64), (78, 60), (98, 50), (96, 55), (78, 66), (62, 70)]), bd, amb=amb, dl=dl, sigma=1.6)   # the near flipper
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 3, f.get('belly_first')); ac = c.mat(f['acc'], 3, f.get('acc_first'))
    head = c.ellipse(50, 60, 13, 12)
    L = c.shade(head, amb=amb)
    c.paint(head, bd, L, dl + 0.02)
    c.paint(head & c.ellipse(47, 70, 10, 5.5), bl, L, dl + 0.06)                                        # the white throat, low on the snow
    sn = c.mat('snow', 3, 5)
    c.form(c.ellipse(52, 48.5, 7.5, 3.8) | c.ellipse(56, 47.5, 4.8, 3.2), sn, amb=0.5, sigma=1.6)    # the snow cap
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(44, 50), (41, 43), (46, 48.5)]) | c.poly([(55, 49.5), (58, 42.5), (58.5, 50)]), hn, sigma=1.0)
    beak = c.poly([(36, 60), (44, 58), (46, 63), (40, 66), (33, 64)])
    c.paint(beak, ac, 0.7, dl)
    c.paint(c.poly([(36, 62), (43, 61.5), (41, 63.6), (35, 63.4)]), c.mat('cloth_pink', 2, 2), 0.5)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ring = C('snow', 7) if f['belly'] != 'petal_yellow' else C('petal_white', 4); ec = C('ink', 0) if f['eye'][0] == 'salt' else C(*f['eye'])
    for ex, ey in ((45, 55), (55, 55)):
        d.dots([(ex, ey), (ex + 1, ey - 1), (ex + 2, ey - 1), (ex + 3, ey), (ex, ey + 1), (ex + 3, ey + 1), (ex + 1, ey + 2), (ex + 2, ey + 2)], ring)
        d.dots([(ex + 1, ey), (ex + 2, ey), (ex + 1, ey + 1), (ex + 2, ey + 1)], ec); d.dot(ex + 1, ey, C('petal_white', 4))
    return over_layer(img, d)


def small_penguin(s, x, y, col, belly, beak):
    """A penguin far up the slope, waiting its turn: a dark upright body, a white front, an orange dot of a beak."""
    s.fill(E(x, y - 4, 2.6, 4.2), col); s.fill(E(x + 0.6, y - 3, 1.3, 2.8), belly); s.px(x + 1, y - 7, beak); s.fill(E(x, y - 8.5, 2, 1.4), C('snow', 6))


def snowcap_penguin(fi, f, base='clear'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 26
    s = Scene(t); sky(s, hz, t['sky'], seed=11)
    if t['name'] in ('clear', 'day', 'gold'): disc(s, 14, -6, 5, C('light_warm', 2) if t['name'] == 'gold' else C('foam', 1), halo=C('light_cool', 2) if t['name'] != 'gold' else C('light_warm', 1))
    if t['name'] in ('night', 'dusk'): stars(s, 16, (0, -20, 134, hz - 6), t.get('star', [C('snow', 5)]), seed=5)
    mountains(s, [(20, hz - 14, 24), (110, hz - 18, 30)], hz + 4, t['far2'], shade=t['far'], cap=t.get('cap'), cap_shade=t.get('cap_shade'))
    # the slope: rising up and back from the lens to the ridge; the groove the penguin's slide has cut down it
    slope = ridge_mask(lambda x: hz + 3 + 4 * math.sin(x * 0.03 + 1.0))
    s.fill(slope, t['gnd'][0])
    s.fill(slope & ~ridge_mask(lambda x: hz + 26 + 3 * math.sin(x * 0.05)), t['gnd'][1]) if False else None
    mounds(s, [(18, hz + 20, 30, 6), (116, hz + 18, 28, 5), (8, hz + 44, 26, 8), (128, hz + 46, 28, 8)], t['gnd'][1], lit=t['crest'], shade=t['shade'])
    s.fill(POLY([(108, hz + 4), (111, hz + 4), (86, 54), (80, 50)]), t['shade'])                         # the groove its slide has cut, up the slope
    pc, pb, pk = C(f['body'], f.get('first', 1) + 1), C(f['belly'], 3), C(f['acc'], 3)
    for x in (100, 108, 116): small_penguin(s, x, hz + 4, pc, pb, pk)
    lifted(s, t)
    cr = penguin_creature(f, t)
    s.set(shadow_on(s.img(), 62, 70, 34, 6.0, k=1))
    s.over(cr)
    # the spray: snow thrown out to both sides in two fans, clean lumps and sparkles
    spray = [C('snow', 7), C('snow', 6), C('foam', 1)]
    for sgn in (-1, 1):
        for i, (dx, dy, r) in enumerate(((20, 74, 4.5), (28, 70, 3.6), (35, 66, 2.8), (40, 62, 2.0), (26, 80, 3.0), (36, 76, 2.2), (44, 70, 1.5))):
            s.fill(E(44 + sgn * dx * (1.0 if sgn < 0 else 1.2), dy + (4 if sgn > 0 else 0), r, r * 0.8), spray[i % 2])
    s.set(motes(s.img(), [(44 + sg * dx, dy) for sg in (-1, 1) for (dx, dy) in ((34, 56), (44, 62), (50, 54), (26, 60))], [C('foam', 1), C('light_cool', 2)], 'plus'))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 50) < 16 and abs(p[1] - 58) < 14
    return finish(s, t, kind, seed=23, avoid=av), (50, 58)


# =========================================================================== 32. Winter Elk: bugling on a ridge under the aurora
def elk_creature(f, t):
    """The bull elk on the ridge, 3/4 from the front-right and facing right, bugling: the neck stretched up and forward, the muzzle raised,
    the mouth open, the dark mane under the neck, the great antlers laid back over the shoulders (a brow tine forward, a second above it,
    two tall tines behind, icicles hanging from the beams), the pale rump; four legs, hocks bending back. Far legs a step darker."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    body_r = f['body']; first = f.get('first', 2); lg_r = f.get('legs', body_r)
    hf_r = f['hoof']
    def leg(c, pts, ws, d_, far=False):
        lm = c.mat(lg_r, 3, f.get('legs_first', first)); hm = c.mat(hf_r, 2, f.get('hoof_first'))
        m = c.limbm(pts, ws); c.form(m, lm, amb=amb, dl=d_)
        e = pts[-1]; c.form(c.ellipse(e[0] + 0.5, e[1] + 1.2, ws[-1] * 0.62, 1.6), hm, dl=d_)
        return m
    layers = []
    c = PC(key=key)
    leg(c, [(46, 64), (44, 74), (44, 82), (43, 90)], [7, 4.6, 3.6, 3.4], dl - 0.22)                     # far fore
    leg(c, [(22, 62), (24, 70), (19, 78), (20, 89)], [8, 5, 3.6, 3.4], dl - 0.22)                       # far hind: stifle, hock back, cannon
    # the far antler: behind the head, laid back
    am = c.mat(f['antler'], 3, f.get('antler_s')); tipm = c.mat(f['antler_tip'], 2, max(1, f.get('antler_tip_s', 2) - 1))
    for pts in ([(70, 25), (60, 22), (48, 17), (36, 15)], [(62, 22), (63, 11)], [(52, 19), (49, 8)], [(42, 16), (36, 6)]):
        c.form(c.limbm(pts, [3.2, 2.0]), am, amb=0.3, dl=-0.18)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first')); tf = c.mat(f.get('tuft', f['belly']), 2, f.get('tuft_first'))
    body = c.rell(38, 60, 21, 10.5, -4) | c.ellipse(22, 59, 9.5, 9.5) | c.ellipse(53, 61, 10, 11)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.ellipse(15, 57, 5.5, 7), tf, L, dl + 0.1)                                      # the pale rump patch
    c.paint(body & c.rell(40, 68.5, 16, 3.2, -2), bl, L, dl + 0.06)
    if f.get('spots'):
        sp = c.mat(f['spots'], 2, f.get('spots_first'))
        for (x0, y0) in ((30, 56), (38, 54), (44, 58), (34, 62)): c.paint(body & c.ellipse(x0, y0, 2.4, 1.8), sp, 0.5)
    if f.get('fins'):
        fn = c.mat(f['fins'], 3, f.get('fins_first'))
        for (x0, y0, h0) in ((26, 50, 5), (34, 49, 6), (42, 49.5, 5.5)):
            c.form(c.poly([(x0 - 3.5, y0 + 2.4), (x0 - 1.5, y0 - h0), (x0 + 2.5, y0 + 1.0)]), fn, dl=0.12, sigma=1.1)
    layers.append(layer(c))
    c = PC(key=key)
    leg(c, [(56, 66), (58, 76), (58, 84), (59, 91)], [8, 5, 4, 3.6], dl)                               # near fore
    leg(c, [(28, 63), (31, 71), (26, 80), (27, 91)], [9.5, 6, 4, 3.6], dl)                              # near hind
    layers.append(layer(c))
    # the neck stretched up and forward, the mane under it, the head raised with the mouth open
    c = PC(key=key); bd = c.mat(body_r, 3, first); fc = c.mat(f.get('face', body_r), 3, f.get('face_first'))
    mn = c.mat(f['mane'], 3, f.get('mane_first')); mz = c.mat(f['muzzle'], 3, f.get('muzzle_first'))
    neck = c.poly([(48, 54), (62, 38), (70, 28), (76, 32), (68, 46), (62, 60)])
    mane = c.poly([(56, 64), (60, 54), (68, 44), (74, 34), (74, 42), (70, 52), (64, 62), (60, 70), (57, 68)])
    L = c.shade(neck | mane, amb=amb)
    c.paint(neck, bd, L, dl); c.paint(mane, mn, L, dl - 0.04)
    head = c.rell(74, 25, 8.5, 5.0, -40) | c.rell(80, 19, 5, 3.4, -40)
    c.form(head, fc, amb=amb, dl=dl + 0.04)
    c.paint(head & c.rell(82, 17.5, 3.2, 2.6, -40), mz, 0.5, dl)
    c.paint(c.poly([(81, 21), (86, 17.5), (84, 22.5)]), c.mat('berry', 2, 1), 0.4)                      # the open mouth
    c.form(c.poly([(69, 23), (64, 20), (66, 25)]), fc, amb=amb, dl=dl - 0.06)                          # the ear, out to the side under the antlers
    am = c.mat(f['antler'], 3, f.get('antler_s'))
    for pts in ([(72, 22), (63, 16), (52, 9), (40, 5)], [(65, 15), (68, 4)], [(56, 11), (55, -1)], [(46, 7), (42, -4)]):
        c.form(c.limbm(pts, [3.8, 2.2]), am, amb=0.35, dl=0.04)
    c.form(c.limbm([(70, 20), (75, 12), (79, 9)], [3.0, 2.0]), am, amb=0.35, dl=0.04)                   # the brow tine, forward
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(74, 23), (75, 23)], ec)
    ic = C(f['antler_tip'], f.get('antler_tip_s', 3))                                                    # icicles hanging straight down from the beams
    for (x, y, l) in ((44, 7, 3), (50, 10, 4), (58, 13, 3), (64, 17, 2)): d.line([(x, y), (x, y + l)], ic)
    for (x, y) in ((68, 4), (55, -1), (42, -4), (79, 9)): d.dot(x, y, ic)
    return over_layer(img, d)


def winter_elk(fi, f, base='night'):
    kind = form_kind(f['name']); t = look(FROST, base, kind); hz = 70
    s = Scene(t); sky(s, hz, t['sky'], seed=9)
    if t['name'] == 'night':
        aurora(s, 0, 134, -22, 30, 'leaf_teal', (0, 1, 2), seed=2)
        aurora(s, 0, 134, -22, 24, 'magic_green', (0,), seed=2)
        aurora(s, 56, 134, -22, 6, 'magic_violet', (0,), seed=6)
        stars(s, 26, (0, -20, 134, 60), t['star'], seed=7)
    elif t['name'] == 'dusk': stars(s, 16, (0, -20, 134, 40), t['star'], seed=7)
    disc(s, 112, 22, 5, C('snow', 7) if t['name'] in ('night',) else t.get('sun', C('snow', 7)), halo=PAL.darker(t['sky'][-1][0], -1) if False else None)
    mountains(s, [(70, 46, 30), (112, 40, 32), (134, 52, 20)], hz, t['far2'], shade=t['far'], cap=t.get('cap'), cap_shade=t.get('cap_shade'), seed=4)
    # the frozen valley below, and the Frost Gate small far away: an arch of ice
    s.band(hz, 210, PAL.darker(t['gnd'][0], 1))
    s.fill(ridge_mask(lambda x: hz + 6 + 2 * math.sin(x * 0.05)), t['gnd'][0])
    arch = (E(104, hz + 2, 7, 10) & ~E(104, hz + 3, 4, 7)) & RECT(90, hz - 12, 118, hz + 2)
    s.fill(arch, C('ice', 3) if t['name'] != 'night' else C('ice', 1)); s.fill(arch & RECT(104, hz - 12, 118, hz + 2), C('ice', 2) if t['name'] != 'night' else C('ice', 0))
    # the ridge it stands on: a snow crest across the lower left
    ridge = ridge_mask(lambda x: 90 + 0.06 * max(0, x - 70) ** 1.25 - 2 * math.sin(x * 0.09))
    s.fill(ridge, t['gnd'][1]); s.fill(ridge & ~ridge_mask(lambda x: 92 + 0.06 * max(0, x - 70) ** 1.25 - 2 * math.sin(x * 0.09)), t['crest'])
    lifted(s, t)
    cr = elk_creature(f, t)
    s.set(shadow_on(s.img(), 40, 92, 26, 2.6, k=1))
    s.over(cr)
    # the breath cloud rising from the open mouth
    br = C('snow', 5) if t['name'] in ('night', 'dusk') else C('snow', 7)
    s.fill(E(89, 13, 3, 2.4) | E(92, 8, 4, 3.2) | E(95, 2, 5, 3.6), br)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 74) < 12 and abs(p[1] - 22) < 10
    return finish(s, t, kind, seed=29, avoid=av), (72, 26)


PICS = {'snow_hare': snow_hare, 'frost_lynx': frost_lynx, 'tusk_seal': tusk_seal, 'ice_golem': ice_golem, 'woolly_yak': woolly_yak, 'rime_wisp': rime_wisp, 'snowcap_penguin': snowcap_penguin, 'winter_elk': winter_elk}
