# 1.1.0: the card treasures each zone hides (src/world.gd, kinds "wreck", "binder", "promo"), each drawn shut and once found:
#   wreck, wreck_open     a supply blimp come down: its gondola tipped on its side, the torn envelope fallen over it, its sealed crates spilled out
#   binder, binder_open   a fallen hollow log with a collector's binder pushed into it, card pockets showing; then the log alone
#   promo, promo_open     a little cairn of stones with a sealed promo tin on top, gold and starred; then the tin open and empty
# Drawn step by step on the leftover kit's Pix (flat faces lit from the top left, a dark outline in each part's own ramp, a soft contact
# shadow), and added to the props atlas in a band of their own below everything else (data/props.json; nothing else moves).
#   python3 art110_finds.py            install, and a 4x preview sheet in PREVIEW
import os, sys, json
import numpy as np
from PIL import Image
from art92_leftover_common import *

ATLAS = P('assets/world/props.png')


# ------------------------------------------------------------------ the wreck
def crate(c, x, y, w=9, h=8, open_=False, seal='cloth_red'):
    """A supply crate seen a little from above: a lit lid, a front of planks with a brass band, a wax seal on the lid. Open: the lid gone,
    the dark inside, straw at its lip."""
    c.box(x, y + 2, x + w, y + h, 'wood', 3)                                  # the front
    c.box(x + w - 2, y + 2, x + w, y + h, 'wood', 2)                          # its right end in shade
    c.hline(x, x + w - 1, y + 5, 'wood_dark', 2)                              # the join between the planks
    c.vline(x + 2, y + 2, y + h - 1, 'brass', 3); c.vline(x + w - 3, y + 2, y + h - 1, 'brass', 2)
    if open_:
        c.box(x, y, x + w, y + 2, 'wood_dark', 1); c.box(x + 1, y + 1, x + w - 1, y + 2, 'ink', 1)
        c.hline(x + 1, x + 3, y, 'straw', 3); c.px(x + w - 2, y, 'straw', 2)
    else:
        c.box(x, y, x + w, y + 2, 'wood_light', 3); c.hline(x, x + w - 1, y, 'wood_light', 4)
        c.px(x + w // 2, y + 1, seal, 3); c.px(x + w // 2 - 1, y + 1, seal, 2); c.px(x + w // 2, y, seal, 4)


def wreck(open_=False):
    """A supply blimp come down hard: bigger than a house's front, its striped envelope half collapsed over the bent ribs, the tail fin still
    standing, the gondola on its side with a propeller stopped in the air, a snapped mast, and its cargo thrown out in front."""
    w, h = 108, 68; c = Pix(w, h); gy = 62
    # the envelope: what is left of the bag, sagging over its ribs, striped red and white, rent in two places
    env = c.poly([(5, 40), (8, 24), (18, 12), (34, 6), (54, 4), (72, 6), (88, 13), (98, 24), (101, 38), (92, 42), (80, 36), (64, 34), (46, 37), (30, 36), (16, 43)])
    c.fill(env, 'cloth_white', 3)
    for k, x in enumerate(range(6, 104, 9)):
        c.fill(env & (c.xx >= x) & (c.xx < x + 4), 'cloth_red', 3 if k % 2 == 0 else 2)
    c.shade(env & (c.yy > 27), -1); c.shade(env & (c.yy < 11), 1)
    sag = c.ell(44, 30, 12, 5) | c.ell(76, 28, 9, 4); c.shade(env & sag, -1)       # where it has fallen in between the ribs
    for x in (22, 38, 56, 72, 88):                                             # the ribs, showing through
        c.line(x, 8 + abs(x - 54) // 6, x - 4, 38, 'wood_dark', 2)
    for tear in ([(50, 14), (60, 11), (64, 20), (55, 25), (51, 20)], [(26, 20), (31, 17), (33, 25), (28, 28)]):
        tm = c.poly(tear); c.fill(tm, 'ink', 1)
    c.line(64, 20, 67, 27, 'cloth_white', 2); c.line(51, 20, 48, 27, 'cloth_red', 2)   # rags hanging from the rent
    # the tail fin, still up at the back
    fin = c.poly([(88, 14), (101, 3), (105, 17), (97, 25)]); c.fill(fin, 'cloth_red', 3); c.fill(fin & (c.xx > 99), 'cloth_red', 2)
    c.line(88, 14, 101, 3, 'cloth_red', 4); c.line(92, 18, 102, 11, 'wood_dark', 2)
    # the gondola, tipped on its side toward us: planks, a brass rail, two round windows, the keel in shade
    g = c.poly([(26, 38), (72, 31), (78, 51), (31, 58)])
    c.fill(g, 'wood', 3); c.fill(g & (c.xx > 68), 'wood', 2)
    for k in range(5):
        c.line(27 + k, 41 + k * 3, 73 + k, 34 + k * 3, 'wood_dark', 2)
    c.line(26, 38, 72, 31, 'wood_light', 4); c.line(26, 37, 72, 30, 'brass', 3); c.line(26, 36, 72, 29, 'brass', 4)
    c.line(72, 31, 78, 51, 'wood_dark', 1); c.line(31, 58, 78, 51, 'wood_dark', 1)
    for (x, y) in ((40, 44), (58, 41)):
        c.fill(c.ell(x, y, 3, 3), 'brass', 3); c.fill(c.ell(x, y, 1.8, 1.8), 'ink', 1); c.px(x - 1, y - 1, 'light_warm', 2)
    # the propeller at its stern, stopped: a hub and two bent blades
    c.line(78, 44, 86, 42, 'iron', 2); c.fill(c.ell(87, 42, 2, 2), 'brass', 3)
    c.line(87, 42, 91, 30, 'wood_light', 3); c.line(88, 42, 92, 31, 'wood', 2); c.line(87, 43, 85, 54, 'wood_light', 3); c.line(88, 43, 87, 55, 'wood', 2)
    # the mast, snapped, its pennant still on it
    c.line(18, 56, 12, 28, 'wood_dark', 2); c.line(19, 56, 13, 28, 'wood', 3)
    pen = c.poly([(13, 28), (24, 31), (14, 35)]); c.fill(pen, 'cloth_navy', 3)
    for (x0, y0, x1, y1) in ((20, 48, 27, 42), (80, 54, 96, 58), (8, 52, 18, 50), (60, 58, 70, 60)):   # ropes trailing on the ground
        c.line(x0, y0, x1, y1, 'straw', 2)
    # scorched ground under it, laid before the crates so they stand on it
    c.fill(c.ell(54, 59, 34, 4) & ~c.painted(), 'ash', 2)
    # the cargo, thrown out in front: five crates, one on another
    crate(c, 4, 50, 11, 9, open_=open_); crate(c, 34, 54, 12, 9, open_=open_, seal='magic_violet'); crate(c, 49, 56, 9, 7, open_=open_)
    crate(c, 66, 53, 11, 9, open_=open_); crate(c, 92, 49, 10, 8, open_=open_, seal='magic_violet')
    if not open_: crate(c, 68, 46, 8, 7, seal='cloth_red')
    else:                                                                       # found: lids thrown down, straw about
        c.box(22, 59, 30, 61, 'wood_light', 2); c.box(80, 60, 88, 62, 'wood_light', 2)
        for (x, y) in ((17, 60), (46, 63), (60, 64), (90, 59), (31, 63)): c.px(x, y, 'straw', 3); c.px(x + 1, y, 'straw', 2)
    return finish(c, (54, gy, 46, 4.5))


# ------------------------------------------------------------------ the binder in a log
def binder(open_=False):
    w, h = 30, 22; c = Pix(w, h); gy = 19
    log = c.ell(15, 12, 13, 6) & (c.yy <= 18)
    c.sphere(log, 'bark', 13, 9, 14, 7, (0.35, 0.6, 0.82), first=1)
    for x in (6, 11, 17, 22): c.line(x, 8, x + 1, 17, 'bark_dark', 2)               # the bark's furrows
    end = c.ell(25, 12, 4, 5); c.fill(end, 'wood_light', 3); c.fill(c.ell(25, 12, 2.6, 3.4), 'wood_light', 2)
    hollow = c.ell(25, 12, 2.4, 3.2); c.fill(hollow, 'ink', 1)                       # the hollow end
    c.px(24, 10, 'wood_light', 4); c.px(23, 9, 'wood_light', 4)
    for (x, y) in ((4, 7), (8, 6), (16, 6)): c.px(x, y, 'leaf', 4); c.px(x + 1, y, 'leaf', 3)      # moss on top
    if not open_:                                                               # the binder pushed into the hollow, its spine and pockets toward us
        b = c.poly([(21, 13), (28, 9), (29, 15), (22, 19)]); c.fill(b, 'cloth_purple', 3); c.fill(b & (c.yy > 15), 'cloth_purple', 2)
        c.line(21, 13, 28, 9, 'cloth_purple', 4)
        for k, col in enumerate(('rarity_rare', 'rarity_uncommon', 'rarity_epic', 'rarity_common')):
            x = 23 + (k % 2) * 3; y = 13 + (k // 2) * 3 - (k % 2)
            c.px(x, y, col, 2); c.px(x + 1, y, col, 3); c.px(x, y + 1, 'cloth_white', 3)
        c.px(28, 12, 'brass', 4); c.px(28, 13, 'brass', 3)                           # its clasp
    return finish(c, (15, gy, 13, 2.6))


# ------------------------------------------------------------------ the promo tin on a cairn
def promo(open_=False):
    w, h = 20, 24; c = Pix(w, h); gy = 21
    for (cx, cy, rx, ry, st) in ((10, 19, 7, 3, 3), (7, 15, 4, 2.6, 4), (13, 15.5, 3.6, 2.4, 3), (10, 12, 4, 2.2, 4)):
        m = c.ell(cx, cy, rx, ry); c.sphere(m, 'stone', cx, cy - 1, rx + 1, ry + 1, (0.4, 0.62, 0.8), first=1)
    if open_:
        c.box(6, 6, 14, 10, 'gold', 2); c.box(7, 7, 13, 9, 'ink', 1)                   # the tin, open and empty
        c.box(12, 3, 17, 5, 'gold', 3); c.hline(12, 16, 3, 'gold', 4)                 # its lid, tipped back
    else:
        c.box(6, 5, 14, 10, 'gold', 3); c.box(12, 5, 14, 10, 'gold', 2); c.hline(6, 13, 5, 'gold', 5)
        c.hline(6, 13, 7, 'gold', 2)                                                   # the lid's seam
        for (x, y) in ((9, 8), (10, 8), (9, 9), (10, 9)): c.px(x, y, 'magic_violet', 3)
        c.px(9, 7, 'magic_violet', 4); c.px(11, 8, 'magic_violet', 4); c.px(8, 8, 'magic_violet', 2); c.px(10, 10, 'magic_violet', 2)   # a star on it
        c.px(4, 3, 'light_warm', 2); c.px(3, 3, 'light_warm', 1); c.px(5, 3, 'light_warm', 1); c.px(4, 2, 'light_warm', 1); c.px(4, 4, 'light_warm', 1)   # a glint
    return finish(c, (10, gy, 7, 2.2))


PIECES = [('wreck', lambda: wreck(False)), ('wreck_open', lambda: wreck(True)), ('binder', lambda: binder(False)), ('binder_open', lambda: binder(True)),
          ('promo', lambda: promo(False)), ('promo_open', lambda: promo(True))]


def install():
    """Into a band of their own: the place each had if it has one already (same size), else below everything in the atlas."""
    pj = load_json('data/props.json'); a = Image.open(ATLAS).convert('RGBA'); items = [(k, fn()) for k, fn in PIECES]
    top = max(int(m['y']) + int(m['h']) for k, m in pj.items() if k not in dict(PIECES)) + 2
    if a.height > top: a.paste(Image.new('RGBA', (a.width, a.height - top)), (0, top))      # the band is laid out afresh each time
    for k, fn in PIECES: pj.pop(k, None)
    x = 0; y = top; row = 0
    for k, im in items:
        if False: pass
        else:
            if x + im.width > a.width: x = 0; y += row + 1; row = 0
            px_, py_ = x, y; x += im.width + 1; row = max(row, im.height)
        need = py_ + im.height
        if a.height < need: big = Image.new('RGBA', (a.width, need)); big.paste(a, (0, 0)); a = big
        a.paste(Image.new('RGBA', im.size), (px_, py_)); a.alpha_composite(im, (px_, py_))
        pj[k] = {'x': px_, 'y': py_, 'w': im.width, 'h': im.height, 'solid': 0, 'harvest': None, 'hp': 0, 'sway': False, 'glow': k == 'promo', 'foot': None}
    a.save(ATLAS); json.dump(pj, open(P('data/props.json'), 'w'))
    return items


if __name__ == '__main__':
    items = install() if '--look' not in sys.argv else [(k, fn()) for k, fn in PIECES]
    report_all(items)
    for bg in ('grass_meadow', 'sand', 'snow'):
        sheet(items, os.path.join(PREVIEW, 'finds_%s_4x.png' % bg), scale=4, cols=6, bg=PAL.col(bg, 4))
    print('sheets in', PREVIEW)
