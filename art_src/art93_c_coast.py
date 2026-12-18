# 0.92.2 new card pictures: Saltwind Coast (Tide Crab, Salt Gull, Shore Seal, Reef Jelly, Tidepool Snail, Surf Otter, Sea Serpent,
# Harbor Pelican).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_b import crab_body


def water_band(s, mood, y0=78, ramp_name='water'):
    """Sea across the lower part: bands, foam lines, a wet edge."""
    w = ramp(ramp_name, None)
    if mood in ('night', 'dusk'): w = [PAL.darker(c, 1) for c in w]
    if mood == 'pale': w = [PAL.lighter(c, 1) for c in w]
    s.fill(s.yy >= y0 + 1.2 * np.sin(s.xx * 0.2), w[4])
    for k, y in enumerate(range(int(y0) + 3, 205, 5)):
        s.fill((s.yy >= y + 1.2 * np.sin(s.xx * 0.2 + k)) & (s.yy < y + 5), w[max(1, 4 - k // 3)])
        s.fill((np.abs(s.yy - y - np.sin(s.xx * 0.3 + k * 1.7)) < 0.6) & (np.sin(s.xx * 0.45 + k) > 0.4), w[-1])
    return w


def splash(px, pts, col, col2):
    for (x, y, r) in pts:
        for k in range(7):
            a = math.radians(-160 + k * 23); L = r * (0.6 + 0.4 * ((k * 3) % 4) / 3)
            px.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], col if k % 2 else col2)


# ===================================================================== Tide Crab: scuttling sideways up the beach, claws up
def tidecrab_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=121, key=(-0.35, -0.82, 0.45))
    sh = R(f, 'shell', main=True); bel = R(f, 'belly'); cl = R(f, 'claw'); lg = R(f, 'legs', -1, default=f.get('shell')); tp = R(f, 'tip', 0)
    (ex1, ey1), (ex2, ey2) = crab_body(pt, sh, cl, lg, bel, cx=64, cy=70, w=30, h=16)
    img = pt.render(); px = Px(img)
    for (x, y) in [(ex1, ey1 + 1), (ex2 - 1, ey2 + 1)]:
        px.stamp(x - 0.5, y, ['kk', 'kw'], {'k': INK, 'w': WHITE})
    if tp:
        for (x, y) in [(28, 26), (100, 26)]: px.stamp(x, y, ['tt', 't.'], {'t': tp[1]})
    for (x, y) in [(52, 60), (60, 58), (68, 58), (76, 60)]: px.dot(x, y, PAL.lighter(sh[-1], 1))
    extras(px, f, spine=[(50, 56), (60, 54), (70, 54), (80, 56)], head=None)
    place()
    return px.img()


def beach_fg(s, f, mood):
    pt = Painter(seed=122)
    for (x, y, c) in [(18, 100, 'salt'), (110, 102, 'petal_red'), (124, 98, 'salt')]:
        pt.add(blob([(x - 4, y), (x, y - 3), (x + 4, y), (x, y + 1)]), ramp(c, None), thick=1.4, seam=False)
    s.over(pt.render())


def tide_crab(fi, f):
    return card(f, 'coast', tidecrab_draw, (64, 46), glow=(64, 56, 44), horizon_y=56, shadow=(64, 94, 44, 4), fg=beach_fg,
                avoid=lambda x, y: 46 < x < 82 and 36 < y < 56)


# ===================================================================== Salt Gull: swooping to snatch a fish off the waves
def gull_draw(f, rim):
    place(rot=-10, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=123, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hd = R(f, 'head', -1, default=f['body']); wg = R(f, 'wing'); tp = R(f, 'tip', 0)
    bk = R(f, 'beak', 0); lg = R(f, 'legs', 0, default=f.get('beak'))
    def wing(base, tip, mid, back, dl):
        m = poly([base, mid, tip, (tip[0] - 4, tip[1] + 4), back])
        pt.add(m, wg, thick=3, bias=dl, flat=0.3,
               marks=[(poly([tip, (tip[0] - 14, tip[1] + 2), (tip[0] - 12, tip[1] + 8), (tip[0] - 4, tip[1] + 4)]), tp, 0.0)])
    wing((60, 42), (20, 6), (40, 18), (50, 50), -0.12)                                                     # far wing raised
    pt.add(blob([(30, 48), (16, 44), (14, 50), (28, 54)]), body, thick=2.4)                                 # tail
    pt.add(blob([(28, 50), (40, 42), (60, 40), (76, 44), (82, 50), (76, 56), (56, 58), (38, 56)]), body, thick=9,
           marks=[(blob([(40, 54), (60, 56), (78, 52), (74, 58), (54, 60)]), bel, 0.2, 0.1)])
    pt.add(ell(84, 44, 7.5, 6.5), hd, thick=5)
    pt.add(blob([(90, 42), (102, 44), (98, 46.5), (90, 46)]), bk, thick=1.6)
    pt.add(blob([(90, 47), (100, 49), (96, 51), (90, 50)]), bk, thick=1.4, bias=-0.08)
    pt.add(limb([(60, 56), (64, 66), (70, 70)], [2.4, 2, 1.6]), lg, thick=1, seam='all')
    wing((62, 44), (40, 92), (52, 74), (70, 54), 0.0)                                                      # near wing swept down
    img = pt.render(); px = Px(img)
    eye_px(px, 85, 42, f, default=('petal_yellow', 3))
    px.dot(99, 47, C('petal_red', 3))                                                                        # the red spot on its bill
    fish = Painter(seed=124); fr = ramp('silver', None) if 'silver' in PAL.ramps else ramp('steel', None)
    fish.add(blob([(96, 50), (102, 49), (108, 52), (104, 55), (98, 54)]), fr, thick=2, seam=False)
    fish.add(tri((96, 52), (91, 48), (91, 56)), fr, thick=1, seam=False)
    paste_over(px, fish.render())
    extras(px, f, spine=None, head=(82, 38), hscale=0.7)
    place()
    return px.img()


def salt_gull(fi, f):
    return card(f, 'coast', gull_draw, (84, 42), glow=(64, 50, 46), horizon_y=56,
                fg=lambda s, f_, m: water_band(s, m, 82), avoid=lambda x, y: 74 < x < 106 and 34 < y < 54)


# ===================================================================== Shore Seal: up on its warm rock, slapping a flipper
def seal_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=125, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); fl = R(f, 'flipper', -1, default=f['body']); sp = R(f, 'spots', 0) if f.get('spots') else None
    pt.add(blob([(14, 76), (22, 72), (30, 76), (24, 80), (12, 82), (6, 78)]), fl, thick=2.4, bias=-0.1)          # far hind flipper
    marks = [(blob([(40, 76), (70, 70), (90, 62), (92, 74), (60, 82), (38, 82)]), bel, 0.3, 0.1)]
    if sp: marks += [(ell(x, y, 2, 1.4), PAL_STEP(sp), 0.0) for (x, y) in [(40, 66), (52, 62), (62, 60), (48, 70), (72, 58), (30, 70)]]
    pt.add(blob([(18, 76), (30, 66), (50, 58), (70, 52), (86, 46), (96, 50), (98, 62), (90, 72), (66, 80), (36, 82), (20, 80)]), body, thick=14, marks=marks)
    pt.add(blob([(10, 74), (20, 70), (28, 74), (22, 80), (8, 82)]), fl, thick=2.4)                                 # near hind flipper
    pt.add(blob([(84, 46), (90, 34), (100, 28), (110, 30), (117, 37), (114, 46), (100, 50), (90, 52)]), body, thick=8,
           marks=[(blob([(106, 38), (118, 37), (117, 45), (108, 48), (103, 44)]), bel, 0.0, 0.1)])               # head with a pale muzzle
    pt.add(blob([(84, 64), (90, 66), (98, 72), (106, 78), (98, 80), (88, 76), (82, 70)]), fl, thick=3)          # front flipper planted on the rock
    img = pt.render(); px = Px(img)
    px.stamp(101, 32, ['.kkk.', 'kkkwk', 'kkkkk', '.kkk.'], {'k': INK, 'w': WHITE})                                  # big dark seal eye
    px.stamp(116, 37, ['kk', 'k.'], {'k': INK})
    for (a, b) in [((112, 41), (120, 40)), ((112, 42), (120, 44))]: px.line([a, b], WHITE)
    px.line([(110, 44), (113, 45)], INK)
    extras(px, f, spine=[(46, 58), (58, 54), (70, 50)], head=(104, 28), hscale=0.8)
    place()
    return px.img()


def rock_bg(s, f, mood):
    pt = Painter(seed=126, key=(-0.4, -0.8, 0.45))
    st = ramp('stone', None)
    pt.add(blob([(-6, 104), (0, 84), (20, 74), (60, 72), (100, 76), (122, 86), (130, 104)]), st, thick=10, flat=0.3)
    s.over(pt.render())


def shore_seal(fi, f):
    return card(f, 'coast', seal_draw, (104, 34), glow=(64, 54, 44), horizon_y=56,
                bg=lambda s, f_, m: (water_band(s, m, 70), rock_bg(s, f_, m)), avoid=lambda x, y: 92 < x < 120 and 24 < y < 50)


# ===================================================================== Reef Jelly: drifting over the reef, its sting trailing
def under_bg(s, f, mood):
    """Under the water: deep bands, light rays from above, coral at the bottom."""
    w = ramp('water_teal', None) if mood not in ('night', 'dusk') else ramp('cloth_navy', None)
    s.vgrad(-22, 202, [w[5] if len(w) > 5 else w[-1], w[4], w[3], w[3], w[2], w[2], w[1]], top=True, wob=2)
    for x0 in (20, 52, 90):
        s.shade((s.xx > x0 + (s.yy + 22) * 0.3) & (s.xx < x0 + 8 + (s.yy + 22) * 0.35) & (s.yy < 90), -1)
    pt = Painter(seed=127)
    for (x, c) in [(10, 'leaf_blossom'), (24, 'cloth_orange'), (110, 'magic_teal'), (124, 'leaf_blossom')]:
        for k in range(4):
            pt.add(limb([(x, 106), (x + (k - 1.5) * 3, 94 - k * 2), (x + (k - 1.5) * 5, 86 - k * 3)], [3, 2.4, 2]), ramp(c, None), thick=1.4, seam=False)
    s.over(pt.render())
    rng = np.random.RandomState(5)
    for i in range(14):
        x = rng.uniform(0, 134); y = rng.uniform(-20, 100)
        s.fill(((s.xx - x) ** 2 + (s.yy - y) ** 2 <= 1.2), C('foam', 2))


def jelly_draw(f, rim, cx=64, cy=36):
    place(rot=0, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=129, key=(-0.4, -0.8, 0.45), amb=0.25)
    bell = R(f, 'bell', main=True) or R(f, 'body', main=True); rm = R(f, 'rim', -1, default=f.get('bell')); tn = R(f, 'arms', 0, default=f.get('bell'))
    sp = R(f, 'spots', 0) if f.get('spots') else None
    for i in range(9):                                                                                         # long trailing tentacles
        x0 = cx - 18 + i * 4.5; ph = i * 0.9
        pts = [(x0, cy + 10)] + [(x0 + 4 * math.sin(ph + k * 0.7), cy + 10 + k * 9) for k in range(1, 8)]
        pt.add(limb(pts, [2.2, 1.6, 1.2, 0.8]), tn, thick=0.8, seam=False, cast=False, bias=-0.05)
    for i in range(4):                                                                                         # frilly oral arms
        x0 = cx - 8 + i * 5.3
        pt.add(limb([(x0, cy + 8), (x0 + 3 * math.sin(i), cy + 22), (x0 - 2, cy + 34)], [4.5, 3.6, 2]), rm, thick=1.6, fur=0.25, seam=False)
    marks = [(ell(cx + dx_, cy + dy_, 2.4, 1.8), sp, 0.0) for (dx_, dy_) in [(-10, -4), (0, -10), (10, -4), (-4, 2), (6, 2)]] if sp else []
    pt.add(blob([(cx - 24, cy + 10), (cx - 22, cy - 6), (cx - 12, cy - 16), (cx, cy - 19), (cx + 12, cy - 16), (cx + 22, cy - 6), (cx + 24, cy + 10),
                 (cx + 16, cy + 12), (cx + 8, cy + 9), (cx, cy + 12), (cx - 8, cy + 9), (cx - 16, cy + 12)]), bell, thick=12, marks=marks)
    img = pt.render(); px = Px(img)
    px.stamp(cx - 14, cy - 12, ['.www', 'www.', 'ww..'], {'w': WHITE})
    px.stamp(cx - 7, cy, ['kk', 'kk'], {'k': INK}); px.stamp(cx + 5, cy, ['kk', 'kk'], {'k': INK})
    extras(px, f, spine=None, head=(cx - 2, cy - 18), hscale=0.8)
    place()
    return px.img()


def reef_jelly(fi, f):
    return card(f, 'coast', jelly_draw, (64, 36), glow=None, horizon_y=56, bg=under_bg, avoid=lambda x, y: 40 < x < 88 and 16 < y < 52)


# ===================================================================== Tidepool Snail: inching over the rocks of its pool
def snail_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=131, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); sh = R(f, 'shell', 0); bd = R(f, 'band', -1); lp = R(f, 'lip', 0, default='cloth_pink')
    pt.add(blob([(18, 86), (30, 78), (60, 76), (90, 74), (104, 70), (112, 76), (108, 84), (80, 88), (40, 90)]), body, thick=8,
           marks=[(poly([(10, 86), (120, 82), (120, 92), (10, 92)]), PAL_STEP(body), 0.0)])
    pt.add(limb([(100, 72), (108, 58), (110, 46)], [8, 6, 5]), body, thick=3)                                       # head and neck raised
    for (bx, tip) in [((104, 50), (100, 34)), ((110, 48), (116, 32))]:
        pt.add(limb([bx, tip], [2.2, 1.6]), body, thick=1, seam=False, cast=False)
        pt.add(ell(tip[0], tip[1], 2.2, 2.2), body, thick=1.2, cast=False)
    shell = ell(58, 52, 26, 25)
    spiral = None
    for k in range(60):
        t = k / 60.0 * 2.6 * math.pi; r = 22 - t * 2.6
        e = ell(58 + r * math.cos(t), 52 + r * math.sin(t), 2.4, 2.4); spiral = e if spiral is None else spiral | e
    pt.add(shell, sh, thick=14, marks=[(spiral, bd, 0.0), (blob([(36, 70), (60, 78), (82, 70), (76, 80), (48, 80)]), lp, 0.0)])
    img = pt.render(); px = Px(img)
    for (x, y) in [(99, 33), (115, 31)]: px.stamp(x, y, ['k'], {'k': INK})
    px.stamp(44, 36, ['.ww', 'ww.'], {'w': WHITE})
    extras(px, f, spine=[(44, 30), (56, 27), (68, 28)], head=None)
    place()
    return px.img()


def pool_bg(s, f, mood):
    w = ramp('water_teal', None); st = ramp('stone', None)
    pt = Painter(seed=132, key=(-0.4, -0.8, 0.45))
    pt.add(blob([(-8, 108), (-4, 88), (30, 80), (90, 80), (128, 86), (142, 108)]), st, thick=9, flat=0.3)
    s.over(pt.render())
    s.fill((((s.xx - 20) / 18) ** 2 + ((s.yy - 98) / 5) ** 2) <= 1, w[3]); s.fill((((s.xx - 116) / 16) ** 2 + ((s.yy - 100) / 4) ** 2) <= 1, w[3])


def tidepool_snail(fi, f):
    return card(f, 'coast', snail_draw, (108, 34), glow=(60, 54, 44), horizon_y=56, bg=lambda s, f_, m: (water_band(s, m, 68), pool_bg(s, f_, m)),
                avoid=lambda x, y: 94 < x < 122 and 24 < y < 44)


# ===================================================================== Surf Otter: floating on its back, cracking a shell on its favourite rock
def otter_draw(f, rim):
    place(rot=-6, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=133, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); pl = R(f, 'pale', 0, default='fur_cream')
    pt.add(limb([(30, 66), (18, 62), (8, 58)], [10, 8, 4]), body, fur=0.15, flow=180, bias=-0.06)                  # tail
    pt.add(blob([(26, 70), (34, 60), (56, 56), (80, 56), (96, 60), (100, 70), (86, 76), (50, 78)]), body, thick=11, fur=0.16, flow=180,
           marks=[(blob([(60, 56), (90, 56), (98, 64), (80, 66), (60, 64)]), pl, 0.25, 0.06)])
    for (x, y) in [(34, 58), (44, 56)]: pt.add(ell(x, y, 4.4, 3.2, -30), body, thick=2.4)                           # feet up out of the water
    pt.add(ell(104, 58, 11, 10), body, thick=7, fur=0.1, marks=[(ell(108, 60, 7, 6), pl, 0.0, 0.08)])               # head, face up
    pt.add(ell(98, 49, 3, 2.6), body, thick=1.8, cast=False); pt.add(ell(108, 48, 3, 2.6), body, thick=1.8, cast=False)
    pt.add(ell(74, 50, 5.4, 4.8), ramp('stone', None), thick=3)                                                     # the favourite rock on its chest
    pt.add(limb([(84, 58), (78, 52), (72, 46)], [4.4, 3.6, 3.4]), body, seam='all')                                 # paws round the shell
    pt.add(blob([(64, 44), (70, 38), (76, 40), (74, 46), (66, 48)]), ramp('petal_red', None), thick=2)              # the shell
    pt.add(limb([(88, 60), (80, 46), (72, 40)], [4.4, 3.6, 3.2]), body, seam='all')
    img = pt.render(); px = Px(img)
    eye_px(px, 101, 54, f, big=True, default=('cloth_brown', 0)); eye_px(px, 108, 54, f, big=True, default=('cloth_brown', 0))
    px.stamp(105, 60, ['kk', '.k'], {'k': INK})
    for (a, b) in [((100, 62), (94, 63)), ((111, 62), (116, 63))]: px.line([a, b], WHITE)
    for (x, y) in [(68, 34), (74, 32), (62, 36)]: px.dot(x, y, WHITE)                                               # crack!
    extras(px, f, spine=None, head=(102, 48), hscale=0.8)
    place()
    return px.img()


def surf_otter(fi, f):
    def fg(s, f_, m):
        w = ramp('water', None)
        s.fill((s.yy >= 70 + 2 * np.sin(s.xx * 0.15)) & (s.yy < 76 + 2 * np.sin(s.xx * 0.15)) & ((s.xx < 22) | (s.xx > 118)), w[5])
    return card(f, 'coast', otter_draw, (104, 54), glow=(64, 56, 46), horizon_y=50,
                bg=lambda s, f_, m: water_band(s, m, 54), avoid=lambda x, y: 92 < x < 118 and 44 < y < 66)


# ===================================================================== Sea Serpent: rearing from a rough sea, the spray flying
def serpent_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=135, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); fn = R(f, 'fin', -1)
    pt.add(limb([(8, 90), (14, 72), (26, 66), (36, 76), (40, 92)], [9, 11, 12, 11, 10], n=10), body, bias=-0.12, thick=5,
           marks=[(limb([(10, 92), (16, 76), (26, 71)], [3, 3, 3]), bel, 0.0)])                                          # a far coil
    neck = [(54, 94), (52, 74), (58, 54), (70, 38), (84, 28), (96, 26)]
    finm = None
    for i, (x, y) in enumerate(neck[1:5]):
        e = tri((x - 6, y + 2), (x + 4, y - 2), (x - 6 - i, y - 14)); finm = e if finm is None else finm | e
    pt.add(finm, fn, thick=2, seam=False, flat=0.4)
    pt.add(limb(neck, [16, 15, 13, 11, 10, 9], n=10), body, thick=7, fur=0.05, flow=0,
           marks=[(limb([(60, 94), (58, 74), (64, 56), (74, 42), (86, 34)], [6, 6, 5, 4, 3]), bel, 0.0, 0.08)])
    pt.add(limb([(84, 98), (92, 82), (106, 78), (116, 88), (118, 100)], [10, 11, 11, 10, 9], n=10), body, thick=5,
           marks=[(limb([(88, 98), (94, 86), (106, 83)], [3, 3, 3]), bel, 0.0)])                                           # a near coil
    pt.add(blob([(88, 24), (96, 16), (108, 16), (120, 22), (124, 28), (116, 32), (102, 32), (92, 32)]), body, thick=6)          # head
    pt.add(blob([(96, 32), (108, 34), (120, 38), (112, 40), (98, 38)]), body, thick=2.4, bias=-0.06)                            # lower jaw open
    img = pt.render(); px = Px(img)
    horns(px, fn, (98, 18), (90, 6), w=3, back=((104, 16), (100, 4)))
    eye_px(px, 104, 20, f, default=('petal_yellow', 3))
    px.stamp(104, 31, ['mmmmmmmmmmmmm', '.mmmmmmmmmmm.'], {'m': C('berry', 0)})
    for x in range(105, 121, 3): px.dot(x, 31, WHITE); px.dot(x + 1, 33, WHITE)
    splash(px, [(118, 34, 8)], C('foam', 2), C('cloth_white', 4))
    extras(px, f)
    place()
    return px.img()


def serpent_fg(s, f, mood):
    w = ramp('water', None)
    if mood in ('night', 'dusk'): w = [PAL.darker(c, 1) for c in w]
    for (x, y) in [(54, 94), (12, 90), (40, 92), (86, 98), (118, 100)]:
        s.fill((((s.xx - x) / 10) ** 2 + ((s.yy - y) / 2.6) ** 2) <= 1, w[-1])
        s.fill((((s.xx - x) / 7) ** 2 + ((s.yy - y + 1) / 1.6) ** 2) <= 1, C('cloth_white', 4))


def sea_serpent(fi, f):
    return card(f, 'coast', serpent_draw, (104, 22), glow=(70, 50, 48), horizon_y=56,
                bg=lambda s, f_, m: water_band(s, m, 66), fg=serpent_fg, avoid=lambda x, y: 92 < x < 124 and 12 < y < 36)


# ===================================================================== Harbor Pelican: on its post, the pouch full and a fish tail showing
def pelican_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=137, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hd = R(f, 'head', -1, default=f['body']); wg = R(f, 'wing'); tp = R(f, 'tip', 0)
    bk = R(f, 'beak', -1); po = R(f, 'pouch', -1, default=f.get('beak')); lg = R(f, 'legs', 0, default=f.get('beak'))
    pt.add(limb([(56, 74), (58, 86)], [3.6, 3]), lg, thick=1.4, bias=-0.1); pt.add(limb([(64, 74), (66, 86)], [3.6, 3]), lg, thick=1.4)
    pt.add(blob([(36, 62), (40, 48), (54, 40), (70, 42), (78, 54), (74, 70), (58, 78), (42, 74)]), body, thick=13, fur=0.1, flow=200,
           marks=[(blob([(56, 56), (74, 56), (70, 72), (56, 76), (50, 66)]), bel, 0.2, 0.08)])
    pt.add(blob([(34, 56), (46, 46), (64, 48), (72, 60), (58, 70), (40, 70), (28, 66)]), wg, thick=5, fur=0.1, flow=200,
           marks=[(poly([(20, 60), (38, 58), (38, 72), (20, 72)]), tp, 0.2)])
    pt.add(limb([(70, 46), (74, 34), (80, 26)], [10, 8, 7]), hd, seam=False, cast=False, fur=0.06, flow=270)
    pt.add(ell(82, 24, 7.5, 6.5), hd, thick=5, cast=False)
    pt.add(blob([(84, 30), (96, 34), (112, 40), (118, 46), (112, 52), (98, 50), (86, 40)]), po, thick=6)          # the bulging pouch
    pt.add(blob([(84, 22), (100, 26), (118, 34), (122, 37), (118, 39), (100, 34), (86, 28)]), bk, thick=2.4)      # the long upper bill
    img = pt.render(); px = Px(img)
    eye_px(px, 82, 22, f, default=('petal_yellow', 3))
    q = Painter(seed=138); fr = ramp('steel', None)                                                                 # a fish tail sticking out
    q.add(tri((116, 36), (124, 30), (124, 42)), fr, thick=1.2, seam=False)
    paste_over(px, q.render())
    px.line([(96, 42), (100, 46), (106, 46)], PAL.darker(po[2], 1))
    extras(px, f, spine=None, head=(80, 18), hscale=0.8)
    place()
    return px.img()


def post_bg(s, f, mood):
    pt = Painter(seed=139, key=(-0.4, -0.8, 0.45))
    wd = ramp('wood', None)
    pt.add(poly([(48, 86), (76, 86), (74, 110), (50, 110)]), wd, thick=6)
    pt.add(ell(62, 86, 14, 3), ramp('wood_light', None), thick=2)
    pt.add(poly([(-4, 80), (40, 78), (40, 82), (-4, 84)]), wd, thick=2)
    s.over(pt.render())


def harbor_pelican(fi, f):
    return card(f, 'coast', pelican_draw, (84, 24), glow=(64, 50, 44), horizon_y=56, bg=lambda s, f_, m: (water_band(s, m, 66), post_bg(s, f_, m)),
                avoid=lambda x, y: 76 < x < 124 and 16 < y < 52)


CARDS = {'tide_crab': tide_crab, 'salt_gull': salt_gull, 'shore_seal': shore_seal, 'reef_jelly': reef_jelly, 'tidepool_snail': tidepool_snail,
         'surf_otter': surf_otter, 'sea_serpent': sea_serpent, 'harbor_pelican': harbor_pelican}
