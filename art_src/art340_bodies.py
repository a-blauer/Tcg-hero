"""1.23.0: where every creature's body is, for whatever is shot, swung or thrown at it (src/hurt_shape.gd, class HurtShape).

  python3 art340_bodies.py            writes ../data/bodies.json and ../data/stops.json
  python3 art340_bodies.py look [names]   draws the shapes over the pictures, to /tmp/bodies.png

Run it after any change to a creature's sheet. For each sheet and each side it is seen from (s side on, f coming, b going): a stack of bars, [top, bottom, left, right] in the
sheet's own pixels, counted from the point between its feet (the middle of the cell, three rows up from its foot; up is less than nothing). It is taken from what is
opaque in most of its standing and walking pictures, so a tail that swings or a blade that sticks out is not part of it. Where it stands, draws back or strikes in quite
another shape than it walks (a snake coils), that has a stack of its own (MORE). A boss's sheet of acts ("a") has one stack a picture. A stack is written as one flat list.

data/stops.json: which things to gather stop a shot, and how wide each is at the height a shot flies (13 pixels up), left and right of its foot. Wood, stone, ore, crystal and
whatever is kept in barrels do; nothing that is soft does, however tall (grass, wheat, bushes, thickets, hay, mushrooms, crops): a shot goes through it.
"""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, '..', 'assets', 'creatures'); OUT = os.path.join(HERE, '..', 'data', 'bodies.json')
VIEWS = {'s': [0, 1, 2, 3, 4, 5, 15, 16, 17, 18], 'f': [11, 12, 19], 'b': [13, 14, 20]}
MORE = {'s': {'s0': [0, 1], 's1': [2, 3, 4, 5, 15, 16, 17, 18], 's2': [6, 9], 's3': [7, 10], 's4': [8]}, 'f': {'f2': [21], 'f3': [22]}, 'b': {'b2': [23], 'b3': [24]}}      # (HurtShape.WHICH says which picture goes by which)

def cell_of(im, name):
    if name.endswith('_act'): return 208
    w, h = im.size
    for n in (25, 15, 21):                                   # columns: 25 since 1.17.0, 15 for the lords and a few
        if w % n == 0 and h % (w // n) == 0: return w // n
    raise SystemExit('what is the cell of ' + name + '?')

def bars(occ, cell):
    """occ: how often each pixel is opaque, 0 to 1. The stack of bars over it."""
    body = occ >= (0.4 if cell < 120 else 0.2); foot = cell - 3; rows = np.nonzero(body.sum(1) >= 2)[0]
    if len(rows) == 0: return []
    y0, y1 = int(rows[0]), int(rows[-1]) + 1; tall = y1 - y0; n = max(1, int(round(tall / (7.0 if cell < 120 else (8.0 if cell < 200 else 9.0))))); out = []
    for i in range(n):
        a = y0 + int(round(tall * i / n)); b = y0 + int(round(tall * (i + 1) / n)); part = body[a:b]
        if part.size == 0 or not part.any(): continue
        fill = part.mean(0); cols = np.nonzero(fill >= (0.45 if cell < 120 else 0.3))[0]
        if len(cols) == 0: cols = np.nonzero(fill > 0)[0]
        x0, x1 = int(cols[0]), int(cols[-1]) + 1
        if x1 - x0 < 6: m = (x0 + x1) / 2.0; x0, x1 = int(m - 3), int(m + 3)
        out.append([a - foot, b - foot, x0 - cell // 2, x1 - cell // 2])
    wide = max(r[3] for r in out) - min(r[2] for r in out)
    if wide < 12: q = (12 - wide + 1) // 2; out = [[r[0], r[1], r[2] - q, r[3] + q] for r in out]      # (a thin snake coming at you is still something you can hit)
    if out[-1][1] - out[0][0] < 12: out[0][0] = out[-1][1] - 12
    # two bars alike are one
    k = 0
    while k < len(out) - 1:
        p, q = out[k], out[k + 1]
        if abs(p[2] - q[2]) <= 1 and abs(p[3] - q[3]) <= 1: out[k] = [p[0], q[1], min(p[2], q[2]), max(p[3], q[3])]; del out[k + 1]
        else: k += 1
    return out

def same(L, cell, bar):
    """How much of a picture (most of L) and of its bars is common to both, 0 to 1."""
    body = np.mean(L, axis=0) >= 0.4; m = np.zeros_like(body); foot = cell - 3
    for y0, y1, x0, x1 in bar: m[max(0, y0 + foot):y1 + foot, max(0, x0 + cell // 2):x1 + cell // 2] = True
    return (body & m).sum() / max(1, (body | m).sum())

def shape(path, name):
    im = Image.open(path).convert('RGBA'); cell = cell_of(im, name); a = np.asarray(im)[:, :, 3] > 127
    if name.endswith('_act'):
        cols, rows = im.size[0] // cell, im.size[1] // cell; out = {}
        for i in range(cols * rows):
            c = a[i // cols * cell:i // cols * cell + cell, i % cols * cell:i % cols * cell + cell]
            if c.any(): out[str(i)] = bars(c.astype(float), cell)
        return {'cell': cell, 'a': out}
    n = im.size[0] // cell; out = {'cell': cell}
    for v, F in VIEWS.items():
        F = [f for f in F if f < n]; L = [a[:cell, f * cell:f * cell + cell] for f in F]; L = [m for m in L if m.any()]
        if not L: continue
        out[v] = bars(np.mean(L, axis=0), cell)
        for k, G in MORE[v].items():
            G = [a[:cell, f * cell:f * cell + cell] for f in G if f < n]; G = [m for m in G if m.any()]
            if not G: continue
            own = bars(np.mean(G, axis=0), cell)
            if own and same(G, cell, own) - same(G, cell, out[v]) > 0.13: out[k] = own
    return out

def names():
    out = []
    for d in ('', 'beasts', 'chiefs'):
        p = os.path.join(C, d)
        if os.path.isdir(p): out += [(d + '/' if d else '') + f[:-4] for f in sorted(os.listdir(p)) if f.endswith('.png') and not f.endswith('_open.png')]
    return out

def look(want):
    N = [n for n in names() if (not want and not n.endswith('_act')) or n in want or n.replace('foe_', '') in want]; tiles = []
    for n in N:
        im = Image.open(os.path.join(C, n + '.png')).convert('RGBA'); s = shape(os.path.join(C, n + '.png'), n); cell = s['cell']
        for v, f in ([(k, {'s': 2, 'f': 11, 'b': 13, 's0': 0, 's1': 3, 's2': 6, 's3': 7, 's4': 8, 'f2': 21, 'f3': 22, 'b2': 23, 'b3': 24}[k]) for k in s if k != 'cell'] if 'a' not in s else [(k, int(k)) for k in s['a']]):
            cols = im.size[0] // cell; pic = im.crop((f % cols * cell, f // cols * cell, f % cols * cell + cell, f // cols * cell + cell)); bg = Image.new('RGBA', (cell, cell), (70, 84, 60, 255)); bg.alpha_composite(pic); ov = Image.new('RGBA', (cell, cell), (0, 0, 0, 0)); px = ov.load()
            for y0, y1, x0, x1 in (s.get(v) or s.get('a', {}).get(v) or []):
                for y in range(y0 + cell - 3, y1 + cell - 3):
                    for x in range(x0 + cell // 2, x1 + cell // 2):
                        if 0 <= x < cell and 0 <= y < cell and (y in (y0 + cell - 3, y1 + cell - 4) or x in (x0 + cell // 2, x1 + cell // 2 - 1)): px[x, y] = (255, 60, 60, 255)
            bg.alpha_composite(ov); tiles.append(bg)
    W = 1500; x = y = h = 0; sheet = Image.new('RGBA', (W, 6000), (30, 30, 34, 255))
    for t in tiles:
        if x + t.size[0] > W: x = 0; y += h + 2; h = 0
        sheet.paste(t, (x, y)); x += t.size[0] + 2; h = max(h, t.size[1])
    sheet.crop((0, 0, W, y + h)).save('/tmp/bodies.png'); print('/tmp/bodies.png', W, y + h, len(tiles))

SOFT = ('fiber', 'berries', 'frostberry', 'woad', 'marigold', 'madder', 'saffron', 'mushroom', 'glowcap', 'pumpkin', 'lotus', 'wheat', 'barley', 'coconut', 'chili', 'yam', 'starfruit')

def stops():
    P = json.load(open(os.path.join(HERE, '..', 'data', 'props.json'))); W = os.path.join(HERE, '..', 'assets'); pics = {}; out = {}
    def sheet(n):
        if n not in pics: pics[n] = np.asarray(Image.open(os.path.join(W, n + '.png')).convert('RGBA'))[:, :, 3] > 127
        return pics[n]
    for k, m in P.items():
        h = m.get('harvest')
        if not h or not m.get('solid') or h in SOFT: continue
        w, t = int(m['w']), int(m['h']); base = -int(m['oy']) if 'oy' in m else t - 2; mid = -int(m['ox']) if 'ox' in m else w // 2; own = m.get('own')
        at = [(m.get('sheet', 'world/looks'), a, b) for a, b in m.get('looks', [])] or [(own[0], own[1], own[2]) if own else (m.get('sheet', 'world/props'), m['x'], m['y'])]; L = []
        for n, x, y in at:
            a = sheet(n)[y:y + t, x:x + w][max(0, base - 17):max(1, base - 8)]
            if a.size == 0 or not a.any(): continue
            c = np.nonzero(a.mean(0) >= 0.34)[0]
            if len(c): L.append((int(c[0]) - mid, int(c[-1]) + 1 - mid))
        if k.startswith('tree_'): L = [(max(v[0], -6), min(v[1], 6)) for v in L]      # the trunk of a tree, not its lowest branches
        if L: q = [int(round(np.mean([v[i] for v in L]))) for i in (0, 1)]; out[k] = [max(-24, q[0]), min(24, q[1])] if m.get('chips') or m.get('across') and len(m['across']) == 2 else q
    json.dump(out, open(os.path.join(HERE, '..', 'data', 'stops.json'), 'w'), separators=(',', ':')); print(len(out), 'things stop a shot'); return out

def main():
    stops(); D = {}
    for n in names():
        s = shape(os.path.join(C, n + '.png'), n); flat = lambda b: [q for r in b for q in r]
        D[n] = {k: v if k == 'cell' else (flat(v) if k != 'a' else {i: flat(b) for i, b in v.items()}) for k, v in s.items()}
    lines = ',\n'.join(json.dumps(k) + ': ' + json.dumps(v, separators=(',', ':')) for k, v in D.items())
    open(OUT, 'w').write('{\n' + lines + '\n}\n'); print(len(D), 'sheets,', os.path.getsize(OUT) // 1024, 'KB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'look': look(sys.argv[2:])
    else: main()
