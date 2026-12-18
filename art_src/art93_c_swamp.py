# 0.92.2 new card pictures: Mirefen (Bog Toad, Mire Slime, Reed Heron, Marsh Snapper, Mud Eel, Lantern Jelly, Bloom Shambler, Fen Croc).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_coast import jelly_draw, splash
from art93_c_meadow import slime_core


def swamp_water(s, mood, y0=80):
    w = ramp('water_swamp', None)
    if mood in ('night', 'dusk'): w = [PAL.darker(c, 1) for c in w]
    if mood == 'pale': w = [PAL.lighter(c, 1) for c in w]
    s.fill(s.yy >= y0 + 1.0 * np.sin(s.xx * 0.22), w[3])
    for k, y in enumerate(range(int(y0) + 4, 205, 6)):
        s.fill((np.abs(s.yy - y - np.sin(s.xx * 0.3 + k * 1.3) * 0.8) < 0.6) & (np.sin(s.xx * 0.4 + k) > 0.5), w[-1])
    return w


def reeds_fg(s, f, mood, xs=(4, 9, 14, 120, 126, 131)):
    pt = Painter(seed=141)
    rd = ramp('reed', None) if mood not in ('night', 'dusk') else [PAL.darker(c, 1) for c in ramp('reed', None)]
    for i, x in enumerate(xs):
        h = 26 + (i * 7) % 12
        pt.add(limb([(x, 108), (x + (i % 3 - 1) * 2, 108 - h)], [2.2, 1.4]), rd, thick=1, seam=False)
    img = pt.render(); px = Px(img)
    for i, x in enumerate(xs):
        if i % 2 == 0:
            h = 26 + (i * 7) % 12; px.stamp(x - 1 + (i % 3 - 1) * 2, 108 - h - 5, ['bb', 'bb', 'bb', 'bb', 'bb'], {'b': C('bark', 1)})
    s.over(px.img())


def lily(s, x, y, r, mood):
    lf = ramp('leaf', None) if mood not in ('night', 'dusk') else ramp('leaf_dark', None)
    s.fill((((s.xx - x) / r) ** 2 + ((s.yy - y) / (r * 0.35)) ** 2 <= 1) & ~((s.xx > x) & (np.abs(s.yy - y) < (s.xx - x) * 0.3)), lf[2])
    s.fill((((s.xx - x - 1) / (r * 0.7)) ** 2 + ((s.yy - y - 0.5) / (r * 0.2)) ** 2 <= 1) & ~((s.xx > x) & (np.abs(s.yy - y) < (s.xx - x) * 0.3)), lf[3])


# ===================================================================== Bog Toad: croaking on its lily pad at dusk, the throat ballooned
def bogtoad_draw(f, rim):
    place(rot=0, cx=64, cy=62, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=143, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wt = R(f, 'warts', 0)
    pt.add(blob([(84, 66), (98, 64), (104, 76), (100, 86), (86, 86), (80, 76)]), body, bias=-0.12, thick=8)
    pt.add(blob([(30, 74), (34, 58), (48, 48), (68, 46), (86, 52), (96, 64), (92, 80), (74, 88), (48, 88), (34, 84)]), body, thick=16,
           marks=[(blob([(44, 74), (70, 80), (88, 74), (84, 86), (60, 90), (44, 86)]), bel, 0.3, 0.1)])
    pt.add(blob([(24, 70), (38, 66), (46, 76), (42, 88), (28, 90), (20, 80)]), body, thick=9)
    pt.add(ell(32, 91, 9, 2.4), body, cast=False)
    pt.add(limb([(56, 76), (54, 86), (52, 92)], [8, 5.5, 5]), body, seam='all'); pt.add(ell(52, 93, 6, 2), body, cast=False)
    pt.add(blob([(56, 50), (72, 46), (90, 50), (98, 58), (92, 66), (74, 68), (60, 64)]), body, thick=8)
    pt.add(ell(80, 72, 13, 9), bel, thick=8, bias=0.08)                                                    # the croaking throat sac
    for (x, y) in [(68, 46), (86, 48)]: pt.add(ell(x, y, 5, 4.6), body, thick=4, cast=False)
    img = pt.render(); px = Px(img)
    eye_px(px, 67, 45, f, big=True); eye_px(px, 85, 47, f, big=True)
    px.line([(60, 62), (70, 64), (82, 64), (94, 60)], PAL.darker(body[0], 1))
    for (x, y) in [(46, 58), (56, 54), (40, 66), (50, 64), (30, 76), (96, 70), (62, 56), (36, 72)]:
        px.stamp(x, y, ['wh', 'ww'], {'w': wt[1], 'h': wt[3]})
    px.stamp(76, 68, ['.hh', 'hh.'], {'h': WHITE})
    extras(px, f, spine=[(50, 50), (60, 47), (70, 46)], head=(68, 42), hscale=0.9)
    place()
    return px.img()


def bog_toad(fi, f):
    return card(f, 'swamp', bogtoad_draw, (76, 46), glow=(64, 64, 44), horizon_y=62, moods={'base': 'dusk'},
                bg=lambda s, f_, m: (swamp_water(s, m, 78), lily(s, 62, 92, 40, m)), fg=reeds_fg, avoid=lambda x, y: 60 < x < 94 and 38 < y < 80)


# ===================================================================== Mire Slime: rising out of the mud to engulf
def mire_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=145, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); wet = R(f, 'wet', -1); sh = R(f, 'shine', 0, default='salt'); rd = ramp(f.get('reed', 'reed'), None)
    m = blob([(20, 88), (24, 66), (34, 48), (50, 34), (66, 30), (82, 36), (96, 50), (104, 70), (108, 88), (92, 92), (64, 94), (36, 92)])
    pt.add(m, body, thick=20, fur=0.08, flow=90, marks=[(blob([(30, 80), (60, 70), (98, 78), (100, 90), (60, 94), (28, 90)]), wet, 0.35, -0.04)])
    for (a, b) in [((28, 60), (16, 44)), ((100, 58), (114, 42))]:                                       # mud arms reaching out
        pt.add(limb([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 4), b], [12, 9, 7]), body, thick=5, fur=0.1)
    img = pt.render(); px = Px(img)
    px.stamp(46, 40, ['.ww', 'ww.'], {'w': sh[-1]}); px.stamp(86, 44, ['w', 'w'], {'w': sh[-1]})
    ey = C(*f['eye']) if f.get('eye') else C('salt', 3)
    px.stamp(52, 56, ['.eee', 'eeke', '.eee'], {'e': ey, 'k': INK}); px.stamp(72, 56, ['eee.', 'ekee', 'eee.'], {'e': ey, 'k': INK})
    px.stamp(58, 66, ['kkkkkkkk', '.kkkkkk.'], {'k': PAL.darker(body[0], 1)})
    for (x, y) in [(16, 46), (114, 44), (40, 90), (90, 92)]:
        px.line([(x, y), (x, y + 5)], body[1])                                                             # drips
    q = Painter(seed=146); q.add(limb([(64, 32), (66, 18), (72, 8)], [2.2, 1.8, 1.2]), rd, thick=1, seam=False)
    q.add(ell(74, 10, 3, 1.6, -30), ramp('leaf', None), thick=1, seam=False); paste_over(px, q.render())
    extras(px, f, spine=[(48, 36), (60, 31), (72, 32)], head=None)
    place()
    return px.img()


def mire_slime(fi, f):
    return card(f, 'swamp', mire_draw, (64, 58), glow=(64, 60, 46), horizon_y=62, bg=lambda s, f_, m: swamp_water(s, m, 80),
                fg=reeds_fg, avoid=lambda x, y: 46 < x < 82 and 48 < y < 70)


# ===================================================================== Reed Heron: the spear strike into the shallows
def heron_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=147, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hd = R(f, 'head', -1, default=f['body']); wg = R(f, 'wing'); tp = R(f, 'tip', 0)
    bk = R(f, 'beak', 0); lg = R(f, 'legs', 0, default=f.get('beak')); st = R(f, 'stripe', 0) if f.get('stripe') else tp
    pt.add(limb([(46, 58), (45, 72), (42, 92)], [5, 3, 2.6]), lg, thick=1.2, bias=-0.14)
    pt.add(limb([(54, 58), (57, 72), (58, 92)], [5.4, 3.2, 2.8]), lg, thick=1.2)
    pt.add(blob([(20, 46), (28, 36), (46, 30), (62, 32), (72, 42), (68, 56), (52, 62), (32, 58)]), body, thick=12,
           marks=[(blob([(50, 52), (68, 46), (70, 56), (52, 64)]), bel, 0.2, 0.08)])
    pt.add(blob([(14, 46), (28, 34), (50, 32), (62, 42), (50, 54), (26, 56), (8, 54)]), wg, thick=6,
           marks=[(poly([(0, 48), (22, 44), (24, 60), (0, 60)]), tp, 0.2)])
    # the neck uncoiled in the strike, the bill stabbing down into the water
    neck = [(64, 40), (74, 32), (84, 34), (91, 46), (96, 60)]
    pt.add(limb(neck, [10, 7.5, 6, 5.4, 5], n=10), hd, thick=3, seam=False, cast=False,
           marks=[(limb([(66, 40), (76, 34), (84, 38)], [2.4, 2, 2]), st, 0.0)])
    pt.add(ell(97, 62, 5.5, 4.6, 60), hd, thick=3.5, cast=False)
    pt.add(blob([(98, 64), (104, 72), (110, 82), (106, 80), (99, 70)]), bk, thick=1.6, cast=False)
    img = pt.render(); px = Px(img)
    for (x, y, b) in [(42, 92, -1), (58, 92, 1)]:                                                           # long toes
        px.line([(x - 4, y + 0.5), (x + 4, y + 0.5)], PAL.darker(lg[0], 0 if b > 0 else 1)); px.line([(x, y), (x + 2 * b, y - 1)], lg[1])
    eye_px(px, 96, 60, f, default=('petal_yellow', 3))
    px.line([(92, 58), (100, 58), (104, 56)], st[0])                                                       # the black crest stripe
    px.line([(96, 56), (102, 52)], st[0])
    q = Painter(seed=148); fr = ramp('skin_goblin', None)                                                  # the frog it just speared
    q.add(ell(110, 84, 4, 3), fr, thick=2, seam=False); paste_over(px, q.render())
    splash(px, [(108, 86, 7)], C('foam', 2), C('cloth_white', 4))
    extras(px, f, spine=None, head=(96, 56), hscale=0.6)
    place()
    return px.img()


def reed_heron(fi, f):
    return card(f, 'swamp', heron_draw, (96, 60), glow=(64, 52, 44), horizon_y=62, bg=lambda s, f_, m: swamp_water(s, m, 80),
                fg=reeds_fg, avoid=lambda x, y: 86 < x < 112 and 50 < y < 88)


# ===================================================================== Marsh Snapper: the rock that bites, neck shot out, jaws wide
def marsh_draw(f, rim):
    place(rot=0, cx=64, cy=62, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=149, key=(-0.35, -0.82, 0.45))
    sk = R(f, 'skin', 0); sh = R(f, 'shell', -1); rm = R(f, 'rim', -1); bk = R(f, 'beak', -1)
    cw = f.get('claw', ('bark_pale', 3))
    pt.add(limb([(30, 76), (24, 86), (20, 92)], [9, 7, 6]), sk, bias=-0.12)
    pt.add(limb([(64, 78), (68, 86), (70, 92)], [9, 7, 6]), sk, bias=-0.12)
    shell = blob([(10, 78), (14, 60), (28, 48), (48, 44), (68, 48), (80, 60), (82, 76), (46, 84)])
    pt.add(shell, sh, thick=14, flat=0.15, marks=[(poly([(x - 1.5, 44), (x + 1.5, 44), (x + 1, 82), (x - 1, 82)]), PAL_STEP(sh), 0.0) for x in (30, 46, 62)])
    for x in (24, 38, 52, 66):
        pt.add(tri((x - 4, 50 - (x == 38 or x == 52) * 2), (x + 4, 50 - (x == 38 or x == 52) * 2), (x, 42 - (x == 38 or x == 52) * 3)), sh, thick=2, seam='all')
    pt.add(poly([(8, 74), (84, 72), (84, 79), (8, 81)]), rm, thick=3, seam='all')
    pt.add(limb([(20, 80), (14, 88), (10, 93)], [10, 8, 7]), sk, seam='all')
    pt.add(limb([(56, 80), (60, 88), (62, 94)], [10, 8, 7]), sk, seam='all')
    # neck shot out and the head striking, jaws open
    pt.add(limb([(74, 64), (88, 58), (98, 54)], [14, 12, 11]), sk, seam=False, cast=False, fur=0.06, flow=0)
    pt.add(blob([(94, 56), (104, 58), (114, 62), (116, 66), (108, 68), (98, 64)]), sk, thick=3)                  # lower jaw
    pt.add(blob([(92, 50), (100, 44), (110, 44), (118, 48), (122, 54), (116, 58), (104, 58), (94, 56)]), sk, thick=6,
           marks=[(blob([(110, 46), (120, 50), (123, 56), (114, 58)]), bk, 0.0)])
    img = pt.render(); px = Px(img)
    eye_px(px, 104, 48, f, default=('petal_yellow', 2))
    px.stamp(100, 57, ['mmmmmmmmmmmm', '.mmmmmmmmmm.', '...mmmmmm...'], {'m': C('berry', 0)})
    for (x, y) in [(10, 94), (14, 94), (60, 95), (64, 95)]: px.stamp(x, y - 1, ['cc', '.c'], {'c': C(*cw)})
    extras(px, f, spine=[(26, 48), (40, 44), (54, 45)], head=(102, 44))
    place()
    return px.img()


def marsh_snapper(fi, f):
    return card(f, 'swamp', marsh_draw, (104, 48), glow=(64, 60, 44), horizon_y=62, shadow=(48, 94, 40, 3.5),
                bg=lambda s, f_, m: swamp_water(s, m, 84), fg=reeds_fg, avoid=lambda x, y: 92 < x < 124 and 40 < y < 64)


# ===================================================================== Mud Eel: rearing out of the mud, crackling with sparks
def eel_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=151, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); fn = R(f, 'fin', -1, default=f['body'])
    path = [(20, 96), (26, 80), (44, 74), (60, 82), (74, 86), (86, 74), (88, 56), (82, 40), (88, 26), (100, 20)]
    finm = limb([(p[0], p[1] - 5) for p in path[2:9]], [3, 4, 4, 4, 4, 3, 2], n=6)
    pt.add(finm, fn, thick=1.5, seam=False, flat=0.3)
    pt.add(limb(path, [6, 9, 10, 10, 10, 10, 10, 9, 9, 8], n=8), body, thick=5,
           marks=[(limb([(p[0] + 2, p[1] + 3) for p in path], [2.4] * 10, n=8), bel, 0.0, 0.06)])
    pt.add(blob([(96, 16), (106, 14), (116, 18), (120, 24), (112, 28), (100, 28)]), body, thick=5)
    img = pt.render(); px = Px(img)
    sp = f.get('spots')
    if sp:
        for (x, y) in [(40, 74), (58, 80), (76, 84), (86, 66), (86, 48), (86, 32)]: px.dot(x, y, C(*sp) if isinstance(sp, tuple) else C(sp, 3))
    eye_px(px, 108, 18, f, default=('petal_yellow', 2))
    px.line([(108, 24), (116, 24), (120, 22)], PAL.darker(body[0], 1))
    lt = C('petal_yellow', 4); lt2 = C('magic_gold', 3)                                                       # sparks
    for pts in ([(96, 6), (100, 10), (96, 14)], [(118, 8), (114, 12), (120, 14)], [(70, 60), (66, 56), (70, 52)], [(100, 50), (104, 46), (100, 42)],
                [(30, 66), (34, 70), (30, 74)], [(56, 66), (52, 62), (58, 60)]):
        px.line(pts, lt); px.dot(pts[1][0] + 1, pts[1][1], lt2)
    extras(px, f, spine=[(50, 70), (62, 76), (84, 60)], head=(106, 14), hscale=0.7)
    place()
    return px.img()


def mud_eel(fi, f):
    return card(f, 'swamp', eel_draw, (108, 18), glow=(70, 54, 46), horizon_y=62, bg=lambda s, f_, m: swamp_water(s, m, 86),
                fg=reeds_fg, avoid=lambda x, y: 96 < x < 122 and 8 < y < 30)


# ===================================================================== Lantern Jelly: drifting over the night water, its lantern lit
def lantern_draw(f, rim):
    g = dict(f); g.setdefault('bell', f.get('bell', 'water_teal'))
    img = jelly_draw(g, rim, cx=64, cy=34)
    place(rot=0, cx=64, cy=50, k=1.0)
    px = Px(img); lt = ramp(f.get('lantern', 'fire'), None)
    q = Painter(seed=152, outline=False, amb=0.7)
    q.add(ell(64, 30, 6, 7), lt, thick=3, seam=False, cast=False)
    paste_over(px, q.render())
    px.stamp(62, 28, ['.w.', 'www', '.w.'], {'w': lt[-1]})
    place()
    return px.img()


def lantern_jelly(fi, f):
    def bg(s, f_, m):
        swamp_water(s, m, 78)
        lt = ramp(f_.get('lantern', 'fire'), None)
        s.fill((((s.xx - 64) / 20) ** 2 + ((s.yy - 92) / 3) ** 2) <= 1, lt[2])                          # its glow on the water
        s.fill((((s.xx - 64) / 10) ** 2 + ((s.yy - 92) / 1.6) ** 2) <= 1, lt[-1])
    return card(f, 'swamp', lantern_draw, (64, 30), glow=(64, 36, 40), horizon_y=62, bg=bg, moods={'base': 'night', 'wild': 'dusk', 'pale': 'dusk'},
                fg=reeds_fg, avoid=lambda x, y: 44 < x < 84 and 14 < y < 46)


# ===================================================================== Bloom Shambler: shambling closer, the petal storm swirling off it
def shambler_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=153, key=(-0.4, -0.8, 0.45))
    stk = R(f, 'stalk', 0); lf = R(f, 'leaf', 0); pe = R(f, 'petal', 0); ce = R(f, 'centre', 0)
    for (pts, w) in [([(58, 80), (52, 90), (46, 96)], [7, 5, 3]), ([(70, 80), (78, 90), (84, 96)], [7, 5, 3])]:
        pt.add(limb(pts, w), stk, seam='all')                                                                 # root feet
    pt.add(limb([(64, 84), (62, 64), (64, 44), (66, 34)], [12, 10, 8, 7]), stk, thick=5, fur=0.06, flow=90)
    for (a, b, c_, dl) in [((60, 66), (40, 56), (24, 40), -0.1), ((68, 62), (88, 52), (104, 38), 0.0)]:        # leaf arms
        pt.add(limb([a, b, c_], [5, 4, 2]), stk, bias=dl, seam='all')
        pt.add(blob([b, (b[0] + (c_[0] - b[0]) * 0.5 - 6, b[1] - 8), c_, (b[0] + (c_[0] - b[0]) * 0.5 + 6, b[1] + 6)]), lf, thick=3, bias=dl, seam='all',
               marks=[(limb([b, c_], [1, 1]), PAL_STEP(lf), 0.0)])
    petals = None
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        e = ell(66 + 12 * math.cos(a), 28 + 12 * math.sin(a), 8, 5, math.degrees(a)); petals = e if petals is None else petals | e
    pt.add(petals, pe, thick=4, fur=0.1, flow=0)
    pt.add(ell(66, 28, 8, 8), ce, thick=5)
    img = pt.render(); px = Px(img)
    px.stamp(63, 25, ['.kkk.', 'kkyyk', 'kyywk', 'kkyyk', '.kkk.'], {'k': INK, 'y': C('petal_yellow', 2), 'w': WHITE})   # the eye in the bloom
    extras(px, f, spine=None, head=(62, 16), hscale=0.8)
    place()
    return px.img()


def petal_storm(s, f, mood):
    pe = ramp(f.get('petal', 'cloth_pink'), None); rng = np.random.RandomState(7)
    for i in range(36):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(26, 60); x = 66 + r * math.cos(a); y = 40 + r * math.sin(a) * 0.8
        s.fill((((s.xx - x) / 1.6) ** 2 + ((s.yy - y) / 0.9) ** 2) <= 1, pe[-1] if i % 2 else pe[2])


def bloom_shambler(fi, f):
    return card(f, 'swamp', shambler_draw, (65, 27), glow=(64, 46, 44), horizon_y=62, shadow=(66, 96, 26, 3), fg=petal_storm,
                avoid=lambda x, y: 52 < x < 80 and 14 < y < 42)


# ===================================================================== Fen Croc: bursting from the water, jaws gaping
def croc_draw(f, rim):
    place(rot=-8, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=155, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); pl = R(f, 'plates', -1, default=f['body'])
    cw = f.get('claw', ('bark_pale', 3))
    pt.add(limb([(4, 80), (18, 74), (34, 72)], [6, 10, 14]), body, bias=-0.06)                                  # the tail behind
    pt.add(limb([(38, 76), (32, 84), (30, 91)], [9, 7, 6]), body, bias=-0.14)                                   # far hind leg
    pt.add(limb([(74, 74), (80, 82), (80, 89)], [8, 6, 5]), body, bias=-0.14)                                   # far front leg
    pt.add(blob([(28, 78), (34, 66), (52, 60), (72, 58), (86, 62), (88, 74), (70, 82), (44, 84)]), body, thick=11,
           marks=[(blob([(40, 80), (70, 76), (88, 70), (84, 82), (56, 86)]), bel, 0.25, 0.08)])
    for x in range(36, 84, 7):                                                                                   # back plates
        pt.add(tri((x - 3, 62 - (x - 36) * 0.08), (x + 3, 62 - (x - 36) * 0.08), (x, 56 - (x - 36) * 0.08)), pl, thick=1.4, seam='all')
    pt.add(limb([(44, 78), (38, 88), (36, 95)], [10, 8, 7]), body, seam='all')                                   # near hind leg
    pt.add(limb([(80, 76), (88, 84), (88, 93)], [9, 7, 6]), body, seam='all')                                    # near front leg
    # the head: long flat jaws gaping, teeth all along
    pt.add(blob([(80, 64), (96, 66), (112, 72), (126, 74), (126, 78), (110, 80), (90, 76)]), body, thick=4)       # lower jaw
    pt.add(blob([(78, 64), (86, 54), (98, 50), (112, 48), (126, 50), (130, 54), (114, 56), (96, 60), (84, 66)]), body, thick=5)
    pt.add(ell(92, 52, 4, 3.4), body, thick=2.4, cast=False)                                                     # eye bump
    img = pt.render(); px = Px(img)
    eye_px(px, 91, 50, f, default=('petal_yellow', 3))
    px.stamp(96, 58, ['mmmmmmmmmmmmmmmmmmmmmmmm', '.mmmmmmmmmmmmmmmmmmmmm..', '...mmmmmmmmmmmmmmmmm....'], {'m': C('berry', 0)})
    for x in range(96, 128, 3): px.stamp(x, 56.5, ['w', 'w'], {'w': WHITE}); px.dot(x + 1, 61, WHITE)
    px.stamp(127, 50, ['kk'], {'k': INK})
    for (x, y) in [(34, 96), (38, 96), (86, 94), (90, 94)]: px.stamp(x, y - 1, ['cc', '.c'], {'c': C(*cw)})
    extras(px, f, spine=[(44, 60), (56, 58), (68, 57)], head=(98, 48))
    place()
    return px.img()


def croc_fg(s, f, mood):
    w = ramp('water_swamp', None)
    for (x, y, rx) in [(70, 92, 30), (24, 90, 16)]:
        s.fill((np.abs(((s.xx - x) / rx) ** 2 + ((s.yy - y) / (rx * 0.12)) ** 2 - 1) < 0.3), w[-1])
    rng = np.random.RandomState(3)
    for i in range(24):
        x = rng.normal(80, 22); y = rng.uniform(64, 92)
        s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), C('foam', 2))


def fen_croc(fi, f):
    return card(f, 'swamp', croc_draw, (92, 48), glow=(70, 60, 44), horizon_y=60, bg=lambda s, f_, m: swamp_water(s, m, 82),
                fg=croc_fg, avoid=lambda x, y: 82 < x < 132 and 40 < y < 76)


CARDS = {'bog_toad': bog_toad, 'mire_slime': mire_slime, 'reed_heron': reed_heron, 'marsh_snapper': marsh_snapper, 'mud_eel': mud_eel,
         'lantern_jelly': lantern_jelly, 'bloom_shambler': bloom_shambler, 'fen_croc': fen_croc}
