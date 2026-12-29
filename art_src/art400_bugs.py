"""1.28.0: insects, spiders, a scorpion, crabs and crawlers, modeled in one piece (art400_clay.py) after their cards.

Six legs and eight go by turns: three (or four) stand while the others step. Those with wings hang in the air (`fly`), their wings a blur of three pictures.
"""
from art400_quads import *
from art400_quads import _smooth


class Bug:
    KEEP = dict(bob=0., pitch=0., fwd=0., jaw=0., head=0., yaw=0., shut=False, step=None, rear=0., wing=0., tail=0., claw=0., tuck=0.)
    @staticmethod
    def pose(o, anim, i, n):
        t = i / n; g = o.get; p = dict(Bug.KEEP); s = lambda k=1, a=0.: math.sin(TAU * (t * k + a)); c = lambda k=1, a=0.: math.cos(TAU * (t * k + a)); p.update(t=t, anim=anim); fly = g('fly', 0.)
        if fly: p.update(wing=[52., 8., -24., 12.][i % 4], bob=.9 * s(1), pitch=1.5 * s(1, .2), tail=3 * s(1, .4))
        if anim == 'idle': p.update(bob=p['bob'] - .3 * (.5 - .5 * c()) * (not fly), head=3. * s(), claw=.25 + .25 * s(1, .2), tail=4. * s(1, .1))
        elif anim in ('walk', 'run'): p.update(step=t, bob=p['bob'] + (.25 * c(4) if not fly else 0.), pitch=p['pitch'] - (7. if fly else 0.), head=1.5 * s(2), claw=.3, tail=5. * s(2, .2), fwd=0.)
        elif anim == 'back': k = _smooth((i + 1) / n); p.update(pitch=14. * k, rear=k, fwd=-2.0 * k, bob=p['bob'] + .8 * k, jaw=k, head=8. * k, claw=1. * k, tail=26. * k)
        elif anim == 'hit': k = [.8, 1., .8, .35][min(3, i)]; p.update(pitch=-9. * k, rear=.2 * (1 - k), fwd=4.4 * k, bob=p['bob'] - .8 * k, jaw=[1., .3, .2, 0.][min(3, i)], head=-8. * k, claw=[1., 0., 0., .2][min(3, i)], tail=-44. * k)
        elif anim == 'hurt': p.update(pitch=10., fwd=-2.4, bob=p['bob'] - .8, tuck=.5, shut=True, jaw=.6, head=14., tail=12.)
        if 'more_pose' in o: o['more_pose'](p, anim, i, n)
        return p
    def __init__(b, o, p):
        b.o, b.p = o, p; m = b.m = Model(); g = o.get; b.g = m.group(); b.R = R = rot(p['pitch']); b.C = C = V(p['fwd'], g('high', 5.) + g('fly', 0.) + p['bob'] + p['rear'] * g('rears', 1.2), 0); b.T = Frame(C, R); o['make_body'](b); o.get('more') and o['more'](b); m.on(None)
    def legs(b, L, mat='leg', w=.7, stride=4., lift=1.8, group=None, tip=.35):
        """L: a leg each: (where it leaves the body, how high its knee is over that, where its foot stands: x and z). Both sides; neighbors step by turns."""
        m, p = b.m, b.p; G = m.group() if group is None else group; t = p['step']; T = b.T; b.lg = []; b.lgg = G
        for i, (at, kh, (fx, fz)) in enumerate(L):
            for s in (1, -1):
                A = T.p(at[0], at[1], at[2] * s); dx = lf = 0.
                if t is not None:
                    f = (t * 2 + (.5 if (i + (s < 0)) % 2 else 0.)) % 1.0
                    if f < .5: dx = stride * (.5 - 2 * f)
                    else: u = (f - .5) * 2; dx = stride * (u - .5); lf = lift * math.sin(math.pi * u)
                if p['rear'] and i == 0: up_ = b.o.get('rearl', 3.4); lf = max(lf, up_ * p['rear']); dx += up_ * .47 * p['rear']
                if p.get('poke') and i == 0 and s > 0: dx += 6.4 * p['poke']
                q = 1 - .45 * p['tuck']; F = V(p['fwd'] * .25 + fx * q + dx, w * .8 + lf, fz * s * q); K = (A + F) / 2 + V(0, kh, 0) + unit(V(F[0] - A[0], 0, F[2] - A[2])) * abs(kh) * .25; m.chain(G, [A, K, F], [w * 1.25, w, tip], mat, kin=.3); b.lg.append((A, K, F, s))
        return G
    def eyes(b, x, y, z, how='dot', n=(.5, .3, 1), F=None, deep=2.2, mat='iris'):
        K = {'k': ('ink', 0), 'w': ('cloth_white', 4), 'i': (mat, 3), 'I': (mat, 4)}; m = b.m; F = F or b.T; p = b.p; f0 = m.f; m.on(F)
        for s in (1, -1):
            def art(shot, s=s): a = ['kk'] if p['shut'] else {'dot': ['wk', 'kk'], 'tiny': ['k'], 'glow': ['Ii', 'ii'], 'big': ['wk', 'kk', 'kk'], 'one': ['I'], 'small': ['kw']}[how]; return [q[::-1] for q in a] if (shot.M @ (F.R @ V(1, 0, 0)))[0] < -.3 else a
            m.mark((x, y, z * s), art, (n[0], n[1], n[2] * s), key=K, sees=.0, deep=deep, hold=(1, 1))
        m.on(f0)
    def feelers(b, at, tip, bend, w=.45, mat='leg'):
        m = b.m; G = m.group(); a = b.p['head']
        for s in (1, -1): A = V(at[0], at[1], at[2] * s); E = V(tip[0], tip[1] + a * .06, tip[2] * s); m.chain(G, [A, (A + E) / 2 + V(bend[0], bend[1], bend[2] * s), E], [w, w * .85, w * .7], mat, kin=.3)
    def wings(b, W, mat='wing', veins=None):
        """W: a wing each: (root, length, width, how far back it leans, how it is held at rest). Thin leaves, lifted and lowered by the pose."""
        m, p = b.m, b.p
        for (at, L, w, back, rest) in W:
            for s in (1, -1):
                a = math.radians(rest + p['wing']); G = m.group(); A = b.T.p(at[0], at[1], at[2] * s); d = unit(V(-back, math.sin(a), math.cos(a) * s)); side = unit(np.cross(d, V(1, 0, .02))); f = np.cross(side, d); m.ball(G, A + d * L * .55, (w, L * .52, .55), mat, R=np.stack([f, d, side], 1)); m.limb(G, A, A + d * L * .4, .8, .5, mat, k=.8)
                if veins: m.ball(-1, A + d * L * .62 + side * 0, (w * .45, L * .22, 1.4), veins, 0., np.stack([f, d, side], 1), PAINT, only=mat)


# ==================================================================== their bodies
def bee(b):
    """A bee, larger than any real one, and still no larger than a cat."""
    m, g = b.m, b.g; m.on(b.T); tl = rot(-24 - b.p['tail'] * .4); A = Frame((-2.0, -.6, 0), tl); m.ball(g, (0, 0, 0), (2.9, 2.7, 2.6), 'fur'); q = m.group(); f = lambda x, r, mt: m.ball(q, A.p(x, 0, 0), (1.35, r, r), mt, k=1.0, R=tl)
    for x, r, mt in ((-1.4, 2.7, 'band'), (-3.0, 3.1, 'fur'), (-4.6, 2.9, 'band'), (-6.0, 2.2, 'fur'), (-7.1, 1.3, 'band')): f(x, r, mt)
    m.limb(m.group(), A.p(-7.8, 0, 0), A.p(-10.4, -.2, 0), .6, .2, 'fur'); h = b.HF = Frame((3.3, .1, 0), rot(b.p['head'])); hh = m.group(); m.ball(hh, h.at, (2.1, 2.1, 2.2), 'fur'); m.on(b.T); b.feelers((4.6, 1.6, .7), (7.0, 3.6, 1.7), (.2, 1.0, 0))
    m.on(None); b.eyes(4.3, .4, 1.6, 'dot', (.8, .1, .8)); L = m.group()
    for i, x in enumerate((1.6, 0., -1.6)): [m.chain(L, [b.T.p(x, -2.0, 1.2 * s), b.T.p(x - .4, -3.6, 1.9 * s), b.T.p(x - 1.6, -4.6 - (i % 2) * .5, 1.7 * s)], [.5, .45, .3], 'fur') for s in (1, -1)]
    b.wings([((-.2, 2.2, .8), 8.2, 2.3, .55, 34.), ((-1.2, 2.0, .8), 5.8, 1.8, .85, 20.)])
def moth(b):
    m, g = b.m, b.g; m.on(b.T); m.ball(g, (0, 0, 0), (2.7, 2.6, 2.5), 'hide'); m.limb(g, (-1.6, -.4, 0), (-6.4, -2.0, 0), 2.1, 1.0, 'hide', k=1.2); [m.shade(g, (-2.6 - i * 1.3, -.7 - i * .4, 0), (.4, 3, 3), -1, R=rot(18)) for i in range(3)]; [m.ball(g, (.8, 1.0 - .7 * i, 1.4 * s), (1.6, 1.3, 1.3), 'under', k=.9) for i in range(2) for s in (1, -1)]
    m.ball(g, (2.9, .9, 0), (2.0, 1.9, 2.0), 'hide', k=.8); b.feelers((3.9, 2.3, .6), (6.0, 5.6, 1.9), (.5, .9, .5), .6, 'feel'); m.on(None); b.eyes(4.1, 1.2, 1.5, 'big', (.8, .1, .8)); L = m.group()
    for i, x in enumerate((1.6, .2, -1.2)): [m.chain(L, [b.T.p(x, -1.8, 1.1 * s), b.T.p(x + .3, -3.4, 1.6 * s), b.T.p(x - .7, -4.4, 1.4 * s)], [.45, .4, .3], 'feel') for s in (1, -1)]
    b.wings([((.6, 1.9, .9), 11.5, 4.4, .20, 40.), ((-1.0, 1.2, .9), 8.6, 3.6, .75, 14.)], veins='spot')
def beetle(b, shell='shell', head='hide', r=(6.8, 5.0, 5.4), seam=True):
    m, g, p = b.m, b.g, b.p; m.on(b.T); m.ball(g, (-1.6, 0, 0), r, shell); m.cutbox(g, (-1.6, -r[1] * 1.42, 0), (r[0] * 1.2, r[1], r[2] * 1.2)); m.ball(m.group(), (-1.6, -r[1] * .30, 0), (r[0] * .96, 1.7, r[2] * .96), 'under'); m.ball(g, (r[0] * .60, -.2, 0), (2.9, 3.3, 4.0), 'chest', k=.6)
    if seam: m.shade(g, (-1.6, r[1], 0), (r[0] * 1.1, r[1] * .9, .38), -2)
    H = b.HF = Frame(b.T.p(r[0] * .60 + 3.3, -.9, 0), b.T.R @ rot(p['head'])); m.on(H); hh = b.hh = m.group(); m.ball(hh, (0, 0, 0), (2.3, 2.1, 2.5), head); m.on(None)
def legs6(b, s=1., w=.8, st=4.): b.legs([((3.0 * s, -1.6 * s, 2.6 * s), 1.9 * s, (6.4 * s, 6.2 * s)), ((0., -1.8 * s, 3.4 * s), 2.1 * s, (.2 * s, 7.4 * s)), ((-3.6 * s, -1.6 * s, 3.0 * s), 2.0 * s, (-6.6 * s, 6.6 * s))], w=w, stride=st)
def furnace_beetle(b):
    m = b.m; beetle(b, r=(7.6, 6.0, 6.2)); m.on(b.T); g = m.group()
    for s in (1, -1): m.chain(b.g, [(3.0, 4.6, 1.0 * s), (.6, 4.7, 3.0 * s), (-1.2, 5.2, 1.4 * s), (-3.4, 3.4, 4.2 * s), (-6.0, 3.0, 2.0 * s)], [.75, .7, .75, .7, .4], 'glow', k=0.); m.limb(b.g, (-1.2, 5.2, 1.4 * s), (-3.6, 4.4, .6 * s), .6, .3, 'glow')
    m.on(b.HF); q = m.group(); m.chain(q, [(1.0, 1.2, 0), (3.6, 3.0, 0), (4.8, 6.2, 0), (4.0, 9.2, 0)], [1.6, 1.4, .95, .35], 'horn', kin=.6); m.on(None); b.eyes(1.2, .4, 1.9, 'glow', (.7, .2, .8), F=b.HF); legs6(b, 1.05, 1.0)
def bone_beetle(b):
    m, p = b.m, b.p; beetle(b, r=(5.8, 4.4, 4.6), head='bone'); m.on(b.HF); q = m.group(); o = p['jaw'] * .9
    m.ball(b.hh, (.6, .4, 0), (2.7, 2.5, 2.7), 'bone', k=.4); [m.paint(b.hh, (2.1, .8, 1.5 * s), (1.3, .9, .9), 'dark') for s in (1, -1)]
    for s in (1, -1): m.chain(q, [(2.0, -.2, 1.5 * s), (4.8, .8, (3.0 + o) * s), (7.4, 2.2, (2.4 + o) * s), (8.6, 3.6, (.9 + o) * s)], [1.1, 1.05, .8, .3], 'bone', kin=.5); m.limb(q, (6.0, 1.4, (2.9 + o) * s), (6.6, 1.6, (1.4 + o) * s), .7, .3, 'bone')
    m.on(None); legs6(b, .86, .75, 3.6)
def tomb_scarab(b):
    m, p = b.m, b.p; beetle(b, r=(6.0, 4.8, 4.9)); m.on(b.T); rng = np.random.RandomState(3)
    for i in range(7): [m.paint(b.g, (-5.6 + i * 1.5, 2.2 + rng.rand() * 2, (1.4 + rng.rand() * 2.4) * s), (.8, .8, .8), 'gold', only='shell') for s in (1, -1)]
    m.on(b.HF); q = m.group(); o = p['jaw'] * 1.0
    for s in (1, -1): m.chain(q, [(1.4, -.2, 1.3 * s), (3.8, .2, (2.4 + o) * s), (5.8, .8, (1.6 + o) * s), (6.4, 1.2, (.5 + o) * s)], [1.0, .95, .7, .3], 'gold', kin=.4)
    m.on(None); b.eyes(1.4, .5, 1.8, 'glow', (.7, .2, .8), F=b.HF, mat='gold'); legs6(b, .9, .8, 3.8)
def scorpion(b):
    m, g, p = b.m, b.g, b.p; m.on(b.T); m.chain(g, [(4.2, 0, 0), (0, .2, 0), (-4.6, .4, 0), (-7.4, .8, 0)], [2.9, 3.4, 3.0, 2.0], 'hide', kin=2.0); [m.shade(g, (1.6 - i * 2.2, 2.0, 0), (.42, 3.4, 5), -1, R=rot(-4 + i * 3)) for i in range(4)]; q = m.group(); a = 0.; P = [V(-7.6, 1.2, 0)]; tl = p['tail'] * .55
    for i, (l, d) in enumerate(((3.4, 152), (3.6, 118), (3.6, 82), (3.6, 48), (3.4, 14))): P.append(P[-1] + V(math.cos(math.radians(d + tl * (i + 1) * -.32)) * l, math.sin(math.radians(d + tl * (i + 1) * -.32)) * l, 0))
    for i in range(len(P) - 1): m.limb(q, P[i], P[i + 1], 1.9 - .12 * i, 1.7 - .12 * i, 'hide', k=.25)
    e = P[-1]; d = unit(P[-1] - P[-2]); m.ball(q, e + d * 1.0, (1.9, 1.7, 1.6), 'hide', k=.4); m.chain(m.group(), [e + d * 2.2, e + d * 3.6 + V(.4, -1.0, 0), e + d * 3.6 + V(.2, -2.8, 0)], [.8, .6, .2], 'sting', kin=.3); b.stinger = e
    op = p['claw']
    for s in (1, -1): c = m.group(); el = V(8.0 + p['rear'] * .5, .8 + 2.6 * p['rear'], 6.2 * s); h = V(11.2 + p['rear'] * .5, .9 + 3.6 * p['rear'], 5.0 * s); m.chain(c, [(4.6, -.2, 2.2 * s), el, h], [1.2, 1.15, 1.3], 'hide', kin=.4); m.ball(c, h + V(1.4, .1, 0), (2.5, 1.7, 1.9), 'hide', k=.8); m.limb(c, h + V(2.6, .3 + op * .8, .9 * s), h + V(5.8, .3 + op * 1.6, (.2 + op * .4) * s), 1.05, .3, 'hide', k=.4); m.limb(c, h + V(2.6, -.3 - op * .3, -.8 * s), h + V(5.6, -.3 - op * .7, -.2 * s), .9, .3, 'hide', k=.4)
    m.on(None); b.eyes(5.6, 2.2, 1.0, 'small', (.6, .8, .5)); b.legs([((3.0, -.6, 2.6), 2.4, (5.4, 7.4)), ((.8, -.6, 3.0), 2.6, (1.6, 8.4)), ((-1.6, -.6, 3.0), 2.6, (-2.4, 8.4)), ((-4.0, -.4, 2.6), 2.4, (-6.0, 7.6))], 'hide', w=.8, stride=4.2)
def spider(b, ab=(6.6, 5.8, 5.6), up=2.6, legs=None, w=.85, hr=3.4):
    m, g, p = b.m, b.g, b.p; m.on(b.T); m.ball(g, (2.4, 0, 0), (hr + .4, hr * .86, hr), 'chest'); m.limb(g, (.4, .2, 0), (-2.2, .8, 0), 1.8, 1.8, 'chest', k=.8); q = b.ab = m.group(); tl = Frame((-2.2, .8, 0), rot(-6 + p['tail'] * .2 - p['rear'] * 10)); m.ball(q, tl.p(-ab[0] * .86, up * .5, 0), ab, 'hide', R=tl.R); b.AF = Frame(b.T.p(*tl.p(-ab[0] * .86, up * .5, 0)), b.T.R @ tl.R)
    o = p['jaw']; f = m.group()
    for s in (1, -1): m.limb(f, (5.0, -1.0, .9 * s), (5.8 + o * .8, -3.4 + o * .6, (.7 + o * .7) * s), .95, .3, 'fang'); m.limb(g, (4.6, .4, 1.6 * s), (7.2, -.6 + o, 2.0 * s), .75, .5, 'chest', k=.4)
    m.on(None)
    if b.o.get('eye') != 'none': b.eyes(5.0, 1.1, 1.5, 'glow', (.8, .3, .7)); b.eyes(4.2, 2.1, .9, 'one', (.7, .7, .4))
    b.legs(legs or [((4.2, .6, 2.2), 6.4, (12.6, 7.0)), ((3.0, .6, 2.8), 7.0, (5.2, 11.6)), ((1.2, .6, 2.8), 7.0, (-3.0, 11.8)), ((-.2, .6, 2.2), 6.2, (-10.8, 8.0))], 'leg', w=w, stride=5.2, lift=2.4)
def thorn_spider(b):
    m = b.m; spider(b); F = b.AF; rng = np.random.RandomState(4)
    for x, z, h in ((-4.2, 0, 3.0), (-1.6, 2.2, 3.4), (-1.6, -2.2, 3.4), (1.2, 0, 3.8), (-3.4, 3.4, 2.6), (-3.4, -3.4, 2.6), (2.6, 2.6, 2.8), (2.6, -2.6, 2.8)): d = unit(V(x / 6.6 ** 2, 1.0 / 5.8, z / 5.6 ** 2) * V(1, 1, 1)); y = 5.8 * math.sqrt(max(0, 1 - (x / 6.6) ** 2 - (z / 5.6) ** 2)); q = V(x, y - .7, z); n = unit(V(x / 6.6 ** 2, y / 5.8 ** 2, z / 5.6 ** 2)); m.limb(m.group(), F.p(*q), F.p(*(q + n * h)), 1.35, .25, 'thorn')
def stalker_spider(b):
    m = b.m; spider(b, ab=(6.0, 3.4, 3.6), up=.4, hr=2.8, w=.62, legs=[((4.0, .4, 1.8), 8.4, (15.0, 7.4)), ((2.8, .4, 2.2), 9.0, (6.4, 13.4)), ((1.0, .4, 2.2), 9.0, (-4.2, 13.4)), ((-.4, .4, 1.8), 8.2, (-13.2, 8.4))]); F = b.AF; [m.paint(b.ab, F.p(-4.2 + i * 2.0, 2.6, 0), (.6, 2.2, 3.4), 'stripe', only='hide') for i in range(5)]
def crawler(b):
    """A great armored crawler: plates one behind the other, a wave running along them."""
    m, p = b.m, b.p; n = 7; t = p['step']; P = []; rng = np.random.RandomState(5)
    for i in range(n): u = i / (n - 1); w = .7 * math.sin(TAU * ((t if t is not None else 0.) * 1. - u * 1.2)) if t is not None else 0.; lift = max(0., (2 - i)) * 2.6 * p['rear']; P.append(V(8.8 - i * 3.0 + p['fwd'] * (1 - u), 4.6 + w + lift + p['bob'] * .4 - (.7 if i == n - 1 else 0), 0))
    r = [3.5, 4.1, 4.4, 4.5, 4.3, 3.9, 3.0]
    for i in range(n - 1, -1, -1): q = m.group(); m.ball(q, P[i], (2.6, r[i], r[i] * 1.02), 'hide', R=rot(-10)); m.cutbox(q, P[i] + V(0, -r[i] * 1.35, 0), (5, r[i] * .7, 6));
    m.chain(m.group(), [q + V(0, -1.6, 0) for q in P], [x * .60 for x in r], 'under', kin=.8)
    for i in range(1, n - 1):
        for s in (1, -1): f = ((t or 0.) * 2 - i * .28 + (.5 if s < 0 else 0)) % 1.0; dx = 1.6 * (.5 - 2 * f) if f < .5 else 1.6 * ((f - .5) * 2 - .5); lf = 0 if f < .5 or t is None else 1.2 * math.sin(math.pi * (f - .5) * 2); A = P[i] + V(0, -1.6, r[i] * .62 * s); m.chain(m.group(), [A, A + V(.2, -.6, 1.6 * s), V(P[i][0] + (dx if t is not None else 0.), .7 + lf + max(0., P[i][1] - 6.5) * .6, (r[i] * .62 + 2.0) * s)], [.95, .85, .4], 'dark', kin=.3)
    for i in (1, 2, 3, 4): c = P[i] + V(-.4, r[i] - .8, 0); [m.limb(m.group(), c + V(0, -.3 * abs(z), z), c + V(-1.0, (3.6 if i in (2, 3) else 2.6) - .5 * abs(z), z * 1.7), 1.25, .25, 'ore') for z in ((0,) if i % 2 else (-1.3, 1.3))]
    H = b.HF = Frame(P[0] + V(2.4, -.4, 0), rot(p['head'])); m.on(H); hh = m.group(); m.ball(hh, (0, 0, 0), (2.4, 2.5, 2.7), 'dark'); o = p['jaw']; [m.chain(m.group(), [(1.2, -1.0, 1.3 * s), (3.4, -1.6, (1.9 + o) * s), (4.6, -1.8, (.7 + o) * s)], [.8, .65, .25], 'ore', kin=.3) for s in (1, -1)]; b.feelers((.8, 2.0, 1.0), (3.6, 5.8, 2.6), (.3, 1.0, .2), .55, 'dark'); m.on(None); b.eyes(1.5, .6, 1.7, 'glow', (.7, .2, .8), F=H)
    e = P[-1]; [m.limb(m.group(), e + V(-1.4, .2, 1.2 * s), e + V(-4.6, 1.2, 2.6 * s), .7, .2, 'dark') for s in (1, -1)]


# ==================================================================== crabs
def crab(b, r=(6.4, 4.6, 7.4), claw=1.0, stalks=True, big=1.0):
    """Wider than it is long; it goes sideways and keeps its face to you. Its own `turn` shows it three quarters from the side."""
    m, g, p = b.m, b.g, b.p; m.on(b.T); m.ball(g, (0, 0, 0), r, 'hide'); m.cutbox(g, (0, -r[1] * 1.28, 0), (r[0] * 1.3, r[1] * .8, r[2] * 1.3)); m.ball(m.group(), (.2, -r[1] * .34, 0), (r[0] * .94, r[1] * .42, r[2] * .92), 'under'); op = p['claw']
    for s in ((1, -1) if not b.o.get('oneclaw') else (-1,)):
        c = m.group(); k = claw * (1. if s > 0 else .86 * big); up = p['rear']; sh = V(r[0] * .50, -.8, r[2] * .72 * s); el = sh + V(3.0 * k, .2 + 3.4 * up, 2.8 * k * s); h = el + V(2.2 * k, 1.8 * k + 3.6 * up * k - .4, -1.6 * k * s); m.chain(c, [sh, el, h], [1.3 * k, 1.35 * k, 1.5 * k], 'hide', kin=.4); d = unit(V(.72, .62, -.25 * s)); w = unit(np.cross(d, V(0, 0, 1))); c2 = h + d * 2.2 * k; m.ball(c, c2, (2.6 * k, 2.9 * k, 2.0 * k), 'claw', k=.7); a = .32 + op * .34
        for q in (1, -1): D = unit(d + w * q * a); m.chain(c, [c2 + D * 1.6 * k, c2 + D * 4.0 * k + w * q * .5 * k, c2 + D * 6.0 * k - w * q * .7 * k], [1.25 * k, .95 * k, .25], 'claw', k=.5, kin=.4)
    if stalks:
        for s in (1, -1): q = m.group(); m.limb(q, (r[0] * .62, r[1] * .55, 1.9 * s), (r[0] * .72, r[1] * .55 + 2.8, 2.2 * s), .7, .7, 'hide'); m.ball(q, (r[0] * .74, r[1] * .55 + 3.4, 2.2 * s), 1.15, 'ball')
        m.on(None); b.o.get('eye') != 'none' and b.eyes(r[0] * .74 + .9, r[1] * .55 + 3.6, 2.2, 'one', (1, .1, .2), mat='cloth_white')
    else: m.on(None); b.eyes(r[0] * .86, .8, 2.5, 'glow', (1, .15, .25))
    m.on(None); z = r[2]; b.legs([((1.6, -1.2, z * .80), 2.6, (4.6, z + 4.6)), ((-.4, -1.2, z * .86), 2.8, (.6, z + 5.6)), ((-2.6, -1.2, z * .78), 2.6, (-4.2, z + 4.6))], 'hide', w=1.05, stride=3.6, tip=.4)
def tide_crab(b): crab(b)
def geode_crab(b):
    m = b.m; crab(b, (7.0, 6.0, 7.8), 1.1, False); m.on(None)
    for x, z, a, c, h in ((0, 0, 0, 0, 8.4), (-2.6, 2.4, -16, 14, 6.4), (-2.4, -2.6, -14, -16, 7.0), (1.8, 2.8, 8, 20, 5.0), (2.0, -2.6, 10, -20, 5.4), (-4.6, 0, -30, 0, 5.4)): q = b.T.p(x, 4.0, z); m.limb(m.group(), q, q + rot(a, 0, c) @ V(0, h, 0), 1.7, .3, 'gem')
    rng = np.random.RandomState(6); [m.ball(b.g, b.T.p(math.cos(a) * 5.6, 1.4 + rng.rand() * 2, math.sin(a) * 6.4), 2.0, 'hide', k=.5) for a in np.linspace(.6, 5.6, 8)]
def stalag_crab(b):
    m = b.m; crab(b, (7.4, 6.4, 8.4), 1.35, False); rng = np.random.RandomState(2); [m.limb(m.group(), b.T.p(x, 5.0 - abs(z) * .3, z), b.T.p(x - .6, 5.0 + h, z * 1.15), 1.5, .3, 'hide') for x, z, h in ((-1, 0, 4.6), (1.6, 3.2, 3.4), (1.6, -3.2, 3.4), (-3.6, 2.6, 3.6), (-3.6, -2.6, 3.6))]; [m.shade(b.g, b.T.p(rng.rand() * 8 - 4, 2 + rng.rand() * 3, rng.rand() * 12 - 6), (.4, 2.4, 2.4), -1, R=rot(rng.rand() * 180, rng.rand() * 90)) for _ in range(9)]

BUGS = {
    'honey_beetle': (dict(make_body=bee, high=6., fly=4.), dict(fur=lambda A, B, C: A, band=lambda A, B, C: B, leg='coal', wing='petal_white')),
    'prism_moth': (dict(make_body=moth, high=7., fly=4.), dict(hide=lambda A, B, C: A, under=lambda A, B, C: B, wing=lambda A, B, C: A, spot=lambda A, B, C: C, feel=lambda A, B, C: C)),
    'puff_moth': (dict(make_body=moth, high=7., fly=4.), dict(hide=lambda A, B, C: B, under=lambda A, B, C: A, wing=lambda A, B, C: B, spot='magic_green', feel='bark_pale')),
    'furnace_beetle': (dict(make_body=furnace_beetle, high=6.4), dict(shell=lambda A, B, C: C, under=lambda A, B, C: A, chest='rust', hide='rust', glow=lambda A, B, C: (A, dict(lo=2, line=0)), horn='stone', leg='coal', iris='fire')),
    'bone_beetle': (dict(make_body=bone_beetle, high=5.2), dict(shell=lambda A, B, C: A, under='bark_dark', chest='bark_dark', bone=lambda A, B, C: B, leg='bark_dark')),
    'tomb_scarab': (dict(make_body=tomb_scarab, high=5.4), dict(shell=lambda A, B, C: A, under='coal', chest=lambda A, B, C: A, hide=lambda A, B, C: A, gold=lambda A, B, C: B, leg='coal')),
    'dune_scorpion': (dict(make_body=scorpion, high=4.6), dict(hide=lambda A, B, C: A, sting='bark_dark')),
    'thorn_spider': (dict(make_body=thorn_spider, high=8.0), dict(hide=lambda A, B, C: A, chest=lambda A, B, C: B, leg=lambda A, B, C: B, thorn=lambda A, B, C: C, iris='petal_red')),
    'stalker_spider': (dict(make_body=stalker_spider, high=8.4), dict(hide=lambda A, B, C: A, chest=lambda A, B, C: B, leg=lambda A, B, C: B, stripe=lambda A, B, C: C, iris='petal_red')),
    'ore_crawler': (dict(make_body=crawler, high=4.6), dict(hide=lambda A, B, C: A, under='basalt', dark='basalt', ore=lambda A, B, C: C, leg='basalt', iris='fire')),
    'tide_crab': (dict(make_body=tide_crab, high=5.6, side=52), dict(hide=lambda A, B, C: B, claw=lambda A, B, C: B, under=lambda A, B, C: C, ball='ink')),
    'geode_crab': (dict(make_body=geode_crab, high=7.0, side=52), dict(hide=lambda A, B, C: 'coal' if A == 'stone' else A, claw=lambda A, B, C: 'coal' if A == 'stone' else A, under=lambda A, B, C: 'fur_cream', gem=lambda A, B, C: (C, dict(gloss=.97)), iris='petal_white')),
    'stalag_crab': (dict(make_body=stalag_crab, high=7.6, side=52), dict(hide=lambda A, B, C: A, claw=lambda A, B, C: A, under=lambda A, B, C: B, iris='petal_yellow')),
}
