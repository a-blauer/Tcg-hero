"""1.1.1: icons for the four new class abilities (Bash, Hold the Line, Whirlwind, Frenzy), added to the 16 px and 24 px icon sheets."""
import json, os
from PIL import Image, ImageDraw
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = (40, 26, 30, 255)

def canvas(s): return Image.new("RGBA", (s, s), (0, 0, 0, 0))
def P(s, pts): return [(round(x * s / 24.0), round(y * s / 24.0)) for x, y in pts]
def poly(d, s, pts, fill): d.polygon(P(s, pts), fill=fill)
def outline(im):
    src = im.load(); w, h = im.size; out = im.copy(); o = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0 and any(0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3] > 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): o[x, y] = OUT
    return out

def bash(s):
    im = canvas(s); d = ImageDraw.Draw(im)
    poly(d, s, [(3, 4), (15, 4), (15, 13), (9, 21), (3, 13)], (150, 160, 176, 255))      # a steel shield, driven to the right
    poly(d, s, [(5, 6), (13, 6), (13, 12), (9, 18), (5, 12)], (196, 204, 216, 255))
    poly(d, s, [(5, 6), (9, 6), (9, 18), (5, 12)], (222, 228, 236, 255))
    poly(d, s, [(7, 9), (11, 9), (11, 13), (7, 13)], (214, 160, 60, 255))
    poly(d, s, [(8, 10), (10, 10), (10, 12), (8, 12)], (250, 214, 120, 255))
    for pts in ([(17, 5), (22, 2), (19, 8)], [(18, 11), (23, 12), (18, 14)], [(17, 17), (21, 21), (16, 19)]): poly(d, s, pts, (255, 232, 150, 255))      # the blow
    return outline(im)

def hold(s):
    im = canvas(s); d = ImageDraw.Draw(im)
    poly(d, s, [(3, 9), (21, 9), (21, 21), (3, 21)], (132, 140, 156, 255))          # a wall with its battlements, and a blue pennant over it
    for x in (3, 10, 17): poly(d, s, [(x, 6), (x + 4, 6), (x + 4, 10), (x, 10)], (132, 140, 156, 255))
    poly(d, s, [(3, 9), (21, 9), (21, 12), (3, 12)], (176, 184, 198, 255))
    for x in (3, 10, 17): poly(d, s, [(x, 6), (x + 4, 6), (x + 4, 8), (x, 8)], (206, 212, 224, 255))
    for x, y in ((6, 14), (14, 14), (10, 18), (18, 18), (3, 18)): poly(d, s, [(x, y), (x + 3, y), (x + 3, y + 1), (x, y + 1)], (98, 106, 124, 255))
    poly(d, s, [(11, 1), (12, 1), (12, 7), (11, 7)], (120, 84, 50, 255))
    poly(d, s, [(12, 1), (19, 3), (12, 5)], (70, 130, 220, 255))
    return outline(im)

def whirl(s):
    im = canvas(s); d = ImageDraw.Draw(im); b = [round(2 * s / 24), round(2 * s / 24), round(21 * s / 24), round(21 * s / 24)]; wd = max(2, round(3 * s / 24))
    d.arc(b, 200, 340, fill=(255, 244, 214, 255), width=wd); d.arc(b, 20, 160, fill=(226, 206, 160, 255), width=wd)      # two sweeps of the blade
    poly(d, s, [(6, 17), (16, 7), (18, 9), (8, 19)], (188, 196, 210, 255))          # and the blade itself, across the middle
    poly(d, s, [(15, 8), (19, 4), (20, 9)], (226, 232, 240, 255))
    poly(d, s, [(4, 17), (7, 20), (5, 21), (3, 19)], (140, 96, 52, 255))
    return outline(im)

def frenzy(s):
    im = canvas(s); d = ImageDraw.Draw(im)
    poly(d, s, [(12, 1), (17, 8), (20, 6), (21, 15), (17, 22), (7, 22), (3, 15), (5, 8), (8, 11)], (196, 40, 44, 255))      # a red flame with a hard pair of eyes
    poly(d, s, [(12, 6), (16, 12), (18, 12), (18, 16), (15, 20), (9, 20), (6, 16), (7, 12), (9, 14)], (240, 96, 60, 255))
    poly(d, s, [(12, 12), (15, 17), (13, 20), (11, 20), (9, 17)], (255, 196, 96, 255))
    poly(d, s, [(7, 13), (11, 15), (11, 16), (7, 15)], (255, 250, 236, 255)); poly(d, s, [(17, 13), (13, 15), (13, 16), (17, 15)], (255, 250, 236, 255))
    return outline(im)

PAL = [tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) for v in json.load(open(os.path.join(ROOT, "data/palette.json")))["ramps"].values() for h in v]
def snap(im):
    """Every opaque pixel to its nearest colour of the game's palette."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a_ = px[x, y]
            if a_ < 128: px[x, y] = (0, 0, 0, 0); continue
            c = min(PAL, key=lambda q: (q[0] - r) ** 2 + (q[1] - g) ** 2 + (q[2] - b) ** 2); px[x, y] = (c[0], c[1], c[2], 255)
    return im

for size, sheet, table in ((16, "assets/ui/icons.png", "data/icons.json"), (24, "assets/ui/icons24.png", "data/icons24.json")):
    tab = json.load(open(os.path.join(ROOT, table))); im = Image.open(os.path.join(ROOT, sheet)).convert("RGBA"); cols = im.width // size
    for name, fn in (("sk_bash", bash), ("sk_hold", hold), ("sk_whirl", whirl), ("sk_frenzy", frenzy)):
        if name not in tab:
            n = max(v[1] // size * cols + v[0] // size for v in tab.values()) + 1; tab[name] = [n % cols * size, n // cols * size]
        x, y = tab[name]
        if y + size > im.height:
            big = Image.new("RGBA", (im.width, y + size), (0, 0, 0, 0)); big.paste(im, (0, 0)); im = big
        im.paste(snap(fn(size)), (x, y))
    im.save(os.path.join(ROOT, sheet)); json.dump(tab, open(os.path.join(ROOT, table), "w"))
    prev = Image.new("RGBA", (4 * size * 8, size * 8), (232, 220, 190, 255))
    for i, name in enumerate(("sk_bash", "sk_hold", "sk_whirl", "sk_frenzy")):
        x, y = tab[name]; t = im.crop((x, y, x + size, y + size)).resize((size * 8, size * 8), Image.NEAREST); prev.paste(t, (i * size * 8, 0), t)
    prev.save("/tmp/sk_new_%d.png" % size)
