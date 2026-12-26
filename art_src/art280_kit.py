"""1.18.0: what the fences (art280_fences.py) and the landing yards (art280_yards.py) are built with, on top of the solid models of art92_cityin_vox.py:

  * V: the same models, quicker on big ones (every round part is worked out only where it lies), and with more parts to build from: ropes and chains that
    sag, planks and logs at any angle, cloth, flat shapes with thickness, hexagon columns, bones, skulls, wheels, barrels, crates and the like;
  * draw(v): the same picture as Vox.render, and with it which column of the model each pixel shows, so a long fence can be drawn whole and then cut into
    tiles that meet without a seam; and a short shadow thrown to the right and toward the viewer by everything that stands off the ground;
  * sheets: laying pictures into a sheet, looking at them.
Nothing here writes to the game."""
import math, random, os, sys, json
import numpy as np
from PIL import Image
import art92_cityin_vox as AV
from art92_cityin_vox import Vox, mid, shade, spec, RAMPS, PAL, P, load_json, L3, LF, LT, PAD, MATS, _shift, clean_steps, outline, luma, grow, SHADOW_ALPHA

TAU = math.tau
INK = ('ink', 1)
def dk(c, k=1): return shade(c, -k)
def lt(c, k=1): return shade(c, k)
def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
def rnd(*a):
    """A number from 0 to 1 out of a few whole numbers, always the same one."""
    q = 3.7
    for i, k in enumerate(a): q = q * 1.37 + float(k) * (12.9898 + 21.3 * i)
    q = math.sin(q) * 43758.5453; return q - math.floor(q)


class V(Vox):
    # ------------------------------------------------------------ round parts, worked out only where they lie
    def _sub(s, x0, y0, z0, x1, y1, z1):
        a, b, c = max(0, int(math.floor(x0))), max(0, int(math.floor(y0))), max(0, int(math.floor(z0)))
        d, e, f = min(s.W, int(math.ceil(x1)) + 1), min(s.D, int(math.ceil(y1)) + 1), min(s.H, int(math.ceil(z1)) + 1)
        if d <= a or e <= b or f <= c: return None
        sl = (slice(a, d), slice(b, e), slice(c, f))
        return sl, np.meshgrid(np.arange(a, d) + .5, np.arange(b, e) + .5, np.arange(c, f) + .5, indexing='ij')

    def _put(s, sl, msk, col, glow=False, nrm=None, cap=False, flat=False):
        s.m[sl][msk] = mid(col); s.glow[sl][msk] = glow; s.cap[sl][msk] = cap; s.flat[sl][msk] = flat
        if nrm is None: s.n[sl][msk] = 0
        else:
            nn = np.stack(np.broadcast_arrays(*nrm), -1).astype(np.float32); ln = np.linalg.norm(nn, axis=-1, keepdims=True); nn = nn / np.maximum(ln, 1e-6)
            s.n[sl][msk] = nn[msk]

    def cyl(s, cx, cy, r, z0, z1, col, glow=False, ry=None, taper=0.0, flat=False):
        ry = ry or r; g = s._sub(cx - r - 1, cy - ry - 1, z0, cx + r + 1, cy + ry + 1, z1)
        if g is None: return
        sl, (X, Y, Z) = g; u = np.clip((Z - z0) / max(1e-6, z1 - z0), 0, 1); k = 1.0 - taper * u if taper >= 0 else 1.0 + taper * (1 - u)
        msk = (((X - cx) / (r * k)) ** 2 + ((Y - cy) / (ry * k)) ** 2 <= 1.0) & (Z >= z0) & (Z < z1)
        s._put(sl, msk, col, glow, ((X - cx) / (r * r), (Y - cy) / (ry * ry), np.full(X.shape, taper * 0.6 * max(r, ry) / max(1.0, z1 - z0) / max(r, 1))), cap=True, flat=flat)

    def ell(s, cx, cy, cz, rx, ry, rz, col, glow=False, flat=False, z0=None, z1=None):
        g = s._sub(cx - rx - 1, cy - ry - 1, cz - rz - 1, cx + rx + 1, cy + ry + 1, cz + rz + 1)
        if g is None: return
        sl, (X, Y, Z) = g; msk = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - cz) / rz) ** 2 <= 1.0
        if z0 is not None: msk &= Z >= z0
        if z1 is not None: msk &= Z < z1
        s._put(sl, msk, col, glow, ((X - cx) / (rx * rx), (Y - cy) / (ry * ry), (Z - cz) / (rz * rz)), flat=flat)

    def rod(s, a, b, r, col, glow=False, flat=False, r2=None, shaded=None, ends=True):
        """A round bar between two points; r2: how thick it is at its far end; ends=False: cut off square at both."""
        r2 = r if r2 is None else r2; m = max(r, r2, .72) + 1
        g = s._sub(min(a[0], b[0]) - m, min(a[1], b[1]) - m, min(a[2], b[2]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m, max(a[2], b[2]) + m)
        if g is None: return
        sl, (X, Y, Z) = g; d = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); L2 = float(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
        t0 = ((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L2; t = np.clip(t0, 0, 1); px, py, pz = X - a[0] - t * d[0], Y - a[1] - t * d[1], Z - a[2] - t * d[2]
        rr = np.maximum(r + (r2 - r) * t, .72); msk = px ** 2 + py ** 2 + pz ** 2 <= rr * rr
        if not ends: msk &= (t0 >= 0) & (t0 <= 1)
        s._put(sl, msk, col, glow, (px, py, pz) if (max(r, r2) >= 1.2 if shaded is None else shaded) else None, flat=flat)

    def xcyl(s, x0, x1, cy, cz, r, col, glow=False):
        g = s._sub(x0, cy - r - 1, cz - r - 1, x1, cy + r + 1, cz + r + 1)
        if g is None: return
        sl, (X, Y, Z) = g; msk = ((Y - cy) ** 2 + (Z - cz) ** 2 <= r * r) & (X >= x0) & (X < x1); s._put(sl, msk, col, glow, (np.zeros_like(X), Y - cy, Z - cz))

    def ycyl(s, y0, y1, cx, cz, r, col, glow=False):
        g = s._sub(cx - r - 1, y0, cz - r - 1, cx + r + 1, y1, cz + r + 1)
        if g is None: return
        sl, (X, Y, Z) = g; d2 = (X - cx) ** 2 + (Z - cz) ** 2; msk = (d2 <= r * r) & (Y >= y0) & (Y < y1); rim = d2 > max(0.0, r - 1.3) ** 2
        s._put(sl, msk & rim, col, glow, (X - cx, np.zeros_like(X), Z - cz)); s._put(sl, msk & ~rim, col, glow)

    # ------------------------------------------------------------ more parts
    def line3(s, pts, r, col, glow=False, r2=None, shaded=None):
        """A bent bar through a list of points."""
        n = len(pts) - 1
        for i in range(n):
            a = r if r2 is None else r + (r2 - r) * i / n; b = r if r2 is None else r + (r2 - r) * (i + 1) / n; s.rod(pts[i], pts[i + 1], a, col, glow, r2=b, shaded=shaded)

    def rope(s, a, b, sag, col, r=.7, side=0.0, n=8):
        """A rope between two points: it hangs `sag` lower in the middle, and is carried `side` pixels across (to the right of its run) by the wind."""
        d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d) or 1.0; nx, ny = -d[1] / L, d[0] / L
        s.line3([(a[0] + d[0] * t + nx * side * 4 * t * (1 - t), a[1] + d[1] * t + ny * side * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)) for t in [i / n for i in range(n + 1)]], r, col)

    def chain(s, a, b, sag, col, side=0.0, link=3.0):
        """A chain: links seen flat and edge on by turns."""
        L = math.dist(a, b) + sag; n = max(2, int(L / link)); d = (b[0] - a[0], b[1] - a[1]); q = math.hypot(*d) or 1.0; nx, ny = -d[1] / q, d[0] / q
        pt = lambda t: (a[0] + d[0] * t + nx * side * 4 * t * (1 - t), a[1] + d[1] * t + ny * side * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t))
        for i in range(n): s.rod(pt(i / n), pt((i + .72) / n), 1.0 if i % 2 == 0 else .72, lt(col) if i % 2 == 0 else dk(col), shaded=False)

    def slab(s, pts, axis, a0, a1, col, glow=False, flat=False):
        """A flat shape with thickness: pts are its corners in the plane across `axis` ('x': (y, z), 'y': (x, z), 'z': (x, y)), and it runs from a0 to a1 along it."""
        us = [p[0] for p in pts]; vs = [p[1] for p in pts]
        lo = {'x': (a0, min(us), min(vs)), 'y': (min(us), a0, min(vs)), 'z': (min(us), min(vs), a0)}[axis]; hi = {'x': (a1, max(us), max(vs)), 'y': (max(us), a1, max(vs)), 'z': (max(us), max(vs), a1)}[axis]
        g = s._sub(*lo, *hi)
        if g is None: return
        sl, (X, Y, Z) = g; U, W, A = {'x': (Y, Z, X), 'y': (X, Z, Y), 'z': (X, Y, Z)}[axis]; ins = np.zeros(X.shape, bool); n = len(pts); j = n - 1
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[j]
            if y0 != y1: ins ^= ((y0 > W) != (y1 > W)) & (U < (x1 - x0) * (W - y0) / (y1 - y0) + x0)
            j = i
        s._put(sl, ins & (A >= a0) & (A < a1), col, glow, flat=flat)

    def hexcol(s, cx, cy, r, z0, z1, col, top=None, turn=0.0, glow=False):
        """A six-sided column; top: another color for its cap."""
        pts = [(cx + r * math.cos(turn + k * TAU / 6), cy + r * .86 * math.sin(turn + k * TAU / 6)) for k in range(6)]
        s.slab(pts, 'z', z0, z1, col, glow)
        if top is not None: s.slab(pts, 'z', z1 - 1, z1, top, glow)
        for x, y in pts: pass

    def cone(s, cx, cy, r, z0, z1, col, ry=None, r1=0.0, rows=0, glow=False):
        """A cone or a round roof; rows: a darker line every so many pixels (courses of thatch or tiles)."""
        ry = ry or r; g = s._sub(cx - r - 1, cy - ry - 1, z0, cx + r + 1, cy + ry + 1, z1)
        if g is None: return
        sl, (X, Y, Z) = g; k = 1.0 - (1.0 - r1 / r) * np.clip((Z - z0) / max(1e-6, z1 - z0), 0, 1)
        msk = (((X - cx) / (r * k + 1e-6)) ** 2 + ((Y - cy) / (ry * k + 1e-6)) ** 2 <= 1.0) & (Z >= z0) & (Z < z1); nz = np.full(X.shape, r / max(1.0, z1 - z0))
        nr = ((X - cx) / r, (Y - cy) / ry, nz * .8)
        s._put(sl, msk, col, glow, nr)
        if rows: s._put(sl, msk & (np.floor(Z - z0) % rows == 0), dk(col), glow, nr)

    def cloth(s, f, x0, y0, x1, y1, cols, thick=1.0, step=1.0, stripe=6, axis='x', glow=False):
        """A sheet over the ground: f(x, y) is how high it hangs (None: there is none there); cols: its stripes, `stripe` wide, across `axis`."""
        for x in range(int(x0), int(x1)):
            for y in range(int(y0), int(y1)):
                z = f(x + .5, y + .5)
                if z is None or not (0 <= x < s.W and 0 <= y < s.D): continue
                c = cols[int((x if axis == 'x' else y) // stripe) % len(cols)]; a, b = max(0, int(round(z - thick))), min(s.H, int(round(z)))
                if b <= a: b = a + 1
                if a >= s.H: continue
                dx = (f(x + 1.5, y + .5) or z) - (f(x - .5, y + .5) or z); dy = (f(x + .5, y + 1.5) or z) - (f(x + .5, y - .5) or z); nn = np.array([-dx / 2, -dy / 2, 1.0]); nn /= np.linalg.norm(nn)
                s.m[x, y, a:b] = mid(c); s.n[x, y, a:b] = nn; s.cap[x, y, a:b] = False; s.glow[x, y, a:b] = glow; s.flat[x, y, a:b] = False

    def gable(s, x0, x1, y0, y1, z0, rise, col, rows=4, over=0, axis='x', ridge=None):
        """A pitched roof, its ridge along x (or y): courses of shingles, a cap along the ridge."""
        if axis == 'x':
            m = (y0 + y1) / 2.0; h = (y1 - y0) / 2.0
            for y in range(int(y0), int(y1)):
                z = z0 + rise * (1 - abs(y + .5 - m) / h); k = int(abs(y + .5 - m)); s.box(x0 - over, y, z - 2, x1 + over, y + 1, z + 1, col if k % rows else dk(col), seam=('x', 7, (k // rows) * 3))
            s.box(x0 - over, m - 1, z0 + rise - 1, x1 + over, m + 1, z0 + rise + 1.4, ridge or lt(col))
        else:
            m = (x0 + x1) / 2.0; h = (x1 - x0) / 2.0
            for x in range(int(x0), int(x1)):
                z = z0 + rise * (1 - abs(x + .5 - m) / h); k = int(abs(x + .5 - m)); s.box(x, y0 - over, z - 2, x + 1, y1 + over, z + 1, col if k % rows else dk(col), seam=('y', 7, (k // rows) * 3))
            s.box(m - 1, y0 - over, z0 + rise - 1, m + 1, y1 + over, z0 + rise + 1.4, ridge or lt(col))

    def noisy(s, ramp_tone, seed, share=.5, size=5, d=-1):
        """Soft patches a step darker (or lighter) over every plain face of one color: weathering, not specks."""
        m = s.m == mid(ramp_tone); X, Y, Z = np.nonzero(m)
        if not len(X): return
        g = np.random.RandomState(seed).rand(64, 64); u = (X + Y) / size; w = (Z + Y * .5) / size; a = np.floor(u).astype(int); b = np.floor(w).astype(int); fx, fy = u - a, w - b; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
        q = (g[a % 64, b % 64] * (1 - fx) + g[(a + 1) % 64, b % 64] * fx) * (1 - fy) + (g[a % 64, (b + 1) % 64] * (1 - fx) + g[(a + 1) % 64, (b + 1) % 64] * fx) * fy
        k = q < share * .5 + .12; s.m[X[k], Y[k], Z[k]] = mid(shade(ramp_tone, d))

    # ------------------------------------------------------------ things
    def barrel(s, x, y, z, r=4.6, h=11, col=('wood', 3), hoop=('iron', 3), top=None):
        for k in range(int(h)): u = (k + .5) / h * 2 - 1; s.cyl(x, y, r * (1 - .16 * u * u), z + k, z + k + 1, hoop if k in (2, int(h) - 3) else col)
        s.cyl(x, y, r * .72, z + h - 1, z + h, top or dk(col))
    def crate(s, x, y, z, w=11, d=9, h=9, col=('wood_light', 3), frame=('wood', 3)):
        s.box(x, y, z, x + w, y + d, z + h, col, seam=('z', 3))
        for a in (x, x + w - 2): s.box(a, y + d - 1, z, a + 2, y + d + .6, z + h, frame)
        for c in (z, z + h - 2): s.box(x, y + d - 1, c, x + w, y + d + .6, c + 2, frame)
        s.box(x, y, z + h - 1, x + w, y + d, z + h, lt(col), seam=('x', 4))
    def sack(s, x, y, z, r=4.4, h=8, col=('straw', 3), tie=('leather', 2)):
        s.ell(x, y, z + h * .45, r, r * .82, h * .55, col, z0=z); s.ell(x, y, z + h * .95, r * .42, r * .4, 1.4, tie); s.ell(x, y, z + h * 1.16, r * .55, r * .5, 1.3, col)
    def wheel(s, x, y, z, r, col=('wood', 3), rim=('wood_dark', 3), hub=('iron', 3), w=2, spokes=8):
        """A cart's wheel facing the viewer."""
        g = s._sub(x - r - 1, y, z - r - 1, x + r + 1, y + w, z + r + 1)
        if g is None: return
        sl, (X, Y, Z) = g; d = np.hypot(X - x, Z - z); a = np.arctan2(Z - z, X - x); inr = (Y >= y) & (Y < y + w); s._put(sl, inr & (d <= r) & (d > r - 1.9), rim); q = np.abs(((a * spokes / TAU + .5) % 1) - .5) * TAU / spokes * d; s._put(sl, inr & (d <= r - 1.9) & (q < .75), col); s._put(sl, inr & (d <= 1.7), hub)
    def bone(s, a, b, r=.9, col=('fur_cream', 3), knob=1.7):
        s.rod(a, b, r, col, shaded=r >= 1.2); d = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); L = math.sqrt(sum(q * q for q in d)) or 1.0; u = (-d[1] / L, d[0] / L, 0) if abs(d[2]) < L * .8 else (1, 0, 0)
        for p in (a, b):
            for k in (-1, 1): s.ell(p[0] + u[0] * k * knob * .55, p[1] + u[1] * k * knob * .55, p[2] + (k * knob * .5 if abs(d[2]) < L * .8 and abs(d[1]) > abs(d[0]) else 0), knob * .72, knob * .72, knob * .72, lt(col))
    def skull(s, x, y, z, r=3.0, col=('fur_cream', 3), horns=None):
        s.ell(x, y, z + r * .9, r, r * .92, r * .85, col); s.box(x - r * .55, y - r * .2, z - .4, x + r * .55, y + r * .75, z + r * .5, col)
        f = y + r * .55
        for k in (-1, 1): s.box(x + k * r * .42 - r * .28, f, z + r * .65, x + k * r * .42 + r * .28, f + 1.8, z + r * 1.1, INK, flat=True)
        s.box(x - .5, f + .4, z + r * .2, x + .5, f + 1.8, z + r * .5, INK, flat=True)
        if horns:
            for k in (-1, 1): s.line3([(x + k * r * .8, y, z + r * 1.2), (x + k * (r + 2), y, z + r * 1.5), (x + k * (r + 3), y, z + r * 2.2)], 1.0, horns, r2=.6)
    def lantern(s, x, y, z, w=4, h=6, frame=('iron', 2), light=('light_warm', 2)):
        s.box(x - w / 2., y - w / 2., z, x + w / 2., y + w / 2., z + h, light, glow=True); s.box(x - w / 2. - .6, y - w / 2. - .6, z - 1, x + w / 2. + .6, y + w / 2. + .6, z, frame); s.box(x - w / 2. - 1, y - w / 2. - 1, z + h, x + w / 2. + 1, y + w / 2. + 1, z + h + 1, frame); s.box(x - 1, y - 1, z + h + 1, x + 1, y + 1, z + h + 2, frame)
        for a in (x - w / 2., x + w / 2. - 1): s.box(a, y + w / 2. - 1, z, a + 1, y + w / 2., z + h, frame)
    def leafy(s, x, y, z, r, col, n=5, seed=1):
        """A small bush or tuft: a few round clumps, the lit ones on top."""
        for i in range(n): a = i / n * TAU + rnd(seed, i); q = r * (.35 + .35 * rnd(seed, i, 2)); s.ell(x + math.cos(a) * r * .55, y + math.sin(a) * r * .4, z + r * .5 + math.sin(a * 2 + seed) * r * .2, q + .8, q + .5, q + .4, col if i % 3 else lt(col))


# ==================================================================== drawing
def draw(v, inner=4, rim=True, clean=True, line=True, cast=(.42, .30), shadow=True, info=None, edge=True):
    """The model's picture, uncropped (rows H + D + 3, columns W + 2; a point of the ground (x, y) is at column x + 1, row y + H + 1), as an RGBA array, and
    for every pixel the column of the model it shows as two arrays of x and y (-1: nothing there). cast: how far right and toward the viewer a cube one
    pixel up throws its shadow; None: only the soft one right under it."""
    W, D, H = v.W, v.D, v.H; ih, iw = H + D + 2 * PAD + 1, W + 2 * PAD
    on = v.m >= 0; up = np.zeros_like(on); up[:, :, :-1] = on[:, :, 1:]; fr = np.zeros_like(on); fr[:, :-1, :] = on[:, 1:, :]; tv = on & ~up; fv = on & ~fr
    tX, tY, tZ = np.nonzero(tv); fX, fY, fZ = np.nonzero(fv); X = np.concatenate([tX, fX]); Y = np.concatenate([tY, fY]); Z = np.concatenate([tZ, fZ]); F = np.concatenate([np.ones(len(tX), np.int8), np.full(len(fX), 2, np.int8)])
    ox = np.full((ih, iw), -1, int); oy = np.full((ih, iw), -1, int)
    if len(X) == 0: return np.zeros((ih, iw, 4), np.uint8), ox, oy
    sy = Y - Z + H + PAD - (F == 1); sx = X + PAD; key = Y + Z; pix = sy * iw + sx; order = np.argsort(key, kind='stable'); rev = order[::-1]; _, first = np.unique(pix[rev], return_index=True); sel = rev[first]
    X, Y, Z, F, sy, sx, key = X[sel], Y[sel], Z[sel], F[sel], sy[sel], sx[sel], key[sel]
    mats = v.m[X, Y, Z].astype(int); top = F == 1; ramp_n = np.array([len(RAMPS[r]) for r, _ in MATS])[mats]; tone = np.array([t for _, t in MATS])[mats]
    nrm = v.n[X, Y, Z]; curved = np.linalg.norm(nrm, axis=1) > 0.5; use_n = curved & ~(top & v.cap[X, Y, Z]); lit = np.where(top, LT, LF); lit = np.where(use_n, nrm @ L3, lit)
    off = np.where(use_n, np.clip(np.round((lit - LT) / 0.21), -3, 1), np.where(top, 0, -1)).astype(int)
    dirv = L3 / np.abs(L3).max(); p0 = np.stack([X + .5, Y + .5, Z + .5], 1) + np.where(top[:, None], np.array([0, 0, .51]), np.array([0, .51, 0])); hit = np.zeros(len(X), bool)
    for t in range(1, 8):
        q = np.floor(p0 + dirv * t).astype(int); ok = (q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < D) & (q[:, 2] >= 0) & (q[:, 2] < H); h = np.zeros(len(X), bool); h[ok] = on[q[ok, 0], q[ok, 1], q[ok, 2]]; hit |= h
    off -= hit.astype(int)
    if rim:
        behind = np.zeros(len(X), bool); yb = Y - 1; ok = yb >= 0; behind[ok] = tv[X[ok], yb[ok], Z[ok]]; off += (top & fv[X, Y, Z] & behind & ~curved & ~hit).astype(int)
    flat = v.flat[X, Y, Z]; off = np.where(flat, np.where(hit, -1, 0), off); gl = v.glow[X, Y, Z]; step = np.where(gl, tone, np.clip(tone + off, 1, ramp_n - 1))
    idx = np.full((ih, iw), -1, int); mat = np.full((ih, iw), -1, int); kmap = np.full((ih, iw), -999, int); glow = np.zeros((ih, iw), bool)
    idx[sy, sx] = step; mat[sy, sx] = mats; kmap[sy, sx] = key; glow[sy, sx] = gl; ox[sy, sx] = X; oy[sy, sx] = Y
    if clean:
        fixed = glow.copy(); fl = np.zeros((ih, iw), bool); fl[sy, sx] = flat; fixed |= fl; cl = clean_steps(np.where(fixed, -5, idx), np.where(fixed, -1, mat)); idx = np.where(fixed, idx, cl)
    out = np.zeros((ih, iw, 4), np.uint8)
    for mi in np.unique(mat[mat >= 0]): r = RAMPS[MATS[mi][0]]; m = mat == mi; arr = np.array(r, np.uint8); out[m, :3] = arr[np.clip(idx[m], 0, len(r) - 1)]; out[m, 3] = 255
    if line and inner:
        solid = mat >= 0; mark = np.zeros((ih, iw), bool); lc = np.zeros((ih, iw, 3), np.uint8)
        for dy, dx in ((0, 1), (0, -1), (-1, 0), (1, 0)):
            kn = _shift(kmap, dy, dx, -999); mn = _shift(mat, dy, dx, -1); nearer = solid & (mn >= 0) & (kn - kmap >= inner) & ~glow
            for mi in np.unique(mn[nearer]):
                sel2 = nearer & (mn == mi) & ~mark
                if sel2.any(): lc[sel2] = np.array(RAMPS[MATS[mi][0]][0], np.uint8); mark |= sel2
        if mark.any():
            ys, xs = np.nonzero(mark)
            for y, x in zip(ys, xs):
                cf = RAMPS[MATS[mat[y, x]][0]][0]; cn = tuple(lc[y, x]); c = cn if luma(cn) <= luma(cf) else cf
                if luma(c) > luma(out[y, x, :3]) * 0.9: c = PAL.col('ink', 2)
                out[y, x, :3] = c
    if info is not None:
        if glow.any(): gy, gx = np.nonzero(glow); info['glow'] = (float(gx.mean()), float(gy.mean()), int(glow.sum()))
        info['glowmask'] = glow
    if line and edge: out = np.array(outline(Image.fromarray(out, 'RGBA'), PAL))
    for _ in range(1):                                                    # an outline pixel belongs to the part it borders, the nearest of them to the viewer
        need = (out[..., 3] > 0) & (ox < 0); by = np.full((ih, iw), -1, int); bx = np.full((ih, iw), -1, int)
        for dy, dx in ((1, 0), (0, 1), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            nx, ny = _shift(ox, dy, dx, -1), _shift(oy, dy, dx, -1); better = need & (ny > by); by[better] = ny[better]; bx[better] = nx[better]
        ox = np.where(need, bx, ox); oy = np.where(need, by, oy)
    if shadow:
        under = on.any(axis=2); g1 = grow(under, 1, diag=True)
        if cast is not None:                                             # and what each cube throws on the ground beside it
            A, B, C = np.nonzero(on); sxg = np.floor(A + .5 + C * cast[0]).astype(int); syg = np.floor(B + .5 + C * cast[1]).astype(int); ok = (sxg >= 0) & (sxg < W) & (syg >= 0) & (syg < D); g1[sxg[ok], syg[ok]] = True
        g2 = grow(g1, 1) & ~g1; col = PAL.col('shadow', 0)
        for m, al in ((g1, SHADOW_ALPHA), (g2, SHADOW_ALPHA * 0.5)):
            xs, ys = np.nonzero(m); py = ys + H + PAD; px = xs + PAD; ok = (py >= 0) & (py < ih) & (px >= 0) & (px < iw); py, px, xs, ys = py[ok], px[ok], xs[ok], ys[ok]; free = out[py, px, 3] == 0
            out[py[free], px[free], :3] = col; out[py[free], px[free], 3] = int(255 * al); ox[py[free], px[free]] = xs[free]; oy[py[free], px[free]] = ys[free]
    return out, ox, oy


def picture(v, **kw):
    """The whole picture, cropped at the top as Vox.render's is: it stands on its footing the same way."""
    info = kw.pop('info', {}); a, _, _ = draw(v, info=info, **kw); rows = np.nonzero(a[:, :, 3].any(axis=1))[0]; t = int(rows[0]) if len(rows) else 0; info['top'] = t
    return Image.fromarray(a[t:], 'RGBA')


def sheet(items, path, scale=3, cols=6, bg=(96, 140, 84), pad=6):
    """items: [(name, picture)]; laid in rows on one color, for looking at."""
    cw = max(i.width for _, i in items) + pad; ch = max(i.height for _, i in items) + pad; W = Image.new('RGB', (cw * cols, ch * ((len(items) + cols - 1) // cols)), bg)
    for k, (n, im) in enumerate(items): W.paste(im, (k % cols * cw + (cw - im.width) // 2, k // cols * ch + ch - im.height - 2), im)
    W = W.resize((int(W.width * scale), int(W.height * scale)), Image.NEAREST); W.save(path); print(path, W.size, [n for n, _ in items][:40])


def pack(items, width, y0=0, pad=1):
    """Places for pictures in rows, tallest first: {name: (x, y)} and the height used."""
    out = {}; x, y, rh = 0, y0, 0
    for n, im in sorted(items.items(), key=lambda q: (-q[1].height, q[0])):
        if x + im.width > width: x = 0; y += rh + pad; rh = 0
        out[n] = (x, y); x += im.width + pad; rh = max(rh, im.height)
    return out, y + rh
