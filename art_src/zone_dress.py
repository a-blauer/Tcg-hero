# 1.7.0: dresses a zone by hand-made rules instead of by chance. Reads the ground as the game lays it (peek --only=uiart --what=dump writes
# /tmp/zone_<name>.bin/.json: water, rock, roads, villages, landmarks), then lays a land-use map over it: hedged fields, orchards and pasture,
# woods with an edge and a floor, copses, downs in flower, heath, river banks, the shore. Writes data/dress.json: for each zone the props
# ("tree_oak0!" is scenery: it cannot be felled) and the runs of ground (soil, forest floor). ZonePlan.dressing() sets it all down.
# Rerun after changing a zone's roads, water or villages: dump, then: python3 art_src/zone_dress.py meadow
import json, math, os, random, sys
import numpy as np, cv2
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'


class Zone:
    def __init__(z, name):
        z.name = name; j = json.load(open('/tmp/zone_%s.json' % name)); z.j = j; g = np.frombuffer(open('/tmp/zone_%s.bin' % name, 'rb').read(), np.uint8).reshape(j['h'], j['w']); z.g = g; z.h, z.w = g.shape
        c = g & 15; z.grass = (c == 0) | ((c == 4) if name in ('coast', 'desert') else False); z.path = c == 1; z.water = c == 2; z.rock = c == 3; z.sand = (c == 4) & ~z.grass;
        if name != 'meadow': z.grass[435:] = False; z.grass[:3] = False                     # below that is the next zone's ground
        z.keep = (g & 16) > 0; z.clear = (g & 32) > 0; z.stood = (g & 64) > 0
        n, lab = cv2.connectedComponents(z.water.astype(np.uint8), connectivity=4); edge = set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])); edge.discard(0); z.sea = np.isin(lab, list(edge)) & z.water
        sea2 = cv2.morphologyEx(z.sea.astype(np.uint8), cv2.MORPH_OPEN, np.ones((13, 13), np.uint8)); z.river = z.water & (cv2.dilate(sea2, np.ones((9, 9), np.uint8)) == 0); z.sea = z.water & ~z.river
        z.d_road = z.dist(z.path); z.d_sea = z.dist(z.sea | (np.arange(z.w)[None, :] < 0)); z.d_river = z.dist(z.river); z.d_rock = z.dist(z.rock); z.d_keep = z.dist(z.keep)
        z.used = cv2.dilate(z.stood.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        for p in j['pois']: x, y = int(p[2]), int(p[3]); z.used[max(0, y - 4):y + 4, max(0, x - 4):x + 5] = True
        z.props = {}; z.ground = np.zeros((z.h, z.w), np.uint8); z.kinds = ['', 'soil', 'forest', 'meadow', 'path', 'sand', 'desert', 'barrens', 'swamp', 'autumn', 'volcanic', 'steppe', 'ruin_floor']; z.r = random.Random(170); z.n = 0; z.sites = []
        z.Y, z.X = np.mgrid[0:z.h, 0:z.w]
    def dist(z, m): return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) if m.any() else np.full((z.h, z.w), 999., np.float32)
    def noise(z, cell, seed):
        r = np.random.RandomState(seed); return cv2.resize(r.rand(int(z.h / cell) + 3, int(z.w / cell) + 3).astype(np.float32), None, fx=cell, fy=cell, interpolation=cv2.INTER_CUBIC)[:z.h, :z.w]
    def ell(z, x, y, rx, ry, rough=.28, seed=1): return np.hypot((z.X - x) / rx, (z.Y - y) / ry) + (z.noise(9, seed) - .5) * 2 * rough < 1
    def free(z, x, y, pad=0, road=1.6):
        """Open grass nobody else has, clear of roads, water, rock and villages; `pad` tiles of room round it."""
        if not (12 <= x < z.w - 12 and 6 <= y < z.h - 6): return False
        return bool(z.grass[y, x] and not z.keep[y, x] and not z.used[y, x] and z.d_road[y, x] > road + pad and z.d_river[y, x] > .9 + pad * .5 and z.d_rock[y, x] > 1.4 + pad * .5 and z.d_sea[y, x] > 3)
    def put(z, id_, x, y, pad=0, road=1.6, room=0, force=False):
        x = int(round(x)); y = int(round(y))
        if not force and not z.free(x, y, pad, road): return False
        z.props.setdefault(id_, []).append([x, y]); z.n += 1; z.used[y, x] = True
        if room: z.used[max(0, y - room):y + 1, max(0, x - room):x + room + 1] = True
        return True
    def poisson(z, m, gap, seed):
        """Points of a mask no nearer than `gap` to each other, in no order you could see."""
        r = np.random.RandomState(seed); ys, xs = np.where(m); o = r.permutation(len(ys)); cell = {}; out = []
        for i in o:
            x, y = xs[i], ys[i]; k = (int(x // gap), int(y // gap)); ok = True
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for (px, py) in cell.get((k[0] + a, k[1] + b), ()):
                        if (px - x) ** 2 + (py - y) ** 2 < gap * gap: ok = False
            if ok: cell.setdefault(k, []).append((x, y)); out.append((int(x), int(y)))
        return out

    # ---- pieces of country
    def wood(z, m, trees, floor=('fern', 'mushrooms', 'fallen_log', 'stump'), edge=('bush_green!', 'fern'), gap=3.3, seed=1, thin=.12):
        """A wood: thick within, a skirt of bushes, a dark floor with what lies on one, and a clearing or two."""
        m = m & z.grass & ~z.keep & (z.d_road > 2.5); inner = z.dist(~m); hole = z.noise(17, seed + 5) > .80; body = m & ~hole
        z.ground[body & (inner > 1.5) & (z.d_road > 3)] = 2
        for (x, y) in z.poisson(body & (inner > 1), gap, seed):
            if z.r.random() > thin: z.put(z.r.choice(trees) + '!', x, y, .8)
        for (x, y) in z.poisson(cv2.dilate(body.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (inner < 3), 3.6, seed + 1):
            if z.r.random() < .62: z.put(z.r.choice(edge), x, y)
        for (x, y) in z.poisson(body, 5.2, seed + 2): z.put(z.r.choice(floor), x, y, .5)
        for (x, y) in z.poisson(m & hole, 2.4, seed + 3):
            if z.r.random() < .5: z.put(z.r.choice(('flower_w', 'flower_b', 'grass', 'fern')), x, y)
    def fields(z, m, size, kinds, seed=1):
        """Farmland: plots of uneven size and shape, each to one use, with hedges between them, gates in the hedges and a tree here and there along them."""
        r = z.r; w, h = size; S = []
        ys, xs = np.where(m)
        if len(ys) == 0: return
        for a, y in enumerate(np.arange(ys.min() - h / 2, ys.max() + h, h)):
            for x in np.arange(xs.min() - w + (a % 2) * w * .5, xs.max() + w, w): S.append((x + r.uniform(-.26, .26) * w, y + r.uniform(-.22, .22) * h))
        S = np.array(S, np.float32); wx = z.X + (z.noise(23, seed) - .5) * 9; wy = z.Y + (z.noise(23, seed + 1) - .5) * 9; best = np.full((z.h, z.w), 1e9, np.float32); lab = np.zeros((z.h, z.w), np.int32)
        for i, (sx, sy) in enumerate(S): d = np.maximum(np.abs(wx - sx) / 1.3, np.abs(wy - sy)) + .30 * np.minimum(np.abs(wx - sx) / 1.3, np.abs(wy - sy)); q = d < best; best[q] = d[q]; lab[q] = i + 1
        lab[~m] = 0; cut = np.zeros_like(m)
        edge = np.zeros_like(m); edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]; edge[1:, :] |= lab[1:, :] != lab[:-1, :]; edge &= m & (z.d_road > 3.2)
        side = m & (np.abs(z.d_road - 3.6) < .6) & (z.noise(13, seed + 9) > .34); gate = z.noise(11, seed + 3) > .70
        line = (edge & ~gate) | side
        line = cv2.ximgproc.thinning((line * 255).astype(np.uint8)) > 0                                       # one bush thick everywhere, along the roads too
        gaps = edge & gate & (z.dist(~line) < 1) & cv2.dilate(line.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)      # a gate where a hedge breaks off, if the hedge runs across
        for (x, y) in z.poisson(gaps, 9, seed + 8):
            if (line[y, max(0, x - 3):x].any() or line[y, x + 1:x + 4].any()) and r.random() < .7: z.put('field_gate', x, y, 0, 2.2, 1)
        for y, x in zip(*np.where(line)): z.put(r.choice(('hedge0', 'hedge0', 'hedge2', 'hedge2', 'hedge1', 'hedge3')), x, y, 0, 2.2)
        for (x, y) in z.poisson(line, 13, seed + 6):
            if z.d_road[y, x] > 4: z.used[y, x] = False; [v.remove([x, y]) for k, v in z.props.items() if k.startswith('hedge') and [x, y] in v]; z.put(r.choice(('tree_oak0', 'tree_oak1')) + '!', x, y, 0, 2.5)
        hedge = z.dist(line | ~m | z.path); order = [i for i in np.unique(lab) if i]; last = ''
        for i in order:
            p = (lab == i) & (hedge > 2.4) & z.grass & ~z.keep; area = int(p.sum())
            if area < 60: continue
            yy, xx = np.where(p); cx, cy = xx.mean(), yy.mean(); ks = [k for k in kinds if k != last] if area > 160 else ['pasture', 'fallow']; k = r.choice(ks); last = k; z.plot(k, p, cx, cy, seed * 100 + int(i))
    def plot(z, k, p, cx, cy, seed):
        r = z.r; rows = lambda sx, sy, q=p: [(x, y) for y in range(int(np.where(q.any(1))[0].min()), z.h, sy) for x in range(int(np.where(q.any(0))[0].min()) + (y // sy % 2) * (sx // 2 if sx > 2 else 0), z.w, sx) if q[y, x]]
        q = p & (z.dist(~p) > 1)
        if not q.any(): return
        if k in ('wheat', 'barley'):                                                    # part standing, part cut and stooked
            z.ground[q] = 1; right = r.random() < .5; stand = q & ((z.X > cx) if right else (z.X < cx)); got = 0; pts = [(x, y) for (x, y) in rows(1, 2, stand)]; r.shuffle(pts) if 0 else None
            for (x, y) in pts:
                if got < 64 and z.put('crop_' + k, x, y): got += 1
            for (x, y) in rows(5, 4, q & ~stand): z.put('stook!' if r.random() < .7 else 'hay_bale!', x + r.choice((0, 1)), y, .4)
            if got > 12: z.sites.append({'kind': 'crop', 'id': 'crop_' + k, 'x': int(cx), 'y': int(cy)})
        elif k == 'garden':
            z.ground[q] = 1; n = 0
            for (x, y) in rows(2, 2):
                if (y // 2) % 3 == 0: n += (n < 26 and x % 4 == 0 and z.put('pumpkin', x, y))
                else: z.put('cabbages!', x, y, .3)
            z.put('scarecrow_post!', cx, cy, .3); z.put('sacks!', cx + 6, cy + 3)
        elif k == 'orchard':
            t = r.choice(('tree_blossom0', 'tree_blossom0', 'tree_oak1'))
            for (x, y) in rows(6, 5): z.put(t + '!', x, y, .8)
            z.put('apple_crates!', cx + 3, cy + 2, .3); [z.put(r.choice(('flower_w', 'flower_y', 'grass')), *t2) for t2 in z.poisson(q, 3, seed) if r.random() < .5]
        elif k == 'hay':
            for (x, y) in rows(6, 5):
                if r.random() < .72: z.put('hay_bale!', x + r.randint(-1, 1), y, .4)
            z.put('wagon!', cx, cy + 1, 1); z.ground[q & (z.noise(7, seed) > .62)] = 1
        elif k == 'fallow':
            z.ground[q & (z.noise(6, seed) > .22)] = 1; z.put('scarecrow_post!', cx, cy, .3); [z.put(r.choice(('drygrass', 'grass', 'flower_y')), *t) for t in z.poisson(q, 3.4, seed) if r.random() < .55]
        else:                                                                           # pasture: grass, drifts of flowers, a tree to stand under, a trough
            fl = r.choice((('flower_w', 'flower_y'), ('flower_r', 'flower_w'), ('flower_b', 'flower_w'), ('flower_y',)))
            for t in z.poisson(q & (z.noise(8, seed) > .55), 1.9, seed): z.put(r.choice(fl), *t)
            for t in z.poisson(q, 4, seed + 1):
                if r.random() < .5: z.put('grass', *t)
            z.put(r.choice(('tree_oak0', 'tree_oak1')) + '!', cx + r.randint(-3, 3), cy, .8); z.put('bench', cx + 4, cy + 2)
    def drifts(z, m, sets, seed, gap=1.7, cover=.56):
        """Flowers in great sweeps of one colour running into the next."""
        a = z.noise(21, seed); b = z.noise(10, seed + 1)
        for (x, y) in z.poisson(m & z.grass & (b > 1 - cover), gap, seed):
            z.put(sets[min(len(sets) - 1, max(0, int(a[y, x] * 1.25 * len(sets) - .12 * len(sets))))], x, y)
    def banks(z, seed, willow='tree_willow0', reed='reeds'):
        n = z.noise(9, seed); m = z.river | z.river
        for (x, y) in z.poisson(z.grass & (z.d_river > .5) & (z.d_river < 2.3) & (n > .42), 1.7, seed):
            if z.grass[y, x] and not z.used[y, x] and z.d_road[y, x] > 2 and not z.keep[y, x]: z.put(z.r.choice((reed, reed, reed, 'flower_b', 'fern')), x, y, force=True)
        for (x, y) in z.poisson(z.grass & (z.d_river > 2.5) & (z.d_river < 5.5) & (z.noise(26, seed + 2) > .46), 8, seed + 1): z.put(willow + '!', x, y, .8, 3)
        for (x, y) in z.poisson(z.grass & (z.d_river > 1.5) & (z.d_river < 4), 15, seed + 3): z.put('rock_moss!', x, y, .4)
    def shore(z, seed):
        s = z.sand & (z.d_sea > .5)
        for (x, y) in z.poisson(s, 6, seed):
            if not z.used[y, x] and not z.keep[y, x]: z.put(z.r.choice(('shell', 'shell', 'driftwood', 'seagrass')), x, y, force=True)
        for (x, y) in z.poisson(z.grass & (z.d_sea > 3.5) & (z.d_sea < 7.5), 3.2, seed + 1):
            if z.r.random() < .55: z.put(z.r.choice(('drygrass', 'grass', 'seagrass', 'bush_sea!')), x, y)
        for (x, y) in z.poisson(z.grass & (z.d_sea > 4) & (z.d_sea < 9), 21, seed + 2): z.put('rock_beach!', x, y, .4)
    def copses(z, m, n, trees, seed):
        got = 0
        for (x, y) in z.poisson(m & (z.d_road > 6) & (z.d_river > 6) & (z.d_rock > 5) & (z.d_sea > 12) & ~z.clear, 34, seed):
            if got >= n or not z.free(x, y, 3): continue
            got += 1; k = z.r.randint(4, 8)
            z.ground[z.ell(x, y, 5.5, 4, .3, seed + got) & z.grass] = 2
            for i in range(k): a = i * 2.4 + z.r.random(); d = 1.6 + 1.5 * math.sqrt(i); z.put(z.r.choice(trees) + '!', x + math.cos(a) * d * 1.2, y + math.sin(a) * d, .6)
            for i in range(7): a = z.r.uniform(0, math.tau); z.put(z.r.choice(('bush_green!', 'fern', 'fern', 'flower_w')), x + math.cos(a) * 7, y + math.sin(a) * 5)
    def timber(z, x, y, trees, name):
        """A stand meant for the axe: marked trees among the stumps of those already taken, a woodpile, a sawhorse."""
        best = None
        for r in range(0, 34, 2):
            for a in range(16):
                X, Y = int(x + math.cos(a * .3927) * r), int(y + math.sin(a * .3927) * r)
                if z.free(X, Y, 5, 1) and not z.clear[Y, X] and z.ground[Y, X] == 0 and z.free(X - 7, Y, 1) and z.free(X + 7, Y, 1): best = (X, Y); break
            if best: break
        if not best: print('no room for', name); return
        x, y = best; n = 0; fl = {'coast': 3, 'steppe': 3, 'desert': 11, 'barrens': 4, 'volcanic': 0, 'crystal': 0, 'tundra': 0}.get(z.name, 2)      # the floor of the stand: leaf mold, or grass, or trodden earth; none on snow and rock
        if fl: z.ground[z.ell(x, y, 9, 6, .25, x) & z.grass & ~z.keep] = fl
        for i in range(9): a = i * 2.39996; d = 1.6 + 2.15 * math.sqrt(i); n += z.put(z.r.choice(trees), x + math.cos(a) * d * 1.35, y + math.sin(a) * d, .4)
        for i in range(7): a = z.r.uniform(0, math.tau); d = z.r.uniform(3, 8); z.put('stump', x + math.cos(a) * d * 1.3, y + math.sin(a) * d * .8)
        z.put('log_pile!', x + 9, y + 3, .3); z.put('chop_block!', x + 6, y + 5); z.put('fallen_log!', x - 8, y + 4); z.sites.append({'kind': 'timber', 'id': trees[0], 'x': x, 'y': y, 'name': name}); print('timber', name, best, n)
    def spread(z, m, n, apart, seed, pad=4, road=5):
        """n places on open ground, well apart: the ones nearest a road first, so they are come across."""
        c = [(x, y) for (x, y) in z.poisson(m & z.grass & ~z.clear & ~z.keep & (z.d_road > road) & (z.d_sea > 9) & (z.d_river > 5) & (z.d_rock > 4) & (z.d_keep > 7), 9, seed) if z.free(x, y, pad)]; c.sort(key=lambda q: z.d_road[q[1], q[0]] + z.r.random() * 60); out = []
        for q in c:
            if len(out) < n and all((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 > apart * apart for o in out): out.append(q)
        return out
    def outcrops(z, m, n, rock, seed, name='Outcrop', dust=None):
        """Stone to be had: six or seven boulders shouldering up out of the ground together, with rubble round them."""
        for (x, y) in z.spread(m, n, 74, seed, 4):
            got = 0
            if dust: z.ground[z.ell(x, y, 7, 4.6, .3, seed + x) & z.grass] = z.kinds.index(dust)
            for (dx, dy) in ((0, 0), (-3, 0), (3, 1), (-1, -2), (2, -2), (-4, 2), (0, 2), (5, -1)): got += z.put(rock, x + dx + z.r.choice((0, 0, 1)), y + dy, .2)
            if got > 3: z.sites.append({'kind': 'stone', 'id': rock, 'x': x, 'y': y})
    def patch(z, m, n, crop, seed, ground=None, many=22, gap=1.9):
        """Something that can be eaten, growing wild in a patch."""
        for (x, y) in z.spread(m, n, 70, seed, 3):
            q = z.ell(x, y, 7, 4.6, .35, seed + x) & z.grass & ~z.keep & (z.d_road > 2)
            if ground: z.ground[q] = z.kinds.index(ground)
            got = sum(z.put(crop, *t) for t in z.poisson(q, gap, seed + y)[:many])
            if got > 7: z.sites.append({'kind': 'crop', 'id': crop, 'x': int(x), 'y': int(y)})
    def verge(z, seed):
        for (x, y) in z.poisson(z.grass & (z.d_road > 1.6) & (z.d_road < 3.4) & (z.noise(14, seed) > .5), 2.6, seed): z.put(z.r.choice(('grass', 'grass', 'flower_y', 'flower_w', 'fern')), x, y, 0, 1.4)
    def meadowland(z, m, seed):
        """What is left: open grass in tufts and drifts, never even."""
        a = z.noise(12, seed); b = z.noise(30, seed + 1); fl = ['flower_w', 'flower_y', 'flower_r', 'flower_b']
        for (x, y) in z.poisson(m & z.grass & (a > .52), 2.7, seed):
            z.put(fl[int(min(3, max(0, b[y, x] * 4)))] if a[y, x] > .70 else 'grass', x, y)
    def furrows(z):
        """Plowed ridges over all the soil: long pieces where four tiles run together, short ones at the ends."""
        for y in range(z.h):
            x = 0; row = (z.ground[y] == 1) & z.grass[y] & ~z.keep[y] & (z.d_road[y] > 1.2)
            while x < z.w:
                if not row[x]: x += 1; continue
                if x + 4 <= z.w and row[x:x + 4].all(): z.props.setdefault('furrow4', []).append([x, y]); x += 4
                else: z.props.setdefault('furrow1', []).append([x, y]); x += 1
    def save(z):
        z.furrows(); import art300_sow; z.props = art300_sow.thin(art300_sow.tighten(art300_sow.strip(z.props), z.sites), z.name)      # 1.20.0: no single tufts and flowers: art283_strew.py sows clumps of them, in patches
        path = ROOT + 'data/dress.json'; D = json.load(open(path)) if os.path.exists(path) else {}; runs = []
        import art270_edges; z.ground = art270_edges.soften(np.asarray(z.ground).astype(np.uint8), [k for k, n in enumerate(z.kinds) if n in art270_edges.LAID], sum(map(ord, z.name)))      # 1.17.0: edges that wander
        for y in range(z.h):
            row = z.ground[y]; x = 0
            while x < z.w:
                if row[x]: a = x; k = row[x]; x = int(np.argmax(np.append(row[a:] != k, True))) + a; runs += [int(y), int(a), int(x) - 1, int(k)]
                else: nz = np.flatnonzero(row[x:]); x = x + nz[0] if len(nz) else z.w
        D[z.name] = {'props': {k: [c for q in v for c in q] for k, v in sorted(z.props.items())}, 'ground': runs, 'kinds': z.kinds, 'sites': z.sites, 'soft': 1, 'calm': 1}
        json.dump(D, open(path, 'w'), separators=(',', ':')); print(z.name, z.n, 'props', len(runs) // 4, 'runs', os.path.getsize(path) // 1024, 'KB'); print({k: len(v) for k, v in z.props.items()})
    def view(z, out, S=3, x0=310, x1=970):
        base = {'meadow': (96, 160, 74), 'forest': (63, 112, 66), 'autumn': (156, 148, 64), 'coast': (230, 207, 150), 'swamp': (85, 104, 60), 'fungal': (60, 100, 100), 'steppe': (180, 172, 92), 'desert': (220, 174, 104), 'barrens': (180, 104, 74), 'volcanic': (76, 64, 70), 'crystal': (138, 120, 180), 'tundra': (220, 230, 240)}[z.name]
        col = np.array([list(base), [176, 140, 92], [64, 120, 190], [90, 84, 84], [220, 200, 140]] + [[255, 0, 255]] * 11, np.uint8); im = col[z.g & 15]; im[(z.ground == 1) & z.grass] = (134, 98, 62); im[(z.ground == 2) & z.grass] = (62, 116, 60); im[(z.ground == 3) & z.grass] = (104, 164, 80); im[(z.ground > 3) & z.grass] = (im[(z.ground > 3) & z.grass] * .86).astype(np.uint8); im[z.keep] = (im[z.keep] * .8).astype(np.uint8)
        im = cv2.resize(im[:, x0:x1], None, fx=S, fy=S, interpolation=0)
        def c(n): return (20, 80, 26) if n.startswith('tree') else (200, 40, 60) if 'berry' in n else (44, 104, 40) if n.startswith('bush') else (240, 200, 90) if 'crop' in n or 'hay' in n or 'stook' in n else (250, 240, 200) if n.startswith('flower') else (30, 120, 40) if n.startswith('hedge') else (134, 98, 62) if n.startswith('furrow') else (120, 190, 80) if n in ('grass', 'fern', 'reeds', 'drygrass', 'seagrass') else (70, 70, 76) if 'rock' in n or 'stone' in n else (230, 120, 40)
        for q in z.j['placed']:
            x, y = q[1], q[2]; r = 4 if q[0].startswith('tree') else 1; cv2.circle(im, ((x - x0) * S + 1, y * S), r, c(q[0]), -1)
        for k, v in z.props.items():
            if k.startswith('furrow'): continue
            for (x, y) in v: r = 5 if k.startswith('tree') else 2 if k.startswith(('bush', 'hay', 'stook')) else 1; cv2.circle(im, ((x - x0) * S + 1, y * S - (2 if r > 4 else 0)), r, c(k), -1); (r > 4) and cv2.circle(im, ((x - x0) * S, y * S - 4), 2, (90, 170, 70) if k.endswith('!') else (230, 220, 90), -1)
        cv2.imwrite(out, im[..., ::-1])


def meadow():
    z = Zone('meadow'); OAKS = ('tree_oak0', 'tree_oak1', 'tree_oak0', 'tree_blossom0'); wild = z.d_keep > 5
    # ---- places for the axe first, so nothing else takes their ground
    for (x, y, n) in ((548, 262, 'Elderwood Cut'), (742, 128, 'North Road Stand'), (836, 330, 'Marsh Road Stand'), (452, 368, 'West Shore Stand'), (690, 466, 'Gateway Stand'), (892, 262, 'Rise Stand')): z.timber(x, y, ('tree_oak0', 'tree_oak1'), n)
    # ---- woods with names
    saltmere = z.ell(455, 402, 44, 17, .3, 3) & wild; brindle = z.ell(806, 158, 46, 25, .32, 4) & wild; shelf = z.ell(395, 48, 26, 17, .3, 5) | z.ell(512, 58, 30, 19, .3, 6); rise = z.ell(908, 232, 17, 26, .3, 7) & wild; coast = z.ell(815, 420, 26, 13, .3, 8) & wild; north = z.ell(668, 150, 26, 15, .3, 9) & wild
    for i, (m, t) in enumerate(((saltmere, OAKS), (brindle, ('tree_oak0', 'tree_oak1', 'tree_maple0', 'tree_oak1')), (shelf, ('tree_pine0', 'tree_oak1', 'tree_pine1')), (rise, OAKS), (coast, ('tree_oak1', 'tree_pine0')), (north, ('tree_blossom0', 'tree_oak0', 'tree_blossom0')))): z.wood(m, t, seed=30 + i * 7)
    old = np.zeros((z.h, z.w), np.float32)                                                 # the Elderwood stands already: only its floor is laid, and what lies on it
    for q in z.j['placed']:
        if q[0].startswith('tree') and not z.keep[q[2], q[1]]: old[q[2], q[1]] = 1
    elder = (cv2.GaussianBlur(old, (0, 0), 4) > .028) & (z.X < 590) & (z.Y > 120) & wild; z.ground[elder & z.grass & (z.d_road > 3)] = 2
    for (x, y) in z.poisson(elder, 4.4, 41): z.put(z.r.choice(('fern', 'fern', 'mushrooms', 'stump', 'flower_w', 'fallen_log')), x, y)
    woods = elder | saltmere | brindle | shelf | rise | coast | north
    # ---- the farms: the Gateway Fields, and the holdings between the villages and the crossroads
    farm = (z.Y > 366 + z.noise(19, 77) * 26) & (z.Y < 506 + z.noise(15, 78) * 14) & (z.d_sea > 11) & (z.d_keep > 4) & ~cv2.dilate(woods.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    farm |= z.ell(560, 296, 34, 17, .15, 11) & (z.d_keep > 4) & (z.d_river > 6); farm |= z.ell(716, 318, 28, 15, .15, 12) & (z.d_river > 6)
    z.fields(farm, (33, 23), ['wheat', 'orchard', 'garden', 'hay', 'pasture', 'barley', 'pasture', 'orchard'], seed=5)
    # ---- the downs in flower, the heath above the east shore
    z.drifts(z.ell(640, 84, 66, 50, .2, 13), ['flower_w', 'flower_b', 'flower_y', 'flower_r', 'flower_w'], 60); heath = z.ell(892, 176, 30, 40, .3, 14) & wild
    for (x, y) in z.poisson(heath & z.grass, 3.1, 70): z.put(z.r.choice(('bush_dry!', 'drygrass', 'drygrass', 'flower_b', 'flower_b', 'rock_stone!' if z.r.random() < .3 else 'grass')), x, y)
    z.outcrops(z.grass & ~farm & (z.ground == 0), 9, 'rock_stone', 140); z.banks(80); z.shore(90); rest = z.grass & ~farm & ~heath & ~z.keep & (z.d_keep > 3)
    z.copses(rest & ~woods, 26, OAKS, 100); z.verge(110); z.meadowland(rest & (z.ground == 0), 120)
    # ---- a lone oak on the open ground, a bench under some
    for (x, y) in z.poisson(rest & (z.ground == 0) & (z.d_road > 5) & (z.d_sea > 10) & ~z.clear, 24, 130):
        if z.put(z.r.choice(('tree_oak0', 'tree_oak1')) + '!', x, y, 1.2) and z.r.random() < .3: z.put('bench', x + 2, y + 1)
    z.save(); z.view('/tmp/zv2.png')


# ---- the other eleven, each from its own palette of plants, by the same hand. cover: how much of it is wood; woods: [trees, floor, edge, gap,
# ground under it]; patches: ground that shows through, by noise; open: tufts on the open ground; drift: sweeps of colour; bank: [tree, reed];
# stone / crop: what is mined and picked, and in how many places; lone: what stands alone; clutter: what lies about.
OLD = ('fern', 'mushrooms', 'fallen_log', 'stump')
WILD = {
    'forest': dict(cover=.50, woods=[[('tree_darkoak0', 'tree_darkoak1', 'tree_darkoak0'), OLD, ('bush_dark!', 'fern'), 3.1, None], [('tree_pine0', 'tree_pine1'), ('fern', 'fern', 'rock_moss!', 'stump'), ('fern', 'bush_dark!'), 2.9, None]], patches=[('meadow', 24, .70)], open=('fern', 'fern', 'grass', 'mushrooms'), drift=('flower_w', 'fern', 'flower_b', 'glowshrooms'), bank=('tree_willow0', 'reeds'), stone=('rock_moss', 9), crop=('mushrooms', 6), lone=('tree_darkoak0', 'tree_autumn0', 'tree_pine1'), clutter=('stump', 'fallen_log!', 'rock_moss!'), timber=('tree_darkoak0', 'tree_pine0')),
    'autumn': dict(cover=.44, woods=[[('tree_maple0', 'tree_maple1', 'tree_maple0'), ('grass_russet', 'stump', 'fallen_log', 'mushrooms'), ('bush_ember!', 'grass_russet'), 3.2, 'forest'], [('tree_gold0', 'tree_autumn0', 'tree_gold0'), ('grass_russet', 'grass_russet', 'stump'), ('bush_ember!', 'fern'), 3.3, None]], patches=[('meadow', 26, .76)], open=('grass_russet', 'grass_russet', 'grass'), drift=('flower_y', 'grass_russet', 'flower_r'), bank=('tree_autumn0', 'reeds'), stone=('rock_stone', 9), crop=('pumpkin', 7), lone=('tree_gold0', 'tree_maple1'), clutter=('stump', 'fallen_log!', 'hay_bale!'), timber=('tree_maple0', 'tree_autumn0')),
    'coast': dict(cover=.20, woods=[[('tree_palm0', 'tree_palm1'), ('seagrass', 'seagrass', 'bush_sea!', 'driftwood'), ('bush_sea!', 'seagrass'), 3.6, 'meadow']], patches=[('meadow', 30, .60)], open=('seagrass', 'seagrass', 'shell', 'drygrass'), drift=('seagrass', 'flower_y', 'shell'), bank=('tree_palm1', 'reeds'), stone=('rock_beach', 10), crop=('crop_coconut', 6), lone=('tree_palm0', 'tree_palm1'), clutter=('driftwood', 'rock_beach!', 'shell', 'bush_sea!'), timber=('tree_palm0', 'tree_palm1')),
    'swamp': dict(cover=.36, woods=[[('tree_willow0', 'tree_willow1', 'tree_willow0', 'tree_snag0'), ('reeds_rush', 'mushrooms', 'fallen_log', 'fern'), ('bush_swamp!', 'reeds'), 3.4, 'forest']], patches=[('meadow', 28, .80)], open=('reeds_rush', 'reeds', 'grass', 'bush_swamp!'), drift=('reeds', 'reeds_rush', 'flower_b'), bank=('tree_willow1', 'reeds'), stone=('rock_mud', 9), crop=('mushrooms', 6), lone=('tree_snag0', 'tree_willow1'), clutter=('fallen_log!', 'rock_mud!', 'tree_snag0!'), timber=('tree_willow0', 'tree_willow1')),
    'fungal': dict(cover=.42, woods=[[('tree_shroomtree0', 'tree_shroomtree1'), ('glowshrooms', 'fern', 'mushrooms', 'flower_glow'), ('bush_swamp!', 'flower_glow'), 3.2, 'forest']], patches=[('swamp', 24, .72)], open=('fern', 'flower_glow', 'fern'), drift=('flower_glow', 'flower_glow', 'fern', 'glowshrooms'), bank=('tree_shroomtree1', 'reeds'), stone=('rock_moss', 9), crop=('glowshrooms', 6), lone=('tree_shroomtree0', 'tree_shroomtree1'), clutter=('rock_moss!', 'mushrooms', 'flower_glow'), timber=('tree_shroomtree0', 'tree_shroomtree1')),
    'steppe': dict(cover=.13, woods=[[('tree_acacia0',), ('drygrass', 'drygrass', 'bush_dry!'), ('bush_dry!', 'drygrass'), 4.2, None]], patches=[('meadow', 34, .66), ('desert', 19, .82)], open=('drygrass', 'drygrass', 'grass'), drift=('drygrass', 'flower_y', 'drygrass', 'flower_w'), bank=('tree_acacia0', 'reeds'), stone=('rock_stone', 10), crop=('crop_barley', 7), lone=('tree_acacia0', 'tree_acacia0', 'standing_stone'), clutter=('rock_stone!', 'bush_dry!', 'standing_stone!'), timber=('tree_acacia0', 'tree_acacia0')),
    'desert': dict(cover=.10, woods=[[('tree_palm0', 'tree_palm1'), ('drygrass', 'grass', 'bush_dry!'), ('bush_dry!', 'grass'), 3.6, 'meadow']], patches=[('sand', 22, .62), ('barrens', 30, .80)], open=('drygrass', 'drygrass', 'bush_dry!'), drift=('drygrass', 'bones'), bank=('tree_palm0', 'reeds'), stone=('rock_sand', 12), crop=('cactus', 7), lone=('cactus!', 'tree_dead0', 'cactus!'), clutter=('rock_sand!', 'bones', 'skull', 'cactus!'), timber=('tree_palm0', 'tree_dead0')),
    'barrens': dict(cover=.09, woods=[[('tree_dead0',), ('drygrass', 'bones', 'stump'), ('bush_dry!', 'drygrass'), 4.0, None]], patches=[('desert', 24, .64), ('path', 17, .84)], open=('drygrass', 'drygrass', 'bones'), drift=('drygrass', 'bones', 'skull'), bank=('tree_dead0', 'reeds'), stone=('rock_red', 13), crop=('crop_chili', 7), lone=('tree_dead0', 'cactus!'), clutter=('rock_red!', 'rock_red!', 'bones', 'skull', 'bush_dry!'), timber=('tree_dead0', 'tree_dead0')),
    'volcanic': dict(cover=.18, woods=[[('tree_charred0',), ('stump', 'rock_ash!', 'bones'), ('rock_ash!', 'stump'), 3.6, None]], patches=[('barrens', 22, .70)], open=('bones', 'drygrass', 'stump'), drift=('drygrass', 'vent'), bank=('tree_charred0', 'vent'), stone=('rock_obsidian', 12), crop=('crop_yam', 7), lone=('tree_charred0',), clutter=('rock_obsidian!', 'rock_ash!', 'rock_ash!', 'vent', 'bones'), timber=('tree_charred0', 'tree_charred0')),
    'crystal': dict(cover=.24, woods=[[('tree_crystaltree0',), ('flower_glow', 'glowshrooms', 'crystal_c!'), ('flower_glow', 'crystal_p!'), 3.6, None]], patches=[], open=('flower_glow', 'grass', 'flower_glow'), drift=('flower_glow', 'flower_w', 'flower_glow', 'flower_b'), bank=('tree_crystaltree0', 'flower_glow'), stone=('rock_glim', 10), crop=('crop_starfruit', 7), lone=('tree_crystaltree0', 'crystal_p!'), clutter=('crystal_p!', 'crystal_c!', 'rock_glim!'), timber=('crystal_p', 'crystal_c'), timbername='crystal'),
    'tundra': dict(cover=.36, woods=[[('tree_snowpine0', 'tree_snowpine1'), ('frostgrass', 'rock_snow!', 'fallen_log'), ('frostgrass', 'bush_frost!'), 3.0, None]], patches=[], open=('frostgrass', 'frostgrass', 'frostgrass'), drift=('frostgrass', 'frostgrass'), bank=('tree_snowpine0', 'frostgrass'), stone=('rock_snow', 10), crop=('bush_frost', 7), lone=('tree_snowpine0', 'icespike!'), clutter=('rock_snow!', 'icespike!', 'icespike!'), timber=('tree_snowpine0', 'tree_snowpine1')),
}
def wild(name, seed):
    z = Zone(name); C = WILD[name]; land = z.grass & (z.d_keep > 4); far = land & (z.d_sea > 7)
    for kind, cell, thr in C['patches']: z.ground[land & (z.noise(cell, seed + 1) > thr) & (z.d_road > 3)] = z.kinds.index(kind)
    # places for the axe, along the roads
    for i, (x, y) in enumerate(z.spread(far, 6, 110, seed + 2, 7, 7)): z.timber(x, y, C['timber'], '%s stand %d' % (name, i + 1))
    # woods where the land rolls that way: great ones and small, cut by the roads, each of one sort of tree
    n = z.noise(46, seed + 3) * .68 + z.noise(17, seed + 4) * .32; ok = far & (z.d_river > 3) & (z.d_rock > 3); m = np.zeros_like(ok)
    if ok.any(): m = ok & (n > np.quantile(n[ok], 1 - C['cover']))
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)).astype(bool); cnt, lab = cv2.connectedComponents(m.astype(np.uint8))
    which = z.noise(60, seed + 5)
    for i, W in enumerate(C['woods']):
        q = m & ((which > .5) == bool(i)) if len(C['woods']) > 1 else m; z.wood(q, W[0], W[1], W[2], W[3], seed + 20 + i * 9); z.ground[q & (z.ground == 2)] = z.kinds.index(W[4]) if W[4] else 0
    open_ = land & ~m
    z.outcrops(open_, C['stone'][1], C['stone'][0], seed + 40); z.patch(open_, C['crop'][1], C['crop'][0], seed + 50)
    z.drifts(open_ & (z.noise(40, seed + 6) > .60), list(C['drift']), seed + 60, 1.9, .5); z.banks(seed + 70, C['bank'][0], C['bank'][1])
    if name not in ('coast', 'desert', 'volcanic', 'tundra', 'crystal'): z.shore(seed + 80)
    z.copses(open_, 16, C['woods'][0][0], seed + 90) if name not in ('desert', 'barrens', 'volcanic') else None
    for (x, y) in z.poisson(open_ & (z.d_road > 4) & (z.d_sea > 6) & ~z.clear, 15, seed + 100):                                  # what lies about, in twos and threes
        for _ in range(z.r.choice((1, 2, 2, 3))): z.put(z.r.choice(C['clutter']), x + z.r.randint(-3, 3), y + z.r.randint(-2, 2), .4)
    for (x, y) in z.poisson(open_ & (z.d_road > 5) & (z.d_sea > 8) & ~z.clear, 23, seed + 110): t = z.r.choice(C['lone']); z.put(t if t.endswith('!') else t + '!', x, y, 1.2)
    # small growth gathers in clumps with open ground between, and a few strays: spread evenly it reads as wallpaper
    a = z.noise(9, seed + 7) * .6 + z.noise(24, seed + 8) * .4; lim = np.quantile(a[open_], [.42, .80]) if open_.any() else (.5, .8)
    for (x, y) in z.poisson(open_ & (a > lim[1]), 2.3, seed + 120): z.put(z.r.choice(C['open']), x, y)
    for (x, y) in z.poisson(open_ & (a > lim[0]) & (a <= lim[1]), 6.5, seed + 121): z.put(z.r.choice(C['open']), x, y)
    z.save(); z.view('/tmp/zv_%s.png' % name, 2, 260, 1020)


if __name__ == '__main__':
    for nm in sys.argv[1:]: meadow() if nm == 'meadow' else wild(nm, 200 + sorted(WILD).index(nm) * 137)
