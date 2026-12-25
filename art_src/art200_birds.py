# 1.10.0: the birds, and all that flies or floats, painted again (see art200_kit.py).
#   python3 art200_birds.py [names]    install      ... view | looks [names]    /tmp/v.png
from art200_more import *
FLY = ('gloom_bat', 'soot_bat', 'cave_bat', 'rime_wisp', 'glimmer_wisp', 'candle_wisp', 'reef_jelly', 'lantern_jelly')

def bird(**o):
    """rx, ry the body, tilt how far its chest is raised, L its legs, nk its neck as points from the chest, r its head, bk its beak (long, deep)."""
    S = o.get('S', 64); rx, ry = o['rx'], o['ry']; L_ = o['L']; r = o['r']; bl, bd = o['bk']; ti = math.radians(o.get('tilt', 20)); lw = o.get('lw', 1.); th = o.get('thigh', 2.6)
    def beak(f, hx, hy, p, g):
        c = g('beakc', 'C'); j = p['jaw'] * .8; dr = o.get('bdr', 1)
        if o.get('pouch'): f.plate([(hx + r * .5, hy + 1), (hx + r + bl, hy + dr + j), (hx + r + bl * .6, hy + dr + 4.4 + j), (hx + r * .6, hy + 5 + j * .5)], g('pouch', 'C'), n=(.1, .3))
        else: f.plate([(hx + r * .6, hy + .6), (hx + r + bl * .86, hy + dr + bd * .3 + j), (hx + r * .6, hy + bd + .8 + j * .4)], deep(c), n=(.1, .3))
        f.plate([(hx + r * .5, hy - bd * .7), (hx + r + bl * .6, hy - bd * .3 + dr * .4), (hx + r + bl, hy + dr), (hx + r * .5, hy + bd * .8)], c, n=(.1, -.3)); o.get('hook') and f.limb((hx + r + bl * .7, hy + dr * .4), (hx + r + bl, hy + dr + 2.4), 1.2, .5, c)
    def side(p, K):
        g = slots(o, K); A = g('col', 'A'); f = figs(S); ph = p['ph']; x = 31 + o.get('cx', 0) + p['dx'] * .7; y = G - L_ - ry * .7 + (0 if ph is None else (0, -1, 0, -1)[ph]) + p['bob'] * .5 + p['up'] * 1.4; fc = g('foot', 'C'); k_ = min(1.4, L_ / 8); st = {None: ((1, 0), (-1.4, 0)), 0: ((4.4, 0), (-4, 1)), 1: ((1, 0), (0, 3)), 2: ((-4, 1), (4.4, 0)), 3: ((0, 3), (1, 0))}[ph]
        def leg(q, c, cc):
            hp = (x - 1, y + ry * .5); ft = (x + .4 + q[0] * k_, G - 2 - q[1] * k_); kn = ((hp[0] + ft[0]) / 2 - 1.4 - (q[1] and 1.4), (hp[1] + ft[1]) / 2 + .4); L_ > 6 and f.limb(hp, kn, th, lw * 1.2, c); f.limb(kn if L_ > 6 else hp, ft, lw * 1.05, lw, cc); f.line((ft[0] - 2, G - 2 - q[1] * k_), (ft[0] + 3.4 * lw, G - 2 - q[1] * k_), R5(cc)[2], False); f.px(ft[0] + 3.4 * lw, G - 2.4 - q[1] * k_, R5(cc)[3], False)
        leg(st[1], far(A), deep(fc)); tl = o['tail']; b = (x - rx * .86 * math.cos(ti), y + rx * .7 * math.sin(ti)); s = p['sw'] - p['hit'] * 2; T_ = g('tailc', 'B')
        if tl[0] == 'fan': [f.plate([(b[0] + 3, b[1] + 1.6), pol(b, a - 8, tl[1]), pol(b, a + 8, tl[1])], T_ if i % 2 else deep(T_), n=(-.2, -.1)) for i, a in enumerate(range(tl[2], tl[2] + 61, 15))]
        if tl[0] == 'flat': [f.plate([(b[0] + 3, b[1] - 1.8), pol(b, tl[2] + s * 2 + a, tl[1]), pol(b, tl[2] + s * 2 + a - 9, tl[1] * .92), (b[0] + 3, b[1] + 1.8)], T_ if i else deep(T_), n=(-.1, -.2)) for i, a in enumerate((12, 0))]
        if tl[0] == 'plume': [f.ball(pol(b, a, 4), 3.6, 3, T_) for a in (150, 200, 240)]
        if p['hit'] or p['up']: wing(f, (x + 1, y - ry * .3), p, g, True)
        f.ball((x, y), rx, ry, A, rot=-ti); c = (x + rx * .62 * math.cos(ti), y - rx * .62 * math.sin(ti)); f.ball((c[0] + .4, c[1] + ry * .34), rx * .5, ry * .62, g('belly', 'B'), rot=-ti, edge=False); o.get('fl', 1) and fur(f, (x - 1, y + 1), (x + 2, y - 1), ry * .8, ry * .8, A, .8)
        pts = [c] + [(c[0] + a + p['hit'] * (1.5 + i * 5.2 / len(o['nk'])) - p['up'] * i * 1.4, c[1] - b_ + p['hit'] * i * 2.2 + p['up'] * i * 1.4 + (1.4 if p['shut'] else 0)) for i, (a, b_) in enumerate(o['nk'], 1)]; w = o.get('nw', (ry * .6, r * .8))
        for i in range(len(pts) - 1): u = i / (len(pts) - 1); v = (i + 1) / (len(pts) - 1); f.limb(pts[i], pts[i + 1], w[0] + (w[1] - w[0]) * u, w[0] + (w[1] - w[0]) * v, g('neckc', 'col') if o.get('neckc') else A, edge=False)
        hx, hy = pts[-1]; HC = g('headc', 'col') if o.get('headc') else A; o.get('ruff') and [f.ball(pol((c[0] + 1, c[1] - 2), a, 3), 3, 2.6, g('ruff', 'B')) for a in (150, 210, 270, 330, 30)]; leg(st[0], A, fc)
        o.get('crestb') and o['crestb'](f, (hx, hy), p, g); beak(f, hx, hy, p, g); f.ball((hx, hy), r, r * .95, HC); o.get('face') and f.ball((hx + r * .36, hy + r * .1), r * .62, r * .6, g('face', 'B'), edge=False); o.get('crest') and o['crest'](f, (hx, hy), p, g); aeye(f, hx + r * .3, hy - r * .34, p, o.get('iris'), o.get('bige', r > 4)); wing(f, (x + 1, y - ry * .3), p, g, False); return f.done()
    def wing(f, at, p, g, far_):
        c = R5(g('wingc', 'A')); c = far(c) if far_ else c; tip = deep(g('wtip', 'wingc') if o.get('wtip') else c); wl = o.get('wl', rx * 1.2)
        if p['up'] or p['hit']:                                        # open: raised for the wind-up, thrown forward and down in the blow
            a = -100 - p['up'] * 26 + p['hit'] * 24 + (16 if far_ else 0); e = pol(at, a, wl * .7); q = [pol(e, a - 44 + i * -24, wl * (1.0 - i * .1)) for i in range(4)]
            for i, t in enumerate(q): f.plate([pol(e, a - 90, 1.6), t, pol(t, a - 130 - i * 20, 3), at], tip if i < 2 else c, n=(-.2, -.1))
            f.limb((at[0] - 1, at[1] + 1), e, 2.8, 1.8, c)
        elif not far_:
            a = 180 - math.degrees(ti) * .9 + p['sw'] * 3; m = pol(at, a, wl * .5); t = pol(at, a, wl); f.plate([(at[0] + 1.6, at[1] - 2.2), pol(m, a + 90, ry * .52), pol(t, a + 90, .6), t, pol(m, a - 90, ry * .5), (at[0] + .6, at[1] + 2.6)], c, n=(-.05, -.12), curve=.75)
            for i in range(3): q = pol(at, a, wl * (.42 + i * .2)); f.line(pol(q, a - 90, 1.4 - i * .3), pol(q, a - 90 - 10, ry * .44 - i * .4), R5(c)[1])
            o.get('wtip') and f.plate([pol(t, a + 90, .6), t, pol(pol(at, a, wl * .66), a - 90, ry * .4), pol(pol(at, a, wl * .7), a + 90, ry * .34)], tip, edge=False)
    def front(back, s0, K):
        g = slots(o, K); A = g('col', 'A'); f = figs(S); x = 32; fc = g('foot', 'C'); y = G - L_ - ry * .8; w = ry * o.get('fw', 1.05); h = ry * 1.12
        for s in (-1, 1): lf = min(3, L_ * .3) if s == s0 else 0; L_ > 6 and f.limb((x + s * w * .4, y + h * .4), (x + s * w * .46, y + h + L_ * .1), th, lw * 1.2, A); f.limb((x + s * w * .44, y + h * .6), (x + s * w * .46, G - 2 - lf), lw * 1.05, lw, fc); f.line((x + s * w * .46 - 2, G - 2 - lf), (x + s * w * .46 + 2, G - 2 - lf), R5(fc)[2], False)
        n = o['nk'][-1]; hy = y - h * .5 - n[1] + YY(-1.4, 3.6); HC = g('headc', 'col') if o.get('headc') else A; NC = g('neckc', 'col') if o.get('neckc') else A
        f.ball((x, y), w, h, A); back or f.ball((x, y + h * .16), w * .72, h * .74, g('belly', 'B'), edge=False); W_ = g('wingc', 'A')
        for s in (-1, 1): f.plate([(x + s * w * .5, y - h * .7), (x + s * (w + ry * .8), y - h * 1.9), (x + s * (w + ry * 1.5), y - h * 1.7), (x + s * (w + ry * 1.2), y - h * .6), (x + s * w * .7, y + h * .3)] if ACT[0] == 'up' else [(x + s * w * .4, y - h * .7), (x + s * (w + ry * 1.5), y - h * .8), (x + s * (w + ry * 1.8), y - h * .1), (x + s * (w + ry * .8), y + h * .5), (x + s * w * .5, y + h * .4)] if ACT[0] else [(x + s * w * .5, y - h * .7), (x + s * (w + 1.4), y - h * .1), (x + s * w * .96, y + h * .66), (x + s * w * .6, y + h * .3)] if not back else [(x + s * w * .1, y - h * .74), (x + s * (w + 1.2), y - h * .1), (x + s * w * .5, y + h * .9), (x + s * .6, y + h * .5)], W_, n=(s * .1, -.1))
        ww = o.get('nw', (ry * .6, r * .8)); f.limb((x, y - h * .5), (x, hy), ww[0] * .9, ww[1], NC, edge=False); o.get('ruff') and [f.ball((x + a, y - h * .72 + abs(a) * .2), 3, 2.6, g('ruff', 'B')) for a in (-4, 4, 0)]
        o.get('crestb') and o['crestb'](f, (x - .5, hy), P(), g); f.ball((x, hy), r * 1.04, r, HC); o.get('crest') and o['crest'](f, (x, hy), P(), g)
        if not back:
            if o.get('face'): [f.ball((x + s * r * .44, hy), r * .56, r * .62, g('face', 'B'), edge=False) for s in (-1, 1)]
            c = g('beakc', 'C'); f.plate([(x - bd * .7, hy + r * .1), (x + bd * .7, hy + r * .1), (x, hy + r * .4 + bd * 1.2 + bl * .16)], c, n=(0, -.2)); o.get('pouch') and f.ball((x, hy + r * .9), bd * 1.1, 3.4, c); [aeye(f, x + s * r * .56 - .5, hy - r * .3, None, o.get('iris'), o.get('bige', r > 4)) for s in (-1, 1)]
        else:
            tl = o['tail']; T_ = g('tailc', 'B'); tl[0] == 'plume' and [f.ball((x + a, y + h * .5), 3.4, 3, T_) for a in (-3, 3, 0)]; tl[0] == 'fan' and [f.plate([(x, y + h * .4), pol((x, y + h * .4), a - 9, tl[1] * .9), pol((x, y + h * .4), a + 9, tl[1] * .9)], T_) for a in (-130, -110, -90, -70, -50)]; tl[0] == 'flat' and f.plate([(x - 2, y + h * .4), (x + 2, y + h * .4), (x + 2.4 + s0, y + h + tl[1] * .3), (x - 2.4 + s0, y + h + tl[1] * .3)], T_)
        return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))
def owl(horns=True, spark=None):
    """An owl stands upright: a round face, two great eyes, its wings folded down its sides."""
    def d(f, x, y, p, v, K, s0=0):
        A, B, C = K; up = p['up']; hit = p['hit']; W_ = deep(A); hy = y - 11.4 + up * 1.4 + hit * 1.6; off = 2.2 if v == 0 else 0
        def wing(s):
            if up or hit: a = -90 + s * (74 - up * 30 + hit * 10); b = (x + s * 5, y - 4); e = pol(b, a, 7); [f.plate([b, pol(e, a - s * (10 - i * 26), 10 - i), pol(e, a + s * (12 + i * 26), 8 - i)], W_ if i % 2 else A, n=(s * .1, -.1)) for i in range(4)]; f.limb(b, e, 2.6, 1.8, A)
            else: f.plate([(x + s * 4, y - 6), (x + s * 8.8, y - 1), (x + s * 7, y + 7), (x + s * 4.6, y + 9), (x + s * 4, y + 2)], W_, n=(s * .2, -.1)); [f.line((x + s * 5, y + i), (x + s * 8, y - 1 + i), R5(W_)[3]) for i in (0, 3, 6)]
        for s in (-1, 1): lf = 1.6 if s == s0 else 0; f.limb((x + s * 2.8, y + 7), (x + s * 2.8, G - 2.4 - lf), 1.6, 1.2, 'petal_yellow'); f.line((x + s * 2.8 - 1.6, G - 2 - lf), (x + s * 2.8 + 1.6, G - 2 - lf), 'petal_yellow:2', False)
        f.plate([(x - 3 - off, y + 6), (x + 3 - off, y + 6), (x + 2 - off * 1.6, G - 1.4), (x - 2.4 - off * 1.8, G - 1.4)], W_); f.ball((x, y), 7.4, 9, A); v < 2 and f.ball((x + off * .7, y + 1.4), 5, 7, B, edge=False)
        if v < 2: [f.line((x + off * .7 - 3 + (j % 2) * 1.4 + i * 3, y - 2 + j * 2.6), (x + off * .7 - 2 + (j % 2) * 1.4 + i * 3, y - 1 + j * 2.6), R5(A)[2]) for j in range(4) for i in range(3 - j // 3)]
        [wing(s) for s in ((-1, 1) if v or up or hit else (-1,))]
        if horns: [f.plate([(x + s * 2.2 + off, hy - 4), (x + s * 6.6 + off * .6, hy - 9.4 - up), (x + s * 6.4 + off, hy - 1.6)], A, n=(s * .1, -.2)) for s in (-1, 1)]
        f.ball((x + off * .4, hy), 7.2, 6.2, A)
        if v < 2:
            for s in (-1, 1): q = (x + s * 3.1 + off, hy + .4); f.ball(q, 3.5, 3.7, light(B), edge=False); f.line((q[0] - 1.6, q[1]), (q[0] + 1.6, q[1] + .4), 'ink:0') if p['shut'] else (f.ball(q, 2.2, 2.2, 'petal_yellow', edge=False, flat=3), f.ball((q[0] + off * .2, q[1]), 1.2, 1.3, INK, edge=False), f.px(q[0] - 1, q[1] - 1, 'petal_white:4'))
            f.line((x - 5 + off, hy - 3.6), (x - 1 + off, hy - 1.6), R5(A)[0]); f.line((x + 5 + off, hy - 3.6), (x + 1 + off, hy - 1.6), R5(A)[0]); f.plate([(x - 1.2 + off, hy + 1.4), (x + 1.4 + off, hy + 1.4), (x + .4 + off * 1.3, hy + 4.4 + p['jaw'] * .4)], 'petal_yellow')
        else: f.ball((x, hy + 1.4), 4.4, 3, deep(A), edge=False)
        spark and spark(f, x, y, hy, p)
    def make(K):
        out = []
        for p in SP: f = figs(64); s0 = {None: 0, 0: 1, 1: 0, 2: -1, 3: 0}[p['ph']]; d(f, 31 + p['dx'] * .6, G - 11 + p['bob'] * .5 + p['up'] * .8 - p['hit'] * 2, p, 0, K, s0); out.append(f.done())
        for v, s in ((1, -1), (1, 1), (2, -1), (2, 1)): f = figs(64); d(f, 32, G - 11, PA(), v, K, s); out.append(f.done())
        return out
    return make
def penguin(K):
    A, B, C = K; O = 'petal_yellow'
    def d(p, v=0, s0=0):
        f = figs(64); ph = p['ph']; r = 0 if ph is None else (1.4, 0, -1.4, 0)[ph]; s0 = s0 or (0 if ph is None else (1, 0, -1, 0)[ph]); x = 31.5 + p['dx'] * .7 + r * .4; y = G - 10 + p['bob'] * .5 + p['up']; hx = x + (1.4 if v == 0 else 0) + r * .6 + p['hit'] * 3; hy = y - 11.6 + p['up'] * 1.6 + p['hit'] * 2; o_ = 2.2 if v == 0 else 0; a = 26 + p['up'] * 50 + p['hit'] * 70 + abs(r) * 10
        v == 2 or f.plate([(x - 5 - o_, y + 5), (x - 8.4 - o_, y + 9), (x - 2, y + 8.4)], A)
        for s in (-1, 1): lf = 1.4 if s == s0 else 0; f.ball((x + s * 3 + o_ * .6, G - 1.9 - lf), 3, 1.4, 'cloth_orange', cut=lambda u, w: w < 1.2)
        v == 0 and f.limb((x + 4, y - 4), pol((x + 4, y - 4), 90 - a, 8), 2, 1.2, far(A)); f.ball((x, y), 7, 9, A); v < 2 and f.ball((x + o_, y + 1.4), 5, 7.2, B, edge=False)
        f.limb((x, y - 6), (hx, hy), 5, 4.6, A, edge=False); f.ball((hx, hy), 5.4, 5, A)
        if v < 2: [f.ball((hx + s * 2.2 + o_ * .9, hy + 1.2), 2.4, 2.6, B, edge=False) for s in ((-1, 1) if v else (0, .6))]; f.plate([(hx + (3.4 if v == 0 else -1.6), hy + .2), (hx + (8.6 if v == 0 else 1.6), hy + 1.4 + p['jaw'] * .3), (hx + (3.4 if v == 0 else 0), hy + 3 + p['jaw'] * .5)], 'cloth_orange'); [aeye(f, hx + s * 2.2 + (1.6 if v == 0 else -.5), hy - 1, p, None, True) for s in ((0,) if v == 0 else (-1, 1))]; f.line((x + o_ - 2.4, y - 5.4), (x + o_ + 2.4, y - 5.4), 'petal_yellow:3')
        for s in ((-1, 1) if v else (-1,)): b = (x + s * 5.4, y - 4.6) if v else (x - .4, y - 4); q = pol(b, 90 - s * a * (1 if v else 1.0) if v else 90 + a, 9.4); f.limb(b, q, 2.3, 1.2, A)
        [f.ball((hx + e, hy - 4.2 + abs(e) * .3), 2.6, 1.9, 'petal_white') for e in (-2.6, 2.4, 0)]; return f.done()
    return [d(p) for p in SP] + [d(PA(), 1, -1), d(PA(), 1, 1), d(PA(), 2, -1), d(PA(), 2, 1)]

def flap(p): return {None: p['bob'] * 1.6 - .5, 0: -1, 1: .3, 2: 1.2, 3: .1}[p['ph']] + p['up'] * -1.4 + p['hit'] * 1.4
def bat(**o):
    k = o.get('k', 1.)
    def d(p, K, v=0, s0=0):
        g = slots(o, K); A = g('col', 'A'); W_ = g('wing', 'B'); f = figs(64); fl = flap(p) if v == 0 else s0 * 1.0; x = 32 + p['dx'] * .8; y = G - 17 - fl * 1.4 + p['bob'] - p['up'] * 2 + p['hit'] * 2
        for s in (-1, 1):
            b = (x + s * 3 * k, y - 1); e = (b[0] + s * 8 * k, b[1] - 7 * k + fl * 6); w1 = (e[0] + s * 8 * k, e[1] + 5 * k + fl * 3); w2 = (e[0] + s * 3 * k, e[1] + 9 * k + fl * 1.4); w3 = (b[0] + s * 5 * k, b[1] + 6 * k); c = far(W_) if v == 0 and s > 0 else W_; ac = far(A) if v == 0 and s > 0 else A
            f.plate([b, e, w1, ((w1[0] + w2[0]) / 2 - s * 1.4, (w1[1] + w2[1]) / 2 - 2.4), w2, ((w2[0] + w3[0]) / 2 - s, (w2[1] + w3[1]) / 2 - 2.4), w3, (b[0], b[1] + 4 * k)], c, n=(s * .1, -.2), curve=.8); f.limb(b, e, 1.4 * k, 1, ac); f.limb(e, w1, 1, .5, ac); f.line(e, w2, R5(ac)[1]); f.line(e, w3, R5(ac)[1]); f.px(e[0], e[1] - 1.4, 'petal_white:3', False)
        f.ball((x, y + 1), 4.6 * k, 5.4 * k, A); fur(f, (x, y + 1), (x, y + 1), 4 * k, 4 * k, A, 1); [f.limb((x + s * 1.6, y + 5 * k), (x + s * 1.8, y + 7.4 * k), .8, .6, 'cloth_gray') for s in (-1, 1)]; hy = y - 4.4 * k; o_ = 1.2 if v == 0 else 0
        for s in (-1, 1): f.plate([(x + s * 1 + o_, hy - 2.4), (x + s * 4.6 * k + o_ * .5, hy - 9 * k), (x + s * 4.4 * k + o_, hy - .6)], A, n=(s * .1, -.2)); v < 2 and f.line((x + s * 2.8 + o_, hy - 3), (x + s * 3.9 * k + o_, hy - 6.4 * k), R5(g('ear', 'B'))[2])
        f.ball((x + o_ * .5, hy), 4.8 * k, 4.3 * k, A)
        if v < 2:
            j = p['jaw']
            if o.get('one'): f.ball((x + 1.4 * (v == 0), hy + .2), 3, 2.9, 'petal_white', edge=False, flat=4); f.ball((x + 2.2 * (v == 0), hy + .4), 1.5, 1.6, R5(g('iris_', 'cloth_red')), edge=False, flat=2); f.px(x + 2.2 * (v == 0), hy + .4, 'ink:0'); f.px(x + 2.2 * (v == 0) - 1, hy - .8, 'petal_white:4')
            else: [f.line((x + s * 2.2 + o_ - 1, hy), (x + s * 2.2 + o_ + 1, hy), 'ink:0') if p['shut'] else (f.px(x + s * 2.2 + o_ - .5, hy - .4, R5(o.get('eye', 'petal_yellow'))[4]), f.px(x + s * 2.2 + o_ - .5, hy + .6, R5(o.get('eye', 'petal_yellow'))[2]), f.px(x + s * 2.2 + o_ + .5, hy - .4, R5(o.get('eye', 'petal_yellow'))[3])) for s in (-1, 1)]
            f.ball((x + o_ * 1.2, hy + 3), 1.8, .7 + j * .5, INK, edge=False); [f.px(x + o_ * 1.2 + s * 1.2 - .5, hy + 3, 'petal_white:4') for s in (-1, 1)]
        return f.done()
    return lambda K: [d(p, K) for p in SP] + [d(PA(), K, 1, -1), d(PA(), K, 1, 1), d(PA(), K, 2, -1), d(PA(), K, 2, 1)]
def wisp(kind):
    """A small spirit: a drop of light with a face and a tail that never holds still."""
    def d(p, K, v=0, i=0):
        A, B, C = K; f = figs(64); t = i * 1.3; x = 32 + p['dx'] * .8; y = G - 16 + math.sin(t) * 1.2 - p['up'] * 2 + p['hit']; r = 7.4 + p['up'] * .8; o_ = 2 if v == 0 else 0; dr = -1 if v == 0 else 0
        q = [(x, y + 2)] + [(x + dr * (k * 2.6 + p['hit'] * k * 1.6) + math.sin(t + k * 1.3) * (.8 + k * .5), y + 4 + k * 3.2 - p['hit'] * k * 2) for k in range(1, 5)]
        for k in range(4, 0, -1): f.limb(q[k - 1], q[k], r * (1 - (k - 1) * .24), r * (1 - k * .24) + .3, A, edge=k == 4)
        if kind == 'rime': [spire(f, pol((x, y), a, r * .8), a, 5.4 + (n_ % 2) * 2.4 + p['up'] * 2, 1.7, 'ice') for n_, a in enumerate((-160, -130, -100, -68, -40))]
        if kind == 'glimmer': [f.plate([pol((x, y), a - 12, r * .8), pol((x, y), a + s * 10, r + 9 + math.sin(t + s) * 1.6), pol((x, y), a + 12, r * .8)], B, n=(s * .1, -.2)) for a, s in ((-128, -1), (-58, 1))]
        f.ball((x, y), r, r * .95, A); f.ball((x - 2, y - 3), 2.8, 2, light(A), edge=False, flat=4)
        for s in (-1, 1): h = (x + s * (r + 1.4) + p['hit'] * 4, y + 2.4 - p['up'] * 5 + math.sin(t + s) * .8); f.limb((x + s * (r - 1.4), y + 1.6), h, 1.8, 1.4, A)
        if v < 2:
            f.ball((x + o_, y + 1.4), r * .66, r * .6, light(A), edge=False)
            for s in (-1, 1): e = (x + o_ + s * 2.6, y + .4); f.line((e[0] - 1, e[1] + .6), (e[0] + 1, e[1] + .6), 'ink:0') if p['shut'] else (f.ball(e, 1.4, 1.9, INK, edge=False), f.px(e[0] - .6, e[1] - 1, 'petal_white:4'))
            f.ball((x + o_, y + 4), 1.2, .6 + p['jaw'] * .5, INK, edge=False); [f.px(x + o_ + s * 4.4, y + 2.6, 'cloth_pink:3') for s in (-1, 1)]
        for k in range(4): a = t * 1.2 + k * 1.57; f.px(x + math.cos(a) * (r + 5), y + math.sin(a) * (r + 3), R5(B if kind == 'glimmer' else 'ice')[4], False); kind == 'glimmer' and f.px(x + math.cos(a) * (r + 5) + 1, y + math.sin(a) * (r + 3), R5(B)[3], False)
        return f.done()
    return lambda K: [d(p, K, 0, i) for i, p in enumerate(SP)] + [d(PA(), K, v, i) for v, i in ((1, 1), (1, 3), (2, 1), (2, 3))]
def candle(K):
    B, A, C = K
    def d(p, v=0, i=0):
        f = figs(64); t = i * 1.3; x = 32 + p['dx'] * .8; y = G - 11 + math.sin(t) * 1.2 - p['up'] * 2 + p['hit']; o_ = 1.4 if v == 0 else 0; ln = p['hit'] * 3 - p['up'] * 1.4; T_ = (x + ln, y - 9)
        f.ball((x, y + 7), 8.6, 2.6, B); f.ball((x, y + 5.8), 6.6, 2, deep(B), edge=False); v < 2 and f.limb((x - 8.6, y + 6.4), (x - 11, y + 3.4), 1.1, 1, B); f.limb((x - 11, y + 3.4), (x - 8.4, y + 2.6), 1, .9, B)
        f.limb((x, y + 4), T_, 5.2, 4.8, A); f.ball((T_[0], T_[1] - 2.6), 4.4, 1.7, light(A))
        for a, l in ((-4, 6), (-1.6, 3), (2.4, 7), (4.4, 3.6)): f.limb((T_[0] + a, T_[1] - 2), (T_[0] + a - ln * .3, T_[1] - 2 + l), 1.3, 1.5, light(A), edge=False)
        f.line((T_[0], T_[1] - 3), (T_[0], T_[1] - 5.6), 'ink:0', False); F_ = C if C != 'coal' else 'cloth_gray'; c = R5(F_); h = 7.4 + p['up'] * 2 + math.sin(t * 2) * .8; [f.plate([(T_[0] - w, T_[1] - 5.6), (T_[0] - w * .9 - .4, T_[1] - 5.6 - h * .4 * z), (T_[0] + math.sin(t) * 1.4 - p['hit'] * 2, T_[1] - 5 - h * z), (T_[0] + w * .9, T_[1] - 5.6 - h * .4 * z), (T_[0] + w, T_[1] - 5.6)], [c[n_]] * 5, edge=False, flat=2) for w, z, n_ in ((3.4, 1.3, 1), (2.6, 1.05, 2), (1.7, .8, 3), (.9, .5, 4))]
        for s in (-1, 1): hnd = (x + s * 7.4 + p['hit'] * 4, y - 1 - p['up'] * 5 + math.sin(t + s)); f.limb((x + s * 4.4 + ln * .5, y - 3), hnd, 1.5, 1.3, A)
        if v < 2:
            for s in (-1, 1): e = (x + o_ + ln * .6 + s * 2.3, y - 4); f.line((e[0] - 1, e[1]), (e[0] + 1, e[1]), 'ink:0') if p['shut'] else (f.ball(e, 1.2, 1.7, INK, edge=False), f.px(e[0] - .6, e[1] - .8, 'petal_white:4'))
            f.ball((x + o_ + ln * .6, y - 1), 1.3, .6 + p['jaw'] * .5, INK, edge=False)
        return f.done()
    return [d(p, 0, i) for i, p in enumerate(SP)] + [d(PA(), v, i) for v, i in ((1, 1), (1, 3), (2, 1), (2, 3))]
def jelly(big, S=64):
    def d(p, K, v=0, i=0):
        A, B, C = K; f = figs(S); t = i * 1.25; z = 1.32 if big else 1.; sq = 1 + math.sin(t) * .1 - p['up'] * .14 + p['hit'] * .16; x = 32 + p['dx'] * .7; y = G - 18 * z - math.sin(t) * 1.4 + p['hit'] * 2; w, h = 9.6 * z / sq ** .5, 8.6 * z * sq; TC = B if big else A
        for k in range(6): u = (k / 5 - .5) * 1.5; q = [(x + u * w, y + 1)]; [q.append((x + u * w * (1 - j * .06) + math.sin(t + j * 1.1 + k) * (.6 + j * .42) - p['hit'] * j, y + 1 + j * 3 * z * (1 - abs(u) * .24))) for j in range(1, 5)]; [f.limb(q[j], q[j + 1], (1.3 - j * .22) * z, (1.1 - j * .22) * z, deep(TC) if k % 2 else TC, edge=False) for j in range(4)]; big and k % 2 == 0 and f.ball(q[-1], 1.6, 1.6, 'fire', flat=3)
        [f.limb((x + s * 2.4 * z, y), (x + s * 2.6 * z + math.sin(t + s) * 1.6 - p['hit'] * 2, y + 9 * z), 2.2 * z, 1.1, light(A)) for s in (-1, 1)]
        f.ball((x, y), w, h, A, cut=lambda a, b: b < 1.6 * z); [f.limb((x + s * w * .5, y - h * .72), (x + s * w * .74, y - 1), .9, .8, deep(A), edge=False) for s in (-1, 1)]; f.limb((x, y - h * .8), (x, y - 1), .9, .9, deep(A), edge=False); f.ball((x - w * .36, y - h * .56), 2.6 * z, 1.7 * z, light(A), edge=False, flat=4)
        for k in range(5): f.ball((x + (k - 2) * w * .42, y + 1.2), w * .24, 1.9 * z, R5(B) if big else light(A))
        if big: f.ball((x, y - h * .3), 3.4, 3.8, 'fire', edge=False, bias=.2); f.px(x - 1, y - h * .5, 'fire:5')
        if v < 2:
            for s in (-1, 1): e = (x + (1.6 if v == 0 else 0) + s * 3 * z, y - (1.6 if not big else -.6) * z + (0 if not big else -2.6)); f.line((e[0] - 1, e[1]), (e[0] + 1, e[1]), 'ink:0') if p['shut'] else (f.ball(e, 1.2, 1.6, INK, edge=False), f.px(e[0] - .6, e[1] - .8, 'petal_white:4'))
        return f.done()
    return lambda K: [d(p, K, 0, i) for i, p in enumerate(SP)] + [d(PA(), K, v, i) for v, i in ((1, 1), (1, 3), (2, 1), (2, 3))]
def moth(kind):
    def d(p, K, v=0, s0=0):
        A, B, C = K; f = figs(64); fl = flap(p) if v == 0 else s0; x = 32 + p['dx'] * .7; y = G - 8 + p['bob'] * .5 + p['up'] - p['hit'] * 3; W_ = A if kind == 'prism' else B; op = 1 - max(0, fl) * .26; b = (x - 1.4, y - 4)
        def pair(s, c, dx):
            q = (b[0] + dx, b[1]); ws = s if v else -1; k = 1.0
            up_ = [q, (q[0] + ws * 5 * op, q[1] - 14 * k), (q[0] + ws * 13 * op, q[1] - 15 * k), (q[0] + ws * 14 * op, q[1] - 7 * k), (q[0] + ws * 7 * op, q[1] - .6)]; lo = [q, (q[0] + ws * 9 * op, q[1] - 1), (q[0] + ws * 11.4 * op, q[1] + 4), (q[0] + ws * 6 * op, q[1] + 6.4), (q[0] + ws * 1.4, q[1] + 4)]
            f.plate(lo, deep(c), n=(ws * .1, .1)); f.plate(up_, c, n=(ws * .1, -.2)); m = (q[0] + ws * 9.4 * op, q[1] - 9.4); f.ball(m, 2.9 * op, 2.9, C if kind == 'prism' else 'petal_white', edge=False); f.ball(m, 1.3 * op, 1.4, INK if kind == 'puff' else light(B), edge=False); f.line(q, (q[0] + ws * 10 * op, q[1] - 14), R5(c)[1]); f.line(q, (q[0] + ws * 13 * op, q[1] - 7), R5(c)[1])
            for a, e in ((up_[2], up_[3]),): [f.px(a[0] + (e[0] - a[0]) * u - ws, a[1] + (e[1] - a[1]) * u, R5(C)[3]) for u in (.1, .45, .8)]
        if v == 0: pair(1, far(W_), 3)
        elif v == 1: pair(-1, W_, 0); pair(1, W_, 2.8)
        [f.limb((x + a, y + 1), (x + a * 1.4 + (0 if v else 1), G - 2), .8, .6, 'bark_dark') for a in (-3, 0, 3)]; F_ = 'petal_white' if kind == 'prism' else 'cloth_white'
        if v == 0: f.limb((x - 1, y - 2), (x - 7, y + 3), 3.4, 2, A); [f.line((x - 3 - i * 2, y - 3 + i * 1.6), (x - 2 - i * 2, y + 1.6 + i), R5(A)[1]) for i in (0, 1, 2)]; pair(-1, W_, 0); f.ball((x + 1.4, y - 3), 3.8, 3.7, F_); hx, hy = x + 5 + p['hit'] * 2, y - 5.4 + p['up']
        else: hx, hy = x, y - 6; v == 1 and f.limb((x, y - 2), (x, y + 4), 3.6, 2.2, A); f.ball((x, y - 3), 4, 3.7, F_)
        if v == 2: f.ball((hx, hy), 3.4, 3.1, A); f.limb((x, y - 3), (x, y + 4), 3.6, 2.2, A); pair(-1, W_, 0); pair(1, W_, 2.8); f.limb((x, y - 3), (x, y + 3), 2.4, 1.8, A)
        else: f.ball((hx, hy), 3.6, 3.3, A); [(f.ball((hx + a, hy - .2), 1.4, 1.7, INK, edge=False), f.px(hx + a - .6, hy - 1, 'petal_white:4')) for a in ((1.2,) if v == 0 else (-1.8, 1.8))]
        for s in (-1, 1): b2 = (hx + s * 1.2, hy - 2.6); t = (hx + s * 4 + (2 if v == 0 else 0), hy - 8 - p['up'] * 2); f.line(b2, t, 'bark_dark:3', False); [f.px(b2[0] + (t[0] - b2[0]) * u + s, b2[1] + (t[1] - b2[1]) * u, R5(C)[3], False) for u in (.4, .7, 1)]
        return f.done()
    return lambda K: [d(p, K) for p in SP] + [d(PA(), K, 1, -.3), d(PA(), K, 1, .8), d(PA(), K, 2, -.3), d(PA(), K, 2, .8)]
def bee(K):
    A, B, C = K
    def d(p, v=0, s0=0, i=0):
        f = figs(64); x = 31 + p['dx'] * .8; y = G - 8 + p['bob'] * .6 + p['up'] - p['hit'] * 2 - (0 if p['ph'] is None else (0, 1, 0, 1)[p['ph']]); fl = (i % 2) * 5
        W_ = ['ice:1', 'ice:2', 'ice:3', 'ice:4', 'petal_white:4']
        def wings(c): [f.limb((x + 1, y - 5), (x - 4 + s * 3.4, y - 13 + fl * (.6 if s < 0 else 1)), 1.4, 3, c) for s in (1, -1)] if v == 0 else [f.limb((x + s * 2, y - 4), (x + s * 8.4, y - 11 + fl), 1.4, 3, c) for s in (-1, 1)]
        v < 2 and v and wings(W_)
        [f.limb((x + a, y + 3), (x + a + (0 if v else 1.6), G - 2 - (0 if p['ph'] is None else ((k + p['ph']) % 2) * 1.4)), .9, .6, A) for k, a in enumerate((-3.4, 0, 3.4))]
        if v == 0:
            f.plate([(x - 8, y - 2), (x - 12.4 - p['hit'] * 0, y + 1 + p['up'] * 2), (x - 8, y + 1.4)], A); f.ball((x - 3, y - 1), 6.6, 5.8, B); [f.limb((x - 3 + a, y - 6.4 + abs(a) * .2), (x - 4 + a, y + 4.4), 1.2, 1.2, A, edge=False) for a in (-3.6, .4)]; f.ball((x + 3, y - 1.6), 4.6, 4.7, B); fur(f, (x + 3, y - 1), (x + 3, y - 1), 4, 4, B, 1.4); wings(W_); hx, hy = x + 7.6 + p['hit'] * 1.6, y - 1.6 + p['up'] * 1.4; f.ball((hx, hy), 3.8, 3.7, A)
        else:
            hx, hy = x, y - 1; v == 2 and f.ball((x, y - 4), 3.8, 3.4, A); f.ball((x, y - 1), 6.2, 6, B); [f.line((x - 5, y - 1 + a), (x + 5, y - 1 + a), R5(A)[1]) or f.line((x - 5, y + a), (x + 5, y + a), R5(A)[2]) for a in ((-3, 1, 4) if v == 2 else (3,))]; v == 2 and (wings(W_), f.plate([(x - 1.4, y + 4), (x + 1.4, y + 4), (x, y + 7)], A)); v == 1 and f.ball((x, y - 1), 4.6, 4.3, A); hy = y - 1
        if v < 2: [(f.ball((hx + a, hy - .6), 1.5, 1.9, INK, edge=False), f.px(hx + a - .5, hy - 1.6, 'petal_white:4')) for a in ((1.4,) if v == 0 else (-2.2, 2.2))]
        [(f.line((hx + a, hy - 3), (hx + a + (3 if v == 0 else a * .8), hy - 7), R5(A)[1], False), f.px(hx + a + (3 if v == 0 else a * .8), hy - 7, R5(B)[3], False)) for a in ((0, 1.6) if v == 0 else (-1.6, 1.6))]
        return f.done()
    return [d(p, 0, 0, i) for i, p in enumerate(SP)] + [d(PA(), v, 0, i) for v, i in ((1, 0), (1, 1), (2, 0), (2, 1))]
def comb(f, h, p, g): [f.ball((h[0] - 2 + i * 1.8, h[1] - 4.4 - (i == 1)), 1.5, 1.7, 'petal_red') for i in range(3)]; f.ball((h[0] + 2.4, h[1] + 3.6), 1.3, 1.9, 'petal_red')
def quiff(c, n=3, l=7, a0=-160):
    return lambda f, h, p, g: [f.plate([(h[0] - 1, h[1] - 2), pol(h, a0 + i * 18 - p['up'] * 10, l + i * .6), (h[0] + 1.2, h[1] - 2.6)], g(None, c), n=(-.1, -.2)) for i in range(n)]
SET = {
    'bramble_hen': bird(rx=8, ry=7, tilt=16, L=5, nk=((3, 5), (4, 8.4)), r=4, bk=(3.4, 1.7), tail=('fan', 10, 170), tailc='A', belly='B', wingc='B', foot='petal_yellow', beakc='petal_yellow', crest=comb, wl=8, nw=(5, 3)),
    'snowcap_penguin': penguin,
    'salt_gull': bird(rx=8, ry=4.8, tilt=16, L=6, nk=((2, 3), (3.6, 5.6)), r=3.8, bk=(5, 1.5), tail=('flat', 7, 178), col='B', tailc='B', belly='B', wingc='A', wtip='coal', foot='C', beakc='C', wl=12, hook=1, nw=(3.8, 3), fl=0, bdr=.6),
    'hollow_owl': owl(True), 'ember_owl': owl(True, lambda f, x, y, hy, p: [f.px(x + a, y + b, 'fire:%d' % c, False) for a, b, c in ((-8, -12, 4), (8, -9, 3), (-9, 3, 3), (9, 4, 4), (0, -22, 3))]),
    'dune_strider': bird(S=80, rx=10, ry=7.4, tilt=8, L=17, nk=((3.4, 6), (4, 13), (6, 19)), r=3.7, bk=(5, 1.5), tail=('plume',), col='B', tailc='C', belly='B', wingc='B', neckc='A', headc='A', foot='A', beakc='cloth_orange', thigh=3.6, lw=1.4, wl=12, nw=(3, 1.8), fl=1, bige=True, wtip='petal_white'),
    'reed_heron': bird(S=80, rx=9, ry=5.6, tilt=34, L=15, nk=((4, 4), (2.6, 10), (4, 15)), r=3.4, bk=(10, 1.4), tail=('flat', 6, 160), belly='cloth_white', wingc='A', neckc='cloth_white', headc='cloth_white', foot='B', beakc='C', wl=13, nw=(2.8, 1.7), crestb=quiff('coal', 2, 8, -176), fl=0),
    'harbor_pelican': bird(S=80, rx=9.4, ry=7, tilt=18, L=6, nk=((4, 4), (2.6, 9), (4.4, 12.6)), r=4, bk=(12, 1.5), bdr=3, tail=('flat', 7, 170), tailc='A', belly='A', wingc='A', wtip='coal', foot='B', beakc='B', pouch='C', wl=13, nw=(4, 2.4), crestb=quiff('A', 2, 6, -170)),
    'steppe_runner': bird(S=80, rx=8.6, ry=5, tilt=20, L=10, nk=((3, 4), (5, 9)), r=3.8, bk=(6, 1.5), tail=('flat', 16, 188), tailc='B', belly='fur_cream', wingc='B', foot='clay', beakc='slate', wl=11, nw=(3.2, 2.4), crest=quiff('B', 3, 7, -165), hook=1),
    'storm_hawk': bird(S=80, rx=8.4, ry=6, tilt=48, L=5.6, nk=((2, 4), (3, 7)), r=4.4, bk=(3.6, 2), tail=('flat', 10, 150), tailc='A', belly='C', wingc='A', wtip='petal_yellow', foot='petal_yellow', beakc='petal_yellow', hook=1, iris='petal_yellow', thigh=3, lw=1.2, wl=15, nw=(5, 3.6), face='petal_yellow'),
    'carrion_bird': bird(S=80, rx=9, ry=6.6, tilt=44, L=7, nk=((4, 3), (7, 6), (8.4, 7)), r=3.6, bk=(4.4, 1.8), tail=('flat', 8, 140), col='B', tailc='B', belly='B', wingc='B', neckc='cloth_pink', headc='cloth_pink', ruff='A', foot='stone_warm', beakc='straw', hook=1, iris='petal_yellow', thigh=3, wl=15, nw=(2.6, 2.2), wtip='coal'),
    'gloom_bat': bat(wing='B', k=1.05), 'soot_bat': bat(col='B', wing='A', one=1, k=1.05), 'cave_bat': bat(wing='B', eye='petal_red', ear='cloth_pink', k=1.1),
    'rime_wisp': wisp('rime'), 'glimmer_wisp': wisp('glimmer'), 'candle_wisp': candle, 'reef_jelly': jelly(False), 'lantern_jelly': jelly(True, 80), 'prism_moth': moth('prism'), 'puff_moth': moth('puff'), 'honey_beetle': bee,
}
if __name__ == '__main__': main(SET, FLY)
