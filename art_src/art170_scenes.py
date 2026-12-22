# 1.7.0: the pages of the hero's book, each a thing on a table. Run: python3 art170_scenes.py [names]. Writes assets/ui/scene_<name>.png.
import sys
from art170_kit import *


def cards():
    """The card binder, open: two spreads of black pocket sheets, four pockets each, and the deck box beside it."""
    im = wood(seed=5); lamplight(im, 240, 190, [330, 250, 170], a=12); vignette(im, 16); d = ImageDraw.Draw(im)
    cov = hide(478, 338, 'cloth_green', 1, 6, 3, ('straw', 2), 4); drop(im, cov, 6, 22, 120, 3, 4)
    for cx, cy, fx, fy in ((6, 22, 1, 1), (483, 22, -1, 1), (6, 359, 1, -1), (483, 359, -1, -1)): corner(im, cx, cy, fx, fy)
    for x in (15, 252):
        for k in (4, 2): rect(im, x - (k if x < 200 else 0), 30 + k // 2, 222 + k, 324, C('ui_paper', 0 if k == 4 else 1))
        rect(im, x, 29, 222, 326, C('ui_slate', 0)); rect(im, x + 1, 30, 220, 324, C('ui_slate', 1)); dith(im, (x + 2, 31, 218, 322), C('ui_slate', 0), .10, x)
        for i in range(4): pocket(im, x + 10 + (i % 2) * 104, 47 + (i // 2) * 154, 98, 153)
    rect(im, 237, 24, 15, 335, C('cloth_green', 0)); rect(im, 240, 24, 2, 335, C('cloth_green', 1)); rect(im, 247, 24, 1, 335, C('cloth_green', 1))
    for y in (60, 190, 316):
        for yy in (0, 10):
            for k, cc in enumerate((INK, C('silver', 3), C('silver', 4), C('silver', 1), INK)): rect(im, 228 + (1 if k in (0, 4) else 0), y + yy + k, 33 - (2 if k in (0, 4) else 0), 1, cc)
            for xx in (225, 259): rect(im, xx, y + yy - 1, 6, 7, INK); rect(im, xx + 1, y + yy, 4, 5, C('ui_slate', 0))
    deckbox(im, 512, 24, 124, 334); rail(im); save(im, 'cards')


def pocket(im, x, y, w, h):
    rect(im, x, y, w, h, INK); rect(im, x + 1, y + 1, w - 2, h - 2, C('ui_slate', 0)); rect(im, x + 1, y + h - 2, w - 2, 1, C('ui_slate', 2)); rect(im, x + w - 2, y + 1, 1, h - 2, C('ui_slate', 2))


def deckbox(im, x, y, w, h):
    """A wooden box with a paper label, open at the front so the filed cards show."""
    b = new(w=w, h=h); q = ImageDraw.Draw(b); q.rounded_rectangle([0, 0, w - 1, h - 1], 4, fill=INK); q.rounded_rectangle([1, 1, w - 2, h - 2], 3, fill=C('wood', 2)); over(b, wood(w - 8, h - 8, 9, 40, 'wood', 2), 4, 4)
    q = ImageDraw.Draw(b); q.line([(3, 1), (w - 4, 1)], fill=C('wood', 5)); q.line([(1, 3), (1, h - 4)], fill=C('wood', 4)); q.line([(3, h - 2), (w - 4, h - 2)], fill=C('wood', 0))
    over(b, paper(w - 16, 30, seed=4), 8, 6); q.rectangle([7, 5, w - 8, 36], outline=C('brass', 1))
    rect(b, 5, 42, w - 10, 242, INK); rect(b, 6, 43, w - 12, 240, C('ui_walnut', 0)); rect(b, 6, 43, w - 12, 3, C('ink', 0))
    rect(b, 5, 284, w - 10, 1, C('wood', 5)); rect(b, 5, 285, w - 10, 2, C('wood', 3)); rect(b, 5, 287, w - 10, 1, C('wood', 0))
    drop(im, b, x, y, 110, 2, 3)


def hero():
    """The archway of the training hall, with the fields behind you, pegs either side and a slate of figures under it; and the
    manual of arms lying open beside it."""
    im = wood(640, 360, 31, 26, 'wood_dark', 1, True); d = ImageDraw.Draw(im)
    lamplight(im, 156, 110, [230, 170, 120], a=16); vignette(im, 16); d = ImageDraw.Draw(im)
    # a stone archway that looks out over the fields north of the city, with a flagged step to stand on
    x0, y0, w, h = 78, 28, 156, 172; r = random.Random(12); v = new(w=w, h=h); hz = 104
    bands = [C('cloth_blue', 2), C('cloth_blue', 3), C('water', 6), C('water', 7), C('ice', 3), C('ice', 4), C('foam', 1)]
    for y in range(hz): b = y / hz * (len(bands) - 1); k = int(b); [v.putpixel((x, y), bands[min(len(bands) - 1, k + (1 if (b - k) > ((x * 7 + y * 13) % 16) / 16 else 0))]) for x in range(w)]
    q = ImageDraw.Draw(v)
    for cx, cy, s_ in ((38, 40, 1.0), (112, 58, 1.2), (70, 74, .7)):   # clouds: lit above, pale blue under
        for dx, dy, rr in ((-14, 2, 6), (-6, -3, 9), (5, -1, 8), (14, 3, 5)): q.ellipse([cx + dx * s_ - rr * s_, cy + dy * s_ - rr * s_ * .7 + 2, cx + dx * s_ + rr * s_, cy + dy * s_ + rr * s_ * .7 + 2], fill=C('ice', 2))
        for dx, dy, rr in ((-14, 2, 6), (-6, -3, 9), (5, -1, 8), (14, 3, 5)): q.ellipse([cx + dx * s_ - rr * s_, cy + dy * s_ - rr * s_ * .7, cx + dx * s_ + rr * s_, cy + dy * s_ + rr * s_ * .55], fill=C('foam', 2))
        rect(v, int(cx - 20 * s_), int(cy + 5 * s_), int(40 * s_), 6, bands[3] if cy < 50 else bands[4])
    hill = lambda ramp, i, base, amp, f, ph, lit: [(rect(v, x, int(base + amp * math.sin(x / f + ph) + amp * .4 * math.sin(x / (f * .37))), 1, h, C(ramp, i)), rect(v, x, int(base + amp * math.sin(x / f + ph) + amp * .4 * math.sin(x / (f * .37))), 1, 2, C(ramp, lit))) for x in range(w)]
    hill('cloth_navy', 3, 90, 9, 19, 1.0, 4); hill('leaf_dark', 3, 102, 5, 24, 2.2, 4)
    for tx in range(4, w, 9): ty = int(104 + 5 * math.sin(tx / 24 + 2.2)); q.ellipse([tx - 5, ty - 5, tx + 5, ty + 5], fill=C('leaf_dark', 2)); q.arc([tx - 5, ty - 5, tx + 5, ty + 5], 180, 280, fill=C('leaf_dark', 4))
    hill('grass_meadow', 4, 114, 3, 30, .4, 5); hill('grass_meadow', 3, 126, 3, 22, 3, 4)
    for x in range(w): c = int(116 + 3 * math.sin(x / 11)); rect(v, int(78 + 22 * math.sin(x / w * 5)) if False else x, 0, 0, 0, INK)
    for y in range(116, 142): m = 76 + 14 * math.sin((y - 116) / 9); rect(v, int(m - (y - 112) * .22), y, int((y - 110) * .44) + 2, 1, C('dirt', 5)); rect(v, int(m - (y - 112) * .22), y, 1, 1, C('dirt', 3))
    for _ in range(46): fx = r.randint(2, w - 3); fy = r.randint(118, 138); rect(v, fx, fy, 1, 1, r.choice([C('petal_yellow', 3), C('petal_white', 4), C('petal_red', 3), C('grass_meadow', 6), C('grass_meadow', 1)]))
    # the flagged step
    rect(v, 0, 140, w, h - 140, C('stone_warm', 3)); rect(v, 0, 140, w, 1, C('stone_warm', 5)); rect(v, 0, 139, w, 1, INK)
    for k, yy in enumerate((149, 160, 171)):
        rect(v, 0, yy, w, 1, C('stone_warm', 1)); rect(v, 0, yy + 1, w, 1, C('stone_warm', 4)); n = 5 - k
        for a in range(n + 1): xx = int(a * w / n + (k % 2) * 12 - 8); rect(v, xx, yy - 9, 1, 9, C('stone_warm', 1)); rect(v, xx + 1, yy - 9, 1, 9, C('stone_warm', 4))
    # the arch: dressed stones either side and a curve of voussoirs over it
    ar = new(w=w, h=h); a = ImageDraw.Draw(ar); rect(ar, 0, 0, w, h, C('stone_warm', 2)); a.rectangle([15, 60, w - 16, h], fill=T); a.pieslice([15, 9, w - 16, 111], 180, 360, fill=T)
    for y in range(60, h, 14):
        for sx in (0, w - 15): rect(ar, sx, y, 15, 1, C('stone_warm', 0)); rect(ar, sx, y + 1, 15, 1, C('stone_warm', 4)); rect(ar, sx + (7 if (y // 14) % 2 else 11), y + 1, 1, 13, C('stone_warm', 1))
    for k in range(13):
        t = math.pi + math.pi * k / 12; cx, cy = w / 2 - .5, 60; a.line([(cx + 62 * math.cos(t), cy + 51 * math.sin(t)), (cx + 80 * math.cos(t), cy + 66 * math.sin(t))], fill=C('stone_warm', 0))
    a.arc([0, -6, w - 1, 126], 180, 360, fill=C('stone_warm', 0)); a.arc([14, 8, w - 15, 112], 180, 360, fill=INK); a.arc([13, 7, w - 14, 113], 180, 360, fill=C('stone_warm', 4)); rect(ar, 14, 60, 1, h, INK); rect(ar, w - 15, 60, 1, h, INK); rect(ar, 13, 60, 1, h, C('stone_warm', 4)); rect(ar, w - 14, 60, 1, h, C('stone_warm', 1))
    a.polygon([(w // 2 - 8, 0), (w // 2 + 8, 0), (w // 2 + 6, 13), (w // 2 - 6, 13)], fill=C('stone_warm', 4), outline=INK); dith(ar, (0, 0, w, h), C('stone_warm', 1), .03, 5); dith(ar, (0, 0, w, h), C('stone_warm', 3), .04, 6)
    for x, y, L in ((3, 60, 34), (9, 58, 22), (w - 6, 60, 28), (w - 12, 59, 40)):          # ivy down the jambs
        for k in range(L): xx = x + int(2 * math.sin(k / 3)); ar.putpixel((min(w - 1, max(0, xx)), y + k), C('leaf', 1)); (rect(ar, max(0, xx - 2 + (k // 4) % 2 * 3), y + k, 2, 2, C('leaf', 3 if k % 8 else 5)) if k % 4 == 0 else None)
    over(v, ar); shade(v, 15, 120, 1, 1, 1); rect(im, x0 - 2, y0 - 2, w + 4, h + 4, INK); im.paste(v, (x0, y0)); d = ImageDraw.Draw(im)
    # six pegs with a painted plaque behind each
    for k in range(6):
        px = 16 if k < 3 else 250; py = 32 + (k % 3) * 57; q = hide(46, 46, 'wood', 2, 5, 40 + k, None); drop(im, q, px, py, 100, 2, 3)
        rect(im, px + 4, py + 4, 38, 38, INK); rect(im, px + 5, py + 5, 36, 36, C('bark', 0)); rect(im, px + 5, py + 5, 36, 2, C('ink', 0)); rect(im, px + 21, py + 1, 4, 3, C('brass', 4))
    # the slate of figures
    sl = new(w=292, h=148); q = ImageDraw.Draw(sl); q.rounded_rectangle([0, 0, 291, 147], 3, fill=INK); q.rounded_rectangle([1, 1, 290, 146], 2, fill=C('wood', 2)); q.line([(3, 1), (288, 1)], fill=C('wood', 5)); q.line([(1, 3), (1, 144)], fill=C('wood', 4)); rect(sl, 6, 6, 280, 136, INK); over(sl, paper(278, 134, seed=8, fleck=.002), 7, 7)
    for cx in (3, 287):
        for cy in (3, 143): rect(sl, cx, cy, 2, 2, C('brass', 4))
    drop(im, sl, 10, 206, 110, 2, 3)
    manual(im, 312, 26, 324, 330, 'cloth_red'); rail(im); save(im, 'hero')


def manual(im, x, y, w, h, ramp):
    """A book open at one page: cloth cover, the edges of the leaves, the gutter at the left."""
    drop(im, hide(w, h, ramp, 1, 5, 12, ('straw', 2), 3), x, y, 120, 3, 4)
    for cx, cy, fx, fy in ((x + w - 1, y, -1, 1), (x + w - 1, y + h - 1, -1, -1)): corner(im, cx, cy, fx, fy, 13)
    px, py, pw, ph = x + 6, y + 7, w - 16, h - 16
    for k, c in ((5, 0), (4, 1), (3, 0), (2, 1), (1, 0)): rect(im, px + k, py + k, pw, ph, C('ui_paper', c))
    over(im, paper(pw, ph, seed=6, fleck=.002), px, py)
    for k, c in enumerate((0, 1, 1)): rect(im, px + k, py, 1, ph, C('ui_paper', c))
    for i in range(12): shade(im, px + i, py, 1, ph, 52 - i * 4, (90, 60, 40))


def blanket(im, y0, y1, ramp, trim, seed=3):
    """A woven wool blanket with a patterned band along each edge."""
    h = y1 - y0; b = new(w=640, h=h); rect(b, 0, 0, 640, h, C(ramp, 1))
    for x in range(0, 640, 4):
        for y in range(0, h, 4):
            if (x // 4 + y // 4) % 2 == 0: rect(b, x, y, 2, 2 if (y // 4) % 3 else 1, C(ramp, 2) if (y // 4) % 3 else C(ramp, 0))
    for y, hh, rp, i in ((8, 3, trim, 2), (13, 10, 'gold', 3), (25, 3, trim, 2), (h - 28, 3, trim, 2), (h - 23, 10, 'gold', 3), (h - 11, 3, trim, 2)):
        rect(b, 0, y, 640, hh, C(rp, i)); rect(b, 0, y, 640, 1, C(rp, i + 1))
        if hh == 10:
            for x in range(0, 640, 16):
                for k in range(5): rect(b, x + 8 - k, y + k, k * 2 + 1, 1, C(ramp, 0)); rect(b, x + 8 - k, y + 9 - k, k * 2 + 1, 1, C(ramp, 0))
    over(im, b, 0, y0); rect(im, 0, y1, 640, 2, INK); shade(im, 0, y1 + 2, 640, 3, 80)


def tag(im, x, y, w, h):
    """A shop tag: cut corners, a brass eyelet, a printed border. The thing you picked is written on it."""
    t = paper(w, h, cut=16, border=True, seed=2, fleck=.002); q = ImageDraw.Draw(t); q.polygon([(16, 0), (w - 17, 0), (w - 1, 16), (w - 1, h - 1), (0, h - 1), (0, 16)], outline=INK)
    q.ellipse([w // 2 - 7, 7, w // 2 + 7, 21], fill=C('brass', 3), outline=INK); q.arc([w // 2 - 6, 8, w // 2 + 6, 20], 180, 300, fill=C('brass', 5)); q.ellipse([w // 2 - 3, 11, w // 2 + 3, 17], fill=C('ink', 1), outline=C('brass', 1)); drop(im, t, x, y, 120, 3, 5)


def string(im, a, b, sag=9, ramp='straw'):
    pts = [(a[0] + (b[0] - a[0]) * k / 30, a[1] + (b[1] - a[1]) * k / 30 + math.sin(k / 30 * math.pi) * sag) for k in range(31)]
    d = ImageDraw.Draw(im); d.line([(x + 1, y + 2) for x, y in pts], fill=(20, 10, 16, 255)); d.line(pts, fill=C(ramp, 3))


def pack():
    """Your pack, open on a blanket: the flap thrown back, one deep pocket with a sewn lip, two small ones under it, and a tag tied to it."""
    im = wood(seed=11); blanket(im, 34, 346, 'cloth_navy', 'cloth_red'); lamplight(im, 210, 190, [300, 220, 150], a=12); vignette(im, 14); d = ImageDraw.Draw(im)
    drop(im, hide(344, 52, 'leather', 2, 18, 5), 38, 21, 110, 3, 4)
    for sx in (92, 306):
        rect(im, sx - 1, 24, 20, 40, INK); rect(im, sx, 24, 18, 39, C('leather', 1)); rect(im, sx, 24, 1, 39, C('leather', 3)); rect(im, sx + 17, 24, 1, 39, C('leather', 0))
        for y in (30, 37): rect(im, sx + 8, y, 2, 3, INK)
        d.rectangle([sx - 3, 44, sx + 20, 57], outline=INK); d.rectangle([sx - 2, 45, sx + 19, 56], outline=C('brass', 4)); d.rectangle([sx - 1, 46, sx + 18, 55], outline=C('brass', 2)); rect(im, sx + 8, 45, 2, 13, C('brass', 5))
    drop(im, hide(408, 296, 'leather', 2, 14, 7), 6, 60, 130, 3, 4); well(im, 18, 74, 384, 228); well(im, 18, 316, 186, 28); well(im, 216, 316, 186, 28)
    tag(im, 422, 32, 210, 320); string(im, (330, 50), (526, 46), 7); rail(im); save(im, 'pack')


def well(im, x, y, w, h, ramp='bark'):
    """A deep pocket: a dark woven lining behind a rolled lip."""
    d = ImageDraw.Draw(im); d.rounded_rectangle([x - 2, y - 2, x + w + 1, y + h + 1], 5, fill=C('leather', 1), outline=INK); d.line([(x + 2, y - 1), (x + w - 3, y - 1)], fill=C('leather', 4))
    d.rounded_rectangle([x, y, x + w - 1, y + h - 1], 4, fill=INK); d.rounded_rectangle([x + 1, y + 2, x + w - 2, y + h - 2], 3, fill=C(ramp, 0)); rect(im, x + 2, y + 2, w - 4, 4, C('ui_walnut', 0)); px = im.load()
    for yy in range(y + 8, y + h - 3, 4):
        for xx in range(x + 4 + (yy // 4) % 2 * 3, x + w - 4, 6): px[xx, yy] = C(ramp, 1)


def crate():
    """The shop's stock: a big slatted crate with its lid off and straw in the bottom, the same tag tied to it."""
    im = wood(seed=17, ramp='wood_dark', base=1); lamplight(im, 210, 190, [300, 220, 150], a=12); vignette(im, 16)
    c = new(w=408, h=328); rect(c, 0, 0, 408, 328, INK); over(c, wood(406, 326, 4, 27, 'wood', 2), 1, 1)
    for bx in (0, 390): rect(c, bx, 0, 18, 328, INK); over(c, wood(326, 16, 6, 16, 'wood', 3).transpose(Image.ROTATE_90), bx + 1, 1)
    for by in (0, 312): rect(c, 0, by, 408, 16, INK); over(c, wood(406, 14, 8, 14, 'wood', 3), 1, by + 1)
    for cx in (6, 398):
        for cy in (5, 317): rect(c, cx, cy, 4, 4, INK); rect(c, cx, cy, 3, 3, C('iron', 4))
    drop(im, c, 6, 26, 120, 3, 4); d = ImageDraw.Draw(im); rect(im, 22, 46, 376, 290, INK); rect(im, 23, 47, 374, 288, C('ui_walnut', 0)); rect(im, 23, 47, 374, 5, C('ink', 0))
    r = random.Random(5)
    for _ in range(420):
        x = r.randint(24, 386); y = r.randint(322, 333); L = r.randint(3, 9); d.line([(x, y), (min(395, x + L), y + r.randint(-3, 3))], fill=C('straw', r.randint(0, 3)))
    tag(im, 422, 32, 210, 320); string(im, (406, 36), (526, 46), 5); rail(im); save(im, 'crate')


def shelf():
    """An apothecary's cabinet for the essence you carry, and the card that says how rare each kind is."""
    im = wood(640, 360, 23, 28, 'wood_dark', 1, True); lamplight(im, 220, 180, [320, 230, 160], col=(190, 150, 255), a=9); vignette(im, 18); d = ImageDraw.Draw(im)
    c = new(w=434, h=332); q = ImageDraw.Draw(c); q.rounded_rectangle([0, 0, 433, 331], 5, fill=INK); q.rounded_rectangle([1, 1, 432, 330], 4, fill=C('wood', 1)); over(c, wood(428, 326, 6, 326, 'wood', 1), 3, 3); q.line([(4, 1), (429, 1)], fill=C('wood', 4)); q.line([(1, 4), (1, 327)], fill=C('wood', 3))
    rect(c, 12, 28, 410, 292, INK); rect(c, 13, 29, 408, 290, C('ink', 2)); rect(c, 13, 29, 408, 6, C('ink', 0)); rect(c, 13, 29, 4, 290, C('ink', 1))
    for x in range(20, 420, 27): rect(c, x, 35, 1, 284, C('ink', 1)); rect(c, x + 1, 35, 1, 284, C('ink', 3))
    for x in range(12, 422, 20): q.pieslice([x, 16, x + 20, 34], 180, 360, fill=C('wood', 2), outline=INK); rect(c, x + 9, 21, 2, 2, C('brass', 4))
    drop(im, c, 8, 24, 120, 3, 4)
    p = paper(182, 214, seed=6, border=True, fleck=.002); ImageDraw.Draw(p).rectangle([0, 0, 181, 213], outline=INK); drop(im, p, 450, 40, 110, 2, 4); pin(im, 541, 44, 'gold')
    p = paper(182, 70, seed=9, border=True, fleck=.002); ImageDraw.Draw(p).rectangle([0, 0, 181, 69], outline=INK); drop(im, p, 450, 272, 110, 2, 4); pin(im, 541, 276, 'cloth_purple'); rail(im); save(im, 'shelf')


def album():
    """The sticker album: an index of cards down its left side, two pages to stick what you have found on."""
    im = wood(seed=29); lamplight(im, 330, 190, [330, 240, 170], a=12); vignette(im, 16)
    drop(im, hide(532, 336, 'cloth_blue', 1, 6, 9, ('straw', 2), 3), 104, 23, 120, 3, 4)
    for cx, cy, fx, fy in ((635, 23, -1, 1), (635, 358, -1, -1), (104, 23, 1, 1), (104, 358, 1, -1)): corner(im, cx, cy, fx, fy, 14)
    for x, w, side in ((111, 257, 0), (371, 257, 1)):
        for k, c in ((4, 0), (3, 1), (2, 0), (1, 1)): rect(im, x + (k if side else -k), 31 + k, w, 320, C('ui_paper', c))
        over(im, paper(w, 320, seed=x, fleck=.002), x, 31)
        for i in range(14): shade(im, x + w - 1 - i if not side else x + i, 31, 1, 320, 60 - i * 4, (90, 60, 40))
    rect(im, 368, 30, 3, 322, C('ui_paper', 0)); rect(im, 369, 30, 1, 322, C('wood_dark', 2)); rail(im); save(im, 'album')


def board():
    """The cork notice board."""
    im = new(C('wood', 3)); d = ImageDraw.Draw(im); dith(im, (0, 0, 640, 360), C('wood_light', 2), .15, 1); dith(im, (0, 0, 640, 360), C('wood', 2), .16, 2); dith(im, (0, 0, 640, 360), C('wood', 1), .03, 3); dith(im, (0, 0, 640, 360), C('wood_light', 3), .03, 4)
    fr = [INK, C('wood_dark', 3), C('wood_dark', 3), C('wood_dark', 2), C('wood_dark', 1), C('wood_dark', 2), C('wood_dark', 1), C('wood_dark', 0), INK]
    for k, c in enumerate(fr): d.rectangle([k, 20 + k, 639 - k, 359 - k], outline=c)
    for i in range(6): shade(im, 9, 29 + i, 622, 1, 72 - i * 11); shade(im, 9 + i, 29, 1, 322, 50 - i * 8)
    lamplight(im, 310, 180, [340, 250], a=12); vignette(im, 12); rail(im); save(im, 'board')


def desk():
    """The chart table: the map lies on it full size, weighted at the corners, with a paper for the key."""
    im = wood(seed=37, ramp='wood_dark', base=1); blanket(im, 30, 352, 'cloth_teal', 'cloth_orange'); lamplight(im, 230, 190, [320, 240, 170], a=11); vignette(im, 14)
    p = paper(196, 322, seed=3, border=True, fleck=.002); ImageDraw.Draw(p).rectangle([0, 0, 195, 321], outline=INK); drop(im, p, 438, 30, 110, 3, 4)
    for x in (440, 624): pin(im, x + 4, 34, 'gold')
    rail(im); save(im, 'desk')


ALL = {k: v for k, v in list(globals().items()) if callable(v) and k in ('cards', 'hero', 'pack', 'crate', 'shelf', 'album', 'board', 'desk')}
if __name__ == '__main__':
    for n in (sys.argv[1:] or ALL): ALL[n]()
