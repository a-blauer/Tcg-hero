"""1.28.0: the zones' own people (goblins, goat folk, fish folk, dwarves, trolls, jackals...), modeled in one piece on the two-legged skeleton (art400_walkers.py).

Each is a line of settings: how it is built, what it wears, whose head it has, what it holds. A head is a function drawn in the head's own frame; so is a weapon, along the
line the hand holds it in. `wrist` turns that line against the forearm, so a blade trails as the arm goes back and leads as it comes down.
"""
from art400_walkers import *
from art400_quads import _smooth


# ==================================================================== the body and the clothes
def folk(b):
    m, g, o, p = b.m, b.g, b.o, b.p; G = o.get; st = G('stout', 1.); T = G('tor', 7.5); hw, sw = G('hipw', 2.6), G('shw', 4.2); d = G('deep', 2.7) * st; kind = G('legs', 'boots'); shirt = G('shirt', 'cloth')
    # legs
    for s in (1, -1):
        j = b.j[s]; r = G('lr', 1.75) * st ** .5; an = j['ankle']
        if kind == 'hoof':                                           # a goat's or a bull's: thick above, the ankle high and behind
            hk = an + V(-1.9, 2.6, 0); kn = lerp(j['hip'], hk, .5) + V(2.0, .3, .3 * s); m.limb(g, j['hip'], kn, r * 1.5, r * 1.15, 'fur', k=1.6); m.limb(g, kn, hk, r * 1.1, r * .72, 'fur', k=.8); m.limb(g, hk, an, r * .70, r * .66, 'fur', k=.5); m.cone(g, an + V(.4, -.8, 0), .8, 1.55, 1.25, 'hoof', r=.25)
        elif kind == 'claw': hk = an + V(-1.8, 2.4, 0); kn = lerp(j['hip'], hk, .5) + V(1.8, .3, .3 * s); m.limb(g, j['hip'], kn, r * 1.4, r * 1.1, 'skin', k=1.6); m.limb(g, kn, hk, r * 1.05, r * .72, 'skin', k=.8); m.limb(g, hk, an, r * .72, r * .7, 'skin', k=.5); m.ball(g, an + V(1.2, -.8, 0), (2.3, .9, 1.5), 'skin', k=.6); [m.limb(m.group(), an + V(2.8, -.9, z), an + V(4.0, -1.2, z * 1.3), .45, .2, 'claw') for z in (-.9, 0, .9)]
        elif kind == 'bone': m.ball(g, j['hip'], 1.1, 'skin'); m.limb(g, j['hip'], j['knee'], .75, .7, 'skin', k=.3); m.ball(g, j['knee'], 1.0, 'skin', k=.3); m.limb(g, j['knee'], an, .7, .7, 'skin', k=.3); m.ball(g, an + V(1.0, -.7, 0), (2.1, .8, 1.2), 'skin', k=.4)
        elif kind == 'bare': m.chain(g, [j['hip'], j['knee'], an], [r * 1.1, r, r * .95], 'skin', k=1.2, kin=.6); m.ball(g, an + V(1.0, -.7, 0), (2.5, 1.0, 1.6), 'skin', k=.6)
        else: m.chain(g, [j['hip'], j['knee'], an], [r * 1.1, r, r * .9], 'legs', k=1.2, kin=.6); q = b.g; m.limb(q, lerp(j['knee'], an, .35), an, r * 1.02, r * 1.02, 'boot', k=.4, near=.3); m.ball(q, an + V(1.0, -.6, 0), (2.5, 1.25, 1.65), 'boot', k=.7, near=.3)
    # the trunk
    m.on(b.TF); m.ball(g, (0, .6, 0), (d * .98, 2.2, hw * 1.12 * st), G('hips', 'legs') if kind not in ('hoof',) else 'fur', k=1.0); bel = G('belly', 0.)
    if kind == 'bone' and not G('dress'):
        m.chain(g, [(0, 0, 0), (-.4, T * .5, 0), (0, T, 0)], [.9, .8, .9], 'skin', k=.4)
        for i in range(3): y = T * (.92 - i * .22); w = sw * (.86 - i * .08); [m.chain(g, [(-.4, y, .5 * s), (.8, y - .1, w * s), (2.8, y - .9, w * .5 * s), (3.0, y - 1.1, .3 * s)], [.55, .55, .5, .4], 'skin', k=.2) for s in (1, -1)]
    else: m.ball(g, (.1 + bel * .5, T * .40, 0), (d + bel, T * .46, (hw * 1.05 + (st - 1) * 1.8) + bel * .6), shirt, k=1.8); m.ball(g, (.1, T * .80, 0), (d * 1.02, T * .34, sw * .92), shirt, k=2.2)
    lng = G('skirt', 0.)
    if lng:                                                          # a tunic's or a robe's skirt, in folds
        c = m.group() if G('dress') else g; fl = G('flare', 1.3); mt = G('skirtm', 'robe' if G('dress') else shirt); m.cone(c, (-.1, 1.2 - lng / 2, 0), lng / 2 + .7, 1.0, .74, mat=mt, k=1.0, sx=d + fl + .6, sz=hw * 1.12 * st + fl + .4, r=.3)
        for a in np.linspace(.3, TAU + .3, 8)[:-1]: m.limb(c, (math.cos(a) * d * .8, .6, math.sin(a) * hw), (math.cos(a) * (d + fl + .4), 1.0 - lng, math.sin(a) * (hw * 1.12 * st + fl + .2)), .5, .95, mt, k=.9)
        if G('dress'): m.ball(c, (.1, T * .42, 0), (d + .5 + bel, T * .48, hw * 1.1 * st + .5 + bel * .5), mt, k=1.6); m.ball(c, (.1, T * .80, 0), (d * 1.04 + .4, T * .35, sw * .94 + .3), mt, k=2.0)
        if G('hem'): m.paintbox(c, (0, 1.0 - lng + .4, 0), (12, .8, 12), 'hem')
    if G('belt', True): m.cone(m.group(), (0, 1.3, 0), .62, 1., 1., 'belt', sx=d + .75 + bel * .7 + (.4 if G('dress') else 0), sz=hw * 1.1 * st + .75 + bel * .4 + (.4 if G('dress') else 0), r=.15)
    if G('vest'): v = m.group(); m.ball(v, (.1, T * .40, 0), (d + .5 + bel, T * .47, hw * 1.06 * st + .5 + bel * .5), 'vest'); m.ball(v, (.1, T * .80, 0), (d * 1.04 + .45, T * .35, sw * .93 + .4), 'vest', k=2.0); m.cutbox(v, (4.4 + bel, T * .5, 0), (4.0, 9, 1.3)); m.cutbox(v, (0, -.6, 0), (9, 1.6, 9)); [m.cut(v, (0, T * .84, (sw + 1.0) * s), (2.2, 2.6, 1.6)) for s in (1, -1)]
    if G('sash'): n = 9; q = m.group(); [m.ball(q, (math.sqrt(max(0., 1 - (z / (sw * 1.05)) ** 2)) * (d + .7) + .1, T * (.95 - .85 * i / (n - 1)), z), (.5, .7, .7), 'belt', k=.6) for i, z in enumerate(np.linspace(-sw * .82, hw * 1.0, n))]
    if G('plate'): v = m.group(); m.ball(v, (.1, T * .70, 0), (d * 1.04 + .6, T * .42, sw * .94 + .5), 'plate'); m.cutbox(v, (0, T * .20, 0), (9, T * .14, 9))
    if G('fur_collar'): q = m.group(); [m.ball(q, (math.cos(a) * (d * .8), T * .98, math.sin(a) * sw * .74), (1.5, 1.3, 1.5), 'collar', k=.8) for a in np.linspace(0, TAU, 9)[:-1]]
    m.on(None)
    # arms and hands
    ar = G('ar', 1.35) * st ** .5; sl = G('sleeve', 'cloth'); lon = G('sleeves', .55)
    for s in (1, -1):
        j = b.j[s]; wr = lerp(j['el'], j['wr'], max(0., lon * 2 - 1)) if lon > .5 else lerp(j['sh'], j['el'], lon * 2)
        if kind == 'bone' and not G('dress'): m.ball(g, j['sh'], 1.1, 'skin'); m.limb(g, j['sh'], j['el'], .65, .6, 'skin', k=.3); m.ball(g, j['el'], .85, 'skin', k=.3); m.limb(g, j['el'], j['wr'], .62, .6, 'skin', k=.3)
        else:
            m.chain(g, [j['sh'], j['el'], j['wr']], [ar * 1.12, ar * .98, ar * .88], 'skin', k=1.4, kin=.5)
            if lon > 0: sg = m.group() if G('dress') else g; pts = [j['sh'], wr] if lon <= .5 else [j['sh'], j['el'], wr]; w = G('cuffw', 1.); m.chain(sg, pts, [ar * 1.26] + [ar * 1.22] * (len(pts) - 2) + [ar * 1.18 * w], sl, k=1.4, kin=.5, near=.35)
        if G('pads'): m.ball(m.group(), j['sh'] + V(0, .7, .4 * s), (2.3 * st, 1.6 * st, 2.1 * st), 'plate')
        h = G('hr', 1.35) * st ** .4; m.ball(g, j['wr'] + j['hand'] * h * .75, h, G('hand', 'skin'), k=.5)
        if G('claws'): c = j['wr'] + j['hand'] * h; [m.limb(m.group(), c + V(0, 0, q * .7), c + j['hand'] * 2.2 + V(0, 0, q * 1.0), .4, .15, 'claw') for q in (-1, 0, 1)]
    if 'tail' in o: tail(b, *o['tail'])
    m.on(b.HD); HEADS[G('head', 'goblin')](b, G('hs', 1.)); m.on(b.HD if 'hatat' not in o else Frame(b.HD.p(*o['hatat']), b.HD.R)); 'hat' in o and HATS[o['hat']](b, G('hs', 1.)); m.on(None)
    if 'held' in o: hold(b, *o['held'])
    if 'off' in o: hold(b, *o['off'], side=-1)
    if G('cape'): cape(b, G('cape'))
def tail(b, kind, k=1.):
    m, p = b.m, b.p; sw = p['tail'] * 1.2; A = b.TF.p(-b.o.get('deep', 2.7) * .8, .4, 0); f = lambda *q: A + V(*q)
    if kind == 'fish': P = [A, f(-3.4 * k, -1.0, .4 * sw), f(-6.6 * k, -.2, .9 * sw), f(-8.6 * k, 1.6, 1.3 * sw)]; m.chain(b.g, P, [2.4 * k, 1.8 * k, 1.1 * k, .6], 'skin', k=1.6, kin=1.0); q = m.group(); [m.limb(q, P[-1], P[-1] + V(-2.2 * k, d * 3.0 * k, .2 * sw), 1.0, .3, 'fin') for d in (1, -.8)]
    elif kind == 'croc': P = [A, f(-4.4 * k, -1.8, .5 * sw), f(-8.8 * k, -3.4, 1.0 * sw), f(-13. * k, -3.4, 1.8 * sw)]; m.chain(b.g, P, [2.6 * k, 2.0 * k, 1.3 * k, .4], 'skin', k=1.8, kin=1.2); q = m.group(); [m.limb(q, lerp(P[i], P[i + 1], u) + V(0, 1.2 * k, 0), lerp(P[i], P[i + 1], u) + V(-.8, 2.6 * k, 0), .8, .2, 'crest') for i in range(3) for u in (.2, .7)]
    elif kind == 'brush': P = [A, f(-3.0 * k, -1.2, .5 * sw), f(-6.2 * k, -.6, 1.0 * sw), f(-8.8 * k, 1.4, 1.5 * sw)]; m.chain(b.g, P, [1.1 * k, 2.0 * k, 2.1 * k, .5], 'fur', k=.8, kin=1.4); m.paintlimb(b.g, lerp(P[2], P[3], .4), P[3], 2.4 * k, 1.4, 'tip')
    elif kind == 'whip': P = [A, f(-3.6 * k, -1.6, .5 * sw), f(-7.0 * k, -.2, 1.0 * sw), f(-8.4 * k, 3.0, 1.4 * sw)]; m.chain(b.g, P, [.9, .75, .6, .5], 'skin', k=.6, kin=.6); m.limb(m.group(), P[-1] + V(0, -.4, 0), P[-1] + V(-.6, 2.6, 0), 1.2, .25, 'tip')
    elif kind == 'stub': m.limb(b.g, A, f(-2.6 * k, 1.2, .4 * sw), 1.2 * k, .7, 'fur', k=.8)
    elif kind == 'feather': q = m.group(); [m.limb(q, A, f(-5.6 * k, -1.6 + abs(z) * .2, z * 1.2 + .5 * sw), 1.1, .8, 'fur', k=.6) for z in (-1, 0, 1)]
def cape(b, mat):
    m, p = b.m, b.p; T, L = b.o.get('tor', 7.5), b.o.get('leg', 9.); g = m.group(); sw = b.o.get('shw', 4.2); fl = 1.6 + (2.4 if p['anim'] in ('walk', 'run', 'hit') else 0.); d = b.o.get('deep', 2.7) * b.o.get('stout', 1.); n = 7
    for i in range(n): u = i / (n - 1) * 2 - 1; a = math.radians(u * 76); m.limb(g, b.CF.p(-math.cos(a) * (d * .8), .2 - abs(u) * .5, math.sin(a) * sw * 1.02), b.P + V(-math.cos(a) * (d + 2.0 + fl) , -L * b.o.get('capel', .60) + .4 * math.sin(TAU * p['t'] + i), math.sin(a) * (sw + 1.8)), 1.0, 1.35, mat, k=1.8)


# ==================================================================== heads: the skull at the origin, the face toward +x
HEADS, HATS = {}, {}
def head(f): HEADS[f.__name__[2:]] = f; return f
def hat(f): HATS[f.__name__[2:]] = f; return f
@head
def h_goblin(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; e = o.get('earl', 1.); m.ball(g, (0, 0, 0), (4.7 * k, 4.2 * k, 5.0 * k), 'skin', k=.6); m.ball(g, (1.4 * k, -1.9 * k, 0), (3.4 * k, 2.4 * k, 3.7 * k), 'skin', k=1.4)
    for s in (1, -1): m.limb(g, (-.6 * k, -.2 * k, 4.0 * k * s), (-2.0 * k, 1.3 * k * e, (4.0 + 5.4 * e) * k * s), 1.75 * k, .3, 'skin', k=.9); m.paintlimb(g, (.4 * k, 0, 4.8 * k * s), (-1.0 * k, 1.1 * k * e, (4.0 + 4.2 * e) * k * s), .8 * k, .3, 'inear')
    m.limb(g, (4.2 * k, -.4 * k, 0), (6.2 * k, -1.3 * k, 0), 1.1 * k, .85 * k, 'skin', k=.8); b.eye(4.4 * k, .7 * k, 2.1 * k, o.get('eye', 'angry'), (1, .1, .4)); b.mouth(4.7 * k, -2.5 * k, ('kwkk',) if j < .3 else ('kwkw', 'krrk'))
@head
def h_goat(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, .2, 0), (3.6 * k, 3.6 * k, 3.4 * k), 'skin', k=.6); m.limb(g, (1.6 * k, -.4 * k, 0), (5.4 * k, -2.0 * k, 0), 2.5 * k, 1.75 * k, 'skin', k=1.2); m.limb(g, (1.4 * k, -2.4 * k, 0), (4.6 * k, -3.2 * k - j * 1.6 * k, 0), 1.5 * k, 1.0 * k, 'skin', k=.8); m.ball(m.group(), (6.9 * k, -1.7 * k, 0), (.7 * k, .7 * k, 1.1 * k), 'nose')
    for s in (1, -1): m.limb(g, (-.6 * k, .6 * k, 3.0 * k * s), (-1.8 * k, -.8 * k, 6.4 * k * s), 1.15 * k, .4, 'skin', k=.6)
    if o.get('beard', True): m.chain(m.group(), [(3.0 * k, -3.6 * k, 0), (2.6 * k, -6.4 * k, 0)], [1.3 * k, .35], 'beard')
    for s in (1, -1): q = m.group(); m.chain(q, [(-.2 * k, 2.8 * k, 1.5 * k * s), (-1.8 * k, 6.0 * k, 3.0 * k * s), (-5.0 * k, 6.4 * k, 4.6 * k * s), (-6.4 * k, 3.8 * k, 5.6 * k * s), (-5.0 * k, 1.8 * k, 6.2 * k * s)], [1.5 * k, 1.35 * k, 1.1 * k, .8 * k, .3], 'horn', kin=.5); [m.shade(q, V(-.8 * k, 4.2 * k, 2.2 * k * s) + V(-1.6 * k, 1.0 * k, .8 * k * s) * i, (.34, 2, 2), -1, R=rot(50 + 26 * i)) for i in range(3)]
    b.eye(3.0 * k, .9 * k, 2.1 * k, o.get('eye', 'angry'), (.9, .15, .55))
@head
def h_fish(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (.2, 0, 0), (4.6 * k, 4.0 * k, 3.9 * k), 'skin', k=.6); m.limb(g, (1.6 * k, -.6 * k, 0), (4.8 * k, -1.4 * k, 0), 3.0 * k, 2.1 * k, 'skin', k=1.2); m.limb(g, (1.0 * k, -2.6 * k, 0), (4.4 * k, -3.0 * k - j * 1.6 * k, 0), 1.7 * k, 1.3 * k, 'under', k=1.0); q = m.group(); [m.limb(q, (-1.0 * k - i * 1.1 * k, 3.0 * k - i * .5 * k, 0), (-2.2 * k - i * 1.8 * k, 6.4 * k - i * 1.0 * k, 0), 1.0 * k, .3, 'fin', k=.6) for i in range(3)]
    for s in (1, -1): m.limb(m.group(), (-1.2 * k, -.4 * k, 3.4 * k * s), (-4.2 * k, .6 * k, 5.8 * k * s), 1.5 * k, .4, 'fin')
    b.eye(3.2 * k, 1.5 * k, 2.9 * k, o.get('eye', 'dot'), (.6, .2, .8)); b.mouth(6.4 * k, -2.0 * k, ('kkk',) if j < .3 else ('wkw', 'krk'))
@head
def h_shark(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, .2, 0), (4.4 * k, 3.9 * k, 4.0 * k), 'skin', k=.6); m.limb(g, (1.6 * k, .6 * k, 0), (7.6 * k, .2 * k, 0), 3.0 * k, 1.0 * k, 'skin', k=1.4); m.limb(g, (1.0 * k, -2.0 * k, 0), (4.8 * k, -2.8 * k - j * 1.8 * k, 0), 2.1 * k, 1.4 * k, 'under', k=1.2); m.cut(g, (4.6 * k, -1.3 * k - j * .7 * k, 0), (3.2 * k, .45 + .8 * j, 2.6 * k), 'maw'); [m.limb(m.group(), (x * k, -.6 * k, z * k * s), (x * k + .1, -1.9 * k, z * k * s), .5, .15, 'fang') for x, z in ((3.0, 2.0), (4.4, 1.7), (5.7, 1.2)) for s in (1, -1)]; b.eye(3.6 * k, 1.8 * k, 2.6 * k, o.get('eye', 'angry'), (.7, .2, .7)); [m.shade(g, (-1.4 * k - i * 1.0 * k, -.8 * k, 3.6 * k * s), (.3, 1.5 * k, 1.2), -2) for i in range(2) for s in (1, -1)]
@head
def h_jackal(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; e = o.get('earl', 1.); m.ball(g, (0, .2, 0), (3.7 * k, 3.5 * k, 3.5 * k), 'skin', k=.6); m.limb(g, (1.8 * k, -.4 * k, 0), (7.0 * k, -1.7 * k, 0), 2.2 * k, 1.05 * k, 'skin', k=1.2); m.limb(g, (1.4 * k, -2.0 * k, 0), (5.8 * k, -2.8 * k - j * 2.0 * k, 0), 1.3 * k, .8 * k, 'under', k=.8); m.ball(m.group(), (8.0 * k, -1.3 * k, 0), (.75 * k, .7 * k, .8 * k), 'nose')
    if j > .3: m.cut(g, (5.0 * k, -2.0 * k - j * .7 * k, 0), (2.6 * k, .3 + .5 * j, 1.8 * k), 'maw')
    for s in (1, -1): A, B = V(-.8 * k, 2.4 * k, 1.9 * k * s), V(-1.4 * k, (2.6 + 5.4 * e) * k, 3.0 * k * s); m.limb(g, A, lerp(A, B, .45), 1.6 * k, 1.5 * k, 'skin', k=.7); m.limb(g, lerp(A, B, .45), B, 1.5 * k, .3, 'skin', k=.4); m.paintlimb(g, A + V(1.2 * k, .8 * k, 0), lerp(A, B, .8) + V(.8 * k, 0, 0), .85 * k, .35, 'inear')
    if o.get('mask'): m.paint(g, (3.6 * k, 1.0 * k, 0), (2.4 * k, 1.0 * k, 4 * k), 'mask', only='skin')
    b.eye(2.9 * k, 1.0 * k, 2.2 * k, o.get('eye', 'angry'), (.8, .15, .6))
@head
def h_dwarf(b, k):
    m, g, o = b.m, b.g, b.o; m.ball(g, (0, 0, 0), (4.5 * k, 4.2 * k, 4.6 * k), 'skin', k=.6); m.ball(g, (4.4 * k, -.6 * k, 0), (1.5 * k, 1.3 * k, 1.35 * k), 'skin', k=.5); q = m.group(); m.ball(q, (1.6 * k, -3.0 * k, 0), (3.4 * k, 3.2 * k, 4.2 * k), 'beard'); m.chain(q, [(2.6 * k, -4.6 * k, 0), (3.0 * k, -8.2 * k, 0)], [3.0 * k, 1.0], 'beard', k=1.6)
    for s in (1, -1): m.chain(q, [(.4 * k, .4 * k, 4.2 * k * s), (1.4 * k, -2.0 * k, 4.0 * k * s)], [1.1 * k, 1.8 * k], 'beard', k=1.0); m.limb(q, (4.3 * k, -1.8 * k, .5 * k * s), (3.0 * k, -2.8 * k, 3.2 * k * s), 1.1 * k, .5, 'beard', k=.4); [m.shade(q, (2.8 * k, -5.0 * k, 1.4 * k * s), (3, 3.2 * k, .34), -1)]
    b.eye(4.1 * k, .9 * k, 1.9 * k, o.get('eye', 'mad'), (1, .1, .4))
@head
def h_troll(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, 0, 0), (4.4 * k, 4.0 * k, 4.6 * k), 'skin', k=.8); m.ball(g, (1.8 * k, -2.0 * k, 0), (3.6 * k, 2.6 * k, 4.0 * k), 'skin', k=1.4); m.limb(m.group(), (3.8 * k, .2 * k, 0), (6.6 * k, -1.0 * k, 0), 1.5 * k, 1.6 * k, 'snout'); [m.limb(g, (-.8 * k, -.2 * k, 4.0 * k * s), (-2.0 * k, .8 * k, 6.8 * k * s), 1.3 * k, .4, 'skin', k=.6) for s in (1, -1)]; [m.limb(m.group(), (4.4 * k, -3.0 * k, 1.9 * k * s), (5.0 * k, -.6 * k, 2.4 * k * s), .75 * k, .25, 'tusk') for s in (1, -1)]
    if o.get('mane', True): q = m.group(); rng = np.random.RandomState(3); [m.limb(q, (math.cos(a) * 2.0 * k - 1.2 * k, 2.4 * k, math.sin(a) * 2.6 * k), (math.cos(a) * 3.4 * k - 3.2 * k, (5.6 + rng.rand() * 1.8) * k, math.sin(a) * 4.8 * k), 1.35 * k, .3, 'mane', k=.6) for a in np.linspace(.3, TAU, 10)[:-1]]
    b.eye(4.1 * k, 1.1 * k, 2.1 * k, o.get('eye', 'angry'), (1, .1, .4)); b.mouth(5.2 * k, -3.2 * k, ('kkkk',) if j < .3 else ('kkkk', 'krrk'))
@head
def h_croc(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, .2, 0), (3.8 * k, 3.4 * k, 3.7 * k), 'skin', k=.6); m.limb(g, (1.6 * k, -.4 * k, 0), (9.0 * k, -.9 * k + j * .8 * k, 0), 2.4 * k, 1.5 * k, 'skin', k=1.2); m.ball(g, (9.2 * k, .1 * k + j * .8 * k, 0), (1.3 * k, .9 * k, 1.5 * k), 'skin', k=.6); m.limb(g, (1.2 * k, -2.2 * k, 0), (8.0 * k, -2.7 * k - j * 2.2 * k, 0), 1.5 * k, 1.0 * k, 'under', k=.8); [m.limb(m.group(), (x * k, -1.5 * k, z * k * s), (x * k, -2.8 * k, z * k * s), .45, .15, 'fang') for x, z in ((4.4, 1.7), (6.2, 1.4), (8.0, 1.3)) for s in (1, -1)]; [m.ball(g, (1.6 * k, 2.4 * k, 1.8 * k * s), (1.4 * k, 1.3 * k, 1.1 * k), 'skin', k=.6) for s in (1, -1)]; q = m.group(); [m.limb(q, (-.4 * k - i * 1.3 * k, 3.0 * k - i * .8 * k, 0), (-1.2 * k - i * 1.9 * k, 6.0 * k - i * 1.2 * k, 0), 1.0 * k, .25, 'crest', k=.4) for i in range(3)]; b.eye(2.4 * k, 2.6 * k, 2.3 * k, o.get('eye', 'angry'), (.7, .3, .7))
@head
def h_toad(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, -.4, 0), (4.5 * k, 3.5 * k, 5.0 * k), 'skin', k=.8); m.ball(g, (1.4 * k, -2.2 * k, 0), (3.7 * k, 1.9 * k, 4.4 * k), 'under', k=.8)
    for s in (1, -1): m.ball(g, (1.8 * k, 2.6 * k, 2.6 * k * s), (1.8 * k, 1.6 * k, 1.5 * k), 'skin', k=.6); m.ball(m.group(), (2.5 * k, 2.8 * k, 2.8 * k * s), 1.3 * k, 'iris'); (m.paint(None, (3.6 * k, 2.9 * k, 3.0 * k * s), .58 * k, 'ink', only='iris') if o.get('big') else m.mark((3.7 * k, 2.9 * k, 3.0 * k * s), ['kk'], (.8, .1, .5 * s), key={'k': ('ink', 0)}, sees=.0))
    b.mouth(4.8 * k, -1.3 * k, ('kkkkk',) if j < .3 else ('kkkkk', 'krrrk'))
@head
def h_crow(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, .2, 0), (4.0 * k, 3.9 * k, 3.9 * k), 'fur', k=.6); q = m.group(); m.chain(q, [(3.0 * k, -.2 * k, 0), (6.6 * k, -.6 * k, 0), (9.4 * k, -2.6 * k, 0)], [1.7 * k, 1.35 * k, .35], 'beak', kin=.5); m.limb(q, (2.8 * k, -1.6 * k, 0), (7.2 * k, -2.6 * k - j * 2.0 * k, 0), 1.1 * k, .4, 'beak'); [m.limb(g, (-.4 * k - i * 1.2 * k, 3.4 * k - i * .5 * k, 0), (-2.0 * k - i * 1.7 * k, 6.6 * k - i * 1.2 * k, 0), 1.1 * k, .25, 'fur', k=.5) for i in range(3)]; b.eye(2.9 * k, 1.1 * k, 2.4 * k, o.get('eye', 'glow'), (.7, .15, .7))
@head
def h_devil(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, 0, 0), (4.4 * k, 4.0 * k, 4.4 * k), 'skin', k=.6); m.limb(g, (1.6 * k, -1.8 * k, 0), (3.6 * k, -2.6 * k, 0), 2.8 * k, 1.9 * k, 'skin', k=1.2); [m.limb(g, (-.8 * k, .4 * k, 3.8 * k * s), (-2.2 * k, 2.2 * k, 7.2 * k * s), 1.4 * k, .25, 'skin', k=.8) for s in (1, -1)]; [m.chain(m.group(), [(.6 * k, 3.0 * k, 1.8 * k * s), (1.4 * k, 6.0 * k, 3.2 * k * s), (.2 * k, 8.8 * k, 3.4 * k * s)], [1.25 * k, 1.0 * k, .25], 'horn', kin=.5) for s in (1, -1)]; b.eye(4.0 * k, .6 * k, 2.0 * k, o.get('eye', 'glow'), (1, .1, .4)); b.mouth(5.2 * k, -2.4 * k, ('kwwk',) if j < .3 else ('kwwk', 'krrk'))
@head
def h_bull(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, 0, 0), (4.3 * k, 4.2 * k, 4.2 * k), 'fur', k=.8); m.limb(g, (1.6 * k, -.8 * k, 0), (5.0 * k, -2.2 * k, 0), 3.0 * k, 2.4 * k, 'fur', k=1.4); m.ball(m.group(), (6.4 * k, -2.2 * k, 0), (1.5 * k, 1.7 * k, 2.2 * k), 'snout'); [m.limb(g, (-.8 * k, .4 * k, 3.6 * k * s), (-1.8 * k, -.6 * k, 6.6 * k * s), 1.3 * k, .5, 'fur', k=.6) for s in (1, -1)]; [m.chain(m.group(), [(.2 * k, 2.4 * k, 3.0 * k * s), (.6 * k, 2.8 * k, 6.6 * k * s), (1.6 * k, 5.4 * k, 8.6 * k * s), (2.2 * k, 8.2 * k, 8.2 * k * s)], [1.6 * k, 1.5 * k, 1.05 * k, .3], 'horn', kin=.5) for s in (1, -1)]; b.eye(3.6 * k, .8 * k, 2.5 * k, o.get('eye', 'angry'), (.9, .15, .5)); m.ring(m.group(), (7.6 * k, -3.0 * k, 0), 1.1, 1.1, .4, 'ring', R=rot(90))
@head
def h_kobold(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, .2, 0), (4.0 * k, 3.6 * k, 3.9 * k), 'skin', k=.6); m.limb(g, (1.8 * k, -.6 * k, 0), (5.6 * k, -1.4 * k, 0), 2.4 * k, 1.6 * k, 'skin', k=1.2); m.limb(g, (1.4 * k, -2.2 * k, 0), (4.8 * k, -2.8 * k - j * 1.6 * k, 0), 1.4 * k, .9 * k, 'under', k=.8); [m.limb(m.group(), (-.4 * k - abs(z) * .5 * k, 2.4 * k, z * 1.3 * k), (-1.8 * k - abs(z) * .8 * k, (8.0 - abs(z) * 1.1) * k, z * 2.3 * k), 1.35 * k, .3, 'crest') for z in (-2, -1, 0, 1, 2)]; b.eye(2.9 * k, 1.1 * k, 2.5 * k, o.get('eye', 'big'), (.7, .15, .7), mat='iris')
@head
def h_skull(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, .6 * k, 0), (4.2 * k, 3.8 * k, 4.0 * k), 'skin', k=.4); m.ball(g, (2.0 * k, -1.8 * k, 0), (2.4 * k, 1.7 * k, 2.6 * k), 'skin', k=.8); m.ball(g, (1.8 * k, -3.4 * k - j * 1.4 * k, 0), (2.2 * k, .9 * k, 2.3 * k), 'skin', k=.2); [m.paint(None, (3.4 * k, .4 * k, 1.75 * k * s), (1.6 * k, 1.25 * k, 1.15 * k), 'dark', only='skin') for s in (1, -1)]; m.mark((4.2 * k, -1.0 * k, 0), ['k'], (1, 0, 0), key={'k': ('ink', 0)}, sees=.3); b.mouth(4.2 * k, -2.5 * k, ('kwkwk',)); b.eye(3.6 * k, .4 * k, 1.8 * k, 'spark', (1, 0, .4))
@head
def h_cap(b, k):
    """A mushroom's: the face is under the brim."""
    m, g, o = b.m, b.g, b.o; m.ball(g, (0, -.4 * k, 0), (3.6 * k, 3.8 * k, 3.8 * k), 'skin', k=.8); q = m.group(); cap(m, q, (-.4 * k, .6 * k, 0), o.get('capr', 6.8) * k, o.get('caph', 4.6) * k, 'cap', 'spot', point=o.get('point', 0.) * k, R=rot(5)); b.eye(3.4 * k, -.9 * k, 1.8 * k, o.get('eye', 'mad'), (1, 0, .4))
    if o.get('beard'): r = m.group(); m.ball(r, (1.4 * k, -3.0 * k, 0), (2.6 * k, 2.2 * k, 3.2 * k), 'beard'); m.limb(r, (2.0 * k, -4.0 * k, 0), (2.4 * k, -6.8 * k, 0), 2.1 * k, .6, 'beard', k=1.0)
@head
def h_hood(b, k):
    """Nobody can be seen in it but two eyes."""
    m, g, o = b.m, b.g, b.o; m.ball(m.group(), (0, 0, 0), (3.6 * k, 3.6 * k, 3.6 * k), 'dark'); q = m.group(); m.ball(q, (-.6 * k, .4 * k, 0), (4.8 * k, 4.7 * k, 4.7 * k), 'robe'); m.cut(q, (3.9 * k, -.6 * k, 0), (2.8 * k, 3.4 * k, 3.1 * k)); m.limb(q, (-1.6 * k, 3.6 * k, 0), (-4.6 * k, 4.8 * k, 0), 2.0 * k, .5, 'robe', k=1.2); m.chain(q, [(0, -4.0 * k, 2.4 * k), (.4 * k, -4.6 * k, 0), (0, -4.0 * k, -2.4 * k)], [1.6 * k, 1.5 * k, 1.6 * k], 'robe', k=1.0); b.eye(3.2 * k, .1 * k, 1.6 * k, 'glow', (1, 0, .35))
@head
def h_ape(b, k):
    m, g, o = b.m, b.g, b.o; j = b.p['jaw']; m.ball(g, (0, .4 * k, 0), (4.2 * k, 4.1 * k, 4.3 * k), 'fur', k=1.2); m.ball(g, (2.2 * k, -.8 * k, 0), (2.8 * k, 3.2 * k, 3.3 * k), 'skin', k=.6); m.limb(g, (2.6 * k, -2.0 * k, 0), (4.0 * k, -2.5 * k - j * 1.0 * k, 0), 2.3 * k, 1.9 * k, 'skin', k=.8); [m.chain(m.group(), [(-.4 * k, 3.4 * k, 2.6 * k * s), (.2 * k, 6.0 * k, 4.2 * k * s), (1.2 * k, 8.0 * k, 3.6 * k * s)], [1.35 * k, 1.0 * k, .3], 'horn', kin=.5) for s in (1, -1)]; b.eye(4.4 * k, .6 * k, 1.7 * k, o.get('eye', 'glow'), (1, .1, .35)); b.mouth(5.8 * k, -2.2 * k, ('kwkw',) if j < .3 else ('kwkw', 'krrk', 'wkwk')); [m.limb(g, (-.4 * k, -1.6 * k, 3.4 * k * s), (.6 * k, -4.6 * k, 4.0 * k * s), 1.7 * k, .4, 'fur', k=.8) for s in (1, -1)]

# hats
@hat
def t_hood(b, k): m = b.m; q = m.group(); m.ball(q, (-.5 * k, .5 * k, 0), (5.2 * k, 4.6 * k, 5.4 * k), 'hat'); m.cutbox(q, (4.4 * k, -2.6 * k, 0), (4.6 * k, 4.6 * k, 9 * k), R=rot(-14)); m.cutbox(q, (0, -7.0 * k, 0), (12, 4.6 * k, 12)); m.limb(q, (-3.0 * k, 3.0 * k, 0), (-6.8 * k, 1.2 * k, .8), 2.2 * k, .6, 'hat', k=1.4)
@hat
def t_cap(b, k): m = b.m; q = m.group(); m.ball(q, (-.3 * k, 1.4 * k, 0), (5.1 * k, 3.9 * k, 5.3 * k), 'hat'); m.cutbox(q, (0, -2.6 * k, 0), (12, 4.0 * k, 12), R=rot(-6)); m.cone(q, (2.4 * k, 1.5 * k, 0), .5, 1., 1., 'hat', sx=4.6 * k, sz=4.4 * k, R=rot(-6), r=.3); 'feather' in b.o and m.limb(m.group(), (-1.4 * k, 3.2 * k, 4.2 * k), (-5.4 * k, 7.6 * k, 5.2 * k), .9, .3, 'feather')
@hat
def t_helm(b, k): m = b.m; q = m.group(); m.ball(q, (-.2 * k, 1.0 * k, 0), (5.1 * k, 4.6 * k, 5.3 * k), 'helm'); m.cutbox(q, (0, -3.6 * k, 0), (12, 4.2 * k, 12), R=rot(-4)); m.cone(m.group(), (-.2 * k, .9 * k, 0), .55 * k, 1., 1., 'trim', sx=5.3 * k, sz=5.5 * k, R=rot(-4), r=.15); m.limb(m.group(), (4.7 * k, 1.0 * k, 0), (5.0 * k, -1.4 * k, 0), .6, .5, 'trim') if b.o.get('nasal') else None; b.o.get('horned') and [m.chain(m.group(), [(-.2 * k, 2.6 * k, 4.4 * k * s), (-.2 * k, 4.4 * k, 7.0 * k * s), (.6 * k, 7.6 * k, 7.4 * k * s)], [1.4 * k, 1.15 * k, .3], 'horn', kin=.5) for s in (1, -1)]; b.o.get('crest_') and m.ball(m.group(), (-.4 * k, 5.6 * k, 0), (1.6 * k, 1.6 * k, 1.6 * k), 'hat')
@hat
def t_crown(b, k): m = b.m; q = m.group(); m.cone(q, (-.4 * k, 3.6 * k, 0), 1.0 * k, .96, 1.06, 'crown', sx=4.0 * k, sz=4.0 * k, R=rot(6), r=.2); [m.limb(q, (-.4 * k + math.cos(a) * 3.9 * k, 4.2 * k, math.sin(a) * 3.9 * k), (-.4 * k + math.cos(a) * 4.5 * k, 7.4 * k, math.sin(a) * 4.5 * k), .95 * k, .25, 'crown') for a in np.linspace(0, TAU, 8)[:-1]]
@hat
def t_witch(b, k): m = b.m; q = m.group(); m.cone(q, (-.2 * k, 2.4 * k, 0), .4, 1., 1., 'hat', sx=6.8 * k, sz=6.8 * k, R=rot(6), r=.35); m.chain(q, [(-.3 * k, 2.8 * k, 0), (-1.2 * k, 7.0 * k, 0), (-4.4 * k, 10.4 * k, 0)], [3.5 * k, 2.0 * k, .5], 'hat', k=.8, kin=1.0); m.cone(m.group(), (-.5 * k, 3.6 * k, 0), .55, 1., .92, 'band', sx=3.7 * k, sz=3.7 * k, R=rot(8), r=.1)
@hat
def t_tricorn(b, k): m = b.m; q = m.group(); m.ball(q, (-.4 * k, 2.6 * k, 0), (4.4 * k, 2.8 * k, 4.4 * k), 'hat'); [m.limb(q, (math.cos(a) * 1.5 * k - .4 * k, 2.6 * k, math.sin(a) * 1.5 * k), (math.cos(a) * 6.8 * k - .4 * k, 4.0 * k, math.sin(a) * 6.8 * k), 2.4 * k, 1.2 * k, 'hat', k=1.6) for a in (0, TAU / 3, -TAU / 3)]; [m.limb(m.group(), (math.cos(a) * 6.9 * k - .4 * k, 4.3 * k, math.sin(a) * 6.9 * k), (math.cos(a + TAU / 3) * 6.9 * k - .4 * k, 4.3 * k, math.sin(a + TAU / 3) * 6.9 * k), .4, .4, 'band') for a in ()]; m.cone(m.group(), (-.4 * k, 2.4 * k, 0), .4, 1, 1, 'band', sx=4.5 * k, sz=4.5 * k, r=.1)
@hat
def t_bandana(b, k): m = b.m; q = m.group(); m.ball(q, (-.3 * k, .9 * k, 0), (4.9 * k, 4.2 * k, 4.5 * k), 'hat'); m.cutbox(q, (0, -3.0 * k, 0), (12, 4.2 * k, 12), R=rot(-10)); [m.limb(q, (-4.0 * k, .6 * k, .4), (-7.2 * k, -1.4 * k + i * 1.2, .8 + i * .8), 1.0 * k, .5, 'hat', k=.6) for i in (0, 1)]
@hat
def t_straw(b, k): m = b.m; q = m.group(); m.cone(q, (-.2 * k, 2.4 * k, 0), .4, 1., .96, 'hat', sx=7.2 * k, sz=7.2 * k, R=rot(4), r=.35); m.ball(q, (-.3 * k, 3.4 * k, 0), (3.7 * k, 2.9 * k, 3.7 * k), 'hat', k=.6); m.cone(m.group(), (-.3 * k, 3.5 * k, 0), .5, 1., .97, 'band', sx=3.9 * k, sz=3.9 * k, R=rot(4), r=.1)
@hat
def t_miner(b, k): m = b.m; q = m.group(); m.ball(q, (-.2 * k, 1.8 * k, 0), (4.9 * k, 3.7 * k, 4.9 * k), 'helm'); m.cutbox(q, (0, -2.0 * k, 0), (12, 3.8 * k, 12)); m.cone(q, (.2 * k, 1.9 * k, 0), .4, 1, 1, 'helm', sx=5.8 * k, sz=5.5 * k, r=.25); m.ball(m.group(), (4.4 * k, 3.4 * k, 0), (.9 * k, 1.2 * k, 1.2 * k), 'lamp')
@hat
def t_furhood(b, k): m = b.m; q = m.group(); m.ball(q, (-.9 * k, .4 * k, 0), (5.1 * k, 5.0 * k, 5.3 * k), 'hat'); m.cut(q, (4.2 * k, -.3 * k, 0), (2.9 * k, 3.4 * k, 3.5 * k)); r = m.group(); [m.ball(r, (2.2 * k, -.1 * k + math.cos(a) * 4.0 * k, math.sin(a) * 4.0 * k), 1.35 * k, 'collar', k=.7) for a in np.linspace(0, TAU, 13)[:-1]]
@hat
def t_nemes(b, k): m = b.m; q = m.group(); m.ball(q, (-.6 * k, .6 * k, 0), (4.5 * k, 4.3 * k, 4.5 * k), 'hat'); m.cutbox(q, (4.6 * k, -2.0 * k, 0), (4.0 * k, 4.4 * k, 9 * k)); [m.chain(q, [(-.4 * k, .2 * k, 4.0 * k * s), (.6 * k, -3.6 * k, 4.6 * k * s), (1.4 * k, -6.6 * k, 3.4 * k * s)], [1.6 * k, 1.9 * k, 1.5 * k], 'hat', k=1.0) for s in (1, -1)]; [m.shade(q, (0, y * k, 0), (9, .4, 9), -1) for y in (-5.4, -3.6, -1.8, 0, 1.8, 3.4)]


# ==================================================================== what they hold
WR = {'idle': 78., 'walk': 78., 'run': 60., 'eat': 78., 'hurt': 50.}
SCYTHE = {'back': 96., 'hurt': 128., 'tired': 140., 'gather': 118.}     # how a scythe stands to the forearm when it is not carried upright
def held_line(b, s, thrust=False, up=False, wrs=None):
    """Where the hand is, and which way what it holds points."""
    p = b.p; j = b.j[s]; h = j['wr'] + j['hand'] * b.o.get('hr', 1.35) * .8; f = j['hand']; a = p['anim']; i = p.get('i', 0)
    if up and wrs: return h, unit(V(.16, 1., .30 * s))                # (a scythe leans out and ahead, clear of the face)
    if up: d = unit(V(.10, 1., .06 * s)) if a not in ('back', 'hit') else unit(V(-.25 if a == 'back' else .55, 1., 0)); d = unit(V(p['up'], 1., .06 * s)) if 'up' in p else d; return h, d
    if thrust: d = unit(V(1., {'back': .12, 'hit': -.10, 'idle': .55, 'hurt': .4}.get(a, .42), .04 * s)); return h, d
    w = {'back': 96., 'hit': [84., 40., 22., 46.][min(3, i)]}.get(a, (wrs or WR).get(a, 154. if wrs else 78.)); w = p.get('wr', w); f2 = unit(V(f[0], f[1], f[2] * .4)); w = math.radians(w); d = unit(V(f2[0] * math.cos(w) - f2[1] * math.sin(w), f2[0] * math.sin(w) + f2[1] * math.cos(w), f2[2] + .10 * s)); return h, d
def hold(b, kind, k=1., side=1, mat=None):
    m = b.m; th = kind in ('spear', 'harpoon', 'trident'); up = kind in ('staff', 'lantern', 'torch', 'crook', 'sceptre', 'banner') or (kind == 'scythe' and b.p['anim'] in ('idle', 'walk', 'run', 'eat') and 'wr' not in b.p); h, d = held_line(b, side, th, up, SCYTHE if kind == 'scythe' else None)
    w = unit(np.cross(V(0, 0, 1), d)); q = m.group(); P = lambda a, c=0., z=0.: h + d * a * k + w * c * k + V(0, 0, z * k); B = mat or 'blade'
    # 2.0.0: w is the upper side of what is held out ahead, and the back of what is held up. An edge belongs on the other one: down, or ahead, the way the blow goes ("the pumpkin creature with the scythe is
    # holding the scythe backwards again": so did everybody with an axe or a cleaver). E is that side, turned out a little, so that a blade can be told from a stick from the front too.
    tw = math.radians({'scythe': 32., 'sickle': 24., 'axe': 26., 'greataxe': 20., 'cleaver': 12.}.get(kind, 0.)); E = -w * math.cos(tw) + V(0, 0, side) * math.sin(tw); E = unit(E - d * float(np.dot(E, d))); PE = lambda a, c=0.: h + d * a * k + E * c * k
    grip = lambda n=1.4: m.limb(m.group(), P(-n), P(n * .6), .6, .6, 'wood')
    if kind == 'sword': grip(); m.limb(m.group(), P(1.2, -1.9), P(1.2, 1.9), .6, .6, 'trim'); m.limb(q, P(1.8), P(10.5), 1.0, .3, B); m.limb(q, P(1.8, .5), P(9.6, .3), .7, .3, B)
    elif kind == 'saber': grip(); m.limb(m.group(), P(1.1, -1.6), P(1.1, 1.6), .55, .55, 'trim'); m.chain(q, [P(1.6), P(5.2, -.5), P(8.8, -.1), P(11.4, 1.6)], [.95, 1.25, 1.05, .25], B, kin=.6)
    elif kind == 'cleaver': grip(); m.box(q, PE(5.2, .5), (1., 1., 1.), B); q2 = m.group(); [m.limb(q2, PE(2.2, c), PE(9.4, c * 1.15), .85, .85, B, k=.8) for c in (-.8, .5, 1.8)]
    elif kind == 'dagger': grip(1.1); m.limb(q, P(1.0), P(6.4), .85, .25, B)
    elif kind == 'club': m.chain(q, [P(-1.6), P(3.0), P(8.6)], [.75, 1.1, 2.1], 'wood', kin=.8); [m.ball(m.group(), P(7.2 + i * .8, c, z), .6, 'nail') for i, (c, z) in enumerate(((-1.7, 0), (1.7, .4), (0, 1.8)))]
    elif kind == 'spear': m.limb(q, P(-7.5), P(10.0), .6, .6, 'wood'); r = m.group(); m.limb(r, P(9.4), P(11.0), .6, 1.3, B); m.limb(r, P(11.0), P(14.4), 1.3, .2, B, k=.3)
    elif kind == 'harpoon': m.limb(q, P(-8.0), P(10.0), .6, .6, 'wood'); r = m.group(); m.limb(r, P(9.6), P(14.8), .8, .2, B); [m.limb(r, P(12.6), P(10.4, c), .6, .25, B) for c in (-1.8, 1.8)]
    elif kind == 'trident': m.limb(q, P(-8.0), P(9.6), .65, .65, 'wood'); r = m.group(); m.limb(r, P(9.6, -2.4), P(9.6, 2.4), .6, .6, B); [m.limb(r, P(9.6, c), P(14.0, c * 1.1), .65, .2, B) for c in (-2.4, 0, 2.4)]
    elif kind in ('axe', 'greataxe') and b.o.get('big'):             # seen close, a blade is a blade: it swells to its edge
        two = kind == 'greataxe'; n = 9.0 if two else 7.6; m.limb(q, P(-5.0 if two else -3.0), P(n + 2.6), .8, .75, 'wood'); r = m.group(); R_ = np.stack([d, E, np.cross(d, E)], 1); z = 1.15 if two else 1.
        for c in ((1, -1) if two else (1,)): m.ball(r, PE(n, 2.9 * c * z), (3.9 * k * z, 2.9 * k * z, .80 * k), B, R=R_); [m.cut(r, PE(n + e * 4.0 * z, 1.5 * c * z), (2.5 * k * z, 2.2 * k * z, 2.0 * k), R=R_) for e in (1, -1)]; m.shade(r, PE(n, 5.0 * c * z), (4.4 * k, 1.0 * k, 2.0 * k), 1, R=R_)
        m.limb(m.group(), P(n - 1.5), P(n + 1.5), 1.15, 1.15, 'trim')
    elif kind == 'axe': m.limb(q, P(-3.0), P(9.6), .7, .7, 'wood'); r = m.group(); [m.limb(r, PE(7.6, .6), PE(7.6 + a * 2.7, 4.2), 1.1, .9, B, k=1.0) for a in (-1, 0, 1)]
    elif kind == 'greataxe': m.limb(q, P(-5.0), P(11.5), .8, .8, 'wood'); r = m.group(); [m.limb(r, PE(9.0, .6 * c), PE(9.0 + a * 3.2, 5.0 * c), 1.2, 1.0, B, k=1.0) for a in (-1, 0, 1) for c in (1, -1)]
    elif kind == 'pick': m.limb(q, P(-3.0), P(8.4), .7, .7, 'wood'); r = m.group(); m.chain(r, [P(5.2, 5.4), P(7.8, 2.8), P(8.4, 0), P(7.8, -2.8), P(5.6, -5.0)], [.25, .9, 1.1, .9, .25], B, kin=.4)
    elif kind == 'scythe':                                          # carried, it stands on its foot beside you, the blade over your head and ahead
        top = 21.0 if up else 16.5; m.limb(q, h - d * ((h[1] - .4) / d[1]) if up else P(-12.5), P(top), .7, .7, 'wood'); r = m.group(); m.chain(r, [PE(top - .2, .2), PE(top + .6, 3.6), PE(top - 1.0, 7.4), PE(top - 4.4, 9.8)], [1.0, 1.15, .9, .2], B, kin=.6)
    elif kind == 'hammer': m.limb(q, P(-4.0), P(9.0), .8, .8, 'wood'); r = m.group(); R_ = np.stack([d, w, np.cross(d, w)], 1); m.box(r, P(9.4), (1.9 * k, 3.4 * k, 1.9 * k), B, R=R_, r=.35); [m.paint(r, P(9.4, c), (2.6 * k, .55 * k, 2.6 * k), 'trim', R=R_) for c in (-2.2, 2.2)]; b.o.get('hot') and m.paint(r, P(9.4, -3.4), (2.4 * k, 1.5 * k, 2.4 * k), 'glow', R=R_)
    elif kind == 'mace': m.limb(q, P(-2.4), P(6.4), .7, .7, 'wood'); r = m.group(); m.ball(r, P(8.4), 2.0 * k, B); [m.limb(r, P(8.4), h + d * 8.4 * k + unit(V(e)) * 3.3 * k, .8 * k, .15, B) for e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.7, .7, .3), (-.7, .7, .3))]
    elif kind == 'banner': m.limb(q, P(-8.0), P(23.0), .7, .6, 'wood'); r = m.group(); m.limb(r, P(23.0), P(24.2), .7, 1.3, B); m.limb(r, P(24.2), P(27.6), 1.3, .15, B, k=.3); fl = m.group(); t = b.p['t']; [m.limb(fl, P(22.0 - i * 1.15), P(21.8 - i * 1.1) + V(-9.0 + abs(i - 2) * 1.2, -.8 + math.sin(TAU * (t + i * .12)) * 1.1, .4), .85, .5, 'flag', k=.8) for i in range(6)]; [m.limb(m.group(), P(22.0 - i * 5.75), P(22.0 - i * 5.75) + V(-1.6, 0, 0), .5, .5, 'trim') for i in (0, 1)]
    elif kind == 'sickle': grip(); m.chain(q, [P(1.4), PE(4.4, 1.6), PE(5.6, 4.4), PE(4.4, 7.0)], [.7, .95, .8, .2], B, kin=.5)
    elif kind == 'shovel': m.limb(q, P(-6.0), P(9.0), .7, .7, 'wood'); r = m.group(); m.ball(r, P(11.4), (2.3 * k, 2.3 * k, .8), B); m.limb(r, P(9.0), P(10.4), .8, 1.6, B, k=.6)
    elif kind == 'staff': m.limb(q, V(h[0], .4, h[2]), P(9.0), .65, .75, 'wood'); r = m.group(); m.ball(r, P(10.8), 1.9 * k, 'gem'); [m.chain(q, [P(8.6), P(10.0, c * 2.0), P(12.2, c * 1.5)], [.7, .65, .3], 'wood') for c in (1, -1)]
    elif kind == 'crook': m.limb(q, V(h[0], .4, h[2]), P(9.0), .65, .7, 'wood'); m.chain(q, [P(9.0), P(11.6, -.8), P(12.2, -3.0), P(10.4, -4.0)], [.7, .75, .65, .4], 'wood', kin=.4)
    elif kind == 'sceptre': m.limb(q, V(h[0], .4, h[2]), P(9.0), .7, .7, 'trim'); r = m.group(); m.ball(r, P(10.6), 1.6, 'gem'); [m.limb(m.group(), P(9.2), P(12.6, c * 2.6), .75, .25, 'trim') for c in (1, -1)]
    elif kind == 'lantern': m.limb(q, P(0), P(1.2), .4, .4, 'trim'); c = h + V(1.2, -3.0, 0); m.limb(m.group(), h, c + V(0, 1.6, 0), .3, .3, 'trim'); r = m.group(); m.box(r, c, (1.4, 1.7, 1.4), 'lamp', r=.4); m.cone(m.group(), c + V(0, 1.9, 0), .4, 1.7, 1.0, 'trim', r=.15); m.cone(m.group(), c - V(0, 1.8, 0), .3, 1.7, 1.7, 'trim', r=.15)
    elif kind == 'torch': m.limb(q, P(-2.6), P(4.6), .6, .9, 'wood'); r = m.group(); t = b.p['t']; m.ball(r, P(6.0), (1.9, 2.0, 1.9), 'flame'); m.limb(r, P(6.8), P(10.6) + V(-.8 + math.sin(TAU * t) * .7, 0, 0), 1.6, .25, 'flame', k=.8)
    elif kind == 'shield': c = b.j[side]['wr'] + V(1.2, .6, .9 * side); r = m.group(); m.ball(r, c, (.95, 4.4 * k, 3.9 * k), 'shield', R=rot(-6, 18 * side)); m.ball(m.group(), c + V(.8, 0, .1), (.8, 1.2, 1.2), 'trim', R=rot(-6, 18 * side)); m.shade(r, c, (3, .4, 9), -1); m.shade(r, c, (3, 9, .4), -1)
    elif kind == 'crossbow': d2 = unit(V(1, {'back': .15, 'hit': .05}.get(b.p['anim'], -.25), 0)); w2 = V(0, 0, 1); m.limb(q, h - d2 * 2.4, h + d2 * 5.0, .85, .75, 'wood'); r = m.group(); [m.chain(r, [h + d2 * 4.4, h + d2 * 3.8 + w2 * 2.6 * s, h + d2 * 2.2 + w2 * 4.6 * s], [.7, .6, .4], 'trim') for s in (1, -1)]
    elif kind == 'bow': e = b.j[side]['hand']; c = h + V(.6, 0, 0); P2 = [c + V(-1.4, 7.4, 0), c + V(.6, 4.6, 0), c + V(.9, 0, 0), c + V(.6, -4.6, 0), c + V(-1.4, -7.4, 0)]; m.chain(q, P2, [.35, .7, .8, .7, .35], 'wood', kin=.5); m.limb(m.group(), P2[0], P2[-1] if b.p['anim'] != 'back' else b.j[-side]['wr'], .22, .22, 'string'); b.p['anim'] == 'back' and m.limb(m.group(), b.j[-side]['wr'], P2[-1], .22, .22, 'string')
    elif kind == 'net': [m.ball(m.group(), h + V(.6 + i * .9, -1.0 - (i % 2) * 1.2, (i - 1) * .9), (1.3, 1.2, 1.2), 'string') for i in range(3)]
    elif kind == 'orb': m.ball(m.group(), h + d * 2.4 + V(.4, .6, 0), 1.7 * k, 'gem')


# ==================================================================== everybody
def person_(**k): return {**dict(make=folk, side=22, leg=7.6, tor=7.4, hipw=2.0, shw=4.0, ua=4.0, fa=3.8, head_at=(.7, 4.2, 0), stride=6.8, lift=2.0, out=9., elbow=30., hangs=8., ank=1.5, stand=.7), **k}
IRON = dict(blade='steel', wood='wood', trim='brass', nail='iron', plate='iron', helm='iron', horn='bark_pale', belt='bark_dark', boot='leather', legs='cloth_brown', cloth='cloth_green', hat='cloth_green', inear='clay', claw='fur_cream', gem='magic_teal', shield='wood', string='fur_cream', dark='obsidian', lamp=('petal_yellow', dict(lo=2)), flame='fire')
FOLK = {
    # the Greenmeadow's goblins
    'foe_poacher': (person_(head='goblin', hat='hood', held=('club', .86), sleeves=.0, skirt=2.6, leg=6.4, tor=6.6), dict(skin='skin_goblin', cloth='cloth_yellow', hat='cloth_green', legs='bark_dark', iris='petal_yellow')),
    'foe_snarer': (person_(head='goblin', hat='cap', feather=1, held=('crossbow',), off=('net',), sleeves=.0, leg=6.6, tor=6.6, vest=True, hs=.96), dict(skin='skin_goblin', cloth='bark_pale', vest='cloth_brown', hat='cloth_red', feather='cloth_white', legs='cloth_green', iris='petal_yellow')),
    'foe_poacher_captain': (person_(head='goblin', hat='helm', crest_=1, held=('cleaver', 1.1), stout=1.18, leg=8.4, tor=9.4, shw=5.2, hipw=2.5, ua=4.8, fa=4.6, hs=1.12, head_at=(.8, 4.8, 0), sleeves=.0, vest=True, pads=True, skirt=2.6), dict(skin='skin_hobgoblin', cloth='bark', vest='cloth_brown', hat='cloth_red', helm='iron', legs='iron', boot='iron', iris='petal_yellow', blade='steel')),
    # the Bramblewood's goat folk
    'foe_goblin': (person_(head='goat', legs='hoof', held=('sword', .9), sleeves=.5, vest=True, tail=('stub',), hs=.92, leg=8.0), dict(skin='clay', fur='bark', cloth='cloth_green', vest='leather', beard='bark_dark', horn='bark_pale', nose='bark_dark', iris='petal_yellow', hoof='coal')),
    'foe_goblin_spear': (person_(head='goat', legs='hoof', held=('spear', .95), off=('shield', .92), sleeves=.5, vest=True, tail=('stub',), hs=.92, leg=8.0, over=0., elbow=46.), dict(skin='rust', fur='bark_dark', cloth='leather', vest='cloth_brown', beard='bark_dark', horn='marble', nose='bark_dark', iris='petal_yellow', hoof='coal', shield='wood')),
    'foe_goblin_shaman': (person_(head='goat', legs='hoof', held=('staff', .95), dress=True, skirt=7.0, hem=True, fur_collar=True, sleeves=.9, sleeve='robe', cuffw=1.35, hs=.95, over=.4, leg=8.0), dict(skin='clay', fur='bark', cloth='cloth_purple', robe='cloth_purple', hem='gold', collar='fur_cream', beard='fur_cream', horn='bark', nose='bark_dark', iris='magic_green', gem='magic_green', hoof='coal', belt='gold')),
    # the Shallows' fish folk
    'foe_deckhand': (person_(head='fish', hat='bandana', held=('saber', .95), tail=('fish',), legs='claw', sleeves=.5, sleeve='cloth', leg=7.2, hs=.95, vest=True), dict(skin='cloth_teal', under='ice', fin='cloth_red', cloth='cloth_white', vest='cloth_navy', hat='cloth_red', claw='cloth_teal', legs='cloth_teal', blade='steel')),
    'foe_harpooner': (person_(head='fish', held=('harpoon', 1.), tail=('fish', 1.1), legs='claw', sleeves=0., leg=7.6, hs=1.0, over=0., elbow=46., sash=True, shirt='skin', hips='legs'), dict(skin='copper', under='fur_cream', fin='cloth_teal', legs='bark', claw='copper', belt='bark_dark', blade='bark_pale')),
    'foe_reef_captain': (person_(head='shark', hat='tricorn', held=('saber', 1.2), tail=('fish', 1.3), stout=1.2, leg=8.4, tor=9.6, shw=5.2, hipw=2.6, ua=5.0, fa=4.6, head_at=(1.0, 4.6, 0), hs=1.08, sleeves=.95, sleeve='vest', vest=True, skirt=3.6, skirtm='vest'), dict(skin='slate', under='steel', fin='slate', cloth='cloth_white', vest='cloth_red', hat='cloth_navy', band='gold', legs='cloth_navy', boot='bark_dark', blade='gold', trim='gold', iris='petal_yellow')),
    # Mirefen's
    'foe_lizard': (person_(head='croc', legs='claw', held=('spear', 1.), tail=('croc', .8), sleeves=0., vest=True, leg=8.0, over=0., elbow=46., hs=.86, shirt='skin'), dict(skin='leaf', under='reed', crest='leaf_autumn', vest='bark', claw='fur_cream', legs='bark_dark', iris='petal_yellow')),
    'foe_bogwitch': (person_(head='toad', hat='witch', held=('staff', .95), dress=True, skirt=6.6, sleeves=.95, sleeve='robe', cuffw=1.4, stout=1.1, over=.4, leg=7.0, hs=.95), dict(skin='cloth_green', under='reed', robe='leaf_dark', cloth='leaf_dark', hat='cloth_black', band='magic_teal', gem='magic_green', iris='petal_yellow', belt='bark_dark')),
    'foe_mire_seer': (person_(head='croc', legs='claw', held=('staff', 1.05), tail=('croc', 1.0), dress=True, skirt=6.0, hem=True, sleeves=.8, sleeve='robe', leg=8.4, tor=8.4, over=.4, hs=.92, stout=1.1), dict(skin='cloth_teal', under='ice', crest='crystal_violet', robe='cloth_purple', cloth='cloth_purple', hem='gold', gem='magic_teal', claw='fur_cream', iris='magic_teal')),
    # Emberfall's
    'foe_cultist': (person_(head='devil', legs='hoof', held=('dagger', 1.1), tail=('whip',), sleeves=0., skirt=3.0, leg=7.8, hs=.95, shirt='skin', cape='wingm'), dict(skin='cloth_red', fur='cloth_red', cloth='cloth_black', horn='fur_cream', tip='fire', wingm='berry', iris='petal_yellow', blade='gold', hoof='coal')),
    'foe_pyre_priest': (person_(head='devil', legs='hoof', held=('torch', 1.1), off=('sceptre', .9), tail=('whip', 1.1), dress=True, skirt=7.4, hem=True, sleeves=.95, sleeve='robe', cuffw=1.4, leg=8.2, tor=8.2, hs=1.0, over=.4, cape='wingm'), dict(skin='coal', fur='coal', robe='cloth_red', cloth='cloth_red', hem='gold', horn='bark_pale', wingm='berry', iris='petal_yellow', tip='fire', trim='gold', gem='fire', hoof='coal')),
    'foe_cinder': (person_(head='bull', legs='hoof', held=('greataxe', 1.05), stout=1.25, leg=9.0, tor=9.6, shw=5.6, hipw=2.7, ua=5.2, fa=4.8, head_at=(1.4, 4.2, 0), hs=1.0, sleeves=0., sash=True, pads=True, shirt='fur', skirt=3.6, skirtm='legs', tail=('whip', 1.2)), dict(skin='bark_dark', fur='bark_dark', legs='leather', belt='gold', plate='iron', horn='fur_cream', snout='clay', ring='gold', iris='petal_red', tip='bark_dark', hoof='coal')),
    # the Prism Highlands'
    'foe_cutter': (person_(head='dwarf', hat='miner', held=('pick', .95), stout=1.18, leg=5.0, tor=7.2, shw=4.6, sleeves=.9, sleeve='cloth', vest=True, stride=5.4, hs=.95), dict(skin='skin_2', beard='hair_ginger', cloth='cloth_white', vest='leather', helm='iron', legs='bark_dark')),
    'foe_ghoul': (person_(head='kobold', legs='claw', claws=True, tail=('croc', .6), sleeves=0., shirt='skin', leg=6.6, hs=.95, skirt=2.4, skirtm='legs'), dict(skin='crystal_violet', under='petal_violet', crest='crystal_blue', legs='bark_dark', claw='petal_white', iris='crystal_blue')),
    # the Goldleaf's
    'foe_scarecrow': (dict(WALKERS['scarecrow'][0]), dict(coat='cloth_red', patch='cloth_blue', straw='straw', legs='cloth_navy', boot='bark_dark', sack='straw', hat='wheat', band='cloth_red', iris='fire')),
    'foe_crowcaller': (person_(head='crow', held=('lantern', 1.), dress=True, skirt=7.0, sleeves=.95, sleeve='robe', cuffw=1.5, tail=('feather',), legs='claw', over=.4, leg=7.8, hs=.95, side=22), dict(fur='obsidian', skin='brass', robe='cloth_purple', cloth='cloth_purple', beak='wheat', claw='brass', iris='petal_yellow', belt='bark_dark')),
    # the Glowcap Hollows'
    'foe_rotter': (person_(head='cap', held=('club', .9), sleeves=0., leg=5.6, tor=6.4, skirt=3.0, hs=.95, stout=1.05), dict(skin='fur_cream', cap='cloth_red', spot='petal_white', gill='fur_cream', cloth='bark_dark', legs='bark_dark')),
    'foe_sporepriest': (person_(head='cap', point=8.0, capr=6.0, held=('staff', .95), dress=True, skirt=6.6, sleeves=.95, sleeve='robe', cuffw=1.4, leg=6.6, over=.4, beard=True, hs=.95), dict(skin='fur_cream', cap='cloth_purple', spot='magic_pink', gill='fur_cream', robe='petal_violet', cloth='petal_violet', beard='petal_white', gem='magic_pink')),
    'foe_mold_mother': (person_(head='cap', capr=9.0, caph=5.0, held=('staff', 1.), dress=True, skirt=7.4, sleeves=.95, sleeve='robe', cuffw=1.6, leg=8.0, tor=8.4, stout=1.15, over=.4, eye='glow'), dict(skin='stone_warm', cap='cloth_teal', spot='magic_green', gill='magic_green', robe='slate', cloth='slate', gem='magic_green', iris='magic_green')),
    # the Sunscald Dunes'
    'foe_raider': (person_(head='jackal', earl=1.15, held=('saber', 1.05), tail=('brush',), sleeves=.95, sleeve='cloth', skirt=4.0, sash=True, hs=.88, leg=8.4), dict(skin='fur_fox', fur='fur_fox', under='fur_cream', tip='fur_cream', nose='coal', cloth='cloth_white', legs='sandstone', belt='cloth_red', mask='cloth_white')),
    'foe_hexer': (person_(head='jackal', held=('sceptre', 1.), tail=('brush',), dress=True, skirt=7.2, hem=True, sleeves=.95, sleeve='robe', cuffw=1.5, over=.4, leg=8.4, hs=.90), dict(skin='obsidian', fur='obsidian', under='obsidian', tip='obsidian', nose='coal', robe='cloth_purple', cloth='cloth_purple', hem='gold', belt='gold', gem='magic_violet', trim='gold', iris='magic_violet', inear='clay')),
    'foe_warlord': (person_(head='jackal', earl=1.2, held=('saber', 1.25), tail=('brush', 1.1), leg=10., tor=9.6, shw=5.2, hipw=2.4, ua=5.2, fa=4.8, hs=1.0, stout=1.05, sleeves=0., shirt='skin', plate=True, pads=True, skirt=5.0, skirtm='robe', cape='capem', head_at=(.9, 4.8, 0)), dict(skin='obsidian', fur='obsidian', under='obsidian', tip='obsidian', nose='coal', robe='cloth_white', plate='gold', belt='gold', capem='cloth_red', blade='gold', trim='gold', iris='petal_yellow', legs='obsidian', boot='gold', inear='clay')),
    # the Frostreach's
    'foe_rimestalker': (person_(head='dwarf', hat='furhood', held=('spear', .85), sleeves=.98, sleeve='cloth', stout=1.18, leg=5.4, tor=7.0, shw=4.4, skirt=3.0, over=0., elbow=46., hs=.90, fur_collar=True), dict(skin='skin_4', beard='marble', cloth='cloth_blue', hat='cloth_blue', collar='petal_white', legs='bark', blade='ice')),
    'foe_troll': (person_(head='troll', held=('club', 1.05), legs='bare', sleeves=0., shirt='skin', stout=1.3, leg=6.6, tor=8.6, shw=5.6, hipw=2.7, ua=5.4, fa=5.2, hr=1.7, head_at=(2.4, 3.2, 0), lean=12., skirt=3.4, skirtm='legs', hs=.92), dict(skin='cloth_blue', snout='petal_violet', mane='petal_white', tusk='fur_cream', legs='leather', iris='petal_yellow')),
    'foe_troll_chief': (person_(head='troll', hat='helm', horned=1, mane=False, held=('greataxe', 1.1), legs='bare', sleeves=0., shirt='skin', stout=1.42, leg=7.6, tor=10., shw=6.6, hipw=3.0, ua=6.2, fa=5.8, hr=1.9, head_at=(2.8, 3.4, 0), lean=12., skirt=4.0, skirtm='legs', pads=True, fur_collar=True, hs=1.0), dict(skin='cloth_blue', snout='petal_violet', tusk='fur_cream', legs='cloth_navy', helm='iron', horn='fur_cream', plate='iron', collar='petal_white', blade='ice', iris='petal_yellow')),
    'foe_baron': (person_(head='dwarf', hat='crown', held=('sword', 1.15), stout=1.3, leg=6.0, tor=8.6, shw=5.2, hipw=2.6, ua=4.6, fa=4.2, sleeves=.95, sleeve='cloth', skirt=4.0, fur_collar=True, cape='capem', hs=1.05), dict(skin='skin_1', beard='petal_white', cloth='cloth_navy', collar='petal_white', capem='cloth_blue', crown='ice', blade='ice', legs='cloth_black', trim='silver')),
    # the Marrow Badlands'
    'foe_bonepicker': (person_(head='skull', hat='bandana', legs='bone', held=('pick', .9), skirt=2.6, skirtm='legs', leg=8.4, hs=.95, belt=True), dict(skin='bark_pale', hat='bark', legs='leather', iris='magic_green')),
    'foe_ossuary': (person_(head='skull', hat='helm', horned=1, nasal=1, legs='bone', held=('sword', 1.3), off=('shield', 1.1), plate=True, pads=True, leg=10., tor=9.8, shw=5.2, hipw=2.4, ua=5.2, fa=4.8, hs=1.1, skirt=5.0, skirtm='robe', head_at=(.8, 5.0, 0)), dict(skin='bark_pale', helm='iron', plate='iron', robe='cloth_red', cloth='cloth_red', horn='fur_cream', shield='iron', iris='petal_red', trim='bark_dark')),
    'foe_gravewarden': (person_(head='hood', held=('shovel', 1.), off=('orb', .8), dress=True, skirt=7.6, sleeves=.95, sleeve='robe', cuffw=1.5, legs='bone', leg=8.6, tor=8.4, over=.6, hs=1.05), dict(skin='bark_pale', robe='coal', cloth='coal', iris='magic_teal', gem='magic_teal', belt='bark')),
    'foe_harvest_king': (dict(WALKERS['scarecrow'][0]), dict()),
}


# ==================================================================== centaurs: a horse as far as the shoulders, a rider from there up
def centaur(**k):
    o = dict(sx=7.4, hx=-8.0, sy=16.6, hy=16.2, chest=(5.4, 5.6, 4.6), barrel=(9.0, 4.9, 4.4), hips=(5.6, 5.4, 4.7), k=5., nbase=(2.4, 3.2), nang=86., nlen=5.0, nr=(4.0, 3.6), nmat='hide', head='none', hang=0., front=(2.8, 14.2, (5.8, 5.2, 3.0), (2.8, 1.6, 1.25, 1.15), .4), hind=(2.9, 14.2, (6.2, 5.8, 4.4), (3.6, 1.9, 1.3, 1.15), -1.4), ha=-16., lowm='sock', foot='hoof', fs=1.2, stride=11., lift=3.6, tail=('flow', 1.0), tbase=(-5.0, 2.6), nod=.0); o.update(k); return o
def rider(b, o):
    """The rider's trunk, arms and head on a horse's shoulders: a Walker with no legs, stood on the horse's own neck."""
    p = b.p; w = Walker.__new__(Walker); a = p['anim']; i = int(round(p['t'] * {'back': 3, 'hit': 4}.get(a, 8))); q = Walker.pose({**o, 'elbow': o.get('elbow', 30.), 'out': o.get('out', 10.)}, a if a != 'eat' else 'idle', i, {'back': 3, 'hit': 4}.get(a, 8)); q['i'] = i; w.o, w.p = o, q; m = w.m = b.m; w.g = b.g; A, E = b.N; T = o.get('tor', 8.); lean = q['lean'] * .7; w.P = A + V(.6, 1.6, 0); w.TF = Frame(w.P, rot(-lean, q['twist'] * .5)); w.C = w.TF.p(0, T, 0); w.CF = Frame(w.C, rot(-lean, q['twist'])); w.j = {}
    for s, (sw_, bend, out) in zip((1, -1), q['arms']):
        sh = w.CF.p(0, -.6, o.get('shw', 4.4) * s); a1 = math.radians(sw_ - 90.); o_ = math.radians(out); d = w.CF.R @ V(math.cos(a1) * math.cos(o_), math.sin(a1) * math.cos(o_), math.sin(o_) * s); el = sh + d * o.get('ua', 4.6); a2 = a1 + math.radians(bend); d2 = unit(w.CF.R @ V(math.cos(a2) * math.cos(o_ * .6), math.sin(a2) * math.cos(o_ * .6), math.sin(o_ * .6) * s - .12 * s)); wr = el + d2 * o.get('fa', 4.4); w.j[s] = dict(sh=sh, el=el, wr=wr, hand=d2)
    w.HD = Frame(w.CF.p(*o.get('head_at', (.7, 4.4, 0))), rot(q['nod'] - lean * .4)); g = w.g; st = o.get('stout', 1.); d = 2.8 * st
    m.on(w.TF); m.ball(g, (0, .8, 0), (d, 2.6, 3.2), 'hide', k=2.4); m.ball(g, (.1, T * .42, 0), (d, T * .44, 3.2 * st), o.get('shirt', 'cloth'), k=1.8); m.ball(g, (.1, T * .80, 0), (d * 1.04, T * .34, o.get('shw', 4.4) * .92), o.get('shirt', 'cloth'), k=2.0); m.cone(m.group(), (0, 1.8, 0), .6, 1, 1, 'belt', sx=d + .7, sz=3.4 * st + .5, r=.15)
    if o.get('plate'): v = m.group(); m.ball(v, (.1, T * .70, 0), (d * 1.04 + .6, T * .42, o.get('shw', 4.4) * .94 + .5), 'plate'); m.cutbox(v, (0, T * .2, 0), (9, T * .14, 9))
    m.on(None)
    for s in (1, -1): j = w.j[s]; m.chain(g, [j['sh'], j['el'], j['wr']], [1.6 * st, 1.4 * st, 1.25 * st], 'skin', k=1.4, kin=.5); o.get('sleeve') and m.limb(g, j['sh'], j['el'], 1.8 * st, 1.7 * st, o['sleeve'], k=1.0, near=.3); m.ball(g, j['wr'] + j['hand'], 1.4 * st, 'skin', k=.5); o.get('pads') and m.ball(m.group(), j['sh'] + V(0, .7, .4 * s), (2.5, 1.8, 2.3), 'plate')
    m.on(w.HD); HEADS[o.get('head', 'rider')](w, o.get('hs', 1.)); 'hat' in o and (m.on(w.HD), HATS[o['hat']](w, o.get('hs', 1.))); m.on(None); 'held' in o and hold(w, *o['held']); 'off' in o and hold(w, *o['off'], side=-1); o.get('cape') and cape(w, o['cape'])
@head
def h_rider(b, k):
    m, g, o = b.m, b.g, b.o; m.ball(g, (0, 0, 0), (4.2 * k, 4.0 * k, 4.2 * k), 'skin', k=.6); m.ball(g, (4.0 * k, -.6 * k, 0), (.9 * k, 1.0 * k, .8 * k), 'skin', k=.6); q = m.group(); m.ball(q, (-1.0 * k, 1.0 * k, 0), (4.3 * k, 4.2 * k, 4.5 * k), 'mane'); m.cutbox(q, (4.2 * k, -2.0 * k, 0), (3.9 * k, 4.4 * k, 9)); m.chain(q, [(-3.0 * k, 1.6 * k, 0), (-5.4 * k, -2.4 * k, 0), (-5.6 * k, -7.0 * k, 0)], [2.2 * k, 2.0 * k, .6], 'mane', k=1.4)
    if o.get('beard', True): r = m.group(); m.ball(r, (1.9 * k, -2.8 * k, 0), (2.5 * k, 2.2 * k, 3.4 * k), 'beard'); m.limb(r, (2.4 * k, -3.6 * k, 0), (2.8 * k, -6.4 * k, 0), 2.0 * k, .5, 'beard', k=1.0)
    b.eye(3.9 * k, .7 * k, 1.8 * k, o.get('eye', 'angry'), (1, .1, .4))
def r_marauder(b): rider(b, dict(held=('greataxe', 1.0), shirt='skin', beard=False, tor=8.4, stout=1.05, hs=.98))
def r_howler(b): rider(b, dict(held=('bow', 1.), shirt='cloth', sleeve='cloth', tor=8.0, hs=.95, over=0., elbow=40., hangs=30.)); m = b.m
def r_khan(b): rider(b, dict(held=('saber', 1.2), off=('shield', 1.05), shirt='cloth', sleeve='cloth', plate=True, pads=True, hat='helm', crest_=1, tor=8.8, stout=1.1, cape='capem', hs=1.02))
