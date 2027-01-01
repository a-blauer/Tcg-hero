"""The dig's own pieces: what you build down there (beams, lightning rod, blast keg, machines), the lift and the stock hatch, deep lodes, gems, and what the dangers look like.
    python3 art520_things.py        writes assets/dig/things.png, danger.png, their places into data/props.json (names dg_...) and data/dig_things.json
    python3 art520_things.py look   the same, and /tmp/dg0/things.png to look at
2.2.0: the three machines are built in the round now (art570_rigs.py, art572_machines.py); what is drawn of them here only keeps their places. Run art572_machines.py and art560_packed.py after this one.
"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art180_walls import ramp, ROOT
def R(n): return [tuple(int(v) for v in c) for c in ramp(n)]
INK = (24, 18, 28)
class C:
    """A small canvas. Everything on it is drawn from the back to the front; edge() puts the dark line round it at the end."""
    def __init__(s, w, h): s.w, s.h = w, h; s.a = np.zeros((h, w, 4), float)
    def px(s, x, y, c, al=255):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x] = (*c[:3], al)
    def rect(s, x, y, w, h, r, k=2, lit=True, grain=0, seed=1):
        """A board or a block: lit on top and on the left, dark below and on the right."""
        rs = np.random.RandomState(seed)
        for j in range(h):
            for i in range(w):
                q = k
                if lit:
                    if j == 0 or (i == 0 and w > 2): q = k + 1
                    if j == h - 1 or (i == w - 1 and w > 2): q = k - 1
                if grain and rs.rand() < grain: q -= 1
                s.px(x + i, y + j, r[max(0, min(len(r) - 1, q))])
    def blob(s, cx, cy, rx, ry, r, lo=0, hi=None, light=(-.55, -.75), flat=1.0, rough=0, seed=2):
        """A rounded lump, lit from the upper left."""
        hi = len(r) - 1 if hi is None else hi; rs = np.random.RandomState(seed); n = rs.rand(s.h, s.w)
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry; d = u * u + v * v
                if d > 1: continue
                z = math.sqrt(1 - d); L = (u * light[0] + v * light[1] + z * .62) * flat; t = lo + (hi - lo) * max(0, min(1, .5 + L * .62))
                if rough and 0 <= x < s.w and 0 <= y < s.h: t += (n[y, x] - .5) * rough
                s.px(x, y, r[int(max(0, min(len(r) - 1, round(t))))])
    def line(s, x0, y0, x1, y1, c, w=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / float(n); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for j in range(w): s.px(round(x) + (j if abs(y1 - y0) >= abs(x1 - x0) else 0), round(y) + (0 if abs(y1 - y0) >= abs(x1 - x0) else j), c)
    def shard(s, x, y, w, h, lean, r):
        """A crystal: one lit face, one dark, a bright edge between them."""
        for i in range(h):
            t = i / float(h); ww = max(1.0, w * (1.0 if t < .62 else (1 - t) / .38)); cx = x + lean * i
            for j in range(int(round(ww))):
                u = j / max(1.0, ww); s.px(cx - ww / 2 + j, y - i, r[min(len(r) - 1, (len(r) - 1 if u < .22 else (len(r) - 2 if u < .55 else 1 if u < .85 else 0)))])
    def edge(s, c=INK, al=255):
        m = s.a[..., 3] > 120; o = np.zeros_like(m)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = np.roll(np.roll(m, dy, 0), dx, 1)
            if dy == 1: q[0] = False
            if dy == -1: q[-1] = False
            if dx == 1: q[:, 0] = False
            if dx == -1: q[:, -1] = False
            o |= q
        o &= ~m; s.a[o] = (*c, al); return s
    def shade(s, cx, y, rx, ry=2.4, al=70):
        """Its shadow on the ground, under everything."""
        for yy in range(int(y - ry), int(y + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if 0 <= x < s.w and 0 <= yy < s.h and s.a[yy, x, 3] == 0 and ((x + .5 - cx) / rx) ** 2 + ((yy + .5 - y) / ry) ** 2 <= 1: s.a[yy, x] = (16, 10, 20, al)
        return s
    def im(s): return Image.fromarray(np.clip(s.a, 0, 255).astype(np.uint8), 'RGBA')
WD, WL, IR, ST, BR, RO, CO = R('wood'), R('wood_light'), R('iron'), R('steel'), R('brass'), R('straw'), R('copper')

def beam():
    c = C(26, 40)
    for x in (2, 20): c.rect(x, 9, 4, 29, WD, 3, grain=.12, seed=x); c.rect(x - 1, 36, 6, 3, WD, 1)
    c.rect(0, 3, 26, 7, WD, 3, grain=.10, seed=5)
    for x in (4, 21): c.px(x, 6, IR[4]); c.px(x, 7, IR[1])
    for i in range(5): c.line(6 + i, 14 - i, 7 + i, 13 - i, WD[2], 2); c.line(19 - i, 14 - i, 18 - i, 13 - i, WD[1], 2)
    return c.edge().shade(13, 38, 12)
def rod():
    c = C(16, 48); c.rect(4, 40, 8, 5, IR, 2); c.rect(6, 34, 4, 7, IR, 3); c.rect(7, 6, 2, 30, CO, 3)
    for y in (12, 18, 24): c.rect(5, y, 6, 2, BR, 3)
    for i, w in enumerate((1, 1, 2, 2, 2)): c.rect(8 - w, i + 1, w * 2 if w > 1 else 2, 1, BR, 4, False)
    c.blob(8, 9, 3.4, 3.2, R('mithril'), 1); return c.edge().shade(8, 45, 7)
def keg(lit=0):
    c = C(18, 24); r = R('cloth_red')
    for y in range(8, 21):
        b = 1.0 - ((y - 14.5) / 7.5) ** 2 * .22
        for x in range(18):
            u = (x + .5 - 9) / (7.0 * b)
            if abs(u) <= 1: c.px(x, y, r[int(max(0, min(len(r) - 1, round(2.4 - u * 1.8))))] if y not in (10, 11, 17, 18) else IR[int(max(0, min(6, round(3.4 - u * 2))))])
    c.blob(9, 8, 6.2, 2.2, WD, 1, 4)
    for i in range(6): c.px(9 + (i // 2), 7 - i, RO[2 if i % 2 else 3])
    if lit: f = R('fire'); c.px(12, 1, f[5]); c.px(11, 2, f[4]); c.px(13, 2, f[4]); c.px(12, 3, f[3]); c.px(12 + (lit % 2) * 2 - 1, 0, f[4])
    return c.edge().shade(9, 21, 8)
def lift():
    """The lift: a timber frame against the wall, a wheel on top with the rope over it, and the cage standing open."""
    c = C(56, 66); s = R('stone')
    c.rect(9, 18, 38, 46, R('coal'), 0, False)                                       # the shaft behind
    for y in range(20, 62, 7): c.rect(10, y, 36, 1, R('coal'), 1, False)
    c.rect(14, 30, 28, 32, WD, 1, False)                                             # the cage: its back, with a lamp
    for x in range(16, 41, 5): c.rect(x, 31, 1, 29, WD, 0, False)
    c.rect(26, 33, 5, 7, BR, 3); c.px(28, 36, (255, 240, 170)); c.px(28, 37, (255, 214, 120)); c.px(27, 36, (255, 226, 150)); c.px(29, 36, (255, 226, 150))
    for x in (13, 41): c.rect(x, 27, 3, 36, IR, 3)
    c.rect(12, 26, 33, 4, IR, 4); c.rect(12, 59, 33, 5, WD, 4, grain=.1); c.rect(27, 8, 2, 19, RO, 3, False)
    for x in (4, 47): c.rect(x, 12, 6, 52, WD, 3, grain=.10, seed=x)
    c.rect(1, 9, 54, 7, WD, 4, grain=.08, seed=3)
    for x in (6, 49): c.px(x, 12, IR[5]); c.px(x, 13, IR[1])
    c.blob(28, 8, 8.4, 7.6, IR, 1, 6); c.blob(28, 8, 5.6, 5.0, WD, 1, 4); c.blob(28, 8, 1.8, 1.8, BR, 1, 4)
    for a in range(6): c.line(28 + math.cos(a * 1.047) * 2, 8 + math.sin(a * 1.047) * 2, 28 + math.cos(a * 1.047) * 5, 8 + math.sin(a * 1.047) * 5, IR[2])
    return c.edge().shade(28, 63, 27)
def cage():
    """The cage by itself, for the ride."""
    c = C(60, 72); c.rect(29, 0, 2, 12, RO, 3, False); c.rect(8, 12, 44, 5, IR, 4); c.rect(10, 17, 40, 46, WD, 1, False)
    for x in range(13, 50, 6): c.rect(x, 18, 1, 44, WD, 0, False)
    for x in (7, 50): c.rect(x, 14, 3, 52, IR, 3)
    c.rect(5, 63, 50, 7, WD, 4, grain=.1); c.rect(5, 69, 50, 2, IR, 2); return c.edge()
def cage_front():
    c = C(60, 72); c.rect(7, 46, 46, 3, IR, 4); c.rect(7, 56, 46, 2, IR, 3)
    for x in (18, 29, 40): c.rect(x, 46, 2, 18, IR, 3)
    c.rect(26, 18, 8, 10, BR, 3); c.rect(28, 20, 4, 6, [(255, 214, 120)] * 3, 1, False); c.px(29, 22, (255, 246, 206)); c.px(30, 22, (255, 246, 206)); return c.edge()
def hatch():
    """The way up for goods: a small cupboard with a rope and a pulley."""
    c = C(32, 38); c.rect(3, 6, 26, 30, WD, 3, grain=.10); c.rect(6, 12, 20, 17, R('coal'), 1, False); c.rect(6, 25, 20, 4, WD, 4)
    c.rect(1, 3, 30, 5, WD, 4); c.blob(16, 5, 4.6, 4.4, IR, 1, 6); c.blob(16, 5, 1.8, 1.8, BR, 1, 4); c.rect(15, 9, 2, 8, RO, 3, False)
    c.rect(9, 18, 7, 7, WL, 2); c.rect(17, 20, 6, 5, R('cloth_red'), 2); c.rect(5, 30, 22, 4, WD, 2); c.rect(13, 31, 6, 2, BR, 3); return c.edge().shade(16, 36, 15)
def digger(side, f):
    """The digging machine: a boiler on tracks with a toothed wheel in front. side 0 right, 1 toward us, 2 away."""
    c = C(40, 36); r = R('cloth_orange'); t = R('coal')
    if side == 0:
        c.rect(4, 25, 27, 8, t, 2)
        for x in range(5, 31, 4): c.rect(x + (f % 2) * 2, 25, 2, 1, IR, 5, False); c.rect(x + 2 - (f % 2) * 2, 32, 2, 1, IR, 4, False)
        for x in (9, 17, 25): c.blob(x, 29, 3.2, 3.2, IR, 1, 5)
        c.rect(5, 12, 22, 13, r, 3); c.rect(5, 18, 22, 2, IR, 3); c.blob(11, 14, 3.4, 3.4, BR, 1, 4); c.blob(11, 14, 1.8, 1.8, R('fire'), 2, 5)
        c.rect(19, 4, 5, 9, IR, 3); c.rect(18, 3, 7, 2, IR, 4); c.rect(27, 16, 4, 8, IR, 3); wx, wy, n = 33, 20, 8.0
    else:
        c.rect(7, 24, 7, 9, t, 2); c.rect(26, 24, 7, 9, t, 2)
        for x in (7, 26):
            for y in range(25, 33, 3): c.rect(x, y + (f % 2), 7, 1, IR, 4, False)
        c.rect(9, 9, 22, 17, r, 3 if side == 1 else 2); c.rect(9, 17, 22, 2, IR, 3); c.rect(22, 2, 5, 9, IR, 3); c.rect(21, 1, 7, 2, IR, 4)
        if side == 2: c.blob(20, 14, 4, 3.6, BR, 1, 4); c.rect(12, 21, 16, 4, IR, 2)
        wx, wy, n = 20, (24 if side == 1 else 6), 8.6
        if side == 2: pass
    if side != 2:
        ry = n if side == 1 else n; rx = n if side == 1 else 4.6; c.blob(wx, wy, rx, ry, ST, 1, 5)
        for k in range(8):
            a = k * .785 + f * .39; X, Y = wx + math.cos(a) * (rx + .8), wy + math.sin(a) * (ry + .8); c.px(X, Y, ST[5]); c.px(X + math.cos(a), Y + math.sin(a), ST[3])
        c.blob(wx, wy, rx * .42, ry * .42, IR, 1, 5)
    return c.edge().shade(20, 33, 17)
def drill(f):
    """The ore drill: a tripod over the lode, a flywheel, and a bit going up and down."""
    c = C(44, 56); y = (0, 3, 6, 3)[f]
    for x0, x1 in ((6, 19), (38, 25)): c.line(x0, 52, x1, 8, WD[2], 3); c.line(x0, 52, x1, 8, WD[4], 1)
    c.rect(20, 14 + y, 4, 30, ST, 3); c.rect(19, 38 + y, 6, 5, IR, 3); c.shard(22, 51 + y - 1, 5, 7, 0, [IR[1], IR[2], ST[3], ST[5]]) if False else c.rect(21, 43 + y, 2, 5, ST, 4)
    c.rect(15, 5, 14, 6, WD, 3); c.rect(12, 24, 20, 3, WD, 3); c.blob(33, 28, 7.4, 7.4, IR, 1, 5); c.blob(33, 28, 4.8, 4.8, R('coal'), 0, 3)
    for k in range(5): a = k * 1.257 + f * .5; c.line(33, 28, 33 + math.cos(a) * 5.4, 28 + math.sin(a) * 5.4, IR[4])
    c.blob(33, 28, 1.8, 1.8, BR, 1, 4); c.rect(7, 30, 9, 12, R('cloth_orange'), 3); c.rect(9, 24, 4, 7, IR, 3); c.blob(11, 37, 2.6, 2.6, R('fire'), 2, 5); return c.edge().shade(22, 52, 20)
def helper(f):
    """The garden helper: a barrow with a basket and two arms on springs that pick what is ripe."""
    c = C(36, 38); c.rect(7, 18, 22, 12, WL, 2, grain=.1); c.rect(6, 16, 24, 3, WD, 4)
    for x, col in ((10, 'berry'), (15, 'leaf'), (20, 'petal_blue'), (25, 'hair_ginger')): c.blob(x, 16, 3.2, 3.0, R(col), 1, 4)
    for x in (11, 25): c.blob(x, 32, 4, 4, IR, 1, 5); c.blob(x, 32, 1.6, 1.6, BR, 1, 4)
    dy = (0, 2)[f % 2]; c.line(8, 17, 3, 9 + dy, BR[2], 2); c.line(28, 17, 33, 11 - dy, BR[2], 2); c.blob(3, 8 + dy, 2.4, 2.2, IR, 2, 6); c.blob(33, 10 - dy, 2.4, 2.2, IR, 2, 6); c.rect(17, 4, 3, 12, WD, 3); c.blob(18.5, 5, 4.2, 3.8, R('cloth_yellow'), 1, 4); c.px(17, 5, INK); c.px(20, 5, INK); return c.edge().shade(18, 35, 14)
def lode(n):
    """A mass of ore too large for a pick: three of the big nodes grown into one, a claim stake beside it."""
    from art500_dig import prop
    a = prop(n); f = a.transpose(Image.FLIP_LEFT_RIGHT); small = f.resize((int(f.width * .72), int(f.height * .72)), Image.NEAREST); w, h = a.width + 34, a.height + 16; im = Image.new('RGBA', (w, h)); im.alpha_composite(f, (w - f.width, 0)); im.alpha_composite(a, (0, 8)); im.alpha_composite(small, (w // 2 - small.width // 2 + 6, h - small.height)); c = C(w, h); c.a = np.asarray(im).astype(float).copy(); return c
def gem(rn):
    c = C(26, 28); s = R('stone'); r = R(rn); c.blob(13, 22, 11, 5, s, 0, 5, rough=.6)
    for x, h, l, w in ((8, 11, -.22, 5), (18, 12, .20, 5), (13, 19, 0, 7)): c.shard(x, 21, w, h, l, r)
    return c.edge().shade(13, 25, 12)
def mother(f):
    """The great puffball the spores come from."""
    c = C(44, 46); p = R('cloth_purple'); cr = R('fur_cream'); t = R('magic_teal'); k = f * 1.2
    for x, y, r in ((8, 38, 5), (36, 38, 5.4), (14, 41, 4)): c.blob(x, y, r, r * .8, p, 0, 4)
    c.rect(16, 28, 12, 13, cr, 2, grain=.1); c.blob(22, 22 - k * .5, 17 + k, 15 + k, p, 0, 5)
    for x, y, r in ((14, 16, 3.0), (25, 11, 3.6), (31, 21, 2.8), (19, 25, 2.4), (10, 25, 2.0)): c.blob(x, y - k * .5, r, r * .8, t, 1, 5)
    c.blob(22, 8 - k, 4, 2.4, R('coal'), 0, 3); return c.edge().shade(22, 43, 16)

# ---- the dangers (danger.png, a row each; every cell 40 x 40, its foot at 20, 36)
def thorn(v, big):
    c = C(40, 40); g = R('leaf_dark'); r = R('petal_red'); rs = np.random.RandomState(40 + v + big * 10); n = 5 if big else 3
    for k in range(n):
        x, y = 20 + rs.uniform(-8, 8), 36 - rs.uniform(0, 4); a = -math.pi / 2 + rs.uniform(-1.2, 1.2); t = rs.choice([-1, 1]) * rs.uniform(.10, .22)
        for i in range(rs.randint(12, 20) if big else rs.randint(7, 11)):
            a += t; x += math.cos(a); y += math.sin(a); c.px(x, y, g[2 if i % 5 else 3]); c.px(x + 1, y, g[1]); c.px(x, y - 1, g[4] if i % 3 == 0 else g[3])
            if i % 4 == 2: s = rs.choice([-1, 1]); c.px(x + s * 2, y - 1, R('bark_pale')[3]); c.px(x + s, y, R('bark_pale')[2])
        if big and k % 2 == 0: c.blob(x, y, 2.2, 2.0, r, 1, 4)
    return c.edge((20, 14, 20), 230)
def heart(f):
    """Where the brambles come from: a red bulb wound about with thorny stems."""
    c = C(40, 40); r = R('petal_red'); g = R('leaf_dark'); k = (0, .7, 1.4, .7)[f]
    for a in (2.6, .5, 3.6, -.4, 1.6):
        x, y = 20, 32
        for i in range(17): b = a + math.sin(i * .35 + a) * .5; x += math.cos(b); y += math.sin(b) * .45; c.px(x, y, g[2]); c.px(x, y - 1, g[4]); c.px(x, y + 1, g[1])
    c.blob(20, 23, 10 + k, 11 + k, r, 0, 4)
    for q in (-.9, -.3, .35, .95): c.line(20 + q * 9, 32, 20 + q * 4, 13 - k, g[2]); c.line(21 + q * 9, 32, 21 + q * 4, 13 - k, g[3])
    c.blob(17, 18, 2.0, 2.4, R('petal_red'), 4, 4) if len(r) > 4 else None; return c.edge()
def ghost(f):
    c = C(40, 40); r = R('foam') + [(255, 255, 255)]; b = R('ice'); sway = (0, 1, 0, -1)[f]
    for y in range(6, 36):
        t = (y - 6) / 30.; w = 8.5 * math.sin(min(1.0, t * 2.4) * math.pi / 2) * (1 - max(0, t - .72) * .5)
        for x in range(40):
            u = (x + .5 - 20 - sway * t * 2.4 - math.sin(y * .5 + f * 1.6) * t * 1.4) / max(.1, w)
            if abs(u) > 1: continue
            if y > 31 and (x + f) % 5 < 2: continue
            q = b[4] if u < -.45 else (b[3] if u < .4 else b[2]); c.px(x, y, q, int(225 - t * 120))
    for x in (16, 22): c.rect(x + sway, 13, 3, 4, [(18, 16, 40)] * 3, 1, False)
    c.rect(18 + sway, 20, 4, 3, [(18, 16, 40)] * 3, 1, False); return c
def rock(v):
    c = C(40, 40); s = R('stone_warm'); c.blob(20, 27, 9 + v, 8, s, 0, 4, rough=.8, seed=v); c.blob(16, 23, 5, 5, s, 1, 4, rough=.6, seed=v + 3); return c.edge()
def rubble(v):
    c = C(40, 40); s = R('stone_warm'); rs = np.random.RandomState(v)
    for k in range(7): c.blob(20 + rs.uniform(-9, 9), 33 + rs.uniform(-4, 2), rs.uniform(2, 4.4), rs.uniform(1.8, 3), s, 0, 4, seed=k)
    return c.edge()
def wasp(f):
    c = C(40, 40); g = R('gold'); c.blob(20, 20, 2.6, 1.8, g, 1, 5); c.px(20, 20, INK); c.px(22, 20, INK); c.px(18, 18 - f, (230, 240, 255), 200); c.px(20, 17 - f, (230, 240, 255), 200); return c

def comb():
    """A wasps' nest in the wall: papery layers with holes in them. For the rock's own pictures (stuffs.png)."""
    out = []; r = R('fur_cream'); d = R('straw')
    for v in range(4):
        c = C(16, 16); rs = np.random.RandomState(300 + v); c.blob(8 + rs.uniform(-.6, .6), 8, 6.8, 6.4, r, 0, 4)
        for y in range(16):
            for x in range(16):
                if c.a[y, x, 3] and (y + int(math.sin(x * .7 + v) * 1.2)) % 4 == 0: c.px(x, y, d[1])
        for k in range(4): x, y = rs.randint(4, 12), rs.randint(4, 12); c.px(x, y, INK); c.px(x + 1, y, (60, 40, 30)); c.px(x, y + 1, (60, 40, 30))
        out.append(np.clip(c.edge((30, 18, 16), 190).a, 0, 255).astype(np.uint8))
    return out

if __name__ == '__main__':
    P = {'dg_beam': [beam()], 'dg_rod': [rod()], 'dg_keg': [keg(0), keg(1), keg(2)], 'dg_lift': [lift()], 'dg_hatch': [hatch()], 'dg_cage': [cage()], 'dg_cage_front': [cage_front()], 'dg_digger': [digger(s, f) for s in range(3) for f in range(2)], 'dg_drill': [drill(f) for f in range(4)], 'dg_helper': [helper(f) for f in range(2)],
         'dg_lode_ore': [lode('ore_iron_big')], 'dg_lode_coal': [lode('ore_coal_big')], 'dg_lode_mithril_ore': [lode('ore_mithril_big')], 'dg_lode_adamant_ore': [lode('ore_adamant_big')], 'dg_gem_2': [gem('magic_green')], 'dg_gem_3': [gem('magic_blue')], 'dg_gem_4': [gem('magic_violet')], 'dg_mother': [mother(0), mother(1)]}
    W = 512; x = y = h = 0; sheet = Image.new('RGBA', (W, 640)); info = {}
    for n, fr in P.items():
        w0 = fr[0].w; h0 = fr[0].h
        if x + w0 * len(fr) > W: x = 0; y += h + 1; h = 0
        for i, c in enumerate(fr): sheet.paste(c.im(), (x + i * w0, y))
        info[n] = [x, y, w0, h0, len(fr)]; x += w0 * len(fr) + 1; h = max(h, h0)
    sheet = sheet.crop((0, 0, W, y + h)); out = ROOT + '/assets/dig/'; sheet.save(out + 'things.png'); json.dump(info, open(ROOT + '/data/dig_things.json', 'w'), indent=0)
    p = json.load(open(ROOT + '/data/props.json')); solid = {'dg_beam': 0}
    for n, (a, b, w, hh, k) in info.items():
        if n in ('dg_cage', 'dg_cage_front', 'dg_lift', 'dg_digger'): continue
        p[n] = {'x': a, 'y': b, 'w': w, 'h': hh, 'solid': solid.get(n, 1), 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': [5, 2] if 'lode' in n else ([1, 1]), 'sheet': 'dig/things'}
    json.dump(p, open(ROOT + '/data/props.json', 'w'))
    rows = [[thorn(v, 0) for v in range(4)] + [thorn(v, 1) for v in range(6)], [heart(f) for f in range(4)], [ghost(f) for f in range(4)], [rock(0), rock(1), rubble(1), rubble(2)], [wasp(0), wasp(1)]]; D = Image.new('RGBA', (400, 40 * len(rows)))
    for j, r in enumerate(rows):
        for i, c in enumerate(r): D.paste(c.im(), (i * 40, j * 40))
    D.save(out + 'danger.png')
    # what lies in the rock: the first eight as they were, and everything the layers added
    from art500_dig import stuff, sunk, grid, R as RR, Cell, rim
    def flakes(rn, seed, n=6):
        g = RR(rn); row = []; rs = np.random.RandomState(seed)
        for v in range(4):
            c = Cell()
            for k in range(n):
                X, Y, m = rs.randint(2, 13), rs.randint(2, 13), rs.randint(2, 5)
                for i in range(m): c.px(X + i, Y + i // 2 - 1, (16, 10, 10), 130); c.px(X + i, Y + i // 2, g[-1] if i == 0 else g[-2]); c.px(X + i, Y + i // 2 + 1, g[1])
            row.append(c.a)
        return row
    vein = lambda rn, seed, n=14, keep=6, **k: [sunk(seed + v, RR(rn), n, keep, **k) for v in range(4)]
    S = stuff() + [vein('gold', 501, 12, 5, glow=(255, 190, 80)), vein('basalt', 511, 16, 6, lift=1), vein('salt', 521, 13, 6), vein('petal_white', 531, 18, 5, sx=.8), vein('crystal_pink', 541, 20, 6, sx=1.35, sy=.8, glow=(255, 160, 220)), vein('mithril', 551, 13, 6, glow=(130, 220, 240)), vein('silver', 561, 18, 5, sx=1.2, sy=.9, glow=(220, 226, 255)), vein('magic_green', 571, 12, 6, sx=1.2, sy=.85, glow=(110, 240, 150)),
        vein('magic_gold', 581, 20, 6, sx=1.35, sy=.8, glow=(255, 230, 140)), vein('crystal_blue', 591, 20, 7, sx=1.4, sy=.75), vein('cloth_yellow', 601, 15, 6), vein('obsidian', 611, 11, 5, lift=1), vein('petal_blue', 621, 14, 6), vein('cloth_navy', 631, 13, 6, lift=1), flakes('gold', 641, 9), [None] * 4, vein('magic_violet', 661, 20, 7, sx=1.35, sy=.8, glow=(190, 130, 255)), comb()]
    geo = []
    for v in range(4):                                               # a geode: a grey shell broken open, crystals inside
        c = C(16, 16); c.blob(8, 8, 7.4, 7.0, R('stone'), 0, 5, rough=.8, seed=v); c.blob(8.4, 8.6, 4.8, 4.4, [(30, 16, 50)] * 2, 0, 1)
        for x, y, w, h, l in ((6, 12, 3, 6, .1), (9, 12, 3, 7, 0), (11, 11, 3, 5, -.1)): c.shard(x, y, w, h, l, R('crystal_violet' if v % 2 else 'crystal_pink'))
        geo.append(np.clip(c.edge((20, 12, 18), 170).a, 0, 255).astype(np.uint8))
    S[23] = geo; assert len(S) == 26, len(S); grid(S).save(out + 'stuffs.png')
    if 'look' in sys.argv:
        L = Image.new('RGBA', (1560, 1500), (70, 56, 48, 255)); q = sheet.resize((sheet.width * 3, sheet.height * 3), 0); L.alpha_composite(q, (0, 0)); q = D.resize((D.width * 2, D.height * 2), 0); L.alpha_composite(q, (0, sheet.height * 3 + 6)); g = grid(S); q = g.resize((g.width * 3, g.height * 3), 0)
        half = q.crop((0, 0, q.width, q.height // 2)); L.alpha_composite(half, (830, sheet.height * 3 + 6)); L.alpha_composite(q.crop((0, q.height // 2, q.width, q.height)), (1050, sheet.height * 3 + 6)); L.convert('RGB').save('/tmp/dg0/things.png'); print(sheet.size)
