# 0.92.6: PixelLab pictures into the cards.
#   Captures: the browser draws each picture at 2x with its exact palette as swatches beside it (slot 0 = the key colour that
#   stands for transparent); decode() reads the swatches and snaps every 2x2 block to them, so the result is pixel-exact.
import numpy as np
from PIL import Image

SW, SC = 8, 3          # swatch size, swatch columns


def decode(cap, x0, y0, w, h, scale=2, ncols=SC):
    """One picture out of a capture: its top-left at (x0, y0), w x h art pixels at `scale`, swatches right of it."""
    a = np.asarray(cap.convert('RGB')).astype(int)
    sx = x0 + w * scale
    pal = []
    rows = (h * scale) // SW
    for k in range(rows * ncols):
        cx = sx + (k % ncols) * SW + SW // 2; cy = y0 + (k // ncols) * SW + SW // 2
        c = a[cy - 1:cy + 2, cx - 1:cx + 2].reshape(-1, 3).mean(0)
        if k > 0 and np.abs(c - pal[0]).sum() < 60: break       # the key again: no more colours (lossy capture: loose test)
        pal.append(c)
    P = np.array(pal)
    blk = a[y0:y0 + h * scale, x0:x0 + w * scale].reshape(h, scale, w, scale, 3).mean((1, 3))
    d = ((blk[:, :, None, :] - P[None, None]) ** 2).sum(-1); idx = d.argmin(-1)
    out = np.zeros((h, w, 4), np.uint8)
    Pr = np.clip(np.round(P), 0, 255).astype(np.uint8)
    out[..., :3] = Pr[idx]; out[..., 3] = np.where(idx == 0, 0, 255)
    return Image.fromarray(out), len(pal) - 1


def trim(img):
    bb = img.getbbox(); return img.crop(bb) if bb else img


def game_palette():
    from art92_common import PAL
    return np.array(sorted({tuple(c) for c in PAL.where}), int)


def _lab(rgb):
    rgb = np.asarray(rgb, float) / 255.0
    rgb = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = rgb @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def snap(img, pal=None):
    """Every opaque pixel to its nearest game palette colour (Lab distance)."""
    pal = game_palette() if pal is None else pal
    a = np.array(img).copy(); m = a[..., 3] > 0
    if not m.any(): return img
    px = a[m][:, :3]; u, inv = np.unique(px, axis=0, return_inverse=True)
    d = ((_lab(u)[:, None] - _lab(pal)[None]) ** 2).sum(-1)
    a[m, :3] = pal[d.argmin(1)][inv.reshape(-1)]
    return Image.fromarray(a)


def form_map(sid, form):
    """Colour pairs (Common colour -> this form's colour) read off the field model, whose rows share one drawing."""
    sh = np.asarray(Image.open('../assets/creatures_field/%s.png' % sid).convert('RGBA')).astype(int)
    a = sh[0:64, 0:80]; b = sh[form * 64:form * 64 + 64, 0:80]
    m = (a[..., 3] > 0) & (b[..., 3] > 0)
    pairs = {}
    for ca, cb in zip(a[m][:, :3], b[m][:, :3]):
        pairs.setdefault(tuple(ca), {}); k = tuple(cb); pairs[tuple(ca)][k] = pairs[tuple(ca)].get(k, 0) + 1
    src = np.array(list(pairs), int); dst = np.array([max(v, key=v.get) for v in pairs.values()], int)
    return src, dst


def recolour(img, sid, form):
    """The Common picture in a form's colours: each colour goes to the form colour of the nearest Common colour on the
    field model, keeping its own lightness offset, then onto the game palette."""
    if form == 0: return img
    src, dst = form_map(sid, form)
    a = np.array(img).copy(); m = a[..., 3] > 0
    px = a[m][:, :3].astype(int); u, inv = np.unique(px, axis=0, return_inverse=True)
    Lu, Ls, Ld = _lab(u), _lab(src), _lab(dst)
    # match on hue/chroma more than lightness, so a highlight finds its own colour family
    d = ((Lu[:, None, :] - Ls[None]) ** 2 * np.array([0.35, 1.0, 1.0])).sum(-1); j = d.argmin(1)
    out = Ld[j].copy(); out[:, 0] = np.clip(Ld[j, 0] + (Lu[:, 0] - Ls[j, 0]), 0, 100)
    pal = game_palette(); Lp = _lab(pal)
    k = ((out[:, None] - Lp[None]) ** 2).sum(-1).argmin(1)
    a[m, :3] = pal[k][inv.reshape(-1)]
    return Image.fromarray(a)


def recolour_soft(img, sid, form, sigma=18.0):
    """The Common picture in a form's colours without grain: every colour moves by a blend of the field model's colour
    shifts, weighted by how close it is to each Common colour (a smooth map, so neighbouring shades stay neighbours)."""
    if form == 0: return img
    src, dst = form_map(sid, form)
    sh = np.asarray(Image.open('../assets/creatures_field/%s.png' % sid).convert('RGBA')).astype(int)[0:64, 0:80]
    cnt = np.array([max(1, ((sh[..., :3] == s).all(-1) & (sh[..., 3] > 0)).sum()) for s in src], float)
    a = np.array(img).copy(); m = a[..., 3] > 0
    px = a[m][:, :3].astype(int); u, inv = np.unique(px, axis=0, return_inverse=True)
    Lu, Ls, Ld = _lab(u), _lab(src), _lab(dst)
    d2 = ((Lu[:, None, :] - Ls[None]) ** 2).sum(-1)
    w = np.exp(-(d2 - d2.min(1, keepdims=True)) / (2 * sigma ** 2)) * np.sqrt(cnt)[None]
    shift = (w[..., None] * (Ld - Ls)[None]).sum(1) / w.sum(1, keepdims=True)
    out = Lu + shift; out[:, 0] = np.clip(out[:, 0], 0, 100)
    pal = game_palette(); Lp = _lab(pal)
    k = ((out[:, None] - Lp[None]) ** 2).sum(-1).argmin(1)
    a[m, :3] = pal[k][inv.reshape(-1)]
    return Image.fromarray(a)


def despeckle(img, small=5, jump=55):
    """Generator leftovers: specks of a few pixels apart from the creature go, and light pixels on the silhouette's edge that
    stand out from the outline around them (they show as white grains on dark backgrounds) take the darkest neighbour's colour."""
    from scipy import ndimage as nd
    a = np.array(img.convert('RGBA')); m = a[..., 3] > 0
    lab, n = nd.label(m, np.ones((3, 3), int))
    if n:
        sz = np.bincount(lab.ravel()); kill = np.isin(lab, np.nonzero(sz <= small)[0]) & m
        a[kill] = 0; m &= ~kill
    lum = (a[..., :3].astype(int) * [30, 59, 11]).sum(-1) // 100
    p = np.pad(m, 1); edge = m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    H, W = m.shape
    for y, x in zip(*np.nonzero(edge)):
        ys, xs = slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2)
        nm = m[ys, xs].copy(); nm[y - ys.start, x - xs.start] = False
        if nm.sum() < 2: continue
        nl = lum[ys, xs][nm]
        if lum[y, x] > 110 and lum[y, x] - np.median(nl) > jump:
            k = np.argmin(np.where(nm, lum[ys, xs], 999)); yy, xx = np.unravel_index(k, nm.shape)
            a[y, x, :3] = a[ys, xs][yy, xx, :3]
    return Image.fromarray(a)


def main_box(img):
    """Bounding box of the largest connected piece (the creature's body, without loose splashes or debris)."""
    from scipy import ndimage as nd
    m = np.array(img)[..., 3] > 0; lab, n = nd.label(m, np.ones((3, 3), int))
    if not n: return (0, 0) + img.size
    sz = np.bincount(lab.ravel()); sz[0] = 0; k = sz.argmax()
    ys, xs = np.nonzero(lab == k); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def cut_sides(img, side=12, bottom=16):
    """Sides where the picture ends in a straight cut (a wave, a nest, smoke or rays sliced flat by the generator)."""
    m = np.array(img)[..., 3] > 0
    c = {'T': m[0].sum(), 'B': m[-1].sum(), 'L': m[:, 0].sum(), 'R': m[:, -1].sum()}
    return {k for k, v in c.items() if v >= (bottom if k == 'B' else side)}, c
