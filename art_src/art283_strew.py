"""1.18.0: sets out the open country: walks over every zone's free ground and puts down small groups of what art283_country.py paints, chosen by the ground
they would stand on and by how much room there is: a crag with stones round it, a field of long grass with flowers standing in it, a line of dunes, a fallen
giant in a thicket, ferns between trees. Nothing goes on a road, on water, on a boss's ring, in a village, a landing or one of the small places (Scenes).
    godot --path . -- --peek --only=open280      first: writes what is free to /tmp/open_<zone>.bin and .json (with data/strew.json moved away, or it counts itself)
    python3 art283_strew.py [zones]              writes data/strew.json (src/country.gd lays it); a chart of each to /tmp/country/<zone>.png
Rerun both after changing the roads, the scenes, the dressing or the villages."""
import json, math, os, random, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); J = lambda f: json.load(open(os.path.join(R, f)))
ORDER = ['meadow', 'forest', 'autumn', 'coast', 'fungal', 'steppe', 'desert', 'barrens', 'crystal', 'tundra']
SET = {'meadow': 'meadow', 'forest': 'forest', 'autumn': 'autumn', 'sand': 'coast', 'fungal': 'fungal', 'steppe': 'steppe', 'desert': 'desert', 'barrens': 'barrens', 'crystal': 'crystal', 'tundra': 'tundra'}      # whose pieces a ground takes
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
        z.d_no = cv2.distanceTransform((~z.no).astype(np.uint8), cv2.DIST_L2, 5); z.block = z.hard.copy(); z.under = np.zeros_like(z.no); z.r = random.Random(sum(map(ord, name)) * 7); z.props = {}; z.marks = {}; z.cut = np.zeros_like(z.no); z.n = {}
    def set_(z, x, y): return SET.get(z.names.get(int(z.g[y, x]), ''), None) if 0 <= x < z.w and 0 <= y < z.h else None
    def mark(z, kind, x, y, st=None, over=.30):
        """A flat picture with its middle at a tile, if all the ground under it will take it."""
        st = st or z.set_(int(x), int(y)); L = FLAT.get(st, {}).get(kind)
        if not L: return False
        n = z.r.choice(L); T = TILES[n]; H, W = T.shape; turned = z.r.random() < .5; T = T[:, ::-1] if turned else T; x0, y0 = int(round(x - W / 2)), int(round(y - H / 2)); px, py, w, h = PICS[n]
        if x0 < 10 or y0 < 3 or x0 + W >= z.w - 10 or y0 + H >= z.h - 3: return False
        on = T > 26; S = (slice(y0, y0 + H), slice(x0, x0 + W)); bad = z.no if kind not in BARE else (z.no | z.hard | z.block)
        if (bad[S] & (T > 0)).any() or (z.under[S] & on).sum() > over * on.sum(): return False
        if (z.g[S][on] != z.g[int(y), int(x)]).mean() > .12: return False                # all on one kind of ground
        dx, dy = z.r.randrange(-5, 6), z.r.randrange(-5, 6); shift = (W * 16 - w) if turned else 0; z.marks.setdefault(n, []).extend([x0 * 16 + (shift if turned else 0) + (dx if kind in BARE else 0) * 0, y0 * 16, int(turned)]); z.under[S] |= on; z.n[kind] = z.n.get(kind, 0) + 1
        if kind in BARE: z.block[S] |= on; z.cut[S] |= T > 40
        elif kind in ('longgrass', 'ferns', 'leaves', 'scatter', 'threads', 'spores', 'heath', 'drift'): z.cut[S] |= T > 90
        return True
    def prop(z, kind, x, y, st=None, pad=1, road=2.6):
        x, y = int(round(x)), int(round(y)); st = st or z.set_(x, y)
        if st is None or not (12 <= x < z.w - 12 and 6 <= y < z.h - 4) or z.d_road[y, x] < road: return False
        fw, fh = FOOT[kind]; x0 = x - (fw - 1) // 2; big = kind != 'tall'; p = pad if big else 0; S = (slice(y - fh + 1 - p, y + 1 + p), slice(x0 - p, x0 + fw + p))
        if z.block[S].any(): return False
        z.props.setdefault('wild_%s_%s' % (kind, st), []).extend([x, y]); z.n[kind] = z.n.get(kind, 0) + 1; z.block[y - fh + 1:y + 1, x0:x0 + fw] = True; z.cut[max(0, y - fh):y + 2, x0:x0 + fw] = True
        if big: z.block[y + 1, x0:x0 + fw] = True                          # room to walk in front of it
        return True
    def around(z, kind, x, y, n, rx, ry, **k):
        """So many of something, loosely round a place."""
        got = 0
        for _ in range(n * 4):
            if got >= n: break
            a = z.r.uniform(0, 6.283); d = z.r.uniform(.55, 1.05); got += bool(getattr(z, 'mark' if kind not in FOOT else 'prop')(kind, x + math.cos(a) * rx * d, y + math.sin(a) * ry * d, **k))
        return got

# ---------------------------------------------------------------- what goes together
def crag(z, x, y, s):
    if not z.prop('crag', x, y, s, 2): return False
    z.mark('scatter', x + z.r.choice((-3, 3)), y + 1.5, s); z.around('stone', x, y, z.r.randrange(0, 3), 6, 3.2); z.around('tall', x, y + 1, z.r.randrange(2, 5), 4.5, 2.4); z.r.random() < .5 and z.around('thicket', x, y, 1, 7, 3.4); z.r.random() < .6 and z.around('drift', x, y, 1, 6, 4); return True
def hollow(z, x, y, s):
    """A thicket or two with something growing in front of it."""
    if not z.prop('thicket', x, y, s, 2): return False
    z.r.random() < .55 and z.prop('thicket', x + z.r.choice((-4, 4)), y - z.r.choice((1, 2)), s, 1); z.around('tall', x, y + 1.5, z.r.randrange(2, 4), 3.6, 1.6); z.mark(z.r.choice(('drift', 'longgrass')), x + z.r.uniform(-2, 2), y + 3, s); z.r.random() < .35 and z.around('stone', x, y, 1, 6, 3); return True
def giant(z, x, y, s):
    if not z.prop('trunk', x, y, s, 2): return False
    z.around('tall', x, y, z.r.randrange(2, 5), 4.4, 2.2); z.mark('scatter' if z.r.random() < .4 else 'longgrass', x + z.r.choice((-3, 3)), y + 2.5, s); z.r.random() < .5 and z.around('thicket', x, y, 1, 6, 3); return True
def field(z, x, y, s):
    """Long grass, three or four pieces running together, with whatever stands above it here and there."""
    a = z.r.uniform(-.35, .35); n = 0
    for i in range(z.r.randrange(2, 5)): n += z.mark('longgrass' if s != 'fungal' else z.r.choice(('spores', 'longgrass')), x + (i - 1) * 6.2 + z.r.uniform(-1, 1), y + (i - 1) * 6 * math.sin(a) + z.r.uniform(-1.6, 1.6), s, over=.45)
    if not n: return False
    z.around('tall', x + 2, y, z.r.randrange(3, 8), 7, 2.6); z.r.random() < .4 and z.prop('stone', x + z.r.uniform(-5, 5), y + z.r.uniform(-2, 2), s); return True
def flowers(z, x, y, s):
    a = z.r.uniform(-.5, .5); n = 0
    for i in range(z.r.randrange(2, 5)): n += z.mark('drift', x + (i - 1) * 6.6 + z.r.uniform(-1.4, 1.4), y + (i - 1) * 5 * math.sin(a) + z.r.uniform(-1.8, 1.8), s, over=.4)
    if not n: return False
    z.around('tall', x, y, z.r.randrange(1, 5), 6, 2.6); return True
def dunes(z, x, y, s):
    """One behind another, each a little to the side of the last."""
    d = z.r.choice((-1, 1)); n = 0
    for i in range(z.r.randrange(2, 5)): n += z.mark('dune', x + d * i * 3.6 + z.r.uniform(-1, 1), y + i * 3.4, s, over=.12)
    if not n: return False
    z.r.random() < .7 and z.mark('ripples', x + d * 9, y - 2, s, over=.1); z.around('tall', x, y + 3, z.r.randrange(0, 3), 7, 4); return True
def pan(z, x, y, s):
    k = {'barrens': 'salt', 'tundra': 'iceplate', 'crystal': 'glowcrack', 'fungal': 'threads', 'coast': 'tideline', 'autumn': 'leaves', 'forest': 'ferns', 'meadow': 'puddle'}.get(s)
    if k is None or not z.mark(k, x, y, s): return False
    for i in range(z.r.randrange(1, 4)): z.mark(k, x + z.r.choice((-1, 1)) * z.r.uniform(5, 9), y + z.r.uniform(-3.5, 3.5), s, over=.35 if k in ('leaves', 'ferns', 'threads') else .05)
    z.around('tall', x, y, z.r.randrange(1, 4), 6, 3); return True
def odd(z, x, y, s): return z.mark(z.r.choice(('scatter', 'prints', 'ruts', 'puddle', 'bonesand', 'ripples')), x, y, s)
def small(z, x, y, s): return bool(z.mark(z.r.choice(('drift', 'scatter', 'longgrass')), x, y, s)) | bool(z.around('tall', x, y, z.r.randrange(1, 4), 3, 1.8)) | bool(z.r.random() < .4 and z.around('stone', x, y, 1, 3.5, 2))
BIG = {None: [(crag, 2), (hollow, 2.6), (giant, 1.1), (field, 3), (flowers, 3), (pan, 1.6), (odd, 1.5)], 'desert': [(dunes, 4.2), (crag, 2.6), (hollow, 1.5), (giant, .7), (flowers, 1), (field, .8), (odd, 2.2)], 'coast': [(dunes, 2.4), (field, 2), (pan, 1.6), (hollow, 1.6), (crag, 1.6), (giant, 1.2), (flowers, 1), (odd, 1.6)],
    'tundra': [(dunes, 3.6), (pan, 2), (crag, 2.2), (hollow, 2), (giant, 1.4), (flowers, 1.2), (odd, 1.8)], 'barrens': [(pan, 3), (crag, 3), (hollow, 2.2), (giant, 1), (flowers, .9), (odd, 2.4)], 'crystal': [(field, 0), (pan, 2.4), (crag, 2.4), (hollow, 2.4), (giant, .9), (flowers, 2.2), (odd, 1.2)], 'steppe': [(field, 4), (crag, 2.4), (flowers, 2.4), (hollow, 2), (giant, .8), (odd, 1.6)], 'fungal': [(pan, 3), (field, 2), (flowers, 2), (hollow, 2.2), (crag, 1.8), (giant, 1.2), (odd, 1)]}
def heath(z, x, y, s):
    n = sum(bool(z.mark('heath', x + (i - 1) * 7 + z.r.uniform(-1, 1), y + z.r.uniform(-2, 2), s, over=.4)) for i in range(z.r.randrange(2, 4)))
    if n: z.around('tall', x, y, z.r.randrange(2, 6), 6, 2.4)
    return n > 0
BIG['crystal'][0] = (heath, 3)
def pick(r, L):
    t = r.uniform(0, sum(w for _, w in L))
    for f, w in L:
        t -= w
        if t <= 0: return f
    return L[-1][0]
def strew(name, gap=(14., 9.5)):
    z = Land(name); r = z.r; free = (~z.no) & (z.d_no > 2.4) & (z.d_road > 3); ys, xs = np.where(free); o = np.random.RandomState(5).permutation(len(ys)); cell = {}; pts = []
    for i in o:                                                            # points no two of which are near each other, in no order you could see
        x, y = xs[i], ys[i]; k = (int(x // gap[0]), int(y // gap[1]))
        if any(((px - x) / gap[0]) ** 2 + ((py - y) / gap[1]) ** 2 < 1 for a in (-1, 0, 1) for b in (-1, 0, 1) for px, py in cell.get((k[0] + a, k[1] + b), ())): continue
        cell.setdefault(k, []).append((x, y)); pts.append((int(x), int(y)))
    hit = 0; kinds = {}
    for x, y in pts:
        s = z.set_(x, y)
        if s is None: continue
        rm = z.room[y, x]; L = BIG.get(s, BIG[None]) if rm > 4.6 else [(small, 4), (pan, 3), (hollow, .8), (flowers, 1.2), (odd, .6)] if rm > 2 else [(small, 3), (pan, 3), (odd, .4)]
        for _ in range(4):
            f = pick(r, L)
            if f(z, x, y, s): hit += 1; kinds[f.__name__] = kinds.get(f.__name__, 0) + 1; break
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
    print('%-8s %4d places of %4d: %s | %d stand, %d lie, %d plants left out' % (name, hit, len(pts), kinds, sum(len(v) // 2 for v in z.props.values()), sum(len(v) // 3 for v in z.marks.values()), int(cut.sum())))
    im = np.zeros((z.h, z.w, 3), np.uint8); im[:] = (70, 110, 70); im[z.road] = (90, 130, 170); im[z.wet] = (150, 100, 60); im[z.hard & ~z.no] = (40, 70, 40); im[z.no & ~z.road & ~z.wet] = (90, 90, 90); im[z.under] = (90, 200, 230); [cv2.circle(im, (v[i], v[i + 1]), 1, (255, 255, 255), -1) for v in z.props.values() for i in range(0, len(v), 2)]; os.makedirs('/tmp/country', exist_ok=True); cv2.imwrite('/tmp/country/%s.png' % name, im)
    return {'props': z.props, 'marks': z.marks, 'cut': runs}
if __name__ == '__main__':
    f = os.path.join(R, 'data/strew.json'); D = json.load(open(f)) if os.path.exists(f) and len(sys.argv) > 1 else {}
    for b in (sys.argv[1:] or ORDER): D[b] = strew(b)
    json.dump(D, open(f, 'w'), separators=(',', ':')); print(os.path.getsize(f) // 1024, 'KB')
