"""1.18.0: what the small places of the steppe, the desert, the barrens, the highlands and the tundra are painted with (art280_wilds_b.py and its five
zone files, art280_wb_*.py). Two ways to make a piece:
    @vox('wb_name', tw, th, h, ...)     a small solid model (art92_cityin_vox.Vox): fn(v) builds it. Built things: carts, huts, furniture.
    @pad('wb_name', w, h, ...)          a picture painted by hand on a Pad: fn(p). Grown, worn and odd things. A Pad works in masks; every coat is cut into the
                                        steps of its ramp as it goes on, so what is painted later always lies over what was painted before.
What a piece may say of itself: foot=[tiles across, tiles deep] (it cannot be walked through; None: you walk through it, or only its own tile is solid if solid=True),
light='candle' (Lighting.KINDS), at the middle of the picture, or lights=[[kind, x, y, size], ...] in the picture's own pixels;
lies=True: it lies on the ground, under everyone's feet; sunk=True: a hole or a pool, which throws no shadow; bob=2: it hangs in the air and rises and sinks by so many pixels; legs=[-2, 2]: a gate to walk through, solid only
so many tiles either side of its middle. All of this is read by Scenes.fit, ScenePart and IslePlan (src/scenes.gd, src/scene_part.gd, src/isle_plan.gd). What of a piece moves by itself is painted apart: @part."""
import math, random
import numpy as np
from PIL import Image
from scipy import ndimage
from art92_cityin_vox import Vox, mid, shade, RAMPS, PAL, P, load_json, outline, contact_shadow, curve_pts, line_pts, poly_mask, ellipse_mask, rrect_mask, SHADOW_ALPHA, MATS

PIECES = {}                                                    # name -> {'draw': fn -> (image, info), 'meta': {...}}
LIGHT = np.array([-0.55, -0.70, 0.46]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
TOP = (-0.3, -0.92, 0.5); FRONT = (-0.2, 0.15, 1.0); LEFT = (-0.8, 0.0, 0.6); RIGHT = (0.9, 0.0, 0.42); UNDER = (0.0, 0.9, 0.4)
_RN = list(RAMPS); _RI = {k: i for i, k in enumerate(_RN)}
_WHERE = {}
for _k in _RN:
    for _i, _c in enumerate(RAMPS[_k]): _WHERE.setdefault(tuple(_c), (_RI[_k], _i))


def _meta(foot, solid, light, lights, lies, bob, legs, sway, still, sunk=False):
    w = {}
    if sunk: w['sunk'] = True
    if lights: w['lights'] = lights
    if lies: w['lies'] = True
    if bob: w['bob'] = bob
    if legs: w['legs'] = legs
    if still: w['still'] = True
    return {'foot': foot, 'solid': solid, 'light': light, 'wild': w, 'sway': sway}


def vox(name, tw, th, h, foot='all', solid=True, light=None, lights=None, bob=0, legs=None, post=None, room=0, shadow=True, still=True, turn=0):
    """A piece built of cubes. post(p): paint more on the finished picture (a Pad), before it is cut to size; room: rows to add over it for that. A point (x, y, z) of the
    model is on the column x + 1 and the row p.h - 2 - (depth - y) - z of the picture, whatever is cut off its top."""
    def deco(fn):
        def draw():
            v = Vox(tw, th, h); fn(v); im = v.turned(turn).render(shadow=shadow)
            if room: big = Image.new('RGBA', (im.width, im.height + room)); big.paste(im, (0, room)); im = big
            if post: q = Pad.of(im); post(q); im = q.image()
            return im
        PIECES[name] = {'draw': draw, 'meta': _meta([tw, th] if foot == 'all' else foot, solid, light, lights, False, bob, legs, False, still)}; return fn
    return deco


def pad(name, w, h, foot=None, solid=True, light=None, lights=None, lies=False, bob=0, legs=None, sway=False, still=True, seed=1, sunk=False):
    """A piece painted by hand. Its foot stands on the row h - 3 (so its outline lies on h - 2), its middle is w / 2."""
    def deco(fn):
        def draw():
            p = Pad(w, h, seed); r = fn(p); return r if isinstance(r, Image.Image) else p.image()
        PIECES[name] = {'draw': draw, 'size': (w, h), 'meta': _meta(foot, solid and not lies, light, lights, lies, bob, legs, sway, still, sunk)}; return fn
    return deco


def part(name, x, y, w, h, n, t, line=True):
    """A part of a piece that moves by itself (src/scene_part.gd plays it): n pictures of it, painted by fn(p, k) on a Pad as large as the piece's own, of which the box x, y, w, h
    is kept. t: seconds each, or [[which, seconds], ...]. What moves is left out of the piece itself; its shadow is thrown by what stays."""
    def deco(fn):
        PIECES[name].setdefault('parts', []).append({'box': (x, y, w, h), 'n': n, 't': t, 'line': line, 'fn': fn}); return fn
    return deco


class Pad:
    def __init__(s, w, h, seed=1):
        s.w, s.h = w, h; s.r = np.full((h, w), -1, int); s.s = np.zeros((h, w), int); s.a = np.zeros((h, w), np.uint8); s.rng = random.Random(seed)
        s.yy, s.xx = np.mgrid[0:h, 0:w] + .5; s.noline = np.zeros((h, w), bool); s.done = False

    @staticmethod
    def of(im):
        """A Pad with a finished picture on it (its shadow and outline are kept as they are)."""
        a = np.array(im.convert('RGBA')); p = Pad(im.width, im.height); p.done = True
        for y, x in zip(*np.nonzero(a[..., 3])):
            k = _WHERE.get(tuple(int(v) for v in a[y, x, :3]))
            if k: p.r[y, x], p.s[y, x] = k
            p.a[y, x] = a[y, x, 3]
        return p

    # ------------------------------------------------------------ masks
    @property
    def on(s): return s.a == 255
    def none(s): return np.zeros((s.h, s.w), bool)
    def ell(s, cx, cy, rx, ry=None, ang=0.):
        ry = rx if ry is None else ry; dx, dy = s.xx - cx, s.yy - cy
        if ang: ca, sa = math.cos(ang), math.sin(ang); dx, dy = dx * ca + dy * sa, -dx * sa + dy * ca
        return (dx / max(rx, .01)) ** 2 + (dy / max(ry, .01)) ** 2 <= 1.0
    def poly(s, pts): return poly_mask(s.w, s.h, pts)
    def blob(s, pts, n=3):
        """A closed shape through soft corners."""
        for _ in range(n): pts = [q for i in range(len(pts)) for q in ((pts[i][0] * .75 + pts[(i + 1) % len(pts)][0] * .25, pts[i][1] * .75 + pts[(i + 1) % len(pts)][1] * .25), (pts[i][0] * .25 + pts[(i + 1) % len(pts)][0] * .75, pts[i][1] * .25 + pts[(i + 1) % len(pts)][1] * .75))]
        return s.poly(pts)
    def rect(s, x0, y0, x1, y1): return (s.xx > x0) & (s.xx < x1) & (s.yy > y0) & (s.yy < y1)
    def rrect(s, x0, y0, x1, y1, r=2): return rrect_mask(s.w, s.h, int(x0), int(y0), int(x1), int(y1), r)
    def line(s, *pts):
        """A line one pixel wide through the points, corners and all."""
        m = s.none()
        for a, b in zip(pts, pts[1:]):
            for x, y in line_pts(*a, *b):
                if 0 <= x < s.w and 0 <= y < s.h: m[y, x] = True
        return m
    def curve(s, *pts):
        m = s.none()
        for x, y in curve_pts(list(pts)):
            if 0 <= x < s.w and 0 <= y < s.h: m[y, x] = True
        return m
    def path_(s, pts):
        m = s.none()
        for x, y in pts:
            if 0 <= int(x) < s.w and 0 <= int(y) < s.h: m[int(y), int(x)] = True
        return m
    def stroke(s, pts, r0, r1=None, bend=True):
        """A stroke that tapers from r0 to r1 along a path: a branch, a tusk, a rope."""
        r1 = r0 if r1 is None else r1; path = curve_pts(pts) if bend and len(pts) > 2 else [q for i in range(len(pts) - 1) for q in line_pts(*pts[i], *pts[i + 1])]
        m = s.none(); n = len(path)
        for i, (x, y) in enumerate(path): m |= s.ell(x + .5, y + .5, r0 + (r1 - r0) * i / max(1, n - 1))
        return m
    @staticmethod
    def move(m, dx, dy):
        o = np.zeros_like(m); h, w = m.shape
        o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = m[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]; return o
    @staticmethod
    def grow(m, n=1, diag=False): return ndimage.binary_dilation(m, np.ones((3, 3)) if diag else None, n)
    @staticmethod
    def thin(m, n=1): return ndimage.binary_erosion(m, None, n)
    def rim(s, m, side='tl'):
        """The pixels of m on the side the light comes from ('tl'), or away from it ('br')."""
        return m & ~(s.move(m, 1, 0) & s.move(m, 0, 1)) if side == 'tl' else m & ~(s.move(m, -1, 0) & s.move(m, 0, -1))
    def field(s, seed, a=3, b=2, n=None):
        """Small lozenges each with a shade of its own, -1 to 1: what breaks up an edge or a coat without noise."""
        r = random.Random(seed); f = np.zeros((s.h, s.w))
        for _ in range(n or s.w * s.h // (a * b // 2 + 1)):
            x, y, v, k = r.randrange(s.w), r.randrange(s.h), r.uniform(-1, 1), r.choice([-1, 0, 1])
            for j in range(b):
                for i in range(a):
                    if b > 1 and a > 2 and (i, j) in ((0, 0), (a - 1, b - 1)): continue
                    f[(y + j) % s.h, (x + i + (k if j else 0)) % s.w] = v
        return f
    def soft(s, seed, size=8.):
        """A slow field, 0 to 1."""
        r = np.random.RandomState(seed); g = ndimage.gaussian_filter(r.rand(s.h, s.w), size, mode='wrap'); g -= g.min(); return g / max(1e-6, g.max())

    # ------------------------------------------------------------ paint
    def lay(s, m, ramp, light=.6, lo=1, hi=None, cuts=None, clean=4):
        """A coat of a ramp, its light (a number or a field, 0 to 1) cut into the steps lo to hi. cuts: where, by hand."""
        m = m & np.ones_like(s.noline)
        if not m.any(): return m
        n = len(RAMPS[ramp]); hi = n - 1 if hi is None else hi; hi = min(n - 1, hi); L = np.broadcast_to(np.asarray(light, float), m.shape); k = hi - lo + 1
        cuts = [(i + 1) / k for i in range(k - 1)] if cuts is None else cuts; st = lo + sum((L > c).astype(int) for c in cuts) if len(cuts) else np.full(m.shape, lo); st = np.clip(st, 0, n - 1)
        if clean and m.sum() > 6:
            for _ in range(2):
                for v in np.unique(st[m]):
                    q = m & (st == v); lab, c = ndimage.label(q, np.ones((3, 3)))
                    if not c: continue
                    size = ndimage.sum(q, lab, range(1, c + 1))
                    for i in np.nonzero(size < clean)[0] + 1:
                        e = lab == i; ring = ndimage.binary_dilation(e, np.ones((3, 3))) & ~e & m
                        if ring.any(): u, t = np.unique(st[ring], return_counts=True); st = np.where(e, u[t.argmax()], st)
        s.r[m] = _RI[ramp]; s.s[m] = st[m]; s.a[m] = 255; s.noline[m] = False; return m
    def flat(s, m, ramp, step, line=True):
        m = m & np.ones_like(s.noline); n = len(RAMPS[ramp]); s.r[m] = _RI[ramp]; s.s[m] = step if step >= 0 else n + step; s.a[m] = 255; s.noline[m] = not line; return m
    def px(s, x, y, ramp, step):
        if 0 <= int(x) < s.w and 0 <= int(y) < s.h: q = s.none(); q[int(y), int(x)] = True; s.flat(q, ramp, step)
    def step(s, m, n, lo=0, hi=99):
        """What is painted there, n steps up or down its own ramp."""
        m = m & s.on; top = np.array([len(RAMPS[k]) - 1 for k in _RN] + [0])[s.r]; s.s = np.where(m, np.clip(s.s + n, lo, np.minimum(top, hi)), s.s)
    def clear(s, m): s.a[m] = 0; s.r[m] = -1
    def glaze(s, m, ramp, step, alpha=SHADOW_ALPHA):
        """Light or shade that lies on the ground, at one strength: only where nothing is painted."""
        m = m & (s.a == 0); s.r[m] = _RI[ramp]; s.s[m] = step; s.a[m] = int(255 * alpha)
    # light fields
    def lit(s, n, amb=.25): n = np.array(n, float); n /= np.linalg.norm(n); return amb + (1 - amb) * max(0., float(n @ LIGHT))
    def face(s, m, ramp, n, amb=.25, base=0., **k): return s.lay(m, ramp, s.lit(n, amb) + base, **k)
    def ballf(s, cx, cy, rx, ry, amb=.22):
        nx, ny = (s.xx - cx) / rx, (s.yy - cy) / ry; d = np.clip(nx * nx + ny * ny, 0, 1); return amb + (1 - amb) * np.clip(nx * LIGHT[0] + ny * LIGHT[1] + np.sqrt(1 - d) * LIGHT[2], 0, 1)
    def ball(s, m, ramp, cx, cy, rx, ry, amb=.22, base=0., **k): return s.lay(m, ramp, s.ballf(cx, cy, rx, ry, amb) + base, **k)
    def cylf(s, x0, x1, amb=.25): c, r = (x0 + x1) / 2, max(.5, (x1 - x0) / 2); nx = np.clip((s.xx - c) / r, -1, 1); return amb + (1 - amb) * np.clip(nx * LIGHT[0] + np.sqrt(1 - nx * nx) * LIGHT[2], 0, 1)
    def cyl(s, m, ramp, x0, x1, amb=.25, base=0., **k): return s.lay(m, ramp, s.cylf(x0, x1, amb) + base, **k)
    def tubef(s, m, k=2.4, amb=.3):
        h = np.sqrt(ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]) * k; gy, gx = np.gradient(h); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return amb + (1 - amb) * np.clip(n @ LIGHT, 0, 1)
    def tube(s, m, ramp, k=2.4, amb=.3, base=0., **q):
        """A rounded part lit from its own shape: bone, a limb, a cushion."""
        return s.lay(m, ramp, s.tubef(m, k, amb) + base, **q) if m.any() else m
    def seam(s, m, ramp, step=0):
        """A dark line on what lies behind, round a part that stands in front."""
        e = s.grow(m) & ~m & s.on; s.r[e] = _RI[ramp]; s.s[e] = step
    def cast(s, m, dx=2, dy=1, n=-1):
        """The shade a part throws on what it stands before (call it before the part is painted)."""
        s.step(s.move(m, dx, dy) & ~m, n, lo=1)
    # shapes most pictures want
    def drift(s, ramp, cx, cy, rx, ry, lo=2, hi=None, seed=0, loose=False):
        """Sand or snow heaped against something: a few low humps, lit on top, darker at the foot and to the right. loose: its foot runs out unevenly, as such heaps do."""
        r = random.Random(int(cx * 31 + cy * 7 + seed)); m = s.none(); n = max(2, int(rx // 7))
        for k in range(n):
            f = (k + .5) / n; m |= s.ell(cx - rx + 2 * rx * f + r.uniform(-2, 2), cy, rx / n * r.uniform(1.2, 1.6), ry * r.uniform(.7, 1.) * (1 - .55 * abs(f - .5)))
        m &= s.yy < cy + .5
        if loose: u = np.abs(s.xx - cx) / max(1., rx); m &= s.yy < cy + .5 - np.clip(u * 3.4 - 1.7, 0, 3) - np.clip(1.1 * np.sin(s.xx * .36 + cx) + .7 * np.sin(s.xx * .83 + cx * 1.7), 0, 1.7)
        s.ball(m, ramp, cx - rx * .3, cy - ry * .7, rx * 1.2, ry * 1.6, amb=.3, lo=lo, hi=hi); return m
    def bank(s, ramp, cx, cy, rx, ry, **k):
        """A drift of the zone's own ground: no hard line round it, and no straight edge at its foot."""
        m = s.drift(ramp, cx, cy, rx, ry, loose=True, **k); s.noline |= m; return m
    def gem(s, foot, tip, w, ramp, lo=0, base=None):
        """A long crystal, six-sided: a bright face to the light, a broad middle one, a dark one, a cut point. foot and tip are the middles of its ends."""
        (bx, by), (tx, ty) = foot, tip; L = math.hypot(tx - bx, ty - by); ux, uy = (tx - bx) / L, (ty - by) / L; nx, ny = -uy, ux
        if nx > 0: nx, ny = -nx, -ny                          # n points left
        n = len(RAMPS[ramp]) - 1; sh = max(L * .55, L - w * 2.4); at = lambda t, o: (bx + ux * t + nx * o, by + uy * t + ny * o); top = at(L, 0)
        A = s.poly([at(0, w), at(sh, w), top, at(sh - w * .5, w * .42), at(0, w * .42)]); B = s.poly([at(0, w * .42), at(sh - w * .5, w * .42), top, at(sh - w * .3, -w * .45), at(0, -w * .45)]); C_ = s.poly([at(0, -w * .45), at(sh - w * .3, -w * .45), top, at(sh, -w), at(0, -w)])
        s.flat(A | B | C_, ramp, max(lo, n - 2)); s.flat(A, ramp, n); s.flat(C_, ramp, max(lo, n - 3))
        g = s.poly([at(sh - w * .5, w * .42), top, at(sh - w * .3, -w * .45)]); s.flat(g & B, ramp, n - 1); s.flat(s.line(tuple(map(int, at(sh * .22, w * .05))), tuple(map(int, at(sh * .55, w * .05)))) & B, ramp, n - 1)
        m = A | B | C_
        if base: s.step(m & (s.yy > by - base), -1, lo=lo)
        return m
    def tuft(s, x, y, ramp='grass_steppe', n=5, h=7, seed=0):
        """A few blades of grass at a foot."""
        r = random.Random(int(x * 7 + y) + seed); k = len(RAMPS[ramp]) - 1
        for i in range(n):
            a = (i - (n - 1) / 2); l = h - abs(a) * 1.2 - r.random() * 2; pts = line_pts(x + a * 1.3, y, x + a * 2.1, y - l)
            for j, (u, v) in enumerate(pts): s.px(u, v, ramp, min(k, 2 + (j > len(pts) * .35) + (j > len(pts) * .7) * (a <= 0)))
    def write(s, x, y, text, ramp='ink', step=1):
        """Small capitals, three pixels by five."""
        for ch in text.upper():
            g = FONT.get(ch)
            if g is None: x += 2; continue
            for j, row in enumerate(g):
                for i, c in enumerate(row):
                    if c == '#': s.px(x + i, y + j, ramp, step)
            x += len(g[0]) + 1
        return x
    def art(s, x, y, rows, legend):
        """A detail drawn in characters: {'r': ('petal_red', 3)}; '.' leaves what is there."""
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c in legend: s.px(x + i, y + j, *legend[c])
    def stick(s, other, x, y, flip=False):
        """Lay another Pad's picture on this one, its top left corner at x, y."""
        R, S_, A_ = (o[:, ::-1] if flip else o for o in (other.r, other.s, other.a))
        for j, i in zip(*np.nonzero(A_ == 255)):
            u, v = int(x) + i, int(y) + j
            if 0 <= u < s.w and 0 <= v < s.h: s.r[v, u] = R[j, i]; s.s[v, u] = S_[j, i]; s.a[v, u] = 255
    # ------------------------------------------------------------ done
    def shadow(s, cx, cy, rx, ry): s.sh = getattr(s, 'sh', []) + [(cx, cy, rx, ry)]
    def raw(s):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        for i in np.unique(s.r[s.a > 0]):
            if i < 0: continue
            m = (s.r == i) & (s.a > 0); a[m, :3] = np.array(RAMPS[_RN[i]], np.uint8)[np.clip(s.s[m], 0, len(RAMPS[_RN[i]]) - 1)]
        a[..., 3] = s.a; return Image.fromarray(a, 'RGBA')
    def ink(s):
        """Draws the outline now, onto the Pad itself (for a part that is to have its own before others go over it)."""
        im = outline(s.raw(), PAL, lit_lighter=True); q = Pad.of(im); s.r, s.s, s.a = q.r, q.s, q.a
    def image(s, line=True):
        im = s.raw()
        if line and not s.done: im = outline(im, PAL, lit_lighter=True)
        if s.noline.any() and line and not s.done:                # nothing is drawn round what asked for no line
            a = np.array(im); o = s.a > 0; near = ndimage.binary_dilation(s.on & ~s.noline); a[~o & ~near] = 0; im = Image.fromarray(a, 'RGBA')
        for q in getattr(s, 'sh', []): im = contact_shadow(im, *q, pal=PAL)
        return im


FONT = {'A': ('.#.', '#.#', '###', '#.#', '#.#'), 'B': ('##.', '#.#', '##.', '#.#', '##.'), 'C': ('.##', '#..', '#..', '#..', '.##'), 'D': ('##.', '#.#', '#.#', '#.#', '##.'), 'E': ('###', '#..', '##.', '#..', '###'),
        'F': ('###', '#..', '##.', '#..', '#..'), 'G': ('.##', '#..', '#.#', '#.#', '.##'), 'H': ('#.#', '#.#', '###', '#.#', '#.#'), 'I': ('#', '#', '#', '#', '#'), 'J': ('..#', '..#', '..#', '#.#', '.#.'), 'K': ('#.#', '#.#', '##.', '#.#', '#.#'),
        'L': ('#..', '#..', '#..', '#..', '###'), 'M': ('#...#', '##.##', '#.#.#', '#...#', '#...#'), 'N': ('#..#', '##.#', '#.##', '#..#', '#..#'), 'O': ('###', '#.#', '#.#', '#.#', '###'), 'P': ('##.', '#.#', '##.', '#..', '#..'),
        'R': ('##.', '#.#', '##.', '#.#', '#.#'), 'S': ('.##', '#..', '.#.', '..#', '##.'), 'T': ('###', '.#.', '.#.', '.#.', '.#.'), 'U': ('#.#', '#.#', '#.#', '#.#', '###'), 'V': ('#.#', '#.#', '#.#', '#.#', '.#.'), 'W': ('#...#', '#...#', '#.#.#', '##.##', '#...#'),
        'Y': ('#.#', '#.#', '.#.', '.#.', '.#.'), 'Z': ('#####', '...#.', '..#..', '.#...', '#####'), '!': ('#', '#', '#', '.', '#'), '?': ('##.', '..#', '.#.', '...', '.#.'), '1': ('.#', '##', '.#', '.#', '.#'), '2': ('##.', '..#', '.#.', '#..', '###'), '3': ('##.', '..#', '.#.', '..#', '##.'), '0': ('###', '#.#', '#.#', '#.#', '###')}


# ==================================================================== for models
def seated(who):
    """Somebody of assets/actors sitting down, facing us, made from their standing picture as the game does it (TownLife.bench_tex)."""
    fr = Image.open(P('assets/actors/%s.png' % who)).convert('RGBA').crop((0, 40, 32, 80)); bot = fr.getbbox()[3]; o = Image.new('RGBA', (32, 40)); o.paste(fr.crop((0, 0, 32, bot - 7)), (0, 4)); o.paste(fr.crop((0, bot - 3, 32, bot)), (0, bot - 3)); return o
def snowcap(v, seed=1, thick=1, share=.86, ramp=('snow', 6), skip=(), zmin=0):
    """Snow on every top that is open to the sky: a layer that stops short of some edges, thicker toward the middle of a wide top."""
    on = v.m >= 0; H = v.H; f = np.random.RandomState(seed).rand(v.W // 3 + 2, v.D // 3 + 2); skip = [mid(q) for q in skip]; top = np.full((v.W, v.D), -1)
    for z in range(H): top[on[:, :, z]] = z
    for x in range(v.W):
        for y in range(v.D):
            z = top[x, y]
            if z < zmin or z + 1 >= H or v.glow[x, y, z] or v.m[x, y, z] in skip: continue
            if f[x // 3, y // 3] > share and (x == 0 or y == 0 or x == v.W - 1 or y == v.D - 1 or min(top[x - 1, y], top[x + 1, y], top[x, y - 1], top[x, y + 1]) < z - 1): continue
            n = 0
            while n < 4 and all(0 <= a < v.W and 0 <= b < v.D and abs(top[a, b] - z) <= 1 for a, b in ((x - n - 1, y), (x + n + 1, y), (x, y - n - 1), (x, y + n + 1))): n += 1
            for k in range(1, 1 + thick + (1 if n >= 3 and thick > 0 else 0)):
                if z + k < H: v.m[x, y, z + k] = mid(ramp); v.n[x, y, z + k] = 0; v.flat[x, y, z + k] = False; v.glow[x, y, z + k] = False; v.cap[x, y, z + k] = False


def wheel(v, cx, y0, cz, r, wood=('wood', 3), tyre=('iron', 3), hub=('iron', 4), w=2, n=6, turn=.2):
    """A spoked wheel standing across x, its face to the viewer, from y0 to y0 + w."""
    X, Y, Z = v._grid(); d = np.hypot(X - cx, Z - cz); band = (Y >= y0) & (Y < y0 + w)
    v._set((d <= r) & (d > r - 1.4) & band, tyre); v._set((d <= r - 1.4) & (d > r - 2.6) & band, wood)
    a = np.arctan2(Z - cz, X - cx)
    for k in range(n): t = turn + k * 2 * math.pi / n; q = np.abs((X - cx) * math.sin(t) - (Z - cz) * math.cos(t)) < .62; v._set(q & (np.cos(a - t) > 0) & (d <= r - 1.4) & band, wood)
    v._set((d <= max(1.5, r * .2)) & (Y >= y0) & (Y < y0 + w + 1), hub)


def rope(v, a, b, sag=4, col=('straw', 2), r=.72, n=9):
    """A rope hanging between two points."""
    p = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, a[2] + (b[2] - a[2]) * i / n - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    for i in range(n): v.rod(p[i], p[i + 1], r, col)


# ==================================================================== cutting to size
def trimmed(im, keep_foot=True):
    """The picture without the empty columns at its sides (as many off each, so its middle stays) and the empty rows on top."""
    a = np.array(im)[..., 3]; xs = np.nonzero(a.any(0))[0]; ys = np.nonzero(a.any(1))[0]; k = min(xs[0], im.width - 1 - xs[-1]); return im.crop((k, ys[0], im.width - k, im.height)), int(k), int(ys[0])


def drawn(name):
    """(picture, meta) of a piece, cut to size, its lights moved with it."""
    d = PIECES[name]; im = d['draw'](); im, dx, dy = trimmed(im); m = dict(d['meta']); w = dict(m['wild'])
    if 'lights' in w: w['lights'] = [[k[0], int(k[1] - dx), int(k[2] - dy)] + list(k[3:]) for k in w['lights']]
    m['wild'] = w; m['parts'] = []; W, H = d.get('size', (0, 0))
    for q in d.get('parts', []):
        x, y, a, b = q['box']; pics = []
        for k in range(q['n']):
            p = Pad(W, H, 1); over = q['fn'](p, k); im_ = p.image(q['line'])
            if isinstance(over, tuple): im_.alpha_composite(over[0], over[1:])                      # (a picture to lay on top, and where)
            pics.append(im_.crop((x, y, x + a, y + b)))
        m['parts'].append({'at': (int(x - dx), int(y - dy)), 'pics': pics, 't': q['t']})
    return im, m
