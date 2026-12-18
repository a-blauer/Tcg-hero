# 0.92.2 new card pictures: Greenmeadow (Meadow Hopper, Thistle Boar, Clover Stag, Dew Slime, Bramble Hen, Burrow Fox, Honey Beetle,
# Pasture Ram).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP


def sock(y0):
    return poly([(-10, y0), (150, y0), (150, 130), (-10, 130)])


def flowers_fg(s, f, mood, seed=3):
    """Clumps of grass and flowers along the bottom edge."""
    pt = Painter(seed=seed)
    g = ramp('grass_meadow', None) if mood not in ('night', 'dusk') else ramp('grass_forest', None)
    for x in list(range(-4, 30, 5)) + list(range(104, 140, 5)):
        h = 8 + (x * 7) % 9
        pt.add(tri((x - 2.5, 106), (x + 2.5, 106), (x + (x % 3) - 1, 106 - h)), g, thick=1.4, seam=False)
    img = pt.render(); px = Px(img)
    cols = [C('petal_yellow', 3), C('petal_white', 4), C('petal_red', 3), C('petal_blue', 3)]
    for i, (x, y) in enumerate([(6, 96), (14, 92), (22, 98), (108, 94), (118, 90), (126, 97), (2, 90)]):
        px.stamp(x - 1, y - 1, ['.c.', 'cyc', '.c.'], {'c': cols[i % 4], 'y': C('petal_yellow', 4)})
    s.over(px.img())


# ===================================================================== Meadow Hopper: bounding away, ears back, the white tail flashing
def hopper_draw(f, rim):
    place(rot=-8, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=71)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); dk = R(f, 'dark'); tl = R(f, 'tail', 0); ei = R(f, 'ear_in', 0)
    pt.add(limb([(74, 58), (84, 66), (92, 72)], [7, 4.5, 4]), body, bias=-0.15)                       # far front leg
    pt.add(limb([(38, 56), (26, 62), (12, 64)], [9, 5, 4.5]), body, bias=-0.15)                       # far hind foot kicked out
    pt.add(blob([(30, 52), (36, 40), (52, 34), (68, 36), (80, 44), (82, 56), (72, 62), (54, 62), (38, 62)]), body, thick=12, fur=0.12, flow=180,
           marks=[(blob([(82, 50), (78, 62), (62, 64), (46, 62), (58, 58), (74, 56)]), bel, 0.25, 0.1)])
    pt.add(ell(28, 46, 6.5, 6), tl, fur=0.25, flow=0, thick=4, bias=0.06)                           # the cotton tail
    pt.add(blob([(34, 42), (48, 42), (52, 54), (46, 62), (34, 62), (30, 52)]), body, thick=8, fur=0.1, flow=200)
    pt.add(limb([(40, 58), (28, 64), (14, 66), (6, 64)], [9, 5.5, 4.5, 4]), body, seam='all', marks=[(blob([(4, 60), (20, 62), (20, 70), (2, 70)]), bel, 0.2)])
    pt.add(limb([(76, 56), (88, 64), (98, 68)], [7, 5, 4.5]), body, seam='all', marks=[(blob([(92, 62), (104, 64), (104, 72), (92, 72)]), bel, 0.2)])
    # head and the long ears laid back with the speed
    pt.add(blob([(76, 40), (84, 34), (94, 36), (102, 42), (104, 48), (98, 52), (88, 52), (78, 48)]), body, thick=7,
           marks=[(blob([(92, 46), (104, 46), (100, 54), (90, 54)]), bel, 0.0, 0.08)])
    pt.add(limb([(82, 36), (70, 28), (58, 24)], [6.5, 6.5, 4]), body, thick=2.4, bias=-0.1, cast=False,
           marks=[(limb([(80, 36), (70, 29.5), (60, 26)], [2.6, 2.6, 1.6]), dk, 0.0)])
    pt.add(limb([(86, 35), (76, 24), (66, 18)], [7, 7, 4]), body, thick=2.6, cast=False,
           marks=[(limb([(85, 34), (76, 25), (68, 20)], [3, 3, 1.8]), ei, 0.0)])
    img = pt.render(); px = Px(img)
    eye_px(px, 91, 40, f, big=True, default=('cloth_brown', 1))
    px.stamp(103, 45, ['nn', 'n.'], {'n': C(*f.get('nose', ('cloth_pink', 2)))})
    px.line([(98, 48), (106, 47)], WHITE); px.line([(98, 49), (106, 51)], WHITE)                        # whiskers
    extras(px, f, spine=[(48, 35), (58, 34), (68, 36)], head=(88, 34), hscale=0.8)
    place()
    return px.img()


def meadow_hopper(fi, f):
    return card(f, 'meadow', hopper_draw, (92, 40), glow=(60, 50, 40), horizon_y=60, shadow=(58, 90, 30, 3), fg=flowers_fg,
                avoid=lambda x, y: 84 < x < 106 and 32 < y < 52)


# ===================================================================== Thistle Boar: the tusk rush, head down, a thistle crest on its back
def boar_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=73)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hf = R(f, 'hoof', 0); tk = R(f, 'tusk', 0); dk = R(f, 'dark'); ds = R(f, 'disc', 0)
    rg = R(f, 'ridge', 0) if f.get('ridge') else None
    st = R(f, 'stripes', 0) if f.get('stripes') else None
    pt.add(limb([(34, 66), (28, 78), (24, 90)], [11, 7, 5.5]), body, bias=-0.16); pt.add(ell(24, 91, 3.6, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(78, 66), (86, 78), (92, 88)], [10, 6.5, 5]), body, bias=-0.16); pt.add(ell(93, 89, 3.6, 2), hf, cast=False, bias=-0.1)
    bm = [(blob([(40, 72), (70, 74), (90, 66), (86, 78), (60, 80), (40, 78)]), bel, 0.25, 0.04)]
    if st: bm += [(poly([(x - 2, 40), (x + 2, 40), (x, 70), (x - 4, 70)]), st, 0.25) for x in (40, 50, 60, 70)]
    pt.add(blob([(18, 64), (22, 50), (36, 40), (56, 34), (74, 36), (88, 46), (92, 62), (84, 74), (60, 80), (34, 78)]), body, thick=16,
           fur=0.18, flow=170, marks=bm)
    pt.add(limb([(20, 58), (12, 62), (10, 68)], [3, 2.4, 3.6]), body, thick=1.4, fur=0.2)                  # the little tail
    pt.add(limb([(40, 70), (36, 82), (34, 93)], [12, 7.5, 6]), body, seam='all'); pt.add(ell(34, 94, 4, 2.2), hf, cast=False)
    pt.add(limb([(84, 66), (94, 76), (102, 84)], [11, 7, 5.5]), body, seam='all'); pt.add(ell(103, 85, 4, 2.2), hf, cast=False)
    # the head, low and forward: long snout, flat disc nose, tusks curving up
    pt.add(blob([(80, 42), (94, 44), (106, 52), (113, 62), (115, 71), (108, 75), (96, 72), (84, 64)]), body, thick=10, fur=0.12, flow=10)
    pt.add(ell(113.5, 70, 3.4, 4.6, -20), ds, thick=2.4)
    pt.add(tri((86, 46), (94, 46), (86, 34)), body, bulge=0.6, cast=False, marks=[(tri((88, 45), (92, 45), (87, 39)), dk, 0.0)])     # ear
    img = pt.render(); px = Px(img)
    eye_px(px, 95, 52, f, default=('cloth_brown', 1))
    horns(px, tk, (104, 70), (108, 58), w=3.2)
    px.stamp(112, 68, ['k.', '.k'], {'k': INK})
    if rg:                                                                                                # the thistle crest
        q = Painter(seed=74)
        q.add(blob([(36, 40), (50, 34), (66, 32), (80, 38), (72, 40), (56, 38), (42, 42)]), rg, thick=2, seam=False, fur=0.3)
        paste_over(px, q.render())
        for (x, y) in [(46, 30), (58, 27), (70, 29), (52, 31)]:
            px.stamp(x - 1, y - 3, ['p.p', 'ppp', '.g.', '.g.'], {'p': C('petal_violet', 3), 'g': rg[2]})
    extras(px, f, spine=[(44, 38), (54, 34), (64, 33), (74, 36)], head=(92, 44))
    place()
    return px.img()


def dust_puffs(s, pts, mood):
    for (x, y, r_) in pts:
        s.shade(((s.xx - x) / r_) ** 2 + ((s.yy - y) / (r_ * 0.55)) ** 2 <= 1, -1)
        s.shade(((s.xx - x + 1) / (r_ * 0.5)) ** 2 + ((s.yy - y + 1) / (r_ * 0.3)) ** 2 <= 1, -1)


def thistle_boar(fi, f):
    return card(f, 'meadow', boar_draw, (98, 54), glow=(64, 56, 42), horizon_y=60, shadow=(62, 93, 42, 4),
                fg=lambda s, f_, m: (dust_puffs(s, [(16, 92, 10), (28, 95, 8), (8, 96, 6)], m), flowers_fg(s, f_, m, seed=4)),
                avoid=lambda x, y: 88 < x < 122 and 44 < y < 76)


# ===================================================================== Clover Stag: on watch among the clover, antlers high
def stag_core(pt, f, body, bel, hf, dk, ant, spots=None, cx=0, alert=True):
    """A deer standing side-on, head raised and turned a little toward us (shared with the other stags)."""
    pt.add(limb([(38, 60), (39, 72), (33, 81), (33, 93)], [11, 6, 3.4, 3.0]), body, bias=-0.16); pt.add(ell(33.5, 94, 2.6, 1.6), hf, cast=False, bias=-0.1)
    pt.add(limb([(72, 60), (72, 74), (72, 85), (73, 93)], [9, 4.8, 3.2, 3.0]), body, bias=-0.16); pt.add(ell(73.5, 94, 2.6, 1.6), hf, cast=False, bias=-0.1)
    bm = [(blob([(40, 64), (60, 66), (80, 60), (76, 68), (56, 70), (40, 68)]), bel, 0.25, 0.08)]
    if spots: bm += [(ell(x, y, 1.6, 1.3), spots, 0.0) for (x, y) in [(42, 50), (50, 48), (58, 47), (66, 48), (46, 56), (56, 54), (64, 54), (72, 52)]]
    pt.add(blob([(26, 58), (30, 48), (44, 44), (64, 44), (78, 46), (84, 54), (80, 64), (60, 68), (36, 66)]), body, thick=11, fur=0.1, flow=180, marks=bm)
    pt.add(ell(26, 50, 3.4, 4.2, 20), bel, thick=2, cast=False)                                            # white tail
    pt.add(blob([(26, 52), (38, 50), (42, 62), (36, 68), (28, 66)]), body, thick=7)
    pt.add(limb([(32, 58), (37, 72), (31, 83), (34, 94)], [13, 7, 3.6, 3.2]), body, seam='all'); pt.add(ell(34.5, 95, 2.8, 1.7), hf, cast=False)
    pt.add(limb([(78, 58), (80, 72), (81, 85), (83, 94)], [10, 5.4, 3.4, 3.2]), body, seam='all'); pt.add(ell(83.5, 95, 2.8, 1.7), hf, cast=False)
    pt.add(limb([(76, 50), (84, 38), (90, 28)], [12, 9, 8]), body, seam=False, cast=False, fur=0.08, flow=250,
           marks=[(blob([(84, 52), (90, 40), (94, 30), (96, 32), (90, 46)]), bel, 0.0, 0.08)])
    pt.add(blob([(84, 24), (92, 20), (100, 24), (106, 30), (104, 34), (96, 34), (88, 32)]), body, thick=6,
           marks=[(blob([(100, 30), (107, 30), (104, 35), (98, 35)]), dk, 0.0)])
    pt.add(ell(84, 22, 3.2, 5, -50), body, thick=2, cast=False, bias=-0.06)                                # ear
    return (93, 24)


def antlers(px, rmp, base, scale=1.0, flip=1, tips=4):
    q = Painter(seed=76)
    for side, dl in ((1, -0.14), (-1, 0.0)):
        bx, by = base[0] + side * 2, base[1]
        main_ = [(bx, by), (bx - 3 * scale + side * 2, by - 8 * scale), (bx - 8 * scale + side * 4, by - 16 * scale), (bx - 14 * scale + side * 5, by - 22 * scale)]
        q.add(limb(main_, [2.6 * scale, 2.2 * scale, 1.8 * scale, 1.2 * scale]), rmp, thick=1.2, seam=False, bias=dl)
        for k in range(1, tips):
            t = k / float(tips); x = main_[0][0] + (main_[-1][0] - main_[0][0]) * t; y = main_[0][1] + (main_[-1][1] - main_[0][1]) * t
            q.add(limb([(x, y), (x + 4 * scale, y - 6 * scale)], [1.6 * scale, 0.9 * scale]), rmp, thick=1, seam=False, bias=dl)
    paste_over(px, q.render())


def clover_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=-4, dy=2)
    pt = Painter(rim_col=rim, seed=75)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hf = R(f, 'hoof', 0); dk = R(f, 'dark'); ant = R(f, 'antler', -1)
    sp = R(f, 'spots', 0) if f.get('spots') else None
    ex, ey = stag_core(pt, f, body, bel, hf, dk, ant, sp)
    img = pt.render(); px = Px(img)
    antlers(px, ant, (92, 20), 1.0)
    eye_px(px, ex, ey + 1, f, big=True, default=('cloth_brown', 1))
    px.stamp(105, 30, ['kk'], {'k': INK})
    extras(px, f, spine=[(44, 44), (54, 43), (64, 43)], head=None)
    place()
    return px.img()


def clover_fg(s, f, mood):
    flowers_fg(s, f, mood, seed=6)
    for (x, y) in [(40, 98), (52, 100), (64, 97), (80, 99), (96, 98)]:                                        # clover leaves
        s.fill((((s.xx - x) / 1.4) ** 2 + ((s.yy - y) / 1.1) ** 2 <= 1) | (((s.xx - x - 2) / 1.4) ** 2 + ((s.yy - y) / 1.1) ** 2 <= 1) |
               (((s.xx - x - 1) / 1.4) ** 2 + ((s.yy - y + 1.6) / 1.1) ** 2 <= 1), C('leaf', 3))


def clover_stag(fi, f):
    return card(f, 'meadow', clover_draw, (92, 26), glow=(60, 50, 42), horizon_y=60, shadow=(56, 95, 34, 3), fg=clover_fg,
                avoid=lambda x, y: 80 < x < 108 and 14 < y < 36)


# ===================================================================== Dew Slime: mid-hop, splashing dew
def slime_core(pt, px_after, body, core, cx=64, cy=60, w=30, h=26, squash=0.0):
    """A jelly slime: a domed body, a deeper core, a big shine; squash > 0 flattens it."""
    w2 = w * (1 + squash * 0.3); h2 = h * (1 - squash * 0.3)
    m = blob([(cx - w2, cy + h2 * 0.5), (cx - w2 * 0.9, cy - h2 * 0.2), (cx - w2 * 0.5, cy - h2 * 0.8), (cx, cy - h2), (cx + w2 * 0.5, cy - h2 * 0.8),
              (cx + w2 * 0.9, cy - h2 * 0.2), (cx + w2, cy + h2 * 0.5), (cx, cy + h2 * 0.62)])
    pt.add(m, body, thick=h2 * 0.7, marks=[(ell(cx + w * 0.1, cy + h * 0.1, w * 0.5, h * 0.4), core, 0.0, -0.05)])
    return m


def dew_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=77, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); core = R(f, 'core', -1); sh = R(f, 'shine', 0, default='foam')
    slime_core(pt, None, body, core, cx=64, cy=58, w=28, h=28, squash=-0.15)
    img = pt.render(); px = Px(img)
    px.stamp(46, 40, ['.wwww', 'wwwww', 'www..', 'ww...'], {'w': sh[-1]})                                    # the big shine
    px.stamp(48, 52, ['w'], {'w': sh[-1]})
    px.stamp(58, 52, ['kk', 'kk', 'kw'], {'k': INK, 'w': WHITE}); px.stamp(72, 52, ['kk', 'kk', 'kw'], {'k': INK, 'w': WHITE})
    px.line([(63, 60), (65, 61), (67, 60)], INK)
    px.stamp(54, 57, ['pp'], {'p': C('cloth_pink', 3)}); px.stamp(76, 57, ['pp'], {'p': C('cloth_pink', 3)})
    q = Painter(seed=78)                                                                                       # droplets flying off
    for (x, y, r_) in [(30, 50, 2.4), (98, 44, 2.8), (104, 60, 2), (24, 66, 1.8), (92, 30, 1.6), (38, 30, 1.8)]:
        q.add(blob([(x, y - r_ * 1.6), (x + r_, y), (x, y + r_), (x - r_, y)]), body, thick=1.2, seam=False)
    paste_over(px, q.render())
    place()
    return px.img()


def splash_fg(s, f, mood):
    w = ramp(f['body'], None)
    for (x, y, rx) in [(64, 94, 24), (64, 94, 16)]:
        s.fill((np.abs(((s.xx - x) / rx) ** 2 + ((s.yy - y) / (rx * 0.18)) ** 2 - 1) < 0.25), w[-1])
    flowers_fg(s, f, mood, seed=7)


def dew_slime(fi, f):
    return card(f, 'meadow', dew_draw, (64, 52), glow=(64, 56, 40), horizon_y=60, shadow=(64, 94, 24, 3.2), fg=splash_fg,
                avoid=lambda x, y: 40 < x < 90 and 34 < y < 80)


# ===================================================================== Bramble Hen: wings up over her nest, beak wide, guarding it loudly
def hen_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=79)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wg = R(f, 'wing'); cb = R(f, 'comb', 0); bk = R(f, 'beak', 0); lg = R(f, 'leg', 0)
    from art93_c_zfix import add_wing, feather_lines
    add_wing(pt, (54, 46), (46, 26), (28, 14), 17, wg, dl=-0.16, nf=6, fingers=0.18, round_=0.5)                      # far wing up
    pt.add(blob([(40, 56), (28, 46), (22, 34), (26, 26), (34, 30), (42, 42)]), body, thick=4, fur=0.15, flow=230)    # tail feathers
    pt.add(blob([(36, 56), (40, 42), (56, 36), (72, 40), (80, 52), (76, 66), (60, 72), (44, 68)]), body, thick=14, fur=0.14, flow=200,
           marks=[(blob([(60, 52), (78, 54), (74, 68), (58, 72), (50, 64)]), bel, 0.25, 0.08)])
    add_wing(pt, (64, 48), (60, 26), (44, 6), 20, wg, nf=6, fingers=0.18, round_=0.5)                                 # near wing raised from the shoulder, behind the head
    pt.add(limb([(72, 44), (78, 34), (80, 28)], [12, 10, 9]), body, seam=False, cast=False, fur=0.1, flow=270)                 # neck
    pt.add(ell(80, 24, 8, 7), body, thick=5, cast=False)
    pt.add(blob([(76, 18), (78, 12), (82, 14), (84, 10), (88, 14), (88, 18), (84, 20)]), cb, thick=2, cast=False)              # comb
    pt.add(blob([(84, 28), (86, 32), (84, 34), (82, 31)]), cb, thick=1.4, cast=False)                                          # wattle
    pt.add(blob([(86, 22), (96, 22), (90, 25)]), bk, thick=1.4, cast=False)                                                    # upper beak
    pt.add(blob([(86, 25), (94, 28), (88, 28)]), bk, thick=1.2, cast=False, bias=-0.1)                                         # lower beak
    pt.add(limb([(56, 68), (54, 78), (53, 86)], [4.4, 3, 2.6]), lg, thick=1.2, seam='all', bias=-0.12); pt.add(limb([(66, 68), (68, 78), (69, 86)], [4.4, 3, 2.6]), lg, thick=1.2, seam='all')
    img = pt.render(); px = Px(img)
    eye_px(px, 80, 21, f, default=('petal_yellow', 3))
    px.stamp(87, 24, ['mm'], {'m': C('berry', 0)})
    feather_lines(px, (64, 48), (60, 26), (44, 6), 20, PAL.darker(wg[1], 1), nf=6)
    for (x, d) in [(53, -1), (69, 1)]: px.line([(x - 3, 87), (x + 3, 87)], lg[0]); px.dot(x + 4 * d, 86, lg[0])
    extras(px, f, spine=[(48, 38), (58, 36), (68, 38)], head=(78, 16), hscale=0.7)
    place()
    return px.img()


def nest_fg(s, f, mood):
    pt = Painter(seed=12)
    st = ramp('straw', None)
    pt.add(blob([(30, 96), (34, 84), (64, 80), (94, 84), (98, 96), (64, 100)]), st, thick=6, fur=0.35, flow=10)
    img = pt.render(); px = Px(img)
    for (x, y) in [(46, 83), (58, 81), (70, 82)]:
        px.stamp(x - 2, y - 3, ['.ww.', 'wwww', 'wwww', '.ww.'], {'w': C('cloth_white', 4)})
    for x in range(32, 98, 5): px.line([(x, 88 + (x % 3)), (x + 4, 86 + (x % 4))], st[0])
    s.over(px.img())
    pb = Painter(seed=13)
    lf = ramp('leaf_dark', None)
    for (x, y, r) in [(6, 64, 14), (128, 66, 14), (16, 76, 10), (120, 78, 10)]:
        pb.add(ell(x, y, r, r * 0.8), lf, thick=r * 0.6, seam=False, fur=0.2)
    s.over(pb.render())


def bramble_hen(fi, f):
    def bg(s, f_, m):                                                                                          # the hedge behind her
        pt = Painter(seed=11); lf = ramp('leaf_dark', None)
        for (x, y, r) in [(20, 58, 16), (44, 54, 14), (96, 56, 16), (120, 58, 14), (70, 60, 12)]:
            pt.add(ell(x, y, r, r * 0.75), lf, thick=r * 0.6, seam=False, fur=0.25)
        s.over(pt.render())
    return card(f, 'meadow', hen_draw, (80, 21), glow=(62, 46, 40), horizon_y=60, bg=bg, fg=nest_fg,
                avoid=lambda x, y: 72 < x < 98 and 10 < y < 32)


# ===================================================================== Burrow Fox: slinking off with a stolen egg in its jaws
def burrow_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=81, back=(0.7, -0.6, -0.3))
    fur = R(f, 'body', main=True, shift=0); bel = R(f, 'belly'); dk = R(f, 'dark'); tp = R(f, 'tip', 0)
    st = R(f, 'stripes', 0) if f.get('stripes') else None
    pt.add(limb([(42, 66), (36, 78), (34, 92)], [9, 5, 4]), fur, bias=-0.15, marks=[(sock(82), dk, 0.2)])
    pt.add(limb([(78, 66), (82, 80), (84, 92)], [7.5, 4.6, 4]), fur, bias=-0.15, marks=[(sock(80), dk, 0.2)])
    pt.add(limb([(34, 60), (22, 66), (12, 64), (4, 56)], [9, 13, 12, 7], n=10), fur, fur=0.16, flow=180, thick=5,
           marks=[(poly([(-10, 40), (10, 40), (10, 80), (-10, 80)]), tp, 0.3)])
    bm = [(blob([(84, 60), (82, 70), (66, 72), (50, 70), (60, 66), (76, 64)]), bel, 0.25, 0.12)]
    if st: bm += [(poly([(x - 2, 50), (x + 2, 50), (x, 60), (x - 4, 60)]), st, 0.2) for x in (50, 60, 70)]
    pt.add(blob([(34, 64), (38, 54), (54, 52), (72, 52), (84, 56), (88, 66), (78, 72), (56, 72), (40, 70)]), fur, thick=10, fur=0.12, flow=180, marks=bm)
    pt.add(blob([(34, 58), (46, 56), (50, 66), (44, 74), (34, 72)]), fur, thick=7)
    pt.add(limb([(42, 70), (46, 82), (44, 93)], [9, 5, 4.2]), fur, seam='all', marks=[(sock(82), dk, 0.2)])
    pt.add(limb([(84, 66), (92, 78), (98, 88)], [8, 5, 4.2]), fur, seam='all', marks=[(sock(78), dk, 0.2)])
    # head low and forward, ears up, the egg held in its jaws
    pt.add(blob([(80, 52), (90, 52), (98, 58), (96, 66), (88, 68), (82, 62)]), fur, seam=False, cast=False,
           marks=[(blob([(98, 60), (96, 68), (88, 70), (86, 64)]), bel, 0.2, 0.12)])
    pt.add(tri((88, 52), (94, 51), (88, 38)), fur, bulge=0.6, cast=False, bias=-0.1, marks=[(poly([(80, 30), (100, 30), (100, 44), (80, 44)]), dk, 0.0)])
    pt.add(blob([(88, 54), (96, 50), (104, 52), (112, 58), (118, 62), (116, 66), (108, 67), (98, 66), (90, 62)]), fur, thick=6,
           marks=[(blob([(98, 62), (110, 63), (118, 64), (114, 68), (102, 68)]), bel, 0.0)])
    pt.add(tri((94, 52), (101, 51), (98, 37)), fur, bulge=0.6, marks=[(poly([(90, 30), (108, 30), (108, 42), (90, 42)]), dk, 0.0), (tri((96, 51), (99.5, 51), (98.2, 43)), bel, 0.0)])
    pt.add(ell(112, 67, 4.6, 3.6, 10), ramp('cloth_white', None), thick=2.4, cast=False)                     # the stolen egg
    img = pt.render(); px = Px(img)
    eye_px(px, 102, 56, f, default=('petal_yellow', 3))
    px.stamp(117, 60.5, ['kk', 'kk'], {'k': INK})
    extras(px, f, spine=[(50, 53), (60, 52), (70, 52)], head=(96, 50), hscale=0.8)
    place()
    return px.img()


def burrow_fox(fi, f):
    def bg(s, f_, m):
        pt = Painter(seed=14); lf = ramp('leaf_dark', None)
        for (x, y, r) in [(8, 58, 18), (30, 56, 14), (128, 60, 14)]:
            pt.add(ell(x, y, r, r * 0.7), lf, thick=r * 0.6, seam=False, fur=0.25)
        s.over(pt.render())
    return card(f, 'meadow', burrow_draw, (102, 56), glow=(64, 58, 40), horizon_y=60, shadow=(64, 93, 36, 3), bg=bg, fg=flowers_fg,
                avoid=lambda x, y: 90 < x < 120 and 44 < y < 70)


# ===================================================================== Honey Beetle: buzzing over the flowers, wings blurred, barb ready
def honey_draw(f, rim):
    place(rot=-10, cx=64, cy=54, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=83, key=(-0.4, -0.8, 0.45))
    sh = R(f, 'shell', main=True); bd = R(f, 'band', -1); wg = R(f, 'wing', 0); lg = R(f, 'leg', 0); sg = R(f, 'sting', 0)
    pt.add(ell(54, 30, 18, 8, -30), wg, thick=2, seam=False, bias=-0.05, flat=0.6)                          # far wing
    for (a, b, c_) in [((70, 62), (76, 70), (72, 78)), ((62, 64), (64, 74), (58, 80))]:
        pt.add(limb([a, b, c_], [2.6, 2, 1.4]), lg, bias=-0.14, thick=1.2)
    pt.add(blob([(26, 62), (30, 50), (44, 42), (62, 42), (74, 48), (76, 60), (64, 70), (42, 72)]), sh, thick=14,
           marks=[(poly([(30, 40), (36, 40), (36, 76), (30, 76)]), bd, 0.0), (poly([(42, 40), (48, 40), (48, 76), (42, 76)]), bd, 0.0),
                  (poly([(54, 40), (60, 40), (60, 76), (54, 76)]), bd, 0.0)])
    pt.add(blob([(22, 60), (16, 64), (22, 66)]), sg, thick=1.4)
    pt.add(blob([(70, 46), (82, 44), (92, 50), (92, 60), (84, 64), (72, 60)]), sh, thick=7)
    pt.add(ell(96, 56, 6, 6), sh, thick=4)
    pt.add(ell(60, 28, 18, 8, -50), wg, thick=2, seam=False, flat=0.6)                                       # near wing
    for (a, b, c_) in [((78, 62), (86, 70), (90, 78)), ((72, 64), (74, 76), (70, 84)), ((86, 60), (96, 66), (102, 72))]:
        pt.add(limb([a, b, c_], [2.8, 2.2, 1.4]), lg, thick=1.2, seam='all')
    img = pt.render(); px = Px(img)
    for (a, b) in [((98, 50), (106, 40)), ((100, 52), (110, 46))]: px.line([a, b], lg[1])
    px.stamp(97, 53, ['kk', 'kw'], {'k': INK, 'w': WHITE})
    for (x, y) in [(56, 22), (48, 30), (66, 22)]: px.line([(x, y), (x + 5, y - 2)], WHITE)                  # wing veins / blur
    px.stamp(38, 46, ['hh', 'h.'], {'h': bd[-1]})
    extras(px, f, spine=[(40, 42), (50, 41), (60, 42)], head=(94, 50), hscale=0.7)
    place()
    return px.img()


def honey_fg(s, f, mood):
    pt = Painter(seed=15)
    st = ramp('leaf', None); pe = ramp('petal_yellow', None); pw = ramp('petal_white', None)
    for (x, h_, pr) in [(30, 26, pe), (70, 18, pw), (104, 30, pe)]:
        pt.add(limb([(x, 106), (x + 2, 106 - h_)], [2, 1.6]), st, thick=1, seam=False)
        petals = None
        for k in range(6):
            a = k * math.pi / 3; e = ell(x + 2 + 3.6 * math.cos(a), 106 - h_ + 3.6 * math.sin(a), 3, 2, math.degrees(a)); petals = e if petals is None else petals | e
        pt.add(petals, pr, thick=1.6, seam=False)
        pt.add(ell(x + 2, 106 - h_, 2, 2), ramp('cloth_orange', None), thick=1.2, seam=False)
    s.over(pt.render())


def honey_beetle(fi, f):
    return card(f, 'meadow', honey_draw, (96, 52), glow=(62, 52, 40), horizon_y=62, fg=honey_fg, avoid=lambda x, y: 86 < x < 108 and 44 < y < 62)


# ===================================================================== Pasture Ram: lowering its horns at whatever bothers it
def pram_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=85)
    wl = R(f, 'wool', main=True); fc = R(f, 'face', 0); hf = R(f, 'hoof', 0); hr = R(f, 'horn', -1)
    lg = fc
    pt.add(limb([(40, 64), (36, 78), (34, 92)], [7, 4.5, 4]), lg, bias=-0.15); pt.add(ell(34, 93, 3.6, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(78, 64), (84, 78), (90, 90)], [7, 4.5, 4]), lg, bias=-0.15); pt.add(ell(90.5, 91, 3.6, 2), hf, cast=False, bias=-0.1)
    fleece = None
    for (x, y, r) in [(34, 52, 12), (46, 44, 13), (60, 42, 13), (74, 46, 12), (82, 56, 10), (66, 60, 13), (46, 62, 13), (32, 62, 9)]:
        e = ell(x, y, r, r * 0.86); fleece = e if fleece is None else fleece | e
    pt.add(fleece, wl, thick=14, fur=0.22, flow=30)
    pt.add(limb([(46, 66), (42, 80), (40, 93)], [8, 5, 4.5]), lg, seam='all'); pt.add(ell(40, 94, 4, 2.2), hf, cast=False)
    pt.add(limb([(80, 62), (90, 74), (98, 84)], [8, 5, 4.5]), lg, seam='all'); pt.add(ell(99, 85.5, 4, 2.2), hf, cast=False)
    pt.add(blob([(78, 44), (90, 46), (100, 56), (98, 64), (88, 62), (80, 54)]), wl, fur=0.2, flow=40, thick=6, seam=False, cast=False)
    pt.add(blob([(92, 52), (102, 50), (110, 56), (118, 66), (119, 72), (112, 75), (104, 70), (96, 62)]), fc, thick=6)
    pt.add(limb([(100, 52), (94, 48), (92, 58), (96, 68), (104, 70), (108, 62), (104, 56), (99, 60)], [8, 8, 7.5, 7, 6, 5, 4, 3], n=8), hr, thick=3, seam='all', flat=0.2)
    img = pt.render(); px = Px(img)
    eye_px(px, 108, 57, f, default=('petal_yellow', 2))
    px.stamp(116, 71, ['kk'], {'k': C('cloth_pink', 2)})
    for (a_, b_) in [((92, 52), (96, 54)), ((90, 60), (94, 60)), ((94, 67), (97, 64)), ((102, 70), (102, 66))]: px.line([a_, b_], PAL.darker(hr[1], 1))
    extras(px, f, spine=[(40, 34), (50, 31), (60, 30), (70, 33)], head=None)
    place()
    return px.img()


def pasture_ram(fi, f):
    def bg(s, f_, m):                                                                                          # a stone wall across the pasture
        st = ramp('stone', None)
        for i in range(14):
            x = -2 + i * 10; s.disc(x, 60, 6, st[2] if i % 2 else st[3], ry=4)
    return card(f, 'meadow', pram_draw, (108, 57), glow=(64, 54, 42), horizon_y=58, shadow=(66, 93, 38, 3.5), bg=bg,
                fg=lambda s, f_, m: (dust_puffs(s, [(110, 92, 9), (120, 95, 7)], m), flowers_fg(s, f_, m, seed=8)),
                avoid=lambda x, y: 96 < x < 120 and 48 < y < 70)


CARDS = {'meadow_hopper': meadow_hopper, 'thistle_boar': thistle_boar, 'clover_stag': clover_stag, 'dew_slime': dew_slime,
         'bramble_hen': bramble_hen, 'burrow_fox': burrow_fox, 'honey_beetle': honey_beetle, 'pasture_ram': pasture_ram}
