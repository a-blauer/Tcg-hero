"""1.24.0: the eleven who play for the travel tools, as you see them across the table: head and shoulders, 168 x 176, a hand of cards held up. The small
figures and portraits of the same people are recipes in art92_people.py (FINE, 'rival_...').

  python3 art350_rivals.py look [zones]   draws them to /tmp/rv/all.png, twice their size
  python3 art350_rivals.py                installs assets/ui/rivals.png: a column for each, in the order of the tools; the second row has their eyes shut, for a blink

How one is made: parts laid one over another, each a mask in one ramp of the palette, lit as if it were a ball (from the top left), with its own dark rim, so
that a lock of hair, a collar or a finger stands off whatever is behind it. Nothing is scaled and every pixel is of the palette.
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw
from art92_common import PAL
W, H = 168, 176; CX = 84; FH = 176                                 # (FH: the full picture's height, whatever size is being painted)
ZONES = ['forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra']
L = np.array([-.52, -.62, .59]); L = L / np.linalg.norm(L)
YY, XX = np.mgrid[0:H, 0:W]
S, OX, OY = 1.0, 0.0, 0.0                                            # 1.25.0: how large it is drawn, and the corner of the picture it is drawn from. Everything is given in the full size's pixels and drawn at its own size, never scaled
def canvas(scale=1.0, ox=0.0, oy=0.0, w=168, h=176):
    """What is painted next: a piece of the full picture (from ox, oy), at a scale, on w x h pixels."""
    global S, OX, OY, W, H, XX, YY, PLACED
    S, OX, OY, W, H = scale, ox, oy, w, h; j, i = np.mgrid[0:h, 0:w]; XX = (i + .5) / scale + ox - .5; YY = (j + .5) / scale + oy - .5; PLACED = None
PLACED = None                                                        # what is being drawn is turned and moved (a head held to one side, a child's, further down): cos, sin, size, the point it turns about, how far it is moved
def place(angle=0.0, dx=0.0, dy=0.0, k=1.0, about=(84.0, 106.0)):
    """Whatever is drawn next is turned, made larger or smaller, and moved: a head held to one side. place() alone puts it straight again."""
    global XX, YY, PLACED
    j, i = np.mgrid[0:H, 0:W]; x = (i + .5) / S + OX - .5; y = (j + .5) / S + OY - .5; PLACED = None
    if angle or dx or dy or k != 1.0:
        c, s_ = math.cos(angle), math.sin(angle); PLACED = (c, s_, k, about, dx, dy); u, v = (x - about[0] - dx) / k, (y - about[1] - dy) / k; x, y = u * c + v * s_ + about[0], -u * s_ + v * c + about[1]
    XX, YY = x, y
def to(x, y):
    """Where a point of the drawing comes to stand."""
    if PLACED is None: return x, y
    c, s_, k, (ax, ay), dx, dy = PLACED; u, v = x - ax, y - ay; return (u * c - v * s_) * k + ax + dx, (u * s_ + v * c) * k + ay + dy
SHUT = False                                                         # eyes shut: the second picture of each, for a blink
INKS = {'white': ('petal_white', 3), 'shade': ('cloth_gray', 4), 'glint': ('cloth_white', 4), 'mouth': 'berry', 'teeth': ('cloth_white', 3)}      # what eyes and mouths are painted in. art360_faces.py takes colors no clothes are made of: those people's clothes change color in the game
def spl(pts, closed=True, n=10):
    """A smooth line through the points (Catmull-Rom)."""
    p = [np.array(q, float) for q in pts]; out = []; m = len(p)
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i - 1) % m], p[i], p[(i + 1) % m], p[(i + 2) % m]) if closed else (p[max(0, i - 1)], p[i], p[i + 1], p[min(m - 1, i + 2)])
        for k in range(n): t = k / n; out.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not closed: out.append(tuple(p[-1]))
    return out
def poly(pts, smooth=True):
    im = Image.new('L', (W * 4, H * 4)); q = [to(*p) for p in (spl(pts) if smooth else pts)]; ImageDraw.Draw(im).polygon([((x + .5 - OX) * S * 4, (y + .5 - OY) * S * 4) for x, y in q], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) > 127
def oval(cx, cy, rx, ry, rot=0.0):
    x = XX + .5 - cx; y = YY + .5 - cy
    if rot: c, s = math.cos(rot), math.sin(rot); x, y = x * c + y * s, -x * s + y * c
    return (x / rx) ** 2 + (y / ry) ** 2 <= 1.0
def box(x0, y0, x1, y1): return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
def stroke(pts, w0, w1=None, smooth=True):
    """A line that swells and tapers: w0 thick at its start, w1 at its end."""
    q = spl(pts, False, 14) if smooth and len(pts) > 2 else [(pts[0][0] + (pts[-1][0] - pts[0][0]) * k / 24, pts[0][1] + (pts[-1][1] - pts[0][1]) * k / 24) for k in range(25)] if len(pts) == 2 else pts
    w1 = w0 if w1 is None else w1; m = np.zeros((H, W), bool); n = max(1, len(q) - 1)
    for i, (x, y) in enumerate(q): r = max(.55 / S, (w0 + (w1 - w0) * i / n) / 2); m |= (XX + .5 - x) ** 2 + (YY + .5 - y) ** 2 <= r * r
    return m
def grow(m, n=1):
    for _ in range(n): q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m
def shrink(m, n=1): return ~grow(~m, n)


class Bust:
    def __init__(s): s.r = np.full((H, W), -1, int); s.t = np.zeros((H, W), int); s.names = []
    def id(s, ramp):
        if ramp not in s.names: s.names.append(ramp)
        return s.names.index(ramp)
    def part(s, m, ramp, c=None, r=None, amb=.30, k=.74, cuts=(.30, .54, .84), rim=True, lo=1, hi=4, clip=None):
        """One part: lit as a ball round c, r wide and tall (by itself, the box of the mask)."""
        if clip is not None: m = m & clip
        if not m.any(): return m
        ys, xs = np.nonzero(m)
        if c is None: c = ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2)
        if r is None: r = ((xs.max() - xs.min()) / 2 + 3, (ys.max() - ys.min()) / 2 + 3)
        nx = (XX + .5 - c[0]) / r[0]; ny = (YY + .5 - c[1]) / r[1]; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); v = amb + k * (nx * L[0] + ny * L[1] + nz * L[2])
        t = np.full((H, W), 1); [t.__iadd__((v > q).astype(int)) for q in cuts]; t = np.clip(t, lo, hi)
        s.r[m] = s.id(ramp); s.t[m] = t[m]
        if rim:
            e = m & ~shrink(m); lit = (nx * L[0] + ny * L[1]) > .32; s.t[e & ~lit] = 0; s.t[e & lit] = np.minimum(s.t[e & lit], 1)
        return m
    def flat(s, m, ramp, t, clip=None):
        if clip is not None: m = m & clip
        s.r[m] = s.id(ramp); s.t[m] = t; return m
    def tone(s, m, d, lo=0, hi=4): s.t[m] = np.clip(s.t[m] + d, lo, hi)
    def on(s, ramp): return s.r == (s.names.index(ramp) if ramp in s.names else -9)
    def line(s, pts, d=-1, w=1.1, w1=None, clip=None, lo=0, smooth=True):
        m = stroke(pts, w, w1, smooth); m = m & (s.r >= 0)
        if clip is not None: m &= clip
        s.tone(m, d, lo); return m
    def px(s, x, y, ramp, t):
        x, y = to(x, y); x, y = int((x - OX) * S), int((y - OY) * S)
        if 0 <= x < W and 0 <= y < H: s.r[y, x] = s.id(ramp); s.t[y, x] = t
    def dots(s, pts, ramp, t): [s.px(x, y, ramp, t) for x, y in pts]
    def image(s):
        """The colors, and a dark line round the whole of it."""
        a = np.zeros((H, W, 4), np.uint8); full = s.r >= 0; e = full & ~shrink(full); e[-1] = False
        for i, n in enumerate(s.names):
            ramp = PAL.ramp(n); m = s.r == i
            for t in range(5): q = m & (s.t == t); a[q] = (*ramp[min(t, len(ramp) - 1)][:3], 255)
        ink = PAL.col('ink', 0)
        for y, x in zip(*np.nonzero(e)): c = a[y, x, :3].astype(int); a[y, x, :3] = [int(v * .34 + w * .66) for v, w in zip(c, ink[:3])] if c.sum() > 250 else [int(v * .5 + w * .5) for v, w in zip(c, ink[:3])]
        # every pixel of the palette: the line is the nearest dark there is
        darks = np.array([PAL.col(r, 0)[:3] for r in PAL.ramps if r not in ('salt', 'fur_cream', 'cloth_white', 'marble')] + [ink[:3]], int)
        for y, x in zip(*np.nonzero(e)): d = ((darks - a[y, x, :3].astype(int)) ** 2).sum(1); a[y, x, :3] = darks[d.argmin()]
        return Image.fromarray(a, 'RGBA')


# ==================================================================== a face
def head(b, skin, w=31.0, jaw=1.0, chin=0.0, cheeks=0.0, ears=True, y=74, long=0.0):
    """The head: w half its width at the cheekbones; jaw how square (1 round); chin how far it comes to a point; cheeks how full; long: a longer face."""
    if ears:
        for sx in (-1, 1): b.part(oval(CX + sx * (w - .5), y + 9, 5.5, 8.0), skin, (CX - 8, y - 4), (46, 44)); b.line([(CX + sx * (w + 1), y + 5), (CX + sx * (w + 2.2), y + 9), (CX + sx * (w), y + 13)], -1, 1.0)
    pts = [(CX, y - 35), (CX + w * .62, y - 31), (CX + w * .96, y - 14), (CX + w, y + 3), (CX + w * (.92 + cheeks), y + 15), (CX + w * (.62 + .12 * jaw + cheeks), y + 26 + long * .7), (CX + w * .30 * jaw + 1, y + 33 + chin * .6 + long), (CX, y + 34 + chin + long)]
    m = poly(pts + [(2 * CX - x, yy) for x, yy in pts[-2:0:-1]]); b.part(m, skin, (CX - 9, y - 6), (w + 17, 50), amb=.37, k=.66, cuts=(.22, .46, .93)); b.face = m; b.fy = y; b.skin = skin; return m
def neck(b, skin, w=11.0, y0=98, y1=126):
    b.part(poly([(CX - w, y0), (CX + w, y0), (CX + w + 2, y1), (CX - w - 2, y1)], False), skin, (CX - 20, y0 + 6), (44, 40), amb=.12, k=.62)
MAN = 0                                                              # whose eyes: 0 a woman's or a girl's, 1 a boy's, 2 a man's
def mans_eye(b, cx, cy, iris, kind, look, lid, sk, big, f):
    """1.25.0: a man's eye: lower and smaller than a woman's, the iris half under a plain lid, no lashes and no flick at the corner, a fold over it. A boy's is
    rounder. (They had the women's eyes, and the player saw it at once.)"""
    side = -1 if cx < CX else 1; boy = MAN == 1; up, dn, w_ = {'narrow': (1.9, 2.0, 5.3), 'sleepy': (1.2, 2.4, 5.1)}.get(kind, (2.5, 2.3, 5.0)) if not boy else (3.4, 3.2, 5.0); y0 = cy + (1.4 if not boy else .9); k = big
    if SHUT:
        q = [(cx - 5.0 * k, y0 - .2), (cx - 2.4 * k, y0 + 1.6), (cx + 2.4 * k, y0 + 1.6), (cx + 5.0 * k, y0 - .2)]; b.tone(oval(cx, y0 - 1.2, 5.2 * k, 3.2) & f & b.on(sk), -1); b.flat(stroke(q, 1.3), lid, 0); return
    w = poly([(cx - w_ * k, y0 + .5), (cx - w_ * .62 * k, y0 - up * .86 * k), (cx, y0 - up * k), (cx + w_ * .62 * k, y0 - up * .86 * k), (cx + w_ * k, y0 + .5), (cx + w_ * .56 * k, y0 + dn * k), (cx - w_ * .56 * k, y0 + dn * k)]) & f
    b.flat(w, *INKS['white']); b.flat(w & ((YY < y0 - up * k + 1.6) | (abs(XX + .5 - cx) > (w_ - 1.6) * k)), *INKS['shade']); ir = (2.9 if not boy else 3.5) * k; ix, iy = cx + look[0] * .8, y0 + .1 + look[1] * .5
    i = oval(ix, iy, ir, ir + .3) & w; b.flat(i, iris, 1); b.flat(i & (YY > iy + .8), iris, 2); b.flat(i & ~shrink(i), iris, 0); b.flat(oval(ix, iy, 1.45 * k, 1.6 * k) & w, 'ink', 0); b.flat(box(int(ix) - 2, int(iy) - 2, int(ix) - (0 if boy else 1), int(iy) - 1) & w, *INKS['glint'])
    rim = grow(w) & ~w & f; b.flat(rim & (YY < y0 - up * .35 * k), lid, 0); b.tone(rim & (YY > y0 + dn * .5), -1)      # the edge of the lid, and a little shade under the eye
    if not boy: b.line([(cx - side * 3.4 * k, y0 - up * k - 2.6), (cx + side * .6 * k, y0 - up * k - 3.0), (cx + side * 4.6 * k, y0 - up * k - 1.6)], -1, 1.0, .8, clip=f & b.on(sk))      # the fold
    if kind == 'sleepy' and not boy: b.tone(oval(cx, y0 - up * k - 1.4, 5.0 * k, 1.6) & f & b.on(sk), -1)
def eye(b, cx, cy, iris, kind='round', look=(0, 0), lash=0, lid='hair_black', skin=None, big=1.0):
    """One eye. kind: round, narrow, sleepy, wide, smile (shut, an arc). look: where it looks, in pixels."""
    f = b.face if hasattr(b, 'face') else np.ones((H, W), bool); sk = skin or b.skin; side = -1 if cx < CX else 1
    if MAN and kind != 'smile': mans_eye(b, cx, cy, iris, kind, look, lid, sk, big, f); return
    if SHUT:                                                           # a blink: the lid down, its lashes on the cheek
        q = [(cx - 5.4, cy + .4), (cx - 2.6, cy + 3.0), (cx + 2.6, cy + 3.0), (cx + 5.4, cy + .4)]; b.tone(oval(cx, cy - .6, 5.6, 4.0) & f & b.on(sk), -1); b.flat(stroke(q, 1.9), lid, 0); b.flat(stroke([(cx + side * 5, cy + .8), (cx + side * (7 + lash), cy - .4)], 1.5, .9), lid, 0); return
    if kind == 'smile': b.flat(stroke([(cx - 5.5, cy + 1.5), (cx - 2.5, cy - 2), (cx + 2.5, cy - 2), (cx + 5.5, cy + 1.5)], 2.2), lid, 1); return
    ry = {'round': 6.2, 'wide': 7.4, 'narrow': 4.3, 'sleepy': 4.6, 'soft': 5.2}[kind] * big; rx = {'round': 5.4, 'wide': 6.2, 'narrow': 5.9, 'sleepy': 5.6, 'soft': 5.6}[kind] * big; y0 = cy + (1.2 if kind in ('narrow', 'sleepy') else .8 if kind == 'soft' else 0)
    w = oval(cx, y0, rx, ry)
    if kind in ('narrow', 'sleepy'): w &= YY >= y0 - ry + 2.2
    if kind == 'soft': w &= YY >= y0 - ry + 1.4                     # 1.25.0: at rest: the lid lies on the top of the iris
    b.flat(w, *INKS['white']); b.flat(w & (YY < y0 - ry + 3.4), *INKS['shade']); ix, iy = cx + look[0], y0 + look[1] + (.4 if kind != 'wide' else 0); ir = 3.9 * big
    i = oval(ix, iy, ir, min(ir + .9, ry + .4)) & w; b.flat(i, iris, 2); b.flat(i & (YY < iy - 1.2), iris, 1); b.flat(i & (YY > iy + 1.6), iris, 3); b.flat(i & ~shrink(i), iris, 0); b.flat(oval(ix, iy, 1.75 * big, 2.3 * big) & w, 'ink', 0)
    b.flat(box(int(ix) - 3, int(iy) - 4, int(ix) - 1, int(iy) - 2) & grow(w), *INKS['glint']); b.px(ix + 1, iy + 2, *INKS['glint'])
    up = grow(w) & ~w & (YY < y0 - ry * .25); b.flat(up, lid, 0); b.flat(grow(up) & ~w & (YY < y0 - ry * .5) & f, lid, 0 if kind in ('narrow', 'sleepy') else 1)
    b.flat(stroke([(cx + side * (rx - .5), y0 - ry * .45), (cx + side * (rx + 1.6 + lash), y0 - ry * .75 - lash * .6)], 1.8, 1.0), lid, 0)
    b.tone(grow(w) & ~w & (YY > y0 + ry * .55) & f, -1)
    if kind == 'sleepy': b.tone(box(int(cx - rx), int(y0 - ry - 1), int(cx + rx), int(y0 - ry + 2)) & f & ~w, -1)
def brow(b, cx, cy, ramp, w=7.0, tilt=0.0, arch=2.0, thick=3.0, t=1):
    side = -1 if cx < CX else 1; b.flat(stroke([(cx - side * w, cy + tilt * 1.0), (cx, cy - arch), (cx + side * w, cy + 1.0 - tilt * .4)], thick, thick * .45), ramp, t)
def nose(b, x, y, size=1.0, sk=None):
    sk = sk or b.skin; m = oval(x, y, 4.2 * size, 3.2 * size); b.tone(oval(x + 1.2, y + 1.6 * size, 4.0 * size, 2.6 * size) & b.face & ~oval(x - .6, y - .4, 3.6 * size, 2.6 * size), -1); b.tone(oval(x - 1.2, y - 1.2, 1.7 * size, 1.3 * size) & b.face, 1)
    if size > 1.1: b.tone((grow(m) & ~m) & (YY > y + 1) & b.face, -1)
def mouth(b, y, kind='smile', w=9.0, x=CX, lip=None):
    sk = b.skin
    if kind == 'grin':                                                 # open, the upper teeth showing
        m = poly([(x - w, y - 1.5), (x, y + .5), (x + w, y - 1.5), (x + w * .62, y + 6), (x, y + 8), (x - w * .62, y + 6)]); b.flat(m, INKS['mouth'], 0); b.flat(m & (YY < y + 2.6), *INKS['teeth']); b.flat(m & (YY > y + 5), INKS['mouth'], 2); e = grow(m) & ~m & b.face; b.flat(e & (YY < y + 1), sk, 0); b.tone(e, -1)
        for sx in (-1, 1): b.tone(oval(x + sx * (w + 1.6), y - 2.2, 1.3, 1.3), -1)
    elif kind == 'teeth':                                              # 1.25.0: a small open smile, no more than a line of teeth
        m = poly([(x - w * .72, y - .8), (x, y + .2), (x + w * .72, y - .8), (x + w * .50, y + 2.9), (x, y + 3.7), (x - w * .50, y + 2.9)]); b.flat(grow(m) & b.face, sk, 0); b.flat(m, *INKS['teeth']); b.flat(m & (YY > y + 2.7), INKS['mouth'], 1)
        for sx in (-1, 1): b.tone(oval(x + sx * (w * .72 + 1.8), y - 1.6, 1.2, 1.2), -1)
        b.tone(stroke([(x - 3, y + 7), (x + 3, y + 7)], 1.3), -1)
    elif kind == 'smirk':
        b.flat(stroke([(x - w * .7, y + 1.4), (x, y + 1.6), (x + w * .8, y - 1.6)], 1.7, 1.2), sk, 0); b.tone(oval(x + w * .8 + 1.4, y - 2.4, 1.3, 1.6), -1); b.tone(stroke([(x - 3, y + 5.2), (x + 3, y + 4.8)], 1.3), -1)
    elif kind == 'flat': b.flat(stroke([(x - w * .7, y + .4), (x, y - .2), (x + w * .7, y + .4)], 1.6), sk, 0); b.tone(stroke([(x - 3, y + 4.6), (x + 3, y + 4.6)], 1.3), -1)
    else:
        b.flat(stroke([(x - w * .8, y - 1.2), (x - w * .3, y + 1.6), (x + w * .3, y + 1.6), (x + w * .8, y - 1.2)], 1.6), sk, 0); b.tone(stroke([(x - 3, y + 5.4), (x + 3, y + 5.4)], 1.3), -1)
        for sx in (-1, 1): b.tone(oval(x + sx * (w * .8 + 1.4), y - 2, 1.2, 1.2), -1)
    if lip: b.flat(stroke([(x - w * .56, y + (2.4 if kind == 'smile' else 1.6)), (x, y + (3.2 if kind == 'smile' else 2.4)), (x + w * .56, y + (2.4 if kind == 'smile' else 1.6))], 1.7, .9) & b.face, lip[0], lip[1])      # a lower lip, as wide as the mouth nearly: a short one looked like a tongue
def blush(b, ramp='cloth_pink', t=3, y=90, dx=20, rx=5.0, ry=2.6):
    for sx in (-1, 1): m = oval(CX + sx * dx, y, rx, ry) & b.face & ((XX + YY) % 2 == 0); b.flat(m & b.on(b.skin), ramp, t)
def lines(b, pts_list, d=-1, w=1.1): [b.line(q, d, w, .6, clip=b.face) for q in pts_list]


# ==================================================================== clothes, hands and cards
def shoulders(b, ramp, w=60, y=122, slope=10, amb=.32, chest=0):
    """The trunk from the neck down."""
    m = poly([(CX - 13, y - 5), (CX - 32, y + 1), (CX - w * .86, y + slope), (CX - w, y + slope + 18), (CX - w - 3, FH + 8), (CX + w + 3, FH + 8), (CX + w, y + slope + 18), (CX + w * .86, y + slope), (CX + 32, y + 1), (CX + 13, y - 5)])
    b.body = (ramp, (CX - 18, y + 18), (w + 26, 74), amb, .74); return b.part(m, ramp, (CX - 18, y + 18), (w + 26, 74), amb=amb)
def folds(b, pts_list, d=-1, w=2.0, clip=None): [b.line(q, d, w, .7, clip=clip) for q in pts_list]
def cards(b, cx, cy, n=5, spread=.30, back='cloth_purple', cw=20, ch=29, lift=15.5):
    """A hand of cards fanned out, their backs to you: they come together at (cx, cy), in the palm."""
    for i in range(n):
        a = (i - (n - 1) / 2) * spread; x = cx + math.sin(a) * lift; y = cy - math.cos(a) * lift; c, s_ = math.cos(a), math.sin(a)
        u = (XX + .5 - x) * c + (YY + .5 - y) * s_; v = -(XX + .5 - x) * s_ + (YY + .5 - y) * c; m = (abs(u) <= cw / 2) & (abs(v) <= ch / 2) & ~((abs(u) > cw / 2 - 1.6) & (abs(v) > ch / 2 - 1.6)); k = i < n / 2
        b.flat(m, 'ink', 1); b.flat((abs(u) <= cw / 2 - 1) & (abs(v) <= ch / 2 - 1) & m, 'fur_cream', 3 if k else 2); f = (abs(u) <= cw / 2 - 2.4) & (abs(v) <= ch / 2 - 2.4); b.flat(f, back, 2 if k else 1)
        e = f & ~((abs(u) <= cw / 2 - 3.6) & (abs(v) <= ch / 2 - 3.6)); b.flat(e, back, 3 if k else 2); v2 = v + 4.5; d = abs(u) / 4.8 + abs(v2) / 6.6; b.flat(f & (d < 1.0), 'gold', 3 if k else 2); b.flat(f & (d < .56), back, 1)
# ---- a hand (1.24.1): modeled as one body, rounded bones that run into one another, and looked at from the front. It used to be a fist with four fingers laid on it.
# In pixels from the middle of the grip: x across, y down, z toward you. This is the right hand of somebody facing you, its back to you, the index finger on top.
WRIST = (-17.0, 8.4, .5)
FINGERS = [  # knuckle, middle joint, end joint, tip, and how thick it is at each
    [(-5.4, -7.0, 4.2), (2.0, -9.6, 7.0), (7.0, -9.8, 5.0), (9.6, -9.2, 2.6), 3.15, 2.85, 2.6, 2.3],
    [(-3.8, -2.0, 5.2), (4.2, -4.6, 8.0), (9.6, -4.8, 5.6), (12.4, -4.2, 2.8), 3.25, 2.95, 2.7, 2.4],
    [(-4.2, 3.0, 4.8), (3.6, .8, 7.4), (8.8, .6, 5.2), (11.4, 1.2, 2.6), 3.15, 2.85, 2.6, 2.3],
    [(-6.2, 7.6, 3.6), (.6, 6.2, 5.6), (4.8, 5.9, 4.2), (7.0, 6.3, 2.4), 2.85, 2.5, 2.3, 2.05]]
THUMB = [(-15.5, 5.0, -3.0), (-14.0, -3.0, -5.0), (-8.0, -11.0, -5.0)]                 # its root: the rest is behind the cards
def _bone(P, a, b_, ra, rb):
    a = np.array(a, float); ab = np.array(b_, float) - a; h = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - h[..., None] * ab, axis=-1) - (ra + (rb - ra) * h)
def _melt(a, b_, k): h = np.clip(.5 + .5 * (b_ - a) / k, 0, 1); return b_ + (a - b_) * h - k * h * (1 - h)      # two bodies with flesh between them
def _finger(P, f): return np.minimum(np.minimum(_bone(P, f[0], f[1], f[4], f[5]), _bone(P, f[1], f[2], f[5], f[6])), _bone(P, f[2], f[3], f[6], f[7]))
def _back(P):
    d = None
    for f in FINGERS: q = _bone(P, (WRIST[0] + 1.5, WRIST[1] + (f[0][1] - .4) * .32, WRIST[2]), f[0], 4.0, f[4] + .15); d = q if d is None else _melt(d, q, 3.0)
    return _melt(d, _bone(P, (WRIST[0] - 9, WRIST[1] + 5.0, -1), WRIST, 5.6, 5.0), 4.0)
def _hand(P): bk = _back(P); return np.min(np.stack([_melt(bk, _finger(P, f), 2.6) for f in FINGERS]), 0)
def _thumb(P): return _melt(_bone(P, WRIST, THUMB[0], 5.0, 4.4), np.minimum(_bone(P, THUMB[0], THUMB[1], 4.2, 3.6), _bone(P, THUMB[1], THUMB[2], 3.6, 3.0)), 3.0)
def _tilt(P, a): q = P.copy(); q[..., 0] = P[..., 0] * math.cos(a) + P[..., 1] * math.sin(a); q[..., 1] = -P[..., 0] * math.sin(a) + P[..., 1] * math.cos(a); return q
def cast(F, cx, cy, g, side, tilt, amb=.36, k=.74, dark=.42, ss=3):
    """Looks at a body from the front. For every pixel: is it there, how much light it has, the finger it belongs to, how far along that finger it is."""
    x0, x1, y0, y1 = max(0, int(cx - 40 * g)), min(W, int(cx + 40 * g)), max(0, int(cy - 26 * g)), min(H, int(cy + 30 * g)); o = (np.arange(ss) + .5) / ss
    gx, gy = np.meshgrid((np.arange(x0, x1)[:, None] + o).ravel(), (np.arange(y0, y1)[:, None] + o).ravel()); P = np.stack([(gx - cx) / g * -side, (gy - cy) / g, np.full(gx.shape, 14.0)], -1); f_ = lambda q: F(_tilt(q, tilt))
    on = np.ones(gx.shape, bool); hit = np.zeros(gx.shape, bool)
    for _ in range(50):
        if not on.any(): break
        d = np.full(gx.shape, 9.0); d[on] = f_(P[on]); near = on & (d < .04); hit |= near; on &= ~near; P[..., 2] = np.where(on, P[..., 2] - np.maximum(d * .85, .03), P[..., 2]); on &= P[..., 2] > -12
    q = P[hit]; f0 = f_(q); n = np.stack([f_(q + np.eye(3)[i] * .12) - f0 for i in range(3)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    v = amb + k * (n @ (L * np.array([-side, 1, 1]))) - dark * (1 - .5 * np.clip(f_(q + n * 1.4) / 1.4, 0, 1) - .5 * np.clip(f_(q + n * 3.2) / 3.2, 0, 1))
    qt = _tilt(q, tilt); fd = np.stack([_finger(qt, f) for f in FINGERS]); l = fd.argmin(0); kn = np.array([f[0] for f in FINGERS]); ax = (np.array([f[3] for f in FINGERS]) - kn)[l]; far = ((qt - kn[l]) * ax).sum(-1) / np.linalg.norm(ax, axis=-1)
    def pool(a): z = np.zeros(gx.shape); z[hit] = a; return z.reshape(y1 - y0, ss, x1 - x0, ss).sum((1, 3))
    c = pool(1.0); w = np.maximum(c, 1e-9)
    def out(a, z): r = np.full((H, W), z, float); r[y0:y1, x0:x1] = a; return r
    return out(c, 0) >= ss * ss * .5, out(pool(v) / w, 0), out(np.stack([pool((l == i).astype(float)) for i in range(4)]).argmax(0), -1).astype(int), out(pool(far) * g / w, -99)
def flesh(b, m, v, skin):
    t = np.full((H, W), 1); [t.__iadd__((v > q).astype(int)) for q in (.30, .54, .84)]; b.r[m] = b.id(skin); b.t[m] = t[m]
def rim(b, m, v): e = m & ~shrink(m); lit = v > .62; b.t[e & ~lit] = 0; b.t[e & lit] = np.minimum(b.t[e & lit], 1)
def hold(b, cx, cy, skin, arm=None, ramp=None, w0=26, w1=19, cuff=None, back='cloth_purple', side=-1, big=1.0, n=5, spread=.30, amb=.30, pattern=None, nail=None, tilt=-.06):
    """Somebody holding their cards: the arm, the fan, and the hand it stands in. The faces are toward them, so what you see is the back of the hand and the
    fingers across the backs of the cards; the thumb is on the far side. side: which side of you the arm comes in from (-1 the left, their right hand)."""
    if not getattr(b, 'hands', True): return
    g = big * 1.04; sd = side; A = np.array([cx + sd * 27 * big, cy + 14.5 * big]); B = np.array([cx + sd * 13 * big, cy + 7.5 * big]); u = (B - A) / np.hypot(*(B - A)); v_ = np.array([-u[1], u[0]])      # where the sleeve ends, the wrist, and the way from one to the other
    m, v, l, s = cast(_hand, cx, cy, g, sd, tilt); th, tv, _, _ = cast(_thumb, cx, cy, g, sd, tilt)
    if not arm: far = (XX + .5 - A[0]) * u[0] + (YY + .5 - A[1]) * u[1]; m = m & (far > 3 * big); th = th & (far > 3 * big)      # (whoever has a bare arm has drawn it down to here)
    flesh(b, th, tv, skin); rim(b, th, tv)
    cards(b, cx, cy + 1, n, spread, back)
    flesh(b, m, v, skin)
    lift = lambda a, k: np.roll(a, k, 0)
    cr = m & lift(m, 1) & (lift(l, 1) != l) & (l > 0); b.t[cr & (s > 1.2 * g)] = np.minimum(b.t[cr & (s > 1.2 * g)], 1); b.t[cr & (s > 4.5 * g)] = 0      # between two fingers: nothing at the knuckles, then a line that deepens toward the tips
    rim(b, m, v); gap = ~m & lift(m, 1) & lift(m, -1); b.flat(gap, skin, 0); m = m | gap      # no specks of card between two fingertips
    for f in FINGERS:                                                    # the nails, each on the end of its finger
        x, y, c, s_ = f[3][0] - .6, f[3][1] - .5, math.cos(tilt), math.sin(tilt); nx, ny = cx + (x * c - y * s_) * g * -sd, cy + (x * s_ + y * c) * g; k = oval(nx, ny, 1.9 * g, 1.35 * g, -.1 * sd) & m
        if nail: b.flat(k, nail, 3)
        else: b.flat(k, skin, 4)
    if arm: sleeve(b, arm + [tuple(A)], ramp, w0, w1, None, amb)
    if pattern: pattern(b)
    if cuff: h = w1 * .5 + 1.6; b.part(poly([tuple(A - u * 3 + v_ * h), tuple(A + u * 5 + v_ * (h + .6)), tuple(A + u * 5 - v_ * (h + .6)), tuple(A - u * 3 - v_ * h)], False), cuff, tuple(A + v_ * 2 - u * 2), (10, h + 6), amb=.46); b.line([tuple(A + u * 2.6 + v_ * h), tuple(A + u * 2.6 - v_ * h)], -1, 1.0, .8)
def sleeve(b, pts, ramp, w0=26, w1=18, cuff=None, amb=.30, grown=True):
    """An arm: from the shoulder, round the elbow, to the wrist. 1.25.0: it grows out of the shoulder. Up there it has the body's own light and no line
    round it, and whatever is worn over the shoulder (a vest, a shawl, fur) stays on top; the line that parts it from the body starts under the arm and
    deepens toward the hand. (It was a shape of its own laid on the body: a ball on every shoulder.)"""
    q = stroke(pts, w0, w1); body = getattr(b, 'body', None); b.arm = q
    if not q.any(): return
    if not grown or not body or body[0] != ramp: b.part(q, ramp, None, None, amb=amb); b.arm = q; far = np.ones((H, W))
    else:
        c_ = spl(pts, False, 14) if len(pts) > 2 else [(pts[0][0] + (pts[-1][0] - pts[0][0]) * k / 24, pts[0][1] + (pts[-1][1] - pts[0][1]) * k / 24) for k in range(25)]; n = len(c_) - 1
        d = np.stack([(XX + .5 - x) ** 2 + (YY + .5 - y) ** 2 for x, y in c_]); far = d.argmin(0) / n                 # how far along the arm: 0 the shoulder, 1 the wrist
        cloth = b.on(ramp); worn = q & (b.r >= 0) & ~cloth & (far < .5); worn = worn | (grow(worn) & q & ~cloth & (far < .5)); hull = (b.r >= 0) | q
        near = (XX + .5 - pts[0][0]) ** 2 + (YY + .5 - pts[0][1]) ** 2 < (w0 * 1.25) ** 2; k_ = max(1, int(round(5 * S))); fill = shrink(grow(hull, k_), k_) & near & ~hull; q = (q | fill) & ~worn      # no notch where the arm leaves the shoulder
        def light(c, r, a, k): nx = (XX + .5 - c[0]) / r[0]; ny = (YY + .5 - c[1]) / r[1]; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); return a + k * (nx * L[0] + ny * L[1] + nz * L[2])
        low = q & (far > .3); yl, xl = np.nonzero(low if low.any() else q); Xl, Yl = XX[yl, xl], YY[yl, xl]
        va = light(((Xl.min() + Xl.max()) / 2, (Yl.min() + Yl.max()) / 2), ((Xl.max() - Xl.min()) / 2 + 3, (Yl.max() - Yl.min()) / 2 + 3), amb, .74); vb = light(body[1], body[2], body[3], body[4]); h = np.clip((far - .10) / .42, 0, 1); h = h * h * (3 - 2 * h); v = vb * (1 - h) + va * h
        t = np.full((H, W), 1); [t.__iadd__((v > z).astype(int)) for z in (.30, .54, .84)]; b.r[q] = b.id(ramp); b.t[q] = t[q]
        out = np.zeros((H, W), bool); solid = b.r >= 0
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): z = np.roll(~solid, sh, ax); out |= z
        out[:, 0] = out[:, -1] = False; out[-1] = False; e = q & ~shrink(q | worn); b.t[q & out] = 0; inn = e & ~out                                        # round the outside always; against the body only from under the arm on
        b.t[inn & (far > .44)] = 0; b.t[inn & (far > .30) & (far <= .44)] = np.minimum(b.t[inn & (far > .30) & (far <= .44)], 1); b.arm = q
        x0, y0 = pts[len(pts) // 2 - (1 if len(pts) % 2 == 0 else 0)]; b.line([(x0 + w0 * .36, y0 - w0 * .30), (x0 + w0 * .12, y0 - w0 * .06), (x0 - w0 * .16, y0 + w0 * .02)], -1, 1.7, .7, clip=q); b.line([(x0 + w0 * .40, y0 - w0 * .02), (x0 + w0 * .14, y0 + w0 * .14)], -1, 1.5, .6, clip=q)      # the creases in the bend of it
    if cuff:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]; d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d; h = w1 / 2 + 1.5
        b.part(poly([(x1 - ux * 1 + uy * h, y1 - uy * 1 - ux * h), (x1 + ux * 6 + uy * h, y1 + uy * 6 - ux * h), (x1 + ux * 6 - uy * h, y1 + uy * 6 + ux * h), (x1 - ux * 1 - uy * h, y1 - uy * 1 + ux * h)], False), cuff, None, None, amb=.42)
def lock(b, pts, ramp, w0, w1, shine=True, amb=.30):
    """One lock of hair, thick at its root."""
    m = stroke(pts, w0, w1); b.part(m, ramp, None, None, amb=amb)
    if shine and w0 > 5: q = spl(pts, False, 8); q = [(x - w0 * .18, y) for x, y in q[len(q) // 5:len(q) * 3 // 5]]; b.tone(stroke(q, 1.3, .8, False) & m, 1)
    return m
def braid(b, pts, ramp, w=12, tie='cloth_red', tail=10):
    """Strands laid over one another from side to side, thinner toward the end, a tie and a tuft."""
    q = spl(pts, False, 12); d = [0]
    for a, c in zip(q, q[1:]): d.append(d[-1] + math.hypot(c[0] - a[0], c[1] - a[1]))
    n = max(4, int(d[-1] / (w * .40)))
    def at(u): k = next((i for i, v in enumerate(d) if v >= u), len(d) - 1); k = max(1, k); a, c = q[k - 1], q[k]; return a[0], a[1], math.atan2(c[1] - a[1], c[0] - a[0])
    b.part(stroke(q, w * .8, w * .5), ramp, None, None, amb=.1)
    for i in range(n):
        x, y, ang = at(d[-1] * i / n); r = w * (1 - .38 * i / n) / 2; sx = 1 if i % 2 else -1; b.part(oval(x - math.sin(ang) * sx * r * .5, y + math.cos(ang) * sx * r * .5, r * 1.05, r * .66, ang - sx * .62), ramp, (x - 3, y - 3), (r * 2.2, r * 2.2), amb=.34)
    x, y = q[-1]; b.part(poly([(x - 2.5, y + 1), (x + 2.5, y + 1), (x + 4, y + tail - 2), (x, y + tail + 1), (x - 4, y + tail - 2)]), ramp); b.part(oval(x, y, w * .36, 3.0), tie, amb=.45)
def fur(b, pts, ramp='fur_cream', r=9.0, seed=3):
    """A thick edge of fur along a line: tufts laid over one another, each with its own light."""
    rnd = np.random.RandomState(seed); q = spl(pts, False, 9)
    for k, (x, y) in enumerate(q[::2]):
        for _ in range(2): dx, dy = rnd.uniform(-r * .45, r * .45), rnd.uniform(-r * .4, r * .4); b.part(oval(x + dx, y + dy, r * rnd.uniform(.55, .8), r * rnd.uniform(.45, .62), rnd.uniform(-.8, .8)), ramp, (x + dx - 2, y + dy - 3), (r * 1.1, r * .95), amb=.44, rim=False)
    m = grow(stroke(q, r * 1.6)) & b.on(ramp)
    for _ in range(int(len(q) * 1.3)): x, y = q[rnd.randint(len(q))]; x += rnd.uniform(-r * .8, r * .8); y += rnd.uniform(-r * .7, r * .7); b.line([(x, y), (x + rnd.uniform(-2, 3), y + rnd.uniform(3, 6))], -1, 1.2, .6, clip=m)
def specs(b, y, ramp='gold', r=9.0, dx=15, t=3, glint=True):
    """Round spectacles."""
    for sx in (-1, 1):
        m = oval(CX + sx * dx, y, r, r); e = m & ~shrink(m, 1); b.flat(e, ramp, t); b.flat(e & (YY > y + r * .4), ramp, max(1, t - 1)); b.flat(stroke([(CX + sx * (dx + r - 1), y - 2), (CX + sx * (dx + r + 7), y - 4)], 1.6), ramp, max(1, t - 1), clip=b.r >= 0)
        if glint: b.flat(stroke([(CX + sx * dx - 5, y + 3), (CX + sx * dx - 2.4, y - 1)], 1.2) & shrink(m, 1) & b.on(b.skin), *INKS['glint'])
    b.flat(stroke([(CX - dx + r - .5, y - 1.5), (CX, y - 3.4), (CX + dx - r + .5, y - 1.5)], 1.6), ramp, t)
def goggles(b, y, lens='crystal_blue', dx=15, r=10.5, strap='cloth_black', w=36):
    """Goggles pushed up on the brow."""
    st = poly([(CX - w, y - 5), (CX - w * .5, y - 3), (CX + w * .5, y - 3), (CX + w, y - 5), (CX + w, y + 5), (CX + w * .5, y + 4), (CX - w * .5, y + 4), (CX - w, y + 5)], False) & (b.r >= 0); b.part(st, strap, (CX - 10, y - 4), (w + 20, 16), amb=.35)
    b.part(poly([(CX - 6, y - 2.5), (CX + 6, y - 2.5), (CX + 6, y + 2.5), (CX - 6, y + 2.5)], False), 'brass')
    for sx in (-1, 1):
        x = CX + sx * dx; b.part(oval(x, y, r, r * .86), 'brass', (x - 2, y - 3), (r + 3, r + 1), amb=.38); m = oval(x, y, r - 3, (r - 3) * .84); b.flat(m, lens, 2); b.flat(m & (YY > y + 1), lens, 3); b.flat(m & ~shrink(m), lens, 0); b.flat(oval(x - 3, y - 2.4, 2.6, 1.6) & m, 'cloth_white', 4); b.flat(oval(x + 3, y + 2.6, 1.2, .9) & m, 'cloth_white', 3)
        for a in (.6, 2.2, 3.9, 5.4): b.px(x + math.cos(a) * (r - 1.6), y + math.sin(a) * (r - 1.6) * .86, 'brass', 0)


# ==================================================================== the eleven
def forest(b):
    """Hattie Briggs: ginger, freckled, a green kerchief with white dots, an apron over a white blouse, a sprig of leaves behind her ear. An easy smile."""
    sk = 'skin_1'; hr = 'hair_ginger'
    neck(b, sk); tr = shoulders(b, 'cloth_white', 56)
    folds(b, [[(44, 140), (50, 152), (48, 170)], [(120, 138), (116, 152), (121, 172)], [(56, 130), (60, 142), (58, 160)]], clip=tr)
    bib = poly([(62, 134), (106, 134), (110, FH + 4), (58, FH + 4)], False); b.part(bib, 'reed', (76, 146), (44, 56)); b.part(poly([(61, 132), (107, 132), (107, 138), (61, 138)], False), 'reed', (78, 130), (50, 10), amb=.5)
    for x0, x1 in ((64, 60), (104, 108)): b.part(poly([(x0 - 3, 136), (x0 + 3, 136), (x1 + 4, 118), (x1 - 2, 118)], False), 'reed')
    for x in (64, 104): b.part(oval(x, 135, 2.6, 2.6), 'brass')
    for sx, q in ((-1, [(70, 118), (56, 122), (60, 133), (74, 126)]), (1, [(98, 118), (112, 122), (108, 133), (94, 126)])): b.part(poly(q, False), 'cloth_white', None, None, amb=.44)
    braid(b, [(116, 92), (123, 106), (124, 122), (118, 140)], hr, 14, 'cloth_green')
    head(b, sk, 30, .92, 0, .02)
    b.part(poly([(53, 70), (54, 50), (68, 44), (100, 44), (114, 50), (115, 70), (109, 82), (106, 66), (97, 57), (88, 62), (78, 56), (68, 63), (62, 66), (58, 82)]), hr, (72, 52), (44, 32))
    for q in ([(62, 56), (58, 66), (57, 78)], [(76, 52), (72, 58), (68, 62)], [(92, 52), (90, 58), (88, 61)], [(106, 56), (109, 66), (110, 78)], [(84, 50), (80, 55)]): b.line(q, -1, 1.4, .8)
    k = poly([(49, 60), (50, 44), (60, 30), (78, 23), (96, 24), (112, 33), (119, 48), (119, 61), (104, 52), (84, 49), (64, 52)]); b.part(k, 'cloth_green', (70, 34), (50, 38), amb=.34)
    folds(b, [[(116, 54), (104, 44), (92, 40)], [(112, 46), (102, 36), (90, 32)], [(52, 54), (62, 46), (72, 44)]], clip=k)
    for x, y in ((66, 38), (80, 31), (96, 35), (108, 45), (57, 50), (74, 45), (90, 45), (104, 54), (88, 26)): b.flat(oval(x, y, 1.8, 1.8) & k, 'cloth_white', 4 if x < 90 else 3)
    b.part(poly([(116, 54), (124, 50), (130, 56), (122, 62)]), 'cloth_green'); b.part(poly([(117, 60), (126, 66), (124, 76), (118, 70)]), 'cloth_green')
    for q in ([(52, 66), (44, 58), (40, 48)], [(51, 68), (42, 66), (35, 60)], [(52, 70), (45, 73), (38, 74)]): b.flat(stroke(q, 1.4), 'reed', 0); x, y = q[-1]; mx, my = q[1]; b.part(oval(x, y, 5.5, 3.2, math.atan2(y - my, x - mx)), 'reed', (x - 1, y - 1), (8, 6))
    for x in (69, 99): eye(b, x, 81, 'cloth_green', 'soft', (0, 0), 1, hr)
    brow(b, 68, 70.5, hr, 6.5, 0, 2.0, 2.6); brow(b, 100, 70.5, hr, 6.5, 0, 2.0, 2.6); nose(b, 84, 91, .9); mouth(b, 100, 'smile', 9); blush(b, 'magic_red', 4, 92, 20, 4.6, 2.2)
    b.dots([(62, 91), (66, 94), (70, 91), (74, 94), (94, 94), (98, 91), (102, 94), (106, 91), (80, 88), (88, 88)], sk, 0)
    hold(b, 88, 151, sk, [(36, 138), (29, 158), (44, 169)], 'cloth_white', 26, 20, 'cloth_white')
def autumn(b):
    """Walt Bixby: round and jolly, a big brown mustache, a straw hat with the bee net turned up over its brim, a cream suit, and a bee that will not leave him."""
    sk = 'skin_2'; hr = 'hair_brown'
    for sx in (-1, 1):
        n = poly([(CX + sx * 30, 46), (CX + sx * 60, 48), (CX + sx * 58, 92), (CX + sx * 50, 122), (CX + sx * 34, 118), (CX + sx * 38, 84)]); b.part(n, 'cloth_gray', (CX - 10, 60), (76, 74), amb=.42, k=.5)
        g = n & (((XX + YY * 2) % 6 == 0) | ((XX - YY * 2) % 6 == 0)); b.tone(g, -1, 1)
    neck(b, sk, 14); tr = shoulders(b, 'fur_cream', 66, 122, 8)
    folds(b, [[(34, 142), (42, 154), (40, 172)], [(132, 140), (126, 154), (130, 172)]], clip=tr)
    v = poly([(56, 124), (76, 122), (84, 150), (92, 122), (112, 124), (118, FH + 6), (50, FH + 6)], False); b.part(v, 'cloth_yellow', (74, 138), (48, 60)); b.line([(84, 148), (84, FH)], -2, 1.4)
    for y in (156, 168): b.part(oval(88, y, 2.4, 2.4), 'wood')
    for sx in (-1, 1): b.part(poly([(CX, 124), (CX + sx * 14, 116), (CX + sx * 24, 126), (CX + sx * 12, 137)], False), 'fur_cream', None, None, amb=.46)
    for k, (x, y) in enumerate(((104, 142), (110, 145.4), (104, 148.8))): b.part(poly([(x + 3.6 * math.cos(a * math.pi / 3), y + 3.6 * math.sin(a * math.pi / 3)) for a in range(6)], False), 'gold', None, None, amb=.5)
    head(b, sk, 34, 1.12, -1, .06)
    for sx in (-1, 1): b.part(poly([(CX + sx * 36, 52), (CX + sx * 37, 72), (CX + sx * 32, 84), (CX + sx * 28, 70), (CX + sx * 24, 58)]), hr)
    b.part(poly([(52, 60), (60, 52), (84, 48), (108, 52), (116, 60), (104, 60), (96, 65), (86, 59), (76, 65), (66, 59)]), hr)
    cr = poly([(54, 50), (56, 30), (66, 18), (84, 14), (102, 18), (112, 30), (114, 50), (84, 54)]); b.part(cr, 'straw', (74, 26), (40, 36), amb=.34); b.part(poly([(53, 46), (84, 50), (115, 46), (115, 53), (84, 57), (53, 53)]), 'wood_dark', (74, 44), (50, 14), amb=.35)
    for q in ([(62, 24), (60, 44)], [(74, 17), (72, 46)], [(94, 17), (96, 46)], [(106, 24), (108, 44)]): b.line(q, -1, 1.0, clip=cr)
    br = oval(CX, 53, 62, 11.5); b.part(br, 'straw', (70, 46), (76, 18), amb=.40); b.part(oval(CX, 50.5, 33, 5.4), 'wood_dark', (74, 46), (44, 10), amb=.2); b.part(poly([(54, 50), (55, 40), (113, 40), (114, 50), (84, 54.5)]) & cr, 'straw', (74, 26), (40, 36), amb=.34); b.part(poly([(53, 45), (84, 48.5), (115, 45), (115, 51), (84, 55), (53, 51)]), 'wood_dark', (74, 44), (50, 14), amb=.35)
    for k in range(16): a = math.pi * (k + .5) / 16; b.line([(CX + math.cos(a) * 40, 54 + math.sin(a) * 6), (CX + math.cos(a) * 60, 54 + math.sin(a) * 10.5)], -1, 1.0, clip=b.on('straw'))
    nt = poly([(26, 48), (44, 42), (84, 40), (124, 42), (142, 48), (132, 40), (112, 33), (84, 31), (56, 33), (36, 40)]); b.part(nt, 'cloth_gray', (76, 36), (70, 18), amb=.5, k=.4); b.tone(nt & (((XX + YY * 2) % 6 == 0) | ((XX - YY * 2) % 6 == 0)), -1, 1)
    for x in (68, 100): eye(b, x, 82, 'cloth_brown', 'soft', (0, 0), 0, hr)
    brow(b, 67, 74.5, hr, 7.4, 0, 1.6, 4.2); brow(b, 101, 74.5, hr, 7.4, 0, 1.6, 4.2); blush(b, 'leaf_red', 4, 94, 22, 5, 2.4); nose(b, 84, 93, 1.4)
    lines(b, [[(57, 85), (60, 88)], [(111, 85), (108, 88)]])
    b.flat(stroke([(76, 108.5), (84, 111), (92, 108.5)], 2.2), sk, 0)
    for sx in (-1, 1): b.part(poly([(CX - sx * .5, 98), (CX + sx * 8, 97), (CX + sx * 18, 102), (CX + sx * 25, 99), (CX + sx * 22, 108), (CX + sx * 11, 110), (CX, 105)]), hr, (CX + sx * 10 - 4, 99), (18, 13), amb=.38); b.line([(CX + sx * 3, 101), (CX + sx * 12, 105), (CX + sx * 20, 104)], -1, 1.0)
    x, y = 128, 26; b.flat(oval(x + 3, y - 4.4, 3.6, 2.4, -.5), 'ice', 4); b.flat(oval(x - 1, y - 5, 3.4, 2.4, .4), 'ice', 3); b.part(oval(x, y, 5.2, 3.8), 'gold', None, None, amb=.6); b.flat(box(x - 2, y - 3, x, y + 4) & oval(x, y, 5.2, 3.8), 'ink', 1); b.flat(box(x + 2, y - 3, x + 4, y + 4) & oval(x, y, 5.2, 3.8), 'ink', 1); b.px(x - 4, y - 1, 'ink', 0)
    hold(b, 88, 152, sk, [(30, 142), (23, 160), (40, 170)], 'fur_cream', 30, 22, 'cloth_yellow', big=1.06)
def coast(b):
    """Captain Dyer: weathered, gray hair in a braid, a white cap with an anchor, a navy coat with gold on the shoulders. She has seen worse than you."""
    sk = 'skin_4'; hr = 'hair_gray'
    neck(b, sk); tr = shoulders(b, 'cloth_navy', 60, 121, 7); folds(b, [[(38, 146), (46, 156), (44, 172)], [(128, 142), (122, 156), (126, 172)]], clip=tr)
    b.part(poly([(70, 116), (98, 116), (94, FH + 4), (74, FH + 4)], False), 'cloth_white', (78, 130), (26, 54), amb=.36); b.line([(84, 128), (84, FH)], -1, 1.0)
    for sx in (-1, 1): b.part(poly([(CX + sx * 12, 114), (CX + sx * 27, 118), (CX + sx * 32, 134), (CX + sx * 20, 140), (CX + sx * 13, 164), (CX + sx * 9, 134)], False), 'cloth_navy', (CX - 16, 118), (62, 50), amb=.44); b.part(poly([(CX + sx * 3, 118), (CX + sx * 14, 113), (CX + sx * 17, 121), (CX + sx * 9, 129)], False), 'cloth_white', None, None, amb=.46)
    for sx in (-1, 1):
        ep = poly([(CX + sx * 38, 121), (CX + sx * 60, 127), (CX + sx * 63, 136), (CX + sx * 40, 131)]); b.part(ep, 'gold', None, None, amb=.44)
        for k in range(6): x = CX + sx * (42 + k * 3.8); b.part(stroke([(x, 131 + k * .9), (x + sx * .6, 139 + k * .9)], 3.0, 2.4), 'gold', None, None, amb=.46)
    for y in (144, 156, 168):
        for sx in (-1, 1): b.part(oval(CX + sx * 25, y, 3.2, 3.2), 'gold', None, None, amb=.5)
    braid(b, [(114, 90), (122, 104), (124, 122), (116, 142)], hr, 15, 'cloth_red')
    head(b, sk, 30, 1.0, 1)
    b.part(poly([(53, 76), (53, 54), (66, 46), (102, 46), (115, 54), (115, 76), (110, 84), (106, 68), (98, 60), (84, 62), (70, 60), (62, 68), (58, 84)]), hr, (74, 54), (44, 36), amb=.34)
    for q in ([(62, 56), (57, 68), (57, 80)], [(106, 56), (111, 68), (111, 80)], [(74, 52), (68, 58)], [(94, 52), (100, 58)], [(84, 52), (84, 60)]): b.line(q, -1, 1.4, .8)
    for q in ([(60, 58), (56, 70)], [(100, 53), (106, 60)]): b.line(q, 1, 1.4, .8)
    tp = poly([(46, 38), (50, 24), (66, 16), (84, 14), (102, 16), (118, 24), (122, 38), (112, 46), (84, 48), (56, 46)]); b.part(tp, 'cloth_white', (72, 22), (52, 32), amb=.40); folds(b, [[(54, 34), (70, 38), (98, 38), (114, 34)], [(66, 20), (62, 32)], [(102, 20), (108, 31)]], clip=tp)
    bd = poly([(53, 40), (84, 43), (115, 40), (116, 54), (84, 57), (52, 54)], False); b.part(bd, 'cloth_navy', (72, 44), (46, 18), amb=.36); b.flat(stroke([(53, 54), (84, 57), (115, 54)], 2.0), 'gold', 3); b.flat(stroke([(53, 41), (84, 44), (115, 41)], 1.4), 'gold', 2)
    vz = poly([(54, 55), (84, 58), (114, 55), (112, 62), (98, 67), (84, 68.5), (70, 67), (56, 62)]); b.part(vz, 'cloth_black', (74, 56), (40, 16), amb=.36); b.line([(62, 60), (78, 63)], 2, 1.4, .7)
    b.part(oval(84, 48, 7, 7), 'gold', None, None, amb=.5); b.flat(stroke([(84, 44), (84, 52)], 1.4), 'cloth_navy', 0); b.flat(stroke([(80, 49), (81.6, 51.6), (84, 52.6), (86.4, 51.6), (88, 49)], 1.4), 'cloth_navy', 0); b.flat(stroke([(82, 46), (86, 46)], 1.2, None, False), 'cloth_navy', 0)
    b.tone((YY < 72) & b.on(sk) & b.face, -1, 1)
    for x in (69, 99): eye(b, x, 82, 'slate', 'narrow', (1, 0), 0, 'hair_black')
    brow(b, 68, 74, hr, 7, 1.2, 1.2, 3.4, 1); brow(b, 100, 70, hr, 7, 0, 3.0, 3.4, 1); nose(b, 84, 93, 1.15); mouth(b, 101, 'smirk', 10)
    lines(b, [[(56, 83), (60, 85)], [(56, 88), (60, 88)], [(108, 85), (112, 83)], [(108, 88), (112, 88)], [(74, 95), (71, 100)], [(94, 95), (97, 100)]])
    hold(b, 88, 152, sk, [(34, 142), (27, 160), (43, 170)], 'cloth_navy', 28, 21, 'cloth_white', pattern=lambda q: q.flat(stroke([(53, 155), (56, 175)], 2.0), 'gold', 3, clip=q.on('cloth_navy')))
def swamp(b):
    """Otis Pickett: old and thin, a yellow oilskin hat and coat, a white beard down his chest with a reed caught in it, eyes half shut. He misses nothing."""
    sk = 'skin_3'; hr = 'salt'; oil = 'cloth_yellow'
    neck(b, sk, 10); tr = shoulders(b, oil, 54, 124, 12); folds(b, [[(42, 146), (50, 158), (47, 174)], [(122, 144), (116, 158), (120, 174)], [(58, 136), (62, 150)]], clip=tr)
    for sx in (-1, 1): b.part(poly([(CX + sx * 8, 116), (CX + sx * 26, 119), (CX + sx * 34, 132), (CX + sx * 18, 142)], False), oil, (CX - 12, 118), (50, 34), amb=.44)
    for sx in (-1, 1): lock(b, [(CX + sx * 27, 66), (CX + sx * 33, 88), (CX + sx * 32, 112), (CX + sx * 36, 130)], hr, 13, 6)
    for sx in (-1, 1): lock(b, [(CX + sx * 25, 68), (CX + sx * 28, 90), (CX + sx * 25, 110), (CX + sx * 28, 124)], hr, 9, 4)
    head(b, sk, 27, .9, 0, 0, True, 74, 2)
    bd = poly([(57, 86), (62, 98), (70, 101), (84, 98), (98, 101), (106, 98), (111, 86), (113, 104), (108, 124), (99, 142), (90, 158), (84, 166), (78, 158), (69, 142), (60, 124), (55, 104)]); b.part(bd, hr, (74, 104), (40, 72), amb=.34)
    for q in ([(62, 98), (66, 120), (76, 144)], [(70, 104), (74, 126), (82, 150)], [(106, 98), (102, 120), (93, 144)], [(98, 104), (95, 126), (87, 152)], [(84, 112), (84, 134), (85, 156)], [(58, 104), (62, 124)], [(110, 104), (106, 124)]): b.line(q, -1, 1.7, .7)
    for q in ([(66, 104), (70, 124), (78, 146)], [(80, 114), (81, 136)], [(91, 112), (90, 132)]): b.line(q, 1, 1.5, .7)
    b.flat(stroke([(77, 106.5), (84, 108.5), (91, 106.5)], 2.6), sk, 0)
    for sx in (-1, 1): b.part(poly([(CX, 99), (CX + sx * 9, 97), (CX + sx * 19, 103), (CX + sx * 23, 112), (CX + sx * 11, 108), (CX + sx * 1, 105)]), hr, (CX + sx * 9 - 4, 98), (18, 14), amb=.42); b.line([(CX + sx * 3, 101.5), (CX + sx * 13, 104), (CX + sx * 20, 109)], -1, 1.0)
    for x in (70, 98): eye(b, x, 82, 'cloth_green', 'sleepy', (1, 0), 0, 'wood_dark')
    for sx in (-1, 1): b.part(poly([(CX + sx * 5, 74), (CX + sx * 13, 69), (CX + sx * 24, 72), (CX + sx * 28, 79), (CX + sx * 20, 77), (CX + sx * 10, 78)]), hr, None, None, amb=.44)
    b.part(poly([(80, 82), (88, 82), (91, 92), (89, 98), (84, 99.5), (79, 98), (77, 92)]), sk, (81, 88), (13, 13), amb=.42, cuts=(.26, .46, .8)); lines(b, [[(60, 88), (64, 91)], [(104, 91), (108, 88)], [(72, 64), (84, 62.5), (96, 64)], [(74, 60), (84, 59), (94, 60)]])
    br = poly([(24, 62), (40, 50), (62, 47), (84, 46), (106, 47), (128, 50), (144, 62), (134, 66), (116, 60), (84, 57), (52, 60), (34, 66)]); b.part(br, oil, (74, 48), (74, 24), amb=.38); cr = poly([(52, 52), (53, 32), (64, 18), (84, 13), (104, 18), (115, 32), (116, 52), (84, 55)]); b.part(cr, oil, (72, 24), (42, 40), amb=.34)
    for q in ([(70, 17), (64, 34), (63, 51)], [(98, 17), (104, 34), (105, 51)], [(84, 14), (84, 53)]): b.line(q, -1, 1.6)
    b.line([(66, 24), (60, 36), (59, 48)], 1, 2.0, 1.0, clip=cr); b.line([(30, 60), (48, 53), (70, 50)], 1, 1.6, .8, clip=br); b.flat(stroke([(53, 51), (84, 54.5), (115, 51)], 2.0), oil, 0)
    b.flat(stroke([(96, 128), (108, 122), (122, 121)], 1.8, 1.0), 'reed', 1); b.part(oval(121, 119, 6.5, 2.4, -.15), 'wood', None, None, amb=.4)
    hold(b, 88, 153, sk, [(38, 146), (30, 162), (45, 171)], oil, 25, 19, oil, big=.96)
def fungal(b):
    """Dr. Abbott: two hair buns, round gold glasses, a purple coat, and her spore mask hanging at her throat. Calm. She has already worked out what you hold."""
    sk = 'skin_6'; hr = 'hair_black'
    for sx in (-1, 1):
        b.part(oval(CX + sx * 29, 34, 17, 16), hr, (CX + sx * 29 - 4, 28), (21, 20), amb=.34)
        for q in ([(-10, 6), (-2, 0), (9, 2)], [(-9, -4), (0, -8), (9, -4)], [(-6, 12), (3, 7), (11, 9)]): b.line([(CX + sx * 29 + x, 34 + y) for x, y in q], 1, 1.3, .7)
    neck(b, sk, 10); tr = shoulders(b, 'cloth_purple', 55, 122, 10); folds(b, [[(42, 146), (49, 158), (46, 174)], [(124, 142), (118, 156), (122, 174)]], clip=tr)
    b.part(poly([(70, 118), (98, 118), (95, FH + 4), (73, FH + 4)], False), 'cloth_white', (78, 132), (26, 54), amb=.36)
    for sx in (-1, 1): b.part(poly([(CX + sx * 11, 115), (CX + sx * 27, 119), (CX + sx * 34, 132), (CX + sx * 21, 138), (CX + sx * 12, 162), (CX + sx * 8, 136)], False), 'cloth_purple', (CX - 14, 118), (60, 48), amb=.46)
    head(b, sk, 29.5, .92, 0, .01)
    cap = poly([(52, 78), (52, 54), (62, 41), (84, 36), (106, 41), (116, 54), (116, 78), (110, 80), (107, 66), (97, 55), (84, 53), (71, 55), (61, 66), (58, 80)]); b.part(cap, hr, (74, 48), (44, 38), amb=.32)
    for q in ([(84, 37), (84, 53)], [(76, 40), (66, 52), (59, 64)], [(92, 40), (102, 52), (109, 64)], [(68, 42), (58, 54), (55, 68)], [(100, 42), (110, 54), (113, 68)]): b.line(q, 1, 1.4, .8, clip=cap)
    for sx in (-1, 1): b.part(oval(CX + sx * 23, 45, 5.5, 3.2, sx * .7), 'gold', None, None, amb=.5)
    for x in (69, 99): eye(b, x, 82, 'cloth_brown', 'soft', (0, 0), 1, hr)
    brow(b, 68, 70, hr, 6.5, 0, 1.8, 2.6, 0); brow(b, 100, 70, hr, 6.5, 0, 1.8, 2.6, 0); nose(b, 84, 93, 1.0); mouth(b, 100, 'smile', 8, CX, ('berry', 1)); specs(b, 82.5, 'gold', 11, 15, 4)
    for sx in (-1, 1): b.part(oval(CX + sx * 31.5, 97, 2.4, 2.4), 'gold', None, None, amb=.55)
    for sx in (-1, 1): b.flat(stroke([(CX + sx * 26, 112), (CX + sx * 24, 122), (CX + sx * 14, 132)], 3.4), 'leather', 1); b.flat(stroke([(CX + sx * 26, 112), (CX + sx * 24, 122), (CX + sx * 14, 132)], 1.4), 'leather', 3)
    m = poly([(68, 124), (84, 119), (100, 124), (102, 136), (94, 147), (84, 150), (74, 147), (66, 136)]); b.part(m, 'cloth_teal', (76, 126), (24, 22), amb=.40)
    for sx in (-1, 1): b.part(oval(CX + sx * 9, 128, 6, 5.4), 'brass', None, None, amb=.42); b.part(oval(CX + sx * 9, 128, 4, 3.6), 'magic_green', None, None, amb=.56); b.px(CX + sx * 9 - 2, 126, 'cloth_white', 4); b.part(oval(CX + sx * 16, 143, 7.4, 7.0), 'iron', None, None, amb=.40); b.flat(oval(CX + sx * 16, 143, 3.6, 3.4), 'iron', 1); b.flat(oval(CX + sx * 16, 143, 1.6, 1.5), 'iron', 3)
    b.part(oval(84, 142, 3.6, 3.0), 'brass', None, None, amb=.5)
    hold(b, 104, 154, sk, [(132, 144), (141, 160), (134, 171)], 'cloth_purple', 26, 19, 'cloth_white', 'cloth_navy', 1, .96)
def steppe(b):
    """Roy Colter: square-jawed and wind-burned, a red beard, an orange wool hat, a coil of rope across his chest. Nothing much worries him."""
    sk = 'skin_3'; hr = 'hair_auburn'
    neck(b, sk, 14); tr = shoulders(b, 'cloth_red', 64, 121, 7)
    pl = b.on('cloth_red'); b.tone(pl & ((XX - 5) % 17 < 4), -1, 1); b.tone(pl & ((YY - 2) % 15 < 4), -1, 1); b.tone(pl & ((XX + 3) % 17 < 1), 1); b.tone(pl & ((YY + 6) % 15 < 1), 1)
    for sx in (-1, 1): v = poly([(CX + sx * 16, 116), (CX + sx * 42, 122), (CX + sx * 45, 142), (CX + sx * 40, FH + 6), (CX + sx * 12, FH + 6), (CX + sx * 11, 142)], False); b.part(v, 'leather', (CX - 20, 126), (62, 66), amb=.34); b.line([(CX + sx * 14, 120), (CX + sx * 14, 144), (CX + sx * 15, FH)], 1, 1.4)
    for sx in (-1, 1): b.part(poly([(CX + sx * 1, 124), (CX + sx * 13, 114), (CX + sx * 24, 121), (CX + sx * 12, 134)], False), 'cloth_red', None, None, amb=.46)
    for k in (0, 1, 2):                                                # the rope: three turns of it, over his left shoulder
        q = spl([(118 - k * 7, 116 + k * 1), (106 - k * 7, 132 + k * 2), (84 - k * 8, 150 + k * 3), (56 - k * 8, 170 + k * 3)], False, 14); b.part(stroke(q, 7.0, 7.0, False), 'straw', None, None, amb=.42)
        for j in range(1, len(q) - 1, 3): x, y = q[j]; b.line([(x - 2.6, y - 2.2), (x + 1.4, y + 3.0)], -2, 1.2, clip=b.on('straw'))
    head(b, sk, 31.5, 1.22, -1, .03)
    for sx in (-1, 1): b.part(poly([(CX + sx * 33, 58), (CX + sx * 34, 76), (CX + sx * 31, 92), (CX + sx * 26, 78), (CX + sx * 25, 62)]), hr)
    bd = poly([(52, 80), (57, 92), (66, 97), (74, 94), (84, 93), (94, 94), (102, 97), (111, 92), (116, 80), (115, 98), (107, 111), (95, 117), (84, 118.5), (73, 117), (61, 111), (53, 98)]); b.part(bd, hr, (74, 92), (42, 32), amb=.32)
    for x0, y0, x1, y1 in ((60, 94, 64, 106), (67, 98, 71, 112), (76, 108, 78, 116), (92, 108, 91, 116), (101, 98, 98, 112), (108, 94, 105, 106), (56, 88, 58, 98), (112, 88, 111, 98), (84, 110, 84, 117)): b.line([(x0, y0), (x1, y1)], -1, 1.4, .7)
    for x0, y0, x1, y1 in ((63, 96, 67, 107), (72, 104, 74, 113), (97, 102, 95, 112)): b.line([(x0, y0), (x1, y1)], 1, 1.2, .6)
    for x in (68, 100): eye(b, x, 80, 'cloth_blue', 'soft', (0, 0), 0, hr)
    brow(b, 67, 73, hr, 7.8, .3, 1.0, 4.4, 1); brow(b, 101, 73, hr, 7.8, .3, 1.0, 4.4, 1); b.flat(stroke([(103, 62), (106, 73)], 1.5) & b.face, sk, 4); nose(b, 84, 90, 1.2); blush(b, 'rust', 3, 90, 22, 4.6, 2.2)
    b.flat(stroke([(75, 101.4), (80, 103.6), (88, 103.6), (93, 101.4)], 3.4, 2.4), sk, 1); b.flat(stroke([(75, 101.0), (80, 102.8), (88, 102.8), (93, 101.0)], 1.5), hr, 0)      # a smile, shut, in the beard
    h = poly([(49, 56), (50, 40), (58, 25), (72, 16), (84, 14), (96, 16), (110, 25), (118, 40), (119, 56), (84, 60)]); b.part(h, 'cloth_orange', (70, 28), (46, 42), amb=.32)
    for x0, x1 in ((58, 64), (66, 72), (75, 78), (84, 84), (93, 90), (102, 96), (110, 104)): b.line([(x0, 52), (x1, 20)], -1, 1.5, .8, clip=h)
    f = poly([(48, 50), (60, 47), (84, 46), (108, 47), (120, 50), (121, 60), (118, 66), (102, 62), (84, 61), (66, 62), (50, 66), (47, 60)]); b.part(f, 'cloth_orange', (70, 48), (54, 22), amb=.40)
    for x in range(50, 120, 5): b.line([(x, 47), (x - .6, 65)], -1, 1.3, clip=f)
    pm = oval(84, 13, 9.5, 8); b.part(pm, 'fur_cream', (81, 9), (12, 11), amb=.44)
    for a in range(9): b.line([(84 + math.cos(a * .7) * 3, 13 + math.sin(a * .7) * 3), (84 + math.cos(a * .7) * 8, 13 + math.sin(a * .7) * 7)], -1, 1.1, clip=pm)
    def plaid(b):
        m = shrink(stroke([(31, 142), (24, 160), (40, 171), (62, 166)], 30, 22)) & b.on('cloth_red'); b.tone(m & ((XX + YY // 3) % 17 < 4), -1, 1); b.tone(m & ((YY - XX // 4) % 15 < 4), -1, 1); b.tone(m & ((XX + YY // 3 + 8) % 17 < 1), 1); b.tone(m & ((YY - XX // 4 + 8) % 15 < 1), 1)
    hold(b, 88, 153, sk, [(31, 142), (24, 160), (40, 171)], 'cloth_red', 30, 22, 'cloth_red', big=1.08, pattern=plaid)
def desert(b):
    """Leila Amari: a cream head wrap with its end over her shoulder, amber goggles pushed up, gold at her ears, an orange robe edged in gold. Eyes like a hawk's."""
    sk = 'skin_5'; hr = 'hair_black'
    for sx in (-1, 1): lock(b, [(CX + sx * 27, 58), (CX + sx * 35, 84), (CX + sx * 36, 112), (CX + sx * 30, 140)], hr, 17, 9)
    neck(b, sk, 9.5); tr = shoulders(b, 'cloth_orange', 55, 123, 11); folds(b, [[(42, 146), (50, 158), (46, 174)], [(124, 144), (118, 158), (122, 174)], [(56, 134), (62, 146), (60, 160)]], clip=tr)
    b.part(poly([(74, 114), (94, 114), (86, 146), (82, 146)], False), sk, (78, 124), (24, 30), amb=.24, rim=False)
    for sx in (-1, 1): b.part(stroke([(CX + sx * 15, 115), (CX + sx * 14, 126), (CX + sx * 3, 146), (CX - 1, 172)], 6.0), 'gold', (CX - 10, 126), (44, 60), amb=.46)
    b.flat(stroke([(74, 119), (79, 128), (84, 131), (89, 128), (94, 119)], 1.6), 'gold', 3); b.part(oval(84, 134, 3.2, 3.8), 'cloth_teal', None, None, amb=.5)
    head(b, sk, 28.5, .82, 2, 0)
    b.part(poly([(54, 82), (54, 58), (64, 50), (104, 50), (114, 58), (114, 82), (109, 90), (108, 72), (99, 61), (84, 57), (70, 61), (61, 72), (60, 90)]), hr, (74, 56), (42, 38), amb=.32)
    for q in ([(80, 56), (68, 62), (60, 76)], [(88, 56), (100, 62), (109, 76)]): b.line(q, 1, 1.4, .8)
    tl = poly([(110, 52), (122, 50), (128, 70), (127, 98), (131, 128), (124, 146), (112, 142), (116, 116), (112, 88)]); b.part(tl, 'fur_cream', (114, 82), (22, 60), amb=.36); folds(b, [[(118, 60), (120, 88), (122, 124)], [(114, 76), (118, 104), (118, 134)]], clip=tl)
    w = poly([(48, 60), (47, 42), (57, 26), (74, 18), (92, 17), (110, 25), (121, 41), (121, 59), (104, 54), (84, 52), (64, 54)]); b.part(w, 'fur_cream', (70, 30), (52, 40), amb=.36)
    for q in ([(48, 56), (66, 40), (96, 20)], [(56, 54), (80, 40), (112, 32)], [(76, 52), (98, 46), (120, 46)], [(50, 44), (62, 30), (78, 20)]): b.line(q, -1, 2.0, 1.0, clip=w); b.line([(x, y - 2.4) for x, y in q], 1, 1.3, .7, clip=w)
    b.part(poly([(112, 44), (124, 46), (126, 58), (114, 62), (107, 54)]), 'fur_cream', None, None, amb=.40); goggles(b, 47, 'copper', 14, 10, 'leather', 37)
    for x in (70, 98): eye(b, x, 82, 'gold', 'narrow', (1, 0), 3, 'ink')
    for sx in (-1, 1): b.flat(stroke([(CX + sx * 9, 86.5), (CX + sx * 15, 88.2), (CX + sx * 21, 85.5)], 1.2) & b.face, 'hair_black', 1)
    brow(b, 69, 71, hr, 7, -1.4, 1.6, 2.8, 0); brow(b, 99, 71, hr, 7, -1.4, 1.6, 2.8, 0); nose(b, 84, 93, .95); mouth(b, 101, 'smirk', 8.5, CX, ('clay', 1))
    for sx in (-1, 1): r = oval(CX + sx * 32, 101, 5.4, 6.2) & ~oval(CX + sx * 32, 101, 3.4, 4.2); b.flat(r, 'gold', 3); b.flat(r & (YY > 102), 'gold', 2); b.flat(r & (XX < CX + sx * 32 - 2) & (YY < 101), 'gold', 5)
    hold(b, 87, 153, sk, [(36, 146), (28, 162), (44, 171)], 'cloth_orange', 27, 21, 'gold', big=.94)
def barrens(b):
    """Edgar Poole: long pale face, gray side whiskers, a tall black hat with a purple ribbon, a black coat, a purple scarf. He is in no hurry."""
    sk = 'skin_1'; hr = 'hair_gray'
    neck(b, sk, 9.5, 100, 128); tr = shoulders(b, 'cloth_black', 54, 124, 12, .40); folds(b, [[(44, 148), (51, 160), (48, 174)], [(122, 146), (116, 160), (120, 174)]], clip=tr)
    b.part(poly([(72, 118), (96, 118), (92, FH + 4), (76, FH + 4)], False), 'cloth_gray', (78, 130), (24, 54), amb=.36)
    for sx in (-1, 1): b.part(poly([(CX + sx * 10, 114), (CX + sx * 25, 117), (CX + sx * 33, 132), (CX + sx * 21, 137), (CX + sx * 11, 160), (CX + sx * 7, 136)], False), 'cloth_black', (CX - 14, 118), (58, 48), amb=.52)
    b.part(poly([(66, 114), (84, 121), (102, 114), (105, 124), (92, 130), (84, 131), (76, 130), (63, 124)]), 'cloth_purple', (76, 116), (28, 18), amb=.38); b.part(poly([(82, 126), (92, 126), (96, 148), (88, 152), (82, 146)]), 'cloth_purple', None, None, amb=.36); b.line([(88, 130), (90, 148)], -1, 1.4)
    head(b, sk, 26.5, .86, 1, -.05, True, 74, 5)
    for sx in (-1, 1): b.tone(poly([(CX + sx * 12, 96), (CX + sx * 23, 90), (CX + sx * 24, 100), (CX + sx * 15, 110)]) & b.face, -1)      # hollow cheeks
    b.part(poly([(56, 78), (55, 58), (66, 52), (102, 52), (113, 58), (112, 78), (107, 66), (96, 61), (72, 61), (61, 66)]), hr, (74, 56), (42, 28), amb=.34)
    for sx in (-1, 1):
        wh = poly([(CX + sx * 28, 66), (CX + sx * 31, 82), (CX + sx * 31, 99), (CX + sx * 24, 110), (CX + sx * 17, 108), (CX + sx * 22, 97), (CX + sx * 23, 82), (CX + sx * 24, 68)]); b.part(wh, hr, None, None, amb=.36)
        for q in ([(28, 72), (28, 90), (23, 104)], [(25, 78), (25, 96), (20, 106)]): b.line([(CX + sx * x, y) for x, y in q], -1, 1.2, .7, clip=wh)
    for x in (71, 97): eye(b, x, 83, 'slate', 'narrow', (0, 0), 0, 'ink'); b.tone(stroke([(x - 5, 90.4), (x, 92), (x + 5, 90.4)], 1.4) & b.face, -1); b.tone(oval(x, 88.6, 5, 1.6) & b.face & b.on(sk), -1)
    brow(b, 70, 74, hr, 7, 1.8, 1.0, 3.6, 0); brow(b, 98, 74, hr, 7, 1.8, 1.0, 3.6, 0)
    b.line([(82, 78), (81, 92)], -1, 1.2, .8, clip=b.face); nose(b, 84, 95, 1.2); mouth(b, 104, 'smirk', 8); lines(b, [[(76, 96), (72, 103)], [(92, 96), (96, 103)], [(74, 65), (84, 64), (94, 65)]])
    tb = poly([(58, 52), (55, 18), (56, 6), (70, 3), (84, 5), (100, 2), (112, 7), (113, 20), (110, 52), (84, 56)]); b.part(tb, 'cloth_black', (70, 22), (42, 46), amb=.40); b.line([(66, 8), (64, 26), (66, 44)], 1, 3.0, 1.2, clip=tb); b.line([(96, 20), (104, 24), (100, 32)], -1, 1.6, .8, clip=tb)
    rb = poly([(57, 38), (84, 42), (111, 38), (111, 50), (84, 54), (57, 50)], False); b.part(rb, 'cloth_purple', (74, 40), (42, 14), amb=.36); b.line([(58, 48), (84, 52), (110, 48)], -1, 1.2, clip=rb)
    b.part(oval(CX, 55, 45, 8.6), 'cloth_black', (72, 49), (56, 14), amb=.44); b.part(poly([(57, 48), (84, 52), (111, 48), (111, 40), (57, 40)], False) & rb, 'cloth_purple', (74, 40), (42, 14), amb=.36)
    hold(b, 88, 153, sk, [(36, 146), (29, 162), (45, 171)], 'cloth_black', 26, 19, 'cloth_gray', amb=.42, big=.98)
def volcanic(b):
    """Greta Stahl: broad shoulders, cropped blond hair, goggles pushed up, soot on her cheek and nose, a leather apron with burns in it. She likes her work."""
    sk = 'skin_2'; hr = 'hair_blond'
    neck(b, sk, 14); tr = shoulders(b, 'cloth_gray', 65, 121, 6); folds(b, [[(32, 142), (42, 154), (40, 172)], [(134, 140), (126, 154), (130, 172)]], clip=tr)
    b.part(poly([(69, 114), (99, 114), (92, 132), (76, 132)], False), sk, (78, 122), (32, 24), amb=.24, rim=False)
    for sx in (-1, 1): b.part(poly([(CX + sx * 8, 131), (CX + sx * 17, 114), (CX + sx * 27, 119), (CX + sx * 17, 137)], False), 'cloth_gray', None, None, amb=.48)
    ap = poly([(56, 136), (112, 136), (118, FH + 6), (50, FH + 6)], False); b.part(ap, 'leather', (74, 148), (50, 56), amb=.34); b.part(poly([(55, 133), (113, 133), (113, 140), (55, 140)], False), 'leather', (78, 130), (54, 12), amb=.48)
    for x0, x1 in ((60, 54), (108, 114)): b.part(poly([(x0 - 4, 138), (x0 + 4, 138), (x1 + 5, 116), (x1 - 3, 116)], False), 'leather', None, None, amb=.4)
    for x in (60, 108): b.part(oval(x, 137, 3, 3), 'brass', None, None, amb=.5)
    for x in range(58, 112, 4): b.px(x, 142, 'straw', 2)
    for x, y, r in ((102, 160, 4), (108, 170, 3), (64, 172, 3.4)): b.flat(oval(x, y, r, r * .8) & b.on('leather'), 'coal', 1); b.flat(oval(x, y, r * .5, r * .4), 'coal', 0)
    head(b, sk, 32, 1.12, 0, .04)
    cap = poly([(49, 78), (49, 52), (58, 38), (74, 31), (94, 31), (110, 38), (119, 52), (119, 78), (114, 86), (110, 72), (102, 61), (92, 66), (82, 58), (72, 66), (63, 61), (58, 72), (54, 86)]); b.part(cap, hr, (72, 44), (48, 44), amb=.34)
    for q in ([(84, 32), (80, 44), (72, 60)], [(98, 34), (102, 46), (98, 60)], [(68, 36), (60, 48), (55, 66)], [(108, 42), (113, 54), (114, 72)], [(76, 34), (68, 48), (62, 58)]): b.line(q, -1, 1.7, .8, clip=cap)
    for q in ([(80, 34), (74, 46)], [(92, 34), (94, 46)], [(64, 42), (57, 54)]): b.line(q, 1, 1.6, .7, clip=cap)
    for q in ([(56, 40), (50, 32), (48, 26)], [(112, 40), (119, 34), (122, 27)], [(92, 31), (97, 24), (104, 21)], [(72, 32), (70, 25), (64, 21)]): lock(b, q, hr, 7, 1.4, False)
    goggles(b, 50, 'crystal_blue', 16, 12, 'cloth_black', 37)
    for x in (68, 100): eye(b, x, 82, 'cloth_blue', 'soft', (0, 0), 0, 'hair_brown')
    brow(b, 67, 71.5, hr, 7, 0, 1.8, 3.4, 0); brow(b, 101, 71.5, hr, 7, 0, 1.8, 3.4, 0); nose(b, 84, 92, 1.1); blush(b, 'leaf_red', 4, 93, 22, 4.6, 2.2); mouth(b, 101, 'smile', 10)
    for q, w in (([(103, 92), (108, 95), (113, 94)], 4.6), ([(101, 98), (106, 100)], 3.0), ([(80, 90), (85, 92.5)], 3.4), ([(58, 100), (62, 104)], 3.6)): m = stroke(q, w, w * .5) & b.face & b.on(sk); b.flat(m, 'stone_warm' if 'stone_warm' in PAL.ramps else 'coal', 1)
    sleeve(b, [(30, 140), (23, 156), (31, 168)], 'cloth_gray', 32, 28); b.part(stroke([(44, 168), (52, 170), (64, 167), (80, 158)], 20, 14), sk, None, None, amb=.38); b.part(poly([(28, 170), (34, 150), (46, 156), (42, FH + 4), (26, FH + 4)]), 'cloth_gray', None, None, amb=.44)
    b.flat(stroke([(54, 165), (60, 166)], 2.0), 'cloth_red', 3); hold(b, 89, 152, sk, big=1.12)
def crystal(b):
    """Professor Hobbs: white hair that has been struck by lightning eleven times and shows it, round iron glasses, a white mustache, a red bow tie."""
    sk = 'skin_1'; hr = 'salt'
    rnd = np.random.RandomState(5); base = [(-34, 78, -58, 92), (-38, 62, -66, 66), (-38, 46, -66, 34), (-30, 32, -52, 10), (-16, 26, -26, 0), (0, 24, 4, -2), (16, 26, 30, 2), (30, 32, 54, 14), (38, 46, 66, 38), (38, 62, 66, 68), (34, 78, 58, 94)]
    for x0, y0, x1, y1 in base: lock(b, [(CX + x0 * .72, y0 + 4), (CX + (x0 + x1) / 2 + rnd.uniform(-3, 3), (y0 + y1) / 2 + rnd.uniform(-5, 2)), (CX + x1 * .90, y1 + 8)], hr, 24, 3)
    for x0, y0, x1, y1 in ((-36, 54, -58, 50), (-34, 38, -54, 22), (-8, 26, -10, 4), (24, 28, 42, 8), (36, 40, 58, 26), (38, 54, 60, 54), (-24, 30, -40, 8), (10, 24, 18, 4)): lock(b, [(CX + x0 * .8, y0 + 6), (CX + (x0 + x1) / 2, (y0 + y1) / 2 - 2), (CX + x1 * .92, y1 + 8)], hr, 15, 2)
    neck(b, sk, 9.5); tr = shoulders(b, 'cloth_teal', 54, 123, 11); folds(b, [[(43, 146), (50, 158), (47, 174)], [(123, 144), (117, 158), (121, 174)]], clip=tr)
    b.part(poly([(70, 117), (98, 117), (94, FH + 4), (74, FH + 4)], False), 'cloth_white', (78, 130), (26, 54), amb=.38); b.line([(84, 134), (84, FH)], -1, 1.1)
    for sx in (-1, 1): b.part(poly([(CX + sx * 11, 115), (CX + sx * 26, 118), (CX + sx * 35, 132), (CX + sx * 22, 139), (CX + sx * 13, 164), (CX + sx * 9, 136)], False), 'cloth_teal', (CX - 14, 118), (60, 48), amb=.46)
    for sx in (-1, 1): b.part(poly([(CX + sx * 2, 124), (CX + sx * 15, 117), (CX + sx * 17, 125), (CX + sx * 15, 134), (CX + sx * 2, 128)]), 'cloth_red', None, None, amb=.42)
    b.part(oval(84, 126, 4, 4.4), 'cloth_red', None, None, amb=.5)
    for x, r_ in ((118, 'gold'), (123, 'cloth_blue')): b.part(stroke([(x, 142), (x + 1, 152)], 3.4), r_, None, None, amb=.5)
    b.part(poly([(112, 146), (130, 144), (131, 162), (113, 164)], False), 'cloth_teal', None, None, amb=.36)
    head(b, sk, 28.5, .96, 1, .01, True, 74, 1)
    for sx in (-1, 1):
        for k, (x0, y0, x1, y1, x2, y2) in enumerate(((22, 46, 33, 58, 34, 80), (16, 42, 29, 48, 37, 66), (6, 41, 20, 38, 36, 46))): lock(b, [(CX + sx * x0, y0), (CX + sx * x1, y1), (CX + sx * x2, y2)], hr, 11, 3)
    b.part(poly([(66, 52), (72, 42), (84, 38), (98, 42), (104, 52), (96, 49), (90, 54), (84, 47), (78, 54), (72, 49)]), hr, (76, 42), (26, 18), amb=.40)
    lines(b, [[(70, 61), (84, 58.5), (98, 61)], [(72, 65), (84, 63), (96, 65)], [(58, 92), (62, 95)], [(110, 92), (106, 95)]])
    for x in (69, 99): eye(b, x, 82, 'slate', 'soft', (0, 0), 0, 'ink'); b.flat(stroke([(x - 8, 73), (x, 70.6), (x + 8, 73)], 4.4, 3.4), hr, 2); b.flat(stroke([(x - 8, 75.0), (x, 72.8), (x + 8, 75.0)], 1.3), hr, 0)
    nose(b, 84, 94, 1.35); specs(b, 82, 'iron', 11.5, 15, 4)
    b.flat(stroke([(77, 107), (84, 109), (91, 107)], 2.0), sk, 0); b.tone(stroke([(80, 112), (88, 112)], 1.2) & b.face, -1)      # his mouth, shut, under the mustache
    for sx in (-1, 1): b.part(poly([(CX - sx * .5, 98), (CX + sx * 9, 97), (CX + sx * 20, 101), (CX + sx * 28, 96), (CX + sx * 24, 107), (CX + sx * 12, 107), (CX, 103)]), hr, (CX + sx * 11 - 4, 98), (20, 12), amb=.44); b.line([(CX + sx * 3, 100.5), (CX + sx * 13, 103), (CX + sx * 23, 101)], -1, 1.1)
    for q in ([(30, 26), (35, 32), (31, 36), (37, 43)], [(140, 34), (134, 39), (139, 44), (133, 51)], [(98, 4), (102, 9), (98, 13), (103, 19)]): b.flat(stroke(q, 3.0, 1.6, False) if False else np.logical_or.reduce([stroke([q[i], q[i + 1]], 2.6, 2.0) for i in range(3)]), 'crystal_violet', 3); b.flat(np.logical_or.reduce([stroke([q[i], q[i + 1]], 1.1, 1.0) for i in range(3)]), 'cloth_white', 4)
    hold(b, 62, 154, sk, [(32, 146), (21, 160), (27, 171)], 'cloth_teal', 25, 18, 'cloth_white', big=.95)
def tundra(b):
    """Ingrid Solberg: pale braids, one round her head like a crown and one over her shoulder, a brown fur coat with a great cream collar, a scar, cold blue eyes."""
    sk = 'skin_1'; hr = 'hair_blond'
    neck(b, sk, 10); tr = shoulders(b, 'leather', 62, 122, 6); folds(b, [[(36, 144), (45, 156), (42, 174)], [(130, 142), (122, 156), (127, 174)]], clip=tr)
    b.part(poly([(72, 118), (96, 118), (92, FH + 4), (76, FH + 4)], False), 'ice', (78, 130), (24, 54), amb=.34)
    for y in (140, 152, 164): b.flat(stroke([(78, y), (84, y + 3), (90, y)], 1.4), 'cloth_navy', 1)
    fur(b, [(72, 124), (76, 146), (74, 178)], 'fur_cream', 10, 5); fur(b, [(96, 124), (92, 146), (94, 178)], 'fur_cream', 10, 6)
    fur(b, [(CX - 8, 122), (CX - 22, 116), (CX - 42, 120), (CX - 60, 134)], 'fur_cream', 17, 3); fur(b, [(CX + 8, 122), (CX + 22, 116), (CX + 42, 120), (CX + 60, 134)], 'fur_cream', 17, 4)
    head(b, sk, 28.5, .90, 1, 0)
    cap = poly([(54, 78), (53, 56), (62, 42), (76, 36), (92, 36), (106, 42), (115, 56), (114, 78), (110, 84), (108, 70), (100, 58), (87, 50), (82, 50), (69, 57), (60, 70), (58, 84)]); b.part(cap, hr, (72, 46), (44, 42), amb=.36)
    for q in ([(84, 38), (74, 48), (62, 66)], [(80, 38), (66, 48), (56, 66)], [(88, 38), (98, 48), (108, 66)], [(94, 38), (106, 48), (113, 64)], [(84, 44), (78, 50), (70, 56)]): b.line(q, -1, 1.5, .7, clip=cap)
    for q in ([(76, 40), (64, 50), (57, 62)], [(92, 42), (102, 52)]): b.line(q, 1, 1.5, .7, clip=cap)
    q = spl([(52, 56), (60, 38), (74, 30), (84, 28), (94, 30), (108, 38), (116, 56)], False, 8); n = 17                # the braid round her head
    for k in range(n): x, y = q[int(k * (len(q) - 1) / (n - 1))]; sx = 1 if k % 2 else -1; b.part(oval(x, y + sx * 1.6, 6.0, 4.4, (k / (n - 1) - .5) * 2.0 + sx * .5), hr, (x - 2, y - 3), (9, 9), amb=.42)
    braid(b, [(113, 86), (121, 100), (124, 120), (119, 146)], hr, 14, 'cloth_blue')
    for x in (70, 98): eye(b, x, 82, 'crystal_blue', 'narrow', (0, 0), 2, 'hair_brown')
    brow(b, 69, 72, hr, 7, 1.0, 1.0, 3.0, 0); brow(b, 99, 72, hr, 7, 1.0, 1.0, 3.0, 0); nose(b, 84, 92, .9); mouth(b, 101, 'flat', 8, CX, ('cloth_pink', 3)); blush(b, 'magic_red', 4, 92, 20, 4.6, 2.2)
    b.flat(stroke([(100, 90), (105, 99)], 1.6, 1.0) & b.face, sk, 1); b.flat(stroke([(101, 90), (106, 99)], .9, .8) & b.face, sk, 4)
    for sx in (-1, 1): b.part(poly([(CX + sx * 29, 90), (CX + sx * 32, 96), (CX + sx * 29, 103), (CX + sx * 26, 96)], False), 'silver', None, None, amb=.6)
    sleeve(b, [(32, 144), (25, 161), (44, 171), (64, 165)], 'leather', 30, 22); b.part(stroke([(62, 166), (72, 162), (80, 157)], 13, 13), sk, None, None, amb=.36); fur(b, [(60, 154), (65, 163), (69, 173)], 'fur_cream', 10, 9); hold(b, 88, 152, sk, big=.96, back='cloth_blue')
WHO = {z: globals()[z] for z in ZONES if z in globals()}
def free_arm(b, side=1, at=.68):
    """1.25.0: the arm that holds no cards: where it leaves the body, the bend of its elbow, and what is behind it showing between it and the waist."""
    if not getattr(b, 'body', None): return
    ramp, c, r, _, _ = b.body; w = r[0] - 26; y = c[1] - 18; q = lambda x, yy: (CX + side * x * w, y + yy); on = shrink(b.r >= 0) & b.on(ramp)
    b.tone(stroke([q(at - .05, 26), q(at - .02, 38), q(at - .05, FH + 4 - y)], 3.0, 6.0) & on, -1, 1); b.line([q(at - .01, 10), q(at, 20), q(at + .045, 32)], -2, 1.2, 2.2, clip=on); b.line([q(.97, 36), q(.88, 40), q(.80, 38)], -1, 1.4, .6, clip=on); b.line([q(.99, 44), q(.90, 46)], -1, 1.4, .6, clip=on)
    g = poly([q(at + .045, 31), q(at + .075, 42), q(at + .10, FH + 8 - y), q(at - .03, FH + 8 - y), q(at + .015, 42)], False); b.r[g] = -1
FREE = {'fungal': -1}                                                # whose cards are in the other hand
MEN = ('autumn', 'swamp', 'steppe', 'barrens', 'crystal')
def bust(z, shut=False):
    global SHUT, MAN
    SHUT = shut; MAN = 2 if z in MEN else 0; b = Bust(); WHO[z](b); free_arm(b, FREE.get(z, 1)); SHUT = False; MAN = 0; return b.image()
def small(z, scale=.5, ox=20, oy=4, px=64):
    global MAN
    MAN = 2 if z in MEN else 0; canvas(scale, ox, oy, px, px); b = Bust(); b.hands = False; WHO[z](b); MAN = 0; free_arm(b, 1); free_arm(b, -1); im = b.image(); canvas(); return im
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'look':
        zs = sys.argv[2:] or [z for z in ZONES if z in WHO]; per = min(len(zs), 4); sheet = Image.new('RGB', (per * (W * 2 + 12), ((len(zs) + per - 1) // per) * (H * 2 + 12)), (74, 50, 40))
        for i, z in enumerate(zs): im = bust(z).resize((W * 2, H * 2), 0); sheet.paste(im, (i % per * (W * 2 + 12) + 6, i // per * (H * 2 + 12) + 6), im)
        sheet.save('/tmp/rv/all.png'); print(sheet.size)
    else:
        sheet = Image.new('RGBA', (W * len(ZONES), H * 2))
        for i, z in enumerate(ZONES): sheet.paste(bust(z), (i * W, 0)); sheet.paste(bust(z, True), (i * W, FH))
        sheet.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'ui', 'rivals.png')); print('rivals', sheet.size)
