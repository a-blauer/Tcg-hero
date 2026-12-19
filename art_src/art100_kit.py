"""1.0 boss kit: the shared drawing tools for the redrawn bosses (art100_*.py).

The bosses are drawn bigger than before (144 px frames) and shaded as solid forms: every part is a mask with a height field (a dome by
default, from how far each pixel is from the part's edge), lit from the top left, and each pixel takes the step of its part's palette
ramp that its light falls on. On top of that come the things that make a big creature read from across a fight: a darker band where a
part meets the ground or another part, a bright rim on the lit edge, hard specular glints on wet or polished stuff, and parts that glow,
drawn in their brightest steps and lighting what is round them. Every pixel is a colour of the master palette (data/palette.json) and
fully opaque; the outline is the selective one of the rest of the game's creatures (artkit.outline)."""
import os, sys, json, math
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.environ.get('ARTKIT', '/root/artkit'))
import artkit  # noqa: E402

PAL = artkit.Palette(os.path.join(PROJ, 'data', 'palette.json'))
RAMPS = {k: np.array(v, float) for k, v in PAL.ramps.items()}
LIGHT = np.array([-0.52, -0.62, 0.58]); LIGHT /= np.linalg.norm(LIGHT)
HALF = (LIGHT + np.array([0, 0, 1.0])); HALF /= np.linalg.norm(HALF)


def ramp(name): return PAL.ramps[name]


class Frame:
    """One frame being drawn: the colour of each pixel (an index into a ramp) and which part it belongs to."""
    def __init__(s, S):
        s.S = S; s.rgb = np.zeros((S, S, 3), np.uint8); s.op = np.zeros((S, S), bool)
        s.yy, s.xx = np.mgrid[0:S, 0:S].astype(float)

    # ---- shapes (boolean masks)
    def ell(s, cx, cy, rx, ry, ang=0.0):
        ca, sa = math.cos(ang), math.sin(ang); dx, dy = s.xx + 0.5 - cx, s.yy + 0.5 - cy
        u = (dx * ca + dy * sa) / max(rx, 0.1); v = (-dx * sa + dy * ca) / max(ry, 0.1)
        return u * u + v * v <= 1.0

    def poly(s, pts):
        from PIL import ImageDraw
        im = Image.new('L', (s.S, s.S), 0); ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=255)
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

    # ---- shading
    @staticmethod
    def dome(mask, k=1.0, flat=0.0):
        """A height field over a mask: rounded at the edge, flat (up to `flat` of its depth) in the middle."""
        d = ndimage.distance_transform_edt(mask)
        dm = max(d.max(), 1.0); r = np.clip(d / dm, 0, 1)
        r = np.clip(r / max(1e-3, 1.0 - flat), 0, 1)
        return np.sqrt(np.clip(1 - (1 - r) ** 2, 0, 1)) * dm * k

    def light(s, h, mask, amb=0.32, spec=0.0, shine=18.0, top=0.12):
        """How much light each pixel of a part catches, from 0 to 1 (and its specular glint, 0 to 1)."""
        gy, gx = np.gradient(h)
        n = np.dstack([-gx, -gy, np.ones_like(h) * 1.2]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        dif = np.clip(n @ LIGHT, 0, 1)
        ys = np.nonzero(mask)[0]
        y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, 1)
        vert = 1.0 - (s.yy - y0) / max(1.0, y1 - y0)                     # higher up a part is a little lighter (the sky's light)
        v = amb + (1 - amb) * dif + top * (vert - 0.5)
        sp = np.clip(n @ HALF, 0, 1) ** shine * spec
        return np.clip(v, 0, 1), sp

    def light_n(s, nx, ny, nz, amb=0.3, spec=0.0, shine=18.0):
        """Light from normals given directly (a shape whose surface is known, like a dome or a cylinder)."""
        n = np.dstack([nx, ny, nz]); n /= np.maximum(1e-6, np.linalg.norm(n, axis=2, keepdims=True))
        dif = np.clip(n @ LIGHT, 0, 1); sp = np.clip(n @ HALF, 0, 1) ** shine * spec
        return np.clip(amb + (1 - amb) * dif, 0, 1), sp

    def paint(s, mask, name, v, lo=0, hi=None, sp=None, edge_dark=1, steps=None):
        """Lay a part: each pixel takes the step of ramp `name` its light v falls on, between steps lo and hi; a glint (sp > 0.5) takes the
        top step. Its edge against what it is laid over takes a step darker (edge_dark) on the shaded sides, so the parts read apart."""
        r = PAL.ramps[name]; hi = len(r) - 1 if hi is None else min(hi, len(r) - 1); lo = min(lo, hi)
        idx = np.clip(np.floor(lo + v * (hi - lo + 0.999)), lo, hi).astype(int)
        if sp is not None: idx = np.where(sp > 0.5, len(r) - 1, idx)
        if edge_dark:
            under = s.op & ~mask
            for dy, dx in ((1, 0), (0, 1)):                              # what is below or right of the edge: the shaded side
                nb = np.zeros_like(mask); nb[:-dy or None, :-dx or None] = under[dy:, dx:]
                e = mask & nb; idx = np.where(e, np.maximum(lo, idx - edge_dark), idx)
        cols = np.array(r, np.uint8)[idx]
        s.rgb[mask] = cols[mask]; s.op |= mask

    def flat(s, mask, name, step):
        s.rgb[mask] = PAL.ramps[name][min(step, len(PAL.ramps[name]) - 1)]; s.op |= mask

    def shade(s, mask, name, lo=0, hi=None, amb=0.32, spec=0.0, shine=18, k=1.0, flat=0.0, top=0.12, edge_dark=1, h=None):
        if not mask.any(): return
        h = s.dome(mask, k, flat) if h is None else h
        v, sp = s.light(h, mask, amb, spec, shine, top)
        s.paint(mask, name, v, lo, hi, sp if spec else None, edge_dark)

    def image(s, outline=True):
        a = np.zeros((s.S, s.S, 4), np.uint8); a[..., :3] = s.rgb; a[..., 3] = np.where(s.op, 255, 0)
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
