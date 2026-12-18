"""The benches where a station is worked by hand: every tool, vessel and surface, drawn with the same forge as the rest of the game.
Writes ../assets/ui/bench.png (one atlas) and ../data/bench.json ({name: [x, y, w, h]}; animations are name_0, name_1, ...).
`python3 gen_bench.py` also saves /tmp/bench_sheet.png, everything at three times its size, for looking over."""
import math, json, random
import numpy as np
from PIL import Image
from forge import Cv, rgb, shade, ramp

S = {}                                                                      # name -> PIL image
def put(name, im): S[name] = im if isinstance(im, Image.Image) else im.render()
def cut(cv, mask): cv.mat[mask] = -1; cv.part[mask] = 0; cv.over[mask] = 0
def speck(cv, sel, col, n, seed):
    r = random.Random(seed); ys, xs = np.where(sel)
    for _ in range(min(n, len(xs))):
        i = r.randrange(len(xs)); cv.px(xs[i], ys[i], col)
WOOD, WOOD_D, WOOD_L, IRON, BRASS, PAPER = '#8a5a34', '#5e3a22', '#b07a48', '#5f5b68', '#d8a838', '#f3e7c9'
PINE, ROPE, COPPER, CAST, STEEL, GREEN, NAVY, EBONY = '#c09a64', '#b9a06a', '#c07a44', '#4a4854', '#8e96a4', '#2f5a48', '#2a3450', '#3a2a2e'
def models(name, fn, n=5):
    """One drawing for each equipment model: the first has the bare name, the rest are name@2, name@3, ..."""
    for t in range(1, n + 1): put(name if t == 1 else '%s@%d' % (name, t), fn(t))

# ---------------------------------------------------------------- the room: flat tiles, drawn pixel by pixel
def tile_wall():
    """Brick, in courses, no two bricks quite the same: the back-room wall."""
    w, h = 64, 48; r = random.Random(3); a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255; base = rgb('#4a3d4c'); mortar = rgb('#33293a')
    a[..., :3] = mortar
    for row in range(6):
        off = 8 if row % 2 else 0
        for k in range(-1, 5):
            x0 = k * 16 + off; c = shade(base, r.choice([0, 0, 0, -1, 1])) if r.random() < .5 else base
            for y in range(row * 8, row * 8 + 7):
                for x in range(x0, x0 + 15): a[y, x % w, :3] = c
            for x in range(x0, x0 + 15): a[row * 8, x % w, :3] = shade(c, 1)                 # the top edge of each brick catches the lamp
            if r.random() < .3: a[row * 8 + r.randrange(2, 6), (x0 + r.randrange(2, 13)) % w, :3] = shade(c, -1)
    return Image.fromarray(a, 'RGBA')
def tile_planks():
    """The bench top from above: planks running across, grain, a knot here and there."""
    w, h = 96, 60; r = random.Random(7); a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255; base = rgb('#7a4e2c')
    for row in range(2):
        c0 = shade(base, 0) if row == 0 else rgb('#74492a'); y0 = row * 30
        a[y0:y0 + 30, :, :3] = c0; a[y0, :, :3] = rgb('#4e3018'); a[y0 + 1, :, :3] = rgb('#946238')
        for _ in range(9):                                                                     # grain
            y = y0 + r.randrange(4, 28); x = r.randrange(0, w); L = r.randrange(10, 34)
            for k in range(L): a[y, (x + k) % w, :3] = rgb('#6a4226')
        kx, ky = r.randrange(8, w - 8), y0 + r.randrange(8, 24)
        for dy in range(-1, 2):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) * 2 < 4: a[ky + dy, kx + dx, :3] = rgb('#523218')
        jx = r.randrange(10, w - 10); a[y0 + 1:y0 + 30, jx, :3] = rgb('#4e3018')              # where two boards meet end to end
    return Image.fromarray(a, 'RGBA')
def tile_benchside():
    """The bench from the side: a thick top, an apron under it with drawers, and the dark beneath."""
    w, h = 96, 76; cv = Cv(w, h); tp = cv.m('#8a5a34'); ap = cv.m('#6e4628'); dk = cv.m('#3a2618'); br = cv.m(BRASS)
    cv.rect(0, 0, w, 9, tp, .74); cv.rect(0, 9, w, 12, tp, .3); cv.rect(0, 12, w, 44, ap, .5); cv.rect(0, 44, w, h, dk, .35)
    for x0 in (4, 52):
        p = cv.rect(x0, 16, x0 + 40, 40, ap, .62); cv.rect(x0 + 1, 17, x0 + 39, 18, ap, .85, part=p); cv.rect(x0 + 1, 38, x0 + 39, 39, ap, .3, part=p); cv.ell(x0 + 20, 28, 2.6, 2.6, br, part=p)
    for x in (0, 48): cv.rect(x, 44, x + 5, h, ap, .42)
    return cv.render(outline=False, contact=False)
put('wall', tile_wall()); put('planks', tile_planks()); put('benchside', tile_benchside())

def lamp():
    cv = Cv(40, 50); ch = cv.m('#3a3640'); sh = cv.m('#6a5a3a'); gl = cv.m('#ffe9a0')
    cv.rect(19, 0, 21, 16, ch, .5); p = cv.poly([(8, 30), (16, 16), (24, 16), (32, 30)], sh, grad=(.8, .45)); cv.rect(6, 30, 34, 33, sh, .3, part=p)
    g = cv.ell(20, 34, 6, 4, gl, flat=.95, part=p); cut(cv, (cv.part == p) & (cv.Y > 37)); return cv
def shelf():
    cv = Cv(136, 40); wd = cv.m(WOOD); p = cv.rect(0, 30, 136, 35, wd, .7); cv.rect(0, 35, 136, 37, wd, .3, part=p)
    for x in (10, 124): cv.poly([(x - 4, 35), (x + 4, 35), (x, 40)], wd, .4, part=p)
    r = random.Random(5); x = 6
    for i in range(9):
        kind = ('jar', 'bottle', 'book', 'jar', 'pot', 'bottle', 'book', 'book', 'jar')[i]
        if kind == 'jar':
            g = cv.m(r.choice(['#7ab0c8', '#c89a5a', '#9a7ac8'])); q = cv.rect(x, 16, x + 10, 30, g, .6); cv.rect(x + 1, 13, x + 9, 16, cv.m('#a8824e'), .7, part=q); cv.rect(x + 2, 18, x + 3, 27, g, .95, part=q); x += 13
        elif kind == 'bottle':
            g = cv.m(r.choice(['#3a6a5a', '#6a3a4a', '#2f4f8a'])); q = cv.ell(x + 5, 24, 5, 6, g); cv.rect(x + 3, 10, x + 7, 20, g, .6, part=q); cv.rect(x + 3, 8, x + 7, 10, cv.m('#c8a060'), .7, part=q); x += 13
        elif kind == 'book':
            g = cv.m(r.choice(['#8a3a3a', '#3a5a8a', '#4a7a4a', '#8a6a2a'])); hh = r.randrange(14, 19); q = cv.rect(x, 30 - hh, x + 6, 30, g, .6); cv.rect(x + 1, 30 - hh + 3, x + 5, 30 - hh + 4, g, .95, part=q); x += 7
        else:
            g = cv.m('#b8643a'); q = cv.ell(x + 7, 24, 7, 6, g); cv.rect(x + 2, 15, x + 12, 18, g, .75, part=q); x += 17
        x += 2
    return cv
put('lamp', lamp()); put('shelf', shelf())

# ---------------------------------------------------------------- the Paper Vat (from the side, cut through so the pulp shows)
def vat_back(t=2):
    """The far wall of the vat, in shadow. 1 a pine wash tub, 2 an oak vat, 3 lined with sheet copper, 4 cast iron, 5 steel plate."""
    base = {1: '#3e3026', 2: '#33262c', 3: '#4a2c22', 4: '#2a2a32', 5: '#3a4048'}[t]
    cv = Cv(228, 92); dk = cv.m(base); cv.rect(0, 0, 228, 92, dk, .5)
    if t <= 2:
        for x in range(0, 228, 19 if t == 2 else 14): cv.rect(x, 0, x + 1, 92, dk, .32)          # the staves at the back
        cv.rect(0, 20, 228, 23, dk, .7); cv.rect(0, 70, 228, 73, dk, .7)
    else:
        for x in range(0, 228, 57): cv.rect(x, 0, x + 1, 92, dk, .3)                                # sheets or plates, seamed and riveted
        riv = rgb({3: '#8a5a3a', 4: '#5a5866', 5: '#7c8494'}[t])
        for x in range(4, 228, 57):
            for y in range(8, 92, 16): cv.px(x, y, riv); cv.px(x + 49, y, riv)
        if t == 5: br = cv.m('#7a6428'); cv.rect(0, 12, 228, 14, br, .6)
    return cv.render(outline=False, contact=False)
def vat_front(t=2):
    """The vat cut through, so you see into it: its two walls and its floor."""
    wall = {1: PINE, 2: WOOD, 3: WOOD, 4: CAST, 5: STEEL}[t]; face = {1: '#e0c088', 2: '#c89a62', 3: COPPER, 4: '#6a6876', 5: '#b4bcc8'}[t]
    cv = Cv(244, 102); wd = cv.m(wall); end = cv.m(face); ir = cv.m(IRON); br = cv.m(BRASS); rp = cv.m(ROPE); cu = cv.m(COPPER)
    for x0 in (0, 234):
        p = cv.rect(x0, 0, x0 + 10, 96, wd, .6); cv.rect(x0 + 2, 0, x0 + 8, 2, end, .8, part=p)
        cv.rect(x0 + (8 if x0 == 0 else 0), 0, x0 + (10 if x0 == 0 else 2), 96, end, .62, part=p)                     # the cut face, paler: this is a section
        if t <= 3: cv.relit((cv.part == p) & (cv.mat == wd) & ((cv.Y.astype(int) % 23) == 0), -.2)
        else:
            for y in range(8, 92, 14): cv.px(x0 + (3 if x0 == 0 else 6), y, rgb('#d8a838' if t == 5 else '#8a8896'))   # rivets down the plate
        if t >= 3: cv.rect(x0 - 1, 0, x0 + 11, 3, cu if t == 3 else br, .85, part=p)                                  # a metal cap along the rim
    b = cv.rect(0, 90, 244, 102, wd, .55); cv.rect(8, 90, 236, 92, end, .7, part=b)
    if t == 1:
        for y in (26, 70):
            for x0 in (0, 234):
                q = cv.rect(x0 - 1, y, x0 + 11, y + 4, rp, .7)
                for k in range(0, 12, 3): cv.px(x0 - 1 + k, y + 1 + (k // 3) % 2, rgb('#8a7448'))                      # rope hoops
    elif t <= 3:
        for y in (24, 72):
            for x0 in (-2, 232): q = cv.rect(x0, y, x0 + 14, y + 5, ir, .7); cv.rect(x0, y + 4, x0 + 14, y + 5, ir, .3, part=q); cv.px(x0 + 4, y + 2, rgb('#c8c4d4')); cv.px(x0 + 10, y + 2, rgb('#c8c4d4'))
    if t == 5:
        g = cv.ell(5, 46, 4.4, 4.4, br); cv.ell(5, 46, 2.8, 2.8, cv.m('#f3e7c9'), flat=.9, part=g); cv.px(5, 45, rgb('#b03a2e')); cv.px(6, 44, rgb('#b03a2e'))    # a gauge on the wall
    return cv
def wave(k):
    """The top of the pulp: a broken line of foam that drifts."""
    w = 48; a = np.zeros((4, w, 4), np.uint8); foam = rgb('#f4efd8'); deep = rgb('#c2bb9c')
    for x in range(w):
        ph = (x + k * 6) % 24
        if ph < 9: a[0 if ph % 9 < 5 else 1, x] = (*foam, 255)
        if (x + k * 6) % 12 < 2: a[3, x] = (*deep, 170)
    return Image.fromarray(a, 'RGBA')
def mould(t=2):
    """The mold, edge on. Better models have better molds: pine, oak, oak capped in brass, mahogany with brass wire, a brass frame with steel wire."""
    fr = {1: PINE, 2: WOOD_L, 3: WOOD_L, 4: '#8a3e2c', 5: BRASS}[t]; gr = {1: '#a07a48', 2: WOOD, 3: WOOD, 4: '#5a2418', 5: EBONY}[t]; wi = {1: '#d9c79a', 2: '#d9c79a', 3: '#d9c79a', 4: '#e8c860', 5: '#c8d0dc'}[t]
    cv = Cv(156, 26); wd = cv.m(fr); dk = cv.m(gr); wire = cv.m(wi); br = cv.m(BRASS)
    p = cv.rect(4, 14, 152, 21, wd, .66); cv.rect(4, 14, 152, 15, wd, .92, part=p); cv.rect(4, 20, 152, 21, wd, .32, part=p)        # the deckle, edge on
    cv.rect(10, 16, 146, 18, wire, .8, part=p)
    for x in range(12, 146, 6 if t < 4 else 3): cv.px(x, 17, rgb('#a8946a' if t < 5 else '#8a94a4'))
    for x0 in (0, 146):                                                                                                               # a grip at each end
        g = cv.rect(x0, 2, x0 + 10, 24, dk, .6); cv.rect(x0 + 1, 2, x0 + 3, 24, dk, .85, part=g); cv.rect(x0 + 1, 2, x0 + 9, 4, dk, .9, part=g)
        if t >= 3: cv.rect(x0, 13, x0 + 10, 15, br, .85, part=g); cv.rect(x0, 21, x0 + 10, 23, br, .7, part=g)
    return cv
def hand(flip):
    """A fist round a grip, a cuff behind it."""
    cv = Cv(18, 20); sk = cv.m('#e8b48a'); cf = cv.m('#5a6a8a'); lin = cv.m('#f0e6cf')
    p = cv.rect(4, 14, 14, 20, cf, .55); cv.rect(4, 14, 14, 15, lin, .85, part=p); cv.rect(4, 15, 6, 20, cf, .8, part=p)             # the sleeve, a linen cuff at its top
    cv.rect(3, 3, 15, 14, sk, .62, part=p); cut(cv, ((cv.X < 4) | (cv.X >= 14)) & ((cv.Y < 4) | (cv.Y >= 13)) & (cv.Y < 14))            # four fingers wrapped round the grip, corners rounded
    for y in (5.5, 8.5, 11.5): cv.relit((cv.part == p) & (cv.mat == sk) & (np.abs(cv.Y - y) < .5) & (cv.X > 4), -.26)                  # the gaps between them
    cv.relit((cv.part == p) & (cv.mat == sk) & (cv.X < 6) & (cv.Y < 13), .2); cv.relit((cv.part == p) & (cv.mat == sk) & (cv.X >= 13), -.14) # knuckles to the light
    cv.ell(11, 3.5, 4, 2.6, sk, part=p); cv.relit((cv.part == p) & (cv.mat == sk) & (cv.Y < 2.5), .16)                                 # the thumb, laid over the top
    im = cv.render(); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def splash(k):
    cv = Cv(26, 14); w = cv.m('#dfe9ee'); r = 3 + k * 3
    for dx in (-1, 1):
        cv.cap(13 + dx * (2 + k), 13, 13 + dx * (r + 3), 13 - (8 - k * 2), 1.4 - k * .25, .5, w)
    for i in range(3): cv.px(13 + (i - 1) * (4 + k * 2), 4 + k * 2 + (i % 2), rgb('#f4fbff'))
    return cv
def sheet_side():
    cv = Cv(140, 8); pp = cv.m(PAPER); p = cv.rect(0, 1, 140, 6, pp, .72); cv.rect(0, 1, 140, 2, pp, .98, part=p); cv.rect(0, 5, 140, 6, pp, .4, part=p)
    for x in range(6, 136, 11): cv.px(x, 3, rgb('#e2d4ae'))
    return cv
models('vat_back', vat_back); models('vat_front', vat_front); models('mould', mould); put('hand_l', hand(False)); put('hand_r', hand(True)); put('sheet_side', sheet_side())
for k in range(4): put('wave_%d' % k, wave(k))
for k in range(3): put('splash_%d' % k, splash(k))

# ---------------------------------------------------------------- the Ink Mill (from above)
def pot(t=4):
    """What the color is ground in, looked down into, the hollow left clear. 1 a stone mortar, 2 a marble basin, 3 a granite mill bound in iron, 4 a cast-iron pan with a brass lip, 5 a polished steel pan, riveted, with brass lugs."""
    body = {1: '#9a968c', 2: '#d8d4cc', 3: '#6e6a72', 4: '#55515e', 5: '#8e96a4'}[t]; lip = {1: '#b8b4a8', 2: '#f0ece6', 3: '#8e8a92', 4: BRASS, 5: '#c4ccd8'}[t]
    cv = Cv(164, 156); ir = cv.m(body); lt = cv.m(lip); dk = cv.m('#2e2a36'); lug = cv.m({3: '#3a3844', 4: '#55515e', 5: BRASS}.get(t, body)); c = (82, 78)
    if t >= 3:
        for dx in (-1, 1): h = cv.ell(c[0] + dx * 74, c[1], 9, 15, lug); cv.ell(c[0] + dx * 75, c[1], 4, 9, dk, flat=.4, part=h)
    p = cv.ell(c[0], c[1], 74, 74, cv.m('#3a3844') if t == 3 else ir)                                  # the mill's iron band is its outer ring
    if t == 3: cv.ell(c[0], c[1], 71.5, 71.5, ir, part=p)
    cv.ell(c[0], c[1], 70, 70, lt, part=p); cv.ell(c[0], c[1], 65, 65, ir, flat=.45, part=p)
    rim = (cv.part == p) & (((cv.X - c[0]) ** 2 + (cv.Y - c[1]) ** 2) >= 62.5 ** 2)
    if t == 1: speck(cv, rim, rgb('#7e7a70'), 130, 4); speck(cv, rim, rgb('#c4c0b4'), 70, 5)
    if t == 2:
        for (a0, a1, rr) in ((.3, 1.0, 67), (2.2, 2.9, 71), (3.9, 4.5, 66), (5.2, 5.8, 70)):
            for i in range(40): a = a0 + (a1 - a0) * i / 39; cv.px(int(c[0] + math.cos(a) * (rr + math.sin(i * .5) * 1.5)), int(c[1] + math.sin(a) * (rr + math.sin(i * .5) * 1.5)), rgb('#aaa6a0'))   # veins in the marble
    if t == 5:
        for i in range(16): a = i * math.tau / 16 + .2; cv.px(int(c[0] + math.cos(a) * 72), int(c[1] + math.sin(a) * 72), rgb(BRASS))
    cut(cv, ((cv.X - c[0]) ** 2 + (cv.Y - c[1]) ** 2) < 62.5 ** 2)
    return cv
def swirl(k):
    """Pale streaks on the turning liquid; laid over it and tinted."""
    n = 124; a = np.zeros((n, n, 4), np.uint8); c = n / 2
    for arm in range(3):
        for t in range(0, 70):
            ang = arm * math.tau / 3 + k * math.tau / 12 + t * .035; rr = 14 + arm * 13 + t * .12
            x, y = int(c + math.cos(ang) * rr), int(c + math.sin(ang) * rr * .98)
            if 0 <= x < n - 1 and 0 <= y < n: a[y, x] = (255, 255, 255, 120 - t); a[y, x + 1] = (255, 255, 255, max(0, 70 - t))
    return Image.fromarray(a, 'RGBA')
def paddle(t=3):
    """What you crush and stir with: the head where the hand points, the shaft running away down and to the right. 1 a stone pestle, 2 a glass muller, 3 a wooden paddle ringed with iron, 4 a steel blade on a wooden handle, 5 all steel with a brass collar."""
    head = {1: '#c4beb0', 2: '#bfe0ea', 3: WOOD_L, 4: '#b4bcc8', 5: '#c4ccd8'}[t]; shaft = {1: WOOD_L, 2: WOOD_L, 3: WOOD_L, 4: WOOD, 5: '#9aa2b0'}[t]
    cv = Cv(64, 74); wd = cv.m(shaft); hd = cv.m(head); col = cv.m(IRON if t == 3 else BRASS)
    p = cv.cap(12, 12, 58, 68, 2.6, 2.2, wd); cv.ell(9, 9, 8, 7, hd, rot=.8, part=p); cv.ell(7, 7, 3, 2.4, hd, flat=.95, part=p)
    if t >= 3: cv.cap(15, 15, 19, 20, 3.2, 3.2, col, part=p)
    cv.relit((cv.part == p) & (cv.mat == wd) & (((cv.X + cv.Y) % 9) < 1) & (cv.X > 22), -.16)
    return cv
def bit(k):
    """A piece of pigment: whole, cracked, crushed. Drawn pale, to be tinted its own color."""
    cv = Cv(18, 18); m = cv.m('#e6e2ea')
    if k == 0: p = cv.ell(9, 9, 7, 6.4, m); cv.ell(6.5, 6.5, 2, 1.5, m, flat=.99, part=p)
    elif k == 1:
        p = cv.ell(8, 9, 5.6, 5.2, m); cv.ell(13, 12, 3, 2.6, m); cv.relit((cv.part == p) & (np.abs(cv.X - cv.Y + 1) < .8), -.35)
    else:
        for (x, y, r) in ((5, 6, 2), (11, 5, 1.6), (8, 10, 2.2), (13, 11, 1.5), (4, 12, 1.4)): cv.ell(x, y, r, r * .8, m, flat=.6)
    return cv.render(outline=(k < 2))
def tray(t=2):
    body = {1: PINE, 2: WOOD, 3: WOOD, 4: CAST, 5: STEEL}[t]; floor_ = {1: '#6a4a2c', 2: '#4a2e1c', 3: '#4a2e1c', 4: '#2e2c36', 5: '#5c6270'}[t]
    cv = Cv(116, 72); wd = cv.m(body); fl = cv.m(floor_); mt = cv.m(IRON if t == 3 else BRASS); p = cv.rect(0, 0, 116, 72, wd, .62); cv.rect(0, 0, 116, 2, wd, .92, part=p); cv.rect(0, 70, 116, 72, wd, .3, part=p)
    cv.rect(6, 6, 110, 66, fl, .45, part=p); cv.rect(6, 6, 110, 9, fl, .22, part=p); cv.rect(6, 6, 9, 66, fl, .28, part=p)
    if t == 3 or t == 5:
        for (x, y) in ((0, 0), (110, 0), (0, 66), (110, 66)): cv.rect(x, y, x + 6, y + 6, mt, .75, part=p)           # shod corners
    return cv
def bottle():
    cv = Cv(18, 28); g = cv.m('#bcd0d8'); k = cv.m('#a8824e'); p = cv.ell(9, 18, 7, 8, g); cv.rect(6, 5, 12, 12, g, .7, part=p); cv.rect(5, 1, 13, 6, k, .7, part=p); cv.ell(6, 15, 1.6, 3, g, flat=.99, part=p)
    cut(cv, cv.Y > 26); return cv
models('pot', pot); models('paddle', paddle); models('tray', tray); put('bottle', bottle())
for k in range(4): put('swirl_%d' % k, swirl(k))
for k in range(3): put('bit_%d' % k, bit(k))

# ---------------------------------------------------------------- the Card Press (the bed from above; the press from the side)
def bed(t=2):
    """The bed of the press from above: a heavy frame, a pin at each corner, the plate's place left clear. Wood at first, then iron, green enamel, blue enamel, steel."""
    body = {1: WOOD, 2: IRON, 3: GREEN, 4: NAVY, 5: STEEL}[t]
    cv = Cv(160, 104); ir = cv.m(body); br = cv.m(IRON if t == 1 else BRASS); p = cv.rect(0, 0, 160, 104, ir, .6); cv.rect(0, 0, 160, 2, ir, .9, part=p); cv.rect(0, 102, 160, 104, ir, .3, part=p); cv.rect(0, 0, 2, 104, ir, .85, part=p)
    cv.rect(8, 8, 152, 96, ir, .32, part=p)
    if t >= 3: cv.rect(4, 4, 156, 5, br, .8, part=p); cv.rect(4, 99, 156, 100, br, .6, part=p); cv.rect(4, 4, 5, 100, br, .8, part=p); cv.rect(155, 4, 156, 100, br, .6, part=p)    # a brass line round the frame
    cut(cv, (cv.X >= 10) & (cv.X < 150) & (cv.Y >= 10) & (cv.Y < 94))
    for (x, y) in ((5, 5), (155, 5), (5, 99), (155, 99)): cv.ell(x, y, 2.6, 2.6, br, part=p)
    return cv
def slab():
    cv = Cv(72, 94); st = cv.m('#cfc8bc'); ik = cv.m('#1a161f'); p = cv.rect(0, 0, 72, 94, st, .66); cv.rect(0, 0, 72, 2, st, .95, part=p); cv.rect(0, 92, 72, 94, st, .35, part=p)
    for (x, y, r) in ((36, 46, 26), (28, 30, 16), (44, 62, 18), (30, 60, 14)): cv.ell(x, y, r, r * 1.1, ik, flat=.42, part=p)
    cv.relit((cv.mat == ik) & (np.abs(cv.X - cv.Y * .5 - 4) < 1.2) & (cv.Y < 52), .4); cv.relit((cv.mat == ik) & (((cv.X - 46) ** 2 + (cv.Y - 66) ** 2) < 9), .3)
    speck(cv, cv.mat == st, rgb('#b4ac9e'), 14, 2); return cv
def brayer(inked):
    """An ink roller: the roller upright, its fork, and the handle running down to the hand."""
    cv = Cv(40, 62); rl = cv.m('#17131c' if inked else '#8a8694'); fk = cv.m('#4a4654'); wd = cv.m(WOOD_L)
    p = cv.rect(1, 0, 10, 46, rl, .5); cv.rect(2, 0, 4, 46, rl, .82 if not inked else .7, part=p); cv.rect(8, 0, 10, 46, rl, .25, part=p)
    cv.rect(10, 2, 14, 4, fk, .6, part=p); cv.rect(10, 42, 14, 44, fk, .6, part=p); cv.rect(12, 2, 15, 44, fk, .55, part=p)
    cv.cap(15, 23, 36, 56, 2.8, 2.6, wd, part=p)
    return cv
def stack():
    cv = Cv(152, 96);
    for k in range(5):
        pp = cv.m(shade(rgb(PAPER), -1 if k < 4 else 0), out=rgb('#8a7a5a')); cv.rect(8 - k * 2, 8 - k * 2, 148 - k * 2, 92 - k * 2, pp, .55 + k * .06)
    return cv
def press_side(t=1):
    """The press from the side: a base, a bed, two posts, a head beam and the screw through it. 1 a timber proof press, 2 an iron hand press with brass finials, 3 green enamel lined in brass, 4 blue-black with a maker's plate and a hand wheel, 5 steel with a brass gauge."""
    frame = {1: WOOD, 2: '#605e6e', 3: '#357052', 4: '#33406a', 5: STEEL}[t]
    cv = Cv(96, 214); wd = cv.m(frame); ir = cv.m(IRON); st = cv.m('#8a8694'); br = cv.m(BRASS)
    b = cv.rect(2, 198, 94, 214, wd, .58); cv.rect(2, 198, 94, 200, wd, .9, part=b)
    for x in (10, 76):
        p = cv.rect(x, 12, x + 10, 198, wd, .6); cv.rect(x, 12, x + 2, 198, wd, .85, part=p); cv.rect(x + 8, 12, x + 10, 198, wd, .34, part=p)
        if t >= 3: cv.rect(x + 4, 20, x + 5, 192, br, .75, part=p)                                     # a brass line down each post
        if t == 2 or t == 5:
            for y in range(24, 196, 24): cv.px(x + 5, y, rgb('#8a8896' if t == 2 else BRASS))            # bolts
    h = cv.rect(4, 0, 92, 16, wd, .64); cv.rect(4, 0, 92, 2, wd, .92, part=h); cv.rect(4, 14, 92, 16, wd, .3, part=h)
    if t >= 2:
        for x in (8, 88): cv.ell(x, 3, 3.4, 3.4, br, part=h)                                           # finials on the head
    if t == 4: cv.rect(30, 5, 66, 11, br, .8, part=h); cv.rect(33, 7, 63, 8, cv.m('#7a6428'), .5, part=h)   # the maker's plate
    if t == 5: g = cv.ell(48, 8, 6, 6, br, part=h); cv.ell(48, 8, 4.2, 4.2, cv.m('#f3e7c9'), flat=.9, part=g); cv.px(48, 7, rgb('#b03a2e')); cv.px(49, 6, rgb('#b03a2e'))
    n = cv.rect(38, 14, 58, 22, ir, .6); cv.rect(38, 14, 58, 15, ir, .9, part=n)
    bd = cv.rect(16, 180, 80, 198, ir, .55); cv.rect(16, 180, 80, 182, ir, .9, part=bd); cv.rect(20, 176, 76, 180, st, .7, part=bd)
    if t >= 4:
        w = cv.ell(83, 150, 9, 9, br); cv.ell(83, 150, 6.4, 6.4, wd, flat=.5, part=w); cv.rect(82, 142, 84, 158, br, .7, part=w); cv.rect(75, 149, 91, 151, br, .7, part=w)   # a hand wheel on the post
    return cv
def screw():
    cv = Cv(8, 120); st = cv.m('#9a96a6'); cv.rect(1, 0, 7, 120, st, .6); cv.rect(1, 0, 3, 120, st, .88)
    cv.relit((cv.mat == st) & (((cv.Y + cv.X * .6) % 5) < 1.2), -.3); return cv
def platen():
    cv = Cv(64, 16); ir = cv.m(IRON); p = cv.rect(0, 2, 64, 14, ir, .6); cv.rect(0, 2, 64, 4, ir, .9, part=p); cv.rect(0, 12, 64, 14, ir, .28, part=p); cv.rect(26, 0, 38, 3, ir, .7, part=p)
    return cv
def knob(hot):
    cv = Cv(20, 20); r = cv.m('#e0483a' if hot else '#b84a3e'); p = cv.ell(10, 10, 8.4, 8.4, r); cv.ell(7, 7, 2.4, 1.8, r, flat=.99, part=p); return cv
models('bed', bed); put('slab', slab()); put('brayer_0', brayer(False)); put('brayer_1', brayer(True)); put('stack', stack()); models('press_side', press_side); put('screw', screw()); put('platen', platen()); put('knob_0', knob(False)); put('knob_1', knob(True))

# ---------------------------------------------------------------- the Cutting Table (from above)
def mat(t=2):
    """What you cut on. 1 a scored wooden board, 2 a green baize board ruled in squares, 3 an iron bed with a brass scale, 4 a black iron bed, riveted, scaled on two sides, 5 a steel bed with brass corner clamps and a fine grid."""
    edge = {1: '#8a6a40', 2: '#2c5a42', 3: CAST, 4: '#33313c', 5: STEEL}[t]; field = {1: '#b08a58', 2: '#3f7a5a', 3: '#3f7a5a', 4: '#2f6650', 5: '#3a3e48'}[t]; bw = 4 if t <= 2 else 7
    cv = Cv(312, 226); g = cv.m(field); ed = cv.m(edge); br = cv.m(BRASS); p = cv.rect(0, 0, 312, 226, ed, .5); cv.rect(bw, bw, 312 - bw, 226 - bw, g, .56, part=p)
    xi, yi = cv.X.astype(int), cv.Y.astype(int)
    if t == 1:
        cv.relit((cv.mat == g) & ((yi - 4) % 38 == 0), -.14)                                           # the boards it is made of, and old knife scores
        for (x0, y0, ln) in ((30, 22, 90), (140, 60, 120), (60, 150, 70), (200, 190, 80), (16, 100, 40)):
            for i in range(ln): cv.px(x0 + i, y0 + i // 9, rgb('#9a7648'))
    else:
        cv.relit((cv.mat == g) & (((xi - bw) % 16 == 0) | ((yi - bw) % 16 == 0)), .16 if t < 5 else .1)
        cv.relit((cv.mat == g) & (((xi - bw) % 80 == 0) | ((yi - bw) % 80 == 0)), .14)
        if t == 5: cv.relit((cv.mat == g) & (((xi - bw) % 4 == 0) | ((yi - bw) % 4 == 0)), .05)
    if t >= 3:
        cv.relit((cv.mat == ed) & (yi == 0), .3); cv.relit((cv.mat == ed) & (yi >= 224), -.25)
        for x in range(bw, 312 - bw, 4): cv.px(x, 3 if x % 16 else 2, rgb(BRASS)); cv.px(x, 4, rgb(BRASS))    # a brass scale along the top
        if t >= 4:
            for y in range(bw, 226 - bw, 4): cv.px(3 if y % 16 else 2, y, rgb(BRASS)); cv.px(4, y, rgb(BRASS))
        if t == 4:
            for x in range(10, 312, 24): cv.px(x, 222, rgb('#6a6876'))
            for y in range(10, 226, 24): cv.px(308, y, rgb('#6a6876'))
        if t == 5:
            for (x, y) in ((0, 0), (300, 0), (0, 214), (300, 214)): cv.rect(x, y, x + 12, y + 12, br, .8, part=p); cv.px(x + 6, y + 6, rgb('#7a6428'))
    return cv.render(outline=True, contact=False)
def knife(t=2):
    """A craft knife: the point where the hand points, the blade, a collar, the handle away down and to the right. Pine and iron at first; then oak and brass; ebony and brass; and at last knurled steel."""
    hc = {1: PINE, 2: WOOD_L, 3: EBONY, 4: EBONY, 5: '#9aa2b0'}[t]
    cv = Cv(40, 52); st = cv.m('#c8ccd6'); br = cv.m(IRON if t == 1 else BRASS); wd = cv.m(hc)
    p = cv.poly([(1, 1), (12, 9), (8, 15)], st, grad=(.95, .5)); cv.cap(11, 13, 16, 20, 2.6, 2.6, br, part=p); cv.cap(17, 22, 34, 46, 3.4, 3.0, wd, part=p)
    cv.relit((cv.part == p) & (cv.mat == wd) & (((cv.X * 2 + cv.Y) % (8 if t < 5 else 3)) < 1), -.18)
    if t >= 3: cv.cap(32, 43, 34, 46, 3.2, 3.0, br, part=p)                                            # a brass cap on the end
    return cv
models('mat', mat); models('knife', knife)

# ---------------------------------------------------------------- the Kitchen and the Alchemy Bench (from the side)
def jug(deg, band_only=False):
    """A stoneware jug, drawn upright and then turned about the foot it tips on. Its band is a picture of its own, in white, to be tinted with what is in the jug."""
    Z = 4; W_ = 124; cv = Cv(W_, W_); cl = cv.m('#d8cdb8'); bd = cv.m('#f2f2f2' if band_only else '#c2b49a'); px, py = 76, 76                 # the pivot: the jug's lower right foot
    b = cv.poly([(px - 40, py), (px - 43, py - 30), (px - 38, py - 46), (px - 3, py - 46), (px + 1, py - 30), (px, py)], cl, grad=(.82, .5))
    cv.relit((cv.part == b) & (cv.X < px - 34), .16); cv.relit((cv.part == b) & (cv.X > px - 8), -.18)
    cv.rect(px - 42, py - 31, px + 1, py - 21, bd, .7, part=b); cut(cv, (cv.part == b) & (cv.mat == bd) & ((cv.X < px - 43 + (py - 21 - cv.Y) * 0) | (cv.X > px + 1)))
    cv.poly([(px - 4, py - 46), (px + 6, py - 49), (px + 4, py - 43), (px - 2, py - 42)], cl, .62, part=b)        # the lip
    h = cv.cap(px - 42, py - 38, px - 54, py - 30, 2.6, 2.6, cl); cv.cap(px - 54, py - 30, px - 53, py - 16, 2.6, 2.6, cl, part=h); cv.cap(px - 53, py - 16, px - 42, py - 10, 2.6, 2.4, cl, part=h)
    if band_only: band = cv.mat == bd; cut(cv, ~band)
    im = cv.render(outline=not band_only)
    if deg:
        big = im.resize((W_ * Z, W_ * Z), Image.NEAREST).rotate(-deg, Image.NEAREST, center=(px * Z + Z / 2, py * Z + Z / 2))
        im = big.resize((W_, W_), Image.NEAREST)
    return im
def vessel():
    """A glass vessel from the front: the liquid is drawn behind this, so only the glass itself is here."""
    cv = Cv(104, 118); g = cv.m('#9fc0cc'); p = cv.rect(0, 6, 5, 114, g, .6); cv.rect(99, 6, 104, 114, g, .45); cv.rect(0, 110, 104, 118, g, .5); cv.rect(-2, 2, 9, 8, g, .8); cv.rect(95, 2, 106, 8, g, .7)
    cv.rect(1, 6, 2, 110, g, .98); a = np.array(cv.render())
    for y in range(14, 100):                                                                                         # the shine down the glass
        for x in (9, 10): a[y, x] = (255, 255, 255, 60)
        if 20 < y < 52: a[y, 92] = (255, 255, 255, 44); a[y, 93] = (255, 255, 255, 44)
    return Image.fromarray(a, 'RGBA')
def stand(t=1):
    """The stand the vessel sits under. Plain pine; sturdy oak, braced and shod with iron; a master's, in walnut with brass."""
    col = {1: WOOD, 2: '#74482a', 3: '#56301e'}[t]
    cv = Cv(90, 116); wd = cv.m(col); mt = cv.m(IRON if t == 2 else BRASS); p = cv.rect(0, 0, 90, 8, wd, .68); cv.rect(0, 0, 90, 2, wd, .92, part=p); cv.rect(0, 6, 90, 8, wd, .3, part=p)
    for x in (8, 72):
        q = cv.rect(x, 8, x + 9, 116, wd, .52); cv.rect(x, 8, x + 2, 116, wd, .8, part=q)
        if t >= 2: cv.rect(x - 1, 108, x + 10, 116, mt, .7, part=q); cv.rect(x - 1, 8, x + 10, 12, mt, .8, part=q)
    r = cv.rect(17, 70, 72, 76, wd, .5)
    if t == 3: cv.rect(0, 3, 90, 5, mt, .85, part=p); cv.rect(17, 72, 72, 74, mt, .75, part=r)
    return cv
JUG_N = 13
for k in range(JUG_N): put('jug_%d' % k, jug(k * 7.5)); put('jugband_%d' % k, jug(k * 7.5, True))
put('vessel', vessel()); models('stand', stand, 3)

# ---------------------------------------------------------------- the Pack Sealer (from above)
def pack(open_):
    """A foil wrapper, drawn in silver to be tinted: creases, a sheen, and at the top either a dark open mouth or a flat closed edge."""
    cv = Cv(128, 188); f = cv.m('#c9c9d6'); dk = cv.m('#55556a'); p = cv.rect(0, 0, 128, 188, f, .6)
    cv.relit((cv.part == p) & (np.abs(((cv.X + cv.Y * .42) % 34) - 8) < 4), .2); cv.relit((cv.part == p) & (cv.X < 4), .18); cv.relit((cv.part == p) & (cv.X > 123), -.22); cv.relit((cv.part == p) & (cv.Y > 180), -.16)
    lb = cv.rect(24, 50, 104, 136, dk, .5, part=p); cv.rect(26, 52, 102, 53, dk, .8, part=p); cv.rect(26, 133, 102, 134, dk, .3, part=p)   # the label: the shop's mark goes on it
    if open_: cv.rect(8, 10, 120, 42, dk, .3, part=p); cv.rect(8, 10, 120, 13, dk, .16, part=p); cv.rect(8, 39, 120, 42, f, .82, part=p)
    return cv
def crimper(hot, t=1):
    """The crimping iron. Plain iron on a pine handle; a sturdy one with a steel jaw; a master's, brass-headed on ebony."""
    head = {1: IRON, 2: '#8e96a4', 3: BRASS}[t]; hc = {1: WOOD_L, 2: WOOD, 3: EBONY}[t]
    cv = Cv(40, 58); ir = cv.m(head); wd = cv.m(hc); gl = cv.m('#ff9a3a' if hot else '#c8642a'); br = cv.m(BRASS)
    p = cv.rect(0, 0, 22, 14, ir, .62); cv.rect(0, 0, 22, 2, ir, .92, part=p); cv.rect(2, 11, 20, 14, gl, .9 if hot else .55, part=p); cv.cap(12, 12, 32, 50, 3.4, 3.0, wd, part=p)
    if t >= 2: cv.cap(13, 14, 16, 19, 3.6, 3.6, br if t == 2 else cv.m('#f0d070'), part=p)
    return cv
put('pack_0', pack(True)); put('pack_1', pack(False)); models('crimper_0', lambda t: crimper(False, t), 3); models('crimper_1', lambda t: crimper(True, t), 3)

# ---------------------------------------------------------------- pack them into one atlas
names = sorted(S, key=lambda n: (-S[n].height, n)); W = 1024; x = y = rh = 0; meta = {}
for n in names:
    im = S[n]
    if x + im.width + 1 > W: x = 0; y += rh + 1; rh = 0
    meta[n] = [x, y, im.width, im.height]; x += im.width + 1; rh = max(rh, im.height)
atlas = Image.new('RGBA', (W, y + rh), (0, 0, 0, 0))
for n in names: atlas.paste(S[n], tuple(meta[n][:2]))
atlas.save('../assets/ui/bench.png'); json.dump(meta, open('../data/bench.json', 'w'), separators=(',', ':'))
if __name__ == '__main__':
    sh = Image.new('RGB', (atlas.width * 2, atlas.height * 2), (70, 60, 74)); big = atlas.resize((atlas.width * 2, atlas.height * 2), Image.NEAREST); sh.paste(big, (0, 0), big); sh.save('/tmp/bench_sheet.png')
    print(len(S), 'sprites', atlas.size)
