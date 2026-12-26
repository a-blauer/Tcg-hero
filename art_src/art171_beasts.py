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
    A = ACT[0]; y += {'up': -1.6, 'hit': 1}.get(A, 0)      # it rears a little, one paw up; then it comes down on you, jaws first
    for s in (-1, 1): lf = (8 if A == 'up' else 0 if A else 2.2) if s == st else 0; f.limb((x + s * 4.4, y + 2), (x + s * 5, G - 3 - lf), 3 * th, 2 * th, c); f.ball((x + s * 5.2, G - 2 - lf), 2.7, 1.9, o.get('paw', c), cut=lambda u, v: v < 1.4)
    f.ball((x, y), B * 1.02, B * 1.08, c, edge=False)
    if o.get('bones'): [f.line((x - 5, y - 3 + i * 3), (x + 5, y - 3 + i * 3), 'ink:1') for i in range(3)]
    if o.get('cracks'): f.line((x - 4, y - 3), (x + 1, y + 2), 'fire:3'); f.line((x + 1, y + 2), (x + 4, y - 1), 'fire:3')
    m = o.get('mane'); hy = y - o.get('nh', 5) - 1 - (D * .75 if back else 0) + {'up': -3, 'hit': 2.4 if back else 4.4}.get(A, 0); Z = 1.14 if A == 'hit' and not back else 1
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
def spider(p):
    f = fig(); x, y = 31 + p['dx'], 47 + p['bob'] - p['up'] * 3; C = 'coal'; V = ['cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2', 'cloth_purple:3', 'cloth_purple:4']; ph = p['ph']
    def legs(back, who=(0, 1, 2, 3)):      # 1.17.0: splayed, and all the near ones but the first pair behind the body
        for i, (a, l) in enumerate(((-10, -20), (-4, -10), (3, 5), (8, 18))):
            if i not in who: continue
            k = (0 if ph is None else ((ph + i + back * 2) % 4 == 1) * 3); fx = x + 3 + l + (-2 if back else 1) + (p['hit'] * 5 if i > 1 else 0); fy = G - 1 - k - (p['up'] * 11 if i == 3 else p['up'] * 4 if i == 2 else 0); kn = (x + 3 + l * .62 + a * .15, y - 13 - (0 if back else 1) + abs(l) * .16 + p['bob']); r = [C + ':%d' % q for q in ((0, 0, 1, 2, 2) if back else (0, 1, 2, 3, 4))]; f.limb((x + 3 + a * .3, y), kn, 1.7, 1.3, r); f.limb(kn, (fx, fy), 1.4, .6, r); f.px(*[kn[0], kn[1] - 1], 'cloth_red:%d' % (1 if back else 3))
    legs(1); legs(0, (0, 1, 2)); f.ball((x - 10, y - 4 + p['up']), 10, 8.6, V); f.ball((x - 11, y - 7 + p['up']), 5.6, 3.4, 'cloth_red', edge=False)
    [f.line((x - 14 + i * 4, y - 9 + p['up']), (x - 12 + i * 3, y - 4 + p['up']), 'cloth_purple:1') for i in range(3)]
    f.ball((x + 3, y), 5.8, 5, C); legs(0, (3,)); f.ball((x + 8, y + 1), 4.2, 4, C); [f.px(x + 8 + a, y + b, 'magic_red:%d' % s) for a, b, s in ((1, -2, 4), (3, -1, 3), (0, 0, 3), (2, 1, 2))]
    f.limb((x + 10, y + 3), (x + 12 + p['jaw'], y + 7), 1.3, .6, 'marble'); f.limb((x + 7.6, y + 3.4), (x + 8.6, y + 7.4), 1.2, .6, 'marble'); return f.done()
def spiderf(back, st):
    f = fig(); x, y = 32, 48; C = 'coal'; V = 'cloth_purple'
    if not back: f.ball((x, y - 6), 9.6, 8.4, V); f.ball((x, y - 9), 5, 3, 'cloth_red', edge=False)
    A = ACT[0]; y += {'up': -2, 'hit': 1.6}.get(A, 0)
    for s in (-1, 1):
        for i, (a, h) in enumerate(((15, -12), (18, -7), (16, -2), (11, 1))):
            if A and i == 3 and not back: kn = (x + s * 11, y - (9 if A == 'up' else 1)); t_ = (x + s * (9 if A == 'up' else 5), y - (19 if A == 'up' else -11)); f.limb((x + s * 3, y + 1), kn, 1.7, 1.4, C); f.limb(kn, t_, 1.4, .6, C); f.px(kn[0], kn[1] - 1, 'cloth_red:3'); continue
            kn = (x + s * a * .72, y + h + 1); f.limb((x + s * 3, y + 1), kn, 1.6, 1.3, C); f.limb(kn, (x + s * a, G - 1 - ((i + (s > 0) + st) % 2) * 2), 1.3, .6, C); f.px(kn[0], kn[1] - 1, 'cloth_red:3')
    f.ball((x, y), 5.6, 5, C)
    if back: f.ball((x, y - 3), 10, 9, V); f.ball((x, y - 5), 4.4, 5, 'cloth_red', edge=False); f.line((x - 3, y - 5), (x + 3, y - 5), 'cloth_red:1')
    else: f.ball((x, y + 2), 4.4, 3.8, C); [f.px(x + a, y + b, 'magic_red:%d' % s) for a, b, s in ((-3, 0, 3), (2, 0, 3), (-2, 2, 4), (1, 2, 4))]; [f.limb((x + s * 1.6, y + 5), (x + s * (1.2 if not A else 2.6), y + (9 if A != 'hit' else 11)), 1.2 if not A else 1.5, .6, 'marble') for s in (-1, 1)]
    return f.done()
def beetle(p):
    f = fig(); x, y = 25 + p['dx'] * .5, 53 + p['bob'] * .5; C = ['ink:0', 'cloth_navy:1', 'cloth_navy:2', 'water:5', 'magic_teal:3']; roll = 0 if p['ph'] is None else p['ph']; bx = x + 20 + p['hit'] * 7 - p['up'] * 3; by = G - 9
    f.ball((bx, by), 8.6, 8.4, 'dirt'); [f.px(*pol((bx, by), a + roll * 24, 5), 'dirt:%d' % (1 if i % 2 else 6)) for i, a in enumerate(range(0, 360, 45))]; [f.px(*pol((bx, by), a - roll * 24, 2.4), 'straw:3') for a in (20, 150, 260)]
    for i, a in enumerate((-7, 0, 7)): k = ((roll + i) % 2) * 1.6 if p['ph'] is not None else 0; q = (x + a + 2, y + 1); f.limb(q, (q[0] + 3, y + 5), 1.4, 1, C); f.limb((q[0] + 3, y + 5), (q[0] + 1, G - 1 - k), 1, .6, C)
    f.ball((x, y - 1 - p['up'] * 2), 10.4, 7.6, C); f.line((x - 9, y - 1 - p['up'] * 2), (x + 6, y - 4 - p['up'] * 2), 'ink:0'); f.line((x - 7, y - 5 - p['up'] * 2), (x + 1, y - 7 - p['up'] * 2), 'magic_teal:4')
    hx = x + 9 + p['hit'] * 2; hy = y - p['up'] * 4; f.ball((hx, hy), 5, 4.6, C); f.limb((hx + 2, hy - 2), (hx + 6, hy - 9), 1.7, .7, 'brass'); f.limb((hx + 3, hy + 3), (hx + 8, hy + 3 - p['jaw']), 1.4, .6, 'brass'); eye(f, hx + 2, hy - 1, 'fire', p); f.limb((hx, hy + 3), (hx + 6, hy + 6 - p['up'] * 4), 1.3, .8, C); return f.done()
def beetlef(back, st):
    f = fig(); x, y = 32, 51; C = ['ink:0', 'cloth_navy:1', 'cloth_navy:2', 'water:5', 'magic_teal:3']; A = ACT[0]; y += {'up': -2.6, 'hit': 1.4}.get(A, 0)
    for s in (-1, 1): [f.limb((x + s * 5, y + a), (x + s * (12 - i), y + a + 4 + ((i + (s > 0) + st) % 2)), 1.3, .7, C) for i, a in enumerate((-2, 2, 5))]
    f.ball((x, y), 9.4, 8.6, C); back and f.line((x, y - 8), (x, y + 7), 'ink:0'); f.line((x - 6, y - 5), (x - 2, y - 7), 'magic_teal:4')
    if not back: f.ball((x, y + 3), 5.4, 4.6, C); f.limb((x, y), (x, y - (9 if not A else 13)), 1.8, .8, 'brass') if A != 'hit' else f.limb((x, y + 2), (x, y + 10), 2.4, 1, 'brass'); [eye(f, x + s * 2.6 - .5, y + 3, 'fire') for s in (-1, 1)]; A or f.ball((x, G - 5), 5.6, 4.6, 'dirt')
    return f.done()
def ant(p):
    f = fig(); x, y = 30 + p['dx'], 50 + p['bob'] - p['up'] * 2; C = ['ink:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_dark:4']; M = 'moss_fungal'; ph = p['ph']
    for b in (1, 0):
        for i, a in enumerate((-12, 0, 11)): k = 0 if ph is None else ((ph + i + b) % 2) * 2.4; q = (x + 1 + a * .3, y); kn = (x + 1 + a * .8 + b * 2, y - 5); f.limb(q, kn, 1.4, 1.1, C); f.limb(kn, (x + a * 1.15 + b * 3 + p['hit'] * (3 if i == 2 else 0), G - 1 - k), 1.1, .6, C)
    f.ball((x - 11, y - 3 + p['up'] * 2), 8.4, 6.8, C); f.ball((x - 1, y), 4.6, 4, C); hx, hy = x + 8 + p['hit'] * 2, y - 2; f.limb((x + 2, y), (hx - 2, hy), 2, 2, C); f.ball((hx, hy), 5.4, 4.8, C)
    for a, b, h_ in ((-15, -8, 7), (-10, -9, 11), (-6, -8, 6), (0, -4, 6)): s = p['sw']; t = (x + a + s, y + b - h_ + p['up'] * 2); f.limb((x + a, y + b + 3 + p['up'] * 2), t, 1, .8, 'cloth_white'); f.ball(t, 3, 2, 'magic_green'); f.px(t[0] - 1, t[1] - 1, 'magic_green:4')
    f.ball((x - 13, y - 5 + p['up'] * 2), 4, 2.4, M, edge=False); f.limb((hx + 3, hy + 2), (hx + 8, hy + 2 + p['jaw']), 1.4, .6, 'brass'); f.limb((hx + 2, hy + 3), (hx + 7, hy + 4.6 + p['jaw']), 1.4, .6, 'brass'); f.line((hx + 1, hy - 4), (hx + 6, hy - 10), 'bark_dark:2', False); eye(f, hx + 1, hy - 1, 'magic_green', p); return f.done()
def antf(back, st):
    f = fig(); x, y = 32, 50; C = ['ink:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_dark:4']; A = ACT[0]; y += {'up': -3, 'hit': 2}.get(A, 0)
    for s in (-1, 1): [(f.limb((x + s * 3, y), (x + s * a * .8, y - 4 + i - lf), 1.4, 1.1, C), f.limb((x + s * a * .8, y - 4 + i - lf), (x + s * a * (.7 if lf else 1), G - 1 - ((i + (s > 0) + st) % 2) * 2 - lf * 2.2), 1.1, .6, C)) for i, a in enumerate((12, 14, 10)) for lf in ((6 if A == 'up' and i == 2 and not back else 0),)]
    f.ball((x, y - 5), 7.6, 6.6, C); [(f.limb((x + a, y - 9), (x + a, y - 15 - b), 1, .8, 'cloth_white'), f.ball((x + a, y - 15 - b), 2.8, 1.9, 'magic_green')) for a, b in ((-4, 0), (1, 3), (5, -1))]
    if not back: f.ball((x, y + 1), 5.6, 5, C); [eye(f, x + s * 2.8 - .5, y, 'magic_green') for s in (-1, 1)]; [f.limb((x + s * 1.6, y + 4), (x + s * (3 if not A else 5), y + (8 if A != 'hit' else 10)), 1.3 if not A else 1.7, .6, 'brass') for s in (-1, 1)]; [f.line((x + s * 2, y - 3), (x + s * 5, y - 9), 'bark_dark:2', False) for s in (-1, 1)]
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
YF = ['slate:2', 'slate:4', 'ice:3', 'foam:1', 'foam:2']; YS = ['water:1', 'water:3', 'water:5', 'water:6', 'water:7']
def yeti_deco(f, x, y, ch, p, B, v):
    for a, b in ((-9, 4), (-6, 9), (-8, -1), (2, 14), (-3, 15)): f.plate([(ch[0] + a - 2, ch[1] + b), (ch[0] + a - 3, ch[1] + b + 5), (ch[0] + a + 3, ch[1] + b + 1)], YF, n=(-.2, -.1))
def yeti_head(f, h, p, v):
    x, y = h; f.ball((x - 1, y), 7.4, 7, YF)
    for s in ((-1, 1) if v else (0,)): bx = x + (s * 5 if v else -1); f.limb((bx, y - 4), (bx + (s * 4 if v else -3), y - 8), 1.9, 1.5, 'marble'); f.limb((bx + (s * 4 if v else -3), y - 8), (bx + (s * 4 if v else 0), y - 13), 1.5, .6, 'marble')
    if v == 2: return
    fx = x + (3 if not v else 0); f.ball((fx, y + 1.4), 4.6, 4.8, YS); j = p['jaw']; f.plate([(fx - 2.6, y + 3), (fx + 3.6, y + 3), (fx + 2.6, y + 4.6 + j), (fx - 1.6, y + 4.6 + j)], ['ink:0', 'ink:0', 'cloth_red:1', 'cloth_red:1', 'cloth_red:2'], edge=False); f.px(fx - 1.6, y + 3, 'petal_white:4'); f.px(fx + 2.4, y + 3, 'petal_white:4')
    if v: eye(f, fx - 3, y, 'petal_yellow', p); eye(f, fx + 2, y, 'petal_yellow', p)
    else: eye(f, fx + 1, y - 1, 'petal_yellow', p); f.line((fx - 1, y - 2.4), (fx + 3, y - 1.6), 'slate:2')
MC = 'cloth_white'
def spore_deco(f, x, y, ch, p, B, v): [f.line((ch[0] + a, ch[1] + 1), (ch[0] + a * .8 - 1, y - 2), 'cloth_white:1') for a in (-7, -3, 2)]; [f.ball((ch[0] + a, ch[1] + b), 3, 1.9, 'petal_red') for a, b in ((-10, 6), (-8, 13))]
def spore_head(f, h, p, v):
    x, y = h; f.ball((x - 3 if not v else x, y + 4), 7, 5, MC)
    if v != 2: fx = x + (1 if not v else 0); (eye(f, fx, y + 3, 'magic_green', p, True), v and eye(f, fx - 4, y + 3, 'magic_green', p, True)); j = p['jaw']; f.plate([(fx - 3, y + 6.4), (fx + 4, y + 6), (fx + 3, y + 8 + j), (fx - 2, y + 8 + j)], ['ink:0', 'ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1'], edge=False)
    cx = x - 3 if not v else x; q = -p['up'] * 2; f.ball((cx, y - 1 + q), 19, 13.6, 'petal_red', cut=lambda u, w: w < 1.6); f.line((cx - 18, y + 1 + q), (cx + 17, y + 1 + q), 'cloth_white:1'); f.line((cx - 17, y + 2 + q), (cx + 16, y + 2 + q), 'cloth_white:0')
    for a, b, r in ((-11, -5, 2.8), (-3, -9, 3.4), (6, -7, 2.6), (12, -3, 2.2), (1, -3, 2), (-15, -1, 1.6)): f.ball((cx + a, y + b + q), r, r * .74, 'cloth_white', edge=False)
    for a, b in ((-7, 6), (0, 8), (6, 5)): t = (cx + a, y - 13 + q - b + abs(a) * .4); f.limb((cx + a * .8, y - 12 + q + abs(a) * .5), t, 1.2, 1, MC); f.ball(t, 2.6, 1.7, 'petal_red')
LV = 'basalt'
def slag_deco(f, x, y, ch, p, B, v):
    for a, b, c_, d in ((-6, -5, 1, 0), (1, 0, 5, -4), (-2, 3, -6, 9), (-2, 3, 4, 10), (4, 10, 1, 14)): f.line((ch[0] + a, ch[1] + b), (ch[0] + c_, ch[1] + d), 'fire:3'); f.px(ch[0] + a, ch[1] + b, 'fire:4'); f.line((ch[0] + a + 1, ch[1] + b), (ch[0] + c_ + 1, ch[1] + d), 'fire:2')
    for a, b in ((-10, -4), (-6, -9), (0, -11)) if v == 0 else ((-11, -5), (11, -5), (-6, -9), (6, -9)): f.plate([(ch[0] + a - 4, ch[1] + b + 4), (ch[0] + a - 3, ch[1] + b - 4), (ch[0] + a + 3, ch[1] + b - 3), (ch[0] + a + 4, ch[1] + b + 4)], LV, n=(-.1, -.4))
    if v == 1: f.ball((ch[0], ch[1] + 5), 3.6, 3.6, 'fire', bias=.3)
def slag_head(f, h, p, v):
    x, y = h; f.plate([(x - 6, y + 5), (x - 6.6, y - 3), (x - 2, y - 7), (x + 4, y - 6), (x + 7, y - 1), (x + 6, y + 5)], LV, n=(0, -.1), curve=.7)
    if v != 2: (eye(f, x + (2 if not v else -3), y - 1, 'fire', p, True), v and eye(f, x + 2, y - 1, 'fire', p, True)); j = p['jaw']; f.line((x - (0 if not v else 3), y + 3), (x + 5, y + 3), 'fire:3'); j and f.plate([(x, y + 2.4), (x + 6, y + 2.4), (x + 5, y + 3 + j), (x + 1, y + 3 + j)], ['fire:3'] * 5, edge=False)
def slag_arm(f, e, h, p): f.line((e[0] - 2, e[1]), (h[0], h[1] - 3), 'fire:3'); f.px(h[0] + 1, h[1], 'fire:4'); f.line((h[0] - 2, h[1] + 1), (h[0] + 2, h[1] - 1), 'fire:2')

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
def snake(p, o):
    f = fig(); c = o['col']; x = 26 + p['dx']; h_ = o.get('rise', 16) + p['up'] * 4 - p['hit'] * 8; w = 0 if p['ph'] is None else (1.4, 0, -1.4, 0)[p['ph']]; r = o.get('r', 5.2); gy = G - 3
    wv = lambda i: 0 if p['ph'] is None else 3.4 * math.sin(p['ph'] * math.pi / 2 - i * 1.5) - 1.6; P_ = [(x - 24, gy - 1 + min(0, wv(0))), (x - 16, gy - r * .5 + wv(1)), (x - 7, gy - r * .7 + wv(2)), (x + 2, gy - r * .8 + wv(3) * .6), (x + 8, gy - r - 2), (x + 9 + p['hit'] * 4, gy - r - h_ * .55), (x + 12 + p['hit'] * 9 - p['up'] * 5, gy - r - h_)]; R = [r * .28, r * .62, r * .92, r, r * .96, r * .86, r * .76]
    for i in range(len(P_) - 1): f.limb(P_[i], P_[i + 1], R[i], R[i + 1], c); o.get('belly') and i > 2 and f.limb((P_[i][0] + R[i] * .5, P_[i][1] + 1), (P_[i + 1][0] + R[i + 1] * .5, P_[i + 1][1] + 1), R[i] * .45, R[i + 1] * .45, o['belly'], edge=False)
    if o.get('fin'):
        for i in range(1, 6): q = P_[i]; n = P_[i + 1]; a = math.degrees(math.atan2(n[1] - q[1], n[0] - q[0])) - 90; t = pol(q, a, R[i] + 4.4); f.plate([pol(q, a - 50, R[i]), t, pol(q, a + 50, R[i])], o['fin'], n=(-.2, -.3))
    if o.get('spots'): [f.ball((P_[i][0] - 1, P_[i][1] - R[i] * .3), 1.7, 1.2, o['spots'], edge=False) for i in range(1, 6)]
    if o.get('mound'): f.ball((x - 4, G - 1), 21, 5.6 if p['ph'] is None else 3.4, 'desert', cut=lambda u, v: v < 1.4); p['ph'] is None and [f.line((x - 18 + i * 9, G - 4 + i % 2), (x - 13 + i * 9, G - 5 + i % 2), 'desert:6') for i in range(4)]
    hx, hy = P_[-1]; hx += 2; j = p['jaw']; z = o.get('hz', 1.); f.limb((hx, hy + 2 + j * .4), (hx + 7 * z, hy + 3 + j * 1.3), 3.0 * z, 1.8 * z, o.get('belly', c), bias=-.1); j and (f.plate([(hx + 1, hy + 1), (hx + 9 * z, hy + 1), (hx + 7 * z, hy + 2 + j * 1.2)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:2'], edge=False), teeth(f, hx + 5, hx + 8 * z, hy + 1, 2, 2))
    f.ball((hx, hy), 5.4 * z, 4.6 * z, c); f.limb((hx + 2, hy), (hx + 8 * z, hy + 1), 3.6 * z, 2.2 * z, c, bias=.05); eye(f, hx + 2, hy - 1.6, o.get('eye', 'petal_yellow'), p); o.get('hood') and f.plate([(hx - 4, hy - 3), (hx - 8, hy - 8 - p['up'] * 3), (hx - 1, hy - 5)], o['hood'], n=(-.2, -.3)); o.get('horn') and f.limb((hx + 1, hy - 4), (hx - 1, hy - 8), 1.4, .5, 'marble'); return f.done()
def snakef(o, back, st):
    """Coming on or going away: it slithers. The body is drawn out behind in long bends that change sides from one frame to the next, never coiled."""
    A = ACT[0]; f = fig(); c = o['col']; r = o.get('r', 5.2); x = 32; H = o.get('rise', 16) * .55 * {'up': 1.7, 'hit': .35}.get(A, 1); w = 7.5 * st * (.6 if A else 1); K_ = 1.22 if A == 'hit' and not back else 1
    # down the ground from the far end to the near one: coming on, the tail is the far end; going away, the head is
    B = [(x + w * math.sin(i * 1.35 + (0 if st > 0 else .25)) * (.35 + .65 * min(1, i / 2)), G - 38 + i * 6.8) for i in range(6)]
    rad = [r * k for k in ((.3, .55, .78, .92, 1., 1.) if not back else (1., 1., .92, .78, .55, .28))]
    def mk(q, k):
        if o.get('fin'): f.plate([(q[0] - 2.4, q[1] + 2), (q[0] - .4, q[1] - 4.6 * k), (q[0] + 2.4, q[1] + 2)], o['fin'], n=(-.1, -.2))
        elif o.get('spots'): f.plate([(q[0] - 3 * k, q[1]), (q[0], q[1] - 2 * k), (q[0] + 3 * k, q[1]), (q[0], q[1] + 2 * k)], o['spots'], edge=False)
    def head(q, hy):
        if o.get('fin'): [f.plate([(q + s * 4, hy - 2), (q + s * 10, hy - 6), (q + s * 5, hy + 3)], o['fin'], n=(s * .2, -.2)) for s in (-1, 1)]
        f.ball((q, hy), r * 1.25 * K_, r * 1.0 * K_, c)
        if o.get('horn'): [f.limb((q + s * 3, hy - 3), (q + s * 5.4, hy - 8), 1.5, .5, 'marble') for s in (-1, 1)]
        if back: f.ball((q, hy - 3), r * .8, r * .55, c, bias=.05); o.get('hood') and f.plate([(q - 3, hy - 1), (q, hy - 9), (q + 3, hy - 1), (q, hy + 3)], o['hood'], n=(0, -.2)); return
        f.ball((q, hy + (3 if not A else 5)), r * .95 * K_, r * (.62 if not A else .9), o.get('belly', c), bias=.05)
        if A: j = 2.4 if A == 'up' else 4.4; f.plate([(q - 3.6 * K_, hy + 3), (q + 3.2 * K_, hy + 3), (q + 2.6 * K_, hy + 4 + j), (q - 3 * K_, hy + 4 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:1', 'cloth_red:2'], edge=False); [f.px(q + s * 2.6 * K_ - .5, hy + 3 + i, 'petal_white:4') for s in (-1, 1) for i in (0, 1, 2)]
        else: f.line((q - 3, hy + 4), (q + 3, hy + 4), 'ink:0'); f.px(q - 3, hy + 5, 'petal_white:4'); f.px(q + 3, hy + 5, 'petal_white:4'); [f.px(q + s, hy + 2, 'ink:0') for s in (-1, 1)]
        for s in (-1, 1): e = q + s * 4 - .5; f.ball((e + .5, hy - 1.4), 2, 1.8, 'ink', edge=False); f.px(e, hy - 1.4, o.get('eye', 'petal_yellow') + ':4'); f.px(e + 1, hy - 1.4, o.get('eye', 'petal_yellow') + ':3')
    if back: n = (B[0][0] * .5 + x * .5, B[0][1] - H); f.limb(n, B[0], r * .8, rad[0], c); head(n[0], n[1] - r * .4)      # the head goes first, so it is laid down first
    for i in range(5): f.limb(B[i], B[i + 1], rad[i], rad[i + 1], c)
    for i in range(6):
        mk((B[i][0], B[i][1] - rad[i] * .5), .5 + .5 * rad[i] / r)
        if i < 5: mk(((B[i][0] + B[i + 1][0]) / 2, (B[i][1] + B[i + 1][1]) / 2 - rad[i] * .5), .5 + .5 * rad[i] / r)
    if not back:
        n = (B[5][0] * .5 + x * .5 - w * .35, B[5][1] - H * .8); f.limb(B[5], n, r, r * .8, c); o.get('belly') and f.limb((B[5][0], B[5][1] + 1), (n[0], n[1] + 2), r * .55, r * .5, o['belly'], edge=False); head(n[0], n[1] - r * .4)
    return f.done()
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

SP = side_poses(); F1, F2 = P(sw=.6, ph=1), P(sw=-.6, bob=1, ph=3)
def fr_q(o): return lambda: [quad(p, o) for p in SP] + [quadf(o, False, 1), quadf(o, False, -1), quadf(o, True, 1), quadf(o, True, -1)]
def fr_h(o): return lambda: [hulk(p, o) for p in SP] + [hulkf(o, False, 1), hulkf(o, False, -1), hulkf(o, True, 1), hulkf(o, True, -1)]
def fr_b(o): return lambda: [bird(p, o) for p in SP] + [birdf(o, False, 1), birdf(o, False, -1), birdf(o, True, 1), birdf(o, True, -1)]
def fr_s(o): return lambda: [snake(p, o) for p in SP] + [snakef(o, False, 1), snakef(o, False, -1), snakef(o, True, 1), snakef(o, True, -1)]
def fr_v(fn): return lambda: [fn(p) for p in SP] + [fn(F1, v=1), fn(F2, v=1), fn(F1, v=2), fn(F2, v=2)]
def fr_f(fn): return lambda: [fn(P(**dict(p, ph=None if fn is not prism else p['ph'], bob=(0, 1, 0, -1, 0, 1, 0, 0, 0, -1, 0)[i], sw=(0, 1, 1, .4, -.6, 0, -1, -2, 1.5, -1.4, -1)[i]))) for i, p in enumerate(SP)] + [fn(P(sw=.5, **AP()), v=1), fn(P(sw=-.5, bob=1, **AP()), v=1), fn(P(sw=.5, **AP()), back=True, v=2), fn(P(sw=-.5, bob=1, **AP()), back=True, v=2)]
BEASTS = {
    'foe_mauler': fr_q(dict(col='coal', body=9.4, leg=10, long=9, hump=3, neck=8, nh=1, ear=4, mane='cloth_red', mh=8, snout=9, nose=2.8, muzzle='fur_fox', tusk=1, tail='stub', chest=1.12)),
    'foe_magmahound': fr_q(dict(col='basalt', body=6.8, leg=14, long=11, neck=8, nh=8, ear=6, mane='fire', tail='fire', snout=9, cracks=1, eye='fire', paw='coal', thin=.92)), 'foe_dusthyena': fr_q(dict(col=['bark_pale:0', 'bark_pale:1', 'wood_light:2', 'wood_light:3', 'wood_light:4'], body=7.2, leg=13, long=11, hump=5, rump=.74, neck=8, nh=6, ear=5, mane='bark_dark', mh=6, tail='brush', spots='bark_dark', snout=8, muzzle='bark_dark', eye='petal_yellow', paw='bark_dark')),
    'foe_bonehound': fr_q(dict(col=['bark_pale:1', 'marble:0', 'marble:1', 'marble:2', 'marble:4'], body=6.8, leg=14, long=11, neck=8, nh=8, ear=0, bones=1, thin=.62, tail='whip', snout=9, eye='magic_red')),
    'foe_lurker': lambda: [spider(p) for p in SP] + [spiderf(False, 0), spiderf(False, 1), spiderf(True, 0), spiderf(True, 1)], 'foe_scarab': lambda: [beetle(p) for p in SP] + [beetlef(False, 0), beetlef(False, 1), beetlef(True, 0), beetlef(True, 1)], 'foe_moldcrawler': lambda: [ant(p) for p in SP] + [antf(False, 0), antf(False, 1), antf(True, 0), antf(True, 1)],
    'foe_snapper': lambda: [crab(p) for p in SP] + [crab(F1, front_=True), crab(F2, front_=True), crab(F1, back=True), crab(F2, back=True)], 'foe_shardstalker': lambda: [scorpion(p) for p in SP] + [scorpion(F1, front_=True), scorpion(F2, front_=True), scorpion(F1, back=True), scorpion(F2, back=True)],
    'foe_yeti': fr_h(dict(col=YF, foot=YS, fist=YS, front=['ice:1', 'ice:2', 'ice:3', 'ice:4', 'foam:1'], deco=yeti_deco, head=yeti_head, B=1.0)), 'foe_sporehulk': fr_h(dict(col=MC, deco=spore_deco, head=spore_head, fist='petal_red', foot='cloth_gray', B=.94)), 'foe_slaggolem': fr_h(dict(col=LV, deco=slag_deco, head=slag_head, arm=slag_arm, B=1.04, fist='coal', foot='coal')),
    'foe_murdercrow': fr_b(dict(col=['ink:0', 'ink:1', 'cloth_navy:1', 'cloth_navy:2', 'water:5'], leg=8, legc='coal', beakc='brass', beak=8, nx=9, ny=8, z=.94)), 'foe_vulture': fr_b(dict(col='bark_dark', leg=11, legc='brass', beakc='brass', beak=7, hook=2, nx=12, ny=11, neckc='petal_red', headc=['berry:1', 'berry:2', 'petal_red:3', 'petal_red:4', 'skin_2:3'], ruff='marble', eye='petal_yellow', z=1.12)),
    'foe_chillwraith': fr_f(ghost), 'foe_prismeye': fr_f(prism), 'foe_gravewisp': fr_f(wisp),
    'foe_dunestalker': fr_s(dict(col=['desert:1', 'desert:2', 'desert:4', 'desert:5', 'desert:6'], belly='sand', rise=13, r=5.4, mound=1, spots='bark', hood='leaf_autumn', horn=1, eye='magic_green')), 'foe_brineeel': fr_s(dict(col=['cloth_navy:0', 'water:1', 'water:3', 'water:5', 'water:7'], belly='wheat', rise=17, r=5.4, fin='petal_yellow', spots='petal_yellow', hz=1.08, eye='magic_teal')),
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
