# 1.10.0: what the painters of the wild creatures share (art200_beasts.py, art200_birds.py, art200_small.py). The older half of the wild
# creatures (drawn for 0.92.0) painted again with the kit the enemies and the bosses are painted with (art170_kit2.py), each in the five
# looks its cards show. K = (A, B, C): a look's main, second and accent colors.
import sys
from art171_beasts import *
from art170_kit2 import SCALE
SP = side_poses(); INK = ['ink:0'] * 5
def R5(r): return [r + ':%d' % round(i * (len(RAMPS[r]) - 1) / 4) for i in range(5)] if isinstance(r, str) and ':' not in r else r
def far(c): c = R5(c); return [c[i] for i in (0, 0, 1, 2, 2)]
def deep(c): c = R5(c); return [c[i] for i in (0, 0, 1, 1, 2)]
def light(c): c = R5(c); return [c[i] for i in (1, 2, 3, 4, 4)]
# 1.17.0: a blow painted from the front or from behind (ACT, art171_beasts.py): how far the head moves, the pose for painters that take one, an open mouth
def YY(up=-2.4, hit=4.): return {None: 0, 'up': up, 'hit': hit}[ACT[0]]
def PA(): return P(**AP())
def maw(f, x, y, r):
    if not ACT[0]: return
    j = min(r * (1.0 if ACT[0] == 'up' else 1.55), G - 1.5 - y)      # never into the ground
    if j < 1: return
    f.plate([(x - r, y), (x + r - .4, y), (x + r * .72, y + j), (x - r * .8, y + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False); [f.px(x + s * r * .72 - .5, y + i, 'petal_white:4') for s in (-1, 1) for i in ((0, 1) if r > 2 else (0,))]
def figs(S): return Fig(S, (S - 64) / 2, S - 64)
def aeye(f, x, y, p=None, iris=None, big=False):
    """An animal's eye: dark with a glint, or with a colored iris if it means harm."""
    if p and p['shut']: f.line((x - 1, y + 1), (x + 1, y), 'ink:0'); return
    f.px(x, y, 'ink:0'); f.px(x + 1, y, 'ink:0'); f.px(x, y + 1, 'ink:0'); f.px(x + 1, y + 1, R5(iris)[4] if iris else 'ink:1'); f.px(x, y, 'petal_white:4') if not iris else f.px(x, y + 1, R5(iris)[3])
    if big: f.px(x, y - 1, 'ink:0'); f.px(x + 1, y - 1, 'ink:0')
def curl(f, c, r, w, r_, a0=200, turn=430, n=16, sx=1.):
    """A ram's horn: a thick curl, thinner toward its tip, ringed."""
    pts = []
    for i in range(n + 1): u = i / n; q = r * (1 - .72 * u); a = a0 + turn * u; pts.append((c[0] + math.cos(math.radians(a)) * q * sx, c[1] + math.sin(math.radians(a)) * q))
    for i in range(n): f.limb(pts[i], pts[i + 1], w * (1 - .6 * i / n), w * (1 - .6 * (i + 1) / n), r_, edge=i == 0)
    for i in range(1, n, 3): f.px(pts[i][0], pts[i][1], R5(r_)[1])
def antlers(f, b, h, r_, n=3, tips=None):
    """One antler from the side: the beam goes back, then up and forward, its tines standing up from it with air between them."""
    pts = [(b[0] - math.sin(i / 6 * 2.5) * h * .34 - (h * .05 * i / 6), b[1] - h * (i / 6)) for i in range(7)]
    for i in range(6): f.limb(pts[i], pts[i + 1], 1.25 - i * .12, 1.13 - i * .12, r_)
    for i in range(n): q = pts[1 + i * 4 // max(1, n - 1)] if n > 1 else pts[2]; t = (q[0] + 4.4 - i * .4, q[1] - h * .19 - 1.4); m = (q[0] + 3.4, q[1] - .8); f.limb(q, m, .85, .75, r_); f.limb(m, t, .75, .5, r_); tips and f.ball((t[0], t[1] - .6), 1.9, 1.6, tips)
    if tips: f.ball((pts[-1][0], pts[-1][1] - 1), 2.3, 1.9, tips)
def antler(f, b, s, h, r_, n=3, lean=-.3, tips=None):
    """One antler: a beam that sweeps back and up, and tines rising from it."""
    a = b; pts = [b]
    for i in range(1, 6): u = i / 5; pts.append((b[0] + s * (h * .42 * math.sin(u * 1.9)) + lean * h * u * .9, b[1] - h * u))
    for i in range(5): f.limb(pts[i], pts[i + 1], 1.35 - i * .16, 1.2 - i * .16, r_)
    for i in range(n): q = pts[1 + i]; t = (q[0] - s * (2.2 + i * .3) + (3.2 if lean else 0), q[1] - h * .24 - 1); f.limb(q, t, .95, .6, r_); tips and f.ball((t[0], t[1] - 1), 2.2, 1.9, tips)
    if tips: f.ball((pts[-1][0], pts[-1][1] - 1), 2.6, 2.2, tips)
def fringe(f, a, b, n, l, r_, sw=0):
    """Long hair hanging in locks from a to b."""
    for i in range(n): u = i / max(1, n - 1); x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u; k = l * (.8 + .3 * ((i * 7) % 3)); f.plate([(x - 2.6, y - 2), (x + 2.6, y - 2), (x + .8 + sw * .5, y + k), (x - .6 + sw * .5, y + k)], r_, n=(-.1, .2))
def tone(f, x, y, r_, d):
    """One pixel of a part a step lighter or darker, if it is that part that shows there."""
    X, Y = int(round((x + f.ox) * f.k)) + 4, int(round((y + f.oy) * f.k)) + 4
    if not (0 <= X < f.S and 0 <= Y < f.S) or not f.a[Y, X]: return
    c = [rgb(RAMPS[q.split(':')[0]][int(q.split(':')[1])]) for q in R5(r_)]; v = tuple(int(q) for q in f.im[Y, X])
    if v in c: i = max(1, min(4, c.index(v) + d)); f.px(x, y, c[i])
def fur(f, ra, rf, hb, cb, r_, k=1., sd=0, ang=(-1, 1)):
    """Strokes of hair over a body, lying back and down: they break the smooth shading up as a coat does."""
    n = int((rf[0] - ra[0] + hb + cb) / 3.2 * k)
    for j in range(5):
        for i in range(n):
            h = math.sin((i * 12.9 + j * 78.2 + sd) * 1.7) * 43758.5; h -= math.floor(h); u = (i + h * .9) / n; x = ra[0] - hb + (rf[0] + cb - ra[0] + hb) * u; w = hb + (cb - hb) * u; yc = ra[1] + (rf[1] - ra[1]) * min(1, max(0, (x - ra[0]) / max(1, rf[0] - ra[0]))); y = yc - w * .82 + j * w * .4 + h * 1.6
            d = 1 if (i + j) % 3 == 0 else -1; tone(f, x, y, r_, d); tone(f, x + ang[0], y + ang[1], r_, d); h > .5 and tone(f, x + ang[0] * 2, y + ang[1] * 2, r_, d)
def leafy(f, at, r_, k=1., n=5):
    for i in range(n): a = 200 + 140 * i / (n - 1); q = pol(at, a, 3.4 * k); f.plate([at, pol(q, a - 90, 1.5 * k), pol(at, a, 6.4 * k), pol(q, a + 90, 1.5 * k)], r_, n=(-.1, -.3))
def spire(f, b, a, l, w, r_):
    """A crystal: a six-sided spike with a lit face."""
    t = pol(b, a, l); q = pol(b, a, l * .7); c = R5(r_); f.plate([pol(b, a - 90, w * .8), pol(q, a - 90, w), t, pol(q, a + 90, w), pol(b, a + 90, w * .8)], c, n=(.25, .1)); f.plate([pol(b, a - 90, w * .7), pol(q, a - 90, w * .8), t, pol(b, a, 1)], [c[2], c[3], c[3], c[4], c[4]], edge=False)
LK = {}
for l_ in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art200_looks.txt')):
    n_, *g_ = [q.strip() for q in l_.strip().split('|')]
    if g_: LK[n_] = [[s.split('/')[v] for s in g_] for v in range(5)]
OLDSIZE = {}
def frames_of(side, front): return [side(p) for p in SP] + [front(0, -1), front(0, 1), front(1, -1), front(1, 1)]
def install(name, SET, size, fly=False):
    """The sheet with its five looks, and its giant, runt and alpha; the frame's size, the reach of its body and the box it fills go into data/creatures.json."""
    path = ROOT + 'data/creatures.json'
    for v, k in (('', 1.0), ('giant', 1.3), ('runt', .78), ('alpha', 1.755)):
        rows = []
        for K in LK[name]: SCALE[0] = k; fr = SET[name](K); SCALE[0] = 1.; rows.append(np.concatenate(fr if fly else grounded(fr), 1))
        Image.fromarray(np.concatenate(rows, 0)).save(ROOT + ('assets/creatures/%s.png' % name if not v else 'assets/creatures/sized/%s_%s.png' % (name, v)))
        if v: continue
        S = rows[0].shape[0]; a = np.any([r[:, i * S:i * S + S, 3] > 0 for r in rows for i in range(6)], 0); ys, xs = np.where(a); import fcntl; lock = open('/tmp/art200.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX); E = json.load(open(path))
        for e in E:
            if e['id'] == name:
                if 'body' not in e: e['body'] = {32: 5.0, 48: 8.0, 64: 12.0}.get(e['size'], 12.0)
                e['size'] = S; e['box'] = [int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1]; print(name, S, e['box'], e['body'])
        json.dump(E, open(path, 'w')); lock.close()
def main(SET, fly=()):
    a = [q for q in sys.argv[1:] if q in SET] or [n for n in SET]
    if 'view' in sys.argv:                                            # each: standing, two steps, the wind-up, the strike, hurt, coming, going
        T = 84; k = 2; cols = 2; im = Image.new('RGB', (cols * 8 * T * k // 1, ((len(a) + cols - 1) // cols) * T * k), (96, 150, 74))
        for j, n in enumerate(a):
            fr = SET[n](LK[n][0]); fr = fr if n in fly else grounded(fr)
            for i, q in enumerate((0, 2, 3, 9, 7, 8, 11, 13)): t = Image.fromarray(fr[q]); t = t.resize((t.width * k, t.height * k), 0); im.paste(t, ((j % cols) * 8 * T * k + i * T * k + (T * k - t.width) // 2, (j // cols) * T * k + T * k - t.height), t)
        im = im.resize((im.width * 3 // 4, im.height * 3 // 4), Image.LANCZOS) if im.width > 2000 else im; im.save('/tmp/v.png'); print(im.size)
    elif 'looks' in sys.argv:
        T = 84; k = 1; im = Image.new('RGB', (5 * T * 4, (len(a) + 3) // 4 * T), (96, 150, 74))
        for j, n in enumerate(a):
            for v in range(5): f = SET[n](LK[n][v]); f = f if n in fly else grounded(f); t = Image.fromarray(f[0]); im.paste(t, ((j % 4) * 5 * T + v * T + (T - t.width) // 2, j // 4 * T + T - t.height), t)
        im.save('/tmp/v.png')
    else: [install(n, SET, 0, n in fly) for n in a]
def _quiet(fn):
    def w(*a, **k): fn(*a, **k)
    return w
for _n in ('limb', 'ball', 'plate'): setattr(Fig, _n, _quiet(getattr(Fig, _n)))      # (their masks are not wanted here, and get in the way of "and")
