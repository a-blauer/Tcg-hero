# 1.18.0: the pages of the shop's stations and of the town as real things: a rack of pigeonholes, an auction stage, a grader's desk. Each picture fills a
# window's page from edge to edge (609 x 305; 278 of it with the action bar under it), and the game lays the rest on it by hand (src/desk.gd).
#   python3 art280_desks.py            paints everything again: assets/ui/desk_<name>.png, and the loose pieces into assets/ui/desk280.png with data/desk280.json
#   python3 art280_desks.py <names>    only those pages; "pieces" for the loose ones. PREVIEW=<folder> writes copies there, twice the size
# Painted with the drawing kit of the hero's book (art170_kit.py), in the palette, lit from the top left. No words: the game writes them.
import sys
from art170_kit import *

W, H, HF = 609, 305, 278
OUT = ROOT + 'assets/ui/'
PIECES = {}


def page(ramp='wood_dark', base=1, seed=3, plank=30, vertical=False): return wood(W, H, seed, plank, ramp, base, vertical)
def keep(im, name):
    im.convert('RGB').save(OUT + 'desk_%s.png' % name)
    if os.environ.get('PREVIEW'): im.convert('RGB').resize((W * 2, H * 2), Image.NEAREST).save(os.environ['PREVIEW'] + '/desk_%s.png' % name)
    print('page', name)
def lights(im, cx, cy, rs, a=12, sy=.7, col=(255, 200, 120)): lamplight(im, cx, cy, rs, col, a, sy)
def foot_shade(im, y=HF - 5): shade(im, 0, y, W, 5, 26); shade(im, 0, y + 3, W, 2, 30)
def line(im, x, y, w, ramp, i): rect(im, x, y, w, 1, C(ramp, i))


# ---------------------------------------------------------------- things most pages are made of
def board(im, x, y, w, h, ramp='wood', base=2, seed=1, vertical=False):
    """One dressed board: an ink line round it, lit along its top, shaded along its foot, grain inside."""
    if w < 3 or h < 3: return
    b = wood(w - 2, h - 2, seed, max(h, w) + 4, ramp, base, vertical); rect(im, x, y, w, h, INK); over(im, b, x + 1, y + 1)
    line(im, x + 1, y + 1, w - 2, ramp, base + 2); rect(im, x + 1, y + 1, 1, h - 2, C(ramp, base + 1)); line(im, x + 1, y + h - 2, w - 2, ramp, max(0, base - 2)); rect(im, x + w - 2, y + 1, 1, h - 2, C(ramp, max(0, base - 1)))
def hole(im, x, y, w, h, ramp='ui_walnut', base=1, deep=7):
    """The inside of a pigeonhole or a shelf: dark, darker under the board over it and along its left side."""
    rect(im, x, y, w, h, C(ramp, base)); s = random.Random(x * 7 + y)
    for k in range(3, h - 2, 5):
        px = s.randint(0, 12)
        while px < w - 6: L = s.randint(8, 34); line(im, x + px, y + k, min(L, w - px - 1), ramp, base - 1); px += L + s.randint(10, 40)
    for k in range(deep): shade(im, x, y + k, w, 1, 120 - k * 16, (12, 6, 14))
    for k in range(4): shade(im, x + k, y, 1, h, 70 - k * 16, (12, 6, 14))
    line(im, x, y + h - 1, w, ramp, min(4, base + 1))
def plate(w, h=12, ramp='brass'):
    """A brass name plate with a screw at either end."""
    o = new(w=w, h=h); d = ImageDraw.Draw(o); d.rectangle([0, 0, w - 1, h - 1], fill=INK); rect(o, 1, 1, w - 2, h - 2, C(ramp, 4)); line(o, 1, 1, w - 2, ramp, 5); line(o, 1, h - 2, w - 2, ramp, 2); rect(o, w - 2, 1, 1, h - 2, C(ramp, 2))
    for x in (0, w - 1):
        for y in (0, h - 1): o.putpixel((x, y), T)
    return o
def nail(im, x, y, ramp='brass'): rect(im, x, y, 3, 3, INK); rect(im, x, y, 2, 2, C(ramp, 3)); rect(im, x, y, 1, 1, C(ramp, 5))
def velvet(w, h, ramp='cloth_green', base=1, seed=2):
    """A velvet mat: a fine nap, a line of gold thread inside its edge."""
    o = new(C(ramp, base), w, h); r = random.Random(seed); px = o.load()
    for y in range(h):
        for x in range(w):
            if (x * 7 + y * 13) % 41 == 0: px[x, y] = C(ramp, base + 1)
            elif (x * 11 + y * 5) % 37 == 0: px[x, y] = C(ramp, base - 1)
    return o
def mat(w, h, ramp='cloth_green', base=1, thread=True):
    o = new(INK, w, h); over(o, velvet(w - 2, h - 2, ramp, base), 1, 1); line(o, 1, 1, w - 2, ramp, base + 1); line(o, 1, h - 2, w - 2, ramp, max(0, base - 1))
    if thread: ImageDraw.Draw(o).rectangle([4, 4, w - 5, h - 5], outline=C('gold', 2))
    for x in (0, w - 1):
        for y in (0, h - 1): o.putpixel((x, y), T)
    return o


# ================================================================ the Letter Box: a rack of ten pigeonholes over a writing desk
def letters():
    im = page('wood_dark', 1, 5, 34); lights(im, 300, 210, [340, 250, 170], 11); shade(im, 0, 0, W, 118, 60)
    # the rack: five across, two down, a brass plate under each
    board(im, 4, 0, 601, 114, 'wood', 2, 9); cw, gap, x0 = 113, 5, 11
    for r in range(2):
        for c in range(5):
            x = x0 + c * (cw + gap); y = 5 + r * 54; rect(im, x - 1, y - 1, cw + 2, 40, INK); hole(im, x, y, cw, 38, 'ui_walnut', 1); rect(im, x, y + 38, cw, 1, C('wood', 4)); drop(im, plate(cw - 8), x + 4, y + 40, 80, 1, 1)
    for x in (6, 599):
        for y in (3, 108): nail(im, x, y)
    for k in range(5): shade(im, 0, 114 + k, W, 1, 90 - k * 17)
    # the desk under it: a leather blotter with stitched corners
    bl = new(w=597, h=158); rect(bl, 0, 0, 597, 158, INK); over(bl, hide(597, 158, 'cloth_green', 1, 3, 4, ('gold', 2), 4, .018)); drop(im, bl, 6, 119, 100, 0, 2)
    for cx, cy, fx, fy in ((6, 119, 1, 1), (602, 119, -1, 1), (6, 276, 1, -1), (602, 276, -1, -1)): corner(im, cx, cy, fx, fy, 14)
    foot_shade(im); keep(im, 'letters')


def envelope():
    o = new(w=50, h=34); d = ImageDraw.Draw(o); rect(o, 0, 0, 50, 34, INK); rect(o, 1, 1, 48, 32, C('ui_paper', 2)); d.polygon([(1, 32), (24, 15), (48, 32)], fill=C('ui_paper', 3)); d.line([(1, 32), (24, 15)], fill=C('ui_paper', 0)); d.line([(48, 32), (25, 15)], fill=C('ui_paper', 0))
    d.polygon([(1, 1), (48, 1), (25, 20), (24, 20)], fill=C('ui_paper', 3)); d.line([(1, 2), (24, 20)], fill=C('sand', 4)); d.line([(48, 2), (25, 20)], fill=C('sand', 3)); line(o, 1, 1, 48, 'ui_paper', 4); line(o, 1, 32, 48, 'ui_paper', 0); return o
def wax(ramp):
    o = new(w=13, h=13); d = ImageDraw.Draw(o); d.ellipse([0, 0, 12, 12], fill=C(ramp, 0)); d.ellipse([1, 1, 11, 11], fill=C(ramp, 2)); d.arc([1, 1, 11, 11], 170, 290, fill=C(ramp, 4)); d.ellipse([3, 3, 9, 9], fill=C(ramp, 1)); return o
def stamp():
    """A postage stamp with its window cut out: 26 x 26, the picture 20 x 20 at (3, 3)."""
    o = new(w=26, h=26); rect(o, 1, 1, 24, 24, C('ui_paper', 4))
    for k in range(0, 26, 4):
        for a, b in ((k + 1, 0), (k + 1, 25), (0, k + 1), (25, k + 1)): rect(o, a, b, 2 if b in (0, 25) else 1, 1 if b in (0, 25) else 2, C('ui_paper', 4))
    rect(o, 2, 2, 22, 22, C('ui_paper', 1)); rect(o, 3, 3, 20, 20, T); return o
def postmark():
    o = new(w=30, h=18); d = ImageDraw.Draw(o); c = C('cloth_navy', 1, 190); d.ellipse([0, 0, 17, 17], outline=c); d.ellipse([3, 3, 14, 14], outline=C('cloth_navy', 1, 120))
    for y in (4, 8, 12): [rect(o, x, y + (1 if (x // 3) % 2 else 0), 1, 1, c) for x in range(18, 30)]
    return o


def quill():
    """An ink bottle with a feather standing in it."""
    o = new(w=54, h=72); d = ImageDraw.Draw(o); r = random.Random(4)
    for k in range(46):                                                # the feather: a curved spine, barbs either side
        t = k / 45; x = 18 + 26 * t + 6 * math.sin(t * 2.2); y = 50 - 46 * t; wd = 1 + 7 * math.sin(min(1, t * 1.15) * math.pi) * (1 if t > .12 else 0)
        for q in range(int(-wd), int(wd * .8) + 1): xx, yy = int(x + q), int(y + abs(q) * .55); (rect(o, xx, yy, 1, 1, C('cloth_white', 4 if q < 0 else 2 if q > wd * .4 else 3)) if 0 <= xx < 54 and 0 <= yy < 72 else None)
    for k in range(52): t = k / 45; x = 18 + 26 * t + 6 * math.sin(t * 2.2); y = 50 - 46 * t; (rect(o, int(x), int(y), 1, 1, C('cloth_brown', 1)) if y >= 0 else None)
    a = o.split()[3]; ink = new(w=54, h=72)
    for y in range(72):
        for x in range(54):
            if a.getpixel((x, y)) == 0 and any(0 <= x + dx < 54 and 0 <= y + dy < 72 and a.getpixel((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): ink.putpixel((x, y), C('ink', 1))
    over(ink, o); o = ink; d = ImageDraw.Draw(o)
    d.rounded_rectangle([6, 48, 31, 70], 4, fill=INK); d.rounded_rectangle([7, 49, 30, 69], 3, fill=C('cloth_navy', 1)); rect(o, 8, 51, 3, 14, C('cloth_navy', 4)); rect(o, 12, 51, 1, 12, C('cloth_navy', 3)); rect(o, 25, 52, 4, 15, C('cloth_navy', 0)); rect(o, 9, 57, 20, 8, C('ui_paper', 3)); rect(o, 9, 64, 20, 1, C('ui_paper', 1))
    rect(o, 11, 43, 16, 6, INK); rect(o, 12, 44, 14, 4, C('brass', 3)); rect(o, 12, 44, 14, 1, C('brass', 5)); rect(o, 16, 44, 6, 1, INK); return o


# ================================================================ the Auction Block: a stage with a curtain, an easel, a slate and a board of past sales
def curtain(im, x, y, w, h, ramp='cloth_red', seed=1):
    r = random.Random(seed); fold = [1, 1, 2, 2, 3, 2, 2, 1, 1, 0, 0]; xx = 0; wd = 15
    while xx < w:
        wd = r.randint(13, 19)
        for k in range(wd):
            if xx + k < w: rect(im, x + xx + k, y, 1, h, C(ramp, fold[min(len(fold) - 1, k * len(fold) // wd)]))
        xx += wd
def valance(im, x, y, w, ramp='cloth_red', n=9, h=13):
    """A swagged pelmet with a gold fringe along the top of a curtain."""
    sw = w / n; d = ImageDraw.Draw(im); rect(im, x, y, w, 5, C(ramp, 1)); line(im, x, y, w, ramp, 3)
    for i in range(n):
        for k in range(int(sw) + 1):
            t = k / sw; dep = int(5 + (h - 5) * math.sin(t * math.pi) ** .7); xx = int(x + i * sw + k)
            if xx >= x + w: continue
            rect(im, xx, y + 1, 1, dep, C(ramp, 2 if t < .55 else 1)); rect(im, xx, y + dep, 1, 2, C('gold', 4 if t < .5 else 2)); rect(im, xx, y + dep + 2, 1, 1, INK); rect(im, xx, y + 1 + int(dep * .45), 1, 1, C(ramp, 3 if t < .5 else 0))
        rect(im, int(x + i * sw) - 1, y, 3, 8, INK); rect(im, int(x + i * sw), y, 1, 7, C('gold', 4))
def slate(im, x, y, w, h, ramp='wood', ink_='ui_slate'):
    """A school slate in a wooden frame, with the ghosts of wiped chalk."""
    o = new(w=w, h=h); board(o, 0, 0, w, h, ramp, 2, w); rect(o, 5, 5, w - 10, h - 10, INK); rect(o, 6, 6, w - 12, h - 12, C(ink_, 0)); r = random.Random(w + h)
    for _ in range(int(w * h / 900)):
        a, b, L = r.randint(9, w - 40), r.randint(9, h - 12), r.randint(10, 28)
        for k in range(L): (rect(o, a + k, b + k // 9, 1, 1, C(ink_, 1)) if a + k < w - 7 else None)
    for k in range(3): shade(o, 6, 6 + k, w - 12, 1, 80 - k * 24)
    for cx in (2, w - 4):
        for cy in (2, h - 4): nail(o, cx, cy)
    drop(im, o, x, y, 110, 2, 3)
def cork(w, h, seed=3):
    r = random.Random(seed); o = new(C('wood', 3), w, h); px = o.load()
    for y in range(h):
        for x in range(w):
            q = r.random()
            if q < .16: px[x, y] = C('wood', 4)
            elif q < .30: px[x, y] = C('wood', 2)
            elif q < .33: px[x, y] = C('wood', 5)
    return o
def corkboard(im, x, y, w, h, seed=3):
    o = new(w=w, h=h); board(o, 0, 0, w, h, 'wood_dark', 3, w); rect(o, 5, 5, w - 10, h - 10, INK); over(o, cork(w - 12, h - 12, seed), 6, 6)
    for k in range(4): shade(o, 6, 6 + k, w - 12, 1, 90 - k * 20); shade(o, 6 + k, 6, 1, h - 12, 60 - k * 14)
    for cx in (2, w - 4):
        for cy in (2, h - 4): nail(o, cx, cy)
    drop(im, o, x, y, 110, 2, 3)
def tray(im, x, y, w, h, ramp='wood', lining='cloth_green', seed=6):
    """A wooden tray lined with cloth, to lay cards in."""
    o = new(w=w, h=h); board(o, 0, 0, w, h, ramp, 2, seed); rect(o, 5, 5, w - 10, h - 10, INK); over(o, velvet(w - 12, h - 12, lining, 1, seed), 6, 6)
    for k in range(5): shade(o, 6, 6 + k, w - 12, 1, 100 - k * 20)
    for k in range(3): shade(o, 6 + k, 6, 1, h - 12, 70 - k * 20)
    drop(im, o, x, y, 100, 1, 2)


def auction():
    im = new(C('cloth_red', 1), W, H); curtain(im, 0, 0, W, 156, seed=5)
    for k in range(26): shade(im, 0, 130 + k, W, 1, k * 4)
    for k in range(18): shade(im, 0, 10 + k, W, 1, 90 - k * 5)
    lights(im, 66, 84, [120, 92, 66], 14, 1.0); valance(im, 0, 0, W)
    over(im, wood(W, 24, 7, 12, 'wood_light', 1), 0, 154); line(im, 0, 154, W, 'wood_light', 3); line(im, 0, 153, W, 'ink', 0); rect(im, 0, 176, W, H - 176, INK); over(im, wood(W, H - 177, 8, 34, 'wood_dark', 1), 0, 177)
    shade(im, 8, 164, 118, 6, 70); d = ImageDraw.Draw(im)                # the easel, and its shadow on the boards
    for a, b in (((24, 0), (8, 172)), ((108, 0), (124, 172))): d.line([a, b], fill=INK, width=7); d.line([a, b], fill=C('wood', 2), width=5); d.line([(a[0] - 1, a[1]), (b[0] - 1, b[1])], fill=C('wood', 4), width=1)
    board(im, 10, 162, 112, 7, 'wood', 3, 3)
    slate(im, 132, 18, 268, 134); corkboard(im, 408, 18, 193, 134)
    tray(im, 4, 180, 150, 96, 'wood', 'cloth_red', 4); tray(im, 158, 180, 447, 96, 'wood', 'cloth_green', 6); foot_shade(im); keep(im, 'auction')
def gavel():
    o = new(w=44, h=34); d = ImageDraw.Draw(o); d.ellipse([2, 24, 34, 33], fill=INK); d.ellipse([3, 24, 33, 31], fill=C('wood', 1)); d.ellipse([3, 22, 33, 29], fill=C('wood', 3), outline=INK); d.arc([5, 23, 31, 27], 180, 300, fill=C('wood', 5))
    d.line([(16, 14), (40, 6)], fill=INK, width=6); d.line([(16, 14), (40, 6)], fill=C('wood', 3), width=4); d.line([(16, 12), (40, 4)], fill=C('wood', 5), width=1)
    d.polygon([(4, 9), (15, 3), (22, 16), (11, 22)], fill=C('wood', 2), outline=INK); d.line([(5, 10), (15, 4)], fill=C('wood', 5)); d.line([(8, 7), (15, 20)], fill=C('brass', 4)); d.line([(12, 5), (19, 18)], fill=C('brass', 4)); return o


# ================================================================ the Grading Desk: a velvet pad under a lamp, a sheet of the grades, a tray of cards
def grading():
    im = page('wood_dark', 1, 13, 34); lights(im, 74, 90, [230, 170, 120], 13, .9); drop(im, mat(136, 168, 'cloth_navy', 1), 6, 6, 110, 2, 3); lights(im, 74, 90, [70, 48], 12, 1.0)
    s = paper(447, 106, 'ui_paper', 3, seed=5, fleck=.002); d = ImageDraw.Draw(s); d.rectangle([3, 3, 443, 102], outline=C('gold', 2)); d.rectangle([5, 5, 441, 100], outline=C('sand', 4)); drop(im, s, 154, 6, 110, 2, 3)
    for k in range(1, 5): rect(im, 154 + 6 + k * 87, 13, 1, 91, C('sand', 4))
    for cx, cy, fx, fy in ((154, 6, 1, 1), (600, 6, -1, 1), (154, 111, 1, -1), (600, 111, -1, -1)): corner(im, cx, cy, fx, fy, 11)
    tray(im, 4, 180, 601, 96, 'wood', 'cloth_navy', 6); foot_shade(im); keep(im, 'grading')
def loupe():
    """A brass magnifier: the glass is left almost clear."""
    o = new(w=74, h=74); d = ImageDraw.Draw(o); d.line([(46, 46), (70, 70)], fill=INK, width=9); d.line([(46, 46), (70, 70)], fill=C('wood_dark', 2), width=7); d.line([(47, 44), (69, 66)], fill=C('wood_dark', 4), width=2); d.line([(44, 44), (51, 51)], fill=C('brass', 3), width=9)
    d.ellipse([0, 0, 54, 54], fill=INK); d.ellipse([1, 1, 53, 53], fill=C('brass', 3)); d.arc([2, 2, 52, 52], 160, 300, fill=C('brass', 5), width=2); d.arc([2, 2, 52, 52], 340, 110, fill=C('brass', 1), width=2); d.ellipse([5, 5, 49, 49], fill=INK); d.ellipse([6, 6, 48, 48], fill=(214, 236, 255, 26))
    for k in range(9): rect(o, 14 + k, 24 - k, 2, 1, (255, 255, 255, 120)); rect(o, 19 + k // 2, 27 - k // 2, 2, 1, (255, 255, 255, 70))
    return o
def lamp():
    """A banker's lamp: green glass on a brass stem."""
    o = new(w=62, h=58); d = ImageDraw.Draw(o); d.ellipse([16, 47, 46, 57], fill=INK); d.ellipse([17, 47, 45, 55], fill=C('brass', 2)); d.arc([19, 48, 43, 53], 180, 320, fill=C('brass', 5)); rect(o, 28, 14, 6, 36, INK); rect(o, 29, 14, 4, 36, C('brass', 3)); rect(o, 29, 14, 1, 36, C('brass', 5))
    d.polygon([(4, 20), (12, 4), (50, 4), (58, 20)], fill=INK); d.polygon([(6, 19), (13, 5), (49, 5), (56, 19)], fill=C('cloth_green', 2)); d.polygon([(8, 17), (14, 6), (30, 6), (26, 17)], fill=C('cloth_green', 3)); d.line([(14, 6), (48, 6)], fill=C('cloth_green', 4)); rect(o, 5, 19, 52, 2, C('brass', 4)); rect(o, 9, 21, 44, 1, C('light_warm', 1)); rect(o, 27, 0, 8, 5, INK); rect(o, 28, 1, 6, 3, C('brass', 4)); return o


# ================================================================ repairs: a pad for the card in hand and three trays it passes through
def repairs():
    im = page('wood_dark', 1, 23, 34); lights(im, 66, 90, [230, 170, 120], 13, .9); drop(im, mat(122, 168, 'cloth_green', 1), 6, 6, 110, 2, 3); lights(im, 66, 90, [66, 46], 12, 1.0)
    for k, r in enumerate(('cloth_red', 'cloth_navy', 'cloth_green')):
        x = 134 + k * 158; tray(im, x, 14, 153, 92, 'wood', r, 5 + k); drop(im, plate(112, 13), x + 20, 7, 100, 1, 1)
        if k < 2: d = ImageDraw.Draw(im); d.polygon([(x + 151, 54), (x + 160, 60), (x + 151, 66)], fill=C('brass', 4), outline=INK)
    foot_shade(im); keep(im, 'repairs')


# ================================================================ the Card Gallery: gold frames on a damask wall
def damask(w, h, ramp='cloth_green', base=0):
    o = new(C(ramp, base), w, h); c2 = C(ramp, base + 1)
    for gy in range(-1, h // 24 + 2):
        for gx in range(-1, w // 28 + 2):
            cx = gx * 28 + (14 if gy % 2 else 0); cy = gy * 24
            for (a, b, l) in ((0, -8, 1), (-1, -7, 3), (-2, -6, 2), (1, -6, 2), (-4, -4, 3), (2, -4, 3), (-6, -2, 4), (3, -2, 4), (-7, 0, 5), (3, 0, 5), (-1, -1, 3), (-1, 1, 3), (-6, 2, 4), (3, 2, 4), (-4, 4, 3), (2, 4, 3), (-2, 6, 2), (1, 6, 2), (-1, 7, 3), (0, 8, 1)): rect(o, cx + a, cy + b, l, 1, c2)
    return o
def parquet(w, h, ramp='wood', base=2):
    o = new(C(ramp, base), w, h)
    for y in range(0, h, 8):
        for x in range(-16, w, 32):
            xx = x + (16 if (y // 8) % 2 else 0); rect(o, xx, y, 32, 1, C(ramp, base + 1)); rect(o, xx, y + 7, 32, 1, C(ramp, base - 2)); rect(o, xx, y, 1, 8, C(ramp, base - 1)); rect(o, xx + 6, y + 3, 14, 1, C(ramp, base - 1)); rect(o, xx + 18, y + 5, 8, 1, C(ramp, base + 1))
    return o
def gallery():
    im = new(C('cloth_green', 0), W, H); over(im, damask(W, 152), 0, 0); board(im, -2, 0, W + 4, 7, 'wood_dark', 3, 4); [shade(im, 0, 7 + k, W, 1, 90 - k * 18) for k in range(5)]
    for x in (76, 230, 382, 534): lights(im, x, 60, [90, 60], 9, 1.0)
    board(im, -2, 150, W + 4, 11, 'wood_dark', 2, 5); over(im, parquet(W, 26), 0, 161); [shade(im, 0, 161 + k, W, 1, 90 - k * 16) for k in range(6)]; rect(im, 0, 178, W, H, INK); over(im, wood(W, H - 178, 8, 34, 'wood_dark', 1), 0, 179)
    tray(im, 4, 181, 440, 95, 'wood', 'cloth_red', 6); foot_shade(im); keep(im, 'gallery')
def frame(ramp='gold', inner=None):
    """A picture frame for one small card: 52 x 64, the card at (6, 6)."""
    o = new(w=52, h=64); rect(o, 0, 0, 52, 64, INK); rect(o, 1, 1, 50, 62, C(ramp, 3)); line(o, 1, 1, 50, ramp, 5); rect(o, 1, 1, 1, 62, C(ramp, 4)); line(o, 1, 62, 50, ramp, 1); rect(o, 50, 1, 1, 62, C(ramp, 2)); rect(o, 3, 3, 46, 58, C(ramp, 2)); rect(o, 4, 4, 44, 56, C(ramp, 4)); rect(o, 5, 5, 42, 54, INK); rect(o, 6, 6, 40, 52, inner or C('ink', 1))
    for cx in (1, 46):
        for cy in (1, 58): rect(o, cx, cy, 5, 5, C(ramp, 4)); rect(o, cx + 1, cy + 1, 3, 3, C(ramp, 5)); rect(o, cx + 2, cy + 2, 1, 1, C(ramp, 1))
    if inner: [rect(o, 6 + (x * 5) % 40, 6 + x, 2, 1, C('ink', 2)) for x in range(0, 52, 3)]
    return o


# ================================================================ the Window Display, seen from the street
def bricks(w, h, ramp='clay', base=2, seed=3):
    r = random.Random(seed); o = new(C(ramp, max(0, base - 2)), w, h)
    for y in range(0, h, 7):
        x = -(8 if (y // 7) % 2 else 0) - 2
        while x < w: i = base + (1 if r.random() < .16 else (-1 if r.random() < .14 else 0)); rect(o, x + 1, y, 14, 6, C(ramp, i)); rect(o, x + 1, y, 14, 1, C(ramp, min(5, i + 1))); rect(o, x + 1, y + 5, 14, 1, C(ramp, max(0, i - 1))); x += 15
    return o
def window():
    im = new(INK, W, H); over(im, bricks(W, 172, 'clay', 2, 7), 0, 0); [shade(im, 0, k, W, 1, 80 - k * 10) for k in range(8)]
    over(im, wood(W, 14, 5, 14, 'stone', 3), 0, 166); rect(im, 0, 166, W, 14, C('stone', 3)); [rect(im, x, 166, 1, 14, C('stone', 1)) for x in range(20, W, 46)]; line(im, 0, 166, W, 'stone', 5); rect(im, 0, 180, W, H, INK); over(im, wood(W, H - 181, 8, 34, 'wood_dark', 1), 0, 181)
    fr = new(w=424, h=168); board(fr, 0, 0, 424, 168, 'wood', 2, 3); rect(fr, 9, 9, 406, 146, INK); rect(fr, 10, 10, 404, 144, C('ui_walnut', 1)); over(fr, wood(404, 40, 8, 13, 'wood', 1), 10, 114)
    for k in range(10): shade(fr, 10, 10 + k, 404, 1, 100 - k * 10)
    for cx in (80, 212, 344): lights(fr, cx, 84, [66, 46, 28], 22, 1.1, (255, 214, 140))
    for sx, sgn in ((10, 1), (384, -1)): curtain(fr, sx, 10, 30, 104, 'cloth_teal', 3 + sgn); rect(fr, sx, 60, 30, 3, C('gold', 3)); rect(fr, sx, 63, 30, 1, C('gold', 1))
    valance(fr, 10, 10, 404, 'cloth_teal', 8, 11); board(fr, 4, 154, 416, 12, 'wood', 3, 9); drop(im, fr, 6, 0, 120, 3, 3)
    tray(im, 4, 181, 601, 95, 'wood', 'cloth_teal', 6); foot_shade(im); keep(im, 'window')


# ================================================================ the Cellar: shelves of boxes behind a stone arch
def flags(w, h, ramp='stone', base=1, seed=4, bw=26, bh=15):
    r = random.Random(seed); o = new(C(ramp, 0), w, h)
    for y in range(0, h, bh):
        x = -r.randint(0, bw)
        while x < w:
            L = r.randint(bw - 7, bw + 9); i = base + (1 if r.random() < .22 else 0); rect(o, x + 1, y + 1, L - 1, bh - 1, C(ramp, i)); rect(o, x + 1, y + 1, L - 1, 1, C(ramp, i + 1)); rect(o, x + 1, y + 1, 1, bh - 2, C(ramp, i + 1)); rect(o, x + 1, y + bh - 1, L - 1, 1, C(ramp, max(0, i - 1)))
            if r.random() < .35: rect(o, x + r.randint(4, max(5, L - 8)), y + r.randint(4, bh - 5), 4, 1, C(ramp, max(0, i - 1)))
            x += L
    return o
def cellar():
    im = new(INK, W, H); over(im, flags(W, HF, 'stone', 1, 6), 0, 0); shade(im, 0, 0, W, HF, 70, (18, 10, 40)); lights(im, 74, 60, [250, 180, 120, 76], 13, .9, (255, 176, 84)); lights(im, 420, 110, [260, 180], 7, .7, (255, 176, 84))
    drop(im, mat(136, 168, 'cloth_purple', 1), 6, 6, 120, 2, 3)
    board(im, 152, 4, 453, 166, 'wood_dark', 2, 4)
    for r in range(2): y = 9 + r * 80; hole(im, 157, y, 443, 72, 'ui_walnut', 1); board(im, 155, y + 71, 447, 8, 'wood_dark', 3, 6 + r)
    over(im, flags(W, 12, 'stone', 2, 9, 40, 12), 0, 168); tray(im, 4, 181, 601, 95, 'wood', 'cloth_purple', 6); foot_shade(im); keep(im, 'cellar')


# ================================================================ the Bargain Bin: a slatted crate on straw, a tray of what could go in it
def straw(im, x, y, w, h, n, seed=2):
    r = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(n): a, b = r.randint(x, x + w - 12), r.randint(y, y + h - 2); d.line([(a, b), (a + r.randint(5, 12), b + r.randint(-3, 3))], fill=C('straw', r.choice([1, 2, 3, 3, 4])))
def bin_():
    im = page('wood_dark', 1, 31, 34); lights(im, 160, 130, [260, 190, 120], 12, .8)
    c = new(w=304, h=236); over(c, wood(304, 236, 4, 26, 'wood', 2), 0, 0); rect(c, 12, 12, 280, 212, INK); rect(c, 13, 13, 278, 210, C('ui_walnut', 0)); straw(c, 14, 150, 276, 72, 260); [shade(c, 13, 13 + k, 278, 1, 130 - k * 16, (10, 4, 10)) for k in range(8)]
    for x, y, w, h in ((0, 0, 304, 13), (0, 223, 304, 13), (0, 0, 13, 236), (291, 0, 13, 236)): board(c, x, y, w, h, 'wood', 3, w + h, h > w)
    for cx in (4, 296):
        for cy in (4, 228): rect(c, cx, cy, 4, 4, INK); rect(c, cx, cy, 3, 3, C('iron', 4))
    drop(im, c, 5, 36, 120, 3, 4); tray(im, 316, 36, 289, 236, 'wood', 'cloth_green', 6)
    b = new(w=250, h=26); d = ImageDraw.Draw(b)                       # the banner over the crate
    for pts, i in (([(0, 5), (26, 5), (26, 25), (0, 25), (8, 15)], 0), ([(249, 5), (223, 5), (223, 25), (249, 25), (241, 15)], 0), ([(18, 0), (231, 0), (231, 20), (18, 20)], 2)): d.polygon(pts, fill=C('cloth_red', i), outline=INK)
    line(b, 19, 1, 212, 'cloth_red', 4); rect(b, 21, 3, 207, 1, C('gold', 4)); rect(b, 21, 17, 207, 1, C('gold', 2)); drop(im, b, 32, 6, 110, 1, 3); foot_shade(im); keep(im, 'bin')


# ================================================================ the Trade-in Counter: four places at a counter, a seller at each
def tradein():
    im = new(INK, W, H); over(im, wood(W, 74, 5, 74, 'cloth_brown', 2), 0, 0); rect(im, 0, 0, W, 74, C('ui_paper', 1)); [rect(im, x, 0, 18, 74, C('ui_paper', 2)) for x in range(0, W, 36)]; [shade(im, 0, k, W, 1, 90 - k * 12) for k in range(8)]
    lights(im, 304, 40, [330, 240], 7, .4); board(im, -2, 60, W + 4, 10, 'wood', 3, 4); over(im, wood(W, H - 70, 9, 36, 'wood_dark', 1), 0, 70); [shade(im, 0, 70 + k, W, 1, 110 - k * 18) for k in range(6)]
    for k in range(4):
        x = 6 + k * 150; o = new(w=146, h=200); board(o, 0, 0, 146, 200, 'wood', 1, 12 + k, True); rect(o, 6, 6, 134, 188, INK); over(o, velvet(132, 186, 'cloth_green', 0, 3 + k), 7, 7); [shade(o, 7, 7 + q, 132, 1, 80 - q * 16) for q in range(5)]; im.alpha_composite(o, (x, 74))
    for k in range(5): x = -1 + k * 150; board(im, x, 0, 8, HF, 'wood', 3, 20 + k, True)
    foot_shade(im); keep(im, 'tradein')


# ================================================================ the Deck Table: a felt table for eight elements
def decks():
    im = page('wood', 1, 41, 30); lights(im, 304, 130, [360, 260, 170], 10, .7); f = new(w=597, h=266); rect(f, 0, 0, 597, 266, INK); over(f, hide(597, 266, 'cloth_purple', 0, 8, 4, ('gold', 2), 5, .012)); drop(im, f, 6, 6, 110, 2, 3); foot_shade(im); keep(im, 'decks')


# ================================================================ the Snack Bar: a striped awning, a shelf of plates, a slate of prices
def awning(im, x, y, w, h=30, ramp='cloth_red'):
    n = 0
    for k in range(0, w, 19):
        r = ramp if n % 2 == 0 else 'cloth_white'; wd = min(19, w - k); rect(im, x + k, y, wd, h - 7, C(r, 2 if n % 2 == 0 else 4)); rect(im, x + k, y, 2, h - 7, C(r, 3 if n % 2 == 0 else 4)); rect(im, x + k + wd - 1, y, 1, h - 7, C(r, 1 if n % 2 == 0 else 2))
        for q in range(8): z = [0, 0, 0, 1, 1, 2, 4, 6][q]; rect(im, x + k + z, y + h - 8 + q, wd - 2 * z, 1, C(r, 2 if n % 2 == 0 else 3)); rect(im, x + k + z - (1 if z else 0), y + h - 8 + q, 1, 1, INK); rect(im, x + k + wd - z, y + h - 8 + q, 1, 1, INK)
        n += 1
    [shade(im, x, y + k, w, 1, 60 - k * 10) for k in range(5)]
def snacks():
    im = new(INK, W, H); over(im, wood(W, H, 6, 26, 'wood', 1), 0, 0); lights(im, 200, 110, [300, 220, 140], 12, .7)
    for r in range(3): y = 42 + r * 46; hole(im, 10, y, 380, 38, 'ui_walnut', 1); board(im, 6, y + 37, 388, 8, 'wood_light', 1, 6 + r)
    for x in (5, 390): board(im, x, 34, 7, 148, 'wood_light', 1, 4, True)
    slate(im, 402, 38, 202, 142); awning(im, -3, 0, W + 6, 34); rect(im, 0, 184, W, H, INK); over(im, wood(W, H - 185, 7, 30, 'wood_light', 0), 0, 185); line(im, 0, 185, W, 'wood_light', 2); foot_shade(im); keep(im, 'snacks')


# ================================================================ the Vending Machine, from the front
def vending():
    im = new(INK, W, H); over(im, flags(W, HF, 'ui_slate', 1, 5, 34, 17), 0, 0); lights(im, 160, 110, [260, 190, 130], 13, .9, (150, 200, 255))
    m = new(w=306, h=268); d = ImageDraw.Draw(m); d.rounded_rectangle([0, 0, 305, 267], 6, fill=INK); d.rounded_rectangle([1, 1, 304, 266], 5, fill=C('cloth_blue', 1)); rect(m, 4, 1, 298, 2, C('cloth_blue', 4)); rect(m, 1, 5, 2, 256, C('cloth_blue', 3)); rect(m, 300, 5, 4, 256, C('cloth_blue', 0)); rect(m, 4, 262, 298, 4, C('cloth_blue', 0))
    rect(m, 8, 8, 236, 26, INK); rect(m, 9, 9, 234, 24, C('cloth_blue', 2)); line(m, 9, 9, 234, 'cloth_blue', 4)
    rect(m, 8, 38, 236, 188, INK); rect(m, 9, 39, 234, 186, C('cloth_navy', 0))
    for r in range(3):
        y = 39 + r * 62; rect(m, 9, y + 56, 234, 6, INK); rect(m, 9, y + 56, 234, 5, C('steel', 3)); line(m, 9, y + 56, 234, 'steel', 5); [shade(m, 9, y + k, 234, 1, 90 - k * 18) for k in range(5)]
        for c in range(4):
            x = 9 + c * 58
            for k in range(6): d.arc([x + 7 + k * 8, y + 38, x + 17 + k * 8, y + 54], 200, 20, fill=C('steel', 2)); d.arc([x + 7 + k * 8, y + 38, x + 17 + k * 8, y + 54], 20, 200, fill=C('steel', 1))
    gl = new(w=306, h=268); g = ImageDraw.Draw(gl)
    for a, wd in ((30, 16), (58, 5)): g.polygon([(a, 224), (a + wd, 224), (a + wd + 74, 40), (a + 74, 40)], fill=(170, 205, 255, 15))
    m.alpha_composite(gl); d = ImageDraw.Draw(m)
    d.rounded_rectangle([8, 232, 243, 260], 3, fill=INK); rect(m, 10, 234, 232, 24, C('ink', 1)); rect(m, 10, 234, 232, 10, C('steel', 1)); line(m, 10, 234, 232, 'steel', 3)
    rect(m, 250, 8, 46, 252, INK); rect(m, 251, 9, 44, 250, C('steel', 2)); rect(m, 251, 9, 44, 1, C('steel', 5)); rect(m, 251, 9, 1, 250, C('steel', 4)); rect(m, 294, 9, 1, 250, C('steel', 1))
    for r in range(4):
        for c in range(3): x, y = 258 + c * 11, 60 + r * 11; rect(m, x, y, 9, 9, INK); rect(m, x + 1, y + 1, 7, 7, C('ui_paper', 2)); line(m, x + 1, y + 1, 7, 'ui_paper', 4)
    rect(m, 262, 116, 22, 26, INK); rect(m, 263, 117, 20, 24, C('steel', 1)); rect(m, 272, 121, 2, 15, INK); rect(m, 258, 152, 30, 20, INK); rect(m, 259, 153, 28, 18, C('brass', 3)); line(m, 259, 153, 28, 'brass', 5); rect(m, 263, 160, 20, 3, INK)
    drop(im, m, 8, 5, 130, 4, 4); foot_shade(im); keep(im, 'vending')
def boosters():
    """Booster packs: foil, crimped at both ends, a medallion on the front. 40 x 54."""
    out = {}
    for n, r in (('red', 'cloth_red'), ('blue', 'cloth_blue'), ('green', 'cloth_green'), ('violet', 'cloth_purple'), ('gold', 'gold')):
        o = new(w=40, h=54); d = ImageDraw.Draw(o); rect(o, 0, 0, 40, 54, INK); b = 2 if r != 'gold' else 3; rect(o, 1, 1, 38, 52, C(r, b)); d.polygon([(1, 8), (20, 8), (4, 46), (1, 46)], fill=C(r, b + 1)); rect(o, 34, 8, 5, 38, C(r, b - 1)); rect(o, 1, 8, 2, 38, C(r, min(4, b + 2)))
        for y in (1, 46):
            for x in range(1, 39, 2): rect(o, x, y, 1, 7, C(r, b + 1)); rect(o, x + 1, y, 1, 7, C(r, b - 1))
            rect(o, 1, y + (6 if y == 1 else 0), 38, 1, INK)
        d.ellipse([9, 15, 30, 36], fill=INK); d.ellipse([10, 16, 29, 35], fill=C('gold', 3)); d.arc([11, 17, 28, 34], 150, 300, fill=C('gold', 5), width=2); d.ellipse([13, 19, 26, 32], fill=C(r if r != 'gold' else 'cloth_red', 1)); d.polygon([(19, 20), (20, 20), (22, 24), (26, 25), (22, 27), (20, 31), (19, 31), (17, 27), (13, 25), (17, 24)], fill=C('gold', 5)); rect(o, 6, 39, 28, 4, INK); rect(o, 7, 40, 26, 2, C('ui_paper', 3))
        for x in range(0, 40, 3): o.putpixel((x, 0), T); o.putpixel((x, 53), T)
        out['pack_' + n] = o
    return out


# ================================================================ the Goods Rack: four bays of a shop shelf
def rack():
    im = new(INK, W, H); over(im, wood(W, H, 6, 24, 'wood_dark', 1), 0, 0); lights(im, 304, 90, [380, 280, 180], 10, .6); board(im, 2, 2, 605, 272, 'wood', 2, 5)
    for r in range(2):
        for c in range(2):
            x, y = 9 + c * 300, 9 + r * 132; hole(im, x, y, 291, 90, 'ui_walnut', 1); lights(im, x + 146, y + 40, [120, 80], 6, .5); board(im, x - 2, y + 89, 295, 9, 'wood', 3, 7 + r + c); rect(im, x, y + 98, 291, 27, C('wood', 1)); line(im, x, y + 98, 291, 'ink', 0)
    foot_shade(im); keep(im, 'rack')


# ================================================================ the Typesetter's Desk: a steel forme with six beds, a proof beside it
def sets():
    im = page('wood_dark', 1, 51, 34); lights(im, 200, 90, [300, 220, 140], 12, .7)
    f = new(w=372, h=112); d = ImageDraw.Draw(f); d.rounded_rectangle([0, 0, 371, 111], 3, fill=INK); rect(f, 1, 1, 370, 110, C('steel', 2)); line(f, 1, 1, 370, 'steel', 5); rect(f, 1, 1, 1, 110, C('steel', 4)); line(f, 1, 110, 370, 'steel', 0); rect(f, 9, 9, 354, 94, INK); rect(f, 10, 10, 352, 92, C('steel', 0))
    for k in range(5): shade(f, 10, 10 + k, 352, 1, 90 - k * 18)
    for x in range(10, 362, 12): rect(f, x, 92, 11, 9, C('steel', 1)); line(f, x, 92, 11, 'steel', 3)
    for cx in (3, 365):
        for cy in (3, 105): rect(f, cx, cy, 4, 4, INK); rect(f, cx, cy, 3, 3, C('steel', 5))
    drop(im, f, 6, 6, 120, 3, 4); tray(im, 4, 181, 601, 95, 'wood', 'cloth_brown', 6); foot_shade(im); keep(im, 'sets')


# ================================================================ the Study Shelves: a bookcase with room for sixteen
def library():
    im = page('wood_dark', 1, 61, 30); board(im, 0, 0, W, 186, 'wood', 2, 5)
    for r in range(2): y = 6 + r * 90; hole(im, 7, y, 595, 80, 'ui_walnut', 0); lights(im, 304, y + 40, [320, 220], 8, .2); board(im, 3, y + 79, 603, 9, 'wood', 3, 7 + r)
    for x in (0, 602): board(im, x, 0, 7, 186, 'wood', 3, 8, True)
    for k in range(5): shade(im, 0, 186 + k, W, 1, 90 - k * 17)
    lights(im, 304, 240, [330, 230], 10, .35); foot_shade(im); keep(im, 'library')


# ================================================================ the Play Tables: a panelled wall, and a board for the tournaments
def tables():
    im = page('wood_dark', 1, 71, 34, True); lights(im, 304, 70, [360, 260, 170], 11, .6); board(im, -2, 0, W + 4, 6, 'wood', 3, 3); corkboard(im, 3, 156, 603, 120, 9); foot_shade(im); keep(im, 'tables')


def goods():
    """What the Goods Rack sells, as it stands on a shelf: a box of sleeves, a binder, a rolled playmat."""
    out = {}; o = new(w=38, h=46); d = ImageDraw.Draw(o)                  # sleeves: an open box with the sleeves standing in it
    for k, (r, i) in enumerate((('cloth_blue', 1), ('cloth_blue', 2), ('cloth_blue', 3))): rect(o, 5 + k * 3, 1 + k * 2, 24, 22, INK); rect(o, 6 + k * 3, 2 + k * 2, 22, 20, C(r, i)); rect(o, 6 + k * 3, 2 + k * 2, 22, 1, C(r, i + 1))
    rect(o, 1, 15, 36, 31, INK); rect(o, 2, 16, 34, 29, C('cloth_blue', 2)); line(o, 2, 16, 34, 'cloth_blue', 4); rect(o, 32, 17, 4, 28, C('cloth_blue', 1)); line(o, 2, 44, 34, 'cloth_blue', 0); rect(o, 6, 21, 25, 17, INK); rect(o, 7, 22, 23, 15, C('ui_paper', 3)); rect(o, 9, 24, 7, 10, C('cloth_red', 2)); rect(o, 10, 25, 5, 4, C('gold', 4)); rect(o, 13, 26, 7, 10, C('cloth_green', 2)); rect(o, 14, 27, 5, 4, C('ice', 3)); [rect(o, 22, 25 + k * 3, 6, 1, C('ui_paper', 0)) for k in range(3)]
    out['g_sleeves'] = o; o = new(w=38, h=48); d = ImageDraw.Draw(o)       # a binder, standing: spine at the left, a brass clasp
    rect(o, 1, 1, 36, 46, INK); rect(o, 32, 4, 4, 40, C('ui_paper', 3)); [rect(o, 32, y, 4, 1, C('ui_paper', 0)) for y in range(5, 44, 3)]; rect(o, 2, 2, 31, 44, C('cloth_purple', 2)); line(o, 2, 2, 31, 'cloth_purple', 4); rect(o, 2, 2, 7, 44, C('cloth_purple', 1)); rect(o, 9, 2, 1, 44, INK); rect(o, 3, 8, 5, 2, C('gold', 4)); rect(o, 3, 38, 5, 2, C('gold', 4)); d.rectangle([12, 6, 29, 41], outline=C('gold', 3)); d.ellipse([15, 17, 26, 28], fill=C('gold', 3), outline=INK); d.ellipse([18, 20, 23, 25], fill=C('cloth_purple', 1)); rect(o, 29, 21, 7, 5, INK); rect(o, 30, 22, 5, 3, C('brass', 4)); line(o, 2, 45, 31, 'cloth_purple', 0)
    out['g_binder'] = o; o = new(w=46, h=48); d = ImageDraw.Draw(o)        # a playmat, hung over a rod: a printed field with a stitched edge
    rect(o, 0, 1, 46, 5, INK); rect(o, 1, 2, 44, 3, C('wood', 3)); line(o, 1, 2, 44, 'wood', 5); rect(o, 3, 5, 40, 42, INK); rect(o, 4, 6, 38, 40, C('cloth_green', 1)); rect(o, 6, 8, 34, 36, C('cloth_blue', 2)); d.polygon([(6, 44), (6, 32), (16, 20), (24, 30), (31, 23), (39, 33), (39, 44)], fill=C('leaf_dark', 3)); d.polygon([(6, 44), (6, 38), (20, 32), (39, 39), (39, 44)], fill=C('leaf', 3)); d.ellipse([28, 11, 35, 18], fill=C('gold', 4)); rect(o, 9, 12, 9, 2, C('foam', 1)); rect(o, 12, 10, 8, 2, C('foam', 2)); [rect(o, x, 45, 2, 1, C('gold', 3)) for x in range(5, 41, 4)]; [rect(o, x, 6, 2, 1, C('gold', 3)) for x in range(5, 41, 4)]
    for k in range(3): shade(o, 4, 6 + k, 38, 1, 60 - k * 18)
    out['g_playmat'] = o; return out
def easel_small():
    o = new(w=40, h=22); d = ImageDraw.Draw(o); d.line([(8, 0), (3, 21)], fill=INK, width=4); d.line([(32, 0), (37, 21)], fill=INK, width=4); d.line([(8, 0), (3, 21)], fill=C('brass', 3), width=2); d.line([(32, 0), (37, 21)], fill=C('brass', 2), width=2); rect(o, 2, 5, 36, 5, INK); rect(o, 3, 6, 34, 3, C('brass', 4)); line(o, 3, 6, 34, 'brass', 5); return o


def dish():
    o = new(w=22, h=6); d = ImageDraw.Draw(o); d.ellipse([0, 0, 21, 5], fill=INK); d.ellipse([1, 0, 20, 4], fill=C('ui_paper', 1)); d.ellipse([4, 1, 17, 3], fill=C('ui_paper', 3)); line(o, 5, 0, 12, 'ui_paper', 4); return o


def pieces():
    P = PIECES; P['env'] = envelope(); P['quill'] = quill(); P['gavel'] = gavel(); P['loupe'] = loupe(); P['lamp'] = lamp(); P['frame_gold'] = frame(); P['frame_empty'] = frame('wood', C('ink', 1)); P.update(boosters()); P.update(goods()); P['stand'] = easel_small(); P['dish'] = dish()
    for n, r in (('red', 'cloth_red'), ('green', 'cloth_green'), ('blue', 'cloth_blue'), ('gold', 'gold'), ('gray', 'stone')): P['wax_' + n] = wax(r)
    for n, r, up in (('up', 'cloth_green', 1), ('down', 'cloth_red', 0)):      # buyers want it more than usual; they are tired of it
        o = new(w=10, h=10); q = [(4, 0), (5, 0), (9, 5), (6, 5), (6, 9), (3, 9), (3, 5), (0, 5)]; ImageDraw.Draw(o).polygon([(a, b if up else 9 - b) for a, b in q], fill=C(r, 3), outline=INK); P[n] = o
    P['stamp'] = stamp(); P['postmark'] = postmark(); P['plate'] = plate(24, 13)
    for n, r, b in (('green', 'cloth_green', 1), ('navy', 'cloth_navy', 1), ('wine', 'cloth_red', 1), ('violet', 'cloth_purple', 1)): P['mat_' + n] = mat(48, 60, r, b)
    pack_pieces()


def pack_pieces():
    """All the loose pieces into one sheet, tallest first."""
    names = sorted(PIECES, key=lambda n: (-PIECES[n].height, n)); SW = 512; x = y = row = 0; at = {}
    for n in names:
        p = PIECES[n]
        if x + p.width > SW: x = 0; y += row + 1; row = 0
        at[n] = [x, y, p.width, p.height]; x += p.width + 1; row = max(row, p.height)
    sh = new(w=SW, h=y + row)
    for n in names: sh.paste(PIECES[n], (at[n][0], at[n][1]))
    sh.save(OUT + 'desk280.png'); json.dump(at, open(ROOT + 'data/desk280.json', 'w'), separators=(',', ':'))
    if os.environ.get('PREVIEW'): b = new((118, 108, 128, 255), sh.width, sh.height); b.alpha_composite(sh); b.convert('RGB').resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(os.environ['PREVIEW'] + '/pieces.png')
    print('pieces', len(at), sh.size)


PAGES = {'letters': letters, 'auction': auction, 'grading': grading, 'repairs': repairs, 'gallery': gallery, 'window': window, 'cellar': cellar, 'bin': bin_, 'tradein': tradein, 'decks': decks, 'snacks': snacks, 'vending': vending, 'rack': rack, 'sets': sets, 'library': library, 'tables': tables, 'pieces': pieces}
if __name__ == '__main__':
    for nm in (sys.argv[1:] or PAGES): PAGES[nm]()
