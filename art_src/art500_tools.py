#!/usr/bin/env python3
"""The dig test: a first grade of tools, old and rusty, comes before iron. Their pictures in the desk sheet (tool0 to tool3) move up one, and the first is
the iron ones gone to rust. Run once."""
import json, sys
from PIL import Image
R = '/home/claude/tcg-dig/'
d = json.load(open(R + 'data/desk280.json')); import glob
f = [q for q in glob.glob(R + 'assets/ui/desk280*.png')][0]; im = Image.open(f).convert('RGBA'); box = [d['tool%d' % k] for k in range(4)]; c = [im.crop((b[0], b[1], b[0] + b[2], b[1] + b[3])) for b in box]
old = c[0].copy(); px = old.load()
for y in range(old.height):
    for x in range(old.width):
        r, g, b, a = px[x, y]
        if a and abs(r - g) < 40 and abs(g - b) < 50 and b >= r - 14 and r + g + b > 150:      # metal: gray or bluish
            v = (r + g + b) / 765.; rust = (x * 7 + y * 11) % 5 == 0
            px[x, y] = tuple(int(min(255, v * k)) for k in ((214, 122, 70) if rust else (190, 150, 118))) + (a,)
out = [old, c[0], c[1], c[2]]
for b, q in zip(box, out): im.paste(q, (b[0], b[1]))
im.save(f); s = Image.new('RGBA', (24 * 8 * 4, 24 * 8), (70, 50, 40, 255))
for k, q in enumerate(out): s.alpha_composite(q.resize((192, 192), Image.NEAREST), (k * 192, 0))
s.convert('RGB').save('/tmp/dg0/tools.png')
