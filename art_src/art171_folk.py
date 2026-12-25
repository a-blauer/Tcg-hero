# 1.7.0: the two-legged enemies of the other eleven zones, drawn on the body made for Greenmeadow's goblins (art170_kit2.py). One body, many
# people: a build, a skin, a kind of head, clothes or a robe, something on the head, something in the hand, and a way of moving that suits it.
#   python3 art171_folk.py [names]            install them (all, or the ones named)
#   python3 art171_folk.py view [names]       only a preview: /tmp/folk.png
import math, sys
from art170_kit2 import *
W = 80; G = 62      # drawn on a floor 62 down in a 64 px square, set in the middle of a frame 80 wide so that a long reach is never cut off
OX, OY = 8, 16
def sk(n): return ['%s:%d' % (n, i) for i in (0, 1, 2, 3, 4)]
def far(r): r = r if isinstance(r, list) else [r + ':%d' % i for i in range(5)]; return [r[0], r[0], r[1], r[2], r[2]]
def dk(o, i=0): return o['skin'][i]

# ------------------------------------------------------------------ what is held: h the hand, a the way it points
FL = [1]      # an edge is always on the +s side: the side a swing leads with (ahead when the thing points up, below when it points ahead). Seen from the front it is turned over, so the edge faces away from the body
FS = [1.0]     # 1.17.0: how much of its length is seen: a weapon pointed at us, or away, is foreshortened
def _u(h, a): return lambda d, s: pol(pol(h, a, d * FS[0]), a + 90, s * FL[0])
def club(f, h, a, o):
    u = _u(h, a); f.limb(u(-3, 0), u(13, 0), 1.3, 3.7, o.get('wm', 'wood')); f.limb(u(9, 0), u(13, 0), 3.2, 4.0, o.get('wh', 'wood_dark'), bias=.12)
    for d, s in ((9, 1), (12, -1), (14, .4)): f.line(u(d, 3.4 * s), u(d, 5.4 * s), 'steel:4', False)
def bone(f, h, a, o): u = _u(h, a); f.limb(u(-4, 0), u(12, 0), 1.6, 2.0, 'marble'); [f.ball(u(d, s), 2.4, 2.2, 'marble') for d, s in ((13, -1.8), (13, 1.8), (-4, -1.3), (-4, 1.3))]
def axe(f, h, a, o): u = _u(h, a); f.limb(u(-5, 0), u(15, 0), 1.2, 1.2, 'wood'); f.plate([u(8, 1), u(5.6, 8), u(11, 9.6), u(17.4, 8), u(15, 1)], o.get('wm', 'steel'), n=(-.2, -.35), curve=.4); f.line(u(6, 8), u(11, 9.2), 'steel:5'); f.line(u(11, 9.2), u(17, 8), 'steel:5'); f.plate([u(9, -1), u(11.4, -4), u(14, -1)], o.get('wm', 'steel'))
def hammer(f, h, a, o): u = _u(h, a); f.limb(u(-5, 0), u(13, 0), 1.3, 1.3, 'wood_dark'); f.plate([u(10, -6), u(10, 6), u(17, 6), u(17, -6)], o.get('wm', 'iron'), n=(-.15, -.3), curve=.5); f.line(u(10, -4), u(17, -4), o.get('wg', 'fire:3')); f.line(u(10, 4), u(17, 4), o.get('wg', 'fire:3'))
def pick(f, h, a, o): u = _u(h, a); f.limb(u(-5, 0), u(14, 0), 1.2, 1.2, 'wood'); f.plate([u(12, 0), u(9, -9), u(14, -5), u(16, 0), u(14, 5), u(9, 9)], 'steel', n=(-.2, -.3), curve=.4)
def sword(f, h, a, o):
    u = _u(h, a); c = o.get('curve_w', 2.2); f.limb(u(-4, 0), u(1, 0), 1.2, 1.2, 'leather')
    f.plate([u(3, -1.5), u(12, -1.7 - c * .3), u(20, -c - .6), u(22, -c), u(14, 1.9 - c * .4), u(3, 1.7)], o.get('wm', 'steel'), n=(-.2, -.35), curve=.4); f.line(u(4, 1), u(15, 1.4 - c * .4), o.get('wl', 'steel:5')); f.line(u(2, -2.6), u(2, 2.6), 'gold:3', False); f.line(u(3, -2), u(3, 2), 'gold:2', False)
def cleaver(f, h, a, o):
    u = _u(h, a); f.limb(u(-4, 0), u(1, 0), 1.2, 1.2, 'leather'); f.plate([u(3, -1.8), u(18, -3.8), u(21, -1), u(17, 3.8), u(11, 2.8), u(3, 1.8)], 'steel', n=(-.2, -.35), curve=.5); f.line(u(4, 1.4), u(16, 2.9), 'steel:5'); f.line(u(2, -3), u(2, 3), 'gold:3', False); f.px(*u(13, 0), 'steel:0'); f.px(*u(14, 0), 'steel:0')
def dagger(f, h, a, o): u = _u(h, a); f.limb(u(-3, 0), u(1, 0), 1.1, 1.1, 'leather'); f.plate([u(2, -1.7), u(10, -1.2), u(13, 0), u(10, 1.4), u(2, 1.7)], o.get('wm', 'steel'), n=(-.2, -.35), curve=.4); f.line(u(2, -2.4), u(2, 2.4), 'brass:3', False)
def spear(f, h, a, o):
    u = _u(h, a); f.limb(u(-12, 0), u(16, 0), 1.0, 1.0, o.get('ws', 'wood')); f.plate([u(14, -2.8), u(20, -1.6), u(25, 0), u(20, 1.8), u(14, 3)], o.get('wm', 'steel'), n=(-.2, -.35), curve=.4); f.line(u(15, 0), u(22, 0), 'steel:5')
    if o.get('barb'): f.plate([u(15, -2), u(11, -5), u(17, -2)], o.get('wm', 'steel')); f.plate([u(15, 2), u(11, 5), u(17, 2)], o.get('wm', 'steel'))
    else: f.line(u(13, -1.4), u(13, 1.6), 'cloth_red:3'); f.line(u(12, 1), u(9, 4), 'cloth_red:2', False)
def staff(f, h, a, o):
    u = _u(h, a); f.limb(u(-14, 0), u(12, 0), 1.2, 1.3, o.get('ws', 'wood_dark')); c = o.get('orb', 'magic_green'); k = o.get('head_w', 'orb')
    if k == 'orb': f.limb(u(11, 0), u(15, -4), 1.2, .8, o.get('ws', 'wood_dark')); f.limb(u(11, 0), u(15, 4), 1.2, .8, o.get('ws', 'wood_dark')); f.ball(u(16, 0), 3.2, 3.2, c, bias=.1); f.px(*u(17, -1), 'petal_white:4')
    elif k == 'skull': f.ball(u(15, 0), 3.8, 3.4, 'marble'); [f.px(*u(15, s), c + ':4') for s in (-1.6, 1.2)]; f.line(u(12, -2), u(12, 2), 'marble:0')
    elif k == 'crystal': f.plate([u(11, -2.4), u(16, -3.4), u(22, 0), u(16, 3), u(11, 2.4)], c, n=(-.2, -.3), curve=.5); f.line(u(12, -.6), u(20, -.4), c + ':4')
    elif k == 'fire': [f.plate([u(10, -3.4 * z), u(15, -4 * z), u(21 * (.7 + .3 * z), .8), u(15, 3.6 * z), u(10, 3 * z)], ['fire:%d' % i] * 5, edge=False) for z, i in ((1, 2), (.68, 3), (.36, 4))]; f.limb(u(8, -3), u(8, 3), 1.2, 1.2, 'brass')
    elif k == 'cage': f.limb(u(11, 0), u(13, 5), 1, 1, o.get('ws', 'wood_dark')); q = u(13, 5); f.ball((q[0], q[1] + 4), 3, 3.4, c, bias=.1); f.line((q[0] - 3, q[1] + 1), (q[0] + 3, q[1] + 1), 'iron:3', False); f.line((q[0], q[1] + 1), (q[0], q[1] + 7), 'iron:2')
def scythe(f, h, a, o): u = _u(h, a); n = 1.0 if o.get('big') else .72; f.limb(u(-13 * n, 0), u(15 * n, 0), 1.2, 1.2, 'wood'); f.plate([u(13.4 * n, -1.6), u(17 * n, 2), u(16 * n, 10 * n), u(8 * n, 18 * n), u(11.6 * n, 9.4 * n), u(12 * n, 1.6)], o.get('wm', 'steel'), n=(-.2, -.35), curve=.4); f.line(u(12.4 * n, 3), u(11.8 * n, 9.4 * n), 'steel:5'); f.line(u(11.8 * n, 9.4 * n), u(8.6 * n, 16.6 * n), 'steel:5')      # the blade runs forward from the top of the shaft and hooks down; its inner side cuts
def shovel(f, h, a, o): u = _u(h, a); f.limb(u(-10, 0), u(12, 0), 1.2, 1.2, 'wood'); f.plate([u(11, -3.4), u(17, -4), u(22, 0), u(17, 4), u(11, 3.4)], 'iron', n=(-.2, -.35), curve=.5)
def claws(f, h, a, o): [f.line(pol(h, a + d, 2), pol(h, a + d, 6), 'petal_white:3', False) for d in (-32, 0, 32)]
HELD = dict(club=club, bone=bone, axe=axe, hammer=hammer, pick=pick, sword=sword, dagger=dagger, spear=spear, staff=staff, scythe=scythe, shovel=shovel, claws=claws, cleaver=cleaver)
TWO = dict(spear=8, scythe=-6, shovel=7, pick=-4, hammer=-4, axe=-4, staff=-6)      # held in both hands: how far along the shaft from the near hand the other one is
WAY = dict(cleaver='sweep', club='chop', bone='chop', axe='chop', hammer='chop', pick='chop', sword='sweep', scythe='chop', shovel='chop', dagger='stab', claws='stab', spear='thrust', staff='cast')

# ------------------------------------------------------------------ what is worn on the head. s: seen from the side (0), the front (1) or behind (2)
def hood(f, h, q, p, o, s):
    x, y = h; c = o['hc']; t = p.get('tail', 0)
    if s == 0:
        f.plate([(x - 6.5 * q, y + 3), (x - 8.6 * q, y - 2), (x - 6.4 * q, y - 7.2 * q), (x + 1, y - 9 * q), (x + 6.6 * q, y - 5.8 * q), (x + 7.8 * q, y - 2.8 * q), (x + 2, y - 3.8 * q), (x - 1.6 * q, y - 1.6 * q), (x - 2.6 * q, y + 3.6 * q)], c, n=(-.1, -.2), curve=.75)
        f.plate([(x - 5 * q, y - 7 * q), (x - 10 * q, y - 8.5 * q + t), (x - 13 * q, y - 5.5 * q + t * 1.5), (x - 8 * q, y - 4 * q)], c, n=(-.3, -.2))
    else: lo = 5 if s == 2 else -1.8; f.plate([(x - 8.6 * q, y + 2.6), (x - 8.2 * q, y - 5 * q), (x - 3 * q, y - 9.2 * q), (x + 3 * q, y - 9.2 * q), (x + 8.2 * q, y - 5 * q), (x + 8.6 * q, y + 2.6), (x + 6 * q, y + lo), (x, y + lo - (0 if s == 2 else 1.4)), (x - 6 * q, y + lo)], c, n=(0, -.15), curve=.75)
    if o.get('hrim') and s != 2: f.line((x + 1 * q if s == 0 else x - 5 * q, y - 4 * q), (x + 7 * q if s == 0 else x + 5 * q, y - 3.2 * q), o['hrim'])
def bandana(f, h, q, p, o, s):
    x, y = h; c = o['hc']; t = p.get('tail', 0); f.ball((x - .4, y - 3.4 * q), 7.8 * q, 5 * q, c, cut=lambda u, v: v < (4 if s == 2 else .8)); f.line((x - 7 * q, y - 3 * q), (x + 7 * q, y - 3.4 * q), o['hrim'] if o.get('hrim') else (c + ':1' if isinstance(c, str) else c[1]))
    if s != 1: z = -7 * q if s == 0 else 0; f.plate([(x + z, y - 3 * q), (x + z - 6 * q, y - 3 + t), (x + z - 7 * q, y + 1 + t), (x + z - 3 * q, y - .4), (x + z - 4 * q, y + 4 + t), (x + z, y)], c, n=(-.3, 0))
def turban(f, h, q, p, o, s):
    x, y = h; c = o['hc']; f.ball((x - .8, y - 5 * q), 8.4 * q, 5.2 * q, c); [f.line((x - 7 * q, y - (3 + i * 2.4) * q), (x + 5 * q, y - (5.4 + i * 2) * q), 'cloth_gray:3') for i in range(3)]
    if s != 2: g = x + (4.6 * q if s == 0 else 0); f.ball((g, y - 5 * q), 1.8, 1.8, 'berry'); f.plate([(g - 1, y - 7 * q), (g - 3, y - 14 * q), (g + 1.4, y - 12 * q), (g + 1, y - 7 * q)], o.get('plume', 'cloth_teal'))
    if s != 1: f.plate([(x - 6 * q, y - 4 * q), (x - 10 * q, y + 1 + p.get('tail', 0)), (x - 9 * q, y + 7 + p.get('tail', 0)), (x - 5 * q, y + 1)] if s == 0 else [(x - 4, y - 3), (x + 4, y - 3), (x + 3, y + 7), (x - 3, y + 6)], c, n=(-.2, 0))
def pointy(f, h, q, p, o, s):
    x, y = h; c = o['hc']; t = p.get('tail', 0); f.plate([(x - 6 * q, y - 4 * q), (x - 4 * q, y - 11 * q), (x - 8 * q, y - 17 * q + t), (x - 11 * q, y - 16 * q + t * 1.6), (x - 5 * q, y - 19 * q + t * .6), (x + 2 * q, y - 12 * q), (x + 6 * q, y - 4 * q)], c, n=(-.1, -.2), curve=.7); f.ball((x, y - 4 * q), 12 * q, 2.6 * q, c, bias=.05); f.line((x - 5.6 * q, y - 6 * q), (x + 5.4 * q, y - 6 * q), o.get('hrim', 'gold:3')); f.line((x - 5.8 * q, y - 5 * q), (x + 5.8 * q, y - 5 * q), o.get('hrim', 'gold:3'))
def straw(f, h, q, p, o, s): x, y = h; f.ball((x - .6, y - 6 * q), 6 * q, 4.6 * q, 'straw'); f.ball((x, y - 3.8 * q), 12.4 * q, 2.7 * q, 'straw', bias=.06); f.line((x - 5.6 * q, y - 5 * q), (x + 5 * q, y - 5 * q), o.get('hrim', 'cloth_red:2')); [f.line((x + d * q, y - 4.6 * q), (x + (d + 2) * q, y - 3 * q), 'straw:1') for d in (-9, -4, 2, 7)]
def tricorn(f, h, q, p, o, s): x, y = h; c = o['hc']; f.ball((x - .6, y - 5 * q), 6.6 * q, 4.2 * q, c); f.plate([(x - 12 * q, y - 7 * q), (x - 5 * q, y - 5.4 * q), (x + 5 * q, y - 6 * q), (x + 11.6 * q, y - 8 * q), (x + 9 * q, y - 3.2 * q), (x, y - 2.2 * q), (x - 9 * q, y - 2.8 * q)], c, n=(0, -.25)); f.line((x - 11 * q, y - 7 * q), (x - 5 * q, y - 5.4 * q), 'gold:3'); f.line((x - 5 * q, y - 5.4 * q), (x + 5 * q, y - 6 * q), 'gold:3'); f.line((x + 5 * q, y - 6 * q), (x + 11 * q, y - 8 * q), 'gold:3'); s != 2 and (f.ball((x + (2 if s == 0 else 0), y - 4.2 * q), 1.8, 1.6, 'marble'))
def helm(f, h, q, p, o, s):
    x, y = h; c = o.get('hc', 'steel'); f.ball((x - .6, y - 3 * q), 8 * q, 6.6 * q, c, cut=lambda u, v: v < (5 if s == 2 else 1.2)); s != 2 and f.line((x - 7.6 * q, y - 2 * q), (x + 6.8 * q, y - 2.4 * q), o.get('hrim', 'gold:3'))
    if o.get('horns'):
        for z in ((-1, 1) if s else (-1, 1)):
            a = (x + (z * 6.6 * q if s else z * 3 - 1), y - 5.6 * q); f.limb(a, (a[0] + z * 5 * q, a[1] - 3 * q), 2.2 * q, 1.7 * q, 'marble'); f.limb((a[0] + z * 5 * q, a[1] - 3 * q), (a[0] + z * 6 * q, a[1] - 9 * q), 1.7 * q, .6, 'marble')
    if o.get('plume'): t = p.get('tail', 0); f.plate([(x - 3, y - 8.6 * q), (x + 4, y - 9.6 * q), (x + 1, y - 14 * q), (x - 6 * q, y - 14 * q), (x - 11 * q, y - 8 * q + t), (x - 12 * q, y - 2 * q + t * 1.6), (x - 8 * q, y - 6 * q)] if s == 0 else [(x - 2.6 * q, y - 8 * q), (x - 3.4 * q, y - 14 * q), (x, y - 16 * q), (x + 3.4 * q, y - 14 * q), (x + 2.6 * q, y - 8 * q)], o['plume'], n=(-.2, -.25))
def cap(f, h, q, p, o, s):
    """A mushroom, grown in place of a hat."""
    x, y = h; c = o['hc']; f.ball((x - .4, y - 3.4 * q), 11.6 * q, 8.4 * q, c, cut=lambda u, v: v < .6); f.line((x - 11 * q, y - 2.6 * q), (x + 10.4 * q, y - 2.6 * q), 'cloth_white:1')
    for a, b in ((-6, -5.4), (-1, -8.4), (4.4, -5.6), (8, -3.4), (-9, -3)): f.ball((x + a * q, y + b * q - .6), 1.5 * q, 1.1 * q, 'cloth_white', edge=False)
def crown(f, h, q, p, o, s): x, y = h; c = o.get('hc', 'gold'); f.plate([(x - 7 * q, y - 3 * q), (x - 8 * q, y - 11 * q), (x - 4.4 * q, y - 7 * q), (x - .6, y - 13 * q), (x + 3.4 * q, y - 7 * q), (x + 7 * q, y - 11 * q), (x + 6.6 * q, y - 3.4 * q)], c, n=(-.05, -.2), curve=.6); f.line((x - 7 * q, y - 3.4 * q), (x + 6.4 * q, y - 3.8 * q), (c if isinstance(c, str) else 'gold') + ':1'); s != 2 and f.ball((x + (2 if s == 0 else 0), y - 5.4 * q), 1.5, 1.5, o.get('gem', 'berry'))
def lamp(f, h, q, p, o, s): helm(f, h, q, p, o, s); x, y = h; s != 2 and (f.ball((x + (6 * q if s == 0 else 0), y - 5 * q), 2.4, 2.4, 'magic_gold', bias=.2), f.px(x + (6 * q if s == 0 else 0), y - 5 * q, 'petal_white:4'))
def flames(f, h, q, p, o, s):
    x, y = h; t = p.get('tail', 0)
    for z, i in ((1, 1), (.8, 2), (.55, 3), (.3, 4)): f.plate([(x - 7 * q * z, y - 3 * q), (x - 10 * q * z, y - 9 * q * z + t), (x - 5 * q * z, y - 8 * q * z), (x - 5 * q * z, y - 17 * q * z + t), (x, y - 10 * q * z), (x + 2 * q * z, y - 15 * q * z), (x + 4 * q * z, y - 8 * q * z), (x + 7 * q * z, y - 9 * q * z), (x + 6.6 * q * z, y - 3 * q)], ['fire:%d' % i] * 5, edge=False)
    f.line((x - 7 * q, y - 3 * q), (x + 6.6 * q, y - 3.4 * q), 'brass:3'); f.line((x - 7 * q, y - 2 * q), (x + 6.6 * q, y - 2.4 * q), 'brass:1')
def pelt(f, h, q, p, o, s):
    """A beast's head and hide worn as a hood."""
    x, y = h; c = o['hc']; hood(f, h, q, p, dict(o, hrim=None), s)
    for z in ((-1, 1) if s else (0, 1)): e = x + (z * 5 * q if s else -3 * q + z * 5 * q); f.plate([(e - 2.4 * q, y - 7 * q), (e - .6 * q, y - 13 * q), (e + 2.4 * q, y - 7 * q)], c, n=(-.1, -.2))
    if s != 2: z = x + (6 * q if s == 0 else 0); f.ball((z, y - 5.6 * q), 3.6 * q, 2.4 * q, c, bias=.1); f.px(z + 2 * q, y - 6 * q, 'ink:0'); [f.px(z + d, y - 3.4 * q, 'petal_white:4') for d in (-2, 0, 2)]
def topknot(f, h, q, p, o, s): x, y = h; c = o['hc']; t = p.get('tail', 0); f.ball((x - 1.4 * q, y - 4 * q), 6.6 * q, 3.8 * q, c, cut=lambda u, v: v < (3 if s == 2 else .6)); f.limb((x - 2 * q, y - 7 * q), (x - 2.4 * q, y - 10 * q), 1.6 * q, 1.8 * q, c); f.limb((x - 2.4 * q, y - 10 * q), (x - (10 if s == 0 else 4) * q, y - 8 * q + t), 2.2 * q, .9, c); f.line((x - 4 * q, y - 8.4 * q), (x, y - 8.4 * q), 'gold:3')
def none(f, h, q, p, o, s): pass
def feathers(f, h, q, p, o, s):
    x, y = h; t = p.get('tail', 0); f.line((x - 7 * q, y - 4 * q), (x + 6.6 * q, y - 4.4 * q), 'leather:3'); f.line((x - 7 * q, y - 3 * q), (x + 6.6 * q, y - 3.4 * q), 'leather:1')
    for i, a in enumerate((-150, -128, -106, -84) if s == 0 else (-130, -103, -77, -50)): b = pol((x - 1, y - 3 * q), a, 6 * q); e = pol((x - 1, y - 3 * q), a, 14.5 * q); n = pol((0, 0), a + 90, 1.9); f.plate([b, (e[0] * .5 + b[0] * .5 + n[0], e[1] * .5 + b[1] * .5 + n[1]), (e[0], e[1] + t * .4), (e[0] * .5 + b[0] * .5 - n[0], e[1] * .5 + b[1] * .5 - n[1])], o['hc'] if i % 2 else o.get('hc2', 'petal_white'))
HATS = dict(hood=hood, bandana=bandana, turban=turban, pointy=pointy, straw=straw, tricorn=tricorn, helm=helm, cap=cap, crown=crown, lamp=lamp, flames=flames, pelt=pelt, topknot=topknot, none=none, feathers=feathers)

# ------------------------------------------------------------------ heads
def eyes(f, x, y, q, o, p, two=False):
    e = o.get('eye', 'petal_yellow')
    for s in ((-1, 1) if two else (0,)):
        ex = x + s * 3.4 * q if two else x + 3 * q; f.plate([(ex - 2.2, y - 1.6), (ex + 2.4, y - .8), (ex + 2, y + 1.8), (ex - 2, y + 1.6)], [o.get('socket', dk(o))] * 5, edge=False)
        if p.get('shut'): f.line((ex - 1, y + .5), (ex + 2, y + .5), 'ink:0')
        else: f.px(ex - .5, y, e + ':4'); f.px(ex + .5, y, e + ':4'); f.px(ex - .5, y + 1, e + ':2'); f.px(ex + .5, y + 1, o.get('pupil', 'cloth_red:1'))
def ears(f, x, y, q, o, p, s, side):
    k = o.get('ear', 1.0); e = p.get('ear', 0)
    if not k: return
    if side: f.plate([(x - 2.2 * q, y - 2.6 * q), (x - (2 + 8 * k) * q, y - 6 * q + e), (x - (2 + 13 * k) * q, y - 5.4 * q + e * 1.6), (x - (2 + 7.5 * k) * q, y - 1 * q + e * .8), (x - 2.6 * q, y + 2.2 * q)], o['skin'], n=(-.2, -.3), curve=.5); f.line((x - 3.4 * q, y - .6), (x - (2 + 8 * k) * q, y - 3.6 * q + e), dk(o, 1))
    else:
        for z in (-1, 1): f.plate([(x + z * 5 * q, y - 3 * q), (x + z * (5 + 7 * k) * q, y - 5.6 * q), (x + z * (5 + 12 * k) * q, y - 5 * q), (x + z * (5 + 6.6 * k) * q, y - .2), (x + z * 5.4 * q, y + 2.4 * q)], o['skin'], n=(z * .15, -.3), curve=.5); f.line((x + z * 7 * q, y - .8), (x + z * (5 + 8 * k) * q, y - 3.6 * q), dk(o, 1))
def mouth(f, x, m, q, o, p):
    j = p.get('jaw', 0)
    if j: f.plate([(x + 1.5 * q, m - 1), (x + 8 * q, m - 1), (x + 7 * q, m + 1.6 + j), (x + 3 * q, m + 1.2 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:1'], edge=False); f.line((x + 3 * q, m - 1), (x + 7 * q, m - 1), 'petal_white:2')
    else: f.line((x + 1 * q, m + .4), (x + 7.4 * q, m - .6), dk(o))
def head(f, hd, q, p, o):
    x, y = hd; sk_ = o['skin']; k = o.get('face', 'goblin'); m = y + 3.4 * q
    if k == 'skull':
        f.ball((x + 2.6 * q, y + 4 * q), 4.6 * q, 2.8 * q, sk_, bias=-.1); f.ball((x, y - .8 * q), 7.6 * q, 6.6 * q, sk_); f.ball((x + 3.2 * q, y - .4 * q), 2.4 * q, 2.4 * q, 'ink', edge=False); f.px(x + 3.4 * q, y - .4, o.get('eye', 'magic_teal') + ':3'); f.px(x + 4.4 * q, y - .4, o.get('eye', 'magic_teal') + ':4'); f.px(x + 7 * q, y + 1.6 * q, 'ink:0'); f.px(x + 6 * q, y + 1.6 * q, 'ink:0')
        [f.px(x + (1 + i * 1.8) * q, m + .6, 'ink:0') for i in range(4)]; f.line((x + 1 * q, m + (1.6 if not p.get('jaw') else 2.6)), (x + 6.6 * q, m + (1.4 if not p.get('jaw') else 2.4)), 'ink:0'); f.line((x - 3 * q, y - 5 * q), (x - 1 * q, y - 2 * q), dk(o, 0))
    elif k == 'sack':
        f.ball((x, y), 7.6 * q, 7 * q, sk_); f.line((x - 5 * q, y + 5.4 * q), (x + 5 * q, y + 5.6 * q), 'cloth_brown:1'); [f.line((x + d * q, y + 6 * q), (x + (d - 1.5) * q, y + 9 * q), 'straw:%d' % (3 if d % 2 else 2), False) for d in (-5, -3, -1, 1, 3, 5)]
        f.plate([(x + 1.6 * q, y - 2.4 * q), (x + 5 * q, y - 1.6 * q), (x + 3.4 * q, y + 1.2 * q)], ['ink:0'] * 5, edge=False); f.px(x + 3.4 * q, y - 1, o.get('eye', 'fire') + ':3'); f.line((x + .6 * q, y + 3 * q), (x + 6.6 * q, y + 2 * q), 'ink:1'); [f.line((x + (1.6 + i * 1.8) * q, y + (1.8 - i * .3) * q), (x + (1.6 + i * 1.8) * q, y + (4 - i * .3) * q), 'ink:1') for i in range(3)]; f.line((x - 5 * q, y - 3 * q), (x - 2 * q, y + 1), dk(o, 1))
    elif k == 'lizard':
        f.limb((x + 1 * q, y + 1.6 * q), (x + 10 * q, y + 3 * q), 4.2 * q, 2.4 * q, o.get('belly', sk_), bias=-.1); j = p.get('jaw', 0)
        if j: f.plate([(x + 3 * q, y + 2), (x + 12 * q, y + 1.4), (x + 11 * q, y + 3 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:1', 'cloth_red:1'], edge=False)
        f.ball((x - .6, y - 1 * q), 6.8 * q, 5.8 * q, sk_); f.limb((x + 2 * q, y - .6 * q), (x + 11 * q, y + .8 * q), 4.0 * q, 2.3 * q, sk_, bias=.06); f.px(x + 12 * q, y - .4, 'ink:0'); f.line((x + 3 * q, y + 2.8 * q), (x + 11.6 * q, y + 2.4 * q), dk(o)); [f.px(x + (5 + i * 2) * q, y + 3.4 * q, 'petal_white:4') for i in range(3)]
        for i in range(4): t = p.get('ear', 0); f.plate([(x + (1 - i * 2.8) * q, y - (6 - i * .9) * q), (x - (2 + i * 3.4) * q, y - (11 - i * 1.6) * q + t * .5), (x - (2.2 + i * 2.8) * q, y - (4.4 - i * 1.1) * q)], o.get('crest', 'cloth_orange'), n=(-.2, -.2))
        eyes(f, x + .6 * q, y - 2 * q, q, o, p)
    else:
        big = k == 'troll'; f.ball((x + 2.4 * q, y + 3.4 * q), (6.8 if big else 6.0) * q, (4.4 if big else 3.7) * q, sk_, bias=-.12); f.ball((x, y - .6 * q), 7.4 * q, 6.3 * q, sk_); mouth(f, x, m, q, o, p)
        if big: [f.limb((x + d * q, m + .6), (x + (d + .6) * q, m - 4.4 * q), 1.2 * q, .5, 'marble') for d in (3, 7)]
        else: f.px(x + 5 * q, m - 1, 'petal_white:4'); f.px(x + 5 * q, m - 2, 'petal_white:4')
        n = o.get('nose', 1.0); f.limb((x + 5.6 * q, y - .6 * q), (x + (5.6 + 4.8 * n) * q, y + (1 + 1.6 * n) * q), 2.1 * q, (2.2 if big else 1.35) * q, sk_, bias=.1); eyes(f, x, y - 1.6 * q, q, o, p)
        if o.get('hair'):
            t = p.get('tail', 0); f.plate([(x + 4 * q, y - 6.4 * q), (x - 2 * q, y - 9 * q), (x - 8 * q, y - 7 * q), (x - 10.6 * q, y + t), (x - 9 * q, y + 8 * q + t), (x - 6 * q, y + 5 * q), (x - 5 * q, y + 9 * q), (x - 3 * q, y + 2 * q), (x - 2 * q, y - 3 * q)], o['hair'], n=(-.2, -.2), curve=.7)
        if o.get('beard'): f.plate([(x - 1 * q, y + 3 * q), (x + 7 * q, y + 5 * q), (x + 5 * q, y + 11 * q), (x + 2 * q, y + 9 * q), (x + 1 * q, y + 13 * q), (x - 2 * q, y + 8 * q)], o['beard'], n=(0, 0))
    if k in ('goblin', 'troll'): (HATS[o['hat']](f, hd, q, p, o, 0), ears(f, x, y, q, o, p, 0, True))
    else: HATS[o['hat']](f, hd, q, p, o, 0)
    if o.get('mask'): f.plate([(x + 1 * q, y + .6 * q), (x + 8 * q, y + .4 * q), (x + 8 * q, y + 5 * q), (x + 2 * q, y + 7 * q), (x - 1 * q, y + 4 * q)], o['mask'], n=(.1, .1))
def headf(f, hd, q, o, back, st):
    x, y = hd; sk_ = o['skin']; k = o.get('face', 'goblin'); p = {}
    if k in ('goblin', 'troll'): ears(f, x, y, q, o, p, 0, False)
    if k == 'lizard':
        f.ball((x, y - .6), 7 * q, 6.2 * q, sk_)
        if not back: f.ball((x, y + 3 * q), 4.6 * q, 3.8 * q, sk_, bias=.08); [f.px(x + z * 1.6, y + 2 * q, 'ink:0') for z in (-1, 1)]; f.line((x - 3.6 * q, y + 5 * q), (x + 3.4 * q, y + 5 * q), dk(o)); eyes(f, x, y - 1.6 * q, q, o, p, True)
        [f.plate([(x - 1.4, y - (5 - i * 3) * q), (x, y - (11 - i * 3) * q), (x + 1.4, y - (5 - i * 3) * q)], o.get('crest', 'cloth_orange')) for i in range(3 if back else 1)]
    elif k == 'skull':
        f.ball((x, y + 4 * q), 4.6 * q, 3 * q, sk_, bias=-.1); f.ball((x, y - .8), 7.6 * q, 6.6 * q, sk_)
        if not back: [(f.ball((x + z * 3 * q, y - .4), 2.2 * q, 2.4 * q, 'ink', edge=False), f.px(x + z * 3 * q - .5, y - .4, o.get('eye', 'magic_teal') + ':4')) for z in (-1, 1)]; f.px(x - .5, y + 2.4 * q, 'ink:0'); [f.px(x + (i * 1.8 - 3) * q, y + 4.6 * q, 'ink:0') for i in range(4)]
    elif k == 'sack':
        f.ball((x, y), 7.6 * q, 7 * q, sk_); [f.line((x + d * q, y + 6 * q), (x + d * q, y + 9 * q), 'straw:%d' % (3 if d % 2 else 2), False) for d in (-5, -3, -1, 1, 3, 5)]
        if not back: [(f.plate([(x + z * 5 * q, y - 2.6 * q), (x + z * 1.4 * q, y - 1.4 * q), (x + z * 3.2 * q, y + 1 * q)], ['ink:0'] * 5, edge=False), f.px(x + z * 3 * q - .5, y - 1, o.get('eye', 'fire') + ':3')) for z in (-1, 1)]; f.line((x - 4 * q, y + 3 * q), (x + 4 * q, y + 3 * q), 'ink:1'); [f.line((x + d * q, y + 2 * q), (x + d * q, y + 4 * q), 'ink:1') for d in (-3, -1, 1, 3)]
    else:
        big = k == 'troll'; f.ball((x, y + 3 * q), (6.4 if big else 5.6) * q, (4.8 if big else 4.2) * q, sk_, bias=-.12); f.ball((x, y - .6), 7.6 * q, 6.4 * q, sk_)
        if not back:
            eyes(f, x, y - 1, q, o, p, True); f.limb((x - .5, y), (x - .5, y + 3.4 * q), 1.5 * q, (2.8 if big else 2.0) * q, sk_, bias=.12); m = y + 5.4 * q; f.line((x - 4 * q, m - 1), (x + 3.6 * q, m - 1), dk(o)); [f.px(x + z * 3 * q - .5, m - 1 - i, 'petal_white:4') for z in (-1, 1) for i in range(4 if big else 2)]
        if o.get('hair'): f.plate([(x - 8 * q, y + (9 if back else 6) * q), (x - 9 * q, y - 3 * q), (x - 4 * q, y - 9 * q), (x + 4 * q, y - 9 * q), (x + 9 * q, y - 3 * q), (x + 8 * q, y + (9 if back else 6) * q), (x + 5 * q, y + (6 if back else -3.4) * q), (x, y + (9 if back else -4.6) * q), (x - 5 * q, y + (6 if back else -3.4) * q)], o['hair'], n=(0, -.15), curve=.7)
        if o.get('beard') and not back: f.plate([(x - 6 * q, y + 4 * q), (x, y + 6 * q), (x + 6 * q, y + 4 * q), (x + 3 * q, y + 11 * q), (x, y + 13 * q), (x - 3 * q, y + 11 * q)], o['beard'])
    HATS[o['hat']](f, hd, q, p, o, 2 if back else 1)
    if o.get('mask') and not back: f.plate([(x - 6 * q, y + 1 * q), (x + 6 * q, y + 1 * q), (x + 4 * q, y + 7 * q), (x - 4 * q, y + 7 * q)], o['mask'])

# ------------------------------------------------------------------ the body
def person(p, o):
    f = Fig(W, OX + o.get('ox', 0), OY); k = o['k']; t = o.get('thin', 1.0); bob = p.get('bob', 0); lean = p.get('lean', 0); skin = o['skin']; r = lambda v: v * (1 + (k - 1) * .75); w = lambda v: r(v) * t; fl = p.get('flow', 0)
    hip = (29, 52 + bob * .5 - (k - 1) * 9 - o.get('leg', 0)); chest = (31 + lean * .45, hip[1] - 9.5 * k + bob * .5); hd = (35.5 + lean, chest[1] - 7.2 * k + bob * .4 + p.get('nod', 0)); sh = (chest[0] + .5, chest[1] - .5); ll = 5.6 * k + o.get('leg', 0) * .55
    def leg(ft, col, boot, back):
        foot = (hip[0] + ft[0] + (0 if back else 1), G - 2 - ft[1]); h = (hip[0] + (-1.5 if back else 1), hip[1]); kn = knee(h, foot, ll, ll, -1); f.limb(h, kn, w(3.1), w(2.5), col); f.limb(kn, (foot[0], foot[1] - 1), w(2.3), w(1.8), boot); f.ball((foot[0] + 1.6, foot[1]), r(3.4), r(2.0), boot, cut=lambda x, y: y < 1.6)
    def arm(hand, col, sleeve, back):
        a = (sh[0] - (2.2 if back else 0), sh[1] + (0 if back else .8)); q_ = min(1, 12.2 * k / max(.01, math.hypot(*hand))); h = (a[0] + hand[0] * q_, a[1] + hand[1] * q_); e = knee(a, h, 6.4 * k, 6.2 * k, 1 if hand[0] * .2 + hand[1] > -3 else -1); f.limb(a, e, w(2.6), w(2.1) * (1.25 if o.get('robe') else 1), sleeve); f.limb(e, h, w(1.9), w(1.7), col); f.ball(h, r(2.4), r(2.3), col); return h
    lg = p.get('legs', ((-3.5, 0), (3, 0)))
    if o.get('tailc'): b = (hip[0] - 3, hip[1] + 1); P = [b, (b[0] - 7, b[1] + 4 + p.get('tail', 0)), (b[0] - 14, b[1] + 4 + p.get('tail', 0) * 1.4), (b[0] - 19, b[1] + p.get('tail', 0) * 1.8)]; [f.limb(P[i], P[i + 1], (4, 2.9, 1.8)[i] * k, (2.9, 1.8, .7)[i] * k, o['tailc']) for i in (2, 1, 0)]
    if o.get('cape'): f.plate([(chest[0] - 1, chest[1] - 4), (chest[0] - 7 * k, chest[1] + 3), (hip[0] - 9 - fl, G - 6 - abs(fl) * .4), (hip[0] - 3 - fl * .4, G - 4), (hip[0] + 2, hip[1])], o['cape'], n=(-.35, -.1))
    if o.get('shards'): [f.plate([(chest[0] - 3 - i, chest[1] - 3 + i * 4), (chest[0] - 10 - (i % 2) * 2, chest[1] - 8 + i * 4), (chest[0] - 5 - i, chest[1] + 1 + i * 4)], o['shards'], n=(-.3, -.3)) for i in range(3)]
    fv = p.get('far', (6, 8))
    if o['weapon'] in TWO and not o.get('off'):                            # the far hand takes hold of the shaft
        a_ = p.get('arm', (7, 7)); g_ = pol((sh[0] + a_[0], sh[1] + .8 + a_[1]), p.get('wpn', -40), TWO[o['weapon']]); fv = (g_[0] - sh[0] + 2.2, g_[1] - sh[1])
    fh = arm(fv, far(skin), far(o['sleeve']), True)
    if o.get('off') == 'shield': f.ball((fh[0] + 1, fh[1]), 5 * k, 6.4 * k, o.get('shc', 'wood')); f.ball((fh[0] + 1.4, fh[1]), 1.8, 2, 'steel')
    if not o.get('robe'): leg(lg[0], far(o['pants']), far(o['boot']), True); leg(lg[1], o['pants'], o['boot'], False)
    else:
        s = lg[1][0] * .35; f.ball((hip[0] + lg[0][0] * .6, G - 2 - lg[0][1] * .4), r(3), r(1.8), far(o['boot']), cut=lambda x, y: y < 1.6); f.ball((hip[0] + 2 + lg[1][0] * .6, G - 2 - lg[1][1] * .4), r(3.2), r(1.9), o['boot'], cut=lambda x, y: y < 1.6)
        f.plate([(chest[0] - 5 * k, chest[1]), (hip[0] - 6.4 * k, hip[1]), (hip[0] - 9 * k - fl * .7, G - 4), (hip[0] - 3 * k, G - 3), (hip[0] + 2 * k + s, G - 4.4), (hip[0] + 8 * k + s, G - 3.6), (hip[0] + 6 * k, hip[1]), (chest[0] + 5 * k, chest[1])], o['tunic'], n=(-.05, 0), curve=.8); f.line((hip[0] - 8.6 * k - fl * .7, G - 5), (hip[0] + 7.6 * k + s, G - 5), o.get('trim', 'gold:3')); f.line((hip[0] - 2, hip[1] + 3), (hip[0] - 4 - fl * .3, G - 7), o['tunic'] + ':1')
    f.limb(hip, chest, w(5.0), w(5.8), o['tunic'])
    if o.get('chest'): f.ball((chest[0] + 1.6, chest[1] + 2.4 * k), 4.6 * k, 5 * k, o['chest'])
    if o.get('ribs'): [f.line((chest[0] - 2, chest[1] + i * 2.6), (chest[0] + 5 * k, chest[1] + 1 + i * 2.6), 'ink:1') for i in range(3)]
    if not o.get('robe'): f.plate([(hip[0] - 5.6 * k * t, hip[1] - 2), (hip[0] + 5.6 * k * t, hip[1] - 2), (hip[0] + 6 * k * t, hip[1] + 4), (hip[0] + 2, hip[1] + 2.6), (hip[0] - 1, hip[1] + 4.4), (hip[0] - 6 * k * t, hip[1] + 3)], o.get('skirt', o['tunic']), n=(-.05, .25))
    f.line((hip[0] - 5 * k * t, hip[1] - 2), (hip[0] + 5 * k * t, hip[1] - 2), o.get('belt', 'leather') + ':1'); f.line((hip[0] - 5 * k * t, hip[1] - 1), (hip[0] + 5 * k * t, hip[1] - 1), o.get('belt', 'leather') + ':3'); f.px(hip[0] + 2, hip[1] - 1, 'gold:4'); f.px(hip[0] + 2, hip[1] - 2, 'gold:5')
    if o.get('sash'): f.line((chest[0] + 4 * k, chest[1] - 3), (hip[0] - 4 * k, hip[1] - 3), o['sash'] + ':3'); f.line((chest[0] + 4 * k, chest[1] - 2), (hip[0] - 4 * k, hip[1] - 2), o['sash'] + ':1')
    f.limb((chest[0] + 1, chest[1] - 3), (hd[0] - 1, hd[1] + 2), r(3.4) * t, r(3.2) * t, skin)
    if o.get('ruff'): f.ball((chest[0] + 1, chest[1] - 2.4), 7.4 * k, 3.6 * k, o['ruff'], bias=.05)
    head(f, hd, r(1) * o.get('hs', 1), p, o)
    if o.get('pauldron'): f.ball((sh[0] - .5, sh[1] + .4), r(4.4), r(3.6), o['pauldron'], cut=lambda x, y: y < 2.6)
    a = p.get('arm', (7, 7)); h = (sh[0] + a[0], sh[1] + .8 + a[1]); HELD[o['weapon']](f, h, p.get('wpn', -40), o); arm(a, skin, o['sleeve'], False)
    if o.get('robe'): e = (sh[0] + a[0] * .62, sh[1] + .8 + a[1] * .62); f.ball(e, 3.0 * k, 3.2 * k, o['sleeve'])
    if p.get('glow') and WAY[o['weapon']] == 'cast': u = pol(h, p.get('wpn', -40), 16); [f.px(*pol(u, i * 60 + 20, 6), o.get('orb', 'magic_green') + ':%d' % (4 if i % 2 else 3), False) for i in range(6)]
    return f.done()
# 1.17.0: the blow seen from the front and from behind (it was only ever drawn side on, so an enemy coming down at you turned away to strike): for each
# way of fighting, drawn back and landed: [where the hand is from the middle of the chest, which way the weapon points, how much of it is seen].
BLOW = {'chop': dict(up=((10, -7.5, -76, .95), (9.5, -8, -74, .95)), hit=((2.4, 7.6, 74, .62), (7, -5.5, -98, .95))), 'sweep': dict(up=((12, -1, -28, 1.), (12, -1, -28, 1.)), hit=((-3, 6.4, 155, .95), (-3, -1, -146, 1.05))),
        'stab': dict(up=((10.5, 4.4, 62, .6), (10, 4, 62, .6)), hit=((3, 8, 96, .8), (7, -4.6, -96, 1.1))), 'thrust': dict(up=((9.6, -.6, -66, .85), (9.6, -.6, -66, .85)), hit=((4, 6.4, 97, .5), (7.4, -4, -95, .85))),
        'cast': dict(up=((9.6, -5.6, -86, 1.), (9.6, -5.6, -86, 1.)), hit=((6, 5, -124, .85), (6, .6, -112, .8)))}
def front(o, back=False, step=0, bob=0, act=None):
    if act: step = (1 if back else -1) * (1 if act == 'hit' else -1); bob = -.6 if act == 'up' else 2.2
    f = Fig(W, OX, OY); k = o['k']; t = o.get('thin', 1.0); cx = 32; hip = 52 - (k - 1) * 9 + bob - o.get('leg', 0); ch = hip - 9 * k; hy = ch - 6.4 * k + (1 if not back else 0); q = 1 + (k - 1) * .75; skin = o['skin']; w = q * t
    sd = 1 if back else -1
    def blow():
        x, y, a, fs = BLOW[WAY[o['weapon']]][act][1 if back else 0]; a = a if back else -180 - a; h = (cx + sd * x * k, ch + y * k); s0 = (cx + sd * 6 * k * t, ch + .6); e = knee(s0, h, 6.8 * k, 6.6 * k, sd if act == 'up' else -sd)
        def held(): FL[0] = sd; FS[0] = fs; HELD[o['weapon']](f, h, a, o); FL[0] = 1; FS[0] = 1.
        act == 'up' and held(); f.limb(s0, e, 2.7 * w, 2.2 * w * (1.3 if o.get('robe') else 1), o['sleeve']); f.limb(e, h, 2.0 * w, 1.8 * w, skin); act == 'up' or held(); f.ball(h, 2.4 * q, 2.3 * q, skin)
        if o.get('pauldron'): f.ball((cx + sd * 7 * k, ch - 1), 4 * q, 3.2 * q, o['pauldron'], cut=lambda x, y: y < 2.4)
        if WAY[o['weapon']] == 'cast': u = pol(h, a, 16 * fs); [f.px(*pol(u, i * 60 + 20, 6), o.get('orb', 'magic_green') + ':%d' % (4 if i % 2 else 3), False) for i in range(6)]
    if act == 'hit' and back: blow()      # it goes away from us: the body is in front of it
    if o.get('tailc') and back: f.limb((cx, hip), (cx + 6 + step * 2, G - 8), 3.6 * k, 2.4 * k, o['tailc']); f.limb((cx + 6 + step * 2, G - 8), (cx + 13 + step * 3, G - 7), 2.4 * k, .8, o['tailc'])
    if o.get('cape') and not back: f.plate([(cx - 6 * k, ch - 2), (cx + 6 * k, ch - 2), (cx + 9 * k, G - 6), (cx - 9 * k, G - 6)], o['cape'], n=(0, .2), bias=-.25)
    if o.get('shards') and not back: [f.plate([(cx + z * 4, ch), (cx + z * 11, ch - 7), (cx + z * 7, ch + 3)], o['shards']) for z in (-1, 1)]
    if o.get('robe'):
        for s in (-1, 1): f.ball((cx + s * 4 * k, G - 2 - (1.6 if s == step else 0)), 3 * q, 2 * q, o['boot'], cut=lambda x, y: y < 1.6)
    else:
        for s in (-1, 1): lf = 2.2 if s == step else 0; f.limb((cx + s * 3 * k, hip), (cx + s * 4.4 * k, G - 5 - lf), 3.0 * w, 2.3 * w, o['pants']); f.ball((cx + s * 4.8 * k, G - 2 - lf), 3.0 * q, 2.4 * q, o['boot'], cut=lambda x, y: y < 1.8)
    for s in ((-sd,) if act else (-1, 1)): sw = s * step * 1.2; f.limb((cx + s * 6 * k * t, ch), (cx + s * 9.4 * k * t, ch + 6 * k), 2.6 * w, 2.1 * w * (1.3 if o.get('robe') else 1), o['sleeve']); f.limb((cx + s * 9.4 * k * t, ch + 6 * k), (cx + s * 8.6 * k, ch + 11.5 * k + sw), 1.9 * w, 1.7 * w, skin)
    if o.get('robe'): f.plate([(cx - 5.6 * k, ch), (cx + 5.6 * k, ch), (cx + 8.6 * k, G - 4), (cx + 3, G - 3), (cx - 3, G - 4), (cx - 8.6 * k, G - 3.4)], o['tunic'], n=(0, 0), curve=.8); f.line((cx - 8 * k, G - 5), (cx + 8 * k, G - 5), o.get('trim', 'gold:3')); not back and f.line((cx, hip + 2), (cx, G - 6), o['tunic'] + ':1')
    f.limb((cx, hip), (cx, ch), 6 * w, 6.8 * w, o['tunic'])
    if o.get('chest') and not back: f.ball((cx, ch + 2.4 * k), 5.4 * k, 5.2 * k, o['chest'])
    if o.get('ribs'): [f.line((cx - 4 * k, ch + i * 2.6), (cx + 4 * k, ch + i * 2.6), 'ink:1') for i in range(3)]
    if not o.get('robe'): f.plate([(cx - 6.4 * k * t, hip - 2), (cx + 6.4 * k * t, hip - 2), (cx + 7 * k * t, hip + 3.6), (cx + 2, hip + 2.6), (cx - 2, hip + 4.2), (cx - 7 * k * t, hip + 3)], o.get('skirt', o['tunic']), n=(0, .25))
    f.line((cx - 6 * k * t, hip - 2), (cx + 6 * k * t, hip - 2), o.get('belt', 'leather') + ':1'); f.line((cx - 6 * k * t, hip - 1), (cx + 6 * k * t, hip - 1), o.get('belt', 'leather') + ':3'); not back and (f.px(cx, hip - 1, 'gold:5'), f.px(cx - 1, hip - 1, 'gold:4'))
    if o.get('sash') and not back: f.line((cx + 5 * k, ch - 2), (cx - 5 * k, hip - 3), o['sash'] + ':3'); f.line((cx + 5 * k, ch - 1), (cx - 5 * k, hip - 2), o['sash'] + ':1')
    if o.get('cape') and back: f.plate([(cx - 6.5 * k, ch - 3), (cx + 6.5 * k, ch - 3), (cx + 9.4 * k + step, G - 5), (cx + 3, G - 4), (cx - 3 + step, G - 6), (cx - 9.4 * k + step, G - 4)], o['cape'], n=(0, .1)); [f.line((cx + s * 3, ch + 4), (cx + s * 4 + step, G - 7), o['cape'] + ':1') for s in (-1, 1)]
    if o.get('shards') and back: [f.plate([(cx + a - 2, ch + b + 3), (cx + a * 1.6, ch + b - 6), (cx + a + 2, ch + b + 3)], o['shards']) for a, b in ((-4, 1), (4, 0), (0, 5))]
    if o.get('ruff'): f.ball((cx, ch - 2), 8.6 * k, 3.8 * k, o['ruff'], bias=.05)
    if o.get('pauldron'): [f.ball((cx + s * 7 * k, ch - 1), 4 * q, 3.2 * q, o['pauldron'], cut=lambda x, y: y < 2.4) for s in (-1, 1)]
    headf(f, (cx, hy), q * o.get('hs', 1), o, back, step)
    if act:
        if not back and o.get('face', 'goblin') in ('goblin', 'troll', 'lizard') and not o.get('mask'): m = hy + 4.6 * q; j_ = 1.4 if act == 'up' else 2.6; f.plate([(cx - 3.8 * q, m), (cx + 3.4 * q, m), (cx + 2.6 * q, m + j_ + 1), (cx - 3 * q, m + j_ + 1)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:1'], edge=False); [f.px(cx + z * 2.4 * q - .5, m + i, 'petal_white:4') for z in (-1, 1) for i in (0, 1)]
        f.ball((cx - sd * 8.6 * k, ch + 12 * k), 2.3 * q, 2.2 * q, skin); o.get('off') == 'shield' and (f.ball((cx - sd * 9 * k, ch + 10 * k), 5 * k, 6.4 * k, o.get('shc', 'wood')), f.ball((cx - sd * 9 * k, ch + 10 * k), 1.8, 2, 'steel'))
        if not (act == 'hit' and back): blow()
        return f.done()
    h = (cx + sd * 9 * k, ch + 12 * k - (3 if WAY[o['weapon']] in ('cast', 'thrust') else 0)); FL[0] = sd; HELD[o['weapon']](f, h, -90 if WAY[o['weapon']] in ('cast', 'thrust') else (-80 if back else -100), o); FL[0] = 1; f.ball(h, 2.3 * q, 2.2 * q, skin); f.ball((cx - sd * 8.6 * k, ch + 12 * k), 2.3 * q, 2.2 * q, skin); o.get('off') == 'shield' and (f.ball((cx - sd * 9 * k, ch + 10 * k), 5 * k, 6.4 * k, o.get('shc', 'wood')), f.ball((cx - sd * 9 * k, ch + 10 * k), 1.8, 2, 'steel')); return f.done()

WALK = [((-6.6, 0), (6.4, 0)), ((-1, 3.6), (.6, 0)), ((6.4, 0), (-6.6, 0)), ((.6, 0), (-1, 3.6))]
def poses(way):
    P = [dict(), dict(bob=1, ear=1, tail=.6)]
    for i, l in enumerate(WALK): s = (1, 0, -1, 0)[i]; P.append(dict(legs=l, bob=(1, -.6, 1, -.6)[i], lean=1.2, ear=(1.6, -1, 1.6, -1)[i], tail=(1.4, -1, 1.4, -1)[i], arm=(7 - s * 2, 7), far=(6 + s * 3, 8), flow=(3, 1, 3, 1)[i]))
    H = dict(lean=-4.5, bob=1, nod=-1, arm=(5, 5), wpn=-14, far=(-5, 3), legs=((-3, 0), (6, 0)), ear=-4, shut=1, jaw=1.6, tail=-3, flow=-3)
    if way == 'chop':
        for q in P: q.setdefault('wpn', -52); q['arm'] = (q.get('arm', (7, 7))[0] + .5, 6.5)
        A = dict(lean=-2.4, bob=.6, arm=(-4, -9), wpn=-128, far=(8, 4), legs=((-5, 0), (3.5, 0)), ear=-2, jaw=1, tail=-1); B = dict(A, lean=-3.4, bob=1.6, arm=(-6, -9.6), wpn=-146, far=(9, 2), jaw=2, tail=-2, legs=((-6, 0), (4, 0))); C = dict(lean=5.5, bob=2.4, arm=(11, 6), wpn=26, far=(-3, 5), legs=((-8, 0), (6, 0)), ear=4, jaw=2.6, tail=4, flow=5); D = dict(lean=4, bob=2.4, arm=(10, 5.4), wpn=30, far=(-2, 6), legs=((-7, 0), (6, 0)), ear=2, tail=2, flow=3)
    elif way == 'sweep':
        for q in P: q.setdefault('wpn', -36); q['arm'] = (q.get('arm', (7, 7))[0] + 1, 8)
        A = dict(lean=-2, bob=1, arm=(-7, 2), wpn=172, far=(10, 1), legs=((-6, 0), (5, 0)), ear=-1, jaw=1, flow=-2); B = dict(A, lean=-3, bob=2, arm=(-9, 1), wpn=180, far=(11, 0), jaw=2, flow=-3); C = dict(lean=5.5, bob=2, arm=(12, 1), wpn=0, far=(-6, 4), legs=((-9, 0), (7, 0)), ear=3, jaw=2.4, tail=3, flow=7); D = dict(lean=4, bob=2, arm=(9.6, 5.4), wpn=22, far=(-4, 6), legs=((-7, 0), (6, 0)), ear=2, tail=2, flow=4)
    elif way == 'stab':
        for q in P: q.setdefault('wpn', -10); q['arm'] = (q.get('arm', (7, 7))[0] + 1, 6)
        A = dict(lean=-2, bob=2, arm=(-4, 5), wpn=6, far=(9, 2), legs=((-6, 0), (4, 0)), ear=-1, jaw=1, tail=-1, flow=-2); B = dict(A, lean=-3.4, bob=3.4, arm=(-7, 5), jaw=2); C = dict(lean=7, bob=2.6, arm=(12.4, 2), wpn=4, far=(-6, 2), legs=((-10, 0), (8, 0)), ear=4, jaw=2.6, tail=4, flow=7); D = dict(lean=4.4, bob=2, arm=(9.6, 5), wpn=14, far=(-3, 5), legs=((-7, 0), (6, 0)), ear=2, tail=2, flow=4)
    elif way == 'thrust':
        for q in P: q.setdefault('wpn', -26); q['arm'] = (4.6 + q.get('arm', (7, 7))[0] * .25, 6)
        A = dict(lean=-2, bob=1, arm=(-5, 3), wpn=-4, far=(8, 3), legs=((-6, 0), (4, 0)), ear=-1, jaw=1, flow=-2); B = dict(A, lean=-3.4, bob=2, arm=(-8, 2.6), wpn=-2, far=(9, 2), jaw=2); C = dict(lean=5, bob=2, arm=(9, 2.4), wpn=0, far=(3, 4), legs=((-10, 0), (7, 0)), ear=4, jaw=2.4, tail=4, flow=6); D = dict(lean=4, bob=1.6, arm=(8, 4), wpn=4, far=(4, 6), legs=((-7, 0), (6, 0)), ear=2, tail=2, flow=3)
    else:
        for q in P: q.setdefault('wpn', -84); q['arm'] = (8.6, 5.6)
        A = dict(lean=-1.4, bob=0, arm=(7, -3), wpn=-88, far=(9, -3), legs=((-4, 0), (3, 0)), ear=-1, jaw=1, glow=1, flow=2, tail=-1); B = dict(A, lean=-2.6, bob=-.6, arm=(5, -7), wpn=-98, far=(8, -7), jaw=2, flow=3); C = dict(lean=4, bob=1.4, arm=(11.4, 0), wpn=-38, far=(10, 3), legs=((-6, 0), (5, 0)), ear=3, jaw=2.6, glow=1, tail=3, flow=5); D = dict(lean=2.4, bob=1, arm=(10, 3), wpn=-58, far=(7, 6), legs=((-5, 0), (4, 0)), ear=1, tail=1, flow=2); H['wpn'] = -50
    return P + [A, C, H, B, D]
def frames(o): return [person(p, o) for p in poses(WAY[o['weapon']])] + [front(o, False, 1), front(o, False, -1, 1), front(o, True, 1), front(o, True, -1, 1)]

GOB, HOB = 'skin_goblin', 'skin_hobgoblin'
def P_(skin, **k): o = dict(skin=sk(skin) if isinstance(skin, str) else skin, k=1.0, hat='none', weapon='club', tunic='leather', pants='cloth_brown', boot='leather', sleeve='cloth_brown'); o.update(k); return o
BLUE = ['water:1', 'water:3', 'water:5', 'water:6', 'water:7']; SEA = ['water_teal:0', 'water_teal:2', 'water_teal:4', 'water_teal:5', 'water_teal:6']; VIO = ['crystal_violet:0', 'cloth_purple:2', 'cloth_purple:3', 'crystal_violet:3', 'crystal_violet:4']; PALE = ['slate:1', 'slate:3', 'slate:4', 'slate:5', 'ice:4']; LIZ = ['cloth_green:0', 'leaf:2', 'leaf:3', 'leaf:4', 'leaf:5']; TEAL = ['leaf_teal:0', 'leaf_teal:1', 'leaf_teal:2', 'leaf_teal:3', 'leaf_teal:4']; ASH = ['basalt:0', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5']; MOLD = ['grass_swamp:1', 'grass_swamp:3', 'grass_swamp:5', 'grass_swamp:6', 'grass_swamp:7']; BONE = ['bark_pale:0', 'marble:0', 'marble:1', 'marble:2', 'marble:4']; SACK = ['wood_light:0', 'wood_light:1', 'wood_light:2', 'wood_light:3', 'wood_light:4']
FOLK = {
    'foe_poacher': P_(GOB, weapon='club', hat='hood', hc='leaf_dark', tunic='cloth_yellow', sleeve='cloth_yellow', pants='bark_dark', boot='bark_dark', belt='leather'),
    'foe_poacher_captain': P_(HOB, k=1.24, weapon='cleaver', hat='helm', hc='steel', plume='cloth_red', tunic='leather', chest='steel', pants='cloth_gray', sleeve='leather', boot='iron', cape='cloth_red', pauldron='steel'),
    # Thornwood
    'foe_goblin': P_(GOB, weapon='dagger', hat='hood', hc='grass_forest', tunic='bark', sleeve='grass_forest', cape='grass_forest', ear=.9), 'foe_goblin_spear': P_(GOB, weapon='spear', hat='bandana', hc='cloth_red', tunic='leather', pants='bark_dark', sleeve='skin_goblin', off='shield', sash='cloth_red'),
    'foe_goblin_shaman': P_(GOB, weapon='staff', head_w='skull', orb='magic_violet', hat='feathers', hc='cloth_purple', hc2='cloth_teal', robe=1, tunic='cloth_purple', sleeve='cloth_purple', trim='brass:3', ruff='fur_fox', k=1.08),
    # Sunscar Dunes
    'foe_raider': P_(HOB, weapon='sword', curve_w=5, hat='turban', hc='cloth_white', tunic='cloth_white', sleeve='cloth_white', pants='cloth_orange', sash='cloth_red', mask='cloth_red', thin=.92, plume='cloth_red'), 'foe_hexer': P_(HOB, weapon='staff', head_w='orb', orb='magic_violet', ws='gold', hat='hood', hc='cloth_purple', hrim='gold:3', robe=1, tunic='cloth_purple', sleeve='cloth_purple', eye='magic_violet'),
    'foe_warlord': P_(HOB, k=1.24, weapon='axe', hat='helm', hc='brass', horns=1, tunic='leather', chest='brass', pants='cloth_red', sleeve='skin_hobgoblin', pauldron='brass', cape='cloth_red', belt='cloth_red'),
    # Frostpeak
    'foe_troll': P_(BLUE, face='troll', k=1.26, weapon='club', hat='none', hair='cloth_white', tunic='fur_fox', skirt='fur_cream', pants='water', sleeve='water', boot='fur_cream', ear=.55, ruff='fur_cream', nose=1.2), 'foe_rimestalker': P_(PALE, weapon='spear', wm='ice', ws='bark_pale', hat='hood', hc='fur_cream', tunic='cloth_blue', sleeve='cloth_blue', pants='cloth_navy', boot='fur_cream', ruff='fur_cream', eye='magic_blue', thin=.9, ear=.8),
    'foe_troll_chief': P_(BLUE, face='troll', k=1.34, weapon='hammer', wm='ice', wg='foam:2', hat='helm', hc='steel', horns=1, hair='cloth_white', beard='cloth_white', tunic='leather', chest='steel', pants='cloth_navy', sleeve='water', boot='fur_cream', ear=.5, ruff='fur_cream', cape='cloth_blue', nose=1.2),
    # the swamp
    'foe_lizard': P_(LIZ, face='lizard', belly='wheat', weapon='spear', hat='none', crest='cloth_orange', tunic='reed', skirt='leather', pants=LIZ, sleeve=LIZ, boot=LIZ, tailc=LIZ, off='shield', shc='reed'), 'foe_bogwitch': P_(MOLD, weapon='staff', head_w='cage', orb='magic_green', hat='pointy', hc='cloth_black', hrim='magic_green:2', robe=1, tunic='grass_forest', sleeve='grass_forest', hair='hair_gray', nose=1.5, eye='magic_green', trim='magic_green:1'),
    'foe_mire_seer': P_(TEAL, face='lizard', belly='sand', weapon='staff', head_w='crystal', orb='magic_teal', hat='none', crest='petal_violet', robe=1, tunic='cloth_purple', sleeve='cloth_purple', tailc=TEAL, ruff='reed', k=1.14, boot=TEAL),
    # the volcano
    'foe_cultist': P_(ASH, weapon='dagger', wm='fire', hat='hood', hc='cloth_black', hrim='fire:2', robe=1, tunic='cloth_black', sleeve='cloth_black', trim='fire:2', eye='fire', pupil='fire:5', sash='cloth_red'), 'foe_cinder': P_(HOB, k=1.1, weapon='hammer', hat='topknot', hc='coal', mask='iron', tunic='leather', chest='iron', pants='coal', sleeve='skin_hobgoblin', boot='iron', beard='fire'),
    'foe_pyre_priest': P_(ASH, k=1.12, weapon='staff', head_w='fire', ws='iron', orb='fire', hat='flames', robe=1, tunic='cloth_red', sleeve='cloth_red', cape='cloth_red', eye='fire', pupil='fire:5', chest='brass'),
    # Prism Hollow
    'foe_ghoul': P_(VIO, weapon='claws', hat='none', shards='crystal_blue', tunic=VIO, skirt='cloth_gray', pants=VIO, sleeve=VIO, boot=VIO, eye='magic_teal', pupil='magic_teal:4', thin=.86, ear=1.15, ribs=1), 'foe_cutter': P_(VIO, weapon='pick', hat='lamp', hc='iron', tunic='leather', pants='cloth_navy', sleeve='cloth_gray', sash='leather', beard='hair_gray', eye='magic_teal'),
    'foe_baron': P_(VIO, k=1.18, weapon='sword', wm='crystal_blue', wl='crystal_blue:4', curve_w=0, hat='crown', hc='crystal_blue', gem='crystal_pink', tunic='cloth_navy', chest='silver', pants='cloth_navy', sleeve='cloth_navy', cape='cloth_purple', pauldron='crystal_blue', ruff='cloth_white', eye='magic_teal'),
    # the coast
    'foe_deckhand': P_(SEA, weapon='sword', curve_w=3, hat='bandana', hc='cloth_red', tunic='cloth_white', sleeve='cloth_white', pants='cloth_navy', belt='cloth_red', eye='petal_yellow'), 'foe_harpooner': P_(SEA, weapon='spear', barb=1, hat='straw', hrim='cloth_blue:2', tunic='cloth_red', sleeve=SEA, pants='cloth_brown', sash='wheat', k=1.04),
    'foe_reef_captain': P_(SEA, k=1.2, weapon='sword', curve_w=3.4, wm='gold', wl='gold:5', hat='tricorn', hc='cloth_black', tunic='cloth_red', chest='cloth_white', pants='cloth_navy', sleeve='cloth_red', cape='cloth_red', pauldron='gold', beard='leaf_teal', belt='gold'),
    # Emberleaf Vale
    'foe_scarecrow': P_(SACK, face='sack', weapon='scythe', hat='straw', tunic='cloth_brown', sleeve='cloth_red', pants='cloth_blue', boot='straw', thin=.84, sash='cloth_orange', leg=2), 'foe_crowcaller': P_(ASH, weapon='staff', head_w='cage', orb='magic_gold', hat='feathers', hc='cloth_black', hc2='slate', robe=1, tunic='cloth_black', sleeve='cloth_black', cape='slate', ruff='slate', trim='leaf_autumn:3', eye='magic_gold', nose=1.7),
    'foe_harvest_king': P_(SACK, face='sack', k=1.22, weapon='scythe', big=1, hat='crown', hc='wheat', gem='leaf_autumn', tunic='cloth_brown', chest='leaf_autumn', sleeve='cloth_brown', pants='cloth_brown', boot='straw', cape='leaf_autumn', ruff='straw', thin=.9, leg=2),
    # Sporewood
    'foe_rotter': P_(MOLD, weapon='club', hat='cap', hc='petal_red', tunic='cloth_purple', pants='bark_dark', sleeve=MOLD, ear=.8), 'foe_sporepriest': P_(VIO, weapon='staff', head_w='orb', orb='magic_pink', ws='cloth_white', hat='cap', hc='crystal_violet', robe=1, tunic='cloth_purple', sleeve='cloth_purple', trim='magic_pink:3', ear=.8, eye='magic_pink'),
    'foe_mold_mother': P_(BONE, k=1.16, weapon='staff', head_w='orb', orb='magic_green', ws='bark_pale', hat='cap', hc='gold', robe=1, tunic='cloth_black', sleeve='cloth_black', trim='magic_green:2', ruff='moss_fungal', ear=.8, eye='magic_green', hair='hair_gray'),
    # Stormcrag Steppe
    'foe_marauder': P_(HOB, k=1.12, weapon='axe', hat='topknot', hc='hair_black', tunic='leather', sleeve='skin_hobgoblin', pants='cloth_brown', boot='fur_fox', pauldron='iron', ruff='fur_fox', sash='leather'), 'foe_howler': P_(HOB, k=1.04, weapon='spear', hat='pelt', hc='slate', tunic='cloth_blue', sleeve='slate', pants='cloth_brown', cape='slate', eye='magic_gold'),
    'foe_khan': P_(HOB, k=1.26, weapon='sword', curve_w=4, hat='helm', hc='gold', plume='cloth_red', tunic='leather', chest='gold', pants='cloth_red', sleeve='cloth_red', cape='cloth_orange', pauldron='gold', beard='hair_black', ruff='fur_fox', off='shield', shc='brass'),
    # the Bone Barrens
    'foe_bonepicker': P_(BONE, face='skull', weapon='bone', hat='none', tunic=BONE, skirt='leather', pants=BONE, sleeve=BONE, boot=BONE, thin=.72, ribs=1, eye='magic_red'), 'foe_gravewarden': P_(MOLD, weapon='shovel', hat='hood', hc='cloth_black', tunic='cloth_black', sleeve='cloth_black', pants='cloth_gray', cape='cloth_black', eye='magic_green', pupil='magic_green:4', k=1.1, belt='brass'),
    'foe_ossuary': P_(BONE, face='skull', k=1.24, weapon='sword', wm='marble', wl='marble:4', curve_w=2.4, hat='helm', hc='marble', hrim='cloth_red:2', horns=1, tunic='cloth_black', chest='marble', ribs=1, pants='cloth_black', sleeve='cloth_black', cape='cloth_red', pauldron='marble', eye='magic_red', thin=.92)}
if __name__ == '__main__':
    a = sys.argv[1:]; v = 'view' in a; a = [q for q in a if q not in ('view', 'edges')] or list(FOLK)
    if 'edges' in sys.argv:
        for n in FOLK:
            fr = frames(FOLK[n]); b = [i for i, q in enumerate(fr) if (q[:, 1, 3] > 0).any() or (q[:, -2, 3] > 0).any() or (q[1, :, 3] > 0).any()]
            if b: print(n, 'touches its frame in', b)
    elif v:
        k = 3; per = 8; ims = [(n, frames(FOLK[n])) for n in a]; pick_ = (0, 7, 11, 13); cw = 80 * 4; m = Image.new('RGB', (3 * cw * 2, ((len(a) + 2) // 3) * 160 + 4), (86, 128, 74))
        for i, (n, fr) in enumerate(ims):
            for j, q in enumerate(pick_): t = Image.fromarray(fr[q]).resize((160, 160), 0); m.paste(t, (i % 3 * cw * 2 + j * 160, i // 3 * 160), t)
        m.save('/tmp/folk.png'); print(m.size)
    else: [install(n, lambda n=n: frames(FOLK[n])) for n in a]
