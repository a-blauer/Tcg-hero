# 1.7.0: the kit the redrawn enemies are painted with. Each body part is a simple solid (a limb, a ball, a plate) worked out pixel by pixel
# at the size it is shown: its own roundness gives the light on it, cut into the few steps of a palette ramp; a part in front of another
# is edged where they meet; one dark line goes round the whole. Fifteen frames to a foe: 0-1 at rest, 2-5 walking, 6 and 9 the wind-up,
# 7 the strike, 8 hurt, 10 the follow-through, 11-12 coming toward you, 13-14 going away.
import json, math, os
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
RAMPS = json.load(open(ROOT + 'data/palette.json'))['ramps']
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def ramp(spec):
    """'leaf' (five steps taken evenly from it) or a list like ['leaf:1', 'leaf:3', ...], dark to light."""
    if isinstance(spec, str): r = RAMPS[spec]; return [rgb(r[round(i * (len(r) - 1) / 4)]) for i in range(5)]
    return [rgb(RAMPS[c.split(':')[0]][int(c.split(':')[1])]) for c in spec]
SCALE = [1.0]      # a giant, a runt and an alpha are drawn at their own size: every solid is worked out again for it, nothing is stretched
PALL = np.array([rgb(c) for v in RAMPS.values() for c in v], int)
def pal_near(c): return tuple(int(v) for v in PALL[np.argmin(((PALL - np.array(c)) ** 2).sum(1))])
def even(v): r = int(math.floor(v + .5)); return r + r % 2      # (as the game's own checks work a sized frame out)
L = np.array([-.52, -.68, .52]); L /= np.linalg.norm(L)


class Fig:
    def __init__(s, S, ox=0, oy=0):
        k = SCALE[0]; T = even(S * k) if k != 1 else S; s.k = T / S; s.T = T; N = T + 8; s.S = N       # four pixels to spare all round, cut off at the end
        s.im = np.zeros((N, N, 3), np.uint8); s.a = np.zeros((N, N), bool); s.dk = np.zeros((N, N, 3), np.uint8); q = (np.arange(N) + .5 - 4) / s.k; s.X, s.Y = np.meshgrid(q, q); s.ox = ox; s.oy = oy
    def lay(s, m, nx, ny, r, bias=0., edge=True, flat=None):
        """Lay a part down: m its shape, nx/ny which way its surface faces."""
        if isinstance(r, str) or isinstance(r[0], str): r = ramp(r)
        if not m.any(): return m
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); v = nx * L[0] + ny * L[1] + nz * L[2] + bias; q = np.digitize(v, (.02, .34, .62, .86)) if flat is None else np.full(m.shape, flat)
        if edge:                                                                      # where it stands in front of something, its shaded side is edged
            over = s.a & ~m; near = np.zeros_like(m)
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): near |= np.roll(np.roll(over, -dy, 0), -dx, 1)
            q = np.where(near & m, 0, q)
        cols = np.array(r, np.uint8); s.im[m] = cols[q[m]]; s.dk[m] = pal_near(np.array(r[0]) * .52 + np.array((14, 10, 22)) * .48); s.a |= m; return m
    def limb(s, a, b, ra, rb, r, **k):
        ax, ay = a[0] + s.ox, a[1] + s.oy; bx, by = b[0] + s.ox, b[1] + s.oy; dx, dy = bx - ax, by - ay; q = max(1e-6, dx * dx + dy * dy); t = np.clip(((s.X - ax) * dx + (s.Y - ay) * dy) / q, 0, 1); rad = ra + (rb - ra) * t; ex = s.X - ax - dx * t; ey = s.Y - ay - dy * t; return s.lay(ex * ex + ey * ey <= rad * rad, ex / rad, ey / rad, r, **k)
    def ball(s, c, rx, ry, r, rot=0., cut=None, **k):
        x = s.X - c[0] - s.ox; y = s.Y - c[1] - s.oy; ca, sa = math.cos(rot), math.sin(rot); u = (x * ca + y * sa) / rx; v = (-x * sa + y * ca) / ry; m = u * u + v * v <= 1
        if cut is not None: m &= cut(x, y)
        return s.lay(m, u * ca - v * sa, u * sa + v * ca, r, **k)
    def plate(s, pts, r, n=(0, 0), curve=.6, **k):
        """A flat piece with a given outline: cloth, an ear, a blade. n is the way it faces, curve how much it rounds to its edges."""
        P = [(x + s.ox, y + s.oy) for x, y in pts]; m = np.zeros((s.S, s.S), bool); j = len(P) - 1
        for i in range(len(P)): (xi, yi), (xj, yj) = P[i], P[j]; m ^= ((yi > s.Y) != (yj > s.Y)) & (s.X < (xj - xi) * (s.Y - yi) / ((yj - yi) or 1e-9) + xi); j = i
        if not m.any(): return m
        cx, cy = s.X[m].mean(), s.Y[m].mean(); w = max(1, np.ptp(s.X[m]) / 2 + .5); h = max(1, np.ptp(s.Y[m]) / 2 + .5); return s.lay(m, np.clip(n[0] + (s.X - cx) / w * curve, -.9, .9), np.clip(n[1] + (s.Y - cy) / h * curve, -.9, .9), r, **k)
    def px(s, x, y, c, over=True):
        x, y = int(round(x + s.ox)), int(round(y + s.oy)); c = rgb(RAMPS[c.split(':')[0]][int(c.split(':')[1])]) if isinstance(c, str) else c
        x0, x1 = int(round(x * s.k)) + 4, int(round((x + 1) * s.k)) + 4; y0, y1 = int(round(y * s.k)) + 4, int(round((y + 1) * s.k)) + 4
        for b in range(max(0, y0), min(s.S, max(y1, y0 + 1))):
            for a in range(max(0, x0), min(s.S, max(x1, x0 + 1))):
                if s.a[b, a] or not over: s.im[b, a] = c; s.dk[b, a] = s.dk[b, a] if s.dk[b, a].any() else pal_near(np.array(c) * .35); s.a[b, a] = True
    def line(s, a, b, c, over=True):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for i in range(n + 1): s.px(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, c, over)
    def done(s):
        out = np.zeros((s.S, s.S, 4), np.uint8); out[..., :3] = s.im; out[..., 3] = s.a * 255; e = np.zeros_like(s.a); d = np.zeros_like(s.im)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            q = np.roll(np.roll(s.a, dy, 0), dx, 1) & ~s.a & ~e; q[0 if dy == 1 else slice(0, 0)] = False; d[q] = np.roll(np.roll(s.dk, dy, 0), dx, 1)[q]; e |= q
        out[e, :3] = d[e]; out[e, 3] = 255; out = out[4:-4, 4:-4]; out[0] = out[-1] = 0; out[:, 0] = out[:, -1] = 0; return out


def pol(c, a, r): return (c[0] + math.cos(math.radians(a)) * r, c[1] + math.sin(math.radians(a)) * r)
def knee(a, b, l1, l2, way):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = min(math.hypot(dx, dy), l1 + l2 - .01) or .01; k = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0, l1 * l1 - k * k)); return (a[0] + dx / d * k - dy / d * h * way, a[1] + dy / d * k + dx / d * h * way)
def sheet(frames, name, rows=1, view=5):
    S = frames[0].shape[0]; im = np.concatenate(frames, 1); im = np.concatenate([im] * rows, 0); return im
def flying(name): return any(e['id'] == name and e.get('flying') for e in json.load(open(ROOT + 'data/enemies.json')))
def grounded(frames):
    """Move the whole sheet up or down so that its lowest foot is on the row the game stands things on (three up from the bottom of a frame)."""
    S = frames[0].shape[0]; out = []
    for g in (range(0, 1), range(1, 2), range(2, 6), range(6, 9), range(9, 11), range(11, 13), range(13, 15)):      # standing, walking, the blow, the way back, coming, going: each lot by its own lowest foot
        low = max(int(np.where((frames[i][..., 3] > 0).any(1))[0].max()) for i in g); d = S - 3 - low
        for i in g: f = frames[i]; q = np.zeros_like(f); q[max(0, d):S + min(0, d)] = f[max(0, -d):S - max(0, d)]; out.append(q if d else f)
    return out
def install(name, draw):
    """Write the sheet and its giant, runt and alpha, and set the enemy's frame size and the box its frames 0 to 5 fill in data/enemies.json."""
    for v, k in (('', 1.0), ('giant', 1.3), ('runt', .78), ('alpha', 1.755)):
        SCALE[0] = k; frames = draw(); SCALE[0] = 1.0; frames = frames if flying(name) else grounded(frames)
        Image.fromarray(np.concatenate(frames, 1)).save(ROOT + ('assets/creatures/%s.png' % name if not v else 'assets/creatures/sized/%s_%s.png' % (name, v)))
        if v: print('  ', v, frames[0].shape[0]); continue
        S = frames[0].shape[0]; a = np.any([f[..., 3] > 0 for f in frames[:6]], 0); ys, xs = np.where(a); path = ROOT + 'data/enemies.json'; E = json.load(open(path))
        for e in E:
            if e['id'] == name: e['size'] = S; e['box'] = [int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1]; print(name, S, e['box'], 'feet', int(np.where((frames[0][..., 3] > 0).any(1))[0].max()), 'want', S - 3)
        json.dump(E, open(path, 'w'))
def save(name, frames): Image.fromarray(sheet(frames, name)).save(ROOT + 'assets/creatures/%s.png' % name); print(name, len(frames), frames[0].shape)
def look(sets, path, k=4, bg=(96, 160, 74)):
    S = max(f[0].shape[0] for f in sets); m = Image.new('RGB', (S * 15 * k, S * len(sets) * k), bg)
    for j, fr in enumerate(sets):
        for i, f in enumerate(fr): t = Image.fromarray(f).resize((f.shape[1] * k, f.shape[0] * k), 0); m.paste(t, (i * S * k, j * S * k + (S - f.shape[0]) * k), t)
    m.thumbnail((1920, 4000), Image.LANCZOS) if m.width > 1920 else 0; m.save(path); print(m.size)
