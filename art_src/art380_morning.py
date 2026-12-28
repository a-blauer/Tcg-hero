# 1.26.0: the page of the morning window (src/morning_window.gd): breakfast on the kitchen table, seen from above, with the light of the window lying over it.
# The game lays the papers on it: the list at the left ends above the cloth, and nothing is ever laid on the plate.
#   python3 art380_morning.py          paints assets/ui/desk_morning.png. PREVIEW=<folder> writes a copy there, twice the size
from art280_desks import *


def disc(im, cx, cy, r, c, ry=None): ry = r if ry is None else ry; ImageDraw.Draw(im).ellipse([cx - r, cy - ry, cx + r, cy + ry], fill=c)
def ringed(im, cx, cy, r, c, edge=INK): disc(im, cx, cy, r, edge); disc(im, cx, cy, r - 1, c)


def cloth(w, h, ramp='cloth_blue', cell=11):
    """A checked cloth with a hem and a fringe at both ends."""
    o = new(w=w, h=h); rect(o, 4, 0, w - 8, h, INK)
    for y in range(1, h - 1):
        for x in range(5, w - 5):
            a, b = ((x - 5) // cell) % 2, ((y - 1) // cell) % 2; k = a + b; px = C('cloth_white', 3) if k == 0 else C(ramp, 3 if k == 1 else 2)
            if k == 1 and (x + y) % 2 == 0: px = C(ramp, 4)
            o.putpixel((x, y), px)
    rect(o, 5, 1, w - 10, 1, C('cloth_white', 4)); rect(o, 5, h - 2, w - 10, 1, C(ramp, 1)); rect(o, 5, h - 3, w - 10, 1, C(ramp, 2))
    for y in range(1, h - 1, 3):
        for x0, s in ((0, 1), (w - 5, 1)): rect(o, x0, y, 5, 2, INK); rect(o, x0 + (1 if x0 == 0 else 0), y, 4, 1, C('cloth_white', 3))
    return o


def plate_food():
    o = new(w=74, h=74); c = 36; disc(o, c, c, 36, INK); disc(o, c, c, 35, C('ui_paper', 4)); disc(o, c, c, 33, C('ui_paper', 3)); ImageDraw.Draw(o).arc([3, 3, 69, 69], 160, 300, fill=C('cloth_white', 4), width=2)
    disc(o, c, c, 30, C('cloth_blue', 2)); disc(o, c, c, 29, C('ui_paper', 3)); disc(o, c, c, 25, C('ui_paper', 2)); disc(o, c + 1, c + 1, 24, C('ui_paper', 4))
    # toast: a slice with its crust, a pat of butter on it
    t = new(w=30, h=30); d = ImageDraw.Draw(t); d.rounded_rectangle([1, 4, 27, 28], 4, fill=INK); d.ellipse([0, 0, 16, 13], fill=INK); d.ellipse([12, 0, 28, 13], fill=INK)
    d.rounded_rectangle([2, 5, 26, 27], 3, fill=C('wood', 3)); d.ellipse([1, 1, 15, 12], fill=C('wood', 3)); d.ellipse([13, 1, 27, 12], fill=C('wood', 3)); d.rounded_rectangle([4, 6, 24, 25], 3, fill=C('straw', 3)); d.ellipse([4, 3, 14, 11], fill=C('straw', 3)); d.ellipse([14, 3, 24, 11], fill=C('straw', 3))
    r = random.Random(3); [t.putpixel((r.randint(5, 23), r.randint(6, 24)), C('straw', r.choice([2, 4, 4]))) for _ in range(46)]
    d.polygon([(11, 11), (19, 9), (21, 16), (13, 18)], fill=C('gold', 3), outline=C('gold', 2)); rect(t, 13, 12, 5, 1, C('gold', 5))
    t = t.rotate(14, expand=True); drop(o, t, 8, 9, 70, 1, 2)
    # a fried egg, over the edge of the toast
    e = new(w=34, h=30); d = ImageDraw.Draw(e)
    for x, y, a, b in ((2, 5, 22, 25), (10, 2, 31, 22), (12, 9, 32, 28)): d.ellipse([x - 1, y - 1, x + a - 1 if False else a + 1, b + 1], fill=C('sand', 2))
    for x, y, a, b in ((2, 5, 22, 25), (10, 2, 31, 22), (12, 9, 32, 28)): d.ellipse([x, y, a, b], fill=C('cloth_white', 4))
    d.ellipse([11, 8, 24, 21], fill=C('gold', 2)); d.ellipse([11, 7, 23, 19], fill=C('gold', 4)); rect(e, 14, 10, 3, 2, C('gold', 5)); e.putpixel((13, 11), C('gold', 5)); drop(o, e, 31, 33, 70, 1, 2)
    for x, y in ((14, 50), (20, 56), (17, 47)): rect(o, x, y, 2, 1, C('leaf', 3)); rect(o, x, y + 1, 1, 1, C('leaf', 2))      # a little chopped green
    return o


def mug():
    o = new(w=50, h=40); d = ImageDraw.Draw(o); d.rounded_rectangle([30, 13, 48, 26], 5, fill=INK); d.rounded_rectangle([31, 14, 47, 25], 5, fill=C('cloth_red', 3)); d.rounded_rectangle([34, 17, 44, 22], 3, fill=INK); d.rounded_rectangle([35, 18, 43, 21], 2, fill=T); rect(o, 34, 14, 10, 1, C('cloth_red', 4))
    ringed(o, 19, 19, 19, C('cloth_red', 3)); d.arc([1, 1, 37, 37], 170, 300, fill=C('cloth_red', 4), width=2); d.arc([1, 1, 37, 37], 10, 110, fill=C('cloth_red', 1), width=2); ringed(o, 19, 19, 15, C('wood', 2)); disc(o, 19, 20, 13, C('wood', 3)); d.arc([8, 8, 30, 30], 190, 260, fill=C('wood', 5), width=2); rect(o, 12, 14, 3, 1, C('straw', 4))
    return o


def bowl():
    o = new(w=36, h=36); ringed(o, 17, 17, 17, C('cloth_white', 3)); ImageDraw.Draw(o).arc([1, 1, 33, 33], 160, 300, fill=C('cloth_white', 4), width=2); disc(o, 17, 17, 13, C('cloth_white', 1)); r = random.Random(8)
    pts = [(9, 12), (15, 8), (22, 9), (26, 15), (25, 22), (19, 26), (12, 25), (8, 19), (14, 15), (20, 16), (17, 21)]
    for i, (x, y) in enumerate(pts): k = ['cloth_red', 'cloth_red', 'cloth_purple'][i % 3]; disc(o, x, y, 4, INK); disc(o, x, y, 3, C(k, 3)); rect(o, x - 2, y - 2, 2, 1, C(k, 5))
    return o


def fork():
    o = new(w=9, h=52); d = ImageDraw.Draw(o); rect(o, 3, 18, 3, 33, INK); rect(o, 4, 18, 1, 32, C('steel', 4)); d.rounded_rectangle([0, 9, 8, 20], 3, fill=INK); rect(o, 1, 10, 7, 8, C('steel', 3)); rect(o, 1, 10, 1, 8, C('steel', 5))
    for x in (0, 3, 6): rect(o, x, 0, 3, 11, INK); rect(o, x + 1, 1, 1, 10, C('steel', 4))
    rect(o, 2, 40, 5, 12, INK); rect(o, 3, 41, 3, 10, C('steel', 3)); rect(o, 3, 41, 1, 10, C('steel', 5)); return o
def knife():
    o = new(w=8, h=52); d = ImageDraw.Draw(o); d.polygon([(1, 2), (4, 0), (7, 5), (7, 30), (1, 30)], fill=INK); rect(o, 2, 3, 4, 27, C('steel', 4)); rect(o, 2, 3, 1, 27, C('steel', 5)); rect(o, 5, 4, 1, 26, C('steel', 2)); rect(o, 1, 30, 6, 22, INK); rect(o, 2, 31, 4, 20, C('wood_dark', 3)); rect(o, 2, 31, 1, 20, C('wood_dark', 5)); return o


def morning():
    im = wood(W, H, 381, 34, 'wood', 2); over(im, new((24, 12, 30, 40), W, H), 0, 0)
    # the window's light: two panes by two, thrown slantwise over the table, a little brighter toward the window
    for grow, a in ((3, 16), (0, 30)):
        o = new(w=W, h=H); d = ImageDraw.Draw(o)
        for c in range(2):
            for r in range(2):
                x = 300 + c * 138 - r * 62; y = 12 + r * 140; g = grow; d.polygon([(x - g, y - g), (x + 126 + g, y - g), (x + 126 - 56 + g, y + 128 + g), (x - 56 - g, y + 128 + g)], fill=(255, 226, 158, a))
        over(im, o)
    lights(im, 330, 90, [330, 240, 160], 8, .8, (255, 214, 150))
    drop(im, cloth(236, 78), 6, 224, 110, 1, 3); drop(im, fork(), 14, 238, 100, 1, 2); drop(im, plate_food(), 27, 226, 120, 2, 3); drop(im, knife(), 107, 238, 100, 1, 2); drop(im, mug(), 126, 243, 120, 2, 3); drop(im, bowl(), 190, 246, 120, 2, 3)
    r = random.Random(9)
    for _ in range(9): x, y = r.randint(100, 122), r.randint(286, 298); rect(im, x, y, r.randint(1, 2), 1, C('straw', 3))
    foot_shade(im, 300); keep(im, 'morning')


if __name__ == '__main__': morning()
