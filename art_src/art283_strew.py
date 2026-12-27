"""1.18.0: sets out the open country: walks over every zone's free ground and puts down small groups of what art283_country.py paints, chosen by the ground
they would stand on and by how much room there is: a crag with stones round it, a field of long grass with flowers standing in it, a line of dunes, a fallen
giant in a thicket, ferns between trees. Nothing goes on a road, on water, on a boss's ring, in a village, a landing or one of the small places (Scenes).
    godot --path . -- --peek --only=open280      first: writes what is free to /tmp/open_<zone>.bin and .json (with data/strew.json moved away, or it counts itself)
    python3 art283_strew.py [zones]              writes data/strew.json (src/country.gd lays it); a chart of each to /tmp/country/<zone>.png
Rerun both after changing the roads, the scenes, the dressing or the villages.
1.20.0: calmer. Fewer places, each of them closer together, and open ground between; the small plants are sown here too, in patches (art300_sow.py). The
crags, stones, thickets and fallen trees stay where they stand (big283.json keeps them): --anew sets them out from the start."""
import json, math, os, random, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); J = lambda f: json.load(open(os.path.join(R, f)))
ORDER = ['meadow', 'forest', 'autumn', 'coast', 'fungal', 'steppe', 'desert', 'barrens', 'crystal', 'tundra']
SET = {'meadow': 'meadow', 'forest': 'forest', 'autumn': 'autumn', 'sand': 'coast', 'fungal': 'fungal', 'steppe': 'steppe', 'desert': 'desert', 'barrens': 'barrens', 'crystal': 'crystal', 'tundra': 'tundra', 'swamp': 'swamp'}      # whose pieces a ground takes
import art300_sow as SOW
from art300_clumps import FLORA, KIN
PROPS = J('data/props.json'); PICKS = {k: (v['harvest'], v.get('picks', 1)) for k, v in PROPS.items() if k.startswith('clump_')}
# what the single plants and the tall ones of a zone gave in all before they were patches (fiber, mushrooms, glowcaps), and how many single ones there were
HELD = {'meadow': (5856, 77, 0, 7306), 'forest': (5602, 795, 754, 7022), 'autumn': (6958, 154, 5, 7566), 'coast': (6465, 0, 0, 9142), 'fungal': (4880, 529, 1133, 8330), 'steppe': (9045, 1, 0, 9199), 'desert': (7179, 0, 0, 8324), 'barrens': (5674, 0, 0, 8984), 'crystal': (3285, 0, 288, 8218), 'tundra': (8317, 0, 0, 6673)}
PICS = J('data/strewn.json'); SHEET = np.array(Image.open(os.path.join(R, 'assets/world/strewn.png')).convert('RGBA'))[..., 3] > 0
FLAT = {}                                                              # set -> kind -> names
for n in PICS: s_, k_ = n.split('_'); FLAT.setdefault(s_, {}).setdefault(k_.rstrip('0123456789'), []).append(n)
TILES = {}                                                             # a picture's tiles, by how much of each it covers
for n, (x, y, w, h) in PICS.items():
    a = SHEET[y:y + h, x:x + w]; H, W = (h + 15) // 16, (w + 15) // 16; b = np.zeros((H * 16, W * 16), bool); b[:h, :w] = a; TILES[n] = b.reshape(H, 16, W, 16).sum((1, 3))
BARE = ('dune', 'salt', 'iceplate', 'puddle', 'glowcrack', 'ripples', 'bonesand')      # nothing grows up through these, and no tree stands in them
FOOT = {'crag': (3, 1), 'stone': (2, 1), 'thicket': (3, 1), 'trunk': (5, 1), 'tall': (1, 1)}

class Land:
    def __init__(z, name):
        z.name = name; j = json.load(open('/tmp/open_%s.json' % name)); z.w, z.h = j['w'], j['h']; a = np.frombuffer(open('/tmp/open_%s.bin' % name, 'rb').read(), np.uint8).reshape(z.h, z.w, 2); c, g = a[..., 0], a[..., 1]; z.g = g; z.names = {v: k for k, v in j['ground'].items()}
        rock = np.isin(g, j['rock']); z.wet = (c & 1) == 0; z.road = (c & 2) > 0; z.no = z.wet | z.road | ((c & 4) > 0) | ((c & 64) > 0) | ((c & 128) > 0) | rock; z.hard = z.no | ((c & 24) > 0); z.plant = (c & 32) > 0; z.no[:4] = True; z.no[-4:] = True; z.no[:, :12] = True; z.no[:, -12:] = True; z.hard |= z.no
        for x, y, k in j['pois']: z.no[max(0, y - 3):y + 3, max(0, x - 4):x + 5] = True
        z.hard |= z.no; z.room = cv2.distanceTransform((~z.hard).astype(np.uint8), cv2.DIST_L2, 5); z.d_road = cv2.distanceTransform((~z.road).astype(np.uint8), cv2.DIST_L2, 5)
        z.d_no = cv2.distanceTransform((~z.no).astype(np.uint8), cv2.DIST_L2, 5); z.block = z.hard.copy(); z.under = np.zeros_like(z.no); z.r = random.Random(sum(map(ord, name)) * 7); z.props = {}; z.marks = {}; z.cut = np.zeros_like(z.no); z.sown = np.zeros_like(z.no); z.picks = PICKS; z.n = {}
    def set_(z, x, y): return SET.get(z.names.get(int(z.g[y, x]), ''), None) if 0 <= x < z.w and 0 <= y < z.h else None
    def mark(z, kind, x, y, st=None, over=.30, sort=None):
        """A flat picture with its middle at a tile, if all the ground under it will take it. sort: of the beds of flowers, only those in flower alike."""
        st = st or z.set_(int(x), int(y)); L = FLAT.get(st, {}).get(kind)
        if L and sort is not None: L = [n for n in L if int(n[len('%s_%s' % (st, kind)):]) % len(FLORA[st]) == sort]
        if not L: return False
        n = z.r.choice(L); T = TILES[n]; H, W = T.shape; turned = z.r.random() < .5; T = T[:, ::-1] if turned else T; x0, y0 = int(round(x - W / 2)), int(round(y - H / 2)); px, py, w, h = PICS[n]
        if x0 < 10 or y0 < 3 or x0 + W >= z.w - 10 or y0 + H >= z.h - 3: return False
        on = T > 26; S = (slice(y0, y0 + H), slice(x0, x0 + W)); bad = z.no if kind not in BARE else (z.no | z.hard | z.block | z.sown)
        if (bad[S] & (T > 0)).any() or (z.under[S] & on).sum() > over * on.sum(): return False
        if not on.any() or (z.g[S][on] != z.g[int(y), int(x)]).mean() > (.03 if kind in BARE else .12): return False      # all on one kind of ground
        dx, dy = z.r.randrange(-5, 6), z.r.randrange(-5, 6); shift = (W * 16 - w) if turned else 0; z.marks.setdefault(n, []).extend([x0 * 16 + (shift if turned else 0) + (dx if kind in BARE else 0) * 0, y0 * 16, int(turned)]); z.under[S] |= on; z.n[kind] = z.n.get(kind, 0) + 1
        if kind in BARE: z.block[S] |= on; z.cut[S] |= T > 40
        return True
    def prop(z, kind, x, y, st=None, pad=1, road=2.6):
        x, y = int(round(x)), int(round(y)); st = st or z.set_(x, y)
        if st is None or not (12 <= x < z.w - 12 and 6 <= y < z.h - 4) or z.d_road[y, x] < road: return False
        fw, fh = FOOT[kind]; x0 = x - (fw - 1) // 2; big = kind != 'tall'; p = pad if big else 0; S = (slice(y - fh + 1 - p, y + 1 + p), slice(x0 - p, x0 + fw + p))
        if z.block[S].any() or z.sown[S].any() or x0 // 16 != (x0 + fw - 1) // 16: return False      # (all of it on one piece of land: World._gen_props)
        z.props.setdefault('wild_%s_%s' % (kind, st), []).extend([x, y]); z.n[kind] = z.n.get(kind, 0) + 1; z.block[y - fh + 1:y + 1, x0:x0 + fw] = True; z.cut[max(0, y - fh):y + 2, x0:x0 + fw] = True
        if big: z.block[y + 1, x0:x0 + fw] = True                          # room to walk in front of it
        return True
    def bits(z, ids, x, y, n, rx, ry):
        """Small things that lie about together: bones, shells."""
        got = 0
        for _ in range(n * 6):
            if got >= n: break
            X, Y = int(round(x + z.r.gauss(0, .5) * rx)), int(round(y + z.r.gauss(0, .5) * ry))
            if not (12 <= X < z.w - 12 and 5 <= Y < z.h - 5) or z.no[Y, X] or z.block[Y, X] or z.sown[Y, X] or z.plant[Y, X] or z.d_road[Y, X] < 1.6: continue
            z.props.setdefault(z.r.choice(ids), []).extend([X, Y]); z.sown[Y, X] = True; got += 1
        return got
    def around(z, kind, x, y, n, rx, ry, **k):
        """So many of something, loosely round a place."""
        got = 0
        for _ in range(n * 4):
            if got >= n: break
            a = z.r.uniform(0, 6.283); d = z.r.uniform(.55, 1.05); got += bool(getattr(z, 'mark' if kind not in FOOT else 'prop')(kind, x + math.cos(a) * rx * d, y + math.sin(a) * ry * d, **k))
        return got

    def stand(z, x, y, n, s=None):
        """Tall flowers shoulder to shoulder, as they seed themselves: one stand, not one here and one there."""
        x, y = int(round(x)), int(round(y)); at = [(0, 0), (1, 0), (-1, 0), (0, 1), (2, 0), (1, 1), (-1, 1), (-2, 0), (2, 1), (0, -1)]; z.r.shuffle(at); got = 0
        for dx, dy in [(0, 0)] + at:
            if got >= n: break
            got += z.prop('tall', x + dx, y + dy, s)
        return got

# ---------------------------------------------------------------- what goes together
def clumps(z, x, y, s, n, sort=None, where='open', under=True): return SOW.patch(z, round(x), round(y), s, n, 'clump_%s_%s' % (s, sort) if sort else None, where, under) if s else 0
def spread(z, kind, x, y, s, n, dx=6., dy=3.1, over=.45, sort=None):
    """So many of one picture run together into a field: rows, each a little to the side of the last, the field longer than it is deep."""
    a = z.r.uniform(-.4, .4); got = 0; rows = 1 if n < 4 else 2 if n < 8 else 3
    for i in range(n):
        k, j = i // rows, i % rows; got += z.mark(kind if isinstance(kind, str) else z.r.choice(kind), x + (k - (n / rows - 1) / 2) * dx + (j % 2) * dx * .5 + z.r.uniform(-1, 1), y + (j - (rows - 1) / 2) * dy + k * math.sin(a) * 1.6 + z.r.uniform(-.8, .8), s, over=over, sort=sort)
    return got
def crag(z, x, y, s):
    if not z.prop('crag', x, y, s, 2): return False
    d = z.r.choice((-1, 1)); z.r.random() < .35 and z.prop('crag', x - d * 5, y - z.r.choice((1, 2)), s); z.around('stone', x, y, z.r.randrange(0, 3), 6, 3.2); z.r.random() < .5 and z.around('thicket', x, y, 1, 7, 3.4); return True
def hollow(z, x, y, s):
    """A thicket or two."""
    if not z.prop('thicket', x, y, s, 2): return False
    d = z.r.choice((-1, 1)); z.r.random() < .6 and z.prop('thicket', x + d * 4, y - z.r.choice((1, 2)), s, 1) and z.r.random() < .4 and z.prop('thicket', x + d * 8, y, s, 1); z.r.random() < .35 and z.around('stone', x, y, 1, 6, 3); return True
def giant(z, x, y, s):
    if not z.prop('trunk', x, y, s, 2): return False
    z.r.random() < .5 and z.around('thicket', x, y, 1, 6, 3); return True
def beside(z, G, s):
    """What gathers about a crag, a thicket or a fallen tree: all of it on one side and against it, so the whole is one place and not five."""
    r = z.r; xs = [q[0] for q in G]; ys = [q[1] for q in G]; d = r.choice((-1, 1)); x = (max(xs) + 2.5) if d > 0 else (min(xs) - 2.5); y = max(ys); t = r.random(); big = any(q[2] != 'stone' for q in G)
    if t < .42: z.stand(x, y + 1, r.randrange(2, 6) if big else r.randrange(1, 4), s)
    elif t < .80: clumps(z, x + d, y + 1, s, r.randrange(2, 6) if big else r.randrange(1, 4), where='wood')
    if big and r.random() < .42: z.mark(r.choice(('scatter', 'longgrass', 'longgrass')), sum(xs) / len(xs) + r.uniform(-1, 1), y + 1.8, s)
def field(z, x, y, s):
    """Long grass, running on, with a stand of something above it at one end."""
    n = spread(z, 'longgrass' if s != 'fungal' else ('lights', 'longgrass'), x, y, s, z.r.choice((2, 3, 4, 5, 6, 8)))
    if not n: return False
    for _ in range(1 + n // 4): z.stand(x + z.r.uniform(-2.2, 2.2) * n ** .8, y + z.r.uniform(-1.6, 2.), z.r.randrange(2, 5), s)
    z.r.random() < .5 and clumps(z, x + z.r.choice((-1, 1)) * (3 + 1.4 * n), y + 1, s, z.r.randrange(3, 6), 'grass' if s not in ('forest', 'fungal') else 'fern'); return True
def flowers(z, x, y, s):
    """One sort of flower: low beds of it run together, and thick clumps of the same standing at the front of them."""
    q = z.r.randrange(len(FLORA[s])); n = spread(z, 'carpet', x, y, s, z.r.choice((1, 2, 2, 3, 4, 5)), 6.4, 3.0, .30, q)
    if not n: return False
    d = z.r.choice((-1, 1)); clumps(z, x + d * 1.5 * n, y + 2, s, z.r.randrange(3, 7), KIN[s][q], under=False); n > 2 and clumps(z, x - d * 2.2 * n, y, s, z.r.randrange(2, 5), KIN[s][q], under=False); z.r.random() < .3 and z.stand(x - d * 3, y - 1, z.r.randrange(2, 4), s); return True
def dunes(z, x, y, s):
    """One behind another, each a little to the side of the last."""
    d = z.r.choice((-1, 1)); n = 0
    for i in range(z.r.randrange(2, 6)): n += z.mark('dune', x + d * i * 3.6 + z.r.uniform(-1, 1), y + i * 3.4, s, over=.12)
    if not n: return False
    z.r.random() < .4 and z.mark('ripples', x + d * 9, y - 2, s, over=.1); z.r.random() < .5 and (z.stand(x - d * 5, y + 3, z.r.randrange(2, 5), s) if z.r.random() < .5 else clumps(z, x - d * 5, y + 3, s, z.r.randrange(2, 5), 'grass')); return True
def pan(z, x, y, s):
    k = {'barrens': 'salt', 'tundra': 'iceplate', 'crystal': 'glowcrack', 'fungal': 'threads', 'coast': 'tideline', 'autumn': 'litter', 'forest': 'ferns'}.get(s)
    if k is None: return False
    if k in ('litter', 'ferns'): n = spread(z, k, x, y, s, z.r.choice((1, 2, 3, 4)), 5.6, 2.8, .45); n and z.r.random() < .7 and clumps(z, x + z.r.choice((-1, 1)) * (2 + 2 * n), y + 1, s, z.r.randrange(2, 5), 'heap' if k == 'litter' else 'fern', under=False)
    else:
        n = z.mark(k, x, y, s)
        for i in range(z.r.randrange(0, 2) if n else 0): z.mark(k, x + z.r.choice((-1, 1)) * z.r.uniform(6, 9), y + z.r.uniform(-3.5, 3.5), s, over=.2 if k == 'threads' else .05)
        n and z.r.random() < .35 and z.stand(x + z.r.choice((-5, 5)), y + z.r.uniform(-2, 3), z.r.randrange(2, 5), s)
    return n > 0
def pool(z, x, y, s):
    if not z.mark('puddle', x, y, s): return False
    z.stand(x + z.r.choice((-3, 3)), y + z.r.choice((-1, 1)), z.r.randrange(2, 5), s); return True
def heath(z, x, y, s):
    n = spread(z, 'sprays', x, y, s, z.r.choice((1, 2, 3, 4)), 6.6, 3.2, .3)
    if n: clumps(z, x + z.r.choice((-1, 1)) * (2 + 2 * n), y + 1, s, z.r.randrange(3, 6), z.r.choice(('pink', 'glow')))
    return n > 0
def remains(z, x, y, s):
    """Something died here a long time ago: the ribs in the dust, a skull, a bone or two that rolled."""
    n = z.mark('bonesand', x, y, s) if s == 'barrens' else 1
    if n: z.bits(('bones', 'bones', 'skull', 'bones'), x + z.r.choice((-3, 3)), y + 1.5, z.r.randrange(2, 5), 3, 1.6)
    return n > 0
def shells(z, x, y, s): return z.bits(('shell',), x, y, z.r.randrange(3, 7), 3.4, 1.8) > 1
def odd(z, x, y, s): return z.mark(z.r.choice(('scatter', 'scatter', 'prints', 'ruts', 'bonesand', 'ripples') if z.d_road[int(y), int(x)] < 9 else ('scatter', 'bonesand', 'ripples')), x, y, s)      # (carts and feet leave marks by a road)
def stands(z, x, y, s):
    """Tall flowers, a crowd of them and a few more a step away, on deeper grass, with what grows low at their feet."""
    d = z.r.choice((-1, 1)); n = z.stand(x, y, z.r.randrange(4, 8), s)
    if n < 3: return False
    z.mark('lush', x + d, y + 1, s, over=.4); z.r.random() < .6 and z.stand(x + d * 5, y + z.r.choice((-1, 2)), z.r.randrange(2, 5), s); z.r.random() < .6 and clumps(z, x - d * 3, y + 2, s, z.r.randrange(2, 5), under=False); return True
def bunch(z, x, y, s): return clumps(z, x, y, s, z.r.randrange(4, 10)) > 0
FILL = {None: [(stands, 3), (flowers, 3), (field, 2.4), (bunch, 1.6), (pan, .8)], 'desert': [(stands, 2.6), (dunes, 2.4), (bunch, 2.4), (flowers, 1.4), (remains, .8)], 'coast': [(stands, 3), (dunes, 1.8), (field, 1.6), (flowers, 1.8), (bunch, 1.4), (shells, .6)], 'tundra': [(stands, 2.6), (dunes, 2), (bunch, 2), (flowers, 1.6), (pan, 1)], 'barrens': [(stands, 2.6), (bunch, 2), (remains, 2), (flowers, 1.6), (pan, 1)],
        'crystal': [(stands, 3), (heath, 2.4), (flowers, 1.6), (bunch, 1.8), (pan, .5)], 'steppe': [(field, 3), (stands, 3), (flowers, 2), (bunch, 2)], 'swamp': [(bunch, 3), (flowers, 2)]}
def fill(z, reach):
    """Nowhere is there nothing at all for more than `reach` tiles round: the barest place first, one thing set down in it, until none is left."""
    any_ = z.hard | z.plant | z.road | z.sown | z.under; bad = np.zeros_like(z.no); got = 0
    for k, v in z.props.items():
        for i in range(0, len(v), 2): any_[v[i + 1], v[i]] = True
    for _ in range(900):
        d = cv2.distanceTransform((~any_).astype(np.uint8), cv2.DIST_L2, 5); d[bad | z.no] = 0; j = int(d.argmax()); y, x = divmod(j, z.w)
        if d[y, x] < reach: break
        s = z.set_(x, y); ok = False; before = {k: len(v) for k, v in z.props.items()}
        for _t in range(4):
            if s and pick(z.r, FILL.get(s, FILL[None]))(z, x, y, s): ok = True; break
        if not ok: bad[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = True; continue
        got += 1; any_ |= z.sown | z.under
        for k, v in z.props.items():
            for i in range(before.get(k, 0), len(v), 2): any_[v[i + 1], v[i]] = True
    return got
STONY = [(crag, 2), (hollow, 2.6), (giant, 1.1)]                          # what stands: only when it is all set out anew
LOW = {None: [(field, 3), (flowers, 3.4), (pan, 1.6), (odd, .8), (pool, .3)], 'desert': [(dunes, 4.2), (flowers, 1.2), (field, .8), (remains, .8), (odd, 1.2)], 'coast': [(dunes, 2.4), (field, 2), (pan, 1.6), (flowers, 1.6), (shells, 1.4), (odd, .6)], 'tundra': [(dunes, 3.6), (pan, 2), (flowers, 1.4), (odd, 1)], 'barrens': [(pan, 2.4), (remains, 3), (flowers, 1.4), (field, .4), (odd, .8)],
       'crystal': [(heath, 3), (pan, 1.2), (flowers, 2.4), (odd, .7)], 'steppe': [(field, 4), (flowers, 2.4), (odd, 1)], 'fungal': [(pan, 2), (field, 2), (flowers, 2), (odd, .6), (pool, .3)], 'swamp': [(flowers, 2), (bunch, 2)]}
def pick(r, L):
    t = r.uniform(0, sum(w for _, w in L))
    for f, w in L:
        t -= w
        if t <= 0: return f
    return L[-1][0]
def scatter_points(free, gap, seed):
    """Points no two of which are near each other, in no order you could see."""
    ys, xs = np.where(free); o = np.random.RandomState(seed).permutation(len(ys)); cell = {}; pts = []
    for i in o:
        x, y = xs[i], ys[i]; k = (int(x // gap[0]), int(y // gap[1]))
        if any(((px - x) / gap[0]) ** 2 + ((py - y) / gap[1]) ** 2 < 1 for a in (-1, 0, 1) for b in (-1, 0, 1) for px, py in cell.get((k[0] + a, k[1] + b), ())): continue
        cell.setdefault(k, []).append((x, y)); pts.append((int(x), int(y)))
    return pts
def strew(name, big=None, gap=(19.5, 12.5)):
    z = Land(name); r = z.r; free = (~z.no) & (z.d_no > 2.4) & (z.d_road > 3); hit = 0; kinds = {}
    rs = np.random.RandomState(sum(map(ord, name)) + 3); rich = cv2.resize(rs.rand(z.h // 34 + 3, z.w // 46 + 3).astype(np.float32), (z.w, z.h), interpolation=cv2.INTER_CUBIC); z.rich = np.clip(rich * 1.3 - .15, 0, 1)      # rich country and plain, by stretches of a screen or two
    # ---- first what stands: where it stood, or anew
    lost = 0
    if big is not None:
        for id_, L in big.items():
            _, kind, st = id_.split('_')
            for i in range(0, len(L), 2): lost += not z.prop(kind, L[i], L[i + 1], st, 0, 0)
    else:
        for x, y in scatter_points(free, (17., 11.), 5):
            s = z.set_(x, y)
            if s and z.room[y, x] > 4.6 and r.random() < .45 + .5 * z.rich[y, x]: pick(r, STONY)(z, x, y, s)
    G = []; at = sorted((z.props[k][i], z.props[k][i + 1], k.split('_')[1], k.split('_')[2]) for k in z.props for i in range(0, len(z.props[k]), 2)); left = list(at)
    while left:                                                            # those that stand near each other are one place
        g = [left.pop(0)]; todo = [g[0]]
        while todo:
            q = todo.pop(); near = [o for o in left if abs(o[0] - q[0]) < 10 and abs(o[1] - q[1]) < 6]
            for o in near: left.remove(o); g.append(o); todo.append(o)
        G.append(g)
    for g in G: beside(z, g, g[0][3])
    stand = np.zeros_like(z.no)
    for x, y, _, _ in at: stand[y, x] = True
    d_big = cv2.distanceTransform((~stand).astype(np.uint8), cv2.DIST_L2, 5) if at else np.full((z.h, z.w), 99., np.float32)
    # ---- then what lies low, well apart, and not on top of the others
    for x, y in scatter_points(free, gap, 6):
        s = z.set_(x, y)
        if s is None or d_big[y, x] < 8 or r.random() > .55 + .5 * z.rich[y, x]: continue
        rm = z.room[y, x]; L = LOW.get(s, LOW[None]) if rm > 4.6 else [(pan, 3), (flowers, 1.5), (odd, .5)]
        if rm < 2.2: continue
        for _ in range(4):
            f = pick(r, L)
            if f(z, x, y, s): hit += 1; kinds[f.__name__] = kinds.get(f.__name__, 0) + 1; break
    # ---- and last the small plants, until there is as much to pick as there was
    F_, M, C, many = HELD[name]; tall = sum(len(v) // 2 for k, v in z.props.items() if k.startswith('wild_tall')); want = {'fiber': (F_ - 2 * tall) * .66, 'mushroom': M, 'glowcap': C}; SOW.sow(z, want, int(many * .24)); filled = fill(z, 7.6); tall = sum(len(v) // 2 for k, v in z.props.items() if k.startswith('wild_tall')); want['fiber'] = F_ - 2 * tall; have = SOW.sow(z, want, int(many * .32)); n_c = sum(len(v) // 2 for k, v in z.props.items() if k.startswith('clump_'))
    cut = z.cut & z.plant; runs = []
    for y in range(z.h):
        x = 0; row = cut[y]
        if not row.any(): continue
        while x < z.w:
            if row[x]:
                a = x
                while x + 1 < z.w and row[x + 1]: x += 1
                runs += [y, a, x]
            x += 1
    print('%-8s %d stand in %d places (%d no longer fit); %d low places %s, %d more where it was bare; %d tall; %d clumps in %d patches (%d single plants before); %d flat; gives %s of %s; %d left out' % (name, len(at), len(G), lost, hit, kinds, filled, tall, n_c, z.n.get('patch', 0), many, sum(len(v) // 3 for v in z.marks.values()), have, want, int(cut.sum())))
    im = np.zeros((z.h, z.w, 3), np.uint8); im[:] = (70, 110, 70); im[z.road] = (90, 130, 170); im[z.wet] = (150, 100, 60); im[z.hard & ~z.no] = (40, 70, 40); im[z.no & ~z.road & ~z.wet] = (90, 90, 90); im[z.under] = (90, 200, 230); im[z.sown] = (80, 80, 250)
    for k, v in z.props.items():
        if k.startswith('wild_'): [cv2.circle(im, (v[i], v[i + 1]), 1, (255, 255, 255), -1) for i in range(0, len(v), 2)]
    os.makedirs('/tmp/country', exist_ok=True); cv2.imwrite('/tmp/country/%s.png' % name, cv2.resize(im, None, fx=2, fy=2, interpolation=0)); return {'props': z.props, 'marks': z.marks, 'cut': runs}
if __name__ == '__main__':
    f = os.path.join(R, 'data/strew.json'); fb = os.path.join(R, 'art_src/big283.json'); names = [a for a in sys.argv[1:] if not a.startswith('--')]; D = json.load(open(f)) if os.path.exists(f) and names else {}; B = json.load(open(fb)) if os.path.exists(fb) and '--anew' not in sys.argv else {}
    for b in (names or ORDER): D[b] = strew(b, B.get(b)); B[b] = {k: v for k, v in D[b]['props'].items() if k.startswith(('wild_crag', 'wild_stone', 'wild_thicket', 'wild_trunk'))}
    json.dump(D, open(f, 'w'), separators=(',', ':')); json.dump(B, open(fb, 'w'), separators=(',', ':')); print(os.path.getsize(f) // 1024, 'KB')
