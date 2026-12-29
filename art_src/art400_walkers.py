"""1.28.0: whoever goes on two legs: golems, imps, squirrels, mushrooms, scarecrows, raptors. A skeleton with real joints (`Walker`), and for each of them the flesh laid on it.

    o: leg (hip to sole), tor (hips to shoulders), hipw, shw (half widths), ua, fa (upper arm, forearm), neck (shoulders to the middle of the head), stride, lift, plus make (what draws it) and what it needs.
The joints: P hips, C chest (between the shoulders), HD the head's frame, TF the trunk's frame; for each side (1 its right, -1 its left): hip, knee, ankle, sh, el, wr.
"""
from art400_quads import *
from art400_quads import _smooth


def two(t, S, lift, duty=.60):
    """Two feet in a walk, half a step apart: (forward, up, how far through its swing)."""
    out = []
    for off in (0., .5):
        f = (t - off) % 1.0
        if f < duty: out.append((S / 2 - S * f / duty, 0., 0.))
        else: u = (f - duty) / (1 - duty); out.append((-S / 2 + S * _smooth(u), lift * math.sin(math.pi * u) ** .8, u))
    return out


class Walker:
    KEEP = dict(bob=0., lean=0., twist=0., sway=0., fwd=0., nod=0., yaw=0., jaw=0., shut=False, tail=0., tlift=0., air=0., squash=0., feet=((0, 0, 0), (0, 0, 0)), arms=((0., 12., 0.), (0., 12., 0.)))      # an arm: how far forward it is swung (degrees), how far the elbow is bent, how far it is lifted out to its side
    @staticmethod
    def pose(o, anim, i, n):
        t = i / n; g = o.get; p = dict(Walker.KEEP); s = lambda k=1, a=0.: math.sin(TAU * (t * k + a)); c = lambda k=1, a=0.: math.cos(TAU * (t * k + a)); p.update(t=t, anim=anim); eb = g('elbow', 14.); out = g('out', 6.); hang = g('hangs', 0.)
        p['arms'] = ((hang, eb, out), (hang, eb, out))
        if anim == 'idle': p.update(bob=-.45 * (.5 - .5 * c()), nod=2. * s(), tail=s(), arms=((hang + 3. * s(1, .1), eb, out + 1.5 * s()), (hang + 3. * s(1, .2), eb, out + 1.5 * s())), jaw=0.)
        elif anim in ('walk', 'run'):
            r = anim == 'run'; f = two(t, g('stride', 7.) * (1.5 if r else 1.), g('lift', 2.2) * (1.5 if r else 1.), .42 if r else .60); a = g('swing', 26.) * (1.5 if r else 1.)
            p.update(feet=f, bob=g('bounce', .8) * -c(2, .02) * (1.6 if r else 1.), lean=g('wlean', 4.) * (2.4 if r else 1.), twist=9. * c(1, .0) * g('turns', 1.), sway=.8 * s(1, .05) * g('sways', 1.), nod=-2. * c(2), tail=s(1, .1), arms=((hang - a * c(1, -.02), eb + (38. if r else 8.) + 8. * c(1), out), (hang + a * c(1, -.02), eb + (38. if r else 8.) - 8. * c(1), out)))
        elif anim == 'back': k = _smooth((i + 1) / n); p.update(lean=-9. * k, twist=-26. * k, fwd=-1.8 * k, bob=.4 * k, nod=6. * k, jaw=.4 * k, tail=.6 * k, arms=((hang - 40. * k + g('raise', 150.) * -k * .0 + 175. * k * g('over', 1.) - 60. * k * (1 - g('over', 1.)), eb + 62. * k, out + 24. * k), (hang + 34. * k, eb + 30. * k, out + 8. * k)), feet=((-2.2 * k, 0, 0), (1.6 * k, 0, 0)))
        elif anim == 'hit':
            q = min(3, i); k = [.7, 1., .85, .35][q]; ov = g('over', 1.); p.update(lean=17. * k, twist=24. * k, fwd=3.2 * k, bob=-1.6 * k, nod=-7. * k, jaw=[1., .8, .3, 0.][q], tail=-.6 * k, arms=(([96., 52., 40., 22.][q] * ov + 74. * k * (1 - ov), [26., 6., 10., 16.][q], out + 5. * k), (hang - 44. * k, eb + 26. * k, out + 12. * k)), feet=((3.4 * k, 0, 0), (-3.0 * k, 0, 0)))
        elif anim == 'hurt': p.update(lean=-14., fwd=-2.4, bob=-1.0, nod=16., jaw=.8, shut=True, arms=((30., 60., 34.), (24., 64., 34.)), feet=((-1.0, 0, 0), (2.2, 0, 0)))
        if 'more_pose' in o: o['more_pose'](p, anim, i, n)
        return p
    def __init__(b, o, p):
        b.o, b.p = o, p; m = b.m = Model(); g = o.get; L, T = g('leg', 9.), g('tor', 8.); crouch = g('crouch', .94); b.P = P = V(p['fwd'], L * crouch + p['bob'] + p['air'], p['sway']); lean = g('lean', 0.) + p['lean']
        b.TF = TF = Frame(P, rot(-lean, p['twist'] * .5)); b.C = C = TF.p(0, T, 0); b.CF = CF = Frame(C, rot(-lean, p['twist'])); hw, sw = g('hipw', 3.), g('shw', 4.5); b.j = {}
        for s, (dx, lf, u), (sw_, bend, out) in zip((1, -1), p['feet'], p['arms']):
            hip = TF.p(0, 0, hw * s); st = g('stand', .6); ank = V(p['fwd'] * .0 + dx + st * (1 if s < 0 else -1) + g('fx', 0.), g('ank', 1.6) + lf + p['air'] * .9, (hw + g('splay', .4)) * s + p['sway'] * .2); l1 = (L - g('ank', 1.6)) * .53; l2 = (L - g('ank', 1.6)) * .53; kn, ank = ik(hip, ank, l1, l2, (g('kbend', 1.), 0, .18 * s))
            sh = CF.p(g('shx', 0.), g('shy', -.6), sw * s); a = math.radians(sw_ - 90.); o_ = math.radians(out); d = CF.R @ V(math.cos(a) * math.cos(o_), math.sin(a) * math.cos(o_), math.sin(o_) * s); el = sh + d * g('ua', 5.); a2 = a + math.radians(bend); d2 = CF.R @ V(math.cos(a2) * math.cos(o_ * .6), math.sin(a2) * math.cos(o_ * .6), math.sin(o_ * .6) * s - g('inward', .12) * s); d2 = unit(d2); wr = el + d2 * g('fa', 5.)
            b.j[s] = dict(hip=hip, knee=kn, ankle=ank, sh=sh, el=el, wr=wr, hand=d2, toe=-math.degrees(.5 * u) if lf > .3 else 0.)
        b.HD = Frame(CF.p(*g('head_at', (1.0, g('neck', 5.), 0))), rot(g('hang', 0.) + p['nod'] - lean * g('level', .4), p['yaw'])); b.g = m.group(); o['make'](b); m.on(None)
    # ---- what most of them share
    def limbs(b, g, mat, leg=(2., 1.7, 1.5), arm=(1.7, 1.5, 1.3), k=2.0, foot=None, hand=None, footm=None, handm=None, armm=None):
        m = b.m
        for s in (1, -1):
            j = b.j[s]; m.chain(g, [j['hip'], j['knee'], j['ankle']], leg, mat, k=k, kin=.7); m.chain(g, [j['sh'], j['el'], j['wr']], arm, armm or mat, k=k, kin=.6)
            if foot: R = rot(j['toe']); m.ball(g, j['ankle'] + R @ V(foot[0] * .45, -b.o.get('ank', 1.6) + foot[1], 0), foot, footm or mat, k=.8, R=R)
            if hand: m.ball(g, j['wr'] + j['hand'] * hand * .7, hand, handm or mat, k=.6)
    def fists(b, g, r, mat, k=.8, fingers=True, claws=None):
        m = b.m
        for s in (1, -1):
            j = b.j[s]; d = j['hand']; c = j['wr'] + d * r * .7; m.ball(g, c, (r, r, r * .92), mat, k=k); w = unit(np.cross(d, V(0, 0, 1)))
            if claws: [m.limb(m.group(), c + d * r * .7 + V(0, 0, q * r * .55), c + d * r * 1.75 + V(0, 0, q * r * .7), r * .26, .2, claws) for q in (-1, 0, 1)]
    def eye(b, x, y, z, how='dot', n=(1, .1, .45), F=None, mat='iris', sees=.18, deep=2.4):
        if b.o.get('big'): return b.bigeye(x, y, z, how, F, mat)
        K = {'k': ('ink', 0), 'w': ('cloth_white', 4), 'i': (mat, 3), 'I': (mat, 4), 'j': (mat, 2)}; m = b.m; F = F or b.HD; p = b.p; f0 = m.f; m.on(F)
        A = {'dot': ['wk', 'kk'], 'tall': ['wk', 'kk', 'kk'], 'glow': ['Ii', 'ij'], 'slit': ['Ii'], 'mad': ['k.', 'wk'], 'angry': ['kk.', 'jIk'], 'one': ['k'], 'spark': ['I'], 'big': ['.kk', 'kwk', 'kkk'], 'happy': ['.k.', 'k.k'], 'round': ['wwk', 'wkk']}[how]
        for s in (1, -1):
            def art(shot, s=s): right = (shot.M @ (F.R @ V(0, 0, 1)))[0] * s > 0; left = (shot.M @ (F.R @ V(1, 0, 0)))[0] < -.3; a = ['kk'] if p['shut'] and how not in ('glow', 'slit', 'spark') else A; return [q[::-1] for q in a] if (right if how in ('mad', 'angry') else left) else a
            m.mark((x, y, z * s), art, (n[0], n[1], n[2] * s), key=K, sees=sees, deep=deep, hold=(1, 1))
        m.on(f0)
    def bigeye(b, x, y, z, how, F=None, mat='iris'):
        """The same eyes for somebody drawn twice as large: in the round, with a lid that says what he thinks."""
        m = b.m; k = b.o.get('hs', 1.) * b.o.get('eyek', 1.); F = F or b.HD; f0 = m.f; m.on(F); cold = how in ('glow', 'spark', 'slit'); wide = how in ('dot', 'tall', 'one', 'happy', 'round', 'big'); skin = b.o.get('lidm', 'skin')
        for s in (1, -1):
            c = V(x - .55 * k, y, z * s); r = (1.02 if not cold else .82) * k; g = m.group()
            if b.p['shut'] and not cold: m.limb(g, c + V(.7, .1, -.9 * k), c + V(.7, .1, .9 * k), .36, .36, 'ink'); continue
            m.ball(g, c, r, 'cloth_white' if wide else mat)
            if not cold: m.paint(g, c + unit(V(1, -.08, .18 * s)) * r * .95, r * (.62 if wide else .50), 'ink')
            if how in ('angry', 'mad', 'slit', 'glow'): m.limb(m.group(), c + V(.75 * k, .75 * k, -1.05 * k * s), c + V(.15 * k, 1.35 * k, 1.25 * k * s), .50 * k, .38 * k, skin)
            elif how == 'tall': m.limb(m.group(), c + V(.4 * k, 1.35 * k, -.7 * k * s), c + V(0, 1.35 * k, 1.1 * k * s), .36 * k, .30 * k, skin)
        m.on(f0)
    def bigmouth(b, x, y, art, F=None):
        m = b.m; k = b.o.get('hs', 1.); F = F or b.HD; f0 = m.f; m.on(F); w = max(len(q) for q in art) * .47 * k; h = (.34 + .50 * (len(art) - 1)) * k; q = m.group(); m.paint(None, (x, y, 0), (1.5 * k, h, w), 'ink'); len(art) > 1 and m.paint(None, (x, y - h * .5, 0), (1.5 * k, h * .5, w * .7), 'berry')
        n = art[0].count('w'); [m.limb(m.group(), (x - .5 * k, y + .5 * k, z), (x - .3 * k, y - (.75 + .15 * (i % 2)) * k, z), .42 * k, .14, 'cloth_white') for i, z in enumerate(np.linspace(-w * .72, w * .72, n) if n > 1 else [w * .3] * n)]; m.on(f0)
    def mouth(b, x, y, art=('kk',), F=None, mat='ink', tone=0, sees=.4):
        if b.o.get('big'): return b.bigmouth(x, y, art, F)
        f0 = b.m.f; b.m.on(F or b.HD); a = list(art); b.m.mark((x, y, 0), a, (1, 0, 0), key={'k': (mat, tone), 'w': ('cloth_white', 4), 'r': ('berry', 2), 'I': ('iris', 4), 'i': ('iris', 3)}, sees=sees, deep=2.4); b.m.on(f0)


# ==================================================================== golems
def boulder(m, g, c, r, mat, R=None, k=.5, r_=.9): m.box(g, c, V(r) * .92 if not np.isscalar(r) else (r * .92,) * 3, mat, k=k, R=R, r=r_)
def sandstone_golem(b):
    m, g = b.m, b.g; T = b.TF; m.on(T); R0 = rot(-6); boulder(m, g, (0, 1.4, 0), (4.4, 3.4, 5.0), 'hide', k=0); boulder(m, g, (.6, 7.0, 0), (5.6, 4.6, 7.6), 'hide', R0, 1.6, 1.8); boulder(m, g, (-1.2, 10.4, 0), (4.6, 3.6, 6.4), 'hide', rot(8), 1.6, 1.6); m.on(None)
    for s in (1, -1):
        j = b.j[s]; aim = lambda a, c: rot(math.degrees(math.atan2((c - a)[1], (c - a)[0])) - 90, 0, 0); q = m.group(); boulder(m, q, lerp(j['sh'], j['el'], .30), (3.6, 4.2, 3.6), 'hide', aim(j['el'], j['sh']), 0, 1.4); boulder(m, q, lerp(j['el'], j['wr'], .55), (3.9, 4.4, 3.9), 'hide', aim(j['wr'], j['el']), .4, 1.4); boulder(m, q, j['wr'] + j['hand'] * 2.6, (4.4, 3.6, 4.4), 'hide', aim(j['wr'], j['el']), .4, 1.5)
        q = m.group(); boulder(m, q, lerp(j['hip'], j['knee'], .5), (3.1, 3.4, 3.1), 'hide', None, 0, 1.2); boulder(m, q, lerp(j['knee'], j['ankle'], .6), (3.3, 3.2, 3.3), 'hide', None, .4, 1.2); boulder(m, q, j['ankle'] + V(.9, -.2, 0), (4.3, 1.9, 3.5), 'hide', None, .4, .9)
    m.on(b.HD); h = m.group(); boulder(m, h, (0, 0, 0), (3.6, 3.5, 3.7), 'hide', None, 0, 1.2); boulder(m, h, (2.6, 1.4, 0), (1.6, 1.0, 3.5), 'hide', None, .4, .6); m.on(None); b.eye(3.7, -.2, 1.6, 'glow')
def stone_sentinel(b):
    m, g = b.m, b.g; m.on(b.TF); boulder(m, g, (0, 1.6, 0), (3.6, 3.0, 4.6), 'hide', k=0, r_=.7); m.cone(g, (0, 7.2, 0), 4.4, .92, 1.36, 'hide', sx=4.6, sz=5.4, k=.6, r=.5); m.paintbox(g, (0, 5.4, 0), (9, .45, 9), 'glow'); m.paintbox(g, (0, 8.8, 0), (9, .45, 9), 'glow'); m.on(None)
    for s in (1, -1): j = b.j[s]; q = m.group(); m.chain(q, [j['sh'], j['el'], j['wr']], [2.9, 2.5, 2.7], 'hide', kin=.4); boulder(m, q, j['wr'] + j['hand'] * 2.2, (3.1, 2.8, 3.1), 'hide', None, .3, .9); q = m.group(); m.chain(q, [j['hip'], j['knee'], j['ankle']], [2.7, 2.4, 2.4], 'hide', kin=.4); boulder(m, q, j['ankle'] + V(.8, -.3, 0), (3.5, 1.6, 2.9), 'hide', None, .3, .6)
    m.on(b.HD); h = m.group(); boulder(m, h, (.2, -1.2, 0), (2.9, 3.2, 3.6), 'hide', None, 0, .7); m.box(h, (.4, 2.6, 0), (3.7, 1.9, 6.2), 'hide', k=.3, r=.6); m.ball(h, (3.2, -1.4, 0), (1.0, 1.7, 1.0), 'hide', k=.4); m.on(None); b.eye(3.2, -.3, 1.9, 'glow'); b.mouth(3.2, -3.6, ('kkkk',), sees=.5)
def shardback(b, n, h, mat, at=(-2., 8.), seed=2, r=1.8, spread=1.):
    m = b.m; rng = np.random.RandomState(seed)
    for i in range(n): u = i / max(1, n - 1); a = -26 - 60 * (1 - u) * .7; z = ((-1) ** i) * (1.2 + 3.8 * rng.rand()) * spread; c = b.TF.p(at[0] - 1.4 * (1 - u), at[1] - 6.5 * (1 - u), z); d = b.TF.R @ unit(V(-math.cos(math.radians(a)) * .7, .85 + .3 * u, z * .13)); L = h * (.65 + .5 * rng.rand()); m.limb(m.group(), c, c + d * L, r, .3, mat)
def ape(b, belly=True, r=(6.0, 5.6, 7.4), k=2.4, arm=(3.4, 3.0, 3.5), leg=(3.3, 2.9, 2.7), hand=3.5):
    """A great walker: all shoulders and arms."""
    m, g = b.m, b.g; m.on(b.TF); m.ball(g, (0, 1.2, 0), (4.6, 4.0, 4.8), 'hide'); m.ball(g, (.6, 7.4, 0), r, 'hide', k=k); m.ball(g, (-1.8, 9.6, 0), (r[0] * .8, r[1] * .74, r[2] * .84), 'hide', k=k)
    if belly: m.paint(g, (4.6, 4.6, 0), (3.6, 4.4, 4.0), 'belly', only='hide')
    m.on(None); b.limbs(g, 'hide', leg, arm, k=2.4, foot=(3.6, 1.7, 2.8)); b.fists(g, hand, 'hide', k=1.0)
def ice_golem(b): m = b.m; ape(b, k=1.4); shardback(b, 9, 9.0, 'shard', spread=1.2); [m.limb(m.group(), b.j[s]['el'] + V(-1.5, .6, 1.4 * s), b.j[s]['el'] + V(-5.0, 3.6, 3.4 * s), 1.4, .3, 'shard') for s in (1, -1)]; m.on(b.HD); h = m.group(); m.ball(h, (0, 0, 0), (3.6, 3.5, 3.7), 'hide'); m.limb(h, (1.6, -1.8, 0), (3.0, -2.2, 0), 2.6, 2.0, 'hide', k=.8); [m.limb(m.group(), (-.6, 2.4, z), (-1.6, 6.6 - abs(z), z * 1.7), 1.2, .3, 'shard') for z in (-2.0, 0, 2.0)]; m.on(None); b.eye(3.4, .6, 1.6, 'glow'); b.mouth(4.6, -1.9, ('kwkw',))
def lava_golem(b):
    m, g = b.m, b.g; ape(b, belly=False); m.on(b.TF)
    for s in (1, -1): m.chain(g, [(6.0, 10.4, 1.0 * s), (6.8, 7.8, 2.8 * s), (6.4, 5.6, .8 * s), (5.2, 3.0, 2.4 * s)], [.7, .65, .7, .4], 'glow'); m.limb(g, (6.8, 7.8, 2.8 * s), (4.8, 9.6, 6.2 * s), .6, .4, 'glow')
    m.on(None); [m.limb(g, b.j[s]['el'] + V(1.8, 1.0, 1.2 * s), b.j[s]['wr'] + V(1.8, .5, 1.2 * s), .6, .5, 'glow') for s in (1, -1)]; m.on(b.HD); h = m.group(); m.ball(h, (0, 0, 0), (3.7, 3.6, 3.8), 'hide'); m.limb(h, (1.6, -1.6, 0), (3.2, -2.0 - b.p['jaw'], 0), 2.7, 2.1, 'hide', k=.8); f = m.group(); t = b.p['t']
    for i, (x, z, L) in enumerate(((1.0, 0, 5.4), (-1.0, 1.6, 6.4), (-1.0, -1.6, 6.0), (-3.2, 0, 6.6), (-3.4, 2.0, 5.0), (-3.4, -2.0, 5.2))): m.limb(f, (x, 2.4, z), (x - 2.4 + math.sin(TAU * (t + i * .3)) * .8, 2.6 + L, z * 1.2), 1.8, .3, 'flame', k=1.0)
    m.on(None); b.eye(3.6, .5, 1.6, 'glow'); b.mouth(4.9, -1.6, ('IiiI',) if b.p['jaw'] < .3 else ('IiiI', 'iiii'))
def crystal_golem(b): m = b.m; ape(b, belly=False, k=1.6); shardback(b, 10, 8.6, 'shard', spread=1.1, seed=5); m.paint(b.g, b.TF.p(6.2, 7.6, 0), (2.4, 2.6, 2.2), 'core'); m.on(b.HD); h = m.group(); m.ball(h, (0, 0, 0), (3.7, 3.4, 3.4), 'hide'); m.ball(h, (2.2, -1.2, 0), (2.4, 1.9, 2.4), 'hide', k=1.0); [m.limb(m.group(), (-1.2 - i * 1.0, 2.6 - i * .4, 0), (-3.4 - i * 1.2, 6.4 - i * 1.4, 0), 1.1, .3, 'shard') for i in range(3)]; m.on(None); b.eye(3.4, .4, 1.5, 'slit')
def bone_colossus(b):
    m, g = b.m, b.g; m.on(b.TF); m.chain(g, [(0, 0, 0), (-1.4, 3.6, 0), (-1.8, 7.6, 0), (.2, 11.0, 0)], [1.6, 1.2, 1.3, 1.4], 'hide'); m.ball(g, (0, .2, 0), (2.6, 1.7, 4.0), 'hide', k=.8)
    for i in range(4):
        y = 9.8 - i * 1.9; w = 5.4 - i * .5
        for s in (1, -1): m.chain(g, [(-1.6, y, .6 * s), (.6, y - .2, w * s), (3.8, y - 1.3, w * .66 * s), (4.4, y - 1.8, .5 * s)], [.75, .75, .7, .55], 'hide', k=.3)
    m.ball(m.group(), (.6, 7.0, 0), (1.8, 2.0, 1.8), 'glow'); m.on(None)
    for s in (1, -1):
        j = b.j[s]; q = m.group(); m.ball(q, j['sh'], (2.0, 1.8, 2.0), 'hide'); m.limb(q, j['sh'], j['el'], 1.0, .9, 'hide', k=.6); m.ball(q, j['el'], 1.5, 'hide', k=.5); m.limb(q, j['el'], j['wr'], 1.0, 1.1, 'hide', k=.5); c = j['wr'] + j['hand'] * 2.6; m.ball(q, c, (3.4, 3.1, 3.2), 'hide', k=.6); [m.shade(q, c + V(2.2, .4, z), (2.4, 2.4, .32), -1) for z in (-1.4, 0, 1.4)]; m.ball(q, j['hip'], 1.6, 'hide'); m.limb(q, j['hip'], j['knee'], 1.0, .9, 'hide', k=.5); m.ball(q, j['knee'], 1.4, 'hide', k=.4); m.limb(q, j['knee'], j['ankle'], .95, .9, 'hide', k=.4); m.ball(q, j['ankle'] + V(1.2, -.7, 0), (2.9, 1.0, 1.9), 'hide', k=.5)
    m.on(b.HD); h = m.group(); m.ball(h, (0, .6, 0), (3.0, 2.8, 2.8), 'hide'); m.limb(h, (1.4, 0, 0), (6.2, -1.6, 0), 2.1, 1.2, 'hide', k=1.0); m.limb(h, (.6, -2.0, 0), (5.0, -3.2 - b.p['jaw'] * 1.8, 0), 1.1, .8, 'hide'); [m.limb(h, (-.6, 2.6, 1.5 * s), (-2.6, 5.8, 2.6 * s), .8, .3, 'hide', k=.3) for s in (1, -1)]; [m.paint(h, (2.0, .8, 2.2 * s), (1.2, 1.1, 1.0), 'dark') for s in (1, -1)]; m.on(None); b.eye(2.8, .7, 2.0, 'spark', (.7, .1, .7))
def gourd_golem(b):
    m, g = b.m, b.g; m.on(b.TF); m.ball(g, (0, 5.0, 0), (6.4, 6.0, 7.0), 'gourd')
    for i in range(8): a = TAU * i / 8; m.shade(g, (math.cos(a) * 6.2, 5.0, math.sin(a) * 6.8), (.5, 6.0, .5), -1)
    m.on(None); b.limbs(m.group(), 'vine', (2.3, 2.1, 2.1), (1.9, 1.8, 2.0), k=0, foot=(3.4, 1.6, 2.6)); b.fists(m.group(), 2.8, 'vine'); [m.ball(m.group(), b.j[s]['sh'] + V(0, .8, .4 * s), (2.9, 1.3, 2.7), 'leaf') for s in (1, -1)]; m.on(b.HD); h = m.group(); m.ball(h, (0, .6, 0), (5.2, 4.7, 5.6), 'hide')
    for i in range(8): a = TAU * (i + .5) / 8; m.shade(h, (math.cos(a) * 5.1, .6, math.sin(a) * 5.5), (.42, 4.8, .42), -1)
    m.chain(m.group(), [(0, 4.8, 0), (-.4, 6.8, 0), (-2.0, 7.8, .4)], [1.1, .9, .5], 'vine'); m.on(None); b.eye(4.9, 1.6, 2.0, 'glow'); b.mouth(5.2, -1.2, ('I..I..I', 'IiIiIiI', '.IiIiI.'), sees=.45)
def rust_knight(b):
    m, g = b.m, b.g; m.on(b.TF); m.ball(g, (0, 1.0, 0), (3.3, 2.8, 3.9), 'dark'); m.ball(g, (.2, 6.4, 0), (4.2, 4.6, 5.2), 'hide', k=.8); m.cone(m.group(), (0, 1.2, 0), 1.8, 1.26, 1.0, 'hide', sx=3.7, sz=4.5, r=.3); m.shade(g, (4.4, 6.4, 0), (1.2, 4.2, .4), 1); m.on(None)
    for s in (1, -1): j = b.j[s]; q = m.group(); m.ball(q, j['sh'] + V(0, .7, .3 * s), (3.0, 2.4, 2.8), 'hide'); m.shade(q, j['sh'] + V(0, -.4, .3 * s), (4, .4, 4), -1); a = m.group(); m.chain(a, [j['sh'], j['el'], j['wr']], [1.7, 1.7, 1.9], 'dark'); m.limb(a, lerp(j['el'], j['wr'], .25), j['wr'], 2.0, 2.2, 'hide', k=.2); m.ball(a, j['wr'] + j['hand'] * 1.2, 1.9, 'hide', k=.3); m.chain(a, [j['hip'], j['knee'], j['ankle']], [2.1, 1.9, 1.9], 'dark'); m.limb(a, lerp(j['knee'], j['ankle'], .1), j['ankle'], 2.2, 2.2, 'hide', k=.2); m.ball(a, j['knee'] + V(.8, .2, 0), 1.6, 'hide', k=.2); m.ball(a, j['ankle'] + V(1.1, -.6, 0), (2.9, 1.2, 1.9), 'hide', k=.4)
    m.on(b.HD); h = m.group(); m.ball(h, (0, 0, 0), (3.7, 4.0, 3.6), 'hide'); m.ball(h, (1.0, -2.0, 0), (3.0, 2.2, 3.0), 'hide', k=.6); m.paintbox(h, (3.6, .5, 0), (1.8, .62, 2.6), 'dark'); m.shade(h, (3.6, -1.6, 0), (1.4, 2.4, .35), -2); f = m.group(); sw = b.p['tail'] * .8; m.chain(f, [(.6, 3.8, 0), (-1.4, 6.0, 0), (-5.0, 5.8 + sw * .4, 0), (-7.8, 2.4 + sw, 0), (-8.6, -1.4 + sw, 0)], [1.0, 1.7, 1.9, 1.6, .5], 'plume', kin=1.0); m.on(None); b.eye(3.5, .5, 1.3, 'spark', (1, 0, .3))
    j = b.j[1]; d = unit(V(.25, 1.0, .1) if b.p['anim'] not in ('back', 'hit') else j['hand'] + V(.2, .5, 0)); d = b.o.get('axe', lambda q: q)(d); h0 = j['wr'] + j['hand'] * 1.2; q = m.group(); m.limb(q, h0 - d * 6.5, h0 + d * 9.5, .75, .75, 'wood'); e = h0 + d * 7.6; w = unit(np.cross(V(0, 0, 1), d)); bl = m.group(); [m.limb(bl, e - w * .2, e - w * 3.8 * k_ + d * 2.0 * a_, 1.0, 1.0, 'blade', k=1.4) for k_ in (1, -.7) for a_ in (-1, 0, 1)]


# ==================================================================== small folk of the wild
def cap(m, g, c, r, h, mat, spots=None, point=0., R=None, under='gill', seed=1):
    """A mushroom's cap: a dome, hollow below."""
    R = np.eye(3) if R is None else R; m.ball(g, c, (r, h, r), mat, R=R); m.cutbox(g, c - R @ V(0, h * 1.02, 0), (r * 2, h * .92, r * 2), under, R=R)
    if point: m.limb(g, c + R @ V(0, h * .4, 0), c + R @ V(-point * .18, h + point, 0), r * .52, .8, mat, k=2.4)
    if spots:
        rng = np.random.RandomState(seed)
        for i in range(12): a = TAU * i / 12 + rng.rand() * .4; u = .35 + .5 * ((i * 5) % 7) / 7; m.paint(g, c + R @ V(math.cos(a) * r * u, h * math.sqrt(max(0, 1 - u * u)), math.sin(a) * r * u), (.95 + .5 * rng.rand(),) * 3, spots, only=mat)
def capling(b):
    m, g = b.m, b.g; m.on(b.TF); m.ball(g, (0, 3.4, 0), (3.9, 4.2, 4.1), 'hide'); m.on(None); b.limbs(g, 'hide', (1.7, 1.5, 1.4), (1.2, 1.1, 1.1), k=1.4, foot=(2.0, 1.1, 1.5), hand=1.35); q = m.group(); cap(m, q, b.HD.p(-.2, -.6, 0), 7.2, 5.4, 'cap', 'spot', R=b.HD.R @ rot(4)); F = Frame(b.TF.p(0, 3.6, 0), b.TF.R); b.eye(3.6, 1.2, 1.7, 'tall', F=F); b.mouth(3.9, -.6, ('k.k', '.k.'), F=F); [m.mark(F.p(3.2, -.2, 2.8 * s), ['r'], F.d(1, 0, .6 * s), key={'r': ('cloth_pink', 3)}, sees=.4, deep=2) for s in (1, -1)]
def elder_morel(b):
    m, g = b.m, b.g; t = b.p['t']; m.on(b.TF); m.ball(g, (0, 3.2, 0), (4.2, 5.0, 4.4), 'hide'); m.on(None); q = m.group(); cap(m, q, b.HD.p(-.4, .2, 0), 7.0, 5.2, 'cap', 'spot', point=7.0, R=b.HD.R @ rot(6)); sw = b.p['arms'][0][0]
    for i in range(7):                                               # it goes on roots, and reaches with them
        a = TAU * (i + .5) / 7; w = math.sin(TAU * (t * (2 if b.p['anim'] in ('walk', 'run') else 1) + i * .29)); r = 6.8 + w * 1.0; A = b.TF.p(math.cos(a) * 2.4, .4, math.sin(a) * 2.6); e = V(b.p['fwd'] * .4 + math.cos(a) * r, .9 + max(0., w) * 1.0 * (b.p['anim'] in ('walk', 'run')), math.sin(a) * r); m.chain(g, [A, lerp(A, e, .55) + V(0, .8, 0), e, e + V(math.cos(a) * 1.6, .7, math.sin(a) * 1.6)], [1.7, 1.2, .8, .35], 'hide', k=1.0)
    for s in (1, -1): j = b.j[s]; m.chain(g, [j['sh'], j['el'], j['wr'], j['wr'] + j['hand'] * 3.0 + V(.6, .8, 0)], [1.4, 1.1, .8, .3], 'hide', k=1.2, kin=.8)
    F = Frame(b.TF.p(0, 4.6, 0), b.TF.R); b.eye(3.9, .6, 1.7, 'mad', F=F)
def bark_stumpkin(b):
    m, g = b.m, b.g; m.on(b.TF); m.cone(g, (0, 4.6, 0), 5.0, 1.06, .96, 'hide', sx=5.0, sz=5.4, r=.6); [m.ball(g, (math.cos(a) * 4.6, 0, math.sin(a) * 5.0), (1.7, 1.9, 1.7), 'hide', k=1.4) for a in np.linspace(0, TAU, 7)[:-1]]; m.paintbox(g, (0, 10.1, 0), (9, .7, 9), 'wood'); [m.shade(g, (math.cos(a) * 5.2, 4.0, math.sin(a) * 5.6), (.42, 3.6, .42), -1) for a in np.linspace(.35, TAU + .35, 10)[:-1]]
    q = m.group(); [m.ball(q, (-1.2 + i * 1.6, 9.7, (-1) ** i * 1.2), (2.4, 1.1, 2.4), 'leaf', k=1.0) for i in range(3)]; m.limb(q, (1.6, 9.8, 3.0), (3.6, 7.4, 4.8), 1.2, .5, 'leaf', k=.8); m.on(None); b.limbs(g, 'hide', (2.3, 2.1, 2.2), (1.4, 1.1, .9), k=1.0, foot=(3.0, 1.5, 2.4))
    for s in (1, -1): j = b.j[s]; [m.chain(g, [j['wr'], j['wr'] + d_ * 1.9, j['wr'] + d_ * 3.6 + V(0, .6, 0)], [.8, .6, .25], 'hide', k=.3) for d_ in (unit(j['hand'] + V(.5, .3, .5 * s)), unit(j['hand'] + V(-.3, .7, 0)), unit(j['hand'] + V(.5, -.5, -.3 * s)))]; m.chain(m.group(), [b.TF.p(-1.6, 9.0, 2.6 * s), b.TF.p(-2.6, 12.8, 4.2 * s), b.TF.p(-2.0, 15.6, 4.8 * s)], [.95, .75, .3], 'hide'); m.limb(m.group(), b.TF.p(-2.5, 12.4, 4.1 * s), b.TF.p(-4.6, 14.2, 5.4 * s), .6, .25, 'hide')
    F = Frame(b.TF.p(0, 6.0, 0), b.TF.R); b.eye(5.2, .8, 2.0, 'mad', F=F); b.mouth(5.4, -1.6, ('kkkk',), F=F)
def prickle_walker(b):
    m, g = b.m, b.g; m.on(b.TF); m.chain(g, [(0, .6, 0), (0, 5.0, 0), (.2, 11.4, 0)], [4.2, 4.7, 4.3], 'hide', kin=2.0); n = 9
    for i in range(n): a = TAU * i / n; m.shade(g, (math.cos(a) * 4.7, 5.6, math.sin(a) * 4.7), (.42, 9.0, .42), -1)
    rng = np.random.RandomState(3)
    for i in range(26): a = TAU * (i % n + .5) / n; y = .5 + (i * 3.7) % 13.0; r = 4.5 if y < 12 else 3.6; d = V(math.cos(a), .12, math.sin(a)); c = V(d[0] * r, y, d[2] * r); m.limb(m.group(), c, c + d * 1.7, .42, .2, 'spine')
    f = m.group(); [m.limb(f, (0, 14.8, 0), (math.cos(a) * 2.2, 18.0, math.sin(a) * 2.2), 1.2, .7, 'bloom', k=.4) for a in np.linspace(0, TAU, 6)[:-1]]; m.ball(f, (0, 16.4, 0), 1.0, 'heart', k=.2); m.on(None); b.limbs(g, 'hide', (2.2, 2.0, 1.9), (1.9, 1.8, 1.9), k=1.6, foot=(2.9, 1.5, 2.1)); [m.ball(g, b.j[s]['wr'] + b.j[s]['hand'] * .8, 2.0, 'hide', k=.6) for s in (1, -1)]; F = Frame(b.TF.p(0, 9.4, 0), b.TF.R); b.eye(4.4, .8, 1.8, 'tall', F=F); b.mouth(4.7, -1.4, ('kk', 'rr') if b.p['jaw'] > .3 else ('kk',), F=F)
def bloom_shambler(b):
    m, g = b.m, b.g; m.on(b.TF); m.chain(g, [(0, 0, 0), (.2, 5.0, 0), (.4, 10.0, 0)], [2.7, 2.4, 1.9], 'hide', kin=1.0); [m.shade(g, (0, 1.6 + i * 2.8, 0), (4, .4, 4), -1, R=rot(18 * (-1) ** i)) for i in range(3)]; m.on(None); b.limbs(g, 'hide', (2.0, 1.9, 1.9), (1.4, 1.3, 1.2), k=1.2, foot=(3.2, 1.4, 2.4))
    for s in (1, -1):
        j = b.j[s]; q = m.group(); d = j['hand']; w = unit(np.cross(d, V(0, 0, 1))); c = j['wr']
        for a, l in ((-.55, 5.2), (0., 6.6), (.55, 5.2)): u = unit(d + w * a); m.chain(q, [c, c + u * l * .55, c + u * l], [1.1, 1.5, .3], 'leaf', k=.5, kin=.4)
        [m.limb(m.group(), b.j[s]['ankle'] + V(1.6, -1.0, 0), b.j[s]['ankle'] + V(4.6 - abs(z) * .5, -1.2, z * 1.7), .6, .25, 'hide') for z in (-1, 0, 1)]
    m.on(b.HD); f = m.group()
    for i in range(10): a = TAU * i / 10; m.ball(f, (.1, math.cos(a) * 3.7, math.sin(a) * 3.7), (.8, 2.1, 1.35), 'bloom', k=.15, R=rot(0, 0, 0) @ rx(a))
    m.ball(m.group(), (.7, 0, 0), (1.4, 2.9, 2.9), 'heart'); m.on(None); b.eye(2.1, .4, 1.2, 'dot', (1, 0, .1), sees=.35); b.mouth(2.1, -1.3, ('kk',))
def scarecrow(b):
    m, g = b.m, b.g; m.on(b.TF); m.ball(g, (0, 1.0, 0), (2.7, 2.2, 3.4), 'coat'); m.ball(g, (0, 6.0, 0), (3.1, 4.2, 4.2), 'coat', k=2.0); rng = np.random.RandomState(4); [m.limb(g, (math.cos(a) * 2.4, 1.4, math.sin(a) * 3.0), (math.cos(a) * 4.4 - 1.0, -4.2 + rng.rand() * 2.0, math.sin(a) * 5.0), 1.6, .4, 'coat', k=1.2) for a in np.linspace(.8, TAU - .8, 9)]; m.box(m.group(), (2.9, 4.4, 1.6), (.4, 1.1, 1.1), 'patch', R=rot(0, 20, 12), r=.1); r_ = m.group(); [m.limb(r_, (math.cos(a) * 1.4, 9.4, math.sin(a) * 1.8), (math.cos(a) * 4.0, 8.0 + rng.rand(), math.sin(a) * 4.4), .7, .25, 'straw', k=.3) for a in np.linspace(0, TAU, 12)[:-1]]; m.on(None)
    for s in (1, -1): j = b.j[s]; m.chain(g, [j['sh'], j['el'], j['wr']], [1.8, 1.7, 2.0], 'coat', k=1.6, kin=.6); q = m.group(); d = j['hand']; [m.limb(q, j['wr'], j['wr'] + unit(d + V(rng.rand() - .5, rng.rand() - .5, rng.rand() - .5) * 1.2) * 3.8, .6, .22, 'straw') for _ in range(6)]; l = m.group(); m.chain(l, [j['hip'], j['knee'], j['ankle']], [1.6, 1.4, 1.2], 'legs'); m.ball(l, j['ankle'] + V(1.0, -.6, 0), (2.4, 1.0, 1.4), 'boot', k=.4)
    m.on(b.HD); h = m.group(); m.ball(h, (0, 0, 0), (3.2, 3.4, 3.2), 'sack'); q = m.group(); m.cone(q, (-.2, 2.0, 0), .35, 1.0, 1.0, 'hat', sx=6.0, sz=6.0, R=rot(6), r=.35); m.chain(q, [(-.3, 2.4, 0), (-1.2, 6.0, 0), (-3.8, 8.4, 0)], [3.0, 1.8, .5], 'hat', k=.8, kin=1.0); m.cone(m.group(), (-.5, 3.3, 0), .5, 1.0, .92, 'band', sx=3.1, sz=3.1, R=rot(8), r=.1); m.on(None); b.eye(2.9, .3, 1.4, 'glow'); b.mouth(3.2, -1.6, ('k.k.k', '.k.k.'))
def cinder_imp(b):
    m, g = b.m, b.g; m.on(b.TF); m.ball(g, (0, .8, 0), (2.6, 2.4, 2.9), 'hide'); m.ball(g, (.2, 4.0, 0), (2.8, 3.0, 3.2), 'hide', k=1.6); m.paint(g, (2.2, 2.6, 0), (1.8, 3.2, 2.2), 'belly', only='hide'); w = 18. * math.sin(TAU * b.p['t'] * 2) + (30. if b.p['anim'] == 'back' else 0)
    for s in (1, -1): q = m.group(); A = V(-2.0, 5.0, 1.2 * s); B = A + rot(w * .5) @ V(-3.2, 4.6, 2.6 * s); F_ = [B + rot(w * .6) @ V(q_) for q_ in ((-1.6, 3.8, 2.4 * s), (-5.4, 1.4, 2.6 * s), (-5.4, -2.6, 1.8 * s))]; m.chain(q, [A, B], [.9, .7], 'wing'); [m.limb(q, B, f, .6, .25, 'wing') for f in F_]; [m.limb(q, lerp(B, F_[i], u), lerp(B, F_[i + 1], u * .9), .5, .5, 'wing2', k=.8) for i in range(2) for u in np.linspace(.2, .9, 4)]
    m.on(None); b.limbs(g, 'hide', (1.6, 1.4, 1.2), (1.25, 1.1, 1.0), k=1.2, foot=(2.1, 1.0, 1.4), hand=1.3); P = [b.TF.p(-2.0, .4, 0), b.TF.p(-5.0, -.6, .6 * b.p['tail']), b.TF.p(-7.6, 1.8, 1.0 * b.p['tail']), b.TF.p(-7.4, 5.0, 1.2 * b.p['tail'])]; m.chain(g, P, [1.0, .75, .6, .5], 'hide', k=.8, kin=.6); q = m.group(); m.ball(q, P[-1] + V(0, 1.0, 0), (1.4, 1.5, 1.2), 'flame'); m.limb(q, P[-1] + V(0, 1.4, 0), P[-1] + V(-.4, 4.4, 0), 1.1, .25, 'flame', k=.6)
    m.on(b.HD); h = b.g; m.ball(h, (0, 0, 0), (4.3, 3.9, 4.5), 'hide', k=.6); m.ball(h, (1.6, -1.6, 0), (3.2, 2.2, 3.4), 'hide', k=1.2); [m.limb(h, (-.6, .6, 3.8 * s), (-1.8, 2.2, 7.0 * s), 1.4, .25, 'hide', k=.8) for s in (1, -1)]; [m.chain(m.group(), [(.8, 3.0, 1.9 * s), (1.2, 5.4, 2.6 * s), (.2, 7.2, 2.9 * s)], [1.1, .8, .25], 'horn') for s in (1, -1)]; m.on(None); b.eye(4.0, .6, 1.9, 'angry'); b.mouth(4.5, -1.5, ('kwwk',) if b.p['jaw'] < .3 else ('kwwk', 'krrk'))
def acorn_squirrel(b):
    m, g = b.m, b.g; p = b.p; m.on(b.TF); m.ball(g, (0, 1.6, 0), (3.5, 3.4, 3.4), 'hide'); m.ball(g, (.6, 5.6, 0), (2.7, 3.0, 2.8), 'hide', k=2.0); m.paint(g, (2.6, 3.6, 0), (1.8, 4.2, 2.1), 'belly', only='hide'); s_ = p['tail'] * .7; q = m.group(); m.chain(q, [(-2.4, .6, 0), (-6.0, 1.6, s_ * .4), (-7.8, 6.0, s_ * .7), (-6.4, 10.6, s_), (-3.4, 12.2, s_), (-2.4, 9.8, s_)], [1.5, 2.8, 3.4, 3.3, 2.5, 1.2], 'hide', kin=1.8); m.on(None); b.limbs(g, 'hide', (2.1, 1.6, 1.1), (1.2, 1.0, .9), k=1.4, foot=(2.6, .9, 1.2), hand=1.0, footm='dark')
    m.on(b.HD); m.ball(g, (0, 0, 0), (3.3, 3.0, 3.0), 'hide', k=1.0); m.ball(g, (2.6, -.9, 0), (1.9, 1.5, 1.8), 'hide', k=.8); m.paint(g, (3.6, -1.8, 0), (2.0, 1.3, 2.0), 'belly'); m.ball(m.group(), (4.4, -.4, 0), (.6, .5, .7), 'nose'); [m.limb(g, (-.8, 2.2, 1.7 * s), (-1.4, 5.8, 2.3 * s), 1.2, .3, 'hide', k=.6) for s in (1, -1)]; m.on(None); b.eye(2.4, .7, 2.3, 'tall', (.6, .1, .8))
    if p['anim'] in ('idle', 'back', 'hit'): c = (b.j[1]['wr'] + b.j[-1]['wr']) / 2 + V(1.0, .8, 0) if p['anim'] == 'idle' else b.j[1]['wr'] + b.j[1]['hand'] * 1.8; q = m.group(); m.ball(q, c, (1.7, 1.9, 1.7), 'nut'); m.ball(q, c + V(0, 1.2, 0), (1.9, 1.0, 1.9), 'nutcap', k=.1); m.limb(q, c + V(0, 1.8, 0), c + V(0, 3.0, 0), .4, .35, 'nutcap')
def prairie_pup(b):
    m, g = b.m, b.g; p = b.p; m.on(b.TF); m.ball(g, (0, 1.8, 0), (3.8, 3.6, 3.8), 'hide'); m.ball(g, (.2, 6.0, 0), (3.1, 3.6, 3.2), 'hide', k=2.4); m.paint(g, (2.8, 3.8, 0), (1.9, 5.0, 2.4), 'belly', only='hide'); m.chain(g, [(-3.0, -.4, 0), (-6.0, -.8, .5 * p['tail']), (-8.0, .4, .8 * p['tail'])], [1.2, 1.0, .9], 'hide', k=1.0); m.paint(g, (-8.0, .4, .8 * p['tail']), (1.8, 1.6, 1.6), 'dark'); m.on(None); b.limbs(g, 'hide', (2.0, 1.6, 1.2), (1.2, 1.0, .9), k=1.4, foot=(2.3, .9, 1.3), hand=1.0, handm='dark')
    m.on(b.HD); m.ball(g, (0, 0, 0), (3.3, 3.0, 3.1), 'hide', k=1.6); m.ball(g, (2.6, -.8, 0), (1.9, 1.6, 2.0), 'belly', k=.8); m.ball(m.group(), (4.4, -.2, 0), (.7, .6, .8), 'nose'); [m.ball(g, (-.9, 2.0, 2.5 * s), (.7, .9, .8), 'hide', k=.4) for s in (1, -1)]; m.on(None); b.eye(2.4, .8, 2.3, 'tall', (.6, .1, .8))
def mycelid(b):
    m, g = b.m, b.g; m.on(b.TF); m.chain(g, [(0, 0, 0), (.2, 5.0, 0), (.4, 10.0, 0), (.8, 14.5, 0)], [2.3, 1.9, 2.1, 2.0], 'hide', kin=1.2); m.on(None); b.limbs(g, 'hide', (1.6, 1.3, 1.1), (1.2, 1.0, .9), k=1.4, foot=(2.8, 1.0, 1.4)); [m.chain(m.group(), [b.j[s]['wr'], b.j[s]['wr'] + b.j[s]['hand'] * 1.8 + V(0, 0, z * .9), b.j[s]['wr'] + b.j[s]['hand'] * 3.8 + V(.4, .2, z * 1.6)], [.65, .5, .2], 'hide') for s in (1, -1) for z in (-1, 0, 1)]; q = m.group(); cap(m, q, b.HD.p(0, 1.0, 0), 6.4, 4.6, 'cap', None, R=b.HD.R @ rot(8)); m.shade(q, b.HD.p(-1.5, 4.6, -1.5), (2.4, 1.6, 2.2), 1); F = Frame(b.TF.p(.8, 13.0, 0), b.TF.R); b.eye(1.9, .4, 1.1, 'glow', F=F)


# ==================================================================== raptors: the body level, the tail held out behind
def raptor(b, stripes=None, r=(7.0, 4.2, 3.7), head=1.0):
    m, g, p = b.m, b.g, b.p; F = b.TF; m.on(F); m.ball(g, (0, .6, 0), (4.4, 4.4, 3.7), 'hide'); m.ball(g, (4.6, 1.4, 0), (4.9, 3.9, 3.3), 'hide', k=2.4); sw, up = p['tail'] * 1.4, p['tlift'] * .05; T = [(-2.6, 1.0, 0), (-7.0, .6 + up, .3 * sw), (-11.4, .8 + up * 2, .8 * sw), (-15.6, 2.2 + up * 3, 1.4 * sw)]; m.chain(g, T, [3.4, 2.3, 1.4, .5], 'hide', k=2.0, kin=1.4); m.paintlimb(g, (8.6, -1.4, 0), (-3.0, -3.2, 0), 2.4, 2.6, 'belly', only='hide'); m.paintlimb(g, (-3.0, -2.2, 0), (-12, -.6, .6 * sw), 1.7, .9, 'belly', only='hide')
    m.on(None); b.T3 = [F.p(*q) for q in T]
    for s in (1, -1):
        j = b.j[s]; hip = F.p(-.2, .2, 2.6 * s); an = j['ankle']; hk = an + V(-2.6, 4.0, 0); kn = lerp(hip, hk, .46) + V(3.2, .2, .4 * s); m.limb(g, hip, kn, 3.1, 1.9, 'hide', k=2.2); m.limb(g, kn, hk, 1.8, 1.1, 'hide', k=.9); m.limb(g, hk, an + V(0, -.4, 0), 1.0, 1.0, 'hide', k=.6); m.ball(g, an + V(1.3, -.8, 0), (2.5, .9, 1.5), 'hide', k=.6); [m.limb(m.group(), an + V(3.0, -.9, z * .9), an + V(4.5, -1.2, z * 1.2), .5, .2, 'claw') for z in (-1, 0, 1)]
        A = F.p(7.0, .2, 2.4 * s); sw_ = math.radians(j_ang(p, s) - 60); B = A + V(math.cos(sw_) * 2.6, math.sin(sw_) * 2.6, .5 * s); C = B + V(2.4, .4 - p['jaw'], .1 * s); m.chain(g, [A, B, C], [1.15, .85, .75], 'hide', k=1.0, kin=.4); [m.limb(m.group(), C, C + V(1.4, -.8, z * .7), .4, .15, 'claw') for z in (-1, 0, 1)]
    a = math.radians(b.o.get('nang', 50.) + p['nod'] * 1.2); N0 = F.p(7.4, 2.8, 0); N1 = N0 + V(math.cos(a), math.sin(a), 0) * b.o.get('nlen', 5.0); m.limb(g, N0, N1, 3.0, 2.3, 'hide', k=2.2); m.paintlimb(g, N0 + V(2.2, -1.6, 0), N1 + V(1.8, -1.6, 0), 1.6, 1.4, 'belly', only='hide'); H = b.HF = Frame(N1, rot(-8. + p['nod'], p['yaw'])); m.on(H); k = head; jw = p['jaw']
    m.ball(g, (.6, .8, 0), (3.2 * k, 2.8 * k, 2.6 * k), 'skull' if b.o.get('skull') else 'hide', k=1.6); mt = 'skull' if b.o.get('skull') else 'hide'; m.limb(g, (1.6 * k, .6, 0), (7.2 * k, -.2, 0), 2.2 * k, 1.3 * k, mt, k=1.2); m.limb(g, (1.2 * k, -1.2, 0), (6.2 * k, -1.8 - jw * 2.8, 0), 1.3 * k, .8 * k, mt, k=.8)
    if jw > .25: m.cut(g, (5.0 * k, -1.1 - jw * 1.0, 0), (3.2 * k, .5 + .7 * jw, 2.0 * k), 'maw'); [m.limb(m.group(), (x * k, -.7, z * s), (x * k + .1, -1.9, z * s), .4, .15, 'fang') for x, z in ((4.4, 1.3), (5.8, 1.1), (7.0, .8)) for s in (1, -1)]
    m.on(None)
def j_ang(p, s): return p['arms'][0 if s > 0 else 1][0] * .5 + (20 if p['anim'] == 'idle' else 0)
def fern_raptor(b):
    m = b.m; raptor(b); m.on(None); P = [b.HF.p(-1.6, 3.4, 0), b.TF.p(6.5, 5.0, 0), b.TF.p(1.5, 5.0, 0), b.TF.p(-3.0, 4.0, 0), b.T3[2] + V(0, 1.2, 0)]; ridge(b, P, 12, lambda u: 2.8 - 1.2 * u, 1.6, 'spike', r=1.0, k=.3); [m.limb(b.g, b.HF.p(-1.0, 2.2, 1.6 * s), b.HF.p(-4.6, 4.4, 2.6 * s), 1.1, .3, 'spike', k=.4) for s in (1, -1)]
    for i in range(8): x = 7.4 - i * 2.3; [m.paintlimb(b.g, b.TF.p(x, 5.0, 1.0 * s), b.TF.p(x - 1.4, .6, 5 * s), .62, .5, 'stripe', only='hide') for s in (1, -1)]
    b.eye(3.0, 1.8, 2.2, 'angry', (.5, .2, .9), F=b.HF)
def rib_stalker(b):
    m = b.m; raptor(b, head=1.08); m.on(b.TF)
    for i in range(6): x = 7.6 - i * 2.0; [m.chain(b.g, [(x, 5.0 - .16 * i, .4 * s), (x + .2, 3.4, 3.2 * s), (x + .8, .4, 3.6 * s)], [.7, .7, .4], 'bone', k=.2) for s in (1, -1)]
    m.on(b.HF); m.ball(m.group(), (.8, 1.8, 0), (3.1, 2.5, 2.8), 'bone'); m.limb(b.g, (2.4, 1.6, 0), (6.6, 1.2, 0), 1.7, 1.0, 'bone', k=.4); [m.limb(m.group(), (-1.0, 3.2, 1.5 * s), (-4.6, 5.0, 2.4 * s), .95, .3, 'bone') for s in (1, -1)]; [m.paint(None, (2.8, 1.9, 2.4 * s), (1.2, 1.0, 1.0), 'dark', only='bone') for s in (1, -1)]; m.on(None); b.eye(3.6, 1.9, 2.1, 'spark', (.5, .2, .9), F=b.HF)
def gargoyle(b):
    """Crouched, its wings half open: it goes on its feet and its knuckles, and leaps."""
    m, g, p = b.m, b.g, b.p; m.on(b.TF); m.ball(g, (0, 1.0, 0), (4.0, 3.6, 4.0), 'hide'); m.ball(g, (2.6, 5.6, 0), (4.4, 4.6, 4.8), 'hide', k=2.4); [m.shade(g, (6.2, 6.2 - i * 1.7, 0), (1.6, .35, 2.4), -1) for i in range(3)]; w = 14. * math.sin(TAU * p['t']) + (34. if p['anim'] == 'back' else (-20. if p['anim'] == 'hit' else 0))
    for s in (1, -1):
        A = V(-.4, 8.6, 1.8 * s); B = A + rot(w * .5) @ V(-4.4, 6.0, 4.4 * s); F_ = [B + rot(w * .7) @ V(q) for q in ((-1.0, 5.0, 3.0 * s), (-6.4, 3.0, 4.2 * s), (-8.4, -2.4, 3.6 * s), (-6.0, -7.2, 2.0 * s))]; q = m.group(); m.chain(q, [A, B], [1.4, 1.0], 'hide'); [m.limb(q, B, f, .85, .3, 'hide') for f in F_]; v = m.group(); [m.limb(v, lerp(B, F_[i], u), lerp(B, F_[i + 1], u * .92), .6, .6, 'wing', k=1.0) for i in range(3) for u in np.linspace(.12, .92, 5)]
    m.chain(g, [(-3.0, .4, 0), (-7.0, .2, .5 * p['tail']), (-10.4, 2.8, p['tail']), (-11.0, 6.0, 1.3 * p['tail'])], [1.6, 1.2, .9, .4], 'hide', k=1.2, kin=.8); m.on(None); b.limbs(g, 'hide', (2.7, 2.1, 1.7), (2.1, 1.8, 1.7), k=1.8, foot=(2.9, 1.2, 2.0)); b.fists(g, 1.9, 'hide', claws='claw'); [m.limb(m.group(), b.j[s]['ankle'] + V(2.4, -1.0, z * 1.0), b.j[s]['ankle'] + V(4.4, -1.3, z * 1.3), .55, .2, 'claw') for s in (1, -1) for z in (-1, 0, 1)]
    m.on(b.HD); j = p['jaw']; m.ball(g, (0, 0, 0), (3.4, 3.1, 3.3), 'hide', k=1.6); m.limb(g, (1.6, -.4, 0), (4.8, -1.0, 0), 2.3, 1.8, 'hide', k=1.0); m.limb(g, (1.2, -2.0, 0), (4.2, -2.6 - j * 1.8, 0), 1.6, 1.2, 'hide', k=.8); m.limb(g, (2.0, 1.6, 0), (3.6, 1.2, 0), 1.4, 1.0, 'hide', k=.6); j > .3 and m.cut(g, (4.4, -2.0 - j * .6, 0), (2.2, .5 + .5 * j, 2.0), 'maw'); [m.chain(m.group(), [(-.4, 2.2, 2.0 * s), (-2.2, 4.8, 3.0 * s), (-1.6, 7.4, 3.2 * s)], [1.3, 1.0, .3], 'horn') for s in (1, -1)]; [m.limb(g, (-.8, .4, 2.8 * s), (-3.0, 1.0, 5.2 * s), 1.1, .25, 'hide', k=.5) for s in (1, -1)]; m.on(None); b.eye(3.4, .6, 1.9, 'glow')


def hops(p, anim, i, n):
    """Goes in small leaps, both feet together."""
    if anim in ('walk', 'run'): t = i / n; up = max(0., math.sin(math.pi * min(1, t / .6))) if t < .6 else 0.; k = 1.4 if anim == 'run' else 1.; land = math.sin(math.pi * (t - .6) / .4) if t >= .6 else 0.; p.update(air=up * 3.2 * k, bob=-1.2 * land, lean=10. * up - 3 * land, feet=((2.4 * (up if t > .3 else -up) * k, 0, .5 * (up > .1)), (2.0 * (up if t > .3 else -up) * k, 0, .5 * (up > .1))), twist=0., sway=0.)
def crouched(p, anim, i, n): pass

ape_ = dict(leg=11.0, tor=9.5, hipw=3.4, shw=7.2, ua=8.0, fa=7.6, neck=3.6, head_at=(3.4, 2.6, 0), stride=8., lift=2.2, lean=12., out=12., elbow=20., swing=20., bounce=1.0, wlean=2., ank=2.0, splay=1.0)
WALKERS = {
    'sandstone_golem': (dict(ape_, make=sandstone_golem, leg=11.5, tor=10., shw=8.4, head_at=(4.4, 1.8, 0), ua=8.4, fa=8.0), dict(iris=lambda A, B, C: C)),
    'ice_golem': (dict(ape_, make=ice_golem), dict(shard=lambda A, B, C: (B, dict(shift=1, gloss=.97)), belly=lambda A, B, C: A, iris=lambda A, B, C: C)),
    'lava_golem': (dict(ape_, make=lava_golem), dict(glow=lambda A, B, C: (B, dict(lo=2, line=0)), flame=lambda A, B, C: (B, dict(line=1)), iris=lambda A, B, C: C)),
    'crystal_golem': (dict(ape_, make=crystal_golem), dict(shard=lambda A, B, C: (B, dict(gloss=.97)), core=lambda A, B, C: (B, dict(lo=3)), hide=lambda A, B, C: (A, dict(cuts=(.42, .68, .95))), iris=lambda A, B, C: C)),
    'stone_sentinel': (dict(make=stone_sentinel, leg=10., tor=11., hipw=3.2, shw=6.8, ua=7.6, fa=7.2, head_at=(.6, 6.0, 0), stride=7., lift=2.0, lean=0., out=9., elbow=8., swing=20., ank=2.0), dict(glow=lambda A, B, C: (B, dict(lo=3, line=0)), iris=lambda A, B, C: C)),
    'bone_colossus': (dict(make=bone_colossus, leg=14., tor=11., hipw=2.8, shw=6.6, ua=8.6, fa=8.2, head_at=(3.0, 4.6, 0), stride=10., lift=3.0, lean=10., out=10., elbow=18., swing=22., ank=1.7), dict(glow=lambda A, B, C: B, dark='obsidian', iris=lambda A, B, C: B)),
    'gourd_golem': (dict(make=gourd_golem, leg=8.5, tor=10., hipw=3.2, shw=6.6, ua=6.6, fa=6.2, head_at=(.8, 5.2, 0), stride=6.5, lift=2.0, lean=0., out=14., elbow=16., ank=1.8), dict(gourd=lambda A, B, C: B, vine=lambda A, B, C: C, leaf='leaf', iris='fire')),
    'rust_knight': (dict(make=rust_knight, leg=9.5, tor=8.6, hipw=2.6, shw=5.6, ua=5.2, fa=5.0, head_at=(.6, 5.2, 0), stride=7., lift=2.0, out=10., elbow=24., ank=1.9), dict(dark='coal', plume=lambda A, B, C: B, blade='steel', wood='wood_dark', iris='crystal_blue')),
    'capling': (dict(make=capling, leg=3.8, tor=5.6, hipw=1.9, shw=3.6, ua=2.6, fa=2.4, head_at=(0, 2.8, 0), stride=4.6, lift=1.8, ank=1.2, out=22., hangs=6.), dict(cap=lambda A, B, C: A, spot=lambda A, B, C: B, hide='fur_cream', gill='fur_cream')),
    'glow_capling': (dict(make=capling, leg=3.8, tor=5.6, hipw=1.9, shw=3.6, ua=2.6, fa=2.4, head_at=(0, 2.8, 0), stride=4.6, lift=1.8, ank=1.2, out=22., hangs=6.), dict(cap=lambda A, B, C: A, spot=lambda A, B, C: 'magic_teal', hide=lambda A, B, C: B, gill=lambda A, B, C: 'magic_teal')),
    'elder_morel': (dict(make=elder_morel, leg=3.6, tor=7.0, hipw=2.0, shw=3.8, ua=4.4, fa=4.2, head_at=(0, 3.0, 0), stride=4., lift=0., out=26., elbow=30., hangs=16.), dict(cap=lambda A, B, C: A, spot='magic_teal', hide=lambda A, B, C: B, gill=lambda A, B, C: B)),
    'bark_stumpkin': (dict(make=bark_stumpkin, leg=5.0, tor=8.0, hipw=2.6, shw=5.2, ua=4.0, fa=3.8, head_at=(0, 4.0, 0), stride=5., lift=1.8, out=34., elbow=30., hangs=10., ank=1.7), dict(leaf=lambda A, B, C: B, wood=lambda A, B, C: C)),
    'prickle_walker': (dict(make=prickle_walker, leg=5.4, tor=9.0, hipw=2.1, shw=4.8, ua=3.4, fa=4.0, head_at=(0, 6.0, 0), stride=6.5, lift=2.2, out=30., elbow=88., hangs=0., ank=1.7, over=.0), dict(spine='fur_cream', bloom='petal_red', heart='petal_yellow')),
    'bloom_shambler': (dict(make=bloom_shambler, leg=8.0, tor=11., hipw=2.0, shw=3.0, ua=5.0, fa=4.6, head_at=(1.4, 4.4, 0), stride=6.5, lift=2.2, out=26., elbow=30., hangs=14., ank=1.7), dict(leaf=lambda A, B, C: A, bloom=lambda A, B, C: B, heart=lambda A, B, C: C)),
    'scarecrow': (dict(make=scarecrow, leg=10., tor=8.6, hipw=2.0, shw=4.0, ua=5.0, fa=4.8, head_at=(.6, 4.4, 0), stride=7., lift=2.4, out=26., elbow=22., ank=1.5), dict(coat=lambda A, B, C: A, patch='cloth_green', straw='straw', legs='bark_dark', boot='bark_dark', sack=lambda A, B, C: C, hat=lambda A, B, C: B, band='straw', iris='petal_yellow')),
    'cinder_imp': (dict(make=cinder_imp, leg=5.6, tor=6.2, hipw=1.7, shw=3.2, ua=3.2, fa=3.0, head_at=(.4, 3.4, 0), stride=5.5, lift=2.0, out=16., elbow=30., ank=1.2), dict(belly=lambda A, B, C: 'clay', wing=lambda A, B, C: B, wing2='bark_dark', horn=lambda A, B, C: C, flame='fire', iris='petal_yellow')),
    'acorn_squirrel': (dict(make=acorn_squirrel, leg=4.6, tor=7.0, hipw=1.8, shw=2.2, ua=2.8, fa=2.6, head_at=(1.0, 3.0, 0), stride=5., lift=2., out=4., elbow=76., hangs=20., ank=1.1, more_pose=hops), dict(hide=lambda A, B, C: A, belly=lambda A, B, C: C, dark=lambda A, B, C: A, nut='wood_light', nutcap='bark')),
    'prairie_pup': (dict(make=prairie_pup, leg=3.8, tor=7.4, hipw=2.0, shw=2.7, ua=2.8, fa=2.6, head_at=(.6, 3.4, 0), stride=4.4, lift=1.8, out=8., elbow=60., hangs=16., ank=1.1, more_pose=hops), dict(belly=lambda A, B, C: C, dark='bark_dark')),
    'mycelid': (dict(make=mycelid, leg=12., tor=10., hipw=1.6, shw=2.8, ua=6.4, fa=6.0, head_at=(.8, 6.0, 0), stride=9., lift=3.0, lean=6., out=10., elbow=24., ank=1.3), dict(cap=lambda A, B, C: B, gill=lambda A, B, C: A, iris=lambda A, B, C: C)),
    'fern_raptor': (dict(side=0, make=fern_raptor, leg=11.0, tor=1., hipw=2.6, shw=2., ua=2., fa=2., stride=10., lift=3.6, lean=0., twist=0., turns=.2, ank=1.3, wlean=0.), dict(belly='fur_cream', spike='leaf_dark', stripe='leaf_dark', iris='petal_yellow')),
    'rib_stalker': (dict(side=0, make=rib_stalker, leg=11.0, tor=1., hipw=2.6, shw=2., ua=2., fa=2., stride=10., lift=3.6, turns=.2, ank=1.3, wlean=0.), dict(belly=lambda A, B, C: A, bone=lambda A, B, C: B, dark='obsidian', iris='petal_red')),
    'gargoyle': (dict(side=12, make=gargoyle, leg=7.6, tor=8.4, hipw=3.0, shw=5.4, ua=5.4, fa=5.2, head_at=(5.6, 3.6, 0), lean=26., stride=7.5, lift=2.6, out=12., elbow=30., hangs=26., ank=1.6, level=1.0), dict(wing='obsidian', horn='bark_pale', iris=lambda A, B, C: 'magic_teal')),
}
