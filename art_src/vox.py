"""Vox: tiny solid models for shop fixtures, so each can be drawn from all four sides.

A model is a grid of 1 px cubes, x across, y toward the viewer, z up. It is drawn the
way the rest of the game is: you see the top of things and the side that faces you.
Turning a model a quarter turn and drawing it again gives a true side or back view,
with nothing guessed. Colour ramps and the outline come from forge.py so fixtures
sit in the same palette as everything else.
"""
import numpy as np
from PIL import Image
from scipy import ndimage
from forge import rgb, shade

LIGHT = np.array([-0.46, 0.42, 0.78]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
OUTLINE = (46, 28, 26)


def C(c):
    return rgb(c) if isinstance(c, str) else tuple(c)


class Vox:
    def __init__(s, tw, th, h=56):
        s.tw, s.th = tw, th
        s.W, s.D, s.H = tw * 16, th * 16, h
        s.col = np.zeros((s.W, s.D, s.H, 3), np.uint8)
        s.on = np.zeros((s.W, s.D, s.H), bool)
        s.glow = np.zeros((s.W, s.D, s.H), bool)

    # ------------------------------------------------------------ solids
    def _clip(s, x0, y0, z0, x1, y1, z1):
        r = lambda v: int(round(v))
        return max(0, r(x0)), max(0, r(y0)), max(0, r(z0)), min(s.W, r(x1)), min(s.D, r(y1)), min(s.H, r(z1))

    def box(s, x0, y0, z0, x1, y1, z1, col, glow=False, seam=None, dark=.86):
        """A block from (x0,y0,z0) up to but not including (x1,y1,z1). seam=('x', 8) rules a line every 8 px."""
        x0, y0, z0, x1, y1, z1 = s._clip(x0, y0, z0, x1, y1, z1)
        if x1 <= x0 or y1 <= y0 or z1 <= z0: return
        s.on[x0:x1, y0:y1, z0:z1] = True; s.col[x0:x1, y0:y1, z0:z1] = C(col); s.glow[x0:x1, y0:y1, z0:z1] = glow
        if seam:
            ax, per = seam[0], seam[1]; off = seam[2] if len(seam) > 2 else 0
            dk = tuple(int(v * dark) for v in C(col))
            if ax == 'x':
                for x in range(x0, x1):
                    if (x - x0 + off) % per == per - 1: s.col[x, y0:y1, z0:z1] = dk
            elif ax == 'y':
                for y in range(y0, y1):
                    if (y - y0 + off) % per == per - 1: s.col[x0:x1, y, z0:z1] = dk
            else:
                for z in range(z0, z1):
                    if (z - z0 + off) % per == per - 1: s.col[x0:x1, y0:y1, z] = dk

    def cut(s, x0, y0, z0, x1, y1, z1):
        x0, y0, z0, x1, y1, z1 = s._clip(x0, y0, z0, x1, y1, z1)
        s.on[x0:x1, y0:y1, z0:z1] = False; s.glow[x0:x1, y0:y1, z0:z1] = False

    def _grid(s):
        return np.meshgrid(np.arange(s.W) + .5, np.arange(s.D) + .5, np.arange(s.H) + .5, indexing='ij')

    def _set(s, m, col, glow=False):
        s.on[m] = True; s.col[m] = C(col); s.glow[m] = glow

    def cyl(s, cx, cy, r, z0, z1, col, glow=False, ry=None, taper=0.0):
        """An upright cylinder. taper > 0 narrows it toward the top, < 0 toward the foot."""
        X, Y, Z = s._grid(); ry = ry or r
        k = 1.0 - taper * np.clip((Z - z0) / max(1e-6, z1 - z0), 0, 1) if taper >= 0 else 1.0 + taper * (1 - np.clip((Z - z0) / max(1e-6, z1 - z0), 0, 1))
        s._set((((X - cx) / (r * k)) ** 2 + ((Y - cy) / (ry * k)) ** 2 <= 1.0) & (Z >= z0) & (Z < z1), col, glow)

    def ell(s, cx, cy, cz, rx, ry, rz, col, glow=False):
        X, Y, Z = s._grid()
        s._set(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - cz) / rz) ** 2 <= 1.0, col, glow)

    def rod(s, a, b, r, col, glow=False):
        """A round bar between two points, for arms, levers and pipes."""
        X, Y, Z = s._grid(); a = np.array(a, float); b = np.array(b, float); d = b - a; L2 = float(d @ d) or 1.0
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L2, 0, 1)
        s._set((X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2 <= r * r, col, glow)

    def speck(s, seed, cols, x0, y0, z0, x1, y1, z1, share=.3):
        """Recolor a share of the filled cells in a region, for leaves, gravel and the like."""
        x0, y0, z0, x1, y1, z1 = s._clip(x0, y0, z0, x1, y1, z1); r = np.random.RandomState(seed)
        pick = r.rand(x1 - x0, y1 - y0, z1 - z0); sub = s.on[x0:x1, y0:y1, z0:z1]
        for i, c in enumerate(cols):
            m = sub & (pick >= i * share / len(cols)) & (pick < (i + 1) * share / len(cols))
            s.col[x0:x1, y0:y1, z0:z1][m] = C(c)

    # ------------------------------------------------------------ painting on faces
    def paint(s, face, u, v, rows, pal, lim=None, glow=False):
        """Paint a small picture onto the outside of the model.
        face: 'f' front, 'b' back, 'l' left, 'r' right, 't' top. rows read top to bottom,
        each character a key of pal ('.' or space leaves the cell alone).
        For side faces u counts from the viewer's left as they look at that face and v is the height of the top row.
        For 't', u is x and v is y of the first row (rows run toward the front).
        lim = (lo, hi) restricts the depth searched, to reach a surface that is not the outermost."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in '. ' or ch not in pal: continue
                c = C(pal[ch])
                if face == 't':
                    x, y = u + i, v + j
                    if not (0 <= x < s.W and 0 <= y < s.D): continue
                    zs = np.nonzero(s.on[x, y, :])[0]
                    if lim: zs = zs[(zs >= lim[0]) & (zs < lim[1])]
                    if len(zs): s.col[x, y, zs[-1]] = c; s.glow[x, y, zs[-1]] = glow
                    continue
                z = v - j
                if not (0 <= z < s.H): continue
                if face in 'fb':
                    x = u + i if face == 'f' else s.W - 1 - (u + i)
                    if not (0 <= x < s.W): continue
                    ys = np.nonzero(s.on[x, :, z])[0]
                    if lim: ys = ys[(ys >= lim[0]) & (ys < lim[1])]
                    if len(ys):
                        y = ys[-1] if face == 'f' else ys[0]; s.col[x, y, z] = c; s.glow[x, y, z] = glow
                else:
                    y = u + i if face == 'l' else s.D - 1 - (u + i)
                    if not (0 <= y < s.D): continue
                    xs = np.nonzero(s.on[:, y, z])[0]
                    if lim: xs = xs[(xs >= lim[0]) & (xs < lim[1])]
                    if len(xs):
                        x = xs[0] if face == 'l' else xs[-1]; s.col[x, y, z] = c; s.glow[x, y, z] = glow

    # ------------------------------------------------------------ turning and drawing
    def turned(s, k):
        """The same model turned k quarter turns: 0 faces the viewer, 1 faces left, 2 faces away, 3 faces right."""
        k %= 4; o = Vox.__new__(Vox)
        o.col = np.rot90(s.col, k, axes=(0, 1)).copy(); o.on = np.rot90(s.on, k, axes=(0, 1)).copy(); o.glow = np.rot90(s.glow, k, axes=(0, 1)).copy()
        o.W, o.D, o.H = o.on.shape; o.tw, o.th = o.W // 16, o.D // 16
        return o

    def render(s, shadow=True):
        W, D, H = s.W, s.D, s.H; PAD = 1
        ih, iw = H + D + 2 * PAD + 1, W + 2 * PAD
        vx = np.full((ih, iw, 3), -1, np.int32); face = np.zeros((ih, iw), np.int8); key = np.full((ih, iw), -99, np.int32)
        on = s.on
        up = np.zeros_like(on); up[:, :, :-1] = on[:, :, 1:]                 # a cube right above
        fr = np.zeros_like(on); fr[:, :-1, :] = on[:, 1:, :]                 # a cube right in front
        xs = np.arange(W)
        for k in range(D + H - 1):
            for y in range(max(0, k - H + 1), min(D, k + 1)):
                z = k - y
                row = on[:, y, z]
                if not row.any(): continue
                top = row & ~up[:, y, z]
                if top.any():
                    sy = y - z - 1 + H + PAD; m = xs[top]
                    vx[sy, m + PAD, 0] = m; vx[sy, m + PAD, 1] = y; vx[sy, m + PAD, 2] = z; face[sy, m + PAD] = 1; key[sy, m + PAD] = k
                frn = row & ~fr[:, y, z]
                if frn.any():
                    sy = y - z + H + PAD; m = xs[frn]
                    vx[sy, m + PAD, 0] = m; vx[sy, m + PAD, 1] = y; vx[sy, m + PAD, 2] = z; face[sy, m + PAD] = 2; key[sy, m + PAD] = k
        filled = face > 0
        # --- light: the face's own direction, softened by the shape around it so round things read as round
        occ = ndimage.uniform_filter(np.pad(on.astype(np.float32), 2), 3)[2:-2, 2:-2, 2:-2]
        occ = ndimage.uniform_filter(np.pad(occ, 2, mode='edge'), 3)[2:-2, 2:-2, 2:-2]
        gx, gy, gz = np.gradient(-occ)
        out = np.zeros((ih, iw, 4), np.uint8)
        yy, xx = np.nonzero(filled)
        X, Y, Z = vx[yy, xx, 0], vx[yy, xx, 1], vx[yy, xx, 2]
        n = np.stack([gx[X, Y, Z], gy[X, Y, Z], gz[X, Y, Z]], 1); ln = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.maximum(ln, 1e-5)
        f = face[yy, xx]
        fn = np.where((f == 1)[:, None], np.array([0, 0, 1.0])[None, :], np.array([0, 1.0, 0])[None, :])
        nn = fn * .62 + n * .38; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-5)
        lit = nn @ LIGHT
        # --- shade under an overhang, and where something tall stands just behind or beside
        def at(dx, dy, dz):
            x2, y2, z2 = X + dx, Y + dy, Z + dz
            ok = (x2 >= 0) & (x2 < W) & (y2 >= 0) & (y2 < D) & (z2 >= 0) & (z2 < H)
            r = np.zeros(len(X), bool); r[ok] = on[x2[ok], y2[ok], z2[ok]]; return r
        over = (f == 2) & (at(0, 1, 1) | at(0, 1, 2) | at(0, 2, 2) | at(0, 2, 3))
        beside = (f == 1) & (at(-1, 0, 1) | at(-1, 0, 2) | at(0, -1, 1))
        foot = (f == 2) & (Z == 0)
        step = np.select([lit > .80, lit > .66, lit > .50, lit > .34], [1, 0, -1, -1], -2).astype(int)
        step = np.where(f == 1, np.maximum(step, 0), step)
        step = step - over.astype(int) - (beside & (step > 0)).astype(int) - (foot & (step > -2)).astype(int)
        step = np.clip(step, -3, 2)
        cols = s.col[X, Y, Z]; gl = s.glow[X, Y, Z]
        cache = {}
        res = np.zeros((len(X), 3), np.uint8)
        packed = (cols[:, 0].astype(np.int64) << 16) | (cols[:, 1].astype(np.int64) << 8) | cols[:, 2].astype(np.int64)
        for pc in np.unique(packed):
            base = ((pc >> 16) & 255, (pc >> 8) & 255, pc & 255); m = packed == pc
            for st in np.unique(step[m]):
                if (pc, st) not in cache: cache[(pc, st)] = shade(base, int(st))
                res[m & (step == st)] = cache[(pc, st)]
        res[gl] = cols[gl]
        out[yy, xx, :3] = res; out[yy, xx, 3] = 255
        # --- a line where a nearer part passes in front of a farther one
        kf = key.astype(np.int32)
        edge = np.zeros((ih, iw), bool)
        for dy, dx in ((0, 1), (0, -1), (-1, 0), (1, 0)):
            nb = np.roll(kf, (dy, dx), (0, 1)); nf = np.roll(filled, (dy, dx), (0, 1))
            edge |= filled & nf & (nb - kf >= 4)
        ey, ex = np.nonzero(edge)
        glow_px = np.zeros((ih, iw), bool); glow_px[yy, xx] = gl
        for y, x in zip(ey, ex):
            if glow_px[y, x]: continue
            c = out[y, x, :3].astype(float); out[y, x, :3] = (c * .52 + np.array(OUTLINE) * .48).astype(np.uint8)
        # --- a shadow on the floor round the foot, then the outline
        if shadow:
            base = on[:, :, 0:3].any(axis=2)
            sh = ndimage.binary_dilation(base, iterations=1) | np.roll(ndimage.binary_dilation(base, iterations=1), (1, 1), (0, 1))
            sx, sy = np.nonzero(sh)
            for x, y in zip(sx, sy):
                py, px = y + H + PAD, x + PAD
                if 0 <= py < ih and 0 <= px < iw and not filled[py, px]: out[py, px] = (20, 12, 16, 70)
        solid = out[:, :, 3] == 255
        ring = ndimage.binary_dilation(solid, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & ~solid
        out[ring] = OUTLINE + (255,)
        # crop: keep the full width and the floor line, trim the empty sky
        rows = np.nonzero(out[:, :, 3].any(axis=1))[0]
        top = rows[0] if len(rows) else 0
        return Image.fromarray(out[top:H + D + PAD + 2], 'RGBA')
