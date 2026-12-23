# 1.10.0: your shop from the square at its true size. Inside it is twenty-two tiles across at its smallest; the old front was seven. These six are thirteen
# to nineteen tiles across and stand two or three floors high, with a ground floor tall enough to walk into (forty rows, left as plain wall: the game draws
# the glass and the open doorway over it, ShopFront.FacadeFront). With them the Guild and the Exchange as they stand either side when you look out from
# inside, at that same size. Cells front2_1..6, next_guild, next_exchange of the buildings atlas.   python3 art200_fronts.py
import sys
from art92_cityout_kit import *
from art92_cityout_atlas import install
from art92_cityout_shops import base, banner, emblem_card
GF = 40
SIZE = {'front2_1': (208, 150), 'front2_2': (224, 158), 'front2_3': (240, 172), 'front2_4': (256, 178), 'front2_5': (280, 190), 'front2_6': (304, 212), 'next_guild': (272, 236), 'next_exchange': (272, 196)}

def windows(sc, xs, y, w=9, h=13, **k):
    for x in xs: window(sc, x, y, w, h, **k)
def spread(a, b, n, w):
    """n openings of width w spaced evenly between a and b."""
    g = (b - a - n * w) / float(n); return [int(round(a + g / 2 + i * (w + g))) for i in range(n)]
def ground(sc, x0, x1, gy, fascia='wood_dark', wall='stone', st=3):
    gz = gy - GF + 1; sc.box(x0, gz, x1, gy + 1, wall, st); sc.box(x0 - 1, gz - 6, x1 + 1, gz, fascia, 2); sc.hline(x0 - 1, x1 + 1, gz - 6, fascia, 4); sc.hline(x0 - 1, x1 + 1, gz - 1, fascia, 1); sc.hline(x0 + 4, x1 - 4, gz - 4, 'gold', 3)
    for x in (x0, x1 - 5): sc.box(x, gz, x + 5, gy + 1, fascia, 2); sc.vline(x, gz, gy + 1, fascia, 3)
    return gz - 6
def dorm(sc, cx, y, ramp, rst, wall='ui_paper', kind='tiles', w=17, h=20): dormer(sc, cx, y, w, h, ramp, rst, wall, 3, kind=kind)
def beams(sc, x0, x1, y0, y1, step=18, seed=1):
    """Half timbering: posts, a rail, and here and there a brace."""
    r = random.Random(seed); sc.box(x0, y0, x1, y0 + 3, 'wood_dark', 2); sc.hline(x0, x1, y0, 'wood_dark', 3); sc.box(x0, y1 - 3, x1, y1, 'wood_dark', 2); sc.hline(x0, x1, y1 - 3, 'wood_dark', 3)
    n = max(2, int(round((x1 - x0) / float(step)))); xs = [int(round(x0 + (x1 - x0 - 3) * i / n)) for i in range(n + 1)]
    for x in xs: sc.box(x, y0, x + 3, y1, 'wood_dark', 2); sc.vline(x, y0, y1, 'wood_dark', 3)
    return xs

def timbered(w, h, lv):
    sc, gy = base(w, h, 200 + lv); x0, x1 = 6, w - 6; cx = w // 2; f1 = ground(sc, x0, x1, gy); top = f1 - 36
    wall_plaster(sc, x0 - 2, top, x1 + 2, f1, 'ui_paper', st=3); xs = beams(sc, x0 - 2, x1 + 2, top, f1, 20, lv)
    for i in range(len(xs) - 1):
        a, b = xs[i] + 3, xs[i + 1]; m = (a + b) // 2
        if i % 2 == 1 or abs(m - cx) < 30: continue
        window(sc, m - 5, top + 9, 10, 14, box=('petal_red', 'petal_yellow') if i % 4 == 0 else ('petal_violet', 'petal_white'))
    for i in (1, len(xs) - 3):
        a, b = xs[i] + 3, xs[i + 1]; sc.line(a, f1 - 4, b - 1, top + 4, 'wood_dark', 2); sc.line(a + 1, f1 - 4, b, top + 4, 'wood_dark', 2)
    roof_front(sc, x0 - 9, x1 + 9, top, 14, 'clay', 3, 'tiles', 'gable', seed=lv)
    for x in ((x0 + 34, x1 - 34) if lv == 1 else (x0 + 26, x0 + 58, x1 - 58, x1 - 26)): dorm(sc, x, top - 14, 'clay', 3)
    # the great gable over the door, its own window, a gilt card in its peak
    half = 34 if lv == 1 else 40; cross_gable(sc, cx, f1, half, 46 if lv == 1 else 50, 16, 'ui_paper', 3, 'clay', 3, 'tiles')
    sc.box(cx - half, top + 14, cx + half, top + 16, 'wood_dark', 2); sc.hline(cx - half, cx + half, top + 14, 'wood_dark', 3)
    for s in (-1, 1): sc.line(cx + s * half - s * 4, f1 - 3, cx + s * 14, top + 16, 'wood_dark', 2); sc.line(cx + s * half - s * 5, f1 - 3, cx + s * 13, top + 16, 'wood_dark', 2)
    windows(sc, (cx - 13, cx + 3), top + 21, 10, 13, box=('petal_red', 'petal_white')); emblem_card(sc, cx - 4, top - 2)
    chimney(sc, x0 + 14, 6, 11, 34); chimney(sc, x1 - 26, 8, 10, 32); sc.hline(x0 - 6, x1 + 6, 14, 'clay', 4)
    if lv == 2: oriel(sc, x0 + 18, top + 4, 30, 30, 'wood_dark', 'clay', 3); oriel(sc, x1 - 48, top + 4, 30, 30, 'wood_dark', 'clay', 3)
    for x in (cx - 24, cx + 23): lantern(sc, x, f1 + 8)
    return sc, gy

def brick(w, h, lv):
    sc, gy = base(w, h, 210 + lv); x0, x1 = 6, w - 6; cx = w // 2; f1 = ground(sc, x0, x1, gy, 'cloth_navy'); f2 = f1 - 34; top = f2 - 30
    wall_brick(sc, x0, top, x1, f1, 'clay', st=2, seed=5); quoins(sc, x0, top, f1); quoins(sc, x1 - 4, top, f1); cornice(sc, x0 - 2, x1 + 2, f2, 'stone', 4)
    n = 7; xs = spread(x0 + 8, x1 - 8, n, 10)
    for i, x in enumerate(xs):
        if i == n // 2: continue
        window(sc, x, f2 + 9, 10, 16, arch=True, box=('petal_red', 'petal_yellow') if i % 2 == 0 else None); window(sc, x, top + 10, 10, 13, arch=True)
    oriel(sc, cx - 19, top + 8, 38, 52, 'cloth_navy', 'slate', 3); emblem_card(sc, cx - 4, top - 6)
    roof_front(sc, x0 - 5, x1 + 5, top, 12, 'slate', 3, 'slate', 'hip', seed=7)
    for i, x in enumerate(xs[::2]): dorm(sc, x + 5, top - 8, 'slate', 3, 'cloth_white', 'slate', 16, 18)
    chimney(sc, x0 + 26, 4, 12, 26); chimney(sc, x1 - 38, 4, 12, 26)
    for x in (cx - 24, cx + 23): lantern(sc, x, f1 + 8)
    return sc, gy

def joined(w, h, lv):
    """The shop and the house next door made one: timber on the left, brick on the right, one long shop front under both."""
    sc, gy = base(w, h, 220); x0, x1 = 6, w - 6; mid = int(w * .52); f1 = ground(sc, x0, x1, gy, 'cloth_green'); tl = f1 - 40; tr = f1 - 62
    wall_brick(sc, mid, tr, x1, f1, 'clay', st=2, seed=9); quoins(sc, x1 - 4, tr, f1); cornice(sc, mid, x1 + 2, f1 - 31, 'stone', 4)
    for y, hh in ((f1 - 25, 15), (tr + 9, 14)): windows(sc, spread(mid + 8, x1 - 8, 5, 10), y, 10, hh, arch=True)
    roof_front(sc, mid - 3, x1 + 5, tr, 18, 'slate', 3, 'slate', 'hip', seed=3); [dorm(sc, x, tr - 8, 'slate', 3, 'cloth_white', 'slate', 16, 18) for x in (mid + 34, x1 - 30)]
    wall_plaster(sc, x0 - 2, tl, mid + 2, f1, 'ui_paper', st=3); xs = beams(sc, x0 - 2, mid + 2, tl, f1, 19, 3)
    for i in range(len(xs) - 1): m = (xs[i] + 3 + xs[i + 1]) // 2; i % 2 == 0 and window(sc, m - 5, tl + 10, 10, 15, box=('petal_red', 'petal_yellow'))
    roof_front(sc, x0 - 8, mid + 6, tl, 24, 'clay', 3, 'tiles', 'gable', seed=4); cross_gable(sc, x0 + 62, tl + 2, 30, 38, 28, 'ui_paper', 3, 'clay', 3, 'tiles'); round_window(sc, x0 + 62, tl - 12, 7); [dorm(sc, x, tl - 12, 'clay', 3) for x in (x0 + 18, mid - 16)]
    chimney(sc, mid - 9, 8, 13, 60); chimney(sc, x1 - 30, 6, 11, 30); flag(sc, x0 + 62, 8, 'cloth_red', 20)
    for x in (w // 2 - 24, w // 2 + 23): lantern(sc, x, f1 + 8)
    return sc, gy

def works(w, h, lv):
    """A card works: a long brick front, tall windows, a clock over the door, a saw-tooth roof and two stacks."""
    sc, gy = base(w, h, 230); x0, x1 = 6, w - 6; cx = w // 2; f1 = ground(sc, x0, x1, gy, 'cloth_navy'); f2 = f1 - 38; top = f2 - 32
    n = 6; tw = (x1 - x0) / float(n)
    for i in range(n):                                                     # the roof lights, one behind another
        a = int(x0 + i * tw); b = int(x0 + (i + 1) * tw); p = sc.poly([(a, top), (a, top - 30), (b, top)]); sc.fill(p, 'slate', 3); sc.shade(p & (sc.yy > top - 8), -1); sc.box(a, top - 30, a + 5, top, 'water', 4); sc.vline(a, top - 30, top, 'slate', 1); [sc.hline(a, a + 5, y, 'slate', 1) for y in range(top - 24, top, 7)]; sc.line(a, top - 31, b, top - 1, 'slate', 5)
    wall_brick(sc, x0, top, x1, f1, 'clay', st=2, seed=15); quoins(sc, x0, top, f1); quoins(sc, x1 - 4, top, f1); cornice(sc, x0 - 2, x1 + 2, f2, 'stone', 4); cornice(sc, x0 - 3, x1 + 3, top, 'stone', 5)
    for x in spread(x0 + 6, x1 - 6, 11, 11):
        if abs(x + 5 - cx) < 24: continue
        window(sc, x, f2 + 9, 11, 21, arch=True); window(sc, x, top + 9, 11, 16, arch=True)
    sc.box(cx - 24, top - 26, cx + 24, f1, 'clay', 3); quoins(sc, cx - 24, top - 26, f1); quoins(sc, cx + 20, top - 26, f1); cornice(sc, cx - 27, cx + 27, top - 26, 'stone', 5); gable(sc, cx, top - 28, 24, 16, 'stone', 4, 'slate', 3); clock(sc, cx, top - 8, 11); windows(sc, (cx - 15, cx + 4), f2 + 8, 12, 22, arch=True, frame='gold'); windows(sc, (cx - 15, cx + 4), top + 12, 12, 15, arch=True); emblem_card(sc, cx - 4, top - 39)
    for x in (x0 + 24, x1 - 40): chimney(sc, x, 6, 16, top - 14)
    for x in (cx - 28, cx + 27): lantern(sc, x, f1 + 8)
    return sc, gy

def emporium(w, h, lv):
    sc, gy = base(w, h, 240); x0, x1 = 6, w - 6; cx = w // 2; f1 = ground(sc, x0, x1, gy, 'cloth_navy', 'marble', 4); f2 = f1 - 38; top = f2 - 34
    wall_stone(sc, x0, top, x1, f1, 'sandstone', st=4, seed=8, course=7, block=(12, 18)); cornice(sc, x0 - 2, x1 + 2, f2, 'marble', 5)
    for x in spread(x0 + 40, x1 - 40, 10, 11):
        if abs(x + 5 - cx) < 28: continue
        window(sc, x, f2 + 9, 11, 21, arch=True, box=('petal_red', 'petal_white')); window(sc, x, top + 9, 11, 17, arch=True)
    mansard(sc, x0 - 1, x1 + 1, top, 30, 'cloth_navy', 3, 'slate', seed=5, windows=8); cornice(sc, x0 - 3, x1 + 3, top, 'marble', 5)
    for s in (-1, 1):                                                      # a pavilion at each end, a flag over it
        a = x0 - 2 if s < 0 else x1 - 38; b = a + 40; sc.box(a, top - 20, b, f1, 'sandstone', 5); quoins(sc, a, top - 20, f1, 'marble', 5); quoins(sc, b - 4, top - 20, f1, 'marble', 5); [windows(sc, (a + 9, a + 21), y, 10, hh, arch=True) for y, hh in ((f2 + 9, 21), (top + 9, 17))]; round_window(sc, (a + b) // 2, top - 9, 6); cornice(sc, a - 2, b + 2, top - 20, 'marble', 5); cornice(sc, a - 1, b + 1, f2, 'marble', 5); mansard(sc, a, b, top - 20, 28, 'cloth_navy', 3, 'slate', seed=6 + s, windows=1); flag(sc, (a + b) // 2, top - 64, 'cloth_red', 18)
    a, b = cx - 28, cx + 28; sc.box(a, top - 30, b, f1, 'marble', 5); quoins(sc, a, top - 30, f1, 'marble', 4); quoins(sc, b - 4, top - 30, f1, 'marble', 4); clock(sc, cx, top - 10, 13); windows(sc, (cx - 17, cx + 5), f2 + 9, 12, 21, arch=True, frame='gold'); windows(sc, (cx - 17, cx + 5), top + 12, 12, 15, arch=True, frame='gold'); cornice(sc, a - 3, b + 3, top - 30, 'gold', 4); cornice(sc, a - 2, b + 2, f2, 'marble', 5)
    dome = sc.ell(cx, top - 32, 26, 28) & (sc.yy <= top - 32); cover(sc, dome, 'cloth_teal', 3, 'slate', seed=9, marks=False); sc.shade(dome & (sc.xx >= cx + 9), -1); sc.shade(dome & (sc.xx < cx - 10) & (sc.yy < top - 42), 1); [sc.line(cx + k, top - 33, cx + k // 3, top - 58, 'gold', 3) for k in (-16, 0, 16)]
    sc.box(cx - 5, top - 68, cx + 6, top - 58, 'marble', 5); sc.box(cx - 3, top - 66, cx + 4, top - 60, 'light_warm', 2); sc.vline(cx, top - 76, top - 68, 'gold', 5)
    for x in (cx - 32, cx + 31, x0 + 44, x1 - 45): lantern(sc, x, f1 + 8)
    return sc, gy

def guild(w, h):
    """The Adventurers' Guild, standing next door: a stone hall under slate, its bell tower, its banners and its great doors."""
    sc, gy = base(w, h, 250); x0, x1 = 6, w - 6; cx = w // 2; top = gy - 92; f = gy - 46
    wall_stone(sc, x0, top, x1, gy + 1, 'stone', st=3, course=8, block=(13, 20), seed=4); plinth(sc, x0, x1, gy, 7, 'stone', 3); quoins(sc, x0, top, gy); quoins(sc, x1 - 5, top, gy); cornice(sc, x0 - 2, x1 + 2, f, 'stone', 5)
    for x in spread(x0 + 8, x1 - 8, 9, 13):
        if abs(x + 6 - cx) < 32: continue
        window(sc, x, f + 10, 13, 24, arch=True); window(sc, x, top + 12, 13, 24, arch=True)
    roof_front(sc, x0 - 7, x1 + 7, top, top - 56, 'slate', 3, 'slate', 'hip', seed=6); [dorm(sc, x, top - 14, 'slate', 3, 'stone', 'slate', 20, 24) for x in (x0 + 38, x0 + 80, x1 - 80, x1 - 38)]
    a, b = cx - 26, cx + 26; wall_stone(sc, a, top - 70, b, gy + 1, 'stone', st=4, course=8, block=(12, 18), seed=9); quoins(sc, a, top - 70, gy); quoins(sc, b - 5, top - 70, gy); cornice(sc, a - 3, b + 3, top - 70, 'stone', 5); cornice(sc, a - 2, b + 2, top - 26, 'stone', 5)
    sc.box(cx - 11, top - 62, cx + 11, top - 32, 'ink', 2); sc.fill(sc.ell(cx, top - 62, 11, 7) & (sc.yy <= top - 62), 'ink', 2); sc.fill(sc.ell(cx, top - 44, 8, 9) & (sc.yy <= top - 42), 'gold', 3); sc.box(cx - 9, top - 42, cx + 9, top - 39, 'gold', 4); sc.box(cx - 1, top - 39, cx + 2, top - 36, 'gold', 2)
    roof_front(sc, a - 6, b + 6, top - 70, 12, 'slate', 3, 'slate', 'hip', inset=27, seed=2); sc.vline(cx, 2, 14, 'gold', 4); sc.box(cx - 2, 0, cx + 3, 4, 'gold', 5)
    windows(sc, (cx - 16, cx + 4), top + 2, 12, 26, arch=True)
    door(sc, cx - 17, gy - 38, 34, 36, 'wood', 3, 'wood_dark', 2, arch=False, planks=True); sc.vline(cx, gy - 38, gy - 2, 'wood_dark', 1); [sc.box(cx + s * 8 - 1, gy - 22, cx + s * 8 + 1, gy - 18, 'brass', 4) for s in (-1, 1)]; [sc.hline(cx - 17, cx + 17, y, 'iron', 2) for y in (gy - 32, gy - 10)]
    for s in (-1, 1): banner(sc, cx + s * 40 - 7, f - 34, 56, 'cloth_red'); lantern(sc, cx + s * 25, gy - 30)
    return sc, gy

def exchange(w, h):
    """The Collectors' Exchange, on the other side: white stone, a portico of six columns, a copper roof gone green."""
    sc, gy = base(w, h, 260); x0, x1 = 6, w - 6; cx = w // 2; top = gy - 78
    wall_stone(sc, x0, top, x1, gy + 1, 'marble', st=4, course=9, block=(16, 24), seed=5); plinth(sc, x0, x1, gy, 8, 'marble', 3); cornice(sc, x0 - 3, x1 + 3, top, 'marble', 5); [sc.box(x, top, x + 6, gy - 7, 'marble', 5) for x in (x0, x1 - 6, x0 + 62, x1 - 68)]
    for x in spread(x0 + 8, x0 + 62, 2, 16) + spread(x1 - 62, x1 - 8, 2, 16): window(sc, x, top + 22, 16, 38, arch=True, frame='marble', fst=2)
    roof_front(sc, x0 - 6, x1 + 6, top - 3, top - 52, 'cloth_teal', 3, 'slate', 'hip', seed=6); [dorm(sc, x, top - 14, 'cloth_teal', 3, 'marble', 'slate', 20, 22) for x in (x0 + 34, x1 - 34)]
    a, b = cx - 58, cx + 58; sc.box(a, top + 2, b, gy - 6, 'marble', 2); sc.box(a - 4, top - 8, b + 4, top + 5, 'marble', 5); sc.hline(a - 4, b + 4, top + 4, 'marble', 3); tri = sc.poly([(a - 6, top - 8), (cx, top - 44), (b + 6, top - 8)]); sc.fill(tri, 'marble', 5); sc.fill(sc.poly([(a + 10, top - 11), (cx, top - 37), (b - 10, top - 11)]), 'marble', 3); sc.box(cx - 7, top - 28, cx + 7, top - 12, 'cloth_blue', 2); sc.box(cx - 4, top - 25, cx + 4, top - 15, 'gold', 4)
    sc.box(cx - 15, gy - 48, cx + 15, gy - 6, 'gold', 3); sc.box(cx - 13, gy - 46, cx + 13, gy - 6, 'cloth_green', 2); sc.vline(cx, gy - 46, gy - 6, 'cloth_green', 1); [sc.box(cx + s * 7 - 4, y, cx + s * 7 + 4, y + 13, 'cloth_green', 3) for s in (-1, 1) for y in (gy - 43, gy - 25)]; [sc.box(cx + s * 3 - 1, gy - 28, cx + s * 3 + 1, gy - 25, 'gold', 4) for s in (-1, 1)]
    for x in (a, a + 21, a + 40, b - 48, b - 29, b - 8): sc.box(x, top + 5, x + 9, gy - 6, 'marble', 5); sc.box(x + 6, top + 5, x + 9, gy - 6, 'marble', 3); sc.vline(x + 3, top + 7, gy - 8, 'marble', 4); sc.box(x - 2, top + 5, x + 11, top + 9, 'marble', 5); sc.box(x - 2, gy - 10, x + 11, gy - 6, 'marble', 4)
    for k in range(3): sc.box(a - 6 - k * 3, gy - 6 + k * 2, b + 6 + k * 3, gy - 4 + k * 2, 'marble', 5 - k)
    flag(sc, cx, top - 65, 'cloth_teal', 22); return sc, gy

def build(cell, w, h):
    sc, gy = {'front2_1': lambda: timbered(w, h, 1), 'front2_2': lambda: timbered(w, h, 2), 'front2_3': lambda: brick(w, h, 3), 'front2_4': lambda: joined(w, h, 4), 'front2_5': lambda: works(w, h, 5), 'front2_6': lambda: emporium(w, h, 6), 'next_guild': lambda: guild(w, h), 'next_exchange': lambda: exchange(w, h)}[cell]()
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 4, 2.2)); return img, lit, {'glass': boxes}

if __name__ == '__main__':
    if 'view' in sys.argv:
        o = Image.new('RGBA', (1180, 900), (110, 140, 90, 255)); x = 6; y = 230
        for n, (w, h) in SIZE.items():
            im = build(n, w, h)[0]
            if x + w > 1174: x = 6; y += 224
            o.alpha_composite(im, (x, y - h)); x += w + 10
        o.convert('RGB').save('/tmp/big.png')
    else: install(list(SIZE), build, sheet_name='fronts200', new={k: (w, h, 6, 3) for k, (w, h) in SIZE.items()})
