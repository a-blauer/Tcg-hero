"""0.92.0 (cityin): small solid models for everything that stands inside a building: the shop's fixtures and stations, the
decorations and the city's furniture. Each is built from 1 px cubes and drawn from any of its four sides, so a turned machine is
a true side or back view with nothing guessed. This is the art-guide renderer that replaces vox.py:

  * every cube carries a MATERIAL: a palette ramp (data/palette.json) and the step its front face shows ("tone");
  * a face is lit by its own direction (light from the top left, a little from the front): a top at its tone, a front one step down
    the ramp; round parts (cyl, ell, rod) keep the true normal of their surface, so a barrel or a pot reads round;
  * what stands between a face and the light shades it one step (under a shelf, behind a till), so parts sit in each other's shade;
  * the steps come straight from the ramps, so shadows go cool and lights warm with no tinting by hand, and every pixel is in the palette;
  * lone pixels of a tone are merged into their neighbours; a nearer part gets a dark line where it stands well in front of a farther one;
  * the silhouette gets the kit's selective outline (a dark step of each part's own colour), and the floor round the foot a soft contact
    shadow at one alpha with a half-alpha rim (ART_GUIDE.md sections 3-5).

Model coordinates: x across, y toward the viewer, z up; one tile is 16 cubes. The picture is W + 2 wide and keeps vox.py's rows exactly
(the game stands it on its footprint the same way), so a model drawn here drops into the atlas where the old one stood.
"""
import math
import numpy as np
from art92_common import *          # noqa: F401,F403  (PAL, outline, report, sheet, ...)

L3 = np.array([-0.55, 0.46, 0.70]); L3 = L3 / np.linalg.norm(L3)      # x right, y toward the viewer, z up
LF, LT = float(L3[1]), float(L3[2])                                   # how much light a front face and a top face take
PAD = 1

# ==================================================================== materials
RAMPS = PAL.ramps
MATS = []                    # material id -> (ramp, tone): tone is the step a lit top shows
_MID = {}


def M(ramp, tone=None):
    """A material: a palette ramp and the step its lit top shows (a front is a step darker). tone None: the middle of the ramp. Negative tones count from the light end."""
    n = len(RAMPS[ramp])
    if tone is None: tone = n // 2
    if tone < 0: tone = n + tone
    tone = max(0, min(n - 1, int(tone)))
    return (ramp, tone)


# ramps a colour given as hex may snap to (no ground, skin or hair ramps: those are for other things; and not mithril, nor the violet ramp
# named "adamant", which is starglass's: HELPER_RULES "Material colors", 0.92.0)
SNAP_RAMPS = ['wood', 'wood_light', 'wood_dark', 'bark', 'bark_dark', 'bark_pale', 'straw', 'iron', 'steel', 'brass', 'copper', 'gold', 'silver',
              'rust', 'stone', 'stone_warm', 'sandstone', 'slate', 'marble', 'basalt', 'coal', 'obsidian', 'salt',
              'crystal_blue', 'crystal_violet', 'crystal_pink', 'ice', 'water', 'water_teal', 'leaf', 'leaf_dark', 'leaf_blossom', 'leaf_autumn',
              'leaf_red', 'leaf_gold', 'petal_red', 'petal_yellow', 'petal_white', 'petal_blue', 'petal_violet', 'berry', 'cloth_red', 'cloth_orange',
              'cloth_yellow', 'cloth_green', 'cloth_teal', 'cloth_blue', 'cloth_navy', 'cloth_purple', 'cloth_pink', 'cloth_brown', 'cloth_white',
              'cloth_gray', 'cloth_black', 'leather', 'fur_cream', 'fire', 'ember', 'light_warm', 'magic_blue', 'magic_violet', 'magic_green',
              'magic_pink', 'magic_gold', 'magic_teal', 'magic_red', 'ui_paper', 'ink', 'clay']
_SNAP_COLS = []; _SNAP_WHERE = []
for _r in SNAP_RAMPS:
    for _i, _c in enumerate(RAMPS[_r]):
        if 0 < _i or len(RAMPS[_r]) <= 3: _SNAP_COLS.append(_c); _SNAP_WHERE.append((_r, _i))     # step 0 is the outline: a surface never snaps to it
_SNAP_LAB = oklab(np.array(_SNAP_COLS, float))
_SNAP_CACHE = {}
HEX = {}                     # hand-picked materials for the colours older models were written in (filled by the generators)


def hexrgb_(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def snap(rgb):
    """The nearest palette step (not an outline step) to an rgb colour, as a material."""
    rgb = tuple(int(v) for v in rgb[:3])
    if rgb in _SNAP_CACHE: return _SNAP_CACHE[rgb]
    d = ((_SNAP_LAB - oklab(np.array([rgb], float))[0]) ** 2).sum(1); r = _SNAP_WHERE[int(d.argmin())]
    _SNAP_CACHE[rgb] = r; return r


def spec(c):
    """Anything that names a colour -> a material (ramp, tone)."""
    if isinstance(c, tuple) and len(c) == 2 and isinstance(c[0], str): return M(c[0], c[1])
    if isinstance(c, str):
        if c.startswith('#'):
            k = c.lower()
            if k in HEX: return spec(HEX[k])
            return snap(hexrgb_(k))
        if ':' in c: r, t = c.split(':'); return M(r, int(t))
        return M(c)
    if isinstance(c, (tuple, list, np.ndarray)) and len(c) >= 3:
        k = '#%02x%02x%02x' % tuple(int(v) for v in c[:3])
        if k in HEX: return spec(HEX[k])
        return snap(c)
    raise ValueError('not a colour: %r' % (c,))


def mid(c):
    """The material id of a colour."""
    s = spec(c)
    if s not in _MID: _MID[s] = len(MATS); MATS.append(s)
    return _MID[s]


def C(c):
    """Kept for the older model code: a colour as given (models pass it on to box(), cyl()...)."""
    return c


def rgb(h): return h


def shade(c, k):
    """The same material k steps lighter (k > 0) or darker along its own ramp: what older code did by hand, done in the palette."""
    r, t = spec(c); n = len(RAMPS[r]); return (r, max(1, min(n - 1, t + int(k))))


def col_of(c, k=0):
    """The rgb of a material at its tone + k (for flat colours drawn in code)."""
    r, t = spec(c); n = len(RAMPS[r]); return RAMPS[r][max(0, min(n - 1, t + k))]


# ==================================================================== the model
class Vox:
    def __init__(s, tw, th, h=56):
        s.tw, s.th = tw, th
        s.W, s.D, s.H = tw * 16, th * 16, h
        s.m = np.full((s.W, s.D, s.H), -1, np.int16)
        s.n = np.zeros((s.W, s.D, s.H, 3), np.float32)      # a surface's own normal (round parts); zero: the cube's face decides
        s.cap = np.zeros((s.W, s.D, s.H), bool)              # a round part whose top is flat (the cap of a cylinder)
        s.glow = np.zeros((s.W, s.D, s.H), bool)              # gives off light: drawn at its own colour, never shaded
        s.flat = np.zeros((s.W, s.D, s.H), bool)              # painted detail that keeps one colour on every face (a label, a picture)

    @property
    def on(s): return s.m >= 0

    # ------------------------------------------------------------ solids
    def _clip(s, x0, y0, z0, x1, y1, z1):
        r = lambda v: int(round(v))
        return max(0, r(x0)), max(0, r(y0)), max(0, r(z0)), min(s.W, r(x1)), min(s.D, r(y1)), min(s.H, r(z1))

    def box(s, x0, y0, z0, x1, y1, z1, col, glow=False, seam=None, dark=None, flat=False):
        """A block from (x0,y0,z0) up to but not including (x1,y1,z1). seam=('x', 8) rules a line one step darker every 8 px."""
        x0, y0, z0, x1, y1, z1 = s._clip(x0, y0, z0, x1, y1, z1)
        if x1 <= x0 or y1 <= y0 or z1 <= z0: return
        mi = mid(col)
        s.m[x0:x1, y0:y1, z0:z1] = mi; s.n[x0:x1, y0:y1, z0:z1] = 0; s.cap[x0:x1, y0:y1, z0:z1] = False
        s.glow[x0:x1, y0:y1, z0:z1] = glow; s.flat[x0:x1, y0:y1, z0:z1] = flat
        if seam:
            ax, per = seam[0], seam[1]; off = seam[2] if len(seam) > 2 else 0; dm = mid(shade(col, -1))
            if ax == 'x':
                for x in range(x0, x1):
                    if (x - x0 + off) % per == per - 1: s.m[x, y0:y1, z0:z1] = dm
            elif ax == 'y':
                for y in range(y0, y1):
                    if (y - y0 + off) % per == per - 1: s.m[x0:x1, y, z0:z1] = dm
            else:
                for z in range(z0, z1):
                    if (z - z0 + off) % per == per - 1: s.m[x0:x1, y0:y1, z] = dm

    def cut(s, x0, y0, z0, x1, y1, z1):
        x0, y0, z0, x1, y1, z1 = s._clip(x0, y0, z0, x1, y1, z1)
        s.m[x0:x1, y0:y1, z0:z1] = -1; s.glow[x0:x1, y0:y1, z0:z1] = False; s.flat[x0:x1, y0:y1, z0:z1] = False

    def _grid(s):
        return np.meshgrid(np.arange(s.W) + .5, np.arange(s.D) + .5, np.arange(s.H) + .5, indexing='ij')

    def _set(s, msk, col, glow=False, nrm=None, cap=False, flat=False):
        s.m[msk] = mid(col); s.glow[msk] = glow; s.cap[msk] = cap; s.flat[msk] = flat
        if nrm is None: s.n[msk] = 0
        else:
            nn = np.stack(nrm, -1).astype(np.float32); ln = np.linalg.norm(nn, axis=-1, keepdims=True); nn = nn / np.maximum(ln, 1e-6)
            s.n[msk] = nn[msk]

    def cyl(s, cx, cy, r, z0, z1, col, glow=False, ry=None, taper=0.0, flat=False):
        """An upright cylinder (flat top). taper > 0 narrows it toward the top, < 0 toward the foot."""
        X, Y, Z = s._grid(); ry = ry or r
        k = 1.0 - taper * np.clip((Z - z0) / max(1e-6, z1 - z0), 0, 1) if taper >= 0 else 1.0 + taper * (1 - np.clip((Z - z0) / max(1e-6, z1 - z0), 0, 1))
        msk = (((X - cx) / (r * k)) ** 2 + ((Y - cy) / (ry * k)) ** 2 <= 1.0) & (Z >= z0) & (Z < z1)
        nz = np.full(X.shape, taper * 0.6 * max(r, ry) / max(1.0, z1 - z0))
        s._set(msk, col, glow, ((X - cx) / (r * r), (Y - cy) / (ry * ry), nz / max(r, 1)), cap=True, flat=flat)

    def ell(s, cx, cy, cz, rx, ry, rz, col, glow=False, flat=False):
        X, Y, Z = s._grid()
        msk = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - cz) / rz) ** 2 <= 1.0
        s._set(msk, col, glow, ((X - cx) / (rx * rx), (Y - cy) / (ry * ry), (Z - cz) / (rz * rz)), flat=flat)

    def rod(s, a, b, r, col, glow=False, flat=False):
        """A round bar between two points, for arms, levers and pipes."""
        X, Y, Z = s._grid(); a = np.array(a, float); b = np.array(b, float); d = b - a; L2 = float(d @ d) or 1.0
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L2, 0, 1)
        px, py, pz = X - a[0] - t * d[0], Y - a[1] - t * d[1], Z - a[2] - t * d[2]
        rr = max(r, .72)                                  # 0.92.0: cube centres sit on half steps, so a thinner rod on whole steps touched none and vanished (a spear's shaft, a pipe)
        msk = px ** 2 + py ** 2 + pz ** 2 <= rr * rr
        s._set(msk, col, glow, (px, py, pz) if r >= 1.2 else None, flat=flat)      # a thin rod is one line of one tone, not a row of shaded beads

    def xcyl(s, x0, x1, cy, cz, r, col, glow=False):
        """A cylinder lying along x (a roller, a beam): round across y and z."""
        X, Y, Z = s._grid(); msk = ((Y - cy) ** 2 + (Z - cz) ** 2 <= r * r) & (X >= x0) & (X < x1)
        s._set(msk, col, glow, (np.zeros_like(X), Y - cy, Z - cz))

    def ycyl(s, y0, y1, cx, cz, r, col, glow=False):
        """A cylinder lying along y (an axle toward the viewer): round across x and z, its end faces the viewer. Only its rim is
        shaded round: the end itself is a flat face, lit as one (0.92.0: a barrel's head is a disc, not a dome)."""
        X, Y, Z = s._grid(); d2 = (X - cx) ** 2 + (Z - cz) ** 2; msk = (d2 <= r * r) & (Y >= y0) & (Y < y1)
        rim = d2 > max(0.0, r - 1.3) ** 2
        s._set(msk & rim, col, glow, (X - cx, np.zeros_like(X), Z - cz)); s._set(msk & ~rim, col, glow)

    def speck(s, seed, cols, x0, y0, z0, x1, y1, z1, share=.3):
        """Older models scattered single cubes of another colour (noise, which the guide forbids). Here it lays a few small clumps
        instead: 2 x 2 patches, well apart, only on cubes whose top shows."""
        x0, y0, z0, x1, y1, z1 = s._clip(x0, y0, z0, x1, y1, z1); rr = np.random.RandomState(seed)
        on = s.m >= 0; up = np.zeros_like(on); up[:, :, :-1] = on[:, :, 1:]; topv = on & ~up
        n = max(1, int((x1 - x0) * (y1 - y0) * share / 6))
        for i in range(n):
            x = rr.randint(x0, max(x0 + 1, x1 - 1)); y = rr.randint(y0, max(y0 + 1, y1 - 1)); c = cols[i % len(cols)]
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                xx, yy = x + dx, y + dy
                if xx >= x1 or yy >= y1: continue
                zs = np.nonzero(topv[xx, yy, z0:z1])[0]
                if len(zs): s.m[xx, yy, z0 + zs[-1]] = mid(c)

    # ------------------------------------------------------------ painting on faces
    def paint(s, face, u, v, rows, pal, lim=None, glow=False, flat=True):
        """Paint a small picture onto the outside of the model (as vox.py). face: 'f' front, 'b' back, 'l' left, 'r' right, 't' top.
        Painted detail keeps its own colour on whatever face it lies (flat), unless flat=False."""
        mids = {k: mid(c) for k, c in pal.items()}
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in '. ' or ch not in pal: continue
                mi = mids[ch]
                if face == 't':
                    x, y = u + i, v + j
                    if not (0 <= x < s.W and 0 <= y < s.D): continue
                    zs = np.nonzero(s.m[x, y, :] >= 0)[0]
                    if lim: zs = zs[(zs >= lim[0]) & (zs < lim[1])]
                    if len(zs): z = zs[-1]; s.m[x, y, z] = mi; s.glow[x, y, z] = glow; s.flat[x, y, z] = flat
                    continue
                z = v - j
                if not (0 <= z < s.H): continue
                if face in 'fb':
                    x = u + i if face == 'f' else s.W - 1 - (u + i)
                    if not (0 <= x < s.W): continue
                    ys = np.nonzero(s.m[x, :, z] >= 0)[0]
                    if lim: ys = ys[(ys >= lim[0]) & (ys < lim[1])]
                    if len(ys): y = ys[-1] if face == 'f' else ys[0]; s.m[x, y, z] = mi; s.glow[x, y, z] = glow; s.flat[x, y, z] = flat
                else:
                    y = u + i if face == 'l' else s.D - 1 - (u + i)
                    if not (0 <= y < s.D): continue
                    xs = np.nonzero(s.m[:, y, z] >= 0)[0]
                    if lim: xs = xs[(xs >= lim[0]) & (xs < lim[1])]
                    if len(xs): x = xs[0] if face == 'l' else xs[-1]; s.m[x, y, z] = mi; s.glow[x, y, z] = glow; s.flat[x, y, z] = flat

    def recolor(s, mapping):
        """Swap materials: {old colour: new colour} (each a material or colour), or {ramp name: ramp name} to swap a ramp step for step."""
        new = {}
        for i, (r, t) in enumerate(MATS):
            for a, b in mapping.items():
                if isinstance(a, str) and a in RAMPS and not a.startswith('#'):
                    if r == a:
                        nb = len(RAMPS[b]); na = len(RAMPS[r]); new[i] = mid((b, max(1, min(nb - 1, round(t * (nb - 1) / max(1, na - 1))))))
                elif spec(a) == (r, t): new[i] = mid(b)
        if not new: return s
        lut = np.arange(len(MATS) + 1, dtype=np.int16)
        for a, b in new.items(): lut[a] = b
        sel = s.m >= 0; s.m[sel] = lut[s.m[sel]]; return s

    def copy(s):
        o = Vox.__new__(Vox); o.tw, o.th, o.W, o.D, o.H = s.tw, s.th, s.W, s.D, s.H
        o.m, o.n, o.cap, o.glow, o.flat = s.m.copy(), s.n.copy(), s.cap.copy(), s.glow.copy(), s.flat.copy(); return o

    # ------------------------------------------------------------ turning and drawing
    def turned(s, k):
        """The same model turned k quarter turns: 0 faces the viewer, 1 faces left, 2 faces away, 3 faces right."""
        k %= 4; o = Vox.__new__(Vox)
        o.m = np.rot90(s.m, k, axes=(0, 1)).copy(); o.cap = np.rot90(s.cap, k, axes=(0, 1)).copy(); o.glow = np.rot90(s.glow, k, axes=(0, 1)).copy()
        o.flat = np.rot90(s.flat, k, axes=(0, 1)).copy(); n = np.rot90(s.n, k, axes=(0, 1)).copy()
        for _ in range(k): n = np.stack([-n[..., 1], n[..., 0], n[..., 2]], -1)      # (x, y) -> (-y, x): the front turns to face left
        o.n = n.astype(np.float32); o.W, o.D, o.H = o.m.shape; o.tw, o.th = o.W // 16, o.D // 16
        return o

    def render(s, shadow=True, inner=4, rim=True, clean=True, line=True, glow_out=True, info=None):
        """The picture, cropped at the top (the rows below stay as vox.py had them). info: a dict that gets the glow's middle and colour."""
        return render(s, shadow=shadow, inner=inner, rim=rim, clean=clean, line=line, info=info)


# ==================================================================== drawing
_NB8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def _shift(a, dy, dx, fill):
    out = np.full_like(a, fill); h, w = a.shape[:2]
    ys0, ys1 = max(0, dy), min(h, h + dy); xs0, xs1 = max(0, dx), min(w, w + dx)
    out[ys0:ys1, xs0:xs1] = a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def clean_steps(idx, mat, passes=2):
    """Within one material, a pixel whose step no 8-neighbour shares takes the step most of its same-material neighbours have."""
    for _ in range(passes):
        same = np.zeros(idx.shape, int); votes = np.zeros(idx.shape + (9,), int); nb = np.zeros(idx.shape, int)
        for dy, dx in _NB8:
            mi = _shift(mat, dy, dx, -1); ii = _shift(idx, dy, dx, -1); sm = (mi == mat) & (mat >= 0)
            same += sm & (ii == idx); nb += sm
            for st in range(9): votes[..., st] += sm & (ii == st)
        orph = (mat >= 0) & (same == 0) & (nb > 0)
        if not orph.any(): break
        idx = np.where(orph, votes.argmax(-1), idx)
    return idx


def render(v, shadow=True, inner=4, rim=True, clean=True, line=True, info=None):
    W, D, H = v.W, v.D, v.H
    ih, iw = H + D + 2 * PAD + 1, W + 2 * PAD
    on = v.m >= 0
    up = np.zeros_like(on); up[:, :, :-1] = on[:, :, 1:]
    fr = np.zeros_like(on); fr[:, :-1, :] = on[:, 1:, :]
    tv = on & ~up; fv = on & ~fr
    tX, tY, tZ = np.nonzero(tv); fX, fY, fZ = np.nonzero(fv)
    X = np.concatenate([tX, fX]); Y = np.concatenate([tY, fY]); Z = np.concatenate([tZ, fZ])
    F = np.concatenate([np.ones(len(tX), np.int8), np.full(len(fX), 2, np.int8)])
    if len(X) == 0: return Image.new('RGBA', (iw, 4))
    sy = Y - Z + H + PAD - (F == 1); sx = X + PAD; key = Y + Z
    pix = sy * iw + sx
    order = np.argsort(key, kind='stable'); rev = order[::-1]
    _, first = np.unique(pix[rev], return_index=True); sel = rev[first]
    X, Y, Z, F, sy, sx, key = X[sel], Y[sel], Z[sel], F[sel], sy[sel], sx[sel], key[sel]
    mats = v.m[X, Y, Z].astype(int); top = F == 1
    ramp_n = np.array([len(RAMPS[r]) for r, _ in MATS])[mats]; tone = np.array([t for _, t in MATS])[mats]
    # ---- light: the face's own direction, or the surface's for round parts
    nrm = v.n[X, Y, Z]; curved = np.linalg.norm(nrm, axis=1) > 0.5
    use_n = curved & ~(top & v.cap[X, Y, Z])
    lit = np.where(top, LT, LF); lit = np.where(use_n, nrm @ L3, lit)
    off = np.where(use_n, np.clip(np.round((lit - LT) / 0.21), -3, 1), np.where(top, 0, -1)).astype(int)      # a material's tone is its lit top; a front is a step down
    # ---- shade: anything between this face and the light, within a few cubes, takes it one step down
    dirv = L3 / np.abs(L3).max()
    p0 = np.stack([X + .5, Y + .5, Z + .5], 1) + np.where(top[:, None], np.array([0, 0, .51]), np.array([0, .51, 0]))
    hit = np.zeros(len(X), bool)
    for t in range(1, 8):
        q = np.floor(p0 + dirv * t).astype(int); ok = (q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < D) & (q[:, 2] >= 0) & (q[:, 2] < H)
        h = np.zeros(len(X), bool); h[ok] = on[q[ok, 0], q[ok, 1], q[ok, 2]]; hit |= h
    off -= hit.astype(int)
    if rim:                                                  # the front edge of a top catches the light: one step up, where the top is at least 2 deep
        behind = np.zeros(len(X), bool); yb = Y - 1; ok = yb >= 0
        behind[ok] = tv[X[ok], yb[ok], Z[ok]]
        edge = top & fv[X, Y, Z] & behind & ~curved & ~hit
        off += edge.astype(int)
    flat = v.flat[X, Y, Z]; off = np.where(flat, np.where(hit, -1, 0), off)
    gl = v.glow[X, Y, Z]
    step = np.where(gl, tone, np.clip(tone + off, 1, ramp_n - 1))
    # ---- to the picture's grid
    idx = np.full((ih, iw), -1, int); mat = np.full((ih, iw), -1, int); kmap = np.full((ih, iw), -999, int); glow = np.zeros((ih, iw), bool)
    idx[sy, sx] = step; mat[sy, sx] = mats; kmap[sy, sx] = key; glow[sy, sx] = gl
    if clean:                                                # glowing and painted pixels are placed by hand: left as they are
        fixed = glow.copy(); fl = np.zeros((ih, iw), bool); fl[sy, sx] = flat; fixed |= fl
        cl = clean_steps(np.where(fixed, -5, idx), np.where(fixed, -1, mat))
        idx = np.where(fixed, idx, cl)
    out = np.zeros((ih, iw, 4), np.uint8)
    for mi in np.unique(mat[mat >= 0]):
        r = RAMPS[MATS[mi][0]]; m = mat == mi; arr = np.array(r, np.uint8)
        out[m, :3] = arr[np.clip(idx[m], 0, len(r) - 1)]; out[m, 3] = 255
    # ---- a dark line where a nearer part stands well in front of a farther one: on the farther pixel, in the darker of the two dark steps
    if line and inner:
        solid = mat >= 0; mark = np.zeros((ih, iw), bool); lc = np.zeros((ih, iw, 3), np.uint8)
        for dy, dx in ((0, 1), (0, -1), (-1, 0), (1, 0)):
            kn = _shift(kmap, dy, dx, -999); mn = _shift(mat, dy, dx, -1)
            nearer = solid & (mn >= 0) & (kn - kmap >= inner) & ~glow
            for mi in np.unique(mn[nearer]):
                sel2 = nearer & (mn == mi) & ~mark
                if not sel2.any(): continue
                c_near = np.array(RAMPS[MATS[mi][0]][0], np.uint8)
                lc[sel2] = c_near; mark |= sel2
        if mark.any():
            ys, xs = np.nonzero(mark)
            for y, x in zip(ys, xs):
                cf = RAMPS[MATS[mat[y, x]][0]][0]; cn = tuple(lc[y, x])
                c = cn if luma(cn) <= luma(cf) else cf
                if luma(c) > luma(out[y, x, :3]) * 0.9: c = PAL.col('ink', 2)      # never lighter than what it marks
                out[y, x, :3] = c
    img = Image.fromarray(out, 'RGBA')
    if info is not None and glow.any():
        gy, gx = np.nonzero(glow); info['glow'] = (float(gx.mean()), float(gy.mean()), int(glow.sum()))
        info['glow_col'] = tuple(int(c) for c in np.median(out[glow][:, :3], axis=0))
    if line: img = outline(img, PAL)
    a = np.array(img)
    if shadow:
        under = on.any(axis=2)                                     # every floor cell something stands over
        g1 = grow(under, 1, diag=True); g2 = grow(g1, 1) & ~g1
        col = PAL.col('shadow', 0)
        for m, al in ((g1, SHADOW_ALPHA), (g2, SHADOW_ALPHA * 0.5)):
            xs, ys = np.nonzero(m)
            py = ys + H + PAD; px = xs + PAD
            ok = (py >= 0) & (py < ih) & (px >= 0) & (px < iw)
            py, px = py[ok], px[ok]
            free = a[py, px, 3] == 0
            a[py[free], px[free], :3] = col; a[py[free], px[free], 3] = int(255 * al)
    rows = np.nonzero(a[:, :, 3].any(axis=1))[0]
    top_row = rows[0] if len(rows) else 0
    if info is not None: info['top'] = int(top_row)
    return Image.fromarray(a[top_row:], 'RGBA')


# ==================================================================== looking at it
def look(items, path, scale=4, bg=None, cols=None, title=''):
    """A sheet of renders at `scale` on the shop floor's colour (or bg)."""
    if bg is None: bg = PAL.col('wood', 3)
    return sheet(items, path, scale=scale, bg=bg, cols=cols, title=title)
