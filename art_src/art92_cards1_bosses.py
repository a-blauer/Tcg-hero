# 0.92.0 (cards1): the Greenlands' three bosses' card pictures (CARD_ART_BRIEFS.md section F, 110, 114, 121): the Slime King on its
# throne of goblin junk, the Hollow Stag leading the Wild Hunt, the Harvest Warden rising from a whirlwind of leaves.
import math
import numpy as np
from art92_cards1_kit import *            # noqa: F401,F403
from art92_cards1_scene import *          # noqa: F401,F403
from art92_cards1_meadow import eye, face_layer, epic_air, deer_leg, antler, flying_bits
from art92_cards1_vale import pumpkin, crow
import art92_cr1_blobs as BLOBS, art92_cr1_bosses as BOSS


# =========================================================================== 110. The Slime King, lounging on its throne of goblin junk
def king_creature(f, t):
    key = t['key']; dl = t['dl']; layers = []
    c = PC(key=key); bd = c.mat(f['body'], 3, f.get('first', 2)); core = c.mat(f['core'], 2, f.get('core_first', 1)); sh = c.mat(f['shine'], 2, None)
    body = c.ellipse(64, 60, 40, 30) & ~c.rect(0, 80, 134, 300)
    for (x, r) in ((30, 9), (46, 10), (64, 11), (82, 10), (98, 9)): body |= c.ellipse(x, 82, r * 1.3, r * 0.75)   # fat lobes spreading at the floor
    for (x, y) in ((24, 62), (104, 64)): body |= c.ellipse(x, y, 4, 7) | c.ellipse(x, y + 8, 3.2, 3.4)          # drips still joined at its sides
    L = c.shade(body, sigma=10, amb=0.3, bounce=0.2); c.paint(body, bd, L, dl)
    c.paint(body & c.ellipse(64, 84, 46, 4), bd, L, dl - 0.22)                                                  # the darker skirt at the floor
    c.paint(body & c.ellipse(70, 77, 20, 6), core, 0.45 + dl)                                                   # the darker core, low inside
    for (x, y, r) in ((50, 72, 3), (78, 58, 2.6), (88, 74, 2.2), (56, 54, 1.8)):                                # slow bubbles: light rings
        ring = c.ellipse(x, y, r, r) & ~c.ellipse(x, y, r - 1, r - 1); c.paint(ring & body, sh, 0.65)
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, 2)
        for (x, y, r) in ((40, 50, 4), (92, 46, 3.6), (36, 72, 3)): c.paint(body & c.ellipse(x, y, r, r * 0.8), sp, 0.5)
    c.paint(c.rell(40, 42, 9, 4.5, -30) & body, sh, 0.95); c.paint(c.ellipse(32, 52, 2.2, 2.2) & body, sh, 0.95)   # the wet highlight
    if f.get('crystals'):
        cm = c.mat(f['crystals'], 3, None)
        for (x0, y0, h0) in ((38, 40, 7), (90, 38, 8), (100, 48, 6)): c.form(c.poly([(x0 - 2.5, y0 + 2), (x0, y0 - h0), (x0 + 2.5, y0 + 2)]), cm, sigma=0.8, dl=0.15)
    layers.append(layer(c))
    c = PC(key=key); cr = c.mat(f['crown'], 3, f.get('crown_first', 1)); jw = c.mat(f['jewel'], 2, f.get('jewel_first', 2))
    ang = math.radians(-14); cx, cy = 66, 31                                                                  # the crown sunk into the top, tipped to one side
    def R(x, y): return (cx + (x - cx) * math.cos(ang) - (y - cy) * math.sin(ang), cy + (x - cx) * math.sin(ang) + (y - cy) * math.cos(ang))
    band = c.poly([R(50, 30), R(82, 30), R(82, 37), R(50, 37)])
    pts = []
    for k_ in range(5):
        x0 = 50 + k_ * 8; pts += [R(x0, 30), R(x0 + 2, 20 + (k_ == 2) * -3), R(x0 + 4, 30)]
    crown = band | c.poly([R(50, 30)] + pts + [R(82, 30)])
    c.form(crown, cr, sigma=1.2, dl=0.05)
    for k_ in range(5):
        jx, jy = R(52 + k_ * 8, 21.5 + (k_ == 2) * -3); c.ball(c.ellipse(jx, jy, 1.8, 1.8), jw, jx - 0.5, jy - 0.5, 2.2, 2.2, amb=0.4)
    for k_ in range(3):
        jx, jy = R(56 + k_ * 10, 33.5); c.ball(c.ellipse(jx, jy, 1.8, 1.5), jw, jx - 0.5, jy - 0.5, 2.2, 2.2, amb=0.4)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=1.0, dy=-0.3, col='light_warm', up=2, width=1))
    a = np.array(img); top = ellipse_mask(W, H, 66, 34 + OY, 17, 3) & (a[..., 3] > 0)                          # the crown sinks into the slime
    d = PC(key=key); lid = PAL.darker(C(f['body'], f.get('first', 2) + 1), 1); ink = C('ink', 1) if f['body'] != 'obsidian' else C('petal_yellow', 3)
    for ex in (46, 76):                                                                                         # two large heavy-lidded eyes, set wide
        for dx in range(-4, 5):
            for dy in range(0, 4):
                if ((dx / 4.5) ** 2 + ((dy - 0.5) / 3.2) ** 2) <= 1: d.dot(ex + dx, 52 + dy, ink)
        for dx in range(-5, 6): d.dot(ex + dx, 51, lid); d.dot(ex + dx, 52, lid)
        d.dot(ex - 1, 53, C('petal_white', 4))
    for x in range(44, 85):                                                                                     # a very wide, pleased mouth
        y = 64 + int(round(3.4 * math.sin((x - 44) / 40.0 * math.pi))); d.dot(x, y, C('ink', 1))
        if 48 < x < 80: d.dot(x, y + 1, PAL.darker(C(f['body'], f.get('first', 2)), 1))
    return face_layer(img, d)


def small_slime(c, x, y, r, m, sh, hop=0):
    """A small Deep Slime bouncing at the king's feet: a dome (squashed or stretched by its hop), a wet highlight."""
    ry = r * (0.8 + 0.15 * hop); rx = r * (1.0 - 0.1 * hop)
    c.form(c.ellipse(x, y - ry, rx, ry) & ~c.rect(0, y, 134, 300) | c.ellipse(x, y - 1, rx * 1.05, 1.5), m, sigma=r * 0.4, dl=0.05)
    c.paint(c.rell(x - r * 0.4, y - ry * 1.45, r * 0.32, r * 0.18, -30), sh, 0.95)


def throne_cave(t):
    """The Goblin Burrow's throne cave: rough rock, a heap of goblin junk behind the king (crates, a broken chair back, shields,
    a banner), torches on both walls."""
    s = Scene(t); s.band(-30, 210, C('stone', 0))
    c = PC(); rock = c.rect(-2, -30, 136, 210)
    cave_rock(s, rock, t, ramp='stone', first=1, seed=4)
    s.set(steps(s.img(), rect_mask(W, H, 0, 0, W, H), -1))
    fl = PC(); floor = ridge_mask(fl, lambda x: 86 + 2 * math.sin(x * 0.07)); s.fill(floor, C('dirt', 1)); s.fill(floor & ~ridge_mask(fl, lambda x: 92 + 2 * math.sin(x * 0.05 + 1)), C('dirt', 2))
    jk = PC(key=t['key'], seed=5); wd = jk.mat('wood', 3, 1); wd2 = jk.mat('wood_dark', 3, 1); ir = jk.mat('iron', 3, 1); cl = jk.mat('cloth_red', 3, 0)
    jk.plane(jk.poly([(30, 30), (38, 6), (90, 6), (98, 30), (96, 60), (32, 60)]), wd2, (0, -0.2, 1))            # the tall back of a broken goblin chair
    for x in (40, 52, 64, 76, 88): jk.l[jk.rect(x, 10, x + 1, 58) & (jk.m == wd2)] -= 0.3
    for (x, y, w, h) in ((8, 60, 22, 22), (104, 58, 24, 24), (14, 44, 16, 16)):                                  # crates
        jk.plane(jk.rect(x, y, x + w, y + h), wd, (-0.2, -0.2, 1)); jk.l[jk.rect(x + 2, y + h // 2, x + w - 2, y + h // 2 + 1)] -= 0.3
    for (x, y) in ((24, 34), (110, 36)): jk.form(jk.ellipse(x, y, 7, 8), ir, sigma=2)                           # dented goblin shields
    jk.form(jk.poly([(100, 0), (118, 0), (118, 34), (109, 28), (100, 34)]), cl, sigma=2)                       # an abandoned goblin banner
    s.over(single(jk, 3))
    for (x, y) in ((6, 30), (128, 30)):                                                                         # torches on both walls
        torch_glow(s, x, y - 4, 30, t)
        tc = PC(key=t['key']); wm = tc.mat('wood_dark', 2, 1); fm = tc.mat('fire', 3, 2)
        tc.form(tc.rect(x - 1.5, y, x + 1.5, y + 12), wm, sigma=0.8); flame(tc, x, y, 8, fm)
        s.over(single(tc, 1))
    calm_bottom(s, 112, 2)
    return s


def boss_king_slime(fi, f, base='torch'):
    kind = form_kind(f['name']); tn = {'gilded': 'gold', 'dusk': 'night'}.get(kind, 'day')
    t = T(tn, kind); t['key'] = (-0.3, -0.6, 0.75); t['dl'] = {'gold': 0.0, 'night': -0.12}.get(tn, -0.02)
    s = throne_cave(t)
    s.set(shadow_on(s.img(), 64, 90, 50, 5, k=1))
    for (x, y) in ((16, 98), (116, 97)): s.set(shadow_on(s.img(), x, y + 1, 9, 2, k=1))
    s.over(king_creature(f, t))
    sm = PC(key=t['key']); m = sm.mat('magic_blue', 3, 1); sh = sm.mat('foam', 2, 1)
    minis = ((16, 98, 8, 0), (116, 97, 9, 0), (104, 74, 6, 1))                                                  # small Deep Slimes bouncing at its base
    for (x, y, r, hop) in minis: small_slime(sm, x, y, r, m, sh, hop)
    s.over(single(sm, 2))
    for (x, y, r, hop) in minis:                                                                                # two eyes each: separate little creatures
        e = PC(); ey = y - r * 0.85
        e.dots([(x - r * 0.4, ey), (x - r * 0.4, ey + 1), (x + r * 0.3, ey), (x + r * 0.3, ey + 1)], C('ink', 1)); s.over(render(e, 1))
    img = s.img()
    img = motes(img, [(56, 14), (72, 10), (84, 18)], [C('magic_gold', 4)], 'plus')                               # gold sparkles on the crown
    img = epic_air(img, kind, 41, 62, 56, 22, 14)
    return snap(img), (62, 56)


# =========================================================================== 114. The Hollow Stag, leading the Wild Hunt
def spirit_stag(s, x, y, h, facing, t):
    """A spirit stag of the Wild Hunt: translucent but whole (four legs, a head, antlers), drawn in two pale greens over the scene."""
    c = PC(); k = h / 20.0; f_ = facing
    body = c.rell(x, y - 12 * k, 8 * k, 4 * k, -8 * f_) | c.ellipse(x + f_ * 6 * k, y - 13 * k, 4 * k, 4 * k)
    body |= c.limbm([(x + f_ * 7 * k, y - 15 * k), (x + f_ * 10 * k, y - 20 * k)], [3.5 * k, 2.8 * k]) | c.rell(x + f_ * 12 * k, y - 21 * k, 3 * k, 1.8 * k, f_ * 25)
    for (hx, fx) in ((-6, -10), (-4, -1), (5, 9), (7, 13)):                                                     # four legs at full stretch
        body |= c.limbm([(x + f_ * hx * k, y - 10 * k), (x + f_ * fx * k, y - 1 * k)], [2 * k, 1.4 * k])
    s.set(to_ramp(s.img(), body, 'magic_green', 1))
    edge = body & ~ndimage.binary_erosion(body)
    s.fill(edge, C('magic_green', 3))
    for d_ in (-1, 1):
        for px, py in line_pts(x + f_ * 11 * k, y - 22 * k + OY, x + f_ * (9 + d_ * 3) * k, y - 28 * k + OY): s.a[py, px, :3] = C('magic_green', 4)


def hollow_stag_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    deer_leg(c, [(52, 70), (50, 86), (52, 99)], [9, 5.5, 4.6], bd, hf, dl=dl - 0.18)                          # far legs
    deer_leg(c, [(76, 70), (80, 86), (78, 99)], [9, 5.5, 4.6], bd, hf, dl=dl - 0.18)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); gl = c.mat(f['glow'], 3, None); dk = c.mat(f['dark'], 2, None); ms = c.mat(f['moss'], 3, None)
    body = c.ellipse(64, 62, 21, 16) | c.limbm([(64, 52), (64, 36)], [20, 13])
    L = c.shade(body, amb=amb, sigma=6); c.paint(body, bd, L, dl)
    hollow = c.ellipse(64, 64, 11, 9)                                                                           # the hollow chest: dark ribs over green light
    c.paint(hollow & body, gl, 0.75); c.paint(c.ellipse(64, 65, 6, 5) & body, gl, 0.98)
    for x0 in (57, 62, 67, 72): c.paint(c.rell(x0 - 0.5, 64, 1.4, 9, 0) & hollow, dk, 0.2)
    for x0 in range(46, 84, 5):                                                                                 # moss hanging from the neck and belly
        hh = 5 + (x0 * 7) % 5; c.form(c.poly([(x0 - 2, 74), (x0, 74 + hh), (x0 + 2, 74)]), ms, sigma=0.8, dl=dl)
    for x0 in range(56, 74, 4):
        hh = 4 + (x0 * 3) % 4; c.form(c.poly([(x0 - 1.5, 46), (x0, 46 + hh), (x0 + 1.5, 46)]), ms, sigma=0.8, dl=dl)
    if f.get('fins'):
        fm = c.mat(f['fins'], 3, None)
        for (x0, h0) in ((50, 7), (78, 7)): c.form(c.poly([(x0 - 3, 50), (x0, 50 - h0), (x0 + 3, 50)]), fm, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    deer_leg(c, [(56, 70), (48, 78), (51, 87)], [10, 6, 5], bd, hf, dl=dl)                                     # rearing slightly: a fore hoof lifted
    deer_leg(c, [(72, 70), (74, 86), (73, 99)], [10, 6, 5], bd, hf, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); an = c.mat(f['antler'], 3, 1); lv = c.mat(f['leaves'], 3, None); gl = c.mat(f['glow'], 3, None)
    head = c.poly([(56, 26), (72, 26), (68, 46), (60, 46)]) | c.ellipse(64, 28, 9, 6) | c.ellipse(64, 46, 4.5, 3.5)   # a long narrow skull-like head
    c.paint(head, bd, c.shade(head, amb=amb), dl + 0.04)
    for side in (-1, 1): c.form(c.poly([(64 + side * 7, 27), (64 + side * 15, 23), (64 + side * 15, 26), (64 + side * 8, 30)]), bd, sigma=0.8, dl=dl)
    for side in (-1, 1):                                                                                         # two vast oak antlers, five tines each
        sx = 64 + side * 5
        beam = [(sx + side * 8, 14), (sx + side * 22, 4), (sx + side * 36, -10), (sx + side * 46, -20)]
        tines = [(0.15, (sx + side * 6, -2)), (0.35, (sx + side * 30, 10)), (0.55, (sx + side * 22, -14)), (0.75, (sx + side * 52, -4)), (0.95, (sx + side * 40, -26))]
        m = antler(c, (sx, 24), beam, tines, an, w0=4.2, w1=2.0, dl=0.0)
        for (tt, end) in tines + [(1.0, beam[-1])]: c.paint(c.ellipse(end[0], end[1], 2.0, 2.0) & m, gl, 0.95)   # pale glowing tips
        for (lx, ly) in ((sx + side * 14, 10), (sx + side * 28, -2)):                                            # a clump of leaves at each fork
            c.form(c.ellipse(lx, ly, 4, 3) | c.ellipse(lx + side * 3, ly + 2, 3, 2.5), lv, sigma=1, dl=0.05)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col='light_cool' if t['name'] == 'night' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for ex in (58, 68): d.dots([(ex, 33), (ex + 1, 33), (ex, 34), (ex + 1, 34), (ex + 2, 34)], ec)            # eyes that are green lights
    return face_layer(img, d)


def boss_hollow_stag(fi, f, base='night'):
    from art92_cards1_thorn import forest_scene
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = forest_scene(t, hz=92, trunks=((6, 10), (126, 10)), shafts=(), canopy_y=-14, seed=14)
    gate = PC(key=t['key'], seed=3); gm = gate.mat('stone', 3, 1 if t['name'] in ('night', 'dusk') else 2); mm = gate.mat('leaf_dark', 3, 1)   # the Mossgate behind
    arch = gate.rect(28, 14, 40, 94) | gate.rect(88, 14, 100, 94) | gate.rell(64, 16, 36, 10, 0)
    arch &= ~gate.rect(40, 20, 88, 100) | gate.rect(0, -30, 134, 18)
    gate.plane(arch, gm, (-0.2, -0.3, 1)); gate.form(gate.rell(64, 7, 36, 4, 0) | gate.ellipse(31, 40, 4, 8) | gate.ellipse(98, 60, 4, 7), mm, sigma=1.2)
    s.over(steps(single(gate, 3), np.ones((H, W), bool), -1 if t['name'] == 'night' else 0))
    mist(s, lambda x: 80 + 3 * math.sin(x * 0.07), 14, 1)
    spirit_stag(s, 18, 96, 22, 1, t); spirit_stag(s, 112, 98, 24, -1, t); spirit_stag(s, 6, 70, 14, 1, t)
    s.set(steps(s.img(), ellipse_mask(W, H, 64, 64 + OY, 26, 18), 1))                                           # green light from its chest
    s.set(shadow_on(s.img(), 64, 100, 26, 3, k=1))
    s.over(hollow_stag_creature(f, t))
    img = epic_air(s.img(), kind, 42, 63, 34, 14, 12)
    return snap(img), (63, 34)


# =========================================================================== 121. The Harvest Warden, rising from a whirlwind of leaves
def warden_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; layers = []
    st_r, sf = f['straw'], f.get('straw_first', 1)
    c = PC(key=key); st = c.mat(st_r, 3, sf); rp = c.mat(f['rope'], 2, 1); ir = c.mat(f['iron'], 3, 1); fr = c.mat(f['fire'], 3, 2)
    c.form(c.limbm([(46, 40), (34, 28), (26, 14)], [9, 7, 6]), st, sigma=2, amb=amb, dl=dl - 0.12)              # far arm: the lantern held high
    lx, ly = 24, 14
    c.form(c.rect(lx - 0.5, ly - 6, lx + 0.5, ly + 2), ir, sigma=0.5)                                           # the chain
    lant = c.rect(lx - 5, ly + 2, lx + 5, ly + 14); c.form(lant, ir, sigma=1.2)
    c.paint(c.rect(lx - 3, ly + 4, lx + 3, ly + 12), fr, 0.95); c.form(c.poly([(lx - 6, ly + 2), (lx, ly - 3), (lx + 6, ly + 2)]), ir, sigma=1)
    for side in (-1, 1):                                                                                         # straw-sheaf legs bound with rope
        x = 64 + side * 9
        leg = c.poly([(x - 6, 76), (x + 6, 76), (x + 7, 100), (x - 7, 100)]); c.form(leg, st, sigma=2.5, amb=amb, dl=dl)
        for yy in (84, 96): c.paint(leg & c.rect(x - 8, yy, x + 8, yy + 2), rp, 0.45)
    layers.append(layer(c))
    c = PC(key=key); st = c.mat(st_r, 3, sf); wk = c.mat(f['wicker'], 3, f.get('wicker_first', 1)); em = c.mat(f['fire'], 3, 2)
    kilt = c.poly([(46, 66), (82, 66), (88, 82), (40, 82)])
    for k_ in range(10): kilt |= c.poly([(40 + k_ * 5, 80), (42.5 + k_ * 5, 86 - (k_ % 2) * 2), (45 + k_ * 5, 80)])
    c.form(kilt, st, sigma=2.5, amb=amb, dl=dl)
    for k_ in range(9): c.l[c.rect(42 + k_ * 5, 68, 43 + k_ * 5, 84) & kilt] -= 0.2
    torso = c.poly([(44, 42), (84, 42), (80, 68), (48, 68)])                                                     # the open wicker basket of a torso, embers inside
    c.paint(torso, em, 0.75); c.paint(torso & c.ellipse(64, 58, 10, 7), em, 0.95)
    for x0 in range(46, 84, 5): c.form(c.limbm([(x0, 42), (x0 + (64 - x0) * 0.12, 68)], [2.2, 2.0]) & torso, wk, sigma=0.6, dl=dl)   # withies
    for y0 in (50, 60): c.form(c.limbm([(44, y0), (84, y0)], [2, 2]) & torso, wk, sigma=0.6, dl=dl)
    layers.append(layer(c))
    c = PC(key=key); bm = c.mat(f['beam'], 3, f.get('beam_first', 1)); l1 = c.mat(f['leaf1'], 3, None); l2 = c.mat(f['leaf2'], 3, None); l3 = c.mat(f['leaf3'], 3, None)
    c.form(c.rect(30, 38, 98, 44), bm, sigma=1.5)                                                               # the shoulder beam
    rng = np.random.RandomState(3)
    for i in range(26):                                                                                         # a mantle of red, orange and yellow leaves
        x = 34 + rng.rand() * 60; y = 36 + rng.rand() * 12 + abs(x - 64) * 0.08
        leaf_shape(c, x, y, 7 + rng.rand() * 3, 3, 70 + rng.rand() * 40, (l1, l2, l3)[i % 3], lit=0.45 + 0.2 * rng.rand())
    layers.append(layer(c))
    c = PC(key=key); st = c.mat(st_r, 3, sf); wd = c.mat('wood_dark', 3, 1); stl = c.mat(f['steel'], 3, 2)
    c.form(c.limbm([(84, 42), (98, 36), (103, 26)], [9, 7, 6]), st, sigma=2, amb=amb, dl=dl)                   # near arm: the scythe raised
    c.form(c.limbm([(92, 94), (103, 26), (108, 6)], [3, 3, 3]), wd, sigma=0.8)                                # the snath
    blade = c.poly([(109, 5), (96, 1), (80, 0), (64, 4), (82, 6), (98, 10)])                                   # the blade, its tip toward the top edge
    c.form(blade, stl, sigma=1.2, dl=0.1)
    for (a) in (-70, -20, 30):                                                                                  # twig fingers round the snath
        r = math.radians(a); c.form(c.limbm([(103, 26), (103 + math.cos(r) * 5, 26 + math.sin(r) * 5)], [2, 1.2]), st, sigma=0.5)
    layers.append(layer(c))
    c = PC(key=key); pk = c.mat(f['pumpkin'], 3, f.get('pumpkin_first', 1)); stm = c.mat(f['stem'], 3, 1); fr = c.mat(f['fire'], 3, 2); cw = c.mat(f['crow'], 3, 1); bk = c.mat(f['beak'], 2, None)
    head = pumpkin(c, 64, 38, 16, 12, pk, stm, lobes=5)
    face = c.poly([(52, 22), (59, 24), (56, 29)]) | c.poly([(76, 22), (69, 24), (72, 29)])                     # triangle eyes, zigzag mouth, fire inside
    zz = c.poly([(50, 30), (54, 33), (58, 30), (62, 33), (66, 30), (70, 33), (74, 30), (78, 30), (74, 36), (64, 37), (54, 36)])
    c.paint((face | zz) & head, fr, 0.95)
    crow_b = c.ellipse(74, 9, 4, 3.4) | c.ellipse(77, 5.5, 2.6, 2.4)                                           # a black crow perched beside the stem
    c.form(crow_b | c.poly([(70, 10), (66, 13), (70, 12)]), cw, sigma=1)
    c.form(c.poly([(79, 5), (83, 6), (79, 7)]), bk, sigma=0.5)
    for dx in (-1, 1): c.form(c.limbm([(74 + dx, 12), (74 + dx, 15)], [1.2, 1.2]), bk, sigma=0.4)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.7, dy=-0.7, col='light_cool' if t['name'] == 'night' else None, up=2, width=1))
    d = PC(key=key); d.dot(78, 5, C('petal_white', 4))
    return face_layer(img, d)


def boss_autumn(fi, f, base='night'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = Scene(t); sky(s, 76)
    if t['name'] in ('night', 'dusk'): sun_disc(s, 30, 36, 9, C('light_cool', 2), C('light_cool', 1))
    elif t['name'] == 'gold': sun_disc(s, 30, 36, 9, C('petal_yellow', 4), C('light_warm', 2))
    s.band(76, 210, C(*lift(t, ('grass_autumn', 1 if t['name'] in ('night', 'dusk') else 4))))
    stubble(s, 78, 104, t, 'grass_autumn', 2 if t['name'] in ('night', 'dusk') else 5)
    gm = PC(key=t['key']); m = gm.mat('soil', 3, 1)
    for (x, w) in ((14, 16), (112, 18), (40, 10)): gm.form(gm.ellipse(x, 82, w, 4) & ~gm.rect(0, 82, 134, 300), m, sigma=1.5)   # low grave mounds
    s.over(single(gm, 2))
    for (x, y, r) in ((24, 18, 26), (64, 30, 30)):                                                              # the lantern and the pumpkin fire: warm pools
        s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, r, r * 0.8), 1))
    s.set(shadow_on(s.img(), 64, 100, 26, 3, k=1))
    s.over(warden_creature(f, t))
    lv = []                                                                                                     # a whirlwind of leaves round its legs
    for i in range(18):
        a = i / 18.0 * math.tau * 1.6; r = 30 - i * 0.6; lv.append((64 + math.cos(a) * r, 92 - i * 2.2 + math.sin(a) * 6))
    img = falling_leaves(s.img(), lv, [C(*c_) for c_ in AUTUMN_LEAF])
    img = epic_air(img, kind, 43, 64, 30, 16, 12)
    return snap(img), (64, 30)


PICS = {'boss_king_slime': (boss_king_slime, BLOBS.KING_FORMS), 'boss_hollow_stag': (boss_hollow_stag, BOSS.HOLLOW_FORMS),
        'boss_autumn': (boss_autumn, BOSS.WARDEN_FORMS)}


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or PICS):
        fn, forms = PICS[sid]; tall = [fn(i, f)[0] for i, f in enumerate(forms)]
        sh = crop_rows(tall); sh.save(os.path.join(PREV, '%s_rows.png' % sid)); print(sid, 'ok')
