# quick look: python3 v94.py ids... [--forms] [--k=3]  -> /tmp/rev/v.png (the new drawing next to the installed one)
import sys, os
from PIL import Image, ImageDraw
import art93_run as R
from art93_kit import ROW_Y, ROW_SIZE, WIN, P

args = sys.argv[1:]
ids = [a for a in args if not a.startswith('--')]
forms = '--forms' in args
k = next((int(a.split('=')[1]) for a in args if a.startswith('--k=')), 3)
reg = R.registry()
tiles = []
for sid in ids:
    sh, focus, tall = R.build(sid, reg, None if forms else 0)
    old = Image.open(P('assets/card_art/%s.png' % sid)).convert('RGBA').crop((0, 0, 124, 100))
    rows = range(5) if forms else [0]
    ims = [sh.crop((0, ROW_Y[r], ROW_SIZE[r][0], ROW_Y[r] + ROW_SIZE[r][1])) if r < 4 else tall[4].crop(WIN[3]) for r in rows]
    tiles.append((sid, ([] if forms else [old]) + ims))
tw = max(sum(t.width + 4 for t in ts) for _, ts in tiles)
out = Image.new('RGBA', (tw, len(tiles) * 118), (30, 30, 34, 255)); d = ImageDraw.Draw(out)
for i, (sid, ts) in enumerate(tiles):
    x = 0; d.text((2, i * 118), sid + ('' if forms else '   (installed | new)'), fill=(255, 255, 120))
    for t in ts: out.alpha_composite(t, (x, i * 118 + 12)); x += t.width + 4
out.resize((out.width * k, out.height * k), Image.NEAREST).save('/tmp/rev/v.png')
print('ok')
