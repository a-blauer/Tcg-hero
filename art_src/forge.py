"""Pixel forge: a small shape-and-ramp rasterizer for cel-shaded pixel art.
Everything is drawn on integer pixel grids with limited colour ramps,
top-left lighting, and a tinted outline. No anti-aliasing, no gradients."""
import numpy as np, colorsys, math
from PIL import Image

LIGHT = np.array([-0.52, -0.66, 0.54]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
THRESH = (0.30, 0.50, 0.72, 0.93)

def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def _toward(h, target, deg):
    d = ((target - h + 180) % 360) - 180
    if abs(d) <= deg: return target
    return (h + math.copysign(deg, d)) % 360

def shade(col, step):
    """One color moved `step` ramp positions (negative = darker, cooler)."""
    r, g, b = [c / 255 for c in col]
    h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    if step < 0:
        k = -step
        h = _toward(h, 255, 9 * k); s = min(1, s * (1 + 0.10 * k) + 0.03 * k); v = v * (0.72 ** k)
    elif step > 0:
        k = step
        h = _toward(h, 52, 7 * k); s = s * (0.80 ** k); v = min(1, v * (1 + 0.16 * k) + 0.03 * k)
    r, g, b = colorsys.hsv_to_rgb(h / 360, max(0, min(1, s)), max(0, min(1, v)))
    return (int(r * 255 + .5), int(g * 255 + .5), int(b * 255 + .5))

def ramp(base, n=5):
    if isinstance(base, str): base = rgb(base)
    mid = n // 2
    return [shade(base, i - mid) for i in range(n)]

def outline_of(base):
    if isinstance(base, str): base = rgb(base)
    return shade(base, -4)

RIM = True
class Cv:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.mat = np.full((h, w), -1, np.int16)
        s.lit = np.zeros((h, w), np.float32)
        s.part = np.zeros((h, w), np.int32)
        s.ramps = []; s.outs = []
        s.over = np.zeros((h, w, 4), np.uint8)
        s.glow = np.zeros((h, w), bool)
        s._p = 0
        s.Y, s.X = np.mgrid[0:h, 0:w].astype(np.float32)
        s.X += 0.5; s.Y += 0.5

    def m(s, base, n=5, out=None):
        s.ramps.append(ramp(base, n) if not isinstance(base, list) else base)
        b = base if not isinstance(base, list) else base[len(base) // 2]
        s.outs.append(out if out else outline_of(b))
        return len(s.ramps) - 1

    def _put(s, mask, mat, lit, part=None):
        if part is None:
            s._p += 1; part = s._p
        s.mat[mask] = mat; s.lit[mask] = lit[mask] if isinstance(lit, np.ndarray) else lit
        s.part[mask] = part
        s.over[mask] = 0
        return part

    def ell(s, cx, cy, rx, ry, mat, rot=0.0, bias=0.0, belly=None, cut=0.25, flat=None, part=None):
        dx, dy = s.X - cx, s.Y - cy
        if rot:
            c, sn = math.cos(-rot), math.sin(-rot)
            dx, dy = dx * c - dy * sn, dx * sn + dy * c
        nx, ny = dx / max(rx, .01), dy / max(ry, .01)
        d = nx * nx + ny * ny
        mask = d <= 1.0
        nz = np.sqrt(np.clip(1 - d, 0, 1))
        if rot:
            c, sn = math.cos(rot), math.sin(rot)
            wx, wy = nx * c - ny * sn, nx * sn + ny * c
        else: wx, wy = nx, ny
        lit = 0.5 + 0.5 * (wx * LIGHT[0] + wy * LIGHT[1] + nz * LIGHT[2]) + bias
        if flat is not None: lit = np.full_like(lit, flat)
        p = s._put(mask, mat, lit, part)
        if belly is not None:
            s.mat[mask & (wy > cut)] = belly
        return p

    def cap(s, x0, y0, x1, y1, r0, r1, mat, bias=0.0, part=None, flat=None):
        vx, vy = x1 - x0, y1 - y0
        L2 = vx * vx + vy * vy + 1e-6
        t = np.clip(((s.X - x0) * vx + (s.Y - y0) * vy) / L2, 0, 1)
        px, py = x0 + t * vx, y0 + t * vy
        r = r0 + (r1 - r0) * t
        dx, dy = s.X - px, s.Y - py
        d = np.sqrt(dx * dx + dy * dy)
        mask = d <= r
        nx, ny = dx / np.maximum(r, .01), dy / np.maximum(r, .01)
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        lit = 0.5 + 0.5 * (nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) + bias
        if flat is not None: lit = np.full_like(lit, flat)
        return s._put(mask, mat, lit, part)

    def poly(s, pts, mat, lit=0.6, part=None, grad=None):
        """Filled polygon. grad=(lit_top, lit_bottom) gives a vertical band shift."""
        n = len(pts); inside = np.zeros((s.h, s.w), bool)
        j = n - 1
        for i in range(n):
            xi, yi = pts[i]; xj, yj = pts[j]
            cond = ((yi > s.Y) != (yj > s.Y)) & (s.X < (xj - xi) * (s.Y - yi) / (yj - yi + 1e-9) + xi)
            inside ^= cond; j = i
        if grad:
            ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
            l = grad[0] + (grad[1] - grad[0]) * np.clip((s.Y - y0) / max(y1 - y0, 1e-3), 0, 1)
        else: l = lit
        return s._put(inside, mat, l, part)

    def rect(s, x0, y0, x1, y1, mat, lit=0.6, part=None):
        mask = (s.X >= x0) & (s.X < x1) & (s.Y >= y0) & (s.Y < y1)
        return s._put(mask, mat, lit, part)

    def repaint(s, cond, to_mat, only=None):
        mask = cond & (s.mat >= 0)
        if only is not None:
            mask &= np.isin(s.mat, only if isinstance(only, (list, tuple)) else [only])
        s.mat[mask] = to_mat

    def relit(s, cond, delta, only=None):
        mask = cond & (s.mat >= 0)
        if only is not None: mask &= np.isin(s.mat, only if isinstance(only, (list, tuple)) else [only])
        s.lit[mask] += delta

    def px(s, x, y, col, glow=False):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h:
            if isinstance(col, str): col = rgb(col)
            s.over[y, x] = (*col[:3], 255)
            if s.mat[y, x] < 0:
                s.mat[y, x] = 0; s.lit[y, x] = 0.6; s._p += 1; s.part[y, x] = s._p
            if glow: s.glow[y, x] = True

    def pxs(s, pts, col):
        for x, y in pts: s.px(x, y, col)

    def render(s, outline=True, contact=True):
        h, w = s.h, s.w
        filled = s.mat >= 0
        idx = np.zeros((h, w), np.int16)
        for t in THRESH: idx += (s.lit >= t)
        if contact:
            # soft contact shadow where a later part sits above/left of an earlier one
            for dy, dx in ((1, 0), (0, 1)):
                a = np.zeros((h, w), bool)
                src_part = np.roll(s.part, (dy, dx), (0, 1)); src_fill = np.roll(filled, (dy, dx), (0, 1))
                a = filled & src_fill & (src_part > s.part)
                if dy: a[0, :] = False
                if dx: a[:, 0] = False
                idx[a] -= 1
        if RIM:
            # The edge of a shape catches the light on the side the light comes from and falls dark on the other:
            # one pixel lighter along the upper-left of the silhouette, one darker along the lower-right. It makes a flat
            # shape read as a solid one, the way a hand-pixelled sprite is finished.
            up = np.roll(filled, 1, 0); up[0, :] = False; lf = np.roll(filled, 1, 1); lf[:, 0] = False
            dn = np.roll(filled, -1, 0); dn[-1, :] = False; rt = np.roll(filled, -1, 1); rt[:, -1] = False
            lit_edge = filled & (~up | ~lf) & dn & rt; dark_edge = filled & (~dn | ~rt) & up & lf
            idx[lit_edge & (s.lit < 0.9)] += 1; idx[dark_edge] -= 1
        out = np.zeros((h, w, 4), np.uint8)
        for mi, rp in enumerate(s.ramps):
            n = len(rp); arr = np.array(rp, np.uint8)
            sel = s.mat == mi
            if not sel.any(): continue
            ii = np.clip(idx[sel] + (n - 5) // 2, 0, n - 1)
            out[sel, :3] = arr[ii]; out[sel, 3] = 255
        ov = s.over[..., 3] > 0
        out[ov] = s.over[ov]
        if outline:
            outs = np.array(s.outs, np.uint8)
            res = out.copy()
            # neighbour priority: pick the material that touches from below/right first
            for dy, dx in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                nb_f = np.roll(filled, (dy, dx), (0, 1)); nb_m = np.roll(s.mat, (dy, dx), (0, 1))
                if dy == -1: nb_f[-1, :] = False
                if dy == 1: nb_f[0, :] = False
                if dx == -1: nb_f[:, -1] = False
                if dx == 1: nb_f[:, 0] = False
                e = (~filled) & nb_f & (res[..., 3] == 0)
                res[e, :3] = outs[nb_m[e]]; res[e, 3] = 255
            out = res
        return Image.fromarray(out, 'RGBA')

def components(img):
    """Count 8-connected opaque components (used to reject floating pieces)."""
    a = np.array(img)[..., 3] > 0
    h, w = a.shape; seen = np.zeros_like(a); n = 0
    for y in range(h):
        for x in range(w):
            if a[y, x] and not seen[y, x]:
                n += 1; st = [(y, x)]; seen[y, x] = True
                while st:
                    cy, cx = st.pop()
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and a[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = True; st.append((ny, nx))
    return n

def sheet(frames, cols=None, pad=0):
    cols = cols or len(frames); rows = (len(frames) + cols - 1) // cols
    w, h = frames[0].size
    im = Image.new('RGBA', (cols * w, rows * h), (0, 0, 0, 0))
    for i, f in enumerate(frames): im.paste(f, ((i % cols) * w, (i // cols) * h))
    return im

def preview(img, scale=4, bg=(58, 92, 64)):
    b = Image.new('RGBA', img.size, (*bg, 255)); b.alpha_composite(img)
    return b.resize((img.width * scale, img.height * scale), Image.NEAREST).convert('RGB')
