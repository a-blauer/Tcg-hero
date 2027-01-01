"""How the people you meet underground came down: a rope ladder out of a hole in the roof, its foot pegged down in what fell from there, and a rope with a hook for whoever brought goods.
    python3 art521_ladder.py        writes assets/dig/ladder.png: the ladder (0, 0, 30, 176), the hoist (31, 0, 24, 176), the ladder's foot (56, 0, 46, 22), and where one has broken (2.1.3): the torn end (104, 0, 30, 34) and what lies under it (104, 40, 54, 26); somebody's pack (104, 70, 26, 24); a heap of earth (104, 96, 34, 34), which data/props.json then shows for `spoil_heap`
    python3 art521_ladder.py look   the same, and /tmp/dg0/ladder.png to look at
src/dig_ladder.gd puts them up, lets them sway a little and puts the light round them."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art520_things import C, WD, WL, IR, BR, RO, R, INK, ROOT
H = 176; FADE = 64                                             # it goes up out of sight: the top of it fades into the dark of the hole


def fade(c):
    for y in range(FADE):
        k = max(0.0, min(1.0, (y - 6) / (FADE - 6.0))); k = round(k * 9) / 9.0; c.a[y, :, 3] *= k
    return c


def ladder():
    c = C(30, H); rs = np.random.RandomState(7)
    for x in (7, 21):                                          # two ropes, twisted: a light strand, a dark one, by turns
        for y in range(H):
            t = (y // 2 + (0 if x == 7 else 1)) % 3; c.px(x, y, RO[3 if t == 0 else 2]); c.px(x + 1, y, RO[1 if t == 2 else 2])
    y = H - 8
    while y > -4:                                              # rungs: round poles, worn pale in the middle where the boots go, tied on at both ends
        j = int(rs.randint(-1, 2)) if y < H - 20 else 0
        for i in range(20):
            x = 5 + i; dy = y + (j if i < 7 else 0 if i < 14 else -j) // 1; mid = 6 <= i <= 13
            c.px(x, dy, WD[5 if mid else 4]); c.px(x, dy + 1, WD[4 if mid else 3]); c.px(x, dy + 2, WD[2 if mid else 1])
        for x, e in ((6, j), (20, -j)):
            for q in range(4): c.px(x + q, y + e - 1, RO[3 if q in (1, 2) else 2]); c.px(x + q, y + e + 3, RO[1])
            c.px(x, y + e, RO[2]); c.px(x + 3, y + e + 1, RO[1]); c.px(x + 1, y + e + 1, RO[3]); c.px(x + 2, y + e, RO[2])
        y -= 9
    # a lamp on a hook, half way up a man
    lx, ly = 0, H - 62
    c.rect(lx + 5, ly, 2, 3, IR, 3, False); c.rect(lx + 2, ly + 3, 8, 2, BR, 4); c.rect(lx + 1, ly + 12, 10, 2, BR, 3)
    for yy in range(5, 12):
        for xx in range(2, 10): c.px(lx + xx, ly + yy, (255, 236, 160) if 4 <= xx <= 7 and 6 <= yy <= 10 else (247, 176, 74))
    c.px(lx + 5, ly + 8, (255, 255, 236)); c.px(lx + 6, ly + 8, (255, 255, 236)); c.px(lx + 5, ly + 9, (255, 255, 236))
    for yy in range(5, 12): c.px(lx + 1, ly + yy, BR[2]); c.px(lx + 10, ly + yy, BR[1])
    return fade(c.edge())


def hoist():
    c = C(24, H)
    for y in range(H - 38):
        t = (y // 2) % 3; c.px(11, y, RO[3 if t == 0 else 2]); c.px(12, y, RO[1 if t == 2 else 2])
    y = H - 38; c.rect(10, y, 4, 4, IR, 4); c.px(13, y + 4, IR[3]); c.px(13, y + 5, IR[2]); c.px(12, y + 6, IR[3]); c.px(11, y + 6, IR[4]); c.px(10, y + 5, IR[4])      # an iron hook
    top = H - 24
    c.line(11, y + 7, 4, top, RO[2], 1); c.line(12, y + 7, 19, top, RO[1], 1)
    c.rect(3, top, 18, 14, WL, 2, grain=.10, seed=4); c.rect(3, top, 18, 3, WL, 3); c.rect(3, top + 11, 18, 3, WL, 1)
    for x in (3, 18): c.rect(x, top, 3, 14, WL, 3)
    c.line(6, top + 10, 17, top + 3, WL[1], 2)
    for q in ((4, top + 1), (19, top + 1), (4, top + 12), (19, top + 12)): c.px(*q, IR[5])
    for yy in range(14): c.px(7, top + yy, RO[2]); c.px(16, top + yy, RO[2])      # the sling round it
    return fade(c.edge())


def foot():
    c = C(46, 22); s = R('stone'); e = R('earth') if 'earth' in __import__('art180_walls').RAMPS else R('wood')
    for (x, y, a, b, r, sd) in ((9, 14, 7, 4.4, s, 1), (37, 15, 6.4, 4.0, s, 2), (17, 17.5, 4.4, 2.6, s, 3), (30, 18, 5.0, 2.4, s, 4), (3.5, 17.5, 3.0, 2.0, s, 5), (42.5, 18.5, 2.8, 1.8, s, 6)):
        c.blob(x, y, a, b, r, 1, len(r) - 2, rough=.7, seed=sd)
    for x in (12, 31): c.rect(x, 5, 3, 9, WD, 3); c.px(x + 1, 4, WD[5]); c.px(x + 1, 5, WD[5])      # two pegs, with the rope's ends round them
    for x in (11, 30):
        for q in range(5): c.px(x + q, 9, RO[3 if q in (1, 3) else 2]); c.px(x + q, 10, RO[1])
    c.line(20, 19, 25, 20, RO[2], 1); c.line(25, 20, 28, 18, RO[1], 1)
    return c.edge().shade(23, 18, 22, 3.4, 80)


def rung(c, x0, y0, x1, y1, pale=True):
    """A pole of the ladder, lying or hanging any way: lit along its upper edge."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1; up = abs(x1 - x0) >= abs(y1 - y0)
    for i in range(n + 1):
        t = i / float(n); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; mid = .3 < t < .7
        for j, k in ((0, 5 if mid and pale else 4), (1, 4 if mid and pale else 3), (2, 2 if mid else 1)): c.px(round(x) + (0 if up else j), round(y) + (j if up else 0), WD[k])
def rope(c, pts, seed=0):
    """A rope along these points, twisted: a light strand and a dark one by turns."""
    k = seed
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / float(n); x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t); k += 1; q = (k // 2) % 3; up = abs(y1 - y0) >= abs(x1 - x0)
            c.px(x, y, RO[3 if q == 0 else 2]); c.px(x + (1 if up else 0), y + (0 if up else 1), RO[1 if q == 2 else 2])
def torn():
    """2.1.3: where the ladder gave way: two ropes with their ends coming apart, the last rung whole, the one under it hanging by one side."""
    c = C(30, 34); rope(c, [(7, 0), (7, 24)]); rope(c, [(21, 0), (21, 13)], 2)
    rung(c, 5, 3, 24, 4)
    for x in (6, 20):
        for q in range(4): c.px(x + q, 2 + (x > 9), RO[3 if q in (1, 2) else 2]); c.px(x + q, 6 + (x > 9), RO[1])
    rung(c, 7, 13, 15, 29)
    for q in range(4): c.px(5 + q, 12, RO[3 if q in (1, 2) else 2]); c.px(5 + q, 16, RO[1])
    for dx, n in ((-2, 5), (0, 7), (2, 4), (3, 6)): c.line(7.5, 24, 7.5 + dx, 24 + n, RO[3 if dx in (0, 3) else 1])
    for dx, n in ((-2, 4), (0, 6), (2, 5)): c.line(21.5, 13, 21.5 + dx, 13 + n, RO[3 if dx == 0 else 1])
    return c.edge()
def heap():
    """And what lies at its foot: the rest of the ropes in loops, rungs every way, and the lamp on its side, gone out."""
    c = C(54, 26)
    rope(c, [(6, 20), (10, 14), (18, 12), (26, 15), (27, 20), (20, 23), (12, 22), (9, 18), (15, 15), (24, 17)]); rope(c, [(30, 21), (35, 15), (43, 14), (48, 18), (45, 22), (37, 23), (33, 19), (40, 16)], 3)
    rung(c, 4, 13, 21, 20); rung(c, 17, 21, 36, 15); rung(c, 28, 11, 46, 17); rung(c, 9, 8, 25, 11); rung(c, 34, 22, 50, 20)
    c.rect(41, 6, 8, 2, BR, 4); c.rect(39, 7, 2, 7, BR, 3, False); c.rect(48, 7, 2, 7, BR, 2, False); c.rect(41, 8, 7, 5, [(52, 42, 40)] * 3, 1, False); c.rect(41, 13, 8, 2, BR, 2); c.px(43, 9, (120, 104, 92)); c.px(44, 9, (120, 104, 92))
    return c.edge()


def pack():
    """2.1.3: a pack somebody dropped running: canvas and leather, a rolled blanket on top, one strap loose on the ground."""
    c = C(26, 24); cv = WL; lt = R('leather') if 'leather' in __import__('art180_walls').RAMPS else WD
    c.blob(13, 14, 9.2, 8.4, cv, 0, 4, rough=.5, seed=3); c.rect(5, 12, 16, 9, cv, 2, False); c.blob(13, 13, 8.4, 5.4, cv, 1, 4)
    c.rect(6, 10, 14, 5, lt, 3); c.rect(6, 14, 14, 1, lt, 1, False)                                             # the flap
    for x in (8, 16): c.rect(x, 10, 2, 9, lt, 2, False); c.rect(x, 15, 2, 2, BR, 4, False)                       # its two straps
    c.rect(4, 4, 18, 6, R('cloth_red'), 2); c.rect(4, 4, 18, 2, R('cloth_red'), 3, False)
    for x in (4, 20): c.blob(x + 1, 7, 2.2, 3.2, R('cloth_red'), 1, 3)
    for x in (8, 16): c.rect(x, 3, 2, 7, lt, 2, False)
    c.line(21, 17, 24, 21, lt[2], 1); c.line(24, 21, 19, 22, lt[1], 1); return c.edge().shade(13, 21, 11, 2.2, 70)


def heap_of_earth():
    """2.1.3: what a digger has thrown out: a heap of loose earth with stones in it and the spade left standing. (The old one was round and smooth, like a ball.)"""
    from art180_walls import RAMPS
    c = C(34, 34); e = R('soil') if 'soil' in RAMPS else (R('earth') if 'earth' in RAMPS else WD); s = R('stone'); rs = np.random.RandomState(11); n = len(e) - 1
    def top(x): u = (x - 16.5) / 16.0; return 31 - 15.5 * max(0.0, 1.0 - abs(u) ** 1.7) ** 0.95 - (1.6 if 9 < x < 15 else 0) + (1.2 if 19 < x < 23 else 0)
    c.rect(20, 3, 2, 18, WD, 4, False); c.rect(17, 1, 8, 2, WD, 4); c.px(21, 5, WD[5])                        # the spade, behind the heap's near side
    for x in range(1, 33):
        for y in range(int(round(top(x))), 32):
            d = y - top(x); u = (x - 16.5) / 16.0; k = 0.62 - 0.42 * u - 0.016 * d + (rs.rand() - .5) * .16; c.px(x, y, e[int(max(1, min(n - 1, round(k * n))))])
    for q in range(26):                                        # clods: each lit from above, dark under
        x = rs.randint(3, 31); y0 = top(x); y = rs.uniform(y0 + 1.0, 31.0) if y0 < 29 else 30.0; r = rs.uniform(1.4, 3.0); c.blob(x, y, r * 1.2, r, e, 1, n)
        for i in range(int(r * 2)): c.px(x - r + i + 1, y + r, e[0])
    for x, y, r in ((8, 25, 2.6), (25, 27, 3.0), (15, 20, 1.9), (29, 30, 1.8), (4, 30, 1.7)): c.blob(x, y, r * 1.25, r, s, 1, len(s) - 2, rough=.5, seed=int(x))
    return c.edge().shade(17, 31, 17, 2.4, 70)


if __name__ == '__main__':
    sh = Image.new('RGBA', (160, H)); sh.paste(ladder().im(), (0, 0)); sh.paste(hoist().im(), (31, 0)); sh.paste(foot().im(), (56, 0)); sh.paste(torn().im(), (104, 0)); sh.paste(heap().im(), (104, 40)); sh.paste(pack().im(), (104, 70)); sh.paste(heap_of_earth().im(), (104, 96)); sh.save(ROOT + '/assets/dig/ladder.png')
    import json; pj = ROOT + '/data/props.json'; p = json.load(open(pj)); p['spoil_heap']['own'] = ['dig/ladder', 104, 96]; json.dump(p, open(pj, 'w'))      # the heap of earth beside a digger's hole looks like one now
    if 'look' in sys.argv:
        os.makedirs('/tmp/dg0', exist_ok=True); bg = Image.new('RGBA', (180, 200), (112, 82, 58, 255)); f = foot().im(); l = ladder().im(); h = hoist().im()
        bg.alpha_composite(f, (40, 172)); bg.alpha_composite(l, (48, 10)); bg.alpha_composite(h, (92, 10)); bg.resize((720, 800), Image.NEAREST).convert('RGB').save('/tmp/dg0/ladder.png')
