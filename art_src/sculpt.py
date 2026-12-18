"""Creatures as small sculptures.

Each creature is built once, in three dimensions, out of rounded solids: a body, a neck, a head, each leg in its real segments, each
horn at its real angle. The sculpture is then drawn to pixels from whichever side is wanted. Because the side view, the front view,
the back view and the card pictures are all pictures of the same object, they cannot disagree: a ram has two horns from every side,
a spider has eight legs from every side, a stripe that starts on the flank comes out on the back where it should.

Model space: x is forward (the creature faces +x), y is up (the ground is y = 0), z is toward the viewer of the side view.
A view is a turn about the upright axis: turn 0 is the side view facing right, 90 faces the viewer, -90 walks away, 35 is the
three-quarter view the cards use. `tilt` leans the camera down on it.

Shapes:   ball, ell (any ellipsoid, turned any way), limb (a tapering rod with rounded ends), chain (rods joined end to end).
Faces:    eye, line and dot are drawn as crisp pixels on the surface where they sit, only when that surface faces the viewer and
          nothing stands in front of it. That is how a face stays a face at eighteen pixels tall.
Paint:    a shape can be given painters: functions of where a point is on the creature and which way its skin faces there. The belly,
          a saddle, stripes and spots are painted in the creature's own space, so they too agree from every side.
"""
import math, numpy as np
from PIL import Image
from scipy import ndimage
from forge import rgb, shade, ramp, outline_of

TAU = math.pi * 2
LIGHT = np.array([-0.46, 0.74, 0.49]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
BANDS = (.34, .50, .72, .93)               # where one tone of the ramp gives way to the next


def rot_y(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rot_x(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rot_z(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def euler(yaw=0.0, pitch=0.0, roll=0.0):
    """Turn (about up), pitch (nose up, about z) and roll (about forward), in degrees."""
    return rot_y(math.radians(yaw)) @ rot_z(math.radians(pitch)) @ rot_x(math.radians(roll))
def V(*a): return np.array(a, float)
def lerp(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def unit(v): v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v


class Model:
    def __init__(s, pal):
        s.pal = pal; s.prims = []; s.decals = []; s.names = []; s.ramps = []; s.outs = []; s._part = 0; s.floor = None
    def mat(s, key):
        """A color by its palette name ('body', 'belly', 'acc', 'feat', 'pat', 'hoof', 'dark' = body in shadow), or any hex."""
        if key in s.names: return s.names.index(key)
        if key == 'dark': base = shade(rgb(s.pal['body']), -1)
        elif key == 'deep': base = shade(rgb(s.pal['body']), -2)
        elif key == 'hoof': base = rgb(s.pal.get('hoof', '#3a3038'))
        elif key == 'eye': base = rgb(s.pal.get('eye', '#1b1524'))
        elif key in s.pal: base = rgb(s.pal[key])
        else: base = rgb(key)
        s.names.append(key); s.ramps.append(ramp(base, 5)); s.outs.append(outline_of(base)); return len(s.names) - 1
    def part(s): s._part += 1; return s._part
    def ell(s, c, r, mat, rot=None, part=None, paint=None, flat=None, cut=None):
        """cut=(lowest, highest): the shape is sliced off below and above these heights (None for no slice), as a cap is cut from a dome."""
        if np.isscalar(r): r = (r, r, r)
        p = part if part is not None else s.part()
        s.prims.append(dict(c=V(*c), r=V(*r), R=np.eye(3) if rot is None else rot, mat=s.mat(mat), part=p, paint=paint or [], flat=flat, cut=cut)); return p
    def ball(s, c, r, mat, part=None, paint=None): return s.ell(c, r, mat, None, part, paint)
    def box(s, c, half, mat, rot=None, part=None, paint=None):
        """A hewn block: flat faces, square edges. `half` is half its size each way. Stone, crystal and armor are built of these."""
        p = part if part is not None else s.part()
        s.prims.append(dict(c=V(*c), r=V(*half), R=np.eye(3) if rot is None else rot, mat=s.mat(mat), part=p, paint=paint or [], flat=None, cut=None, box=True)); return p
    def limb(s, a, b, r0, r1, mat, part=None, paint=None):
        a, b = V(*a), V(*b); p = part if part is not None else s.part(); L = np.linalg.norm(b - a); n = max(2, int(math.ceil(L / max(.04, min(r0, r1) * .22))) + 1)
        for i in range(n):
            t = i / (n - 1); s.prims.append(dict(c=lerp(a, b, t), r=V(*([r0 + (r1 - r0) * t] * 3)), R=np.eye(3), mat=s.mat(mat), part=p, paint=paint or [], flat=None, thin=True))
        return p
    def chain(s, pts, radii, mat, part=None, paint=None):
        p = part if part is not None else s.part()
        for i in range(len(pts) - 1): s.limb(pts[i], pts[i + 1], radii[i], radii[i + 1], mat, p, paint)
        return p
    def on(s, c, r, d, rot=None, lift=0.0):
        """The point on an ellipsoid's skin in direction d from its middle, and which way the skin faces there: where to set an eye."""
        c = V(*c); r = V(*([r] * 3 if np.isscalar(r) else r)); R = np.eye(3) if rot is None else rot; dl = R.T @ unit(d); t = 1.0 / math.sqrt(float(np.sum((dl / r) ** 2)))
        pl = dl * t; nl = unit(pl / (r * r)); return c + R @ pl + (R @ nl) * lift, R @ nl
    # ---- things drawn on the surface
    def eye(s, pos, n, r=.5, style='dot'): s.decals.append(dict(kind='eye', pos=V(*pos), n=unit(n), r=r, style=style))
    def line(s, a, b, n, col='ink', w=1): s.decals.append(dict(kind='line', pos=V(*a), b=V(*b), n=unit(n), col=col, w=w))
    def dot(s, pos, n, col='ink', r=0.0): s.decals.append(dict(kind='dot', pos=V(*pos), n=unit(n), col=col, r=r))


# ------------------------------------------------------------------ painters: f(P, N, m) -> material index per point, -1 to leave it
def belly(mat='belly', below=-.25, front=None):
    """The underside: wherever the skin faces the ground. `front` also takes in what faces forward below a height (a chest)."""
    def f(P, N, m):
        sel = N[:, 1] < below
        if front is not None: sel |= (N[:, 0] > .35) & (P[:, 1] < front)
        return np.where(sel, m.mat(mat), -1)
    return f
def where(cond, mat):
    """Anywhere `cond(P, N)` holds."""
    def f(P, N, m): return np.where(cond(P, N), m.mat(mat), -1)
    return f
def stripes(mat='pat', every=1.6, width=.5, axis=0, top=-.1):
    def f(P, N, m): return np.where((np.mod(P[:, axis] + P[:, 1] * .25, every) < every * width * .5 + np.abs(P[:, 2]) * 0) & (N[:, 1] > top), m.mat(mat), -1)
    return f
def spots(mat='pat', every=1.5, size=.42, top=0.0, seed=0):
    def f(P, N, m):
        g = np.floor(P / every); h = np.sin(g[:, 0] * 127.1 + g[:, 1] * 311.7 + g[:, 2] * 74.7 + seed) * 43758.5453; h = h - np.floor(h)
        c = (g + .5 + (h[:, None] - .5) * .5) * every; d = np.linalg.norm(P - c, axis=1)
        return np.where((d < every * size * (.6 + h * .5)) & (N[:, 1] > top) & (h > .25), m.mat(mat), -1)
    return f
def saddle(mat='pat', x0=-1.0, x1=1.0, top=.25):
    def f(P, N, m): return np.where((P[:, 0] > x0) & (P[:, 0] < x1) & (N[:, 1] > top), m.mat(mat), -1)
    return f
def below_y(y, mat):
    def f(P, N, m): return np.where(P[:, 1] < y, m.mat(mat), -1)
    return f


# ------------------------------------------------------------------ drawing
def render(m, W, H, scale, turn=0.0, tilt=0.0, origin=None, lod=0, shut=False):
    """Draw the sculpture. `scale` is pixels per unit, `origin` the pixel where the model's (0, 0, 0) stands (default: centre, 3.5 px
    above the bottom). Returns the picture and what was learnt in drawing it: info['eye'] is where the eye came out (or None)."""
    ox, oy = origin if origin is not None else (W / 2.0, H - 3.5)
    Rv = rot_x(math.radians(tilt)) @ rot_y(math.radians(-turn))
    zb = np.full((H, W), -1e9); mat = np.full((H, W), -1, np.int32); part = np.zeros((H, W), np.int32); nrm = np.zeros((H, W, 3)); pos = np.zeros((H, W, 3))
    minr = .55 / scale
    for pr in m.prims:
        r = np.maximum(pr['r'], minr if pr.get('thin') else minr * .8); c = Rv @ pr['c']; Rt = Rv @ pr['R']
        S = Rt @ np.diag(r * r) @ Rt.T; A = Rt @ np.diag(1.0 / (r * r)) @ Rt.T
        ex, ey = math.sqrt(max(S[0, 0], 1e-9)), math.sqrt(max(S[1, 1], 1e-9))
        if pr.get('box'): ex, ey = float(np.abs(Rt[0]) @ r), float(np.abs(Rt[1]) @ r)
        x0 = max(0, int(math.floor(ox + (c[0] - ex) * scale))); x1 = min(W, int(math.ceil(ox + (c[0] + ex) * scale)) + 1)
        y0 = max(0, int(math.floor(oy - (c[1] + ey) * scale))); y1 = min(H, int(math.ceil(oy - (c[1] - ey) * scale)) + 1)
        if x0 >= x1 or y0 >= y1: continue
        px, py = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); dx = (px + .5 - ox) / scale - c[0]; dy = (oy - (py + .5)) / scale - c[1]
        if pr.get('box'):                                                    # a block: where the line of sight leaves each pair of faces, nearest the viewer
            tn = np.full(dx.shape, 1e9); tf = np.full(dx.shape, -1e9); ax = np.zeros(dx.shape, np.int32); miss = np.zeros(dx.shape, bool)
            for i in range(3):
                a_ = Rt[0, i] * dx + Rt[1, i] * dy; b_ = Rt[2, i]
                if abs(b_) < 1e-6: miss |= np.abs(a_) > r[i]; continue
                t1 = (-r[i] - a_) / b_; t2 = (r[i] - a_) / b_; hi_t = np.maximum(t1, t2); lo_t = np.minimum(t1, t2)
                upd = hi_t < tn; ax = np.where(upd, i, ax); tn = np.minimum(tn, hi_t); tf = np.maximum(tf, lo_t)
            hit = (tn >= tf) & ~miss
            if not hit.any(): continue
            dz = np.where(hit, tn, 0.0); z = c[2] + dz; win = hit & (z > zb[y0:y1, x0:x1])
            if not win.any(): continue
            n = np.zeros(dx.shape + (3,))
            for i in range(3): n[ax == i] = Rt[:, i] * (1.0 if Rt[2, i] >= 0 else -1.0)
        else:
            qa = A[2, 2]; qb = 2 * (A[0, 2] * dx + A[1, 2] * dy); qc = A[0, 0] * dx * dx + 2 * A[0, 1] * dx * dy + A[1, 1] * dy * dy - 1
            disc = qb * qb - 4 * qa * qc; hit = disc >= 0
            if not hit.any(): continue
            dz = (-qb + np.sqrt(np.where(hit, disc, 0))) / (2 * qa); z = c[2] + dz
            win = hit & (z > zb[y0:y1, x0:x1])
            if not win.any(): continue
            d3 = np.stack([dx, dy, dz], -1); n = d3 @ A.T; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        ys, xs = py[win], px[win]; zw = z[win]; nw = n[win]
        Pm = (np.stack([dx + c[0], dy + c[1], z], -1)[win]) @ Rv; Nm = n[win] @ Rv                             # back into the creature's own space
        ct = pr.get('cut'); lo = ct[0] if ct and ct[0] is not None else m.floor; hi_ = ct[1] if ct else None
        if lo is not None or hi_ is not None:                                # what would lie under the ground, or past a slice, is not there
            keep = np.ones(len(ys), bool)
            if lo is not None: keep &= Pm[:, 1] >= lo
            if hi_ is not None: keep &= Pm[:, 1] <= hi_
            ys, xs, Pm, Nm = ys[keep], xs[keep], Pm[keep], Nm[keep]; win = None
        if win is None: zw, nw = zw[keep], nw[keep]
        zb[ys, xs] = zw; nrm[ys, xs] = nw; part[ys, xs] = pr['part']; pos[ys, xs] = Pm
        mi = np.full(len(ys), pr['mat'])
        for f in pr['paint']:
            o = f(Pm, Nm, m); mi = np.where(o >= 0, o, mi)
        mat[ys, xs] = mi
    filled = mat >= 0
    # ---- light and shade, in a few flat tones
    Nw = nrm @ Rv                                                            # the skin's facing in the creature's own space
    lit = .30 + .70 * np.clip(nrm @ LIGHT, 0, 1)
    if lod: lit = lit + (np.sin(pos[..., 0] * 9.1 + pos[..., 1] * 13.7 + pos[..., 2] * 7.3) * .5 + np.sin(pos[..., 0] * 23.0 - pos[..., 1] * 17.0) * .5) * .035       # a little break-up along the edge of each tone
    idx = np.zeros((H, W), np.int32)
    if lod:
        for t in BANDS: idx += (lit >= t)
        idx[filled & (Nw[..., 1] < -.55)] -= 1                               # what faces the ground is in its own shade
    else:                                                                    # small in the world: three clean tones, or it turns to mud
        idx += 1 + (lit >= .43) + (lit >= .84); idx[filled & (Nw[..., 1] < -.8)] -= 1
    gap = .9 if not lod else .35                                             # one form standing in front of another throws a line of shade on it
    line = np.zeros((H, W), bool)
    for dy_, dx_ in ((-1, 0), (0, -1), (1, 0), (0, 1)):
        nz = np.roll(zb, (dy_, dx_), (0, 1)); npart = np.roll(part, (dy_, dx_), (0, 1)); nf = np.roll(filled, (dy_, dx_), (0, 1))
        e = filled & nf & (npart != part) & (nz > zb + gap)
        if dy_ == -1: e[0, :] = False
        if dy_ == 1: e[-1, :] = False
        if dx_ == -1: e[:, 0] = False
        if dx_ == 1: e[:, -1] = False
        if (dy_, dx_) in ((-1, 0), (0, -1)): idx[e] -= 1                      # cast shade falls down and to the right
        if lod: line |= e & (nz > zb + gap * 2.2)
    # the lit and the dark edge of the whole silhouette, as the rest of the game's art has them
    up = np.roll(filled, 1, 0); up[0, :] = False; lf = np.roll(filled, 1, 1); lf[:, 0] = False
    dn = np.roll(filled, -1, 0); dn[-1, :] = False; rt = np.roll(filled, -1, 1); rt[:, -1] = False
    idx[filled & (~up | ~lf) & dn & rt & (lit < .9)] += 1; idx[filled & (~dn | ~rt) & up & lf] -= 1
    idx = np.clip(idx, 0, 4)
    out = np.zeros((H, W, 4), np.uint8)
    for mi_ in range(len(m.ramps)):
        sel = mat == mi_
        if sel.any(): out[sel, :3] = np.array(m.ramps[mi_], np.uint8)[idx[sel]]; out[sel, 3] = 255
    outs = np.array(m.outs, np.uint8)
    if lod and line.any(): out[line, :3] = outs[mat[line]]
    # ---- faces: eyes, mouths, nostrils, as pixels on the surface
    info = dict(eye=None); ink = lambda y, x: tuple(int(v) for v in outs[mat[y, x]])
    def seen(d, tol=.45):
        p = Rv @ d['pos']; n = Rv @ d['n']; x = int(math.floor(ox + p[0] * scale)); y = int(math.floor(oy - p[1] * scale))
        ok = n[2] > .1 and 0 <= x < W and 0 <= y < H and filled[y, x] and zb[y, x] <= p[2] + tol + .35 / scale
        return ok, x, y, n
    eyec = rgb(m.pal.get('eye', '#1b1524')); glow = m.pal.get('glow'); eyes = []
    for d in m.decals:
        ok, x, y, n = seen(d)
        if not ok: continue
        if d['kind'] == 'eye':
            sz = max(1, int(round(d['r'] * scale * 1.25))); w = max(1, int(round(sz * min(1.0, .35 + n[2])))); h = sz if sz < 3 else sz + (1 if d['style'] in ('big', 'round') else 0)
            x0 = x - w // 2; y0 = y - h // 2; col = rgb(glow) if (glow and d['style'] != 'plain') else ((250, 214, 90) if d['style'] in ('slit', 'ring') else eyec)
            if shut:
                for i in range(w + (1 if w > 1 else 0)):
                    if 0 <= y0 + h - 1 < H and 0 <= x0 + i < W and filled[y0 + h - 1, x0 + i]: out[y0 + h - 1, x0 + i, :3] = eyec
                continue
            for i in range(w):
                for j in range(h):
                    if w >= 4 and h >= 4:
                        u = (i + .5 - w / 2.0) / (w / 2.0); v_ = (j + .5 - h / 2.0) / (h / 2.0)
                        if u * u + v_ * v_ > 1.08: continue
                    elif w >= 3 and h >= 3 and i in (0, w - 1) and j in (0, h - 1): continue
                    if 0 <= y0 + j < H and 0 <= x0 + i < W and filled[y0 + j, x0 + i]: out[y0 + j, x0 + i, :3] = col
            if d['style'] == 'ring' and not glow:                              # a bright iris round a dark pupil: an owl's eye
                pw = max(1, w // 2); ph_ = max(1, h // 2)
                for i in range(pw):
                    for j in range(ph_):
                        yy, xx = y0 + (h - ph_) // 2 + j, x0 + (w - pw) // 2 + i
                        if 0 <= yy < H and 0 <= xx < W: out[yy, xx, :3] = eyec
                if sz >= 3: out[max(0, y0 + (h - ph_) // 2), min(W - 1, x0 + (w - pw) // 2), :3] = (252, 250, 240)
                eyes.append((x0 + w / 2.0, y0 + h / 2.0)); continue
            if d['style'] == 'slit' and w >= 2:
                for j in range(h):
                    if 0 <= y0 + j < H: out[y0 + j, min(W - 1, x0 + w // 2), :3] = eyec
            elif not glow or d['style'] == 'plain':
                hl = max(1, sz // 3)
                if sz >= 2:
                    for i in range(hl):
                        for j in range(hl):
                            yy, xx = y0 + (1 if h >= 4 else 0) + j, x0 + (1 if w >= 4 else 0) + i
                            if 0 <= yy < H and 0 <= xx < W: out[yy, xx, :3] = (252, 250, 240)
                if sz >= 3 and w >= 3: out[min(H - 1, y0 + h - 2), min(W - 1, x0 + w - 2), :3] = shade(col, 2)
                if w >= 4:                                                    # the lid's shade over it
                    for i in range(1, w - 1):
                        if 0 <= y0 - 1 < H and filled[y0 - 1, x0 + i]: out[y0 - 1, x0 + i, :3] = ink(y0 - 1, x0 + i)
            if d['style'] == 'angry' and sz >= 2:
                for i in range(w + 2):
                    yy = y0 - 1 - (i if n[0] < 0 else (w + 1 - i)) // 2; xx = x0 - 1 + i
                    if 0 <= yy < H and 0 <= xx < W and filled[yy, xx]: out[yy, xx, :3] = eyec
            eyes.append((x0 + w / 2.0, y0 + h / 2.0))
        elif d['kind'] == 'dot':
            rr = max(0, int(round(d['r'] * scale)));
            for i in range(-rr, rr + 1):
                for j in range(-rr, rr + 1):
                    if 0 <= y + j < H and 0 <= x + i < W and filled[y + j, x + i] and i * i + j * j <= rr * rr + .5: out[y + j, x + i, :3] = ink(y + j, x + i) if d['col'] == 'ink' else rgb(d['col'])
        elif d['kind'] == 'line':
            d2 = dict(d); d2['pos'] = d['b']; ok2, xb, yb, _ = seen(d2)
            if not ok2: continue
            steps = max(abs(xb - x), abs(yb - y), 1)
            for i in range(steps + 1):
                xx = int(round(x + (xb - x) * i / steps)); yy = int(round(y + (yb - y) * i / steps))
                for q in range(d['w'] if lod else 1):
                    if 0 <= yy + q < H and 0 <= xx < W and filled[yy + q, xx]: out[yy + q, xx, :3] = ink(yy + q, xx) if d['col'] == 'ink' else rgb(d['col'])
    if eyes: info['eye'] = (sum(e[0] for e in eyes) / len(eyes), sum(e[1] for e in eyes) / len(eyes))
    # ---- the line round the whole of it
    res = out.copy()
    for dy_, dx_ in ((-1, 0), (0, -1), (1, 0), (0, 1)):
        nf = np.roll(filled, (dy_, dx_), (0, 1)); nm = np.roll(mat, (dy_, dx_), (0, 1))
        if dy_ == -1: nf[-1, :] = False
        if dy_ == 1: nf[0, :] = False
        if dx_ == -1: nf[:, -1] = False
        if dx_ == 1: nf[:, 0] = False
        e = (~filled) & nf & (res[..., 3] == 0)
        res[e, :3] = outs[nm[e]]; res[e, 3] = 255
    # nothing may float: only the creature itself is kept
    lab, k = ndimage.label(res[..., 3] > 0, structure=np.ones((3, 3)))
    if k > 1:
        szs = ndimage.sum(res[..., 3] > 0, lab, range(1, k + 1)); keep = int(np.argmax(szs)) + 1; info['lost'] = float(szs.sum() - szs.max()) / float(szs.sum()); res[lab != keep] = 0
    return Image.fromarray(res, 'RGBA'), info


# ------------------------------------------------------------------ the pose a creature is asked to take
class Pose:
    """t: where it is in its stride (0..1), or None when standing. breath: 0 or 1, the two beats of standing still.
    lunge: -1 drawn right back to strike .. +1 at full stretch. hurt: flinching. lod: 1 when drawn large for a card (fine detail on).
    horn: how much larger than life this form's horns are. crest: an elemental form's growth along its back, or None.
    pattern: a marked form's markings ('stripes', 'spots', 'saddle'), or None."""
    def __init__(s, t=None, breath=0, lunge=0.0, hurt=False, lod=0, horn=1.0, crest=None, pattern=None, v=0):
        s.t = t; s.breath = breath; s.lunge = lunge; s.hurt = hurt; s.lod = lod; s.horn = horn; s.crest = crest; s.pattern = pattern; s.v = v
    def step(s, phase, stride, lift):
        """How far forward and how high a foot is, for a leg `phase` of a stride out of step with the first."""
        if s.t is None: return 0.0, 0.0
        a = (s.t + phase) * TAU; return stride * math.cos(a), max(0.0, math.sin(a)) * lift
    @property
    def bob(s): return (abs(math.sin(s.t * TAU)) * .5 if s.t is not None else s.breath * .5)


def ik(a, b, l1, l2, bend):
    """The joint between a and b for two bones of length l1 and l2, bent forward (bend +1) or back (-1) in the plane of the stride."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = max(1e-6, np.linalg.norm(d[:2])); L = min(L, (l1 + l2) * .999)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0.0, l1 * l1 - x * x)); u = d[:2] / max(1e-6, np.linalg.norm(d[:2])); nrm_ = np.array([-u[1], u[0]])
    if nrm_[0] * bend < 0: nrm_ = -nrm_
    j = a[:2] + u * x + nrm_ * h; return V(j[0], j[1], a[2] + (b[2] - a[2]) * (l1 / (l1 + l2)))

def _foot(m, f, fr, mat, pt):
    """A hoof is a small block under the leg; a paw reaches forward of it."""
    if mat == 'hoof': m.ell(f + V(fr * .15, fr * .62, 0), (fr * .95, fr * .7, fr * .9), mat, part=pt)
    else: m.ell(f + V(fr * .35, fr * .6, 0), (fr * 1.25, fr * .62, fr * .95), mat, part=pt)

def foreleg(m, p, shoulder, foot, r, mat, phase, stride=1.0, lift=.6, foot_mat=None, foot_r=None, toes=0, part=None, paint=None):
    """A front leg as it is built: shoulder, elbow pointing back, wrist, and a paw or hoof set forward of the wrist."""
    sx, sy = p.step(phase, stride, lift); f = V(foot[0] + sx, foot[1] + sy, foot[2]); s_ = V(*shoulder); L = np.linalg.norm((f - s_)[:2]) + .001
    wrist = f + V(-.03 * L, .16 * L + sy * .3, 0); d_ = np.linalg.norm((wrist - s_)[:2]); elbow = ik(s_, wrist, d_ * .545, d_ * .49, -1)      # nearly straight when it stands; it folds as the foot lifts
    pt = m.limb(s_, elbow, r * 1.25, r * .95, mat, part, paint); m.limb(elbow, wrist, r * .95, r * .72, mat, pt, paint); fr = foot_r or r * .85
    m.limb(wrist, f + V(0, fr * .55, 0), r * .72, fr * .8, mat, pt, paint); _foot(m, f, fr, foot_mat or mat, pt)
    if toes and p.lod:
        for i in range(toes): m.limb(f + V(fr * 1.2, fr * .35, (i - (toes - 1) / 2.0) * fr * .6), f + V(fr * 1.75, fr * .12, (i - (toes - 1) / 2.0) * fr * .7), fr * .2, fr * .08, 'acc', pt)
    return pt

def hindleg(m, p, hip, foot, r, mat, phase, stride=1.0, lift=.6, foot_mat=None, foot_r=None, toes=0, part=None, paint=None, thigh=1.6, hock=.36):
    """A hind leg as it is built: a heavy thigh, the knee forward, the hock back and high, then the long foot down to the toes."""
    sx, sy = p.step(phase, stride, lift); f = V(foot[0] + sx, foot[1] + sy, foot[2]); h_ = V(*hip); L = np.linalg.norm((f - h_)[:2]) + .001
    hk_ = hock; hock = f + V(-.13 * L * (hk_ / .36) - (.06 * L if hk_ < .2 else 0), hk_ * L + sy * .25, 0); d_ = np.linalg.norm((hock - h_)[:2]); knee = ik(h_, hock, d_ * .57, d_ * .5, 1)
    pt = m.limb(h_, knee, r * thigh, r * 1.05, mat, part, paint); m.limb(knee, hock, r * 1.0, r * .68, mat, pt, paint); fr = foot_r or r * .85
    m.limb(hock, f + V(0, fr * .55, 0), r * .68, fr * .78, mat, pt, paint); _foot(m, f, fr, foot_mat or mat, pt)
    if toes and p.lod:
        for i in range(toes): m.limb(f + V(fr * 1.2, fr * .35, (i - (toes - 1) / 2.0) * fr * .6), f + V(fr * 1.8, fr * .12, (i - (toes - 1) / 2.0) * fr * .7), fr * .2, fr * .08, 'acc', pt)
    return pt

def crest(m, p, pts, size=1.0):
    """An elemental form's growth along the spine: flame-spikes, ice crystals, storm fins or moss. `pts` is the line of the back."""
    if not p.crest: return
    k = p.crest; n = len(pts)
    for i, q in enumerate(pts):
        q = V(*q); t = math.sin((i + .5) / n * math.pi) * .5 + .6
        if k == 'spikes': m.limb(q - V(0, .2, 0), q + V(-.35, 1.5 * t, 0) * size, .42 * size, .08, 'feat')
        elif k == 'crystal': m.ell(q + V(0, .7 * t * size, 0), (.38 * size, 1.1 * t * size, .38 * size), 'feat', euler(0, (i % 3 - 1) * 16, (i % 2) * 20 - 10))
        elif k == 'fins': m.ell(q + V(-.1, .7 * t * size, 0), (.75 * size, 1.0 * t * size, .12 * size), 'feat', euler(0, -18, 0))
        elif k == 'moss': m.ell(q + V(0, .12, 0), (.8 * size, .42 * size, .8 * size), 'feat')


def marks(p, **kw):
    """The painters for a marked form's markings, to add to a body's own: stripes, spots or a saddle, as this form has them."""
    if p.pattern == 'stripes': return [stripes(**{k: v for k, v in kw.items() if k in ('every', 'width', 'top')})]
    if p.pattern == 'spots': return [spots(**{k: v for k, v in kw.items() if k in ('every', 'size', 'top')})]
    if p.pattern == 'saddle': return [saddle(x0=kw.get('x0', -3.0), x1=kw.get('x1', 3.0))]
    return []


def wing(m, root, tip, width, mat, face=(0, 0, 1), thick=.4, part=None, paint=None, belly_at=.56):
    """A wing, a tail feather or a fin, laid from its ROOT, where it joins the body, out to its TIP. The root comes first, always:
    an insect's wings are rooted on top of its thorax and trail back over the abdomen; a bird's are rooted at the shoulder and fold
    back along the flank toward the tail. `face` is the way its flat side looks; `width` is how broad it is at its broadest, which
    falls past the middle, toward the tip."""
    root, tip = V(*root), V(*tip); d = tip - root; L = float(np.linalg.norm(d)); x = d / L; n = V(*face) - x * float(np.dot(V(*face), x)); n = unit(n); w = np.cross(n, x)
    return m.ell(root + d * belly_at, (L * .56, thick, width * .5), mat, np.stack([x, n, w], 1), part=part, paint=paint)
