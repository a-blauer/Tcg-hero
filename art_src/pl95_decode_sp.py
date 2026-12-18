# python3 pl95_decode_sp.py <capture> '<json from PL.sheetSp>'  -- spell pictures drawn at S css px per pixel with a
# 4-wide swatch grid (SW css px each, slot 0 = key colour); read at pixel centres, snapped to the swatches.
import sys, json, os
import numpy as np
from PIL import Image
cap = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); J = json.loads(sys.argv[2])
S, SW, fs = J['S'], J['SW'], J['fs']
fy = J.get('fy', 1084 / 1245 if abs(fs - 0.87146) < 1e-3 else fs)
os.makedirs('pl95/sp', exist_ok=True)
def at(cx, cy, r=1):
    x, y = int(cx * fs), int(cy * fy)
    return cap[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3).mean(0)
for key, W, H, ncol, X0, Y0 in J['info']:
    pal = []
    for k in range(96):
        c = at(X0 + 136 * S + (k % 4) * SW + SW / 2, Y0 + (k // 4) * SW + SW / 2)
        if k > 0 and np.abs(c - pal[0]).sum() < 60: break
        pal.append(c)
    P = np.array(pal[1:]); ys, xs = np.mgrid[0:H, 0:W]
    px = cap[((Y0 + (ys + 0.5) * S) * fy).astype(int), ((X0 + (xs + 0.5) * S) * fs).astype(int)]
    idx = ((px[:, :, None, :] - P[None, None]) ** 2).sum(-1).argmin(-1)
    out = np.clip(np.round(P), 0, 255).astype(np.uint8)[idx]
    Image.fromarray(out).save('pl95/sp/%s.png' % key[3:])
    got = len(pal) - 1
    print(key, got, '' if got == min(ncol, 95) else '<-- expected %d' % ncol)
