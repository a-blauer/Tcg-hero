"""1.28.0: slimes, a snail, a mimic, bats, jellies, wisps, snakes, seals and frogs, modeled in one piece (art400_clay.py) after their cards.

Slimes go in hops: they gather, spring and land, and their bodies stretch and flatten with it (`sq`: how flat, `air`: how high). Snakes go by bending: a wave runs along the
body from the neck to the tail, and the body follows the head's path. What floats hangs in the air (`fly`), and what trails behind it trails a moment late.
"""
from art400_quads import *
from art400_quads import _smooth


class Soft:
    KEEP = dict(bob=0., pitch=0., fwd=0., jaw=0., head=0., yaw=0., shut=False, air=0., sq=0., wing=0., tail=0., arm=0., move=0., rear=0.)
    @staticmethod
    def pose(o, anim, i, n):
        t = i / n; g = o.get; p = dict(Soft.KEEP); s = lambda k=1, a=0.: math.sin(TAU * (t * k + a)); c = lambda k=1, a=0.: math.cos(TAU * (t * k + a)); p.update(t=t, anim=anim); way = g('way', 'hop'); go = anim in ('walk', 'run'); k = 1.4 if anim == 'run' else 1.
        if way == 'hop':
            if anim == 'idle': p.update(sq=.06 * s())
            elif go:                                                 # it gathers itself, springs, hangs a moment stretched, and lands flat
                if t < .16: u = t / .16; p.update(sq=.24 * math.sin(math.pi * .5 * u))
                elif t < .72: u = (t - .16) / .56; p.update(air=g('spring', 7.) * k * math.sin(math.pi * u), sq=-.20 * math.cos(math.pi * (u - .12)) if u < .62 else -.05, pitch=12. * math.cos(math.pi * u))
                else: u = (t - .72) / .28; p.update(sq=.30 * math.sin(math.pi * min(1, u * 1.1)) * (1 - .3 * u))
        elif way == 'fly':
            a = {0: 52., 1: 30., 2: -14., 3: -38., 4: -18., 5: 24.}; w = g('beat', None); p['wing'] = 48. * math.cos(TAU * (t * (2 if not go else 2) + .06 * s(2))); p.update(bob=1.6 * -math.sin(TAU * (t * 2 - .05)) if g('wings') else 1.2 * s(), tail=s(1, .2), pitch=(-14. if go else 0.) * g('leans', 1.) + 2 * s(1, .1))
        elif way == 'slither': p.update(move=1. if go else 0., bob=0., head=2. * s(1, .1) if not go else 0., tail=s())
        elif way == 'creep':
            if go: p.update(sq=.07 * s(), move=1., head=2. * s());
            else: p.update(head=2.5 * s(), sq=.02 * s())
        if anim == 'idle' and way != 'hop': p['head'] = 2.5 * s()
        if anim == 'back': q = _smooth((i + 1) / n); p.update(sq=(.22 if way == 'hop' else 0.) * q, pitch=p['pitch'] + 12. * q, fwd=-2.4 * q, jaw=q, rear=q, arm=q, bob=p['bob'] + (1.2 * q if way == 'fly' else 0), wing=20. + 40. * q if way == 'fly' else 0., head=10. * q)
        elif anim == 'hit': q = [.75, 1., .8, .35][min(3, i)]; p.update(sq=(-.18 if way == 'hop' else 0.) * q, pitch=p['pitch'] - 12. * q, fwd=5.0 * q, jaw=[1., .9, .4, 0.][min(3, i)], rear=-.35 * q, arm=-q, wing=-30. * q, head=-12. * q, bob=p['bob'] - (1.2 * q if way == 'fly' else 0))
        elif anim == 'hurt': p.update(sq=.24 if way == 'hop' else 0., pitch=14., fwd=-2.6, jaw=.6, shut=True, head=12., wing=30., rear=.3)
        if 'more_pose' in o: o['more_pose'](p, anim, i, n)
        return p
    def __init__(b, o, p):
        b.o, b.p = o, p; m = b.m = Model(); b.g = m.group(); sq = p['sq']; b.sx = 1 + sq * .75; b.sy = 1 - sq; b.C = V(p['fwd'], o.get('high', 0.) + p['air'] + p['bob'], 0); b.T = Frame(b.C, rot(p['pitch'])); o['make'](b); m.on(None)
    def s(b, x, y, z): return (x * b.sx, y * b.sy, z * b.sx)        # a point or a size of the body as it is squashed just now
    def face(b, x, y, z, how='dot', n=(1, .1, .4), F=None, mat='iris', sees=.2, deep=2.4):
        K = {'k': ('ink', 0), 'w': ('cloth_white', 4), 'i': (mat, 3), 'I': (mat, 4), 'j': (mat, 2)}; m = b.m; F = F or b.T; p = b.p; f0 = m.f; m.on(F)
        A = {'dot': ['wk', 'kk'], 'tall': ['wk', 'kk', 'kk'], 'glow': ['Ii', 'ij'], 'slit': ['II'], 'mad': ['k.', 'wk'], 'angry': ['kk.', 'jIk'], 'one': ['k'], 'spark': ['I'], 'happy': ['.k', 'k.'], 'pale': ['ww', 'ww'], 'small': ['w', 'k'], 'red': ['kkk', 'wIw', 'wkw']}[how]
        for s in (1, -1):
            def art(shot, s=s):
                right = (shot.M @ (F.R @ V(0, 0, 1)))[0] * s > 0; left = (shot.M @ (F.R @ V(1, 0, 0)))[0] < -.3; a = ['kk'] if p['shut'] and how not in ('glow', 'slit', 'spark', 'pale') else A
                return [q[::-1] for q in a] if (right if how in ('mad', 'angry', 'happy') else left) else a
            m.mark((x, y, z * s), art, (n[0], n[1], n[2] * s), key=K, sees=sees, deep=deep, hold=(1, 1))
        m.on(f0)
    def mouth(b, x, y, art, F=None, sees=.4): f0 = b.m.f; b.m.on(F or b.T); b.m.mark((x, y, 0), list(art), (1, 0, 0), key={'k': ('ink', 0), 'w': ('cloth_white', 4), 'r': ('berry', 2), 'p': ('cloth_pink', 3), 'I': ('iris', 4), 'i': ('iris', 3)}, sees=sees, deep=2.6); b.m.on(f0)


# ==================================================================== slimes
def jelly_lights(b, g, r, y): m = b.m; m.shade(g, b.T.p(*b.s(r * .1, y * .42, 0)), b.s(r * .72, y * .30, r * .72), 1); m.shade(g, b.T.p(*b.s(-r * .28, y * 1.52, r * .42)), b.s(r * .26, y * .20, r * .22), 2); m.shade(g, b.T.p(*b.s(-r * .28, y * 1.52, -r * .42)), b.s(r * .22, y * .16, r * .18), 2)      # light goes through it and gathers low down; a shine at the top
def dew_slime(b):
    m, g = b.m, b.g; T = b.T; m.ball(g, T.p(*b.s(.6, 5.0, 0)), b.s(6.4, 5.4, 6.0), 'hide'); m.limb(g, T.p(*b.s(-2, 4.0, 0)), T.p(*b.s(-8.6 - b.p['air'] * .4, 1.8, 0)), 4.0, 1.2, 'hide', k=3.0); m.cutbox(g, (0, -3 + b.C[1] * (b.p['air'] > 1), 0), (30, 3.0, 30)); jelly_lights(b, g, 6.2, 5.0); [m.ball(m.group(), T.p(*b.s(x, y, z)), r, 'hide') for x, y, z, r in ((-9.6 - b.p['air'] * .5, 4.6, 1.6, .95), (-10.6 - b.p['air'] * .6, 2.6, -1.4, .75))]; b.face(6.4 * b.sx, 5.8 * b.sy, 2.0, 'happy' if b.p['anim'] in ('idle', 'walk') else 'mad'); b.mouth(6.9 * b.sx, 3.6 * b.sy, ('k.k', '.k.') if b.p['jaw'] < .3 else ('kk', 'rr')); [m.mark(T.p(*b.s(5.9, 4.2, 3.4 * s)), ['p'], T.d(1, 0, .6 * s), key={'p': ('cloth_pink', 3)}, sees=.4, deep=2.2) for s in (1, -1)]
def heap(b, h=13., r=6.4, foot=8.0):
    """A heap that stands up out of its own puddle."""
    m, g = b.m, b.g; T = b.T; m.chain(g, [T.p(*b.s(0, 2.0, 0)), T.p(*b.s(.2, h * .5, 0)), T.p(*b.s(.8, h - 3.4, 0))], [r * b.sx, r * .86, r * .74], 'hide', kin=3.0); m.ball(g, T.p(*b.s(0, 1.0, 0)), b.s(foot, 2.4, foot), 'hide', k=3.0); rng = np.random.RandomState(4)
    for i in range(8): a = TAU * i / 8 + .3; m.ball(g, V(b.C[0], .8 + b.p['air'], 0) + V(math.cos(a) * foot * b.sx, 0, math.sin(a) * foot * b.sx), (2.0 + rng.rand(), 1.3, 2.0 + rng.rand()), 'hide', k=1.6)
    m.cutbox(g, (0, -3 + b.p['air'], 0), (30, 3.0, 30))
def drips(b, pts, mat='hide'):
    for (x, y, z, l) in pts: b.m.limb(b.g, b.T.p(*b.s(x, y, z)), b.T.p(*b.s(x * 1.04, y - l, z * 1.04)), 1.1, .85, mat, k=.6)
def goo_arms(b, y=9.0, z=5.0, l=6.0, claws=None):
    m = b.m; a = b.p['arm']; sw = 1.2 * math.sin(TAU * b.p['t'])
    for s in (1, -1): A = b.T.p(*b.s(1.4, y, z * s)); E = b.T.p(*b.s(4.2 + 2.6 * max(0, -a), y - 1.6 + 5.6 * max(0, a) + sw * .3 * s, (z + 2.6) * s)); W = b.T.p(*b.s(7.4 + 4.0 * max(0, -a), y - 1.2 + 7.0 * max(0, a) - 2.0 * max(0, -a) + sw * .5 * s, (z + 1.2) * s)); m.chain(b.g, [A, E, W], [2.0, 1.7, 1.9], 'hide', k=1.6, kin=1.0); [m.limb(b.g, W, W + V(1.6, -2.2 + .8 * (q == 0), q * 1.1), 1.0, .5, 'hide', k=.6) for q in (-1, 0, 1)]
def mire_slime(b): m = b.m; heap(b, 14.); goo_arms(b, 8.6, 5.0); drips(b, ((5.6, 6.4, 2.4, 2.6), (5.8, 5.6, -2.0, 3.2), (-4.6, 7.0, 4.0, 3.0), (-4.6, 7.4, -4.0, 2.4))); c = b.T.p(*b.s(.4, 13.0, 0)); q = m.group(); m.limb(q, c, c + V(-.2, 2.6, 0), .55, .5, 'leaf'); m.ball(q, c + V(1.8, 3.6, 0), (2.0, .7, 1.1), 'leaf', R=rot(24)); b.face(5.0 * b.sx, 10.8 * b.sy, 2.0, 'tall'); b.mouth(5.6 * b.sx, 7.9 * b.sy, ('.kk.', 'k..k'))
def tar_slime(b): m = b.m; heap(b, 14.); goo_arms(b, 9.0, 5.0); c = b.T.p(*b.s(-.6, 13.4, 0)); m.chain(b.g, [c, c + V(-.8, 2.6, 0), c + V(-3.0, 3.6, 0)], [1.0, .9, .8], 'hide', k=.8); q = m.group(); m.ball(q, b.T.p(*b.s(5.8, 3.6, 2.2)), 1.7, 'bone'); m.limb(m.group(), b.T.p(*b.s(6.0, 5.2, -2.4)), b.T.p(*b.s(6.8, 2.0, -3.6)), .8, .7, 'bone'); [m.mark(b.T.p(*b.s(7.2, 3.7, 1.7 + d)), ['k'], None, key={'k': ('ink', 0)}, deep=2) for d in (0, 1.4)]; b.face(5.0 * b.sx, 10.6 * b.sy, 1.9, 'pale')
def magma_slime(b):
    m, g = b.m, b.g; T = b.T; m.ball(g, T.p(*b.s(0, 5.0, 0)), b.s(6.8, 5.4, 6.2), 'glow'); m.limb(g, T.p(*b.s(-2, 4.0, 0)), T.p(*b.s(-7.6 - b.p['air'] * .3, 2.0, 0)), 4.0, 1.6, 'glow', k=3.0); m.cutbox(g, (0, -3 + b.C[1] * (b.p['air'] > 1), 0), (30, 3.0, 30)); q = m.group(); m.ball(q, T.p(*b.s(-.4, 5.4, 0)), b.s(6.9, 5.7, 6.4), 'crust'); m.cut(q, T.p(*b.s(5.4, 2.8, 0)), b.s(5.0, 4.6, 7.0)); m.cutbox(q, T.p(*b.s(0, -2.8, 0)), (12, 5.4 * b.sy, 12)); rng = np.random.RandomState(3); [m.cut(q, T.p(*b.s(math.cos(a) * 6.4, 2.6 + rng.rand() * 2.0, math.sin(a) * 6.0)), 1.5) for a in np.linspace(.5, TAU - .5, 9)]; [m.limb(m.group(), T.p(*b.s(x, 9.6 - abs(x) * .3, z)), T.p(*b.s(x - 1.4, 12.0 - abs(x) * .3, z * 1.3)), 1.2, .3, 'crust') for x, z in ((1.6, 1.0), (-1.4, -1.4), (-3.4, 1.2))]; b.face(6.5 * b.sx, 5.6 * b.sy, 2.1, 'dot')
def gloom_slime(b): m, g = b.m, b.g; T = b.T; m.ball(g, T.p(*b.s(.4, 5.8, 0)), b.s(6.2, 6.0, 6.0), 'hide'); m.limb(g, T.p(*b.s(.2, 10.6, 0)), T.p(*b.s(-1.4, 14.0, 0)), 1.7, .4, 'hide', k=1.6); m.limb(g, T.p(*b.s(-2, 3.4, 0)), T.p(*b.s(-8.0 - b.p['air'] * .4, 1.4, 0)), 3.2, .9, 'hide', k=2.6); m.cutbox(g, (0, -3 + b.C[1] * (b.p['air'] > 1), 0), (30, 3.0, 30)); jelly_lights(b, g, 6.0, 5.6); b.face(6.2 * b.sx, 7.4 * b.sy, 2.1, 'mad'); b.mouth(6.6 * b.sx, 5.4 * b.sy, ('.k.', 'k.k')); m.mark(T.p(*b.s(6.2, 2.9, 0)), ['..s..', '..S..', 'sSSSs', '..S..', '..s..'], T.d(1, 0, 0), key={'s': ('star', 3), 'S': ('star', 4)}, sees=.1, deep=6, hold=(2, 2)); m.mark(T.p(*b.s(3.6, 3.0, 5.2)), ['.s.', 'sSs', '.s.'], T.d(.4, 0, 1), key={'s': ('star', 3), 'S': ('star', 4)}, sees=.5, deep=6, hold=(1, 1))
def slime_piece(b):
    """2.1.4: what the Slime King comes apart into: lumps of himself, with two eyes and nothing else. (They were small ones of him, crown and all.)"""
    m, g = b.m, b.g; T = b.T; S = lambda *q: T.p(*b.s(*q)); m.ball(g, S(.3, 5.2, 0), b.s(6.9, 5.6, 6.6), 'hide'); m.ball(g, S(-2.2, 8.6, 1.4), b.s(3.4, 3.0, 3.4), 'hide', k=2.6); rng = np.random.RandomState(6)
    for i in range(7): a = TAU * i / 7 + .5; m.ball(g, V(b.C[0], .9 + b.p['air'], 0) + V(math.cos(a) * 6.6 * b.sx, 0, math.sin(a) * 6.3 * b.sx), (2.2 + rng.rand(), 1.4, 2.2 + rng.rand()), 'hide', k=1.8)
    m.cutbox(g, (0, -3 + b.p['air'], 0), (30, 3.0, 30)); jelly_lights(b, g, 6.4, 5.2); [m.ball(m.group(), S(x, y, z), r, 'hide') for x, y, z, r in ((-8.8 - b.p['air'] * .4, 5.4, -2.0, 1.1), (-9.8 - b.p['air'] * .6, 3.0, 2.2, .8))]
    b.face(6.7 * b.sx, 6.9 * b.sy, 2.3, 'tall'); b.mouth(7.0 * b.sx, 4.3 * b.sy, ('kk',) if b.p['jaw'] < .3 else ('kkk', 'rrr'))
def slime_guard(b):
    """2.1.4: one of the Slime King's guards: a stout slime in a steel helm a size too large, with a round shield on its side. Nothing of his own look: no crown, no grin, not his color."""
    m, g, p = b.m, b.g, b.p; T = b.T; S = lambda *q: T.p(*b.s(*q)); m.ball(g, S(.2, 5.2, 0), b.s(7.3, 5.8, 7.0), 'hide'); m.ball(g, S(0, 1.7, 0), b.s(8.4, 2.3, 8.1), 'hide', k=2.4); m.cutbox(g, (0, -3 + b.C[1] * (p['air'] > 1), 0), (30, 3.0, 30)); jelly_lights(b, g, 6.8, 4.8)
    R = T.R @ rot(5. - 6. * p['jaw']); c = S(-.3, 8.9, 0); k = (b.sx, b.sx * .5 + b.sy * .5, b.sx); at = lambda x, y, z=0.: c + R @ V(x * k[0], y * k[1], z * k[2]); h = m.group()
    m.ball(h, at(0, 0), (6.3 * k[0], 5.6 * k[1], 6.2 * k[2]), 'steel', R=R); m.cutbox(h, at(0, -6.0), (20, 6.0 * k[1], 20), 'steel', R=R)      # the helm: a dome, its rim, a guard for a nose it hasn't got, and a ridge along the top
    q = m.group(); m.ball(q, at(.2, .1), (7.3 * k[0], .95, 7.1 * k[2]), 'trim', R=R); m.limb(m.group(), at(6.3, 1.0), at(7.0, -3.4), .95, .7, 'steel'); m.chain(m.group(), [at(5.6, 2.6), at(2.6, 5.2), at(-2.0, 5.5), at(-5.6, 2.8)], [.7, .95, .95, .7], 'trim')
    w = math.sin(TAU * p['t']) * .5; m.chain(m.group(), [at(.2, 5.6), at(-1.6, 8.6), at(-5.2, 9.4 + w * .4), at(-8.6, 7.4 + w)], [.8, 1.5, 1.7, .4], 'plume', kin=1.0)
    a = math.radians(58.); n = T.R @ V(math.cos(a), .08, math.sin(a)); n = unit(n); o = S(math.cos(a) * 7.0, 4.6, math.sin(a) * 6.9) + n * (.5 + 1.6 * max(0., -p['arm'])); U = np.stack([n, unit(np.cross(V(0, 1, 0), n)), V(0, 1, 0)], 1); d = m.group()      # the shield, on the side it turns to you
    m.ball(d, o, (1.0, 4.1, 4.1), 'trim', R=U); m.ball(m.group(), o + n * .35, (1.0, 3.2, 3.2), 'wood', R=U); m.ball(m.group(), o + n * 1.0, (.9, 1.25, 1.25), 'trim', R=U)
    b.face(7.1 * b.sx, 6.3 * b.sy, 2.5, 'angry')
def spore_slime(b):
    m, g = b.m, b.g; T = b.T; m.ball(g, T.p(*b.s(.2, 6.0, 0)), b.s(5.6, 6.2, 5.6), 'hide', R=T.R @ rot(-8)); m.cutbox(g, (0, -3 + b.C[1] * (b.p['air'] > 1), 0), (30, 3.0, 30)); jelly_lights(b, g, 5.4, 5.8)
    for x, z, h, r in ((-2.4, 1.6, 4.4, 2.5), (-.2, -1.6, 5.6, 2.9), (1.6, 1.8, 3.4, 2.1)): A = T.p(*b.s(x, 10.6 - abs(x) * .3, z)); C = A + V(x * .6 - .8, h, z * .7); m.limb(m.group(), A - V(0, 1, 0), C, .8, .7, 'stalk'); q = m.group(); m.ball(q, C + V(0, .2, 0), (r, r * .8, r), 'cap'); m.cutbox(q, C + V(0, -r * 1.0, 0), (5, r * .84, 5))
    b.face(5.3 * b.sx, 7.4 * b.sy, 2.0, 'happy' if b.p['anim'] in ('idle', 'walk') else 'mad'); b.mouth(5.8 * b.sx, 5.2 * b.sy, ('kkk', '.r.') if b.p['jaw'] < .3 else ('kkk', 'rrr'))
def tidepool_snail(b):
    m, g, p = b.m, b.g, b.p; w = p['sq']; m.chain(g, [(-9.6 - w * 8, 1.0, 0), (-5, 1.6, 0), (2.0, 1.9, 0), (6.6 + w * 6, 2.4, 0)], [.8, 2.1, 2.5, 2.3], 'hide', kin=1.6); m.cutbox(g, (0, -3.0, 0), (30, 3.0, 30)); a = math.radians(64 + p['head'] * 1.4 - 24 * max(0, -p['rear'])); N = V(6.4 + w * 6, 2.8, 0); H = N + V(math.cos(a), math.sin(a), 0) * 6.4 + V(p['fwd'], 0, 0); m.chain(g, [N, H], [2.2, 2.0], 'hide', k=1.8); m.ball(g, H + V(.6, .2, 0), (2.4, 2.0, 2.1), 'hide', k=1.0); m.paintlimb(g, N + V(2.2, -.6, 0), H + V(2.4, -.8, 0), 1.3, 1.3, 'under')
    for s in (1, -1): e = H + V(.6, 4.6 - p['jaw'], 1.8 * s); m.limb(g, H + V(.2, 1.2, .9 * s), e, .7, .6, 'hide', k=.4); m.ball(m.group(), e + V(0, .6, 0), 1.15, 'eyes'); m.mark(e + V(.9, .7, .2 * s), ['k'], None, key={'k': ('ink', 0)}, deep=2)
    c = V(-2.6 + w * 2, 8.6, 0); q = m.group(); m.ball(q, c, (6.2, 6.0, 3.6), 'shell', R=rot(8)); n = 26
    for s in (1, -1):
        P = []
        for i in range(n + 1): u = i / n; r = 5.2 * (1 - u * .94); A_ = math.radians(-60 + 760 * u); P.append(c + V(math.cos(A_) * r, math.sin(A_) * r, s * (2.4 + 1.6 * u)))
        [m.paintlimb(q, P[i], P[i + 1], .62, .62, 'whorl') for i in range(n)]
    m.mark(H + V(2.8, -.6, 0), ['k'], (1, 0, 0), key={'k': ('ink', 0)}, sees=.3)
def mimic(b):
    """A chest that is not one: it bites with its lid and goes about on short legs."""
    m, p = b.m, b.p; t = p['t']; go = p['anim'] in ('walk', 'run'); j = .25 + .10 * math.sin(TAU * t * (2 if go else 1)) + .62 * max(0, p['jaw']); up = b.C[1]; F = b.T; m.on(F); g = m.group(); m.box(g, (0, 6.0, 0), (5.0, 3.6, 7.0), 'hide', r=.5); [m.shade(g, (0, 6.0 + q * 2.2, 0), (6, .32, 9), -1) for q in (-.5, .5)]; m.paintbox(g, (0, 6, 6.1), (9, 9, .95), 'trim'); m.paintbox(g, (0, 6, -6.1), (9, 9, .95), 'trim'); m.paintbox(g, (0, 9.2, 0), (9, .75, 9), 'trim'); m.cutbox(g, (0, 9.6, 0), (4.0, 1.4, 6.0), 'maw')
    L = Frame(F.p(-5.0, 9.6, 0), F.R @ rot(j * 64.)); m.on(L); l = m.group(); m.cone(l, (5.0, .4, 0), 7.0, 1.0, 1.0, 'hide', R=rx(math.pi / 2), sx=5.0, sz=3.9, r=.2); m.cutbox(l, (5.0, -3.6, 0), (9, 4.0, 9), 'maw'); m.paintbox(l, (5, 2, 6.1), (9, 9, .95), 'trim'); m.paintbox(l, (5, 2, -6.1), (9, 9, .95), 'trim'); m.paintbox(l, (9.7, .6, 0), (.9, 1.0, 9), 'trim'); [m.limb(m.group(), (9.4, .1, z), (9.5, -1.7, z), .75, .2, 'fang') for z in (-5, -2.6, 0, 2.6, 5)]; m.on(F); [m.limb(m.group(), (4.4, 9.4, z), (4.5, 11.2, z), .75, .2, 'fang') for z in (-3.8, -1.3, 1.3, 3.8)]
    if j > .32: m.chain(m.group(), [(-1, 9.8, 0), (3.6, 10.8, .6), (7.4, 9.6 - p['jaw'], 1.4), (8.6 + 3 * p['jaw'], 6.8, 1.8)], [1.7, 1.7, 1.5, .9], 'tongue', kin=.8)
    m.box(m.group(), (5.2, 8.0, 0), (.6, 1.5, 1.3), 'trim', r=.3); m.mark((6.0, 8.0, 0), ['k', 'k'], (1, 0, 0), key={'k': ('ink', 0)}, sees=.3); m.on(None)
    for i, (x, z) in enumerate(((2.8, 4.6), (2.8, -4.6), (-2.8, 4.6), (-2.8, -4.6))): f = (t + (.5 if i in (1, 2) else 0)) % 1.0; dx = 2.4 * (.5 - 2 * f) if f < .5 else 2.4 * ((f - .5) * 2 - .5); lf = 0 if f < .5 else 1.3 * math.sin(math.pi * (f - .5) * 2); q = m.group(); A = F.p(x, 2.8, z); m.limb(q, A, V(x + p['fwd'] * .3 + dx * go, 1.0 + lf * go, z), 1.7, 1.5, 'leg'); m.ball(q, V(x + p['fwd'] * .3 + dx * go + .7, .9 + lf * go, z), (2.2, 1.0, 1.7), 'leg', k=.6)
    b.face(5.2, 5.4, 2.4, 'glow') if False else None


# ==================================================================== bats, jellies, wisps
def bat(b, r=(3.9, 4.0, 3.9), one=False, ears=1.0):
    m, g, p = b.m, b.g, b.p; T = b.T; m.on(T); m.ball(g, (0, 0, 0), r, 'hide'); [m.ball(g, (.4, r[1] * .62, 1.0 * s), (1.6, 1.5, 1.4), 'hide', k=1.0) for s in (1, -1)]; j = p['jaw']
    for s in (1, -1): m.limb(g, (-.2, r[1] * .66, r[2] * .5 * s), (-1.0, r[1] * .66 + 4.6 * ears, r[2] * .95 * s), 1.55, .3, 'hide', k=.7); m.paintlimb(g, (.5, r[1] * .9, r[2] * .55 * s), (0., r[1] * .66 + 3.4 * ears, r[2] * .85 * s), .9, .3, 'inear')
    w = p['wing']; a, a2 = math.radians(8 + w), math.radians(8 + 48. * math.cos(TAU * (p['t'] * 2 - .10)) if p['anim'] in ('idle', 'walk', 'run') else w * .8)
    for s in (1, -1):
        A = V(-.4, 1.2, r[2] * .7 * s); d1 = unit(V(.12, math.sin(a) + .25, math.cos(a) * s)); d2 = unit(V(-.10, math.sin(a2), math.cos(a2) * s)); B = A + d1 * 5.6; F_ = [B + unit(d2 + V(.05, .10, 0)) * 7.6, B + unit(d2 * .72 + V(-.55, -.45, 0)) * 7.4, B + unit(d2 * .22 + V(-.75, -.75, 0)) * 6.2]; q = m.group(); m.chain(q, [A, B], [1.0, .8], 'hide'); [m.limb(q, B, f, .62, .25, 'hide') for f in F_]; v = m.group(); W = F_ + [V(-1.6, -1.6, r[2] * .6 * s)]
        for i in range(3):
            for u in np.linspace(.08, .94, 6): m.limb(v, lerp(B, W[i], u), lerp(B if i < 2 else A, W[i + 1], u * (.90 if i < 2 else 1)), .55, .55, 'wing', k=1.0)
    [m.limb(m.group(), (-.4, -r[1] * .8, .9 * s), (-.6, -r[1] - 1.4, 1.1 * s), .45, .25, 'hide') for s in (1, -1)]; m.on(None)
    if one: m.on(T); m.ball(m.group(), (r[0] * .52, .2, 0), (2.4, 2.5, 2.7), 'eyes'); m.mark((r[0] * .52 + 2.3, .2, 0), ['jIj', 'IkI', 'jIj'], (1, 0, 0), key={'k': ('ink', 0), 'I': ('iris', 3), 'j': ('iris', 2)}, sees=.1, deep=5, hold=(1, 1)); m.on(None)
    else:
        b.face(r[0] * .92, .7, 1.6, 'glow' if b.o.get('eye') == 'glow' else 'dot'); m.mark(T.p(r[0] * 1.02, -.5, 0), ['n'], T.d(1, 0, 0), key={'n': ('nose', 2)}, sees=.3); b.mouth(r[0] * 1.0, -1.7, ('w.w',) if j < .3 else ('wkw', 'krk'))
def trailers(b, n, r0, y0, L, w=.8, mat='arm', curl=.35, spread=.55, seg=6):
    """What hangs from a jelly: each a wave of its own, trailing behind when it goes."""
    m, p = b.m, b.p; t = p['t']; go = 1. if p['anim'] in ('walk', 'run') else 0.
    for i in range(n):
        a = TAU * (i + .5) / n; P = []; ln = L * (.78 + .22 * ((i * 3) % 4) / 3)
        for k in range(seg + 1): u = k / seg; wv = math.sin(TAU * (t - u * .75 + i * .23)) * u * 1.7; P.append(b.C + V(math.cos(a) * r0 * (1 - spread * u * .5) - go * 4.6 * u * u + wv * .6, y0 - ln * u + (curl * 3.0 * u ** 3), math.sin(a) * r0 * (1 - spread * u * .5) + wv * .7))
        m.chain(m.group(), P, [w * (1 - .62 * k / seg) for k in range(seg + 1)], mat, kin=.5)
def lantern_jelly(b): m, g = b.m, b.g; T = b.T; pu = 1 + .05 * math.sin(TAU * b.p['t'] * 2); m.on(T); m.ball(g, (0, 1.2, 0), (6.8 * pu, 5.8 / pu, 6.8 * pu), 'hide'); m.cutbox(g, (0, -4.4, 0), (12, 5.0, 12)); m.ring(g, (0, .8, 0), 6.5 * pu, 6.5 * pu, 1.0, 'rim', k=.3); q = m.group(); m.ball(q, (2.4, 3.4, 0), (4.9, 2.9, 3.2), 'lamp'); m.shade(g, (-2.6, 5.0, 2.8), (1.8, 1.1, 1.4), 1); m.on(None); trailers(b, 9, 4.6, .6, 12.5, .85); b.face(6.9, 3.3, 1.4, 'one', (1, .1, .25));
def reef_jelly(b):
    m, g = b.m, b.g; T = b.T; pu = 1 + .05 * math.sin(TAU * b.p['t'] * 2); m.on(T); m.ball(g, (0, 1.6, 0), (6.2 * pu, 5.4 / pu, 6.2 * pu), 'hide'); m.cutbox(g, (0, -4.6, 0), (12, 5.0, 12)); [m.ball(g, (math.cos(a) * 5.0, .9, math.sin(a) * 5.0), (2.0, 1.6, 2.0), 'hide', k=1.0) for a in np.linspace(0, TAU, 9)[:-1]]; [m.paint(g, (x, y, z), 1.0, 'spot') for x, y, z in ((-1.0, 6.6, 1.6), (2.0, 6.0, -1.8), (-3.4, 5.0, -2.0), (0.6, 5.4, 4.2), (-3.0, 4.4, 3.4))]; m.on(None); trailers(b, 8, 3.8, .4, 12.0, 1.05, 'hide', curl=.9); b.face(6.2, 2.6, 1.9, 'dot', (1, .1, .4)); b.mouth(6.7, .8, ('k.k', '.k.'))
def rime_wisp(b):
    """A small white whale made of cold air, its tail a curl of snow."""
    m, g, p = b.m, b.g, b.p; T = b.T; sw = p['tail']; m.on(T); m.ball(g, (1.8, 0, 0), (6.0, 4.4, 4.3), 'hide'); m.ball(g, (4.6, -.3, 0), (3.8, 3.7, 3.8), 'hide', k=1.6); m.paint(g, (3.4, -3.4, 0), (5.8, 2.7, 3.6), 'under', only='hide'); [m.shade(g, (2.0 + i * 1.7, -3.4, 0), (.35, 3, 4), -1) for i in range(3)]; q = m.group(); P = [(-2.4, -.4, 0), (-6.4, -1.4 + sw * .4, sw * .6), (-9.8, .4 + sw * .6, sw), (-10.4, 3.8 + sw * .6, sw), (-7.8, 5.0 + sw * .5, sw), (-6.8, 3.0 + sw * .4, sw)]; m.chain(q, P, [3.6, 2.9, 2.2, 1.7, 1.2, .5], 'cloud', kin=1.4); [m.ball(q, (x, y, z), r, 'cloud', k=.8) for x, y, z, r in ((.2, 4.4, 0, 2.1), (-1.8, 3.8, 1.6, 1.9), (-1.8, 3.8, -1.6, 1.9), (2.0, 4.8, .4, 1.5), (-3.4, 2.0, 2.2, 1.8), (-3.4, 2.0, -2.2, 1.8))]; f = 14. * math.sin(TAU * p['t'])
    [m.ball(g, V(1.8, -2.4, 4.4 * s) + rot(0, 0, 0) @ V(-1.2, -.8 + f * .04, 1.4 * s), (2.4, .8, 1.5), 'hide', k=.8, R=rot(-24, 20 * s, 30 * s)) for s in (1, -1)]; m.on(None); b.face(7.0, .6, 2.9, 'dot', (.5, .1, .8), sees=.05)
def glimmer_wisp(b):
    m, p = b.m, b.p; F = b.T; m.on(F); q = m.group(); n = 13; sw = p['tail'] * 4
    for i in range(n - 1):
        f = lambda u: (V(math.cos(math.radians(150 + 210 * u + sw)) * 7.0, math.sin(math.radians(150 + 210 * u + sw)) * 7.0 - .6, 0), .4 + 2.5 * math.sin(math.pi * u) ** .8); (A, r0), (B, r1) = f(i / (n - 1)), f((i + 1) / (n - 1)); m.limb(q, A, B, r0, r1, 'moon', k=.8)
    s_ = m.group(); C = V(1.6, 2.4, 0); a0 = 90 + 8 * math.sin(TAU * p['t']); [m.limb(s_, C, C + V(math.cos(math.radians(a0 + k * 72)) * (5.4 if k else 6.4), math.sin(math.radians(a0 + k * 72)) * (5.4 if k else 6.4), 0), 2.3, .35, 'star', k=.5) for k in range(5)]; m.on(None); b.face(3.8, 2.9, 1.2, 'tall', (1, 0, .2), sees=-.3, deep=4) if False else [m.mark(F.p(1.6 + dx, 2.9, 2.3), ['k', 'k'], None, key={'k': ('ink', 0)}, deep=5) for dx in (0., 2.0)]; [m.mark(F.p(2.6, 2.9, dz), ['k', 'k'], F.d(1, 0, 0), key={'k': ('ink', 0)}, sees=.7, deep=5) for dz in (-1.1, 1.1)]
def dust_devil(b):
    m, g, p = b.m, b.g, b.p; t = p['t']; n = 9; P = []
    for i in range(n): u = i / (n - 1); wv = math.sin(TAU * (t - u * .8)) * (1.6 - u); P.append((V(p['fwd'] * u + wv * .9, 1.0 + u * 20.0, math.cos(TAU * (t - u * .8)) * .8 * (1 - u * .5)), .8 + 6.4 * u ** 1.25))
    for i in range(n - 1): (A, r0), (B, r1) = P[i], P[i + 1]; m.cone(g, (A + B) / 2, (B - A)[1] / 2 + .3, r0, r1, 'hide', k=.8, r=.2)
    top = P[-1][0]; m.cut(g, top + V(0, 1.4, 0), (6.4, 2.2, 6.4), 'dark')
    for i in range(7): u = .10 + i * .13; a0 = TAU * (t * 1.0 + i * .37); q = int(u * (n - 1)); c = lerp(P[q][0], P[min(n - 1, q + 1)][0], u * (n - 1) - q); r = .8 + 6.4 * u ** 1.25; [m.shade(g, c + V(math.cos(a0 + k * .5) * r, k * .32, math.sin(a0 + k * .5) * r), 1.05, -1 if i % 2 else 1) for k in range(5)]
    for i in range(6): a = TAU * (t + i / 6); r = 8.8 + (i % 2) * 1.6; m.ball(m.group(), V(p['fwd'] * .5 + math.cos(a) * r, 4.5 + (i * 3.1) % 14, math.sin(a) * r), .9, 'grit')
    F = Frame(lerp(P[6][0], P[7][0], .3), rot(p['pitch'] * .5)); arm = p['arm']
    for s in (1, -1): A = F.p(.6, -1.0, 4.6 * s); E = A + V(1.6, -1.0 + 3.4 * max(0, arm), 3.0 * s); W = E + V(2.4 + 2.4 * max(0, -arm), 1.0 + 3.0 * max(0, arm), .4 * s); m.chain(g, [A, E, W], [1.3, 1.1, 1.5], 'hide', k=1.2)
    b.face(5.4, .8, 2.2, 'glow', (1, .1, .35), F=F); b.mouth(5.6, -1.8, ('.kk.', 'k..k'), F=F)
def candle_wisp(b):
    m, g, p = b.m, b.g, b.p; T = b.T; t = p['t']; m.ball(m.group(), (p['fwd'] * .3, 1.0, 0), (5.6 * b.sx, 1.2, 5.6 * b.sx), 'dish'); m.chain(g, [T.p(*b.s(0, 2.4, 0)), T.p(*b.s(-.6, 7.0, 0)), T.p(*b.s(.4, 11.6, 0))], [4.2 * b.sx, 3.5, 3.0], 'hide', kin=1.4); [m.limb(g, T.p(*b.s(math.cos(a) * 2.9, y, math.sin(a) * 2.9)), T.p(*b.s(math.cos(a) * 3.6, y - l, math.sin(a) * 3.6)), .95, .8, 'hide', k=.6) for a, y, l in ((.8, 11.4, 4.0), (2.2, 11.6, 3.0), (3.6, 11.2, 5.0), (5.0, 11.6, 3.4), (5.9, 11.0, 2.4))]; c = T.p(*b.s(.4, 14.0, 0)); m.limb(m.group(), c, c + V(0, 2.0, 0), .4, .35, 'wick'); f = m.group(); sw = math.sin(TAU * t * 2) * .9 - (1.4 if p['anim'] in ('walk', 'run') else 0); m.ball(f, c + V(.0, 3.6, 0), (2.3, 2.7, 2.2), 'flame'); m.limb(f, c + V(0, 4.6, 0), c + V(sw * 1.4, 10.0 + .8 * math.sin(TAU * t * 3), 0), 1.9, .3, 'flame', k=1.0); m.ball(f, c + V(.8, 3.0, 0), (1.3, 1.6, 1.4), 'flame2', near=.8); b.face(3.1, 9.4 * b.sy, 1.4, 'mad', F=T); b.mouth(3.6, 7.0 * b.sy, ('kk',) if p['jaw'] < .3 else ('kk', 'kk'), F=T)


# ==================================================================== snakes
def snake(b, r=3.0, L=34., up=9., n=20, hood=0., head='snake', amp=3.6, tail=.5, horn=None, crest=None):
    """The body follows a wave; the front of it is raised, and the head held level. At rest it lies in loose bends, not in a coil."""
    b.o['wave'] = L / 1.62; m, g, p = b.m, b.g, b.p; t, go = p['t'], p['move']; P = []; R = []; rs = p['rear']; up_ = up * (1 - .30 * go) + 2.6 * max(0, rs) - up * .42 * max(0, -rs) * 1.6; rise = .30
    for i in range(n + 1):
        u = i / n; x = L * .42 - u * L * (1.0 if go else .88); ph = TAU * (u * 1.62 + (t if go else 0.)); A = amp * (.50 + .60 * u) * (1. if go else 1.12) * min(1., max(0., (u - rise * .50) / .20)) * (1 - .35 * max(0., u - .8) / .2); z = math.sin(ph) * A; h = 0.
        if u < rise: q = 1 - u / rise; h = up_ * _smooth(q); x += -2.6 * math.sin(math.pi * q) * .8 + 1.4 * q + p['fwd'] * (.3 + .9 * q)
        P.append(V(x, r * .92 * (1 - .6 * u ** 3) + h, z)); R.append(max(tail, r * (.86 + .24 * math.sin(math.pi * min(1, u * 1.25))) * (1 - max(0, u - .55) / .45 * .86)))
    m.chain(g, P, R, 'hide', kin=1.2); b.P, b.Rr = P, R
    for i in range(n): d = P[i + 1] - P[i]; f = V(.9, .0, 0) if P[i][1] > r * 1.8 else V(0, -.95, 0); m.paintlimb(g, P[i] + f * R[i], P[i + 1] + (V(.9, 0, 0) if P[i + 1][1] > r * 1.8 else V(0, -.95, 0)) * R[i + 1], R[i] * .62, R[i + 1] * .62, 'under', only='hide')
    if hood:
        for i in range(1, 5): m.ball(g, P[i] + V(-.3, 0, 0), (r * .62, r * 1.1, r * hood * (1.05 - .13 * abs(i - 2))), 'hide', k=1.4); m.paint(g, P[i] + V(r * .7, 0, 0), (r * .6, r * 1.1, r * hood * .72), 'under', only='hide')
    H = b.HF = Frame(P[0] + V(1.0, .6, 0), rot(p['head'] - 4., p['yaw'])); m.on(H); j = p['jaw']; k = r / 3.0
    if head == 'worm':
        m.ball(g, (0, 0, 0), (r * 1.1, r * 1.12, r * 1.12), 'hide', k=1.0); m.cone(m.group(), (r * .95, 0, 0), .5, r * .92, r * .96, 'gum', R=rot(-90), r=.4); m.cut(g, (r * 1.2, 0, 0), (r * .8, r * .62, r * .62), 'maw'); [m.limb(m.group(), (r * 1.25, math.cos(a) * r * .72, math.sin(a) * r * .72), (r * 1.4, math.cos(a) * r * .30, math.sin(a) * r * .30), .6, .2, 'fang') for a in np.linspace(0, TAU, 8)[:-1]]
    else:
        m.ball(g, (.4 * k, .2, 0), (3.1 * k, 2.2 * k, 2.9 * k), 'hide', k=1.4); m.limb(g, (1.6 * k, .2, 0), (5.4 * k, -.3, 0), 2.1 * k, 1.35 * k, 'hide', k=1.2); m.limb(g, (1.0 * k, -1.2 * k, 0), (4.6 * k, -1.7 * k - j * 2.8 * k, 0), 1.4 * k, .9 * k, 'under', k=.8)
        if j > .25: m.cut(g, (3.6 * k, -.9 * k - j * 1.2 * k, 0), (2.8 * k, .4 + .9 * j * k, 2.2 * k), 'maw'); [m.limb(m.group(), (4.8 * k, -.8 * k, 1.0 * k * s), (4.9 * k, -2.6 * k, 1.0 * k * s), .42, .15, 'fang') for s in (1, -1)]
        elif p['anim'] in ('idle', 'walk') and .3 < t < .6: m.chain(m.group(), [(6.4 * k, -.9, 0), (8.6 * k, -.8, 0)], [.35, .3], 'tongue'); [m.limb(m.group(), (8.6 * k, -.8, 0), (9.6 * k, -.4, .7 * s), .3, .2, 'tongue') for s in (1, -1)]
        if horn: [m.limb(m.group(), (-.2, 1.6 * k, z), (-2.0, 5.4 * k, z * 1.6), .95 * k, .25, 'horn') for z in ((0,) if horn == 1 else (-1.4 * k, 1.4 * k))]
        if crest: q = m.group(); [m.limb(q, (.4 - i * .9, 1.6 * k, 0), (-.8 - i * 1.6, 4.8 * k - i * .5, 0), .95, .3, 'crest', k=.4) for i in range(3)]
    m.on(None)
    if head != 'worm' and b.o.get('eye') != 'none': b.face(2.4 * k, 1.1 * k, 2.3 * k, b.o.get('eye', 'angry'), (.5, .25, .9), F=H, sees=.02)
def bands(b, mat='mark', every=3, only='hide', w=.9): [b.m.paint(b.g, b.P[i], (w, 9, 9), mat, only=only) for i in range(5, len(b.P) - 2, every)]
def sun_cobra(b): m = b.m; snake(b, 2.5, 40., 11., hood=1.95, amp=5.6); [m.paint(b.g, b.P[i] + V(0, b.Rr[i] * .9, 0), (1.5, 1.4, 1.2), 'mark', only='hide') for i in range(5, 15, 2)]; [m.paint(b.g, b.P[2] + V(-1.8, .4, 2.6 * s), (1.6, 1.5, 1.2), 'mark', only='hide') for s in (1, -1)]
def grass_viper(b): m = b.m; snake(b, 2.1, 38., 6.5, amp=5.4); [m.paint(b.g, b.P[i] + V(0, b.Rr[i] * .9, (.8 if i % 2 else -.8)), (1.5, 1.2, 1.1), 'mark', only='hide') for i in range(4, 16)]
def gem_serpent(b): m = b.m; snake(b, 2.7, 42., 11., horn=1, amp=5.8); [m.mark(b.P[i] + V(.2, b.Rr[i] * .4, b.Rr[i] * .9 * s), ['.a.', 'aAa', '.a.'] if i % 4 == 0 else ['A'], (0, .3, s), key={'a': ('mark', 3), 'A': ('mark', 4)}, sees=.25, deep=2.4, hold=(1, 1) if i % 4 == 0 else (0, 0)) for i in range(2, 15, 2) for s in (1, -1)]
def archive_serpent(b): snake(b, 2.6, 42., 10., crest=True, hood=1.35, amp=5.8); bands(b, 'mark', 2, w=.8)
def sea_serpent(b):
    m = b.m; snake(b, 3.2, 52., 15., amp=7.0, horn=2); g = m.group(); [m.limb(g, b.P[i] + V(0, b.Rr[i] * .7, 0), b.P[i] + V(-1.9, b.Rr[i] + 2.9 - i * .10, 0), 1.35, .3, 'fin', k=.5) for i in range(1, 15)]; H = b.HF; f = m.group(); [m.limb(f, H.p(-.8, .2, 2.4 * s), H.p(-3.6, 2.8 - q * 2.2, (5.6 - abs(q) * .6) * s), .95, .3, 'fin', k=.5) for s in (1, -1) for q in (0, 1, 2)]; e = b.P[-1]; [m.limb(m.group(), e, e + V(-3.8, 1.6 * q + .6, 2.0 * q), 1.1, .3, 'fin') for q in (1, -1)]
def mud_eel(b): m = b.m; snake(b, 2.7, 44., 9.5, amp=6.0); g = m.group(); [m.limb(g, b.P[i] + V(0, b.Rr[i] * .6, 0), b.P[i] + V(-1.0, b.Rr[i] + 1.7, 0), 1.2, .5, 'fin', k=1.0) for i in range(3, 16)]; q = m.group(); a = b.p['t']; [m.chain(q, [b.P[i] + V(0, b.Rr[i], b.Rr[i] * .5 * s), b.P[i] + V(-1.4, b.Rr[i] + 2.4, b.Rr[i] * .9 * s), b.P[i] + V(-.6, b.Rr[i] + 3.2, b.Rr[i] * 1.2 * s), b.P[i] + V(-2.4, b.Rr[i] + 5.4, b.Rr[i] * 1.3 * s)], [.45, .4, .4, .2], 'spark') for i, s in (((3, 1), (7, -1), (11, 1)) if int(a * 4) % 2 == 0 else ((5, -1), (9, 1), (13, -1)))]
def tunnel_worm(b): m = b.m; snake(b, 4.2, 48., 9.0, head='worm', amp=5.8, tail=1.8, n=21); [m.shade(b.g, b.P[i], (.5, 9, 9), -1, R=rot(math.degrees(math.atan2((b.P[i] - b.P[i + 1])[1], (b.P[i] - b.P[i + 1])[0])), 0)) for i in range(1, 18)]


# ==================================================================== seals and frogs
def seal(b, r=(9.0, 5.2, 5.6), up=1.0, tusks=False, nl=7.0, hr=3.7):
    """It hauls itself along on its flippers, chest up."""
    m, g, p = b.m, b.g, b.p; t = p['t']; go = p['anim'] in ('walk', 'run'); k = math.sin(TAU * t) if go else 0.; lift = (1.4 * max(0., k) if go else 0.) + 1.6 * max(0, p['rear']); fw = p['fwd'] + 1.0 * (math.cos(TAU * t) if go else 0.); m.ball(g, (-2.0 + fw * .4, r[1] * .84, 0), r, 'hide', R=rot(4 + lift * 1.6)); m.ball(g, (3.4 + fw, r[1] * 1.0 + lift, 0), (5.2, r[1] * .98, r[2] * .92), 'hide', k=3.4); a = math.radians(58. + p['head'] * .8 + 14. * max(0, p['rear']) - 44. * max(0, -p['rear'])); N = V(5.4 + fw, r[1] * 1.5 + lift, 0); H = N + V(math.cos(a), math.sin(a), 0) * nl; m.limb(g, N, H, r[2] * .74, hr * .92, 'hide', k=3.4); m.paintlimb(g, N + V(4.0, -2.6, 0), H + V(2.6, -2.6, 0), 2.6, 1.8, 'under', only='hide'); m.paint(g, (2.0 + fw, .6, 0), (8.0, 3.0, 4.0), 'under', only='hide'); b.HF = F = Frame(H, rot(-6. + p['head'] * .4)); m.on(F); m.ball(g, (.4, .2, 0), (hr, hr * .92, hr * .95), 'hide', k=1.0); m.ball(g, (hr * .82, -hr * .28, 0), (hr * .62, hr * .48, hr * .66), 'hide', k=.8); m.ball(m.group(), (hr * 1.32, -hr * .04, 0), (.8, .65, 1.0), 'nose'); j = p['jaw']
    if j > .3: m.cut(g, (hr * 1.1, -hr * .72, 0), (1.8, .9 * j, 1.5), 'maw')
    if tusks: [m.limb(m.group(), (hr * .95, -hr * .55, 1.2 * s), (hr * 1.05, -hr * .55 - 4.6, 1.5 * s), .75, .3, 'tusk') for s in (1, -1)]
    m.on(None); b.face(hr * .72, hr * .34, hr * .70, 'tall', (.7, .2, .7), F=F, sees=.05)
    for s in (1, -1): f = (t + (0 if s > 0 else .0)) % 1.0; dx = 2.6 * math.cos(TAU * f) if go else 0.; A = V(3.6 + fw, r[1] * .62 + lift, r[2] * .74 * s); W = V(4.6 + fw * .5 + dx, .9 + max(0., -math.sin(TAU * f)) * 1.0 * go, (r[2] + 3.4) * s); m.limb(g, A, W, 1.9, 1.3, 'fin', k=1.4); m.ball(g, W + V(-.4, -.2, .8 * s), (2.3, .75, 1.7), 'fin', k=.8, R=rot(0, 30 * s))
    T = V(-r[0] - .6 + fw * .3, 1.6 + (.8 * max(0., -k) if go else 0), 0); m.limb(g, V(-r[0] * .7, r[1] * .6, 0), T, 2.8, 1.5, 'hide', k=2.0); [m.ball(g, T + V(-2.4, -.4, 1.6 * s), (3.0, .75, 1.4), 'fin', k=.9, R=rot(6, 28 * s)) for s in (1, -1)]
def tusk_seal(b): seal(b, (10.4, 6.6, 6.8), tusks=True, nl=6.4, hr=4.5); m = b.m; [m.ball(b.g, b.HF.p(3.6, -1.4, 1.5 * s), (1.8, 1.6, 1.7), 'under', k=.8) for s in (1, -1)]
def shore_seal(b): seal(b, (9.0, 4.5, 4.8), nl=6.8, hr=3.3); m = b.m; rng = np.random.RandomState(3); [m.paintlimb(b.g, V(4 - i * 2.4, 9.4, 1.0 * s), V(3 - i * 2.4, 4.4, 8 * s), .7, .5, 'mark', only='hide') for i in range(6) for s in (1, -1)]
def leaps(p, anim, i, n):
    """A frog sits, gathers, and leaps with its legs trailing out behind it."""
    if anim in ('walk', 'run'): t = i / n; k = 1.35 if anim == 'run' else 1.; u = min(1., max(0., (t - .12) / .56)); p.update(air=8.4 * k * math.sin(math.pi * u), pitch=22. * math.cos(math.pi * u) * (0 < u < 1), sq=.16 * math.sin(math.pi * t / .12) if t < .12 else (.24 * math.sin(math.pi * (t - .68) / .32) if t > .68 else 0.), rear=0., move=math.sin(math.pi * min(1., u * 1.15)) ** .7 if 0 < u < 1 else 0.)
def frog(b, r=(7.0, 4.9, 6.0)):
    m, g, p = b.m, b.g, b.p; T = b.T; ex = p['move']; m.on(T); y = 5.4 * b.sy; m.ball(g, (0, y, 0), b.s(*r), 'hide', R=rot(20 - 10 * ex)); m.ball(g, (4.0 * b.sx, y + 1.8, 0), b.s(4.7, 3.7, 5.2), 'hide', k=2.4); m.paint(g, (3.8, y - 3.6, 0), (7.2, 3.8, 5.4), 'under', only='hide'); j = p['jaw']; th = math.sin(TAU * p['t']) if p['anim'] == 'idle' else 0.
    if p['anim'] == 'idle' or p['anim'] == 'back': m.ball(g, (6.4, y - 1.2, 0), (2.2 + .9 * max(0, th) + 1.6 * j, 1.8 + .7 * max(0, th) + 1.2 * j, 3.4 + .7 * max(0, th)), 'under', k=.8)
    for s in (1, -1): m.ball(g, (4.6, y + 4.9, 2.9 * s), (2.0, 1.9, 1.7), 'hide', k=.8); m.ball(m.group(), (5.3, y + 5.2, 3.3 * s), (1.5, 1.5, 1.35), 'iris', near=.2)
    m.on(None); K = {'k': ('ink', 0)}
    for s in (1, -1): m.mark(T.p(6.4, y + 5.3, 3.9 * s), ['kk'] if not p['shut'] else ['k'], T.d(.6, .1, .7 * s), key=K, sees=.0, deep=2.4)
    b.mouth(8.4 * b.sx, y + .6, ('kkkkkk',) if j < .3 else ('kkkkkk', 'krrrrk'), sees=.5); [m.paintlimb(g, T.p(8.0, y + .6, 1.0 * s), T.p(2.6, y + 1.0, 5.6 * s), .4, .35, 'line') for s in (1, -1)]
    for s in (1, -1):                                                # hind legs: folded up beside it, or stretched out behind
        hip = T.p(-3.4, 3.8 * b.sy, 3.6 * s); kn = lerp(T.p(.8, 5.0, 7.0 * s), T.p(-7.0, 2.6, 4.4 * s), ex); an = lerp(V(-3.6 + p['fwd'] * .2, 1.4 + p['air'], 6.8 * s), T.p(-11.6, 1.0, 4.0 * s), ex); to = lerp(an + V(3.6, -.7, .8 * s), an + V(-3.4, -1.6, .4 * s), ex); m.chain(g, [hip, kn, an, to], [2.7, 2.2, 1.4, .9], 'hide', k=1.6, kin=.7); [m.limb(g, to, to + V(1.9 if ex < .5 else -1.9, -.2, z * 1.3), .6, .35, 'hide', k=.3) for z in (-1, 0, 1)]
        A = T.p(3.8, 3.0 * b.sy, 4.2 * s); W = lerp(V(5.6 + p['fwd'] * .4, .9 + p['air'], 5.8 * s), T.p(6.4, 1.2, 5.0 * s), ex); m.chain(g, [A, (A + W) / 2 + V(-.8, .4, .8 * s), W], [1.6, 1.3, 1.0], 'hide', k=1.2, kin=.6); [m.limb(g, W, W + V(1.7, -.3, z * 1.0), .55, .35, 'hide', k=.3) for z in (-1, 0, 1)]
def bog_toad(b): m = b.m; frog(b); rng = np.random.RandomState(2); [m.paint(b.g, b.T.p(rng.rand() * 10 - 6, 7.0 + rng.rand() * 3.4, rng.rand() * 9 - 4.5), 1.0 + rng.rand() * .7, 'mark', only='hide') for _ in range(15)]
def rot_toad(b):
    m = b.m; frog(b); rng = np.random.RandomState(5); [m.paint(b.g, b.T.p(rng.rand() * 10 - 6, 7.0 + rng.rand() * 3.4, rng.rand() * 9 - 4.5), 1.1 + rng.rand() * .6, 'mark', only='hide') for _ in range(9)]
    for x, z, h, r in ((-1.0, 1.4, 3.0, 2.3), (-3.6, -1.6, 4.0, 2.6), (-5.4, 1.6, 2.4, 1.8)): A = b.T.p(x, 9.4 * b.sy - abs(x + 1) * .3, z); C = A + V(-.6, h, z * .4); m.limb(m.group(), A - V(0, 1, 0), C, .75, .65, 'stalk'); q = m.group(); m.ball(q, C + V(0, .2, 0), (r, r * .8, r), 'mark'); m.cutbox(q, C + V(0, -r, 0), (5, r * .84, 5))


SOFT = {
    'dew_slime': (dict(make=dew_slime), dict()),
    'mire_slime': (dict(make=mire_slime, spring=3.6), dict(hide=lambda A, B, C: (A, dict(gloss=.985)), leaf='leaf')),
    'tar_slime': (dict(make=tar_slime, spring=3.6), dict(hide=lambda A, B, C: ('coal' if A == 'marble' else ('ink' if A == 'stone' else A), dict(gloss=.97)), bone='marble')),
    'magma_slime': (dict(make=magma_slime, spring=6.), dict(crust=lambda A, B, C: A, glow=lambda A, B, C: (B, dict(cuts=(.20, .42, .70))))),
    'gloom_slime': (dict(make=gloom_slime), dict(star='magic_teal')),
    'spore_slime': (dict(make=spore_slime), dict(stalk=lambda A, B, C: C, cap=lambda A, B, C: B)),
    'tidepool_snail': (dict(make=tidepool_snail, way='creep'), dict(shell=lambda A, B, C: B, whorl=lambda A, B, C: C, eyes='cloth_white', under='fur_cream')),
    'mimic': (dict(make=mimic, way='creep'), dict(trim=lambda A, B, C: C, leg=lambda A, B, C: B, tongue='cloth_pink')),
    'gloom_bat': (dict(make=bat, way='fly', wings=True, high=15., eye='glow'), dict(wing=lambda A, B, C: B, iris='petal_red', nose='cloth_pink')),
    'cave_bat': (dict(make=bat, way='fly', wings=True, high=15.), dict(wing=lambda A, B, C: B, inear='cloth_pink', nose='cloth_pink', iris='petal_red')),
    'soot_bat': (dict(make=lambda b: bat(b, (4.2, 4.2, 4.2), one=True, ears=.8), way='fly', wings=True, high=15.), dict(hide=lambda A, B, C: B, wing=lambda A, B, C: A, eyes='cloth_white', iris='petal_red', nose='coal')),
    'lantern_jelly': (dict(make=lantern_jelly, way='fly', high=16., leans=.6), dict(rim=lambda A, B, C: 'cloth_white', lamp=lambda A, B, C: (C, dict(lo=2)), arm=lambda A, B, C: A)),
    'reef_jelly': (dict(make=reef_jelly, way='fly', high=15., leans=.6), dict(spot=lambda A, B, C: (A, dict(shift=-1)))),
    'rime_wisp': (dict(make=rime_wisp, way='fly', high=13.), dict(hide=lambda A, B, C: A, under='petal_white', cloud='petal_white')),
    'glimmer_wisp': (dict(make=glimmer_wisp, way='fly', high=15., leans=.4), dict(star=lambda A, B, C: A, moon=lambda A, B, C: B)),
    'dust_devil': (dict(make=dust_devil, way='fly', high=0., leans=.4), dict(iris=lambda A, B, C: B, grit=lambda A, B, C: C, dark=lambda A, B, C: (A, dict(shift=-2)))),
    'candle_wisp': (dict(make=candle_wisp, way='hop', spring=2.4), dict(dish=lambda A, B, C: A, hide='fur_cream', wick='coal', flame='fire', flame2=lambda A, B, C: ('petal_yellow', dict(lo=3)))),
    'sun_cobra': (dict(make=sun_cobra, way='slither', tilt=40), dict(mark=lambda A, B, C: C)),
    'grass_viper': (dict(make=grass_viper, way='slither', tilt=40), dict(mark=lambda A, B, C: C)),
    'gem_serpent': (dict(make=gem_serpent, way='slither', tilt=40), dict(horn=lambda A, B, C: C, mark=lambda A, B, C: C)),
    'archive_serpent': (dict(make=archive_serpent, way='slither', tilt=40), dict(crest=lambda A, B, C: C, mark=lambda A, B, C: C)),
    'sea_serpent': (dict(make=sea_serpent, way='slither', tilt=40), dict(fin=lambda A, B, C: C, horn=lambda A, B, C: C)),
    'mud_eel': (dict(make=mud_eel, way='slither', tilt=40), dict(under='fur_cream', fin=lambda A, B, C: A, spark='petal_yellow')),
    'tunnel_worm': (dict(make=tunnel_worm, way='slither', tilt=40), dict(under=lambda A, B, C: B, gum='cloth_pink')),
    'tusk_seal': (dict(make=tusk_seal, way='creep'), dict(under='steel', fin=lambda A, B, C: (A, dict(shift=-1)))),
    'shore_seal': (dict(make=shore_seal, way='creep'), dict(under='fur_cream', mark=lambda A, B, C: (A, dict(shift=-1)), fin=lambda A, B, C: (A, dict(shift=-1)))),
    'bog_toad': (dict(make=bog_toad, way='hop', more_pose=leaps), dict(mark=lambda A, B, C: (A, dict(shift=-1)), under='fur_cream', iris='petal_yellow', line=lambda A, B, C: (A, dict(flat=0)))),
    'rot_toad': (dict(make=rot_toad, way='hop', more_pose=leaps), dict(mark=lambda A, B, C: B, stalk='fur_cream', under='cloth_pink', iris='petal_yellow', line=lambda A, B, C: (A, dict(flat=0)))),
}
