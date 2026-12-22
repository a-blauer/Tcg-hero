# 1.7.0: props for the dressed zones: hedgerow (pieces that run together into one hedge), plowed furrows that lie flat on the soil, a field gate.
# They go in band 170 at the foot of assets/world/props.png; data/props.json gets an entry for each ("flat": drawn on the ground, under everyone).
# Rerun: python3 art_src/art170_props.py
import json, math, os, random
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
PAL = {k: [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in v] for k, v in json.load(open(ROOT + 'data/palette.json'))['ramps'].items()}
OUT = {}


def canvas(w, h): return np.zeros((h, w, 4), np.uint8)
def px(a, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x] = c + (255,)
def outline(a, c):
    m = a[..., 3] > 0; e = np.zeros_like(m); e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]; a[e & ~m] = c + (255,)
def hedge(seed, bloom=None):
    """A clump of clipped hawthorn: square-shouldered, leafy on top, dark at the foot. Set a tile apart they close up into a hedge."""
    W, H = 26, 28; a = canvas(W, H); r = random.Random(seed); L = PAL['leaf']; D = PAL['leaf_dark']; n = len(L); lum = np.full((H, W), -1.); 
    for i in range(46):                                                                       # leaf clumps from the back to the front, each lit from the upper left
        k = i / 45; x = 13 + r.uniform(-1, 1) * 9.6; y = 6 + k * 17 + r.uniform(-1.5, 1.5); q = r.uniform(2.4, 3.8)
        for j in range(-4, 5):
            for p in range(-4, 5):
                if p * p + j * j <= q * q:
                    X, Y = int(x + p), int(y + j)
                    if 1 <= X < W - 1 and 1 <= Y < H - 2: l = (-p * .5 - j * .85) / q; lum[Y, X] = .60 - k * .42 + l * .26 + (.1 if Y < 7 else 0)
    for Y in range(H):
        for X in range(W):
            v = lum[Y, X]
            if v > -1: a[Y, X] = (L[min(n - 1, max(2, int(v * n + .6)))] if v > .22 else D[max(1, min(len(D) - 1, int((v + .25) * 6)))]) + (255,)
    for i in range(9): X, Y = r.randint(3, W - 4), r.randint(3, 15); a[Y, X, 3] and px(a, X, Y, L[-1])
    if bloom:
        for i in range(6): X, Y = r.randint(3, W - 4), r.randint(4, 18); 0 < lum[Y, X] and [px(a, X + o, Y + q, PAL[bloom][-1 if (o + q) % 2 == 0 else -2]) for o, q in ((0, 0), (1, 0), (0, 1))]
    outline(a, D[0]); return a
def furrow(w):
    """Two plowed ridges to a tile, seamless from side to side: lit along the crest, dark in the trough, a clod here and there."""
    a = canvas(w, 16); S = PAL['soil']; n = len(S); r = random.Random(w)
    for x in range(w):
        for row in range(2):
            y0 = row * 8 + 1 + (1 if math.sin(x * math.tau / 32 + row * 2) > .55 else 0)
            for q, v in ((0, 4), (1, 5), (2, 4), (3, 3)): px(a, x, y0 + q, S[min(n - 1, v)])
            px(a, x, y0 + 5, S[1]); px(a, x, y0 + 4, S[2])
    for _ in range(w // 5): x, y = r.randint(0, w - 2), r.choice((2, 10)) + r.randint(0, 1); px(a, x, y, S[min(n - 1, 6)]); px(a, x + 1, y, S[min(n - 1, 5)])
    return a
def gate():
    """A five-barred gate standing open against its post."""
    W, H = 34, 26; a = canvas(W, H); B = PAL['wood_light']; K = PAL['wood_dark']
    def bar(x0, y0, x1, y1, w=2):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            for q in range(w): px(a, x0 + (x1 - x0) * i / max(1, n - 1), y0 + (y1 - y0) * i / max(1, n - 1) + q, B[-2] if q == 0 else B[2])
    for y in (7, 11, 15, 19): bar(4, y, 29, y)
    bar(5, 20, 28, 8)
    for x in (2, 28):
        for y in range(3, 25):
            for q in range(4): px(a, x + q, y, (B[-1], B[-2], B[2], K[2])[q] if y > 4 else B[-1])
    outline(a, K[0]); return a


def main():
    for i in range(4): OUT['hedge%d' % i] = (hedge(5 + i * 3, (None, 'petal_white', None, 'berry')[i]), {'solid': 0, 'sway': True})
    OUT['furrow1'] = (furrow(16), {'solid': 0, 'flat': True}); OUT['furrow4'] = (furrow(64), {'solid': 0, 'flat': True}); OUT['field_gate'] = (gate(), {'solid': 0})
    path = ROOT + 'assets/world/props.png'; pj = ROOT + 'data/props.json'; im = np.array(Image.open(path).convert('RGBA')); P = json.load(open(pj)); old = [v for v in P.values() if v.get('band') == 170]
    y0 = min([v['y'] for v in old], default=im.shape[0]); im = im[:y0]; P = {k: v for k, v in P.items() if v.get('band') != 170}; bh = max(a.shape[0] for a, _ in OUT.values()) + 2; band = np.zeros((bh, im.shape[1], 4), np.uint8); x = 0
    for k, (a, o) in OUT.items():
        h, w = a.shape[:2]; band[:h, x:x + w] = a; P[k] = {'x': x, 'y': y0, 'w': w, 'h': h, 'solid': 0, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'band': 170, **o}; x += w + 2
    Image.fromarray(np.vstack([im, band])).save(path); json.dump(P, open(pj, 'w')); print('band at', y0, 'width used', x)
    s = Image.new('RGB', (420, 110), (96, 160, 74))
    for i in range(12): h = Image.fromarray(OUT['hedge%d' % [0, 1, 2, 0, 3, 2, 1, 0, 2, 2, 3, 0][i]][0]); s.paste(h, (10 + i * 16 + (i * 7 % 5) - 2, 10 + (i // 5) * 6), h)
    for j in range(3): f = Image.fromarray(OUT['furrow4'][0]); s.paste(f, (230, 10 + j * 16), f); s.paste(f, (294, 10 + j * 16), f)
    g = Image.fromarray(OUT['field_gate'][0]); s.paste(g, (240, 70), g); s.resize((1260, 330), 0).save('/tmp/hedge.png')


main()
