"""1.18.0: Mirefen and Emberfall, laid out afresh. Each was one color from shore to shore, with the same few things scattered evenly over it.
This works out, from the bare land as the game lays it (art280_base.npz: roads, villages, lairs, rock, what the plans set down), where the water of the
fen lies and the lava of the volcano runs, which ground is where and what grows on it, and writes it all into data/dress.json, beside the other zones'
entries (which it does not touch). src/lands.gd lays what the dressing cannot: late water and lava, marks, small lights.
    python3 art280_land_ground.py            the painted grounds (once; again after anything else has changed ground.png or turf.png)
    python3 art280_lands.py props            the pictures: lands280.png, marks280.png, puffs280.png, the band 8570 to 9170 of props.png, and props.json
    python3 art280_lands.py dress [zone]     the land-use of both zones: data/dress.json; a chart of each to /tmp/lands/plan_<zone>.png
    python3 art280_lands.py pads             1.18.1: only thins out the lily pads in data/dress.json (part of "dress" too)
    python3 art280_lands.py                  props, then dress
The scenes and landmarks are in data/scenes/swamp.json and volcanic.json; the dressing keeps off their ground, so run "dress" after changing them."""
import json, math, os, random, sys, zlib
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(HERE) + '/'
W, H = 1280, 435
KINDS = ['', 'soil', 'path', 'fen_mud', 'fen_peat', 'fen_moss', 'basalt', 'causeway', 'crust', 'ashfall', 'cinder', 'black_flags', 'meadow']


class Land:
    def __init__(s, zone, seed, own):
        Z = np.load(os.path.join(HERE, 'art280_base.npz')); m = json.loads(bytes(Z[zone + '_m']).decode()); s.zone = zone; s.m = m; s.id = {k: i for i, k in enumerate(m['order'])}; s.all = Z[zone + '_g'].copy(); s.sol = Z[zone + '_s'][:H]; g = s.all[:H]; s.g = g; s.r = random.Random(seed); s.seed = seed; s.Y, s.X = np.mgrid[0:H, 0:W]
        is_ = lambda *n: np.isin(g, [s.id[k] for k in n if k in s.id]); s.is_ = is_
        wet = is_('water', 'lava'); n, lab = cv2.connectedComponents(wet.astype(np.uint8), connectivity=4); edge = set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])); edge.discard(0); s.sea = np.isin(lab, list(edge)) & wet
        if zone == 'volcanic': s.sea &= is_('water'); low = (s.Y > H - 34) & is_('lava'); s.flow = low      # the Lava Flow along the south border
        else: s.flow = np.zeros_like(wet)
        s.lake = wet & ~s.sea & ~s.flow; s.rock = np.isin(g, [i for k, i in s.id.items() if k.startswith('wall_')]) | is_('cave_wall', 'ruin_wall'); s.road = is_('path', 'bridge'); s.own = is_(*own)
        s.keep = (s.sol & 16) > 0; s.ring = (s.sol & 128) > 0; s.pads = np.zeros((H, W), bool)
        for x, y in m['pads']:
            if 0 <= y < H: s.pads[y, x] = True
        s.put_ = {}; s.taken = np.zeros((H, W), bool); s.props = {}; s.fix = np.zeros((H, W), bool); s.trees0 = []
        for id_, x, y, garden in m['placed']:
            if not 0 <= y < H: continue
            s.put_[(x, y)] = id_
            if id_.startswith('tree_') and not s.keep[y, x]: s.trees0.append((id_, x, y))
            else: s.fix[y, x] = True
            s.taken[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
        s.poi = np.zeros((H, W), bool)
        for p in m['pois']:
            if 0 <= p[3] < H and p[0] != 'sight' or p[0] == 'sight' and p[1] in ('The Drowned King',): s.poi[min(H - 1, max(0, p[3])), p[2]] = True
        for q in m['sites']: s.fix[min(H - 1, max(0, q[3])), q[2]] = True
        s.d_sea = s.dist(s.sea); s.d_road = s.dist(s.road); s.d_lake = s.dist(s.lake | s.flow); s.d_rock = s.dist(s.rock); s.d_keep = s.dist(s.keep | s.pads); s.d_ring = s.dist(s.ring); s.d_fix = s.dist(s.fix); s.d_poi = s.dist(s.poi)
        p = os.path.join(R, 'data/scenes/%s.json' % zone); s.scenes = json.load(open(p)) if os.path.exists(p) else []; s.size = {k: v[2:] for k, v in json.load(open(R + 'data/marks280.json')).items()}; s.sc = np.zeros((H, W), bool)
        for q in s.scenes: a, b = q.get('clear', [8, 6]); s.sc |= ((s.X - q['x']) / a) ** 2 + ((s.Y - q['y']) / b) ** 2 <= 1
        s.wild = np.zeros((H, W), bool)
        for q in s.scenes:
            if q.get('flow'): a, b = q['clear']; s.wild |= ((s.X - q['x']) / a) ** 2 + ((s.Y - q['y']) / b) ** 2 <= 1.6      # a stream may run through this one
        s.d_sc = s.dist(s.sc); s.d_dry = s.dist(s.sc & ~s.wild); s.ground = np.zeros((H, W), np.uint8); s.late = {}; s.marks = {}; s.lights = []; s.swap = {}; s.sites = []; s.free0 = s.own & ~s.road & ~s.rock & ~s.keep & ~s.pads & ~s.ring
    @staticmethod
    def dist(m): return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) if m.any() else np.full(m.shape, 999., np.float32)
    def noise(s, cell, k, cy=None):
        cy = cy or cell; r = np.random.RandomState(s.seed * 31 + k); a = cv2.resize(r.rand(int(H / cy) + 4, int(W / cell) + 4).astype(np.float32), None, fx=cell, fy=cy, interpolation=cv2.INTER_CUBIC)[:H, :W]; return np.clip(a, 0, 1)
    def rank(s, a, m): o = np.zeros_like(a); v = a[m]; o[m] = np.argsort(np.argsort(v)) / max(1, len(v) - 1); return o
    def ell(s, x, y, rx, ry, rough=.28, k=1): return np.hypot((s.X - x) / rx, (s.Y - y) / ry) + (s.noise(9, 500 + k) - .5) * 2 * rough < 1
    def line(s, pts, w, rough=.35, k=1, wind=0.):
        """A stream through these places, w tiles to either side, that wanders and widens."""
        P = []; r = random.Random(s.seed + k)
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2)); [P.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)) for i in range(n)]
        P.append(pts[-1]); m = np.zeros((H, W), np.uint8); ph = r.uniform(0, 6); Q = []
        for i, (x, y) in enumerate(P):
            a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; e = min(1, i / 6, (len(P) - 1 - i) / 6); o = e * wind * (math.sin(i * .19 + ph) + .5 * math.sin(i * .43 + ph * 2)); Q.append((x - dy / L * o, y + dx / L * o))
        for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])): cv2.line(m, (int(round(a[0] * 8)), int(round(a[1] * 8))), (int(round(b[0] * 8)), int(round(b[1] * 8))), 1, max(1, int(round(2 * w * (1 + .3 * math.sin(i * .23 + ph))))), shift=3)
        return m.astype(bool)
    def poisson(s, m, gap, k):
        """Places in a mask no nearer than `gap` to each other (a number, or a field of numbers), in no order you could see."""
        r = np.random.RandomState(s.seed * 7 + k); ys, xs = np.where(m); o = r.permutation(len(ys)); cell = {}; out = []; G = gap if isinstance(gap, np.ndarray) else None; big = float(G.max()) if G is not None else gap
        for i in o:
            x, y = int(xs[i]), int(ys[i]); q = float(G[y, x]) if G is not None else gap; a, b = int(x // big), int(y // big)
            if all((px - x) ** 2 + (py - y) ** 2 >= q * q for u in (-1, 0, 1) for v in (-1, 0, 1) for (px, py) in cell.get((a + u, b + v), ())): cell.setdefault((a, b), []).append((x, y)); out.append((x, y))
        return out
    def clumps(s, m, gap, k, lo, hi, near=1.35):
        """Things that grow in company: a few here, a dozen there, close together, and nothing between."""
        r = random.Random(s.seed * 13 + k); out = []; have = {}
        for x, y in s.poisson(m, gap, k):
            n = int(round(lo + (hi - lo) * r.random() ** 1.8)); got = []
            for i in range(n * 5):
                if len(got) >= n: break
                a, d = r.uniform(0, math.tau), (.0 if i == 0 else near * r.uniform(.8, 1.3) * math.sqrt(1 + len(got)) * .95); X, Y = int(round(x + math.cos(a) * d * 1.25)), int(round(y + math.sin(a) * d * .85))
                if not (0 <= X < W and 0 <= Y < H) or not m[Y, X] or any((X - p) ** 2 + ((Y - q) * 1.15) ** 2 < near * near for p, q in got) or (X, Y) in have: continue
                got.append((X, Y)); have[(X, Y)] = 1
            out += got
        return out
    def free(s, x, y, wet=False):
        if not (12 <= x < W - 12 and 4 <= y < H - 4): return False
        return bool(s.free0[y, x] and not s.taken[y, x] and not s.sc[y, x] and s.d_road[y, x] > 1.6 and s.d_sea[y, x] > 1.2 and (wet or not s.water[y, x]))
    def put(s, id_, x, y, room=0, wet=False):
        x, y = int(round(x)), int(round(y))
        if not s.free(x, y, wet): return False
        s.props.setdefault(id_, []).append((x, y)); s.taken[y, x] = True
        if room: s.taken[max(0, y - room + 1):y + room, max(0, x - room):x + room + 1] = True
        return True
    def mark(s, id_, x, y, flip=None): s.marks.setdefault(id_, []).append((int(x), int(y), int(s.r.random() < .5) if flip is None else int(flip)))
    # ---- whoever stands on dry ground can walk off it
    def join(s, wet, small=46):
        """Drowns the scraps of land that the water cuts off, and lays a ford to the ones that are worth something."""
        for _ in range(60):
            dry = (s.road | (s.all[:H] != s.id['water'])) & ~s.sea & ~(s.lake & ~s.road) & ~s.rock & ~(wet & ~s.road); n, lab, st, _c = cv2.connectedComponentsWithStats(dry.astype(np.uint8), connectivity=4); main = 1 + int(np.argmax(st[1:, 4])); done = True
            for i in range(1, n):
                if i == main: continue
                m = lab == i; worth = (m & (s.fix | s.poi | s.road | s.sc | s.ring)).any(); edge = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
                if not (edge & wet).any(): continue                         # shut in by something older than this
                if st[i, 4] < small and not worth: wet |= m & s.free0; done = done and not (m & s.free0).any(); continue
                d = s.dist(lab == main); ys, xs = np.where(m); j = int(np.argmin(d[ys, xs])); x, y = xs[j], ys[j]; ty, tx = np.where(lab == main); q = int(np.argmin((tx - x) ** 2 + (ty - y) ** 2)); c = np.zeros((H, W), np.uint8); cv2.line(c, (int(x), int(y)), (int(tx[q]), int(ty[q])), 1, 3); wet &= ~c.astype(bool); done = False; break
            if done: break
        return wet
    def north(s, m, wide):
        """For each place: how many rows up the screen it is to the nearest of these, a few columns either way."""
        k = np.zeros((3, 2 * wide + 1), np.uint8); k[1] = 1; m = cv2.dilate(m.astype(np.uint8), k).astype(bool); out = np.full((H, W), 99, np.int32); run = np.full(W, 99)
        for y in range(H): run = np.where(m[y], 0, run + 1); out[y] = run
        return out
    def on(s, x, y, w, h):
        """Whether a mark w by h pixels round a place lies on open ground all over: no road, water or rock under any corner of it."""
        for a in (-.46, 0, .46):
            for b in (-.46, 0, .46):
                X, Y = int(x + a * w / 16), int(y + b * h / 16)
                if not (0 <= X < W and 0 <= Y < H) or not s.free0[Y, X] or s.water[Y, X] or s.sc[Y, X]: return False
        return True
    def short(s, m, most=30):
        """Only the crossings a road makes in a few steps: where a stream runs along with the road for a while, it stays beside it."""
        n, lab, st, _c = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); m = m.copy()
        for i in range(1, n):
            print('   crossing', [int(st[i, 0] + st[i, 2] / 2), int(st[i, 1] + st[i, 3] / 2)], int(st[i, 4]), 'tiles' + ('' if 4 < st[i, 4] <= most else ': left out'))
            if not 4 < st[i, 4] <= most: m[lab == i] = False
        return m
    def core(s):
        """The ground of every scene that has to be seen: its middle and what stands before it."""
        m = np.zeros((H, W), bool)
        for q in s.scenes: a, b = q.get('clear', [8, 6]); m |= ((s.X - q['x']) / (a * .92)) ** 2 + ((s.Y - q['y'] - .6) / (b * .72)) ** 2 <= 1
        return m
    def lay_scene(s, sc):
        for g in sc.get('ground', []):                                      # Scenes.lay_ground does it in the game; here only so that nothing is planted on it
            pass
    def timber(s, x, y, trees, name, floor):
        n = 0; e = s.ell(x, y, 9, 6, .25, x) & s.free0 & ~s.water; s.ground[e] = KINDS.index(floor)
        for i in range(9): a = i * 2.39996; d = 1.6 + 2.5 * math.sqrt(i); n += s.put(trees[i % len(trees)], x + math.cos(a) * d * 1.35, y + math.sin(a) * d, 1)
        for i in range(7): a = s.r.uniform(0, math.tau); d = s.r.uniform(3, 8); s.put('stump_burnt0' if s.zone == 'volcanic' else 'stump', x + math.cos(a) * d * 1.3, y + math.sin(a) * d * .8)
        s.put('log_pile!', x + 9, y + 3); s.put('chop_block!', x + 6, y + 5); s.sites.append({'kind': 'timber', 'id': trees[0], 'x': x, 'y': y, 'name': name})
        if n < 6: print('   timber', name, n)
    def outcrop(s, x, y, rock):
        n = sum(s.put(rock, x + dx, y + dy) for dx, dy in ((0, 0), (-3, 0), (3, 1), (-1, -2), (2, -2), (-4, 2), (0, 2), (5, -1))); s.sites.append({'kind': 'stone', 'id': rock, 'x': x, 'y': y})
        if n < 5: print('   outcrop', x, y, n)
    def crop(s, x, y, id_, floor=None, many=22):
        e = s.ell(x, y, 7, 4.6, .35, x) & s.free0 & ~s.water & (s.d_road > 2)
        if floor: s.ground[e] = KINDS.index(floor)
        n = sum(s.put(id_, *t) for t in s.poisson(e, 1.9, y)[:many]); s.sites.append({'kind': 'crop', 'id': id_, 'x': x, 'y': y})
        if n < 8: print('   crop', id_, x, y, n)
    def middle(s):
        """The middle line of every road: [(x, y, which way it runs, how wide)]."""
        if hasattr(s, 'mid_'): return s.mid_
        m = (s.road & s.is_('path')).astype(np.uint8); big = cv2.resize(m * 255, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST); big = (cv2.GaussianBlur(big, (0, 0), 2) > 127).astype(np.uint8) * 255; th = cv2.ximgproc.thinning(big); ys, xs = np.where(th > 0); pts = np.stack([xs, ys], 1) / 3.; d = cv2.distanceTransform(big, cv2.DIST_L2, 5) / 3.; out = []; cell = {}
        for i, (x, y) in enumerate(pts): cell.setdefault((int(x // 5), int(y // 5)), []).append(i)
        for i, (x, y) in enumerate(pts):
            near = np.array([pts[j] for a in (-1, 0, 1) for b in (-1, 0, 1) for j in cell.get((int(x // 5) + a, int(y // 5) + b), ()) if (pts[j][0] - x) ** 2 + (pts[j][1] - y) ** 2 < 20])
            if len(near) < 6: continue
            c = np.cov((near - near.mean(0)).T); w, v = np.linalg.eigh(c)
            if w[1] < 4 * w[0]: continue                                     # a fork
            out.append((x, y, math.atan2(v[1, 1], v[0, 1]) % math.pi, float(d[int(y * 3), int(x * 3)]) * 2))
        s.mid_ = out; return out
    def along(s, want, id_):
        """Logs laid across the road, side by side, wherever it goes through soft ground."""
        got = []
        for x, y, a, wide in s.middle():
            X, Y = int(x), int(y)
            if not (20 < X < W - 20 and 6 < Y < H - 6) or wide < 2.0 or wide > 4.2 or s.d_poi[Y, X] < 9 or s.keep[Y, X] or s.ring[Y, X] or s.pads[Y, X] or not want(X, Y, s.d_wet[Y, X]): continue
            if any((x - p) ** 2 + (y - q) ** 2 < 5.2 for p, q in got): continue
            got.append((x, y)); k = int(round(a / (math.pi / 8))) % 8; n = ('logs%d' if wide > 2.7 else 'logsb%d') % k; w, h = s.size[n]; s.mark(n, x * 16 - w / 2, y * 16 - h / 2, 0)
    def lamps(s, id_, gap):
        got = []; side = 1
        for x, y, a, wide in sorted(s.middle(), key=lambda q: (int(q[0] // 40), q[1])):
            if any((x - p) ** 2 + (y - q) ** 2 < gap * gap for p, q in got): continue
            for sd in (side, -side):
                o = wide / 2 + 1.35; X, Y = x - math.sin(a) * o * sd, y + math.cos(a) * o * sd; X, Y = int(round(X)), int(round(Y))
                if 12 < X < W - 12 and 5 < Y < H - 5 and s.free0[Y, X] and not s.taken[Y, X] and s.d_wet[Y, X] > 1.5 and not s.sc[Y, X] and s.d_road[Y, X] > .9 and s.d_keep[Y, X] > 4 and s.d_ring[Y, X] > 3: s.props.setdefault(id_, []).append((X, Y)); s.taken[Y, X] = True; got.append((x, y)); side = -side; break
    def runs(s, m):
        out = []
        for y in range(H):
            row = m[y]; x = 0
            while x < W:
                if row[x]: a = x; k = row[x]; q = row[a:] != k; x = a + (int(np.argmax(q)) if q.any() else W - a); out.append((y, a, x - 1, int(k)))
                else: nz = np.flatnonzero(row[x:]); x = x + int(nz[0]) if len(nz) else W
        return out
    def save(s):
        P = os.path.join(R, 'data/dress.json'); D = json.load(open(P)); g = s.ground.copy(); g[~s.own | s.road] = 0; far = json.load(open(os.path.join(HERE, 'art280_beyond.json')))[s.zone]      # what the old entry set down past the zone's own border (the first of the coast's beach): as it was
        for k, v in far['props'].items(): s.props.setdefault(k, []).extend((v[i], v[i + 1]) for i in range(0, len(v), 2))
        over = [c for y, a, b, k in far['ground'] for c in (y, a, b, KINDS.index(k))]
        if s.zone == 'swamp': import art300_sow; s.props = art300_sow.gather(s.props)      # 1.20.0: Mirefen's single ferns, flowers and mushrooms, as clumps
        D[s.zone] = {'props': {k: [int(c) for q in v for c in q] for k, v in sorted(s.props.items())}, 'ground': [c for q in s.runs(g) for c in q] + over, 'kinds': KINDS, 'sites': s.sites, 'soft': 1, 'calm': 1,
                     'wet': {k: [c for q in s.runs(v.astype(np.uint8)) for c in q[:3]] for k, v in s.late.items() if v.any()}, 'marks': {k: [c for q in v for c in q] for k, v in sorted(s.marks.items())}, 'lights': s.lights, 'swap': {k: [int(c) for q in v for c in q] for k, v in sorted(s.swap.items())}}
        json.dump(D, open(P, 'w'), separators=(',', ':')); print(s.zone, sum(len(v) for v in s.props.values()), 'props', {k: len(v) for k, v in s.props.items()}); print('   marks', sum(len(v) for v in s.marks.values()), 'lights', len(s.lights), 'late', {k: int(v.sum()) for k, v in s.late.items()}, 'swapped', sum(len(v) for v in s.swap.values()), 'dress.json', os.path.getsize(P) // 1024, 'KB')


PADS = {'pads0': 8, 'pads1': 8, 'pads4': 8.5, 'pads2': 6.5, 'pads6': 6, 'pads3': 5, 'pads5': 5}      # how far apart rafts of each size lie, in tiles
def thin_pads(marks, size):
    """1.18.1: the water has to show between the lily pads: of those that were laid, the ones kept lie well apart from one another."""
    kept = []
    for _, k, x, y, f in sorted((zlib.crc32(b'%s %d %d' % (k.encode(), x, y)), k, x, y, f) for k in PADS for x, y, f in marks.get(k, [])):
        a, b = size[k]; c = ((x + a / 2) / 16, (y + b / 2) / 16)
        if all(math.hypot(c[0] - q[0], (c[1] - q[1]) * 1.25) >= (PADS[k] + q[2]) / 2 for q in kept): kept.append((*c, PADS[k], (k, x, y, f)))
    for k in PADS: marks[k] = sorted(q[3][1:] for q in kept if q[3][0] == k)
    return len(kept)


def fen():
    s = Land('swamp', 280, ('swamp', 'meadow', 'forest')); own = s.own & (s.d_sea > 3)
    TIM = ((844, 276), (559, 243), (606, 68), (788, 94), (419, 91), (790, 394)); OUT = ((641, 403), (818, 72), (577, 308), (515, 168), (419, 108), (780, 166), (473, 372), (683, 231), (637, 143)); CROP = ((407, 108), (895, 273), (660, 369), (762, 248), (813, 81), (447, 369)); work = np.zeros((H, W), bool)
    for L, a, b in ((TIM, 11, 8), (OUT, 7, 5), (CROP, 8, 6)):
        for x, y in L: work |= np.hypot((s.X - x) / a, (s.Y - y) / b) < 1
    # ---- the lie of the water. High along the roads and round whatever stands there; low by the old lakes and in the hollows named here
    e = s.noise(36, 1) * .46 + s.noise(17, 2) * .34 + s.noise(8, 3) * .20
    for x, y, rx, ry, d in ((512, 372, 30, 15, .34), (560, 338, 22, 12, .30), (596, 270, 15, 16, .26), (676, 262, 17, 10, .28), (742, 214, 20, 14, .26), (772, 142, 18, 15, .34), (806, 92, 20, 18, .30), (848, 28, 24, 16, .30), (448, 414, 26, 12, .30), (610, 210, 16, 14, .20), (560, 88, 26, 12, .24), (470, 126, 22, 12, .24), (858, 262, 22, 10, .28),
                            (720, 322, 26, 14, .28), (640, 350, 22, 12, .24), (690, 60, 24, 14, .24), (520, 40, 26, 14, .24), (400, 236, 20, 12, .2), (886, 330, 20, 16, .24), (740, 400, 26, 12, .26), (600, 414, 30, 11, .26), (386, 366, 18, 14, .22), (906, 150, 20, 16, .24)): e -= d * np.clip(1.25 - np.hypot((s.X - x) / rx, (s.Y - y) / ry), 0, 1)
    e -= .16 * np.exp(-(s.d_lake / 6) ** 2); e += .62 * np.exp(-(s.d_road / 2.7) ** 2) + .70 * np.exp(-(s.d_keep / 5.) ** 2) + .8 * np.exp(-(s.d_ring / 5.) ** 2) + .55 * np.exp(-(s.d_fix / 2.4) ** 2) + .8 * np.exp(-(s.d_poi / 4.5) ** 2) + .5 * np.exp(-(s.d_sea / 6) ** 2) + .5 * np.exp(-(s.d_rock / 3) ** 2)
    # sloughs: narrow water that finds its way under the road, which crosses it on boards
    slough = np.zeros((H, W), bool)
    for i, (p, w) in enumerate((([(498, 352), (512, 366), (520, 380), (530, 396)], 2.0), ([(586, 288), (604, 302), (612, 322)], 1.8), ([(742, 196), (752, 184), (768, 172), (786, 168)], 2.0), ([(780, 118), (796, 112), (818, 110)], 2.0), ([(816, 60), (832, 56), (850, 62)], 1.8), ([(604, 176), (620, 178), (636, 172)], 1.6), ([(512, 84), (516, 96), (512, 112)], 1.6), ([(430, 86), (432, 100), (428, 116)], 1.5),
                                   ([(794, 252), (802, 264), (800, 278)], 1.8), ([(866, 250), (870, 264), (866, 280)], 1.6), ([(724, 314), (732, 328), (728, 342)], 1.6), ([(648, 318), (660, 322), (672, 330)], 1.4))): slough |= s.line(p, w, k=40 + i, wind=1.4)
    inn = (s.Y > 9 + 16 * s.noise(17, 60) * s.noise(41, 62)) & (s.Y < H - 14 - 22 * s.noise(17, 61) * s.noise(41, 63)); dry_ = (s.d_keep > 3.4) & (s.d_ring > 3.6) & (s.d_poi > 3.2) & (s.d_sc > 1.0) & (s.d_fix > 1.6) & inn; ok = s.free0 & own & (s.d_road > 1.0) & dry_ & ~work; q = s.rank(e, own & s.free0); wet = ok & (q < .205) & (s.d_road > 2.0); slough &= dry_ & ~work; cross = s.short(slough & s.road & s.is_('path')); slough &= ~s.road | cross; slough &= (s.d_road > 1.6) | (s.dist(cross) < 3.2); slough &= own; wet |= slough & s.free0
    for sc in s.scenes:                                                     # and the pools the scenes and landmarks are drawn with
        for w in sc.get('pool', []): wet |= (np.hypot((s.X - sc['x'] - w[0]) / w[2], (s.Y - sc['y'] - w[1]) / w[3]) + (s.noise(5, 77) - .5) * .4 < 1) & s.free0 & (s.d_road > 1.0)
    pool = wet & s.sc
    k3 = np.ones((3, 3), np.uint8); wet = cv2.morphologyEx(cv2.morphologyEx(wet.astype(np.uint8), cv2.MORPH_CLOSE, k3), cv2.MORPH_OPEN, k3).astype(bool) & ok | (slough & s.free0); n, lab, st, _c = cv2.connectedComponentsWithStats(wet.astype(np.uint8), connectivity=4)
    for i in range(1, n):
        if st[i, 4] < 15: wet[lab == i] = False
    wet |= pool; wet = s.join(wet); cross &= s.dist(wet) < 4.5; s.late['water'] = wet | cross; s.cross = cross; s.water = wet | s.lake; s.d_wet = s.dist(s.water); shore = s.dist(~s.water); s.shore = shore; dry = own & s.free0 & ~s.water
    # ---- the ground: mud where the water has been, peat under the trees, moss on what stays dry
    t = s.rank(s.noise(31, 10) * .58 + s.noise(13, 11) * .42, own); grove = dry & (t > .57) & (s.d_road > 2.6) & (s.d_keep > 3); mud = dry & ((s.d_wet < .9 + 4.4 * s.noise(10, 12) ** 1.5) | (q < .235)) | (s.own & s.water); peat = dry & ~mud & cv2.erode(grove.astype(np.uint8), k3).astype(bool) & (s.noise(6, 13) > .22)
    peat |= dry & ~mud & (s.noise(16, 14) > .80) & (s.d_road > 1.4); rim_ = (s.Y > 5 + 7 * s.noise(9, 64)) & (s.Y < H - 9 - 9 * s.noise(9, 65)); peat &= rim_; mud &= rim_ | s.water; s.ground[peat] = KINDS.index('fen_peat'); s.ground[mud] = KINDS.index('fen_mud')
    for sc in s.scenes: s.lay_scene(sc)
    s.up = s.north(s.road, 2); s.upf = s.north(s.fix | s.poi, 1); s.ups = s.north(s.core(), 3)
    room = lambda x, y, h: s.up[y, x] > h / 16 - .4 and s.upf[y, x] > h / 16 - 2.4 and s.ups[y, x] > h / 16 - .2      # nothing tall may stand where it would hide the road, something worth finding or a scene
    # ---- places to gather, where they always were
    for i, (x, y) in enumerate(TIM): s.timber(x, y, ('tree_cypress0', 'tree_oldwillow0', 'tree_cypress0'), 'swamp stand %d' % (i + 1), 'fen_peat')
    for x, y in OUT: s.outcrop(x, y, 'rock_fen')
    for x, y in CROP: s.crop(x, y, 'mushrooms', 'fen_peat')
    # ---- trees. By the water and in it mangroves and cypress; drowned wood out in the pools; willows on the dry side; open moss between the stands
    drown = s.noise(24, 15); w_ = s.water & s.free0
    for x, y in s.poisson(w_ & (shore > .8) & (shore < 5) & (drown > .60) & (s.d_road > 2.2), 2.2, 20):
        z = s.r.random(); id_ = 'tree_silver0' if z < .72 else 'tree_cypress0'
        if room(x, y, 92): s.put(id_, x, y, 1, wet=True)
    for x, y in s.poisson((w_ & (shore < 1.8) | dry & (s.d_wet < 2.2)) & (s.noise(14, 16) > .52) & (s.d_road > 2.4), 4.0, 21):
        z = s.r.random(); id_ = 'tree_mangrove0' if z < .62 else 'tree_cypress0' if z < .92 else 'tree_silver0'
        if room(x, y, 96): s.put(id_, x, y, 1, wet=True)
    for x, y in s.poisson(grove, (2.7 + 2.6 * s.noise(9, 17)).astype(np.float32), 22):
        z = s.r.random(); by = s.d_wet[y, x]; id_ = ('tree_cypress0' if z < .52 else 'tree_mangrove0' if z < .66 else 'tree_oldwillow0' if z < .78 else 'tree_silver0' if z < .86 else 'tree_sallow0') if by < 9 else ('tree_cypress0' if z < .30 else 'tree_oldwillow0' if z < .52 else 'tree_willow0' if z < .66 else 'tree_sallow0' if z < .94 else 'tree_silver0'); h = {'tree_cypress0': 104, 'tree_oldwillow0': 100, 'tree_mangrove0': 88, 'tree_silver0': 88, 'tree_willow0': 80}.get(id_, 60)
        if not room(x, y, h): id_ = 'tree_sallow0'
        if room(x, y, 60): s.put(id_, x, y, 1)
    lone = dry & ~grove & (s.d_road > 3.4) & (s.d_wet > 1.2)
    for x, y in s.poisson(lone, 15, 23):
        id_ = s.r.choice(('tree_sallow0', 'tree_sallow0', 'tree_oldwillow0', 'tree_silver0', 'tree_cypress0'))
        if room(x, y, 100): s.put(id_, x, y, 1)
    for x, y in s.poisson(dry & (s.d_road > 2.2) & (s.d_road < 4.2) & (s.noise(20, 18) > .55), 9, 24): room(x, y, 60) and s.put('tree_sallow0', x, y, 1)      # and young ones along the way
    # ---- the reeds: beds of them where water and mud meet, tall and pale, with gaps to look through
    bed = s.noise(12, 30) * .7 + s.noise(5, 31) * .3; rim = (w_ & (shore < 2.0) | dry & (s.d_wet < 2.6)) & (s.d_road > 1.9)
    for x, y in s.poisson(rim & (bed > .52), 1.5, 32): z = s.r.random(); s.put('reeds_tall' if z < .74 else 'reeds' if z < .88 else 'reeds_rush', x, y, wet=True)
    for x, y in s.poisson(dry & (s.d_wet < 7) & (bed > .62), 2.4, 33): s.put(s.r.choice(('reeds_rush', 'reeds', 'reeds_tall')), x, y)
    # ---- what is small
    for x, y in s.clumps(dry & (s.d_wet > .8) & (s.d_wet < 5) & (s.noise(8, 34) > .50), 10, 35, 3, 11): s.put('fen_iris', x, y)
    clump = s.noise(7, 36) * .65 + s.noise(24, 45) * .35
    for x, y in s.clumps(dry & (clump > .42) & (s.d_road > 2.0) & (s.ground != KINDS.index('fen_peat')), 14, 37, 1, 7, 1.6): s.put('fen_tussock', x, y)
    for x, y in s.poisson(dry & (s.d_road > 4.0) & (s.d_fix > 3), 16, 38): room(x, y, 40) and s.put('fen_deadfall', x, y, 2)
    for x, y in s.poisson(dry & (s.d_road > 2.0), 15, 39): s.put('rock_fen', x, y, 1)
    for i, (x, y) in enumerate(s.clumps(peat & (s.d_road > 1.8), 9, 41, 2, 8)): s.put(s.r.choice(('fern', 'fern', 'fern', 'fern', 'mushrooms', 'bush_swamp')), x, y)
    for x, y in s.clumps(dry & ~grove & (s.d_road > 1.8), 19, 43, 3, 11): s.put('flower_w', x, y)
    for x, y in s.clumps(dry & ~grove & (s.d_road > 1.8), 16, 47, 2, 7): s.put('grass', x, y)
    for x, y in s.clumps(dry & ~grove & (s.d_road > 2.4), 17, 48, 1, 4, 1.7): s.put('bush_swamp', x, y)
    # ---- what the plans set down by the dozen, as what grows here now
    for i, (id_, x, y) in enumerate(s.trees0):
        z = s.r.random(); new = id_
        if id_ in ('tree_willow0', 'tree_willow1') and z < .72: new = 'tree_mangrove0' if s.d_wet[y, x] < 2.5 and z < .5 else 'tree_cypress0' if z < .40 else 'tree_sallow0' if z < .60 else 'tree_oldwillow0'
        elif id_ == 'tree_snag0' and z < .82 or id_ == 'tree_dead0': new = 'tree_silver0'
        if s.sc[y, x]: s.swap.setdefault('-', []).append((x, y))      # what the plans strewed where a scene stands now is taken away
        elif new != id_: s.swap.setdefault(new, []).append((x, y))
    # ---- marks
    calm = s.noise(11, 50)
    for x, y in s.poisson(s.water & s.free0 & (shore > .9) & (calm > .42), 4.4, 51):
        d = shore[y, x]; id_ = s.r.choice(('pads0', 'pads1', 'pads4', 'pads0', 'pads1')) if d > 2.6 else s.r.choice(('pads1', 'pads2', 'pads6')) if d > 1.6 else s.r.choice(('pads3', 'pads5', 'pads6')); a, b = s.size[id_]; s.mark(id_, x * 16 + 8 - a / 2 + s.r.randint(-6, 6), y * 16 + 8 - b / 2 + s.r.randint(-6, 6), 0)
    for x, y in s.poisson(s.water & s.free0 & (shore > 2.4), 26, 52): id_ = s.r.choice(('floatlog0', 'floatlog1')); a, b = s.size[id_]; s.mark(id_, x * 16 - a / 2, y * 16 - b / 2, 0)
    d_cross = s.dist(cross); n53 = s.noise(9, 53); s.along(lambda x, y, near: near < 3.6 and n53[y, x] > .30 and d_cross[y, x] > 2.2, 'logs')
    for x, y in s.poisson(s.road & s.is_('path') & (s.dist(~s.road) > 1.1) & (d_cross > 4) & (s.noise(15, 57) > .46), 13, 54): id_ = s.r.choice(('puddle0', 'puddle1')); a, b = s.size[id_]; s.mark(id_, x * 16 + 8 - a / 2, y * 16 + 8 - b / 2)
    for x, y in s.poisson(mud & dry & (s.d_wet > 1.6) & (s.d_road > 3), 12, 55): id_ = s.r.choice(('puddle2', 'slide0', 'slide1', 'sprawl0')); a, b = s.size[id_]; s.mark(id_, x * 16 - a / 2, y * 16 - b / 2)
    for x, y in s.poisson(dry & (s.d_wet > 5) & (s.ground == 0) & (s.d_road > 3), 14, 56): s.mark('puddle3', x * 16, y * 16)
    for id_ in ('tree_mangrove0', 'tree_oldwillow0'):
        for x, y in s.props.get(id_, []):
            if not s.water[y, x] and s.r.random() < .4: a, b = s.size['sprawl2']; s.mark('sprawl2', x * 16 + 8 - a / 2, y * 16 + 6, 0)
    thin_pads(s.marks, s.size)
    # ---- a lamp at every bend, so that nobody walks off the road in the dark
    s.lamps('fen_lamp0', 17)
    return s


def ember():
    s = Land('volcanic', 281, ('volcanic', 'barrens', 'meadow')); own = s.own & (s.d_sea > 3) & ~s.is_('meadow'); k3 = np.ones((3, 3), np.uint8); fire0 = s.lake & s.is_('lava'); s.d_lava0 = s.dist(fire0 | s.flow)
    # ---- the fire: streams that come down from the caldera and from the lava fields and go under the roads, and pools beside them
    m = np.zeros((H, W), bool)
    STREAMS = (([(531, 92), (527, 98), (519, 105), (508, 113), (498, 122), (490, 131)], 1.8), ([(800, 272), (792, 292), (772, 314), (752, 334), (736, 354), (727, 374), (722, 392), (714, 410), (706, 431)], 2.1), ([(656, 118), (647, 138), (655, 160), (657, 176), (658, 188), (661, 200), (656, 214), (655, 228), (660, 246)], 1.7),
                                 ([(484, 203), (485, 215), (477, 229), (474, 241), (474, 252), (470, 270), (452, 288), (446, 304)], 1.7), ([(862, 262), (880, 280), (886, 304), (870, 330), (874, 352)], 1.6), ([(420, 40), (428, 58), (418, 72)], 1.5), ([(836, 46), (852, 60), (846, 80)], 1.5))
    for i, (p, w) in enumerate(STREAMS): m |= s.line(p, w, k=60 + i, wind=2.2)
    for i, (x, y, a, b) in enumerate(((656, 114, 10, 6), (736, 352, 11, 7), (446, 308, 9, 6), (872, 354, 9, 6), (418, 38, 8, 5), (834, 42, 10, 6), (560, 128, 7, 4.5), (606, 296, 7, 4.5), (556, 372, 9, 6), (806, 372, 9, 6), (690, 34, 8, 5), (742, 214, 8, 5), (530, 262, 7, 5), (900, 226, 8, 6), (508, 330, 9, 6), (604, 66, 7, 5), (878, 398, 8, 5), (484, 408, 9, 5), (640, 418, 9, 4))): m |= s.ell(x, y, a, b, .34, 80 + i)
    dry_ = (s.d_keep > 3.4) & (s.d_ring > 3.6) & (s.d_poi > 3.4) & (s.d_fix > 1.6) & (s.d_rock > 2.5) & (s.d_dry > 1.0); run = np.zeros((H, W), bool)
    for i, (p, w) in enumerate(STREAMS): run |= s.line(p, w, k=60 + i, wind=2.2)
    ok = s.free0 & own & dry_; near = (s.d_road <= 1.0) & ~run; m &= ok & ~near & ((s.d_sc > 1.0) | s.wild); cross = s.short(run & s.road & s.is_('path') & dry_)
    pool = np.zeros((H, W), bool)
    for sc in s.scenes:
        for w in sc.get('pool', []): pool |= (np.hypot((s.X - sc['x'] - w[0]) / w[2], (s.Y - sc['y'] - w[1]) / w[3]) + (s.noise(5, 77) - .5) * .4 < 1) & s.free0 & (s.d_road > 1.0)
    # ---- cliffs of standing stone, their faces to the south, where the roads can see them
    rock = np.zeros((H, W), bool)
    for i, (p, w) in enumerate((([(736, 124), (752, 119), (770, 120), (780, 126)], 3.0), ([(566, 72), (584, 63), (602, 60)], 3.0), ([(512, 14), (530, 10), (548, 14)], 3.0), ([(398, 268), (414, 258), (432, 256)], 2.9), ([(800, 336), (822, 326), (846, 330)], 3.0), ([(676, 330), (694, 322), (712, 326)], 2.9), ([(868, 186), (886, 180), (904, 186)], 2.9), ([(536, 158), (524, 150), (536, 140)], 2.8),
                                    ([(652, 96), (672, 88), (690, 92)], 2.9), ([(520, 296), (536, 288), (552, 290)], 2.8), ([(448, 160), (462, 152), (470, 156)], 2.8), ([(780, 184), (766, 178), (752, 184)], 2.8), ([(600, 392), (618, 384), (634, 390)], 2.8), ([(400, 200), (408, 190), (424, 190)], 2.8), ([(820, 100), (834, 96), (840, 104)], 2.7), ([(900, 330), (888, 320), (900, 310)], 2.8))): rock |= s.line(p, w, k=120 + i, wind=1.0)
    rock &= s.free0 & own & (s.d_road > 3.4) & (s.d_keep > 5) & (s.d_ring > 6) & (s.d_poi > 4.5) & (s.d_fix > 3) & (s.d_sc > 1.5) & (s.d_rock > 24) & (s.d_lava0 > 3) & (s.Y < H - 40); rock = cv2.morphologyEx(rock.astype(np.uint8), cv2.MORPH_OPEN, np.ones((4, 5), np.uint8)).astype(bool)
    m &= s.dist(rock) > 2.2; m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, k3).astype(bool) & ok; m |= pool
    for a in (m, rock):
        n, lab, st, _c = cv2.connectedComponentsWithStats(a.astype(np.uint8), connectivity=4)
        for i in range(1, n):
            if st[i, 4] < 16: a[lab == i] = False
    s.rock |= rock; s.free0 &= ~rock; m = s.join(m); cross &= s.dist(m) < 4.5; s.late['lava'] = m | cross; s.cross = cross; d_cross = s.dist(cross); s.late['rock'] = rock; s.water = m | s.lake; s.d_fire = s.dist(m | fire0 | s.flow); s.d_wet = s.dist(s.water); s.d_rock = s.dist(s.rock); dry = own & s.free0 & ~s.water
    # ---- the ground: crust that is still hot beside the fire, a causeway where the posts stand, ash where the wind lets it fall
    a = s.rank(s.noise(44, 10, 20) * .6 + s.noise(17, 11, 9) * .4, own); ash = dry & (a > .70) & (s.d_road > 1.8 + 3.0 * s.noise(7, 15)); b = s.noise(12, 12); cause = dry & ((s.d_rock < 2 + 5 * b) | (s.rank(s.noise(19, 13), own) > .93)); hot = dry & (s.d_fire < .8 + 5.6 * s.noise(9, 14) ** 1.3)
    s.ground[ash] = KINDS.index('ashfall'); s.ground[cause] = KINDS.index('causeway'); s.ground[hot] = KINDS.index('crust'); s.ground[s.own & s.water] = KINDS.index('crust'); s.ground[s.is_('meadow') & s.own] = 0
    s.up = s.north(s.road, 2); s.upf = s.north(s.fix | s.poi, 1); s.ups = s.north(s.core(), 3); room = lambda x, y, h: s.up[y, x] > h / 16 - .4 and s.upf[y, x] > h / 16 - 2.4 and s.ups[y, x] > h / 16 - .2
    for i, (x, y) in enumerate(((905, 161), (424, 381), (746, 385), (652, 312), (449, 67), (700, 126))): s.timber(x, y, ('tree_burnt0',), 'volcanic stand %d' % (i + 1), 'ashfall')
    for x, y in ((814, 261), (620, 337), (459, 87), (759, 145), (612, 205), (909, 158), (689, 385), (518, 210), (469, 376), (536, 113), (440, 242), (777, 397)): s.outcrop(x, y, 'rock_obsidian')
    for x, y in ((674, 181), (812, 265), (476, 30), (711, 87), (765, 142), (549, 150), (653, 366)): s.crop(x, y, 'crop_yam', 'ashfall')
    # ---- heat in the ground: cones that smoke, holes that steam, pools of every color; always a few together, with sulfur round them
    warm = s.noise(30, 20)
    for i, (x, y) in enumerate(s.poisson(dry & (s.d_road > 5) & (s.d_fire > 2.2) & (s.d_keep > 6) & (s.d_rock > 3) & (s.d_sc > 3) & ((warm > .50) | (s.d_fire < 9)), 29, 21)):
        n = s.r.choice((1, 2, 2, 3)); s.r.random() < .75 and s.put('vent_cone0', x, y, 1)
        for k in range(n): t = k * 2.1 + s.r.random(); d = s.r.uniform(3.2, 6.5); s.put('vent_fume0', x + math.cos(t) * d * 1.3, y + math.sin(t) * d * .8, 1)
        for k in range(s.r.choice((1, 1, 2))): t = k * 2.1 + 1 + s.r.random(); d = s.r.uniform(1, 5); id_ = s.r.choice(('sulfur0', 'sulfur1', 'sulfur2', 'sulfur3')); w, h = s.size[id_]; X, Y = x + math.cos(t) * d * 1.3, y + math.sin(t) * d * .8; s.on(X, Y, w, h) and s.mark(id_, X * 16 - w / 2, Y * 16 - h / 2)
    for i, (x, y) in enumerate(s.poisson(dry & (s.d_road > 5) & (s.d_road < 30) & (s.d_fire > 5) & (s.d_keep > 7) & (s.d_rock > 4) & (s.d_sc > 4) & (s.d_fix > 4) & (s.noise(34, 22) > .56), 38, 23)):
        if s.put('hot_pool0', x, y, 3): [s.mark(q, x * 16 + a, y * 16 + b) for q, a, b in (('sulfur2', -70, -40), ('sulfur1', 20, 6)) if s.on(x + a / 16 + 2, y + b / 16 + 1, *s.size[q])]; [s.put('vent_fume0', x + a, y + b) for a, b in ((-5, 2), (5, -2))]
    for x, y in s.poisson(dry & (s.d_fire > 1.4) & (s.d_fire < 4.5) & (s.d_road > 2.4), 6, 24): s.put('lava_pillow0', x, y, 1)
    # ---- burned woods, black on pale ash; and where the ash has cooled, birches and fireweed
    t = s.rank(s.noise(28, 30) * .6 + s.noise(12, 31) * .4, own); grove = dry & ((t > .80) | (np.hypot((s.X - 770) / 34, (s.Y - 80) / 22) < 1)) & (s.d_road > 2.6) & (s.d_fire > 3); back = s.rank(s.noise(26, 32) * .6 + s.noise(10, 33) * .4, own); new = dry & (back > .86) & (s.d_fire > 5) & ~hot
    s.ground[(grove | new) & (s.noise(7, 34) > .24) & ~cause & ~hot & (s.d_road > 1.8 + 3.0 * s.noise(7, 15))] = KINDS.index('ashfall')
    for x, y in s.poisson(new & (s.d_road > 2.4), (2.6 + 2.4 * s.noise(8, 35)).astype(np.float32), 36):
        if room(x, y, 82): s.put('tree_ashbirch0', x, y, 1)
    for x, y in s.poisson(grove & ~new, (3.1 + 4.2 * s.noise(9, 37)).astype(np.float32), 38):      # with room to see who else is in there
        if room(x, y, 98): s.put('tree_burnt0', x, y, 1)
        elif room(x, y, 60): s.put('stump_burnt0', x, y)
    for x, y in s.poisson(dry & ~grove & ~new & (s.d_road > 3.4) & (s.d_fire > 2.4), 19, 39): room(x, y, 98) and s.put('tree_burnt0', x, y, 1)
    drift = s.noise(9, 40) * .6 + s.noise(22, 41) * .4; pale = s.ground == KINDS.index('ashfall')
    burst = s.noise(5, 42) * .6 + s.noise(15, 52) * .4
    for x, y in s.clumps(dry & ~hot & (new | pale & (drift > .62)), 11, 43, 3, 16, 1.2): s.put('fireweed', x, y)
    for x, y in s.clumps(dry & ~hot & (s.d_road < 6) & (s.d_road > 1.8) & (drift > .52), 20, 54, 2, 8, 1.2): s.put('fireweed', x, y)
    # ---- stone
    for x, y in s.poisson(cause & (s.d_road > 2.2) & (s.noise(8, 44) > .44), 3.4, 45): room(x, y, 56) and s.put('rock_columns', x, y, 1)
    for x, y in s.clumps(dry & (s.d_road > 2.2) & ~hot, 17, 46, 1, 4, 2.2): s.put('rock_cinder', x, y, 1)
    for x, y in s.poisson(dry & (s.d_road > 3), 34, 47): [s.put('rock_obsidian', x + a, y + b) for a, b in ((0, 0), (2, 1), (-1, 2))]
    tuft = s.noise(6, 48) * .6 + s.noise(19, 53) * .4
    for x, y in s.clumps(dry & ~hot & ~cause & (tuft > .40) & (s.d_road > 1.8), 11, 49, 1, 7, 1.7): s.put('ash_scrub', x, y)
    for x, y in s.poisson(grove, 7, 50): s.put('stump_burnt0', x, y)
    for x, y in s.poisson(dry & (s.d_road > 3), 44, 51): s.put(s.r.choice(('bones', 'bones', 'skull')), x, y)
    for i, (id_, x, y) in enumerate(s.trees0):
        if s.sc[y, x]: s.swap.setdefault('-', []).append((x, y))
        elif id_ == 'tree_charred0': s.swap.setdefault('tree_burnt0', []).append((x, y))
    for (x, y), id_ in sorted(s.put_.items()):
        if s.keep[y, x] if 0 <= y < H else True: continue
        if id_ == 'vent': s.swap.setdefault('vent_fume0', []).append((x, y))
        elif id_ == 'rock_ash': s.swap.setdefault('rock_cinder', []).append((x, y))
        elif id_ == 'stump': s.swap.setdefault('stump_burnt0', []).append((x, y))
    # ---- marks
    for x, y in s.poisson(dry & ~hot & ~cause & ~pale & (s.d_road > 2.6) & ((s.d_fire < 13) | (warm > .62)), 8.5, 60):
        id_ = s.r.choice(('crack0', 'crack1', 'crack2', 'crack3', 'crack4')); w, h = s.size[id_]
        if s.on(x, y, w, h) and not s.sc[y, x]: s.mark(id_, x * 16 - w / 2, y * 16 - h / 2); s.lights.append([int(x * 16), int(y * 16), 'heat', .9])
    edge = cause & (s.dist(~cause) < 1.6)
    for x, y in s.poisson(dry & ~cause & ~hot & (s.dist(cause) < 3) & (s.d_road > 2), 4.2, 61): id_ = s.r.choice(('posts0', 'posts1', 'posts2', 'posts3', 'posts3')); w, h = s.size[id_]; s.on(x, y, w, h) and s.mark(id_, x * 16 - w / 2, y * 16 - h / 2)
    for x, y in s.poisson(pale & dry & (s.d_road > 1.6), 9, 62): id_ = s.r.choice(('dune0', 'dune1', 'dune2', 'dune0', 'scorch0' if grove[y, x] else 'dune2', 'scorch1')); w, h = s.size[id_]; s.on(x, y, w, h) and s.mark(id_, x * 16 - w / 2, y * 16 - h / 2)
    for x, y in s.poisson(dry & (s.d_road > 1.6) & ~hot, 17, 63): id_ = s.r.choice(('glass0', 'glass1')); w, h = s.size[id_]; s.mark(id_, x * 16 - w / 2, y * 16 - h / 2)
    s.lamps('ember_lamp0', 19); return s


# ==================================================================== the pictures
def sheet():
    """Everything that has several looks, on a sheet of its own: assets/world/lands280.png, with the entries in props.json ("sheet")."""
    from PIL import Image
    import art280_land_trees as T, art280_land_bits as B
    PJ = os.path.join(R, 'data/props.json'); P = json.load(open(PJ)); W_ = 1024; x = y = rh = 0; im = Image.new('RGBA', (W_, 2048)); n = 0; all_ = [(k, v[0], v[1], {}) for k, v in T.KINDS.items()] + [(k, v[0], v[1], v[3]) for k, v in B.BITS.items()]; pics = {k: [f() for f in fs] for k, fs, _, _ in all_}
    for k in [k for k, m in P.items() if m.get('sheet') == 'world/lands280']: del P[k]
    for k, fs, (solid, harvest, hp, sway), more in sorted(all_, key=lambda q: (-pics[q[0]][0].h, q[0])):
        at = []
        for p in pics[k]:
            if x + p.w > W_: x = 0; y += rh + 1; rh = 0
            im.paste(Image.fromarray(p.a), (x, y)); at.append([x, y]); x += p.w + 1; rh = max(rh, p.h); n += 1
        P[k] = {'x': at[0][0], 'y': at[0][1], 'w': pics[k][0].w, 'h': pics[k][0].h, 'solid': solid, 'harvest': harvest, 'hp': hp, 'sway': sway, 'glow': False, 'foot': None, 'looks': at, 'sheet': 'world/lands280', **more}
    im.crop((0, 0, W_, y + rh + 1)).save(os.path.join(R, 'assets/world/lands280.png')); json.dump(P, open(PJ, 'w')); print(len(all_), 'kinds,', n, 'looks,', y + rh + 1, 'rows'); B.install_marks()


BAND = (8570, 9170)                 # my rows of props.png
def feet(a, depth):
    """Which tiles a picture stands on: those its lowest rows cover, a row of tiles for each 16 pixels of depth. Counted from the tile under its middle."""
    h, w = a.shape; out = []
    for r in range(depth):
        y0, y1 = max(0, h - 15 - 16 * r), min(h - 1, h + 1 - 16 * r)
        for k in range(-(w // 32) - 1, w // 32 + 2):
            x0, x1 = max(0, int(w / 2 + 16 * k - 8)), min(w, int(w / 2 + 16 * k + 8))
            if x1 - x0 > 5 and a[y0:y1, x0:x1].mean() * (x1 - x0) / 16 > .42: out.append([k, -r])
    return out or [[0, 0]]
def pieces():
    """The landmarks, the lamps and what stands in the scenes. What moves, and the landmarks, lie on a sheet of their own (assets/world/landmarks280.png,
    the pictures of a moving one side by side); the rest in my band of props.png."""
    from PIL import Image
    import art280_landmarks as M, art280_land_scenes as C
    PJ = os.path.join(R, 'data/props.json'); PP = os.path.join(R, 'assets/world/props.png'); P = json.load(open(PJ)); big = []; small = []; seen = {}
    for k in [k for k, m in P.items() if m.get('sheet') == 'world/landmarks280' or m.get('from') == 'lands280']: del P[k]
    for k, (fs, depth, more) in list(M.MARKS.items()) + list(M.LAMPS.items()):
        got = [f() for f in fs]; im, info = got[0]; w, h = im.size; e = dict(more); at = lambda q, z: [int(q[0] - w // 2), int(h - 2 - q[1]), z]; seen[k] = {n: (at(v, 0)[:2] if isinstance(v, tuple) else [at(q, 0)[:2] for q in v]) for n, v in info.items()}
        z = e.pop('k', 1.); lits = e.pop('lits', [])
        if e.pop('eyes', False): e['lit'] = at(info['eyes'][0], z); lits = [at(info['eyes'][1], z)]
        elif 'glow' in info and 'light' in e: e['lit'] = at(info['glow'], z)
        for n in ('win', 'pool', 'top'):
            if n in e: lits = lits + [at(info[n], e.pop(n))]
        if lits: e['lits'] = lits
        if k in M.LAMPS: e['lit_of'] = [[int(g[1]['glow'][0] - w // 2), int(h - 2 - g[1]['glow'][1]), z] for g in got]
        legs = e.pop('legs', None) or (feet(np.array(im)[..., 3] > 0, depth) if depth else [])
        (big if k in M.MARKS else small).append((k, [g[0] for g in got], legs, e))
    for k, (fs, solid, more) in C.PIECES.items():
        got = [f() for f in fs]; e = dict(more); d = e.pop('foot', [1, 1])[1]; legs = e.pop('legs', None)
        if legs is None: legs = feet(np.array(got[0])[..., 3] > 0, d) if solid else []
        (big if 'anim' in e else small).append((k, got, legs, e))
    def lay(L, im, W_, y, room, sheet):
        x = rh = 0; y0 = y
        for k, got, legs, e in sorted(L, key=lambda q: (-q[1][0].height, q[0])):
            w, h = got[0].size; assert all(g.size == (w, h) for g in got), k; run = 'anim' in e; at = []; need = (w + 1) * len(got) if run else w
            if x + need > W_: x = 0; y += rh + 1; rh = 0
            for g in got:
                if not run and x + w > W_: x = 0; y += rh + 1; rh = 0
                assert y + h <= y0 + room, 'no room left for ' + k
                im.paste(g, (x, y)); at.append([x, y]); x += w + 1; rh = max(rh, h)
            P[k] = {'x': at[0][0], 'y': at[0][1], 'w': w, 'h': h, 'solid': 0, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': None, 'legs': legs, 'still': True, **({'looks': at} if len(got) > 1 and not run else {}), **({'sheet': sheet} if sheet else {'sheet': 'world/props', 'from': 'lands280'}), **e}
        return y + rh + 1
    im = Image.new('RGBA', (1400, 2400)); n = lay(big, im, 1400, 0, 2400, 'world/landmarks280'); im.crop((0, 0, 1400, n)).save(os.path.join(R, 'assets/world/landmarks280.png')); print(len(big), 'on landmarks280.png,', n, 'rows')
    im = Image.open(PP).convert('RGBA')
    if im.height < BAND[1]: q = Image.new('RGBA', (im.width, BAND[1])); q.paste(im, (0, 0)); im = q
    im.paste((0, 0, 0, 0), (0, BAND[0], im.width, BAND[1])); n = lay(small, im, im.width, BAND[0], BAND[1] - BAND[0], ''); im.save(PP); json.dump(P, open(PJ, 'w')); print(len(small), 'in the band of props.png, to row', n, 'of', BAND[1])
    return seen


def chart(s, path, x0=290, x1=990, k=2):
    """The whole zone as laid out."""
    col = {'fen_mud': (92, 82, 92), 'fen_peat': (74, 52, 38), 'fen_moss': (96, 124, 58), '': (96, 124, 58) if s.zone == 'swamp' else (66, 62, 78), 'basalt': (66, 62, 78), 'causeway': (92, 96, 116), 'crust': (120, 48, 34), 'ashfall': (150, 144, 150), 'cinder': (170, 170, 176), 'black_flags': (90, 90, 100), 'soil': (110, 74, 48), 'path': (176, 160, 110), 'meadow': (110, 150, 70)}
    im = np.zeros((H, W, 3), np.uint8); im[:] = (34, 64, 96)
    for i, n in enumerate(KINDS): im[(s.ground == i) & s.own] = col[n]
    im[s.is_('sand')] = (196, 182, 130); im[s.keep] = (150, 110, 80); im[s.ring] = (170, 90, 60); im[s.road] = (214, 196, 150); im[s.rock] = (40, 36, 44); im[s.lake] = (30, 66, 74); im[s.lake & s.is_('lava')] = (240, 110, 30); im[s.flow] = (240, 110, 30)
    for n, m in s.late.items(): im[m & ~s.road] = {'water': (22, 46, 54), 'lava': (255, 130, 30), 'rock': (28, 26, 34)}[n]; im[m & s.road] = (160, 100, 60)
    im = cv2.resize(im[:, x0:x1], None, fx=k, fy=k, interpolation=0)
    for id_, L in s.props.items():
        c = (20, 70, 30) if id_ in ('tree_cypress0', 'tree_mangrove0', 'tree_oldwillow0', 'tree_willow0', 'tree_willow1') else (220, 214, 200) if id_ in ('tree_silver0', 'tree_ashbirch0') else (150, 190, 70) if id_ == 'tree_sallow0' else (16, 14, 20) if id_ == 'tree_burnt0' else (214, 190, 90) if 'reeds' in id_ else (170, 90, 200) if id_ in ('fen_iris',) else (240, 90, 160) if id_ == 'fireweed' else (150, 150, 160) if 'rock' in id_ else (255, 220, 120) if 'vent' in id_ or 'lamp' in id_ else None
        if c is None: continue
        for x, y in L: cv2.circle(im, ((x - x0) * k, y * k), 2 if id_.startswith('tree_') else 1, c, -1)
    for q in s.scenes: cv2.circle(im, ((q['x'] - x0) * k, q['y'] * k), 5, (255, 60, 60), 1); cv2.putText(im, q['name'][:24], ((q['x'] - x0) * k + 7, q['y'] * k + 4), 0, .38, (0, 0, 0), 2); cv2.putText(im, q['name'][:24], ((q['x'] - x0) * k + 7, q['y'] * k + 4), 0, .38, (255, 255, 255), 1)
    for p in s.m['pois']:
        if p[0] in ('sight', 'station', 'outpost', 'cave', 'rare') and p[1] and 0 <= p[3] < H: cv2.circle(im, ((p[2] - x0) * k, p[3] * k), 2, (255, 255, 0), -1); cv2.putText(im, p[1][:18], ((p[2] - x0) * k + 4, p[3] * k - 3), 0, .3, (255, 255, 160), 1)
    cv2.imwrite(path, im[..., ::-1])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['pads']:
        P = os.path.join(R, 'data/dress.json'); D = json.load(open(P)); M = D['swamp']['marks']; T = {k: [tuple(v[i:i + 3]) for i in range(0, len(v), 3)] for k, v in M.items()}; n = sum(len(T[k]) for k in PADS)
        print(n, 'rafts,', thin_pads(T, {k: v[2:4] for k, v in json.load(open(os.path.join(R, 'data/marks280.json'))).items()}), 'kept'); D['swamp']['marks'] = {k: [c for q in v for c in q] for k, v in sorted(T.items())}; json.dump(D, open(P, 'w'), separators=(',', ':')); sys.exit()
    if not a or a[0] == 'props':
        sheet(); seen = pieces()
        if 'say' in a: [print('  ', k, v) for k, v in seen.items()]
    if not a or a[0] == 'dress':
        for nm, f in (('swamp', fen), ('volcanic', ember)):
            if len(a) > 1 and nm not in a[1:]: continue
            s = f(); s.save(); os.makedirs('/tmp/lands', exist_ok=True); chart(s, '/tmp/lands/plan_%s.png' % nm)
