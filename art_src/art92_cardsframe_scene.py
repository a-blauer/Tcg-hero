import os
# 0.92.0 (cardsframe): a small scene painter for the pictures on spell, utility, trap, gear and field cards (art92_cardsframe_spells.py).
# A picture is painted back to front in flat shapes (no gradients, no noise): a sky in a few bands, far land as one silhouette, middle
# ground, the ground; then the creatures, drawn from their own world sheets at their own size (never scaled), with contact shadows;
# then light: a few stepped pools round whatever gives off light (an effect, a lamp), never a smooth fade; then the effect itself,
# bright and crisp. At the end every pixel is snapped to the master palette (no dither), so the whole set shares the world's colours.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_kit import *     # noqa

def H(hexs):
    hexs = hexs.lstrip('#'); return np.array([int(hexs[i:i + 2], 16) for i in (0, 2, 4)], float)

def R(ramp, step):
    c = C(ramp, step); return np.array(c[:3], float)

_SHEETS = {}
def sheet_of(sp):
    if sp not in _SHEETS: _SHEETS[sp] = np.array(Image.open(P('assets/creatures/%s.png' % sp)).convert('RGBA'))
    return _SHEETS[sp]

def species_size(sp):
    import json
    global _SIZES
    try: return _SIZES[sp]
    except NameError:
        _SIZES = {}
        for f in ('data/creatures.json', 'data/enemies.json'):
            for s in json.load(open(P(f))): _SIZES[s['id']] = int(s['size'])
    return _SIZES[sp]

_FIELD = {}
FIELD_OF = {0: 0, 1: 1, 2: 0, 3: 1, 4: 0, 5: 1, 6: 2, 7: 3, 8: 4, 9: 2, 10: 3, 11: 0, 12: 0, 13: 0, 14: 0}      # a world frame -> the field model's frame
def frame_img(sp, frame, form=0):
    """One frame of a creature, trimmed to what is drawn: (rgba, foot row, width). 0.92.1: from its card-table model (80 x 64 cells, about
    twice the detail of the world sprite, drawn for every creature) where it has one, so the spell pictures show their creatures big and
    clear; enemies (goblins and the like), which have no table model, from their world sheets as before."""
    fp = P('assets/creatures_field/%s.png' % sp)
    if os.path.exists(fp):
        if sp not in _FIELD: _FIELD[sp] = np.array(Image.open(fp).convert('RGBA'))
        fa = _FIELD[sp]; f = FIELD_OF.get(frame, 0)
        a = fa[form * 64:(form + 1) * 64, f * 80:(f + 1) * 80].copy()
        ys, xs = np.nonzero(a[..., 3] > 0)
        if len(ys): return a, int(ys.max()), 80
    z = species_size(sp); a = sheet_of(sp)[form * z:(form + 1) * z, frame * z:(frame + 1) * z].copy()
    ys, xs = np.nonzero(a[..., 3] > 0)
    if len(ys) == 0: return a, z - 1, z
    return a, int(ys.max()), z


class Scene:
    def __init__(self, w=134, h=100):
        self.w, self.h = w, h; self.rgb = np.zeros((h, w, 3), float); self.alpha_fx = []
        self.yy, self.xx = np.mgrid[0:h, 0:w]

    # ---------------------------------------------------------- flat painting
    def fill(self, m, col): self.rgb[m] = col
    def rect(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = [int(round(v)) for v in (x0, y0, x1, y1)]
        self.rgb[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = col
    def ell(self, cx, cy, rx, ry, col, m=None):
        e = ell_mask(self.w, self.h, cx, cy, rx, ry)
        if m is not None: e &= m
        self.rgb[e] = col; return e
    def poly(self, pts, col):
        m = poly_mask(self.w, self.h, pts); self.rgb[m] = col; return m
    def line(self, x0, y0, x1, y1, col, w=1):
        for (x, y) in line_pts(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))):
            for dx in range(w):
                for dy in range(w):
                    if 0 <= x + dx < self.w and 0 <= y + dy < self.h: self.rgb[y + dy, x + dx] = col
    def curve(self, pts, col, w=1):
        for (x, y) in curve_pts([(float(a), float(b)) for a, b in pts]):
            for dx in range(w):
                for dy in range(w):
                    if 0 <= x + dx < self.w and 0 <= y + dy < self.h: self.rgb[y + dy, x + dx] = col
    def px(self, x, y, col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h: self.rgb[y, x] = col

    # ---------------------------------------------------------- places
    def sky(self, kind):
        """The sky in flat bands, top to bottom."""
        bands = {
            'day': ['92c1e0', '9fcbe6', 'b8dcf0', 'cfedfb'], 'dusk': ['4f2d75', '7a4c9c', 'a0547c', 'd87ca2', 'f0c187'],
            'night': ['161438', '1a1c59', '232750', '323e6c'], 'dawn': ['7a4c9c', 'd87ca2', 'f9b3c1', 'fee5b9'],
            'gold': ['6981c8', 'b98dc1', 'f0c187', 'f6c469', 'fee0b8'], 'overcast': ['8b8994', '9c9ba2', 'adabb4', 'c0c0c5'],
            'storm': ['33313c', '4d4b56', '535a85', '6a6873'], 'noon': ['6ea2c9', '92c1e0', 'b8dcf0', 'cfedfb'],
            'dark': ['141019', '1f1a28', '2b2536', '3a3346']}[kind]
        n = len(bands); hz = self.h
        for i, c in enumerate(bands):
            self.rect(0, int(i * 52 / n), self.w, int((i + 1) * 52 / n) + 1, H(c))
        self.rect(0, 52, self.w, self.h, H(bands[-1]))
        if kind == 'night':                                            # a few stars, placed
            for (x, y) in ((12, 6), (30, 14), (51, 4), (77, 10), (96, 5), (118, 16), (126, 8), (64, 20), (8, 24), (104, 26)):
                self.px(x, y, H('cfedfb'))
        return self

    def clouds(self, y, col, col_lo, seed=1, n=3):
        rng = np.random.default_rng(seed)
        for k in range(n):
            cx = 10 + (k * 50 + int(rng.integers(0, 30))) % (self.w - 10); cy = y + int(rng.integers(-6, 6)); rw = 12 + int(rng.integers(0, 10))
            m = self.ell(cx, cy, rw, 4, col) | self.ell(cx - rw * 0.4, cy - 2, rw * 0.5, 4, col) | self.ell(cx + rw * 0.35, cy - 3, rw * 0.45, 4, col)
            self.rgb[m & (self.yy >= cy + 2)] = col_lo
        return self

    def hills(self, y, amp, col, seed=1, freq=1.0, col_top=None):
        """Far land as one silhouette from row y, its edge a slow wave."""
        ph = seed * 1.7
        edge = y + amp * (0.55 * np.sin(self.xx[0] * 0.045 * freq + ph) + 0.3 * np.sin(self.xx[0] * 0.11 * freq + ph * 2.1) + 0.15 * np.sin(self.xx[0] * 0.23 * freq + ph * 3.3))
        m = self.yy >= np.round(edge)[None, :]
        self.rgb[m] = col
        if col_top is not None: self.rgb[m & ~np.roll(m, 1, 0)] = col_top
        return m

    def ground(self, y, col, edge=None):
        m = self.yy >= y
        if edge is not None: m = self.yy >= np.round(y + edge(self.xx[0]))[None, :]
        self.rgb[m] = col; return m

    def treeline(self, y, cols, seed=1, n=9, r=(7, 12)):
        """A row of round-crowned trees along y: a dark and a light tone, lit from the left."""
        rng = np.random.default_rng(seed); dark, mid = cols
        for k in range(n):
            cx = int(-6 + k * (self.w + 12) / n + rng.integers(-4, 5)); rr = int(rng.integers(r[0], r[1] + 1)); cy = y - rr + 3
            m = self.ell(cx, cy, rr, rr * 0.9, dark)
            self.rgb[m & (self.xx < cx - rr * 0.1) & (self.yy < cy + rr * 0.2)] = mid
        self.rect(0, y, self.w, y + 2, dark)
        return self

    def pines(self, y, cols, seed=1, n=8, hgt=(16, 26)):
        rng = np.random.default_rng(seed); dark, mid = cols
        for k in range(n):
            cx = int(k * self.w / n + rng.integers(-3, 4)); hh = int(rng.integers(hgt[0], hgt[1] + 1)); w = hh * 0.38
            m = self.poly([(cx, y - hh), (cx + w, y), (cx - w, y)], dark)
            self.rgb[m & (self.xx < cx)] = mid
        return self

    # ---------------------------------------------------------- creatures and things
    def sprite(self, sp, x, y, frame=0, form=0, flip=False, shadow=True, tint=None):
        """A creature from its world sheet at its own size, the middle of its feet at (x, y)."""
        a, foot, z = frame_img(sp, frame, form)
        if flip: a = a[:, ::-1]
        ox = int(round(x - z / 2)); oy = int(round(y - foot))
        if shadow:
            m = a[..., 3] > 0; xs = np.nonzero(m.any(0))[0]
            if len(xs): w = (xs.max() - xs.min() + 1); self.shadow(ox + (xs.min() + xs.max()) / 2.0, y + 0.5, max(4, w * 0.42), max(1.5, w * 0.09))
        self.paste(a, ox, oy, tint)
        return (ox, oy, z)

    def paste(self, a, ox, oy, tint=None):
        h, w = a.shape[:2]
        for yy in range(h):
            Y = oy + yy
            if not (0 <= Y < self.h): continue
            row = a[yy]; xs = np.nonzero(row[:, 3] > 0)[0]
            for xx in xs:
                X = ox + xx
                if 0 <= X < self.w:
                    c = row[xx, :3].astype(float)
                    if tint is not None: c = c * np.array(tint)
                    al = row[xx, 3] / 255.0
                    self.rgb[Y, X] = self.rgb[Y, X] * (1 - al) + c * al

    def shadow(self, cx, cy, rx, ry, k=0.36):
        m = ell_mask(self.w, self.h, cx, cy, rx, ry)
        self.rgb[m] = self.rgb[m] * (1 - k) + H('1a1424') * k

    def outline_mask(self, m, col):
        self.rgb[edge_of(m) & ~m] = col

    # ---------------------------------------------------------- light
    def tint(self, mul, m=None):
        mul = np.array(mul, float)
        if m is None: self.rgb *= mul
        else: self.rgb[m] *= mul
        np.clip(self.rgb, 0, 255, out=self.rgb)

    def pool(self, cx, cy, r, col, k=0.22, rings=2, ry=None):
        k = k * 0.6; r = r * 0.8                                         # pools are felt more than seen: never a bullseye
        """A pool of light in a few stepped rings (each ring a flat step, never a smooth fade): the colour of the light laid over."""
        ry = ry or r; col = np.array(col, float)
        for i in range(rings, 0, -1):
            m = ell_mask(self.w, self.h, cx, cy, r * i / rings, ry * i / rings)
            kk = k * (rings - i + 1) / rings
            self.rgb[m] = self.rgb[m] * (1 - kk) + np.maximum(self.rgb[m], col) * kk
        return self

    def dim(self, k=0.55, col='1a1424'):
        """Night or a dark room: everything darker and cooler."""
        self.rgb = self.rgb * (1 - k) + H(col) * k
        return self

    def vignette(self, k=0.22):
        """The corners fall away in two clean steps, so the eye stays in the middle."""
        cx, cy = self.w / 2, self.h / 2
        d = ((self.xx - cx) / (self.w * 0.62)) ** 2 + ((self.yy - cy) / (self.h * 0.62)) ** 2
        for t, kk in ((1.0, k * 0.5), (1.35, k)):
            m = d > t; self.rgb[m] = self.rgb[m] * (1 - kk) + H('1a1424') * kk
        return self

    # ---------------------------------------------------------- the end
    def finish(self, ramps=None):
        a = np.zeros((self.h, self.w, 4), np.uint8); a[..., :3] = np.clip(np.round(self.rgb), 0, 255).astype(np.uint8); a[..., 3] = 255
        q = arr(PAL.quantize(img(a), ramps=ramps)); q[..., 3] = 255
        return q


# ---------------------------------------------------------------- shapes that many pictures share
_GLOVES = {}
def glove(sc, x, y, pose='point', flip=False, up=False):
    """The hero's glove (art92_cardsframe_gloves.py), its wrist at (x, y): point and fist reach in from the left (flip: from the right),
    palm opens upward from the bottom edge. `up` turns a point or fist to reach up and in from a bottom corner (drawn so, never rotated)."""
    from art92_cardsframe_gloves import glove as g_
    key = (pose, up)
    if key not in _GLOVES:
        a, wr = g_(pose)
        if up and pose != 'palm':                                      # reaching up from the corner: the drawing read diagonally (a transpose
            a = np.transpose(a, (1, 0, 2))[::-1]; wr = (wr[1], a.shape[0] - 1 - wr[0])   # and flip of whole pixels, never a rotation)
        _GLOVES[key] = (a, wr)
    a, wr = _GLOVES[key]
    if flip: a = a[:, ::-1]; wr = (a.shape[1] - 1 - wr[0], wr[1])
    sc.paste(a, int(x - wr[0]), int(y - wr[1]))
    m = np.zeros((sc.h, sc.w), bool); ys, xs = np.nonzero(a[..., 3] > 0)
    for yy, xx in zip(ys, xs):
        if 0 <= y - wr[1] + yy < sc.h and 0 <= x - wr[0] + xx < sc.w: m[int(y - wr[1] + yy), int(x - wr[0] + xx)] = True
    return m

def card_shape(sc, x, y, w=14, h=20, face='back', glow=None, col_back='4f2d75'):
    """A card standing up (x, y its top-left): its back (the shop's violet with a gold rule), its face (paper and a picture), or blank;
    with a glowing outline when it is taking something in or giving it out."""
    m = np.zeros((sc.h, sc.w), bool); m[max(0, y):y + h, max(0, x):x + w] = True
    if glow is not None:
        g = R(glow, -1) if isinstance(glow, str) else glow
        for k, kk in ((3, 0.25), (2, 0.45), (1, 0.75)):
            gm = grow(m, k) & ~m; sc.rgb[gm] = sc.rgb[gm] * (1 - kk) + g * kk
    if face == 'back':
        sc.rgb[m] = H(col_back); inner = shrink(m, 2); sc.rgb[inner & ~shrink(inner, 1)] = R('brass', 3)
        sc.px(x + w // 2, y + h // 2, R('brass', 4)); sc.px(x + w // 2 - 1, y + h // 2, R('brass', 2))
    elif face == 'blank':
        sc.rgb[m] = R('ui_paper', 3); sc.rgb[m & ~shrink(m, 1)] = R('ui_paper', 1)
    else:                                                               # a face: paper, a picture window, a band of text
        sc.rgb[m] = R('ui_paper', 3); pic = np.zeros_like(m); pic[y + 3:y + 3 + int(h * 0.45), x + 2:x + w - 2] = True
        sc.rgb[pic] = H(face) if isinstance(face, str) else face
        sc.rect(x + 3, y + int(h * 0.62), x + w - 3, y + int(h * 0.62) + 1, R('ui_paper', 1)); sc.rect(x + 3, y + int(h * 0.75), x + w - 5, y + int(h * 0.75) + 1, R('ui_paper', 1))
    sc.rgb[edge_of(m)] = R('ink', 1)
    return m

def motes(sc, pts, col, big=False):
    """Little squares of light (essence, sparks, pollen): a bright core, sometimes a cross."""
    c = R(col, -1) if isinstance(col, str) else col; c2 = R(col, -2) if isinstance(col, str) else col * 0.8
    for i, (x, y) in enumerate(pts):
        sc.px(x, y, c)
        if big or i % 3 == 0:
            sc.px(x + 1, y, c2); sc.px(x - 1, y, c2); sc.px(x, y + 1, c2); sc.px(x, y - 1, c2)

def scatter_pts(x0, y0, x1, y1, n, seed=1):
    rng = np.random.default_rng(seed); return [(int(rng.integers(x0, x1)), int(rng.integers(y0, y1))) for _ in range(n)]

def bolt(sc, pts, core='fff6d8', edge='ffd04a', w=1):
    """A lightning or spark path: a 1 px white-hot core with a coloured edge either side."""
    for (a, b) in zip(pts, pts[1:]):
        for (x, y) in line_pts(int(a[0]), int(a[1]), int(b[0]), int(b[1])):
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): sc.px(x + dx, y + dy, H(edge))
    for (a, b) in zip(pts, pts[1:]):
        for (x, y) in line_pts(int(a[0]), int(a[1]), int(b[0]), int(b[1])):
            sc.px(x, y, H(core))
            if w > 1: sc.px(x + 1, y, H(core))

def zigzag(x0, y0, x1, y1, n=6, amp=4, seed=1):
    rng = np.random.default_rng(seed); pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n; pts.append((x0 + (x1 - x0) * t + rng.integers(-amp, amp + 1), y0 + (y1 - y0) * t + rng.integers(-amp, amp + 1)))
    pts.append((x1, y1)); return pts

def flame(sc, cx, by, w, h, ramp='fire', lean=0.0):
    """A flame: tongues in three tones (the fire ramp), hottest at its heart, its base at (cx, by)."""
    outer = poly_mask(sc.w, sc.h, [(cx - w / 2, by), (cx - w * 0.35 + lean * 0.3, by - h * 0.45), (cx - w * 0.12 + lean * 0.7, by - h * 0.75), (cx + lean, by - h), (cx + w * 0.18 + lean * 0.6, by - h * 0.6), (cx + w * 0.3 + lean * 0.8, by - h * 0.82), (cx + w * 0.42 + lean * 0.3, by - h * 0.4), (cx + w / 2, by)])
    sc.rgb[outer] = R(ramp, 2)
    mid = poly_mask(sc.w, sc.h, [(cx - w * 0.32, by), (cx - w * 0.12 + lean * 0.5, by - h * 0.55), (cx + lean * 0.8, by - h * 0.78), (cx + w * 0.22 + lean * 0.4, by - h * 0.4), (cx + w * 0.32, by)]); sc.rgb[mid] = R(ramp, 3)
    core = poly_mask(sc.w, sc.h, [(cx - w * 0.16, by), (cx + lean * 0.5, by - h * 0.45), (cx + w * 0.16, by)]); sc.rgb[core] = R(ramp, -2 if ramp == 'fire' else -1)
    return outer

def puff(sc, cx, cy, r, cols, seed=1):
    """A cloud of smoke, dust or haze: overlapping round lobes, lit on top, two tones."""
    rng = np.random.default_rng(seed); lit, shade = cols; m = np.zeros((sc.h, sc.w), bool)
    for k in range(5):
        ox = (k - 2) * r * 0.55 + rng.integers(-2, 3); oy = -abs(k - 2) * r * 0.18 + rng.integers(-1, 2)
        m |= ell_mask(sc.w, sc.h, cx + ox, cy + oy, r * (0.55 + 0.1 * (2 - abs(k - 2))), r * 0.5)
    sc.rgb[m] = H(lit) if isinstance(lit, str) else lit
    low = m & (sc.yy > cy + r * 0.1); sc.rgb[low] = H(shade) if isinstance(shade, str) else shade
    return m

def ring(sc, cx, cy, rx, ry, col, w=1):
    for t in np.linspace(0, 2 * math.pi, int(8 * (rx + ry)) + 8):
        for k in range(w): sc.px(round(cx + math.cos(t) * (rx - k)), round(cy + math.sin(t) * (ry - k * ry / max(rx, 1))), col)

def dome(sc, cx, cy, rx, ry, rim='d0deff', fill='a8c0ff', k=0.18):
    """A ward: a clear dome of pale light (light_cool) over something, its rim the brightest line, the inside barely tinted."""
    m = ell_mask(sc.w, sc.h, cx, cy, rx, ry) & (sc.yy <= cy)
    sc.rgb[m] = sc.rgb[m] * (1 - k) + H(fill) * k
    top = m & ~shrink(m, 1); sc.rgb[top] = H(rim)
    for t in range(6): sc.px(cx - rx * 0.55 + t, cy - ry * 0.75 - t * 0.5, H('ffffff') if t < 3 else H(rim))
    return m

def aura(sc, m, cols, n=2):
    """An aura round a shape (a creature's mask): rings of light just outside it, brightest close."""
    cur = m.copy()
    for i, c in enumerate(cols[:n]):
        ring_m = grow(cur, 1, diag=True) & ~cur; sc.rgb[ring_m] = H(c) if isinstance(c, str) else c; cur = cur | ring_m
    return cur

def sprite_mask(sc, sp, x, y, frame=0, form=0, flip=False):
    a, foot, z = frame_img(sp, frame, form)
    if flip: a = a[:, ::-1]
    ox = int(round(x - z / 2)); oy = int(round(y - foot)); m = np.zeros((sc.h, sc.w), bool)
    ys, xs = np.nonzero(a[..., 3] > 0)
    for yy, xx in zip(ys, xs):
        if 0 <= oy + yy < sc.h and 0 <= ox + xx < sc.w: m[oy + yy, ox + xx] = True
    return m
