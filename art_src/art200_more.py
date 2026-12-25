# 1.10.0: hares, the otter, lizards, the crocodile, tortoises, the drake, and the small folk on two legs, painted again (see art200_kit.py).
#   python3 art200_more.py [names]    install      ... view | looks [names]    /tmp/v.png
from art200_beasts import *

# ------------------------------------------------------------------ hares: a round haunch, a long foot, and they hop
def hare(ears='long', tipc=None, back=None):
    def side(p, K):
        A, B, C = K; f = figs(64); hop = {None: 0, 0: 2, 1: 5, 2: 3, 3: 0}[p['ph']]; st = {None: 0, 0: 2, 1: 3.4, 2: 1, 3: 0}[p['ph']] + p['hit'] * 4; x = 31 + p['dx'] * .7; y = G - 8 - hop + p['bob'] * .5 + p['up'] * 1.4; FA = far(A)
        f.limb((x - 4 - st, y + 4), (x + 1 - st * 1.7, G - 2.2 - hop * .7), 2.2, 1.6, FA); f.limb((x + 5, y + 2), (x + 6.4 + st, G - 2.2 - hop * .5), 1.7, 1.3, FA)
        f.ball((x - 11.4 - st * .4, y - .4), 3, 2.8, C)
        f.ball((x + 3.4, y), 6, 5.4, A); f.ball((x - 4 - st * .3, y - .6), 7.2, 6.9, A); fur(f, (x - 4, y), (x + 4, y), 6, 5, A, .9); f.limb((x - 3, y + 5), (x + 6, y + 3.4), 1.6, 1.6, B, edge=False, bias=.1)
        back and back(f, (x - 4, y - 6.4), p)
        f.ball((x - 5 - st * .4, y + 2), 4.6, 4.4, A, edge=False, bias=.07); f.limb((x - 6 - st * 1.2, y + 5), (x + .6 - st * 1.8, G - 2 - hop * .6), 2.4, 1.7, A); f.limb((x + 4.6, y + 3), (x + 5.4 + st * 1.2, G - 2 - hop * .3), 1.9, 1.5, A)
        hx, hy = x + 9 + p['hit'] * 2 - p['up'], y - 6.6 + p['up'] * 3 + p['hit'] * 2 + (2 if p['shut'] else 0); e = p['up'] * 14 + (30 if p['shut'] else 0) + hop * 5 + p['hit'] * 20
        def ear(b, a, c, n):
            t = pol(b, a, 11.5); m = pol(b, a, 6); q = 3.1 if ears == 'leaf' else 2.3; f.plate([pol(b, a - 90, 1.3), pol(m, a - 90, q), pol(t, a - 90, .8), pol(t, a, .8), pol(t, a + 90, .8), pol(m, a + 90, q), pol(b, a + 90, 1.3)], c, n=(-.15, -.1)); n and f.line(pol(b, a, 2), pol(b, a, 8.4), 'cloth_pink:2' if ears == 'long' else R5(c)[1]); tipc and f.ball(pol(b, a, 10.6), 1.6, 1.8, tipc, edge=False)
        ear((hx - .4, hy - 3), -82 - e, far(A), False); f.ball((hx, hy), 5.5, 5.1, A); f.ball((hx + 2.4, hy + 1.8), 3.2, 2.7, B, edge=False, bias=.06); ear((hx - 2.2, hy - 3), -102 - e, A, True); f.px(hx + 5.2, hy + .4, 'cloth_pink:1'); f.px(hx + 4.6, hy + 1, 'cloth_pink:1'); aeye(f, hx + 1.4, hy - 1.4, p, big=True); f.px(hx + 4, hy + 3, deep(B)[0])
        return f.done()
    def front(back_, s0, K):
        A, B, C = K; f = figs(64); x = 32; hop = 2.4 if s0 > 0 else 0; y = G - 8 - hop
        for s in (-1, 1): f.ball((x + s * 5, G - 2.4 - hop * .6), 3, 2, A); f.ball((x + s * 5.4, y + 2.6), 3.6, 4.4, A)
        f.ball((x, y), 7, 7, A); fur(f, (x, y), (x, y), 7, 7, A, .8); hy = y - 8 + YY(-1.6, 3.4)
        def ears_():
            for s in (-1, 1): b = (x + s * 2.4, hy - 3); a = -90 + s * (9 + hop * 3); t = pol(b, a, 11.5); m = pol(b, a, 6); q = 3 if ears == 'leaf' else 2.3; f.plate([pol(b, a - 90, 1.3), pol(m, a - 90, q), pol(t, a - 90, .8), pol(t, a + 90, .8), pol(m, a + 90, q), pol(b, a + 90, 1.3)], A, n=(0, -.1)); back_ or f.line(pol(b, a, 2), pol(b, a, 8), 'cloth_pink:2' if ears == 'long' else R5(A)[1]); tipc and f.ball(pol(b, a, 10.6), 1.6, 1.8, tipc, edge=False)
        if back_: ears_(); f.ball((x, hy), 5.8, 5.2, A); f.ball((x, y - .4), 7, 6.6, A); back and back(f, (x, y - 4), P()); f.ball((x, y + 3), 3.2, 3, C)
        else:
            f.ball((x, y + 1.6), 4, 4.6, B, edge=False); [f.limb((x + s * 2, y + 1), (x + s * 2.2, G - 3 - hop * .4), 1.5, 1.4, A) for s in (-1, 1)]; ears_(); f.ball((x, hy), 5.8, 5.2, A); f.ball((x, hy + 2.2), 3.2, 2.3, B, edge=False, bias=.06); f.px(x - .5, hy + 1, 'cloth_pink:1'); f.px(x - .5, hy + 2, deep(B)[0]); maw(f, x, hy + 2.6, 1.9); [aeye(f, x + s * 3 - .5, hy - 1) for s in (-1, 1)]
        return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))

# ------------------------------------------------------------------ long and low: lizards, newts, the otter, the crocodile
def low(**o):
    """A long body carried close to the ground on short bent legs, a tail behind that swings as it walks."""
    S = o.get('S', 64); B = o['b']; ln = o['ln']; tl = o['tl']; r = o['r']; sn = o['sn']; lg = o.get('lg', 4)
    def side(p, K):
        g = slots(o, K); f = figs(S); A = g('col', 'A'); x = 32 + o.get('cx', 0) + p['dx'] * .7; y = G - lg - B * .5 + p['bob'] * .5 + p['up'] * .8 - p['hit'] * 1.5; ra = (x - ln, y); rf = (x + ln, y - o.get('rise', .6) + p['up']); ph = LEGS[p['ph']] if p['ph'] is not None else ((1.4, 0), (-1, 0)); st = p['hit'] * 3
        def leg(at, q, c, hind):
            d = -1 if hind else 1; ft = (at[0] + d * 1.4 + q[0] * o.get('step', 1) + d * st, G - 2 - q[1] * .8); k = (at[0] + d * 3 + q[0] * .4, (at[1] + ft[1]) / 2 - .4); w = o.get('lw', 1.9); f.limb((at[0], at[1] + B * .3), k, w * 1.15, w, c); f.limb(k, ft, w, w * .8, c); f.ball((ft[0] + 1.2, ft[1] + .3), w * 1.2, w * .66, c, cut=lambda u, v: v < 1.3); [f.px(ft[0] + 2.6 + i, G - 1.6, R5(c)[3]) for i in (0,)]
        leg((ra[0] + 2, ra[1]), ph[1], far(A), True); leg((rf[0] - 1.6, rf[1]), ph[0], far(A), False)
        s = p['sw'] * 1.6; q = [(ra[0] - 1, ra[1])]; n = 6
        for i in range(1, n + 1): u = i / n; q.append((ra[0] - 1 - tl * u, ra[1] + (G - 3.4 - ra[1]) * min(1, u * 1.5) + math.sin(u * 4 + p['sw'] * 1.6) * 1.3 * u * o.get('wave', 1) - p['hit'] * u * 3 - o.get('tup', 0) * u * u))
        for i in range(n, 0, -1): f.limb(q[i - 1], q[i], B * .82 * (1 - (i - 1) / n * .84) + .3, B * .82 * (1 - i / n * .84) + .3, A, edge=i == n)
        f.limb(ra, rf, B * .96, B, A)
        o.get('belly') and f.limb((ra[0] - 1, ra[1] + B * .72), (rf[0] + 2, rf[1] + B * .7), B * .2, B * .3, g('belly', 'B'), edge=False, bias=.1); o.get('pat') and o['pat'](f, ra, rf, q, p, g, o); o.get('fur') and fur(f, ra, rf, B, B, A, .8)
        leg(ra, ph[0], A, True); leg((rf[0] + .4, rf[1]), ph[1], A, False)
        hx, hy = rf[0] + o.get('nx', 6) + p['hit'] * 3 - p['up'] * 1.6, rf[1] - o.get('ny', 2) + p['up'] * 2.4 + p['hit'] + (1.4 if p['shut'] else 0); f.limb((rf[0], rf[1] - .4), (hx - 1, hy + .4), B * .84, r * .84, A, edge=False); j = p['jaw'] * o.get('jw', 1.)
        o.get('neckf') and o['neckf'](f, rf, (hx, hy), p, g, o); s0 = o.get('s0', r * .7); s1 = o.get('s1', r * .5); M = g('muz', 'A')
        f.limb((hx, hy + r * .5 + j * .4), (hx + sn - .6, hy + r * .46 + j * 1.4), r * .56, s1 * .72, M, bias=-.1)
        if j > .5: f.plate([(hx + 1, hy + r * .2), (hx + sn + s1 * .4, hy + r * .2), (hx + sn - .4, hy + r * .5 + j * 1.2), (hx + 1, hy + r * .5 + j * .4)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:2'], edge=False); o.get('teeth', 1) and teeth(f, hx + sn * .35, hx + sn, hy + r * .38, o.get('teeth', 3))
        f.ball((hx, hy), r, r * .86, A); f.limb((hx + .8, hy + .2), (hx + sn, hy + r * .16), s0, s1, A); f.line((hx + 1, hy + r * .5), (hx + sn, hy + r * .42), deep(A)[0]) if j <= .5 else None; o.get('snag') and j <= .5 and [f.px(hx + sn * u, hy + r * .5 + 1, 'petal_white:3') for u in (.4, .62, .84)]
        f.px(hx + sn + s1 * .3, hy - .6, 'ink:0'); o.get('brow') and f.ball((hx + .6, hy - r * .74), 1.9, 1.6, A); aeye(f, hx + o.get('ex', 1), hy - o.get('ey', 1.2), p, o.get('iris')) if not o.get('blind') else f.line((hx + 1, hy - .6), (hx + 2.4, hy - .6), deep(A)[1]); o.get('over') and o['over'](f, ra, rf, (hx, hy), p, g, o); return f.done()
    def front(back, s0, K):
        g = slots(o, K); f = figs(S); A = g('col', 'A'); x = 32; y = G - lg - B * .4; w = o.get('lw', 1.9)
        for s in (-1, 1):
            for i, dy in enumerate((-1.4, 2)): lf = 1.6 if (s == s0) != (i == 1) else 0; sp_ = o.get('splay', 1.); k = (x + s * (B * (1 if sp_ == 1 else .5) + 2.2 * sp_), y - 1 + dy); ft = (x + s * (B * (1 if sp_ == 1 else .62) + 3 * sp_), G - 2.4 - lf - (1 - i) * 1.6); f.limb((x + s * B * .5, y + dy * .4), k, w * 1.1, w, A if i else far(A)); f.limb(k, ft, w, w * .8, A if i else far(A)); f.ball((ft[0] + s * .6, ft[1] + .4), w * 1.2, w * .7, A if i else far(A), cut=lambda u, v: v < 1.3)
        def tail(up):
            q = [(x, y - 1)]
            for i in range(1, 6): u = i / 5; q.append((x + math.sin(u * 3.4) * 5 * s0 * u, y - 1 + (-tl * .42 * u if up else (G - 4 - y) * u + 1.5 * u)))
            for i in range(5, 0, -1): f.limb(q[i - 1], q[i], B * .8 * (1 - (i - 1) / 5 * .84) + .3, B * .8 * (1 - i / 5 * .84) + .3, A)
        back or tail(True); hy = y - (3.4 if back else -.6) - o.get('ny', 2) * .7 + YY(-2.6, 2.6)
        if back: f.ball((x, hy), r * 1.06, r * .9, A)
        f.ball((x, y), B * 1.06, B, A); o.get('fur') and fur(f, (x, y), (x, y), B, B, A, .8); o.get('patf') and o['patf'](f, x, y, B, s0, g, back)
        if back: tail(False)
        else:
            f.ball((x, hy), r * 1.1, r * .92, A); f.ball((x, hy + r * .5), s1_(o, r) * 1.7, s1_(o, r) * 1.2, g('muz', 'A'), bias=.05); f.px(x - 1.4, hy + r * .4, 'ink:0'); f.px(x + .6, hy + r * .4, 'ink:0'); f.line((x - r * .5, hy + r * .84), (x + r * .5, hy + r * .84), deep(A)[0]); maw(f, x, hy + r * .66, r * .52); o.get('blind') or [aeye(f, x + s * r * .62 - .5, hy - r * .3, None, o.get('iris')) for s in (-1, 1)]; o.get('headf') and o['headf'](f, x, hy, r, s0, g)
        return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))
def s1_(o, r): return o.get('s1', r * .5)
def bands(c, n=5, l=3.4):
    def d(f, ra, rf, q, p, g, o): [f.limb((ra[0] - 1 + i * (rf[0] - ra[0] + 2) / (n - 1), ra[1] - o['b'] * .8), (ra[0] + i * (rf[0] - ra[0] + 2) / (n - 1) - .6, ra[1] - o['b'] * .8 + l), .9, .6, g(None, c), edge=False) for i in range(n)]; [f.ball((q[k][0], q[k][1] - o['b'] * .3), 1.2, 1.1, g(None, c), edge=False) for k in (1, 3)]
    return d
def ridge(c, h=4, n=6, kind='spire'):
    def d(f, ra, rf, q, p, g, o):
        for i in range(n):
            u = i / (n - 1); b = (rf[0] - 1 - (rf[0] - ra[0]) * u, rf[1] + (ra[1] - rf[1]) * u - o['b'] * .72); l = h * (1 - abs(u - .4) * .9) + p['up'] * 1.4
            if kind == 'spire': spire(f, b, -100 - 8 * u, l, 1.4, g(None, c))
            elif kind == 'flame': flame(f, (b[0], b[1] + 1), l * .6, p['sw'] + i)
            else: f.plate([(b[0] - 2, b[1] + 1.4), (b[0] - 1.6, b[1] - l), (b[0] + 2, b[1] + 1.2)], g(None, c), n=(-.1, -.2))
    return d
def ridgef(c, h=4, kind='spire'):
    def d(f, x, y, B, s0, g, back): kind == 'flame' and flame(f, (x, y - B), h * .7, s0) or (kind != 'flame' and [spire(f, (x + a, y - B * .7), -90 + a * 6, h * (1 - abs(a) * .1), 1.4, g(None, c)) for a in (-2.6, 2.6, 0)])
    return d
def scutes(f, ra, rf, q, p, g, o):
    for j, (dy, s) in enumerate(((-.86, 1), (-.52, .8))):
        for i in range(7): u = i / 6; b = (ra[0] - 2 + (rf[0] - ra[0] + 4) * u + j * 1.6, ra[1] + (rf[1] - ra[1]) * u + o['b'] * dy); f.plate([(b[0] - 1.8, b[1] + 1.2), (b[0] - .8, b[1] - 2.2 * s), (b[0] + 1.8, b[1] + 1.2)], g(None, 'A') if j else R5(g(None, 'A')), n=(-.1, -.3))
    for k in range(1, 5): f.plate([(q[k][0] - 1.6, q[k][1] - o['b'] * .5 * (1 - k * .16)), (q[k][0] - 1.4, q[k][1] - o['b'] * .5 * (1 - k * .16) - 3.2), (q[k][0] + 1.8, q[k][1] - o['b'] * .5 * (1 - k * .16))], g(None, 'A'), n=(-.1, -.3))

# ------------------------------------------------------------------ under a shell
def tort(**o):
    R_ = o['R']; H_ = o['H']; r = o['r']; S = o.get('S', 80); lg = o.get('lg', 6)
    def side(p, K):
        g = slots(o, K); f = figs(S); SH = g('shell', 'A'); SK = g('skin', 'B'); x = 30 + p['dx'] * .5 + o.get('cx', 0); y = G - lg - 1 + p['bob'] * .6 + p['up'] - p['hit']; ph = LEGS[p['ph']] if p['ph'] is not None else ((0, 0), (0, 0)); inn = 4 * p['shut']
        def leg(a, q, c): ft = (x + a + q[0] * .7 + p['hit'] * (2 if a > 0 else -2), G - 2.6 - q[1] * .7); f.limb((x + a * .86, y - 1), ft, o.get('lw', 3.4), o.get('lw', 3.4) * .86, c); f.ball((ft[0] + .4, ft[1] + .6), o.get('lw', 3.4) * 1.12, 1.9, c, cut=lambda u, v: v < 1.4); [f.px(ft[0] + i, G - 1.8, 'petal_white:2') for i in (1, 3)]
        leg(-R_ * .5, ph[1], far(SK)); leg(R_ * .66, ph[0], far(SK)); f.limb((x - R_ * .8, y - 2), (x - R_ - o.get('tl', 4), y + 1 + p['sw']), o.get('tw', 2.2), .8, SK)
        hx, hy = x + R_ + r * .5 + 2.4 + p['hit'] * 4 - p['up'] * 2 - inn, y - o.get('nh', 5) + p['up'] * 2 + p['hit'] + inn * .5; f.limb((x + R_ * .6, y - 3), (hx - 1, hy + 1), r * .86, r * .74, SK); j = p['jaw']
        f.limb((hx, hy + r * .5 + j * .5), (hx + r * .9, hy + r * .5 + j), r * .5, r * .32, SK, bias=-.1); j > .5 and f.plate([(hx + 1, hy + r * .3), (hx + r * 1.3, hy + r * .3), (hx + r, hy + r * .4 + j)], INK, edge=False); f.ball((hx, hy), r, r * .88, SK); f.limb((hx + 1, hy + .4), (hx + r * 1.1, hy + r * .2), r * .66, r * .4, SK, edge=False)
        if o.get('beak'): f.plate([(hx + r * .8, hy - r * .4), (hx + r * 1.7, hy + r * .1), (hx + r * 1.5, hy + r * .9), (hx + r * .8, hy + r * .44)], g('beak', 'straw'), n=(.1, -.1))
        aeye(f, hx + r * .3, hy - r * .34, p, o.get('iris')); f.line((hx + r * .4, hy + r * .5), (hx + r * 1.2, hy + r * .46), deep(SK)[0]) if j <= .5 else None
        def dome(X, Y): return (X / R_) ** 2 + (np.minimum(Y, 0) / H_) ** 2 <= 1
        f.ball((x, y), R_, H_, SH, cut=lambda u, v: v <= 1); o['plates'](f, x, y, R_, H_, g, p)
        f.limb((x - R_ + 1, y), (x + R_ - 1, y), 1.9, 1.9, g('rim', 'C')); leg(-R_ * .6, ph[0], SK); leg(R_ * .56, ph[1], SK); o.get('top') and o['top'](f, x, y - H_, g, p); return f.done()
    def front(back, s0, K):
        g = slots(o, K); f = figs(S); SH = g('shell', 'A'); SK = g('skin', 'B'); x = 32; y = G - lg - 1; w = R_ * .86; lw = o.get('lw', 3.4)
        for s in (-1, 1): lf = 1.8 if s == s0 else 0; f.limb((x + s * w * .66, y - 1), (x + s * w * .74, G - 2.6 - lf), lw, lw * .9, SK); f.ball((x + s * w * .76, G - 2 - lf), lw * 1.15, 2, SK, cut=lambda u, v: v < 1.4)
        f.ball((x, y), w, H_, SH, cut=lambda u, v: v <= 1); o['plates'](f, x, y, w, H_, g, None); o.get('top') and o['top'](f, x, y - H_, g, P()); f.limb((x - w + 1, y), (x + w - 1, y), 1.9, 1.9, g('rim', 'C'))
        if back: f.limb((x, y), (x + s0, y + 5), 2, .8, SK)
        else: hy = y - 1 + YY(-2.4, 3); f.ball((x, hy), r * 1.05, r, SK); [aeye(f, x + s * r * .5 - .5, hy - r * .3, None, o.get('iris')) for s in (-1, 1)]; f.line((x - 2, hy + r * .5), (x + 2, hy + r * .5), deep(SK)[0]); o.get('beak') and f.plate([(x - 2, hy), (x + 2, hy), (x, hy + r * .8)], g('beak', 'straw')); maw(f, x, hy + r * .5, r * .5)
        return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))
def scales(f, x, y, R_, H_, g, p):
    """The plates of a tortoise's shell: a row of big ones and a row of small below, each with a lit rise and a dark seam."""
    c = R5(g('shell', 'A'))
    for i, u in enumerate((-.52, 0, .52)): q = (x + R_ * u, y - H_ * (.62 - abs(u) * .24)); f.ball(q, R_ * .25, H_ * .25, [c[1], c[2], c[3], c[4], c[4]])
    for u in (-.78, -.27, .27, .78): f.ball((x + R_ * u, y - H_ * .24), R_ * .19, H_ * .17, [c[0], c[1], c[2], c[3], c[4]])
def rough(f, x, y, R_, H_, g, p):
    for j, v in enumerate((.3, .62)): [f.plate([(x + R_ * u - 2.6, y - H_ * (v - .08) * (1 - u * u * .5)), (x + R_ * u - .8, y - H_ * (v + .3) * (1 - u * u * .5)), (x + R_ * u + 2.8, y - H_ * (v - .08) * (1 - u * u * .5))], g('spk', 'B'), n=(-.1, -.3)) for u in ((-.7, -.25, .2, .64) if j == 0 else (-.45, 0, .42))]
def fungus(f, x, y, R_, H_, g, p):
    scales(f, x, y, R_, H_, g, p); [(f.ball((x + R_ * u, y - H_ * v * (1 - u * u * .4)), 4.6 * k, 2.4 * k, 'cloth_red', cut=lambda a, b: b < 1), f.limb((x + R_ * u - 3.4 * k, y - H_ * v * (1 - u * u * .4) + 1.6), (x + R_ * u + 3.4 * k, y - H_ * v * (1 - u * u * .4) + 1.6), .7, .7, g('shelfc', 'C'), edge=False)) for u, v, k in ((-.74, .4, .8), (.7, .44, .9), (-.1, .36, 1))]

# ------------------------------------------------------------------ small folk on their hind legs: squirrel, prairie pup
def rodent(**o):
    def side(p, K):
        g = slots(o, K); A = g('col', 'A'); B = g('bel', 'C'); f = figs(64); ph = p['ph']; hop = {None: 0, 0: 1, 1: 3, 2: 1, 3: 0}[ph]; x = 31 + p['dx'] * .6; y = G - 9 - hop + p['bob'] * .5 + p['up'] * 1.6; ln = p['hit'] * 3 - p['up'] * 1.4; st = 0 if ph is None else (2, 1, -1.4, 0)[ph]
        o['tail'](f, (x - 4, y + 3), p, g); f.limb((x - 1 - st, y + 4), (x + .6 - st, G - 2.4 - hop * .6), 2.2, 1.7, far(A)); f.limb((x + 3 + ln * .6, y - 3), (x + 7.4 + p['hit'] * 4, y - 2 - p['up'] * 4 + p['hit']), 1.5, 1.2, far(A))
        f.ball((x, y + 1), 5.8, 6.6, A); f.limb((x, y), (x + 1.6 + ln, y - 6), 4.8, 4, A, edge=False); fur(f, (x - 1, y), (x + 1, y - 2), 5, 5, A, .9); f.limb((x + 3, y + 3), (x + 4 + ln * .8, y - 4), 2.7, 2, B, edge=False)
        f.ball((x - .6, y + 4), 3.8, 3.5, A, edge=False, bias=.06); f.limb((x + .4 + st, y + 5), (x + 2.4 + st, G - 2.2 - hop * .4), 2.2, 1.6, A); f.ball((x + 3.4 + st, G - 1.9 - hop * .4), 2.6, 1.3, A, cut=lambda u, v: v < 1.2)
        h = (x + 6.6 + p['hit'] * 4 + ln, y - 2.4 - p['up'] * 5 + p['hit']); o.get('hold') and not p['hit'] and o['hold'](f, h, g); f.limb((x + 2 + ln * .7, y - 4), h, 1.7, 1.2, A)
        hx, hy = x + 3.4 + ln * 1.3, y - 10.6 + p['up'] * 2 + p['hit'] * 1.6; e = o.get('ear', 'round')
        if e == 'tuft': f.plate([(hx - 1, hy - 3), (hx - .4 - p['up'], hy - 9), (hx + 2.4, hy - 3.4)], far(A)); 
        f.ball((hx, hy), 5, 4.7, A); f.limb((hx + 1, hy + .8), (hx + 4.4, hy + 1.4), 2.9, 1.8, A, edge=False); f.ball((hx + 2.6, hy + 2.2), 2.6, 1.8, B, edge=False, bias=.05); f.px(hx + 6, hy + .6, 'ink:0'); f.px(hx + 5.4, hy + .2, 'ink:0'); p['jaw'] <= .5 and f.px(hx + 4.4, hy + 3.4, 'petal_white:4')
        if p['jaw'] > .5: f.ball((hx + 3.6, hy + 3.4), 1.6, .8 + p['jaw'] * .3, INK, edge=False); f.px(hx + 4.4, hy + 2.8, 'petal_white:4')
        if e == 'tuft': f.plate([(hx - 3.4, hy - 2.4), (hx - 3.2 - p['up'], hy - 9), (hx + .2, hy - 3.6)], A, n=(-.1, -.2))
        else: f.ball((hx - 2, hy - 4), 1.9, 1.8, A); f.px(hx - 2, hy - 4, deep(A)[1])
        aeye(f, hx + 1.2, hy - 1, p, big=True); return f.done()
    def front(back, s0, K):
        g = slots(o, K); A = g('col', 'A'); B = g('bel', 'C'); f = figs(64); x = 32; y = G - 9; e = o.get('ear', 'round')
        back or o['tailf'](f, x, y, s0, g, False)
        for s in (-1, 1): lf = 1.8 if s == s0 else 0; f.ball((x + s * 3.8, G - 2.2 - lf), 2.6, 1.6, A); f.ball((x + s * 3.8, y + 4 - lf * .5), 3, 3.4, A)
        f.ball((x, y + 1), 6, 6.6, A); f.limb((x, y), (x, y - 5), 5, 4.2, A, edge=False); fur(f, (x, y), (x, y), 5, 5, A, .7); back or f.limb((x, y + 3), (x, y - 4), 3.6, 2.6, B, edge=False); hy = y - 10.4 + YY(-1.4, 2.6)
        for s in (-1, 1): f.limb((x + s * 4, y - 3), (x + s * (2.4 if not back else 5), y + .4) if not ACT[0] else ((x + s * 7.4, y - 9) if ACT[0] == 'up' else (x + s * 2.6, y + 4)), 1.6, 1.3, A)
        for s in (-1, 1): f.plate([(x + s * 1, hy - 3), (x + s * 4.4, hy - 9), (x + s * 4.6, hy - 1.6)], A) if e == 'tuft' else f.ball((x + s * 3.8, hy - 3.4), 1.9, 1.8, A)
        f.ball((x, hy), 5.4, 4.8, A)
        if not back: o.get('hold') and o['hold'](f, (x, y + .4), g); f.ball((x, hy + 2), 3, 2, B, edge=False, bias=.05); f.px(x - .5, hy + .8, 'ink:0'); f.px(x - .5, hy + 3, 'petal_white:4'); maw(f, x, hy + 2.4, 1.8); [aeye(f, x + s * 2.8 - .5, hy - 1.2) for s in (-1, 1)]
        else:
            o['tailf'](f, x, y, s0, g, True)
        return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))
def plume(f, b, p, g):
    s = p['sw'] - p['hit'] * 2; q = [b, (b[0] - 5, b[1] - 3), (b[0] - 7.4 - s * .5, b[1] - 9), (b[0] - 6 - s, b[1] - 15), (b[0] - 1.6 - s, b[1] - 18), (b[0] + 1 - s, b[1] - 15.6)]; w = (2.2, 3.6, 4.4, 4.4, 3.2, 1.4)
    for i in range(5): f.limb(q[i], q[i + 1], w[i], w[i + 1], g(None, 'B'), edge=i == 0)
    for i in range(1, 5): f.line((q[i][0] - 2, q[i][1] + 1), (q[i][0] - 1.6, q[i][1] - 2), R5(g(None, 'B'))[4]); f.line((q[i][0] + 1.4, q[i][1] + 2), (q[i][0] + 2, q[i][1] - 1), R5(g(None, 'B'))[1])
def plumef(f, x, y, s0, g, back):
    if back:      # 1.17.0: the brush hanging over its back, pale down the middle, its tip curled over (it was one flat red shape)
        B = g(None, 'B'); d = s0 * .8; f.limb((x + d, y + 4), (x + d, y - 4), 3.4, 5.4, B); f.limb((x + d, y - 4), (x + d * 1.4, y - 9), 5.4, 4.6, B, edge=False); f.limb((x + d * 1.4, y - 9), (x + d + 3.4, y - 11.4), 3.6, 2, B)
        f.limb((x + d, y + 2.4), (x + d, y - 8), .9, 1.7, light(B), edge=False); [f.line((x + d + s * 3.4, y - 6 + a * 3), (x + d + s * 1.8, y - 4.4 + a * 3), deep(B)[1]) for s in (-1, 1) for a in range(3)]; return
    [f.limb((x + s0 * a, y + b), (x + s0 * c, y + d), e, h, g(None, 'B'), edge=i == 0) for i, (a, b, c, d, e, h) in enumerate(((0, 4, 2, -3, 2.4, 4.6), (2, -3, 2.6, -10, 4.6, 4.8), (2.6, -10, 5, -15, 4.6, 2)))]
def nut(f, h, g): f.ball((h[0] + 1.2, h[1] + .6), 2.4, 2.7, 'wood_light'); f.ball((h[0] + 1.2, h[1] - 1), 2.6, 1.5, 'bark_dark')

# ------------------------------------------------------------------ on two legs with a tail held out: raptors
def raptor(**o):
    def side(p, K):
        g = slots(o, K); A = g('col', 'A'); f = figs(80); ph = p['ph']; x = 30 + p['dx'] * .8; y = G - 15 + (0 if ph is None else (0, -1, 0, -1)[ph]) + p['up'] * 2 + p['bob'] * .4; ln = p['hit'] * 3; st = {None: ((2, 0), (-2, 0)), 0: ((6, 0), (-6, 1)), 1: ((1, 0), (0, 4)), 2: ((-6, 1), (6, 0)), 3: ((0, 4), (1, 0))}[ph]
        def leg(q, c): hp = (x - 1, y + 1); ft = (x + .5 + q[0] + (p['hit'] * 2 if q[0] > 0 else -p['hit'] * 3), G - 2 - q[1]); k = (hp[0] + 3 + q[0] * .36, hp[1] + 5); a = (ft[0] - 3.4, ft[1] - 5.4); f.limb(hp, k, 4, 2.7, c, bias=.03); f.limb(k, a, 2.4, 1.5, c); f.limb(a, (ft[0] - .4, ft[1] - .6), 1.4, 1.3, c); f.limb((ft[0] - .6, ft[1]), (ft[0] + 3.4, ft[1] + .4), 1.3, .7, c); f.line((ft[0] + 1, ft[1] - 2.4), (ft[0] + 2.2, ft[1] - 1), 'petal_white:3', False)
        leg(st[1], far(A)); s = p['sw'] * 1.4; q = [(x - 4, y - 1), (x - 11, y - 1.4 + s * .4), (x - 18, y - 2 + s - p['hit'] * 2), (x - 25, y - 3.4 + s * 1.6 - p['hit'] * 3)]; [f.limb(q[i], q[i + 1], (4.4, 3, 1.9)[i], (3, 1.9, .7)[i], A, edge=i == 0) for i in (2, 1, 0)]
        ch = (x + 6 + ln, y - 2 + p['up'] - ln * .3); f.limb((ch[0] + 1, ch[1] + 1), (ch[0] + 6 + p['hit'] * 3, ch[1] + 4 - p['up'] * 3), 1.3, 1, far(A)); f.limb((x - 1, y), ch, 5.8, 5, A); f.limb((x + 1, y + 4), (ch[0] + 2, ch[1] + 3), 1.8, 1.9, g('bel', 'C'), edge=False, bias=.1); o.get('pat') and o['pat'](f, (x - 1, y), ch, q, p, g)
        hx, hy = ch[0] + 5 + p['hit'] * 4 - p['up'] * 2, ch[1] - 10 + p['up'] * 5 + p['hit'] * 4 + (2 if p['shut'] else 0); f.limb(ch, (hx - 1, hy + 1), 3.9, 2.9, A, edge=False); o.get('nape') and o['nape'](f, ch, (hx, hy), p, g)
        leg(st[0], A); f.limb((ch[0] + 1, ch[1] + 2), (ch[0] + 4, ch[1] + 5), 1.7, 1.3, A); f.limb((ch[0] + 4, ch[1] + 5), (ch[0] + 7.4 + p['hit'] * 3, ch[1] + 4 - p['up'] * 4), 1.2, .9, A); [f.line((ch[0] + 7.4 + p['hit'] * 3, ch[1] + 4 - p['up'] * 4 + i), (ch[0] + 9.4 + p['hit'] * 3, ch[1] + 5 - p['up'] * 4 + i), 'petal_white:3', False) for i in (0, 2)]
        hc = g('skull', 'A'); j = p['jaw']; f.limb((hx, hy + 2.4 + j * .4), (hx + 7, hy + 2.6 + j * 1.3), 2, 1.1, hc, bias=-.1); j > .5 and (f.plate([(hx + 1, hy + 1), (hx + 8.6, hy + 1), (hx + 7, hy + 2 + j * 1.2)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:2'], edge=False), teeth(f, hx + 3, hx + 8, hy + 1.8, 4)); f.ball((hx, hy), 4.2, 3.7, hc); f.limb((hx + 1, hy), (hx + 7.8, hy + .7), 2.9, 1.5, hc); f.px(hx + 8.4, hy - .4, 'ink:0'); j <= .5 and f.line((hx + 2, hy + 2), (hx + 8, hy + 2), deep(hc)[0])
        if o.get('skull'): f.ball((hx + 1.4, hy - .6), 1.7, 1.7, INK, edge=False); f.px(hx + 1.4, hy - .8, R5(o.get('iris', 'fire'))[4])
        else: aeye(f, hx + 1.2, hy - 1.4, p, o.get('iris', 'petal_yellow'))
        o.get('crest') and o['crest'](f, (hx, hy), p, g); return f.done()
    def front(back, s0, K):
        g = slots(o, K); A = g('col', 'A'); f = figs(80); x = 32; y = G - 15
        for s in (-1, 1): lf = 3 if s == s0 else 0; f.limb((x + s * 3, y + 2), (x + s * 4.6, y + 8 - lf), 3.6, 2.2, A); f.limb((x + s * 4.6, y + 8 - lf), (x + s * 4, G - 2.4 - lf), 1.8, 1.3, A); f.ball((x + s * 4.2, G - 1.8 - lf), 2.8, 1.4, A, cut=lambda u, v: v < 1.2)
        f.ball((x, y), 6.4, 6.8, A); hy = y - 10 + YY(-2.4, 4.6)
        if back: f.limb((x, y - 3), (x, hy), 3.8, 3, A); f.ball((x, hy), 4.3, 3.9, g('skull', 'A')); o.get('crest') and o['crest'](f, (x - 1, hy), P(), g); q = [(x, y), (x + s0 * 2, y + 6), (x + s0 * 4, y + 11)]; [f.limb(q[i], q[i + 1], (4.2, 2.8)[i], (2.8, 1)[i], A) for i in (0, 1)]
        else: f.ball((x, y + 1), 3.8, 5, g('bel', 'C'), edge=False); [f.limb((x + s * 5, y - 2), (x + s * 5.4, y + 3), 1.6, 1, A) for s in (-1, 1)]; f.limb((x, y - 3), (x, hy), 3.8, 3, A); o.get('crest') and o['crest'](f, (x - 1, hy), P(), g); f.ball((x, hy), 4.3, 3.9, g('skull', 'A')); f.ball((x, hy + 2), 2.8, 2.6, g('skull', 'A'), bias=.05); [aeye(f, x + s * 2.6 - .5, hy - 1.4, None, o.get('iris', 'petal_yellow')) for s in (-1, 1)]; f.line((x - 2, hy + 3.4), (x + 2, hy + 3.4), 'ink:0'); maw(f, x, hy + 2.8, 2.4)
        return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))

# ------------------------------------------------------------------ the imp and the gargoyle: hunched, winged, horned
def imp(**o):
    z = o.get('z', 1.)
    def wing(f, sh, a, W_, c, s=1):
        t = pol(sh, a, 11 * z); e = pol(sh, a + 34 * s, 11 * z); m = pol(sh, a + 70 * s, 9 * z); f.plate([sh, t, pol(sh, a + 17 * s, 7.6 * z), e, pol(sh, a + 52 * s, 6.6 * z), m], W_, n=(-.2, -.1)); f.limb(sh, t, 1.2 * z, .7, c); f.line(sh, e, R5(c)[1]); f.line(sh, m, R5(c)[1])
    def side(p, K):
        g = slots(o, K); A = g('col', 'A'); W_ = g('wing', 'B'); f = figs(o.get('S', 64)); ph = p['ph']; x = 31 + p['dx'] * .7; y = G - 7 * z + (0 if ph is None else (0, -1, 0, -1)[ph]) + p['up'] * 1.6; st = 0 if ph is None else (3, 0, -3, 0)[ph]; lf = 0 if ph is None else (0, 2, 0, 2)[ph]; fl = -118 - p['up'] * 26 + p['hit'] * 40 + p['sw'] * 8; ch = (x + 1.6 * z + p['hit'] * 2.4, y - 7 * z)
        wing(f, (ch[0] - 1.6, ch[1] - .6), fl + 22, deep(W_), far(A), -1); s = p['sw'] * 1.4; q = [(x - 3 * z, y), (x - 8 * z, y + 2 + s), (x - 11 * z, y - 3 * z + s * 1.4)]; [f.limb(q[i], q[i + 1], 1.7 * z - i * .5, 1.3 * z - i * .5, A) for i in (0, 1)]; o['tip'](f, q[2], p, g)
        def leg(d, l, c): k = (x + 2.6 * z + d * .5, y + 3 * z); ft = (x + .4 * z + d, G - 2 - l); f.limb((x - .6, y + .4), k, 2.7 * z, 2 * z, c); f.limb(k, ft, 1.8 * z, 1.5 * z, c); f.ball((ft[0] + 1.2 * z, ft[1] + .2), 2.4 * z, 1.4, c, cut=lambda u, v: v < 1.2)
        leg(-st, 2 - lf if ph is not None else 0, far(A)); h2 = (ch[0] + 6 * z + p['hit'] * 4, ch[1] + 5 * z - p['up'] * 8 * z); f.limb((ch[0], ch[1] + 1), h2, 1.7 * z, 1.4 * z, far(A))
        f.limb((x, y), ch, 4 * z, 4.6 * z, A); f.limb((x + 1.6 * z, y), (ch[0] + 2 * z, ch[1] + 1), 2.2 * z, 2.6 * z, g('bel', 'C'), edge=False); leg(st, lf, A); hx, hy = ch[0] + 3.6 * z + p['hit'] * 2.4, ch[1] - 6 * z + p['up'] * 1.6 + p['hit'] * 2 + (2 if p['shut'] else 0)
        h = (ch[0] + 5 * z + p['hit'] * 7, ch[1] + 6 * z - p['up'] * 11 * z - p['hit'] * 2); e = ((ch[0] + h[0]) / 2 - 1.6 * z, (ch[1] + h[1]) / 2 + 1.4 * z); f.limb(ch, e, 2 * z, 1.7 * z, A); f.limb(e, h, 1.7 * z, 1.4 * z, A); [f.line(h, (h[0] + 2.4 * z, h[1] + i), R5(g('claw', 'C'))[3], False) for i in (-1, 1)]
        wing(f, (ch[0] - 2 * z, ch[1] - .4), fl, W_, A, -1); o['head'](f, (hx, hy), p, 0, g, z); return f.done()
    def front(back, s0, K):
        g = slots(o, K); A = g('col', 'A'); W_ = g('wing', 'B'); f = figs(o.get('S', 64)); x = 32; y = G - 7 * z; ch = (x, y - 7 * z)
        back or [wing(f, (x + s * 2, ch[1]), -90 + s * (48 + s0 * 8), W_, A, s) for s in (-1, 1)]
        for s in (-1, 1): lf = 2 if s == s0 else 0; f.limb((x + s * 2.4 * z, y + 1), (x + s * 3.4 * z, G - 2.4 - lf), 2.4 * z, 1.7 * z, A); f.ball((x + s * 3.6 * z, G - 2 - lf), 2.6 * z, 1.5, A, cut=lambda u, v: v < 1.2); f.limb((x + s * 4.4 * z, ch[1] + 1), {None: (x + s * 6.4 * z, ch[1] + 7 * z), 'up': (x + s * 9 * z, ch[1] - 8 * z), 'hit': (x + s * 7.4 * z, ch[1] + 5 * z)}[ACT[0]], 1.9 * z, 1.4 * z, A)
        f.limb((x, y), ch, 4.2 * z, 5 * z, A); back or f.limb((x, y), (x, ch[1] + 1), 2.6 * z, 3 * z, g('bel', 'C'), edge=False); 
        if back: [wing(f, (x + s * 1.6, ch[1]), -90 + s * (48 + s0 * 8), W_, A, s) for s in (-1, 1)]; f.limb((x, y), (x + s0 * 3, y + 5 * z), 1.7 * z, 1 * z, A); o['tip'](f, (x + s0 * 3, y + 5 * z), P(), g)
        o['head'](f, (x, ch[1] - 6 * z + YY(-1.4, 2.4)), PA(), 2 if back else 1, g, z); return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))
def imphead(f, h, p, v, g, z):
    x, y = h; A = g('col', 'A'); H = g('hrn', 'C')
    if v == 0:
        f.limb((x + 1.4, y - 3), (x + 3.4, y - 7.4), 1.3, .5, deep(H)); f.ball((x, y), 5.4, 5, A); f.limb((x + 2, y + 1), (x + 5, y + 1.8), 3, 2, A, edge=False); f.plate([(x - 2, y - .6), (x - 7.4 - p['up'], y - 3.4), (x - 2.6, y + 2.4)], A, n=(-.2, -.1)); f.limb((x - 1, y - 3.6), (x - 1.4, y - 6), 1.7, 1.3, H); f.limb((x - 1.4, y - 6), (x + .4, y - 9), 1.3, .5, H); aeye(f, x + 2, y - 1.4, p, 'petal_yellow', True); j = p['jaw']; f.line((x + 2, y + 2.8), (x + 6, y + 2.4), 'ink:0'); j > .5 and f.plate([(x + 1.6, y + 2), (x + 6.4, y + 1.8), (x + 5, y + 3 + j), (x + 2.4, y + 3 + j * .6)], INK, edge=False); f.px(x + 3, y + 3, 'petal_white:4'); f.px(x + 5, y + 2.8, 'petal_white:4')
    else:
        for s in (-1, 1): f.plate([(x + s * 3.4, y - 2), (x + s * 9.4, y - 4.4), (x + s * 4.4, y + 2)], A, n=(0, -.1)); f.limb((x + s * 2.6, y - 3.4), (x + s * 4, y - 6), 1.7, 1.3, H); f.limb((x + s * 4, y - 6), (x + s * 3, y - 9), 1.3, .5, H)
        f.ball((x, y), 5.7, 5, A)
        if v == 1: [aeye(f, x + s * 2.6 - .5, y - 1.2, None, 'petal_yellow') for s in (-1, 1)]; f.line((x - 3, y + 2.6), (x + 3, y + 2.6), 'ink:0'); f.px(x - 2, y + 3, 'petal_white:4'); f.px(x + 1.4, y + 3, 'petal_white:4')
def garghead(f, h, p, v, g, z):
    x, y = h; A = g('col', 'A')
    if v == 0:
        f.limb((x + 1, y - 3), (x - 3, y - 8), 1.7, .6, deep(A)); f.ball((x, y), 5, 4.6, A); j = p['jaw']; f.limb((x + 1, y + 3 + j * .4), (x + 6, y + 3.4 + j), 1.9, 1.3, A, bias=-.1); j > .5 and (f.plate([(x + 1, y + 2), (x + 7.4, y + 2), (x + 6, y + 3 + j)], INK, edge=False), teeth(f, x + 3, x + 7, y + 2.4, 3)); f.limb((x + 1, y + .4), (x + 6.4, y + 1), 3.2, 2, A); f.px(x + 8, y - .4, 'ink:0'); f.plate([(x - 1, y - 1.4), (x - 6, y - 3.4 - p['up']), (x - 2.4, y + 1.8)], A, n=(-.2, -.1)); f.limb((x - 1, y - 3.4), (x - 4.4, y - 6), 2, 1.5, A); f.limb((x - 4.4, y - 6), (x - 5, y - 10), 1.5, .6, A); f.line((x + .6, y - 2), (x + 3.4, y - 1.4), deep(A)[0]); p['shut'] or (f.px(x + 2, y - .8, 'magic_teal:4'), f.px(x + 3, y - .8, 'magic_teal:3')); j <= .5 and (f.line((x + 2, y + 2.6), (x + 7, y + 2.6), 'ink:0'), f.px(x + 5.4, y + 1.6, 'petal_white:3'))
    else:
        for s in (-1, 1): f.plate([(x + s * 3, y - 1.4), (x + s * 8, y - 4), (x + s * 4, y + 2)], A); f.limb((x + s * 2.8, y - 3.2), (x + s * 5.6, y - 6), 2, 1.5, A); f.limb((x + s * 5.6, y - 6), (x + s * 5.8, y - 10), 1.5, .6, A)
        f.ball((x, y), 5.2, 4.6, A)
        if v == 1: f.ball((x, y + 1.8), 3.2, 2.7, A, bias=.05); [(f.px(x + s * 2.6 - .5, y - .8, 'magic_teal:4'), f.line((x + s * 1.4, y - 1.6), (x + s * 3.6, y - 2.4), deep(A)[0])) for s in (-1, 1)]; f.line((x - 2, y + 3.4), (x + 2, y + 3.4), 'ink:0'); f.px(x - 2, y + 3, 'petal_white:3'); f.px(x + 1.4, y + 3, 'petal_white:3')
# ------------------------------------------------------------------ the drake
def drakewing(f, m, rf, p, g, far_):
    a = -128 - p['up'] * 22 + p['hit'] * 46 + p['sw'] * 6 + (16 if far_ else 0); b = (rf[0] - 3 + (3 if far_ else 0), rf[1] - 5); W_ = deep(g(None, 'B')) if far_ else R5(g(None, 'B')); c = far(g(None, 'A')) if far_ else R5(g(None, 'A')); e = pol(b, a + 14, 15); q = [pol(e, a - 34, 19), pol(e, a - 66, 18), pol(e, a - 98, 16)]
    f.plate([b, e, q[0], pol(e, a - 50, 13), q[1], pol(e, a - 82, 12), q[2], (b[0] - 8, b[1] + 1)], W_, n=(-.2, -.2)); f.limb(b, e, 2, 1.5, c); [f.limb(e, t, 1.2, .5, c) for t in q]
def drakewingf(f, x, y, s0, g, back):
    for s in (-1, 1): b = (x + s * 3, y - 5); e = (x + s * 11, y - 12 - s0); q = [(x + s * 24, y - 8 + s0 * 2), (x + s * 20, y + 1 + s0), (x + s * 13, y + 5)]; f.plate([b, e, q[0], (x + s * 19, y - 3), q[1], (x + s * 13.4, y - .6), q[2], (x + s * 4, y + 3)], g(None, 'B'), n=(0, -.2)); f.limb(b, e, 2, 1.5, g(None, 'A')); [f.limb(e, t, 1.2, .5, g(None, 'A')) for t in q]
def draketail(f, ra, o, p, A):
    s = p['sw'] * 1.6; q = [(ra[0] - 5, ra[1] - 1), (ra[0] - 12, ra[1] + 3 + s * .5), (ra[0] - 19, ra[1] + 5 + s - p['hit'] * 2), (ra[0] - 26, ra[1] + 2 + s * 1.5 - p['hit'] * 3)]; return q
SET = {
    'meadow_hopper': hare(), 'snow_hare': hare(tipc='coal'), 'leaf_hare': hare('leaf', None, lambda f, q, p: leafy(f, (q[0], q[1] + 1), 'leaf_autumn', .8, 5)),
    'surf_otter': low(splay=.3, b=5.2, ln=7.2, tl=13, r=5, sn=3.6, lg=6.4, ny=4.4, nx=6, s1=2.6, belly='C', muz='C', fur=1, rise=1.6, teeth=0, tup=1),
    'sand_skink': low(b=3.5, ln=7, tl=17, r=3.6, sn=4.4, lg=5.2, lw=1.7, ny=1, belly='fur_cream', pat=bands('C', 5, 4)),
    'ember_salamander': low(b=4.1, ln=7, tl=15, r=4.8, sn=4, lg=5.6, ny=1.6, s1=2.6, belly='C', pat=ridge('C', 6, 5, 'flame'), patf=ridgef('C', 7, 'flame'), iris='petal_yellow', teeth=0),
    'shard_lizard': low(b=4.0, ln=7, tl=15, r=4.3, sn=5, lg=5.8, ny=1.8, belly='C', pat=ridge('B', 7.5, 5), patf=ridgef('B', 8), iris='magic_teal', over=lambda f, ra, rf, h, p, g, o: spire(f, (h[0] - 1, h[1] - 3), -120, 4.4, 1.2, g(None, 'B'))),
    'clay_lizard': low(b=4.2, ln=7.4, tl=16, r=4.6, sn=5.4, lg=6, ny=2, belly='C', pat=bands('B', 5, 4), iris='petal_yellow', brow=1, over=lambda f, ra, rf, h, p, g, o: [f.plate([(h[0] - 3 - i * 2.4, h[1] - 1 + i), (h[0] - 5.4 - i * 2.4, h[1] - 5 + i), (h[0] - 1 - i * 2.2, h[1] - 3 + i)], g(None, 'B'), n=(-.2, -.2)) for i in range(3)]),
    'blind_newt': low(b=3.7, ln=7, tl=14, r=4.8, sn=3.2, lg=4.8, ny=1.2, s1=3, blind=1, teeth=0, belly='A', over=lambda f, ra, rf, h, p, g, o: [f.limb((h[0] - 2.4, h[1] - 1.4 + i), (h[0] - 6.4 - (i == 1) * 1.4, h[1] - 7 + i * 3 + p['sw'] * .6), 1.3, .8, g(None, 'C')) for i in range(3)], headf=lambda f, x, y, r, s0, g: [f.limb((x + s * r, y - 1 + i), (x + s * (r + 4), y - 4 + i * 3), 1.2, .7, g(None, 'C')) for s in (-1, 1) for i in range(2)]),
    'fen_croc': low(S=96, cx=2, b=6.8, ln=12, tl=24, r=5.8, sn=15, s0=4, s1=2.4, lg=7.2, ny=.4, nx=7, lw=2.9, belly='B', muz='B', pat=scutes, brow=1, iris='petal_yellow', teeth=6, snag=1, jw=1.3, ex=.8, ey=2.6),
    'dome_tortoise': tort(R=17, H=17, r=5, shell='A', skin='B', rim='C', plates=scales, nh=5.6, lw=3.7, top=lambda f, x, y, g, p: ([f.ball((x + a, y + 2.4 + abs(a) * .24), 4, 2.2, 'leaf') for a in (-5, 0, 5)], f.ball((x + 1, y - 1.4), 2.2, 2, 'petal_red'))),
    'shelf_tortoise': tort(R=16, H=13.4, r=5.2, shell='A', skin='A', rim='C', shelfc='C', plates=fungus, nh=5, lw=3.6, top=lambda f, x, y, g, p: [f.ball((x + a, y + 2 + abs(a) * .2), 4.2, 2.4, g(None, 'B')) for a in (-8, -3, 3, 8)]),
    'marsh_snapper': tort(S=80, R=14, H=9.4, r=6, shell='B', skin='A', rim='C', spk='B', plates=rough, nh=2, lg=5, lw=3.4, tl=9, tw=2.8, beak='straw', iris='petal_yellow', cx=-1),
    'acorn_squirrel': rodent(tail=plume, tailf=plumef, ear='tuft', hold=nut),
    'prairie_pup': rodent(tail=lambda f, b, p, g: (f.limb(b, (b[0] - 6, b[1] + 1 + p['sw']), 1.7, 1.5, g(None, 'A')), f.ball((b[0] - 6.4, b[1] + 1 + p['sw']), 1.7, 1.5, 'bark_dark', edge=False)), tailf=lambda f, x, y, s0, g, b: b and (f.limb((x, y + 3), (x + s0 * 2, y + 7), 1.6, 1.4, g(None, 'A')))),
    'fern_raptor': raptor(bel='fur_cream', pat=lambda f, a, c, q, p, g: [f.limb((a[0] - 3 + i * 3.4, a[1] - 5.6 + (c[1] - a[1]) * i / 4), (a[0] - 4 + i * 3.4, a[1] - 2.4), .9, .5, 'leaf_dark', edge=False) for i in range(4)], nape=lambda f, c, h, p, g: [f.plate([(h[0] - 1 - i * 1.4, h[1] + i * 2.6), (h[0] - 8 - p['up'] * 2 + i, h[1] - 4 + i * 3.4 + p['sw']), (h[0] - 2 - i * 1.4, h[1] + 2.6 + i * 2.6)], 'leaf', n=(-.2, -.1)) for i in range(3)], crest=lambda f, h, p, g: [f.plate([(h[0] - 1, h[1] - 2.4), (h[0] - 7 + i * 2.6 - p['up'], h[1] - 7 - i), (h[0] + 1.6, h[1] - 3)], 'leaf', n=(-.1, -.3)) for i in range(3)]),
    'rib_stalker': raptor(col='A', bel='A', skull='B', iris='fire', pat=lambda f, a, c, q, p, g: ([f.limb((a[0] + 1 + i * 2.8, a[1] - 4.4 - i * .5), (a[0] + 2.6 + i * 2.8, a[1] + 2.6 - i * .5), 1.0, .8, 'marble') for i in range(4)], [f.ball((q[k][0], q[k][1] - 2.4 + k * .4), 1.6, 1.4, 'marble') for k in (0, 1, 2)]), crest=lambda f, h, p, g: f.limb((h[0] - 2, h[1] - 2.4), (h[0] - 6, h[1] - 5), 1.4, .6, g(None, 'B'))),
    'cinder_imp': imp(head=imphead, tip=lambda f, q, p, g: flame(f, (q[0], q[1] - 1), 4, p['sw']), wing='B', hrn='C'),
    'gargoyle': imp(z=1.35, S=80, head=garghead, wing='B', bel='A', claw='A', tip=lambda f, q, p, g: f.plate([(q[0] - 3, q[1] + 1), (q[0], q[1] - 5), (q[0] + 3, q[1] + 1)], g(None, 'A'))),
    'ember_drake': beast(S=112, cx=4, L=14, ln=10, hb=7.8, cb=9, neck=(10, 11), r=5.8, sn=10, s0=3.8, s1=2.4, droop=1.8, ear='point', el=4, th=1.36, tail='none', hump=2, iris='petal_yellow', muz='A', cheek=0, belly='sandstone', fur=.5, horn='ibex', hrn='sandstone', wing=drakewing, wingf=drakewingf, nt=.7,
        coat=lambda f, ra, rf, p, g, o: [f.limb(q, r_, w0, w1, g(None, 'A'), edge=i == 2) for t in [draketail(f, ra, o, p, None)] for i, (q, r_, w0, w1) in enumerate(((t[2], t[3], 2, .8), (t[1], t[2], 3.4, 2), (t[0], t[1], 5, 3.4)))] + [f.plate([(ra[0] + a - 2, ra[1] - 7), (ra[0] + a - 2.6, ra[1] - 11), (ra[0] + a + 2, ra[1] - 7)], 'sandstone', n=(-.1, -.2)) for a in (-4, 1)],
        mane_=lambda f, ra, rf, h, p, g, o: [f.plate([(h[0] - 3 - i * 2, h[1] - 1 + i * 3.6), (h[0] - 7 - i * 1.6, h[1] - 4 + i * 3.6), (h[0] - 1.6 - i * 2, h[1] - 4 + i * 3.4)], 'sandstone', n=(-.2, -.2)) for i in range(3)]),
}
if __name__ == '__main__': main(SET)
