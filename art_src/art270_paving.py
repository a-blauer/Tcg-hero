#!/usr/bin/env python3
"""1.17.0: the town's paving, painted into the two free squares of assets/world/turf.png (512 px each, so no repeat shows on a screen):
   cobble: the streets' setts, small rounded stones in wandering courses; tile: the square's flagstones, cut in many sizes and worn.
   They were one 128 px brick pattern each, which read as a wall laid flat.   `look` writes /tmp/paving.png instead of installing."""
import json, os, random, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 512
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def noise(cells, seed, octaves=2):
    out = np.zeros((S, S)); amp = 1.; rng = np.random.RandomState(seed)
    for o in range(octaves):
        n = cells * 2 ** o; g = rng.rand(n, n); t = np.arange(S) * n / S; i = np.floor(t).astype(int); f = t - i; f = f * f * (3 - 2 * f); a, b = i % n, (i + 1) % n
        out += amp * ((g[np.ix_(a, a)] * (1 - f) + g[np.ix_(a, b)] * f) * (1 - f[:, None]) + (g[np.ix_(b, a)] * (1 - f) + g[np.ix_(b, b)] * f) * f[:, None]); amp *= .5
    return (out - out.min()) / (out.max() - out.min())
def setts():
    """Rounded stones: the ground each is nearest to, less a joint; the courses rise and fall, and no two stones are the same width."""
    r = random.Random(5); pts = []; rows = 64; h = S / rows
    for j in range(rows):
        x = r.uniform(0, 8); left = S; ws = []
        while left > 6: w = r.choice([8, 9, 9, 10, 11, 12]); w = w if left - w > 6 else left; ws.append(w); left -= w
        for w in ws: pts.append(((x + w / 2 + r.uniform(-.7, .7)) % S, ((j + .5) * h + 2.2 * np.sin((x + w / 2) / S * 6.283 * 2 + j * .35) + r.uniform(-.7, .7)) % S, w)); x += w
    P = np.array(pts); d1 = np.full((S, S), 1e9); d2 = d1.copy(); who = np.zeros((S, S), int); Y, X = np.mgrid[0:S, 0:S] + .5
    for k, (px, py, w) in enumerate(P):                             # only the pixels near a stone, wrapped
        xs = (np.arange(int(px) - 14, int(px) + 15)) % S; ys = (np.arange(int(py) - 10, int(py) + 11)) % S; g = np.ix_(ys, xs)
        dx = np.abs(X[g] - px); dx = np.minimum(dx, S - dx); dy = np.abs(Y[g] - py); dy = np.minimum(dy, S - dy)
        d = np.maximum(dx / (w / 2.), 0) ** 2.6 + (dy / (h / 2.)) ** 2.6
        a, b, c = d1[g], d2[g], who[g]; near = d < a; b = np.where(near, a, np.minimum(b, d)); c = np.where(near, k, c); a = np.where(near, d, a); d1[g], d2[g], who[g] = a, b, c
    joint = (d1 > .92) | (d2 - d1 < .30); tone = np.array([r.choice([0, 0, 1, 1, 1, 2, 2, 3]) for _ in P])[who]
    ramp = [hx('73757e'), hx('7e8089'), hx('898b93'), hx('96989f')]; lit = hx('a9abb1'); dark = hx('6a6c75'); gap = hx('5a5c65'); moss = hx('5b6b4c'); moss2 = hx('6b7c54')
    out = np.zeros((S, S, 3)); 
    for i in range(4): out[tone == i] = ramp[i]
    up = np.roll(joint, 1, 0); lf = np.roll(joint, 1, 1); dn = np.roll(joint, -1, 0); rt = np.roll(joint, -1, 1)
    out[(up | lf) & ~joint] = out[(up | lf) & ~joint] * .62 + lit * .38; out[(dn | rt) & ~(up | lf) & ~joint] = dark; out[joint] = gap
    n = noise(6, 9); worn = noise(4, 21); out *= (1 + (np.digitize(worn, [.3, .5, .7]) - 1.5) * .030)[..., None]
    grow = (n > .70) & joint; out[grow] = moss; tuft = (n > .82) & joint & np.roll(joint, 1, 1); out[tuft] = moss2
    return out
def flags(cols=("a48b6c", "ad9474", "b69d7c", "bfa787", "7f6a50", "cdb797", "957d60"), seed=14, crack=.08, gone=0., earth="5b4a38", weed=("6f7a4c", "86935a"), grown=.80):
    """Flagstones laid as a mason lays them: the biggest that fits, broken joints, a few small ones to fill; each its own shade, some cracked."""
    U = 64; r = random.Random(seed); own = -np.ones((U, U), int); st = []; kinds = [(4, 3), (3, 3), (4, 2), (3, 2), (2, 3), (2, 2), (3, 2), (2, 2), (2, 1), (1, 2), (1, 1)]
    for j in range(U):
        for i in range(U):
            if own[j, i] >= 0: continue
            opts = kinds[:]; r.shuffle(opts); opts.sort(key=lambda k: -(k[0] * k[1]) * r.uniform(.35, 1))
            for w, h in opts:
                cells = [((j + b) % U, (i + a) % U) for a in range(w) for b in range(h)]
                if j + h > U and j < U - 4: continue
                if all(own[c] < 0 for c in cells):
                    for c in cells: own[c] = len(st)
                    st.append((i, j, w, h)); break
    out = np.zeros((S, S, 3)); ramp = [hx(q) for q in cols[:4]]; gap, lit, dark = (hx(q) for q in cols[4:])
    joint = np.zeros((S, S), bool)
    for k, (i, j, w, h) in enumerate(st):
        c = ramp[r.choice([0, 1, 1, 1, 2, 2, 2, 3])]; W, H = w * 8, h * 8; a = np.zeros((H, W, 3)); a[:] = c
        a[0, :] = gap; a[:, 0] = gap; a[1, 1:] = c * .5 + lit * .5; a[1:, 1] = c * .6 + lit * .4; a[H - 1, 1:] = dark; a[1:, W - 1] = dark * .5 + c * .5; g = np.zeros((H, W), bool); g[0, :] = True; g[:, 0] = True
        for q in ((1, 1), (1, W - 1), (H - 1, 1), (H - 1, W - 1)): a[q] = gap if r.random() < .7 else a[q]           # corners knocked off
        for _ in range(w * h // 2): y, x = r.randrange(2, max(3, H - 2)), r.randrange(2, max(3, W - 3)); a[y, x:x + r.choice([1, 2, 3])] = c * .93      # pits
        if w * h >= 6 and r.random() < crack:                                                                      # a crack across
            x = r.randrange(4, W - 4)
            for y in range(1, H): x = min(W - 2, max(1, x + r.choice([-1, 0, 0, 1]))); a[y, x] = dark * .8 + gap * .2
        if w * h <= 6 and r.random() < gone:                                                                       # a stone long gone: bare earth, its rim in shade
            a[:] = hx(earth); a[0, :] = gap * .8; a[:, 0] = gap * .8; a[1, 1:] = hx(earth) * .8; a[1:, 1] = hx(earth) * .85
            for _ in range(w * h * 2): a[r.randrange(2, H), r.randrange(2, W)] = hx(earth) * r.choice([.86, 1.12, 1.2])
        ys = np.arange(j * 8, j * 8 + H) % S; xs = np.arange(i * 8, i * 8 + W) % S; out[np.ix_(ys, xs)] = a; joint[np.ix_(ys, xs)] = g
    worn = noise(4, 33 + seed); out *= (1 + (np.digitize(worn, [.28, .5, .72]) - 1.5) * .035)[..., None]; n = noise(7, 41 + seed)
    out[(n > grown) & joint] = hx(weed[0]); out[(n > grown + .08) & joint & np.roll(joint, 1, 0)] = hx(weed[1]); return out
if __name__ == '__main__':
    im = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    A, B = im(setts()), im(flags())
    C = im(flags(("7d776c", "868074", "8f897c", "989285", "5a554d", "a7a194", "706a60"), 23, .22, .09, "4a4034", ("5c6a45", "74824f"), .66))      # the old stone of the outposts and ruins: cracked, some gone, weeds in the joints
    D = im(flags(("ab8a58", "b59463", "bf9f6d", "c9aa79", "836238", "dabd8c", "9b7b4b"), 31, .16, .05, "8a6a3c", ("d0b27c", "dcc08c"), .72))      # the Sunken Tomb: sandstone, sand in the joints
    if len(sys.argv) > 1 and sys.argv[1] == 'look':
        P = Image.new('RGB', (1280, 1280))
        for k, q in enumerate((A, B, C, D)): P.paste(q.crop((0, 0, 320, 320)).resize((640, 640), 0), (k % 2 * 640, k // 2 * 640))
        P.save('/tmp/paving.png')
    else:
        T = Image.open(R + '/assets/world/turf.png').convert('RGB')
        if T.height < 5 * S: T2 = Image.new('RGB', (4 * S, 5 * S)); T2.paste(T, (0, 0)); T = T2
        j = json.load(open(R + '/data/turf.json'))
        for nm, q, at in (('cobble', A, (2, 3)), ('tile', B, (3, 3)), ('ruin_floor', C, (0, 4)), ('tomb_floor', D, (1, 4))): T.paste(q, (at[0] * S, at[1] * S)); j['at'][nm] = list(at)
        T.save(R + '/assets/world/turf.png'); json.dump(j, open(R + '/data/turf.json', 'w')); print('installed', T.size)
