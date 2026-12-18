# 0.92.0: small helpers that lay down round shapes as tone maps, so circles come out even (no one-pixel bumps) and are lit from the
# top left the same way everywhere. Each returns a list of row strings; maps are then edited by hand with put().
import math


def blank(w, h=None):
    return [['.'] * w for _ in range(h or w)]


def rows(g):
    return [''.join(r) for r in g]


def grid(rws):
    return [list(r) for r in rws]


def put(g, pts, ch):
    """Set pixels: pts is [(x, y), ...] or a string of 'x,y x,y'."""
    if isinstance(pts, str): pts = [tuple(int(v) for v in p.split(',')) for p in pts.split()]
    for x, y in pts:
        if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = ch
    return g


def ball(g, cx, cy, r, tones, light=(-0.62, -0.62), rim=None, ry=None):
    """A lit ball (or disc): tones are characters dark -> light. The pixel's tone comes from how much its surface faces the light,
    cut into len(tones) bands; rim: a character for the darkest band on the shadow side (bounce light), optional."""
    ry = ry or r; n = len(tones); lx, ly = light; lz = math.sqrt(max(0.0, 1 - lx * lx - ly * ly))
    for y in range(len(g)):
        for x in range(len(g[0])):
            dx = (x + 0.5 - cx) / r; dy = (y + 0.5 - cy) / ry; d = dx * dx + dy * dy
            if d > 1.0: continue
            nz = math.sqrt(1 - d); lit = dx * lx + dy * ly + nz * lz
            k = int((lit + 0.15) / 1.15 * n); k = max(0, min(n - 1, k))
            g[y][x] = tones[k]
            if rim and d > 0.62 and dx + dy > 0.7: g[y][x] = rim
    return g


def disc(g, cx, cy, r, ch, ry=None):
    ry = ry or r
    for y in range(len(g)):
        for x in range(len(g[0])):
            dx = (x + 0.5 - cx) / r; dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0: g[y][x] = ch
    return g


def ring(g, cx, cy, r0, r1, ch_lit, ch_dark, split=0.0):
    """The pixels between radius r0 and r1: lit on the top left half, dark on the bottom right."""
    for y in range(len(g)):
        for x in range(len(g[0])):
            dx = x + 0.5 - cx; dy = y + 0.5 - cy; d = math.hypot(dx, dy)
            if r0 < d <= r1: g[y][x] = ch_lit if (dx + dy) < split else ch_dark
    return g


def rect(g, x0, y0, x1, y1, ch):
    for y in range(y0, y1):
        for x in range(x0, x1):
            if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = ch
    return g


def line(g, x0, y0, x1, y1, ch):
    """A pixel-perfect 1 px line."""
    pts = []; dx = abs(x1 - x0); dy = -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; err = dx + dy; x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x += sx
        if e2 <= dx: err += dx; y += sy
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        if (a[0] == b[0] or a[1] == b[1]) and (b[0] == c[0] or b[1] == c[1]) and a[0] != c[0] and a[1] != c[1]: continue
        out.append(b)
    if len(pts) > 1: out.append(pts[-1])
    return put(g, out, ch)


def flip_h(rws):
    return [r[::-1] for r in rws]
