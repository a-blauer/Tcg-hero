"""1.0 boss kit, third try (art101_*.py): hand-shaped forms, cel shaded, dark outlined, needing nothing outside the repo.

What it does differently from the first two tries (art100_kit):
  - a material is a hand-picked ramp of master-palette colours (a list, often taken across several of the palette's ramps so the
    shadows lean blue-violet and the lights lean warm), not one palette ramp;
  - a part is shaded in at most four flat bands; its light comes from its own roundness mixed with the light across the whole body
    (so the body reads as one lit form, not a stack of pillows), and stray single pixels are cleaned out of the bands;
  - the outline is drawn last, one pixel, round the whole silhouette, in each material's own dark (so it reads at game zoom), and a
    part in front of another is edged where it meets it, so the forms stay apart;
  - everything is checked against data/palette.json."""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
RAMPS = json.load(open(os.path.join(PROJ, 'data', 'palette.json')))['ramps']
PALSET = {c.lower() for v in RAMPS.values() for c in v}
L3 = np.array([-0.6, -0.7, 0.55]); L3 /= np.linalg.norm(L3)


def hx(c):
    c = c.lstrip('#'); return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def R(spec):
    """A material ramp: a list of palette colours dark to light, given as '#rrggbb' or 'ramp:step'."""
    out = []
    for c in spec:
        if ':' in c:
            n, i = c.split(':'); c = RAMPS[n][int(i)]
        assert c.lower() in PALSET, c
        out.append(c.lower())
    return out


def shift(m, dy, dx):
    out = np.zeros_like(m); h, w = m.shape
    ys0, ys1 = max(0, dy), min(h, h + dy); xs0, xs1 = max(0, dx), min(w, w + dx)
    out[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]; return out


def chaikin(pts, n=3, closed=True):
    P = [tuple(p) for p in pts]
    for _ in range(n):
        Q = []; m = len(P) if closed else len(P) - 1
        for i in range(m):
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        if not closed: Q = [P[0]] + Q + [P[-1]]
        P = Q
    return P


class Canvas:
    def __init__(s, S):
        s.S = S; s.op = np.zeros((S, S), bool)
        s.ramps = []; s.rid = np.zeros((S, S), int); s.st = np.zeros((S, S), int)
        s.lr = np.zeros((S, S), int); s.ls = np.zeros((S, S), int)      # each pixel's outline colour: a ramp and a step
        s.glow = np.zeros((S, S), bool); s.part = np.zeros((S, S), int); s.np = 0
        yy, xx = np.mgrid[0:S, 0:S]; s.xx = xx + 0.5; s.yy = yy + 0.5
        s.body = None

    def _r(s, ramp):
        ramp = tuple(ramp) if not isinstance(ramp, str) else (ramp,)
        if ramp not in s.ramps: s.ramps.append(ramp)
        return s.ramps.index(ramp)

    # ---- shapes
    def ell(s, cx, cy, rx, ry, ang=0.0):
        ca, sa = math.cos(ang), math.sin(ang); dx, dy = s.xx - cx, s.yy - cy
        u = (dx * ca + dy * sa) / max(rx, 0.1); v = (-dx * sa + dy * ca) / max(ry, 0.1); return u * u + v * v <= 1.0

    def poly(s, pts):
        im = Image.new('L', (s.S, s.S), 0); ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=255)
        return np.array(im) > 0

    def blob(s, pts, n=3): return s.poly(chaikin(pts, n))

    def cap(s, a, b, r0, r1=None):
        r1 = r0 if r1 is None else r1; ax, ay = a; bx, by = b
        px, py = s.xx - ax, s.yy - ay; vx, vy = bx - ax, by - ay; L2 = max(vx * vx + vy * vy, 1e-6)
        t = np.clip((px * vx + py * vy) / L2, 0, 1); return np.hypot(px - t * vx, py - t * vy) <= r0 + (r1 - r0) * t

    def limb(s, pts, rs):
        m = np.zeros((s.S, s.S), bool)
        for i in range(len(pts) - 1): m |= s.cap(pts[i], pts[i + 1], rs[i], rs[i + 1])
        return m

    def tri(s, a, b, c): return s.poly([a, b, c])

    # ---- light
    @staticmethod
    def roundness(mask, flat=0.0):
        d = ndimage.distance_transform_edt(mask); dm = max(1.0, d.max())
        r = np.clip(d / dm / max(1e-3, 1 - flat), 0, 1); return np.sqrt(np.clip(1 - (1 - r) ** 2, 0, 1)) * dm

    def light_of(s, h, amb=0.25, blur=1.2):
        gy, gx = np.gradient(ndimage.gaussian_filter(h, blur))
        n = np.dstack([-gx, -gy, np.ones_like(h) * 1.0]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        return np.clip(amb + (1 - amb) * np.clip(n @ L3, 0, 1), 0, 1)

    def body_light(s, mask, flat=0.25, top=0.25, k=1.4):
        """The light across the whole body, as one rounded form lit from the top left, a little brighter up top."""
        v = s.light_of(s.roundness(mask, flat) * k, 0.2, 2.0)
        ys = np.nonzero(mask)[0]
        if len(ys): v = v + top * (0.5 - (s.yy - ys.min()) / max(1, ys.max() - ys.min()))
        s.body = np.clip(v, 0, 1)

    # ---- painting
    def paint(s, mask, ramp, v=None, steps=None, mix=0.5, flat=0.0, clean=True, edge=True, line=0, glow=False, h=None, amb=0.25, cast=True, k=1.0, pw=1.0):
        """Lay a part: its light (its own roundness mixed with the body's) cut into the given steps of its ramp."""
        mask = mask & np.ones_like(s.op)
        if not mask.any(): return mask
        steps = list(range(len(ramp))) if steps is None else steps
        if v is None:
            own = s.light_of((s.roundness(mask, flat) if h is None else h) * k, amb)
            v = own if s.body is None else (1 - mix) * own + mix * s.body
        elif np.isscalar(v): v = np.full(mask.shape, float(v))
        if pw != 1.0: v = np.clip(v, 0, 1) ** pw
        v = np.where(mask, ndimage.gaussian_filter(np.where(mask, v, 0.0), 0.7) / np.maximum(ndimage.gaussian_filter(mask * 1.0, 0.7), 1e-3), 0)
        kk = np.clip(np.floor(v * len(steps)), 0, len(steps) - 1).astype(int)
        if clean:
            for _ in range(2):
                st = np.stack([shift(kk, 1, 0), shift(kk, -1, 0), shift(kk, 0, 1), shift(kk, 0, -1)])
                ins = mask & shift(mask, 1, 0) & shift(mask, -1, 0) & shift(mask, 0, 1) & shift(mask, 0, -1)
                same = (st == st[0]).all(axis=0) & (st[0] != kk) & ins
                kk = np.where(same, st[0], kk)
        idx = np.array(steps)[kk]
        under = s.op & ~mask
        if edge:                                                     # where it lies over another part: a seam in its own dark
            seam = mask & (shift(under, -1, 0) | shift(under, 0, -1) | shift(under, 1, 0) | shift(under, 0, 1))
            if line is not None: idx = np.where(seam, line, idx)
        if cast:                                                     # its shadow on what it covers, a little down and right
            sh = shift(mask, 2, 1) & under & ~s.glow
            s.st[sh] = np.maximum(0, s.st[sh] - 1)
        r = s._r(ramp); s.rid[mask] = r; s.st[mask] = idx[mask]; s.op |= mask; s.glow[mask] = glow
        s.lr[mask] = r; s.ls[mask] = 0; s.np += 1; s.part[mask] = s.np
        return mask

    def flat(s, mask, ramp, step=0, glow=False, line=None):
        mask = mask & np.ones_like(s.op)
        if not mask.any(): return mask
        if isinstance(ramp, str): ramp = [ramp]
        r = s._r(ramp); s.rid[mask] = r; s.st[mask] = min(step, len(ramp) - 1); s.op |= mask; s.glow[mask] = glow
        if line is not None: s.lr[mask] = s._r(line[0]); s.ls[mask] = line[1]
        else: s.lr[mask] = r; s.ls[mask] = 0
        return mask

    def on(s, mask, ramp):
        """The pixels of mask that are painted in ramp."""
        r = tuple(ramp)
        return mask & s.op & (s.rid == s.ramps.index(r)) if r in s.ramps else np.zeros_like(mask)

    def step(s, mask, n, ramp=None, lo=0, hi=99):
        """Move each pixel of mask (only those on ramp, if given) n steps along its ramp, kept within lo..hi."""
        m = mask & s.op & ~s.glow if ramp is None else s.on(mask, ramp)
        if not m.any(): return
        top = np.array([len(r) - 1 for r in s.ramps])[s.rid]
        s.st = np.where(m, np.clip(s.st + n, np.minimum(lo, top), np.minimum(top, hi)), s.st)

    def set(s, mask, step, ramp=None):
        m = mask & s.op if ramp is None else s.on(mask, ramp)
        top = np.array([len(r) - 1 for r in s.ramps])[s.rid]
        s.st = np.where(m, np.minimum(top, step), s.st)

    def outline(s):
        """One pixel round the silhouette, each pixel in the outline colour of the part it borders."""
        op = s.op; out = ~op & (shift(op, 1, 0) | shift(op, -1, 0) | shift(op, 0, 1) | shift(op, 0, -1))
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = out & shift(op, dy, dx) & ~s.op
            src_r = np.roll(np.roll(s.lr, dy, 0), dx, 1); src_s = np.roll(np.roll(s.ls, dy, 0), dx, 1)
            s.rid[m] = src_r[m]; s.st[m] = src_s[m]; s.op |= m
            s.lr[m] = src_r[m]; s.ls[m] = src_s[m]

    def rgb(s):
        out = np.zeros((s.S, s.S, 3), np.uint8)
        for i, r in enumerate(s.ramps):
            cols = np.array([hx(c) for c in r], np.uint8); m = s.op & (s.rid == i)
            out[m] = cols[np.clip(s.st[m], 0, len(r) - 1)]
        return out

    def image(s, outline=True):
        if outline: s.outline()
        a = np.zeros((s.S, s.S, 4), np.uint8); a[..., :3] = s.rgb(); a[..., 3] = np.where(s.op, 255, 0)
        return Image.fromarray(a, 'RGBA')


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
            ys, xs = np.nonzero(a[r * S:(r + 1) * S, f * S:(f + 1) * S])
            b = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]
            box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
    p = os.path.join(PROJ, 'data', 'creatures.json'); data = json.load(open(p))
    for c in data:
        if c['id'] == sid: c['size'] = S; c['box'] = [int(box[0]), int(box[1]), int(box[2] - box[0]), int(box[3] - box[1])]
    json.dump(data, open(p, 'w'), indent=1)
    return sheet


def check(sid, rows, S):
    """What the tests ask of a sheet: nothing touching a frame's edge, standing on row S - 3, every colour the palette's."""
    pal = {hx(c) for c in PALSET}; bad = []
    for r, frames in enumerate(rows):
        for f, im in enumerate(frames):
            a = np.array(im); op = a[..., 3] > 0
            if op[0].any() or op[-1].any() or op[:, 0].any() or op[:, -1].any(): bad.append('r%d f%d touches the edge' % (r, f))
            off = {tuple(int(x) for x in c) for c in a[op][:, :3]} - pal
            if off: bad.append('r%d f%d colour %s' % (r, f, list(off)[0]))
            if f == 0:
                low = np.nonzero(op.any(axis=1))[0].max()
                if low not in (S - 3, S - 2): bad.append('r%d lowest row %d' % (r, low))
    for b in bad[:8]: print('  !', sid, b)
    return not bad


def sheet_preview(rows, path, scale=2, bg=(78, 96, 70), order=None):
    S = rows[0][0].width; order = order or list(range(15))
    out = Image.new('RGBA', (len(order) * S, len(rows) * S), bg + (255,))
    for r, frames in enumerate(rows):
        for i, f in enumerate(order): out.alpha_composite(frames[f], (i * S, r * S))
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST); out.save(path); return out
