# 0.92.0: shared helpers for the High Reaches generators (art92_world4_*.py): Emberfall, the Glimmer Highlands and Frostreach, every ore
# node but iron, and the generic cave. They draw with the art kit (artkit.py, through art92_common) and paint only the cells this task owns:
# each generator opens the atlas as it stands, clears its own cells and pastes its own art there, so it can be re-run on a merged tree.
import math, random, json, os
import numpy as np
from scipy import ndimage
from art92_common import *                 # noqa: F401,F403  (PAL, P, PREVIEW, Canvas, outline, contact_shadow, report, sheet, ...)

PREVIEW4 = os.environ.get('PREVIEW4', '/tmp/peek_world4/sheets')
os.makedirs(PREVIEW4, exist_ok=True)
S = 128

def C(ramp, step):
    """One palette colour as an (r, g, b) tuple."""
    return tuple(PAL.col(ramp, step))

# ---------------------------------------------------------------- ground tiles
def tnoise(cells, seed, octaves=2, pers=0.45, size=S):
    """Tileable smooth value noise, size x size, 0..1."""
    out = np.zeros((size, size)); amp = 1.0; tot = 0.0; rng = np.random.RandomState(seed)
    for o in range(octaves):
        n = cells * (2 ** o); g = rng.rand(n, n); xs = np.arange(size) * n / size; i0 = np.floor(xs).astype(int); t = xs - i0; t = t * t * (3 - 2 * t); i1 = (i0 + 1) % n
        a = g[np.ix_(i0, i0)]; b = g[np.ix_(i0, i1)]; c = g[np.ix_(i1, i0)]; d = g[np.ix_(i1, i1)]; ty = t[:, None]; tx = t[None, :]
        out += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty); tot += amp; amp *= pers
    out /= tot; return (out - out.min()) / (out.max() - out.min() + 1e-9)

def clean_idx(idx, base, min_size=14, passes=3):
    """Patches with clean edges: islands smaller than min_size merge into the base, then a wrap-around majority filter rounds the edges."""
    for v in np.unique(idx):
        if v == base: continue
        big = np.tile(idx == v, (3, 3)); lab, n = ndimage.label(big); sizes = ndimage.sum(big, lab, range(1, n + 1))
        small = np.isin(lab, np.nonzero(sizes < min_size)[0] + 1)[S:2 * S, S:2 * S]; idx[small] = base
    for _ in range(passes):
        votes = {}
        for v in np.unique(idx):
            m = (idx == v).astype(int); s = sum(np.roll(np.roll(m, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)); votes[v] = s
        keys = list(votes); stack = np.stack([votes[k] for k in keys]); win = np.array(keys)[stack.argmax(0)]
        idx = np.where(stack.max(0) >= 6, win, idx)
    return idx

def paint_idx(idx, ramp_name):
    r = np.array(PAL.ramp(ramp_name), np.uint8); img = np.zeros((S, S, 4), np.uint8); img[..., :3] = r[idx]; img[..., 3] = 255
    return Image.fromarray(img, 'RGBA').copy()

def blobs(seed, n, rmin, rmax, min_d, squash=0.7):
    """A wrap-around mask of n soft rounded blobs (for quiet patches on a tile)."""
    r = random.Random(seed); m = np.zeros((S, S), bool); yy, xx = np.mgrid[0:S, 0:S]
    for (x, y) in scatter(S, S, n, min_d, seed=seed):
        rx = r.uniform(rmin, rmax); ry = rx * r.uniform(squash * 0.8, squash * 1.2)
        dx = (xx - x + S / 2) % S - S / 2; dy = (yy - y + S / 2) % S - S / 2
        wob = 1.0 + 0.18 * np.sin(np.arctan2(dy, dx) * 3 + r.uniform(0, 6.28))
        m |= (dx / rx) ** 2 + (dy / ry) ** 2 <= wob
    return m

def stamp(img, rows, x, y, legend, base=None, flip=False):
    """A small hand-made detail on a tile: rows of cells ('.' leaves the ground; a digit is a step of `base`; a letter is in `legend`
    as (ramp, step)). Wraps round the tile's edges."""
    a = img.load(); W, H = img.size
    for j, row in enumerate(rows):
        cells = row.split()
        if flip: cells = cells[::-1]
        for i, ch in enumerate(cells):
            if ch == '.': continue
            col = PAL.col(*legend[ch]) if ch in legend else PAL.col(base, int(ch))
            a[(x + i) % W, (y + j) % H] = tuple(col) + (255,)

def wrap_line(img, pts, col):
    a = img.load(); W, H = img.size
    for (x, y) in pts: a[x % W, y % H] = tuple(col) + (255,)

# ---------------------------------------------------------------- pixel pictures (small things drawn pixel by pixel)
def grid(rows, legend, shadow=None):
    """A sprite from a picture in characters: each character is a palette colour from `legend` ({'r': ('petal_red', 3)}), '.' is empty."""
    h = len(rows); w = len(rows[0].split()); im = Image.new('RGBA', (w, h)); a = im.load()
    for y, row in enumerate(rows):
        cells = row.split()
        assert len(cells) == w, ('row width', y, len(cells), w)
        for x, ch in enumerate(cells):
            if ch != '.': a[x, y] = tuple(PAL.col(*legend[ch])) + (255,)
    if shadow: im = contact_shadow(im, *shadow, pal=PAL)
    return im

def mark(rows, legend):
    """A ground mark (decal): like grid, no outline, no shadow."""
    return grid(rows, legend)

# ---------------------------------------------------------------- finishing
def dechecker(img):
    """Break any 2 x 2 checkerboard (a b / b a) left between hand-placed pixels and rendered ones: the lower right takes the lower left's
    colour, as the kit does inside one material. Dither is never wanted on a surface (ART_GUIDE section 3)."""
    a = np.array(img); h, w = a.shape[:2]
    for y in range(h - 1):
        for x in range(w - 1):
            q = a[y:y + 2, x:x + 2]
            if (q[..., 3] < 255).any(): continue
            p0, p1, p2, p3 = (tuple(q[0, 0]), tuple(q[0, 1]), tuple(q[1, 0]), tuple(q[1, 1]))
            if p0 == p3 and p1 == p2 and p0 != p1: a[y + 1, x + 1] = a[y + 1, x]
    return Image.fromarray(a, 'RGBA')

def finish(c, shadow=None, steps=None, min_patch=1, lit_lighter=True, foot_clip=True):
    if foot_clip:                                       # 0.92.0: nothing below the foot row (h - 3, ART_GUIDE) but its outline: drifts, banks and piles stop there
        c.m[c.h - 2:, :] = -1
        for q in [q for q in c.fixed if q[1] >= c.h - 2]: c.fixed.pop(q)
    img = outline(dechecker(c.render(steps=steps, min_patch=min_patch)), PAL, lit_lighter=lit_lighter)
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img

def fit(img, w, h, foot_y=None, cx=None):
    """Put a drawn image into a cell of w x h: centred across, its lowest opaque row on foot_y (default h - 3)."""
    a = np.array(img); op = a[..., 3] > 0; ys, xs = np.nonzero(op)
    out = Image.new('RGBA', (w, h)); fy = h - 3 if foot_y is None else foot_y
    ox = (w - img.width) // 2 if cx is None else cx; oy = fy - ys.max()
    out.alpha_composite(img, (ox, oy)) if ox >= 0 and oy >= 0 else out.paste(img, (ox, oy), img)
    return out

def opaque_box(img):
    a = np.array(img); ys, xs = np.nonzero(a[..., 3] > 0)
    return xs.min(), ys.min(), xs.max(), ys.max()

# ---------------------------------------------------------------- atlases (paint only our own cells)
def paste_cells(atlas_path, cells, data):
    """cells: {id: image}; data: the atlas's json (id -> {x, y, w, h}). Clears each cell, pastes the new art, checks the size."""
    atlas = Image.open(atlas_path).convert('RGBA')
    for k, im in cells.items():
        m = data[k]
        assert im.size == (m['w'], m['h']), (k, im.size, (m['w'], m['h']))
        atlas.paste(Image.new('RGBA', im.size), (m['x'], m['y'])); atlas.alpha_composite(im, (m['x'], m['y']))
    atlas.save(atlas_path)

def save_props_json(props):
    """Load data/props.json, change our keys only, and write it back in the file's own layout (one line today; indent 0 if it has lines)."""
    raw = open(P('data/props.json')).read()
    json.dump(props, open(P('data/props.json'), 'w'), indent=(0 if '\n' in raw.strip() else None))

def check_all(items, kind_of=lambda k, im: 'small' if im.width * im.height <= 400 else 'sprite', parts=None):
    rows = []
    for k, im in items:
        r = report(im, PAL, kind_of(k, im), k, parts=(parts or {}).get(k, 1)); rows.append(r); print(report_line(r))
    return rows

# ---------------------------------------------------------------- shapes for hard things
ROCK_TOP, ROCK_FRONT, ROCK_SIDE = (-0.3, -0.92, 0.5), (-0.2, 0.2, 1.0), (0.95, 0.05, 0.4)

def stone(c, mat, x0, y0, w, h, amb=0.12, td=0.45, sd=0.26, foot=3, foot_dark=-0.14):
    """One boulder in a w x h box at (x0, y0), as three flat faces each lit once (a top over its upper part, a front, a shaded right side),
    its corners cut so it is a rock and not a block; its foot (the lowest `foot` rows) a little darker."""
    xl, xr, yt, yb = x0, x0 + w, y0, y0 + h
    ym = y0 + h * td; xs = xr - w * sd
    top = [(xl + 1, ym), (xl + w * 0.18, yt + 1.5), (xl + w * 0.42, yt), (xs + 0.5, yt + 0.5), (xr - 1, ym - 1.5), (xs, ym + 0.5), (xl + w * 0.4, ym + 0.5)]
    front = [(xl, yb - 2), (xl, ym + 1), (xl + 1, ym), (xl + w * 0.4, ym + 0.5), (xs, ym + 0.5), (xs, yb), (xl + 2, yb)]
    side = [(xs, yb), (xs, ym + 0.5), (xr - 1, ym - 1.5), (xr, ym + 1.5), (xr, yb - 2), (xr - 2, yb)]
    m = facets(c, [(top, ROCK_TOP), (front, ROCK_FRONT), (side, ROCK_SIDE)], mat, amb=amb)
    c.add(c.rect(0, int(yb - foot), c.w, c.h) & m & (c.m == mat), foot_dark)
    return m

def anchor(c, gm, base):
    """A dark line of the rock under each crystal's foot, so the crystal grows out of the stone and does not stand on it."""
    below = np.roll(gm, 1, 0) & ~gm & (c.m == base)
    ys, xs = np.nonzero(below)
    for y, x in zip(ys, xs): c.step(x, y, base, 1)

def crystal_point(c, mat, x0, y_base, w, h, lean=0.0, facets_light=((-0.55, -0.6, 0.6), (0.2, -0.2, 1.0), (0.9, -0.1, 0.45))):
    """One crystal point standing on y_base: a six-sided prism seen from the front with a pointed top, as three faces (lit left, front, shaded
    right), each one light, with crisp edges between them. lean tilts it (pixels across over its height)."""
    xl = x0; xr = x0 + w; xm = x0 + w * 0.42; top = y_base - h; tip_h = max(3, int(w * 0.9))
    sk = lambda y: lean * (y_base - y) / max(1.0, h)                     # how far a row has leaned
    left = [(xl + sk(y_base), y_base), (xl + sk(top + tip_h), top + tip_h), (xm + sk(top), top), (xm + sk(top + tip_h) - 0.5, top + tip_h + 1), (xm + sk(y_base) - 0.5, y_base)]
    front = [(xm + sk(y_base) - 0.5, y_base), (xm + sk(top + tip_h) - 0.5, top + tip_h + 1), (xm + sk(top), top), (xr - w * 0.22 + sk(top + tip_h), top + tip_h), (xr - w * 0.22 + sk(y_base), y_base)]
    right = [(xr - w * 0.22 + sk(y_base), y_base), (xr - w * 0.22 + sk(top + tip_h), top + tip_h), (xm + sk(top), top), (xr + sk(top + tip_h), top + tip_h + 1), (xr + sk(y_base), y_base)]
    m = np.zeros((c.h, c.w), bool)
    for pts, n in ((left, facets_light[0]), (front, facets_light[1]), (right, facets_light[2])):
        m |= c.face(c.poly(pts), mat, n, amb=0.18)
    return m
