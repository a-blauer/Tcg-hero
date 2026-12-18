# python3 pl95_decode3.py <capture> '<json from PL.sheet3>'  -- pictures drawn at S css px per art pixel, captured in a frame
# scaled by fs; each art pixel is read at its centre, each swatch (12 css px) at its centre; snapped to the exact swatches.
import sys, json
import numpy as np
from PIL import Image
cap = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); J = json.loads(sys.argv[2])
S, fs = J['S'], J['fs']
fy = J.get('fy', 1084 / 1245 if abs(fs - 0.87146) < 1e-3 else fs)        # the frame's own height rounding
def at(cx, cy, r=0):
    x, y = int(cx * fs), int(cy * fy)
    return cap[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3).mean(0)
for key, v, ncol, X0, Y0 in J['info']:
    pal = []
    for k in range(84):
        c = at(X0 + 112 * S + (k % 3) * 12 + 6, Y0 + (k // 3) * 12 + 6, 1)
        if k > 0 and np.abs(c - pal[0]).sum() < 60: break
        pal.append(c)
    P = np.array(pal); ys, xs = np.mgrid[0:112, 0:112]
    px = cap[((Y0 + (ys + 0.5) * S) * fy).astype(int), ((X0 + (xs + 0.5) * S) * fs).astype(int)]
    idx = ((px[:, :, None, :] - P[None, None]) ** 2).sum(-1).argmin(-1)
    out = np.zeros((112, 112, 4), np.uint8); out[..., :3] = np.clip(np.round(P), 0, 255).astype(np.uint8)[idx]; out[..., 3] = np.where(idx == 0, 0, 255)
    im = Image.fromarray(out); name = key[1:] if key.startswith('cf') else key
    im.save('pl95/%s.png' % name)
    got = len(pal) - 1; bb = im.getbbox()
    print(key, got, '' if got == min(ncol, 83) else '<-- expected %d' % ncol, bb)
