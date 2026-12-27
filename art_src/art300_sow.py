"""1.20.0: how the small plants stand: in patches, with open ground between them. Three things the other tools call:
    strip(P)          takes the single tufts and flowers out of a zone's dressing (zone_dress.py, as it saves: art283_strew.py sows clumps in their place)
    gather(P)         Mirefen's, laid by art280_lands.py: the single ones become fewer clumps where most of them stood together
    sow(z, want)      sows the clumps of art300_clumps.py over a zone's free ground (a Land of art283_strew.py) until it holds as much to pick as it used to
    python3 art300_sow.py       does the first two to data/dress.json as it is now (once is enough, twice does no harm)
A clump is two and a half tiles wide and most of two high. Clumps of a patch stand every second tile in rows one behind another, like bricks."""
import json, math, os, random, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SMALL = ('grass', 'fern', 'drygrass', 'flower_w', 'flower_y', 'flower_r', 'flower_b', 'seagrass', 'shell', 'bones', 'skull', 'frostgrass', 'grass_russet', 'flower_glow', 'mushrooms', 'glowshrooms')
def strip(P): return {k: v for k, v in P.items() if k.rstrip('!') not in SMALL}
MIRE = {'fern': ('clump_swamp_fern', .42), 'flower_w': ('clump_swamp_white', .27), 'mushrooms': ('clump_swamp_cap', .36), 'grass': (None, 0), 'seagrass': (None, 0), 'shell': (None, 0)}
def gather(P, crops=()):
    """The single plants of each sort, as clumps: none nearer another than a clump is wide, none on its own, and whole groups left out until as many are left as there should be."""
    out = {k: v for k, v in P.items() if k.rstrip('!') not in MIRE}
    for k, (to, part) in MIRE.items():
        L = [tuple(q) for q in P.get(k, [])]
        if not L or to is None: continue
        r = random.Random(len(L)); near = lambda a, b, dx, dy: ((a[0] - b[0]) / dx) ** 2 + ((a[1] - b[1]) / dy) ** 2 < 1; cell = {}; kept = []
        for q in L:
            c = (q[0] // 4, q[1] // 4)
            if any(near(q, o, 2.3, 1.25) for a in (-1, 0, 1) for b in (-1, 0, 1) for o in cell.get((c[0] + a, c[1] + b), ())): continue
            cell.setdefault(c, []).append(q); kept.append(q)
        left = set(kept); groups = []
        while left:
            todo = [left.pop()]; G = []
            while todo:
                q = todo.pop(); G.append(q); c = (q[0] // 4, q[1] // 4)
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        for o in cell.get((c[0] + a, c[1] + b), ()):
                            if o in left and near(q, o, 4.2, 3.0): left.discard(o); todo.append(o)
            groups.append(sorted(G))
        groups.sort(); r.shuffle(groups); groups.sort(key=lambda G: len(G) < 2); want = int(len(L) * part); got = []
        for G in groups:
            if len(got) < want: got += G
        out[to] = [list(q) for q in got] + [list(q) for q in P.get(to, [])]; print('   %-10s %5d -> %4d clumps' % (k, len(L), len(got)))
    return out

# ---------------------------------------------------------------- what grows where: near what, and how much of each (names of art300_clumps.GROW)
GROWS = {
    'meadow': dict(open='grass:4 daisy:2 gold:2 poppy:1.6 corn:1.3', wood='grass:3 corn:1.6 daisy:1 fern@forest:1.6', wet='grass:3 corn:1.5 gold:1', road='daisy:2 poppy:2 gold:1.6 grass:2'),
    'forest': dict(open='fern:3 bell:2.4 anemone:2', wood='fern:4 cap:2.0 bell:1.5 glowcap@fungal:1.9', wet='fern:3 anemone:1.5', road='bell:2 anemone:2 fern:2'),
    'autumn': dict(open='grass:4 aster:1.8 gold:1.8', wood='heap:4 grass:2 cap@forest:.35', wet='grass:3 aster:1', road='heap:2 aster:1.5 gold:1.5 grass:2'),
    'coast': dict(open='grass:4 pink:2 gold:1.8', wood='grass:4 pink:1', wet='grass:4 pink:1.4', road='pink:2 gold:2 grass:2'),
    'fungal': dict(open='fern:2.4 glow:2 lamp:2 glowcap:1.6', wood='fern:3 glowcap:2.8 cap@forest:1.5 glow:1', wet='fern:3 glow:1.6', road='glow:2 lamp:2 fern:1.5'),
    'steppe': dict(open='grass:6 gold:1.8 yarrow:1.5', wood='grass:5 yarrow:1', wet='grass:4 gold:1', road='gold:1.8 yarrow:1.5 grass:3'),
    'desert': dict(open='grass:5 cactus:1.7 gold:1.3', wood='grass:4 gold:1.4', wet='grass:4 gold:1.5', road='grass:3 gold:1.5 cactus:1'),
    'barrens': dict(open='grass:4 thorn:2 star:1.4', wood='grass:3 thorn:2', wet='grass:4 star:1.5', road='grass:3 star:1.6 thorn:1'),
    'crystal': dict(open='grass:2.4 glow:2.4 pink:2', wood='glow:2 glowcap:2.2 grass:2 pink:1', wet='glow:2 grass:2', road='pink:2 glow:2 grass:1.5'),
    'swamp': dict(open='fern:3 white:2', wood='fern:3 cap:1', wet='fern:3 white:2', road='white:2 fern:2'),
    'tundra': dict(open='grass:5 drop:1.6 blue:1.3', wood='grass:5 drop:1', wet='grass:4 blue:1', road='drop:1.6 blue:1.6 grass:3')}
def table(s, where): return [(('clump_%s_%s' % (n.split('@')[1], n.split('@')[0]) if '@' in n else 'clump_%s_%s' % (s, n)), float(w)) for n, w in (q.split(':') for q in GROWS[s][where].split())]
def pick(r, L):
    t = r.uniform(0, sum(w for _, w in L))
    for a, w in L:
        t -= w
        if t <= 0: return a
    return L[-1][0]
def fits(z, x, y, s, road=1.6):
    """Whether a clump may stand on a tile: open ground of its own kind, nothing solid on it or right behind the middle of it."""
    return 12 <= x < z.w - 12 and 5 <= y < z.h - 5 and not z.no[y, x] and not z.block[y, x] and not z.plant[y, x] and not z.sown[y, x] and z.set_(x, y) == s and z.d_road[y, x] > road and not (z.sown[y, x - 1] or z.sown[y, x + 1])
def patch(z, x, y, s, n, sort=None, where='open', under=True):
    """One patch: n clumps of a sort standing together as bricks lie, one or two of another at its edge, on deeper grass where there is grass."""
    r = z.r; sort = sort or pick(r, table(s, where)); a = r.uniform(-.35, .35); st = r.uniform(1.0, 1.7); od = r.random() < .5; at = []; x, y = int(x), int(y)
    for j in range(-5, 6):
        for i in range(-7, 8):
            X, Y = x + i * 2 + ((j + od) % 2), y + j; u, v = (X - x) + j * a, j * 1.7 * st; at.append((math.hypot(u, v) + r.uniform(0, 1.9), X, Y))
    at.sort(); got = []
    for d, X, Y in at:
        if len(got) >= n or d > 3.2 + n * .95: break
        if fits(z, X, Y, s): got.append((X, Y)); z.sown[Y, X] = True
    if len(got) < min(2, n) and not (n == 1 and got):
        for X, Y in got: z.sown[Y, X] = False
        return 0
    kind = sort.split('_'); green = '_'.join(kind[:2] + ['fern' if kind[1] in ('forest', 'fungal', 'swamp') else 'grass']); flower = kind[2] not in ('grass', 'fern', 'cap', 'glowcap', 'heap', 'thorn', 'cactus')
    guest = pick(r, [q for q in table(s, where) if z.picks[q[0]][0] == 'fiber']) if len(got) > 3 and r.random() < .5 else sort
    for i, (X, Y) in enumerate(got):                                      # (flowers stand among their own zone's grass; other sorts have a guest or two at the edge)
        k = green if flower and len(got) > 2 and i % 3 == 2 else guest if not flower and guest != sort and i >= len(got) - (2 if len(got) > 5 else 1) else sort; z.props.setdefault(k, []).extend([X, Y])
    if under and len(got) > 2:
        cx = sum(q[0] for q in got) / len(got); cy = sum(q[1] for q in got) / len(got); z.mark('lush', cx + .5, cy + .3, s, over=.35)
    z.n['clump'] = z.n.get('clump', 0) + len(got); z.n['patch'] = z.n.get('patch', 0) + 1; return len(got)
def yields(z):
    """What the clumps of a zone give in all: fiber, mushrooms, glowcaps."""
    P = z.picks; out = {'fiber': 0, 'mushroom': 0, 'glowcap': 0}
    for k, v in z.props.items():
        if k.startswith('clump_'): out[P[k][0]] += P[k][1] * (len(v) // 2)
    return out
def sow(z, want, most):
    """Patches where things would grow: along the edge of the trees, by water, by the roads, against a rock, and out in the open, well apart. want: what the clumps
    should give in all; most: no more clumps than this."""
    r = z.r; rs = np.random.RandomState(sum(map(ord, z.name)) + 11); solid = z.hard & ~z.no; dens = cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 5); wood = dens > .055; d_solid = cv2.distanceTransform((~z.hard).astype(np.uint8), cv2.DIST_L2, 5); d_wet = cv2.distanceTransform((~z.wet).astype(np.uint8), cv2.DIST_L2, 5)
    free = (~z.no) & (~z.block); taken = z.under | z.sown
    for k, v in z.props.items():
        if k.startswith('wild_'):
            for i in range(0, len(v), 2): taken[v[i + 1], v[i]] = True
    d_taken = cv2.distanceTransform((~taken).astype(np.uint8), cv2.DIST_L2, 5); spots = []; ys, xs = np.where(free)
    for i in rs.permutation(len(ys))[:60000]:
        x, y = int(xs[i]), int(ys[i])
        if z.d_road[y, x] < 2.4: continue
        in_wood = wood[y, x]; near_wood = 2 < d_solid[y, x] < 5.5 and dens[y, x] > .02
        where = 'wet' if d_wet[y, x] < 6 else 'road' if z.d_road[y, x] < 6 else 'wood' if in_wood or near_wood else 'open'; score = {'wet': 1.3, 'road': 1.15, 'wood': 1.35 if near_wood and not in_wood else .95, 'open': .95}[where] * (.55 + .9 * z.rich[y, x]) * r.uniform(.6, 1.4)
        if d_taken[y, x] < 4.5: score *= .25                               # not on top of what is already set out there
        spots.append((score, x, y, where, in_wood))
    spots.sort(reverse=True); cell = {}; total = 0; have = yields(z); GX, GY = 13., 8.5; far = {'wood': .72}
    def crowd(x, y, k):
        c = (int(x // GX), int(y // GY)); return any(((a - x) / (GX * k)) ** 2 + ((b - y) / (GY * k)) ** 2 < 1 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cell.get((c[0] + i, c[1] + j), ()))
    clumps = sum(len(v) // 2 for k, v in z.props.items() if k.startswith('clump_'))
    for tight in (1., .8):                                                # and once more, a little closer together, if that was not enough
        for score, x, y, where, in_wood in spots:
            if clumps >= most: break
            short = {k for k in want if have[k] < want[k]}
            if not short: break
            s = z.set_(x, y)
            if s is None or crowd(x, y, tight * (.72 if in_wood else 1.)): continue
            L = [(n, w) for n, w in table(s, where) if z.picks[n][0] in short]
            if not L: continue
            rm = d_solid[y, x]; n = r.choice((1, 2, 2, 3)) if in_wood or rm < 2.6 else r.choice((3, 4, 4, 5, 6, 7)) if rm < 6 else r.choice((3, 4, 5, 6, 7, 9, 12)); sort = pick(r, L)
            if z.picks[sort][0] != 'fiber': n = min(n, r.choice((1, 2, 2, 3)))
            got = patch(z, x, y, s, n, sort, where)
            if got: clumps += got; cell.setdefault((int(x // GX), int(y // GY)), []).append((x, y)); have = yields(z)
    return have
LOOSE = {'bush_dry': .58, 'bush_sea': .66, 'driftwood': .5, 'bush_frost': .7}
def thin(P, name):
    """Bushes and driftwood stood as evenly as the tufts did: fewer, and in some places many and in others none."""
    for k in list(P):
        f = LOOSE.get(k.rstrip('!'))
        if f is None or len(P[k]) < 60: continue
        rs = np.random.RandomState(sum(map(ord, name + k))); W_, H_ = 1400, 560; n = cv2.resize(rs.rand(H_ // 13 + 3, W_ // 17 + 3).astype(np.float32), (W_, H_), interpolation=cv2.INTER_CUBIC) + .35 * cv2.resize(rs.rand(H_ // 5 + 3, W_ // 6 + 3).astype(np.float32), (W_, H_), interpolation=cv2.INTER_CUBIC)
        v = np.array([n[min(H_ - 1, max(0, q[1])), min(W_ - 1, max(0, q[0]))] for q in P[k]]); lim = np.quantile(v, 1 - f); was = len(P[k]); P[k] = [q for q, a in zip(P[k], v) if a >= lim]; print('   %-11s %5d -> %4d' % (k, was, len(P[k])))
    return P
CROPS = {'crop_barley': .70, 'crop_chili': .70, 'crop_yam': .74, 'crop_starfruit': .74, 'crop_wheat': 1, 'crop_coconut': 1}
def tighten(P, sites):
    """A patch of something to eat, its plants closer together: it was two dozen of them over half a screen."""
    taken = {tuple(q) for k, L in P.items() if not k.startswith('furrow') for q in L}
    for k, f in CROPS.items():
        if f == 1 or k not in P: continue
        S = [(int(s['x']), int(s['y'])) for s in sites if s.get('kind') == 'crop' and s.get('id') == k]; out = []
        for q in P[k]:
            c = min(S, key=lambda s: (s[0] - q[0]) ** 2 + (s[1] - q[1]) ** 2, default=None)
            if c is None or abs(c[0] - q[0]) > 10 or abs(c[1] - q[1]) > 8: out.append(list(q)); continue
            x, y = c[0] + (q[0] - c[0]) * f, c[1] + (q[1] - c[1]) * f; taken.discard(tuple(q)); best = min(((abs(X - x) + abs(Y - y) * 1.3, X, Y) for X in range(int(x) - 2, int(x) + 4) for Y in range(int(y) - 2, int(y) + 4) if (X, Y) not in taken), default=(0, *q)); out.append([best[1], best[2]]); taken.add((best[1], best[2]))
        P[k] = out
    return P
if __name__ == '__main__':
    f = os.path.join(R, 'data/dress.json'); D = json.load(open(f))
    for b, v in D.items():
        P = {k: [L[i:i + 2] for i in range(0, len(L), 2)] for k, L in v['props'].items()}; n = sum(map(len, P.values())); Q = gather(P) if b == 'swamp' else P if b == 'volcanic' else strip(P); Q = Q if v.get('calm') else thin(tighten(Q, v['sites']), b); v['calm'] = 1; v['props'] = {k: [c for q in L for c in q] for k, L in sorted(Q.items())}; print('%-9s %6d things -> %6d' % (b, n, sum(map(len, Q.values()))))
    json.dump(D, open(f, 'w'), separators=(',', ':')); print(os.path.getsize(f) // 1024, 'KB')
