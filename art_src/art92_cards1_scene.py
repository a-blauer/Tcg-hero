# 0.92.0 (cards1): the Greenlands' scenery for region 1's card pictures (CARD_ART_BRIEFS.md section D): one shared vocabulary so the
# same zone looks the same on every card, built back to front as flat, clean layers on the tall card canvas (art92_cards1_kit.PC).
# Times of day (the briefs' light tags, re-lit per form by the rules in section C) are palette sets: which ramp step the sky, the
# far hills, the ground, the leaves and the creature's light take at that hour. Aerial perspective is done by picking paler, cooler
# steps for far things, never by blending.
import math
import numpy as np
from PIL import Image
from art92_cards1_kit import *            # noqa: F401,F403

# --------------------------------------------------------------------------- times of day
# sky: bands top -> horizon [(ramp, step, share)]; cloud: (ramp, first step); far/mid: (ramp, step) of the far and middle hills;
# grass: (ramp, first) of the near ground's 3 tones; leaf: foliage ramp and first step; key: the key light; dl: the creature's light
# raised or lowered; rim: the second light (direction and colour ramp); amb: how dark the shade side of a form is (ambient).
TIMES = {
    'day':      dict(sky=[('crystal_blue', 3, 0.42), ('crystal_blue', 4, 0.34), ('mithril', 5, 0.24)], cloud=('snow', 4), far=('water_teal', 6), far2=('leaf_teal', 3),
                     mid=('grass_meadow', 5), grass=('grass_meadow', 3), leaf=('leaf', 2), forest=('grass_forest', 3), key=(-0.55, -0.70, 0.46), dl=0.0,
                     rim=(0.9, -0.3, 'light_warm'), amb=0.24, sun=('light_warm', 2)),
    'gold':     dict(sky=[('mithril', 4, 0.34), ('mithril', 5, 0.24), ('fur_cream', 3, 0.22), ('light_warm', 2, 0.20)], cloud=('skin_1', 2), far=('grass_autumn', 6), far2=('skin_1', 3),
                     mid=('grass_autumn', 6), grass=('grass_meadow', 4), leaf=('leaf', 3), forest=('grass_forest', 4), key=(-0.85, -0.25, 0.46), dl=0.02,
                     rim=(1.0, -0.15, 'light_warm'), amb=0.26, sun=('petal_yellow', 4)),
    'dawn':     dict(sky=[('petal_blue', 4, 0.36), ('cloth_pink', 4, 0.30), ('leaf_blossom', 6, 0.18), ('fur_cream', 3, 0.16)], cloud=('cloth_pink', 3), far=('crystal_violet', 4), far2=('petal_violet', 4),
                     mid=('grass_meadow', 5), grass=('grass_meadow', 3), leaf=('leaf', 2), forest=('grass_forest', 3), key=(-0.85, -0.30, 0.42), dl=-0.02,
                     rim=(0.9, -0.3, 'light_warm'), amb=0.24, sun=('fur_cream', 4)),
    'dusk':     dict(sky=[('adamant', 2, 0.34), ('crystal_violet', 2, 0.28), ('leaf_blossom', 3, 0.20), ('cloth_pink', 3, 0.18)], cloud=('crystal_violet', 2), far=('adamant', 3), far2=('cloth_purple', 2),
                     mid=('grass_forest', 4), grass=('grass_forest', 2), leaf=('leaf_dark', 2), forest=('grass_forest', 2), key=(-0.9, -0.15, 0.40), dl=-0.10,
                     rim=(-0.9, -0.3, 'cloth_orange'), amb=0.18, sun=('cloth_orange', 4)),
    'night':    dict(sky=[('cloth_navy', 0, 0.36), ('cloth_navy', 1, 0.34), ('cloth_navy', 2, 0.30)], cloud=('cloth_navy', 2), far=('slate', 1), far2=('slate', 2),
                     mid=('moss_fungal', 1), grass=('grass_forest', 1), leaf=('leaf_dark', 1), forest=('grass_forest', 0), key=(-0.4, -0.75, 0.5), dl=-0.20,
                     rim=(0.85, -0.45, 'light_cool'), amb=0.16, sun=('light_cool', 2)),
    'storm':    dict(sky=[('slate', 2, 0.36), ('slate', 3, 0.34), ('slate', 4, 0.30)], cloud=('slate', 2), far=('slate', 4), far2=('cloth_gray', 3),
                     mid=('grass_forest', 5), grass=('grass_meadow', 2), leaf=('leaf_dark', 2), forest=('grass_forest', 2), key=(-0.5, -0.7, 0.5), dl=-0.08,
                     rim=(0.9, -0.3, 'light_warm'), amb=0.20, sun=('light_warm', 1)),
    'overcast': dict(sky=[('stone', 4, 0.45), ('stone', 5, 0.30), ('salt', 1, 0.25)], cloud=('stone', 3), far=('stone', 4), far2=('cloth_gray', 3),
                     mid=('grass_forest', 5), grass=('grass_forest', 3), leaf=('leaf_dark', 3), forest=('grass_forest', 3), key=(-0.3, -0.8, 0.5), dl=-0.04,
                     rim=(0.8, -0.5, 'light_warm'), amb=0.26, sun=('salt', 2)),
    'fog':      dict(sky=[('stone', 5, 0.5), ('salt', 1, 0.5)], cloud=('salt', 1), far=('stone', 5), far2=('stone', 4),
                     mid=('water_swamp', 6), grass=('grass_forest', 3), leaf=('leaf_dark', 3), forest=('grass_forest', 4), key=(-0.4, -0.75, 0.5), dl=-0.04,
                     rim=(0.85, -0.4, 'petal_white'), amb=0.26, sun=('salt', 2)),
}


def time_for(base, kind):
    """The hour a form's picture is lit at (section C): Pale a brighter, softer version of the scene; Dusk the same scene at dusk (or,
    for a night scene, its lights lower and cooler); the element forms the scene as briefed; Gilded golden hour."""
    if kind == 'gilded': return 'gold'
    if kind == 'dusk': return 'night' if base == 'night' else 'dusk'
    return base


def T(name, kind='base'):
    t = dict(TIMES[name]); t['name'] = name
    if kind == 'pale':                                                       # brighter and softer: one step up through the scene
        t['dl'] = t['dl'] + 0.08; t['amb'] = t['amb'] + 0.08; t['pale'] = True
    if kind == 'dusk' and name == 'night': t['dl'] = t['dl'] - 0.06; t['low'] = True
    t['kind'] = kind
    return t


def lift(t, ramp_step, k=1):
    """A (ramp, step) moved k steps lighter when the time is Pale's softer version."""
    r, s = ramp_step; n = len(PAL.ramp(r))
    return (r, max(0, min(n - 1, s + (k if t.get('pale') else 0))))


# --------------------------------------------------------------------------- the picture under construction
class Scene:
    """An opaque RGBA picture the size of the tall card, painted back to front."""
    def __init__(self, t):
        self.t = t; self.a = np.zeros((H, W, 4), np.uint8); self.a[..., 3] = 255
    def img(self): return Image.fromarray(self.a, 'RGBA')
    def set(self, img):
        self.a = np.array(img.convert('RGBA'))
    def fill(self, mask, col):
        self.a[mask, :3] = col; self.a[mask, 3] = 255
    def over(self, img, x=0, y=0):
        im = self.img(); im.alpha_composite(img, (int(x), int(y))); self.a = np.array(im)
    def band(self, y0, y1, col):
        """Rows y0..y1 (master coordinates) in one colour."""
        a0 = max(0, int(round(y0 + OY))); a1 = min(H, int(round(y1 + OY)))
        if a1 > a0: self.a[a0:a1, :, :3] = col


def sky(s, horizon, top=-22, wave=1.6, seed=0):
    """The sky from the top of the tall card down to the horizon, in the time's bands (each a share of the height); the edges between
    bands drift in long, gentle waves like layers of haze (never a ruler-straight stripe)."""
    t = s.t; y = top; span = horizon - top; cols = [C(*lift(t, (r, st))) for r, st, _ in t['sky']]
    s.band(top, horizon + 1, cols[0])
    for i, (r, st, share) in enumerate(t['sky'][:-1]):
        y += span * share; ph = seed + i * 1.9
        c = PC(); m = ridge_mask(c, lambda x, y=y, ph=ph: y - wave * math.sin(x * 0.045 + ph) - wave * 0.6 * math.sin(x * 0.11 + ph * 2.3), bottom=horizon + 1)
        s.fill(m, cols[i + 1])


def sun_disc(s, x, y, r, col=None, halo=None):
    """A sun or moon: a clean disc with a one-step halo ring."""
    if halo: s.fill(ellipse_mask(W, H, x, y + OY, r + 2.5, r + 2.5), halo)
    s.fill(ellipse_mask(W, H, x, y + OY, r, r), col or C(*s.t['sun']))


def clouds(s, specs, seed=3):
    """specs: [(x, y, w, h)] clean cumulus (flat bottoms), in the time's cloud ramp."""
    t = s.t; c = PC(key=t['key'], seed=seed); r, f = lift(t, t['cloud']); n = len(PAL.ramp(r))
    m = c.mat(r, 3, max(1, min(n - 3, f)))
    for i, (x, y, w, h) in enumerate(specs): blob_cloud(c, x, y, w, h, m, seed + i)
    s.over(render(c, 4))


def ridge_mask(c, y_at, x0=-2, x1=136, bottom=210):
    """The ground under a skyline given as a function x -> y (master coordinates)."""
    m = c.blank()
    for x in range(max(0, int(x0)), min(W, int(x1))):
        y = y_at(x + 0.5); m[max(0, int(round(y + OY))):min(H, int(bottom + OY)), x] = True
    return m


def hills(s, y_at, col, lit=None, seed=0):
    """A far range of hills in one flat colour (and an optional lit flank one step up, a crisp plane)."""
    c = PC(); m = ridge_mask(c, y_at); s.fill(m, col)
    if lit is not None:
        L = ridge_mask(c, lambda x: y_at(x) + 0.0) & ~ridge_mask(c, lambda x: y_at(x) + 2.0 + 1.5 * math.sin(x * 0.09 + seed))
        s.fill(L, lit)
    return m


def roll(base, amp, freq, phase=0.0, amp2=0.0, freq2=0.0):
    return lambda x: base - amp * (0.5 + 0.5 * math.sin(x * freq + phase)) - amp2 * (0.5 + 0.5 * math.sin(x * freq2 + phase * 1.7))


def treeline(s, y_at, mat_name, first, seed=1, lobe=5.0, dl=0.0, rim=False):
    """A far line of trees or a hedgerow: round leaf lobes along a skyline, lit as one band from the key (tops light)."""
    t = s.t; c = PC(key=t['key'], seed=seed); n = len(PAL.ramp(mat_name)); m = c.mat(mat_name, 3, max(1, min(n - 3, first)))
    rng = np.random.RandomState(seed); lobes = []; x = -4.0
    while x < 140:
        r = lobe * (0.75 + 0.5 * rng.rand()); lobes.append((x, y_at(x) - r * 0.4, r * 1.1, r)); x += r * (1.1 + 0.4 * rng.rand())
    cx = sum(l[0] for l in lobes) / len(lobes)
    L = [(lx, ly + OY, rx, ry) for lx, ly, rx, ry in lobes]
    foliage(c, L, m, (cx, y_at(cx) + OY), (90, lobe * 2.2), rim=0.18, big_k=0.35)
    under = ridge_mask(c, lambda x: y_at(x) + lobe * 0.3); c.paint(under & (c.m < 0), m, 0.25)
    c.l += dl
    s.over(render(c, 4))
    return c.m >= 0


def calm_bottom(s, y0=108, k=1, wave=2.0):
    """Below the master picture (the Mythic's text panel), the ground a step darker in long waves: calm for the words that sit on it."""
    for i in range(k):
        yy = y0 + i * 34; c = PC(); m = ridge_mask(c, lambda x, yy=yy: yy + wave * math.sin(x * 0.05 + i))
        s.set(steps(s.img(), m, -1))


def fore_blades(s, specs, ramp, first, seed=0, key=None):
    """Tall foreground blades close to the lens (in shade, darker, outlined): specs [(x_root, y_root, height, lean)]."""
    c = PC(key=key or s.t['key'], seed=seed); m = c.mat(ramp, 3, first)
    for x, y, h, lean in specs:
        tip = (x + lean * h, y - h); mid = (x + lean * h * 0.35, y - h * 0.55)
        bl = c.poly([(x - 1.6, y + 2), (mid[0] - 1.1, mid[1]), tip, (mid[0] + 0.9, mid[1]), (x + 1.6, y + 2)])
        c.form(bl, m, depth=0.5, sigma=1.2)
    s.over(single(c, 2)); return c.m >= 0


def ground(s, horizon, col_far, col_near, split=None):
    """The ground plane from the horizon down: a far band and the near ground (two flat colours, the split wavy)."""
    s.band(horizon, 210, col_near)
    if split is not None:
        c = PC(); m = ridge_mask(c, lambda x: horizon) & ~ridge_mask(c, split); s.fill(m, col_far)


def flowers(s, pts, petal, centre=None, size=1):
    """Small flowers (1 px or a 3 px plus) at the given master points."""
    for i, (x, y) in enumerate(pts):
        x = int(x); y = int(y) + OY
        cells = [(0, 0)] if size == 1 else [(0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)]
        for dx, dy in cells:
            if 0 <= x + dx < W and 0 <= y + dy < H: s.a[y + dy, x + dx, :3] = petal
        if centre is not None and size > 1 and 0 <= x < W and 0 <= y < H: s.a[y, x, :3] = centre


def grass_tufts(s, pts, ramp, first, h=4, lean=0.0, seed=0, n=3):
    """Tufts of blades standing on the ground at the given points, lit from the key (no outline: they are ground detail)."""
    c = PC(key=s.t['key'], seed=seed); m = c.mat(ramp, 2, first)
    for i, (x, y) in enumerate(pts): tuft(c, x, y, h * (0.8 + 0.4 * ((i * 37) % 10) / 10.0), m, lean=lean + 0.15 * math.sin(i * 1.7), n=n, spread=1.4)
    s.over(render(c, 1))


# --------------------------------------------------------------------------- landmarks and props of the Greenlands
def windmill(s, x, y, h, body=('stone_warm', 3), roof=('wood_dark', 2), sail=('wood_dark', 1), cloth=('cloth_white', 1), ang=20.0):
    """The Old Mill, small on the horizon: a tapering tower, a cap, four sails on a hub (all flat, far colours)."""
    c = PC(); w0, w1 = h * 0.42, h * 0.26
    tower = c.poly([(x - w0 / 2, y), (x - w1 / 2, y - h), (x + w1 / 2, y - h), (x + w0 / 2, y)])
    s.fill(tower, C(*body)); s.fill(tower & c.poly([(x, y), (x, y - h), (x + w1 / 2, y - h), (x + w0 / 2, y)]), PAL.darker(C(*body), 1))
    s.fill(c.poly([(x - w1 / 2 - 1, y - h), (x, y - h - h * 0.22), (x + w1 / 2 + 1, y - h)]), C(*roof))
    hx, hy = x, y - h - 1
    for k in range(4):
        a = math.radians(ang + 90 * k); ex, ey = hx + math.cos(a) * h * 0.95, hy + math.sin(a) * h * 0.95
        for px, py in line_pts(hx, hy + OY, ex, ey + OY):
            if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = C(*sail)
        nx, ny = -math.sin(a), math.cos(a)
        q = [(hx + math.cos(a) * h * 0.35, hy + math.sin(a) * h * 0.35), (ex, ey), (ex + nx * h * 0.16, ey + ny * h * 0.16), (hx + math.cos(a) * h * 0.35 + nx * h * 0.16, hy + math.sin(a) * h * 0.35 + ny * h * 0.16)]
        s.fill(c.poly(q), C(*cloth))
    s.fill(ellipse_mask(W, H, hx + 0.5, hy + OY + 0.5, 1.0, 1.0), C(*sail))


def drystone_wall(s, x0, x1, y_top, h, t, ramp='stone', first=2, seed=4, key=None, big=False):
    """A dry-stone wall: courses of rounded stones, lit from the key, each stone its own small form (big: fewer, larger stones)."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 3, first); rng = np.random.RandomState(seed)
    rows = max(2, int(h / (6.5 if big else 3.2))); rh = h / rows
    for r in range(rows):
        x = x0 - rng.rand() * 6; y = y_top + r * rh
        while x < x1:
            w = (9 + rng.rand() * 8) if big else (4 + rng.rand() * 5); st = c.rell(x + w / 2, y + rh / 2, w / 2, rh / 2 + 0.3, rng.rand() * 12 - 6)
            c.form(st & c.rect(x0, y_top - 2, x1, y_top + h), m, depth=0.7, amb=0.2, dl=-0.06 * r); x += w + 0.6
    img = single(c, 3); s.over(img); return c.m >= 0


def fence(s, posts, rail_y, t, ramp='wood', first=1, broken=None, key=None):
    """A rail fence: posts [(x, y_foot, h)], two rails between neighbours (rail_y offsets up from the feet)."""
    c = PC(key=key or t['key']); m = c.mat(ramp, 3, first)
    for i, (x, y, h) in enumerate(posts):
        c.form(c.rect(x - 1, y - h, x + 2, y), m, depth=0.5)
        if i + 1 < len(posts) and (broken is None or i not in broken):
            x2, y2, _ = posts[i + 1]
            for dy in rail_y: c.form(c.seg((x, y - dy), (x2, y2 - dy), 2.2), m, depth=0.4, dl=0.05)
    img = single(c, 3); s.over(img); return c.m >= 0


def tree(s, x, y, h, w, t, leaf=None, bark=('bark', 2), seed=5, key=None, trunk_w=None):
    """A round broadleaf tree (the Elder Oak far away, or a near one): a trunk and a canopy of leaf lobes, lit from the key."""
    key = key or t['key']; c = PC(key=key, seed=seed); lr, lf = leaf or t['leaf']; n = len(PAL.ramp(lr)); lm = c.mat(lr, 3, max(1, min(n - 3, lf)))
    bm = c.mat(bark[0], 2, bark[1]); tw = trunk_w or max(2, w * 0.14)
    c.form(c.poly([(x - tw / 2 - 1, y), (x - tw / 2, y - h * 0.5), (x + tw / 2, y - h * 0.5), (x + tw / 2 + 1, y)]), bm, depth=0.5)
    rng = np.random.RandomState(seed); cy = y - h * 0.62; lobes = []
    for i in range(9):
        a = i / 9.0 * math.tau; rr = 0.55 + 0.25 * rng.rand()
        lobes.append((x + math.cos(a) * w * 0.32, cy + math.sin(a) * h * 0.18, w * 0.26 * rr + 2, h * 0.2 * rr + 2))
    lobes.append((x, cy - h * 0.08, w * 0.3, h * 0.22))
    foliage(c, [(lx, ly + OY, rx, ry) for lx, ly, rx, ry in lobes], lm, (x, cy + OY), (w * 0.55, h * 0.4), rim=0.2, big_k=0.6)
    img = single(c, 3); s.over(img); return img


def dandelion_clock(s, x, y, r, stem_len, t, seed=1, missing=(0.9, 1.6)):
    """A dandelion seed head drawn sharp: fine rays from a small dark centre, each ending in a pale tuft, a few already blown away
    (missing: the arc of angles left bare), on a thin stem. Straight onto the scene."""
    stem = C('leaf', 2) if t['name'] not in ('night', 'dusk') else C('leaf_dark', 3)
    for px, py in curve_pts([(x, y + 2 + OY), (x + 0.8, y + stem_len * 0.5 + OY), (x - 0.5, y + stem_len + OY)]):
        if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = stem; s.a[py, px, 3] = 255
    ray = C('petal_white', 1 if t['name'] in ('night', 'dusk') else 2); tip = C('petal_white', 3 if t['name'] in ('night', 'dusk') else 4)
    n = int(r * 3.4)
    for k in range(n):
        a = k / float(n) * math.tau + 0.15 * math.sin(k * 2.7 + seed)
        if missing[0] < a < missing[1]: continue
        ex, ey = x + math.cos(a) * r, y + math.sin(a) * r
        for i, (px, py) in enumerate(line_pts(x, y + OY, ex, ey + OY)):
            if i and 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = ray
        for dx, dy in ((0, 0), (1, 0), (0, 1)) if k % 2 else ((0, 0), (0, 1), (-1, 0)):
            px, py = int(ex) + dx, int(ey + OY) + dy
            if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = tip
    s.fill(ellipse_mask(W, H, x + 0.5, y + OY + 0.5, 1.6, 1.6), C('grass_autumn', 2))


# --------------------------------------------------------------------------- Thornwood: trunks, canopy, shafts of light, ferns, mist
def trunk(s, x, y_foot, w, top, t, ramp='bark_dark', first=1, far=0, key=None, roots=True, seed=0):
    """A tall forest trunk (a lit cylinder with a few bark furrows), its root flare at the foot. far: 0 near .. 2 far (paler, flatter)."""
    c = PC(key=key or t['key'], seed=seed); n = len(PAL.ramp(ramp)); m = c.mat(ramp, 3 if far < 2 else 2, max(1, min(n - 3, first + far)))
    pts = [(x - w / 2, top), (x + w / 2, top), (x + w / 2 + (w * 0.35 if roots else 0), y_foot), (x - w / 2 - (w * 0.35 if roots else 0), y_foot)]
    body = c.poly(pts); c.cylinder(body, m, x - w / 2 + 0.5, x + w / 2 + 0.5, amb=0.3)
    rng = np.random.RandomState(seed)
    for i in range(max(1, int(w / 4))):                                       # furrows: a few long dark lines down the bark
        fx = x - w / 2 + (i + 0.6 + 0.4 * rng.rand()) * w / max(1, int(w / 4)) * 0.9
        for yy in range(int(top + 3 + rng.rand() * 6), int(y_foot - 2 - rng.rand() * 8)):
            px, py = int(fx + 0.6 * math.sin(yy * 0.2 + i)), yy + OY
            if 0 <= px < W and 0 <= py < H and body[py, px]: c.l[py, px] -= 0.3
    img = render(c, 3)
    if far == 0: img = RIG.outline(img, PAL)
    s.over(img); return body


def shaft(s, x_top, w_top, x_bot, w_bot, y0=-22, y1=104, k=1, mask_only=None):
    """A shaft of light falling through the canopy: everything inside it one step lighter (palette steps), a clean slanted band."""
    c = PC(); m = c.poly([(x_top - w_top / 2, y0), (x_top + w_top / 2, y0), (x_bot + w_bot / 2, y1), (x_bot - w_bot / 2, y1)])
    if mask_only is not None: m &= mask_only
    s.set(steps(s.img(), m, k)); return m


def canopy(s, y_at, t, ramp=None, first=None, seed=11, lobe=9.0, dl=-0.1):
    """The dark roof of leaves along the top of a forest picture (a ragged lower edge of leaf lobes)."""
    r, f = (ramp, first) if ramp else t['leaf']; c = PC(key=t['key'], seed=seed); n = len(PAL.ramp(r)); m = c.mat(r, 3, max(1, min(n - 3, f)))
    rng = np.random.RandomState(seed); lobes = []; x = -6.0
    while x < 142:
        rr = lobe * (0.7 + 0.6 * rng.rand()); lobes.append((x, y_at(x) - rr * 0.2, rr * 1.2, rr)); x += rr * (0.9 + 0.5 * rng.rand())
    top = c.rect(-2, -30, 136, 0) & ridge_mask(c, lambda x: -40)
    L = [(lx, ly + OY, rx, ry) for lx, ly, rx, ry in lobes]
    foliage(c, L, m, (67, y_at(67) - 10 + OY), (90, 30), rim=0.2, big_k=0.3)
    fill = c.blank()
    for x in range(W):
        yb = int(round(y_at(x + 0.5) + OY)); fill[:max(0, yb), x] = True
    c.paint(fill & (c.m < 0), m, 0.3)
    c.l += dl
    s.over(render(c, 4)); return c.m >= 0


def fern(c, x, y, L, ang, mat, lit=0.55, curl=0.35, n=None, leaflet=None, flip=1):
    """A fern frond on canvas c: an arching rachis from (x, y), `ang` degrees (0 right, -90 up), with paired leaflets shrinking to the tip."""
    n = n or max(4, int(L / 3.2)); pts = []
    for i in range(n + 1):
        tt = i / float(n); a = math.radians(ang) + curl * tt * tt * flip
        if not pts: pts.append((x, y))
        else:
            px, py = pts[-1]; pts.append((px + math.cos(a) * L / n, py + math.sin(a) * L / n))
    out = c.blank(); lw = leaflet or L * 0.22
    for i in range(1, n + 1):
        px, py = pts[i]; px0, py0 = pts[i - 1]; dx, dy = px - px0, py - py0; dn = math.hypot(dx, dy) or 1; ux, uy = dx / dn, dy / dn
        nx, ny = -uy, ux; ll = lw * (1.0 - 0.75 * i / n) + 1.0
        for sgn in (1, -1):
            tip = (px + nx * ll * sgn + ux * ll * 0.5, py + ny * ll * sgn + uy * ll * 0.5)
            m = c.poly([(px0, py0), (px - nx * 0.6 * sgn, py - ny * 0.6 * sgn), tip, (px0 + nx * ll * 0.5 * sgn, py0 + ny * ll * 0.5 * sgn)])
            c.paint(m, mat, lit + (0.12 if sgn * ny < 0 else -0.08)); out |= m
    for i in range(n):
        out |= c.seg(pts[i], pts[i + 1], 1.4)
    c.paint(c.limbm(pts, [1.6] * len(pts)), mat, lit - 0.15)
    return out


def glowshroom(s, x, y, h, t, cap='magic_teal', stem='bark_pale', glow_k=1):
    """A small glowing mushroom: a pale stem and a bright cap; the ground round it a step lighter (its light)."""
    s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, h * 1.6, h * 0.7), glow_k))
    c = PC(key=t['key']); sm = c.mat(stem, 2, 2); cm = c.mat(cap, 3, 1)
    c.form(c.rect(x - 0.5, y - h, x + 1.5, y + 0.5), sm, sigma=0.8)
    c.form(c.ellipse(x + 0.5, y - h, h * 0.75 + 0.8, h * 0.45 + 0.5) & ~c.rect(0, y - h + h * 0.25, 134, 300), cm, sigma=1.0, dl=0.2)
    s.over(single(c, 1))


def mist(s, y_at, h=8, k=1, x0=0, x1=134):
    """A soft band of mist: the scene inside it a step paler (two steps in its middle), its edges wavy."""
    c = PC(); m = ridge_mask(c, y_at, x0, x1) & ~ridge_mask(c, lambda x: y_at(x) + h)
    core = ridge_mask(c, lambda x: y_at(x) + h * 0.3, x0, x1) & ~ridge_mask(c, lambda x: y_at(x) + h * 0.7)
    s.set(steps(s.img(), m, k))
    if k: s.set(steps(s.img(), core, 1))


# --------------------------------------------------------------------------- Emberleaf Vale: maples, pumpkins, hay, stubble, the chapel
def pumpkin(c, x, y, rx, ry, mat, stem_mat=None, lobes=5, dl=0.0):
    """A ribbed pumpkin on canvas c (its bottom at y): lobes lit as one ball, the grooves a step darker, a short curled stem."""
    body = c.ellipse(x, y - ry, rx, ry); L = c.shade(body, sigma=max(1.5, ry * 0.5))
    c.paint(body, mat, L, dl)
    for i in range(1, lobes):
        gx = x - rx + 2 * rx * i / lobes; bend = (gx - x) / rx
        for yy in np.arange(y - 2 * ry + 1, y, 0.5):
            px = gx + bend * (ry - abs(yy - (y - ry))) * 0.35
            xi, yi = int(px), int(yy + OY)
            if 0 <= xi < W and 0 <= yi < H and body[yi, xi]: c.l[yi, xi] -= 0.25
    if stem_mat is not None: c.form(c.limbm([(x, y - 2 * ry + 1), (x + 1, y - 2 * ry - 2), (x + 3, y - 2 * ry - 2.5)], [2.4, 2.0, 1.4]), stem_mat, sigma=0.8)
    return body


def hay_bale(s, x, y, w, h, t, key=None):
    """A round hay bale lying on its side (its face toward us: a spiral of straw), lit from the key."""
    c = PC(key=key or t['key']); m = c.mat('straw', 3, 1)
    body = c.ellipse(x, y - h / 2, w / 2, h / 2); c.form(body, m, sigma=h * 0.3)
    for r in (h * 0.36, h * 0.22, h * 0.1):
        ring = c.ellipse(x + 1, y - h / 2, r * 1.0, r) & ~c.ellipse(x + 1, y - h / 2, r * 1.0 - 0.9, r - 0.9)
        c.l[ring] -= 0.22
    s.over(single(c, 3))


def stubble(s, y0, y1, t, ramp='grass_autumn', step_=4, every=5, seed=2):
    """A harvested field: short stubble strokes in rows, closer and smaller toward the horizon."""
    rng = np.random.RandomState(seed); col = C(ramp, step_); col2 = C(ramp, step_ + 1)
    y = y0
    while y < y1:
        k = (y - y0) / max(1.0, (y1 - y0)); gap = 2 + int(k * every); hh = 1 + int(k * 3)
        for x in range(int(rng.rand() * gap), W, gap):
            for d in range(hh):
                yy = int(y - d + OY)
                if 0 <= yy < H: s.a[yy, x, :3] = col2 if d == hh - 1 else col
        y += 2 + k * 6


def falling_leaves(img, pts, cols):
    """Falling leaves: small 3-4 px leaf shapes turning in the air (palette colours)."""
    a = np.array(img)
    shapes = [[(0, 0), (1, 0), (1, 1)], [(0, 0), (0, 1), (1, 1)], [(0, 0), (1, 0), (2, 1), (1, 1)], [(1, 0), (0, 1), (1, 1), (2, 1)]]
    for i, (x, y) in enumerate(pts):
        col = cols[i % len(cols)]; dk = PAL.darker(col, 1)
        for j, (dx, dy) in enumerate(shapes[i % len(shapes)]):
            xx, yy = int(x) + dx, int(y) + OY + dy
            if 0 <= xx < W and 0 <= yy < H: a[yy, xx, :3] = dk if j == len(shapes[i % len(shapes)]) - 1 else col; a[yy, xx, 3] = 255
    return Image.fromarray(a, 'RGBA')


AUTUMN_LEAF = [('leaf_autumn', 3), ('leaf_red', 2), ('leaf_gold', 2), ('leaf_autumn', 4)]


def maple(s, x, y, h, w, t, ramps=('leaf_autumn', 'leaf_red', 'leaf_gold'), seed=5, key=None, far=0):
    """A maple in autumn: a dark trunk and a broad canopy of leaf lobes in one autumn ramp (picked by seed), lit as one ball from
    the key so it has a lit side and a shaded side; a few lobes of a second ramp on its lit top (the turning leaves)."""
    key = key or t['key']; c = PC(key=key, seed=seed); rng = np.random.RandomState(seed)
    if t['name'] == 'night': ramps = ('bark_dark',)
    r0 = ramps[seed % len(ramps)]; r1 = ramps[(seed + 1) % len(ramps)]
    bm = c.mat('bark_dark', 2, 1); tw = max(2, w * 0.1)
    c.form(c.poly([(x - tw / 2 - 1, y), (x - tw / 2, y - h * 0.55), (x + tw / 2, y - h * 0.55), (x + tw / 2 + 1, y)]), bm, sigma=1)
    n0 = len(PAL.ramp(r0)); m0 = c.mat(r0, 3, max(1, min(n0 - 3, 1 + far)))
    cy = y - h * 0.62; lobes = []
    for i in range(12):
        a = i / 12.0 * math.tau + rng.rand() * 0.3; rr = 0.6 + 0.3 * rng.rand()
        lobes.append((x + math.cos(a) * w * 0.3, cy + math.sin(a) * h * 0.2 + OY, w * 0.24 * rr + 2, h * 0.17 * rr + 2))
    lobes.append((x, cy - h * 0.05 + OY, w * 0.32, h * 0.24))
    foliage(c, lobes, m0, (x, cy + OY), (w * 0.55, h * 0.4), rim=0.2, big_k=0.6)
    if r1 != r0 and t['name'] != 'night':
        n1 = len(PAL.ramp(r1)); m1 = c.mat(r1, 3, max(1, min(n1 - 3, 1 + far)))
        top = [l for l in lobes if l[1] - OY < cy - h * 0.06][:3]
        foliage(c, [(lx, ly, rx * 0.7, ry * 0.7) for lx, ly, rx, ry in top], m1, (x, cy + OY), (w * 0.55, h * 0.4), rim=0.2, big_k=0.6)
    c.l -= 0.04 * far
    img = single(c, 3); s.over(img); return img


def chapel_ruin(s, x, y, w, h, t, ramp='stone_warm', first=1, bell=True, far=1):
    """The Roofless Chapel against the sky: a gable wall with an arched window, a broken side wall, a small bell in its cote."""
    c = PC(key=t['key']); m = c.mat(ramp, 2, first + far)
    gable = c.poly([(x - w / 2, y), (x - w / 2, y - h * 0.62), (x, y - h), (x + w / 2, y - h * 0.62), (x + w / 2, y)])
    win = c.rect(x - w * 0.12, y - h * 0.55, x + w * 0.12, y - h * 0.18) | c.ellipse(x, y - h * 0.55, w * 0.12, w * 0.12)
    side = c.poly([(x + w / 2, y), (x + w / 2, y - h * 0.45), (x + w * 0.9, y - h * 0.3), (x + w * 1.05, y - h * 0.38), (x + w * 1.2, y)])
    c.plane(gable & ~win, m, (-0.2, -0.3, 1.0)); c.plane(side, m, (0.6, -0.2, 0.6))
    if bell:
        cote = c.rect(x - w * 0.1, y - h - h * 0.22, x + w * 0.1, y - h + 1) & ~c.rect(x - w * 0.06, y - h - h * 0.17, x + w * 0.06, y - h)
        c.plane(cote, m, (-0.2, -0.3, 1.0)); bm = c.mat('brass', 2, 2)
        c.form(c.ellipse(x, y - h - h * 0.06, w * 0.05 + 0.4, h * 0.07 + 0.4), bm, sigma=0.8)
    img = render(c, 2); s.over(img); return img


# --------------------------------------------------------------------------- caves (the Goblin Burrow): rock, torches
def cave_rock(s, mask, t, ramp='stone', first=1, seed=3, key=None, k=0, cell=13.0):
    """Rough cave rock filling `mask`: crisp faceted planes (a Voronoi of seed points, each cell one flat face turned a little
    toward the light or away), a dark crack where two faces meet. Hard things are planes with crisp edges (ART_GUIDE 3)."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 3, first); rng = np.random.RandomState(seed)
    pts = np.array(scatter(W, H, int(W * H / (cell * cell)) + 4, cell * 0.8, seed=seed, wrap=False), float)
    yy, xx = np.mgrid[0:H, 0:W]; d = np.full((H, W), 1e9); lab = np.zeros((H, W), int); d2 = np.full((H, W), 1e9)
    for i, (px, py) in enumerate(pts):
        dd = (xx - px) ** 2 + ((yy - py) * 1.25) ** 2; closer = dd < d
        d2 = np.where(closer, d, np.minimum(d2, dd)); lab = np.where(closer, i, lab); d = np.minimum(d, dd)
    for i in range(len(pts)):
        n = unit([rng.rand() * 1.2 - 0.6, rng.rand() * 1.1 - 0.65, 0.9]); c.plane(mask & (lab == i), m, n, amb=0.25, dl=k)
    crack = mask & ((np.sqrt(d2) - np.sqrt(d)) < 1.0)
    c.l[crack] = 0.05
    img = render(c, 4); s.over(img); return img


def torch_glow(s, x, y, r, t, k=2):
    """The pool of a torch's light on the scene: rings one and two steps lighter, warm (the world's torch colour), round its flame."""
    s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, r, r * 0.85), 1))
    s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, r * 0.55, r * 0.5), 1))
    if k > 1: s.set(to_ramp(s.img(), ellipse_mask(W, H, x, y + OY, r * 0.3, r * 0.28), 'light_warm'))


def flame(c, x, y, h, mat, lean=0.0):
    """A torch or candle flame on canvas c: a teardrop, hot at its core."""
    m = c.poly([(x - h * 0.28, y), (x - h * 0.3 + lean * h * 0.3, y - h * 0.45), (x + lean * h, y - h), (x + h * 0.32 + lean * h * 0.3, y - h * 0.45), (x + h * 0.3, y)])
    m |= c.ellipse(x, y - h * 0.15, h * 0.3, h * 0.22)
    c.paint(m, mat, 0.55); c.paint(m & c.ellipse(x, y - h * 0.22, h * 0.16, h * 0.28), mat, 0.95)
    return m
