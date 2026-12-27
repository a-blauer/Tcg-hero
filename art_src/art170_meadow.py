# 1.7.0: Greenmeadow's enemies drawn again: the hedge goblins (a clubber, an archer, their hobgoblin captain) and the blight hornet.
# A goblin is all head: long ears laid back, a hooked nose, a lantern jaw with a tooth out of it, on a hunched body with bandy legs and
# arms that hang to its knees. Rerun: python3 art_src/art170_meadow.py   (preview: /tmp/scn/meadow_foes.png)
import math, sys
from art170_kit2 import *
SKIN = ['skin_goblin:0', 'skin_goblin:1', 'skin_goblin:2', 'skin_goblin:3', 'skin_goblin:-1']
W = 64; G = 62


def goblin(p, o):
    """p: the pose. bob, lean (the head's reach forward), legs (two foot offsets [x, lift]), arm/far (hand positions from the shoulder), wpn (angle of what it holds)."""
    f = Fig(W, o.get('ox', 0), 0); k = o['k']; bob = p.get('bob', 0); lean = p.get('lean', 0); skin = o['skin']; far = o['skin_far']
    hip = (29, 52 + bob * .5 - (k - 1) * 9); chest = (31 + lean * .45, hip[1] - 9.5 * k + bob * .5); head = (35.5 + lean, chest[1] - 7.2 * k + bob * .4 + p.get('nod', 0)); sh = (chest[0] + .5, chest[1] - .5)
    r = lambda v: v * (1 + (k - 1) * .75)
    def leg(ft, col, boot, back):
        foot = (hip[0] + ft[0] + (0 if back else 1), G - 2 - ft[1]); h = (hip[0] + (-1.5 if back else 1), hip[1]); kn = knee(h, foot, 5.6 * k, 5.6 * k, -1); f.limb(h, kn, r(3.1), r(2.5), col); f.limb(kn, (foot[0], foot[1] - 1), r(2.3), r(1.8), boot); f.ball((foot[0] + 1.6, foot[1]), r(3.4), r(2.0), boot, cut=lambda x, y: y < 1.6)
    def arm(hand, col, sleeve, back):
        a = (sh[0] - (2.2 if back else 0), sh[1] + (0 if back else .8)); h = (a[0] + hand[0], a[1] + hand[1]); e = knee(a, h, 6.4 * k, 6.2 * k, 1 if hand[0] * .2 + hand[1] > -3 else -1); f.limb(a, e, r(2.6), r(2.1), sleeve); f.limb(e, h, r(1.9), r(1.7), col); f.ball(h, r(2.4), r(2.3), col); return h
    lg = p.get('legs', ((-3.5, 0), (3, 0)))
    if o.get('cape'): f.plate([(chest[0] - 1, chest[1] - 4), (chest[0] - 7 * k, chest[1] + 3), (hip[0] - 9 - p.get('flow', 0), G - 6 - abs(p.get('flow', 0)) * .4), (hip[0] - 3 - p.get('flow', 0) * .4, G - 4), (hip[0] + 2, hip[1])], o['cape'], n=(-.35, -.1))
    if o.get('quiver'): f.limb((chest[0] - 6, chest[1] + 5), (chest[0] - 9, chest[1] - 5), 2.3, 2.6, 'leather'); [f.line((chest[0] - 9.5 + i, chest[1] - 8), (chest[0] - 9 + i, chest[1] - 5), c, False) for i, c in ((-1, 'petal_white:-1'), (1, 'cloth_red:3'), (3, 'petal_white:-1'))]
    fh = arm(p.get('far', (6, 8)), far, o['sleeve_far'], True)
    if o['weapon'] == 'bow': bow(f, fh, p, r)
    leg(lg[0], o['pants_far'], o['boot_far'], True); leg(lg[1], o['pants'], o['boot'], False)
    f.limb(hip, chest, r(5.0), r(5.8), o['tunic']); f.plate([(hip[0] - 5.6 * k, hip[1] - 2), (hip[0] + 5.6 * k, hip[1] - 2), (hip[0] + 6 * k, hip[1] + 4), (hip[0] + 2, hip[1] + 2.6), (hip[0] - 1, hip[1] + 4.4), (hip[0] - 6 * k, hip[1] + 3)], o['tunic'], n=(-.05, .25)); f.line((hip[0] - 5 * k, hip[1] - 2), (hip[0] + 5 * k, hip[1] - 2), 'leather:1'); f.line((hip[0] - 5 * k, hip[1] - 1), (hip[0] + 5 * k, hip[1] - 1), 'leather:3'); f.px(hip[0] + 2, hip[1] - 1, 'gold:-2'); f.px(hip[0] + 2, hip[1] - 2, 'gold:-1')
    # the head: skull, jaw, ear, nose
    hx, hy = head; q = r(1)
    f.limb((chest[0] + 1, chest[1] - 3), (hx - 1, hy + 2), r(3.4), r(3.2), skin)
    ear = p.get('ear', 0); f.plate([(hx - 4 * q, hy - 3 * q), (hx - 12 * q, hy - 5.5 * q + ear), (hx - 16.5 * q, hy - 4 * q + ear * 1.6), (hx - 11 * q, hy - .5 * q + ear * .8), (hx - 4 * q, hy + 1.8 * q)], skin, n=(-.25, -.35), curve=.5) if o.get('ear_back') else 0
    f.ball((hx + 2.4 * q, hy + 3.4 * q), 6.0 * q, 3.7 * q, skin, bias=-.12); jaw = p.get('jaw', 0)
    f.ball((hx, hy - .6 * q), 7.4 * q, 6.3 * q, skin)
    mouth = hy + 3.4 * q
    if jaw: f.plate([(hx + 1.5 * q, mouth - 1), (hx + 8 * q, mouth - 1), (hx + 7 * q, mouth + 1.6 + jaw), (hx + 3 * q, mouth + 1.2 + jaw)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:1'], edge=False); f.line((hx + 3 * q, mouth - 1), (hx + 7 * q, mouth - 1), 'petal_white:2')
    else: f.line((hx + 1 * q, mouth + .4), (hx + 7.4 * q, mouth - .6), 'skin_goblin:0')
    f.px(hx + 5 * q, mouth - 1, 'petal_white:-1'); f.px(hx + 5 * q, mouth - 2, 'petal_white:-1'); k > 1.1 and [f.px(hx + 2 * q, mouth - i, 'petal_white:-1') for i in (0, 1, 2)]
    f.limb((hx + 5.6 * q, hy - .6 * q), (hx + 10.4 * q, hy + 2.6 * q), 2.1 * q, 1.35 * q, skin, bias=.1)                     # a hooked nose
    ey = hy - 1.6 * q; f.plate([(hx + 1.2 * q, ey - 1.4), (hx + 5.4 * q, ey - .4), (hx + 5 * q, ey + 1.8), (hx + 1.4 * q, ey + 1.6)], ['skin_goblin:0'] * 5, edge=False)
    if p.get('shut'): f.line((hx + 2, ey + .5), (hx + 5, ey + .5), 'ink:0')
    else: f.px(hx + 2.5 * q, ey, 'petal_yellow:-1'); f.px(hx + 3.5 * q, ey, 'petal_yellow:-1'); f.px(hx + 2.5 * q, ey + 1, 'petal_yellow:-2'); f.px(hx + 3.5 * q, ey + 1, 'cloth_red:1'); f.px(hx + 4.5 * q, ey + 1, 'petal_yellow:-2')
    o['hat'](f, head, q, p)
    if not o.get('ear_back'): f.plate([(hx - 2.2 * q, hy - 2.6 * q), (hx - 10 * q, hy - 6 * q + ear), (hx - 15 * q, hy - 5.4 * q + ear * 1.6), (hx - 9.5 * q, hy - 1 * q + ear * .8), (hx - 2.6 * q, hy + 2.2 * q)], skin, n=(-.2, -.3), curve=.5); f.line((hx - 3.4 * q, hy - .6), (hx - 10 * q, hy - 3.6 * q + ear), 'skin_goblin:1')
    if o.get('pauldron'): f.ball((sh[0] - .5, sh[1] + .4), r(4.2), r(3.4), 'steel', cut=lambda x, y: y < 2.6); f.line((sh[0] - 4 * k, sh[1] + 3), (sh[0] + 3.4 * k, sh[1] + 3), 'gold:2')
    h = (sh[0] + p.get('arm', (7, 7))[0], sh[1] + .8 + p.get('arm', (7, 7))[1])
    if o['weapon'] == 'club': club(f, h, p.get('wpn', -40), r)
    if o['weapon'] == 'cleaver': cleaver(f, h, p.get('wpn', -30))
    if o['weapon'] == 'bow' and p.get('draw'): fx, fy = fh; f.line(h, (fx + 1, fy), 'wood:3', False)
    arm(p.get('arm', (7, 7)), skin, o['sleeve'], False); return f.done()


def club(f, h, a, r):
    b = pol(h, a + 180, 3); t = pol(h, a, 13); f.limb(b, t, 1.3, 3.7, 'wood'); f.limb(pol(h, a, 9), t, 3.2, 4.0, 'wood_dark', bias=.12)
    for d, s in ((9, 1), (12, -1), (14, .4)): n = pol(pol(h, a, d), a + 90 * s, 3.4); m = pol(pol(h, a, d), a + 90 * s, 5.4); f.line(n, m, 'steel:-1', False)
    f.line(pol(h, a, 5), pol(pol(h, a, 5), a + 90, 1.6), 'cloth_red:3')
def cleaver(f, h, a):
    f.limb(pol(h, a + 180, 4), pol(h, a, 1), 1.2, 1.2, 'leather'); u = lambda d, s: pol(pol(h, a, d), a + 90, s)
    f.plate([u(3, -1.8), u(18, -3.6), u(20.5, -1), u(17, 3.4), u(11, 2.6), u(3, 1.8)], ['steel:1', 'steel:2', 'steel:3', 'steel:4', 'steel:-1'], n=(-.2, -.35), curve=.5); f.line(u(4, 1.4), u(16, 2.8), 'steel:-1'); f.line(u(2, -3), u(2, 3), 'gold:2', False); f.line(u(3, -3), u(3, 3), 'gold:-2', False); f.px(*u(13, 0), 'steel:0'); f.px(*u(14, 0), 'steel:0')
def bow(f, h, p, r):
    a = p.get('wpn', 0); d = p.get('draw', 0); P = [pol(h, a + t * 74, 10.5 - 3.0 * math.cos(math.radians(t * 90)) * 0) for t in (-1, -.8, -.6, -.4, -.2, 0, .2, .4, .6, .8, 1)]; c = pol(h, a, -7.5 + d * .0); P = [(x + c[0] - h[0], y + c[1] - h[1]) for x, y in P]
    e0, e1 = P[0], P[-1]; mid = pol(((e0[0] + e1[0]) / 2, (e0[1] + e1[1]) / 2), a, -d); f.line(e0, mid, 'petal_white:2', False); f.line(mid, e1, 'petal_white:2', False)
    for u, v in zip(P, P[1:]): f.limb(u, v, 1.25, 1.25, 'wood')
    if d: t = pol(h, a, 7); f.line(mid, t, 'wood_light:3', False); f.px(*t, 'steel:-1', False); f.px(*pol(h, a, 8), 'steel:-1', False); f.px(*pol(t, a + 90, 1), 'steel:3', False); f.px(*pol(t, a - 90, 1), 'steel:3', False)


def hood(f, h, q, p):
    x, y = h; f.plate([(x - 6.5 * q, y + 3), (x - 8.4 * q, y - 2), (x - 6 * q, y - 7 * q), (x + 1, y - 8.6 * q), (x + 6.4 * q, y - 5.4 * q), (x + 7.6 * q, y - 2.6 * q), (x + 2, y - 3.6 * q), (x - 1.6 * q, y - 1.6 * q), (x - 2.6 * q, y + 3.4 * q)], 'leaf_dark', n=(-.1, -.2), curve=.75)
    t = p.get('tail', 0); f.plate([(x - 5 * q, y - 7 * q), (x - 10 * q, y - 8.5 * q + t), (x - 13 * q, y - 5.5 * q + t * 1.5), (x - 8 * q, y - 4 * q)], 'leaf_dark', n=(-.3, -.2)); f.px(x + 1, y - 6.4 * q, 'leaf:4'); f.px(x + 2, y - 7 * q, 'leaf:-1'); f.px(x + 3, y - 6 * q, 'petal_yellow:-1')
def cap(f, h, q, p):
    x, y = h; f.ball((x - .6, y - 4 * q), 7.6 * q, 4.6 * q, 'cloth_red', cut=lambda u, v: v < 1.4); f.plate([(x - 8.4 * q, y - 3.8 * q), (x + 9.6 * q, y - 4.6 * q), (x + 10.6 * q, y - 3 * q), (x - 8 * q, y - 2 * q)], 'cloth_red', n=(0, -.3)); t = p.get('tail', 0); f.plate([(x - 2, y - 8 * q), (x - 9 * q, y - 14 * q + t), (x - 13 * q, y - 11.5 * q + t * 1.6), (x - 8 * q, y - 9 * q + t), (x - 3, y - 6 * q)], 'petal_white', n=(-.2, -.2)); f.line((x - 3, y - 7.4 * q), (x - 11 * q, y - 11.6 * q + t), 'cloth_gray:2')
def helm(f, h, q, p):
    x, y = h; f.ball((x - .8, y - 3 * q), 7.8 * q, 6.4 * q, 'steel', cut=lambda u, v: v < 1.2); f.line((x - 8 * q, y - 2 * q), (x + 6.6 * q, y - 2.6 * q), 'gold:1'); f.line((x - 8 * q, y - 3 * q), (x + 6.6 * q, y - 3.4 * q), 'gold:-2'); f.plate([(x - 3, y - 8.6 * q), (x + 4, y - 9.6 * q), (x + 1, y - 13 * q), (x - 6 * q, y - 13 * q), (x - 11 * q, y - 8 * q + p.get('tail', 0)), (x - 12 * q, y - 3 * q + p.get('tail', 0) * 1.6), (x - 8 * q, y - 6 * q)], 'cloth_red', n=(-.2, -.25)); f.limb((x + 1, y - 8 * q), (x + 1, y - 9.6 * q), 1.4, 1.2, 'gold')


def front(o, back=False, step=0, bob=0):
    """Coming toward you, or going away."""
    f = Fig(W); k = o['k']; cx = 32; hip = 52 - (k - 1) * 9 + bob; ch = hip - 9 * k; hy = ch - 6.4 * k + (1 if not back else 0); q = 1 + (k - 1) * .75; skin = o['skin']
    if o.get('cape') and not back: f.plate([(cx - 6 * k, ch - 2), (cx + 6 * k, ch - 2), (cx + 9 * k, G - 6), (cx - 9 * k, G - 6)], o['cape'], n=(0, .2), bias=-.25)
    for s in (-1, 1):
        lift = 2.2 if s == step else 0; f.limb((cx + s * 3 * k, hip), (cx + s * 4.4 * k, G - 5 - lift), 3.0 * q, 2.3 * q, o['pants']); f.ball((cx + s * 4.8 * k, G - 2 - lift), 3.0 * q, 2.4 * q, o['boot'], cut=lambda x, y: y < 1.8)
    for s in (-1, 1):
        sw = s * step * 1.2; f.limb((cx + s * 6 * k, ch), (cx + s * 9.4 * k, ch + 6 * k), 2.6 * q, 2.1 * q, o['sleeve']); f.limb((cx + s * 9.4 * k, ch + 6 * k), (cx + s * 8.6 * k, ch + 11.5 * k + sw), 1.9 * q, 1.7 * q, skin)
    f.limb((cx, hip), (cx, ch), 6 * q, 6.8 * q, o['tunic']); f.plate([(cx - 6.4 * k, hip - 2), (cx + 6.4 * k, hip - 2), (cx + 7 * k, hip + 3.6), (cx + 2, hip + 2.6), (cx - 2, hip + 4.2), (cx - 7 * k, hip + 3)], o['tunic'], n=(0, .25)); f.line((cx - 6 * k, hip - 2), (cx + 6 * k, hip - 2), 'leather:1'); f.line((cx - 6 * k, hip - 1), (cx + 6 * k, hip - 1), 'leather:3')
    if not back: f.px(cx, hip - 1, 'gold:-1'); f.px(cx - 1, hip - 1, 'gold:-2')
    if o.get('cape') and back: f.plate([(cx - 6.5 * k, ch - 3), (cx + 6.5 * k, ch - 3), (cx + 9.4 * k + step, G - 5), (cx + 3, G - 4), (cx - 3 + step, G - 6), (cx - 9.4 * k + step, G - 4)], o['cape'], n=(0, .1)); [f.line((cx + s * 3, ch + 4), (cx + s * 4 + step, G - 7), 'cloth_red:1') for s in (-1, 1)]
    if o.get('quiver') and back: f.limb((cx + 4, ch + 7), (cx - 3, ch - 4), 2.4, 2.6, 'leather'); [f.line((cx - 5 + i, ch - 8), (cx - 4 + i, ch - 5), c, False) for i, c in ((-1, 'petal_white:-1'), (1, 'cloth_red:3'), (3, 'petal_white:-1'))]
    if o.get('pauldron'): [f.ball((cx + s * 7 * k, ch - 1), 4 * q, 3.2 * q, 'steel', cut=lambda x, y: y < 2.4) for s in (-1, 1)]
    for s in (-1, 1): f.plate([(cx + s * 5 * q, hy - 3 * q), (cx + s * 12 * q, hy - 5.6 * q), (cx + s * 17 * q, hy - 5 * q), (cx + s * 11.6 * q, hy - .2), (cx + s * 5.4 * q, hy + 2.4 * q)], skin, n=(s * .15, -.3), curve=.5); f.line((cx + s * 7 * q, hy - .8), (cx + s * 13 * q, hy - 3.6 * q), 'skin_goblin:1')
    f.ball((cx, hy + 3 * q), 5.6 * q, 4.2 * q, skin, bias=-.12); f.ball((cx, hy - .6), 7.6 * q, 6.4 * q, skin)
    if not back:
        for s in (-1, 1): e = cx + s * 3.4 * q - .5; f.plate([(e - 2.4, hy - 2.6 - s * .6), (e + 2.6, hy - 2.6 + s * .6), (e + 2, hy + 1), (e - 2, hy + 1)], ['skin_goblin:0'] * 5, edge=False); f.px(e - .5, hy - 1, 'petal_yellow:-1'); f.px(e + .5, hy - 1, 'petal_yellow:-1'); f.px(e - .5, hy, 'petal_yellow:-2'); f.px(e + .5, hy, 'cloth_red:1')
        f.limb((cx - .5, hy), (cx - .5, hy + 3.4 * q), 1.5 * q, 2.0 * q, skin, bias=.12); m = hy + 5.4 * q; f.line((cx - 4 * q, m - 1), (cx + 3.6 * q, m - 1), 'skin_goblin:0'); [f.px(cx + s * 3 * q - .5, m - 1 - i, 'petal_white:-1') for s in (-1, 1) for i in (0, 1)]
    o['hatf'](f, (cx, hy), q, back, step); sd = 1 if back else -1; h = (cx + sd * 9 * k, ch + 12 * k)
    if o['weapon'] == 'club': club(f, (h[0], h[1] - 1), -78, None)
    if o['weapon'] == 'cleaver': cleaver(f, h, -84)
    if o['weapon'] == 'bow': bow(f, (h[0] + sd, h[1] - 3), {'wpn': 0 if back else 180}, None)
    f.ball(h, 2.3 * q, 2.2 * q, skin); f.ball((cx - sd * 8.6 * k, ch + 12 * k), 2.3 * q, 2.2 * q, skin); return f.done()
def hoodf(f, h, q, back, st):
    x, y = h; low = 5 if back else -1.8; f.plate([(x - 8.4 * q, y + 2.4), (x - 8 * q, y - 5 * q), (x - 3 * q, y - 9 * q), (x + 3 * q, y - 9 * q), (x + 8 * q, y - 5 * q), (x + 8.4 * q, y + 2.4), (x + 6 * q, y + low), (x, y + low - (0 if back else 1.4)), (x - 6 * q, y + low)], 'leaf_dark', n=(0, -.15), curve=.75); f.px(x + 2, y - 6 * q, 'leaf:-1'); f.px(x + 3, y - 6 * q, 'petal_yellow:-1')
def capf(f, h, q, back, st):
    x, y = h; f.ball((x, y - 4 * q), 8 * q, 4.8 * q, 'cloth_red', cut=lambda u, v: v < 1.4); f.plate([(x - 10 * q, y - 4 * q), (x + 10 * q, y - 4 * q), (x + 9 * q, y - 2 * q), (x - 9 * q, y - 2 * q)], 'cloth_red', n=(0, -.35)); f.plate([(x + 3, y - 6 * q), (x + 8 * q, y - 14 * q), (x + 11 * q, y - 12 * q), (x + 6 * q, y - 6 * q)], 'petal_white', n=(.1, -.2))
def helmf(f, h, q, back, st):
    x, y = h; f.ball((x, y - 3 * q), 8 * q, 6.6 * q, 'steel', cut=lambda u, v: v < (5 if back else 1)); not back and f.line((x - 7.6 * q, y - 2 * q), (x + 7.4 * q, y - 2 * q), 'gold:-2'); f.plate([(x - 2.6 * q, y - 8 * q), (x - 3.4 * q, y - 14 * q), (x, y - 15.5 * q), (x + 3.4 * q, y - 14 * q), (x + 2.6 * q, y - 8 * q)] + ([(x + 2 * q, y + 2), (x - 2 * q, y + 2)] if back else []), 'cloth_red', n=(0, -.15))


WALK = [((-6.6, 0), (6.4, 0)), ((-1, 3.6), (.6, 0)), ((6.4, 0), (-6.6, 0)), ((.6, 0), (-1, 3.6))]
def poses(kind):
    P = [dict(), dict(bob=1, ear=1, tail=.6)]
    for i, l in enumerate(WALK): s = (1, 0, -1, 0)[i]; P.append(dict(legs=l, bob=(1, -.6, 1, -.6)[i], lean=1.2, ear=(1.6, -1, 1.6, -1)[i], tail=(1.4, -1, 1.4, -1)[i], arm=(7 - s * 2, 7), far=(6 + s * 3, 8), flow=(3, 1, 3, 1)[i]))
    if kind == 'club':
        for q in P: q.setdefault('wpn', -52); q['arm'] = (q.get('arm', (7, 7))[0] + .5, 6.5)
        up = dict(lean=-2.4, bob=.6, arm=(-4, -9), wpn=-128, far=(8, 4), legs=((-5, 0), (3.5, 0)), ear=-2, jaw=1, tail=-1); up2 = dict(lean=-3.4, bob=1.6, arm=(-6, -9.6), wpn=-146, far=(9, 2), legs=((-6, 0), (4, 0)), ear=-3, jaw=2, tail=-2)
        hit = dict(lean=5.5, bob=2.4, arm=(11, 6), wpn=26, far=(-3, 5), legs=((-8, 0), (6, 0)), ear=4, jaw=2.6, tail=4, flow=5); thru = dict(lean=4, bob=3, arm=(8, 10), wpn=52, far=(-2, 6), legs=((-7, 0), (6, 0)), ear=2, tail=2, flow=3); hurt = dict(lean=-4.5, bob=1, nod=-1, arm=(3, 9), wpn=70, far=(-5, 3), legs=((-3, 0), (6, 0)), ear=-4, shut=1, jaw=1.6, tail=-3)
    elif kind == 'cleaver':
        for q in P: q.setdefault('wpn', -36); q['arm'] = (q.get('arm', (7, 7))[0] + 1, 8)
        up = dict(lean=-2, bob=1, arm=(-7, 2), wpn=172, far=(10, 1), legs=((-6, 0), (5, 0)), ear=-1, jaw=1, flow=-2); up2 = dict(lean=-3, bob=2, arm=(-9, 1), wpn=180, far=(11, 0), legs=((-7, 0), (5, 0)), ear=-2, jaw=2, flow=-3)
        hit = dict(lean=5.5, bob=2, arm=(12, 1), wpn=0, far=(-6, 4), legs=((-9, 0), (7, 0)), ear=3, jaw=2.4, tail=3, flow=7); thru = dict(lean=4, bob=2, arm=(9, 8), wpn=34, far=(-4, 6), legs=((-7, 0), (6, 0)), ear=2, tail=2, flow=4); hurt = dict(lean=-4, bob=1, nod=-1, arm=(2, 10), wpn=62, far=(-6, 2), legs=((-3, 0), (6, 0)), ear=-3, shut=1, jaw=1.4, tail=-3, flow=-3)
    else:
        for i, q in enumerate(P): q['far'] = (9, 5); q['wpn'] = 8; q['arm'] = (4 + (i % 2), 9)
        up = dict(lean=-1, bob=.4, far=(12, -.6), wpn=0, arm=(3, -1), draw=4, legs=((-5, 0), (4, 0)), ear=0); up2 = dict(lean=-1.6, bob=.8, far=(12.4, -1), wpn=0, arm=(-.6, -1.4), draw=8, legs=((-6, 0), (5, 0)), ear=-1)
        hit = dict(lean=.6, bob=.6, far=(12.4, -1), wpn=0, arm=(-5, -2.4), legs=((-6, 0), (5, 0)), ear=2, jaw=1, tail=2); thru = dict(lean=0, far=(10.5, 2), wpn=4, arm=(-3, 4), legs=((-5, 0), (4, 0)), ear=1, tail=1); hurt = dict(lean=-4.4, bob=1, nod=-1, far=(6, 7), wpn=30, arm=(-4, 5), legs=((-3, 0), (6, 0)), ear=-4, shut=1, jaw=1.6, tail=-3)
    return P + [up, hit, hurt, up2, thru]


def hornet(p):
    """A blight hornet the size of a cat: a long banded belly that curls under to its sting, a waist you could snap, green eyes, a blur of wing."""
    f = Fig(64, 8, 9); b = p.get('bob', 0); c = p.get('curl', 0); t = p.get('tilt', 0); x, y = 25 + p.get('dx', 0), 22 + b; YL = 'petal_yellow'; BK = ['ink:0', 'ink:1', 'cloth_black:2', 'cloth_black:3', 'cloth_gray:3']; w = p.get('wing', 0)
    def wing(dx, a, r, far): f.plate([(x + dx, y - 5)] + [pol((x + dx, y - 5), a + d, l) for d, l in ((-20, r * .7), (-9, r), (6, r * .94), (22, r * .6))], ['ice:1', 'ice:2', 'ice:3', 'ice:4', 'foam:2'] if not far else ['ice:0', 'ice:1', 'ice:1', 'ice:2', 'ice:3'], n=(-.2, -.4), curve=.4); f.line((x + dx, y - 5), pol((x + dx, y - 5), a - 4, r * .85), 'ice:1')
    wing(1, (-60, -105, -150, -118)[w], 17, True)
    for i, (dx, l) in enumerate(((-2, 0), (2, 1), (6, 0))): q = (x + dx, y + 4); k = (q[0] - 3 + i, q[1] + 6 + l); f.limb(q, k, 1.0, .8, BK); f.limb(k, (k[0] - 2, k[1] + 4), .8, .6, 'petal_yellow')
    P = [(x - 5, y + 1)]; a = 150 + t
    for i in range(6): P.append(pol(P[-1], a, 4.0 - i * .16)); a -= 13 + c * 7
    for i in range(6, -1, -1):
        if i < len(P): f.ball(P[i], (3.2, 5.0, 5.7, 5.4, 4.5, 3.4, 2.2)[i], (3.0, 4.7, 5.4, 5.1, 4.2, 3.1, 2.0)[i], YL if i % 2 else BK, bias=.05)
    s = pol(P[-1], a + 13, 6); f.limb(P[-1], s, 1.2, .4, 'cloth_red'); f.px(*s, 'magic_green:-1', False)
    f.ball((x, y), 5.8, 5.4, BK); f.ball((x - .6, y - 2.4), 4.2, 2.6, YL, bias=.1); hx, hy = x + 8.4 + t * .04, y - 1.4 + t * .08
    f.ball((hx, hy), 4.8, 4.5, YL); f.ball((hx + 1.6, hy - 1), 2.5, 3.0, 'magic_green', bias=.05); f.px(hx + 1, hy - 2.4, 'petal_white:-1'); f.limb((hx + 2, hy + 3), (hx + 4.6, hy + 4.6 + p.get('jaw', 0)), 1.2, .6, 'bark_dark'); f.line((hx + 1, hy - 4), (hx + 5, hy - 8), 'ink:1', False); f.line((hx + 5, hy - 8), (hx + 8, hy - 7), 'ink:1', False)
    wing(-1, (-72, -118, -160, -130)[w], 18, False); return f.done()
def hornetf(back, w):
    f = Fig(64, 8, 9); x, y = 24, 21 + w; YL = 'petal_yellow'; BK = ['ink:0', 'ink:1', 'cloth_black:2', 'cloth_black:3', 'cloth_gray:3']
    for s in (-1, 1): a = -90 + s * (52 + w * 26); f.plate([(x + s * 2, y - 3)] + [pol((x + s * 2, y - 3), a + d, l) for d, l in ((-22, 11), (-8, 17), (8, 17), (22, 11))], ['ice:1', 'ice:2', 'ice:3', 'ice:4', 'foam:2'], n=(s * -.2, -.4), curve=.4); [f.limb((x + s * 3, y + 3 + i * 2), (x + s * (7 + i), y + 8 + i * 2), .9, .6, BK) for i in (0, 1)]
    R = [(y + 5, 4.6), (y + 8, 5.0), (y + 11, 4.6), (y + 14, 3.6), (y + 17, 2.4)]
    for i, (yy, r) in reversed(list(enumerate(R))): f.ball((x, yy), r, r * .8, BK if i % 2 else YL)
    f.limb((x, y + 18), (x, y + 22), 1.0, .4, 'cloth_red'); f.ball((x, y), 5.6, 5.2, BK); f.ball((x, y - 1.6), 4.2, 2.6, YL)
    if not back:
        f.ball((x, y - 1), 5.4, 4.6, YL); [f.ball((x + s * 3, y - 1.8), 2.3, 2.9, 'magic_green') for s in (-1, 1)]; [f.px(x + s * 3 - 1, y - 3.4, 'petal_white:-1') for s in (-1, 1)]; [f.limb((x + s * 1.4, y + 2.6), (x + s * .6, y + 5.4), 1, .6, 'bark_dark') for s in (-1, 1)]
    for s in (-1, 1): f.line((x + s * 2, y - 5), (x + s * 5, y - 10), 'ink:1', False)
    return f.done()
def hornets():
    F = [hornet(dict(wing=0)), hornet(dict(wing=2, bob=1))] + [hornet(dict(wing=(0, 2, 1, 3)[i], bob=(0, -1, 0, 1)[i], tilt=6)) for i in range(4)]
    # 1.22.0: it draws its tail up behind it, and swings it under and forward to sting (it curled up in both, and nothing of it reached you)
    F += [hornet(dict(wing=1, bob=-1, curl=-1.7, tilt=14, dx=-2)), hornet(dict(wing=3, bob=-4, curl=.55, tilt=-52, dx=1, jaw=1)), hornet(dict(wing=0, bob=-1, curl=-.4, tilt=22, dx=-3, jaw=1)), hornet(dict(wing=2, bob=1, curl=-2.7, tilt=30, dx=0)), hornet(dict(wing=1, bob=-2, curl=.8, tilt=-34, dx=1))]
    return F + [hornetf(False, 0), hornetf(False, 1), hornetf(True, 0), hornetf(True, 1)]


def slime_king():
    """The Slime King keeps his face, crown and stuck swords; his weight now pools: fat lobes of jelly spread along his foot, lit wet on top, and
    a string of drops runs down off his lip. Painted over art101_slime.py's sheet, form by form, in each form's own colours."""
    import os; path = ROOT + 'assets/creatures/boss_king_slime.png'; keep = '/tmp/scn/king_before.png'
    if not os.path.exists(keep): Image.open(path).save(keep)
    im = np.array(Image.open(keep).convert('RGBA')); S = 144; out = im.copy()
    for row in range(im.shape[0] // S):
        ref = im[row * S:(row + 1) * S, 0:S]; q0 = ref[int(S * .52):S - 5, int(S * .16):int(S * .62)]; px_ = q0[q0[..., 3] > 0][:, :3]; q1 = ref[int(S * .40):int(S * .75), int(S * .2):int(S * .4)]; px_ = np.vstack([px_, q1[q1[..., 3] > 0][:, :3]])
        u, c = np.unique(px_, axis=0, return_counts=True); dom = u[np.argmax(c * (u.max(1).astype(int) - u.min(1) > 20))].astype(float); un = u / np.maximum(1, np.linalg.norm(u.astype(float), axis=1))[:, None]; u = u[(c > 90) & (un @ (dom / np.linalg.norm(dom)) > .955)]; u = u[np.argsort(u.astype(float) @ (.3, .59, .11))]; pick = lambda k: tuple(int(v) for v in u[min(len(u) - 1, int(round(k * (len(u) - 1))))]); cols = [pick(0), pick(.3), pick(.55), pick(.8), pick(1)]
        for fr in range(im.shape[1] // S):
            t = im[row * S:(row + 1) * S, fr * S:(fr + 1) * S]; al = t[..., 3] > 0; ys, xs = np.where(al[-26:]); g = int(np.where(al.any(1))[0].max()); x0, x1 = np.where(al[g - 6])[0][[0, -1]]; f = Fig(S); w = x1 - x0; r = np.random.RandomState(9); ph = fr * 1.3
            n = 9
            for i in list(range(0, n, 2)) + list(range(1, n, 2)):
                k = i / (n - 1); X = x0 - 1 + k * (w + 2); rx = 9.5 + 3 * math.sin(i * 2.4 + ph * .5) * .5 + (2.5 if i in (0, n - 1) else 0); ry = 5.4 + 1.5 * math.sin(i * 1.7 + ph) + (0 if i in (0, n - 1) else 1.2); f.ball((X, g + 1.4), rx, ry, cols, bias=-.16, cut=lambda x, y: y < .6)
                f.im[min(S - 1, int(g + 4 + 1.4 - ry + 2)) + 0, int(X + 4 - rx * .45):int(X + 4 + 1)] = np.where(f.a[min(S - 1, int(g + 4 + 1.4 - ry + 2)), int(X + 4 - rx * .45):int(X + 4 + 1)][:, None], pal_near((235, 252, 240)), f.im[min(S - 1, int(g + 4 + 1.4 - ry + 2)), int(X + 4 - rx * .45):int(X + 4 + 1)])
            lip = f.done(); m = lip[..., 3] > 0; q = out[row * S:(row + 1) * S, fr * S:(fr + 1) * S]; q[m] = lip[m]
    Image.fromarray(out).save(path); Image.fromarray(out[:S, :S * 9]).save('/tmp/scn/king_after.png'); print('slime king', out.shape)


S5 = ['skin_goblin:%d' % i for i in range(5)] if len(RAMPS['skin_goblin']) >= 5 else 'skin_goblin'
def cast():
    dim = lambda n: [('%s:%d' % (n, max(0, round(i * (len(RAMPS[n]) - 1) / 4) - 1))) for i in range(5)]
    base = dict(skin='skin_goblin', skin_far=dim('skin_goblin'), k=1.0)
    A = dict(base, tunic='straw', sleeve='straw', sleeve_far=dim('straw'), pants='leather', pants_far=dim('leather'), boot='bark_dark', boot_far=dim('bark_dark'), hat=hood, hatf=hoodf, weapon='club', ox=-1)
    B = dict(base, tunic='cloth_brown', sleeve='cloth_white', sleeve_far=dim('cloth_white'), pants='cloth_navy', pants_far=dim('cloth_navy'), boot='leather', boot_far=dim('leather'), hat=cap, hatf=capf, weapon='bow', quiver=True, ox=-2)
    C = dict(base, k=1.26, skin='skin_hobgoblin', skin_far=dim('skin_hobgoblin'), tunic='leather', sleeve='iron', sleeve_far=dim('iron'), pants='cloth_navy', pants_far=dim('cloth_navy'), boot='iron', boot_far=dim('iron'), hat=helm, hatf=helmf, weapon='cleaver', cape='cloth_red', pauldron=True, ox=-2)
    one = lambda o, kd: ([goblin(p, o) for p in poses(kd)] + [front(o, False, -1), front(o, False, 1, .6), front(o, True, -1), front(o, True, 1, .6)])
    return [lambda o=o, kd=kd: one(o, kd) for o, kd in ((A, 'club'), (B, 'bow'), (C, 'cleaver'))]


if __name__ == '__main__':
    F = cast() + [hornets]; look([d() for d in F], '/tmp/scn/meadow_foes.png', 4)
    if 'install' in sys.argv:
        slime_king()
        for n, fr in zip(('foe_poacher', 'foe_snarer', 'foe_poacher_captain', 'foe_hornet'), F):
            if n in ('foe_snarer', 'foe_hornet'): install(n, fr)      # the other two are drawn on the wider kit now (art171_folk.py)
