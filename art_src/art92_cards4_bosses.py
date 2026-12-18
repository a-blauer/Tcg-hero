# 0.92.0 (cards4): the card pictures of region 4's bosses and of the deep bosses (CARD_ART_BRIEFS.md section F, 111-113, 116, 118, 119,
# 125). Each species: pic(form_index, f) -> (the tall picture, 134 x 224, of that form; the focus point in master coordinates). Bosses
# are shot from low, filling the frame; their dungeons are dark and lit by the boss's own light and a few strong pools.
import math
import numpy as np
from art92_cards4_kit import *            # noqa: F401,F403
from art92_cards4_scene import *          # noqa: F401,F403
from art92_cards4_look import EMBER, GLIM, RUIN, look, ruin_look, _rim
from art92_cards4_ruins import blocks, column, floor, torch, candle
from art92_cards4_volcanic import lava_river, rock_pts, spires
from art92_cards4_crystal import crystals

ICECAVE = {
    'cave': dict(wall=[C('water', 0), C('water', 1), C('water', 2)], ice=[C('ice', 0), C('ice', 1), C('ice', 2)], floor=[C('water', 1), C('water', 2)], dark=C('cloth_navy', 0),
                 key=(-0.5, -0.6, 0.6), amb=0.26, dl=-0.02, rim=_rim(0.9, -0.3, 'light_cool')),
    'dusk': dict(wall=[C('cloth_navy', 0), C('cloth_navy', 1), C('cloth_navy', 2)], ice=[C('cloth_navy', 1), C('cloth_navy', 2), C('cloth_navy', 3)], floor=[C('cloth_navy', 1), C('cloth_navy', 2)],
                 dark=C('ink', 0), key=(-0.5, -0.6, 0.6), amb=0.22, dl=-0.1, rim=_rim(0.9, -0.3, 'light_cool')),
    'gold': dict(wall=[C('cloth_purple', 1), C('cloth_purple', 2), C('cloth_pink', 2)], ice=[C('cloth_pink', 2), C('skin_1', 2), C('fur_cream', 3)], floor=[C('cloth_purple', 2), C('cloth_pink', 3)],
                 dark=C('cloth_purple', 0), key=(-0.88, -0.25, 0.42), amb=0.28, dl=0.04, rim=_rim(-1.0, -0.2, 'light_warm')),
}


def boss_look(table, base, kind, indoor=True):
    """A boss picture's look: its dungeon as briefed; Pale a step lighter; Dusk the same place with its lights lower and cooler; Gilded lit
    warm and gold."""
    if kind == 'dusk' and 'dusk' in table:
        t = dict(table['dusk']); t['name'] = 'dusk'; t['kind'] = kind; t['low'] = True; return t
    return look(table, base, kind)


def icicles(s, specs, cols):
    """Icicles hanging from the roof: [(x, y_root, length, width)], each a thin tapering spike, lit on its left."""
    for (x, y, L, w) in specs:
        s.fill(POLY([(x - w / 2.0, y), (x + w / 2.0, y), (x, y + L)]), cols[1]); s.fill(POLY([(x - w / 2.0, y), (x - w * 0.05, y), (x, y + L)]), cols[2])


# =========================================================================== 116. The Glacier Heart: breathing a freezing cone across the ice caves
def glacier_creature(f, t):
    """A musk ox crossed with a glacier, 3/4 toward us and facing right, head low and tusks forward: four ice-pillar legs with three ice
    claws, a long faceted body highest at the shoulder hump with snow on its top faces and a deep blue underside, ice spires along the
    back (tallest over the shoulders), a clear round window in the flank showing four ribs and a bright red heart, heavy brow, square
    muzzle, two ice tusks sweeping forward, an icicle beard."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); sp_r = f['spike']; cl_r = f['claw']; dp_r = f.get('deep', 'water')
    LIT = (-0.6, -0.7, 0.4); FR = (0.2, 0.0, 1.0); DN = (0.2, 0.8, 0.5)
    layers = []
    c = PC(key=key); sp = c.mat(sp_r, 3, max(1, f.get('spike_first', 1))); bd = c.mat(bd_r, 3, first)
    for (bx, by, tx, ty, w) in ((40, 30, 36, 8, 7), (52, 26, 52, 0, 8), (64, 24, 68, -2, 8), (76, 26, 82, 4, 7), (28, 38, 22, 20, 6), (88, 32, 96, 16, 6)):
        c.shard(sp, (bx, by), (tx, ty), w, amb=0.45)
    for (x0, x1, d_) in ((36, 46, -0.2), (90, 100, -0.2)):                                             # the far legs, a step darker
        c.plane(c.poly([(x0, 60), (x1, 60), (x1 + 1, 90), (x0 - 1, 90)]), bd, FR, amb=amb, dl=dl + d_)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); dp = c.mat(dp_r, 3, max(1, f.get('deep_first', 1)))
    body = c.poly([(20, 44), (34, 28), (64, 22), (92, 28), (106, 40), (108, 58), (96, 70), (40, 72), (22, 62)])
    c.plane(body, bd, FR, amb=amb, dl=dl)
    c.plane(body & c.poly([(20, 44), (34, 28), (64, 22), (92, 28), (106, 40), (64, 36), (30, 46)]), bd, LIT, amb=amb, dl=dl + 0.08)   # the snowy top faces
    c.plane(body & c.poly([(22, 62), (40, 72), (96, 70), (108, 58), (96, 62), (40, 64)]), dp, DN, amb=amb, dl=dl)                       # the deep blue underside
    win = c.ellipse(52, 50, 10, 9)
    c.paint(win, c.mat('ice', 3, 1) if dp_r != 'ink' else dp, 0.4)
    c.paint(c.ellipse(52, 51, 5, 4.6), c.mat(f['core'], 3, max(1, f.get('core_first', 1))), c.shade(c.ellipse(52, 51, 5, 4.6), amb=0.5) + 0.15)   # the heart
    for x0 in (45, 49, 55, 59): c.paint(win & c.rect(x0, 40, x0 + 1.5, 62), bd, 0.25)                    # four ribs over the heart
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); cl = c.mat(cl_r, 2, max(1, f.get('claw_first', 1)))
    for (x0, x1) in ((28, 40), (80, 92)):                                                                 # the near legs: pillars of ice
        c.plane(c.poly([(x0, 62), (x1, 62), (x1 + 1, 92), (x0 - 1, 92)]), bd, FR, amb=amb, dl=dl)
        c.plane(c.poly([(x0, 62), (x0 + 4, 62), (x0 + 3, 92), (x0 - 1, 92)]), bd, LIT, amb=amb, dl=dl + 0.06)
        for k_ in range(3): c.paint(c.poly([(x0 + k_ * 4, 92), (x0 + 2 + k_ * 4, 92), (x0 + 1 + k_ * 4, 95)]), cl, 0.6)   # three ice claws
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); tk = c.mat(f['tusk'], 3, max(1, f.get('tusk_first', 1)))
    head = c.poly([(100, 40), (118, 40), (124, 52), (122, 64), (106, 66), (98, 54)])
    c.plane(head, bd, FR, amb=amb, dl=dl + 0.04)
    c.plane(head & c.poly([(100, 40), (118, 40), (120, 46), (100, 46)]), bd, LIT, amb=amb, dl=dl + 0.12)   # the heavy brow
    for (pts, d_) in (([(110, 62), (122, 70), (132, 66)], 0.0), ([(118, 60), (128, 64), (134, 58)], -0.12)):
        c.form(c.tube(pts, 4, 1.4), tk, amb=0.4, dl=d_)                                                  # the two tusks, sweeping forward
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.shard(hn, (104, 42), (100, 32), 4); c.shard(hn, (114, 41), (118, 31), 4)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.25)
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(108, 47), (109, 47), (116, 47), (117, 47)], ec)
    ic = C(sp_r, max(1, f.get('spike_first', 1)) + 1)
    for (x, l) in ((106, 4), (110, 6), (114, 5), (118, 3)): d.line([(x, 66), (x, 66 + l)], ic)             # the icicle beard
    return over_layer(img, d)


def boss_tundra(fi, f, base='cave'):
    kind = form_kind(f['name']); t = boss_look(ICECAVE, base, kind)
    s = Scene(t); s.band(-30, 210, t['dark'])
    s.fill(E(67, 30, 90, 60), t['wall'][0]); s.fill(E(60, 24, 60, 40), t['wall'][1])
    icicles(s, [(x, -24, 18 + (x * 7) % 22, 5 + (x % 3)) for x in range(-2, 138, 9)], t['ice'])
    for (x, w) in ((8, 14), (122, 16)):                                                                   # frozen waterfalls down the walls
        s.fill(RECT(x - w / 2.0, -24, x + w / 2.0, 96), t['ice'][1])
        for k_ in range(3): s.fill(RECT(x - w / 2.0 + 2 + k_ * 4, -24, x - w / 2.0 + 3 + k_ * 4, 90), t['ice'][2])
    s.fill(ridge_mask(lambda x: 92 + math.sin(x * 0.08)), t['floor'][0]); s.fill(ridge_mask(lambda x: 100), t['floor'][1])
    lifted(s, t)
    light_pool(s, 52, 50, 30, 26, k=1, rings=2)                                                          # the heart's warm light, the only warm thing
    cr = glacier_creature(f, t)
    s.set(shadow_on(s.img(), 64, 94, 44, 3, k=1))
    s.over(cr)
    # the freezing breath: a cone from the mouth across the right side, pale and clean, frost motes in it
    br = POLY([(122, 58), (140, 48), (140, 84)])
    s.steps(br, 2)
    s.set(motes(s.img(), [(128, 60), (134, 66), (130, 72), (136, 56)], [C('foam', 1), C('light_cool', 2)], 'plus'))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 110) < 14 and abs(p[1] - 50) < 14
    return finish(s, t, kind, seed=137, avoid=av), (108, 50)


# =========================================================================== 118. The Cinder Tyrant: roaring as it charges out of a wall of fire
def tyrant_creature(f, t):
    """A tyrant lizard of cooled lava, 3/4 toward us, the head at the upper left roaring with its jaws wide, the body on a diagonal down to
    the lower right: two great hind legs (thigh, shin back, long foot forward, three clawed toes), the body level over the hips, the long
    heavy tail held off the ground, the absurdly small two-clawed arms; black basalt plates split by glowing cracks (belly and mouth the
    brightest), obsidian plates down the spine, a crown of five obsidian spikes on the skull."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 2); bl_r = f['belly']; sp_r = f['spike']; cl_r = f['claw']; ck_r = f['crack']
    layers = []
    c = PC(key=key); bd = c.mat(bd_r, 3, first); cl = c.mat(cl_r, 3, f.get('claw_first'))
    c.form(c.tube([(92, 60), (110, 64), (124, 70), (138, 72)], 16, 5), bd, amb=amb, dl=dl - 0.06)        # the heavy tail, held off the ground
    c.form(c.limbm([(80, 70), (90, 82), (84, 92), (92, 96)], [14, 9, 7, 6]), bd, amb=amb, dl=dl - 0.2)  # the far hind leg
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(bl_r, 3, f.get('belly_first')); sp = c.mat(sp_r, 3, f.get('spike_first'))
    for (bx, by, tx, ty, w) in ((56, 30, 58, 18, 6), (66, 34, 70, 22, 6), (76, 40, 82, 30, 5), (86, 48, 94, 40, 5)):
        c.shard(sp, (bx, by), (tx, ty), w, amb=0.4)                                                       # obsidian plates down the spine
    body = c.rell(68, 54, 24, 17, 30) | c.ellipse(82, 64, 15, 14)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & c.rell(58, 64, 16, 8, 40), bl, 0.75)                                                   # the molten belly
    c.form(c.limbm([(54, 60), (48, 66), (44, 64)], [4, 3, 2.4]), bd, amb=amb, dl=dl)                     # the small arm, two claws
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); cl = c.mat(cl_r, 3, f.get('claw_first'))
    c.form(c.ellipse(70, 70, 13, 11), bd, amb=amb, dl=dl)                                                 # the near thigh
    c.form(c.limbm([(72, 76), (80, 86), (72, 94), (64, 96)], [13, 9, 7, 6]), bd, amb=amb, dl=dl)        # shin back, the long foot forward
    for dx in (-6, -2, 2): c.paint(c.poly([(60 + dx, 95), (56 + dx, 98), (62 + dx, 98)]), cl, 0.6)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); sp = c.mat(sp_r, 3, f.get('spike_first')); mw = c.mat(f['maw'], 3, f.get('maw_first'))
    for i in range(5): c.shard(sp, (30 + i * 5, 18 - i * 0.6), (28 + i * 6, 6 - (2 if i == 2 else 0)), 4.2, amb=0.4)   # the crown of five spikes
    skull = c.poly([(20, 22), (52, 16), (60, 26), (54, 34), (30, 34), (16, 30)])
    c.form(skull, bd, amb=amb, dl=dl + 0.04)
    jaw = c.poly([(22, 44), (48, 40), (58, 36), (60, 46), (40, 54), (20, 52)])
    c.form(jaw, bd, amb=amb, dl=dl - 0.02)
    mouth = c.poly([(18, 32), (54, 33), (58, 37), (48, 41), (20, 44)])
    c.paint(mouth, mw, 0.75)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye']); tc = C('salt', 4) if f['maw'] != 'ice' else C('foam', 2)
    d.dots([(46, 24), (47, 24), (48, 24)], ec)
    for x in range(22, 52, 4): d.dots([(x, 34), (x, 35)], tc); d.dots([(x + 2, 42), (x + 2, 41)], tc)     # long teeth
    ckc = C(ck_r, 3) if nsteps(ck_r) > 3 else C(ck_r, -1)
    for pts in ([(60, 44), (64, 50), (62, 56)], [(74, 48), (78, 54)], [(84, 58), (88, 64), (86, 70)], [(68, 66), (72, 72)], [(100, 64), (106, 66)], [(30, 26), (36, 28)]): d.line(pts, ckc)
    return over_layer(img, d)


def boss_volcanic(fi, f, base='lava'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind) if kind != 'dusk' else dict(look(EMBER, 'night', 'dusk'))
    s = Scene(t); sky(s, 60, t['sky'], seed=6)
    # the Cinder Vents: the wall of fire it has charged out of, burning fissures, smoke
    for i, x in enumerate(range(-4, 140, 10)):
        h = 36 + 14 * math.sin(i * 1.7)
        flame(s, x + 5, 62, h, 14, lean=2 * math.sin(i), outer=1, inner=2, core=3)
    s.band(60, 210, t['gnd'][0])
    for pts in ([(-4, 76), (30, 70), (60, 80)], [(70, 92), (110, 84), (140, 90)]): s.line(pts, t['lava'][2])
    lifted(s, t)
    cr = tyrant_creature(f, t)
    s.set(shadow_on(s.img(), 76, 97, 40, 3, k=1))
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 38) < 22 and abs(p[1] - 32) < 14
    return finish(s, t, kind, seed=139, avoid=av), (40, 32)


# =========================================================================== 119. The Prism Sovereign: raising the sceptre, splitting the light
def sovereign_creature(f, t, cx=67):
    """The crowned crystal sovereign head-on and nearly symmetric, NO legs: a gown of long shards from a narrow waist to the floor, a
    faceted torso with a rose gem, three shards on each shoulder, long thin arms (the near hand raising the sceptre taller than itself,
    topped by a double-pointed prism), a halo of NINE shards behind the head, a small white faceted head with two slanting eyes and no
    mouth, a five-point gold crown."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1)
    layers = []
    c = PC(key=key); cl = c.mat(f['collar'], 3, f.get('collar_first'))
    for i in range(9):                                                                                   # the halo of nine shards behind the head
        a = math.radians(-90 + (i - 4) * 22); c.shard(cl, (cx + math.cos(a) * 6, 24 + math.sin(a) * 6), (cx + math.cos(a) * 26, 24 + math.sin(a) * 24), 6, amb=0.45)
    layers.append(layer(c))
    c = PC(key=key); b1 = c.mat(f['band1'], 3, f.get('band1_first')); b2 = c.mat(f['band2'], 3, f.get('band2_first')); bd = c.mat(bd_r, 3, first)
    for i in range(-4, 5):                                                                               # the gown: long shards from the waist to the floor
        x0 = cx + i * 2.4; x1 = cx + i * 7.2; m = [b1, b2, bd][i % 3]
        c.shard(m, (x0, 54), (x1, 98), 8, amb=0.4)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); sk = c.mat(f['skin'], 3, f.get('skin_first')); cl = c.mat(f['collar'], 3, f.get('collar_first'))
    torso = c.poly([(cx - 10, 34), (cx + 10, 34), (cx + 6, 54), (cx - 6, 54)])
    c.plane(torso, bd, (0.1, 0, 1), amb=amb, dl=dl); c.plane(torso & c.poly([(cx - 10, 34), (cx, 34), (cx, 54), (cx - 6, 54)]), bd, (-0.7, -0.4, 0.5), amb=amb, dl=dl)
    c.paint(c.poly([(cx, 40), (cx + 3, 44), (cx, 48), (cx - 3, 44)]), c.mat('crystal_pink' if f['name'] != 'Storm' else 'petal_yellow', 3, 2), 0.8)   # the rose gem
    for sgn in (-1, 1):
        for k_ in range(3): c.shard(cl, (cx + sgn * (8 + k_ * 3), 35), (cx + sgn * (12 + k_ * 5), 24 - k_ * 2), 4, amb=0.45)   # three shards on each shoulder
    c.form(c.limbm([(cx - 10, 36), (cx - 18, 46), (cx - 14, 56)], [3.4, 3, 2.6]), sk, amb=amb, dl=dl)        # the far arm, down at its side
    c.form(c.limbm([(cx + 10, 36), (cx + 20, 30), (cx + 24, 20)], [3.4, 3, 2.6]), sk, amb=amb, dl=dl)        # the near arm, raising the sceptre
    layers.append(layer(c))
    c = PC(key=key); st = c.mat(f['staff'], 3, f.get('staff_first')); pr = c.mat(f['prism'], 3, f.get('prism_first')); cr = c.mat(f['crown'], 3, f.get('crown_first'))
    c.paint(c.rect(cx + 23, -14, cx + 26, 98), st, 0.6); c.paint(c.rect(cx + 23, -14, cx + 24, 98), st, 0.85)       # the sceptre, taller than itself
    c.form(c.ellipse(cx + 24.5, 19, 3.4, 3), c.mat(f['skin'], 3, f.get('skin_first')), amb=amb)          # the hand on it
    c.shard(pr, (cx + 24.5, -14), (cx + 24.5, -26), 8, amb=0.5); c.shard(pr, (cx + 24.5, -14), (cx + 24.5, -4), 8, amb=0.5)   # the double-pointed prism
    head = c.poly([(cx - 6, 18), (cx, 14), (cx + 6, 18), (cx + 5, 28), (cx, 31), (cx - 5, 28)])
    c.plane(head, c.mat('salt', 3, 2), (0.1, 0, 1), amb=0.4); c.plane(head & c.poly([(cx - 6, 18), (cx, 14), (cx, 31), (cx - 5, 28)]), c.mat('salt', 3, 2), (-0.7, -0.4, 0.5), amb=0.4)
    crown = c.poly([(cx - 7, 16), (cx - 7, 8), (cx - 5, 12), (cx - 3, 6), (cx - 1, 11), (cx, 4), (cx + 1, 11), (cx + 3, 6), (cx + 5, 12), (cx + 7, 8), (cx + 7, 16)])
    c.form(crown, cr, amb=0.4, dl=0.04)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.25)
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(cx - 4, 21), (cx - 3, 22), (cx - 2, 22)], ec); d.dots([(cx + 4, 21), (cx + 3, 22), (cx + 2, 22)], ec)
    return over_layer(img, d)


def boss_crystal(fi, f, base='cave'):
    kind = form_kind(f['name']); t = look(GLIM, base, kind)
    s = Scene(t); s.band(-30, 210, t['sky'][0][0])
    for (x, w) in ((10, 16), (124, 16), (34, 10), (100, 10)):                                             # the throne cavern's crystal pillars
        crystals(s, [(x, 104, x + (2 if x < 67 else -2), -26, w)], 'crystal_violet' if t['name'] != 'gold' else 'magic_gold', (0, 1, 2))
    s.fill(ridge_mask(lambda x: 92), t['gnd'][1]); s.fill(ridge_mask(lambda x: 98), t['gnd'][0])
    lifted(s, t)
    # the split light: the sceptre's white beam broken by the prism into a fan of coloured beams sweeping to both upper corners
    px, py = 91.5, -14
    bands = ['petal_red', 'cloth_orange', 'petal_yellow', 'magic_green', 'petal_blue', 'petal_violet']
    for sgn in (-1, 1):
        for i, rmp in enumerate(bands):
            a0 = math.pi * (1.0 if sgn < 0 else 0.0) + sgn * (0.10 + i * 0.07) * -1; a1 = a0 + sgn * -0.06
            m = POLY([(px, py), (px + 160 * math.cos(a0), py + 160 * math.sin(a0) + 40), (px + 160 * math.cos(a1), py + 160 * math.sin(a1) + 40)])
            s.set(to_ramp(s.img(), m, rmp, shift=1))
    cr = sovereign_creature(f, t)
    s.over(cr)
    s.fill(E(px, py, 2.4, 2.4), C('salt', 4))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 67) < 14 and abs(p[1] - 22) < 12
    return finish(s, t, kind, seed=149, avoid=av), (67, 24)


# =========================================================================== 111. The Iron Warden: blocking the gate corridor
def warden_creature(f, t, cx=67):
    """A giant of black riveted iron head-on, filling the corridor: two short bollard legs, the boiler body barred with SEVEN upright bars
    over a blue light with a square padlock on the middle bars, huge round shoulders, drum arms with anvil fists slammed together in
    front, a broken chain at each wrist, a small bucket helm with one glowing slit, a ring of keys at the hip, rust at the joints."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); gl_r = f['glow']; rs_r = f['rust']; hn_r = f.get('horn', bd_r)
    layers = []
    c = PC(key=key); bd = c.mat(bd_r, 3, first)
    for sgn in (-1, 1): c.form(c.rect(cx + sgn * 12 - 7, 74, cx + sgn * 12 + 7, 96), bd, amb=amb, dl=dl - 0.06)   # bollard legs
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); gl = c.mat(gl_r, 3, f.get('glow_first'))
    body = c.ellipse(cx, 52, 30, 26)
    c.form(body, bd, amb=amb, dl=dl)
    cage = c.rrect(cx - 16, 38, cx + 16, 70, 3)
    c.paint(cage, c.mat('ink', 2, 1), 0.3)                                                               # the dark inside of the cage
    c.paint(c.ellipse(cx, 56, 11, 12) & cage, gl, 0.55); c.paint(c.ellipse(cx, 56, 6, 7) & cage, gl, 0.95)   # the blue light deep in it
    for i in range(7): c.paint(c.rect(cx - 15 + i * 5, 38, cx - 13 + i * 5, 70), bd, 0.5)                  # the seven bars
    c.paint(c.rect(cx - 5, 50, cx + 5, 60), c.mat('brass', 3, 1), 0.7)                                   # the padlock on the middle bars
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); hn = c.mat(hn_r, 3, f.get('horn_first'))
    for sgn in (-1, 1):
        c.form(c.ellipse(cx + sgn * 30, 38, 13, 11), bd, amb=amb, dl=dl + 0.04)                           # huge round shoulders
        c.form(c.limbm([(cx + sgn * 34, 40), (cx + sgn * 30, 58), (cx + sgn * 14, 70)], [14, 12, 11]), bd, amb=amb, dl=dl)   # drum arms
        c.form(c.rect(cx + sgn * 8 - 9, 64, cx + sgn * 8 + 9, 80), bd, amb=amb, dl=dl + 0.06)             # anvil fists, slammed together
    helm = c.rrect(cx - 8, 10, cx + 8, 28, 2)
    c.form(helm, bd, amb=amb, dl=dl + 0.06)
    c.shard(hn, (cx + 4, 12), (cx + 10, 2), 4, amb=0.4)                                                   # the helm's horn
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.25)
    d = PC(key=key); gc = C(gl_r, min(nsteps(gl_r) - 1, f.get('glow_first', 2) + 2)); rv = PAL.lighter(C(bd_r, first + 1), 1); rc = C(rs_r, f.get('rust_first', 1) + 1)
    d.line([(cx - 5, 18), (cx + 5, 18)], gc)                                                              # the one glowing slit
    for (x, y) in ((cx - 24, 40), (cx + 24, 40), (cx - 26, 52), (cx + 26, 52), (cx - 20, 64), (cx + 20, 64), (cx - 6, 12), (cx + 6, 12)): d.dot(x, y, rv)   # rivets
    for (x, y) in ((cx - 40, 46), (cx + 38, 44), (cx - 14, 76), (cx + 12, 78)): d.dots([(x, y), (x + 1, y), (x, y + 1)], rc)   # rust at the joints
    cc = C('iron', 3)
    for sgn in (-1, 1):                                                                                   # a broken chain hanging from each wrist, link to link
        for k_ in range(4): d.dots([(cx + sgn * (18 + k_ * 3), 76 + k_ * 4), (cx + sgn * (19 + k_ * 3), 77 + k_ * 4), (cx + sgn * (18 + k_ * 3), 78 + k_ * 4)], cc)
    d.dots([(cx + 22, 70), (cx + 24, 71), (cx + 23, 73), (cx + 25, 72)], C('brass', 4))                  # the ring of keys at the hip
    return over_layer(img, d)


def boss_iron_warden(fi, f, base='torch'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = Scene(t); s.band(-30, 210, t['dark'])
    blocks(s, 0, -30, 134, 70, t['wall'], seed=21)
    for x in range(4, 134, 10): s.fill(RECT(x, -30, x + 3, 70), C('iron', 1)); s.fill(RECT(x, -30, x + 1, 70), C('iron', 2))   # the iron bars of the gate hall
    floor(s, 70, t['floor'])
    for (x, y) in ((30, 80), (90, 86), (60, 96)): s.fill(E(x, y, 8, 1.4), C('water', 2))                  # wet stone
    lifted(s, t)
    if t['name'] != 'dusk':
        for x in (10, 124): torch(s, x, 20, t)
    gl = f['glow']; light_pool(s, 67, 66, 44, 30, k=1, rings=2)
    cr = warden_creature(f, t)
    s.over(cr, 0, 10)                                                                                     # close: it fills the corridor, its feet past the frame
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 67) < 12 and abs(p[1] - 28) < 10
    return finish(s, t, kind, seed=151, avoid=av), (67, 36)


# =========================================================================== 112. The Deep Wyrm: rising out of a magma lake, roaring
def wyrm_creature(f, t):
    """A limbless dragon rising out of the lake, facing right: the great coils in the lake along the bottom, the front rising in a tall S,
    tall back-swept spines joined by a glowing web, pale belly plates, the dragon head big and near (a hinged jaw open in a roar, fire in
    the throat), bony brow ridges, two long horns sweeping back and two smaller below, two trailing barbels; glowing cracks in the hide."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); bl_r = f['belly']; sp_r = f['spike']; hn_r = f['horn']; fn_r = f.get('fin', sp_r)
    layers = []
    c = PC(key=key); bd = c.mat(bd_r, 3, first)
    c.form(c.tube([(4, 92), (20, 86), (40, 90), (58, 86)], 16, 14), bd, amb=amb, dl=dl - 0.1)           # the far coil in the lake
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(bl_r, 3, f.get('belly_first')); fn = c.mat(fn_r, 3, f.get('fin_first')); sp = c.mat(sp_r, 3, f.get('spike_first'))
    spine = [(60, 92), (52, 74), (48, 56), (54, 40), (66, 30), (78, 26)]
    q = c.curve(spine, 10)
    for i in range(6, len(q) - 4, 8):                                                                     # the back-swept spines joined by a web
        x, y = q[i]; c.form(c.poly([(x - 2, y), (x - 12, y - 10), (x - 6, y - 12), (x + 2, y - 4)]), fn, amb=0.5, dl=0.06)
        c.shard(sp, (x - 2, y - 1), (x - 13, y - 12), 3, amb=0.45)
    neck = c.tube(spine, 18, 13)
    L = c.shade(neck, amb=amb); c.paint(neck, bd, L, dl)
    c.paint(neck & c.tube([(66, 92), (58, 74), (56, 56), (60, 44), (70, 36)], 7, 5), bl, L, dl + 0.1)    # pale belly plates
    for i in range(10, len(q) - 4, 6): c.paint(neck & c.ellipse(q[i][0] + 6, q[i][1] + 4, 3, 0.8), bd, 0.3)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first)
    c.form(c.tube([(56, 96), (80, 90), (104, 94), (128, 90)], 18, 12), bd, amb=amb, dl=dl)               # the near coil in front
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); hn = c.mat(hn_r, 3, f.get('horn_first')); mw = c.mat(f['maw'], 3, f.get('maw_first'))
    for (pts, w0, d_) in (([(80, 16), (72, 8), (60, 4), (50, 6)], 5, 0.0), ([(84, 14), (80, 2), (72, -6)], 5, -0.12), ([(84, 26), (76, 24), (70, 26)], 3, 0.0), ([(88, 24), (84, 18)], 3, -0.12)):
        c.form(c.tube(pts, w0, 1.4), hn, amb=0.4, dl=d_)                                                   # two long horns, two smaller below
    skull = c.poly([(76, 14), (96, 12), (112, 18), (120, 24), (112, 28), (96, 26), (80, 30)])
    c.form(skull, bd, amb=amb, dl=dl + 0.04)
    jaw = c.poly([(80, 34), (98, 38), (116, 46), (112, 50), (94, 46), (78, 40)])
    c.form(jaw, bd, amb=amb, dl=dl - 0.04)
    c.paint(c.poly([(84, 28), (112, 28), (116, 44), (98, 37), (82, 33)]), mw, 0.8)                        # the open mouth, fire in the throat
    c.form(c.ellipse(90, 18, 7, 3), bd, amb=amb, dl=dl + 0.12)                                            # the bony brow ridge
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye']); tc = C('salt', 4)
    d.dots([(92, 20), (93, 20), (94, 20)], ec)
    for x in range(96, 114, 4): d.dots([(x, 28), (x, 29)], tc); d.dots([(x - 1, 40 + (x - 96) * 0.3), (x - 1, 39 + (x - 96) * 0.3)], tc)
    d.line([(112, 28), (118, 34), (122, 42)], C(bd_r, first)); d.line([(108, 48), (112, 56), (110, 62)], C(bd_r, first))   # two trailing barbels
    return over_layer(img, d)


def boss_wyrm(fi, f, base='lava'):
    kind = form_kind(f['name']); t = look(EMBER, base, kind) if kind != 'dusk' else dict(look(EMBER, 'night', 'dusk'))
    pool = f.get('pool', 'lava')
    s = Scene(t); s.band(-30, 210, C('basalt', 0) if t['name'] != 'gold' else C('clay', 1))
    for (x, w) in ((6, 12), (24, 9), (114, 12), (128, 9)):                                               # basalt columns
        s.fill(RECT(x - w / 2.0, -30, x + w / 2.0, 80), C('basalt', 1) if t['name'] != 'gold' else C('clay', 2)); s.fill(RECT(x - w / 2.0, -30, x - w / 6.0, 80), C('basalt', 2) if t['name'] != 'gold' else C('clay', 3))
    for x in (40, 96): s.fill(RECT(x - 3, -30, x + 3, 80), C(pool, 2)); s.fill(RECT(x - 1, -30, x + 1, 80), C(pool, min(nsteps(pool) - 1, 4)))   # lava falls
    s.fill(ridge_mask(lambda x: 80 + math.sin(x * 0.1)), C(pool, 1)); s.fill(ridge_mask(lambda x: 88 + math.sin(x * 0.1 + 1)), C(pool, 2))
    lifted(s, t)
    light_pool(s, 67, 82, 70, 30, k=1, rings=2)
    cr = wyrm_creature(f, t)
    s.over(cr)
    for (x, y) in ((20, 98), (60, 100), (100, 102), (124, 98)): s.line([(x, y), (x + 6, y)], C(pool, min(nsteps(pool) - 1, 4)))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 98) < 18 and abs(p[1] - 26) < 14
    return finish(s, t, kind, seed=157, avoid=av), (96, 28)


# =========================================================================== 113. The Pale Scholar: mid-lecture, snow lifting off the book
def owl_creature(f, t, cx=76):
    """The ghost of a great owl, 3/4 toward us and facing left: the HEART-shaped white face disc, two dark hollow eyes with a cold light
    deep in each, a small hooked beak, thin round spectacles, the square scholar's cap with its tassel; the folded wings hanging like gown
    sleeves in three tiers of ragged feathers, one wing tip raised mid-lecture; an open BOOK held to the chest by the other; feathered
    legs with long talons under the ragged hem."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); bl_r = f['belly']; wg_r = f['wing']
    layers = []
    c = PC(key=key); wg = c.mat(wg_r, 3, max(1, f.get('wing_first', 1))); bd = c.mat(bd_r, 3, first)
    body = c.poly([(cx - 16, 34), (cx + 16, 34), (cx + 22, 70), (cx + 18, 92), (cx + 12, 88), (cx + 6, 94), (cx, 88), (cx - 6, 94), (cx - 12, 88), (cx - 18, 92), (cx - 22, 70)])
    c.form(body, bd, amb=amb, dl=dl)
    c.form(c.ellipse(cx, 58, 12, 16), c.mat(bl_r, 3, f.get('belly_first')), amb=amb, dl=dl + 0.06)       # the pale breast
    for (x, y) in ((cx - 8, 52), (cx, 50), (cx + 8, 52), (cx - 4, 60), (cx + 4, 60), (cx, 68)): c.paint(c.ellipse(x, y, 2.4, 0.8), bd, 0.45)   # barring
    for tier in range(3):                                                                                 # the far wing: three tiers of ragged feathers, hanging
        y0 = 38 + tier * 14
        c.form(c.poly([(cx + 14, y0), (cx + 26, y0 + 4), (cx + 28, y0 + 16), (cx + 24, y0 + 14), (cx + 22, y0 + 18), (cx + 16, y0 + 14)]), wg, amb=amb, dl=dl - 0.1 - tier * 0.04)
    layers.append(layer(c))
    c = PC(key=key); bk = c.mat(f['book'], 3, f.get('book_first')); pg = c.mat('ui_paper', 3, 2)
    c.form(c.poly([(cx - 4, 60), (cx + 14, 56), (cx + 16, 70), (cx - 2, 74)]), bk, amb=amb, dl=dl)        # the open book held to the chest
    c.paint(c.poly([(cx - 2, 59), (cx + 6, 57.5), (cx + 7, 68), (cx, 71)]), pg, 0.8); c.paint(c.poly([(cx + 7, 57.5), (cx + 13, 56.5), (cx + 14, 67), (cx + 7, 68)]), pg, 0.6)
    wg = c.mat(wg_r, 3, max(1, f.get('wing_first', 1)))
    c.form(c.poly([(cx + 8, 42), (cx + 18, 52), (cx + 18, 68), (cx + 12, 72), (cx + 10, 60)]), wg, amb=amb, dl=dl - 0.04)   # the wing holding it
    for tier in range(3):                                                                                 # the near wing, its tip raised mid-lecture
        c.form(c.poly([(cx - 14, 38), (cx - 22 - tier * 4, 30 - tier * 7), (cx - 30 - tier * 4, 22 - tier * 8), (cx - 26 - tier * 3, 34 - tier * 6), (cx - 18, 46)]), wg, amb=amb, dl=dl + 0.02 - tier * 0.03)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, first); bl = c.mat(bl_r, 3, f.get('belly_first')); cp = c.mat(f['cap'], 3, f.get('cap_first'))
    head = c.ellipse(cx - 2, 26, 15, 13)
    c.form(head, bd, amb=amb, dl=dl + 0.04)
    disc_ = c.poly([(cx - 2, 18), (cx - 8, 14), (cx - 14, 18), (cx - 14, 28), (cx - 2, 38), (cx + 10, 28), (cx + 10, 18), (cx + 4, 14)])
    c.form(disc_, bl, amb=amb + 0.1, dl=dl + 0.1)                                                          # the heart-shaped face disc
    c.paint(c.poly([(cx - 18, 13), (cx - 2, 7), (cx + 14, 13), (cx - 2, 19)]), cp, 0.6)                  # the square cap (a diamond seen from the front)
    c.paint(c.rect(cx - 10, 13, cx + 6, 17), cp, 0.35)
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'])
    d = PC(key=key); ec = C(*f['eye']); rg = C(f['eye_ring'], f.get('eye_ring_first', 2) + 1); sp = C('brass', 3) if f['name'] != 'Pale' else C('stone', 2)
    for ex in (cx - 9, cx + 3):
        d.dots([(ex, 24), (ex + 1, 24), (ex, 25), (ex + 1, 25), (ex, 26), (ex + 1, 26), (ex + 2, 25)], C('ink', 0)); d.dot(ex + 1, 25, rg)   # the hollow eyes, a cold light deep in each
        for (dx, dy) in ((-1, 23), (3, 23), (-2, 25), (4, 25), (-1, 27), (3, 27), (0, 22), (2, 22), (0, 28), (2, 28)): d.dot(ex + dx, dy, sp)   # thin round spectacles
    d.line([(cx - 4, 25), (cx, 25)], sp)
    d.dots([(cx - 2, 29), (cx - 1, 29), (cx - 2, 30), (cx - 1, 31)], C(*(f['beak'], f.get('beak_first', 2))))   # the small hooked beak
    d.line([(cx + 12, 13), (cx + 16, 18), (cx + 16, 24)], C(f['tassel'], f.get('tassel_first', 2) + 1))    # the tassel
    tc = C('ink', 2)
    for x in (cx - 8, cx - 5, cx + 4, cx + 7): d.line([(x, 92), (x - 1, 96)], tc)                         # talons under the hem
    return over_layer(img, d)


def boss_lich_owl(fi, f, base='night'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = Scene(t); s.band(-30, 210, t['wall'][0])
    blocks(s, 0, -30, 134, 76, t['wall'], seed=31)
    win = RECT(14, -20, 44, 50) | E(29, -20, 15, 14)                                                      # the tall broken window, snow drifting in
    s.fill(win, t['sky'][0][0] if 'sky' in t else C('cloth_navy', 1)); s.fill(win & ~grow_down(win, 6), PAL.lighter(t['wall'][2], 1))
    s.fill(POLY([(32, -20), (44, -20), (44, 10), (36, 2)]), t['wall'][1])                                  # the broken corner of the window
    if 'moon' in t: disc(s, 24, -6, 5, t['moon'])
    floor(s, 76, t['floor'])
    for (x, y) in ((8, 92), (40, 86), (110, 88)):                                                         # frosted desks in rows
        s.fill(RECT(x - 10, y - 6, x + 10, y - 3), C('wood_dark', 2)); s.fill(RECT(x - 10, y - 7, x + 10, y - 6), C('snow', 5)); s.fill(RECT(x - 8, y - 3, x - 6, y + 4), C('wood_dark', 1)); s.fill(RECT(x + 6, y - 3, x + 8, y + 4), C('wood_dark', 1))
    lifted(s, t)
    shaft(s, 29, 30, 60, 50, -20, 100, k=1)
    cr = owl_creature(f, t)
    s.over(cr)
    s.set(motes(s.img(), [(70, 50), (62, 40), (56, 30), (50, 20), (66, 34), (58, 46), (46, 12), (74, 42)], [C('snow', 7), C('foam', 1)], 'flake'))   # snow lifting off the book in a slow swirl
    s.set(flakes(s.img(), (14, -20, 50, 80), 10, [C('snow', 6), C('snow', 7)], seed=4, min_d=9))
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 72) < 18 and abs(p[1] - 26) < 14
    return finish(s, t, kind, seed=163, avoid=av), (74, 26)


# =========================================================================== 125. The Hollow King: rising from its throne, reaching for us
def king_creature(f, t, cx=67):
    """A crowned giant in ruined royal armour with nothing inside, head-on: NO legs, the long dark robe to a ragged hem; the breastplate torn
    open over an empty dark with a golden light inside; layered gold-edged pauldrons; plated arms with three-clawed gauntlets, the right
    holding the tall gold ringed sceptre, the left reaching toward us; the floor-length cloak; the empty mail hood with two lights under a
    tall gold crown of SEVEN spikes."""
    key = t['key']; dl = t['dl']; amb = t['amb']
    bd_r = f['body']; first = f.get('first', 1); cp_r = f['cape']; tr_r = f['trim']; cr_r = f['crown']; gl_r = f['glow']; st_r = f['staff']
    layers = []
    c = PC(key=key); cp = c.mat(cp_r, 3, max(1, f.get('cape_first', 1))); tr = c.mat(tr_r, 3, max(1, f.get('trim_first', 1)))
    cloak = c.poly([(cx - 30, 30), (cx + 30, 30), (cx + 42, 100), (cx - 42, 100)])
    c.form(cloak, cp, amb=amb, dl=dl - 0.08)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, max(1, first)); tr = c.mat(tr_r, 3, max(1, f.get('trim_first', 1))); gl = c.mat(gl_r, 3, max(1, f.get('glow_first', 2)))
    hem = [(cx + 26, 100), (cx + 20, 94), (cx + 14, 100), (cx + 6, 95), (cx, 100), (cx - 6, 95), (cx - 14, 100), (cx - 20, 94), (cx - 26, 100)]
    robe = c.poly([(cx - 16, 40), (cx + 16, 40), (cx + 26, 100)] + hem)
    c.form(robe, bd, amb=amb, dl=dl)
    c.paint(robe & (c.rect(cx - 2, 60, cx + 2, 100)), tr, 0.7)                                             # the robe's gold edge
    chest = c.poly([(cx - 14, 32), (cx + 14, 32), (cx + 12, 54), (cx - 12, 54)])
    c.form(chest, bd, amb=amb, dl=dl + 0.04)
    tear = c.poly([(cx - 4, 36), (cx + 5, 38), (cx + 3, 46), (cx + 6, 50), (cx - 3, 52), (cx - 6, 44)])
    c.paint(tear, c.mat('ink', 2, 0), 0.1); c.paint(tear & c.ellipse(cx, 45, 3, 4), gl, 0.85)               # the empty dark, a golden light inside
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(bd_r, 3, max(1, first)); tr = c.mat(tr_r, 3, max(1, f.get('trim_first', 1))); st = c.mat(st_r, 3, max(1, f.get('staff_first', 2)))
    c.paint(c.rect(cx + 31, -20, cx + 34, 100), st, 0.6); c.paint(c.rect(cx + 31, -20, cx + 32, 100), st, 0.9)       # the tall gold sceptre
    c.form(c.ellipse(cx + 32.5, -20, 6, 6) & ~c.ellipse(cx + 32.5, -20, 3, 3), st, amb=0.4)               # its ring
    for sgn in (-1, 1):
        for k_ in range(2): c.form(c.ellipse(cx + sgn * (18 + k_ * 3), 32 + k_ * 5, 12 - k_ * 2, 7 - k_), bd, amb=amb, dl=dl + 0.04 - k_ * 0.04)   # layered pauldrons
        c.paint(c.ellipse(cx + sgn * 18, 32, 12, 7) & ~c.ellipse(cx + sgn * 18, 32.6, 10.6, 5.8), tr, 0.7)
    c.form(c.limbm([(cx + 24, 40), (cx + 30, 52), (cx + 32, 58)], [8, 7, 6]), bd, amb=amb, dl=dl)           # the right arm, to the sceptre
    c.form(c.ellipse(cx + 32.5, 58, 4.6, 4), bd, amb=amb, dl=dl + 0.06)
    c.form(c.limbm([(cx - 24, 40), (cx - 30, 54), (cx - 24, 66)], [8, 7, 7]), bd, amb=amb, dl=dl + 0.04)    # the left arm, reaching to us
    hand = c.ellipse(cx - 22, 70, 7, 6)
    c.form(hand, bd, amb=amb, dl=dl + 0.1)
    for dx in (-6, -1, 4): c.form(c.limbm([(cx - 22 + dx, 74), (cx - 22 + dx * 1.3, 82)], [2.6, 1.8]), bd, amb=amb, dl=dl + 0.1)   # three claws
    hood = c.ellipse(cx, 22, 11, 12)
    c.form(hood, bd, amb=amb, dl=dl + 0.02); c.paint(c.ellipse(cx, 24, 7, 8), c.mat('ink', 2, 0), 0.1)    # the empty mail hood
    cr = c.mat(cr_r, 3, max(1, f.get('crown_first', 2)))
    crown = c.poly([(cx - 12, 12), (cx - 12, 2), (cx - 10, 7), (cx - 8, -2), (cx - 5, 6), (cx - 3, -6), (cx, 4) , (cx, -10), (cx, 4), (cx + 3, -6), (cx + 5, 6), (cx + 8, -2),
                    (cx + 10, 7), (cx + 12, 2), (cx + 12, 12)])
    c.form(crown, cr, amb=0.4, dl=0.04)                                                                   # a tall crown of seven spikes
    layers.append(layer(c))
    img = creature(layers, rim=t['rim'], contrast=0.2)
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(cx - 4, 23), (cx - 3, 23), (cx + 3, 23), (cx + 4, 23)], ec)
    return over_layer(img, d)


def boss_final(fi, f, base='torch'):
    kind = form_kind(f['name']); t = ruin_look(base, kind)
    s = Scene(t); s.band(-30, 210, t['dark'])
    for i, (x, w) in enumerate(((10, 10), (30, 8), (46, 6), (88, 6), (104, 8), (124, 10))):              # pillars going back into the dark
        column(s, x, -30, 64 + i % 3 * 2, w, [PAL.darker(c_, 1) for c_ in t['wall']])
    floor(s, 64, t['floor'])
    for (x, y) in ((20, 72), (40, 70), (94, 70), (114, 72), (8, 82), (126, 82)):                          # the empty relic pedestals in two rows
        s.fill(RECT(x - 4, y - 8, x + 4, y), t['wall'][1]); s.fill(RECT(x - 5, y - 9, x + 5, y - 7), t['wall'][2])
    s.fill(RECT(46, 34, 88, 64), t['wall'][1]); s.fill(RECT(46, 30, 88, 36), t['wall'][2])                # the throne behind it
    lifted(s, t)
    if t['name'] != 'dusk':
        for x in (4, 130): torch(s, x, 10, t)
    light_pool(s, 67, 46, 40, 40, k=1, rings=2)
    cr = king_creature(f, t)
    s.over(cr)
    calm_bottom(s, 114, 1)
    av = lambda p: abs(p[0] - 67) < 14 and abs(p[1] - 22) < 14
    return finish(s, t, kind, seed=167, avoid=av), (67, 24)


PICS = {'boss_tundra': boss_tundra, 'boss_volcanic': boss_volcanic, 'boss_crystal': boss_crystal, 'boss_iron_warden': boss_iron_warden,
        'boss_wyrm': boss_wyrm, 'boss_lich_owl': boss_lich_owl, 'boss_final': boss_final}
