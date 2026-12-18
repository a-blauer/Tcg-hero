# 0.92.2 new card pictures: Thornwood and Emberleaf Vale (Moss Wolf, Capling, Bark Stumpkin, Hollow Owl, Thorn Spider, Gloom Bat,
# Leaf Hare, Acorn Squirrel, Maple Stag, Harvest Boar, Gourd Golem, Russet Owl, Field Warden).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_meadow import sock, dust_puffs, stag_core, antlers, hopper_draw


def leaves_fg(s, f, mood, seed=3):
    """A drift of fallen leaves along the bottom."""
    rng = np.random.RandomState(seed); cols = [C('leaf_autumn', 3), C('leaf_red', 2), C('leaf_gold', 3), C('leaf_autumn', 4)]
    pt = Painter(seed=seed)
    for i in range(26):
        x = rng.uniform(-4, 138); y = rng.uniform(96, 108)
        if 30 < x < 100 and y < 100: continue
        pt.add(ell(x, y, 3, 1.6, rng.uniform(-40, 40)), ramp(['leaf_autumn', 'leaf_red', 'leaf_gold'][i % 3], None), thick=1.2, seam=False)
    s.over(pt.render())


def ferns_fg(s, f, mood):
    from art93_c_a import fern_fg
    fern_fg(s, f, mood)


# ===================================================================== Moss Wolf: crouched in the shade, snarling before the pounce
def wolf_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=91, back=(0.7, -0.6, -0.3))
    fur = R(f, 'body', main=True, shift=0); bel = R(f, 'belly'); dk = R(f, 'dark', 0); sd = R(f, 'saddle'); tp = R(f, 'tip')
    ms = R(f, 'moss', -1) if f.get('moss') else None
    st = R(f, 'stripes', 0) if f.get('stripes') else None
    pt.add(limb([(42, 62), (44, 74), (36, 82), (34, 92)], [13, 7, 5, 4.6]), fur, bias=-0.16); pt.add(ell(33, 93, 4, 2.2), fur, bias=-0.18, cast=False)
    pt.add(limb([(78, 64), (79, 76), (80, 86), (82, 92)], [11, 6, 5, 4.6]), fur, bias=-0.16); pt.add(ell(84, 93, 4, 2.2), fur, bias=-0.18, cast=False)
    pt.add(limb([(32, 58), (20, 64), (12, 74), (10, 84)], [9, 12, 11, 6], n=10), fur, fur=0.16, flow=110, thick=5,
           marks=[(poly([(-10, 76), (30, 76), (30, 100), (-10, 100)]), tp, 0.3)])
    bm = [(blob([(86, 60), (84, 72), (66, 74), (48, 72), (62, 68), (78, 66)]), bel, 0.25, 0.1), (blob([(40, 52), (56, 48), (74, 50), (72, 58), (50, 58)]), sd, 0.3)]
    if st: bm += [(poly([(x - 2, 46), (x + 2, 46), (x, 62), (x - 4, 62)]), st, 0.2) for x in (46, 56, 66)]
    pt.add(blob([(30, 64), (34, 52), (50, 48), (70, 50), (84, 54), (90, 64), (82, 74), (58, 74), (38, 72)]), fur, thick=12, fur=0.16, flow=180, marks=bm)
    pt.add(blob([(30, 56), (44, 54), (48, 66), (42, 74), (30, 72)]), fur, thick=8, fur=0.12, flow=200)
    pt.add(limb([(38, 64), (42, 76), (32, 84), (30, 93)], [14, 7.5, 5.4, 5]), fur, seam='all'); pt.add(ell(29, 94, 4.4, 2.4), fur, cast=False)
    pt.add(limb([(84, 64), (88, 76), (92, 86), (96, 92)], [12, 6.5, 5.4, 5]), fur, seam='all'); pt.add(ell(98, 93, 4.4, 2.4, 10), fur, cast=False)
    for (x, y) in [(42, 94), (99, 91)]: pt.add(ell(x, y, 4.5, 2), fur, cast=False)
    # neck ruff and the lowered head, lips curled
    pt.add(blob([(78, 50), (90, 50), (98, 58), (96, 70), (86, 72), (80, 62)]), fur, seam=False, cast=False, fur=0.2, flow=150,
           marks=[(blob([(98, 62), (96, 72), (86, 74), (86, 66)]), bel, 0.2, 0.1)])
    pt.add(tri((88, 52), (95, 51), (88, 40)), fur, bulge=0.6, cast=False, bias=-0.1, marks=[(tri((89.5, 51), (93, 51), (89, 44)), dk, 0.0)])
    pt.add(blob([(94, 64), (102, 66), (112, 66), (116, 68), (108, 71), (98, 70)]), fur, thick=2.6)                       # lower jaw
    pt.add(blob([(88, 54), (96, 52), (104, 54), (114, 58), (120, 62), (118, 65), (108, 66), (98, 66), (90, 62)]), fur, thick=6,
           marks=[(blob([(100, 62), (112, 63), (120, 63), (116, 66), (104, 67)]), bel, 0.0)])
    pt.add(tri((94, 53), (101, 52), (97, 39)), fur, bulge=0.6, marks=[(tri((95.5, 52), (99.5, 52), (97, 44)), dk, 0.0)])
    img = pt.render(); px = Px(img)
    px.line([(98, 65.5), (103, 65.5)], PAL.darker(fur[0], 1))                                                            # lip line back to the cheek
    px.stamp(103, 65, ['gmmmmmmmmm.', '.gmmmmmmm..'], {'m': C('berry', 0), 'g': C('berry', 1)})                           # the snarl, open at the front
    for (x, y) in [(113, 65), (113, 66), (106, 67), (110, 66.5)]: px.dot(x, y, WHITE)                                    # fangs, not a row of shark teeth
    for (x, y) in [(110, 59), (112, 60), (114, 60)]: px.dot(x, y, PAL.darker(fur[1], 1))                                 # wrinkled muzzle
    px.stamp(118.5, 60.5, ['kk', 'kk'], {'k': INK})
    px.line([(97, 56), (101, 57.5)], PAL.darker(fur[0], 1))                                                              # the scowl
    eye_px(px, 100, 57, f, default=('petal_yellow', 2))
    if ms:
        q = Painter(seed=92); q.add(blob([(38, 50), (50, 45), (66, 45), (80, 50), (66, 52), (50, 52)]), ms, fur=0.3, thick=2.4, seam=False)
        paste_over(px, q.render())
        for (x, y) in [(46, 44), (58, 42), (70, 44)]: px.line([(x, y), (x - 1, y - 3), (x + 1, y - 5)], ms[-1])
    extras(px, f, spine=[(48, 48), (58, 47), (68, 47), (78, 50)], head=(94, 50))
    place()
    return px.img()


def moss_wolf(fi, f):
    return card(f, 'forest', wolf_draw, (100, 57), glow=(64, 58, 44), horizon_y=66, shadow=(64, 94, 40, 3.5), fg=ferns_fg,
                avoid=lambda x, y: 88 < x < 122 and 48 < y < 72)


# ===================================================================== Capling: hopping down off its log, spores puffing up
def capling_draw(f, rim):
    place(rot=-6, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=93, key=(-0.4, -0.8, 0.45))
    cap = R(f, 'cap', 0); stk = R(f, 'stalk', 0); gl = R(f, 'gill', 0); wt = R(f, 'wart', 0, default='petal_white')
    pt.add(limb([(58, 74), (52, 84), (48, 90)], [6, 5, 5]), stk, bias=-0.12)                                     # far leg
    pt.add(limb([(56, 58), (44, 62), (38, 56)], [4.5, 3.6, 3.6]), stk, bias=-0.12)                               # far arm waving
    pt.add(blob([(50, 54), (64, 52), (78, 56), (80, 70), (74, 80), (56, 80), (50, 70)]), stk, thick=10)          # the stalk body
    pt.add(limb([(70, 76), (78, 84), (84, 88)], [6.5, 5.5, 5.5]), stk, seam='all')                               # near leg stepping
    pt.add(limb([(76, 60), (88, 64), (94, 58)], [4.5, 3.6, 3.6]), stk, seam='all')                               # near arm
    pt.add(blob([(42, 54), (50, 50), (64, 49), (80, 50), (88, 54), (80, 58), (64, 58), (48, 58)]), gl, thick=2.6, cast=False)   # gills
    pt.add(blob([(36, 52), (40, 38), (52, 28), (66, 25), (82, 28), (94, 38), (96, 50), (86, 54), (64, 54), (44, 54)]), cap, thick=12)
    img = pt.render(); px = Px(img)
    for (x, y, r) in [(54, 34, 3), (70, 30, 3.5), (84, 38, 2.6), (46, 44, 2.4), (64, 42, 2.2), (90, 47, 1.8)]:
        q = Painter(seed=94); q.add(ell(x, y, r, r * 0.8), wt, thick=1.4, seam=False, cast=False); paste_over(px, q.render())
    px.stamp(60, 62, ['kk', 'kw'], {'k': INK, 'w': WHITE}); px.stamp(70, 62, ['kk', 'kw'], {'k': INK, 'w': WHITE})
    px.line([(62, 69), (65, 71), (68, 69)], INK)
    px.stamp(56, 66, ['pp'], {'p': C('cloth_pink', 3)}); px.stamp(73, 66, ['pp'], {'p': C('cloth_pink', 3)})
    extras(px, f, spine=None, head=(60, 30), hscale=0.8)
    place()
    return px.img()


def log_bg(s, f, mood):
    pt = Painter(seed=95)
    bk = ramp('bark', None); ms = ramp('leaf', None)
    pt.add(limb([(-10, 90), (40, 88), (70, 92)], [22, 20, 18]), bk, thick=9, fur=0.1, flow=0)
    pt.add(ell(70, 92, 6, 9), ramp('wood_light', None), thick=3)
    pt.add(blob([(-6, 80), (20, 77), (44, 78), (40, 82), (10, 83)]), ms, thick=2, fur=0.3, seam=False)
    s.over(pt.render())


def spore_puffs(s, f, mood, cx=64, cy=40, col=None):
    rng = np.random.RandomState(4); c = col or C('petal_white', 4)
    for i in range(30):
        x = rng.normal(cx, 18); y = rng.normal(cy, 12)
        s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), c)


def capling(fi, f):
    return card(f, 'forest', capling_draw, (66, 62), glow=(64, 56, 38), horizon_y=66, shadow=(68, 92, 20, 3), bg=log_bg,
                fg=lambda s, f_, m: spore_puffs(s, f_, m, 66, 20, C(f_['cap'], -1)), avoid=lambda x, y: 50 < x < 82 and 50 < y < 76)


# ===================================================================== Bark Stumpkin: the root stomp
def stump_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=97, key=(-0.4, -0.8, 0.45))
    bk = R(f, 'bark', 0); wd = R(f, 'wood', 0); dk = R(f, 'dark', 0); tw = R(f, 'twig', 0, default='bark'); ms = R(f, 'moss', -1) if f.get('moss') else None
    for (pts, w) in [([(48, 80), (36, 88), (26, 96)], [9, 6, 3]), ([(80, 80), (92, 86), (104, 96)], [9, 6, 3])]:
        pt.add(limb(pts, w), bk, bias=-0.1)                                                                       # far roots
    trunk = blob([(40, 86), (42, 60), (40, 40), (48, 32), (64, 30), (80, 32), (88, 40), (86, 60), (88, 86), (64, 92)])
    pt.add(trunk, bk, thick=16, fur=0.18, flow=90, marks=[(poly([(x - 1, 30), (x + 1, 30), (x + 2, 92), (x, 92)]), PAL_STEP(bk), 0.0) for x in (50, 60, 72, 80)])
    pt.add(ell(64, 34, 22, 6), wd, thick=3, cast=False, marks=[(ell(64, 34, 14, 3.6), PAL_STEP(wd), 0.0), (ell(64, 34, 7, 1.8), wd, 0.0)])
    # root legs: one raised in the stomp
    pt.add(limb([(46, 80), (40, 92), (34, 98)], [12, 9, 6]), bk, seam='all')
    pt.add(limb([(80, 76), (92, 78), (98, 72)], [12, 9, 7]), bk, seam='all')
    # branch arms, raised
    pt.add(limb([(42, 52), (30, 44), (24, 30), (20, 22)], [7, 5, 4, 2]), bk, seam='all', bias=-0.06)
    pt.add(limb([(86, 50), (98, 40), (104, 26), (110, 18)], [7, 5, 4, 2]), bk, seam='all')
    img = pt.render(); px = Px(img)
    for (a, b) in [((26, 34), (18, 32)), ((22, 26), (28, 20)), ((100, 34), (108, 34)), ((106, 22), (100, 16))]: px.line([a, b], tw[2])
    for (x, y) in [(18, 32), (28, 19), (108, 33), (99, 15)]: px.stamp(x - 1, y - 1, ['.l.', 'lll', '.l.'], {'l': C('leaf', 3)})
    # the face: two hollow eyes glinting, a mouth like a split in the wood
    for (x, y) in [(52, 50), (70, 50)]:
        px.stamp(x, y, ['.kkkk.', 'kkkkkk', 'kkkgkk', '.kkkk.'], {'k': dk[0], 'g': C('petal_yellow', 3)})
    px.stamp(56, 62, ['k.......k', 'kkkkkkkkk', '.kkkkkkk.'], {'k': dk[0]})
    if ms:
        q = Painter(seed=98); q.add(blob([(46, 32), (58, 28), (72, 28), (84, 32), (78, 36), (60, 34)]), ms, thick=2, fur=0.3, seam=False); paste_over(px, q.render())
    extras(px, f, spine=[(50, 30), (60, 28), (70, 28), (80, 30)], head=None)
    place()
    return px.img()


def stomp_fg(s, f, mood):
    for (cx, cy) in [(34, 99)]:
        for ang in (-160, -120, -60, -20):
            a = math.radians(ang); x, y = cx, cy
            for k in range(8):
                x += math.cos(a) * 2.2; y += abs(math.sin(a)) * 0.4
                s.shade((np.abs(s.xx - x) < 0.7) & (np.abs(s.yy - y) < 0.7), 2)
    dust_puffs(s, [(26, 98, 8), (44, 99, 7)], mood)


def bark_stumpkin(fi, f):
    return card(f, 'forest', stump_draw, (62, 52), glow=(64, 54, 44), horizon_y=66, shadow=(64, 96, 34, 3.5), fg=stomp_fg,
                avoid=lambda x, y: 46 < x < 82 and 44 < y < 68)


# ===================================================================== owls
def owl_swoop(pt, body, bel, wg, dk, bk, ft, cx=64, cy=48, span=56):
    """An owl swooping at us: wings spread wide and forward, talons out."""
    from art93_c_zfix import add_wing
    for side in (-1, 1):
        dl = -0.06 if side < 0 else 0.0
        add_wing(pt, (cx + side * 8, cy - 8), (cx + side * 28, cy - 20), (cx + side * span, cy - 8), 22, wg, cov=PAL_STEP(wg)[::-1][::-1] and [PAL.lighter(c, 1) for c in wg],
                 dl=dl, nf=6, round_=0.5, flip=side > 0, prim=6)
    pt.add(blob([(cx - 12, cy), (cx - 10, cy - 12), (cx, cy - 16), (cx + 10, cy - 12), (cx + 12, cy), (cx + 8, cy + 18), (cx, cy + 22), (cx - 8, cy + 18)]), body, thick=10,
           fur=0.14, flow=90, marks=[(blob([(cx - 8, cy + 2), (cx + 8, cy + 2), (cx + 6, cy + 18), (cx, cy + 21), (cx - 6, cy + 18)]), bel, 0.2, 0.1)])
    for side in (-1, 1):                                                                                   # talons reaching
        pt.add(limb([(cx + side * 5, cy + 18), (cx + side * 7, cy + 26)], [3.4, 2.6]), ft, thick=1.4, seam='all')
    pt.add(blob([(cx - 13, cy - 14), (cx - 10, cy - 26), (cx - 4, cy - 22), (cx, cy - 24), (cx + 4, cy - 22), (cx + 10, cy - 26), (cx + 13, cy - 14),
                 (cx + 10, cy - 6), (cx, cy - 4), (cx - 10, cy - 6)]), body, thick=7, fur=0.08, flow=90)
    return cx, cy


def owl_face(px, f, cx, cy, bk, dk, big=True):
    for side in (-1, 1):
        x = cx + side * 5.5
        px.stamp(x - 3, cy - 18, ['.dddd.', 'dyyyyd', 'dykkyd', 'dykwyd', 'dyyyyd', '.dddd.'],
                 {'d': dk[1], 'y': C(*f['eye']) if f.get('eye') else C('petal_yellow', 2), 'k': INK, 'w': WHITE})
    px.stamp(cx - 1, cy - 12, ['bb', 'bb', '.b'], {'b': bk[2]})


def hollow_draw(f, rim):
    place(rot=0, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=99, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wg = R(f, 'wing'); dk = R(f, 'dark', 0); bk = R(f, 'beak', 0); ft = R(f, 'feet', 0)
    cx, cy = owl_swoop(pt, body, bel, wg, dk, bk, ft, 64, 54, 58)
    img = pt.render(); px = Px(img)
    owl_face(px, f, cx, cy, bk, dk)
    for (x, y) in [(60, 62), (68, 64), (64, 68), (58, 70), (70, 70)]: px.dot(x, y, PAL.darker(bel[2], 1))                 # breast bars
    for side in (-1, 1):
        for k in range(3): px.dot(cx + side * (5 + k), cy + 27, ft[-1])
    extras(px, f, spine=None, head=(60, 28), hscale=0.8)
    place()
    return px.img()


def hollow_owl(fi, f):
    return card(f, 'forest', hollow_draw, (64, 36), glow=(64, 48, 48), horizon_y=66, moods={'base': 'dusk'},
                avoid=lambda x, y: 50 < x < 78 and 26 < y < 48)


# ===================================================================== Thorn Spider: waiting on its web between the thorns
def spider_draw(f, rim):
    place(rot=0, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=101, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); ab = R(f, 'abdomen', -1, main=False); pat = R(f, 'pat', 0); lg = R(f, 'leg', 0); fg_ = R(f, 'fang', 0)
    th = ramp(f.get('thorns', 'berry'), None)
    pt.add(blob([(44, 30), (54, 20), (70, 18), (84, 24), (88, 38), (80, 50), (64, 54), (48, 48)]), ab, thick=14,
           marks=[(blob([(58, 26), (70, 24), (78, 32), (70, 42), (60, 40)]), pat, 0.0), (ell(68, 46, 3, 2.4), pat, 0.0)])
    for side in (-1, 1):                                                                                     # eight legs bent over the web
        for i in range(4):
            a = (64 + side * 6, 54 + i * 2); k = (64 + side * (22 + i * 4), 34 + i * 10); e = (64 + side * (32 + i * 4), 52 + i * 14)
            pt.add(limb([a, k, e], [4.2, 3.4, 1.6]), lg, thick=1.8, seam='all', bias=-0.1 if i % 2 else 0)
    pt.add(blob([(54, 52), (60, 46), (70, 46), (76, 52), (74, 62), (64, 66), (56, 62)]), body, thick=8)
    img = pt.render(); px = Px(img)
    for (x, y) in [(60, 54), (64, 53), (68, 54), (62, 57), (66, 57)]: px.stamp(x, y, ['e'], {'e': C(*f['eye'])})
    px.stamp(60, 62, ['f...f', 'f...f', '.f.f.'], {'f': fg_[-1]})
    for (x, y) in [(56, 22), (66, 18), (78, 22), (50, 30), (84, 32)]:                                          # thorns on its back
        px.stamp(x, y, ['.t', 'tt'], {'t': th[3]})
    extras(px, f, spine=None, head=None)
    place()
    return px.img()


def web_bg(s, f, mood):
    """The web strung between two thorn bushes."""
    silk = C('cloth_white', 3) if mood not in ('night', 'dusk') else C('light_cool', 2)
    cx, cy = 64, 52
    for a in range(0, 360, 30):
        r = math.radians(a)
        for t in np.linspace(0, 70, 140):
            x, y = cx + t * math.cos(r), cy + t * math.sin(r) * 0.85
            s.fill((np.abs(s.xx - x) < 0.5) & (np.abs(s.yy - y) < 0.5), silk)
    for R_ in (12, 22, 32, 42, 54):
        for t in np.linspace(0, 2 * math.pi, 220):
            x, y = cx + R_ * math.cos(t), cy + R_ * math.sin(t) * 0.85
            s.fill((np.abs(s.xx - x) < 0.5) & (np.abs(s.yy - y) < 0.5), silk)
    pt = Painter(seed=102); th = ramp('bark_dark', None); lf = ramp('leaf_dark', None)
    for (pts) in ([(0, 104), (8, 70), (4, 30), (12, 0)], [(134, 104), (126, 66), (130, 26), (122, -6)]):
        pt.add(limb(pts, [5, 4, 3, 2]), th, thick=2, seam=False)
    img = pt.render(); px = Px(img)
    for (x, y) in [(8, 80), (6, 52), (8, 22), (126, 78), (128, 46), (126, 16)]:
        px.stamp(x - 2, y - 1, ['t...t', '.ttt.'], {'t': C('bark_pale', 2)})
    s.over(px.img())


def thorn_spider(fi, f):
    return card(f, 'forest', spider_draw, (64, 55), glow=(64, 48, 46), horizon_y=66, bg=web_bg, moods={'base': 'dusk'},
                avoid=lambda x, y: 50 < x < 80 and 40 < y < 66)


# ===================================================================== Gloom Bat: diving out of the quiet forest, fangs bared
def bat_draw(f, rim, cx=64, cy=46):
    place(rot=0, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=103, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); wg = R(f, 'wing', -1)
    for side in (-1, 1):
        dl = -0.08 if side < 0 else 0.0
        arm = [(cx + side * 6, cy - 2), (cx + side * 22, cy - 18), (cx + side * 44, cy - 26), (cx + side * 58, cy - 20)]
        w = blob([arm[0], arm[1], arm[2], arm[3], (cx + side * 56, cy - 6), (cx + side * 48, cy + 4), (cx + side * 42, cy - 4), (cx + side * 34, cy + 8),
                  (cx + side * 26, cy + 2), (cx + side * 18, cy + 14), (cx + side * 8, cy + 10)])
        pt.add(w, wg, thick=3, bias=dl, flat=0.4)
        for fin in [((cx + side * 44, cy - 26), (cx + side * 48, cy + 4)), ((cx + side * 44, cy - 26), (cx + side * 34, cy + 8)), ((cx + side * 30, cy - 21), (cx + side * 18, cy + 14))]:
            pt.add(limb(list(fin), [1.6, 1.0]), body, thick=0.8, seam=False, cast=False, bias=dl)
        pt.add(limb(arm, [3, 2.6, 2.2, 1.6]), body, thick=1, seam=False, cast=False, bias=dl)
    pt.add(ell(cx, cy + 4, 9, 13), body, thick=7, fur=0.2, flow=90)
    pt.add(ell(cx, cy - 10, 8, 7), body, thick=5, fur=0.15, flow=90)
    for side in (-1, 1):
        pt.add(tri((cx + side * 3, cy - 14), (cx + side * 9, cy - 12), (cx + side * 9, cy - 26)), body, bulge=0.6, cast=False,
               marks=[(tri((cx + side * 4.6, cy - 15), (cx + side * 8, cy - 14), (cx + side * 8, cy - 22)), wg, 0.0)])
    img = pt.render(); px = Px(img)
    eye = C(*f['eye']) if f.get('eye') else C('magic_red', 2)
    px.stamp(cx - 6, cy - 12, ['ee', 'eh'], {'e': eye, 'h': WHITE}); px.stamp(cx + 3, cy - 12, ['ee', 'he'], {'e': eye, 'h': WHITE})
    px.stamp(cx - 3, cy - 7, ['mmmmmm', 'wmmmmw', 'w....w'], {'m': C('berry', 0), 'w': WHITE})
    extras(px, f, spine=None, head=None)
    place()
    return px.img()


def gloom_bat(fi, f):
    return card(f, 'forest', bat_draw, (64, 36), glow=(64, 44, 48), horizon_y=68, moods={'base': 'dusk'}, avoid=lambda x, y: 52 < x < 76 and 28 < y < 44)


# ===================================================================== Leaf Hare: exploding out of the leaf pile
def leaf_hare(fi, f):
    def draw(f_, rim):
        g = dict(f_); g.setdefault('tail', f_.get('tail', 'fur_cream'))
        return hopper_draw(g, rim)
    def fg(s, f_, m):
        pt = Painter(seed=110)
        for i, (x, y, a) in enumerate([(20, 96, 20), (30, 92, -30), (40, 98, 50), (14, 100, -10), (50, 94, 15), (26, 86, 70), (8, 92, -40), (44, 88, -60),
                                       (60, 98, 30), (36, 80, 10), (18, 78, -20), (52, 82, 40)]):
            pt.add(ell(x, y, 3.4, 1.8, a), ramp(['leaf_autumn', 'leaf_red', 'leaf_gold'][i % 3], None), thick=1.3, seam=False)
        s.over(pt.render())
        leaves_fg(s, f_, m, seed=11)
    return card(f, 'autumn', draw, (92, 40), glow=(60, 50, 40), horizon_y=60, shadow=(58, 90, 30, 3), fg=fg,
                avoid=lambda x, y: 84 < x < 106 and 32 < y < 52)


# ===================================================================== Acorn Squirrel: up on the stump, the acorn held high
def squirrel_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=105)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); tl = R(f, 'tail', -1); ac = R(f, 'acorn', -1); cp = R(f, 'cap', 0, default='bark')
    tail = limb([(48, 74), (34, 70), (26, 56), (30, 40), (42, 30), (52, 30), (56, 38)], [10, 14, 16, 16, 14, 10, 6], n=10)
    pt.add(tail, tl, fur=0.25, flow=100, thick=6)
    pt.add(blob([(50, 82), (48, 66), (54, 54), (66, 50), (76, 56), (78, 70), (74, 84), (60, 86)]), body, thick=10, fur=0.14, flow=270,
           marks=[(blob([(62, 58), (74, 60), (76, 76), (68, 84), (62, 76)]), bel, 0.2, 0.12)])
    pt.add(blob([(50, 76), (60, 74), (64, 84), (58, 90), (48, 88)]), body, thick=6)
    pt.add(ell(60, 90, 7, 2.4), body, cast=False)
    pt.add(blob([(62, 46), (66, 38), (76, 36), (84, 42), (86, 50), (80, 56), (70, 56)]), body, thick=6,
           marks=[(blob([(78, 48), (87, 48), (84, 56), (76, 56)]), bel, 0.0, 0.1)])
    pt.add(tri((66, 40), (71, 38), (66, 28)), body, bulge=0.6, cast=False, bias=-0.08)
    pt.add(tri((70, 38), (76, 37), (73, 26)), body, bulge=0.6, cast=False)
    pt.add(limb([(72, 60), (80, 56), (84, 48)], [4, 3.2, 3]), body, seam='all')                                     # arms holding the acorn up
    pt.add(ell(86, 42, 4.6, 5.6, 10), ac, thick=3, cast=False)
    pt.add(blob([(81, 39), (86, 35), (91, 38), (89, 41), (83, 41)]), cp, thick=1.8, cast=False)
    pt.add(limb([(70, 62), (80, 60), (84, 52)], [3.6, 3, 2.8]), body, seam='all', bias=-0.06)
    img = pt.render(); px = Px(img)
    eye_px(px, 77, 42, f, big=True, default=('cloth_brown', 1))
    px.stamp(86, 47, ['kk'], {'k': INK})
    px.line([(86, 36), (87, 33)], cp[1])
    extras(px, f, spine=None, head=(72, 34), hscale=0.7)
    place()
    return px.img()


def stump_bg(s, f, mood):
    pt = Painter(seed=106)
    bk = ramp('bark', None); wd = ramp('wood_light', None)
    pt.add(blob([(36, 108), (40, 92), (44, 90), (84, 90), (88, 92), (92, 108)]), bk, thick=10, fur=0.15, flow=90)
    pt.add(ell(64, 91, 24, 4), wd, thick=2, marks=[(ell(64, 91, 14, 2.4), PAL_STEP(wd), 0.0)])
    s.over(pt.render())


def acorn_squirrel(fi, f):
    return card(f, 'autumn', squirrel_draw, (78, 42), glow=(64, 56, 42), horizon_y=62, bg=stump_bg, fg=leaves_fg,
                avoid=lambda x, y: 66 < x < 92 and 32 < y < 52)


# ===================================================================== Maple Stag: bugling under the maples, its antlers gone red
def maple_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=-4, dy=2)
    pt = Painter(rim_col=rim, seed=107)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hf = R(f, 'hoof', 0); dk = R(f, 'dark'); ant = R(f, 'antler', 0); rf = R(f, 'ruff')
    ex, ey = stag_core(pt, f, body, bel, hf, dk, ant)
    pt.add(blob([(76, 44), (86, 40), (92, 46), (88, 56), (80, 56)]), rf, fur=0.3, flow=270, thick=4, seam=False, cast=False)        # the ruff
    img = pt.render(); px = Px(img)
    antlers(px, ant, (92, 20), 1.1)
    lv = ramp(f.get('leaves', 'leaf_autumn'), None)
    for (x, y) in [(80, 4), (100, 0), (86, -2), (106, 8), (74, 10)]:
        px.stamp(x - 1, y - 1, ['.l.', 'lhl', '.l.'], {'l': lv[2], 'h': lv[-1]})
    eye_px(px, ex, ey + 1, f, big=True, default=('cloth_brown', 1))
    px.stamp(105, 30, ['kk'], {'k': INK})
    extras(px, f, spine=[(44, 44), (54, 43), (64, 43)], head=None)
    place()
    return px.img()


def maple_stag(fi, f):
    return card(f, 'autumn', maple_draw, (92, 26), glow=(60, 50, 42), horizon_y=60, shadow=(56, 95, 34, 3), fg=leaves_fg,
                avoid=lambda x, y: 80 < x < 108 and 14 < y < 36)


# ===================================================================== Harvest Boar: rooting through the field, earth flying
def harvest_draw(f, rim):
    from art93_c_meadow import boar_draw
    g = dict(f); g.pop('ridge', None)
    img = boar_draw(g, rim)
    if f.get('ridge'):
        place(rot=0, cx=64, cy=60, k=1.0)
        px = Px(img); rg = R(f, 'ridge', 0)
        for x in range(36, 84, 3):                                                                          # a bristling mane down the spine
            y = 38 - 4 * math.sin((x - 36) / 48 * math.pi)
            px.line([(x, y + 2), (x - 1, y - 2)], rg[1])
        place(); img = px.img()
    return img


def harvest_fg(s, f, mood):
    dust_puffs(s, [(116, 92, 8), (124, 88, 6)], mood)
    pt = Painter(seed=108)
    pk = ramp('cloth_orange', None); lf = ramp('leaf', None)
    for (x, y, r) in [(14, 98, 8), (28, 102, 6), (122, 102, 7)]:
        pt.add(ell(x, y, r, r * 0.75), pk, thick=r * 0.6, marks=[(poly([(x - 1, y - r), (x + 1, y - r), (x + 1, y + r), (x - 1, y + r)]), PAL_STEP(pk), 0.0)])
        pt.add(limb([(x, y - r * 0.7), (x + 1, y - r - 3)], [2, 1.4]), lf, thick=1, seam=False)
    s.over(pt.render())


def harvest_boar(fi, f):
    return card(f, 'autumn', harvest_draw, (96, 52), glow=(64, 56, 42), horizon_y=60, shadow=(62, 93, 42, 4), fg=harvest_fg,
                avoid=lambda x, y: 88 < x < 122 and 44 < y < 76)


# ===================================================================== Gourd Golem: the pumpkin smash, its carved face burning
def gourd_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=109, key=(-0.4, -0.8, 0.45))
    hd = R(f, 'head', 0); rb = R(f, 'rib', 0); bd = R(f, 'body', 0); vn = R(f, 'vine', 0); lf = R(f, 'leaf', 0); gl = R(f, 'glow', 0)
    def vine_arm(pts, w, dl=0.0, seam=True):
        """A limb of twisted vines: a main strand, a thinner one wound round it, leaves along it, clawed tendril fingers."""
        pt.add(limb(pts, [w, w * 0.85, w * 0.75, w * 0.65]), vn, bias=dl, seam='all' if seam else True)
        tw = [(x + 2.2 * math.sin(i * 1.9), y + 2.2 * math.cos(i * 1.9)) for i, (x, y) in enumerate(spline(pts, False, 2))]
        pt.add(limb(tw, [w * 0.38] * len(tw), n=3), [PAL.darker(c, 1) for c in vn], bias=dl, thick=1.2, seam=False, cast=False)
        hx, hy = pts[-1]; ax, ay = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]; L = math.hypot(ax, ay) or 1; ax, ay = ax / L, ay / L
        for a in (-0.7, 0.0, 0.7):                                                                                     # tendril claws
            dx_ = ax * math.cos(a) - ay * math.sin(a); dy_ = ax * math.sin(a) + ay * math.cos(a)
            e_ = (hx + dx_ * 9, hy + dy_ * 9); c_ = (e_[0] - dy_ * 3, e_[1] + dx_ * 3)
            pt.add(limb([(hx, hy), e_, c_], [3.4, 2.2, 1.0]), vn, bias=dl, thick=1.2, seam='all', cast=False)
        for t in (0.35, 0.7):                                                                                          # leaves on the vine
            (x, y) = spline(pts, False, 4)[int(t * (len(pts) - 1) * 4)]
            pt.add(blob([(x, y), (x - 5, y - 3), (x - 9, y - 1), (x - 5, y + 2)]), lf, bias=dl + 0.04, thick=1.6, seam=False, cast=False)
    from art93_kit import spline
    pt.add(limb([(56, 70), (51, 82), (47, 93)], [11, 9, 9]), vn, bias=-0.14)                                       # far leg
    pt.add(blob([(38, 94), (46, 91), (54, 93), (52, 98), (40, 98)]), vn, bias=-0.14, cast=False)
    vine_arm([(50, 50), (38, 40), (30, 26), (30, 16)], 8, dl=-0.12)                                                    # far arm raised high
    pt.add(blob([(46, 74), (44, 58), (52, 48), (68, 46), (80, 52), (82, 68), (76, 80), (56, 82)]), bd, thick=12, fur=0.25, flow=90)   # straw body
    pt.add(limb([(70, 70), (77, 83), (80, 93)], [12, 9.5, 9]), vn, seam='all')
    pt.add(blob([(72, 94), (80, 91), (90, 93), (88, 98), (74, 98)]), vn, cast=False)
    vine_arm([(78, 54), (94, 48), (104, 36), (104, 24)], 9)                                                            # near arm raised to smash
    head = blob([(42, 34), (44, 20), (54, 12), (66, 10), (80, 14), (88, 24), (86, 38), (76, 46), (54, 46)])
    pt.add(head, hd, thick=14, marks=[(poly([(x - 1.2, 8), (x + 1.2, 8), (x + 2, 48), (x - 2, 48)]), PAL_STEP(hd), 0.0) for x in (52, 62, 72, 80)])
    img = pt.render(); px = Px(img)
    px.line([(64, 10), (66, 4), (70, 2)], vn[2]); px.stamp(70, 0, ['ll', 'l.'], {'l': lf[2]})
    q = Painter(seed=110, outline=False, amb=0.7)                                                                   # the carved face, lit inside
    for m in (tri((50, 26), (60, 26), (55, 18)), tri((68, 26), (78, 26), (73, 18)),
              blob([(50, 32), (56, 36), (60, 33), (64, 37), (68, 33), (72, 36), (78, 32), (74, 40), (64, 42), (54, 40)])):
        q.add(m, gl, thick=2, seam=False, cast=False)
    paste_over(px, q.render())
    extras(px, f, spine=None, head=(60, 12))
    place()
    return px.img()


def gourd_golem(fi, f):
    return card(f, 'autumn', gourd_draw, (64, 26), glow=(64, 44, 46), horizon_y=62, shadow=(64, 96, 30, 3.5), fg=harvest_fg,
                moods={'base': 'dusk'}, avoid=lambda x, y: 44 < x < 84 and 14 < y < 44)


# ===================================================================== Russet Owl: perched in the maple at dusk, wings half open
def russet_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=111, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); wg = R(f, 'wing'); dk = R(f, 'dark', 0); bk = R(f, 'beak', 0); ft = R(f, 'feet', 0)
    from art93_c_zfix import add_wing
    for side in (-1, 1):                                                                                          # wings half open, mantling its perch
        dl = -0.08 if side < 0 else 0
        add_wing(pt, (64 + side * 10, 42), (64 + side * 28, 34), (64 + side * 46, 50), 18, wg, dl=dl, nf=6, round_=0.5,
                 flip=side > 0, prim=5, plen=0.8)
    pt.add(blob([(50, 50), (52, 36), (64, 32), (76, 36), (78, 50), (74, 72), (64, 78), (54, 72)]), body, thick=12, fur=0.14, flow=90,
           marks=[(blob([(54, 52), (74, 52), (72, 72), (64, 77), (56, 72)]), bel, 0.2, 0.1)])
    pt.add(blob([(51, 36), (52, 22), (58, 26), (64, 24), (70, 26), (76, 22), (77, 36), (72, 42), (64, 44), (56, 42)]), body, thick=7, fur=0.08, flow=90)
    for x in (58, 70): pt.add(limb([(x, 76), (x, 82)], [3, 2.4]), ft, thick=1.2, cast=False)
    img = pt.render(); px = Px(img)
    owl_face(px, f, 64, 54, bk, dk)
    for (x, y) in [(60, 60), (68, 62), (64, 66), (58, 68), (70, 68)]: px.dot(x, y, PAL.darker(bel[2], 1))
    extras(px, f, spine=None, head=(60, 24), hscale=0.8)
    place()
    return px.img()


def branch_bg(s, f, mood):
    pt = Painter(seed=112)
    bk = ramp('bark', None)
    pt.add(limb([(-6, 90), (40, 84), (90, 84), (140, 76)], [8, 7, 6, 5]), bk, thick=3)
    s.over(pt.render())


def ember_owl(fi, f):
    return card(f, 'autumn', russet_draw, (64, 40), glow=(64, 52, 44), horizon_y=62, bg=None, fg=lambda s, f_, m: (branch_bg(s, f_, m), leaves_fg(s, f_, m, 5)),
                moods={'base': 'wild'}, avoid=lambda x, y: 50 < x < 78 and 30 < y < 50)


# ===================================================================== Field Warden: arms out on its pole, crows bursting from its coat
def warden_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=113, key=(-0.4, -0.8, 0.45))
    sk = R(f, 'sack', 0); stw = R(f, 'straw', 0); cl = R(f, 'cloth', 0); lg = R(f, 'legs', 0); ht = R(f, 'hat', 0); pa = R(f, 'patch', 0)
    pole = ramp(f.get('pole', 'wood'), None) if isinstance(f.get('pole'), str) else ramp('wood', None)
    pt.add(poly([(62, 40), (66, 40), (66, 108), (62, 108)]), pole, thick=2)
    pt.add(poly([(10, 44), (118, 44), (118, 48), (10, 48)]), pole, thick=1.6)
    for side in (-1, 1):
        x = 64 + side * 7
        pt.add(poly([(x - 5, 70), (x + 5, 70), (x + 5 + side, 94), (x - 4 + side, 94)]), lg, thick=3)
    for side in (-1, 1):
        pt.add(poly([(64 + side * 10, 40), (64 + side * 44, 40), (64 + side * 46, 52), (64 + side * 12, 56)]), cl, thick=3, bias=-0.06 if side < 0 else 0)
    coat = blob([(50, 38), (78, 38), (82, 72), (74, 76), (64, 72), (54, 76), (46, 72)])
    pt.add(coat, cl, thick=8, marks=[(poly([(54, 56), (62, 56), (62, 63), (54, 63)]), pa, 0.0), (poly([(24, 42), (30, 42), (30, 48), (24, 48)]), pa, 0.0)])
    pt.add(ell(64, 29, 9.5, 9), sk, thick=6)
    pt.add(poly([(57, 36), (71, 36), (71, 39), (57, 39)]), stw, thick=1)
    pt.add(ell(64, 20, 21, 4.5), ht, thick=2.4)
    pt.add(blob([(54, 20), (60, 6), (66, 0), (72, -2), (70, 4), (74, 20)]), ht, thick=4)
    img = pt.render(); px = Px(img)
    for side in (-1, 1):
        for d in (-3, 0, 3): px.line([(64 + side * 46, 46 + d), (64 + side * 52, 46 + d * 1.8)], stw[2])
    for side in (-1, 1):
        for d in (-3, 0, 3): px.line([(64 + side * 7 + d, 94), (64 + side * 8 + d * 1.4, 100)], stw[2])
    ec = C(*f['eye']) if f.get('eye') else C('petal_yellow', 3)
    for ex in (59, 67): px.stamp(ex - 1, 26, ['.ee.', 'eehe', '.ee.'], {'e': PAL.darker(ec, 1), 'h': ec})
    for x in range(59, 70): px.dot(x, 33, PAL.darker(sk[1], 2))
    for x in range(60, 69, 2): px.dot(x, 32, PAL.darker(sk[1], 2)); px.dot(x, 34, PAL.darker(sk[1], 2))
    crow_ = ramp(f.get('crow', 'cloth_black'), None) if isinstance(f.get('crow'), str) else ramp('cloth_black', None)
    q = Painter(seed=114, key=(-0.4, -0.8, 0.45))
    for (x, y, k, up, fl) in [(84, 58, 1.4, 1, 1), (96, 44, 1.2, -1, 1), (40, 52, 1.3, 1, -1), (102, 28, 1.0, 1, 1), (86, 20, 1.0, -1, 1), (114, 40, 0.9, 1, 1),
                              (26, 30, 1.0, -1, -1), (118, 12, 0.8, -1, 1)]:
        body = ell(x, y, 4.2 * k, 2 * k, -15 * fl) | ell(x + fl * 4.2 * k, y - 1.2 * k, 2 * k, 1.9 * k)
        body |= poly([(x - fl * 3.5 * k, y), (x - fl * 7.5 * k, y - 1.5 * k), (x - fl * 7.5 * k, y + 2.2 * k), (x - fl * 3.5 * k, y + 1.2 * k)])
        tip = (x - fl * 2 * k, y + (-8.5 if up > 0 else 6.5) * k)
        body |= poly([(x - fl * 2 * k, y), tip, (tip[0] + fl * 1.4 * k, tip[1] + (1.2 if up > 0 else -1.2) * k), (x + fl * 1.5 * k, y + (-7.5 if up > 0 else 6) * k), (x + fl * 2.2 * k, y)])
        q.add(body, crow_, thick=1.4, seam=False)
    paste_over(px, q.render())
    place()
    return px.img()


def scarecrow(fi, f):
    def bg(s, f_, m):
        mood, kind = mood_of(f_)
        if m in ('night', 'dusk', 'wild', 'base'):
            s.disc(104, 16, 18, C('cloth_orange', 3) if m != 'night' else C('snow', 7)); s.disc(100, 12, 4, C('cloth_orange', 2) if m != 'night' else C('snow', 6))
    return card(f, 'autumn', warden_draw, (64, 28), glow=(64, 40, 46), horizon_y=72, bg=bg, moods={'base': 'dusk'},
                avoid=lambda x, y: 50 < x < 78 and 16 < y < 40)


CARDS = {'moss_wolf': moss_wolf, 'capling': capling, 'bark_stumpkin': bark_stumpkin, 'hollow_owl': hollow_owl, 'thorn_spider': thorn_spider,
         'gloom_bat': gloom_bat, 'leaf_hare': leaf_hare, 'acorn_squirrel': acorn_squirrel, 'maple_stag': maple_stag, 'harvest_boar': harvest_boar,
         'gourd_golem': gourd_golem, 'ember_owl': ember_owl, 'scarecrow': scarecrow}
