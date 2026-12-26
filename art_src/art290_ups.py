# 1.19.0: the twelve upgrades a promotion can bring (src/crew.gd UPS), and three marks for the Staff page: a promotion, leave, wages. Each is drawn once in flat
# planes on a 48-unit board and cut to 48, 24 and 16 pixels, as the travel tools are (art240_tools.py).
#   python3 art290_ups.py          assets/ui/ups48.png, ups24.png, ups16.png and data/ups*.json
#   python3 art290_ups.py look     /tmp/ups.png
import sys, os, json, math
from PIL import Image
from art240_tools import V
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TAU = math.tau
INK = (36, 26, 40)                                                # the line round everything, where one thing stands before another
def over(v, pts):
    """The line round something that stands in front of what is drawn already: only where there is something behind it."""
    was = v.im.split()[3].point(lambda a: 255 if a else 0); keep = v.im.copy(); v.poly(pts, INK); drawn = v.im.copy(); keep.paste(drawn, (0, 0), was); v.im.paste(keep)

def star(v, cx, cy, r, ramp_, lit, dark, inner=.45, turn=-TAU / 4):
    pts = [(cx + math.cos(turn + k * TAU / 10) * (r if k % 2 == 0 else r * inner), cy + math.sin(turn + k * TAU / 10) * (r if k % 2 == 0 else r * inner)) for k in range(10)]
    v.poly(pts, ramp_, dark)
    for k in range(5):                                             # each arm folded down its middle: one side to the light
        a, b, c = pts[k * 2], pts[(k * 2 - 1) % 10], pts[(k * 2 + 1) % 10]; v.poly([a, b, (cx, cy)], ramp_, lit)
def coin(v, cx, cy, r):
    v.el(cx, cy, r, r, 'gold', 1); v.el(cx - .5, cy - .6, r - 1.2, r - 1.2, 'gold', 3); v.el(cx, cy, r - 3, r - 3, 'gold', 2); v.el(cx - .8, cy - 1, r - 4, r - 4, 'gold', 4)
def card(v, x, y, w, h, back='cloth_blue', turn=0.0, face=False):
    cx, cy = x + w / 2, y + h / 2
    def at(px, py): c, s = math.cos(turn), math.sin(turn); dx, dy = px - cx, py - cy; return (cx + dx * c - dy * s, cy + dx * s + dy * c)
    box = lambda a, b, c, d, r, i: v.poly([at(a, b), at(c, b), at(c, d), at(a, d)], r, i)
    over(v, [at(x - 1.3, y - 1.3), at(x + w + 1.3, y - 1.3), at(x + w + 1.3, y + h + 1.3), at(x - 1.3, y + h + 1.3)]); box(x, y, x + w, y + h, 'ui_paper', 3); box(x + 2, y + 2, x + w - 2, y + h - 2, back, 1); box(x + 2, y + 2, x + w - 2, y + 2 + (h - 4) * .55, back, 2)
    if face: box(x + 2, y + h - 9, x + w - 2, y + h - 2, 'ui_paper', 1)
    return at

def seller(v):                                                     # two speech bubbles, and what they come to
    v.poly([(5, 26), (15, 26), (8, 35)], 'ui_paper', 1); v.el(16, 18, 14, 11.6, 'ui_paper', 1); v.el(15.4, 17, 13, 10.4, 'ui_paper', 4)
    for k in range(3): v.line([(8, 12.6 + k * 4.4), ([22, 18, 13][k], 12.6 + k * 4.4)], 1.8, 'cloth_brown', 2)
    v.poly([(36, 38), (44, 38), (43, 46)], 'cloth_teal', 1); v.el(32.6, 31, 13.6, 11.6, 'cloth_teal', 1); v.el(32, 30, 12.6, 10.4, 'cloth_teal', 3); coin(v, 32, 30.4, 8)
def quick(v):                                                      # a stopwatch, going
    for y, x in ((15, 1), (23, 0), (31, 2)): v.line([(x + 1, y), (x + 9, y)], 2.4, 'cloth_yellow', 3)
    v.rect(25.4, 2.6, 5.4, 6, 'steel', 2); v.rect(23, 1.6, 10, 4, 'steel', 4); v.line([(40.6, 9), (43, 11.4)], 4, 'steel', 3)
    v.el(28, 26.6, 17.6, 17.6, 'steel', 1); v.el(27.4, 26, 16.4, 16.4, 'steel', 3); v.el(26.4, 24.8, 14.8, 14.8, 'steel', 5); v.el(28, 26.6, 13.4, 13.4, 'ui_paper', 2); v.el(27.6, 26.2, 12.4, 12.4, 'ui_paper', 4)
    v.poly([(28, 26.6)] + [(28 + math.sin(a) * 12.2, 26.6 - math.cos(a) * 12.2) for a in [k * .16 for k in range(12)]], 'cloth_orange', 3)
    for k in range(4): a = k * TAU / 4; v.line([(28 + math.sin(a) * 9.6, 26.6 - math.cos(a) * 9.6), (28 + math.sin(a) * 11.4, 26.6 - math.cos(a) * 11.4)], 2, 'cloth_black', 2)
    v.line([(28, 26.6), (37, 23)], 2.4, 'cloth_red', 2); v.el(28, 26.6, 2.4, 2.4, 'cloth_black', 1)
def frugal(v):                                                     # a plate with one pea on it, and a fork and knife laid by
    v.el(24, 26.4, 17.4, 16.8, 'marble', 0); v.el(24, 25, 17.4, 16.6, 'marble', 3); v.el(23.4, 24.4, 16, 15.2, 'marble', 4); v.el(24, 25.4, 11, 10.4, 'marble', 1); v.el(24.4, 26, 10.4, 9.8, 'marble', 3)
    v.el(24.6, 27, 4.6, 4.4, 'leaf', 1); v.el(24, 26.2, 3.9, 3.7, 'leaf', 4); v.el(23, 25, 1.4, 1.3, 'leaf', 6)
    v.line([(4.4, 18), (4.4, 43)], 3, 'steel', 3); v.line([(3.8, 18), (3.8, 42)], 1, 'steel', 5)
    for x in (1.6, 4.4, 7.2): v.line([(x, 6), (x, 15)], 1.6, 'steel', 4)
    v.poly([(1, 14), (8, 14), (6, 20), (3, 20)], 'steel', 4)
    v.poly([(42, 5), (45.6, 9), (46, 24), (42, 24)], 'steel', 5); v.poly([(42, 5), (43.4, 7), (43.4, 24), (42, 24)], 'steel', 3); v.line([(44, 26), (44, 43)], 3.6, 'wood', 2); v.line([(43.4, 26), (43.4, 42)], 1.2, 'wood', 4)
def showman(v):                                                    # a megaphone
    v.poly([(17, 17), (38, 4), (42, 39), (17, 30)], 'cloth_red', 1); v.poly([(17, 17), (38, 4), (39.4, 19), (17, 23)], 'cloth_red', 3); v.poly([(17, 21), (39.4, 17), (40.4, 27), (17, 26)], 'cloth_red', 2)
    v.poly([(26, 11.6), (31, 8.4), (33, 35.8), (28, 34)], 'ui_paper', 3); v.poly([(28.6, 27), (32.2, 27), (33, 35.8), (28, 34)], 'ui_paper', 1)
    v.el(40.4, 21.4, 4.6, 18, 'brass', 1); v.el(40, 21, 4, 17, 'brass', 4); v.el(41, 21.4, 2.8, 14.4, 'cloth_black', 1)
    v.poly([(8, 18), (17, 16.4), (17, 30.6), (8, 29)], 'brass', 2); v.poly([(8, 18), (17, 16.4), (17, 22), (8, 22)], 'brass', 5); v.rect(5, 19.4, 3.6, 8.6, 'steel', 3)
    v.line([(15, 31), (18, 42)], 4.4, 'wood_dark', 2); v.line([(14.4, 31), (17.4, 41)], 1.5, 'wood_dark', 4); v.line([(19, 40), (24, 33)], 2.4, 'brass', 2)
    v.line([(20, 7), (17, 2.6)], 2.2, 'magic_gold', 3); v.line([(13, 11), (8.4, 8.4)], 2.2, 'magic_gold', 3)
def thrifty(v):                                                    # a piggy bank, and a coin on its way in
    for x in (13, 31): v.rect(x, 36, 6, 8, 'cloth_pink', 1)
    v.rect(13, 36, 2.4, 8, 'cloth_pink', 2); v.rect(31, 36, 2.4, 8, 'cloth_pink', 2)
    v.arc(43, 25, 3, 3.4, 1.2, 6.4, 2, 'cloth_pink', 1); v.el(25, 28.4, 17.6, 13, 'cloth_pink', 1); v.el(24.4, 27, 16.6, 11.8, 'cloth_pink', 2); v.el(22, 23.8, 12, 6.6, 'cloth_pink', 3)
    v.poly([(9, 16), (17, 17.4), (12, 24)], 'cloth_pink', 1); v.poly([(10.4, 17.4), (15, 18.4), (12, 22)], 'cloth_pink', 3)
    v.el(7.4, 29.4, 4.4, 5.2, 'cloth_pink', 1); v.el(6.6, 28.8, 3.6, 4.4, 'cloth_pink', 3); v.el(5.6, 28, 1, 1.4, 'cloth_pink', 0); v.el(8.4, 28, 1, 1.4, 'cloth_pink', 0); v.el(14.6, 25.4, 1.8, 2, 'cloth_black', 1)
    v.rect(21, 15.4, 10, 2.8, 'cloth_pink', 0); v.el(26, 8.4, 7.4, 7.4, 'gold', 1); v.el(25.4, 7.8, 6.2, 6.2, 'gold', 3); v.el(25, 7.2, 3.6, 3.6, 'gold', 4)
def mentor(v):                                                     # a scholar's cap
    v.poly([(12, 22), (36, 22), (35, 36), (24, 40), (13, 36)], 'cloth_navy', 1); v.poly([(12, 22), (22, 22), (22, 39.4), (13, 36)], 'cloth_navy', 2)
    v.poly([(24, 6), (46.6, 17.4), (24, 29), (1.4, 17.4)], 'cloth_navy', 1); v.poly([(24, 5), (46, 16.2), (24, 27.2), (2, 16.2)], 'cloth_navy', 3); v.poly([(24, 5), (46, 16.2), (24, 16.4), (2, 16.2)], 'cloth_blue', 2)
    v.el(24, 15.6, 2.4, 1.8, 'gold', 3); v.line([(24, 15.8), (39.6, 20.4), (40.4, 31)], 2, 'gold', 3); v.poly([(38, 30), (43, 30), (44.4, 42), (37, 42)], 'gold', 2); v.poly([(38, 30), (40.4, 30), (40.4, 42), (37, 42)], 'gold', 4); v.rect(37.6, 29.6, 5.8, 3, 'gold', 1)
def upsell(v):                                                     # one card more
    card(v, 6, 9, 21, 31, 'cloth_blue', -.2); at = card(v, 17, 10, 21, 31, 'cloth_red', .12, True); v.el(*at(27.4, 20.6), 4.6, 4.6, 'cloth_yellow', 3)
    v.el(35.6, 35.6, 10.4, 10.4, 'leaf', 0); v.el(35.2, 35.2, 9.2, 9.2, 'leaf', 2); v.el(34.4, 34.2, 7.6, 7.6, 'leaf', 3); v.rect(33.6, 29.2, 4, 12.6, 'cloth_white', 4); v.rect(29.4, 33.4, 12.6, 4, 'cloth_white', 4)
def double(v):                                                     # two crates where there was one
    def crate(x, y, w, h):
        over(v, [(x - 1.2, y - .6), (x + 4.6, y - 6.2), (x + w + 6.2, y - 6.2), (x + w + 6.2, y + h - 4.4), (x + w, y + h + 1), (x - 1.2, y + h + 1)])
        v.poly([(x, y), (x + 5, y - 5), (x + w + 5, y - 5), (x + w, y)], 'wood_light', 4); v.poly([(x + w, y), (x + w + 5, y - 5), (x + w + 5, y + h - 5), (x + w, y + h)], 'wood', 1); v.rect(x, y, w, h, 'wood', 3)
        for k in range(1, 4): v.line([(x + 1, y + h * k / 4), (x + w - 1, y + h * k / 4)], 1, 'wood', 1)
        v.poly([(x + 2, y + h - 2), (x + 2, y + h - 6), (x + w - 6, y + 2), (x + w - 2, y + 2), (x + w - 2, y + 5), (x + 6, y + h - 2)], 'wood_light', 3)
        v.rect(x, y, w, 3, 'wood_light', 3); v.rect(x, y + h - 3, w, 3, 'wood_light', 1); v.rect(x, y, 3, h, 'wood_light', 3); v.rect(x + w - 3, y, 3, h, 'wood_light', 1)
    crate(4, 27, 23, 18); crate(15, 9.6, 23, 18); star(v, 39.4, 36.6, 7.4, 'magic_gold', 3, 1)
def helper(v):                                                     # a toolbox, ready to go
    v.line([(31, 22), (39, 6)], 4, 'steel', 2); v.line([(30.4, 21), (38.4, 5.6)], 1.4, 'steel', 5); v.el(40, 6.4, 5.6, 5.6, 'steel', 3); v.poly([(39.4, 6.6), (42.4, -1), (47, 1.6), (44.4, 6)], (0, 0, 0)); v.el(41.6, 4.4, 2.2, 2.2, (0, 0, 0))
    v.line([(12, 24), (12, 9)], 3.4, 'wood', 3); v.poly([(4.6, 4.4), (18, 4.4), (21, 8), (18, 12.4), (4.6, 12.4)], 'iron', 2); v.poly([(4.6, 4.4), (18, 4.4), (19.6, 7), (4.6, 7)], 'iron', 5)
    v.poly([(3, 25), (45, 25), (43.4, 44), (4.6, 44)], 'cloth_red', 1); v.poly([(3, 25), (45, 25), (44.4, 33), (3.6, 33)], 'cloth_red', 2); v.rect(2, 21.4, 44, 5.6, 'cloth_red', 2); v.rect(2, 21.4, 44, 2, 'cloth_red', 4)
    v.arc(24, 22, 9.4, 8, 3.14, 6.28, 3.2, 'iron', 2); v.arc(24, 21.6, 9.2, 7.6, 3.4, 5, 1.2, 'iron', 5); v.rect(20, 29, 8, 7, 'brass', 2); v.rect(20, 29, 8, 2.4, 'brass', 5); v.rect(23, 32.4, 2, 2.6, 'cloth_black', 1)
def friend(v):                                                     # a gem under a loupe
    v.line([(31, 31), (42.6, 42.6)], 7, 'wood_dark', 1); v.line([(30.4, 30.2), (41.4, 41.2)], 2.6, 'wood_dark', 4); v.line([(29.6, 29.6), (32.6, 32.6)], 7, 'brass', 3)
    v.el(19.6, 19.6, 17.6, 17.6, 'brass', 1); v.el(19, 19, 16.6, 16.6, 'brass', 4); v.el(19.8, 19.8, 13.8, 13.8, 'cloth_navy', 1); v.el(19.4, 19.4, 13, 13, 'cloth_navy', 2)
    v.poly([(9.6, 17), (13.6, 11), (25.6, 11), (29.6, 17), (19.6, 29.6)], 'crystal_blue', 1); v.poly([(13.6, 11), (25.6, 11), (29.6, 17), (9.6, 17)], 'crystal_blue', 3); v.poly([(15.4, 17), (23.8, 17), (19.6, 29.6)], 'crystal_blue', 3)
    v.poly([(9.6, 17), (15.4, 17), (19.6, 29.6)], 'crystal_blue', 2); v.poly([(15.4, 17), (19.6, 11), (23.8, 17)], 'crystal_blue', 4); v.arc(19, 19, 11.4, 11.4, 3.5, 4.5, 1.8, 'ice', 4)
def touch(v):                                                      # a master's rosette
    v.poly([(14, 27), (23, 31), (18, 46), (13.6, 41.4), (8, 43)], 'cloth_blue', 1); v.poly([(14, 27), (18.4, 29), (13.6, 41.4), (8, 43)], 'cloth_blue', 2); v.poly([(34, 27), (25, 31), (30, 46), (34.4, 41.4), (40, 43)], 'cloth_blue', 1)
    for k in range(12): a = k * TAU / 12; v.el(24 + math.cos(a) * 13.4, 18.6 + math.sin(a) * 13.4, 4.4, 4.4, 'cloth_blue', 3 if math.sin(a) + math.cos(a) < .2 else 2)
    v.el(24, 18.6, 13.6, 13.6, 'cloth_blue', 2); v.el(24, 18.6, 12, 12, 'gold', 1); v.el(23.6, 18.2, 11, 11, 'gold', 3); star(v, 24, 19, 9.4, 'gold', 5, 2)
def leader(v):                                                     # a banner to follow
    v.line([(10, 5), (10, 45)], 4, 'wood', 2); v.line([(9.2, 5), (9.2, 44)], 1.4, 'wood', 5); v.el(10, 4.4, 3.4, 3.4, 'gold', 3); v.el(9.4, 3.8, 1.6, 1.6, 'gold', 5)
    v.poly([(12, 8), (26, 6), (45, 9.4), (37.6, 19.4), (45, 30), (26, 33), (12, 30)], 'cloth_red', 1); v.poly([(12, 8), (26, 6), (45, 9.4), (39.6, 16.6), (26, 14), (12, 15.6)], 'cloth_red', 3); v.poly([(12, 15.6), (26, 14), (39.6, 16.6), (37.6, 19.4), (41.4, 25), (26, 27.4), (12, 25)], 'cloth_red', 2)
    star(v, 24, 19.6, 8.4, 'magic_gold', 3, 2)
def promote(v):                                                    # two chevrons, up
    for y, c in ((25, (1, 2, 3)), (9, (2, 3, 4))):
        v.poly([(24, y - 5), (43, y + 11), (43, y + 20), (24, y + 5), (5, y + 20), (5, y + 11)], 'gold', c[0]); v.poly([(24, y - 5), (43, y + 11), (43, y + 17), (24, y + 2), (5, y + 17), (5, y + 11)], 'gold', c[1]); v.poly([(24, y - 5), (24, y - .4), (5, y + 15), (5, y + 11)], 'gold', c[2])
def leave(v):                                                      # a packed suitcase
    v.arc(24, 14, 8, 8, 3.14, 6.28, 3.4, 'leather', 1); v.arc(23.6, 13.6, 7.8, 7.6, 3.3, 5, 1.2, 'leather', 4)
    v.poly([(4, 16), (7, 13), (41, 13), (44, 16), (44, 41), (41, 44), (7, 44), (4, 41)], 'leather', 1); v.poly([(4, 16), (7, 13), (41, 13), (44, 16), (44, 36), (4, 36)], 'leather', 2); v.rect(5, 14.4, 38, 3, 'leather', 4)
    for x in (11, 32): v.rect(x, 13, 5, 31, 'cloth_brown', 1); v.rect(x, 13, 1.8, 31, 'cloth_brown', 3); v.rect(x - 1, 24, 7, 6, 'brass', 3); v.rect(x + 1, 26, 3, 2.4, 'cloth_brown', 0)
    v.el(24, 29, 5, 5, 'cloth_teal', 2); v.el(23.4, 28.4, 3.4, 3.4, 'cloth_teal', 4)
def wages(v):                                                      # a pay envelope with coins coming out of it
    for x, y in ((15, 12), (32, 13), (23.6, 8.4)): v.el(x, y, 7.4, 7.4, 'gold', 1); v.el(x - .5, y - .5, 6.2, 6.2, 'gold', 3); v.el(x - 1, y - 1, 3.6, 3.6, 'gold', 5)
    v.poly([(4, 17), (44, 17), (44, 44), (4, 44)], 'ui_paper', 1); v.poly([(4, 17), (44, 17), (44, 40), (4, 40)], 'ui_paper', 3); v.poly([(4, 44), (19, 28), (29, 28), (44, 44)], 'ui_paper', 2)
    v.poly([(4, 17), (44, 17), (24, 34)], 'ui_paper', 1); v.poly([(5.4, 17), (42.6, 17), (24, 32)], 'ui_paper', 4); v.el(24, 30, 5, 5, 'cloth_red', 1); v.el(23.4, 29.4, 3.6, 3.6, 'cloth_red', 3)
DRAW = [seller, quick, frugal, showman, thrifty, mentor, upsell, double, helper, friend, touch, leader, promote, leave, wages]

def cells(n):
    out = {}
    for f in DRAW:
        v = V(); f(v); im = v.cut(n); out[f.__name__] = im
    return out
def clear_black(im):
    """What was cut away of a shape is drawn in pure black: it is empty."""
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == (0, 0, 0, 255): px[x, y] = (0, 0, 0, 0)
    return im
if __name__ == '__main__':
    if sys.argv[1:] == ['look']:
        W = Image.new('RGB', (15 * 84, 500), (243, 232, 204)); W.paste((60, 40, 32), (0, 250, 15 * 84, 500)); y = 6
        for half in (0, 250):
            y = half + 6
            for n, z in ((48, 1), (24, 3), (16, 4)):
                for i, (k, im) in enumerate(cells(n).items()): q = clear_black(im).resize((n * z, n * z), 0); W.paste(q, (i * 84 + 6, y), q)
                y += n * z + 8
        W.save('/tmp/ups.png'); sys.exit()
    for n in (48, 24, 16):
        cs = cells(n); W = Image.new('RGBA', (n * len(cs), n)); at = {}
        for i, (k, im) in enumerate(cs.items()): W.paste(clear_black(im), (i * n, 0)); at[k] = [i * n, 0, n, n]
        W.save(os.path.join(ROOT, 'assets/ui/ups%d.png' % n)); json.dump(at, open(os.path.join(ROOT, 'data/ups%d.json' % n), 'w'))
    print('installed', len(DRAW))
