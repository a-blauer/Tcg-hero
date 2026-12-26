"""1.18.0: the pieces of the twenty small places in Mirefen and Emberfall (data/scenes/swamp.json, volcanic.json): for each one thing that can be told
from across the screen, and a few small ones that say the rest. Painted by hand, pixel for pixel like the trees and rocks they stand among.
    python3 art280_land_scenes.py look [names]     draws them to /tmp/lands/pieces.png
They are laid into their band of assets/world/props.png by art280_lands.py props."""
import json, math, os, random, sys
import numpy as np
from PIL import Image
from art171_trees import Pic, ramp, crown, ball_ring, R
from art171_rocks import boulder
from art280_land_trees import rr, curve, strands, shelf
from art280_land_bits import disc, field
from art280_landmarks import poly, turned, waterline, arr, outl, chain, WOOD, SILVER

WD = rr(['wood_dark:0', 'wood_dark:1', 'wood:1', 'wood:2', 'wood:3', 'wood:4', 'wood_light:3'])
MUD = rr(['ash:1', 'ash:2', 'ash:3', 'ash:4', 'slate:3'])
MOSS = rr(['grass_swamp:1', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3'])
FIRE = rr(['lava:0', 'lava:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5'])
ROCK = rr(['basalt:0', 'basalt:1', 'slate:1', 'basalt:3', 'slate:2', 'basalt:4', 'slate:4'])
ASH = rr(['ash:2', 'ash:3', 'ash:4', 'ash:5', 'ash:6', 'ash:7', 'stone:5'])
IRON = rr(['iron:0', 'iron:1', 'iron:2', 'iron:3', 'iron:4', 'steel:4'])
INK = rr(['ink:0', 'ink:1', 'ink:2'])


def box(p, x0, y0, x1, y1, c, part=1):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)): p.px(x, y, c, part)
def fin(p, dark, lit=None): p.outline(dark, lit or {}); return arr(p)
def mud_foot(p, x0, x1, foot, seed=3, up=4, over=(1, 2, 3, 4, 5, 6)):
    """The mud somebody or something is stuck in: a low heap along the foot, in front of it."""
    f = field(p.w, p.h, seed, 6)
    for x in range(max(1, int(x0)), min(p.w - 1, int(x1))):
        e = 1 - abs((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 3; y0 = foot - up * e * (.6 + .8 * f[min(p.h - 1, 3), x])
        for y in range(int(y0), int(foot + 2 * e) + 1): p.px(x, y, MUD[4 if y == int(y0) and x % 9 < 6 else 1 if (x + y * 3) % 7 == 0 else 2], 9)


# ==================================================================== Mirefen
def boot(p, x, y, c, d=1, part=3):
    for k in range(8):
        a, b = (0, 4) if k < 4 else (0, 6) if k == 4 else (0, 7) if k < 7 else (0, 7)
        for q in range(a, b): s = 1 if k == 7 else 4 if k == 0 else 3 if q < 2 and k < 5 or (k == 4 and q > 3) else 2; p.px(x + (q if d > 0 else 4 - q), y + k, c[s], part)
BOOTS = [['wood_dark:0', 'leather:0', 'leather:1', 'leather:2', 'leather:4'], ['cloth_black:0', 'cloth_black:0', 'cloth_black:2', 'cloth_black:3', 'cloth_gray:3'], ['cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:4'], ['cloth_teal:0', 'cloth_teal:0', 'cloth_teal:1', 'cloth_teal:2', 'cloth_teal:4'], ['cloth_yellow:0', 'cloth_brown:1', 'cloth_yellow:1', 'cloth_yellow:2', 'cloth_yellow:4'], ['fur_fox:0', 'wood_dark:1', 'fur_fox:1', 'fur_fox:2', 'fur_fox:4']]


def boot_tree():
    """A dead tree hung with boots, no two alike: the fen takes one, and what use is the other?"""
    w, h = 100, 100; p = Pic(w, h); b = rr(SILVER); foot = h - 5; cx = 50; r = random.Random(4); P = curve(p, [(cx - 2, foot), (cx + 3, foot - 30), (cx - 3, foot - 56), (cx + 2, foot - 84)], 10, 3, b, 1); ends = []
    for t, d, l in ((.40, -1, 34), (.46, 1, 36), (.62, -1, 30), (.68, 1, 27), (.82, -1, 20), (.86, 1, 17)): q = P[int(t * 60)]; e = curve(p, [tuple(q), (q[0] + d * l * .5, q[1] - 3), (q[0] + d * l, q[1] - 13)], 4.6 * (1.3 - t), 1.6, b[:6], 1); ends += [e[26], e[42], e[57]]
    for d in (-1, 1, -1, 1): curve(p, [(cx + d * 3, foot - 6), (cx + d * 10, foot - 2), (cx + d * r.uniform(13, 20), foot)], 4, 1.6, b, 1)
    la = rr(['straw:1'])[0]
    for i, (x, y) in enumerate(ends):
        l = [7, 12, 5, 9, 15, 6][i % 6]; [p.px(x, y + k, la if k % 3 else WD[2], 2) for k in range(1, l)]; boot(p, x - 2, y + l, rr(BOOTS[(i * 5 + i // 6) % 6]), 1 if i % 3 else -1)
    return fin(p, {1: b[0], 2: WD[0], 3: INK[0]}, {1: b[1]})
def boot_heap():
    w, h = 40, 24; p = Pic(w, h); r = random.Random(2)
    for i, (x, y) in enumerate(((7, 12), (15, 13), (23, 12), (29, 14), (11, 7), (19, 6), (25, 7), (16, 2))): boot(p, x - 2, y, rr(BOOTS[i % 6]), 1 if i % 2 else -1)
    return fin(p, {3: INK[0]})
def boot_lily():
    """One boot, standing in the mud, with an iris in it."""
    w, h = 18, 34; p = Pic(w, h); c = rr(BOOTS[2]); g = rr(['leaf_dark:1', 'leaf_dark:3', 'leaf:4']); v = rr(['petal_violet:1', 'petal_violet:2', 'petal_violet:3', 'petal_yellow:3'])
    for y in range(20, 30):
        for q in range(-3, 4 if y < 26 else 6): p.px(8 + q, y, c[4 if y == 20 else 1 if y == 29 else 3 if q < -1 else 2], 1)
    curve(p, [(8, 20), (7, 13), (9, 8)], 1.6, 1.4, g, 2); curve(p, [(8, 20), (4, 14), (3, 9)], 1.6, 1.2, g, 2); curve(p, [(9, 20), (13, 15), (14, 11)], 1.6, 1.2, g, 2)
    for dx, dy, s in ((0, -3, 2), (-2, -1, 2), (2, -1, 1), (-3, 1, 1), (3, 1, 0), (-1, -4, 2), (1, -4, 1), (0, 0, 3), (-1, -1, 2), (1, -1, 1), (0, -1, 2), (0, -5, 2)): p.px(9 + dx, 8 + dy, v[s], 3)
    return fin(p, {1: c[0], 2: g[0], 3: rr(['petal_violet:0'])[0]})


def frog(p, cx, foot, s, c, sing=0, part=2, bib=False):
    """A frog of size s, sitting, looking at you."""
    be = rr(['reed:3', 'reed:4']); ey = rr(['gold:3', 'gold:5']); y = foot - s * .72
    for d in (-1, 1): disc(p, cx + d * s * .82, foot - s * .30, s * .42, s * .34, lambda u, v: c[3 if u + v < -.3 else 2 if v < .5 else 1], part)
    disc(p, cx, y, s * .94, s * .76, lambda u, v: c[5 if u + v * 1.2 < -.95 else 4 if u + v < -.35 else 3 if u + v < .55 else 2], part)
    disc(p, cx, foot - s * .26, s * .56, s * .30, lambda u, v: (rr(['cloth_white:4', 'cloth_white:3']) if bib else be)[1 if v < 0 and u < .2 else 0], part)
    if sing: disc(p, cx, foot - s * .58, s * .66, s * .48, lambda u, v: be[1] if u + v < -.1 else be[0], part); disc(p, cx, foot - s * .98, s * .46, s * .20, lambda u, v: rr(['cloth_red:1'])[0], part)
    else: [p.px(cx + q, foot - s * .74 - .03 * q * q * (1 if s > 6 else 0), c[0], part) for q in range(-int(s * .62), int(s * .62) + 1)]
    for d in (-1, 1):
        ex, ew = cx + d * s * .50, max(1.7, s * .30); disc(p, ex, y - s * .66, ew + .8, ew + .6, lambda u, v: c[4 if u + v < 0 else 2], part); disc(p, ex, y - s * .68, ew, ew, lambda u, v: ey[1 if u + v < -.3 else 0], part); box(p, ex - max(.5, ew * .5), y - s * .68 - .5, ex + max(.6, ew * .5), y - s * .68 + (.6 if s < 7 else 1), INK[0], part)
        for q in (-1, 0, 1): p.px(cx + d * s * .42 + q * max(1, s * .16), foot, c[4 if q < 0 else 2], part)
FROG = [['grass_swamp:0', 'leaf_dark:1', 'leaf_dark:3', 'leaf:3', 'leaf:4', 'leaf:5'], ['grass_swamp:0', 'grass_swamp:2', 'reed:1', 'reed:2', 'reed:3', 'reed:4'], ['rust:0', 'cloth_orange:0', 'cloth_orange:1', 'cloth_orange:2', 'cloth_orange:3', 'cloth_orange:4'], ['leaf_teal:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'leaf_teal:4'], ['wood_dark:0', 'cloth_brown:0', 'cloth_brown:1', 'cloth_brown:2', 'cloth_brown:3', 'cloth_brown:4']]


def choir(k=0):
    """Five frogs on a log, by size. They hold the long notes in turn."""
    w, h = 104, 50; p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2']); foot = h - 5
    for y in range(foot - 13, foot + 1):
        for x in range(5, 98): v = (y - foot + 13) / 13; s = 5 if v < .14 else 4 if v < .36 else 3 if v < .62 else 2 if v < .86 else 1; s -= 1 if (x * 3 + (y // 3) * 17) % 23 < 5 else 0; p.px(x, y, b[max(0, s)], 1)
    disc(p, 98, foot - 6, 4.2, 6.8, lambda u, v: b[5 if .30 < u * u + v * v < .52 or u * u + v * v < .06 else 4 if u * u + v * v < .82 else 2], 1)
    for i, (x, s) in enumerate(((13, 5.4), (27, 7), (44, 9), (64, 11.4), (86, 9.6))): frog(p, x, foot - 12, s, rr(FROG[[2, 1, 0, 4, 3][i]]), (i + k) % 5 in (0, 2), 2 + i)
    f = field(w, h, 4, 5)
    for x in range(6, 96):
        for q in range(int(7 * max(0, f[4, x] - .42))): (p.z[foot - 12 + q, x] == 1) and p.px(x, foot - 12 + q, MOSS[3 if q == 0 else 2], 1)
    o = {1: b[0]}; o.update({2 + i: rr([FROG[[2, 1, 0, 4, 3][i]][0]])[0] for i in range(5)}); return fin(p, o, {1: b[1]})
def choir_lead():
    """The one who beats the time, on a stump."""
    w, h = 32, 40; p = Pic(w, h); b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2']); foot = h - 4
    for y in range(foot - 11, foot + 1):
        for q in range(-9, 10): p.px(14 + q, y, b[4 if q < -4 else 3 if q < 3 else 2] if (q * 5 + y) % 9 else b[1], 1)
    disc(p, 14, foot - 11, 9.6, 3.4, lambda u, v: b[5 if .4 < u * u + v * v < .62 or u * u + v * v < .1 else 4], 1); frog(p, 13, foot - 11, 7.4, rr(FROG[1]), 0, 2, True); curve(p, [(20, foot - 16), (25, foot - 22), (28, foot - 31)], 1.4, 1.2, rr(['wood_dark:0', 'wood_light:2', 'wood_light:3']), 3); disc(p, 21, foot - 15, 1.8, 1.6, lambda u, v: rr(['reed:3'])[0], 2)
    return fin(p, {1: b[0], 2: rr(['grass_swamp:0'])[0], 3: WD[0]}, {1: b[1]})


def cloth_(p, pts, c, part, folds=6):
    xs = [q[0] for q in pts]; x0, x1 = min(xs), max(xs); poly(p, pts, lambda x, y: c[4 if (x - x0) % folds < 1.5 and x < x1 - 2 else 2 if (x - x0) % folds > folds - 2 or x > x1 - 2 else 3], part)
def wash_line(k=0, n=4):
    """Somebody's washing over the water, and one sock that goes on and on."""
    w, h = 148, 84; p = Pic(w, h); foot = h - 4; b = rr(SILVER); s1 = math.sin(k / n * 6.283); s2 = math.sin(k / n * 6.283 + 1.4)
    curve(p, [(12, foot), (14, foot - 34), (9, foot - 72)], 6, 3, b, 1); curve(p, [(11, foot - 60), (4, foot - 68), (3, foot - 76)], 2.6, 1.4, b, 1); curve(p, [(13, foot - 50), (22, foot - 60), (24, foot - 70)], 2.6, 1.4, b, 1); curve(p, [(134, foot), (136, foot - 40), (139, foot - 66)], 4, 3.4, WD[:6], 1); curve(p, [(128, foot - 60), (137, foot - 62), (147, foot - 64)], 2.4, 2, WD[:6], 1)
    L = lambda x: foot - 62 + 13 * (1 - ((x - 74) / 64) ** 2)
    for x in range(11, 138): p.px(x, L(x), rr(['straw:2'])[0], 2); p.px(x, L(x) + 1, rr(['straw:0'])[0], 2)
    C = lambda n: rr([f'cloth_{n}:{i}' for i in range(5)])
    def hang(x0, x1, l, sw): return [(x0, L(x0)), (x1, L(x1)), (x1 + sw, L(x1) + l), (x0 + sw, L(x0) + l)]
    a = 2.2 * s1; b_ = 2.2 * s2
    cloth_(p, [(26, L(26)), (46, L(46)), (45 + a, L(46) + 23), (28 + a, L(26) + 24)], C('white'), 3); cloth_(p, [(26, L(26)), (30, L(30)), (24 + a, L(26) + 13), (20 + a, L(26) + 9)], C('white'), 3); cloth_(p, [(42, L(42)), (46, L(46)), (52 + a, L(46) + 9), (48 + a, L(46) + 13)], C('white'), 3); [p.px(36 + a * .5, L(36) + 4 + q * 5, C('white')[1], 3) for q in range(4)]
    cloth_(p, [(56, L(56)), (72, L(72)), (72 + b_ * .4, L(72) + 12), (56 + b_ * .4, L(56) + 12)], C('red'), 4, 5); cloth_(p, [(56 + b_ * .4, L(56) + 11), (63 + b_ * .4, L(63) + 11), (62 + b_, L(63) + 31), (56 + b_, L(63) + 31)], C('red'), 4, 5); cloth_(p, [(65 + b_ * .4, L(65) + 11), (72 + b_ * .4, L(72) + 11), (73 + b_, L(72) + 31), (67 + b_, L(72) + 31)], C('red'), 4, 5)
    for y in range(int(L(84)), foot - 1):                                       # the sock
        t = (y - L(84)) / (foot - L(84)); X = 81 + 3.2 * math.sin(t * 3 + k / n * 6.283) * t; q = int((y - L(84)) // 5) % 2; [p.px(X + d, y, (C('teal') if q else C('white'))[4 if d == 0 else 2 if d > 4 else 3], 5) for d in range(7)]
    [p.px(82 + 3.2 * math.sin(3 + k / n * 6.283) + d, foot - 3 + e, C('teal')[3 if e < 2 else 1], 5) for d in range(12) for e in range(4)]
    cloth_(p, hang(96, 112, 20, a), C('yellow'), 6, 5); cloth_(p, [(96 + a, L(96) + 14), (112 + a, L(112) + 14), (116 + a * 1.6, L(112) + 27), (92 + a * 1.6, L(96) + 27)], C('yellow'), 6, 5); [p.px(97 + d + a * .6, L(100) + 13, C('orange')[2], 6) for d in range(15)]
    cloth_(p, hang(118, 129, 15, b_), C('purple'), 7, 6); [p.px(118 + d + b_ * (e / 15), L(118) + e, C('purple')[4], 7) for d in range(11) for e in (4, 10)]
    for x in (28, 44, 57, 71, 83, 97, 111, 119, 128): [p.px(x + d, L(x) - 1 + e, WD[5 if d == 0 else 2], 8) for d in range(2) for e in range(4)]
    return fin(p, {1: b[0], 2: WD[0], 3: C('white')[0], 4: C('red')[0], 5: C('teal')[0], 6: C('yellow')[0], 7: C('purple')[0], 8: WD[0]}, {1: b[1]})
def wash_tub():
    w, h = 38, 30; p = Pic(w, h); foot = h - 4; su = rr(['water:5', 'cloth_white:3', 'cloth_white:4'])
    for y in range(foot - 13, foot + 1):
        hw = 13.6 - (y - foot + 13) * .16
        for q in range(-int(hw), int(hw) + 1): e = (q + hw) / (2 * hw); s = 5 if e < .2 else 4 if e < .45 else 3 if e < .72 else 2; p.px(16 + q, y, IRON[3 if q < 2 else 2] if y in (foot - 9, foot - 3) else WD[s - (1 if (q + 20) % 5 == 0 else 0)], 1)
    disc(p, 16, foot - 13, 14.4, 4.6, lambda u, v: WD[5 if u * u + v * v > .74 else 1], 1); disc(p, 16, foot - 13, 12.4, 3.6, lambda u, v: su[0], 2)
    for x, y, q in ((9, 14, 3.4), (14, 12, 4), (20, 13, 3.4), (24, 12, 2.6), (17, 10, 2.8), (10, 11, 2.2)): disc(p, x, foot - 26 + y, q, q * .8, lambda u, v: su[2 if u + v < .1 else 1], 2)
    poly(p, [(24, foot - 27), (33, foot - 25), (30, foot - 11), (21, foot - 13)], lambda x, y: WD[6 if (y + x // 5) % 3 == 0 else 4], 3); return fin(p, {1: WD[0], 2: rr(['water:2'])[0], 3: WD[0]})
def wash_basket():
    w, h = 26, 22; p = Pic(w, h); foot = h - 4; c = rr(['straw:0', 'straw:1', 'straw:2', 'straw:3', 'wheat:4'])
    for x, y, q, col in ((8, 9, 5, 'cloth_blue'), (15, 8, 5, 'cloth_white'), (12, 6, 4, 'cloth_pink')): cc = rr([col + ':1', col + ':2', col + ':3', col + ':4']); disc(p, x, y, q, q * .8, lambda u, v: cc[3 if u + v < -.5 else 2 if u + v < .4 else 1], 2)
    for y in range(foot - 9, foot + 1):
        hw = 10.5 - (y - foot + 9) * .2; [p.px(12 + q, y, c[(3 if (q + y // 2 * 2) % 4 < 2 else 2) + (1 if q < -4 else 0) - (1 if q > 4 else 0)], 1) for q in range(-int(hw), int(hw) + 1)]
    [p.px(12 + q, foot - 9, c[4 if q < 3 else 3], 1) for q in range(-11, 12)]; return fin(p, {1: c[0], 2: INK[1]})


def last_roof():
    """All that shows of the house. The stove is lit."""
    w, h = 142, 96; p = Pic(w, h); foot = h - 9; c = rr(['wood_dark:0', 'straw:0', 'straw:1', 'reed:1', 'straw:2', 'straw:3', 'wheat:4']); f = field(w, h, 5, 4); f2 = field(w, h, 15, 12); st = rr(['stone:0', 'stone:1', 'stone:2', 'stone:3', 'stone:4', 'stone:5']); rg = foot - 42
    for y in range(rg - 30, rg + 24):                                         # the chimney, not quite upright
        x0 = 97 - (y - rg) * .10
        for q in range(17): k = (y - rg + 30) // 5; s = 4 if q < 10 else 2; s = 1 if (y - rg + 30) % 5 == 0 or (q + k % 2 * 4) % 8 == 0 else s + (1 if (k * 7 + q // 8 * 3) % 5 == 0 else 0); p.px(x0 + q, y, st[s], 3)
    for q in range(-2, 19): [p.px(100 + q, rg - 31 + e, st[5 if e < 1 else 4 if q < 11 else 2], 3) for e in range(3)]
    rs = random.Random(8); tone = [rs.choice([-1, 0, 0, 0, 1]) for _ in range(w * 5)]
    for y in range(rg, foot + 6):                                             # thatch, four courses of it, each straw of one shade
        t = (y - rg) / (foot - rg); x0, x1 = 26 - 19 * t - 2 * math.sin(y * .9), 118 + 17 * t + 2 * math.sin(y * 1.1); k = int((y - rg) // 11)
        for x in range(int(x0), int(x1) + 1):
            e = (x - x0) / (x1 - x0); cut = 10.4 - 2.6 * f[(k * 23 + 7) % h, x] - 1.2 * (x % 3 == 0); d = (y - rg) % 11; s = 4 + tone[k * w + x + int(d * .3)]; s += 1 if d < 2 else 0; s -= 1 if d > 6 else 0; s -= 1 if e > .80 else 0; s += 1 if e < .10 and d < 6 else 0
            p.px(x, y, c[1] if d >= cut else c[max(2, min(6, s))], 1)
    for x in range(20, 124):                                                  # its ridge, bound with hazel
        y = rg - 2 + 1.4 * math.sin(x * .13); [p.px(x, y + e, c[[6, 5, 4, 3, 1][e]], 1) for e in range(5)]
        if x % 9 < 1.5: [p.px(x + e, y + e, WD[2], 1) for e in range(5)]; [p.px(x + 5 - e, y + e, WD[3], 1) for e in range(5)]
    for x0, a in ((22, 1), (122, -1)): curve(p, [(x0, rg + 2), (x0 - a * 6, rg - 8)], 2.4, 1.6, WD[:6], 1); curve(p, [(x0, rg - 4), (x0 + a * 5, rg - 10)], 2, 1.4, WD[:6], 1)
    dx, dy = 52, foot - 20                                                  # a dormer window, with a light in it
    poly(p, [(dx - 15, dy + 6), (dx, dy - 15), (dx + 15, dy + 6), (dx + 12, dy + 12), (dx - 12, dy + 12)], lambda x, y: c[6 if x < dx and y < dy - 14 + abs(x - dx) * 1.4 + 3 else 5 if x < dx else 3], 4); box(p, dx - 8, dy - 1, dx + 9, dy + 15, WD[3], 4); g = rr(['light_warm:0', 'light_warm:1', 'light_warm:2', 'fire:5']); box(p, dx - 6, dy + 1, dx + 7, dy + 13, g[2], 5); box(p, dx - 5, dy + 6, dx + 1, dy + 12, g[3], 5); box(p, dx, dy + 1, dx + 1, dy + 13, WD[1], 5); box(p, dx - 6, dy + 6, dx + 7, dy + 7, WD[1], 5); box(p, dx - 9, dy + 13, dx + 10, dy + 15, WD[5], 4)
    box(p, dx - 6, dy + 9, dx - 1, dy + 13, rr(['cloth_red:2'])[0], 5); [p.px(dx - 5 + q, dy + 8 - q % 2, rr(['leaf:4'])[0], 5) for q in range(4)]
    for y in range(rg, foot + 6):
        for x in range(w):
            if p.z[y, x] == 1 and p.a[y, x, 3] and f2[y, x] + .10 * (y - rg) / 42 - .22 * (x < 70) > .60 + .05 * math.sin(x * 1.3): p.px(x, y, MOSS[3 if (y - rg) % 11 < 3 else 1 if (y - rg) % 11 > 7 else 2], 1)
    p.outline({1: c[0], 3: st[0], 4: c[0], 5: WD[0]}, {3: st[1]}); return waterline(arr(p), foot, seed=5)
def mail_post():
    w, h = 24, 40; p = Pic(w, h); foot = h - 6; curve(p, [(11, foot + 2), (12, foot - 14), (11, foot - 22)], 3.6, 3, WD[:6], 1); T = rr(['cloth_teal:0', 'cloth_teal:1', 'cloth_teal:2', 'cloth_teal:3', 'cloth_teal:4'])
    for y in range(12):
        hw = 7 if y > 3 else [3, 5, 6, 7][y]
        for q in range(-hw, hw + 1): p.px(11 + q, foot - 33 + y, T[4 if y < 2 else 3 if q < 1 else 2], 2)
    box(p, 7, foot - 27, 15, foot - 25, T[0], 2); box(p, 9, foot - 30, 19, foot - 26, rr(['ui_paper:4'])[0], 3); [p.px(9 + q, foot - 30 + q // 2, rr(['ui_paper:1'])[0], 3) for q in range(5)]; box(p, 17, foot - 36, 19, foot - 30, rr(['cloth_red:2'])[0], 4); box(p, 17, foot - 37, 22, foot - 34, rr(['cloth_red:3'])[0], 4); return waterline(fin(p, {1: WD[0], 2: T[0], 3: WD[0], 4: rr(['cloth_red:0'])[0]}), foot, seed=2)


def jar(p, x, y, col, s=1., part=3, big=False):
    """A jar with a light in it."""
    c = rr([col + ':0', col + ':1', col + ':2', col + ':3', col + ':4']); W_, H = (9, 11) if not big else (13, 16); wh = rr(['foam:2', 'cloth_white:4'])
    for yy in range(H):
        hw = W_ / 2 - (1.6 if yy < 2 else .6 if yy == H - 1 else 0)
        for q in range(-int(hw), int(hw) + 1): e = (q / hw) ** 2 + ((yy - H * .6) / (H * .5)) ** 2; p.px(x + q, y - H + yy, c[4 if e < .22 else 3 if e < .6 else 2 if e < 1.1 else 1], part)
    p.px(x - int(W_ / 2) + 1, y - H + 3, wh[1], part); p.px(x - int(W_ / 2) + 1, y - H + 4, wh[1], part); p.px(x, y - H * .4 - 1, wh[1], part); p.px(x + 1, y - H * .4 - 1, wh[1], part)
    for q in range(-int(W_ / 2) + 1, int(W_ / 2)): p.px(x + q, y - H - 1, WD[4 if q < 1 else 2], part); p.px(x + q, y - H - 2, WD[5 if q < 1 else 3], part)
JARS = ['magic_green', 'magic_gold', 'magic_teal', 'magic_pink', 'magic_blue', 'magic_gold', 'magic_violet', 'magic_green', 'light']


def jar_rack():
    """A shelf of marsh lights in jars, sorted by color, more or less."""
    w, h = 74, 84; p = Pic(w, h); foot = h - 4; b = WD[:6]
    for x, l in ((9, 1), (62, -1)): curve(p, [(x, foot), (x + l * 1, foot - 40), (x - l * 1, foot - 70)], 4.6, 3.6, b, 1)
    poly(p, [(2, foot - 66), (35, foot - 78), (70, foot - 67), (70, foot - 62), (35, foot - 72), (2, foot - 61)], lambda x, y: rr(['straw:1', 'straw:2', 'straw:3', 'reed:1'])[(x // 2 + y) % 4], 2)
    k = 0; cols = ['magic_green', 'magic_gold', 'magic_teal', 'magic_pink', 'magic_blue', 'magic_gold', 'magic_violet', 'magic_green']
    for i, yy in enumerate((foot - 7, foot - 27, foot - 47)):
        for x in range(6, 67): [p.px(x, yy + e, WD[5 if e == 0 else 3 if e < 3 else 1], 1) for e in range(4)]
        for q in range(4 - (i == 1)): jar(p, 17 + q * (13 if i != 1 else 18), yy, cols[k % 8], part=3); k += 1
    return fin(p, {1: WD[0], 2: WD[0], 3: INK[0]}, {1: WD[1]})
def jar_big():
    w, h = 26, 34; p = Pic(w, h); foot = h - 4; b = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2'])
    for y in range(foot - 7, foot + 1): [p.px(12 + q, y, b[4 if q < -3 else 3 if q < 3 else 2] if (q * 5 + y) % 8 else b[1], 1) for q in range(-8, 9)]
    disc(p, 12, foot - 7, 8.6, 3, lambda u, v: b[5 if .4 < u * u + v * v < .62 else 4], 1); jar(p, 12, foot - 6, 'magic_blue', part=3, big=True); return fin(p, {1: b[0], 3: INK[0]}, {1: b[1]})
def jar_net():
    w, h = 26, 48; p = Pic(w, h); foot = h - 4; curve(p, [(8, foot), (10, foot - 20), (13, foot - 32)], 2.4, 2, WD[:6], 1); g = rr(['cloth_white:1', 'cloth_white:2', 'cloth_white:4'])
    for a in np.linspace(0, 6.283, 60): p.px(14 + 8 * math.cos(a), foot - 36 + 5 * math.sin(a), IRON[4], 2)
    for y in range(14):
        hw = 7.4 * (1 - (y / 15) ** 2)
        for q in range(-int(hw), int(hw) + 1): (q + y) % 3 == 0 and p.px(15 + q + y * .3, foot - 34 + y, g[2 if q < 0 else 1], 3); (q - y) % 3 == 0 and p.px(15 + q + y * .3, foot - 34 + y, g[1], 3)
    return fin(p, {1: WD[0], 2: IRON[0], 3: g[0]})


DIG = {1: ['.#.', '##.', '.#.', '.#.', '###'], 2: ['##.', '..#', '.#.', '#..', '###'], 3: ['##.', '..#', '.#.', '..#', '##.']}
def snail(n, k=0):
    """One of the runners. The race began on Monday."""
    w, h = 48, 36; p = Pic(w, h); foot = h - 4; sh = rr([['wood_dark:0', 'cloth_brown:1', 'fur_fox:2', 'fur_fox:3', 'fur_fox:4', 'wheat:4'], ['leaf_teal:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'leaf_teal:4'], ['cloth_purple:0', 'cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2', 'cloth_pink:3', 'cloth_pink:4']][n - 1]); b = rr(['reed:0', 'reed:1', 'reed:2', 'reed:3', 'reed:4']); st = [0, 1, 2, 1][k]
    for x in range(5, 37 + st):                                               # the foot of it
        t = (x - 5) / (32 + st); hh = 3 + 3.4 * math.sin(min(1, t * 1.6) * 1.57); [p.px(x, foot - q, b[4 if q > hh - 1.4 and x < 34 else 3 if q > 1 else 2], 1) for q in range(int(hh) + 1)]
    curve(p, [(33, foot - 4), (39 + st, foot - 6), (39 + st, foot - 15)], 6.4, 5, b, 1); disc(p, 39.6 + st, foot - 15, 3.8, 3.4, lambda u, v: b[4 if u + v < .1 else 3], 1)
    for d, l in ((-1, 8), (2, 7)): curve(p, [(39 + d + st, foot - 17), (41 + d * 1.6 + st, foot - 17 - l)], 1.4, 1.2, b, 1); disc(p, 41.4 + d * 1.6 + st, foot - 18 - l, 1.7, 1.7, lambda u, v: INK[0] if u > -.2 and v > -.4 else b[4], 1)
    p.px(41 + st, foot - 13, b[0], 1); p.px(42 + st, foot - 13, b[0], 1)
    cx, cy = 20, foot - 15
    def shell(u, v):
        q = math.hypot(u, v); a = math.atan2(v, u); sp = (q * 2.6 - a / 6.283) % 1; d = -.6 * u - .7 * v; s = 5 if d > .62 else 4 if d > .2 else 3 if d > -.25 else 2; return sh[1] if sp < .17 and q > .12 else sh[s]
    disc(p, cx, cy, 12.4, 11.6, shell, 2); cl = rr(['cloth_white:1', 'cloth_white:3', 'cloth_white:4']); poly(p, [(cx - 7, cy - 1), (cx + 7, cy - 2), (cx + 8, cy + 9), (cx - 7, cy + 10)], lambda x, y: cl[2 if x < cx + 4 else 1], 3)
    for j, row in enumerate(DIG[n]):
        for i, ch in enumerate(row): ch == '#' and box(p, cx - 3 + i * 2, cy - 0 + j * 1.8, cx - 1 + i * 2, cy + 2 + j * 1.8, rr(['cloth_red:1'])[0], 3)
    return fin(p, {1: b[0], 2: sh[0], 3: cl[0]})
def snail_gate():
    """The finish."""
    w, h = 84, 74; p = Pic(w, h); foot = h - 4
    for x in (8, 74): curve(p, [(x, foot), (x + 1, foot - 30), (x, foot - 62)], 4, 3.4, WD[:6], 1); disc(p, x + .5, foot - 63, 3.4, 3.4, lambda u, v: rr(['gold:4', 'gold:3', 'gold:1'])[0 if u + v < -.4 else 1 if u + v < .5 else 2], 2)
    a = rr(['cloth_white:4', 'cloth_black:1', 'cloth_white:2', 'cloth_black:0'])
    for x in range(10, 74):
        y0 = foot - 58 + 5 * math.sin((x - 10) / 64 * 3.14)
        for q in range(16): c = ((x - 10) // 5 + q // 4) % 2; p.px(x, y0 + q, a[c + (2 if (x // 9) % 3 == 2 else 0)], 3)
    for i in range(8): x = 14 + i * 7.6; y = foot - 41 + 5 * math.sin((x - 10) / 64 * 3.14); col = ['cloth_red', 'cloth_yellow', 'cloth_teal'][i % 3]; poly(p, [(x, y), (x + 6, y), (x + 3, y + 7)], lambda X, Y: rr([col + ':3'])[0] if X < x + 3 else rr([col + ':2'])[0], 4)
    return fin(p, {1: WD[0], 2: rr(['gold:0'])[0], 3: a[3], 4: INK[0]}, {1: WD[1]})


def duck(p, x, foot, c, d=1, part=3, hat=False):
    """c: body dark, body, body light, head, head light."""
    bk = rr(['cloth_orange:2', 'cloth_orange:3']); X = lambda q: x + d * q
    disc(p, x, foot - 4.4, 7, 4.6, lambda u, v: c[2] if v < -.3 and u * d < .3 else c[1] if v < .45 else c[0], part)
    for k in range(3): p.px(X(-7 - k), foot - 6 - k, c[1], part); p.px(X(-6 - k), foot - 6 - k, c[1], part)
    disc(p, X(-1), foot - 5, 4, 2.4, lambda u, v: c[0] if v > .2 else c[1], part); box(p, X(4) - 1, foot - 10, X(4) + 2, foot - 5, c[3], part); disc(p, X(5), foot - 11.4, 3.4, 3.2, lambda u, v: c[4] if u + v < -.2 else c[3], part); [p.px(X(8 + q), foot - 11 + (q > 1), bk[1 if q < 2 else 0], part) for q in range(4)]; [p.px(X(8 + q), foot - 10, bk[0], part) for q in range(3)]; p.px(X(6), foot - 12, INK[0], part)
    if hat: hc = rr(['cloth_navy:1', 'cloth_navy:3', 'gold:3']); box(p, X(5) - 4, foot - 15, X(5) + 5, foot - 14, hc[0], part); box(p, X(5) - 3, foot - 18, X(5) + 4, foot - 15, hc[1], part); box(p, X(5) - 3, foot - 16, X(5) + 4, foot - 15, hc[2], part)
DUCKS = [['cloth_brown:1', 'cloth_brown:3', 'cloth_brown:4', 'leaf_dark:2', 'leaf_dark:4'], ['cloth_white:1', 'cloth_white:3', 'cloth_white:4', 'cloth_white:3', 'cloth_white:4'], ['cloth_yellow:1', 'cloth_yellow:3', 'cloth_yellow:4', 'cloth_yellow:3', 'cloth_yellow:4']]


def duck_ferry():
    """The ten o'clock boat. It is full."""
    w, h = 114, 72; p = Pic(w, h); foot = h - 9; curve(p, [(2, foot - 34), (57, foot - 26), (112, foot - 35)], 1.4, 1.4, rr(['wood_dark:0', 'straw:1', 'straw:2']), 6)
    for i in range(5):                                                       # logs, end on to you
        for x in range(10 + i % 2, 104 - i % 2):
            for q in range(4): p.px(x, foot - 13 + i * 3.4 + q, WD[[5, 4, 3, 1][q] - (1 if (x * 3 + i * 11) % 29 < 4 else 0)], 1)
    for x in (18, 92): box(p, x, foot - 14, x + 4, foot + 4, WD[2], 1); box(p, x, foot - 14, x + 1, foot + 4, WD[5], 1)
    for x in (24, 88): curve(p, [(x, foot - 12), (x + 1, foot - 42)], 3.6, 3, WD[:6], 2)
    box(p, 22, foot - 45, 92, foot - 42, WD[5], 2); box(p, 22, foot - 42, 92, foot - 41, WD[2], 2); br = rr(['brass:1', 'brass:3', 'brass:5']); curve(p, [(82, foot - 41), (82, foot - 38)], 1.2, 1.2, WD[:6], 2); poly(p, [(80, foot - 38), (85, foot - 38), (87, foot - 31), (78, foot - 31)], lambda x, y: br[2 if x < 81 else 1 if x < 85 else 0], 5)
    for i, (x, s) in enumerate(((34, 1), (47, 0), (60, 1), (72, 2))): duck(p, x, foot - 9 + (i % 2) * 3, rr(DUCKS[s]), 1, 3 + i % 2)
    duck(p, 96, foot - 7, rr(DUCKS[0]), 1, 4, True); p.outline({1: WD[0], 2: WD[0], 3: INK[1], 4: INK[1], 5: br[0], 6: WD[0]}, {}); return waterline(arr(p), foot + 3, seed=7)
def duck_line():
    """Those who are waiting for the next one."""
    w, h = 62, 24; p = Pic(w, h); foot = h - 4
    for i, s in enumerate((2, 2, 2)): c = rr(DUCKS[s]); x = 9 + i * 13; disc(p, x, foot - 3, 4.4, 3.2, lambda u, v: c[2] if v < 0 else c[1], 3); disc(p, x + 3, foot - 7, 2.7, 2.6, lambda u, v: c[4] if u + v < 0 else c[3], 3); p.px(x + 6, foot - 7, rr(['cloth_orange:2'])[0], 3); p.px(x + 7, foot - 7, rr(['cloth_orange:2'])[0], 3); p.px(x + 4, foot - 8, INK[0], 3)
    duck(p, 50, foot, rr(DUCKS[1]), 1, 4); return fin(p, {3: INK[1], 4: INK[1]})
def duck_post():
    w, h = 20, 52; p = Pic(w, h); foot = h - 7; curve(p, [(9, foot + 2), (10, foot - 24), (9, foot - 40)], 4.4, 3.6, WD[:6], 1); [p.px(5 + q, foot - 33 + e, rr(['straw:2', 'straw:0'])[e % 2], 2) for q in range(9) for e in range(4)]; return waterline(fin(p, {1: WD[0], 2: WD[0]}, {1: WD[1]}), foot, seed=2)


def mud_piano():
    """How it got here is anybody's guess. The frogs know two songs on it."""
    w, h = 92, 82; p = Pic(w, h); foot = h - 5; cx, cy = 44, foot + 8; an = -.13; c = rr(['wood_dark:0', 'rust:0', 'wood_dark:2', 'cloth_brown:1', 'wood:1', 'wood:2', 'wood:4']); iv = rr(['cloth_white:1', 'cloth_white:3', 'cloth_white:4']); f = field(200, 200, 5, 5)
    def body(u, v):
        if abs(u) > 31: return None
        if 54 <= v < 58: return c[6 if v > 56.4 else 5 if u < 20 else 3]                      # the lid
        if abs(u) > 29: return None
        if 34 <= v < 54:                                                     # its front, with two carved panels
            if abs(u) > 26.4: return c[5 if u < 0 else 2]
            q = abs(abs(u) - 13.4); return c[1] if (9.6 < q < 10.8 and 37 < v < 51) or (abs(v - 37.4) < .7 or abs(v - 50.6) < .7) and q < 10.6 else c[4 if u + v * .6 < 25 else 3]
        if 28 <= v < 34: return None
        if 10 <= v < 28: return c[1] if abs(u) > 26.6 or abs(v - 24) < .7 else c[3 if (v * 3 + u) % 40 < 34 else 2]
        return None
    at = turned(p, cx, cy, an, body, -32, 32, 0, 59)
    def keys(u, v):                                                         # the keyboard, out in front
        if abs(u) > 31: return None
        if v < 25.4: return c[5 if v > 23.6 else 3 if v > 21 else 1]
        if abs(u) > 28: return c[6 if v > 30.6 else 4]
        k = (u + 28) % 3.5; bl = int((u + 28) // 3.5) % 7 in (0, 1, 3, 4, 5); gone = int((u + 28) // 3.5) in (4, 11)
        if v > 32.4: return c[1]
        if gone: return c[0]
        if bl and k > 2.3 and v > 28.4 or bl and k < .6 and v > 28.4 and u > -27: return INK[0]
        return iv[0] if k < .5 else iv[2 if v < 28 else 1]
    turned(p, cx, cy, an, keys, -32, 32, 20, 34, 2)
    for u in (-28, 26): turned(p, cx, cy, an, lambda a, b: c[4 if a < u + 1 else 2], u, u + 3.6, 6, 21, 2)
    pa = rr(['ui_paper:2', 'ui_paper:4', 'ink:2']); turned(p, cx, cy, an, lambda a, b: pa[2] if (b - 37) % 3 < .9 and abs(a) < 6.4 else pa[1 if a < 4 else 0], -8, 8, 36, 49, 3)      # the music, still open at the page
    for u in (-24, 24):                                                     # two candles
        x, y = at(u, 58); box(p, x - 1, y - 7, x + 2, y, iv[2], 4); g = rr(['fire:3', 'fire:4', 'fire:5']); p.px(x, y - 8, g[1], 5); p.px(x, y - 9, g[2], 5); p.px(x, y - 10, g[1], 5); p.px(x, y - 11, g[0], 5); p.px(x + 1, y - 9, g[1], 5); [p.px(x - 1 + (q % 3), y - 5 + q, iv[1], 4) for q in range(4)]
    g = rr(['leaf_dark:0', 'leaf_dark:2', 'leaf_dark:3', 'leaf:4', 'leaf:5']); pk = rr(['petal_violet:1', 'petal_violet:2', 'petal_violet:4', 'petal_yellow:3'])
    for u, l, d in ((-9, 13, -3), (-5, 17, 0), (0, 14, 3), (4, 18, 5), (8, 11, 8)): x, y = at(u, 57); curve(p, [(x, y), (x + d * .4, y - l * .6), (x + d, y - l)], 1.8, 1.2, g, 6)
    for u, l, d in ((-5, 17, 0), (4, 18, 5), (-9, 13, -3)): x, y = at(u, 57); x += d; y -= l; [p.px(x + a, y + b, pk[s], 7) for a, b, s in ((0, -2, 2), (-1, -1, 2), (1, -1, 1), (-2, 0, 1), (2, 0, 0), (0, 0, 3), (0, -1, 2), (-1, 0, 1), (1, 0, 1), (0, 1, 0))]
    for y in range(h):
        for x in range(w):
            if p.z[y, x] in (1, 2) and p.a[y, x, 3] and y > foot - 24 and f[y, x] > .60: p.px(x, y, MOSS[2 if f[y, x] > .72 else 1], p.z[y, x])
    mud_foot(p, 4, w - 6, foot, 3, 9); return fin(p, {1: c[0], 2: c[0], 3: pa[0], 4: c[0], 5: FIRE[1], 6: g[0], 7: pk[0], 9: MUD[0]})


CROC = rr(['grass_forest:0', 'leaf_dark:1', 'leaf_dark:2', 'cloth_green:1', 'cloth_green:2', 'skin_goblin:2', 'skin_goblin:3', 'skin_goblin:4'])
BELLY = rr(['straw:1', 'straw:2', 'straw:3', 'straw:4'])
GUM = rr(['berry:0', 'cloth_red:1', 'petal_red:2', 'cloth_pink:2', 'cloth_pink:3', 'cloth_pink:4'])
IVORY = rr(['stone_warm:1', 'cloth_white:2', 'cloth_white:4', 'petal_white:4'])
def spline(P, x):
    """A smooth line through points that go from left to right: its height at x."""
    i = max(k for k in range(len(P) - 1) if k == 0 or x >= P[k][0]); a, b = P[i], P[i + 1]; n = len(P) - 1; g = lambda j: (P[min(n, j + 1)][1] - P[max(0, j - 1)][1]) / (P[min(n, j + 1)][0] - P[max(0, j - 1)][0]); d = b[0] - a[0]; t = min(1, max(0, (x - a[0]) / d))
    return (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * g(i) * d + (-2 * t ** 3 + 3 * t * t) * b[1] + (t ** 3 - t * t) * g(i + 1) * d
def tooth(p, x, y, c, l=6, w=3, d=1, part=7):
    """One tooth, its root at x, y; d 1 points down, -1 up."""
    for e in range(l): n = max(1, w - (e * w) // l); [p.px(x - n // 2 + q, y + d * e, c[3 if q == 0 else 1 if q == n - 1 and n > 1 else 2], part) for q in range(n)]
def patient(k=0):
    """A crocodile with a toothache, his chin on a cushion and a post between his jaws so that he cannot change his mind. His tail and his front foot are nervous."""
    w, h = 176, 94; p = Pic(w, h); foot = h - 6; C = CROC; sw = [0, 2, 4, 5, 3, 1][k]; shut = k in (3, 4); tap = [0, 0, 3, 0, 3, 0][k]; f = field(w, h, 4, 5)
    T = curve(p, [(66, foot - 12), (30, foot + 4), (3 + sw, foot - 4), (11 + sw * 1.5, foot - 34)], 25, 2.2, C, 1)                                      # the tail, lying in the mud and curling up at its end
    for i in range(int(len(T) * .22), len(T) - 8, 11):
        x, y = T[i]; a, b = T[i - 5], T[i + 5]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; r = (25 - 22.8 * i / len(T)) / 2; s = 3 if i < len(T) * .72 else 2
        for e in range(s): [p.px(x + nx * (r + e - .5) + (q if abs(ny) > .5 else 0), y + ny * (r + e - .5) + (0 if abs(ny) > .5 else q), C[7 if e and q <= 0 else 5], 1) for q in range(-1 + e // 2, 2 - (e + 1) // 2)]
    top = [(46, foot - 21), (54, foot - 27), (68, foot - 33), (88, foot - 35), (104, foot - 40), (120, foot - 50)]; bot = [(46, foot), (62, foot + 1), (90, foot), (104, foot - 7), (120, foot - 19)]
    for x in range(46, 121):                                                 # the body
        a, b = spline(top, x), spline(bot, x)
        for y in range(int(a), int(b) + 1):
            v = (y - a) / max(1, b - a) + (f[y, x] - .5) * .08; s = 7 if v < .06 else 6 if v < .17 else 5 if v < .34 else 4 if v < .55 else 3 if v < .72 else 2
            if v > .80 and x > 62: c = BELLY[2 if v < .87 else 1 if v < .95 else 0]; c = BELLY[max(0, BELLY.index(c) - 1)] if (x + int((y - a) * .4)) % 7 == 0 else c
            else: q = (x + (int(y - a) // 6) * 4) % 8; c = C[s + 1 if s < 6 and v > .12 and q in (1, 2, 3) and int(y - a) % 6 == 2 else max(1, s - 1) if v > .12 and q in (2, 3, 4) and int(y - a) % 6 == 3 else s]       # scales, each a glint over a shade
            p.px(x, y, c, 1)
    for i, x in enumerate(range(52, 104, 8)): y = spline(top, x); [p.px(x + q, y - e, C[7 if e and q <= 0 else 5], 1) for e in range(4) for q in range(-2 + (e + 1) // 2, 3 - (e + 1) // 2)]                 # the ridge of his back
    def paw(x, y, lift, l):
        curve(p, [(x, y - 3 - lift), (x + l * .5, y - 3.4 - lift), (x + l, y - 1.6 - lift)], 6.4, 5, C[:7], 2)
        for q in range(3): X, Y = x + l + 1 + [1, 2, 0][q], y - 4 - lift + q * 2; [p.px(X + e, Y + (e > 1), IVORY[3 - e // 2 - (q > 1)], 7) for e in range(3)]
    disc(p, 57, foot - 11, 14, 12, lambda u, v: C[7 if u + v < -1.05 else 6 if u + v < -.62 else 5 if u + v < -.12 else 4 if u + v < .42 else 3], 2); paw(58, foot + 1, 0, 14)      # hind leg
    curve(p, [(92, foot - 20), (90, foot - 11), (94, foot - 4 - tap * .6)], 13, 8, C, 2); paw(93, foot + 1, tap, 12)                                                      # front leg
    # a cushion for his chin, on a sawn-off stump
    st = rr(['bark_dark:0', 'bark_dark:1', 'bark:2', 'bark:3', 'bark:4', 'wood_light:3']); ru = rr(['cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:3', 'cloth_red:4']); go = rr(['gold:1', 'gold:3', 'gold:5'])
    for y in range(foot - 5, foot + 2): [p.px(x, y, st[4 if x < 133 else 3 if x < 148 else 1 if x % 5 == 0 else 2], 3) for x in range(126 - (y > foot - 2), 160 + (y > foot - 2))]
    disc(p, 143, foot - 9, 21, 6, lambda u, v: ru[4 if v < -.2 and u < .1 else 3 if v < .25 else 2 if v < .7 else 1], 3)
    for x in (121, 164): [p.px(x + q, foot - 9 + e, go[2 if e < 2 else 1 if e < 5 else 0], 3) for q in range(-1, 2) for e in range(6) if e < 5 or q != 0]
    hx, hy = 118, foot - 30; up = lambda t: (hx + 41 * t, hy - 3 - 35 * t + 5 * math.sin(t * 3.14)); lo = lambda t: (hx + 47 * t, hy + 5 + 3 * math.sin(t * 3.14) - 1.5 * t)                                 # the corner of his mouth, and both lines of gum from there
    poly(p, [(hx - 5, hy - 6), up(.3), up(.62), (hx + 21, hy - 6), lo(.7), lo(.3), (hx - 5, hy + 6)], lambda x, y: GUM[0 if x < hx + 6 else 1 if x < hx + 16 else 2], 4)
    curve(p, [(hx + 5, hy + 4), (hx + 22, hy - 6), (hx + 36, hy + 2)], 6.4, 4.4, GUM[1:], 4)                                                                        # his tongue
    curve(p, [(hx - 10, hy + 6), (hx + 16, hy + 13), (hx + 35, hy + 12), (hx + 50, hy + 5)], 13, 7, C, 5)                                                              # lower jaw
    for x in range(hx - 6, hx + 50):
        ys = [y for y in range(h) if p.z[y, x] == 5]
        if ys: [p.px(x, y, BELLY[2 if y < ys[-1] else 1], 5) for y in ys[-3:]]
        if x > hx + 1 and x < hx + 48: y = lo((x - hx) / 47)[1]; p.px(x, y, GUM[4], 5); p.px(x, y + 1, GUM[3], 5)
    for i in range(6):                                                         # his teeth; the third is the trouble
        x, y = lo(.15 + i * .15); bad = i == 2; tooth(p, x, y, rr(['ink:1', 'wood_dark:0', 'wood_dark:2', 'bark:4']) if bad else IVORY, 9 if bad else 6, 5 if bad else 3, -1)
        if bad: bx, by = x, y - 9; [p.px(x + q, y + e, GUM[2], 5) for q in range(-3, 4) for e in range(2)]
    a, b = lo(.91), up(.93); curve(p, [(a[0] + 1, a[1] + 1), (a[0], (a[1] + b[1]) / 2), (b[0] + 4, b[1] - 3)], 4.6, 4.6, WD, 8); [p.px(a[0] + 1 + e, a[1] + g, WD[5 if g == 0 else 1], 8) for e in range(-4, 5) for g in range(2)]      # the post
    curve(p, [(hx - 16, hy - 3), (hx + 6, hy - 19), (hx + 24, hy - 30), (hx + 43, hy - 44)], 19, 9, C, 6); disc(p, hx + 41, hy - 45, 7.4, 6.4, lambda u, v: C[7 if u + v < -.6 else 6 if u + v < 0 else 5 if u + v < .6 else 4], 6); [p.px(hx + 42 + q, hy - 48 + e, C[1], 6) for q, e in ((0, 0), (1, 0), (1, 1), (2, 1))]      # upper jaw, his nose at the end of it
    for t in (.30, .46, .62, .78): x, y = hx + 41 * t - 5, hy - 12 - 35 * t; [p.px(x + q, y + q * 0 + e, C[7 if e == 0 else 4], 6) for q in range(3) for e in range(2)]                                                         # bumps along it
    for t in np.linspace(.05, .98, 80): x, y = up(t); [p.px(x + e * .7, y - 1 + e, GUM[4 - e], 6) for e in range(2)]
    for i in range(5): x, y = up(.13 + i * .165); [p.px(x + 1 + q + e * .5, y + e, IVORY[3 if q == 0 else 1 if q == max(1, 3 - e // 2) - 1 else 2], 7) for e in range(6) for q in range(max(1, 3 - e // 2))]
    ex, ey = hx - 7, hy - 20; disc(p, ex, ey, 10, 9, lambda u, v: C[7 if u + v < -.8 else 6 if u + v < -.25 else 5 if u + v < .4 else 4], 9); Y = rr(['ink:0', 'gold:2', 'petal_yellow:3', 'petal_yellow:4'])                  # his eye on its mound, and a brow that slants the worried way
    if shut:
        for q in range(9): p.px(ex - 3 + q, ey + 1 + (2 if q in (3, 4, 5) else 1 if q in (1, 2, 6, 7) else 0), Y[0], 9); p.px(ex - 3 + q, ey + (2 if q in (3, 4, 5) else 1 if q in (1, 2, 6, 7) else 0), C[2], 9)
        for q in range(3): p.px(ex + 7 + q, ey - 1 - q // 2, C[1], 9)
    else: disc(p, ex + 1.5, ey + 1, 6, 6, lambda u, v: C[2] if u * u + v * v > .80 else Y[3 if v < .30 else 2], 9); disc(p, ex + 3.6, ey + 2.6, 2.1, 2.6, lambda u, v: Y[0], 9); p.px(ex + 3, ey + 1, IVORY[3], 9)
    for q in range(9): [p.px(ex - 2 + q, ey - 5 - q * .5 + e, C[1 if e else 2], 9) for e in range(2) if e or shut]
    te = rr(['magic_blue:2', 'magic_blue:3', 'magic_blue:4']); dy = [9, None, None, 0, 1, 5][k]
    if dy is not None: x, y = ex + 4, ey + 6 + dy; p.px(x, y - 1, te[2], 10); [p.px(x + q, y + e, te[2 if q < 1 else 1], 10) for q in range(-1, 2) for e in range(2)]; p.px(x, y + 2, te[1], 10)
    if shut: ye = rr(['petal_yellow:2', 'petal_yellow:4']); [p.px(bx + dx * e, by - 1 + dy_ * e, ye[e % 2], 13) for dx, dy_ in ((-1, -1), (0, -1.3), (1, -1)) for e in range(2, 5)]                                              # it hurts
    cw = rr(['cloth_white:1', 'cloth_white:3', 'cloth_white:4']); cb = rr(['cloth_blue:2', 'cloth_blue:3'])                                                              # a clean bib, tied behind his neck
    def bib(x, y): on = ((x + y // 7) // 4) % 2 + (y // 4) % 2; return cb[1 if x < 110 else 0] if on == 2 else cw[1] if on == 1 or x > 114 else cw[2]
    poly(p, [(100, foot - 38), (115, foot - 26), (120, foot - 14), (111, foot - 7), (101, foot - 10), (97, foot - 24)], bib, 11); curve(p, [(96, foot - 43), (101, foot - 36), (116, foot - 24)], 3.6, 3, cw, 11)
    for d in ((-7, -4), (-7, 3)): curve(p, [(97, foot - 42), (97 + d[0] * .6, foot - 43 + d[1]), (97 + d[0], foot - 39 + d[1] * 1.4)], 3.6, 2.6, cw, 11)
    p.outline({1: C[0], 2: C[0], 3: st[0], 4: GUM[0], 5: C[0], 6: C[0], 7: IVORY[0], 8: WD[0], 9: C[0], 10: te[0], 11: rr(['cloth_blue:1'])[0], 13: GUM[1]}, {1: C[1], 6: C[1], 9: C[1]}); return arr(p)
def molar(p, cx, cy, s=1., part=4, c=None):
    """A back tooth as they draw it on signs: two bumps, two roots."""
    c = c or IVORY; g = lambda u, v: c[3 if u + v < -.3 else 2 if u + v < .7 else 1]
    for d in (-1, 1): disc(p, cx + d * 3.4 * s, cy - 2 * s, 4.6 * s, 4.4 * s, g, part); curve(p, [(cx + d * 3.6 * s, cy), (cx + d * 4 * s, cy + 5 * s), (cx + d * 2.6 * s, cy + 9 * s)], 4.6 * s, 1.6, [c[1], c[1], c[2], c[3]], part)
    box(p, cx - 4 * s, cy - 4 * s, cx + 4 * s, cy + 3 * s, c[2], part); p.px(cx - 5 * s, cy - 3 * s, c[3], part)
def tooth_sign():
    w, h = 38, 58; p = Pic(w, h); foot = h - 4; curve(p, [(8, foot), (9, foot - 24), (8, foot - 48)], 4.6, 4, WD[:6], 1); curve(p, [(5, foot - 45), (18, foot - 47), (34, foot - 45)], 3.6, 3, WD[:6], 1); curve(p, [(9, foot - 34), (14, foot - 41), (19, foot - 45)], 2.6, 2.4, WD[:5], 1)
    for x in (17, 31): [p.px(x, foot - 43 + e, IRON[4 if e % 2 else 2], 2) for e in range(5)]
    te = rr(['cloth_teal:0', 'cloth_teal:1', 'cloth_teal:2', 'cloth_teal:3']); box(p, 13, foot - 38, 36, foot - 16, te[2], 3); box(p, 13, foot - 38, 36, foot - 37, te[3], 3); box(p, 13, foot - 38, 14, foot - 16, te[3], 3); box(p, 13, foot - 17, 36, foot - 16, te[1], 3); box(p, 35, foot - 38, 36, foot - 16, te[1], 3); molar(p, 24.5, foot - 29, 1.05); return fin(p, {1: WD[0], 2: INK[0], 3: te[0], 4: te[0]}, {1: WD[1]})
def tooth_jar():
    """What came out, in a jar on a crate. One of them shines."""
    w, h = 34, 48; p = Pic(w, h); foot = h - 4; gl = rr(['moss_fungal:3', 'leaf_teal:2', 'leaf_teal:3', 'leaf_teal:4']); go = rr(['gold:2', 'gold:4', 'gold:5'])
    box(p, 4, foot - 14, 30, foot + 1, WD[3], 1); [box(p, 4, y, 30, y + 1, WD[1], 1) for y in (foot - 9, foot - 4)]; [box(p, x, foot - 14, x + 3, foot + 1, WD[4], 1) for x in (4, 27)]; poly(p, [(4, foot - 14), (30, foot - 14), (28, foot - 19), (6, foot - 19)], lambda x, y: WD[5], 1)
    box(p, 7, foot - 35, 28, foot - 16, gl[1], 2); box(p, 7, foot - 35, 9, foot - 16, gl[3], 2); box(p, 26, foot - 35, 28, foot - 16, gl[2], 2)
    for n, (x, y) in enumerate(((10, -23), (16, -24), (22, -23), (11, -31), (16, -32), (22, -31))):                                                         # each: a crown and two roots, and a gap to the next
        c = [go[0], go[0], go[1], go[2]] if n == 5 else IVORY; box(p, x, foot + y, x + 4, foot + y + 4, c[2], 3); [p.px(x + q, foot + y, c[3], 3) for q in (0, 1)]; [p.px(x + 3, foot + y + e, c[1], 3) for e in range(1, 4)]; [p.px(x + q, foot + y + 4 + e, c[2 if q == 0 else 1], 3) for q in (0, 3) for e in range(2)]
    box(p, 6, foot - 39, 29, foot - 35, WD[4], 4); box(p, 6, foot - 39, 29, foot - 38, WD[5], 4); box(p, 15, foot - 41, 20, foot - 39, WD[5], 4); return fin(p, {1: WD[0], 2: gl[0], 3: gl[0], 4: WD[0]})
def tooth_brush():
    """A brush for him: as long as an oar, in a bucket of suds."""
    w, h = 32, 66; p = Pic(w, h); foot = h - 4; re = rr(['cloth_red:1', 'cloth_red:2', 'cloth_red:3', 'cloth_white:3', 'cloth_white:4']); c = IRON; su = rr(['cloth_white:2', 'foam:1', 'foam:2'])
    for k in range(50): x = 14 + k * .16; s = (k // 5) % 2; [p.px(x + q, foot - 10 - k, (re[4 if q == 0 else 3] if s else re[2 if q == 0 else 1 if q < 3 else 0]), 1) for q in range(4)]
    for k in range(15): x = 19.4 + k * .16; [p.px(x + 4 + q, foot - 42 - k, IVORY[3 if q < 2 else 2 if q < 6 else 1] if k % 3 else IVORY[1], 2) for q in range(7)]; [p.px(x + 2 + q, foot - 42 - k, rr(['cloth_blue:3', 'cloth_blue:2'])[q], 2) for q in range(2)]
    for y in range(foot - 15, foot + 1): v = (y - foot + 15) / 15; a = 10 - v * 2.6; [p.px(x, y, c[5 if x - 15 < -a * .55 else 4 if x - 15 < 0 else 3 if x - 15 < a * .6 else 2] if (y - foot) not in (-11, -3) else c[1], 3) for x in range(int(15 - a), int(15 + a) + 1)]
    for x, y, r in ((9, 0, 3.4), (14, -2, 3.8), (20, 0, 3.4), (5, 3, 2.6), (24, 2, 2.6)): disc(p, x, foot - 16 + y, r, r * .86, lambda u, v: su[2 if u + v < .1 else 1 if u + v < .8 else 0], 4)
    [p.px(26 + q, foot - 27 + e, su[2 if q + e < 5 else 1], 4) for q, e in ((1, 0), (2, 0), (3, 0), (0, 1), (4, 1), (0, 2), (4, 2), (0, 3), (4, 3), (1, 4), (2, 4), (3, 4), (1, 1))]; return fin(p, {1: re[0], 2: IVORY[0], 3: INK[0], 4: rr(['moss_fungal:4'])[0]})
def tooth_turtle():
    """Next, please. He has a cloth round his jaw, and all day."""
    w, h = 44, 44; p = Pic(w, h); foot = h - 4; g = rr(['grass_forest:1', 'cloth_green:1', 'cloth_green:2', 'skin_goblin:2', 'skin_goblin:3', 'skin_goblin:4']); s = rr(['wood_dark:0', 'bark:1', 'bark:3', 'bark:4', 'wheat:2', 'wheat:3']); cw = rr(['cloth_white:1', 'cloth_white:3', 'cloth_white:4'])
    box(p, 4, foot - 5, 34, foot - 2, WD[4], 1); box(p, 4, foot - 5, 34, foot - 4, WD[5], 1); [box(p, x, foot - 2, x + 4, foot + 1, WD[2], 1) for x in (7, 28)]                    # a bench
    disc(p, 17, foot - 14, 13, 11, lambda u, v: s[5 if u + v < -.9 else 4 if u + v < -.4 else 3 if u + v < .3 else 2], 2)
    for a in range(-2, 3): x = 17 + a * 5.4; [p.px(x + (y - foot + 14) * a * .10, y, s[1], 2) for y in range(foot - 23, foot - 5) if ((x - 17) / 13) ** 2 + ((y - foot + 14) / 11) ** 2 < .9]
    for y in (foot - 18, foot - 11): [p.px(x, y + abs(x - 17) * .10, s[1], 2) for x in range(5, 29) if ((x - 17) / 13) ** 2 + ((y - foot + 14) / 11) ** 2 < .94]
    disc(p, 17, foot - 6, 14, 2.6, lambda u, v: s[4 if v < 0 else 2], 2); [curve(p, [(x, foot - 6), (x + 2, foot - 2), (x + 3, foot + 1)], 5, 4.6, g, 3) for x in (9, 23)]
    curve(p, [(26, foot - 10), (30, foot - 13), (31, foot - 18)], 6.4, 6.4, g, 3); disc(p, 32, foot - 22, 8, 7.4, lambda u, v: g[5 if u + v < -.75 else 4 if u + v < -.1 else 3 if u + v < .6 else 2], 4)
    box(p, 34, foot - 25, 38, foot - 21, IVORY[3], 4); box(p, 35, foot - 23, 37, foot - 21, INK[0], 4); [p.px(33 + q, foot - 27 + (q < 3), g[1], 4) for q in range(6)]; [p.px(34 + q, foot - 18 - (1 if q in (1, 2) else 0), g[0], 4) for q in range(4)]                # a wide eye, a mouth turned down
    for y in range(foot - 30, foot - 13): x = 28.6 + ((y - foot + 22) / 8.) ** 2 * 1.2; [p.px(x + q, y, cw[2 if q == 0 else 1], 5) for q in range(4)]
    curve(p, [(30, foot - 30), (27, foot - 34), (23, foot - 35)], 3.4, 2.6, cw, 5); curve(p, [(31, foot - 30), (34, foot - 34), (38, foot - 34)], 3.4, 2.6, cw, 5); return fin(p, {1: WD[0], 2: s[0], 3: g[0], 4: g[0], 5: rr(['cloth_gray:1'])[0]})


def stuck_knight():
    """Sir Somebody, up to his belt. He has asked not to be hurried."""
    w, h = 56, 66; p = Pic(w, h); foot = h - 6; c = rr(['slate:0', 'steel:1', 'steel:2', 'steel:3', 'steel:4', 'steel:5']); cx = 27; go = rr(['gold:1', 'gold:3', 'gold:5']); re = rr(['cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:3', 'cloth_red:4'])
    disc(p, cx, foot - 13, 13, 14, lambda u, v: c[5 if u + v < -.9 else 4 if u + v < -.35 else 3 if u + v < .3 else 2], 1); [p.px(cx + q, foot - 6 + abs(q) * .1, go[1 if q < 3 else 0], 1) for q in range(-12, 13)]; [p.px(cx + q, foot - 5 + abs(q) * .1, go[0], 1) for q in range(-12, 13)]
    poly(p, [(cx - 6, foot - 24), (cx + 6, foot - 24), (cx + 5, foot - 8), (cx, foot - 5), (cx - 5, foot - 8)], lambda x, y: re[3 if x < cx else 2], 2); disc(p, cx, foot - 16, 3, 3, lambda u, v: go[2 if u + v < 0 else 1], 2)
    for d in (-1, 1): disc(p, cx + d * 13, foot - 21, 6, 5.4, lambda u, v: c[5 if u + v < -.6 else 4 if u + v < .1 else 2], 3); curve(p, [(cx + d * 14, foot - 18), (cx + d * 16, foot - 9), (cx + d * 5, foot - 9)], 6, 4.6, c, 3); disc(p, cx + d * 4, foot - 9, 3.4, 3, lambda u, v: c[5 if u + v < -.2 else 3], 3)            # arms folded
    disc(p, cx, foot - 33, 10, 10.6, lambda u, v: c[5 if u + v < -.95 else 4 if u + v < -.3 else 3 if u + v < .45 else 2], 4); box(p, cx - 6, foot - 36, cx + 7, foot - 28, INK[0], 4); sk = rr(['skin_2:2', 'skin_2:3']); box(p, cx - 5, foot - 35, cx + 6, foot - 28, sk[1], 4); box(p, cx + 3, foot - 35, cx + 6, foot - 28, sk[0], 4); [box(p, cx + d, foot - 33, cx + d + 2, foot - 30, INK[0], 4) for d in (-3, 2)]; box(p, cx - 4, foot - 29, cx + 5, foot - 27, rr(['hair_ginger:3'])[0], 4)
    box(p, cx - 8, foot - 39, cx + 9, foot - 36, c[5], 4); box(p, cx - 8, foot - 37, cx + 9, foot - 36, c[2], 4); curve(p, [(cx, foot - 43), (cx - 6, foot - 53), (cx - 15, foot - 47)], 5, 2.6, re, 5)
    k = rr(['cloth_black:0', 'cloth_black:1', 'cloth_black:3']); x, y = cx + 5, foot - 44; disc(p, x + 1, y - 3, 6, 4, lambda u, v: k[2 if v < -.4 and u < .2 else 1], 6); disc(p, x + 6, y - 8, 3.2, 3, lambda u, v: k[2 if u + v < -.3 else 1], 6); [p.px(x + 9 + q, y - 8 + (q > 1), go[0], 6) for q in range(3)]; p.px(x + 7, y - 9, rr(['cloth_white:4'])[0], 6); curve(p, [(x - 4, y - 3), (x - 11, y)], 3, 1.6, k, 6)      # a crow has made itself at home
    mud_foot(p, 3, w - 3, foot, 6, 7); return fin(p, {1: c[0], 2: re[0], 3: c[0], 4: c[0], 5: re[0], 6: k[0], 9: MUD[0]})
def knight_sword():
    w, h = 22, 46; p = Pic(w, h); foot = h - 4; c = rr(['slate:0', 'steel:2', 'steel:4', 'steel:5']); go = rr(['gold:1', 'gold:3', 'gold:5']); [p.px(10 + q + k * .08, foot - k, c[3 if q == 0 else 2 if q < 2 else 1], 1) for k in range(28) for q in range(4)]
    box(p, 6, foot - 31, 19, foot - 28, go[1], 2); box(p, 6, foot - 31, 19, foot - 30, go[2], 2); box(p, 11, foot - 38, 14, foot - 31, rr(['leather:2'])[0], 2); disc(p, 12.5, foot - 40, 2.6, 2.6, lambda u, v: go[2 if u + v < 0 else 1], 2); fl = [('petal_yellow:3', -5, 0), ('petal_white:3', -4, 4), ('petal_red:2', 0, 7), ('petal_white:3', 5, 5), ('petal_yellow:3', 6, 1)]; g = rr(['leaf_dark:2', 'leaf:4'])
    for a in np.linspace(-.3, 3.4, 26): p.px(12.5 + 7.4 * math.cos(a), foot - 27 + 7.6 * math.sin(a), g[int(a * 9) % 2], 3); p.px(12.5 + 6.6 * math.cos(a), foot - 27 + 6.6 * math.sin(a), g[0], 3)
    for q, dx, dy in fl: box(p, 12 + dx, foot - 27 + dy, 14 + dx, foot - 25 + dy, rr([q])[0], 4)
    mud_foot(p, 3, 20, foot, 6, 4); return fin(p, {1: c[0], 2: go[0], 3: g[0], 4: g[0], 9: MUD[0]})


# ==================================================================== Emberfall
def big_egg():
    """An egg as tall as you are, on warm stones, with a blanket somebody is still knitting."""
    w, h = 92, 90; p = Pic(w, h); foot = h - 5; cx = 46; c = rr(['cloth_teal:0', 'leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'leaf_teal:4', 'foam:2']); sp = rr(['cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2']); f = field(w, h, 4, 5); r = random.Random(5); cy = foot - 42
    for i in range(16): a = i / 16 * 6.283; (math.sin(a) < 0) and boulder(p, cx + 32 * math.cos(a), foot - 9 + 9 * math.sin(a), 7, 6, ROCK, i)
    spots = [(-.42, -.30, .17), (.10, -.55, .13), (.36, -.10, .19), (-.08, .02, .14), (-.55, .18, .13), (.05, -.82, .08), (.58, .22, .13), (-.28, -.66, .08), (.30, -.42, .08), (.12, .30, .15), (-.34, .44, .16)]
    def shell(u, v):
        uu = u / (1 - .20 * max(0, -v)); q = uu * uu + v * v
        if q > 1: return None
        d = -.58 * uu - .60 * v + .5 * math.sqrt(1 - q)
        for a, b, z in spots:
            if ((u - a) / z) ** 2 + ((v - b) / (z * .8)) ** 2 < 1: return sp[2 if d > .42 else 1 if d > .0 else 0]
        return c[6 if d > .93 else 5 if d > .70 else 4 if d > .38 else 3 if d > .06 else 2 if d > -.3 else 1]
    disc(p, cx, cy, 29, 37, shell, 2)
    st = [rr([k + ':0', k + ':1', k + ':2', k + ':3', k + ':4']) for k in ('cloth_red', 'cloth_yellow', 'cloth_white', 'cloth_orange')]           # the blanket: stripes, not finished
    for x in range(cx - 30, cx + 31):
        u = (x - cx) / 30; y0 = cy + 12 - 9 * (1 - u * u) + 5 * u; y1 = foot - 9 + 5 * (1 - u * u)
        for y in range(int(y0), int(y1) + 1): k = int(y - y0) // 5; s = 3 if u < -.2 else 2 if u < .55 else 1; s += (1 if (x + k) % 3 == 0 and u < .4 else 0); p.px(x, y, st[k % 4][s], 3)
        x % 3 == 0 and [p.px(x, y1 + 1 + q, st[1][3 - q % 2], 3) for q in range(3)]
    for i in range(10): a = .3 + i / 9 * 2.5; x, y = cx + 36 * math.cos(a), foot - 9 + 8 * math.sin(a); boulder(p, x, y + 5, 6.4, 5, ROCK, i + 20, seams=False); [p.px(x - 4 + q, y + 4, FIRE[4 if q % 3 else 3], 7) for q in range(8) if i % 2]
    return fin(p, {1: ROCK[0], 2: c[0], 3: st[0][0], 7: FIRE[1]}, {1: ROCK[1]})
def egg_yarn():
    """What the blanket is made from."""
    w, h = 34, 24; p = Pic(w, h); foot = h - 4
    for x, y, q, k in ((9, foot - 5, 6, 'cloth_red'), (21, foot - 4, 5, 'cloth_yellow'), (15, foot - 11, 5, 'cloth_white')): c = rr([k + ':0', k + ':1', k + ':2', k + ':3', k + ':4']); disc(p, x, y, q, q, lambda u, v: c[max(1, min(4, int(3.4 - 1.4 * (u + v)) - (1 if int((u * 1.2 + v) * 5 + 20) % 2 else 0)))], 2 if k != 'cloth_white' else 3)
    nd = rr(['wood_light:4', 'wood_light:2']); curve(p, [(4, 3), (18, foot - 7)], 1.4, 1.4, [WD[0], nd[1], nd[0], nd[0]], 4); curve(p, [(28, 2), (15, foot - 6)], 1.4, 1.4, [WD[0], nd[1], nd[0], nd[0]], 4); return fin(p, {2: INK[1], 3: INK[1], 4: WD[0]})


def ember_rod():
    """An iron rod in a stand, its line down in the fire. It has a bell on it, in case."""
    w, h = 92, 66; p = Pic(w, h); foot = h - 5; s = IRON
    for d in (-1, 1): curve(p, [(18, foot - 20), (18 + d * 7, foot - 8), (18 + d * 10, foot)], 2.6, 2.2, s, 1)
    curve(p, [(4, foot - 12), (18, foot - 22), (52, foot - 44), (80, foot - 50)], 3.4, 1.6, s, 2); disc(p, 13, foot - 16, 4.6, 4.6, lambda u, v: rr(['brass:4', 'brass:2', 'brass:1'])[0 if u + v < -.2 else 1 if u * u + v * v > .3 else 2], 3); ln = rr(['stone:4', 'fire:3', 'fire:4'])
    for k in range(50): y = foot - 50 + k; p.px(80 + .6 * math.sin(k * .3), y, ln[0 if k < 34 else 1 if k < 44 else 2], 4)
    b = rr(['brass:1', 'brass:3', 'brass:5']); poly(p, [(74, foot - 48), (78, foot - 48), (79, foot - 43), (73, foot - 43)], lambda x, y: b[2 if x < 75 else 1], 5); return fin(p, {1: s[0], 2: s[0], 3: s[0], 4: FIRE[0], 5: b[0]})
def emberfish(p, x, y, l, part=2, d=1, bones=False):
    c = rr(['fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']) if not bones else rr(['stone_warm:1', 'stone_warm:3', 'stone_warm:4', 'stone_warm:5', 'marble:4'])
    for k in range(int(l)):
        t = k / l; hh = 3.4 * math.sin(min(1, t * 1.5 + .12) * 3.14 * (.75 if t < .5 else .72)) if t < .74 else (t - .70) * 11
        for q in range(-int(hh), int(hh) + 1): (not bones or q == 0 or t < .22 or k % 3 == 0) and p.px(x + d * k, y + q, c[4 if q < 0 and t < .6 else 3 if q <= 0 else 2 if t < .7 else 1], part)
    p.px(x + d * 2, y - 1, INK[0], part)
def ember_catch():
    """A rack of what he has caught: some still glow, some are down to the bones."""
    w, h = 58, 50; p = Pic(w, h); foot = h - 4
    for x in (6, 50): [curve(p, [(x, foot - 38), (x + d * 3, foot - 18), (x + d * 5, foot)], 2.6, 2.4, IRON, 1) for d in (-1, 1)]
    box(p, 3, foot - 39, 55, foot - 37, IRON[4], 1); box(p, 3, foot - 37, 55, foot - 36, IRON[1], 1)
    for i, x in enumerate((13, 22, 31, 41)):
        [p.px(x, foot - 36 + k, IRON[3], 1) for k in range(4)]; q = Pic(24, 12); emberfish(q, 2, 5, 19 - i % 2 * 4, 2, 1, i in (1, 3)); q.outline({2: FIRE[0] if i % 2 == 0 else rr(['stone:0'])[0]}); im = np.rot90(q.a, 3); H, W_ = im.shape[:2]
        for yy in range(H):
            for xx in range(W_):
                if im[yy, xx, 3]: p.px(x - 6 + xx, foot - 33 + yy, tuple(int(v) for v in im[yy, xx, :3]), 3)
    return fin(p, {1: IRON[0], 3: INK[0]})
def ember_bucket():
    w, h = 24, 26; p = Pic(w, h); foot = h - 4
    for i, (x, a) in enumerate(((8, 0), (14, 1))): emberfish(p, x - 3 + i * 1, foot - 13 - i * 3, 12, 2)
    for y in range(foot - 11, foot + 1):
        hw = 8 - (y - foot + 11) * .22; [p.px(11 + q, y, IRON[4 if q < -hw * .5 else 3 if q < hw * .3 else 2] if y not in (foot - 11, foot - 4) else IRON[5 if q < 2 else 3], 1) for q in range(-int(hw), int(hw) + 1)]
    for a in np.linspace(3.3, 6.1, 30): p.px(11 + 8 * math.cos(a), foot - 11 + 9 * math.sin(a) * 1.2, IRON[4], 3)
    return fin(p, {1: IRON[0], 2: FIRE[0], 3: IRON[0]})


GL = {'blue': ['magic_blue:0', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4'], 'pink': ['magic_pink:0', 'magic_pink:1', 'magic_pink:2', 'magic_pink:3', 'magic_pink:4'], 'gold': ['magic_gold:0', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4'], 'green': ['magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4'], 'teal': ['magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4'], 'violet': ['magic_violet:0', 'magic_violet:1', 'magic_violet:2', 'magic_violet:3', 'magic_violet:4']}
def petal(p, x, y, a, l, wd, c, part):
    """One petal of glass: thin, clear, bright along its edge."""
    ca, sa = math.cos(a), math.sin(a)
    for yy in range(int(-l - 2), int(l + 3)):
        for xx in range(int(-l - 2), int(l + 3)):
            u, v = xx * ca + yy * sa, -xx * sa + yy * ca
            if 0 <= u <= l: hw = wd * math.sin(max(.06, u / l) ** .8 * 3.0); e = abs(v) / max(.4, hw)
            else: continue
            if e <= 1: p.px(x + xx, y + yy, c[4 if e > .62 and v < 0 or (u > l * .8 and e < .7) else 3 if e > .7 else 2 if e > .3 else 1], part)
def glass_lily():
    """A lily of blown glass, taller than a man, and lit from inside."""
    w, h = 84, 104; p = Pic(w, h); foot = h - 5; g = rr(GL['green']); k = rr(GL['pink']); v = rr(GL['violet']); go = rr(GL['gold']); cx = 42; P = curve(p, [(cx - 4, foot), (cx + 6, foot - 26), (cx - 2, foot - 58)], 4, 3, [g[0], g[1], g[2], g[3], g[4]], 1)
    for (x, y, a, l, wd) in ((cx - 1, foot - 6, -2.5, 34, 5.4), (cx, foot - 8, -.62, 33, 5.4), (cx + 2, foot - 18, -2.3, 25, 4.4)): petal(p, x, y, a, l, wd, g, 2)
    x, y = P[-1]
    for i, a in enumerate((-2.72, -.42, -2.18, -.96, -1.57)): petal(p, x, y - 2, a, 35 if i < 4 else 37, 9.6, k if i % 2 == 0 or i == 4 else v, 3 + i)
    for a in (-1.95, -1.57, -1.2): curve(p, [(x, y - 6), (x + 15 * math.cos(a), y - 6 + 15 * math.sin(a))], 1.4, 1.2, go, 9); q = (x + 17 * math.cos(a), y - 6 + 17 * math.sin(a)); disc(p, *q, 2.2, 2.2, lambda a_, b_: go[4 if a_ + b_ < .3 else 3], 9)
    for q in range(3): boulder(p, cx - 10 + q * 9, foot + 1, 5, 3.4, ROCK, 3 + q, part=10, seams=False)
    return fin(p, {10: ROCK[0], 1: g[0], 2: g[0], 3: k[0], 4: k[0], 5: k[0], 6: v[0], 7: k[0], 9: go[0]})
def glass_bloom(i):
    w, h = 26, 38; p = Pic(w, h); foot = h - 4; g = rr(GL['green']); c = rr(GL[['blue', 'gold', 'pink', 'teal', 'violet'][i]]); go = rr(GL['gold' if i != 1 else 'pink']); P = curve(p, [(12, foot), (14 - i % 3, foot - 10), (13, foot - 20)], 1.8, 1.6, g, 1); petal(p, 12, foot - 2, -2.4, 10, 2.4, g, 2); petal(p, 13, foot - 4, -.7, 10, 2.4, g, 2); x, y = P[-1]
    if i % 3 == 0: [petal(p, x, y, a, 11, 3.2, c, 3) for a in (-2.7, -.44, -1.57)]                                   # a tulip
    elif i % 3 == 1:
        for a in range(8): petal(p, x, y - 4, a / 8 * 6.283, 8, 2.2, c, 3)
        disc(p, x + .5, y - 4 + .5, 2.6, 2.6, lambda u, v: go[4 if u + v < 0 else 3], 4)
    else: [disc(p, x + dx, y + dy, 3.4, 3.8, lambda u, v: c[4 if u + v < -.6 else 3 if u + v < .2 else 2 if u + v < .7 else 1], 3) for dx, dy in ((-3, 1), (4, -2), (-2, -6), (3, -9), (0, -13))]
    return fin(p, {1: g[0], 2: g[0], 3: c[0], 4: go[0]})
def glass_kiln():
    """The glassblower's kiln: a beehive of clay with a red eye."""
    w, h = 56, 60; p = Pic(w, h); foot = h - 4; c = rr(['rust:0', 'clay:1', 'clay:2', 'clay:3', 'clay:4', 'clay:5']); cx = 26
    for y in range(foot - 40, foot + 1):
        t = (foot - y) / 40; hw = 22 * math.sqrt(max(0, 1 - t ** 2.4))
        for x in range(int(cx - hw), int(cx + hw) + 1): e = (x - cx) / max(1, hw); s = 5 if e < -.62 and t > .2 else 4 if e < -.2 else 3 if e < .4 else 2 if e < .78 else 1; k = (foot - y) // 6; s = max(1, s - 1) if (foot - y) % 6 == 0 or (x + k % 2 * 5) % 11 == 0 else s; p.px(x, y, c[s], 1)
    box(p, cx - 5, foot - 47, cx + 6, foot - 38, c[3], 1); box(p, cx - 6, foot - 48, cx + 7, foot - 46, c[5], 1); disc(p, cx, foot - 13, 9.4, 10.4, lambda u, v: c[5 if u + v < .2 else 2] if u * u + v * v > .68 else None, 2)
    for y in range(foot - 21, foot - 4):
        for x in range(cx - 8, cx + 9):
            u, v = (x - cx) / 7.6, (y - foot + 13) / 8.4
            if u * u + v * v < 1: p.px(x, y, FIRE[6 if v > .1 and abs(u) < .45 else 5 if v > -.25 else 4 if v > -.6 else 2], 7)
    curve(p, [(cx + 6, foot - 12), (cx + 18, foot - 10), (cx + 28, foot - 4)], 2, 2, IRON, 3); return fin(p, {1: c[0], 2: c[0], 3: IRON[0], 7: FIRE[1]})


def loaf(p, x, y, k=0, part=3):
    c = rr(['rust:0', 'cloth_brown:1', 'cloth_orange:1', 'cloth_orange:3', 'wheat:4', 'wheat:5'])
    if k == 0: disc(p, x, y, 8, 5.4, lambda u, v: c[4 if u + v * 1.3 < -.62 else 3 if u + v < .1 else 2 if u + v < .8 else 1], part); [[p.px(x - 4 + i * 4 + q, y - 2 + q, c[5 if q < 2 else 4], part) for q in range(-1, 3)] for i in range(3)]
    elif k == 1: disc(p, x, y, 6, 5, lambda u, v: c[4 if u + v < -.6 else 3 if u + v < .2 else 2], part); [p.px(x + q, y - 1, c[5], part) for q in range(-3, 4)]; [p.px(x, y - 1 + q, c[5], part) for q in range(-3, 3)]
    else: [disc(p, x - 7 + i * 5, y + (i % 2), 4, 3.6, lambda u, v: c[4 if u + v < -.5 else 3 if u + v < .3 else 2], part) for i in range(4)]
def bread_slab():
    """The best oven in the country, and nobody had to build it."""
    w, h = 112, 58; p = Pic(w, h); foot = h - 5; cx = 56
    for y in range(foot - 32, foot + 1):
        for x in range(4, 109):
            u = (x - cx) / 52; t = (y - foot + 32); lim = 1 - u * u
            if lim < 0: continue
            y0, y1 = foot - 12 - 19 * lim ** .5, foot - 12 + 9 * lim ** .5
            if y < y0 or y > y1 + 6: continue
            top = y <= y1; s = (6 if (x + y * 2) % 37 < 5 else 5) if top and u < .35 else 4 if top else 2 if u < .3 else 1; p.px(x, y, ROCK[s], 1)
    r = random.Random(4)
    for x0, y0, a, l in ((14, foot - 12, .1, 30), (50, foot - 9, -.5, 26), (72, foot - 22, .5, 26), (38, foot - 27, .9, 18), (92, foot - 14, 2.8, 16)):
        x, y = x0, y0
        for q in range(l):
            x += math.cos(a); y += math.sin(a) * .6; a += r.uniform(-.4, .4)
            if 0 < int(y) < h and 0 < int(x) < w and p.a[int(y), int(x), 3]: p.px(x, y, FIRE[4 if q % 5 < 3 else 3], 7); (p.a[min(h - 1, int(y) + 1), int(x), 3]) and p.px(x, y + 1, FIRE[2], 7)
    for x, y, k in ((25, foot - 19, 0), (46, foot - 23, 1), (66, foot - 24, 0), (87, foot - 19, 2), (34, foot - 9, 1), (56, foot - 10, 0), (77, foot - 9, 1)): loaf(p, x, y, k)
    return fin(p, {1: ROCK[0], 3: rr(['rust:0'])[0], 7: FIRE[1]}, {1: ROCK[1]})
def bread_rack():
    w, h = 48, 58; p = Pic(w, h); foot = h - 4
    for x in (4, 40): box(p, x, foot - 50, x + 4, foot + 1, WD[3], 1); box(p, x, foot - 50, x + 1, foot + 1, WD[5], 1)
    for i, y in enumerate((foot - 7, foot - 23, foot - 39)):
        box(p, 3, y, 45, y + 1, WD[5], 1); box(p, 3, y + 1, 45, y + 3, WD[3], 1)
        for x, k in ([(14, 0), (32, 0)], [(12, 1), (25, 1), (36, 1)], [(15, 2), (33, 0)])[i]: loaf(p, x, y - 5, k)
    for x in range(2, 46): [p.px(x, foot - 53 + e, rr(['cloth_red:3', 'cloth_red:2', 'cloth_red:1', 'cloth_red:1', 'cloth_red:1'])[e] if (x // 4) % 2 else rr(['cloth_white:4', 'cloth_white:3', 'cloth_white:2', 'cloth_white:2', 'cloth_white:1'])[e], 4) for e in range(4 + (x // 2) % 2)]
    return fin(p, {1: WD[0], 3: rr(['rust:0'])[0], 4: INK[0]})


CARDC = [rr(['cloth_red:1', 'cloth_red:3', 'gold:4']), rr(['cloth_blue:1', 'cloth_blue:3', 'gold:4']), rr(['ui_paper:2', 'ui_paper:4', 'cloth_teal:2'])]
def card(p, x, y, k, part=5):
    c = CARDC[k]; box(p, x, y, x + 6, y + 7, c[1], part); box(p, x + 5, y, x + 6, y + 7, c[0], part); box(p, x, y + 6, x + 6, y + 7, c[0], part); box(p, x + 2, y + 2, x + 4, y + 4, c[2], part)
def ash_players():
    """Two players of ash, still at the table. The cards did not burn. Nobody has had the heart to look at the hands."""
    w, h = 104, 74; p = Pic(w, h); foot = h - 5; f = field(w, h, 4, 5); a = ASH
    def person(x0, d):
        X = lambda q: x0 + d * q; lit = 1 if d > 0 else 0
        for y in range(foot - 14, foot + 1): [p.px(X(q), y, ROCK[4 if (q if d > 0 else -q) < 1 else 2] if y > foot - 13 else ROCK[6], 1) for q in range(-9, 6)]             # a block to sit on
        def flesh(u, v): s = 5 if u + v < -.7 else 4 if u + v < -.1 else 3 if u + v < .6 else 2; return a[s]
        curve(p, [(X(-2), foot - 17), (X(10), foot - 18), (X(12), foot - 9), (X(12), foot - 1)], 8, 5.4, a[:6], 2); curve(p, [(X(11), foot - 2), (X(16), foot - 1)], 4, 3.4, a[:6], 2)
        disc(p, X(-2), foot - 26, 8.6, 13, flesh, 2); curve(p, [(X(-1), foot - 33), (X(7), foot - 24), (X(16), foot - 29)], 6, 4.4, a[:6], 3); disc(p, X(2), foot - 44, 7.6, 8, flesh, 4); [p.px(X(7 + q), foot - 43 + e, a[4], 4) for q in range(2) for e in range(3)]
        for q in range(-5, 7): p.px(X(q - 1), foot - 51 + abs(q) * .3, a[6], 4)
        p.px(X(5), foot - 45, a[0], 4); p.px(X(5), foot - 44, a[1], 4); [p.px(X(4 + q), foot - 40, a[1], 4) for q in range(3)]
    person(21, 1); person(82, -1)
    for x in range(30, 74):                                                  # the table: a slab on a stump of rock
        u = (x - 52) / 22
        for y in range(foot - 26, foot - 16): (y < foot - 21 + 4 * (1 - u * u) ** .5 and y > foot - 23 - 3 * (1 - u * u) ** .5) and p.px(x, y, ROCK[6 if u < .4 else 5], 6)
        for y in range(foot - 21, foot - 14): (y >= foot - 21 + 4 * (1 - u * u) ** .5 and y < foot - 18 + 4 * (1 - u * u) ** .5) and p.px(x, y, ROCK[3 if u < .2 else 2], 6)
    for y in range(foot - 14, foot + 1): [p.px(52 + q, y, ROCK[4 if q < -2 else 3 if q < 3 else 1], 6) for q in range(-8, 9)]
    for i, (x, k) in enumerate(((40, 2), (47, 2), (54, 2), (61, 1))): card(p, x, foot - 26 + (i % 2), k)
    for d, x0 in ((1, 35), (-1, 63)): [card(p, x0 + q * 3 * d, foot - 36 + q, 0 if d > 0 else 1) for q in range(3)]
    for y in range(h):
        for x in range(w):
            if p.z[y, x] in (2, 3, 4) and p.a[y, x, 3] and f[y, x] > .80: p.px(x, y, a[2], p.z[y, x])
    return fin(p, {1: ROCK[0], 2: a[0], 3: a[0], 4: a[0], 5: INK[0], 6: ROCK[0]}, {2: a[1], 4: a[1]})
def ash_dog():
    """And a dog, that is only asleep, by the look of it."""
    w, h = 40, 24; p = Pic(w, h); foot = h - 4; a = ASH; fl = lambda u, v: a[5 if u + v < -.6 else 4 if u + v < .05 else 3 if u + v < .7 else 2]; disc(p, 22, foot - 6, 12.4, 7, fl, 1); disc(p, 10, foot - 5, 6.4, 5, fl, 2); disc(p, 4, foot - 3, 3.4, 2.6, fl, 2); curve(p, [(33, foot - 4), (34, foot - 1), (24, foot)], 3.6, 2.4, a[:6], 1); curve(p, [(11, foot - 9), (15, foot - 7), (15, foot - 2)], 4, 3, a[:5], 3); [p.px(6 + q, foot - 5, a[0], 2) for q in range(3)]; p.px(2, foot - 4, a[0], 2); return fin(p, {1: a[0], 2: a[0], 3: a[0]}, {1: a[1]})


def ash_man(i=0):
    """They have no snow here."""
    big = i == 0; w, h = (60, 76) if big else (32, 40); p = Pic(w, h); foot = h - 4; z = 1. if big else .5; cx = w / 2 - 1; a = ASH; f = field(w, h, 3 + i, 5)
    def ball(cy, q, part):
        def s(u, v): d = -.55 * u - .62 * v + .5 * math.sqrt(max(0, 1 - u * u - v * v)) + .2 * (f[min(h - 1, max(0, int(cy + v * q))), min(w - 1, max(0, int(cx + u * q)))] - .5); return a[6 if d > .86 else 5 if d > .48 else 4 if d > .10 else 3 if d > -.28 else 2]
        disc(p, cx, cy, q, q * .92, s, part)
    ball(foot - 15 * z, 17 * z, 1); ball(foot - 36 * z, 12.4 * z, 2); y = foot - 53 * z; ball(y, 9.4 * z, 3)
    if big:
        for x, l in ((-1, 16), (1, 17)): curve(p, [(cx + x * 10, foot - 38), (cx + x * (10 + l * .6), foot - 44), (cx + x * (10 + l), foot - 42 - 7 * (x > 0))], 2.2, 1.4, rr(['coal:0', 'coal:1', 'coal:2', 'basalt:4']), 4); curve(p, [(cx + x * (8 + l), foot - 42 - 6 * (x > 0)), (cx + x * (11 + l), foot - 48 - 6 * (x > 0))], 1.4, 1.2, rr(['coal:0', 'coal:1', 'coal:2', 'basalt:4']), 4)
    re = rr(['cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:3'] if i != 2 else ['cloth_teal:0', 'cloth_teal:1', 'cloth_teal:2', 'cloth_teal:3']); sy = foot - 45 * z
    for q in range(int(-9 * z), int(9 * z) + 1): [p.px(cx + q, sy + e + 2 * z * (1 - (q / (9 * z)) ** 2), re[3 if q < 0 and e < 2 else 2 if e < 3 * z else 1], 5) for e in range(int(5 * z) + 1)]
    [p.px(cx + 4 * z + q, sy + 3 * z + e, re[2 if (e // max(1, int(3 * z))) % 2 else 3], 5) for q in range(int(4 * z) + 1) for e in range(int(13 * z))]
    for d in (-1, 1): X = int(cx + d * 3.6 * z); Y = int(y - 2 * z); box(p, X, Y, X + (3 if big else 1), Y + (3 if big else 2), rr(['coal:0'])[0], 6); big and p.px(X, Y, rr(['basalt:4'])[0], 6)
    if big: [p.px(cx - 4 + q, y + 5 + [0, 1, 1, 2, 2, 1, 1, 0][q], rr(['coal:0'])[0], 6) for q in range(8) if q % 2 == 0 or q in (3,)]
    ca = rr(['cloth_orange:1', 'cloth_orange:3', 'cloth_orange:4']); [p.px(cx - k, y + 1.4 * z + k * .12 + q, ca[2 if q == 0 else 1], 7) for k in range(int(10 * z)) for q in range(2 if k < 6 * z and big else 1)]
    if big:
        [disc(p, cx, foot - 40 + k * 7, 1.7, 1.7, lambda u, v: rr(['coal:0', 'coal:2'])[u + v < -.3], 6) for k in range(2)]; ir = IRON            # a bucket for a hat
        for yy in range(12):
            hw = 7.4 + yy * .22; [p.px(cx + 1 + q + (11 - yy) * .22, y - 18 + yy, ir[4 if q < -hw * .4 else 3 if q < hw * .4 else 2] if yy not in (0, 10, 11) else ir[5 if q < 2 else 3], 8) for q in range(-int(hw), int(hw) + 1)]
    elif i == 1: [p.px(cx + q, y - 5 - e, rr(['cloth_navy:3', 'cloth_navy:2'])[e % 2], 8) for q in range(-4 + 0, 5) for e in range(3)]
    return fin(p, {1: a[0], 2: a[0], 3: a[0], 4: rr(['coal:0'])[0], 5: re[0], 6: rr(['coal:0'])[0], 7: ca[0], 8: IRON[0]}, {1: a[1], 2: a[1], 3: a[1]})


def warm_bath():
    """Two people who have been in since breakfast."""
    w, h = 132, 74; p = Pic(w, h); cx, cy = 66, 40; wa = rr(['water_teal:2', 'water_teal:3', 'water_teal:4', 'water_teal:5', 'water_teal:6', 'foam:2']); rim = rr(['rust:1', 'cloth_orange:2', 'cloth_yellow:3', 'magic_green:2']); f = field(w, h, 5, 9); f2 = field(w, h, 9, 5)
    for y in range(h):
        for x in range(w):
            q = math.hypot((x - cx) / 60, (y - cy) / 27) + (f[y, x] - .5) * .10
            if q < 1: p.px(x, y, rim[0] if q > .955 else rim[1] if q > .90 else rim[2] if q > .85 else rim[3] if q > .81 else wa[1 if q > .74 else 2 if q > .56 else 3 if f2[y, x] < .74 else 4], 1)
    for y in range(18, 62, 5): x = 24 + (y * 37) % 70; [p.px(x + k, y, wa[5 if k % 7 < 5 else 4], 1) for k in range(9) if p.z[y, min(w - 1, x + k)] == 1 and tuple(p.a[y, x + k, :3]) in {tuple(z) for z in wa[2:]}]
    for i in range(24):                                                       # stones set round it
        a = i / 24 * 6.283; x, y = cx + 62 * math.cos(a), cy + 28 * math.sin(a) + 4; boulder(p, x, y + 2, 5.4 + (i * 7 % 3), 4 + (i * 5 % 3) * .7, ROCK, i, part=2, seams=False)
    def head(x, y, sk, ha, to, beard):
        s = rr(sk); t = rr(to); b = rr(ha); disc(p, x, y + 13, 11, 5, lambda u, v: s[3 if u < -.1 else 2] if v < .15 else None, 3); disc(p, x, y + 13.5, 14, 3.4, lambda u, v: wa[5] if v < -.3 and abs(u) > .55 or v > .4 else None, 3); disc(p, x, y + 4, 7.4, 7.6, lambda u, v: s[4 if u + v < -.4 else 3 if u + v < .5 else 2], 3)
        beard and disc(p, x, y + 9, 6, 4.6, lambda u, v: b[3 if u + v < 0 else 2] if v > -.3 or abs(u) > .7 else None, 3)
        [box(p, x + d, y + 3, x + d + 3, y + 4, s[0], 3) for d in (-5, 2)]; box(p, x - 1, y + 7, x + 2, y + 8, s[1], 3); disc(p, x, y - 3, 8, 4.4, lambda u, v: t[3 if u + v < -.3 else 2], 4); disc(p, x + 1, y - 6, 4, 2.6, lambda u, v: t[3 if u + v < 0 else 1], 4)
    head(46, 26, ['skin_2:0', 'skin_2:1', 'skin_2:2', 'skin_2:3', 'skin_2:4'], ['cloth_white:0', 'cloth_white:1', 'cloth_white:2', 'cloth_white:4'], ['cloth_white:0', 'cloth_white:2', 'cloth_white:3', 'cloth_white:4'], True); head(84, 30, ['skin_5:0', 'skin_5:1', 'skin_5:2', 'skin_5:3', 'skin_5:4'], ['hair_black:0', 'hair_black:1', 'hair_black:2', 'hair_black:3'], ['cloth_pink:0', 'cloth_pink:1', 'cloth_pink:3', 'cloth_pink:4'], False)
    duck(p, 65, 50, rr(DUCKS[2]), -1, 5); return fin(p, {1: ROCK[0], 2: ROCK[0], 3: rr(['rust:0'])[0], 4: INK[1], 5: INK[1]}, {2: ROCK[1]})
def bath_rack():
    w, h = 46, 50; p = Pic(w, h); foot = h - 4; C = lambda n: rr([f'cloth_{n}:{i}' for i in range(5)])
    for x in (7, 37): curve(p, [(x, foot), (x, foot - 40)], 3.4, 3, WD[:6], 1)
    for y in (foot - 38, foot - 20): box(p, 5, y, 41, y + 1, WD[5], 1); box(p, 5, y + 1, 41, y + 3, WD[2], 1)
    cloth_(p, [(9, foot - 39), (20, foot - 39), (21, foot - 20), (9, foot - 21)], C('blue'), 2, 5); cloth_(p, [(23, foot - 39), (35, foot - 39), (34, foot - 25), (24, foot - 24)], C('orange'), 3, 5); cloth_(p, [(12, foot - 21), (26, foot - 21), (26, foot - 9), (13, foot - 8)], C('white'), 4, 6); boot(p, 27, foot - 7, rr(BOOTS[0]), 1, 5); boot(p, 11, foot - 7, rr(BOOTS[3]), 1, 5); boot(p, 18, foot - 7, rr(BOOTS[3]), 1, 5); return fin(p, {1: WD[0], 2: C('blue')[0], 3: C('orange')[0], 4: C('white')[0], 5: INK[0]})


def sky_stone():
    """It came down in the spring. It is still cold."""
    w, h = 116, 86; p = Pic(w, h); foot = h - 6; cx, cy = 58, foot - 20; b = rr(['magic_violet:0', 'magic_violet:1', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4', 'foam:2']); v = rr(['obsidian:0', 'cloth_navy:0', 'cloth_navy:1', 'cloth_purple:1', 'cloth_navy:3', 'magic_violet:3']); f = field(w, h, 5, 7)
    for y in range(h):                                                        # the hole it made: scorched rim, frost inside
        for x in range(w):
            q = math.hypot((x - cx) / 54, (y - cy) / 23) + (f[y, x] - .5) * .14
            if q < 1: p.px(x, y, ROCK[1] if q > .88 else ROCK[2] if q > .74 else rr(['slate:2'])[0] if q > .62 else rr(['ice:1'])[0] if q > .48 else rr(['ice:2'])[0], 1)
    for i in range(20):
        a = i / 20 * 6.283; x, y = cx + 53 * math.cos(a), cy + 22 * math.sin(a) + 3; math.sin(a) < .2 and boulder(p, x, y + 3, 6 + i % 3, 5, ROCK, i, part=2, seams=False)
    for a, l, ww, d in ((-1.95, 38, 6, 0), (-1.2, 42, 7, 0), (-2.5, 25, 5, 0), (-.62, 27, 5, 0), (-1.57, 50, 8, 1)):                                          # it is grown over with crystals
        ca, sa = math.cos(a), math.sin(a); x0, y0 = cx + ca * 9, cy + 2 + sa * 4
        for yy in range(-l - 4, 5):
            for xx in range(-l, l + 1):
                u, t = xx * ca + yy * sa, -xx * sa + yy * ca; hw = ww * .5 if u < l - ww else (l - u) * .5
                if 0 <= u <= l and abs(t) <= hw: e = t / max(.5, ww * .5); p.px(x0 + xx, y0 + yy, b[(6 if abs(e + .55) < .2 else 5 if e < -.2 else 3 if e < .35 else 2) - (1 if u < l * .3 else 0)], 4 + d)
    disc(p, cx, cy + 1, 20, 13, lambda u, t: v[5 if u + t < -1.0 else 4 if u + t < -.5 else 3 if u + t < .1 else 2 if u + t < .7 else 1] if (f[int(cy + t * 13) % h, int(cx + u * 20) % w] < .72) else v[1], 6)
    for x, y, q in ((-8, -2, 3), (5, 3, 3.4), (9, -4, 2), (-2, 6, 2.2)): disc(p, cx + x, cy + y, q, q * .8, lambda u, t: b[4 if t > .1 else 2], 6)
    for i in range(7): a = .5 + i / 6 * 2.2; boulder(p, cx + 53 * math.cos(a), cy + 22 * math.sin(a) + 6, 6 + i % 3, 5, ROCK, i + 30, part=7, seams=False)
    return fin(p, {1: ROCK[0], 2: ROCK[0], 4: b[0], 5: b[0], 6: v[0], 7: ROCK[0]}, {2: ROCK[1], 7: ROCK[1]})
def sky_shard(i=0):
    w, h = 20, 22; p = Pic(w, h); foot = h - 4; b = rr(['magic_violet:0', 'magic_violet:1', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4', 'foam:2'])
    for x, l, k in ((7, 9, -.2), (11, 14 - i * 3, .08), (14, 7, .3)): [p.px(x + q + k * y, foot - y, b[(5 if q < 0 else 4 if q < 1 else 2) if y < l - 3 or abs(q) < l - y else 0], 1) for y in range(l) for q in range(-2, 2) if y < l - 2 or abs(q) < 1]
    return fin(p, {1: b[0]})
def sky_glass():
    """A brass glass on three legs, pointed at where it came from."""
    w, h = 44, 56; p = Pic(w, h); foot = h - 4; br = rr(['brass:0', 'brass:1', 'brass:2', 'brass:3', 'brass:4', 'brass:5'])
    for x in (6, 20, 34): curve(p, [(20, foot - 25), (x, foot - (4 if x == 20 else 0))], 2.6, 2.4, WD[:6], 1)
    curve(p, [(8, foot - 18), (34, foot - 46)], 8, 9, br, 2); curve(p, [(4, foot - 14), (9, foot - 19)], 5, 5, IRON, 3); disc(p, 35, foot - 47, 5.4, 5, lambda u, v: rr(['magic_blue:4', 'magic_blue:2', 'water:3'])[0 if u + v < -.3 else 1 if u + v < .4 else 2], 4); disc(p, 20, foot - 26, 3.4, 3.4, lambda u, v: br[5 if u + v < 0 else 2], 5); return fin(p, {1: WD[0], 2: br[0], 3: IRON[0], 4: br[0], 5: br[0]})


def kites(k=0, n=4):
    """Four kites that have not come down since the vent opened."""
    w, h = 150, 148; p = Pic(w, h); foot = h - 5; ph = k / n * 6.283
    K = [(30, 56, 'cloth_red', 'cloth_yellow', 0), (64, 24, 'cloth_teal', 'cloth_white', 1.5), (99, 46, 'cloth_yellow', 'cloth_purple', 3.), (128, 20, 'cloth_blue', 'cloth_orange', 4.4)]; st = [(54, foot - 3), (68, foot), (82, foot - 2), (94, foot - 5)]
    for i, (kx, ky, a, b, o) in enumerate(K):
        x = kx + 2.6 * math.sin(ph + o); y = ky + 2 * math.cos(ph + o * 1.3); sx, sy = st[i]; c1 = rr([a + ':0', a + ':1', a + ':2', a + ':3', a + ':4']); c2 = rr([b + ':0', b + ':1', b + ':2', b + ':3', b + ':4']); tilt = .22 * math.sin(ph + o + .6) + (kx - 78) * .004
        n_ = 90
        for q in range(n_): t = q / n_; p.px(sx + (x - sx) * t + 7 * math.sin(t * 3.14) * (1 if kx > 78 else -1), (sy - 9) + (y + 7 - sy + 9) * t + 4 * math.sin(t * 3.14), rr(['stone:4', 'stone:5'])[q % 2], 1)
        ca, sa = math.cos(tilt), math.sin(tilt); R_ = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
        for q in range(36):                                                    # the tail
            t = q / 36; X, Y = R_(5 * math.sin(t * 9 + ph + o) * t, 17 + t * 30); p.px(X, Y, c2[2], 2)
            if q % 9 == 5: [p.px(X + e, Y + g, c2[3 if e < 0 else 2], 2) for e in (-3, -2, -1, 1, 2, 3) for g in range(-(abs(e) // 2 + 0), abs(e) // 2 + 1)]
        for yy in range(-22, 24):
            for xx in range(-20, 21):
                u, v = xx * ca + yy * sa, -xx * sa + yy * ca; hw = 13 * (1 - (-v) / 17) if v < 0 else 13 * (1 - v / 20)
                if -17 <= v <= 20 and abs(u) <= hw: col = c1 if (u < 0) == (v < 0) else c2; p.px(x + xx, y + yy, WD[3] if abs(u) < .6 or abs(v) < .6 else col[4 if u + v < -7 else 3 if u + v < 5 else 2], 3 + i)
    for sx, sy in st: curve(p, [(sx - 2, sy), (sx + 1, sy - 10)], 2.6, 2.2, IRON, 8)
    o = {1: None}; q = p.a.copy(); line = p.z == 1; d = {2: INK[1], 3: INK[0], 4: INK[0], 5: INK[0], 6: INK[0], 8: IRON[0], 1: INK[0]}; pp = Pic(w, h); pp.a[~line] = p.a[~line]; pp.z[~line] = p.z[~line]; pp.outline(d); a = pp.a; a[(a[..., 3] == 0) & line] = q[(a[..., 3] == 0) & line]; return Image.fromarray(a)
def kite_vent():
    """A grating over the hot air, so nobody loses a shoe."""
    w, h = 66, 34; p = Pic(w, h); cx, cy = 33, 18
    disc(p, cx, cy, 30, 13, lambda u, v: ROCK[3 if v < 0 else 5] if u * u + v * v > .66 else FIRE[2 if v < -.2 else 3 if v < .3 else 4], 1)
    for x in range(8, 60, 6): [p.px(x + q, y, IRON[4 if q == 0 else 1], 2) for y in range(int(cy - 10 * math.sqrt(max(0, 1 - ((x - cx) / 26) ** 2))), int(cy + 10 * math.sqrt(max(0, 1 - ((x - cx) / 26) ** 2))) + 1) for q in range(2)]
    [p.px(x, cy + q, IRON[4 if q == 0 else 1], 2) for x in range(8, 59) for q in range(2)]; return fin(p, {1: ROCK[0], 2: IRON[0]})


def chimney(p, x, foot, H, wd, c, k, door=True, part=1):
    """A chimney of the ground's own making, that somebody has given a door."""
    f = field(p.w, p.h, 3 + k, 5)
    for y in range(foot - H, foot + 1):
        t = (foot - y) / H; hw = wd * (.44 + .56 * (1 - t) ** 1.7) + 1.4 * math.sin(y * .5 + k)
        for q in range(-int(hw), int(hw) + 1): e = q / hw; s = 6 if e < -.72 else 5 if e < -.3 else 4 if e < .25 else 3 if e < .66 else 1; s -= 1 if f[y, min(p.w - 1, max(0, int(x + q)))] > .72 else 0; p.px(x + q, y, c[max(1, s)], part)
    disc(p, x, foot - H, wd * .44 + 1.5, 2.6, lambda u, v: c[6 if v < -.2 and u < .4 else 0 if u * u + v * v < .5 else 3], part); disc(p, x, foot - H + .3, wd * .30, 1.4, lambda u, v: FIRE[4 if v > -.2 else 2], 7)
    if door:
        d = [rr(['cloth_red:0', 'cloth_red:2', 'cloth_red:3']), rr(['cloth_blue:0', 'cloth_blue:2', 'cloth_blue:3']), rr(['cloth_yellow:0', 'cloth_yellow:2', 'cloth_yellow:3']), rr(['cloth_green:0', 'cloth_green:2', 'cloth_green:3']), rr(['cloth_purple:0', 'cloth_purple:2', 'cloth_purple:3'])][k % 5]; g = rr(['light_warm:1', 'fire:5'])
        for y in range(9):
            hw = 3 if y > 1 else 2 if y > 0 else 1; [p.px(x - 1 + q, foot - 8 + y, d[2 if q < 0 else 1], 2) for q in range(-hw, hw + 1)]
        p.px(x + 1, foot - 3, rr(['gold:5'])[0], 2); box(p, x - 5, foot + 1, x + 4, foot + 2, c[6], 2)
        for q, (wx, wy) in enumerate(((x + wd * .34, foot - H * .52), (x - wd * .22, foot - H * .68))): (H > 22 or q == 0) and (box(p, wx - 2, wy - 2, wx + 2, wy + 2, g[1], 3), p.px(wx, wy, WD[1], 3), p.px(wx, wy - 1, WD[1], 3), p.px(wx, wy - 2, WD[1], 3), p.px(wx, wy + 1, WD[1], 3), box(p, wx - 3, wy + 2, wx + 3, wy + 3, d[2], 3))
SMOKE_C = ['basalt:0', 'rust:0', 'barrens:2', 'barrens:3', 'barrens:4', 'barrens:5', 'barrens:6']


def ember_row():
    """A street of chimneys a foot or two high, each with a door, a number, and somebody's washing."""
    w, h = 132, 72; p = Pic(w, h); foot = h - 8; c = rr(SMOKE_C)
    for i, (x, H, wd, dy) in enumerate(((38, 34, 11, -7), (76, 44, 13, -8), (108, 30, 10, -6))): chimney(p, x, foot + dy, H, wd, c, i)
    for i, (x, H, wd, dy) in enumerate(((16, 26, 10, 0), (57, 25, 10, 2), (93, 22, 9, 3), (120, 19, 8, 1))): chimney(p, x, foot + dy, H, wd, c, i + 3, part=4)
    for x in range(20, 57): p.px(x, foot - 20 + 3 * math.sin((x - 20) / 36 * 3.14), rr(['straw:3'])[0], 5)
    for i, x in enumerate((26, 33, 40, 47)): col = ['cloth_white', 'cloth_red', 'cloth_white', 'cloth_teal'][i]; box(p, x, foot - 19 + 2, x + 5, foot - 13 + 2, rr([col + ':3'])[0], 5); box(p, x + 4, foot - 17, x + 5, foot - 11, rr([col + ':1'])[0], 5)
    return fin(p, {1: c[0], 2: INK[0], 3: INK[0], 4: c[0], 5: INK[0], 7: FIRE[0]}, {1: c[1], 4: c[1]})
def ember_house(i=0): w, h = 30, 46; p = Pic(w, h); c = rr(SMOKE_C); chimney(p, 14, h - 7, [33, 26, 20][i], [11, 10, 9][i], c, i + 1); return fin(p, {1: c[0], 2: INK[0], 3: INK[0], 7: FIRE[0]}, {1: c[1]})


def gift_row():
    """What people leave at the feet of the old toad: candles, a bowl of coins, whatever was in flower."""
    w, h = 46, 24; p = Pic(w, h); foot = h - 4; iv = rr(['cloth_white:0', 'cloth_white:1', 'cloth_white:3', 'cloth_white:4']); c = rr(['clay:0', 'clay:1', 'clay:2', 'clay:3', 'clay:4']); go = rr(['gold:1', 'gold:3', 'gold:5'])
    for x, l in ((5, 9), (11, 6), (37, 8), (42, 5)):
        box(p, x - 1, foot - l, x + 2, foot + 1, iv[2], 1); box(p, x - 1, foot - l, x, foot + 1, iv[3], 1); disc(p, x + .5, foot + .5, 3.4, 1.4, lambda u, v: iv[1], 1); p.px(x, foot - l - 1, FIRE[4], 2); p.px(x, foot - l - 2, FIRE[6], 2); p.px(x, foot - l - 3, FIRE[5], 2); p.px(x + 1, foot - l - 2, FIRE[5], 2)
    for y in range(foot - 6, foot + 1):
        hw = 8.4 - (y - foot + 6) * .62; [p.px(24 + q, y, c[4 if q < -hw * .5 else 3 if q < hw * .3 else 2], 3) for q in range(-int(hw), int(hw) + 1)]
    for i, (x, y) in enumerate(((19, 7), (24, 6), (28, 7), (22, 5), (26, 4), (30, 8), (17, 8))): disc(p, x, foot - 6 - 8 + y, 2.6, 1.9, lambda u, v: go[2 if u + v < -.2 else 1 if u + v < .7 else 0], 4)
    v = rr(['petal_violet:1', 'petal_violet:3', 'petal_yellow:3', 'leaf_dark:3']); [p.px(31 + q, foot - 1 - (q > 3), v[3], 5) for q in range(7)]; [p.px(30 + a, foot - 2 + b, v[s], 5) for a, b, s in ((0, 0, 2), (-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 0), (-1, -1, 0), (1, 1, 0))]
    return fin(p, {1: iv[0], 2: FIRE[1], 3: c[0], 4: go[0], 5: rr(['petal_violet:0'])[0]})


PIECES = {      # name: [its pictures, solid, more of its entry]
    'boot_tree': [[boot_tree], 1, {}], 'boot_heap': [[boot_heap], 1, {}], 'boot_lily': [[boot_lily], 0, {}],
    'frog_choir': [[lambda k=k: choir(k) for k in range(5)], 1, {'anim': [5, .55], 'foot': [6, 1]}], 'frog_lead': [[choir_lead], 1, {}],
    'wash_line': [[lambda k=k: wash_line(k) for k in range(4)], 0, {'anim': [4, .30], 'legs': [[-4, 0], [3, 0], [4, 0]]}], 'wash_tub': [[wash_tub], 1, {'foot': [2, 1]}], 'wash_basket': [[wash_basket], 1, {}],
    'last_roof': [[last_roof], 1, {'foot': [8, 2], 'light': 'candle', 'lit': [-19, 20, 1.]}], 'mail_post': [[mail_post], 1, {}],
    'jar_rack': [[jar_rack], 1, {'foot': [4, 1], 'light': 'wisp', 'lit': [0, 36, 1.3]}], 'jar_big': [[jar_big], 1, {'light': 'crystal', 'lit': [0, 14, .7]}], 'jar_net': [[jar_net], 0, {}],
    'snail_one': [[lambda k=k: snail(1, k) for k in range(4)], 1, {'anim': [4, .5], 'foot': [2, 1]}], 'snail_two': [[lambda k=k: snail(2, (k + 1) % 4) for k in range(4)], 1, {'anim': [4, .62], 'foot': [2, 1]}], 'snail_three': [[lambda k=k: snail(3, (k + 2) % 4) for k in range(4)], 1, {'anim': [4, .56], 'foot': [2, 1]}], 'snail_gate': [[snail_gate], 0, {'legs': [[-2, 0], [2, 0]]}],
    'duck_ferry': [[duck_ferry], 1, {'foot': [6, 1]}], 'duck_line': [[duck_line], 0, {}], 'duck_post': [[duck_post], 1, {}],
    'mud_piano': [[mud_piano], 1, {'foot': [5, 1], 'light': 'candle', 'lit': [0, 66, .8]}],
    'tooth_patient': [[lambda k=k: patient(k) for k in range(6)], 1, {'anim': [6, .42], 'foot': [9, 2]}], 'tooth_sign': [[tooth_sign], 1, {}], 'tooth_jar': [[tooth_jar], 1, {'foot': [2, 1]}], 'tooth_brush': [[tooth_brush], 1, {}], 'tooth_turtle': [[tooth_turtle], 1, {'foot': [2, 1]}],
    'gift_row': [[gift_row], 0, {'light': 'candle', 'lit': [-10, 12, .7]}],
    'stuck_knight': [[stuck_knight], 1, {'foot': [3, 1]}], 'knight_sword': [[knight_sword], 1, {}],
    'big_egg': [[big_egg], 1, {'foot': [4, 1], 'light': 'heat', 'lit': [0, 8, .9]}], 'egg_yarn': [[egg_yarn], 0, {}],
    'ember_rod': [[ember_rod], 0, {'legs': [[-2, 0]]}], 'ember_catch': [[ember_catch], 1, {'foot': [3, 1], 'light': 'heat', 'lit': [0, 22, .7]}], 'ember_bucket': [[ember_bucket], 1, {'light': 'heat', 'lit': [0, 14, .5]}],
    'glass_lily': [[glass_lily], 1, {'light': 'crystal', 'lit': [0, 62, 1.5]}], 'glass_bloom': [[lambda i=i: glass_bloom(i) for i in range(5)], 0, {'light': 'crystal', 'lit': [0, 24, .5]}], 'glass_kiln': [[glass_kiln], 1, {'foot': [3, 1], 'light': 'brazier', 'lit': [0, 12, .9]}],
    'bread_slab': [[bread_slab], 1, {'foot': [6, 1], 'light': 'heat', 'lit': [0, 18, 1.]}], 'bread_rack': [[bread_rack], 1, {'foot': [2, 1]}],
    'ash_players': [[ash_players], 1, {'foot': [6, 1]}], 'ash_dog': [[ash_dog], 1, {}],
    'ash_man': [[ash_man], 1, {'foot': [2, 1]}], 'ash_man_small': [[lambda: ash_man(1), lambda: ash_man(2)], 1, {}],
    'warm_bath': [[warm_bath], 1, {'foot': [8, 3], 'lies': True}], 'bath_rack': [[bath_rack], 1, {'foot': [2, 1]}],
    'sky_stone': [[sky_stone], 1, {'foot': [6, 2], 'light': 'crystal', 'lit': [0, 34, 2.]}], 'sky_shard': [[lambda: sky_shard(0), lambda: sky_shard(1)], 0, {'light': 'crystal', 'lit': [0, 8, .4]}], 'sky_glass': [[sky_glass], 1, {'foot': [2, 1]}],
    'standing_kites': [[lambda k=k: kites(k) for k in range(4)], 0, {'anim': [4, .28], 'legs': []}], 'kite_vent': [[kite_vent], 1, {'foot': [3, 1], 'lies': True, 'light': 'heat', 'lit': [0, 14, 1.]}],
    'ember_row': [[ember_row], 1, {'foot': [8, 1], 'light': 'candle', 'lit': [0, 20, 1.]}], 'ember_house': [[lambda i=i: ember_house(i) for i in range(3)], 1, {}],
}


def look(names, path, k=3, width=440):
    ti = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGB'); at = json.load(open(os.path.join(R, 'data/turf.json')))['at']; W = Image.new('RGB', (width, 900), (50, 50, 56)); x = y = hh = 0
    for n in names:
        im = PIECES[n][0][0](); g = at['fen_moss' if n in EAST else 'basalt']
        if x + im.width + 10 > width: x = 0; y += hh + 2; hh = 0
        W.paste(ti.crop((g[0] * 512, g[1] * 512, g[0] * 512 + im.width + 8, g[1] * 512 + im.height + 8)), (x, y)); W.paste(im, (x + 4, y + 4), im); x += im.width + 10; hh = max(hh, im.height + 8)
    W = W.crop((0, 0, width, y + hh)); W.resize((W.width * k, W.height * k), 0).save(path); print(W.size)
EAST = list(PIECES)[:list(PIECES).index('big_egg')]


if __name__ == '__main__': a = sys.argv[1:]; look(a[1:] or list(PIECES), '/tmp/lands/pieces.png')
