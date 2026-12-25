#!/usr/bin/env python3
"""1.17.0: the ground of the Glimmer Highlands (its square of assets/world/turf.png): mats of silver heath grow over the violet rock.
   It was violet from edge to edge. Works on the picture as it was painted by art171_ground.py; run it once after that.   `look` writes /tmp/heath.png."""
import json, os, random, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 512
from art270_paving import noise
def hx(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)
T = Image.open(R + '/assets/world/turf.png').convert('RGB'); x, y = json.load(open(R + '/data/turf.json'))['at']['crystal']; box = (x * S, y * S, x * S + S, y * S + S)
A = np.array(T.crop(box)); lum = A.astype(int).sum(-1); q = np.digitize(lum, np.percentile(lum, [6, 24, 50, 78, 95]))
heath = [hx(h) for h in ('515a82', '5b678e', '667398')]; r = random.Random(8); soft = noise(9, 5, 2); band = np.digitize(soft, [.36, .64])
n = noise(5, 77, 3); comb = np.zeros((S, S)); e = np.zeros(S)
i = 0
while i < S:                                                          # the edge of a mat is a comb of blade tips
    w = r.choice([1, 2, 2, 3]); h = r.uniform(0, .05); e[i:i + w] = h; i += w
for j in range(S): comb[j] = np.roll(e, (j // 6) * 37)
m = n + comb > .58; B = A.copy()
for t in range(3): B[m & (band == t)] = heath[t]
rim = m & ~np.roll(m, -1, 0); B[rim] = hx('3d4066'); lit = m & ~np.roll(m, 1, 0); B[lit] = hx('7685a8')
yy, xx = np.nonzero(m)
for k in r.sample(range(len(yy)), 3000):                               # tufts, and a few pale bells
    a, b = yy[k], xx[k]
    if m[(a - 3) % S, b] and m[(a + 1) % S, (b + 2) % S]:
        v = r.random(); c = hx('7888ac') if v < .62 else (hx('475078') if v < .93 else (hx('98a8c6') if v < .985 else hx('d2c4ee')))
        for d in range(r.choice([2, 2, 3])): B[(a - d) % S, b] = c
        
        if r.random() < .4: B[(a - 1) % S, (b + 2) % S] = c
im = Image.fromarray(B)
if len(sys.argv) > 1 and sys.argv[1] == 'look': im.resize((1024, 1024), 0).save('/tmp/heath.png'); print(m.mean())
else: T.paste(im, box[:2]); T.save(R + '/assets/world/turf.png'); print('installed', round(float(m.mean()), 2))
