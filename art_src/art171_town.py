# 1.7.0: weathers the town's houses in assets/buildings/buildings.png: every roof tile, brick and stone its own shade, bare plaster braced with
# timber, stains under the eaves and ivy up a corner. Works from art_src/town171.png (the houses as first drawn), so it can be run again.
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'; SRC = R + 'art_src/town171.png'; OUT = R + 'assets/buildings/buildings.png'
if not os.path.exists(SRC): Image.open(OUT).save(SRC)
RP = json.load(open(R + 'data/palette.json'))['ramps']; H = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); RAMP = {n: [H(c) for c in v] for n, v in RP.items() if n not in ('neutral', 'ink', 'shadow') and not n.endswith('_h')}
AT = json.load(open(R + 'data/buildings_atlas.json')); a = np.array(Image.open(SRC).convert('RGBA')); lit = np.array(Image.open(R + 'assets/buildings/buildings_lit.png').convert('RGBA'))[..., 3] > 0
KEEP = ('stall', 'press', 'printer', 'master', 'ranch', 'farm', 'pen', 'stand', 'shelf', 'gather', 'blimp', 'arena')
names = [k for k in AT if k.startswith(('shop_', 'city', 'npc_ha', 'npc_ho', 'row', 'works_', 'north_gate')) and not any(q in k for q in KEEP)]
PALL = sorted({c for r in RAMP.values() for c in r})
def step(c, d, used):
    best = [(sum(x in used for x in r), n, r.index(c)) for n, r in RAMP.items() if c in r]
    if best: _, n, i = max(best); return RAMP[n][max(0, min(len(RAMP[n]) - 1, i + d))]
    t = [v * (1.1 if d > 0 else .88) for v in c]; return min(PALL, key=lambda u: sum((u[i] - t[i]) ** 2 for i in range(3)))
def leaf(i): return RAMP['leaf'][i]
for j, k in enumerate(names):
    m = AT[k]; x, y, w, h = m['x'], m['y'], m['w'], m['h']; q = a[y:y + h, x:x + w]; L = lit[y:y + h, x:x + w]; near = nd.binary_dilation(L, iterations=2); rg = np.random.RandomState(j * 7 + 3); solid = q[..., 3] > 240
    code = (q[..., 0].astype(int) << 16) | (q[..., 1].astype(int) << 8) | q[..., 2]; used = {tuple(int(v) for v in c) for c in np.unique(q[solid][:, :3], axis=0)}; o = q.copy()
    big = []
    for c in np.unique(code[solid]):
        if (code[solid] == c).sum() < 40: continue
        rgb_ = (int(c) >> 16, (int(c) >> 8) & 255, int(c) & 255); lb, n = nd.label((code == c) & solid)
        if sum(rgb_) < 120: continue
        for i, s in enumerate(nd.find_objects(lb)):
            t = lb[s] == i + 1; n_ = int(t.sum()); hh, ww = t.shape
            if 5 <= n_ <= 90 and ww <= 26 and hh <= 9 and not (near[s] & t).any():
                r = rg.rand(); d = -1 if r < .17 else (1 if r > .86 else 0)
                if d: o[s][t, :3] = step(rgb_, d, used)
            elif n_ > 90 and hh >= 9 and ww >= 9: big.append((s, t, rgb_))
    for s, t, c in big:                                                     # bare plaster and blank stone
        hh, ww = t.shape; bright = sum(c) > 560
        if not bright: continue
        d1 = step(c, -1, used); v = o[s]
        for i in range(ww):                                                 # damp under the eaves, and along the ground
            for e in range(1 + (i * 7 + j) % 5 // 2):
                if t[e, i] and rg.rand() < .7: v[e, i, :3] = d1
                if t[hh - 1 - e, i] and rg.rand() < .4: v[hh - 1 - e, i, :3] = d1
        if hh >= 12 and ww >= 12 and t[2:-2, 2:-2].mean() > .97:           # a brace across the corner of the frame
            wd = min(used, key=lambda u: abs(sum(u) - 190) + (0 if u[0] > u[2] + 14 else 400)); n = min(hh, ww, 14); left = s[1].start < w / 2
            for i in range(n):
                for z in range(2):
                    X = i + z if left else ww - 1 - i - z; Y = hh - 1 - i
                    if 0 <= X < ww and 0 <= Y < hh and t[Y, X]: v[Y, X, :3] = wd if z == 0 else step(wd, -1, used)
    if not k.startswith(('works', 'north', 'shop')) and rg.rand() < .55:     # ivy: up a corner, thinner as it climbs, clear of panes and doors
        side = rg.rand() < .5; col = np.where(solid[int(h * .8)])[0]
        if len(col):
            x0 = (col.min() if side else col.max()); top = int(h * (.42 + rg.rand() * .16)); base = int(np.where(solid[:, min(w - 1, max(0, x0 + (4 if side else -4)))])[0].max()) - 1; iv = np.zeros((h, w), bool)
            for Y in range(base, top, -1):
                u = (base - Y) / max(1, base - top); wd_ = 8 * (1 - u) + 1.5 + 2 * np.sin(Y * .8 + j)
                for i in range(int(max(1, wd_))):
                    X = x0 + (i if side else -i)
                    if 0 <= X < w and solid[Y, X] and not near[Y, X] and rg.rand() < .92 - u * .3: iv[Y, X] = True
            iv &= nd.uniform_filter(iv.astype(float), 3) > .34
            ed = iv & ~nd.binary_erosion(iv)
            for Y, X in zip(*np.where(iv)): r = rg.rand(); o[Y, X, :3] = leaf(1 if ed[Y, X] and r < .6 else (4 if r > .8 else (2 if r < .45 else 3)))
    a[y:y + h, x:x + w] = o
Image.fromarray(a).save(OUT); print(len(names), 'buildings')
if __name__ == '__main__':
    W = Image.new('RGB', (1900, 1500), (108, 146, 84)); X = Y = hh = 0; im = Image.fromarray(a)
    for k in [n for n in names if n.startswith(('row', 'npc_h', 'city2', 'city_'))][:70]:
        m = AT[k]; c = im.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h'])); c = c.resize((c.width * 2, c.height * 2), 0)
        if X + c.width > 1890: X = 0; Y += hh + 4; hh = 0
        W.paste(c, (X, Y), c); X += c.width + 4; hh = max(hh, c.height)
    W.save('/tmp/c1.png')
