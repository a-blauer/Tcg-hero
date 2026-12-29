"""1.28.0: figures modeled in the round and drawn to pixels: one body, one light, one outline.

A figure is built once out of rounded shapes that RUN INTO each other (a smooth union), the way one works a lump of clay: a boar's shoulder grows out of its back and
its leg out of the shoulder, and there is no seam between them. The figure is then drawn from whichever side is wanted: from the side, from the front, from behind. So
the three can never disagree, and a walk is the same body with its joints moved.

Model space, in pixels of the finished picture: x is forward (the figure faces +x), y is up (the ground is y = 0), z is the figure's right hand (toward the viewer in
the side view). `turn` is how far it has turned toward the viewer: 0 from the side facing right, 90 facing the viewer, -90 from behind. `tilt` is how far the camera
looks down on it, in degrees.

    m = Model()
    body = m.group()                                  # shapes of one group run into each other; two groups only touch
    m.ball(body, (0, 12, 0), 8, 'hide')               # a ball, or an egg if r has three numbers
    m.limb(body, (8, 14, 0), (15, 16, 0), 5, 3, 'hide', k=4)     # a rod that tapers; k: how far it runs into what is there already
    m.cut(body, (18, 13, 0), (3, .6, 3), 'mouth')     # takes a shape away
    m.paint(body, (0, 6, 0), (9, 3, 6), 'belly')      # colors whatever lies inside a shape, without changing the form
    m.eye((14, 18, 3), 'dot')                         # a face is set by hand, pixel by pixel, where the model says it is
    img = m.draw(64, 64, turn=0, mats={'hide': 'fur_fox', ...})

What makes it read as pixel art and not as a photograph of a model: every pixel is of the palette; the light falls in four flat tones with clean edges; where one
part of the body passes in front of another there is a line, drawn on what lies behind, and nowhere else; and single stray pixels are cleaned away.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit
from PIL import Image
from art92_common import PAL

TAU = math.pi * 2
ELL, CONE, BOX, TOR, CAP = 0, 1, 2, 3, 4
ADD, CUT, PAINT, TONE = 0, 1, 2, 3
NQ = 32                                                              # numbers to a shape: see _row


# ==================================================================== distances (numba)
@njit(cache=True, fastmath=True)
def _sd(Q, i, x, y, z):
    """How far a point is from shape i (below 0: inside it)."""
    t = int(Q[i, 0]); px = x - Q[i, 6]; py = y - Q[i, 7]; pz = z - Q[i, 8]
    if t == 1:                                                       # a rod between two balls
        bx = Q[i, 9] - Q[i, 6]; by = Q[i, 10] - Q[i, 7]; bz = Q[i, 11] - Q[i, 8]; r1 = Q[i, 12]; r2 = Q[i, 13]
        l2 = bx * bx + by * by + bz * bz
        if l2 < 1e-9: return math.sqrt(px * px + py * py + pz * pz) - max(r1, r2)
        rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
        if a2 <= 0: return min(math.sqrt(px * px + py * py + pz * pz) - r1, math.sqrt((x - Q[i, 9]) ** 2 + (y - Q[i, 10]) ** 2 + (z - Q[i, 11]) ** 2) - r2)
        yy = px * bx + py * by + pz * bz; zz = yy - l2
        qx = px * l2 - bx * yy; qy = py * l2 - by * yy; qz = pz * l2 - bz * yy; x2 = qx * qx + qy * qy + qz * qz
        y2 = yy * yy * l2; z2 = zz * zz * l2; s = 1.0 if rr > 0 else (-1.0 if rr < 0 else 0.0); k = s * rr * rr * x2
        if (1.0 if zz > 0 else -1.0) * a2 * z2 > k: return math.sqrt(x2 + z2) * il2 - r2
        if (1.0 if yy > 0 else -1.0) * a2 * y2 < k: return math.sqrt(x2 + y2) * il2 - r1
        return (math.sqrt(x2 * a2 * il2) + yy * rr) * il2 - r1
    lx = Q[i, 14] * px + Q[i, 15] * py + Q[i, 16] * pz; ly = Q[i, 17] * px + Q[i, 18] * py + Q[i, 19] * pz; lz = Q[i, 20] * px + Q[i, 21] * py + Q[i, 22] * pz
    rx = Q[i, 9]; ry = Q[i, 10]; rz = Q[i, 11]
    if t == 0:
        a = lx / rx; b = ly / ry; c = lz / rz; k0 = math.sqrt(a * a + b * b + c * c); a /= rx; b /= ry; c /= rz; k1 = math.sqrt(a * a + b * b + c * c)
        if k1 < 1e-9: return -min(rx, ry, rz)
        return k0 * (k0 - 1.0) / k1
    if t == 2:
        r = Q[i, 27]; a = abs(lx) - (rx - r); b = abs(ly) - (ry - r); c = abs(lz) - (rz - r)
        ma = max(a, 0.0); mb = max(b, 0.0); mc = max(c, 0.0); return math.sqrt(ma * ma + mb * mb + mc * mc) + min(max(a, max(b, c)), 0.0) - r
    if t == 3:                                                       # a ring round the local y axis: rx its width, rz its depth, r1 how thick
        q = math.sqrt((lx / rx) ** 2 + (lz / rz) ** 2) - 1.0; q *= min(rx, rz); return math.sqrt(q * q + ly * ly) - Q[i, 12]
    # a cone with flat ends, round the local y axis: ry half its height, r1 its radius below, r2 above; rx, rz stretch it
    a = lx / rx; c = lz / rz; h = ry; r1 = Q[i, 12]; r2 = Q[i, 13]; q = math.sqrt(a * a + c * c)
    kx = r2 - r1; ky = 2.0 * h; cax = q - min(q, r1 if ly < 0 else r2); cay = abs(ly) - h
    f = ((r2 - q) * kx + (h - ly) * ky) / (kx * kx + ky * ky); f = min(1.0, max(0.0, f)); cbx = q - r2 + kx * f; cby = ly - h + ky * f
    s = -1.0 if (cbx < 0 and cay < 0) else 1.0
    return s * math.sqrt(min(cax * cax + cay * cay, cbx * cbx + cby * cby)) * min(rx, rz) - Q[i, 27]


@njit(cache=True, fastmath=True)
def _scene(Q, idx, m, x, y, z):
    """The distance to the whole figure, and the group and material nearest there."""
    best = 1e9; bg = -1; bm = -1; cur = 1e9; raw = 1e9; cm = -1; g = -1
    for j in range(m):
        i = idx[j]; op = int(Q[i, 1])
        if op >= 2: continue
        gi = int(Q[i, 2])
        if gi != g:
            if g >= 0 and cur < best: best = cur; bg = g; bm = cm
            cur = 1e9; raw = 1e9; cm = -1; g = gi
        k = Q[i, 4]; ax = x - Q[i, 24]; ay = y - Q[i, 25]; az = z - Q[i, 26]; R = Q[i, 23]; far = ax * ax + ay * ay + az * az      # (a shape whose bounding ball is too far off to change anything is passed over)
        if op == 0:
            q = min(cur + k, 1e6) + R
            if q > 0 and far > q * q: continue
            if q <= 0: continue
        else:
            q = R + k - cur
            if q <= 0 or far > q * q: continue
        d = _sd(Q, i, x, y, z)
        if op == 0:
            if d - Q[i, 28] < raw: raw = d - Q[i, 28]; cm = int(Q[i, 3])
            if k > 0 and abs(cur - d) < k: h = (k - abs(cur - d)) / k; cur = min(cur, d) - h * h * k * .25
            else: cur = min(cur, d)
        else:
            d = -d
            if d > cur and Q[i, 3] >= 0 and cur < 1e8: cm = int(Q[i, 3])
            if k > 0 and abs(cur - d) < k: h = (k - abs(cur - d)) / k; cur = max(cur, d) + h * h * k * .25
            else: cur = max(cur, d)
    if g >= 0 and cur < best: best = cur; bg = g; bm = cm
    return best, bg, bm


@njit(cache=True, fastmath=True)
def _march(Q, w, h, ss, x0, y0, L, soft, aor):
    """Looks at the figure through every ss x ss-th part of a pixel. The figure is given as the camera sees it: x right, y up, z toward the camera.
    Gives for each: whether anything is there, how near it is, the way its surface faces, its material and group, how closed in it is, how much light reaches it."""
    n = Q.shape[0]; H = h * ss; W = w * ss
    hit = np.zeros((H, W), np.uint8); dep = np.full((H, W), -1e9); nor = np.zeros((H, W, 3)); mat = np.full((H, W), -1, np.int32); grp = np.full((H, W), -1, np.int32)
    ao = np.ones((H, W)); lit = np.ones((H, W)); ton = np.zeros((H, W)); idx = np.zeros(n, np.int64); near = np.zeros(n, np.int64); way = np.zeros(n, np.int64)
    for j in range(H):
        for i in range(W):
            x = x0 + (i + .5) / ss; y = y0 - (j + .5) / ss; m = 0; top = -1e9; bot = 1e9
            for q in range(n):
                R = Q[q, 23]; dx = x - Q[q, 24]; dy = y - Q[q, 25]; e = R + Q[q, 4] * .5 + .6
                if dx * dx + dy * dy <= e * e:
                    idx[m] = q; m += 1
                    if Q[q, 1] == 0: top = max(top, Q[q, 26] + R + 1.0); bot = min(bot, Q[q, 26] - R - 1.0)
            if top < -1e8: continue
            z = top; ok = False; d = 0.0; g = -1; mm = -1
            for _ in range(90):
                d, g, mm = _scene(Q, idx, m, x, y, z)
                if d < .012: ok = True; break
                z -= max(d * .86, .02)
                if z < bot: break
            if not ok: continue
            e = .05
            nx = _scene(Q, idx, m, x + e, y, z)[0] - _scene(Q, idx, m, x - e, y, z)[0]; ny = _scene(Q, idx, m, x, y + e, z)[0] - _scene(Q, idx, m, x, y - e, z)[0]
            nz = _scene(Q, idx, m, x, y, z + e)[0] - _scene(Q, idx, m, x, y, z - e)[0]; q_ = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx /= q_; ny /= q_; nz /= q_
            for u in range(m):                                       # what is painted on it
                q = idx[u]; op = int(Q[q, 1])
                if op == 2 and (Q[q, 2] < 0 or int(Q[q, 2]) == g) and (Q[q, 29] < 0 or int(Q[q, 29]) == mm) and _sd(Q, q, x, y, z) < 0: mm = int(Q[q, 3])
                elif op == 3 and (Q[q, 2] < 0 or int(Q[q, 2]) == g) and (Q[q, 29] < 0 or int(Q[q, 29]) == mm) and _sd(Q, q, x, y, z) < 0: ton[j, i] += Q[q, 5]
            hit[j, i] = 1; dep[j, i] = z; nor[j, i, 0] = nx; nor[j, i, 1] = ny; nor[j, i, 2] = nz; mat[j, i] = mm; grp[j, i] = g
            a = 0.0; f = 1.0; m2 = 0; m3 = 0                         # how closed in it is: under the chin, between the legs (only what is near enough to matter is asked: m2 of them; m3 for the light)
            far2 = aor * 4.2
            for q in range(n):
                if Q[q, 1] >= 2: continue
                dx = Q[q, 24] - x; dy = Q[q, 25] - y; dz = Q[q, 26] - z; R = Q[q, 23] + Q[q, 4]; dd = dx * dx + dy * dy + dz * dz
                if dd <= (R + far2) * (R + far2): near[m2] = q; m2 += 1
                al = dx * L[0] + dy * L[1] + dz * L[2]
                if al > -R - 1.0 and dd - (al * al if al > 0 else 0.0) <= (R + 4.4) * (R + 4.4): way[m3] = q; m3 += 1
            for u in range(1, 5): t = aor * u * u / 8.0; d2 = _scene(Q, near, m2, x + nx * t, y + ny * t, z + nz * t)[0]; a += f * max(0.0, t - d2) / t; f *= .72
            ao[j, i] = max(0.0, 1.0 - a * .5)
            t = .9; s = 1.0                                          # what stands in its light
            for _ in range(26):
                d2 = _scene(Q, way, m3, x + nx * .35 + L[0] * t, y + ny * .35 + L[1] * t, z + nz * .35 + L[2] * t)[0]
                if d2 < .04: s = 0.0; break
                s = min(s, soft * d2 / t); t += max(d2, .35)
                if t > 34: break
            lit[j, i] = s
    return hit, dep, nor, mat, grp, ao, lit, ton


@njit(cache=True, fastmath=True)
def _most(hit, mat, grp, dep, nor, ao, lit, ton, W, H, n):
    """From the parts of a pixel to the pixel: it belongs to whatever fills most of it (Shot._pixels)."""
    full = np.zeros((H, W), np.bool_); key = np.full((H, W), -1, np.int64); m_ = np.full((H, W), -1, np.int64); g_ = np.full((H, W), -1, np.int64); d_ = np.full((H, W), -1e9); n_ = np.zeros((H, W, 3)); a_ = np.zeros((H, W)); l_ = np.zeros((H, W)); t_ = np.zeros((H, W)); ks = np.zeros(n * n, np.int64)
    for y in range(H):
        for x in range(W):
            c = 0
            for j in range(n):
                for i in range(n):
                    if hit[y * n + j, x * n + i]: ks[c] = mat[y * n + j, x * n + i] * 1000 + grp[y * n + j, x * n + i]; c += 1
            if c * 2 < n * n or c == 0: continue
            best = -1; bc = 0
            for a in range(c):
                q = 0
                for b in range(c): q += ks[b] == ks[a]
                if q > bc or (q == bc and ks[a] < best): bc = q; best = ks[a]
            full[y, x] = True; key[y, x] = best; m_[y, x] = best // 1000; g_[y, x] = best % 1000; e = 0.0; p0 = 0.0; p1 = 0.0; p2 = 0.0; u = 0.0; v = 0.0; w = 0.0
            for j in range(n):
                for i in range(n):
                    yy = y * n + j; xx = x * n + i
                    if hit[yy, xx] and mat[yy, xx] * 1000 + grp[yy, xx] == best: e += dep[yy, xx]; p0 += nor[yy, xx, 0]; p1 += nor[yy, xx, 1]; p2 += nor[yy, xx, 2]; u += ao[yy, xx]; v += lit[yy, xx]; w += ton[yy, xx]
            d_[y, x] = e / bc; n_[y, x, 0] = p0 / bc; n_[y, x, 1] = p1 / bc; n_[y, x, 2] = p2 / bc; a_[y, x] = u / bc; l_[y, x] = v / bc; t_[y, x] = w / bc
    return full, key, m_, g_, d_, n_, a_, l_, t_


# ==================================================================== turning
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]], float)      # turns +x toward +z: a quarter turn faces the viewer
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
def rot(pitch=0.0, yaw=0.0, roll=0.0):
    """Degrees: pitch lifts the nose, yaw turns it toward the figure's right hand, roll leans the figure over to its right."""
    return ry(math.radians(yaw)) @ rz(math.radians(pitch)) @ rx(math.radians(roll))
def V(*a): return np.array(a[0] if len(a) == 1 else a, float)
def lerp(a, b, t): return V(a) * (1 - t) + V(b) * t
def unit(v): v = V(v); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def ik(a, c, l1, l2, bend):
    """Where the joint of a two-part limb is, from a to c, bent toward `bend`. If c is out of reach it is brought nearer: (joint, c)."""
    a, c = V(a), V(c); d = c - a; L = np.linalg.norm(d); m = l1 + l2 - .02
    if L > m: c = a + d / L * m; d = c - a; L = m
    L = max(L, abs(l1 - l2) + .02, 1e-3); u = d / L; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0.0, l1 * l1 - x * x)); b = V(bend); b = b - u * b.dot(u); b = unit(b); return a + u * x + b * h, c


class Frame:
    """A place of its own on the figure (a head, a hand): what is given in it moves and turns with it."""
    def __init__(s, at=(0, 0, 0), R=None, up=None): s.at = V(at); s.R = np.eye(3) if R is None else R; (s.at, s.R) = (up.p(s.at), up.R @ s.R) if up is not None else (s.at, s.R)
    def p(s, *a): return s.at + s.R @ V(*a)
    def d(s, *a): return s.R @ V(*a)


# ==================================================================== a figure
class Model:
    def __init__(s): s.q = []; s.mats = []; s.ng = 0; s.marks = []; s.f = None
    def group(s): s.ng += 1; return s.ng - 1
    def mat(s, name):
        if name is None: return -1
        if name not in s.mats: s.mats.append(name)
        return s.mats.index(name)
    def on(s, frame): s.f = frame; return s                          # everything after this is given in that frame; on(None): in the figure's own
    def _p(s, p): return V(p) if s.f is None else s.f.p(*p)
    def _r(s, R): R = np.eye(3) if R is None else R; return R if s.f is None else s.f.R @ R
    def _add(s, **k): s.q.append(k); return len(s.q) - 1
    # ---- shapes
    def ball(s, g, c, r, mat, k=0.0, R=None, op=ADD, tone=0.0, only=None, near=0.0):
        r = (r, r, r) if np.isscalar(r) else r
        return s._add(t=ELL, op=op, g=g, mat=s.mat(mat), k=k, c=s._p(c), r=V(r), R=s._r(R), tone=tone, only=s.mat(only), near=near)
    def limb(s, g, a, b, r1, r2, mat, k=0.0, op=ADD, tone=0.0, only=None, near=0.0):
        return s._add(t=CONE, op=op, g=g, mat=s.mat(mat), k=k, c=s._p(a), r=s._p(b), r1=r1, r2=r2, R=np.eye(3), tone=tone, only=s.mat(only), near=near)
    def chain(s, g, pts, rs, mat, k=0.0, kin=1.0, **o):
        """Rods end to end, one flowing into the next. k: how the first runs into what is there; kin: how they run into one another."""
        for i in range(len(pts) - 1): s.limb(g, pts[i], pts[i + 1], rs[i], rs[i + 1], mat, k if i == 0 else kin, **o)
    def box(s, g, c, half, mat, k=0.0, R=None, r=.4, op=ADD, tone=0.0, only=None, near=0.0):
        return s._add(t=BOX, op=op, g=g, mat=s.mat(mat), k=k, c=s._p(c), r=V(half), R=s._r(R), rr=min(r, min(half)), tone=tone, only=s.mat(only), near=near)
    def ring(s, g, c, rx_, rz_, thick, mat, k=0.0, R=None, op=ADD, near=0.0):
        return s._add(t=TOR, op=op, g=g, mat=s.mat(mat), k=k, c=s._p(c), r=V(rx_, thick, rz_), r1=thick, R=s._r(R), near=near)
    def cone(s, g, c, half, r1, r2, mat, k=0.0, R=None, sx=1.0, sz=1.0, r=.3, op=ADD, tone=0.0, only=None, near=0.0):
        """A cone with flat ends round its own upright: half its height, r1 below, r2 above; sx, sz stretch it."""
        return s._add(t=CAP, op=op, g=g, mat=s.mat(mat), k=k, c=s._p(c), r=V(sx, half, sz), r1=r1, r2=r2, R=s._r(R), rr=r, tone=tone, only=s.mat(only), near=near)
    # ---- what is taken away, and what is only painted
    def cut(s, g, c, r, mat=None, k=0.0, R=None): return s.ball(g, c, r, mat, k, R, CUT)
    def cutbox(s, g, c, half, mat=None, k=0.0, R=None, r=.05): return s.box(g, c, half, mat, k, R, r, CUT)
    def paint(s, g, c, r, mat, R=None, only=None): return s.ball(-1 if g is None else g, c, r, mat, 0.0, R, PAINT, only=only)
    def paintlimb(s, g, a, b, r1, r2, mat, only=None): return s.limb(-1 if g is None else g, a, b, r1, r2, mat, 0.0, PAINT, only=only)
    def paintbox(s, g, c, half, mat, R=None, only=None): return s.box(-1 if g is None else g, c, half, mat, 0.0, R, .05, PAINT, only=only)
    def shade(s, g, c, r, tone, R=None, only=None): return s.ball(-1 if g is None else g, c, r, None, 0.0, R, TONE, tone, only=only)
    # ---- what is set by hand
    def mark(s, at, art, facing=None, **o):
        """art: rows of letters set at that point, straight on to the picture (an eye, a nostril). facing: the way the skin faces there; it shows only if that is toward the viewer."""
        s.marks.append(dict(at=s._p(at), art=art, n=None if facing is None else unit(V(facing) if s.f is None else s.f.d(*facing)), **o))
    # ---- to numbers
    def rows(s, turn, tilt, k=1.0, pre=None, down=None):
        """The shapes as the camera sees them. k: how many times its size the figure is drawn; pre: the whole figure turned about its place on the ground (a fall); down: then how far
        off the ground its lowest point is to be (None: as it comes)."""
        M = rx(math.radians(tilt)) @ ry(math.radians(turn)); P = np.eye(3) if pre is None else pre; off = np.zeros(3)
        if down is not None: off = V(0, down - min(s._low(p, P) for p in s.q if p['op'] == ADD), 0)
        T = M @ P; to = M @ off * k; order = sorted(range(len(s.q)), key=lambda i: (s.q[i]['g'] if s.q[i]['g'] >= 0 else 999, i)); Q = np.zeros((len(order), NQ))
        for j, i in enumerate(order):
            p = s.q[i]; q = Q[j]; q[0] = p['t']; q[1] = p['op']; q[2] = p['g']; q[3] = p['mat']; q[4] = p['k'] * k; q[5] = p.get('tone', 0.0); c = T @ p['c'] * k + to; q[6:9] = c; q[28] = p.get('near', 0.0) * k; q[29] = p.get('only', -1)
            if p['t'] == CONE: b = T @ p['r'] * k + to; q[9:12] = b; q[12] = p['r1'] * k; q[13] = p['r2'] * k; q[24:27] = (c + b) / 2; q[23] = np.linalg.norm(b - c) / 2 + max(p['r1'], p['r2']) * k
            else:
                f = 1.0 if p['t'] == CAP else k                      # (a cone's rx and rz only stretch it: its size is in its radii)
                q[9:12] = p['r'] * V(f, k, f); q[12] = p.get('r1', 0) * k; q[13] = p.get('r2', 0) * k; q[27] = p.get('rr', 0) * k; q[14:23] = (T @ p['R']).T.reshape(-1); q[24:27] = c
                q[23] = k * {ELL: lambda: max(p['r']), BOX: lambda: np.linalg.norm(p['r']), TOR: lambda: max(p['r'][0], p['r'][2]) + p['r1'], CAP: lambda: math.hypot(max(p['r1'], p['r2']) * max(p['r'][0], p['r'][2]), p['r'][1]) + p.get('rr', 0)}[p['t']]()
        return Q, T, to, k
    def _low(s, p, P):
        """How low a shape hangs when the figure is turned by P."""
        if p['t'] == CONE: return min((P @ p['c'])[1] - p['r1'], (P @ p['r'])[1] - p['r2'])
        w = (P @ p['R'])[1]; r = p['r'] if p['t'] != CAP else V(max(p['r1'], p['r2']) * p['r'][0], p['r'][1], max(p['r1'], p['r2']) * p['r'][2])
        if p['t'] == TOR: r = V(p['r'][0] + p['r1'], p['r1'], p['r'][2] + p['r1'])
        return (P @ p['c'])[1] - (np.abs(w * r).sum() if p['t'] == BOX else math.sqrt(((w * r) ** 2).sum()))
    def look(s, w, h, turn=0.0, tilt=18.0, cx=None, foot=None, ss=3, light=(-.42, .74, .52), soft=9.0, aor=3.2, k=1.0, pre=None, down=None):
        """The figure seen from one side, before it is colored: a Shot. cx: which column its middle stands on; foot: which row the ground is."""
        Q, T, to, k = s.rows(turn, tilt, k, pre, down); cx = w / 2 if cx is None else cx; foot = h - 3 if foot is None else foot; L = unit(light)
        return Shot(s, _march(Q, w, h, ss, -float(cx), float(foot), L, soft, aor * k ** .5), T, w, h, ss, cx, foot, L, to, k)


class Shot:
    """What the camera saw, still without color: draw it in as many coats as are wanted."""
    def __init__(s, model, buf, M, w, h, ss, cx, foot, L, to=None, k=1.0):
        s.model, s.M, s.w, s.h, s.ss, s.cx, s.foot, s.L = model, M, w, h, ss, cx, foot, L; s.to = np.zeros(3) if to is None else to; s.k = k; hit, dep, nor, mat, grp, ao, lit, ton = buf
        s.S = dict(hit=hit.astype(bool), dep=dep, nor=nor, mat=mat, grp=grp, ao=ao, lit=lit, ton=ton); s._pixels()
    def _pixels(s):
        """From the parts of a pixel to the pixel: it belongs to whatever fills most of it."""
        S = s.S; s.full, s.key, s.mat, s.grp, s.dep, s.nor, ao, lit, ton = _most(S['hit'], S['mat'], S['grp'], S['dep'], S['nor'], S['ao'], S['lit'], S['ton'], s.w, s.h, s.ss); s.val = {'ao': ao, 'lit': lit, 'ton': ton}
    def at(s, p):
        """Where a point of the figure comes to stand in the picture: column, row, how near."""
        q = s.M @ V(p) * s.k + s.to; return q[0] + s.cx, s.foot - q[1], q[2]


def grow(m, n=1):
    for _ in range(n): q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m
def _near(a, dx, dy, fill):
    b = np.full_like(a, fill); H, W = a.shape[:2]; b[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)] = a[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)]; return b      # the pixel dx, dy away
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Style:
    """How a figure is finished. cuts: where one tone gives way to the next. gap: how far one part must stand behind another for a line between them; line: how many
    tones darker that line is. rim: the outline ('self' the darkest tone of what it goes round, lighter where the light falls; 'ink' always the ink; None no outline)."""
    def __init__(s, **k):
        s.cuts = (.26, .50, .80); s.amb = .30; s.key = .82; s.sky = .10; s.gap = 2.2; s.line = 2; s.floor = 0; s.rim = 'self'; s.lift = True; s.clean = True; s.shadow = .62; s.ao = .75; s.__dict__.update(k)


def paint(shot, coat, style=None, marks=True, more=None):
    """Colors a shot. coat: material -> a ramp of the palette, or (ramp, {settings}): shift (tones lighter or darker), lo, hi, cuts, gloss (a wet or metal shine), flat (one tone).
    Gives the picture and, for whoever wants to go on with it, the ramp and tone of every pixel."""
    st = style or Style(); W, H = shot.w, shot.h; full = shot.full; names = shot.model.mats; nl = np.clip((shot.nor * shot.L).sum(2), 0, 1); sh = 1 - st.shadow * (1 - np.clip(shot.val['lit'], 0, 1)); ao = 1 - st.ao * (1 - shot.val['ao'])
    v = (st.amb + st.sky * shot.nor[..., 1] + st.key * nl * sh) * ao; ton = np.zeros((H, W), int); ramps = np.full((H, W), '', object); half = unit(shot.L + np.array([0, 0, 1.0])); spec = np.clip((shot.nor * half).sum(2), 0, 1)
    if more is not None: v = v + more(shot)
    for i, n in enumerate(names):
        q = full & (shot.mat == i)
        if not q.any(): continue
        c = coat[n]; o = {}
        if isinstance(c, tuple): c, o = c
        cuts = o.get('cuts', st.cuts); t = np.ones((H, W), int)
        for k in cuts: t += v > k
        t += np.round(shot.val['ton']).astype(int) + o.get('shift', 0); g = o.get('gloss')
        if g: t = np.where(spec > g, np.maximum(t, 4), t)
        t = np.clip(t, o.get('lo', 1), o.get('hi', 4))
        if 'flat' in o: t[:] = o['flat']
        ton[q] = t[q]; ramps[q] = c
    if st.clean: ton = tidy(ton, shot.key, full)
    if st.line:                                                      # a line on what lies behind, where one part of the body passes in front of another
        behind = np.zeros((H, W), bool)
        for dx, dy in SIDES: d = _near(shot.dep, dx, dy, -1e9); f = _near(full, dx, dy, False); behind |= full & f & (d - shot.dep > st.gap)
        for i, n in enumerate(names):                                # (a coat may ask for a lighter line, or none: leaves, feathers)
            q = behind & (shot.mat == i); c = coat[n]; k = c[1].get('line', st.line) if isinstance(c, tuple) else st.line; ton[q] = np.maximum(st.floor, ton[q] - k)
        shot.behind = behind
    a = np.zeros((H, W, 4), np.uint8)
    for y, x in zip(*np.nonzero(full)): r = PAL.ramp(ramps[y, x]); a[y, x] = (*r[max(0, min(len(r) - 1, ton[y, x]))][:3], 255)
    if marks: set_marks(shot, a, ramps, ton, coat)
    if st.rim: a = rim(a, ramps, ton, shot, st)
    return Image.fromarray(a, 'RGBA'), ramps, ton


def tidy(ton, key, full):
    """A single pixel of one tone alone among others of its material takes the tone of its neighbors."""
    H, W = ton.shape; out = ton.copy()
    for y, x in zip(*np.nonzero(full)):
        same = []; alike = 0
        for dx, dy in SIDES:
            xx, yy = x + dx, y + dy
            if 0 <= xx < W and 0 <= yy < H and full[yy, xx] and key[yy, xx] == key[y, x]: same.append(ton[yy, xx]); alike += ton[yy, xx] == ton[y, x]
        if len(same) >= 3 and alike == 0: out[y, x] = max(set(same), key=same.count)
    return out


def rim(a, ramps, ton, shot, st):
    """The outline: one pixel outside the figure, in the darkest tone of what it goes round; a tone lighter where the light falls on it."""
    H, W = a.shape[:2]; op = a[..., 3] > 0; out = a.copy(); ring = grow(op) & ~op; ink = PAL.col('ink', 1)
    for y, x in zip(*np.nonzero(ring)):
        best = None
        for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and op[yy, xx] and ramps[yy, xx]:
                r = PAL.ramp(ramps[yy, xx]); c = r[0]
                if st.rim == 'ink': c = ink
                else:
                    if st.lift and dy == 1 and ton[yy, xx] >= 3: c = r[1]
                    if sum(c[:3]) > 250: c = tuple(int(u * .30 + w * .70) for u, w in zip(c[:3], ink[:3]))
                if best is None or sum(c[:3]) < sum(best[:3]): best = c
        if best is not None: out[y, x] = (*best[:3], 255)
    return out


def set_marks(shot, a, ramps, ton, coat):
    """Eyes and the like. A letter stands for (ramp, tone) by the mark's own legend; '.' leaves what is there."""
    for m in shot.model.marks:
        x, y, z = shot.at(m['at']); turn = m.get('turn')
        if m['n'] is not None and (shot.M @ m['n'])[2] < m.get('sees', .12): continue
        ix, iy = int(math.floor(x)), int(math.floor(y))
        if not (0 <= ix < shot.w and 0 <= iy < shot.h): continue
        if m.get('hides', True) and shot.full[iy, ix] and shot.dep[iy, ix] > z + m.get('deep', 2.2): continue      # something stands in front of it
        art = m['art']; art = art(shot) if callable(art) else art
        if not art: continue
        ox, oy = m.get('hold', (len(art[0]) // 2, len(art) // 2))
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch in '. ': continue
                xx, yy = ix + i - ox, iy + j - oy; r, t = m['key'][ch]; r = coat.get(r, r); r = r[0] if isinstance(r, tuple) else r
                if 0 <= xx < shot.w and 0 <= yy < shot.h and (a[yy, xx, 3] > 0 or m.get('free')): c = PAL.ramp(r); a[yy, xx] = (*c[min(t, len(c) - 1)][:3], 255); ramps[yy, xx] = r; ton[yy, xx] = t


# ==================================================================== a little noise, for hide and fur
def grain(shot, size=2.4, along=(1, .4, 1), amount=.07, seed=0):
    """Uneven light: short strokes that lie along the body. For paint(more=...)."""
    P = np.zeros((shot.h, shot.w, 3)); yy, xx = np.mgrid[0:shot.h, 0:shot.w]; q = np.stack([xx + .5 - shot.cx, shot.foot - yy - .5, np.where(shot.full, shot.dep, 0)], 2) @ shot.M / shot.k
    c = np.floor(q / (np.array(along) * size) + 1000).astype(np.int64); h = (c[..., 0] * 73856093) ^ (c[..., 1] * 19349663) ^ (c[..., 2] * 83492791) ^ (seed * 2654435761 % 4294967296); h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff; return (h / 4294967295.0 - .5) * 2 * amount


def sheet(imgs, cols, bg=(74, 104, 62, 255), k=4, pad=4):
    """Pictures side by side, k times their size."""
    w = max(i.width for i in imgs) + pad; h = max(i.height for i in imgs) + pad; r = -(-len(imgs) // cols); out = Image.new('RGBA', (cols * w + pad, r * h + pad), bg)
    for n, i in enumerate(imgs): out.alpha_composite(i, (pad + n % cols * w, pad + n // cols * h))
    return out.resize((out.width * k, out.height * k), Image.NEAREST)
