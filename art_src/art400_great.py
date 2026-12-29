"""1.28.0: the bosses, modeled in one piece like everything else (art400_clay.py), three times as large: the great beasts, the lords of the zones, the chiefs.

Each starts from the body of its own kind (art400_quads, _birds, _bugs, _walkers, _soft) and gets what is its own. What makes a big one read as big is what lies on it: fur in tufts
that stand off the body (fur), scales, cracks, moss, what has been stuck into it over the years. All of that is fixed to the bones (Pelt), so it moves with them and does not crawl.

  python3 art400_great.py look <name> [act]     its five sides, or an act's pictures, to /tmp/clay/great.png
"""
import math, sys
from art400_wild_defs import *
from art400_quads import _smooth
from art400_clay import _scene
import art400_birds as BI, art400_bugs as BU, art400_walkers as WA, art400_soft as SO, art400_folk as FO, art400_foes as FE

# ==================================================================== what lies on a body
_pelts = {}
def skin(b, n, seed, frame, keep, group=None, part=None):
    """n spots on the body's own skin, found once (in the pose it has when first asked) and kept in the measures of `frame`: [(where, which way the skin faces there)].
    part: only on the trunk, the head, the legs or the tail (b.parts), so that what grows there is fixed to the right bone."""
    key = (b.o['name'], seed); m = b.m
    if key not in _pelts:
        g = b.g if group is None else group; lo, hi = b.parts[part] if part else (0, len(m.q)); S = [i for i, q in enumerate(m.q) if q['op'] == ADD and q['g'] == g]; Q, *_ = _only(m, S); mine = np.array([lo <= i < hi for i in S]); idx = np.arange(len(Q)); own = np.nonzero(mine)[0]; rng = np.random.RandomState(seed); w = np.array([max(.1, q[23]) ** 2 for q in Q[own]]); w /= w.sum(); out = []; tries = 0
        d = lambda p, L=idx: _scene(Q, L, len(L), float(p[0]), float(p[1]), float(p[2]))[0]
        while len(out) < n and tries < n * 80:
            tries += 1; q = Q[own[rng.choice(len(own), p=w)]]; v = unit(rng.randn(3)); p = V(q[24:27]) + v * q[23] * 1.4
            for _ in range(16):                                      # from outside straight in, to the skin
                e = d(p)
                if e < .05: break
                p = p - v * max(e, .03)
            if d(p) > .3 or (part and d(p, own) > .7): continue
            e = .08; N = unit(V(d(p + V(e, 0, 0)) - d(p - V(e, 0, 0)), d(p + V(0, e, 0)) - d(p - V(0, e, 0)), d(p + V(0, 0, e)) - d(p - V(0, 0, e)))); lp = frame.R.T @ (p - frame.at); ln = frame.R.T @ N
            if keep(lp, ln) and all(np.linalg.norm(lp - o[0]) > 1.0 for o in out): out.append((lp, ln))
        _pelts[key] = out
    return _pelts[key]
def _only(m, S):
    """The numbers of some of a figure's shapes, in its own space."""
    M = Model(); M.mats = list(m.mats); M.q = [m.q[i] for i in S]; return M.rows(0, 0)
def fur(b, n, L, r=.8, mat='hide', flow=(-1, -.25, 0), seed=1, frame=None, keep=lambda p, q: True, stand=.28, tip=.16, k=.5, group=None, jitter=.5, part='trunk'):
    """Tufts of fur: each grows out of the skin and lies along `flow` (in the frame's own measures), standing a little off it."""
    frame = b.T if frame is None else frame; rng = np.random.RandomState(seed + 99); m = b.m; g = b.g if group is None else group
    for p, q in skin(b, n, seed, frame, keep, group, part):
        f = V(flow(p)) if callable(flow) else V(flow); l = L * (1 + (rng.rand() - .5) * jitter); d = f - q * f.dot(q); d = unit(unit(d) + q * stand + rng.randn(3) * .10); m.limb(g, frame.p(*(p - q * r * .5)), frame.p(*(p + d * l)), r, tip, mat, k=k)
_sockets = {}
def eyes(b, x, y, z=None, r=.9, F=None, mat='eye', brow=1.0, out=.72, up=.12, pupil=.42, lid='hide', deep=True, slit=False, k=None, group=None, forward=.55):
    """Eyes in the round, for a face large enough to have them: a ball set into its own shadow, a pupil, and over it a brow that comes down toward the nose (brow: how angry; 0 none).
    x, y: where on the side of the head (for a head of the usual size); the ball is set into the skin there, wherever that is."""
    k = b.o.get('hs', 1.) if k is None else k; x, y, r = x * k, y * k, r * k; m = b.m; F = F or b.HF; f0 = m.f; shut = b.p.get('shut'); key = (b.o['name'], round(x, 2), round(y, 2))
    if key not in _sockets:
        g = b.g if group is None else group; Q, *_ = _only(m, [i for i, q in enumerate(m.q) if q['op'] == ADD and q['g'] == g]); L = np.arange(len(Q)); d = lambda p: _scene(Q, L, len(L), *(float(v) for v in F.p(*p)))[0]; c = V(x, y, 14.)
        for _ in range(60):
            e = d(c)
            if e < .04 or c[2] < 0: break
            c = c - V(0, 0, max(e * .8, .04))
        e = .1; n = unit(V(d(c + V(e, 0, 0)) - d(c - V(e, 0, 0)), d(c + V(0, e, 0)) - d(c - V(0, e, 0)), d(c + V(0, 0, e)) - d(c - V(0, 0, e)))); _sockets[key] = (c, n)
    c0, n0 = _sockets[key]; m.on(F)
    for s in (1, -1):
        c = c0 * V(1, 1, s); n = unit(n0 * V(1, 1, s) + V(forward, up * .5, 0))
        if deep: m.paint(None, c, (r * 1.8, r * 1.45, r * 1.5), 'sock', only=lid)
        if not shut: g = m.group(); m.ball(g, c - n * r * .20, r, mat); pupil > 0 and m.paint(g, c + n * r * .82, (r * pupil, r * (pupil if not slit else .95), r * pupil), 'pupil', only=mat)
        if brow is not None: t_ = unit(np.cross(n, V(0, 1, 0))) * -s; m.limb(m.group() if not shut else b.g, c + n * r * .30 + t_ * r * 1.35 + V(0, r * (.85 - .55 * brow), 0), c + n * r * .10 - t_ * r * 1.45 + V(0, r * (.95 + .45 * brow), 0), r * .60, r * .46, lid, k=.4)
    m.on(f0)
def spots(b, n, r, mat, seed=2, frame=None, keep=lambda p, q: True, only='hide', part='trunk'):
    frame = b.T if frame is None else frame; rng = np.random.RandomState(seed + 7)
    for p, q in skin(b, n, seed, frame, keep, None, part): s = r * (.6 + rng.rand() * .9); b.m.paint(None, frame.p(*p), (s, s * (.7 + rng.rand() * .5), s), mat, only=only)
def moss(b, n, r, mat='moss', seed=5, frame=None, keep=lambda p, q: q[1] > .5, k=.8, part='trunk'):
    """Cushions of moss on what looks up."""
    frame = b.T if frame is None else frame; rng = np.random.RandomState(seed + 3)
    for p, q in skin(b, n, seed, frame, keep, None, part): s = r * (.6 + rng.rand() * .8); b.m.ball(b.g, frame.p(*(p - q * s * .3)), (s, s * .55, s), mat, k=k, R=frame.R)
def stuck(b, at, to, l, r=.42, mat='shaft', head=None, fletch=None, frame=None):
    """Something that was thrown at it and stayed: a spear, an arrow, a bone. at: where it went in; to: which way it sticks out."""
    f = b.T if frame is None else frame; m = b.m; a = f.p(*at); d = f.d(*unit(V(to))); g = m.group(); m.limb(g, a - d * 1.0, a + d * l, r, r, mat)
    if fletch:
        s = unit(np.cross(d, V(0, 0, 1)) + 1e-6)
        for q in (1, -1): m.ball(m.group(), a + d * (l - .8) + s * q * .7, (.35, 1.1, .8), fletch, R=rot(math.degrees(math.atan2(d[1], d[0])) - 90))
    return a + d * l
def scar(b, a, c, w=.32, mat='scar', frame=None, only='hide'):
    f = b.HF if frame is None else frame; k = b.o.get('hs', 1.) if frame is None else 1.; b.m.paintlimb(None, f.p(*(V(a) * k)), f.p(*(V(c) * k)), w, w * .7, mat, only=only)


# ==================================================================== the great beasts
def bristleback(b):
    """Old Bristleback: a boar as large as a cart. Thistles have grown along his back for thirty years, and hunters have left things in it."""
    m = b.m; fur(b, 84, 3.0, .85, 'hide', (-1, -.5, 0), 1, keep=lambda p, q: p[1] > -4.5 and abs(q[2]) > .25, stand=.22)
    fur(b, 26, 3.2, .8, 'under', (-.5, -1, 0), 2, keep=lambda p, q: p[1] < -3.5 and -5 < p[0] < 8 and q[1] < .1, stand=.10)
    g = m.group(); P = back_line(b, -.9, .16, .98, 14); m.chain(g, P, [1.5, 2.3, 2.8, 3.0, 3.0, 2.9, 2.8, 2.6, 2.4, 2.1, 1.8, 1.5, 1.2, .9, .8], 'leaf2')
    for z in (0, .9, -.9, 1.8, -1.8): ridge(b, [q + V(0, -.3 - abs(z) * .5, z * 1.3) for q in P], 13, (lambda u, z=z: (7.4 - 5.0 * abs(u - .38)) * (1 - abs(z) * .16)), 3.0, 'leaf', r=.95, side=z * .55, k=.25, group=g, seed=40 + int(z * 10), tip=.14)
    for i, z, h in ((2, 1.1, 6.6), (4, -1.4, 8.4), (6, 1.5, 7.6), (9, -.8, 6.2), (11, 1.0, 5.0)):
        c = P[i] + V(-2.2, h, z * 2.2); q = m.group(); m.limb(q, P[i], c, .55, .5, 'leaf2'); m.ball(q, c, (1.5, 1.4, 1.5), 'leaf2', k=.4); [m.limb(m.group(), c + V(math.cos(a) * .6, .8, math.sin(a) * .6), c + V(math.cos(a) * 1.5, 3.0, math.sin(a) * 1.5), .52, .3, 'bloom') for a in np.linspace(0, TAU, 7)[:-1]]; m.ball(m.group(), c + V(0, 1.6, 0), (.9, 1.3, .9), 'bloom')
    e = stuck(b, (-2.0, 7.0, 3.6), (-.35, .8, .45), 11.0, .45, 'shaft'); m.ball(m.group(), e, (.9, .9, .9), 'shaft'); stuck(b, (3.5, 7.4, -3.0), (-.1, .9, -.4), 8.0, .36, 'shaft', fletch='rag')
    fur(b, 40, 2.6, .75, 'hide', (-1, .1, 0), 3, frame=b.HF, part='head', keep=lambda p, q: p[0] < 1.6 and q[1] > -.7 and not (p[1] > 2.4 and abs(p[2]) > 2.0), stand=.32); fur(b, 12, 2.6, .7, 'under', (-.4, -1, 0), 4, frame=b.HF, part='head', keep=lambda p, q: q[1] < -.6 and p[0] < 6, stand=.05)
    H = b.HF; eyes(b, 5.4, 2.2, None, 1.0, brow=.9); [scar(b, (6.8 + i * 1.2, 3.4 - i * .4, 2.6), (7.6 + i * 1.2, -.4 - i * .3, 3.6), .30) for i in range(3)]
    q = m.group(); m.ring(q, H.p(12.9, -3.7, 0), 1.3, 1.3, .34, 'ring', R=H.R @ rot(90, 90)); [m.paint(None, H.p(12.9, -1.0, .9 * s), (.7, .62, .45), 'pupil', only='snout') for s in (1, -1)]      # the ring somebody once led him by

def teeth(b, row, r=.42, l=1.3, mat='fang', F=None, up=False):
    """Teeth along the jaw, both sides: row is where each stands."""
    F = F or b.HF; k = b.o.get('hs', 1.)
    for (x, y, z) in [V(q) * k for q in row]:
        for s in (1, -1): b.m.limb(b.m.group(), F.p(x, y, z * s), F.p(x + .15, y + (l if up else -l), z * s * .96), r, .14, mat)
def cracks(b, lines, mat='crack', w=.34, F=None, only='hide'):
    """Glowing cracks: each a crooked line on the skin, both sides alike but not the same."""
    F = F or b.T; rng = np.random.RandomState(9)
    for L in lines:
        for s in (1, -1):
            P = [V(q) * V(1, 1, s) + rng.randn(3) * V(.25, .25, 0) for q in L]
            for a, c in zip(P, P[1:]): b.m.paintlimb(None, F.p(*a), F.p(*c), w * 1.4, w, mat, only=only)
def flames(b, pts, n, h, mat='ghost', r=1.0, lean=1.2, seed=3):
    """Fire that stands along a line and moves: a mane, a crest."""
    m = b.m; g = m.group(); rng = np.random.RandomState(seed); P = spline(pts, n * 3); t = b.p.get('t', 0.)
    for i in range(n): c = P[int((i + .5) / n * (len(P) - 1))]; w = math.sin(TAU * (t * 2 + rng.rand())); H = (h(i / n) if callable(h) else h) * (.75 + rng.rand() * .5) * (1 + .16 * w); z = (rng.rand() - .5) * 1.8; m.chain(g, [c + V(0, -.6, z * .5), c + V(-lean * .4 + w * .4, H * .55, z), c + V(-lean + w * .9, H, z * 1.2)], [r, r * .66, .16], mat, k=.6, kin=.5)
    return g

def matriarch(b):
    """The Hyena Matriarch: her mane is stiff with red clay, and she wears the teeth of whatever laughed last."""
    m = b.m; fur(b, 60, 2.2, .62, 'hide', (-1, -.35, 0), 1, keep=lambda p, q: abs(q[2]) > .2, stand=.16); spots(b, 26, 1.0, 'spot', 2, keep=lambda p, q: abs(q[2]) > .3 and p[1] > -3.5); P = back_line(b, -.8, -.05, .92, 12); g = m.group(); m.chain(g, P, [1.7, 1.9, 1.9, 1.8, 1.7, 1.5, 1.3, 1.1, .9, .8, .7, .6, .5], 'mane')
    for z in (0, .8, -.8): ridge(b, [q + V(0, -.2 - abs(z) * .4, z * 1.1) for q in P], 15, lambda u: 5.0 - 3.4 * u, 1.5, 'mane', r=.72, side=z * .5, k=.2, group=g, seed=30 + int(z * 10), tip=.12)
    [m.paint(b.g, b.S + V(-.6, 2.0, 3.4 * s), (3.0, 1.6, 2.0), 'war', only='hide') for s in (1, -1)]; A, E = b.N; c = lerp(A, E, .30); d = unit(E - A); R = rot(math.degrees(math.atan2(d[1], d[0])) - 90); r_ = m.group(); m.ring(r_, c, 4.3, 4.0, .38, 'cord', R=R)
    for i in range(9): a = math.radians(-100 + i * 25); q = c + R @ V(-math.sin(a) * 0 + math.cos(a) * 4.4, 0, math.sin(a) * 4.1); m.limb(m.group(), q, q + V(.5, -1.9 - (i % 3) * .5, 0), .52, .15, 'fang')
    m.paint(None, b.HF.p(6.2, -1.6, 0), (2.8, 2.3, 2.9), 'spot', only='hide'); socks(b, 'spot', 2.6); eyes(b, 2.3, 1.2, None, .82, brow=.9); teeth(b, ((5.6, -1.7, 1.2), (4.6, -1.8, 1.5), (3.6, -1.7, 1.8)), .34, 1.1); fur(b, 16, 1.6, .5, 'hide', (-1, .1, 0), 3, frame=b.HF, part='head', keep=lambda p, q: p[0] < .6, stand=.3); [scar(b, (3.4 + i * .9, 1.7 - i * .3, 1.0), (3.8 + i * .9, -.6, 2.0), .24) for i in range(3)]
def gravejaw(b):
    """Gravejaw: a hound of bones that dug itself out, its own headstone still on its back, a cold fire where its heart was."""
    m = b.m; g = b.g; P = back_line(b, -1.0, 0., 1., 16); t = b.p.get('t', 0.); [m.ball(g, q, (.95, .85, 1.0), 'hide', k=.15) for q in P]; [m.limb(g, q, q + V(-.7, 1.9 - i * .05, 0), .55, .16, 'hide', k=.25) for i, q in enumerate(P)]
    for i in range(8): x = 7.2 - i * 1.65; q = m.group(); [m.chain(q, [b.T.p(x, 2.4, .3 * s), b.T.p(x + .3, 1.3, 3.0 * s), b.T.p(x + .8, -1.6, 3.4 * s), b.T.p(x + 1.4, -3.9 + i * .22, 1.4 * s)], [.62, .60, .52, .30], 'hide', kin=.25) for s in (1, -1)]
    m.ball(m.group(), b.T.p(1.6, -.4, 0), (5.6, 2.3 + .2 * math.sin(TAU * t * 2), 1.9), 'ghost'); m.limb(g, b.S + V(1.5, 1.4, 2.4), b.S + V(-1.6, 3.6, 1.2), 1.0, .7, 'hide', k=.3); m.limb(g, b.S + V(1.5, 1.4, -2.4), b.S + V(-1.6, 3.6, -1.2), 1.0, .7, 'hide', k=.3)
    for top, kn, ank, foot in b.joints: [m.ball(g, c, r, 'hide', k=.25) for c, r in ((top, 1.75), (kn, 1.45), (ank, 1.15))]
    A, E = b.N; flames(b, [E + V(-1.6, 2.2, 0), lerp(A, E, .4) + V(-1.2, 1.8, 0), A + V(-2.4, 2.6, 0), b.S + V(-3.0, 3.4, 0)], 13, lambda u: 6.0 - 2.4 * u, 'ghost', .95, 2.6)
    q = m.group(); R = b.R @ rot(9, 0, 4); c = b.T.p(-4.6, 6.4, 0); m.box(q, c, (1.5, 4.0, 3.2), 'stone', R=R, r=.5); m.ball(q, c + R @ V(0, 3.6, 0), (1.5, 2.2, 3.2), 'stone', R=R); [m.shade(q, c + R @ V(1.6 * e, 2.6 - i * 1.5, 0), (.5, .26, 1.9 - .3 * i), -1, R=R) for i in range(3) for e in (1, -1)]; [m.shade(q, c + R @ V(x, 1.6 - i * 1.4, 3.3 * s), (1.0, .26, .5), -1, R=R) for i in range(3) for s in (1, -1) for x in (0,)]; [m.ball(m.group(), c + R @ V(x, -3.2, z), (1.5, .8, 1.3), 'moss', R=R) for x, z in ((1.2, 1.8), (-1.2, -1.6), (.8, -2.2), (-1.0, 2.2))]
    H = b.HF; j = b.p['jaw']; k = m.group(); m.on(H); m.ball(k, (0, .8, 0), (3.6, 3.1, 3.2), 'hide'); m.box(k, (4.6, .0, 0), (3.6, 1.7, 1.75), 'hide', k=1.2, r=1.0); m.ball(k, (7.6, .5, 0), (1.3, 1.3, 1.4), 'hide', k=.8); [m.cut(k, (1.7, 1.0, 2.6 * s), (1.35, 1.25, 1.5), 'dark') for s in (1, -1)]; [m.cut(k, (8.6, .9, .6 * s), (.7, .5, .35), 'dark') for s in (1, -1)]; [m.limb(k, (-1.4, 2.8, 1.8 * s), (-3.0, 6.0, 2.3 * s), 1.1, .2, 'hide', k=.6) for s in (1, -1)]; [m.ball(m.group(), (1.5, 1.0, 2.1 * s), .72, 'ghost') for s in (1, -1)]
    l = m.group(); d = rot(-6 - 24 * j); m.on(Frame(H.p(.4, -1.6, 0), H.R @ d)); m.limb(l, (0, 0, 0), (7.2, -.6, 0), 1.35, 1.15, 'hide'); [m.limb(l, (.2, -.2, 1.5 * s), (6.6, -.4, 1.0 * s), .85, .7, 'hide', k=.6) for s in (1, -1)]; [m.limb(m.group(), (2.0 + i * 1.25, .2, 1.1 * s), (2.1 + i * 1.25, 1.75, 1.05 * s), .42, .14, 'fang') for i in range(4) for s in (1, -1)]; m.on(H); [m.limb(m.group(), (2.6 + i * 1.3, -1.3, 1.45 * s), (2.7 + i * 1.3, -3.1 + (i == 3) * -.5, 1.4 * s), .46, .14, 'fang') for i in range(4) for s in (1, -1)]; m.on(None)
def hollow(b):
    """The Hollow Stag: the oldest tree in the wood lies down in it. There is nothing between its ribs but the light it goes by."""
    m = b.m; g = b.g; t = b.p.get('t', 0.); M = b.M; fur(b, 44, 2.6, .6, 'hide', (-1, -.6, 0), 1, keep=lambda p, q: abs(q[2]) > .25 and not (-5.4 < p[0] < 2.6 and p[1] < 1.6), stand=.14)
    for s in (1, -1): m.cut(g, M + V(-.4, -.4, 4.4 * s), (5.4, 3.7, 3.2), 'dark', k=.3)
    m.ball(m.group(), M + V(-.4, -.3, 0), (4.8, 3.0, 1.7), 'ghost'); m.ball(m.group(), M + V(.8 + .6 * math.sin(TAU * t), -.2 + .5 * math.cos(TAU * t), 0), (1.4, 1.4, 2.3), 'ghost2')
    for i in range(6): x = 3.5 - i * 1.75; q = m.group(); [m.chain(q, [M + V(x, 3.0, 1.0 * s), M + V(x + .1, 1.2, 3.3 * s), M + V(x + .4, -1.8, 3.2 * s), M + V(x + .9, -3.8, 1.2 * s)], [.55, .56, .5, .34], 'bone', kin=.25) for s in (1, -1)]
    k = m.group(); P = back_line(b, -.5, .02, 1.0, 11); rng = np.random.RandomState(4); m.chain(k, P, [1.7, 2.1, 2.3, 2.4, 2.4, 2.4, 2.4, 2.3, 2.1, 1.8, 1.4, 1.0], 'moss')
    for i in range(26): c = P[rng.randint(0, 11)] + V(rng.rand() * 1.6 - .8, -.4, (rng.rand() - .5) * 4.4); l = 1.8 + rng.rand() * 2.8; m.limb(k, c, c + V(-.6, -l, np.sign(c[2] - P[0][2] + 1e-6) * .9), .9, .22, 'moss', k=.6)
    for i, z in ((2, 1.2), (5, -1.0), (8, .9)): c = P[i] + V(0, 1.2, z); q = m.group(); m.limb(m.group(), c, c + V(-.3, 1.6, 0), .5, .45, 'bone'); m.ball(q, c + V(-.3, 2.0, 0), (1.5, .95, 1.5), 'cap'); m.cutbox(q, c + V(-.3, 1.0, 0), (3, .8, 3))
    H = b.HF; m.on(H); m.paint(None, (2.4, 0, 0), (7, 4.4, 4.2), 'bone', only='hide'); m.paint(None, (2.4, 0, 0), (7, 4.4, 4.2), 'bone', only='face'); m.on(None); hk = b.o['hs']; m.on(H); m.on(None); eyes(b, 1.6, .7, None, .72, mat='ghost2', brow=None, lid='bone', pupil=0.); m.on(H); [m.paint(None, (6.6 * hk, -.6 * hk, .7 * hk * s), (.8, .5, .5), 'dark') for s in (1, -1)]; m.on(None)
    antlers(b, 15.5, 5, 'horn', r=.95, back=.42, tine=.40, spread=1.25); m.on(b.HU); [m.chain(m.group(), [V(-4.0 + i * 1.3, 8.6 + i * 1.1, s * (4.4 + i * .7)), V(-4.4 + i * 1.3, 6.4 + i * 1.1, s * (4.6 + i * .7) + .4 * math.sin(TAU * t + i)), V(-4.2 + i * 1.3, 4.6 + i * 1.3, s * (4.5 + i * .7) + .8 * math.sin(TAU * t + i))], [.62, .5, .16], 'moss') for s in (1, -1) for i in range(3)]; m.on(None)
    [m.paint(b.g, p + V(.4, 1.8, 0), (3, 4.6, 2.2), 'dark2', only='hide') for p in b.paws]
def snapjaw(b):
    """Old Snapjaw: half of it is turtle and half is bog. Reeds have taken root on the shell."""
    m = b.m; tk = b.p.get('tuck', 0.); shell(b, (13.4, 9.4, 10.4), y=1.2, plates=False); c = b.sc; r = b.sr; g = b.sg
    for z, h in ((0, 3.6), (.52, 3.0), (-.52, 3.0)):
        for i, x in enumerate((-10.2, -6.4, -2.4, 1.8, 5.8, 9.4)): y = math.sqrt(max(0, 1 - (x / r[0]) ** 2 - z * z)) * r[1]; q = c + b.R @ V(x, y - .9, z * r[2]); d = b.R @ unit(V(x / r[0] ** 2 - .035, y / r[1] ** 2 + .02, z / r[2])); m.limb(g, q, q + d * h, 2.5, .35, 'shell', k=.9)
    rng = np.random.RandomState(6)
    for i in range(34): a = rng.rand() * TAU; u = rng.rand() ** .5 * .82; x, z = math.cos(a) * u, math.sin(a) * u; y = math.sqrt(max(0, 1 - x * x - z * z)); m.ball(g, c + b.R @ V(x * r[0], y * r[1] - .2, z * r[2]), (1.6 + rng.rand(), .8, 1.5 + rng.rand()), 'moss', k=.7)
    for i in range(20): a = TAU * i / 20; q = c + b.R @ V(math.cos(a) * r[0] * .98, -.3, math.sin(a) * r[2] * .98); m.limb(m.group() if i % 3 == 0 else g, q, q + V(0, -2.4 - rng.rand() * 2.6, 0), .8, .2, 'moss', k=.5)
    t = b.p.get('t', 0.)
    for x, z, h in ((-3.6, 2.6, 9.6), (-5.0, 1.0, 11.0), (-2.6, -1.4, 8.4), (3.4, 2.8, 8.8), (4.6, -1.8, 10.2)): q = c + b.R @ V(x, r[1] * .82, z); s = V(math.sin(TAU * t + x) * .5, 0, 0); e = q + V(-.6, h, 0) + s; k = m.group(); m.limb(k, q, e, .38, .34, 'reed'); m.limb(m.group(), e - V(0, 1.0, 0), e + V(0, 1.6, 0), .82, .72, 'tail'); m.limb(k, q, q + V(1.6, h * .62, .8) + s * .6, .5, .12, 'reed')
    fz = [p for p in b.paws]; spots(b, 0, 1, 'dark2'); H = b.HF; hk = b.o['hs']; j = b.p['jaw']; m.on(H); q = m.group(); m.ball(q, (3.6 * hk, .5 * hk, 0), (2.5 * hk, 1.7 * hk, 1.75 * hk), 'beak'); m.limb(q, (4.8 * hk, .3 * hk, 0), (5.9 * hk, -2.1 * hk, 0), 1.2 * hk, .25, 'beak', k=1.0); m.cutbox(q, (0, 0, 0), (2.1 * hk, 9, 9)); l = m.group(); m.limb(l, (1.0 * hk, -1.5 * hk, 0), (4.6 * hk, -1.9 * hk - j * 2.6 * hk, 0), 1.35 * hk, .7 * hk, 'beak'); j > .3 and m.ball(m.group(), (3.0 * hk, -1.0 * hk - j * hk, 0), (1.8 * hk, .8 * hk * j, 1.1 * hk), 'maw'); m.on(None); eyes(b, 1.5, 1.2, None, .66, brow=.8, lid='skin'); fur(b, 30, 1.3, .9, 'skin', (-1, 0, 0), 7, frame=b.HF, part='head', keep=lambda p, q: p[0] < 1.4 * hk, stand=.1, tip=.5); [m.ball(m.group(), H.p(-1.6 - i * 1.6, 2.6 - i * .4, z), (.8, .7, .8), 'shell') for i in range(2) for z in (1.4, -1.4, 0)]
def walker(b):
    """The Ossuary Walker: a thing on legs too long for it, that carries a lamp in a cage and what is left of a shroud."""
    m = b.m; g = b.g; P = back_line(b, -1.0, 0., 1., 14); t = b.p.get('t', 0.); [m.ball(g, q, (1.0, .9, 1.05), 'hide', k=.15) for q in P]; [m.limb(g, q, q + V(-.5, 2.8 - abs(i - 6) * .12, 0), .6, .14, 'hide', k=.25) for i, q in enumerate(P)]
    for i in range(8): x = 7.4 - i * 1.8; q = m.group(); [m.chain(q, [b.T.p(x, 2.2, .3 * s), b.T.p(x + .3, 1.0, 3.2 * s), b.T.p(x + .6, -2.4, 3.5 * s), b.T.p(x + 1.0, -5.0 + i * .2, 1.6 * s)], [.66, .62, .54, .3], 'hide', kin=.25) for s in (1, -1)]
    rag = m.group(); rng = np.random.RandomState(5)
    for i in range(13): x = 7.0 - i * 1.15; z = (-1) ** i * (.6 + rng.rand() * 1.6); l = 5.0 + rng.rand() * 5.0; w = math.sin(TAU * (t + i * .17)) * .7; m.chain(rag, [b.T.p(x, -1.6, z), b.T.p(x - .3, -4.6, z) + V(w * .4, 0, 0), b.T.p(x - .6, -4.4 - l, z) + V(w, 0, 0)], [1.0, .85, .2], 'rag', k=.6, kin=.5)
    for top, kn, ank, foot in b.joints: [m.ball(g, c, r, 'hide', k=.3) for c, r in ((top, 1.8), (kn, 1.7), (ank, 1.25))]
    a = math.radians(b.p.get('cage', 0.) + 5. * math.sin(TAU * t)); T_ = b.T.p(-.6, -4.0, 0); d = V(math.sin(a), -math.cos(a), 0); R = rot(math.degrees(a)); L = 6.4; [m.ball(m.group(), T_ + d * (1.0 + i * 1.3), (.55, .8, .45) if i % 2 else (.45, .8, .55), 'iron', R=R) for i in range(5)]; c = T_ + d * (L + 4.4); q = m.group(); m.cone(q, c + R @ V(0, 3.6, 0), .55, 3.0, 1.6, 'iron', R=R); m.cone(q, c + R @ V(0, -3.6, 0), .55, 2.6, 3.0, 'iron', R=R); [m.limb(q, c + R @ V(math.cos(e) * 2.8, 3.4, math.sin(e) * 2.8), c + R @ V(math.cos(e) * 2.8, -3.4, math.sin(e) * 2.8), .42, .42, 'iron') for e in np.linspace(0, TAU, 9)[:-1]]; f = m.group(); m.ball(f, c + V(0, -.8, 0), (1.5, 1.7, 1.5), 'ghost'); m.limb(f, c, c + V(.3 * math.sin(TAU * t * 2), 2.9, 0), 1.1, .15, 'ghost', k=.6)
    H = b.HF; j = b.p['jaw']; k = m.group(); m.on(H); m.ball(k, (0, .6, 0), (3.2, 2.7, 2.6), 'hide'); m.limb(k, (1.4, .2, 0), (8.4, -1.4, 0), 2.1, 1.25, 'hide', k=1.2); [m.cut(k, (1.8, .9, 2.1 * s), (1.2, 1.0, 1.2), 'dark') for s in (1, -1)]; [m.ball(m.group(), (1.7, .9, 1.7 * s), .62, 'ghost') for s in (1, -1)]; [m.cut(k, (8.8, -1.0, .55 * s), (.8, .45, .3), 'dark') for s in (1, -1)]
    l = m.group(); m.on(Frame(H.p(.6, -1.5, 0), H.R @ rot(-10 - 24 * j))); m.limb(l, (0, 0, 0), (6.8, -.4, 0), 1.0, .75, 'hide'); m.on(H); [m.limb(m.group(), (3.0 + i * 1.3, -1.2 - i * .3, 1.0 * s), (3.0 + i * 1.3, -2.4 - i * .3, 1.0 * s), .36, .16, 'fang') for i in range(4) for s in (1, -1)]; m.on(None); curls(b, 3.9, 1.55, 'horn', at=(-.8, 2.2, 1.9), turn=380.)
def wings(b, up, open_, A0=(-1.5, 5.0, 3.0), span=1.0, mat='wing', arm='hide', claw='horn'):
    """A dragon's wings. open_: 0 folded along the back, 1 spread; up: how high they beat, -1 to 1."""
    m = b.m; L = lambda f, o: V(f) * (1 - open_) + V(o) * open_
    for s in (1, -1):
        A = b.T.p(*(V(A0) * V(1, 1, s))); q = lambda v: b.R @ (V(v) * V(1, 1, s) * span); beat = 9. * up * open_
        B = A + q(L((-4.6, 7.0, 2.6), (-1.0, 6.4 + beat * .35, 8.6))); F_ = [B + q(L(f, o) + V(0, beat * w, 0)) for f, o, w in (((-3.4, 7.4, 1.6), (.5, 5.6, 13.0), .9), ((-10.0, 4.6, 2.2), (-6.4, 2.4, 13.4), .8), ((-13.4, -2.2, 2.4), (-10.4, -2.0, 9.6), .5))]
        g = m.group(); m.chain(g, [A, B], [1.7, 1.25], arm); [m.limb(g, B, f, 1.0, .32, arm, k=.4) for f in F_]; m.limb(m.group(), B, B + q((1.2, 2.2, .6)), .7, .15, claw); w = m.group(); E = [F_[0], F_[1], F_[2], A + b.R @ V(-6.0, -1.6, 1.0 * s)]
        for i in range(3):
            for u in np.linspace(.10, .95, 7): p0 = lerp(B, E[i], u); p1 = lerp(B, E[i + 1], u * (.94 if i < 2 else 1.)); mid = (p0 + p1) / 2 + (B - (p0 + p1) / 2) * .10; m.chain(w, [p0, mid, p1], [.55, .5, .55], mat, k=1.0, kin=.5)
def tyrant(b):
    """The Cinder Tyrant: coal on the outside. Whatever burns in it shows at the throat, at the belly and wherever the hide has split."""
    m = b.m; p = b.p; belly(b, 'crack', .70); g = m.group()
    for i in range(9): u = i / 8; c = lerp(b.S + V(6.6, -4.6, 0), b.H + V(-1, -4.8, 0), u); m.ball(m.group(), c + V(0, -.5, 0), (1.05, .9, 3.4 - .8 * u), 'plate')
    A, E = b.N; [m.ball(m.group(), lerp(A, E, u) + b.HF.R @ V(1.0, -2.6 + .6 * u, 0), (.95, .8, 2.0 - .5 * u), 'plate') for u in (.05, .28, .5, .72)]
    P = [E + V(-1.0, 2.2, 0)] + back_line(b, -.8, 0., 1., 9) + b.tailpts[1:5]; [ridge(b, P, 17, lambda u: (2.6 + 4.4 * math.sin(min(1, u * 1.5) * math.pi * .72)) * (1 - .45 * u), 2.0, 'spike', r=1.15, side=z, k=.2, seed=20 + int(z * 9), tip=.12) for z in (0,)]
    cracks(b, [((5.6, 2.6, 4.8), (3.4, .8, 5.2), (1.4, 1.6, 5.2), (-.6, -.4, 5.0)), ((-3.4, 2.4, 4.8), (-5.2, .4, 5.0), (-7.6, 1.0, 5.0)), ((1.2, 3.6, 4.4), (.2, 2.2, 4.8), (1.4, 1.6, 5.2)), ((7.6, 1.0, 4.6), (6.4, -1.2, 5.0), (7.4, -3.0, 4.8)), ((-6.4, -1.0, 5.0), (-8.2, -2.4, 5.0), (-7.4, -4.4, 4.6)), ((5.6, 2.6, 4.8), (6.8, 4.0, 4.0))], 'crack', .46)
    wings(b, p.get('beat', .25 * math.sin(TAU * p.get('t', 0.))), p.get('wings', .5 if p['anim'] in ('hit', 'back') else .06), span=1.12)
    m.on(b.HF); [m.chain(m.group(), [(-1.6, 2.2, 1.6 * s), (-5.0, 4.4, 2.6 * s), (-8.6, 4.4, 3.0 * s)], [1.15, .85, .2], 'horn') for s in (1, -1)]; [m.limb(m.group(), (-1.4, -.2 - i * 1.0, 2.4 * s), (-4.6, .6 - i * 1.6, 3.8 * s), .8, .16, 'horn') for s in (1, -1) for i in range(3)]; [m.limb(m.group(), (4.6 + i * 1.0, 1.0 - i * .25, 0), (4.4 + i * 1.0, 2.5 - i * .4, 0), .55, .14, 'horn') for i in range(2)]; m.on(None)
    teeth(b, ((6.8, -1.2, .7), (5.7, -1.2, 1.2), (4.5, -1.2, 1.6), (3.3, -1.1, 1.9)), .36, 1.05); eyes(b, 2.0, 1.5, None, .85, brow=.8, slit=True); H = b.HF; j = p['jaw']
    if j > .3: m.ball(m.group(), H.p(3.4, -1.5 - .8 * j, 0), (2.6, .7 * j + .2, 1.5), 'crack')
    e = b.tailpts[-1]; [m.limb(m.group(), e, e + V(-1.4, 1.6 * q, 1.4 * z), .9, .15, 'spike') for q, z in ((1, 0), (-.2, 1), (-.2, -1), (-1, 0))]
def glacier(b):
    """The Glacier Heart: a bear of old ice with snow on its shoulders. You can see right through its side to what keeps it going."""
    m = b.m; g = b.g; t = b.p.get('t', 0.); beat = 1 + .10 * max(0, math.sin(TAU * t)) ** 2; M = b.M
    for s in (1, -1): m.cut(g, M + V(.6, -.4, 6.6 * s), (5.2, 4.6, 3.4), 'deep', k=.6)
    m.ball(m.group(), M + V(.6, -.2, 0), V(3.1, 3.2, 5.0) * beat, 'heart'); [m.chain(m.group(), [M + V(.6 + x * .3, -.2 + y * .3, 3.0 * s), M + V(.6 + x, -.2 + y, 4.6 * s)], [.5, .3], 'heart') for s in (1, -1) for x, y in ((3.4, 1.8), (-3.4, 1.2), (2.4, -2.6), (-2.6, -2.4))]
    P = back_line(b, -.8, .02, 1.0, 12); k = m.group(); rng = np.random.RandomState(8); m.chain(k, P, [2.8, 3.6, 4.0, 4.1, 4.0, 3.8, 3.7, 3.6, 3.4, 3.2, 2.8, 2.2, 1.6], 'snow')
    for i in range(20): c = P[rng.randint(0, 12)]; s = (-1) ** i; q = c + V(rng.rand() * 2 - 1, -.8, (3.2 + rng.rand()) * s); m.limb(k, q, q + V(0, -1.8 - rng.rand() * 2.8, .9 * s), 1.5, .5, 'snow', k=1.0)
    for i, (h, z) in enumerate(((6.0, .8), (8.4, -1.0), (10.6, .6), (9.4, -.8), (7.4, 1.0), (5.4, -.6), (4.0, .4))): c = P[1 + int(i * 1.6)]; q = m.group(); m.limb(q, c + V(0, -.5, z), c + V(-2.0 - i * .1, h, z * 2.2), 1.9, .15, 'shard'); m.limb(q, c + V(-1.2, -.5, -z * 1.6), c + V(-2.8, h * .55, -z * 3.2), 1.2, .12, 'shard')
    for p in b.paws: m.paint(g, p + V(0, .6, 0), (4, 1.6, 4), 'snow', only='hide')
    H = b.HF; m.on(H); [m.limb(m.group(), (-.6 - i * 1.5, 2.6, (1.8 + i * .5) * s), (-2.4 - i * 1.7, 6.6 - i * 1.0, (2.8 + i * .8) * s), 1.1, .14, 'shard') for s in (1, -1) for i in range(2)]; [m.limb(m.group(), (5.4 - i * .9, -2.6 - b.p['jaw'] * 1.6, (.0 + (i % 3 - 1) * 1.1)), (5.0 - i * .8, -5.6 - b.p['jaw'] * 1.6 - (i % 2) * 1.8, (i % 3 - 1) * 1.3), .72, .12, 'shard') for i in range(6)]; m.ball(k, (-1.6, 2.4, 0), (3.4, 1.8, 3.4), 'snow', k=1.2); m.on(None); eyes(b, 3.4, 1.3, None, .78, brow=.8); teeth(b, ((6.0, -1.6, .9), (5.0, -1.6, 1.5)), .4, 1.3)
    cracks(b, [((6.4, 3.0, 5.6), (5.0, 1.0, 6.2), (6.2, -1.4, 6.2)), ((-7.0, 3.0, 5.6), (-8.4, .6, 6.0), (-7.2, -1.8, 6.0))], 'shine', .34)
def sentinel(b):
    """The Storm Sentinel: armor on armor. Nobody has seen the rider without the horse, or either of them without the weather."""
    m = b.m; p = b.p; g = b.g; t = p.get('t', 0.); M = b.M; q = m.group(); o = b.o
    m.ball(q, M + V(-.4, .2, 0), (10.6, 6.2, 5.6), 'cloth', R=b.R); m.ball(q, b.S + V(.6, .2, 0), (6.2, 6.6, 5.6), 'cloth', k=2.); m.ball(q, b.H + V(-.8, .2, 0), (6.4, 6.4, 5.7), 'cloth', k=2.); m.cutbox(q, M + V(0, -9.6, 0), (24, 6.0, 12)); rng = np.random.RandomState(3)      # his horse's cloth, cut and torn at the hem
    for i in range(17):
        for s in (1, -1): x = 6.8 - i * .95; c = M + V(x, -3.2, 5.2 * s * (1 - .010 * (x + .6) ** 2)); w = .35 * math.sin(TAU * t * 2 + i); m.limb(q, c, c + V(-.3 + w, -3.2 - rng.rand() * 2.0, .5 * s), .95, .35, 'cloth', k=.6); m.paintlimb(q, c + V(0, -.4, -.8 * s), c + V(0, -.4, 1.2 * s), .55, .55, 'trim')
    for s in (1, -1): [m.paint(q, M + V(3.4 - i * 1.3, 1.8 - i * .7, 5.6 * s), (1.9, .42, 1.4), 'trim', R=rot(-14)) for i in range(3)]
    A, E = b.N; k = m.group()
    for i in range(5): u = i / 4.6; c = lerp(A, E, u); d = unit(E - A); m.ball(k, c, (1.2, 3.9 - 1.0 * u, 3.4 - .8 * u), 'plate', R=rot(math.degrees(math.atan2(d[1], d[0]))), k=.12)
    flames(b, [E + V(-1.8, 2.6, 0), lerp(A, E, .5) + V(-2.8, 1.8, 0), A + V(-3.4, 2.8, 0)], 11, lambda u: 5.4 - 1.4 * u, 'storm', 1.0, 4.4); e = b.TA; flames(b, [e, e + V(-3.0, -1.0, 0), e + V(-5.0, -5.0, 0)], 8, 2.4, 'storm', 1.1, 2.6, 5)
    H = b.HF; m.on(H); h = m.group(); m.limb(h, (-.6, 1.0, 0), (6.8, -.6, 0), 2.7, 1.75, 'plate'); m.cutbox(h, (3, -2.4, 0), (8, 1.5, 4)); m.limb(m.group(), (1.4, 2.8, 0), (3.6, 8.0, 0), .8, .12, 'trim'); [m.cut(h, (2.4, 1.0, 2.4 * s), (1.0, .7, .9), 'dark') for s in (1, -1)]; [m.ball(m.group(), (2.4, 1.0, 1.75 * s), .62, 'storm') for s in (1, -1)]; m.on(None)
    for top, kn, ank, foot in b.joints: v = m.group(); m.limb(v, lerp(top, kn, .35), kn, 2.6, 2.0, 'plate'); m.ball(m.group(), kn, (1.9, 1.7, 1.9), 'plate'); m.limb(m.group(), lerp(kn, ank, .3), ank, 1.75, 1.6, 'plate')
    # ---- the rider
    S0 = b.T.p(-1.6, 6.0, 0); la = p.get('lance', 74.); th = p.get('thrust', 0.); lean = 4. + .10 * (74. - la) + th * 1.2; F = Frame(S0, b.R @ rot(-lean)); sad = m.group(); m.ball(sad, b.T.p(-1.8, 4.8, 0), (4.2, 1.5, 4.6), 'leather'); m.limb(sad, b.T.p(-5.6, 5.4, 0), b.T.p(-6.4, 8.2, 0), 1.4, .8, 'leather', k=.6)
    for s in (1, -1): hip = F.p(0, .8, 2.2 * s); kn = b.T.p(2.4, 1.6, 6.4 * s); ft = b.T.p(.4, -4.6, 6.6 * s); l = m.group(); m.chain(l, [hip, kn, ft], [2.1, 1.7, 1.35], 'plate', kin=.5); m.ball(m.group(), kn + V(.3, .2, .2 * s), (1.7, 1.6, 1.6), 'plate'); m.ball(l, ft + V(1.2, -.4, 0), (2.4, 1.1, 1.3), 'plate', k=.5)
    v = m.group(); m.on(F); m.ball(v, (0, 1.6, 0), (2.8, 2.6, 3.2), 'plate'); m.ball(v, (.2, 6.0, 0), (3.4, 3.8, 4.2), 'plate', k=1.6); m.cone(m.group(), (0, 2.6, 0), .7, 1, 1, 'trim', sx=3.2, sz=3.6, r=.2); m.on(None); cp = m.group()
    for i in range(7): u = i / 3 - 1; a = F.p(-2.4, 8.6, 3.4 * u); wv = math.sin(TAU * (t + i * .12)) * .8; m.chain(cp, [a, a + V(-2.6, -5.0, 1.0 * u), a + V(-6.0 - abs(wv), -9.6 + wv, 2.0 * u)], [1.2, 1.4, .7], 'cloth', k=1.4, kin=.8)
    for s in (1, -1): m.on(F); pd = m.group(); m.ball(pd, (.2, 8.0, 4.4 * s), (2.7, 2.2, 2.6), 'plate'); m.ball(pd, (.2, 6.8, 5.0 * s), (2.3, 1.7, 2.1), 'plate', k=.1); m.on(None)
    a = math.radians(la); d = b.R @ V(math.cos(a), math.sin(a), 0); hand = F.p(4.2 + th * 1.1, 4.6 + 1.6 * math.sin(a), 5.8); sh = F.p(.2, 7.4, 4.8); el, hand = ik(sh, hand, 4.4, 4.2, (-1, -.6, .5)); r = m.group(); m.chain(r, [sh, el, hand], [1.5, 1.35, 1.3], 'plate', kin=.4); m.ball(r, hand, 1.6, 'plate', k=.4)
    w = m.group(); m.limb(w, hand - d * 9.0, hand + d * 17.0, .62, .5, 'wood'); m.cone(m.group(), hand + d * 2.6, 1.3, 2.0, .8, 'trim', R=rot(la - 90)); h_ = hand + d * 17.0; bl = m.group(); m.limb(bl, h_, h_ + d * 1.6, .7, 1.45, 'blade'); m.limb(bl, h_ + d * 1.6, h_ + d * 6.4, 1.45, .12, 'blade', k=.3); n = V(-d[1], d[0], 0); fl = m.group(); wv = math.sin(TAU * t * 2) * .7; [m.limb(fl, hand + d * (14.4 - i * 1.1), hand + d * (14.0 - i * 1.0) + V(-6.4 + i * .9, -.6 + wv * (1 - i * .2), 0), .75, .3, 'cloth', k=.8) for i in range(4)]
    sh2 = F.p(.2, 7.4, -4.8); hn2 = b.T.p(5.8, 6.6, -2.4); el2, hn2 = ik(sh2, hn2, 4.4, 4.2, (-.4, -1, -.8)); r = m.group(); m.chain(r, [sh2, el2, hn2], [1.5, 1.35, 1.3], 'plate', kin=.4); m.ball(r, hn2, 1.5, 'plate', k=.4)
    m.on(Frame(F.p(.6, 12.4, 0), b.R @ rot(-lean * .4))); h = m.group(); m.ball(h, (0, .4, 0), (3.5, 3.9, 3.4), 'plate'); m.limb(h, (1.2, -1.6, 0), (3.6, -1.9, 0), 2.4, 1.0, 'plate', k=.8); m.cutbox(h, (3.4, .55, 0), (1.6, .62, 2.6), 'dark'); m.ball(m.group(), (1.9, .55, 0), (1.0, .55, 2.0), 'storm'); m.limb(m.group(), (.4, 3.6, 0), (-1.0, 4.8, 0), .9, .8, 'trim'); pl = m.group(); [m.chain(pl, [(-1.0, 4.8, 0), (-3.4, 6.4 - abs(i - 1) * .4, (i - 1) * .7), (-6.8 + math.sin(TAU * t + i) * .5, 4.4 - i * .9, (i - 1) * 1.2)], [1.0, 1.35, .3], 'cloth', k=.6, kin=.6) for i in range(3)]; m.on(None)

def great(base, **k):
    """A boss from the measures of its kind: the usual table with its own changes, on one coat."""
    o = dict(base); o.update(k); return o
def GLOW(r): return (r, dict(lo=3, line=0))
GREAT = {
    'beasts/meadow': (great(boar(), more=bristleback, scale=2.7, hs=1.08, eye='none', chest=(9.0, 9.0, 7.2), flesh=(((5.4, 7.2, 0), (7.4, 4.8, 4.4), 5.),), nang=-14., name='meadow', grain=(1.6, (2.4, .5, 1), .10)),
                      dict(hide='bark', under='bark_dark', leg='bark', lowm='bark_dark', leaf='leaf', leaf2='leaf_dark', bloom='petal_violet', shaft='wood_light', rag='cloth_red', snout='cloth_pink', scar='clay', ring='steel', eye=GLOW('petal_yellow'), sock=('bark_dark', dict(shift=-1)), pupil='ink', tusk='fur_cream', inear='clay')),

    'beasts/steppe': (great(CREATURES['laughing_hyena'][0], more=matriarch, eye='none', scale=3.25, hs=1.24, sx=6.8, sy=16.2, chest=(5.6, 5.8, 4.4), nr=(4.4, 3.5), grain=(1.5, (2.2, .5, 1), .08)),
                      dict(hide='sandstone', under='sandstone', spot='bark_dark', mane='cloth_red', war='cloth_red', cord='leather', scar='clay', tip='bark_dark', inear='bark_dark', eye=GLOW('petal_yellow'), sock='bark_dark', pupil='ink')),
    'beasts/barrens': (great(FE.boneq(), more=gravejaw, head='none', eye='none', scale=3.1, sx=7.8, hx=-7.8, nlen=6.2, nr=(1.4, 1.3), nang=32., front=(2.3, 14.6, (5.6, 5.4, 2.8), (1.15, .85, .8, .8), .4), hind=(2.4, 14.0, (5.8, 5.8, 4.2), (1.2, .9, .8, .8), -1.4), fs=1.25),
                      dict(hide='bark_pale', under='bark_pale', tuft='bark_pale', dark='obsidian', ghost=('magic_teal', dict(lo=2, line=0)), stone='slate', moss='leaf_dark', fang='marble')),
    'boss_hollow_stag': (great(deer(), more=hollow, eye='none', scale=2.5, hs=1.08, chest=(5.4, 5.8, 4.0), nr=(3.6, 2.2), fs=1.15, grain=(1.5, (2.0, .5, 1), .08)),
                      dict(hide='bark_dark', under='bark_dark', face='bark_pale', bone='bark_pale', horn='bark_pale', moss='leaf', cap='petal_violet', dark='obsidian', sock='obsidian', pupil='ink', dark2=('bark_dark', dict(shift=-1)), ghost=('magic_green', dict(lo=2, line=0)), ghost2=('magic_green', dict(lo=3, line=0)), inear='bark_dark')),
    'boss_swamp': (great(tortoise(), more=snapjaw, eye='none', scale=2.7, hs=1.62, nlen=6.0, nr=(3.8, 3.3), nang=16., sx=8.6, hx=-8.2, tail=('thick', .9, (4., 4., 4.), (-24, -10, 4), 3.4), fs=1.15),
                      dict(shell='bark_dark', edge='bark', skin='leaf_dark', hide='leaf_dark', moss='leaf', reed='reed', tail='bark', dark2='leaf_dark', beak='bark_pale', eye=GLOW('petal_yellow'), sock='obsidian', pupil='ink')),
    'boss_barrens': (great(FE.boneq(), more=walker, head='none', eye='none', scale=2.75, sx=7.6, hx=-7.6, sy=30.0, hy=29.4, nlen=6.6, nang=20., nr=(1.5, 1.4), front=(2.6, 29.0, (12.4, 12.0, 5.0), (1.35, 1.0, .9, .85), 1.6), hind=(2.7, 28.6, (12.6, 12.4, 6.0), (1.4, 1.05, .9, .85), -2.2), stride=15., lift=6.4, fs=1.3),
                      dict(hide='marble', under='marble', tuft='marble', rag='cloth_purple', dark='obsidian', iron='iron', horn='bark_pale', ghost=('magic_violet', dict(lo=2, line=0)), fang='marble')),
    'boss_volcanic': (great(CREATURES['ember_drake'][0], more=tyrant, eye='none', scale=2.3, hs=1.5, nlen=10.4, nr=(5.0, 3.6), nang=52., grain=(1.2, (1.4, .8, 1), .09)),
                      dict(hide='coal', under='coal', belly='coal', plate='obsidian', crack=('fire', dict(lo=2, line=0)), spike='slate', horn='slate', wing=('rust', dict(shift=-1)), fang='marble', claw='marble', maw=('fire', dict(lo=2)), eye=GLOW('fire'), sock='obsidian', pupil='ink')),
    'boss_tundra': (great(bear(), more=glacier, eye='none', scale=2.8, hs=1.16, sy=18.6, hy=17.6),
                      dict(hide='ice', under='ice', muzzle='ice', snow='petal_white', shard=('crystal_blue', dict(gloss=.96)), deep=('cloth_navy', dict(shift=-1)), heart=('cloth_red', dict(lo=2, line=0)), shine='petal_white', claw='crystal_blue', eye=GLOW('magic_blue'), sock='cloth_navy', pupil='ink', nose='cloth_navy', inear='cloth_blue')),
    'boss_steppe': (great(FO.centaur(), more=sentinel, eye='none', head='deer', hang=-44., scale=2.5, nang=56., nlen=9.6, nr=(4.0, 2.9), nmat='hide', hs=1.2, tail=('stub', .6), sx=8.0, hx=-8.6),
                      dict(hide='coal', under='coal', face='coal', cloth='cloth_navy', trim='gold', plate=('steel', dict(gloss=.985, shift=-1)), storm=('magic_blue', dict(lo=2, line=0)), wood='wood_dark', blade='steel', leather='leather', dark='obsidian', sock='coal', hoof='iron', inear='coal')),
}
# ---- when they do what: data/boss_acts.json says how long each act takes; it is drawn in as many pictures as that needs to look smooth
import json
_acts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'boss_acts.json')))
def does(name):
    out = {}
    for a, q in _acts.get(name, {}).get('acts', {}).items():
        d = {}
        if 'loop' in q: d['loop'] = round(len(q['s']) / float(q['loop']), 3); d['n'] = 8 if d['loop'] > .3 else 6      # seconds for one round of it
        elif 't' in q: d['d'] = round(sum(v for v in q['t'] if v < 5), 3); d['n'] = max(4, min(10, int(math.ceil(d['d'] / .042))))
        else: d['n'] = 9 if a in ('wake', 'hop') else 7
        if q.get('hold') or a == 'fall': d['hold'] = 1
        if 'f' not in q: d['two'] = 1                                # (one that is only ever seen from the side)
        out[a] = d
    return out
ACTS_ALL = _acts
for n_ in GREAT:
    if 'does' not in GREAT[n_][0]: GREAT[n_][0]['does'] = does(n_)
if __name__ == '__main__':
    from art400_wild import *
    a = sys.argv[1:]
    def pic(n, view='s', anim='idle', i=0, k=6, ss=2): o, c = CREATURES[n]; s, o, _ = seen(n, view, anim, i, k, ss=ss); im = paint(s, coat(n, 0, **c), o.get('style', S_), more=(lambda q: grain(q, *o['grain'])) if 'grain' in o else None)[0]; w = Image.new('RGBA', (240, 200)); w.alpha_composite(im, (max(0, 120 + s.corner[0]), max(0, 186 + s.corner[1]))); return w
    if a[0] == 'look':
        if len(a) < 3: L = [pic(n, v) for n in a[1].split(',') for v in 'sqfrb']; cols = 5
        else:
            L = []; cols = 9
            for act in a[2].split(','):
                k = CREATURES[a[1]][0]['does'].get(act, {}).get('n') or MV.ANIMS[act]
                for v in (a[3] if len(a) > 3 else 's'): R = [pic(a[1], v, act, i, k) for i in range(k)]; L += R + [Image.new('RGBA', (240, 200))] * (-len(R) % cols)
        tight(L, cols, k=int(a[4]) if len(a) > 4 else (3 if cols == 5 else 1)).convert('RGB').save('/tmp/clay/great.png'); print(Image.open('/tmp/clay/great.png').size)
