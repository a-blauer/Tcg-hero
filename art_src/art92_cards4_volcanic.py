# 0.92.0 (cards4): Emberfall's card pictures (CARD_ART_BRIEFS.md section F, 41-48). Each species: pic(form_index, f) -> (the tall
# picture, 134 x 224, of that form; the focus point in master coordinates). Ash, smoke and obsidian lit by lava from below; the lava's
# light is the world's (Lighting.KINDS lava #ff7a3a: the palette's fire steps).
import math
import numpy as np
from art92_cards4_kit import *            # noqa: F401,F403
from art92_cards4_scene import *          # noqa: F401,F403
from art92_cards4_look import EMBER, look


def lava_river(s, pts, w, t, glow=True):
    """A river of lava: a bright core in the fire ramp, a darker crusted edge, its glow lighting the ground beside it."""
    lv = t['lava']; m = blank()
    q = PC().curve(pts, 12)
    for i in range(len(q) - 1):
        m |= PC().seg(q[i], q[i + 1], w)
    if glow:
        g = blank()
        for i in range(len(q) - 1): g |= PC().seg(q[i], q[i + 1], w + 6)
        s.steps(g & ~m, 1)
    s.fill(m, lv[1]); core = blank()
    for i in range(len(q) - 1): core |= PC().seg(q[i], q[i + 1], max(1.0, w * 0.45))
    s.fill(core & m, lv[3])
    return m


def spires(s, specs, col, lit=None):
    """The Black Spires: tall obsidian shards [(x, base, height, width, lean)], one flat face each, the left face a step lit."""
    for (x, b, h, w, lean) in specs:
        tip = (x + lean, b - h)
        s.fill(POLY([(x - w / 2.0, b), tip, (x + w / 2.0, b)]), col)
        if lit is not None: s.fill(POLY([(x - w / 2.0, b), tip, (x - w * 0.05, b)]), lit)


def volcano(s, x, base, top, w, col, lit=None, glow=None, plume=None):
    """A volcano on the horizon: a broad cone, its crater glowing, a plume of smoke above it."""
    cone = POLY([(x - w / 2.0, base), (x - w * 0.12, top), (x + w * 0.12, top), (x + w / 2.0, base)])
    s.fill(cone, col)
    if lit is not None: s.fill(cone & POLY([(x - w / 2.0, base), (x - w * 0.12, top), (x - w * 0.02, top), (x - w * 0.18, base)]), lit)
    if glow is not None:
        s.fill(E(x, top, w * 0.12, 1.6), glow[1]); s.line([(x - 1, top + 1), (x - 4, top + 8), (x - 3, top + 14)], glow[0])
    if plume is not None:
        for i, (dx, dy, r) in enumerate(((0, -4, 5), (3, -10, 7), (-2, -17, 8), (4, -25, 10))):
            s.fill(E(x + dx, top + dy, r * 1.2, r * 0.85), plume[i % 2])
    return cone


def smoke(s, specs, cols):
    """Banks of smoke: lobed clouds [(x, y, w, h)], darker below."""
    for i, (x, y, w, h) in enumerate(specs): cloud_bank(s, x, y, w, h, cols[i % len(cols)], lit=cols[(i + 1) % len(cols)], seed=i + 3, flat=False)


def ash_plain(s, hz, t, seed=1):
    """A plain of cooled black lava from the horizon down: bands of basalt, cracks with a faint glow."""
    g = t['gnd']; s.band(hz, 210, g[0])
    s.fill(ridge_mask(lambda x: hz + 10 + 2 * math.sin(x * 0.06 + seed)), g[1])
    s.fill(ridge_mask(lambda x: hz + 28 + 3 * math.sin(x * 0.045 + seed * 2)), g[2])


def ember_back(t, hz, seed=1, spire=True, vol=None):
    s = Scene(t); sky(s, hz, t['sky'], seed=seed)
    if t['name'] in ('night',): stars(s, 12, (0, -20, 134, hz - 20), t['star'], seed=seed + 3, min_d=10)
    smoke(s, [(30, hz - 30, 60, 10), (100, hz - 40, 70, 12)], t['smoke'])
    if vol: volcano(s, vol[0], hz + 1, vol[1], vol[2], t['far2'], lit=t['far'], glow=(t['lava'][2], t['lava'][3]), plume=t['smoke'])
    if spire: spires(s, [(14, hz + 1, 34, 8, -2), (24, hz + 1, 22, 6, 1), (112, hz + 1, 40, 9, 2), (122, hz + 1, 26, 6, -1)], t['far2'], lit=t['far'])
    ash_plain(s, hz + 1, t, seed)
    return s


# =========================================================================== 41. Cinder Imp: crouched on a ledge, flicking a spark at us
def imp_creature(f, t):
    """The imp crouched on the ledge, 3/4 toward us and facing left, cackling: the big head with long pointed ears out to the sides and
    two short horns, big yellow eyes, a wide grin; the pot belly; the near arm out toward us, its fingers flicking the spark; the far
    hand holding a smoking twig; short bent legs with clawed feet; small bat wings folded on its back; the thin tail with its coal tip."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    body_r = f['body']; first = f.get('first', 2); bl_r = f['belly']
    layers = []
    c = PC(key=key); bd = c.mat(body_r, 3, first); wg = c.mat(f['wing'], 3, f.get('wing_first')); fl = c.mat(f.get('flame', 'fire'), 3, f.get('flame_first', 2))
    tail = c.tube([(100, 74), (110, 76), (118, 72), (121, 64)], 3.0, 1.6); c.form(tail, bd, amb=amb, dl=dl - 0.1)
    c.form(c.poly([(121, 64), (117, 60), (121, 52), (125, 60)]), fl, amb=0.6, dl=0.1)                 # the coal of its tail tip
    for (pts, d_) in (([(96, 52), (108, 40), (114, 44), (112, 50), (106, 52), (102, 58)], -0.16), ([(92, 50), (98, 38), (103, 42), (100, 50)], -0.26)):
        c.form(c.poly(pts), wg, amb=amb, dl=dl + d_, sigma=1.4)                                     # the small wings, folded on its back
    c.form(c.limbm([(96, 70), (102, 72), (104, 80)], [6, 5, 4]), bd, amb=amb, dl=dl - 0.2)            # the far leg
    c.form(c.ellipse(106, 81.5, 4, 1.8), bd, amb=amb, dl=dl - 0.2)
    c.form(c.limbm([(98, 58), (104, 64), (106, 68)], [5, 4, 3.6]), bd, amb=amb, dl=dl - 0.18)        # the far arm, down to the twig
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    torso = c.ellipse(90, 64, 12, 12) | c.ellipse(92, 54, 8, 6)
    L = c.shade(torso, amb=amb); c.paint(torso, bd, L, dl); c.paint(torso & c.ellipse(88, 66, 8, 8.5), bl, L, dl + 0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); cl = c.mat(f['claw'], 2, None)
    c.form(c.limbm([(92, 70), (84, 72), (84, 79), (80, 81)], [8, 6, 5, 4.6]), bd, amb=amb, dl=dl)       # the near leg: thigh forward, shin down
    c.form(c.ellipse(78.5, 81.5, 4.6, 2), bd, amb=amb, dl=dl)
    for x0 in (74.5, 77): c.paint(c.poly([(x0, 81), (x0 - 2, 83.5), (x0 + 1, 82.5)]), cl, 0.6)
    c.form(c.limbm([(82, 56), (72, 60), (62, 56), (56, 50)], [6, 5, 4.4, 4]), bd, amb=amb, dl=dl + 0.04)   # the near arm, out to the flick
    hand = c.ellipse(54, 49, 3.6, 3.2)
    c.form(hand, bd, amb=amb, dl=dl + 0.06)
    for (a, b) in (((52, 47), (49, 42)), ((54, 46), (53, 41)), ((51, 50), (47, 49))):
        c.form(c.limbm([a, b], [2.2, 1.6]), bd, amb=amb, dl=dl + 0.06)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); hn = c.mat(f['horn'], 3, f.get('horn_first')); ink = c.mat('ink', 2, 1)
    c.form(c.poly([(96, 36), (106, 30), (118, 24), (110, 34), (100, 42)]), bd, amb=amb, dl=dl)           # the near ear, long and pointed
    c.form(c.poly([(72, 34), (64, 28), (56, 24), (62, 32), (70, 40)]), bd, amb=amb, dl=dl - 0.14)        # the far ear
    head = c.ellipse(84, 40, 15, 13) | c.ellipse(74, 44, 6, 5)
    c.form(head, bd, amb=amb, dl=dl + 0.02)
    for (bx, tx, lean) in ((79, 76, -2), (90, 93, 2)):
        c.form(c.poly([(bx - 2.6, 29), (tx + lean * 0.3, 22), (tx + lean, 17), (bx + 2.6, 28.5)]), hn, amb=0.35, sigma=1.2)
    grin = c.poly([(70, 47), (76, 49), (84, 50), (90, 47), (88, 52), (80, 55), (73, 52)])
    c.paint(grin, ink, 0.4)
    c.paint(grin & c.rect(0, 47, 140, 50.5), c.mat('salt', 2, 2), 0.6)                                  # the teeth of the grin
    if f.get('horns'):
        pass
    layers.append(layer(c))
    c = PC(key=key); tw = c.mat('wood_dark', 2, 1)                                                     # the twig in the far hand
    c.paint(c.limbm([(106, 70), (110, 56), (113, 46)], [2, 1.6, 1.4]), tw, 0.5)
    c.form(c.ellipse(106.5, 68.5, 3.4, 3), c.mat(body_r, 3, first), amb=amb, dl=dl - 0.1)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye']); pupil = C('ink', 0)
    for (ex, ey, w_, h_) in ((76, 36, 4, 5), (87, 36, 5, 6)):
        eye(d, ex, ey, ec, w_, h_, round_=True)
        d.dots([(ex + w_ // 2, ey + 1), (ex + w_ // 2, ey + 2), (ex + w_ // 2, ey + 3)], pupil)
    d.dots([(74, 34), (75, 33), (76, 33), (77, 34)], PAL.darker(C(body_r, first), 2)); d.dots([(86, 33), (87, 32), (88, 32), (89, 32), (90, 33)], PAL.darker(C(body_r, first), 2))
    return over_layer(img, d)


def cinder_imp(fi, f, base='lava'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 60
    s = ember_back(t, hz, seed=2, vol=(70, 30, 56))
    lava_river(s, [(-4, 72), (30, 68), (60, 74), (100, 70), (140, 76)], 3.0, t)
    lava_river(s, [(10, 92), (40, 86), (70, 90)], 4.0, t)
    # the ledge it crouches on: a basalt slab at the lower right, its edge lit by the lava below
    ledge = POLY([(52, 86), (60, 81), (72, 80), (90, 81), (104, 79), (122, 80), (140, 78), (140, 110), (48, 110), (50, 96)])
    s.fill(ledge, t['gnd'][1]); s.fill(ledge & ~grow_down(ledge, 3), t['crest']); s.fill(ledge & POLY([(48, 92), (62, 94), (90, 96), (140, 92), (140, 110), (48, 110)]), t['shade'])
    for (x0, y0, x1, y1) in ((70, 86, 74, 94), (100, 84, 98, 92)): s.line([(x0, y0), (x1, y1)], t['lava'][2])
    lifted(s, t)
    cr = imp_creature(f, t)
    s.set(shadow_on(s.img(), 88, 82, 20, 2.0, k=1))
    s.over(cr)
    # the twig's smoke and the spark: a bright star in the near foreground, a short trail back to the fingers
    sm = t['smoke']; s.fill(E(114, 42, 2.4, 2) | E(116, 37, 3, 2.4) | E(114, 31, 3.4, 2.6), sm[1])
    s.fill(E(113.5, 45.5, 1.6, 1.4), t['lava'][3])
    sp = C('fire', 5); s.line([(47, 42), (42, 42), (37, 44)], C('fire', 3))
    light_pool(s, 32, 46, 9, 8, k=1, rings=2)
    s.fill(E(32, 46, 2.6, 2.6), C('fire', 4)); s.fill(E(32, 46, 1.2, 1.2), sp)
    for dx, dy in ((0, -5), (0, 5), (-5, 0), (5, 0)): s.line([(32, 46), (32 + dx, 46 + dy)], C('fire', 4))
    s.set(motes(s.img(), [(26, 40), (38, 52), (24, 50)], [C('fire', 4), C('fire', 3)], 'dot'))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 84) < 16 and abs(p[1] - 40) < 14
    return finish(s, t, kind, seed=31, avoid=av), (82, 42)


# =========================================================================== 42. Magma Slime: oozing down a basalt step, very pleased
def slime_creature(f, t):
    """The slime seen from above and in front, sitting on the upper step with its front pouring over the edge down to a puddle: one body
    (it lengthens as it pours, it does not grow), crust plates on its crown with glowing cracks between, the little spike of flame
    rooted in its top, the face on the front turned up to us: two dark eyes set wide and a pleased smile."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    c = PC(key=key); bd = c.mat(f['body'], 3, f.get('first')); cr = c.mat(f['crust'], 2, f.get('crust_first'))
    gl = c.mat(f['glow'], 3, f.get('glow_first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    dome = c.ellipse(72, 44, 26, 18)
    pour = c.ellipse(54, 62, 15, 11) | c.ellipse(46, 74, 13, 7) | c.poly([(40, 56), (68, 56), (60, 76), (34, 78)])
    body = dome | pour
    L = c.shade(body, amb=amb + 0.12) + 0.08
    c.paint(body, bd, L, dl + 0.04)
    c.paint(body & (c.ellipse(78, 60, 18, 3.4) | c.ellipse(46, 80, 11, 2.4)), bl, 0.45, dl)                 # the darker cooling skin underneath
    for (x0, y0, rx, ry) in ((62, 33, 8, 5), (76, 29, 9, 5.5), (88, 35, 7, 5), (93, 43, 4.6, 3.6), (54, 40, 4, 3)):
        pm = c.ellipse(x0, y0, rx, ry) & dome; c.paint(pm, cr, c.shade(pm, amb=0.3), 0.0)                  # the crust plates
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, f.get('spikes_first'))
        c.form(c.poly([(72, 26), (75, 12), (78, 26)]), sp, amb=0.55, dl=0.15, sigma=1.0)
    img = creature([layer(c)], rim=t['rim'])
    d = PC(key=key); gc = C(f['glow'], min(4, nsteps(f['glow']) - 1))
    for pts in ([(62, 38), (68, 36), (72, 34)], [(70, 25), (72, 32)], [(82, 34), (86, 40), (90, 39)], [(58, 35), (57, 39)], [(84, 27), (82, 32)], [(50, 62), (46, 70)]): d.line(pts, gc)
    ec = C(*f['eye'])
    for ex in (65, 82): d.dots([(ex, 44), (ex + 1, 44), (ex, 45), (ex + 1, 45), (ex, 46), (ex + 1, 46)], ec)
    d.dots([(69, 50), (70, 51), (71, 51.5), (72, 51.5), (73, 51.5), (74, 51.5), (75, 51), (76, 50)], ec)    # the pleased smile
    return over_layer(img, d)


def magma_slime(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 8
    s = Scene(t); sky(s, hz, t['sky'], seed=4)
    smoke(s, [(30, hz - 6, 60, 8), (110, hz - 4, 50, 7)], t['smoke'])
    spires(s, [(16, hz + 2, 14, 5, 0), (120, hz + 2, 18, 6, 1)], t['far2'], lit=t['far'])
    g = t['gnd']; s.band(hz + 1, 210, g[0])
    # the basalt steps: the upper step at the back, its edge running across the picture, the step's face, the lower step in front
    upper = ridge_mask(lambda x: hz + 1) & ~ridge_mask(lambda x: 52 + 0.10 * x + 1.5 * math.sin(x * 0.12))
    s.fill(upper, g[1])
    face = ridge_mask(lambda x: 52 + 0.10 * x + 1.5 * math.sin(x * 0.12)) & ~ridge_mask(lambda x: 64 + 0.10 * x + 1.5 * math.sin(x * 0.12 + 1))
    s.fill(face, t['shade'])
    s.fill(face & RECT(0, 40, 140, 120) & ~grow_down(face, 2), g[2])
    for (x0, y0, x1, y1) in ((10, 30, 40, 26), (90, 22, 124, 28), (100, 40, 128, 44), (20, 18, 34, 12), (16, 80, 40, 88), (86, 84, 120, 80)):
        s.line([(x0, y0), ((x0 + x1) / 2.0, (y0 + y1) / 2.0 - 2), (x1, y1)], g[2])                       # ropes of cooled lava
    # the hissing puddle at the foot of the step, under the slime's front
    s.fill(E(40, 82, 18, 5), C('water', 2)); s.fill(E(36, 81, 11, 2.4), C('water', 3))
    lifted(s, t)
    light_pool(s, 70, 52, 40, 26, k=1, rings=2)                                                          # its own glow on the basalt
    cr = slime_creature(f, t)
    s.over(cr)
    stc = [C('clay', 3), C('skin_2', 2)] if t['name'] != 'gold' else [C('skin_1', 3), C('fur_cream', 3)]
    for i, (x, y, r) in enumerate(((26, 76, 4), (22, 68, 5), (28, 60, 4), (20, 53, 3.4), (30, 82, 3))):
        s.fill(E(x, y, r * 1.2, r), stc[i % 2])                                                         # steam, rising from where it meets the water
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 70) < 16 and abs(p[1] - 44) < 12
    return finish(s, t, kind, seed=37, avoid=av), (70, 46)


# =========================================================================== 43. Ash Hound: full-stretch gallop, leaving a trail of embers
def hound_creature(f, t):
    """The sighthound in the flying phase of its gallop, 3/4 toward us, running to the right: forelegs reaching out in front, hind legs
    stretched out behind, no foot on the ground; deep chest, tucked waist, long neck, long narrow head turned a little to us, the ears
    laid back, glowing stripes across the flank, short glowing knobs on the spine, the thin tail with the flame on its tip."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    body_r = f['body']; first = f.get('first', 2); bl_r = f['belly']; sock = f.get('socks')
    def leg(c, pts, ws, d_):
        m = c.limbm(pts, ws); c.form(m, c.mat(body_r, 3, first), amb=amb, dl=d_)
        if sock: c.form(m & c.ellipse(pts[-1][0], pts[-1][1], 7, 5), c.mat(sock, 2, f.get('socks_first')), dl=d_)
        return m
    layers = []
    c = PC(key=key)
    leg(c, [(80, 54), (89, 53), (98, 50), (104, 51)], [5, 3.6, 3, 2.8], dl - 0.22)                    # far fore, reaching
    leg(c, [(46, 46), (37, 49), (27, 50), (20, 48)], [6, 4, 3, 2.8], dl - 0.22)                       # far hind, stretched back
    fl = c.mat(f.get('flame', 'fire'), 3, f.get('flame_first', 2)); bd = c.mat(body_r, 3, first)
    tl = c.tube([(40, 42), (30, 44), (20, 46), (12, 42)], 3.2, 1.6); c.form(tl, bd, amb=amb, dl=dl - 0.1)
    c.paint(flame_mask(9, 44, 11, 6, -6), fl, 0.75); c.paint(flame_mask(9, 43, 6, 3, -3), fl, 1.0)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    body = c.ellipse(78, 50, 12, 11) | c.rell(62, 46, 14, 7, -4) | c.ellipse(46, 45, 10, 8.5)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.ellipse(78, 58, 9, 4), bl, L, dl + 0.1)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, f.get('spikes_first'))
        for (x0, y0) in ((50, 36.5), (57, 38), (64, 38.5), (71, 38.5), (78, 38.5)):
            c.form(c.poly([(x0 - 2.2, y0 + 2), (x0, y0 - 3.4), (x0 + 2.2, y0 + 2)]), sp, amb=0.55, dl=0.1, sigma=1.0)
    layers.append(layer(c))
    c = PC(key=key)
    leg(c, [(84, 56), (92, 60), (101, 61), (110, 61)], [6, 4.2, 3.4, 3.2], dl)                        # near fore, reaching out low
    leg(c, [(48, 50), (40, 56), (31, 58), (22, 57)], [7.5, 4.6, 3.4, 3.2], dl)                         # near hind, stretched back
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    neck = c.poly([(80, 41), (93, 32), (99, 33), (94, 41), (87, 50)])
    c.form(neck, bd, amb=amb, dl=dl)
    for (pts, d_) in (([(96, 31), (94, 22), (100, 28)], -0.16), ([(100, 30), (100, 20.5), (105, 28)], 0.0)):
        c.form(c.poly(pts), bd, amb=amb, dl=dl + d_)                                                    # the two ears, pricked and laid back
    head = c.ellipse(102, 33, 6.4, 5.0) | c.rell(110.5, 36.5, 6.6, 2.8, 14)
    c.form(head, bd, amb=amb, dl=dl + 0.04)
    c.paint(head & c.rell(108, 39, 6, 1.6, 14), bl, 0.5, dl)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(100, 28), (98, 21), (103, 27)]), hn, sigma=1.0)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(103, 31), (104, 31), (105, 31.6)], ec); d.dot(116, 37, C('ink', 1)); d.dot(116.6, 37.4, C('ink', 1))
    if f.get('stripes'):
        sc = C(f['stripes'], f.get('stripes_first', 2) + (1 if f.get('stripes_glow') else 0))
        for (x0, y0) in ((52, 40), (60, 41), (68, 41), (76, 41)): d.line([(x0, y0), (x0 - 1, y0 + 5), (x0 - 3, y0 + 9)], sc)
    return over_layer(img, d)


def ash_hound(fi, f, base='lava'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 68
    s = ember_back(t, hz, seed=5, vol=(96, 40, 50))
    for pts in ([(-4, 80), (20, 78), (40, 84), (64, 80)], [(70, 96), (100, 90), (140, 94)], [(84, 74), (110, 72), (140, 76)]):
        s.line(pts, t['lava'][2])                                                                       # glowing fissures in the black lava
    lifted(s, t)
    # the ember trail it leaves: embers on the ground and in the air back to the left edge, the ground lit under them
    s.steps(POLY([(-4, 84), (60, 82), (60, 90), (-4, 92)]), 1)
    cr = hound_creature(f, t)
    s.set(shadow_on(s.img(), 66, 84, 34, 2.4, k=1))
    s.over(cr)
    av = lambda p: abs(p[0] - 104) < 14 and abs(p[1] - 33) < 10
    em = [C('fire', 4), C('fire', 3), C('fire', 5)]
    s.set(motes(s.img(), [(6 + i * 7 + (i % 3) * 2, 70 + (i * 5) % 14) for i in range(9)], em, 'diag'))
    s.set(motes(s.img(), [(4 + i * 6, 86 + (i * 3) % 6) for i in range(9)], em, 'dot'))
    calm_bottom(s, 114, 1)
    return finish(s, t, kind, seed=41, avoid=av), (104, 34)


# =========================================================================== 44. Ember Salamander: waking in a cooling lava pool, yawning
def sala_creature(f, t):
    """The salamander climbing out of the pool toward the lower left, 3/4 toward us: the broad flat head wider than its neck, yawning
    wide (the inside pale, no teeth), the eyes bulging on top; a long low smooth body with dark blotches; four short legs sprawled out
    to the sides, elbows and knees bent, toes spread; the tail in an S behind, its tip alight. Far legs a step darker."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    body_r = f['body']; first = f.get('first', 2); bl_r = f['belly']
    def leg(c, pts, ws, d_, toes):
        bd = c.mat(body_r, 3, first); m = c.limbm(pts, ws); c.form(m, bd, amb=amb, dl=d_)
        e = pts[-1]
        for (dx, dy) in toes: c.form(c.limbm([e, (e[0] + dx, e[1] + dy)], [2.4, 1.6]), bd, amb=amb, dl=d_)
        return m
    layers = []
    c = PC(key=key)
    leg(c, [(60, 58), (66, 54), (68, 60)], [6, 4.6, 4], dl - 0.22, ((-2, 3), (1, 3.4), (3, 2)))          # far fore, on the rim
    leg(c, [(96, 54), (104, 50), (106, 56)], [6, 4.6, 4], dl - 0.22, ((-1, 3), (2, 3), (4, 1)))         # far hind
    bd = c.mat(body_r, 3, first); fl = c.mat(f.get('flame', 'fire'), 3, f.get('flame_first', 2))
    tl = c.tube([(96, 58), (110, 62), (120, 56), (124, 46), (130, 42)], 10, 3.2); c.form(tl, bd, amb=amb, dl=dl - 0.04)
    c.paint(flame_mask(131, 42, 10, 6, 2), fl, 0.75); c.paint(flame_mask(131, 41, 5, 3, 1), fl, 1.0)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    body = c.tube([(40, 64), (56, 62), (74, 60), (92, 58)], 17, 14)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.tube([(42, 70), (60, 68), (78, 66), (92, 64)], 6, 5), bl, L, dl + 0.1)
    for key_ in ('spots', 'stripes'):
        if f.get(key_):
            sp = c.mat(f[key_], 2, f.get(key_ + '_first'))
            for (x0, y0, rx, ry) in ((52, 56, 4, 2.6), (64, 54, 3.6, 2.4), (76, 53, 4.2, 2.6), (88, 52, 3.4, 2.2), (70, 59, 2.6, 1.8)):
                c.paint(body & c.ellipse(x0, y0, rx, ry), sp, 0.5)
    if f.get('fins'):
        fn = c.mat(f['fins'], 3, f.get('fins_first'))
        for (x0, y0, h0) in ((56, 54.5, 5), (66, 53, 6), (76, 52.5, 5.5), (86, 52, 4.5)):
            c.form(c.poly([(x0 - 3.5, y0 + 2.4), (x0 - 1.5, y0 - h0), (x0 + 2.5, y0 + 1.0)]), fn, dl=0.12, sigma=1.1)
    layers.append(layer(c))
    c = PC(key=key)
    leg(c, [(46, 68), (38, 72), (34, 80)], [7, 5.4, 4.6], dl, ((-3, 2), (-1, 3.6), (2, 3.2)))            # near fore, sprawled out, on the rim
    leg(c, [(88, 64), (84, 72), (78, 76)], [7.5, 5.4, 4.6], dl, ((-3, 1), (-2, 3), (1, 3.4)))           # near hind
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    jaw = c.poly([(38, 64), (24, 66), (12, 64), (14, 69), (26, 72), (40, 70)])
    c.form(jaw, bd, amb=amb, dl=dl - 0.04)
    mouth = c.poly([(14, 63), (24, 58), (38, 60), (38, 66), (26, 67), (15, 65)])
    c.paint(mouth, c.mat('berry', 2, 1), 0.4)
    c.paint(mouth & c.poly([(18, 65), (28, 62), (37, 63), (36, 66), (26, 66.5)]), c.mat('cloth_pink', 3, 2), 0.6)       # the pale inside of the yawn
    head = c.poly([(40, 60), (30, 52), (18, 50), (10, 54), (12, 60), (24, 58), (38, 61)]) | c.ellipse(34, 52, 9, 7)
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl + 0.04)
    for ex in (28, 38): c.form(c.ellipse(ex, 47, 4.2, 3.6), bd, amb=amb, dl=dl + 0.08)                  # the eyes bulging on top
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(31, 45), (31, 38), (34, 45)]) | c.poly([(41, 45), (43, 38), (44, 46)]), hn, sigma=1.0)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(26, 46), (27, 46), (26, 47), (27, 47)], ec); d.dots([(37, 46), (38, 46), (37, 47), (38, 47)], ec)
    d.dot(26, 46, C('petal_white', 3)); d.dot(37, 46, C('petal_white', 3))
    d.dots([(12, 55), (16, 54)], PAL.darker(C(body_r, first), 2))                                       # the nostrils
    return over_layer(img, d)


def ember_salamander(fi, f, base='night'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 34
    s = ember_back(t, hz, seed=7, spire=True)
    # obsidian rocks round the pool, the crusted pool itself: plates of cooled crust with the lava glowing in the cracks between
    for (pts, k_) in (([(0, 50), (10, 40), (22, 44), (26, 56), (0, 62)], 1), ([(112, 34), (126, 26), (138, 30), (138, 48), (118, 46)], 0)):
        s.fill(POLY(pts), C('obsidian', 2 + k_)); s.fill(POLY(pts) & ~grow_down(POLY(pts), 2), C('obsidian', 4))
    pool = E(92, 66, 52, 16)
    light_pool(s, 92, 66, 70, 26, k=1, rings=2)
    s.fill(pool, C('basalt', 1))
    for (x, y, rx, ry) in ((52, 66, 9, 3.4), (66, 61, 10, 3.6), (80, 70, 12, 4), (98, 62, 12, 4), (104, 74, 11, 3.4), (120, 66, 11, 3.6), (132, 74, 8, 3), (88, 78, 8, 2.4), (116, 56, 8, 2.6)):
        s.fill(E(x, y, rx, ry) & pool, C('fire', 2)); s.fill(E(x, y + 0.4, rx * 0.55, ry * 0.45) & pool, C('fire', 3))    # lava welling between the crust plates
    s.fill(pool & ~E(92, 66, 50, 14.6), C('basalt', 3))
    lifted(s, t)
    cr = sala_creature(f, t)
    s.over(cr)
    # glowing drips running off its back and dripping into the pool
    dc = [C('fire', 4), C('fire', 5)]
    for (x, y, l) in ((64, 66, 3), (72, 64, 4), (80, 63, 3), (90, 62, 4), (98, 63, 2)): s.line([(x, y), (x, y + l)], dc[0]); s.px(x, y + l + 1, dc[1])
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 28) < 16 and abs(p[1] - 56) < 12
    return finish(s, t, kind, seed=43, avoid=av), (30, 56)


# =========================================================================== 46. Soot Bat: hovering right in front of us, the great eye staring
def soot_bat(fi, f, base='smoke'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 92
    s = Scene(t); sky(s, hz, t['sky'], seed=3)
    sun = C('fire', 3) if t['name'] != 'night' else C('fire', 2)
    disc(s, 96, 18, 11, sun, halo=PAL.lighter(t['sky'][1][0], 1))
    smoke(s, [(20, 30, 70, 12), (110, 46, 60, 10), (60, 70, 120, 12)], t['smoke'])
    spires(s, [(10, hz + 1, 30, 8, -1), (124, hz + 1, 36, 9, 1)], t['far2'], lit=t['far'])
    ash_plain(s, hz + 1, t, 2)
    lifted(s, t)
    key = t['key']; dl = t['dl']; amb = t['amb']
    cx, cy = 67, 52
    c = PC(key=key); wg = c.mat(f['wing'], 3, f.get('wing_first')); bd = c.mat(f['body'], 3, f.get('first'))
    for sgn in (-1, 1):                                                                               # the wings, raised, crossing the top corners
        sh = (cx + sgn * 16, cy - 10); wr = (cx + sgn * 44, cy - 46); tipo = (cx + sgn * 70, cy - 56)
        memb = c.poly([sh, wr, tipo, (cx + sgn * 64, cy - 34), (cx + sgn * 56, cy - 28), (cx + sgn * 50, cy - 14), (cx + sgn * 40, cy - 12), (cx + sgn * 30, cy + 2), (cx + sgn * 20, cy + 4)])
        c.form(memb, wg, amb=amb, dl=dl - 0.04, sigma=3)
        for fpt in ((cx + sgn * 64, cy - 34), (cx + sgn * 50, cy - 14), (cx + sgn * 30, cy + 2)):
            c.form(c.limbm([wr, fpt], [2.2, 1.4]), bd, amb=amb, dl=dl)
        c.form(c.limbm([sh, wr, tipo], [5, 3, 2]), bd, amb=amb, dl=dl)
    tl = c.tube([(cx, cy + 22), (cx + 2, cy + 30), (cx - 1, cy + 38)], 2.6, 1.6); c.form(tl, bd, amb=amb, dl=dl - 0.1)
    c.form(c.poly([(cx - 1, cy + 37), (cx - 5, cy + 41), (cx - 1, cy + 45), (cx + 3, cy + 41)]), bd, amb=amb, dl=dl - 0.1)
    l1 = layer(c)
    c = PC(key=key); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); hn = c.mat(f.get('horn', f['body']), 3, f.get('horn_first'))
    for sgn in (-1, 1):
        c.form(c.poly([(cx + sgn * 8, cy - 18), (cx + sgn * 18, cy - 34), (cx + sgn * 20, cy - 14)]), hn, amb=amb, dl=dl)   # the two pointed ears
        c.form(c.limbm([(cx + sgn * 6, cy + 20), (cx + sgn * 7, cy + 26)], [4, 3.4]), bd, amb=amb, dl=dl - 0.1)        # the two feet, tucked
    body = c.ellipse(cx, cy, 22, 22)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.poly([(cx - 18, cy + 8), (cx - 10, cy + 14), (cx - 4, cy + 12), (cx, cy + 18), (cx + 4, cy + 12), (cx + 10, cy + 14), (cx + 18, cy + 8), (cx + 12, cy + 22), (cx - 12, cy + 22)]), bl, L, dl + 0.1)   # the pale ruff
    sclera = c.ellipse(cx, cy - 1, 14, 12.5)
    c.paint(sclera, c.mat('salt', 3, 2), c.shade(sclera, amb=0.5) + 0.1)
    iris = c.ellipse(cx, cy, 9, 9)
    c.paint(iris, c.mat(f['acc'], 3, f.get('acc_first')), c.shade(iris, amb=0.4))
    c.paint(c.ellipse(cx, cy, 1.6, 7.5), c.mat('ink', 2, 0), 0.0)                                       # the pupil, a slit
    l2 = layer(c)
    cr = creature([l1, l2], rim=dict(dx=0.0, dy=1.0, col='fire', up=1))
    d = PC(key=key); d.dots([(cx - 4, cy - 5), (cx - 3, cy - 5), (cx - 4, cy - 4)], C('petal_white', 4))
    lid = PAL.darker(C(f['body'], f.get('first', 1)), 1)
    d.line([(cx - 15, cy - 7), (cx - 8, cy - 13), (cx, cy - 14), (cx + 8, cy - 13), (cx + 15, cy - 7)], lid)
    cr = over_layer(cr, d)
    s.over(cr)
    s.set(motes(s.img(), scatter_pts(0, -20, 134, 200, 16, 22, 5, lambda p: abs(p[0] - cx) < 16 and abs(p[1] - cy) < 14), [C('ash', 6), C('ash', 7)], 'big'))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - cx) < 16 and abs(p[1] - cy) < 14
    return finish(s, t, kind, seed=47, avoid=av), (cx, cy)


# =========================================================================== 47. Furnace Beetle: shoving a lump of glowing slag uphill
def beetle_creature(f, t):
    """The rhinoceros beetle facing right up the slope, 3/4 toward us: the domed wing-cases shut, the fire showing in a glowing line down
    their seam and round their rim; the shield of the thorax with its short horn; the small head under it with the long horn curving up
    to a forked tip, set against the slag; two short antennae; six legs from the thorax, three a side, braced (the far three darker)."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); lg_r = f.get('leg', bd_r)
    def leg(c, pts, d_):
        lm = c.mat(lg_r, 3, f.get('leg_first')); m = c.limbm(pts, [4, 3.2, 2.6, 2.2]); c.form(m, lm, amb=amb, dl=d_); return m
    layers = []
    c = PC(key=key)
    for pts in ([(80, 64), (88, 62), (96, 66), (100, 70)], [(72, 64), (78, 60), (84, 64), (88, 70)], [(62, 64), (56, 60), (50, 64), (46, 70)]):
        leg(c, pts, dl - 0.24)                                                                          # the far three
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); gl = c.mat(f['glow'], 3, f.get('glow_first'))
    dome = c.ellipse(48, 56, 28, 18) & ~c.rect(0, 71, 140, 120)
    c.form(dome, bd, amb=amb, dl=dl + 0.04, depth=1.2)
    rim = dome & ~c.ellipse(48, 55, 26.5, 16.2)
    c.paint(rim & c.rect(0, 56, 140, 80), gl, 0.75)                                                    # the fire showing round the rim
    layers.append(layer(c))
    c = PC(key=key); sh = c.mat(f['shield'], 3, f.get('shield_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    shield = c.ellipse(76, 54, 13, 12)
    c.form(c.poly([(74, 46), (82, 30), (86, 30), (82, 46)]), hn, amb=0.35, dl=0.04, sigma=1.6)          # the short thorax horn
    c.form(shield, sh, amb=amb, dl=dl + 0.02)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    c.form(c.ellipse(88, 62, 7, 6), bd, amb=amb, dl=dl)                                                   # the head, under the shield
    horn = c.tube([(92, 60), (100, 54), (104, 46), (104, 38)], 6, 2.6)
    c.form(horn, hn, amb=0.35, dl=0.06)
    c.form(c.limbm([(104, 40), (108, 34)], [2.4, 1.6]) | c.limbm([(104, 40), (101, 33)], [2.4, 1.6]), hn, amb=0.35, dl=0.06)   # the fork
    layers.append(layer(c))
    c = PC(key=key)
    for pts in ([(82, 66), (88, 72), (92, 78), (96, 82)], [(72, 68), (70, 74), (64, 78), (60, 82)], [(62, 68), (52, 72), (44, 76), (36, 80)]):
        leg(c, pts, dl)                                                                                 # the near three, braced
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); gc = C(f['glow'], min(nsteps(f['glow']) - 1, f.get('glow_first', 2) + 2))
    d.line([(68, 44), (56, 40), (42, 40), (28, 44), (22, 50)], gc)                                       # the glowing seam between the wing-cases
    d.line([(89, 58), (94, 50), (97, 47)], C(lg_r, 1)); d.line([(87, 58), (89, 50), (90, 46)], C(lg_r, 1))   # two short antennae
    d.dots([(91, 62), (92, 62)], C(*f['eye']))
    return over_layer(img, d)


def furnace_beetle(fi, f, base='night'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 52
    s = ember_back(t, hz, seed=9, vol=(28, 20, 50))
    # the ash slope rising to the right; steaming vents in it
    slope = ridge_mask(lambda x: 90 - 0.18 * x + 1.5 * math.sin(x * 0.1))
    s.fill(slope, t['gnd'][1]); s.fill(slope & ~ridge_mask(lambda x: 92 - 0.18 * x + 1.5 * math.sin(x * 0.1)), t['crest'])
    s.fill(slope & ridge_mask(lambda x: 100 - 0.12 * x), t['shade'])
    for (x, y) in ((18, 84), (124, 70)):
        s.fill(E(x, y, 4, 1.4), t['lava'][2])
        for i, (dx, dy, r) in enumerate(((0, -4, 2.4), (1, -9, 3), (-1, -15, 3.4))): s.fill(E(x + dx, y + dy, r * 1.2, r), t['smoke'][i % 2])
    lifted(s, t)
    # the slag: a glowing lump against the horn, lighting the beetle and the slope
    light_pool(s, 112, 62, 34, 22, k=1, rings=2)
    cr = beetle_creature(f, t)
    s.set(shadow_on(s.img(), 66, 80, 34, 3, k=1))
    s.over(cr)
    lump = E(114, 58, 10, 9) | E(108, 64, 6, 5)
    s.fill(lump, C('fire', 2)); s.fill(lump & E(116, 55, 6, 5), C('fire', 3)); s.fill(E(117, 54, 2.4, 2), C('fire', 4))
    for (x, y) in ((110, 50), (120, 52), (112, 66)): s.line([(x, y), (x + 3, y - 1)], C('basalt', 2))  # its crust
    s.set(motes(s.img(), [(104, 36), (100, 32), (108, 30), (96, 38), (112, 40), (106, 26)], [C('fire', 5), C('fire', 4)], 'diag'))   # sparks scraping off
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 86) < 14 and abs(p[1] - 56) < 12
    return finish(s, t, kind, seed=53, avoid=av), (88, 58)


# =========================================================================== 45. Lava Golem: hauling itself over the crater rim toward us
def rock_pts(x, y, rx, ry, seed, n=7, ang=0.0):
    """An irregular boulder outline: n corners round (x, y), each at a slightly different radius (a hard, faceted rock, not a ball)."""
    rng = np.random.RandomState(seed); pts = []
    for i in range(n):
        a = ang + 2 * math.pi * i / n + rng.uniform(-0.25, 0.25); k = rng.uniform(0.82, 1.08)
        pts.append((x + math.cos(a) * rx * k, y + math.sin(a) * ry * k))
    return pts


def lgolem_creature(f, t):
    """The golem coming over the rim at us, seen from below: its heaped torso of faceted basalt boulders, molten rock glowing in every
    seam between them; the small boulder head with two glowing eyes and a glowing crack of a mouth; the slag horns on its shoulders;
    the near arm (three boulders and a fist bigger than its head) gripping the rim; the far arm raised high; one knee coming over."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 2); sm_r = f.get('seams', 'fire'); cr_r = f.get('crest', 'obsidian')
    LIT = (-0.7, -0.6, 0.5); FR = (0.1, 0.0, 1.0); DK = (0.7, 0.5, 0.4)
    def boulder(c, mat, x, y, rx, ry, seed, d_=0.0):
        pts = rock_pts(x, y, rx, ry, seed); m = c.poly(pts)
        c.plane(m, mat, FR, amb=amb, dl=dl + d_)
        c.plane(m & c.poly([(x - rx * 1.2, y - ry * 1.2), (x + rx * 0.5, y - ry * 1.2), (x + rx * 0.1, y - ry * 0.1), (x - rx * 1.2, y + ry * 0.3)]), mat, LIT, amb=amb, dl=dl + d_)
        c.plane(m & c.poly([(x + rx * 0.3, y + ry * 1.3), (x + rx * 1.3, y + ry * 1.3), (x + rx * 1.3, y - ry * 0.2), (x + rx * 0.5, y + ry * 0.2)]), mat, DK, amb=amb, dl=dl + d_)
        return m
    layers = []
    c = PC(key=key); bd = c.mat(bd_r, 3, first); cr = c.mat(cr_r, 3, f.get('crest_first'))
    for (bx, by, tx, ty, w) in ((38, 32, 28, 12, 7), (90, 30, 86, 10, 6), (46, 30, 42, 16, 5)):
        c.shard(cr, (bx, by), (tx, ty), w, amb=0.35)                                                   # the slag horns on the shoulders
    for i, (x, y, rx, ry) in enumerate(((100, 22, 7.5, 8.5), (106, 9, 7, 7), (108, -6, 10, 9))):        # the far arm raised, its fist at the top
        boulder(c, bd, x, y, rx, ry, 30 + i, -0.12)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); gl = c.mat(sm_r, 3, max(1, f.get('seams_s', 3) - 1))
    c.paint(c.ellipse(66, 50, 22, 18), gl, 0.9)                                                          # the molten heart, seen only in the seams
    for i, (x, y, rx, ry, d_) in enumerate(((52, 43, 13, 11, 0.04), (79, 41, 13, 11, -0.02), (58, 60, 12, 10, 0.0), (79, 59, 12, 10, -0.06),
                                            (66, 31, 11, 8, 0.06), (66, 50, 7, 6, 0.0))):
        boulder(c, bd, x, y, rx, ry, i + 1, d_)
    for i, (x, y, rx, ry) in enumerate(((39, 37, 12, 11), (92, 35, 11, 11))): boulder(c, bd, x, y, rx, ry, 10 + i, 0.0)   # the shoulders
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first)
    boulder(c, bd, 92, 64, 10, 7.5, 20, -0.04)                                                          # one knee over the rim
    for i, (x, y, rx, ry) in enumerate(((33, 50, 8.5, 9), (30, 63, 8.5, 8.5))): boulder(c, bd, x, y, rx, ry, 21 + i, 0.02)   # the near arm
    boulder(c, bd, 30, 76, 14, 9, 23, 0.06)                                                               # its fist on the rim
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first)
    boulder(c, bd, 66, 22, 9, 8, 24, 0.08)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.shard(hn, (60, 17), (56, 9), 4); c.shard(hn, (72, 17), (76, 9), 4)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.3)
    d = PC(key=key); ec = C(*f['eye']); sc = C(sm_r, f.get('seams_s', 3))
    d.dots([(61, 21), (62, 21), (61, 22), (62, 22)], ec); d.dots([(70, 21), (71, 21), (70, 22), (71, 22)], ec)
    d.line([(61, 26), (64, 27), (68, 26.5), (71, 27)], sc)                                               # the glowing crack of a mouth
    for pts in ([(20, 82), (28, 81), (38, 82)], [(84, 70), (92, 71), (100, 69)], [(100, 14), (104, 15)], [(104, 1), (110, 2)]): d.line(pts, sc)
    return over_layer(img, d)


def lava_golem(fi, f, base='eruption'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 58
    s = Scene(t); sky(s, hz, t['sky'], seed=5)
    volcano(s, 74, hz + 1, 30, 110, t['far2'], lit=t['far'], glow=(t['lava'][2], t['lava'][3]))
    # the eruption: a plume of smoke and fire over the far cone, glowing rocks in it far behind the golem
    for i, (dx, dy, r) in enumerate(((0, -4, 10), (-6, -14, 12), (8, -18, 13), (0, -30, 16), (-14, -36, 12), (16, -40, 12))):
        s.fill(E(74 + dx, 30 + dy, r * 1.3, r), t['smoke'][i % 2])
    s.fill(E(74, 26, 8, 6), t['lava'][2]); s.fill(E(74, 26, 4, 3), t['lava'][3])
    for (x, y) in ((50, -8), (96, -14), (84, -20), (60, -18)): s.fill(E(x, y, 1.6, 1.6), t['lava'][3])
    # the crater rim across the picture and the slope below it that we look up from; magma rivulets running down toward us
    rim = ridge_mask(lambda x: 74 + 2 * math.sin(x * 0.08))
    s.fill(rim, t['gnd'][1]); s.fill(rim & ~ridge_mask(lambda x: 76 + 2 * math.sin(x * 0.08)), t['crest'])
    s.fill(rim & ridge_mask(lambda x: 92 + 2 * math.sin(x * 0.05)), t['gnd'][0])
    lifted(s, t)
    cr = lgolem_creature(f, t)
    s.over(cr)
    for (pts, w) in (([(26, 82), (24, 92), (20, 104)], 2.4), ([(88, 74), (92, 86), (90, 98), (94, 110)], 2.8), ([(56, 76), (54, 90), (58, 106)], 2.0)):
        lava_river(s, pts, w, t, glow=True)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 66) < 14 and abs(p[1] - 24) < 10
    return finish(s, t, kind, seed=59, avoid=av), (66, 26)


# =========================================================================== 48. Ember Drake: perched on an obsidian spire, breathing flame
def drake_creature(f, t):
    """The young dragon perched on the spire's top, 3/4 toward us and facing left: all four feet gripping the rock (hind feet on the top,
    forefeet on its front edge), the neck arched forward and down, the wedge head with two back-swept horns, the mouth open on a short
    burst of flame; the two wings half open, rooted at the shoulders above and behind the forelegs (an arm to a wrist, three finger bones
    trailing back, the membrane between); spines from neck to tail; the tail hanging down the spire to its spade. Far limbs darker."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); bl_r = f['belly']; wg_r = f['wing']; wa_r = f.get('wing_arm', bd_r)
    sp_r = f.get('spikes', 'fur_cream'); cl_r = f.get('claw', 'fur_cream')
    def wing(c, sh, wr, fingers, d_):
        wm = c.mat(wg_r, 3, f.get('wing_first')); am = c.mat(wa_r, 3, f.get('wing_arm_first'))
        end = (sh[0] + 6, sh[1] + 10); chain = list(fingers) + [end]; pts = [sh, wr, chain[0]]
        for a_, b_ in zip(chain[:-1], chain[1:]):                                                      # the trailing edge scalloped between the finger tips
            mx, my = (a_[0] + b_[0]) / 2.0, (a_[1] + b_[1]) / 2.0; pts += [(mx + (wr[0] - mx) * 0.22, my + (wr[1] - my) * 0.22), b_]
        c.form(c.poly(pts), wm, amb=amb, dl=d_ - 0.04, sigma=3)
        for fp in fingers: c.form(c.limbm([wr, fp], [2.2, 1.2]), am, amb=amb, dl=d_)
        c.form(c.limbm([sh, ((sh[0] + wr[0]) / 2.0, (sh[1] + wr[1]) / 2.0 - 3), wr], [4.6, 3.4, 2.6]), am, amb=amb, dl=d_)
    layers = []
    c = PC(key=key)
    wing(c, (88, 42), (104, 10), [(124, 4), (130, 20), (124, 36)], dl - 0.2)                          # the far wing, behind
    bd = c.mat(bd_r, 3, first)
    c.form(c.limbm([(80, 60), (76, 68), (78, 74)], [5, 4, 3.4]), bd, amb=amb, dl=dl - 0.22)            # the far foreleg
    c.form(c.limbm([(100, 66), (104, 72), (100, 76)], [7, 5, 4]), bd, amb=amb, dl=dl - 0.22)          # the far hind leg
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); sp = c.mat(sp_r, 3, f.get('spikes_first'))
    tail = c.tube([(104, 68), (112, 74), (114, 86), (108, 98), (112, 106)], 7, 2.6); c.form(tail, bd, amb=amb, dl=dl - 0.06)
    c.form(c.poly([(112, 104), (108, 110), (112, 116), (117, 110)]), bd, amb=amb, dl=dl - 0.06)        # the spade
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(bl_r, 3, f.get('belly_first')); sp = c.mat(sp_r, 3, f.get('spikes_first'))
    for (x0, y0, h0) in ((78, 40, 5), (86, 38, 6), (94, 40, 6), (102, 46, 5), (108, 54, 4)):          # the spines along the back
        c.form(c.poly([(x0 - 2.6, y0 + 2), (x0 + 1, y0 - h0), (x0 + 2.6, y0 + 1.6)]), sp, amb=0.4, sigma=1.0)
    body = c.rell(92, 56, 16, 12, 30) | c.ellipse(80, 54, 10, 10)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.rell(80, 60, 6, 9, 20), bl, L, dl + 0.1)
    if f.get('saddle'): c.paint(body & c.rell(94, 48, 10, 4, 30), c.mat(f['saddle'], 2, f.get('saddle_first')), L, dl)
    if f.get('moss'): c.form(body & (c.ellipse(90, 46, 8, 3.4) | c.ellipse(100, 52, 6, 3)), c.mat(f['moss'], 3, f.get('moss_first')), sigma=1.4)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); cl = c.mat(cl_r, 2, None)
    c.form(c.limbm([(96, 60), (90, 68), (96, 74), (94, 77)], [9, 6, 4.6, 4]), bd, amb=amb, dl=dl)       # the near hind leg, crouched on the top
    c.form(c.limbm([(80, 60), (70, 66), (68, 74)], [6, 4.6, 4]), bd, amb=amb, dl=dl)                     # the near foreleg, gripping the edge
    for (x, y) in ((66, 76), (69, 77), (92, 78), (95, 78)): c.paint(c.poly([(x, y - 1.5), (x - 1.6, y + 2), (x + 1, y + 1)]), cl, 0.6)
    layers.append(layer(c))
    c = PC(key=key)
    wing(c, (84, 44), (98, 18), [(116, 0), (124, 16), (114, 32)], dl)                                  # the near wing, half open
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(bl_r, 3, f.get('belly_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    neck = c.tube([(80, 50), (74, 38), (64, 32), (56, 34)], 10, 7)
    L = c.shade(neck, amb=amb); c.paint(neck, bd, L, dl); c.paint(neck & c.tube([(82, 56), (76, 44), (66, 38), (58, 40)], 4, 3), bl, L, dl + 0.1)
    for (pts, d_) in (([(56, 30), (60, 22), (66, 16)], -0.14), ([(52, 30), (54, 21), (58, 14)], 0.0)):
        c.form(c.tube(pts, 3.4, 1.4), hn, amb=0.35, dl=d_)                                              # two horns, swept back
    head = c.poly([(60, 30), (52, 29), (40, 34), (38, 38), (48, 38), (58, 40)])
    c.form(head, bd, amb=amb, dl=dl + 0.04)
    jaw = c.poly([(56, 40), (46, 42), (38, 44), (40, 46), (50, 46), (58, 42)])
    c.form(jaw, bd, amb=amb, dl=dl - 0.04)
    c.paint(c.poly([(40, 38.6), (52, 38.6), (56, 40), (46, 42), (39, 43)]), c.mat(f.get('maw', 'fire'), 2, 2), 0.7)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(51, 32), (52, 32), (53, 32.6)], ec); d.dots([(45, 33)], C('ink', 1))
    d.dots([(42, 39), (46, 39), (50, 39)], C('salt', 4))                                                 # a few teeth
    return over_layer(img, d)


def ember_drake(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind); hz = 70
    s = Scene(t); sky(s, hz, t['sky'], seed=7)
    smoke(s, [(30, 10, 70, 10), (100, 0, 60, 9)], t['smoke'])
    volcano(s, 34, hz + 1, 36, 80, t['far2'], lit=t['far'], glow=(t['lava'][2], t['lava'][3]), plume=t['smoke'])
    spires(s, [(8, hz + 1, 30, 8, -1), (62, hz + 1, 24, 7, 1), (124, hz + 1, 40, 10, 0)], t['far2'], lit=t['far'])
    s.band(hz + 1, 210, t['gnd'][0])
    lava_river(s, [(-4, 84), (30, 78), (60, 86), (90, 80), (140, 88)], 3.4, t)
    # the spire it perches on: a tall obsidian shard from the bottom edge, its top a flat ledge
    sp = POLY([(80, 76), (108, 76), (114, 110), (74, 110)])
    s.fill(sp, C('obsidian', 1)); s.fill(sp & POLY([(80, 76), (92, 76), (86, 110), (74, 110)]), C('obsidian', 3)); s.fill(RECT(80, 76, 108, 78), C('obsidian', 4))
    lifted(s, t)
    cr = drake_creature(f, t)
    s.over(cr)
    # the flame: a short burst from the mouth across to the left edge, the key light on the face and chest
    fl = f.get('flame', 'fire'); fr = nsteps(fl)
    s.fill(POLY([(40, 40), (24, 34), (6, 30), (-4, 34), (-4, 50), (8, 52), (24, 46)]), C(fl, max(1, fr - 4)))
    s.fill(POLY([(40, 40.5), (26, 37), (10, 36), (0, 40), (6, 46), (24, 44)]), C(fl, max(1, fr - 3)))
    s.fill(POLY([(40, 41), (28, 39.5), (16, 40), (26, 42.5)]), C(fl, fr - 2))
    s.set(motes(s.img(), [(4, 26), (12, 54), (20, 30), (2, 44), (30, 32)], [C(fl, fr - 2), C(fl, fr - 3)], 'dot'))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 52) < 12 and abs(p[1] - 34) < 10
    return finish(s, t, kind, seed=61, avoid=av), (50, 36)


PICS = {'cinder_imp': cinder_imp, 'magma_slime': magma_slime, 'ash_hound': ash_hound, 'ember_salamander': ember_salamander, 'soot_bat': soot_bat, 'furnace_beetle': furnace_beetle, 'lava_golem': lava_golem, 'ember_drake': ember_drake}
