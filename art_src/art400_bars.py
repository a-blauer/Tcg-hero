"""Works out again where every body is (the stack of bars that shots, blades and blasts ask for: HurtShape), from the finished pictures: nothing is drawn. Four seconds for all of them.
    python3 art400_bars.py            after changing `bars` in art340_bodies.py; it says which ones came out differently
"""
import glob, json, os, time
import numpy as np
from PIL import Image
from art340_bodies import bars
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '..', 'assets', 'clay'); DATA = os.path.join(HERE, '..', 'data', 'clay')


def again(name):
    p = os.path.join(DATA, name + '.json'); d = json.load(open(p)); z = d['sizes']['']; im = np.asarray(Image.open(os.path.join(ART, name + '.png')).convert('RGBA'))[..., 3] > 127; new = {}
    for anim in z['b']:
        new[anim] = []
        for j in range(5):
            L = []
            for i in range(z['a'][anim][0]):
                k = (z['a'][anim][1 + j] + i) * 6; x, y, w, h, ox, oy = z['f'][k:k + 6]; L.append((im[y:y + h, x:x + w], ox, oy))
            x0 = min(q[1] for q in L); x1 = max(q[1] + q[0].shape[1] for q in L); y0 = min(q[2] for q in L); y1 = max(q[2] + q[0].shape[0] for q in L)
            half = max(-x0, x1, 8) + 1; cell = max(2 * half, -y0 + max(y1, 0) + 5); occ = np.zeros((len(L), cell, cell), bool); foot = cell - 3
            for q, (c, ox, oy) in enumerate(L):
                c = c[:max(0, 3 - oy)] if oy + c.shape[0] > 3 else c; occ[q, foot + oy:foot + oy + c.shape[0], cell // 2 + ox:cell // 2 + ox + c.shape[1]] = c
            new[anim].append([int(v) for r in bars(occ.mean(0), cell) for v in r])
    if new == z['b']: return False
    z['b'] = new
    with open(p, 'w') as f: json.dump(d, f, separators=(',', ':'))
    return True


if __name__ == '__main__':
    t = time.time(); names = sorted(os.path.relpath(p, DATA)[:-5] for p in glob.glob(os.path.join(DATA, '**', '*.json'), recursive=True)); ch = [n for n in names if again(n)]
    print('%d of %d changed, %.0fs: %s' % (len(ch), len(names), time.time() - t, ' '.join(ch)))
