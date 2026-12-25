#!/usr/bin/env python3
"""1.17.0: bridges and boardwalks (assets/world/deck.png), 16 px cells laid by World._deck.
   row 0: boards across a way that runs left and right (4 looks); row 1: boards across a way that runs up and down (4 looks)
   row 2: the curb along the top, foot, left and right edge; row 3: the same with a post
   row 4: what hangs below the front edge, over the water: beam, beam with a pile; row 5: where the boards end on land: left, right, top, foot
   `python3 art270_deck.py` installs it; `look` draws a bridge of each kind to /tmp/deck.png."""
import json, os, random, sys
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
R = json.load(open(os.path.join(ROOT, 'data/palette.json'))); R = R.get('ramps', R)
def c(ramp, i, a=255):
    h = R[ramp][i].lstrip('#'); return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4)) + (a,)
S = Image.new('RGBA', (64 + 0, 96), (0, 0, 0, 0)); px = S.load()
def dot(cx, cy, x, y, col):
    if 0 <= x < 16 and 0 <= y < 16: px[cx * 16 + x, cy * 16 + y] = col
def boards(cx, cy, seed, upright):
    """Boards 5 or 6 px wide with a dark gap between, each its own shade, a grain line, nails near both ends."""
    rng = random.Random(seed); at = 0; n = 0
    while at < 16:
        w = [5, 6, 5][n] if at + [5, 6, 5][n] <= 16 else 16 - at; tone = rng.choice([2, 2, 3, 3, 2]); worn = rng.random() < 0.3
        grain = rng.randrange(1, max(2, w - 2)); gs = rng.randrange(0, 9); gl = rng.randrange(4, 9); knot = rng.randrange(3, 13) if rng.random() < 0.35 else -1
        for a in range(w):
            for b in range(16):
                i = tone
                if a == w - 1: i = 0                               # the gap
                elif a == 0: i = tone + 1                          # lit edge
                elif a == w - 2: i = tone - 1
                if 0 < a < w - 2 and a == grain and gs <= b < gs + gl: i = tone - 1
                if worn and a not in (w - 1,) and (b * 7 + a * 3 + seed) % 11 == 0: i = min(5, i + 1)
                if knot >= 0 and a in (1, 2) and b in (knot, knot + 1): i = 1
                x, y = (at + a, b) if upright else (b, at + a); dot(cx, cy, x, y, c('wood', max(0, min(5, i))))
        at += w; n += 1
for v in range(4): boards(v, 0, 11 + v * 7, True); boards(v, 1, 101 + v * 5, False)
def curb(cx, cy, side, post):
    """A squared log along an edge: 4 px, dark outline, lit top; every so often a post stands through it."""
    prof = [c('wood', 0), c('wood', 4), c('wood', 3), c('wood', 1), c('wood', 0, 120)]
    for b in range(16):
        for a, col in enumerate(prof):
            if side == 'n': x, y = b, a
            elif side == 's': x, y = b, 15 - 4 + a if a < 4 else 10
            elif side == 'w': x, y = a, b
            else: x, y = 15 - a, b
            if side == 's' and a == 4: col = c('wood', 0, 90)
            dot(cx, cy, x, y, col)
    if post:
        ox, oy = {'n': (5, 0), 's': (5, 9), 'w': (0, 5), 'e': (9, 5)}[side]
        shape = [".####.", "#4553#", "#5543#", "#4432#", "#3321#", ".####."]
        for y, row in enumerate(shape):
            for x, ch in enumerate(row):
                if ch != '.': dot(cx, cy, ox + x, oy + y, c('wood', 0) if ch == '#' else c('wood', int(ch)))
for k, sd in enumerate('nswe'): curb(k, 2, sd, False); curb(k, 3, sd, True)
def front(cx, pile):
    """Seen from the front: the beam under the boards, its shade, the dark under the deck thinning out over the water, and a pile standing in it."""
    for x in range(16):
        for y, col in enumerate([c('wood', 1), c('wood', 2), c('wood', 1), c('wood', 0)]): dot(cx, 4, x, y, col)
        if x % 8 == 3: dot(cx, 4, x, 1, c('wood', 0)); dot(cx, 4, x, 2, c('wood', 0))
        for y, a in ((4, 120), (5, 105), (6, 90), (7, 74), (8, 56), (9, 34)): dot(cx, 4, x, y, (12, 22, 44, a))
    if pile:
        for y in range(3, 13):
            for x, i in ((5, 0), (6, 3), (7, 2), (8, 2), (9, 1), (10, 0)): dot(cx, 4, x, y, c('wood', i) if y < 10 else c('wood_dark', max(0, i - 1)))
        for x, a in ((3, 120), (4, 200), (5, 235), (6, 235), (7, 235), (8, 235), (9, 235), (10, 235), (11, 200), (12, 120)): dot(cx, 4, x, 13, (190, 224, 230, a))
        for x in range(5, 11): dot(cx, 4, x, 12, (150, 198, 212, 220))
front(0, False); front(1, True)
def sill(cx, side):
    """The last board, laid along the end where the way comes ashore."""
    for b in range(16):
        for a, col in enumerate([c('wood', 0), c('wood', 3), c('wood', 2), c('wood', 0)]):
            x, y = {'w': (a, b), 'e': (15 - a, b), 'n': (b, a), 's': (b, 15 - a)}[side]; dot(cx, 5, x, y, col)
for k, sd in enumerate('wens'): sill(k, sd)
if len(sys.argv) > 1 and sys.argv[1] == 'look':
    W, H = 20, 12; P = Image.new('RGBA', (W * 16, H * 16), (45, 108, 158, 255)); rng = random.Random(3)
    def lay(cells, across):
        for (x, y) in sorted(cells, key=lambda q: q[1]):
            P.alpha_composite(S.crop(((v := rng.randrange(4)) * 16, 0 if across else 16, v * 16 + 16, 16 if across else 32)), (x * 16, y * 16))
        for (x, y) in cells:
            for k, (dx, dy) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
                if (x + dx, y + dy) not in cells:
                    P.alpha_composite(S.crop((k * 16, 48 if (x + y) % 3 == 0 else 32, k * 16 + 16, 64 if (x + y) % 3 == 0 else 48)), (x * 16, y * 16))
            if (x, y + 1) not in cells: f = 1 if x % 3 == 0 else 0; P.alpha_composite(S.crop((f * 16, 64, f * 16 + 16, 80)), (x * 16, y * 16 + 16))
    lay({(x, y) for x in range(1, 11) for y in range(1, 4)}, True); lay({(x, y) for x in range(14, 17) for y in range(1, 10)}, False); lay({(x + d, y + 6 + d // 2) for x in range(3) for y in range(3) for d in range(0, 7)}, True)
    P.resize((W * 48, H * 48), 0).save('/tmp/deck.png'); print('/tmp/deck.png')
else: S.save(os.path.join(ROOT, 'assets/world/deck.png')); print('installed', S.size)
