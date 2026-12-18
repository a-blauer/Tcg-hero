# 0.92.6: creature anatomy from real reference silhouettes. Side-view silhouettes traced from PhyloPic (all CC0, see ref94/CREDITS.txt)
# give each animal its true proportions and outline; the card is then painted on that shape: far legs set back in shadow, near
# legs and other overlapping forms as separate parts (so they get seams and cast shadows), colour zones (belly, mane, socks, horns),
# and the face drawn at the reference's eye.
import os
import numpy as np
from PIL import Image
from art93_kit import *                  # noqa: F401,F403
from art93_kit import HW, HH, S, OY, W, H

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref94')
_cache = {}


def load(name, flip=False):
    key = (name, flip)
    if key not in _cache:
        a = np.array(Image.open(os.path.join(REF, name + '.png')).convert('L')).astype(float)
        m = a < 128
        ys, xs = np.nonzero(m)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        if flip: a = a[:, ::-1]
        _cache[key] = 1.0 - a / 255.0                                       # coverage, 1 = inside
    return _cache[key]


class Sil:
    """A reference silhouette fitted into a box of the card (master coords). u, v in 0..1 address the silhouette's own box."""
    def __init__(self, name, box, flip=False, align='bottom', sx=1.0, rot=0.0):
        cv = load(name, flip)
        h, w = cv.shape
        x0, y0, x1, y1 = box
        s = min((x1 - x0) / w, (y1 - y0) / h)
        self.w, self.h = w * s * sx, h * s
        self.x0 = (x0 + x1) / 2 - self.w / 2 if align != 'left' else x0
        self.y0 = y1 - self.h if align == 'bottom' else (y0 + y1) / 2 - self.h / 2
        W4, H4 = max(1, int(round(self.w * S))), max(1, int(round(self.h * S)))
        im = Image.fromarray((cv * 255).astype(np.uint8)).resize((W4, H4), Image.LANCZOS)
        big = np.zeros((HH, HW), bool)
        X, Y = int(round(self.x0 * S)), int(round((self.y0 + OY) * S))
        sub = np.array(im) >= 128
        ys0, xs0 = max(0, Y), max(0, X); ys1, xs1 = min(HH, Y + H4), min(HW, X + W4)
        big[ys0:ys1, xs0:xs1] = sub[ys0 - Y:ys1 - Y, xs0 - X:xs1 - X]
        self.m = big

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def zone(self, pts):
        """A polygon given in the silhouette's own 0..1 coordinates, clipped to the silhouette."""
        return poly([self.P(u, v) for (u, v) in pts]) & self.m

    def zpoly(self, pts):
        return poly([self.P(u, v) for (u, v) in pts])

    def below(self, v):
        """Everything of the silhouette below a level (0..1)."""
        return self.zpoly([(-0.1, v), (1.1, v), (1.1, 1.2), (-0.1, 1.2)]) & self.m


def grid_preview(names, path='/tmp/rev/grid.png', k=4):
    """Each silhouette at k x with a 0.1 grid, for authoring zones."""
    from PIL import ImageDraw
    tiles = []
    for nm in names:
        flip = nm.endswith('<')
        cv = load(nm.rstrip('<'), flip)
        h, w = cv.shape; sc = 360.0 / max(w, h)
        im = Image.fromarray(((1 - cv) * 200 + 40).astype(np.uint8)).resize((int(w * sc), int(h * sc))).convert('RGB')
        d = ImageDraw.Draw(im)
        for i in range(11):
            x = int(i / 10 * (im.width - 1)); y = int(i / 10 * (im.height - 1))
            col = (255, 60, 60) if i % 5 == 0 else (90, 160, 255)
            d.line([(x, 0), (x, im.height)], fill=col); d.line([(0, y), (im.width, y)], fill=col)
            d.text((x + 2, 2), str(i), fill=(255, 255, 0)); d.text((2, y + 1), str(i), fill=(255, 255, 0))
        d.text((4, im.height - 12), nm, fill=(0, 255, 0))
        tiles.append(im)
    Wt = sum(t.width + 6 for t in tiles); Ht = max(t.height for t in tiles)
    out = Image.new('RGB', (Wt, Ht), (0, 0, 0)); x = 0
    for t in tiles: out.paste(t, (x, 0)); x += t.width + 6
    out.save(path)
