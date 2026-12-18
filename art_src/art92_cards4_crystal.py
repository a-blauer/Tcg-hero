# 0.92.0 (cards4): Glimmer Highlands' card pictures (CARD_ART_BRIEFS.md section F, 49-56). Each species: pic(form_index, f) -> (the
# tall picture, 134 x 224, of that form; the focus point in master coordinates). Lilac dusks, star fields and crystal light; a crystal's
# light is the world's (Lighting.KINDS crystal #9ad8ff: the palette's crystal_blue steps), the mine's lamps warm.
import math
import numpy as np
from art92_cards4_kit import *            # noqa: F401,F403
from art92_cards4_scene import *          # noqa: F401,F403
from art92_cards4_look import GLIM, look


def crystals(s, specs, ramp, steps_=(1, 2, 3)):
    """A cluster of crystals painted flat: [(base x, base y, tip x, tip y, width)], each two faces (the one toward the light a step up)
    and a pale edge on its lit side."""
    lo, mid, hi = (C(ramp, k) for k in steps_)
    for (bx, by, tx, ty, w) in specs:
        dx, dy = tx - bx, ty - by; L = max(0.01, math.hypot(dx, dy)); nx, ny = -dy / L, dx / L
        l0 = (bx + nx * w / 2.0, by + ny * w / 2.0); r0 = (bx - nx * w / 2.0, by - ny * w / 2.0); m = (bx + dx * 0.75, by + dy * 0.75)
        s.fill(POLY([l0, (m[0] + nx * w * 0.42, m[1] + ny * w * 0.42), (tx, ty), (m[0] - nx * w * 0.42, m[1] - ny * w * 0.42), r0]), lo)
        s.fill(POLY([l0 if nx < 0 else r0, (m[0] + (nx if nx < 0 else -nx) * w * 0.42, m[1] + (ny if nx < 0 else -ny) * w * 0.42), (tx, ty), (bx + dx * 0.1, by + dy * 0.1)]), mid)
        s.line([(bx + dx * 0.15, by + dy * 0.15), (tx, ty)], hi)


def highland_back(t, hz, seed=1, moon=None, peaks=True, cluster=True):
    """Glimmer Highlands' far land: the sky (stars at night), a moon, far cliffs and crystal spires, the plateau."""
    s = Scene(t); sky(s, hz, t['sky'], seed=seed)
    if t['name'] in ('night', 'dusk', 'cave'): stars(s, 30 if t['name'] == 'night' else 14, (0, -20, 134, hz - 8), t.get('star', [C('salt', 4)]), seed=seed + 2, min_d=8)
    if t['name'] in ('day',): cloud_bank(s, 30, 10, 50, 8, t['cloud'][0], lit=t['cloud'][1], seed=seed); cloud_bank(s, 110, 0, 40, 6, t['cloud'][0], lit=t['cloud'][1], seed=seed + 1)
    if moon and t.get('moon') is not None: disc(s, moon[0], moon[1], moon[2], t['moon'], halo=t['moon_halo'])
    if peaks:
        mountains(s, [(12, hz - 22, 22), (46, hz - 12, 18), (100, hz - 26, 26), (130, hz - 14, 16)], hz + 1, t['far'], shade=PAL.darker(t['far'], 1) if t['name'] != 'night' else None)
    if cluster:
        g = t['glow']; crystals(s, [(70, hz + 1, 68, hz - 14, 4), (74, hz + 1, 77, hz - 9, 3), (66, hz + 1, 63, hz - 8, 3)], g, (1, 2, 3))
    s.band(hz + 1, 210, t['gnd'][0])
    return s


# =========================================================================== 49. Shard Lizard: basking on a crystal outcrop under the moon
def lizard_creature(f, t):
    """The lizard lying along the top of the outcrop, its head at the upper left raised to the moon, chin up: a lean violet body, pale
    underneath, four legs splayed out to the sides with elbows and knees bent and long toes gripping the crystal, ONE row of shards along
    the spine (tallest over the shoulders, leaning back), glowing; the whip tail longer than the body, tapering away to the lower right."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); bl_r = f['belly']; cr_r = f.get('crystals', 'crystal_blue')
    def leg(c, pts, ws, d_, toes):
        bd = c.mat(bd_r, 3, first); m = c.limbm(pts, ws); c.form(m, bd, amb=amb, dl=d_)
        e = pts[-1]
        for (dx, dy) in toes: c.form(c.limbm([e, (e[0] + dx, e[1] + dy)], [1.8, 1.2]), bd, amb=amb, dl=d_)
    layers = []
    c = PC(key=key)
    leg(c, [(52, 48), (60, 44), (62, 50)], [4, 3.2, 2.8], dl - 0.22, ((-1, 3), (1.5, 3), (3, 1.5)))       # far fore
    leg(c, [(80, 56), (88, 52), (90, 58)], [4.6, 3.4, 2.8], dl - 0.22, ((-1, 3), (1.5, 3), (3, 1.5)))     # far hind
    bd = c.mat(bd_r, 3, first)
    c.form(c.tube([(84, 62), (98, 68), (112, 70), (124, 76), (132, 84)], 7, 1.6), bd, amb=amb, dl=dl - 0.06)   # the whip tail
    layers.append(layer(c))
    c = PC(key=key); cr = c.mat(cr_r, 3, f.get('crystals_first'))
    for (bx, by, tx, ty, w) in ((50, 42, 46, 28, 5), (57, 45, 54, 30, 5.4), (64, 48, 62, 35, 5), (71, 51, 70, 40, 4.4), (78, 54, 78, 45, 3.8), (85, 58, 86, 51, 3)):
        c.shard(cr, (bx, by), (tx, ty), w, amb=0.45, dl=0.12)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    body = c.tube([(44, 46), (56, 50), (70, 54), (86, 60)], 13, 10)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.tube([(46, 52), (58, 56), (72, 59), (86, 64)], 5, 3.4), bl, L, dl + 0.1)
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 2, f.get('stripes_first'))
        for x0 in (56, 64, 72, 80): c.paint(body & c.rell(x0, 52 + (x0 - 56) * 0.3, 1.6, 5, 20), sm, 0.5)
    layers.append(layer(c))
    c = PC(key=key)
    leg(c, [(48, 52), (42, 58), (40, 64)], [5, 3.6, 3], dl, ((-3, 1), (-1.5, 3), (1, 3)))                 # near fore, splayed
    leg(c, [(82, 64), (76, 70), (72, 74)], [5.6, 4, 3], dl, ((-3, 1), (-1.5, 3), (1, 3)))                 # near hind
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(bl_r, 2, f.get('belly_first'))
    head = c.poly([(46, 44), (40, 36), (32, 28), (26, 24), (28, 30), (34, 40), (42, 48)]) | c.rell(38, 38, 8, 5.4, -50)
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl + 0.04)
    c.paint(head & c.poly([(28, 30), (34, 40), (42, 48), (44, 44), (36, 38)]), bl, L, dl + 0.12)          # the pale chin, raised
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(42, 34), (46, 28), (44, 36)]), hn, sigma=1.0)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(36, 34), (37, 34), (37, 35)], ec); d.dot(36, 34, C('petal_white', 3)); d.dot(28, 26, C('ink', 1))
    return over_layer(img, d)


def shard_lizard(fi, f, base='night'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind); hz = 66
    s = highland_back(t, hz, seed=3, moon=(34, 6, 22), cluster=False)
    crystals(s, [(100, hz + 1, 98, hz - 20, 6), (106, hz + 1, 110, hz - 12, 4), (20, hz + 1, 18, hz - 10, 4)], t['glow'], (1, 2, 3))
    # the outcrop: a mass of rock and crystal under the lizard, its top running down to the lower right
    rock_ = POLY([(-4, 60), (20, 50), (40, 52), (60, 58), (90, 66), (120, 74), (140, 80), (140, 110), (-4, 110)])
    s.fill(rock_, t['gnd'][1]); s.fill(rock_ & ~grow_down(rock_, 3), t['crest']); s.fill(rock_ & ridge_mask(lambda x: 92 - 0.05 * x), t['shade'])
    crystals(s, [(10, 70, 4, 54, 6), (16, 72, 18, 60, 4), (120, 92, 128, 74, 5), (112, 94, 110, 82, 3.4)], t['glow'], (1, 2, 3))
    lifted(s, t)
    light_pool(s, 66, 46, 30, 18, k=1, rings=2)                                                         # the glow of its shards
    cr = lizard_creature(f, t)
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 36) < 12 and abs(p[1] - 34) < 10
    return finish(s, t, kind, seed=67, avoid=av), (38, 36)


# =========================================================================== 50. Prism Moth: wings spread in a sunbeam, scattering rainbows
def moth_creature(f, t, cx=60, cy=50):
    """The moth head-on and symmetric, wings spread wide: the plump furry body, two feathery antennae in a V, the big dark eyes, six thin
    legs tucked under the thorax; four wings rooted on top of the thorax (big forewings with an eye-spot near each tip, smaller hindwings
    under them), mirrored."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; wg_r = f['wing']; sp_r = f['spot']; lg_r = f['leg']
    c = PC(key=key); wg = c.mat(wg_r, 3, f.get('wing_first')); sp = c.mat(sp_r, 3, f.get('spot_first'))
    for sgn in (-1, 1):
        hw = c.poly([(cx + sgn * 6, cy + 4), (cx + sgn * 26, cy + 8), (cx + sgn * 34, cy + 20), (cx + sgn * 26, cy + 32), (cx + sgn * 12, cy + 26), (cx + sgn * 5, cy + 12)])
        c.form(hw, wg, amb=amb, dl=dl - 0.12, sigma=3)
    l1 = layer(c)
    c = PC(key=key); wg = c.mat(wg_r, 3, f.get('wing_first')); sp = c.mat(sp_r, 3, f.get('spot_first'))
    for sgn in (-1, 1):
        fw = c.poly([(cx + sgn * 5, cy - 2), (cx + sgn * 20, cy - 18), (cx + sgn * 40, cy - 26), (cx + sgn * 50, cy - 20), (cx + sgn * 46, cy - 4), (cx + sgn * 32, cy + 8),
                     (cx + sgn * 14, cy + 8)])
        c.form(fw, wg, amb=amb, dl=dl, sigma=4)
        c.paint(fw & c.ellipse(cx + sgn * 38, cy - 13, 6, 5), sp, 0.45)                                 # the eye-spot near each tip
        c.paint(fw & c.ellipse(cx + sgn * 38, cy - 13, 2.6, 2.2), sp, 0.9)
        c.paint(fw & c.poly([(cx + sgn * 12, cy + 2), (cx + sgn * 30, cy - 12), (cx + sgn * 31, cy - 10), (cx + sgn * 14, cy + 4)]), wg, 0.35)   # a vein
    l2 = layer(c)
    c = PC(key=key); bd = c.mat(bd_r, 3, f.get('first')); lg = c.mat(lg_r, 2, f.get('leg_first'))
    for sgn in (-1, 1):
        for i, (dx, dy) in enumerate(((4, 4), (5, 7), (4, 10))):
            c.paint(c.limbm([(cx + sgn * 2, cy + dy - 2), (cx + sgn * (dx + 2), cy + dy), (cx + sgn * (dx + 1), cy + dy + 3)], [1.4, 1.2, 1.0]), lg, 0.5)
    body = c.ellipse(cx, cy + 2, 7, 9) | c.ellipse(cx, cy + 14, 5, 7)
    c.form(body, bd, amb=amb + 0.1, dl=dl + 0.04, sigma=2.4)
    head = c.ellipse(cx, cy - 7, 6, 5)
    c.form(head, bd, amb=amb + 0.1, dl=dl + 0.06)
    l3 = layer(c)
    img = creature([l1, l2, l3], rim=t['rim'])
    d = PC(key=key); ac = C(lg_r, max(1, f.get('leg_first', 1)))
    for sgn in (-1, 1):
        d.line([(cx + sgn * 2, cy - 11), (cx + sgn * 8, cy - 20), (cx + sgn * 12, cy - 26)], ac)
        for k_ in range(3): d.line([(cx + sgn * (4 + k_ * 2.6), cy - 14 - k_ * 3.6), (cx + sgn * (6 + k_ * 2.6), cy - 13 - k_ * 3.6)], ac)   # the feathery barbs
        d.dots([(cx + sgn * 3 - (1 if sgn < 0 else 0), cy - 8), (cx + sgn * 3 - (1 if sgn < 0 else 0), cy - 7)], C(*f['eye']))
    return over_layer(img, d)


def prism_moth(fi, f, base='day'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind); hz = 74
    s = highland_back(t, hz, seed=5, moon=None)
    # the cave mouth framing the picture: dark crystal rock on both sides and overhead, the sunbeam pouring in from the top left
    cave = C('ground_crystal', 1) if t['name'] != 'gold' else C('cloth_purple', 2)
    rimc = C('ground_crystal', 2) if t['name'] != 'gold' else C('cloth_purple', 3)
    arch = ~(E(64, 58, 62, 68) | RECT(10, 58, 120, 210))
    s.fill(arch, cave); s.fill(arch & grow(E(64, 58, 62, 68), 2) & ~E(64, 58, 62, 68), rimc)
    crystals(s, [(6, 96, 14, 70, 6), (14, 100, 24, 82, 4), (126, 96, 120, 72, 6), (118, 100, 112, 84, 4), (30, -2, 36, 14, 4), (100, -2, 94, 12, 4)], t['glow'], (1, 2, 3))
    s.fill(ridge_mask(lambda x: 92 + 2 * math.sin(x * 0.07)), cave)
    lifted(s, t)
    shaft(s, 30, 30, 62, 50, -22, 110, k=1)
    # the rainbow it scatters: a fan of coloured rays to the right of the moth, from its wings
    bands = ['petal_red', 'cloth_orange', 'petal_yellow', 'magic_green', 'petal_blue', 'petal_violet']
    for i, rmp in enumerate(bands):
        a0 = -0.35 + i * 0.11; a1 = a0 + 0.1
        m = POLY([(96, 40), (96 + 60 * math.cos(a0), 40 + 60 * math.sin(a0)), (96 + 60 * math.cos(a1), 40 + 60 * math.sin(a1))])
        s.set(to_ramp(s.img(), m & ~(arch), rmp, shift=1))
    cr = moth_creature(f, t, 56, 48)
    s.over(cr)
    s.set(motes(s.img(), scatter_pts(20, 0, 100, 90, 14, 12, 3, lambda p: abs(p[0] - 56) < 52 and abs(p[1] - 46) < 30), [C('magic_gold', 4), C('salt', 4)], 'dot'))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 56) < 52 and abs(p[1] - 46) < 30
    return finish(s, t, kind, seed=71, avoid=av), (56, 42)


# =========================================================================== 53. Glimmer Wisp: floating right up to us, peering
def glimmer_wisp(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind); hz = 64
    s = highland_back(t, hz, seed=7, moon=(110, 4, 6))
    # the trail far off at the left, and a traveler's lantern on it, tiny
    s.fill(POLY([(0, 84), (10, 76), (24, 70), (34, hz + 2), (38, hz + 2), (30, 72), (18, 80), (8, 92), (0, 96)]), t['gnd'][1])
    s.fill(RECT(22, 58, 23, 66), C('iron', 1)); s.fill(E(22.5, 60, 1.4, 1.6), C('light_warm', 2)); light_pool(s, 22.5, 60, 6, 5, k=1, rings=2)
    crystals(s, [(4, 100, 10, 84, 5), (12, 102, 16, 90, 3), (60, 96, 56, 82, 4)], t['glow'], (1, 2, 3))
    lifted(s, t)
    cx, cy = 80, 46; key = t['key']
    light_pool(s, cx, cy, 50, 40, k=1, rings=3)
    c = PC(key=key); tl = c.mat(f['tail'], 3, f.get('tail_first'))
    for pts, w0 in (([(cx - 8, cy + 2), (cx - 24, cy + 6), (cx - 40, cy + 2), (cx - 56, cy - 6)], 10), ([(cx - 6, cy + 8), (cx - 20, cy + 16), (cx - 34, cy + 16), (cx - 46, cy + 10)], 6)):
        c.form(c.tube(pts, w0, 1.4), tl, amb=0.5, sigma=2)                                              # the two ribbons of its comet tail, streaming behind
    l1 = layer(c)
    c = PC(key=key); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first'))
    ang = math.radians(-18)                                                                             # tilted to one side, curious
    for i in range(8):
        a = ang + i * math.pi / 4; L_ = 30 if i % 2 == 0 else 17; w_ = 12 if i % 2 == 0 else 6
        tip = (cx + math.cos(a) * L_, cy + math.sin(a) * L_); n_ = (-math.sin(a), math.cos(a))
        mid = (cx + math.cos(a) * L_ * 0.45, cy + math.sin(a) * L_ * 0.45)
        ray_l = c.poly([(cx, cy), (mid[0] + n_[0] * w_ / 2, mid[1] + n_[1] * w_ / 2), tip])            # a faceted point: two faces, one lit
        ray_r = c.poly([(cx, cy), (mid[0] - n_[0] * w_ / 2, mid[1] - n_[1] * w_ / 2), tip])
        lit_l = (n_[0] * -0.55 + n_[1] * -0.7) > 0
        c.paint(ray_l, bd, (0.85 if lit_l else 0.5) if i % 2 == 0 else 0.6); c.paint(ray_r, bd, (0.5 if lit_l else 0.85) if i % 2 == 0 else 0.6)
    core = c.ellipse(cx, cy, 14, 13)
    c.paint(core, bl, c.shade(core, amb=0.6) + 0.1)
    l2 = layer(c)
    cr = creature([l1, l2], rim=None)
    d = PC(key=key); ec = C(*f['eye'])
    for (ex, ey) in ((cx - 7, cy - 4), (cx + 3, cy - 6)):
        eye(d, ex, ey, ec, 4, 5, glint=C('petal_white', 4))
    d.dots([(cx - 3, cy + 5), (cx - 2, cy + 6), (cx - 1, cy + 6), (cx, cy + 5.6), (cx + 1, cy + 5)], ec)     # a small smile
    d.dots([(cx - 9, cy + 2), (cx - 8, cy + 2), (cx + 6, cy), (cx + 7, cy)], C('cloth_pink', 3))            # rosy cheeks
    cr = over_layer(cr, d)
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - cx) < 30 and abs(p[1] - cy) < 30
    return finish(s, t, kind, seed=73, avoid=av), (cx - 2, cy)


# =========================================================================== 51. Crystal Golem: down on one knee, raising a wall of light
def cgolem_creature(f, t):
    """0.92.1: the golem striding toward us, 3/4 and facing left (the kneeling pose read as a heap of shards): a dark rock body in big
    planes, long six-sided crystals grown out of its back and shoulders, two thick legs, the far one behind, the near arm swinging forward
    with a fist of rock studded with crystals, the far arm back with its own crystal fist, a short crystal head with two white eyes."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 2); cr_r = f.get('crest', 'crystal_pink'); ac_r = f.get('acc', cr_r)
    LIT = (-0.7, -0.6, 0.5); FR = (0.1, 0.0, 1.0); SIDE = (0.7, -0.1, 0.6)
    layers = []
    c = PC(key=key); cr = c.mat(cr_r, 3, f.get('crest_first'))
    for (bx, by, tx, ty, w) in ((100, 34, 110, 4, 9), (92, 30, 94, 6, 7), (84, 32, 76, 10, 6), (106, 42, 120, 24, 6)):
        c.shard(cr, (bx, by), (tx, ty), w, amb=0.45, dl=0.08)                                          # the crystals of its back and shoulders
    bd = c.mat(bd_r, 3, first)
    c.plane(c.poly([(100, 36), (110, 38), (112, 54), (102, 56)]), bd, SIDE, amb=amb, dl=dl - 0.18)     # the far arm, back: upper arm
    c.plane(c.poly([(103, 54), (112, 53), (114, 68), (104, 70)]), bd, SIDE, amb=amb, dl=dl - 0.2)      # and forearm
    c.plane(c.poly([(102, 68), (115, 67), (116, 78), (103, 79)]), bd, FR, amb=amb, dl=dl - 0.2)        # its fist
    c.shard(cr, (110, 72), (120, 66), 4, amb=0.4, dl=-0.1)
    c.plane(c.poly([(92, 62), (104, 62), (105, 75), (93, 76)]), bd, SIDE, amb=amb, dl=dl - 0.18)       # the far leg: thigh, shin, foot
    c.plane(c.poly([(94, 74), (105, 74), (107, 87), (95, 87)]), bd, SIDE, amb=amb, dl=dl - 0.2)
    c.plane(c.poly([(93, 85), (109, 85), (111, 90), (91, 90)]), bd, FR, amb=amb, dl=dl - 0.2)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first)
    torso = c.poly([(72, 30), (102, 28), (108, 44), (104, 64), (80, 66), (70, 48)])
    c.plane(torso, bd, FR, amb=amb, dl=dl)
    c.plane(torso & c.poly([(72, 30), (102, 28), (98, 40), (80, 44), (70, 48)]), bd, LIT, amb=amb, dl=dl + 0.05)
    c.plane(torso & c.poly([(98, 40), (108, 44), (104, 64), (96, 60)]), bd, SIDE, amb=amb, dl=dl - 0.08)
    if f.get('acc'): c.paint(c.ellipse(88, 48, 3, 3), c.mat(ac_r, 2, f.get('acc_first')), 0.85)       # the heart crystal glowing in its chest
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first)
    c.plane(c.poly([(74, 60), (89, 62), (89, 76), (74, 76)]), bd, FR, amb=amb, dl=dl - 0.02)            # the near leg, striding forward
    c.plane(c.poly([(72, 74), (88, 74), (88, 87), (72, 87)]), bd, LIT, amb=amb, dl=dl + 0.02)
    c.plane(c.poly([(64, 85), (88, 85), (90, 90), (62, 90)]), bd, FR, amb=amb, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); cr = c.mat(cr_r, 3, f.get('crest_first'))
    c.plane(c.poly([(62, 34), (76, 32), (78, 50), (66, 52)]), bd, LIT, amb=amb, dl=dl + 0.04)            # the near arm, swinging forward
    c.plane(c.poly([(60, 48), (74, 48), (72, 64), (56, 64)]), bd, FR, amb=amb, dl=dl)
    fist = c.poly([(50, 62), (72, 62), (73, 77), (51, 78)])                                               # the fist: a block of rock
    c.plane(fist, bd, FR, amb=amb, dl=dl + 0.02); c.plane(fist & c.poly([(50, 62), (72, 62), (70, 66), (50, 67)]), bd, LIT, amb=amb, dl=dl + 0.08)
    for (bx, by, tx, ty, w) in ((54, 64, 46, 54, 4), (62, 62, 60, 50, 5), (70, 63, 74, 53, 4)):
        c.shard(cr, (bx, by), (tx, ty), w, amb=0.45, dl=0.06)                                          # crystals grown through its knuckles
    hd = c.poly([(78, 16), (88, 12), (95, 16), (95, 30), (78, 32)])
    c.shard(cr, (87, 16), (85, 4), 7, amb=0.45, dl=0.06)
    c.plane(hd, cr, FR, amb=amb, dl=dl + 0.06); c.plane(hd & c.poly([(78, 16), (88, 12), (88, 32), (78, 32)]), cr, LIT, amb=amb, dl=dl + 0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.shard(hn, (80, 15), (76, 6), 3); c.shard(hn, (93, 14), (97, 6), 3)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.25)
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(82, 22), (83, 22), (82, 23), (83, 23)], ec); d.dots([(89, 21), (90, 21), (89, 22), (90, 22)], ec)
    return over_layer(img, d)


def crystal_golem(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind); hz = 70
    s = highland_back(t, hz, seed=9, moon=(16, -4, 5), cluster=False)
    # the Heartshard far behind: a great crystal standing on the plateau's edge
    crystals(s, [(56, hz + 1, 58, hz - 42, 14), (48, hz + 1, 44, hz - 20, 7), (66, hz + 1, 70, hz - 24, 8)], 'crystal_pink' if t['name'] != 'night' else 'crystal_violet', (1, 2, 3))
    s.fill(ridge_mask(lambda x: 86 + 2 * math.sin(x * 0.06)), t['gnd'][1])
    crystals(s, [(124, 96, 130, 80, 5), (8, 100, 4, 88, 4)], t['glow'], (1, 2, 3))
    lifted(s, t)
    crystals(s, [(20, 92, 14, 62, 7), (30, 92, 34, 70, 5), (12, 94, 6, 76, 4)], 'crystal_pink' if t['name'] != 'night' else 'crystal_violet', (1, 2, 3))      # 0.92.1: a cluster at the left, where the wall of light was
    cr = cgolem_creature(f, t)
    s.set(shadow_on(s.img(), 84, 90, 32, 2.6, k=1))
    s.over(cr)
    light_pool(s, 62, 78, 16, 8, k=1, rings=2)                                                          # the glow of its crystal fist
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 86) < 12 and abs(p[1] - 24) < 12
    return finish(s, t, kind, seed=79, avoid=av), (86, 24)


# =========================================================================== 52. Geode Crab: scuttling across the mine floor, claw raised
def crab_creature(f, t, cx=58, cy=58):
    """The crab face on, as crabs walk: the wide stone shell broken open on top round a cluster of glowing crystals, two eyes on short
    stalks at the front edge, the claws (the one on the right bigger, raised high in a threat), eight walking legs, four a side,
    jointed and spread clear of each other, the tips on the floor."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 2)
    layers = []
    lf = min(nsteps(f['leg']) - 3, f.get('leg_first', 1) + 1)
    for j in (3, 2, 1, 0):                                                                              # back pair first: each pair its own layer, so a line parts them
        c = PC(key=key); lg = c.mat(f['leg'], 3, lf)
        for sgn in (-1, 1):
            root = (cx + sgn * (20 - j * 1.0), cy + 2 + j * 3)
            knee = (cx + sgn * (29 + j * 4.5), cy - 6 + j * 6)
            foot = (cx + sgn * (32 + j * 6.5), 82 + j * 1.6)
            c.form(c.limbm([root, knee, foot], [6, 4.6, 2.6]), lg, amb=amb, dl=dl + 0.06 - j * 0.07, sigma=1.4)
        layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first')); cr = c.mat(f['crystal'], 3, f.get('crystal_first'))
    shell = c.ellipse(cx, cy, 28, 15) | c.ellipse(cx, cy + 6, 22, 11)
    L = c.shade(shell, amb=amb); c.paint(shell, bd, L, dl)
    c.paint(shell & c.ellipse(cx, cy + 13, 18, 4), bl, L, dl + 0.06)
    c.paint(shell & c.ellipse(cx, cy - 6, 14, 6), bd, 0.2)                                              # the broken-open hollow
    for (bx, by, tx, ty, w) in ((cx - 7, cy - 4, cx - 12, cy - 22, 6), (cx, cy - 4, cx + 1, cy - 28, 7), (cx + 7, cy - 4, cx + 13, cy - 20, 6), (cx - 2, cy - 3, cx - 5, cy - 16, 4)):
        c.shard(cr, (bx, by), (tx, ty), w, amb=0.5, dl=0.1)
    for sgn in (-1, 1):
        c.form(c.limbm([(cx + sgn * 5, cy + 2), (cx + sgn * 6, cy - 4)], [2.6, 2.4]), bd, amb=amb, dl=dl + 0.04)   # the eye stalks
        c.form(c.ellipse(cx + sgn * 6, cy - 5.5, 2.4, 2.4), bd, amb=amb, dl=dl + 0.1)
    layers.append(layer(c))
    c = PC(key=key); cw = c.mat(f['claw'], 3, f.get('claw_first'))
    # the small claw (left) held low; the big claw (right) raised high, open
    c.form(c.limbm([(cx - 22, cy + 4), (cx - 32, cy + 8), (cx - 34, cy + 14)], [5, 4.4, 4]), cw, amb=amb, dl=dl, sigma=1.6)
    c.form(c.ellipse(cx - 35, cy + 18, 6, 5), cw, amb=amb, dl=dl)
    c.form(c.poly([(cx - 39, cy + 20), (cx - 44, cy + 26), (cx - 38, cy + 24)]) | c.poly([(cx - 33, cy + 22), (cx - 34, cy + 28), (cx - 31, cy + 23)]), cw, amb=amb, dl=dl)
    c.form(c.limbm([(cx + 22, cy + 2), (cx + 36, cy - 4), (cx + 40, cy - 16)], [6, 5.4, 5]), cw, amb=amb, dl=dl, sigma=1.8)
    palm = c.ellipse(cx + 42, cy - 24, 9, 10)
    c.form(palm, cw, amb=amb, dl=dl + 0.04)
    c.form(c.poly([(cx + 36, cy - 30), (cx + 34, cy - 44), (cx + 40, cy - 42), (cx + 42, cy - 32)]), cw, amb=amb, dl=dl + 0.06)    # the fixed finger
    c.form(c.poly([(cx + 46, cy - 30), (cx + 52, cy - 44), (cx + 55, cy - 40), (cx + 50, cy - 28)]), cw, amb=amb, dl=dl)           # the moving finger, open
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    for sgn in (-1, 1): d.dots([(cx + sgn * 6 - 1, cy - 6), (cx + sgn * 6, cy - 6), (cx + sgn * 6 - 1, cy - 5), (cx + sgn * 6, cy - 5)], ec)
    d.line([(cx - 6, cy + 8), (cx - 2, cy + 9.5), (cx + 2, cy + 9.5), (cx + 6, cy + 8)], PAL.darker(C(bd_r, first), 2))
    return over_layer(img, d)


def geode_crab(fi, f, base='cave'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind); hz = 44
    s = Scene(t); s.band(-30, 210, t['sky'][0][0])
    # the Cutters' Mine: the tunnel going back to a dark mouth, timber props and a beam, the rails running toward us
    tun = E(70, hz - 2, 28, 22); s.fill(tun, C('ink', 1))
    wall = C('ground_crystal', 2) if t['name'] != 'gold' else C('clay', 2)
    s.fill(~tun & RECT(0, -30, 140, hz + 20), wall)
    for (x0, x1, y0) in ((20, 26, -30), (110, 116, -30)):
        s.fill(RECT(x0, y0, x1, hz + 30), C('wood', 1)); s.fill(RECT(x0, y0, x0 + 2, hz + 30), C('wood', 2))
    s.fill(RECT(14, 4, 122, 10), C('wood', 1)); s.fill(RECT(14, 4, 122, 6), C('wood', 2))
    s.fill(ridge_mask(lambda x: hz + 12), t['gnd'][1])
    for (xa, xb) in ((62, 18), (78, 118)): s.line([(xa, hz + 12), (xb, 104)], C('iron', 3))            # the rails
    for i in range(6):
        yy = hz + 14 + i * i * 1.6; hw = 10 + (yy - hz) * 0.42
        s.fill(RECT(70 - hw, yy, 70 + hw, yy + 1 + i * 0.4), C('wood', 1))                               # the sleepers
    # the minecart at the back right on the rails, the hanging lantern
    s.fill(POLY([(84, hz + 2), (102, hz + 2), (100, hz + 14), (86, hz + 14)]), C('iron', 1)); s.fill(RECT(84, hz + 2, 102, hz + 4), C('iron', 3))
    crystals(s, [(88, hz + 3, 90, hz - 6, 4), (94, hz + 3, 96, hz - 4, 3)], 'crystal_violet', (1, 2, 3))
    s.fill(RECT(105, 10, 106, 22), C('iron', 1)); s.fill(RECT(102, 22, 109, 30), C('iron', 2)); s.fill(RECT(103, 23, 108, 29), C('light_warm', 1))
    crystals(s, [(6, 70, 2, 52, 6), (130, 72, 134, 56, 5)], 'crystal_violet', (1, 2, 3))
    lifted(s, t)
    light_pool(s, 105, 34, 40, 34, k=2, rings=3)                                                        # the lantern's warm light from the right
    s.fill(RECT(104, 24, 107, 28), C('light_warm', 2))
    cr = crab_creature(f, t)
    s.set(shadow_on(s.img(), 58, 84, 40, 3, k=1))
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 58) < 16 and abs(p[1] - 50) < 16
    return finish(s, t, kind, seed=83, avoid=av), (58, 50)


# =========================================================================== 54. Quartz Ram: the instant two rams clash on a cliff edge
def ram_head(c, f, t, x, y, s_=1.0, flip=1, d_=0.0, horns=True):
    """A ram's blunt head with its pale muzzle and its faceted quartz horn curled round the ear (x, y the skull's centre; flip -1 for the
    rival, facing left)."""
    key = t['key']; amb = t['amb']; dl = t['dl'] + d_
    fc = c.mat(f.get('face', f['body']), 3, f.get('face_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    X = lambda dx: x + dx * flip * s_; Y = lambda dy: y + dy * s_
    head = c.ellipse(X(0), Y(0), 9 * s_, 8 * s_) | c.rell(X(9), Y(5), 7 * s_, 5 * s_, 30 * flip)
    c.form(head, fc, amb=amb, dl=dl)
    if horns:
        q = [(X(-2), Y(-6)), (X(-10), Y(-10)), (X(-16), Y(-4)), (X(-14), Y(6)), (X(-6), Y(10)), (X(0), Y(6))]
        hm = c.tube(q, 9 * s_, 4 * s_)
        c.form(hm, hn, amb=0.4, dl=dl + 0.08, sigma=2)
        for i in range(1, len(q) - 1, 1): c.paint(hm & c.ellipse(q[i][0], q[i][1], 1.2 * s_, 3.2 * s_), hn, 0.3)   # the facets' edges, ridged
    return head


def ram_creature(f, t):
    """The ram facing right, 3/4 toward us, braced into the clash: head down and thrust forward, the horns in full curls round the ears,
    the fleece body, the four sturdy legs braced with the hind legs pushing, cloven hooves, a few small crystals along the shoulders."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    lg_r = f.get('legs', f['body']); hf_r = f['hoof']
    def leg(c, pts, ws, d_):
        lm = c.mat(lg_r, 3, f.get('legs_first')); m = c.limbm(pts, ws); c.form(m, lm, amb=amb, dl=d_)
        if f.get('socks'): c.form(m & c.ellipse(pts[-1][0], pts[-1][1] - 2, 5, 5), c.mat(f['socks'], 2, f.get('socks_first')), dl=d_)
        hm = c.mat(hf_r, 2, f.get('hoof_first')); e = pts[-1]; c.form(c.ellipse(e[0] + 1, e[1] + 1, 3.4, 1.8), hm, dl=d_)
        c.paint(c.rect(e[0] + 0.5, e[1], e[0] + 1.5, e[1] + 2.5), hm, 0.1)
    layers = []
    c = PC(key=key)
    leg(c, [(70, 66), (74, 76), (78, 86)], [7, 5, 4.4], dl - 0.22)                                       # far fore, braced forward
    leg(c, [(34, 64), (26, 74), (20, 86)], [8, 5, 4.4], dl - 0.22)                                       # far hind, pushing back
    layers.append(layer(c))
    c = PC(key=key); wl = c.mat(f['wool'], 3, f.get('wool_first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    lobes = [(36, 56, 12, 11), (48, 52, 12, 11), (60, 54, 12, 11), (70, 58, 10, 10), (42, 64, 11, 8), (58, 64, 12, 8)]
    m = blank()
    for (x, y, rx, ry) in lobes: m |= c.ellipse(x, y, rx, ry)
    c.form(m, wl, amb=amb, dl=dl + 0.04)
    for (x, y, rx, ry) in lobes[:4]: c.paint(m & c.ellipse(x - 3, y - 4, rx * 0.5, ry * 0.4), wl, 0.9)   # the lit tops of the fleece lobes
    cr = c.mat(f['crystals'], 3, f.get('crystals_first'))
    for (bx, by, tx, ty, w) in ((54, 43, 52, 34, 4), (61, 44, 62, 36, 3.6), (47, 43, 44, 36, 3.2)): c.shard(cr, (bx, by), (tx, ty), w, amb=0.45, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key)
    leg(c, [(74, 68), (82, 78), (86, 88)], [8, 5.6, 4.8], dl)                                           # near fore
    leg(c, [(38, 66), (32, 76), (26, 88)], [9, 5.6, 4.8], dl)                                            # near hind
    layers.append(layer(c))
    c = PC(key=key)
    ram_head(c, f, t, 86, 54)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(88, 51), (89, 51), (89, 52)], ec); d.dots([(94, 52), (95, 52)], ec); d.dot(98, 59, C('ink', 1))
    return over_layer(img, d)


def quartz_ram(fi, f, base='day'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind); hz = 58
    s = highland_back(t, hz, seed=11, cluster=False, peaks=True)
    # clouds below the cliff: we are high up; the cliff edge runs across the bottom of the picture
    cl = t.get('cloud', [C('snow', 6), C('snow', 7)])
    for (x, y, w, h) in ((20, hz + 10, 50, 8), (100, hz + 14, 60, 9), (60, hz + 22, 70, 8)): cloud_bank(s, x, y, w, h, cl[0], lit=cl[1], seed=x)
    edge = ridge_mask(lambda x: 88 + 1.5 * math.sin(x * 0.11))
    s.fill(edge, t['gnd'][1]); s.fill(edge & ~ridge_mask(lambda x: 90 + 1.5 * math.sin(x * 0.11)), t['crest'])
    s.fill(edge & ridge_mask(lambda x: 98), t['shade'])
    lifted(s, t)
    cr = ram_creature(f, t)
    s.set(shadow_on(s.img(), 56, 89, 34, 2.4, k=1))
    s.over(cr)
    # the rival: its head and horn entering from the right edge, cut by it, braced against the card's ram
    rc = PC(key=t['key'])
    rc.form(rc.ellipse(138, 60, 12, 16), rc.mat(f['wool'], 3, f.get('wool_first')), amb=t['amb'], dl=t['dl'] - 0.1)
    ram_head(rc, f, t, 118, 54, 1.0, -1, d_=-0.1)
    s.over(creature([layer(rc)], rim=None))
    # the ring of pink sparkle where the horns meet
    for i in range(8):
        a = i * math.pi / 4; L = 7 if i % 2 == 0 else 4
        s.line([(102 + math.cos(a) * 3, 46 + math.sin(a) * 3), (102 + math.cos(a) * L * 1.6, 46 + math.sin(a) * L * 1.6)], C('crystal_pink', 4))
    s.fill(E(102, 46, 2, 2), C('salt', 4))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 90) < 14 and abs(p[1] - 52) < 12
    return finish(s, t, kind, seed=89, avoid=av), (90, 52)


# =========================================================================== 55. Star Stag: stepping out of a starlit mist, turning to us
def stag_creature(f, t):
    """The white stag stepping to the right, its head turned to look at us: tall and fine-boned, the gold antlers (a brow tine and a
    second tine on each beam) every tip ending in a small star, the star blaze on the forehead, the violet mane, lilac star dapples on
    the haunches, ears out to the sides below the antlers, small hooves, the short plumed tail. Far legs a step darker."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 2)
    def leg(c, pts, ws, d_):
        lm = c.mat(bd_r, 3, first); m = c.limbm(pts, ws); c.form(m, lm, amb=amb, dl=d_)
        if f.get('socks'): c.form(m & c.rect(0, pts[-1][1] - 6, 140, 120), c.mat(f['socks'], 2, f.get('socks_first')), dl=d_)
        e = pts[-1]; c.form(c.ellipse(e[0] + 0.6, e[1] + 1, 2.4, 1.4), c.mat(f['hoof'], 2, f.get('hoof_first')), dl=d_)
    layers = []
    c = PC(key=key)
    leg(c, [(56, 62), (56, 72), (58, 80), (60, 88)], [6, 3.6, 2.8, 2.6], dl - 0.22)                     # far fore, stepping
    leg(c, [(26, 60), (28, 68), (24, 76), (24, 87)], [7, 4, 2.8, 2.6], dl - 0.22)                       # far hind
    am = c.mat(f['antler'], 3, f.get('antler_s'))
    for pts in ([(66, 22), (60, 14), (56, 6)], [(62, 17), (56, 14)], [(58, 10), (52, 6)]):
        c.form(c.limbm(pts, [2.6, 1.8]), am, amb=0.35, dl=-0.16)                                         # the far antler
    tl = c.mat(f['tuft'], 3, f.get('tuft_first'))
    c.form(c.poly([(16, 52), (8, 50), (4, 56), (10, 58), (16, 56)]), tl, amb=amb, dl=dl)                 # the plumed tail
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    body = c.rell(38, 56, 21, 9, -4) | c.ellipse(22, 55, 8, 8) | c.ellipse(55, 57, 9, 9.5)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.rell(40, 63.5, 15, 2.6, -2), bl, L, dl + 0.06)
    dp = c.mat('petal_violet' if f['name'] in ('common', 'Wildmark') else f.get('mane', 'petal_violet'), 2, 3)
    for (x0, y0) in ((20, 52), (25, 56), (18, 58), (28, 51)): c.paint(body & c.ellipse(x0, y0, 1.6, 1.4), dp, 0.6)   # star dapples on the haunch
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 2, f.get('stripes_first'))
        for x0 in (32, 38, 44): c.paint(body & c.rell(x0, 54, 1.4, 6, 10), sm, 0.5)
    layers.append(layer(c))
    c = PC(key=key)
    leg(c, [(58, 64), (62, 72), (66, 78), (68, 86)], [7, 4, 3, 2.8], dl)                                 # near fore, lifted mid-step
    leg(c, [(30, 62), (34, 70), (30, 78), (31, 89)], [8, 4.6, 3, 2.8], dl)                               # near hind, hock back
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); fc = c.mat(f.get('face', bd_r), 3, f.get('face_first')); mn = c.mat(f['mane'], 3, f.get('mane_first'))
    mz = c.mat(f['muzzle'], 3, f.get('muzzle_first'))
    neck = c.poly([(50, 52), (60, 36), (68, 30), (72, 38), (64, 52), (60, 62)])
    c.form(neck, bd, amb=amb, dl=dl)
    c.form(c.poly([(50, 50), (58, 36), (64, 28), (62, 36), (56, 48)]), mn, amb=amb, dl=dl)               # the violet mane down the neck
    head = c.ellipse(70, 30, 6, 6) | c.rell(70, 38, 4.4, 6, 0)                                            # turned to us: the face nearly head-on
    c.form(head, fc, amb=amb, dl=dl + 0.04)
    c.paint(head & c.ellipse(70, 42, 3.4, 2.6), mz, 0.55, dl)
    for (pts, d_) in (([(64, 28), (58, 26), (60, 30)], -0.1), ([(76, 28), (82, 26), (80, 30)], 0.0)): c.form(c.poly(pts), fc, amb=amb, dl=dl + d_)   # the ears, out to the sides
    am = c.mat(f['antler'], 3, f.get('antler_s'))
    for pts in ([(73, 24), (78, 14), (82, 4)], [(76, 18), (82, 16)], [(79, 11), (86, 8)]):
        c.form(c.limbm(pts, [2.8, 1.8]), am, amb=0.35, dl=0.04)                                          # the near antler
    for pts in ([(67, 24), (64, 15), (62, 5)], [(65, 18), (59, 16)], [(63, 11), (57, 8)]):
        c.form(c.limbm(pts, [2.8, 1.8]), am, amb=0.35, dl=0.0)                                           # the far antler, mirrored (head turned to us)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye']); star = C(f['antler_tip'], f.get('antler_tip_s', 2) + 1) if nsteps(f['antler_tip']) > f.get('antler_tip_s', 2) + 1 else C(f['antler_tip'], -1)
    d.dots([(67, 32), (68, 32)], ec); d.dots([(72, 32), (73, 32)], ec)
    d.dots([(70, 27), (69, 28), (71, 28), (70, 29)], C('petal_yellow', 4))                               # the star blaze
    for (x, y) in ((82, 4), (86, 8), (82, 16), (62, 5), (57, 8), (59, 16)):
        d.dots([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], star)                             # a small star on every tip
    return over_layer(img, d)


def star_stag(fi, f, base='night'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind); hz = 66
    s = highland_back(t, hz, seed=13, cluster=False)
    if t['name'] == 'night': stars(s, 40, (0, -20, 134, hz - 4), t['star'], seed=21, min_d=6)
    mist(s, lambda x: hz - 2 + 2 * math.sin(x * 0.05), 10, k=1)
    s.fill(ridge_mask(lambda x: 84 + 2 * math.sin(x * 0.07)), t['gnd'][1])
    gl = 'magic_teal' if t['name'] in ('night', 'dusk') else 'petal_blue'
    for (x, y) in scatter_pts(0, hz + 4, 134, 104, 22, 9, 7):                                        # the glowing flowers of the meadow
        s.line([(x, y + 3), (x, y + 1)], C('leaf_teal', 1)); s.px(x, y, C(gl, 4)); s.px(x - 1, y, C(gl, 3)); s.px(x + 1, y, C(gl, 3)); s.px(x, y - 1, C(gl, 3))
    lifted(s, t)
    mist(s, lambda x: 72 + 2 * math.sin(x * 0.06 + 1), 12, k=1, x0=0, x1=60)                            # the starlit mist it steps out of
    cr = stag_creature(f, t)
    s.set(shadow_on(s.img(), 44, 89, 28, 2.2, k=1))
    s.over(cr)
    s.set(motes(s.img(), [(6, 92), (14, 88), (22, 93), (10, 84), (34, 90)], [C('petal_yellow', 4), C('salt', 4)], 'plus'))   # stars where its hooves touched
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 70) < 12 and abs(p[1] - 32) < 12
    return finish(s, t, kind, seed=97, avoid=av), (70, 34)


# =========================================================================== 56. Gem Serpent: coiled round a little hoard in a crevice
def gem_serpent(fi, f, base='cave'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind)
    s = Scene(t); s.band(-30, 210, t['gnd'][1])
    # the crevice seen from above: dark rock walls, crystals in them, the hoard on its floor, the miner's lamp still lit
    for (pts, k_) in (([(-4, -30), (40, -30), (30, 20), (10, 60), (-4, 80)], 0), ([(100, -30), (140, -30), (140, 110), (124, 80), (110, 30)], 0)):
        s.fill(POLY(pts), t['gnd'][0])
    crystals(s, [(6, 40, 0, 24, 6), (14, 30, 20, 16, 4), (124, 60, 132, 44, 6), (116, 20, 110, 4, 5)], t['glow'], (1, 2, 3))
    for (x, y, r, rm) in ((40, 84, 2.4, 'crystal_pink'), (92, 88, 2.0, 'crystal_blue'), (100, 78, 2.6, 'magic_green'), (30, 92, 2.0, 'crystal_violet'), (84, 96, 1.8, 'crystal_pink')):
        s.fill(E(x, y, r, r), C(rm, 2)); s.px(x - 1, y - 1, C(rm, 4))                                    # loose gems
    s.fill(E(58, 98, 4, 2.6) & ~E(58, 98, 2.4, 1.2), C('gold', 3))                                        # a lost gold ring
    s.fill(RECT(110, 36, 114, 38), C('iron', 2)); s.fill(POLY([(108, 38), (116, 38), (117, 50), (107, 50)]), C('iron', 1))   # the miner's lamp
    s.fill(POLY([(109, 40), (115, 40), (115.5, 48), (108.5, 48)]), C('light_warm', 2)); s.fill(RECT(107, 50, 118, 52), C('iron', 2))
    lifted(s, t)
    light_pool(s, 112, 45, 60, 50, k=2, rings=3)
    key = (0.7, -0.6, 0.5); dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 2)
    layers = []
    # the coils: one continuous body wound round the hoard, the far coil first, the near coil over it, the tail tip showing
    for pts, w0, w1, d_ in (([(90, 70), (104, 62), (110, 74), (100, 86), (80, 90)], 13, 13, -0.12),
                             ([(80, 90), (58, 92), (36, 86), (28, 74), (38, 64), (60, 62), (84, 68)], 14, 13, 0.0),
                             ([(28, 74), (20, 84), (14, 92), (8, 94)], 9, 2, -0.04)):
        c = PC(key=key); bd = c.mat(bd_r, 3, first); pt = c.mat(f['pat'], 2, f.get('pat_first'))
        m = c.tube(pts, w0, w1); c.form(m, bd, amb=amb, dl=dl + d_)
        q = c.curve(pts, 10)
        for i in range(4, len(q) - 2, 9): c.paint(m & c.rell(q[i][0], q[i][1], 2.6, 2.0, 45), pt, 0.6)   # the rose diamonds
        layers.append(layer(c))
    c = PC(key=key); g_ = c.mat('gold', 3, 2)
    for (x, y) in ((54, 74), (62, 76), (70, 74), (58, 80), (66, 81)): c.form(c.ellipse(x, y, 4, 2.4), g_, amb=0.4)   # the hoard of coins inside the coils
    c.form(c.ellipse(64, 70, 3, 4) | c.rect(62, 66, 66, 70), c.mat('crystal_pink', 3, 2), amb=0.5)
    layers.insert(1, layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(f['belly'], 3, f.get('belly_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    neck = c.tube([(40, 66), (42, 52), (46, 40), (48, 30)], 12, 9)
    L = c.shade(neck, amb=amb); c.paint(neck, bd, L, dl); c.paint(neck & c.tube([(43, 66), (44, 52), (47, 40)], 6, 5), bl, L, dl + 0.1)
    for (y0, h0) in ((46, 4), (52, 4.4), (58, 4)): c.form(c.poly([(48, y0), (55, y0 - h0 + 2), (51, y0 + 3)]), c.mat(f['pat'], 2, f.get('pat_first')), sigma=1)   # the crystal frill on the neck's back
    head = c.ellipse(48, 26, 9, 7) | c.rell(46, 31, 6, 4, -10)
    c.form(head, bd, amb=amb, dl=dl + 0.06)
    for sgn in (-1, 1): c.form(c.poly([(48 + sgn * 4, 20), (48 + sgn * 6, 14), (48 + sgn * 7, 21)]), hn, amb=0.4, sigma=1)   # two short horns
    gem = c.poly([(48, 18), (52, 21), (48, 25), (44, 21)])
    c.paint(gem, c.mat('crystal_pink' if f['name'] != 'Bloom' else 'magic_green', 3, 2), 0.7)
    layers.append(layer(c))
    cr = creature(layers, rim=dict(dx=0.9, dy=-0.4, col='light_warm', up=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(42, 25), (43, 25), (42.5, 26)], ec); d.dots([(53, 25), (54, 25), (53.5, 26)], ec)
    d.dots([(47, 19), (48, 19)], C('salt', 4))                                                          # the gem's glint, the brightest point
    d.line([(46, 34), (46, 38)], C('berry', 2)); d.dots([(45, 39), (47, 39)], C('berry', 2))             # the forked tongue, the mouth closed
    cr = over_layer(cr, d)
    s.set(shadow_on(s.img(), 60, 92, 46, 4, k=1))
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 48) < 12 and abs(p[1] - 26) < 10
    return finish(s, t, kind, seed=101, avoid=av), (48, 28)


PICS = {'shard_lizard': shard_lizard, 'prism_moth': prism_moth, 'glimmer_wisp': glimmer_wisp, 'crystal_golem': crystal_golem, 'geode_crab': geode_crab, 'quartz_ram': quartz_ram, 'star_stag': star_stag, 'gem_serpent': gem_serpent}
