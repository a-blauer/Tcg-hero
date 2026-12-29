"""1.28.0: every creature on four legs, modeled in one piece (art400_clay.py) after its own card.

A creature is a table of measures (its bones and how thick the flesh lies on them) and a few lines for what is its own: antlers, a shell, a mane, moss. `Quad` stands the
bones up in a pose, lays the body over them, and calls those lines. Measures are pixels at its usual size; x is forward, y up, z to its right.

A pose is a table too: where each foot is (forward of its place, and off the ground), how the trunk rises, pitches and arches, how the neck, head, jaw and tail are held.
`gait` gives the poses of a walk (four beats, each foot planted while it carries weight) and of a run (a gallop, with the back working); the rest are in `POSES`.
"""
import math, sys
import numpy as np
from art400_clay import *


# ==================================================================== how it moves
def _smooth(u): return u * u * (3 - 2 * u)
def walk(t, S, lift, duty=.62, order=(.75, .25, .5, .0)):
    """The four feet (right front, left front, right hind, left hind) in a walk: left hind, left front, right hind, right front, a quarter of the way apart. A foot on the
    ground goes back as fast as the body goes forward, so it does not slide; S is how long the step is."""
    out = []
    for off in order:
        f = (t - off) % 1.0
        if f < duty: out.append((S / 2 - S * f / duty, 0.0, 0.0))
        else: u = (f - duty) / (1 - duty); out.append((-S / 2 + S * _smooth(u), lift * math.sin(math.pi * min(1, u * 1.08)) ** .85 if u < .925 else 0.0, u))
    return out
def gallop(t, S, lift, duty=.32):
    """A run: the hind feet push off nearly together, it stretches out, the front feet land and pull, and it gathers itself in the air."""
    return walk(t, S, lift, duty, (.52, .40, .0, .90))


def gait(o, anim, i, n):
    """Picture i of n of an animation, as a pose."""
    t = i / n; g = o.get; p = dict(bob=0., pitch=0., arch=0., neck=0., head=0., jaw=0., tail=0., tlift=0., yaw=0., feet=[(0, 0, 0)] * 4, ear=0., shut=False, t=t, anim=anim, fwd=0.); c = lambda k=1, a=0.: math.cos(TAU * (t * k + a)); s = lambda k=1, a=0.: math.sin(TAU * (t * k + a))
    if anim == 'idle':                                               # breathing, a look round, a flick of the tail
        p.update(bob=-.35 * (.5 - .5 * c()), neck=1.2 * s(), head=-.8 * s(), tail=s() * .8, ear=6. if .3 < t < .5 else 0.)
    elif anim == 'walk':
        p.update(feet=walk(t, g('stride', 9.), g('lift', 3.)), bob=.5 * g('bounce', 1.) * c(2, .09), pitch=.8 * s(2, .1), neck=2.2 * s(2, .12) * g('nod', 1.), head=-1.2 * s(2, .12) * g('nod', 1.), tail=s(1, .1))
    elif anim == 'run':
        p.update(feet=gallop(t, g('stride', 9.) * 1.55, g('lift', 3.) * 1.25), bob=1.5 * g('bounce', 1.) * s(1, .06), pitch=4.2 * s(1, .30) * g('rock', 1.), arch=1.0 * c(1, .42) * g('flex', 1.), neck=-8. + 5. * s(1, .28), head=5. - 3. * s(1, .28), tail=.6 * s(), tlift=8. * s(1, .1), ear=-22.)
    elif anim == 'back':                                             # it draws back for the blow: weight on the hind legs, the front lifted a little, the head up
        k = _smooth((i + 1) / n); p.update(pitch=7. * k, bob=-1.2 * k, fwd=-2.6 * k, neck=14. * k, head=8. * k, jaw=.35 * k, tail=.5 * k, tlift=10. * k, ear=-18. * k, feet=[(2.0 * k, 1.8 * k, .3 * k), (1.0 * k, 0, 0), (1.6 * k, 0, 0), (.6 * k, 0, 0)])
    elif anim == 'hit':                                              # and it goes forward into it, and comes back
        k = [.75, 1., .8, .35][min(3, i)] if n == 4 else math.sin(math.pi * min(1, (i + .8) / n)); p.update(pitch=-6. * k, bob=-.8 * k, fwd=4.6 * k, neck=-12. * k, head=-6. * k, jaw=[.9, 1., .4, 0.][min(3, i)], tail=-.6 * k, tlift=6. * k, ear=-22., feet=[(3.4 * k, 0, 0), (2.4 * k, 0, 0), (-2.2 * k, 0, 0), (-3.0 * k, 0, 0)])
    elif anim == 'hurt': p.update(pitch=3., bob=-1.4, fwd=-2.2, neck=9., head=14., jaw=.5, shut=True, ear=-26., tlift=-14., feet=[(1.6, 0, 0), (.8, 0, 0), (1.2, 0, 0), (-.4, 0, 0)])
    elif anim == 'eat': k = min(1., 2.2 * min(t, 1 - t) + .55); p.update(neck=-62. * k, head=22. * k, jaw=.25 * max(0, s(3)), tail=s(2) * .7, bob=-.6 * k, pitch=-2.5 * k)
    if 'pose' in o: o['pose'](p, anim, i, n)
    return p


# ==================================================================== the body
class Quad:
    def __init__(b, o, p):
        b.o, b.p = o, p; m = b.m = Model(); g = o.get; b.g = m.group(); k = 1.0
        up = p['bob']; pit = p['pitch'] + g('pitch', 0.); mid = V((g('sx') + g('hx')) / 2 + p['fwd'], (g('sy') + g('hy')) / 2 + up, p.get('sway', 0.)); R = rot(pit, 0, p.get('rolls', 0.)); b.T = T = Frame(mid, R); ar = p['arch']
        w = V(g('sx') + p['fwd'], g('sy') + up, mid[2]) - mid; q = V(g('hx') + p['fwd'], g('hy') + up, mid[2]) - mid; b.S = T.p(w - V(ar * 1.3, ar * .7, 0)); b.H = T.p(q + V(ar * 1.6, -ar * .8, 0)); b.M = T.p(V(g('mx', 0.), g('my', -.4) + ar * 1.5, 0)); b.R = R
        F = b.g; K = g('k', 6.); ch, ba, hi = g('chest'), g('barrel'), g('hips'); hide = 'hide'
        m.on(None); m.ball(F, b.S + V(0, g('cy', -1.), 0), ch, hide, R=R @ rot(g('ctilt', 0.) + ar * 6)); m.ball(F, b.M, ba, hide, k=K, R=R); m.ball(F, b.H + V(0, g('hpy', -.6), 0), hi, hide, k=K, R=R @ rot(g('htilt', 0.) - ar * 8))
        for (at, r, kk) in g('flesh', ()): m.ball(F, T.p(V(at) + V(0, ar * 1.2, 0)), r, hide, k=kk, R=R)      # humps, bellies, withers: in the trunk's own frame, from its middle
        b.parts = {'trunk': (0, len(m.q))}; n0 = len(m.q); b._neck(); b.parts['head'] = (n0, len(m.q)); n0 = len(m.q); b._legs(); b.parts['legs'] = (n0, len(m.q)); n0 = len(m.q); b._tail(); b.parts['tail'] = (n0, len(m.q))      # (which shapes are which part of it: art400_great.skin)
        if o.get('more'): o['more'](b)
        m.on(None)
    # ---------------------------------------------------------------- neck and head
    def _neck(b):
        m, o, p = b.m, b.o, b.p; g = o.get; nx, ny = g('nbase', (3., 3.)); A = b.S + b.R @ V(nx, ny, 0); a = math.radians(g('nang', 40.) + p['neck'] + p['pitch'] * .4); L = max(.6, g('nlen', 7.) + p.get('reach', 0.)); yaw = math.radians(p['yaw'] * .4); d = V(math.cos(a) * math.cos(yaw), math.sin(a), math.cos(a) * math.sin(yaw)); E = A + d * L; r0, r1 = g('nr', (4., 3.)); b.N = (A, E)
        bow = g('nbow', 0.); mid = (A + E) / 2 + V(-math.sin(a), math.cos(a), 0) * bow; m.chain(b.g, [A, mid, E], [r0, (r0 + r1) / 2, r1], g('nmat', 'hide'), k=g('nk', 4.), kin=1.2)
        b.HF = Frame(E, rot(g('hang', -20.) + p['head'] + p['neck'] * .35, p['yaw'])); b.HU = Frame(E, b.HF.R @ rot(-g('hang', -20.))); m.on(b.HF); getattr(b, 'head_' + g('head', 'dog'))(g('hs', 1.)); m.on(None)
    def eye(b, x, y, z, how='dot', n=(.35, .25, 1), deep=2.6, sees=-.02):
        """An eye on both sides of the head. how: 'dot' a dark eye with a glint; 'keen' with a colored iris under a brow (it means harm); 'big' for the small and gentle; 'glow' lit from within."""
        if how == 'none': return                                     # (a large one has eyes in the round: art400_great.eyes)
        K = {'k': ('ink', 0), 'w': ('cloth_white', 4), 'b': ('hide', 0), 'i': ('iris', 3), 'I': ('iris', 4), 'j': ('iris', 2)}; shut = b.p['shut']
        for s in (1, -1):
            def art(shot, s=s):
                left = (shot.M @ (b.HF.R @ V(1, 0, 0)))[0] < -.3; front = abs((shot.M @ (b.HF.R @ V(1, 0, 0)))[0]) < .5; right = (shot.M @ (b.HF.R @ V(0, 0, 1)))[0] * s > 0
                if shut: return ['kk']
                if how == 'dot': a = ['wk', 'kk']
                elif how == 'big': a = ['wk', 'kk', 'kk']
                elif how == 'tiny': a = ['k']
                elif how == 'glow': a = ['Ii', 'ij']
                else: a = ['kk.', 'jIk'] if not front else (['.kk', 'kIj'] if right else ['kk.', 'jIk'])
                return a if not left else [r[::-1] for r in a]
            m = b.m; m.mark((x, y, z * s), art, (n[0], n[1], n[2] * s), key=K, sees=sees, deep=deep, hold=(1, 1))
    def nose(b, x, y, r=(.9, .8, 1.0), mat='nose'): b.m.ball(b.m.group(), (x, y, 0), r, mat)
    def ear(b, at, tip, r0, r1, mat='hide', inside='inear', flat=.55, k=.8):
        """A pair of ears: a tapering leaf that opens forward. p['ear'] lays them back."""
        m = b.m; a = b.p['ear']
        for s in (1, -1):
            A = V(at[0], at[1], at[2] * s); B = V(tip[0], tip[1], tip[2] * s); d = rot(a * -1.0) @ (B - A) if a else B - A; B = A + d; c = (A + B) / 2; L = np.linalg.norm(d); u = d / L; w = unit(np.cross(u, V(1, .1, .25 * s))); f = np.cross(w, u); R = np.stack([f, u, w], 1)
            m.ball(b.g, A + d * .46, (r0 * flat, L * .60, r0), mat, k=k, R=R); m.limb(b.g, A + d * .4, B, r0 * .62, r1, mat, k=.6)
            if inside: m.paint(b.g, A + d * .50 + f * r0 * flat * .9, (r0 * flat * .8, L * .42, r0 * .56), inside, R=R, only=mat)
    # each head is drawn in its own frame: the skull at the origin, the nose along +x
    def head_none(b, k): pass
    def head_deer(b, k):
        m, g = b.m, b.g; j = b.p['jaw']; m.ball(g, (.4, .4, 0), (3.3 * k, 3.0 * k, 2.7 * k), 'hide', k=2.4); m.limb(g, (1.6 * k, .1, 0), (6.6 * k, -1.2 * k, 0), 2.35 * k, 1.35 * k, 'hide', k=1.8); m.limb(g, (1.4 * k, -1.6 * k, 0), (6.0 * k, -2.5 * k - j * 1.6, 0), 1.2 * k, .8 * k, 'under', k=1.0)
        m.paintlimb(g, (4.9 * k, -2.0 * k, 0), (7.6 * k, -2.4 * k, 0), 1.2 * k, 1.1 * k, 'under'); b.nose(7.5 * k, -.95 * k, (.75 * k, .75 * k, .95 * k)); b.eye(2.4 * k, 1.1 * k, 2.35 * k, b.o.get('eye', 'big')); b.ear((-1.2 * k, 2.0 * k, 2.0 * k), (-3.6 * k, 3.9 * k, 5.4 * k), 1.45 * k, .4)
    def head_dog(b, k):
        m, g, o = b.m, b.g, b.o; j = b.p['jaw']; w = o.get('hw', 1.); mz = o.get('mz', 5.); m.ball(g, (.2, .5, 0), (3.6 * k, 3.3 * k, 3.4 * k * w), 'hide', k=2.6); m.limb(g, (2.0 * k, -.4 * k, 0), ((2.0 + mz) * k, -1.3 * k, 0), 2.1 * k, 1.15 * k, 'hide', k=1.4)
        m.limb(g, (1.6 * k, -2.0 * k, 0), ((1.0 + mz) * k, -2.6 * k - j * 2.4 * k, 0), 1.35 * k, .8 * k, 'under', k=1.0); m.paintlimb(g, (2.6 * k, -2.3 * k, 0), ((2.6 + mz) * k, -2.6 * k, 0), 1.7 * k, 1.35 * k, 'under')
        if o.get('ruff', True):
            for s in (1, -1): m.limb(g, (.2 * k, -.8 * k, 2.6 * k * w * s), (-1.8 * k, -2.8 * k, 3.6 * k * w * s), 1.7 * k, .5, 'under' if o.get('ruff') == 'under' else 'hide', k=1.2)
        if j > .3: m.cut(g, ((2.4 + mz * .7) * k, -2.05 * k - j * .9 * k, 0), (mz * .62 * k, .55 * k * j + .2, 1.9 * k), 'maw'); [m.limb(m.group(), ((1.5 + mz) * k, -1.9 * k, .8 * k * s), ((1.6 + mz) * k, -3.1 * k, .8 * k * s), .4, .15, 'fang') for s in (1, -1)]
        b.nose((2.5 + mz) * k, -.75 * k, (.85 * k, .75 * k, .95 * k)); b.eye(2.5 * k, 1.05 * k, 2.35 * k * w, o.get('eye', 'dot')); e = o.get('earl', 4.2); b.ear((-.9 * k, 2.6 * k, 2.1 * k * w), (-1.9 * k, (2.6 + e) * k, 2.9 * k * w), 1.7 * k, .35)
    def head_hare(b, k):
        m, g, o = b.m, b.g, b.o; m.ball(g, (.6 * k, .2, 0), (3.9 * k, 3.4 * k, 3.2 * k), 'hide', k=2.2); m.ball(g, (3.4 * k, -.9 * k, 0), (2.2 * k, 1.9 * k, 2.0 * k), 'hide', k=1.4); m.paint(g, (4.6 * k, -2.0 * k, 0), (2.4 * k, 1.5 * k, 2.4 * k), 'under'); b.nose(5.55 * k, -.35 * k, (.55 * k, .5 * k, .7 * k)); b.eye(2.5 * k, .9 * k, 2.75 * k, o.get('eye', 'big'))
        e = o.get('earl', 7.); b.ear((-1.0 * k, 2.6 * k, 1.3 * k), ((-1.0 - e * .62) * k, (2.6 + e * .86) * k, 2.3 * k), 1.65 * k, .5, flat=.5)
    def head_ram(b, k):
        m, g = b.m, b.g; m.ball(g, (.4, .4, 0), (3.2 * k, 3.1 * k, 2.7 * k), 'face', k=1.8); m.limb(g, (1.6 * k, 0, 0), (5.6 * k, -2.3 * k, 0), 2.3 * k, 1.55 * k, 'face', k=1.4); b.nose(6.5 * k, -2.5 * k, (.6, .6, .9)); b.eye(2.6 * k, .9 * k, 2.3 * k, b.o.get('eye', 'dot')); b.ear((-.8 * k, .8 * k, 2.5 * k), (-2.8 * k, -.4 * k, 4.9 * k), 1.15 * k, .4, mat='face', inside=None)
        if b.p['jaw'] > .3: m.cut(g, (5.2 * k, -3.6 * k, 0), (1.8 * k, .5, 1.4 * k), 'maw')
    def head_bear(b, k):
        m, g = b.m, b.g; j = b.p['jaw']; m.ball(g, (.2, .6, 0), (4.4 * k, 4.0 * k, 4.3 * k), 'hide', k=3.0); m.limb(g, (2.6 * k, -.6 * k, 0), (6.4 * k, -1.4 * k, 0), 2.4 * k, 1.7 * k, 'muzzle', k=1.4); m.limb(g, (2.0 * k, -2.4 * k, 0), (5.6 * k, -3.0 * k - j * 2.2 * k, 0), 1.6 * k, 1.1 * k, 'muzzle', k=1.0)
        if j > .3: m.cut(g, (5.6 * k, -2.6 * k - j * .7 * k, 0), (2.6 * k, .6 * k * j + .2, 2.2 * k), 'maw')
        b.nose(7.6 * k, -.7 * k, (.9 * k, .85 * k, 1.2 * k)); b.eye(3.2 * k, 1.2 * k, 2.6 * k, b.o.get('eye', 'dot'))
        for s in (1, -1): m.ball(g, (-1.2 * k, 4.0 * k, 3.2 * k * s), (1.0 * k, 1.6 * k, 1.5 * k), 'hide', k=.7); m.paint(g, (-.6 * k, 4.0 * k, 3.3 * k * s), (.9 * k, 1.0 * k, .9 * k), 'inear')
    def head_cat(b, k):
        m, g = b.m, b.g; j = b.p['jaw']; m.ball(g, (.2, .4, 0), (3.6 * k, 3.4 * k, 3.7 * k), 'hide', k=2.6); m.ball(g, (3.2 * k, -1.2 * k, 0), (1.9 * k, 1.5 * k, 1.9 * k), 'under', k=1.0); m.ball(g, (2.6 * k, -2.5 * k - j * 1.6 * k, 0), (1.7 * k, .9 * k, 1.4 * k), 'under', k=.7)
        if j > .3: m.cut(g, (4.0 * k, -2.4 * k - j * .5 * k, 0), (1.6 * k, .5 * k * j + .2, 1.5 * k), 'maw')
        for s in (1, -1): m.limb(g, (.6 * k, -1.2 * k, 3.0 * k * s), (-.6 * k, -4.2 * k, 4.2 * k * s), 1.6 * k, .4, 'under', k=1.0)
        b.nose(5.0 * k, -.7 * k, (.5 * k, .5 * k, .7 * k)); b.eye(2.8 * k, .9 * k, 2.4 * k, b.o.get('eye', 'keen')); b.ear((-.4 * k, 2.8 * k, 2.4 * k), (-1.0 * k, 6.8 * k, 3.4 * k), 1.75 * k, .3)
        if b.o.get('tufts', True):
            for s in (1, -1): m.limb(m.group(), (-1.0 * k, 6.4 * k, 3.3 * k * s), (-1.3 * k, 9.2 * k, 3.7 * k * s), .5, .3, 'dark')
    def head_boar(b, k):
        m, g = b.m, b.g; j = b.p['jaw']; m.limb(g, (0, 0, 0), (5.2 * k, -.7 * k, 0), 5.2 * k, 3.5 * k, 'hide', k=3); m.limb(g, (4.8 * k, -.6 * k, 0), (10.4 * k, -1.2 * k, 0), 3.2 * k, 2.1 * k, 'hide', k=1.8); m.ball(g, (2.2 * k, 2.9 * k, 0), (3.3 * k, 1.8 * k, 3.5 * k), 'hide', k=2)
        q = m.group(); m.cone(q, (11.3 * k, -1.2 * k, 0), .65 * k, 2.15 * k, 2.1 * k, 'snout', R=rot(-90), r=.45); [m.mark((12.2 * k, -.8 * k, .8 * s), ['n'], (1, 0, 0), key={'n': ('ink', 1)}, sees=.3) for s in (1, -1)]
        if j > .3: m.cut(g, (8.4 * k, -3.2 * k, 0), (3.0 * k, .6, 2.4 * k), 'maw')
        for s in (1, -1): t = m.group(); m.chain(t, [(6.2 * k, -2.5 * k, 2.3 * k * s), (8.1 * k, -1.4 * k, 3.6 * k * s), (8.7 * k, 1.6 * k, 3.8 * k * s), (7.7 * k, 3.5 * k, 3.6 * k * s)], [1.0 * k, .92 * k, .75 * k, .3], 'tusk')
        b.eye(3.9 * k, 1.7 * k, 3.6 * k, b.o.get('eye', 'dot')); b.ear((-1.4 * k, 4.0 * k, 2.8 * k), (-4.2 * k, 8.2 * k, 3.8 * k), 1.8 * k, .4)
    def head_lizard(b, k):
        m, g, o = b.m, b.g, b.o; j = b.p['jaw']; mz = o.get('mz', 6.); m.ball(g, (0, .2, 0), (3.6 * k, 2.6 * k, 3.1 * k), 'hide', k=2.4); m.limb(g, (1.4 * k, .1, 0), (mz * k, -.6 * k, 0), 2.4 * k, 1.7 * k, 'hide', k=1.6); m.limb(g, (1.0 * k, -1.5 * k, 0), ((mz - .6) * k, -1.9 * k - j * 2.6 * k, 0), 1.6 * k, 1.1 * k, 'under', k=1.0)
        if j > .3: m.cut(g, ((mz * .62) * k, -1.2 * k - j * 1.1 * k, 0), (mz * .60 * k, .65 * k * j + .2, 2.4 * k), 'maw')
        m.mark(((mz + 1.5) * k, .2 * k, .9 * k), ['n'], (1, .3, .4), key={'n': ('hide', 0)}, sees=.2); m.mark(((mz + 1.5) * k, .2 * k, -.9 * k), ['n'], (1, .3, -.4), key={'n': ('hide', 0)}, sees=.2)
        for s in (1, -1): m.ball(g, (1.2 * k, 1.9 * k, 2.0 * k * s), (1.5 * k, 1.1 * k, 1.1 * k), 'hide', k=.8)
        b.eye(1.9 * k, 1.9 * k, 2.8 * k, o.get('eye', 'keen'))
    def head_croc(b, k):
        m, g = b.m, b.g; j = b.p['jaw']; up = rot(j * 16.); m.ball(g, (0, .3, 0), (4.0 * k, 3.0 * k, 3.6 * k), 'hide', k=2.6); tip = up @ V(13.2 * k, -.6 * k, 0); m.limb(g, (2.0 * k, .1, 0), tip, 2.8 * k, 1.9 * k, 'hide', k=1.6); m.ball(g, tip + V(0, 1.0 * k, 0), (1.5 * k, 1.1 * k, 1.7 * k), 'hide', k=.8)
        lo = rot(-j * 14.) @ V(12.2 * k, -2.6 * k, 0); m.limb(g, (1.4 * k, -2.0 * k, 0), lo, 2.0 * k, 1.2 * k, 'under', k=1.0)
        n = 5
        for i in range(n):
            u = .30 + .62 * i / (n - 1); A = lerp((2.0 * k, .1, 0), tip, u)
            for s in (1, -1): w = (2.6 - .9 * u) * k * s; m.limb(m.group(), A + V(0, -1.1 * k, w), A + V(.1, -2.6 * k, w), .55 * k, .2, 'fang')
        for s in (1, -1): m.ball(g, (1.0 * k, 2.7 * k, 1.9 * k * s), (1.5 * k, 1.4 * k, 1.2 * k), 'hide', k=.8)
        b.eye(1.7 * k, 2.9 * k, 2.6 * k, b.o.get('eye', 'keen'))
    def head_turtle(b, k):
        m, g = b.m, b.g; j = b.p['jaw']; m.ball(g, (.4 * k, .3, 0), (3.4 * k, 2.9 * k, 2.8 * k), 'skin', k=2.0); m.limb(g, (1.6 * k, .1, 0), (4.4 * k, -.5 * k, 0), 2.3 * k, 1.5 * k, 'skin', k=1.2); m.limb(g, (1.4 * k, -1.6 * k, 0), (3.6 * k, -1.9 * k - j * 2.2 * k, 0), 1.5 * k, 1.0 * k, 'skin', k=.8); m.limb(g, (4.9 * k, -.5 * k, 0), (5.5 * k, -2.0 * k, 0), 1.0 * k, .4, 'beak', k=.4)
        if j > .3: m.cut(g, (3.6 * k, -1.4 * k - j * .8 * k, 0), (2.6 * k, .6 * k * j + .2, 2.4 * k), 'maw')
        b.eye(2.6 * k, 1.0 * k, 2.3 * k, b.o.get('eye', 'dot'))
    def head_otter(b, k):
        m, g = b.m, b.g; m.ball(g, (.2, .4, 0), (3.6 * k, 2.9 * k, 3.4 * k), 'hide', k=2.4); m.ball(g, (3.2 * k, -.8 * k, 0), (2.2 * k, 1.7 * k, 2.4 * k), 'under', k=1.2); b.nose(5.2 * k, .1 * k, (.8 * k, .7 * k, 1.0 * k)); b.eye(2.6 * k, 1.1 * k, 2.5 * k, 'dot')
        for s in (1, -1): m.ball(g, (-1.0 * k, 1.8 * k, 3.0 * k * s), (.7, .9, .8), 'hide', k=.4)
    def head_bison(b, k):
        m, g = b.m, b.g; m.ball(g, (.4, 0, 0), (4.6 * k, 4.8 * k, 4.0 * k), 'mane', k=3.0); m.limb(g, (2.6 * k, -1.4 * k, 0), (6.2 * k, -4.2 * k, 0), 3.0 * k, 2.2 * k, 'mane', k=1.6); m.ball(g, (6.6 * k, -4.4 * k, 0), (1.8 * k, 1.7 * k, 2.1 * k), 'muzzle', k=.8); b.nose(8.1 * k, -3.8 * k, (.7, .9, 1.5 * k)); b.eye(3.8 * k, .2 * k, 3.2 * k, b.o.get('eye', 'dot'))
        m.chain(g, [(1.6 * k, -4.0 * k, 0), (2.6 * k, -7.2 * k, 0)], [2.4 * k, .7], 'mane', k=1.4)
        for s in (1, -1): q = m.group(); m.chain(q, [(.4 * k, 2.4 * k, 3.4 * k * s), (.2 * k, 2.6 * k, 6.4 * k * s), (1.0 * k, 5.0 * k, 7.8 * k * s), (1.6 * k, 7.0 * k, 7.2 * k * s)], [1.5 * k, 1.35 * k, .9 * k, .3], 'horn', kin=.4); m.limb(g, (-.8 * k, .8 * k, 3.4 * k * s), (-2.2 * k, -.4 * k, 5.6 * k * s), 1.3 * k, .5, 'mane', k=.8)

    # ---------------------------------------------------------------- legs
    def _legs(b):
        """Front: shoulder, elbow (points back), wrist, foot. Hind: hip, knee (points forward), hock (points back), foot. A lifted foot folds."""
        m, o, p = b.m, b.o, b.p; g = o.get; bx, by = p['fwd'], p['bob']; ft = p['feet']; b.paws = []; b.joints = []; lg = g('legm', 'hide'); lo = g('lowm', lg); kind = g('foot', 'hoof'); fs = g('fs', 1.0)
        fr = g('front'); hd = g('hind')                              # (how far out, how high the joint stands, three lengths, four thicknesses, how far forward of the joint the foot stands)
        for i in range(4):
            s = 1 if i in (0, 2) else -1; hind = i > 1; z, h, L, r, fx = hd if hind else fr; dx, lift, u = ft[i]; tk = p.get('tuck', 0.); dx, lift = dx * (1 - tk) - (1 if not hind else -1) * 1.6 * tk, lift; z = z * (1 - .30 * tk); base = b.H if hind else b.S; top = base + b.R @ V(g('hjx', -.6) if hind else g('fjx', .4), 0, 0); top = V(top[0], top[1] + h - (g('hy') if hind else g('sy')), z * s)
            out = g('splay', 0.) * s; fx0 = (g('hx') if hind else g('sx')) + fx + g('stag', 1.0) * (.5 if s > 0 else -.9); foot = V(fx0 + dx, r[3] * .8 + lift, z * s * g('stance', .92) + out)
            rel = foot[0] - top[0]
            if hind: a3 = math.radians(g('ha', -16.) - rel * 2.4 + 26. * min(1., lift / 2.5) * (1 if u < .6 else -.4))
            else: a3 = math.radians(g('fa', 3.) - rel * 1.8 + 52. * min(1., lift / 2.5) * (1 if u < .7 else .1))
            ank = foot + V(math.sin(a3), math.cos(a3), 0) * L[2]; bend = (1, .1, 0) if hind else (-1, .1, 0); bend = V(bend) + V(0, 0, g('splay', 0.) * s * .5); kn, ank = ik(top, ank, L[0], L[1], bend); foot = ank - V(math.sin(a3), math.cos(a3), 0) * L[2]
            j = g('hjk', 4.) if hind else g('fjk', 3.6); m.limb(b.g, top, kn, r[0], r[1], lg, k=j); m.limb(b.g, kn, ank, r[1] * .98, r[2], lg, k=1.4); m.limb(b.g, ank, foot, r[2], r[3], lo, k=.9)
            tip = math.degrees(a3) * .5 if lift > .1 else 0.; Rf = rot(-tip); b.paws.append(foot); b.joints.append((top, kn, ank, foot))
            if kind == 'hoof': m.cone(b.g, foot + Rf @ V(.35 * fs, -.35 * fs, 0), .95 * fs, r[3] * 1.18, r[3] * .92, 'hoof', r=.25, R=Rf)
            elif kind == 'paw': m.ball(b.g, foot + Rf @ V(1.0 * fs, -r[3] * .8 + .95 * fs, 0), (1.95 * fs, 1.05 * fs, 1.45 * fs), g('pawm', lo), k=.8, R=Rf)
            elif kind == 'claw':
                m.ball(b.g, foot + Rf @ V(.9 * fs, -r[3] * .8 + .9 * fs, 0), (2.1 * fs, 1.0 * fs, 1.8 * fs), g('pawm', lo), k=.8, R=Rf)
                for q in (-1, 0, 1): c = foot + Rf @ V(2.5 * fs, -r[3] * .8 + .55 * fs, q * 1.05 * fs); m.limb(m.group(), c, c + Rf @ V(1.2 * fs, -.35 * fs, q * .2), .5 * fs, .2, 'claw')
            elif kind == 'stump': m.cone(b.g, foot + V(0, -.3, 0), 1.0 * fs, r[3] * 1.15, r[3], lo, k=.6, r=.4); [m.ball(m.group(), foot + V(r[3] * 1.05, -r[3] * .8 + .55, q * r[3] * .62), (.6, .55, .6), 'claw') for q in (-1, 0, 1)]
    # ---------------------------------------------------------------- tails
    def _tail(b):
        m, o, p = b.m, b.o, b.p; g = o.get; t = g('tail', ('stub', 1.)); kind, k = t[0], t[1]; x, y = g('tbase', (-6., 2.)); A = b.H + b.R @ V(x, y, 0); sw = p['tail'] * g('swing', 1.); up = p['tlift']; b.TA = A
        def pts(L, angs, sway): out = [A]; c = A; [out.append(c := c + V(-math.cos(math.radians(a + up)) * l, math.sin(math.radians(a + up)) * l, sway * (i + 1) * .5)) for i, (l, a) in enumerate(zip(L, angs))]; return out
        if kind == 'stub': m.limb(b.g, A, A + V(-2.0 * k, .4 * k + up * .05, sw * .5), 1.5 * k, 1.0 * k, 'hide', k=1.2); m.paint(b.g, A + V(-2.2 * k, -.8 * k, 0), (1.8 * k, 1.2 * k, 1.4 * k), 'under')
        elif kind == 'puff': m.ball(b.g, A + V(-1.2 * k, .4 * k, sw * .3), (2.2 * k, 2.1 * k, 2.1 * k), 'under', k=.8)
        elif kind == 'brush':                                       # a fox's, a wolf's: thin at the root, full, and to a point
            L = t[2] if len(t) > 2 else (4., 4., 4., 3.); a = t[3] if len(t) > 3 else (-10, 5, 15, 25); q = pts([l * k for l in L], a, sw * 1.4); m.chain(b.g, q, [1.4 * k, 2.4 * k, 2.9 * k, 2.4 * k, .7 * k][:len(q)], 'hide', k=1.6, kin=1.8); m.paintlimb(b.g, lerp(q[-2], q[-1], .1), q[-1] + (q[-1] - q[-2]) * .4, 3.6 * k, 2.6 * k, 'tip')
        elif kind == 'whip': q = pts([3. * k, 3. * k, 3. * k, 2.5 * k], t[3] if len(t) > 3 else (-50, -75, -85, -60), sw * 1.2); m.chain(b.g, q, [1.2 * k, .8 * k, .7 * k, .6 * k, .6 * k], 'hide', k=1.4, kin=.6); m.ball(b.g, q[-1] + V(-.3, -.6, 0), (1.3 * k, 2.0 * k, 1.2 * k), 'tuft', k=.7)
        elif kind == 'thick':                                       # a lizard's: as wide as the hips, tapering to the ground
            L = t[2] if len(t) > 2 else (5., 5., 5., 5., 4.); a = t[3] if len(t) > 3 else (-25, -18, -6, 6, 14); q = pts([l * k for l in L], a, sw * 2.2); n = len(q) - 1; r0 = t[4] if len(t) > 4 else 3.2; m.chain(b.g, q, [max(.5, r0 * k * (1 - i / (n + .35)) ** .9) for i in range(n + 1)], 'hide', k=3.0, kin=1.6); b.tailpts = q
        elif kind == 'flow':                                        # a horse's: long hair
            q = pts([3. * k, 4. * k, 4.5 * k, 4. * k], (-20, -55, -72, -60), sw * 1.6); m.chain(b.g, q, [1.4 * k, 2.2 * k, 2.4 * k, 1.8 * k, .5], 'mane', k=1.2, kin=1.4)
        elif kind == 'none': pass


# ==================================================================== things more than one of them has
def antlers(b, h=11., n=3, mat='horn', r=1.0, at=(-.2, 2.6, 1.5), spread=1.0, tips=None, back=.35, tine=.42):
    """Two antlers: each a beam that goes back and out, then up and forward, its tines standing on the front of it."""
    m = b.m; m.on(b.HU); tf = b.HU.R.T @ b.HF.R                       # (they stand up from the head however low it is carried)
    for s in (1, -1):
        g = m.group(); A = tf @ V(at[0], at[1], at[2] * s); P = [A]; N = 6
        for i in range(1, N + 1): u = i / N; P.append(A + V(-h * back * math.sin(u * math.pi * .86), h * u, s * spread * h * .52 * math.sin(u * math.pi * .55)))
        m.chain(g, P, [r * (1 - .55 * i / N) for i in range(N + 1)], mat, kin=.4)
        for i in range(n):
            u = (.18 + .68 * i / max(1, n - 1)); q = u * N; a = int(q); c = lerp(P[a], P[min(N, a + 1)], q - a); L = h * tine * (1 - .22 * i); mid = c + V(L * .62, L * .22, s * .25 * L); e = mid + V(L * .20, L * .62, 0); m.chain(g, [c, mid, e], [r * .72, r * .6, r * .34], mat, kin=.3)
            if tips: tips(m, e, s)
        if tips: tips(m, P[-1], s)
    m.on(None)
def curls(b, R=4.2, w=1.7, mat='horn', at=(-.2, 1.6, 2.4), turn=400., out=2.0, start=100.):
    """A ram's horns: each a coil beside the head, thick at the root."""
    m = b.m; m.on(b.HF)
    for s in (1, -1):
        g = m.group(); n = 13; P = []; r = []
        for i in range(n + 1): u = i / n; a = math.radians(start + turn * u); q = R * (1 - .62 * u); P.append(V(at[0] - 1.0 + math.cos(a) * q, at[1] - R * .52 + math.sin(a) * q, s * (at[2] + out * u))); r.append(w * (1 - .62 * u))
        m.chain(g, P, r, mat, kin=.25)
        for i in range(1, n, 2): m.shade(g, P[i], (.42, w * 1.4, w * 1.4), -1, R=rot(math.degrees(math.radians(start + turn * i / n)) + 90))
    m.on(None)
def ridge(b, pts, n, h, lean, mat, r=1.1, side=0., k=.4, jitter=.3, seed=3, group=None, tip=.22):
    """A row of spikes, leaves or tufts along a line down the back: pts from the neck to the tail, h how tall (a number, or a function of how far along), lean how far each leans back."""
    m = b.m; g = m.group() if group is None else group; rng = np.random.RandomState(seed); P = spline(pts, n * 3)
    for i in range(n):
        u = (i + .5) / n; c = P[min(len(P) - 1, int(u * (len(P) - 1)))]; H = h(u) if callable(h) else h; H *= 1 + (rng.rand() - .5) * jitter; m.limb(g, c + V(0, -.8, 0), c + V(-lean * (.8 + rng.rand() * .4), H, side * H * .5 + (rng.rand() - .5) * .6), r, tip, mat, k=k)
    return g
def spline(pts, n):
    p = [V(q) for q in pts]; out = []; m = len(p)
    for i in range(n + 1):
        t = i / n * (m - 1); a = min(m - 2, int(t)); f = t - a; p0, p1, p2, p3 = p[max(0, a - 1)], p[a], p[a + 1], p[min(m - 1, a + 2)]; out.append(.5 * ((2 * p1) + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    return out
def back_line(b, dy=0., u0=0., u1=1., n=6, up=1.0):
    """Points along the top of the back, from the neck (0) to the root of the tail (1), on the skin."""
    o = b.o; S, M, H = b.S, b.M, b.H; ch, ba, hi = o['chest'], o['barrel'], o['hips']; P = [b.N[0] + V(0, o.get('nr', (4, 3))[0] * .8, 0), S + V(0, ch[1] + o.get('cy', -1.), 0), M + V(0, ba[1], 0), H + V(0, hi[1] + o.get('hpy', -.6), 0), b.TA + V(.6, .9, 0)]; Q = spline(P, 40); return [Q[int((u0 + (u1 - u0) * i / (n - 1)) * 40)] + V(0, dy, 0) for i in range(n)]
