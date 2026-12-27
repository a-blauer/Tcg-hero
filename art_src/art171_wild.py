# 1.7.0: the wild creatures that stand on two legs (golems, plant folk, the scarecrow, the knight...), painted again with the kit the enemies
# are painted with. Each keeps its five looks (the rows of its sheet), in the colors its cards show.
#   python3 art171_wild.py [names]     install       python3 art171_wild.py view [names]     /tmp/wild.png
import sys
import art171_beasts as BE
from art171_beasts import *
def R5(r): return [r + ':%d' % round(i * (len(RAMPS[r]) - 1) / 4) for i in range(5)] if isinstance(r, str) and ':' not in r else r
def far(c): c = R5(c); return [c[i] for i in (0, 0, 1, 2, 2)]
def deep(c): c = R5(c); return [c[i] for i in (0, 0, 1, 1, 2)]
GOLD = R5('gold')

# ------------------------------------------------------------------ on two legs, with hands
def walker(p, o, v=0, st=0):
    """o: leg, tor (how long), rl, rt, ra (how thick), arm (how long), cols: leg, tor, arm, foot, hand; draw: head(f, at, p, v), deco(f, hip, ch, p, v), hold(f, hand, angle, p, v), cape(...)."""
    f = fig(); lg, tr, al = o['leg'], o['tor'], o['arm']; y = G - lg - 2 + (p['bob'] if p else 0); rl, rt, ra = o['rl'], o['rt'], o['ra']; cl, ct, ca, cf, ch_ = o['cl'], o['ct'], o['ca'], o['cf'], o['ch']; sp_ = o.get('hipw', 2.6); sw_ = o.get('shw', rt * .9)
    if v:
        x = 32
        for s in (-1, 1): lf = 2.4 if s == st else 0; f.limb((x + s * sp_, y), (x + s * (sp_ + .6), G - 2.6 - lf), rl, rl * .86, cl); f.ball((x + s * (sp_ + .8), G - 2 - lf), rl * 1.25, rl * .8, cf, cut=lambda u, w: w < 1.4)
        ch = (x, y - tr); v == 1 and o.get('cape') and o['cape'](f, (x, y), ch, p, v)
        AT = ACT[0]      # 1.17.0: both arms up, then both brought down before it
        def arms_():
            for s in (-1, 1): sh = (x + s * sw_, ch[1] + rt * .2); h = (x + s * (sw_ + 2.6), ch[1] - al * .82) if AT == 'up' else ((x + s * sw_ * .42, ch[1] + al * .92) if v == 1 else (x + s * (sw_ + 2.2), ch[1] - al * .3)); e = knee(sh, h, al * .56, al * .56, s if AT == 'up' else -s); s > 0 and v == 2 and o.get('hold') and o['hold'](f, h, -80, p, v); f.limb(sh, e, ra * 1.1, ra, ca); f.limb(e, h, ra, ra * .9, ca); f.ball(h, ra * 1.3, ra * 1.25, ch_); s < 0 and v == 1 and o.get('hold') and o['hold'](f, h, -100 if AT == 'up' else 70, p, v)
        if AT and (AT == 'up' or v == 2): arms_()
        for s in ((-1, 1) if not AT else ()): sh = (x + s * sw_, ch[1] + rt * .2); h = (x + s * (sw_ + 2.4), ch[1] + al * .95 + s * st * 1.2); e = ((sh[0] + h[0]) / 2 + s * 1.6, (sh[1] + h[1]) / 2); s > 0 and v == 2 and o.get('hold') and o['hold'](f, h, -70, p, v); f.limb(sh, e, ra * 1.1, ra, ca); f.limb(e, h, ra, ra * .9, ca); f.ball(h, ra * 1.25, ra * 1.2, ch_); s < 0 and v == 1 and o.get('hold') and o['hold'](f, h, -110, p, v)
        f.limb((x, y), ch, rt * o.get('waist', .86), rt * o.get('chest', 1.1), ct); o.get('deco') and o['deco'](f, (x, y), ch, p, v); o['head'](f, (ch[0], ch[1] - rt * .7 - o.get('neck', 2) + (1.6 if AT == 'hit' else 0)), dict(p, up=0, hit=0), v); AT == 'hit' and v == 1 and arms_()
        v == 2 and o.get('cape') and o['cape'](f, (x, y), ch, p, v); return f.done()
    x = 31 + p['dx'] * .6; ln = p['hit'] * 4 - p['up'] * 2.6 + o.get('lean', 1); ph = LEGS[p['ph']] if p['ph'] is not None else ((-2.4, 0), (2.2, 0)); k = o.get('step', 1.2)
    ch = (x + ln, y - tr + p['hit'] * 1.6 + p['up'] * .6); sh = (ch[0] + .4, ch[1] + rt * .2)
    o.get('cape') and o['cape'](f, (x, y), ch, p, 0)
    def hand(back):
        if p['hit'] == 1: return (sh[0] + al * .96, sh[1] + al * .3), 8
        if p['up']: return (sh[0] - (1 if p['up'] < 1 else 5) - back * 2, sh[1] - al * .86), -100 - 30 * p['up']
        if p['hit']: return (sh[0] + al * .7, sh[1] + al * .66), 40
        if p['shut']: return (sh[0] - al * .4, sh[1] + al * .8), 0
        w = 0 if p['ph'] is None else (3, 0, -3, 0)[p['ph']] * (-1 if back else 1); return (sh[0] + al * .34 + w + back, sh[1] + al * .84 - abs(w) * .3), -35
    def arm(back):
        h, a = hand(back); e = knee(sh, h, al * .54, al * .54, 1 if h[1] > sh[1] else -1); c = far(ca) if back else ca
        if not back and o.get('hold') and not o.get('hold_over'): o['hold'](f, h, a, p, 0)
        f.limb(sh, e, ra * 1.12, ra, c); f.limb(e, h, ra, ra * .9, c); f.ball(h, ra * 1.25, ra * 1.2, far(ch_) if back else ch_)
        if not back and o.get('hold') and o.get('hold_over'): o['hold'](f, h, a, p, 0)
    arm(1)
    for ft, c, c2, d in ((ph[1], far(cl), far(cf), .8), (ph[0], cl, cf, -.6)):
        t = (x + d, y); q = (x + d + ft[0] * k, G - 2.6 - ft[1]); kn = knee(t, q, lg * .56, lg * .56, -1); f.limb(t, kn, rl, rl * .92, c); f.limb(kn, q, rl * .92, rl * .84, c); f.ball((q[0] + rl * .5, G - 2 - ft[1]), rl * 1.35, rl * .8, c2, cut=lambda u, w: w < 1.4)
    f.limb((x, y), ch, rt * o.get('waist', .86), rt * o.get('chest', 1.1), ct); o.get('deco') and o['deco'](f, (x, y), ch, p, 0)
    o['head'](f, (ch[0] + rt * .2 + o.get('hx', 1), ch[1] - rt * .7 - o.get('neck', 2) + p['hit'] * 1), p, 0); arm(0); return f.done()
def frw(o): return lambda: [walker(p, o) for p in SP] + [walker(F1, o, 1, 1), walker(F2, o, 1, -1), walker(F1, o, 2, 1), walker(F2, o, 2, -1)]
def faces(v): return (-1, 1) if v == 1 else ((0,) if v == 0 else ())

# ------------------------------------------------------------------ golems (the hulk of the enemies, each with a body of its own)
def shards(f, c, L_, r):
    for a, b, h, w, t in L_: f.plate([(c[0] + a - w, c[1] + b), (c[0] + a - w * .7 + t * .5, c[1] + b - h * .6), (c[0] + a + t, c[1] + b - h), (c[0] + a + w * .8 + t * .4, c[1] + b - h * .5), (c[0] + a + w, c[1] + b)], r, n=(-.15, -.1), curve=.9)
def blockhead(f, at, w, h, r, ear=0): x, y = at; f.plate([(x - w, y + h * .8), (x - w, y - h * .5), (x - w * .55, y - h), (x + w * .6, y - h), (x + w, y - h * .45), (x + w * .9, y + h * .8)], r, n=(0, -.1), curve=.75)
def slit(f, x, y, c, p, w=2):
    if p['shut']: f.line((x, y), (x + w, y), 'ink:0'); return
    f.line((x - 1, y), (x + w + 1, y), 'ink:0'); f.line((x - 1, y + 1), (x + w + 1, y + 1), 'ink:0'); f.line((x, y), (x + w, y), c + ':4'); f.px(x + w, y + 1, c + ':3')
# 1.21.0: these three are piles of rock on the body of the Slag Golem (art171_beasts.py ape, GOLEM): seen from the side they were a column with one arm.
def spike(f, b, a, l, w, c):
    """A crystal or an icicle: a long face in the light, a narrow one in the shade."""
    t = pol(b, a, l); m = pol(b, a, l * .62); f.plate([pol(b, a - 90, w), pol(m, a - 90, w * 1.05), t, pol(m, a + 90, w * 1.05), pol(b, a + 90, w)], c, n=(-.1, -.1), curve=.95); q = R5(c); f.line(pol(b, a - 90, w * .3), pol(b, a, l * .86), q[4])
def golem(rock, c, e, grow, **k):
    C = R5(c); E = R5(e); return dict(GOLEM, rock=R5(rock), rockd=far(rock), hot=k.get('hot', [C[0], C[0], C[1], C[2], C[2]]), maw=k.get('maw', ['ink:0', C[0], C[1], C[2], C[3]]), eyes=(E[4], E[4], E[3]), brow=['ink:0'] * 3 + deep(rock)[1:3], grow=grow, **{q: v for q, v in k.items() if q not in ('hot', 'maw')})
def crystal(b, c, e='petal_white'):
    def grow(f, A, where, at, v):
        x, y = at
        if where == 'back': [spike(f, (x + a, y + d), t, l, w_, c) for a, d, t, l, w_ in (((-9, 2, -150, 15, 3), (-9, -5, -128, 19, 3.6), (-3, -8, -104, 21, 3.8), (3, -8, -80, 14, 2.8)) if v == 0 else ((-10, -4, -122, 18, 3.4), (10, -4, -58, 18, 3.4), (-4.4, -8, -102, 21, 3.6), (4.4, -8, -78, 21, 3.6)))]
        if where == 'top' and v < 2: q = (x + (2 if v == 0 else 0), y + 8); f.plate([(q[0] - 3.4, q[1]), (q[0], q[1] - 5.4), (q[0] + 3.4, q[1]), (q[0], q[1] + 6)], c, curve=.95)
        if where == 'shoulder': s = v; [spike(f, (x + a, y - 4), t, l, 2, c) for a, t, l in ((-2.4, -112, 8), (2, -84, 9))]
        if where == 'arm': s = v or -1; [spike(f, (x + s * 3.4, y + a), -90 + s * t, l, 1.8, c) for a, t, l in ((-2, 58, 7.4), (2, 78, 6))]
        if where == 'head': [spike(f, (x + a, y - 5), t, l, w_, c) for a, t, l, w_ in (((-2.6, -118, 9, 2), (1.4, -92, 11, 2.3)) if v == 0 else ((-3, -106, 9, 2), (3, -74, 9, 2), (0, -90, 12, 2.3)))]
    return golem(b, c, e, grow, lit=R5(c)[3])
def ice(b, c, e='magic_blue', sn='snow'):
    SN = [sn + ':%d' % i for i in (3, 4, 5, 6, 7)] if sn == 'snow' else R5(sn)
    def grow(f, A, where, at, v):
        x, y = at
        if where == 'back': [spike(f, (x + a, y + d), t, l, w_, c) for a, d, t, l, w_ in (((-10, 0, -146, 14, 2.6), (-8, -6, -122, 17, 3), (-1, -9, -98, 16, 2.8)) if v == 0 else ((-10, -5, -120, 16, 2.8), (10, -5, -60, 16, 2.8), (0, -9, -90, 16, 3)))]
        if where == 'top': [f.ball((x + a, y + d), r, r * .52, SN, edge=q == 0) for q, (a, d, r) in enumerate(((-10, -10.4, 6), (-3, -14.6, 6.4)) if v == 0 else ((0, -8.4, 9), (-6, -7.4, 5), (6, -7.4, 5)))]
        if where == 'shoulder': f.ball((x, y - 4.4), 7.6, 3.6, SN); [spike(f, (x + a, y + 1.4), 90, l, 1.3, c) for a, l in ((-5, 6), (-1.4, 8), (2.4, 5.6))]
        if where == 'arm': s = v or -1; [spike(f, (x + s * (1 + i * 1.4), y + 3 - i * 2), 90 - s * 16, l, 1.4, c) for i, l in enumerate((7, 8, 6))]
        if where == 'brow': f.ball((x + (1.4 if v == 0 else 0), y - 6), 7.6, 3, SN); v < 2 and [spike(f, (x + a, y + 6 + (A['p']['jaw'] or 0)), 90, l, 1.1, c) for a, l in (((1, 4.4), (4, 6.4), (7, 4)) if v == 0 else ((-4, 4), (-1.4, 6.4), (1.6, 5), (4, 3.6)))]
    return golem(b, c, e, grow, hot=deep(b))
def lava(b, c, e='petal_yellow', top=None):
    C = R5(c)
    def grow(f, A, where, at, v):
        x, y = at; s = (A['p'] or {}).get('sw', 0)
        def fl(q, r): tongue(f, q, r, C, s) if not top else f.ball(q, r * .8, r * .44, top)
        if where == 'back': [fl((x + a, y + d), r) for a, d, r in (((-11, -9, 6), (-5, -13, 7.4), (2, -12, 5.6)) if v == 0 else ((-10, -8, 6), (10, -8, 6), (-4, -11, 7), (4, -11, 7)))]
        if where == 'head': [fl((x + a, y - 7), r) for a, r in (((-2.4, 5), (2.4, 5.6)) if v == 0 else ((-3.6, 5), (3.6, 5), (0, 6.4)))]
        if where == 'shoulder': fl((x, y - 5.4), 5)
    return golem(b, c, e, grow, hot=[C[0], C[1], C[2], C[3], C[3]], maw=[C[1], C[2], C[3], C[3], C[4]], crack=(C[2], C[4]), heart=c, lit=C[3])
def tongue(f, at, r, C, s=0):
    """A flame of any color."""
    x, y = at
    for z, i in ((1, 1), (.72, 2), (.44, 4)): f.plate([(x + r * .7 * z, y + r * .3 * z), (x + r * .5 * z, y - r * .5 * z), (x + s * .6, y - r * 1.6 * z), (x - r * .45 * z, y - r * .5 * z), (x - r * .7 * z, y + r * .3 * z)], [C[i]] * 5, edge=False)
def tomb(b, t, e='magic_teal', gem='magic_teal'):
    """Cut blocks, a painted band, a carved headdress."""
    T_ = R5(t); D_ = deep(b)
    def bk(f, x0, y0, x1, y1, r=None, n=(0, 0)): f.plate([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r or R5(b), n=n, curve=.55)
    def body(p, v=0, st=0):
        f = fig(); B_ = R5(b); F_ = far(b); x = 31 + (p['dx'] * .6 if v == 0 else 1); y = 44 + (p['bob'] * .5 if v == 0 else 0); ph = LEGS[p['ph']] if p['ph'] is not None else ((2, 0), (-2, 0)); ln = p['hit'] * 4 - p['up'] * 2.4 if v == 0 else 0
        for i, (ft, c) in enumerate(((ph[1], F_ if v == 0 else B_), (ph[0], B_))):
            a = (x + 2 + ft[0] if i == 0 else x - 2 + ft[0]) if v == 0 else x + (-6 if i == 0 else 6); u = ft[1] if v == 0 else (2.4 if (i == 0) == (st < 0) else 0)
            bk(f, a - 4.6, y - 1, a + 4.6, G - 6 - u, c); bk(f, a - 5.4, G - 7 - u, a + 6.4 if v == 0 else a + 5.4, G - u, c)
        cx, cy = x + 1 + ln, y - 14 + (p['hit'] * 2 if v == 0 else 0); w = 9 if v == 0 else 12
        def arm(back, s=1):
            c = F_ if back else B_
            if v: h = (cx + s * 15, G - 14 + s * st); e_ = (cx + s * 15, cy + 7); sh = (cx + s * 13, cy)
            else:
                sh = (cx + (2 if back else 0), cy + 1)
                if p['hit'] == 1: h = (sh[0] + 20, sh[1] + 9)
                elif p['up']: h = (sh[0] - 3 * p['up'], sh[1] - 17)
                elif p['hit']: h = (sh[0] + 14, sh[1] + 16)
                else: q = 0 if p['ph'] is None else (3, 0, -3, 0)[p['ph']] * (-1 if back else 1); h = (sh[0] + 6 + q, sh[1] + 19)
                e_ = knee(sh, h, 11, 11, 1 if h[1] > sh[1] else -1)
            f.limb(sh, e_, 4.4, 4, c); f.limb(e_, h, 4.2, 4.4, c); bk(f, h[0] - 5, h[1] - 5, h[0] + 5, h[1] + 5, c); m = ((e_[0] + h[0]) / 2, (e_[1] + h[1]) / 2); f.ball(m, 4.8, 2.2, T_ if not back else far(t)); bk(f, sh[0] - 6, sh[1] - 6, sh[0] + 6, sh[1] + 3, c, (0, -.3))
        if v == 0: arm(True)
        else: arm(False, -1); arm(False, 1)
        bk(f, cx - w * .84, cy + 5, cx + w * .84, y + 1); bk(f, cx - w, cy - 7, cx + w, cy + 6, None, (0, -.15)); bk(f, cx - w * .84, y - 3, cx + w * .84, y, T_); f.line((cx - w + 1, cy + 6), (cx + w - 1, cy + 6), D_[0]); f.line((cx - 3, cy + 7), (cx - 3, y - 4), D_[2]); f.line((cx - w + 3, cy + 1), (cx - w + 6, cy - 2), D_[2])
        if v < 2: gx = cx + (4 if v == 0 else 0); f.ball((gx, cy), 3.4, 3.4, T_); f.ball((gx, cy), 2, 2, gem, bias=.2, edge=False)
        hx, hy = cx + (4 if v == 0 else 0), cy - 12 + (p['hit'] * 2 - p['up'] * -1 if v == 0 else 0)
        f.plate([(hx - 7.6, hy + 8), (hx - 7, hy - 4), (hx - 3, hy - 7.6), (hx + 3, hy - 7.6), (hx + 6.6, hy - 4), ((hx + 3) if v == 0 else hx + 7.6, hy + 8)], T_, n=(0, -.1), curve=.7)
        if v < 2:
            fx = hx + (2.4 if v == 0 else 0); bk(f, fx - 4.4, hy - 4, fx + 4.6, hy + 6); [f.line((hx - 7, hy + k), (fx - 5, hy + k), T_[1]) for k in (-1, 2, 5)]
            for s in faces(v): slit(f, fx + (0 if not s else s * 2.6 - 1), hy - .6, e, p, 2 if not s else 1)
            j = p['jaw']; f.line((fx - (0 if v == 0 else 2), hy + 3 + j * .4), (fx + 3, hy + 3 + j * .4), 'ink:0'); j and f.line((fx, hy + 4), (fx + 3, hy + 4), 'ink:0')
        if v == 0: arm(False)
        return f.done()
    return lambda: [body(p) for p in SP] + [body(F1, 1, 1), body(F2, 1, -1), body(F1, 2, 1), body(F2, 2, -1)]
def sentinel(b, m, t, g):
    """A temple guardian: a round helm, wide shoulder stones with moss on them, a glowing stone in its chest, a stone shield on its arm."""
    T_ = R5(t)
    def deco(f, hip, ch, p, v):
        f.limb((hip[0] - 5, hip[1] - 1), (hip[0] + 5, hip[1] - 1), 2, 2, T_); w = 10 if v else 5
        for s in ((-1, 1) if v else (1,)): q = (ch[0] + s * w - (6 if not v else 0), ch[1] - 1); f.ball(q, 7.4, 6, b); f.ball((q[0] - .6, q[1] - 4), 5.6, 2.4, m); f.px(q[0] - 3, q[1] - 2, R5(m)[2]); f.px(q[0] + 2, q[1] - 1, R5(m)[2])
        if v < 2: x = ch[0] + (5 if not v else 0); f.ball((x, ch[1] + 5), 4, 4, T_); f.ball((x, ch[1] + 5), 2.4, 2.4, g, bias=.25, edge=False)
    def head(f, h, p, v):
        x, y = h; f.ball((x, y), 6.4, 6.4, b); f.plate([(x - 6.6, y - 1), (x + 6.8, y - 1), (x + 6.8, y + 1.6), (x - 6.6, y + 1.6)], T_ if v == 2 else ['ink:0'] * 5, curve=.4); f.limb((x - 4, y - 6), (x + 3, y - 6.4), 1.4, 1.2, m)
        if v < 2: [(f.px(q, y, R5(g)[4]), f.px(q + 1, y, R5(g)[3])) for q in ((x + 3,) if v == 0 else (x - 3, x + 2)) if not p['shut']]; f.limb((x + (1 if not v else 0), y - 5), (x + (4 if not v else 0), y + 4), 1.2, 1, T_)
    def hold(f, h, a, p, v): c = (h[0] + (1 if v == 0 else 0), h[1] - 1); f.ball(c, 6.6 if v else 5, 8, b); f.ball(c, 4.4 if v else 3.2, 5.6, T_); f.ball(c, 3 if v else 2, 4, b, edge=False)
    return frw(dict(leg=14, tor=17, arm=15, rl=4.4, rt=8, ra=3.4, cl=R5(b), ct=R5(b), ca=R5(b), cf=R5(b), ch=R5(b), head=head, deco=deco, hold=hold, hold_over=1, hipw=4.4, shw=11, neck=3, hx=2, step=1.3))

# ------------------------------------------------------------------ plant folk, straw folk, bones and armor
def bloom(pet, eye_, st_, horn=None):
    PT, S_ = R5(pet), R5(st_)
    def head(f, h, p, v):
        x, y = h; y -= 6; n = 9; op = 1 + (.24 if p['hit'] else -.16 * p['up'])
        for k, (r, z) in enumerate(((10.4, 0), (8, .5))):
            for i in range(n): a = math.radians(360 / n * (i + z) - 90); c = (x + math.cos(a) * r * .62 * op, y + math.sin(a) * r * .62 * op); f.ball(c, r * .5, r * .32, PT if k else far(pet), rot=a)
        if horn: [f.limb((x + s * 3, y - 8), (x + s * 4.4, y - 13), 1.4, .5, horn) for s in (-1, 1)]
        if v == 2: f.ball((x, y), 5, 5, S_); return
        fx = x + (1.4 if v == 0 else 0); f.ball((fx, y), 5, 4.8, eye_); j = p['jaw']
        for s in ((-1, 1)): q = fx + s * 2 + (1 if v == 0 else 0); (f.line((q - 1, y - 1), (q + 1, y - 1), 'ink:0') if p['shut'] else (f.px(q, y - 1, 'ink:0'), f.px(q, y - 2, 'ink:0')))
        f.plate([(fx - 2, y + 1.4), (fx + 4, y + 1.4), (fx + 3, y + 2.6 + j), (fx - 1, y + 2.6 + j)], ['ink:0', 'ink:0', 'cloth_red:1', 'cloth_red:1', 'cloth_red:2'], edge=False); j and (f.px(fx - 1, y + 2, 'petal_white:4'), f.px(fx + 2, y + 2, 'petal_white:4'))
    def deco(f, hip, ch, p, v):
        for s, a in ((-1, 200), (1, -20), (-1, 235), (1, -55)): t = pol((hip[0], hip[1] + 1), -a + (180 if False else 0), 8.6); f.plate([(hip[0] + s * 1, hip[1] - 2), ((hip[0] + t[0]) / 2, (hip[1] + t[1]) / 2 - 3), (t[0], t[1] + 1), (hip[0] + s * 2, hip[1] + 3)], S_, n=(s * .2, .1))
        f.line((ch[0] - 1, ch[1] - 1), (hip[0] - 1, hip[1] - 2), S_[4])
    def hold(f, h, a, p, v):
        for d in (-38, 0, 38): t = pol(h, (a if v == 0 else 90) + d, 7.4); f.plate([pol(h, (a if v == 0 else 90) + d + 90, 2.2), pol(((h[0] + t[0]) / 2, (h[1] + t[1]) / 2), (a if v == 0 else 90) + d + 90, 2.2), t, pol(h, (a if v == 0 else 90) + d - 90, 2.2)], S_, n=(-.1, -.2))
    return frw(dict(leg=12, tor=13, arm=14, rl=2.6, rt=4, ra=1.7, cl=S_, ct=S_, ca=S_, cf=deep(st_), ch=S_, head=head, deco=deco, hold=hold, neck=2, hipw=2.4, shw=3.4, waist=1.3, chest=.8))
def mycel(cap, b, spot, crown=None):
    def head(f, h, p, v):
        x, y = h; f.ball((x, y + 2), 5, 5.4, b); q = -p['up'] * 1.4
        for s in faces(v): e = x + (2.4 if not s else s * 2.4 - .5); (f.line((e - 1, y + 2), (e + 1, y + 2), 'ink:0') if p['shut'] else (f.ball((e + .4, y + 2), 1.7, 2, 'ink', edge=False), f.px(e + .4, y + 1.4, R5(spot)[4])))
        if v < 2: j = p['jaw']; m = x + (2 if v == 0 else -1); f.plate([(m - 1, y + 5), (m + 3, y + 5), (m + 2, y + 5.8 + j), (m, y + 5.8 + j)], ['ink:0', 'ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:1'], edge=False)
        f.ball((x, y - 1 + q), 13.6, 10.8, cap, cut=lambda u, w: w < 1.2); f.line((x - 12, y + .6 + q), (x + 12, y + .6 + q), R5(b)[2]); [f.line((x + a, y + 1.2 + q), (x + a * .7, y + 2.6 + q), R5(b)[1]) for a in (-10, -7, 7, 10)]
        for a, c, r in ((-7, -4, 2.2), (0, -7.4, 2.4), (6.6, -4.6, 2), (2.4, -2.4, 1.4), (-3, -1.6, 1.2)): f.ball((x + a, y + c + q), r, r * .74, spot, edge=False)
        if crown: [f.limb((x + a, y - 9 + q + abs(a) * .3), (x + a * 1.3, y - 14 + q + abs(a) * .4), 1.3, .5, crown) for a in (-4, 0, 4)]
    def deco(f, hip, ch, p, v):
        # 1.17.0: a stalk that spreads to its foot, with the torn ring of its veil under the cap. (On long bare legs it was a naked person in a hat.)
        for a in (-4, -1.4, 1.4, 4): f.line((ch[0] + a * .7, ch[1] + 5), (hip[0] + a * 1.3, hip[1] + 1), R5(b)[1])
        for s in ((-1, 1) if v else (-1,)): f.ball((hip[0] + s * 6.4, hip[1] - 2.4), 3, 1.8, cap)
        for i in range(6): f.plate([(hip[0] - 8 + i * 2.7, hip[1] - .6), (hip[0] - 4.8 + i * 2.7, hip[1] - .6), (hip[0] - 5.2 + i * 2.8, hip[1] + 4.6 + i % 2), (hip[0] - 6.8 + i * 2.8, hip[1] + 6.6 - i % 2), (hip[0] - 8.4 + i * 2.8, hip[1] + 4.4 + i % 2)], b, curve=.3, n=(-.2 + i * .14, -.3))
        f.ball((ch[0], ch[1] + .4), 7.4, 2.4, spot, bias=.1); [f.plate([(ch[0] - 7 + i * 3, ch[1] + .8), (ch[0] - 4 + i * 3, ch[1] + .8), (ch[0] - 6 + i * 3, ch[1] + 3.8 + i % 2 * 1.2)], spot, curve=.3, n=((i - 2) * .16, -.3), edge=False) for i in range(5)]
    return frw(dict(leg=6, tor=12, arm=11, rl=3.3, rt=5, ra=2.1, cl=R5(b), ct=R5(b), ca=R5(b), cf=deep(b), ch=R5(b), head=head, deco=deco, neck=2, hipw=3.4, shw=5.4, waist=1.5, chest=.86, step=.8))
def straw(hat, coat, sack, patch):
    ST = R5('straw')
    def wisps(f, c, a, n=4, l=5): [f.line(c, pol(c, a - 40 + 80 * i / (n - 1), l), ST[2 + i % 3], False) for i in range(n)]
    def head(f, h, p, v):
        x, y = h; f.ball((x, y), 6.4, 6, sack); q = -p['up'] * 1.5
        for s in ((-1, 1) if v == 1 else (0, 1) if v == 0 else ()): e = x + (s * 4 if v == 0 else s * 2.6 - .5); p['shut'] and f.line((e - 1, y), (e + 1, y), 'ink:0') or (not p['shut'] and (f.line((e - 1, y - 1), (e + 1, y + 1), 'ink:0'), f.line((e + 1, y - 1), (e - 1, y + 1), 'ink:0')))
        if v < 2: j = p['jaw'] * .5; m = x + (2 if v == 0 else 0); f.line((m - 3, y + 3 + j), (m + 3, y + 3 + j), 'ink:0'); [f.line((m + a, y + 2 + j), (m + a, y + 4 + j), 'ink:0') for a in (-2, 0, 2)]
        for i in range(6): f.line((x - 5 + i * 2, y + 5), (x - 6 + i * 2.5, y + 8), ST[2 + i % 3], False)
        f.ball((x, y - 3.6 + q), 11.4, 2.9, hat); f.plate([(x - 6.4, y - 4 + q), (x - 5, y - 10 + q), (x - 7 - p['sw'], y - 17 + q), (x - 1, y - 12 + q), (x + 5.4, y - 4 + q)], hat, n=(-.1, -.1), curve=.8); f.limb((x - 5.4, y - 5 + q), (x + 4.6, y - 5 + q), 1.2, 1.2, patch)
    def deco(f, hip, ch, p, v):
        f.plate([(ch[0] - 5, ch[1] + 4), (ch[0] + 5, ch[1] + 4), (hip[0] + 7.4, hip[1] + 4), (hip[0] + 4, hip[1] + 2.4), (hip[0] + 1, hip[1] + 5), (hip[0] - 3, hip[1] + 2.4), (hip[0] - 7, hip[1] + 5)], coat, curve=.7)
        f.limb((hip[0] - 5.4, hip[1] - 2), (hip[0] + 5.4, hip[1] - 2), 1.1, 1.1, 'straw'); f.plate([(ch[0], ch[1] + 5), (ch[0] + 4, ch[1] + 4.6), (ch[0] + 4.2, ch[1] + 8.4), (ch[0] + .4, ch[1] + 9)], patch, curve=.3)
        for i in range(5): f.line((hip[0] - 6 + i * 3, hip[1] + 4), (hip[0] - 7 + i * 3.4, hip[1] + 8), ST[2 + i % 3], False)
    def hold(f, h, a, p, v): a = a if v == 0 else 90; wisps(f, pol(h, a, 1), a, 5, 6.4)
    return frw(dict(leg=12, tor=12, arm=13, rl=2.6, rt=5.2, ra=2.2, cl=deep(coat), ct=R5(coat), ca=R5(coat), cf=ST, ch=ST, head=head, deco=deco, hold=hold, neck=3.4, hipw=2.8, shw=5.6, waist=1, chest=.95))
def lantern(g, coat, legs, glow, horn=None):
    """The gourd golem: a carved gourd for a head, a sack coat, vines for arms."""
    def head(f, h, p, v):
        x, y = h; y -= 3
        for a, r in ((-6.4, 4.8), (6.4, 4.8), (-3.4, 6), (3.4, 6), (0, 5.4)): f.ball((x + a, y), r, 8.4, g)
        f.limb((x, y - 8), (x + 2, y - 12), 1.8, 1.2, 'leaf_dark')
        if horn: [f.limb((x + s * 5, y - 7), (x + s * 8, y - 12), 1.6, .5, horn) for s in (-1, 1)]
        if v == 2: return
        d = 2 if v == 0 else 0; C = [R5(glow)[i] for i in (3, 3, 4, 4, 4)]
        for s in (-1, 1): q = x + d + s * 3.6; p['shut'] and f.line((q - 1.6, y - 1), (q + 1.6, y - 1), 'ink:0') or (not p['shut'] and f.plate([(q - 2.6, y - .4), (q + s * .5, y - 4), (q + 2.6, y - .4)], C, edge=False))
        j = p['jaw'] * .7; f.plate([(x + d - 6, y + 1.6), (x + d - 3, y + 3), (x + d - 1.4, y + 1.8), (x + d + 1, y + 3), (x + d + 3, y + 1.8), (x + d + 6, y + 1.6), (x + d + 4, y + 5 + j), (x + d + 1, y + 4.4 + j), (x + d - 1, y + 5.6 + j), (x + d - 4, y + 4.8 + j)], C, edge=False)
    def deco(f, hip, ch, p, v): f.plate([(ch[0] - 6.4, ch[1] + 1), (ch[0] + 6.4, ch[1] + 1), (hip[0] + 8, hip[1] + 4), (hip[0], hip[1] + 2.6), (hip[0] - 7.4, hip[1] + 4)], coat, curve=.75); f.limb((ch[0] - 5, ch[1]), (ch[0] + 5, ch[1]), 1.6, 1.6, 'leaf'); f.limb((hip[0] - 6, hip[1] - 2), (hip[0] + 6, hip[1] - 2), 1, 1, 'leaf_dark')
    def hold(f, h, a, p, v): a = a if v == 0 else 90; [f.plate([pol(h, a + d + 90, 2), pol(pol(h, a + d, 4), a + d + 90, 2), pol(h, a + d, 7), pol(h, a + d - 90, 2)], 'leaf', n=(-.1, -.2)) for d in (-34, 4, 40)]
    return frw(dict(leg=9, tor=10, arm=12, rl=3.2, rt=6, ra=1.8, cl=R5(legs), ct=R5(coat), ca=R5(legs), cf=R5(legs), ch=R5(legs), head=head, deco=deco, hold=hold, neck=4, hipw=3.2, shw=6.4))
def bones(b, g, horn, leaf=None):
    B_ = R5(b)
    def head(f, h, p, v):
        x, y = h; j = p['jaw']; f.plate([(x - (2 if v == 0 else 4), y + 3), (x + (7 if v == 0 else 4), y + 3), (x + (6 if v == 0 else 3), y + 6.4 + j), (x - (0 if v == 0 else 3), y + 6.4 + j)], far(b), curve=.5) if v < 2 else None
        f.ball((x, y - 1), 6.6, 6.2, B_); v == 0 and f.plate([(x + 1, y - 1), (x + 8, y + 1), (x + 7.6, y + 4), (x, y + 4)], B_, curve=.5)
        for s in ((-1, 1) if v else (0,)): q = x + s * 4.6 - (2 if not v else 0); f.limb((q, y - 5), (q + (s * 5 if v else -4), y - 10), 1.9, 1.4, horn); f.limb((q + (s * 5 if v else -4), y - 10), (q + (s * 3 if v else 1), y - 16), 1.4, .5, horn)
        for s in faces(v): e = x + (2.6 if not s else s * 2.8); f.ball((e, y - .6), 2.1, 2.2, 'ink', edge=False); p['shut'] or (f.px(e, y - .6, R5(g)[4]), f.px(e + 1, y - .6, R5(g)[3]))
        if v < 2: teeth(f, x + (2 if v == 0 else -3), x + (7 if v == 0 else 3), y + 4, 4, 1)
    def deco(f, hip, ch, p, v):
        f.ball((ch[0], ch[1] + 5), 7.4, 9, ['ink:0', 'ink:0', R5(g)[0], R5(g)[0], R5(g)[1]]); f.ball((ch[0] + 1, ch[1] + 5), 3, 3.4, g, bias=.25, edge=False); f.limb((ch[0], ch[1] - 3), (ch[0], ch[1] + 13), 1.3, 1.3, B_) if v != 1 else None
        for i in range(4): w = 7.6 - i * .7; q = ch[1] - 1 + i * 3.6; f.limb((ch[0] - w, q), (ch[0] - w * .1, q + 1.6), 1.2, .9, B_); f.limb((ch[0] + w * .3, q + 1.4), (ch[0] + w, q), .9, 1.2, B_)
        for s in ((-1, 1) if v else (-1, 1)): f.ball((ch[0] + s * (8.6 if v else 5), ch[1] - 3), 4.4, 3.4, B_)
        f.ball((hip[0], hip[1]), 6.4, 3.6, B_); f.ball((hip[0], hip[1] + .6), 2.4, 1.4, 'ink', edge=False)
        if leaf: f.limb((ch[0] - 8, ch[1] - 5), (ch[0] + 7, ch[1] - 5), 2.4, 2, leaf)
    def hold(f, h, a, p, v): a = a if v == 0 else 90; [f.limb(h, pol(h, a + d, 5.4), 1.2, .7, B_) for d in (-30, 0, 30)]
    return frw(dict(leg=17, tor=18, arm=20, rl=2.3, rt=5, ra=2.1, cl=B_, ct=['ink:0', 'ink:0', 'ink:1', 'ink:1', B_[0]], ca=B_, cf=B_, ch=B_, head=head, deco=deco, hold=hold, neck=5, hipw=4.4, shw=9, waist=.4, chest=.7, hx=2, step=1.4))
def knight(b, pl, t='brass'):
    ST = R5('steel'); B_ = R5(b)
    def head(f, h, p, v):
        x, y = h; s_ = p['sw'] * 1.4 + p['hit'] * 2
        f.plate([(x + 1, y - 6), (x - 3, y - 10), (x - 9 - s_, y - 9), (x - 12 - s_, y - 4), (x - 7, y - 5), (x - 2, y - 5)], pl, n=(-.1, -.2)) if v == 0 else f.limb((x, y - 6), (x, y - 11), 2.2, 1.6, pl)
        f.ball((x, y), 6.2, 6.6, B_); v == 2 and f.limb((x, y - 6), (x, y + 4), 1.6, 1.2, pl)
        if v < 2:
            d = 1.4 if v == 0 else 0; f.plate([(x + d - 5, y - 1.4), (x + d + 5, y - 1.4), (x + d + 5, y + .6), (x + d - 5, y + .6)], ['ink:0'] * 5, edge=False); p['shut'] or [f.px(q, y - 1, 'magic_red:4') for q in ((x + 3,) if v == 0 else (x - 3, x + 2))]
            f.line((x + d, y - 6), (x + d, y + 5), R5(t)[3]); [f.px(x + d + a, y + 3, 'ink:0') for a in (-3, 2, 4)]
    def deco(f, hip, ch, p, v):
        f.ball((ch[0] + (1 if v == 0 else 0), ch[1] + 3), 6.4, 6.4, B_); f.limb((hip[0] - 5, hip[1] - 1), (hip[0] + 5, hip[1] - 1), 1.3, 1.3, 'leather'); f.px(hip[0] + 2, hip[1] - 1, R5(t)[4]); f.line((ch[0] - 4, ch[1] + 3), (ch[0] + 5, ch[1] + 3), B_[4])
        for i in (-1, 0, 1): f.plate([(hip[0] + i * 4 - 2.4, hip[1]), (hip[0] + i * 4 + 2.4, hip[1]), (hip[0] + i * 4.4 + 2, hip[1] + 4.4), (hip[0] + i * 4.4 - 2, hip[1] + 4.4)], B_, curve=.5)
        for s in ((-1, 1) if v else ()): f.ball((ch[0] + s * 6.4, ch[1]), 3.8, 3.2, B_)
    def hold(f, h, a, p, v):
        if v: a = -112 if v == 1 else -68
        g0 = pol(h, a, 2.4); tip = pol(h, a, 19); f.plate([pol(g0, a + 90, 1.9), pol(pol(h, a, 15), a + 90, 1.7), tip, pol(pol(h, a, 15), a - 90, 1.7), pol(g0, a - 90, 1.9)], ST, n=(-.2, -.3), curve=.8); f.line(pol(g0, a, 1), pol(h, a, 15), ST[1]); f.limb(pol(g0, a + 90, 3.4), pol(g0, a - 90, 3.4), 1, 1, t); f.limb(h, pol(h, a + 180, 3.4), 1, 1.2, t)
    return frw(dict(leg=9, tor=10, arm=10, rl=3, rt=5, ra=2.4, cl=B_, ct=B_, ca=B_, cf=deep(b), ch=deep(b), head=head, deco=deco, hold=hold, neck=3.6, hipw=2.8, shw=6, step=1.1))
def devil(b, e, leaf=None):
    """A whirl of dust with a face in it: rings turning about each other, wider the higher they are."""
    B_ = R5(b)
    def d(p, v=0, i=0):
        f = fig(); x = 32 + p['dx']; t = i * 1.05; n = 7; ln = p['hit'] * 6 - p['up'] * 4; op = 1 + .22 * p['hit'] + .1 * p['up']; top = 30
        for k in range(n):
            u = k / (n - 1); y = G - 4 - u * top + p['bob'] * u; r = (2.6 + u * 12.4) * op; c = (x + math.sin(t + k * 1.1) * (1.4 + u * 1.2) + ln * u, y); f.ball(c, r, 2.6 + u * 1.8, B_ if k % 2 else [B_[j] for j in (0, 1, 1, 2, 3)]); a = t * 1.7 + k
            f.line((c[0] + math.cos(a) * r * .8, y + 1), (c[0] + math.cos(a + .9) * r * .7, y + 1.6), B_[4])
        cx, cy = x + ln * .8, G - 28 + p['bob']
        for s in (-1, 1): h = (cx + s * (15 + p['up'] * 2) + p['hit'] * 5, cy + 3 - p['up'] * 12 + p['hit'] * 3 + math.sin(t + s) * 1.4); f.limb((cx + s * 9, cy + 1), h, 2.6, 1.9, B_); f.ball(h, 3, 2.6, B_); [f.limb(h, pol(h, (0 if s > 0 else 180) + q, 4.4), 1, .5, B_) for q in (-30, 20)]
        if v < 2:
            o = 2.6 if v == 0 else 0; j = p['jaw']
            for s in (-1, 1): q = cx + o + s * 4; f.plate([(q - 2.6, cy - 2 - (1.4 if s > 0 else -.4)), (q + 2.6, cy - 2 + (-.4 if s > 0 else -1.4) + (0 if s > 0 else .8)), (q + 1.6, cy + 1), (q - 1.6, cy + 1)], ['ink:0'] * 5, edge=False); p['shut'] or (f.px(q, cy - .6, R5(e)[4]), f.px(q + 1, cy - .6, R5(e)[3]))
            f.plate([(cx + o - 4, cy + 3), (cx + o + 4, cy + 3), (cx + o + 3, cy + 5 + j), (cx + o - 3, cy + 5 + j)], ['ink:0'] * 5, edge=False)
        for q in range(4): a = t * 2 + q * 1.6; f.px(x + ln * .5 + math.cos(a) * (11 + q * 2), G - 8 - q * 7 + math.sin(a) * 2, B_[3], False)
        if leaf: [f.plate([(cx + a, G - 33 + p['bob']), (cx + a - 3, G - 36 + p['bob']), (cx + a + 2, G - 37 + p['bob'])], leaf) for a in (-6, 2, 8)]
        return f.done()
    return lambda: [d(p, 0, i) for i, p in enumerate(SP)] + [d(F1, 1, 1), d(F2, 1, 3), d(F1, 2, 1), d(F2, 2, 3)]

def H(o): return fr_h(o)
def HG(o): return lambda: [ape(p, o) for p in SP] + [apef(o, False, 1), apef(o, False, -1), apef(o, True, 1), apef(o, True, -1)]
SET = {   # each: its five looks, in the order of its sheet's rows
    'crystal_golem': [HG(crystal('crystal_violet', 'crystal_pink')), HG(crystal('cloth_navy', 'magic_pink')), HG(crystal('petal_white', 'petal_red', 'magic_red')), HG(crystal('cloth_navy', 'gold', 'petal_yellow')), HG(crystal('gold', 'marble'))],
    'ice_golem': [HG(ice(['water:2', 'ice:1', 'ice:2', 'ice:3', 'ice:4'], 'ice')), HG(ice('cloth_blue', 'crystal_violet', 'magic_violet')), HG(ice('obsidian', 'copper', 'petal_yellow', 'cloth_brown')), HG(ice('rust', 'cloth_orange', 'petal_white', 'ember')), HG(ice('gold', 'marble', 'petal_white', 'marble'))],
    'lava_golem': [HG(lava('basalt', 'fire')), HG(lava('coal', 'magic_red', 'petal_white')), HG(lava('marble', 'petal_red', 'magic_red')), HG(lava('cloth_pink', 'magic_green', 'petal_white', 'leaf')), HG(lava('gold', 'petal_white', 'petal_white', 'marble'))],
    'sandstone_golem': [tomb('sandstone', 'cloth_teal'), tomb(['leaf:1', 'leaf:2', 'leaf:4', 'leaf:5', 'leaf:6'], 'cloth_brown', 'petal_yellow', 'petal_yellow'), tomb('obsidian', 'cloth_purple', 'magic_violet', 'magic_violet'), tomb('cloth_pink', 'cloth_green', 'magic_green', 'magic_green'), tomb('gold', 'marble', 'petal_white', 'petal_white')],
    'stone_sentinel': [sentinel('stone', 'leaf', 'brass', 'magic_gold'), sentinel('slate', 'leaf_dark', 'cloth_teal', 'magic_green'), sentinel('obsidian', 'cloth_purple', 'magic_violet', 'magic_violet'), sentinel('rust', 'leaf_autumn', 'brass', 'fire'), sentinel('gold', 'leaf', 'marble', 'petal_white')],
    'bloom_shambler': [bloom('petal_red', 'petal_yellow', 'leaf'), bloom('magic_pink', 'petal_yellow', 'leaf_dark'), bloom('petal_white', 'cloth_white', ['leaf:1', 'leaf:2', 'leaf:4', 'leaf:5', 'leaf:6']), bloom('petal_violet', 'petal_yellow', 'cloth_navy', 'gold'), bloom('cloth_yellow', 'petal_white', 'gold', 'marble')],
    'mycelid': [mycel('petal_violet', 'fur_cream', 'petal_white'), mycel('cloth_purple', 'stone_warm', 'magic_violet'), mycel('petal_violet', 'cloth_gray', 'petal_red'), mycel('cloth_navy', 'cloth_navy', 'gold', 'gold'), mycel('gold', 'cloth_yellow', 'marble', 'marble')],
    'scarecrow': [straw('cloth_red', 'cloth_brown', 'cloth_gray', 'cloth_green'), straw('cloth_yellow', 'cloth_green', 'cloth_gray', 'cloth_red'), straw('cloth_blue', 'cloth_navy', 'cloth_black', 'cloth_purple'), straw('leaf', 'cloth_pink', 'bark_pale', 'petal_red'), straw('cloth_white', 'gold', 'petal_white', 'marble')],
    'gourd_golem': [lantern('cloth_orange', 'wood_light', 'leaf_dark', 'fire'), lantern('cloth_red', 'cloth_yellow', 'leaf_dark', 'petal_yellow'), lantern('cloth_white', 'cloth_gray', 'cloth_teal', 'magic_teal'), lantern('cloth_red', 'rust', 'cloth_red', 'petal_yellow', 'bark_pale'), lantern('gold', 'brass', 'brass', 'petal_white')],
    'bone_colossus': [bones(['bark_pale:1', 'marble:0', 'marble:1', 'marble:2', 'marble:4'], 'magic_violet', 'marble'), bones('stone_warm', 'magic_violet', 'stone_warm'), bones('obsidian', 'magic_blue', 'cloth_navy'), bones('cloth_pink', 'magic_green', 'marble', 'leaf'), bones('gold', 'petal_white', 'marble')],
    'rust_knight': [knight(['coal:1', 'iron:1', 'iron:2', 'iron:3', 'iron:5'], 'cloth_red'), knight('slate', 'cloth_orange'), knight('silver', 'cloth_pink'), knight('cloth_navy', 'gold', 'gold'), knight('gold', 'marble', 'marble')],
    'dust_devil': [devil('sand', 'fire'), devil('clay', 'petal_white'), devil('petal_white', 'magic_red'), devil('cloth_pink', 'magic_green', 'leaf'), devil('gold', 'petal_white')]}
OLD = {'dust_devil': 5.0, 'crystal_golem': 12.0, 'ice_golem': 12.0, 'lava_golem': 12.0, 'sandstone_golem': 12.0, 'stone_sentinel': 12.0, 'bone_colossus': 12.0, 'scarecrow': 12.0}
def install(name):
    path = ROOT + 'data/creatures.json'
    for v, k in (('', 1.0), ('giant', 1.3), ('runt', .78), ('alpha', 1.755)):
        rows = []
        for fn in SET[name]: SCALE[0] = k; fr = fn(); SCALE[0] = 1.; rows.append(np.concatenate(grounded(fr), 1))
        Image.fromarray(np.concatenate(rows, 0)).save(ROOT + ('assets/creatures/%s.png' % name if not v else 'assets/creatures/sized/%s_%s.png' % (name, v)))
        if v: continue
        S = rows[0].shape[0]; a = np.any([r[:, i * S:i * S + S, 3] > 0 for r in rows for i in range(6)], 0); ys, xs = np.where(a); E = json.load(open(path))
        for e in E:
            if e['id'] == name: e['size'] = S; e['body'] = OLD.get(name, 8.0); e['box'] = [int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1]; print(name, S, e['box'])
        json.dump(E, open(path, 'w'))
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q in SET] or list(SET)
    if 'view' in sys.argv: look([grounded(SET[n][0]()) for n in a], '/tmp/wild.png', 2 if len(a) > 6 else 3)
    elif 'looks' in sys.argv: look([[q for fn in SET[n] for q in [grounded(fn())[i] for i in (0, 7, 11)]] for n in a], '/tmp/wild.png', 2)
    else: [install(n) for n in a]
