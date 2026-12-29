"""1.28.0: the wild creatures' own measures, after their cards. (Bodies: art400_quads.py, _birds, _bugs, _walkers, _soft; the enemies: art400_folk.py, art400_foes.py.)"""
import sys, os
from art400_quads import *
import art400_birds as BI, art400_bugs as BU, art400_walkers as WA, art400_soft as SO
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')
LK = {}
for l_ in list(open(R + 'art_src/art200_looks.txt')) + list(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art400_looks.txt'))):
    n_, *g_ = [q.strip() for q in l_.strip().split('|')]
    if g_: LK[n_] = [[s.split('/')[v] for s in g_] for v in range(5)]
# 1.28.0: nine whose rarer looks could not be told from one another (main, second, accent), close to what is on their cards
def _look(n, i, *c): LK[n][i] = list(c) + list(LK[n][i][3:])
_look('thistle_boar', 1, 'leather', 'leaf', 'petal_violet'); _look('dust_jackal', 3, 'ember', 'leaf_red', 'fur_cream'); _look('frost_lynx', 1, 'petal_white', 'petal_white', 'stone'); _look('frost_lynx', 3, 'cloth_blue', 'cloth_blue', 'cloth_navy')
_look('lantern_jelly', 1, 'cloth_green', 'cloth_green', 'fire'); _look('fen_croc', 1, 'leaf', 'straw', 'straw'); _look('magma_slime', 1, 'copper', 'ember', 'ember'); _look('thorn_fox', 1, 'fur_cream', 'cloth_red', 'cloth_red'); _look('gargoyle', 3, 'cloth_blue', 'cloth_blue', 'fire')
for i_, c_ in enumerate((('bark_dark', 'fur_cream'), ('coal', 'petal_white'), ('leather', 'cloth_red'), ('bark_dark', 'copper'), ('brass', 'steel'))): _look('bone_beetle', i_, c_[0], c_[1], 'stone_warm')
DARK = {'inear': 'clay', 'nose': 'coal', 'hoof': 'coal', 'claw': 'fur_cream', 'fang': 'cloth_white', 'maw': 'cloth_red', 'tusk': 'fur_cream', 'horn': 'sandstone', 'iris': 'petal_yellow', 'beak': 'bark_dark', 'dark': 'coal', 'tongue': 'cloth_red'}
def coat(name, look, **k):
    """The colors of a look: its main, second and accent ramps, and what they are used for."""
    A, B, C = LK[name][look][:3] if name in LK else ('cloth_gray',) * 3; c = dict(DARK); c.update(hide=A, under=B, belly=B, muzzle=B, tuft=A, tip=B, skin=A, face=B, mane=B); c.update({q: (v(A, B, C) if callable(v) else v) for q, v in k.items()}); return c
S_ = Style(cuts=(.28, .52, .80), gap=2.0, line=2)


# ==================================================================== deer
def deer(**k):
    o = dict(sx=6.5, hx=-7.5, sy=21.5, hy=21.0, chest=(5.0, 5.2, 3.7), barrel=(8.6, 4.3, 3.5), hips=(4.8, 4.7, 3.7), k=5., my=-.7, cy=-.8, nbase=(2.8, 2.4), nang=62., nlen=10.0, nr=(3.3, 2.0), nbow=-.7, head='deer', hang=-48., hs=.98,
             front=(2.4, 18.6, (7.4, 6.8, 4.2), (2.4, 1.35, 1.0, .95), .4), hind=(2.5, 18.8, (7.8, 7.4, 6.0), (3.2, 1.7, 1.05, .95), -1.6), ha=-20., foot='hoof', fs=1.0, stride=10., lift=4.4, bounce=.9, tail=('stub', 1.), tbase=(-4.4, 2.4)); o.update(k); return o
def spotted(b, mat='spot', n=9):
    """Pale spots along the back, as on a fawn."""
    m = b.m; rng = np.random.RandomState(7); P = spline([b.H + V(-2.5, 1.0, 0), b.M + V(0, 1.6, 0), b.S + V(1, .4, 0)], n)
    for i, c in enumerate(P):
        for row, dy in enumerate((1.2, -1.0)):
            for s in (1, -1): q = c + V((rng.rand() - .5) * .8 + row * .8, dy, 0); m.paintlimb(b.g, q + V(0, 0, s * 1.5), q + V(0, 0, s * 7), .52, .52, mat, only='hide')
def throat(b, mat='under', r=1.9, belly=True):
    m = b.m; m.paintlimb(b.g, b.N[0] + V(2.8, -1.6, 0), b.N[1] + V(2.4, -1.8, 0), r, r * .8, mat, only='hide')
    if belly: ba = b.o['barrel']; m.paint(b.g, b.M + V(0, -ba[1] * 1.02, 0), (ba[0] * 1.1, ba[1] * .5, ba[2] * .72), mat, only='hide')
def clover_stag(b): spotted(b); throat(b); antlers(b, 11, 3, r=.85, back=.42, tine=.46)
def winter_elk(b):
    m = b.m; throat(b, belly=False); g = m.group(); A, E = b.N; rng = np.random.RandomState(2)      # a heavy ruff hangs from its throat
    for i in range(6): c = lerp(A, E, .05 + .75 * i / 5) + V(1.8, -1.6, 0); m.limb(b.g, c, c + V(.6, -3.6 + i * .25, (rng.rand() - .5) * 2), 1.5, .4, 'under', k=1.0)
    antlers(b, 12.5, 4, r=1.0, back=.55, tine=.40, spread=1.15)
def star_stag(b):
    m = b.m; ridge(b, [b.N[1] + V(-1.0, 1.0, 0), b.N[0] + V(-.6, 3.0, 0), b.S + V(0, 4.6, 0)], 7, 2.6, 2.4, 'mane', r=1.3, k=.8); antlers(b, 14, 4, r=.95, back=.30, tine=.44, spread=1.1)
    for c in ((-4.5, 1.5), (1.2, 2.2), (5.5, .8)): 
        for s in (1, -1): m.mark(b.T.p(c[0], c[1], 3.4 * s), ['s'], (0, .2, s), key={'s': ('horn', 4)}, sees=.3, deep=2.)
def maple_stag(b):
    def leaf(m, e, s): m.ball(m.group(), e + V(0, .6, 0), (1.7, 1.5, 1.1), 'mane'); m.ball(m.group(), e + V(-1.1, 1.3, .3 * s), (1.0, 1.0, .8), 'mane'); m.ball(m.group(), e + V(1.0, 1.5, 0), (1.0, 1.0, .8), 'mane')
    throat(b, 'under', 2.1); antlers(b, 12.5, 4, r=1.0, back=.40, tine=.44, tips=leaf)


# ==================================================================== foxes, wolves and their kin
def dog(**k):
    o = dict(sx=5.6, hx=-5.8, sy=12.6, hy=12.4, chest=(4.4, 4.4, 3.4), barrel=(6.8, 3.4, 3.0), hips=(3.9, 3.8, 3.2), k=4., my=-.4, cy=-.6, nbase=(2.4, 2.2), nang=42., nlen=5.4, nr=(3.2, 2.5), head='dog', hang=-10., hs=.92, mz=4.4, earl=4.4,
             front=(2.0, 11.0, (4.4, 4.2, 2.2), (2.2, 1.35, 1.05, 1.0), .3), hind=(2.1, 11.2, (4.6, 4.6, 3.6), (2.8, 1.6, 1.05, 1.0), -1.2), ha=-22., foot='paw', fs=.86, stride=8., lift=2.8, bounce=.8, tail=('brush', .9), tbase=(-3.4, 1.4), swing=1.2); o.update(k); return o
def socks(b, mat='sock', h=3.4, which=(0, 1, 2, 3)):
    for i in which: b.m.paint(b.g, b.paws[i] + V(.4, h * .3, 0), (3.2, h, 2.4), mat)
def burrow_fox(b): throat(b, 'under', 2.4); socks(b, 'sock', 4.2)
def thorn_fox(b):
    m = b.m; throat(b, 'under', 2.4); socks(b, 'sock', 3.6); ridge(b, back_line(b, -.5, .18, .96), 7, lambda u: 3.0 + 1.6 * math.sin(u * 3.1), 1.4, 'leaf', r=1.15, k=.5); q = b.TA + V(-6, 1.4, 0); ridge(b, [q + V(2.6, 1.6, 0), q + V(-2.4, 3.2, 0)], 3, 2.6, 1.2, 'leaf', r=1.0)
def moss_wolf(b):
    m = b.m; throat(b, 'under', 2.8); g = m.group(); P = back_line(b, -.4, .12, .92, 9)      # moss over its shoulders and down its back
    for i, c in enumerate(P): m.ball(g, c + V(0, -.5, (-1) ** i * .6), (2.4, 1.5, 3.1 - abs(i - 3) * .16), 'moss', k=1.6); i % 2 and [m.limb(g, c + V(0, -.6, 2.4 * s), c + V(-.8, -3.0, 3.3 * s), 1.1, .4, 'moss', k=.8) for s in (1, -1)]
def dust_jackal(b): m = b.m; throat(b, 'under', 2.4); P = back_line(b, 0, .1, 1., 6); [m.paint(b.g, c + V(0, -.6, 0), (2.6, 2.4, 2.3), 'saddle', only='hide') for c in P]; socks(b, 'under', 2.0)
def ash_hound(b):
    m = b.m; g = m.group(); ridge(b, back_line(b, -.8, .10, .98), 10, lambda u: 4.6 + 2.6 * math.sin(u * 3.0), 3.2, 'flame', r=1.5, k=.9, group=g); q = b.TA; ridge(b, [q + V(-3, 1.6, 0), q + V(-9, 4.2, 0)], 4, 3.6, 2.2, 'flame', r=1.4, k=.8, group=g)
    for c in ((3.4, .4), (-.6, -.6), (-4.6, .2)):
        for s in (1, -1): m.mark(b.T.p(c[0], c[1], 3.1 * s), ['a.', '.a', 'a.'], (0, .1, s), key={'a': ('flame', 3)}, sees=.35, deep=2.)
def laughing_hyena(b):
    m = b.m; ridge(b, back_line(b, -.8, .0, .75), 9, lambda u: 2.8 - 1.6 * u, .8, 'mane', r=1.2, k=.7); rng = np.random.RandomState(11)
    for i in range(15): x = -8 + i * 1.15; [m.paintlimb(b.g, b.T.p(x, -2.6 + rng.rand() * 5, 1.2 * s), b.T.p(x, -2.6 + rng.rand() * 5, 8 * s), .75, .75, 'spot', only='hide') for s in (1, -1)]
    m.paint(b.g, b.HF.p(5.6, -1.6, 0), (2.6, 2.4, 2.8), 'spot'); socks(b, 'spot', 2.2)


# ==================================================================== cats, hares, an otter
def frost_lynx(b):
    m = b.m; rng = np.random.RandomState(5); throat(b, 'under', 2.4)
    for i in range(16): x = -9 + i * 1.2; [m.paintlimb(b.g, b.T.p(x, -2.4 + rng.rand() * 5.4, 1.2 * s), b.T.p(x, -2.4 + rng.rand() * 5.4, 8 * s), .7, .7, 'spot', only='hide') for s in (1, -1)]
    m.paint(b.g, b.TA + V(-3.2, .8, 0), (1.6, 2, 2), 'dark')
def hare(**k):
    o = dict(sx=3.6, hx=-4.2, sy=7.6, hy=8.0, chest=(3.8, 3.7, 3.1), barrel=(5.2, 4.0, 3.5), hips=(4.5, 4.6, 3.9), k=3.6, my=.2, cy=-.4, hpy=-.5, nbase=(1.6, 2.2), nang=48., nlen=3.2, nr=(2.8, 2.6), head='hare', hang=-8., hs=.94, earl=7.0,
             front=(1.6, 6.4, (2.7, 2.4, 1.4), (1.7, 1.15, .95, .9), .5), hind=(2.5, 6.6, (3.6, 3.6, 2.8), (3.0, 1.8, 1.1, 1.0), .6), ha=-46., foot='paw', fs=.82, stride=6., lift=2.4, tail=('puff', .92), tbase=(-4.0, .6), pose=hop); o.update(k); return o
def hop(p, anim, i, n):
    """A hare does not walk, it hops: it gathers, springs, and lands on its front feet first."""
    if anim not in ('walk', 'run'): return
    t = i / n; k = 1.0 if anim == 'walk' else 1.55; up = max(0., math.sin(math.pi * min(1, t / .62))) if t < .62 else 0.; land = max(0., math.sin(math.pi * (t - .62) / .38)) if t >= .62 else 0.; ext = math.cos(math.pi * min(1, t / .62))
    f = lambda x, l: (x * k, l * k, .5 if l > .2 else 0.); h = up * 3.4; p['bob'] = h * k - land * 1.3; p['pitch'] = (10. * ext * up + (-6. * land if t > .8 else 5. * land)) * (.8 + .3 * k); p['arch'] = (-1.0 * up * (1 if t < .4 else -.6) + land * 1.0) * k; p['ear'] = -14. * up * k; p['neck'] = 6. * up - 8. * land; p['head'] = -4. * up; p['feet'] = [f(3.0 * up * (1.1 if t > .2 else .4), h * (.9 if t < .5 else .5)), f(2.2 * up, h * (.9 if t < .5 else .45)), f((-4.4 * up if t < .42 else 1.8 * up) + 2.4 * land, h * .9), f((-4.0 * up if t < .42 else 1.4 * up) + 2.0 * land, h * .9)]
def eartips(b, mat='dark'):
    pass
def meadow_hopper(b): throat(b, 'under', 2.0)
def snow_hare(b): throat(b, 'under', 2.0); e = b.HF; [b.m.paint(b.g, e.p(-5.3, 8.3, 2.3 * s), (1.8, 2.2, 1.8), 'dark') for s in (1, -1)]
def leaf_hare(b): throat(b, 'under', 2.0); e = b.HF; [b.m.paint(b.g, e.p(-5.6, 8.8, 2.3 * s), (1.5, 1.8, 1.6), 'dark') for s in (1, -1)]
def otter(**k):
    o = dict(sx=6.4, hx=-6.4, sy=7.6, hy=7.4, chest=(4.2, 3.6, 3.2), barrel=(7.4, 3.5, 3.2), hips=(4.6, 3.7, 3.4), k=4.5, nbase=(2.6, 1.4), nang=34., nlen=4.8, nr=(3.0, 2.8), head='otter', hang=-14., hs=.95, front=(2.0, 5.8, (2.4, 2.1, 1.2), (1.8, 1.2, 1.0, .95), .4), hind=(2.2, 6.0, (2.8, 2.6, 1.8), (2.4, 1.5, 1.1, 1.0), -.4), ha=-24., foot='paw', fs=.95, stride=6., lift=1.9, tail=('thick', .82, (4., 4., 4., 4., 3.5), (-14, -14, -6, 2, 8), 2.9), tbase=(-3.4, .4), swing=.8, flex=1.6); o.update(k); return o
def surf_otter(b): throat(b, 'under', 2.6)


# ==================================================================== rams, and the heavy ones
def ram(**k):
    o = dict(sx=5.4, hx=-6.4, sy=14.0, hy=13.6, chest=(5.4, 5.6, 4.7), barrel=(8.2, 5.6, 4.9), hips=(5.4, 5.3, 4.7), k=4.5, my=.2, cy=-.4, hpy=-.3, nbase=(3.6, 2.2), nang=34., nlen=4.6, nr=(4.0, 2.9), head='ram', hang=-26., hs=.95,
             front=(2.5, 10.4, (4.0, 3.8, 2.4), (2.3, 1.35, 1.05, 1.0), .4), hind=(2.6, 10.6, (4.2, 4.0, 3.4), (2.9, 1.6, 1.1, 1.0), -1.0), ha=-16., legm='leg', foot='hoof', fs=1.0, stride=7.5, lift=2.6, tail=('stub', .9), tbase=(-5.0, 1.2)); o.update(k); return o
def fleece(b, mat='hide', r=2.0, n=46, seed=3, k=1.0):
    """Wool: small tufts all over the trunk, that run into it."""
    m, o = b.m, b.o; rng = np.random.RandomState(seed); parts = [(b.S + V(0, o.get('cy', -1.), 0), o['chest']), (b.M, o['barrel']), (b.H + V(0, o.get('hpy', -.6), 0), o['hips'])]
    for i in range(n):
        c, e = parts[i % 3]; d = unit(rng.randn(3) * V(1, 1, 1)); d[1] = abs(d[1]) * .9 - .25 if i % 4 else -abs(d[1]) * .5; d = unit(d); q = c + d * V(e) * .96; m.ball(b.g, q, r * (.8 + rng.rand() * .5), mat, k=k)
def pasture_ram(b): fleece(b, r=2.0); curls(b, 4.0, 1.6)
def thunder_ram(b):
    m = b.m; fleece(b, r=2.1, seed=5); curls(b, 4.4, 1.75); g = m.group()
    for s in (1, -1): m.chain(g, [b.T.p(6, 4.5, 3.4 * s), b.T.p(3, 1.6, 5.4 * s), b.T.p(1, 3.8, 5.0 * s), b.T.p(-3, .2, 5.6 * s), b.T.p(-5, 2.6, 5.2 * s)], [.7, .6, .6, .5, .3], 'spark')
def quartz_ram(b):
    m = b.m; fleece(b, r=1.7, n=30); curls(b, 4.6, 1.85)
    for x, y, z, a, h in ((3.5, 5.6, 1.2, 10, 6.0), (.2, 6.0, -1.0, -4, 7.4), (-3.6, 5.6, 1.0, -16, 6.4), (-6.8, 4.6, -.6, -28, 4.6)): c = b.T.p(x, y - 1.5, z); m.limb(m.group(), c, c + rot(a) @ V(0, h, z * .5), 1.5, .3, 'shard')
def mesa_ram(b):
    m = b.m; m.on(b.HU)
    for s in (1, -1): g = m.group(); m.chain(g, [(-.4, 2.0, 1.2 * s), (-2.0, 6.4, 1.8 * s), (-6.4, 8.6, 2.5 * s), (-10.0, 6.6, 3.0 * s), (-11.0, 3.4, 3.1 * s)], [1.35, 1.3, 1.1, .8, .35], 'horn', kin=.6)
    m.on(None); throat(b, 'under', 1.8); m.limb(b.g, b.HF.p(3.6, -2.6, 0), b.HF.p(3.0, -6.6, 0), 1.0, .3, 'beard', k=.4); socks(b, 'sock', 3.6)
def elder_bear(b):
    m = b.m; g = m.group(); P = back_line(b, -.6, .1, .95, 9)
    for i, c in enumerate(P): m.ball(g, c + V(0, -.9, (-1) ** i * 1.0), (3.2, 1.9, 4.6 - abs(i - 3) * .25), 'moss', k=2.0); [m.limb(g, c + V(0, -1.0, 3.6 * s), c + V(-1.0, -4.2 - (i % 3), 5.0 * s), 1.5, .5, 'moss', k=1.0) for s in (1, -1)]
def bear(**k):
    o = dict(sx=8.0, hx=-9.0, sy=18.0, hy=16.8, chest=(7.6, 7.8, 6.4), barrel=(10.6, 7.4, 6.4), hips=(7.6, 7.4, 6.4), k=7., my=-.2, cy=-1.0, flesh=(((5.5, 6.6, 0), (5.2, 3.4, 4.0), 4.),), nbase=(5.0, 2.0), nang=22., nlen=6.0, nr=(6.0, 4.6), head='bear', hang=-16., hs=1.06,
             front=(3.9, 14.0, (6.2, 5.2, 2.2), (4.0, 2.9, 2.4, 2.2), .8), hind=(4.0, 13.4, (6.0, 5.2, 2.6), (4.8, 3.2, 2.4, 2.2), -.6), ha=-10., foot='claw', fs=1.25, stride=11., lift=3.0, bounce=1.3, nod=1.4, tail=('stub', 1.1), tbase=(-7.0, 2.0)); o.update(k); return o
def yak(**k): return bear(**{**dict(nang=4., nlen=5.0, head='bison', hs=.92, hang=-12., foot='hoof', fs=1.5, hpy=.2, flesh=(((5.0, 6.4, 0), (6.0, 4.0, 4.4), 4.),), front=(3.6, 13.0, (5.4, 5.0, 2.4), (3.4, 2.2, 1.8, 1.7), .4), hind=(3.8, 13.4, (5.6, 5.0, 3.2), (4.4, 2.6, 1.9, 1.7), -1.0), ha=-14., tail=('flow', .9), tbase=(-7.0, 3.0)), **k})
def woolly_yak(b):
    m = b.m; rng = np.random.RandomState(4)
    for s in (1, -1):                                                # its coat hangs nearly to the ground
        for i in range(12): x = 11.5 - i * 2.05; c = b.T.p(x, -2.0, 5.2 * s); m.limb(b.g, c, V(c[0] - .8, 4.6 + rng.rand() * 2.4, c[2] + .5 * s), 2.2, .7, 'hide', k=1.4)
def plains_bison(b):
    m = b.m; g = b.g; m.ball(g, b.S + V(1.0, 2.4, 0), (7.4, 8.4, 6.2), 'mane', k=3.0); rng = np.random.RandomState(6)
    for i in range(16): a = rng.rand() * TAU; m.ball(g, b.S + V(1 + math.cos(a) * 6, 1 + math.sin(a) * 6.5, (-1) ** i * (3.0 + rng.rand() * 2.6)), 1.8, 'mane', k=1.0)
    for s in (1, -1): m.limb(g, b.S + V(2.0, -6, 3.4 * s), b.S + V(1.4, -11.0, 3.6 * s), 2.6, 1.4, 'mane', k=1.6)


# ==================================================================== boars
def boar(**k):
    o = dict(sx=6.0, hx=-9.2, sy=17.4, hy=16.0, chest=(8.4, 8.2, 6.5), barrel=(10.4, 7.0, 6.0), hips=(6.6, 6.4, 5.4), k=6., my=.6, cy=0, hpy=0, flesh=(((5.8, 6.2, 0), (6.6, 3.8, 3.6), 5.),), nbase=(3.6, .8), nang=-10., nlen=5.6, nr=(7.0, 5.4), nk=5., head='boar', hang=-17., hs=1.0,
             front=(3.5, 13.4, (5.6, 4.8, 2.6), (4.0, 2.0, 1.5, 1.3), 1.2), hind=(3.3, 13.4, (5.8, 5.0, 3.4), (4.6, 2.2, 1.5, 1.3), -1.0), ha=-14., lowm='leg', foot='hoof', fs=1.25, stride=9.5, lift=2.9, nod=1.2, tail=('whip', 1.0, None, (20, -28, -60, -80)), tbase=(-6.0, 1.6), grain=(1.9, (1.8, .55, 1), .08)); o.update(k); return o
def thistle_boar(b):
    m = b.m; g = m.group(); P = back_line(b, -.8, .22, .97, 10); m.chain(g, P, [1.4, 1.8, 2.0, 2.0, 2.0, 1.9, 1.8, 1.6, 1.3, .9], 'leaf2')
    for z in (0, 1, -1): ridge(b, [q + V(0, -.2 - abs(z) * .7, z * 1.5) for q in P], 8, (lambda u: 5.4 - 2.0 * abs(u - .4)) if z == 0 else (lambda u: 3.6 - 1.4 * abs(u - .4)), 2.4, 'leaf', r=1.3, side=z * .8, k=.3, group=g, seed=4 + z)
    for i, z, h in ((2, .8, 4.6), (4, -.9, 6.0), (7, .8, 4.8)): c = P[i] + V(-1.6, h, z * 2); q = m.group(); m.limb(q, P[i], c, .6, .6, 'leaf2'); m.ball(q, c, (1.5, 1.3, 1.5), 'leaf2', k=.4); m.ball(q, c + V(-.3, 1.7, 0), (1.9, 1.5, 1.9), 'bloom', k=.1)
def harvest_boar(b):
    m = b.m; P = back_line(b, -.9, .05, .95, 10); ridge(b, P, 12, lambda u: 3.8 - 1.8 * u, 1.8, 'mane', r=1.2, k=.7); rng = np.random.RandomState(8)
    for i, q in enumerate(P[1:-1]): m.ball(m.group(), q + V((rng.rand() - .5) * 1.4, 1.2 + rng.rand() * 1.6, (-1) ** i * (1.0 + rng.rand())), (1.5, .8, 1.3), ('lf1', 'lf2', 'lf3')[i % 3], R=rot(rng.rand() * 60 - 30, 0, 30 * (-1) ** i))


# ==================================================================== scales
def lizard(**k):
    o = dict(sx=6.0, hx=-6.0, sy=6.2, hy=6.0, chest=(4.4, 3.2, 3.6), barrel=(7.0, 3.2, 3.7), hips=(4.4, 3.1, 3.4), k=4., my=0., cy=0, hpy=0, nbase=(3.0, .6), nang=16., nlen=3.6, nr=(3.0, 2.8), head='lizard', hang=-6., hs=.95, mz=5.6,
             front=(3.2, 5.6, (3.0, 2.6, 1.2), (1.7, 1.25, 1.05, 1.0), .8), hind=(3.0, 5.6, (3.2, 2.8, 1.4), (2.1, 1.4, 1.1, 1.0), -.2), ha=-10., splay=1.8, foot='claw', fs=.82, stride=6.5, lift=1.6, bounce=.4, nod=.5, tail=('thick', 1.), tbase=(-3.0, .2), swing=1.4); o.update(k); return o
def belly(b, mat='under', k=.62): m = b.m; o = b.o; m.paintlimb(b.g, b.S + V(4, -o['chest'][1] * .95, 0), b.H + V(-1, -o['hips'][1] * .95, 0), o['barrel'][1] * k, o['hips'][1] * k, mat, only='hide'); m.paintlimb(b.g, b.S + V(4, -o['chest'][1] * .8, 0), b.HF.p(1.5, -2.6, 0), 1.7, 1.6, mat, only='hide')
def sand_skink(b):
    m = b.m; belly(b); P = back_line(b, .2, .0, 1., 9) + b.tailpts[1:]
    for s in (1, -1): m.chain  # (its stripe runs from the eye to the tip of the tail)
    for i in range(len(P) - 1):
        for s in (1, -1): m.paintlimb(b.g, P[i] + V(0, -1.9, 2.9 * s * (1 if i < 8 else .55)), P[i + 1] + V(0, -1.9, 2.9 * s * (1 if i < 8 else .5)), .85, .85, 'stripe', only='hide')
def ember_salamander(b):
    m = b.m; belly(b); rng = np.random.RandomState(3)
    for i, c in enumerate(back_line(b, 0, .05, 1., 7) + b.tailpts[1:4]): [m.paint(b.g, c + V((rng.rand() - .5), -.6 - rng.rand() * 1.4, s * (1.2 + rng.rand() * 1.4)), (1.1, 1.0, 1.1), 'spot', only='hide') for s in (1, -1)]
    e = b.tailpts[-1]; g = m.group(); m.ball(g, e + V(-.6, 1.4, 0), (1.9, 2.0, 1.7), 'flame'); m.limb(g, e + V(-.6, 2.0, 0), e + V(-1.6, 6.2, 0), 1.5, .3, 'flame', k=1.0); m.limb(g, e + V(.2, 1.6, 0), e + V(1.0, 4.4, 0), 1.0, .3, 'flame', k=.8)
def shard_lizard(b):
    m = b.m; belly(b); P = back_line(b, -.6, .10, .98, 8)
    for i, (h, a) in enumerate(((3.4, 14), (6.2, 6), (8.6, -2), (9.4, -12), (7.6, -20), (5.4, -30), (3.4, -38))):
        for z in ((0,) if i % 2 else (-1, 1)): c = P[i] + V(0, -.6, z * 1.3); m.limb(m.group(), c, c + rot(a, 0, z * 14) @ V(0, h * (.8 if z else 1), 0), 1.7, .35, 'shard')
def clay_lizard(b):
    m = b.m; belly(b); ridge(b, back_line(b, -.6, .12, 1.) + b.tailpts[1:4], 13, lambda u: 3.0 - 1.8 * u, 1.3, 'spike', r=.95, k=.3); m.on(b.HF); g = m.group(); n = 11      # the frill that stands round its neck
    for i in range(n): a = math.radians(-128 + 256 * i / (n - 1)); m.limb(g, (-1.6, .2, 0), (-3.2, .4 + math.cos(a) * 7.6, math.sin(a) * 7.2), 1.6, 1.15 if i % 2 else 1.6, 'frill', k=1.4)
    m.on(None)
def blind_newt(b):
    m = b.m; belly(b); m.on(b.HF)
    for s in (1, -1):
        for i, (a, l) in enumerate(((62, 5.6), (30, 6.4), (-4, 5.4))): g = m.group(); A = V(-1.6, .8 - i * .7, 2.6 * s); d = V(-.55, math.sin(math.radians(a)), s * math.cos(math.radians(a)) * .9); E = A + unit(d) * l; m.limb(g, A, E, .85, .4, 'gill'); [m.limb(g, lerp(A, E, u), lerp(A, E, u) + V(-.9, 1.3, 0), .6, .3, 'gill', k=.3) for u in (.4, .7, .95)]
    m.on(None); P = b.tailpts; [m.limb(b.g, P[i] + V(0, .6, 0), P[i] + V(-1.0, 2.6 - i * .25, 0), 1.0, .4, 'gill', k=.8) for i in range(1, 5)]
def fen_croc(b): m = b.m; belly(b); P = back_line(b, -.5, .0, 1., 9) + b.tailpts[1:5]; [ridge(b, [q + V(0, 0, z * 1.5) for q in P], 13, lambda u: 1.7 - .7 * u, .5, 'scute', r=1.0, k=.3, seed=3 + int(z)) for z in (1, -1)]
def ember_drake(b):
    m = b.m; belly(b); ridge(b, back_line(b, -.6, -.0, 1.) + b.tailpts[1:5], 14, lambda u: 2.8 - 1.4 * u, 1.2, 'spike', r=1.0, k=.3); up = {'back': 26., 'hit': -14., 'run': 16. * math.sin(TAU * b.p['t'])}.get(b.p['anim'], 4. * math.sin(TAU * b.p['t']))
    for s in (1, -1):                                                # wings, folded back: an arm, and skin between three fingers
        A = b.S + V(-1.0, 5.0, 3.0 * s); B = A + rot(up) @ V(-4.4, 6.4, 3.4 * s); F_ = [B + rot(up) @ V(q) for q in ((-3.0, 6.4, 3.4 * s), (-9.0, 3.4, 4.0 * s), (-11.5, -2.0, 3.4 * s))]; g = m.group(); m.chain(g, [A, B], [1.5, 1.1], 'hide'); [m.limb(g, B, f, .95, .35, 'hide', k=.4) for f in F_]
        w = m.group(); pts = [F_[0], F_[1], F_[2], A + V(-3, -1, 0)]
        for i in range(3):
            for u in np.linspace(.12, .92, 5): m.limb(w, lerp(B, pts[i], u), lerp(B, pts[i + 1], u * .92), .6, .6, 'wing', k=1.0)
    m.on(b.HF); [m.limb(m.group(), (-1.4, 2.0, 1.7 * s), (-5.4, 4.8, 2.6 * s), 1.0, .3, 'horn') for s in (1, -1)]; m.on(None); e = b.tailpts[-1]; m.ball(m.group(), e, (2.4, 1.6, 1.0), 'spike', R=rot(30))
def tortoise(**k):
    o = dict(sx=8.6, hx=-7.6, sy=8.0, hy=8.0, chest=(4.4, 3.8, 5.0), barrel=(8.0, 3.6, 5.6), hips=(4.4, 3.8, 5.0), k=4., nbase=(3.0, .6), nang=24., nlen=6.4, nr=(2.8, 2.3), nmat='skin', head='turtle', hang=-16., hs=1.05, front=(4.6, 7.6, (3.2, 2.8, 1.4), (2.9, 2.4, 2.2, 2.1), 1.0), hind=(4.4, 7.6, (3.2, 2.8, 1.4), (2.9, 2.4, 2.2, 2.1), -.6),
             ha=-6., splay=.8, legm='skin', foot='stump', fs=1.0, stride=5.5, lift=1.4, bounce=.35, nod=1.2, tail=('thick', .5, (3., 3., 3.), (-30, -24, -10), 3.0), tbase=(-4.0, -1.), flex=0.); o.update(k); return o
def shell(b, r=(13.0, 9.6, 9.6), y=1.4, rim=True, plates=True, mat='shell', edge='edge'):
    """A domed shell in plates, with a rim."""
    m = b.m; g = b.sg = m.group(); c = b.T.p(-.2, y, 0); b.sc = c; b.sr = r; m.ball(g, c, r, mat, R=b.R); m.cutbox(g, c + V(0, -r[1], 0), (r[0] * 2, r[1] * .92, r[2] * 2), R=b.R)
    if rim: m.ring(g, c + V(0, .2, 0), r[0] * .97, r[2] * .97, 1.25, edge, k=.3, R=b.R)
    if plates:
        for x, h in ((-7.4, .62), (-2.6, .92), (2.6, .92), (7.4, .62)): m.shade(g, c + V(x, r[1] * h, 0), (.42, r[1], r[2] * 2), -1, R=rot(-x * 1.6))
        for s in (1, -1): m.shade(g, c + V(0, r[1] * .62, r[2] * .62 * s), (r[0] * 1.2, .42, 2.2), -1, R=rot(0, 0, 0))
def dome_tortoise(b):
    m = b.m; shell(b); c = b.sc + V(0, b.sr[1] - .6, 0); q = m.group(); m.limb(q, c + V(-2, 0, 0), c + V(-2.2, 4.4, 0), 1.5, 1.4, 'cactus'); m.limb(q, c + V(-2.1, 2.0, 0), c + V(-4.2, 3.4, 0), .9, .9, 'cactus', k=.4); m.limb(q, c + V(-4.2, 3.4, 0), c + V(-4.2, 5.0, 0), .9, .8, 'cactus', k=.3); q = m.group(); m.ball(q, c + V(2.2, 1.4, .4), (1.9, 1.7, 1.9), 'cactus'); m.ball(m.group(), c + V(-2.2, 5.6, 0), (1.1, .8, 1.1), 'bloom'); m.ball(m.group(), c + V(2.2, 3.2, .4), (1.1, .8, 1.1), 'bloom')
def shelf_tortoise(b):
    m = b.m; shell(b, (13., 8.4, 9.6)); g = m.group(); c = b.sc
    for i, (x, z) in enumerate(((-3, 0), (0, 2.4), (2.6, -1.6), (-1, -2.6), (3.6, 1.2), (-5, 1.6))): m.ball(g, c + V(x, b.sr[1] * .86 - abs(x) * .16, z), (3.2, 1.8, 3.0), 'moss', k=1.4)
    for x, h, s in ((-7.6, .30, 1), (-2.0, .22, 1), (4.0, .34, 1), (8.4, .20, 1), (-5.0, .26, -1), (2.0, .30, -1)): z = s * b.sr[2] * math.sqrt(max(0, 1 - (x / b.sr[0]) ** 2)) * .98; m.ball(m.group(), c + V(x, b.sr[1] * h, z), (2.8, .75, 1.9), 'shelf')
def marsh_snapper(b):
    m = b.m; shell(b, (13., 9.0, 9.8)); c = b.sc; r = b.sr
    for x in (-9.5, -5, 0, 5, 9.5):
        for z in (0, .62, -.62): y = math.sqrt(max(0, 1 - (x / r[0]) ** 2 - z * z)) * r[1]; q = c + V(x, y - .6, z * r[2]); d = unit(V(x / r[0] ** 2, y / r[1] ** 2, z / r[2])); m.limb(m.group(), q, q + d * 3.4, 1.5, .3, 'spike')


CREATURES = {
    'clover_stag': (deer(more=clover_stag), dict(horn=lambda A, B, C: C, spot='fur_cream', under='fur_cream')),
    'winter_elk': (deer(more=winter_elk, sx=7.2, hx=-8.0, sy=22.5, hy=21.8, chest=(5.8, 5.8, 4.2), barrel=(9.2, 4.8, 3.9), hips=(5.2, 5.0, 4.0), nang=50., nlen=9.6, nr=(3.9, 2.4), hs=1.08), dict(horn=lambda A, B, C: C)),
    'star_stag': (deer(more=star_stag, tail=('flow', .8)), dict(horn=lambda A, B, C: C, mane=lambda A, B, C: B, under=lambda A, B, C: A, hoof=lambda A, B, C: B, iris='magic_violet')),
    'maple_stag': (deer(more=maple_stag, sx=7.0, chest=(5.5, 5.6, 4.1), barrel=(9.0, 4.7, 3.8)), dict(horn='bark', mane=lambda A, B, C: B, under=lambda A, B, C: C)),
    'burrow_fox': (dog(scale=0.84, more=burrow_fox, tail=('brush', 1.0, (4., 4.4, 4.4, 3.4), (-6, 12, 24, 30))), dict(sock=lambda A, B, C: C, tip=lambda A, B, C: B)),
    'thorn_fox': (dog(scale=0.86, more=thorn_fox, tail=('brush', 1.0, (4., 4.4, 4.4, 3.4), (-6, 12, 24, 30))), dict(hide=lambda A, B, C: B, under=lambda A, B, C: A, tip=lambda A, B, C: A, sock='bark_dark', leaf='leaf')),
    'moss_wolf': (dog(more=moss_wolf, sx=7.6, hx=-7.6, sy=16.4, hy=15.8, chest=(5.8, 5.8, 4.5), barrel=(8.8, 4.4, 3.9), hips=(5.0, 4.8, 4.1), nlen=6.0, nr=(4.4, 3.4), hs=1.16, mz=5.0, eye='keen', front=(2.7, 14.0, (5.6, 5.4, 2.8), (2.8, 1.7, 1.35, 1.25), .4), hind=(2.8, 14.0, (5.8, 5.8, 4.4), (3.6, 2.0, 1.35, 1.25), -1.4), fs=1.1, stride=10.5, lift=3.4, tail=('brush', 1.12, (4., 4., 4., 3.), (-34, -28, -14, -4)), ruff='under'), dict(moss='leaf', under=lambda A, B, C: C, tip=lambda A, B, C: A)),
    'dust_jackal': (dog(more=dust_jackal, earl=5.6, tail=('brush', .82, (4., 4., 4., 3.), (-40, -34, -20, -8)), eye='keen'), dict(saddle='bark_dark', under=lambda A, B, C: C, tip='bark_dark', hide=lambda A, B, C: B)),
    'ash_hound': (dog(more=ash_hound, sx=7.4, hx=-7.4, sy=15.8, hy=15.2, chest=(5.4, 5.6, 4.1), barrel=(8.6, 3.8, 3.4), hips=(4.6, 4.5, 3.8), nlen=6.2, nr=(3.8, 2.9), hs=1.08, mz=5.4, earl=4.6, ruff=False, eye='glow', front=(2.5, 13.6, (5.6, 5.2, 2.6), (2.5, 1.5, 1.15, 1.1), .4), hind=(2.6, 13.6, (5.8, 5.6, 4.2), (3.3, 1.8, 1.2, 1.1), -1.4), fs=1.0, stride=10.5, lift=3.2, tail=('brush', .7, (4., 4., 4., 3.), (0, 8, 16, 24))), dict(flame='fire', under=lambda A, B, C: A, iris='fire', tip='fire', inear='ember')),
    'laughing_hyena': (dog(more=laughing_hyena, sx=6.4, hx=-6.6, sy=15.4, hy=12.4, chest=(5.0, 5.2, 4.0), barrel=(7.6, 4.0, 3.6), hips=(4.2, 4.1, 3.6), nang=32., nlen=6.4, nr=(4.0, 3.2), hs=1.12, mz=4.4, earl=3.4, ruff=False, eye='keen', front=(2.4, 13.4, (5.6, 5.0, 2.6), (2.5, 1.5, 1.2, 1.15), .4), hind=(2.4, 11.0, (4.6, 4.4, 3.4), (3.0, 1.7, 1.2, 1.1), -1.2), fs=1.0, stride=9., lift=3.0, tail=('brush', .6, (3., 3., 3., 2.5), (-50, -54, -50, -40))), dict(spot='bark_dark', mane='bark', under=lambda A, B, C: A, tip='bark_dark', iris='petal_yellow')),
    'frost_lynx': (dog(more=frost_lynx, head='cat', sx=6.8, hx=-6.8, sy=14.2, hy=14.4, chest=(4.9, 4.9, 3.9), barrel=(7.8, 4.0, 3.5), hips=(4.8, 4.8, 4.0), nlen=5.2, nr=(3.8, 3.3), hs=1.1, hang=-8., front=(2.4, 12.2, (5.0, 4.6, 2.2), (2.5, 1.7, 1.4, 1.35), .4), hind=(2.6, 12.4, (5.2, 5.0, 3.6), (3.4, 2.0, 1.45, 1.35), -1.2), fs=1.22, stride=9., lift=2.9, tail=('stub', 1.4)), dict(spot='slate', dark='coal', under=lambda A, B, C: 'petal_white', iris='petal_yellow')),
    'meadow_hopper': (hare(more=meadow_hopper), dict(nose='cloth_pink')),
    'snow_hare': (hare(more=snow_hare, chest=(4.2, 4.1, 3.5), barrel=(5.6, 4.4, 3.9), hips=(4.9, 5.0, 4.3), hs=1.02, earl=6.6), dict(hide=lambda A, B, C: B, under=lambda A, B, C: C, dark='coal', nose='cloth_pink', inear='cloth_pink')),
    'leaf_hare': (hare(more=leaf_hare), dict(hide=lambda A, B, C: B, under=lambda A, B, C: 'fur_cream', dark='bark_dark', nose='coal')),
    'surf_otter': (otter(more=surf_otter), dict(under=lambda A, B, C: C)),
    'pasture_ram': (ram(more=pasture_ram), dict(face='coal', leg='coal', horn=lambda A, B, C: C)),
    'thunder_ram': (ram(more=thunder_ram, nang=28.), dict(face=lambda A, B, C: B, leg=lambda A, B, C: A, horn=lambda A, B, C: C, spark='petal_yellow')),
    'quartz_ram': (ram(more=quartz_ram), dict(face=lambda A, B, C: A, leg=lambda A, B, C: A, horn=lambda A, B, C: C, shard='crystal_blue')),
    'mesa_ram': (ram(more=mesa_ram, sx=5.8, hx=-6.0, sy=16.2, hy=15.8, chest=(4.8, 5.2, 3.7), barrel=(7.6, 4.3, 3.5), hips=(4.6, 4.6, 3.6), nang=46., nlen=6.6, nr=(3.4, 2.4), front=(2.3, 14.0, (5.4, 5.0, 3.2), (2.4, 1.4, 1.1, 1.0), .4), hind=(2.4, 14.0, (5.8, 5.4, 4.4), (3.0, 1.6, 1.1, 1.0), -1.2), stride=8.5, lift=3.2, tail=('stub', 1.0)), dict(face=lambda A, B, C: A, leg=lambda A, B, C: A, sock='bark_dark', beard='bark_dark', horn='bark_dark', under=lambda A, B, C: C)),
    'elder_bear': (bear(more=elder_bear, grain=(2.0, (1.6, .6, 1), .06)), dict(moss='leaf', muzzle=lambda A, B, C: B)),
    'woolly_yak': (yak(more=woolly_yak, grain=(1.8, (.6, 1.8, 1), .10)), dict(mane=lambda A, B, C: B, hide=lambda A, B, C: B, muzzle='stone_warm', horn=lambda A, B, C: C)),
    'plains_bison': (yak(more=plains_bison, tail=('whip', 1.1), hips=(6.4, 6.4, 5.4), barrel=(10.2, 6.8, 5.8), grain=(1.9, (1.2, .8, 1), .08)), dict(mane=lambda A, B, C: A, hide=lambda A, B, C: B, tuft=lambda A, B, C: A, muzzle='coal', horn=lambda A, B, C: C)),
    'thistle_boar': (boar(more=thistle_boar), dict(hide=lambda A, B, C: 'wood_dark' if A == 'dirt' else A, under=lambda A, B, C: 'wood_dark' if A == 'dirt' else A, leg=lambda A, B, C: ('wood_dark' if A == 'dirt' else A, dict(cuts=(.45, .75, 1.1))), snout='clay', leaf=lambda A, B, C: (B, dict(cuts=(.16, .34, .56), hi=5, line=1)), leaf2=lambda A, B, C: (B, dict(cuts=(.30, .55, .95), line=1)), bloom=lambda A, B, C: C, tuft=lambda A, B, C: 'wood_dark' if A == 'dirt' else A)),
    'harvest_boar': (boar(more=harvest_boar), dict(under=lambda A, B, C: B, leg=lambda A, B, C: (A, dict(cuts=(.45, .75, 1.1))), snout='clay', mane=lambda A, B, C: C, lf1='leaf_red', lf2='leaf_gold', lf3='leaf_autumn')),
    'sand_skink': (lizard(scale=0.8, more=sand_skink), dict(stripe=lambda A, B, C: C, under='fur_cream', eye='coal')),
    'ember_salamander': (lizard(more=ember_salamander, chest=(4.7, 3.6, 3.9), barrel=(7.0, 3.7, 4.1), hs=1.12, tail=('thick', 1., (4., 4., 4., 4., 3.), (-16, 0, 22, 44, 60)), eye='dot'), dict(spot=lambda A, B, C: 'bark', under=lambda A, B, C: C, flame='fire')),
    'shard_lizard': (lizard(more=shard_lizard, sx=7.4, hx=-7.4, sy=8.4, hy=7.8, chest=(5.4, 4.2, 4.6), barrel=(8.2, 4.1, 4.6), hips=(5.0, 4.0, 4.2), hs=1.2, front=(4.0, 7.4, (3.8, 3.4, 1.4), (2.3, 1.7, 1.4, 1.3), .8), hind=(3.8, 7.4, (4.0, 3.6, 1.6), (2.7, 1.8, 1.4, 1.3), -.2), fs=1.05), dict(shard=lambda A, B, C: (B, dict(gloss=.97)), under=lambda A, B, C: A)),
    'clay_lizard': (lizard(scale=0.88, more=clay_lizard, sx=6.6, hx=-6.6, sy=7.6, hy=7.2, chest=(4.8, 3.7, 4.0), barrel=(7.4, 3.6, 4.0), hs=1.08, nang=30., nlen=4.4, front=(3.6, 6.8, (3.4, 3.2, 1.4), (2.0, 1.5, 1.2, 1.1), .8), hind=(3.4, 6.8, (3.6, 3.4, 1.6), (2.4, 1.6, 1.2, 1.1), -.2)), dict(frill=lambda A, B, C: C, spike='bark_dark', under='clay')),
    'blind_newt': (lizard(scale=0.78, more=blind_newt, hs=1.1, eye='tiny', chest=(4.3, 3.4, 3.7)), dict(gill=lambda A, B, C: C, under=lambda A, B, C: A)),
    'fen_croc': (lizard(more=fen_croc, sx=9.6, hx=-9.6, sy=8.6, hy=8.2, chest=(6.0, 4.6, 5.4), barrel=(10.4, 4.6, 5.6), hips=(5.6, 4.4, 5.0), nlen=3.0, nr=(4.6, 4.2), nang=8., head='croc', hang=-4., hs=1.12, front=(4.8, 7.8, (4.0, 3.6, 1.6), (2.7, 2.0, 1.7, 1.6), .8), hind=(4.6, 7.8, (4.2, 3.8, 1.8), (3.2, 2.1, 1.7, 1.6), -.2), fs=1.25, stride=8.5, tail=('thick', 1.5, (5., 5., 5., 5., 5.), (-22, -14, -2, 8, 14), 3.4), cx=2), dict(scute=lambda A, B, C: (A, dict(shift=-1)), under=lambda A, B, C: B)),
    'ember_drake': (lizard(more=ember_drake, sx=8.0, hx=-8.0, sy=13.0, hy=12.0, chest=(6.4, 6.0, 5.2), barrel=(9.0, 5.2, 4.8), hips=(6.0, 5.4, 4.8), nang=48., nlen=9.0, nr=(4.4, 3.2), hang=-34., hs=1.3, front=(4.0, 11.6, (5.2, 4.8, 1.8), (3.0, 2.1, 1.7, 1.6), .6), hind=(4.2, 11.4, (5.4, 5.0, 2.8), (4.0, 2.4, 1.8, 1.6), -.6), ha=-16., splay=.8, fs=1.3, stride=10., lift=2.8, tail=('thick', 1.4, (5., 5., 5., 5., 4.), (-34, -22, -4, 12, 24), 3.3)), dict(wing=lambda A, B, C: (B, dict(shift=0)), spike='bark_dark', horn='fur_cream', under='sandstone')),
    'dome_tortoise': (tortoise(more=dome_tortoise), dict(shell=lambda A, B, C: B, edge=lambda A, B, C: A, skin=lambda A, B, C: 'stone_warm', cactus='leaf_dark', bloom='petal_red', hide='stone_warm')),
    'shelf_tortoise': (tortoise(more=shelf_tortoise, eye='tiny'), dict(shell=lambda A, B, C: A, edge='bark', skin='stone_warm', hide='stone_warm', moss=lambda A, B, C: B, shelf='cloth_red')),
    'marsh_snapper': (tortoise(more=marsh_snapper, hs=1.3, eye='keen', nr=(3.4, 2.8), tail=('thick', .8, (4., 4., 4.), (-20, -8, 4), 3.2)), dict(shell=lambda A, B, C: B, edge=lambda A, B, C: A, skin='leaf_dark', hide='leaf_dark', spike='fur_cream')),
}


for n_, (o_, c_) in BI.BIRDS.items(): CREATURES[n_] = (dict(o_, make=BI.Bird, moves=BI.Bird.pose), {**dict(bill2=c_.get('bill'), wing=lambda A, B, C: A, tips=lambda A, B, C: A), **c_})
for n_, (o_, c_) in BU.BUGS.items(): CREATURES[n_] = (dict(o_, make=BU.Bug, moves=BU.Bug.pose), c_)
for n_, (o_, c_) in WA.WALKERS.items(): CREATURES[n_] = ({**dict(side=24), **o_, **dict(build=WA.Walker, moves=WA.Walker.pose)}, c_)
for n_, (o_, c_) in SO.SOFT.items(): CREATURES[n_] = ({**o_, **dict(build=SO.Soft, moves=SO.Soft.pose)}, c_)
