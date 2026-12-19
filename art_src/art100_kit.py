"""1.0 boss kit: the shared drawing tools for the redrawn bosses (art100_*.py).

The bosses are drawn bigger than before (144 px frames) and shaded as solid forms. Each part is a mask with a material (a ramp of the
master palette) and the step of that ramp each pixel takes:

  - its light comes from the shape (a height field, or normals given directly), lit from the top left; the light is smoothed before it
    is cut into steps and the steps are cleaned of stray single pixels, so the shading falls in broad clean bands, the way it is
    painted by hand, not in contour rings;
  - a part laid over others casts a shadow a couple of pixels down and right onto what it covers, and the line where it meets them is
    drawn a step darker below and to the right, so overlapping parts read apart and the whole has depth;
  - a part can glow: it is never shadowed and it lights its neighbours;
  - every pixel is a colour of the master palette (data/palette.json), fully opaque, and the outline is the selective one of the rest
    of the game's creatures (artkit.outline), drawn last."""
import os, sys, json, math
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.environ.get('ARTKIT', '/root/artkit'))
import artkit  # noqa: E402

PAL = artkit.Palette(os.path.join(PROJ, 'data', 'palette.json'))
LIGHT = np.array([-0.55, -0.68, 0.48]); LIGHT /= np.linalg.norm(LIGHT)
HALF = (LIGHT + np.array([0, 0, 1.0])); HALF /= np.linalg.norm(HALF)


def nramp(name): return len(PAL.ramps[name])


def shift(m, dy, dx):
    out = np.zeros_like(m); h, w = m.shape
    ys0, ys1 = max(0, dy), min(h, h + dy); xs0, xs1 = max(0, dx), min(w, w + dx)
    out[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]; return out


class Frame:
    """One frame being drawn: for each pixel its material (a ramp's name) and its step on that ramp."""
    def __init__(s, S, zoom=1.0, anchor=None):
        """zoom < 1 draws a design bigger than the frame shrunk into it about anchor (the middle of the ground): every shape is given in
        the design's own coordinates (xx and yy are the design's coordinates of each pixel's corner)."""
        s.S = S; s.mats = []; s.mat = np.full((S, S), -1, int); s.step = np.zeros((S, S), int); s.glow = np.zeros((S, S), bool)
        s.zoom = zoom; s.anchor = anchor or (S / 2.0, S - 3)
        yy, xx = np.mgrid[0:S, 0:S].astype(float)
        s.xx = s.anchor[0] + (xx + 0.5 - s.anchor[0]) / zoom - 0.5; s.yy = s.anchor[1] + (yy + 0.5 - s.anchor[1]) / zoom - 0.5

    @property
    def op(s): return s.mat >= 0

    def _m(s, name):
        if name not in s.mats: s.mats.append(name)
        return s.mats.index(name)

    # ---- shapes (boolean masks)
    def ell(s, cx, cy, rx, ry, ang=0.0):
        ca, sa = math.cos(ang), math.sin(ang); dx, dy = s.xx + 0.5 - cx, s.yy + 0.5 - cy
        u = (dx * ca + dy * sa) / max(rx, 0.1); v = (-dx * sa + dy * ca) / max(ry, 0.1)
        return u * u + v * v <= 1.0

    def poly(s, pts):
        from PIL import ImageDraw
        ax, ay = s.anchor; z = s.zoom
        im = Image.new('L', (s.S, s.S), 0); ImageDraw.Draw(im).polygon([(ax + (float(x) - ax) * z, ay + (float(y) - ay) * z) for x, y in pts], fill=255)
        return np.array(im) > 0

    def capsule(s, a, b, r0, r1=None):
        r1 = r0 if r1 is None else r1
        ax, ay = a; bx, by = b; px, py = s.xx + 0.5 - ax, s.yy + 0.5 - ay; vx, vy = bx - ax, by - ay
        L2 = max(vx * vx + vy * vy, 1e-6); t = np.clip((px * vx + py * vy) / L2, 0, 1)
        d = np.hypot(px - t * vx, py - t * vy); return d <= r0 + (r1 - r0) * t

    def limb(s, pts, rs):
        m = np.zeros((s.S, s.S), bool)
        for i in range(len(pts) - 1): m |= s.capsule(pts[i], pts[i + 1], rs[i], rs[i + 1])
        return m

    def smooth_poly(s, pts, n=6):
        """A closed outline through pts, rounded (Chaikin's corner cutting) so it has no sharp corners unless they are repeated."""
        P = list(pts)
        for _ in range(n // 2):
            Q = []
            for i in range(len(P)):
                a, b = P[i], P[(i + 1) % len(P)]
                Q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
            P = Q
        return s.poly(P)

    # ---- light
    @staticmethod
    def dome(mask, k=1.0, flat=0.0):
        """A height field over a mask: rounded at the edge, flat (up to `flat` of its depth) in the middle."""
        d = ndimage.distance_transform_edt(mask)
        dm = max(d.max(), 1.0); r = np.clip(d / dm, 0, 1)
        r = np.clip(r / max(1e-3, 1.0 - flat), 0, 1)
        return np.sqrt(np.clip(1 - (1 - r) ** 2, 0, 1)) * dm * k

    def light(s, h, mask, amb=0.3, spec=0.0, shine=18.0, top=0.15):
        gy, gx = np.gradient(ndimage.gaussian_filter(h, 0.8))
        return s.light_n(-gx, -gy, np.ones_like(h) * 1.1, amb, spec, shine, mask, top)

    def light_n(s, nx, ny, nz, amb=0.3, spec=0.0, shine=18.0, mask=None, top=0.0):
        n = np.dstack([nx, ny, nz]); n /= np.maximum(1e-6, np.linalg.norm(n, axis=2, keepdims=True))
        dif = np.clip(n @ LIGHT, 0, 1); sp = np.clip(n @ HALF, 0, 1) ** shine * spec
        v = amb + (1 - amb) * dif
        if top and mask is not None and mask.any():
            ys = np.nonzero(mask)[0]; y0, y1 = ys.min(), ys.max()
            v = v + top * (0.5 - (s.yy - y0) / max(1.0, y1 - y0))
        return np.clip(v, 0, 1), sp

    # ---- laying parts
    def paint(s, mask, name, v, lo=0, hi=None, sp=None, cast=True, line=True, glow=False, clean=True, blur=1.0, steps=None):
        """Lay a part of ramp `name`: its light v cut into the steps lo..hi (smoothed first, then cleaned of stray pixels), a glint
        (sp > 0.5) one step brighter than hi; it shadows what it covers and is edged a step darker where it meets it."""
        if not mask.any(): return
        nr = nramp(name); hi = nr - 1 if hi is None else min(hi, nr - 1); lo = min(lo, hi)
        if steps is not None: lo, hi = 0, len(steps) - 1
        if blur:
            w = ndimage.gaussian_filter(mask.astype(float), blur); vv = ndimage.gaussian_filter(np.where(mask, v, 0.0), blur)
            v = np.where(mask, vv / np.maximum(w, 1e-3), v)
        idx = np.clip(np.floor(lo + v * (hi - lo + 0.999)), lo, hi).astype(int)
        if clean and hi > lo:
            for _ in range(2):                                         # a pixel unlike all four of its neighbours takes theirs
                st = np.stack([shift(idx, 1, 0), shift(idx, -1, 0), shift(idx, 0, 1), shift(idx, 0, -1)])
                same = (st == st[0]).all(axis=0) & (st[0] != idx) & mask & shift(mask, 1, 0) & shift(mask, -1, 0) & shift(mask, 0, 1) & shift(mask, 0, -1)
                idx = np.where(same, st[0], idx)
        if steps is not None:
            idx = np.array(steps)[idx]; lo, hi = min(steps), max(steps)
        if sp is not None: idx = np.where(sp > 0.5, np.minimum(nr - 1, hi + 1), idx)
        under = s.op & ~mask
        if cast:                                                       # its shadow on what it covers, a little down and to the right
            sh = shift(mask, 2, 1) & under & ~s.glow
            s.step = np.where(sh, np.maximum(0, s.step - 1), s.step)
        if line:                                                       # the seam where it meets what it covers: darker below and right
            e_dark = mask & (shift(under, -1, 0) | shift(under, 0, -1))
            e_soft = mask & (shift(under, 1, 0) | shift(under, 0, 1)) & ~e_dark
            idx = np.where(e_dark, lo if not glow else idx, np.where(e_soft, np.maximum(lo, idx - 1), idx))
        k = s._m(name); s.mat[mask] = k; s.step[mask] = idx[mask]
        s.glow[mask] = glow

    def shade(s, mask, name, lo=0, hi=None, amb=0.3, spec=0.0, shine=18, k=1.0, flat=0.0, top=0.15, h=None, **kw):
        if not mask.any(): return
        h = s.dome(mask, k, flat) if h is None else h
        v, sp = s.light(h, mask, amb, spec, shine, top)
        s.paint(mask, name, v, lo, hi, sp if spec else None, **kw)

    def flat(s, mask, name, step, glow=False):
        if not mask.any(): return
        k = s._m(name); s.mat[mask] = k; s.step[mask] = min(step, nramp(name) - 1); s.glow[mask] = glow

    def darken(s, mask, n=1):
        m = mask & s.op & ~s.glow; s.step = np.where(m, np.maximum(0, s.step - n), s.step)

    def lighten(s, mask, n=1, cap=None):
        m = mask & s.op
        if not m.any(): return
        tops = np.array([nramp(n_) - 1 for n_ in s.mats])[np.maximum(s.mat, 0)]
        if cap is not None: tops = np.minimum(tops, cap)
        s.step = np.where(m, np.minimum(tops, s.step + n), s.step)

    def rim(s, n=1, cap_from_top=1):
        """Light along the top of the silhouette: each pixel with nothing above it (and the one under it) a step brighter, stopping a
        step under its ramp's top, so the top edge of every form catches the light the way it does in hand-painted pixel art."""
        op = s.op & ~s.glow
        top1 = op & ~shift(s.op, 1, 0)
        m = top1 | (shift(top1, 1, 0) & op) if n > 1 else top1
        tops = np.array([nramp(n_) - 1 - cap_from_top for n_ in s.mats])[np.maximum(s.mat, 0)]
        s.step = np.where(m, np.minimum(np.maximum(tops, s.step), s.step + 1), s.step)

    def rgb(s):
        out = np.zeros((s.S, s.S, 3), np.uint8)
        for k, name in enumerate(s.mats):
            r = np.array(PAL.ramps[name], np.uint8); m = s.mat == k
            out[m] = r[np.clip(s.step[m], 0, len(r) - 1)]
        return out

    def image(s, outline=True):
        a = np.zeros((s.S, s.S, 4), np.uint8); a[..., :3] = s.rgb(); a[..., 3] = np.where(s.op, 255, 0)
        im = Image.fromarray(a, 'RGBA')
        return artkit.outline(im, PAL) if outline else im


def install(sid, rows, S):
    """Write a boss's sheet (15 frames a row, a row per form) into assets/creatures, and its size and box into data/creatures.json."""
    sheet = Image.new('RGBA', (15 * S, len(rows) * S), (0, 0, 0, 0))
    for r, frames in enumerate(rows):
        assert len(frames) == 15, (sid, r, len(frames))
        for f, im in enumerate(frames): sheet.alpha_composite(im, (f * S, r * S))
    sheet.save(os.path.join(PROJ, 'assets', 'creatures', sid + '.png'))
    a = np.array(sheet)[..., 3] > 0; box = None
    for r in range(len(rows)):
        for f in range(6):
            m = a[r * S:(r + 1) * S, f * S:(f + 1) * S]; ys, xs = np.nonzero(m)
            b = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]
            box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
    p = os.path.join(PROJ, 'data', 'creatures.json'); data = json.load(open(p))
    for c in data:
        if c['id'] == sid: c['size'] = S; c['box'] = [int(box[0]), int(box[1]), int(box[2] - box[0]), int(box[3] - box[1])]
    json.dump(data, open(p, 'w'), indent=1)
    return sheet


def check(sid, rows, S):
    """What the tests ask of a sheet: nothing touching a frame's edge, standing on row S - 3, every colour the palette's."""
    pal = {tuple(c) for v in PAL.ramps.values() for c in v}; bad = []
    for r, frames in enumerate(rows):
        for f, im in enumerate(frames):
            a = np.array(im); op = a[..., 3] > 0
            if op[0].any() or op[-1].any() or op[:, 0].any() or op[:, -1].any(): bad.append('r%d f%d touches the edge' % (r, f))
            cs = {tuple(int(x) for x in c) for c in a[op][:, :3]}
            off = [c for c in cs if c not in pal]
            if off: bad.append('r%d f%d colour %s' % (r, f, off[0]))
            if f == 0:
                low = np.nonzero(op.any(axis=1))[0].max()
                if low not in (S - 3, S - 2): bad.append('r%d lowest row %d' % (r, low))
    for b in bad[:8]: print('  !', sid, b)
    return not bad


def preview(rows, path, scale=2, bg=(78, 96, 70)):
    S = rows[0][0].width
    out = Image.new('RGBA', (15 * S, len(rows) * S), bg + (255,))
    for r, frames in enumerate(rows):
        for f, im in enumerate(frames): out.alpha_composite(im, (f * S, r * S))
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST); out.save(path); return out


def strip(path, frames_, scale=2, bg=(78, 96, 70)):
    """A row of frames, larger, on a plain ground: to look at."""
    S = frames_[0].width
    out = Image.new('RGBA', (len(frames_) * S, S), bg + (255,))
    for i, im in enumerate(frames_): out.alpha_composite(im, (i * S, 0))
    out.resize((out.width * scale, out.height * scale), Image.NEAREST).save(path)
