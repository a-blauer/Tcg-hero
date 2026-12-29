"""1.28.0: the birds, modeled in one piece (art400_clay.py) after their cards. Those that fly take to the air when they go anywhere (`fly`), and stand on their feet when they do not.

A table gives the measures: how it stands (leg, lean), the body, neck, head, bill, wings and tail. Pixels at its usual size; x forward, y up, z to its right.
"""
from art400_quads import *


def flap(t, amp=48., rest=8.):
    """How high the wing is held, in degrees over level, at the shoulder and at the wrist: the tip follows a moment after. Down faster than up."""
    u = t % 1.0; w = lambda q: math.cos(TAU * (q + .06 * math.sin(TAU * q))); return rest + amp * w(u), rest * .5 + amp * .95 * w(u - .13)


class Bird:
    KEEP = dict(bob=0., pitch=0., neck=0., head=0., jaw=0., yaw=0., tail=0., fan=0., fwd=0., shut=False, air=0., wing=None, tuck=0., feet=((0, 0, 0), (0, 0, 0)), ear=0.)
    @staticmethod
    def pose(o, anim, i, n):
        t = i / n; g = o.get; p = dict(Bird.KEEP); s = lambda k=1, a=0.: math.sin(TAU * (t * k + a)); c = lambda k=1, a=0.: math.cos(TAU * (t * k + a)); p.update(t=t, anim=anim); fly = g('fly', False); L = g('leg', 5.)
        if anim == 'idle': p.update(bob=-.3 * (.5 - .5 * c()), head=2. * s(), neck=2. * s(1, .1), yaw=(18. if .35 < t < .7 else 0.) * g('looks', 1.), tail=2. * s(2), shut=False)
        elif anim in ('walk', 'run') and fly: a, b = flap(t, 46. if anim == 'walk' else 54.); p.update(air=1., wing=(a, b), bob=-1.5 * math.cos(TAU * (t - .18)) * -1., pitch=2. * s(1, .1), tail=3. * s(1, .3), head=-2. * s(1, .1))
        elif anim in ('walk', 'run'):                                # on two legs: the head stays where it is while the body goes on, then catches up
            S = g('stride', 6.) * (1.5 if anim == 'run' else 1.); duty = .60 if anim == 'walk' else .42; f = []
            for off in (0., .5):
                u = (t - off) % 1.0
                if u < duty: f.append((S / 2 - S * u / duty, 0., 0.))
                else: q = (u - duty) / (1 - duty); f.append((-S / 2 + S * _smooth_(q), g('lift', 2.4) * math.sin(math.pi * q) ** .8 * (1.4 if anim == 'run' else 1.), q))
            k = ((t * 2) % 1.0); nod = (k / .55 if k < .55 else 1 - (k - .55) / .45); p.update(feet=f, bob=.6 * c(2, .1) * (1.6 if anim == 'run' else 1.), neck=(-8. + 16. * nod) * g('nod', 1.) if anim == 'walk' else -10. + 3 * s(2), pitch=(-1.5 * s(2)) if anim == 'walk' else -10., tail=3. * s(2, .2), tuck=0. if anim == 'walk' else -.12 * g('spread', 1.) * (1 + s(2)) * .5, head=0.)
        elif anim == 'back': k = _smooth_((i + 1) / n); p.update(pitch=16. * k, bob=1.5 * k, fwd=-1.6 * k, neck=12. * k, head=6. * k, jaw=.6 * k, wing=(20. + 48. * k, 30. + 46. * k), fan=.6 * k, air=.0, feet=((1.2 * k, 0, 0), (-.6 * k, 0, 0)))
        elif anim == 'hit': k = [.8, 1., .8, .35][min(3, i)]; p.update(pitch=-18. * k, bob=-1.0 * k, fwd=4.4 * k, neck=-30. * k, head=12. * k, jaw=[1., .8, .3, 0.][min(3, i)], wing=(30. - 62. * k, 20. - 70. * k), fan=.8 * k, feet=((2.2 * k, 0, 0), (-1.6 * k, 0, 0)))
        elif anim == 'hurt': p.update(pitch=14., bob=-.8, fwd=-2.2, neck=-14., head=16., jaw=.8, wing=(52., 30.), shut=True, feet=((1.2, 0, 0), (-.6, 0, 0)))
        elif anim == 'eat': k = min(1., 2.4 * min(t, 1 - t) + .4); p.update(pitch=-20. * k, neck=-74. * k * g('nod', 1.) - 8, head=-26. * k, jaw=.5 * max(0., s(3)), tail=8. * k)
        if 'more_pose' in o: o['more_pose'](p, anim, i, n)
        return p

    def __init__(b, o, p):
        b.o, b.p = o, p; m = b.m = Model(); g = o.get; F = b.g = m.group(); air = p['air']; L = g('leg', 5.); r = g('body', (6., 4.6, 4.4)); lean = g('lean', 18.) * (1 - air) + g('flean', 8.) * air + p['pitch']; b.R = R = rot(lean); k = g('k', 3.)
        C = b.C = V(p['fwd'], L + r[1] * .86 + p['bob'] + (g('high', 0.) * air), 0); b.T = T = Frame(C, R); m.ball(F, C, r, 'hide', R=R); m.ball(F, T.p(r[0] * .42, r[1] * .12, 0), (r[0] * .62, r[1] * .86, r[2] * .9), 'hide', k=k, R=R)
        m.paint(F, T.p(r[0] * .22, -r[1] * .82, 0), (r[0] * 1.05, r[1] * .82, r[2] * .86), 'under', R=R, only='hide')
        b._tail(); b._neck(); b._legs(); b._wings()
        if o.get('more'): o['more'](b)
        m.on(None)
    def _tail(b):
        m, o, p = b.m, b.o, b.p; g = o.get; n, L, w, a = g('tail', (5, 5., .9, -8.)); r = o.get('body', (6., 4.6, 4.4)); A = b.T.p(-r[0] * .72, r[1] * .18, 0); b.TA = A; G = m.group() if n > 2 else b.g
        m.limb(b.g, b.T.p(-r[0] * .5, 0, 0), b.T.p(-r[0] * 1.12, r[1] * .14, 0), r[1] * .58, r[1] * .26, 'hide', k=2.0)
        for i in range(n): q = (i / (n - 1) * 2 - 1) if n > 1 else 0.; d = b.R @ rot(-a + p['tail'], q * (14. + 26. * p['fan'] + g('tspread', 0.))) @ V(-1, 0, 0); m.limb(G, A, A + d * L * (1 - .14 * abs(q)), w, w * .8, g('tailm', 'wing'), k=.7)
    def _neck(b):
        m, o, p = b.m, b.o, b.p; g = o.get; r = o.get('body', (6., 4.6, 4.4)); A = b.T.p(r[0] * .56, r[1] * .30, 0); air = p['air']; an = g('nang', 58.) * (1 - air) + g('fnang', 14.) * air + p['neck']; L = g('nlen', 3.) * (1 - .25 * air * g('fold', 0.)); a = math.radians(an); d = V(math.cos(a), math.sin(a), 0); E = A + d * L; r0, r1 = g('nr', (2.6, 2.2)); b.N = (A, E)
        bow = g('nbow', 0.); mid = (A + E) / 2 + V(-math.sin(a), math.cos(a), 0) * bow; m.chain(b.g, [A, mid, E], [r0, (r0 + r1) / 2, r1], g('neckm', 'hide'), k=g('nk', 2.4), kin=1.2); b.HF = F = Frame(E + d * g('hr', 2.8) * .5, rot(g('hang', 0.) + p['head'], p['yaw'])); m.on(F); hr = g('hr', 2.8); hm = g('headm', 'hide')
        m.ball(b.g, (0, 0, 0), (hr * 1.05, hr, hr * g('hw', .95)), hm, k=1.6); j = p['jaw']; bl, br, droop = g('bill', (3.4, 1.0, -.6)); by = g('by', -.12) * hr; B = m.group(); m.limb(B, (hr * .62, by, 0), (hr * .9 + bl, by + droop + j * .5, 0), br, br * g('bt', .30), 'bill'); m.limb(B, (hr * .60, by - br * .7, 0), (hr * .84 + bl * .84, by + droop * .9 - br * .5 - j * bl * .42, 0), br * .62, br * .25, 'bill2')
        if g('hook'): m.limb(B, (hr * .9 + bl * .94, by + droop * .9, 0), (hr * .9 + bl * .92, by + droop - br * 1.5, 0), br * .45, .2, 'bill', k=.3)
        K = {'k': ('ink', 0), 'w': ('cloth_white', 4), 'i': ('iris', 3), 'I': ('iris', 4), 'b': (hm, 0)}; ey = g('eye', 'dot'); ex, ey_, ez = g('eyeat', (hr * .36, hr * .26, hr * .78))
        for s in ((1, -1) if ey != 'none' else ()):
            def art(shot, s=s):
                left = (shot.M @ (F.R @ V(1, 0, 0)))[0] < -.3
                if p['shut']: return ['kk']
                a = {'dot': ['wk', 'kk'], 'tiny': ['k'], 'keen': ['bb', 'Ik'], 'owl': ['iii', 'iki', 'iii'], 'ring': ['iw', 'kk']}[ey]; return [q[::-1] for q in a] if left else a
            m.mark((ex, ey_, ez * s), art, g('eyen', (.45, .1, 1)) if s > 0 else tuple(V(g('eyen', (.45, .1, 1))) * V(1, 1, -1)), key=K, sees=g('sees', .02), deep=2.4, hold=(1, 1))
        if 'crest' in o: o['crest'](b, hr)
        m.on(None)
    def _legs(b):
        """Thin legs: what looks like a knee bending backward is its ankle."""
        m, o, p = b.m, b.o, b.p; g = o.get; L = g('leg', 5.); air = p['air']; z = g('lz', 1.9); r = o.get('body', (6., 4.6, 4.4)); w = g('lw', .62); b.paws = []; th = g('thigh', 1.7)
        for (dx, lift, u), s in zip(p['feet'], (1, -1)):
            top = b.T.p(g('lx', -.4), -r[1] * .52, z * s)
            if air > .5: kn = top + V(-1.4, -1.2, 0); ft = kn + V(-g('trail', 1.6), -.9, 0); m.limb(b.g, top, kn, th, w * 1.3, g('thighm', 'hide'), k=1.4); q = m.group(); m.limb(q, kn, ft, w, w, 'leg'); [m.limb(q, ft, ft + V(-1.0, -.7, k * .7), w * .8, .3, 'leg') for k in (-1, 0, 1)]; b.paws.append(ft); continue
            foot = V(p['fwd'] * .0 + g('fx', .8) + dx + (.4 if s > 0 else -.4), .5 + lift, z * s); ak = foot + V(-.6 - (1.4 if lift > .4 else 0.) * .8, L * .52, 0); m.limb(b.g, top, lerp(top, ak, .62), th, w * 1.4, g('thighm', 'hide'), k=1.4); q = m.group(); m.chain(q, [lerp(top, ak, .5), ak, foot], [w * 1.1, w, w], 'leg'); b.paws.append(foot); fs = g('fs', 1.); dn = -.2 if lift < .4 else -1.6
            for k in (-1, 0, 1): m.limb(q, foot, foot + V(2.0 * fs, dn - .1, k * 1.0 * fs), w * .85, .34, 'leg')
            m.limb(q, foot, foot + V(-1.1 * fs, dn - .1, 0), w * .8, .34, 'leg')
            if g('web'): m.ball(q, foot + V(1.1 * fs, -.2, 0), (1.6 * fs, .45, 1.4 * fs), 'leg', k=.2)
    def _wings(b):
        """Folded along the side, or spread: an arm, and long feathers standing out from it."""
        m, o, p = b.m, b.o, b.p; g = o.get; r = o.get('body', (6., 4.6, 4.4)); W = g('wing', (9., 5., 6)); span, chord, nf = W; spread = p['wing']; mat = 'wing'
        for s in (1, -1):
            if spread is None:                                       # folded: a leaf along the flank, the long feathers crossed over the rump
                q = m.group(); A = b.T.p(r[0] * .46, r[1] * .34, r[2] * .80 * s); lift = p['tuck']; c = b.T.p(-r[0] * .18, r[1] * .16, r[2] * .88 * s); m.ball(q, c, (r[0] * .80, r[1] * .60, 1.15), mat, R=b.R @ rot(-6 + lift * -80, 0, -8 * s)); e = b.T.p(-r[0] * g('fend', 1.22), r[1] * .06, r[2] * .52 * s); m.limb(q, b.T.p(-r[0] * .3, r[1] * .12, r[2] * .88 * s), e, r[1] * .42, .5, mat, k=1.2)
                for i in range(3): m.shade(q, b.T.p(-r[0] * (.10 + .28 * i), -r[1] * .06, r[2] * s), (r[0] * .34, .34, 2.), -1, R=b.R @ rot(-14))
                m.paint(q, b.T.p(-r[0] * 1.1, r[1] * .06, r[2] * .55 * s), (r[0] * .5, 2.2, 2.2), 'tips'); continue
            a, a2 = math.radians(spread[0]), math.radians(spread[1]); A = b.T.p(r[0] * .34, r[1] * .52, r[2] * .62 * s); sw = g('sweep', -.10); L1, L2 = span * .42, span * .58
            d1 = unit(V(sw, math.sin(a), math.cos(a) * s)); d2 = unit(V(sw - .28, math.sin(a2), math.cos(a2) * s)); B = A + d1 * L1; E = B + d2 * L2; q = m.group(); th = g('wt', 1.15); m.chain(q, [A, B, E], [th * 1.2, th, .6], mat, kin=.8); back = lambda d: unit(V(-1., 0, 0) + d * .16)
            for i in range(nf):                                      # the feathers: the long ones fan out from the hand, the rest hang from the arm
                u = i / (nf - 1); at = lerp(A, B, u / .5) if u < .5 else lerp(B, E, (u - .5) / .5); dr = d1 if u < .5 else d2; f = unit(V(-1., -.06, 0) + dr * (.06 + max(0., u - .45) * 2.3)); L = chord * (.92 + .5 * u) * (1. if u < .97 else .9); e = at + f * L; m.limb(q, at, e, th * .92, .62, mat, k=.9)
                m.paintlimb(q, lerp(at, e, .62), e + f * .8, 1.5, 1.3, 'tips' if u > .45 else mat)
def _smooth_(u): return u * u * (3 - 2 * u)


# ==================================================================== what is each one's own
def comb(b, hr): m = b.m; g = m.group(); [m.ball(g, (x * hr, hr * (.98 + .12 * (i % 2)), 0), (.85, 1.05, .55), 'comb', k=.3) for i, x in enumerate((-.35, .15, .6))]; m.ball(m.group(), (hr * 1.0, -hr * .95, 0), (.7, 1.1, .6), 'comb')
def tufts(b, hr): m = b.m; [m.limb(b.g, (-.1 * hr, hr * .62, hr * .55 * s), (-.42 * hr, hr * 1.5, hr * .88 * s), 1.0, .25, 'hide', k=.6) for s in (1, -1)]; [m.ball(b.g, (hr * .56, .06 * hr, hr * .40 * s), (.62 * hr, .72 * hr, .56 * hr), 'mask', k=.6) for s in (1, -1)]
def plume(b, hr): m = b.m; g = m.group(); [m.limb(g, (-.3 * hr, hr * .7, 0), (-1.6 * hr - i * .5, hr * (1.5 - i * .42), 0), .85, .25, 'crest', k=.4) for i in range(3)]
def helm(b, hr): m = b.m; g = m.group(); [m.limb(g, (0, hr * .7, z), (-1.9 * hr, hr * 1.1 + .4 * abs(z), z * 1.3), .7, .25, 'crest', k=.4) for z in (0,)]
def ruff(b): m = b.m; A, E = b.N; g = m.group(); rng = np.random.RandomState(2); [m.ball(g, A + V(.4 + math.cos(a) * 1.2, .4 + math.sin(a) * 1.4, math.cos(a * 2) * 1.8), 1.3, 'ruff', k=.6) for a in np.linspace(0, TAU, 9)]
def spark(b):
    m = b.m; g = m.group(); r = b.o['body']
    for s in (1, -1): m.chain(g, [b.T.p(r[0] * .7, r[1] * .9, r[2] * .5 * s), b.T.p(r[0] * .2, r[1] * 1.5, r[2] * .7 * s), b.T.p(-r[0] * .1, r[1] * 1.0, r[2] * .8 * s), b.T.p(-r[0] * .7, r[1] * 1.6, r[2] * .7 * s)], [.45, .45, .4, .25], 'spark')
def pouch(b): m = b.m; m.on(b.HF); hr = b.o['hr']; bl = b.o['bill'][0]; m.limb(m.group(), (hr * .7, -1.3, 0), (hr * .5 + bl * .62, -2.5, 0), 1.5, 1.1, 'bill', k=.6); m.on(None)
def waddle(p, anim, i, n):
    if anim in ('walk', 'run'): t = i / n; p['yaw'] = 0.; p['neck'] = 0.; p['roll'] = 0.; p['bob'] = .7 * abs(math.sin(TAU * t)); p['tuck'] = -.10 * (1 + math.sin(TAU * t * 2)); p['pitch'] = 0. if anim == 'walk' else -14.

BIRDS = {
    'bramble_hen': (dict(leg=4.4, body=(5.6, 4.7, 4.3), lean=20., nang=66., nlen=3.4, nr=(3.0, 2.0), hr=2.4, bill=(2.0, .9, -.3), crest=comb, wing=(7.5, 4.6, 6), tail=(5, 5.2, 1.1, 46.), stride=5., lift=1.8, fs=.95, fend=1.0, tspread=4.), dict(comb='petal_red', bill='petal_yellow', leg='petal_yellow', tailm='bark_dark')),
    'hollow_owl': (dict(fly=True, leg=1.9, high=9., body=(6.2, 5.2, 5.0), lean=66., flean=12., nang=74., fnang=28., nlen=1.4, nr=(3.6, 3.6), hr=4.3, hw=1.06, bill=(.8, .8, -.9), by=-.16, eye='owl', eyeat=(3.6, .4, 1.75), eyen=(1, 0, .42), sees=.30, crest=tufts, wing=(13., 7.0, 7), tail=(4, 3.8, 1.2, -14.), lz=1.7, thigh=1.9, fs=.9, fend=1.05), dict(mask=lambda A, B, C: B, bill=lambda A, B, C: C, leg=lambda A, B, C: C, iris=lambda A, B, C: C)),
    'ember_owl': (dict(fly=True, leg=1.8, high=9., body=(5.7, 4.8, 4.6), lean=66., flean=12., nang=74., fnang=28., nlen=1.3, nr=(3.4, 3.4), hr=4.1, hw=1.06, bill=(.8, .8, -.9), by=-.16, eye='dot', eyeat=(3.5, .4, 1.7), eyen=(1, 0, .42), sees=.30, crest=tufts, wing=(12.5, 6.4, 7), tail=(4, 3.6, 1.2, -14.), lz=1.6, thigh=1.8, fs=.9, fend=1.05), dict(mask=lambda A, B, C: C, hide=lambda A, B, C: B, wing=lambda A, B, C: A, under=lambda A, B, C: C, bill='petal_yellow', leg='petal_yellow')),
    'dune_strider': (dict(leg=14.5, body=(7.2, 5.0, 4.7), lean=10., nang=70., nlen=12.5, nr=(1.9, 1.15), nbow=-1.2, neckm='skin', headm='skin', hr=1.95, bill=(2.6, .8, -.3), wing=(8.5, 5.0, 6), tail=(4, 3.2, 1.5, 24.), tailm='tips', stride=12., lift=4.2, lz=1.7, lw=.95, thigh=2.2, thighm='skin', fs=1.25, nod=.5, fend=1.0, spread=1.6), dict(skin=lambda A, B, C: A, hide=lambda A, B, C: B, under=lambda A, B, C: B, wing=lambda A, B, C: B, tips=lambda A, B, C: C, leg=lambda A, B, C: A, bill='cloth_orange')),
    'steppe_runner': (dict(leg=7.4, body=(6.4, 3.7, 3.5), lean=8., nang=52., nlen=5.2, nr=(2.2, 1.6), hr=2.2, bill=(4.6, .85, -.2), crest=plume, wing=(7.5, 4.4, 6), tail=(3, 9.5, 1.0, 6.), stride=9.5, lift=3.2, lw=.8, thigh=1.7, thighm='under', nod=.9), dict(hide=lambda A, B, C: A, under=lambda A, B, C: A, crest=lambda A, B, C: B, wing=lambda A, B, C: B, tips=lambda A, B, C: B, bill='bark_dark', leg='sandstone')),
    'snowcap_penguin': (dict(leg=1.1, body=(7.0, 4.9, 4.9), lean=80., nang=84., nlen=.8, nr=(3.6, 3.4), hr=3.5, bill=(2.0, .85, -.3), by=-.05, wing=(6.5, 3.0, 5), tail=(3, 2.0, 1.0, -30.), stride=3.2, lift=1.2, lz=1.9, thigh=1.5, fs=.95, web=True, fend=.95, more_pose=waddle, eyeat=(1.6, .7, 2.5)), dict(under=lambda A, B, C: B, headm='hide', wing=lambda A, B, C: A, tips=lambda A, B, C: A, bill='cloth_orange', leg='cloth_orange')),
    'reed_heron': (dict(leg=12.5, body=(7.0, 4.0, 3.7), lean=26., nang=62., nlen=11.0, nr=(2.0, 1.2), nbow=1.6, hr=1.9, bill=(6.2, .85, -.5), crest=helm, wing=(12., 6.4, 7), tail=(3, 3.6, 1.1, -10.), stride=8.0, lift=4.4, lz=1.4, lw=.62, thigh=1.5, fs=1.15, nod=1.3), dict(under=lambda A, B, C: 'steel', wing=lambda A, B, C: 'cloth_navy' if A == 'slate' else A, crest='cloth_navy', bill=lambda A, B, C: C, leg=lambda A, B, C: B, tips='obsidian')),
    'salt_gull': (dict(fly=True, leg=3.4, high=8., body=(6.2, 3.9, 3.6), lean=14., nang=54., nlen=2.6, nr=(2.6, 2.2), hr=2.5, bill=(2.8, .8, -.4), wing=(14., 5.0, 7), tail=(3, 3.4, 1.1, -4.), fs=.9, web=True, lz=1.3, fend=1.3), dict(hide=lambda A, B, C: B, under=lambda A, B, C: B, wing=lambda A, B, C: A, tips='coal', bill='petal_yellow', leg='cloth_orange', tailm=lambda A, B, C: B)),
    'harbor_pelican': (dict(fly=True, leg=4.0, high=9., body=(8.0, 5.0, 4.7), lean=18., nang=72., nlen=6.6, nr=(2.8, 1.9), nbow=1.2, hr=2.7, bill=(8.2, 1.0, -2.2), by=-.05, wing=(17., 6.4, 8), tail=(3, 3.2, 1.3, -4.), fs=1.15, web=True, lz=1.7, lw=.85, more=pouch, fend=1.2, fold=1.), dict(under=lambda A, B, C: A, wing=lambda A, B, C: A, tips='coal', bill=lambda A, B, C: B, leg=lambda A, B, C: B)),
    'storm_hawk': (dict(fly=True, leg=3.2, high=10., body=(6.8, 4.4, 4.2), lean=44., flean=6., nang=52., fnang=10., nlen=2.0, nr=(3.2, 2.7), hr=2.9, bill=(1.8, .95, -.6), hook=True, bill2='bill', eye='keen', wing=(15.5, 6.6, 8), tail=(5, 5.0, 1.2, -8.), lz=1.6, thigh=1.9, fs=1.05, more=spark, fend=1.25), dict(under=lambda A, B, C: 'steel', wing=lambda A, B, C: A, tips='ink', bill=lambda A, B, C: B, leg=lambda A, B, C: B, spark=lambda A, B, C: 'magic_gold')),
    'carrion_bird': (dict(fly=True, leg=3.8, high=10., body=(7.2, 4.8, 4.5), lean=34., flean=8., nang=40., fnang=2., nlen=5.4, nr=(1.7, 1.4), neckm='skin', headm='skin', nbow=-1.6, hr=2.2, bill=(2.8, .95, -.8), hook=True, eye='keen', wing=(17., 7.0, 8), tail=(4, 4.4, 1.4, -10.), lz=1.7, thigh=1.9, fs=1.1, more=ruff, fend=1.2), dict(hide=lambda A, B, C: B, under=lambda A, B, C: B, skin='clay', ruff=lambda A, B, C: A, wing=lambda A, B, C: C, tips='ink', bill='sandstone', leg='stone_warm')),
}
