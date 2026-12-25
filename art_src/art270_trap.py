#!/usr/bin/env python3
"""1.17.0: the floor spikes of caves and dungeons (assets/world/spikes.png): seven frames of 24 x 30 px, the plate's middle at (12, 21).
   0 flat, 1 the points showing, 2 and 3 on their way, 4 up, 5 up (a glint), 6 going down.   `look` writes /tmp/spikes.png."""
import json, os, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = json.load(open(R + '/data/palette.json')); P = P.get('ramps', P)
def c(r, i, a=255): h = P[r][i].lstrip('#'); return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4)) + (a,)
INK = (26, 18, 32, 255); W, H = 24, 30; S = Image.new('RGBA', (W * 7, H), (0, 0, 0, 0))
HOLES = [(8, 18), (15, 18), (11, 22), (8, 26), (15, 26)]
def frame(n, up, glint=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); px = im.load()
    for y in range(14, 30):                                          # the plate: a heavy iron frame let into the floor, worn stone inside it; 16 px, as they lie in rows
        for x in range(4, 20):
            if x in (4, 19) and y in (14, 29): continue
            edge = x in (4, 19) or y in (14, 29); rim = x in (5, 18) or y in (15, 28)
            if edge: col = INK
            elif rim: col = c('iron', 3) if y == 15 or x == 5 else c('iron', 1)
            else: col = c('stone', 1) if (x * 7 + y * 13) % 17 else c('stone', 2)
            px[x, y] = col
    for x in range(6, 18): px[x, 16] = c('iron', 0)
    for x, y in ((5, 15), (18, 15), (5, 28), (18, 28)): px[x, y] = c('steel', 4)
    for x, y in ((6, 23), (17, 20), (11, 28)): px[x, y] = (122, 62, 38, 255)      # rust
    for hx, hy in HOLES:                                             # holes, from the back row to the front so near spikes stand before far ones
        for dx in (-1, 0, 1): px[hx + dx, hy] = INK
        px[hx, hy + 1] = c('iron', 0)
        if up <= 0: continue
        for k in range(up):                                          # a cone, thin at the point
            y = hy - k; left = up - 1 - k                             # wide at the foot, one pixel at the point
            cols = [c('steel', 5), c('steel', 4), c('steel', 2)] if left >= 5 else ([c('steel', 5), c('steel', 3)] if left >= 2 else [c('steel', 5)])
            x0 = hx - (1 if len(cols) == 3 else 0)
            for q, col in enumerate(cols):
                if 0 <= y < H: px[x0 + q, y] = col
            for x in (x0 - 1, x0 + len(cols)):
                if 0 <= y < H and px[x, y][3] and px[x, y] not in (c('steel', 5), c('steel', 4)): px[x, y] = INK
                elif 0 <= y < H and px[x, y][3] == 0: px[x, y] = INK
        if up > 3: px[hx, hy - up] = INK if not glint else (255, 255, 255, 255)
        if up > 5: px[hx + 1, hy] = c('iron', 1)
    S.alpha_composite(im, (n * W, 0))
for n, u, g in ((0, 0, 0), (1, 3, 0), (2, 5, 0), (3, 8, 0), (4, 10, 0), (5, 10, 1), (6, 5, 0)): frame(n, u, bool(g))
if len(sys.argv) > 1: B = Image.new('RGBA', (W * 7, H), (92, 78, 62, 255)); B.alpha_composite(S); B.resize((W * 7 * 7, H * 7), 0).save('/tmp/spikes.png')
else: S.save(R + '/assets/world/spikes.png'); print('installed', S.size)
