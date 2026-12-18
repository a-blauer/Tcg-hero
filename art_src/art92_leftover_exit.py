# 0.92.0 (task leftover): the way out of a dungeon or a secret cave (src/world.gd _poi_spawn draws it where you came in):
#   assets/world/exit_ladder.png (26 x 52, its foot on row 47): a wooden ladder standing in a little heap of rubble and earth that fell
#       down the shaft, grass growing in the daylight at its foot, its upper rungs catching the light from above;
#   assets/world/exit_shaft.png (40 x 96, laid over it additively and slowly breathing): the daylight falling down the shaft, in a few
#       clean bands (a core, a middle and a soft edge) that grow brighter toward the floor, with motes of dust hanging in it.
# Both keep their size and the offsets world.gd draws them at.
import os, sys
import numpy as np
from PIL import Image
from art92_leftover_common import *

def exit_ladder():
    w, h = 26, 52; c = Pix(w, h); foot = 47
    # the heap at the foot: earth and fallen stones, lit from above, a tuft of grass either side growing in the daylight
    heap = c.ell(12.5, foot + 0.5, 12.0, 4.4) & (c.yy <= foot + 1)
    c.sphere(heap, 'dirt', 10.5, foot - 2.0, 13.5, 5.5, [0.45, 0.70], first=3, amb=0.2)
    c.fill(heap & (c.yy >= foot), 'dirt', 2)
    for (x, y, rx, ry, r) in ((3.8, foot - 0.6, 3.0, 2.6, 'stone'), (21.4, foot - 0.4, 3.2, 2.8, 'stone'), (15.2, foot + 0.6, 2.4, 1.8, 'stone_warm'), (8.8, foot + 0.8, 2.2, 1.7, 'stone_warm')):
        e = c.ell(x, y, rx, ry) & (c.yy <= foot + 1); c.fill(e, r, 3)
        c.fill(e & (c.yy + 0.5 < y - ry * 0.2), r, 4); c.fill(e & (c.xx + 0.5 > x + rx * 0.4) & (c.yy + 0.5 >= y - ry * 0.2), r, 2)
    for (x0, y0, x1, y1, st) in ((1, 44, 0, 41, 3), (2, 44, 2, 40, 4), (3, 44, 4, 41, 3), (23, 44, 22, 41, 3), (24, 44, 25, 40, 4)):   # grass
        c.line(x0, y0, x1, y1, 'leaf', st)
    # the ladder: two rails and seven rungs, lashed with rope at a few joints (dark oak: the daylight laid over it lifts it)
    for x in (6, 17):
        c.box(x, 2, x + 2, foot + 1, 'wood', 1); c.vline(x, 2, foot, 'wood', 2)
    for i, y in enumerate(range(7, foot - 2, 6)):
        c.box(8, y, 17, y + 2, 'wood', 1); c.hline(8, 16, y, 'wood', 2)
        if i % 2 == 0: c.px(7, y + 1, 'straw', 3); c.px(17, y + 1, 'straw', 2)
    # its upper rungs and rails catch the daylight falling from the top of the shaft
    for y in range(2, 16):
        k = 2 if y < 6 else (1 if y < 11 else 0)
        if k: c.shade(c.rect(0, y, w, y + 1) & ((c.m == c.mat('wood'))), k)
    c.shade(c.rect(0, 2, w, 4) & (c.m == c.mat('wood')), 1)
    img = finish(c, None)
    # the top of the ladder runs on up into the light: no dark outline across its ends
    a = np.array(img); top = PAL.col('wood', 4)
    for x in range(w):
        if a[1, x, 3] == 255: a[1, x, :3] = top
        for y in (2, 3):
            if a[y, x, 3] == 255 and (x in (5, 9, 16, 20)): a[y, x, :3] = PAL.col('wood', 3)
    img = Image.fromarray(a, 'RGBA')
    return contact_shadow(img, 12.5, foot + 2.2, 12.0, 2.0, pal=PAL)

def exit_shaft():
    w, h = 40, 96; a = np.zeros((h, w, 4), np.uint8); col = PAL.col('light_warm', 2)
    cx = 19.5
    for y in range(h):
        t = y / (h - 1); half = 6.0 + 10.0 * t                                          # wider toward the floor
        fade = 0.0 if t < 0.06 else (0.45 if t < 0.14 else (0.75 if t < 0.24 else 1.0))  # it comes in out of the dark above in a few flat steps
        for x in range(w):
            d = abs(x + 0.5 - cx) / half
            if d >= 1.0: continue
            band = 2 if d < 0.30 else (1 if d < 0.66 else 0)                           # core, middle, soft edge
            al = (16, 30, 46)[band] * fade
            if al < 6: continue
            a[y, x, :3] = col; a[y, x, 3] = int(al)
    for (x, y) in ((18, 30), (22, 47), (16, 62), (24, 76)):    # motes of dust hanging in the light
        a[y, x, :3] = PAL.col('light_warm', 2); a[y, x, 3] = min(255, int(a[y, x, 3]) + 50)
    return Image.fromarray(a, 'RGBA')

def build():
    return [('exit_ladder', exit_ladder()), ('exit_shaft', exit_shaft())]

def install():
    items = build()
    if not FLAT:
        for k, im in items: im.save(P('assets/world/%s.png' % k))
    return items

if __name__ == '__main__':
    items = install()
    report_all(items[:1]); report_all(items[1:], kinds={'exit_shaft': 'fx'})
