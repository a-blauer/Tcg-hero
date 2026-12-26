"""1.18.0: painted ground, for the landing yards (art280_yards.py): a piece of land drawn pixel by pixel in the palette's own steps, so it can be laid into the
world's ground (World._bake, Landing.paint) and take the same tones as the land round it.

A Plot is measured in pixels from the corner of the tile you board on. Every pixel is a ramp and a step (half steps are the ones the open land uses:
data/palette.json "<ramp>_h"), so anything can be made lighter or darker a step at a time after it is painted. The land's own turf is taken from
assets/world/turf.png at the very place in the world the yard lies, so mown stripes and trodden ground run into the grass beside them without a seam."""
import json, math, os
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAU = math.tau
_P = json.load(open(R + '/data/palette.json'))['ramps']
_hx = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
NAMES = sorted(n for n in _P if not n.endswith('_h')); ID = {n: i for i, n in enumerate(NAMES)}; LEN = np.array([len(_P[n]) for n in NAMES])
TAB = np.zeros((len(NAMES), 18, 3), np.uint8)                              # color by ramp and twice the step
_ALL = np.array(sorted({_hx(q) for c in _P.values() for q in c}))
def _lab(c):
    """A color as the eye measures it (OKLab)."""
    c = np.asarray(c, float) / 255.; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(c @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]])) @ np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])
_LAB = _lab(_ALL)
def _near(c, up):
    """For a half step of a ramp that has none of its own: the palette's color that looks most like it, if there is one of the same hue; else the next step up."""
    d = _LAB - _lab(c); hue = np.hypot(d[:, 1], d[:, 2]); q = np.sqrt(d[:, 0] ** 2 + 2.5 * hue ** 2) + (hue > .018); j = int(q.argmin()); return (tuple(int(v) for v in _ALL[j]), True) if q[j] <= .05 else (up, False)
OWN = np.zeros((len(NAMES), 18), bool); HAVE = np.ones((len(NAMES), 18), bool)          # which of those are the ramp's own steps, and which half steps look like one
for _n in NAMES:
    _c = [_hx(q) for q in _P[_n]]; _h = [_hx(q) for q in _P.get(_n + '_h', [])]
    for _k in range(2 * len(_c) - 1):
        OWN[ID[_n], _k] = _k % 2 == 0 or _k // 2 < len(_h)
        if OWN[ID[_n], _k]: TAB[ID[_n], _k] = _c[_k // 2] if _k % 2 == 0 else _h[_k // 2]
        else: TAB[ID[_n], _k], HAVE[ID[_n], _k] = _near([(_c[_k // 2][i] + _c[_k // 2 + 1][i]) // 2 for i in range(3)], _c[_k // 2 + 1])
GRASS = {'meadow': 'grass_meadow', 'forest': 'grass_forest', 'autumn': 'grass_autumn', 'coast': 'grass_meadow', 'swamp': 'grass_swamp', 'steppe': 'grass_steppe', 'fungal': 'moss_fungal', 'sand': 'sand', 'desert': 'desert', 'barrens': 'barrens', 'tundra': 'snow', 'volcanic': 'ash', 'crystal': 'ground_crystal', 'path': 'dirt', 'soil': 'soil'}
_J = json.load(open(R + '/data/turf.json')); _S = _J['size']; _T = None; _TC = {}
# Mirefen and Emberfall are drawn in grounds of their own (Lands.SKIN): what is laid here as swamp or path is painted as they show it, where the turf sheet has it
SKIN = {'swamp': {'swamp': 'fen_moss', 'path': 'fen_path', 'soil': 'fen_peat', 'sand': 'fen_mud'}, 'volcanic': {'volcanic': 'basalt', 'path': 'cinder', 'soil': 'ashfall', 'sand': 'ashfall'}}
GRASS.update(fen_moss='grass_swamp', fen_path='mud', fen_peat='soil', fen_mud='ash', basalt='basalt', cinder='ash', ashfall='ash')
BLADES = {'fen_moss': ('reed', -3.5)}                                      # whose blades hang over an edge in another ramp, and how many steps from the 4.5 they have elsewhere
RIMS = {'fen_path': ('mud', 0.5), 'cinder': ('ash', 0.5)}                   # what a rim of trodden earth is there
def skin(zone, kind):
    q = SKIN.get(zone, {}).get(kind, kind); return q if q in _J['at'] else kind


def turf_piece(kind):
    """A square of the open land as ramps and steps: every color looked up among the palette's (its own ramp first), the colors themselves, and which of them are a ramp's own."""
    global _T
    if kind not in _TC:
        if _T is None: _T = np.array(Image.open(R + '/assets/world/turf.png').convert('RGB')).astype(int)
        x, y = _J['at'][kind]; a = _T[y * _S:y * _S + _S, x * _S:x * _S + _S]; key = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]; r = np.zeros(key.shape, np.int16); k = np.zeros(key.shape, np.float32); e = np.zeros(key.shape, bool)
        own = ID[GRASS[kind]]; order = [own] + [i for i in range(len(NAMES)) if i != own]
        for c in np.unique(key):
            q = np.array([c >> 16, (c >> 8) & 255, c & 255]); best = None
            for i in order:
                d = np.abs(TAB[i, :2 * LEN[i] - 1].astype(int) - q).sum(1) + ~OWN[i, :2 * LEN[i] - 1] * 9999; j = int(d.argmin()); v = int(d[j]) + (0 if i == own else 6)
                if best is None or v < best[0]: best = (v, i, j / 2.0)
                if i == own and d[j] == 0: break
            m = key == c; r[m] = best[1]; k[m] = best[2]; e[m] = best[0] % 6 == 0 and tuple(TAB[best[1], int(best[2] * 2)]) == tuple(q)
        _TC[kind] = (r, k, key.astype(np.int32), e)
    return _TC[kind]


def shift(m, dx, dy, fill=False):
    o = np.full_like(m, fill); h, w = m.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy)); xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx)); o[yd, xd] = m[ys, xs]; return o
def grow(m, n=1, diag=False):
    for i in range(n):
        q = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
        if diag or i % 2: q |= shift(m, 1, 1) | shift(m, -1, 1) | shift(m, 1, -1) | shift(m, -1, -1)
        m = q
    return m
def shrink(m, n=1): return ~grow(~m, n)
def rnd(*a):
    q = 3.7
    for i, k in enumerate(a): q = q * 1.37 + float(k) * (12.9898 + 21.3 * i)
    q = math.sin(q) * 43758.5453; return q - math.floor(q)


class Plot:
    def __init__(s, zone, site, x0=-256, y0=-224, x1=256, y1=160):
        s.zone = zone; s.site = site; s.x0, s.y0, s.w, s.h = x0, y0, x1 - x0, y1 - y0; s.X, s.Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        s.r = np.full((s.h, s.w), -1, np.int16); s.k = np.zeros((s.h, s.w), np.float32); s.kinds = {}; s._n = {}; s.was = [s.r.copy(), s.k.copy(), np.full((s.h, s.w), -1, np.int32), np.zeros((s.h, s.w), bool)]      # was: turf nothing has been painted over yet: ramp, step, its very color, and whether that color is a ramp's own
        s.wx = (site[0] * 16 + np.arange(x0, x1)) % _S; s.wy = (site[1] * 16 + np.arange(y0, y1)) % _S; s.none = np.zeros((s.h, s.w), bool); s.all = ~s.none

    # ------------------------------------------------------------ shapes
    def n(s, size, seed=1, octaves=2):
        """Soft noise from 0 to 1, its lumps about `size` pixels across."""
        if (size, seed, octaves) in s._n: return s._n[(size, seed, octaves)]
        out = np.zeros((s.h, s.w)); amp = 1.0; tot = 0.0
        for o in range(octaves):
            z = size / 2.0 ** o; g = np.random.RandomState(seed * 31 + o * 7 + 5).rand(int(s.h / z) + 3, int(s.w / z) + 3); u = (s.X - s.x0) / z; v = (s.Y - s.y0) / z; a, b = np.floor(u).astype(int), np.floor(v).astype(int); f, e = u - a, v - b; f = f * f * (3 - 2 * f); e = e * e * (3 - 2 * e)
            out += amp * ((g[b, a] * (1 - f) + g[b, a + 1] * f) * (1 - e) + (g[b + 1, a] * (1 - f) + g[b + 1, a + 1] * f) * e); tot += amp; amp *= .5
        out /= tot; s._n[(size, seed, octaves)] = out; return out
    def warp(s, wob, seed, size=26):
        if not wob: return s.X, s.Y
        return s.X + (s.n(size, seed * 2 + 101) - .5) * 2 * wob, s.Y + (s.n(size, seed * 2 + 102) - .5) * 2 * wob
    def ell(s, cx, cy, rx, ry=None, wob=0, seed=1, p=2.0, size=26):
        X, Y = s.warp(wob, seed, size); return np.abs((X - cx) / rx) ** p + np.abs((Y - cy) / (ry or rx)) ** p <= 1.0
    def rect(s, x0, y0, x1, y1, r=0, wob=0, seed=1, size=26):
        X, Y = s.warp(wob, seed, size); qx = np.abs(X - (x0 + x1) / 2.) - (x1 - x0) / 2. + r; qy = np.abs(Y - (y0 + y1) / 2.) - (y1 - y0) / 2. + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) <= r
    def poly(s, pts, wob=0, seed=1, size=26):
        X, Y = s.warp(wob, seed, size); ins = np.zeros(X.shape, bool); j = len(pts) - 1
        for i in range(len(pts)):
            (xi, yi), (xj, yj) = pts[i], pts[j]
            if yi != yj: ins ^= ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / (yj - yi) + xi)
            j = i
        return ins
    def along(s, pts, wob=0, seed=1, size=26):
        """For every pixel: how far it is from a line through these points, how far along it, and on which side."""
        X, Y = s.warp(wob, seed, size); D = np.full(X.shape, 1e9); T = np.zeros(X.shape); Q = np.zeros(X.shape); L = 0.0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy or 1.0; t = np.clip(((X - ax) * dx + (Y - ay) * dy) / l2, 0, 1); d = np.hypot(X - ax - t * dx, Y - ay - t * dy); m = d < D
            D = np.where(m, d, D); T = np.where(m, L + t * math.sqrt(l2), T); Q = np.where(m, np.sign(dx * (Y - ay) - dy * (X - ax)), Q); L += math.sqrt(l2)
        return D, T, Q
    def line(s, pts, w, wob=0, seed=1, size=26): return s.along(pts, wob, seed, size)[0] <= w / 2.0
    @property
    def on(s): return s.r >= 0
    def isr(s, ramp): return s.r == ID[ramp]

    # ------------------------------------------------------------ paint
    def put(s, m, ramp, k): s.r[m] = ID[ramp]; s.k[m] = k if np.isscalar(k) else k[m]
    def add(s, m, d): m = m & s.on; s.k[m] += d if np.isscalar(d) else d[m]
    def turf(s, m, kind=None, d=0.0):
        """The open land's own turf (or another kind's). Where nothing is painted over it later it keeps the land's very colors, so it meets the land round it without a seam."""
        r, k, c, e = turf_piece(skin(s.zone, kind or ('sand' if s.zone == 'coast' else s.zone))); ix = np.ix_(s.wy, s.wx); m = m & True; r, k, c, e = r[ix], k[ix], c[ix], e[ix]; k = np.where(e, k + d, k); s.r[m] = r[m]; s.k[m] = k[m]
        for a, b in zip(s.was, (r, k, np.where(e & (d != 0), -1, c), e)): a[m] = b[m]
    def bare(s): return (s.was[2] >= 0) & (s.r == s.was[0]) & (s.k == s.was[1])
    def patches(s, m, size=30, seed=1, lo=.36, hi=.64, down=-.5, up=.5):
        """Large soft patches a half step lighter and darker."""
        q = s.n(size, seed)
        for w, d in ((q < lo, down), (q > hi, up)): w = w & m & s.on & ~(s.bare() & ~s.was[3]); w[w] = HAVE[s.r[w], np.clip(np.round((s.k[w] + d) * 2).astype(int), 0, 17)]; s.add(w, d)
    def edge(s, m, dx, dy): return m & ~shift(m, dx, dy)                                            # the pixels of m with nothing of m beside them on that side: (0, 1) its top, (1, 0) its left
    def rim(s, m, ramp, k, sides='tlbr', broken=0.0, seed=1):
        e = s.none.copy()
        for c, (dx, dy) in {'t': (0, 1), 'l': (1, 0), 'b': (0, -1), 'r': (-1, 0)}.items():
            if c in sides: e |= s.edge(m, dx, dy)
        if broken: e &= s.n(8, seed + 20, 1) > broken
        if ramp == 'dirt' and skin(s.zone, 'path') in RIMS: q = RIMS[skin(s.zone, 'path')]; ramp, k = q[0], k + q[1]
        s.put(e, ramp, k); return e
    def sunk(s, m, d=-1.0, n=2):
        """The ground of m lies lower than what is round it: the shade of its upper and left edge falls on it."""
        q = s.none.copy()
        for i in range(1, n + 1): q |= m & ~shift(m, 0, i);
        q |= m & ~shift(m, 1, 0); s.add(q, d)
    def raised(s, m, h=2, ramp=None, k=None, d=-1.5, up=.5, shade=True):
        """m stands h pixels proud of the ground: its front face is drawn under its lower edge, its upper edge catches the light, and it throws a shade."""
        top = s.edge(m, 0, 1) | s.edge(m, 1, 0); s.add(top, up); f = s.none.copy(); rr = s.r.copy(); kk = s.k.copy()
        for i in range(1, h + 1): q = shift(m, 0, i) & ~m & ~f; rr[q] = shift(s.r, 0, i, -1)[q]; kk[q] = shift(s.k, 0, i, 0.0)[q] + d; f |= q
        s.r[f] = rr[f]; s.k[f] = kk[f]
        if ramp: s.put(f, ramp, k)
        if shade: b = (shift(m | f, 1, 1) | shift(m | f, 2, 1)) & ~m & ~f; s.add(b, -1.0)
        return f
    def fringe(s, m, kind=None, seed=1, long=3, thick=.55, d=0.0, top=True):
        """The turf round a floor hangs over its edge: blades standing up along its lower side, a lip in shade along its upper and left side."""
        kind = skin(s.zone, kind or s.zone); own, more = BLADES.get(kind, (GRASS[kind], 0)); d += more; n1 = s.n(7, seed + 40, 1); n2 = np.random.RandomState(seed + 9).rand(1, s.w); bot = s.edge(m, 0, -1) & (n1 > 1 - thick) ; lay = s.none.copy()
        for i in range(long): lay |= shift(bot, 0, -i) & (n2 > .30 + .2 * i) & m
        side = (s.edge(m, 1, 0) | s.edge(m, -1, 0)) & (n1 > 1 - thick * .8); lay |= side
        if top: t = s.edge(m, 0, 1); lay |= t & (n1 > 1 - thick); lay |= shift(t, 0, 1) & (n1 > 1 - thick) & (n2 > .5) & m
        s.put(lay, own, 4.5 + d); e = lay & ~shift(lay, 0, 1); s.k[e] += .5; under = shift(lay, 0, 1) & m & ~lay; s.add(under, -1.0)
        return lay

    # ------------------------------------------------------------ floors
    def cells(s, pts):
        """The ground each stone is nearest to: pts are (x, y, half width, half height, turn). Gives who owns each pixel, how far out it is (1 at its rim) and how much farther the next one is."""
        d1 = np.full((s.h, s.w), 1e9); d2 = d1.copy(); who = np.full((s.h, s.w), -1)
        for i, (px, py, a, b, *q) in enumerate(pts):
            r = max(a, b) * 1.9 + 2; x0, x1 = max(0, int(px - r - s.x0)), min(s.w, int(px + r - s.x0) + 2); y0, y1 = max(0, int(py - r - s.y0)), min(s.h, int(py + r - s.y0) + 2)
            if x1 <= x0 or y1 <= y0: continue
            sl = (slice(y0, y1), slice(x0, x1)); dx, dy = s.X[sl] - px, s.Y[sl] - py
            if q and q[0]: c, e = math.cos(q[0]), math.sin(q[0]); dx, dy = dx * c + dy * e, -dx * e + dy * c
            p = q[1] if len(q) > 1 else 2.6; d = np.abs(dx / a) ** p + np.abs(dy / b) ** p; near = d < d1[sl]; d2[sl] = np.where(near, d1[sl], np.minimum(d2[sl], d)); who[sl] = np.where(near, i, who[sl]); d1[sl] = np.where(near, d, d1[sl])
        return who, d1, d2
    def stones(s, m, pts, ramp, k=4.0, seed=1, tones=(-.5, 0, 0, .5), joint=None, gap=.30, rim=1.0, lit=.5, dark=-1.0, share=.5, deep=True, crack=0.0):
        """Stones set in the ground, each whole: those with at least `share` of themselves in m are laid, the rest are not there at all. joint: (ramp, step) of what lies between them (None: whatever was painted)."""
        who, d1, d2 = s.cells(pts); body = (d1 <= rim) & (d2 - d1 > gap) & (who >= 0); n = len(pts); tot = np.bincount(who[body], minlength=n); ins = np.bincount(who[body & m], minlength=n); keep = (ins >= np.maximum(1, tot * share)) & (tot > 5); body &= keep[np.where(who < 0, 0, who)]
        t = np.array([tones[int(rnd(seed, i, 5) * len(tones))] for i in range(n)]); near = grow(body, 1, True) & ~body
        if joint is not None:
            j = near | (shrink(grow(body, 2), 2) & ~body); s.put(j, *joint)
        elif deep: s.add(near, -1.0)
        s.put(body, ramp, k); s.k[body] += t[who[body]]; same = lambda dx, dy: body & (shift(who, dx, dy, -1) == who) & shift(body, dx, dy)
        top = body & ~same(0, 1); left = body & ~same(1, 0); bot = body & ~same(0, -1); right = body & ~same(-1, 0); s.k[(top | left) & ~bot & ~right] += lit; s.k[(bot | right) & ~top] += dark
        if crack:
            r = np.random.RandomState(seed + 77)
            for i in range(n):
                if keep[i] and r.rand() < crack and tot[i] > 60:
                    px, py = pts[i][0], pts[i][1]; a = r.rand() * TAU; x, y = px - math.cos(a) * pts[i][2], py - math.sin(a) * pts[i][3]
                    for _ in range(int(2.2 * max(pts[i][2], pts[i][3]))):
                        ix, iy = int(x - s.x0), int(y - s.y0)
                        if 0 <= ix < s.w and 0 <= iy < s.h and body[iy, ix] and who[iy, ix] == i: s.k[iy, ix] = k + dark - .5
                        a += r.uniform(-.5, .5); x += math.cos(a); y += math.sin(a)
        return body
    def grid(s, m, w=14, h=11, seed=1, jit=.25, wid=.25, wave=1.5, p=2.6, turn=0.0):
        """Places for stones laid in courses: rows a little uneven, no two stones the same width."""
        ys, xs = np.nonzero(m)
        if not len(xs): return []
        x0, x1, y0, y1 = xs.min() + s.x0 - w * 2, xs.max() + s.x0 + w * 2, ys.min() + s.y0 - h * 2, ys.max() + s.y0 + h * 2; r = np.random.RandomState(seed); out = []; j = 0; y = y0
        while y < y1:
            x = x0 - r.rand() * w
            while x < x1: q = w * r.uniform(1 - wid, 1 + wid); out.append((x + q / 2 + r.uniform(-jit, jit) * 3, y + h / 2 + wave * math.sin(x * .045 + j * .6) + r.uniform(-jit, jit) * 3, q / 2, h / 2, turn + r.uniform(-1, 1) * jit * .4, p)); x += q
            y += h; j += 1
        return out
    def ringed(s, cx, cy, r0, r1, h=9, w=13, seed=1, wid=.2, p=2.8):
        """Places for stones laid in rings round a middle."""
        rr = np.random.RandomState(seed); out = []; r = r0
        while r < r1:
            n = max(5, int(round(TAU * (r + h / 2) / w))); a0 = rr.rand() * TAU; ws = rr.uniform(1 - wid, 1 + wid, n); ws = ws / ws.sum() * TAU; a = a0
            for q in ws: mid = a + q / 2; out.append((cx + math.cos(mid) * (r + h / 2), cy + math.sin(mid) * (r + h / 2), (r + h / 2) * q / 2, h / 2., mid + math.pi / 2, p)); a += q
            r += h
        return out
    def scattered(s, m, a=(9, 14), b=(7, 10), n=20, seed=1, gap=1.15, p=2.4, turn=.5):
        """Places for single stones that lie about without touching."""
        ys, xs = np.nonzero(m); r = np.random.RandomState(seed); out = []
        if not len(xs): return out
        for _ in range(n * 30):
            i = r.randint(len(xs)); x, y, u, v = xs[i] + s.x0, ys[i] + s.y0, r.uniform(*a) / 2, r.uniform(*b) / 2
            if all(math.hypot((x - q[0]) / (u + q[2]), (y - q[1]) / (v + q[3])) > gap for q in out): out.append((x, y, u, v, r.uniform(-turn, turn), p))
            if len(out) >= n: break
        return out
    def hexes(s, m, r, ramp, k, seed=1, tones=(-.5, 0, 0, .5), joint=None, gap=1.2, share=.6, lit=1.0, dark=-1.0, at=(0, 0), flat=True):
        """Six-sided slabs, each whole; gives back who owns each pixel (-1: no slab)."""
        X, Y = s.X - at[0], s.Y - at[1]
        if not flat: X, Y = Y, X
        q = (2 / 3. * X) / r; t = (-1 / 3. * X + math.sqrt(3) / 3 * Y) / r; u = -q - t; a, b, c = np.round(q), np.round(t), np.round(u); da, db, dc = abs(a - q), abs(b - t), abs(c - u); i1 = (da > db) & (da > dc); i2 = ~i1 & (db > dc); a = np.where(i1, -b - c, a); b = np.where(i2, -a - c, b)
        cx, cy = r * 1.5 * a, r * (math.sqrt(3) / 2 * a + math.sqrt(3) * b); dx, dy = np.abs(X - cx), np.abs(Y - cy); edge = r * math.sqrt(3) / 2 - np.maximum(dy, dx * math.sqrt(3) / 2 + dy / 2); key = (a.astype(int) + 200) * 1000 + b.astype(int) + 200; u2, inv = np.unique(key, return_inverse=True); inv = inv.reshape(key.shape)
        body = edge > gap / 2.; tot = np.bincount(inv[body], minlength=len(u2)); ins = np.bincount(inv[body & m], minlength=len(u2)); body &= (ins >= tot * share)[inv]
        if joint is not None: s.put((grow(body, 2, True)) & ~body, *joint)
        t2 = np.array([tones[int(rnd(seed, i, 3) * len(tones))] for i in range(len(u2))]); s.put(body, ramp, k); s.k[body] += t2[inv[body]]; rimm = body & (edge <= gap / 2. + 1.0); up = ((Y - cy) < 0) | (((X - cx) < 0) & (np.abs(Y - cy) < r * .3))
        if not flat: up = ((X - cx) < 0) | (((Y - cy) < 0) & (np.abs(X - cx) < r * .3))
        s.k[rimm & up] += lit; s.k[rimm & ~up] += dark; return np.where(body, inv, -1)
    def planks(s, m, ramp, k, w=5, long=46, axis='x', seed=1, tones=(-.5, 0, 0, .5), nails=True, gap=(None, 1.0), at=0.0, wear=.0):
        """Boards laid along `axis`, their ends staggered; each its own shade, with a dark line between, a light upper edge and two nails at each end."""
        A, B = (s.X, s.Y) if axis == 'x' else (s.Y, s.X); j = np.floor((B - at) / w).astype(int); off = np.vectorize(lambda q: rnd(seed, q, 1) * long)(np.arange(j.min(), j.max() + 1))[j - j.min()]; u = A + off; i = np.floor(u / long).astype(int); fb = (B - at) - j * w; fa = u - i * long
        key = (j - j.min()) * 1000 + (i - i.min()); q, inv = np.unique(key, return_inverse=True); inv = inv.reshape(key.shape); t = np.array([tones[int(rnd(seed, c, 9) * len(tones))] for c in q]); s.put(m, ramp, k); s.k[m] += t[inv][m]
        line = m & (fb < 1.0); s.put(line, gap[0] or ramp, gap[1]); s.put(m & (fa < 1.0), gap[0] or ramp, gap[1]); s.add(m & (fb >= 1.0) & (fb < 2.0) & (fa >= 1), .5)
        if nails: c = m & (np.abs(fb - (w + 1) / 2.) < .6) & ((np.abs(fa - 3.) < .6) | (np.abs(fa - long + 2.) < .6)); s.k[c] = max(0.5, k - 2.5)
        if wear: g = s.n(9, seed + 3, 1); s.add(m & (g < wear) & (fb > 2) & (np.floor(u / 3).astype(int) % 2 == 0), -.5)
        return inv
    def bricks(s, m, ramp, k, w=8, h=4, seed=1, tones=(-.5, 0, 0, .5), joint=None, axis='x', herring=False):
        """Bricks: in courses, or laid herringbone."""
        X, Y = (s.X, s.Y) if axis == 'x' else (s.Y, s.X)
        if herring:                                                                                   # each brick 2 by 1 cells of h pixels, turned by turns
            a, b = np.floor(X / h).astype(int), np.floor(Y / h).astype(int); q = (a - b) % 4; hor = q < 2; bx = np.where(hor, a - q % 2, a); by = np.where(hor, b, b - (q == 2).astype(int) * 1); by = np.where(~hor & (q == 3), b, by); by = np.where(~hor & (q == 2), b - 1, by); u = X - bx * h; v = Y - by * h; key = (bx + 500) * 2000 + (by + 500) * 2 + hor
        else: j = np.floor(Y / h).astype(int); u0 = X + (j % 2) * w / 2.; i = np.floor(u0 / w).astype(int); u = u0 - i * w; v = Y - j * h; key = (j + 500) * 2000 + i + 500
        q2, inv = np.unique(key, return_inverse=True); inv = inv.reshape(key.shape); t = np.array([tones[int(rnd(seed, c % 977, c // 977) * len(tones))] for c in q2]); s.put(m, ramp, k); s.k[m] += t[inv][m]; j2 = m & ((u < 1) | (v < 1)); s.put(j2, *(joint or (ramp, k - 1.5))); s.add(m & ~j2 & (v < 2), .5); return inv
    def ripples(s, m, seed=1, step=9, d=(-.5, .5), wave=3.0, breaks=.45, slant=.12):
        """Lines the wind draws in sand: a dark one with a light one under it, broken here and there."""
        q = s.n(40, seed + 60) * wave * 6 + s.n(14, seed + 61) * wave; v = s.Y + s.X * slant + q; f = v - np.floor(v / step) * step; g = s.n(17, seed + 62, 1) > breaks; s.add(m & (f < 1) & g, d[0]); s.add(m & (f >= 1) & (f < 2) & g, d[1])
    def crack(s, m, x, y, a, n, seed=1, ramp=None, k=None, d=-1.5, lit=.5, fork=.06, bend=.45):
        """A crack that wanders from (x, y) in the direction a for n pixels, forking now and then."""
        r = np.random.RandomState(seed); todo = [(x, y, a, n)]; px = []
        while todo:
            x, y, a, n = todo.pop()
            while n > 0:
                ix, iy = int(math.floor(x - s.x0)), int(math.floor(y - s.y0))
                if 0 <= ix < s.w and 0 <= iy < s.h and m[iy, ix]: px.append((iy, ix))
                if r.rand() < .3: a += r.uniform(-bend, bend)
                if n > 10 and r.rand() < fork: todo.append((x, y, a + r.choice([-1, 1]) * r.uniform(.6, 1.2), n * .5))
                x += math.cos(a); y += math.sin(a); n -= 1
        q = s.none.copy()
        for c in px: q[c] = True
        if lit: s.add(shift(q, 0, 1) & m & ~q, lit)
        if ramp: s.put(q, ramp, k)
        else: s.add(q, d)
        return q
    def ruts(s, pts, m=None, apart=13, wide=2.6, d=-1.0, seed=1, breaks=.3, wob=3):
        """Two wheel ruts along a line."""
        D, T, Q = s.along(pts, wob, seed); m = s.on if m is None else m; q = np.abs(D - apart / 2.); g = s.n(15, seed + 70, 1) > breaks; s.add(m & (q < wide / 2.) & g, d); s.add(m & (q >= wide / 2.) & (q < wide / 2. + 1) & g & (D > apart / 2.), .5)
    def stamp(s, x, y, pat, A, B=None, flip=False, on=None, C=None):
        """A few pixels drawn by hand: rows parted by |, '.' nothing, 0 to 7 a step of ramp A, a to h one of ramp B, A to H one of ramp C. (x, y) is its middle at the foot."""
        rows = pat.split('|'); h = len(rows); w = max(len(q) for q in rows); x0 = int(x) - w // 2; y0 = int(y) - h + 1
        for j, q in enumerate(rows):
            for i, c in enumerate(q):
                if c == '.' or c == ' ': continue
                ix, iy = (x0 + (w - 1 - i if flip else i)) - s.x0, y0 + j - s.y0
                if not (0 <= ix < s.w and 0 <= iy < s.h) or (on is not None and not on[iy, ix]): continue
                if c == '-': s.k[iy, ix] -= 1 if s.r[iy, ix] >= 0 else 0; continue
                if c.isdigit(): s.r[iy, ix] = ID[A]; s.k[iy, ix] = int(c)
                elif c.islower(): s.r[iy, ix] = ID[B or A]; s.k[iy, ix] = ord(c) - 97
                else: s.r[iy, ix] = ID[C or A]; s.k[iy, ix] = ord(c) - 65
    def strew(s, m, pats, n, seed=1, A='stone', B=None, C=None, gap=9, inside=True):
        """The same small things strewn over m, never two close together. pats: patterns, or (pattern, A, B, C)."""
        ys, xs = np.nonzero(m); r = np.random.RandomState(seed + 500); got = []
        if not len(xs): return got
        for _ in range(n * 14):
            i = r.randint(len(xs)); x, y = xs[i] + s.x0, ys[i] + s.y0
            if any(abs(x - a) + abs(y - b) < gap for a, b in got): continue
            p = pats[r.randint(len(pats))]; q = p if isinstance(p, tuple) else (p, A, B, C); s.stamp(x, y, q[0], q[1], q[2] if len(q) > 2 else None, r.rand() < .5, m if inside else None, q[3] if len(q) > 3 else None); got.append((x, y))
            if len(got) >= n: break
        return got
    def mouth(s, pts, w0, w1, wob=3, seed=1):
        """Where a road runs out into a yard: a strip along pts, w0 wide at its start and w1 at its end."""
        D, T, Q = s.along(pts, wob, seed); L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])); return D <= (w0 + (w1 - w0) * np.clip(T / L, 0, 1)) / 2.0
    def tracks(s, pts, pat='-|-', every=7, apart=5, seed=1, on=None):
        """Footprints along a line, left and right by turns."""
        L = 0.0; k = 0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            l = math.hypot(bx - ax, by - ay) or 1.0; nx, ny = -(by - ay) / l, (bx - ax) / l
            while L < l: t = L / l; o = (apart / 2.) * (1 if k % 2 else -1); s.stamp(ax + (bx - ax) * t + nx * o, ay + (by - ay) * t + ny * o, pat, 'soil', on=s.on if on is None else on); L += every; k += 1
            L -= l
    def shade(s, m, d=-1.0): s.add(m, d)

    # ------------------------------------------------------------ what it is, and the picture
    def tiles(s, m, share=.5):
        """The tiles (from the one you board on) of which at least `share` lies in m."""
        tx0, ty0 = s.x0 // 16, s.y0 // 16; q = m.reshape(s.h // 16, 16, s.w // 16, 16).mean((1, 3)) >= share; ys, xs = np.nonzero(q); return {(int(x) + tx0, int(y) + ty0) for x, y in zip(xs, ys)}
    def kind(s, name, m, share=.5): s.kinds.setdefault(name, set()).update(m if isinstance(m, set) else s.tiles(m, share))
    def cells_of(s, t):
        """The pixels of these tiles."""
        m = s.none.copy()
        for x, y in t:
            a, b = x * 16 - s.x0, y * 16 - s.y0
            if 0 <= a < s.w and 0 <= b < s.h: m[b:b + 16, a:a + 16] = True
        return m
    def wet(s, m, name='water', share=.5, edge=5):
        """Real water (or lava) where m is, tile by tile: the paint stops short of it, so the game can draw its own bank and shore there. Gives back its pixels."""
        t = s.tiles(m, share); s.kind(name, t); c = s.cells_of(t); s.r[grow(c, edge, True)] = -1; return c
    @staticmethod
    def rows(t):
        """Tiles as [row, first, last] runs."""
        out = []
        for y in sorted({b for _, b in t}):
            xs = sorted(a for a, b in t if b == y); a = p = xs[0]
            for x in xs[1:] + [None]:
                if x is None or x != p + 1: out.append([y, a, p]); a = x
                p = x
        return out
    def image(s, open_=True):
        """(picture, its corner from the tile's corner). The open land's own ground has an alpha of 254 (open_): where a road runs through it the game lets the road show (Landing._open)."""
        on = s.r >= 0; k = np.clip(np.round(s.k * 2).astype(int), 0, None); k = np.minimum(k, 2 * LEN[np.where(on, s.r, 0)] - 2); a = np.zeros((s.h, s.w, 4), np.uint8); a[on, :3] = TAB[s.r[on], k[on]]; q = s.bare(); a[q, :3] = np.stack([s.was[2][q] >> 16, (s.was[2][q] >> 8) & 255, s.was[2][q] & 255], 1); a[on, 3] = 255; a[on & (s.r == ID[GRASS['sand' if s.zone == 'coast' else s.zone]]), 3] = 254 if open_ else 255; ys, xs = np.nonzero(on)
        if not len(xs): return Image.new('RGBA', (1, 1)), (0, 0)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; return Image.fromarray(a[y0:y1, x0:x1], 'RGBA'), (int(x0) + s.x0, int(y0) + s.y0)
