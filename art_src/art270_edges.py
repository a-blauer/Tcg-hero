#!/usr/bin/env python3
"""1.17.0: where one ground meets another the edge ran in long straight lines and thin strips (the patches come from a coarse noise, cut along the
   roads). Here every edge between two grounds that grew there wanders by a tile or three, slivers go, and specks go. Plowed soil and what was laid
   (paths, floors) keep the edges they were given.   zone_dress.py calls soften() as it saves; `python3 art270_edges.py` did it once to what was
   already in data/dress.json (a zone that has been done is marked "soft")."""
import json, os, sys
import numpy as np, cv2
PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'dress.json'); LAID = ('soil', 'path', 'ruin_floor')
def noise(h, w, cell, seed):
    r = np.random.RandomState(seed); g = r.rand(h // cell + 4, w // cell + 4).astype(np.float32); n = cv2.resize(g, None, fx=cell, fy=cell, interpolation=cv2.INTER_CUBIC)[cell:cell + h, cell:cell + w]; return (n - .5) * 2
def soften(L, laid, seed=1):
    h, w = L.shape; Y, X = np.mgrid[:h, :w]
    dx = noise(h, w, 9, seed) * 3.2 + noise(h, w, 4, seed + 1) * 1.5; dy = noise(h, w, 9, seed + 2) * 3.2 + noise(h, w, 4, seed + 3) * 1.5
    S = L[np.clip(np.round(Y + dy), 0, h - 1).astype(int), np.clip(np.round(X + dx), 0, w - 1).astype(int)]
    hard = np.isin(L, laid); near = cv2.dilate(hard.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; out = np.where(near | np.isin(S, laid), L, S)
    for _ in range(2):                                                # each tile goes with most of those round it: no slivers, no steps of one
        best = np.zeros((h, w), np.int32); who = out.copy()
        for k in np.unique(out):
            c = cv2.boxFilter((out == k).astype(np.float32), -1, (3, 3), normalize=False, borderType=cv2.BORDER_REPLICATE); m = c > best + .5; best = np.where(m, c, best); who = np.where(m, k, who)
        out = np.where(near, out, who).astype(L.dtype)
    for k in np.unique(out):                                          # specks
        if k in laid: continue
        n, lab, st, _ = cv2.connectedComponentsWithStats((out == k).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            if st[i, 4] < 14:
                m = lab == i; ring = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~m; v = out[ring & ~np.isin(out, laid)]
                if len(v): out[m] = np.bincount(v).argmax()
    return out
def grid(g): L = np.zeros((max(g[0::4]) + 1, max(g[2::4]) + 6), np.uint8); [L.__setitem__((g[q], slice(g[q + 1], g[q + 2] + 1)), g[q + 3]) for q in range(0, len(g), 4)]; return L
def runs(L):
    out = []
    for y in range(L.shape[0]):
        r = L[y]; e = np.flatnonzero(np.diff(np.r_[-1, r.astype(int), -1]))
        for a, b in zip(e[:-1], e[1:]):
            if r[a]: out += [y, int(a), int(b) - 1, int(r[a])]
    return out
if __name__ == '__main__':
    D = json.load(open(PATH)); zs = [a for a in sys.argv[1:] if a != 'look'] or list(D)
    for i, z in enumerate(zs):
        d = D[z]
        if d.get('soft'): print(z, 'has been done'); continue
        L = grid(d['ground']); laid = [k for k, n in enumerate(d['kinds']) if n in LAID]; N = soften(L, laid, 31 + i * 7); print(z, L.shape, 'tiles changed', int((L != N).sum()), 'of', int((L > 0).sum()))
        if 'look' in sys.argv:
            from PIL import Image
            pal = np.random.RandomState(4).randint(60, 240, (20, 3)).astype(np.uint8); a = np.concatenate([pal[L[120:300, 380:640]], np.zeros((180, 4, 3), np.uint8), pal[N[120:300, 380:640]]], 1); Image.fromarray(a).resize((a.shape[1] * 3, a.shape[0] * 3), 0).save('/tmp/w_%s.png' % z)
        d['ground'] = runs(N); d['soft'] = 1
    if 'look' not in sys.argv: json.dump(D, open(PATH, 'w'), separators=(',', ':'))
