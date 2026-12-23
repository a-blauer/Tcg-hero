# 1.10.1: the big ore rocks. One crag a lode, seventy pixels wide, in five states: whole, a shoulder gone, the top gone, half gone, a stump.
# The rock is cut into planes (each lit by which way it faces), the ore runs through it in veins that carry on as the rock comes away, and
# every break shows a pale fresh face with chips lying under it.
#   python3 art211_ore.py            draws them all to /tmp/ore.png
#   python3 art211_ore.py install    puts them in assets/world/props.png and data/props.json
from art171_trees import *
import json, os
W, H = 72, 58; FOOT = 53
KIND = {'iron': ('stone', 'rust'), 'coal': ('slate', 'coal'), 'mithril': ('slate', 'crystal_blue'), 'adamant': ('basalt', 'magic_green'), 'salt': ('stone_warm', 'salt')}
WHOLE = [(7, 53), (2, 46), (3, 36), (9, 29), (11, 19), (19, 13), (27, 12), (31, 6), (41, 4), (49, 8), (54, 16), (61, 19), (66, 28), (70, 40), (68, 50), (60, 54), (46, 56), (28, 56), (16, 55)]
CUT = [None,
       [(0, 0), (36, 0), (39, 11), (46, 17), (48, 26), (57, 31), (72, 34), (72, 58), (0, 58)],
       [(0, 18), (12, 24), (22, 21), (31, 26), (40, 23), (49, 30), (57, 33), (72, 36), (72, 58), (0, 58)],
       [(0, 26), (10, 31), (20, 28), (29, 33), (34, 40), (44, 41), (52, 45), (62, 43), (72, 47), (72, 58), (0, 58)],
       [(0, 42), (12, 44), (20, 41), (28, 46), (40, 45), (50, 48), (60, 46), (72, 49), (72, 58), (0, 58)]]
def inside(poly, x, y):
    k = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: k = not k
    return k
def crag(kind, st, seed):
    base, vein = KIND[kind]; r = random.Random(seed); p = Pic(W, H); c = ramp(base); v = ramp(vein); m = len(c) - 1
    # the planes: points strewn over the rock; each pixel belongs to the nearest (taller than wide, as rock splits)
    pts = []
    while len(pts) < 26:
        q = (r.uniform(2, 70), r.uniform(4, 54))
        if inside(WHOLE, *q) and all(((q[0] - o[0]) ** 2 + ((q[1] - o[1]) * .8) ** 2) > 46 for o in pts): pts.append(q)
        elif r.random() < .02: pts.append(q)
    # how each plane faces: up on top, left on the left, away on the right
    face = [(-(q[0] - 35) / 34 * .9 - (q[1] - 30) / 26 * .75 + r.uniform(-.42, .42)) for q in pts]
    own = -np.ones((H, W), int); keep = np.zeros((H, W), bool); full = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if not inside(WHOLE, x + .5, y + .5): continue
            full[y, x] = True
            if CUT[st] and not inside(CUT[st], x + .5, y + .5): continue
            keep[y, x] = True; own[y, x] = min(range(len(pts)), key=lambda i: (x - pts[i][0]) ** 2 + ((y - pts[i][1]) * .8) ** 2)
    # rows of the vein through the whole rock, so a broken rock shows the same ones
    paths = []
    for a in range(4):
        x, y = r.uniform(2, 14), 16 + a * 11 + r.uniform(-3, 3); path = []
        while x < 72: path.append((x, y)); x += r.uniform(3, 6); y += r.uniform(-4.2, 3.4)
        paths.append(path)
    for y in range(H):
        for x in range(W):
            if not keep[y, x]: continue
            f = face[own[y, x]]; s = m - 1 if f > .55 else m - 2 if f > .1 else 2 if f > -.42 else 1
            right = x + 1 < W and own[y, x + 1] not in (-1, own[y, x]); below = y + 1 < H and own[y + 1, x] not in (-1, own[y, x]); up = y > 0 and own[y - 1, x] not in (-1, own[y, x]); left = x > 0 and own[y, x - 1] not in (-1, own[y, x])
            if up or left: s = min(m, s + 1)
            if right or below: s = max(0, s - 1)
            if y > FOOT - 4: s = max(1, s - 1)
            if (x * 7 + y * 13 + seed) % 41 == 0: s = max(1, s - 1)
            p.px(x, y, c[s], 1)
    # a fresh break: a pale band under the cut, brightest at its lip
    if CUT[st]:
        for x in range(W):
            ys = [y for y in range(H) if keep[y, x]]
            if ys and ys[0] > 0 and full[ys[0] - 1, x]:
                for j in range(min(len(ys), 3 + (x * 5 + seed) % 3)): p.px(x, ys[0] + j, c[m if j < 2 else m - 1], 1)
    # the ore
    def lit(x, y): return own[y, x] >= 0 and face[own[y, x]] > .1
    def on(x, y): return 0 <= int(x) < W and 0 <= int(y) < H and keep[int(y), int(x)]
    if kind in ('iron', 'coal', 'mithril'):
        n = len(v) - 1
        for i, path in enumerate(paths[: 4 if kind != 'mithril' else 3]):
            for (x1, y1), (x2, y2) in zip(path, path[1:]):
                k = max(1, int(max(abs(x2 - x1), abs(y2 - y1)) * 2)); th = {'iron': 2, 'coal': 4, 'mithril': 1}[kind] + (i + int(x1)) % 2
                for q in range(k):
                    x, y = x1 + (x2 - x1) * q / k, y1 + (y2 - y1) * q / k
                    for j in range(-1, th + 1):
                        if not on(x, y + j): continue
                        L = lit(int(x), int(y + j))
                        if kind == 'iron': s = v[3 if L else 2] if 0 <= j < th else v[1]
                        elif kind == 'coal': s = v[2 if j == 0 and L else 1 if j < th - 1 else 0]
                        else: s = v[n if j == 0 else n - 1 if j < th else 1] if 0 <= j < th else c[1]
                        p.px(x, y + j, s, 1)
        q = ramp({'iron': 'iron', 'coal': 'slate', 'mithril': 'ice'}[kind]); spots = [path[a] for path in paths for a in range(1, len(path) - 1, 2)]
        for x, y in spots:
            if not on(x, y) or not on(x + 3, y + 2): continue
            for a, b, s in {'iron': ((0, 0, 5), (1, 0, 4), (2, 0, 3), (0, 1, 4), (1, 1, 3), (2, 1, 2), (1, 2, 1), (3, 1, 1)), 'coal': ((0, 0, 4), (1, 0, 3), (0, 1, 2)), 'mithril': ((0, 0, 5), (1, 0, 5), (0, 1, 5), (1, 1, 4), (2, 1, 3), (1, 2, 3))}[kind]:
                p.px(x + a, y + b, q[min(s, len(q) - 1)], 1)
    elif kind == 'adamant':                                              # crystals of it standing out of the rock in clusters
        n = len(v) - 1
        for x, y, h_, a in ((16, 30, 13, -.45), (22, 24, 17, -.15), (34, 20, 20, .05), (41, 24, 14, .35), (53, 32, 14, .3), (59, 38, 10, .55), (28, 40, 9, -.2), (46, 44, 8, .2), (10, 44, 9, -.5)):
            if not on(x, y + 2): continue
            for i in range(h_ * 3):
                t = i / (h_ * 3); wd = 2.6 if t < .66 else 2.6 * (1 - t) / .34
                for k in np.arange(-wd, wd + .01, .5): p.px(x + math.sin(a) * h_ * t + k, y + 4 - math.cos(a) * h_ * t, v[max(1, (n if k < -wd * .4 else n - 1 if k < wd * .3 else n - 3) - (1 if t < .15 else 0))], 2)
    else:                                                               # salt: white blocks grown through brown stone
        for x, y, s_ in ((37, 6, 9), (30, 12, 8), (45, 11, 7), (37, 14, 11), (47, 19, 8), (16, 24, 7), (22, 28, 10), (13, 31, 8), (18, 37, 8), (54, 31, 8), (61, 35, 7), (55, 38, 11), (47, 41, 7), (34, 43, 6), (30, 46, 7), (64, 45, 6)):
            if not on(x, y + s_ - 1): continue
            for b in range(s_):
                for a in range(s_ + 1):
                    s = 4 if b < s_ * .34 else 3 if a < s_ * .55 else 1
                    if a == 0 or b == 0: s = 4
                    if a == s_ or b == s_ - 1: s = 0 if a == s_ and b > 1 else 1
                    p.px(x + a - s_ // 2, y + b, v[min(s, len(v) - 1)], 2)
    # chips at the foot, more with each break
    r2 = random.Random(seed + 9)
    for k in range([0, 4, 7, 9, 10][st]):
        x = r2.uniform(5, 66); y = FOOT + r2.uniform(-1, 2.5); a = r2.choice([2, 3, 3, 4]); col = v if k % 3 == 0 and kind != 'adamant' else c; n = len(col) - 1
        for b in range(a):
            for j in range(max(1, a - 1)): p.px(x + b, y - j, col[max(1, (n - 1 if j == a - 2 and b < a - 1 else n - 2) - (1 if b == a - 1 else 0))], 1)
    d = {1: c[0], 2: v[0] if kind == 'adamant' else c[0]}
    p.outline(d, {1: c[1], 2: v[1] if kind == 'adamant' else c[1]}); return p
def all_():
    return {k: [crag(k, s, {'iron': 11, 'coal': 27, 'mithril': 33, 'adamant': 45, 'salt': 58}[k]) for s in range(5)] for k in KIND}
if __name__ == '__main__':
    P = all_()
    if 'install' in sys.argv:                                            # the five states of each, side by side, under everything else in the sheet
        R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = json.load(open(R + '/data/props.json')); old = Image.open(R + '/assets/world/props.png').convert('RGBA')
        y0 = D['ore_iron_big']['y'] if 'ore_iron_big' in D else old.height + 1; new = Image.new('RGBA', (old.width, max(old.height, y0 + 5 * (H + 1)))); new.paste(old, (0, 0))
        for j, k in enumerate(P):
            at = [(i * (W + 1), y0 + j * (H + 1)) for i in range(5)]
            for (x, y), p in zip(at, P[k]): new.paste(Image.fromarray(p.a), (x, y))
            one = D['ore_' + k]; D['ore_%s_big' % k] = {'x': at[0][0], 'y': at[0][1], 'w': W, 'h': H, 'solid': 1, 'harvest': one['harvest'], 'hp': {'iron': 20, 'coal': 20, 'mithril': 25, 'adamant': 30, 'salt': 15}[k], 'sway': False, 'glow': False, 'foot': None, 'chips': 5}
        new.save(R + '/assets/world/props.png'); json.dump(D, open(R + '/data/props.json', 'w')); print('installed', new.size); sys.exit()
    im = Image.new('RGB', (5 * 80, 5 * 62), (96, 140, 72))
    for j, k in enumerate(P):
        for i, p in enumerate(P[k]): q = Image.fromarray(p.a); im.paste(q, (i * 80 + 4, j * 62 + 2), q)
    im.resize((im.width * 3, im.height * 3), 0).save('/tmp/ore.png')
