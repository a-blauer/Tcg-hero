# 1.7.0: the drawing kit of the menus. Each screen of the hero's book is a real thing laid on a table (a card binder, a pack, a notice
# board, an album, a map), and the keys, tags and labels on it are cloth, leather, paper and brass. Everything is drawn at the game's own
# pixels (640 x 360) in the palette. No words are drawn here: the game writes them, in the same clear face as the cards.
import json, math, os, random
from PIL import Image, ImageDraw
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
PAL = json.load(open(ROOT + 'data/palette.json'))['ramps']


def C(r, i=0, a=255):
    h = r if r.startswith('#') else PAL[r][max(0, min(i, len(PAL[r]) - 1))]
    return tuple(int(h[k:k + 2], 16) for k in (1, 3, 5)) + (a,)


INK = C('ink', 0); T = (0, 0, 0, 0)
def new(c=T, w=640, h=360): return Image.new('RGBA', (w, h), c)
def rect(im, x, y, w, h, c):
    if w > 0 and h > 0: ImageDraw.Draw(im).rectangle([x, y, x + w - 1, y + h - 1], fill=c)
def over(im, o, x=0, y=0): im.alpha_composite(o, (max(0, int(x)), max(0, int(y))), (max(0, -int(x)), max(0, -int(y))))
def shade(im, x, y, w, h, a, col=(20, 12, 30)):
    if w > 0 and h > 0: over(im, Image.new('RGBA', (int(w), int(h)), col + (a,)), x, y)


def drop(im, sp, x, y, a=90, dx=2, dy=3):
    """Lay a thing down with its shadow."""
    s = Image.new('RGBA', sp.size, (16, 8, 20, a)); s.putalpha(sp.split()[3].point(lambda v: a if v > 90 else 0)); over(im, s, x + dx, y + dy); over(im, sp, x, y)


def dith(im, box, col, dens, seed=1):
    r = random.Random(seed); x0, y0, w, h = [int(v) for v in box]; px = im.load()
    for y in range(max(0, y0), min(im.height, y0 + h)):
        for x in range(max(0, x0), min(im.width, x0 + w)):
            if r.random() < dens and px[x, y][3] > 0: px[x, y] = col


def wood(w=640, h=360, seed=3, plank=30, ramp='wood_dark', base=1, vertical=False):
    """Planks: long broken grain, a knot here and there, nailed joints."""
    if vertical: return wood(h, w, seed, plank, ramp, base).transpose(Image.ROTATE_90)
    r = random.Random(seed); im = new(C(ramp, base), w, h); px = im.load(); y = 0
    while y < h:
        for g in range(plank // 4):
            gy = y + 3 + g * 4 + r.randint(-1, 1); x = r.randint(-40, 20)
            while x < w:
                L = r.randint(20, 110); c = C(ramp, base - 1) if r.random() < .55 else C(ramp, base + 1)
                for q in range(x, x + L):
                    yy = gy + (1 if (q // 23 + g) % 5 == 0 else 0)
                    if 0 <= q < w and y + 1 < yy < min(h, y + plank) - 2: px[q, yy] = c
                x += L + r.randint(14, 70)
        if r.random() < .8 and w > 60:
            kx = r.randint(20, w - 20); ky = y + plank // 2
            for a, b, c in ((5, 3, 0), (3, 2, 1), (1, 1, 0)): ImageDraw.Draw(im).ellipse([kx - a, ky - b, kx + a, ky + b], outline=C(ramp, c))
        if y + plank <= h: rect(im, 0, y + plank - 2, w, 1, C('ui_walnut', 1)); rect(im, 0, y + plank - 1, w, 1, C('ui_walnut', 0)); rect(im, 0, y, w, 1, C(ramp, base + 1))
        if w > 140:
            bx = r.randint(60, w - 60); rect(im, bx, y, 1, plank - 1, C('ui_walnut', 0)); rect(im, bx + 1, y, 1, plank - 1, C(ramp, base + 1))
            for nx in (bx - 5, bx + 5): rect(im, nx, y + 5, 2, 2, C('ui_walnut', 0)); rect(im, nx, y + plank - 9, 2, 2, C('ui_walnut', 0))
        y += plank
    return im


def lamplight(im, cx, cy, rs, col=(255, 190, 110), a=14, sy=.7):
    for r in rs:
        o = new(w=im.width, h=im.height); ImageDraw.Draw(o).ellipse([cx - r, cy - r * sy, cx + r, cy + r * sy], fill=col + (a,)); im.alpha_composite(o)


def vignette(im, a=20, steps=5):
    for i in range(steps):
        o = new((18, 8, 26, a), im.width, im.height); m = i * 26 + 10
        ImageDraw.Draw(o).rounded_rectangle([m - 60, m - 46, im.width + 60 - m, im.height + 46 - m], radius=90, fill=T); im.alpha_composite(o)


def hide(w, h, ramp='leather', base=2, rad=10, seed=1, stitch=('straw', 3), inset=6, grain=.045):
    """A panel of leather or cloth-bound board: lit rim, scuffs, a run of stitches."""
    r = random.Random(seed); o = new(w=w, h=h); q = ImageDraw.Draw(o)
    q.rounded_rectangle([0, 0, w - 1, h - 1], rad, fill=INK); q.rounded_rectangle([1, 1, w - 2, h - 2], max(1, rad - 1), fill=C(ramp, base - 1))
    q.rounded_rectangle([1, 1, w - 3, h - 3], max(1, rad - 1), fill=C(ramp, base + 1)); q.rounded_rectangle([2, 2, w - 3, h - 3], max(1, rad - 2), fill=C(ramp, base))
    dith(o, (4, 4, w - 8, h - 8), C(ramp, base + 1), grain * .7, seed); dith(o, (4, 4, w - 8, h - 8), C(ramp, base - 1), grain, seed + 3); px = o.load()
    for _ in range(int(w * h / 2600)):
        x = r.randint(8, max(9, w - 20)); y = r.randint(8, max(9, h - 10))
        for k in range(r.randint(5, 14)):
            if x + k < w - 3: px[x + k, min(h - 3, y + k // 4)] = C(ramp, base - 1)
    if stitch:
        s = C(*stitch); d = C(ramp, base - 1)
        for x in range(rad + 1, w - rad - 3, 6):
            for y in (inset, h - 1 - inset): rect(o, x, y + 1, 3, 1, d); rect(o, x, y, 3, 1, s)
        for y in range(rad + 1, h - rad - 3, 6):
            for x in (inset, w - 1 - inset): rect(o, x + 1, y, 1, 3, d); rect(o, x, y, 1, 3, s)
    return o


def paper(w, h, ramp='ui_paper', i=2, cut=0, torn=False, fold=False, border=False, seed=1, fleck=.012):
    """A sheet: lit top and left, shaded foot; cut corners make a tag, torn a scrap, fold a turned-up corner."""
    r = random.Random(seed); o = new(w=w, h=h); q = ImageDraw.Draw(o); c = cut
    pts = [(c, 0), (w - 1 - c, 0), (w - 1, c), (w - 1, h - 1), (0, h - 1), (0, c)]
    q.polygon(pts, fill=C(ramp, i)); q.line([(c, 0), (w - 1 - c, 0)], fill=C(ramp, i + 2)); q.line([(0, c), (0, h - 1)], fill=C(ramp, i + 1)); q.line([(0, h - 1), (w - 1, h - 1)], fill=C(ramp, i - 1)); q.line([(w - 1, c), (w - 1, h - 1)], fill=C(ramp, i - 1))
    dith(o, (2, 2, w - 4, h - 4), C(ramp, i - 1), fleck, seed)
    if border: q.polygon([(c + 4, 4), (w - 5 - c, 4), (w - 5, c + 4), (w - 5, h - 5), (4, h - 5), (4, c + 4)], outline=C('sand', 4))
    if torn:
        for x in range(0, w, 3):
            if r.random() < .5: rect(o, x, h - 1 - r.randint(0, 1), r.randint(1, 3), 2, T)
    if fold: q.polygon([(w - 1, h - 10), (w - 10, h - 1), (w - 1, h - 1)], fill=T); q.polygon([(w - 1, h - 10), (w - 10, h - 1), (w - 10, h - 10)], fill=C(ramp, i - 1)); q.line([(w - 1, h - 10), (w - 10, h - 1)], fill=C(ramp, i - 2))
    return o


def corner(im, cx, cy, fx, fy, n=18):
    """A brass cap on the corner of a cover."""
    d = ImageDraw.Draw(im)
    d.polygon([(cx, cy), (cx + n * fx, cy), (cx + n * fx, cy + 3 * fy), (cx + 3 * fx, cy + n * fy), (cx, cy + n * fy)], fill=C('brass', 3), outline=INK)
    d.line([(cx + 2 * fx, cy + fy), (cx + (n - 3) * fx, cy + fy)], fill=C('brass', 5)); d.line([(cx + fx, cy + 2 * fy), (cx + fx, cy + (n - 3) * fy)], fill=C('brass', 4 if fx > 0 else 2))
    d.line([(cx + (n - 2) * fx, cy + 3 * fy), (cx + 3 * fx, cy + (n - 2) * fy)], fill=C('brass', 1))
    x = cx + 5 * fx; y = cy + 5 * fy; rect(im, min(x, x + fx), min(y, y + fy), 2, 2, C('brass', 1)); rect(im, x, y, 1, 1, C('gold', 5))


def pin(im, x, y, ramp='cloth_red'):
    d = ImageDraw.Draw(im); shade(im, x + 1, y + 4, 7, 3, 90); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=C(ramp, 2), outline=INK); rect(im, x - 2, y - 2, 2, 2, C(ramp, 4)); rect(im, x, y + 2, 2, 1, C(ramp, 1))


def rail(im):
    """The beam along the top of every page: the pennants of the book's pages hang from it."""
    b = wood(640, 20, 21, 20, 'wood_dark', 2); im.paste(b, (0, 0)); rect(im, 0, 0, 640, 1, C('wood_dark', 4)); rect(im, 0, 1, 640, 1, C('wood_dark', 3)); rect(im, 0, 17, 640, 2, C('wood_dark', 0)); rect(im, 0, 19, 640, 1, INK)
    for i in range(4): shade(im, 0, 20 + i, 640, 1, 80 - i * 18)
    for x in (4, 628):
        rect(im, x, 0, 8, 20, INK); rect(im, x + 1, 0, 6, 19, C('brass', 3)); rect(im, x + 1, 0, 1, 19, C('brass', 5)); rect(im, x + 6, 0, 1, 19, C('brass', 1))
        for y in (4, 13): rect(im, x + 3, y, 2, 2, C('brass', 0)); rect(im, x + 3, y, 1, 1, C('gold', 5))


def save(im, name):
    im.save(ROOT + 'assets/ui/scene_%s.png' % name); print('scene', name, im.size)
