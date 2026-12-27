# 1.10.0: slimes, bugs, crabs, toads, seals, plant folk and the odd ones out, painted again (see art200_kit.py).
#   python3 art200_small.py [names]    install      ... view | looks [names]    /tmp/v.png
from art200_birds import *
from art200_birds import SET as _B
def idx(fn, S=64):
    """Frames from one drawing: fn(f, p, v (0 side, 1 front, 2 back), s0 (which foot is up), i (the frame), K)."""
    def make(K):
        out = []
        for i, p in enumerate(SP): f = figs(S); fn(f, p, 0, 0 if p['ph'] is None else (1, 0, -1, 0)[p['ph']], i, K); out.append(f.done())
        for v, s in ((1, -1), (1, 1), (2, -1), (2, 1)): f = figs(S); fn(f, PA(), v, s, 1 + s, K); out.append(f.done())
        return out
    return make
def face(f, x, y, p, w=3, c=None, mouth=True, big=1.):
    for s in (-1, 1): e = (x + s * w, y); f.line((e[0] - 1, e[1] + .4), (e[0] + 1, e[1] + .4), 'ink:0') if p['shut'] else ((f.ball(e, 1.4 * big, 2 * big, INK, edge=False), f.px(e[0] - .7, e[1] - 1.2, 'petal_white:4')) if c is None else (f.ball(e, 1.6 * big, 1.5 * big, c, edge=False, flat=3), f.px(e[0], e[1], light(c)[4])))
    if mouth: j = p['jaw']; f.ball((x, y + 3.6), 2, .8 + j * .6, INK, edge=False) if j > .5 else f.line((x - 1.4, y + 3.4), (x + 1.4, y + 3.4), 'ink:0')

# ------------------------------------------------------------------ slimes: jelly, with a light in it
def slime(**o):
    def d(f, p, v, s0, i, K):
        g = slots(o, K); A = R5(g('col', 'A')); ph = p['ph']; sq = {None: 1 + .06 * p['bob'], 0: 1.16, 1: .86, 2: .98, 3: 1.1}[ph] + p['up'] * .3 - p['hit'] * .1 + (.2 if p['shut'] else 0); z = o.get('z', 1.); w = 10.6 * z * sq ** .8; sq *= 1 if v == 0 else (1.12 if s0 > 0 else .9); w = 10.6 * z * sq ** .8; h = 10.4 * z / sq; hop = {None: 0, 0: 0, 1: 3, 2: 2, 3: 0}[ph] + p['hit'] * 3; x = 32 + p['dx'] * .8; b = G - 2 - hop; o_ = 2 * z if v == 0 else 0; ln = p['hit'] * 3 - p['up'] * 2; top = (x + ln * .6, b - h * 1.62)
        o.get('under') and o['under'](f, (x, b), w, h, p, v, i, g)
        f.ball((x, b - h * .5), w, h * .62, A, cut=lambda a, c: c < h * .5); f.limb((x, b - h * .5), (x + ln * .5, b - h * .96), w * .9, w * .64, A, edge=False)
        f.ball((x - w * .1, b - h * .5), w * .62, h * .44, [A[1], A[2], A[3], A[3], A[4]], edge=False, bias=-.05); [f.ball((x + a * w, b - 1.2), 2.6 * z, 1.5, A, cut=lambda u, c: c < 1.2) for a in (-.86, .8)]
        o.get('core') and o['core'](f, (x, b), w, h, p, v, i, g); f.ball((x - w * .42 + ln * .4, b - h * 1.02), 2.2 * z, 1.7 * z, light(A), edge=False, flat=4); f.px(x - w * .7, b - h * .6, light(A)[4])
        v < 2 and face(f, x + o_ + ln * .4, b - h * .62, p, 3 * z, o.get('eye')); o.get('top') and o['top'](f, top, w, h, p, v, i, g)
    return idx(d)
def sprout(c='leaf'): return lambda f, t, w, h, p, v, i, g: (f.limb((t[0], t[1] + 2), (t[0] + math.sin(i), t[1] - 3), .9, .7, 'leaf_dark'), [f.plate([(t[0] + math.sin(i), t[1] - 3), (t[0] + s * 3 + math.sin(i), t[1] - 6.4), (t[0] + s * 6 + math.sin(i), t[1] - 4), (t[0] + s * 3, t[1] - 2)], c, n=(s * .1, -.2)) for s in (-1, 1)])
def dewtop(f, t, w, h, p, v, i, g): f.plate([(t[0] - 2.6, t[1] + 2.4), (t[0] + 1.4 + math.sin(i) * .8, t[1] - 4.4), (t[0] + 2.8, t[1] + 2.4)], g('col', 'A'), n=(-.2, -.2)); sprout()(f, (t[0] + 1, t[1] - 1), w, h, p, v, i, g)
def crust(f, b, w, h, p, v, i, g): t_ = 1 if v == 0 else -.8; [f.plate([(b[0] + a * w - 3.6, b[1] - c * h), (b[0] + a * w - 1.6, b[1] - c * h - 3.4), (b[0] + a * w + 3, b[1] - c * h - 2.6), (b[0] + a * w + 3.4, b[1] - c * h + 1), (b[0] + a * w - 1, b[1] - c * h + 1.6)], 'basalt', n=(a * .3, -.3)) for a, c in ((-.6 * t_, .9), (.62 * t_, .94 if v == 0 else .7), (-.7 * t_, .3 if v == 0 else .5), (.72 * t_, .32), (0, 1.36))]; [f.px(b[0] + a, b[1] - c, 'fire:5') for a, c in ((-3, 3), (4, 2), (0, 12))]
def shroomtop(f, t, w, h, p, v, i, g):
    for a, k in ((-5, .7), (5.4, .62), (0, 1.1)): q = (t[0] + a, t[1] + abs(a) * .5 + 2); f.limb(q, (q[0], q[1] - 4 * k), 1.7 * k, 1.4 * k, 'fur_cream'); f.ball((q[0], q[1] - 4.4 * k), 5 * k, 3.6 * k, g('cap', 'B'), cut=lambda u, c: c < .8); [f.px(q[0] + e, q[1] - 5.6 * k + abs(e) * .3, 'petal_white:4') for e in (-2 * k, 1.4 * k)]
def tarstuff(f, b, w, h, p, v, i, g): f.limb((b[0] - w * .5, b[1] - h * 1.1), (b[0] - w * .9, b[1] - h * 1.9), 1.1, .9, 'marble'); f.ball((b[0] - w * .96, b[1] - h * 1.96), 1.5, 1.3, 'marble'); f.ball((b[0] - w * .8, b[1] - h * 2.04), 1.4, 1.2, 'marble'); [f.ball((b[0] + a * w, b[1] - c * h), r, r, g('col', 'A')) or f.px(b[0] + a * w - .6, b[1] - c * h - .8, 'petal_white:4') for a, c, r in ((.6, .3 + (i % 3) * .1, 1.7), (.3, 1.3, 1.3 + (i % 2) * .5), (-.4, .26, 1.3))]
def gloomcore(f, b, w, h, p, v, i, g): [f.px(b[0] + math.cos(i + k * 2.1) * w * .6, b[1] - h * .6 + math.sin(i + k * 2.1) * h * .5, R5(g(None, 'C'))[4]) for k in range(4)]
def gloomtop(f, t, w, h, p, v, i, g): [f.plate([(t[0] + a - 1.6, t[1] + 3), (t[0] + a * 1.2 + math.sin(i + a) * 1.2, t[1] - l), (t[0] + a + 1.6, t[1] + 3)], g('col', 'A'), n=(0, -.2)) for a, l in ((-3.4, 3), (3.4, 3), (0, 6))]
def mudcore(f, b, w, h, p, v, i, g): [f.ball((b[0] + a * w, b[1] - c * h), 1.7, 1.2, R5(g(None, 'B')), edge=False) for a, c in ((-.6, .4), (.56, .3), (.2, 1.24), (-.3, 1.1))]

# ------------------------------------------------------------------ six legs, eight legs, and claws
def spid(f, p, v, s0, i, K, eyes='magic_red', mark='C', furry=True, thorns=None):
    A, B, C = K; ph = p['ph']; LGc = B if B not in ('brass',) else 'coal'; x = 30 + p['dx']; y = G - 11 + p['bob'] - p['up'] * 2; M = {'A': A, 'B': B, 'C': C}.get(mark, mark)
    if v == 0:
        def legs(bk, who=(0, 1, 2, 3)):      # 1.17.0: the near legs go down behind the body, but for the first pair, and splay: they stood in front of it like a fence
            for n, (a, l) in enumerate(((-7, -17), (-3, -8.4), (2, 5), (6, 16))):
              if n in who:
                k = 0 if ph is None else ((ph + n + bk * 2) % 4 == 1) * 3; ft = (x + 2 + l + (-2 if bk else 1) + (p['hit'] * 4 if n > 1 else 0), G - 1.6 - k - (p['up'] * 10 if n == 3 else p['up'] * 4 if n == 2 else 0)); kn = (x + 2 + l * .62 + a * .15, y - 10.4 - (0 if bk else -1.4) - (n == 3) * p['up'] * 4); c = far(LGc) if bk else LGc; f.limb((x + 2 + a * .3, y), kn, 1.5, 1.2, c); f.limb(kn, ft, 1.2, .6, c); f.px(kn[0], kn[1] - 1, R5(M)[3])
        legs(1); legs(0, (0, 1, 2)); q = (x - 8, y - 3.4 + p['up']); f.ball(q, 8.6, 7.6, A); furry and fur(f, q, q, 7, 7, A, 1.2)
        thorns and thorns(f, q, p) or [f.ball((q[0] - 1 + a, q[1] + b), r1, r2, M, edge=False) for a, b, r1, r2 in ((-3, -3, 1.8, 1.5), (1.6, -4, 1.6, 1.3), (-1, 1, 1.8, 1.6), (4, 0, 1.2, 1.2))]
        f.ball((x + 3, y), 5, 4.4, LGc); legs(0, (3,)); f.ball((x + 7, y + .6), 3.8, 3.5, LGc); [f.px(x + 7 + a, y + b, R5(eyes)[c]) for a, b, c in ((1, -2, 4), (3, -1, 3), (0, 0, 3), (2, 1, 2))]; f.limb((x + 8.6, y + 2.6), (x + 10 + p['jaw'], y + 6), 1.1, .5, 'marble'); f.limb((x + 6.6, y + 3), (x + 7.4, y + 6.4), 1, .5, 'marble')
    else:
        x = 32; q = (x, y - 4)
        if v == 1: f.ball(q, 8.2, 7.4, A); thorns and thorns(f, q, p)
        for s in (-1, 1):
            for n, (a, h) in enumerate(((13, -10), (16, -6), (14, -2), (9.6, 1))): kn = (x + s * a * .72, y + h + 1); f.limb((x + s * 3, y + 1), kn, 1.4, 1.2, LGc); f.limb(kn, (x + s * a, G - 1.4 - ((n + (s > 0) + (s0 > 0)) % 2) * 2), 1.2, .6, LGc); f.px(kn[0], kn[1] - 1, R5(M)[3])
        f.ball((x, y), 5, 4.4, LGc)
        if v == 2: q = (x, y - 3); f.ball(q, 8.6, 8, A); furry and fur(f, q, q, 7, 7, A, 1.2); thorns and thorns(f, q, p) or [f.ball((x + a, y - 3 + b), r1, r2, M, edge=False) for a, b, r1, r2 in ((0, -4, 2, 1.4), (-3, 0, 1.6, 1.8), (3, 0, 1.6, 1.8), (0, 3.4, 1.8, 1.4))]
        else: f.ball((x, y + 1.6), 4, 3.4, LGc); [f.px(x + a, y + b, R5(eyes)[c]) for a, b, c in ((-3, 0, 3), (2, 0, 3), (-2, 2, 4), (1, 2, 4))]; [f.limb((x + s * 1.4, y + 4.4), (x + s * 1.1, y + 7.4), 1.1, .5, 'marble') for s in (-1, 1)]
def thornback(f, q, p): [f.plate([pol(q, a - 14, 6.8), pol(q, a, 11.6 + p['up'] * 1.4), pol(q, a + 14, 6.8)], 'cloth_red', n=(0, -.2)) for a in (-160, -128, -96, -64)]; [f.ball(pol(q, a, 4.4), 1.4, 1.3, 'cloth_red', edge=False) for a in (-120, -60, 170, 60)]; return True
def scorp(f, p, v, s0, i, K):
    A, B, C = K; ph = p['ph']; x = 30 + p['dx'] * .8; y = G - 6.4 + p['bob'] * .5; s = p['sw']
    if v == 0:
        def tail():
            q = [(x - 8, y - 1), (x - 14, y - 4), (x - 17 + s * .4, y - 10 + p['up'] * 1), (x - 14 + s + p['hit'] * 9, y - 17 + p['hit'] * 2), (x - 7 + s + p['hit'] * 14, y - 19 + p['hit'] * 5)]
            [(f.limb(q[k], q[k + 1], 3 - k * .34, 2.7 - k * .34, B if k % 2 else A)) for k in range(4)]; e = q[-1]; f.ball(e, 2.9, 2.6, A); f.limb((e[0] + 1.4, e[1] + .6), (e[0] + 5.4, e[1] + 4.4 + p['hit'] * 1), 1.5, .5, 'ink' if A != 'obsidian' else 'cloth_gray'); f.px(e[0] - 1, e[1] - 1, R5(B)[4])
        def claw(c, dx, dy): b = (x + 7, y); m = (x + 11 + dx + p['hit'] * 3, y - 3 - p['up'] * 4 + dy); h = (x + 15 + dx + p['hit'] * 5, y - 2 - p['up'] * 6 + dy); f.limb(b, m, 1.5, 1.4, c); f.ball(h, 4.4, 3.7, c); j = p['jaw'] * .9 + 1.2; f.limb((h[0] + 2.4, h[1] - 1.6), (h[0] + 5.4, h[1] - 3 - j * .5), 2, 1.5, c, edge=False); f.limb((h[0] + 5.4, h[1] - 3 - j * .5), (h[0] + 9, h[1] - 1.4 - j * .7), 1.5, .5, c, edge=False); f.limb((h[0] + 2.4, h[1] + 2), (h[0] + 8, h[1] + 1.8 + j * .4), 1.5, .5, c, edge=False)
        claw(far(A), 1, -5); tail()
        for n, a in enumerate((-6, -1.6, 2.6, 6)): k = 0 if ph is None else ((ph + n) % 2) * 2; f.limb((x + a, y), (x + a * 1.4 - .4, y - 1.4), 1.2, 1, B); f.limb((x + a * 1.4 - .4, y - 1.4), (x + a * 1.7, G - 1.6 - k), 1, .5, B)
        [f.ball((x - 7 + n * 4.2, y - .6 - (n in (1, 2)) * .5), 4, 3.6 + (n in (1, 2)) * .4, A if n % 2 else B) for n in range(4)]; f.ball((x + 8, y - .6), 4, 3.4, A); aeye(f, x + 9, y - 2, p, 'petal_yellow'); claw(A, 0, 1)
    else:
        x = 32; y = G - 7
        def tailv(): q = [(x, y - 3), (x + s0, y - 9), (x + s0 * 1.6, y - 15), (x + s0, y - 20)]; [f.limb(q[k], q[k + 1], 3 - k * .4, 2.6 - k * .4, B if k % 2 else A) for k in range(3)]; f.ball(q[-1], 2.8, 2.6, A); f.limb((q[-1][0], q[-1][1]), (q[-1][0], q[-1][1] + (4 if v == 1 else -4)), 1.2, .5, 'ink')
        v == 1 and tailv()
        for s in (-1, 1): [(f.limb((x + s * 4, y), (x + s * (8 + n), y - 1 + n), 1.2, 1, B), f.limb((x + s * (8 + n), y - 1 + n), (x + s * (11 + n * .6), G - 1.6 - ((n + (s > 0) + (s0 > 0)) % 2) * 1.6), 1, .5, B)) for n in range(3)]; h = (x + s * 11, y + (1 if v == 1 else -5)); f.limb((x + s * 5, y - 1), h, 1.6, 1.4, A); f.ball(h, 3.6, 3.4, A); d = 1 if v == 1 else -1; f.limb(h, (h[0] - s * 2, h[1] + d * 5.4), 1.6, .6, A); f.limb(h, (h[0] + s * 1.6, h[1] + d * 5), 1.5, .6, A)
        f.ball((x, y - 1), 6.4, 5.4, A); [f.line((x - 5, y - 3 + a), (x + 5, y - 3 + a), R5(A)[1]) for a in (0, 3)]; v == 1 and [aeye(f, x + s * 2.4 - .5, y, None, 'petal_yellow') for s in (-1, 1)]; v == 2 and tailv()
def bug(shape):
    def d(f, p, v, s0, i, K):
        A, B, C = K; ph = p['ph']; z = {'furnace': 1.24, 'bone': .92, 'scarab': 1.}[shape]; x = 31 + p['dx'] * .8; y = G - 7 * z + p['bob'] * .5 + p['up'] * .6 - p['hit']; SH = {'furnace': 'coal' if B == 'basalt' else B, 'bone': B, 'scarab': A}[shape]; HD = {'furnace': light(SH) if shape == 'furnace' else 0, 'bone': A, 'scarab': deep(A)}[shape]; GL = {'furnace': A, 'bone': A, 'scarab': B}[shape]
        def horn(b, c): 
            if shape == 'furnace': f.limb(b, (b[0] + 4, b[1] - 6 - p['up'] * 2 + p['hit'] * 3), 2.3, 1.5, c); f.limb((b[0] + 4, b[1] - 6 - p['up'] * 2 + p['hit'] * 3), (b[0] + 9 + p['hit'] * 2, b[1] - 8 - p['up'] * 2 + p['hit'] * 4), 1.5, .5, c)
            if shape == 'scarab': f.limb(b, (b[0] + 4, b[1] - 4.4), 1.4, .5, c)
            if shape == 'bone': f.limb((b[0], b[1] + 3), (b[0] + 5, b[1] + 3 - p['jaw']), 1.4, .5, 'marble'); f.limb((b[0] - 1, b[1] + 4), (b[0] + 4, b[1] + 5 + p['jaw']), 1.3, .5, 'marble')
        if v == 0:
            for bk in (1, 0):
                for n, a in enumerate((-6, 0, 6)): k = 0 if ph is None else ((ph + n + bk) % 2) * 2; c = far(HD) if bk else HD; q = (x + a * z + bk * 1.6, y + 2 * z); kn = (q[0] + (a > 0) * 3 - (a < 0) * 3, y + 1 * z); f.limb(q, kn, 1.3, 1.1, c); f.limb(kn, (kn[0] + (1.4 if a >= 0 else -1.4), G - 1.6 - k), 1.1, .6, c)
            hx, hy = x + 10 * z + p['hit'] * 2, y + .6 * z - p['up'] * 2; f.ball((hx, hy), 4 * z, 3.7 * z, HD); horn((hx + 1.6 * z, hy - 2 * z), 'cloth_brown' if shape == 'furnace' else GL); f.ball((x + 4.4 * z, y - .8 * z), 5.4 * z, 5.6 * z, HD); f.ball((x - 2 * z, y - 1.4 * z), 9.4 * z, 7.6 * z, SH, cut=lambda a, b: b < 5 * z)
            f.line((x - 11 * z, y + 1.4 * z), (x + 6 * z, y - 5.6 * z) if shape != 'x' else 0, R5(SH)[0]) if shape != 'bone' else None
            if shape == 'furnace': [f.limb((x - 8 + a, y - 6 + abs(a - 6) * .3), (x - 9.4 + a, y + 2.4), 1.3, .9, GL, edge=False, bias=.2) for a in (0, 5.4, 10.6)]
            if shape == 'furnace':      # 1.17.0: head, shoulders and shell were one black ball: a paler head, a lit seam under the shell and a plate behind the horn
                [f.limb((x + a * z, y + (3.0 if n % 2 else 3.4) * z), (x + (a + 2.6) * z, y + 3.4 * z), .8, .8, [R5(GL)[q] for q in (0, 1, 1, 2, 2)], edge=False) for n, a in enumerate((-9.6, -5.8, -2.0, 1.8))]; f.line((x + 5.4 * z, y - 5.4 * z), (x + 7.6 * z, y - 1.6 * z), R5(HD)[4], False); f.line((x + 7.6 * z, y - 1.6 * z), (x + 7.4 * z, y + 2.4 * z), R5(HD)[3], False); f.px(hx + 3.4 * z, hy + 1.6 * z, R5(GL)[3]); f.px(hx + 2.4 * z, hy + 2.2 * z, R5(GL)[2])
            if shape == 'scarab': [f.limb(m, n_, 1, .9, GL, edge=False, bias=.1) for m, n_ in (((x - 9, y - 1), (x - 2, y - 5.4)), ((x - 6, y + 2.6), (x + 3, y - 1)))]; f.ball((x - 3, y - 6), 1.4, 1, light(SH), edge=False, flat=4)
            if shape == 'bone': [f.limb((x - 8 + a, y - 5.4 + abs(a - 6) * .4), (x - 9 + a, y + 2.8), 1.2, 1, 'marble') for a in (0, 4, 8, 12)]; f.limb((x - 10, y - 3), (x + 4, y - 6.4), 1.3, 1.3, 'marble')
            aeye(f, hx + 1 * z, hy - 1.4, p, {'furnace': 'fire', 'scarab': 'petal_yellow', 'bone': 'magic_red'}[shape])
        else:
            x = 32; y = G - 7 * z
            for s in (-1, 1): [(f.limb((x + s * 5 * z, y + a), (x + s * (9 + n) * z, y + a - 1), 1.3, 1, HD), f.limb((x + s * (9 + n) * z, y + a - 1), (x + s * (11 - n) * z, min(G - 1.6, y + a + 5) - ((n + (s > 0) + (s0 > 0)) % 2) * 1.6), 1, .6, HD)) for n, a in enumerate((-3, 1, 4))]
            v == 2 and f.ball((x, y - 5 * z), 4.4 * z, 3.8 * z, HD); f.ball((x, y - .6), 8 * z, 7.6 * z, SH); shape != 'bone' and f.line((x, y - 7.6 * z), (x, y + 6 * z), R5(SH)[0])
            for s in (-1, 1):
                if shape == 'furnace': f.limb((x + s * 3.6 * z, y - 5 * z), (x + s * 4.4 * z, y + 3 * z), 1.3, .9, GL, edge=False, bias=.2)
                if shape == 'scarab': f.limb((x + s * 2, y - 5), (x + s * 6, y - 1), 1, .9, GL, edge=False, bias=.1); f.limb((x + s * 2, y), (x + s * 5.4, y + 4), 1, .9, GL, edge=False, bias=.1)
            if shape == 'bone': [f.limb((x - 6, y + a), (x + 6, y + a), 1.2, 1.2, 'marble') for a in (-5, -1, 3)]; f.limb((x, y - 7), (x, y + 5), 1.3, 1.3, 'marble')
            if v == 1: f.ball((x, y + 3 * z), 4.6 * z, 3.8 * z, HD); [aeye(f, x + s * 2.2 * z - .5, y + 2 * z, None, {'furnace': 'fire', 'scarab': 'petal_yellow', 'bone': 'magic_red'}[shape]) for s in (-1, 1)]; shape == 'furnace' and (f.limb((x - 2 * z, y + 5 * z), (x + 2 * z, y + 5 * z), .9, .9, GL, edge=False), f.limb((x, y), (x, y - 9 * z), 2.2, .6, 'cloth_brown')); shape == 'scarab' and f.ball((x, y - 1), 2, 1.6, GL); shape == 'bone' and [f.limb((x + s * 2, y + 5.4), (x + s * .6, y + 8), 1.2, .5, 'marble') for s in (-1, 1)]
    return d
def crawler(f, p, v, s0, i, K):
    A, B, C = K; ph = p['ph']; x = 31 + p['dx'] * .8; y = G - 8.4 + p['bob'] * .5 + p['up'] * .8 - p['hit']; DK = deep(A)
    if v == 0:
        for n in range(6): k = 0 if ph is None else ((ph + n) % 3 == 0) * 2; q = x - 11 + n * 4.4; f.limb((q, y + 3), (q + .6, G - 1.6 - k), 1.2, .7, 'coal')
        [f.line((x + 13 + p['hit'] * 2, y - 2 + a), (x + 20 + p['hit'] * 2, y - 6 + a * 2 - p['up'] * 2), 'coal:3', False) for a in (0, 2)]; [f.line((x - 14, y + a), (x - 18, y + 2 + a), 'coal:3', False) for a in (0, 2)]
        f.ball((x + 12 + p['hit'] * 2, y + 1), 3.6, 4, DK); aeye(f, x + 13 + p['hit'] * 2, y - 1, p, 'petal_yellow')
        for n in range(7): u = abs(n - 3) / 3; f.ball((x - 11 + n * 3.6 + (p['hit'] if n > 3 else 0), y - .6 + u * 1.8), 4, 7.8 - u * 2.4, A if n % 2 == 0 else [R5(A)[j] for j in (0, 1, 2, 3, 3)], cut=lambda a, b: b < 5)
        for a, l, t in ((-7, 6, -104), (-1.6, 8, -92), (4, 6, -78)): b = (x + a, y - 6.4); f.plate([(b[0] - 2.4, b[1] + 1.4), pol(b, t, l), (b[0] + 2.4, b[1] + 1.4)], R5(C), n=(-.1, -.2)); f.px(b[0] - .4, b[1] - 2, light(C)[4])
    else:
        x = 32; y = G - 9
        for s in (-1, 1): [f.limb((x + s * 6, y + 1 + a), (x + s * 9.6, min(G - 1.6, y + 5 + a) - ((n + (s > 0) + (s0 > 0)) % 2) * 1.6), 1.2, .7, 'coal') for n, a in enumerate((-3, 0, 3))]
        [f.ball((x, y - 3 + n * 2.6 - (0 if v == 1 else 0)), 7.4 + n * .5 - abs(n - 1.4) * .3, 5.4, A if n % 2 == 0 else [R5(A)[j] for j in (0, 1, 2, 3, 3)], cut=lambda a, b: b < 4) for n in range(4)]; [f.plate([(x + a - 2, y - 6), (x + a * 1.3, y - 13 + abs(a)), (x + a + 2, y - 6)], C, n=(0, -.2)) for a in (-4, 4, 0)]
        if v == 1: f.ball((x, y + 4), 5, 3.8, DK); [aeye(f, x + s * 2.4 - .5, y + 3, None, 'petal_yellow') for s in (-1, 1)]; [f.line((x + s * 2, y + 1), (x + s * 6, y - 4), 'coal:3', False) for s in (-1, 1)]
def crab(kind):
    def d(f, p, v, s0, i, K):
        A, B, C = K; ph = p['ph']; z = 1.24 if kind != 'tide' else 1.; x = 32 + p['dx'] * .45; y = G - 8 * z + p['bob'] * .6 + p['up'] - p['hit'] * 1.4; A = R5(A)
        for s in (-1, 1):
            for n, a in enumerate((4.4, 7, 9)): k = 0 if ph is None and not s0 else (((ph or 0) + n + (s > 0) + (s0 > 0)) % 2) * 2; kn = (x + s * (a + 4) * z, y - 1 + n * 1.2); f.limb((x + s * a * .8 * z, y + 1.4), kn, 1.5 * z, 1.3 * z, deep(A)); f.limb(kn, (x + s * (a + 5.4 - n * .6) * z, G - 1.6 - k), 1.2 * z, .6, deep(A))
        def claw(s): 
            r = p['hit'] * (3.4 if s > 0 else 1); up = p['up'] * 7 + (r * .4) + (3 if v == 1 else 0); e = (x + s * 11.4 * z + r * .4, y - 3 * z - up * .5); h = (x + s * 12.6 * z + r, y - 8.6 * z - up + p['hit'] * 5); f.limb((x + s * 7.4 * z, y - 1), e, 1.9 * z, 1.7 * z, A); f.limb(e, h, 1.7 * z, 1.7 * z, A); f.ball((h[0], h[1] - 1.4), 4.2 * z, 3.8 * z, A); j = .8 + p['jaw'] * .9; f.limb((h[0] - s * 1.4, h[1] - 3), (h[0] - s * (2.4 + j), h[1] - 8.4 * z), 1.9 * z, .7, A); f.limb((h[0] + s * 1.8, h[1] - 3), (h[0] + s * (1.4 + j * .4), h[1] - 7.6 * z), 1.7 * z, .7, A); f.px(h[0] - 1, h[1] - 2.4, light(A)[4])
        v == 2 and [claw(s) for s in (-1, 1)]
        if kind == 'geode': [spire(f, (x + a, y - 5 * z), -90 + a * 5, l, 2.2, C) for a, l in ((-6, 7), (6, 7), (-2.4, 10.4), (3, 9), (0, 6.4))]
        if kind == 'stalag': [f.plate([(x + a - 2.6, y - 4 * z), (x + a * 1.06, y - 4 * z - l), (x + a + 2.8, y - 4 * z)], 'stone', n=(a * .04, -.2)) for a, l in ((-6.4, 7), (6.4, 6), (-2.6, 12), (2.8, 10), (0, 7))]
        f.ball((x, y), 9.6 * z, 6.4 * z, A); f.ball((x, y - 2 * z), 7 * z, 3.4 * z, A, edge=False, bias=.06); [f.ball((x + a * z, y - 3 * z + abs(a) * .2), 1.3, .9, light(A) if kind == 'tide' else deep(A), edge=False) for a in (-4.4, 0, 4)]; v < 2 and f.limb((x - 6 * z, y + 3.4 * z), (x + 6 * z, y + 3.4 * z), 1.5, 1.5, C if kind == 'tide' else deep(A), edge=False)
        if v < 2:
            o_ = 1.4 if v == 0 else 0
            for s in (-1, 1): e = (x + s * 3 * z + o_, y - (9.4 if kind == 'tide' else 1.4) * (1 if kind != 'tide' else 1)); kind == 'tide' and f.limb((x + s * 2.6 + o_, y - 4), e, 1, .9, A); f.ball(e, 1.9, 1.9, 'petal_white' if kind == 'tide' else INK, flat=4 if kind == 'tide' else None); f.line((e[0] - 1, e[1]), (e[0] + 1, e[1]), 'ink:0') if p['shut'] else f.ball((e[0] + o_ * .4, e[1] + .2), 1, 1.2, INK if kind == 'tide' else R5('magic_violet' if kind == 'geode' else 'petal_yellow'), edge=False, flat=None if kind == 'tide' else 4)
            f.line((x + o_ - 2, y + 1.6), (x + o_ + 2, y + 1.6), 'ink:0'); p['jaw'] > .5 and f.ball((x + o_, y + 2), 2.2, 1.2, INK, edge=False)
        v < 2 and [claw(s) for s in (-1, 1)]
    return d
# ------------------------------------------------------------------ toads and seals
def toad(kind):
    def d(f, p, v, s0, i, K):
        A, B, C = K; WT = B if kind == 'rot' else deep(A); EY = 'petal_yellow'; ph = p['ph']; hop = {None: 0, 0: 0, 1: 4, 2: 3, 3: 0}[ph] + p['hit'] * 2; st = {None: 0, 0: 0, 1: 3, 2: 2, 3: 0}[ph] + p['hit'] * 3; x = 31 + p['dx'] * .8; y = G - 8 - hop + p['bob'] * .6 + p['up'] * 1.6; j = p['jaw'] * 1.2; thr = 1 + p['bob'] * .16 + p['up'] * .3
        if v == 0:
            f.limb((x + 5, y + 2), (x + 8, G - 2 - hop * .6), 2, 1.6, far(A)); f.ball((x - 2, y - .4), 10, 7.6, A, rot=-.24); f.ball((x + 3, y + 3), 7 * thr, 4.4 * thr, light(B) if kind == 'bog' and B not in ('cloth_green',) else ['fur_cream:0', 'fur_cream:1', 'fur_cream:2', 'fur_cream:3', 'fur_cream:4'], edge=False, bias=.04)
            hx, hy = x + 7, y - 4; j > .5 and f.plate([(hx - 6, hy + 2), (hx + 8, hy + 1), (hx + 6, hy + 4 + j), (hx - 4, hy + 4 + j * .5)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:2'], edge=False); p['hit'] and (f.limb((hx + 5, hy + 3), (hx + 18, hy + 2), 1.5, 1.2, 'cloth_pink'), f.ball((hx + 18, hy + 2), 2.1, 1.9, 'cloth_pink')); f.ball((hx, hy), 7.4, 4.8, A); f.line((hx - 5, hy + 2.6), (hx + 6.4, hy + 1.8), 'ink:0'); f.px(hx + 6, hy - 1.4, 'ink:0')
            f.ball((hx - .6, hy - 4), 3.2, 3, A); f.ball((hx + .2, hy - 4), 2.1, 2.1, EY, edge=False, flat=3); f.line((hx - 1.4, hy - 4), (hx + 2, hy - 4), 'ink:0') if p['shut'] else f.line((hx - .6, hy - 4), (hx + 1.4, hy - 4), 'ink:0')
            f.ball((x - 6 - st * .3, y + 2), 5.6, 4.8, A); f.limb((x - 7 - st, y + 5), (x - 1 - st * 1.6, G - 2 - hop * .5), 2.2, 1.6, A); f.ball((x + .6 - st * 1.6, G - 1.7 - hop * .5), 3, 1.2, A, cut=lambda a, b: b < 1); f.limb((x + 5.4, y + 2), (x + 6 + st, G - 2 - hop * .7), 2.2, 1.7, A); f.ball((x + 7.4 + st, G - 1.7 - hop * .7), 2.6, 1.2, A, cut=lambda a, b: b < 1)
            [f.ball((x + a, y + b), r, r * .86, WT) for a, b, r in ((-8, -4.4, 1.6), (-4, -7, 1.9), (0, -7.6, 1.5), (-10, -.6, 1.4), (-5.4, -2.6, 1.5))]
        else:
            x = 32; y = G - 8 - (1 if s0 > 0 else 0); [f.ball((x + s * 7.4, y + 3), 4.6, 4.8, A) for s in (-1, 1)]; [f.ball((x + s * 8.4, G - 1.9), 3.4, 1.4, A, cut=lambda a, b: b < 1.1) for s in (-1, 1)]; f.ball((x, y), 9.4, 7.6, A)
            if v == 1:
                f.ball((x, y + 3), 7 * (1.06 if s0 > 0 else 1), 4.6, 'fur_cream', edge=False); [f.limb((x + s * 4.4, y + 3), (x + s * 4.8, G - 2), 1.9, 1.5, A) for s in (-1, 1)]; f.ball((x, y - 3.6), 8, 4.6, A); f.line((x - 6, y - 1.6), (x + 6, y - 1.6), 'ink:0')
                for s in (-1, 1): f.ball((x + s * 5, y - 7.4), 3, 2.8, A); f.ball((x + s * 5, y - 7.4), 2, 2, EY, edge=False, flat=3); f.line((x + s * 5 - 1, y - 7.4), (x + s * 5 + 1, y - 7.4), 'ink:0')
            else: [f.ball((x + s * 5, y - 7), 3, 2.6, A) for s in (-1, 1)]; [f.ball((x + a, y + b), r, r * .86, WT) for a, b, r in ((-5, -2, 1.8), (0, -4, 2), (5, -1.6, 1.7), (-2, 1.6, 1.6), (3, 3, 1.5))]
    return d
def seal(kind):
    def d(f, p, v, s0, i, K):
        A, B, C = K; ph = p['ph']; w = {None: 0, 0: 1, 1: -1.4, 2: .6, 3: 0}[ph]; x = 32 + p['dx'] * .8; y = G - 7 + p['bob'] * .4; up = p['up'] * 3 - p['hit'] * 2; tusk = kind == 'tusk'; z = 1.16 if tusk else 1.
        if v == 0:
            t = (x - 14 * z, y + 2.6); [f.limb(t, (t[0] - 6, t[1] - 1 + a + (w if a < 0 else 0)), 1.8, 1.7, deep(A)) for a in (-3, 1.4)]; f.limb(t, (x - 5, y - .4 + w * .4), 3 * z, 6.4 * z, A); f.limb((x - 5, y - .4 + w * .4), (x + 5, y - 4 + w * .5 - up * .4), 6.4 * z, 6 * z, A, edge=False); hx, hy = x + 9 * z + p['hit'] * 4, y - 9.6 * z + w * .5 - up + (2 if p['shut'] else 0); f.limb((x + 5, y - 4), (hx - .6, hy + 1), 5.8 * z, 4.8 * z, A, edge=False); fur(f, (x - 8, y), (x + 4, y - 2), 5, 6, A, .7); f.limb((x + 7 * z, y + 1), (hx + 1, hy + 5), 3, 2.6, B if not tusk else light(A), edge=False, bias=.05)
            kind == 'shore' and [f.ball((x + a, y + b), 1.3, 1, deep(A), edge=False) for a, b in ((-10, 0), (-6, -3.4), (-2, 1), (1, -4), (5, -6))]; f.plate([(x + 1, y - .6), (x + 5, y - 1), (x + 8 + w, G - 2), (x + 2 + w, G - 1.4)], deep(A), n=(-.1, .1))
            f.ball((hx, hy), 5.2 * z, 4.8 * z, A); M = light(A) if tusk else B; f.ball((hx + 4.4, hy + 1.8), 3.4, 2.7, M); f.px(hx + 7.4, hy + .2, 'ink:0'); f.px(hx + 6.4, hy, 'ink:0'); p['jaw'] > .5 and f.ball((hx + 4.4, hy + 4.4), 2.2, 1 + p['jaw'] * .4, INK, edge=False); [f.line((hx + 4, hy + 2 + a), (hx + .6, hy + 3.4 + a), 'ink:1') for a in (0, 1.6)] if not tusk else [f.px(hx + 3 + a, hy + 2 + (a % 2), 'ink:1') for a in (0, 1, 2, 3)]
            tusk and [f.limb((hx + a, hy + 3.4), (hx + a + .4 + p['hit'], hy + 10.4), 1.4, .6, 'marble') for a in (6, 3)]; aeye(f, hx + 1, hy - 1.6, p, None, True)
        else:
            x = 32; [f.limb((x + s * 5, y - 1), (x + s * 9.4, G - 2 - (s == s0) * 1.4), 2.6, 2, deep(A)) for s in (-1, 1)]; f.ball((x, y), 8.4 * z, 7 * z, A); hy = y - 8.6 * z
            if v == 1:
                f.limb((x, y), (x, hy), 6 * z, 4.8 * z, A, edge=False); f.ball((x, y - 1), 5, 6, B if not tusk else light(A), edge=False); f.ball((x, hy), 5.6 * z, 5 * z, A); M = light(A) if tusk else B; [f.ball((x + s * 2, hy + 2.4), 2.6, 2.2, M) for s in (-1, 1)]; f.px(x - 1, hy + .6, 'ink:0'); f.px(x, hy + .6, 'ink:0'); tusk and [f.limb((x + s * 2.2, hy + 4), (x + s * 2.6, hy + 10.4), 1.4, .6, 'marble') for s in (-1, 1)]; [aeye(f, x + s * 3.2 - .5, hy - 1.6, None, None, True) for s in (-1, 1)]
            else:      # 1.17.0: from behind it was a blank lump: its spine, its spots, and the hind flippers spread toward us
                f.ball((x, hy), 5.4 * z, 4.8 * z, A); f.limb((x, hy + 2), (x, y), 5 * z, 7.4 * z, A, edge=False); f.line((x - .5, hy + 3), (x - .5, y + 2), deep(A)[1]); f.line((x - 1.5, hy + 4), (x - 1.5, y + 1), light(A)[3])
                [f.ball((x + a, y + b), 1.4, 1.1, deep(A), edge=False) for a, b in ((-4.4, -4), (3.4, -6), (5, -1), (-5.4, .6), (2.4, 1.4))] if kind == 'shore' else [f.line((x + a, y + b), (x + a + 2.4, y + b + 1), deep(A)[1]) for a, b in ((-6, -3), (3, -4), (-5, 1), (4, 0))]
                for s in (-1, 1): q = (x + s * 1.2 + s0 * .8, y + 4.4); f.plate([(q[0], q[1] - 1), (q[0] + s * 4.6, q[1] - .6), (q[0] + s * 7.6, G - 2.6), (q[0] + s * 4.8, G - 1.4), (q[0] + s * 1.2, G - 1.2)], light(A), n=(s * .1, -.5)); [f.line((q[0] + s * (1.4 + a), q[1] + 1), (q[0] + s * (2 + a * 1.6), G - 2), deep(A)[1]) for a in (.6, 2.4)]
    return d
def worm(f, p, v, s0, i, K):
    A, B, C = K; t = i * 1.4; x = 30 + p['dx'] * .7
    def mouth(q, r): f.ball(q, r, r, light(A)); f.ball(q, r * .66, r * .66, 'cloth_pink', edge=False); f.ball(q, r * .56 + p['jaw'] * .3, r * .56 + p['jaw'] * .3, INK, edge=False); [f.limb(pol(q, a, r * .72), pol(q, a, r * .36), .9, .5, 'marble', edge=False) for a in range(0, 360, 60)]
    if v == 0:
        ph = p['ph']; pts = []
        for n in range(15): u = n / 14; wv = math.sin(u * 5 + t * (1 if ph is not None else .4)); h = max(0, (u - .5) / .5) ** 1.5; pts.append((x - 22 + u * 32 + p['hit'] * h * 9 - p['up'] * h * 7, G - 5.4 - h * (19 + p['up'] * 4 - p['hit'] * 13) - (max(0, wv) * 2.6 * (1 - h) if u > .06 else 0)))
        w = [2 + min(1, n / 5) * 4.2 for n in range(15)]
        for n in range(14): f.limb(pts[n], pts[n + 1], w[n], w[n + 1], A if n % 2 else [R5(A)[j] for j in (0, 1, 2, 3, 3)], edge=n % 2 == 0)
        for n in range(3, 14, 2): f.ball((pts[n][0] + (1 if n > 9 else 0), pts[n][1] + w[n] * .5), w[n] * .5, w[n] * .34, light(B), edge=False)
        e = pts[-1]; q = (e[0] + 4, e[1] + 1 + p['hit'] * 1); f.limb(e, q, 6.2, 5.4, A); mouth((q[0] + 1.6, q[1] + .4), 4.8 + p['jaw'] * .3)
    else:
        x = 32; sw = s0 * 1.4; pts = [(x + sw * 2, G - 5), (x - sw, G - 11), (x + sw * .4, G - 18), (x, G - 24)]; f.limb((x - 12, G - 4), (x, G - 5), 3, 6, A); [f.limb(pts[n], pts[n + 1], 6.4 - n * .1, 6.2, A if n % 2 else [R5(A)[j] for j in (0, 1, 2, 3, 3)]) for n in range(3)]; v == 1 and [f.ball((x, G - 8 - n * 5), 3.6, 2, light(B), edge=False) for n in range(3)]; f.ball((x, G - 25), 6, 5.6, A); v == 1 and mouth((x, G - 24), 4.8)
# ------------------------------------------------------------------ mushrooms, a stump, a cactus
def cap(kind):
    def d(f, p, v, s0, i, K):
        A, B, C = K; z = {'cap': 1., 'glow': 1., 'morel': 1.5}[kind]; ph = p['ph']; bobb = 0 if ph is None else (0, -1.4, 0, -1.4)[ph]; x = 32 + p['dx'] * .7; y = G - 4 * z + bobb + p['bob'] * .5; ST = 'fur_cream' if kind != 'cap' and B in ('fur_cream',) else B; ln = p['hit'] * 3 - p['up'] * 2; sq = 1 + p['up'] * .12 + (.16 if p['shut'] else 0); o_ = 1.6 if v == 0 else 0; h = (7.6 if kind != 'morel' else 14) / sq; T_ = (x + ln, y - h - 1)
        for s in (-1, 1): lf = 1.6 if s == s0 else 0; f.ball((x + s * 3 * z + o_ * .4, G - 2 - lf), 2.7 * z, 1.7 * z ** .5, deep(ST), cut=lambda a, b: b < 1.4)
        f.limb((x, y - 1), T_, 5.2 * z * sq ** .5, 4 * z, ST); h2 = 4 * z
        for s in (-1, 1): a0 = (x + s * 4.4 * z + ln * .4, y - h * .5); q = (a0[0] + s * 3 * z + p['hit'] * 3, a0[1] + 1.6 - p['up'] * 5 - p['hit'] * 2 + (s0 * s) * .8); f.limb(a0, q, 1.5 * z ** .5, 1.3 * z ** .5, ST)
        if kind == 'morel':
            c = (T_[0], T_[1] - 5); f.limb((c[0], c[1] + 3), (c[0] + ln * .3, c[1] - 11), 9.4, 4, A); [f.ball((c[0] + a + ln * .02 * r, c[1] + 6 - r * 4.4), 1.7, 1.9, INK if (n + r) % 4 else R5(C if C != B else 'magic_teal'), edge=False, flat=None) for r in range(5) for n, a in enumerate(((-6.4, -2.2, 2.2, 6.4), (-4.4, 0, 4.4), (-5, -1.6, 1.8, 5), (-3, 1), (-1.4, 2))[r])]; [f.px(c[0] + a, c[1] + b, 'magic_teal:4') for a, b in ((-3, 2), (4, -4), (0, -10))]
        else:
            c = (T_[0], T_[1] - .4); f.ball((c[0], c[1] + 1), 9.4 * sq, 2.2, deep(ST)); f.ball(c, 10.4 * sq, 8.4 / sq, A, cut=lambda a, b: b < 1.4); [f.ball((c[0] + a * sq, c[1] - b / sq), r, r * .8, light('petal_white' if kind == 'cap' else C), edge=False) for a, b, r in ((-5.4, 2.4, 1.7), (-.6, 5.4, 2.2), (5, 2.6, 1.6), (7.4, .4, 1), (-2, 1.6, 1.1))]; kind == 'glow' and [(f.line((c[0] + a, c[1] + 2), (c[0] + a, c[1] + 4 + (n + i) % 3), 'magic_teal:3', False), f.px(c[0] + a, c[1] + 5 + (n + i) % 3, 'magic_teal:4', False)) for n, a in enumerate((-8, 8))]
        v < 2 and face(f, x + o_ + ln * .6, y - h * (.62 if kind != 'morel' else .42), p, 2.2 * z, None, True, .8 if z == 1 else 1.1)
    return d
def stump(f, p, v, s0, i, K):
    A, B, C = K; ph = p['ph']; x = 32 + p['dx'] * .7; y = G - 10 + (0 if ph is None else (0, -1, 0, -1)[ph]) + p['bob'] * .5; ln = p['hit'] * 3 - p['up'] * 2; o_ = 2 if v == 0 else 0
    for s in (-1, 1): lf = 2 if s == s0 else 0; f.limb((x + s * 4, y + 3), (x + s * 5.4, G - 2.4 - lf), 3, 2.4, deep(A)); [f.limb((x + s * 5.4, G - 2.4 - lf), (x + s * 5.4 + a, G - 1.6 - lf), 1.4, .7, deep(A)) for a in (-3.4, 0, 3.4)]
    def arm(s, c): b = (x + s * 7 + ln * .5, y - 5); e = (b[0] + s * 4.4 + p['hit'] * 2, b[1] + 2 - p['up'] * 7); h = (e[0] + s * 1 + p['hit'] * 5, e[1] + 4 - p['up'] * 9 - p['hit'] * 2); f.limb(b, e, 2, 1.7, c); f.limb(e, h, 1.8, 1.7, c); [f.limb(h, pol(h, a, 3.6), 1, .5, c) for a in (50, 90, 130)]
    arm(-1 if v else 1, far(A) if v == 0 else A); f.limb((x, y + 3), (x + ln, y - 8), 7.8, 7, A); [f.line((x - 5 + a * 3 + ln * .4, y - 6 + (a % 2)), (x - 5.4 + a * 3, y + 3 - (a % 2) * 2), R5(A)[1]) for a in range(4)]; T_ = (x + ln * 1.1, y - 10.4)
    for s, l in ((-1, 9), (1, 8)): b = (T_[0] + s * 5, T_[1] + 1); m = (b[0] + s * 3, b[1] - l * .6); f.limb(b, m, 1.8, 1.3, A); f.limb(m, (m[0] - s * .6, m[1] - l * .7), 1.2, .5, A); f.limb(m, (m[0] + s * 3.4, m[1] - 2.4), 1, .5, A); f.plate([(m[0] - s * .6, m[1] - l * .7), (m[0] - s * 3.6, m[1] - l * .7 - 3), (m[0] + s * 1.6, m[1] - l * .7 - 3.4)], B, n=(0, -.2))
    f.ball(T_, 7.4, 2.9, C); f.ball(T_, 5, 1.8, deep(C), edge=False); f.ball(T_, 2.6, .9, light(C), edge=False); [f.ball((T_[0] + a, T_[1] + 2.4 + abs(a) * -.1), 2.9, 1.9, B) for a in (-6, -2, 2.4, 6.2)]
    if v < 2:
        e = (x + o_ + ln * .6, y - 3.4)
        for s in (-1, 1): q = (e[0] + s * 3, e[1]); f.ball(q, 2, 2.2, INK, edge=False); p['shut'] or (f.px(q[0] - .4, q[1] - .4, 'petal_yellow:4'), f.px(q[0] + .6, q[1] - .4, 'petal_yellow:3')); f.line((q[0] - s * 1.6 - 1, q[1] - 2 + (0 if s < 0 else 0)), (q[0] + s * 1.6, q[1] - 3.4), R5(A)[0])
        f.plate([(e[0] - 3.4, e[1] + 4), (e[0] + 3.4, e[1] + 4), (e[0] + 2, e[1] + 6 + p['jaw']), (e[0] - 2, e[1] + 6 + p['jaw'])], INK, edge=False); f.px(e[0] - 1.4, e[1] + 4, R5(C)[3]); f.px(e[0] + 1.4, e[1] + 4, R5(C)[3])
    arm(1 if v else -1, A)
def cactus(f, p, v, s0, i, K):
    A, B, C = K; ph = p['ph']; x = 32 + p['dx'] * .7; y = G - 7 + (0 if ph is None else (0, -1, 0, -1)[ph]) + p['bob'] * .5; ln = p['hit'] * 3.4 - p['up'] * 2; o_ = 2 if v == 0 else 0; top = (x + ln, y - 18)
    for s in (-1, 1): lf = 2 if s == s0 else 0; f.limb((x + s * 3, y + 1), (x + s * 3.6, G - 2.6 - lf), 2.6, 2.4, deep(A)); f.ball((x + s * 4 + o_ * .4, G - 2 - lf), 3, 1.6, deep(A), cut=lambda a, b: b < 1.3)
    def arm(s, c): b = (x + s * 5 + ln * .4, y - 6 - (s > 0) * 2); e = (b[0] + s * 5.4 + p['hit'] * 2.4, b[1] + .6 - p['up'] * 2); h = (e[0] + s * .6 + p['hit'] * 5, e[1] - 6.4 - p['up'] * 3 + p['hit'] * 6); f.limb(b, e, 2.8, 2.7, c); f.limb(e, h, 2.7, 2.4, c); f.line((e[0], e[1]), (h[0], h[1]), R5(c)[4]); [f.px(e[0] + (h[0] - e[0]) * u + q, e[1] + (h[1] - e[1]) * u, 'petal_white:4', False) for u, q in ((.2, 3), (.7, -3), (1, 3))]; f.ball((h[0], h[1] - 2.4), 1.4, 1.2, 'cloth_pink')
    arm(1, far(A) if v == 0 else A); f.limb((x, y), top, 6.6, 5.8, A)
    for a in (-4, -1.4, 1.4, 4): f.line((x + a, y + 3), (top[0] + a * .84, top[1] - 3 + abs(a) * .5), R5(A)[1 if a in (-4, 1.4) else 4])
    [f.px(x + a + ln * u, y - 18 * u, 'petal_white:4') for a, u in ((-5.4, .2), (-6, .6), (5.6, .1), (5.4, .5), (5, .9), (-2.6, .95), (2.8, .7), (-2.8, .02))]
    f.ball((top[0], top[1] - 5), 3.4, 1.6, 'cloth_pink'); [f.plate([(top[0], top[1] - 5), pol((top[0], top[1] - 5), a - 12, 4.4), pol((top[0], top[1] - 5), a, 6), pol((top[0], top[1] - 5), a + 12, 4.4)], 'cloth_pink', n=(0, -.2)) for a in (-150, -30, -120, -60, -90)]; f.ball((top[0], top[1] - 6), 1.4, 1.2, 'petal_yellow')
    if v < 2: e = (x + o_ + ln * .7, y - 11); face(f, e[0], e[1], p, 2.6); [f.line((e[0] + s * 1.2, e[1] - 3), (e[0] + s * 4, e[1] - 4), R5(A)[0]) for s in (-1, 1)]
    arm(-1, A)
# ------------------------------------------------------------------ the snail and the mimic
def snail(f, p, v, s0, i, K):
    A, B, C = K; ph = p['ph']; st = 0 if ph is None else (1.4, 0, -1.4, 0)[ph]; x = 31 + p['dx'] * .7; inn = 4 * p['shut']; SK = B; SH = 'cloth_teal' if False else C
    if v == 0:
        hx, hy = x + 12 + st + p['hit'] * 5 - p['up'] * 3 - inn, G - 9 - p['up'] * 2 + p['hit'] * 2 + inn; f.limb((x - 13 - st, G - 3.2), (x - 4, G - 4.4), 1.4, 3, A); f.limb((x - 4, G - 4.4), (x + 8 + st, G - 4.4), 3, 3.2, A); f.limb((x + 8 + st, G - 5), (hx, hy), 3.2, 3.3, A); f.line((x - 12, G - 2), (x + 10 + st, G - 2), deep(A)[1])
        for a, l in ((0, 8), (3, 7)): t = (hx + 1 + a * .8 + p['hit'], hy - 3 - l + inn); f.limb((hx + a * .5, hy - 2), t, 1.1, .9, A); f.ball(t, 1.7, 1.7, 'petal_white', flat=4); p['shut'] or f.px(t[0] + .4, t[1], 'ink:0')
        f.line((hx + 1, hy + 1.4), (hx + 3, hy + 1.2), 'ink:0'); p['jaw'] > .5 and f.ball((hx + 2, hy + 1.6), 1.4, 1.2, INK, edge=False); c = (x - 3, G - 13.6 + p['bob'] * .4); f.ball(c, 10.4, 9.8, B); pts = [pol(c, a * 24, 9 - a * .56) for a in range(15)]; [f.limb(pts[n], pts[n + 1], 1.5 - n * .05, 1.45 - n * .05, SH, edge=False) for n in range(14)]; f.ball((c[0] - 4.4, c[1] - 5.6), 1.7, 1.2, light(B), edge=False, flat=4)
        [f.ball((c[0] + a, c[1] + b), 1.4, 1.2, 'cloth_pink') for a, b in ((-8, 5), (6, 6))]
    else:
        x = 32; c = (x, G - 13.6); v == 2 and f.limb((x, G - 5), (x + s0, G - 2.4), 3.4, 1.8, A); f.ball(c, 7.4, 9.6, B); [f.limb((x - 6 + abs(a) * .1, c[1] + a), (x + 6 - abs(a) * .1, c[1] + a), 1.1, 1.1, SH, edge=False) for a in (-5.4, 0, 5)]
        if v == 1: f.ball((x, G - 4.4), 5.6, 3.2, A); f.ball((x, G - 8), 4.2, 3.8, A); [(f.limb((x + s * 1.8, G - 10), (x + s * 3.6 + s0 * .5, G - 17), 1.1, .9, A), f.ball((x + s * 3.6 + s0 * .5, G - 17), 1.8, 1.8, 'petal_white', flat=4), f.px(x + s * 3.6 + s0 * .5 - .5, G - 17, 'ink:0')) for s in (-1, 1)]; f.line((x - 1.4, G - 6.4), (x + 1.4, G - 6.4), 'ink:0')
def mimic(f, p, v, s0, i, K):
    A, B, C = K; ph = p['ph']; hop = 0 if ph is None else (0, 3, 1, 0)[ph]; x = 32 + p['dx'] * .8; y = G - 2 - hop - p['hit'] * 2; op = (0, .12, .3, .45, .3, .12, .7, 1.3, .2, 1.0, .7)[i] if v == 0 else (.2 if s0 > 0 else .08); w = 11; h = 10; W_ = R5(A); lid = 8; o_ = 1 if v == 0 else 0; ly = y - h - op * 5
    def box(q, a, c): f.plate(q, c, n=a, curve=.35)
    for s in (-1, 1): f.limb((x + s * 7, y - 1), (x + s * 7.6, y + 1.2), 1.7, 1.2, 'gold' if C == 'gold' else C)
    if v < 2:
        op > .05 and box([(x - w + 1, y - h + 1), (x + w - 1, y - h + 1), (x + w - 1, ly - 1), (x - w + 1, ly - 1)], (0, 0), ['ink:0', 'ink:0', 'cloth_purple:0', 'cloth_purple:1', 'cloth_purple:1'])
        if op > .2: [(f.ball((x + s * 4 + o_ * 1.6, ly + 1.4 + op), 2, 1.9, 'petal_yellow', flat=3), f.ball((x + s * 4 + o_ * 2, ly + 1.6 + op), .9, 1.2, INK, edge=False)) for s in (-1, 1)]
        if op > .4: q = [(x + 1, y - h + .4), (x + 5 + p['hit'] * 4, y - h + 2), (x + 8 + p['hit'] * 9, y - h + 5 + p['sw'])]; f.limb(q[0], q[1], 2.6, 2.4, 'cloth_pink'); f.limb(q[1], q[2], 2.4, 1.4, 'cloth_pink')
    box([(x - w, y - h), (x + w, y - h), (x + w - .6, y), (x - w + .6, y)], (-.15, .1), W_); [f.line((x - w + 1, y - h + a), (x + w - 1, y - h + a), W_[1]) for a in (3.6, 7)]
    if v < 2 and op > .05: [f.plate([(x - w + 1.6 + a * 3.2, y - h + .6), (x - w + 3 + a * 3.2, y - h - 2.4), (x - w + 4.4 + a * 3.2, y - h + .6)], 'marble', n=(0, -.1)) for a in range(6)]
    f.ball((x, ly - .4), w + .6, lid, W_, cut=lambda a, b: b < .6); [f.line((x - w + 1 + a, ly - a * .9), (x + w - 1 - a, ly - a * .9), W_[1]) for a in (3,)]
    if v < 2 and op > .05: [f.plate([(x - w + 1.8 + a * 3.8, ly - .4), (x - w + 3.4 + a * 3.8, ly + 2.8), (x - w + 5 + a * 3.8, ly - .4)], 'marble', n=(0, .1)) for a in range(5)]
    M = 'gold' if C == 'gold' else C
    f.limb((x - w - .2, ly), (x + w + .2, ly), 1, 1, M); f.limb((x - w + .4, y - h + .6), (x + w - .4, y - h + .6), .9, .9, M) if op <= .05 or v == 2 else None
    for s in (-1, 1): f.limb((x + s * 7.4, y - h + 1), (x + s * 7.2, y - .6), 1.2, 1.2, M); f.limb((x + s * 7.4, ly - .6), (x + s * 5, ly - lid * .8), 1.2, 1.1, M)
    v < 2 and (f.ball((x + o_, y - h + 2.6), 2.4, 2.6, M), f.px(x + o_ - .5, y - h + 2.4, 'ink:0'), f.px(x + o_ - .5, y - h + 3.4, 'ink:0'))
SET = {
    'dew_slime': slime(top=dewtop), 'mire_slime': slime(core=mudcore, top=sprout('leaf'), eye='petal_yellow'), 'magma_slime': slime(col='B', core=crust, eye='petal_yellow', top=lambda f, t, w, h, p, v, i, g: flame(f, (t[0], t[1] + 1), 4.4, math.sin(i * 1.4))),
    'spore_slime': slime(top=shroomtop, cap='B'), 'tar_slime': slime(col='coal_', core=tarstuff, eye='petal_yellow'), 'gloom_slime': slime(core=gloomcore, top=gloomtop, eye='ice'),
    'thorn_spider': idx(lambda f, p, v, s, i, K: spid(f, p, v, s, i, K, 'petal_yellow', 'C', True, thornback), 80), 'stalker_spider': idx(lambda f, p, v, s, i, K: spid(f, p, v, s, i, K, 'petal_yellow', 'C'), 80),
    'dune_scorpion': idx(scorp, 80), 'furnace_beetle': idx(bug('furnace'), 80), 'bone_beetle': idx(bug('bone')), 'tomb_scarab': idx(bug('scarab')), 'ore_crawler': idx(crawler, 80),
    'tide_crab': idx(crab('tide')), 'geode_crab': idx(crab('geode'), 80), 'stalag_crab': idx(crab('stalag'), 80), 'bog_toad': idx(toad('bog'), 80), 'rot_toad': idx(toad('rot'), 80), 'tusk_seal': idx(seal('tusk'), 80), 'shore_seal': idx(seal('shore'), 80), 'tunnel_worm': idx(worm, 80),
    'capling': idx(cap('cap')), 'glow_capling': idx(cap('glow')), 'elder_morel': idx(cap('morel'), 80), 'bark_stumpkin': idx(stump, 80), 'prickle_walker': idx(cactus, 80), 'tidepool_snail': idx(snail), 'mimic': idx(mimic),
}
def tar(K): B = {'stone': 'coal', 'basalt': 'bark_dark'}.get(K[1], K[1]); return slime(col=B, core=tarstuff, eye='petal_yellow')(K)
SET['tar_slime'] = tar
def mudeel(K):
    """1.21.0: the Brine Eel's body (art171_beasts.py eel) at three fifths of its size: it was a smear in the mud."""
    A = ['bark_dark:0', 'soil:2', 'soil:4', 'soil:6', 'soil:7'] if K[0] == 'soil' else K[0]; o = dict(col=A, belly=K[3], fin=K[1], spot=K[2], eye='petal_red' if K[0] == 'petal_white' else 'petal_yellow'); k = SCALE[0]; SCALE[0] = k * .6
    try: return frames_of(lambda p: eel(p, o), lambda b, s: eelf(o, b == 1, s))
    finally: SCALE[0] = k
SET['mud_eel'] = mudeel
if __name__ == '__main__': main(SET)
