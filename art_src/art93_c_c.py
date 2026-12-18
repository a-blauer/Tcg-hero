# 0.92.2 new card pictures, batch C (bosses): The Storm Sentinel, Old Snapjaw, The Glacier Heart, The Ossuary Walker.
import math
import numpy as np
from PIL import Image
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP


def storm_clouds(s, mood, y0=-22, y1=30, seed=2):
    """A heavy bank of storm cloud over the top of a boss scene."""
    rng = np.random.RandomState(seed)
    base = C('cloth_navy', 1) if mood in ('base', 'wild', 'gilded') else C('cloth_navy', 0)
    lit = PAL.lighter(base, 1)
    for i in range(14):
        x = rng.uniform(-6, 140); y = rng.uniform(y0, y1 - 10); r = rng.uniform(9, 17)
        s.disc(x, y, r, base, ry=r * 0.55); s.disc(x - r * 0.2, y - r * 0.2, r * 0.6, lit, ry=r * 0.3)


def bolt(px, pts, col_core, col_edge):
    px.line(pts, col_edge)
    px.line([(x + 1, y) for x, y in pts], col_core)


# ===================================================================== The Storm Sentinel: rearing, the thunder lance raised to the storm
def sentinel_draw(f, rim):
    place(rot=0, cx=64, cy=97, k=0.86, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=61, back=(0.6, -0.75, -0.3))
    st = R(f, 'stone', main=True); br = R(f, 'bronze', -1); cl = R(f, 'cloth', -1); lt = R(f, 'light', 0); hn = R(f, 'horn', -1); hf = R(f, 'hoof', 0)
    tl = ramp(f.get('cloud', 'cloth_navy'), None)
    # far legs: hind leg back, foreleg planted
    pt.add(limb([(42, 62), (42, 76), (35, 84), (36, 94)], [13, 7, 5.5, 5.2]), st, bias=-0.16); pt.add(ell(36, 95, 4.6, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(70, 62), (71, 76), (70, 86), (71, 94)], [11, 6.4, 5.4, 5.2]), st, bias=-0.16); pt.add(ell(70.5, 95, 4.4, 2), hf, cast=False, bias=-0.1)
    # the tail, streaming in the storm wind
    pt.add(limb([(24, 50), (14, 54), (8, 64), (6, 76)], [6, 8, 7, 3]), tl, fur=0.2, flow=120)
    # the horse's barrel and quarters; a caparison with bronze trim
    pt.add(blob([(22, 56), (28, 46), (44, 44), (62, 44), (78, 44), (86, 50), (84, 64), (70, 68), (48, 68), (30, 68)]), st, thick=12,
           marks=[(blob([(36, 44), (76, 43), (80, 60), (62, 63), (40, 63)]), cl, 0.1), (poly([(38, 60), (80, 57), (80, 60), (38, 63)]), br, 0.0)])
    # near legs: hind leg planted, foreleg raised in a prance
    pt.add(blob([(22, 52), (36, 50), (42, 62), (38, 74), (28, 72), (22, 62)]), st, thick=8)
    pt.add(limb([(32, 64), (36, 76), (29, 85), (32, 94)], [12, 7, 5.6, 5.4]), st, seam='all'); pt.add(ell(33, 95, 5, 2.2), hf, cast=False)
    pt.add(limb([(78, 62), (86, 72), (82, 80), (86, 86)], [10, 6.5, 5.5, 5.5]), st, seam='all'); pt.add(ell(87, 87, 4.2, 2.4, 20), hf, cast=False)
    place(rot=0, cx=82, cy=48, k=1.06, dx=-2.5, dy=3.6)                                                        # the rider, a size up
    # the rider's body rising from the horse's chest: waist, breastplate, far arm behind the shield
    pt.add(blob([(74, 48), (74, 36), (78, 28), (88, 28), (92, 36), (90, 48), (82, 50)]), st, thick=7)
    pt.add(blob([(74, 38), (76, 28), (82, 22), (92, 22), (95, 30), (92, 40), (82, 42)]), br, thick=7, bias=0.04,
           marks=[(poly([(74, 34), (96, 33), (96, 35), (74, 36)]), PAL_STEP(br), 0.0)])
    pt.add(blob([(76, 28), (66, 34), (60, 46), (64, 52), (74, 46)]), cl, thick=3, bias=-0.06, fur=0.2, flow=200)         # a cloak streaming back
    # the closed helm, eye slit glowing
    pt.add(blob([(82, 20), (82, 12), (87, 7), (94, 9), (96, 15), (94, 21), (86, 23)]), br, thick=5)
    # near arm raising the thunder lance
    pt.add(limb([(90, 26), (98, 20), (102, 12)], [5.5, 4.5, 4.5]), st, seam='all')
    pt.add(ell(93, 24, 5, 4.4, 10), br, thick=3.6, bias=0.06)
    img = pt.render(); px = Px(img)
    horns(px, hn, (85, 10), (76, 4), w=3, back=((93, 9), (100, 3)))
    px.stamp(88, 13, ['lll', '.l.'], {'l': lt[-1]})
    q = Painter(seed=62)
    q.add(limb([(98, 28), (104, 10), (108, 2)], [2.6, 2.4, 2]), ramp('bark', None), thick=1.2, seam=False)
    q.add(poly([(106, 4), (112, -8), (110, 4)]), br, thick=1.2, seam=False)
    paste_over(px, q.render())
    bolt(px, [(111, -6), (118, -14), (114, -20), (122, -30)], lt[-1], lt[2])
    bolt(px, [(110, 2), (118, 10), (114, 18), (122, 26)], lt[-1], lt[2])
    for (x, y) in [(105, -2), (114, -2), (102, 4), (116, 6)]: px.dot(x, y, lt[-1])
    place()
    return px.img()


def C_ramp(name, first=None):
    return ramp(name, first)


def sentinel_fg(s, f, mood):
    pass


def boss_steppe(fi, f):
    return card(f, 'steppe', sentinel_draw, (85, 26), glow=(64, 44, 48), horizon_y=66, shadow=(56, 96, 34, 3.5),
                bg=lambda s, f_, m: storm_clouds(s, m), avoid=lambda x, y: 72 < x < 100 and 14 < y < 38)


# ===================================================================== Old Snapjaw: rising out of its pool, the great hooked beak agape
def snapjaw_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=63, key=(-0.35, -0.82, 0.45))
    sk = R(f, 'skin', 0); sh = R(f, 'shell', -1); rm = R(f, 'rim', -1); bk = R(f, 'beak', -1); mo = R(f, 'mouth', -1)
    ms = R(f, 'moss', -1); bk_ = R(f, 'bracket', 0); cw = f.get('claw', ('bark_pale', 3))
    # the shell: a ridged dome behind, its rim jagged, moss over its top
    shell = blob([(4, 72), (10, 50), (28, 34), (52, 28), (76, 30), (94, 40), (100, 58), (96, 74), (50, 80)])
    ridge = []
    for x in (26, 44, 62, 80):
        ridge.append((poly([(x - 4, 30), (x + 4, 30), (x + 2, 70), (x - 2, 70)]), PAL_STEP(sh), 0.0))
    pt.add(shell, sh, thick=18, flat=0.1, marks=ridge)
    rimm = None
    for i in range(9):
        x = 8 + i * 11; e = tri((x - 6, 70), (x + 6, 70), (x, 78)); rimm = e if rimm is None else rimm | e
    pt.add(rimm | poly([(2, 66), (104, 64), (104, 72), (2, 74)]), rm, thick=3, seam='all')
    pt.add(blob([(14, 46), (30, 34), (52, 28), (76, 30), (92, 40), (80, 42), (60, 36), (40, 38), (24, 46)]), ms, fur=0.3, thick=3, seam=False, bias=0.04)
    # bracket fungi on the shell's flank
    for (x, y, r) in [(16, 58, 6), (24, 52, 5), (88, 52, 5)]:
        pt.add(blob([(x - r, y), (x - r * 0.4, y - r * 0.55), (x + r, y - r * 0.4), (x + r * 1.1, y + 0.8), (x, y + 1.6)]), bk_, thick=2, seam='all')
    # the front legs, clawed, gripping the bank
    pt.add(limb([(34, 72), (28, 84), (26, 94)], [12, 9, 8]), sk, seam='all')
    pt.add(limb([(92, 72), (102, 84), (106, 94)], [12, 9, 8]), sk, seam='all', bias=-0.08)
    # head: huge, wedge-shaped, the beak hooked down at the tip, the lower jaw dropped open
    pt.add(limb([(70, 62), (80, 60), (88, 62)], [20, 20, 18]), sk, seam=False, cast=False, fur=0.06, flow=0)
    pt.add(blob([(70, 70), (84, 70), (100, 73), (112, 76), (110, 84), (94, 86), (78, 82)]), sk, thick=7)                   # lower jaw
    pt.add(blob([(76, 71), (92, 72), (106, 76), (104, 80), (90, 81), (80, 78)]), ramp('cloth_pink', 0), thick=3, bias=-0.1)     # the pink mouth inside
    pt.add(blob([(60, 54), (66, 42), (82, 36), (98, 40), (108, 48), (112, 58), (108, 66), (96, 68), (82, 68), (66, 66)]), sk, thick=11,
           marks=[(blob([(98, 52), (112, 56), (110, 66), (98, 68), (94, 60)]), bk, 0.0)])
    pt.add(blob([(104, 50), (114, 52), (121, 58), (122, 66), (119, 72), (116, 67), (110, 63), (104, 60)]), bk, thick=5)          # the hooked upper beak
    pt.add(blob([(104, 78), (110, 76), (114, 78), (112, 84), (104, 85)]), bk, thick=3)                                       # lower beak tip
    img = pt.render(); px = Px(img)
    eye_px(px, 90, 46, f, default=('petal_yellow', 3))
    px.line([(87, 44), (93, 42.5), (97, 44)], PAL.darker(sk[0], 1))
    px.line([(90, 76), (95, 74), (99, 77), (103, 75)], C('petal_red', 3)); px.line([(90, 77), (95, 75)], C('petal_red', 2))                                                              # its lure: a worm-red tongue
    for (x, y) in [(46, 46), (60, 54), (72, 50), (32, 56)]:                                                                  # warts on the skin
        px.dot(x + 40, y + 2, PAL.darker(sk[1], 1)) if x > 60 else None
    for (x, y) in [(24, 96), (28, 96), (102, 96), (106, 96), (110, 95)]:
        px.stamp(x, y - 1, ['cc', '.c'], {'c': C(*cw)})
    # cattails growing from the moss
    for (x, h_) in [(36, 16), (44, 22), (56, 18), (66, 24), (74, 14)]:
        px.line([(x, 34), (x + 1, 34 - h_)], C('reed', 3)); px.stamp(x, 34 - h_ - 4, ['bb', 'bb', 'bb', 'bb'], {'b': C('bark', 1)})
    extras(px, f)
    place()
    return px.img()


def pool_fg(s, f, mood):
    """The pool it rises from: water across the bottom, ripples round the shell."""
    w = ramp('water_swamp', None) if mood not in ('pale',) else ramp('water', None)
    if mood in ('night', 'dusk'): w = [PAL.darker(c, 1) for c in w]
    s.fill(s.yy >= 90 + 1.2 * np.sin(s.xx * 0.25), w[3])
    for y in (93, 98, 104, 112):
        s.fill((np.abs(s.yy - y - np.sin(s.xx * 0.3 + y) * 0.8) < 0.6) & (np.sin(s.xx * 0.5 + y) > 0.2), w[-1])
    for (x, y) in [(22, 92), (106, 92)]:
        s.fill((np.abs(((s.xx - x) / 14) ** 2 + ((s.yy - y) / 3) ** 2 - 1) < 0.18), w[-1])


def boss_swamp(fi, f):
    return card(f, 'swamp', snapjaw_draw, (92, 50), glow=(64, 54, 50), horizon_y=60, fg=pool_fg,
                avoid=lambda x, y: 80 < x < 124 and 40 < y < 86)


# ===================================================================== The Glacier Heart: an ice mammoth, trunk raised, its heart burning red
def glacier_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=65, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly', 0); spk = R(f, 'spike', 0); tk = R(f, 'tusk', 0); cr = R(f, 'core', 0)
    dp = R(f, 'deep', 0)
    # far legs
    pt.add(limb([(32, 70), (30, 84), (30, 95)], [14, 12, 12]), body, bias=-0.15, flat=0.4)
    pt.add(limb([(80, 70), (84, 84), (86, 95)], [14, 12, 12]), body, bias=-0.15, flat=0.4)
    # the body: faceted ice, a high domed back
    facets = [(poly([(30, 50), (50, 36), (52, 60), (34, 70)]), dp, 0.0, 0.05), (poly([(54, 34), (76, 36), (70, 60), (54, 60)]), PAL_STEP(body)[::-1][::-1], 0.0)]
    pt.add(blob([(18, 66), (22, 46), (38, 32), (60, 26), (80, 30), (94, 42), (96, 60), (88, 74), (60, 78), (30, 76)]), body, thick=18, flat=0.25,
           marks=[(poly([(28, 46), (44, 34), (46, 56), (30, 64)]), dp, 0.0, 0.1), (blob([(40, 70), (70, 72), (88, 66), (80, 78), (50, 80)]), bel, 0.2, 0.05)])
    # near legs: thick pillars of ice
    pt.add(limb([(40, 70), (40, 84), (40, 96)], [16, 13, 13]), body, seam='all', flat=0.4)
    pt.add(limb([(88, 66), (94, 82), (96, 96)], [16, 13, 13]), body, seam='all', flat=0.4)
    for (x, y) in [(40, 97), (96, 97)]: pt.add(ell(x, y, 8, 2.2), bel, cast=False)
    # head, ears, the raised trunk, tusks
    pt.add(blob([(84, 34), (96, 28), (108, 32), (114, 44), (110, 56), (98, 58), (88, 50)]), body, thick=9, flat=0.2)
    pt.add(blob([(82, 34), (88, 30), (94, 38), (92, 52), (84, 54), (78, 44)]), body, thick=4, bias=-0.06)           # ear
    pt.add(limb([(108, 50), (116, 42), (120, 30), (116, 20), (110, 18)], [9, 7, 6, 5, 4], n=10), body, thick=4, flat=0.2, seam='all')
    pt.add(limb([(104, 54), (114, 62), (124, 58), (128, 48)], [5, 4.4, 3.4, 1.6]), tk, thick=2, seam='all')
    img = pt.render(); px = Px(img)
    # the frozen heart in its chest: red, glowing, cracks running out through the ice
    q = Painter(seed=66, outline=False, amb=0.6)
    q.add(ell(76, 56, 6.5, 6), cr, thick=4, seam=False, cast=False)
    paste_over(px, q.render())
    px.stamp(74, 54, ['.ww', 'ww.'], {'w': cr[-1]})
    for pts in ([(80, 52), (86, 46), (90, 44)], [(70, 52), (64, 44), (60, 42)], [(80, 61), (84, 68)], [(70, 60), (64, 66)]):
        px.line(pts, cr[2])
    eye_px(px, 102, 40, f, default=('petal_yellow', 4))
    spikes(px, spk, [(28, 44), (38, 36), (48, 30), (58, 27), (68, 27), (78, 30), (88, 34)], h=12, w=5, lean=-0.15)
    place()
    return px.img()


def blizzard_fg(s, f, mood):
    """Driving snow across the scene and drifts in front."""
    rng = np.random.RandomState(4)
    for i in range(70):
        x = rng.uniform(0, 134); y = rng.uniform(-22, 104)
        L = 2 + (i % 3)
        s.fill((s.xx > x) & (s.xx < x + L) & (np.abs(s.yy - y - (s.xx - x) * 0.3) < 0.6), C('snow', 7))


def boss_tundra(fi, f):
    return card(f, 'tundra', glacier_draw, (102, 40), glow=(68, 54, 50), horizon_y=64, shadow=(64, 96, 46, 4), fg=blizzard_fg,
                avoid=lambda x, y: 92 < x < 112 and 30 < y < 50)


# ===================================================================== The Ossuary Walker: a cage of ribs on stilts of bone, the lantern inside
def walker_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=67, key=(-0.4, -0.8, 0.45))
    bn = R(f, 'bone', main=True); gl = R(f, 'glow', 0); ir = R(f, 'iron', 0); hn = R(f, 'horn', -1)
    # far legs: long jointed bones
    from art93_c_zfix import bone
    for (a, b, c_, d_) in [((52, 44), (34, 22), (24, 76), (18, 96)), ((76, 44), (96, 20), (106, 76), (112, 96))]:
        bone(pt, a, b, 3.4, bn, bias=-0.15); bone(pt, b, c_, 2.8, bn, bias=-0.15); bone(pt, c_, d_, 2.2, bn, bias=-0.15, knob=1.4)
    # the spine and the hanging rib cage
    pt.add(limb([(40, 40), (64, 36), (88, 40)], [6, 7, 6]), bn, thick=3)
    for i, x in enumerate((48, 56, 64, 72, 80)):
        d_ = (x - 64) * 0.35
        pt.add(limb([(x, 40), (x + d_ - 3, 56), (x + d_ * 0.6, 70)], [3, 2.8, 2.2]), bn, thick=1.4, seam='all')
    # near legs
    for (a, b, c_, d_) in [((46, 44), (22, 28), (12, 78), (6, 98)), ((82, 44), (108, 28), (118, 78), (124, 98))]:
        bone(pt, a, b, 4, bn); bone(pt, b, c_, 3.4, bn); bone(pt, c_, d_, 2.6, bn, knob=1.4)
    # the skull of some great horned beast, on the front of the spine
    pt.add(blob([(82, 26), (92, 22), (104, 26), (110, 34), (106, 42), (96, 44), (86, 40)]), bn, thick=7)
    pt.add(blob([(100, 36), (112, 38), (118, 44), (110, 48), (100, 46)]), bn, thick=3.4)
    img = pt.render(); px = Px(img)
    horns(px, hn, (92, 24), (82, 6), w=4, back=((100, 24), (104, 8)))
    # the lantern hanging in the cage, glowing; chains
    q = Painter(seed=68, amb=0.55)
    q.add(blob([(58, 54), (64, 50), (70, 54), (70, 64), (64, 68), (58, 64)]), gl, thick=3, seam=False)
    q.add(poly([(57, 52), (71, 52), (71, 54), (57, 54)]), ir, thick=1, seam=False)
    paste_over(px, q.render())
    px.line([(64, 40), (64, 50)], ir[1])
    px.stamp(62, 56, ['.w.', 'www', '.w.'], {'w': gl[-1]})
    for (x, y) in [(92, 31), (100, 31)]:
        px.stamp(x, y, ['kkk', 'kgk', 'kkk'], {'k': INK, 'g': gl[-1]})
    for pts in ([(48, 60), (44, 66), (46, 72)], [(80, 60), (84, 68), (82, 74)]):                          # dangling bones on chains
        px.line(pts, ir[2])
    place()
    return px.img()


def walker_fg(s, f, mood):
    pt = Painter(seed=5)
    b = ramp('salt', None)
    for (x, y, a) in [(30, 100, 10), (60, 103, -12), (96, 101, 20)]:
        r = math.radians(a)
        pt.add(limb([(x - 7 * math.cos(r), y - 7 * math.sin(r)), (x + 7 * math.cos(r), y + 7 * math.sin(r))], [2.6, 2.6]), b, thick=1.2, seam=False)
    pt.add(ell(46, 100, 5, 4), b, thick=2, seam=False)
    s.over(pt.render())


def boss_barrens(fi, f):
    return card(f, 'barrens', walker_draw, (96, 32), glow=(64, 50, 50), horizon_y=62, shadow=(64, 98, 56, 3.5), fg=walker_fg,
                sun=(24, 20), avoid=lambda x, y: 84 < x < 112 and 20 < y < 46)


CARDS = {'boss_steppe': boss_steppe, 'boss_swamp': boss_swamp, 'boss_tundra': boss_tundra, 'boss_barrens': boss_barrens}
