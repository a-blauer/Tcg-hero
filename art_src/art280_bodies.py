# 1.18.0: every zone has a people of its own. Thirty-three of the sixty enemies, and nearly every village chief, were one goblin body in other clothes. The
# goblins keep the Greenmeadow; the others have bodies of their own here: satyrs, straw men and crow folk, finfolk and shark folk, lizard folk and toad
# folk, mushroom folk, centaurs, jackal folk, skeletons, imps and bull demons, dwarves and what the crystals leave of them, trolls and walrus folk.
# art171_folk.py calls in here for whoever has a `kind`; what is held, how it is swung and the poses are the same for all, and stay there.
import math
from art170_kit2 import *
W = 80; G = 62; OX, OY = 8, 16
NEED = ('DRAW', 'HELD', 'HATS', 'WAY', 'TWO', 'BLOW', 'FL', 'FS', 'far', 'head', 'headf', 'eyes')
def use(d): globals().update({k: d[k] for k in NEED})
def T(c, i): return c[i] if isinstance(c, list) else '%s:%d' % (c, i)
class C: pass
INK = ['ink:0', 'ink:0', 'ink:0', 'ink:0', 'ink:0']; MAW = ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2']
def eye(f, x, y, c, shut=False, big=False):
    if shut: f.line((x - 1, y + .5), (x + 1.4, y + .5), 'ink:0'); return
    if big: f.ball((x, y), 2.0, 2.0, INK, edge=False)
    f.px(x - .5, y, T(c, 4)); f.px(x + .5, y, T(c, 3)); f.px(x - .5, y + 1, T(c, 2)); f.px(x + .5, y + 1, 'ink:0')

# ------------------------------------------------------------------ legs, side on
def leg(f, c, h, foot, col, boot, back):
    k, q, w, L = c.k, c.q, c.w, c.s.get('leg_', 'plain'); x, y = foot
    if L.startswith('digi'):
        hk = (x - 3.2 * k, y - 6.8 * k); kn = knee(h, hk, 5.8 * k, 5.4 * k, -1); f.limb(h, kn, w(3.7), w(2.7), col); f.limb(kn, hk, w(2.5), w(1.5), col); f.limb(hk, (x + .2, y - .8), w(1.4), w(1.3), boot if L != 'digi-paw' else col)
        if L == 'digi-hoof':
            f.plate([(x - 1.8 * q, y - 1.8 * q), (x + 1.9 * q, y - 1.8 * q), (x + 3.4 * q, y + 2), (x - 2 * q, y + 2)], c.o.get('hoof', 'coal'), n=(-.1, -.3))
            for d in (-1.6, .2, 1.8): f.line((kn[0] + (d - 1) * q, kn[1] + 1 * q), (kn[0] + (d - 2) * q, kn[1] + 4.4 * q), T(col, 1))
        elif L == 'digi-paw': f.ball((x + 1.4 * q, y + .2), 3.3 * q, 1.9 * q, col, cut=lambda a, b: b < 1.7)
        elif L == 'digi-claw': f.ball((x + 1.2 * q, y + .2), 3.2 * q, 1.8 * q, boot, cut=lambda a, b: b < 1.7); [f.px(x + (3 + d) * q, y + 1, 'petal_white:3') for d in (-.4, 1.2)]
        else: [f.limb((x, y - .4), (x + d, y + 1.4), 1.0 * q, .6, boot) for d in (4.2 * q, 2.0 * q, -2.6 * q)]      # talons
    elif L == 'bone':
        kn = knee(h, (x, y - 1), 5.6 * k + c.lg * .55, 5.6 * k + c.lg * .55, -1); f.limb(h, kn, 1.5 * q, 1.1 * q, col); f.limb(kn, (x, y - 1), 1.3 * q, 1.0 * q, col); f.ball(kn, 1.8 * q, 1.7 * q, col); f.limb((x - 1.2, y + .6), (x + 3.4 * q, y + 1), 1.4 * q, .9 * q, col)
    elif L == 'straw':
        kn = knee(h, (x, y - 2.6), 5.6 * k + c.lg * .55, 5.6 * k + c.lg * .55, -1); f.limb(h, kn, w(2.8), w(2.4), col); f.limb(kn, (x, y - 2.4), w(2.3), w(2.1), col); [f.line((x + d * .7, y - 2.4), (x + d * 1.3, y + 1.6), T('straw', 3 if d % 2 else 2)) for d in (-2, -1, 0, 1, 2)]
    elif L == 'stub': f.limb(h, (x, y - 1.4), w(3.3), w(3.0), col); f.ball((x + 1.2 * q, y), 3.4 * q, 2.1 * q, boot, cut=lambda a, b: b < 1.6)
    else:
        kn = knee(h, foot, c.ll, c.ll, -1); f.limb(h, kn, w(3.1), w(2.5), col); f.limb(kn, (x, y - 1), w(2.3), w(1.8), boot)
        if L == 'web': f.plate([(x - 2 * q, y - 1.6), (x + 2 * q, y - 2), (x + 6.4 * q, y + 1.6), (x + 4 * q, y + 2), (x - 2.4 * q, y + 2)], boot, n=(-.1, -.4)); f.line((x + 1, y), (x + 5 * q, y + 1.4), T(boot, 1))
        else: f.ball((x + 1.6, y), 3.4 * q, 2.0 * q, boot, cut=lambda a, b: b < 1.6)
def hand(f, h, q, col, kind='ball'):
    if kind == 'bone': f.ball(h, 1.9 * q, 1.8 * q, col)
    elif kind == 'straw': f.ball(h, 1.8 * q, 1.7 * q, 'straw'); [f.line(h, pol(h, a, 4 * q), T('straw', 3 if i % 2 else 2), False) for i, a in enumerate((-30, 10, 50, 90))]
    elif kind == 'mitt': f.ball(h, 2.9 * q, 2.7 * q, col)
    else: f.ball(h, 2.4 * q, 2.3 * q, col); kind == 'claw' and [f.px(*pol(h, a, 3 * q), 'petal_white:3', False) for a in (0, 40, 80)]
def arm(f, c, a, to, col, sleeve, back):
    k, q, w = c.k, c.q, c.w; ln = c.s.get('reach', 1.0); d = min(ln, 12.2 * k * ln / max(.01, math.hypot(*to)))
    h = (a[0] + to[0] * d, a[1] + to[1] * d); A = c.s.get('arm_', (2.6, 2.1, 1.9, 1.7)); e = knee(a, h, 6.4 * k * max(1, ln), 6.2 * k * max(1, ln), 1 if to[0] * .2 + to[1] > -3 else -1)
    if c.s.get('hand') == 'bone' and sleeve == col: f.limb(a, e, 1.3 * q, 1.1 * q, col); f.limb(e, h, 1.1 * q, 1.0 * q, col); f.ball(e, 1.5 * q, 1.5 * q, col)
    else: f.limb(a, e, w(A[0]), w(A[1]) * (1.25 if c.o.get('robe') else 1), sleeve); f.limb(e, h, w(A[2]), w(A[3]), col)
    hand(f, h, q, c.o.get('mitt', col), c.s.get('hand', 'ball')); return h

# ------------------------------------------------------------------ side on: the skeleton everybody on two legs shares, and what each people hangs on it
def biped(p, o, s):
    c = C(); c.p, c.o, c.s = p, o, s; k = c.k = o['k']; q = c.q = 1 + (k - 1) * .75; t = c.t = o.get('thin', 1.0) * s.get('thin', 1.0); c.w = lambda v: v * q * t; bob = p.get('bob', 0); lean = p.get('lean', 0); skin = o['skin']; c.fl = p.get('flow', 0); c.tl = p.get('tail', 0)
    wd = s.get('W', W); f = Fig(wd, (wd - 64) / 2 + o.get('ox', 0), wd - 64); lg = c.lg = o.get('leg', 0) + s.get('leg', 0); c.front = False
    hip = c.hip = (29 + s.get('hx', 0), 52 + bob * .5 - (k - 1) * 9 - lg); chest = c.chest = (31 + s.get('cx', 0) + lean * .45, hip[1] - (9.5 + s.get('tall', 0)) * k + bob * .5)
    hd = c.hd = (35.5 + s.get('nx', 0) * k + lean, chest[1] - (7.2 + s.get('ny', 0)) * k + bob * .4 + p.get('nod', 0)); sh = c.sh = (chest[0] + .5 + s.get('sx', 0), chest[1] - .5 + s.get('sy', 0)); c.ll = 5.6 * k + lg * .55
    wpn = p.get('wpn', -40); wpn = s.get('rest', {}).get(wpn, wpn); lgs = p.get('legs', ((-3.5, 0), (3, 0))); wide = s.get('stride', 1.0); legsk = o.get('pants', skin)
    s.get('behind') and s['behind'](f, c)
    if o.get('cape'): f.plate([(chest[0] - 1, chest[1] - 4), (chest[0] - 7 * k, chest[1] + 3), (hip[0] - 9 - c.fl, G - 6 - abs(c.fl) * .4), (hip[0] - 3 - c.fl * .4, G - 4), (hip[0] + 2, hip[1])], o['cape'], n=(-.35, -.1))
    fv = p.get('far', (6, 8)); DRAW[0] = p.get('draw', 0)
    if o['weapon'] in TWO and not o.get('off'): a_ = p.get('arm', (7, 7)); ln = s.get('reach', 1.0); g_ = pol((sh[0] + a_[0] * ln, sh[1] + .8 + a_[1] * ln), wpn, TWO[o['weapon']]); fv = ((g_[0] - sh[0] + 2.2) / ln, (g_[1] - sh[1]) / ln)
    if o.get('quiver'): quiver(f, (chest[0] - 6 * k, chest[1] + 5 * k), (chest[0] - 9.4 * k, chest[1] - 4 * k), k, o['quiver'])
    fh = arm(f, c, (sh[0] - 2.2, sh[1]), fv, far(skin), far(o.get('sleeve', skin)), True)
    if o.get('off') == 'shield': f.ball((fh[0] + 1, fh[1]), 5 * k, 6.4 * k, o.get('shc', 'wood')); f.ball((fh[0] + 1.4, fh[1]), 1.8, 2, 'steel')
    def foot(i): z = lgs[i]; return (hip[0] + z[0] * wide + (0 if i == 0 else 1), G - 2 - z[1])
    if s.get('legs'): s['legs'](f, c, lgs)
    elif not o.get('robe'): leg(f, c, (hip[0] - 1.5, hip[1]), foot(0), far(legsk), far(o.get('boot', skin)), True); leg(f, c, (hip[0] + 1, hip[1]), foot(1), legsk, o.get('boot', skin), False)
    else:
        z = lgs[1][0] * .35; f.ball((hip[0] + lgs[0][0] * .6, G - 2 - lgs[0][1] * .4), 3 * q, 1.8 * q, far(o.get('boot', skin)), cut=lambda x, y: y < 1.6); f.ball((hip[0] + 2 + lgs[1][0] * .6, G - 2 - lgs[1][1] * .4), 3.2 * q, 1.9 * q, o.get('boot', skin), cut=lambda x, y: y < 1.6); fl = c.fl
        f.plate([(chest[0] - 5 * k * t, chest[1]), (hip[0] - 6.4 * k * t, hip[1]), (hip[0] - 9 * k * t - fl * .7, G - 4), (hip[0] - 3 * k, G - 3), (hip[0] + 2 * k + z, G - 4.4), (hip[0] + 8 * k * t + z, G - 3.6), (hip[0] + 6 * k * t, hip[1]), (chest[0] + 5 * k * t, chest[1])], o['tunic'], n=(-.05, 0), curve=.8)
        f.line((hip[0] - 8.6 * k * t - fl * .7, G - 5), (hip[0] + 7.6 * k * t + z, G - 5), o.get('trim', 'gold:3')); f.line((hip[0] - 2, hip[1] + 2), (hip[0] - 3 - fl * .3, G - 6), T(o['tunic'], 1))
    s['torso'](f, c)
    if o.get('ruff'): f.ball((chest[0] + 1, chest[1] - 2.4), 7.4 * k * min(1, t + .1), 3.6 * k, o['ruff'], bias=.05)
    s['head'](f, c)
    if o.get('pauldron'): f.ball((sh[0] - .5, sh[1] + .4), 4.4 * q, 3.6 * q, o['pauldron'], cut=lambda x, y: y < 2.6)
    s.get('over') and s['over'](f, c)
    a = p.get('arm', (7, 7)); ln = s.get('reach', 1.0); h = (sh[0] + a[0] * ln, sh[1] + .8 + a[1] * ln); HELD[o['weapon']](f, h, wpn, o); arm(f, c, (sh[0], sh[1] + .8), a, skin, o.get('sleeve', skin), False)
    if o.get('robe') and s.get('hand') != 'bone': e = (sh[0] + a[0] * .62, sh[1] + .8 + a[1] * .62); f.ball(e, 3.0 * k * t, 3.2 * k, o['sleeve'])
    if p.get('glow') and WAY[o['weapon']] == 'cast': u = pol(h, p.get('wpn', -40), 16); [f.px(*pol(u, i * 60 + 20, 6), o.get('orb', 'magic_green') + ':%d' % (4 if i % 2 else 3), False) for i in range(6)]
    return f.done()

# ------------------------------------------------------------------ from the front and from behind
def legf(f, c, x0, x1, hip, lf, col, boot, z):
    k, q, w, L = c.k, c.q, c.w, c.s.get('leg_', 'plain'); y = G - 2 - lf
    if L.startswith('digi'):
        kn = (x1 + z * 1.4 * k, (hip + y) / 2 - 1.4 * k); hk = (x1 - z * .4, y - 5.4 * k); f.limb((x0, hip), kn, w(3.6), w(2.7), col); f.limb(kn, hk, w(2.5), w(1.6), col); f.limb(hk, (x1, y - 1), w(1.5), w(1.3), boot if L != 'digi-paw' else col)
        if L == 'digi-hoof': f.plate([(x1 - 2.2 * q, y - 2 * q), (x1 + 2.2 * q, y - 2 * q), (x1 + 2.8 * q, y + 2), (x1 - 2.8 * q, y + 2)], c.o.get('hoof', 'coal'), n=(0, -.3)); f.line((x1 - .5, y), (x1 - .5, y + 1.6), T(c.o.get('hoof', 'coal'), 0)); [f.line((kn[0] + d * q, kn[1] + 1), (kn[0] + d * 1.2 * q, kn[1] + 4.4 * q), T(col, 1)) for d in (-1.6, .2, 1.8)]
        elif L == 'digi-talon': [f.limb((x1, y - .4), (x1 + d * q, y + 1.6), 1.0 * q, .6, boot) for d in (-3, 0, 3)]
        else: f.ball((x1, y + .2), 2.9 * q, 2.0 * q, col if L == 'digi-paw' else boot, cut=lambda a, b: b < 1.8); L == 'digi-claw' and not c.back and [f.px(x1 + d * q - .5, y + 1, 'petal_white:3') for d in (-1.6, 0, 1.6)]
    elif L == 'bone': kn = (x1 + z * .4, (hip + y) / 2); f.limb((x0, hip), kn, 1.5 * q, 1.1 * q, col); f.limb(kn, (x1, y - 1), 1.3 * q, 1.0 * q, col); f.ball(kn, 1.8 * q, 1.7 * q, col); f.ball((x1 + z * .6, y + .6), 2.2 * q, 1.4 * q, col, cut=lambda a, b: b < 1.4)
    elif L == 'straw': f.limb((x0, hip), (x1, y - 2.6), w(2.9), w(2.3), col); [f.line((x1 + d * .8, y - 2.6), (x1 + d * 1.4, y + 1.6), T('straw', 3 if d % 2 else 2)) for d in (-2, -1, 0, 1, 2)]
    elif L == 'stub': f.limb((x0, hip), (x1, y - 1.6), w(3.4), w(3.1), col); f.ball((x1 + z * .4, y), 3.3 * q, 2.3 * q, boot, cut=lambda a, b: b < 1.8)
    else:
        f.limb((x0, hip), (x1, y - 3), 3.0 * c.q * c.t, 2.3 * c.q * c.t, col)
        if L == 'web': f.plate([(x1 - 2 * q, y - 2), (x1 + 2 * q, y - 2), (x1 + (4.4 if z > 0 else 3) * q, y + 2), (x1 - (4.4 if z < 0 else 3) * q, y + 2)], boot, n=(0, -.4)); [f.line((x1, y - 1), (x1 + d * q, y + 1.6), T(boot, 1)) for d in (-2, 2)]
        else: f.ball((x1 + z * .4, y), 3.0 * q, 2.4 * q, boot, cut=lambda a, b: b < 1.8)
def quiver(f, a, b, k, col):
    d = (b[0] - a[0], b[1] - a[1]); n = max(.1, math.hypot(*d)); u = (d[0] / n, d[1] / n); [(f.line((b[0] + i * 1.5 * k, b[1]), (b[0] + i * 1.8 * k + u[0] * 4 * k, b[1] + u[1] * 4 * k), 'wood:4', False), f.limb((b[0] + i * 1.8 * k + u[0] * 3 * k, b[1] + u[1] * 3 * k), (b[0] + i * 1.8 * k + u[0] * 5.4 * k, b[1] + u[1] * 5.4 * k), 1.0 * k, .8 * k, ('cloth_white', 'cloth_red', 'cloth_white')[i + 1])) for i in (-1, 0, 1)]
    f.limb(a, b, 2.4 * k, 2.8 * k, col); f.line((b[0] - 2 * k, b[1] + 1.4), (b[0] + 2 * k, b[1] + 1.4), 'gold:3')
def frontal(o, back, step, bob, act, s):
    DRAW[0] = 1 if act == 'up' else 0
    if act: step = (1 if back else -1) * (1 if act == 'hit' else -1); bob = -.6 if act == 'up' else 2.2
    c = C(); c.o, c.s, c.back, c.act, c.step = o, s, back, act, step; c.front = True; k = c.k = o['k']; q = c.q = 1 + (k - 1) * .75; t = c.t = o.get('thin', 1.0) * s.get('thin', 1.0); c.w = lambda v: v * q * t; lg = c.lg = o.get('leg', 0) + s.get('leg', 0)
    wd = s.get('W', W); f = Fig(wd, (wd - 64) / 2, wd - 64); cx = c.cx = 32; hip = c.hip = 52 - (k - 1) * 9 + bob - lg; ch = c.ch = hip - (9 + s.get('tall', 0)) * k; hy = c.hy = ch - (6.4 + s.get('ny', 0) - (0 if back else s.get('low', 0))) * k + (1 if not back else 0); skin = o['skin']; w = q * t; sd = 1 if back else -1; sw_ = s.get('wide', 6.0); A = s.get('arm_', (2.6, 2.1, 1.9, 1.7)); ln = s.get('reach', 1.0); hk = s.get('hand', 'ball'); mt = o.get('mitt', skin); slv = o.get('sleeve', skin); bony = hk == 'bone' and slv == skin
    def lim(a, b, r0, r1, col): f.limb(a, b, (1.3 if bony else r0) * (q if bony else w), (1.1 if bony else r1) * (q if bony else w), col); bony and f.ball(b, 1.5 * q, 1.5 * q, col)
    def blow():
        x, y, a, fs = BLOW[WAY[o['weapon']]][act][1 if back else 0]; a = a if back else -180 - a; h = (cx + sd * x * k, ch + y * k); s0 = (cx + sd * sw_ * k * t, ch + .6); e = knee(s0, h, 6.8 * k * ln, 6.6 * k * ln, sd if act == 'up' else -sd)
        def held(): FL[0] = sd; FS[0] = fs; HELD[o['weapon']](f, h, a, o); FL[0] = 1; FS[0] = 1.
        act == 'up' and held(); lim(s0, e, A[0], A[1] * (1.3 if o.get('robe') else 1), slv); lim(e, h, A[2], A[3], skin); act == 'up' or held(); hand(f, h, q, mt, hk)
        if o.get('pauldron'): f.ball((cx + sd * (sw_ + 1) * k, ch - 1), 4 * q, 3.2 * q, o['pauldron'], cut=lambda x, y: y < 2.4)
        if WAY[o['weapon']] == 'cast': u = pol(h, a, 16 * fs); [f.px(*pol(u, i * 60 + 20, 6), o.get('orb', 'magic_green') + ':%d' % (4 if i % 2 else 3), False) for i in range(6)]
    if act == 'hit' and back: blow()
    if not back: s.get('behindf') and s['behindf'](f, c)
    if o.get('quiver') and not back: quiver(f, (cx + 4 * k, ch + 3 * k), (cx + 9 * k, ch - 6 * k), k, o['quiver'])
    if o.get('cape') and not back: f.plate([(cx - 6 * k, ch - 2), (cx + 6 * k, ch - 2), (cx + 9 * k, G - 6), (cx - 9 * k, G - 6)], o['cape'], n=(0, .2), bias=-.25)
    fw = s.get('stance', 4.4)
    if s.get('legsf'): s['legsf'](f, c)
    elif o.get('robe'): [f.ball((cx + z * 4 * k, G - 2 - (1.6 if z == step else 0)), 3 * q, 2 * q, o.get('boot', skin), cut=lambda x, y: y < 1.6) for z in (-1, 1)]
    else: [legf(f, c, cx + z * 3 * k * t, cx + z * fw * k, hip, 2.2 if z == step else 0, o.get('pants', skin), o.get('boot', skin), z) for z in (-1, 1)]
    for z in ((-sd,) if act else (-1, 1)): sw = z * step * 1.2; e = (cx + z * (sw_ + 3.4) * k * t, ch + 6 * k * ln); h = (cx + z * (sw_ + 2.6) * k, ch + 11.5 * k * ln + sw); lim((cx + z * sw_ * k * t, ch), e, A[0], A[1] * (1.3 if o.get('robe') else 1), slv); lim(e, h, A[2], A[3], skin)
    if o.get('robe'): f.plate([(cx - 5.6 * k * t, ch), (cx + 5.6 * k * t, ch), (cx + 8.6 * k * t, G - 4), (cx + 3, G - 3), (cx - 3, G - 4), (cx - 8.6 * k * t, G - 3.4)], o['tunic'], n=(0, 0), curve=.8); f.line((cx - 8 * k * t, G - 5), (cx + 8 * k * t, G - 5), o.get('trim', 'gold:3')); not back and f.line((cx, hip + 2), (cx, G - 6), T(o['tunic'], 1))
    s['torsof'](f, c)
    if back: s.get('behindf') and s['behindf'](f, c)
    if o.get('cape') and back: f.plate([(cx - 6.5 * k, ch - 3), (cx + 6.5 * k, ch - 3), (cx + 9.4 * k + step, G - 5), (cx + 3, G - 4), (cx - 3 + step, G - 6), (cx - 9.4 * k + step, G - 4)], o['cape'], n=(0, .1)); [f.line((cx + z * 3, ch + 4), (cx + z * 4 + step, G - 7), T(o['cape'], 1)) for z in (-1, 1)]
    if o.get('quiver') and back: quiver(f, (cx + 3 * k, ch + 7 * k), (cx - 4 * k, ch - 3 * k), k, o['quiver'])
    if o.get('ruff'): f.ball((cx, ch - 2), 8.6 * k * min(1, t + .1), 3.8 * k, o['ruff'], bias=.05)
    if o.get('pauldron'): [f.ball((cx + z * (sw_ + 1) * k, ch - 1), 4 * q, 3.2 * q, o['pauldron'], cut=lambda x, y: y < 2.4) for z in (-1, 1)]
    s['headf'](f, c); s.get('overf') and s['overf'](f, c)
    low = (cx - sd * (sw_ + 2.6) * k, ch + 12 * k * ln)
    def off(): hand(f, low, q, mt, hk); o.get('off') == 'shield' and (f.ball((low[0], low[1] - 2 * k), 5 * k, 6.4 * k, o.get('shc', 'wood')), f.ball((low[0], low[1] - 2 * k), 1.8, 2, 'steel'))
    if act:
        off()
        if not (act == 'hit' and back): blow()
        return f.done()
    cast = WAY[o['weapon']] in ('cast', 'thrust'); DRAW[0] = 0; h = (cx + sd * (sw_ + 3) * k, ch + 12 * k * ln - (3 if cast else 0)); FL[0] = sd; HELD[o['weapon']](f, h, (0 if back else 180) if o['weapon'] == 'bow' else -90 if cast else (-80 if back else -100), o); FL[0] = 1; hand(f, h, q, mt, hk); off(); return f.done()

# ------------------------------------------------------------------ what most of them wear on the body
def belt(f, c, x0, x1, y): f.line((x0, y - 2), (x1, y - 2), T(c.o.get('belt', 'leather'), 1)); f.line((x0, y - 1), (x1, y - 1), T(c.o.get('belt', 'leather'), 3))
def clothes(f, c):
    """A tunic, a plate over the chest, a skirt and a belt, side on."""
    o, k, t, hip, ch = c.o, c.k, c.t, c.hip, c.chest; f.limb(hip, ch, c.w(5.0), c.w(5.8), o['tunic'])
    if o.get('chest'): f.ball((ch[0] + 1.6, ch[1] + 2.4 * k), 4.6 * k * t, 5 * k, o['chest'])
    if not o.get('robe'): f.plate([(hip[0] - 5.6 * k * t, hip[1] - 2), (hip[0] + 5.6 * k * t, hip[1] - 2), (hip[0] + 6 * k * t, hip[1] + 4), (hip[0] + 2, hip[1] + 2.6), (hip[0] - 1, hip[1] + 4.4), (hip[0] - 6 * k * t, hip[1] + 3)], o.get('skirt', o['tunic']), n=(-.05, .25))
    belt(f, c, hip[0] - 5 * k * t, hip[0] + 5 * k * t, hip[1]); f.px(hip[0] + 2, hip[1] - 1, 'gold:4'); f.px(hip[0] + 2, hip[1] - 2, 'gold:5')
    if o.get('sash'): f.line((ch[0] + 4 * k, ch[1] - 3), (hip[0] - 4 * k, hip[1] - 3), T(o['sash'], 3)); f.line((ch[0] + 4 * k, ch[1] - 2), (hip[0] - 4 * k, hip[1] - 2), T(o['sash'], 1))
def clothesf(f, c):
    o, k, t, w, cx, hip, ch = c.o, c.k, c.t, c.w, c.cx, c.hip, c.ch; b = c.s.get('broad', 1.0); f.limb((cx, hip), (cx, ch), w(6), w(6.8) * b, o['tunic'])
    if o.get('chest') and not c.back: f.ball((cx, ch + 2.4 * k), 5.4 * k * t * b, 5.2 * k, o['chest'])
    if not o.get('robe'): f.plate([(cx - 6.4 * k * t, hip - 2), (cx + 6.4 * k * t, hip - 2), (cx + 7 * k * t, hip + 3.6), (cx + 2, hip + 2.6), (cx - 2, hip + 4.2), (cx - 7 * k * t, hip + 3)], o.get('skirt', o['tunic']), n=(0, .25))
    belt(f, c, cx - 6 * k * t, cx + 6 * k * t, hip); c.back or (f.px(cx, hip - 1, 'gold:5'), f.px(cx - 1, hip - 1, 'gold:4'))
    if o.get('sash') and not c.back: f.line((cx + 5 * k, ch - 2), (cx - 5 * k, hip - 3), T(o['sash'], 3)); f.line((cx + 5 * k, ch - 1), (cx - 5 * k, hip - 2), T(o['sash'], 1))
def neck(f, c, r0=3.4, r1=3.2, col=None): f.limb((c.chest[0] + 1, c.chest[1] - 3 * c.k), (c.hd[0] - 1, c.hd[1] + 2), r0 * c.q * c.t, r1 * c.q * c.t, col or c.o['skin'])
def hat(f, c, hd, q, view, p=None): HATS[c.o['hat']](f, hd, q, p if p is not None else (c.p if not c.front else {}), c.o, view)
def jaw(c): return c.p.get('jaw', 0) if not c.front else {None: 0, 'up': 1.4, 'hit': 2.6}[c.act]

# ================================================================== the satyrs of Thornwood: goat below, goat above, a shaggy pelt between
def horns_ram(f, x, y, q, col, z, side):
    P = [(x, y), (x + z * 3.4 * q, y - 5 * q), (x + z * 8.4 * q, y - 5.6 * q), (x + z * 10.6 * q, y - 1.4 * q)] if side else [(x, y), (x + z * 4.4 * q, y - 5.4 * q), (x + z * 8.6 * q, y - 3.6 * q), (x + z * 8.8 * q, y + 1.4 * q)]; R = (2.5, 2.1, 1.5, .5)
    for i in (2, 1, 0): f.limb(P[i], P[i + 1], R[i] * q, R[i + 1] * q, col)
    for i in range(3): m = ((P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2); f.px(m[0], m[1], T(col, 1)); f.px(m[0], m[1] + 1, T(col, 1))
def satyr_behind(f, c): b = (c.hip[0] - 4 * c.k, c.hip[1] - 2); f.plate([b, (b[0] - 5 * c.q, b[1] - 4 * c.q + c.tl), (b[0] - 6 * c.q, b[1] - .4 + c.tl), (b[0] - 1, b[1] + 3)], c.o['fur'], n=(-.3, -.2))
def satyr_torso(f, c):
    o, k, t, hip, ch = c.o, c.k, c.t, c.hip, c.chest
    f.limb(hip, ch, c.w(4.7), c.w(5.8), o.get('tunic', o['skin']))
    if o.get('chest'): f.ball((ch[0] + 1.6, ch[1] + 2.4 * k), 4.6 * k * t, 5 * k, o['chest'])
    if not o.get('robe'):
        F_ = o['fur']; f.ball((hip[0], hip[1] + .6), 6.6 * k * t, 4.2 * k, F_); [f.plate([(hip[0] + (d - 1.6) * k, hip[1] + 1), (hip[0] + (d + 1.6) * k, hip[1] + 1), (hip[0] + (d - .4) * k, hip[1] + 6.4 * k)], F_, n=(-.1, .1)) for d in (-4, -.8, 2.6)]
    belt(f, c, hip[0] - 5.4 * k * t, hip[0] + 5.4 * k * t, hip[1]); o.get('sash') and (f.line((ch[0] + 4 * k, ch[1] - 3), (hip[0] - 4 * k, hip[1] - 3), T(o['sash'], 3)), f.line((ch[0] + 4 * k, ch[1] - 2), (hip[0] - 4 * k, hip[1] - 2), T(o['sash'], 1)))
def satyr_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; sk_ = o['fur']; fc = o.get('faceC', o['skin']); j = p.get('jaw', 0); e = p.get('ear', 0); neck(f, c, 3.6, 3.2, sk_)
    if o.get('robe') or o['hat'] != 'none': pass
    horns_ram(f, x - 1 * q, y - 4.6 * q, q, far(o.get('horn', 'marble')), -1, True)
    f.plate([(x + 3 * q, y + 4 * q), (x + 8 * q, y + 4.6 * q), (x + 5.6 * q, y + 11 * q + p.get('tail', 0) * .5), (x + 3.4 * q, y + 8 * q)], o.get('beard', sk_), n=(0, .1))
    if j: f.limb((x + 2 * q, y + 3 * q), (x + 8 * q, y + (4 + j) * q), 2.0 * q, 1.4 * q, fc); f.line((x + 4 * q, y + 3 * q), (x + 8.4 * q, y + 3.6 * q), 'cloth_red:1')
    f.ball((x, y - .6 * q), 6.4 * q, 5.8 * q, sk_); f.limb((x + 2.4 * q, y + .4 * q), (x + 9.4 * q, y + 2.4 * q), 4.0 * q, 2.6 * q, fc, bias=.06); f.px(x + 11 * q, y + 1.4 * q, 'ink:0'); f.line((x + 5.4 * q, y + 4.0 * q), (x + 11 * q, y + 3.8 * q), T(fc, 0)); eye(f, x + 3.4 * q, y - 1.8 * q, o.get('eye', 'petal_yellow'), p.get('shut'))
    f.line((x + 1.6 * q, y - 3.6 * q), (x + 5.4 * q, y - 2.8 * q), T(sk_, 0)); o['hat'] != 'none' and hat(f, c, (x - .4, y - .2), q * .92, 0)
    f.plate([(x - 2 * q, y - 1.6 * q), (x - 7 * q, y - 1 * q + e * .5), (x - 11 * q, y + 2.4 * q + e), (x - 6 * q, y + 2.6 * q + e * .4), (x - 2 * q, y + 1.6 * q)], sk_, n=(-.2, -.1)); f.line((x - 3 * q, y + .4 * q), (x - 8 * q, y + 1.4 * q + e * .6), T(fc, 2)); horns_ram(f, x + .6 * q, y - 5 * q, q, o.get('horn', 'marble'), -1, True)
def satyr_torsof(f, c):
    o, k, t, cx, hip, ch, w = c.o, c.k, c.t, c.cx, c.hip, c.ch, c.w; f.limb((cx, hip), (cx, ch), w(5.4), w(6.8), o.get('tunic', o['skin'])); o.get('chest') and not c.back and f.ball((cx, ch + 2.4 * k), 5.4 * k * t, 5.2 * k, o['chest'])
    if not o.get('robe'): f.ball((cx, hip + .6), 7.0 * k * t, 4.4 * k, o['fur']); [f.plate([(cx + (d - 1.8) * k, hip + 1), (cx + (d + 1.8) * k, hip + 1), (cx + d * 1.1 * k, hip + 6 * k)], o['fur'], n=(0, .1)) for d in (-4.4, -1.4, 1.6, 4.6)]
    belt(f, c, cx - 6 * k * t, cx + 6 * k * t, hip); o.get('sash') and not c.back and (f.line((cx + 5 * k, ch - 2), (cx - 5 * k, hip - 3), T(o['sash'], 3)), f.line((cx + 5 * k, ch - 1), (cx - 5 * k, hip - 2), T(o['sash'], 1)))
def satyr_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; sk_ = o['fur']; fc = o.get('faceC', o['skin']); j = jaw(c)
    [f.plate([(cx + z * 4 * q, y - 1.6 * q), (cx + z * 9 * q, y - 1 * q), (cx + z * 13 * q, y + 2.6 * q), (cx + z * 8 * q, y + 2.6 * q), (cx + z * 4.6 * q, y + 1.6 * q)], sk_, n=(z * .15, -.1)) for z in (-1, 1)]
    if not b: f.plate([(cx - 2.6 * q, y + 6 * q), (cx + 2.6 * q, y + 6 * q), (cx + 1.4 * q, y + 11 * q), (cx, y + 13 * q), (cx - 1.6 * q, y + 11 * q)], o.get('beard', sk_), n=(0, .1))
    f.ball((cx, y - .6 * q), 6.7 * q, 6.0 * q, sk_)
    if not b:
        f.ball((cx, y + 3.4 * q), 4.0 * q, 3.9 * q, fc, bias=.06); [f.px(cx + z * 1.6 * q - .5, y + 3.2 * q, 'ink:0') for z in (-1, 1)]; f.line((cx - 2.6 * q, y + 5.4 * q), (cx + 2.2 * q, y + 5.4 * q), T(fc, 0)); [eye(f, cx + z * 3.6 * q, y - 1.4 * q, o.get('eye', 'petal_yellow')) for z in (-1, 1)]
        j and f.plate([(cx - 2.4 * q, y + 5 * q), (cx + 2.2 * q, y + 5 * q), (cx + 1.6 * q, y + (6 + j) * q), (cx - 1.8 * q, y + (6 + j) * q)], MAW, edge=False)
    o['hat'] != 'none' and hat(f, c, (cx, y), q * .92, 2 if b else 1); [horns_ram(f, cx + z * 2.6 * q, y - 5 * q, q, o.get('horn', 'marble'), z, False) for z in (-1, 1)]

# ================================================================== the straw men of Emberleaf Vale: a coat on a pole, stuffed
def straw_behind(f, c): x, y = c.sh; k = c.k; f.limb((x - 10 * k, y - 1.2), (x + 8 * k, y - 2.4), 1.0, 1.0, 'wood_dark')      # the pole through the shoulders
def straw_torso(f, c):
    o, k, t, hip, ch = c.o, c.k, c.t, c.hip, c.chest; f.limb((ch[0] - .6, ch[1] - 5 * k), (hip[0], hip[1] + 5), 1.0, 1.0, 'wood_dark')
    f.limb((hip[0], hip[1]), ch, c.w(5.2), c.w(5.6), o['tunic']); f.plate([(ch[0] + 1.6 * k, ch[1] - 3), (ch[0] + 5.4 * k * t, ch[1] - 1), (hip[0] + 5 * k * t, hip[1] - 3), (hip[0] + 1.4, hip[1] - 2)], o.get('chest', 'straw'), n=(.1, 0)); [f.line((ch[0] + (2 + i) * k, ch[1] + i * 2.4 * k), (ch[0] + (5 + i % 2) * k, ch[1] + (i * 2.4 + 1) * k), 'straw:%d' % (1 + i % 2)) for i in range(3)]
    f.plate([(hip[0] - 5.8 * k * t, hip[1] - 2), (hip[0] + 5.6 * k * t, hip[1] - 2), (hip[0] + 7 * k * t + c.fl * -.3, hip[1] + 6 * k), (hip[0] + 3 * k, hip[1] + 4 * k), (hip[0], hip[1] + 7 * k), (hip[0] - 3.4 * k, hip[1] + 4.6 * k), (hip[0] - 7.4 * k * t - c.fl * .5, hip[1] + 7 * k)], o.get('skirt', o['tunic']), n=(-.05, .2)); belt(f, c, hip[0] - 5 * k * t, hip[0] + 5 * k * t, hip[1]); f.line((hip[0] + 3, hip[1]), (hip[0] + 4, hip[1] + 4 * k), 'straw:2')
    o.get('patch') and f.plate([(hip[0] - 3 * k, hip[1] - 7 * k), (hip[0], hip[1] - 7.4 * k), (hip[0] + .4, hip[1] - 4 * k), (hip[0] - 2.8 * k, hip[1] - 3.6 * k)], o['patch'], n=(-.1, -.1))
def pumpkin(f, x, y, q, o, view, j=0, shut=False):
    for d in (-4.4, 4.4, -2.2, 2.2, 0): f.ball((x + d * q, y), (3.4 if d else 4.2) * q, 6.6 * q, 'leaf_autumn', edge=abs(d) > 3)
    f.limb((x, y - 6 * q), (x - 1.6 * q, y - 9.6 * q), 1.5 * q, 1.0 * q, 'reed'); g = lambda *p: f.plate([(x + a * q, y + b * q) for a, b in p], ['fire:3', 'fire:4', 'fire:4', 'fire:5', 'fire:5'], edge=False)
    if view == 0:
        g((1.6, -2.8), (5.2, -1.8), (3.0, .4)); g((0, 2.2), (7.0, 1.4), (5.4, 4.6 + j * .5), (4.0, 3.2), (2.8, 5 + j * .5), (1.2, 3.4))
    elif view == 1: [g((z * 5.2, -2.8), (z * 1.4, -1.8), (z * 3.2, .6)) for z in (-1, 1)]; g((-5, 1.8), (-2, 2.6), (0, 2.2), (2, 2.6), (5, 1.8), (3.4, 4.8 + j * .4), (1.6, 3.8), (0, 5.2 + j * .4), (-1.6, 3.8), (-3.4, 4.8 + j * .4))
def straw_head(f, c):
    o, q = c.o, c.q; x, y = c.hd; x -= 2 * q
    f.limb((c.chest[0], c.chest[1] - 2), (x, y + 3), 1.6 * q, 1.6 * q, 'straw')
    if o.get('face') == 'pumpkin': pumpkin(f, x, y, q, o, 0, c.p.get('jaw', 0)); o['hat'] != 'none' and hat(f, c, (x - .6 * q, y - .6 * q), q * .94, 0)
    else: head(f, (x, y), q * o.get('hs', 1), c.p, o)
def straw_torsof(f, c):
    o, k, t, cx, hip, ch, w = c.o, c.k, c.t, c.cx, c.hip, c.ch, c.w; f.limb((cx, hip), (cx, ch), w(5.8), w(6.6), o['tunic'])
    if not c.back: f.plate([(cx - 2 * k, ch - 3), (cx + 2 * k, ch - 3), (cx + 2.4 * k, hip - 2), (cx - 2.4 * k, hip - 2)], o.get('chest', 'straw'), n=(0, 0)); [f.line((cx - 1.8 * k, ch + i * 2.6 * k), (cx + 1.6 * k, ch + (i * 2.6 + 1) * k), 'straw:%d' % (1 + i % 2)) for i in range(3)]
    f.plate([(cx - 6.4 * k * t, hip - 2), (cx + 6.4 * k * t, hip - 2), (cx + 8 * k * t, hip + 6 * k), (cx + 4 * k, hip + 4 * k), (cx + 1.4, hip + 6.6 * k), (cx - 2, hip + 4.4 * k), (cx - 4.4 * k, hip + 7 * k), (cx - 8 * k * t, hip + 5 * k)], o.get('skirt', o['tunic']), n=(0, .2)); belt(f, c, cx - 6 * k * t, cx + 6 * k * t, hip)
    o.get('patch') and f.plate([(cx + 2.6 * k, ch + 1), (cx + 5.4 * k, ch + .6), (cx + 5.6 * k, ch + 4 * k), (cx + 2.8 * k, ch + 4.4 * k)], o['patch'])
def straw_behindf(f, c): k = c.k; f.limb((c.cx - 13 * k, c.ch - 1), (c.cx + 13 * k, c.ch - 1), 1.0, 1.0, 'wood_dark') if not c.back else f.limb((c.cx - 13 * k, c.ch - 1.4), (c.cx + 13 * k, c.ch - 1.4), 1.1, 1.1, 'wood')
def straw_headf(f, c):
    o, q = c.o, c.q
    if o.get('face') == 'pumpkin': pumpkin(f, c.cx, c.hy, q, o, 2 if c.back else 1, jaw(c)); o['hat'] != 'none' and hat(f, c, (c.cx, c.hy - .6 * q), q * .94, 2 if c.back else 1)
    else: headf(f, (c.cx, c.hy), q * o.get('hs', 1), o, c.back, c.step)

# ================================================================== the crow folk, who came for the corn and stayed for the straw men
def crow_behind(f, c):
    o, k = c.o, c.k; b = (c.hip[0] - 3 * k, c.hip[1] - 1); [f.plate([b, (b[0] - 11 * k, b[1] + (3 + i * 2.4) * k + c.tl), (b[0] - 9 * k, b[1] + (6 + i * 2.2) * k + c.tl), (b[0], b[1] + 4 * k)], o['fur'], n=(-.3, -.1 + i * .1)) for i in (1, 0)]
def crow_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; F_ = o['fur']; j = p.get('jaw', 0); B = o.get('beak', 'coal'); neck(f, c, 4.2, 3.8, F_)
    j and f.plate([(x + 4 * q, y + 1 * q), (x + 12 * q, y + (2.6 + j) * q), (x + 5 * q, y + (3.6 + j * .6) * q)], B, n=(0, .3))
    f.ball((x - .4, y - 1 * q), 6.6 * q, 6.0 * q, F_); [f.plate([(x - (1 + i * 2) * q, y - (6 - i) * q), (x - (6 + i * 2.6) * q, y - (8.6 - i * 2) * q + p.get('ear', 0) * .4), (x - (4 + i * 2) * q, y - (3.6 - i) * q)], F_, n=(-.2, -.3)) for i in range(3)]
    f.plate([(x + 3 * q, y - 3.4 * q), (x + 8 * q, y - 2.8 * q), (x + 14.6 * q, y + 2.6 * q), (x + 9 * q, y + 2.2 * q), (x + 3.6 * q, y + 2 * q)], B, n=(-.05, -.35), curve=.5); f.line((x + 5 * q, y + 1.6 * q), (x + 13 * q, y + 2.4 * q), 'ink:0'); f.px(x + 6 * q, y - 1.4 * q, 'ink:0'); eye(f, x + 1.4 * q, y - 2 * q, o.get('eye', 'magic_gold'), p.get('shut'), True); o['hat'] != 'none' and hat(f, c, (x - 1 * q, y - .4 * q), q * .92, 0)
def crow_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; F_ = o['fur']; B = o.get('beak', 'coal'); j = jaw(c); f.ball((cx, y - .6 * q), 6.8 * q, 6.4 * q, F_); [f.plate([(cx + z * 2 * q, y - 5.6 * q), (cx + z * 5 * q, y - 9.4 * q), (cx + z * 5.6 * q, y - 3.6 * q)], F_, n=(z * .2, -.3)) for z in (-1, 1)]; f.plate([(cx - 1.6 * q, y - 6 * q), (cx, y - 10.6 * q), (cx + 1.6 * q, y - 6 * q)], F_)
    if not b:
        [eye(f, cx + z * 3.8 * q, y - 1.6 * q, o.get('eye', 'magic_gold'), big=True) for z in (-1, 1)]; j and f.plate([(cx - 2 * q, y + 3 * q), (cx + 2 * q, y + 3 * q), (cx, y + (8 + j) * q)], MAW); f.plate([(cx - 2.8 * q, y - 1.4 * q), (cx + 2.8 * q, y - 1.4 * q), (cx + 1.6 * q, y + 4 * q), (cx, y + 8 * q), (cx - 1.6 * q, y + 4 * q)], B, n=(0, -.25), curve=.7); f.line((cx - .5, y - 1 * q), (cx - .5, y + 6 * q), T(B, 4))
    o['hat'] != 'none' and hat(f, c, (cx, y), q * .92, 2 if b else 1)
def crow_behindf(f, c):
    if c.back: k = c.k; [f.plate([(c.cx - 2 * k, c.hip), (c.cx + 2 * k, c.hip), (c.cx + d * k + 1.8 * k, G - 7), (c.cx + d * k - 1.8 * k, G - 7)], c.o['fur'], n=(d * .05, .1)) for d in (-4, 4, 0)]
def crow_over(f, c):
    k, sh = c.k, c.sh; [f.plate([(sh[0] - 3 * k, sh[1] - 2 + i), (sh[0] + 1 * k, sh[1] - 1 + i), (sh[0] - (5 - i) * k, sh[1] + (7 + i * 1.6) * k)], c.o['fur'], n=(-.25, -.1)) for i in range(3)]
def crow_overf(f, c): k = c.k; [f.plate([(c.cx + z * 4.4 * k, c.ch - 3), (c.cx + z * 8.6 * k, c.ch - 1 + i), (c.cx + z * (10 - i) * k, c.ch + (6 + i * 1.6) * k)], c.o['fur'], n=(z * .2, -.1)) for z in (-1, 1) for i in range(3)]

# ================================================================== the finfolk and shark folk of the Saltwind Coast
def fin_behind(f, c):
    o, k = c.o, c.k; b = (c.hip[0] - 3 * k, c.hip[1] - .5); P = [b, (b[0] - 7 * k, b[1] + 3.4 + c.tl), (b[0] - 13 * k, b[1] + 1.4 + c.tl * 1.5)]; f.plate([(P[2][0] + 1.4, P[2][1]), (P[2][0] - 5.6 * k, P[2][1] - 6 * k + c.tl * .4), (P[2][0] - 3.6 * k, P[2][1]), (P[2][0] - 6 * k, P[2][1] + 5 * k + c.tl * .4)], o['finc'], n=(-.3, -.1)); f.limb(P[1], P[2], 2.8 * k, 1.6 * k, o['skin']); f.limb(P[0], P[1], 4 * k, 2.8 * k, o['skin'])
    if o.get('shark'): f.plate([(c.chest[0] - 4 * k, c.chest[1] - 2), (c.chest[0] - 12 * k, c.chest[1] - 6 * k + c.tl * .3), (c.chest[0] - 9 * k, c.chest[1] + 2 * k), (c.chest[0] - 4 * k, c.chest[1] + 5 * k)], o['skin'], n=(-.3, -.2))
def fish_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; S = o['skin']; B = o.get('belly', 'foam_'); j = p.get('jaw', 0); e = p.get('ear', 0)
    if o.get('shark'):
        x += .6 * q; f.limb((x - 2 * q, y + 3 * q), (x + 7 * q, y + (4 + j * .8) * q), 4.2 * q, 2.4 * q, B, bias=-.08); j and f.plate([(x + 2 * q, y + 1.6 * q), (x + 11 * q, y + 2 * q), (x + 8.6 * q, y + (4 + j) * q), (x + 3 * q, y + (3.4 + j * .6) * q)], MAW, edge=False)
        f.ball((x - 1.6 * q, y - .4 * q), 6.8 * q, 6.2 * q, S); f.limb((x + 1 * q, y - 1.2 * q), (x + 11.4 * q, y - 1.6 * q), 5.0 * q, 1.9 * q, S, bias=.05); [f.px(x + (4 + i * 1.8) * q, y + 2.2 * q, 'petal_white:4') for i in range(4)]; f.line((x + 2.6 * q, y + 1.6 * q), (x + 11 * q, y + 1.0 * q), T(S, 0))
        eye(f, x + 3.4 * q, y - 2.4 * q, o.get('eye', 'petal_yellow'), p.get('shut')); [f.line((x - (3 + i * 1.6) * q, y - .4 * q), (x - (3.4 + i * 1.6) * q, y + 3 * q), T(S, 0)) for i in range(3)]; o['hat'] == 'none' and f.plate([(x - 1 * q, y - 5 * q), (x - 6.4 * q, y - 13 * q + e * .4), (x - 7 * q, y - 3.4 * q)], S, n=(-.2, -.3))
    else:
        f.limb((x - 2 * q, y + 3 * q), (x + 6 * q, y + (4.2 + j * .7) * q), 4.4 * q, 3.0 * q, B, bias=-.05); j and f.plate([(x + 2 * q, y + 1.8 * q), (x + 9.4 * q, y + 1.4 * q), (x + 7.6 * q, y + (4 + j) * q), (x + 3 * q, y + (3.4 + j * .6) * q)], MAW, edge=False)
        f.ball((x - .6 * q, y - .8 * q), 8.0 * q, 6.4 * q, S); f.limb((x + 3 * q, y - .2 * q), (x + 7.6 * q, y + .8 * q), 4.6 * q, 3.2 * q, S, bias=.05); f.line((x + 2.4 * q, y + 2.8 * q), (x + 10 * q, y + 2 * q), T(S, 0)); f.ball((x + 3.6 * q, y - 2.6 * q), 2.7 * q, 2.7 * q, 'petal_white'); f.px(x + 4 * q, y - 2.6 * q, 'ink:0'); f.px(x + 5 * q, y - 2.6 * q, 'ink:0'); f.px(x + 4 * q, y - 1.6 * q, 'ink:0'); p.get('shut') and f.line((x + 1.6 * q, y - 2.4 * q), (x + 5.6 * q, y - 2.4 * q), 'ink:0')
        f.plate([(x - 2.4 * q, y - .6 * q), (x - 10 * q, y - 4.4 * q + e * .6), (x - 8.6 * q, y - .4 * q + e * .4), (x - 10.4 * q, y + 3.4 * q + e * .5), (x - 3 * q, y + 3 * q)], o['finc'], n=(-.2, -.1)); [f.line((x - 3.4 * q, y + .8 * q), (x - 9 * q, y + d * q + e * .5), T(o['finc'], 1)) for d in (-3, 2.4)]
        o['hat'] == 'none' and f.plate([(x + 3 * q, y - 6 * q), (x + 1 * q, y - 11.4 * q + e * .3), (x - 3 * q, y - 9 * q), (x - 6 * q, y - 11 * q + e * .4), (x - 7.4 * q, y - 4 * q)], o['finc'], n=(-.1, -.3))
    o['hat'] != 'none' and hat(f, c, (x - 1 * q, y - .6 * q), q * .98, 0)
    o.get('beard') and [f.limb((x + (2 + i * 2) * q, y + 5 * q), (x + (1 + i * 2.2) * q, y + (10 - abs(i - 1)) * q + c.tl * .4), 1.3 * q, .7, o['beard']) for i in range(3)]
def fish_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; B = o.get('belly'); j = jaw(c)
    if o.get('shark'):
        f.ball((cx, y + 1 * q), 7.4 * q, 6.4 * q, S)
        if not b:
            f.ball((cx, y + 4 * q), 5.8 * q, 3.6 * q, B); f.plate([(cx - 5 * q, y + 2.6 * q), (cx + 5 * q, y + 2.6 * q), (cx + 3.6 * q, y + (5 + j) * q), (cx - 3.6 * q, y + (5 + j) * q)], MAW, edge=False); [f.px(cx + d * q - .5, y + 2.8 * q, 'petal_white:4') for d in (-4, -2, 0, 2, 4)]; [f.px(cx + d * q - .5, y + (4.6 + j) * q, 'petal_white:3') for d in (-2.6, -.6, 1.6)]
            f.ball((cx, y - .6 * q), 4.4 * q, 3.4 * q, S, bias=.1); [f.px(cx + z * 1.6 * q - .5, y + .8 * q, 'ink:0') for z in (-1, 1)]; [eye(f, cx + z * 5 * q, y - 1.4 * q, o.get('eye', 'petal_yellow')) for z in (-1, 1)]
        o['hat'] == 'none' and f.plate([(cx - 1.4 * q, y - 3 * q), (cx, y - 12 * q), (cx + 1.8 * q, y - 3 * q)], S)
    else:
        [f.plate([(cx + z * 5 * q, y - .6 * q), (cx + z * 13 * q, y - 5 * q), (cx + z * 11.6 * q, y - .6 * q), (cx + z * 13 * q, y + 3.6 * q), (cx + z * 5.6 * q, y + 3.4 * q)], o['finc'], n=(z * .1, -.1)) for z in (-1, 1)]; f.ball((cx, y), 7.8 * q, 6.6 * q, S)
        if not b:
            f.ball((cx, y + 3.4 * q), 5.8 * q, 3.6 * q, B); f.plate([(cx - 4.6 * q, y + 2 * q), (cx + 4.6 * q, y + 2 * q), (cx + 3 * q, y + (3.4 + j) * q), (cx - 3 * q, y + (3.4 + j) * q)], MAW, edge=False); [(f.ball((cx + z * 4.6 * q, y - 2.6 * q), 2.7 * q, 2.7 * q, 'petal_white'), f.px(cx + z * 4.2 * q - .5, y - 2.6 * q, 'ink:0'), f.px(cx + z * 4.2 * q - .5, y - 1.6 * q, 'ink:0')) for z in (-1, 1)]
        o['hat'] == 'none' and f.plate([(cx - 2 * q, y - 4 * q), (cx - 1 * q, y - 11 * q), (cx + 1.4 * q, y - 11 * q), (cx + 2 * q, y - 4 * q)], o['finc'])
    o['hat'] != 'none' and hat(f, c, (cx, y - .4 * q), q * .98, 2 if b else 1)
    o.get('beard') and not b and [f.limb((cx + d * q, y + 6 * q), (cx + d * 1.2 * q, y + (11 - abs(d) * .4) * q), 1.3 * q, .7, o['beard']) for d in (-3, 0, 3)]
def fin_behindf(f, c):
    o, k = c.o, c.k
    if c.back: x = c.cx + c.step * 2; f.limb((c.cx, c.hip), (x, G - 8), 4 * k, 2 * k, o['skin']); f.plate([(x, G - 10), (x - 7 * k, G - 5), (x, G - 6.6), (x + 7 * k, G - 5)], o['finc']); o.get('shark') and f.plate([(c.cx - 2 * k, c.ch + 5 * k), (c.cx, c.ch - 5 * k), (c.cx + 2.4 * k, c.ch + 5 * k)], o['skin'], bias=.1)

# ================================================================== the lizard folk of Mirefen: long in the jaw, low in the neck, a heavy tail behind
def liz_behind(f, c):
    o, k = c.o, c.k; b = (c.hip[0] - 3, c.hip[1] + .4); P = [b, (b[0] - 7 * k, b[1] + 3 + c.tl), (b[0] - 14 * k, b[1] + 5 + c.tl * 1.4), (b[0] - 21 * k, b[1] + 2 + c.tl * 1.9)]; R = (4.6, 3.6, 2.3, .8); [f.limb(P[i], P[i + 1], R[i] * k, R[i + 1] * k, o['skin']) for i in (2, 1, 0)]; [f.plate([(P[i][0] - 1.6, P[i][1] - R[i] * k + .6), (P[i][0] - 4 * k, P[i][1] - (R[i] + 3.6) * k), (P[i][0] - 5 * k, P[i][1] - R[i] * k * .8)], o.get('crest', 'cloth_orange'), n=(-.2, -.3)) for i in (1, 2)]
def liz_torso(f, c):
    o, k, hip, ch = c.o, c.k, c.hip, c.chest
    if o.get('robe'): clothes(f, c); return
    f.limb(hip, ch, c.w(5.2), c.w(5.8), o.get('tunic', o['skin'])); f.limb((hip[0] + 2.4 * k, hip[1] - 1), (ch[0] + 3 * k, ch[1]), c.w(3.2), c.w(3.6), o.get('chest', o.get('belly', o['skin'])), edge=False); [f.line((hip[0] + 1.4 * k, hip[1] - (2 + i * 3) * k), (hip[0] + 6 * k, hip[1] - (1.6 + i * 3) * k), T(o.get('chest', o.get('belly', o['skin'])), 1)) for i in range(3)]
    f.plate([(hip[0] - 5.4 * k, hip[1] - 1), (hip[0] + 5.6 * k, hip[1] - 1), (hip[0] + 5 * k, hip[1] + 6 * k), (hip[0] + 1, hip[1] + 4 * k), (hip[0] - 3 * k, hip[1] + 6.6 * k)], o.get('skirt', 'leather'), n=(-.05, .2)); belt(f, c, hip[0] - 5 * k, hip[0] + 5.2 * k, hip[1]); [f.px(ch[0] + (d + 1) * k, ch[1] - 3.4 + abs(d) * .4, 'petal_white:4') for d in (0, 2, 4)]
def liz_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; S = o['skin']; B = o.get('belly', S); j = p.get('jaw', 0); e = p.get('ear', 0); f.limb((c.chest[0], c.chest[1] - 2), (x - 3 * q, y + 1), 4.2 * q, 3.8 * q, S); f.limb((c.chest[0] + 2.4 * q, c.chest[1] - 1), (x - 1 * q, y + 3 * q), 2.4 * q, 2.0 * q, B, edge=False)
    f.limb((x - 1 * q, y + 2.6 * q), (x + 11.4 * q, y + (3.4 + j) * q), 2.8 * q, 1.7 * q, B, bias=-.05); j and f.plate([(x + 2 * q, y + 1.6 * q), (x + 13 * q, y + 1.4 * q), (x + 11.6 * q, y + (3 + j) * q), (x + 3 * q, y + 3.4 * q)], MAW, edge=False)
    f.ball((x - 1.4 * q, y - .8 * q), 6.0 * q, 4.9 * q, S); f.limb((x + 1 * q, y - .4 * q), (x + 12.4 * q, y + .8 * q), 3.9 * q, 2.1 * q, S, bias=.06); f.px(x + 13.4 * q, y - .4 * q, 'ink:0'); f.line((x + 2 * q, y + 2.4 * q), (x + 13.4 * q, y + 2.2 * q), T(S, 0)); [f.px(x + (4 + i * 2.4) * q, y + 2.8 * q, 'petal_white:4') for i in range(4)]; f.ball((x + 1.6 * q, y - 3.4 * q), 2.5 * q, 2.1 * q, S); eye(f, x + 2.4 * q, y - 3 * q, o.get('eye', 'petal_yellow'), p.get('shut'))
    if o['hat'] == 'none': [f.plate([(x - (.6 + i * 2.4) * q, y - (5 - i * .8) * q), (x - (4.4 + i * 3) * q, y - (10.4 - i * 2) * q + e * .5), (x - (3.4 + i * 2.6) * q, y - (3.4 - i) * q)], o.get('crest', 'cloth_orange'), n=(-.2, -.2)) for i in range(4)]
    else: hat(f, c, (x - 1.4 * q, y - .4 * q), q * .86, 0)
def liz_torsof(f, c):
    o, k, cx, hip, ch, w = c.o, c.k, c.cx, c.hip, c.ch, c.w
    if o.get('robe'): clothesf(f, c); return
    f.limb((cx, hip), (cx, ch), w(5.6), w(6.6), o.get('tunic', o['skin']))
    if not c.back: f.limb((cx, hip - 1), (cx, ch + 1), w(3.6), w(4.4), o.get('chest', o.get('belly')), edge=False); [f.line((cx - 3.4 * k, hip - (2 + i * 3) * k), (cx + 3 * k, hip - (2 + i * 3) * k), T(o.get('chest', o.get('belly')), 1)) for i in range(3)]
    else: [f.plate([(cx - 1.8 * k, ch + (i * 4 - 1) * k), (cx - .4, ch + (i * 4 - 5) * k), (cx + 1.4 * k, ch + (i * 4 - 1) * k)], o.get('crest', 'cloth_orange')) for i in range(3)]
    f.plate([(cx - 6 * k, hip - 1), (cx + 6 * k, hip - 1), (cx + 5.4 * k, hip + 6 * k), (cx, hip + 4.4 * k), (cx - 5.4 * k, hip + 6.4 * k)], o.get('skirt', 'leather'), n=(0, .2)); belt(f, c, cx - 5.6 * k, cx + 5.6 * k, hip); c.back or [f.px(cx + d * k - .5, ch - 2 + abs(abs(d) - 4) * .5, 'petal_white:4') for d in (-4, -2, 0, 2, 4)]
def liz_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; B = o.get('belly', S); j = jaw(c); f.limb((cx, c.ch - 2), (cx, y + 1), 4.4 * q, 4.0 * q, S); f.ball((cx, y - .4 * q), 6.2 * q, 5.2 * q, S)
    if not b:
        [f.ball((cx + z * 4 * q, y - 3.6 * q), 2.3 * q, 2.1 * q, S) for z in (-1, 1)]; [eye(f, cx + z * 4 * q, y - 3.2 * q, o.get('eye', 'petal_yellow')) for z in (-1, 1)]; f.ball((cx, y + (4.4 + j * .5) * q), 3.6 * q, 2.6 * q, B); j and f.plate([(cx - 3 * q, y + 3.6 * q), (cx + 3 * q, y + 3.6 * q), (cx + 2.4 * q, y + (5 + j) * q), (cx - 2.4 * q, y + (5 + j) * q)], MAW, edge=False)
        f.ball((cx, y + 2.4 * q), 4.0 * q, 3.2 * q, S, bias=.1); [f.px(cx + z * 1.6 * q - .5, y + 2 * q, 'ink:0') for z in (-1, 1)]; [f.px(cx + z * 2.6 * q - .5, y + 5 * q, 'petal_white:4') for z in (-1, 1)]
    if o['hat'] == 'none': [f.plate([(cx - 1.6 * q, y - (4.4 - i * 3) * q), (cx, y - (10.6 - i * 3) * q), (cx + 1.6 * q, y - (4.4 - i * 3) * q)], o.get('crest', 'cloth_orange')) for i in range(3 if b else 1)]
    else: hat(f, c, (cx, y - .6 * q), q * .86, 2 if b else 1)
def liz_behindf(f, c):
    if c.back: k = c.k; s = c.step; f.limb((c.cx, c.hip), (c.cx + 5 + s * 2, G - 8), 4.2 * k, 3 * k, c.o['skin']); f.limb((c.cx + 5 + s * 2, G - 8), (c.cx + 14 + s * 3, G - 6), 3 * k, .9, c.o['skin'])

# ================================================================== the toad folk, Mirefen's witches: all mouth and belly
def toad_torso(f, c):
    o, k, hip, ch = c.o, c.k, c.hip, c.chest; f.ball((hip[0] + 1.4, hip[1] - 3.4 * k), 8.4 * k, 8.6 * k, o['tunic']); belt(f, c, hip[0] - 6.4 * k, hip[0] + 8.6 * k, hip[1] - 1); f.px(hip[0] + 4, hip[1] - 2, 'gold:4'); [f.ball((hip[0] + (d + 2) * k, hip[1] + 2.4 * k), 1.3 * k, 1.6 * k, x) for d, x in ((-4, 'magic_green'), (0, 'marble'), (4, 'berry'))]
def toad_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; x += .4 * q; S = o['skin']; B = o.get('belly', S); j = p.get('jaw', 0); f.ball((x + 1.6 * q, y + 3.6 * q), 8.6 * q, (4.4 + j * .5) * q, B, bias=-.05); j and f.plate([(x - 1 * q, y + 1.2 * q), (x + 11 * q, y + 1 * q), (x + 8 * q, y + (3.4 + j) * q), (x + 1 * q, y + (3 + j * .6) * q)], MAW, edge=False)
    f.ball((x + .6 * q, y - .6 * q), 8.4 * q, 5.4 * q, S); f.limb((x + 3 * q, y + .2 * q), (x + 8.4 * q, y + 1 * q), 4.0 * q, 2.4 * q, S, bias=.05); f.line((x - 1 * q, y + 2.6 * q), (x + 10.8 * q, y + 2 * q), T(S, 0)); f.px(x + 10 * q, y - .4 * q, 'ink:0'); [f.px(x + a * q, y + b * q, T(S, 4)) for a, b in ((-4, -1), (-2, 1), (-5, 1.4), (6, -1.4))]
    if o.get('hair'): f.plate([(x - 3 * q, y - 5 * q), (x - 8 * q, y - 3 * q), (x - 10 * q, y + 6 * q + c.tl), (x - 7.6 * q, y + 4 * q), (x - 6.4 * q, y + 8 * q + c.tl), (x - 4.4 * q, y + 2 * q)], o['hair'], n=(-.2, -.1), curve=.7)
    o['hat'] != 'none' and hat(f, c, (x - 3.4 * q, y - 2.6 * q), q * .9, 0)
    f.ball((x + 4.4 * q, y - 4.4 * q), 3.2 * q, 3.0 * q, S); f.ball((x + 5 * q, y - 4.4 * q), 2.0 * q, 1.9 * q, o.get('eye', 'magic_gold'), edge=False); f.line((x + (2.4 if p.get('shut') else 4) * q, y - 4.4 * q), (x + (7 if p.get('shut') else 6) * q, y - 4.4 * q), 'ink:0')
def toad_torsof(f, c): o, k = c.o, c.k; f.ball((c.cx, c.hip - 3.4 * k), 9.4 * k, 8.8 * k, o['tunic']); belt(f, c, c.cx - 8 * k, c.cx + 8 * k, c.hip - 1); c.back or [f.ball((c.cx + d * k, c.hip + 2 * k), 1.3 * k, 1.6 * k, x) for d, x in ((-5, 'magic_green'), (0, 'marble'), (5, 'berry'))]
def toad_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; B = o.get('belly', S); j = jaw(c); f.ball((cx, y), 9.6 * q, 5.6 * q, S)
    if not b:
        f.ball((cx, y + 3 * q), 8.2 * q, (3.4 + j * .4) * q, B); f.plate([(cx - 7.4 * q, y + 1.4 * q), (cx, y + 2.4 * q), (cx + 7.4 * q, y + 1.4 * q), (cx + 4 * q, y + (2.8 + j) * q), (cx - 4 * q, y + (2.8 + j) * q)], MAW, edge=False); [f.px(cx + z * 1.4 * q - .5, y - .4 * q, 'ink:0') for z in (-1, 1)]
    if o.get('hair'): [f.plate([(cx + z * 5 * q, y - 4 * q), (cx + z * 10 * q, y - 2 * q), (cx + z * 11 * q, y + 7 * q), (cx + z * 8.6 * q, y + 5 * q), (cx + z * 8 * q, y + 8 * q), (cx + z * 7.6 * q, y + 1 * q)], o['hair'], n=(z * .2, 0)) for z in (-1, 1)]; b and f.plate([(cx - 8 * q, y - 3 * q), (cx + 8 * q, y - 3 * q), (cx + 7 * q, y + 9 * q), (cx + 3 * q, y + 6 * q), (cx - 1 * q, y + 10 * q), (cx - 4 * q, y + 6 * q), (cx - 8 * q, y + 8 * q)], o['hair'], n=(0, -.1))
    o['hat'] != 'none' and hat(f, c, (cx, y - 3 * q), q * .9, 2 if b else 1)
    for z in (() if b else (-1, 1)): f.ball((cx + z * 5.6 * q, y - 4.0 * q), 3.2 * q, 3.0 * q, S); f.ball((cx + z * 5.6 * q, y - 4.0 * q), 2.0 * q, 1.9 * q, o.get('eye', 'magic_gold'), edge=False); f.line((cx + z * 5.6 * q - 1.4, y - 4.0 * q), (cx + z * 5.6 * q + .6, y - 4.0 * q), 'ink:0')

# ================================================================== the mushroom folk of Sporehollow: a stalk with a face, and a cap for a head
def capk(f, x, y, q, o, view, sway=0):
    S = o.get('caps', 'round'); H = o['hc']; sp = o.get('spots', 'cloth_white'); x += sway * .4
    if S == 'tall':
        f.ball((x, y - .4 * q), 11 * q, 3.0 * q, far(H)); f.plate([(x - 11.6 * q, y), (x - 8.6 * q, y - 6 * q), (x - 3 * q, y - 13 * q), (x - 2.6 * q + sway * .6, y - 19 * q), (x + 1 * q + sway, y - 21 * q), (x + 3 * q, y - 13 * q), (x + 8.4 * q, y - 6 * q), (x + 11.6 * q, y), (x, y + 1.4 * q)], H, n=(-.05, -.15), curve=.75); D = ((-6, -4.4), (0, -8), (4.6, -4), (-1.4, -14), (-9, -1.6), (8.6, -1.4))
    elif S == 'wide':
        f.ball((x, y - 1 * q), 15 * q, 4.0 * q, far(H)); f.ball((x, y - 2.4 * q), 15.6 * q, 8.4 * q, H, cut=lambda u, v: v < 2.2 * q); D = ((-10, -4), (-4, -8.6), (3, -6), (9, -5.4), (12.6, -1.6), (-13, -1)); [f.line((x + d * q, y + .6 * q), (x + (d + sway * .1) * q, y + (4 + abs(d) % 3) * q), T(o.get('veil', 'magic_green'), 3 if d % 2 else 2), False) for d in (-13, -9, 9, 13)]
    else: f.ball((x, y - .4 * q), 11.8 * q, 3.4 * q, far(H)); f.ball((x, y - 1.6 * q), 12.4 * q, 9.6 * q, H, cut=lambda u, v: v < 1.8 * q); D = ((-7, -4), (-1, -9), (5, -5.6), (9.4, -2.4), (-10.4, -1), (1.6, -3))
    for i, (a, b) in enumerate(D): f.ball((x + a * q, y + b * q), (1.9 if i % 2 else 1.4) * q, (1.4 if i % 2 else 1.1) * q, sp, edge=False)
    f.line((x - 9 * q, y + 1.6 * q), (x + 9 * q, y + 1.6 * q), T(o['skin'], 1)); [f.px(x + d * q, y + 2 * q, T(o['skin'], 2)) for d in (-7, -4, -1, 2, 5, 8)]
def myc_torso(f, c):
    o, k, q, hip, ch, p = c.o, c.k, c.q, c.hip, c.chest, c.p; S = o['skin']; top = (c.hd[0] - 1.4 * q, c.hd[1]); f.ball((hip[0], hip[1] + 1.4), 6.6 * k, 4.6 * k, S); f.limb((hip[0], hip[1] - 1), top, 6.0 * k, 4.8 * k, S); [f.line((hip[0] + d * k, hip[1] + 2), (hip[0] + (d * .8 + .6) * k, hip[1] - 9 * k), T(S, 1)) for d in (-4, -1)]
    if o.get('tunic') and not o.get('robe'): f.limb((hip[0], hip[1] + 1), (ch[0] - .6, ch[1] + 3), 6.8 * k, 5.8 * k, o['tunic']); f.plate([(hip[0] - 6.6 * k, hip[1]), (hip[0] + 6.6 * k, hip[1]), (hip[0] + 6 * k, hip[1] + 5), (hip[0] + 2, hip[1] + 3.4), (hip[0] - 2, hip[1] + 5.4), (hip[0] - 6.4 * k, hip[1] + 4)], o.get('skirt', o['tunic']), n=(-.05, .25)); belt(f, c, hip[0] - 6.2 * k, hip[0] + 6.4 * k, hip[1])
    if o.get('chest'): f.ball((ch[0] + 1.4, ch[1] + 4 * k), 4.8 * k, 5 * k, o['chest'])
    f.ball((ch[0] - .4, ch[1] + .4), 7.4 * k, 2.4 * k, o.get('ring', S), bias=.08)      # the ring round the stalk
def myc_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; x -= 1 * q; S = o['skin']; j = p.get('jaw', 0); f.ball((x, y + .6 * q), 6.0 * q, 5.6 * q, S)
    f.ball((x + 3.0 * q, y + .4 * q), 1.7 * q, 2.1 * q, INK, edge=False); f.px(x + 2.6 * q, y - .2, T(o.get('eye', 'magic_gold'), 4)); f.px(x + 3.6 * q, y + .8 * q, T(o.get('eye', 'magic_gold'), 3)); p.get('shut') and f.line((x + 1.4 * q, y + .4), (x + 4.6 * q, y + .4), T(S, 0)); f.ball((x + 4.6 * q, y + 3.8 * q), 1.5 * q, (.8 + j * .5) * q, MAW, edge=False); capk(f, x - .6 * q, y - 3.4 * q, q, o, 0, p.get('tail', 0))
    o.get('gem') and f.ball((x + 6 * q, y - 6 * q), 2 * q, 2 * q, o['gem'])
def myc_torsof(f, c):
    o, k, q, cx, hip, ch = c.o, c.k, c.q, c.cx, c.hip, c.ch; S = o['skin']; f.ball((cx, hip + 1.4), 7.2 * k, 4.8 * k, S); f.limb((cx, hip - 1), (cx, c.hy), 6.6 * k, 5.4 * k, S); [f.line((cx + d * k, hip + 2), (cx + d * .8 * k, hip - 9 * k), T(S, 1)) for d in (-4, 0, 4)]
    if o.get('tunic') and not o.get('robe'): f.limb((cx, hip + 1), (cx, ch + 3), 7.4 * k, 6.4 * k, o['tunic']); f.plate([(cx - 7.2 * k, hip), (cx + 7.2 * k, hip), (cx + 6.8 * k, hip + 5), (cx + 2, hip + 3.4), (cx - 2, hip + 5.4), (cx - 7 * k, hip + 4)], o.get('skirt', o['tunic']), n=(0, .25)); belt(f, c, cx - 7 * k, cx + 7 * k, hip)
    if o.get('chest') and not c.back: f.ball((cx, ch + 4 * k), 5.4 * k, 5 * k, o['chest'])
    f.ball((cx, ch + .4), 8.0 * k, 2.6 * k, o.get('ring', S), bias=.08)
def myc_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; j = jaw(c); f.ball((cx, y + .6 * q), 6.4 * q, 5.8 * q, S)
    if not b: [(f.ball((cx + z * 3 * q, y + .6 * q), 1.6 * q, 2.1 * q, INK, edge=False), f.px(cx + z * 3 * q - .5, y, T(o.get('eye', 'magic_gold'), 4)), f.px(cx + z * 3 * q - .5, y + 1, T(o.get('eye', 'magic_gold'), 3))) for z in (-1, 1)]; f.ball((cx, y + 4 * q), 1.8 * q, (.8 + j * .6) * q, MAW, edge=False)
    capk(f, cx, y - 3.4 * q, q, o, 2 if b else 1, c.step * .5); o.get('gem') and not b and f.ball((cx, y - 6 * q), 2 * q, 2 * q, o['gem'])
def myc_over(f, c):
    k = c.k; x, y = c.sh; H = c.o['hc']; f.limb((x - 4 * k, y + 1), (x - 6 * k, y - 4 * k), 1.0, .8, c.o['skin']); f.ball((x - 6 * k, y - 4.4 * k), 3 * k, 2.2 * k, H, cut=lambda a, b: b < .8); f.px(x - 6.6 * k, y - 5.4 * k, 'cloth_white:4')
def myc_overf(f, c): k = c.k; H = c.o['hc']; [(f.ball((c.cx + z * 8.6 * k, c.ch - 2 * k + z), 2.8 * k, 2.2 * k, H, cut=lambda a, b: b < .8), f.px(c.cx + z * 8.6 * k - .5, c.ch - 3 * k + z, 'cloth_white:4')) for z in (-1, 1)]

# ================================================================== the centaurs of the Windsteppe: a rider and a horse in one
def horse_leg(f, c, h, foot, col, hind):
    k, q, w = c.k, c.q, c.w; x, y = foot; hf = c.o.get('hoof', 'coal')
    if hind: hk = (x - 2.8 * k, y - 6.4 * k); st = knee(h, hk, 5.2 * k, 5.0 * k, -1); f.limb(h, st, 4.2 * k, 2.8 * k, col); f.limb(st, hk, 2.5 * k, 1.5 * k, col); f.limb(hk, (x, y - 1.6), 1.4 * k, 1.2 * k, col)
    else: kn = knee(h, (x, y - 2), 6.4 * k, 6.4 * k, -1); f.limb(h, kn, 3.1 * k, 1.8 * k, col); f.limb(kn, (x, y - 1.6), 1.6 * k, 1.2 * k, col)
    f.plate([(x - 1.6 * k, y - 1.8), (x + 1.8 * k, y - 1.8), (x + 3 * k, y + 2), (x - 1.8 * k, y + 2)], hf, n=(-.1, -.3)); c.o.get('sock') and f.limb((x, y - 3.4 * k), (x, y - 2), 1.6 * k, 1.9 * k, c.o['sock'])
def cent_behind(f, c):
    o, k = c.o, c.k; b = (c.hip[0] - 19 * k, c.hip[1] + .4); t = c.tl; M = o['mane']; f.plate([(b[0] + 2, b[1] - 2.6 * k), (b[0] - 3.4 * k, b[1] - 2 * k + t * .4), (b[0] - 7 * k, b[1] + 5 * k + t), (b[0] - 6.4 * k + t * .6, b[1] + 13 * k), (b[0] - 3.4 * k, b[1] + 9 * k), (b[0] - 2 * k, b[1] + 12 * k), (b[0] + 1, b[1] + 3 * k)], M, n=(-.25, -.1), curve=.8); [f.line((b[0] - (1 + i) * k, b[1] + (0 + i) * k), (b[0] - (3.4 + i * 1.4) * k + t * .5, b[1] + (9 + i) * k), T(M, 1)) for i in range(2)]
def cent_legs(f, c, lgs):
    o, k = c.o, c.k; C_ = o['coat']; y0 = c.hip[1] + 3.0 * k; xf = c.hip[0] - .4 * k; xh = c.hip[0] - 16 * k; g = G - 2; fr = lambda z, n: (xf + 1.5 * k + z[0] * .82 + n, g - z[1] * 1.3); hd_ = lambda z, n: (xh - .6 * k + z[0] * .82 + n, g - z[1] * 1.3)
    horse_leg(f, c, (xh - 1, y0 + 1), hd_(lgs[1], -1), far(C_), True); horse_leg(f, c, (xf - 1, y0 + 1), fr(lgs[0], -1), far(C_), False)
    f.limb((xh, y0 - .4), (xf - 8 * k, y0 + .4), 5.8 * k, 5.2 * k, C_); f.limb((xf - 8 * k, y0 + .4), (xf, y0 - .8), 5.2 * k, 5.6 * k, C_, edge=False)
    if o.get('spotsc'): [f.ball((xh + a * k, y0 + b * k), r * k, r * .8 * k, o['spotsc'], edge=False) for a, b, r in ((-2.6, -2, 1.7), (1.4, 1.2, 1.4), (3.4, -2.6, 1.2), (-1, 3, 1.1))]
    horse_leg(f, c, (xh + .6, y0 + .8), hd_(lgs[0], 1), C_, True); horse_leg(f, c, (xf + .8, y0 + 1), fr(lgs[1], 1), C_, False)
    if o.get('rug'):
        R = o['rug']; f.plate([(xh + 1.4 * k, y0 - 6 * k), (xf - 3 * k, y0 - 5.6 * k), (xf - 3.6 * k, y0 + 3 * k), (xh + 1 * k, y0 + 3.4 * k)], R, n=(-.05, -.1), curve=.5); f.line((xh + 1 * k, y0 + 2.4 * k), (xf - 3.6 * k, y0 + 2 * k), o.get('trim', 'gold:3')); f.line((xh + 1.6 * k, y0 - 3 * k), (xf - 3.4 * k, y0 - 3 * k), o.get('trim', 'gold:3')); [f.px(xh + (2 + i * 2.4) * k, y0 + 4.2 * k, o.get('trim', 'gold:3')) for i in range(4)]
def manef(f, c, x, y, q, M, back):
    if back: f.plate([(x - 3 * q, y - 8 * q), (x + 3 * q, y - 8 * q), (x + 4.4 * q, y + 3 * q), (x + 2.6 * q, y + 11 * q), (x, y + 8 * q), (x - 2.6 * q, y + 11 * q), (x - 4.4 * q, y + 3 * q)], M, n=(0, -.1), curve=.8); f.line((x, y - 6 * q), (x, y + 7 * q), T(M, 1))
    else: f.plate([(x - 3.4 * q, y - 4.4 * q), (x - 3 * q, y - 9 * q), (x, y - 10.4 * q), (x + 3 * q, y - 9 * q), (x + 3.4 * q, y - 4.4 * q), (x + 1 * q, y - 2.8 * q), (x, y - 4.6 * q), (x - 1.4 * q, y - 2.6 * q)], M, n=(0, -.2), curve=.7)
def cent_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; x -= 1.4 * q; S = o['skin']; M = o['mane']; j = p.get('jaw', 0); e = p.get('ear', 0); t = p.get('tail', 0); neck(f, c, 3.8, 3.4)
    f.plate([(x + 1 * q, y - 6 * q), (x - 4 * q, y - 8 * q), (x - 8.6 * q, y - 4 * q), (x - 9.6 * q, y + 3 * q + t), (x - 12 * q + t * -.4, y + 11 * q + t), (x - 7 * q, y + 9 * q), (x - 6 * q, y + 13 * q + t * .6), (x - 3.6 * q, y + 5 * q)], M, n=(-.25, -.1), curve=.8)
    if o.get('beard'): f.plate([(x - 1.6 * q, y + 3 * q), (x + 6.4 * q, y + (4.6 + j * .5) * q), (x + 5 * q, y + (10 + j * .5) * q), (x + 2.6 * q, y + 8 * q), (x + 1 * q, y + 11.4 * q), (x - 1.6 * q, y + 7 * q)], o['beard'], n=(0, .05))
    f.ball((x + 2 * q, y + (3 + j * .4) * q), 4.9 * q, 3.2 * q, S, bias=-.1); f.ball((x, y - .8 * q), 6.5 * q, 6.0 * q, S); f.plate([(x + 2.6 * q, y + 2.4 * q), (x + 7 * q, y + 2.2 * q), (x + 5.6 * q, y + (3.4 + j) * q), (x + 3 * q, y + (3.2 + j * .8) * q)], MAW, edge=False) if j else f.line((x + 2.6 * q, y + 3.4 * q), (x + 6.4 * q, y + 3 * q), T(S, 0))
    f.limb((x + 5.4 * q, y - .8 * q), (x + 7.6 * q, y + 1 * q), 1.3 * q, 1.5 * q, S, bias=.1); f.line((x + 1.6 * q, y - 3 * q), (x + 6 * q, y - 2 * q), T(M, 1)); eye(f, x + 3.6 * q, y - 1.4 * q, o.get('eye', 'petal_yellow'), p.get('shut')); o.get('paint') and (f.line((x + 1.6 * q, y + 1 * q), (x + 5 * q, y + 1.4 * q), T(o['paint'], 3)), f.line((x + 1.8 * q, y + 2 * q), (x + 4.4 * q, y + 2.4 * q), T(o['paint'], 2)))
    f.plate([(x - 4.4 * q, y - 2.6 * q), (x - 6.4 * q, y - 9 * q + e * .6), (x - 1.8 * q, y - 5 * q)], S, n=(-.2, -.3)); o['hat'] != 'none' and hat(f, c, (x - .4 * q, y - .6 * q), q * .88, 0)
    if o['hat'] == 'none': f.plate([(x + 4 * q, y - 5.4 * q), (x + 1 * q, y - 9.6 * q), (x - 5 * q, y - 9.6 * q + e * .3), (x - 7.4 * q, y - 5 * q), (x - 3 * q, y - 5.4 * q)], M, n=(-.1, -.3), curve=.7)
def cent_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; M = o['mane']; j = jaw(c)
    if not b: f.plate([(cx - 7.4 * q, y - 4 * q), (cx + 7.4 * q, y - 4 * q), (cx + 8.6 * q, y + 8 * q), (cx + 5 * q, y + 6 * q), (cx - 5 * q, y + 6 * q), (cx - 8.6 * q, y + 8 * q)], M, n=(0, 0), bias=-.1)
    [f.plate([(cx + z * 3.4 * q, y - 4.4 * q), (cx + z * 6.6 * q, y - 10 * q), (cx + z * 7 * q, y - 2.6 * q)], S, n=(z * .15, -.3)) for z in (-1, 1)]; f.ball((cx, y + 2.8 * q), 5.0 * q, 3.8 * q, S, bias=-.1); f.ball((cx, y - .6 * q), 6.7 * q, 6.1 * q, S)
    if not b:
        [(eye(f, cx + z * 3.2 * q, y - 1.4 * q, o.get('eye', 'petal_yellow')), f.line((cx + z * 5.2 * q, y - 3.4 * q), (cx + z * 1.4 * q, y - 2.4 * q), T(M, 1)), o.get('paint') and f.line((cx + z * 5 * q, y + 1.4 * q), (cx + z * 2.4 * q, y + 1.6 * q), T(o['paint'], 3))) for z in (-1, 1)]; f.limb((cx, y - .6 * q), (cx, y + 1.4 * q), 1.1 * q, 1.5 * q, S, bias=.12); f.plate([(cx - 2.8 * q, y + 3 * q), (cx + 2.6 * q, y + 3 * q), (cx + 2 * q, y + (4 + j) * q), (cx - 2.2 * q, y + (4 + j) * q)], MAW, edge=False) if j else f.line((cx - 2.4 * q, y + 4 * q), (cx + 2 * q, y + 4 * q), T(S, 0))
        o.get('beard') and f.plate([(cx - 5.4 * q, y + 3 * q), (cx - 2.6 * q, y + (5 + j * .8) * q), (cx + 2.6 * q, y + (5 + j * .8) * q), (cx + 5.4 * q, y + 3 * q), (cx + 3.4 * q, y + 9.4 * q), (cx, y + 11.6 * q), (cx - 3.4 * q, y + 9.4 * q)], o['beard'], n=(0, .05))
    if b or o['hat'] == 'none': manef(f, c, cx, y, q, M, b); b and f.plate([(cx - 7 * q, y - 1 * q), (cx - 5 * q, y - 7 * q), (cx + 5 * q, y - 7 * q), (cx + 7 * q, y - 1 * q), (cx + 6 * q, y + 8 * q), (cx + 2 * q, y + 6 * q), (cx, y + 12 * q), (cx - 2 * q, y + 6 * q), (cx - 6 * q, y + 8 * q)], M, n=(0, -.1), curve=.8)
    o['hat'] != 'none' and hat(f, c, (cx, y - .6 * q), q * .9, 2 if b else 1)
def cent_legsf(f, c):
    """Coming: the back of the horse reaches away behind the rider (so up the screen), its hind legs with it; the chest and the two front legs before them. Going, all of it is drawn in front of the rider (cent_behindf)."""
    if c.back: return
    o, k, q, cx, st = c.o, c.k, c.q, c.cx, c.step; C_ = o['coat']; y0 = c.hip + 4 * k; F_ = far(C_); M = o['mane']; H_ = o.get('hoof', 'coal')
    f.plate([(cx + 5 * k, c.hip - 8 * k), (cx + 10 * k + st, c.hip - 11 * k), (cx + 14.4 * k + st * 1.6, c.hip - 5 * k), (cx + 13 * k + st, c.hip + 3 * k), (cx + 10.6 * k + st * .4, c.hip - 2 * k), (cx + 7 * k, c.hip - 1 * k)], M, n=(.2, -.1), curve=.8)      # the tail, over to one side
    for z in (-1, 1): lf = 2 if z == -st else 0; x = cx + z * 7.8 * k; f.limb((x - z * .6 * k, c.hip + 1 * k), (x + z * .4 * k, G - 11), 3.6 * k, 1.7 * k, F_); f.limb((x + z * .4 * k, G - 11), (x, G - 6.4 - lf), 1.6 * k, 1.3 * k, F_); f.ball((x, G - 5.6 - lf), 2.0 * k, 1.5 * k, far(H_))
    f.ball((cx, c.hip - 3.4 * k), 9.8 * k, 7.0 * k, C_); o.get('spotsc') and [f.ball((cx + a * k, c.hip + b * k), r * k, r * .8 * k, o['spotsc'], edge=False) for a, b, r in ((-7, -5, 1.5), (7.4, -4, 1.7), (-7.6, -1, 1.2))]
    if o.get('rug'): [(f.plate([(cx + z * 3 * k, c.hip - 9.4 * k), (cx + z * 8 * k, c.hip - 8 * k), (cx + z * 10.4 * k, c.hip - 1 * k), (cx + z * 5 * k, c.hip + 1 * k)], o['rug'], n=(z * .2, -.1), curve=.5), f.line((cx + z * 10 * k, c.hip - 2 * k), (cx + z * 5 * k, c.hip), o.get('trim', 'gold:3'))) for z in (-1, 1)]
    for z in (-1, 1): lf = 3 if z == st else 0; x = cx + z * 3.8 * k; f.limb((x, y0 + 1), (x + z * .5, (y0 + G) / 2 - lf * .6), 3.2 * k, 2.0 * k, C_); f.limb((x + z * .5, (y0 + G) / 2 - lf * .6), (x, G - 3.4 - lf), 1.8 * k, 1.5 * k, C_); o.get('sock') and f.limb((x, G - 6 - lf), (x, G - 4 - lf), 1.8 * k, 2.1 * k, o['sock']); f.plate([(x - 2 * k, G - 4 - lf), (x + 2 * k, G - 4 - lf), (x + 2.7 * k, G - lf), (x - 2.7 * k, G - lf)], H_, n=(0, -.3))
    f.ball((cx, y0 - .6 * k), 7.6 * k, 6.2 * k, C_); f.line((cx, y0 + 1), (cx, y0 + 4 * k), T(C_, 1))
def cent_behindf(f, c):
    if not c.back: return
    o, k, cx, st = c.o, c.k, c.cx, c.step; C_ = o['coat']; y0 = c.hip + 4 * k; M = o['mane']
    for z in (-1, 1): x = cx + z * 3.0 * k; f.limb((x, y0), (x, G - 7), 2.4 * k, 1.4 * k, far(C_)); f.ball((x, G - 6), 1.8 * k, 1.5 * k, far(o.get('hoof', 'coal')))
    f.ball((cx, y0 - 2.4 * k), 7.8 * k, 5.6 * k, C_)
    for z in (-1, 1): lf = 3 if z == st else 0; x = cx + z * 5.2 * k; f.limb((x - z * .4 * k, y0 + .6), (x + z * .5 * k, G - 9.4 - lf * .6), 4.0 * k, 1.9 * k, C_); f.limb((x + z * .5 * k, G - 9.4 - lf * .6), (x, G - 3.4 - lf), 1.7 * k, 1.4 * k, C_); o.get('sock') and f.limb((x, G - 6 - lf), (x, G - 4 - lf), 1.7 * k, 2.0 * k, o['sock']); f.plate([(x - 2 * k, G - 4 - lf), (x + 2 * k, G - 4 - lf), (x + 2.5 * k, G - lf), (x - 2.5 * k, G - lf)], o.get('hoof', 'coal'), n=(0, -.3))
    f.ball((cx, y0 + .4), 8.4 * k, 6.4 * k, C_); o.get('spotsc') and [f.ball((cx + a * k, y0 + b * k), r * k, r * .8 * k, o['spotsc'], edge=False) for a, b, r in ((-4, -2, 1.6), (3.4, -3, 1.4), (4.4, 1.6, 1.2))]
    if o.get('rug'): f.plate([(cx - 6.6 * k, y0 - 5.6 * k), (cx + 6.6 * k, y0 - 5.6 * k), (cx + 7.4 * k, y0 - 1 * k), (cx, y0 + .6 * k), (cx - 7.4 * k, y0 - 1 * k)], o['rug'], n=(0, -.2), curve=.6); f.line((cx - 7 * k, y0 - 2 * k), (cx, y0 - .4 * k), o.get('trim', 'gold:3')); f.line((cx, y0 - .4 * k), (cx + 7 * k, y0 - 2 * k), o.get('trim', 'gold:3'))
    f.plate([(cx - 1.8 * k, y0 - 3 * k), (cx + 1.8 * k, y0 - 3 * k), (cx + 3 * k + st, y0 + 6 * k), (cx + 1.6 * k + st * 1.6, y0 + 11 * k), (cx + st * 1.4, y0 + 8.4 * k), (cx - 1.8 * k + st * 1.6, y0 + 11.6 * k), (cx - 3 * k + st, y0 + 5 * k)], M, n=(0, -.1), curve=.8); f.line((cx, y0 - 1), (cx + st, y0 + 8 * k), T(M, 1))

# ================================================================== the jackal folk of the Sunscorch: lean, tall in the ear, linen and gold
def jack_behind(f, c):
    o, k = c.o, c.k; b = (c.hip[0] - 3 * k, c.hip[1]); P = [b, (b[0] - 6 * k, b[1] + 2 + c.tl), (b[0] - 11 * k, b[1] + 6 * k + c.tl * 1.4), (b[0] - 14 * k, b[1] + 9.4 * k + c.tl * 1.6)]
    if o.get('bony'): [f.limb(P[i], P[i + 1], (1.6, 1.3, 1.0)[i] * k, (1.3, 1.0, .7)[i] * k, o['skin']) for i in (2, 1, 0)]; return
    f.limb(P[2], P[3], 2.6 * k, .9 * k, o.get('tip', 'coal')); f.limb(P[1], P[2], 2.4 * k, 2.8 * k, o['skin']); f.limb(P[0], P[1], 2.0 * k, 2.4 * k, o['skin'])
def collar(f, x, y, rx, k, o):
    A, B = o.get('col1', 'gold'), o.get('col2', 'cloth_teal'); f.ball((x, y), rx, 4.0 * k, A, cut=lambda u, v: v > -1.2 * k); f.ball((x, y - .4 * k), rx * .78, 3.0 * k, B, cut=lambda u, v: v > -1.2 * k, edge=False); f.ball((x, y - .8 * k), rx * .55, 2.0 * k, A, cut=lambda u, v: v > -1.2 * k, edge=False)
def kilt(f, c, x0, x1, y, sway=0):
    o, k = c.o, c.k; K_ = o.get('skirt', 'cloth_white'); m = (x0 + x1) / 2; f.plate([(x0, y - 2), (x1, y - 2), (x1 + 1.6 * k + sway * .2, y + 7.4 * k), (m, y + 6.4 * k), (x0 - 1.8 * k - sway * .4, y + 7.8 * k)], K_, n=(-.05, .15), curve=.7); [f.line((m + d * k, y), (m + d * 1.5 * k - sway * .2, y + 6 * k), T(K_, 1)) for d in (-3, 3)]
    f.plate([(m - 1.6 * k, y - 1), (m + 1.6 * k, y - 1), (m + 2 * k, y + 9 * k), (m - 2 * k, y + 9 * k)], o.get('sash', 'cloth_red'), n=(0, 0)); f.line((m - 2 * k, y + 8 * k), (m + 2 * k, y + 8 * k), 'gold:3')
def jack_torso(f, c):
    o, k, t, hip, ch = c.o, c.k, c.t, c.hip, c.chest
    if o.get('robe'): clothes(f, c)
    elif o.get('bony'): bone_torso(f, c); return
    else: f.limb(hip, ch, c.w(4.4), c.w(5.8), o.get('tunic', o['skin'])); kilt(f, c, hip[0] - 4.8 * k * t, hip[0] + 5 * k * t, hip[1], c.fl); f.line((hip[0] - 5 * k * t, hip[1] - 2), (hip[0] + 5 * k * t, hip[1] - 2), T(o.get('belt', 'gold'), 1)); f.line((hip[0] - 5 * k * t, hip[1] - 1), (hip[0] + 5 * k * t, hip[1] - 1), T(o.get('belt', 'gold'), 3)); o.get('chest') and f.ball((ch[0] + 1.4, ch[1] + 3 * k), 4.4 * k * t, 4.6 * k, o['chest'])
    collar(f, ch[0] + 1.4 * k, ch[1] - 1.4 * k, 6.4 * k * t, k, o)
def jack_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; S = o['skin']; I = o.get('inner', 'skin_3'); j = p.get('jaw', 0); e = p.get('ear', 0); mz = o.get('muz', S)
    if o.get('bony'): f.limb((c.chest[0] + 1, c.chest[1] - 3), (x - 1, y + 2), 1.5 * q, 1.4 * q, S)
    else: neck(f, c, 3.0, 2.8)
    ear = lambda ex, ey, col, bk: (f.plate([(ex - 2.8 * q, ey + 1.4 * q), (ex - 5.4 * q + e * -.3, ey - 11 * q + e * .8), (ex - 3 * q + e * -.3, ey - 11.4 * q + e * .8), (ex + 2.6 * q, ey)], col, n=(-.15, -.3), curve=.5), bk or f.plate([(ex - 1.6 * q, ey), (ex - 3.8 * q - e * .3, ey - 8.4 * q + e * .8), (ex + 1 * q, ey - .4 * q)], I, n=(0, 0), edge=False))
    ear(x + 2.4 * q, y - 3.6 * q, far(S), True)
    if o.get('nemes'):
        N = o['nemes']; t = p.get('tail', 0); f.plate([(x + 1 * q, y - 5.4 * q), (x - 5 * q, y - 5 * q), (x - 8.6 * q, y + 1 * q), (x - 10 * q, y + 11 * q + t), (x - 4 * q, y + 10 * q + t * .5), (x - 2 * q, y + 2 * q)], N, n=(-.2, -.1), curve=.7); [f.line((x - (4 + i * .8) * q, y + (-3 + i * 3) * q), (x - (8 + i * .6) * q, y + (-1 + i * 3) * q + t * .3), 'gold:3') for i in range(4)]
    j and f.limb((x + 2 * q, y + 2.6 * q), (x + 9.4 * q, y + (3.4 + j) * q), 1.8 * q, 1.0 * q, mz); j and f.plate([(x + 3 * q, y + 2.4 * q), (x + 11 * q, y + 2.6 * q), (x + 9 * q, y + (2.6 + j) * q), (x + 3.4 * q, y + (2.4 + j * .5) * q)], MAW, edge=False)
    f.ball((x - .6 * q, y - .6 * q), 5.8 * q, 5.2 * q, S); f.limb((x + 2 * q, y + .6 * q), (x + 10.6 * q, y + 2.2 * q), 3.3 * q, 1.5 * q, mz, bias=.05); f.line((x + 10.4 * q, y + 1 * q), (x + 11.6 * q, y + 1 * q), 'ink:0'); f.line((x + 4 * q, y + 3.4 * q), (x + 11 * q, y + 3.4 * q), T(mz, 0)); eye(f, x + 2.4 * q, y - 1.4 * q, o.get('eye', 'magic_gold'), p.get('shut')); o.get('kohl') and (f.line((x - 1.4 * q, y - 1 * q), (x + .8 * q, y - 1 * q), T(o['kohl'], 3)), f.line((x + 1 * q, y - 3 * q), (x + 4.4 * q, y - 2.4 * q), T(o['kohl'], 3)))
    o['hat'] != 'none' and hat(f, c, (x - 1.4 * q, y - .2 * q), q * .84, 0); ear(x - 1.4 * q, y - 3.4 * q, S, False); o.get('ring') and f.px(x - 4.4 * q, y - 6 * q, 'gold:4')
    o.get('mask') and f.plate([(x + 1 * q, y + .8 * q), (x + 8 * q, y + 1.4 * q), (x + 7.4 * q, y + 5 * q), (x + 2 * q, y + 6.4 * q), (x - 2.4 * q, y + 4 * q)], o['mask'], n=(.1, .1))
def jack_torsof(f, c):
    o, k, t, cx, hip, ch, w = c.o, c.k, c.t, c.cx, c.hip, c.ch, c.w
    if o.get('robe'): clothesf(f, c)
    elif o.get('bony'): bone_torsof(f, c); return
    else: f.limb((cx, hip), (cx, ch), w(5.0), w(6.6), o.get('tunic', o['skin'])); kilt(f, c, cx - 5.6 * k * t, cx + 5.6 * k * t, hip); f.line((cx - 5.6 * k * t, hip - 2), (cx + 5.6 * k * t, hip - 2), T(o.get('belt', 'gold'), 1)); f.line((cx - 5.6 * k * t, hip - 1), (cx + 5.6 * k * t, hip - 1), T(o.get('belt', 'gold'), 3)); o.get('chest') and not c.back and f.ball((cx, ch + 3 * k), 5 * k * t, 4.6 * k, o['chest'])
    collar(f, cx, ch - 1.4 * k, 7.4 * k * t, k, o)
def jack_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; I = o.get('inner', 'skin_3'); j = jaw(c); mz = o.get('muz', S)
    for z in (-1, 1): f.plate([(cx + z * 1.6 * q, y - 4 * q), (cx + z * 5 * q, y - 14.4 * q), (cx + z * 7 * q, y - 13.6 * q), (cx + z * 6.4 * q, y - 1.8 * q)], S, n=(z * .15, -.3), curve=.5); b or f.plate([(cx + z * 3 * q, y - 4.4 * q), (cx + z * 5.6 * q, y - 11.6 * q), (cx + z * 5.6 * q, y - 3 * q)], I, edge=False)
    if o.get('nemes'):
        N = o['nemes']
        if b: f.plate([(cx - 6.4 * q, y - 5 * q), (cx + 6.4 * q, y - 5 * q), (cx + 8.4 * q, y + 3 * q), (cx + 7 * q, y + 11 * q), (cx, y + 12.4 * q), (cx - 7 * q, y + 11 * q), (cx - 8.4 * q, y + 3 * q)], N, n=(0, -.1), curve=.7); [f.line((cx - (6.4 + i * .3) * q, y + (-2 + i * 3) * q), (cx + (6.4 + i * .3) * q, y + (-2 + i * 3) * q), 'gold:3') for i in range(4)]; return
        [f.plate([(cx + z * 3 * q, y - 5.4 * q), (cx + z * 8.4 * q, y - 1 * q), (cx + z * 8.8 * q, y + 10 * q), (cx + z * 4.4 * q, y + 10.4 * q), (cx + z * 4.6 * q, y + 1 * q)], N, n=(z * .1, 0), curve=.6) for z in (-1, 1)]; [f.line((cx + z * 5 * q, y + (1 + i * 3) * q), (cx + z * 8.4 * q, y + (1 + i * 3) * q), 'gold:3') for z in (-1, 1) for i in range(3)]
    f.ball((cx, y - .6 * q), 6.0 * q, 5.4 * q, S)
    if not b:
        j and f.plate([(cx - 2 * q, y + 4 * q), (cx + 1.8 * q, y + 4 * q), (cx + 1.2 * q, y + (6 + j) * q), (cx - 1.4 * q, y + (6 + j) * q)], MAW); f.limb((cx, y + .4 * q), (cx, y + 4.4 * q), 2.9 * q, 2.0 * q, mz, bias=.08); f.line((cx - 1, y + 5.4 * q), (cx + .4, y + 5.4 * q), 'ink:0'); f.line((cx - 1, y + 4.6 * q), (cx + .4, y + 4.6 * q), 'ink:0'); [(eye(f, cx + z * 3.2 * q, y - 1.6 * q, o.get('eye', 'magic_gold')), o.get('kohl') and f.line((cx + z * 3 * q, y - 3.4 * q), (cx + z * 5 * q, y - 3.0 * q), T(o['kohl'], 3))) for z in (-1, 1)]
    o['hat'] != 'none' and hat(f, c, (cx, y - .2 * q), q * .84, 2 if b else 1); o.get('mask') and not b and f.plate([(cx - 5.4 * q, y + 1.6 * q), (cx + 5.4 * q, y + 1.6 * q), (cx + 3 * q, y + 7.4 * q), (cx - 3 * q, y + 7.4 * q)], o['mask'])

# ================================================================== the bones of the Barrens
def bone_torso(f, c):
    o, k, q, hip, ch = c.o, c.k, c.q, c.hip, c.chest; S = o['skin']
    if o.get('robe'): clothes(f, c); return
    f.limb(hip, ch, 1.7 * q, 1.5 * q, S); f.ball((hip[0] + .4, hip[1]), 4.4 * k, 2.7 * k, S); f.ball((ch[0] + 1, ch[1] + 2.4 * k), 5.4 * k, 5.2 * k, ['ink:0', 'ink:0', 'ink:0', 'ink:1', 'ink:1'])
    for i in range(4): y = ch[1] + (-1.6 + i * 2.5) * k; f.limb((ch[0] - (3.6 - i * .3) * k, y - .6), (ch[0] + (5.4 - i * .8) * k, y + .8 * k), 1.0 * q, .9 * q, S, edge=False)
    f.limb((ch[0] + 5.6 * k, ch[1] - 1.4 * k), (ch[0] + 4.6 * k, ch[1] + 4.6 * k), .9 * q, .8 * q, S, edge=False)
    o.get('chest') and f.ball((ch[0] + 1.6, ch[1] + 1.4 * k), 5 * k, 4.6 * k, o['chest'])
    f.plate([(hip[0] - 5 * k, hip[1] - 1), (hip[0] + 5 * k, hip[1] - 1), (hip[0] + 5.4 * k, hip[1] + 4 * k), (hip[0] + 2.6 * k, hip[1] + 7 * k), (hip[0] + 1 * k, hip[1] + 3.6 * k), (hip[0] - 1.6 * k, hip[1] + 7.6 * k), (hip[0] - 3 * k, hip[1] + 4 * k), (hip[0] - 5.8 * k - c.fl * .4, hip[1] + 6 * k)], o.get('skirt', 'cloth_red'), n=(-.05, .2)); belt(f, c, hip[0] - 4.8 * k, hip[0] + 5 * k, hip[1])
def bone_torsof(f, c):
    o, k, q, cx, hip, ch = c.o, c.k, c.q, c.cx, c.hip, c.ch; S = o['skin']
    if o.get('robe'): clothesf(f, c); return
    f.limb((cx, hip), (cx, ch), 1.7 * q, 1.6 * q, S); f.ball((cx, hip), 5.2 * k, 2.8 * k, S)
    if not c.back: f.ball((cx, ch + 2.4 * k), 6.0 * k, 5.4 * k, ['ink:0', 'ink:0', 'ink:0', 'ink:1', 'ink:1'])
    for i in range(4): y = ch + (-1.6 + i * 2.5) * k; r = (5.8, 6.0, 5.4, 4.2)[i] * k; [f.limb((cx + z * .8, y), (cx + z * r, y + (.6 if c.back else -.4) * k), 1.0 * q, .9 * q, S, edge=False) for z in (-1, 1)]
    f.limb((cx, ch - 1.6 * k), (cx, ch + (8 if c.back else 4.4) * k), 1.1 * q, .9 * q, S, edge=False)
    if c.back: [f.plate([(cx + z * 1.6 * k, ch - 1.6 * k), (cx + z * 5.4 * k, ch - 1 * k), (cx + z * 3 * k, ch + 4 * k)], S, n=(0, -.1)) for z in (-1, 1)]
    o.get('chest') and not c.back and f.ball((cx, ch + 1.4 * k), 5.8 * k, 4.8 * k, o['chest'])
    f.plate([(cx - 6 * k, hip - 1), (cx + 6 * k, hip - 1), (cx + 6 * k, hip + 5 * k), (cx + 3 * k, hip + 3.6 * k), (cx + 1.4 * k, hip + 7.4 * k), (cx - 1 * k, hip + 4 * k), (cx - 3 * k, hip + 7 * k), (cx - 6 * k, hip + 4 * k)], o.get('skirt', 'cloth_red'), n=(0, .2)); belt(f, c, cx - 5.6 * k, cx + 5.6 * k, hip)
def skull(f, x, y, q, o, view, j=0):
    S = o['skin']; E = o.get('eye', 'magic_teal')
    if view == 0:
        f.limb((x + .6 * q, y + (4.4 + j * .5) * q), (x + 6 * q, y + (4.8 + j) * q), 1.9 * q, 1.5 * q, S, bias=-.08); j and f.plate([(x + 1.4 * q, y + 3 * q), (x + 7 * q, y + 3 * q), (x + 6 * q, y + (3.4 + j) * q), (x + 2 * q, y + (3.4 + j) * q)], INK, edge=False)
        f.ball((x - .8 * q, y - 1.4 * q), 7.0 * q, 6.2 * q, S); f.limb((x + 2.4 * q, y + 1.6 * q), (x + 5.8 * q, y + 1.8 * q), 2.6 * q, 1.7 * q, S, bias=.04); f.ball((x + 2.8 * q, y - 1 * q), 2.3 * q, 2.4 * q, INK, edge=False); f.px(x + 2.6 * q, y - 1 * q, T(E, 4)); f.px(x + 3.6 * q, y - 1 * q, T(E, 3)); f.px(x + 3.4 * q, y - 0 * q, T(E, 2)); f.px(x + 6.8 * q, y + .6 * q, 'ink:0'); f.px(x + 6.6 * q, y - .4 * q, 'ink:0')
        [f.line((x + (1.6 + i * 1.7) * q, y + 3.2 * q), (x + (1.6 + i * 1.7) * q, y + 4 * q), 'ink:1') for i in range(4)]; f.line((x - 3.6 * q, y - 6 * q), (x - 2 * q, y - 3.4 * q), T(S, 0)); f.line((x - 2 * q, y - 3.4 * q), (x - 3.4 * q, y - 1.6 * q), T(S, 1))
    else:
        f.ball((x, y + (4 + j * .5) * q), 4.2 * q, 2.6 * q, S, bias=-.08); f.ball((x, y - 1.2 * q), 7.0 * q, 6.4 * q, S)
        if view == 1:
            j and f.plate([(x - 3 * q, y + 3.4 * q), (x + 2.8 * q, y + 3.4 * q), (x + 2.4 * q, y + (3.6 + j) * q), (x - 2.6 * q, y + (3.6 + j) * q)], INK, edge=False); [(f.ball((x + z * 2.9 * q, y - .8 * q), 2.1 * q, 2.4 * q, INK, edge=False), f.px(x + z * 2.8 * q - .5, y - .8 * q, T(E, 4)), f.px(x + z * 2.8 * q - .5, y + .4 * q, T(E, 2))) for z in (-1, 1)]; f.line((x - .5, y + 1.6 * q), (x - .5, y + 2.4 * q), 'ink:0'); [f.line((x + (i * 1.7 - 3) * q, y + 3.6 * q), (x + (i * 1.7 - 3) * q, y + 4.6 * q), 'ink:1') for i in range(4)]
        else: f.line((x + 2 * q, y - 5 * q), (x + .6 * q, y - 2 * q), T(S, 1)); f.line((x + .6 * q, y - 2 * q), (x + 2 * q, y + .4 * q), T(S, 1))
def bone_head(f, c):
    o, q = c.o, c.q; x, y = c.hd; f.limb((c.chest[0] + 1, c.chest[1] - 2), (x - 1.4 * q, y + 3), 1.6 * q, 1.4 * q, o['skin']); skull(f, x, y, q, o, 0, c.p.get('jaw', 0)); o.get('hair') and f.plate([(x - 1 * q, y - 7 * q), (x - 7 * q, y - 4 * q), (x - 9 * q, y + 7 * q + c.tl), (x - 7 * q, y + 4 * q), (x - 5.4 * q, y + 9 * q + c.tl), (x - 4.4 * q, y - 1 * q)], o['hair'], n=(-.2, -.1)); o['hat'] != 'none' and hat(f, c, (x - .8 * q, y - .8 * q), q * .92, 0)
def bone_headf(f, c): o, q = c.o, c.q; f.limb((c.cx, c.ch - 2), (c.cx, c.hy + 3), 1.6 * q, 1.5 * q, o['skin']); skull(f, c.cx, c.hy, q, o, 2 if c.back else 1, jaw(c)); o['hat'] != 'none' and hat(f, c, (c.cx, c.hy - .8 * q), q * .92, 2 if c.back else 1)
def bone_over(f, c): k = c.k; c.o.get('robe') or f.ball((c.sh[0] - .4, c.sh[1] + .2), 2.4 * k, 2.2 * k, c.o['skin']); c.o.get('glim') and (f.line((c.hip[0] - 4 * k, c.hip[1]), (c.hip[0] - 5 * k, c.hip[1] + 4), 'iron:2'), f.ball((c.hip[0] - 5 * k, c.hip[1] + 6.4 * k), 2.6 * k, 3 * k, c.o['glim'], bias=.2), f.px(c.hip[0] - 5 * k, c.hip[1] + 6 * k, 'petal_white:4'), f.line((c.hip[0] - 7 * k, c.hip[1] + 3.6 * k), (c.hip[0] - 3 * k, c.hip[1] + 3.6 * k), 'iron:3'))
def bone_overf(f, c): k = c.k; z = -1 if c.back else 1; c.o.get('glim') and (f.line((c.cx + z * 5 * k, c.hip), (c.cx + z * 5.6 * k, c.hip + 4), 'iron:2'), f.ball((c.cx + z * 5.6 * k, c.hip + 6.4 * k), 2.6 * k, 3 * k, c.o['glim'], bias=.2), f.px(c.cx + z * 5.6 * k - .5, c.hip + 6 * k, 'petal_white:4'), f.line((c.cx + z * 3.6 * k, c.hip + 3.6 * k), (c.cx + z * 7.6 * k, c.hip + 3.6 * k), 'iron:3'))

# ================================================================== the imps of Emberfall: wings, horns, a forked tail
def wing(f, x, y, k, z, col, up, side):
    """A bat's wing. up: how far it is raised."""
    P = [(0, 0), (7, -9 - up), (17, -8 - up * 1.3), (14, -2 - up * .4), (15.4, 3), (10.4, 2.4), (9, 8), (2, 4)] if side else [(0, 0), (6.4, -9 - up), (15.6, -9 - up * 1.3), (13.4, -2.6 - up * .4), (15.4, 3.4), (10.6, 2.6), (9.4, 8.4), (3, 5)]
    f.plate([(x + z * a * k, y + b * k) for a, b in P], col, n=(z * .15, -.1), curve=.5); [f.line((x + z * 7 * k, y - (8.4 + up) * k), (x + z * a * k, y + b * k), T(col, 1)) for a, b in ((13.6, -2 - up * .4), (10, 2.2))]; f.line((x, y), (x + z * 7 * k, y - (9 + up) * k), T(col, 3)); f.line((x + z * 7 * k, y - (9 + up) * k), (x + z * 16.4 * k, y - (8 + up * 1.3) * k), T(col, 3)); f.px(x + z * 7 * k, y - (10 + up) * k, 'petal_white:3', False)
def imp_behind(f, c):
    o, k = c.o, c.k; b = (c.hip[0] - 3 * k, c.hip[1] + .6); t = c.tl; P = [b, (b[0] - 6 * k, b[1] + 4 + t), (b[0] - 12 * k, b[1] + 2 + t * 1.4), (b[0] - 15 * k, b[1] - 4 * k + t * 1.8)]; [f.limb(P[i], P[i + 1], (1.7, 1.3, 1.0)[i] * k, (1.3, 1.0, .8)[i] * k, o['skin']) for i in (2, 1, 0)]; q = P[3]; f.plate([(q[0] + .4, q[1] + 1.4), (q[0] - 3.4 * k, q[1] - .4), (q[0] - 1.4 * k, q[1] - 5.4 * k), (q[0] + 2.6 * k, q[1] - 1.4 * k)], o['skin'], n=(-.2, -.2))
    w = o.get('wingk', 1.0) * k; up = -c.p.get('ear', 0) * .7; wing(f, c.sh[0] + .4, c.sh[1] - 1, w * .86, -1, far(o['wing']), up + 2, True); wing(f, c.sh[0] - 2.4, c.sh[1] + 1, w, -1, o['wing'], up, True)
def horns_up(f, x, y, q, col, z, side): P = [(x, y), (x + z * 2.4 * q, y - 4 * q), (x + z * (1 if side else 2.2) * q, y - 8.6 * q)]; f.limb(P[1], P[2], 1.4 * q, .5 * q, col); f.limb(P[0], P[1], 2.0 * q, 1.4 * q, col); f.px(x + z * 1.6 * q, y - 2.6 * q, T(col, 1))
def imp_head(f, c):
    o, q, p = c.o, c.q * 1.06, c.p; x, y = c.hd; S = o['skin']; j = p.get('jaw', 0); e = p.get('ear', 0); H = o.get('horn', 'coal'); neck(f, c, 2.6, 2.4); hooded = o['hat'] in ('hood',)
    horns_up(f, x + 3.4 * q, y - 5 * q, q * .9, far(H), 1, True)
    f.ball((x + 2 * q, y + (3 + j * .3) * q), 5.0 * q, 3.0 * q, S, bias=-.1); f.ball((x, y - .6 * q), 7.0 * q, 5.6 * q, S); f.plate([(x + 1.6 * q, y + 1.8 * q), (x + 7.6 * q, y + .8 * q), (x + 6 * q, y + (3.6 + j) * q), (x + 3 * q, y + (3.8 + j) * q)], ['ink:0', 'fire:0', 'fire:1', 'fire:2', 'fire:3'], edge=False); [f.px(x + (2.6 + i * 1.6) * q, y + (2 - i * .3) * q, 'petal_white:4') for i in range(3)]; f.limb((x + 5.6 * q, y - 1.2 * q), (x + 9 * q, y - .2 * q), 1.4 * q, .8 * q, S, bias=.1)
    eye(f, x + 3.2 * q, y - 1.8 * q, o.get('eye', 'fire'), p.get('shut'), True); f.line((x + .8 * q, y - 4 * q), (x + 5.2 * q, y - 3 * q), T(S, 0)); o['hat'] != 'none' and hat(f, c, (x - .4 * q, y), q * .88, 0)
    f.plate([(x - 2 * q, y - 1.8 * q), (x - 8 * q, y - 5.4 * q + e), (x - 12 * q, y - 4 * q + e * 1.5), (x - 7 * q, y - .4 * q + e * .6), (x - 2.4 * q, y + 1.8 * q)], S, n=(-.2, -.3), curve=.5); horns_up(f, x - .6 * q, y - 5.2 * q, q, H, -1, True); o.get('beard') and f.plate([(x + 1.4 * q, y + 5 * q), (x + 5 * q, y + 5.4 * q), (x + 4 * q, y + 11 * q)], o['beard'])
def imp_headf(f, c):
    o, q, cx, y, b = c.o, c.q * 1.06, c.cx, c.hy, c.back; S = o['skin']; j = jaw(c); H = o.get('horn', 'coal')
    [f.plate([(cx + z * 5 * q, y - 2.6 * q), (cx + z * 11 * q, y - 5.4 * q), (cx + z * 14 * q, y - 3.6 * q), (cx + z * 10 * q, y - .2), (cx + z * 5.4 * q, y + 2 * q)], S, n=(z * .15, -.3), curve=.5) for z in (-1, 1)]; f.ball((cx, y + 2.6 * q), 5.0 * q, 3.4 * q, S, bias=-.1); f.ball((cx, y - .6 * q), 7.0 * q, 5.8 * q, S)
    if not b: [(eye(f, cx + z * 3.2 * q, y - 1.6 * q, o.get('eye', 'fire'), big=True), f.line((cx + z * 5.6 * q, y - 4.2 * q), (cx + z * 1.4 * q, y - 2.8 * q), T(S, 0))) for z in (-1, 1)]; f.plate([(cx - 4.4 * q, y + 1.6 * q), (cx, y + 2.6 * q), (cx + 4.2 * q, y + 1.6 * q), (cx + 2.6 * q, y + (4 + j) * q), (cx - 2.8 * q, y + (4 + j) * q)], ['ink:0', 'fire:0', 'fire:1', 'fire:2', 'fire:3'], edge=False); [f.px(cx + d * q - .5, y + 2.4 * q, 'petal_white:4') for d in (-3, -1, 1, 3)]; f.px(cx - .5, y + .4 * q, T(S, 4))
    o['hat'] != 'none' and hat(f, c, (cx, y), q * .88, 2 if b else 1); [horns_up(f, cx + z * 3.6 * q, y - 5 * q, q, H, z, False) for z in (-1, 1)]; o.get('beard') and not b and f.plate([(cx - 2 * q, y + 5 * q), (cx + 2 * q, y + 5 * q), (cx, y + 11 * q)], o['beard'])
def imp_behindf(f, c):
    o, k = c.o, c.k; w = o.get('wingk', 1.0) * k; up = {None: 0, 'up': 3, 'hit': -2}[c.act] + (1 if c.step > 0 else 0)
    if c.back: s = c.step; f.limb((c.cx, c.hip + 2), (c.cx + 5 + s, G - 9), 1.6 * k, 1.2 * k, o['skin']); f.limb((c.cx + 5 + s, G - 9), (c.cx + 11 + s * 2, G - 12), 1.2 * k, .9 * k, o['skin']); q = (c.cx + 11 + s * 2, G - 12); f.plate([(q[0] - 1.6 * k, q[1] + .6), (q[0] + 1.8 * k, q[1] + 1.8 * k), (q[0] + 3.4 * k, q[1] - 4 * k)], o['skin'])
    [wing(f, c.cx + z * 3 * k, c.ch + 1, w, z, o['wing'] if c.back else far(o['wing']), up, False) for z in (-1, 1)]

# ================================================================== the bull folk who work Emberfall's forges
def bull_behind(f, c): b = (c.hip[0] - 4 * c.k, c.hip[1] - 1); t = c.tl; k = c.k; f.limb(b, (b[0] - 5 * k, b[1] + 5 + t), 1.2 * k, 1.0 * k, c.o['skin']); f.limb((b[0] - 5 * k, b[1] + 5 + t), (b[0] - 6.4 * k, b[1] + 10 * k + t * 1.6), 1.0 * k, .8 * k, c.o['skin']); f.ball((b[0] - 6.6 * k, b[1] + 11 * k + t * 1.6), 2 * k, 2.8 * k, c.o.get('hair', 'coal'))
def bull_torso(f, c):
    o, k, t, hip, ch = c.o, c.k, c.t, c.hip, c.chest; S = o['skin']; f.limb(hip, (ch[0], ch[1] + .6), c.w(4.8), c.w(7.0), o.get('tunic', S)); f.ball((ch[0] - 2 * k, ch[1] - 1.4 * k), 5.6 * k, 4.6 * k, o.get('hair', S), bias=.02)      # the hump of the shoulders
    A = o.get('apron')
    if A: f.plate([(ch[0] + .6 * k, ch[1] - 1 * k), (ch[0] + 6.6 * k * t, ch[1] + .6 * k), (hip[0] + 6 * k * t, hip[1]), (hip[0] + 6.4 * k * t, hip[1] + 7 * k), (hip[0] - 1.6 * k, hip[1] + 7.4 * k), (hip[0] - 2.4 * k, hip[1])], A, n=(.05, 0), curve=.6); f.line((ch[0] + .6 * k, ch[1] - 1 * k), (ch[0] - 3 * k, ch[1] - 5 * k), T(A, 3))
    else: f.plate([(hip[0] - 5.6 * k * t, hip[1] - 2), (hip[0] + 5.6 * k * t, hip[1] - 2), (hip[0] + 6 * k * t, hip[1] + 5 * k), (hip[0] + 1, hip[1] + 3.4 * k), (hip[0] - 6 * k * t, hip[1] + 5 * k)], o.get('skirt', 'leather'), n=(-.05, .2))
    o.get('chest') and f.ball((ch[0] + 1.8, ch[1] + 2 * k), 5 * k, 5 * k, o['chest']); belt(f, c, hip[0] - 5.2 * k * t, hip[0] + 5.4 * k * t, hip[1]); o.get('crack') and [f.line((ch[0] + a * k, ch[1] + b * k), (ch[0] + a2 * k, ch[1] + b2 * k), 'fire:%d' % v) for a, b, a2, b2, v in ((-5, 1, -3, 3, 3), (-3, 3, -4, 6, 4), (-2, -4, 0, -2, 3))]
def bull_horn(f, x, y, q, col, z, side):
    P = [(x, y), (x + 3 * q, y - 4.4 * q), (x + 8.6 * q, y - 6.4 * q), (x + 11.4 * q, y - 10 * q)] if side else [(x, y), (x + z * 5 * q, y - .6 * q), (x + z * 9.4 * q, y - 3 * q), (x + z * 9.8 * q, y - 8.4 * q)]; R = (2.4, 2.0, 1.5, .5); [f.limb(P[i], P[i + 1], R[i] * q, R[i + 1] * q, col) for i in (2, 1, 0)]; f.limb(P[0], (P[0][0] * .6 + P[1][0] * .4, P[0][1] * .6 + P[1][1] * .4), 2.7 * q, 2.4 * q, 'brass')
def bull_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; S = o['skin']; M = o.get('muz', 'skin_2'); j = p.get('jaw', 0); e = p.get('ear', 0); f.limb((c.chest[0], c.chest[1] - 2), (x - 1, y + 1), 5.4 * q, 4.8 * q, S); bull_horn(f, x + 1.6 * q, y - 4.6 * q, q * .92, far(o.get('horn', 'marble')), 1, True)
    if o.get('beard'): f.plate([(x - 1 * q, y + 4 * q), (x + 7 * q, y + (6 + j * .5) * q), (x + 5 * q, y + 12 * q), (x + 2.6 * q, y + 9.4 * q), (x + .6 * q, y + 13 * q), (x - 2 * q, y + 8 * q)], o['beard'], n=(0, 0))
    f.limb((x + 2 * q, y + 4 * q), (x + 7.4 * q, y + (5 + j) * q), 3.2 * q, 2.2 * q, M, bias=-.12); j and f.plate([(x + 4 * q, y + 3.6 * q), (x + 9.6 * q, y + 4 * q), (x + 8 * q, y + (4.6 + j) * q), (x + 4.4 * q, y + (4.6 + j * .7) * q)], MAW, edge=False)
    f.ball((x - .8 * q, y - .8 * q), 6.8 * q, 6.0 * q, S); f.limb((x + 2.6 * q, y + 1 * q), (x + 7.6 * q, y + 2.6 * q), 4.4 * q, 3.4 * q, M, bias=.04); f.px(x + 10 * q, y + 1.8 * q, 'ink:0'); f.px(x + 9 * q, y + 1.6 * q, 'ink:0'); f.line((x + 4.6 * q, y + 4.8 * q), (x + 9.6 * q, y + 4.8 * q), T(M, 0)); [f.px(x + a * q, y + b * q, 'gold:%d' % v, False) for a, b, v in ((10.6, 3, 4), (11.4, 4, 5), (10.6, 5, 3))]
    eye(f, x + 2.8 * q, y - 2 * q, o.get('eye', 'fire'), p.get('shut')); f.line((x + .6 * q, y - 4 * q), (x + 5 * q, y - 3 * q), T(S, 0)); f.plate([(x + 3 * q, y - 5.4 * q), (x - 1 * q, y - 8.6 * q), (x - 6 * q, y - 6 * q), (x - 6 * q, y + 1 * q), (x - 3 * q, y - 2.4 * q), (x, y - 3 * q)], o.get('hair', 'coal'), n=(-.1, -.3), curve=.7)
    f.plate([(x - 3 * q, y - 2.4 * q), (x - 9 * q, y - 1.6 * q + e), (x - 8.6 * q, y + 1.4 * q + e), (x - 3 * q, y + .6 * q)], S, n=(-.2, -.1)); bull_horn(f, x - 1.6 * q, y - 4.8 * q, q, o.get('horn', 'marble'), 1, True); o['hat'] != 'none' and hat(f, c, (x - 1 * q, y - .8 * q), q * .82, 0)
def bull_torsof(f, c):
    o, k, t, cx, hip, ch, w = c.o, c.k, c.t, c.cx, c.hip, c.ch, c.w; S = o['skin']; f.limb((cx, hip), (cx, ch + .6), w(5.6), w(8.2), o.get('tunic', S)); c.back and f.ball((cx, ch - 1), 7.6 * k, 5 * k, o.get('hair', S)); A = o.get('apron')
    if A and not c.back: f.plate([(cx - 4.4 * k, ch - 1), (cx + 4.4 * k, ch - 1), (cx + 6 * k, hip), (cx + 6.4 * k, hip + 7 * k), (cx - 6.4 * k, hip + 7 * k), (cx - 6 * k, hip)], A, n=(0, 0), curve=.6); [f.line((cx + z * 4 * k, ch - 1), (cx + z * 5.4 * k, ch - 5 * k), T(A, 3)) for z in (-1, 1)]
    else: f.plate([(cx - 6.4 * k * t, hip - 2), (cx + 6.4 * k * t, hip - 2), (cx + 6.6 * k * t, hip + 5 * k), (cx, hip + 3.6 * k), (cx - 6.6 * k * t, hip + 5 * k)], o.get('skirt', 'leather'), n=(0, .2)); A and [f.line((cx - z * 6 * k, ch - 4 * k), (cx + z * 5 * k, hip - 3), T(A, 2)) for z in (-1, 1)]
    o.get('chest') and not c.back and f.ball((cx, ch + 2 * k), 6 * k, 5 * k, o['chest']); belt(f, c, cx - 6 * k * t, cx + 6 * k * t, hip); o.get('crack') and [f.line((cx + z * a * k, ch + b * k), (cx + z * a2 * k, ch + b2 * k), 'fire:%d' % v) for z in (-1, 1) for a, b, a2, b2, v in ((8, -1, 6, 1, 3), (6, 1, 7, 4, 4))]
def bull_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; M = o.get('muz', 'skin_2'); j = jaw(c); [bull_horn(f, cx + z * 4.4 * q, y - 4 * q, q, o.get('horn', 'marble'), z, False) for z in (-1, 1)]; [f.plate([(cx + z * 5 * q, y - 2.4 * q), (cx + z * 11 * q, y - 1 * q), (cx + z * 10.4 * q, y + 1.6 * q), (cx + z * 5.4 * q, y + .8 * q)], S, n=(z * .15, -.1)) for z in (-1, 1)]
    if o.get('beard') and not b: f.plate([(cx - 5 * q, y + 4 * q), (cx + 5 * q, y + 4 * q), (cx + 3.6 * q, y + 12 * q), (cx, y + 14 * q), (cx - 3.6 * q, y + 12 * q)], o['beard'])
    f.ball((cx, y - .8 * q), 6.8 * q, 6.2 * q, S)
    if not b:
        f.ball((cx, y + (4 + j * .5) * q), 5.0 * q, 3.4 * q, M, bias=-.1); j and f.plate([(cx - 3.4 * q, y + 4.6 * q), (cx + 3.2 * q, y + 4.6 * q), (cx + 2.4 * q, y + (5.4 + j) * q), (cx - 2.6 * q, y + (5.4 + j) * q)], MAW, edge=False); f.ball((cx, y + 2.6 * q), 5.0 * q, 3.2 * q, M, bias=.06); [f.px(cx + z * 2.4 * q - .5, y + 2.4 * q, 'ink:0') for z in (-1, 1)]; [f.px(cx + a * q - .5, y + b_ * q, 'gold:%d' % v) for a, b_, v in ((-1.2, 4.4, 3), (0, 5.2, 5), (1.2, 4.4, 4))]; [(eye(f, cx + z * 3.6 * q, y - 1.8 * q, o.get('eye', 'fire')), f.line((cx + z * 5.6 * q, y - 4 * q), (cx + z * 1.8 * q, y - 2.8 * q), T(S, 0))) for z in (-1, 1)]
    f.plate([(cx - 4.4 * q, y - 4 * q), (cx - 3 * q, y - 8.4 * q), (cx + 3 * q, y - 8.4 * q), (cx + 4.4 * q, y - 4 * q), (cx + 1.6 * q, y - 3 * q), (cx, y - 4.4 * q), (cx - 1.8 * q, y - 2.6 * q)] if not b else [(cx - 5 * q, y - 4 * q), (cx - 3 * q, y - 8.4 * q), (cx + 3 * q, y - 8.4 * q), (cx + 5 * q, y - 4 * q), (cx + 4 * q, y + 6 * q), (cx, y + 9 * q), (cx - 4 * q, y + 6 * q)], o.get('hair', 'coal'), n=(0, -.2), curve=.7); o['hat'] != 'none' and hat(f, c, (cx, y - .8 * q), q * .82, 2 if b else 1)
def bull_behindf(f, c):
    if c.back: k = c.k; s = c.step; f.limb((c.cx, c.hip), (c.cx + 2 + s, G - 9), 1.3 * k, 1.0 * k, c.o['skin']); f.ball((c.cx + 2.4 + s, G - 7), 2 * k, 2.8 * k, c.o.get('hair', 'coal'))

# ================================================================== the dwarves of the Glimmer Highlands, and what the crystals leave of them
def dwf_torso(f, c):
    o, k, t, hip, ch = c.o, c.k, c.t, c.hip, c.chest; clothes(f, c)
def dwf_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; x -= 1.4 * q; S = o['skin']; B_ = o.get('beard', 'hair_ginger'); j = p.get('jaw', 0); t = p.get('tail', 0); f.ball((x, y - .4 * q), 6.8 * q, 6.0 * q, S)
    f.plate([(x - 5 * q, y - 1 * q), (x - 1 * q, y + 1.6 * q), (x + 3 * q, y + 2.2 * q), (x + 8 * q, y + 2.4 * q), (x + 9 * q, y + 8 * q + t * .4), (x + 6.4 * q, y + 14 * q + t * .7), (x + 3.4 * q, y + 11.6 * q + t * .4), (x + 1 * q, y + 14.6 * q + t * .6), (x - 2.6 * q, y + 10 * q), (x - 6 * q, y + 5 * q)], B_, n=(.05, -.05), curve=.8); [f.line((x + d * q, y + 4.4 * q), (x + (d * 1.1 + .2) * q, y + 11 * q + t * .4), T(B_, 1)) for d in (0, 4)]; o.get('braid') and [f.line((x + (2.4 + d) * q, y + 11 * q + t * .4), (x + (3.6 + d) * q, y + 11 * q + t * .4), 'gold:%d' % v) for d, v in ((0, 3), (0, 4))]
    j and f.ball((x + 5 * q, y + 4 * q), 2 * q, (.8 + j * .5) * q, MAW, edge=False); f.ball((x + 5.4 * q, y + 2.6 * q), 3.4 * q, 1.5 * q, B_, bias=.12); f.ball((x + 6.8 * q, y + .4 * q), 2.5 * q, 2.2 * q, o.get('noseC', S), bias=.12); f.limb((x + 1.8 * q, y - 2.6 * q), (x + 6 * q, y - 2.2 * q), 1.2 * q, 1.0 * q, B_); eye(f, x + 3.2 * q, y - .8 * q, o.get('eye', 'magic_teal'), p.get('shut'))
    f.ball((x - 3.4 * q, y + .4 * q), 1.8 * q, 2.4 * q, S); o['hat'] != 'none' and hat(f, c, (x - .4 * q, y - 1.4 * q), q * .92, 0)
def dwf_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; B_ = o.get('beard', 'hair_ginger'); j = jaw(c); [f.ball((cx + z * 6.8 * q, y + .4 * q), 1.8 * q, 2.4 * q, S) for z in (-1, 1)]; f.ball((cx, y - .4 * q), 7.0 * q, 6.0 * q, S)
    if not b:
        f.plate([(cx - 7 * q, y - .6 * q), (cx - 4 * q, y + 2 * q), (cx + 4 * q, y + 2 * q), (cx + 7 * q, y - .6 * q), (cx + 7.6 * q, y + 7 * q), (cx + 4.4 * q, y + 12.6 * q), (cx + 2 * q, y + 11 * q), (cx, y + 15 * q), (cx - 2 * q, y + 11 * q), (cx - 4.4 * q, y + 12.6 * q), (cx - 7.6 * q, y + 7 * q)], B_, n=(0, -.05), curve=.8); [f.line((cx + d * q, y + 4.6 * q), (cx + d * .9 * q, y + 11 * q), T(B_, 1)) for d in (-3.4, 3)]; j and f.ball((cx, y + 4.4 * q), 2.2 * q, (.8 + j * .6) * q, MAW, edge=False); f.ball((cx, y + 2.8 * q), 4.8 * q, 1.5 * q, B_, bias=.12); f.ball((cx, y + .8 * q), 2.4 * q, 2.2 * q, o.get('noseC', S), bias=.12); [(eye(f, cx + z * 3.4 * q, y - 1 * q, o.get('eye', 'magic_teal')), f.limb((cx + z * 1.6 * q, y - 2.6 * q), (cx + z * 5.4 * q, y - 3 * q), 1.1 * q, 1.0 * q, B_)) for z in (-1, 1)]
        o.get('braid') and f.line((cx - 1.4 * q, y + 11.4 * q), (cx + 1.2 * q, y + 11.4 * q), 'gold:4')
    else: f.plate([(cx - 6.6 * q, y - 2 * q), (cx + 6.6 * q, y - 2 * q), (cx + 6 * q, y + 6 * q), (cx + 2 * q, y + 4.4 * q), (cx, y + 7 * q), (cx - 2 * q, y + 4.4 * q), (cx - 6 * q, y + 6 * q)], B_, n=(0, -.1), curve=.8)
    o['hat'] != 'none' and hat(f, c, (cx, y - 1.4 * q), q * .94, 2 if b else 1)
def shard(f, x, y, a, ln, w, col):
    """A crystal growing out of (x, y) toward the angle a: two faces and a lit edge."""
    u = pol((0, 0), a, 1); n = (-u[1], u[0]); P = lambda d, s: (x + u[0] * d + n[0] * s, y + u[1] * d + n[1] * s); f.plate([P(-1, -w), P(ln * .7, -w * .9), P(ln, 0), P(ln * .74, w * .8), P(-1, w)], col, n=(-.15, -.25), curve=.5); f.line(P(0, -w * .3), P(ln * .8, -w * .25), T(col, 4))
def shd_behind(f, c):
    k = c.k; x, y = c.chest; C_ = c.o['shards']; e = c.p.get('ear', 0) * .4; [shard(f, x + a * k, y + b * k, r + e * 3, l * k, w * k, C_ if i % 2 else c.o.get('shards2', C_)) for i, (a, b, r, l, w) in enumerate(((-2, -1, -112, 13, 2.2), (-4, 1, -146, 13, 2.4), (-3, 5, -172, 9, 1.9), (0, -3, -92, 8, 1.7)))]
def shd_torso(f, c):
    o, k, hip, ch = c.o, c.k, c.hip, c.chest; S = o['skin']; f.limb(hip, ch, c.w(4.0), c.w(5.8), S); f.ball((ch[0] - 1.6 * k, ch[1] - .6 * k), 5.4 * k, 4.8 * k, S); [f.line((ch[0] + 1 * k, ch[1] + (1 + i * 2.6) * k), (ch[0] + (5 - i * .6) * k, ch[1] + (1.8 + i * 2.6) * k), T(S, 0)) for i in range(3)]
    f.plate([(hip[0] - 5 * k, hip[1] - 1), (hip[0] + 5 * k, hip[1] - 1), (hip[0] + 5.4 * k, hip[1] + 4 * k), (hip[0] + 2 * k, hip[1] + 6.6 * k), (hip[0], hip[1] + 3 * k), (hip[0] - 3 * k, hip[1] + 7 * k), (hip[0] - 5.6 * k, hip[1] + 4 * k)], o.get('skirt', 'cloth_gray'), n=(-.05, .2)); belt(f, c, hip[0] - 4.6 * k, hip[0] + 4.8 * k, hip[1]); shard(f, ch[0] + 3 * k, ch[1] + 1 * k, -34, 6 * k, 1.5 * k, o['shards'])
def shd_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; S = o['skin']; j = p.get('jaw', 0); C_ = o['shards']; f.limb((c.chest[0], c.chest[1] - 1), (x - 1, y + 1), 3.6 * q, 3.2 * q, S); o.get('beard') and f.plate([(x - 2 * q, y + 3 * q), (x + 7 * q, y + (4.4 + j * .5) * q), (x + 5 * q, y + 10 * q), (x + 3 * q, y + 8 * q), (x + 1 * q, y + 12 * q), (x - 1.6 * q, y + 7 * q)], o['beard'], n=(0, 0))
    f.ball((x + 2.4 * q, y + (3 + j * .4) * q), 4.8 * q, 3.0 * q, S, bias=-.1); f.plate([(x + 2.4 * q, y + 2 * q), (x + 7.6 * q, y + 2 * q), (x + 6 * q, y + (3 + j) * q), (x + 3 * q, y + (3 + j) * q)], MAW, edge=False) if j else f.line((x + 2 * q, y + 3 * q), (x + 7 * q, y + 2.6 * q), T(S, 0)); f.ball((x, y - .6 * q), 6.6 * q, 5.6 * q, S); f.limb((x + 5.4 * q, y - .4 * q), (x + 7.6 * q, y + 1.2 * q), 1.4 * q, 1.7 * q, S, bias=.1); eye(f, x + 3 * q, y - 1.4 * q, o.get('eye', 'magic_teal'), p.get('shut'), True)
    [shard(f, x + a * q, y + b * q, r, l * q, w * q, C_) for a, b, r, l, w in ((-1, -4, -70, 8, 1.8), (-3.6, -3, -108, 10, 2.0), (-5.6, -.6, -150, 7, 1.7))]
def shd_over(f, c): k = c.k; shard(f, c.sh[0] - 1 * k, c.sh[1] - 1 * k, -118, 7 * k, 1.8 * k, c.o['shards'])
def shd_torsof(f, c):
    o, k, cx, hip, ch, w = c.o, c.k, c.cx, c.hip, c.ch, c.w; S = o['skin']
    if not c.back: shd_backs(f, c)
    f.limb((cx, hip), (cx, ch), w(4.6), w(6.8), S); c.back or [f.line((cx - (4 - i * .4) * k, ch + (1.4 + i * 2.6) * k), (cx + (3.6 - i * .4) * k, ch + (1.4 + i * 2.6) * k), T(S, 0)) for i in range(3)]; f.plate([(cx - 5.8 * k, hip - 1), (cx + 5.8 * k, hip - 1), (cx + 6 * k, hip + 4 * k), (cx + 2 * k, hip + 6.6 * k), (cx, hip + 3 * k), (cx - 3 * k, hip + 7 * k), (cx - 6 * k, hip + 4 * k)], o.get('skirt', 'cloth_gray'), n=(0, .2)); belt(f, c, cx - 5.4 * k, cx + 5.4 * k, hip)
    if c.back: shd_backs(f, c)
def shd_backs(f, c): k = c.k; x, y = c.cx, c.ch; C_ = c.o['shards']; D = c.o.get('shards2', C_); [shard(f, x + a * k, y + b * k, r, l * k, w * k, D if i % 2 else C_) for i, (a, b, r, l, w) in enumerate(((-5, -1, -130, 11, 2.2), (5, -1, -52, 11, 2.2), (-3, 2, -108, 9, 2.0), (3.4, 1, -70, 12, 2.2), (0, 4, -92, 9, 1.8)) if c.back else ((-5, -1, -128, 12, 2.2), (5, -1, -50, 13, 2.4)))]
def shd_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; j = jaw(c); C_ = o['shards']; o.get('beard') and not b and f.plate([(cx - 5 * q, y + 3 * q), (cx + 5 * q, y + 3 * q), (cx + 3 * q, y + 10 * q), (cx, y + 12 * q), (cx - 3 * q, y + 10 * q)], o['beard']); f.ball((cx, y + 2.8 * q), 5.0 * q, 3.4 * q, S, bias=-.1); f.ball((cx, y - .6 * q), 6.8 * q, 5.8 * q, S)
    if not b: [eye(f, cx + z * 3.2 * q, y - 1.2 * q, o.get('eye', 'magic_teal'), big=True) for z in (-1, 1)]; f.ball((cx, y + 1.4 * q), 1.6 * q, 1.7 * q, S, bias=.12); f.plate([(cx - 3 * q, y + 3.4 * q), (cx + 2.8 * q, y + 3.4 * q), (cx + 2 * q, y + (4.4 + j) * q), (cx - 2.4 * q, y + (4.4 + j) * q)], MAW, edge=False) if j else f.line((cx - 2.8 * q, y + 4.2 * q), (cx + 2.4 * q, y + 4.2 * q), T(S, 0))
    [shard(f, cx + a * q, y + b_ * q, r, l * q, w * q, C_) for a, b_, r, l, w in ((-4, -3.6, -120, 8, 1.8), (-.6, -4.6, -96, 10, 2.0), (3.6, -3.8, -62, 7, 1.7))]

# ================================================================== the trolls of Frostreach: a hill of shoulders, arms to the ground
def trl_torso(f, c):
    o, k, hip, ch = c.o, c.k, c.hip, c.chest; S = o['skin']; H = o.get('hair', 'cloth_white'); t = c.tl; f.ball((hip[0] + 1.4 * k, hip[1] - 3.4 * k), 6.8 * k, 6.6 * k, S); f.ball((ch[0] - 1.2 * k, ch[1] + 1 * k), 8.0 * k, 6.8 * k, S); f.ball((hip[0] + 4 * k, hip[1] - 3 * k), 4.2 * k, 5.0 * k, o.get('belly', S), edge=False, bias=.05)
    f.plate([(hip[0] - 6.2 * k, hip[1] - 1), (hip[0] + 7 * k, hip[1] - 1), (hip[0] + 6.6 * k, hip[1] + 6 * k), (hip[0] + 3 * k, hip[1] + 4.4 * k), (hip[0] + 1 * k, hip[1] + 7 * k), (hip[0] - 2 * k, hip[1] + 4.6 * k), (hip[0] - 6 * k, hip[1] + 6.4 * k)], o.get('skirt', 'fur_cream'), n=(-.05, .2)); belt(f, c, hip[0] - 6 * k, hip[0] + 6.8 * k, hip[1]); f.ball((hip[0] + 3 * k, hip[1] - 1.4), 1.7 * k, 1.7 * k, 'marble')
    o.get('chest') and f.ball((ch[0] + 2 * k, ch[1] + 2 * k), 5.6 * k, 5.4 * k, o['chest'])
    f.plate([(ch[0] + 3 * k, ch[1] - 6 * k), (ch[0] - 4 * k, ch[1] - 8 * k), (ch[0] - 10 * k, ch[1] - 3 * k), (ch[0] - 11.4 * k, ch[1] + 4 * k + t * .5), (ch[0] - 8.6 * k, ch[1] + 2.4 * k), (ch[0] - 8.8 * k, ch[1] + 9 * k + t * .6), (ch[0] - 5.4 * k, ch[1] + 4 * k), (ch[0] - 3.4 * k, ch[1] + 7 * k), (ch[0] - 1 * k, ch[1] - .6 * k)], H, n=(-.25, -.2), curve=.8); o.get('ice') and [shard(f, ch[0] + a * k, ch[1] + b * k, r, l * k, 1.7 * k, 'ice') for a, b, r, l in ((-6, -5, -118, 8), (-2, -6.4, -96, 7), (-9, -1, -146, 6))]
NOSE = ['cloth_purple:0', 'cloth_purple:2', 'cloth_pink:1', 'cloth_pink:2', 'cloth_pink:3']      # bitten by the frost: the one warm thing about them, so the face can be read
FANG = ['bark_pale:1', 'marble:2', 'marble:4', 'petal_white:4', 'petal_white:4']
def trl_ear(f, x, y, z, q, S, e=0):
    f.plate([(x, y - 2.2 * q), (x + z * 5 * q, y - 5 * q + e), (x + z * 10.4 * q, y - 5.4 * q + e * 1.6), (x + z * 7 * q, y - .6 * q + e * .8), (x + z * .6 * q, y + 2 * q)], S, n=(z * .15, -.3), curve=.5); f.line((x + z * 2.4 * q, y - .8 * q), (x + z * 7 * q, y - 3.4 * q + e), NOSE[1])
def trl_head(f, c):
    o, q, p = c.o, c.q, c.p; x, y = c.hd; S = o['skin']; H = o.get('hair', 'cloth_white'); M = o.get('belly', S); j = p.get('jaw', 0); e = p.get('ear', 0); bare = o['hat'] == 'none'
    f.limb((c.chest[0] + 1, c.chest[1] - .6), (x - 1.4 * q, y + 1.4 * q), 5.8 * q, 5.0 * q, S)
    if o.get('beard'): f.plate([(x - 3 * q, y + 4 * q), (x + 7.4 * q, y + (6 + j * .5) * q), (x + 5.4 * q, y + 12 * q), (x + 2.8 * q, y + 10 * q), (x + .2 * q, y + 14.6 * q), (x - 3.2 * q, y + 9 * q)], o['beard'], n=(0, 0))
    # the jaw: it juts out past the nose, two tusks standing up from it
    f.ball((x + 2.6 * q, y + (3.8 + j * .55) * q), 7.0 * q, 3.8 * q, M, bias=-.04)
    f.plate([(x + .6 * q, y + 1.6 * q), (x + 9.4 * q, y + 1.8 * q), (x + 8.6 * q, y + (3 + j) * q), (x + 1.6 * q, y + (3 + j) * q)], MAW, edge=False) if j else f.line((x + .4 * q, y + 2.4 * q), (x + 8.8 * q, y + 2.2 * q), T(S, 0))
    f.ball((x - .6 * q, y - 1.2 * q), 6.9 * q, 5.4 * q, S)
    for d, l in ((3.2, 3.4), (7.8, 4.6)): a = (x + d * q, y + (3.2 + j * .8) * q); f.limb(a, (a[0] + .9 * q, a[1] - l * q), 1.35 * q, .5 * q, FANG, bias=.1)
    # the eye in its socket, the nose, and a brow like a snowdrift
    f.ball((x + 3.2 * q, y - 1.4 * q), 2.4 * q, 1.7 * q, [T(S, 0)] * 5, edge=False); eye(f, x + 3.2 * q, y - 1.4 * q, o.get('eye', 'petal_yellow'), p.get('shut'))
    f.limb((x + 5.4 * q, y - 2.0 * q), (x + 9.4 * q, y - .4 * q), 1.7 * q, 2.9 * q, o.get('noseC', NOSE), bias=.08); f.px(x + 10 * q, y + 1.0 * q, NOSE[0])
    f.limb((x + 1.2 * q, y - 3.8 * q), (x + 5.8 * q, y - 3.4 * q), 1.4 * q, 1.0 * q, S, bias=.12); f.line((x + 1.4 * q, y - 3.4 * q), (x + 6 * q, y - 2.8 * q), T(H, 3))
    trl_ear(f, x - 2.6 * q, y - .6 * q, -1, q, S, e)
    if bare:      # a mane of white hair, blown back in spikes
        for a, l, b, d in ((-158, 9.5, -3.4, -2.2), (-138, 9.5, -2.6, -4), (-118, 8.6, -.6, -5), (-98, 7.4, 1.6, -5.2), (-76, 5.6, 3.4, -4.8)): u = (x + b * q, y + d * q); t = pol(u, a + e, l * q); f.plate([pol(u, a - 90, 2.4 * q), t, pol(u, a + 90, 2.4 * q)], H, n=(-.15, -.25), curve=.5)
        f.limb((x - 4 * q, y - 3.8 * q), (x + 2.6 * q, y - 5.4 * q), 2.2 * q, 1.7 * q, H, edge=False)
    else: hat(f, c, (x - .8 * q, y - 1.4 * q), q * .92, 0)
def trl_torsof(f, c):
    o, k, cx, hip, ch = c.o, c.k, c.cx, c.hip, c.ch; S = o['skin']; H = o.get('hair', 'cloth_white'); f.ball((cx, hip - 3 * k), 8.0 * k, 6.8 * k, S); f.ball((cx, ch + 1 * k), 9.6 * k, 6.8 * k, S)
    if not c.back: f.ball((cx, hip - 2.6 * k), 5.6 * k, 5.2 * k, o.get('belly', S), edge=False, bias=.05); f.px(cx - .5, hip - 3 * k, T(S, 0)); o.get('chest') and f.ball((cx, ch + 2 * k), 7 * k, 5.6 * k, o['chest'])
    f.plate([(cx - 7.4 * k, hip - 1), (cx + 7.4 * k, hip - 1), (cx + 7 * k, hip + 6 * k), (cx + 3.4 * k, hip + 4.4 * k), (cx, hip + 7 * k), (cx - 3.4 * k, hip + 4.4 * k), (cx - 7 * k, hip + 6 * k)], o.get('skirt', 'fur_cream'), n=(0, .2)); belt(f, c, cx - 7.2 * k, cx + 7.2 * k, hip); c.back or f.ball((cx, hip - 1), 1.8 * k, 1.7 * k, 'marble')
    if c.back: f.plate([(cx - 9 * k, ch - 5 * k), (cx + 9 * k, ch - 5 * k), (cx + 10 * k, ch + 4 * k), (cx + 6 * k, ch + 3 * k), (cx + 4 * k, ch + 10 * k), (cx, ch + 5 * k), (cx - 3.4 * k, ch + 11 * k), (cx - 6 * k, ch + 3 * k), (cx - 10 * k, ch + 4 * k)], H, n=(0, -.2), curve=.8); o.get('ice') and [shard(f, cx + a * k, ch + b * k, r, l * k, 1.7 * k, 'ice') for a, b, r, l in ((-5, 0, -112, 8), (0, -2, -90, 9), (5, 0, -68, 8))]
    else: [f.plate([(cx + z * 3 * k, ch - 6 * k), (cx + z * 10.4 * k, ch - 4 * k), (cx + z * 11 * k, ch + 3 * k), (cx + z * 8.4 * k, ch + 1 * k), (cx + z * 7 * k, ch + 5 * k), (cx + z * 5 * k, ch - 1 * k)], H, n=(z * .2, -.2)) for z in (-1, 1)]
def trl_headf(f, c):
    o, q, cx, y, b = c.o, c.q, c.cx, c.hy, c.back; S = o['skin']; H = o.get('hair', 'cloth_white'); M = o.get('belly', S); j = jaw(c); [trl_ear(f, cx + z * 5.2 * q, y - .6 * q, z, q, S) for z in (-1, 1)]
    f.ball((cx, y + (3.4 + j * .4) * q), 7.4 * q, 4.4 * q, M if not b else S, bias=-.04); f.ball((cx, y - 1.2 * q), 7.2 * q, 5.6 * q, S)
    if not b:
        f.plate([(cx - 5 * q, y + 2.6 * q), (cx + 5 * q, y + 2.6 * q), (cx + 4 * q, y + (4 + j) * q), (cx - 4 * q, y + (4 + j) * q)], MAW, edge=False) if j else f.line((cx - 5 * q, y + 3.6 * q), (cx + 4.6 * q, y + 3.6 * q), T(S, 0))
        for z in (-1, 1): f.ball((cx + z * 3.6 * q, y - 1.4 * q), 2.1 * q, 1.6 * q, [T(S, 0)] * 5, edge=False); eye(f, cx + z * 3.6 * q, y - 1.4 * q, o.get('eye', 'petal_yellow')); a = (cx + z * 4.8 * q, y + (4.6 + j * .7) * q); f.limb(a, (a[0] + z * .5 * q, a[1] - 4.6 * q), 1.35 * q, .5 * q, FANG, bias=.1)
        f.limb((cx, y - 1.6 * q), (cx, y + 1.2 * q), 1.6 * q, 2.7 * q, o.get('noseC', NOSE), bias=.08); [f.px(cx - .5 + z * 1.4 * q, y + 2.2 * q, NOSE[0]) for z in (-1, 1)]
        [(f.limb((cx + z * 1.6 * q, y - 3.4 * q), (cx + z * 5.6 * q, y - 4 * q), 1.4 * q, 1.0 * q, S, bias=.12), f.line((cx + z * 1.4 * q - .5, y - 2.8 * q), (cx + z * 5.8 * q - .5, y - 3.6 * q), T(H, 3))) for z in (-1, 1)]
        o.get('beard') and f.plate([(cx - 6 * q, y + (5.6 + j * .5) * q), (cx, y + (7.2 + j * .5) * q), (cx + 6 * q, y + (5.6 + j * .5) * q), (cx + 3.6 * q, y + 12 * q), (cx, y + 15 * q), (cx - 3.6 * q, y + 12 * q)], o['beard'])
    if o['hat'] == 'none':
        for i, a in enumerate((-150, -30, -128, -52, -106, -74, -90)): u = (cx + math.cos(math.radians(a)) * 4.4 * q, y - 2.6 * q + math.sin(math.radians(a)) * 2.6 * q); t = pol(u, a, (8 - abs(a + 90) * .03) * q); f.plate([pol(u, a - 90, 2.4 * q), t, pol(u, a + 90, 2.4 * q)], H, n=(0, -.25), curve=.5)
        f.limb((cx - 4 * q, y - 4.4 * q), (cx + 4 * q, y - 4.4 * q), 1.9 * q, 1.9 * q, H, edge=False)
        if b: f.plate([(cx - 6.4 * q, y - 4 * q), (cx + 6.4 * q, y - 4 * q), (cx + 6 * q, y + 3 * q), (cx + 3.4 * q, y + 6 * q), (cx + 1.6 * q, y + 4.6 * q), (cx, y + 8 * q), (cx - 2 * q, y + 5 * q), (cx - 4.4 * q, y + 6.4 * q), (cx - 6 * q, y + 2.6 * q)], H, n=(0, -.1), curve=.7, edge=False)
    else: hat(f, c, (cx, y - 1.2 * q), q * .96, 2 if b else 1)

# ================================================================== the walrus folk, who hunt the ice edge
def wal_torso(f, c):
    o, k, hip, ch = c.o, c.k, c.hip, c.chest; J = o['tunic']; f.ball((hip[0] + .6 * k, hip[1] - 2 * k), 7.8 * k, 7.4 * k, J); f.ball((ch[0] + .2 * k, ch[1] + 2 * k), 7.0 * k, 6.4 * k, J, edge=False); f.ball((hip[0] + .6 * k, hip[1] + 3.6 * k), 8.0 * k, 2.4 * k, o.get('trimf', 'fur_cream')); belt(f, c, hip[0] - 7 * k, hip[0] + 8 * k, hip[1] - 1); f.line((ch[0] + 5 * k, ch[1] - 2 * k), (hip[0] + 6 * k, hip[1] - 2), T(J, 1)); [f.px(ch[0] + 4.4 * k, ch[1] + i * 3 * k, 'marble:4') for i in range(3)]
    f.ball((ch[0] + .6 * k, ch[1] - 2.6 * k), 7.2 * k, 3.2 * k, o.get('trimf', 'fur_cream'), bias=.05)
TUSK = ['marble:1', 'marble:3', 'petal_white:3', 'petal_white:4', 'petal_white:4']
def wal_face(f, x, y, q, o, view, j=0, shut=False):
    S = o['skin']; W_ = o.get('pads', ['stone_warm:1', 'stone_warm:3', 'stone_warm:4', 'stone_warm:5', 'marble:4'])
    if view == 0:
        f.ball((x - .4 * q, y - .6 * q), 6.8 * q, 6.0 * q, S); j and f.ball((x + 4.4 * q, y + 5 * q), 2.6 * q, (1 + j * .5) * q, MAW, edge=False); f.limb((x + 3.6 * q, y + 4 * q), (x + 4.8 * q, y + 12.8 * q), 1.7 * q, .7 * q, far(TUSK)); f.limb((x + 6.4 * q, y + 3.8 * q), (x + 7.8 * q, y + 13.4 * q), 1.9 * q, .8 * q, TUSK); f.ball((x + 5 * q, y + 2.2 * q), 4.2 * q, 3.2 * q, W_, bias=.02); [f.px(x + a * q, y + b * q, T(S, 0)) for a, b in ((4, 2), (6, 3), (5, 1), (7, 1.6))]; f.ball((x + 7.4 * q, y - .6 * q), 1.8 * q, 1.2 * q, 'ink', edge=False); eye(f, x + 3 * q, y - 2 * q, o.get('eye', 'magic_blue'), shut); f.line((x + 1 * q, y - 3.8 * q), (x + 4.6 * q, y - 3.4 * q), T(S, 0)); [f.line((x + 5 * q, y + (2.4 + i) * q), (x + 10.4 * q, y + (2.6 + i * 1.8) * q), 'petal_white:3', False) for i in range(2)]
    else:
        f.ball((x, y - .6 * q), 7.2 * q, 6.2 * q, S)
        if view == 1:
            j and f.ball((x, y + 5 * q), 2.6 * q, (1 + j * .6) * q, MAW, edge=False); [f.limb((x + z * 2.8 * q, y + 4 * q), (x + z * 3.4 * q, y + 13.4 * q), 1.9 * q, .8 * q, TUSK) for z in (-1, 1)]; [f.ball((x + z * 2.5 * q, y + 2.6 * q), 3.3 * q, 2.9 * q, W_, bias=.02) for z in (-1, 1)]; [f.px(x + z * a * q - .5, y + b * q, T(S, 0)) for z in (-1, 1) for a, b in ((2, 2.4), (3.6, 3.2), (4, 1.8))]; f.ball((x, y - .2 * q), 2.0 * q, 1.3 * q, 'ink', edge=False); [(eye(f, x + z * 3.6 * q, y - 2 * q, o.get('eye', 'magic_blue')), f.line((x + z * 5.6 * q, y - 3.8 * q), (x + z * 2 * q, y - 3.6 * q), T(S, 0)), f.line((x + z * 5.4 * q, y + 3 * q), (x + z * 9 * q, y + 3.6 * q), 'petal_white:3', False)) for z in (-1, 1)]
def furhood(f, x, y, q, o, view):
    H = o.get('hc', 'cloth_blue'); R = o.get('trimf', 'fur_cream')
    if view == 0: f.plate([(x + 2 * q, y - 5.6 * q), (x - 3 * q, y - 8.6 * q), (x - 8 * q, y - 5 * q), (x - 9 * q, y + 2 * q), (x - 6 * q, y + 7 * q), (x - 1.4 * q, y + 6 * q), (x - 2 * q, y - 1 * q)], H, n=(-.15, -.2), curve=.8); [f.ball((x + a * q, y + b * q), 2.5 * q, 2.3 * q, R, edge=i == 0) for i, (a, b) in enumerate(((3.6, -6.4), (.8, -5.2), (-1, -2.6), (-1.6, .6), (-1.4, 3.6), (0, 6.4)))]
    elif view == 1: f.ball((x, y - 1 * q), 9.6 * q, 8.6 * q, H); [f.ball((x + math.cos(a * math.pi / 6) * 7.8 * q, y - .4 * q + math.sin(a * math.pi / 6) * 7.0 * q), 2.4 * q, 2.3 * q, R, edge=False) for a in range(12)]
    else: f.ball((x, y - .6 * q), 9.4 * q, 8.8 * q, H); f.line((x, y - 8 * q), (x, y + 6 * q), T(H, 1)); [f.ball((x + math.cos(a * math.pi / 8 + math.pi) * 9 * q, y - .4 * q + math.sin(a * math.pi / 8 + math.pi) * 8.2 * q), 1.7 * q, 1.6 * q, R, edge=False) for a in range(9)]
def wal_head(f, c): o, q = c.o, c.q; x, y = c.hd; x -= .6 * q; h_ = o.get('hoodf', 1); wal_face(f, x, y, q, o, 0, c.p.get('jaw', 0), c.p.get('shut')); h_ and furhood(f, x, y, q, o, 0); o['hat'] != 'none' and hat(f, c, (x - .6 * q, y - .6 * q), q * .92, 0)
def wal_torsof(f, c):
    o, k, cx, hip, ch = c.o, c.k, c.cx, c.hip, c.ch; J = o['tunic']; R = o.get('trimf', 'fur_cream'); f.ball((cx, hip - 2 * k), 8.8 * k, 7.6 * k, J); f.ball((cx, ch + 2 * k), 8.0 * k, 6.4 * k, J, edge=False); f.ball((cx, hip + 3.6 * k), 9.0 * k, 2.6 * k, R); belt(f, c, cx - 8.4 * k, cx + 8.4 * k, hip - 1); c.back or (f.line((cx, ch), (cx, hip - 2), T(J, 1)), [f.px(cx - 2.4, ch + (1 + i * 3) * k, 'marble:4') for i in range(3)]); f.ball((cx, ch - 2.4 * k), 8.4 * k, 3.4 * k, R, bias=.05)
def wal_headf(f, c):
    o, q = c.o, c.q; x, y, b = c.cx, c.hy, c.back; h_ = o.get('hoodf', 1)
    if h_ and not b: furhood(f, x, y, q, o, 1)
    wal_face(f, x, y, q * (.9 if h_ and not b else 1), o, 2 if b else 1, jaw(c))
    if h_ and b: furhood(f, x, y, q, o, 2)
    o['hat'] != 'none' and hat(f, c, (x, y - .6 * q), q * .94, 2 if b else 1)

# ------------------------------------------------------------------ how each people is built (what the skeleton is told), and what draws it
KINDS = dict(
    satyr=dict(leg_='digi-hoof', leg=.6, behind=satyr_behind, torso=satyr_torso, head=satyr_head, torsof=satyr_torsof, headf=satyr_headf, low=.6),
    straw=dict(leg_='straw', hand='straw', leg=2.4, thin=.9, behind=straw_behind, torso=straw_torso, head=straw_head, behindf=straw_behindf, torsof=straw_torsof, headf=straw_headf),
    crow=dict(leg_='digi-talon', leg=1, thin=.96, nx=.6, ny=-.6, hand='claw', behind=crow_behind, torso=clothes, head=crow_head, over=crow_over, behindf=crow_behindf, torsof=clothesf, headf=crow_headf, overf=crow_overf),
    fin=dict(leg_='web', nx=.4, ny=-1.2, behind=fin_behind, torso=clothes, head=fish_head, behindf=fin_behindf, torsof=clothesf, headf=fish_headf, low=1.0),
    lizard=dict(leg_='digi-claw', nx=3.4, ny=-2.0, cx=.6, hand='claw', behind=liz_behind, torso=liz_torso, head=liz_head, behindf=liz_behindf, torsof=liz_torsof, headf=liz_headf, low=1.8),
    toad=dict(leg_='web', leg=-1.6, tall=-1, nx=.6, ny=-1.6, torso=toad_torso, head=toad_head, torsof=toad_torsof, headf=toad_headf, stance=5.6, low=.6),
    myc=dict(leg_='stub', leg=-2, tall=-.6, nx=-1.4, ny=-1.4, hand='mitt', arm_=(2.4, 2.0, 2.0, 2.0), torso=myc_torso, head=myc_head, over=myc_over, torsof=myc_torsof, headf=myc_headf, overf=myc_overf, low=.8),
    centaur=dict(W=96, leg=8, hx=9, cx=9, nx=2.4, legs=cent_legs, behind=cent_behind, torso=clothes, head=cent_head, legsf=cent_legsf, behindf=cent_behindf, torsof=clothesf, headf=cent_headf),
    jackal=dict(leg_='digi-paw', leg=1.4, thin=.88, nx=.4, tall=.4, hand='claw', behind=jack_behind, torso=jack_torso, head=jack_head, torsof=jack_torsof, headf=jack_headf, low=.4),
    bones=dict(leg_='bone', hand='bone', leg=.8, tall=.2, torso=bone_torso, head=bone_head, over=bone_over, torsof=bone_torsof, headf=bone_headf, overf=bone_overf),
    imp=dict(leg_='digi-claw', leg=-.6, thin=.84, tall=-1, hand='claw', behind=imp_behind, torso=clothes, head=imp_head, behindf=imp_behindf, torsof=clothesf, headf=imp_headf, low=.6),
    bull=dict(leg_='digi-hoof', thin=1.08, nx=2.6, ny=-2.4, arm_=(3.2, 2.6, 2.5, 2.1), wide=7.6, behind=bull_behind, torso=bull_torso, head=bull_head, behindf=bull_behindf, torsof=bull_torsof, headf=bull_headf, low=1.8),
    dwarf=dict(leg=-3.4, thin=1.2, tall=-1.4, ny=-1.0, nx=-.4, hx=1, torso=dwf_torso, head=dwf_head, torsof=clothesf, headf=dwf_headf, stance=4.8, low=.6),
    shard=dict(leg=-1.6, thin=.96, nx=3.6, ny=-3.0, cx=1.6, reach=1.16, hand='claw', arm_=(2.4, 2.0, 2.0, 2.0), behind=shd_behind, torso=shd_torso, head=shd_head, over=shd_over, torsof=shd_torsof, headf=shd_headf, low=2.4),
    troll=dict(rest={-52: 24}, leg_='stub', leg=-2.4, nx=6.4, ny=-5.6, cx=1.4, reach=1.14, hand='mitt', arm_=(3.6, 3.0, 2.9, 2.6), wide=8.4, stance=5.0, torso=trl_torso, head=trl_head, torsof=trl_torsof, headf=trl_headf, low=3.4),
    walrus=dict(leg_='web', leg=-2.4, tall=-1.4, nx=-.2, ny=-1.8, hand='mitt', arm_=(3.4, 2.9, 2.6, 2.3), wide=7.4, stance=4.8, torso=wal_torso, head=wal_head, torsof=wal_torsof, headf=wal_headf, low=1.4))
