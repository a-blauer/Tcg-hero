# 1.12.0: the pictures of the new weapons in menus: 16 and 24 px for the six grades of each kind (added to assets/ui/icons.png and icons24.png), and the
# zones' new ones in assets/ui/zgear.png (its thirteenth and fourteenth columns, and the fourth where the zone's bow or cannon was drawn anew).
# Drawn by the same painters as the weapons in the hand (art220_arms.py), nearer or further off so that they fill the tile.
#   python3 art220_icons.py [look]      (after art92_uiart_icons.py and art111_zone_icons.py)
import sys, json, math, os
import numpy as np
from PIL import Image
import art220_arms as arms
from art92_people_gear import Canvas2, LIGHT2
from art111_zone_icons import fit, ZONES
from art92_leftover_common import P

class Near(Canvas2):
    """The same canvas seen from nearer or further: k screen pixels to one of the weapon's own."""
    k = 1.0; du = 0.0
    def __init__(s, size, ang):
        super().__init__(size, ang); s.d0 = s.d.copy(); s.n0 = s.n.copy(); s.d = s.d / Near.k; s.n = s.n / Near.k; s.lit_side = 1 if float(s.n0 @ LIGHT2) > 0 else -1; s.diag = Near.k < 0.8 and s.diag
    def at(s, u, v=0.0):
        p = s.c + s.d0 * u * Near.k + s.n0 * v * Near.k; return (int(math.floor(p[0])), int(math.floor(p[1])))

def shot(kind, k, size, scale, ang=-math.pi / 4, row=0):
    Near.k = scale; keep = arms.Canvas2; arms.Canvas2 = Near; arms.STRING = ('wood_dark', 2); cell = arms.CELL[kind]; arms.CELL[kind] = max(96, size)
    try: im = arms.KINDS[kind](k, ang, row)
    finally: arms.STRING = None; arms.Canvas2 = keep; arms.CELL[kind] = cell
    bb = im.getbbox(); im = im.crop(bb); out = Image.new('RGBA', (size, size))
    x = (size - im.width) // 2; y = (size - im.height) // 2
    if im.width > size or im.height > size: im = im.crop((max(0, im.width - size), 0, im.width, min(im.height, size))); x = max(0, (size - im.width) // 2); y = max(0, (size - im.height) // 2)      # too long for the tile: its head shows, the far end runs off the corner
    out.alpha_composite(im, (x, y)); return out

#            16 px              24 px
SCALE = {'bow': (0.62, 0.95), 'axes': (0.95, 1.40), 'cannon': (0.72, 1.12), 'staff': (0.60, 0.80), 'wand': (0.95, 1.40)}
BIG = {'bow': 5.4, 'axes': 6.4, 'cannon': 6.6, 'staff': 4.7, 'wand': 8.0}
TURN = {'bow': -math.pi / 4, 'axes': -math.pi / 4, 'cannon': -math.pi / 4, 'staff': -math.pi / 4, 'wand': -math.pi / 4}

def icons(px, idx, name):
    sheet = Image.open(P('assets/ui/%s.png' % name)).convert('RGBA'); at = json.load(open(P('data/%s.json' % name))); cols = sheet.width // px
    want = ['w_%s_%d' % (k, g) for k in arms.KINDS for g in range(1, 7)]; new = [w for w in want if w not in at]
    if new:
        rows = sheet.height // px; used = {tuple(v) for v in at.values()}; free = [(x * px, y * px) for y in range(rows) for x in range(cols) if (x * px, y * px) not in used and Image.Image.getbbox(sheet.crop((x * px, y * px, x * px + px, y * px + px))) is None]
        need = max(0, len(new) - len(free)); add = -(-need // cols); big = Image.new('RGBA', (sheet.width, sheet.height + add * px)); big.alpha_composite(sheet); sheet = big
        free += [(x * px, (rows + y) * px) for y in range(add) for x in range(cols)]
        for w, f in zip(new, free): at[w] = list(f)
    for w in want:
        _, kd, g = w.split('_'); im = shot(kd, int(g), px, SCALE[kd][idx], TURN[kd]); x, y = at[w]; sheet.paste(im, (x, y))
    sheet.save(P('assets/ui/%s.png' % name)); json.dump(at, open(P('data/%s.json' % name), 'w')); return sheet

if __name__ == '__main__':
    if 'look' in sys.argv:
        out = Image.new('RGBA', (24 * 12, 24 * 8), (238, 224, 190, 255))
        for i, kd in enumerate(arms.KINDS):
            for g in range(1, 7): out.alpha_composite(shot(kd, g, 24, SCALE[kd][1]), ((g - 1) * 24, i * 24)); out.alpha_composite(shot(kd, g, 16, SCALE[kd][0]), (150 + (g - 1) * 20, i * 24 + 4))
        for i, ((z, col), (kd, k)) in enumerate(arms.ZONE.items()): out.alpha_composite(shot(kd, k, 24, SCALE[kd][1]), ((i % 12) * 24, (5 + i // 12) * 24))
        out.resize((out.width * 4, out.height * 4), Image.NEAREST).save('/tmp/icons220.png'); sys.exit()
    icons(16, 0, 'icons'); icons(24, 1, 'icons24')
    z = Image.open(P('assets/ui/zgear.png')).convert('RGBA'); big = Image.new('RGBA', (24 * 14, 24 * 12)); big.alpha_composite(z.crop((0, 0, 24 * 12, 24 * 12)))
    for (zn, col), (kd, k) in arms.ZONE.items():
        x = (col if col < 4 else col + 8) * 24; y = ZONES.index(zn) * 24; big.paste(shot(kd, k, 24, SCALE[kd][1]), (x, y))
    big.save(P('assets/ui/zgear.png'))
    far = Image.new('RGBA', (190 * 6, 150 * 5))                                                   # and large, for the bench: the finished piece, and the parts it is made of
    for i, kd in enumerate(arms.KINDS):
        for g in range(1, 7): im = shot(kd, g, 230, BIG[kd], 0.0 if kd in ('cannon', 'staff', 'wand') else -math.pi / 2 if kd == 'axes' else 0.0); bb = im.getbbox(); im = im.crop(bb); far.alpha_composite(im, ((g - 1) * 190 + max(0, (190 - im.width) // 2), i * 150 + max(0, (150 - im.height) // 2)))
    far.save(P('assets/ui/arms_big.png')); print('icons in')
