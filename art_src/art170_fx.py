# 1.7.0: the game's effects as drawn animations. Each is worked out here as light and shade, frame by frame, in whole pixels, and saved
# with six steps of brightness and no colour: the game gives it the colours of a palette ramp (fire, ice, gold, leaf, violet...), so one
# explosion serves every element. assets/fx/fx2.png holds them all, data/fx2.json says where each is: [y, w, h, frames, fps, foot, per row, angles],
# foot being the row that stands on the spot the effect is at; an effect with angles holds its frames once for each of sixteen. src/fx_sheet.gd plays them. Rerun: python3 art_src/art170_fx.py
import json, math, os, random
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
OUT = {}


def vnoise(shape, cell, seed, z=0.0):
    """Smooth value noise over a plane, drifting as z grows."""
    h, w = shape; r = np.random.RandomState(seed); gz = int(math.floor(z)); fz = z - gz; fz = fz * fz * (3 - 2 * fz)
    gh, gw = int(h / cell) + 3, int(w / cell) + 3; g = r.rand(64, gh, gw); a = g[gz % 64] * (1 - fz) + g[(gz + 1) % 64] * fz
    y = np.arange(h) / cell; x = np.arange(w) / cell; y0 = y.astype(int); x0 = x.astype(int); fy = (y - y0); fx = (x - x0); fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = (fx * fx * (3 - 2 * fx))[None, :]
    return (a[y0][:, x0] * (1 - fy) + a[y0 + 1][:, x0] * fy) * (1 - fx) + (a[y0][:, x0 + 1] * (1 - fy) + a[y0 + 1][:, x0 + 1] * fy) * fx
def fbm(shape, cell, seed, z=0.0): return vnoise(shape, cell, seed, z) * .6 + vnoise(shape, cell / 2, seed + 1, z * 1.6) * .28 + vnoise(shape, cell / 4, seed + 2, z * 2.3) * .12
def grid(w, h, cx, cy): yy, xx = np.mgrid[0:h, 0:w]; return xx - cx + .0, yy - cy + .0
def ease(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3
def steps(v): return np.clip(np.floor(v * 6 + .5), 0, 6).astype(np.uint8)
def keep(name, frames, fps, foot): OUT[name] = (frames, fps, foot); print(name, frames[0].shape[::-1], len(frames))
def clean(a):
    """Drop single stray pixels, so an edge is a shape and not dust."""
    m = a > 0; n = np.zeros(a.shape, int)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): n += np.roll(np.roll(m, dy, 0), dx, 1)
    a = a.copy(); a[m & (n == 0)] = 0; return a
def dot(a, x, y, v, s=1):
    x = int(round(x)); y = int(round(y)); h, w = a.shape
    for j in range(s):
        for i in range(s):
            if 0 <= x + i < w and 0 <= y + j < h: a[y + j, x + i] = max(a[y + j, x + i], v)
def ball(a, x, y, r, lo, hi, over=True):
    """A shaded puff: lit from the upper left, its foot dark."""
    h, w = a.shape; X, Y = grid(w, h, x, y); d = np.hypot(X, Y); m = d <= r
    if r < .6: return
    z = np.sqrt(np.clip(r * r - d * d, 0, None)); l = (-X * .42 - Y * .72 + z * .55) / max(r, .1); v = lo + (hi - lo) * np.clip(.18 + l * .84, 0, 1); a[m] = np.round(v[m]).astype(np.uint8)
def cloud(shape, B, lo, hi, seed=1, z=0.0, cell=9):
    """Puffs run together into one bank: a single lumpy surface lit from the upper left, not a heap of balls. B holds (x, y, r)."""
    h, w = shape; H = np.zeros(shape)
    for (x, y, r) in B:
        if r < .8: continue
        X, Y = grid(w, h, x, y); q = 1 - (X * X + Y * Y) / (r * r); H = np.maximum(H, np.where(q > 0, np.sqrt(np.clip(q, 0, 1)) * r, 0))
    m = H > 0; n = fbm(shape, cell, seed, z); H2 = H + n * 7 * np.clip(H / 6, 0, 1); K = np.array([1, 2, 1]) / 4
    for _ in range(3): H2 = sum(K[i] * np.roll(H2, i - 1, 0) for i in range(3)); H2 = sum(K[i] * np.roll(H2, i - 1, 1) for i in range(3))
    gy, gx = np.gradient(H2); l = (gx * .55 + gy * .95) / np.sqrt(1 + gx * gx + gy * gy); v = lo + (hi - lo) * np.clip(.46 + l * .72, 0, 1)
    a = np.zeros(shape, np.uint8); a[m] = np.clip(np.round(v[m]), 1, 6); return a
def stroke(a, pts, w0, w1, hi, lo):
    """A strand along points, thick w0 to w1, lit on its upper side."""
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        k = i / max(1, n - 1); r = (w0 + (w1 - w0) * k) / 2
        for j in range(-int(r + 1), int(r + 1) + 1):
            for q in range(-int(r + 1), int(r + 1) + 1):
                if q * q + j * j <= r * r + .2: dot(a, x + q, y + j, hi if j <= 0 and q <= 0 else lo)


def boom():
    for nm, W, BR in (('boom_s', 44, 16), ('boom', 68, 27), ('boom_big', 104, 44)): _boom(nm, W, BR)
def _boom(nm, W, BR):
    u = BR / 39; fr = []; sm = []; N = 14; r = random.Random(5); sp = [(r.random() * math.tau, r.uniform(20, 44), r.uniform(.0, .25)) for _ in range(22)]
    X, Y = grid(W, W, W / 2, W / 2 + 2); A = np.arctan2(Y, X)
    for f in range(N):
        t = f / (N - 1); R = (9 + 30 * ease(t * 1.7)) * u; lump = fbm((W, W), 13 * u ** .7, 3, t * 3) ; d = np.hypot(X, Y * 1.06) / R
        body = np.clip(1.25 - d ** 1.6 - (lump - .5) * 1.5, 0, 1.4); hole = np.clip((t - .22) * 2.4 - d * .9 + (lump - .4) * 1.2, 0, 1)
        heat = np.clip(1.25 - t * 1.25, 0, 1); a = steps(np.clip(body, 0, 1) * (.42 + .62 * heat) * (body > .22) * (hole < .30))
        if f == 0: a = steps((d < 1.05) * 1.0)
        if f == 1: a = np.maximum(a, steps((d < .62) * 1.0))
        a = clean(a)
        for (an, dist, dl) in sp:
            k = (t - dl) / .62
            if 0 < k < 1:
                q = (12 + dist * ease(k)) * u; x = W / 2 + math.cos(an) * q; y = W / 2 + math.sin(an) * q * .9 + k * k * 10; dot(a, x, y, 6 if k < .4 else (4 if k < .75 else 2), 2 if k < .5 else 1); dot(a, x - math.cos(an) * 2, y - math.sin(an) * 2, 4 if k < .5 else 2)
        fr.append(a if t < .8 else np.where(a > 1, a - 1, 0).astype(np.uint8))
        s = np.zeros((W, W), np.uint8)
        if t > .18:
            k = (t - .18) / .82; rr = random.Random(9); P = []
            for i in range(13):
                an = i * math.tau / 13 + rr.random() * .5; q = (10 + 21 * ease(k) * rr.uniform(.7, 1.15)) * u; rad = u * (13 - 11 * k) * rr.uniform(.7, 1.1)
                P.append((W / 2 + math.cos(an) * q, W / 2 + math.sin(an) * q * .85 - k * 15, rad))
            s = clean(cloud((W, W), P, 1.4 - k * .5, 5.2 - k * 2, 5, t * 2))
        sm.append(s)
    keep(nm, fr, 26, W // 2); keep(nm + '_smoke', sm, 22, W // 2)


def wave():
    """A ground shockwave: a wall of dust or light running outward, tall at first. Round, and it ends exactly at the reach its number names."""
    for RR in (16, 20, 24, 30, 34, 44, 50, 58, 72, 96):
        W = RR * 2 + 16; TT = 9 + RR * .2; H = int(W + TT); cx, cy = W / 2, H - W / 2; N = 12; fr = []; X, Y = grid(W, H, cx, cy); d = np.hypot(X, Y)
        for f in range(N):
            t = f / (N - 1); R = RR * (.16 + .84 * ease(t * 1.3)); a = np.zeros((H, W), np.uint8); tall = TT * (1 - t) ** .8 + 1.5; thick = RR * .07 * (1 - t) + 1.2; n = int(RR * 5)
            ring = (d < R) & (d > R - thick * 1.9); a[ring] = np.where(((d[ring] - R + thick * 1.9) / (thick * 1.9)) > .6, 3, 2 if t < .7 else 1)
            fl = (d < R - thick * 1.9) & (fbm((H, W), 11, 4, t) > .5 + t * .4) & (t < .5); a[fl] = 1
            for i in sorted(range(n), key=lambda i: math.sin(i * math.tau / n)):
                an = i * math.tau / n; rough = .70 + .34 * math.sin(an * 7 + f * .7) * math.sin(an * 4 - f * .4 + 1) + .12 * math.sin(an * 17 + 2 + f); x = cx + math.cos(an) * R; y = cy + math.sin(an) * R; h = max(1, tall * max(.2, rough))
                for j in range(int(h)): k = j / h; dot(a, x + math.cos(an) * k * 2, y - j, 0, 2); ix, iy = int(round(x + math.cos(an) * k * 2)), int(round(y - j)); v = max(1, min(6, round(2 + 4 * k ** .7 - t * 1.6 + (.8 if math.cos(an + 2.2) > .3 else 0)))); a[max(0, min(H - 1, iy)), max(0, min(W - 1, ix)):max(0, min(W - 1, ix)) + 2] = v
            if t > .66: a[vnoise((H, W), 9, 8, 0) < (t - .66) * 2.9] = 0
            fr.append(clean(a))
        keep('wave_%d' % RR, fr, 24, int(cy))


def spikes():
    """One clump of crystal driven up out of the ground: up in four frames, a glint, then it cracks and drops. The game stands them where the cold reached."""
    for v, (h, lean, side) in enumerate(((25, .10, 1), (31, -.08, -1), (20, .22, -1), (27, -.22, 1))):
        W, H = 34, 46; cx, base = W / 2, 40; r = random.Random(20 + v); fr = []; S = [(-6 * side, .55, 6, -.34 * side), (6 * side, .68, 7, .28 * side), (0, 1, 9.5, lean)]
        for f in range(13):
            up = [.35, .85, 1.12, 1, 1, 1, 1, 1, 1, .8, .5, .25, 0][f]; a = np.zeros((H, W), np.uint8)
            for (ox, hh, w, ln) in S:
                L = h * hh * up
                for j in range(int(L)):
                    q = j / max(1, L); ww = max(1, w * (min(1, .74 + q * .9) if q < .28 else (1 - ((q - .28) / .72) ** 1.2))); x0 = cx + ox + ln * j - ww / 2; iw = int(round(ww))
                    for i in range(iw):
                        u = (i + .5) / iw; c = 5 if u < .22 else 6 if u < .4 else 4 if u < .55 else 3 if u < .8 else 1
                        if j < 3: c = max(1, c - 1)
                        if j > L - 3: c = 6
                        ix, iy = int(round(x0 + i)), base - j
                        if 0 <= ix < W and 0 <= iy < H: a[iy, ix] = c
            if 3 <= f <= 6:                                                                              # a gleam running up the face
                y = base - int((f - 2) / 5 * h); row = a[y:y + 2]; row[row > 2] = 6
            if f < 2 or f > 8:
                for q in range(7): e = (f + 1) * 5 if f < 2 else (f - 7) * 5; an = r.uniform(-math.pi, 0); dot(a, cx + math.cos(an) * e * r.uniform(.5, 1), base - 4 + math.sin(an) * e * r.uniform(.4, 1.2) + (0 if f < 2 else (f - 8) * 4 - 8), r.choice((6, 5, 4)), 2 if r.random() < .4 and f < 11 else 1)
            for x in range(-11, 12):                                                                     # rime where it breaks the ground
                if f < 11 and abs(x) < 11 * min(1, up): dot(a, cx + x, base + (1 if abs(x) < 7 else 0), 4 if x % 3 else 5)
            fr.append(a)
        keep('spike_%d' % v, fr, 16, base)


def frost():
    """The breath of cold that goes out ahead of the crystals: a low rolling mist, round, to its reach."""
    for RR in (24, 34, 54, 62, 72):
        W = RR * 2 + 8; N = 13; c = W / 2; fr = []; X, Y = grid(W, W, c, c); d = np.hypot(X, Y)
        for f in range(N):
            t = f / (N - 1); R = RR * (.2 + .8 * ease(t * 1.5)); n = fbm((W, W), 13, 21, t * 2.2); edge = np.clip(1 - np.abs(d - R * .86) / (RR * .26 - 5 * t), 0, 1); v = edge * np.clip((n - .24) * 2.5, 0, 1.2) * (1.15 - t); v[d > R] = 0
            a = steps(np.where(v > .2, v, 0)); rim = (np.abs(d - R + 1) < 1.1) & (t < .75); a[rim] = 6 if t < .35 else 4; fr.append(clean(a))
        keep('frost_%d' % RR, fr, 24, int(c))


def burst():
    """A blow of some element landing: a flash, shards of light thrown out, sparks."""
    for name, W, N, n, big in (('burst', 56, 9, 9, 1.0), ('burst_big', 92, 11, 13, 1.7)):
        r = random.Random(11); sh = [(i * math.tau / n + r.uniform(-.16, .16), r.uniform(.9, 1.15) if i % 2 else r.uniform(.5, .7)) for i in range(n)]; fr = []; c = W / 2
        X, Y = grid(W, W, c, c); D = np.hypot(X, Y)
        for f in range(N):
            t = f / (N - 1); a = np.zeros((W, W), np.uint8)
            if f == 0: a[D < 7 * big] = 6; a[(np.abs(X) < 1.5 * big) & (np.abs(Y) < 15 * big)] = 6; a[(np.abs(Y) < 1.5 * big) & (np.abs(X) < 15 * big)] = 6
            else:
                e = ease(t * 1.5); inn = 25 * big * max(0, (t - .22) / .78) ** .8; core = 8.5 * big * max(0, 1 - t * 2.6)
                for (an, ln) in sh:
                    r0 = inn * ln; r1 = 25 * big * e * ln; w = (6.6 if n < 10 else 7.4) * big ** .8 * (1 - t) ** .9
                    if r1 - r0 < 1: continue
                    for q in np.arange(r0, r1, .5):
                        u = (q - r0) / (r1 - r0); hw = w * (u / .22 if u < .22 else ((1 - u) / .78) ** 1.15) / 2
                        for j in np.arange(-hw, hw + .01, .5):
                            x = c + math.cos(an) * q - math.sin(an) * j; y = c + math.sin(an) * q + math.cos(an) * j; v = (6 if abs(j) < hw * .4 else 4) - (1 if t > .5 else 0) - (1 if t > .75 else 0); dot(a, x, y, v)
                a[D < core] = 6; ring = (np.abs(D - 23 * big * e) < 1.0) & (t < .4) & (np.sin(np.arctan2(Y, X) * n + 1) > -.2); a[ring & (a == 0)] = 2
                rr = random.Random(3)
                for i in range(int(9 * big)):
                    an = rr.random() * math.tau; q = (13 + 15 * rr.random()) * big * e; dot(a, c + math.cos(an) * q, c + math.sin(an) * q + t * t * 7, 5 if t < .4 else 3 if t < .75 else 2, 2 if t < .45 and i % 2 else 1)
            fr.append(clean(a) if f and f < N - 2 else a)
        keep(name, fr, 28, W // 2)


def heal():
    """Two ribbons of light winding up round you: they climb (0-6), wind on for as long as it lasts (7-22, a loop), and thin away."""
    W, H = 56, 80; N = 29; fr = []; cx = W / 2; base = 70; r = random.Random(4); mo = [(r.uniform(-18, 18), r.random(), r.choice((0, 0, 1))) for _ in range(11)]
    for f in range(N):
        a = np.zeros((H, W), np.uint8); rise = ease((f + 1) / 8); fade = max(0, (f - 22) / 6); ph0 = f * math.pi / 16
        for strand in (0, 1):
            for j in np.arange(0, 1, .006):
                y = j * 58 * rise; ph = j * 6.4 - ph0 * 2 + strand * math.pi; x = math.cos(ph) * (18 - j * 7); front = math.sin(ph) > -.15; tail = min(1, j * 3) * min(1, (1 - j) * 4); w = (3.4 if front else 1.6) * tail * (1 - fade)
                if w < .5 or (fade > 0 and j < fade * .9): continue
                for q in range(int(math.ceil(w))): dot(a, cx + x, base - y + math.sin(ph) * 4 + q, (6 if q == 0 else 4) if front else 2, 2 if front else 1)
        for (x, p, plus) in mo:
            k = (f / 16 + p) % 1; y = base - 4 - k * 56; v = 6 if k < .4 else 4 if k < .75 else 2
            if (f > 22 and k < fade) or k > .95 or f < k * 7: continue
            if plus and k < .8:
                for q in range(-2, 3): dot(a, cx + x + q, y, v); dot(a, cx + x, y + q, v)
            else: dot(a, cx + x, y, v, 2 if k < .5 else 1)
        X, Y = grid(W, H, cx, base); d = np.hypot(X, Y / .4); g = (np.abs(d - (20 + math.sin(f * math.tau / 16) * 1.5) * min(1, .4 + f / 6)) < 1.5) & (f < 26); a[g & (a == 0)] = 3
        fr.append(a)
    keep('heal', fr, 18, base)


def dome():
    """A bubble of force round you, with the light sliding over it. Loops. The big one is for a card."""
    for nm, W, H, rx, ry in (('dome', 48, 58, 20, 25), ('dome_big', 100, 124, 46, 58)): _dome(nm, W, H, rx, ry)
def _dome(nm, W, H, rx, ry):
    N = 24; fr = []; cx, cy = W / 2, ry + 3; X, Y = grid(W, H, cx, cy); d = np.hypot(X / rx, Y / ry); g = rx / 20
    for f in range(N):
        t = f / N; a = np.zeros((H, W), np.uint8); px = 1.6 / rx; a[(d <= 1) & (d > 1 - px)] = 4; a[(d <= 1 - px) & (d > 1 - 2 * px)] = 2; top = (d <= 1) & (d > 1 - 1.5 * px) & (Y < -8) & (X < 4); a[top] = 6
        hx = (X + (np.floor(Y / 8) % 2) * 5) % 10; hexl = ((hx < 1) | (np.abs(Y % 8) < 1)) & (d < 1 - 3 * px); band = np.abs(((X + Y * .6) / (60 * g) - t * 2 + 3) % 2 - 1) < .16      # facets, seen only where the light passes
        a[hexl & band] = 4; a[hexl & (np.abs(((X + Y * .6) / (60 * g) - t * 2 + 3) % 2 - 1) < .07)] = 6
        gl = np.hypot((X + 8 * g) / (4.6 * g), (Y + 14 * g) / (2.6 * g)) < 1; a[gl] = 6; a[np.hypot((X + 12.5 * g) / (1.5 * g), (Y + 8 * g) / (2.2 * g)) < 1] = 5
        fr.append(a)
    keep(nm, fr, 14, 2 * ry + 4)


def blink():
    W, H = 56, 84; N = 11; fr = []; cx = W / 2; base = 72; r = random.Random(8); st = [(r.uniform(-1, 1), r.uniform(.5, 1), r.random()) for _ in range(16)]
    for f in range(N):
        t = f / (N - 1); a = np.zeros((H, W), np.uint8); w = 15 * (1 - ease(t * 1.4)) + 1; h = 40 + 26 * ease(t)
        if t < .85:
            for y in range(int(h)):
                q = y / h; ww = w * math.sin(math.pi * min(1, q * .9 + .08)) ** .6
                for x in range(-int(ww), int(ww) + 1): u = abs(x) / max(1, ww); v = 6 if u < .35 else 4 if u < .7 else 2; dot(a, cx + x, base - y, max(1, v - (1 if t > .5 else 0)))
        for (x, s, p) in st:                                                                              # slivers of you drawn up after it
            k = min(1, t * 1.35 + p * .2); X0 = x * 20 * (1 - k * .75); y = base - 6 - (p * 34 + k * 30 * s); L = 7 * s * (1 - t) + 1
            for q in range(int(L)): dot(a, cx + X0, y + q, 5 if t < .4 else 3 if t < .7 else 2, 2 if t < .3 else 1)
        X, Y = grid(W, H, cx, base); dd = np.hypot(X, Y / .4); a[(np.abs(dd - 25 * ease(t * 1.4)) < 2.2 * (1 - t) + .4) & (a == 0) & (t < .9)] = 4 if t < .5 else 2
        fr.append(a)
    keep('blink', fr, 26, base)


def smoke():
    """A bank of smoke that rolls and holds. The first frames billow out, the middle loops, the last thin away."""
    W, H = 156, 112; N = 28; fr = []; cx, cy = W / 2, 66; r = random.Random(6); B = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(9, 18), r.random() * math.tau, r.uniform(.5, 1)) for _ in range(30)]; B.sort(key=lambda b: b[1])
    for f in range(N):
        a = np.zeros((H, W), np.uint8); out = ease((f + 1) / 6); gone = max(0, (f - 24) / 4); P = []; tt = (f - 5) / 20 * math.tau
        for (bx, by, rad, ph, sp) in B:
            m = math.hypot(bx, by); bx2, by2 = (bx / m, by / m) if m > 1 else (bx, by)
            x = cx + bx2 * 54 * out + math.sin(ph + tt * (1 if sp < .75 else 2)) * 4; y = cy + by2 * 27 * out - 5 + math.cos(ph + tt) * 2.5 - gone * 8; q = rad * (.35 + .65 * out) * (1 - gone * .92) * (1 + .08 * math.sin(ph + tt * 2))
            P.append((x, y, q))
        fr.append(clean(cloud((H, W), P, 1.3, 5.4, 9, 1 + .6 * math.sin(tt), 13)))
    keep('smoke', fr, 12, int(cy))


def vines():
    """One bramble: it breaks the ground, whips up, curls over, and sways (frames 7 on loop)."""
    for v, (L, dx, bend) in enumerate(((44, 1, .10), (36, -1, .13), (52, -1, .085), (30, 1, .16), (48, 1, .12))):
        W, H = 52, 52; cx, base = W / 2 - dx * 6, 46; fr = []; N = 13
        for f in range(N):
            g = [.12, .34, .6, .82, .96, 1.04, 1][min(f, 6)]; sw = math.sin((f - 6) / 7 * math.tau) if f >= 6 else 0; a = np.zeros((H, W), np.uint8); x, y = cx, base; th = -math.pi / 2 - dx * .28; P = []; n = L * 2
            for q in range(int(n * min(1, g))): P.append((x, y)); th += dx * (.008 + bend * (q / n) ** 1.9 * (1 + sw * .10) + (1 - min(1, g)) * .03); x += math.cos(th) * .5; y += math.sin(th) * .5
            for k, (x, y) in enumerate(P):
                w = 5.2 * (1 - k / n) + 1.3; iw = int(round(w)); up = abs(math.sin(math.atan2(P[min(k + 2, len(P) - 1)][1] - y, P[min(k + 2, len(P) - 1)][0] - x))) > .6
                for q in range(iw):
                    c = 1 if q == iw - 1 else (5 if q == 0 else 3 if q < iw * .6 else 2); ix, iy = (int(round(x - w / 2 + q)), int(round(y))) if up else (int(round(x)), int(round(y - w / 2 + q)))
                    if 0 <= ix < W and 0 <= iy < H: a[iy, ix] = c
            for k, (x, y) in enumerate(P):
                w = 5.2 * (1 - k / n) + 1.3; s = 1 if (k // 13) % 2 else -1
                if k % 13 == 7 and k < len(P) - 3: dot(a, x + s * (w / 2 + .6), y, 5); dot(a, x + s * (w / 2 + 1.6), y - 1, 6)
                if k % 26 == 18 and k < len(P) - 5:
                    for q in range(6):
                        for z in range(-(3 - abs(q - 2)), 3 - abs(q - 2)): dot(a, x + s * (w / 2 + 1 + q), y - 1 + z - q * .5, 0 if abs(q - 2) >= 3 else (6 if z == -1 and q < 4 else 5 if z < 0 else 3))
            for q in range(-7, 8):
                if abs(q) < 7 * min(1, .5 + g): dot(a, cx + q, base + (1 if abs(q) < 5 else 0), 1 if q % 3 else 2)
            fr.append(a)
        keep('vine_%d' % v, fr, 16, base)


def dust():
    for name, W, H, N, n, wide in (('dust', 72, 36, 10, 11, 26), ('dust_big', 128, 56, 12, 19, 50)):
        fr = []; r = random.Random(7); cx, base = W / 2, H - 9; B = [((1 if i % 2 else -1) * (.2 + .8 * i / n), r.uniform(4.4, 7.4) * (1.35 if W > 100 else 1), r.uniform(.4, 1)) for i in range(n)]
        for f in range(N):
            t = f / (N - 1); P = []
            for (x, rad, up) in B:
                q = rad * min(1, .5 + t * 2.4) * (1 - ease(max(0, t - .28) / .72)); P.append((cx + x * wide * ease(t * 1.2), base - up * (5 + 13 * ease(t)), q))
            fr.append(clean(cloud((H, W), P, 1.6, 6 - t * 1.8, 4, t)))
        keep(name, fr, 22, base)


def spun(name, W, N, fps, paint, turns=16):
    """An effect with a direction, drawn afresh at sixteen angles (frames run angle by angle): a pixel picture turned on screen breaks up."""
    fr = []
    for k in range(turns): fr += [paint(f / (N - 1), f, k * math.tau / turns, np.zeros((W, W), np.uint8), W / 2) for f in range(N)]
    keep(name, fr, fps, W // 2); OUT[name] = (fr, fps, W // 2, N)
def hit():
    """Steel on flesh: a white cut with a slant to it, then a spray thrown on past."""
    for nm, W, u in (('hit_s', 48, .62), ('hit', 72, 1.0)): _hit(nm, W, u)
def _hit(nm, W, u):
    r = random.Random(13); sp = [(r.uniform(-.62, .62), r.uniform(.55, 1.15)) for _ in range(13)]
    def paint(t, f, g, a, c):
        L = [14, 23, 20, 14, 8, 4, 0, 0][f]; w = [9, 6.5, 4.2, 2.8, 1.8, 1, 0, 0][f]; ca, sa = math.cos(g), math.sin(g); P = lambda q, v, val, s=1: dot(a, c + (q * ca - v * sa) * u, c + (q * sa + v * ca) * u, val, s if u > .8 else 1)
        for q in np.arange(-L, L + .1, .5):
            hw = w * (1 - abs(q) / (L + .1)) ** .8 / 2
            for j in np.arange(-hw, hw + .1, .5): P(j * .92 - q * .38, q * .92 + j * .38, 6 if abs(j) < hw * .55 else 4)
        for (an, ln) in sp:
            r1 = 31 * ln * ease(t * 1.5 + .08); r0 = 31 * ln * ease(max(0, t * 1.5 - .3))
            if t > .93: continue
            for q in np.arange(r0, r1, .6): k = (q - r0) / max(.1, r1 - r0); v = 6 if k > .7 and t < .5 else 5 if k > .4 else 3; P(math.cos(an) * q, math.sin(an) * q, max(1, v - int(t * 2.4)), 2 if (k > .6 and t < .45) else 1)
        return a
    spun(nm, W, 8, 30, paint)
def arc(a, c, g, R, a0, a1, w, head=1.0, squash=1.0):
    """A blade's sweep from a0 to a1: thin at its start, full near its leading edge, bright outside."""
    X, Y = grid(a.shape[1], a.shape[0], c, c); ca, sa = math.cos(-g), math.sin(-g); U = X * ca - Y * sa; V = (X * sa + Y * ca); A = np.arctan2(V, U); D = np.hypot(U, V); k = (A - a0) / max(.01, a1 - a0); m = (k >= 0) & (k <= 1); prof = np.clip(k, 0, 1) ** 1.1 * np.clip((1.0 - k) * 7, 0, 1) ** .6; th = w * prof; dd = R - D
    on = m & (dd >= 0) & (dd <= th) & (th > .6); q = dd / np.maximum(th, .1); val = np.where(q < .30, 6, np.where(q < .55, 5, np.where(q < .8, 3, 2))); val = np.where(k < .35, np.maximum(1, val - 2), val); a[on] = np.maximum(a[on], val[on]); return a
def slash():
    for nm, W, R in (('slash_s', 44, 17), ('slash', 60, 24), ('slash_big', 92, 39)): _slash(nm, W, R)
def _slash(nm, W, R):
    u = R / 27
    def paint(t, f, g, a, c):
        lead = [-.75, .25, 1.0, 1.25, 1.35, 1.4][f]; tail = [-1.3, -1.3, -1.05, -.35, .45, 1.05][f]; w = [7, 12, 13, 9, 5, 2.5][f] * u; arc(a, c, g, R, tail, lead, w)
        if 1 <= f <= 4:
            r = random.Random(f); 
            for _ in range(5): q = r.uniform(tail, lead); d = R + r.uniform(1, 4); dot(a, c + math.cos(g + q) * d, c + math.sin(g + q) * d, 5 if f < 3 else 3)
        return a
    spun(nm, W, 6, 26, paint)
def claw():
    """Three rips side by side, longest in the middle."""
    def paint(t, f, g, a, c):
        ca, sa = math.cos(g), math.sin(g)
        for i, (o, L) in enumerate(((-8, 17), (0, 23), (8, 17))):
            k = f - i * .35; e1 = min(1, max(0, k / 1.6)); e0 = min(1, max(0, (k - 2.2) / 3)); w = 5.5 * (1 - max(0, (f - 2) / 5))
            for q in np.arange(-1 + 2 * e0, -1 + 2 * e1, .5 / L):
                hw = max(0, w * (1 - q * q) ** .8 / 2)
                for j in np.arange(-hw, hw + .1, .5): u = o * .7 + 5 * (1 - q * q) + j; v = q * L; dot(a, c + u * ca - v * sa, c + u * sa + v * ca, 6 if abs(j) < hw * .5 else 4 if f < 5 else 3)
        return a
    spun('claw', 60, 7, 26, paint)
def stab():
    """A point driven in: a long needle of light and a small burst where it stops."""
    def paint(t, f, g, a, c):
        ca, sa = math.cos(g), math.sin(g); r0 = [-26, -20, -6, 8, 14, 16][f]; r1 = [2, 18, 20, 20, 19, 18][f]; w = [5, 8, 6, 4, 2.4, 1.4][f]
        for q in np.arange(r0, r1, .5):
            u = (q - r0) / (r1 - r0); hw = w * min(1, u * 1.3) * min(1, (1 - u) * 5) / 2
            for j in np.arange(-hw, hw + .1, .5): dot(a, c + q * ca - j * sa, c + q * sa + j * ca, 6 if abs(j) < hw * .5 else 4)
        if 1 <= f <= 4:
            for i in range(7): an = g + (i - 3) * .5; q0, q1 = 2 + f * 2.2, 4 + f * 3.4; [dot(a, c + ca * 18 + math.cos(an) * q, c + sa * 18 + math.sin(an) * q, 5 if f < 3 else 3) for q in np.arange(q0, q1, .6)]
        return a
    spun('stab', 64, 6, 26, paint)
def bite():
    """Two rows of teeth that snap shut."""
    W = 48; fr = []; cx = cy = W / 2
    for f in range(8):
        gap = [17, 14, 7, 0, 0, 0, 1, 2][f]; a = np.zeros((W, W), np.uint8); dim = max(0, f - 4)
        for up in (-1, 1):
            for i in range(-2, 3):
                x0 = cx + i * 7 + (3.5 if up > 0 else 0); h = (13 - abs(i) * 1.8) * (1 if f < 6 else .7 if f == 6 else .35); root = cy + up * (gap + 11 - abs(i) * 1.3 - i * i * .5)
                for j in range(int(h)):
                    ww = 6.4 * (1 - j / h) ** .85
                    for q in np.arange(-ww / 2, ww / 2 + .01, .5): dot(a, x0 + q, root - up * j, max(1, (6 if q < ww * .1 else 4) - dim))
        if f in (3, 4, 5):
            r = random.Random(4)
            for _ in range(12): an = r.uniform(0, math.tau); q = 12 + (f - 2) * 4 * r.uniform(.6, 1.2); dot(a, cx + math.cos(an) * q, cy + math.sin(an) * q * .6, 6 if f < 5 else 3, 2 if f == 3 else 1)
        fr.append(a)
    keep('bite', fr, 24, W // 2)


def crit():
    for nm, W, u in (('crit', 72, .66), ('crit_big', 104, 1.0)): _crit(nm, W, u)
def _crit(nm, W, u):
    N = 10; c = W / 2; fr = []; X, Y = grid(W, W, c, c); D = np.hypot(X, Y); A = np.arctan2(Y, X)
    for f in range(N):
        t = f / (N - 1); a = np.zeros((W, W), np.uint8); e = ease(t * 1.6)
        if f == 0: a[D < 13 * u] = 6
        else:
            for i in range(12):                                                                          # a jagged star, every other point long
                an = i * math.tau / 12 + .13; ln = (44 if i % 2 == 0 else 27) * u; r1 = ln * e; r0 = ln * max(0, (t - .3) / .7) ** .8; w = u * (15 if i % 2 == 0 else 9) * (1 - t) ** .9
                for q in np.arange(r0, r1, .5):
                    hw = w * (1 - (q - r0) / max(.1, r1 - r0)) / 2
                    for j in np.arange(-hw, hw + .1, .5): dot(a, c + math.cos(an) * q - math.sin(an) * j, c + math.sin(an) * q + math.cos(an) * j, 6 if abs(j) < hw * .5 else 4 if t < .6 else 3)
            a[(np.abs(D - 34 * u * e) < 1.2) & (a == 0) & (t < .45) & (np.sin(A * 6 + .6) > 0)] = 2
            if t < .3: a[D < 11 * u * (1 - t * 3)] = 6
        fr.append(a)
    keep(nm, fr, 28, W // 2)


def small_hits():
    """1.13.1: what a blow leaves on whoever it lands on: small enough that you still see them, and what they are about to do."""
    _hit('nick', 34, .40); _crit('star_s', 48, .40)
def soul():
    """What leaves a beaten foe: a wisp that curls up and comes apart in motes."""
    W, H = 56, 84; N = 16; cx, base = W / 2, 72; fr = []; r = random.Random(5); mo = [(r.uniform(-12, 12), r.random()) for _ in range(12)]
    for f in range(N):
        t = f / (N - 1); a = np.zeros((H, W), np.uint8); y0 = base - 8 - 44 * ease(t * .95); R = 8.5 * (1 - max(0, t - .45) / .55) * min(1, .45 + t * 4)
        for q in range(46):                                                                              # its tail
            k = q / 46; x = cx + math.sin(k * 5.5 - t * 9) * 6 * k * (1 + t); y = y0 + k * 34 * min(1, t * 3); w = R * (1 - k) ** 1.2
            if y > base + 3 or w < .6: continue
            for j in np.arange(-w, w + .1): u = abs(j) / max(w, .1); dot(a, x + j, y, max(1, (6 if u < .4 else 4 if u < .75 else 2) - int(k * 2.5) - (1 if t > .7 else 0)))
        if R > 2: ball(a, cx + math.sin(-t * 9) * .5, y0, R, 3.4, 6.2)
        for (x, p) in mo:
            k = (t - p * .4) / .6
            if 0 < k < 1: dot(a, cx + x * (.4 + k), base - 8 - k * 58, 5 if k < .5 else 3, 2 if k < .4 else 1)
        if f == 0: X, Y = grid(W, H, cx, base - 8); a[np.hypot(X, Y) < 11] = 6
        fr.append(a)
    keep('soul', fr, 20, base)


def pillar():
    W, H = 92, 148; N = 24; cx, base = W / 2, 128; fr = []; r = random.Random(3); st = [(r.uniform(-1, 1), r.random(), r.uniform(.6, 1.3)) for _ in range(34)]; X, Y = grid(W, H, cx, base); d = np.hypot(X, Y / .42)
    for f in range(N):
        t = f / (N - 1); a = np.zeros((H, W), np.uint8); w = (24 * ease(t * 6) if t < .4 else 24 * (1 - ((t - .4) / .5)) if t < .9 else 0) ; top = 126 * ease(t * 4)
        for y in range(int(top)):
            q = y / 126; ww = w * (1 - q * .3) * (1 + .06 * math.sin(y * .22 - f * 1.3)) * (1 if q < .62 else math.sqrt(max(0, 1 - ((q - .62) / .38) ** 2)))
            if w < 1: break
            for x in range(-int(ww), int(ww) + 1):
                u = abs(x) / max(1, ww); v = 6 if u < .22 else 5 if u < .45 else 3 if u < .75 else 2
                dot(a, cx + x, base - y, v)
        for (x, p, s) in st:
            k = (t * 1.35 * s + p) % 1
            if t < .06 or t > .94: continue
            xx = cx + x * 30; y = base - k * 112; L = int(9 * s * (1 - k)) + 2
            for q in range(L): dot(a, xx, y + q, 6 if q < 2 else 4 if q < L * .6 else 2, 2 if s > 1 else 1)
        for rr, dl in ((40, 0), (30, .14)):
            e = ease((t - dl) * 1.8); a[(np.abs(d - rr * e) < 3 * (1 - t) + .5) & (t > dl) & (t < .85) & (a < 3)] = 5 if t < .5 else 3
        fr.append(a)
    keep('pillar', fr, 20, base)


def thorns():
    """A hoop of briars turning round you, near side in front. Loops."""
    W, H = 76, 48; N = 12; cx, cy = W / 2, 27; fr = []
    for f in range(N):
        a = np.zeros((H, W), np.uint8); L = []
        for i in range(300):
            an = i * math.tau / 300; tw = math.sin(an * 7 + f / N * math.tau); x = cx + math.cos(an) * (28 + tw * 1.8); y = cy + math.sin(an) * 12 + math.cos(an * 7 + f / N * math.tau) * 2.2; L.append((math.sin(an), x, y, i))
        L.sort()
        for (s, x, y, i) in L:
            near = s > -.1; dot(a, x, y + 1, 1, 2); dot(a, x, y, 4 if near else 2, 2)
            if (i + int(f * 300 / 7 / N)) % 14 == 0:
                o = 1 if (i // 14) % 2 else -1
                for q in range(5): dot(a, x + math.copysign(q * .5, x - cx), y - q * o * .9, 6 if near else 3)
        fr.append(a)
    keep('thorns', fr, 12, cy)


def splat():
    W, H = 56, 48; N = 10; cx, base = W / 2, 36; fr = []; r = random.Random(2); D = [(r.uniform(-1, 1), r.uniform(.5, 1.1), r.uniform(1.2, 2.7)) for _ in range(13)]; X, Y = grid(W, H, cx, base); d = np.hypot(X, Y / .45)
    for f in range(N):
        t = f / (N - 1); a = np.zeros((H, W), np.uint8); lob = 1 + .16 * np.sin(np.arctan2(Y, X) * 5 + 1); R = 19 * ease(t * 2) * lob
        if t < .92: m = d < R; a[m] = 3; a[m & (d > R - 2.5)] = 2; a[m & (d < R * .55) & (Y < 1) & (t < .6)] = 5
        if t > .7: a[(vnoise((H, W), 6, 3) < (t - .7) * 3.6)] = 0
        for (x, u, s) in D:
            k = t * 1.3
            if k < 1: ball(a, cx + x * 25 * k, base - (u * 62 * k - 66 * k * k) * .72, s * (1 - k * .4), 2.6, 6.4)
        if t < .25: ball(a, cx, base - 6 - t * 24, 7 * (1 - t * 2), 3, 6.4)
        fr.append(a)
    keep('splat', fr, 22, base)


def flame():
    """A standing flame, for torches, burning things and fire on the ground. Loops."""
    W, H = 32, 44; N = 12; fr = []; X, Y = grid(W, H, W / 2, 38)
    for f in range(N):
        n = np.roll(np.vstack([vnoise((H * 2, W), 8, 5)] * 1), -int(f * H * 2 / N), 0)[:H]; q = np.clip(-Y / 34, 0, 1); sway = np.sin(q * 4 - f / N * math.tau) * 3 * q
        v = 1.15 - np.abs(X - sway) / (10.5 * (1 - q) ** .7 + .6) - q * .55 + (n - .5) * 1.1 * (.3 + q); v[Y > 1] = 0; fr.append(clean(steps(np.where(v > .24, np.clip(v, 0, 1), 0))))
    keep('flame', fr, 14, 38)


def bits(name, W, H, N, n, seed, shape, up, spread, grav, fps, bounce=0.35, float_=0.0):
    """Things thrown up from a point, turning over as they go, that land, bounce once and are gone."""
    r = random.Random(seed); B = [(r.uniform(-1, 1), r.uniform(.45, 1), r.random() * 9, r.uniform(-1, 1), r.uniform(0, .10), r.uniform(-3, 3)) for _ in range(n)]; fr = []; cx, base = W / 2, H - 8
    for f in range(N):
        a = np.zeros((H, W), np.uint8)
        for i, (vx, vy, ph, sp, dl, by) in enumerate(B):
            t = f / fps - dl
            if t < 0: continue
            y0 = 10; T1 = (vy * up + math.sqrt((vy * up) ** 2 + 2 * grav * y0)) / grav; x = cx + vx * spread * min(t, T1 * 1.35); h = y0 + vy * up * t - grav * t * t / 2
            if float_ and t > T1 * .4: h = max(0, h0(vy, up, grav, y0, T1 * .4) - (t - T1 * .4) * float_); x += math.sin(t * 7 + ph) * 5
            elif t > T1: q = t - T1; v2 = grav * T1 * bounce * .6; h = max(0, v2 * q - grav * q * q / 2)
            left = (N - 1 - f) / (N * .22)
            if left < 1 and (i * 7 % 10) / 10 > left: continue
            shape(a, x, base + by - h, int(ph + (f if h > 0 else 0) * (1 + abs(sp))) % 4, i)
        fr.append(a)
    keep(name, fr, fps, int(base))
def h0(vy, up, grav, y0, t): return y0 + vy * up * t - grav * t * t / 2
def px_(a, x, y, rows):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != '.': dot(a, x + i - len(row) / 2, y + j - len(rows) / 2, int(c))
def chips():
    S = (['65..', '4543', '..32'], ['.65', '554', '43.', '3..'], ['.555.', '34443'], ['6..', '55.', '453', '.32']); bits('chips', 76, 56, 15, 11, 3, lambda a, x, y, k, i: px_(a, x, y, S[k] if i % 3 else S[k][:2]), 118, 78, 420, 22)
def rubble():
    S = (['.66.', '6554', '5443', '.32.'], ['.65.', '5543', '4332'], ['66', '53', '32'], ['.65', '554', '432']); bits('rubble', 76, 56, 15, 12, 5, lambda a, x, y, k, i: px_(a, x, y, S[(k // 2 + i) % 4] if i % 2 else ['65', '43']), 112, 72, 470, 22, .45)
def leaves():
    S = (['.56.', '4554', '.43.'], ['..6', '.55', '44.', '3..'], ['565'], ['6..', '55.', '.44', '..3']); bits('leaves', 88, 84, 26, 15, 8, lambda a, x, y, k, i: px_(a, x, y, S[(k // 2 + i) % 4]), 120, 62, 300, 18, 0, 34)
def coins():
    S = (['.556.', '56665', '56545', '45554', '.444.'], ['.56.', '5655', '4554', '.44.'], ['6', '5', '5', '4'], ['.56.', '5655', '4554', '.44.']); bits('coins', 64, 84, 20, 9, 12, lambda a, x, y, k, i: px_(a, x, y, S[k]), 205, 34, 620, 24, .4)


def vortex():
    """Three arms of dark light winding in on a hole, faster and tighter, until it shuts."""
    W = 72; N = 18; c = W / 2; fr = []; X, Y = grid(W, W, c, c); D = np.hypot(X, Y / .86); A = np.arctan2(Y / .86, X)
    for f in range(N):
        t = f / (N - 1); R = 33 * ease(t * 5) * (1 - max(0, (t - .55) / .45) ** 1.6); a = np.zeros((W, W), np.uint8)
        if R < 1.5: a[D < 2] = 6; fr.append(a); continue
        q = D / R; arm = (A * 3 / math.tau + np.log(np.maximum(q, .03)) * 1.25 + t * 6.5) % 1; w = .5 - .28 * q; m = (q < 1) & (arm < w); v = 1 - np.abs(arm - w / 2) / (w / 2 + .01); a[m] = np.clip(np.round(2 + v[m] * 3.4 + (1 - q[m]) * 1.2), 1, 6); a[(q < .30)] = 1; a[(q < .36) & (q >= .30)] = 6
        r = random.Random(3)
        for i in range(14): k = (r.random() + t * 1.7) % 1; an = r.uniform(0, math.tau) + k * 3; dot(a, c + math.cos(an) * R * (1.15 - k), c + math.sin(an) * R * (1.15 - k) * .86, 5 if k > .4 else 3, 2 if k < .5 else 1)
        fr.append(a)
    keep('vortex', fr, 20, int(c))


def bolt():
    """Lightning out of the sky, two shapes of it: white-hot, forked, then its ghost breaking up."""
    W, H = 60, 178; cx, base = W / 2, 166; N = 8
    for v in range(2):
        fr = []; r = random.Random(40 + v); pts = [(cx, base)]; y = base
        while y > 0: y -= r.uniform(9, 17); pts.append((cx + r.uniform(-11, 11) * min(1, (base - y) / 40), max(0, y)))
        forks = []
        for i in (3, 5, 7):
            if i < len(pts): x, y = pts[i]; d = r.choice((-1, 1)); f = [(x, y)]; [f.append((f[-1][0] + d * r.uniform(3, 8), f[-1][1] + r.uniform(5, 10))) for _ in range(3)]; forks.append(f)
        for f in range(N):
            a = np.zeros((H, W), np.uint8); w = [3, 9, 6, 7, 3, 2, 1, 1][f]; dash = max(0, (f - 3) / 4)
            def run(P, ww):
                for (x0, y0), (x1, y1) in zip(P, P[1:]):
                    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
                    for i in range(n):
                        k = i / n; x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k
                        if dash and (math.sin(y * .35 + v) * .5 + .5) < dash: continue
                        for q in range(int(math.ceil(ww))): u = abs(q - (ww - 1) / 2) / max(1, ww / 2); dot(a, x - ww / 2 + q, y, 6 if u < .4 else 4 if u < .8 else 2)
            if f == 0: run(pts[len(pts) // 2:], 2)
            else:
                run(pts, w); [run(q, max(1, w * .45)) for q in forks if f < 5]
                e = ease(f / 5); X, Y = grid(W, H, cx, base); d = np.hypot(X, Y / .45); a[(np.abs(d - 26 * e) < 2.4 * (1 - f / 8) + .4) & (a == 0)] = 4 if f < 4 else 2; rr = random.Random(f // 2)
                for _ in range(10 if f < 6 else 4): an = rr.uniform(-math.pi, 0); q = rr.uniform(6, 22) * e; dot(a, cx + math.cos(an) * q, base + math.sin(an) * q, 6 if f < 4 else 3, 2 if f < 3 else 1)
                if f < 3: a[(np.hypot(X, Y / .6) < 9 - f * 2)] = 6
            fr.append(a)
        keep('bolt_%d' % v, fr, 24, base)


def coin():
    """The gleam on something worth having."""
    W = 40; N = 10; c = W // 2; fr = []
    for f in range(N):
        a = np.zeros((W, W), np.uint8); L = [3, 8, 14, 18, 15, 11, 8, 5, 3, 1][f]
        for q in range(L + 1):
            v = 6 if q < L * .5 else 4 if q < L * .8 else 2; hw = 1 if q < L * .3 else 0
            for j in range(-hw, hw + 1):
                for (x, y) in ((q, j), (-q, j), (j, q), (j, -q)): dot(a, c + x, c + y, v)
        for q in range(int(L * .42)):
            for (x, y) in ((q, q), (-q, q), (q, -q), (-q, -q)): dot(a, c + x, c + y, 4)
        fr.append(a)
    keep('gleam', fr, 18, c)


def main():
    for fn in (boom, wave, spikes, frost, burst, heal, dome, blink, smoke, vines, dust, hit, slash, claw, stab, bite, crit, soul, pillar, thorns, splat, flame, vortex, chips, rubble, leaves, coins, bolt, coin, small_hits): fn()
    W = 2048; x = y = rh = 0; at = {}; pages = []
    for k, (fr, fps, foot, *turn) in OUT.items():                                                      # frames of one effect run on, wrapping to further rows
        h, w = fr[0].shape; per = W // w; rows = math.ceil(len(fr) / per); at[k] = [y, w, h, turn[0] if turn else len(fr), fps, foot, per, len(fr) // turn[0] if turn else 1]; pages.append((k, y)); y += rows * h
    im = np.zeros((y, W), np.uint8)
    for k, (fr, *_) in OUT.items():
        y0, w, h, _, _, _, per, _ = at[k]
        for i, a in enumerate(fr): im[y0 + (i // per) * h:y0 + (i // per) * h + h, (i % per) * w:(i % per) * w + w] = a
    out = np.zeros((y, W, 4), np.uint8); out[..., 0] = out[..., 1] = out[..., 2] = im * 40; out[..., 3] = (im > 0) * 255; Image.fromarray(out).save(ROOT + 'assets/fx/fx2.png'); json.dump(at, open(ROOT + 'data/fx2.json', 'w'), separators=(',', ':'))
    pal = json.load(open(ROOT + 'data/palette.json'))['ramps']; use = {'boom': 'fire', 'boom_smoke': 'slate', 'wave': 'stone_warm', 'spikes': 'ice', 'frost': 'ice', 'burst': 'magic_gold', 'burst_big': 'magic_gold', 'heal': 'magic_green', 'dome': 'magic_blue', 'blink': 'magic_violet', 'smoke': 'slate', 'vines': 'leaf', 'soul': 'magic_teal', 'pillar': 'magic_gold', 'thorns': 'leaf', 'splat': 'magic_green', 'flame': 'fire', 'dust': 'sand', 'dust_big': 'sand', 'gleam': 'magic_gold', 'chips': 'wood_light', 'rubble': 'stone', 'leaves': 'leaf', 'coins': 'gold'}
    ims = []
    for k, (fr, fps, foot, *turn) in OUT.items():
        if turn: fr = fr[turn[0] * 2:turn[0] * 3]
        kk = k.split('_')[0] if k not in use else k; kk = {'wave': 'wave', 'spike': 'spikes', 'frost': 'frost', 'vine': 'vines', 'boom': 'boom_smoke' if 'smoke' in k else 'boom'}.get(kk, kk); rp = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in pal[use.get(kk, 'magic_gold')]]; h, w = fr[0].shape; pick = [round(i * (len(fr) - 1) / 9) for i in range(10)]; s = np.full((h, w * 10, 3), (112, 92, 74), np.uint8)
        for j, i in enumerate(pick):
            for v in range(1, 7): s[:, j * w:(j + 1) * w][fr[i] == v] = rp[min(len(rp) - 1, round((v - 1) / 5 * (len(rp) - 1)))]
        ims.append(Image.fromarray(s))
    ww = 1880; n3 = len(ims) // 3 + 1
    for part, L in enumerate((ims[:n3], ims[n3:2 * n3], ims[2 * n3:])):
        m = Image.new('RGB', (ww, sum(i.height for i in L)), (60, 50, 44)); q = 0
        for i in L: m.paste(i.crop((0, 0, min(ww, i.width), i.height)), (0, q)); q += i.height
        m.save('/tmp/scn/fx%d.png' % part)
    print(out.shape)


if __name__ == '__main__': main()
