# 1.7.2: the third bench atlas: a worktop of its own for every trade, and the things that lie about on it and hang over it.
# Each worktop is a tile that repeats without a seam; each thing is drawn in the palette's ramps, lit from the top left, outlined in a dark step of its own color.
# Writes assets/ui/bench3.png and data/bench3.json ({name: [x, y, w, h]}).
#   python3 art172_bench3.py         and a sheet of everything to $PREVIEW/bench3.png
import json, math, os, random
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
RAMP = {k: [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in v] for k, v in json.load(open(os.path.join(ROOT, 'data', 'palette.json')))['ramps'].items()}
def col(r, s): a = RAMP[r]; return a[max(0, min(len(a) - 1, s))]
S = {}
class C:
    def __init__(s, w, h): s.w, s.h = w, h; s.a = np.zeros((h, w, 4), np.uint8)
    def R(s, x, y, w, h, c, al=255):
        x0, y0, x1, y1 = max(0, int(round(x))), max(0, int(round(y))), min(s.w, int(round(x + w))), min(s.h, int(round(y + h)))
        if x1 > x0 and y1 > y0: s.a[y0:y1, x0:x1, :3] = c; s.a[y0:y1, x0:x1, 3] = al
    def blk(s, x, y, w, h, r, k=3):
        s.R(x, y, w, h, col(r, 0)); s.R(x, y, w - 1, 1, col(r, 1)); s.R(x, y, 1, h - 1, col(r, 1)); s.R(x + 1, y + 1, w - 2, h - 2, col(r, k))
        if h > 3: s.R(x + 1, y + 1, w - 2, 1, col(r, k + 1))
        if w > 3 and h > 4: s.R(x + 1, y + 2, 1, h - 3, col(r, k + 1)); s.R(x + w - 2, y + 2, 1, h - 3, col(r, max(1, k - 1)))
        if h > 4: s.R(x + 2, y + h - 2, w - 3, 1, col(r, max(1, k - 1)))
    def cylv(s, x, y, w, h, r, k=3):
        s.R(x, y, w, h, col(r, 0)); i = w - 2
        if i < 1: return
        a, b = max(1, round(i * .32)), max(2, round(i * .7)); s.R(x + 1, y + 1, a, h - 2, col(r, k + 1)); s.R(x + 1 + a, y + 1, b - a, h - 2, col(r, k)); s.R(x + 1 + b, y + 1, i - b, h - 2, col(r, max(1, k - 1)))
        if i >= 6: s.R(x + 1 + round(i * .18), y + 1, 1, h - 2, col(r, k + 2))
    def cylh(s, x, y, w, h, r, k=3):
        s.R(x, y, w, h, col(r, 0)); i = h - 2
        if i < 1: return
        a, b = max(1, round(i * .32)), max(2, round(i * .7)); s.R(x + 1, y + 1, w - 2, a, col(r, k + 1)); s.R(x + 1, y + 1 + a, w - 2, b - a, col(r, k)); s.R(x + 1, y + 1 + b, w - 2, i - b, col(r, max(1, k - 1)))
        if i >= 6: s.R(x + 1, y + 1 + round(i * .18), w - 2, 1, col(r, k + 2))
    def ell(s, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = 1 - ((y - cy) / max(.5, ry)) ** 2
            if t >= 0: hw = rx * math.sqrt(t); s.R(round(cx - hw), y, round(cx + hw) - round(cx - hw) + 1, 1, c)
    def ball(s, cx, cy, r, ramp, k=3, ry=None):
        ry = ry or r; s.ell(cx, cy, r, ry, col(ramp, 0)); s.ell(cx, cy, r - 1, ry - 1, col(ramp, max(1, k - 1))); s.ell(cx - r * .16, cy - ry * .16, r * .78, ry * .78, col(ramp, k))
        if r >= 4: s.ell(cx - r * .32, cy - ry * .32, r * .36, ry * .36, col(ramp, k + 1))
    def disc(s, cx, cy, r, ramp, k=3, ry=None):
        ry = ry or r; s.ell(cx, cy, r, ry, col(ramp, 0)); s.ell(cx, cy, r - 1, ry - 1, col(ramp, k - 1)); s.ell(cx - .6, cy - .6, r - 1.7, ry - 1.7, col(ramp, k))
    def ring(s, cx, cy, r, ramp, k=3, wd=3):
        s.disc(cx, cy, r, ramp, k)
        for y in range(s.h):
            for x in range(s.w):
                if (x - cx) ** 2 + (y - cy) ** 2 <= (r - wd) ** 2: s.a[y, x] = 0
    def line(s, x0, y0, x1, y1, w, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1): t = i / n; s.R(round(x0 + (x1 - x0) * t) - w // 2, round(y0 + (y1 - y0) * t) - w // 2, w, w, c)
    def bar(s, x0, y0, x1, y1, w, ramp, k=3):
        s.line(x0, y0, x1, y1, w + 2, col(ramp, 0)); s.line(x0, y0, x1, y1, w, col(ramp, k))
        if w >= 3: s.line(x0 - 1, y0 - 1, x1 - 1, y1 - 1, 1, col(ramp, k + 1))
    def poly(s, pts, c):
        ys = [p[1] for p in pts]
        for y in range(math.ceil(min(ys)), math.floor(max(ys)) + 1):
            xs = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if ay != by and min(ay, by) <= y <= max(ay, by): xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if xs: s.R(round(min(xs)), y, round(max(xs)) - round(min(xs)) + 1, 1, c)
def put(n, c): S[n] = Image.fromarray(c.a, 'RGBA')
def noise(w, h, sx, sy, seed):
    r = np.random.RandomState(seed); gw, gh = max(1, w // sx), max(1, h // sy); g = r.rand(gh, gw); g = np.pad(g, ((0, 1), (0, 1)), 'wrap'); X, Y = np.meshgrid(np.arange(w) * gw / w, np.arange(h) * gh / h)
    x0, y0 = X.astype(int), Y.astype(int); fx, fy = X - x0, Y - y0; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return (g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy
def boards(name, ramp, k, w=192, h=128, bh=32, seed=1, seam=0, lean=1):
    c = C(w, h); rnd = random.Random(seed)
    for i in range(h // bh):
        y = i * bh; off = rnd.randrange(0, w, 8); kk = k; c.R(0, y, w, bh, col(ramp, kk)); c.R(0, y, w, 1, col(ramp, kk + 1)); c.R(0, y + bh - 1, w, 1, col(ramp, seam)); c.R(0, y + bh - 2, w, 1, col(ramp, kk - 1))
        for j in range(9):                                                 # grain: long soft lines that wander a pixel
            gx = rnd.randrange(w); gl = rnd.randrange(24, 84); gy = y + rnd.randrange(4, bh - 4)
            for t in range(gl): c.R((gx + t) % w, gy + (1 if gl * .3 < t < gl * .7 else 0), 1, 1, col(ramp, kk - 1))
        for e in (off, (off + w * 5 // 9) % w): c.R(e, y, 1, bh, col(ramp, seam)); c.R((e + 1) % w, y + 1, 1, bh - 2, col(ramp, kk + 1)); [c.R((e + dx) % w, y + dy, 1, 1, col(ramp, 0)) for dx in (-4, 5) for dy in (6, bh - 7)]
    put(name, c)
# ---------------------------------------------------------------- the worktops
boards('top_walnut', 'wood_dark', 2, seed=4); boards('top_maple', 'wood_light', 2, seed=7, bh=32, lean=0); boards('top_scorched', 'bark_dark', 2, seed=9)
boards('top_floor', 'ui_walnut', 2, seed=12, bh=21, h=126)
def stone(name, ramp, k, seed, gw=64, gh=43, h=129):
    c = C(192, h); rnd = random.Random(seed)
    for r in range(h // gh):
        for q in range(192 // gw):
            x = q * gw + (gw // 2 if r % 2 else 0); y = r * gh
            for p in range(gw):
                xx = (x + p) % 192; c.R(xx, y, 1, gh, col(ramp, k)); c.R(xx, y, 1, 1, col(ramp, k + 1)); c.R(xx, y + gh - 1, 1, 1, col(ramp, 0)); c.R(xx, y + gh - 2, 1, 1, col(ramp, k - 1))
            c.R(x % 192, y, 1, gh, col(ramp, 0)); c.R((x + 1) % 192, y + 1, 1, gh - 2, col(ramp, k + 1))
            for j in range(3):                                             # a few hairlines and chips, no blotches
                sx, sy, sl = rnd.randrange(4, gw - 16), rnd.randrange(5, gh - 8), rnd.randrange(4, 12)
                for t in range(sl): c.R((x + sx + t) % 192, y + sy + t // 3, 1, 1, col(ramp, k + 1 if j == 0 else k - 1))
            if rnd.random() < .4: c.R((x + rnd.randrange(3, gw - 6)) % 192, y + gh - 4, 3, 2, col(ramp, k - 1))
    put(name, c)
stone('top_stone', 'stone', 2, 3); stone('top_slate', 'slate', 2, 5, 48, 43); stone('top_tile', 'ui_slate', 3, 8, 32, 32, 128)
c = C(192, 128); n = noise(192, 128, 32, 32, 6)                       # zinc: brushed sheet, soldered seams, a few dull patches
for y in range(128):
    for x in range(192): c.a[y, x, :3] = col('steel', 2); c.a[y, x, 3] = 255
rnd = random.Random(3)
for j in range(70): x, y, l = rnd.randrange(192), rnd.randrange(128), rnd.randrange(10, 46); [c.R((x + t) % 192, y, 1, 1, col('steel', 3 if j % 2 else 1)) for t in range(l)]
for x in (0, 96): c.R(x, 0, 2, 128, col('steel', 1)); c.R(x + 2, 0, 1, 128, col('steel', 4)); [c.R(x - 1 if x else 0, y, 4, 3, col('steel', 3)) for y in range(10, 128, 32)]
put('top_zinc', c)
def cloth(name, ramp, k):                                                 # baize or felt: a fine even nap
    c = C(96, 96); n = noise(96, 96, 24, 24, 2)
    for y in range(96):
        for x in range(96): v = n[y, x]; c.a[y, x, :3] = col(ramp, k + (1 if (x * 7 + y * 13) % 41 == 0 else 0) - (1 if (x * 11 + y * 5) % 37 == 0 else 0)); c.a[y, x, 3] = 255
    put(name, c)
cloth('top_baize', 'cloth_green', 1); cloth('top_felt', 'cloth_navy', 2); cloth('top_velvet', 'cloth_purple', 1)
# ---------------------------------------------------------------- things that lie on a worktop (seen from above)
def shadowed(c, dx=2, dy=3, a=80):
    o = C(c.w + dx, c.h + dy); m = c.a[..., 3] > 0; o.a[dy:, dx:][m] = (*col('shadow', 0), a); o.a[:c.h, :c.w][m] = c.a[m]; return o
def inkjar(name, ramp):
    c = C(24, 24); c.ball(11.5, 11.5, 11, 'ice', 2); c.ell(11.5, 11.5, 8, 8, col(ramp, 1)); c.ell(11, 11, 7, 7, col(ramp, 2)); c.ell(8, 8, 2, 1, col('foam', 2)); put(name, shadowed(c))
for n_, r_ in (('cyan', 'cloth_blue'), ('magenta', 'cloth_pink'), ('yellow', 'cloth_yellow'), ('black', 'ink')): inkjar('jar_' + n_, r_)
c = C(44, 12); c.bar(3, 8, 28, 4, 3, 'wood_light', 3); c.blk(27, 1, 7, 6, 'brass', 3); c.poly([(33, 0), (43, 2), (43, 4), (33, 7)], col('bark', 1)); c.poly([(37, 1), (43, 2), (43, 4), (37, 6)], col('cloth_blue', 2)); put('brush', shadowed(c))
c = C(74, 14); c.blk(0, 0, 74, 12, 'wood_light', 3); [c.R(4 + i * 6, 1, 1, 6 if i % 5 == 0 else 3, col('bark', 1)) for i in range(12)]; put('ruler', shadowed(c))
c = C(40, 7); c.cylh(6, 0, 28, 6, 'cloth_yellow', 3); c.poly([(33, 0), (39, 2), (39, 3), (33, 5)], col('wood_light', 3)); c.R(38, 2, 2, 2, col('ink', 0)); c.cylh(2, 0, 4, 6, 'brass', 3); c.R(0, 1, 3, 4, col('cloth_pink', 2)); put('pencil', shadowed(c))
c = C(30, 40); c.bar(9, 14, 22, 38, 3, 'steel', 4); c.bar(20, 14, 7, 38, 3, 'steel', 3); c.ring(8, 7, 7, 'cloth_red', 3); c2 = C(30, 40); c2.ring(21, 7, 7, 'cloth_red', 3); m = c2.a[..., 3] > 0; c.a[m] = c2.a[m]; c.ball(14.5, 21, 2, 'brass', 3); put('scissors', shadowed(c))
def spool(name, ramp):
    c = C(26, 26); c.disc(12.5, 12.5, 12, 'wood_light', 3); c.disc(12.5, 12.5, 9.5, ramp, 3)
    for r in (8, 6): [c.R(round(12.5 + math.cos(t) * r), round(12.5 + math.sin(t) * r), 1, 1, col(ramp, 1)) for t in np.arange(0, 6.3, .22)]
    c.disc(12.5, 12.5, 4, 'wood_light', 4); c.ell(12.5, 12.5, 1.5, 1.5, col('bark', 0)); put(name, shadowed(c))
spool('spool_red', 'cloth_red'); spool('spool_blue', 'cloth_blue'); spool('spool_white', 'cloth_white')
c = C(30, 26); c.disc(12, 12.5, 12, 'cloth_white', 4); c.disc(12, 12.5, 8.6, 'leather', 2); c.ell(10, 10, 3, 2, col('leather', 4)); c.blk(22, 10, 7, 6, 'cloth_white', 4); put('mug', shadowed(c))
c = C(22, 22); c.disc(10.5, 10.5, 10, 'brass', 3); c.disc(10.5, 10.5, 6.5, 'ui_paper', 4); c.ell(10.5, 10.5, 2.4, 2.4, col('fire', 4)); c.R(10, 10, 2, 2, col('fire', 5)); put('candle', shadowed(c))
c = C(40, 30); c.poly([(2, 6), (30, 1), (38, 20), (10, 28)], col('ui_paper', 1)); c.poly([(3, 7), (29, 2), (36, 19), (11, 26)], col('ui_paper', 3)); [c.line(9 + i, 10 + i * 4, 27 + i, 6 + i * 4, 1, col('ui_paper', 1)) for i in range(4)]; put('note', shadowed(c))
c = C(36, 26); random.seed(5)
for i in range(9): x, y = random.randrange(2, 26), random.randrange(2, 18); c.poly([(x, y + 2), (x + 6, y), (x + 8, y + 5), (x + 2, y + 6)], col('ui_paper', 1)); c.poly([(x + 1, y + 2), (x + 6, y + 1), (x + 7, y + 4), (x + 2, y + 5)], col('ui_paper', 3 + i % 2))
put('scraps', shadowed(c, 1, 2))
c = C(56, 34); c.cylh(0, 6, 54, 22, 'leather', 3); c.disc(48, 17, 10.5, 'leather', 2, 11); [c.R(round(48 + math.cos(t) * t * .75), round(17 + math.sin(t) * t * .8), 1, 1, col('leather', 0)) for t in np.arange(1, 12, .15)]; [c.blk(x, 5, 5, 24, 'cloth_white', 2) for x in (10, 30)]; put('hide_roll', shadowed(c))
c = C(34, 34); c.disc(16.5, 16.5, 16, 'wood', 3); c.disc(16.5, 16.5, 12.5, 'bark', 1); c.ell(16.5, 16.5, 11, 11, col('salt', 3)); [c.R(9 + (i * 7) % 16, 10 + (i * 5) % 14, 2, 1, col('salt', 4)) for i in range(12)]; put('salt_bowl', shadowed(c))
c = C(44, 44); c.disc(21.5, 21.5, 21, 'wood', 3); c.ring(21.5, 21.5, 21, 'iron', 3, 3); c2 = C(44, 44); c2.disc(21.5, 21.5, 17.5, 'bark', 1); c2.ell(21.5, 21.5, 15.5, 15.5, col('water', 4)); c2.ell(17, 16, 5, 2, col('water', 6)); m = c2.a[..., 3] > 0; c.a[m] = c2.a[m]; c.line(1, 21, 42, 21, 2, col('iron', 2)); put('bucket', shadowed(c))
c = C(34, 28); c.poly([(3, 4), (28, 0), (33, 22), (8, 27)], col('cloth_white', 1)); c.poly([(4, 5), (27, 1), (32, 21), (9, 26)], col('cloth_white', 3)); [c.line(7 + i * 7, 5 - i, 12 + i * 7, 25 - i, 2, col('cloth_blue', 2)) for i in range(4)]; put('rag', shadowed(c))
c = C(52, 22); c.bar(4, 5, 48, 3, 3, 'iron', 3); c.bar(4, 16, 48, 5, 3, 'iron', 3); c.ball(38, 5, 3, 'iron', 4); put('tongs', shadowed(c))
c = C(40, 26)
for i, (x, y, r) in enumerate([(10, 16, 8), (22, 18, 7), (31, 17, 6), (16, 9, 7), (26, 9, 6)]): c.ball(x, y, r, 'coal', 2)
put('coal', shadowed(c))
c = C(52, 36); c.blk(0, 0, 52, 34, 'wood_dark', 3)                      # a jeweler's tray: a stone to each cell
for i, r_ in enumerate(['cloth_red', 'crystal_blue', 'cloth_green', 'gold', 'crystal_violet', 'ice']): x, y = 3 + (i % 3) * 16, 3 + (i // 3) * 15; c.R(x, y, 14, 13, col('ink', 1)); c.ball(x + 7, y + 6, 4, r_, 3)
put('gem_tray', shadowed(c))
c = C(40, 40); c.disc(19.5, 19.5, 19, 'straw', 2)                       # a basket of yarn
for t in np.arange(0, 6.3, .33): c.R(round(19.5 + math.cos(t) * 17), round(19.5 + math.sin(t) * 17), 2, 2, col('straw', 4))
c.ell(19.5, 19.5, 14, 14, col('bark', 1))
for x, y, r_ in ((13, 14, 'cloth_red'), (26, 15, 'cloth_yellow'), (15, 26, 'cloth_blue'), (27, 26, 'cloth_white')): c.ball(x, y, 7, r_, 3); [c.line(x - 5, y - 3 + i * 3, x + 4, y - 5 + i * 3, 1, col(r_, 1)) for i in range(3)]
put('yarn', shadowed(c))
c = C(36, 50)                                                               # three of the shop's cards, face down
for i in range(3):
    x, y = i * 4, i * 3; c.blk(x, y, 26, 42, 'ui_paper', 3); c.R(x + 2, y + 2, 22, 38, col('cloth_purple', 2)); [c.R(x + 4 + (j % 5) * 4 + (j // 5 % 2) * 2, y + 5 + (j // 5) * 5, 1, 1, col('gold', 3)) for j in range(35) if x + 4 + (j % 5) * 4 + (j // 5 % 2) * 2 < x + 23]; c.disc(x + 12.5, y + 20.5, 5, 'gold', 3)
put('cards', shadowed(c))
c = C(28, 28)
for x, y, r in ((8, 19, 8), (19, 18, 7), (13, 8, 6)): c.disc(x, y, r, 'brass', 3); c.ball(x, y, r * .4, 'brass', 4)
put('weights', shadowed(c))
c = C(30, 30); c.disc(14.5, 14.5, 14, 'wood_dark', 3); [c.bar(14.5 + math.cos(t) * 2, 14.5 + math.sin(t) * 2, 14.5 + math.cos(t) * 10, 14.5 + math.sin(t) * 10, 2, r_, 3) for t, r_ in ((-.4, 'steel'), (.9, 'wood_light'), (2.2, 'brass'), (3.4, 'steel'), (4.6, 'wood_light'))]; put('tool_cup', shadowed(c))
c = C(46, 30); [c.poly([(2 + i * 3, 4 + i * 5), (34 + i * 3, 1 + i * 5), (36 + i * 3, 12 + i * 5), (4 + i * 3, 16 + i * 5)], col(r_, 1)) or c.poly([(3 + i * 3, 5 + i * 5), (33 + i * 3, 2 + i * 5), (35 + i * 3, 11 + i * 5), (5 + i * 3, 14 + i * 5)], col(r_, 3)) for i, r_ in enumerate(('cloth_navy', 'leather', 'cloth_red'))]; put('swatches', shadowed(c))
# ---------------------------------------------------------------- things that hang on the wall or stand on a shelf (seen from the side)
def shelf(w, draw, h=44):
    c = C(w, h); draw(c); c.blk(0, h - 9, w, 5, 'wood_dark', 4); [c.poly([(x, h - 4), (x + 5, h - 4), (x, h)], col('wood_dark', 1)) for x in (6, w - 12)]; return c
def reams(c):
    for i, (x, w, hh) in enumerate(((3, 26, 5), (32, 24, 3), (59, 24, 6))):
        for j in range(hh): c.R(x + (j * 7) % 3, 34 - j * 4 - 3, w - (j % 2), 3, col('ui_paper', 3 - j % 2)); c.R(x + (j * 7) % 3, 34 - j * 4 - 1, w - (j % 2), 1, col('ui_paper', 1))
put('shelf_paper', shelf(86, reams))
def bottles(cs):
    def f(c):
        for i, r_ in enumerate(cs):
            x = 4 + i * 15; hh = (22, 18, 25, 20, 23)[i % 5]; c.cylv(x, 35 - hh, 11, hh, 'ice', 2); c.R(x + 1, 35 - hh * 3 // 4, 9, hh * 3 // 4 - 1, col(r_, 2)); c.R(x + 2, 35 - hh * 3 // 4, 2, hh * 3 // 4 - 1, col(r_, 3)); c.R(x + 1, 35 - hh * 3 // 4, 9, 1, col(r_, 4)); c.blk(x + 3, 32 - hh, 5, 5, 'wood_light', 2); c.R(x + 2, 25, 7, 5, col('ui_paper', 3))
    return f
put('shelf_ink', shelf(80, bottles(['cloth_blue', 'cloth_pink', 'cloth_yellow', 'ink', 'cloth_blue']))); put('shelf_potions', shelf(80, bottles(['cloth_red', 'magic_green', 'magic_violet', 'cloth_orange', 'magic_teal'])))
def typecase(c):
    c.blk(2, 0, 74, 34, 'wood', 2)
    for r in range(3):
        for q in range(9): c.R(5 + q * 8, 3 + r * 10, 6, 8, col('bark', 0)); c.R(6 + q * 8, 6 + r * 10, 4, 4, col('steel', 2 + (q + r) % 3)); c.R(6 + q * 8, 6 + r * 10, 4, 1, col('steel', 5))
put('typecase', shelf(78, typecase, 43))
c = C(92, 52)                                                              # a pegboard of tools
c.blk(0, 0, 92, 50, 'wood', 2); [c.R(6 + i * 8, 5 + j * 8, 1, 1, col('bark', 0)) for i in range(11) for j in range(6)]
c.bar(13, 14, 13, 42, 3, 'wood_light', 3); c.blk(6, 6, 15, 9, 'iron', 3); c.bar(32, 8, 32, 30, 2, 'steel', 4); c.cylv(29, 28, 7, 15, 'cloth_red', 3); c.bar(46, 8, 43, 42, 2, 'iron', 3); c.bar(49, 8, 52, 42, 2, 'iron', 3); c.ball(47.5, 16, 2, 'iron', 4)
c.poly([(62, 8), (84, 8), (84, 13), (66, 18), (62, 18)], col('steel', 1)); c.poly([(63, 9), (83, 9), (83, 12), (66, 16), (63, 16)], col('steel', 4)); c.blk(78, 24, 6, 18, 'wood_light', 3); c.bar(81, 42, 81, 46, 1, 'steel', 4); c.ring(66, 32, 7, 'brass', 3, 2) if False else None
put('pegboard', c)
c = C(110, 40)                                                             # fresh prints drying on a line
[c.R(x, 3 + round(4 * math.sin(x / 109 * math.pi)), 1, 1, col('wood_light', 3)) for x in range(110)]
for i, r_ in enumerate(('cloth_blue', 'cloth_orange', 'cloth_green', 'cloth_pink')): x = 8 + i * 26; y = 5 + round(4 * math.sin((x + 9) / 109 * math.pi)); c.blk(x, y, 19, 27, 'ui_paper', 3); c.R(x + 3, y + 4, 13, 10, col(r_, 2)); c.R(x + 3, y + 10, 13, 4, col(r_, 1)); c.R(x + 6, y + 6, 6, 5, col(r_, 4)); [c.R(x + 3, y + 17 + j * 3, 13 - j * 3, 1, col('ui_paper', 1)) for j in range(3)]; c.R(x + 8, y - 2, 3, 5, col('wood_light', 4))
put('print_line', c)
c = C(40, 40); c.disc(19.5, 19.5, 19, 'brass', 3); c.disc(19.5, 19.5, 15.5, 'ui_paper', 4); [c.R(round(19.5 + math.cos(t * math.pi / 6) * 13), round(19.5 + math.sin(t * math.pi / 6) * 13), 1, 1, col('ink', 1)) for t in range(12)]; c.line(19, 19, 19, 9, 2, col('ink', 1)); c.line(19, 19, 26, 22, 2, col('ink', 1)); put('clock', c)
c = C(40, 58)                                                              # a coil of rope and an apron on their pegs
c.blk(4, 0, 32, 5, 'wood_dark', 4); c.poly([(12, 5), (28, 5), (34, 24), (34, 56), (6, 56), (6, 24)], col('leather', 0)); c.poly([(13, 6), (27, 6), (33, 24), (33, 55), (7, 55), (7, 24)], col('leather', 2)); c.poly([(13, 6), (19, 6), (14, 24), (14, 55), (7, 55), (7, 24)], col('leather', 3)); c.blk(13, 32, 15, 13, 'leather', 3); put('apron', c)
c = C(46, 50)                                                              # a hide hung to dry
c.cylh(0, 0, 46, 5, 'wood', 3); c.poly([(5, 5), (41, 5), (38, 20), (44, 34), (32, 38), (24, 49), (15, 38), (2, 35), (8, 20)], col('leather', 0)); c.poly([(6, 5), (40, 5), (37, 20), (42, 33), (31, 37), (24, 47), (16, 37), (4, 34), (9, 20)], col('leather', 3)); c.poly([(6, 5), (18, 5), (15, 22), (10, 33), (4, 34), (9, 20)], col('leather', 4)); put('hung_hide', c)
c = C(60, 40)                                                              # skeins of dyed yarn on pegs
c.blk(0, 0, 60, 6, 'wood', 3)
for i, r_ in enumerate(('cloth_red', 'cloth_yellow', 'cloth_blue', 'cloth_green')): x = 4 + i * 14; c.ball(x + 5, 21, 6, r_, 3, 15); c.R(x + 1, 27, 9, 3, col(r_, 1)); [c.R(x + 2 + j * 2, 9, 1, 24, col(r_, 1 if j % 2 else 4)) for j in range(4)]; c.R(x + 4, 3, 3, 5, col('brass', 3))
put('skeins', c)
c = C(34, 46); c.blk(0, 4, 34, 42, 'wood_dark', 4); c.R(3, 7, 28, 36, col('ui_paper', 3)); c.R(3, 7, 28, 1, col('ui_paper', 4)); c.disc(16.5, 20, 8, 'gold', 3); [c.R(7, 32 + j * 3, 20 - j * 4, 1, col('ui_paper', 1)) for j in range(3)]; c.R(16, 0, 2, 5, col('iron', 2)); put('license', c)
c = C(56, 34); [c.cylh(x, y, 26, 10, r_, 3) or c.disc(x + 24, y + 4.5, 4.5, r_, 4) for x, y, r_ in ((0, 23, 'cloth_red'), (28, 23, 'cloth_green'), (14, 13, 'cloth_navy'), (3, 3, 'cloth_yellow') if False else (16, 3, 'cloth_yellow'))]; put('bolts', c)
# ---------------------------------------------------------------- the atlas
if __name__ == '__main__':
    W = 512; x = y = rowh = 0; meta = {}; pos = []
    for n_, im in sorted(S.items(), key=lambda kv: -kv[1].size[1]):
        w, h = im.size
        if x + w > W: x = 0; y += rowh + 1; rowh = 0
        meta[n_] = [x, y, w, h]; pos.append((im, x, y)); x += w + 1; rowh = max(rowh, h)
    at = Image.new('RGBA', (W, y + rowh)); [at.paste(im, (a, b)) for im, a, b in pos]
    at.save(os.path.join(ROOT, 'assets', 'ui', 'bench3.png')); json.dump(meta, open(os.path.join(ROOT, 'data', 'bench3.json'), 'w'), separators=(',', ':'))
    bg = Image.new('RGBA', at.size, (120, 104, 84, 255)); bg.alpha_composite(at); bg.convert('RGB').resize((W * 3, at.size[1] * 3), 0).save(os.path.join(os.environ.get('PREVIEW', '/tmp'), 'bench3.png')); print(len(S), at.size)
