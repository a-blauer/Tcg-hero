# 0.92.2: one shared painter for every creature card picture (the new card style). Replaces the four regional methods.
# A creature is authored as smooth outlined parts (closed splines and tapered limbs with real muscle shapes, never strings of beads),
# drawn back to front. Each part is lit as a rounded form at 4x and brought down to 1x: a warm key light from the front, a strong rim
# light from behind, a cast shadow and a dark seam where a nearer part overlaps a farther one, fur clumps along the fur's direction,
# then cut into 5 tones of a hue-shifted ramp, cleaned of stray pixels, outlined in a dark tone of its own colour. Scenes are simple and
# atmospheric (few planes, far ones paler) so the creature reads first. Every opaque pixel ends as a master-palette colour.
# Coordinates are the card's master space (x 0..134, y 0..104 is the Epic frame; rows 0-2 are x 5..129, y 2..102; the Mythic shows
# y -22..202).
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from art92_common import PAL, P            # noqa: F401

W, H, OY, S = 134, 224, 22, 4
ROW_SIZE = [(124, 100), (124, 100), (124, 100), (134, 104), (134, 224)]
ROW_Y = [0, 100, 200, 300, 404]
WIN = [(5, 24, 129, 124)] * 3 + [(0, 22, 134, 126), (0, 0, 134, 224)]
CUTS5 = [0.30, 0.47, 0.64, 0.84]
# 0.92.5 style switches (from the pixel-art research): fewer, wider-spaced tones with a clear terminator instead of five soft bands
# (no pillow shading or banding); fur noise only as calm clumps; shaded selective outlines (lighter where the light hits).
STYLE = {'auto_tuft': 3.6, 'tones': 4, 'fur_k': 0.35, 'selout': True, 'cuts4': [0.30, 0.55, 0.84], 'map4': [0, 1, 3, 4], 'fur_blur': 1.0, 'lift': 0, 'toplight': 0.35, 'eyes': True, 'focus_light': 0.22, 'focus_pt': None, 'auto_gloss': 1.0, 'edge_light': True, 'bg_haze': 0.18}


def C(name, step):
    r = PAL.ramp(name); return tuple(r[step if step >= 0 else len(r) + step])


def unit(v):
    v = np.asarray(v, float); return v / max(1e-9, np.linalg.norm(v))


def snap_rgb(rgb):
    return tuple(int(v) for v in PAL.nearest(np.array([rgb], float))[0])


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def ramp(name, first=None, n=5, deep=True, warm=True):
    """A 5-tone ramp from a palette ramp: its darkest tone pushed one step deeper and cooler (the core shadow), its lightest kept
    as the highlight. `first`: the palette step the lit middle starts from."""
    r = [tuple(c) for c in PAL.ramp(name)]
    if first is None: first = max(0, len(r) - n + (1 if deep else 0) - 1)
    body = r[first:first + (n - 1 if deep else n)]
    while len(body) < (n - 1 if deep else n): body.append(PAL.lighter(body[-1], 1) if warm else body[-1])
    out = list(body)
    if deep:
        lum = 0.3 * body[0][0] + 0.59 * body[0][1] + 0.11 * body[0][2]
        out = [snap_rgb(mix(PAL.darker(body[0], 1), (44, 28, 64), 0.35 if lum < 120 else 0.12))] + out
    clean = []
    for c in out:
        if clean and c == clean[-1]: c = PAL.lighter(c, 1)
        clean.append(tuple(c))
    return clean


# ===================================================================== geometry (master coordinates -> 4x masks)
HW, HH = W * S, H * S


def spline(pts, closed=True, n=10):
    pts = [tuple(map(float, p)) for p in pts]
    if closed: Pp = [pts[-1]] + pts + [pts[0], pts[1]]
    else: Pp = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(Pp) - 2):
        p0, p1, p2, p3 = [np.array(p) for p in Pp[i - 1:i + 3]]
        for k in range(n):
            t = k / float(n)
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    if not closed: out.append(pts[-1])
    return out


XF = [None]


def place(rot=0.0, cx=67.0, cy=52.0, k=1.0, dx=0.0, dy=0.0):
    """Authored points are turned by rot degrees (clockwise) about (cx, cy), scaled by k and moved by (dx, dy) until place() again."""
    XF[0] = None if (rot == 0 and k == 1 and dx == 0 and dy == 0) else (math.radians(rot), cx, cy, k, dx, dy)


def tp(x, y):
    if XF[0] is None: return (x, y)
    a, cx, cy, k, dx, dy = XF[0]; u, v = x - cx, y - cy; ca, sa = math.cos(a), math.sin(a)
    return (cx + k * (u * ca - v * sa) + dx, cy + k * (u * sa + v * ca) + dy)


def _poly_hi(pts):
    pts = [tp(x, y) for x, y in pts]
    im = Image.new('L', (HW, HH), 0)
    ImageDraw.Draw(im).polygon([(x * S, (y + OY) * S) for x, y in pts], fill=255)
    return np.array(im) > 0


def blob(pts, n=10):
    """A closed smooth shape through the points."""
    return _poly_hi(spline(pts, True, n))


def poly(pts):
    return _poly_hi(pts)


def ell(cx, cy, rx, ry, ang=0.0):
    im = Image.new('L', (HW, HH), 0)
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); pts = []
    for k in range(48):
        t = 2 * math.pi * k / 48; x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return _poly_hi(pts)


def limb(pts, widths, n=8, cap=True):
    """A tapered limb: a smooth centre line through pts, its width (master px) per point; the outline is offset both sides, so a
    thigh swells and a shin narrows as drawn, with round ends."""
    c = spline(pts, False, n)
    ws = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths)
    L, R = [], []
    for i, (x, y) in enumerate(c):
        a = c[max(0, i - 1)]; b = c[min(len(c) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1.0; nx, ny = -dy / d, dx / d
        L.append((x + nx * ws[i] / 2, y + ny * ws[i] / 2)); R.append((x - nx * ws[i] / 2, y - ny * ws[i] / 2))
    m = _poly_hi(L + R[::-1])
    if cap:
        m |= ell(c[0][0], c[0][1], ws[0] / 2, ws[0] / 2); m |= ell(c[-1][0], c[-1][1], ws[-1] / 2, ws[-1] / 2)
    return m


def tri(a, b, c_):
    return _poly_hi([a, b, c_])


def lo(m_hi, thr=0.5):
    """4x mask -> 1x mask (covered at least `thr`)."""
    return m_hi.reshape(H, S, W, S).mean(axis=(1, 3)) >= thr


def cov(m_hi):
    return m_hi.reshape(H, S, W, S).mean(axis=(1, 3))


# ===================================================================== the creature painter
class Part:
    def __init__(self, m, rmp, bulge=1.0, fur=0.0, flow=0.0, cast=True, seam=True, bias=0.0, rim=1.0, marks=None, thick=None,
                 flat=0.0, light=None, gloss=None):
        self.gloss = gloss
        self.m = m; self.rmp = rmp; self.bulge = bulge; self.fur = fur; self.flow = flow; self.cast = cast; self.seam = seam
        self.bias = bias; self.rim = rim; self.marks = marks or []; self.thick = thick; self.flat = flat; self.light = light


class Painter:
    """Parts are added back to front. key: the key light (x right, y down, z toward us); back: the rim light from behind."""
    def __init__(self, key=(-0.4, -0.78, 0.48), back=(0.85, -0.35, -0.4), amb=0.08, bounce=0.16, rim_col=None, rim_thr=0.45, seed=1,
                 shadow_dir=None, outline=None):
        self.key = unit(key); self.back = unit(back); self.amb = amb; self.rim_col = rim_col; self.rim_thr = rim_thr
        self.parts = []; self.rng = np.random.RandomState(seed); self.outline = outline; self.bounce = bounce
        k = self.key[:2]; k = k / (np.linalg.norm(k) or 1)
        self.sd = shadow_dir if shadow_dir is not None else (-k[0], -k[1])

    def add(self, m, rmp, **kw):
        if rmp is None: return None                                            # a colour this form doesn't have: no such part
        tuft = kw.pop('tuft', None)
        if tuft is None and STYLE.get('auto_tuft') and kw.get('fur', 0) >= 0.12: tuft = STYLE['auto_tuft'] * min(1.4, (kw['fur'] - 0.1) / 0.1)
        if tuft and tuft >= 0.8: m = self._tufts(m, tuft, kw.get('flow', 0.0))
        if kw.get('marks'): kw['marks'] = [mk for mk in kw['marks'] if mk[1] is not None]
        p = Part(m, rmp, **kw); self.parts.append(p); return p

    def _tufts(self, m, size, flow):
        """Break a smooth furry silhouette into tufts: small pointed locks along the edges that face up or back, swept the way
        the fur flows, so fur reads as fur instead of a balloon."""
        lo1 = cov(m) >= 0.5
        if not lo1.any(): return m
        g = ndimage.gaussian_filter(lo1.astype(float), 1.2); gy, gx = np.gradient(g); nn = np.hypot(gx, gy) + 1e-9
        edge = lo1 & ~ndimage.binary_erosion(lo1)
        ys, xs = np.nonzero(edge)
        a = math.radians(flow); fx, fy = math.cos(a), math.sin(a)
        im = Image.new('L', (HW, HH), 0); dr = ImageDraw.Draw(im)
        taken = np.zeros_like(lo1)
        order = self.rng.permutation(len(ys))
        sp = max(2, int(round(size * 1.1)))
        for i in order:
            y, x = ys[i], xs[i]
            if taken[max(0, y - sp):y + sp + 1, max(0, x - sp):x + sp + 1].any(): continue
            nx_, ny_ = -gx[y, x] / nn[y, x], -gy[y, x] / nn[y, x]                   # outward normal
            up = -ny_ * 0.8 + (-(nx_ * fx + ny_ * fy)) * 0.0 + (nx_ * fx + ny_ * fy) * 0.5
            if ny_ > 0.55: continue                                               # not on the underside
            taken[y, x] = True
            sz = size * (0.7 + 0.5 * self.rng.rand())
            tx, ty = nx_ * 0.55 + fx * 0.75, ny_ * 0.55 + fy * 0.75; tl = math.hypot(tx, ty) or 1; tx, ty = tx / tl, ty / tl
            px_, py_ = -ny_, nx_                                                  # tangent
            cx, cy = x + 0.5 - nx_ * 0.6, y - OY + 0.5 - ny_ * 0.6
            pts = [(cx + px_ * sz * 0.55, cy + py_ * sz * 0.55), (cx - px_ * sz * 0.55, cy - py_ * sz * 0.55), (cx + tx * sz * 1.4, cy + ty * sz * 1.4)]
            dr.polygon([(u * S, (v + OY) * S) for u, v in pts], fill=255)
        return m | (np.array(im) > 0)

    # -- light for one part at 4x, averaged to 1x over the covered sub-pixels
    def _light(self, p):
        m = p.m; ys, xs = np.nonzero(m)
        if len(ys) == 0: return None
        edt0 = ndimage.distance_transform_edt(np.pad(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 1))
        dmax = float(edt0.max()) / S
        thick = p.thick if p.thick else max(1.0, dmax)
        pad = int(thick * S * 2.5) + 4
        y0, y1 = max(0, ys.min() - pad), min(HH, ys.max() + pad + 1); x0, x1 = max(0, xs.min() - pad), min(HW, xs.max() + pad + 1)
        y0 -= y0 % S; x0 -= x0 % S; y1 += (-y1) % S; x1 += (-x1) % S; y1 = min(HH, y1); x1 = min(HW, x1)
        mm = m[y0:y1, x0:x1].astype(float)
        edt = ndimage.distance_transform_edt(np.pad(mm > 0, 1))[1:-1, 1:-1] / (thick * S)
        dome = np.sqrt(np.clip(edt, 0, 1) * (2 - np.clip(edt, 0, 1)))               # a quarter circle across the rim: round edges
        h = ndimage.gaussian_filter(dome, thick * S * 0.35) * 0.55 + ndimage.gaussian_filter(mm, thick * S * 0.7) * 0.75
        h = h * thick * S * p.bulge * 1.25
        gy, gx = np.gradient(h)
        n = np.dstack([-gx, -gy, np.ones_like(h) * (1.0 + p.flat)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        key = unit(p.light) if p.light is not None else self.key
        diff = np.clip(n @ key, 0, 1) + self.bounce * np.clip(n @ unit((0.1, 1.0, 0.15)), 0, 1); rim = np.clip(n @ self.back, 0, 1)
        hv = unit(np.array(key) + np.array([0.0, 0.0, 1.0])); spec = np.clip(n @ hv, 0, 1) ** 36
        hh, ww = (y1 - y0) // S, (x1 - x0) // S
        def down(a):
            num = (a * mm).reshape(hh, S, ww, S).sum(axis=(1, 3)); den = mm.reshape(hh, S, ww, S).sum(axis=(1, 3))
            return np.where(den > 0, num / np.maximum(den, 1e-9), 0)
        D = np.zeros((H, W)); R = np.zeros((H, W)); SP = np.zeros((H, W))
        D[y0 // S:y1 // S, x0 // S:x1 // S] = down(diff); R[y0 // S:y1 // S, x0 // S:x1 // S] = down(rim)
        SP[y0 // S:y1 // S, x0 // S:x1 // S] = down(spec)
        return D, R, SP

    def _fur(self, shape, flow, amp):
        nz = self.rng.rand(*shape) - 0.5
        L = 5; a = math.radians(flow); k = np.zeros((2 * L + 1, 2 * L + 1))
        for t in np.linspace(-L, L, 4 * L + 1):
            k[int(round(L + t * math.sin(a))), int(round(L + t * math.cos(a)))] = 1
        f = ndimage.convolve(nz, k / k.sum(), mode='wrap'); f = ndimage.gaussian_filter(f, STYLE['fur_blur'])
        f /= max(1e-9, np.abs(f).max()); return f * amp

    def render(self, cuts=CUTS5):
        lab = np.full((H, W), -1, int); Lt = np.zeros((H, W)); Rt = np.zeros((H, W)); rid = np.full((H, W), -1, int)
        seam = np.zeros((H, W), bool); ramps = []; norim = np.zeros((H, W), bool); Sp = np.zeros((H, W))
        def rindex(r):
            r = tuple(map(tuple, r))
            if r not in ramps: ramps.append(r)
            return ramps.index(r)
        sx, sy = self.sd
        for i, p in enumerate(self.parts):
            mlo = lo(p.m)
            if not mlo.any(): continue
            res = self._light(p)
            if res is None: continue
            D, R, SPc = res
            l = self.amb + (1 - self.amb) * D + p.bias
            if p.fur: l = l + self._fur((H, W), p.flow, p.fur * STYLE['fur_k'])
            under = lab >= 0
            sh1 = np.roll(np.roll(mlo, int(round(sx * 1.4)), 1), int(round(sy * 1.4)), 0) & under & ~mlo
            if p.cast:
                sh = sh1.copy()
                sh |= np.roll(np.roll(mlo, int(round(sx * 2.6)), 1), int(round(sy * 2.6)), 0)
                sh &= under & ~mlo; Lt[sh] -= 0.2
            if p.seam:
                e = ndimage.binary_dilation(mlo) & ~mlo & under
                seam |= e & (sh1 | (p.seam == 'all'))
            lab[mlo] = i; Lt[mlo] = l[mlo]; Rt[mlo] = R[mlo] * p.rim; seam[mlo] = False
            g_ = p.gloss if p.gloss is not None else (STYLE.get('auto_gloss', 0) if (p.fur < 0.05 and p.flat < 0.3) else 0)
            Sp[mlo] = SPc[mlo] * g_
            norim[mlo] = p.rim <= 0
            rid[mlo] = rindex(p.rmp)
            for mk in p.marks:
                mh, mr = mk[0], mk[1]; jit = mk[2] if len(mk) > 2 else 0.0
                c_ = cov(mh)
                if jit: c_ = c_ + self._fur((H, W), p.flow, jit)
                mm = (c_ >= 0.5) & mlo; rid[mm] = rindex(mr)
                if len(mk) > 3: Lt[mm] += mk[3]
        body = lab >= 0
        if STYLE.get('toplight'):
            # the whole creature lit from above: in every column, the top of the body catches the light and the underside falls
            # into shadow (belly, under the jaw, inner legs), on top of each part's own roundness
            cols = body.any(axis=0)
            top = np.where(cols, body.argmax(axis=0), 0).astype(float)
            bot = np.where(cols, H - 1 - body[::-1].argmax(axis=0), 1).astype(float)
            top = ndimage.uniform_filter1d(top, 9); bot = ndimage.uniform_filter1d(bot, 9)
            yy = np.arange(H)[:, None].astype(float)
            t = np.clip((yy - top[None, :]) / np.maximum(6.0, bot - top)[None, :], 0, 1)
            Lt = Lt + STYLE['toplight'] * (0.45 - t)
        if STYLE.get('focus_light') and STYLE.get('focus_pt'):
            # the face is the focal point: a little more light and contrast there than on the rest of the body
            fx, fy = STYLE['focus_pt']; xx = np.arange(W)[None, :]; yy2 = np.arange(H)[:, None] - OY
            Lt = Lt + STYLE['focus_light'] * np.exp(-((xx - fx) ** 2 + (yy2 - fy) ** 2) / (2 * 13.0 ** 2))
        if STYLE['tones'] == 4 and cuts is CUTS5:
            tone = np.array(STYLE['map4'])[np.digitize(Lt, STYLE['cuts4'])]
        else:
            tone = np.digitize(Lt, cuts)
        tone[seam & body] = np.minimum(tone[seam & body], 0)
        # rim light along the silhouette edge that faces the back light
        edge1 = body & ndimage.binary_dilation(~body)
        edge2 = body & ndimage.binary_dilation(~body, iterations=2) & ~edge1
        g = ndimage.gaussian_filter(body.astype(float), 1.6); gy, gx = np.gradient(g); nn = np.hypot(gx, gy) + 1e-9
        bxy = self.back[:2] / (np.linalg.norm(self.back[:2]) or 1)
        face = (-gx / nn) * bxy[0] + (-gy / nn) * bxy[1]                       # how squarely the silhouette faces the back light
        rimok = Rt > -1
        rimpx = ((edge1 & (face > 1 - self.rim_thr)) | (edge2 & (face > 1 - self.rim_thr * 0.35))) & (Rt > 0.0 if False else rimok)
        rimpx &= ~norim
        tone = self._clean(tone, rid, body)
        if STYLE.get('edge_light'):
            # each form's edge that faces the light (up and to the left) catches it: a lit line where a part meets the sky or a
            # farther part, the way pixel artists define overlapping forms instead of drawing lines between them
            up = np.roll(lab, 1, 0); lf = np.roll(lab, 1, 1)
            ed = body & ((up != lab) | (lf != lab)) & (tone >= 1) & ~seam
            tone = np.where(ed, np.maximum(tone, 3 if STYLE['tones'] == 4 else 3), tone)
        if STYLE.get('auto_gloss') or any(p.gloss for p in self.parts):
            hi = body & (Sp > 0.5)
            tone = np.where(hi, 4, tone)
        out = np.zeros((H, W, 4), np.uint8)
        for k, r in enumerate(ramps):
            sel = rid == k
            for t in range(len(r)):
                q = sel & (np.clip(tone, 0, len(r) - 1) == t); out[q, :3] = r[t]
        if self.rim_col is not None:
            for k, r in enumerate(ramps):                                         # the rim: each material's light end, warmed by the light
                q = rimpx & (rid == k)
                lum = 0.3 * r[-1][0] + 0.59 * r[-1][1] + 0.11 * r[-1][2]
                out[q, :3] = snap_rgb(mix(r[-1], self.rim_col, 0.55 if lum > 90 else 0.35))
        else:
            for k, r in enumerate(ramps):
                q = rimpx & (rid == k); out[q, :3] = r[-1]
        out[body, 3] = 255
        # outline: outside the silhouette, the darkest tone of the touching material, one step darker
        ring = ndimage.binary_dilation(body) & ~body
        if self.outline is False:
            ring[:] = False
        elif self.outline is not None:
            out[ring, :3] = self.outline
        else:
            near = ndimage.grey_dilation(np.where(body, rid, -1), size=(3, 3))
            if STYLE['selout']:
                kxy = self.key[:2] / (np.linalg.norm(self.key[:2]) or 1)
                lit = ((-gx / nn) * kxy[0] + (-gy / nn) * kxy[1]) > 0.3         # the outside edge faces the key light
            for k, r in enumerate(ramps):
                q = ring & (near == k); out[q, :3] = PAL.darker(r[0], 1)
                if STYLE['selout']:
                    out[q & lit, :3] = r[0]
        out[ring, 3] = 255
        self.body = body; self.rid = rid; self.ramps = ramps
        return Image.fromarray(out, 'RGBA')

    def _clean(self, tone, rid, body):
        """Stray single pixels of a tone (alone among four neighbours of its material) take their neighbours' tone."""
        t = tone.copy()
        for _ in range(2):
            pad = np.pad(t, 1, mode='edge'); pr = np.pad(rid, 1, constant_values=-2)
            nb = [pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]]
            nr = [pr[:-2, 1:-1], pr[2:, 1:-1], pr[1:-1, :-2], pr[1:-1, 2:]]
            same = sum(((n_ == t) & (r_ == rid)).astype(int) for n_, r_ in zip(nb, nr))
            nmat = sum((r_ == rid).astype(int) for r_ in nr)
            lone = body & (same == 0) & (nmat >= 3)
            if not lone.any(): break
            st = np.stack(nb); mode = np.round(np.median(st, axis=0)).astype(int)
            t[lone] = mode[lone]
        return t


# ===================================================================== pixels on top (eyes, teeth, claws)
class Px:
    def __init__(self, img):
        self.a = np.array(img)
    def dot(self, x, y, col, raw=False):
        if not raw: x, y = tp(x, y)
        X, Y = int(math.floor(x)), int(math.floor(y + OY))
        if 0 <= X < W and 0 <= Y < H: self.a[Y, X, :3] = col; self.a[Y, X, 3] = 255
    def dots(self, pts, col):
        for x, y in pts: self.dot(x, y, col)
    def line(self, pts, col):
        pts = [tp(x, y) for x, y in pts]
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for k in range(n + 1):
                t = k / max(1, n); self.dot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, col, raw=True)
    def stamp(self, x, y, rows, cols):
        """A small pixel pattern, unrotated, its top-left at the placed point: rows of characters, each a key of cols ('.' clear)."""
        X, Y = tp(x, y)
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in cols: self.dot(X + i, Y + j, cols[ch], raw=True)
    def img(self): return Image.fromarray(self.a, 'RGBA')


# ===================================================================== scenes
class Scene:
    """A flat-shaded backdrop on the tall canvas (master coordinates). Colours are palette colours; light and shadow are steps."""
    def __init__(self):
        self.a = np.zeros((H, W, 3), np.uint8); self.yy, self.xx = np.mgrid[0:H, 0:W]; self.yy = self.yy - OY + 0.5; self.xx = self.xx + 0.5
    def fill(self, m, col):
        self.a[m] = col
    def vgrad(self, y0, y1, cols, top=False, wob=0.0, seed=1):
        """Bands of colour from y0 to y1 (the first from the top of the canvas when top=True; the last runs to the bottom),
        each edge a little wavy (wob px)."""
        n = len(cols); ph = np.random.RandomState(seed).rand(n + 1) * 6
        for i, c in enumerate(cols):
            a = y0 + (y1 - y0) * i / n + (wob * np.sin(self.xx * 0.08 + ph[i]) if i else 0)
            b = y0 + (y1 - y0) * (i + 1) / n + (wob * np.sin(self.xx * 0.08 + ph[i + 1]) if i < n - 1 else 0)
            self.a[(self.yy >= (-1e9 if (i == 0 and top) else a)) & (self.yy < (b if i < n - 1 else 1e9))] = c
    def ridge(self, fn, col, bottom=1e9):
        """Everything below the line y = fn(x) (down to `bottom`)."""
        top = np.array([fn(x + 0.5) for x in range(W)])
        self.a[(self.yy >= top[None, :]) & (self.yy < bottom)] = col
    def disc(self, cx, cy, r, col, ry=None):
        ry = ry or r; self.a[((self.xx - cx) / r) ** 2 + ((self.yy - cy) / ry) ** 2 <= 1] = col
    def glow(self, cx, cy, radii, cols, ry_k=1.0):
        for r, c in zip(radii, cols):
            self.a[((self.xx - cx) / r) ** 2 + ((self.yy - cy) / (r * ry_k)) ** 2 <= 1] = c
    def mask(self, m_hi, col, thr=0.5):
        self.a[cov(m_hi) >= thr] = col
    def shade(self, m, k=1):
        """Step every pixel under m k steps darker in its own ramp (negative k: lighter)."""
        ys, xs = np.nonzero(m); cache = {}
        for y, x in zip(ys, xs):
            c = tuple(self.a[y, x])
            if c not in cache:
                c2 = snap_rgb(c)
                for _ in range(abs(k)): c2 = PAL.darker(c2, 1) if k > 0 else PAL.lighter(c2, 1)
                cache[c] = c2
            self.a[y, x] = cache[c]
    def ground_shadow(self, cx, cy, rx, ry, k=1):
        m = ((self.xx - cx) / rx) ** 2 + ((self.yy - cy) / ry) ** 2 <= 1; self.shade(m, k)
        if k > 1: return
        m2 = ((self.xx - cx) / (rx * 0.6)) ** 2 + ((self.yy - cy) / (ry * 0.6)) ** 2 <= 1; self.shade(m2, 1)
    def over(self, img, dx=0, dy=0):
        a = np.array(img); al = a[..., 3] > 0
        if dx or dy: al = np.roll(np.roll(al, dy, 0), dx, 1); a = np.roll(np.roll(a, dy, 0), dx, 1)
        self.a[al] = a[al, :3]
    def img(self):
        out = np.dstack([self.a, np.full((H, W), 255, np.uint8)])
        flat = out[..., :3].reshape(-1, 3); uniq, inv = np.unique(flat, axis=0, return_inverse=True)
        sn = PAL.nearest(uniq.astype(float)).astype(np.uint8); out[..., :3] = sn[inv.reshape(-1)].reshape(H, W, 3)
        return Image.fromarray(out, 'RGBA')


def motes(img, pts, cols, shape='dot'):
    a = np.array(img)
    for i, (x, y) in enumerate(pts):
        c = cols[i % len(cols)]; X, Y = int(x), int(y + OY)
        cells = [(0, 0)] if shape == 'dot' else [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)] if shape == 'plus' else [(0, 0), (1, 1)]
        for dx, dy in cells:
            if 0 <= X + dx < W and 0 <= Y + dy < H: a[Y + dy, X + dx, :3] = c if (dx, dy) == (0, 0) or shape != 'plus' else cols[-1]
    return Image.fromarray(a, 'RGBA')


def scatter(x0, y0, x1, y1, n, min_d, seed=1, avoid=None):
    rng = np.random.RandomState(seed); out = []; tries = 0
    while len(out) < n and tries < n * 60:
        tries += 1; x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if avoid is not None and avoid(x, y): continue
        if all((x - a) ** 2 + (y - b) ** 2 >= min_d ** 2 for a, b in out): out.append((x, y))
    return out


def crop_rows(tall):
    sh = Image.new('RGBA', (134, 628), (0, 0, 0, 0))
    for r, im in enumerate(tall):
        x0, y0, x1, y1 = WIN[r]; sh.alpha_composite(im.crop((x0, y0, x1, y1)), (0, ROW_Y[r]))
    return sh


def row_focus(fx, fy):
    return [[int(round(fx - WIN[r][0])), int(round(fy + OY - WIN[r][1]))] for r in range(5)]


def kind_of(name):
    n = (name or 'common').lower()
    return {'common': 'base', 'wildmark': 'wild', 'pale': 'pale', 'gilded': 'gilded'}.get(n, n)
