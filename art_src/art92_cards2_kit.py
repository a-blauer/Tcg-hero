# 0.92.0 (cards2): the shared kit for region 2's creature card pictures (CARD_SPEC.md section 1): the Tidelands (Saltwind Coast,
# Mirefen, Sporehollow), the caves and four bosses. Copied from the region 1 card helper's art92_cards1_kit.py (cards1) so the whole set
# is painted one way, with region 2's rig (art92_cr2_rig.py) underneath.
# Every picture is painted once per form on a tall canvas (134 x 224, the Mythic full art) in which the "master" picture, 134 x 104,
# sits at y = 22; the five rows of assets/card_art/<id>.png are crops of it at 1:1:
#   rows 0-2 (Common, Uncommon, Rare) 124 x 100: master x 5..129, y 2..102;  row 3 (Epic) 134 x 104: the master;  row 4 (Mythic): all.
# Species code draws in master coordinates (x 0..134, y 0..104; y < 0 is the sky above, y > 104 the ground below, for the Mythic).
# How a picture is made (CARD_ART_RESEARCH.md 5): a scene of flat, clean layers (sky, far, middle, ground) lit for its hour; the
# creature as layers of parts, each lit as a rounded form from the picture's own key light (an "inflated" silhouette: a dome from its
# distance field, so any shape reads round without noise), cut into 3-4 tones of its palette ramp, joined with inner lines and a
# selective outline, then a rim of the second light along the edges that face it; a foreground plane; the element's air. Every
# opaque pixel is a palette colour: shadows and glows on the scene are steps along the ground's own ramp, never alpha blends.
import math, os, json
import numpy as np
from PIL import Image
from scipy import ndimage
from art92_common import *                      # noqa: F401,F403  (PAL, P, Canvas, masks, report, sheet, ...)
import art92_cr2_rig as RIG                    # the region's creature rig: compose(), tidy(), deorphan(), its fixed outline()

W, H, OY = 134, 224, 22
ROW_SIZE = [(124, 100), (124, 100), (124, 100), (134, 104), (134, 224)]
ROW_Y = [0, 100, 200, 300, 404]
WIN = [(5, 24, 129, 124)] * 3 + [(0, 22, 134, 126), (0, 0, 134, 224)]          # each row's crop of the tall canvas
PREV = os.environ.get('PREVIEW_CARDS2', '/tmp/peek_cards2/sheets')
os.makedirs(PREV, exist_ok=True)
TOP_LEFT = np.array([-0.55, -0.70, 0.46]); TOP_LEFT = TOP_LEFT / np.linalg.norm(TOP_LEFT)


def unit(v):
    v = np.asarray(v, float); return v / max(1e-9, np.linalg.norm(v))


def C(name, step):
    """A palette colour by ramp and step (negative counts from the light end)."""
    return PAL.col(name, step)


# ==================================================================== the picture canvas
class PC(Canvas):
    """A Canvas the size of the tall card (134 x 224), addressed in master coordinates (y + 22). It lights with its own key light
    (`key`, x right, y down, z toward us), records each material's tone cuts for render(), and keeps thin lines and fixed pixels."""
    def __init__(self, key=None, seed=1):
        super().__init__(W, H, PAL, seed)
        self.key = unit(key if key is not None else TOP_LEFT); self.steps = {}; self.thin = {}

    def Y(self, y): return y + OY
    # -- masks in master coordinates
    def ellipse(self, cx, cy, rx, ry): return ellipse_mask(W, H, cx, cy + OY, max(0.3, rx), max(0.3, ry))
    def rell(self, cx, cy, rx, ry, ang):
        """An ellipse turned by `ang` degrees (clockwise on screen)."""
        yy, xx = np.mgrid[0:H, 0:W]; x = xx + 0.5 - cx; y = yy + 0.5 - (cy + OY); a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
        u = x * ca + y * sa; v = -x * sa + y * ca; return (u / max(rx, 0.3)) ** 2 + (v / max(ry, 0.3)) ** 2 <= 1.0
    def poly(self, pts): return poly_mask(W, H, [(x, y + OY) for x, y in pts])
    def rect(self, x0, y0, x1, y1): return rect_mask(W, H, int(round(x0)), int(round(y0 + OY)), int(round(x1)), int(round(y1 + OY)))
    def path(self, pts): return path_mask(W, H, [(x, y + OY) for x, y in pts])
    def blank(self): return np.zeros((H, W), bool)
    def seg(self, a, b, w):
        """Pixels within w/2 of the segment a-b (round ends)."""
        yy, xx = np.mgrid[0:H, 0:W]; px, py = xx + 0.5, yy + 0.5 - OY
        dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy
        t = np.clip(((px - a[0]) * dx + (py - a[1]) * dy) / L2, 0, 1) if L2 > 1e-9 else np.zeros_like(px)
        return (px - a[0] - t * dx) ** 2 + (py - a[1] - t * dy) ** 2 <= (w / 2.0) ** 2
    def limbm(self, pts, widths):
        """A tapered limb along a polyline: widths per point (round joints); fewer widths than points are spread along it."""
        m = self.blank()
        if len(widths) != len(pts):
            ws = np.array(widths, float); widths = list(np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(ws)), ws))
        for i in range(len(pts) - 1):
            w0, w1 = widths[i], widths[i + 1]; n = max(2, int(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) / 1.5) + 1)
            for k in range(n):
                t = k / (n - 1.0); x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
                m |= self.ellipse(x, y, (w0 + (w1 - w0) * t) / 2.0, (w0 + (w1 - w0) * t) / 2.0)
        return m
    def curve(self, pts, n=24):
        """A smooth path through control points (Catmull-Rom), as float points in master coordinates."""
        P_ = [pts[0]] + list(pts) + [pts[-1]]; out = []
        for i in range(1, len(P_) - 2):
            p0, p1, p2, p3 = [np.array(p, float) for p in P_[i - 1:i + 3]]
            for k in range(n):
                t = k / float(n); out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
        out.append(tuple(pts[-1])); return out
    # -- materials
    def mat(self, name, tones=3, first=None, cut=None):
        """A material with `tones` tones from step `first` (default: centred in the middle-to-light part of the ramp)."""
        mi = self.material(name); f = RIG.mid_first(name, tones) if first is None else first
        self.steps[mi] = ((cut if cut is not None else RIG.cuts(tones)), f); return mi
    # -- light
    def shade(self, mask, depth=1.0, amb=0.22, soft=0.9, key=None, flat=0.0, sigma=None, bounce=0.0, bounce_dir=(0.1, 0.95, 0.3)):
        """Light for a rounded form with this silhouette: a dome from its distance field (rounded edges) plus a wide soft dome
        (sigma: about a third of the part's thickness), so the light falls off across the whole form instead of ringing its outline
        (no pillow shading); depth: how round. Lit by the key. Returns the light array (use it for several materials over one form)."""
        k_ = unit(key) if key is not None else self.key
        d = ndimage.distance_transform_edt(np.pad(mask, 1)).astype(float)[1:-1, 1:-1]
        if sigma is None: sigma = max(1.2, min(4.5, float(d.max()) * 0.6))
        h = np.sqrt(d) * depth * 2.0 + ndimage.gaussian_filter(mask.astype(float), sigma) * sigma * 2.2 * depth
        if soft: h = ndimage.gaussian_filter(h, soft)
        gy, gx = np.gradient(h); n = np.dstack([-gx, -gy, np.ones_like(h) * (1.0 + flat)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        L = amb + (1 - amb) * np.clip(n @ k_, 0, 1)
        if bounce: L = L + bounce * np.clip(n @ unit(bounce_dir), 0, 1)            # light thrown back up from the ground (a warm lane)
        return L
    def ball(self, mask, mat, cx, cy, rx, ry, amb=0.22, k=1.0, base=0.0, key=None):
        """Light a part as a ball centred at cx, cy (master coordinates)."""
        k_ = unit(key) if key is not None else self.key
        yy, xx = np.mgrid[0:H, 0:W]; nx = (xx + 0.5 - cx) / rx; ny = (yy + 0.5 - cy - OY) / ry; d = np.clip(nx * nx + ny * ny, 0, 1)
        nz = np.sqrt(1 - d); lit = amb + (1 - amb) * np.clip(nx * k_[0] + ny * k_[1] + nz * k_[2], 0, 1)
        return self._put(mask, mat, base + k * lit)
    def paint(self, mask, mat, lit, dl=0.0):
        """Fill `mask` with a material, its light taken from an array (or one value), raised or lowered by dl."""
        L = lit if np.ndim(lit) else np.full((H, W), float(lit))
        return self._put(mask, mat, L + dl)
    def form(self, mask, mat, depth=1.0, amb=0.22, dl=0.0, soft=0.9, key=None, sigma=None, bounce=0.0):
        """A rounded part in one material: its own dome, lit by the key (sigma from the part's thickness unless given)."""
        return self.paint(mask, mat, self.shade(mask, depth, amb, soft, key, sigma=sigma, bounce=bounce), dl)
    def plane(self, mask, mat, normal, amb=0.25, dl=0.0, key=None):
        """A flat face pointing along `normal`."""
        k_ = unit(key) if key is not None else self.key
        return self.paint(mask, mat, amb + (1 - amb) * max(0.0, float(unit(normal) @ k_)), dl)
    def line(self, pts, col, w=1):
        """A thin part drawn as its own line over the finished layer (not outlined again): pts in master coordinates."""
        q = curve_pts([(x, y + OY) for x, y in pts]) if len(pts) > 2 else line_pts(pts[0][0], pts[0][1] + OY, pts[-1][0], pts[-1][1] + OY)
        for i, (x, y) in enumerate(q):
            cc = col[min(len(col) - 1, int(i * len(col) / max(1, len(q))))] if isinstance(col, list) else col
            for d in range(w):
                if 0 <= x + d < W and 0 <= y < H: self.thin[(x + d, y)] = tuple(cc)
        return q
    def dot(self, x, y, col):
        """One exact pixel (an eye, a glint) in master coordinates."""
        Canvas.put(self, int(math.floor(x)), int(math.floor(y + OY)), col)
    def dots(self, pts, col):
        for x, y in pts: self.dot(x, y, col)


# ==================================================================== rendering (vectorized: light -> ramp steps -> clean)
def _nb_same(idx, mat):
    h, w = idx.shape; same = np.zeros((h, w), int)
    pi = np.pad(idx, 1, constant_values=-99); pm = np.pad(mat, 1, constant_values=-2)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx or dy:
                same += (pi[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] == idx) & (pm[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] == mat)
    return same


def render(c, min_patch=3, extra=None):
    """The canvas's light cut into ramp steps by each material's recorded tone cuts; single pixels merged; small patches merged."""
    st = dict(c.steps); st.update(extra or {})
    idx = np.full((c.h, c.w), -1, int); L = np.clip(c.l, 0, 1)
    for mi, ramp in enumerate(c.ramps):
        msk = c.m == mi
        if not msk.any(): continue
        n = len(ramp)
        if mi in st:
            cuts_, first = st[mi] if isinstance(st[mi], tuple) else (st[mi], 1)
            v = np.searchsorted(np.array(cuts_), L, side='right') + first
        else:
            v = 1 + np.floor(L * (n - 1 - 1e-6)).astype(int)
        idx[msk] = np.clip(v, 1, n - 1)[msk]
    mat = c.m
    for _ in range(2):                                                        # a pixel no neighbour of its material shares a step with
        same = _nb_same(idx, mat); lone = (mat >= 0) & (same == 0)
        if not lone.any(): break
        for y, x in zip(*np.nonzero(lone)):
            v = {}
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if (dx or dy) and 0 <= yy < c.h and 0 <= xx < c.w and mat[yy, xx] == mat[y, x]: v[idx[yy, xx]] = v.get(idx[yy, xx], 0) + 1
            if v: idx[y, x] = max(v, key=v.get)
    if min_patch > 2: idx = _merge_small(idx, mat, min_patch)
    img = np.zeros((c.h, c.w, 4), np.uint8)
    for mi, ramp in enumerate(c.ramps):
        msk = mat == mi
        if msk.any(): arr = np.array(ramp, np.uint8); img[msk, :3] = arr[np.clip(idx[msk], 0, len(ramp) - 1)]; img[msk, 3] = 255
    for (x, y), col in c.fixed.items(): img[y, x, :3] = col; img[y, x, 3] = 255
    im = Image.fromarray(img, 'RGBA'); im.info['fixed'] = set(c.fixed.keys()); im.info['thin'] = dict(c.thin)
    return im


def _merge_small(idx, mat, min_patch, passes=3):
    out = idx.copy()
    for _ in range(passes):
        changed = 0; key = np.where(mat >= 0, mat * 64 + out, -1)
        for v in np.unique(key[key >= 0]):
            m = key == v; lab, n = ndimage.label(m, structure=np.ones((3, 3)))
            if not n: continue
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            for li in np.nonzero(sizes < min_patch)[0] + 1:
                pm = lab == li; ring = ndimage.binary_dilation(pm, structure=np.ones((3, 3))) & ~pm & (mat == v // 64)
                if not ring.any(): continue
                vals, counts = np.unique(out[ring], return_counts=True); out[pm] = vals[np.argmax(counts)]; changed += 1
        if not changed: break
    return out


def layer(c, min_patch=3, noline=None):
    """A part layer for compose(): rendered, no outline yet."""
    im = render(c, min_patch)
    if noline is not None: im.info['noline'] = noline
    return im


def creature(layers, rim=None, inner=None, selective=True):
    """Join a creature's part layers (back to front) with inner lines and the selective outline (the region rig's compose), then its
    rim light (see rim())."""
    img = RIG.compose(layers, inner=inner)                              # 0.92.0 (cards2): region 2's rig composes the same way (no selective switch)
    if rim: img = rim_light(img, **rim)
    return img


def single(c, min_patch=3, rim=None):
    """One layer, outlined (a prop, a plant)."""
    img = RIG.compose([render(c, min_patch)])
    if rim: img = rim_light(img, **rim)
    return img


# ==================================================================== the second light: a rim along the edges that face it
def rim_light(img, dx=1.0, dy=-0.4, width=1, col=None, up=2, min_dot=0.35, skip=None):
    """The edge pixels (just inside the outline) whose outward direction faces (dx, dy) become a rim: `col` (an rgb, or a ramp name
    whose light end is used), or `up` steps lighter along their own ramp. width: how many pixels in. skip: a mask to leave alone."""
    a = np.array(img); op = a[..., 3] > 0
    if not op.any(): return img
    body = op.copy(); er = ndimage.binary_erosion(op)
    for y, x in zip(*np.nonzero(op & ~er)):                                   # the outline ring stays: the rim is inside it
        st = PAL.step_of(a[y, x, :3])
        if st is not None and (st[1] <= 1 or st[0] == 'ink'):
            body[y, x] = False
    fat = ndimage.gaussian_filter(op.astype(float), 1.6); gy, gx = np.gradient(fat)
    n = np.dstack([-gx, -gy]); nn = np.linalg.norm(n, axis=-1); nn[nn < 1e-6] = 1e-6; n /= nn[..., None]
    d = unit([dx, dy]); facing = (n[..., 0] * d[0] + n[..., 1] * d[1]) > min_dot
    edge = body & ~ndimage.binary_erosion(body, iterations=width)
    sel = edge & facing
    if skip is not None: sel &= ~skip
    out = a.copy()
    for y, x in zip(*np.nonzero(sel)):
        rgb = tuple(int(v) for v in a[y, x, :3])
        if col is None: out[y, x, :3] = PAL.lighter(rgb, up)
        elif isinstance(col, str): out[y, x, :3] = PAL.col(col, -1 if luma(rgb) > 0.45 else -2)
        else: out[y, x, :3] = col
    return Image.fromarray(out, 'RGBA')


def rim_of(t, width=1, own=False):
    """The rim light of a time of day (TIMES[...]['rim']: direction and colour ramp), or one in the creature's own lighter steps."""
    dx, dy, col = t['rim']; col = t.get('rim_col', col)
    if t.get('name') in ('day', 'overcast', 'storm', 'fog') and 'rim_col' not in t: own = True      # by day the rim is the fur's own light
    return dict(dx=dx, dy=dy, col=None if own else col, up=2 if not own else 1, width=width)


# ==================================================================== palette-safe darkening and lighting of a finished picture
def steps(img, mask, k):
    """Move every opaque pixel under `mask` k steps along its own ramp (negative: darker). Pixels not in the palette stay."""
    a = np.array(img); sel = mask & (a[..., 3] > 0)
    cache = {}
    for y, x in zip(*np.nonzero(sel)):
        rgb = (int(a[y, x, 0]), int(a[y, x, 1]), int(a[y, x, 2]))
        if rgb not in cache: cache[rgb] = PAL.lighter(rgb, k) if k > 0 else PAL.darker(rgb, -k)
        a[y, x, :3] = cache[rgb]
    return Image.fromarray(a, 'RGBA')


def to_ramp(img, mask, ramp, shift=0):
    """Recolour every pixel under `mask` to the same relative step of another ramp (a glow, a moonlit patch)."""
    a = np.array(img); sel = mask & (a[..., 3] > 0); dst = PAL.ramp(ramp)
    for y, x in zip(*np.nonzero(sel)):
        st = PAL.step_of(a[y, x, :3])
        if st is None: continue
        src = PAL.ramp(st[0]); j = round(st[1] * (len(dst) - 1) / max(1, len(src) - 1)) + shift
        a[y, x, :3] = dst[max(0, min(len(dst) - 1, j))]
    return Image.fromarray(a, 'RGBA')


def shadow_on(img, cx, cy, rx, ry, k=1, soft=True):
    """A contact or cast shadow on a finished scene: the ground under it a step (or k) darker along its own ramp, a half step (one
    step on a ring) at the rim when `soft`. Master coordinates."""
    inner = ellipse_mask(W, H, cx, cy + OY, rx * 0.72, ry * 0.72); outer = ellipse_mask(W, H, cx, cy + OY, rx, ry)
    img = steps(img, inner, -(k + 1) if soft and k >= 1 else -k)
    return steps(img, outer & ~inner, -k)


def paste(dst, src, x=0, y=0):
    dst.alpha_composite(src, (int(x), int(y))); return dst


def mask_of(img):
    return np.array(img)[..., 3] > 0


def snap(img):
    """Guard: every opaque pixel a palette colour, alpha 0 or 255 (the picture is UI: no translucency left)."""
    a = np.array(img); op = a[..., 3] > 0; rgb = a[..., :3].reshape(-1, 3)
    bad = np.array([tuple(c) not in PAL.where for c in map(tuple, rgb)]).reshape(op.shape) & op
    if bad.any(): a[bad, :3] = PAL.nearest(a[bad, :3].astype(float))
    a[..., 3] = np.where(op, 255, 0); return Image.fromarray(a, 'RGBA')


# ==================================================================== small things the scenes are built from
def blob_cloud(c, x, y, w, h, mat, seed=0, light=None):
    """A clean cumulus: a few round lobes on a flat base, lit from the key (its top bright, its base a step down)."""
    rng = np.random.RandomState(seed); lobes = []; n = max(3, int(w / 7))
    for i in range(n):
        t = (i + 0.5) / n; lx = x - w / 2 + t * w; ly = y - h * (0.35 + 0.55 * math.sin(t * math.pi)) * (0.8 + 0.3 * rng.rand())
        r = h * (0.38 + 0.32 * math.sin(t * math.pi)) * (0.85 + 0.25 * rng.rand()); lobes.append((lx, ly, r * 1.15, r))
    m = c.blank()
    for lx, ly, rx, ry in lobes: m |= c.ellipse(lx, ly, rx, ry)
    m &= ~c.rect(x - w, y + 0.5, x + w, y + h * 3)
    c.form(m, mat, depth=0.9, amb=0.35, soft=1.4)
    return m


def tuft(c, x, y, h, mat, lean=0.0, n=3, spread=2.0, light=(0.35, 0.95)):
    """A tuft of grass blades rooted at (x, y): n blades, h tall, leaning."""
    for i in range(n):
        dx = (i - (n - 1) / 2.0) * spread; hh = h * (0.7 + 0.3 * ((i * 7) % 3) / 2.0); tip = (x + dx * 1.6 + lean * hh, y - hh)
        pts = line_pts(x + dx, y + OY, tip[0], tip[1] + OY)
        for j, (px, py) in enumerate(pts):
            if 0 <= px < W and 0 <= py < H: c.m[py, px] = mat; c.l[py, px] = light[0] + (light[1] - light[0]) * j / max(1, len(pts) - 1)


def leaf_shape(c, x, y, L, w, ang, mat, lit=0.6, midrib=None):
    """A pointed leaf, its stem end at (x, y), length L along `ang` degrees (0 = right, 90 = down)."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    pts = [(x, y), (x + ux * L * 0.35 + nx * w, y + uy * L * 0.35 + ny * w), (x + ux * L, y + uy * L), (x + ux * L * 0.35 - nx * w, y + uy * L * 0.35 - ny * w)]
    m = c.poly(pts); c.paint(m, mat, lit)
    if midrib is not None: c.line([(x, y), (x + ux * L * 0.85, y + uy * L * 0.85)], midrib)
    return m


def scatter_pts(x0, y0, x1, y1, n, min_d, seed=1, avoid=None):
    pts = scatter(int(x1 - x0), int(y1 - y0), n, min_d, seed=seed, wrap=False, avoid=None if avoid is None else (lambda p: avoid((p[0] + x0, p[1] + y0))))
    return [(x + x0, y + y0) for x, y in pts]


def motes(img, pts, cols, shape='dot'):
    """Air: small clean sparks, flakes, petals, embers or motes (1 px, a 2 px dash or a 3 px plus), in palette colours, master coordinates."""
    a = np.array(img)
    for i, (x, y) in enumerate(pts):
        col = cols[i % len(cols)]; x = int(x); y = int(y) + OY
        if shape == 'plus': cells = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
        elif shape == 'dash': cells = [(0, 0), (1, 0)]
        elif shape == 'diag': cells = [(0, 0), (1, -1)]
        elif shape == 'petal': cells = [(0, 0), (1, 0), (0, 1)]
        elif shape == 'flake': cells = [(0, 0), (1, 1), (-1, 1), (0, 2), (1, -1), (-1, -1)] if i % 3 == 0 else [(0, 0), (1, 0), (0, 1), (1, 1)]
        elif shape == 'big': cells = [(0, 0), (1, 0), (0, 1), (1, 1)]
        else: cells = [(0, 0)]
        for dx, dy in cells:
            xx, yy = x + dx, y + dy
            if 0 <= xx < W and 0 <= yy < H: a[yy, xx, :3] = col; a[yy, xx, 3] = 255
    return Image.fromarray(a, 'RGBA')


# ==================================================================== the five forms
def form_kind(name):
    """'base' (Common, Wildmark), 'pale', 'dusk', the element (ember, frost, storm, bloom) or 'gilded'."""
    n = (name or 'common').lower()
    return {'common': 'base', 'wildmark': 'base', 'pale': 'pale', 'dusk': 'dusk', 'gilded': 'gilded'}.get(n, n)


ELEMENT_RIM = {'ember': 'fire', 'frost': 'light_cool', 'storm': 'magic_gold', 'bloom': 'magic_green', 'gilded': 'magic_gold'}


def element_air(img, kind, seed=1, box=(0, -22, 134, 202), avoid=None, n=None):
    """The element's air over a finished Epic or Mythic scene: Ember drifting embers, Frost snowflakes, Storm wind streaks and a few
    sparks, Bloom petals and pollen, Gilded gold motes. `avoid` keeps them off the creature's face."""
    x0, y0, x1, y1 = box
    if kind == 'ember':
        pts = scatter_pts(x0, y0, x1, y1, n or 26, 9, seed, avoid); img = motes(img, pts[::2], [C('fire', 4), C('fire', 3)], 'diag')
        return motes(img, pts[1::2], [C('ember', 3), C('fire', 3)], 'dot')
    if kind == 'frost':
        pts = scatter_pts(x0, y0, x1, y1, n or 30, 9, seed, avoid); img = motes(img, pts[::3], [C('snow', 7)], 'plus')
        return motes(img, [p for i, p in enumerate(pts) if i % 3], [C('snow', 6), C('ice', 4)], 'dot')
    if kind == 'storm':
        pts = scatter_pts(x0, y0, x1, y1, n or 14, 16, seed, avoid); a = np.array(img)
        for i, (x, y) in enumerate(pts):                                          # wind streaks: short level dashes, light
            L = 5 + (i * 3) % 6
            for d in range(L):
                xx, yy = int(x) + d, int(y) + OY
                if 0 <= xx < W and 0 <= yy < H: a[yy, xx, :3] = C('light_cool', 2 if d % 4 else 1); a[yy, xx, 3] = 255
        img = Image.fromarray(a, 'RGBA'); sp = scatter_pts(x0, y0, x1, y1, 8, 18, seed + 5, avoid)
        return motes(img, sp, [C('magic_gold', 4), C('petal_yellow', 3)], 'plus' if False else 'dot')
    if kind == 'bloom':
        pts = scatter_pts(x0, y0, x1, y1, n or 22, 10, seed, avoid); img = motes(img, pts[::2], [C('leaf_blossom', 5), C('leaf_blossom', 4)], 'petal')
        return motes(img, pts[1::2], [C('petal_yellow', 3), C('magic_green', 4)], 'dot')
    if kind == 'gilded':
        pts = scatter_pts(x0, y0, x1, y1, n or 22, 11, seed, avoid); img = motes(img, pts[::3], [C('magic_gold', 4)], 'plus')
        return motes(img, [p for i, p in enumerate(pts) if i % 3], [C('magic_gold', 3), C('gold', 5)], 'dot')
    return img


# ==================================================================== output
def crop_rows(tall_imgs):
    """Five tall pictures (one per form) -> the species' 134 x 628 sheet (rows at y 0, 100, 200, 300, 404, narrow rows left-aligned)."""
    sheet_ = Image.new('RGBA', (134, 628), (0, 0, 0, 0))
    for r, im in enumerate(tall_imgs):
        x0, y0, x1, y1 = WIN[r]; sheet_.alpha_composite(im.crop((x0, y0, x1, y1)), (0, ROW_Y[r]))
    return sheet_


def row_focus(fx, fy):
    """A master-coordinate focus point -> [x, y] in each row's own coordinates."""
    out = []
    for r in range(5):
        x0, y0, _, _ = WIN[r]; out.append([int(round(fx - x0)), int(round(fy + OY - y0))])
    return out
