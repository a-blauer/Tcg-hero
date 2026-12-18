# 0.92.0 (uiart): the title screen. The owner asked for a title that reads as cute and cozy, with printing and combat mixed in:
# a card shop at the edge of town at golden hour, its windows lit, a hand press out front with fresh cards drying on a line, the meadow
# running off to the wilds, an oak, flowers. The hero, the fox, a slime, the blimp and the chimney smoke move on top of it (title.gd).
# The scene is drawn at the game's own pixel scale (one art pixel per pixel at 640 x 360) in the palette, from the pilot's redrawn
# sprites (oak, blossom tree, bushes, flowers, grass, rock, the meadow ground) and pieces drawn here (sky, hills, the shop, the press).
# Writes assets/ui/title_bg.png, assets/ui/logo.png, assets/ui/title_blimp.png and assets/ui/flight_blimp.png.
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from art92_uiart_common import *

W, H = 640, 360
C = lambda r, s: PAL.col(r, s)


class Pic:
    def __init__(s, w, h): s.a = np.zeros((h, w, 4), np.uint8); s.w, s.h = w, h
    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x, :3] = c[:3]; s.a[y, x, 3] = 255
    def rect(s, x0, y0, x1, y1, c):
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(s.w, x1), min(s.h, y1)
        if x1 > x0 and y1 > y0: s.a[y0:y1, x0:x1, :3] = c[:3]; s.a[y0:y1, x0:x1, 3] = 255
    def mask(s, m, c): s.a[m, :3] = c[:3]; s.a[m, 3] = 255
    def poly(s, pts, c): s.mask(poly_mask(s.w, s.h, pts), c)
    def ell(s, cx, cy, rx, ry, c): s.mask(ellipse_mask(s.w, s.h, cx, cy, rx, ry), c)
    def paste(s, im, x, y):
        t = Image.fromarray(s.a, 'RGBA'); t.alpha_composite(im, (int(x), int(y))); s.a = np.array(t)
    def shade(s, m, c, alpha):
        """A soft shadow laid over what is there: the shadow colour at one alpha, blended (an illustration's cast shadow)."""
        sel = m & (s.a[..., 3] > 0)
        for i in range(3): s.a[sel, i] = (s.a[sel, i] * (1 - alpha) + c[i] * alpha).astype(np.uint8)
    def img(s): return Image.fromarray(s.a, 'RGBA')


def props():
    atlas = Image.open(P('assets/world/props.png')).convert('RGBA'); d = json.load(open(P('data/props.json')))
    def get(k): m = d[k]; return atlas.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
    return get


def sky(p):
    bands = [(0, C('cloth_navy', 2)), (34, C('cloth_navy', 3)), (70, C('cloth_purple', 3)), (104, C('cloth_purple', 4)), (134, C('cloth_pink', 3)),
             (160, C('cloth_pink', 4)), (182, C('cloth_orange', 4)), (202, C('gold', 5)), (218, C('wheat', 5))]
    for i, (y0, c) in enumerate(bands):
        y1 = bands[i + 1][0] if i + 1 < len(bands) else 250
        p.rect(0, y0, W, y1, c)
        if i > 0:                                                    # a stepped edge between bands, not a straight cut: long low waves
            prev = bands[i - 1][1]
            for x in range(W):
                if int(2.4 * math.sin(x / 37.0 + i * 1.7) + 1.4 * math.sin(x / 13.0 + i)) > 1: p.px(x, y0, prev)
    for (cx, cy) in [(64, 40), (118, 18), (300, 26), (566, 22), (610, 52), (410, 12), (20, 88), (520, 70)]:      # the first stars, high up
        p.px(cx, cy, C('light_cool', 2)); p.px(cx + 1, cy, C('light_cool', 1))
    p.ell(176, 206, 40, 40, C('cloth_orange', 4)); p.ell(176, 206, 32, 32, C('wheat', 5)); p.ell(176, 206, 25, 25, C('gold', 5)); p.ell(176, 206, 20, 20, C('petal_white', 4))      # the sun, low, in two rings of glow
    def cloud(x, y, lobes, lit, mid, dark):
        for (dx, dy, rx, ry) in lobes: p.ell(x + dx, y + dy, rx, ry, dark)
        for (dx, dy, rx, ry) in lobes: p.ell(x + dx - 1, y + dy - 2, rx - 1, ry - 1, mid)
        for (dx, dy, rx, ry) in lobes: p.ell(x + dx - 2, y + dy - 3, rx - 3, ry - 2.5, lit)
        p.rect(int(x - 30), int(y + 3), int(x + 32), int(y + 6), dark)
    cloud(70, 128, [(-18, 0, 14, 7), (0, -4, 16, 9), (18, 0, 13, 7)], C('cloth_pink', 4), C('cloth_pink', 3), C('cloth_purple', 3))
    cloud(560, 104, [(-22, 2, 14, 6), (-4, -3, 17, 9), (16, 1, 14, 7), (30, 3, 9, 5)], C('wheat', 5), C('cloth_pink', 4), C('cloth_purple', 4))
    cloud(470, 40, [(-12, 0, 11, 5), (4, -3, 12, 7), (18, 0, 9, 5)], C('cloth_pink', 4), C('cloth_purple', 4), C('cloth_purple', 3))


def hills(p):
    def ridge(base, amp, f1, f2, ph, col, rim):
        top = []
        for x in range(W):
            y = int(base - amp * (0.6 * math.sin(x / f1 + ph) + 0.4 * math.sin(x / f2 + ph * 2.1)))
            top.append(y); p.rect(x, y, x + 1, 300, col)
        for x in range(W):
            if top[x] < 300 and rim is not None and x > 0 and x + 1 < W and top[x] < top[x + 1] or (rim is not None and 0 < x < W - 1 and top[x] < top[x - 1]): p.px(x, top[x], rim)      # a lit lip only where the ridge climbs or falls
        return top
    ridge(226, 10, 70, 31, 0.4, C('cloth_purple', 2), C('cloth_purple', 4))
    # a castle on the far hill: the city's towers, small and blue, with a few windows lit
    ink = C('cloth_navy', 2); lit = C('light_warm', 1)
    for (x0, w, h, roof) in [(18, 10, 26, True), (30, 16, 18, False), (48, 8, 32, True), (58, 18, 16, False), (78, 9, 22, True)]:
        p.rect(x0, 218 - h, x0 + w, 228, ink)
        if roof: p.poly([(x0 - 1, 218 - h), (x0 + w / 2.0, 218 - h - 8), (x0 + w + 1, 218 - h)], ink)
    for (x, y) in [(22, 202), (52, 196), (51, 208), (35, 210), (64, 212), (82, 206)]: p.px(x, y, lit); p.px(x, y + 1, lit)
    ridge(240, 8, 55, 23, 1.9, C('grass_forest', 4), C('grass_forest', 7))
    ridge(254, 7, 90, 40, 3.1, C('grass_meadow', 4), None)


def ground(p):
    tile = Image.open(P('assets/world/ground.png')).convert('RGBA'); g = json.load(open(P('data/ground.json')))
    i = g['order'].index('meadow'); mt = tile.crop((i * 128, 0, i * 128 + 128, 128))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for x in range(0, W, 128):
        for y in range(0, H, 128): lay.alpha_composite(mt, (x, y))
    a = np.array(lay); top = 262
    for x in range(W):                                               # the meadow's near edge: a gentle wave, lit along its lip
        e = int(3 * math.sin(x / 47.0) + 2 * math.sin(x / 17.0 + 1.0))
        p.a[top + e:H, x] = a[top + e:H, x]
        p.px(x, top + e, C('grass_meadow', 5))
    # the path from the shop door, running down and off to the wilds at the bottom left
    pts = [(600, 300), (560, 312), (500, 322), (430, 330), (360, 342), (300, 356), (276, 362)]
    path = np.zeros((H, W), bool)
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]; n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for t in range(n + 1):
            x = x0 + (x1 - x0) * t / n; y = y0 + (y1 - y0) * t / n; wdt = 10 + (y - 300) * 0.18
            path |= ellipse_mask(W, H, x, y, wdt, 5 + (y - 300) * 0.05)
    p.mask(path, C('dirt', 5))
    edge = path & ~shrink(path, 1)
    p.mask(edge & (np.roll(path, -1, 0) == False), C('dirt', 3))
    inner = shrink(path, 3)
    for (x, y) in [(520, 318), (470, 326), (405, 336), (342, 348), (560, 309)]:
        if 0 <= y < H and inner[y, x]: p.rect(x, y, x + 3, y + 1, C('dirt', 4)); p.px(x + 4, y + 1, C('dirt', 4))
    p.mask(path & ~shrink(path, 1) & np.roll(~path, 1, 0), C('grass_meadow', 3))


def shop(p):
    """The card shop: a timber-framed front with a gable, blue slate roof, a chimney, a shop window full of cards under a striped awning, the
    door open on a warm room, a round window lit upstairs, a hanging sign with a card on it, a lantern."""
    x0, x1, gy = 452, 628, 300
    wood = [C('wood_dark', k) for k in range(5)]; plaster = [C('ui_paper', 1), C('ui_paper', 2), C('ui_paper', 3)]
    stone = [C('stone_warm', k) for k in range(6)]
    # roof: a broad gable, slate in scalloped rows, lit on the left slope
    apex = ((x0 + x1) // 2, 156); eave_l = (x0 - 12, 216); eave_r = (x1 + 12, 216)
    roof = poly_mask(W, H, [eave_l, apex, eave_r])
    for y in range(120, 216):
        for x in range(x0 - 12, x1 + 12):
            if not roof[y, x]: continue
            left = x < apex[0]; row = (y - 156) // 5; off = 3 if row % 2 else 0; edge = (x + off) % 7 == 0 or (y - 156) % 5 == 4
            base = C('cloth_blue', 3) if left else C('cloth_blue', 2)
            p.px(x, y, (C('cloth_blue', 2) if left else C('cloth_blue', 1)) if edge else base)
    for k in range(-1, 2):                                            # the barge boards along both slopes
        for t in range(0, 100):
            for (ax, ay, bx, by, col) in [(eave_l[0], eave_l[1], apex[0], apex[1], wood[3]), (apex[0], apex[1], eave_r[0], eave_r[1], wood[1])]:
                x = int(ax + (bx - ax) * t / 99); y = int(ay + (by - ay) * t / 99) + k
                p.px(x, y, wood[0] if k == 1 else col)
    p.rect(eave_l[0], 213, eave_r[0] + 1, 216, wood[1]); p.rect(eave_l[0], 213, eave_r[0] + 1, 214, wood[3])
    # chimney (brick), smoke is drawn moving by title.gd
    p.rect(588, 156, 600, 190, C('clay', 2)); p.rect(588, 156, 591, 190, C('clay', 3)); p.rect(586, 152, 602, 157, C('clay', 1)); p.rect(586, 152, 602, 153, C('clay', 4))
    for y in range(159, 190, 4): p.rect(588, y, 600, y + 1, C('clay', 1))
    # walls: plaster between dark beams, a stone footing
    p.rect(x0, 214, x1, gy, plaster[1]); p.rect(x0, 214, x0 + 3, gy, plaster[2])
    for bx in (x0, x0 + 58, x0 + 116, x1 - 4):
        p.rect(bx, 214, bx + 4, gy - 10, wood[1]); p.rect(bx, 214, bx + 1, gy - 10, wood[3])
    p.rect(x0, 214, x1, 218, wood[1]); p.rect(x0, 214, x1, 215, wood[3]); p.rect(x0, 252, x1, 255, wood[1]); p.rect(x0, 252, x1, 253, wood[3])
    for (ax, ay, bx, by) in [(x0 + 4, 255, x0 + 58, 218), (x0 + 120, 218, x1 - 4, 255)]:            # cross braces upstairs
        n = abs(bx - ax)
        for t in range(n):
            x = ax + (bx - ax) * t // n; y = ay + (by - ay) * t // n; p.rect(x, y, x + 3, y + 2, wood[1]); p.px(x, y, wood[2])
    p.rect(x0 - 2, gy - 10, x1 + 2, gy, stone[3]); p.rect(x0 - 2, gy - 10, x1 + 2, gy - 9, stone[5])
    for bx in range(x0, x1, 12): p.rect(bx, gy - 9, bx + 1, gy, stone[1]); p.rect(bx + 6, gy - 5, bx + 7, gy, stone[1])
    p.rect(x0 - 2, gy - 5, x1 + 2, gy - 4, stone[2])
    # upstairs: a round window, lit
    cx, cy = (x0 + x1) // 2, 236
    p.ell(cx, cy, 12, 12, wood[0]); p.ell(cx, cy, 10, 10, C('light_warm', 1)); p.ell(cx - 2, cy - 2, 6, 6, C('light_warm', 2))
    p.rect(cx - 1, cy - 10, cx + 1, cy + 10, wood[1]); p.rect(cx - 10, cy - 1, cx + 10, cy + 1, wood[1])
    # the shop window, full of cards, under an awning
    wx0, wx1, wy0, wy1 = x0 + 8, x0 + 98, 262, 288
    p.rect(wx0 - 2, wy0 - 2, wx1 + 2, wy1 + 2, wood[0]); p.rect(wx0, wy0, wx1, wy1, C('light_warm', 0)); p.rect(wx0, wy0, wx1, wy0 + 6, C('light_warm', 1))
    cards = [C('cloth_red', 2), C('cloth_blue', 2), C('cloth_green', 2), C('gold', 3), C('cloth_purple', 2), C('water_teal', 4), C('cloth_orange', 3)]
    for i in range(12):
        cx2 = wx0 + 4 + i * 7; cy2 = wy0 + 8 + (i % 3) * 2
        p.rect(cx2, cy2, cx2 + 6, cy2 + 9, C('ui_paper', 4)); p.rect(cx2 + 1, cy2 + 1, cx2 + 5, cy2 + 5, cards[i % len(cards)]); p.rect(cx2 + 1, cy2 + 6, cx2 + 5, cy2 + 7, C('ui_paper', 1))
    p.rect(wx0, wy1 - 6, wx1, wy1, wood[2]); p.rect(wx0, wy1 - 6, wx1, wy1 - 5, wood[4])
    for mx in (wx0 + 30, wx0 + 60): p.rect(mx, wy0, mx + 2, wy1, wood[1])
    for i in range(14):                                               # the awning, striped, with a scalloped edge
        col = C('cloth_red', 2) if i % 2 == 0 else C('cloth_white', 3); colb = C('cloth_red', 1) if i % 2 == 0 else C('cloth_white', 1)
        ax = wx0 - 6 + i * 8
        p.poly([(ax, 254), (ax + 8, 254), (ax + 9, 262), (ax + 1, 262)], col); p.rect(ax + 1, 262, ax + 9, 264, colb)
        p.ell(ax + 5, 264, 4, 2, colb)
    p.rect(wx0 - 7, 252, wx1 + 13, 255, wood[1])
    # the door, open, warm light inside
    dx0, dx1 = x1 - 46, x1 - 22
    p.rect(dx0 - 3, 256, dx1 + 3, gy - 2, wood[0]); p.rect(dx0, 259, dx1, gy - 2, C('light_warm', 0)); p.rect(dx0 + 2, 262, dx1 - 2, gy - 4, C('light_warm', 1))
    p.rect(dx0, 259, dx0 + 6, gy - 2, wood[2]); p.rect(dx0, 259, dx0 + 1, gy - 2, wood[3])
    p.rect(dx0 - 3, 255, dx1 + 3, 258, wood[1])
    # the hanging sign: a card on a board, on an iron bracket
    p.rect(x0 - 26, 224, x0 + 2, 226, C('iron', 1)); p.rect(x0 - 24, 226, x0 - 23, 230, C('iron', 1)); p.rect(x0 - 6, 226, x0 - 5, 230, C('iron', 1))
    p.rect(x0 - 28, 230, x0 - 1, 250, wood[0]); p.rect(x0 - 27, 231, x0 - 2, 249, wood[2]); p.rect(x0 - 27, 231, x0 - 2, 232, wood[4])
    p.rect(x0 - 20, 234, x0 - 9, 247, C('ui_paper', 4)); p.rect(x0 - 19, 235, x0 - 10, 242, C('cloth_blue', 2)); p.rect(x0 - 17, 237, x0 - 12, 240, C('gold', 4)); p.rect(x0 - 19, 243, x0 - 10, 245, C('ui_paper', 1))
    # the lantern by the door
    p.rect(x1 - 15, 262, x1 - 9, 272, C('iron', 1)); p.rect(x1 - 14, 263, x1 - 10, 271, C('light_warm', 2)); p.rect(x1 - 13, 264, x1 - 11, 266, C('petal_white', 4)); p.rect(x1 - 16, 260, x1 - 8, 262, C('iron', 2))
    # flower boxes under the shop window
    p.rect(wx0, wy1 + 2, wx1, wy1 + 6, wood[1]); p.rect(wx0, wy1 + 2, wx1, wy1 + 3, wood[3])
    for i in range(0, 90, 5):
        p.px(wx0 + i + 2, wy1, C('leaf', 3)); p.px(wx0 + i + 1, wy1 + 1, C('leaf', 2)); p.px(wx0 + i + 3, wy1 + 1, C('leaf', 2))
        p.px(wx0 + i + 2, wy1 - 1, [C('petal_red', 3), C('petal_yellow', 2), C('petal_white', 2), C('petal_violet', 3)][i // 5 % 4])


def press(p):
    """A wooden hand press beside the shop, with a sheet on its bed and a lever, and a line of fresh cards drying."""
    x, gy = 400, 304; wd = [C('wood', k) for k in range(6)]; ir = [C('iron', k) for k in range(6)]
    p.ell(x + 22, gy + 1, 26, 4, C('grass_meadow', 1))                   # its patch of trodden ground
    for (px_, w) in [(x + 2, 5), (x + 36, 5)]:                            # the two cheeks
        p.rect(px_, gy - 46, px_ + w, gy, wd[1]); p.rect(px_, gy - 46, px_ + 1, gy, wd[3]); p.rect(px_ + w - 1, gy - 46, px_ + w, gy, wd[0])
    p.rect(x - 1, gy - 50, x + 44, gy - 44, wd[2]); p.rect(x - 1, gy - 50, x + 44, gy - 49, wd[4])    # the head
    p.rect(x + 19, gy - 44, x + 24, gy - 30, ir[3]); p.rect(x + 19, gy - 44, x + 20, gy - 30, ir[5])     # the screw
    for k in range(18):                                                   # the bar, swung out to the right
        p.rect(x + 22 + k, gy - 38 - k // 3, x + 23 + k, gy - 36 - k // 3, ir[2])
    p.ell(x + 41, gy - 44, 2, 2, wd[2])
    p.rect(x + 9, gy - 30, x + 35, gy - 26, wd[2]); p.rect(x + 9, gy - 30, x + 35, gy - 29, wd[4])        # the platen
    p.rect(x - 4, gy - 20, x + 48, gy - 15, wd[1]); p.rect(x - 4, gy - 20, x + 48, gy - 19, wd[3])        # the bed
    p.rect(x + 12, gy - 23, x + 30, gy - 20, C('ui_paper', 4)); p.rect(x + 14, gy - 23, x + 28, gy - 22, C('cloth_blue', 2))
    p.rect(x + 6, gy - 15, x + 9, gy, wd[1]); p.rect(x + 35, gy - 15, x + 38, gy, wd[1])
    for i, col in enumerate([C('cloth_red', 2), C('cloth_teal', 2), C('gold', 3)]):                      # a stack of printed cards on the ground
        p.rect(x - 14, gy - 4 - i * 2, x - 2, gy - 2 - i * 2, C('ui_paper', 4 - (i % 2))); p.rect(x - 12, gy - 4 - i * 2, x - 4, gy - 3 - i * 2, col)
    p.rect(x - 14, gy - 2, x - 2, gy, C('ui_paper', 1))
    # the line: from the press's head to the shop's corner beam, with four cards pegged to it
    ax, ay, bx, by = x + 44, gy - 48, 452, 236
    for t in range(0, 101):
        xx = int(ax + (bx - ax) * t / 100); yy = int(ay + (by - ay) * t / 100 + 5 * math.sin(math.pi * t / 100)); p.px(xx, yy, C('ui_walnut', 2))
    for i, col in enumerate([C('cloth_purple', 2), C('cloth_red', 2), C('water_teal', 4)]):
        t = 0.2 + i * 0.28; xx = int(ax + (bx - ax) * t); yy = int(ay + (by - ay) * t + 5 * math.sin(math.pi * t))
        p.rect(xx - 3, yy + 1, xx + 4, yy + 11, C('ui_paper', 4)); p.rect(xx - 2, yy + 2, xx + 3, yy + 7, col); p.rect(xx - 2, yy + 8, xx + 3, yy + 9, C('ui_paper', 1))
        p.rect(xx, yy - 1, xx + 1, yy + 2, C('wood', 3))


def logo():
    """TCG HERO in thick letters of polished brass: a dark outline, a lit bevel on the upper left of every stroke, three clean bands of
    gold down each letter, a deep shadow under it, and a small card in place of the gap between the words."""
    L = {'T': ["#########", "#########", "#########", "...###...", "...###...", "...###...", "...###...", "...###...", "...###...", "...###...", "...###..."],
         'C': ["..######.", ".########", "####...##", "###......", "###......", "###......", "###......", "###......", "####...##", ".########", "..######."],
         'G': ["..######.", ".########", "####...##", "###......", "###......", "###.#####", "###.#####", "###....##", "####...##", ".########", "..######."],
         'H': ["###...###", "###...###", "###...###", "###...###", "#########", "#########", "#########", "###...###", "###...###", "###...###", "###...###"],
         'E': ["#########", "#########", "###......", "###......", "########.", "########.", "###......", "###......", "###......", "#########", "#########"],
         'R': ["########.", "#########", "###...###", "###...###", "###..####", "########.", "#######..", "###.####.", "###..####", "###...###", "###...###"],
         'O': ["..#####..", ".#######.", "###...###", "###...###", "###...###", "###...###", "###...###", "###...###", "###...###", ".#######.", "..#####.."]}
    S = 5; gap = 1; text = "TCG HERO"; cw = 9 * S
    w = 400; h = 96; m = np.zeros((h, w), bool)
    total = sum((cw if ch != ' ' else 34) + gap * S for ch in text) - gap * S; x = (w - total) // 2; y0 = 10
    for ch in text:
        if ch == ' ': x += 34 + gap * S; continue
        g = L[ch]
        for gy, row in enumerate(g):
            for gx, c in enumerate(row):
                if c == '#': m[y0 + gy * S:y0 + gy * S + S, x + gx * S:x + gx * S + S] = True
        x += cw + gap * S
    # round off the corners of every block of strokes a little: a pixel off each outside corner
    core = m.copy()
    for yy in range(1, h - 1):
        for xx in range(1, w - 1):
            if m[yy, xx] and ((not m[yy - 1, xx] and not m[yy, xx - 1]) or (not m[yy - 1, xx] and not m[yy, xx + 1]) or (not m[yy + 1, xx] and not m[yy, xx - 1]) or (not m[yy + 1, xx] and not m[yy, xx + 1])):
                core[yy, xx] = False
    m = core
    a = np.zeros((h, w, 4), np.uint8)
    sh = np.roll(np.roll(grow(m, 2, True), 4, 0), 3, 1) & ~grow(m, 2, True)     # the deep shadow, down and right
    a[sh, :3] = C('ui_walnut', 0)[:3]; a[sh, 3] = 255
    out = grow(m, 2, True) & ~m; a[out, :3] = C('ui_walnut', 0)[:3]; a[out, 3] = 255
    ring = grow(m, 1, True) & ~m; a[ring, :3] = C('brass', 0)[:3]
    gold = [C('gold', 5), C('gold', 4), C('gold', 3), C('gold', 2)]
    for yy in range(1, h - 1):
        for xx in range(1, w - 1):
            if not m[yy, xx]: continue
            band = (yy - y0) / (11 * S)
            c = gold[1] if band < 0.42 else (gold[2] if band < 0.74 else gold[3])
            if not m[yy - 1, xx] or not m[yy, xx - 1]: c = gold[0]            # the lit bevel along the top and left of each stroke
            elif not m[yy + 1, xx] or not m[yy, xx + 1]: c = C('brass', 1)    # and the shaded one along the foot and right
            a[yy, xx, :3] = c[:3]; a[yy, xx, 3] = 255
    for yy in range(h):                                                   # a glint on the top band of each letter
        for xx in range(w):
            if m[yy, xx] and yy == y0 + 2 and xx % 9 == 3: a[yy, xx, :3] = C('petal_white', 4)[:3]
    # the card between the words
    cx = (w // 2) - 31; cy = y0 + 10; card = [(cx - 12, cy, cx + 12, cy + 34)]
    a[cy - 2:cy + 38, cx - 14:cx + 14, :3] = C('ui_walnut', 0)[:3]; a[cy - 2:cy + 38, cx - 14:cx + 14, 3] = 255
    a[cy:cy + 36, cx - 12:cx + 12, :3] = C('ui_paper', 4)[:3]
    a[cy + 3:cy + 21, cx - 9:cx + 9, :3] = C('cloth_blue', 2)[:3]; a[cy + 3:cy + 5, cx - 9:cx + 9, :3] = C('cloth_blue', 3)[:3]
    for k in range(5): a[cy + 8 + k:cy + 9 + k, cx - k:cx + k + 1, :3] = C('gold', 4)[:3]; a[cy + 16 - k:cy + 17 - k, cx - k:cx + k + 1, :3] = C('gold', 4)[:3]
    a[cy + 24:cy + 26, cx - 9:cx + 9, :3] = C('ui_paper', 1)[:3]; a[cy + 28:cy + 30, cx - 9:cx + 4, :3] = C('ui_paper', 1)[:3]
    a[cy + 33:cy + 36, cx - 12:cx + 12, :3] = C('gold', 3)[:3]
    return Image.fromarray(a, 'RGBA')


def blimp(scale_big):
    """The blimp, drawn at the size it is shown: 48 x 28 for the title's sky, 144 x 88 for the flight between islands."""
    if not scale_big:
        w, h = 48, 28
        p = Pic(w, h)
        p.ell(24, 11, 21, 9, C('ui_walnut', 0)); p.ell(24, 11, 20, 8, C('cloth_red', 2)); p.ell(22, 9, 17, 5, C('cloth_red', 3)); p.ell(20, 7, 10, 2, C('cloth_red', 4))
        for x in (14, 24, 34): p.rect(x, 3, x + 1, 19, C('cloth_red', 1))
        p.poly([(2, 4), (8, 9), (8, 13), (2, 18)], C('cloth_white', 3)); p.rect(4, 10, 8, 12, C('cloth_red', 1))
        p.rect(16, 20, 32, 25, C('ui_walnut', 0)); p.rect(17, 20, 31, 24, C('wood', 3)); p.rect(17, 20, 31, 21, C('wood', 5))
        for x in (19, 23, 27): p.rect(x, 21, x + 2, 23, C('light_warm', 2))
        p.rect(18, 18, 19, 20, C('ui_walnut', 1)); p.rect(29, 18, 30, 20, C('ui_walnut', 1))
        p.rect(44, 10, 47, 12, C('iron', 2))
        return p.img()
    w, h = 144, 88; p = Pic(w, h)
    p.ell(74, 34, 64, 27, C('ui_walnut', 0)); p.ell(74, 34, 62, 25, C('cloth_red', 2)); p.ell(70, 28, 54, 16, C('cloth_red', 3)); p.ell(64, 22, 32, 6, C('cloth_red', 4))
    for x in (44, 74, 104):
        for y in range(10, 58):
            if ellipse_mask(w, h, 74, 34, 61, 24)[y, x]: p.px(x, y, C('cloth_red', 1)); p.px(x + 1, y, C('cloth_red', 1))
    p.poly([(4, 12), (22, 26), (22, 42), (4, 56)], C('ui_walnut', 0)); p.poly([(6, 15), (20, 27), (20, 41), (6, 53)], C('cloth_white', 3)); p.rect(10, 31, 22, 37, C('cloth_red', 1))
    p.rect(46, 62, 100, 78, C('ui_walnut', 0)); p.rect(48, 62, 98, 76, C('wood', 3)); p.rect(48, 62, 98, 64, C('wood', 5)); p.rect(48, 74, 98, 76, C('wood', 1))
    for x in (54, 66, 78, 90): p.rect(x, 66, x + 6, 71, C('light_warm', 2)); p.rect(x, 66, x + 6, 67, C('petal_white', 4))
    for (x0, x1) in [(52, 56), (88, 92)]:
        for y in range(56, 62): p.px(x0 + (y - 56) // 2, y, C('ui_walnut', 1)); p.px(x1 - (y - 56) // 2, y, C('ui_walnut', 1))
    p.rect(136, 30, 143, 38, C('iron', 2)); p.rect(138, 26, 140, 42, C('iron', 3))
    return p.img()


def main():
    p = Pic(W, H); get = props()
    sky(p); hills(p); ground(p)
    oak = get('tree_oak0'); bl = get('tree_blossom0')
    p.paste(oak, -6, 300 - 77); p.paste(get('tree_oak1'), 44, 296 - 77)
    shop(p); press(p)
    p.paste(bl, 610, 300 - 74)
    for (k, x, y) in [('bush_green', 110, 290), ('bush_berry', 362, 292), ('bush_green', 630, 300), ('rock_stone', 160, 312), ('bush_green', 2, 316)]:
        im = get(k); p.paste(im, x, y - im.height + 3)
    for (k, x, y) in [('flower_r', 150, 322), ('flower_y', 176, 334), ('flower_w', 250, 318), ('flower_b', 330, 324), ('flower_r', 470, 338), ('flower_y', 520, 346),
                      ('flower_w', 610, 330), ('grass', 92, 330), ('grass', 236, 342), ('grass', 400, 350), ('flower_b', 42, 340), ('grass', 560, 352), ('flower_y', 296, 336)]:
        try: im = get(k)
        except KeyError: continue
        p.paste(im, x, y - im.height)
    img = p.img()
    q = PAL.quantize(img)                                                   # every pixel a palette colour
    q.save(P('assets/ui/title_bg.png'))
    lg = logo(); lg.save(P('assets/ui/logo.png'))
    blimp(False).save(P('assets/ui/title_blimp.png')); blimp(True).save(P('assets/ui/flight_blimp.png'))
    for nm, im in [('title_bg', q), ('logo', lg), ('title_blimp', blimp(False)), ('flight_blimp', blimp(True))]:
        print('%-14s %dx%d palette %.3f' % (nm, im.width, im.height, palette_share(im, PAL)))
    base = os.environ.get('UIART_BASE', '/home/claude/ag/base93/tcg-tamer')
    pairs = []
    for nm in ('title_bg', 'logo'):
        b = os.path.join(base, 'assets/ui/%s.png' % nm)
        if os.path.exists(b): pairs.append((nm, Image.open(b).convert('RGBA'), Image.open(P('assets/ui/%s.png' % nm)).convert('RGBA')))
    before_after(pairs[:1], os.path.join(OUT_SHEETS, 'title_bg_before_after.png'), scale=2, cols=1)
    before_after(pairs[1:], os.path.join(OUT_SHEETS, 'logo_before_after.png'), scale=2, cols=1, bg=(90, 80, 110))


if __name__ == '__main__':
    main()
