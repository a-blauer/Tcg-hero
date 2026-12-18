# 0.92.0 (cardsframe): small drawing helpers shared by the card frame and card picture generators.
# Everything is drawn straight onto an RGBA numpy array in palette colours, pixel by pixel or in clean shapes: no blur, no dither,
# no scaling. Light comes from the top left. The kit (artkit.py) does the checks and the 4x sheets.
import math
import numpy as np
from PIL import Image
from art92_common import *          # noqa: F401,F403  (PAL, P(), PREVIEW, kit names)

def C(ramp, step, a=255):
    """A palette colour as an RGBA tuple (negative steps count from the light end)."""
    r = PAL.ramp(ramp); c = r[step if step >= 0 else len(r) + step]
    c = hexrgb(c) if isinstance(c, str) else tuple(c[:3])
    return (int(c[0]), int(c[1]), int(c[2]), a)

def new(w, h, col=(0, 0, 0, 0)):
    a = np.zeros((h, w, 4), np.uint8); a[:, :] = col; return a

def img(a): return Image.fromarray(a, 'RGBA')
def arr(im): return np.array(im.convert('RGBA'))

def px(a, x, y, col):
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[int(y), int(x)] = col

def rect(a, x0, y0, x1, y1, col):
    """Fill x0..x1-1, y0..y1-1."""
    x0, y0 = max(0, int(x0)), max(0, int(y0)); x1, y1 = min(a.shape[1], int(x1)), min(a.shape[0], int(y1))
    if x1 > x0 and y1 > y0: a[y0:y1, x0:x1] = col

def frame_rect(a, x0, y0, x1, y1, col):
    """A 1 px outline of the box x0..x1-1, y0..y1-1."""
    rect(a, x0, y0, x1, y0 + 1, col); rect(a, x0, y1 - 1, x1, y1, col); rect(a, x0, y0, x0 + 1, y1, col); rect(a, x1 - 1, y0, x1, y1, col)

def mask_fill(a, m, col):
    a[m] = col

def blend(a, m, col, alpha):
    """Lay a colour over part of the picture at one alpha (for translucent plates and light effects only)."""
    c = np.array(col[:3], float); base = a[..., :3].astype(float)
    k = (np.asarray(m, float) * alpha)[..., None]
    a[..., :3] = np.clip(base * (1 - k) + c * k, 0, 255).astype(np.uint8)
    if a.shape[2] == 4: a[..., 3] = np.where(np.asarray(m) > 0, np.maximum(a[..., 3], 255), a[..., 3])

def disc_mask(w, h, cx, cy, r):
    y, x = np.mgrid[0:h, 0:w]; return (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * 0.8

def ell_mask(w, h, cx, cy, rx, ry):
    y, x = np.mgrid[0:h, 0:w]; return ((x - cx) / max(rx, 0.1)) ** 2 + ((y - cy) / max(ry, 0.1)) ** 2 <= 1.0 + 0.6 / max(1.0, min(rx, ry))

def poly(a_or_shape, pts):
    h, w = (a_or_shape.shape[:2] if hasattr(a_or_shape, 'shape') else a_or_shape)
    return poly_mask(w, h, pts)

def edge_of(m):
    """The 1 px outer ring of a mask (8-connected), outside it."""
    g = np.zeros_like(m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            g |= np.roll(np.roll(m, dy, 0), dx, 1)
    return g & ~m

def inner_edge(m):
    """The pixels of a mask that touch its outside (4-connected)."""
    e = np.zeros_like(m)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        e |= ~np.roll(np.roll(m, dy, 0), dx, 1)
    return m & e

def lit_edges(m):
    """(top-left edge, bottom-right edge) pixels of a mask: where it catches the light and where it turns away."""
    up = m & ~np.roll(m, 1, 0); left = m & ~np.roll(m, 1, 1); down = m & ~np.roll(m, -1, 0); right = m & ~np.roll(m, -1, 1)
    return (up | left), (down | right)

def shade_mask(a, m, ramp, base, hi=1, lo=-1, outline=None):
    """Fill a mask with one step of a ramp, a step up along its lit (top/left) edge and a step down along its shaded edge;
    optionally a 1 px outline round it."""
    r = PAL.ramp(ramp); n = len(r)
    a[m] = C(ramp, base)
    tl, br = lit_edges(m)
    if lo: a[br] = C(ramp, max(0, min(n - 1, base + lo)))
    if hi: a[tl] = C(ramp, max(0, min(n - 1, base + hi)))
    if outline is not None: a[edge_of(m)] = outline

def ball(a, cx, cy, r, ramp, outline=None, steps=None):
    """A lit ball (a coin, a gem, a stud): tones by the light from the top left, cut into whole steps."""
    h, w = a.shape[:2]; m = disc_mask(w, h, cx, cy, r)
    y, x = np.mgrid[0:h, 0:w]; nx = (x - cx) / max(r, 0.5); ny = (y - cy) / max(r, 0.5); d = np.clip(nx * nx + ny * ny, 0, 1); nz = np.sqrt(1 - d)
    lit = 0.25 + 0.75 * np.clip(nx * -0.55 + ny * -0.62 + nz * 0.56, 0, 1)
    rr = PAL.ramp(ramp); n = len(rr); cuts = steps or [0.38, 0.6, 0.82]
    idx = np.clip(np.searchsorted(np.array(cuts), lit) + 1, 1, n - 1)
    for i in range(1, n): a[m & (idx == i)] = C(ramp, i)
    if outline is not None: a[edge_of(m)] = outline
    return m

def line(a, x0, y0, x1, y1, col):
    for (x, y) in line_pts(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))): px(a, x, y, col)

def curve(a, pts, col):
    for (x, y) in curve_pts(pts): px(a, x, y, col)

def paste_img(dst, src, x, y, flip=False):
    """Alpha-composite an RGBA array (or image) onto another at whole pixels."""
    s = arr(src) if isinstance(src, Image.Image) else src
    if flip: s = s[:, ::-1]
    h, w = s.shape[:2]; H, W = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    ss = s[y0 - y:y1 - y, x0 - x:x1 - x].astype(float); dd = dst[y0:y1, x0:x1].astype(float)
    sa = ss[..., 3:4] / 255.0; da = dd[..., 3:4] / 255.0
    oa = sa + da * (1 - sa)
    oc = np.where(oa > 0, (ss[..., :3] * sa + dd[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6), 0)
    dst[y0:y1, x0:x1, :3] = np.clip(oc, 0, 255).astype(np.uint8); dst[y0:y1, x0:x1, 3] = np.clip(oa[..., 0] * 255, 0, 255).astype(np.uint8)

def quant(a, ramps=None, keep_alpha=False):
    """Snap every opaque pixel to the palette (no dither). Semi-transparent pixels keep their alpha when keep_alpha."""
    im = img(a); alpha = a[..., 3].copy()
    rgb = Image.fromarray(a[..., :3], 'RGB').convert('RGBA'); q = arr(PAL.quantize(rgb, ramps=ramps))
    q[..., 3] = alpha if keep_alpha else np.where(alpha >= 128, 255, 0)
    return q
