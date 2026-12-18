"""The look of each zone's dungeon: the rock its walls are cut from, a floor or two, the mouth it is entered by, and the gate before its boss.
Called from gen_world_art.py, which packs what is made here with everything else.
    grounds(G, ORDER, RIM, ground)   adds the wall and floor textures
    props()                          returns the sprites: mouth_<zone> for each of the twelve zones, and dgate
"""
import math, random
import numpy as np
from forge import *

ZONES = ['meadow', 'forest', 'desert', 'tundra', 'swamp', 'volcanic', 'crystal', 'coast', 'autumn', 'fungal', 'steppe', 'barrens']


def _courses(img, line, hi, rows=8, cols=16):
    """Cut stone: courses of blocks, each with a dark joint below and to the right and a lit edge above."""
    a = np.array(img)
    for y in range(128):
        for x in range(128):
            ox = (x + (y // rows % 2) * (cols // 2)) % cols
            if y % rows == rows - 1 or ox == cols - 1: a[y, x] = rgb(line)
            elif y % rows == 0 or ox == 0: a[y, x] = rgb(hi)
    return Image.fromarray(a, 'RGB')


def _bones():
    """A wall of stacked bones: rows of skulls and the round ends of long bones, packed tight."""
    r = random.Random(606); a = np.zeros((128, 128, 3), np.uint8); a[:] = rgb('#241f1a')
    pale = ['#8c8470', '#7e7664', '#989078', '#726a5a']
    for row in range(16):
        y0 = row * 8; x = -r.randrange(0, 6)
        while x < 128:
            c = rgb(pale[r.randrange(4)]); sh = shade(c, -1.4)
            if r.random() < .3:                                    # a skull, face out
                for yy in range(1, 7):
                    for xx in range(0, 7):
                        if (yy in (1, 6) and xx in (0, 6)): continue
                        px, py = (x + xx) % 128, y0 + yy
                        a[py, px] = sh if yy == 6 else c
                for ex in (1, 4): a[y0 + 3, (x + ex) % 128] = rgb('#1e1a16'); a[y0 + 3, (x + ex + 1) % 128] = rgb('#1e1a16')
                a[y0 + 5, (x + 3) % 128] = rgb('#1e1a16')
                x += 8
            else:                                                   # the knuckle end of a long bone
                w = r.choice([4, 5])
                for yy in range(2, 2 + w):
                    for xx in range(0, w):
                        if (yy in (2, 1 + w) and xx in (0, w - 1)): continue
                        a[y0 + yy, (x + xx) % 128] = sh if yy == 1 + w else c
                a[y0 + 3, (x + 1) % 128] = rgb('#b0a890')
                x += w + 1
    return Image.fromarray(a, 'RGB')


def _glow_cracks(img, seed, col, col2, n=26):
    """Rock with fire in its seams: branching cracks that glow, bright at the heart and dull at the ends."""
    a = np.array(img); r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(128), r.randrange(128); ang = r.uniform(0, math.tau); ln = r.randrange(6, 16)
        for i in range(ln):
            a[int(y) % 128, int(x) % 128] = rgb(col if i < ln * .6 else col2)
            ang += r.uniform(-.7, .7); x += math.cos(ang); y += math.sin(ang)
    return Image.fromarray(a, 'RGB')


def _shards(img, seed, cols, n=70):
    """Rock with crystal growing through it: small facets, each lit on one side."""
    a = np.array(img); r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(128), r.randrange(128); c = rgb(cols[r.randrange(len(cols))]); h = r.randrange(3, 6)
        for i in range(h):
            w = 1 if i in (0, h - 1) else 2
            for k in range(w): a[(y + i) % 128, (x + k) % 128] = c if k == 0 else shade(c, -1.2)
        a[y % 128, x % 128] = rgb('#ffffff')
    return Image.fromarray(a, 'RGB')


def _roots(img, seed, col, hi, n=22):
    """Earth held together by roots: thick strands wandering through it."""
    a = np.array(img); r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(128), r.randrange(128); ang = r.uniform(0, math.tau); ln = r.randrange(14, 34)
        for i in range(ln):
            xi, yi = int(x) % 128, int(y) % 128
            a[yi, xi] = rgb(hi); a[(yi + 1) % 128, xi] = rgb(col)
            ang += r.uniform(-.35, .35); x += math.cos(ang); y += math.sin(ang) * .7
    return Image.fromarray(a, 'RGB')


def _caps(img, seed, n=46):
    """A wall grown over with shelf fungus: small caps with pale spots, and a few that glow."""
    a = np.array(img); r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(128), r.randrange(128); c = rgb(r.choice(['#6a4a8a', '#8a5ac8', '#4e7e7c', '#7a5a9a'])); w = r.randrange(3, 6)
        for xx in range(w):
            a[y % 128, (x + xx) % 128] = shade(c, 1.0); a[(y + 1) % 128, (x + xx) % 128] = c
        for xx in range(1, w - 1): a[(y + 2) % 128, (x + xx) % 128] = shade(c, -1.6)
        if r.random() < .4: a[y % 128, (x + 1) % 128] = rgb('#a8f0e0')
    return Image.fromarray(a, 'RGB')


def grounds(G, ORDER, RIM, ground):
    def add(name, img, rim):
        G[name] = img; ORDER.append(name); RIM[name] = rim
    # floors first, then walls: a wall always lies over the floor it meets
    slab = ground('#b89460', 61, (0, 0, 0, 0), [('dot', 26, '#a08050'), ('crack', 5, '#8a6a40'), ('dot', 10, '#d0ae78')])
    add('tomb_floor', _courses(slab, '#8a6a40', '#cca870', 16, 16), '#7a5c36')
    add('wet_rock', ground('#4c5a66', 62, (-1, 0, 0, 1), [('dot', 26, '#3c4854'), ('pebble', 8, '#6a7a86'), ('ripple', 10, '#62788a'), ('dot', 8, '#c8d4d0')]), '#33404a')
    add('wall_earth', _roots(ground('#3a2a20', 63, (-1, 0, 0, 1), [('dot', 30, '#2a1e18'), ('pebble', 7, '#6a5a4c'), ('dash', 16, '#4c3628')]), 631, '#4a3424', '#7a5a3c', 14), '#8a6844')
    add('wall_root', _roots(ground('#232e20', 64, (-1, 0, 0, 1), [('dot', 26, '#182018'), ('clump', 10, '#3a5a34'), ('tuft', 14, '#3e5c36'), ('pebble', 4, '#4a4636')]), 641, '#2e2218', '#5c4630', 30), '#5a7a4a')
    add('wall_sandstone', _courses(ground('#7a5c36', 65, (-1, 0, 0, 1), [('dot', 30, '#6a4e2c'), ('crack', 6, '#58401f'), ('dot', 12, '#967240')]), '#4c3620', '#9a7844', 8, 16), '#c8a468')
    add('wall_ice', ground('#4e7aa6', 66, (-1, 0, 1, 1), [('crack', 14, '#a8d4ee'), ('spark', 10, '#ffffff'), ('dash', 16, '#3a6088'), ('dot', 20, '#6c9cc4')]), '#c8e6f4')
    add('wall_mud', _roots(ground('#2a2e22', 67, (-1, 0, 0, 1), [('ripple', 14, '#3a4230'), ('dot', 28, '#1c2018'), ('pebble', 6, '#4a4a36')]), 671, '#1e2218', '#4a4e34', 12), '#5a6440')
    add('wall_basalt', _glow_cracks(ground('#241a1e', 68, (-1, 0, 0, 1), [('dot', 26, '#34282c'), ('pebble', 8, '#140e12'), ('crack', 6, '#120c10')]), 681, '#ff8a2a', '#a8321a'), '#5c3a34')
    add('wall_shard', _shards(ground('#33294e', 69, (-1, 0, 0, 1), [('dot', 26, '#261e3c'), ('pebble', 6, '#4a3e6a'), ('crack', 6, '#201834')]), 691, ['#8ae0f0', '#f4a8e8', '#b89af0']), '#8a78b4')
    add('wall_grotto', ground('#1e2e3a', 70, (-1, 0, 0, 1), [('dot', 28, '#162430'), ('ripple', 12, '#2c4252'), ('pebble', 9, '#b8c8c4'), ('dot', 10, '#3e6a6a')]), '#4c6a7a')
    add('wall_fungus', _caps(ground('#1c3436', 71, (-1, 0, 0, 1), [('dot', 26, '#142628'), ('spark', 5, '#a8f0e0'), ('clump', 8, '#2a4c4a')]), 711), '#4e8e8a')
    add('wall_bone', _bones(), '#c8bea0')


# ---------------------------------------------------------------- the mouths
def _opening(cv, p, cx, top, half, gy, inner=None, arch=True):
    """The way in: dark, and a little darker still at the top. inner: a material that shows deep inside (a glow)."""
    dk = cv.m('#141018')
    if arch: cv.ell(cx, top + half, half, half, dk, flat=.2, part=p)
    cv.rect(cx - half, top + (half if arch else 0), cx + half, gy, dk, .2, part=p)
    cv.relit((cv.mat == dk) & (cv.Y > gy - 5), .12)
    if inner is not None:
        cv.ell(cx, gy - 4, half * .55, 4.5, inner, flat=.5, part=p); cv.ell(cx, gy - 3, half * .3, 2.5, inner, flat=.85, part=p)
    cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    return dk


def mouth(kind):
    W, H = 76, 60; cv = Cv(W, H); gy = H - 2.5; cx = 38.0
    mound = [(3, gy), (5, 38), (10, 24), (20, 12), (32, 6), (46, 6), (58, 13), (67, 26), (71, 40), (73, gy)]
    crag = [(4, gy), (6, 36), (10, 30), (11, 18), (18, 20), (22, 7), (30, 11), (36, 3), (44, 9), (50, 5), (56, 16), (63, 14), (66, 30), (71, 34), (72, gy)]

    if kind == 'meadow':        # a goblin burrow dug into a grassy bank, shored up with timber
        e = cv.m('#7a5638'); g = cv.m('#6cb04e'); w = cv.m('#a8824e')
        p = cv.poly(mound, e, grad=(.8, .42)); cv.repaint((cv.part == p) & (cv.Y < 20 + 6 * np.sin(cv.X * .6)), g)
        cv.relit((cv.part == p) & (cv.mat == e) & (((cv.X * 3 + cv.Y * 2) % 9) < 1), -.18)
        _opening(cv, p, cx, 26, 13, gy)
        for x in (22, 51): cv.rect(x, 26, x + 3.5, gy, w, .7, part=p)
        cv.rect(19, 22, 57.5, 26.5, w, .82, part=p); cv.relit((cv.mat == w) & ((cv.X % 5) < 1), -.16)
        for (x, y) in ((12, 14), (60, 15), (30, 5), (47, 5)): cv.cap(x, y + 3, x + 1, y - 2, 1.2, .5, g, part=p)
    elif kind == 'forest':      # under the roots of a great dead tree
        b = cv.m('#4a3424'); mo = cv.m('#4e8e4a'); e = cv.m('#2e2218')
        p = cv.poly(mound, e, grad=(.6, .35))
        for (x0, x1, top, r) in ((8, 20, 8, 5.5), (66, 55, 9, 5.5), (16, 30, 4, 4.5), (60, 46, 4, 4.5)):
            cv.cap(x0, gy - 1, x1, top + 14, r, r * .9, b, part=p); cv.cap(x1, top + 14, cx + (x1 - cx) * .2, top + 4, r * .9, r * .8, b, part=p)
        cv.ell(cx, 10, 17, 8, b, part=p); cv.relit((cv.mat == b) & (((cv.X + cv.Y * 2) % 7) < 1), -.2)
        _opening(cv, p, cx, 24, 11, gy)
        cv.repaint((cv.part == p) & (cv.mat == b) & (cv.Y < 9 + 3 * np.sin(cv.X * .9)), mo)
        for (x, y) in ((14, 40), (62, 42), (27, 22), (50, 21)): cv.ell(x, y, 2.6, 1.8, mo, part=p)
    elif kind == 'desert':      # a tomb door in dressed sandstone, half buried
        s = cv.m('#c89a5c'); s2 = cv.m('#a87c44'); gd = cv.m('#e8b230'); sd = cv.m('#e6cf96')
        p = cv.rect(8, 14, 68, gy, s, .6); cv.poly([(4, 15), (10, 6), (66, 6), (72, 15)], s, grad=(.92, .7), part=p)
        cv.relit((cv.part == p) & ((cv.Y % 8) < 1), -.2); cv.relit((cv.part == p) & (((cv.X + (cv.Y // 8 % 2) * 7) % 14) < 1), -.2)
        for x in (17, 53): cv.rect(x, 18, x + 6, gy, s2, .8, part=p); cv.rect(x - 1, 18, x + 7, 21, s, .9, part=p)
        _opening(cv, p, cx, 24, 12, gy, arch=False)
        cv.rect(22, 19, 54, 24, s2, .85, part=p); cv.ell(cx, 12.5, 4, 4, gd, part=p)
        for i in range(5): cv.rect(cx - 9 + i * 4, 11.8, cx - 7.5 + i * 4, 13.2, gd, .8, part=p) if i != 2 else None
        cv.poly([(2, gy), (6, 46), (16, 42), (24, gy)], sd, grad=(.9, .6), part=p); cv.poly([(56, gy), (64, 44), (72, 48), (74, gy)], sd, grad=(.9, .6), part=p)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    elif kind == 'tundra':      # a troll's ice cave: blue ice under a cap of snow, hung with icicles
        ic = cv.m('#6c9cc4'); sn = cv.m('#e6eef6'); ic2 = cv.m('#a8d4ee')
        p = cv.poly(crag, ic, grad=(.9, .4)); cv.relit((cv.part == p) & (((cv.X * 2 - cv.Y) % 13) < 1), .22); cv.relit((cv.part == p) & (((cv.X + cv.Y * 2) % 17) < 1), -.2)
        cv.repaint((cv.part == p) & (cv.Y < 15 + 4 * np.sin(cv.X * .5 + 1)), sn)
        _opening(cv, p, cx, 26, 13, gy)
        for (x, ln) in ((28, 7), (32, 10), (37, 6), (42, 11), (47, 7), (51, 5)): cv.poly([(x - 1.4, 26 + abs(x - cx) * .25), (x + 1.4, 26 + abs(x - cx) * .25), (x, 26 + abs(x - cx) * .25 + ln)], ic2, lit=.85, part=p)
        for (x, y) in ((10, 44), (64, 46)): cv.ell(x, y + 6, 6, 4, sn, part=p)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    elif kind == 'swamp':       # a hole in a mud bank under a drowned root, with a plank laid down into it
        md = cv.m('#4a4a36'); rt = cv.m('#3a2c20'); rd = cv.m('#7a8a48'); pl = cv.m('#8a6a44')
        p = cv.poly(mound, md, grad=(.7, .36)); cv.relit((cv.part == p) & (((cv.X + cv.Y * 3) % 10) < 1), -.16); cv.relit((cv.part == p) & (cv.Y < 14), .1)
        _opening(cv, p, cx, 26, 13, gy)
        cv.cap(14, 30, 30, 17, 3.2, 2.8, rt, part=p); cv.cap(30, 17, 50, 18, 2.8, 2.8, rt, part=p); cv.cap(50, 18, 64, 34, 2.8, 3.2, rt, part=p); cv.cap(22, 22, 20, 44, 2.2, 1.6, rt, part=p); cv.cap(56, 24, 58, 46, 2.2, 1.6, rt, part=p)
        cv.poly([(31, gy), (34, 44), (42, 44), (45, gy)], pl, grad=(.5, .8), part=p); cv.relit((cv.mat == pl) & ((cv.Y % 4) < 1), -.2)
        for (x, hh) in ((7, 12), (10, 16), (13, 11), (63, 13), (66, 17), (69, 12)): cv.cap(x, gy, x + (.6 if x < 38 else -.6), gy - hh, 1.0, .5, rd, part=p)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    elif kind == 'volcanic':    # a vent in black rock: fire in every crack and a glow from below
        ba = cv.m('#3a3036'); lv = cv.m([rgb(c) for c in ('#7a1e12', '#c83a16', '#ff7a22', '#ffc04a', '#ffe9a8')])
        p = cv.poly(crag, ba, grad=(.7, .3)); cv.relit((cv.part == p) & (((cv.X * 2 + cv.Y) % 12) < 1), -.2)
        r = random.Random(7)
        for _ in range(9):
            x, y = r.uniform(8, 68), r.uniform(10, 50); a = r.uniform(.8, 2.2)
            for i in range(r.randrange(5, 11)):
                if 0 <= int(y) < H and 0 <= int(x) < W and cv.mat[int(y), int(x)] == ba: cv.mat[int(y), int(x)] = lv; cv.lit[int(y), int(x)] = .72 if i > 1 else .95
                a += r.uniform(-.6, .6); x += math.cos(a); y += math.sin(a)
        _opening(cv, p, cx, 26, 13, gy, inner=lv)
    elif kind == 'crystal':     # a mine adit: timbered, with crystal growing out of the rock round it
        st = cv.m('#5e4e8a'); w = cv.m('#8a6a44'); c1 = cv.m('#8ae0f0'); c2 = cv.m('#f4a8e8')
        p = cv.poly(crag, st, grad=(.85, .38)); cv.relit((cv.part == p) & (((cv.X * 2 + cv.Y * 3) % 11) < 1), -.2)
        _opening(cv, p, cx, 28, 12, gy, arch=False)
        for x in (22.5, 50): cv.rect(x, 26, x + 3.5, gy, w, .7, part=p)
        cv.rect(20, 23, 56, 28, w, .85, part=p); cv.relit((cv.mat == w) & ((cv.X % 6) < 1), -.16)
        for (x, y, hh, lean, m) in ((12, 44, 13, -2, c1), (16, 48, 9, 1, c2), (62, 44, 14, 2, c2), (58, 50, 9, -1, c1), (30, 14, 9, -2, c1), (47, 12, 10, 2, c2)):
            cv.poly([(x - 2.6, y), (x + lean - .8, y - hh), (x + lean + .8, y - hh), (x + 2.6, y)], m, grad=(.95, .5), part=p)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    elif kind == 'coast':       # a sea cave the pirates use: wet rock, barnacles, a plank and a lantern
        st = cv.m('#4c6a7a'); w = cv.m('#8a6a44'); sd = cv.m('#e6cf96'); lt = cv.m('#ffd75e')
        p = cv.poly(mound, st, grad=(.8, .36)); cv.relit((cv.part == p) & (((cv.X * 3 + cv.Y) % 12) < 1), -.2); cv.relit((cv.part == p) & (cv.Y > 44), -.12)
        r = random.Random(3)
        for _ in range(26):
            x, y = r.randrange(6, 70), r.randrange(30, 54)
            if cv.mat[y, x] == st: cv.px(x, y, '#d8e4e0')
        _opening(cv, p, cx, 26, 13, gy)
        cv.rect(56, 16, 58, 36, w, .7, part=p); cv.rect(51, 16, 58, 18, w, .8, part=p); cv.rect(50.5, 18, 54.5, 23, lt, .9, part=p); cv.px(52, 20, '#fff3b0', True); cv.px(53, 20, '#fff3b0', True)
        cv.poly([(30, gy), (33, 46), (43, 46), (46, gy)], w, grad=(.5, .8), part=p); cv.relit((cv.mat == w) & ((cv.Y % 4) < 1) & (cv.Y > 44), -.2)
        cv.poly([(2, gy), (8, 50), (18, 52), (24, gy)], sd, grad=(.9, .65), part=p); cv.poly([(54, gy), (60, 51), (70, 50), (74, gy)], sd, grad=(.9, .65), part=p)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    elif kind == 'autumn':      # a barrow under the field: a turf mound, a doorway of field stones, pumpkins left at the door
        tf = cv.m('#9c9440'); e = cv.m('#6e4c34'); st = cv.m('#8a8478'); pk = cv.m('#e08a30'); lf = cv.m('#c8502a')
        p = cv.poly(mound, e, grad=(.75, .4)); cv.repaint((cv.part == p) & (cv.Y < 24 + 5 * np.sin(cv.X * .45)), tf)
        r = random.Random(5)
        for _ in range(16):
            x, y = r.randrange(8, 68), r.randrange(8, 22)
            if cv.mat[y, x] == tf: cv.px(x, y, '#c8502a' if r.random() < .5 else '#e08a30')
        for i, (x, y) in enumerate(((21, 48), (20, 40), (22, 32), (27, 25), (35, 22), (43, 22), (50, 26), (54, 33), (55, 41), (54, 49))): cv.ell(x, y, 4.6, 4.2, st, part=p)
        _opening(cv, p, cx, 28, 11, gy)
        for (x, s_) in ((11, 4.6), (64, 4.0)): cv.ell(x, gy - s_ + .5, s_ + .6, s_, pk, part=p); cv.rect(x - .6, gy - 2 * s_ - 1, x + .6, gy - 2 * s_ + 1, lf, .5, part=p); cv.relit((cv.mat == pk) & ((cv.X % 3) < 1), -.14)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    elif kind == 'fungal':      # a hollow in a bank of mycelium, roofed by one giant cap
        sk = cv.m('#c8d8c8'); cp = cv.m('#7a4a9a'); sp = cv.m('#a8f0e0'); e = cv.m('#2a4a4c')
        p = cv.poly([(5, gy), (7, 40), (14, 26), (24, 18), (52, 18), (62, 26), (69, 40), (71, gy)], e, grad=(.7, .36)); cv.relit((cv.part == p) & (((cv.X * 2 + cv.Y * 3) % 10) < 1), -.16)
        r = random.Random(9)
        for _ in range(14):
            x, y = r.randrange(9, 67), r.randrange(30, 54)
            if cv.mat[y, x] == e: cv.px(x, y, '#a8f0e0', True)
        cv.ell(cx, 12, 34, 9.5, cp, part=p)
        cv.rect(10, 19, 66, 22, sk, .55, part=p); cv.relit((cv.mat == sk) & ((cv.X % 3) < 1), -.22)
        for (x, y, rr) in ((13, 12, 3.0), (26, 7, 3.6), (45, 6, 3.2), (61, 11, 2.8), (37, 13, 2.4), (20, 16, 1.6), (54, 15, 1.8)): cv.ell(x, y, rr, rr * .75, sp, flat=.8, part=p)
        _opening(cv, p, cx, 30, 11, gy, inner=sp)
        for (x, hh) in ((12, 8), (64, 9)): cv.cap(x, gy, x, gy - hh, 1.3, 1.1, sk, part=p); cv.ell(x, gy - hh, 3.6, 2.4, cp, part=p)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    elif kind == 'steppe':      # a khan's barrow: a low mound, a doorway of stacked stone, a horned skull over the lintel
        tf = cv.m('#b4ac5c'); st = cv.m('#a09a8c'); st2 = cv.m('#7e786c'); bn = cv.m('#e8e0c8'); rd = cv.m('#c8402a')
        p = cv.poly([(2, gy), (6, 40), (16, 26), (30, 18), (46, 18), (60, 26), (70, 40), (74, gy)], tf, grad=(.85, .45)); cv.relit((cv.part == p) & (((cv.X * 2 + cv.Y * 5) % 13) < 1), -.15)
        cv.rect(18, 22, 58, gy, st, .62, part=p); cv.relit((cv.mat == st) & ((cv.Y % 6) < 1), -.2); cv.relit((cv.mat == st) & (((cv.X + (cv.Y // 6 % 2) * 5) % 10) < 1), -.2)
        _opening(cv, p, cx, 30, 11, gy, arch=False)
        cv.rect(15, 24, 61, 30, st2, .85, part=p)
        cv.ell(cx, 18, 4.2, 4.6, bn, part=p); cv.rect(cx - 2, 20, cx + 2, 24, bn, .6, part=p); cv.cap(cx - 4, 16, cx - 10, 10, 1.6, .7, bn, part=p); cv.cap(cx + 4, 16, cx + 10, 10, 1.6, .7, bn, part=p)
        cv.px(cx - 2, 18, '#241a16'); cv.px(cx + 1, 18, '#241a16')
        for x in (13, 62): cv.rect(x, 20, x + 1.5, gy, st2, .5, part=p); cv.poly([(x + 1.5, 21), (x + 8 if x < 38 else x - 6.5, 24), (x + 1.5, 27)], rd, lit=.7, part=p)
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    else:                       # barrens: the ossuary door, an arch built of bones
        rk = cv.m('#8a6a5a'); bn = cv.m('#d4cab0'); bn2 = cv.m('#a89e84')
        p = cv.poly(mound, rk, grad=(.75, .38)); cv.relit((cv.part == p) & (((cv.X * 3 + cv.Y * 2) % 11) < 1), -.2)
        for i in range(13):
            a = math.pi + math.pi * i / 12.0; x = cx + math.cos(a) * 17; y = 40 + math.sin(a) * 18
            cv.ell(x, y, 3.4, 3.2, bn if i % 2 == 0 else bn2, part=p)
            if i % 2 == 0: cv.px(x - 1, y, '#241a16'); cv.px(x + 1, y, '#241a16')
        for x in (21, 55):
            for k in range(4): cv.cap(x - 2.5, 43 + k * 4, x + 2.5, 43 + k * 4, 1.6, 1.6, bn2 if k % 2 else bn, part=p)
        _opening(cv, p, cx, 27, 12.5, gy)
        cv.ell(cx, 21, 4.4, 4.2, bn, part=p); cv.rect(cx - 2.4, 23, cx + 2.4, 27, bn, .55, part=p); cv.px(cx - 2, 21, '#241a16'); cv.px(cx + 1, 21, '#241a16'); cv.px(cx - 1, 25, '#241a16'); cv.px(cx + 1, 25, '#241a16')
        cv.mat[(cv.part == p) & (cv.Y > gy)] = -1
    return cv.render()


def gate():
    """What bars the way to a zone's boss: a portcullis of black iron between two stone posts."""
    cv = Cv(56, 44); gy = 41.5; st = cv.m('#6a6470'); ir = cv.m('#3a3640'); gd = cv.m('#e8b230')
    p = cv.rect(2, 8, 10, gy, st, .62); cv.rect(46, 8, 54, gy, st, .62, part=p); cv.rect(1, 4, 55, 10, st, .85, part=p)
    cv.relit((cv.mat == st) & ((cv.Y % 6) < 1), -.2)
    for x in range(12, 46, 5): cv.rect(x, 10, x + 2, gy, ir, .7, part=p)
    for y in (16, 26, 36): cv.rect(10, y, 46, y + 2, ir, .55, part=p)
    for x in range(12, 46, 5): cv.poly([(x - .5, gy), (x + 1, gy + 2.4), (x + 2.5, gy)], ir, lit=.4, part=p)
    cv.ell(28, 7, 2.8, 2.6, gd, part=p)
    return cv.render()


def pillar(z):
    """What holds the roof up in the built dungeons: a base, a shaft and a capital, of whatever the place is built from."""
    col = {'desert': '#c8a468', 'autumn': '#8a6844', 'steppe': '#8a8696', 'barrens': '#c8bea0'}[z]
    cv = Cv(16, 38); st = cv.m(col); gy = 35.5
    p = cv.rect(5, 6, 11, gy, st, .66)
    cv.rect(3, gy - 3, 13, gy, st, .5, part=p); cv.rect(4, gy - 5, 12, gy - 3, st, .76, part=p)        # the base, in two steps
    cv.rect(3, 2, 13, 5, st, .92, part=p); cv.rect(4, 5, 12, 7, st, .7, part=p)                        # the capital
    shaft = (cv.part == p) & (cv.Y > 7.5) & (cv.Y < gy - 5.5)
    cv.lit[shaft & (cv.X < 7)] += .12; cv.lit[shaft & (cv.X > 9.5)] -= .18
    if z == 'desert': cv.relit(shaft & (abs(cv.X - 8) < .6), -.12)                                     # one flute down the middle
    elif z == 'autumn': cv.relit(shaft & ((cv.Y % 9) < 1), -.24); cv.relit(shaft & ((cv.Y % 9) > 7.5), .1)        # timber, bound with rope
    elif z == 'steppe': cv.relit(shaft & ((cv.Y % 6) < 1), -.2)                                         # drums of stone, one on another
    else:
        cv.relit(shaft & ((cv.Y % 5) < 1), -.2)                                                         # bone, stacked: knuckle on knuckle
        for (x, y) in ((6.5, 12), (9.5, 12), (8, 14)): cv.px(x, y, rgb('#2a2420'))
    return cv.render()


def brazier():
    """An iron bowl of coals on a stem: light for a hall."""
    cv = Cv(16, 24); ir = cv.m('#3e3e48'); f = cv.m('#ff8a2a'); gy = 21.5
    p = cv.poly([(3, 10), (13, 10), (11, 14.5), (5, 14.5)], ir, grad=(.78, .42))
    cv.rect(7.2, 14.5, 8.8, gy - 1, ir, .55, part=p); cv.rect(4.5, gy - 1.5, 11.5, gy, ir, .5, part=p)
    cv.ell(8, 7.5, 3.4, 3.8, f, part=p); cv.ell(8, 8.4, 1.8, 2.2, cv.m('#ffe9a8'), flat=.98, part=p)
    cv.rect(2.5, 9.5, 13.5, 11, ir, .82, part=p)
    return cv.render()


HALLS = ['desert', 'autumn', 'steppe', 'barrens']


def props():
    out = {}
    for z in HALLS: out['pillar_' + z] = dict(img=pillar(z), solid=1, harvest=None, hp=0, sway=False, glow=False, foot=[1, 1])
    out['brazier'] = dict(img=brazier(), solid=1, harvest=None, hp=0, sway=False, glow=True, foot=[1, 1])
    for z in ZONES: out['mouth_' + z] = dict(img=mouth(z), solid=1, harvest=None, hp=0, sway=False, glow=z in ('volcanic', 'fungal', 'coast'), foot=[5, 1])
    out['dgate'] = dict(img=gate(), solid=0, harvest=None, hp=0, sway=False, glow=False, foot=None)
    return out


if __name__ == '__main__':
    ims = [mouth(z) for z in ZONES] + [gate()]
    bad = [n for n, im in zip(ZONES + ['dgate'], ims) if components(im) != 1]
    sh = Image.new('RGBA', (80 * 7, 64 * 2), (98, 150, 84, 255))
    for i, im in enumerate(ims): sh.alpha_composite(im, ((i % 7) * 80 + 2, (i // 7) * 64 + 2))
    sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST).convert('RGB').save('/tmp/peek/mouths.png')
    print('pieces not joined:', bad)
