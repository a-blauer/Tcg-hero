"""The page of the lift (assets/ui/desk_lift.png): the ground under the shop cut open, a band for each layer in its own rock, with the shaft going down at the left.
    python3 art530_lift.py [look]"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art180_walls import ramp, ROOT
from scipy import ndimage as nd
def patches(seed):
    """Where a layer has another rock in it: patches with ragged edges, not boxes."""
    g = np.random.RandomState(seed).rand(12, 26); y, x = np.mgrid[0:60, 0:420]; a = nd.map_coordinates(g, [y / 13. + 1, x / 30. + 1], order=1); g2 = np.random.RandomState(seed + 9).rand(20, 80); return a * .8 + nd.map_coordinates(g2, [y / 4. + 1, x / 6. + 1], order=1) * .2
Z = ['meadow', 'forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra']
W, H = 609, 305; BX, BW, BY, BH = 74, 316, 45, 20
def R(n): return [tuple(int(v) for v in c) for c in ramp(n)]
def main():
    im = Image.new('RGB', (W, H)); px = im.load(); rs = np.random.RandomState(3)
    sky = [(26, 28, 72), (36, 40, 92), (52, 58, 118), (78, 86, 148), (116, 122, 176)]
    for y in range(H):
        for x in range(W): px[x, y] = sky[min(4, y // 9)] if y < BY else (22, 17, 28)
    for k in range(40): x, y = rs.randint(0, 400), rs.randint(0, 26); px[x, y] = (226, 230, 255) if k % 3 else (160, 170, 220)
    d = ImageDraw.Draw(im)
    # houses against the evening sky, the shop in the middle over the shaft
    def house(x, w, h, wall, roof, lit):
        y = BY - h; d.rectangle([x, y, x + w - 1, BY - 1], fill=wall); up = int(w * .42)
        for r in range(up): half = (w / 2. + 2) * (r + 1) / up; d.line([x + w / 2. - half, y - up + r, x + w / 2. + half - 1, y - up + r], fill=roof if r % 3 else tuple(int(v * .82) for v in roof))
        for q in lit: d.rectangle([x + q[0], y + q[1], x + q[0] + 3, y + q[1] + 4], fill=(255, 214, 120)); d.rectangle([x + q[0], y + q[1], x + q[0] + 3, y + q[1]], fill=(255, 240, 180))
    for x, w, h in ((132, 26, 12), (166, 20, 15), (196, 30, 11), (236, 22, 16), (268, 28, 12), (306, 22, 14), (338, 30, 11), (374, 20, 15)): house(x, w, h, (52, 42, 70), (38, 28, 54), [(5, 3)] if x % 3 else [(4, 4), (12, 4)])
    house(24, 74, 24, (150, 104, 66), (150, 52, 48), []); wd = R('wood')
    for x in range(26, 97, 12): d.line([x, BY - 24, x, BY - 1], fill=wd[1])
    d.rectangle([24, BY - 24, 97, BY - 23], fill=wd[4]); d.rectangle([64, BY - 17, 88, BY - 6], fill=(40, 28, 40)); d.rectangle([65, BY - 16, 87, BY - 7], fill=(255, 208, 120)); d.line([76, BY - 16, 76, BY - 7], fill=wd[1]); d.rectangle([40, BY - 16, 51, BY - 1], fill=(58, 36, 30)); d.rectangle([42, BY - 14, 49, BY - 1], fill=(96, 60, 40)); d.rectangle([48, BY - 8, 48, BY - 7], fill=(255, 220, 130))
    im.paste(Image.open(ROOT + '/assets/ui/cut.png').convert('RGB').crop((249, 336 - BY, 249 + BX + BW + 1, 336)), (0, 0)); px = im.load()      # the street over it, out of the great picture (art560_cut.py)
    for i, z in enumerate(Z):
        pt = patches(40 + i)
        t = np.asarray(Image.open(ROOT + '/assets/dig/%s_tops.png' % z).convert('RGB')).astype(float); f = np.asarray(Image.open(ROOT + '/assets/dig/%s_faces.png' % z).convert('RGB')).astype(float); fl = np.asarray(Image.open(ROOT + '/assets/dig/%s_floors.png' % z).convert('RGB')).astype(float); y0 = BY + i * BH; n = np.convolve(rs.rand(W + 40), np.ones(17) / 17, 'same')
        for y in range(y0, min(H, y0 + BH + 3)):
            for x in range(0, BX + BW + 1):
                edge = y0 + 2.6 * math.sin(x * .05 + i * 2.1) * .6 + (n[x + 10] - .5) * 9
                if y < edge and i > 0: continue
                k = 1 if pt[min(59, max(0, y - y0 + 10)), x] < .60 else (2 if i % 2 else 7); X = (k * 256 + (x + i * 37) % 256); c = t[(y + i * 53) % 256, X] * .80
                if y < edge + 1.4: c = f[2 + 40, x % 128] * .9 if i else f[1 + 40, x % 128]
                elif y < edge + 2.6: c = c * .55
                px[x, y] = tuple(int(min(255, v)) for v in c)
        for k in range(3):                                                        # a few caverns cut through
            cx = BX + 40 + ((k * 113 + i * 61) % (BW - 70)); rx, ry = 11 + (k * 7 + i * 3) % 12, 4 + (k + i) % 3; cy = y0 + 11
            for y in range(cy - ry, cy + ry + 1):
                for x in range(cx - rx, cx + rx + 1):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and x < BX + BW: g = fl[(y * 3) % 256, (2 * 256 + (x * 3) % 256)]; px[x, y] = tuple(int(v * (.42 if y < cy + ry * .35 else .95)) for v in g)
    # the bottom, and what may be there
    d.rectangle([0, BY + 12 * BH + 2, BX + BW, H], fill=(16, 13, 22)); g = R('gold')
    for k in range(60): x = rs.randint(0, BX + BW); y = rs.randint(BY + 12 * BH + 4, H); px[x, y] = g[rs.randint(1, 5)]
    # the shaft
    sx = 30
    for y in range(BY, H):
        for x in range(sx, sx + 30): e = min(x - sx, sx + 29 - x); px[x, y] = wd[3] if e == 0 else (wd[1] if e == 1 else ((38, 28, 34) if (y // 5) % 2 else (30, 22, 30)))
        px[sx + 14, y] = R('straw')[3] if (y % 4) else R('straw')[1]
        if (y - BY) % 20 == 18:
            for x in range(sx, sx + 30): px[x, y] = wd[2]; px[x, y + 1 if y + 1 < H else y] = wd[0]
    # the board at the right, where the layer you point at is described
    x0 = BX + BW + 1
    for y in range(H):
        for x in range(x0, W): b = (x - x0) // 24; e = (x - x0) % 24; c = np.array(wd[3 if (b * 7) % 3 else 2], float) * (.62 + .05 * ((b * 5) % 3)); c = c * .6 if e == 0 else c; c = c * .92 if (x * 7 + y * 3 + b * 11) % 37 < 2 else c; px[x, y] = tuple(int(v) for v in c)
    for y in range(H): px[x0, y] = (20, 14, 20); px[x0 + 1, y] = wd[4]
    im.save(ROOT + '/assets/ui/desk_lift.png')
    if 'look' in sys.argv: im.resize((W * 2, H * 2), 0).save('/tmp/dg0/lift.png')
main()
