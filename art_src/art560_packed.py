"""The dig: the three machines as things in your bag (2.1.3: they are picked up whole and carried). Columns 35 to 37 of assets/dig/items.png: 16 pixels at the top, 24 below, made
smaller from the machines' own pictures in assets/dig/things.png, with hard edges and their own colors. Run it after art520_things.py, art540_farm.py, art550_lantern.py and art570_rigs.py."""
import json, os
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); INK = (24, 18, 28)
info = json.load(open(R + '/data/dig_things.json')); sheet = Image.open(R + '/assets/dig/things.png').convert('RGBA')
def whole(name):
    x, y, w, h, n = info[name]; im = sheet.crop((x, y, x + w, y + h))
    if name == 'dg_digger': w = h = 72; im = Image.open(R + '/assets/dig/rigs.png').convert('RGBA').crop((0, 0, 72, 72))      # 2.2.0: built in the round (art570_rigs.py)
    q = im.load()
    for j in range(h):                                                # without its shadow
        for i in range(w): q[i, j] = q[i, j][:3] + (255,) if q[i, j][3] > 200 else (0, 0, 0, 0)
    return im.crop(im.getbbox())
def small(im, box):
    k = min((box - 2) / im.width, (box - 2) / im.height); w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
    inner = im.copy(); q = inner.load(); a = inner.resize((w, h), Image.LANCZOS); p = a.load(); pal = sorted({q[x, y][:3] for x in range(im.width) for y in range(im.height) if q[x, y][3]})
    out = Image.new('RGBA', (box, box)); o = out.load(); x0, y0 = (box - w) // 2, box - 1 - h
    for y in range(h):
        for x in range(w):
            r, g, b, t = p[x, y]
            if t >= 120: o[x0 + x, y0 + y] = min(pal, key=lambda c: (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2) + (255,)
    for y in range(box):                                              # the dark line round it, whole again
        for x in range(box):
            if o[x, y][3] == 0 and any(0 <= x + dx < box and 0 <= y + dy < box and o[x + dx, y + dy][3] and o[x + dx, y + dy][:3] != INK for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): o[x, y] = INK + (255,)
    return out
I = R + '/assets/dig/items.png'; a = Image.open(I).convert('RGBA'); b = Image.new('RGBA', (24 * 38, 40)); b.paste(a.crop((0, 0, 24 * 35, 40)), (0, 0))
for k, n in enumerate(['dg_digger', 'dg_drill', 'dg_helper']): im = whole(n); b.paste(small(im, 16), (24 * (35 + k), 0)); b.paste(small(im, 24), (24 * (35 + k), 16))
b.save(I); print(b.size)
