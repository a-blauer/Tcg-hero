# 1.7.0: the beasts among the enemies, painted with the same kit as the goblins (art170_kit2.py): each kind of body has a plan of its own.
#   python3 art171_beasts.py [names]          install      python3 art171_beasts.py view      /tmp/beasts.png
import math, sys
from art170_kit2 import *
W = 80; G = 62; OX, OY = 8, 16
def fig(): return Fig(W, OX, OY)
ACT = [None]      # 1.17.0: 'up' or 'hit' while a blow is painted from the front or from behind (art270_walk.py); None for standing and walking
def AP(): return {'up': dict(up=1, jaw=1.4), 'hit': dict(hit=1, jaw=2.6)}.get(ACT[0], {})
def P(**k): d = dict(ph=None, bob=0, dx=0, jaw=0, up=0, hit=0, shut=0, sw=0); d.update(k); return d
def side_poses():
    return [P(), P(bob=1, sw=.5)] + [P(ph=i, bob=(0, -1, 0, -1)[i], sw=(1, 0, -1, 0)[i]) for i in range(4)] + [P(up=.6, dx=-2, bob=1, jaw=1), P(hit=1, dx=6, jaw=3), P(dx=-4, bob=1, shut=1, jaw=1.4, sw=-1.4), P(up=1, dx=-4, bob=2, jaw=2), P(hit=.5, dx=3, bob=1, jaw=1)]
def eye(f, x, y, c='petal_yellow', p=None, big=False):
    if p and p['shut']: f.line((x - 1, y), (x + 1, y), 'ink:0'); return
    f.px(x, y, c + ':4'); f.px(x + 1, y, c + ':3')
    if big: f.px(x, y + 1, c + ':3'); f.px(x + 1, y + 1, 'ink:0')
def teeth(f, x0, x1, y, n, d=1):
    for i in range(n): x = x0 + (x1 - x0) * i / max(1, n - 1); f.px(x, y, 'petal_white:4'); f.px(x, y + d, 'petal_white:3')
LEGS = [((3, 0), (-3, 0)), ((0, 2.6), (0, 0)), ((-3, 0), (3, 0)), ((0, 0), (0, 2.6))]

# ------------------------------------------------------------------ on four legs
def quad(p, o):
    f = fig(); L_ = o.get('leg', 12); B = o.get('body', 7.4); ln = o.get('long', 11); c = o['col']; x = 31 + p['dx'] * .7; y = G - L_ - B * .55 + p['bob'] + p['up'] * 1.5 - p['hit']; far_ = o.get('fcol', [c + ':%d' % i if isinstance(c, str) else c[i] for i in (0, 0, 1, 2, 2)]); th = o.get('thin', 1.)
    ra, rf = (x - ln, y + (1 if not p['hit'] else -1)), (x + ln * .82, y - o.get('hump', 2) + p['up'] * 2.4)
    ph = LEGS[p['ph']] if p['ph'] is not None else ((2, 0), (-1, 0)); st = p['hit'] * 6; cr = p['up'] * 2
    def leg(at, ft, col, hind):
        top = (at[0], at[1] + B * .3); foot = (at[0] + ft[0] + (-st if hind else st) + (0 if hind else cr), G - 2 - ft[1]); kn = knee(top, foot, L_ * .62, L_ * .62, 1 if hind else -1); f.limb(top, kn, 3.7 * th, 2.3 * th, col); f.limb(kn, (foot[0], foot[1] - .6), 2.1 * th, 1.7 * th, col); f.ball((foot[0] + 1, foot[1]), 2.7, 1.8, o.get('paw', col), cut=lambda u, v: v < 1.4)
    leg((ra[0] + 3, ra[1]), ph[1], far_, True); leg((rf[0] - 1, rf[1] + 1), ph[0], far_, False)
    # the tail
    t = o.get('tail', 'whip'); b = (ra[0] - B * .7, ra[1] - 2); s = p['sw'] * 2 - p['hit'] * 3
    if t == 'whip': f.limb(b, (b[0] - 7, b[1] + 3 + s), 1.8 * th, 1.3 * th, c); f.limb((b[0] - 7, b[1] + 3 + s), (b[0] - 12, b[1] + 1 + s * 1.6), 1.3 * th, .8, c)
    if t == 'brush': f.limb(b, (b[0] - 7, b[1] + 4 + s), 2.2, 3.0, o['mane']); f.limb((b[0] - 7, b[1] + 4 + s), (b[0] - 11, b[1] + 8 + s), 3.0, 1.2, o['mane'])
    if t == 'fire': f.limb(b, (b[0] - 6, b[1] - 4 + s), 2, 1.6, c); flame(f, (b[0] - 7, b[1] - 5 + s), 6.4, p['sw'])
    if t == 'stub': f.limb(b, (b[0] - 3, b[1] - 3 + s), 2, 1.2, c)
    # the trunk of it
    if o.get('bones'):
        f.limb((ra[0], ra[1] - 1), (rf[0], rf[1] - 1), 2.0, 2.4, c); f.ball(ra, 4.4, 4.6, c); f.ball((ra[0] + .4, ra[1] + .8), 1.8, 1.8, 'ink', edge=False)
        for i in range(5): q = ra[0] + 5 + i * (rf[0] - ra[0] - 4) / 5; f.limb((q, ra[1] - 1 - i * .3), (q + 1.6, ra[1] + 8 - abs(i - 3) * 1.1), 1.2, .9, c)
        f.ball((rf[0], rf[1] + 1), 4.2, 5.2, c)
    else: f.limb(ra, rf, B * o.get('rump', .92), B * o.get('chest', 1.06), c); o.get('belly') and f.limb((ra[0] + 2, ra[1] + B * .62), (rf[0] - 1, rf[1] + B * .8), 2.6, 3.2, o['belly'], edge=False)
    leg(ra, ph[0], c, True); leg((rf[0] + 1, rf[1] + 1), ph[1], c, False)
    if o.get('spots'): [f.ball((ra[0] + a, ra[1] + b_), 1.5, 1.2, o['spots'], edge=False) for a, b_ in ((-3, -3), (1, 0), (5, -4), (9, -1), (13, -4), (-1, 4))]
    if o.get('cracks'): [f.line((ra[0] + a, ra[1] + b_), (ra[0] + a + 3, ra[1] + b_ + d), 'fire:3') or f.px(ra[0] + a + 1, ra[1] + b_ + d * .5, 'fire:4') for a, b_, d in ((-3, -2, 3), (2, 1, -3), (7, -3, 4), (12, 0, 3), (16, -4, 3))]
    if o.get('plates'): [f.plate([(ra[0] + a, ra[1] - 5), (ra[0] + a + 3, ra[1] - 8.5), (ra[0] + a + 7, ra[1] - 5.5), (ra[0] + a + 3.4, ra[1] - 1)], o['plates'], n=(-.1, -.3)) for a in (-3, 4, 11)]
    # neck, mane and head
    hx, hy = rf[0] + o.get('neck', 8) + p['hit'] * 2 - p['up'] * 2, rf[1] - o.get('nh', 5) + p['up'] * 4 + p['hit'] * 2 + (2 if p['shut'] else 0); f.limb(rf, (hx - 1, hy + 1), B * .74 * th, 4.2 * th, c)
    m = o.get('mane')
    if m and t != 'fire':
        for i in range(o.get('spikes', 7)): u = i / (o.get('spikes', 7) - 1); q = (hx - 3 + (ra[0] - hx + 6) * u, hy - 4 + (ra[1] - B * .8 - hy + 4) * min(1, u * 1.5)); h_ = o.get('mh', 6) * (1 - .55 * u) + p['up'] * 2; f.plate([(q[0] - 2.6, q[1] + 2.4), (q[0] - 3.6 - p['hit'] * 1.4, q[1] - h_), (q[0] + 2, q[1] + 1.6)], m, n=(-.25, -.3))
    if m and t == 'fire': [flame(f, (hx - 4 - i * 4.4, hy - 3 + i * 1.7), 5.6 - i * .7, p['sw'] + i) for i in range(3)]
    e = o.get('ear', 5); er = p['up'] * 1.5 + (3 if p['shut'] else 0)
    if e: f.plate([(hx - 3.2, hy - 2), (hx - 3.6 - er, hy - 3 - e + er * .6), (hx + .4, hy - 3)], far_, n=(-.1, -.2))
    s_ = o.get('snout', 8); j = p['jaw']; f.limb((hx + 1, hy + 2.6 + j * .5), (hx + s_ - 1, hy + 3.4 + j * 1.2), 2.6, 1.5, c, bias=-.12)
    if j: f.plate([(hx + 2, hy + 1), (hx + s_ + 1, hy + 1), (hx + s_ - 1, hy + 2.4 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:2'], edge=False); teeth(f, hx + 4, hx + s_, hy + 1.4, 3)
    f.ball((hx, hy), 4.8, 4.4, c); f.limb((hx + 2, hy + .4), (hx + s_, hy + 1), 3.2, o.get('nose', 2.0), o.get('muzzle', c), bias=.06); f.px(hx + s_ + 1, hy, 'ink:0'); f.px(hx + s_ + 1, hy + 1, 'ink:0')
    if o.get('bones'): f.ball((hx + 1.4, hy - .6), 1.9, 1.9, 'ink', edge=False); f.px(hx + 1.4, hy - .6, o['eye'] + ':4'); teeth(f, hx + 3, hx + s_, hy + 2.6, 4)
    else: f.line((hx + 0, hy - 2), (hx + 3, hy - 1.2), (c + ':0') if isinstance(c, str) else c[0]); eye(f, hx + 1, hy - 1, o.get('eye', 'petal_yellow'), p)
    if e: f.plate([(hx - 2, hy - 2.6), (hx - 1.4 - er, hy - 4.4 - e + er * .6), (hx + 2, hy - 3.4)], c, n=(-.1, -.2))
    if o.get('tusk'): f.limb((hx + s_ - 2.4, hy + 3), (hx + s_ + 1.6, hy - 2.6), 1.4, .5, 'marble'); f.limb((hx + s_ - 5, hy + 3), (hx + s_ - 3.4, hy - .6), 1.1, .5, 'marble')
    return f.done()
def flame(f, at, r, s=0):
    x, y = at
    for z, i in ((1, 1), (.76, 2), (.5, 3), (.26, 4)): f.plate([(x + r * .8 * z, y + r * .5 * z), (x + r * .5 * z, y - r * .5 * z), (x - r * .1, y - r * 1.5 * z - s), (x - r * .5 * z, y - r * .4 * z), (x - r * 1.1 * z, y - r * .9 * z), (x - r * .8 * z, y + r * .5 * z), (x, y + r * .8 * z)], ['fire:%d' % i] * 5, edge=False)
def quadf(o, back, st):
    f = fig(); c = o['col']; B = o.get('body', 7.4); L_ = o.get('leg', 12); x = 32; y = G - L_ - B * .5; th = o.get('thin', 1.)
    r5 = lambda q: [q + ':%d' % round(i * (len(RAMPS[q]) - 1) / 4) for i in range(5)] if isinstance(q, str) else q; dk = lambda q: [r5(q)[i] for i in (0, 0, 1, 2, 2)]
    D = o.get('long', 9) * .55; w2 = B * o.get('rump', 1.) * .94      # 1.17.0: the rest of the animal behind: its far end higher up, and the far legs outside the near ones (it was a ball on two legs)
    for s in (-1, 1): lf = 1.4 if s == -st else 0; q = (x + s * (5 + 2.2 * th), G - 3 - D * .44 - lf); f.limb((x + s * 4.6, y - 1), q, 2.6 * th, 1.8 * th, dk(c)); f.ball((q[0] + s * .3, q[1] + 1), 2.3, 1.6, dk(o.get('paw', c)), cut=lambda u, v: v < 1.4)
    f.ball((x, y - D), w2, w2 * .96, c); f.limb((x, y - D), (x, y), w2 * .97, B, c, edge=False)
    A = ACT[0]; y += {'up': -3.2, 'hit': 2}.get(A, 0)      # it rears, one paw up; then it comes down on you, jaws first
    for s in (-1, 1): lf = (10 if A == 'up' else 0 if A else 2.2) if s == st else 0; f.limb((x + s * 4.4, y + 2), (x + s * 5, G - 3 - lf), 3 * th, 2 * th, c); f.ball((x + s * 5.2, G - 2 - lf), 2.7, 1.9, o.get('paw', c), cut=lambda u, v: v < 1.4)
    f.ball((x, y), B * 1.02, B * 1.08, c, edge=False)
    if o.get('bones'): [f.line((x - 5, y - 3 + i * 3), (x + 5, y - 3 + i * 3), 'ink:1') for i in range(3)]
    if o.get('cracks'): f.line((x - 4, y - 3), (x + 1, y + 2), 'fire:3'); f.line((x + 1, y + 2), (x + 4, y - 1), 'fire:3')
    m = o.get('mane'); hy = y - o.get('nh', 5) - 1 - (D * .75 if back else 0) + {'up': -3.6, 'hit': 3 if back else 5.4}.get(A, 0); Z = 1.24 if A == 'hit' and not back else 1
    if m and o.get('tail') != 'fire': [f.plate([(x + d - 2.4, hy - 1), (x + d * 1.3, hy - 4 - o.get('mh', 6) * (1 - abs(d) / 9)), (x + d + 2.4, hy - 1)], m, n=(0, -.3)) for d in (-6, -3, 0, 3, 6)]
    if m and o.get('tail') == 'fire': [flame(f, (x + d, hy - 3), 5.4, st) for d in (-4, 4, 0)]
    if back:
        t = o.get('tail', 'whip'); f.ball((x + st * .6, hy - 1), 4.8, 4.4, c); f.limb((x + st * .4, hy + 2), (x, y - D), 4.2, w2 * .9, c); f.limb((x, y - D * .8), (x, y - 1), w2 * .94, B * .94, c, edge=False); o.get('bones') and [f.line((x, y - 7 + i * 3), (x, y - 6 + i * 3), 'ink:1') for i in range(4)]; t == 'fire' and flame(f, (x, y - 9), 6, st); t in ('whip', 'stub') and f.limb((x, y - 4), (x + 2 * st, y + 5), 1.8, 1, c); t == 'brush' and f.limb((x, y - 4), (x + 2 * st, y + 6), 2.6, 2.2, m)
        [f.plate([(x + s * 1.6, hy - 1), (x + s * 5, hy - 4 - o.get('ear', 5)), (x + s * 6, hy)], c, n=(0, -.2)) for s in (-1, 1) if o.get('ear', 5)]
    else:
        [f.plate([(x + s * 1.6, hy - 2), (x + s * 5, hy - 5 - o.get('ear', 5)), (x + s * 6, hy)], c, n=(0, -.2)) for s in (-1, 1) if o.get('ear', 5)]
        f.ball((x, hy + 1), 5.6 * Z, 5 * Z, c); A and f.ball((x, hy + 7), 3.4 * Z, 2.6 * Z, o.get('muzzle', c), bias=-.1); f.ball((x, hy + 4), 3.6 * Z, 3 * Z, o.get('muzzle', c), bias=.08); f.px(x - 1, hy + 3, 'ink:0'); f.px(x, hy + 3, 'ink:0')
        if not A: f.line((x - 2, hy + 6), (x + 2, hy + 6), 'ink:0')
        else: j = 2 if A == 'up' else 3.4; f.plate([(x - 3 * Z, hy + 5), (x + 2.6 * Z, hy + 5), (x + 2 * Z, hy + 5.6 + j), (x - 2.4 * Z, hy + 5.6 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:1'], edge=False); [f.px(x + s * 2.2 * Z - .5, hy + 5 + i, 'petal_white:4') for s in (-1, 1) for i in (0, 1)]
        for s in (-1, 1): o.get('bones') and f.ball((x + s * 2.8, hy), 1.7, 1.8, 'ink', edge=False); eye(f, x + s * 2.8 - .5, hy, o.get('eye', 'petal_yellow'))
        if o.get('tusk'): [f.limb((x + s * 3, hy + 6), (x + s * 5.4, hy + 1), 1.3, .5, 'marble') for s in (-1, 1)]
    return f.done()

# ------------------------------------------------------------------ on six legs, eight, or with claws
def beetle(p):
    f = fig(); x, y = 25 + p['dx'] * .5, 53 + p['bob'] * .5; C = ['ink:0', 'cloth_navy:1', 'cloth_navy:2', 'water:5', 'magic_teal:3']; roll = (0 if p['ph'] is None else p['ph']) - p['up'] * 2 + p['hit'] * 2; bx = x + 20 + p['hit'] * 10 - p['up'] * 5; by = G - 9      # 1.22.0: it pulls the ball back under it and rears up over it, horn high; then it shoves
    f.ball((bx, by), 8.6, 8.4, 'dirt'); [f.px(*pol((bx, by), a + roll * 24, 5), 'dirt:%d' % (1 if i % 2 else 6)) for i, a in enumerate(range(0, 360, 45))]; [f.px(*pol((bx, by), a - roll * 24, 2.4), 'straw:3') for a in (20, 150, 260)]
    for i, a in enumerate((-7, 0, 7)): k = ((roll + i) % 2) * 1.6 if p['ph'] is not None else 0; q = (x + a + 2, y + 1); f.limb(q, (q[0] + 3, y + 5), 1.4, 1, C); f.limb((q[0] + 3, y + 5), (q[0] + 1, G - 1 - k), 1, .6, C)
    f.ball((x, y - 1 - p['up'] * 3), 10.4, 7.6, C); f.line((x - 9, y + 1 - p['up'] * 2), (x + 6, y - 4 - p['up'] * 5), 'ink:0'); f.line((x - 7, y - 5 - p['up'] * 3), (x + 1, y - 7 - p['up'] * 4), 'magic_teal:4')
    hx = x + 9 + p['hit'] * 4 - p['up'] * 2; hy = y - p['up'] * 8 + p['hit'] * 2; f.ball((hx, hy), 5, 4.6, C); f.limb((hx + 2, hy - 2), (hx + 6 + p['hit'] * 5, hy - 9 - p['up'] * 3 + p['hit'] * 5), 1.7, .7, 'brass'); f.limb((hx + 3, hy + 3), (hx + 8, hy + 3 - p['jaw']), 1.4, .6, 'brass'); eye(f, hx + 2, hy - 1, 'fire', p); f.limb((hx, hy + 3), (hx + 6, hy + 6 - p['up'] * 4), 1.3, .8, C); return f.done()
def beetlef(back, st):
    f = fig(); x, y = 32, 51; C = ['ink:0', 'cloth_navy:1', 'cloth_navy:2', 'water:5', 'magic_teal:3']; A = ACT[0]; y += {'up': -2.6, 'hit': 1.4}.get(A, 0)
    for s in (-1, 1): [f.limb((x + s * 5, y + a), (x + s * (12 - i), y + a + 4 + ((i + (s > 0) + st) % 2)), 1.3, .7, C) for i, a in enumerate((-2, 2, 5))]
    f.ball((x, y), 9.4, 8.6, C); back and f.line((x, y - 8), (x, y + 7), 'ink:0'); f.line((x - 6, y - 5), (x - 2, y - 7), 'magic_teal:4')
    if not back: f.ball((x, y + 3), 5.4, 4.6, C); f.limb((x, y), (x, y - (9 if not A else 13)), 1.8, .8, 'brass') if A != 'hit' else f.limb((x, y + 2), (x, y + 10), 2.4, 1, 'brass'); [eye(f, x + s * 2.6 - .5, y + 3, 'fire') for s in (-1, 1)]; A or f.ball((x, G - 5), 5.6, 4.6, 'dirt')
    return f.done()
# 1.18.1: the crab, the gulper and the stalker keep a blow off with their own bodies (each used to carry a round shield in front of it). GUARD[0] is False
# while the same pictures are painted with that guard broken: sheets of their own, <name>_open (src/foe_habit.gd says when they are shown).
GUARD = [True]
def guards(p): return GUARD[0] and not (p['up'] or p['hit'] or p['shut'])
def opened(fn):
    def go():
        GUARD[0] = False
        try: return fn()
        finally: GUARD[0] = True
    return go
CLAW = ['cloth_red:0', 'cloth_red:1', 'cloth_red:3', 'cloth_red:4', 'cloth_orange:4']      # a shade lighter than the rest of it, so it stands out in front
def bigclaw(f, at, a, r, C):
    """The crab's big claw, shut and held flat to whoever comes, as broad as a door: a ridge of knobs along its edge, barnacles on it."""
    u = lambda d, s: pol(pol(at, a, d * r), a + 90, s * r)
    for k in range(5): f.ball(u(-.35 + k * .44, -1.0 + abs(k - 1.6) * .07), 1.7, 1.6, C)
    f.ball(u(.45, 0), r * 1.2, r * .96, C, rot=math.radians(a))
    f.plate([u(1.1, .92), u(1.8, .86), u(2.34, .46), u(2.5, .10), u(1.9, .06), u(1.2, .12)], C, n=(.1, .1), bias=-.10)
    f.plate([u(1.05, -.95), u(1.9, -.90), u(2.56, -.36), u(2.66, .02), u(1.9, -.02), u(1.2, .06)], C, n=(-.2, -.3), bias=.05)
    f.line(u(1.25, .06), u(2.45, .05), 'cloth_red:0')
    for d, t, q in ((.15, .30, 1.7), (.75, -.34, 1.9), (.95, .40, 1.4)): f.ball(u(d, t), q, q * .9, 'fur_cream'); f.px(*u(d, t), 'fur_cream:0')
def crab(p, back=False, front_=False, st=0):
    f = fig(); g = guards(p); two = back or front_; x, y = 31 + p['dx'] - (3 if g and not two else 0), 49 + p['bob'] - p['up'] * 2; C = 'cloth_red'; ph = p['ph']
    def big():
        if g and front_: f.limb((x + 9, y), (x + 10, y + 8), 2.8, 2.6, C); bigclaw(f, (x + 2.2, y + 7.6), -92, 7.8, CLAW)
        elif g and back: f.limb((x + 9, y - 1), (x + 10, y - 6), 2.8, 2.5, C); bigclaw(f, (x + 1.6, y + 1), -88, 8.0, CLAW)
        elif g: f.limb((x + 7, y + 1), (x + 13, y + 7), 2.8, 2.6, C); bigclaw(f, (x + 14.5, y + 5.6), -86, 8.6, CLAW)
        elif not GUARD[0] and not (p['up'] or p['hit']):              # it hangs open, cracked, and drags along the ground
            a = 24 if two else 12; e = (x + 13, y + 6 - p['sw'] * .5); f.limb((x + 9, y), e, 2.6, 2.2, C); claw(f, e, a, 7.2, 4.4, CLAW); q = pol(e, a, 6); [f.line((q[0] + i, q[1] - 5 + j), (q[0] + i + k, q[1] - 5 + j + 3), 'fur_cream:4') for i, j, k in ((0, 0, -2), (-2, 3, 3), (1, 6, -2))]
        else:
            a = -62 - p['up'] * 50 + p['hit'] * 84; e = (x + 13 - p['hit'] * 1 - p['up'] * 5, y - 7 - p['up'] * 6 + p['hit'] * 5)
            if two and p['hit']: a = 82 if front_ else -84; e = (x + 8, y - 1) if front_ else (x + 9, y - 9)
            f.limb((x + 9, y - 1), e, 2.8, 2.5, C); claw(f, e, a, 8.2, p['jaw'] + 1.4, CLAW)
    if back: big()
    for s in (-1, 1):
        for i, a in enumerate((10, 14, 17)): k = 0 if ph is None else ((ph + i + (s > 0)) % 2) * 2.4; kn = (x + s * a * .8, y - 3 + i * 1.5); f.limb((x + s * 7, y + 2), kn, 1.7, 1.3, C); f.limb(kn, (x + s * (a + 1), G - 1 - k), 1.3, .6, C)
    sm = (x - 12, y - 4 + p['sw']); f.limb((x - 8, y), sm, 2, 1.8, C); claw(f, sm, -110, 4.2, 1, C); f.ball((x, y), 12.4, 8.2, C); back or f.ball((x, y + 4), 9.4, 3.6, 'fur_cream', edge=False, bias=-.1); [f.ball((x + a, y + b), 1.4, 1.1, 'cloth_orange', edge=False) for a, b in ((-6, -4), (-1, -6), (5, -4), (8, -1))]
    if not back:
        for s in (-1, 1): e = (x + s * 3 + 1.5, y - 11 + p['up']); f.limb((x + s * 3 + 1, y - 6), e, 1.2, 1.2, C); f.ball(e, 2.3, 2.3, 'petal_white'); f.px(e[0] + .6, e[1], 'ink:0') if not p['shut'] else f.line((e[0] - 1, e[1]), (e[0] + 1, e[1]), 'ink:0')
        f.line((x - 1, y + 2), (x + 5, y + 2), 'ink:0'); [f.px(x + a, y + 3, 'petal_white:4') for a in (0, 4)]
        big()
    else: [f.line((x + a, y - 5 + abs(a) * .3), (x + a * 1.15, y + 5), 'cloth_red:1') for a in (-5, 0, 5)]      # the seams of its shell
    return f.done()
def claw(f, at, a, r, gap, C): c = pol(at, a, r * .8); f.ball(c, r, r * .74, C, rot=math.radians(a)); u = lambda d, s: pol(pol(at, a, d), a + 90, s); f.plate([u(r, -r * .7), u(r * 2.1, -r * .62 - gap * .5), u(r * 2.6, -gap * .5), u(r * 1.5, -.3 - gap * .2)], C, n=(-.2, -.3)); f.plate([u(r, r * .7), u(r * 2.0, r * .5 + gap * .5), u(r * 2.4, .8 + gap * .5), u(r * 1.5, .3 + gap * .2)], C, n=(0, 0), bias=-.1); f.line(u(r * 1.6, -1 - gap * .3), u(r * 2.3, -1 - gap * .5), 'fur_cream:4')
def shard(f, b, h, l, w=2.7, K='crystal_blue'):
    """One crystal: its foot at b, h tall, leaning l at the top; a bright edge on its left face, its right one in shade."""
    f.plate([(b[0] - w, b[1]), (b[0] - w * .92 + l * .62, b[1] - h * .72), (b[0] + l, b[1] - h), (b[0] + w * .95 + l * .6, b[1] - h * .66), (b[0] + w, b[1])], K, n=(-.15, -.2), curve=.8)
    f.line((b[0] - w * .35 + l * .1, b[1] - 1), (b[0] - w * .30 + l * .66, b[1] - h * .74), 'crystal_blue:4'); f.px(b[0] + l, b[1] - h + 1, 'crystal_blue:4')
def scorpion(p, back=False, front_=False):
    f = fig(); g = guards(p); x, y = 29 + p['dx'] - (4 if g and not (back or front_) else 0), 51 + p['bob']; C = ['ground_crystal:0', 'ground_crystal:2', 'ground_crystal:4', 'ground_crystal:5', 'ground_crystal:7']; K = 'crystal_blue'; ph = p['ph']; two = back or front_; calm = not (p['up'] or p['hit'])
    def wall(up=0):      # what it has grown on its pincers, held up edge to edge
        for d, h, l in ((-13, 13, -4), (13, 13, 4), (-7.4, 19, -2), (7.4, 19, 2), (0, 24, 0)): shard(f, (x + d, y + 9 - up), h, l, 4.0)
    if back and g: X = x; x += 3; wall(7); x = X
    for b in ((0,) if two else (1, 0)):
        for i, a in enumerate((-10, -3, 4, 10)):
            k = 0 if ph is None else ((ph + i + b) % 2) * 2.4
            if two: [(f.limb((x + 3 + s * 4, y), (x + 3 + s * (10 + i * 1.6), y - 3 + i), 1.4, 1.1, C), f.limb((x + 3 + s * (10 + i * 1.6), y - 3 + i), (x + 3 + s * (12 + i * 1.6), G - 1 - k), 1.1, .6, C)) for s in (-1, 1)]
            else: f.limb((x + a * .7, y + 1), (x + a + b * 2, y - 3), 1.4, 1.1, C); f.limb((x + a + b * 2, y - 3), (x + a * 1.2 + b * 3, G - 1 - k), 1.1, .6, C)
    if two: x += 3
    T = [(x - (0 if two else 10), y - 1)]; a = -150 if not two else -90; h_ = p['hit']; u = p['up']
    for i in range(6): T.append(pol(T[-1], a, 6.2 - i * .3)); a += (34 - h_ * 9 + u * 5) if not two else 0
    if two: T = [(x, y - 2 - i * (5 + u * .7 - (h_ * 2.2 if front_ else 0))) for i in range(6)]
    for i in range(len(T) - 1): f.ball(T[i], 4.2 - i * .42, 3.8 - i * .4, C)
    s = T[-2]; e = pol(s, (a - 30) if not two else -90, 9); f.plate([pol(s, a + 60 if not two else 180, 3), e, pol(s, a - 120 if not two else 0, 3)], K, n=(-.2, -.3)); f.ball(s, 3, 2.8, K)
    f.ball((x, y), 11 if not two else 9, 6.4, C)
    for q in ((-7, -4, 6), (-1, -5, 9), (5, -4, 6)): f.plate([(x + q[0] - 2.4, y + q[1] + 1), (x + q[0] - .6, y + q[1] - q[2]), (x + q[0] + 2.2, y + q[1] + 1)], K, n=(-.2, -.3)); f.line((x + q[0] - .6, y + q[1] - q[2] + 1), (x + q[0] - 1, y + q[1]), 'crystal_blue:4')
    def stubs(at, d=1):      # what is left of the wall on a pincer: short while it strikes, snapped off once it is broken
        for q, h in ((-3, 5 if GUARD[0] else 3), (1, 7 if GUARD[0] else 4), (4.6, 4 if GUARD[0] else 2)): shard(f, (at[0] + q * d, at[1] - 1.6), h, .8 * d, 1.7)
    if two:
        for s_ in (-1, 1):
            if g: e = (x + s_ * 13, y + 5); f.limb((x + s_ * 7, y), e, 2, 1.8, C); back or claw(f, e, -90 - s_ * 34, 4.8, .6, C); continue
            e = (x + s_ * (13 - h_ * 5), y - 1 - u * 6 + (h_ * 5 if front_ else -h_ * 6)) if GUARD[0] or not calm else (x + s_ * 14, y + 5); f.limb((x + s_ * 7, y), e, 2, 1.8, C); an = (-90 + s_ * 20) if not (h_ and front_) else (90 - s_ * 14)
            if not GUARD[0] and calm: an = 90 - s_ * 40
            claw(f, e, an, 4.8 if not h_ else 5.6, 1.4 + p['jaw'], C); (h_ and front_) or stubs((e[0] - 1, e[1] - (3 if calm and GUARD[0] else 1)), 1)
        if g and front_: wall()
        not back and [(eye(f, x + s_ * 2.4 - .5, y - (4 if g else 0), 'magic_teal'), g and f.px(x + s_ * 2.4 - .5, y - 5, 'magic_teal:4')) for s_ in (-1, 1)]
    else:
        hx = x + 10; f.ball((hx, y - .4), 4.8, 4, C); eye(f, hx + 1, y - 2, 'magic_teal', p)
        if g:
            e = (hx + 7, y + 4); f.limb((hx + 1, y + 1), e, 2.2, 1.9, C)
            for d, h, l in ((17.5, 13, 3.4), (13, 20, 1.8), (8, 24, .4)): shard(f, (hx + d, y + 10), h, l, 3.6)
            claw(f, e, 14, 5.0, .6, C)
        elif GUARD[0] or not calm: e = (hx + 7 + h_ * 4 - u * 2, y - 2 - u * 3); f.limb((hx + 1, y + 1), e, 2.2, 1.9, C); claw(f, e, -8 - u * 20, 5.4, 1.2 + p['jaw'], C); stubs(pol(e, -8 - u * 20, 5))
        else: e = (hx + 7, y + 5); f.limb((hx + 1, y + 1), e, 2.2, 1.9, C); claw(f, e, 22, 5.4, 3, C); stubs(pol(e, 10, 4))
    return f.done()

# ------------------------------------------------------------------ great walkers: a hulk with arms to the ground
def hulk(p, o):
    f = fig(); c = o['col']; B = o.get('B', 1.); x = 31 + p['dx'] * .6; y = 46 + p['bob'] * .5; ph = LEGS[p['ph']] if p['ph'] is not None else ((3, 0), (-3, 0)); fc = [q for q in (o.get('fcol') or [c + ':%d' % i if isinstance(c, str) else c[i] for i in (0, 0, 1, 2, 2)])]; ln = p['hit'] * 5 - p['up'] * 3
    for ft, col, d in ((ph[1], fc, 3), (ph[0], c, -2)): f.limb((x + d, y), (x + d + ft[0], G - 5 - ft[1]), 5 * B, 4 * B, col); f.ball((x + d + ft[0] + 1.6, G - 2.6 - ft[1]), 5 * B, 3 * B, o.get('foot', col), cut=lambda u, v: v < 2)
    ch = (x + 3 + ln, y - 14 + p['hit'] * 3); sh = (ch[0], ch[1] - 2)
    def arm(back):
        s = -3 if back else 1; col = fc if back else c
        if p['hit'] == 1: h = (sh[0] + 17 + s, G - 7)
        elif p['up']: h = (sh[0] + (2 if p['up'] < 1 else -2) + s * 2, sh[1] - 15)
        elif p['hit']: h = (sh[0] + 13 + s, G - 6)
        else: w = (0 if p['ph'] is None else (3, 0, -3, 0)[p['ph']]) * (-1 if back else 1); h = (sh[0] + 7 + s * 2 + w - (5 if p['shut'] else 0), G - 12 + (0 if back else 1))
        a = (sh[0] + s, sh[1] + 3); e = knee(a, h, 11.4 * B, 11.4 * B, 1 if h[1] > a[1] else -1); f.limb(a, e, 4.8 * B, 4.0 * B, col); f.limb(e, h, 4.2 * B, 4.6 * B, col); f.ball(h, 5.2 * B, 4.8 * B, o.get('fist', col)); return e, h
    arm(True); f.limb((x, y - 1), ch, 8.6 * B, 11 * B, c); o.get('front') and f.ball((ch[0] + 4, ch[1] + 5), 6.4 * B, 8 * B, o['front'], edge=False); o['deco'](f, x, y, ch, p, B, 0)
    o['head'](f, (ch[0] + 7 * B, ch[1] - 9 * B + p['up'] * 1 + p['hit'] * 3), p, 0); e, h = arm(False); o.get('arm') and o['arm'](f, e, h, p); return f.done()
def hulkf(o, back, st):
    f = fig(); c = o['col']; B = o.get('B', 1.); x, y = 32, 46
    for s in (-1, 1): lf = 2.4 if s == st else 0; f.limb((x + s * 5, y), (x + s * 6, G - 5 - lf), 5 * B, 4.2 * B, c); f.ball((x + s * 6.4, G - 2.6 - lf), 5 * B, 3 * B, o.get('foot', c), cut=lambda u, v: v < 2)
    A = ACT[0]; y += {'up': -1, 'hit': 2.4}.get(A, 0); ch = (x, y - 14)
    def arms():      # both fists over its head, then both down on the ground in front of it
        for s in (-1, 1): e, h = ((x + s * 17 * B, ch[1] - 9 * B), (x + s * 10 * B, ch[1] - 21 * B)) if A == 'up' else (((x + s * 14 * B, y - 5), (x + s * 6.4 * B, G - 5)) if not back else ((x + s * 16 * B, ch[1] - 3), (x + s * 13 * B, ch[1] - 12 * B))); f.limb((x + s * 10 * B, ch[1] - 1), e, 4.8 * B, 4.2 * B, c); f.limb(e, h, 4.2 * B, 4.6 * B, c); f.ball(h, 5.4 * B, 5 * B, o.get('fist', c)); o.get('arm') and o['arm'](f, e, h, None)
    if A and (back or A == 'up'): arms()
    for s in ((-1, 1) if not A else ()): e = (x + s * 16 * B, y - 8); h = (x + s * 15 * B, G - 13 + s * st * 1.4); f.limb((x + s * 10 * B, ch[1] - 1), e, 4.8 * B, 4.2 * B, c); f.limb(e, h, 4.2 * B, 4.6 * B, c); f.ball(h, 5.2 * B, 4.8 * B, o.get('fist', c)); o.get('arm') and o['arm'](f, e, h, None)
    f.limb((x, y - 1), ch, 9.4 * B, 12.4 * B, c); o.get('front') and not back and f.ball((x, ch[1] + 6), 8 * B, 8.4 * B, o['front'], edge=False); o['deco'](f, x, y, ch, None, B, 2 if back else 1); o['head'](f, (x, ch[1] - 9 * B + (2 if A == 'hit' else 0)), P(jaw=0 if not A else 2.4), 2 if back else 1); A == 'hit' and not back and arms(); return f.done()
# ------------------------------------------------------------------ with wings, or none and floating
def bird(p, o):
    f = fig(); c = o['col']; x = 30 + p['dx']; y = G - o['leg'] - 8 + p['bob'] - p['up'] * 4; ph = LEGS[p['ph']] if p['ph'] is not None else ((2, 0), (-2, 0)); z = o.get('z', 1.)
    f.plate([(x - 6 * z, y + 1), (x - 17 * z, y + 4 + p['sw']), (x - 16 * z, y + 8 + p['sw']), (x - 5 * z, y + 6)], c, n=(-.1, 0))
    for ft in ph: f.limb((x + 1, y + 6 * z), (x + 1 + ft[0], G - 3 - ft[1] * 1.2 - p['up'] * 4), 1.6, 1.1, o['legc']); [f.line((x + 1 + ft[0], G - 2 - ft[1] - p['up'] * 4), (x + 1 + ft[0] + d, G - 1 - ft[1] - p['up'] * 4), o['legc'] + ':2', False) for d in (-3, 4, 2)]
    f.ball((x, y), 9.4 * z, 7.4 * z, c, rot=-.35); hx, hy = x + o.get('nx', 9) * z + p['hit'] * 4, y - o.get('ny', 9) * z + p['hit'] * 7 + (2 if p['shut'] else 0); f.limb((x + 5 * z, y - 2), (hx - 1, hy + 2), 4 * z, 2.6 * z, o.get('neckc', c)); o.get('ruff') and f.ball((x + 6 * z, y - 4 * z), 5.6 * z, 4 * z, o['ruff'])
    f.ball((hx, hy), 4.6 * z, 4.2 * z, o.get('headc', c)); b = o.get('beak', 7); j = p['jaw']; f.limb((hx + 3 * z, hy + 1.4 + j * .5), (hx + b * z, hy + 2 + j * 1.2), 1.5 * z, .6, o['beakc']); f.limb((hx + 3 * z, hy), (hx + (b + 2) * z, hy + o.get('hook', 1.)), 2.2 * z, .8, o['beakc']); o.get('hook', 1) > 1.5 and f.limb((hx + (b + 2) * z, hy + 1.6), (hx + (b + 1.6) * z, hy + 4.4), 1.1, .5, o['beakc']); eye(f, hx + 1, hy - 1, o.get('eye', 'magic_red'), p)
    if p['up'] or p['hit'] or p['shut']: a = -118 - p['up'] * 14 + p['hit'] * 40; w = [pol((x - 1, y - 3), a + d, r * z) for d, r in ((-34, 13), (-18, 22), (-4, 24), (9, 22), (22, 17))]; f.plate([(x + 4 * z, y - 1)] + w[::-1] + [(x - 6 * z, y + 2)], c, n=(-.25, -.3)); [f.line((x, y - 2), (q[0] * .85 + x * .15, q[1] * .85 + y * .15), (c + ':0') if isinstance(c, str) else c[0]) for q in w[1:4]]
    else: f.plate([(x + 6 * z, y - 4), (x + 5 * z, y + 2), (x - 5 * z, y + 5), (x - 14 * z, y + 5 + p['sw']), (x - 5 * z, y - 4)], c, n=(-.15, -.25)); [f.line((x + (2 - i * 3) * z, y + 0 + i * .6), (x - (6 + i * 3) * z, y + 3 + i * .6), (c + ':1') if isinstance(c, str) else c[1]) for i in range(3)]
    return f.done()
def birdf(o, back, st):
    f = fig(); c = o['col']; z = o.get('z', 1.); x, y = 32, G - o['leg'] - 8
    for s in (-1, 1): lf = 2 if s == st else 0; f.limb((x + s * 3, y + 6 * z), (x + s * 3, G - 3 - lf), 1.6, 1.1, o['legc']); f.line((x + s * 3 - 2, G - 2 - lf), (x + s * 3 + 2, G - 2 - lf), o['legc'] + ':2', False)
    A = ACT[0]; y += {'up': -2, 'hit': 1}.get(A, 0); wg = {None: ((4, -6), (9.4, -2), (8, 9), (4, 5)), 'up': ((4, -6), (13, -17), (18, -19), (17, -9), (12, -2), (6, 2)), 'hit': ((4, -6), (15, -8), (20, -3), (16, 3), (10, 5), (5, 4))}[A]      # the wings thrown up, then beaten forward
    A and [f.plate([(x + s * a * z, y + b * z) for a, b in wg], c, n=(s * .1, -.1)) for s in (-1, 1)]; f.ball((x, y), 7.6 * z, 9 * z, c); A or [f.plate([(x + s * a * z, y + b * z) for a, b in wg], c, n=(s * .1, -.1)) for s in (-1, 1)]; hy = y - (o.get('ny', 9) + 2) * z + {'up': -1.4, 'hit': 4}.get(A, 0); f.limb((x, y - 4), (x, hy + 2), 4 * z, 2.8 * z, o.get('neckc', c)); o.get('ruff') and f.ball((x, y - 6 * z), 6.6 * z, 3.4 * z, o['ruff']); f.ball((x, hy), 4.4 * z, 4.2 * z, o.get('headc', c))
    if not back: f.limb((x, hy + 1), (x, hy + (6 if A != 'hit' else 8.6) * z), 2 * z * (1.2 if A == 'hit' else 1), .8, o['beakc']); A and f.line((x - .5, hy + 3 * z), (x - .5, hy + 5.4 * z), 'cloth_red:1'); [eye(f, x + s * 2.6 - .5, hy - 1, o.get('eye', 'magic_red')) for s in (-1, 1)]
    return f.done()
def ghost(p, back=False, v=0):
    f = fig(); x, y = 32 + p['dx'], 30 + p['bob'] * 1.5 - p['up'] * 2; C = ['water:4', 'ice:1', 'ice:2', 'ice:3', 'foam:2']; w = p['sw'] * 2
    arm = lambda s, h: (f.limb((x + s * 3, y + 5), h, 3, 2, C), [f.line(h, (h[0] + 4, h[1] + d), 'foam:2', False) for d in (-2, 0, 2)])
    if not v: arm(0, (x + 9 + p['hit'] * 8 - p['up'] * 19, y + 5 - p['up'] * 13 + p['hit']))
    f.plate([(x - 8, y - 2), (x - 5, y - 9), (x + 1, y - 11), (x + 7, y - 8), (x + 9, y - 1), (x + 9, y + 12), (x + 6 - w, y + 22), (x + 3 - w, y + 16), (x - 1 - w, y + 25), (x - 4 - w, y + 17), (x - 9 - w * 1.4, y + 22), (x - 10, y + 10)], C, n=(-.05, -.1), curve=.85)
    [f.plate([(x + a - 1.6, y - 9 + abs(a) * .4), (x + a, y - 15 + abs(a) * .5), (x + a + 1.6, y - 9 + abs(a) * .4)], 'ice', n=(-.2, -.3)) for a in (-4, 0, 4)]
    if not back:
        for s in ((-1, 1) if v else (0, 1)): e = x + (s * 3.4 if v else 1 + s * 4.6); f.ball((e, y - 1), 2.0, 2.7 if not p['shut'] else .8, 'ink', edge=False); p['shut'] or f.px(e, y - 1, 'magic_blue:4')
        m = x + (0 if v else 3.4); f.ball((m, y + 5 + p['jaw'] * .5), 1.8, 1.4 + p['jaw'], 'ink', edge=False)
    if not v: arm(1, (x + 11 + p['hit'] * 9 + p['up'] * 2, y + 8 - p['up'] * 19 - p['hit'] * 2))
    else: [(f.limb((x + s * 8, y + 5), (x + s * (13 - p['hit'] * 6), y + 11 - p['up'] * 19 + p['hit'] * 4), 2.6, 1.8, C), [f.line((x + s * (13 - p['hit'] * 6), y + 11 - p['up'] * 19 + p['hit'] * 4), (x + s * (13 - p['hit'] * 6) + d, y + 11 - p['up'] * 23 + p['hit'] * 8), 'foam:2', False) for d in (-2, 0, 2)] if p['up'] or p['hit'] else None) for s in (-1, 1)]
    return f.done()
def prism(p, back=False, v=0):
    f = fig(); x, y = 32 + p['dx'], 31 + p['bob'] * 1.4; C = 'crystal_violet'; r0 = p['sw'] * 12 + p['up'] * 30 + (0 if p['ph'] is None else p['ph'] * 11)
    for i in range(8): a = i * 45 + r0; l = 15 + (i % 2) * 4 + p['up'] * 2 + p['hit'] * 3; t = pol((x, y), a, l); K = C if i % 2 else 'crystal_pink'; f.plate([pol((x, y), a - 22, 8), t, pol((x, y), a + 22, 8)], K, n=(math.cos(math.radians(a)) * .5, math.sin(math.radians(a)) * .5)); f.line(pol((x, y), a - 4, 9), pol(t, a + 180, 2), K + ':4')
    f.ball((x, y), 10, 10, C)
    if back: [f.line((x - 5, y - 3 + i * 3), (x + 5, y - 4 + i * 3), 'crystal_violet:1') for i in range(3)]; return f.done()
    k = p['shut']; f.ball((x + (0 if v else 1), y), 7, 6.6 if not k else 1.6, 'petal_white'); 
    if not k: q = x + (0 if v else 2.4) + p['hit'] * 1.4; f.ball((q, y), 4.2, 4.4, 'magic_teal'); f.ball((q + .4, y), 1.7 + p['up'] * .8, 2.8, 'ink', edge=False); f.px(q - 1.4, y - 2, 'petal_white:4'); f.px(q - .4, y - 2, 'petal_white:4')
    f.plate([(x - 8, y - 3 - p['jaw']), (x, y - 8), (x + 8.6, y - 3 - p['jaw']), (x + 1, y - 5.6 - p['jaw'])], C, n=(0, -.4)); return f.done()
def wisp(p, back=False, v=0):
    f = fig(); x, y = 32 + p['dx'], 34 + p['bob'] * 1.6; s = p['sw'] * 1.6; k = 1 + p['up'] * .16 + p['hit'] * .1
    for z, c in ((1, 'magic_teal:0'), (.84, 'magic_teal:1'), (.66, 'magic_teal:2'), (.44, 'magic_teal:3')): r = 11 * z * k; f.plate([(x + r, y + r * .2), (x + r * .7, y - r * .7), (x + r * .3 + s, y - r * 1.2), (x + r * .1 + s * 1.6, y - r * 2.1), (x - r * .4 + s, y - r * 1.1), (x - r * .9 + s * 1.3, y - r * 1.5), (x - r * .9, y - r * .2), (x - r * .8, y + r * .6), (x, y + r), (x + r * .7, y + r * .7)], [c] * 5, edge=False)
    if not back:
        f.ball((x, y + 1), 6.4, 6, 'marble'); f.ball((x + (1 if not v else 0), y + 6.4 + p['jaw']), 3.6, 2, 'marble', bias=-.1)
        for q in (-1, 1): e = x + (1.4 if not v else 0) + q * 2.7; f.ball((e, y + .6), 1.7, 2 if not p['shut'] else .6, 'ink', edge=False); p['shut'] or f.px(e, y + .6, 'magic_teal:4')
        f.px(x + (1.4 if not v else 0), y + 3.6, 'ink:0'); [f.px(x + a, y + 6, 'ink:1') for a in (-1, 1, 3)]
    [f.ball((x + a + s, y + b - p['bob']), 1.5, 1.4, 'magic_teal') for a, b in ((-14, 4), (13, -8), (10, 10))]; return f.done()

# ------------------------------------------------------------------ without legs, and the rest
def leech(p, v=0):
    f = fig(); C = ['berry:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:3']; x = 31 + p['dx'] * .7; gy = G - 5
    if v: k_ = p['up'] * 4 - p['hit'] * 1; m_ = 1 + p['hit'] * .45; f.ball((x, gy - 3 - k_ * .5), 6.4, 7.6 + k_ * .6, C); f.ball((x, gy + 1), 7, 4, C); q_ = (x, gy - 5 - k_ + p['hit'] * 2); v == 1 and (f.ball(q_, 4.4 * m_, 4.4 * m_, 'berry'), f.ball(q_, 2.6 * m_, 2.6 * m_, 'ink', edge=False), [f.px(*pol(q_, a, 3.4 * m_), 'petal_white:4') for a in range(0, 360, 45)]); return f.done()
    a = 9 if p['ph'] is None else (4, 10, 15, 10)[p['ph']]; a += p['up'] * 8 - p['hit'] * 6; sp = 1 + p['hit'] * .24 - p['up'] * .16; pts = [(x + (-19 + i * 5.4) * sp, gy - a * math.sin(math.pi * i / 7) - (p['up'] * 6 if i > 5 else 0) - i * p['hit'] * .8) for i in range(8)]; R = [2.4, 4, 5.2, 5.8, 5.8, 5.4, 4.8, 4.6]
    for i in range(7): f.limb(pts[i], pts[i + 1], R[i], R[i + 1], C)
    for i in range(1, 7): q = pts[i]; f.line((q[0], q[1] - R[i] + 1), (q[0] - 1, q[1] + R[i] - 1), 'berry:0'); f.px(q[0] + 2, q[1] - R[i] * .5, 'petal_red:4')
    h = pts[-1]; f.ball((h[0] + 2, h[1]), 3.6 + p['jaw'] * .5, 4.8 + p['jaw'] * .5, 'petal_red'); f.ball((h[0] + 3.4, h[1]), 2 + p['jaw'] * .5, 3 + p['jaw'] * .6, 'ink', edge=False); [f.px(h[0] + 3.4 + b, h[1] + d * (1 + p['jaw'] * .16), 'petal_white:4') for b, d in ((-1.6, -2), (1, -3), (1, 3), (-1.6, 2), (2, 0))]; return f.done()
HORN = ['bark_pale:0', 'bark_pale:1', 'bark_pale:2', 'bark_pale:3', 'bark_pale:4']
def scute(f, c, a, r0, r1, w, bias=0.):
    """One plate of the gulper's brow: a rounded tile standing out from c at the angle a, with a groove along it."""
    f.plate([pol(c, a + w * .62, r0), pol(c, a + w * .56, r1 * .90), pol(c, a + w * .2, r1), pol(c, a - w * .2, r1), pol(c, a - w * .56, r1 * .90), pol(c, a - w * .62, r0)], HORN, n=(math.cos(math.radians(a)) * .35 - .05, math.sin(math.radians(a)) * .35), curve=.7, bias=bias)
    f.line(pol(c, a, r0 + 2), pol(c, a, r1 - 3), 'bark_pale:1'); f.line(pol(c, a - w * .2, r0 + 3), pol(c, a - w * .2, r1 - 2.4), 'bark_pale:4')
def gulper(p, v=0):
    f = fig(); C = ['slate:0', 'slate:1', 'slate:2', 'slate:4', 'slate:5']; B_ = 'grass_swamp'; g = guards(p); x = 30 + p['dx']; y = 48 + p['bob'] - p['up'] * 1 - p['hit'] * 3; j = p['jaw']; hop = 0 if p['ph'] is None else (0, 4, 6, 2)[p['ph']]; hop *= .5 if g else 1; y -= hop
    if v:
        x = 32; low = 3 if g else 0
        if v == 2 and g: [scute(f, (x, y + 2), a, 10, 19 - abs(a + 90) * .05, 30) for a in (-138, -42, -114, -66, -90)]
        [f.limb((x + s * 9, y + 3), (x + s * 14, G - 2), 4.6, 2.8, C) for s in (-1, 1)]; f.ball((x, y), 15, 12.6, C); [f.ball((x + s * 9, y - 11 + low * .6), 4.2, 4, C) for s in (-1, 1)]
        if v == 1:
            f.ball((x, y + 3), 12.6, 7.4, 'grass_swamp', edge=False)
            if not g: f.plate([(x - 12, y), (x + 12, y), (x + 9, y + 6), (x - 9, y + 6)], ['ink:0', 'berry:0', 'berry:1', 'berry:1', 'berry:2'], edge=False); teeth(f, x - 10, x + 10, y, 7, 2)
            [(f.ball((x + s * 9, y - 11 + low * .6), 2.6, 2.6, 'petal_yellow'), f.line((x + s * 9 - 1, y - 11 + low * .6), (x + s * 9 + 1, y - 11 + low * .6), 'ink:0')) for s in (-1, 1)]
            if g:      # the brow drawn down over the whole of its face, two rows of plates, the upper over the lower
                for a in (152, 28, 121, 59, 90): scute(f, (x, y - 8), a, 9, 21 - abs(a - 90) * .055, 34, -.10)
                for a in (166, 14, 134, 46, 104, 76): scute(f, (x, y - 9), a, 3, 13.4 + abs(a - 90) * .045, 34, .06)
            elif GUARD[0]: [scute(f, (x, y - 5), a, 6, 14 - abs(a + 90) * .05, 34) for a in (-128, -52, -90)]      # thrown up over its eyes while it bites
            else: [scute(f, (x + d, y - 4), a, 2, 6.5, 44) for d, a in ((-3.4, -104), (3.2, -78))]; f.line((x - 1, y - 9), (x + 1, y - 5), 'ink:0')      # two stumps of them between its eyes
        else: [f.ball((x + a, y + b), 2, 1.5, B_, edge=False) for a, b in ((-7, -4), (0, -7), (6, -3), (-2, 2), (8, 4), (-9, 4))]
        return f.done()
    f.limb((x - 11, y + 4), (x - 17 - p['hit'] * 4, G - 4 - hop), 6, 3, C); f.ball((x - 13, G - 2.4 - hop), 6, 2.4, C, cut=lambda u, w: w < 1.6); f.ball((x - 1, y), 16, 12, C, rot=-.12 if not g else .06)
    [f.ball((x + a, y + b), 2, 1.5, B_, edge=False) for a, b in ((-9, -5), (-3, -8), (-12, 1), (-5, -1))]
    if g:      # its head down and its brow drawn over it: five plates, from its crown to the ground
        f.ball((x + 8, y + 1), 12, 9, C); f.ball((x + 3, y - 8), 4.2, 4, C); f.ball((x + 4.6, y - 8.6), 2.6, 2.6, 'petal_yellow'); f.line((x + 4, y - 8.6), (x + 6, y - 8.6), 'ink:0')
        f.limb((x + 1, y + 7), (x + 4, G - 3 - hop), 3.6, 2.4, C); f.ball((x + 5, G - 2 - hop), 4, 2, C, cut=lambda u, w: w < 1.4)
        for a in (52, 24, -4, -32, -60): scute(f, (x + 7, y + 1), a, 5, 16.6 if a > -40 else 14.4, 36, .02)
        return f.done()
    f.ball((x + 7, y + 5 + j * .8), 12, 7 + j * .4, B_, bias=-.05); f.plate([(x - 3, y + 1), (x + 20, y - 2 - j * .4), (x + 19, y + 3 + j * 1.6), (x + 5, y + 5 + j * 1.4)], ['ink:0', 'berry:0', 'berry:1', 'berry:1', 'berry:2'], edge=False); f.limb((x + 2, y + 4 + j), (x + 13, y + 3 + j * 1.4), 1.8, 2.2, 'petal_red', edge=False) if j else 0
    f.ball((x + 8, y - 4 - j * .7), 13, 6.6, C)
    if GUARD[0]: [scute(f, (x + 9, y - 7 - j * .7), a, 4, 13, 34) for a in (-20, -44)]      # thrown back off its jaws
    else: [scute(f, (x + 13, y - 7 - j * .7), a, 2, 7, 40) for a in (-24, -74)]; f.line((x + 15, y - 8 - j * .7), (x + 18, y - 5 - j * .7), 'ink:0')
    teeth(f, x + 4, x + 19, y + 1 - j * .5, 6, 2); f.ball((x + 9, y - 11 - j * .7), 4.4, 4.2, C); p['shut'] and f.line((x + 8, y - 11), (x + 12, y - 11), 'ink:0') or (not p['shut'] and (f.ball((x + 10.4, y - 11.4 - j * .7), 2.8, 2.8, 'petal_yellow'), f.line((x + 10, y - 11.4 - j * .7), (x + 12, y - 11.4 - j * .7), 'ink:0')))
    f.limb((x + 6, y + 7), (x + 9 + p['hit'] * 6, G - 3 - hop), 3.6, 2.4, C); f.ball((x + 10 + p['hit'] * 6, G - 2 - hop), 4, 2, C, cut=lambda u, w: w < 1.4); return f.done()
def stumpy(p, v=0):
    f = fig(); C = ['bark:0', 'bark:1', 'bark:2', 'bark:3', 'bark:4']; x = 32 + p['dx']; y = 46 + p['bob'] + p['up'] * 2 - p['hit']; ph = p['ph']; sq = p['up'] * 1.4
    for i, a in enumerate((-10, -4, 4, 10)): k = 0 if ph is None else ((ph + i) % 2) * 2.4; f.limb((x + a * .7, y + 7), (x + a * 1.3 + (4 if p['hit'] else 0) * (a > 0), G - 2 - k), 3.2, 1.2, C)
    f.plate([(x - 10 - sq, y - 11 + sq), (x + 10 + sq, y - 11 + sq), (x + 11 + sq, y + 9), (x - 11 - sq, y + 9)], C, n=(0, .05), curve=.85); [f.line((x + a, y - 8 + sq), (x + a + (1 if a % 2 else -1), y + 8), 'bark:1') for a in (-7, -3, 5, 8)]
    f.ball((x, y - 11 + sq), 10.6 + sq, 4, 'wood_light'); f.ball((x, y - 11 + sq), 6.4, 2.2, 'wood_light', bias=-.25, edge=False); f.ball((x, y - 11 + sq), 2.6, 1, 'wood_light', edge=False)
    for a, b, c in ((-9, -12, 'leaf'), (7, -13, 'leaf')): f.limb((x + a, y + b + 2 + sq), (x + a + (-2 if a < 0 else 3), y + b - 6 + sq + p['sw']), 1.3, .9, C); t = (x + a + (-2 if a < 0 else 3), y + b - 7 + sq + p['sw']); f.plate([t, (t[0] - 5, t[1] - 3), (t[0] - 3, t[1] + 1)], c); f.plate([t, (t[0] + 5, t[1] - 4), (t[0] + 4, t[1])], c)
    f.ball((x - 11, y + 2), 3.6, 2, 'petal_yellow'); f.ball((x - 10.4, y + 6), 2.8, 1.6, 'petal_yellow')
    if v == 2: f.ball((x + 3, y), 3, 3.4, 'bark', bias=-.4); return f.done()
    d = 0 if v else 2.6; e = 'fire'
    for s in (-1, 1): q = x + d + s * 4.4; f.plate([(q - 2.8, y - 4 - s * .8 * (0 if v else 1)), (q + 2.8, y - 4 + s * .8), (q + 2, y - .2), (q - 2, y - .2)], ['ink:0'] * 5, edge=False); p['shut'] or (f.px(q - .5, y - 2, e + ':4'), f.px(q + .5, y - 2, e + ':3'))
    j = p['jaw']; f.plate([(x + d - 6, y + 2), (x + d + 6, y + 2), (x + d + 5, y + 4.6 + j), (x + d, y + 3.6 + j), (x + d - 5, y + 4.6 + j)], ['ink:0'] * 5, edge=False); [f.px(x + d + a, y + 2, 'wood_light:4') for a in (-4, -1, 2, 5)]; [f.px(x + d + a, y + 3 + j, 'wood_light:3') for a in (-3, 1, 4)]
    ar = -40 - p['up'] * 70 + p['hit'] * 50 if not v else 40; h = pol((x + 10, y), ar, 11 + p['hit'] * 4); f.limb((x + 9, y), h, 2.4, 1.6, C); [f.line(h, pol(h, ar + d_, 4), 'bark:3', False) for d_ in (-40, 0, 40)]; return f.done()
def gourd(p, v=0):
    f = fig(); C = 'cloth_orange'; x = 32 + p['dx']; hop = 0 if p['ph'] is None else (0, 3, 5, 2)[p['ph']]; y = 47 + p['bob'] + p['up'] * 2 - hop - p['hit'] * 3; w = 15 + p['up'] * 1.4 - hop * .2; h = 12.4 - p['up'] * 1.2 + hop * .3
    for a in (-9, -3, 4, 10): f.limb((x + a, y + 8), (x + a * 1.3 + p['sw'], G - 1 - hop * .6), 1.5, .8, 'leaf')
    for a, r in ((-9, 7), (9, 7), (-5, 8.4), (5, 8.4), (0, 8)): f.ball((x + a * w / 15, y), r, h, C)
    f.limb((x, y - h + 1), (x + 3 + p['sw'], y - h - 6), 2.6, 1.8, 'leaf_dark'); f.limb((x + 3 + p['sw'], y - h - 6), (x + 7 + p['sw'], y - h - 7), 1.8, 1.4, 'leaf_dark')
    for s in (-1, 1): e = (x + s * (18 + p['up'] * 2) + (p['hit'] * 6 if s > 0 else 0), y - 9 - p['up'] * 8 + p['hit'] * 9 + p['sw'] * s); f.limb((x + s * 9, y - 6), (x + s * 15, y - 13 - p['up'] * 4 + p['hit'] * 6), 1.6, 1.3, 'leaf'); f.limb((x + s * 15, y - 13 - p['up'] * 4 + p['hit'] * 6), e, 1.3, 1, 'leaf'); f.plate([(e[0] - 4, e[1] - 1), (e[0] - 1, e[1] - 5), (e[0] + 4, e[1] - 2), (e[0] + 3, e[1] + 4), (e[0] - 2, e[1] + 4)], 'leaf', n=(-.1, -.2))
    if v == 2: return f.done()
    d = 0 if v else 3; F_ = ['fire:2', 'fire:3', 'fire:3', 'fire:4', 'fire:5']
    for s in (-1, 1): q = x + d + s * 5; p['shut'] and f.line((q - 2, y - 3), (q + 2, y - 3), 'ink:0') or (not p['shut'] and f.plate([(q - 3.4, y - 1.4 - s * 1.2), (q + s * .6, y - 6.4), (q + 3.4, y - 1.4 + s * 1.2 - (0 if s < 0 else 2.4))], ['fire:4'] * 5, edge=False))
    f.plate([(x + d - 1.4, y + 1), (x + d + .4, y - 1.6), (x + d + 2, y + 1)], ['fire:3'] * 5, edge=False); j = p['jaw']; f.plate([(x + d - 9, y + 2), (x + d - 5, y + 4), (x + d - 3, y + 2.6), (x + d, y + 4.4), (x + d + 3, y + 2.6), (x + d + 5, y + 4), (x + d + 9, y + 1.6), (x + d + 6, y + 7 + j), (x + d + 3, y + 6 + j), (x + d, y + 8 + j), (x + d - 3, y + 6.4 + j), (x + d - 6, y + 7 + j)], ['fire:3', 'fire:3', 'fire:4', 'fire:4', 'fire:5'], edge=False); return f.done()

# ================================================================== 1.21.0: the ones that could not be read (a dark lump for a boar, brutes that were a
# column with one arm, snakes like hoses) have bodies of their own. Each has a side view (p) and one from the front and behind (o, back, st).
def r5(q): return [q + ':%d' % round(i * (len(RAMPS[q]) - 1) / 4) for i in range(5)] if isinstance(q, str) else q
def dark(q): q = r5(q); return [q[i] for i in (0, 0, 1, 1, 2)]
def gait(ph, k, fx=4.2, up=3.2):
    """Where a foot is in its step: (forward, up). k: 0 to 1, how far behind the first leg it goes."""
    if ph is None: return (0, 0)
    a = (ph / 4. + k) % 1.; return (fx * math.cos(a * math.tau), max(0, up * math.sin(a * math.tau)))
def tone_(f, x, y, r_, d):
    """One pixel of a part a step lighter or darker, if it is that part that shows there."""
    X, Y = int(round((x + f.ox) * f.k)) + 4, int(round((y + f.oy) * f.k)) + 4
    if not (0 <= X < f.S and 0 <= Y < f.S) or not f.a[Y, X]: return
    c = [rgb(RAMPS[q.split(':')[0]][int(q.split(':')[1])]) for q in r5(r_)]; v = tuple(int(q) for q in f.im[Y, X])
    if v in c: i = max(1, min(4, c.index(v) + d)); f.px(x, y, c[i])
def fur_(f, ra, rf, hb, cb, r_, k=1., sd=0, ang=(-1, 1)):
    """Strokes of hair over a body, lying back and down."""
    n = int((rf[0] - ra[0] + hb + cb) / 3.2 * k)
    for j in range(5):
        for i in range(n):
            h = math.sin((i * 12.9 + j * 78.2 + sd) * 1.7) * 43758.5; h -= math.floor(h); u = (i + h * .9) / n; x = ra[0] - hb + (rf[0] + cb - ra[0] + hb) * u; w = hb + (cb - hb) * u; y = ra[1] + (rf[1] - ra[1]) * u + (-.78 + .4 * j + h * .2) * w
            d = 1 if (i + j) % 3 == 0 else -1; tone_(f, x, y, r_, d); tone_(f, x + ang[0], y + ang[1], r_, d)
def tuft(f, at, a, l, w, c, **k): q = pol(at, a, l); f.plate([pol(at, a - 90, w), pol(pol(at, a, l * .55), a - 80, w * .7), q, pol(at, a + 90, w)], c, n=(-.15, -.15), **k)
def boulder(f, c, rx, ry, col, sd=0, rot=0., n=8, edge=True):
    """A piece of rock: a rough outline, its top left side lit, a few flat faces on it."""
    q = r5(col); R = lambda i: .86 + .2 * (math.sin((i * 12.9 + sd * 7.7) * 3.1) * .5 + .5); P_ = []
    for i in range(n): a = math.tau * (i + .3 * math.sin(i * 5 + sd)) / n + rot; P_.append((c[0] + math.cos(a) * rx * R(i), c[1] + math.sin(a) * ry * R(i)))
    f.plate(P_, col, curve=.82, edge=edge)
    k = lambda u, v: (c[0] + u * rx, c[1] + v * ry)
    f.plate([k(-.62, -.3), k(-.18, -.72), k(.34, -.6), k(.1, -.12), k(-.4, .06)], [q[i] for i in (2, 3, 3, 4, 4)], n=(-.3, -.35), curve=.3, edge=False)
    f.line(k(.1, -.12), k(.34, .4), q[1]); f.line(k(-.4, .06), k(-.52, .5), q[1])
def curve_(P_, n=5):
    """A smooth line through a few points (Catmull-Rom)."""
    out = []; Q = [P_[0]] + list(P_) + [P_[-1]]
    for i in range(1, len(Q) - 2):
        for j in range(n):
            t = j / n; a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]; out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    return out + [tuple(P_[-1])]
def tube(f, S, c, edge=True, belly=None, side=1, w=.5):
    """A body along a line of (x, y, radius); belly: a paler strip down one side of it."""
    for i in range(len(S) - 1): f.limb(S[i][:2], S[i + 1][:2], S[i][2], S[i + 1][2], c, edge=edge and i == 0)
    if belly:
        for i in range(len(S) - 1):
            a, b = S[i], S[i + 1]; d = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2 * side; k = lambda q: (q[0] + math.cos(d) * q[2] * w, q[1] + math.sin(d) * q[2] * w); f.limb(k(a), k(b), a[2] * .46, b[2] * .46, belly, edge=False, bias=.06)
            if i % 2 == 0: u = k(a); v = (a[0] + math.cos(d) * a[2] * .96, a[1] + math.sin(d) * a[2] * .96); f.line(u, v, r5(belly)[1])
def normal(S, i, s=-1): a, b = S[max(0, i - 1)], S[min(len(S) - 1, i + 1)]; d = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2 * s; return math.degrees(d)
# ------------------------------------------------------------------ boars: a hill of shoulder, a wedge of a head, spikes from rump to ears
TUSK = ['bark_pale:1', 'marble:1', 'marble:3', 'marble:4', 'petal_white:4']
def leaf_(f, at, i): f.plate([(at[0] - 2.4, at[1] + 1.4), (at[0] - 1, at[1] - 2.4), (at[0] + 2.8, at[1] - 1.6), (at[0] + 1.6, at[1] + 1.8)], ('leaf_autumn', 'cloth_orange', 'leaf_red', 'leaf_gold')[i % 4], n=(-.1, -.3))
def boar(p, o):
    f = fig(); C = r5(o['col']); D = dark(C); M = o['spike']; up, hit = p['up'], p['hit']; x = 29 + p['dx'] * .8; hurt = p['shut']
    low = up * 3.4 - hit * 1.0; y = 43 + p['bob'] * .7 + low * .6                     # the middle of the barrel
    rump = (x - 10.5, y + 1 - hit * 1.4 + up * -.6); chest = (x + 5.5, y - 1.4 + up * 1.6 - hit * 1.2)
    st = hit * 6
    def leg(at, k, col, hind):
        gx, gy = gait(p['ph'], k); fx = at[0] + gx + (-st * .8 if hind else st) + (0 if hind else -up * 2.6) + (-1 if hind else 1); fy = G - 2.2 - gy
        top = (at[0], at[1] + 3); kn = ((top[0] + fx) / 2 + (-1.8 if hind else 1.4), (top[1] + fy) / 2 + .4)
        f.limb(top, kn, 5.0 if hind else 4.6, 3.0, col); f.limb(kn, (fx, fy - 1.4), 2.7, 2.0, col)
        f.plate([(fx - 2.6, fy - 1.2), (fx + 2.6, fy - 1.2), (fx + 3.4, G), (fx - 2.8, G)] if gy == 0 else [(fx - 2.6, fy - 1.2), (fx + 2.4, fy - 1.6), (fx + 2.8, fy + 2), (fx - 2.4, fy + 2.2)], o.get('hoof', 'coal'), n=(0, -.2))
    leg((rump[0] + 4.5, rump[1] + 1), .5, D, True); leg((chest[0] - 2.5, chest[1] + 2), 0., D, False)
    # the tail: a small curl with a tuft
    t = (rump[0] - 7.6, rump[1] - 3.5); w = p['sw'] * 1.4 - hit * 1.5
    f.limb(t, (t[0] - 3.4, t[1] - 2 + w), 1.5, 1.1, C); f.limb((t[0] - 3.4, t[1] - 2 + w), (t[0] - 3, t[1] - 5.4 + w), 1.1, .8, C); f.ball((t[0] - 2.4, t[1] - 6.2 + w), 1.7, 1.5, M, edge=False)
    # the barrel, the haunch and the great shoulder
    f.limb(rump, chest, 8.8, 10.8, C); f.ball((rump[0] + .6, rump[1] + .6), 8.6, 8.6, C, edge=False)
    if o.get('belly'): f.limb((rump[0] + 3, rump[1] + 6.6), (chest[0] + 1, chest[1] + 8.4), 2.4, 2.8, o['belly'], edge=False)
    fur_(f, rump, chest, 8.6, 10.4, C, .8)
    # spikes, from the rump to between the ears: the long ones over the shoulder
    hx, hy = chest[0] + 11.6 + hit * 3 - up * 1.4, chest[1] - 1.6 + up * 5.0 - hit * 3.4 + hurt * 2
    N = o.get('n', 9); lean = -28 - hit * 14 + up * 22                              # they lie back as it runs and stand up as it gathers itself
    pts = []
    for i in range(N):
        u = i / (N - 1.); a = math.radians(196 + 122 * u)
        cx = rump[0] + (chest[0] - rump[0]) * min(1, u * 1.18); cy = rump[1] + (chest[1] - rump[1]) * min(1, u * 1.18); r = 8.6 + 2.0 * min(1, u * 1.2)
        bx = cx + math.cos(a) * r * .55; by = cy - r * (.92 if u > .12 else .7) + (u > .86) * 1.2
        if u > .8: bx = chest[0] + 3.4 + (u - .8) * 22; by = chest[1] - 9.6 + (u - .8) * 16 + up * 1.4 - hit * .8
        ln = (5.2 + 5.4 * math.sin(math.pi * (.12 + .80 * u))) * o.get('long', 1.) * (1 + up * .16)
        pts.append((bx, by, ln, -90 + lean + (u - .5) * 24))
    ds = o.get('spine', dark(M))
    for bx, by, ln, a in pts: q = pol((bx + 1.6, by + .8), a - 7, ln * .8); f.plate([pol((bx + 1.6, by + 1), a - 90, 1.5), q, pol((bx + 1.6, by + 1), a + 90, 1.5)], ds, n=(-.1, -.1))      # a second row behind
    for bx, by, ln, a in pts:
        q = pol((bx, by), a, ln); w = o.get('fat', 1.9); f.plate([pol((bx, by + 2.4), a - 90, w * 1.2), pol((bx, by), a - 90, w), q, pol((bx, by), a + 90, w), pol((bx, by + 2.4), a + 90, w * 1.2)], M, n=(-.25, -.2)); f.px(q[0], q[1], o.get('tip', 'petal_white:3'))
    if o.get('moss'):
        for i, (bx, by, ln, a) in enumerate(pts): f.ball((bx + .5, by + 1.6), 2.9, 1.9, o['moss'], edge=False)
        for i in o.get('blooms', ()): bx, by, ln, a = pts[i]; q = pol((bx, by), a, ln + 1.4); f.ball(q, 2.5, 2.3, o['bloom']); f.px(q[0] - 1, q[1] - 1, r5(o['bloom'])[4])
    if o.get('leaves'): [leaf_(f, pol((bx, by), a, ln * (.35 + .4 * (i % 2))), i) for i, (bx, by, ln, a) in enumerate(pts) if i < N - 1]
    # the near legs, over the body
    leg((rump[0] + 1, rump[1] + 2), 0., C, True); leg((chest[0] + 1.4, chest[1] + 2.6), .5, C, False)
    f.ball((chest[0] + .6, chest[1] + .4), 9.2, 9.4, C, edge=False); fur_(f, chest, chest, 8.4, 8.8, C, 1., 3)                 # the shoulder rounds over the leg
    # the head: a wedge from a heavy neck down to the snout
    j = p['jaw']; tilt = up * 26 - hit * 30 + hurt * 10; hd = (hx, hy)
    def H(dx, dy): c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); return (hd[0] + dx * c - dy * s, hd[1] + dx * s + dy * c)
    f.limb((chest[0] + 4, chest[1] - 1), H(-1, 1), 8.4, 6.8, C)
    f.plate([H(-1, -7.4), H(-5.4, -13.6), H(-7.4, -7.0)], D, n=(-.1, -.2))           # the far ear
    if j > .4: f.plate([H(1, 4), H(10.6, 5.2), H(9.4, 6.4 + j * 1.2), H(2, 7.6 + j * .7)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False); f.limb(H(1, 6.8 + j * .6), H(9.6, 7.4 + j * 1.2), 2.2, 1.4, C)
    f.plate([H(-6, -7.4), H(1, -7.2), H(5, -4.4), H(12, -.6), H(13, 4.8), H(8, 6.6), H(1, 7.6), H(-5, 6.6)], C, n=(.05, -.1), curve=.75)
    f.ball(H(-1.4, 1.6), 5.6, 5.4, C, edge=False)
    for a, b in ((7.4, .2), (9.4, 1.2)): q = H(a, b); f.line(q, (q[0] - .6, q[1] + 1.6), C[1])      # wrinkles over the snout
    s = H(12.8, 2.2); f.ball(s, 2.3, 3.7, o.get('nose', 'cloth_pink'), rot=math.radians(tilt)); f.px(*H(12.6, .8), 'ink:0'); f.px(*H(12.8, 3.2), 'ink:0')
    f.line(H(1.6, 5.4), H(9.8, 5.0), 'ink:0')
    # tusks
    for b, l, w in ((3.4, 4.4, 1.15), (8.2, 9.0, 1.5)):
        q = [H(b, 6.0), H(b + 1.8, 5.0), H(b + 2.6, 5.0 - l * .5), H(b + 1.9, 5.0 - l)]
        for i in range(3): f.limb(q[i], q[i + 1], w * (1, .95, .75)[i], w * (.95, .75, .4)[i], TUSK, bias=.1)
    # eye and brow, and the near ear
    e = H(3.0, -2.6)
    if hurt: f.line((e[0] - 1, e[1]), (e[0] + 2, e[1] + 1), 'ink:0')
    elif o.get('mean', 1): [f.px(e[0] + a, e[1] + b, q) for a, b, q in ((0, 0, o['eye'] + ':4'), (1, 0, o['eye'] + ':4'), (2, 0, 'ink:0'), (0, 1, o['eye'] + ':3'), (1, 1, 'ink:0'), (2, 1, 'ink:0'))]
    else: [f.px(e[0] + a, e[1] + b, q) for a, b, q in ((0, 0, 'petal_white:4'), (1, 0, 'ink:0'), (0, 1, 'ink:0'), (1, 1, 'ink:0'))]
    if o.get('mean', 1): f.line(H(.8, -5.0), H(5.8, -3.2), 'ink:0')
    f.plate([H(-3.6, -4.6), H(-8.6 - up * 2, -11.4 + hit * 2), H(1.2, -7.0)], C, n=(-.1, -.3)); f.plate([H(-3.4, -5.8), H(-6.4 - up * 1.4, -9.4 + hit * 1.6), H(-.8, -7.0)], o.get('inner', 'berry'), edge=False)
    if hit: f.px(*H(15.6, 5.6), 'foam:2') ; f.px(*H(17, 3.8), 'foam:2')
    return f.done()
def boarf(o, back, st):
    f = fig(); C = r5(o['col']); D = dark(C); M = o['spike']; A = ACT[0]; x = 32; y = 44 + {'up': 3, 'hit': -3}.get(A, 0)
    legs = lambda dy, col, w, lift: [(f.limb((x + s * w, y + dy + 2), (x + s * (w + .4), G - 4 - (lift if s == st else 0)), 4.0, 2.4, col), f.plate([(x + s * (w + .4) - 2.8, G - 4 - (lift if s == st else 0)), (x + s * (w + .4) + 2.8, G - 4 - (lift if s == st else 0)), (x + s * (w + .4) + 3.2, G - (lift if s == st else 0)), (x + s * (w + .4) - 3.2, G - (lift if s == st else 0))], o.get('hoof', 'coal'), n=(0, -.2))) for s in (-1, 1)]
    ds = o.get('spine', dark(M))
    def ridge(yy, w, k, back_=False):
        for row, (col, dy, z) in enumerate(((ds, -2.6, 1.1), (M, 0, 1.))):
            for i in range(-3, 4):
                u = i / 3.; a = -90 + u * 42 + (6 if row == 0 else 0); b = (x + u * w, yy + dy + abs(u) * abs(u) * 4.6); q = pol(b, a, (9.4 - abs(u) * 3.4) * k * z * o.get('long', 1.)); f.plate([pol(b, a - 90, 1.9), q, pol(b, a + 90, 1.9)], col, n=(-.2, -.3)); row and f.px(q[0], q[1], o.get('tip', 'petal_white:3'))
                if row and o.get('moss'): f.ball((b[0], b[1] + .4), 2.6, 1.8, o['moss'], edge=False)
                if row and o.get('leaves') and i % 2 == 0: leaf_(f, pol(b, a, 5 * k), i + 3)
        for i in o.get('blooms', ())[:2]: u = (-.62, .5)[o['blooms'].index(i)]; q = pol((x + u * w, yy + u * u * 4.6), -90 + u * 42, 10.4 * k); f.ball(q, 2.5, 2.3, o['bloom'])
    if not back:
        legs(-1, D, 6.6, 1.6 if st else 0); f.ball((x, y - 1), 10.6, 10.4, C); ridge(y - 9.6, 8.6, 1.06 if A != 'up' else 1.36)
        lift = 6 if A == 'up' else 2.2 if not A else 0; legs(1, C, 5.4, lift if st else 0); f.ball((x, y + 1.4), 9.6, 9.6, C, edge=False)
        hy = y + 2 + {'up': 4.6, 'hit': -1}.get(A, 0); Z = 1.22 if A == 'hit' else 1.      # 1.22.0: head down to the ground, every spine up; then up and at you
        for s in (-1, 1): f.plate([(x + s * 3.2, hy - 5), (x + s * 10.4, hy - 11), (x + s * 8.2, hy - 2.6)], C, n=(0, -.3)); f.plate([(x + s * 4.8, hy - 5.2), (x + s * 9, hy - 9), (x + s * 7.4, hy - 4)], o.get('inner', 'berry'), edge=False)
        f.ball((x, hy), 7.6 * Z, 7.2 * Z, C); f.ball((x, hy + 4.6), 5.2 * Z, 4.4 * Z, C)
        if A: j = 2.6 if A == 'up' else 4.4; f.plate([(x - 3.4 * Z, hy + 7), (x + 3.4 * Z, hy + 7), (x + 2.6 * Z, hy + 7.6 + j), (x - 2.6 * Z, hy + 7.6 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False)
        f.ball((x, hy + 5), 3.6 * Z, 2.7 * Z, o.get('nose', 'cloth_pink')); f.px(x - 2, hy + 5, 'ink:0'); f.px(x + 1, hy + 5, 'ink:0')
        for s in (-1, 1): a0 = (x + s * 4.4 * Z, hy + 7.4); a1 = (x + s * 6.8 * Z, hy + 5.6); f.limb(a0, a1, 1.6, 1.4, 'marble', bias=.1); f.limb(a1, (x + s * 6.6 * Z, hy + .6), 1.4, .5, 'marble', bias=.1)
        for s in (-1, 1):
            ex = x + s * 3.6 - .5; f.px(ex, hy - 1, o['eye'] + ':4'); f.px(ex + (0 if s < 0 else 1) - (0 if s > 0 else 1), hy - 1, 'ink:0'); f.px(ex, hy, o['eye'] + ':3'); f.px(ex - s, hy - 1, o['eye'] + ':4')
            if o.get('mean', 1): f.line((x + s * 1.6 - .5, hy - 1.6), (x + s * 5.6 - .5, hy - 3.4), 'ink:0')
            else: f.px(ex, hy - 1, 'ink:0'); f.px(ex, hy, 'ink:0'); f.px(ex - s, hy - 1, 'ink:0'); f.px(ex, hy - 1, 'petal_white:4')
    else:
        # going away: the head shows past the shoulders, then the ridge, then the round of its rump
        hy = y - 13 + {'up': 3, 'hit': -2}.get(A, 0); legs(-2, D, 6.2, 1.6 if st else 0)
        for s in (-1, 1): f.plate([(x + s * 3, hy + 2), (x + s * 9.6, hy - 4.4), (x + s * 7.8, hy + 4)], C, n=(0, -.3))
        f.ball((x, hy + 4), 7, 6, C); f.ball((x, y - 5), 10.6, 9.6, C); ridge(y - 11, 8, .92 if A != 'up' else 1.1)
        f.ball((x, y - 1), 9.8, 9.6, C, edge=False); ridge(y - 5.4, 6.4, .8 if A != 'up' else .96)
        legs(1, C, 5.6, 2.2 if st else 0); f.ball((x, y + 2.6), 9.4, 8.6, C, edge=False); f.line((x, y + 4), (x, y + 9), C[1])
        f.limb((x, y - 1), (x + st * 1.6, y + 3), 1.4, 1, C); f.ball((x + st * 2, y + 4.4), 1.8, 1.6, M, edge=False)
    return f.done()
MAULER = dict(col=['ink:0', 'bark_dark:0', 'bark_dark:2', 'bark:2', 'bark:4'], spike=['cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:4', 'cloth_orange:4'], tip='petal_yellow:4', eye='petal_yellow', nose='cloth_pink', hoof='coal', n=8, long=1.08)
def thistle_(A, B, C): A = r5(A); B = r5(B); return dict(col=A, spike=B, spine=dark(B), tip=B[4], moss=B, bloom=C, blooms=(1, 3, 5), belly=[A[i] for i in (1, 2, 3, 4, 4)], eye='petal_yellow', nose='cloth_pink', hoof='bark_dark', n=8, long=.8, mean=0)
def harvest_(A, B, C): A = r5(A); C = r5(C); return dict(col=A, spike=C, spine=dark(C), tip=C[4], leaves=1, belly=[r5(B)[i] for i in (1, 2, 3, 4, 4)], eye='petal_yellow', nose='cloth_pink', hoof='bark_dark', n=9, long=.78, mean=0)
# ------------------------------------------------------------------ the great walkers: on their feet and their knuckles
def ape(p, o):
    """Seen from the side: the back slopes up to great shoulders, the head hangs in front of them, the arms reach the ground."""
    f = fig(); up, hit, hurt = p['up'], p['hit'], p['shut']; x = 29 + p['dx'] * .55; bob = p['bob'] * .5; ph = p['ph']
    hip = (x - 8.4 + up * 2 - hit * .6, 45 + bob + up * .6); ch = (x + 4 - up * 5.4 + hit * 5 - hurt * 2, 32.5 + bob - up * 5.6 + hit * 4.6)
    cap = o.get('cap'); sn = (ch[0] + .4, ch[1] - 3.4) if not cap else (ch[0] - 1.6, ch[1] + 1.6); sf = (ch[0] + 6, ch[1] - 2.4) if not cap else (ch[0] + 5, ch[1] + 2)
    def legat(k, d): gx, gy = gait(ph, k, 3.6, 2.6); return (x - 8.6 + d + gx + (-4 * hit if d < 3 else 1.6 * hit), G - 3 - gy)
    def armat(k, d, far_):
        gx, gy = gait(ph, k, 4., 3.)
        if up: return (ch[0] + (9 if far_ else -3) + (1 - up) * 8, ch[1] - 27 + (1 - up) * 10 + (1 if far_ else 0))
        if hit: return (x + (28 if far_ else 23) - (1 - hit) * 6, G - 4.6 + (-1 if far_ else 0))
        if hurt: return (ch[0] + (15 if far_ else 11), ch[1] + 9)
        return (x + 13.4 + d + gx, G - 4.4 - gy)
    A = dict(x=x, hip=hip, ch=ch, sn=sn, sf=sf, p=p, o=o); hd = (ch[0] + 11.6 + hit * 1.4 - up * 1.6, ch[1] - 1.6 + hit * 1.8 - up * 2.2 + hurt * 1.4)
    o['leg'](f, (hip[0] + 4, hip[1] + 1), legat(.5, 6.4), True, A); o['arm'](f, sf, armat(0., 6.6, True), True, A)
    if up: o['trunk'](f, A); o['head'](f, hd, p, 0, A); cap and cap(f, A, 0); o['leg'](f, hip, legat(0., 0), False, A); o['arm'](f, sn, armat(.5, 0, False), False, A)
    else: o['trunk'](f, A); o['leg'](f, hip, legat(0., 0), False, A); o['head'](f, hd, p, 0, A); o['arm'](f, sn, armat(.5, 0, False), False, A); cap and cap(f, A, 0)
    return f.done()
def apef(o, back, st):
    """Coming on or going away."""
    f = fig(); A_ = ACT[0]; x = 32; y = {'up': -4, 'hit': 4}.get(A_, 0); ch = (x, 31 + y); hip = (x, 45 + y * .4); p = P(jaw=0 if not A_ else 1.4 if A_ == 'up' else 2.6, up=1 if A_ == 'up' else 0, hit=1 if A_ == 'hit' else 0); A = dict(x=x, hip=hip, ch=ch, p=p, st=st, o=o)
    def arms(which=(-1, 1)):
        for s in which:
            h = (x + s * 17.6, G - 5 - (2.4 if s == -st else 0)) if not A_ else ((x + s * 10, ch[1] - 27) if A_ == 'up' else ((x + s * 7.4, G - 4.6) if not back else (x + s * 12, ch[1] + 2)))
            o['arm'](f, (x + s * 11.4, ch[1] - 3), h, False, A, s)
    for s in (-1, 1): o['leg'](f, (x + s * 5, hip[1]), (x + s * 6.6, G - 3 - (2 if s == st else 0)), False, A, s)
    hd = (x, ch[1] - 3.6 + (3 if A_ == 'hit' else 0))
    cap = o.get('cap')
    if back:
        arms(); cap or o['head'](f, (x, ch[1] - 9), p, 2, A); o['trunk'](f, A, 2); cap and cap(f, A, 2)
    else:
        if A_ == 'up': arms(); o['trunk'](f, A, 1); o['head'](f, hd, p, 1, A); cap and cap(f, A, 1)
        else: o['trunk'](f, A, 1); o['head'](f, hd, p, 1, A) if A_ != 'hit' or cap else None; arms(); cap(f, A, 1) if cap else A_ == 'hit' and o['head'](f, hd, p, 1, A)
    return f.done()
def fist(f, h, r, c, K, down=True):
    f.ball(h, r * 1.06, r * .94, c); [f.line((h[0] + a, h[1] + 1.2), (h[0] + a, h[1] + r * .7), K) for a in (-1.6, .8, 3.0)]
# ---- the yeti
YF = ['slate:3', 'ice:1', 'ice:3', 'foam:1', 'foam:2']; YS = ['water:1', 'water:3', 'water:5', 'water:6', 'water:7']; YD = ['slate:1', 'slate:3', 'ice:1', 'ice:2', 'ice:3']
def y_leg(f, a, b, far_, A, s=0):
    c = YD if far_ else YF; f.limb(a, (b[0] - (.6 if not s else -s * .4), b[1] - 4), 6.4, 4.4, c); [tuft(f, (b[0] + q, b[1] - 4), 100, 4.4, 1.5, c, edge=False) for q in (-3, 0, 2.6)]
    f.ball((b[0] + (1.8 if not s else 0), b[1] + .2), 5.2, 3.2, dark(YS) if far_ else YS, cut=lambda u, v: v < 2.4); [f.px(b[0] + (1.8 if not s else 0) + q, b[1] + 1.6, YS[0]) for q in (0, 2.4, 4.4 if not s else -2.4)]
def y_arm(f, a, b, far_, A, s=0):
    c = YD if far_ else YF; w = 1 if not s else -s; e = knee(a, b, 15.4, 15.4, (w if b[1] > a[1] else -w)); f.limb(a, e, 7.4, 5.6, c); f.limb(e, (b[0] + (e[0] - b[0]) * .16, b[1] + (e[1] - b[1]) * .16), 5.4, 5.2, c)
    d = math.degrees(math.atan2(b[1] - e[1], b[0] - e[0]))      # long hair hangs from the forearm
    for i, u in enumerate((.12, .38, .64)): q = (e[0] + (b[0] - e[0]) * u - (4.4 if s <= 0 else -4.4), e[1] + (b[1] - e[1]) * u); tuft(f, q, 118 if s <= 0 else 62, 6.2, 2.4, c)
    f.ball((b[0], b[1] - .4), 5.6, 5, dark(YS) if far_ else YS); [f.line((b[0] + q, b[1] + 1), (b[0] + q + .4, b[1] + 3.4), YS[0]) for q in (-2.4, 0, 2.4)]
def y_trunk(f, A, v=0):
    hip, ch = A['hip'], A['ch']
    if v: f.limb(hip, ch, 10.4, 13.4, YF); v == 1 and f.ball((ch[0], ch[1] + 9), 7.4, 9, ['ice:1', 'ice:2', 'ice:3', 'ice:4', 'foam:1'], edge=False); L_ = [(-11, 6, 112), (11, 6, 68), (-9, 13, 100), (9, 13, 80), (-4, 16, 92), (3, 17, 90)]
    else:
        f.limb(hip, ch, 9.4, 13.2, YF); f.ball((ch[0] - .6, ch[1] - 1), 13.4, 12.6, YF, edge=False)
        L_ = [(ch[0] * (1 - u) + hip[0] * u - (12.8 - 4 * u) - ch[0], (hip[1] - ch[1]) * u - 1, 198 - 34 * u) for u in (.05, .34, .64, .95)] + [(-4, 13.4, 104), (3, 12.6, 96), (-9, 14, 112)]      # down the back, however it stands
    for i, (a, b, d) in enumerate(L_): tuft(f, (ch[0] + a, ch[1] + b), d, 6.2, 2.6, YF, edge=v != 0)
    for a, b in ((-8, -4), (-3, 2), (-10, 5), (-5, -8)) if v == 0 else ((-6, -3), (5, -5), (-4, 6), (6, 5)) if v == 2 else (): f.line((ch[0] + a, ch[1] + b), (ch[0] + a - 1.6, ch[1] + b + 3.4), YF[2])
def y_head(f, h, p, v, A):
    x, y = h; j = p['jaw']; H = 'marble'
    if v == 0:
        f.limb((x + .6, y - 5), (x - 1.6, y - 10), 2.0, 1.7, dark(H)); f.limb((x - 1.6, y - 10), (x + 2.4, y - 14.4), 1.6, .5, dark(H))
        f.ball((x - .6, y - .6), 8, 7.8, YF); [tuft(f, (x + a, y + b), d, 4.6, 2, YF) for a, b, d in ((-6, 5, 130), (-3, 6.6, 112), (-6.6, 0, 170))]
        f.plate([(x - .4, y - 4.6), (x + 7.4, y - 4.4), (x + 9, y - .6), (x + 8.6, y + 5), (x + 4, y + 6.8 + j * .6), (x - .8, y + 4.6)], YS, n=(.1, -.05), curve=.7)
        f.limb((x - 1, y - 4.2), (x + 8, y - 4.6), 1.9, 1.7, YF); f.ball((x + 8.2, y + .4), 2.0, 1.6, YS)                    # the brow, the nose
        f.plate([(x + 2, y + 2.4), (x + 9, y + 2.2), (x + 8, y + 4.4 + j), (x + 2.6, y + 4 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False)
        f.px(x + 3, y + 3, 'petal_white:4'); f.px(x + 3, y + 4, 'petal_white:4'); f.px(x + 7, y + 3, 'petal_white:4'); f.px(x + 7, y + 4, 'petal_white:4')
        if p['shut']: f.line((x + 3, y - 1), (x + 6, y - 1), 'ink:0')
        else: [f.px(x + a, y - 1.4 + b, c) for a, b, c in ((3, 0, 'ink:0'), (4, 0, 'petal_yellow:4'), (5, 0, 'petal_yellow:3'), (4, 1, 'petal_yellow:3'), (5, 1, 'ink:0'))]
        f.limb((x - 2.4, y - 5), (x - 6, y - 9.4), 2.3, 1.9, H); f.limb((x - 6, y - 9.4), (x - 2.6, y - 15), 1.8, .5, H)
    else:
        for s in (-1, 1): f.limb((x + s * 5.6, y - 5), (x + s * 10.4, y - 8), 2.2, 1.8, H); f.limb((x + s * 10.4, y - 8), (x + s * 9.4, y - 14.6), 1.7, .5, H)
        f.ball((x, y - .6), 8.4, 7.8, YF); [tuft(f, (x + a, y + 5), 90 - a * 4, 5, 2.2, YF) for a in (-6, 6, -3, 3)]
        if v == 2: [f.line((x + a, y - 5), (x + a * 1.2, y), YF[2]) for a in (-4, 0, 4)]; return
        f.plate([(x - 6.4, y - 4), (x + 6.4, y - 4), (x + 6.8, y + 2), (x + 4, y + 6.4 + j * .7), (x - 4, y + 6.4 + j * .7), (x - 6.8, y + 2)], YS, n=(0, -.05), curve=.7)
        f.limb((x - 6.4, y - 4), (x + 6.4, y - 4), 1.8, 1.8, YF); f.ball((x, y + .8), 2.2, 1.5, YS)
        f.plate([(x - 4, y + 2.6), (x + 4, y + 2.6), (x + 3.4, y + 4.4 + j), (x - 3.4, y + 4.4 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False); [f.px(x + a, y + b, 'petal_white:4') for a in (-3, 2) for b in (3, 4)]
        for s in (-1, 1): q = x + s * 3.4 - .5; f.px(q, y - 1.4, 'petal_yellow:4'); f.px(q - s, y - 1.4, 'petal_yellow:3'); f.px(q, y - .4, 'petal_yellow:3'); f.px(q - s, y - .4, 'ink:0')
YETI = dict(leg=y_leg, arm=y_arm, trunk=y_trunk, head=y_head)
# ---- golems: rocks with fire between them (or cold, or light). o: rock, rockd (the far side), hot (what shows between the rocks), eyes, crack; grow(f, A, where, at, v)
# puts on what is their own: flames, snow and icicles, crystals.
def s_leg(f, a, b, far_, A, s=0):
    o = A['o']; c = o['rockd'] if far_ else o['rock']; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .6); f.limb(a, (b[0], b[1] - 2.6), 3.6, 3.0, o['hot']); boulder(f, (m[0], m[1] - 1.4), 6, 5.2, c, 3); boulder(f, (b[0] + (1.4 if not s else 0), b[1] - .8), 6.2, 4, c, 5 + s, n=7)
def s_arm(f, a, b, far_, A, s=0):
    o = A['o']; c = o['rockd'] if far_ else o['rock']; w = 1 if not s else -s; e = knee(a, b, 15, 15, (w if b[1] > a[1] else -w)); f.limb(a, e, 3.4, 3.2, o['hot']); f.limb(e, b, 3.2, 3.4, o['hot'])
    m = lambda p_, q_, u: (p_[0] + (q_[0] - p_[0]) * u, p_[1] + (q_[1] - p_[1]) * u); r = math.atan2(b[1] - e[1], b[0] - e[0]); G_ = o.get('grow')
    boulder(f, m(a, e, .7), 5.4, 5.6, c, 2); G_ and not far_ and G_(f, A, 'arm', m(e, b, .3), s); boulder(f, m(e, b, .34), 6.2, 5.8, c, 7, r * .3); boulder(f, (b[0], b[1] - .6), 6.6, 5.6, c, 4)
    o.get('lit') and [f.px(b[0] + q, b[1] + 1.4, o['lit']) for q in (-2.4, 0, 2.4)]; not far_ and boulder(f, (a[0] - (.6 if not s else -s * 1.4), a[1] - 1.4), 8, 7.2, c, 9 + s); G_ and not far_ and G_(f, A, 'shoulder', (a[0] - (.6 if not s else -s * 1.4), a[1] - 1.4), s)
def s_trunk(f, A, v=0):
    o = A['o']; hip, ch = A['hip'], A['ch']; R = o['rock']; G_ = o.get('grow'); G_ and G_(f, A, 'back', ch, v); f.limb((hip[0] + (0 if v else 1.4), hip[1]), ch, 6.4, 9, o['hot'])
    if v: boulder(f, (hip[0], hip[1] + .6), 9, 6, R, 2); boulder(f, (ch[0], ch[1] + 1.4), 14.4, 11.6, R, 1, n=9)
    else: boulder(f, (hip[0] - .6, hip[1] + .4), 9, 6.6, R, 2); boulder(f, (ch[0] - 1.4, ch[1] + .6), 13.6, 12.4, R, 1, n=9); boulder(f, (ch[0] - 10, ch[1] - 7), 6, 5, R, 6); boulder(f, (ch[0] - 3, ch[1] - 11.6), 6, 4.6, R, 8)
    if v == 1 and o.get('heart'): H = r5(o['heart']); f.ball((ch[0], ch[1] + 8), 5.2, 4.8, ['ink:0', H[0], H[1], H[2], H[3]]); f.ball((ch[0], ch[1] + 8.4), 3.2, 2.8, [H[2], H[2], H[3], H[4], H[4]], edge=False); [f.line((ch[0] + a, ch[1] + 4), (ch[0] + a, ch[1] + 12), r5(R)[1]) for a in (-2.4, 2)]
    if o.get('crack'):
        for (a, b), (c_, d) in ((((-9, 2), (-4, 5)), ((-4, 5), (-6, 10)), ((-4, 5), (2, 8))) if v == 0 else (((-10, -2), (-6, 3)), ((-6, 3), (-8, 8)), ((10, -2), (6, 3)), ((6, 3), (8, 7)))): f.line((ch[0] + a, ch[1] + b), (ch[0] + c_, ch[1] + d), o['crack'][0]); f.px(ch[0] + c_, ch[1] + d, o['crack'][1])
    G_ and G_(f, A, 'top', ch, v)
def s_head(f, h, p, v, A):
    o = A['o']; x, y = h; j = p['jaw']; R = o['rock']; Q = r5(R); M = o['maw']; E = o['eyes']; G_ = o.get('grow'); G_ and G_(f, A, 'head', h, v)
    if v == 0:
        f.plate([(x - 2, y + 2), (x + 8.6, y + 2.6), (x + 8, y + 7 + j), (x + 1, y + 7.4 + j)], R, n=(.1, .1), curve=.6); f.plate([(x + .6, y + 1.6), (x + 9, y + 1.6), (x + 8.4, y + 3.4 + j), (x + 1.6, y + 3.4 + j)], M, edge=False)
        f.plate([(x - 5, y + 3), (x - 5.4, y - 5), (x - .6, y - 8), (x + 5.4, y - 7), (x + 9.4, y - 2.6), (x + 9.6, y + 1.8), (x + 2, y + 2.4)], R, n=(-.05, -.15), curve=.75)
        f.plate([(x + .4, y - 3.6), (x + 9.4, y - 3), (x + 9, y - 1), (x + 1, y - 1.2)], o.get('brow', o['rockd']), edge=False); [f.px(x + a, y - 1.6 + b, c) for a, b, c in ((4, 0, E[0]), (5, 0, E[1]), (6, 0, E[2]), (4, 1, E[2]))] if not p['shut'] else f.line((x + 3, y - 1), (x + 6, y - 1), E[2])
        [f.px(x + a, y + 1.6, Q[3]) for a in (3, 6)]; f.line((x - 3, y - 4), (x + .6, y - 6), Q[4])
    else:
        f.plate([(x - 6, y + 2), (x + 6, y + 2), (x + 5, y + 6.6 + j), (x - 5, y + 6.6 + j)], R, n=(0, .1), curve=.6)
        v == 1 and f.plate([(x - 5, y + 2), (x + 5, y + 2), (x + 4.4, y + 3.6 + j), (x - 4.4, y + 3.6 + j)], M, edge=False)
        f.plate([(x - 7.6, y + 2.4), (x - 7.4, y - 4.6), (x - 3, y - 8), (x + 3.4, y - 7.8), (x + 7.4, y - 4), (x + 7.6, y + 2.4)], R, n=(0, -.15), curve=.75)
        if v == 2: f.line((x - 3, y - 4), (x + 1, y + 1), Q[1]); G_ and G_(f, A, 'brow', h, v); return
        f.plate([(x - 6.4, y - 3), (x + 6.4, y - 3), (x + 5.6, y - .6), (x - 5.6, y - .6)], o.get('brow', o['rockd']), edge=False); [f.px(x + s * 3.4 - .5 - (s if q else 0), y - 1.6 + (q == 2), E[q]) for s in (-1, 1) for q in (0, 1)]; [f.px(x + a, y + 2, Q[3]) for a in (-3, 0, 2)]
    G_ and G_(f, A, 'brow', h, v)
LV = ['basalt:0', 'basalt:1', 'basalt:2', 'basalt:4', 'basalt:5']; LD = ['coal:0', 'basalt:0', 'basalt:1', 'basalt:2', 'basalt:3']
GOLEM = dict(leg=s_leg, arm=s_arm, trunk=s_trunk, head=s_head)
SLAG = dict(GOLEM, rock=LV, rockd=LD, hot=['fire:1', 'fire:1', 'fire:2', 'fire:3', 'fire:3'], maw=['fire:2', 'fire:3', 'fire:4', 'fire:4', 'fire:5'], eyes=('fire:5', 'fire:4', 'fire:3'), crack=('fire:3', 'fire:4'), heart=['fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5'], lit='fire:3')
# ---- the spore hulk: a whole colony on two legs, its cap for a back
MC = ['cloth_white:0', 'cloth_white:1', 'cloth_white:2', 'cloth_white:3', 'cloth_white:4']; MD = ['cloth_gray:0', 'cloth_white:0', 'cloth_white:1', 'cloth_white:1', 'cloth_white:2']; CAP = 'petal_red'; GILL = ['cloth_red:0', 'fur_cream:0', 'fur_cream:1', 'fur_cream:2', 'fur_cream:3']
def m_leg(f, a, b, far_, A, s=0):
    c = MD if far_ else MC; f.limb(a, (b[0], b[1] - 3.6), 5.6, 4.8, c)
    for q in (-4, 0, 4): f.limb((b[0] + q * .5 + (1 if not s else 0), b[1] - 3), (b[0] + q * 1.25 + (1.4 if not s else 0), b[1] + .6), 2.4, 1.4, c, edge=q == 4)      # roots for toes
def m_arm(f, a, b, far_, A, s=0):
    c = MD if far_ else MC; w = 1 if not s else -s; e = knee(a, b, 15, 15, (w if b[1] > a[1] else -w)); f.limb(a, e, 4.8, 4.2, c); f.limb(e, b, 4.2, 4.8, c); f.line((a[0] + 1, a[1] + 4), (e[0] + .6, e[1] - 1), r5(c)[1])
    R = dark(CAP) if far_ else CAP; f.ball((b[0], b[1] - .8), 6.4, 5.6, R); [f.ball((b[0] + q, b[1] - .8 + z), r, r * .8, 'cloth_white', edge=False) for q, z, r in ((-2.4, -2, 1.5), (2, -2.8, 1.2), (1, 1.4, 1.3), (-3.6, 1.6, 1))]
    if not far_: f.ball(e, 2.8, 1.8, CAP); f.px(e[0] - 1, e[1] - 1, 'cloth_white:4')
def m_trunk(f, A, v=0):
    hip, ch = A['hip'], A['ch']; f.limb((hip[0] + (0 if v else 1), hip[1]), (ch[0], ch[1] + 2), 9.6, 11.4, MC)
    for a in ((-7, -3, 2, 6) if v else (-8, -4, 0, 4)): f.line((ch[0] + a, ch[1] + 5), (hip[0] + a * .8, hip[1] + 4), MC[1])
    for a, b, r in (((-9, 11, 3), (-7, 16, 2.4)) if v == 0 else ((8, 12, 2.6), (-8.6, 9, 3))): f.ball((ch[0] + a, ch[1] + b), r, r * .62, CAP); f.px(ch[0] + a - 1, ch[1] + b - 1, 'cloth_white:4')
def m_head(f, h, p, v, A):
    ch = A['ch']; j = p['jaw']
    if v == 0:
        x, y = ch[0] + 7.4, ch[1] + 1.4
        f.ball((x - 1, y + .6), 8.4, 7.6, MC, edge=False)
        f.plate([(x - 1.6, y + 2), (x + 7, y + 1.4), (x + 6, y + 3.8 + j), (x - .6, y + 4.2 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False); [f.px(x + a, y + b, 'petal_white:4') for a, b in ((0, 2.6), (3, 2.6), (5, 2.4), (1, 3.4 + j), (4, 3.2 + j))]
        if p['shut']: f.line((x + 1, y - 2), (x + 5, y - 2), 'ink:0')
        else: f.ball((x + 3.4, y - 2.4), 2.7, 2.2, 'ink', edge=False); [f.px(x + a, y + b, c) for a, b, c in ((3, -3, 'magic_green:4'), (4, -3, 'magic_green:3'), (3, -2, 'magic_green:3'), (4, -2, 'magic_green:4'))]
    elif v == 1:
        if 1:
            x, y = ch[0], ch[1] + 2.6
            f.ball((x, y), 9, 7.4, MC, edge=False); f.plate([(x - 5.4, y + 2), (x + 5.4, y + 2), (x + 4.4, y + 4.2 + j), (x - 4.4, y + 4.2 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False); [f.px(x + a, y + 2.6, 'petal_white:4') for a in (-4, -1, 2, 4)]; [f.px(x + a, y + 3.4 + j, 'petal_white:4') for a in (-2, 1)]
            for s in (-1, 1): f.ball((x + s * 4, y - 2), 2.6, 2.2, 'ink', edge=False); u = x + s * 4 - .5; f.px(u, y - 2.6, 'magic_green:4'); f.px(u - s, y - 2.6, 'magic_green:3'); f.px(u, y - 1.6, 'magic_green:3')
def m_cap(f, A, v=0):
    """The cap: its gills under the rim, then the dome with its spots, and young ones growing out of the top."""
    ch = A['ch']; p = A['p']; q = -p['up'] * 1.6; cx, cy, T = (ch[0] + .6, ch[1] - 5.6 + q, -.10 + p['hit'] * .2 - p['up'] * .16) if v == 0 else (ch[0], ch[1] - 5 + q, 0)
    f.ball((cx, cy + .6), 19, 3.8, GILL, rot=T); [f.line((cx + a * math.cos(T), cy + .6 + a * math.sin(T)), (cx + a * .86, cy + 3 + a * math.sin(T) * .8), GILL[1]) for a in range(-15, 16, 5)]
    for a, b in ((-8, 7), (0, 9), (7, 6)): t = (cx + a + T * 20, cy - 13 - b + abs(a) * .4); f.limb((cx + a * .8, cy - 9 + abs(a) * .5), t, 1.4, 1.1, MC); f.ball(t, 3, 2, CAP); f.px(t[0] - 1, t[1] - 1, 'cloth_white:4')
    f.ball((cx, cy + 1.4), 19.4, 15, CAP, rot=T, cut=lambda u, w: (-u * math.sin(T) + w * math.cos(T)) < -.6)
    for a, b, r in ((-12, -4, 2.8), (-4.6, -9, 3.4), (5, -7.4, 2.7), (12, -4, 2.3), (.6, -3.4, 2.0), (-8, -1.8, 1.4), (8.4, -11, 1.5)): u = (cx + a * math.cos(T) - b * math.sin(T), cy + a * math.sin(T) + b * math.cos(T)); f.ball(u, r, r * .72, 'cloth_white', edge=False)
SPORE = dict(cap=m_cap, leg=m_leg, arm=m_arm, trunk=m_trunk, head=m_head)
# ------------------------------------------------------------------ the dune stalker: it swims through the sand, and only comes up to strike
DC = ['desert:0', 'clay:1', 'clay:2', 'clay:4', 'clay:5']; DB = ['wheat:1', 'wheat:2', 'wheat:3', 'wheat:4', 'wheat:5']; DM = ['bark_dark:0', 'cloth_brown:0', 'cloth_brown:1', 'cloth_brown:1', 'cloth_brown:2']; FR = ['cloth_red:0', 'leaf_autumn:1', 'leaf_autumn:2', 'leaf_autumn:4', 'leaf_autumn:5']
SAND = ['desert:2', 'desert:4', 'desert:5', 'desert:6', 'desert:7']; BONE_ = ['bark_pale:1', 'marble:1', 'marble:3', 'marble:4', 'petal_white:4']
def sandheap(f, x, w, h, s=0):
    f.ball((x, G), w, h, SAND, cut=lambda u, v: v < .6); f.line((x - w * .5, G - h * .55), (x - w * .1, G - h * .82), 'desert:7'); f.line((x + w * .2, G - h * .4), (x + w * .6, G - h * .2), 'desert:4')
    for i, (a, b) in enumerate(((-1.06, 1.4), (1.04, 1.0), (-.9, 2.8), (.96, 2.6))): f.px(x + w * a + (s * (1 if a > 0 else -1)), G - b - (s if i > 1 else 0), 'desert:%d' % (6 if i % 2 else 5))
def arch(f, x, h, w, r):
    """One loop of its body, out of the sand and back in, with a band across it and a spine on top."""
    if h < 3: return sandheap(f, x, 5.4 + h, 2 + h * .3)
    S = curve_([(x - w, G + 2, r * .8), (x - w * .72, G - h * .62, r * .92), (x, G - h, r), (x + w * .72, G - h * .62, r), (x + w, G + 2, r)], 4); tube(f, S, DC)
    for i in range(3, len(S) - 3, 3): a = normal(S, i); q = pol(S[i][:2], a, S[i][2] * .96); f.plate([pol(q, a - 90, 1.7), pol(q, a - 12, 4.2), pol(q, a + 90, 1.7)], FR, n=(-.1, -.3)); u = S[i]; f.limb(pol(u, a, u[2] * .7), pol(u, a + 180, u[2] * .1), 1.4, .8, DM, edge=False)
    sandheap(f, x - w - .6, 5, 3); sandheap(f, x + w + .4, 5.4, 3.2)
def dhead(f, h, tilt, p):
    """A viper's head: a wedge with a heavy brow, horns over the eyes, spines behind."""
    j = p['jaw']; c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); H = lambda a, b: (h[0] + a * c - b * s, h[1] + a * s + b * c); fl = 1 + p['up'] * .5 + p['hit'] * .25
    for a, l in ((-168, 8), (-146, 10), (-122, 9.6), (168, 6.4)): b = H(-3, -.6); q = pol(b, a + tilt, l * fl); f.plate([pol(b, a + tilt - 90, 2.8), pol(pol(b, a + tilt, l * .5), a + tilt - 84, 2), q, pol(b, a + tilt + 90, 2.8)], FR, n=(-.2, -.2))
    f.limb(H(3.6, -4.2), H(-1.6, -9.4), 1.4, .5, dark(BONE_))
    f.limb(H(1, 2.6 + j * .5), H(10.4, 3.6 + j * 1.5), 3.4, 1.7, DB, bias=-.06)
    if j > .3: f.plate([H(1.4, 1.8), H(12.4, 1.6), H(10.6, 2.6 + j * 1.5), H(2.4, 3 + j * .8)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False)
    f.plate([H(-6.4, -3.4), H(-1, -6.4), H(5, -5), H(12, -1.4), H(13.6, 1), H(12.4, 2.6), H(2, 3), H(-5.4, 4)], DC, n=(0, -.12), curve=.8)
    f.line(H(-4, -.6), H(1, -.2), DM[2]); f.line(H(-3.4, .4), H(1.4, .8), DM[2]); f.line(H(4.4, -4.4), H(11, -1.2), DC[4]); f.px(*H(12, .4), 'ink:0')
    if j > .3: [f.limb(H(d, 2.2), H(d + .4, 2.2 + l), .95, .4, BONE_, edge=False, bias=.3) for d, l in ((10.6, 4.4), (4.4, 2.4))]; f.line(H(6, 3 + j), H(13.4 + j * .5, 3 + j * .9), 'cloth_red:3', False); f.px(*H(14.4 + j * .5, 2.2 + j * .9), 'cloth_red:3', False); f.px(*H(14.4 + j * .5, 4 + j * .9), 'cloth_red:3', False)
    else: f.line(H(1.4, 2.8), H(12, 2.4), DM[0]); f.px(*H(10, 3.4), 'petal_white:4'); f.px(*H(10, 4.4), 'petal_white:3')
    e = H(4.2, -1.6)
    if p['shut']: f.line(e, (e[0] + 3, e[1]), 'ink:0')
    else: f.ball((e[0] + .6, e[1]), 2.2, 1.7, 'ink', edge=False); [f.px(e[0] + a, e[1] + b, q) for a, b, q in ((0, -.4, 'magic_green:4'), (2, -.4, 'magic_green:3'), (0, .6, 'magic_green:3'), (1, -.4, 'ink:0'), (1, .6, 'ink:0'))]
    f.line(H(1.6, -4.2), H(7.4, -2.8), DM[1]); f.limb(H(1.4, -4.4), H(-1.4, -7), 1.9, 1.5, BONE_); f.limb(H(-1.4, -7), H(-6.4, -9.4), 1.5, .5, BONE_)
def stalker(p):
    f = fig(); up, hit, hurt = p['up'], p['hit'], p['shut']; x = 28 + p['dx'] * .4; ph = p['ph']; t = .30 if ph is None else ph / 4.
    # the loops behind it: they rise near the neck and sink away toward the tail
    for k in ((0, .5) if ph is not None else (.0,)): u = (t + k) % 1.; arch(f, x - 7.4 - (20 if ph is not None else 19) * u, (14 if ph is not None else 11 - up * 3) * math.sin(math.pi * u) + (2 if ph is None else 0), 5.2 if ph is not None else 6, 4.4 - u * .9)
    if ph is None: q = p['sw']; S = curve_([(x - 24, G + 1, 2.8), (x - 27, G - 6, 2.3), (x - 26 + q, G - 12, 1.6), (x - 29 + q * 2, G - 17, .7)], 4); tube(f, S, DC); [f.px(S[i][0], S[i][1], DM[2]) for i in (3, 6, 9)]; sandheap(f, x - 24, 4.4, 2.4)
    b = p['bob']; hd = (x + 14 + hit * 11 - up * 8 - hurt * 2, G - 32 + b * .8 - up * 9 + hit * 15 + hurt * 2); root = (x + 1, G + 2)
    S = curve_([(root[0], root[1], 6.2), (x - 2.4 - up * 2.4 + hit * 3, G - 13 - up * 2 + hit * 4, 6.3), (x + 2.4 - up * 6 + hit * 6, G - 25 - up * 6 + hit * 10, 5.8), (hd[0] - 2, hd[1] + 1, 5)], 5)
    tube(f, S, DC, belly=DB, side=1, w=.54)
    for i in range(2, len(S) - 3, 3): a = normal(S, i); u = S[i]; f.limb(pol(u, a, u[2] * .8), pol(u, a + 180, u[2] * .05), 1.6, .8, DM, edge=False); q = pol(u, a, u[2] * .94); f.plate([pol(q, a - 90, 1.6), pol(q, a - 10, 4.0), pol(q, a + 90, 1.6)], FR, n=(-.1, -.3))
    sandheap(f, root[0] - 1, 11.4 + (1.6 if ph is not None else 0), 5.2, 0 if ph is None else int(ph) % 2 + 1); dhead(f, hd, up * -14 + hit * 16 + hurt * 14, p); return f.done()
def stalkerf(o, back, st):
    f = fig(); A = ACT[0]; x = 32; w = 6.4 * st
    def loop(cy, cx, k, h=9.):      # a loop of it seen end on: a rounded hump with its bands and a spine
        f.limb((cx, cy - 2 * k), (cx, cy - h * k), 6 * k, 5 * k, DC); [f.line((cx - 4 * k, cy - h * k * a), (cx + 4 * k, cy - h * k * a), DM[2]) for a in (.2, .62)]; f.plate([(cx - 2 * k, cy - h * k - 3 * k), (cx, cy - h * k - 9 * k), (cx + 2 * k, cy - h * k - 3 * k)], FR, n=(0, -.3))
        f.ball((cx, cy + 1.6), 8.6 * k, 4 * k, SAND, cut=lambda u, v: v < 2.4 * k); f.line((cx - 5 * k, cy - .4), (cx - 1, cy - 1.4), 'desert:7')
    def neck(cy, H_):
        S = curve_([(x, cy - 3.4, 6.6), (x - w * .4, cy - H_ * .5, 6.2), (x, cy - H_, 5.4)], 5); tube(f, S, DC)
        for i in range(1, len(S) - 1, 2): f.line((S[i][0] - 3.6, S[i][1]), (S[i][0] + 3.6, S[i][1]), DB[1] if not back else DM[2])
        if not back: [f.limb((S[i][0], S[i][1]), (S[i + 1][0], S[i + 1][1]), 3.6, 3.4, DB, edge=False) for i in range(len(S) - 1)]; [f.line((S[i][0] - 3, S[i][1]), (S[i][0] + 3, S[i][1]), DB[1]) for i in range(1, len(S) - 1, 2)]
        else: [f.plate([(S[i][0] - 1.8, S[i][1] + 1), (S[i][0], S[i][1] - 4), (S[i][0] + 1.8, S[i][1] + 1)], FR, n=(0, -.3)) for i in range(1, len(S) - 1, 3)]
        f.ball((x, cy + 1), 12, 5.4, SAND, cut=lambda u, v: v < 2.6); f.line((x - 8, cy - .8), (x - 2, cy - 2.6), 'desert:7'); f.line((x + 3, cy - 1), (x + 8, cy + .6), 'desert:4')
    def frill(q, k): [f.plate([pol(q, a - 90, 2.8), pol(q, a, l * k), pol(q, a + 90, 2.8)], FR, n=(math.cos(math.radians(a)) * .2, -.25)) for a, l in ((-172, 11), (-8, 11), (-150, 13), (-30, 13), (-126, 12.4), (-54, 12.4), (-102, 10.6), (-78, 10.6))]
    k = 1.24 if A == 'up' else 1.1 if A else 1.
    if not back:
        loop(G - 19, x + w, .62); loop(G - 10, x - w * .9, .8); H_ = {'up': 25, 'hit': 8}.get(A, 17); neck(G - 3.4, H_); q = (x, G - 4 - H_ - 3); Z = 1.2 if A == 'hit' else 1.
        frill(q, k); j = {'up': 2.4, 'hit': 5}.get(A, 0)
        if j: f.ball((q[0], q[1] + 5 + j * .7), 5.4 * Z, 3 * Z, DB, bias=-.1)
        f.plate([(q[0] - 8 * Z, q[1] - 1), (q[0] - 5 * Z, q[1] - 5.6), (q[0] + 5 * Z, q[1] - 5.6), (q[0] + 8 * Z, q[1] - 1), (q[0] + 4.4 * Z, q[1] + 6), (q[0] - 4.4 * Z, q[1] + 6)], DC, n=(0, -.1), curve=.8)
        if j: f.plate([(q[0] - 4 * Z, q[1] + 4), (q[0] + 4 * Z, q[1] + 4), (q[0] + 3.4 * Z, q[1] + 5 + j), (q[0] - 3.4 * Z, q[1] + 5 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False); [f.limb((q[0] + s * 2.8 * Z, q[1] + 4.4), (q[0] + s * 2.8 * Z, q[1] + 8), .9, .4, BONE_, edge=False, bias=.3) for s in (-1, 1)]
        else: f.line((q[0] - 4, q[1] + 4.6), (q[0] + 3.4, q[1] + 4.6), DM[0]); [f.px(q[0] + s * 3 - .5, q[1] + 5.6, 'petal_white:4') for s in (-1, 1)]; f.line((q[0] - .5, q[1] + 6), (q[0] - .5, q[1] + 8), 'cloth_red:3', False) if st > 0 else None
        [f.px(q[0] - .5 + s * 1.4, q[1] + 2.6, 'ink:0') for s in (-1, 1)]; f.line((q[0] - .5, q[1] - 5), (q[0] - .5, q[1] - 1), DM[2])
        for s in (-1, 1): e = (q[0] + s * 4.4, q[1] - .4); f.ball(e, 2.1, 1.6, 'ink', edge=False); u = e[0] - .5; f.px(u, e[1] - .4, 'magic_green:4'); f.px(u - s, e[1] - .4, 'magic_green:3'); f.px(u, e[1] + .6, 'magic_green:3'); f.line((q[0] + s * 2 - .5, q[1] - 1.8), (q[0] + s * 6.6 - .5, q[1] - 3), DM[1]); f.limb((q[0] + s * 4.4, q[1] - 4.4), (q[0] + s * 7, q[1] - 8.4), 1.8, 1.3, BONE_); f.limb((q[0] + s * 7, q[1] - 8.4), (q[0] + s * 6, q[1] - 13), 1.3, .4, BONE_)
    else:
        H_ = {'up': 24, 'hit': 13}.get(A, 17); cy = G - 17; q = (x, cy - H_ - 3); neck(cy, H_); frill(q, k)
        f.ball((q[0], q[1]), 7, 5.6, DC); f.line((q[0] - .5, q[1] - 4.6), (q[0] - .5, q[1] + 3), DM[2]); [f.line((q[0] + s * 3 - .5, q[1] - 3), (q[0] + s * 4.4 - .5, q[1] + 2), DM[2]) for s in (-1, 1)]
        for s in (-1, 1): f.limb((q[0] + s * 4, q[1] - 3.6), (q[0] + s * 6.8, q[1] - 7.6), 1.8, 1.3, BONE_); f.limb((q[0] + s * 6.8, q[1] - 7.6), (q[0] + s * 5.8, q[1] - 12), 1.3, .4, BONE_)
        loop(G - 9, x + w * .9, .92, 10); f.limb((x - w * .8, G + 1), (x - w * 1.1, G - 6), 2.4, .8, DC); f.ball((x - w * .8, G - .6), 5, 2.2, SAND, cut=lambda u, v: v < .6)
    return f.done()
# ------------------------------------------------------------------ the brine eel: a moray as long as a boat, with a fin like a sail
EC = ['cloth_navy:0', 'water:1', 'water:2', 'water:4', 'water:6']; EBL = ['water_teal:1', 'water_teal:3', 'water_teal:5', 'water_teal:6', 'water_teal:7']; EFN = ['cloth_red:0', 'brass:1', 'gold:2', 'gold:4', 'gold:5']; NEED = ['marble:1', 'marble:3', 'petal_white:3', 'petal_white:4', 'petal_white:4']
BRINE = dict(col=EC, belly=EBL, fin=EFN, spot='magic_teal', eye='petal_yellow')      # the Mud Eel has colors of its own (art200_small.py)
def sail(f, S, i0, i1, h, EF, s=-1, w=0., n=3):
    """A fin along a body: one sheet, held up by spines."""
    lo = [pol(S[i][:2], normal(S, i, s), S[i][2] * .7) for i in range(i0, i1 + 1)]; m = i1 - i0; hi = []
    for q in range(m + 1): i = i0 + q; k = math.sin(math.pi * (.10 + .84 * q / m)) ** .6; hi.append(pol(S[i][:2], normal(S, i, s) - 14 * (1 if s < 0 else -1) + math.sin(q * 1.1 + w) * 7, S[i][2] + h * k + (1.2 if q % n == 0 else -.6)))
    f.plate(lo + hi[::-1], EF, n=(-.1, -.2), curve=.5); [f.line(lo[q], hi[q], EF[1] if q % (2 * n) else EF[2]) for q in range(0, m + 1, n)]
def ehead(f, h, tilt, p, o):
    """A moray's head: a high brow, a long jaw full of needles, a pale throat."""
    EC, EB, EF = r5(o['col']), r5(o['belly']), r5(o['fin']); SP_, EY = o['spot'], o['eye']; j = p['jaw'] + .5; c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); H = lambda a, b: (h[0] + a * c - b * s, h[1] + a * s + b * c); fl = 1 + p['up'] * .4
    f.plate([H(-4, 1), H(-10 * fl, -2.4), H(-12 * fl, 2.4), H(-10 * fl, 7), H(-4, 5)], EF, n=(-.2, 0)); [f.line(H(-4.6, 2.6), H(-11 * fl, a), EF[1]) for a in (0, 4.6)]
    f.plate([H(-4, 3), H(3, 3.4), H(11.6, 4 + j * 1.5), H(12.4, 5.6 + j * 1.5), H(8, 7.4 + j * 1.3), H(0, 8), H(-5, 6.4)], EB, n=(0, .1), curve=.7)
    f.plate([H(1, 2.4), H(13, 1.2), H(11.6, 4.2 + j * 1.5), H(3, 4 + j * .7)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False)
    f.plate([H(-6, -3.4), H(-1.6, -7.4), H(4, -6.6), H(9.6, -3.4), H(14, -.6), H(14.4, 1.4), H(12, 2.6), H(2, 3.4), H(-5.6, 5)], EC, n=(0, -.12), curve=.8)
    for i, d in enumerate((5, 7.2, 9.4, 11.6)): f.limb(H(d, 2.2), H(d + .2, 2.2 + (2.6 if i % 2 else 1.8) + j * .3), .75, .35, NEED, edge=False, bias=.3); f.limb(H(d - 1, 4 + j * 1.2), H(d - 1, 2.2 + j * 1.0), .75, .35, NEED, edge=False, bias=.3)
    f.px(*H(13.4, -.2), 'ink:0'); [f.line(H(-3 - i * 1.8, 1.4), H(-3.6 - i * 1.8, 5), EC[0]) for i in range(2)]; [f.px(*H(a, b), SP_ + ':4') for a, b in ((-3, -3.6), (0, -5), (8, -2))]
    e = H(3.6, -2.6)
    if p['shut']: f.line((e[0] - 1, e[1]), (e[0] + 2, e[1]), 'ink:0')
    else: f.ball((e[0] + .4, e[1]), 2.3, 2.1, 'ink', edge=False); [f.px(e[0] + a, e[1] + b, q) for a, b, q in ((-1, -1, EY + ':4'), (0, -1, EY + ':4'), (1, -1, EY + ':3'), (-1, 0, EY + ':4'), (0, 0, 'ink:0'), (1, 0, EY + ':3'), (0, 1, EY + ':3'))]
    f.line(H(1, -5), H(6.4, -4), EC[0])
def eel(p, o):
    EC, EB, EF = r5(o['col']), r5(o['belly']), r5(o['fin']); SP_ = o['spot']; f = fig(); up, hit, hurt = p['up'], p['hit'], p['shut']; x = 27 + p['dx'] * .5; ph = p['ph']; b = p['bob']; r = 5.4; gy = G - 1
    wv = lambda i: (0, -1.6, -.6, 0, 0)[i] if ph is None else 3.6 * (1 + math.sin(ph * math.pi / 2 - i * 1.7)) * (.6 + .4 * (i > 0)) * -1
    hd = (x + 14 + hit * 11 - up * 8 - hurt * 2, G - 28 + b * .8 - up * 9 + hit * 12 + hurt * 2)
    S = curve_([(x - 29, gy - 2.6 + wv(0) * .6 - (5 if ph is None else 1) - p['sw'], .9), (x - 23, gy - 2.6 + wv(0), 2.6), (x - 15, gy - 4 + wv(1), 4.2), (x - 6, gy - r + wv(2) * .8, 5.2), (x + 2.6, gy - r - .6, 5.7), (x + 8 - up * 1.6, gy - 11 - up * 1.4 + hit * 1.4, 5.6), (x + 5.6 - up * 5 + hit * 7, G - 21 - up * 6 + hit * 8, 5.2), (hd[0] - 3, hd[1] + 1, 5)], 4)
    sail(f, S, 1, len(S) - 3, 6.4 + up * 1.4, EF, w=(ph or 0) * 1.57); tube(f, S, EC, belly=EB, side=1, w=.5)
    for i in range(3, len(S) - 3, 3): a = normal(S, i); u = pol(S[i][:2], a, S[i][2] * .3); f.px(u[0], u[1], SP_ + ':4'); f.px(u[0] + 1, u[1], SP_ + ':3')
    ehead(f, hd, up * -12 + hit * 14 + hurt * 14, p, o); return f.done()
def eelf(o, back, st):
    EC, EB, EF = r5(o['col']), r5(o['belly']), r5(o['fin']); SP_, EY = o['spot'], o['eye']; f = fig(); A = ACT[0]; x = 32; w = 8.4 * (st or .35) * (.7 if A else 1)
    pt = [(x + w * math.sin(i * 1.45 + .3) * (.4 + .6 * min(1, i / 2)), G - 42 + i * 7.3) for i in range(6)]
    def bod(P_, R, fin=True):
        S = curve_([(a, b_, r) for (a, b_), r in zip(P_, R)], 4); tube(f, S, EC)
        for i in range(1, len(S) - 1):
            if fin and i % 2 == 0: f.plate([(S[i][0] - 1.6 * S[i][2] / 5, S[i][1] + 1.4), (S[i][0], S[i][1] - 6.4 * S[i][2] / 5), (S[i][0] + 1.6 * S[i][2] / 5, S[i][1] + 1.4)], EF, n=(0, -.2), edge=False)
            if i % 4 == 1: f.px(S[i][0] - S[i][2] * .55, S[i][1], SP_ + ':4'); f.px(S[i][0] + S[i][2] * .55 - 1, S[i][1], SP_ + ':4')
        return S
    if not back:
        H_ = {'up': 22, 'hit': 8}.get(A, 15); bod(pt, (1, 2.4, 3.6, 4.6, 5.4, 5.6)); n = curve_([(pt[5][0], G - 6.6, 5.6), (x + w * .2, G - 6 - H_ * .5, 5.6), (x, G - 6 - H_, 5)], 4); tube(f, n, EC); [f.limb(n[i][:2], n[i + 1][:2], 3.4, 3.2, EB, edge=False) for i in range(len(n) - 1)]
        q = (x, G - 8 - H_); Z = 1.16 if A == 'hit' else 1.; j = {'up': 2.6, 'hit': 5}.get(A, .8)
        for s in (-1, 1): f.plate([(q[0] + s * 5, q[1] - 2), (q[0] + s * 12, q[1] - 5 - (3 if A else 0)), (q[0] + s * 13, q[1] + .6), (q[0] + s * 10.6, q[1] + 5), (q[0] + s * 5, q[1] + 4)], EF, n=(s * .2, -.1)); [f.line((q[0] + s * 6, q[1] + 1), (q[0] + s * 12, q[1] + a), EF[1]) for a in (-3, 2)]
        f.plate([(x - 2, q[1] - 5), (x, q[1] - 12), (x + 2, q[1] - 5)], EF, n=(0, -.3)); f.ball((q[0], q[1] + 4.4 + j * .7), 5.4 * Z, 3.4 * Z, EB); f.plate([(q[0] - 5 * Z, q[1] + 2), (q[0] + 5 * Z, q[1] + 2), (q[0] + 4 * Z, q[1] + 4 + j), (q[0] - 4 * Z, q[1] + 4 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False)
        f.ball((q[0], q[1] - 1.6), 7 * Z, 5.4 * Z, EC); [f.limb((q[0] + a * Z, q[1] + 2.6), (q[0] + a * Z, q[1] + 5 + (a in (-3.4, 3.4))), .75, .35, NEED, edge=False, bias=.3) for a in (-3.4, -1.2, 1.2, 3.4)]; [f.px(q[0] - .5 + s, q[1] + 1.4, 'ink:0') for s in (-1, 1)]
        for s in (-1, 1): e = (q[0] + s * 3.8, q[1] - 2.4); f.ball(e, 2.1, 2, 'ink', edge=False); u = e[0] - .5; f.px(u, e[1] - .6, EY + ':4'); f.px(u - s, e[1] - .6, EY + ':3'); f.px(u, e[1] + .4, EY + ':3'); f.line((q[0] + s * 1.6 - .5, q[1] - 4), (q[0] + s * 6 - .5, q[1] - 5), EC[0])
    else:
        H_ = {'up': 22, 'hit': 12}.get(A, 13); y0 = G - 34; q = (x, y0 - H_)
        for s in (-1, 1): f.plate([(q[0] + s * 5, q[1] - 2), (q[0] + s * 12, q[1] - 5 - (3 if A else 0)), (q[0] + s * 13, q[1] + .6), (q[0] + s * 10.6, q[1] + 5), (q[0] + s * 5, q[1] + 4)], EF, n=(s * .2, -.1)); [f.line((q[0] + s * 6, q[1] + 1), (q[0] + s * 12, q[1] + a), EF[1]) for a in (-3, 2)]
        f.ball((q[0], q[1]), 7, 5.8, EC); pt = [(x, q[1] + 2), (x + w * .3, y0 - 2)] + [(x + w * math.sin(i * 1.45 + .3), y0 + 5 + i * 6.6) for i in range(5)]; bod(pt, (4.8, 5.4, 5.8, 5.2, 4.2, 2.8, .8))
    return f.done()
# ------------------------------------------------------------------ on six legs, and on eight
def bugleg(f, a, b, hi, c, r=1.5, band=None):
    """A leg with its knee up in the air: thick to the knee, thin to the point."""
    k = ((a[0] * .42 + b[0] * .58), min(a[1], b[1]) - hi); f.limb(a, k, r * 1.05, r * .92, c); f.limb(k, b, r * .86, r * .42, c); band and (f.px(k[0], k[1] - .4, band), f.px((k[0] + b[0]) / 2, (k[1] + b[1]) / 2, band))
# ------------------------------------------------------------------ the mold crawler: an ant the size of a dog, and the mold that walks it
AC = ['cloth_red:0', 'fur_fox:1', 'fur_fox:2', 'fur_fox:3', 'fur_fox:5']; AK = ['ink:0', 'cloth_red:0', 'fur_fox:0', 'fur_fox:0', 'fur_fox:1']; ML = ['leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'leaf_teal:4']; GL = ['magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4']; ST = ['fur_cream:0', 'fur_cream:1', 'fur_cream:2', 'fur_cream:3', 'fur_cream:4']
def shroom(f, b, t, r, k=1.):
    """One of the caps growing out of it: a pale stalk, a glowing cap, pale spots."""
    m = ((b[0] + t[0]) / 2 + (t[1] - b[1]) * .08, (b[1] + t[1]) / 2); f.limb(b, m, 1.5 * k, 1.2 * k, ST); f.limb(m, t, 1.2 * k, 1.0 * k, ST); f.ball((t[0], t[1] + .4), r, r * .9, GL, cut=lambda u, v: v < .7); f.line((t[0] - r + 1, t[1] + 1), (t[0] + r - 1.6, t[1] + 1), ST[1]); f.px(t[0] - r * .4, t[1] - r * .4, 'petal_white:4'); r > 3.4 and f.px(t[0] + r * .4, t[1] - r * .2, 'petal_white:4')
def mandible(f, a, j, c=('brass:1', 'brass:2', 'brass:3', 'brass:4', 'brass:5')):
    c = list(c); f.limb(a, (a[0] + 4.4, a[1] + 1.0 + j * .5), 1.6, 1.3, c); f.limb((a[0] + 4.4, a[1] + 1.0 + j * .5), (a[0] + 6.6 - j * .3, a[1] + 3.8 + j * .2), 1.3, .5, c)
def crawler(p):
    f = fig(); up, hit, hurt = p['up'], p['hit'], p['shut']; ph = p['ph']; x = 28 + p['dx'] * .7; y = 48 + p['bob'] * .7 - up * 1.6; s = p['sw']; ab = (x - 12.4, y - 3 + up * 3 - hit * 1.6); th = (x + 2, y - up * 2.4 + hit * .4); hd = (x + 13.4 + hit * 3 - up * 2.4, y - 2.4 - up * 6 + hit * 2.4 + hurt * 2)
    def legs(far_):
        c = AK if far_ else AC
        for i, (ax, fx, hi, k) in enumerate(((-3.4, -14, 6, .0), (0, 1, 8, .5), (3.4, 15, 7, .0))):
            gx, gy = gait(ph, k + (.5 if far_ else 0), 3.4, 3.); a = (th[0] + ax, th[1] + 1.6); b = (x + 2 + fx + (4.6 if far_ else 0) + gx, G - 1 - gy - (1 if far_ else 0))
            if up and i == 2: b = (x + 20 + (2 if far_ else 0), y - 9 - up * 5 + (0 if far_ else 3))
            if hit and i == 2: b = (b[0] + 5 * hit, b[1])
            bugleg(f, a, b, hi, c, 1.6, None if far_ else AC[4])
    legs(True)
    # the abdomen: three plates, and the mold that has broken through them
    f.ball(ab, 11.4, 8.8, AC, rot=-.16 - up * .1); [f.ball((ab[0] + 4 - i * 6.2, ab[1] - .6 + i * .9), 6.6 - i * .5, 8.4 - i * 1.4, AC, rot=-.1) for i in (1, 2)]
    f.ball((ab[0] - 4, ab[1] - 4.8), 7.4, 3.6, ML); [f.ball((ab[0] + a, ab[1] + b), r, r * .8, ML, edge=False) for a, b, r in ((-9.6, -1.4, 2.2), (2.6, -3.4, 2.4), (-3, -.8, 2))]; [f.px(ab[0] + a, ab[1] + b, ML[4]) for a, b in ((-8, -6), (-1, -6), (-5, -3), (2, -4))]
    for a, b, h, l, r, k in ((-1.4, -6.4, 4, 13, 4.0, 1.), (-9, -4.4, -3.4, 8.4, 3.2, .85), (4.4, -4, 7.8, 7, 2.6, .8), (-5, -6.4, -5, 17.6, 4.8, 1.15)): shroom(f, (ab[0] + a, ab[1] + b), (ab[0] + h * .7 + a * .5 + s * .8, ab[1] + b - l - up * 1.2), r, k)
    f.limb((ab[0] + 8, ab[1] + 1.6), (th[0] - 3, th[1] + .4), 2.4, 2.4, AK); f.ball(th, 5.8, 5, AC); f.ball((th[0] - 1, th[1] - 2.4), 2.6, 1.6, ML, edge=False); legs(False)
    # the head: jaws like tongs, an eye gone white, and a cap growing out of its brow
    j = p['jaw']; f.limb(th, hd, 2.6, 3, AC); mandible(f, (hd[0] + 3.4, hd[1] + 1.4), j + .6, ('bark_dark:0', 'brass:0', 'brass:1', 'brass:2', 'brass:3'))
    for d, a1, a2 in ((1.6, -58, -14), (-.4, -72, -30)): b = (hd[0] + 1 + d, hd[1] - 4); m = pol(b, a1 + s * 6 - up * 10, 7.6); f.limb(b, m, .95, .75, AC if d < 0 else AK); f.limb(m, pol(m, a2 + s * 10 - up * 16, 7), .75, .5, AC if d < 0 else AK)
    f.ball(hd, 6.4, 5.8, AC); mandible(f, (hd[0] + 3, hd[1] + 3), j); f.ball((hd[0] - 2.4, hd[1] - 3.4), 3.4, 2.4, ML, edge=False); shroom(f, (hd[0] - 2.6, hd[1] - 4.4), (hd[0] - 5 + s * .6, hd[1] - 11.4), 3., .9)
    if hurt: f.line((hd[0] + 1, hd[1] - .4), (hd[0] + 4, hd[1] - .4), 'ink:0')
    else: f.ball((hd[0] + 2.6, hd[1] - .8), 2.5, 2.3, 'ink', edge=False); f.ball((hd[0] + 2.6, hd[1] - .8), 1.6, 1.5, GL, edge=False, bias=.3); f.px(hd[0] + 2, hd[1] - 1.6, 'petal_white:4')
    [f.px(ab[0] + a + s * b * .3, ab[1] - b, GL[3 + i % 2], False) for i, (a, b) in enumerate(((-13, 17), (10, 24), (-10, 27)))]      # spores
    return f.done()
def crawlerf(o, back, st):
    f = fig(); A = ACT[0]; x = 32; y = 47 + {'up': -3, 'hit': .6}.get(A, 0); s = st * .8
    def legs(row, c):
        for z in (-1, 1):
            for i in row:
                w, hi, by = ((13, 7, -7), (18, 8, -3.4), (15, 7, 0))[i]; lf = 2.4 if (i + (z > 0) + (st > 0)) % 2 and st else 0; b = (x + z * w, G - 1 + by - lf); a = (x + z * 3.4, y - 3 + i * 2)
                if A == 'up' and i == (2 if not back else 0): b = (x + z * 13, y - 14)
                k = (x + z * (w * .62 + 2), min(a[1], b[1]) - hi * .8); f.limb(a, k, 1.7, 1.5, c); f.limb(k, b, 1.4, .7, c); f.px(k[0], k[1] - .4, AC[4])
    def abdomen(q, k):
        f.ball(q, 10.4 * k, 9.4 * k, AC); f.ball((q[0], q[1] - 4.6 * k), 8 * k, 4 * k, ML); [f.ball((q[0] + a * k, q[1] + b * k), 2 * k, 1.7 * k, ML, edge=False) for a, b in ((-6, -.6), (5, .4), (0, 0))]
        for a, l, r in ((-7, 9, 3.2), (7, 8, 2.9), (0, 17, 4.8), (-3.6, 13, 3.6), (4, 12.4, 3.4)): shroom(f, (q[0] + a * .8 * k, q[1] - 5 * k), (q[0] + a * 1.15 * k + s, q[1] - (5 + l) * k), r * k, k)
    if not back:
        legs((0,), AK); abdomen((x, y - 9), .9); legs((1,), AC); f.ball((x, y - 1), 6, 5, AC); legs((2,), AC); q = (x, y + 3 + {'up': -3, 'hit': -.4}.get(A, 0)); Z = 1.14 if A == 'hit' else 1.; j = {'up': 3.4, 'hit': 1}.get(A, 0)
        for z in (-1, 1): m = (q[0] + z * 6, q[1] - 10); f.limb((q[0] + z * 2, q[1] - 4), m, .95, .75, AC); f.limb(m, (m[0] + z * 6, m[1] - 1.4 + s * z), .75, .5, AC)
        f.ball(q, 6.8 * Z, 6 * Z, AC); f.ball((q[0], q[1] - 3.6), 3.6, 2.2, ML, edge=False); shroom(f, (q[0], q[1] - 4.4), (q[0] + s * .5, q[1] - 11), 3, .9)
        for z in (-1, 1):
            f.limb((q[0] + z * 2, q[1] + 4), (q[0] + z * (5.4 + j), q[1] + 7), 1.6, 1.3, ['brass:1', 'brass:2', 'brass:3', 'brass:4', 'brass:5']); f.limb((q[0] + z * (5.4 + j), q[1] + 7), (q[0] + z * (2 + j * 1.2), q[1] + 11), 1.3, .5, ['brass:1', 'brass:2', 'brass:3', 'brass:4', 'brass:5'])
            e = (q[0] + z * 3.8, q[1] - .4); f.ball(e, 2.4, 2.3, 'ink', edge=False); f.ball(e, 1.6, 1.5, GL, edge=False, bias=.3); f.px(e[0] - 1, e[1] - 1, 'petal_white:4')
    else:
        q = (x, y - 13 + {'up': -2, 'hit': 1}.get(A, 0)); [(f.limb((q[0] + z * 2, q[1] - 3), (q[0] + z * 6, q[1] - 9), .95, .75, AC), f.limb((q[0] + z * 6, q[1] - 9), (q[0] + z * 12, q[1] - 10 + s * z), .75, .5, AC)) for z in (-1, 1)]; f.ball(q, 6, 5.2, AC); f.ball((x, y - 7), 5.8, 5, AC); legs((0, 1), AC); legs((2,), AC); abdomen((x, y + 3), 1.04); [f.line((x - 6 + i, y + 6 + i * 2.6), (x + 6 - i, y + 6 + i * 2.6), AC[1]) for i in (0, 1)]
    return f.done()
# ------------------------------------------------------------------ the web lurker: a widow as big as a cart
WK = ['ink:0', 'coal:1', 'coal:2', 'slate:3', 'slate:4']; WD = ['ink:0', 'ink:0', 'coal:1', 'coal:1', 'coal:2']; WV = ['cloth_purple:0', 'crystal_violet:0', 'cloth_purple:2', 'crystal_violet:2', 'crystal_violet:4']; RED = ['cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:3', 'cloth_red:4']; FG = ['bark_pale:1', 'marble:1', 'marble:3', 'marble:4', 'petal_white:4']
def widow(f, c, rx, ry, k=1.):
    """The great round abdomen, a red hourglass on it."""
    f.ball(c, rx, ry, WV); a, b = c[0], c[1]; f.plate([(a - 3.8 * k, b - 5.6 * k), (a + 3.8 * k, b - 5.6 * k), (a + .9 * k, b - 1 * k), (a + 3.8 * k, b + 3.8 * k), (a - 3.8 * k, b + 3.8 * k), (a - .9 * k, b - 1 * k)], RED, n=(-.2, -.3), curve=.3); f.px(a - rx * .5, b - ry * .62, 'petal_white:4'); f.px(a - rx * .5 + 1, b - ry * .62, 'petal_violet:4'); f.px(a - rx * .62, b - ry * .44, 'petal_violet:4')
def lurker(p):
    f = fig(); up, hit, hurt = p['up'], p['hit'], p['shut']; ph = p['ph']; x = 29 + p['dx'] * .6; y = 48 + p['bob'] * .8 - up * 3 + hit * 1; ab = (x - 11.6, y - 5 + up * 4.4 - hit * 2); th = (x + 4, y - up * 1.6); hd = (th[0] + 6.4 + hit * 2, th[1] + .4 - up * 3 + hit * 1.6 + hurt * 1.6)
    def legs(far_, who):
        c = WD if far_ else WK
        for i in who:
            ax, fx, hi = ((-3, -25, 13), (-1, -10, 12), (1.6, 13, 14), (3.4, 25, 12))[i]; gx, gy = gait(ph, (i % 2) * .5 + (.5 if far_ else 0), 3.2, 3.4); b = (x + 3 + fx + (3.4 if far_ else 0) * (1 if i > 1 else -.4) + gx, G - 1 - gy - (2 if far_ else 0)); hh = hi
            if i == 3 and up: b = (x + 24 + (3 if far_ else 0), y - 17 - up * 5 + (0 if far_ else 4)); hh = 5
            if i == 3 and hit: b = (x + 31 + (2 if far_ else 0), G - 2); hh = 10
            a = (th[0] + ax, th[1]); k = (a[0] * .44 + b[0] * .56, min(a[1], b[1]) - hh + (1.4 if far_ else 0)); f.limb(a, k, 1.75, 1.45, c); f.limb(k, b, 1.35, .55, c)
            if not far_: f.px(k[0], k[1] - .6, RED[3]); f.px(k[0] + 1, k[1] - .6, RED[3]); u = (k[0] * .55 + b[0] * .45, k[1] * .55 + b[1] * .45); f.px(u[0], u[1], RED[2]); f.px(u[0], u[1] + 1, RED[3])
    legs(True, (0, 1, 2, 3)); legs(False, (0,)); f.limb((ab[0] + 7, ab[1] + 3), (th[0] - 3, th[1]), 2.4, 2.4, WK); widow(f, ab, 11.4, 10); f.limb((ab[0] - 10.4, ab[1] + 3.4), (ab[0] - 13, ab[1] + 5), 1.7, .8, WK)
    f.ball(th, 6.2, 5, WK); legs(False, (1, 2)); f.ball(hd, 5.2, 4.8, WK)
    # fangs, feelers and a cluster of eyes
    j = p['jaw']; [(f.ball((hd[0] + d, hd[1] + 3.6), 1.9, 1.8, WK), f.limb((hd[0] + d + .4, hd[1] + 4.6), (hd[0] + d + 1.6 + j * .5, hd[1] + 9.6), 1.2, .4, FG)) for d in (1, 4)]; f.px(hd[0] + 5.6 + j * .5, hd[1] + 10.4, 'magic_green:4', False)
    if hurt: [f.line((hd[0] + a, hd[1] - 1), (hd[0] + a + 1, hd[1] - 1), RED[1]) for a in (0, 3)]
    else: f.ball((hd[0] + 2.6, hd[1] - 1.4), 1.7, 1.6, RED, edge=False, bias=.3); [f.px(hd[0] + a, hd[1] + b, 'magic_red:%d' % c) for a, b, c in ((2, -2, 4), (-.6, -1, 3), (-.6, 0, 4), (4.6, -2.6, 4), (.6, -3.4, 3), (4.6, .4, 3))]; f.px(hd[0] + 2, hd[1] - 2, 'petal_white:4')
    legs(False, (3,)); return f.done()
def lurkerf(o, back, st):
    f = fig(); A = ACT[0]; x = 32; y = 47 + {'up': -4, 'hit': .8}.get(A, 0)
    def legs(who, c):
        for z in (-1, 1):
            for i in who:
                w, hi, by = ((19, 12, -11), (26, 13, -5), (25, 12, 1), (14, 11, 0))[i]; by = min(by, 0); lf = 2.6 if st and (i + (z > 0) + (st > 0)) % 2 else 0; b = (x + z * w, G - 1 + by - lf); a = (x + z * 3.4, y - 2 + i); hh = hi
                if A == 'up' and i == 3 and not back or A == 'up' and i == 0 and back: b = (x + z * 15, y - 22); hh = 1
                if A == 'hit' and i == 3 and not back: b = (x + z * 6, G - 1.2); hh = 9
                k = (x + z * (w * .64), min(a[1], b[1]) - hh * .82); f.limb(a, k, 1.75, 1.45, c); f.limb(k, b, 1.35, .55, c)
                if c is WK: f.px(k[0] - .5, k[1] - .6, RED[3]); f.px(k[0] + .5, k[1] - .6, RED[3]); u = (k[0] * .55 + b[0] * .45, k[1] * .55 + b[1] * .45); f.px(u[0], u[1], RED[2]); f.px(u[0], u[1] + 1, RED[3])
    if not back:
        legs((0,), WD); widow(f, (x, y - 8), 10.8, 9.4, .9); legs((1, 2), WK); f.ball((x, y - .4), 6.2, 5, WK); legs((3,), WK); q = (x, y + 2.6); Z = 1.14 if A == 'hit' else 1.; f.ball(q, 5.8 * Z, 5 * Z, WK); j = 1.6 if A else 0
        for z in (-1, 1): f.ball((q[0] + z * 2.2, q[1] + 4), 2, 1.9, WK); f.limb((q[0] + z * 2.4, q[1] + 5), (q[0] + z * (1.4 + j), min(q[1] + 10 + (A == 'hit'), G - 3.8)), 1.3, .4, FG); f.ball((q[0] + z * 2.9, q[1] - .6), 1.6, 1.6, RED, edge=False, bias=.3); f.px(q[0] + z * 2.9 - 1, q[1] - 1.4, 'petal_white:4'); [f.px(q[0] + z * a - .5, q[1] + b, 'magic_red:%d' % c) for a, b, c in ((5, -2.4, 4), (1.2, -3.4, 4), (3.2, -3.6, 3), (.5, -1, 3))]
    else: legs((0,), WK); f.ball((x, y - 9), 5.4, 4.6, WK); f.ball((x, y - 5), 6.2, 5, WK); legs((1, 2), WK); legs((3,), WK); widow(f, (x, y + 1), 11.6, 10.4, 1.06); f.limb((x, y + 10), (x, y + 13), 1.7, .9, WK)
    return f.done()

SP = side_poses(); F1, F2 = P(sw=.6, ph=1), P(sw=-.6, bob=1, ph=3)
def fr_q(o): return lambda: [quad(p, o) for p in SP] + [quadf(o, False, 1), quadf(o, False, -1), quadf(o, True, 1), quadf(o, True, -1)]
def fr_h(o): return lambda: [hulk(p, o) for p in SP] + [hulkf(o, False, 1), hulkf(o, False, -1), hulkf(o, True, 1), hulkf(o, True, -1)]
def fr_b(o): return lambda: [bird(p, o) for p in SP] + [birdf(o, False, 1), birdf(o, False, -1), birdf(o, True, 1), birdf(o, True, -1)]
def fr_n(fn, o=None):
    """The ones of 1.21.0: fn is their side view, fn + 'f' the other."""
    def go(): z = globals(); ff = z[fn + 'f']; return [z[fn](p, o) if o else z[fn](p) for p in SP] + [ff(o, False, 1), ff(o, False, -1), ff(o, True, 1), ff(o, True, -1)]
    return go
def fr_v(fn): return lambda: [fn(p) for p in SP] + [fn(F1, v=1), fn(F2, v=1), fn(F1, v=2), fn(F2, v=2)]
def fr_f(fn): return lambda: [fn(P(**dict(p, ph=None if fn is not prism else p['ph'], bob=(0, 1, 0, -1, 0, 1, 0, 0, 0, -1, 0)[i], sw=(0, 1, 1, .4, -.6, 0, -1, -2, 1.5, -1.4, -1)[i]))) for i, p in enumerate(SP)] + [fn(P(sw=.5, **AP()), v=1), fn(P(sw=-.5, bob=1, **AP()), v=1), fn(P(sw=.5, **AP()), back=True, v=2), fn(P(sw=-.5, bob=1, **AP()), back=True, v=2)]
BEASTS = {
    'foe_mauler': fr_n('boar', MAULER),
    'foe_magmahound': fr_q(dict(col='basalt', body=6.8, leg=14, long=11, neck=8, nh=8, ear=6, mane='fire', tail='fire', snout=9, cracks=1, eye='fire', paw='coal', thin=.92)), 'foe_dusthyena': fr_q(dict(col=['bark_pale:0', 'bark_pale:1', 'wood_light:2', 'wood_light:3', 'wood_light:4'], body=7.2, leg=13, long=11, hump=5, rump=.74, neck=8, nh=6, ear=5, mane='bark_dark', mh=6, tail='brush', spots='bark_dark', snout=8, muzzle='bark_dark', eye='petal_yellow', paw='bark_dark')),
    'foe_bonehound': fr_q(dict(col=['bark_pale:1', 'marble:0', 'marble:1', 'marble:2', 'marble:4'], body=6.8, leg=14, long=11, neck=8, nh=8, ear=0, bones=1, thin=.62, tail='whip', snout=9, eye='magic_red')),
    'foe_lurker': fr_n('lurker'), 'foe_scarab': lambda: [beetle(p) for p in SP] + [beetlef(False, 0), beetlef(False, 1), beetlef(True, 0), beetlef(True, 1)], 'foe_moldcrawler': fr_n('crawler'),
    'foe_snapper': lambda: [crab(p) for p in SP] + [crab(F1, front_=True), crab(F2, front_=True), crab(F1, back=True), crab(F2, back=True)], 'foe_shardstalker': lambda: [scorpion(p) for p in SP] + [scorpion(F1, front_=True), scorpion(F2, front_=True), scorpion(F1, back=True), scorpion(F2, back=True)],
    'foe_yeti': fr_n('ape', YETI), 'foe_sporehulk': fr_n('ape', SPORE), 'foe_slaggolem': fr_n('ape', SLAG),
    'foe_murdercrow': fr_b(dict(col=['ink:0', 'ink:1', 'cloth_navy:1', 'cloth_navy:2', 'water:5'], leg=8, legc='coal', beakc='brass', beak=8, nx=9, ny=8, z=.94)), 'foe_vulture': fr_b(dict(col='bark_dark', leg=11, legc='brass', beakc='brass', beak=7, hook=2, nx=12, ny=11, neckc='petal_red', headc=['berry:1', 'berry:2', 'petal_red:3', 'petal_red:4', 'skin_2:3'], ruff='marble', eye='petal_yellow', z=1.12)),
    'foe_chillwraith': fr_f(ghost), 'foe_prismeye': fr_f(prism), 'foe_gravewisp': fr_f(wisp),
    'foe_dunestalker': fr_n('stalker'), 'foe_brineeel': fr_n('eel', BRINE),
    'foe_leech': fr_v(leech), 'foe_gulper': fr_v(gulper), 'foe_stump': fr_v(stumpy), 'foe_gourd': fr_v(gourd)}
for n_ in ('foe_snapper', 'foe_gulper', 'foe_shardstalker'): BEASTS[n_ + '_open'] = opened(BEASTS[n_])
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q not in ('view', 'edges')] or list(BEASTS)
    if 'view' in sys.argv:
        m = Image.new('RGB', (12 * 160, ((len(a) + 1) // 2) * 150), (86, 128, 74))
        for i, n in enumerate(a):
            fr = BEASTS[n]()
            for j, q in enumerate((0, 3, 9, 7, 11, 13)): t = Image.fromarray(fr[q]).resize((160, 160), 0); m.paste(t, (i % 2 * 960 + j * 160, i // 2 * 150 - 10), t)
            b = [k for k, q in enumerate(fr) if (q[:, 1, 3] > 0).any() or (q[:, -2, 3] > 0).any() or (q[1, :, 3] > 0).any()]
            if b: print(n, 'touches its frame in', b)
        m.save('/tmp/beasts.png'); print(m.size)
    else: [install(n, BEASTS[n]) for n in a]
