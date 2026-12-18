# 0.92.0 (cards4): the High Reaches' and the underground's scenery for region 4's card pictures (CARD_ART_BRIEFS.md section D):
# one shared vocabulary so a zone looks the same on every card: Frostreach's snow, pines, aurora and ice; Emberfall's ash, smoke,
# obsidian and lava light; Glimmer Highlands' crystal light, cliffs and star fields; the ruins' candle-lit halls and vaults; the deep
# dungeons. Built back to front as flat, clean layers on the tall card canvas (art92_cards4_kit.PC). A "look" is the palette set of one
# place at one hour (which ramp step the sky, the far land, the ground take); far things take paler, cooler steps (aerial
# perspective), never blends. Lights in a scene use the world's colour for their kind (Lighting.KINDS: torch, candle, lava, crystal).
import math
import numpy as np
from PIL import Image
from art92_cards4_kit import *            # noqa: F401,F403


# --------------------------------------------------------------------------- the picture under construction
class Scene:
    """An opaque RGBA picture the size of the tall card, painted back to front. `t` is its look."""
    def __init__(self, t):
        self.t = t; self.a = np.zeros((H, W, 4), np.uint8); self.a[..., 3] = 255
    def img(self): return Image.fromarray(self.a, 'RGBA')
    def set(self, img): self.a = np.array(img.convert('RGBA'))
    def fill(self, mask, col):
        self.a[mask, :3] = col; self.a[mask, 3] = 255
    def over(self, img, x=0, y=0):
        im = self.img(); im.alpha_composite(img, (int(x), int(y))); self.a = np.array(im)
    def band(self, y0, y1, col):
        a0 = max(0, int(round(y0 + OY))); a1 = min(H, int(round(y1 + OY)))
        if a1 > a0: self.a[a0:a1, :, :3] = col
    def steps(self, mask, k): self.set(steps(self.img(), mask, k))
    def px(self, x, y, col):
        x = int(x); y = int(y) + OY
        if 0 <= x < W and 0 <= y < H: self.a[y, x, :3] = col; self.a[y, x, 3] = 255
    def line(self, pts, col):
        q = curve_pts([(x, y + OY) for x, y in pts]) if len(pts) > 2 else line_pts(pts[0][0], pts[0][1] + OY, pts[-1][0], pts[-1][1] + OY)
        for x, y in q:
            if 0 <= x < W and 0 <= y < H: self.a[y, x, :3] = col
        return q


def blank():
    return np.zeros((H, W), bool)


def E(cx, cy, rx, ry):
    return ellipse_mask(W, H, cx, cy + OY, max(0.3, rx), max(0.3, ry))


def POLY(pts):
    return poly_mask(W, H, [(x, y + OY) for x, y in pts])


def RECT(x0, y0, x1, y1):
    return rect_mask(W, H, int(round(x0)), int(round(y0 + OY)), int(round(x1)), int(round(y1 + OY)))


def ridge_mask(y_at, x0=-2, x1=136, bottom=210):
    """Everything under a skyline given as a function x -> y (master coordinates)."""
    m = blank()
    for x in range(max(0, int(x0)), min(W, int(x1))):
        y = y_at(x + 0.5); m[max(0, int(round(y + OY))):min(H, int(bottom + OY)), x] = True
    return m


def roll(base, amp, freq, phase=0.0, amp2=0.0, freq2=0.0):
    return lambda x: base - amp * (0.5 + 0.5 * math.sin(x * freq + phase)) - amp2 * (0.5 + 0.5 * math.sin(x * freq2 + phase * 1.7))


def sky(s, horizon, bands, top=-22, wave=1.4, seed=0):
    """The sky from the top of the tall card down to the horizon in bands [(rgb, share)] top to bottom; the edges between bands drift in
    long gentle waves like layers of haze (never a ruler-straight stripe)."""
    y = top; span = horizon - top
    s.band(top, horizon + 1, bands[0][0])
    for i, (col, share) in enumerate(bands[:-1]):
        y += span * share; ph = seed + i * 1.9
        m = ridge_mask(lambda x, y=y, ph=ph: y - wave * math.sin(x * 0.045 + ph) - wave * 0.6 * math.sin(x * 0.11 + ph * 2.3), bottom=horizon + 1)
        s.fill(m, bands[i + 1][0])


def disc(s, x, y, r, col, halo=None, halo2=None):
    """A sun or moon: a clean disc with one or two halo rings a step off the sky."""
    if halo2: s.fill(E(x, y, r + 5, r + 5), halo2)
    if halo: s.fill(E(x, y, r + 2.5, r + 2.5), halo)
    s.fill(E(x, y, r, r), col)


def stars(s, n, region, cols, seed=5, min_d=7, avoid=None, plus=0.15):
    """Stars: single pixels and a few small pluses, spread evenly (never noise)."""
    x0, y0, x1, y1 = region; pts = scatter_pts(x0, y0, x1, y1, n, min_d, seed, avoid)
    for i, (x, y) in enumerate(pts):
        col = cols[i % len(cols)]
        if i < n * plus:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): s.px(x + dx, y + dy, col if (dx or dy) == 0 else cols[-1])
        else: s.px(x, y, col)


def cloud_bank(s, x, y, w, h, col, lit=None, seed=0, flat=True):
    """A soft bank of cloud or smoke: round lobes on a flat (or ragged) base in one colour, its top lobes a step lighter where lit."""
    rng = np.random.RandomState(seed); n = max(3, int(w / 8)); m = blank(); top = blank()
    for i in range(n):
        t = (i + 0.5) / n; lx = x - w / 2 + t * w; r = h * (0.45 + 0.4 * math.sin(t * math.pi)) * (0.8 + 0.35 * rng.rand())
        ly = y - r * 0.6; m |= E(lx, ly, r * 1.2, r)
        if lit is not None: top |= E(lx - r * 0.25, ly - r * 0.3, r * 0.9, r * 0.65)
    if flat: m &= ~RECT(x - w, y + 0.5, x + w, y + 200)
    s.fill(m, col)
    if lit is not None: s.fill(m & top & ~E(x + w * 0.1, y + h * 0.15, w * 0.6, h * 0.55), lit)
    return m


def mountains(s, peaks, base, col, shade=None, cap=None, cap_shade=None, cap_drop=0.32, seed=1):
    """A range of peaks [(x, y, half_width)] standing on `base`: a flat body, its right faces a step darker (light from the top left),
    snow caps on the tops (a ragged line a third of the way down)."""
    m = blank(); faces = blank(); caps = blank(); rng = np.random.RandomState(seed)
    for (x, y, hw) in peaks:
        pk = POLY([(x - hw, base + 1), (x, y), (x + hw, base + 1)]); m |= pk
        faces |= pk & POLY([(x, y), (x + hw, base + 1), (x + hw * 0.15, base + 1)])
        if cap is not None:
            hgt = base - y; cy = y + hgt * cap_drop; ph = rng.rand() * 6
            line = lambda xx, cy=cy, ph=ph: cy + 1.8 * math.sin(xx * 0.9 + ph) + 1.2 * math.sin(xx * 0.37 + ph * 2)
            caps |= pk & ~ridge_mask(line)
    s.fill(m, col)
    if shade is not None: s.fill(faces, shade)
    if cap is not None:
        s.fill(caps, cap)
        if cap_shade is not None: s.fill(caps & faces, cap_shade)
    return m


def pine(s, x, y, h, w, col, dark=None, snow=None, snow_shade=None, tiers=4, lean=0.0):
    """A snow pine: a short trunk and tiers of drooping boughs, snow lying on each tier's top (lit side lighter). All flat colours, so a
    row of them reads as a calm far band. Returns its mask."""
    m = blank(); sn = blank(); sh = blank()
    trunk = RECT(x - max(1, w * 0.06), y - h * 0.15, x + max(1, w * 0.06) + 1, y + 1); m |= trunk
    for i in range(tiers):
        t0 = i / float(tiers); ty = y - h * (0.12 + 0.88 * t0); tw = w * (1.0 - 0.78 * t0) / 2.0; th = h * 0.88 / tiers * 1.45
        top = (x + lean * (i + 1), ty - th); tier = POLY([(x - tw, ty), (top[0], top[1]), (x + tw, ty), (x + tw * 0.5, ty - th * 0.12), (x, ty + th * 0.08), (x - tw * 0.5, ty - th * 0.12)])
        m |= tier
        if snow is not None:
            sn |= tier & POLY([(x - tw * 0.85, ty - th * 0.32), (top[0], top[1] - 1), (x + tw * 0.85, ty - th * 0.32), (x + tw * 0.3, ty - th * 0.45), (x - tw * 0.3, ty - th * 0.42)])
        sh |= tier & RECT(x + tw * 0.1, ty - th, x + tw + 1, ty + 1)
    s.fill(m, col)
    if dark is not None: s.fill(sh, dark)
    if snow is not None:
        s.fill(sn, snow)
        if snow_shade is not None: s.fill(sn & sh, snow_shade)
    return m


def pine_row(s, y_at, h, w, cols, step=None, seed=3, x0=-6, x1=140, snow=None, dark=None, snow_shade=None, hvar=0.35):
    """A row of pines along a skyline (a far forest): heights varied, evenly spaced."""
    rng = np.random.RandomState(seed); x = x0 + rng.rand() * w * 0.5; m = blank()
    while x < x1:
        hh = h * (1 - hvar / 2 + hvar * rng.rand()); ww = w * (0.85 + 0.3 * rng.rand())
        m |= pine(s, x, y_at(x), hh, ww, cols, dark=dark, snow=snow, snow_shade=snow_shade, tiers=3 if hh < 14 else 4)
        x += (step or w * 0.75) * (0.8 + 0.4 * rng.rand())
    return m


def aurora(s, x0, x1, y_top, y_bot, ramp, steps_=(1, 2, 3), seed=2, waves=2.0, limit=None):
    """Aurora curtains: tall bands hanging from a wavy lower edge, brightest at the hem, fading upward in clean steps of one glow ramp.
    Drawn only over the sky (`limit`: a mask the curtains may cover)."""
    cols = [C(ramp, st) for st in steps_]; rng = np.random.RandomState(seed); ph = rng.rand() * 6
    hem = lambda x: y_bot - 6 * math.sin(x * 0.05 * waves + ph) - 3 * math.sin(x * 0.13 + ph * 2)
    for k, col in enumerate(cols):                                               # dim tall veil first, the bright hem last
        frac = 1.0 - k / float(len(cols))
        m = blank()
        for x in range(max(0, int(x0)), min(W, int(x1))):
            yb = hem(x + 0.5); h = (yb - y_top) * frac * (0.75 + 0.25 * math.sin(x * 0.21 + ph * 3 + k))
            m[max(0, int(round(yb - h + OY))):max(0, int(round(yb + OY))), x] = True
        if limit is not None: m &= limit
        s.fill(m, col)


def snowfield(s, horizon, cols, waves=((0.04, 2.0), (0.11, 1.0)), seed=1, bands=None):
    """Snow ground from the horizon down: bands of drifts (far pale, near a step down), the edges between them soft long waves; the lit
    crests of drifts a step up. cols: far -> near colours."""
    n = len(cols); s.band(horizon, 210, cols[0])
    bands = bands or [horizon + (i + 1) * (110 - horizon) / float(n + 1) for i in range(n - 1)]
    for i, yb in enumerate(bands):
        ph = seed + i * 2.3
        f = lambda x, yb=yb, ph=ph: yb + waves[0][1] * 2 * math.sin(x * waves[0][0] + ph) + waves[1][1] * math.sin(x * waves[1][0] + ph * 1.7)
        s.fill(ridge_mask(f), cols[i + 1])


def drift(s, x, y, w, h, col, lit=None, shade=None):
    """One snow drift: a long low mound with a lit crest and a shaded foot."""
    m = E(x, y, w / 2.0, h) & RECT(x - w, y - h - 1, x + w, y + 0.5)
    s.fill(m, col)
    if lit is not None: s.fill(m & E(x - w * 0.12, y - h * 0.35, w * 0.4, h * 0.55), lit)
    if shade is not None: s.fill(m & ~E(x - w * 0.08, y + h * 0.35, w * 0.5, h * 1.05), shade)
    return m


def flakes(img, region, n, cols, seed=19, min_d=8, big=0.2, avoid=None):
    """Falling snow in planes: most flakes 1 px, a few near ones 2 x 2 (never noise on a body: `avoid`)."""
    x0, y0, x1, y1 = region; pts = scatter_pts(x0, y0, x1, y1, n, min_d, seed, avoid)
    nb = int(len(pts) * big)
    img = motes(img, pts[:nb], [cols[-1]], 'big')
    return motes(img, pts[nb:], cols, 'dot')


def ice_sheet(s, y0, y1, cols, cracks=None, seed=4):
    """A frozen lake: flat bands of ice (far light, near darker) with a few long level glints."""
    s.band(y0, y1, cols[0])
    n = len(cols)
    for i in range(1, n):
        yy = y0 + (y1 - y0) * i / float(n); s.fill(ridge_mask(lambda x, yy=yy: yy + 1.2 * math.sin(x * 0.07 + i), bottom=y1) & RECT(0, y0, 134, y1), cols[i])


def glints(s, pts, col, lens=(3, 6)):
    """Short level glints on water or ice."""
    for i, (x, y) in enumerate(pts):
        L = lens[i % len(lens)]
        for d in range(L): s.px(x + d, y, col)


def rock(s, pts, col, lit=None, shade=None, light_side=-1):
    """A hard rock or ledge as one flat face with a lit top band and a shaded side (crisp planes)."""
    m = POLY(pts); s.fill(m, col)
    if lit is not None: s.fill(m & ~grow_down(m, 3), lit)
    if shade is not None:
        xs = [p[0] for p in pts]; xm = (min(xs) + max(xs)) / 2.0
        s.fill(m & (RECT(xm + (max(xs) - xm) * 0.35, -30, 140, 210) if light_side < 0 else RECT(-10, -30, xm - (xm - min(xs)) * 0.35, 210)), shade)
    return m


def grow_down(m, k):
    """The mask moved k pixels down (what is still inside after a shift: the top k rows of a shape are where it differs)."""
    out = np.zeros_like(m); out[k:] = m[:-k]; return m & out


def mist(s, y_at, h, k=1, x0=0, x1=134):
    """A band of mist: the scene under it k steps lighter, its top edge a soft wave."""
    m = ridge_mask(y_at, x0, x1) & ~ridge_mask(lambda x: y_at(x) + h)
    s.steps(m, k)


def shaft(s, x_top, w_top, x_bot, w_bot, y0=-22, y1=104, k=1):
    """A shaft of light: a slanted band, everything under it k steps lighter."""
    m = POLY([(x_top - w_top / 2, y0), (x_top + w_top / 2, y0), (x_bot + w_bot / 2, y1), (x_bot - w_bot / 2, y1)])
    s.steps(m, k); return m


def flame_mask(cx, by, h, w, lean=0.0):
    """A teardrop flame standing on (cx, by), h tall, w wide, its tip leaning by `lean`."""
    return POLY([(cx - w / 2.0, by - h * 0.25), (cx - w * 0.42, by - h * 0.55), (cx + lean * 0.5 - w * 0.12, by - h * 0.82), (cx + lean, by - h),
                 (cx + lean * 0.5 + w * 0.2, by - h * 0.72), (cx + w * 0.45, by - h * 0.45), (cx + w / 2.0, by - h * 0.25)]) | E(cx, by - h * 0.22, w / 2.0, h * 0.24)


def flame(s, cx, by, h, w, lean=0.0, ramp='fire', outer=2, inner=4, core=5):
    """A flame painted flat: an outer tongue, a brighter heart, a near-white core (it gives off light: drawn bright in its own colours)."""
    s.fill(flame_mask(cx, by, h, w, lean), C(ramp, outer))
    s.fill(flame_mask(cx + lean * 0.1, by, h * 0.66, w * 0.62, lean * 0.6), C(ramp, inner))
    if core is not None: s.fill(flame_mask(cx + lean * 0.05, by, h * 0.36, w * 0.32, lean * 0.3), C(ramp, core))


def light_pool(s, cx, cy, rx, ry, k=2, rings=3):
    """Light thrown on the scene round a source: concentric rings, each a step lighter along every pixel's own ramp (the middle k steps)."""
    for i in range(rings):
        f = 1.0 - i / float(rings)
        s.steps(E(cx, cy, rx * f, ry * f), 1 if i < rings - 1 else max(1, k - rings + 2))


def tint_pool(s, cx, cy, rx, ry, ramp, shift=0, rings=2, region=None):
    """Light of a colour thrown on the scene: inside the ellipse every pixel moves to the same step of `ramp` (a lava or crystal glow)."""
    for i in range(rings):
        f = 1.0 - i / float(rings); m = E(cx, cy, rx * f, ry * f)
        if region is not None: m &= region
        s.set(to_ramp(s.img(), m, ramp, shift + i))


def vignette(s, k=1, rx=86, ry=96, cx=67, cy=52):
    """The corners of the picture a step darker (a dark place: the light falls off toward the frame)."""
    s.steps(~E(cx, cy, rx, ry), -k)


# --------------------------------------------------------------------------- finishing a picture
def eye(d, x, y, col, w=3, h=4, glint=None, lid=None, round_=True):
    """A dark eye (w x h, corners cut when round_), its glint top left, an optional lid line over it (on a detail canvas)."""
    for dy in range(h):
        for dx in range(w):
            if round_ and (dx in (0, w - 1)) and (dy in (0, h - 1)) and w > 2 and h > 2: continue
            d.dot(x + dx, y + dy, col)
    if glint is not None: d.dot(x + (1 if w > 2 else 0), y + 1, glint)
    if lid is not None:
        for dx in range(w): d.dot(x + dx, y - 1, lid)


def lifted(s, t):
    """Pale's brighter, softer version of a finished background: every pixel a step lighter along its own ramp."""
    if t.get('pale'): s.steps(np.ones((H, W), bool), 1)


def finish(s, t, kind, seed=11, avoid=None, air_box=(0, -22, 134, 202), air_n=None):
    """The element's air on an Epic (and gold motes on a Gilded) picture, then the palette guard."""
    img = s.img()
    if kind in ('ember', 'frost', 'storm', 'bloom', 'gilded'):
        img = element_air(img, kind, seed=seed, box=air_box, avoid=avoid, n=air_n)
    return snap(img)


def calm_bottom(s, y0=108, k=1, wave=2.0, bands=2):
    """Below the master picture (the Mythic's text panel), the ground a step darker in long waves: calm for the words that sit on it."""
    for i in range(bands):
        yy = y0 + i * 36; m = ridge_mask(lambda x, yy=yy: yy + wave * math.sin(x * 0.05 + i))
        s.steps(m, -k)


def mounds(s, specs, col, lit=None, shade=None, seed=1):
    """Snow drifts (or ash heaps, dunes): soft mounds [(x, y_base, half_width, height)], back to front, each one flat colour with a lit
    crest on its upper left and a shaded slope on its right (light from the top left), so the ground has form without any noise."""
    for i, (x, yb, hw, h) in enumerate(specs):
        m = E(x, yb, hw, h) & RECT(x - hw - 1, yb - h - 1, x + hw + 1, yb + 0.5)
        s.fill(m, col)
        if shade is not None: s.fill(m & ~E(x - hw * 0.10, yb + h * 0.15, hw * 0.97, h * 1.04) & RECT(x, yb - h - 1, x + hw + 1, yb + 1), shade)
        if lit is not None: s.fill(m & E(x - hw * 0.22, yb - h * 0.55, hw * 0.55, h * 0.42), lit)


def stalks(s, specs, col, col2=None):
    """Dry stalks poking out of snow or ash (thin lines: their own dark line, never outlined): [(x, y, h, lean)]."""
    for i, (x, y, h, lean) in enumerate(specs):
        s.line([(x, y), (x + lean * h * 0.5, y - h * 0.55), (x + lean * h, y - h)], col if (i % 2 or col2 is None) else col2)


def lower_ground(s, col, lit=None, shade=None, y0=112, seed=3):
    """The Mythic's lower card (under the master picture, where the text plates sit): the ground goes on in a few large, low mounds one
    step apart, so it is not an empty band but stays calm."""
    rng = np.random.RandomState(seed); specs = []
    for i in range(4):
        y = y0 + 18 + i * 24; x = rng.rand() * 134
        specs += [(x, y, 40 + rng.rand() * 30, 7 + rng.rand() * 4), ((x + 70) % 150 - 8, y + 10, 34 + rng.rand() * 26, 6 + rng.rand() * 3)]
    mounds(s, specs, col, lit=lit, shade=shade)


def big_pine(s, x, y_low, y_top, w, col, dark=None, snow=None, snow_shade=None, tiers=5, w_top=0.3):
    """A near pine cut by the frame: tiers of drooping boughs from y_low (the lowest, widest) up to y_top, snow on each tier's upper face;
    the trunk under the lowest tier is drawn by the caller."""
    m = blank(); sn = blank(); sh = blank()
    for i in range(tiers):
        t0 = i / float(max(1, tiers - 1)); ty = y_low + (y_top - y_low) * t0; tw = w * (1.0 - (1 - w_top) * t0) / 2.0; th = (y_low - y_top) / tiers * 1.6
        top = (x, ty - th)
        tier = POLY([(x - tw, ty), (x - tw * 0.55, ty - th * 0.35), top, (x + tw * 0.55, ty - th * 0.35), (x + tw, ty), (x + tw * 0.6, ty - th * 0.1),
                     (x + tw * 0.25, ty + th * 0.06), (x, ty - th * 0.05), (x - tw * 0.3, ty + th * 0.06), (x - tw * 0.6, ty - th * 0.1)])
        m |= tier
        if snow is not None:
            sn |= tier & POLY([(x - tw * 0.92, ty - th * 0.12), (x - tw * 0.5, ty - th * 0.48), top, (x + tw * 0.5, ty - th * 0.48), (x + tw * 0.92, ty - th * 0.12),
                               (x + tw * 0.5, ty - th * 0.3), (x, ty - th * 0.42), (x - tw * 0.5, ty - th * 0.3)])
        sh |= tier & RECT(x + tw * 0.15, ty - th - 1, x + tw + 1, ty + 2)
    s.fill(m, col)
    if dark is not None: s.fill(sh, dark)
    if snow is not None:
        s.fill(sn, snow)
        if snow_shade is not None: s.fill(sn & sh, snow_shade)
    return m
