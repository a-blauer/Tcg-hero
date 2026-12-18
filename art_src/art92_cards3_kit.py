# 0.92.0 (cards3): the card-art kit for the Drylands' creature cards (region 3: Sunscar Dunes, Stormcrag Steppe, Bone Barrens).
# A card picture is a small illustration: a creature posed in its scene, in a three-quarter view, under one key light and one rim.
# The creature is built in three dimensions out of rounded solids (balls, ellipsoids, blocks, tubes of balls), posed, and cast to
# pixels from the camera its brief asks for, so a leg count, a left-right pair or a foreshortened foreleg is right from any angle.
# The cast gives each pixel a material and a light value; the kit's render cuts that into a few clean tones of the material's
# palette ramp (no dither, small patches merged), lines are drawn where a nearer part overlaps a farther one, a rim light runs along
# the edge that faces the back light, and the 1 px selective outline closes it. Backgrounds are painted flat in palette colours
# (bands, ridges, lobes) by the Bg painter. Everything that ends in a picture is a palette colour (CARD_SPEC.md 1).
import math, os, json
import numpy as np
from PIL import Image
from scipy import ndimage
from art92_cr3_rig import (PAL, P, Canvas, compose, deorphan, tidy, inner_col, luma, grow, shrink, ellipse_mask, poly_mask,
                           rect_mask, line_pts, curve_pts, report, report_line, sheet, cuts, ramp_len, bez)
from art92_cr3_rig import outline as rig_outline

PREVIEW = os.environ.get('PREVIEW_CARDS3', '/tmp/peek_cards3/sheets')
os.makedirs(PREVIEW, exist_ok=True)
MW, MH = 134, 104                      # the master picture: the Epic window; Common to Rare show its middle 124 x 100 at (5, 2)
CROP = (5, 2)
ROW_Y = (0, 100, 200, 300, 404)        # CARD_SPEC.md 1: rows stacked top to bottom
ROW_SIZE = ((124, 100), (124, 100), (124, 100), (134, 104), (134, 224))
MYTHIC_OY = 22                         # the master sits 22 px down in the Mythic full art
EXT_H = None                           # set while a Mythic row is painted: how far below the master's top the picture runs


# ================================================================== colour
def C(name, step):
    """A palette colour by ramp and step (negative steps count from the light end)."""
    return tuple(int(v) for v in PAL.col(name, step))


_STEP = {}


def step_of(rgb):
    k = tuple(int(v) for v in rgb[:3])
    if k not in _STEP: _STEP[k] = PAL.step_of(k)
    return _STEP[k]


def shade(rgb, k):
    """The colour k steps darker (negative: lighter) along its own ramp; a colour off the palette is returned as it is."""
    st = step_of(rgb)
    if st is None: return tuple(int(v) for v in rgb[:3])
    r = PAL.ramp(st[0]); return tuple(int(v) for v in r[max(0, min(len(r) - 1, st[1] - k))])


def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v


def rotX(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rotY(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rotZ(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Model space: x forward, y up, z out of the creature's right side. yaw turns it about the up axis (heading), pitch raises
    the nose (about z), roll banks it (about x). Degrees."""
    return rotY(yaw) @ rotZ(pitch) @ rotX(roll)


def heading(deg):
    """The yaw that points a creature's nose along a screen heading: 0 = right in profile, 45 = right and toward us (three-quarter),
    90 = straight at us, 135 = left and toward us, 180 = left in profile (the camera looks down -z from +z)."""
    return -float(deg)


def V(*a): return np.array(a, float)


def lerp(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def path(pts, n=None, smooth=True):
    """Points along a 3D path through the control points (Catmull-Rom when smooth), about one per half unit."""
    pts = [np.asarray(p, float) for p in pts]
    if len(pts) == 2 or not smooth:
        out = []
        for a, b in zip(pts[:-1], pts[1:]):
            m = max(2, int(np.linalg.norm(b - a) * 2.2) + 1) if n is None else n
            out += [lerp(a, b, t) for t in np.linspace(0, 1, m)][:-1]
        return out + [pts[-1]]
    P_ = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]; out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        m = max(2, int(np.linalg.norm(p2 - p1) * 2.2) + 1) if n is None else n
        for t in np.linspace(0, 1, m)[:-1]:
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1]); return out


# ================================================================== the sculpture
class Sculpt:
    """Rounded solids in model space, then placed in the world. Units: about one card pixel at the camera's scale 1."""
    def __init__(s):
        s.P = []; s.D = []; s.L3 = []; s.np = 0

    def part(s):
        s.np += 1; return s.np

    def _add(s, d, part, paint, dl, tag):
        d.update(part=part if part is not None else s.part(), paint=paint or [], dl=dl, tag=tag, A=np.eye(3), t=np.zeros(3))
        s.P.append(d); return d['part']

    def ell(s, c, r, mat, R=None, part=None, paint=None, dl=0.0, clip=None, tag=None):
        """An ellipsoid: centre c, radii r (one number or three), turned by R. clip: (normal, offset) in model space: only the part
        where p . normal <= offset is kept (a dome cut flat underneath)."""
        r = (r, r, r) if np.isscalar(r) else r
        return s._add(dict(k='e', c=V(*c), r=V(*r), R=np.eye(3) if R is None else np.asarray(R, float), mat=mat,
                           clip=None if clip is None else (unit(clip[0]), float(clip[1]))), part, paint, dl, tag)

    def ball(s, c, r, mat, part=None, paint=None, dl=0.0, tag=None):
        return s.ell(c, r, mat, None, part, paint, dl, None, tag)

    def box(s, c, half, mat, R=None, part=None, paint=None, dl=0.0, tag=None):
        """A hewn block: flat faces, square edges (stone, armour, wood)."""
        return s._add(dict(k='b', c=V(*c), r=V(*half), R=np.eye(3) if R is None else np.asarray(R, float), mat=mat, clip=None), part, paint, dl, tag)

    def tube(s, pts, radii, mat, part=None, paint=None, dl=0.0, smooth=True, tag=None, dens=0.42):
        """A limb, neck or tail: balls along a path through `pts`, radius interpolated through `radii` (one per control point)."""
        p = part if part is not None else s.part()
        pts = [V(*q) for q in pts]; radii = list(radii) if not np.isscalar(radii) else [radii] * len(pts)
        if len(radii) != len(pts): radii = list(np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(radii)), radii))
        seg = [0.0]
        for a, b in zip(pts[:-1], pts[1:]): seg.append(seg[-1] + np.linalg.norm(b - a))
        Ltot = max(1e-6, seg[-1]); pp = path(pts, smooth=smooth)
        acc = [0.0]
        for a, b in zip(pp[:-1], pp[1:]): acc.append(acc[-1] + np.linalg.norm(b - a))
        Lp = max(1e-6, acc[-1]); last = None
        for q, d in zip(pp, acc):
            u = d / Lp * Ltot; r = float(np.interp(u, seg, radii))
            if last is not None and np.linalg.norm(q - last) < max(0.18, r * dens) and d < Lp: continue
            s.ball(q, max(0.3, r), mat, p, paint, dl, tag); last = q
        return p

    def cone(s, a, b, r0, r1=0.2, mat='body', part=None, paint=None, dl=0.0, tag=None):
        return s.tube([a, b], [r0, r1], mat, part, paint, dl, False, tag, dens=0.3)

    def eye(s, at, stamp, nrm=None, tag=None):
        """A face detail fixed to a point on the surface: `stamp` is [(dx, dy, rgb), ...] drawn in screen pixels round where the point
        falls, only if the point is not hidden behind something nearer."""
        s.D.append(dict(at=V(*at), stamp=stamp, A=np.eye(3), t=np.zeros(3), tag=tag))

    def line(s, pts, col, w=1, tag=None):
        """A thin part (a whisker, an antenna, a sting's needle, a strap): its own 1 px line, drawn after the outline, hidden where a
        nearer surface covers it. col: an rgb or a list of rgbs along the line."""
        s.L3.append(dict(pts=[V(*q) for q in pts], col=col, w=w, A=np.eye(3), t=np.zeros(3), tag=tag))

    def group(s):
        return (len(s.P), len(s.D), len(s.L3))

    def xform(s, R, T=(0, 0, 0), since=(0, 0, 0)):
        """Move everything added since `since` (from group()): p -> R p + T."""
        R = np.asarray(R, float); T = V(*T)
        for d in s.P[since[0]:]:
            d['c'] = R @ d['c'] + T; d['R'] = R @ d['R']; d['A'] = R @ d['A']; d['t'] = R @ d['t'] + T
            if d.get('clip') is not None:
                n, o = d['clip']; d['clip'] = (R @ n, o + float((R @ n) @ T))
        for d in s.D[since[1]:]: d['at'] = R @ d['at'] + T; d['A'] = R @ d['A']; d['t'] = R @ d['t'] + T
        for d in s.L3[since[2]:]: d['pts'] = [R @ q + T for q in d['pts']]

    def freeze(s):
        """What is built so far is the creature's own model space: painters see coordinates from here on."""
        for d in s.P: d['A'] = np.eye(3); d['t'] = np.zeros(3)
        for d in s.D: d['A'] = np.eye(3); d['t'] = np.zeros(3)


class Cam:
    """A camera looking at `at` from heading `yaw` (0 = from the front of the scene, +z) and `pitch` (positive looks down on it,
    negative looks up from below), `dist` away; `scale` pixels per unit at the target, `at` drawn at screen (sx, sy).
    persp=False gives a parallel view."""
    def __init__(s, at, scale=1.0, sx=67, sy=52, pitch=0.0, yaw=0.0, dist=160.0, persp=True):
        s.at = V(*at); s.scale = float(scale); s.sx = sx; s.sy = sy; s.dist = float(dist); s.persp = persp
        Rc = rotY(yaw) @ rotX(-pitch)
        s.f = Rc @ V(0, 0, -1); s.r = Rc @ V(1, 0, 0); s.u = Rc @ V(0, 1, 0)
        s.eye = s.at - s.f * s.dist; s.F = s.scale * s.dist

    def rays(s, W, H):
        yy, xx = np.mgrid[0:H, 0:W]; dx = (xx + 0.5 - s.sx); dy = (yy + 0.5 - s.sy)
        if s.persp:
            D = s.f[None, None, :] * s.F + dx[..., None] * s.r[None, None, :] - dy[..., None] * s.u[None, None, :]
            D = D / np.linalg.norm(D, axis=-1, keepdims=True); O = np.broadcast_to(s.eye, D.shape)
        else:
            O = s.eye[None, None, :] + (dx[..., None] * s.r - dy[..., None] * s.u) / s.scale
            D = np.broadcast_to(s.f, O.shape)
        return np.ascontiguousarray(O, float), np.ascontiguousarray(D, float)

    def project(s, p):
        """World point -> (screen x, screen y, depth along the view)."""
        p = np.asarray(p, float); q = p - s.eye; z = float(q @ s.f)
        if s.persp:
            k = s.F / max(1e-6, z); return s.sx + float(q @ s.r) * k, s.sy - float(q @ s.u) * k, z
        q = p - s.at; return s.sx + float(q @ s.r) * s.scale, s.sy - float(q @ s.u) * s.scale, z

    def horizon(s):
        """The screen row of the horizon (where the ground plane meets the sky), for painting the background to match."""
        if not s.persp or abs(s.f[1]) > 0.999: return None
        # a ray along the ground direction: f projected onto the ground plane
        g = unit(V(s.f[0], 0, s.f[2]))
        k = s.F / max(1e-6, float(g @ s.f)); return s.sy - float(g @ s.u) * k


def fit_cam(sc, at, rect, pitch=0.0, yaw=0.0, dist=160.0, persp=True, only=None, anchor=None, above=None):
    """A camera that frames the sculpture (or the prims whose tag is in `only`) inside rect = (x0, y0, x1, y1) of the master picture:
    the largest scale at which every prim's centre plus radius fits, centred in the rect. anchor=(fx, fy): instead of centring, the
    box sits so its left/top is at x0/y0 plus fx/fy of the spare room (0 = flush left/top, 1 = flush right/bottom)."""
    c0 = Cam(at, 1.0, 0, 0, pitch, yaw, dist, persp)
    xs0, xs1, ys0, ys1 = [], [], [], []
    for d in sc.P:
        if only is not None and d.get('tag') not in only: continue
        if above is not None and d['c'][1] + float(np.max(d['r'])) < above: continue
        rad = float(np.linalg.norm(d['r'])) if d['k'] == 'b' else float(np.max(d['r']))
        x, y, z = c0.project(d['c']); rr = rad * (c0.F / max(1e-6, z) if persp else 1.0)
        xs0.append(x - rr); xs1.append(x + rr); ys0.append(y - rr); ys1.append(y + rr)
    bx0, bx1, by0, by1 = min(xs0), max(xs1), min(ys0), max(ys1)
    x0, y0, x1, y1 = rect; k = min((x1 - x0) / max(1e-6, bx1 - bx0), (y1 - y0) / max(1e-6, by1 - by0))
    fx, fy = anchor if anchor is not None else (0.5, 0.5)
    sx = x0 + (x1 - x0 - (bx1 - bx0) * k) * fx - bx0 * k; sy = y0 + (y1 - y0 - (by1 - by0) * k) * fy - by0 * k
    return Cam(at, k, sx, sy, pitch, yaw, dist, persp)


def _hit_ell(d, O, D):
    R = d['R']; r = d['r']
    o = ((O - d['c']) @ R) / r; v = (D @ R) / r
    a = np.einsum('...i,...i', v, v); b = 2 * np.einsum('...i,...i', o, v); cc = np.einsum('...i,...i', o, o) - 1
    disc = b * b - 4 * a * cc; ok = disc >= 0; sq = np.sqrt(np.where(ok, disc, 0))
    t0 = (-b - sq) / (2 * a); t1 = (-b + sq) / (2 * a)
    cut = np.zeros(t0.shape, bool)
    if d.get('clip') is not None:
        n, off = d['clip']; dn = D @ n; on = O @ n
        with np.errstate(divide='ignore', invalid='ignore'):
            tp = (off - on) / dn
        lo = np.where(dn < 0, np.maximum(t0, tp), t0); hi = np.where(dn > 0, np.minimum(t1, tp), t1)
        par = np.abs(dn) < 1e-9; lo = np.where(par, np.where(on <= off, t0, np.inf), lo); hi = np.where(par, t1, hi)
        cut = (lo > t0 + 1e-9); t0 = lo; ok &= (lo <= hi)
    ok &= t0 > 1e-6; t = np.where(ok, t0, np.inf)
    pl = o + t0[..., None] * v; nl = pl / r; nw = nl @ R.T
    if d.get('clip') is not None: nw = np.where(cut[..., None], d['clip'][0][None, None, :], nw)
    nw = nw / np.maximum(1e-9, np.linalg.norm(nw, axis=-1, keepdims=True))
    return t, nw


def _hit_box(d, O, D):
    R = d['R']; h = d['r']
    o = (O - d['c']) @ R; v = D @ R
    with np.errstate(divide='ignore', invalid='ignore'):
        t1 = (-h - o) / v; t2 = (h - o) / v
    tn = np.minimum(t1, t2); tf = np.maximum(t1, t2)
    tn = np.where(np.isnan(tn), -np.inf, tn); tf = np.where(np.isnan(tf), np.inf, tf)
    tmin = tn.max(-1); tmax = tf.min(-1); ax = tn.argmax(-1)
    ok = (tmax >= tmin) & (tmin > 1e-6); t = np.where(ok, tmin, np.inf)
    nl = np.zeros(o.shape); sg = -np.sign(np.take_along_axis(v, ax[..., None], -1))[..., 0]
    for i in range(3): nl[..., i] = np.where(ax == i, sg, 0)
    return t, nl @ R.T


def cast(sc, cam, W, H, shadow_only=False):
    """Cast the sculpture to a W x H screen: per pixel the depth, the prim index, the normal and the world point."""
    O, D = cam.rays(W, H)
    T = np.full((H, W), np.inf); I = np.full((H, W), -1, int); N = np.zeros((H, W, 3))
    for i, d in enumerate(sc.P):
        t, n = (_hit_ell if d['k'] == 'e' else _hit_box)(d, O, D)
        m = t < T
        if m.any(): T[m] = t[m]; I[m] = i; N[m] = n[m]
    Pw = O + D * np.where(np.isfinite(T), T, 0)[..., None]
    return dict(T=T, I=I, N=N, P=Pw, O=O, D=D)


def any_hit(sc, O, D, skip_tag=None):
    """Whether rays O + tD (t > 0) hit any prim: for cast shadows."""
    hit = np.zeros(O.shape[:-1], bool)
    for d in sc.P:
        if skip_tag is not None and d.get('tag') == skip_tag: continue
        t, _ = (_hit_ell if d['k'] == 'e' else _hit_box)(d, O, D); hit |= np.isfinite(t)
    return hit


# ================================================================== from the cast to a finished creature
class CC(Canvas):
    """A canvas in card pixels with the rig helpers' interface (k = 1)."""
    def __init__(s, w=MW, h=MH, seed=1):
        super().__init__(w, h, PAL, seed); s.k = 1.0; s.u = 1.0; s.O = max(w, h); s.D = max(w, h); s.steps = {}; s.thin = {}

    def X(s, x): return x
    def Y(s, y): return y
    def blank(s): return np.zeros((s.h, s.w), bool)

    def mat(s, name, tones=3, first=None, cut=None):
        mi = s.material(name); n = ramp_len(name); tones = max(1, min(tones, n - 1))
        f = max(1, min(n - tones, (n - tones + 1) // 2 + (1 if n >= 6 else 0))) if first is None else max(1, min(first, n - tones))
        s.steps[mi] = (cut if cut is not None else TONE_CUTS[tones], f); return mi

    def render(s, steps=None, clean=True, deep=0.0, min_patch=4):
        """The kit's render (light -> ramp steps, single pixels cleaned, small patches merged), plus one more rule for pictures
        this size: a band of one tone only one pixel thick between two other tones (a stripe down a leg, a ring round a ball) is
        banding, so it joins whichever neighbour it shares more of its surroundings with."""
        from artkit import _clean_index, _break_checkers, _merge_small
        idx = np.full((s.h, s.w), -1, int)
        for mi, ramp in enumerate(s.ramps):
            msk = s.m == mi
            if not msk.any(): continue
            n = len(ramp); L = np.clip(s.l, 0, 1)
            if steps and mi in steps:
                spec = steps[mi]; cu, first = (spec if isinstance(spec, tuple) else (spec, 1))
                v = np.searchsorted(np.array(cu), L, side='right') + first
            else:
                v = 1 + np.floor(L * (n - 1 - 1e-6)).astype(int)
            v = np.clip(v, 1, n - 1); idx[msk] = v[msk]
        if clean: idx = _clean_index(idx, s.m); idx = _break_checkers(idx, s.m)
        idx = _desliver(idx, s.m)
        if min_patch > 2: idx = _merge_small(idx, s.m, min_patch)
        idx = _desliver(idx, s.m)
        img = np.zeros((s.h, s.w, 4), np.uint8)
        for mi, ramp in enumerate(s.ramps):
            msk = s.m == mi
            if not msk.any(): continue
            arr = np.array(ramp, np.uint8); img[msk, :3] = arr[np.clip(idx[msk], 0, len(ramp) - 1)]; img[msk, 3] = 255
        for (x, y), c in s.fixed.items(): img[y, x, :3] = c; img[y, x, 3] = 255
        return Image.fromarray(img, 'RGBA').copy()


TONE_CUTS = {1: [], 2: [0.56], 3: [0.46, 0.74], 4: [0.40, 0.60, 0.82], 5: [0.36, 0.52, 0.68, 0.86]}


def _desliver(idx, mat, passes=3):
    """One-pixel-thick bands of a tone inside one material join a neighbour."""
    h, w = idx.shape
    for _ in range(passes):
        ch = 0
        for ax in (1, 0):
            pv = np.roll(idx, 1, ax); nx = np.roll(idx, -1, ax); mp = np.roll(mat, 1, ax); mn = np.roll(mat, -1, ax)
            sl = (mat >= 0) & (mp == mat) & (mn == mat) & (pv != idx) & (nx != idx)
            if ax == 1: sl[:, 0] = sl[:, -1] = False
            else: sl[0, :] = sl[-1, :] = False
            for y, x in zip(*np.nonzero(sl)):
                a_ = pv[y, x]; b_ = nx[y, x]
                win = idx[max(0, y - 1):y + 2, max(0, x - 1):x + 2]; wm = mat[max(0, y - 1):y + 2, max(0, x - 1):x + 2] == mat[y, x]
                ca = int(((win == a_) & wm).sum()); cb = int(((win == b_) & wm).sum())
                idx[y, x] = a_ if ca >= cb else b_; ch += 1
        if not ch: break
    return idx


def form_mats(f, spec):
    """The materials of one form: spec maps a material key to (form key, default tones) or (form key, tones, fallback key);
    f is the form dict of the world sheet (cr3 FORMS): f[key] is a ramp name and f[key + '_first'] (or 'first' for the body) its first step.
    Returns {key: (ramp, first step or None, tones)}."""
    out = {}
    for key, sp in spec.items():
        fk, tones = sp[0], sp[1]; fb = sp[2] if len(sp) > 2 else None
        ramp = f.get(fk) or (f.get(fb) if fb else None)
        if not ramp: continue
        src = fk if f.get(fk) else fb
        first = f.get('first') if src in ('body', 'shell', 'stone', 'bone', 'hide') else f.get(src + '_first')
        out[key] = (ramp, first, tones)
    return out


def light_of(cs, sc, L, amb=0.30, wrap=0.0):
    n = cs['N']; Lv = unit(L)
    d = np.einsum('...i,i', n, Lv)
    lit = amb + (1 - amb) * np.clip((d + wrap) / (1 + wrap), 0, 1)
    return lit


def creature(sc, cam, mats, W=MW, H=MH, L=(-0.55, 0.70, 0.46), amb=0.30, wrap=0.0, rim=None, rim_dir=(1, 0.3, -0.4), rim_thr=0.25,
             rim_w=1, min_patch=4, eps=1.6, glow=(), flat=(), lines=True, line_parts=None, extra=None, bounce=None, cut_below=None, hide=None, spec=(), spec_thr=0.93, line_col=None):
    """Cast, light, cut into tones, line, rim and outline one creature. mats: {key: (ramp, first, tones)}; a prim's mat key that is
    not in mats falls back to 'body'. glow: keys drawn at full light (eyes, a soul-light). flat: keys drawn in one tone.
    rim: an rgb for the rim light, 'own' for the top step of each part's own ramp, or None. bounce: (direction, amount) a second,
    weaker light (warm bounce from the ground). Returns (image, info) with the cast for later passes."""
    global EXT_H
    if H == MH and EXT_H: H = EXT_H                       # the Mythic: the creature's canvas runs on down the full art, nothing cut at row 104
    cs = cast(sc, cam, W, H)
    if cut_below is not None or hide is not None:                      # what lies under the sand (or behind a painted wall) is not seen
        gone = np.zeros(cs['I'].shape, bool)
        if cut_below is not None: gone |= (cs['P'][..., 1] < cut_below) & (cs['I'] >= 0)
        if hide is not None: gone |= hide(cs['P']) & (cs['I'] >= 0)
        cs['I'][gone] = -1; cs['T'][gone] = np.inf
    c = CC(W, H); mid = {}
    for k, (ramp, first, tones) in mats.items():
        mid[k] = c.mat(ramp, 1 if k in flat else tones, first)
    lit = light_of(cs, sc, L, amb, wrap)
    if bounce is not None:
        bd, ba = bounce; lit = lit + ba * np.clip(np.einsum('...i,i', cs['N'], unit(bd)), 0, 1)
    I = cs['I']; hit = I >= 0
    keys = np.full((H, W), '', object)
    for i, d in enumerate(sc.P):
        m = I == i
        if not m.any(): continue
        keys[m] = d['mat']
        if d['dl']: lit[m] += d['dl']
        for fn, mk in d['paint']:
            ys, xs = np.nonzero(m); Pw = cs['P'][ys, xs]; Nw = cs['N'][ys, xs]
            Pm = (Pw - d['t']) @ d['A']; Nm = Nw @ d['A']
            sel = np.asarray(fn(Pm, Nm), bool)
            if sel.any(): keys[ys[sel], xs[sel]] = mk
    if extra is not None: extra(cs, keys, lit)
    for k in np.unique(keys[hit]):
        kk = k if k in mid else 'body'
        if kk not in mid: continue
        m = (keys == k) & hit
        c.m[m] = mid[kk]; c.l[m] = 1.0 if k in glow else lit[m]
    img = c.render(steps=c.steps, min_patch=min_patch)
    a = np.array(img)
    # lines where a nearer part overlaps a farther one: on the farther pixel, in a dark step of the nearer part's own ramp
    part = np.full((H, W), -1, int)
    for i, d in enumerate(sc.P): part[I == i] = d['part']
    if lines:
        Tn = np.where(hit, cs['T'], np.inf); line = np.zeros((H, W), bool); src = np.zeros((H, W, 2), int)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh_p = np.roll(np.roll(part, dy, 0), dx, 1); sh_t = np.roll(np.roll(Tn, dy, 0), dx, 1)
            m = hit & (sh_p >= 0) & (sh_p != part) & (sh_t < Tn - eps)
            if line_parts is not None: m &= np.isin(sh_p, list(line_parts)) | np.isin(part, list(line_parts))
            new = m & ~line; line |= m
            ys, xs = np.nonzero(new); src[ys, xs] = np.stack([(ys - dy) % H, (xs - dx) % W], -1)
        # drop lone line pixels (noise, not a line)
        lab, n = ndimage.label(line, structure=np.ones((3, 3)))
        if n:
            sz = ndimage.sum(line, lab, range(1, n + 1))
            for li in np.nonzero(sz < 2)[0] + 1: line[lab == li] = False
        for y, x in zip(*np.nonzero(line)):
            sy_, sx_ = src[y, x]; a[y, x, :3] = inner_col(tuple(int(v) for v in a[sy_, sx_, :3])) if line_col is None else line_col
    # a glint on glossy parts (shell, scales, tar, metal): the top step of the part's own ramp where the light glances back at us
    if spec:
        Hv = unit(unit(L) - cam.f); sd = np.einsum('...i,i', cs['N'], Hv)
        sm = np.isin(keys, list(spec)) & hit & (sd > spec_thr)
        lab, n = ndimage.label(sm, structure=np.ones((3, 3)))
        if n:
            sz = ndimage.sum(sm, lab, range(1, n + 1))
            for li in np.nonzero(sz < 2)[0] + 1: sm[lab == li] = False
        for y, x in zip(*np.nonzero(sm)):
            st = step_of(tuple(int(v) for v in a[y, x, :3]))
            if st: a[y, x, :3] = PAL.ramp(st[0])[-1]
    # rim light: along the silhouette, where the surface turns toward the back light
    if rim is not None:
        op = hit; rd = unit(rim_dir); nd = np.einsum('...i,i', cs['N'], rd)
        edge = op & ~shrink(op, rim_w)
        rimm = edge & (nd > rim_thr)
        lab, n = ndimage.label(rimm, structure=np.ones((3, 3)))
        if n:
            sz = ndimage.sum(rimm, lab, range(1, n + 1))
            for li in np.nonzero(sz < 3)[0] + 1: rimm[lab == li] = False
        for y, x in zip(*np.nonzero(rimm)):
            if (x, y) in c.fixed: continue
            cur = tuple(int(v) for v in a[y, x, :3])
            if rim == 'own':
                st = step_of(cur); col = PAL.ramp(st[0])[-1] if st else cur
            elif callable(rim): col = rim(cur)
            else: col = rim
            a[y, x, :3] = col
    img = Image.fromarray(a, 'RGBA')
    fixed = set(c.fixed.keys())
    # face details
    for d in sc.D:
        x, y, z = cam.project(d['at']); xi, yi = int(math.floor(x)), int(math.floor(y))
        if not (0 <= xi < W and 0 <= yi < H): continue
        if np.isfinite(cs['T'][yi, xi]) and z > (cs['T'][yi, xi] * (1 if not cam.persp else float(cs['D'][yi, xi] @ cam.f))) + 1.2: continue
        for dx, dy, col in d['stamp']:
            xx, yy = xi + dx, yi + dy
            if 0 <= xx < W and 0 <= yy < H and a[yy, xx, 3] > 0:
                a[yy, xx, :3] = col; a[yy, xx, 3] = 255; fixed.add((xx, yy))
    img = Image.fromarray(a, 'RGBA')
    img = deorphan(tidy(rig_outline(tidy(img), PAL)), fixed)
    # thin parts
    if sc.L3:
        a = np.array(img); depth = np.where(hit, cs['T'] * (np.einsum('...i,i', cs['D'], cam.f) if cam.persp else 1.0), np.inf)
        for ln in sc.L3:
            pp = path(ln['pts'], smooth=len(ln['pts']) > 2); scr = [cam.project(q) for q in pp]
            pix = []
            for (x0, y0, z0), (x1, y1, z1) in zip(scr[:-1], scr[1:]):
                for (x, y) in line_pts(int(math.floor(x0)), int(math.floor(y0)), int(math.floor(x1)), int(math.floor(y1))):
                    pix.append((x, y, (z0 + z1) / 2))
            seen = set(); n_ = len(pix)
            for i_, (x, y, z) in enumerate(pix):
                if (x, y) in seen or not (0 <= x < W and 0 <= y < H): continue
                seen.add((x, y))
                if z > depth[y, x] + 1.0: continue
                col = ln['col'][min(len(ln['col']) - 1, int(i_ * len(ln['col']) / max(1, n_)))] if isinstance(ln['col'], list) else ln['col']
                a[y, x, :3] = col; a[y, x, 3] = 255
        img = Image.fromarray(a, 'RGBA')
    return img, dict(cast=cs, keys=keys, fixed=fixed, part=part)


def ground_shadow(sc, cam, L, gy=0.0, W=MW, H=MH):
    """Where the creature's shadow falls on the ground plane y = gy, in master pixels: (cast shadow along the key light, contact
    shadow straight below). Paint them with Bg.darken_m."""
    O, D = cam.rays(W, H)
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (gy - O[..., 1]) / D[..., 1]
    ok = np.isfinite(t) & (t > 0)
    G = O + D * np.where(ok, t, 0)[..., None]
    sh = np.zeros(ok.shape, bool); ct = np.zeros(ok.shape, bool)
    if ok.any():
        ys, xs = np.nonzero(ok); Gs = G[ys, xs]
        Lv = unit(L); sh[ys, xs] = any_hit(sc, (Gs + Lv * 0.05)[None], np.broadcast_to(Lv, (1, len(ys), 3)))[0]
        up = V(0.0, 1.0, 0.0); ct[ys, xs] = any_hit(sc, (Gs + up * 0.05)[None], np.broadcast_to(up, (1, len(ys), 3)))[0]
    return sh & ok, ct & ok


# ================================================================== the background painter
class Bg:
    """A flat painted background in palette colours. Coordinates are the master picture's (134 x 104); a Mythic canvas (oy = 22)
    extends the same scene 22 px up and 98 px down."""
    def __init__(s, W=MW, H=MH, oy=0):
        s.W, s.H, s.oy = W, H, oy; s.a = np.zeros((H, W, 3), np.uint8)
        yy, xx = np.mgrid[0:H, 0:W]; s.x = xx + 0.5; s.y = yy + 0.5 - oy

    def all(s): return np.ones((s.H, s.W), bool)
    def put(s, m, col): s.a[m] = col; return m
    def below(s, fn): return s.y >= np.vectorize(fn)(s.x) if not callable(getattr(fn, '__array__', None)) else None

    def under(s, ys):
        """Pixels below a curve given as an array of y per column (master coords)."""
        return s.y >= np.asarray(ys, float)[None, :]

    def ell(s, cx, cy, rx, ry): return ((s.x - cx) / rx) ** 2 + ((s.y - cy) / ry) ** 2 <= 1.0
    def poly(s, pts): return poly_mask(s.W, s.H, [(x, y + s.oy) for x, y in pts])
    def rect(s, x0, y0, x1, y1): return (s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1)
    def band(s, y0, y1): return (s.y >= y0) & (s.y < y1)

    def darken(s, m, k=1):
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs): s.a[y, x] = shade(s.a[y, x], k)

    def lighten(s, m, k=1): s.darken(m, -k)

    def darken_m(s, mm, k=1):
        """Darken by a mask given in master pixels (W x 104), laid at the master's offset."""
        m = np.zeros((s.H, s.W), bool); h = min(mm.shape[0], s.H - s.oy); m[s.oy:s.oy + h] = mm[:h]; s.darken(m, k)

    def px(s, x, y, col):
        x, y = int(math.floor(x)), int(math.floor(y + s.oy))
        if 0 <= x < s.W and 0 <= y < s.H: s.a[y, x] = col

    def line(s, pts, col, w=1):
        """A clean 1 px line through master points (Catmull-Rom when more than two)."""
        q = curve_pts([(x, y + s.oy) for x, y in pts]) if len(pts) > 2 else line_pts(int(pts[0][0]), int(pts[0][1] + s.oy), int(pts[1][0]), int(pts[1][1] + s.oy))
        for i, (x, y) in enumerate(q):
            cc = col[min(len(col) - 1, int(i * len(col) / max(1, len(q))))] if isinstance(col, list) else col
            for d in range(w):
                if 0 <= x + d < s.W and 0 <= y < s.H: s.a[y, x + d] = cc
        return q

    def paste(s, img, x, y):
        """An RGBA picture (a creature, a prop) laid over at master (x, y); only opaque pixels."""
        a = np.array(img); h, w = a.shape[:2]; y = y + s.oy
        for j in range(h):
            yy = y + j
            if not (0 <= yy < s.H): continue
            for i in range(w):
                xx = x + i
                if 0 <= xx < s.W and a[j, i, 3] > 200: s.a[yy, xx] = a[j, i, :3]

    def image(s): return Image.fromarray(np.concatenate([s.a, np.full((s.H, s.W, 1), 255, np.uint8)], -1), 'RGBA')


def sky(bg, stops, wave=0.0, period=60.0, phase=0.0):
    """Sky bands: stops = [(y, rgb), ...] from the top down; each band from its y to the next. Above the first stop the first colour
    holds (the Mythic's extra sky). wave: the bands' edges bend gently (amplitude in px)."""
    bg.put(bg.all(), stops[0][1])
    for i, (y, col) in enumerate(stops):
        edge = y + wave * np.sin(bg.x / period * 2 * math.pi + phase + i * 1.7)
        bg.put(bg.y >= edge, col)


def glow_disc(bg, cx, cy, rings):
    """A sun or a moon with its glow: rings = [(radius x, radius y, rgb), ...] from the outside in."""
    for rx, ry, col in rings: bg.put(bg.ell(cx, cy, rx, ry), col)


def cloud(bg, lobes, lit, mid, dark, lit_dir=(-0.6, -0.8), cut=0.25):
    """A cloud from round lobes [(x, y, rx, ry)], lit on one side: three flat tones, the underside darkest."""
    m = np.zeros(bg.a.shape[:2], bool); L = np.full(bg.a.shape[:2], -9.0)
    lx, ly = lit_dir
    for (x, y, rx, ry) in lobes:
        e = ((bg.x - x) / rx) ** 2 + ((bg.y - y) / ry) ** 2; mm = e <= 1.0
        v = ((bg.x - x) / rx) * lx + ((bg.y - y) / ry) * ly
        L = np.where(mm, np.maximum(L, v), L); m |= mm
    bg.put(m, mid); bg.put(m & (L > cut + 0.25), lit); bg.put(m & (L < -cut), dark)
    return m


def ridge_y(x, pts):
    """y of a ridge line through control points [(x, y)] (Catmull-Rom), for each x in an array."""
    pts = sorted(pts); xs = np.array([p[0] for p in pts], float); ys = np.array([p[1] for p in pts], float)
    q = curve_pts([(float(a), float(b)) for a, b in zip(xs * 4, ys * 4)])
    qx = np.array([p[0] for p in q], float) / 4; qy = np.array([p[1] for p in q], float) / 4
    o = np.argsort(qx); return np.interp(x, qx[o], qy[o])


def land(bg, pts, col):
    """Fill everything below a ridge line (master coordinates) with one colour; returns the mask."""
    xs = np.arange(bg.W) + 0.5; ys = ridge_y(xs, pts); m = bg.under(ys); bg.put(m, col); return m, ys


def dune(bg, crest, foot, lit, shade_, side=1, under=None):
    """A dune: its ridge line through `crest` points, a sharp crest dividing the sunlit slope from the shaded one; side=1 lights the
    left slope (the sun on the left), -1 the right. foot: how far below the ridge the slip face runs."""
    m, ys = land(bg, crest, lit)
    pk = min(crest, key=lambda p: p[1])
    # the slip face: from the peak down and away from the sun, a curved band that widens toward its foot
    xs = np.arange(bg.W) + 0.5; d = (xs - pk[0]) * side
    face = np.where(d > 0, ys + np.minimum(foot, d * 0.55), ys - 1)
    fm = m & (bg.y < face[None, :]) & (d[None, :] > 0)
    bg.put(fm, shade_)
    return m, ys


def ripples(bg, region, col, x0, y0, x1, y1, gap=6, amp=1.2, len_=14, seed=3, slope=0.0):
    """Wind ripples on sand: short gently curved strokes in rows, set on a regular stagger (a pattern, not noise)."""
    rng = np.random.RandomState(seed); y = y0; row = 0
    while y < y1:
        x = x0 + (row % 2) * len_ * 0.6 - rng.uniform(0, len_ * 0.4)
        while x < x1:
            L_ = len_ * rng.uniform(0.7, 1.1)
            pts = [(x, y + slope * x), (x + L_ * 0.5, y - amp + slope * (x + L_ * 0.5)), (x + L_, y + 0.4 + slope * (x + L_))]
            q = curve_pts([(px_, py_ + bg.oy) for px_, py_ in pts])
            for (qx, qy) in q:
                if 0 <= qx < bg.W and 0 <= qy < bg.H and region[qy, qx]: bg.a[qy, qx] = col
            x += L_ + len_ * rng.uniform(0.4, 0.9)
        y += gap * (1.0 + 0.25 * row / 6.0); row += 1


def stars(bg, n, region, cols, seed=5, min_d=7):
    rng = np.random.RandomState(seed); pts = []
    ys, xs = np.nonzero(region)
    if not len(ys): return
    for _ in range(n * 30):
        if len(pts) >= n: break
        i = rng.randint(len(ys)); x, y = xs[i], ys[i]
        if all((x - a) ** 2 + (y - b) ** 2 >= min_d * min_d for a, b in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        bg.a[y, x] = cols[i % len(cols)]
        if i % 5 == 0:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < bg.W and 0 <= y + dy < bg.H and region[y + dy, x + dx]: bg.a[y + dy, x + dx] = shade(cols[i % len(cols)], 1)


# ================================================================== effects (opaque palette pixels laid over a finished picture)
def fx_motes(bg, n, region, cols, seed=11, min_d=9, plus=0.35):
    """Gold motes / sparkles: single pixels and small plus signs, spaced out."""
    rng = np.random.RandomState(seed); ys, xs = np.nonzero(region); pts = []
    if not len(ys): return
    for _ in range(n * 40):
        if len(pts) >= n: break
        i = rng.randint(len(ys)); x, y = xs[i], ys[i]
        if all((x - a) ** 2 + (y - b) ** 2 >= min_d * min_d for a, b in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        c0 = cols[i % len(cols)]; bg.a[y, x] = c0
        if rng.uniform() < plus:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < bg.W and 0 <= y + dy < bg.H: bg.a[y + dy, x + dx] = shade(c0, 1)


def fx_streaks(bg, n, region, col, length=(8, 16), seed=13, dy=0.0, min_d=10):
    """Wind streaks: thin, slightly curved horizontal lines."""
    rng = np.random.RandomState(seed); ys, xs = np.nonzero(region); pts = []
    if not len(ys): return
    for _ in range(n * 40):
        if len(pts) >= n: break
        i = rng.randint(len(ys)); x, y = xs[i], ys[i]
        if all(abs(x - a) > min_d or abs(y - b) > 4 for a, b in pts): pts.append((x, y))
    for (x, y) in pts:
        L_ = rng.randint(*length)
        q = curve_pts([(x, y), (x + L_ / 2, y - 1 + dy * L_ / 2), (x + L_, y + dy * L_)])
        for (qx, qy) in q:
            if 0 <= qx < bg.W and 0 <= qy < bg.H and region[qy, qx]: bg.a[qy, qx] = col


def fx_drops(bg, n, region, cols, length=4, slant=1, seed=17, min_d=6):
    """Rain or falling sparks: short slanted streaks."""
    rng = np.random.RandomState(seed); ys, xs = np.nonzero(region); pts = []
    if not len(ys): return
    for _ in range(n * 40):
        if len(pts) >= n: break
        i = rng.randint(len(ys)); x, y = xs[i], ys[i]
        if all((x - a) ** 2 + (y - b) ** 2 >= min_d * min_d for a, b in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        for j in range(length):
            xx, yy = x + (j * slant) // 2, y + j
            if 0 <= xx < bg.W and 0 <= yy < bg.H and region[yy, xx]: bg.a[yy, xx] = cols[min(len(cols) - 1, j * len(cols) // length)]


def fx_flakes(bg, n, region, cols, seed=19, min_d=8):
    fx_motes(bg, n, region, cols, seed, min_d, plus=0.25)


def fx_petals(bg, n, region, cols, seed=23, min_d=10):
    """Petals and leaves on the wind: 2 x 1 and 2 x 2 flecks in two tones."""
    rng = np.random.RandomState(seed); ys, xs = np.nonzero(region); pts = []
    if not len(ys): return
    for _ in range(n * 40):
        if len(pts) >= n: break
        i = rng.randint(len(ys)); x, y = xs[i], ys[i]
        if all((x - a) ** 2 + (y - b) ** 2 >= min_d * min_d for a, b in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        c0 = cols[i % len(cols)]; shp = ((0, 0), (1, 0), (1, 1)) if i % 2 else ((0, 0), (1, 0))
        for dx, dy in shp:
            if 0 <= x + dx < bg.W and 0 <= y + dy < bg.H: bg.a[y + dy, x + dx] = c0 if dy == 0 else shade(c0, 1)


def bolt(bg, pts, core, glow, branch=(), seed=3, jag=2.5):
    """A lightning bolt: a jagged path through `pts` (master coords), a 1 px core with a glow either side; branches fork off it."""
    rng = np.random.RandomState(abs(int(seed)) % 4294967295); path_ = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 5))
        for i in range(1, n + 1):
            t = i / float(n); x = a[0] + (b[0] - a[0]) * t + (rng.uniform(-jag, jag) if i < n else 0); y = a[1] + (b[1] - a[1]) * t
            path_.append((x, y))
    pix = []
    for a, b in zip(path_[:-1], path_[1:]):
        pix += line_pts(int(round(a[0])), int(round(a[1] + bg.oy)), int(round(b[0])), int(round(b[1] + bg.oy)))
    for (x, y) in pix:
        for dx in (-1, 1):
            if 0 <= x + dx < bg.W and 0 <= y < bg.H: bg.a[y, x + dx] = glow
    for (x, y) in pix:
        if 0 <= x < bg.W and 0 <= y < bg.H: bg.a[y, x] = core
    for (i, dx, dy) in branch:
        i = min(len(path_) - 1, i); x0, y0 = path_[i]
        bolt(bg, [(x0, y0), (x0 + dx * 0.5, y0 + dy * 0.6), (x0 + dx, y0 + dy)], core, glow, (), seed + i + 7, jag * 0.6)
    return path_


def stream(bg, x, y0, y1, cols, wob=0.6, seed=1, w=1):
    """Something falling in a thin stream (sand off a back, water off a beak): a wavering 1-2 px line, light at the top."""
    rng = np.random.RandomState(seed); x_ = float(x)
    for i, y in enumerate(range(int(y0), int(y1))):
        x_ += rng.uniform(-wob, wob) * 0.5; col = cols[min(len(cols) - 1, i * len(cols) // max(1, int(y1 - y0)))]
        for d in range(w):
            xx, yy = int(round(x_)) + d, y + bg.oy
            if 0 <= xx < bg.W and 0 <= yy < bg.H: bg.a[yy, xx] = col


def cracks(bg, region, col, y0, y1, seed=4, cell0=7.0, cell1=22.0, keep=0.72, col2=None):
    """Cracked clay: a jittered net of short crack lines, the cells small near the horizon (y0) and large toward us (y1);
    some edges left out so it reads as cracks, not tiles."""
    rng = np.random.RandomState(seed); rows = []; y = y0; k = 0
    while y < y1:
        cs = cell0 + (cell1 - cell0) * (y - y0) / max(1.0, y1 - y0); xs = np.arange(-cs, bg.W + cs, cs) + rng.uniform(0, cs)
        rows.append([(x + rng.uniform(-cs * 0.3, cs * 0.3), y + rng.uniform(-cs * 0.12, cs * 0.12)) for x in xs]); y += cs * 0.42; k += 1
    def seg(a, b):
        mid = ((a[0] + b[0]) / 2 + rng.uniform(-1, 1), (a[1] + b[1]) / 2 + rng.uniform(-0.6, 0.6))
        q = curve_pts([(a[0], a[1] + bg.oy), (mid[0], mid[1] + bg.oy), (b[0], b[1] + bg.oy)])
        for (x, yy) in q:
            if 0 <= x < bg.W and 0 <= yy < bg.H and region[yy, x]: bg.a[yy, x] = col
    for r in rows:
        for a, b in zip(r[:-1], r[1:]):
            if rng.uniform() < keep: seg(a, b)
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for a in r0:
            j = int(np.argmin([abs(b[0] - a[0]) for b in r1]))
            if rng.uniform() < keep * 0.8: seg(a, r1[j])


def grass(bg, region, y0, y1, cols, seed=3, dens=0.5, hmin=2, hmax=9, lean=0.0, wind=0.0):
    """Tall grass: clumps of 1 px blades, short and dense far off (y0), tall and fewer near (y1); cols dark -> light, the tips lit.
    lean: blades bend this many px per 10 px of height (the wind)."""
    rng = np.random.RandomState(seed); y = y0
    if bg.oy: y1 = min(y1, MH + 10)                # the Mythic: no blades down where the text plates sit; the ground there stays calm
    while y < y1:
        t = (y - y0) / max(1.0, y1 - y0); h = hmin + (hmax - hmin) * t; step = max(1.0, 3.6 - 2.4 * t)
        x = rng.uniform(0, 4)
        while x < bg.W:
            if rng.uniform() < dens:
                n = rng.randint(2, 5)
                for j in range(n):
                    hh = h * rng.uniform(0.6, 1.1); bx = x + j * 1.0 - n / 2; lx = lean * hh / 10.0 + rng.uniform(-0.6, 0.6) + wind
                    q = line_pts(int(round(bx)), int(round(y + bg.oy)), int(round(bx + lx)), int(round(y - hh + bg.oy)))
                    for i, (qx, qy) in enumerate(q):
                        if 0 <= qx < bg.W and 0 <= qy < bg.H and region[qy, qx]:
                            k = len(q); bg.a[qy, qx] = cols[min(len(cols) - 1, int((1 - i / max(1, k - 1)) * (len(cols) - 0.01)))] if False else cols[min(len(cols) - 1, int(i * len(cols) / max(1, k)))]
            x += rng.uniform(2.0, 5.0) * (1 + t)
        y += step


def mini_cactus(bg, x, y, h, col, lit, arm=1):
    """A small saguaro far off on the plain: a trunk with a rounded top and one arm out and up, lit on its left."""
    w = 3 if h > 8 else 2
    bg.put(bg.rect(x, y - h + 1, x + w, y), col); bg.px(x, y - h, col) if w == 2 else bg.put(bg.rect(x + 0.5, y - h, x + w - 0.5, y - h + 1), col)
    bg.put(bg.rect(x, y - h + 1, x + 1, y), lit)
    ay = y - h * 0.45; ax = x + (w if arm > 0 else -2)
    bg.put(bg.rect(min(ax, ax + 2 * arm), ay, max(ax, ax + 2 * arm) + (0 if arm > 0 else 0), ay + 1.5), col)
    tx = ax + (1 if arm > 0 else -1); bg.put(bg.rect(tx, ay - h * 0.3, tx + 2, ay + 1), col)


ELEMENT_AIR = {
    'Ember': dict(rim=C('fire', 3), cols=[C('fire', 4), C('fire', 3), C('ember', 3)]),
    'Frost': dict(rim=C('light_cool', 2), cols=[C('snow', 7), C('ice', 4), C('light_cool', 2)]),
    'Storm': dict(rim=C('magic_gold', 3), cols=[C('magic_gold', 3), C('cloth_yellow', 3), C('light_cool', 2)]),
    'Bloom': dict(rim=C('magic_green', 3), cols=[C('leaf_blossom', 4), C('magic_green', 3), C('petal_white', 3)]),
}


def element_air(bg, form_name, region, seed=29, n=None):
    """The Epic form's air: drifting embers, falling snow, wind streaks and sparks, or petals and pollen."""
    ea = ELEMENT_AIR.get(form_name)
    if not ea: return
    if form_name == 'Ember':
        fx_drops(bg, n or 10, region, [C('fire', 4), C('fire', 2)], length=2, slant=-1, seed=seed, min_d=11)
        fx_motes(bg, (n or 10) // 2 + 2, region, [C('fire', 4), C('ember', 3)], seed + 1, 13, 0.0)
    elif form_name == 'Frost':
        fx_flakes(bg, n or 16, region, [C('snow', 7), C('ice', 4)], seed, 9)
    elif form_name == 'Storm':
        fx_streaks(bg, (n or 8) // 2 + 2, region, C('light_cool', 2), (8, 15), seed, 0.0, 12)
        fx_motes(bg, (n or 8) // 2, region, [C('magic_gold', 3), C('cloth_yellow', 3)], seed + 2, 15, 0.6)
    elif form_name == 'Bloom':
        fx_petals(bg, n or 12, region, [C('leaf_blossom', 4), C('magic_green', 3), C('petal_white', 3)], seed, 11)


def gold_motes(bg, region, n=14, seed=31):
    fx_motes(bg, n, region, [C('magic_gold', 3), C('fire', 4), C('leaf_gold', 4)], seed, 12, 0.45)


# ================================================================== assembling a species' card file
def assemble(rows):
    """rows: [row0 124x100, row1, row2, row3 134x104, row4 134x224] -> the 134 x 628 card file."""
    out = Image.new('RGBA', (134, 628), (0, 0, 0, 0))
    for im, y, (w, h) in zip(rows, ROW_Y, ROW_SIZE):
        assert im.size == (w, h), (im.size, (w, h)); out.alpha_composite(im.convert('RGBA'), (0, y))
    return out


def focus_rows(fm, fmyth=None):
    """The focus point in each row's own coordinates, from the master's focus (and the Mythic's, if it differs)."""
    fx, fy = fm; mf = fmyth or (fx, fy + MYTHIC_OY)
    return [[int(fx - CROP[0]), int(fy - CROP[1])]] * 3 + [[int(fx), int(fy)], [int(mf[0]), int(mf[1])]]


def save_entry(sid, focus, path_rel='data/card_art.json'):
    """Add or change only this species' key, keeping every other key and the file's layout (one key per line)."""
    p = P(path_rel); d = json.load(open(p)) if os.path.exists(p) else {}
    d[sid] = {'focus': focus, 'credit': ''}
    write_keyed(p, d)


def write_keyed(p, d):
    """A JSON object written one key per line (stable, sorted), so helpers adding keys merge cleanly."""
    ks = sorted(d.keys())
    lines = ['{'] + ['%s: %s%s' % (json.dumps(k), json.dumps(d[k], separators=(', ', ': ')), ',' if i < len(ks) - 1 else '') for i, k in enumerate(ks)] + ['}']
    open(p, 'w').write('\n'.join(lines) + '\n')


def palette_ok(img):
    """Share of opaque pixels in the palette (1.0 required)."""
    a = np.array(img.convert('RGBA')); op = a[..., 3] > 0
    if not op.any(): return 1.0
    cols = a[op][:, :3]; ok = sum(1 for c in cols if tuple(int(v) for v in c) in PAL.where); return ok / float(len(cols))
