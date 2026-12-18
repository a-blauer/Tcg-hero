"""Landmarks: the set pieces that make each island its own place, the camps of the folk who hunt there,
and the veins of rare material that only the more dangerous islands hold.
Imported by gen_world_art.py, which packs everything here into the prop atlas. Run directly for a preview sheet."""
import math, random, numpy as np
from PIL import Image
from forge import Cv, rgb, components

L = {}
def add(name, cv, solid=1, harvest=None, hp=0, foot=None, sway=False, glow=False):
    img = cv.render() if isinstance(cv, Cv) else cv
    L[name] = dict(img=img, solid=solid, harvest=harvest, hp=hp, foot=foot, sway=sway, glow=glow)

# ---------------------------------------------------------------- helpers
def courses(cv, p, h=5, w=9, d=-.17):
    """Stonework: bed joints every h rows, staggered upright joints."""
    sel = cv.part == p
    cv.relit(sel & ((cv.Y % h) < 1), d); cv.relit(sel & (((cv.X + (cv.Y // h) * (w // 2 + 1)) % w) < 1), d)
def planks(cv, p, w=4, d=-.16, horiz=False):
    cv.relit((cv.part == p) & (((cv.Y if horiz else cv.X) % w) < 1), d)
def strata(cv, p, h=6, d=-.14, wob=.25):
    cv.relit((cv.part == p) & (((cv.Y + np.sin(cv.X * wob) * 1.5) % h) < 1), d)
def drape(cv, sel, mat, depth, seed, lo=1):
    """Moss, snow or ash lying along the top edge of whatever sel covers."""
    r = random.Random(seed); k = depth
    for x in range(cv.w):
        col = np.where(sel[:, x])[0]
        if len(col) == 0: continue
        k = max(lo, min(depth, k + r.choice((-1, 0, 0, 1)))); y0 = col[0]
        seg = cv.mat[y0:y0 + k, x]; seg[sel[y0:y0 + k, x]] = mat
def speck(cv, sel, col, n, seed, glow=False):
    r = random.Random(seed); ys, xs = np.where(sel)
    for _ in range(min(n, len(xs))):
        i = r.randrange(len(xs)); cv.px(xs[i], ys[i], col, glow)
def blob(cv, cx, cy, rx, ry, mat, seed, n=8, part=None):
    """A lumpy mass: canopy, smoke, a heap."""
    r = random.Random(seed); p = cv.ell(cx, cy, rx * .8, ry * .8, mat, part=part)
    for i in range(n):
        a = i / n * math.tau + r.uniform(-.2, .2); q = r.uniform(.32, .46)
        cv.ell(cx + math.cos(a) * rx * .62, cy + math.sin(a) * ry * .58, rx * q, ry * q, mat, part=p)
    return p
def cut(cv, mask): cv.mat[mask] = -1; cv.part[mask] = 0; cv.over[mask] = 0
def emask(cv, cx, cy, rx, ry): return ((cv.X - cx) / rx) ** 2 + ((cv.Y - cy) / ry) ** 2 <= 1.0
def behind(cv, draw):
    """Draw something, but only where nothing has been drawn yet."""
    m0, l0, p0, o0 = cv.mat.copy(), cv.lit.copy(), cv.part.copy(), cv.over.copy(); draw(); keep = m0 >= 0
    cv.mat[keep] = m0[keep]; cv.lit[keep] = l0[keep]; cv.part[keep] = p0[keep]; cv.over[keep] = o0[keep]
def ring(cv, cx, cy, rx, ry, th, mat, ymin=-99, ymax=999, part=None, legs=False):
    """A curved bar: a rib, a hoop, an arch of bone. With legs, the lower half runs straight down to ymax."""
    m = emask(cv, cx, cy, rx, ry) & ~emask(cv, cx, cy, rx - th, ry - th) & (cv.Y >= ymin) & (cv.Y < ymax)
    if legs: m = (m & (cv.Y < cy)) | ((abs(cv.X - cx) <= rx) & (abs(cv.X - cx) > rx - th) & (cv.Y >= cy) & (cv.Y < ymax))
    return cv._put(m, mat, .66 - .22 * ((cv.X - cx) / rx) - .16 * ((cv.Y - cy) / ry), part)
def flame(cv, cx, by, w, h):
    f = cv.m('#ff7a1e'); y = cv.m('#ffd75e'); p = cv.poly([(cx - w, by), (cx - w * .6, by - h * .5), (cx, by - h), (cx + w * .6, by - h * .5), (cx + w, by)], f, .7)
    cv.poly([(cx - w * .45, by), (cx, by - h * .6), (cx + w * .45, by)], y, .9, part=p); cv.glow[int(by - h):int(by), int(cx - w):int(cx + w)] = True
    return p
def crystal(cv, x, by, w, h, mat, lean=0.0, part=None):
    """One faceted shard standing on (x, by)."""
    tx = x + lean * h; p = cv.poly([(x - w, by), (x - w * .9 + lean * h * .6, by - h * .72), (tx, by - h), (x + w * .9 + lean * h * .6, by - h * .72), (x + w, by)], mat, .62, part=part)
    cv.relit((cv.part == p) & (cv.X < x + lean * (by - cv.Y) - w * .15) & emask(cv, x + lean * h * .5, by - h * .5, w * 1.2, h * .55), .22)
    cv.relit((cv.part == p) & (cv.X > x + lean * (by - cv.Y) + w * .35), -.2)
    return p

# ---------------------------------------------------------------- camp kit, shared by every island
def tent(w, h, col, trim, style='a', top=None, door='#241a22'):
    cv = Cv(w, h); c = cv.m(col); t = cv.m(trim); d = cv.m(door); pole = cv.m('#6a4a2e'); gy = h - 2; cx = w / 2
    if style == 'a':                                              # a ridge tent, pegged out
        cv.rect(cx - .7, 1, cx + .7, 6, pole, .6)
        p = cv.poly([(2, gy), (cx, 4), (w - 2, gy)], c, grad=(.86, .52)); cv.relit((cv.part == p) & (cv.X > cx), -.16)
        cv.poly([(cx - w * .16, gy), (cx, gy - h * .56), (cx + w * .16, gy)], d, .28, part=p)
        cv.relit((cv.part == p) & (cv.mat == c) & (abs(cv.Y - (gy - 4)) < 1), -.2); cv.repaint((cv.part == p) & (abs(cv.Y - (gy - 2.5)) < 1.2), t, only=c)
    elif style == 'tipi':                                         # hides over a cone of poles
        for (a, b) in (((cx - 5, 1), (cx + 3, 9)), ((cx + 5, 1), (cx - 3, 9)), ((cx, 0), (cx, 8))): cv.cap(a[0], a[1], b[0], b[1], .7, .7, pole)
        p = cv.poly([(3, gy), (cx - 3, 7), (cx + 3, 7), (w - 3, gy)], c, grad=(.84, .5)); cv.relit((cv.part == p) & (cv.X > cx + 1), -.16)
        cv.poly([(cx - w * .13, gy), (cx - 1, gy - h * .5), (cx + 1, gy - h * .5), (cx + w * .13, gy)], d, .28, part=p)
        for yy in (gy - h * .3, gy - h * .6): cv.repaint((cv.part == p) & (abs(cv.Y - yy) < 1.1), t, only=c)
        cv.relit((cv.part == p) & (cv.mat == c) & (((cv.X * 1.3 + cv.Y) % 9) < 1), -.12)
    else:                                                         # round: a yurt, a hut, a cap
        roof = cv.ell(cx, h * .52, w / 2 - 1, h * .46, cv.m(top or trim)); cut(cv, (cv.part == roof) & (cv.Y > h * .56))
        if style == 'hut': cv.relit((cv.part == roof) & (((cv.X + cv.Y * .6) % 4) < 1), -.14)
        else: cv.relit((cv.part == roof) & (((cv.X - cx) * .8 % 7) < 1) & (cv.Y > h * .2), -.1)
        wall = cv.rect(7, h * .56, w - 7, gy, c, .56); cv.relit((cv.part == wall) & (cv.X > w * .62), -.16); cv.relit((cv.part == wall) & (cv.X < w * .3), .1); cv.relit((cv.part == wall) & (cv.Y < h * .56 + 2), -.2)
        if style == 'hut': planks(cv, wall, 3, -.14)
        else: cv.relit((cv.part == wall) & (((cv.X + cv.Y) % 6) < 1), -.1); cv.relit((cv.part == wall) & (((cv.X - cv.Y) % 6) < 1), -.1)
        cv.rect(cx - 1, 1, cx + 1, 5, pole, .5)
        cv.poly([(cx - 4.5, gy), (cx - 4.5, gy - h * .26), (cx, gy - h * .34), (cx + 4.5, gy - h * .26), (cx + 4.5, gy)], d, .28, part=wall)
        cv.repaint((cv.part == wall) & (abs(cv.Y - (gy - 3)) < 1.1), t, only=c)
    return cv

def campfire():
    cv = Cv(22, 22); st = cv.m('#7a7480'); wd = cv.m('#5a3a22')
    for (x, y) in ((4, 17), (8, 19), (14, 19), (18, 17), (5, 13.5), (17, 13.5)): cv.ell(x, y, 2.6, 2, st)
    cv.cap(6, 17, 16, 13, 1.5, 1.5, wd); cv.cap(16, 17, 6, 13, 1.5, 1.5, wd); flame(cv, 11, 15, 4.5, 12); return cv
def cage():
    cv = Cv(30, 30); wd = cv.m('#8a6238'); dk = cv.m('#1e1820'); gy = 28
    p = cv.rect(3, 6, 27, gy, dk, .25)
    for x in range(4, 27, 4): cv.rect(x, 6, x + 1.6, gy, wd, .62, part=p)
    cv.rect(2, 4, 28, 7.5, wd, .78, part=p); cv.rect(2, gy - 3, 28, gy, wd, .5, part=p); cv.rect(13, 2, 17, 4.5, wd, .7, part=p); return cv
def banner(col, sign='#f0e6c8'):
    cv = Cv(18, 42); pole = cv.m('#6a4a2e'); c = cv.m(col); s = cv.m(sign); p = cv.rect(3, 2, 5, 40, pole, .6); cv.ell(4, 2.5, 1.8, 1.8, s)
    f = cv.poly([(5, 5), (16, 5), (16, 25), (10.5, 20), (5, 25)], c, grad=(.82, .5)); cv.relit((cv.part == f) & (cv.X > 11), -.12); cv.poly([(8, 9), (13, 9), (10.5, 15)], s, .8, part=f); return cv
def barrel():
    cv = Cv(16, 20); w = cv.m('#8a5a32'); ir = cv.m('#4a4a52'); p = cv.ell(8, 11, 6, 8, w); planks(cv, p, 3, -.12); cut(cv, (cv.part == p) & ((cv.Y < 4) | (cv.Y > 18)))
    for y in (6, 15): cv.repaint((cv.part == p) & (abs(cv.Y - y) < 1), ir)
    cv.ell(8, 4.4, 5, 1.6, w, flat=.82, part=p); return cv
def spikes():
    cv = Cv(44, 26); wd = cv.m('#7a5230'); gy = 24
    for i in range(7):
        x = 4 + i * 6; lean = (-1) ** i * 2.2; p = cv.poly([(x - 2, gy), (x - 1.6 + lean * .5, gy - 12), (x + lean, gy - 20), (x + 1.6 + lean * .5, gy - 12), (x + 2, gy)], wd, grad=(.86, .48))
    cv.rect(1, gy - 9, 43, gy - 6.5, cv.m('#5a3a22'), .5); return cv
def lantern():
    cv = Cv(14, 38); pole = cv.m('#5a4636'); gl = cv.m('#ffd98a'); ir = cv.m('#3a3a44'); cv.rect(6, 12, 8, 36, pole, .6); cv.rect(3, 34, 11, 36, pole, .45)
    p = cv.rect(3.5, 3, 10.5, 12, ir, .5); cv.rect(5, 5, 9, 10.5, gl, .95, part=p); cv.poly([(2.5, 4), (7, 0.5), (11.5, 4)], ir, .7, part=p); cv.glow[4:11, 4:10] = True; return cv
def haybale():
    cv = Cv(24, 20); h = cv.m('#d8b04a'); p = cv.ell(12, 11, 10, 8, h); cut(cv, (cv.part == p) & (cv.Y > 17.5)); cv.relit((cv.part == p) & (((cv.X * .7 + cv.Y) % 3) < 1), -.12)
    cv.repaint((cv.part == p) & (abs(cv.X - 8) < .8), cv.m('#8a5a32')); cv.repaint((cv.part == p) & (abs(cv.X - 16) < .8), len(cv.ramps) - 1); return cv

add('campfire', campfire(), glow=True); add('cage', cage()); add('barrel', barrel(), harvest='loot', hp=1); add('spikes', spikes(), foot=(2, 1)); add('lantern_post', lantern(), glow=True); add('hay_bale', haybale(), harvest='fiber', hp=2)
TENTS = {'meadow': ('a', '#7a8a4a', '#4a5a2e'), 'forest': ('hut', '#6a5236', '#3a5a2a'), 'desert': ('tipi', '#a85a3a', '#e8c070'), 'tundra': ('tipi', '#b8a890', '#e8f0f8'),
         'swamp': ('hut', '#5a5a3a', '#6a7a3a'), 'volcanic': ('a', '#6a1e1e', '#ffb040'), 'crystal': ('a', '#5a4a8a', '#8af0ff'), 'coast': ('a', '#e0d8c0', '#c0392b'),
         'autumn': ('hut', '#b89a4a', '#c85a1a'), 'fungal': ('round', '#b8b0c8', '#7a2a4a'), 'steppe': ('round', '#e0d8c0', '#c0392b'), 'barrens': ('tipi', '#8a7a6a', '#e8e0c8')}
BANNER = {'meadow': '#4a6a2e', 'forest': '#6a2a6a', 'desert': '#a8321a', 'tundra': '#4a7aa8', 'swamp': '#3a6a5a', 'volcanic': '#8a1e1e', 'crystal': '#6a4ac8', 'coast': '#1e3a5a',
          'autumn': '#c85a1a', 'fungal': '#7a2a6a', 'steppe': '#c0392b', 'barrens': '#3a2a32'}
for b, (st, col, trim) in TENTS.items():
    add(f'tent_{b}', tent(44, 40, col, trim, st) if st != 'round' else tent(52, 42, col, trim, st), foot=(2, 1)); add(f'banner_{b}', banner(BANNER[b]))

# ---------------------------------------------------------------- Greenmeadow
def windmill():
    cv = Cv(76, 106); st = cv.m('#b8b0a0'); wd = cv.m('#7a5230'); rf = cv.m('#a8483a'); dk = cv.m('#241a22'); sl = cv.m('#ece4cc'); gy = 103; hx, hy = 38, 34
    p = cv.poly([(23, gy), (27, 40), (49, 40), (53, gy)], st, grad=(.84, .56)); courses(cv, p); cv.relit((cv.part == p) & (cv.X > 43), -.16); cv.relit((cv.part == p) & (cv.X < 31), .1)
    cv.poly([(33, gy), (33, gy - 13), (38, gy - 18), (43, gy - 13), (43, gy)], wd, .5, part=p); cv.rect(37.5, gy - 15, 38.5, gy, dk, .3, part=p); cv.rect(35, 60, 41, 68, dk, .28, part=p); cv.rect(35, 63.5, 41, 64.5, wd, .6, part=p)
    r = cv.poly([(22, 42), (38, 20), (54, 42)], rf, grad=(.88, .5)); cv.relit((cv.part == r) & (cv.X > 40), -.15); cv.relit((cv.part == r) & ((cv.Y % 4) < 1), -.12)
    for k in range(4):                                             # four sails, caught mid-turn
        a = math.radians(24 + k * 90); c, s = math.cos(a), math.sin(a); nx, ny = -s, c
        pts = [(hx + c * 9, hy + s * 9), (hx + c * 31, hy + s * 31), (hx + c * 31 + nx * 8, hy + s * 31 + ny * 8), (hx + c * 9 + nx * 8, hy + s * 9 + ny * 8)]
        q = cv.poly(pts, sl, .8); d = (cv.X - hx) * c + (cv.Y - hy) * s; e = (cv.X - hx) * nx + (cv.Y - hy) * ny
        cv.relit((cv.part == q) & ((d % 5) < 1), -.2); cv.relit((cv.part == q) & (abs(e - 4) < .6), -.2); cv.cap(hx, hy, hx + c * 32, hy + s * 32, 1.1, .9, wd)
    cv.ell(hx, hy, 3, 3, wd); cv.px(hx, hy, rgb('#3a2418')); return cv
def elder_oak():
    cv = Cv(124, 138); bk = cv.m('#6a4a30'); lf = cv.m('#4c9a44'); lf2 = cv.m('#7cc45a'); dk = cv.m('#1e1820'); gy = 135
    for (x0, x1, r) in ((52, 34, 5), (72, 92, 5), (58, 46, 4), (68, 80, 4)): cv.cap(x0, gy - 8, x1, gy - 1, r, 2, bk)
    p = cv.poly([(47, gy), (52, gy - 28), (53, 64), (71, 64), (72, gy - 28), (77, gy)], bk, grad=(.5, .72)); cv.relit((cv.part == p) & (((cv.X + np.sin(cv.Y * .3) * 1.5) % 5) < 1), -.16); cv.relit((cv.part == p) & (cv.X > 68), -.14)
    cv.ell(62, gy - 15, 5, 8, dk, flat=.25, part=p); cv.cap(56, 70, 34, 52, 4, 2, bk); cv.cap(68, 70, 92, 50, 4, 2, bk)
    c = blob(cv, 62, 44, 58, 42, lf, 11, 11); blob(cv, 46, 32, 30, 20, lf2, 5, 7, part=c); blob(cv, 82, 30, 20, 14, lf2, 6, 6, part=c)
    speck(cv, (cv.part == c) & (cv.mat == lf), rgb('#2e6a36'), 70, 3); speck(cv, (cv.part == c), rgb('#f4e27a'), 14, 9); return cv
add('lm_windmill', windmill(), foot=(3, 2)); add('lm_elder_oak', elder_oak(), foot=(2, 1), sway=False)

# ---------------------------------------------------------------- Thornwood
def hollow_tree():
    cv = Cv(132, 146); bk = cv.m('#4e3c30'); dk = cv.m('#120e16'); ms = cv.m('#5a8a3e'); gy = 143
    for (x0, x1, r) in ((44, 22, 6), (88, 110, 6), (54, 38, 5), (80, 96, 5)): cv.cap(x0, gy - 9, x1, gy - 1, r, 2, bk)
    p = cv.poly([(36, gy), (42, 96), (40, 44), (49, 24), (57, 38), (66, 12), (76, 34), (85, 22), (92, 48), (90, 96), (97, gy)], bk, grad=(.74, .5))
    cv.relit((cv.part == p) & (((cv.X + np.sin(cv.Y * .22) * 2.5) % 6) < 1), -.18); cv.relit((cv.part == p) & (cv.X > 80), -.15); cv.relit((cv.part == p) & (cv.X < 50), .1)
    cv.poly([(52, gy), (52, gy - 28), (58, gy - 42), (72, gy - 42), (78, gy - 28), (78, gy)], dk, .2, part=p); cv.ell(60, 70, 4, 6, dk, flat=.2, part=p); cv.ell(78, 60, 3, 4, dk, flat=.2, part=p)
    drape(cv, (cv.part == p) & (cv.mat == bk), ms, 5, 4, 2); cv.cap(42, 78, 20, 62, 4, 1.5, bk); cv.cap(90, 70, 112, 52, 4, 1.5, bk)
    for (x, y) in ((45, 110), (47, 104), (88, 116), (86, 108), (84, 122)): cv.ell(x, y, 3, 1.6, cv.m('#e8a040'), flat=.8)
    speck(cv, (cv.mat == dk) & (cv.Y > gy - 30), rgb('#8af0d0'), 5, 2, True); return cv
def moss_arch():
    cv = Cv(92, 78); st = cv.m('#8a8a84'); ms = cv.m('#5a8a3e'); gy = 75
    p = cv.ell(46, 36, 40, 30, st); cv.rect(6, 36, 86, gy, st, .58, part=p); cut(cv, (cv.part == p) & (emask(cv, 46, 42, 24, 22) | ((abs(cv.X - 46) < 24) & (cv.Y > 42))))
    cut(cv, (cv.part == p) & (cv.X > 68) & (cv.Y < 20 + (cv.X - 68) * 1.3) & (cv.Y < 40)); courses(cv, p, 6, 11); cv.relit((cv.part == p) & (cv.X > 66), -.14)
    drape(cv, cv.part == p, ms, 4, 7); speck(cv, (cv.part == p) & (cv.mat == st), rgb('#5a8a3e'), 40, 5)
    cv.ell(80, gy - 3, 7, 4, st); cv.ell(70, gy - 1.5, 4, 2.5, st); return cv
def fallen_log():
    cv = Cv(52, 22); bk = cv.m('#5a4230'); ms = cv.m('#5a8a3e'); p = cv.cap(7, 13, 45, 13, 6.5, 6, bk); planks(cv, p, 7, -.1); cv.ell(7, 13, 4, 6, cv.m('#c8a070'), flat=.72); cv.ell(7, 13, 1.8, 3, cv.m('#8a6238'), flat=.5)
    drape(cv, (cv.part == p), ms, 3, 3); return cv
def skull_pole():
    cv = Cv(16, 40); wd = cv.m('#6a4a2e'); bn = cv.m('#e8dcc0'); cv.rect(7, 10, 9, 38, wd, .6); p = cv.ell(8, 7, 5, 5, bn); cv.rect(5.5, 10, 10.5, 13, bn, .6, part=p)
    cv.px(6, 7, rgb('#241a22')); cv.px(9, 7, rgb('#241a22')); cv.px(7, 11, rgb('#241a22')); cv.px(9, 11, rgb('#241a22')); cv.cap(3, 18, 13, 20, .8, .8, wd); return cv
add('lm_hollow_tree', hollow_tree(), foot=(4, 2)); add('lm_moss_arch', moss_arch(), foot=(1, 1)); add('fallen_log', fallen_log(), foot=(3, 1), harvest='wood', hp=5); add('skull_pole', skull_pole())

# ---------------------------------------------------------------- Sunscar Dunes
def ribcage(bone='#e8dcc0', horns=False):
    cv = Cv(140, 80); bn = cv.m(bone); dk = cv.m('#241a22'); gy = 77
    cv.cap(10, 40, 112, 36, 3.4, 3, bn)
    for i in range(7):
        x = 22 + i * 13; h = 26 - abs(i - 2.5) * 3; ring(cv, x, 22 + h, 6.5, h, 2.6, bn, ymax=gy - (i % 3) * 3, legs=True); cv.relit((cv.part == cv._p) & (cv.X > x + 1), -.2)
    s = cv.ell(121, 50, 15, 13, bn); cv.rect(116, 58, 134, 68, bn, .55, part=s); cv.ell(117, 49, 4, 4.5, dk, flat=.22, part=s); cv.ell(128, 50, 3, 3.5, dk, flat=.22, part=s)
    for x in range(117, 134, 3): cv.rect(x, 64, x + 1, 68, dk, .25, part=s)
    if horns: cv.cap(110, 42, 98, 20, 4, 1, bn); cv.cap(130, 40, 138, 18, 3.5, 1, bn)
    return cv
def obelisk(broken=False):
    cv = Cv(44, 98 if not broken else 52); sd = cv.m('#d8a868'); gd = cv.m('#e8b230'); gy = cv.h - 3; top = 6 if not broken else 14
    cv.rect(8, gy - 7, 36, gy, sd, .5); cv.rect(11, gy - 11, 33, gy - 7, sd, .68)
    pts = [(13, gy - 11), (16, top + 12), (22, top), (28, top + 12), (31, gy - 11)] if not broken else [(13, gy - 11), (15, top + 8), (19, top), (23, top + 9), (27, top + 3), (30, top + 12), (31, gy - 11)]
    p = cv.poly(pts, sd, grad=(.86, .6)); cv.relit((cv.part == p) & (cv.X > 24), -.18)
    for y in range(top + 20, gy - 14, 13): cv.relit((cv.part == p) & (abs(cv.Y - y) < 1), -.22); cv.relit((cv.part == p) & (abs(cv.Y - y - 4) < 2) & (abs(cv.X - 22) < 3), -.16)
    if not broken: cv.repaint((cv.part == p) & (cv.Y < top + 11), gd)
    else: q = cv.poly([(32, gy), (36, gy - 8), (43, gy - 6), (42, gy)], sd, .7)
    return cv
def rock_arch(col, hi=None, seed=1):
    cv = Cv(108, 84); rk = cv.m(col); gy = 81
    p = cv.ell(54, 46, 50, 40, rk); cv.rect(4, 46, 104, gy, rk, .56, part=p); cut(cv, (cv.part == p) & (emask(cv, 50, 56, 26, 28) | ((abs(cv.X - 50) < 26) & (cv.Y > 56))))
    cut(cv, (cv.part == p) & (cv.Y < 12 + abs(cv.X - 48) * .12)); strata(cv, p, 7); cv.relit((cv.part == p) & (cv.X > 78), -.16); cv.relit((cv.part == p) & (cv.X < 22) & (cv.Y < 50), .1)
    if hi: drape(cv, cv.part == p, cv.m(hi), 4, seed, 2)
    return cv
add('lm_ribcage', ribcage(), foot=(7, 1)); add('lm_obelisk', obelisk(), foot=(1, 1)); add('lm_obelisk_broken', obelisk(True), foot=(1, 1)); add('lm_sand_arch', rock_arch('#c8905a'), foot=(1, 1))

# ---------------------------------------------------------------- Frostreach
def frozen_ship():
    cv = Cv(140, 104); wd = cv.m('#5a4638'); wd2 = cv.m('#7a6048'); ice = cv.m('#bfe2f2'); sn = cv.m('#f4f8fc'); sl = cv.m('#c8c4b8'); gy = 101
    cv.ell(70, gy - 7, 66, 8, ice, flat=.7)
    h = cv.poly([(12, 68), (24, 90), (106, 95), (130, 64), (122, 58), (30, 61)], wd, grad=(.74, .46)); cv.relit((cv.part == h) & (((cv.Y - cv.X * .04) % 5) < 1), -.16)
    cv.poly([(12, 68), (30, 61), (122, 58), (130, 64), (120, 66), (30, 69)], wd2, .78, part=h)
    for x in (48, 66, 84): cv.ell(x, 78 + (x - 48) * .06, 2.4, 2.4, cv.m('#1e1820'), flat=.2, part=h)
    cv.cap(64, 62, 78, 6, 2.2, 1.4, wd2); cv.cap(50, 26, 98, 16, 1.3, 1.3, wd2)
    s = cv.poly([(55, 27), (94, 19), (92, 44), (82, 38), (72, 50), (62, 40), (57, 46)], sl, grad=(.86, .6)); cv.relit((cv.part == s) & (((cv.X) % 9) < 1), -.1)
    for (x, w, hh, ln) in ((20, 6, 26, -.1), (34, 5, 18, .1), (112, 7, 30, .12), (98, 5, 16, -.1), (126, 5, 20, .05)): crystal(cv, x, gy - 5, w, hh, ice, ln)
    drape(cv, (cv.mat == wd2) & (cv.Y > 50), sn, 3, 5, 1); return cv
def cairn():
    cv = Cv(30, 38); st = cv.m('#8a8c98'); sn = cv.m('#f4f8fc'); gy = 36
    for (y, rx, ry) in ((gy - 5, 12, 6), (gy - 14, 9, 5), (gy - 21, 7, 4.5), (gy - 27, 5, 3.5), (gy - 32, 3, 2.6)): cv.ell(15, y, rx, ry, st)
    drape(cv, cv.mat == st, sn, 2, 2, 1); return cv
add('lm_frozen_ship', frozen_ship(), foot=(6, 2)); add('lm_ice_arch', rock_arch('#a8d0e8', '#f4f8fc', 3), foot=(1, 1)); add('cairn', cairn(), harvest='stone', hp=5)

# ---------------------------------------------------------------- Mirefen
def stilt_hut():
    cv = Cv(72, 88); wd = cv.m('#6a5238'); wd2 = cv.m('#4e3c2a'); th = cv.m('#8a8a4a'); dk = cv.m('#1e1820'); gl = cv.m('#ffd98a'); gy = 85
    for x in (14, 31, 48, 58): cv.rect(x, 46, x + 2.6, gy - (x % 3), wd2, .5)
    cv.cap(15, 70, 59, 58, .9, .9, wd2); cv.cap(15, 58, 59, 70, .9, .9, wd2)
    for y in range(50, gy - 2, 5): cv.rect(20, y, 28, y + 1.4, wd, .7)
    cv.rect(19.5, 46, 21, gy - 1, wd, .6); cv.rect(27, 46, 28.5, gy - 1, wd, .6)
    f = cv.rect(8, 43, 66, 47.5, wd, .74); planks(cv, f, 5)
    w = cv.rect(13, 23, 61, 43, wd, .6); planks(cv, w, 4); cv.relit((cv.part == w) & (cv.X > 50), -.14)
    cv.rect(31, 29, 40, 43, dk, .25, part=w); cv.rect(47, 28, 54, 35, gl, .95, part=w); cv.rect(50, 28, 51, 35, wd2, .4, part=w); cv.glow[28:35, 47:54] = True
    r = cv.poly([(5, 25), (20, 5), (54, 5), (69, 25)], th, grad=(.88, .5)); cv.relit((cv.part == r) & (((cv.X * .5 + cv.Y) % 4) < 1), -.14); cv.relit((cv.part == r) & (cv.X > 52), -.12)
    drape(cv, cv.part == r, cv.m('#5a8a3e'), 3, 8, 1); return cv
def sunken_head():
    cv = Cv(64, 66); st = cv.m('#8a9088'); dk = cv.m('#2a2a30'); ms = cv.m('#5a8a3e'); mud = cv.m('#4a4a32'); gy = 63
    p = cv.ell(31, 40, 21, 27, st, rot=.22); cut(cv, (cv.part == p) & (cv.Y > gy - 4)); cv.rect(14, 9, 46, 16, st, .8, part=p)
    cv.relit((cv.part == p) & (abs(cv.Y - 16.5) < 1), -.25)
    for (x, y) in ((24, 30), (38, 33)): cv.ell(x, y, 4, 2.6, dk, flat=.25, rot=.22, part=p)
    cv.poly([(30, 30), (33.5, 31), (33, 43), (28, 42)], st, .82, part=p); cv.relit((cv.part == p) & (abs(cv.Y - 49 - (cv.X - 30) * .22) < 1) & (abs(cv.X - 30) < 8), -.3)
    drape(cv, cv.part == p, ms, 5, 6, 2); speck(cv, (cv.part == p) & (cv.mat == st), rgb('#6a7068'), 30, 2)
    m = cv.ell(31, gy - 2, 29, 5, mud, flat=.55); cv.relit((cv.part == m) & (cv.Y < gy - 4), .12); return cv
add('lm_stilt_hut', stilt_hut(), foot=(3, 1), glow=True); add('lm_sunken_head', sunken_head(), foot=(3, 1))

# ---------------------------------------------------------------- Emberfall
def brazier(cv, x, by):
    ir = cv.m('#3a3238'); cv.rect(x - 1, by - 10, x + 1, by, ir, .5); cv.poly([(x - 5, by - 14), (x + 5, by - 14), (x + 3, by - 9), (x - 3, by - 9)], ir, .7); flame(cv, x, by - 13, 4, 10)
def altar():
    cv = Cv(88, 72); ob = cv.m('#3e343e'); ob2 = cv.m('#544858'); lv = cv.m('#ff7a1e'); gy = 69
    for i, (x0, x1) in enumerate(((6, 82), (13, 75), (20, 68))):
        y1 = gy - i * 7; s = cv.rect(x0, y1 - 7, x1, y1, ob, .5); cv.rect(x0, y1 - 7, x1, y1 - 5, ob2, .76, part=s); cv.relit((cv.part == s) & (cv.X > x1 - 9), -.14)
    b = cv.rect(28, gy - 36, 60, gy - 21, ob, .56); cv.rect(26, gy - 39, 62, gy - 35, ob2, .8, part=b); cv.relit((cv.part == b) & (cv.X > 52), -.16)
    for x in (36, 44, 52): cv.rect(x - .6, gy - 35, x + .6, gy - 23, lv, .9, part=b)
    cv.rect(34, gy - 24, 54, gy - 22.6, lv, .9, part=b); cv.glow[gy - 36:gy - 21, 34:55] = True
    brazier(cv, 14, gy - 14); brazier(cv, 74, gy - 14); return cv
def spire(col, vein, h=110, seed=1, scorch=False):
    cv = Cv(56, h); rk = cv.m(col); gy = h - 3; r = random.Random(seed)
    p = cv.poly([(10, gy), (14, gy - 30), (20, gy - 52), (22, gy - 80), (28, 4), (33, gy - 70), (38, gy - 50), (36, gy - 34), (44, gy - 22), (47, gy)], rk, grad=(.82, .5))
    cv.relit((cv.part == p) & (cv.X > 28 + (cv.Y - 50) * .05), -.2); cv.relit((cv.part == p) & (cv.X < 22 + (gy - cv.Y) * .04), .12); strata(cv, p, 9, -.1, .5)
    x, y = 28.0, 10.0
    while y < gy - 4:                                              # a vein running down it, jagged
        cv.px(x, y, rgb(vein), True); y += 1; x += r.choice((-1, 0, 0, 1)); x = max(18, min(38, x))
        if r.random() < .12: cv.px(x + r.choice((-1, 1)), y, rgb(vein), True)
    cv.ell(8, gy - 2, 6, 3.4, rk); cv.ell(48, gy - 2, 5, 3, rk)
    if scorch: cut(cv, (cv.part == p) & (abs(cv.X - 28 - (cv.Y - 4) * .08) < 1.2) & (cv.Y < 40))
    return cv
add('lm_altar', altar(), foot=(5, 2), glow=True); add('lm_obsidian_spire', spire('#3a3038', '#ff8a2a', 110, 2), foot=(2, 1), glow=True)

# ---------------------------------------------------------------- Glimmer Highlands
def great_crystal():
    cv = Cv(84, 128); c1 = cv.m('#8ae0f0'); c2 = cv.m('#f0a8e8'); c3 = cv.m('#a898f0'); rk = cv.m('#5a4e7a'); gy = 125
    crystal(cv, 22, gy - 4, 8, 62, c3, -.16); crystal(cv, 62, gy - 4, 9, 78, c2, .14); crystal(cv, 42, gy - 2, 13, 118, c1, .01)
    crystal(cv, 30, gy - 1, 6, 40, c1, -.1); crystal(cv, 55, gy - 1, 6, 34, c1, .12); crystal(cv, 12, gy - 1, 5, 24, c2, -.22); crystal(cv, 72, gy - 1, 5, 26, c3, .2)
    b = cv.ell(42, gy - 2, 38, 6, rk); cut(cv, (cv.part == b) & (cv.Y > gy)); speck(cv, (cv.mat == c1) | (cv.mat == c2) | (cv.mat == c3), (255, 255, 255), 16, 4, True); return cv
def mine():
    cv = Cv(92, 72); rk = cv.m('#6a5e8a'); dk = cv.m('#120e16'); wd = cv.m('#7a5230'); ir = cv.m('#4a4a56'); c1 = cv.m('#8ae0f0'); gy = 69
    p = cv.ell(46, 44, 44, 38, rk); cut(cv, (cv.part == p) & (cv.Y > gy - 3)); strata(cv, p, 8, -.12, .3); cv.relit((cv.part == p) & (cv.X > 66), -.15)
    cv.poly([(30, gy - 3), (30, gy - 28), (36, gy - 36), (56, gy - 36), (62, gy - 28), (62, gy - 3)], dk, .2, part=p)
    for x in (28, 60): cv.rect(x, gy - 34, x + 4, gy - 3, wd, .62)
    l = cv.rect(25, gy - 39, 67, gy - 34, wd, .78); planks(cv, l, 6)
    for x in (40, 52): cv.rect(x, gy - 12, x + 1.2, gy, ir, .7)
    for y in (gy - 9, gy - 5, gy - 1.6): cv.rect(38, y, 55, y + 1.2, wd, .5)
    crystal(cv, 12, gy - 6, 4, 16, c1, -.15); crystal(cv, 80, gy - 5, 4, 20, c1, .12); crystal(cv, 74, gy - 4, 3, 11, cv.m('#f0a8e8'), -.1); return cv
def minecart():
    cv = Cv(28, 22); ir = cv.m('#5a5a66'); c1 = cv.m('#8ae0f0'); gy = 20
    crystal(cv, 10, 10, 3, 8, c1, -.1); crystal(cv, 16, 10, 3.5, 9, cv.m('#f0a8e8'), .1); crystal(cv, 20, 10, 2.5, 6, c1, .2)
    p = cv.poly([(3, 8), (25, 8), (22, 16), (6, 16)], ir, grad=(.8, .5)); cv.relit((cv.part == p) & (abs(cv.Y - 9) < 1), .15)
    for x in (9, 19): cv.ell(x, gy - 2.5, 2.6, 2.6, cv.m('#2a2a32'))
    return cv
add('lm_great_crystal', great_crystal(), foot=(4, 1), glow=True); add('lm_mine', mine(), foot=(5, 2)); add('minecart', minecart(), harvest='crystal', hp=3)

# ---------------------------------------------------------------- Saltwind Coast
def lighthouse():
    cv = Cv(64, 136); wh = cv.m('#ece8e0'); rd = cv.m('#c0392b'); ir = cv.m('#3a3a44'); gl = cv.m('#ffe9a8'); rk = cv.m('#7a7a84'); dk = cv.m('#241a22'); gy = 133
    for (x, y, rx, ry) in ((16, gy - 4, 12, 6), (46, gy - 4, 13, 6.5), (31, gy - 2, 14, 5)): cv.ell(x, y, rx, ry, rk)
    p = cv.poly([(18, gy - 5), (24, 34), (40, 34), (46, gy - 5)], wh, grad=(.86, .66)); cv.relit((cv.part == p) & (cv.X > 37), -.18); cv.relit((cv.part == p) & (cv.X < 26), .08)
    for (y0, y1) in ((46, 62), (82, 100)): cv.repaint((cv.part == p) & (cv.Y >= y0) & (cv.Y < y1), rd)
    cv.poly([(28, gy - 5), (28, gy - 17), (32, gy - 21), (36, gy - 17), (36, gy - 5)], dk, .3, part=p)
    for y in (70, 108): cv.rect(30, y, 34, y + 6, dk, .3, part=p)
    cv.rect(19, 30, 45, 34.5, ir, .6); cv.rect(20, 26, 21, 30, ir, .6); cv.rect(43, 26, 44, 30, ir, .6); cv.rect(20, 26, 44, 27, ir, .7)
    l = cv.rect(25, 16, 39, 30, gl, .95); cv.rect(31.4, 16, 32.6, 30, ir, .5, part=l); cv.rect(25, 16, 26.2, 30, ir, .5, part=l); cv.rect(37.8, 16, 39, 30, ir, .5, part=l); cv.glow[16:30, 25:39] = True
    cv.poly([(22, 17), (32, 4), (42, 17)], rd, grad=(.86, .5)); cv.rect(31.4, 1, 32.6, 5, ir, .6); return cv
def shipwreck():
    cv = Cv(140, 88); wd = cv.m('#6a5038'); wd2 = cv.m('#8a6a48'); dk = cv.m('#1e1820'); sw = cv.m('#3a7a5a'); gy = 85
    h = cv.poly([(8, 52), (20, gy - 1), (62, gy), (70, 58), (64, 50)], wd, grad=(.74, .46)); cv.relit((cv.part == h) & (((cv.Y - cv.X * .05) % 5) < 1), -.16)
    cv.poly([(8, 52), (64, 50), (70, 58), (60, 60), (22, 60)], wd2, .78, part=h); cv.ell(36, 70, 2.4, 2.4, dk, flat=.2, part=h)
    for i in range(5):                                             # the open ribs of the broken half
        x = 78 + i * 9; h = 20 - i * 2; ring(cv, x, 42 + h + i * 3, 5, h, 2, wd2, ymax=gy - 1, legs=True)
    cv.cap(58, gy - 3, 122, gy - 4, 2.4, 1.8, wd)
    cv.cap(44, 56, 30, 8, 2.2, 1.3, wd2); cv.cap(20, 22, 46, 16, 1.2, 1.2, wd2); s = cv.poly([(22, 23), (44, 18), (42, 34), (34, 30), (28, 38)], cv.m('#c8c4b8'), grad=(.84, .6))
    b = cv.poly([(104, gy), (108, gy - 22), (128, gy - 26), (134, gy - 4), (130, gy)], wd, grad=(.74, .46)); cv.relit((cv.part == b) & ((cv.Y % 5) < 1), -.16)
    drape(cv, (cv.mat == wd2) & (cv.Y > 44) & (cv.X < 72), sw, 2, 3, 1); speck(cv, (cv.mat == wd) & (cv.Y > gy - 12), rgb('#3a7a5a'), 40, 6); return cv
def rowboat():
    cv = Cv(46, 22); wd = cv.m('#8a6238'); dk = cv.m('#3a2a20'); p = cv.ell(23, 9, 21, 10, wd); cut(cv, (cv.part == p) & (cv.Y < 8)); planks(cv, p, 4, -.12, True)
    cv.ell(23, 9, 19, 3, dk, flat=.34, part=p); cv.rect(20, 7.5, 26, 10.5, wd, .8, part=p); cv.cap(6, 4, 34, 12, .8, .8, cv.m('#c8a070')); return cv
add('lm_lighthouse', lighthouse(), foot=(3, 1), glow=True); add('lm_shipwreck', shipwreck(), foot=(7, 2)); add('rowboat', rowboat(), foot=(2, 1))

# ---------------------------------------------------------------- Emberleaf Vale
def chapel():
    cv = Cv(104, 104); st = cv.m('#8e8a86'); dk = cv.m('#1e1820'); iv = cv.m('#b8482a'); bl = cv.m('#c8a030'); gy = 101
    w = cv.poly([(6, gy), (6, 62), (14, 62), (14, 54), (24, 54), (24, gy)], st, .5); courses(cv, w, 6, 10)           # the far side wall, broken down in steps
    w2 = cv.poly([(80, gy), (80, 50), (88, 50), (88, 60), (98, 60), (98, 70), (98, gy)], st, .5); courses(cv, w2, 6, 10)
    g = cv.poly([(22, gy), (22, 46), (52, 10), (82, 46), (82, gy)], st, grad=(.82, .58)); courses(cv, g, 6, 10); cv.relit((cv.part == g) & (cv.X > 64), -.14)
    cut(cv, (cv.part == g) & emask(cv, 52, 44, 9, 9)); cv.rect(51.3, 35, 52.7, 53, st, .7, part=g); cv.rect(43, 43.3, 61, 44.7, st, .7, part=g)
    cv.poly([(42, gy), (42, gy - 22), (52, gy - 32), (62, gy - 22), (62, gy)], dk, .22, part=g)
    a = cv.rect(45, 2, 59, 14, st, .74); cut(cv, (cv.part == a) & emask(cv, 52, 9, 4, 5)); cv.ell(52, 9.5, 2.6, 3, bl, flat=.85); cv.poly([(43, 3), (52, -3), (61, 3)], st, .86, part=a)
    drape(cv, (cv.part == g) | (cv.part == w) | (cv.part == w2), iv, 4, 12, 1); speck(cv, (cv.part == g) & (cv.mat == st) & (cv.X < 40), rgb('#b8482a'), 26, 4); return cv
def grave(kind):
    cv = Cv(16, 22); st = cv.m('#8a8c96'); gy = 20
    if kind == 0: p = cv.ell(8, 9, 5.5, 6, st); cv.rect(2.5, 9, 13.5, gy, st, .6, part=p); cv.relit((cv.part == p) & (abs(cv.Y - 9) < .6) & (abs(cv.X - 8) < 3), -.25); cv.relit((cv.part == p) & (abs(cv.Y - 12) < .6) & (abs(cv.X - 8) < 3), -.25)
    else: p = cv.rect(6.5, 3, 9.5, gy, st, .66); cv.rect(3, 7, 13, 10, st, .76, part=p)
    cv.relit((cv.part == p) & (cv.X > 10), -.15); drape(cv, cv.part == p, cv.m('#7a8a4a'), 2, kind + 1, 1); return cv
def scarecrow():
    cv = Cv(32, 50); wd = cv.m('#6a4a2e'); ct = cv.m('#7a5a8a'); pk = cv.m('#e08a30'); st = cv.m('#d8b04a'); gy = 48
    cv.rect(15, 16, 17, gy, wd, .6); cv.cap(3, 19, 29, 19, 1.2, 1.2, wd); c = cv.poly([(8, 17), (24, 17), (22, 36), (10, 36)], ct, grad=(.8, .5)); cv.poly([(3, 17), (9, 17), (8, 24), (3, 22)], ct, .7, part=c); cv.poly([(23, 17), (29, 17), (29, 22), (24, 24)], ct, .56, part=c)
    for x in (2, 30): cv.cap(x, 20, x, 24, 1, .6, st)
    h = cv.ell(16, 10, 6.5, 6, pk); cv.relit((cv.part == h) & (abs(cv.X - 16) > 2) & (abs(cv.X - 16) < 3), -.15); cv.px(13, 10, rgb('#241a22')); cv.px(18, 10, rgb('#241a22')); cv.pxs(((13, 13), (14, 13), (16, 13), (17, 13), (18, 13)), rgb('#241a22'))
    cv.poly([(7, 5.5), (25, 5.5), (20, 3), (17, -1), (12, 3)], st, .78); return cv
add('lm_chapel', chapel(), foot=(5, 1)); add('grave0', grave(0)); add('grave1', grave(1)); add('scarecrow_post', scarecrow())

# ---------------------------------------------------------------- Sporehollow
def giant_cap():
    cv = Cv(136, 136); stm = cv.m('#d8d0e0'); capc = cv.m('#8a3a6a'); gl = cv.m('#4a2a4a'); sp = cv.m('#f0e0f0'); gy = 133
    c = cv.ell(68, 52, 64, 48, capc); cut(cv, (cv.part == c) & (cv.Y > 60 - ((cv.X - 68) / 64) ** 2 * 6))
    for (x, y, r) in ((40, 30, 7), (70, 18, 9), (98, 34, 6), (56, 46, 4), (86, 48, 5), (22, 46, 4), (112, 50, 4)): cv.ell(x, y, r, r * .7, sp, flat=.84, part=c)
    def under():
        g = cv.ell(68, 60, 56, 9, gl, flat=.36); cv.relit((cv.part == g) & ((((cv.X - 68) * .9) % 5) < 1), -.12)
    behind(cv, under)
    def stem():
        s = cv.poly([(52, gy), (56, gy - 30), (58, 58), (78, 58), (80, gy - 30), (86, gy)], stm, grad=(.62, .8)); cv.relit((cv.part == s) & (cv.X > 74), -.18); cv.relit((cv.part == s) & ((cv.X % 6) < 1), -.08)
    behind(cv, stem)
    for (x, h) in ((30, 22), (104, 28), (112, 16)):                # the young ones at its foot
        q = cv.ell(x, gy - h, 9, 7, cv.m('#5ac8d8')); cut(cv, (cv.part == q) & (cv.Y > gy - h + 2)); behind(cv, lambda: cv.rect(x - 2, gy - h - 2, x + 2, gy, stm, .7)); cv.glow[gy - h - 7:gy - h + 2, x - 9:x + 9] = True
    return cv
def spore_shrine():
    cv = Cv(76, 76); st = cv.m('#6a7078'); gs = cv.m('#5ac8d8'); stm = cv.m('#d8d0e0'); gy = 73
    for (x, h, w) in ((10, 44, 6), (66, 50, 6), (24, 30, 5)): p = cv.poly([(x - w, gy), (x - w + 1, gy - h + 4), (x, gy - h), (x + w - 1, gy - h + 5), (x + w, gy)], st, grad=(.82, .5)); cv.relit((cv.part == p) & (cv.X > x + 1), -.16)
    a = cv.rect(24, gy - 14, 56, gy, st, .56); cv.rect(21, gy - 18, 59, gy - 13, st, .8, part=a); courses(cv, a, 6, 9)
    for (x, h, r) in ((40, 22, 10), (31, 10, 5), (50, 12, 6)):
        q = cv.ell(x, gy - 18 - h, r, r * .7, gs); cut(cv, (cv.part == q) & (cv.Y > gy - 18 - h + 2)); behind(cv, lambda: cv.rect(x - 1.5, gy - 20 - h, x + 1.5, gy - 17, stm, .74)); cv.glow[int(gy - 18 - h - r):int(gy - 16 - h), int(x - r):int(x + r)] = True
    speck(cv, cv.mat == st, rgb('#5ac8d8'), 12, 3, True); return cv
add('lm_giant_cap', giant_cap(), foot=(2, 1), glow=True); add('lm_spore_shrine', spore_shrine(), foot=(4, 1), glow=True)

# ---------------------------------------------------------------- Stormcrag
def menhir(seed):
    cv = Cv(24, 50); st = cv.m('#8a8478'); gy = 48; r = random.Random(seed); t = r.randint(4, 10); l = r.uniform(-2, 2)
    p = cv.poly([(5, gy), (6 + l, t + 8), (10 + l, t), (16 + l, t + 3), (19, gy)], st, grad=(.84, .54)); cv.relit((cv.part == p) & (cv.X > 13), -.18)
    cv.relit((cv.part == p) & (abs(cv.Y - (t + 16)) < 1) & (cv.X > 8) & (cv.X < 16), -.2); cv.relit((cv.part == p) & (emask(cv, 12, t + 24, 3, 3)) & ~emask(cv, 12, t + 24, 2, 2), -.2)
    drape(cv, cv.part == p, cv.m('#a8a45c'), 2, seed, 1); return cv
def dolmen():
    cv = Cv(80, 60); st = cv.m('#8a8478'); dk = cv.m('#241a22'); gy = 57
    cv.rect(22, 22, 58, gy, dk, .2)
    for x in (12, 56): p = cv.poly([(x, gy), (x + 1, 20), (x + 12, 20), (x + 13, gy)], st, grad=(.78, .5)); cv.relit((cv.part == p) & (cv.X > x + 8), -.16)
    c = cv.ell(40, 15, 38, 11, st); cv.relit((cv.part == c) & (cv.Y > 18), -.12); drape(cv, cv.part == c, cv.m('#a8a45c'), 3, 5, 1); return cv
def flags():
    cv = Cv(76, 44); wd = cv.m('#6a4a2e'); gy = 42
    cv.rect(4, 4, 6, gy, wd, .6); cv.rect(70, 8, 72, gy, wd, .6)
    cols = ['#c0392b', '#e8b230', '#3a7ac8', '#e8e0d0', '#3a8a4a', '#c0392b', '#e8b230', '#3a7ac8']
    for i, c in enumerate(cols):
        x = 9 + i * 7.6; y = 6 + math.sin(i / 7 * math.pi) * 7 + i * .5; cv.poly([(x, y), (x + 6, y + .4), (x + 3, y + 9)], cv.m(c), grad=(.84, .56))
    for i in range(66): x = 5 + i; cv.px(x, 5 + math.sin((x - 5) / 66 * math.pi) * 7 + (x - 5) * .06, rgb('#3a2a20'))
    return cv
add('menhir0', menhir(1), harvest='stone', hp=8); add('menhir1', menhir(4), harvest='stone', hp=8); add('lm_dolmen', dolmen(), foot=(4, 1)); add('lm_storm_spire', spire('#6a6258', '#bfe8ff', 118, 7, True), foot=(2, 1), glow=True); add('prayer_flags', flags(), solid=0)

# ---------------------------------------------------------------- the Bone Barrens
def titan_skull():
    cv = Cv(120, 96); bn = cv.m('#e0d4b8'); dk = cv.m('#1e1820'); gy = 93
    cv.cap(26, 44, 6, 12, 7, 1.5, bn); cv.cap(94, 44, 114, 12, 7, 1.5, bn)
    s = cv.ell(60, 46, 42, 36, bn); cv.rect(34, 60, 86, gy - 8, bn, .56, part=s); cv.relit((cv.part == s) & (cv.X > 82), -.14)
    for (x, r) in ((42, 11), (78, 10)): cv.ell(x, 50, r, 12, dk, flat=.2, part=s)
    cv.poly([(56, 62), (60, 54), (64, 62), (62, 72), (58, 72)], dk, .2, part=s)
    for x in range(36, 86, 6): cv.rect(x, gy - 14, x + 4, gy - 4, bn, .74); cv.relit((cv.part == cv._p) & (cv.X > x + 2.6), -.2)
    for (x0, y0, x1, y1) in ((52, 14, 58, 30), (58, 30, 54, 38), (70, 20, 74, 32)): cv.cap(x0, y0, x1, y1, .5, .5, cv.m('#8a7a68'))
    speck(cv, (cv.part == s) & (cv.mat == bn), rgb('#c8b898'), 60, 3); return cv
def ossuary_gate():
    cv = Cv(104, 96); st = cv.m('#6a5e5a'); bn = cv.m('#e0d4b8'); dk = cv.m('#120e16'); gy = 93
    cv.rect(30, 30, 74, gy, dk, .16)
    for x in (10, 70):
        p = cv.rect(x, 26, x + 24, gy, st, .56); courses(cv, p, 8, 12); cv.relit((cv.part == p) & (cv.X > x + 17), -.16)
        for (sx, sy) in ((x + 7, 40), (x + 17, 40), (x + 12, 56), (x + 7, 72), (x + 17, 72)):
            k = cv.ell(sx, sy, 4, 4, bn, part=p); cv.px(sx - 2, sy, rgb('#241a22')); cv.px(sx + 1, sy, rgb('#241a22'))
    l = cv.rect(6, 14, 98, 27, st, .7); courses(cv, l, 7, 13); cv.cap(8, 12, 96, 12, 2.6, 2.6, bn)
    h = cv.ell(52, 18, 9, 8, bn); cv.ell(48.5, 17, 2.2, 2.4, dk, flat=.2, part=h); cv.ell(55.5, 17, 2.2, 2.4, dk, flat=.2, part=h); cv.cap(44, 14, 36, 2, 2.4, .8, bn); cv.cap(60, 14, 68, 2, 2.4, .8, bn)
    speck(cv, (cv.mat == dk) & (cv.Y > 50), rgb('#ff5a2a'), 4, 3, True); return cv
def sword():
    cv = Cv(14, 32); ir = cv.m('#9a9aa8'); cv.rect(6, 8, 8, 30, ir, .7); cv.relit((cv.mat == ir) & (cv.X > 7), -.2); cv.rect(2.5, 8, 11.5, 10, cv.m('#6a5a3a'), .7); cv.rect(6, 2, 8, 8, cv.m('#4a3a2a'), .6); cv.ell(7, 2, 1.6, 1.6, cv.m('#6a5a3a'))
    cv.poly([(8, 11), (12, 13), (11, 19), (8, 16)], cv.m('#8a2a2a'), .7); return cv
def bonepile():
    cv = Cv(32, 20); bn = cv.m('#e0d4b8'); p = blob(cv, 16, 13, 14, 6, bn, 3, 7); cv.cap(4, 8, 22, 14, 1.3, 1.3, bn); cv.cap(26, 6, 12, 16, 1.3, 1.3, bn); k = cv.ell(20, 8, 4, 4, bn); cv.px(18, 8, rgb('#241a22')); cv.px(21, 8, rgb('#241a22')); return cv
add('lm_titan_skull', titan_skull(), foot=(5, 2)); add('lm_ossuary_gate', ossuary_gate(), foot=(6, 1), glow=True); add('sword_grave', sword()); add('bone_pile', bonepile(), harvest='loot', hp=1); add('lm_bone_ribs', ribcage('#e0d4b8', True), foot=(7, 1))

# ---------------------------------------------------------------- rare veins: the better the island, the better the lode
def vein(kind):
    cv = Cv(30, 28); gy = 26
    rk = cv.m({'gilt': '#7a6a5a', 'prism': '#4a4660', 'moon': '#6a7080', 'star': '#241e30'}[kind]); p = cv.ell(15, 17, 13, 10, rk); cut(cv, (cv.part == p) & (cv.Y > gy)); cv.ell(8, 21, 6, 5, rk, part=p); cv.ell(23, 20, 6, 6, rk, part=p); cut(cv, (cv.part == p) & (cv.Y > gy))
    if kind == 'gilt':
        g = cv.m('#f0c030'); cv.repaint((cv.part == p) & ((((cv.X + cv.Y * 1.4) % 9) < 2.2)), g); speck(cv, cv.mat == g, (255, 244, 190), 7, 2, True)
    elif kind == 'prism':
        for (x, w, h, c, ln) in ((10, 3, 13, '#8af0ff', -.15), (16, 4, 19, '#ff9ae8', .02), (22, 3, 12, '#fff08a', .16)): crystal(cv, x, 16, w, h, cv.m(c), ln)
        speck(cv, (cv.mat > rk), (255, 255, 255), 5, 2, True)
    elif kind == 'moon':
        ms = cv.m('#e8f0ff')
        for (x, y, r) in ((10, 13, 3.4), (18, 11, 4), (22, 18, 3), (13, 20, 2.6)): cv.ell(x, y, r, r, ms)
        speck(cv, cv.mat == ms, (255, 255, 255), 6, 4, True)
    else:
        c = cv.ell(15, 16, 5, 4.5, cv.m('#8a5af0')); cv.ell(15, 16, 2.4, 2.2, cv.m('#f0e8ff'), flat=.95, part=c); cv.glow[11:21, 10:20] = True
        speck(cv, (cv.part == p) & (cv.mat == rk), (255, 255, 255), 12, 5, True)
    return cv
for k in ('gilt', 'prism', 'moon', 'star'): add(f'vein_{k}', vein(k), harvest={'gilt': 'gilt_leaf', 'prism': 'prism_glass', 'moon': 'moonsilver', 'star': 'starglass'}[k], hp=7, glow=True)

# ---------------------------------------------------------------- pigments: what the four inks are ground from. Three of each colour; the richer ones grow further from home.
def pigment(kind):
    if kind in ('woad', 'marigold', 'madder', 'saffron'):                    # the ones that grow
        cv = Cv(24, 22); gy = 20; l = cv.m({'woad': '#3f8a7a', 'marigold': '#4f9a44', 'madder': '#5a9a48', 'saffron': '#5a9a48'}[kind]); p = None
        if kind == 'woad':
            for (x, tx, h) in ((7, 4, 11), (12, 12, 15), (17, 20, 11), (10, 8, 13), (15, 16, 13)):
                p = cv.cap(x, gy, tx, gy - h, 1.0, .7, l, part=p); cv.ell(lerp(x, tx, .45) - 2.2, gy - h * .45, 3.0, 1.3, l, rot=-.5, part=p); cv.ell(lerp(x, tx, .7) + 2.2, gy - h * .7, 2.8, 1.2, l, rot=.5, part=p)
            f = cv.m('#5a8af0')
            for (x, y) in ((4, 8), (12, 4), (20, 8), (8, 6), (16, 6)):
                for (dx, dy) in ((0, 0), (-1.6, 1.2), (1.6, 1.2), (0, 2.2)): cv.ell(x + dx, y + dy, 1.5, 1.4, f, part=p)
                cv.px(x, y + 1, rgb('#fff3b0'))
        elif kind == 'marigold':
            o = cv.m('#f4a020'); y_ = cv.m('#ffd84a')
            for (x, h) in ((6, 9), (12, 13), (18, 10)):
                p = cv.cap(x, gy, x, gy - h, .9, .7, l, part=p); cv.ell(x - 2.4, gy - h * .4, 2.8, 1.2, l, rot=-.5, part=p); cv.ell(x + 2.4, gy - h * .6, 2.8, 1.2, l, rot=.5, part=p)
                for i in range(8): a_ = i * math.tau / 8; cv.ell(x + math.cos(a_) * 2.6, gy - h - 1 + math.sin(a_) * 2.6, 1.6, 1.6, o, part=p)
                cv.ell(x, gy - h - 1, 2.0, 2.0, y_, part=p)
        elif kind == 'madder':
            r_ = cv.m('#b03a4a'); y_ = rgb('#ffe06a')
            for (x, tx, h) in ((8, 5, 11), (12, 12, 14), (16, 19, 11)):
                p = cv.cap(x, gy - 2, tx, gy - h, .9, .6, r_, part=p)
                for u in (.35, .65, .95): cv.ell(lerp(x, tx, u) - 2.6, gy - 2 - (h - 2) * u, 2.6, 1.0, l, rot=-.3, part=p); cv.ell(lerp(x, tx, u) + 2.6, gy - 2 - (h - 2) * u, 2.6, 1.0, l, rot=.3, part=p)
                cv.px(tx, gy - h - 1, y_)
            for (x0, x1) in ((9, 3), (12, 12), (15, 21), (11, 7), (13, 17)): cv.cap(x0, gy - 2, x1, gy + .5, 1.3, .6, r_, part=p)                 # the red roots, heaved up out of the ground
        else:
            v = cv.m('#8a5ad0'); t = rgb('#ff6a2a')
            for (x, h) in ((6, 8), (12, 11), (18, 8), (9, 6), (15, 6)):
                p = cv.cap(x, gy, x, gy - h, .7, .6, l, part=p); cv.cap(x - 2.6, gy, x - 1.6, gy - h * .7, .6, .3, l, part=p); cv.cap(x + 2.6, gy, x + 1.6, gy - h * .7, .6, .3, l, part=p)
                cv.ell(x - 1.5, gy - h - 1.5, 1.6, 3.0, v, rot=-.3, part=p); cv.ell(x + 1.5, gy - h - 1.5, 1.6, 3.0, v, rot=.3, part=p); cv.ell(x, gy - h - 1.2, 1.5, 2.8, v, part=p)
                cv.px(x, gy - h - 3, t); cv.px(x - 1, gy - h - 4, t); cv.px(x + 1, gy - h - 4, t)
        return cv
    if kind == 'soot':                                                       # a burnt-out stump, and the heap it left
        cv = Cv(26, 22); gy = 20; ch = cv.m('#2c282e'); ash = cv.m('#6a666c')
        p = blob(cv, 13, gy - 2, 11, 3.2, ash, 4, 7); cv.cap(13, gy - 2, 12, gy - 12, 5.2, 4.2, ch, part=p); cut(cv, (cv.part == p) & (cv.Y < gy - 13 + ((cv.X * 3) % 4)))
        cv.cap(16, gy - 8, 21, gy - 13, 1.4, .6, ch, part=p); cv.relit((cv.mat == ch) & (((cv.X * 2 + cv.Y) % 5) < 1), .16); speck(cv, cv.mat == ash, (40, 36, 42), 9, 3); cut(cv, (cv.part == p) & (cv.Y > gy)); return cv
    if kind == 'carmine':                                                    # a bed of crimson shells on a wet rock
        cv = Cv(28, 22); gy = 20; rk = cv.m('#5a6068'); c = cv.m('#d0306a'); p = cv.ell(14, gy - 4, 12, 6, rk); cut(cv, (cv.part == p) & (cv.Y > gy))
        for (x, y, r_) in ((7, gy - 8, 3.6), (14, gy - 11, 4.2), (21, gy - 8, 3.6), (10.5, gy - 4, 3.0), (18, gy - 4, 3.0)):
            s = cv.ell(x, y, r_, r_ * .86, c, cut=.2)
            for k in (-1, 0, 1): cv.relit((cv.part == s) & (np.abs(cv.X - x - k * r_ * .5 * (cv.Y - y + r_) / r_) < .5), -.2)
            cv.px(x - 1, y - 1, rgb('#ffb0c8'))
        return cv
    cv = Cv(28, 24); gy = 22                                                 # the ones that are dug: a rock, and what is in it
    base = {'azurite': '#6a6e7c', 'sulphur': '#8a8470', 'coal': '#3a363e', 'lapis': '#4a4a5c', 'jet': '#4a4650'}[kind]; rk = cv.m(base)
    p = cv.ell(14, gy - 7, 12, 8.5, rk); cv.ell(7, gy - 3, 6, 4.5, rk, part=p); cv.ell(22, gy - 4, 5.5, 5, rk, part=p); cut(cv, (cv.part == p) & (cv.Y > gy)); cv.relit((cv.mat == rk) & (((cv.Y * 3 + cv.X) % 11) < 1.0), -.1)
    if kind == 'azurite':
        b = cv.m('#2f6fd0'); cv.repaint((cv.part == p) & (((cv.X * 1.2 + cv.Y * 1.6) % 10) < 3.6) & (cv.Y > gy - 14), b); speck(cv, cv.mat == b, (138, 192, 255), 8, 2)
    elif kind == 'sulphur':
        y_ = cv.m('#f0d830')
        for (x, y, r_) in ((9, gy - 12, 3.6), (16, gy - 14, 4.2), (21, gy - 8, 3.2), (12, gy - 6, 3.0), (6, gy - 5, 2.4)): cv.ell(x, y, r_, r_ * .8, y_, part=p)
        speck(cv, cv.mat == y_, (255, 251, 208), 8, 5)
    elif kind == 'coal':
        k = cv.m('#1c1a22')
        for (x, y, w, h) in ((9, gy - 9, 4, 5), (16, gy - 12, 5, 6), (21, gy - 6, 3.4, 4), (12, gy - 4, 3.4, 3.4)): cv.poly([(x - w, y + h * .6), (x - w * .5, y - h), (x + w * .6, y - h * .8), (x + w, y + h * .4), (x, y + h)], k, grad=(1.2, .5), part=p)
        speck(cv, cv.mat == k, (138, 138, 154), 9, 6)
    elif kind == 'lapis':
        for (x, w, h, ln) in ((9, 3.4, 11, -.14), (15, 4.4, 16, .02), (21, 3.4, 10, .15)): crystal(cv, x, gy - 6, w, h, cv.m('#1f3fb0'), ln)
        speck(cv, (cv.mat > rk), (240, 200, 74), 9, 4)
    else:
        k = cv.m('#18141c')
        for (x, w, h, ln) in ((8, 3.6, 9, -.2), (14, 4.6, 13, .0), (20, 3.8, 10, .18)): crystal(cv, x, gy - 6, w, h, k, ln)
        speck(cv, cv.mat == k, (255, 255, 255), 6, 8)
    return cv
def lerp(a, b, t): return a + (b - a) * t
for k in ('woad', 'marigold', 'soot', 'madder', 'azurite', 'sulphur', 'coal', 'lapis', 'carmine', 'saffron', 'jet'):
    add('pig_' + k, pigment(k), solid=0 if k in ('woad', 'marigold', 'madder', 'saffron') else 1, harvest=k, hp={'woad': 2, 'marigold': 2, 'soot': 3, 'madder': 3, 'saffron': 3}.get(k, 5), sway=k in ('woad', 'marigold', 'madder', 'saffron'))

if __name__ == '__main__':
    names = list(L); W = 900; x = y = rh = 0; pos = {}
    for n in names:
        im = L[n]['img']; w2, h2 = im.width * 2, im.height * 2
        if x + w2 > W: x = 0; y += rh + 6; rh = 0
        pos[n] = (x, y); x += w2 + 6; rh = max(rh, h2)
    sh = Image.new('RGB', (W, y + rh), (96, 132, 84))
    for n in names: im = L[n]['img']; im2 = im.resize((im.width * 2, im.height * 2), Image.NEAREST); sh.paste(im2, pos[n], im2)
    sh.save('/tmp/landmarks.png'); print(len(names), 'pieces; in more than one piece:', [n for n in names if components(L[n]['img']) != 1])
