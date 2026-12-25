# 1.10.0: the wild animals on four legs, painted again (see art200_kit.py).
#   python3 art200_beasts.py [names]    install      ... view | looks [names]    /tmp/v.png
from art200_kit import *

def slots(o, K):
    """The colors of each part: 'A', 'B' or 'C' of the look, or a ramp of its own."""
    def g(k, d): v = o.get(k, d); v = K['ABC'.index(v)] if isinstance(v, str) and v in ('A', 'B', 'C') else v; return v
    return g
def head(f, hx, hy, o, g, p, far_ear=True):
    """A head seen from the side: r its size, sn how long the snout is, sd how deep; ears, horns, face marks."""
    A = g('hcol', 'A'); M = g('muz', 'B'); r = o.get('r', 5.); sn = o.get('sn', 6); s0 = o.get('s0', 3.2); s1 = o.get('s1', 2.); dr = o.get('droop', 1.6); j = p['jaw']; e = o.get('ear', 'point'); el = o.get('el', 5.5); back = p['up'] * 1.5 + (3 if p['shut'] else 0); E = g('ecol', 'hcol') if o.get('ecol') else A
    hk = o.get('horn'); H = g('hrn', 'C')
    def ear(x, y, c, n):
        if e == 'point': f.plate([(x - 2.4, y + 1.6), (x - 1.6 - back, y - el + back * .5), (x + 2.2, y + .6)], c, n=(-.1, -.2)); n and f.line((x - .6 - back * .4, y - el * .55 + back * .3), (x + .2, y), g('inn', 'B') + ':1' if isinstance(g('inn', 'B'), str) else 'ink:1')
        if e == 'tuft': f.plate([(x - 2.6, y + 1.6), (x - 1.4 - back, y - el + back * .5), (x + 2.2, y + .6)], c, n=(-.1, -.2)); f.line((x - 1.4 - back, y - el + back * .5), (x - 2.2 - back, y - el - 3 + back * .5), 'ink:1', False)
        if e == 'round': f.ball((x - 1 - back * .5, y - el * .3), el * .5, el * .5, c); n and f.ball((x - .6 - back * .5, y - el * .3), el * .26, el * .26, deep(c), edge=False)
        if e == 'leaf': t = (x - el - back * .6, y - 1.5 + back * .8); f.plate([(x, y - .6), ((x + t[0]) / 2, y - 3), t, ((x + t[0]) / 2, y + 1.8), (x, y + 1.6)], c, n=(-.1, -.2)); n and f.line((x - 1, y + .4), (t[0] + 2, t[1] + .6), 'cloth_pink:1')
        if e == 'droop': f.limb((x, y), (x - 3 - back * .4, y + el * .8), 1.9, 1.5, c)
    top = (hx - r * .25, hy - r * .7)
    if hk == 'antler': antlers(f, (top[0] - 2.6, top[1] + 1), o.get('hl', 16) * .94, deep(H), o.get('tines', 3), deep(g('tips', None)) if o.get('tips') else None)
    if hk == 'ibex': [f.limb(pol((top[0] + 1 - 9.6, top[1] + 2), -8 - i * 17, 10.4), pol((top[0] + 1 - 9.6, top[1] + 2), -8 - (i + 1) * 17, 10.4), 1.8 - i * .22, 1.6 - i * .22, deep(H)) for i in range(6)]
    if hk in ('up', 'lyre'): b = (top[0] + 1, top[1] + 1); f.limb(b, (b[0] + 3.4, b[1] - 1), 1.5, 1.3, deep(H)); f.limb((b[0] + 3.4, b[1] - 1), (b[0] + (4.4 if hk == 'up' else 2.4), b[1] - o.get('hl', 6)), 1.3, .5, deep(H))
    if far_ear and e not in ('droop',): ear(top[0] + 1.6, top[1] + .2, far(E), False)
    # the jaw, then the skull and the snout over it
    if o.get('tuskb'): pass
    f.limb((hx + 1, hy + s0 * .7 + j * .4), (hx + sn - 1, hy + dr + s1 * .7 + j * 1.2), s0 * .75, s1 * .7, M, bias=-.14)
    if j > .5: f.plate([(hx + 2, hy + dr * .4), (hx + sn + 1, hy + dr), (hx + sn - .6, hy + dr + 1.6 + j), (hx + 2, hy + 2 + j * .5)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2', 'cloth_red:2'], edge=False); o.get('fang', 1) and teeth(f, hx + sn - 3, hx + sn, hy + dr + s1 * .5, 2)
    f.ball((hx, hy), r, r * .94, A); f.limb((hx + 1, hy + .3), (hx + sn, hy + dr), s0, s1, g('sncol', 'hcol') if o.get('sncol') else A)
    if o.get('cheek', 1): f.limb((hx + 1.4, hy + s0 * .72), (hx + sn - .6, hy + dr + s1 * .5), s0 * .5, s1 * .55, M, edge=False, bias=.06)
    if o.get('mask'): f.limb((hx - 1, hy - 1), (hx + sn * .55, hy + .2), 2.2, 1.4, g('mask', 'B'), edge=False)
    if o.get('blaze'): f.limb((hx + 1, hy - r * .74), (hx + sn - 1, hy + dr - s1 * .7), .9, .7, g('blaze', 'B'), edge=False)
    nx = hx + sn + s1 * .8; nc = o.get('nose', 'ink:0'); f.px(nx - .4, hy + dr - .9, nc); f.px(nx - .4, hy + dr, nc); nx and f.px(nx - 1.4, hy + dr - .9, nc)
    if j <= .5: f.line((hx + sn * .45, hy + dr + s1 * .45), (hx + sn, hy + dr + s1 * .62), deep(A)[0])
    if o.get('snoutdisc'): f.ball((hx + sn + s1 * .5, hy + dr), 1.5, s1 * 1.06, g('snoutdisc', 'B')); f.px(hx + sn + s1 * .5, hy + dr - .4, 'ink:0')
    if o.get('beard'): f.plate([(hx + 1.6, hy + s0), (hx + 4.6, hy + s0 + .6), (hx + 2, hy + s0 + o['beard'])], g('beardc', 'B'), n=(-.1, .2))
    if o.get('tusk'): [f.limb((hx + sn - a, hy + dr + s1 * .8), (hx + sn - a + 2.2, hy + dr - 2.8 * b), 1.15, .45, 'marble') for a, b in ((3.8, .7), (1.8, 1))]
    if o.get('wool'): [f.ball((hx - r * .5 + a, hy - r * .8 + b), 2.6, 2.3, g('wool', 'A')) for a, b in ((-1.4, 1.4), (.6, -.4), (2.8, .6))]
    aeye(f, hx + o.get('ex', 1.6), hy - o.get('ey', 1.3), p, o.get('iris'), o.get('bige', False))
    if hk == 'antler': antlers(f, (top[0] + 1.8, top[1] + 1), o.get('hl', 16), H, o.get('tines', 3), g('tips', None) if o.get('tips') else None)
    if e != 'none': ear(top[0] - .6, top[1] + .6, E, True)
    if hk == 'ibex': c0 = (top[0] - 9.4, top[1] + 3); [f.limb(pol(c0, -6 - i * 17, 10.6), pol(c0, -6 - (i + 1) * 17, 10.6), 2.1 - i * .24, 1.9 - i * .24, H, edge=i == 0) for i in range(6)]; [f.px(*pol(c0, -16 - i * 24, 10.6), R5(H)[1]) for i in range(3)]
    if hk == 'ram': curl(f, (hx - r * .45, hy - .4), o.get('hl', 5.6), 2.3, H)
    if hk in ('up', 'lyre'): b = (top[0] - .6, top[1] + 1.4); m = (b[0] - 3.6, b[1] - .6) if hk == 'up' else (b[0] - 4.2, b[1] + 1.2); f.limb(b, m, 1.8, 1.6, H); f.limb(m, (m[0] - (.6 if hk == 'up' else -1.4), m[1] - o.get('hl', 6)), 1.6, .5, H)
def headf(f, x, y, o, g, back, st):
    """The same head from the front or the back."""
    A = g('hcol', 'A'); M = g('muz', 'B'); r = o.get('r', 5.); e = o.get('ear', 'point'); el = o.get('el', 5.5); hk = o.get('horn'); H = g('hrn', 'C'); E = g('ecol', 'hcol') if o.get('ecol') else A
    for s in (-1, 1):
        ex, ey = x + s * r * .62, y - r * .62
        if hk == 'antler': antler(f, (x + s * r * .35, y - r * .8), s, o.get('hl', 16), H, o.get('tines', 3), 0, g('tips', None) if o.get('tips') else None)
        if e == 'point' or e == 'tuft': f.plate([(x + s * r * .1, y - r * .7), (x + s * (r * .85 + .6), y - r * .7 - el), (x + s * r * 1.02, y - r * .2)], E, n=(0, -.2)); back or f.line((x + s * r * .62, y - r * .6), (x + s * r * .78, y - r * .7 - el * .5), R5(M)[1]); e == 'tuft' and f.line((x + s * (r * .85 + .6), y - r * .7 - el), (x + s * (r * .85 + 1.4), y - r * .7 - el - 3), 'ink:1', False)
        if e == 'round': f.ball((x + s * r * .8, y - r * .72), el * .5, el * .5, E); back or f.ball((x + s * r * .8, y - r * .66), el * .24, el * .24, deep(E), edge=False)
        if e == 'leaf': t = (x + s * (r + el * .9), y - r * .4); f.plate([(x + s * r * .6, y - r * .7), (x + s * (r + el * .4), y - r * .9 - 1), t, (x + s * (r + el * .4), y - r * .1), (x + s * r * .7, y - r * .2)], E, n=(0, -.2)); back or f.line((x + s * r, y - r * .5), (t[0] - s * 1.6, t[1]), 'cloth_pink:1')
        if e == 'droop': f.limb((x + s * r * .8, y - r * .4), (x + s * (r + 2.4), y + el * .5), 1.9, 1.5, E)
        if hk == 'ibex': f.limb((x + s * 1.8, y - r * .8), (x + s * 3.8, y - r - 6), 1.9, 1.5, H); f.limb((x + s * 3.8, y - r - 6), (x + s * 7, y - r - 9.4), 1.5, .6, H)
    f.ball((x, y), r * 1.02, r, A); s1 = o.get('s1', 2.) * 1.3; dr = o.get('droop', 1.6) + r * .28
    if back: 
        if o.get('mane'): f.ball((x, y + 1), r * 1.1, r * 1.1, g('mane', 'B'))
    else:
        if o.get('mask'): [f.ball((x + s * r * .45, y - .4), r * .42, r * .36, g('mask', 'B'), edge=False) for s in (-1, 1)]
        if o.get('blaze'): f.limb((x, y - r * .7), (x, y + dr), .8, 1.2, g('blaze', 'B'), edge=False)
        ACT[0] and f.ball((x, y + dr + s1 * (.9 if ACT[0] == 'up' else 1.3)), s1 * 1.05, s1 * .9, M, bias=-.1); f.ball((x, y + dr), s1 * 1.25, s1, M if o.get('cheek', 1) else (g('sncol', 'A')), bias=.05); maw(f, x, y + dr + s1 * .45, s1 * .92)
        if o.get('snoutdisc'): f.ball((x, y + dr + .2), s1 * .95, s1 * .72, g('snoutdisc', 'B')); f.px(x - 1.4, y + dr, 'ink:0'); f.px(x + .6, y + dr, 'ink:0')
        else: f.px(x - 1, y + dr - s1 * .5, o.get('nose', 'ink:0')); f.px(x, y + dr - s1 * .5, o.get('nose', 'ink:0')); f.px(x - .5, y + dr + s1 * .2, deep(M)[0])
        for s in (-1, 1):
            q = x + s * r * .5 - .5; f.px(q, y - .8, 'ink:0'); f.px(q, y + .2, R5(o['iris'])[3] if o.get('iris') else 'ink:0'); f.px(q - (s < 0) * 1 + (s > 0) * 0, y - .8, 'ink:0') if o.get('bige') else None; o.get('iris') or f.px(q, y - .8, 'petal_white:4') if o.get('bige') else None
            if o.get('tusk'): f.limb((x + s * s1 * 1.1, y + dr + s1 * .6), (x + s * (s1 * 1.3 + 1.2), y + dr - 2.6), 1.1, .45, 'marble')
        if o.get('beard'): f.plate([(x - 2, y + dr + s1 * .7), (x + 2, y + dr + s1 * .7), (x, y + dr + s1 + o['beard'] * .7)], g('beardc', 'B'), n=(0, .2))
    if o.get('wool'): [f.ball((x + a, y - r * .84 + b), 2.6, 2.2, g('wool', 'A')) for a, b in ((-2.6, .6), (2.6, .6), (0, -.6))]
    for s in (-1, 1):
        if hk == 'ram': curl(f, (x + s * (r + .8), y - .2), o.get('hl', 5.6) * .9, 2.2, H, a0=-120 if s > 0 else -60, turn=s * 400, sx=.86)
        if hk in ('up', 'lyre'): m = (x + s * (r + (3.4 if hk == 'up' else 5)), y - r * (.7 if hk == 'up' else .4)); f.limb((x + s * r * .7, y - r * .62), m, 1.8, 1.6, H); f.limb(m, (m[0] + s * (.4 if hk == 'up' else -1), m[1] - o.get('hl', 6)), 1.6, .5, H)
def tailof(f, b, o, g, p, sw):
    t = o.get('tail', 'stub'); A = g('tcol', 'A'); s = sw * 2 - p['hit'] * 3; l = o.get('tl', 9)
    if t == 'brush': m = (b[0] - l * .6, b[1] + 1.4 + s); e = (b[0] - l * 1.2, b[1] - 1.5 + s * 1.4 - p['up'] * 2); f.limb(b, m, 1.8, o.get('tw', 3.4), A); f.limb(m, e, o.get('tw', 3.4), 1.6, A); f.ball((e[0] + .3, e[1]), 2.0, 1.8, g('tip', 'B'), edge=False); f.limb(e, (e[0] - 1.8, e[1] - .8), 1.6, .6, g('tip', 'B'), edge=False)
    if t == 'long': m = (b[0] - l * .5, b[1] + 4 + s); e = (b[0] - l, b[1] + 1 + s * 1.6); f.limb(b, m, 1.7, 1.4, A); f.limb(m, e, 1.4, 1.2, A); f.ball(e, 1.5, 1.4, g('tip', 'B'), edge=False)
    if t == 'tuft': m = (b[0] - 3, b[1] + l * .55 + s * .4); e = (b[0] - 3.4 - s * .4, b[1] + l + s * .3); f.limb(b, m, 1.1, .9, A); f.limb(m, e, .9, .9, A); f.plate([(e[0] - 1.8, e[1]), (e[0] + 1.6, e[1] - .4), (e[0] + .2, e[1] + 4.4)], g('tip', 'B'), n=(-.1, .2))
    if t == 'none': return
    if t == 'stub': f.limb(b, (b[0] - 2.4, b[1] - 1 + s * .5), 2, 1.3, A)
    if t == 'puff': f.ball((b[0] - 1.4, b[1] - .6 + s * .4), 2.6, 2.4, g('tip', 'B'))
    if t == 'deer': f.plate([(b[0] + 1, b[1] - 1.8), (b[0] - 3.6, b[1] - .4 + s * .5 - p['up'] * 2), (b[0] - 2.4, b[1] + 4 + s * .4), (b[0] + 1, b[1] + 2.4)], A, n=(-.2, 0)); f.line((b[0] - 2.4, b[1] + 1.4), (b[0] - 1.6, b[1] + 3.2), R5(g('tip', 'B'))[4])
    if t == 'curl': f.limb(b, (b[0] - 2.6, b[1] - 2.4 + s * .4), 1, .8, A); f.limb((b[0] - 2.6, b[1] - 2.4 + s * .4), (b[0] - 1, b[1] - 4.6 + s * .4), .8, .7, A); f.plate([(b[0] - 1.8, b[1] - 5.6), (b[0] + 1.4, b[1] - 6.4), (b[0] - .2, b[1] - 3.6)], deep(A))
    if t == 'horse': m = (b[0] - 5, b[1] + 3 + s); f.limb(b, m, 2.2, 2.8, g('tip', 'B')); f.limb(m, (b[0] - 6.4 - s, b[1] + l + 4), 2.8, .8, g('tip', 'B'))
    if t == 'fire': f.limb(b, (b[0] - 5, b[1] - 3 + s), 2, 1.6, A); flame(f, (b[0] - 6, b[1] - 4 + s), 5.4, sw)
def beast(**o):
    """An animal on four legs: L its legs, ln half its length, hb and cb how deep it is behind and before, neck where the head sits from the chest."""
    S = o.get('S', 64); L_ = o['L']; ln = o['ln']; hb = o['hb']; cb = o['cb']; nx, ny = o['neck']; th = o.get('th', 1.); nt = o.get('nt', .62)
    def side(p, K):
        g = slots(o, K); f = figs(S); A = R5(g('col', 'A')); LG = R5(g('leg', 'A')); ft = g('foot', 'ink'); hoof = o.get('hoof', 0)
        x = 32 + p['dx'] * .7 + o.get('cx', 0); y = G - L_ - min(hb, cb) * .5 + p['bob'] * .8 + p['up'] * 1.4 - p['hit']; ra = (x - ln, y + (1 if not p['hit'] else -1) - o.get('rise', 0)); rf = (x + ln, y - o.get('hump', 0) + p['up'] * 2)
        ph = LEGS[p['ph']] if p['ph'] is not None else ((1.6, 0), (-.8, 0)); stp = o.get('step', 1.); st = p['hit'] * 5; cr = p['up'] * 1.6
        def leg(at, q, c, hind, fr):
            t = (at[0], at[1] + (hb if hind else cb) * .2); q = (q[0] * stp, q[1]); foot = (at[0] + q[0] + (-st if hind else st) + (-.6 if hind else cr), G - 2.2 - q[1]); l = max(4, foot[1] - t[1])
            if hind: k = (t[0] + (foot[0] - t[0]) * .3 + 1.8 * th, t[1] + l * .42); h = (foot[0] - 1.6 * th, foot[1] - l * .32); f.limb(t, k, hb * .56, 2.7 * th, c, edge=False, bias=.05); f.limb(k, h, 2.4 * th, 1.6 * th, c); f.limb(h, (foot[0], foot[1] - .4), 1.55 * th, 1.4 * th, fr)
            else: k = (t[0] + (foot[0] - t[0]) * .5 + (1.0 if q[1] or p['up'] else .2), t[1] + l * .52); f.limb(t, k, cb * .42, 2.0 * th, c, edge=False, bias=.05); f.limb(k, (foot[0], foot[1] - .4), 1.8 * th, 1.4 * th, fr)
            if hoof: f.plate([(foot[0] - 1.7 * th, foot[1] - 1.6), (foot[0] + 1.5 * th, foot[1] - 1.6), (foot[0] + 2.2 * th, foot[1] + 1.2), (foot[0] - 1.9 * th, foot[1] + 1.2)], ft, n=(.1, -.1))
            else: f.ball((foot[0] + .9, foot[1]), 2.3 * th, 1.45 * min(1.2, th), ft if o.get('foot') else fr, cut=lambda u, v: v < 1.3)
        fl = far(A); flg = far(LG); leg((ra[0] + 2.4, ra[1] - .4), ph[1], fl, True, flg); leg((rf[0] - 2, rf[1] + .4 + o.get('hump', 0)), ph[0], fl, False, flg)
        tailof(f, (ra[0] - hb * .8, ra[1] - hb * .3), o, g, p, p['sw'])
        o.get('wing') and o['wing'](f, (x, y), rf, p, g, True)
        f.limb((ra[0], ra[1]), (rf[0], rf[1]), hb, cb, A); f.limb((ra[0] + 1, ra[1] + 1), (rf[0] - 1, y + cb * .16), hb * .86, cb * .84, A, edge=False)
        if o.get('belly'): f.limb((ra[0] + 2, ra[1] + hb * .84), ((ra[0] + rf[0]) / 2, y + cb * .8), .7, cb * .22, g('belly', 'B'), edge=False, bias=.1); f.limb(((ra[0] + rf[0]) / 2, y + cb * .8), (rf[0] + 3, y + cb * .5), cb * .22, cb * .26, g('belly', 'B'), edge=False, bias=.1)
        o.get('fur', 1) and fur(f, ra, rf, hb, cb, A, o.get('fur', 1))
        o.get('coat') and o['coat'](f, ra, rf, p, g, o)
        leg(ra, ph[0], A, True, LG); leg((rf[0] + .6, rf[1] + .6 + o.get('hump', 0)), ph[1], A, False, LG)
        hx, hy = rf[0] + nx + p['hit'] * 2 - p['up'] * 1.6, rf[1] - ny + p['up'] * 3.4 + p['hit'] * 1.6 + (2 if p['shut'] else 0) + (.6 if p['ph'] in (1, 3) else 0)
        f.limb((rf[0] + .6, rf[1] - cb * .1), (hx - 1, hy + 1), cb * nt, o.get('r', 5.) * .74, A, edge=False); o.get('fur', 1) and fur(f, (rf[0] - 1, rf[1] - 2), (hx, hy + 2), 2, 2, A, 1.2, 5); o.get('bib') and f.limb((rf[0] + cb * .56, rf[1] + 2), (hx + .6, hy + 3), cb * .36, 2.2, g('bib', 'B'), edge=False)
        o.get('mane_') and o['mane_'](f, ra, rf, (hx, hy), p, g, o); o.get('wing') and o['wing'](f, (x, y), rf, p, g, False)
        head(f, hx, hy, o, g, p); o.get('over') and o['over'](f, ra, rf, (hx, hy), p, g, o); return f.done()
    def front(back, s0, K):
        g = slots(o, K); f = figs(S); A = R5(g('col', 'A')); LG = R5(g('leg', 'A')); ft = g('foot', 'ink'); hoof = o.get('hoof', 0); x = 32; B = max(hb, cb) * .96; y = G - L_ - B * .42; bob = (.6 if s0 > 0 else 0) + YY(-1.4, 1.2); ot = dict(P()); ot['sw'] = s0
        # 1.17.0: the rest of the animal, behind: its far end lies higher in the picture (we look down on it), with the far legs under it. It was a ball on two legs
        D = o.get('deep', ln * .46); fl_ = far(A); fg_ = far(LG); w2 = (hb if not back else cb) * .92; yb = y - D + (1 if not back else -o.get('hump', 0) * .4)
        for s in (-1, 1):
            q2 = (x + s * (w2 * .74 if L_ < 9 else B * .55 + 2.3 * th), G - 2.2 - D * (.72 if L_ < 9 else .5) - (1.4 if s == -s0 else 0)); f.limb((x + s * w2 * .6, yb + 1), q2, 2.2 * th, 1.4 * th, fg_); f.limb((q2[0], q2[1]), (q2[0] + .1, q2[1] + .8), 1.5 * th, 1.5 * th, ft if hoof or o.get('foot') else fg_, edge=False)
        f.ball((x, yb), w2 * 1.0, w2 * .94, A); f.limb((x, yb), (x, y - 1), w2 * .98, B * .98, A, edge=False)
        for s in (-1, 1):
            lf = ({'up': min(7, L_ * .7), 'hit': 0}.get(ACT[0], 2.2)) if s == s0 else 0; q = (x + s * B * .55, G - 2.2 - lf); f.limb((x + s * B * .5, y + 1), q, 2.4 * th, 1.5 * th, LG); f.plate([(q[0] - 1.8 * th, q[1] - 1.4), (q[0] + 1.8 * th, q[1] - 1.4), (q[0] + 2 * th, q[1] + 1.2), (q[0] - 2 * th, q[1] + 1.2)], ft) if hoof else f.ball(q, 2.3 * th, 1.5, ft if o.get('foot') else LG, cut=lambda u, v: v < 1.3)
        o.get('wingf') and o['wingf'](f, x, y, s0, g, back)
        not back and o.get('tail') == 'brush' and (f.limb((x + s0 * 4, y + 2), (x + s0 * 9, y - 1), 2.4, o.get('tw', 3.4), g('tcol', 'A')), f.limb((x + s0 * 9, y - 1), (x + s0 * 11, y - 5), o.get('tw', 3.4), 1.2, g('tip', 'B'))); f.ball((x, y + bob * .4), B * 1.04, B, A); o.get('fur', 1) and fur(f, (x, y), (x, y), B, B, A, .9); hy = y - ny * (.72 if not back else .9) - (cb * .16 if not back else D * .8) + bob + YY(-2.4, 3.6 if not back else 1.6); hy = min(hy, y - 1) if ACT[0] != 'hit' else min(hy, y + 2)
        if back:
            f.limb((x, yb - w2 * .2), (x, hy + 1), cb * nt, o.get('r', 5.) * .78, A); headf(f, x, hy, o, g, True, s0); o.get('manef') and o['manef'](f, x, y - D * .8, hy, s0, g, o, True); f.limb((x, yb + w2 * .15), (x, y), w2 * .96, B * .96, A, edge=False); f.ball((x, y + 1), B * .96, B * .92, A, edge=False); o.get('coatf') and o['coatf'](f, x, y, B, s0, g, o, True)
            t = dict(o); q = o.get('tail', 'stub'); T_ = g('tcol', 'A'); yy = y - B * .2
            if q in ('brush',): f.limb((x, yy), (x + s0 * 1.6, yy + 5), 2, o.get('tw', 3.4), T_); f.limb((x + s0 * 1.6, yy + 5), (x + s0 * 2.6, yy + 10), o.get('tw', 3.4) * .9, 1.4, g('tip', 'B'))
            elif q in ('long', 'tuft', 'horse', 'curl'): f.limb((x, yy), (x + s0 * 1.4, yy + 6), 1.4, 1.2, T_); q != 'curl' and f.ball((x + s0 * 1.6, yy + 7.6), 1.8, 2.4, g('tip', 'B'))
            elif q == 'fire': flame(f, (x, yy + 1), 6, s0)
            else: f.ball((x + s0 * .4, yy + 1), 2.4, 2.4, g('tip', 'B') if q in ('puff', 'deer') else T_)
        else:
            o.get('bib') and f.ball((x, y + 1), B * .5, B * .66, g('bib', 'B'), edge=False); o.get('coatf') and o['coatf'](f, x, y, B, s0, g, o, False); f.limb((x, y - B * .3), (x, hy), cb * nt, o.get('r', 5.) * .8, A); o.get('manef') and o['manef'](f, x, y, hy, s0, g, o, False); headf(f, x, hy, o, g, False, s0)
        return f.done()
    return lambda K: frames_of(lambda p: side(p, K), lambda b, s: front(b, s, K))

# ---- coats, manes and what grows on them
def spots(f, ra, rf, p, g, o): [f.ball((ra[0] + a, ra[1] + b), 1.3, 1.05, g('spot', 'B'), edge=False, bias=.2) for a, b in ((-3, -3.4), (1, -1), (4, -4.4), (8, -2), (11, -5), (-1, 2), (6, .8), (14, -3))]
def stripes(c='B', n=4, l=6):
    def d(f, ra, rf, p, g, o): [f.limb((ra[0] - 1 + i * (rf[0] - ra[0] + 2) / (n - 1), ra[1] - o['hb'] * .9 - (o.get('hump', 0) * i / (n - 1))), (ra[0] + i * (rf[0] - ra[0] + 2) / (n - 1) - 1.4, ra[1] - o['hb'] * .9 + l + (i % 2) * 1.4), 1.0, .5, g(None, c), edge=False) for i in range(n)]
    return d
def saddle(f, ra, rf, p, g, o): f.limb((ra[0], ra[1] - o['hb'] * .56), (rf[0], rf[1] - o['cb'] * .5), o['hb'] * .4, o['cb'] * .46, g('sad', 'B'), edge=False)
def wool(c='A', k=1.):
    def d(f, ra, rf, p, g, o):
        W_ = g(None, c); n = 4
        for i in range(n): u = i / (n - 1); q = (ra[0] - 2 + (rf[0] - ra[0] + 4) * u, ra[1] + (rf[1] - ra[1]) * u); f.ball((q[0], q[1] + o['hb'] * .42), 4 * k, 3.4 * k, W_)
        for i in range(n): u = i / (n - 1); q = (ra[0] - 3 + (rf[0] - ra[0] + 6) * u, ra[1] + (rf[1] - ra[1]) * u); f.ball((q[0], q[1] - o['hb'] * .5 - (1.4 if 0 < i < n - 1 else 0)), 4 * k, 3.6 * k, W_)
        for i in range(3): u = (i + .5) / 3; f.ball((ra[0] + (rf[0] - ra[0]) * u, ra[1] + (rf[1] - ra[1]) * u - .6), 3.8 * k, 3.4 * k, W_)
    return d
def woolf(c='A', k=1.):
    def d(f, x, y, B, st, g, o, back): [f.ball((x + math.cos(a) * B * .66, y + math.sin(a) * B * .66), 3.8 * k, 3.4 * k, g(None, c)) for a in [i * math.pi / 3.5 for i in range(7)]]; f.ball((x, y), 4.4 * k, 4 * k, g(None, c))
    return d
def shag(c='A', l=6, n=8):
    def d(f, ra, rf, p, g, o): fringe(f, (ra[0] - 3, ra[1] + o['hb'] * .5), (rf[0] + 3, rf[1] + o['cb'] * .62 + o.get('hump', 0) * .6), n, l, deep(g(None, c)), p['sw']); fringe(f, (ra[0] - 1, ra[1] - o['hb'] * .1), (rf[0] + 4, rf[1] + o['cb'] * .1), n - 1, l * .9, g(None, c), p['sw'])
    return d
def shagf(c='A', l=6):
    def d(f, x, y, B, st, g, o, back): fringe(f, (x - B * .8, y + B * .5), (x + B * .8, y + B * .5), 6, l, deep(g(None, c)), st); fringe(f, (x - B * .7, y), (x + B * .7, y), 5, l, g(None, c), st)
    return d
def ruff(c='A', r=1.):
    def d(f, ra, rf, h, p, g, o):
        for i in range(5): u = i / 4; q = (h[0] - 3 + (rf[0] - h[0] + 2) * u, h[1] + 1 + (rf[1] - h[1] + 4) * u); f.plate([(q[0] + 2.6, q[1] - 3 * r), (q[0] - 4.4 * r, q[1] - .4 - p['up'] * 2), (q[0] - 1.6, q[1] + 2.8 * r), (q[0] + 3.4, q[1] + 3 * r)], g(None, c), n=(-.2, -.1))
    return d
def rufff(c='A', r=1.):
    def d(f, x, y, hy, st, g, o, back):
        for i in range(7): a = 150 + 240 * i / 6 + 180; q = pol((x, hy + 1), a, o.get('r', 5) * .9); f.plate([pol(q, a - 90, 2.4), pol(q, a, 4.2 * r), pol(q, a + 90, 2.4)], g(None, c), n=(0, -.1))
    return d
def bristle(c='B', h=5, n=8):
    def d(f, ra, rf, hd, p, g, o):
        for i in range(n): u = i / (n - 1); x = hd[0] - 4 + (ra[0] - hd[0] + 2) * u; y = (hd[1] - 2) * (1 - u) + (ra[1] - o['hb'] * .7) * u - math.sin(u * 3) * o.get('hump', 0) * .5; f.plate([(x - 2, y + 2), (x - 3.4 + p['hit'], y - h * (1 - .5 * u) - p['up'] * 1.6), (x + 2.2, y + 1.4)], g(None, c), n=(-.1, -.2))
    return d
def bristlef(c='B', h=5):
    def d(f, x, y, hy, st, g, o, back): [f.plate([(x + a - 1.8, hy - 2), (x + a * 1.2, hy - o.get('r', 5) - h * (1 - abs(a) / 8)), (x + a + 1.8, hy - 2)], g(None, c), n=(0, -.2)) for a in (-4, 4, -2, 2, 0)]
    return d
def moss(c='B', bloom=None):
    """Moss along the back, with leaves standing up in it."""
    def d(f, ra, rf, hd, p, g, o):
        for i in range(5): u = i / 4; q = (ra[0] - 1 + (rf[0] - ra[0] + 1) * u, ra[1] - o['hb'] * .82 + (rf[1] - o['cb'] * .86 - ra[1] + o['hb'] * .82) * u); f.ball(q, 3.2, 2.1, g(None, c), edge=i == 0); i % 2 and f.limb(q, (q[0] - 1 + p['sw'] * .4, q[1] - 4.6), .7, .5, g(None, c)); i % 2 and bloom and f.ball((q[0] - 1 + p['sw'] * .4, q[1] - 5.2), 1.9, 1.7, g(None, bloom))
    return d
def mossf(c='B', bloom=None):
    def d(f, x, y, B, st, g, o, back): [f.ball((x + a, y - B * .76 + abs(a) * .3), 3.2, 2.2, g(None, c), edge=False) for a in (-4, 0, 4)] if back else None; back and bloom and [f.ball((x + a, y - B * .76 - 3), 1.9, 1.7, g(None, bloom)) for a in (-3, 3)]
    return d
def cracks(f, ra, rf, p, g, o): [(f.line((ra[0] + a, ra[1] + b), (ra[0] + a + 3, ra[1] + b + d), R5(g(None, 'B'))[3]), f.px(ra[0] + a + 1.5, ra[1] + b + d * .5, R5(g(None, 'B'))[4])) for a, b, d in ((-3, -3, 3), (3, 0, -3), (8, -3, 4), (13, 0, -3))]
def cracksf(f, x, y, B, st, g, o, back): [f.line((x + a, y + b), (x + a + 3, y + b + d), R5(g(None, 'B'))[3]) for a, b, d in ((-4, -2, 3), (1, 1, -3))]
def crystals(c='C'):
    def d(f, ra, rf, hd, p, g, o): [spire(f, (ra[0] + a, ra[1] - o['hb'] * .7), t, l, w, g(None, c)) for a, t, l, w in ((-1, -118, 6, 1.7), (4, -98, 8.6, 2.1), (9, -80, 6.4, 1.7))]
    return d
FOX = dict(L=9, ln=6.6, hb=4.6, cb=5, neck=(6, 5.4), r=5.2, sn=6, s0=2.8, s1=1.4, droop=1.4, el=6.4, tail='brush', tl=11, tw=3.9, tip='B', belly='B', bib='B', muz='B', leg='C', foot='C', th=.86, bige=True)
WOLF = dict(L=11, ln=8.4, hb=5.4, cb=6.6, neck=(7.6, 6.4), r=5.2, sn=7.4, s0=3.2, s1=1.9, droop=1.4, el=5.8, tail='brush', tl=11, tw=3.7, hump=1.2, iris='petal_yellow')
RAM = dict(L=9.6, ln=6.8, hb=6, cb=6.4, neck=(6.8, 4.8), r=4.6, sn=5, s0=3, s1=2.1, droop=2.4, horn='ram', hoof=1, tail='stub', ear='droop', el=4, hump=.6)
STAG = dict(S=80, L=15, ln=8.2, hb=5.8, cb=6.6, neck=(7, 14.6), r=4.7, sn=7, s0=3, s1=1.7, droop=2, ear='leaf', el=6, horn='antler', hoof=1, tail='deer', nt=.6, th=.94, bige=True)
SET = {
    'burrow_fox': beast(**FOX), 'thorn_fox': beast(**{**FOX, 'col': 'B', 'hcol': 'B', 'muz': 'A', 'belly': 'A', 'bib': 'A', 'tip': 'A', 'tcol': 'B', 'leg': 'bark_dark', 'foot': 'bark_dark', 'mane_': lambda f, ra, rf, h, p, g, o: [(f.limb((ra[0] - 1 + i * 4.4, ra[1] - 4), (ra[0] - 2.6 + i * 4.4, ra[1] - 8.6 - (i % 2)), .9, .5, 'leaf_dark'), f.plate([(ra[0] + i * 4.4 - 2, ra[1] - 5.4), (ra[0] + i * 4.4 + 2.4, ra[1] - 7.4), (ra[0] + i * 4.4 + 1.4, ra[1] - 4)], 'leaf', n=(-.1, -.3))) for i in range(4)]}),
    'moss_wolf': beast(**WOLF, tip='B', belly='C', bib='C', muz='C', mane_=lambda *a: (ruff('B')(*a), moss('leaf')(*a)), manef=rufff('B'), coatf=mossf('leaf')),
    'ash_hound': beast(**{**WOLF, 'iris': 'fire', 'tail': 'fire', 'el': 7, 'th': .92, 'hb': 4.8}, muz='A', cheek=0, coat=cracks, coatf=cracksf, mane_=lambda f, ra, rf, h, p, g, o: [flame(f, (h[0] - 5 - i * 4.2, h[1] - 1 + i * 2.2), 4.4 - i * .6, p['sw'] + i) for i in range(3)], manef=lambda f, x, y, hy, st, g, o, back: [flame(f, (x + a, hy - 3), 4, st) for a in (-3, 3)]),
    'dust_jackal': beast(**{**WOLF, 'L': 11.4, 'ln': 7.4, 'hb': 4.5, 'cb': 5.4, 'r': 4.6, 'el': 8, 'sn': 7, 's0': 2.6, 's1': 1.4, 'tw': 3, 'th': .84, 'iris': None}, bige=True, col='B', hcol='B', tcol='B', leg='B', tip='A', sad='A', coat=saddle, muz='C', belly='C', bib='C'),
    'frost_lynx': beast(L=10.4, ln=7.8, hb=5.6, cb=6, neck=(6.8, 5.4), r=5.6, sn=3.8, s0=3, s1=2.2, droop=1.8, ear='tuft', el=6, tail='stub', th=1.08, iris='magic_teal', muz='petal_white', belly='petal_white', bib='petal_white', spot='C', coat=spots, rise=1.4, mane_=lambda f, ra, rf, h, p, g, o: [f.plate([(h[0] - 1, h[1] + a), (h[0] - 3.4, h[1] + a + 5), (h[0] + 2, h[1] + a + 2)], g(None, 'A'), n=(-.1, .2)) for a in (1, 3)]),
    'laughing_hyena': beast(**{**WOLF, 'hb': 4.8, 'cb': 6.8, 'hump': 3.4, 'neck': (7.4, 5.4), 'r': 5.2, 'sn': 6.4, 's0': 3.4, 's1': 2.6, 'ear': 'round', 'el': 6, 'tail': 'long', 'tl': 7, 'iris': 'petal_yellow'}, spot='B', coat=spots, muz='B', sncol='B', tip='B', mane_=bristle('B', 5, 8), manef=bristlef('B', 5), foot='B'),
    'thistle_boar': beast(S=80, cx=-2, L=8.4, ln=8.6, hb=7, cb=8.2, neck=(8.2, 2.2), r=6.2, sn=8.4, s0=4.4, s1=2.6, droop=3, el=5, tail='curl', tusk=1, snoutdisc='cloth_pink', hoof=1, hump=2, muz='A', cheek=0, th=1.1, iris='fire', mane_=lambda *a: (bristle('A', 4, 7)(*a), moss('B', 'C')(*a)), manef=bristlef('A', 4), coatf=mossf('B', 'C')),
    'harvest_boar': beast(S=80, cx=-2, L=7.8, ln=9, hb=7.4, cb=8.2, neck=(8.2, 1.4), r=6.2, sn=8, s0=4.4, s1=2.7, droop=3, ear='droop', el=5, tail='curl', tusk=1, snoutdisc='cloth_pink', hoof=1, hump=1.6, muz='A', cheek=0, th=1.1, belly='B', mane_=lambda *a: (bristle('C', 4, 7)(*a), [f_leaf(a[0], (a[1][0] + 2 + i * 5, a[1][1] - 6.4 - (i % 2)), i) for i in range(4)]), manef=bristlef('C', 4)),
    'pasture_ram': beast(**{**RAM, 'fur': 0, 'hb': 6.6, 'cb': 6.8}, wool='A', hcol='B', muz='B', leg='B', hrn='C', cheek=0, coat=wool('A'), coatf=woolf('A'), tcol='A'),
    'quartz_ram': beast(**RAM, fur=0, hrn='C', muz='B', leg='A', coat=wool('B', .9), coatf=woolf('B', .9), mane_=crystals('B'), cheek=0),
    'thunder_ram': beast(**{**RAM, 'fur': 0, 'hb': 6.6, 'cb': 7}, col='B', wool='B', hcol='A', muz='A', leg='A', hrn='C', cheek=0, coat=wool('B'), coatf=woolf('B'), tcol='B', iris='petal_yellow', over=lambda f, ra, rf, h, p, g, o: [f.line((ra[0] + a, ra[1] + b), (ra[0] + a + c, ra[1] + b + d), 'petal_yellow:4') for a, b, c, d in ((2, -4, 2, 3), (4, -1, -2, 1), (2, 0, 2, 3), (9, -5, 2, 3), (11, -2, -2, 1), (9, -1, 2, 3))]),
    'mesa_ram': beast(**{**RAM, 'horn': 'ibex', 'L': 11.4, 'hb': 5.2, 'cb': 5.8, 'neck': (6.4, 7.6), 'ear': 'leaf', 'el': 4.4}, hrn='bark_dark', muz='C', belly='C', beard=5, beardc='C', sad='B', coat=saddle, tail_='deer', bige=True),
    'clover_stag': beast(**STAG, muz='fur_cream', belly='fur_cream', tip='petal_white', hrn='C', foot='bark_dark', spot='petal_white', coat=spots, bib='A', col='B', hcol='B', leg='B', tcol='B'  , tips='leaf'),
    'winter_elk': beast(**{**STAG, 'hb': 7, 'cb': 8, 'ln': 9, 'hl': 19, 'tines': 4, 'neck': (7.6, 13), 's1': 2.2, 'r': 5}, muz='C', belly='C', tip='petal_white', hrn='petal_white', foot='coal', mane_=lambda f, ra, rf, h, p, g, o: fringe(f, (rf[0] + 2, rf[1] - 6), (h[0] - 2, h[1] + 5), 4, 6, g(None, 'C'), p['sw']), over=lambda f, ra, rf, h, p, g, o: f.limb((ra[0] - 2, ra[1] - 5.6), (rf[0] + 1, rf[1] - 6.6), 1.6, 1.8, 'petal_white', edge=False)),
    'star_stag': beast(**{**STAG, 'hl': 18, 'tail': 'horse', 'tl': 10}, muz='A', cheek=0, tip='B', hrn='C', foot='C', iris='magic_violet', mane_=lambda f, ra, rf, h, p, g, o: [f.plate([(h[0] - 1 - i * 1.5, h[1] - 3 + i * 3.6), (h[0] - 8 - i + p['sw'], h[1] + i * 3.6), (h[0] - 2 - i * 1.6, h[1] + 3 + i * 3.6)], g(None, 'B'), n=(-.2, 0)) for i in range(4)], over=lambda f, ra, rf, h, p, g, o: [(f.px(ra[0] + a, ra[1] + b, R5(g(None, 'B'))[3]), f.px(ra[0] + a + 1, ra[1] + b, R5(g(None, 'B'))[2]), f.px(ra[0] + a, ra[1] + b + 1, R5(g(None, 'B'))[2])) for a, b in ((-2, -2), (3, 1), (7, -3), (12, 0), (2, -5))], tips='magic_violet'),
    'maple_stag': beast(**{**STAG, 'hl': 16}, muz='C', belly='C', tip='C', hrn='bark_dark', tips='B', foot='bark_dark', bib='A', manef=rufff('B', .8), mane_=lambda f, ra, rf, h, p, g, o: [leafy(f, (h[0] - 2 - i * 1.4, h[1] + 5 + i * 3.4), g(None, 'B'), .62, 4) for i in range(2)]),
    'elder_bear': beast(S=80, L=9.6, ln=10.4, hb=9.4, cb=10.2, neck=(10.6, 3), r=7.6, sn=7.4, s0=4.4, s1=3.1, droop=2.8, ear='round', el=6, tail='stub', th=1.7, hump=2, muz='B', nose='ink:0', foot='A', iris='petal_yellow', mane_=moss('leaf', 'petal_yellow'), coatf=mossf('leaf', 'petal_yellow')),
    'woolly_yak': beast(S=80, L=10.4, ln=10, hb=9, cb=10.4, neck=(11, 1.6), r=6.4, sn=6.4, s0=4.4, s1=3.4, droop=3.4, ear='droop', el=5, horn='lyre', hl=9, tail='horse', tl=6, hoof=1, hump=3.4, th=1.2, hrn='C', col='B', hcol='B', muz='A', leg='B', tip='A', coat=shag('A', 8, 9), coatf=shagf('A', 8), beard=5, beardc='A', mane_=lambda f, ra, rf, h, p, g, o: fringe(f, (h[0] - 5, h[1] - 5), (h[0] + 2, h[1] - 5.4), 4, 5, g(None, 'A'), p['sw'])),
    'plains_bison': beast(S=80, L=10.6, ln=10, hb=7.6, cb=11, neck=(10.4, -1), r=6.8, sn=6.4, s0=4.8, s1=3.4, droop=3.4, ear='droop', el=4, horn='up', hl=5, tail='tuft', tl=8, hoof=1, hump=5.4, th=1.1, hrn='C', col='B', hcol='A', muz='A', cheek=0, leg='A', tip='A', beard=8, beardc='A', coat=lambda f, ra, rf, p, g, o: (f.ball((rf[0] - .6, rf[1] - 1), 10, 11.4, g(None, 'A'), bias=-.03), fringe(f, (rf[0] - 7, rf[1] + 6), (rf[0] + 6, rf[1] + 9), 5, 6, g(None, 'A'), p['sw'])), coatf=shagf('A', 7), mane_=lambda f, ra, rf, h, p, g, o: [f.ball((h[0] - 3 + a, h[1] - 5 + b), 3.4, 3, g(None, 'A')) for a, b in ((-2, 2), (1, 0), (3.6, 1.6))]),
}
def f_leaf(f, at, i): f.plate([(at[0] - 2.4, at[1] + 1.4), (at[0] - 1, at[1] - 2.4), (at[0] + 2.8, at[1] - 1.6), (at[0] + 1.6, at[1] + 1.8)], ('leaf_autumn', 'cloth_orange', 'leaf_red', 'leaf_autumn')[i], n=(-.1, -.3))
if __name__ == '__main__': main(SET)
