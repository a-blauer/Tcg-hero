"""1.28.0: what the people of art400_doll.py do all day, and what is in their hands while they do it.

ACTS has every act: its name, the side it is seen from and its poses. Each townsperson has a second sheet of them (assets/actors/do/<name>.png), laid out by data/do.json:
{"adult": {act: {side: [first picture, how many]}}, "child": {...}}."""
from art400_doll import *


def other(d, *cols):
    """The first of these colors that is not the one of what they wear, so that what they hold can be seen."""
    has = [d.o.get('cols', {}).get(k) for k in ('coat', 'shirt', 'legs')]; return next((c for c in cols if c not in has), cols[0])
def prop(d, what):
    """Puts something into the hands of a doll. A prop is (its name, its own settings)."""
    name, o = (what, {}) if isinstance(what, str) else what; m, T, B = d.m, d.T, d.B; h0, h1 = d.hands; g = m.group(); e = B['dep']; R = d.R
    if name == 'broom':
        a, b = V(o['a']), V(o['b']); u = unit(b - a); m.limb(g, a, lerp(a, b, .84), .56, .56, 'wood_light', near=.5); m.limb(m.group(), lerp(a, b, .78), b, 1.05, 2.5, 'straw', near=.3); m.limb(m.group(), lerp(a, b, .76), lerp(a, b, .81), 1.25, 1.25, other(d, 'cloth_red', 'cloth_blue'), near=.5)
    elif name == 'crate':
        c = T.p(e + 3.3, 2.9, 0); m.box(g, c, (2.35, 2.5, 3.2), 'wood', R=R, r=.25, near=.1)
        for y in (-2.1, 2.1): m.paintbox(g, c + R @ V(0, y, 0), (4, .45, 5), 'wood_dark', R=R)
        for z in (-2.8, 2.8): m.paintbox(g, c + R @ V(0, 0, z), (4, 4, .42), 'wood_dark', R=R)
        for q, col in (((.3, 2.8, 1.3), 'berry'), ((-.4, 3.0, -.9), 'leaf'), ((.5, 2.7, -2.0), 'cloth_orange'), ((-.2, 2.9, .1), 'wheat')): m.ball(m.group(), c + R @ V(q), (1.15, 1.05, 1.15), col)
    elif name == 'basket':
        c = h0 + V(.3, -2.3, .3); m.cone(g, c, 1.55, 1.9, 2.6, 'wheat', sz=1.1, r=.35, near=.2); m.paintbox(g, c + V(0, 1.2, 0), (6, .45, 6), 'wood'); m.ring(m.group(), c + V(0, 1.9, 0), .4, 2.1, .4, 'wood', near=.2)
        for q, col in (((.5, 1.8, 1.0), 'cloth_red'), ((-.6, 1.9, -.6), 'cloth_orange'), ((.6, 2.0, -.8), 'leaf')): m.ball(m.group(), c + V(q), (1.1, 1.1, 1.1), col)
    elif name == 'book':
        c = (h0 + h1) / 2 + R @ V(1.0, 1.0, 0); Q_ = R @ rot(-24); w = 2.05; col = other(d, 'cloth_blue', 'cloth_red', 'cloth_green')
        for s in (1, -1): Rs = Q_ @ ry(math.radians(-18 * s)); m.box(g, c + Q_ @ V(0, 0, w * .92 * s), (.4, 2.05, w), col, R=Rs, r=.1, near=.6); m.box(m.group(), c + Q_ @ V(-.45, .35, w * .90 * s), (.4, 2.05, w * .9), 'fur_cream', R=Rs, r=.1, near=.6)
        m.paintbox(g, c + Q_ @ V(.4, 0, 0), (1, 4, .34), 'gold', R=Q_)
    elif name == 'mug': c = h0 + R @ V(1.0, .8, 0); m.cone(g, c, 1.35, 1.15, 1.15, 'wood', r=.2, near=.6); m.ball(m.group(), c + V(0, 1.5, 0), (1.15, .6, 1.15), 'fur_cream', near=.7); m.paintbox(g, c, (3, .3, 3), 'iron')
    elif name == 'bread': m.ball(g, h0 + R @ V(1.1, .8, 0), (1.7, 1.15, 1.25), 'wheat', near=.7)
    elif name == 'hammer': u = unit(h0 - d.sh[0]); f = unit(V(-u[1], u[0], 0) + u * .55); a = h0; b = h0 + f * 4.6; m.limb(g, a - f * 1.0, b, .52, .52, 'wood_light', near=.5); n = V(-f[1], f[0], 0); m.limb(m.group(), b - n * 1.8, b + n * 1.8, 1.15, 1.15, 'iron', near=.6)
    elif name == 'lute':
        c = T.p(e + 2.0, 1.5, 1.4); a = T.p(e + 1.7, 5.4, -7.0); m.ball(g, c, (1.3, 2.7, 3.2), 'wood_light', near=.3); m.limb(g, c, a, .78, .62, 'wood_dark', near=.4); m.ball(m.group(), c + R @ V(1.2, .2, -.4), (.45, .85, .85), 'bark_dark', near=.6); m.limb(m.group(), a, a + R @ V(-.4, .9, -1.1), .85, .7, 'wood', near=.5)
    elif name == 'brush':
        f = unit(h0 - d.sh[0]); m.limb(g, h0, h0 + f * 2.8 + V(0, 1.2, 0), .46, .40, 'wood_light', near=.5); m.ball(m.group(), h0 + f * 3.0 + V(0, 1.3, 0), .75, 'cloth_red', near=.7); c = h1 + R @ V(.6, .5, -.8); m.ball(m.group(), c, (.5, 1.9, 2.5), 'wood_light', near=.3)
        for q, col in (((.4, .9, .8), 'cloth_red'), ((.4, -.5, 1.3), 'cloth_blue'), ((.4, .5, -1.0), 'cloth_yellow')): m.ball(m.group(), c + V(q), .65, col, near=.7)
    elif name == 'can':
        c = h0 + V(.7, -1.7, 0); Q_ = rot(-28 if o.get('pour') else 0); m.cone(g, c, 1.6, 1.8, 1.55, 'leaf_teal', R=Q_, r=.2, near=.3); m.limb(g, c + Q_ @ V(1.0, -.4, 0), c + Q_ @ V(4.3, 1.7, 0), .65, .5, 'leaf_teal', near=.4); m.ball(m.group(), c + Q_ @ V(4.5, 1.8, 0), .9, 'brass', near=.5); m.ring(m.group(), c + Q_ @ V(-.4, 2.2, 0), 1.2, .35, .4, 'leaf_teal', R=Q_ @ rx(math.pi / 2), near=.3)
        if o.get('pour'):
            t = c + Q_ @ V(4.8, 1.7, 0)
            for i in range(5): y = t[1] - 1.4 - i * 1.7 - o['pour'] * .8; m.ball(m.group(), V(t[0] + .4 + i * .32, y, (i % 2) * .9 - .4), (.42, .7, .42), 'crystal_blue', near=.5) if y > .6 else None
    elif name == 'pole':
        a = h0; top = a + V(6.4, 7.4, 0); m.limb(g, a - V(3.6, 4.2, 0), top, .5, .46, 'wood_light', near=.5); m.limb(m.group(), top, top + V(.1, 1.9 + .6 * o.get('i', 0), 0), 1.05, .3, 'fire', near=.6); m.ball(m.group(), top, .9, 'iron', near=.7)
    elif name == 'lantern': c = h0 + V(.4, -2.7, .2); m.box(g, c, (1.25, 1.6, 1.25), 'magic_gold', r=.2, near=.4); m.box(m.group(), c + V(0, 1.8, 0), (1.5, .45, 1.5), 'iron', near=.6); m.box(m.group(), c - V(0, 1.7, 0), (1.45, .4, 1.45), 'iron', near=.6)
    elif name == 'cards':
        c = h1 + R @ V(.6, 1.4, 0)
        for i, a in enumerate((-24, 0, 24)): m.box(m.group(), c + R @ V(.12 * i, .7, 1.05 * (i - 1)), (.3, 1.75, 1.1), 'fur_cream' if i != 1 else 'cloth_red', R=R @ rot(-8, 0, -a), near=.6)
        if o.get('put'): m.box(m.group(), h0 + R @ V(1.2, .3, 0), (1.2, .35, .95), 'fur_cream', near=.7)
    elif name == 'crumbs':
        m.ball(g, h1 + R @ V(.8, .1, 0), (1.5, 1.7, 1.5), 'leather', near=.3); m.ball(m.group(), h1 + R @ V(.9, 1.4, 0), (1.0, .6, 1.0), 'wheat', near=.5)
        if o.get('thrown'): [m.ball(m.group(), h0 + V(1.4 + 1.0 * i, 1.0 - .55 * i * i * .5, (i % 3 - 1) * 1.0), .52, 'wheat', near=.6) for i in range(5)]
    elif name == 'rope':                                             # a skipping rope, from hand to hand, over the head or under the feet
        p0, p1 = h0, h1; mid = (p0 + p1) / 2; y = o['y']; n = 12; pts = [V(p0[0] * (1 - t) + p1[0] * t, 0, p0[2] * (1 - t) + p1[2] * t) * V(1, 1, 1 + .35 * math.sin(math.pi * t)) + V(o.get('x', 0) * math.sin(math.pi * t), mid[1] + (y - mid[1]) * math.sin(math.pi * t) ** .55, 0) for t in [i / n for i in range(n + 1)]]; m.chain(g, pts, [.48] * (n + 1), 'fur_cream', kin=.2, near=.6)
    elif name == 'string': m.limb(g, h0, h0 + V(6.5, 13.0, 0), .36, .34, 'fur_cream', near=.4)
    elif name == 'flowers':
        c = lerp(h0, h1, .5)
        for a, l, col in ((-30, 3.6, 'petal_red'), (0, 4.6, 'petal_yellow'), (30, 3.6, 'petal_violet'), (-12, 2.6, 'petal_white'), (14, 2.8, 'petal_red')): t = c + rot(0, 0, a) @ V(1.0, l, 0); m.limb(g, c, t, .45, .4, 'leaf', near=.4); m.ball(m.group(), t, 1.15, col, near=.6)


# ==================================================================== what they do
def _broom(bx, lift, tw, bz=2.2): a = V(2.6 + bx * .12, 20.0, 2.6); b = V(bx, 1.0 + lift, bz); return Q(((1.4, 0, 0), (-2.0, 0, -6)), y=.5, x=-1.6, lean=9, twist=tw, nod=1, arms=(('to', lerp(a, b, .24)), ('to', lerp(a, b, .52))), prop=('broom', dict(a=a, b=b)))
HOLD = lambda z=2.75, y=1.3, x=3.4: (('at', (x + 1.0, y, z)), ('at', (x + 1.0, y, -z)))
def _w(i, arms, prop, lean=2): q = walk(i, 8); q = dict(q); a0, a1 = q['arms']; q['arms'] = (arms[0] or a0, arms[1] or a1); q['prop'] = prop; q['lean'] = lean; q['twist'] = q['twist'] * .4; return q
CARRY = [_w(i, HOLD(), 'crate', -3) for i in range(8)]
SHOP = [_w(i, ((14, 74, 10), None), 'basket') for i in range(8)]
LANT = [_w(i, ((58, 26, 8), None), 'lantern') for i in range(8)]
BOOK = (('at', (4.3, 3.7, 1.7)), ('at', (4.3, 3.7, -1.7)))
ACTS = [
    ('sweep', 's', [_broom(5.4, 0, -6), _broom(7.8, 0, 2), _broom(10.2, .3, 8), _broom(7.6, 1.6, 0)]),
    ('read', 'f', [sit(arms=BOOK, nod=1, prop='book'), sit(arms=(('at', (4.8, 4.6, .3)), BOOK[1]), nod=1, prop='book')]), ('stand_read', 's', [Q(arms=BOOK, nod=1, prop='book')]),
    ('water', 's', [Q(((1.0, 0, 0), (-1.0, 0, 0)), lean=8, nod=1, arms=((52, 18, 6), (6, 20, 10)), prop=('can', dict(pour=p))) for p in (1, 2)]),
    ('hammer', 's', [Q(((1.6, 0, 0), (-1.6, 0, 0)), lean=6, nod=1, arms=((96, 62, 10), (44, 24, 8)), prop='hammer'), Q(((1.6, 0, 0), (-1.6, 0, 0)), lean=11, nod=1, arms=((70, 30, 8), (44, 24, 8)), prop='hammer'), Q(((1.6, 0, 0), (-1.6, 0, 0)), y=.5, lean=15, nod=1, arms=((52, 8, 6), (44, 24, 8)), prop='hammer')]),
    ('lute', 'f', [Q(arms=(('at', (4.2, 1.6 + dy, 1.4)), ('at', (3.4, 4.0, -4.4))), prop='lute', head=(0, hy)) for dy, hy in ((.8, 0), (-.4, 0), (-.9, 1))]),
    ('paint', 'b', [Q(((.8, 0, 0), (-.8, 0, 0)), arms=((92, 22, 26, 20), (44, 62, 14)), prop='brush'), Q(((.8, 0, 0), (-.8, 0, 0)), arms=((74, 34, 12), (44, 62, 14)), prop='brush')]),
    ('feed', 's', [Q(((1.4, 0, 0), (-1.4, 0, 0)), arms=((24, 66, 8), (34, 84, 8)), prop='crumbs'), Q(((1.4, 0, 0), (-1.4, 0, 0)), lean=6, arms=((78, 8, 8), (34, 84, 8)), prop=('crumbs', dict(thrown=1)))]),
    ('eat', 'f', [sit(arms=((44, 58, 6), (30, 54, 5)), prop='bread'), sit(arms=((72, 66, 4, -6), (30, 54, 5)), prop='bread')]), ('drink', 's', [Q(arms=((50, 44, 6), (4, 12, 9)), prop='mug'), Q(lean=-3, arms=((80, 52, 4, -4), (4, 12, 9)), prop='mug')]),
    ('lamp', 's', [Q(((1.2, 0, 0), (-1.2, 0, 0)), lean=4, head=(0, -1), arms=((74, 26, 6), (48, 40, 10)), prop=('pole', dict(i=i))) for i in (0, 1)]),
    ('clap', 'f', [Q(arms=(('at', (4.6, 4.4, .8)), ('at', (4.6, 4.4, -.8)))), Q(arms=(('at', (4.2, 4.5, 2.9)), ('at', (4.2, 4.5, -2.9))))]), ('clap', 'b', [Q(arms=(('at', (4.6, 4.4, .8)), ('at', (4.6, 4.4, -.8)))), Q(arms=(('at', (3.6, 4.5, 4.4)), ('at', (3.6, 4.5, -4.4))))]),
    ('cards', 's', [sit(arms=((40, 52, 5), (46, 62, 6)), nod=1, prop='cards'), sit(lean=8, arms=((74, 12, 4), (46, 62, 6)), nod=1, prop=('cards', dict(put=1)))]),
    ('bouquet', 'f', [Q(arms=(('at', (4.4, 4.0, .6)), ('at', (4.2, 3.2, -.7))), prop='flowers')]),
    ('point', 's', [Q(arms=((88, 4, 6), (4, 12, 9)))]),
    ('carry', 'sfbqr', CARRY), ('basket', 'sfbqr', SHOP), ('lantern', 'sfbqr', LANT)]      # (what is done on the way somewhere has all five views)
def _skip(up, y, x, a): return Q(((.3, up, -14 if up else 0), (-.3, up, -14 if up else 0)), y=-up * .9 + (.8 if not up else 0), arms=((a, 24, 46, 52), (a, 24, 46, 52)), prop=('rope', dict(y=y, x=x)))
PLAY = [
    ('kick', 's', [Q(((-3.6, 1.4, -34), (.4, 0, 0)), lean=7, twist=-8, arms=((34, 20, 24), (-30, 20, 24))), Q(((3.4, 1.5, 12), (-.4, 0, 0)), lean=-5, twist=8, arms=((-34, 20, 26), (36, 20, 26))), Q(((4.8, 3.0, 26), (-.4, 0, 0)), lean=-9, twist=10, arms=((-44, 20, 30), (42, 20, 30)))]),
    ('skip', 'f', [_skip(0, 26.5, 0, 24), _skip(0, 14, 5, 20), _skip(3.2, 1.2, 1.5, 8), _skip(0, 14, -5, 20)]),
    ('kite', 's', [Q(((1.6, 0, 0), (-1.6, 0, 0)), lean=-7, arms=((112, 12, 8), (84, 30, 8)), prop='string'), Q(((1.6, 0, 0), (-1.6, 0, 0)), lean=-10, arms=((104, 22, 8), (92, 20, 8)), prop='string')]),
    ('point', 's', [Q(arms=((92, 4, 6), (4, 12, 9)))]), ('clap', 'f', next(L for n, v, L in ACTS if n == 'clap')), ('read', 'f', next(L for n, v, L in ACTS if n == 'read')), ('eat', 'f', next(L for n, v, L in ACTS if n == 'eat'))]


def cells(child): return [(name, v, q) for name, vs, L in (PLAY if child else ACTS) for v in vs for q in L]
def layout(child):
    out = {}; i = 0
    for name, vs, L in (PLAY if child else ACTS):
        for v in vs: out.setdefault(name, {})[v] = [i, len(L)]; i += len(L)
    return out
