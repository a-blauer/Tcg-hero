# 1.14.0: the eleven travel tools (src/travel.gd) and the little mark of the Grand Card Hall, each drawn once in flat planes on a 48-unit board and cut to
# 48, 24 and 16 pixels: every pixel takes the commonest plane under it, so nothing is blurred, then one dark line goes round.
#   python3 art240_tools.py          assets/ui/travel48.png, travel24.png, travel16.png and data/travel*.json; and the pictures of what they get you past
#   python3 art240_tools.py look     /tmp/tl.png
import sys, os, json, math, random
import numpy as np
from PIL import Image, ImageDraw
from art171_trees import ramp, R
K = 16
class V:
    def __init__(s): s.im = Image.new('RGBA', (48 * K, 48 * K)); s.d = ImageDraw.Draw(s.im)
    def c(s, r, i): return (*ramp(r)[i], 255) if isinstance(r, str) else (*r, 255)
    def poly(s, pts, r, i=0): s.d.polygon([(x * K, y * K) for x, y in pts], s.c(r, i))
    def el(s, cx, cy, rx, ry, r, i=0): s.d.ellipse([(cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K], s.c(r, i))
    def line(s, pts, w, r, i=0):
        s.d.line([(x * K, y * K) for x, y in pts], s.c(r, i), int(w * K), joint='curve')
        for x, y in (pts[0], pts[-1]): s.el(x, y, w / 2, w / 2, r, i)
    def arc(s, cx, cy, rx, ry, a0, a1, w, r, i=0, n=40): s.line([(cx + math.cos(a0 + (a1 - a0) * k / n) * rx, cy + math.sin(a0 + (a1 - a0) * k / n) * ry) for k in range(n + 1)], w, r, i)
    def rect(s, x, y, w, h, r, i=0): s.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], r, i)
    def cut(s, n):
        a = np.asarray(s.im); m = 48 * K // n; o = np.zeros((n, n, 4), np.uint8)
        for y in range(n):
            for x in range(n):
                b = a[y * m:(y + 1) * m, x * m:(x + 1) * m].reshape(-1, 4); f = b[b[:, 3] > 0]
                if len(f) * 2 < len(b): continue
                u, k = np.unique(f, axis=0, return_counts=True); o[y, x] = u[k.argmax()]
        q = np.pad(o[..., 3] > 0, 1); ring = ~q[1:-1, 1:-1] & (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
        ink = (36, 26, 40, 255); o[ring] = ink; return Image.fromarray(o)

def shears(v):
    for sx in (1, -1):
        m = lambda x: 24 + (x - 24) * sx
        v.poly([(m(23), 28), (m(27), 27), (m(38), 6), (m(37), 3), (m(33), 5)], 'steel', 4); v.poly([(m(23), 28), (m(25), 28), (m(37), 4), (m(33), 5)], 'steel', 5 if sx > 0 else 3)
        v.arc(m(15), 38, 7.2, 6.6, 0, 6.3, 3.6, 'cloth_red', 2); v.arc(m(15), 38, 7.2, 6.6, 3.0, 4.9, 1.6, 'cloth_red', 4); v.line([(m(23), 28), (m(19), 33)], 4, 'cloth_red', 2)
    v.el(24, 27, 2.6, 2.6, 'brass', 4); v.el(23.4, 26.4, 1.1, 1.1, 'brass', 5)
def smoker(v):
    v.poly([(29, 20), (44, 14), (45, 41), (29, 41)], 'leather', 1); v.poly([(29, 20), (44, 14), (44.4, 20), (29, 25)], 'leather', 3)
    for k in range(3): v.line([(30 + k * 5, 24 - k * 1.4), (30 + k * 5, 40)], 1.3, 'leather', 0)
    v.rect(9, 20, 20, 22, 'copper', 2); v.rect(9, 20, 6, 22, 'copper', 4); v.rect(24, 20, 5, 22, 'copper', 1); v.rect(8, 40, 22, 3.4, 'copper', 1); v.rect(8, 19, 22, 3, 'copper', 3)
    v.poly([(9, 19), (29, 19), (21, 9), (11, 8), (9, 12)], 'copper', 3); v.poly([(9, 19), (14, 19), (13, 9), (9, 12)], 'copper', 4); v.el(11.5, 9, 3.6, 2.4, 'copper', 0)
    v.el(10, 5, 4.2, 3, 'cloth_white', 3); v.el(16, 3.6, 3.4, 2.6, 'cloth_white', 4); v.el(5, 2.8, 2.6, 2, 'cloth_white', 2)
def bridge(v):
    for k in range(5):
        y = 11 + k * 6; x = 6 + (k % 2) * 1.5; v.rect(x, y, 35, 5, 'wood', 3); v.rect(x, y, 35, 1.7, 'wood', 5); v.rect(x, y + 3.7, 35, 1.5, 'wood', 1); v.el(x + 35, y + 2.5, 1.7, 2.6, 'wood_light', 4)
    for x in (13, 31):
        v.line([(x, 8), (x + 1.4, 24), (x, 43)], 3.6, 'straw', 2); v.line([(x - .8, 8), (x + .5, 24), (x - .8, 43)], 1.4, 'straw', 4)
    v.arc(22, 9, 9, 5.5, 3.14, 6.28, 3, 'straw', 3)
def mudshoes(v):
    for cx, cy in ((15.5, 25), (33, 21.5)):
        v.el(cx, cy, 9.6, 17, 'wood', 2); v.el(cx - .8, cy - .6, 8, 15.4, 'wood_light', 3)
        for k in range(-2, 3): v.line([(cx - 7.4, cy + k * 5.6), (cx + 7, cy + k * 5.6)], 1.5, 'wood', 2)
        v.line([(cx, cy - 14), (cx, cy + 14)], 1.4, 'wood', 2); v.poly([(cx - 6, cy - 4), (cx + 6, cy - 4), (cx + 5, cy + 6), (cx - 5, cy + 6)], 'leather', 2); v.poly([(cx - 6, cy - 4), (cx + 6, cy - 4), (cx + 5.6, cy - 1), (cx - 5.6, cy - 1)], 'leather', 4)
    v.el(11, 41, 4, 2.4, 'mud', 3); v.el(38, 38, 4, 2.6, 'mud', 3)
def mask(v):
    v.arc(24, 18, 19, 14, 3.5, 5.9, 4, 'leather', 2); v.poly([(9, 15), (39, 15), (38, 28), (31, 38), (17, 38), (10, 28)], 'cloth_teal', 1); v.poly([(9, 15), (24, 15), (22, 38), (17, 38), (10, 28)], 'cloth_teal', 2)
    for cx in (16, 32): v.el(cx, 20, 6.4, 6, 'brass', 2); v.el(cx, 20, 4.6, 4.2, 'magic_green', 1); v.el(cx - 1.2, 18.7, 2, 1.7, 'magic_green', 4)
    for cx in (13, 35): v.el(cx, 36, 7, 7, 'iron', 2); v.el(cx - .8, 35.2, 5.4, 5.4, 'iron', 4); v.el(cx, 36, 3, 3, 'iron', 1)
    v.el(24, 34, 4.6, 4, 'brass', 2); v.el(23.3, 33.2, 2.7, 2.3, 'brass', 4)
def rig(v):
    for k in range(4): v.arc(21, 29, 13.5 - k * .4, 13 - k * .4, 0, 6.3, 6.4 - k * 1.7, 'straw', [1, 2, 3, 4][k])
    for k in range(14): a = k * .449; v.line([(21 + math.cos(a) * 10.6, 29 + math.sin(a) * 10.2), (21 + math.cos(a + .2) * 16, 29 + math.sin(a + .2) * 15.4)], 1, 'straw', 1)
    v.line([(31, 38), (39, 13)], 3.4, 'steel', 2); v.line([(30.4, 37.6), (38.4, 12.6)], 1.3, 'steel', 5)
    v.arc(32.5, 14, 7.5, 9, 3.5, 6.2, 3.4, 'steel', 3); v.arc(45, 15, 6, 8, 3.2, 5.4, 3.2, 'steel', 2); v.el(31, 39, 3.2, 3.2, 'steel', 3); v.el(31, 39, 1.4, 1.4, 'steel', 0)
def goggles(v):
    v.poly([(2, 19), (46, 19), (46, 29), (2, 29)], 'leather', 2); v.poly([(2, 19), (46, 19), (46, 22), (2, 22)], 'leather', 4)
    for cx in (14, 34): v.el(cx, 24.5, 11.6, 11, 'brass', 1); v.el(cx - .6, 23.8, 10.4, 9.8, 'brass', 3); v.el(cx - 1.2, 23, 9.6, 9, 'brass', 5); v.el(cx, 24.5, 8.4, 7.8, 'cloth_orange', 1); v.el(cx + .6, 25.6, 7.2, 6.2, 'cloth_orange', 3); v.poly([(cx - 5, 26), (cx + 1, 18), (cx + 4, 18.6), (cx - 3, 28.6)], 'cloth_yellow', 4)
    v.rect(21.6, 22, 5, 5, 'brass', 3)
def lantern(v):
    v.arc(24, 11, 8, 8.4, 3.14, 6.28, 2.6, 'iron', 3); v.poly([(14, 15), (34, 15), (30, 9), (18, 9)], 'iron', 2); v.poly([(14, 15), (22, 15), (22, 9), (18, 9)], 'iron', 4); v.rect(12, 14, 24, 3.4, 'iron', 3)
    v.poly([(14, 17), (34, 17), (36, 38), (12, 38)], 'magic_teal', 1); v.el(24, 28, 9, 10, 'magic_teal', 2); v.el(24, 29, 6, 8, 'magic_teal', 3); v.poly([(24, 18), (29, 30), (24, 36), (19, 30)], 'magic_teal', 4); v.el(24, 31, 2.4, 3.4, (255, 255, 255))
    for x in (13.2, 34.8): v.line([(x, 17), (x - (1.2 if x < 24 else -1.2), 38)], 2.4, 'iron', 3 if x < 24 else 1)
    v.rect(10, 37.6, 28, 5, 'iron', 2); v.rect(10, 37.6, 28, 1.8, 'iron', 4)
def charge(v):
    v.el(23, 29, 16, 15.4, 'cloth_navy', 1); v.el(21.6, 27.6, 14, 13.4, 'cloth_blue', 2); v.el(18, 24, 8, 7.4, 'magic_blue', 3); v.el(15.4, 21.4, 3.4, 3, 'ice', 4)
    v.poly([(28, 11), (35, 16), (32, 20), (25, 15)], 'iron', 3); v.line([(32, 13), (36, 7), (41, 7.4)], 2.4, 'straw', 3); v.el(42.6, 6.6, 3.6, 3.6, 'magic_blue', 3); v.el(42.6, 6.6, 1.8, 1.8, (255, 255, 255))
    for a in range(3): t = a * math.pi / 3 + .52; v.line([(24 - math.cos(t) * 7, 31 - math.sin(t) * 7), (24 + math.cos(t) * 7, 31 + math.sin(t) * 7)], 1.9, 'snow', 7)
    v.poly([(7, 36), (14, 42), (24, 44.6), (33, 42), (39, 35), (36, 41), (30, 45), (18, 45), (10, 41)], 'ice', 4)
def rod(v):
    v.rect(22, 10, 4, 32, 'copper', 2); v.rect(22, 10, 1.6, 32, 'copper', 4); v.el(24, 8.6, 5, 5, 'copper', 2); v.el(23, 7.6, 3.4, 3.4, 'copper', 4)
    for k in range(4): v.line([(18.6, 20 + k * 4.6), (29.4, 18.4 + k * 4.6)], 2.6, 'copper', 1 if k % 2 else 3)
    v.poly([(13, 45), (35, 45), (30, 39), (18, 39)], 'slate', 2); v.poly([(13, 45), (22, 45), (22, 39), (18, 39)], 'slate', 4)
    for sx in (1, -1):
        m = lambda x: 24 + (x - 24) * sx
        v.poly([(m(31), 4), (m(38), 9), (m(35.4), 10.4), (m(42), 17), (m(33.6), 12.4), (m(36), 10.8)], 'magic_gold' if sx > 0 else 'magic_violet', 4 if sx > 0 else 3)
def coat(v):
    v.poly([(15, 14), (33, 14), (42, 22), (44, 37), (36, 38), (35, 45), (13, 45), (12, 38), (4, 37), (6, 22)], 'cloth_brown', 2); v.poly([(15, 14), (23, 14), (22, 45), (13, 45), (12, 38), (4, 37), (6, 22)], 'cloth_brown', 3)
    v.line([(12, 24), (12.6, 37)], 1.8, 'cloth_brown', 1); v.line([(36, 24), (35.4, 37)], 1.8, 'cloth_brown', 0)
    v.el(24, 12, 12, 9.4, 'fur_cream', 2); v.el(23, 11, 11, 8.4, 'fur_cream', 4); v.el(24, 13.6, 7, 6, 'cloth_brown', 0)
    v.rect(21.4, 20, 5.2, 25, 'fur_cream', 3); v.rect(21.4, 20, 2.2, 25, 'fur_cream', 4)
    for x in (3, 35.6): v.poly([(x, 34), (x + 9.4, 34.4), (x + 9.4, 40), (x, 39.4)], 'fur_cream', 4 if x < 20 else 2)
    v.rect(12.4, 41, 23.2, 5, 'fur_cream', 3); v.rect(12.4, 41, 12, 5, 'fur_cream', 4)
def hall(v):
    v.rect(4, 40, 40, 5, 'stone_warm', 3); v.rect(4, 40, 40, 1.8, 'stone_warm', 5); v.rect(7, 25, 34, 15, 'stone_warm', 4); v.rect(30, 25, 11, 15, 'stone_warm', 3)
    for x in (10, 17, 28, 35): v.rect(x, 26, 3.4, 14, 'marble', 4); v.rect(x + 2.2, 26, 1.2, 14, 'marble', 2)
    v.rect(21.4, 29, 5.4, 11, 'cloth_navy', 1); v.poly([(4, 25.6), (44, 25.6), (24, 15)], 'marble', 3); v.poly([(9, 24.4), (39, 24.4), (24, 17)], 'marble', 4); v.rect(4, 24.6, 40, 2.4, 'marble', 4)
    v.poly([(13, 17.4), (13.6, 11), (18, 5.6), (24, 3.6), (30, 5.6), (34.4, 11), (35, 17.4), (24, 13)], 'cloth_teal', 2); v.poly([(13, 17.4), (13.6, 11), (18, 5.6), (24, 3.6), (22, 13.6)], 'cloth_teal', 3); v.line([(24, 5), (24, 1.6)], 2.2, 'gold', 4); v.el(24, 22, 2, 1.8, 'gold', 4)
DRAW = {'forest': shears, 'autumn': smoker, 'coast': bridge, 'swamp': mudshoes, 'fungal': mask, 'steppe': rig, 'desert': goggles, 'barrens': lantern, 'volcanic': charge, 'crystal': rod, 'tundra': coat, 'hall': hall}

SW, SH = 372, 92
GROUND = {'forest': 'grass_forest', 'autumn': 'grass_autumn', 'coast': 'grass_autumn', 'swamp': 'grass_swamp', 'fungal': 'moss_fungal', 'steppe': 'grass_steppe', 'desert': 'desert', 'barrens': 'barrens', 'volcanic': 'ash', 'crystal': 'ground_crystal', 'tundra': 'snow'}
def scene(z):
    """What the tool gets you past, seen head on: the near ground, the thing itself, haze."""
    import art240_borders as B
    from art171_rocks import boulder
    from art171_trees import Pic, leaf_field
    g = ramp(GROUND[z]); r = random.Random(z); im = Image.new('RGBA', (SW, SH)); a = np.zeros((SH, SW, 4), np.uint8); f = leaf_field(SW, SH, 5, (4, 1)); f2 = leaf_field(SW, SH, 9, (9, 3))
    for y in range(SH):
        for x in range(SW): s = 4 + (f[y, x] > .7) - (f[y, x] < -.8) - (f2[y, x] > .55); a[y, x] = (*g[max(1, min(7, s))], 255)
    im = Image.fromarray(a); kinds = {'forest': 'bramble', 'autumn': 'wasps', 'swamp': 'mire', 'fungal': 'spores', 'desert': 'sandstorm', 'barrens': 'ghosts', 'crystal': 'lightning', 'tundra': 'blizzard'}
    if z in kinds:
        k = kinds[z]; at = [(x * (26 if k == 'bramble' else 34) + r.uniform(-5, 5), y) for y in ((20, 38, 56, 72) if k != 'mire' else (24, 44, 64)) for x in range(-1, 16)]; 
        if k not in ('bramble', 'mire'): at = [p for p in at if r.random() < .58]
        for x, y in sorted(at, key=lambda p: p[1]):
            s = Image.fromarray(B.FN[k](r.choice([0, 0, 0, 0, 2, 3, 3, 1]) if k == 'mire' else r.randrange(4), 0)); im.alpha_composite(s, (max(0, int(x)), max(0, int(y) - 40)), (max(0, -int(x)), max(0, 40 - int(y)))) if x > -47 and x < SW - 1 else None
        if k in ('spores', 'sandstorm', 'ghosts', 'blizzard', 'lightning'):
            col = {'spores': (166, 224, 140), 'sandstorm': (230, 189, 120), 'ghosts': (196, 220, 234), 'blizzard': (246, 250, 255), 'lightning': (60, 48, 104)}[k]; air = B.air()
            for i in range(26):
                c = air.crop((r.randrange(4) * 96, 0, 0, 0)) if False else air.crop(((q := r.randrange(4)) * 96, 0, q * 96 + 96, 48)); c = Image.merge('RGBA', [Image.new('L', c.size, v) for v in col] + [c.split()[3].point(lambda v: int(v * .5))]).resize((144, 66), 1); x, y = r.randrange(-60, SW - 40), r.randrange(-30, SH - 44)
                im.alpha_composite(c, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
            if k == 'ghosts':
                for i in range(7): fr = air.crop(((4 + i % 6) * 16, 48, (5 + i % 6) * 16, 72)); im.alpha_composite(fr, (18 + i * 51 + r.randrange(14), 12 + r.randrange(44)))
            if k in ('sandstorm', 'blizzard'):
                d = ImageDraw.Draw(im)
                for i in range(130): x, y, l = r.randrange(SW), r.randrange(SH), r.randrange(3, 12); d.line([(x, y), (x + l, y)], (255, 255, 255, 255) if k == 'blizzard' else (250, 224, 160, 255))
            if k == 'lightning':
                d = ImageDraw.Draw(im)
                for i in range(7):
                    x, y = 20 + i * 52, 10 + r.randrange(10); pts = [(x, y)]
                    for q in range(5): pts.append((pts[-1][0] + r.randrange(5, 12), pts[-1][1] + r.randrange(-8, 9)))
                    d.line(pts, (150, 130, 255, 255), 3); d.line(pts, (255, 255, 255, 255), 1)
        if k == 'wasps':
            air = B.air()
            for i in range(26): fr = air.crop(((i % 4) * 16, 48, (i % 4 + 1) * 16, 64)); im.alpha_composite(fr if i % 2 else fr.transpose(0), (r.randrange(SW - 16), r.randrange(SH - 24)))
    else:
        p = Pic(SW, SH)
        if z == 'steppe':
            c = ramp('stone_warm')
            for row, (y, h) in enumerate(((44, 30), (62, 26), (80, 22))):
                for i in range(20): boulder(p, i * 20 + r.uniform(-4, 4) + (row % 2) * 10, y + r.uniform(-2, 2), r.uniform(10, 14), h * r.uniform(.5, .62), c, i * 7 + row * 31, seams=True)
            p.outline({1: c[0]}); im.alpha_composite(Image.fromarray(p.a))
        else:
            w = ramp('water' if z == 'coast' else 'lava'); n = len(w); d = np.asarray(im).copy(); f = leaf_field(SW, SH, 21, (11, 1)); f3 = leaf_field(SW, SH, 33, (16, 5)); bank = ramp('dirt' if z == 'coast' else 'basalt')
            for x in range(SW):
                y0 = 12 + 3 * math.sin(x * .05) + 2 * math.sin(x * .17); y1 = 78 + 3 * math.sin(x * .043 + 2) + 2 * math.sin(x * .2)
                for y in range(SH):
                    if y0 <= y < y1:
                        if y < y0 + 5: d[y, x, :3] = bank[max(0, min(len(bank) - 1, 3 - int(y - y0) // 2))]
                        else: s = (2 if z == 'coast' else 2) + (f3[y, x] > .2) + (f[y, x] > .72) * 2 - (f3[y, x] < -.6); s = n - 1 if y < y0 + 7 and z == 'coast' else s; d[y, x, :3] = w[max(1, min(n - 1, int(s)))]
                    elif y1 <= y < y1 + 1.5: d[y, x, :3] = g[6]
            im = Image.fromarray(d)
            for i in range(9):
                p = Pic(40, 26); boulder(p, 20, 22, r.uniform(6, 13), r.uniform(5, 8), ramp('stone' if z == 'coast' else 'basalt'), i * 9 + 4); p.outline({1: ramp('stone' if z == 'coast' else 'basalt')[0]}); x, y = int(i * 42 + r.uniform(-8, 8)), r.randrange(16, 58); im.alpha_composite(Image.fromarray(p.a), (max(0, x), y))
    return im.convert('RGB')
def main():
    pics = {k: V() for k in DRAW}
    for k in DRAW: DRAW[k](pics[k])
    look = 'look' in sys.argv; big = Image.new('RGBA', (12 * 48 * 2, 200 + 11 * 0), (222, 205, 170, 255))
    for n in (48, 24, 16):
        sh = Image.new('RGBA', (n * 12, n)); js = {}
        for i, k in enumerate(DRAW): sh.paste(pics[k].cut(n), (i * n, 0)); js[k] = [i * n, 0, n, n]
        if look: q = sh.resize((sh.width * 2, sh.height * 2), 0); big.alpha_composite(q, (0, {48: 0, 24: 104, 16: 158}[n]))
        else: sh.save(R + '/assets/ui/travel%d.png' % n); json.dump(js, open(R + '/data/travel%d.json' % n, 'w'))
    zs = [k for k in DRAW if k != 'hall']; sc = Image.new('RGB', (SW, SH * len(zs)))
    for i, z in enumerate(zs): sc.paste(scene(z), (0, i * SH))
    if look: big.save('/tmp/tl.png'); sc.save('/tmp/ts.png')
    else: sc.save(R + '/assets/ui/travel_scenes.png')
if __name__ == '__main__': main()
