"""1.28.0: the thirty-six chiefs of the villages, modeled like their own people (art400_folk.py) and half as large again: twelve who hold a zone's first boss fight, and the heads of
the other twenty-four. What sets each apart is on him: what he wears, what he has taken, what his trade is.
"""
from art400_lords import *
from art400_folk import *
from art400_lords import crystal, ball_eye, tuftline


# ==================================================================== what chiefs have about them
def teeth_on(b, n=9, y=.98, mat='fang'):
    """A string of teeth round the neck."""
    m = b.m; T = b.TF; o = b.o; h = o['tor'] * y; r = m.group(); d = o.get('deep', 2.7) * o.get('stout', 1.); P = [T.p(math.cos(a) * (d + .9), h - 1.6 * math.cos(a), math.sin(a) * o['shw'] * .74) for a in np.linspace(-1.35, 1.35, n)]; m.chain(r, P, [.32] * n, 'cord', kin=.2); [m.limb(m.group(), p, p + V(.2, -1.7 - .4 * (i % 2), 0), .52, .14, mat) for i, p in enumerate(P)]
def belt_things(b, L):
    """What hangs at his belt: (what, where round him in degrees, how large)."""
    m = b.m; T = b.TF; o = b.o; d = o.get('deep', 2.7) * o.get('stout', 1.) + 1.0; w = o.get('hipw', 2.) * 1.1 * o.get('stout', 1.) + 1.2
    for kind, a, k in L:
        a = math.radians(a); c = T.p(math.cos(a) * d, .2, math.sin(a) * w); out = V(math.cos(a), 0, math.sin(a))
        if kind == 'bottle': g = m.group(); m.ball(g, c + out * .8 + V(0, -1.7 * k, 0), (.95 * k, 1.2 * k, .95 * k), 'brew'); m.limb(g, c + out * .8 + V(0, -.8 * k, 0), c + out * .8 + V(0, .2 * k, 0), .45 * k, .45 * k, 'brew2')
        elif kind == 'brew2': g = m.group(); m.ball(g, c + out * .8 + V(0, -1.7 * k, 0), (.95 * k, 1.2 * k, .95 * k), 'brew2'); m.limb(g, c + out * .8 + V(0, -.8 * k, 0), c + out * .8 + V(0, .2 * k, 0), .45 * k, .45 * k, 'wood')
        elif kind == 'rope': g = m.group(); [m.ring(g, c + out * .7 + V(0, -1.6 * k + i * .5, 0), 1.5 * k, 1.5 * k, .36 * k, 'cord', R=rot(90 + 8 * i, math.degrees(a))) for i in range(3)]
        elif kind == 'purse': g = m.group(); m.ball(g, c + out * .9 + V(0, -1.5 * k, 0), (1.3 * k, 1.4 * k, 1.4 * k), 'purse'); m.limb(g, c + out * .9 + V(0, -.4 * k, 0), c + out * .9 + V(0, .4 * k, 0), .5 * k, .8 * k, 'purse'); m.paint(g, c + out * .9 + V(0, -.2 * k, 0), (1.2, .35, 1.2), 'trim')
        elif kind == 'lamp': p = c + out * 1.2 + V(0, -2.2 * k, 0); m.limb(m.group(), c, p + V(0, 1.2 * k, 0), .22, .22, 'trim'); m.box(m.group(), p, (1.0 * k, 1.2 * k, 1.0 * k), 'lamp', r=.3); m.cone(m.group(), p + V(0, 1.4 * k, 0), .35, 1.3 * k, .7 * k, 'trim', r=.1); m.cone(m.group(), p - V(0, 1.3 * k, 0), .28, 1.2 * k, 1.2 * k, 'trim', r=.1)
        elif kind == 'key': g = m.group(); p = c + out * .7; m.ring(g, p + V(0, -.4, 0), .8 * k, .8 * k, .26, 'trim', R=rot(90, math.degrees(a))); [m.limb(g, p + V(0, -1.0, 0), p + V(.3 * i, -3.0 * k, .4 * i), .28, .28, 'trim') for i in (-1, 1)]
        elif kind == 'skull': p = c + out * 1.2 + V(0, -1.4 * k, 0); g = m.group(); m.ball(g, p, (1.3 * k, 1.2 * k, 1.3 * k), 'bone'); m.ball(g, p + out * .5 + V(0, -.9 * k, 0), (.8 * k, .6 * k, .8 * k), 'bone', k=.3); [m.paint(g, p + out * 1.1 + np.cross(out, V(0, 1, 0)) * .5 * k * e + V(0, .1, 0), .42 * k, 'ink') for e in (1, -1)]
def apron(b, mat='apron', long=5.4):
    m = b.m; T = b.TF; o = b.o; d = o.get('deep', 2.7) * o.get('stout', 1.) + o.get('belly', 0.); w = o.get('hipw', 2.) * o.get('stout', 1.); h = o['tor']; g = m.group(); m.on(T); sw = .4 * math.sin(TAU * b.p['t']); [m.limb(g, (d + .55 - abs(z) * .10, h * .62, z * w * .7), (d + 1.1 - abs(z) * .16, 1.0 - long + sw, z * w * 1.1), .85, 1.05, mat, k=1.2) for z in (-1.2, -.6, 0, .6, 1.2)]; m.on(None); return g
def pack(b, mat='wood', **k):
    m = b.m; T = b.TF; o = b.o; m.on(T); d = o.get('deep', 2.7) * o.get('stout', 1.); g = m.group(); m.box(g, (-d - 2.2, o['tor'] * .62, 0), (1.9, 3.4, 3.2), mat, r=.5); [m.shade(g, (-d - 4.0, o['tor'] * .62, z), (.8, 3.4, .3), -1) for z in (-1.6, 0, 1.6)]; [m.limb(m.group(), (-d, o['tor'] * .95, 2.0 * s), (d + .5, o['tor'] * .7, 2.4 * s), .45, .45, 'belt') for s in (1, -1)]; m.on(None); return V(-d - 2.2, o['tor'] * .62, 0)
def spines(b, mat, n=7, h=4.0, r=1.0, y0=.35, y1=1.02, spread=2.6, seed=2):
    m = b.m; T = b.TF; o = b.o; rng = np.random.RandomState(seed); d = o.get('deep', 2.7) * o.get('stout', 1.)
    for i in range(n): u = i / (n - 1); z = ((-1) ** i) * spread * (.3 + .7 * rng.rand()); c = T.p(-d * .8, o['tor'] * (y0 + (y1 - y0) * u), z); yield c, T.R @ unit(V(-1, .55 + .5 * u, z * .16)), h * (.75 + .4 * rng.rand()) * (.8 + .4 * u), r
def wing_pair(b, mat, vein, k=1.):
    """Two bats' wings, folded unless he strikes."""
    m = b.m; p = b.p; T = b.TF; o = b.o; up = {'back': 1., 'hit': .5, 'burst': 1., 'gather': .2, 'hurt': .7}.get(p['anim'], .28 + .06 * math.sin(TAU * p['t'])); d = o.get('deep', 2.7)
    for s in (1, -1):
        A = T.p(-d, o['tor'] * .82, 1.5 * s); B = A + b.CF.R @ V(-3.4, 3.6 + 3.0 * up, (3.6 + 4.6 * up) * s) * k; F_ = [B + b.CF.R @ V(q) * k for q in ((-2.4 - 1.0 * up, 5.2, (1.6 + 5.4 * up) * s), (-6.0, .8 + 1.4 * up, (2.4 + 6.0 * up) * s), (-5.6, -5.4, (1.6 + 4.2 * up) * s))]; q = m.group(); m.chain(q, [A, B], [1.1 * k, .85 * k], vein); [m.limb(q, B, f, .7 * k, .22, vein) for f in F_]; w = m.group(); E = F_ + [A + b.CF.R @ V(-2.4, -3.0, .4 * s) * k]
        for i in range(3):
            for u in np.linspace(.12, .94, 6): m.limb(w, lerp(B, E[i], u), lerp(B, E[i + 1], u * .92), .45, .45, mat, k=.9)


# ==================================================================== hats of their own
@hat
def t_leaves(b, k):
    """A crown of brambles and last year's leaves."""
    m = b.m; q = m.group(); rng = np.random.RandomState(3); m.ball(q, (-.6 * k, 1.8 * k, 0), (4.9 * k, 3.4 * k, 5.1 * k), 'hat'); m.cutbox(q, (0, -1.4 * k, 0), (12, 3.2 * k, 12), R=rot(-6)); [m.limb(q, (math.cos(a) * 4.0 * k - .6 * k, 2.2 * k, math.sin(a) * 4.2 * k), (math.cos(a) * 6.6 * k - .8 * k, (2.0 + rng.rand() * 1.6) * k, math.sin(a) * 6.8 * k), 1.5 * k, .25, 'hat', k=.5) for a in np.linspace(0, TAU, 13)[:-1]]
    for s in (1, -1): h = m.group(); m.chain(h, [(-1.0 * k, 3.8 * k, 1.8 * k * s), (-1.4 * k, 7.0 * k, 3.6 * k * s), (-.2 * k, 10.0 * k, 4.4 * k * s)], [.85 * k, .7 * k, .18], 'horn', kin=.4); m.limb(h, (-1.4 * k, 6.8 * k, 3.5 * k * s), (-3.6 * k, 8.8 * k, 5.2 * k * s), .6 * k, .16, 'horn'); m.limb(h, (-.9 * k, 8.4 * k, 4.0 * k * s), (1.6 * k, 9.6 * k, 5.4 * k * s), .5 * k, .15, 'horn')
@hat
def t_rain(b, k): m = b.m; q = m.group(); m.ball(q, (-.7 * k, .7 * k, 0), (5.0 * k, 4.8 * k, 4.8 * k), 'hat'); m.cut(q, (4.4 * k, -.9 * k, 0), (3.2 * k, 3.4 * k, 3.2 * k)); m.cutbox(q, (0, -6.6 * k, 0), (12, 3.4 * k, 12)); m.cone(q, (1.2 * k, 2.6 * k, 0), .45 * k, 1., 1., 'hat', sx=5.6 * k, sz=5.0 * k, R=rot(-10), r=.3); [m.limb(q, (-3.4 * k, -2.0 * k, z), (-4.8 * k, -5.2 * k, z * 1.3), 1.6 * k, .9 * k, 'hat', k=1.0) for z in (-1.8 * k, 0, 1.8 * k)]
@hat
def t_wolf(b, k):
    """A wolf's head over his own."""
    m = b.m; q = m.group(); m.ball(q, (-.5 * k, 2.2 * k, 0), (4.8 * k, 3.8 * k, 4.9 * k), 'pelt'); m.cutbox(q, (0, -2.0 * k, 0), (12, 3.6 * k, 12), R=rot(-10)); m.limb(q, (2.0 * k, 4.4 * k, 0), (6.6 * k, 3.6 * k, 0), 2.2 * k, 1.2 * k, 'pelt', k=1.2); m.ball(m.group(), (7.7 * k, 4.0 * k, 0), .75 * k, 'ink'); [m.limb(q, (-.4 * k, 5.0 * k, 2.2 * k * s), (-1.2 * k, 8.4 * k, 3.2 * k * s), 1.4 * k, .3, 'pelt', k=.5) for s in (1, -1)]; [m.limb(m.group(), (x * k, 3.0 * k, z * k * s), (x * k, 1.5 * k, z * k * s), .42 * k, .14, 'fang') for x, z in ((6.4, 1.0), (4.8, 1.7), (3.2, 2.4)) for s in (1, -1)]; [m.paint(q, (3.0 * k, 5.4 * k, 1.8 * k * s), .5 * k, 'ink') for s in (1, -1)]; [m.limb(q, (-3.4 * k, .4 * k, z * k), (-5.6 * k, -4.6 * k, z * 1.4 * k), 1.6 * k, .5, 'pelt', k=.9) for z in (-2.4, -.8, .8, 2.4)]
@hat
def t_blaze(b, k):
    """His hair is on fire. It always is."""
    m = b.m; t = b.p['t']; q = m.group(); [m.chain(q, [(x * k, 2.8 * k, z * k), (x * k - 1.0 * k + math.sin(TAU * (t * 2 + i * .3)) * .6, (2.8 + h * .55) * k, z * 1.1 * k), (x * k - 2.4 * k + math.sin(TAU * (t * 2 + i * .3 + .2)) * 1.1, (2.8 + h) * k, z * 1.2 * k)], [1.7 * k, 1.2 * k, .18], 'flame', k=.8) for i, (x, z, h) in enumerate(((1.6, 0, 5.0), (.4, 1.9, 6.0), (.4, -1.9, 5.6), (-1.6, .7, 7.6), (-1.8, -1.2, 7.0), (-3.4, .2, 5.6), (-3.0, 2.4, 4.6), (-3.0, -2.4, 4.8)))]
@hat
def t_plumes(b, k): m = b.m; m.cone(m.group(), (-.4 * k, 2.2 * k, 0), .75 * k, 1., 1., 'band', sx=4.7 * k, sz=4.7 * k, R=rot(-8), r=.15); [m.limb(m.group(), (-2.6 * k, 3.0 * k, z * k), (-4.4 * k + abs(z) * .4, (9.6 - abs(z) * 1.1) * k, z * 2.0 * k), 1.0 * k, .5, 'feather' if i % 2 else 'feather2') for i, z in enumerate((-1.8, -.9, 0, .9, 1.8))]
@hat
def t_ironhelm(b, k):
    m = b.m; q = m.group(); m.ball(q, (-.2 * k, 1.2 * k, 0), (4.8 * k, 4.4 * k, 4.8 * k), 'helm'); m.cutbox(q, (0, -3.0 * k, 0), (12, 4.0 * k, 12), R=rot(-4)); m.cone(m.group(), (-.2 * k, 1.1 * k, 0), .62 * k, 1., 1., 'trim', sx=5.0 * k, sz=5.0 * k, R=rot(-4), r=.15); m.limb(m.group(), (-.4 * k, 5.2 * k, 0), (-.6 * k, 7.0 * k, 0), .7 * k, .5 * k, 'trim'); f = m.group(); sw = b.p['tail'] * .5; m.chain(f, [(-.6 * k, 6.6 * k, 0), (-3.4 * k, 8.4 * k, 0), (-7.0 * k, 6.2 * k + sw, 0), (-8.6 * k, 2.0 * k + sw, 0)], [1.1 * k, 1.6 * k, 1.3 * k, .3], 'plume', kin=1.0)


# ==================================================================== on their people's bodies
B1 = dict(big=1, scale=2.05, hs=1.0)                                # the head of a village
B2 = dict(big=1, scale=2.35, hs=1.04)                               # the first boss of a zone
def chief(base, more=None, big=False, **k):
    f = base.get('make', folk); o = dict(base); o.update(B2 if big else B1); o.update(k)
    if more:
        def draw(b, f=f, more=more): f(b); more(b)
        o['make'] = draw
    return o
def person2(**k): return person_(**{**dict(leg=8.4, tor=9.0, shw=5.0, hipw=2.4, ua=4.8, fa=4.4, stout=1.12, head_at=(.8, 4.8, 0)), **k})
def rideron(more=None, **k):
    """A chief on a horse's own legs."""
    o = centaur(sx=7.8, hx=-8.4, front=(2.9, 14.2, (5.8, 5.2, 3.0), (2.8, 1.6, 1.25, 1.15), .4)); o.update(big=1, eye='none')
    return o, k, more
def m_lookout(b): teeth_on(b); belt_things(b, (('rope', 60, 1.2), ('rope', 118, 1.0), ('key', 14, 1.)))
def m_hedge(b): belt_things(b, (('purse', 40, .9),))
def m_orchard(b): m = b.m; c = pack(b, 'wood'); m.on(b.TF); [m.ball(m.group(), c + V(x, 3.8 + .4 * (i % 2), z), 1.15, 'cloth_red' if i % 3 else 'leaf') for i, (x, z) in enumerate(((-.8, -1.8), (.8, -1.2), (-.6, 0.), (.8, .9), (-.8, 1.9)))]; m.on(None)
def m_thorn(b): m = b.m; [m.limb(m.group(), c, c + d * h, r, .14, 'thorn') for c, d, h, r in spines(b, 'thorn', 9, 5.4, 1.05)]; [m.limb(m.group(), b.j[s]['sh'] + V(x, 1.6, .6 * s), b.j[s]['sh'] + V(x * 1.6 - .4, 5.4, 2.4 * s), .85, .14, 'thorn') for s in (1, -1) for x in (-1.3, .2, 1.6)]; belt_things(b, (('skull', 50, 1.),))
def m_logging(b): belt_things(b, (('rope', 100, 1.1),))
def m_web(b): m = b.m; T = b.TF; q = m.group(); m.on(T); [m.limb(q, (math.cos(a) * 2.6, b.o['tor'] * 1.02, math.sin(a) * 3.4), (math.cos(a) * 5.4, b.o['tor'] * .62, math.sin(a) * 6.4), .30, .24, 'web') for a in np.linspace(0, TAU, 11)[:-1]]; [m.ring(q, (0, b.o['tor'] * y, 0), r, r * 1.18, .22, 'web') for y, r in ((.88, 3.8), (.72, 4.9))]; m.on(None); belt_things(b, (('skull', 40, .9), ('bottle', 90, .9)))
def m_mill(b): hold(b, 'scythe', 1.25); apron(b, 'apron', 6.4); belt_things(b, (('purse', 80, 1.2),)); m = b.m; T = b.TF; m.on(T); c = V(-4.8, b.o['tor'] * .60, 0); g = m.group(); m.cone(g, c, 1.1, 5.0, 5.0, 'stone', R=rot(90 - 8), r=.3); m.cut(g, c, (3, 1.2, 1.2)); [m.shade(g, c + V(-1.0, math.cos(a) * 2.9, math.sin(a) * 2.9), (.7, 1.9 if abs(math.cos(a)) > .5 else .3, .3 if abs(math.cos(a)) > .5 else 1.9), -2) for a in np.linspace(0, TAU, 7)[:-1]]; m.on(None)      # a millstone on his back
def m_hamlet(b): m = b.m; belt_things(b, (('lamp', 70, 1.),))
def m_crows(b): m = b.m; c = b.j[-1]['sh'] + V(-.4, 2.6, -.8); k = m.group(); m.ball(k, c, (2.0, 1.45, 1.3), 'fur', R=rot(24)); m.ball(k, c + V(1.8, 1.5, 0), 1.1, 'fur', k=.5); m.limb(m.group(), c + V(2.6, 1.5, 0), c + V(4.2, 1.1, 0), .42, .14, 'beak'); m.limb(k, c + V(-1.2, -.4, 0), c + V(-4.0, -1.4, 0), .85, .45, 'fur', k=.5)
def m_fort(b): m = b.m; T = b.TF; m.on(T); [m.ball(m.group(), (b.o.get('deep', 2.7) * b.o['stout'] + .7, b.o['tor'] * (.86 - i * .17), 1.7 * s), .55, 'trim') for i in range(4) for s in (1, -1)]; m.on(None); [m.cone(m.group(), b.j[s]['sh'] + V(0, 1.2, .4 * s), .5, 2.9, 2.5, 'trim', r=.15) for s in (1, -1)]; [m.limb(m.group(), b.j[s]['sh'] + V(math.cos(a) * 2.5, 1.1, .4 * s + math.sin(a) * 2.5), b.j[s]['sh'] + V(math.cos(a) * 2.9, -.9, .4 * s + math.sin(a) * 2.9), .42, .3, 'trim') for s in (1, -1) for a in np.linspace(0, TAU, 9)[:-1]]; belt_things(b, (('key', 40, 1.2), ('purse', 100, 1.)))
def m_reach(b): belt_things(b, (('bottle', 60, 1.), ('purse', 110, .9)))
def m_beacon(b): belt_things(b, (('lamp', 60, 1.1),))
def m_coven(b): belt_things(b, (('bottle', 20, 1.2), ('brew2', 52, 1.1), ('bottle', 84, 1.1), ('skull', -40, 1.0), ('brew2', 116, 1.))); teeth_on(b, 7, mat='bone')
def m_pumps(b): apron(b, 'apron', 4.6); belt_things(b, (('key', 100, 1.1),))
def m_stilts(b): teeth_on(b); belt_things(b, (('rope', 80, 1.),))
def m_farm(b):
    m = b.m
    for c, d, h, r in spines(b, 'cap', 6, 3.4, .8, .3, .95, 3.0): m.limb(m.group(), c, c + d * h, .65, .5, 'gill'); q = m.group(); R = rot(math.degrees(math.atan2(d[1], d[0])) - 90); m.ball(q, c + d * h, (1.9, 1.5, 1.9), 'cap', R=R); m.cutbox(q, c + d * (h - 1.7), (4, 1.4, 4), 'gill', R=R)
    belt_things(b, (('purse', 40, 1.1), ('purse', 90, 1.0)))
def m_glow(b): belt_things(b, (('lamp', 60, 1.),))
def m_hollow(b): teeth_on(b, 7)
def m_dig(b): apron(b, 'apron', 5.0); belt_things(b, (('lamp', 74, 1.2), ('skull', -50, 1.)))
def m_oss(b): belt_things(b, (('skull', 60, 1.), ('skull', 110, .9)))
def m_market(b): m = b.m; belt_things(b, (('purse', 24, 1.2), ('purse', 66, 1.3), ('key', 104, 1.1), ('purse', -40, 1.1))); T = b.TF; r = m.group(); [m.ball(r, T.p(math.cos(a) * 4.4, b.o['tor'] * .86 - 1.6 * math.cos(a), math.sin(a) * b.o['shw'] * .80), .62, 'trim') for a in np.linspace(-1.4, 1.4, 11)]
def m_forge(b): apron(b, 'apron', 6.0); m = b.m; [m.ring(m.group(), lerp(b.j[s]['el'], b.j[s]['wr'], u), 2.0, 2.0, .5, 'plate', R=rot(math.degrees(math.atan2((b.j[s]['wr'] - b.j[s]['el'])[1], (b.j[s]['wr'] - b.j[s]['el'])[0])) - 90)) for s in (1, -1) for u in (.45, .85)]; belt_things(b, (('key', 100, 1.),))
def m_cult(b): wing_pair(b, 'wingm', 'skin', .95)
def m_roost(b): wing_pair(b, 'wingm', 'skin', 1.05); teeth_on(b, 7)
def m_mine(b): apron(b, 'apron', 4.0); belt_things(b, (('lamp', 60, 1.1), ('rope', 110, 1.)))
def m_claims(b): belt_things(b, (('purse', 60, 1.),))
def m_warrens(b): [crystal(b, c, d, h, r, 'shard' if i % 2 else 'shard2') for i, (c, d, h, r) in enumerate(spines(b, 'shard', 8, 5.4, 1.05))]
def m_camp(b): [crystal(b, c, d, h, r, 'shard') for c, d, h, r in spines(b, 'shard', 9, 7.4, 1.35, .3, 1.05, 3.6)]; teeth_on(b)
def m_barrow(b): belt_things(b, (('skull', 50, 1.), ('key', 100, 1.)))
def m_seals(b): teeth_on(b, 7); belt_things(b, (('rope', 80, 1.),))
def horse(o, kw, more, big):
    k = dict(kw); k.update(big=1)
    def draw(b): rider(b, k); more and more(b)
    o.update(more=draw, scale=1.95 if big else 1.72); return o
def cloth_on(b, mat='trap', trim='trim', long=4.4):
    """A horse's cloth, with a hem."""
    m = b.m; M = b.M; q = m.group(); m.ball(q, M + V(-1.2, .3, 0), (8.4, 5.6, 5.0), mat, R=b.R); m.cutbox(q, M + V(0, -8.0, 0), (24, 5.4, 12)); t = b.p.get('t', 0.)
    for i in range(12):
        for s in (1, -1): c = M + V(5.0 - i * 1.10, -2.2, 4.7 * s * (1 - .010 * (5.0 - i * 1.1 + 1.2) ** 2)); m.limb(q, c, c + V(-.2 + .3 * math.sin(TAU * t * 2 + i), -long, .4 * s), .85, .7, mat, k=.6); m.paint(q, c + V(-.2, -long, .4 * s), (.95, .55, 1.2), trim)
def m_khan(b): cloth_on(b)
def m_sent(b): cloth_on(b, long=3.4)
def m_stones(b): cloth_on(b, long=3.2)
CORD = dict(cloth_red='cloth_red', leaf='leaf', ink='ink', cloth_white='cloth_white', berry='berry', web='petal_white', cord='leather', fang='fur_cream', bone='marble', purse='leather', apron='leather', brew=('magic_green', dict(lo=2)), brew2=('magic_pink', dict(lo=2)), stone='stone', maw='berry')
CHIEFS = {
    # the Greenmeadow's goblins
    'meadow_lookout': (chief(person2(head='goblin', hat='leaves', held=('cleaver', 1.25), sleeves=.5, vest=True, skirt=3.4, cape='capem', earl=1.15, stout=1.2), m_lookout, True), dict(skin='skin_hobgoblin', cloth='cloth_green', vest='leaf_dark', hat='leaf_autumn', horn='bark', capem='leaf_dark', legs='bark_dark', boot='bark', iris='petal_yellow', belt='bark_dark', trim='brass')),
    'meadow_hedgerow': (chief(person_(head='goblin', hat='straw', held=('dagger', 1.2), sleeves=.9, sleeve='cloth', skirt=3.6, cape='capem', leg=6.8, tor=7.0), m_hedge), dict(skin='skin_goblin', cloth='cloth_green', capem='leaf', hat='wheat', band='cloth_green', legs='bark_dark', iris='petal_yellow')),
    'meadow_orchard': (chief(person_(head='goblin', hat='cap', feather=1, held=('axe', 1.05), sleeves=.5, skirt=3.2, leg=6.6, tor=7.0, stout=1.1), m_orchard), dict(skin='skin_goblin', cloth='cloth_yellow', hat='cloth_red', feather='petal_white', legs='bark_dark', iris='petal_yellow')),
    # the Bramblewood's goat folk
    'forest_thornkeep': (chief(person2(head='goat', legs='hoof', hat='hood', held=('axe', 1.35), sleeves=.6, sleeve='cloth', vest=True, tail=('stub',), pads=True, skirt=3.6, skirtm='vest', hs=1.0, leg=9.4), m_thorn, True), dict(skin='rust', fur='bark_dark', cloth='cloth_green', vest='leather', hat='bark', beard='bark_dark', horn='bark_pale', nose='bark_dark', iris='petal_red', hoof='coal', plate='bark', thorn='bark_pale', bone='marble')),
    'forest_logging': (chief(person_(head='goat', legs='hoof', held=('axe', 1.2), sleeves=.5, vest=True, tail=('stub',), hs=.94, leg=8.0, stout=1.1), m_logging), dict(skin='fur_fox', fur='fur_fox', cloth='cloth_white', vest='cloth_red', beard='hair_ginger', horn='bark_pale', nose='bark_dark', iris='petal_yellow', hoof='coal')),
    'forest_webwood': (chief(person_(head='goat', legs='hoof', held=('staff', 1.05), dress=True, skirt=7.0, hem=True, sleeves=.9, sleeve='robe', cuffw=1.4, hs=.95, over=.4, leg=8.0), m_web), dict(skin='slate', fur='slate', cloth='cloth_black', robe='cloth_black', hem='petal_violet', web='petal_white', beard='marble', horn='coal', nose='coal', iris='magic_violet', gem='magic_violet', hoof='coal', belt='bark_dark')),
    # the Goldleaf's
    'autumn_mill': (chief({**WALKERS['scarecrow'][0], **dict(leg=9.6, tor=9.8, shw=5.4)}, m_mill, True, lidm='sack', hs=1.15), dict(coat='cloth_white', patch='cloth_red', straw='straw', legs='bark_pale', boot='bark', sack='wheat', hat='straw', band='cloth_red', iris='fire', apron='fur_cream', deep='x', purse='wheat', trim='bark')),
    'autumn_hamlet': (chief(person_(make=harvest, head='jack', held=('scythe', 1.1), leg=8.8, tor=8.2, shw=4.2, ua=4.6, fa=4.4, deep=2.6, head_at=(.9, 4.8, 0), shirt='coat', sleeves=.92, sleeve='coat', hand='straw', lr=1.4, ar=1.35, hangs=12.), m_hamlet, hs=.92), dict(coat='slate', patch='cloth_orange', patch2='cloth_red', straw='straw', legs='coal', boot='bark_dark', belt='bark', gourd='cloth_orange', glow=('magic_gold', dict(lo=3, line=0)), spark='ember', vine='leaf_dark', hat='cloth_black', band='cloth_orange', feather='obsidian', crow='obsidian', beak='brass', wood='wood', blade='steel', skin='straw')),
    'autumn_crowfields': (chief(person_(head='crow', hat='witch', held=('lantern', 1.15), off=('crook', .9), dress=True, skirt=7.0, sleeves=.95, sleeve='robe', cuffw=1.5, tail=('feather',), legs='claw', over=.4, leg=7.8, hs=.95), m_crows, lidm='fur'), dict(fur='obsidian', skin='brass', robe='obsidian', cloth='obsidian', hat='bark_pale', band='gold', beak='wheat', claw='brass', iris='petal_yellow', belt='gold')),
    # the Shallows' fish folk
    'coast_fort': (chief(person2(head='shark', hat='tricorn', held=('saber', 1.4), tail=('fish', 1.4), stout=1.24, sleeves=.95, sleeve='vest', vest=True, skirt=4.6, skirtm='vest', cuffw=1.25), m_fort, True), dict(skin='slate', under='steel', fin='slate', cloth='cloth_white', vest='cloth_navy', hat='cloth_navy', band='gold', legs='cloth_red', boot='bark_dark', blade='gold', trim='gold', iris='petal_red')),
    'coast_reach': (chief(person_(head='fish', hat='tricorn', held=('saber', 1.1), tail=('fish', 1.15), sleeves=.95, sleeve='cloth', vest=True, leg=7.8, tor=7.6), m_reach), dict(skin='crystal_violet', under='petal_violet', fin='cloth_pink', cloth='cloth_white', vest='cloth_red', hat='cloth_orange', band='gold', legs='cloth_brown', blade='steel')),
    'coast_beacon': (chief(person_(head='fish', hat='rain', held=('harpoon', 1.05), tail=('fish', 1.15), sleeves=.95, sleeve='cloth', skirt=3.8, leg=7.8, over=0., elbow=46.), m_beacon), dict(skin='cloth_teal', under='ice', fin='petal_yellow', cloth='cloth_yellow', hat='cloth_yellow', legs='cloth_teal', blade='steel')),
    # Mirefen's
    'swamp_coven': (chief(person2(head='toad', hat='witch', held=('staff', 1.15), dress=True, skirt=7.8, hem=True, sleeves=.95, sleeve='robe', cuffw=1.6, stout=1.24, over=.4, leg=8.2, belly=.8, hatat=(-1.4, 2.0, 0)), m_coven, True), dict(skin='leaf_dark', under='reed', robe='cloth_purple', cloth='cloth_purple', hem='magic_green', hat='cloth_purple', band='magic_green', gem='magic_green', iris='petal_yellow', belt='bark_dark', bone='marble')),
    'swamp_pumps': (chief(person_(head='toad', hat='miner', held=('hammer', .95), sleeves=.5, vest=True, stout=1.24, leg=6.2, tor=7.4, shw=4.6, hatat=(-1.4, 1.9, 0)), m_pumps), dict(skin='clay', under='fur_cream', cloth='cloth_green', vest='leather', helm='brass', legs='bark_dark', iris='petal_yellow', blade='iron')),
    'swamp_stilts': (chief(person_(head='croc', legs='claw', held=('spear', 1.1), tail=('croc', 1.0), sleeves=0., vest=True, leg=8.4, tor=8.0, over=0., elbow=46., hs=.92, shirt='skin'), m_stilts), dict(skin='leaf', under='reed', crest='cloth_red', vest='bark', claw='fur_cream', legs='bark_dark', iris='petal_yellow')),
    # the Glowcap Hollows'
    'fungal_farm': (chief(person2(head='cap', capr=9.6, caph=5.4, held=('scythe', 1.15), sleeves=.5, skirt=4.6, vest=True, stout=1.2, leg=7.0, eye='angry'), m_farm, True), dict(skin='fur_cream', cap='cloth_purple', spot='magic_pink', gill='petal_violet', cloth='petal_violet', vest='cloth_purple', legs='bark_dark', iris='petal_red', purse='cloth_brown')),
    'fungal_glow': (chief(person_(head='cap', capr=7.6, held=('hammer', .9), sleeves=0., leg=6.0, tor=6.8, skirt=3.2, stout=1.1), m_glow), dict(skin='fur_cream', cap='cloth_yellow', spot='petal_white', gill='wheat', cloth='bark', legs='bark_dark', blade='iron', lamp=('magic_gold', dict(lo=3)))),
    'fungal_hollow': (chief(person_(head='cap', capr=7.8, held=('mace', .9), sleeves=.5, leg=6.2, tor=7.0, skirt=3.6, stout=1.12, cape='capem', eye='glow'), m_hollow), dict(skin='cloth_teal', cap='cloth_red', spot='petal_white', gill='fur_cream', cloth='bark_dark', capem='cloth_red', legs='bark_dark', blade='bark_pale', iris='petal_red')),
    # the Skysteppe's riders
    'steppe_warcamp': (horse(*rideron(m_khan, held=('banner', 1.0), shirt='cloth', sleeve='cloth', plate=True, pads=True, hat='ironhelm', tor=9.6, stout=1.16, shw=5.0, ua=5.0, fa=4.8, cape='capem', hs=1.1), True), dict(hide='petal_white', under='petal_white', sock='petal_white', mane='petal_white', hoof='coal', skin='skin_4', cloth='cloth_red', plate='gold', helm='gold', trim='gold', plume='cloth_red', capem='cloth_red', flag='cloth_red', trap='cloth_red', beard='hair_gray', belt='leather', blade='steel', iris='petal_yellow')),
    'steppe_sentinels': (horse(*rideron(m_sent, held=('torch', 1.3), shirt='cloth', sleeve='cloth', hat='plumes', tor=8.6, over=0.), False), dict(hide='slate', under='slate', sock='petal_white', mane='petal_white', hoof='coal', skin='skin_3', cloth='cloth_blue', trap='cloth_blue', trim='gold', band='gold', feather='petal_white', feather2='cloth_blue', beard='petal_white', belt='gold', iris='petal_blue')),
    'steppe_stones': (horse(*rideron(m_stones, held=('greataxe', 1.05), shirt='skin', tor=8.8, stout=1.12, pads=True), False), dict(hide='bark_dark', under='bark_dark', sock='fur_cream', mane='hair_ginger', hoof='coal', skin='skin_4', plate='bark_pale', trap='cloth_orange', trim='fur_cream', beard='hair_ginger', belt='leather', blade='stone', iris='petal_yellow')),
    # the Sunscald Dunes'
    'desert_market': (chief(person2(head='jackal', earl=1.2, hat='nemes', held=('saber', 1.4), tail=('brush', 1.2), dress=True, skirt=8.4, hem=True, sleeves=.95, sleeve='robe', cuffw=1.7, stout=1.1, leg=9.8, over=.8, cape='capem'), m_market, True), dict(skin='fur_fox', fur='fur_fox', under='fur_cream', tip='bark_dark', nose='coal', robe='cloth_purple', cloth='cloth_purple', hem='gold', hat='cloth_purple', capem='cloth_teal', belt='gold', blade='gold', trim='gold', iris='petal_yellow', purse='cloth_red')),
    'desert_boneyard': (chief(person_(head='jackal', hat='nemes', legs='bone', held=('pick', 1.1), sleeves=0., skirt=4.6, skirtm='legs', leg=8.8, tor=8.0, eye='glow'), None), dict(skin='marble', fur='marble', under='marble', nose='coal', hat='cloth_black', legs='cloth_red', belt='gold', iris='petal_red', inear='coal')),
    'desert_dig': (chief(person_(head='jackal', earl=1.1, held=('pick', 1.15), tail=('brush', 1.1), sleeves=.5, vest=True, skirt=4.0, leg=8.6, tor=8.0), m_hedge), dict(skin='bark', fur='bark', under='fur_cream', tip='bark_dark', nose='coal', cloth='cloth_orange', vest='leather', legs='sandstone', belt='gold', iris='petal_yellow')),
    # the Marrow Badlands'
    'barrens_dig': (chief(person2(head='skull', hat='miner', legs='bone', held=('shovel', 1.3), dress=True, skirt=4.6, sleeves=.5, sleeve='robe', leg=9.6, tor=9.4, hs=1.12), m_dig, True), dict(skin='marble', robe='cloth_brown', cloth='cloth_brown', helm='iron', legs='leather', iris='petal_yellow', dark='obsidian', apron='leather')),
    'barrens_ossuary': (chief(person_(head='skull', hat='crown', legs='bone', held=('mace', .95), skirt=5.4, skirtm='robe', plate=False, cape='capem', leg=8.8, tor=8.4, hs=1.0), m_oss), dict(skin='marble', crown='bark_pale', robe='cloth_red', capem='cloth_red', cloth='cloth_red', legs='cloth_red', blade='bark_pale', iris='petal_red', belt='gold')),
    'barrens_well': (chief(person_(head='hood', held=('shovel', 1.1), off=('orb', 1.0), dress=True, skirt=7.6, hem=True, sleeves=.95, sleeve='robe', cuffw=1.5, legs='bone', leg=8.4, tor=8.0, over=.6), None), dict(skin='marble', robe='cloth_navy', cloth='cloth_navy', hem='gold', iris='magic_teal', gem='magic_teal', belt='gold')),
    # Emberfall's
    'volcanic_forge': (chief(person2(head='bull', legs='hoof', held=('hammer', 1.35), hot=1, stout=1.36, leg=9.4, tor=10.4, shw=6.0, hipw=2.8, ua=5.8, fa=5.4, sleeves=0., shirt='skin', skirt=3.4, skirtm='legs', tail=('whip', 1.4), head_at=(1.8, 4.4, 0)), m_forge, True, lidm='fur'), dict(skin='bark', fur='bark_dark', legs='leather', belt='gold', plate='iron', horn='coal', snout='clay', ring='gold', iris='petal_red', tip='fire', hoof='coal', blade='iron', trim='brass', glow=('fire', dict(lo=3, line=0)), apron='leather')),
    'volcanic_cult': (chief(person_(head='devil', hat='blaze', legs='hoof', held=('torch', 1.15), tail=('whip', 1.2), dress=True, skirt=6.6, hem=True, sleeves=.95, sleeve='robe', cuffw=1.4, leg=8.2, tor=8.0, over=.4), m_cult), dict(skin='coal', fur='coal', robe='cloth_black', cloth='cloth_black', hem='fire', horn='bark_dark', wingm='slate', tip='fire', iris='fire', belt='gold', hoof='coal')),
    'volcanic_roost': (chief(person_(head='devil', legs='hoof', held=('spear', 1.1), tail=('whip', 1.2), sleeves=0., shirt='skin', skirt=3.4, skirtm='legs', leg=8.2, tor=8.0, over=0., elbow=46.), m_roost), dict(skin='cloth_red', fur='cloth_red', horn='marble', wingm='cloth_orange', tip='fire', legs='leather', iris='petal_yellow', hoof='coal', blade='gold')),
    # the Prism Highlands'
    'crystal_mine': (chief(person_(head='dwarf', hat='miner', held=('pick', 1.35), stout=1.36, leg=6.0, tor=9.0, shw=5.6, hipw=2.7, ua=4.8, fa=4.4, sleeves=.6, sleeve='cloth', vest=True, stride=6.0, head_at=(.9, 4.6, 0), belly=.8), m_mine, True, hs=1.12), dict(skin='skin_2', beard='hair_gray', cloth='cloth_blue', vest='cloth_navy', helm='steel', legs='cloth_navy', boot='iron', blade='steel', apron='leather')),
    'crystal_claims': (chief(person_(head='dwarf', hat='tricorn', held=('saber', 1.1), stout=1.2, leg=5.4, tor=7.6, shw=4.8, sleeves=.95, sleeve='vest', vest=True, skirt=3.4, skirtm='vest', stride=5.6), m_claims), dict(skin='skin_4', beard='hair_black', cloth='cloth_white', vest='cloth_purple', hat='cloth_purple', band='gold', legs='bark_dark', blade=('crystal_blue', dict(gloss=.97)), trim='gold')),
    'crystal_warrens': (chief(person_(head='kobold', legs='claw', claws=True, tail=('croc', .7), sleeves=0., shirt='skin', leg=7.0, tor=7.4, skirt=2.8, skirtm='legs'), m_warrens), dict(skin='crystal_violet', under='petal_violet', crest='crystal_pink', legs='cloth_purple', claw='petal_white', iris='crystal_blue', shard=('crystal_pink', dict(gloss=.97)), shard2=('crystal_blue', dict(gloss=.97)))),
    # the Frostreach's
    'tundra_camp': (chief(person_(head='troll', hat='helm', horned=1, mane=False, held=('greataxe', 1.3), legs='bare', sleeves=0., shirt='skin', stout=1.5, leg=8.0, tor=10.6, shw=7.0, hipw=3.2, ua=6.6, fa=6.2, hr=2.0, head_at=(3.0, 3.6, 0), lean=12., skirt=4.6, skirtm='legs', pads=True, fur_collar=True), m_camp, True, scale=2.2, hs=1.08), dict(skin='cloth_blue', snout='petal_violet', tusk='fur_cream', legs='cloth_red', helm='iron', horn='fur_cream', plate='iron', collar='petal_white', blade='ice', shard=('crystal_blue', dict(gloss=.97)), iris='petal_yellow', trim='gold')),
    'tundra_barrows': (chief(person_(head='dwarf', hat='furhood', held=('staff', .95), dress=True, skirt=5.2, hem=True, sleeves=.98, sleeve='robe', cuffw=1.4, stout=1.16, leg=6.0, tor=7.4, shw=4.4, fur_collar=True, over=.4), m_barrow), dict(skin='skin_1', beard='petal_white', robe='cloth_navy', cloth='cloth_navy', hem='petal_white', hat='cloth_navy', collar='petal_white', gem='magic_blue', belt='leather')),
    'tundra_seals': (chief(person_(head='troll', hat='wolf', mane=False, held=('harpoon', 1.05), legs='bare', sleeves=.5, sleeve='cloth', stout=1.24, leg=6.8, tor=8.0, shw=5.0, hipw=2.5, ua=4.8, fa=4.6, hr=1.6, head_at=(1.8, 3.8, 0), lean=8., skirt=4.0, fur_collar=True, over=0., elbow=46.), m_seals, hs=.92), dict(skin='skin_4', snout='clay', tusk='fur_cream', cloth='leather', legs='bark_dark', pelt='slate', collar='fur_cream', blade='steel', iris='petal_yellow')),
}
CHIEFS['autumn_mill'][1].pop('deep')
CHIEFS_ = {'chiefs/' + n: ({**o, 'build': WA.Walker, 'moves': WA.Walker.pose} if not n.startswith('steppe_') else o, {**IRON, **CORD, **c}) for n, (o, c) in CHIEFS.items()}
