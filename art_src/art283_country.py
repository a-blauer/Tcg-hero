"""1.18.0: what stands and lies in the open country of ten zones, where there was grass and nothing else for screens on end: crags and single great
stones, thickets, tall flowers, fallen giants, and flat on the ground drifts of flowers, long grass, scattered stones and what each zone alone has (dune
ridges, snow drifts, salt, leaves, threads of mushroom, tide lines). Three looks of most. Where they go is art283_strew.py's business. (Mirefen and
Emberfall have their own: art280_lands.py.)
    python3 art283_country.py look [names]     draws them to /tmp/country/look.png on the ground they stand on
    python3 art283_country.py                  writes assets/world/country.png (what stands; entries in data/props.json, sheet "world/country")
                                               and assets/world/strewn.png + data/strewn.json (what lies flat, painted into the ground)"""
import json, math, os, random, sys
import numpy as np
from PIL import Image
from art171_trees import Pic, ramp, crown, limb, leaf_field, sprinkle, RAMP, R
from art171_rocks import boulder
from art300_clumps import carpet, litter, sprays, lights, lush      # 1.20.0: beds of flowers, drifts of leaves, heath, small lights, deeper grass
def rr(*spec): return [tuple(int(RAMP[c.split(':')[0]][int(c.split(':')[1])][i:i + 2], 16) for i in (1, 3, 5)) for c in spec]
def fld(w, h, seed, cell=11):
    r = np.random.RandomState(seed); a = r.rand(h // cell + 3, w // cell + 3); ys = np.arange(h) / cell; xs = np.arange(w) / cell; i, j = ys.astype(int), xs.astype(int); f, g = ys - i, xs - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g)
    return (a[np.ix_(i, j)] * (1 - g) + a[np.ix_(i, j + 1)] * g) * (1 - f)[:, None] + (a[np.ix_(i + 1, j)] * (1 - g) + a[np.ix_(i + 1, j + 1)] * g) * f[:, None]

# ---------------------------------------------------------------- what each zone is made of
Z = {
    'meadow': dict(g='grass_meadow', rock='stone', cap=('grass_meadow', 4, 5), leaf='leaf', bloom=['petal_white', 'petal_yellow'], bark='bark', dress='moss', pet=[('petal_red', 'petal_white'), ('petal_blue', 'petal_white'), ('petal_yellow', 'petal_white')]),
    'forest': dict(g='grass_forest', rock='stone', cap=('leaf_dark', 5, 4), leaf='leaf_dark', bloom=['berry', 'petal_white'], bark='bark_dark', dress='moss', pet=[('petal_violet', 'petal_blue'), ('petal_white', 'leaf'), ('petal_blue', 'petal_violet')]),
    'autumn': dict(g='grass_autumn', rock='stone_warm', cap=('leaf_autumn', 3, 3), leaf='leaf_red', bloom=['petal_red', 'leaf_gold'], bark='bark', dress='leaves', pet=[('leaf_autumn', 'leaf_gold'), ('petal_violet', 'leaf_red'), ('leaf_gold', 'leaf_autumn')]),
    'coast': dict(g='sand', rock='stone_warm', cap=('leaf_teal', 2, 2), leaf='leaf_teal', bloom=['cloth_orange', 'petal_white'], bark='bark_pale', dress='weed', pet=[('cloth_pink', 'petal_white'), ('petal_violet', 'petal_white'), ('petal_yellow', 'petal_white')]),
    'fungal': dict(g='moss_fungal', rock='slate', cap=('moss_fungal', 4, 5), leaf='crystal_violet', bloom=['magic_teal', 'magic_blue'], bark='bark_pale', dress='shelf', pet=[('magic_teal', 'crystal_blue'), ('crystal_violet', 'magic_teal'), ('magic_blue', 'crystal_violet')]),
    'steppe': dict(g='grass_steppe', rock='slate', cap=None, leaf='wheat', bloom=['petal_yellow', 'petal_yellow'], bark='bark', dress='slab', pet=[('petal_yellow', 'wheat'), ('petal_violet', 'wheat'), ('petal_white', 'petal_yellow')]),
    'desert': dict(g='desert', rock='sandstone', cap=None, leaf='grass_steppe', bloom=['cloth_pink', 'petal_yellow'], bark='bark_pale', dress='strata', pet=[('petal_yellow', 'cloth_orange'), ('cloth_pink', 'petal_white'), ('petal_white', 'sand')]),
    'barrens': dict(g='barrens', rock='clay', cap=None, leaf='bark_pale', bloom=['petal_red', 'rust'], bark='bark_pale', dress='hoodoo', pet=[('rust', 'sand'), ('petal_white', 'sand'), ('petal_red', 'sand')]),
    'crystal': dict(g='ground_crystal', rock='slate', cap=None, leaf='cloth_purple', bloom=['crystal_pink', 'crystal_blue'], bark='slate', dress='crystals', pet=[('crystal_pink', 'silver'), ('crystal_blue', 'silver'), ('silver', 'crystal_violet')]),
    'tundra': dict(g='snow', rock='slate', cap=('snow', 7, 5), leaf='leaf_teal', bloom=['petal_red', 'snow'], bark='bark_dark', dress='ice', pet=[('petal_blue', 'ice'), ('petal_violet', 'petal_blue'), ('petal_yellow', 'petal_violet')])}

# ---------------------------------------------------------------- small helpers
def tuft(p, x, y, g, seed, n=4, hi=6, part=6, lo=2):
    r = random.Random(seed)
    for i in range(n):
        a = (i - (n - 1) / 2) * 1.3; H = r.uniform(.6, 1.) * hi
        for k in range(int(H) + 1): p.px(x + a + a * .35 * k / max(1, H), y - k, g[min(len(g) - 1, lo + int(k > H * .35) + int(k > H * .7))], part)
def blossom(p, x, y, c, part=7, s=0):
    m = len(c) - 1
    if s == 0: p.px(x, y, c[m], part); p.px(x + 1, y, c[m - 1], part); p.px(x, y + 1, c[m - 2], part)
    else:
        for a, b, q in ((0, -1, m), (-1, 0, m), (1, 0, m - 1), (0, 1, m - 2), (0, 0, 1)): p.px(x + a, y + b, c[max(0, q)], part)
def slab(p, cx, foot, w, h, c, seed, part=1, lean=0.):
    """A flat stone lying: a lit top, a face cut into courses, its right end in shade."""
    r = random.Random(seed); m = len(c) - 1; top = max(2, int(h * .36)); f = leaf_field(p.w, p.h, seed, (4, 1)); L_ = [r.uniform(-1.5, 1.5) for _ in range(40)]
    for y in range(int(foot - h), int(foot) + 1):
        k = (y - (foot - h)) / h; ww = w * (1 - .10 * (1 - k)) + L_[int(y) % 40] * .8
        if k < .12 or k > .92: ww -= w * .12
        for x in range(int(cx - ww + lean * (1 - k) * h), int(cx + ww + lean * (1 - k) * h) + 1):
            u = (x - cx) / w
            if y < foot - h + top: s = m if u < .45 else m - 1
            else: s = (m - 2 if u < .35 else m - 3) - int(k > .84)
            if y == foot - h + top: s = m - 1 if u < .3 else m - 2
            if y > foot - h + top and int(y + L_[3]) % 5 == 0: s -= 1
            if f[y % p.h, x % p.w] > .84: s -= 1
            p.px(x, y, c[max(0, min(m, s))], part)
def finish(p, c, extra=None):
    d = {1: c[0]}; l = {1: c[1]}
    for k, q in (extra or {}).items(): d[k] = q[0]; l[k] = q[1]
    p.outline(d, l); return p

# ---------------------------------------------------------------- crags and great stones
def crag(z, seed, big=True):
    """A knot of rock standing out of the ground, in the way of its zone; with what grows on it and round its foot."""
    q = Z[z]; r = random.Random(seed * 7 + 3); w, h = (84, 72) if big else (48, 40); p = Pic(w, h); c = ramp(q['rock']); g = ramp(q['g']); foot = h - 5; cap = q['cap']; how = q['dress']; k = seed % 3; S = 1. if big else .56
    X = lambda v: w / 2 + v * S * (-1 if k == 1 else 1); a = lambda v: v * S
    if how == 'slab':                                                  # a pile of flat stones the wind has cut
        L_ = [(-4, 0, 34, 15), (5, -13, 27, 13), (-3, -25, 21, 12), (4, -36, 13, 11)] if k != 2 else [(-14, 0, 22, 13), (17, 0, 17, 19), (-12, -12, 17, 12), (-15, -23, 11, 16), (16, -18, 12, 9)]
        for i, (x, y, ww, hh) in enumerate(L_[:None if big else 3]): slab(p, X(x), foot + a(y), a(ww), a(hh) + 1, c, seed + i)
    elif how == 'strata':                                              # sandstone, in bands
        B = rr('sandstone:0', 'sandstone:1', 'sandstone:2', 'sandstone:3', 'sandstone:4', 'sandstone:5'); K = rr('clay:0', 'clay:1', 'clay:2', 'clay:3', 'clay:4', 'clay:5')
        L_ = [(-12, 0, 24, 13), (18, 0, 15, 12), (-13, -12, 22, 12), (19, -11, 12, 9), (-11, -23, 18, 11), (-13, -33, 13, 9), (-10, -41, 8, 7)] if k == 0 else [(0, 0, 32, 12), (-13, -11, 14, 11), (17, -11, 12, 13), (-14, -21, 12, 10), (18, -23, 10, 9), (1, -31, 25, 11)] if k == 1 else [(-2, 0, 30, 14), (4, -13, 25, 12), (-4, -24, 20, 12), (2, -35, 22, 10)]
        for i, (x, y, ww, hh) in enumerate(L_ if big else L_[:3]): slab(p, X(x), foot + a(y), a(ww), a(hh) + 1, B if i % 2 == 0 else K, seed + i)
    elif how == 'hoodoo':                                              # pillars of red earth, each with a hard stone for a hat
        for i, (x, H, ww) in enumerate(sorted([(-20, 34, 7), (3, 54, 9), (22, 26, 7), (-7, 18, 6)] if k == 0 else [(-22, 22, 7), (-4, 42, 9), (17, 56, 8), (29, 16, 5)] if k == 1 else [(-14, 50, 9), (9, 32, 8), (25, 44, 6)], key=lambda q_: q_[1] % 7)[:4 if big else 2]):
            cx = X(x); H = min(a(H), foot - 9) * (1 if big else .92); m = len(c) - 1; ft = foot - (i % 2) * 2; f = leaf_field(w, h, seed + i, (4, 1))
            for y in range(int(ft - H), int(ft) + 1):
                t = (ft - y) / H; wd = a(ww) * (1.05 + .55 * (1 - t) ** 3 - .22 * math.sin(t * 9 + seed + i) * .5 - .25 * t)
                for x_ in range(int(cx - wd), int(cx + wd) + 1):
                    u = (x_ + .5 - cx) / wd; s = m - 1 if u < -.25 else m - 2 if u < .35 else 1
                    if int(y * .9 + i) % 6 == 0: s -= 1
                    if f[y % h, x_ % w] > .8: s += 1
                    p.px(x_, y, c[max(0, min(m, s))], 1)
            boulder(p, cx + a(1), int(ft - H + a(7)), a(ww) * 1.45, a(5.2), rr('barrens:0', 'barrens:1', 'barrens:2', 'barrens:4', 'barrens:6'), seed + i, seams=False)
    else:
        L_ = [(6, 0, 23, 25), (-20, 1, 16, 14), (27, 2, 10, 8), (-3, 3, 11, 7)] if k == 0 else [(-11, 0, 17, 28), (15, 1, 20, 17), (-29, 2, 9, 7), (4, 3, 9, 6)] if k == 1 else [(-14, 0, 20, 16), (12, 0, 16, 25), (29, 2, 9, 9), (-1, 3, 12, 7)]
        for i, (x, y, rw, rh) in enumerate(L_ if big else [(L_[0][0] * .3, 0, 27, 24), (28, 2, 9, 7)]):
            boulder(p, X(x), int(foot + a(y)) if big else int(foot + (i > 0)), a(rw), a(rh), c, seed * 3 + i, cap=(cap[0], max(2, int(cap[1] * (S if big else .8))), cap[2]) if cap and rw > 10 else None, seams=rw > 10)
    top = [(x, min(y for y in range(h) if p.a[y, x, 3])) for x in range(w) if p.a[:, x, 3].any()]; body = [(x, y) for y, x in zip(*np.nonzero(p.z == 1)) if y < foot - 3]
    ex = {}
    if cap: ex[3] = ramp(cap[0])
    if how == 'moss' and body:                                         # stains of moss, and a few flowers that found a crack
        mo = ramp('leaf_dark'); [[p.px(x + i, y + j, mo[3 + (i == 0)], 1) for i in range(r.randrange(1, 4)) for j in range(r.randrange(1, 3)) if (x + i, y + j) in S_] for S_ in [set(body)] for x, y in r.sample(body, min(len(body), int(9 * S)))]
        [blossom(p, x, y - 1, ramp(q['bloom'][0] if q['bloom'][0] != 'berry' else 'petal_white'), 7) for x, y in r.sample(top, min(len(top), int(5 * S)))]; ex[7] = ramp('leaf')
    if how == 'leaves' and body:
        lv = [ramp('leaf_autumn'), ramp('leaf_red'), ramp('leaf_gold')]; [(p.px(x, y, lv[i % 3][3], 1), p.px(x + 1, y, lv[i % 3][2], 1)) for i, (x, y) in enumerate(r.sample(body, min(len(body), int(16 * S))))]
        x0 = r.choice(top[len(top) // 4: len(top) // 2])[0]; y = min(y for x, y in top if x == x0)      # and a red creeper down one side
        for i in range(int(26 * S)): x0 += r.choice((-1, 0, 0, 1)); [p.px(x0 + d, y + i, ramp('leaf_red')[3 - (d + i) % 3], 1) for d in range(-2, 3) if (x0 + d, y + i) in set(body) and (d * 3 + i * 5) % 7 < 4]
    if how == 'weed' and body:                                         # white with barnacles above, green with weed below
        wd = ramp('leaf_teal'); [(p.px(x, y, ramp('petal_white')[4], 1), p.px(x + 1, y, ramp('petal_white')[2], 1)) for x, y in r.sample([b for b in body if b[1] > foot - 22 * S] or body, min(20, len(body) // 12))]
        for x in range(w):
            col = [y for y in range(h) if p.z[y, x] == 1]
            if col and (x * 7 + seed) % 5 < 3: [p.px(x, col[-1] - j, wd[2 + (j + x) % 2], 1) for j in range(2 + (x * 3 + seed) % 5)]
    if how == 'ice' and top:                                           # long ice under every edge of the snow
        ic = ramp('ice'); 
        for x, y in top:
            sn = [yy for yy in range(h) if p.z[yy, x] == 3]
            if sn and (x * 5 + seed) % 4 == 0: [p.px(x, sn[-1] + 1 + j, ic[4 if j < 2 else 3], 1) for j in range(2 + (x * 3) % 5)]
    if how == 'crystals':                                              # crystals coming through it
        for i in range(4 if big else 2):
            x, y = r.choice(body) if i % 2 else r.choice(top[len(top) // 5: -len(top) // 5]); y = y if i % 2 else y + 7; cc = ramp(r.choice(['crystal_violet', 'crystal_blue', 'crystal_pink'])); H = r.uniform(12, 24) * S; an = r.uniform(-.5, .5)
            for j in (-1, 0, 1): shard(p, x + j * 4 * S, y + abs(j) * 2, H * (1 - .3 * abs(j)), an + j * .35, 3.0 * (.8 if not big else 1), cc)
        ex[5] = ramp('crystal_violet')
    if how == 'shelf' and body:                                        # shelves of fungus, lit from under
        sh = ramp('magic_teal'); cp = ramp('crystal_violet')
        for i in range(int(7 * S) + 1):
            x, y = r.choice(body); ww = r.randrange(4, 8) * (1 if big else .7)
            for d in range(int(-ww), int(ww) + 1): 
                t = 1 - (d / ww) ** 2; [p.px(x + d, y - j, cp[4 if j == int(2.4 * t) else 3 if d < 0 else 2], 5) for j in range(int(2.4 * t) + 1)]; abs(d) < ww * .8 and p.px(x + d, y + 1, sh[4 if d % 2 else 3], 5)
        ex[5] = cp
    finish(p, c, ex); gd = [2, 3, 4, 5, 6] if z not in ('desert', 'barrens', 'coast') else None      # what grows at its foot, over the edge, so it sits in the ground and not on it
    for i in range(int(w / 5.2)):
        x = 4 + i * 5.2 + r.uniform(-2, 2); col = [y for y in range(h) if p.a[y, int(min(w - 1, x)), 3]]
        if not col or r.random() < .30: continue
        y = min(h - 2, col[-1] + r.randrange(0, 2)); tg = g if gd else ramp({'desert': 'grass_steppe', 'barrens': 'barrens', 'coast': 'grass_steppe'}[z]); tuft(p, x, y, tg, seed * 31 + i, r.randrange(2, 5), r.uniform(3, 7) * (1 if big else .8), 6, 2 if z != 'tundra' else 4)
    return p
def shard(p, x, y, H, a, w, c, part=5):
    dx, dy = math.sin(a), -math.cos(a); nx, ny = -dy, dx; m = len(c) - 1
    for i in range(int(H * 2) + 1):
        t = i / (H * 2); ww = w * (1 if t < .68 else (1 - t) / .32)
        for j in np.arange(-ww, ww + .01, .5): f = j / max(.5, w); p.px(x + dx * H * t + nx * j, y + dy * H * t + ny * j, c[m if f < -.45 else m - 1 if f < .15 else m - 2 if f < .7 else m - 3], part)

# ---------------------------------------------------------------- thickets
def thicket(z, seed):
    """Bushes grown into one another: a long low mass, in flower or in berry; in the Barrens a tangle of thorn, in Sporehollow a crowd of puffballs."""
    q = Z[z]; r = random.Random(seed * 5 + 1); w, h = 72, 46; p = Pic(w, h); foot = h - 4; k = seed % 3; tw = ramp(q['bark'])
    if z == 'fungal':
        fr = leaf_field(w, h, seed + 3, (2, 1)); c = ramp('cloth_white'); v = ramp('crystal_violet'); L_ = [(18, 0, 13), (39, -1, 17), (58, 1, 11), (28, 3, 8), (50, 4, 6)] if k == 0 else [(24, -1, 17), (47, 0, 12), (62, 2, 8), (36, 4, 7), (9, 3, 6)] if k == 1 else [(14, 1, 10), (33, 0, 13), (54, -1, 15), (43, 4, 6), (23, 4, 6)]
        for x, y, R_ in L_:
            for yy in range(h):
                for xx in range(w):
                    u, t = (xx + .5 - x) / R_, (yy + .5 - (foot + y - R_ * .82)) / (R_ * .86)
                    if u * u + t * t < 1: d = -.55 * u - .75 * t + .10 * math.sin(xx * 1.7 + yy * 2.3); p.px(xx, yy, (c if fr[yy, xx] < .78 else v)[max(1, min(4, int(2.6 + 2.2 * d)))], 2)
            for i in range(int(R_ * .8)): a = r.uniform(0, 6.28); e = r.uniform(.1, .7); X, Y = x + math.cos(a) * R_ * e, foot + y - R_ * .82 + math.sin(a) * R_ * e * .8; p.px(X, Y, v[3], 2); p.px(X + 1, Y, v[2], 2)
            for i in range(3): p.px(x - 1 + i, foot + y - R_ * 1.66 + 1, v[1], 2)
        finish(p, c, {2: [v[0], v[1]]})
    elif z == 'barrens':
        c = rr('bark_dark:0', 'bark_dark:1', 'bark:2', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3')
        for i in range(17):
            x0 = r.uniform(12, 60); a = r.uniform(-1.3, 1.3); L_ = r.uniform(18, 34); x, y = x0, foot; bend = r.uniform(-.09, .09)
            for j in range(int(L_ * 1.6)):
                t = j / (L_ * 1.6); x += math.sin(a) * .62; y -= max(.0, math.cos(a)) * .60; a += bend; s = (3 if i % 3 else 2) + int(t > .4) + int(t > .8); p.px(x, y, c[min(5, s)], 1); t < .5 and p.px(x + 1, y, c[max(1, s - 1)], 1)
                if j % 6 == 3: [p.px(x + e * d, y - d, c[min(5, s + 1)], 1) for d in (1, 2) for e in ((1, -1)[j // 6 % 2],)]
        for i in range(6): X, Y = r.choice([(x, y) for y, x in zip(*np.nonzero(p.z == 1)) if y < foot - 12]); blossom(p, X, Y, ramp('petal_red' if k != 2 else 'rust'), 7)
        finish(p, c, {7: ramp('petal_red')})
    else:
        c = ramp(q['leaf']); c = c if len(c) > 5 else [c[0]] + c
        if z == 'steppe': c = rr('grass_steppe:1', 'grass_steppe:2', 'grass_steppe:3', 'grass_steppe:5', 'grass_steppe:6', 'wheat:4')
        if z == 'desert': c = rr('grass_steppe:0', 'grass_steppe:1', 'grass_steppe:3', 'grass_steppe:4', 'grass_steppe:6', 'sand:6')
        if z == 'crystal': c = rr('cloth_purple:0', 'crystal_violet:0', 'crystal_violet:1', 'crystal_violet:2', 'silver:2', 'silver:4')
        balls = [(36, 25, 19, 15), (17, 30, 14, 11), (56, 30, 14, 12), (27, 19, 12, 10), (46, 20, 12, 10), (8, 35, 7, 6.5), (65, 35, 7, 6.5), (36, 33, 17, 9), (20, 36, 10, 6), (53, 36, 10, 6)]
        if k == 1: balls = [(25, 24, 18, 16), (51, 30, 16, 12), (14, 32, 11, 9), (33, 17, 11, 9), (60, 34, 9, 8), (44, 24, 11, 9), (30, 35, 15, 8), (52, 37, 11, 6)]
        if k == 2: balls = [(47, 24, 18, 16), (21, 30, 16, 12), (60, 32, 10, 9), (41, 16, 11, 9), (9, 34, 8, 7), (28, 24, 11, 9), (42, 35, 15, 8), (19, 37, 11, 6)]
        for x in (18, 30, 42, 55): limb(p, x, foot, x + r.uniform(-3, 3), foot - 9, 2, 1, tw)
        crown(p, balls, c, seed + 60, 1, leaf=(2, 2) if z not in ('meadow', 'forest') else (3, 2), rough=.22, grain=.22, bias=-.02)
        if z == 'tundra':
            sn = ramp('snow')
            for x in range(w):
                ys = [y for y in range(h) if p.z[y, x] == 2]
                if ys: [p.px(x, ys[0] + j, sn[7 if j == 0 and x < 40 else 6 if x < 46 else 5], 3) for j in range(int(2.6 + 2.2 * math.sin(x * .5 + seed) + (x * 7) % 3 * .5))]
        b = ramp(q['bloom'][k % 2]); n = {'meadow': 34, 'steppe': 40, 'desert': 26, 'coast': 26, 'autumn': 20, 'forest': 15, 'crystal': 26, 'tundra': 14}[z]
        def one(P_, x, y, r_): blossom(P_, x, y, b, 2, 0 if r_.random() < .75 else 1)
        sprinkle(p, 2, n, seed + 9, one, .05, .92); finish(p, c, {1: tw, 2: c, 3: ramp('snow')[3:]})
    g = ramp(q['g'] if z not in ('desert', 'barrens', 'coast') else 'grass_steppe')
    for i in range(11): tuft(p, 6 + i * 6 + r.uniform(-2, 2), h - 3 - (i in (0, 10)) * 3, g, seed * 17 + i, r.randrange(2, 4), r.uniform(3, 6), 6, 2 if z != 'tundra' else 4)
    return p

# ---------------------------------------------------------------- what stands tall: flowers and seed heads
def tall(z, seed):
    """A stand of whatever grows highest there, taller than grass and not in anybody's way."""
    q = Z[z]; r = random.Random(seed * 11 + 5); w, h = 30, 40; p = Pic(w, h); foot = h - 3; k = seed % 3; st = ramp({'meadow': 'leaf', 'forest': 'leaf_dark', 'autumn': 'grass_autumn', 'coast': 'leaf_teal', 'fungal': 'bark_pale', 'steppe': 'grass_steppe', 'desert': 'grass_steppe', 'barrens': 'bark_pale', 'crystal': 'silver', 'tundra': 'bark' if k != 2 else 'leaf_dark'}[z]); m = len(st) - 1
    def stem(x, H, lean=0., wd=1, lo=2):
        for i in range(int(H)): t = i / H; X = x + lean * t * t; p.px(X, foot - i, st[min(m, lo + int(t > .4))], 1); wd > 1 and p.px(X + 1, foot - i, st[max(0, min(m, lo - 1))], 1)
        return x + lean, foot - H
    def leaves(x, n=3, l=5):
        for i in range(n): s = -1 if i % 2 else 1; [p.px(x + s * j, foot - 2 - i * 3 - int(1.6 * math.sin(j / l * 3)), st[min(m, 3 + int(j > l / 2))], 1) for j in range(1, l)]
    n = 5; xs = [5 + i * 5 + r.uniform(-1.4, 1.4) for i in range(n)]; order = sorted(range(n), key=lambda i: (i * 3 + seed) % n); part = 4; col = {}
    for o, i in enumerate(order):
        x = xs[i]; H = r.uniform(17, 32) * (1 - .10 * abs(i - 2)); ln = (i - 2) * .9 + r.uniform(-1, 1)
        if z == 'meadow' and k == 0 or z == 'forest' and k == 1:           # foxgloves: bells all down one side
            c = ramp('cloth_pink' if z == 'meadow' else 'petal_violet'); X, Y = stem(x, H, ln); leaves(x, 3, 6); m2 = len(c) - 1
            for j in range(int(H * .62)): t = j / (H * .62); ww = 1 + t * 1.7; [p.px(X - ln * .2 * t + d, Y + j, c[max(1, min(m2, m2 - (d > 0) - (j % 3 == 2)))], part) for d in range(int(-ww), int(ww) + 1) if (j + d) % 4]
            col[4] = c
        elif z == 'meadow' and k == 1:                                     # cow parsley: plates of white
            c = ramp('petal_white'); X, Y = stem(x, H, ln); leaves(x, 3, 5); [[p.px(X + d, Y + (abs(d) > 2) + e, c[4 - e * 2 - (d > 2)], part) for e in (0, 1)] for d in range(-4, 5) if (d + i) % 5]; [p.px(X + d, Y + 2 + abs(d) // 2 * 0, st[3], 1) for d in (-2, 2)]; col[4] = c
        elif z == 'meadow' or z == 'forest' and k == 2:                    # poppies, bluebells
            c = ramp('petal_red' if z == 'meadow' else 'petal_blue'); X, Y = stem(x, H * .74, ln * 1.3); leaves(x, 2, 5)
            if z == 'meadow': [p.px(X + a, Y + b, c[s], part) for a, b, s in ((-2, 0, 4), (-1, 0, 3), (0, 0, 0), (1, 0, 3), (2, 0, 2), (-1, -1, 4), (0, -1, 4), (1, -1, 3), (-1, 1, 3), (0, 1, 2), (1, 1, 2))]
            else: [[p.px(X - 1 - j % 2 + a, Y + j * 3 + b, c[4 - a - b], part) for a in (0, 1) for b in (0, 1)] for j in range(4)]
            col[4] = c
        elif z == 'forest':                                                # bracken
            c = ramp('leaf'); X, Y = stem(x, H * .9, ln * 2.4); [[p.px(X - ln * 2.4 * (1 - (1 - j / H) ** 2) * .5 + s * e, Y + j + e // 2, st[4 if e < 3 else 5 if s < 0 else 3], 1) for e in range(1, int(2 + j * .32))] for j in range(0, int(H * .74), 2) for s in (-1, 1)]
        elif z == 'autumn':                                                # teasels, goldenrod, seed heads
            c = ramp(['petal_violet', 'leaf_gold', 'bark_pale'][k]); X, Y = stem(x, H, ln); leaves(x, 2, 5)
            if k == 1: [p.px(X + d + j * .5, Y + j, c[4 - (d + j) % 3], part) for j in range(10) for d in range(-1 - j // 3, 2 + j // 3) if (d * 3 + j) % 4]
            else: [p.px(X + d, Y + j, c[max(1, min(4, 3 - d + (j < 2)))], part) for j in range(7) for d in range(-2, 3) if abs(d) < 2 or 1 < j < 5]; [p.px(X + d, Y + 7 + abs(d) // 2, st[4], 1) for d in (-3, -2, 2, 3)]
            col[4] = c
        elif z in ('coast', 'steppe') and k != 1:                          # plumes: dune grass, feather grass
            c = rr('sand:3', 'sand:4', 'sand:6', 'sand:7', 'petal_white:4') if z == 'coast' else rr('grass_steppe:3', 'wheat:2', 'wheat:3', 'wheat:4', 'wheat:5'); X, Y = stem(x, H, ln * 2); [p.px(x + (i - 2) * .5 + s * j * .5, foot - 1 - j * 1.4 + j * j * .07, st[3 + (j > 5)], 1) for s in (-1, 1) for j in range(9)]
            for j in range(13): ww = 2.3 * math.sin(min(3.1, (j + 1) * .24)); [p.px(X + d + (13 - j) * .16 * (1 if ln >= 0 else -1), Y + j - 3, c[max(1, min(4, 3 - (d > 0) + (d < -1) + (j % 3 == 0)))], part) for d in range(int(-ww), int(ww) + 1)]
            col[4] = c
        elif z == 'coast' or z == 'steppe':                                # sea holly; thistles
            c = ramp('petal_blue' if z == 'coast' else 'petal_violet'); X, Y = stem(x, H * .8, ln); leaves(x, 4, 5); [p.px(X + d, Y + j, c[max(1, min(4, 3 - d + (j < 1)))], part) for j in range(5) for d in range(-2, 3) if abs(d) + abs(j - 2) < 4]; [p.px(X + d, Y + 3 + (abs(d) < 3), st[min(m, 5) if d < 0 else 3], 1) for d in (-4, -3, 3, 4)]; [p.px(X + d, Y - 1 - (d == 0), c[4], part) for d in (-1, 0, 1)]; col[4] = c
        elif z == 'desert':
            if k == 0:                                                     # an agave, and the one flower stalk of its life
                c = ramp('leaf_teal')
                if o == 0:
                    for j in range(9): a = -1.35 + j * .3375; [p.px(15 + math.sin(a) * t * 12 + d, foot - 2 - math.cos(a) * t * 13 * (1 - .15 * t) + (t * t * 2.4 if abs(a) > .9 else 0), c[min(4, (3 if a < .2 else 2) + (d == 0))], 1) for t in np.arange(0, 1, .06) for d in range(0, 3 if t < .55 else 2 if t < .85 else 1)]
                    X, Y = 15, foot - 33; [p.px(X + d, foot - 6 - j, st[4 - d], 1) for j in range(27) for d in (0, 1)]; [[p.px(X + s * e, Y + j * 5 + e // 3, st[4], 1) for e in range(1, 6 - j)] for j in range(4) for s in (-1, 1)]; [blossom(p, X + s * (5 - j), Y + j * 5 - 1, ramp('petal_yellow'), part) for j in range(4) for s in (-1, 1)]; blossom(p, X, Y - 2, ramp('petal_yellow'), part)
                col[4] = ramp('petal_yellow')
            elif k == 1:                                                   # ocotillo: whips with a flame at each tip
                X, Y = stem(15 + (i - 2) * 1.2, H * 1.05, (i - 2) * 4.6, 2, 3); c = ramp('petal_red'); [p.px(X + a, Y - 2 + j, c[4 - j // 2], part) for j in range(5) for a in ((0, 1) if j < 4 else (0,))]; [p.px(15 + (i - 2) * 1.2 + (i - 2) * 4.6 * (j / H) ** 2 + (1 if j % 4 else -1), foot - j, ramp('leaf')[4], 1) for j in range(4, int(H), 3)]; col[4] = c
            else:                                                          # prickly pear
                c = ramp('grass_swamp'); x_, y_, a_, b_ = [(15, 7, 5.5, 7), (8, 15, 5, 6), (21, 17, 5, 6), (14, 23, 4.6, 5.4), (24, 27, 4, 4.6)][o]
                for yy in range(h):
                    for xx in range(w):
                        u, t = (xx + .5 - x_) / a_, (yy + .5 - (foot - y_)) / b_
                        if u * u + t * t < 1: d = -.6 * u - .5 * t; p.px(xx, yy, (ramp('sand')[7] if (xx * 2 + yy * 3) % 9 == 0 else c[max(2, min(6, int(4.2 + 2 * d)))]), 1)
                o > 1 and [blossom(p, x_ - 2 + 3 * e, foot - y_ - b_ - 1 + e, ramp('cloth_pink'), part) for e in (0, 1)]; col[4] = ramp('cloth_pink')
        elif z == 'barrens':                                               # dead thistle; bone reeds; black poppies
            c = rr(*[['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark:3', 'bark_pale:2'], ['bark_pale:0', 'bark_pale:2', 'sand:5', 'sand:6', 'petal_white:4'], ['ink:0', 'obsidian:1', 'obsidian:2', 'petal_red:2', 'petal_red:4']][k]); X, Y = stem(x, H * .86, ln * 1.4); leaves(x, 1, 4)
            if k == 1: [p.px(X + d, Y + j, c[4 - d - (j > 4)], part) for j in range(8) for d in (0, 1)]
            else: [p.px(X + d, Y + j, c[max(1, min(4, 3 - d + (j < 1)))], part) for j in range(4) for d in range(-2, 3) if abs(d) + abs(j - 1.5) < 3.2]; k == 0 and [p.px(X + d * 3, Y - 1 + e, c[3], part) for d in (-1, 1) for e in (0, 2)]
            col[4] = c
        elif z == 'crystal':                                               # star lilies, glass reeds, silver bells
            c = ramp(['crystal_pink', 'crystal_blue', 'magic_violet'][k]); X, Y = stem(x, H * .9, ln * 1.2)
            if k == 1: shard(p, X, Y + 6, 11, ln * .05, 1.8, c, part)
            elif k == 0: [p.px(X + a, Y + b, c[s], part) for a, b, s in ((0, -3, 4), (0, -2, 4), (0, -1, 3), (0, 0, 4), (-1, 0, 4), (1, 0, 3), (-2, 0, 4), (2, 0, 3), (-3, -1, 4), (3, -1, 3), (-1, 1, 3), (1, 1, 2), (-2, 2, 3), (2, 2, 2))]
            else: [[p.px(X + (j % 2 * 2 - 1) * 2 + a, Y + j * 4 + b, c[4 - a - (b > 1)], part) for a in (0, 1) for b in range(3)] for j in range(4)]
            leaves(x, 2, 5); col[4] = c
        elif z == 'tundra':                                                # frozen bulrushes, rimed seed heads, snowdrops
            c = rr(*[['bark_dark:0', 'bark_dark:1', 'bark:2', 'bark:3', 'snow:7'], ['snow:2', 'snow:4', 'snow:5', 'snow:6', 'snow:7'], ['leaf_dark:1', 'leaf_dark:3', 'snow:5', 'snow:6', 'snow:7']][k]); X, Y = stem(x, H * (.95 if k < 2 else .55), ln)
            if k == 0: [p.px(X + d, Y + j, c[4 if j < 2 else 3 - d], part) for j in range(9) for d in (0, 1, 2)]
            elif k == 1: [p.px(X + round(math.cos(a) * e), Y + round(math.sin(a) * e), c[4 if e > 2 else 2], part) for a in np.arange(0, 6.28, .785) for e in range(4)]
            else: [p.px(X + 1 + a, Y + b, c[4 - (a > 0) - (b > 2)], part) for a in range(3) for b in range(4) if not (b == 0 and a != 1)]; leaves(x, 2, 5)
            col[4] = c
        elif z == 'fungal':                                                # ink caps, a coral of fungus, lantern stalks
            c = ramp(['crystal_violet', 'cloth_pink', 'magic_teal'][k])
            if k == 1: X, Y = stem(15 + (i - 2) * 2.2, H * .7, (i - 2) * 2.4, 2, 2); [[p.px(X + s * e * .8, Y + 5 - e * 1.6, c[min(4, 2 + e // 2)], part) for e in range(6)] for s in (-1, 0, 1)]
            else:
                X, Y = stem(x, H, ln * .8, 2, 3)
                if k == 0: [p.px(X + d, Y + j, c[max(1, min(4, 3 - (d > 1) + (d < -1) - (j > 7)))], part) for j in range(-2, 9) for d in range(-3, 5) if abs(d - .5) < 1.2 + (j + 2) * .32]
                else: [p.px(X + 2 + d, Y + 1 + j, c[4 if abs(d) < 2 and j in (1, 2, 3) else 3], part) for j in range(5) for d in range(-2, 3) if abs(d) + abs(j - 2) < 4]; p.px(X + 1, Y, st[3], 1)
            col[4] = c
    finish(p, st, {4: col.get(4, st), 1: st}); g = ramp(q['g'] if z not in ('desert', 'barrens', 'coast') else 'grass_steppe')
    for i in range(5): tuft(p, 4 + i * 5.4 + r.uniform(-1, 1), h - 2 - (i % 4 == 0), g, seed * 19 + i, 3, r.uniform(4, 8), 6, 2 if z != 'tundra' else 4)
    return p

# ---------------------------------------------------------------- fallen giants
def trunk_(z, seed):
    """A great tree that came down long ago, with whatever has moved in since. (On the Coast it drifted here; in the Barrens it is a rib.)"""
    if z == 'barrens': return bone_(seed)
    q = Z[z]; r = random.Random(seed * 13 + 7); w, h = 112, 46; p = Pic(w, h); foot = h - 6; k = seed % 2; flip = k == 1; wood = ramp({'coast': 'bark_pale', 'desert': 'bark_pale', 'barrens': 'bark_pale', 'fungal': 'cloth_white', 'crystal': 'crystal_violet', 'tundra': 'bark_dark', 'forest': 'bark_dark'}.get(z, 'bark')); m = len(wood) - 1; ring = ramp('wood_light' if z not in ('fungal', 'crystal') else 'cloth_white' if z == 'fungal' else 'crystal_blue'); f = leaf_field(w, h, seed + 2, (6, 1))
    if z == 'barrens': wood = rr('bark:1', 'bark_pale:1', 'sand:4', 'sand:6', 'petal_white:3', 'petal_white:4'); m = 5
    mx = lambda x: w - 1 - x if flip else x
    for x in range(8, 98):                                                     # the trunk, thick at the left where it broke, thin at the right
        t = (x - 8) / 90; half_ = 10.5 - 5.2 * t; cy = foot - half_ - 1 + 2.2 * math.sin(t * 3 + seed) * .7
        for y in range(int(cy - half_), int(cy + half_) + 1):
            if x > 88 + (y * 7 + seed * 3) % 10: continue
            v = (y + .5 - cy) / half_; s = m if v < -.62 else m - 1 if v < -.1 else m - 2 if v < .5 else 1; s -= int(f[y % h, x] > .66 and v > -.5); s = max(1, min(m, s)); p.px(mx(x), y, wood[s], 1)
    for bx, L_, a, ww in ((44, 21, -.75, 3.4), (66, 17, .55, 2.8), (84, 12, -.35, 2.2)):      # stubs of its branches
        t = (bx - 8) / 90; y0 = foot - (10.5 - 5.2 * t) * 1.6
        for j in range(int(L_ * 1.5)): e = j / (L_ * 1.5); wd = ww * (1 - .6 * e); X, Y = bx + math.sin(a) * L_ * e + 3 * e * e, y0 - math.cos(a) * L_ * e; [p.px(mx(X + d), Y, wood[max(1, min(m, m - 1 - int(d > 0)))], 1) for d in np.arange(-wd / 2, wd / 2 + .01, .5)]
    cx, cy = 9, foot - 11.5
    for y in range(h):                                                         # the broken end: rings, and hollow
        for x in range(0, 24):
            u, v = (x + .5 - cx) / 6.4, (y + .5 - cy) / 11.6; q_ = u * u + v * v
            if q_ < 1: p.px(mx(x), y, ring[0] if q_ < .30 else ring[2] if q_ < .46 else ring[4] if q_ < .68 and v < .4 else ring[3] if q_ < .8 else ring[1], 8)
    ex = {8: [wood[0], wood[0]]}; top = {}
    for x in range(w):
        ys = [y for y in range(h) if p.z[y, x] == 1]
        if ys: top[x] = ys[0]
    if z in ('meadow', 'forest', 'autumn', 'fungal', 'steppe'):
        mo = ramp({'meadow': 'grass_meadow', 'forest': 'leaf_dark', 'autumn': 'leaf_autumn', 'fungal': 'moss_fungal', 'steppe': 'grass_steppe'}[z])
        for x, y in top.items():
            if foot - 30 < y and math.sin(x * .17 + seed) + .5 * math.sin(x * .41) > -.35: [p.px(x, y + j - 1, mo[max(1, min(len(mo) - 1, (5 if len(mo) > 5 else 3) - (j > 1) - (j > 3)))], 3) for j in range(int(3 + 2.5 * math.sin(x * .7 + seed) + (x * 5) % 3))]
        ex[3] = mo
    if z == 'tundra':
        for x, y in top.items(): [p.px(x, y + j - 2, ramp('snow')[7 if j < 2 else 6 if j < 4 else 5], 3) for j in range(int(4.6 + 1.6 * math.sin(x * .3 + seed)))]
        ex[3] = ramp('snow')[3:]
    if z in ('forest', 'fungal', 'autumn'):                                    # shelves of fungus along its side
        cp = ramp({'forest': 'fur_cream', 'fungal': 'magic_teal', 'autumn': 'cloth_orange'}[z])
        for i in range(6):
            X = 24 + i * 11 + r.uniform(-3, 3); Y = foot - 5 - r.uniform(0, 6) * (1 - i / 9); ww = r.randrange(3, 6); [[p.px(mx(X + d), Y - j, cp[min(4, 3 + (j > 0) - (d > 1))], 5) for j in range(int(2.6 * (1 - (d / (ww + .5)) ** 2)) + 1)] for d in range(-ww, ww + 1)]; [p.px(mx(X + d), Y + 1, cp[1], 5) for d in range(-ww + 1, ww)]
        ex[5] = cp
    if z == 'crystal':
        for i in range(4): X = r.uniform(26, 90); shard(p, mx(X), foot - 11 + (X - 8) / 90 * 6, r.uniform(8, 15), r.uniform(-.5, .5), 2.4, ramp(['crystal_pink', 'crystal_blue'][i % 2]))
        ex[5] = ramp('crystal_pink')
    if z == 'coast':
        for i in range(26): X = r.randrange(16, 92); t = (X - 8) / 90; Y = foot - r.uniform(2, 13) * (1 - .5 * t); p.px(mx(X), Y, ramp('petal_white')[4], 1); p.px(mx(X) + 1, Y, ramp('petal_white')[2], 1)
        for i in range(9): X = r.randrange(20, 88); [p.px(mx(X) + (j // 3) % 2, foot - 9 + j, ramp('leaf_teal')[2 + j % 2], 1) for j in range(9)]
    finish(p, wood, ex); g = ramp(q['g'] if z not in ('desert', 'barrens', 'coast') else 'grass_steppe')
    for i in range(20): tuft(p, 5 + i * 5.3 + r.uniform(-2, 2), h - 4 - (i in (0, 1, 18, 19)) + r.randrange(-1, 2), g, seed * 23 + i, r.randrange(2, 5), r.uniform(3, 7), 6, 2 if z != 'tundra' else 4)
    if z in ('meadow', 'forest', 'autumn', 'steppe'): [blossom(p, 8 + r.random() * 92, h - 6 - r.random() * 3, ramp(q['pet'][0][0]), 7) for _ in range(7)]
    return p

def bone_(seed):
    """A thigh bone longer than a cart, half in the dust."""
    w, h = 112, 46; p = Pic(w, h); c = rr('bark:1', 'bark_pale:1', 'sand:4', 'sand:6', 'petal_white:3', 'petal_white:4'); foot = h - 6; r = random.Random(seed); flip = seed % 2; mx = lambda x: w - 1 - x if flip else x; f = leaf_field(w, h, seed, (5, 1))
    def put(x, y, u, v): s = 5 if v < -.55 else 4 if v < -.05 and u < .6 else 3 if v < .45 else 2 if v < .8 else 1; s -= int(f[int(y) % h, int(x) % w] > .74); p.px(mx(x), y, c[max(1, s)], 1)
    for x in range(14, 96):
        t = (x - 14) / 82; hf = 5.4 + 2.6 * abs(2 * t - 1) ** 2.4; cy = foot - 9 + 3.4 * math.sin(math.pi * t) + t * 2
        for y in range(int(cy - hf), int(cy + hf) + 1): put(x, y, 0, (y + .5 - cy) / hf)
    for x0, y0, rx, ry in ((13, foot - 14, 8.5, 7), (12, foot - 5, 8, 6.4), (97, foot - 11, 7.5, 6), (99, foot - 4, 7, 5.6)):
        for y in range(h):
            for x in range(w):
                u, v = (x + .5 - x0) / rx, (y + .5 - y0) / ry
                if u * u + v * v < 1: put(x, y, u, v * .8 + u * .35)
    for i in range(3): X = 34 + i * 17 + r.uniform(-4, 4); [p.px(mx(X + j), foot - 12 + j * .5 + (j % 3 == 0), c[1], 1) for j in range(7)]
    finish(p, c); d = ramp('barrens')
    for x in range(20, 94):                                                    # the dust it lies in, drifted up along it
        for j in range(int(3 + 2.4 * math.sin(x * .16 + seed)) + (x % 2)): p.px(mx(x), foot + 2 - j, d[4 if j else 5], 9)
    for i in range(6): tuft(p, 14 + i * 17 + r.uniform(-4, 4), h - 4, ramp('grass_steppe'), seed * 7 + i, 3, r.uniform(3, 6), 6, 2)
    return p

# ================================================================== what lies flat, painted into the ground
def shape(w, h, seed, rough=.55, cell=13):
    """How far inside a loose patch each pixel is: 1 in the middle, 0 at a wandering edge."""
    yy, xx = np.mgrid[0:h, 0:w]; u, v = (xx + .5 - w / 2) / (w * .5), (yy + .5 - h / 2) / (h * .5); f = fld(w, h, seed, cell); f2 = fld(w, h, seed + 1, cell * 2); return np.minimum(1 - np.hypot(u, v) + (f - .5) * rough + (f2 - .5) * rough * .8, np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]) / 9. - .1)
def drift(z, seed, size=(128, 72), pets=None, thick=1.):
    """Flowers by the hundred: thick in the middle and one by one at the edge, two kinds of them growing in patches, in grass a little deeper than the rest."""
    q = Z[z]; r = random.Random(seed * 3 + 2); w, h = size; p = Pic(w, h); S = shape(w, h, seed); g = ramp(q['g'] if z != 'coast' else 'grass_steppe'); A, B = [ramp(c) for c in (pets or q['pet'][(seed // 3) % 3])]; mix = fld(w, h, seed + 7, 15); lo = 2 if z not in ('tundra', 'desert', 'barrens') else 3
    for _ in range(int(w * h / 15 * thick)):                              # short blades
        x, y = r.randrange(2, w - 2), r.randrange(4, h - 1)
        if S[y, x] > .06 + r.random() * .34: H = r.randrange(2, 5); d = r.choice((-1, 0, 0, 1)); [p.px(x + (d if k > 1 else 0), y - k, g[min(len(g) - 1, lo + (k > 0) + (k > 1) * (1 + (x + y) % 2))]) for k in range(H)]
    at = []
    for _ in range(int(w * h / 26 * thick)):
        x, y = r.randrange(3, w - 4), r.randrange(4, h - 4)
        if S[y, x] > .08 + r.random() ** 1.6 * .62 and all(abs(x - a) + abs(y - b) > 3 for a, b in at[-60:]): at.append((x, y))
    for x, y in sorted(at, key=lambda t: t[1]):
        c = A if mix[y, x] + r.uniform(-.13, .13) > .5 else B; m = len(c) - 1; k = r.random()
        if k < .52: p.px(x, y, c[m]); p.px(x + 1, y, c[m - 1]); p.px(x, y + 1, c[m - 2]); p.px(x + 1, y + 1, g[lo])
        elif k < .80:
            for a, b, s in ((0, -1, m), (-1, 0, m), (1, 0, m - 1), (0, 1, m - 2)): p.px(x + a, y + b, c[max(0, s)])
            p.px(x, y, ramp('petal_yellow')[3] if c is not ramp('petal_yellow') else c[1]); p.px(x, y + 2, g[lo])
        else: p.px(x, y, c[m]); p.px(x, y + 1, g[lo])
    return p
def longgrass(z, seed, size=(112, 64)):
    """Grass nobody has walked on: long blades in tufts, the ones in front over the ones behind, laid over by the wind in places, with hollows, seed heads and a
    few flowers in it."""
    r = random.Random(seed * 5 + 4); w, h = size; p = Pic(w, h); S = shape(w, h, seed, .62, 12); q = Z[z]; g = ramp(q['g']) if z not in ('coast', 'desert', 'barrens') else ramp('grass_steppe'); tips = ramp({'steppe': 'wheat', 'coast': 'sand', 'autumn': 'leaf_autumn', 'desert': 'sand'}.get(z, q['g'])); wind = fld(w, h, seed + 3, 19); thin = fld(w, h, seed + 8, 8); dk = fld(w, h, seed + 5, 11); dry = z in ('steppe', 'coast', 'autumn', 'desert'); at = []
    for _ in range(w * h // 9): at.append((r.randrange(2, w - 3), r.randrange(10, h - 1)))
    for x, y in sorted(at, key=lambda t: t[1]):
        s_ = S[y, x]
        if s_ < .10 + r.random() ** 2 * .34 or thin[y, x] < .27: continue
        H = int(min(10, 4 + s_ * 9) * r.uniform(.62, 1.15) * (.7 + .5 * thin[y, x])); d = (wind[y, x] - .40) * 7; lo = 1 + int(dk[y, x] > .34) + int(dk[y, x] > .66)
        for b in (-1, 0, 1):
            Hb = H - abs(b) * r.randrange(1, 3)
            for k in range(Hb): t = k / max(1, Hb); p.px(x + b + (d + b * 1.6) * t * t, y - k + (b != 0), g[max(1, min(len(g) - 1, lo + int(t > .30) + int(t > .55) + int(t > .80)))])
        if dry and r.random() < .42: [p.px(x + d + e * .3, y - H + e, tips[-1 - (e > 1)]) for e in range(4)]
        elif not dry and r.random() < .05: blossom(p, x + d, y - H, ramp(q['pet'][seed % 3][0]), 1)
    return p
def scatter(z, seed, size=(84, 48)):
    """Stones broken off something long gone, half sunk, with grass come up between them."""
    r = random.Random(seed * 9 + 6); w, h = size; p = Pic(w, h); q = Z[z]; c = ramp(q['rock']); g = ramp(q['g']); at = []
    for _ in range(16):
        x, y = w / 2 + r.gauss(0, .24) * w, h / 2 + r.gauss(0, .23) * h; rw = r.choice([2, 2.5, 3, 4, 5, 7]); rh = rw * r.uniform(.5, .7)
        if not (rw + 3 < x < w - rw - 3 and rh + 4 < y < h - rh - 4) or any(abs(x - a) < rw + b + 2 and abs(y - e) < rh + 4 for a, e, b in at): continue
        at.append((x, y, rw))
    for x, y, rw in sorted(at, key=lambda t: t[1]):
        rh = rw * .62; m = len(c) - 1
        for yy in range(int(y - rh - 1), int(y + rh + 3)):
            for xx in range(int(x - rw - 1), int(x + rw + 2)):
                u, v = (xx + .5 - x) / rw, (yy + .5 - y) / rh; e = u * u + v * v + .25 * math.sin(xx * 1.9 + yy * 1.3 + seed)
                if e < 1: p.px(xx, yy, c[m if u + v * 1.4 < -.75 else m - 1 if u + v * 1.4 < .2 else m - 2 if v < .55 else 1])
                elif e < 1.45 and v > -.1: p.px(xx, yy, g[2 if z not in ('tundra', 'desert', 'barrens', 'coast') else 3])
        if r.random() < .8: tuft(p, x + r.choice((-1, 1)) * rw, y + rh + 1, g if z not in ('desert', 'barrens', 'coast') else ramp('grass_steppe'), seed + int(x), 3, r.uniform(3, 6), 1, 2 if z != 'tundra' else 4)
    return p
# ---- and what only one of them has
def dune(z, seed, size=(168, 56)):
    """A ridge of sand: a crest that wanders, a bright side to the wind and a shaded slope under it, ripples on both."""
    w, h = size; p = Pic(w, h); s = ramp({'desert': 'desert', 'coast': 'sand', 'barrens': 'barrens', 'tundra': 'snow'}[z]); r = np.random.RandomState(seed); a, b = r.uniform(0, 6, 2); bl = z == 'tundra'
    for x in range(3, w - 3):
        t = (x - 3) / (w - 6); env = math.sin(math.pi * t) ** .8; cy = h * .40 + 7 * math.sin(t * 4.2 + a) + 2.5 * math.sin(t * 9 + b); up, dn = env * h * .30, env * h * .36
        for y in range(int(cy - up), int(cy + dn) + 1):
            d = y - cy; rip = math.sin(y * 1.15 + 1.6 * math.sin(x * .11 + a) + x * .05)
            if d < 0: k = 1 + d / max(1, up); c = s[(6 if not bl else 7) if k > .45 or rip > .6 else 5 if not bl else 7]; ok = k > .25 or (x * 7 + y * 3) % 5 < 5 * k * 3
            else: k = 1 - d / max(1, dn); c = s[(3 if not bl else 4) if k > .72 else (3 if rip > .5 else 4) if not bl else (4 if rip > .6 and k > .4 else 5)]; ok = k > .30 or (x * 5 + y * 7) % 5 < 5 * k * 2.4
            if ok and env > .06: p.px(x, y, c)
        env > .25 and p.px(x, int(cy), s[7])
    return p
def ripples(z, seed, size=(120, 60)):
    """Wind on bare sand."""
    w, h = size; p = Pic(w, h); s = ramp({'desert': 'desert', 'coast': 'sand', 'barrens': 'barrens'}[z]); S = shape(w, h, seed); r = np.random.RandomState(seed); a = r.uniform(0, 6)
    for i, y0 in enumerate(range(4, h - 3, 5)):
        for x in range(2, w - 2):
            y = y0 + 2.4 * math.sin(x * .075 + a + i * .45) + 1.1 * math.sin(x * .19 + i)
            if 0 <= y < h - 1 and S[int(y), x] > .12 and math.sin(x * .06 + i * 2.1 + a) > -.45: p.px(x, y, s[3]); p.px(x, y - 1, s[6])
    return p
def salt(z, seed, size=(128, 72)):
    """A dry pan: a pale crust split into plates, the red dust blown back over its edge."""
    from scipy.spatial import cKDTree
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .38, 15); r = np.random.RandomState(seed); n = w * h // 120; pts = np.c_[r.rand(n) * w, r.rand(n) * h * 1.5]; yy, xx = np.mgrid[0:h, 0:w]; D, I = cKDTree(pts).query(np.c_[xx.ravel() + 2.5 * np.sin(yy.ravel() * .4), yy.ravel() * 1.5], k=2); e = (D[:, 1] - D[:, 0]).reshape(h, w); own = I[:, 0].reshape(h, w); c = rr('barrens:3', 'barrens:5', 'barrens:6', 'barrens:7', 'sand:6'); f = leaf_field(w, h, seed); dust = fld(w, h, seed + 9, 9)
    for y in range(h):
        for x in range(w):
            k = S[y, x] + .16 * f[y, x] * .4 + (dust[y, x] - .5) * .22
            if k < .16: continue
            if e[y, x] < 1.2: k > .24 and p.px(x, y, c[0]); continue
            s_ = 1 + int(k > .26) + int(k > .40) + int(k > .56 and own[y, x] % 4 == 0); s_ -= int(f[y, x] > .82); p.px(x, y, c[max(1, min(4, s_))]) if k > .22 or (x * 3 + y * 5) % 4 else None
    return p
def leaves(z, seed, size=(112, 62), cols=('leaf_autumn', 'leaf_red', 'leaf_gold')):
    """Fallen leaves, blown together."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .6); r = random.Random(seed); C = [ramp(c) for c in cols]; mix = fld(w, h, seed + 4, 13)
    for _ in range(int(w * h / 5)):
        x, y = r.randrange(2, w - 3), r.randrange(2, h - 2); s = S[y, x]
        if s < .05 + r.random() ** 1.5 * .85: continue
        c = C[int(min(2.99, max(0, mix[y, x] * 3 + r.uniform(-.9, .9))))]; b = r.choice((1, 2, 2, 3, 3)); m = len(c) - 1; d = r.choice(((1, 0), (0, 1), (1, 1), (1, -1))); p.px(x, y, c[min(m, b)]); p.px(x + d[0], y + d[1], c[min(m, max(0, b - 1))]); r.random() < .5 and p.px(x + d[0] - d[1], y + d[1] + d[0], c[min(m, b)])
    return p
def threads(z, seed, size=(140, 84)):
    """The mushrooms' own roads: pale threads that fork from a knot, with a light in them."""
    w, h = size; p = Pic(w, h); r = random.Random(seed); c = ramp('magic_teal'); g = rr('moss_fungal:5', 'moss_fungal:6', 'moss_fungal:7', 'magic_teal:2', 'magic_teal:3')
    def go(x, y, a, n, wd):
        while n > 0 and 3 < x < w - 4 and 3 < y < h - 4:
            x += math.cos(a); y += math.sin(a) * .72; a += r.uniform(-.24, .24); k = n / 62; p.px(x, y, g[min(4, 1 + int(k > .25) + int(k > .55))]); wd > 1 and k > .4 and p.px(x, y + 1, g[1]); n -= 1
            if r.random() < .055 and n > 10: go(x, y, a + r.choice((-1, 1)) * r.uniform(.5, 1.1), int(n * .62), 1)
    for i in range(7): go(w / 2 + r.uniform(-3, 3), h / 2 + r.uniform(-2, 2), i * .897 + r.uniform(-.2, .2), 62, 2)
    for x, y in ((w / 2 - 1, h / 2 - 1), (w / 2 + 3, h / 2 + 1), (w / 2 - 5, h / 2 + 1)): [p.px(x + a, y + b, c[4 - abs(a) - (b > 0)]) for a in (-1, 0, 1) for b in (0, 1)]
    return p
def spores(z, seed, size=(112, 64)):
    """A bed of small lights."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed); r = random.Random(seed); g = ramp('moss_fungal'); C = [ramp('magic_teal'), ramp('crystal_violet'), ramp('magic_blue')]
    for _ in range(w * h // 11):
        x, y = r.randrange(2, w - 3), r.randrange(3, h - 3)
        if S[y, x] < .08 + r.random() * .5: continue
        if r.random() < .55: [p.px(x, y - k, g[5 + (k > 1)]) for k in range(r.randrange(2, 4))]
        else: c = C[(x // 23 + y // 17 + seed) % 3]; p.px(x, y, c[4]); p.px(x + 1, y, c[3]); p.px(x - 1, y, c[3]); p.px(x, y - 1, c[3]); p.px(x, y + 1, c[2])
    return p
def heath(z, seed, size=(128, 70)):
    """Silver heath and star moss over the violet rock."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .6, 12); r = random.Random(seed); c = rr('cloth_navy:2', 'cloth_purple:1', 'cloth_purple:3', 'cloth_gray:2', 'silver:1', 'silver:3'); B = [ramp('crystal_pink'), ramp('crystal_blue')]; dk = fld(w, h, seed + 5, 10); at = sorted([(r.randrange(3, w - 4), r.randrange(8, h - 1)) for _ in range(w * h // 13)], key=lambda t: t[1])
    for x, y in at:
        if S[y, x] < .10 + r.random() ** 1.5 * .6: continue
        H = r.randrange(3, 7); lo = int(dk[y, x] > .5)
        for b in (-2, -1, 0, 1, 2):
            Hb = H - abs(b)
            for k in range(max(1, Hb)): p.px(x + b + b * .35 * k / 3, y - k + (abs(b) > 1), c[min(5, lo + 1 + int(k > 0) + int(k > 1) + int(k > 3))])
        if r.random() < .16: b = B[int(dk[y, x] > .45)]; p.px(x, y - H, b[4]); p.px(x + 1, y - H, b[3]); p.px(x, y - H + 1, b[2])
    return p
def glowcrack(z, seed, size=(150, 60)):
    """A split in the rock with the light of the deep crystal in it."""
    w, h = size; p = Pic(w, h); r = random.Random(seed); c = rr('ink:0', 'cloth_purple:0', 'crystal_violet:1', 'crystal_violet:3', 'crystal_pink:3', 'crystal_pink:4')
    def go(x, y, a, n, wd, a0):
        N = n; path = []
        while n > 0 and 4 < x < w - 5 and 4 < y < h - 6: x += math.cos(a); y += math.sin(a) * .7; a += r.uniform(-.42, .42) + (a0 - a) * .12; path.append((x, y, wd * min(1, 2.2 * n / N, 2.6 * (N - n + 3) / N))); n -= 1
        for i in range(12, len(path) - 8, 17):
            if r.random() < .62 and wd > 1: X, Y, _ = path[i]; go(X, Y, a0 + r.choice((-1, 1)) * r.uniform(.7, 1.2), r.randrange(12, 26), wd * .55, a0 + r.choice((-1, 1)) * .9)
        for X, Y, ww in path: [p.px(X, Y + j, c[1]) for j in np.arange(-ww - 1, ww + 1.1, 1)]
        for X, Y, ww in path: [p.px(X, Y + j, c[0 if j < -ww * .4 else 3 if j < ww * .3 else 4]) for j in np.arange(-ww, ww + .1, 1)]
        for i, (X, Y, ww) in enumerate(path): ww > 1.5 and i % 7 < 4 and p.px(X, Y + 1, c[5])
    go(7, h * .5 + r.uniform(-6, 6), 0, w - 16, 2.2, r.uniform(-.12, .12)); return p
def iceplate(z, seed, size=(120, 66)):
    """Blue ice the wind has swept bare, cracked across."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .42, 19); c = rr('ice:1', 'ice:2', 'ice:3', 'ice:4', 'snow:7'); f = fld(w, h, seed + 2, 21); r = random.Random(seed)
    for y in range(h):
        for x in range(w):
            s = S[y, x]
            if s < .14: continue
            k = 4 if s < .18 else 1 if s < .22 else 2 if f[y, x] < .5 else 3; k = 3 if k == 2 and (x + y * 2) % 23 < 2 else k; p.px(x, y, c[k])
    for i in range(3):
        x, y, a = r.uniform(.25, .75) * w, r.uniform(.3, .7) * h, r.uniform(0, 6.28)
        for _ in range(34):
            x += math.cos(a); y += math.sin(a) * .7; a += r.uniform(-.3, .3)
            if 0 < x < w and 0 < y < h - 1 and S[int(y), int(x)] > .2: p.px(x, y, c[4]); p.px(x, y + 1, c[0])
    return p
def tideline(z, seed, size=(150, 40)):
    """What the last high tide left, in the line it left it in: weed, shells, small driftwood, a star."""
    w, h = size; p = Pic(w, h); r = random.Random(seed); a = r.uniform(0, 6); wd = ramp('leaf_teal'); sh = [ramp('petal_white'), ramp('cloth_pink'), ramp('cloth_orange')]; dr = ramp('bark_pale'); s = ramp('sand')
    Y = lambda x: h * .5 + 7 * math.sin(x * .035 + a) + 2 * math.sin(x * .13)
    for x in range(4, w - 4):
        y = Y(x); p.px(x, y, s[3]); (x * 3) % 5 < 4 and p.px(x, y + 1, s[5])
        if r.random() < .5: yy = y + r.uniform(-3, 2); [p.px(x + k, yy + r.choice((-1, 0, 0, 1)), wd[2 + k % 2]) for k in range(r.randrange(2, 6))]
        if r.random() < .13: yy = y + r.uniform(-6, 5); c = r.choice(sh); [p.px(x + e, yy + f_, c[4 - f_ - (e > 0)]) for e in (-1, 0, 1) for f_ in (0, 1) if not (f_ == 1 and e)]
        if r.random() < .03: yy = y + r.uniform(-4, 4); [p.px(x + k, yy + k * .3, dr[4 - (k % 3 == 0)]) for k in range(9)]; [p.px(x + k, yy + 1 + k * .3, dr[1]) for k in range(9)]
    x, y = int(w * r.uniform(.3, .7)), int(Y(w / 2)) - 7; o = ramp('cloth_orange')
    for i in range(5): t = -1.57 + i * 1.2566; [p.px(x + math.cos(t) * k, y + math.sin(t) * k * .8, o[4 - k // 2]) for k in range(5)]
    return p
def bonesand(z, seed, size=(110, 60)):
    """Old bones under the dust, ribs and a spine showing."""
    w, h = size; p = Pic(w, h); c = rr('barrens:2', 'bark_pale:2', 'sand:5', 'sand:7', 'petal_white:4'); r = random.Random(seed); x0, y0 = 16, h * .56; n = 11
    for i in range(n * 7):
        t = i / (n * 7); x = x0 + t * (w - 34); y = y0 + 6 * math.sin(t * 3 + seed); (i % 7) < 5 and [p.px(x, y + j, c[4 - j]) for j in range(3)]
        if i % 7 == 2:
            L_ = 15 * math.sin(math.pi * (.15 + .8 * t))
            for sd in (-1, 1): [p.px(x - k * .35 + (k * k) * .012, y + sd * k * .95 + 1, c[4 if k < L_ * .6 else 3]) for k in range(2, int(L_))]; [p.px(x - k * .35 + (k * k) * .012 + 1, y + sd * k * .95 + 1, c[1]) for k in range(2, int(L_))]
    return p
def ferns(z, seed, size=(112, 64)):
    """A bed of fern on the forest floor: rosettes of arching fronds, the near ones over the far."""
    r = random.Random(seed * 7 + 3); w, h = size; p = Pic(w, h); S = shape(w, h, seed, .6, 12); g = ramp('leaf_dark'); g2 = ramp('leaf'); at = []
    for _ in range(w * h // 34):
        x, y = r.randrange(9, w - 10), r.randrange(9, h - 4)
        if S[y, x] > .10 + r.random() ** 1.5 * .5 and all(abs(x - a) * .7 + abs(y - b) > 5 for a, b in at): at.append((x, y))
    for x, y in sorted(at, key=lambda t: t[1]):
        R_ = r.uniform(6, 10); c = g2 if r.random() < .22 else g; lo = 1 if c is g2 else 2
        for i in range(-3, 4):
            p.px(x + i, y + 1 + (abs(i) < 2), g[1])
        for i in range(7):
            a = -1.5 + i * .5 + r.uniform(-.1, .1); L_ = R_ * (1 - .12 * abs(i - 3))
            for k in range(int(L_ * 1.6)):
                t = k / (L_ * 1.6); X = x + math.sin(a) * L_ * t; Y = y - math.cos(a) * L_ * .75 * t + 3.2 * t * t * abs(math.sin(a)); s_ = lo + 1 + int(t > .3) + int(a < 0); p.px(X, Y, c[min(len(c) - 1, s_)])
                if k % 2 and t < .85: p.px(X, Y + 1, c[max(1, s_ - 1)])
    return p
def ruts(z, seed, size=(176, 40)):
    """Where carts have gone, often enough to leave their marks."""
    w, h = size; p = Pic(w, h); r = random.Random(seed); a = r.uniform(0, 6); g = ramp(Z[z]['g']); d = ramp('dirt' if z != 'tundra' else 'snow'); tone = (3, 4) if z != 'tundra' else (3, 4)
    for k in (-1, 1):
        for x in range(3, w - 3):
            y = h * .5 + k * 6 + 6 * math.sin(x * .028 + a)
            if math.sin(x * .09 + k + a) > -.86: e = min(x, w - x) / 26; r.random() < e and [p.px(x, y + j, d[tone[0] if j == 0 else tone[1]]) for j in range(0, 3)]; r.random() < .12 and p.px(x, y - 1, g[2 if z != 'tundra' else 5]); r.random() < .10 and p.px(x, y - 2, g[5 if z != 'tundra' else 7])
    return p
def prints(z, seed, size=(120, 48)):
    """Something went by here."""
    w, h = size; p = Pic(w, h); a = seed * 1.7; g = ramp({'coast': 'sand', 'desert': 'desert'}.get(z, Z[z]['g'])); lo = {'tundra': 4, 'desert': 3, 'coast': 3, 'barrens': 3}.get(z, 2)
    for i, x in enumerate(range(6, w - 8, 9)):
        y = h * .5 + 8 * math.sin(x * .04 + a) + (3 if i % 2 else -3); [p.px(x + dx, y + dy, g[lo]) for dx in range(3) for dy in range(2)]; [p.px(x + 4 + (j == 1), y - 1 + j * 1.5, g[lo]) for j in range(3)]; [p.px(x + dx, y + 2, g[min(len(g) - 1, 6 if z != 'tundra' else 7)]) for dx in range(3)]
    return p
def puddle(z, seed, size=(70, 36)):
    """Rain that has not gone anywhere."""
    w, h = size; p = Pic(w, h); S = shape(w, h, seed, .5, 12); c = ramp({'forest': 'water_teal', 'fungal': 'water_teal'}.get(z, 'water')); g = ramp(Z[z]['g'])
    for y in range(h):
        for x in range(w):
            s = S[y, x]
            if s > .16: p.px(x, y, g[2] if s < .20 else c[5] if s < .27 else c[4] if s < .40 and y < h * .55 else c[6] if 2 < (x + y * 3 + seed) % 37 < 9 and .3 < y / h < .62 else c[5])
    for i in range(6): a = i * 1.05 + seed; tuft(p, w / 2 + math.cos(a) * w * .40, h / 2 + math.sin(a) * h * .40 + 2, g, seed + i, 3, 6, 1, 2)
    return p

FLAT = {
    'meadow': [(carpet, (128, 70)), (carpet, (112, 60)), (carpet, (120, 64)), (carpet, (104, 60)), (lush, (112, 62)), (lush, (88, 50)), (lush, (140, 66)), (longgrass, (112, 64)), (longgrass, (140, 60)), (scatter, (84, 48)), (scatter, (70, 42)), (ruts, (176, 40)), (puddle, (70, 36)), (prints, (120, 48))],
    'forest': [(carpet, (112, 64)), (carpet, (104, 58)), (carpet, (120, 60)), (lush, (104, 58)), (lush, (84, 48)), (lush, (128, 62)), (longgrass, (100, 58)), (ferns, (120, 66)), (ferns, (92, 54)), (ferns, (140, 66)), (scatter, (84, 48)), (scatter, (70, 42)), (puddle, (70, 36)), (prints, (120, 48))],
    'autumn': [(carpet, (120, 66)), (carpet, (104, 58)), (litter, (112, 62)), (litter, (140, 70)), (litter, (84, 50)), (lush, (112, 62)), (lush, (88, 50)), (longgrass, (112, 64)), (longgrass, (140, 60)), (scatter, (84, 48)), (ruts, (176, 40)), (puddle, (70, 36)), (prints, (120, 48))],
    'coast': [(carpet, (104, 58)), (carpet, (112, 60)), (tideline, (150, 40)), (tideline, (150, 40)), (dune, (168, 56)), (dune, (130, 46)), (ripples, (120, 60)), (ripples, (140, 56)), (longgrass, (100, 58)), (longgrass, (120, 60)), (scatter, (84, 48)), (prints, (120, 48))],
    'fungal': [(carpet, (112, 64)), (carpet, (104, 58)), (lights, (112, 64)), (lights, (128, 66)), (lights, (96, 56)), (lush, (104, 58)), (lush, (84, 48)), (threads, (140, 84)), (threads, (128, 80)), (threads, (150, 84)), (longgrass, (100, 58)), (scatter, (84, 48)), (puddle, (70, 36))],
    'steppe': [(carpet, (120, 66)), (carpet, (112, 60)), (longgrass, (140, 72)), (longgrass, (120, 66)), (longgrass, (150, 64)), (lush, (120, 62)), (lush, (92, 52)), (scatter, (84, 48)), (scatter, (96, 52)), (ruts, (176, 40)), (prints, (120, 48))],
    'desert': [(carpet, (104, 58)), (carpet, (96, 54)), (dune, (168, 56)), (dune, (200, 60)), (dune, (140, 50)), (ripples, (120, 60)), (ripples, (150, 60)), (longgrass, (90, 50)), (scatter, (84, 48)), (scatter, (96, 52)), (prints, (120, 48))],
    'barrens': [(carpet, (96, 54)), (carpet, (104, 56)), (salt, (128, 72)), (salt, (150, 76)), (salt, (104, 62)), (bonesand, (110, 60)), (ripples, (120, 60)), (scatter, (96, 52)), (scatter, (84, 48)), (ruts, (176, 40))],
    'crystal': [(carpet, (112, 64)), (carpet, (120, 60)), (sprays, (128, 70)), (sprays, (150, 74)), (sprays, (104, 60)), (glowcrack, (150, 60)), (glowcrack, (120, 56)), (scatter, (84, 48)), (scatter, (96, 52))],
    'tundra': [(carpet, (104, 60)), (carpet, (96, 56)), (dune, (168, 56)), (dune, (140, 50)), (dune, (190, 60)), (iceplate, (120, 66)), (iceplate, (140, 70)), (scatter, (84, 48)), (ruts, (176, 40)), (prints, (120, 48))]}
def standing():
    """Everything that stands: name -> (its looks, the ground it covers, whether it sways)."""
    out = {}
    for z in Z:
        out['wild_crag_' + z] = ([crag(z, s) for s in (0, 1, 2)], [3, 1], False); out['wild_stone_' + z] = ([crag(z, s + 5, False) for s in (0, 1, 2)], [2, 1], False); out['wild_thicket_' + z] = ([thicket(z, s) for s in (0, 1, 2)], [3, 1], False)
        out['wild_tall_' + z] = ([tall(z, s) for s in (0, 1, 2, 3, 4, 5)], [1, 1], True); out['wild_trunk_' + z] = ([trunk_(z, s) for s in (0, 1)], [5, 1], False)
    return out
FLAT['swamp'] = [(carpet, (112, 64)), (lush, (104, 58)), (lush, (84, 48))]      # 1.20.0: Mirefen's ground where it lies in other zones
def flats(z=None): return {'%s_%s%d' % (y, fn.__name__, i): fn(y, i * 3 + 1, sz) for y in FLAT if z in (None, y) for i, (fn, sz) in enumerate(FLAT[y])}
def img(p): return Image.fromarray(p.a, 'RGBA')
def pack(items, width):
    """name -> picture, laid out row by row on one sheet."""
    at = {}; x = y = rh = 0
    for n, im in sorted(items.items(), key=lambda t: (-t[1].height, t[0])):
        if x + im.width > width: x = 0; y += rh + 1; rh = 0
        at[n] = (x, y); x += im.width + 1; rh = max(rh, im.height)
    W = Image.new('RGBA', (width, y + rh), (0, 0, 0, 0)); [W.alpha_composite(im, at[n]) for n, im in items.items()]; return W, at
def look(names, path='/tmp/country/look.png', k=2):
    T = json.load(open(os.path.join(R, 'data/turf.json'))); turf = Image.open(os.path.join(R, 'assets/world/turf.png')).convert('RGBA'); S = T['size']; rows = []
    for z in Z:
        L = []
        if not names or any(n in ('stand', z) for n in names):
            for kind in (crag, thicket, trunk_, tall): L += [img(kind(z, s)) for s in ((0, 1, 2) if kind is not trunk_ else (0, 1))]
            L += [img(crag(z, s + 5, False)) for s in (0, 1, 2)]
        if names and not any(n in (z, 'stand', 'flat') or n.startswith(z + '_') for n in names): continue
        F_ = [img(p) for n, p in flats(z).items()] if not names or any(n in ('flat', z) or n.startswith(z + '_') for n in names) else []
        for group in (L, F_):
            if group: rows.append((z, group))
    W = Image.new('RGBA', (960, sum(max(i.height for i in g) + 10 if sum(i.width + 8 for i in g) <= 960 else 2 * (max(i.height for i in g) + 8) for _, g in rows)), (0, 0, 0, 255)); y = 0
    for z, g in rows:
        two = sum(i.width + 8 for i in g) > 960; hh = max(i.height for i in g) + 8; H = hh * (2 if two else 1) + (0 if two else 2); t = 'sand' if z == 'coast' else z; cx, cy = T['at'][t]; tile = turf.crop((cx * S, cy * S, cx * S + S, cy * S + S))
        for xx in range(0, 960, S): W.paste(tile.crop((0, 0, S, min(S, H))), (xx, y))
        x = 6; yy = y
        for im in g:
            if x + im.width > 958: x = 6; yy += hh
            W.alpha_composite(im, (x, yy + hh - im.height - 3)); x += im.width + 8
        y += H
    W = W.convert('RGB').crop((0, 0, 960, y)); W.resize((W.width * k, W.height * k), Image.NEAREST).save(path); print(path, W.size)
def install():
    st = standing(); W, at = pack({'%s:%d' % (n, i): img(p) for n, (L, ft, sw) in st.items() for i, p in enumerate(L)}, 1024); W.save(os.path.join(R, 'assets/world/country.png')); f = os.path.join(R, 'data/props.json'); props = json.load(open(f))
    for n, (L, ft, sw) in st.items():                                      # what looks like a rock, a bush or a tree can be gathered, like every other one: all of it at once, for more than a small one gives
        x, y = at[n + ':0']; _, kind, z = n.split('_'); wood = props[{'crystal': 'tree_crystaltree0', 'fungal': 'tree_shroomtree0'}.get(z, 'tree_oak0')]['harvest']
        what, hp, much = {'crag': ('stone', 10, 5), 'stone': ('stone', 6, 3), 'thicket': ('mushroom' if z == 'fungal' else 'wood' if z == 'barrens' else 'fiber', 5, 4 if z != 'fungal' else 2), 'trunk': (wood, 8, 4), 'tall': ('fiber', 1, 0)}[kind]
        props[n] = {'x': x, 'y': y, 'w': L[0].w, 'h': L[0].h, 'solid': int(not sw), 'harvest': what, 'hp': hp, 'sway': sw, 'glow': False, 'foot': None, 'sheet': 'world/country', 'looks': [list(at['%s:%d' % (n, i)]) for i in range(len(L))]}
        if kind == 'tall': props[n]['picks'] = 2                           # 1.20.0: there are fewer of them
        if much: props[n].update(yields=much, across=[o for o in range(-((ft[0] - 1) // 2), ft[0] - (ft[0] - 1) // 2) if o])
        if n == 'wild_trunk_barrens': props[n].update(harvest=None, hp=0, foot=ft, tw=ft[0], th=ft[1]); props[n].pop('yields'); props[n].pop('across')      # (a bone: nobody gathers those)
    json.dump(props, open(f, 'w')); F_ = {n: img(p) for n, p in flats().items()}; W2, at2 = pack(F_, 1024); W2.save(os.path.join(R, 'assets/world/strewn.png')); json.dump({n: [*at2[n], F_[n].width, F_[n].height] for n in F_}, open(os.path.join(R, 'data/strewn.json'), 'w')); print(len(st), 'kinds stand', W.size, len(F_), 'lie flat', W2.size)
if __name__ == '__main__':
    os.makedirs('/tmp/country', exist_ok=True); look(sys.argv[2:]) if len(sys.argv) > 1 and sys.argv[1] == 'look' else install()
