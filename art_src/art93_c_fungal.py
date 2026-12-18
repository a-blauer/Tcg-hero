# 0.92.2 new card pictures: the Fungal Hollow (Lantern Capling, Spore Slime, Mycelid, Gill Spider, Shelf Tortoise, Elder Morel).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_meadow import slime_core
from art93_c_wood import spore_puffs


def caps_fg(s, f, mood, seed=5):
    """Glowing toadstools along the bottom corners."""
    pt = Painter(seed=seed)
    st = ramp('fur_cream', None); cp = ramp('magic_teal', None) if mood != 'gilded' else ramp('gold', None)
    for (x, y, r) in [(8, 104, 7), (20, 106, 4.5), (118, 106, 6), (128, 102, 4)]:
        pt.add(limb([(x, y + 2), (x, y - r)], [2.6, 2]), st, thick=1.2, seam=False)
        pt.add(blob([(x - r, y - r + 1), (x - r * 0.5, y - r * 1.6), (x + r * 0.5, y - r * 1.6), (x + r, y - r + 1)]), cp, thick=r * 0.4, seam=False)
    img = pt.render(); px = Px(img)
    for (x, y) in [(6, 92), (10, 94), (118, 96), (20, 99)]: px.dot(x, y, cp[-1])
    s.over(px.img())


def glowing(s, x, y, r, col):
    s.glow(x, y, [r, r * 0.65], [PAL.lighter(col, 0), PAL.lighter(col, 1)])


# ===================================================================== Lantern Capling: its cap alight in the dark hollow
def glowcap_draw(f, rim):
    place(rot=-4, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=161, key=(-0.4, -0.8, 0.45))
    stem = R(f, 'stem', 0); cap = R(f, 'cap', 0); gl = R(f, 'gill', 0); glw = ramp(f.get('glow', 'magic_teal'), None)
    pt.add(limb([(58, 74), (52, 84), (48, 90)], [6, 5, 5]), stem, bias=-0.12)
    pt.add(blob([(50, 54), (64, 52), (78, 56), (80, 70), (74, 80), (56, 80), (50, 70)]), stem, thick=10)
    pt.add(limb([(70, 76), (78, 84), (84, 88)], [6.5, 5.5, 5.5]), stem, seam='all')
    pt.add(limb([(54, 60), (44, 52), (40, 44)], [4.5, 3.6, 3.6]), stem, seam='all', bias=-0.08)
    pt.add(limb([(76, 60), (88, 56), (94, 48)], [4.5, 3.6, 3.6]), stem, seam='all')
    pt.add(blob([(42, 54), (50, 50), (64, 49), (80, 50), (88, 54), (80, 58), (64, 58), (48, 58)]), gl, thick=2.6, cast=False)
    pt.add(blob([(34, 52), (38, 38), (50, 26), (66, 22), (84, 26), (96, 38), (98, 52), (86, 56), (64, 56), (44, 56)]), cap, thick=12)
    img = pt.render(); px = Px(img)
    for (x, y) in [(52, 34), (68, 28), (84, 36), (46, 46), (62, 40), (90, 46), (76, 44)]:
        px.stamp(x - 1, y - 1, ['.g.', 'ghg', '.g.'], {'g': glw[3], 'h': glw[-1]})
    px.line([(96, 52), (98, 58), (98, 62)], stem[1]); px.stamp(96.5, 62, ['gg', 'gh', 'gg'], {'g': glw[3], 'h': glw[-1]})      # the dangling glow-bulb
    px.stamp(60, 62, ['kk', 'kw'], {'k': INK, 'w': WHITE}); px.stamp(70, 62, ['kk', 'kw'], {'k': INK, 'w': WHITE})
    px.stamp(64, 68, ['k.k', '.k.'], {'k': INK})
    extras(px, f, spine=None, head=(60, 26), hscale=0.8)
    place()
    return px.img()


def glow_capling(fi, f):
    glw = ramp(f.get('glow', 'magic_teal'), None)
    return card(f, 'fungal', glowcap_draw, (66, 62), glow=None, horizon_y=70, moods={'base': 'night'},
                bg=lambda s, f_, m: glowing(s, 66, 42, 30, glw[0]), fg=caps_fg, avoid=lambda x, y: 50 < x < 84 and 50 < y < 76)


# ===================================================================== Spore Slime: a garden of caps on its back, spores pouring off
def spore_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=163, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); core = R(f, 'core', -1); cap = R(f, 'cap', 0); gl = R(f, 'gill', 0); stem = R(f, 'stem', 0, default='fur_cream')
    slime_core(pt, None, body, core, cx=64, cy=70, w=34, h=24, squash=0.2)
    for (x, y, r, h) in [(50, 52, 8, 12), (66, 46, 11, 18), (82, 54, 7, 9)]:
        pt.add(limb([(x, y + 4), (x + 1, y - h)], [3.6, 3]), stem, thick=1.5, seam=False)
        pt.add(blob([(x - r, y - h + 1), (x - r * 0.6, y - h - r * 0.5), (x + 1, y - h - r * 0.62), (x + r * 0.8, y - h - r * 0.4), (x + r + 1, y - h + 1), (x, y - h + 2)]), cap,
               thick=r * 0.5, marks=[(poly([(x - r, y - h + 0.5), (x + r + 1, y - h + 0.5), (x + r + 1, y - h + 3), (x - r, y - h + 3)]), gl, 0.0)])
    img = pt.render(); px = Px(img)
    sh = R(f, 'shine', 0, default='magic_violet')
    px.stamp(38, 60, ['.ww', 'ww.'], {'w': sh[-1]})
    ey = C(*f['eye']) if f.get('eye') else WHITE
    px.stamp(52, 62, ['.ww.', 'wwkk', 'wwkk', '.ww.'], {'w': WHITE, 'k': INK}); px.stamp(70, 62, ['.ww.', 'kkww', 'kkww', '.ww.'], {'w': WHITE, 'k': INK})
    px.line([(60, 72), (64, 74), (68, 72)], INK)
    place()
    return px.img()


def spore_slime(fi, f):
    sp = f.get('spore', ('petal_white', 3))
    return card(f, 'fungal', spore_draw, (64, 68), glow=(64, 60, 44), horizon_y=70, shadow=(64, 95, 34, 3.5),
                fg=lambda s, f_, m: (spore_puffs(s, f_, m, 66, 24, C(*sp) if isinstance(sp, tuple) else C(sp, 3)), caps_fg(s, f_, m)),
                avoid=lambda x, y: 48 < x < 82 and 60 < y < 82)


# ===================================================================== Mycelid: walking toward us, root threads streaming from its hands
def mycelid_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=165, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); cap = R(f, 'cap', -1); gl = R(f, 'gill', 0)
    pt.add(limb([(58, 68), (52, 80), (54, 93)], [11, 8, 7]), body, bias=-0.15); pt.add(ell(52, 95, 6, 3, 0), body, bias=-0.15, cast=False)
    pt.add(limb([(54, 40), (42, 50), (32, 58)], [9, 6.5, 5.5]), body, bias=-0.14); pt.add(ell(30, 60, 4.6, 4, 30), body, bias=-0.14, cast=False)
    pt.add(blob([(50, 70), (48, 52), (50, 38), (64, 32), (78, 38), (80, 52), (78, 70), (64, 75)]), body, thick=10, fur=0.1, flow=90)
    pt.add(limb([(70, 68), (78, 80), (76, 93)], [12, 8.5, 7.5]), body, seam='all'); pt.add(ell(78, 95, 6.4, 3.2, 0), body, cast=False)
    pt.add(limb([(76, 40), (88, 48), (96, 55)], [9.5, 7, 6]), body, seam='all'); pt.add(ell(98.5, 57, 5, 4.2, 30), body, cast=False)
    pt.add(ell(64, 26, 8, 8), body, thick=5)
    pt.add(blob([(46, 22), (50, 12), (62, 6), (76, 8), (86, 16), (88, 24), (78, 26), (64, 24), (52, 26)]), cap, thick=8,
           marks=[(poly([(46, 22), (88, 22), (88, 26), (46, 26)]), gl, 0.0)])
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') else C('magic_violet', 3)
    px.stamp(59, 27, ['ee', 'eh'], {'e': ey, 'h': WHITE}); px.stamp(67, 27, ['ee', 'he'], {'e': ey, 'h': WHITE})
    th = body[-1]
    for (hx, hy, tx) in [(29, 62, [(24, 72), (20, 84), (14, 98)]), (99, 59, [(106, 68), (110, 82), (116, 98)])]:     # root-thread fingers reaching down
        for k in (-2, 0, 2):
            px.line([(hx + k, hy)] + [(x + k * 1.5, y) for x, y in tx], th if k else PAL.darker(th, 1))
    for (x, y) in [(56, 12), (70, 10), (80, 16)]: px.dot(x, y, PAL.lighter(cap[-1], 1))
    extras(px, f, spine=None, head=(60, 8), hscale=0.8)
    place()
    return px.img()


def mycelid(fi, f):
    return card(f, 'fungal', mycelid_draw, (64, 28), glow=(64, 50, 40), horizon_y=70, shadow=(64, 96, 22, 3), fg=caps_fg,
                avoid=lambda x, y: 52 < x < 78 and 18 < y < 36)


# ===================================================================== Gill Spider: hanging under a giant cap, ready to drop
def gillspider_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=167, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); ab = R(f, 'abdomen', -1, main=False); gl = R(f, 'gill', 0); lg = R(f, 'legs', 0, default=f['body'])
    for side in (-1, 1):
        for i in range(4):
            a = (64 + side * 4, 56 + i * 1.5); k = (64 + side * (20 + i * 3), 44 + i * 12); e = (64 + side * (28 + i * 2), 62 + i * 12)
            pt.add(limb([a, k, e], [3.6, 3, 1.4]), lg, thick=1.6, seam='all', bias=-0.1 if i % 2 else 0)
    pt.add(blob([(50, 40), (54, 28), (64, 24), (74, 28), (78, 40), (72, 50), (64, 52), (56, 50)]), ab, thick=12,
           marks=[(poly([(x - 0.8, 30), (x + 0.8, 30), (x + 0.8, 50), (x - 0.8, 50)]), gl, 0.0) for x in (58, 62, 66, 70)])
    pt.add(ell(64, 58, 8, 7), body, thick=5)
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') else C('magic_teal', 3)
    for (x, y) in [(60, 60), (63, 61), (66, 61), (69, 60), (62, 63), (67, 63)]: px.dot(x, y, ey)
    px.stamp(61, 65, ['f..f', '.ff.'], {'f': C('salt', 3)})
    px.line([(64, 24), (64, 2)], C('cloth_white', 3))                                                         # its thread up to the cap
    place()
    return px.img()


def bigcap_bg(s, f, mood):
    pt = Painter(seed=168, key=(-0.4, -0.8, 0.45))
    cp = ramp('cloth_purple', None) if mood not in ('gilded',) else ramp('leaf_gold', None); gl = ramp('fur_cream', None)
    pt.add(limb([(110, 104), (112, 40), (110, 0)], [12, 10, 10]), ramp('fur_cream', None), thick=5)
    pt.add(blob([(-20, 2), (0, -14), (40, -22), (90, -24), (130, -14), (150, 2), (110, 6), (40, 6)]), cp, thick=10,
           marks=[(poly([(-20, 0), (150, 0), (150, 7), (-20, 7)]), gl, 0.0)])
    img = pt.render(); px = Px(img)
    for x in range(-10, 140, 4): px.line([(x, 1), (x + 1, 6)], gl[1])
    s.over(px.img())


def stalker_spider(fi, f):
    return card(f, 'fungal', gillspider_draw, (64, 60), glow=(64, 52, 42), horizon_y=72, bg=bigcap_bg, fg=caps_fg,
                avoid=lambda x, y: 52 < x < 76 and 52 < y < 68)


# ===================================================================== Shelf Tortoise: plodding along, its shell a mushroom garden
def tortoise_draw(f, rim, garden=True):
    place(rot=0, cx=64, cy=62, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=169, key=(-0.35, -0.82, 0.45))
    sk = R(f, 'skin', 0) or R(f, 'body', main=True); sh = R(f, 'shell', -1); rm = R(f, 'rim', -1, default=f.get('shell')); bk = R(f, 'beak', -1, default=f.get('skin'))
    ms = R(f, 'moss', -1) if f.get('moss') else None; br = R(f, 'bracket', 0) if f.get('bracket') else None
    brr = ramp(f.get('bracket_rim', 'fur_cream'), None)
    cw = f.get('claw', ('bark_pale', 3)); cw = cw if isinstance(cw, tuple) else (cw, 3)
    pt.add(limb([(34, 76), (30, 86), (28, 94)], [10, 9, 8]), sk, bias=-0.12)
    pt.add(limb([(80, 76), (84, 86), (86, 94)], [10, 9, 8]), sk, bias=-0.12)
    shell = blob([(14, 78), (18, 58), (34, 44), (58, 40), (80, 44), (94, 58), (96, 78), (56, 84)])
    pt.add(shell, sh, thick=18, flat=0.15, marks=[(poly([(x - 1.5, 40), (x + 1.5, 40), (x + 1, 84), (x - 1, 84)]), PAL_STEP(sh), 0.0) for x in (36, 56, 76)] +
           [(poly([(14, 62), (96, 60), (96, 62), (14, 64)]), PAL_STEP(sh), 0.0)])
    pt.add(poly([(12, 74), (98, 72), (98, 79), (12, 81)]), rm, thick=3, seam='all')
    if ms: pt.add(blob([(24, 52), (40, 42), (60, 38), (82, 44), (88, 52), (66, 46), (44, 48)]), ms, fur=0.3, thick=2.4, seam=False, bias=0.04)
    pt.add(limb([(26, 80), (22, 88), (20, 95)], [11, 9.5, 8.5]), sk, seam='all')
    pt.add(limb([(72, 80), (76, 88), (78, 95)], [11, 9.5, 8.5]), sk, seam='all')
    pt.add(limb([(92, 68), (102, 62), (110, 60)], [11, 10, 9]), sk, seam=False, cast=False, fur=0.05, flow=0)
    pt.add(blob([(104, 54), (112, 50), (120, 52), (124, 58), (120, 64), (110, 66), (104, 62)]), sk, thick=6,
           marks=[(blob([(116, 56), (125, 58), (121, 64), (114, 64)]), bk, 0.0)])
    img = pt.render(); px = Px(img)
    eye_px(px, 112, 54, f, default=('cloth_brown', 0))
    for (x, y) in [(20, 96), (24, 96), (78, 96), (82, 96)]: px.stamp(x, y - 1, ['cc', '.c'], {'c': C(*cw)})
    if br and garden:                                                                                         # bracket fungi and caps on the shell
        q = Painter(seed=170, key=(-0.35, -0.82, 0.45))
        for (x, y, r) in [(22, 64, 6), (30, 56, 5), (86, 58, 6), (92, 66, 5), (50, 48, 5)]:
            q.add(blob([(x - r, y), (x - r * 0.4, y - r * 0.55), (x + r, y - r * 0.4), (x + r * 1.1, y + 0.8), (x, y + 1.6)]), br, thick=2, seam='all',
                  marks=[(poly([(x - r * 1.2, y - 0.2), (x + r * 1.2, y - 0.2), (x + r * 1.2, y + 1.8), (x - r * 1.2, y + 1.8)]), brr, 0.0)])
        for (x, y, r, h) in [(58, 40, 6, 8), (70, 42, 4, 5)]:
            q.add(limb([(x, y + 2), (x, y - h)], [2.4, 2]), ramp('fur_cream', None), thick=1.2, seam=False)
            q.add(blob([(x - r, y - h + 1), (x - r * 0.5, y - h - r * 0.7), (x + r * 0.5, y - h - r * 0.7), (x + r, y - h + 1)]), br, thick=r * 0.4, seam=False)
        paste_over(px, q.render())
    extras(px, f, spine=[(40, 44), (56, 40), (72, 42)], head=(112, 50))
    place()
    return px.img()


def shelf_tortoise(fi, f):
    return card(f, 'fungal', tortoise_draw, (112, 54), glow=(64, 60, 46), horizon_y=70, shadow=(60, 96, 46, 3.5), fg=caps_fg,
                avoid=lambda x, y: 100 < x < 126 and 44 < y < 66)


# ===================================================================== Elder Morel: the oldest cap in the hollow, lashing out with its threads
def morel_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=171, key=(-0.4, -0.8, 0.45))
    stem = R(f, 'stem', 0); cap = R(f, 'cap', -1); pit = R(f, 'pit', 0, default=f.get('cap')); fist = R(f, 'fist', -1, default=f.get('cap'))
    glw = ramp(f.get('glow', 'magic_teal'), None)
    pt.add(blob([(46, 98), (48, 70), (50, 52), (60, 46), (72, 46), (80, 52), (82, 70), (86, 98), (64, 102)]), stem, thick=14, fur=0.12, flow=90)
    pt.add(limb([(50, 58), (36, 66), (24, 58), (18, 46)], [12, 9, 7, 7]), stem, seam='all', bias=-0.08)
    pt.add(ell(17, 42, 6, 6), fist, thick=4, bias=-0.06)
    pt.add(limb([(80, 56), (94, 64), (106, 56), (112, 44)], [12, 9, 7, 7]), stem, seam='all')
    pt.add(ell(113, 40, 6.4, 6.4), fist, thick=4)
    pits = []
    for row in range(6):
        for col_ in range(5):
            x = 48 + col_ * 8 + (row % 2) * 4; y = 10 + row * 6.5
            pits.append((ell(x, y, 2.4, 2.0), pit, 0.0))
    pt.add(blob([(40, 48), (38, 26), (46, 8), (56, -2), (66, -6), (78, -2), (86, 8), (92, 26), (90, 48), (66, 50)]), cap, thick=16, marks=pits)
    img = pt.render(); px = Px(img)
    for (x, y) in [(50, 20), (70, 12), (82, 32), (58, 36)]: px.stamp(x, y, ['g'], {'g': glw[-1]})
    # the old face in the stem: heavy brows, glowing eyes, a long beard of threads
    ey = C(*f['eye']) if f.get('eye') else glw[-1]
    for (x, y) in [(56, 58), (70, 58)]:
        px.line([(x - 2, y - 2), (x + 3, y - 1)], PAL.darker(stem[1], 1))
        px.stamp(x, y, ['ee', 'eh'], {'e': ey, 'h': WHITE})
    for k in range(7): px.line([(56 + k * 2.4, 66), (55 + k * 2.6, 78 + (k % 3) * 2)], stem[-1] if k % 2 else stem[2])
    for (hx, hy, pts) in [(17, 42, [(8, 30), (12, 16), (4, 4)]), (113, 40, [(122, 28), (118, 14), (126, 2)])]:       # mycelial lash
        px.line([(hx, hy)] + pts, glw[3]); px.line([(hx + 1, hy)] + [(x + 1, y) for x, y in pts], glw[-1])
    extras(px, f, spine=None, head=(62, -4))
    place()
    return px.img()


def elder_morel(fi, f):
    glw = ramp(f.get('glow', 'magic_teal'), None)
    return card(f, 'fungal', morel_draw, (63, 58), glow=(64, 30, 50), horizon_y=74, fg=caps_fg,
                avoid=lambda x, y: 48 < x < 80 and 50 < y < 66)


CARDS = {'glow_capling': glow_capling, 'spore_slime': spore_slime, 'mycelid': mycelid, 'stalker_spider': stalker_spider,
         'shelf_tortoise': shelf_tortoise, 'elder_morel': elder_morel}
