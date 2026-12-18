# 0.92.2 new card pictures: the Cinder Peaks (Cinder Imp, Magma Slime, Ember Salamander, Lava Golem, Soot Bat, Ember Drake).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_b import lava_fg
from art93_c_meadow import slime_core
from art93_c_dry import golem_core, quake_fg
from art93_c_wood import bat_draw


def embers_up(s, mood, n=24, seed=5):
    rng = np.random.RandomState(seed)
    for i in range(n):
        x = rng.uniform(0, 134); y = rng.uniform(-22, 104)
        s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), C('fire', 4 if i % 2 else 3))


def flame_jet(px, pts, fl, w0=3, w1=12, seed=3):
    """A cone of flame along a path (master coordinates), three tones from its core out."""
    q = Painter(seed=seed, outline=False, amb=0.6)
    q.add(limb(pts, [w0, (w0 + w1) / 2, w1]), fl[:3], thick=2, seam=False, cast=False)
    q.add(limb(pts, [w0 * 0.6, (w0 + w1) / 3, w1 * 0.6]), fl[2:], thick=2, seam=False, cast=False)
    q.add(limb(pts[:2] + [((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)], [w0 * 0.3, w1 * 0.2, w1 * 0.25]), [fl[-1]] * 3, thick=1, seam=False, cast=False)
    paste_over(px, q.render())


# ===================================================================== Cinder Imp: hopping, a spark flicked off its fingers
def imp_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=251, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wg = R(f, 'wing', 0); hr = R(f, 'horn', -1); fl = ramp(f.get('flame', 'fire'), None)
    cl = R(f, 'claw', 0, default='fur_cream')
    pt.add(blob([(54, 46), (36, 30), (26, 34), (30, 46), (24, 52), (40, 56)]), wg, thick=2.4, bias=-0.1)            # far wing
    pt.add(limb([(56, 76), (50, 86), (44, 92)], [7, 5, 4]), body, bias=-0.12)
    pt.add(blob([(66, 46), (84, 28), (98, 28), (96, 40), (102, 44), (80, 54)]), wg, thick=2.4)                       # near wing, from behind the shoulder
    pt.add(limb([(60, 74), (44, 80), (32, 74), (26, 64)], [4, 3, 2.4, 2]), body, thick=1.4)                          # tail, flame at its tip
    pt.add(blob([(54, 74), (52, 58), (58, 48), (70, 46), (78, 54), (78, 68), (72, 78), (60, 80)]), body, thick=9,
           marks=[(blob([(62, 58), (76, 58), (76, 72), (66, 78), (60, 70)]), bel, 0.2, 0.1)])
    pt.add(limb([(70, 74), (78, 84), (84, 86)], [7, 5, 4]), body, seam='all')
    pt.add(limb([(58, 54), (48, 58), (42, 66)], [4, 3.4, 3]), body, seam='all', bias=-0.06)
    pt.add(limb([(74, 52), (86, 46), (94, 38)], [4, 3.4, 3]), body, seam='all')                                      # arm flicking the spark
    pt.add(blob([(56, 40), (58, 30), (66, 26), (76, 28), (80, 36), (76, 46), (64, 48)]), body, thick=7)
    img = pt.render(); px = Px(img)
    horns(px, hr, (60, 30), (54, 20), w=2.6); horns(px, hr, (74, 29), (80, 19), w=2.6)
    eye_px(px, 64, 34, f, default=('petal_yellow', 4)); eye_px(px, 72, 34, f, default=('petal_yellow', 4))
    px.stamp(64, 40, ['k.....k', '.kwkwk.'], {'k': INK, 'w': WHITE})                                                   # the grin
    for (x, y) in [(94, 37), (96, 36)]: px.stamp(x, y, ['c'], {'c': cl[-1]})
    flame_jet(px, [(26, 64), (24, 58), (22, 52)], fl, 2, 6)
    q = Painter(seed=252, outline=False, amb=0.7); q.add(ell(102, 30, 5, 5), fl[1:], thick=3, seam=False, cast=False); paste_over(px, q.render())   # the spark
    px.stamp(100, 28, ['.w.', 'www', '.w.'], {'w': fl[-1]})
    for (x, y) in [(110, 22), (108, 36), (114, 30)]: px.dot(x, y, fl[-1])
    extras(px, f, spine=None, head=(66, 26), hscale=0.7)
    place()
    return px.img()


def cinder_imp(fi, f):
    return card(f, 'volcanic', imp_draw, (68, 34), glow=(66, 52, 40), horizon_y=66, shadow=(64, 94, 18, 2.6), fg=lambda s, f_, m: (embers_up(s, m), lava_fg(s, f_, m)),
                avoid=lambda x, y: 56 < x < 80 and 26 < y < 44)


# ===================================================================== Magma Slime: scalding the ground where it sits
def magma_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=253, key=(-0.4, -0.8, 0.45), amb=0.3)
    body = R(f, 'body', main=True); bel = R(f, 'belly', -1, default=f['body']); cr = R(f, 'crust', -1, default='rust'); gl = R(f, 'glow', 0, default='fire')
    slime_core(pt, None, body, bel, cx=64, cy=70, w=34, h=28, squash=0.1)
    img = pt.render(); px = Px(img)
    q = Painter(seed=254, key=(-0.4, -0.8, 0.45))
    for (pts) in ([(40, 54), (50, 46), (62, 50), (58, 58), (44, 60)], [(70, 46), (84, 50), (90, 60), (78, 62), (68, 56)], [(36, 70), (48, 66), (52, 76), (38, 80)],
                  [(80, 70), (94, 68), (96, 80), (84, 82)]):
        q.add(poly(pts), cr, thick=2, seam=False, flat=0.4)                                                            # cooling crust plates
    paste_over(px, q.render())
    px.stamp(56, 64, ['kkk', 'kwk'], {'k': INK, 'w': gl[-1]}); px.stamp(70, 64, ['kkk', 'kwk'], {'k': INK, 'w': gl[-1]})
    px.line([(60, 72), (64, 74), (68, 72)], INK)
    for (x, y) in [(36, 90), (92, 90), (60, 96)]: px.line([(x, y), (x, y + 5)], gl[-1])                               # dripping
    extras(px, f, spine=[(50, 46), (64, 42), (78, 46)], head=None)
    place()
    return px.img()


def scald_fg(s, f, mood):
    gl = ramp(f.get('glow', 'fire'), None)
    s.fill((((s.xx - 64) / 44) ** 2 + ((s.yy - 98) / 6) ** 2) <= 1, gl[1]); s.fill((((s.xx - 64) / 30) ** 2 + ((s.yy - 98) / 3.6) ** 2) <= 1, gl[3])
    embers_up(s, mood)


def magma_slime(fi, f):
    return card(f, 'volcanic', magma_draw, (63, 65), glow=(64, 60, 46), horizon_y=66, bg=scald_fg, avoid=lambda x, y: 48 < x < 80 and 56 < y < 80)


# ===================================================================== Ember Salamander: waking in its pool of cooling lava, spitting an ember
def sala_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=255, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); sp = R(f, 'spots', 0) if f.get('spots') else None; fl = ramp(f.get('flame', 'fire'), None)
    mw = ramp(f.get('maw', 'fire'), None)
    spots = [(ell(x, y, 2.4, 1.8), sp, 0.0) for (x, y) in [(30, 70), (44, 66), (58, 62), (72, 60), (86, 58), (50, 70), (66, 66)]] if sp else []
    pt.add(limb([(4, 76), (20, 72), (40, 68), (60, 64), (80, 62), (92, 58)], [2, 6, 10, 12, 11, 10], n=10), body, thick=5,
           marks=spots + [(limb([(20, 76), (40, 72), (60, 68), (80, 66)], [3, 4, 4, 4]), bel, 0.0, 0.06)])
    for (pts, dl) in [([(40, 70), (34, 78), (30, 82)], -0.12), ([(74, 66), (80, 74), (86, 78)], -0.12), ([(46, 72), (42, 80), (38, 86)], 0), ([(80, 66), (88, 74), (94, 78)], 0)]:
        pt.add(limb(pts, [5, 4, 3.6]), body, bias=dl, seam='all')
    pt.add(blob([(88, 50), (98, 46), (110, 48), (118, 52), (118, 58), (106, 60), (92, 60), (86, 56)]), body, thick=5)       # wide flat head
    img = pt.render(); px = Px(img)
    eye_px(px, 102, 49, f, default=('cloth_brown', 0))
    px.line([(104, 57), (114, 56), (118, 55)], PAL.darker(body[0], 1))
    flame_jet(px, [(4, 76), (0, 70), (-2, 62)], fl, 2, 7)                                                              # flaming tail tip
    q = Painter(seed=256, outline=False, amb=0.7)
    for (x, y, r) in [(124, 50, 3.6), (130, 44, 2.4)]: q.add(ell(x, y, r, r), mw[1:], thick=2, seam=False, cast=False)
    paste_over(px, q.render())
    px.stamp(118, 54, ['m', 'm'], {'m': mw[-1]})
    extras(px, f, spine=[(40, 62), (56, 58), (72, 56), (86, 54)], head=(102, 46), hscale=0.8)
    place()
    return px.img()


def lavapool_bg(s, f, mood):
    lv = ramp('lava', None)
    s.fill((((s.xx - 60) / 62) ** 2 + ((s.yy - 82) / 12) ** 2) <= 1, lv[1])
    s.fill((((s.xx - 60) / 54) ** 2 + ((s.yy - 82) / 9) ** 2) <= 1, lv[2])
    for (x, y) in [(20, 80), (40, 86), (96, 84), (110, 80), (70, 90)]:
        s.fill((((s.xx - x) / 5) ** 2 + ((s.yy - y) / 1.5) ** 2) <= 1, lv[4])
    rk = ramp('basalt', None)
    for (x, y, r) in [(16, 76, 6), (100, 88, 7), (48, 92, 5)]:
        s.fill((((s.xx - x) / r) ** 2 + ((s.yy - y) / (r * 0.4)) ** 2) <= 1, rk[1])


def ember_salamander(fi, f):
    return card(f, 'volcanic', sala_draw, (102, 50), glow=(66, 60, 44), horizon_y=62, bg=lavapool_bg, fg=lambda s, f_, m: embers_up(s, m, 16),
                avoid=lambda x, y: 92 < x < 120 and 42 < y < 60)


# ===================================================================== Lava Golem: erupting, magma bursting from its shoulders
def lavagolem_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=257, key=(-0.4, -0.8, 0.45))
    st = R(f, 'body', main=True); acc = ramp(f.get('acc', 'fire'), None); cr = R(f, 'crest', 0, default='obsidian'); sm = ramp(f.get('seams', 'fire'), None)
    golem_core(pt, st, [PAL.darker(c, 1) for c in st])
    img = pt.render(); px = Px(img)
    for pts in ([(48, 40), (54, 50), (50, 60)], [(78, 42), (74, 52), (80, 62)], [(56, 70), (62, 78)], [(28, 50), (32, 62)], [(98, 50), (100, 64)]):
        px.line(pts, sm[-1])                                                                                           # molten cracks
    spikes(px, cr, [(30, 28), (36, 26), (92, 26), (98, 28)], h=8, w=3.4, lean=0)
    ey = C(*f['eye']) if f.get('eye') else acc[-1]
    px.stamp(58, 22, ['eeeeeeeeee', 'eeehhhheee'], {'e': acc[2], 'h': ey})
    for (x0, dir_) in [(30, -1), (98, 1)]:                                                                              # eruptions from the shoulders
        flame_jet(px, [(x0, 28), (x0 + dir_ * 4, 14), (x0 + dir_ * 8, -2)], acc, 3, 10)
    for (x, y) in [(18, 2), (112, 0), (24, -10), (106, -8)]:
        q = Painter(seed=258); q.add(ell(x, y, 2.4, 2.4), ramp('basalt', None), thick=1.2, seam=False); paste_over(px, q.render())
        px.dot(x - 0.5, y + 1, acc[-1])
    place()
    return px.img()


def lava_golem(fi, f):
    return card(f, 'volcanic', lavagolem_draw, (63, 23), glow=(64, 50, 50), horizon_y=62,
                fg=lambda s, f_, m: (quake_fg(s, f_, m), lava_fg(s, f_, m)), avoid=lambda x, y: 52 < x < 76 and 14 < y < 30)


# ===================================================================== Soot Bat: the one great eye glaring out of the smoke
def soot_draw(f, rim):
    g = dict(f); g['eye'] = ('ink', 0)
    img = bat_draw(g, rim, cx=64, cy=46)
    place(rot=0, cx=64, cy=50, k=1.0)
    px = Px(img); ac = ramp(f.get('acc', 'magic_red'), None); hr = R(f, 'horn', -1, default='basalt'); bel = R(f, 'belly', 0, default='salt')
    q = Painter(seed=262, key=(-0.4, -0.8, 0.45))
    q.add(ell(64, 44, 9.5, 9), bel, thick=5, seam='all')                                                               # the single eye
    q.add(ell(64.5, 44.5, 5.6, 5.6), ac, thick=3, seam=False)
    paste_over(px, q.render())
    px.stamp(63, 43, ['kk', 'kk'], {'k': INK}); px.stamp(60, 40, ['w'], {'w': WHITE})
    horns(px, hr, (58, 34), (52, 22), w=2.6); horns(px, hr, (70, 34), (76, 22), w=2.6)
    place()
    return px.img()


def soot_bat(fi, f):
    def bg(s, f_, m):
        for (x, y, r) in [(20, 10, 16), (110, 16, 18), (60, -10, 20), (10, 40, 12)]:
            s.disc(x, y, r, PAL.darker(mood_cols('volcanic', m)['far'], 0), ry=r * 0.6)
    return card(f, 'volcanic', soot_draw, (64, 44), glow=(64, 44, 48), horizon_y=68, bg=bg, fg=lambda s, f_, m: embers_up(s, m), avoid=lambda x, y: 52 < x < 76 and 32 < y < 56)


# ===================================================================== Ember Drake: rearing up and breathing its first real fire
def drake_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=263, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wg = R(f, 'wing', 0); wa = R(f, 'wing_arm', 0, default=f['body']); sp = R(f, 'spikes', 0, default='fur_cream')
    hr = R(f, 'horn', -1, default='fur_cream'); cl = R(f, 'claw', 0, default='fur_cream'); fl = ramp(f.get('flame', 'fire'), None)
    def wing(base, elbow, tip, dl):
        fingers = [tip, (tip[0] - 10, tip[1] + 18), (tip[0] - 22, tip[1] + 26)]
        pt.add(poly([base, elbow, tip, (tip[0] - 4, tip[1] + 10), fingers[1], (fingers[1][0] - 6, fingers[1][1] + 8), fingers[2], (base[0] - 6, base[1] + 10)]), wg, thick=3, bias=dl, flat=0.3)
        pt.add(limb([base, elbow, tip], [4, 3, 1.6]), wa, thick=1.4, seam=False, cast=False, bias=dl)
        for fg_ in fingers[1:]: pt.add(limb([elbow, fg_], [2, 1]), wa, thick=1, seam=False, cast=False, bias=dl)
    wing((52, 44), (40, 22), (24, 6), -0.12)                                                                         # far wing
    pt.add(limb([(46, 74), (30, 80), (14, 78), (4, 70)], [10, 7, 4, 2]), body, thick=3, marks=[(limb([(40, 78), (24, 82), (10, 78)], [3, 2, 1.4]), bel, 0.0)])
    pt.add(limb([(48, 76), (44, 88), (40, 95)], [10, 7, 6]), body, bias=-0.14)
    pt.add(blob([(42, 76), (40, 60), (48, 46), (62, 40), (74, 44), (78, 58), (72, 76), (56, 82)]), body, thick=12,
           marks=[(blob([(58, 50), (74, 52), (76, 70), (66, 80), (58, 70)]), bel, 0.2, 0.1)] +
                 [(poly([(56, 56 + k * 6), (76, 56 + k * 6), (76, 57 + k * 6), (56, 57 + k * 6)]), PAL_STEP(bel), 0.0) for k in range(3)])
    pt.add(limb([(62, 78), (66, 88), (70, 95)], [10, 7, 6]), body, seam='all')
    pt.add(limb([(72, 56), (82, 62), (88, 58)], [5, 4, 3]), body, seam='all')                                       # forearm, claws out
    wing((60, 42), (64, 18), (80, 2), 0.0)                                                                           # near wing raised, behind the neck
    pt.add(limb([(68, 44), (76, 32), (84, 24)], [11, 9, 8]), body, seam=False, cast=False, marks=[(limb([(72, 46), (80, 34), (88, 26)], [3, 3, 3]), bel, 0.0)])
    pt.add(blob([(80, 22), (88, 16), (98, 16), (108, 20), (110, 26), (100, 28), (88, 28)]), body, thick=5)            # head
    pt.add(blob([(88, 28), (98, 30), (106, 34), (98, 34), (90, 32)]), body, thick=2, bias=-0.06)                      # jaw open
    img = pt.render(); px = Px(img)
    horns(px, hr, (88, 16), (78, 6), w=3, back=((92, 15), (86, 4)))
    eye_px(px, 94, 19, f, default=('petal_yellow', 3))
    px.stamp(94, 28, ['mmmmmmmmmmmm', '.mmmmmmmmmm.'], {'m': C('berry', 0)})
    for x in range(95, 107, 3): px.dot(x, 28, WHITE)
    for (x, y) in [(88, 58), (89, 60)]: px.stamp(x, y, ['c'], {'c': cl[-1]})
    flame_jet(px, [(106, 28), (118, 34), (134, 40)], fl, 3, 14)
    spikes(px, sp, [(48, 44), (56, 40), (66, 38), (74, 34)], h=4, w=2.2, lean=-0.3)
    place()
    return px.img()


def ember_drake(fi, f):
    return card(f, 'volcanic', drake_draw, (94, 20), glow=(66, 50, 46), horizon_y=66, shadow=(56, 96, 26, 3), fg=lambda s, f_, m: (embers_up(s, m), lava_fg(s, f_, m)),
                avoid=lambda x, y: 84 < x < 112 and 10 < y < 32)


CARDS = {'cinder_imp': cinder_imp, 'magma_slime': magma_slime, 'ember_salamander': ember_salamander, 'lava_golem': lava_golem,
         'soot_bat': soot_bat, 'ember_drake': ember_drake}
