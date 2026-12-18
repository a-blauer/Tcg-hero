# 0.92.0 (cr1): the shared rig for the Greenlands' creatures, enemies and bosses (region 1 of the art overhaul).
# Every rig draws in its species' own frame (S x S, feet on row S-3, facing right) through SC, a canvas that renders the same drawing
# k times as big: k = 1 is the world sheet; 1.3 (giant), 0.78 (runt) and 1.755 (alpha: giant and leader) are the sizes the game
# used to get by scaling the sprite at runtime. Drawn at each size instead, every art pixel stays one screen pixel (ART_GUIDE.md 1).
# Light from the top left; far limbs a step darker; 1 px selective outline; no noise (render with min_patch).
import math, os, json
import numpy as np
from art92_common import *                      # noqa: F401,F403  (PAL, P, PREVIEW, Canvas, outline, report, sheet, ...)
from PIL import Image

PREVIEW = os.environ.get('PREVIEW_CR1', '/tmp/peek_cr1/sheets')
os.makedirs(PREVIEW, exist_ok=True)
SIZES = {'giant': 1.3, 'runt': 0.78, 'alpha': 1.755}        # creature.gd: G.c_scale (giant 1.3, runt 0.78) and an alpha's 1.35 on top of giant


def even(n):
    n = int(round(n)); return n + (n % 2)


def outline(img, pal, lit_lighter=True, skip_bottom=False, color=None):
    """The kit's selective outline with its dark-part case fixed (0.92.0, as region 3 found): on a lit edge of a part that is itself step 1
    of its ramp, the kit's "one step lighter" outline is the part's own colour and it fell straight to the ink colour, putting blue-black
    dots down dark far legs. Here it falls back to step 0 of the part's own ramp first, and to ink only when even that is too light."""
    a = np.array(img.convert('RGBA')); h, w = a.shape[:2]; op = a[..., 3] > 200; out = a.copy()
    def ocol(c, lit):
        if color is not None: return color
        st = pal.step_of(c)
        if st is None: return tuple(int(v * 0.45) for v in c[:3])
        r = pal.ramp(st[0]); s_ = 1 if (lit and lit_lighter and len(r) > 4) else 0
        for oc in (r[s_], r[0]):
            if luma(oc) <= luma(c) * 0.82: return oc
        return pal.col('ink', 1)                                             # a very dark part: its outline is the ink colour
    ring = grow(op, 1) & ~op
    for y, x in zip(*np.nonzero(ring)):
        nb = []
        for dx, dy, lit in ((1, 0, True), (0, 1, True), (-1, 0, False), (0, -1, False)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and op[yy, xx]: nb.append((tuple(int(v) for v in a[yy, xx, :3]), lit))
        if not nb: continue
        if skip_bottom and all(not l for _, l in nb) and y > 0 and op[y - 1, x]: continue
        c, lit = min(nb, key=lambda q: luma(q[0]))
        lit = any(l for _, l in nb) and not any((not l) for _, l in nb)
        out[y, x, :3] = ocol(c, lit); out[y, x, 3] = 255
    return Image.fromarray(out, 'RGBA')


def cell_size(S, k):
    """The frame size a species of frame S is drawn at for size factor k (even, so the sprite's middle stays on a pixel edge)."""
    return S if k == 1.0 else even(S * k)


class SC(Canvas):
    """A canvas addressed in base coordinates (the species' own S x S frame) and rendered k times as big. Shapes are re-rasterized at the
    new size (never scaled pixels); hand-placed pixels cover the output pixels their base pixel covers. Feet stay on the third row from
    the bottom: base y = S - 2 (the bottom edge of the feet row) maps to O - 2."""
    def __init__(self, S, k=1.0, seed=1, D=None, u=None):
        """S: the species' frame; k: the size it is drawn at; D: the frame the rig's numbers are written for (default S), and u how many
        species pixels one of its units is (default S / D): one rig drawn for a 48 px stag serves a 64 px one."""
        self.S = S; self.D = D or S; self.u = float(u if u is not None else S / float(self.D)); self.kout = float(k)
        self.k = float(k) * self.u; self.O = cell_size(S, k)
        super().__init__(self.O, self.O, PAL, seed)

    def X(self, x): return self.O / 2.0 + (x - self.D / 2.0) * self.k
    def Y(self, y): return (self.O - 2.0) + (y - (self.D - 2.0)) * self.k
    def L(self, r): return r * self.k
    # -- masks in base coordinates
    def ellipse(self, cx, cy, rx, ry): return ellipse_mask(self.w, self.h, self.X(cx), self.Y(cy), max(0.3, rx * self.k), max(0.3, ry * self.k))
    def poly(self, pts): return poly_mask(self.w, self.h, [(self.X(x), self.Y(y)) for x, y in pts])
    def rect(self, x0, y0, x1, y1): return rect_mask(self.w, self.h, int(round(self.X(x0))), int(round(self.Y(y0))), int(round(self.X(x1))), int(round(self.Y(y1))))
    # -- light in base coordinates
    def sphere(self, mask, mat, cx, cy, rx, ry, amb=0.22, k=1.0, base=0.0):
        return Canvas.sphere(self, mask, mat, self.X(cx), self.Y(cy), max(0.4, rx * self.k), max(0.4, ry * self.k), amb, k, base)
    def cylinder(self, mask, mat, x0, x1, amb=0.25, k=1.0, base=0.0):
        return Canvas.cylinder(self, mask, mat, self.X(x0), self.X(x1), amb, k, base)
    # -- single pixels
    def cells(self, x, y):
        """The output pixels base pixel (x, y) covers (at least one)."""
        x0, x1, y0, y1 = self.X(x), self.X(x + 1), self.Y(y), self.Y(y + 1)
        xs = [i for i in range(int(math.floor(x0)), int(math.ceil(x1)) + 1) if x0 <= i + 0.5 < x1] or [int(math.floor((x0 + x1) / 2))]
        ys = [j for j in range(int(math.floor(y0)), int(math.ceil(y1)) + 1) if y0 <= j + 0.5 < y1] or [int(math.floor((y0 + y1) / 2))]
        return [(i, j) for i in xs for j in ys if 0 <= i < self.w and 0 <= j < self.h]
    def put(self, x, y, col):
        for (i, j) in self.cells(int(math.floor(x)), int(math.floor(y))): Canvas.put(self, i, j, col)
    def px(self, x, y, mat, light):
        for (i, j) in self.cells(int(math.floor(x)), int(math.floor(y))):
            if not self.lock[j, i]: self.m[j, i] = mat; self.l[j, i] = light; self.fixed.pop((i, j), None)
    def blank(self): return np.zeros((self.h, self.w), bool)
    def thin_line(self, pts, col, w=1):
        """A thin part (an antler, a whisker, a stalk) drawn as its own line, painted after the outline so it is not outlined again
        (ART_GUIDE 4). pts in base coordinates; col an rgb or a list of rgbs along the line."""
        if not hasattr(self, 'thin'): self.thin = {}
        q = curve_pts([(self.X(x), self.Y(y)) for x, y in pts]) if len(pts) > 2 else line_pts(self.X(pts[0][0]), self.Y(pts[0][1]), self.X(pts[-1][0]), self.Y(pts[-1][1]))
        W = max(1, int(round(w * self.k)))
        for i, (x, y) in enumerate(q):
            cc = col[min(len(col) - 1, int(i * len(col) / max(1, len(q))))] if isinstance(col, list) else col
            for d in range(W):
                if 0 <= x + d < self.w and 0 <= y < self.h: self.thin[(x + d, y)] = tuple(cc)
        return q
    def mat(self, name, tones=3, first=None, cut=None):
        """A material with its tone cuts recorded for render(): `tones` tones from step `first` (default: the middle of the ramp)."""
        mi = self.material(name)
        if not hasattr(self, 'steps'): self.steps = {}
        f = mid_first(name, tones) if first is None else first
        self.steps[mi] = ((cut if cut is not None else cuts(tones)), f); return mi


# ------------------------------------------------------------------ parts
def bez(p0, p1, p2, n=10):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def tube(c, pts, r0, r1, mat, amb=0.25, lit=0.6):
    """A rounded limb, neck or tail along a path, radius r0 at the start to r1 at the end, lit as a chain of balls."""
    n = len(pts); out = c.blank()
    for i, (x, y) in enumerate(pts):
        r = r0 + (r1 - r0) * i / max(1, n - 1); m = c.ellipse(x, y, r, r); c.sphere(m, mat, x, y, r + lit, r + lit, amb=amb); out |= m
    return out


def seg_mask(c, a, b, w):
    """Pixels whose centres lie within w/2 (base px) of the segment a-b."""
    X0, Y0, X1, Y1 = c.X(a[0]), c.Y(a[1]), c.X(b[0]), c.Y(b[1]); r = max(0.5, w * c.k / 2.0)
    yy, xx = np.mgrid[0:c.h, 0:c.w]; px_, py_ = xx + 0.5, yy + 0.5
    dx, dy = X1 - X0, Y1 - Y0; L2 = dx * dx + dy * dy
    t = np.clip(((px_ - X0) * dx + (py_ - Y0) * dy) / L2, 0, 1) if L2 > 1e-9 else np.zeros_like(px_)
    qx, qy = X0 + t * dx, Y0 + t * dy
    return (px_ - qx) ** 2 + (py_ - qy) ** 2 <= r * r


def limb_mask(c, pts, widths):
    """The pixels of a limb along a polyline (base px). Thin limbs (3 output px or less) are cut as exact spans across the line, so a
    2 px leg is 2 px on every row; thicker ones as round-ended segments."""
    out = c.blank()
    if max(widths) * c.k > 3.4:
        for i in range(len(pts) - 1):
            w = (widths[i] + widths[i + 1]) / 2.0; out |= seg_mask(c, pts[i], pts[i + 1], w)
        for (x, y), w in zip(pts, widths): out |= c.ellipse(x, y, w / 2.0, w / 2.0)
        return out
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        q = line_pts(c.X(x0), c.Y(y0), c.X(x1), c.Y(y1)); n = len(q)
        steep = abs(c.Y(y1) - c.Y(y0)) >= abs(c.X(x1) - c.X(x0))
        for j, (x, y) in enumerate(q):
            w = widths[i] + (widths[i + 1] - widths[i]) * j / max(1, n - 1); W = max(1, int(round(w * c.k)))
            for d in range(W):
                xx, yy = (x + d - (W - 1) // 2, y) if steep else (x, y + d - (W - 1) // 2)
                if 0 <= xx < c.w and 0 <= yy < c.h: out[yy, xx] = True
    return out


def limb(c, pts, widths, mat, far=False, amb=0.28, dark=0.0, shade=None, lit=0.5):
    """A tapered limb along a polyline (base px): widths per point. A limb 3 output px wide or less is one flat tone (a 1 px stripe of
    light down a thin leg is noise, ART_GUIDE 3); a thicker one is lit across its width like a cylinder (left side lit). A far limb is a
    step darker. Returns the mask."""
    out = limb_mask(c, pts, widths)
    if shade is None: shade = 'flat' if max(widths) * c.k <= 3.4 else 'cyl'
    if not out.any(): return out
    if shade == 'flat':
        c._put(out, mat, np.full((c.h, c.w), lit - (0.2 if far else 0.0) - dark)); return out
    L = np.zeros((c.h, c.w))
    for y in np.nonzero(out.any(1))[0]:
        row = np.nonzero(out[y])[0]; x0, x1 = row.min(), row.max() + 1; wd = max(1, x1 - x0)
        nx = np.clip(((np.arange(c.w) + 0.5) - (x0 + x1) / 2.0) / (wd / 2.0), -1, 1); nz = np.sqrt(1 - nx * nx)
        L[y] = amb + (1 - amb) * np.clip(nx * LIGHT[0] + nz * LIGHT[2], 0, 1)
    c._put(out, mat, L - (0.2 if far else 0.0) - dark)
    return out


def sfoliage(c, lobes, mat, center, radius, **kw):
    """The kit's foliage() (which works in output pixels) in the canvas's base coordinates: lobes, centre and radius mapped and scaled,
    so a fleece or a bush keeps its place and size on a giant's or a runt's canvas (0.92.0)."""
    L = [(c.X(x), c.Y(y), rx * c.k, ry * c.k) for x, y, rx, ry in lobes]
    return foliage(c, L, mat, (c.X(center[0]), c.Y(center[1])), (radius[0] * c.k, radius[1] * c.k), **kw)


def col_leg(c, hip, foot, mat, sock=None, far=False, w=2, sock_frac=0.38, paw=1, lit_cols=(0.55, 0.35)):
    """A slim leg (w base px wide) from hip to foot, drawn as columns like the pilot fox: lit on its left, the lower part in the sock colour,
    and a forward paw. Scale-aware: the width and paw grow with the canvas."""
    X0, Y0, X1, Y1 = c.X(hip[0]), c.Y(hip[1]), c.X(foot[0]), c.Y(foot[1] + 1) - 1
    pts = line_pts(X0, Y0, X1, Y1); W = max(1, int(round(w * c.k))); n = len(pts); short = n < 6 * c.k
    for i, (x, y) in enumerate(pts):
        low = sock is not None and i >= n * (1 - sock_frac)
        for dx in range(W):
            xx = x + dx - (W - 1) // 2
            if 0 <= xx < c.w and 0 <= y < c.h and not c.lock[y, xx]:
                lit = 0.42 if (low or short) else (lit_cols[0] if dx == 0 else lit_cols[1])
                c.m[y, xx] = sock if low else mat; c.l[y, xx] = lit - (0.18 if far else 0.0); c.fixed.pop((xx, y), None)
    fx, fy = pts[-1]
    for d in range(1, int(round(paw * c.k)) + 1):
        xx = fx + (W - 1) - (W - 1) // 2 + d
        if 0 <= xx < c.w and 0 <= fy < c.h:
            c.m[fy, xx] = sock if sock is not None else mat; c.l[fy, xx] = 0.42 - (0.18 if far else 0)
    return pts


def eye(c, x, y, col, h=2, w=1):
    for dy in range(h):
        for dx in range(w): c.put(x + dx, y + dy, col)


def patch_for(c, min_patch=3):
    """How small a patch of one tone may be: bigger sprites merge bigger slivers (a 2 px sliver on a 64 px bear is still noise)."""
    return min_patch + (0 if c.O < 60 else (1 if c.O < 90 else 2))


def finish(c, steps=None, min_patch=3):
    """Render (light -> ramp steps, small patches merged) and add the 1 px selective outline."""
    mp = patch_for(c, min_patch)
    st = dict(getattr(c, 'steps', {})); st.update(steps or {})
    img = deorphan(tidy(outline(tidy(c.render(steps=st, min_patch=mp)), PAL)), set(c.fixed.keys()))
    return one_piece(paint_thin(img, getattr(c, 'thin', {})))


def one_piece(img, most=4):
    """A crumb of 4 px or less cut off from the rest (a blade tip that a small canvas rasterized apart) is dropped: a sprite is one piece."""
    from scipy import ndimage
    a = np.array(img); lab, n = ndimage.label(a[..., 3] > 0, structure=np.ones((3, 3)))
    if n <= 1: return img
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    for i, sz in enumerate(sizes):
        if sz <= most and sz < sizes.max(): a[lab == i + 1] = 0
    return Image.fromarray(a, 'RGBA')


def paint_thin(img, thin):
    """Paint thin parts over the finished picture (no outline round them); where one crosses another part in a checker, tidy it."""
    if not thin: return img
    a = np.array(img)
    for (x, y), col in thin.items(): a[y, x, :3] = col; a[y, x, 3] = 255
    return tidy(Image.fromarray(a, 'RGBA'))


def flat(c, min_patch=3, noline=None):
    """Render a layer without its outline (for compose). noline: a mask (output pixels) where this layer draws no inner line over the
    layers under it, where a part grows out of another (the back of a head into its neck) instead of lying over it."""
    mp = patch_for(c, min_patch)
    im = c.render(steps=dict(getattr(c, 'steps', {})), min_patch=mp); im.info['fixed'] = set(c.fixed.keys())
    if noline is not None: im.info['noline'] = noline
    im.info['thin'] = dict(getattr(c, 'thin', {}))
    return im


def inner_col(rgb):
    """The colour of an inner line drawn along a nearer part where it overlaps a farther one: a dark step of the nearer part's own ramp."""
    st = PAL.step_of(rgb)
    if st is None: return PAL.col('ink', 2)
    r = PAL.ramp(st[0]); s_ = max(0, min(st[1] - 2, 1 if len(r) >= 5 else 0))
    oc = r[s_]
    if luma(oc) > luma(rgb) * 0.82: oc = PAL.col('ink', 2)
    return oc


def compose(layers, inner=None, selective=False):
    """Composite rendered layers (back to front). Where a nearer layer's edge lies over a farther layer, a 1 px inner line in a dark step
    of the nearer part's ramp separates them (inner[i] False skips it for layer i). Then the 1 px outline round the whole.
    selective (big sprites, 0.92.0): no inner line where the part behind is already clearly darker or another colour than the part in front
    (the far legs of a 96 px boss are a step darker): the edge between them reads by itself, and a 1 px line there is only grain."""
    base = None; keep = set(); thins = []; ops = []
    for i, im in enumerate(layers):
        keep |= set(im.info.get('fixed', ())); thins.append(im.info.get('thin', {})); ops.append(np.array(im)[..., 3] > 0)
        a = np.array(im)
        if base is None: base = a.copy(); continue
        op = a[..., 3] > 0; under = base[..., 3] > 0
        if inner is None or inner[i]:
            ring = grow(op, 1) & ~op & under
            if im.info.get('noline') is not None: ring &= ~im.info['noline']
            nb = np.zeros_like(ring)                                        # a lone pixel of inner line is noise, not a line: drop it
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx or dy: nb |= np.roll(np.roll(ring, dy, 0), dx, 1)
            ring &= nb
            for y, x in zip(*np.nonzero(ring)):
                best = None
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1] and op[yy, xx]:
                        col = tuple(int(v) for v in a[yy, xx, :3])
                        if best is None or luma(col) < luma(best): best = col
                if best is None: continue
                if selective:
                    behind = tuple(int(v) for v in base[y, x, :3])
                    if luma(behind) <= luma(best) * 0.8 or sum((p - q) ** 2 for p, q in zip(behind, best)) > 70 ** 2: continue
                base[y, x, :3] = inner_col(best); base[y, x, 3] = 255
        base[op] = a[op]
    out = deorphan(tidy(outline(tidy(Image.fromarray(base, 'RGBA')), PAL)), keep)
    for i, th in enumerate(thins):                                     # a layer's thin parts are hidden by the layers in front of it
        if not th: continue
        front = np.zeros_like(ops[0])
        for j in range(i + 1, len(ops)): front |= ops[j]
        out = paint_thin(out, {p: c_ for p, c_ in th.items() if not front[p[1], p[0]]})
    return one_piece(out)


def deorphan(img, keep=()):
    """An inside pixel that no neighbour shares a colour with (where layers meet) takes its most common neighbour's colour; pixels placed by
    hand (eyes, noses, glints: `keep`) stay."""
    a = np.array(img); h, w = a.shape[:2]; op = a[..., 3] > 0; inner = shrink(op, 1); out = a.copy()
    key = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    for y, x in zip(*np.nonzero(inner)):
        if (x, y) in keep: continue
        votes = {}; same = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not (dx or dy): continue
                yy, xx = y + dy, x + dx
                if 0 <= yy < h and 0 <= xx < w and op[yy, xx]:
                    kk = key[yy, xx]; same += kk == key[y, x]; votes[kk] = votes.get(kk, 0) + 1
        if same == 0 and votes:
            best = max(votes, key=votes.get); yy, xx = next((yy, xx) for yy in range(max(0, y - 1), min(h, y + 2)) for xx in range(max(0, x - 1), min(w, x + 2)) if key[yy, xx] == best)
            out[y, x] = a[yy, xx]
    return Image.fromarray(out, 'RGBA')


def tidy(img):
    """Across the whole picture, a 2 x 2 checkerboard of two colours (a b / b a: dither, made where two layers meet) loses it: the lower
    right pixel takes the lower left's colour."""
    a = np.array(img); h, w = a.shape[:2]
    key = (a[..., 0].astype(np.int64) << 24) | (a[..., 1].astype(np.int64) << 16) | (a[..., 2].astype(np.int64) << 8) | a[..., 3]
    for y in range(h - 1):
        for x in range(w - 1):
            if a[y, x, 3] == 0 or a[y, x + 1, 3] == 0 or a[y + 1, x, 3] == 0 or a[y + 1, x + 1, 3] == 0: continue
            p_, q_, r_, s_ = key[y, x], key[y, x + 1], key[y + 1, x], key[y + 1, x + 1]
            if p_ == s_ and q_ == r_ and p_ != q_: a[y + 1, x + 1] = a[y + 1, x]; key[y + 1, x + 1] = key[y + 1, x]
    return Image.fromarray(a, 'RGBA')


# ------------------------------------------------------------------ forms
def ramp_len(name): return len(PAL.ramp(name))


def mid_first(name, tones=3):
    """The first step for `tones` tones sitting in the middle-to-light part of a ramp (step 0 stays for the outline)."""
    n = ramp_len(name); return max(1, min(n - tones, (n - tones + 1) // 2 + (1 if n >= 6 else 0)))


def cuts(n):
    return {1: [], 2: [0.55], 3: [0.48, 0.80], 4: [0.40, 0.62, 0.84]}[n]


def tone(c, mat_name, tones=3, first=None):
    """steps spec for a material: (cuts, first step)."""
    f = mid_first(mat_name, tones) if first is None else first
    return (cuts(tones), f)


# ------------------------------------------------------------------ sheets
FRAME_NAMES = ['idle', 'idle2', 'walk1', 'walk2', 'walk3', 'walk4', 'wind', 'strike', 'hurt', 'wind2', 'follow', 'front1', 'front2', 'back1', 'back2']


def assemble(rows, O):
    """rows: list of 15-frame lists (one per form). Returns the sheet image."""
    sh = Image.new('RGBA', (O * 15, O * len(rows)))
    for r, fr in enumerate(rows):
        for i, im in enumerate(fr):
            assert im.size == (O, O), (im.size, O)
            sh.alpha_composite(im, (i * O, r * O))
    return sh


def used_box(imgs):
    """The union bounding box [x, y, w, h] of the drawn pixels of the given frames."""
    U = None
    for im in imgs:
        a = np.array(im)[..., 3] > 0
        if not a.any(): continue
        ys = np.nonzero(a.any(1))[0]; xs = np.nonzero(a.any(0))[0]; b = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]
        U = b if U is None else [min(U[0], b[0]), min(U[1], b[1]), max(U[2], b[2]), max(U[3], b[3])]
    return [int(U[0]), int(U[1]), int(U[2] - U[0]), int(U[3] - U[1])]


def field_k(box):
    """How large the card-game field draws this box (DB.draw_creature into 76 x 58, at most 3x): to keep the field from changing much."""
    bw, bh = box[2], box[3]; k = max(1, min(3, int(math.floor(min(76.0 / bw, 58.0 / bh)))))
    if bw > 76 or bh > 58: k = min(76.0 / bw, 58.0 / bh)
    return k


def update_data(path_rel, sid, box):
    """Change only this species' box in a data file, keeping the file's own layout (indent 1) and every other key."""
    d = load_json(path_rel); hit = False
    for s in d:
        if s['id'] == sid:
            s['box'] = [int(v) for v in box]; hit = True
    assert hit, sid
    open(P(path_rel), 'w').write(json.dumps(d, indent=1))


def species_entry(sid):
    for rel in ('data/creatures.json', 'data/enemies.json'):
        for s in load_json(rel):
            if s['id'] == sid: return s, rel
    raise KeyError(sid)


def check_frames(sid, rows, tag=''):
    """report() on every frame; returns (n, passed, worst lines, all reports)."""
    out = []
    for r, fr in enumerate(rows):
        for i, im in enumerate(fr):
            kind = 'small' if (np.array(im)[..., 3] > 0).sum() <= 400 else 'sprite'
            out.append(report(im, PAL, kind, '%s%s_r%d_f%02d' % (sid, tag, r, i)))
    return out
