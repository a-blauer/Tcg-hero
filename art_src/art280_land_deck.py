"""1.18.0: the bridges and boardwalks of Mirefen and Emberfall (assets/world/deck280.png): the cells of art270_deck.py twice over, side by side.
On the left the fen's: old boards gone gray, some of them mended, moss along the curb. On the right Emberfall's: slabs of black stone held by iron.
World._deck takes the half it needs (Lands.DECKS).
    python3 art280_land_deck.py          installs it; `look` draws a bridge of each kind to /tmp/lands/deck.png"""
import os, random, sys
import numpy as np
from PIL import Image
from art171_trees import R
from art280_land_trees import rr

S = Image.new('RGBA', (128, 96)); px = S.load()
B = rr(['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_pale:1', 'bark_pale:2']); NEW = rr(['wood_dark:0', 'wood_dark:2', 'wood:1', 'wood:2', 'wood:3', 'wood:4']); MO = rr(['grass_swamp:2', 'grass_swamp:3', 'reed:1', 'reed:2'])
K = rr(['basalt:0', 'basalt:1', 'basalt:2', 'slate:1', 'basalt:3', 'slate:2', 'slate:3']); I = rr(['iron:0', 'iron:1', 'iron:2', 'iron:3', 'iron:4', 'steel:3']); F = rr(['lava:0', 'lava:1', 'fire:1', 'fire:2', 'fire:3', 'fire:4'])


def dot(cx, cy, x, y, c, a=255):
    if 0 <= x < 16 and 0 <= y < 16: px[cx * 16 + x, cy * 16 + y] = (*c, a)


# ------------------------------------------------------------------ the fen
def boards(cx, cy, seed, upright):
    r = random.Random(seed); at = n = 0
    while at < 16:
        w = [5, 6, 5][n]; col = NEW if r.random() < .13 else B; tone = r.choice([2, 3, 3, 4]); grain = r.randrange(1, w - 2); gs, gl = r.randrange(0, 8), r.randrange(4, 9); short = r.choice([0, 0, 0, 1, 2]); far = r.choice([0, 0, 1, 2])
        for a in range(w):
            for b in range(16):
                i = 0 if a == w - 1 else tone + 1 if a == 0 else tone - 1 if a == w - 2 else tone
                if a == grain and gs <= b < gs + gl: i = tone - 1
                x, y = (at + a, b) if upright else (b, at + a); c = col[max(0, min(5, i))]
                if (b in (2, 13)) and a == w // 2 - 1: c = I[1]                  # a nail
                dot(cx, cy, x, y, c)
        if r.random() < .30:                                                 # moss in the gap
            m, l = r.randrange(0, 11), r.randrange(3, 6)
            for b in range(m, min(16, m + l)): x, y = (at + w - 1, b) if upright else (b, at + w - 1); dot(cx, cy, x, y, MO[1 if b % 2 else 2]); 0 < b < 15 and dot(cx, cy, *((at + w - 2, b) if upright else (b, at + w - 2)), MO[0])
        at += w; n += 1
def curb(cx, cy, side, post, prof, shape, col):
    for b in range(16):
        for a, c in enumerate(prof):
            x, y = {'n': (b, a), 's': (b, 12 + a), 'w': (a, b), 'e': (15 - a, b)}[side]; dot(cx, cy, x, y, c)
        x, y = {'n': (b, 4), 's': (b, 11), 'w': (4, b), 'e': (11, b)}[side]; dot(cx, cy, x, y, col[0], 110)
    if post:
        ox, oy = {'n': (5, 0), 's': (5, 9), 'w': (0, 5), 'e': (9, 5)}[side]
        for y, row in enumerate(shape):
            for x, ch in enumerate(row):
                if ch != '.': dot(cx, cy, ox + x, oy + y, col[0] if ch == '#' else col[int(ch)])
def front(cx, pile, beam, legs, foot, shade):
    """The front edge: a beam under the boards, its shade on what runs below, and now and then a leg that goes down into it."""
    for x in range(16):
        for y, c in enumerate(beam): dot(cx, 4, x, y, c)
        if x % 8 == 3: dot(cx, 4, x, 1, beam[3]); dot(cx, 4, x, 2, beam[3])
        for y, a in ((4, 130), (5, 112), (6, 94), (7, 76), (8, 56), (9, 34)): dot(cx, 4, x, y, shade, a)
    if pile:
        for y in range(3, 13):
            for x, c in legs: dot(cx, 4, x, y, c)
        for x, a in ((3, 120), (4, 200), (5, 235), (6, 235), (7, 235), (8, 235), (9, 235), (10, 235), (11, 200), (12, 120)): dot(cx, 4, x, 13, foot[1], a)
        for x in range(5, 11): dot(cx, 4, x, 12, foot[0], 230)
def sill(cx, side, prof):
    for b in range(16):
        for a, c in enumerate(prof): dot(cx, 5, *{'w': (a, b), 'e': (15 - a, b), 'n': (b, a), 's': (b, 15 - a)}[side], c)


# ------------------------------------------------------------------ Emberfall
def slabs(cx, cy, seed, upright):
    """Slabs as wide as the way, 8 px each, a dark joint between, each a shade of its own; an iron cramp over a joint here and there."""
    r = random.Random(seed)
    for n in range(2):
        tone = r.choice([3, 4, 4, 5]); chip = r.randrange(2, 13); st = r.randrange(3, 12)
        for a in range(8):
            for b in range(16):
                i = 0 if a == 7 else tone + 1 if a == 0 else tone - 1 if a == 6 else tone
                if a in (2, 3) and st <= b < st + 4 and r.random() < 1: i = tone - 1 if a == 3 else tone
                if a == 0 and b in (chip, chip + 1): i = 1
                if a == 1 and b == chip: i = tone - 2
                x, y = (n * 8 + a, b) if upright else (b, n * 8 + a); dot(cx, cy, x, y, K[max(0, min(6, i))])
        if r.random() < .5:
            b0 = r.choice([3, 10])
            for a in range(5, 10):
                for b in (b0, b0 + 1): x, y = (n * 8 + a, b) if upright else (b, n * 8 + a); dot(cx, cy, x % 16, y % 16, I[4 if (b == b0) else 2] if a not in (5, 9) else I[5 if b == b0 else 3])


for v in range(4): boards(v, 0, 11 + v * 7, True); boards(v, 1, 101 + v * 5, False); slabs(4 + v, 0, 5 + v * 3, True); slabs(4 + v, 1, 55 + v * 3, False)
W_ = [".####.", "#4553#", "#5543#", "#4432#", "#3321#", ".####."]; Q = ["######", "#5554#", "#5443#", "#4433#", "#4332#", "######"]
for k, sd in enumerate('nswe'):
    curb(k, 2, sd, False, [B[0], B[5], B[4], B[1]], W_, B); curb(k, 3, sd, True, [B[0], B[5], B[4], B[1]], W_, B)
    curb(4 + k, 2, sd, False, [I[0], I[5], I[3], I[1]], Q, I); curb(4 + k, 3, sd, True, [I[0], I[5], I[3], I[1]], Q, I)
for k in range(4):                                                           # moss on the fen's curb, in clumps
    r = random.Random(40 + k)
    for cy in (2, 3):
        m = r.randrange(0, 12)
        for b in range(m, min(16, m + 4)): x, y = [(b, 0), (b, 12), (0, b), (15, b)][k]; dot(k, cy, x, y, MO[2]); x, y = [(b, 1), (b, 13), (1, b), (14, b)][k]; b % 3 and dot(k, cy, x, y, MO[3 if k in (0, 2) else 1])
wl = [(5, B[0]), (6, B[4]), (7, B[3]), (8, B[3]), (9, B[2]), (10, B[0])]; front(0, False, [B[1], B[3], B[2], B[0]], wl, ((112, 150, 140), (150, 190, 176)), (10, 22, 26)); front(1, True, [B[1], B[3], B[2], B[0]], wl, ((112, 150, 140), (150, 190, 176)), (10, 22, 26))
sl = [(3, K[0]), (4, K[6]), (5, K[5]), (6, K[4]), (7, K[4]), (8, K[4]), (9, K[2]), (10, K[2]), (11, K[1]), (12, K[0])]; front(4, False, [K[4], K[5], K[3], K[0]], sl, (F[4], F[5]), (40, 6, 4)); front(5, True, [K[4], K[5], K[3], K[0]], sl, (F[4], F[5]), (40, 6, 4))
for k, sd in enumerate('wens'): sill(k, sd, [B[0], B[4], B[3], B[0]]); sill(4 + k, sd, [K[0], K[6], K[4], K[0]])


if len(sys.argv) > 1 and sys.argv[1] == 'look':
    P = Image.new('RGBA', (20 * 16, 25 * 16), (30, 58, 62, 255)); P.paste((214, 84, 26, 255), (0, 200, 320, 400)); r = random.Random(3)
    def lay(cells, across, o, dy_):
        for (x, y) in sorted(cells, key=lambda q: q[1]): v = r.randrange(4); P.alpha_composite(S.crop((o + v * 16, 0 if across else 16, o + v * 16 + 16, 16 if across else 32)), (x * 16, (y + dy_) * 16))
        for (x, y) in cells:
            for k, (dx, dy) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
                if (x + dx, y + dy) not in cells: P.alpha_composite(S.crop((o + k * 16, 48 if (x + y * 2) % 3 == 0 else 32, o + k * 16 + 16, 64 if (x + y * 2) % 3 == 0 else 48)), (x * 16, (y + dy_) * 16))
            if (x, y + 1) not in cells: f = 1 if x % 3 == 0 else 0; P.alpha_composite(S.crop((o + f * 16, 64, o + f * 16 + 16, 80)), (x * 16, (y + dy_) * 16 + 16))
    for o, d in ((0, 0), (64, 12)): lay({(x, y) for x in range(1, 11) for y in range(1, 4)}, True, o, d); lay({(x, y) for x in range(14, 17) for y in range(1, 10)}, False, o, d); lay({(x + q, y + 6 + q // 2) for x in range(3) for y in range(3) for q in range(0, 7)}, True, o, d)
    P.resize((960, 1200), 0).save('/tmp/lands/deck.png'); print('/tmp/lands/deck.png')
else: S.save(os.path.join(R, 'assets/world/deck280.png')); print('installed', S.size)
