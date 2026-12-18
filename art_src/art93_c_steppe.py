# 0.92.2 new card pictures: the Galewind Steppe (Steppe Runner, Burrow Pup, Thunder Ram, Grass Viper, Storm Hawk, Plains Bison, Dust Devil,
# Standing Sentinel).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_meadow import dust_puffs, sock
from art93_c_c import storm_clouds, bolt


def grass_fg(s, f, mood, seed=4, xs=None):
    pt = Painter(seed=seed)
    g = ramp('grass_steppe', None) if mood not in ('night', 'dusk') else [PAL.darker(c, 1) for c in ramp('grass_steppe', None)]
    for x in (xs or (list(range(-4, 26, 3)) + list(range(108, 140, 3)))):
        h = 12 + (x * 7) % 10
        pt.add(tri((x - 1.5, 108), (x + 1.5, 108), (x + (x % 5) - 2, 108 - h)), g, thick=1.2, seam=False)
    s.over(pt.render())


def wind_lines(s, mood, n=9, seed=3):
    rng = np.random.RandomState(seed); c = C('cloth_white', 4) if mood != 'night' else C('light_cool', 2)
    for i in range(n):
        x = rng.uniform(-10, 120); y = rng.uniform(-10, 90); L = rng.uniform(10, 22)
        s.fill((s.xx > x) & (s.xx < x + L) & (np.abs(s.yy - y) < 0.5), c)


# ===================================================================== Steppe Runner: flat out in a gale sprint
def runner_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=181, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); lg = R(f, 'legs', -1); wg = R(f, 'wing'); nk = R(f, 'neck', -1, default=f['body'])
    bk = R(f, 'beak', -1); tl = R(f, 'tail', -1, default=f.get('wing')); tt = R(f, 'tail_tip', 0) if f.get('tail_tip') else None
    pt.add(limb([(60, 56), (64, 64), (70, 72), (80, 82)], [6.5, 4.2, 2.8, 2.6]), lg, bias=-0.15, thick=1.6)      # far leg reaching
    pt.add(limb([(40, 46), (24, 36), (8, 26)], [7, 6.4, 4.4]), tl, thick=2.4, marks=[(poly([(-10, 16), (14, 16), (14, 34), (-10, 34)]), tt, 0.0)] if tt else [])
    pt.add(blob([(36, 50), (44, 40), (60, 38), (72, 42), (76, 52), (68, 60), (50, 60), (40, 58)]), body, thick=9, fur=0.1, flow=180,
           marks=[(blob([(48, 56), (70, 54), (72, 60), (54, 62)]), bel, 0.2, 0.08)])
    pt.add(blob([(40, 48), (52, 42), (68, 44), (64, 52), (48, 54)]), wg, thick=3.4, fur=0.1, flow=180)
    pt.add(limb([(56, 56), (54, 64), (46, 72), (32, 76)], [7, 4.4, 3, 2.8]), lg, thick=1.6, seam='all')     # near leg kicked back
    pt.add(limb([(70, 44), (80, 36), (88, 30)], [8, 6, 5.5]), nk, seam=False, cast=False, fur=0.06, flow=330)
    pt.add(ell(90, 28, 6, 5), nk, thick=4, cast=False)
    pt.add(blob([(94, 26), (108, 28), (112, 30), (96, 31)]), bk, thick=1.4, cast=False)
    pt.add(blob([(84, 24), (82, 14), (88, 18), (90, 12), (92, 22)]), tl, thick=1.4, cast=False)                # crest blown back
    img = pt.render(); px = Px(img)
    eye_px(px, 90, 26, f, default=('petal_yellow', 3))
    px.line([(92, 27), (95, 27)], INK)
    for (x, y, d) in [(80, 82, 1), (32, 76, -1)]:                                                          # X-shaped feet, two toes forward, two back
        px.line([(x - 3 * d, y - 1), (x + 3 * d, y + 1)], lg[1]); px.line([(x - 3 * d, y + 1), (x + 3 * d, y - 1)], lg[0])
    extras(px, f, spine=[(48, 40), (58, 38)], head=(88, 22), hscale=0.6)
    place()
    return px.img()


def steppe_runner(fi, f):
    return card(f, 'steppe', runner_draw, (90, 27), glow=(62, 50, 40), horizon_y=62, shadow=(60, 88, 30, 2.5),
                fg=lambda s, f_, m: (wind_lines(s, m), dust_puffs(s, [(20, 86, 8), (8, 88, 6), (32, 88, 5)], m), grass_fg(s, f_, m)),
                avoid=lambda x, y: 82 < x < 112 and 18 < y < 34)


# ===================================================================== Burrow Pup: on watch at the mouth of its burrow
def pup_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=183, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0)
    pt.add(limb([(56, 84), (50, 88), (44, 86)], [6, 5, 4]), body, bias=-0.1)                                    # tail
    pt.add(blob([(50, 88), (48, 68), (52, 50), (62, 42), (74, 44), (80, 58), (80, 76), (76, 90), (62, 94)]), body, thick=12, fur=0.14, flow=270,
           marks=[(blob([(62, 54), (76, 56), (78, 76), (72, 90), (62, 88), (60, 70)]), bel, 0.25, 0.12)])
    pt.add(limb([(66, 58), (74, 62), (76, 66)], [4, 3.2, 3]), body, seam='all', bias=-0.06)                   # paws held at its chest
    pt.add(limb([(70, 58), (78, 60), (80, 64)], [4, 3.2, 3]), body, seam='all')
    pt.add(blob([(56, 40), (58, 30), (66, 26), (76, 28), (82, 36), (80, 44), (70, 46), (60, 46)]), body, thick=7,
           marks=[(blob([(72, 38), (83, 38), (80, 46), (70, 46)]), bel, 0.0, 0.08)])
    pt.add(ell(60, 30, 2.8, 3, 0), body, thick=1.6, cast=False, bias=-0.1)
    img = pt.render(); px = Px(img)
    eye_px(px, 72, 32, f, big=True, default=('cloth_brown', 0))
    px.stamp(81, 38, ['kk'], {'k': INK})
    px.stamp(79, 41, ['w.', 'w.'], {'w': WHITE})
    extras(px, f, spine=None, head=(66, 26), hscale=0.7)
    place()
    return px.img()


def burrow_bg(s, f, mood):
    g = ground_ramp('steppe', mood); d = ramp('dirt', None)
    s.fill((((s.xx - 64) / 34) ** 2 + ((s.yy - 96) / 8) ** 2) <= 1, d[3])
    s.fill((((s.xx - 64) / 22) ** 2 + ((s.yy - 94) / 4) ** 2) <= 1, d[0])
    for (x, y) in [(106, 74), (22, 72)]:                                                                       # two more peeking out
        s.fill((((s.xx - x) / 10) ** 2 + ((s.yy - y) / 3) ** 2) <= 1, d[2])
        s.fill((((s.xx - x) / 4) ** 2 + ((s.yy - y + 3) / 3.6) ** 2) <= 1, C(f['body'], 2))
        s.fill((np.abs(s.xx - x - 1.5) < 0.6) & (np.abs(s.yy - y + 4) < 0.6), INK)


def prairie_pup(fi, f):
    return card(f, 'steppe', pup_draw, (73, 33), glow=(64, 60, 36), horizon_y=62, bg=burrow_bg, fg=grass_fg,
                avoid=lambda x, y: 60 < x < 86 and 24 < y < 46)


# ===================================================================== Thunder Ram: the charge that sounds like thunder
def thunder_draw(f, rim):
    from art93_c_meadow import pram_draw
    g = dict(f); g['wool'] = f.get('fleece', 'slate'); g['wool_first'] = f.get('first', 2)
    g['face'] = f.get('face', 'ui_slate'); g.pop('first', None)
    return pram_draw(g, rim)


def thunder_bg(s, f, mood):
    storm_clouds(s, mood, -22, 36)
    px = Px(s.img()); lt = C(f.get('horn', 'petal_yellow'), -1)
    bolt(px, [(20, -20), (28, -6), (22, 6), (32, 22), (28, 34), (34, 52)], lt, C('petal_yellow', 2))
    a = px.a; s.a[a[..., 3] > 0] = a[a[..., 3] > 0, :3]


def thunder_ram(fi, f):
    return card(f, 'steppe', thunder_draw, (108, 57), glow=(64, 54, 42), horizon_y=62, shadow=(66, 93, 38, 3.5), bg=thunder_bg,
                fg=lambda s, f_, m: (dust_puffs(s, [(110, 92, 9), (122, 95, 7), (100, 95, 6)], m), grass_fg(s, f_, m)),
                avoid=lambda x, y: 96 < x < 120 and 48 < y < 70)


# ===================================================================== Grass Viper: rearing out of the long grass to strike
def viper_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=185, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark', 0)
    coil = [(20, 90), (34, 82), (54, 86), (72, 92), (88, 86), (90, 74), (80, 64), (72, 54), (74, 42), (84, 34), (94, 32)]
    marks = [(ell(x, y, 2.2, 1.6), dk, 0.0) for (x, y) in [(28, 85), (44, 83), (62, 89), (80, 90), (89, 80), (84, 68), (75, 58), (73, 47), (80, 37)]]
    pt.add(limb(coil, [3, 6, 8, 9, 9, 9, 8.5, 8, 7.5, 7, 6.5], n=8), body, thick=4, marks=marks +
           [(limb([(p[0] - 1.5, p[1] + 2.5) for p in coil[4:]], [2.4] * 7, n=8), bel, 0.0)])
    pt.add(blob([(88, 26), (96, 22), (106, 24), (112, 28), (106, 32), (96, 34), (88, 32)]), body, thick=5)          # head, lunging
    pt.add(blob([(96, 33), (104, 34), (110, 40), (104, 40), (97, 37)]), body, thick=2, bias=-0.06)                 # jaw dropped wide
    img = pt.render(); px = Px(img)
    eye_px(px, 98, 25, f, default=('cloth_yellow', 3))
    px.stamp(98, 32, ['mmmmmmmmmm', '.mmmmmmmm.', '..mmmmmm..'], {'m': C('petal_red', 1)})
    px.stamp(106, 31, ['w', 'w', 'w'], {'w': WHITE}); px.stamp(101, 31.5, ['w', 'w'], {'w': WHITE})
    px.line([(112, 30), (118, 32), (120, 30)], C('petal_red', 3)); px.dot(120, 33, C('petal_red', 3))
    extras(px, f, spine=[(76, 48), (80, 38)], head=(96, 22), hscale=0.6)
    place()
    return px.img()


def grass_viper(fi, f):
    return card(f, 'steppe', viper_draw, (98, 26), glow=(70, 54, 40), horizon_y=62,
                fg=lambda s, f_, m: grass_fg(s, f_, m, xs=list(range(-4, 60, 3)) + list(range(100, 140, 3))), avoid=lambda x, y: 88 < x < 116 and 18 < y < 40)


# ===================================================================== Storm Hawk: diving out of the storm, lightning on its wings
def hawk_draw(f, rim):
    place(rot=0, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=187, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wg = R(f, 'wing'); bd = R(f, 'band', -1); bk = R(f, 'beak', 0); ft = R(f, 'feet', 0)
    tl = R(f, 'tail', -1, default=f.get('wing'))
    cx, cy = 64, 50
    # diving straight at us: wings spread wide and raised in a V, primaries fingered, tail fanned below
    from art93_c_zfix import add_wing, feather_lines
    for side in (-1, 1):
        dl = -0.06 if side < 0 else 0.0
        add_wing(pt, (cx + side * 7, cy - 4), (cx + side * 30, cy - 26), (cx + side * 56, cy - 34), 20, wg, dl=dl, nf=7,
                 round_=0.3, flip=side > 0, prim=6, plen=0.7)
    pt.add(poly([(cx - 6, cy + 14), (cx - 14, cy + 34), (cx - 4, cy + 30), (cx, cy + 36), (cx + 4, cy + 30), (cx + 14, cy + 34), (cx + 6, cy + 14)]), tl, thick=3, bias=-0.08)
    pt.add(blob([(cx - 11, cy), (cx - 9, cy - 10), (cx, cy - 13), (cx + 9, cy - 10), (cx + 11, cy), (cx + 8, cy + 16), (cx, cy + 20), (cx - 8, cy + 16)]), body, thick=9,
           marks=[(blob([(cx - 7, cy + 2), (cx + 7, cy + 2), (cx + 5, cy + 16), (cx, cy + 19), (cx - 5, cy + 16)]), bel, 0.2, 0.1)])
    for side in (-1, 1):                                                                                        # talons thrust forward
        pt.add(limb([(cx + side * 5, cy + 14), (cx + side * 7, cy + 20), (cx + side * 8, cy + 23)], [3.4, 2.6, 2.6]), ft, thick=1.4, seam='all')
    pt.add(ell(cx, cy - 16, 8, 7.5), body, thick=5)                                                              # head
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') else C('cloth_yellow', 3)
    px.line([(cx - 7, cy - 20), (cx - 2, cy - 18)], INK); px.line([(cx + 2, cy - 18), (cx + 7, cy - 20)], INK)   # fierce brows
    px.stamp(cx - 6, cy - 18, ['ee', 'ek'], {'e': ey, 'k': INK}); px.stamp(cx + 4, cy - 18, ['ee', 'ke'], {'e': ey, 'k': INK})
    px.stamp(cx - 2, cy - 15, ['bbbb', 'bbbb', '.bb.', '.b..'], {'b': bk[2]})                                    # hooked beak
    for side in (-1, 1):
        for k in range(3): px.dot(cx + side * (6 + k), cy + 24, INK)
    place()
    px2 = Px(px.img()); lt = C('petal_yellow', 4)
    for pts in ([(8, 4), (16, 12), (10, 18), (20, 28)], [(110, 4), (118, 12), (112, 18), (122, 28)], [(114, 70), (120, 78), (114, 84)]):
        bolt(px2, pts, lt, C('magic_gold', 3))
    return px2.img()


def storm_hawk(fi, f):
    return card(f, 'steppe', hawk_draw, (64, 33), glow=(64, 50, 44), horizon_y=68, bg=lambda s, f_, m: storm_clouds(s, m, -22, 40),
                fg=lambda s, f_, m: (wind_lines(s, m, 12), grass_fg(s, f_, m)), avoid=lambda x, y: 52 < x < 76 and 24 < y < 44)


# ===================================================================== Plains Bison: at the head of the stampede
def bison_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=189, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); wl = R(f, 'wool', -1); fc = R(f, 'face', 0); hf = R(f, 'hoof', 0); hr = R(f, 'horn', -1)
    pt.add(limb([(38, 64), (40, 76), (32, 84), (30, 92)], [14, 8, 6, 5.6]), body, bias=-0.16); pt.add(ell(30, 93, 4, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(80, 66), (82, 78), (84, 86), (86, 92)], [13, 8, 6.4, 6]), wl, bias=-0.16); pt.add(ell(87, 93, 4, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(22, 56), (14, 60), (12, 70)], [3, 2.4, 3.6]), body, thick=1.4, fur=0.2)
    pt.add(blob([(18, 66), (22, 52), (36, 46), (50, 44), (62, 32), (78, 26), (92, 32), (98, 48), (96, 66), (80, 78), (50, 78), (28, 76)]), body, thick=18,
           fur=0.16, flow=170, marks=[(blob([(56, 36), (74, 26), (92, 32), (100, 50), (98, 70), (82, 80), (66, 72), (62, 50)]), wl, 0.35)])
    pt.add(limb([(46, 66), (50, 78), (42, 86), (40, 94)], [15, 8.5, 6.5, 6]), body, seam='all'); pt.add(ell(40, 95, 4.4, 2.2), hf, cast=False)
    pt.add(limb([(88, 66), (94, 78), (100, 86), (104, 92)], [14, 9, 7, 6.4]), wl, seam='all'); pt.add(ell(105, 93, 4.4, 2.2), hf, cast=False)
    pt.add(blob([(88, 44), (100, 42), (112, 50), (118, 62), (114, 72), (102, 72), (92, 62)]), fc, thick=9, fur=0.2, flow=80)    # head low
    pt.add(blob([(94, 66), (104, 70), (106, 80), (98, 82), (92, 74)]), wl, thick=3, fur=0.3, flow=90)                          # beard
    img = pt.render(); px = Px(img)
    horns(px, hr, (98, 46), (92, 36), w=3.6, back=((106, 46), (112, 38)))
    eye_px(px, 104, 54, f, default=('cloth_brown', 0))
    px.stamp(114, 66, ['kk', 'k.'], {'k': INK})
    extras(px, f, spine=[(54, 40), (64, 30), (76, 26), (88, 30)], head=None)
    place()
    return px.img()


def herd_bg(s, f, mood):
    sil = PAL.darker(mood_cols('steppe', mood)['far'], 2)
    for (x0, k) in [(14, 0.8), (36, 0.65), (118, 0.75)]:
        y0 = 62
        s.fill((((s.xx - x0) / (8 * k)) ** 2 + ((s.yy - y0 + 5 * k) / (4.4 * k)) ** 2) <= 1, sil)
        s.fill((((s.xx - x0 - 5 * k) / (4 * k)) ** 2 + ((s.yy - y0 + 7 * k) / (4 * k)) ** 2) <= 1, sil)
        for lx in (-5, -2, 2, 5): s.fill((np.abs(s.xx - x0 - lx * k) < 0.7) & (s.yy > y0 - 2 * k) & (s.yy < y0 + 1), sil)
    dust_puffs(s, [(20, 62, 16), (60, 64, 12), (110, 62, 14)], mood)


def plains_bison(fi, f):
    return card(f, 'steppe', bison_draw, (104, 54), glow=(64, 54, 46), horizon_y=60, shadow=(62, 95, 46, 4), bg=herd_bg,
                fg=lambda s, f_, m: (dust_puffs(s, [(18, 92, 10), (8, 96, 8)], m), grass_fg(s, f_, m)), avoid=lambda x, y: 92 < x < 120 and 42 < y < 72)


# ===================================================================== Dust Devil: a small, angry whirlwind
def devil_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=191, key=(-0.4, -0.8, 0.45), amb=0.25)
    body = R(f, 'body', main=True); bd = R(f, 'band', -2, default=f['body'])
    funnel = blob([(30, 12), (64, 6), (98, 12), (90, 30), (80, 50), (72, 70), (68, 86), (62, 94), (58, 86), (54, 68), (46, 48), (38, 30)])
    bands = []
    for k in range(7):
        y = 12 + k * 12; w = 32 * (1 - k / 8.5)
        bands.append((limb([(64 - w, y - 2), (64, y + 3), (64 + w, y - 2)], [2.6, 3.2, 2.6]), bd, 0.0))
    pt.add(funnel, body, thick=12, fur=0.12, flow=0, marks=bands)
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') else C('fire', 2)
    px.stamp(54, 28, ['eee..', '.eeee'], {'e': ey}); px.stamp(68, 28, ['..eee', 'eeee.'], {'e': ey})
    px.stamp(57, 36, ['kkkkkkkkk', '.kkkkkkk.'], {'k': PAL.darker(body[0], 1)})
    q = Painter(seed=192)                                                                                       # debris whirling round it
    for (x, y, r, c_) in [(24, 30, 2.4, 'stone'), (104, 40, 2.2, 'stone'), (30, 64, 1.8, 'leaf'), (96, 70, 2, 'grass_steppe'), (108, 18, 1.6, 'leaf')]:
        q.add(blob([(x - r, y), (x, y - r), (x + r, y + 0.5), (x, y + r)]), ramp(c_, None), thick=1.2, seam=False)
    paste_over(px, q.render())
    for k in range(5):
        y = 16 + k * 16; w = 36 * (1 - k / 7)
        px.line([(64 - w - 6, y + 1), (64 - w - 1, y - 1)], body[-1]); px.line([(64 + w + 1, y - 1), (64 + w + 6, y + 1)], body[-1])
    extras(px, f, spine=None, head=(60, 8))
    place()
    return px.img()


def dust_devil(fi, f):
    return card(f, 'steppe', devil_draw, (64, 30), glow=(64, 48, 44), horizon_y=66,
                fg=lambda s, f_, m: (dust_puffs(s, [(56, 96, 14), (74, 96, 12)], m), wind_lines(s, m), grass_fg(s, f_, m)), avoid=lambda x, y: 48 < x < 80 and 22 < y < 40)


# ===================================================================== Standing Sentinel: the old stone walking out of the storm
def sentinel_stone_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=193, key=(-0.4, -0.8, 0.45))
    st = R(f, 'stone', main=True); sm = R(f, 'seam', 0); gl = R(f, 'glow', 0); ms = R(f, 'moss', -1) if f.get('moss') else None
    pt.add(blob([(50, 84), (52, 96), (60, 98), (60, 82)]), st, bias=-0.14, flat=0.4)
    pt.add(ell(40, 40, 8, 9), st, bias=-0.12, flat=0.4, thick=6)                                                       # far arm: stacked stones
    pt.add(blob([(30, 48), (40, 48), (38, 64), (28, 64)]), st, bias=-0.12, flat=0.4, thick=6, seam='all')
    pt.add(blob([(24, 64), (38, 63), (39, 76), (35, 80), (25, 80), (22, 74)]), st, bias=-0.12, flat=0.4, thick=7, seam='all',
           marks=[(poly([(x - 0.6, 64), (x + 0.6, 64), (x + 0.6, 71), (x - 0.6, 71)]), sm, 0.0) for x in (27, 31, 35)])
    pt.add(blob([(44, 90), (42, 46), (46, 16), (58, 4), (74, 4), (84, 16), (86, 50), (84, 90), (64, 94)]), st, thick=16, flat=0.35,
           marks=[(poly([(44, 46), (86, 44), (86, 46), (44, 48)]), sm, 0.0), (poly([(44, 70), (86, 68), (86, 70), (44, 72)]), sm, 0.0)])
    pt.add(blob([(66, 84), (68, 98), (78, 98), (78, 82)]), st, flat=0.4)
    pt.add(ell(90, 38, 8, 9), st, flat=0.4, thick=6, seam='all')
    pt.add(blob([(92, 46), (102, 46), (106, 62), (96, 62)]), st, flat=0.4, thick=6, seam='all')
    pt.add(blob([(94, 62), (108, 61), (111, 74), (107, 79), (97, 79), (93, 72)]), st, flat=0.4, thick=7, seam='all',
           marks=[(poly([(x - 0.6, 62), (x + 0.6, 62), (x + 0.6, 69), (x - 0.6, 69)]), sm, 0.0) for x in (98, 102, 106)])
    img = pt.render(); px = Px(img)
    for (x, y) in [(56, 22), (70, 22)]: px.stamp(x, y, ['ggg', 'ghg'], {'g': gl[2], 'h': gl[-1]})
    for pts in ([(50, 56), (56, 62), (52, 70)], [(78, 54), (74, 62), (80, 66)]): px.line(pts, gl[-1])           # light glowing in its cracks
    if ms:
        q = Painter(seed=194); q.add(blob([(46, 14), (58, 4), (74, 4), (84, 14), (74, 12), (60, 12)]), ms, thick=2, fur=0.3, seam=False); paste_over(px, q.render())
    extras(px, f, spine=[(52, 8), (64, 4), (76, 8)], head=None)
    place()
    return px.img()


def stone_sentinel(fi, f):
    def bg(s, f_, m):
        storm_clouds(s, m, -22, 34)
        px = Px(s.img()); lt = C('petal_yellow', 4)
        bolt(px, [(108, -20), (114, -4), (108, 8), (118, 24), (112, 40)], lt, C('petal_yellow', 2))
        a = px.a; s.a[a[..., 3] > 0] = a[a[..., 3] > 0, :3]
    return card(f, 'steppe', sentinel_stone_draw, (63, 23), glow=(64, 44, 50), horizon_y=66, shadow=(64, 97, 30, 3.5), bg=bg, fg=grass_fg,
                avoid=lambda x, y: 50 < x < 78 and 14 < y < 32)


CARDS = {'steppe_runner': steppe_runner, 'prairie_pup': prairie_pup, 'thunder_ram': thunder_ram, 'grass_viper': grass_viper, 'storm_hawk': storm_hawk,
         'plains_bison': plains_bison, 'dust_devil': dust_devil, 'stone_sentinel': stone_sentinel}
