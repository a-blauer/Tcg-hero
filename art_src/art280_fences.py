"""1.18.0: every fence in the game. A fence used to be one picture for a run across the screen and another, a line of beads, for a run up it. Each zone now
builds its yard fences and its camp walls its own way, from solid models (art280_kit.py), and each has a piece for every way it can run: across, up and
down, slantwise, round corners, where it ends, and where it leaves a gate. A run is modeled whole and then cut into tiles, so nothing repeats at every
tile and no joint shows. Which piece stands where is worked out from what is next to it by src/fences.gd (Fences).

  f:<zone>   the yard fences (fence_<zone>, fencev_<zone>), f:town the fences of Inkhaven's farms      w:<zone>   the camp walls (wall_, wallv_)
  g:<zone>   the gate of a camp (gate_<zone>)      p:<zone> a pen (pen_<zone>, corral)      s:<zone> sharpened stakes (spikes)      h: field hedges (hedge0..3)

Writes assets/world/fences.png and data/fences.json (this script's own; nothing else is touched).
    python3 art280_fences.py                  paints and installs them all
    python3 art280_fences.py look [names]     draws samples as the game lays them to /tmp/yards/art/fences.png"""
import sys
from art280_kit import *

N_, NE, E_, SE, S_, SW, W_, NW = 1, 2, 4, 8, 16, 32, 64, 128
DIR = {N_: (0, -1), NE: (1, -1), E_: (1, 0), SE: (1, 1), S_: (0, 1), SW: (-1, 1), W_: (-1, 0), NW: (-1, -1)}
OPP = {N_: S_, S_: N_, E_: W_, W_: E_, NE: SW, SW: NE, SE: NW, NW: SE}
BONE = ('fur_cream', 3)


class Run:
    """One half of a stretch of fence: from a post (or the middle of a span) at (x, y) to the edge of its tile. d: its way; n: across it, to the right on the
    screen for a run up and down, toward the viewer for a run across; L: how long; post: whether a post stands at its near end."""
    def __init__(s, x, y, bit, post, seed, way=None):
        dx, dy = way or DIR[bit]; s.x, s.y, s.bit, s.post, s.seed = x, y, bit, post, seed; q = math.hypot(dx, dy); s.L = 8.0 * q; s.d = (dx / q, dy / q)
        s.ns = dx == 0; s.ew = dy == 0; s.diag = not (s.ns or s.ew)
        n = (-s.d[1], s.d[0])                                                # across: turned so it points right, or toward the viewer
        if s.ew: n = (0.0, 1.0)
        elif n[0] < 0: n = (-n[0], -n[1])
        s.n = n
    def at(s, t, o=0.0, z=0.0): return (s.x + s.d[0] * t + s.n[0] * o, s.y + s.d[1] * t + s.n[1] * o, z)
    def u(s, t):
        """How far along the span between two posts a point is, 0 to 1 (posts stand two tiles apart)."""
        return t / (s.L * 4) if s.post else .5 - t / (s.L * 4)
    def sag(s, t, h): q = s.u(t); return h * 4 * q * (1 - q)
    def curve(s, r, col, z, sag=0.0, o=0.0, bow=0.0, n=4, v=None, shaded=None):
        v.line3([s.at(s.L * i / n, o + s.sag(s.L * i / n, bow), z - s.sag(s.L * i / n, sag)) for i in range(n + 1)], r, col, shaded=shaded)
    def beam(s, v, o0, o1, z0, z1, col, t0=0.0, t1=None):
        """A straight board along the run, from o0 to o1 across it."""
        t1 = s.L if t1 is None else t1
        if s.diag: a, b, c, d = s.at(t0, o0), s.at(t1, o0), s.at(t1, o1), s.at(t0, o1); v.slab([a[:2], b[:2], c[:2], d[:2]], 'z', z0, z1, col); return
        a, b = s.at(t0, o0), s.at(t1, o1); v.box(min(a[0], b[0]), min(a[1], b[1]), z0, max(a[0], b[0]), max(a[1], b[1]), z1, col)


def toadstool(v, x, y, h, r, c, seed, low=.55, gill=('fur_cream', 2)):
    """A cap on a stalk h high: wide and low, pale underneath, a few spots on the side you see."""
    v.ell(x, y, h - .8, r * .8, r * .42, 1.2, gill); v.ell(x, y, h, r, r * .56, r * low, c, z0=h - .4)
    for k, (a, d) in enumerate(((.9, .66), (2.5, .60), (1.6, .10), (-.1, .52), (3.6, .55))):
        a += (seed % 4) * .22; px, py = x + math.cos(a) * d * r, y + math.sin(a) * d * r * .56; pz = h + r * low * math.sqrt(max(0, 1 - d * d)); q = (1.15 if k % 2 else .9) * (r / 6) ** .7; v.ell(px, py, pz, q, .8, .8, ('cloth_white', 4), flat=True)


# ==================================================================== the yard fences, zone by zone: (one half stretch, the post)
FENCE = {}
def fence(z, h=30):
    def deco(cls): FENCE[z] = (cls, h); return cls
    return deco


@fence('meadow')
class Willow:
    """Woven willow: withies in and out between stakes, a few of them still in leaf."""
    def run(v, r):
        cols = [('bark', 3), ('wood', 3), ('bark', 3), ('wood', 3), ('bark', 3), ('wood', 3)]; A = 1.4 if r.ew else 2.3; n = 8
        if r.ns:                                                           # going away from you: the last two withies along its top, and the stakes standing up out of them
            r.beam(v, -1.7, 1.7, 0, 12, dk(('bark', 3)))
            for ph, c in ((math.pi, ('wood', 3)), (0, ('wood', 4))):
                for i in range(n): a, b = r.L * i / n, r.L * (i + 1) / n; w = lambda t: 1.35 * math.cos(math.pi * (t / r.L) + ph); v.rod(r.at(a, w(a), 12.6), r.at(b, w(b), 12.6), 1.15, c, shaded=False)
            x, y, _ = r.at(r.L, 0); h = 18.4 + rnd(r.seed, r.bit); v.cyl(x, y, 1.35, 0, h, ('bark_pale', 2)); v.cyl(x, y, 1.35, h - 1, h, ('bark_pale', 4)); return
        for k in range(6):
            z = 1.4 + k * 2.1; ph = math.pi * (k % 2)
            for i in range(n):
                a, b = r.L * i / n, r.L * (i + 1) / n; w = lambda t: A * math.cos(math.pi * (t / r.L) + ph); q = w((a + b) / 2); c = cols[k]
                if r.ew: c = lt(c, 2) if q > .5 else (c if q > -.5 else dk(c))
                else: c = lt(c, 1 + (k == 5)) if k >= 4 else dk(c)
                v.rod(r.at(a, w(a), z), r.at(b, w(b), z), 1.1, c, shaded=False)
        x, y, _ = r.at(r.L, 0); v.cyl(x, y, 1.1, 0, 14.6 + rnd(r.seed, r.bit), ('bark_pale', 3))
    def post(v, x, y, arms, seed, gate=0):
        h = 24 if gate else 17; q = 2.4 if gate else 2.0; v.cyl(x, y, q, 0, h, ('bark', 2)); v.cyl(x, y, q, h - 1, h, ('wood_light', 3))
        if gate: v.cyl(x, y, 3.1, h - 7, h - 5, ('straw', 3)); v.cyl(x, y, 3.1, h - 12, h - 11, ('straw', 2))
    def dress(v, x, y, arms, seed):
        ew = arms & (E_ | W_)
        if seed % 5 == 1:
            for k in range(3): v.ell(x - 4 + k * 4 if ew else x + (k % 2) * 3 - 1, y + (1.5 if ew else (k - 1) * 4), 14.5 + (k % 2) * 1.6, 1.6, 1.3, 1.5, ('leaf', 3 + k % 2))
        if seed % 5 == 2:
            for k, c in enumerate((('petal_white', 3), ('petal_violet', 3), ('petal_white', 3))): q = -5 + k * 5; v.ell(x + (q if ew else 3), y + (2.8 if ew else q), 11 - (k % 2) * 4, 1.5, 1.2, 1.5, c); v.ell(x + (q + 2 if ew else 3), y + (2.6 if ew else q + 2), 9 - (k % 2) * 4, 1.5, 1.2, 1.3, ('leaf', 3))


@fence('town')
class Farm:
    """Inkhaven's farms: two peeled rails let into square oak posts."""
    def run(v, r):
        c = ('wood_light', 2); o = (0, 0) if r.ew else (-2.9, 2.9)
        for k, z in enumerate((12, 6)):
            v.line3([r.at(0, o[k], z), r.at(r.L, o[k], z)], 1.2, c, shaded=False); v.line3([r.at(0, o[k], z + 1), r.at(r.L, o[k], z + 1)], .72, lt(c), shaded=False)
        if not r.post and r.seed % 3 == 0: v.rod(r.at(0, o[0], 12.4), r.at(1.6, o[0], 12.4), 1.5, dk(c), shaded=False)
    def post(v, x, y, arms, seed, gate=0):
        h = 20 if gate else 15; q = 2.6 if gate else 2.1; v.box(x - q, y - q, 0, x + q, y + q, h, ('wood', 3)); v.box(x - q + 1, y - q + 1, h, x + q - 1, y + q - 1, h + 1, ('wood', 4))
        if gate: v.box(x - q - .6, y - q - .6, h, x + q + .6, y + q + .6, h + 1, ('wood', 4)); v.box(x - 1, y - 1, h + 1, x + 1, y + 1, h + 2.4, ('wood', 4))
    def dress(v, x, y, arms, seed):
        if seed % 5 == 2: [v.ell(x + q, y + 3, z, 1.5, 1.2, 1.6, c) for q, z, c in ((-2, 3, ('leaf', 3)), (1, 5, ('leaf', 4)), (3, 2, ('leaf', 3)), (0, 7.4, ('petal_red', 3)))]


@fence('forest')
class Buck:
    """Thornwood: split logs laid in the crotch of crossed poles, brambles under them."""
    def run(v, r):
        b = ('bark', 3); s = ('wood_light', 2)
        v.line3([r.at(0, 0, 11.6), r.at(r.L, 0, 11.6 + .6 * math.sin(r.seed))], 1.9, b); v.line3([r.at(0, -.5, 13.2), r.at(r.L, -.5, 13.2 + .6 * math.sin(r.seed))], .8, s, shaded=False)
        o = 2.0 if r.ew else 3.4; v.line3([r.at(0, o, 5.6), r.at(r.L, o, 5.6)], 1.4, dk(b)); v.line3([r.at(0, o, 6.8), r.at(r.L, o, 6.8)], .72, ('wood_light', 1), shaded=False)
        if not r.ew: v.line3([r.at(0, -3.4, 5.6), r.at(r.L, -3.4, 5.6)], 1.4, dk(b))
        for k in range(3): t = r.L * (.2 + .3 * k); a = rnd(r.seed, r.bit, k); v.ell(*r.at(t, (1.8 if r.ew else 0) + a * 2 - 1, 1.6)[:3], 2.2 + a, 1.8, 1.8 + a, ('leaf_dark', 2 + (k + r.seed) % 2))
    def post(v, x, y, arms, seed, gate=0):
        c = ('bark_dark', 3); h = 22 if gate else 17
        if arms & (E_ | W_) and not arms & (N_ | S_):                       # seen edge on: one pole leans away, one toward you
            v.rod((x - 1.6, y + 5, 0), (x - .4, y - 3, h), 1.5, c); v.rod((x + 1.6, y - 5, 0), (x + .4, y + 3, h + 1), 1.5, lt(c))
        else: v.rod((x - 6, y, 0), (x + 3.6, y, h), 1.5, c); v.rod((x + 6, y + .5, 0), (x - 3.6, y + .5, h), 1.5, lt(c))
        v.ell(x, y + .5, 11.5, 2.2, 2.0, 1.4, ('leather', 3))
        if gate: v.skull(x, y + 1, h - 1, 2.6, horns=('fur_cream', 2))
    def dress(v, x, y, arms, seed):
        if seed % 3 == 1: v.ell(x + 2, y + 1, 13.4, 3.4, 1.8, 1.2, ('leaf_dark', 3)); v.ell(x - 1, y + 1, 13.8, 1.6, 1.4, 1.1, ('leaf', 3))


@fence('autumn')
class Boards:
    """Emberleaf Vale: farm boards under a flat cap, some of them scorched, corn hung on the posts."""
    def run(v, r):
        c = ('wood', 3) if r.seed % 4 else ('wood_dark', 2)
        if r.ew:
            r.beam(v, 1, 2, 8, 12, c); r.beam(v, 1, 2, 2, 6, ('wood', 2)); r.beam(v, 1, 2, 11, 12, lt(c)); r.beam(v, 1, 2, 5, 6, ('wood', 3)); r.beam(v, -1, 2.6, 13, 14.6, ('wood', 4))
        else: r.beam(v, 1.2, 2.4, 2, 6, ('wood', 2)); r.beam(v, 1.2, 2.4, 8, 12, c); r.beam(v, -2, 2, 13, 14.6, ('wood', 4)); r.beam(v, 1.2, 2, 13, 14.6, ('wood', 3))
    def post(v, x, y, arms, seed, gate=0):
        h = 22 if gate else 16; v.box(x - 2.4, y - 2.4, 0, x + 2.4, y + 2.4, h, ('wood_dark', 3)); v.box(x - 2.4, y - 2.4, h - 1, x + 2.4, y + 2.4, h, ('wood_dark', 4))
        if gate: v.ell(x, y, h + 2.6, 3.4, 3.0, 2.8, ('leaf_autumn', 3)); v.box(x - .5, y - .5, h + 5, x + .5, y + .5, h + 7, ('leaf_dark', 3)); [v.box(x + k, y + 2.4, h + 2.4, x + k + 1, y + 3.4, h + 3.6, ('fire', 4), glow=True) for k in (-2, 1)]
    def dress(v, x, y, arms, seed):
        if seed % 4 == 1: [v.ell(x + k, y + 3, 9 - abs(k), 1.1, 1.1, 2.4, ('leaf_gold', 2 + (k == 0))) for k in (-2, 0, 2)]; v.ell(x, y + 2.8, 12, 1.8, 1.2, 1.2, ('straw', 4))
        if seed % 4 == 3: [v.ell(x + q[0], y + (3 if arms & (E_ | W_) else q[0]), q[1], 1.7, 1.4, 1.5, ('leaf_red', 2 + i % 2)) for i, q in enumerate(((-3, 13), (0, 11), (3, 14), (5, 10)))]


@fence('coast')
class Rope:
    """The Tidelands: driftwood driven into the sand, two slack ropes through it, cork floats on them."""
    def run(v, r):
        b1, b2 = (0, 0) if r.ew else (4.6, 5.6)
        r.curve(1.0, ('straw', 2), 7.4, 3.8, 0, b2, v=v, shaded=False); r.curve(1.0, ('straw', 3), 13, 3.8, 0, b1, v=v, shaded=False)
        if not r.post and r.bit in (E_, S_, SE, SW): k = r.seed % 3; v.ell(*r.at(0, b1 + 1.2, 13 - 4.6), 2.3, 2.2, 2.3, (('cloth_red', 3), ('cloth_white', 3), ('cloth_red', 3))[k]); v.box(*[q - .8 for q in r.at(0, b1 + 1.2, 13 - 2.4)], *[q + .8 for q in r.at(0, b1 + 1.2, 13 - 2.2)], ('straw', 4))
        if r.post and r.seed % 4 == 2 and r.bit in (E_, S_): v.ell(*r.at(r.L * .8, b2 * .7 + 1, 7.4 - 3.4), 2.0, 2.0, 2.0, ('water_teal', 5))
    def post(v, x, y, arms, seed, gate=0):
        c = ('bark_pale', 3); h = 23 if gate else 16 + seed % 3; k = (seed % 5 - 2) * .4; s = 1 if seed % 2 else -1
        v.rod((x - k, y, 0), (x + k, y, h), 2.0, c, r2=1.5); v.rod((x + k * .4, y, h * .62), (x + k + s * 3, y, h - 1.5), 1.0, c, shaded=False); v.cyl(x + k * .6, y, 2.6, 12, 13.6, ('straw', 2)); v.cyl(x + k * .3, y, 2.6, 6.6, 8, ('straw', 2))
        if gate: v.rod((x, y, h - 2), (x + s * 4.4, y, h - 2), .72, dk(c), shaded=False); v.box(x + s * 4.4 - 1.4, y - 1.4, h - 7, x + s * 4.4 + 1.4, y + 1.4, h - 4, ('light_warm', 2), glow=True); v.box(x + s * 4.4 - 1.4, y - 1.4, h - 4, x + s * 4.4 + 1.4, y + 1.4, h - 3, ('wood_dark', 2))
    def dress(v, x, y, arms, seed):
        if seed % 4 == 1: v.ell(x + 2.4, y + 3, 1.2, 2.0, 1.6, 1.4, ('petal_red', 3))


@fence('swamp')
class Fascine:
    """The Mire: reeds bound in long bundles, laid one on another between crossed stakes."""
    def run(v, r):
        for k, z in enumerate((3.4, 8.8)):
            c = ('reed', 2 + k); rr = 2.9 if r.ew else 3.4
            v.line3([r.at(0, 0, z), r.at(r.L, 0, z)], rr, c)
            for o, h in ((-1.9, .82), (.1, 1.0), (2.0, .8)) if not r.ew else ((2.4, .5), (2.8, -.1), (2.4, -.6)): v.line3([r.at(0, o, z + rr * h - .2), r.at(r.L, o, z + rr * h - .2)], .72, lt(c) if h in (1.0, .5) else dk(c), shaded=False)
            t = r.L * (.72 if k else .3); v.rod(r.at(t - .7, 0, z), r.at(t + .7, 0, z), rr + .7, ('straw', 2), ends=False)
    def post(v, x, y, arms, seed, gate=0):
        c = ('bark_dark', 3); h = 22 if gate else 16
        if arms & (E_ | W_) and not arms & (N_ | S_): v.rod((x - 1.4, y + 4.6, 0), (x, y - 1, h), 1.2, c); v.rod((x + 1.4, y - 4.6, 0), (x, y + 1.6, h), 1.2, lt(c))
        else: v.rod((x - 5.4, y, 0), (x + 2, y, h), 1.2, c); v.rod((x + 5.4, y + .4, 0), (x - 2, y + .4, h), 1.2, lt(c))
        v.ell(x, y, 13, 1.7, 1.7, 1.0, ('straw', 3))
        if gate: v.ell(x + 2.6, y + 2, h - 6, 1.8, 1.8, 2.6, ('magic_green', 2), glow=True); v.box(x + 2, y + 1.4, h - 4, x + 3.2, y + 2.6, h - 2, ('leather', 3))
    def dress(v, x, y, arms, seed):
        if seed % 4 == 0: [v.rod((x + k * 2, y, 9), (x + k * 3, y + 1, 16 + (k % 2) * 2), .72, ('reed', 3 + k % 2), shaded=False) for k in (-1, 0, 1)]
        if seed % 4 == 1: v.ell(x + 3, y + 1.4, 11.6, 3, 2.4, 1.2, ('leaf_dark', 3)); v.ell(x + 5, y + 3, 8.4, 1.6, 1.0, 2.6, ('leaf_dark', 3))


@fence('fungal')
class Stalks:
    """The Sporelands: pale stalks set in a row and left to grow caps, joined by two live roots that glow in places."""
    def run(v, r):
        for k, (z, o) in enumerate(((9.6, -1.8), (4.6, 2.2))):
            w = lambda t: (0.9 if r.ew else 1.3) * math.sin(t / r.L * math.pi + k * 2.4); n = 6
            v.line3([r.at(r.L * i / n, 0 if r.ew else o + w(r.L * i / n), z + (w(r.L * i / n) if r.ew else 0)) for i in range(n + 1)], 1.35, ('clay', 2) if k == 0 else ('bark_dark', 2), shaded=False)
        if r.seed % 3 == 0: x, y, _ = r.at(r.L * .5, 1.0); v.cyl(x, y, .8, 9, 12.6, ('fur_cream', 3)); v.ell(x, y, 12.6, 2.6, 2.2, 1.5, ('magic_teal', 2), glow=True, z0=12); v.ell(x - .6, y - .4, 13.4, 1.0, .9, .9, ('magic_teal', 3), glow=True)
        if r.seed % 3 == 1: x, y, _ = r.at(r.L * .5, 2.6); v.ell(x, y, 6.4, 1.9, 1.7, 1.2, ('magic_teal', 1), glow=True, z0=6)
    def post(v, x, y, arms, seed, gate=0):
        h = 18 if gate else 11 + (seed * 5) % 4; q = 1.35 if gate else (1.0, .86, 1.1)[seed % 3]
        v.cyl(x, y, 2.3 * q, 0, h, ('fur_cream', 3), taper=.25); toadstool(v, x, y, h, 6.0 * q, ('cloth_purple', 3) if seed % 4 else ('cloth_pink', 3), seed)
    def dress(v, x, y, arms, seed):
        if seed % 3 == 1: v.cyl(x + 4, y + 4, .9, 0, 3, ('fur_cream', 3)); v.ell(x + 4, y + 4, 2.6, 2.4, 2.0, 1.6, ('cloth_pink', 3), z0=2)


@fence('steppe')
class Pennants:
    """The Windsteppe: rawhide lines on light poles, and felt pennants that stream from them in the wind."""
    def run(v, r):
        r.curve(.8, ('leather', 3), 14, 1.4, v=v, shaded=False); r.curve(.8, ('leather', 2), 7, 1.4, 0, 0 if r.ew else 1.0, v=v, shaded=False)
        cols = [('cloth_red', 3), ('cloth_yellow', 3), ('cloth_blue', 3), ('cloth_white', 3)]
        for i, t in enumerate((r.L * .28, r.L * .82)):
            c = cols[(r.seed + i + r.bit) % 4]; x, y, _ = r.at(t); z = 13.4 - r.sag(t, 1.4)
            if r.ew: v.slab([(x - 2.4, z), (x + 2.4, z), (x + .8, z - 6)], 'y', y - .2, y + .9, c)
            else: v.slab([(y - 2.0, z), (y + 2.0, z), (y + 1.2, z - 1.6), (y - 1.6, z - 1.6)], 'x', x, x + 2, c); v.slab([(x + 1, y - 1.8), (x + 1, y + 1.8), (x + 6.4, y + 1.0)], 'z', z - 1.8, z - .8, c)
    def post(v, x, y, arms, seed, gate=0):
        h = 27 if gate else 17; v.cyl(x, y, 1.6, 0, h, ('wood_light', 2)); v.cyl(x, y, 2.4, 12.4, 15.6, ('cloth_red', 3)); v.cyl(x, y, 2.4, 14, 14.8, ('cloth_yellow', 3)); v.ell(x, y, h + 1, 1.8, 1.7, 1.5, ('brass', 3))
        if gate: [v.rod((x + k, y, h - 1), (x + k * 2.6, y + 1, h - 8), .8, ('fur_cream' if k else 'coal', 3), shaded=False) for k in (-1, 0, 1)]
    def dress(v, x, y, arms, seed): pass


@fence('desert')
class Adobe:
    """The Sunscorch: a low wall of mud brick under a rounded coping, its plaster gone in places, a jar on a pier now and then."""
    every = 4
    def run(v, r):
        c = ('sandstone', 3); r.beam(v, -3.4, 3.4, 0, 9.4, c); r.beam(v, -4.2, 4.2, 9.4, 11.4, ('sandstone', 4)); r.beam(v, -3, 3, 11.4, 12.4, ('sandstone', 4))
        if not r.diag:
            q = r.seed % 4
            if q in (1, 3) and r.ew:                                         # the bricks under it
                x, y, _ = r.at(r.L * .5); [v.box(x - 3.6 + (k % 2) * 2, y + 3, 1 + k * 2.6, x + 1.4 + (k % 2) * 2, y + 3.6, 3 + k * 2.6, ('clay', 3 - (k % 2)), flat=True) for k in range(3 if q == 1 else 2)]
            t = r.L * .55; r.beam(v, -4.2, 4.2, 10.6, 11.4, ('sandstone', 3), t, t + .9)
    def post(v, x, y, arms, seed, gate=0):
        h = 20 if gate else 13; q = 5.4; v.box(x - q, y - q, 0, x + q, y + q, h, ('sandstone', 3)); v.box(x - q - .6, y - q - .6, h, x + q + .6, y + q + .6, h + 1.6, ('sandstone', 4)); v.box(x - q, y + q - .6, 3, x + q, y + q, 4, ('cloth_orange', 3), flat=True) if gate else None
        if gate or seed % 3 == 0: v.cyl(x, y, 2.6, h + 1.6, h + 3, ('clay', 2)); v.ell(x, y, h + 5, 3.8, 3.4, 3.4, ('clay', 3)); v.cyl(x, y, 2.0, h + 7, h + 9, ('clay', 3)); v.cyl(x, y, 1.3, h + 8, h + 9, INK)
        else: v.ell(x, y, h + 1.4, q - 1, q - 1.4, 3.2, ('sandstone', 4), z0=h + 1.4)
    def dress(v, x, y, arms, seed): pass


@fence('barrens')
class Bones:
    """The Ashen Barrens: ribs planted in pairs, long bones lashed between them, skulls to keep people out."""
    def run(v, r):
        o = (0, 0) if r.ew else (-2.8, 2.8); c = BONE
        for k, z in enumerate((11.6, 5.6)):
            a = 2.6 if r.post else 0; v.rod(r.at(a, o[k], z), r.at(r.L, o[k], z - (.8 if k else 0)), 1.2, dk(c) if k else c, shaded=False)
            if r.post: [v.ell(*r.at(a + .6, o[k] + q * (0 if r.ew else 1), z + q * (1 if r.ew else 0)), 1.7, 1.6, 1.5, c if k else lt(c)) for q in (-1.0, 1.0)]
    def post(v, x, y, arms, seed, gate=0):
        c = BONE; h = 26 if gate else 20; ew = arms & (E_ | W_) and not arms & (N_ | S_); w = 1.15 if gate else 1.0
        for k in (-1, 1):
            p = [(2.2, 0), (5.6, h * .26), (7.0, h * .52), (6.2, h * .76), (3.4, h)]
            if ew: v.line3([(x + k * 1.8 + k * q[0] * .16, y + k * q[0] * .7, q[1]) for q in p], 1.5, c if k > 0 else dk(c), r2=.8)
            else: v.line3([(x + k * q[0] * w, y, q[1]) for q in p], 1.5, c if k < 0 else dk(c), r2=.8)
        if ew: v.box(x - 2.4, y + 1.6, 10.6, x + 2.4, y + 3, 12.6, ('leather', 3)); v.box(x - 2.4, y + 1.6, 4.6, x + 2.4, y + 3, 6.4, ('leather', 2))
        if gate: v.skull(x, y + 2, 12, 3.6, horns=('fur_cream', 2))
    def dress(v, x, y, arms, seed):
        if seed % 5 == 1: v.skull(x, y + 2.4, 11.4, 2.8)


@fence('volcanic')
class Chain:
    """Emberfall: stumps of basalt, a heavy chain slung from one to the next, embers still in the cracks."""
    def run(v, r):
        b = 0 if r.ew else 4.6; n = 4; pt = lambda t: r.at(t, r.sag(t, b), 10.5 - r.sag(t, 4.6))
        for i in range(n): v.rod(pt(r.L * i / n), pt(r.L * (i + .74) / n), 1.35 if i % 2 == 0 else .8, ('iron', 4) if i % 2 == 0 else ('iron', 2), shaded=False)
    def post(v, x, y, arms, seed, gate=0):
        H = (22, 15, 11) if gate else (15 + seed % 3, 10, 7 - seed % 2); c = ('basalt', 4); s = 1 if seed % 2 else -1
        v.hexcol(x - s * 1.2, y - 1.4, 3.8, 0, H[0], c, ('basalt', 5)); v.hexcol(x + s * 3.2, y + .6, 3.1, 0, H[1], dk(c), ('basalt', 4)); v.hexcol(x - s * 3.6, y + 2.2, 2.9, 0, H[2], c, ('basalt', 5)); v.hexcol(x + s * .4, y + 3.6, 2.4, 0, max(3, H[2] - 3), dk(c), c)
        v.box(x - 4, y + 1.6, 9.6, x + 3.6, y + 2.8, 11.6, ('iron', 3)); v.box(x - .8, y + 4.4, 0, x + .4, y + 6.4, max(3, H[2] - 3), ('lava', 4), glow=True)
        if gate: v.box(x - s * 1.2 - 2.8, y - 4, H[0], x - s * 1.2 + 2.8, y + 1, H[0] + 1.6, ('iron', 4)); v.ell(x - s * 1.2, y - 1.4, H[0] + 3.4, 2.6, 2.2, 3.4, ('fire', 3), glow=True); v.ell(x - s * 1.2, y - 1.4, H[0] + 3, 1.5, 1.4, 2.2, ('fire', 4), glow=True)
    def dress(v, x, y, arms, seed): pass


@fence('crystal')
class Brass:
    """The Crystal Reaches: dressed slate posts with brass caps, a crystal in each, and two brass pipes for rails."""
    def run(v, r):
        o = (0, 0) if r.ew else (-3.0, 3.0)
        for k, z in enumerate((11, 5)):
            v.line3([r.at(0, o[k], z), r.at(r.L, o[k], z)], .9, ('brass', 2), shaded=False); v.line3([r.at(0, o[k], z + 1), r.at(r.L, o[k], z + 1)], .72, ('brass', 4), shaded=False)
            if not r.post: v.rod(r.at(0, o[k], z + .4), r.at(1.0, o[k], z + .4), 1.7, ('slate', 4), ends=False)
    def post(v, x, y, arms, seed, gate=0):
        h = 18 if gate else 13; q = 2.8 if gate else 2.3; v.box(x - q - .8, y - q - .8, 0, x + q + .8, y + q + .8, 2, ('slate', 2)); v.box(x - q, y - q, 2, x + q, y + q, h, ('slate', 4)); v.box(x - q - .6, y - q - .6, h, x + q + .6, y + q + .6, h + 2, ('brass', 4)); v.box(x - q - .4, y - q - .4, 3, x + q + .4, y + q + .4, 4, ('brass', 3))
        c = [('crystal_blue', 3), ('crystal_pink', 3), ('crystal_violet', 3)][seed % 3]; H = h + (11 if gate else 8)
        for k in range(h + 2, H): u = (k - h - 2) / max(1, H - h - 2); v.hexcol(x, y, (2.7 if gate else 2.3) * (1 - .85 * max(0, u - .35) / .65), k, k + 1, lt(c) if u > .55 else c, glow=True)
        v.box(x + .6, y + .6, h + 2, x + 2, y + 2.6, H - 4, dk(c), glow=True)
    def dress(v, x, y, arms, seed): pass


@fence('tundra')
class Ice:
    """The Frostfangs: blocks sawn out of the lake and laid two high, snow lying along the top."""
    every = 4
    def run(v, r):
        c = ('ice', 2); r.beam(v, -3, 3, 0, 9, c)
        if not r.diag:
            for t, z0, z1 in ((r.L * .5, 0, 4.4), (r.L - .5, 4.4, 9)): r.beam(v, -3, 3.02, z0, z1, ('ice', 1), t, t + 1)
            r.beam(v, -3, 3.02, 4, 5, ('ice', 1)); r.beam(v, 2, 3.02, 8, 9, ('ice', 3)); r.beam(v, 2, 3.02, 2.6, 4, ('ice', 3), 1.2, 3.2)
        v.line3([r.at(0, 0, 7.6), r.at(r.L, 0, 7.6 + (rnd(r.seed, r.bit) - .5) * .6)], 4.1, ('snow', 6))
        if r.ew and r.seed % 3 == 0: [r.beam(v, 3, 3.8, 9 - q, 9, ('ice', 4), t, t + 1) for t, q in ((1.6, 3), (4.0, 5), (5.8, 2))]
    def post(v, x, y, arms, seed, gate=0):
        h = 19 if gate else 12; v.box(x - 4, y - 4, 0, x + 4, y + 4, h, ('ice', 3)); v.box(x - 4, y + 3, 6, x + 4, y + 4.02, 7, ('ice', 1)); v.box(x - 3, y + 3, h - 4, x - 1, y + 4.02, h - 2, ('ice', 4), flat=True); v.ell(x, y, h, 5.2, 4.8, 2.6, ('snow', 6), z0=h - .6)
        if gate: v.box(x - 1.6, y + 2, h - 9, x + 1.6, y + 4.4, h - 4, ('light_warm', 1), glow=True)
        elif seed % 3 == 0: v.rod((x, y, h), (x + 1, y, h + 7), 1.0, ('wood_dark', 3)); v.ell(x + 1, y, h + 6, 1.9, 1.7, 1.5, ('leather', 3))
    def dress(v, x, y, arms, seed): pass


# ==================================================================== the camp walls, zone by zone: head high, so what is seen of one that runs up the
# screen is its top and as much of its two sides as they lean out by
WALL = {}
def wall(z, h=46):
    def deco(cls): WALL[z] = (cls, h); return cls
    return deco
def stake(v, x, y, h, r, c, lean=(0, 0), tip=None):
    """A sharpened stake: its point pale where it was cut."""
    a, b = (x, y, 0), (x + lean[0], y + lean[1], h); v.rod(a, b, r, c, ends=True); m = lerp(a, b, 1.0); v.line3([m, (m[0] + lean[0] * .1, m[1] + lean[1] * .1, h + r * 1.7)], r, tip or ('wood_light', 3), r2=.4)
def leanto(r, v, lo, hi, z0, z1, col, steps=None):
    """A wall thicker at its foot (lo either side of the line) than at its head (hi)."""
    n = int(z1 - z0) if steps is None else steps
    for k in range(n): u = k / max(1, n - 1); w = lo + (hi - lo) * u; r.beam(v, -w, w, z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n, col)


@wall('meadow')
class Hedgestakes:
    """The hedge goblins: sharpened stakes with briars wound through them, a painted shield nailed up here and there."""
    def run(v, r):
        for i, t in enumerate((2.0, 6.2)):
            t *= r.L / 8.0; a = rnd(r.seed, r.bit, i); h = 23 + a * 5; c = ('bark', 3) if a > .35 else ('bark_pale', 3)
            if r.ew: stake(v, *r.at(t)[:2], h, 2.3, c, (a - .5, 0))
            else: k = -1 if (i + (r.bit in (N_, NE, NW))) % 2 else 1; stake(v, *r.at(t, k * 2.4)[:2], h - 2, 2.2, c, (k * 3.6, 0))
        for z, o in ((8, 2.6), (16, 2.6)): v.line3([r.at(r.L * i / 4, (o if r.ew else (3.2 + z * .12)) , z + math.sin(i * 1.4 + r.seed) * 1.2) for i in range(5)], .9, ('leaf_dark', 2), shaded=False)
        for i in range(3):
            t = r.L * (.2 + .3 * i); z = 6 + 11 * rnd(r.seed, r.bit, i, 5); v.ell(*r.at(t, 3.0 if r.ew else 4.4, z), 1.9, 1.4, 1.6, ('leaf', 2 + i % 2)); 
            if i == 1: v.ell(*r.at(t + 1.4, 3.8 if r.ew else 5.4, z - 1.4), 1.0, 1.0, 1.0, ('berry', 3))
        for i in range(2): v.ell(*r.at(r.L * (.25 + .5 * i), 2.6 if r.ew else 0, 1.4), 3.4, 2.4 if r.ew else 5.0, 2.4, ('leaf_dark', 3 - i))
    def post(v, x, y, arms, seed, gate=0):
        stake(v, x, y + .4, 29, 3.0, ('bark', 3))
        if seed % 3 == 1:
            c = [('cloth_green', 3), ('cloth_red', 3)][seed % 2]; Y = y + 3.4; v.ycyl(Y, Y + 1.6, x, 17, 5.4, ('wood', 3)); v.ycyl(Y + 1, Y + 2, x, 17, 4.4, c); v.ycyl(Y + 1.6, Y + 2.8, x, 17, 1.5, ('brass', 3))
        else: v.cyl(x, y + .4, 3.7, 15, 17, ('leather', 3)); v.cyl(x, y + .4, 3.7, 7, 9, ('leather', 3))
    def dress(v, x, y, arms, seed): pass


@wall('forest')
class Logs:
    """Thornwood: whole trunks laid one on another between uprights, moss grown over them."""
    every = 3
    def run(v, r):
        a = rnd(r.seed, r.bit)
        for k, z in enumerate((3.4, 10, 16.6, 22.8)):
            rr = 3.7 - k * .2; c = ('bark', 3) if k % 2 else ('bark_dark', 3); w = math.sin(r.seed * 1.7 + k) * .5; o = 0 if r.ew else (1.2 if k % 2 else -.6) * (k < 3)
            v.line3([r.at(0, o, z), r.at(r.L, o, z)], rr + (0 if r.ew else 1.0 * (k == 0) + .6 * (k == 1)), c)
            if r.ew: q = rnd(r.seed, k, r.bit); v.line3([r.at(r.L * q * .4, 3.1, z + 1.6 + w * .3), r.at(r.L * (.6 + q * .4), 3.1, z + 1.6)], .72, lt(c), shaded=False); v.line3([r.at(r.L * (.5 - q * .4), 3.3, z - .8), r.at(r.L * (1 - q * .4), 3.3, z - .8)], .72, dk(c), shaded=False)
            elif k == 3: [v.line3([r.at(p * r.L, q, z + 3.2), r.at(b * r.L, q, z + 3.2)], .72, d, shaded=False) for q, p, b, d in ((-1.6, 0, .8, lt(c)), (.6, .3, 1, dk(c)), (2.0, 0, .5, dk(c)))]
        if a > .62: v.ell(*r.at(r.L * .5, 0, 25), 4.6 + a * 2, 3.0, 1.7, ('leaf_dark', 3)); v.ell(*r.at(r.L * .3, 1.6, 24), 3, 2.6, 2.2, ('leaf_dark', 4))
        if a < .4: v.ell(*r.at(r.L * .4, 3.4 if r.ew else 4.6, 1.4), 5.0, 1.8, 2.6 + a * 3, ('leaf_dark', 2)); v.ell(*r.at(r.L * .7, 3.8 if r.ew else 5.0, 1), 2.6, 1.6, 1.8, ('leaf', 2))
    def post(v, x, y, arms, seed, gate=0):
        ew = arms & (E_ | W_) and not arms & (N_ | S_); c = ('bark_dark', 3)
        for k in (-1, 1):
            p = (x, y + k * 5) if ew else (x + k * 6.4, y); v.rod((p[0], p[1], 0), (p[0], p[1], 29), 2.0, c); v.cyl(p[0], p[1], 1.9, 29, 30.6, ('wood_light', 3))
        if ew: v.box(x - 2.4, y + 5, 20, x + 2.4, y + 7.4, 22, ('leather', 3)); v.box(x - 2.4, y + 5, 8, x + 2.4, y + 7.4, 10, ('leather', 3))
        else: v.rod((x - 6.4, y, 27.4), (x + 6.4, y, 27.4), 1.2, ('leather', 3), shaded=False)
    def dress(v, x, y, arms, seed): pass


@wall('autumn')
class Barricade:
    """Emberleaf Vale: barn boards, doors and wagon wheels, whatever the burnt farms had, propped up from behind."""
    def run(v, r):
        cols = [('wood', 3), ('wood_dark', 3), ('wood_light', 1), ('wood', 2), ('bark_pale', 2), ('wood', 3)]
        for i in range(2):
            a = rnd(r.seed, r.bit, i); h = 20 + a * 8; t0, t1 = r.L * i / 2 + .3, r.L * (i + 1) / 2 - .1; c = cols[int(a * 97) % 6]; r.beam(v, -1.4, 1.4, 0, h, c, t0, t1); r.beam(v, -1.4, 1.4, h - 1, h, lt(c), t0, t1)
            if a > .9: r.beam(v, -1.4, 1.5, h - 4, h, ('coal', 3), t0, t1)
        if r.ew: r.beam(v, 1.4, 2.6, 6, 8.4, ('wood_dark', 3)); r.beam(v, 1.4, 2.6, 15, 17.4, ('wood_dark', 3))
        else:
            r.beam(v, 1.4, 2.6, 15, 17.4, ('wood_dark', 3)); r.beam(v, -2.6, -1.4, 15, 17.4, ('wood_dark', 3))
            if r.bit in (S_, N_): v.rod(r.at(r.L * .5, 7.0, 0), r.at(r.L * .5, 1.4, 19), 1.2, ('wood', 3)); v.rod(r.at(r.L * .5, -7.0, 0), r.at(r.L * .5, -1.4, 19), 1.2, ('wood', 4))
    def post(v, x, y, arms, seed, gate=0):
        ew = arms & (E_ | W_) and not arms & (N_ | S_); v.box(x - 2.4, y - 2.4, 0, x + 2.4, y + 2.4, 29, ('wood_dark', 3)); v.box(x - 2.4, y - 2.4, 28, x + 2.4, y + 2.4, 29, ('wood_dark', 4))
        if seed % 3 == 1 and ew: v.wheel(x, y + 3, 8.4, 8.2)
        elif seed % 3 == 2: v.ell(x, y, 31.4, 3.6, 3.2, 3.0, ('leaf_autumn', 3)); v.box(x - .5, y - .5, 34, x + .5, y + .5, 36, ('leaf_dark', 3)); [v.box(x + k, y + 2.4, 31, x + k + 1, y + 3.6, 32.4, ('fire', 4), glow=True) for k in (-2, 1)]
    def dress(v, x, y, arms, seed): pass


@wall('coast')
class Hull:
    """The Tidelands: a wall built the way they build a ship: planks on ribs, a painted strake, a broad rail along the top, the stumps of masts for posts."""
    every = 3
    def run(v, r):
        for k in range(8): z = k * 2.8; w = 2.0 + 3.4 * (1 - (k / 7) ** 1.6); c = ('cloth_navy', 3) if k == 5 else (('bark_pale', 3) if k % 2 else ('bark_pale', 2)); r.beam(v, -w * (1 if not r.ew else .6), w, z, z + 2.8, c); r.beam(v, -w * (1 if not r.ew else .6), w, z + 1.9, z + 2.8, lt(c))
        r.beam(v, -3.4, 3.4, 22.4, 24.6, ('wood_light', 3)); r.beam(v, 2.4, 3.4, 22.4, 24.6, ('wood_light', 2))
        if r.seed % 2: v.cyl(*r.at(r.L * .5)[:2], 1.0, 24, 27.4, ('wood', 3)); v.ell(*r.at(r.L * .5, 0, 27.6), 1.5, 1.5, 1.2, ('wood', 4))
    def post(v, x, y, arms, seed, gate=0):
        v.cyl(x, y, 4.0, 0, 29, ('wood', 2)); v.cyl(x, y, 4.7, 26, 28, ('iron', 3)); v.cyl(x, y, 3.2, 29, 30.4, ('wood', 4)); [v.cyl(x, y, 4.8, z, z + 1.2, ('straw', 3 - i % 2)) for i, z in enumerate((14, 15.2, 16.4, 17.6))]
    def dress(v, x, y, arms, seed): pass


@wall('swamp')
class Roots:
    """The Mire: bog oak and cypress knees grown into one another, the gaps stopped with reeds, hung with charms."""
    def run(v, r):
        for i, t in enumerate((1.6, 5.8)):
            t *= r.L / 8; a = rnd(r.seed, r.bit, i); k = 1 if (i + (r.bit in (N_, NW, NE))) % 2 else -1; h = 20 + a * 9; c = ('bark_dark', 3) if a > .3 else ('bark', 2); o = 0 if r.ew else k * 2.0; w = (a - .5) * 4
            v.line3([(*r.at(t, o + (k * 3.4 if not r.ew else 0))[:2], 0), (r.at(t, o)[0] + w * .5, r.at(t, o)[1], h * .45), (r.at(t, o)[0] - w * .6 + (0 if r.ew else k * 1.6), r.at(t, o)[1], h)], 2.6, c, r2=1.1)
            v.line3([(r.at(t, o)[0], r.at(t, o)[1], h * .5), (r.at(t, o)[0] + w + 2.4, r.at(t, o)[1] + .6, h * .8)], 1.2, dk(c), r2=.7)
        for i in range(4): t = r.L * (.1 + .25 * i); x, y, _ = r.at(t, 1.6 if r.ew else (3.6 if i % 2 else -3.6)); v.rod((x, y, 0), (x + rnd(i, r.seed) * 2 - 1, y, 11 + 7 * rnd(r.seed, i)), .8, ('reed', 2 + i % 2), shaded=False)
        v.ell(*r.at(r.L * .5, 0, 15 + 4 * rnd(r.seed, 3)), 3.4, 2.6, 1.6, ('leaf_dark', 3)); v.line3([r.at(0, 2.4 if r.ew else 1.0, 11), r.at(r.L, 2.4 if r.ew else 1.0, 11 + math.sin(r.seed))], 1.0, ('straw', 2), shaded=False)
    def post(v, x, y, arms, seed, gate=0):
        c = ('bark_dark', 3); v.line3([(x, y, 0), (x + 1, y, 14), (x - 1, y, 30)], 3.6, c, r2=1.8); v.line3([(x, y, 20), (x + 5, y, 27)], 1.4, c, r2=.8); v.ell(x, y + 2, 3, 5, 3.4, 3.4, ('leaf_dark', 2))
        g = ('magic_green', 2) if seed % 2 else ('magic_teal', 2); v.box(x + 4.6, y + .4, 22, x + 5.2, y + 1, 26, ('straw', 3)); v.ell(x + 5, y + .8, 20, 1.7, 1.6, 2.6, g, glow=True)
        if seed % 3 == 0: v.skull(x, y + 3, 13, 2.8)
    def dress(v, x, y, arms, seed): pass


@wall('fungal')
class Caps:
    """The Sporelands: great stalks grown shoulder to shoulder, their caps lapping over one another."""
    def run(v, r):
        for i, t in enumerate((2.2, 6.4)):
            t *= r.L / 8; a = rnd(r.seed, r.bit, i); k = 1 if (i + (r.bit in (N_, NW, NE))) % 2 else -1; h = 15 + a * 9 + (3 if k > 0 else 0); o = 0 if r.ew else k * 3.2; x, y, _ = r.at(t, o)
            v.cyl(x, y + (0 if not r.ew else k * .8), 2.7, 0, h, ('fur_cream', 3 if a > .3 else 2), taper=.12); toadstool(v, x, y + (k * .8 if r.ew else 0), h, 5.4 + a * 2.0, (('cloth_purple', 3), ('cloth_purple', 2), ('petal_violet', 2), ('cloth_pink', 2))[int(a * 91) % 4], r.seed + i, low=.6)
            if a > .55: v.ell(x, y + 2.8, h * .45, 2.8, 1.8, 1.1, ('clay', 3), z0=h * .45); v.ell(x + .6, y + 2.8, h * .3, 2.0, 1.4, .9, ('clay', 4), z0=h * .3)
        v.ell(*r.at(r.L * .5, 3.2 if r.ew else 4.6, 1), 1.0, 1.0, 3.4, ('magic_teal', 2), glow=True); v.ell(*r.at(r.L * .5, 0, 1.0), 4.4, 4.0, 1.8, ('moss_fungal', 3))
    def post(v, x, y, arms, seed, gate=0):
        v.cyl(x, y, 3.6, 0, 26, ('fur_cream', 3), taper=.15); v.cyl(x, y, 4.6, 15, 17, ('fur_cream', 4), taper=-.2); toadstool(v, x, y, 26, 9.0, ('cloth_purple', 3), seed, low=.62)
    def dress(v, x, y, arms, seed): pass


@wall('steppe')
class Screens:
    """The Windsteppe: hide screens on poles, set zigzag so the wind does not lay them flat, each with its clan's sign."""
    def run(v, r):
        c = [('fur_cream', 3), ('cloth_red', 3), ('fur_cream', 2), ('cloth_yellow', 3)][(r.seed + (r.bit in (E_, S_, SE, SW))) % 4]; m = ('cloth_red', 2) if c[0] != 'cloth_red' else ('cloth_yellow', 4)
        if not r.ew: c = ('fur_cream', 3 if r.post else 2)                # going away from you: one cloth all along, or it is nothing but stripes
        z = 4.6 if not r.ew else 2.6; o0, o1 = (z, 0) if r.post else (-z, 0)
        a, b = r.at(0, o0), r.at(r.L, o1); n = (-(b[1] - a[1]), b[0] - a[0]); q = math.hypot(*n); n = (n[0] / q, n[1] / q)
        if n[1] < 0: n = (-n[0], -n[1])
        th = .9; v.slab([(a[0] - n[0] * th, a[1] - n[1] * th), (b[0] - n[0] * th, b[1] - n[1] * th), (b[0] + n[0] * th, b[1] + n[1] * th), (a[0] + n[0] * th, a[1] + n[1] * th)], 'z', 2, 23, c)
        def on(t, z0, z1, col, w=1.0): p, p2 = lerp(a, b, t), lerp(a, b, min(1, t + w / r.L)); v.slab([(p[0], p[1]), (p2[0], p2[1]), (p2[0] + n[0] * 1.7, p2[1] + n[1] * 1.7), (p[0] + n[0] * 1.7, p[1] + n[1] * 1.7)], 'z', z0, z1, col)
        on(0, 21, 23, ('leather', 3) if r.ew else ('cloth_red', 3), r.L); on(0, 2, 4, ('leather', 2), r.L)
        for i in range(4 if r.ew else 0): on(.05 + i * .24, 14 - abs(i - 1.5) * 2 + (2 if r.seed % 2 else 0), 16.6 - abs(i - 1.5) * 2 + (2 if r.seed % 2 else 0), m, 2.0)
        x, y, _ = r.at(r.L, 0); v.cyl(x, y, 1.3, 0, 25, ('wood_light', 2)); v.ell(x, y, 25.6, 1.8, 1.7, 1.4, ('wood', 3))
    def post(v, x, y, arms, seed, gate=0):
        s = 4.6 if arms & (N_ | S_) else 2.6; p = (x + s, y) if arms & (N_ | S_) and not arms & (E_ | W_) else (x, y + s)
        v.cyl(p[0], p[1], 1.6, 0, 30, ('wood', 3)); v.ell(p[0], p[1], 31, 1.9, 1.8, 1.6, ('brass', 4)); [v.rod((p[0] + k, p[1], 28), (p[0] + k * 3 + .6, p[1] + 1, 20), .9, c, shaded=False) for k, c in ((-1, ('coal', 3)), (0, ('fur_cream', 4)), (1, ('coal', 3)))] if seed % 2 else None
    def dress(v, x, y, arms, seed): pass


@wall('desert')
class Fort:
    """The Sunscorch: a thick wall of mud brick, wider at its foot, stepped along the top, with the ends of its beams showing."""
    every = 4
    def run(v, r):
        c = ('sandstone', 3); leanto(r, v, 7.0, 4.6, 0, 20, c, 10); r.beam(v, -5.2, 5.2, 20, 22, ('sandstone', 4)); r.beam(v, -4.6, 4.6, 20.6, 22.02, ('sandstone', 3))
        for o0, o1 in ((-5.2, -2.6), (2.6, 5.2)): r.beam(v, o0, o1, 22, 26, c, r.L * .12, r.L * .74); r.beam(v, o0, o1, 25, 26.02, ('sandstone', 4), r.L * .12, r.L * .74)
        if r.ew:
            x, y, _ = r.at(r.L * .5); v.ycyl(y + 4, y + 7.6, x, 16, 1.3, ('wood', 3))
            if r.seed % 3 == 1: [v.box(x - 3.6 + (k % 2) * 2, y + 5.4, 3 + k * 2.6, x + 1.4 + (k % 2) * 2, y + 7.2 - k * .3, 5 + k * 2.6, ('clay', 3 - (k % 2)), flat=True) for k in range(3)]
        elif r.seed % 2: v.xcyl(r.at(0, 4)[0], r.at(0, 9)[0], r.at(r.L * .5)[1], 15, 1.2, ('wood', 3))
    def post(v, x, y, arms, seed, gate=0):
        for k in range(6): w = 8.0 - k * .45; v.box(x - w, y - w, k * 4, x + w, y + w, k * 4 + 4, ('sandstone', 3))
        v.box(x - 6.6, y - 6.6, 24, x + 6.6, y + 6.6, 26, ('sandstone', 4)); [v.box(x + a, y + b, 26, x + a + 3.6, y + b + 3.6, 29.4, ('sandstone', 3)) for a in (-6.4, 2.8) for b in (-6.4, 2.8)]
        v.box(x - 1.6, y + 5.6, 12, x + 1.6, y + 7.2, 18, INK, flat=True); v.box(x - 5, y + 5.8, 21, x + 5, y + 6.6, 22.6, ('cloth_orange', 3), flat=True)
    def dress(v, x, y, arms, seed): pass


@wall('barrens')
class Ossuary:
    """The Ashen Barrens: skulls and long bones stacked like bricks, a row of ribs along the top."""
    every = 3
    def run(v, r):
        leanto(r, v, 5.6 if r.ew else 6.0, 4.6 if r.ew else 3.4, 0, 17, ('fur_cream', 2), 9)
        if r.ew:                                                             # the face of it: a row of skulls, the ends of thigh bones, a row of skulls
            x0 = int(min(r.at(0)[0], r.at(r.L)[0])); w = {'W': ('fur_cream', 4), 'w': ('fur_cream', 3), 'd': ('fur_cream', 1), 'K': INK}
            sk = [".Wwww..", "Wwwwww.", "wKKwKK.", "wKKwKK.", ".wwKw..", ".wdwd.."]; kn = ["Ww.Ww.Ww", "wd.wd.wd"]
            v.box(x0, r.y + 4, 0, x0 + 8, r.y + 5.6, 17, ('fur_cream', 1)); v.paint('f', x0 + (0 if (r.bit == E_) else 0), 16, sk, w); v.paint('f', x0, 9, kn, w); v.paint('f', x0, 6, sk if r.seed % 3 else kn + ["........"] + kn, w)
        else:
            for row in range(3):
                for i in range(3):
                    t = r.L * (i + (.5 if row % 2 else .15)) / 3; z = 1.6 + row * 5.4; w = 5.4 - row * .8; x, y, _ = r.at(t)
                    for k in (-1, 1): v.ell(x + k * w, y, z + 1.8, 1.7, 1.7, 1.7, ('fur_cream', 3 if k < 0 else 2))
        for i in range(2):
            t = r.L * (.25 + .5 * i); x, y, _ = r.at(t); h = 24 + 4 * rnd(r.seed, i, r.bit)
            if r.ew: v.line3([(x, y - 2, 16), (x + 1.6, y - 2.6, 20), (x + .4, y, h)], 1.3, BONE, r2=.6)
            else: v.line3([(x - 2.4, y, 16), (x - 5.2, y, 20), (x - 4.0, y, h)], 1.3, BONE, r2=.6); v.line3([(x + 2.4, y, 16), (x + 5.2, y, 20), (x + 4.0, y, h)], 1.3, dk(BONE), r2=.6)
        r.beam(v, -2.6, 2.6, 17, 18, ('fur_cream', 3)); v.bone(r.at(.6, 0, 18.8), r.at(r.L - .4, 0, 18.8), 1.1, ('fur_cream', 4), 1.5)
    def post(v, x, y, arms, seed, gate=0):
        for k in range(5): w = 6.2 - k * .5; v.box(x - w, y - w * .9, k * 4.4, x + w, y + w * .9, k * 4.4 + 4.4, ('stone_warm', 3)); v.box(x - w, y + w * .9 - 1, k * 4.4 + 3.6, x + w, y + w * .9 + .02, k * 4.4 + 4.4, ('stone_warm', 2))
        v.skull(x, y + 1, 21.4, 4.4, horns=('fur_cream', 2))
    def dress(v, x, y, arms, seed): pass


@wall('volcanic')
class Pipes:
    """Emberfall: columns of basalt split out of the cliff and stood up side by side, no two of a height, fire still in the joints."""
    def run(v, r):
        for i, (t, o) in enumerate(((1.4, -2.6), (4.0, 2.4), (6.6, -2.2)) if not r.ew else ((1.4, -1.0), (4.1, 1.2), (6.8, -.6))):
            t *= r.L / 8; a = rnd(r.seed, r.bit, i); h = 15 + a * 13; x, y, _ = r.at(t, o); c = ('basalt', 3 if a > .4 else 4); v.hexcol(x, y, 3.3, 0, h, c, lt(c), turn=(a - .5) * .5)
            if a > .84: v.ell(x, y, h, 1.6, 1.4, 1.0, ('ember', 2), glow=True)
        v.hexcol(*r.at(r.L * .85, 4.0 if r.ew else 5.2)[:2], 2.4, 0, 4 + 6 * rnd(r.seed, 5), ('basalt', 3), ('basalt', 5)); v.hexcol(*r.at(r.L * .3, 4.4 if r.ew else -5.2)[:2], 2.0, 0, 3 + 4 * rnd(r.seed, 6), ('basalt', 4), ('basalt', 5))
        if r.ew:
            v.line3([r.at(0, 3.6, 13), r.at(r.L, 3.6, 13)], 1.0, ('iron', 3), shaded=False); q = rnd(r.seed, 9, r.bit)
            if q > .45: x, y, _ = r.at(r.L * .55, 3.4); v.line3([(x, y + 1, 1), (x + 1.6, y + 1, 4), (x - .4, y + 1, 7), (x + .8, y + .4, 9 + q * 3)], .72, ('lava', 4), glow=True, shaded=False)
    def post(v, x, y, arms, seed, gate=0):
        v.hexcol(x, y, 5.2, 0, 30, ('basalt', 3), ('basalt', 4)); v.hexcol(x, y, 5.9, 21, 24, ('iron', 3)); [v.rod((x + k * 3.4, y + 1, 30), (x + k * 4.4, y + 1, 35), 1.0, ('iron', 4), r2=.4, shaded=False) for k in (-1, 0, 1)]
        if seed % 2: v.line3([(x - 1.6, y + 4.6, 3), (x + .6, y + 4.6, 7), (x - .8, y + 4.6, 11), (x + 1.6, y + 4.6, 17)], .8, ('lava', 4), glow=True, shaded=False); v.line3([(x + .6, y + 4.6, 7), (x + 2.6, y + 4.4, 9)], .72, ('lava', 3), glow=True, shaded=False)
    def dress(v, x, y, arms, seed): pass


@wall('crystal')
class Plates:
    """The Crystal Reaches: iron plates riveted between piers of dressed slate, a caged light on each pier."""
    every = 3
    def run(v, r):
        c = ('iron', 3); w0, w1 = (2.0, 2.0) if r.ew else (4.4, 2.0); leanto(r, v, w0, w1, 0, 20, c, 8); r.beam(v, -2.8, 2.8, 20, 22.4, ('brass', 3)); r.beam(v, -1.4, 1.4, 21.6, 22.42, ('brass', 4))
        if r.ew:
            r.beam(v, 2.0, 2.8, 9.6, 11.6, ('iron', 2)); r.beam(v, 2.0, 2.8, 0, 2, ('slate', 3)); r.beam(v, 2, 2.2, 2, 20, ('iron', 2), r.L - 1, r.L)
            for z in (4, 14.6): [v.box(r.at(t)[0] - .5, r.at(t, 2)[1], z, r.at(t)[0] + .5, r.at(t, 3)[1], z + 1, ('iron', 5), flat=True) for t in (1.6, 4.4, 7.0)]
        elif r.bit in (N_, S_): [v.box(r.at(t, 3.2)[0], r.at(t)[1] - .5, 9, r.at(t, 4.4)[0], r.at(t)[1] + .5, 10, ('iron', 5), flat=True) for t in (2, 6)]
    def post(v, x, y, arms, seed, gate=0):
        v.box(x - 5, y - 4.6, 0, x + 5, y + 4.6, 3, ('slate', 2)); v.box(x - 4.4, y - 4, 3, x + 4.4, y + 4, 24, ('slate', 3)); [v.box(x - 4.4, y + 3.2, z, x + 4.4, y + 4.02, z + 1, ('slate', 2)) for z in (9, 16)]; v.box(x - 5, y - 4.6, 24, x + 5, y + 4.6, 26, ('brass', 4))
        c = [('crystal_blue', 3), ('crystal_pink', 3), ('crystal_violet', 3)][seed % 3]; [v.hexcol(x, y, 3.0 * (1 - .8 * max(0, (k - 4) / 5)), 26 + k, 27 + k, lt(c) if k > 4 else c, glow=True) for k in range(9)]
        for a, b in ((-3.6, -3), (2.6, -3), (-3.6, 2.4), (2.6, 2.4)): v.box(x + a, y + b, 26, x + a + 1, y + b + 1, 32, ('iron', 2))
        v.box(x - 4, y - 3.4, 32, x + 4, y + 3.6, 33, ('iron', 3)) if seed % 2 else None
    def dress(v, x, y, arms, seed): pass


@wall('tundra')
class Blocks:
    """The Frostfangs: great blocks of lake ice, snow drifted along the top and at the foot, tusks set in to keep climbers off."""
    every = 4
    def run(v, r):
        c = ('ice', 2); leanto(r, v, 6.6, 4.4, 0, 20, c, 10)
        if not r.diag:
            for k, z in enumerate((0, 6.6, 13.2)): w = 6.7 - k * .74; r.beam(v, -w, w, z + 5.8, z + 6.6, ('ice', 1)); r.beam(v, -w, w, z, z + 6, ('ice', 1), r.L * (.5 if k % 2 else .96), r.L * (.5 if k % 2 else .96) + 1); r.beam(v, w - 1.2, w, z + 3.6, z + 5.2, ('ice', 3), r.L * .14, r.L * .4)
        v.line3([r.at(0, 0, 17.6), r.at(r.L, 0, 17.6)], 5.4, ('snow', 6)); v.line3([r.at(0, 6.4, .4), r.at(r.L, 6.4, .4)], 2.0 + rnd(r.seed, r.bit), ('snow', 6))
        if r.seed % 2 == 0 and r.bit in (E_, S_, SE, SW):
            if r.ew: x, y, _ = r.at(r.L * .5); v.line3([(x, y + 3, 13), (x + 1.4, y + 7, 14), (x + 3, y + 9.4, 19), (x + 2.4, y + 10, 24)], 1.8, BONE, r2=.7)
            else: [v.line3([(r.at(r.L * .5)[0] + k * 3, r.at(r.L * .5)[1], 14), (r.at(r.L * .5)[0] + k * 7, r.at(r.L * .5)[1], 16), (r.at(r.L * .5)[0] + k * 8.4, r.at(r.L * .5)[1], 21)], 1.5, BONE if k < 0 else dk(BONE), r2=.6) for k in (-1, 1)]
    def post(v, x, y, arms, seed, gate=0):
        for k in range(4): w = 7.4 - k * .5; v.box(x - w, y - w * .86, k * 6.4, x + w, y + w * .86, k * 6.4 + 6.4, ('ice', 3)); v.box(x - w, y + w * .86 - .8, k * 6.4 + 5.6, x + w, y + w * .86 + .02, k * 6.4 + 6.4, ('ice', 1))
        v.ell(x, y, 25.2, 7.2, 6.2, 4.6, ('snow', 6), z0=24.6); v.rod((x, y, 26), (x, y, 38), 1.2, ('wood_dark', 3)) if seed % 2 else None; v.slab([(x + 1, 37), (x + 9, 35.4), (x + 7, 33.4), (x + 9, 31.6), (x + 1, 31)], 'y', y - .4, y + .6, ('cloth_blue', 3)) if seed % 2 else None
    def dress(v, x, y, arms, seed): pass


# ==================================================================== cutting a model into tiles
def bits(m): return [b for b in DIR if m & b]
def beyond(bit, arms):
    """Which way a fence goes on past its neighbor on this side: straight, or, where it cuts a corner, square to the way it came."""
    if bit in (N_, E_, S_, W_): return bit
    dx, dy = DIR[bit]; up = any(DIR[b][0] == 0 for b in bits(arms)); return (E_ if dx > 0 else W_) if up else (S_ if dy > 0 else N_)

def cut(out, ox, oy, H, nodes, me=0, span=1):
    """The part of a drawn scene that belongs to node `me` (every pixel goes to the node nearest the ground it stands on), as a picture and its place from
    the corner of the node's own tile. nodes: middles of the tiles, in the model's pixels."""
    A = out[..., 3] > 0; best = np.full(ox.shape, 1e9); who = np.full(ox.shape, -1)
    for i, (x, y) in enumerate(nodes):
        # (halfway between two: always the nearer the viewer's)
        d = (ox + .5 - x) ** 2 + (oy + .5 - y) ** 2; d = np.where(ox < 0, 1e8, d) - (y - 40) * 1e-3 - (x - 40) * 1e-4; m = d < best; best[m] = d[m]; who[m] = i
    k = A & (who == me)
    if not k.any(): return None
    ys, xs = np.nonzero(k); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; im = np.where(k[..., None], out, 0)[y0:y1, x0:x1]
    X, Y = nodes[me]; return Image.fromarray(im.astype(np.uint8), 'RGBA'), int(x0 - PAD - (X - 8)), int(y0 - PAD - H - (Y - 8))

def fence_piece(z, arms, post, seed, gate=0, kinds=None):
    cls, H = (kinds or FENCE)[z]; far = getattr(cls, 'every', 2) > 2; v = V(5, 5, H + (6 if gate else 0)); c = 40.0; nodes = [(c, c)]; todo = [(c, c, arms, post, seed, gate)]
    for b in bits(arms):
        dx, dy = DIR[b]; x, y = c + dx * 16, c + dy * 16; nodes.append((x, y)); on = beyond(b, arms); todo.append((x, y, OPP[b] | on, False if far else not post, seed + b, 0)); ex, ey = DIR[on]
        x2, y2 = x + ex * 16, y + ey * 16; nodes.append((x2, y2)); todo.append((x2, y2, OPP[on], False if far else post, seed + b + 1, 0))
    for (x, y, a, p, s, g) in todo:
        for b in bits(a): cls.run(v, Run(x, y, b, p, s))
    for (x, y, a, p, s, g) in todo:
        if p: cls.post(v, x, y, a, s, g)
    if post and not gate: cls.dress(v, c, c, arms, seed)
    if gate == 2: leaf(v, z, c, c, arms)
    out, ox, oy = draw(v); return cut(out, ox, oy, v.H, nodes)


def leaf(v, z, x, y, arms):
    """The gate itself, standing open: folded back along the fence it hangs from."""
    LEAF = {'meadow': (('wood', 3), ('bark', 3)), 'town': (('wood_light', 3), ('wood', 3)), 'forest': (('bark', 3), ('bark_dark', 3)), 'autumn': (('wood', 3), ('wood_dark', 3)), 'coast': (('bark_pale', 3), ('wood', 3)), 'swamp': (('reed', 3), ('bark_dark', 3)),
            'fungal': (('clay', 3), ('bark_dark', 3)), 'steppe': (('wood_light', 3), ('cloth_red', 3)), 'desert': (('wood', 3), ('wood_dark', 3)), 'barrens': (BONE, ('leather', 2)), 'volcanic': (('iron', 3), ('iron', 2)), 'crystal': (('brass', 3), ('slate', 3)), 'tundra': (('wood_dark', 3), ('bark_pale', 3))}
    a, b = LEAF[z]; q = {'desert': 4.4, 'tundra': 3.4}.get(z, 1.6)
    if arms & (E_ | W_): s = 1 if arms & E_ else -1; p0 = (x + s * q, y + q); p1 = (p0[0] + s * 9.5, p0[1] + 6.4)
    else: s = 1 if arms & S_ else -1; p0 = (x + q + .6, y + s * q); p1 = (p0[0] + 7.4, p0[1] + s * 9.0)
    pt = lambda t, z_: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z_)
    for z_ in (3, 7.4, 11.8): v.rod(pt(0, z_), pt(1, z_), 1.0, a, shaded=False); v.rod(pt(0, z_ + 1), pt(1, z_ + 1), .72, lt(a), shaded=False)
    v.rod(pt(.05, 3), pt(.95, 11.6), .8, lt(a), shaded=False)
    for t in (0, 1): v.rod(pt(t, 1), pt(t, 14.4), 1.2, b, shaded=False)


# ==================================================================== field hedges, sharpened stakes, gates and pens
class Hedge:
    """A clipped hedge as high as your waist: leaf laid over leaf, lighter where the sky falls on it."""
    def tuft(v, x, y, z, a, b, n):
        """One spray of leaves; n: how much it faces the sky (0 to 1)."""
        c = ('leaf', 4) if n > .62 else (('leaf', 3) if n > .3 else ('leaf', 2)); q = 2.7 + a * 1.1
        v.ell(x, y, z, q, q * .86, q * .8, c); v.ell(x - .7, y - .3, z + q * .45, q * .55, q * .45, q * .42, lt(c)) if n > .3 else None
    def run(v, r):
        r.beam(v, -4.6, 4.6, 0, 8, ('leaf_dark', 1)); v.line3([r.at(0, 0, 7.0), r.at(r.L, 0, 7.0)], 5.2, ('leaf_dark', 2)); n = max(5, int(r.L * (1.3 if r.diag else .95)))
        for i in range(n):
            a = rnd(r.seed, r.bit, i); b = rnd(r.seed, r.bit, i, 3); t = r.L * ((i * .382 + a * .16) % 1.0); th = (-.36 + 1.24 * ((i * .618 + b * .1) % 1.0)) * math.pi
            o, z = math.cos(th) * 5.0, 7.4 + math.sin(th) * 5.4; Hedge.tuft(v, *r.at(t, o, max(2.4, z)), a, b, math.sin(th) * .8 + .1 - o * .03)
    def post(v, x, y, arms, seed, gate=0):
        v.ell(x, y, 5.4, 5.2, 5.0, 6.0, ('leaf_dark', 2)); k = len(bits(arms))
        for i in range(11 if k < 2 else 5):
            a = rnd(seed, i); th = (i * .618 + a * .2) * TAU; ph = .05 + 1.3 * ((i * .382) % 1.0); Hedge.tuft(v, x + math.cos(th) * math.cos(ph) * 4.8, y + math.sin(th) * math.cos(ph) * 4.6, 6.8 + math.sin(ph) * 5.6, a, .5, math.sin(ph) * .9)
    def dress(v, x, y, arms, seed): pass
def flowers(im, look, seed):
    """Blossoms on a piece of hedge: small whole ones, none of them cut by its edge."""
    if look == 0: return im
    a = np.array(im); op = a[..., 3] == 255; r = random.Random(seed * 13 + look); h, w = op.shape; put = []
    for _ in range(90):
        if len(put) >= 3 + w // 9: break
        x, y = r.randrange(1, max(2, w - 3)), r.randrange(1, max(2, int(h * .72)))
        if y + 3 >= h or x + 3 >= w or not op[y - 1:y + 3, x - 1:x + 3].all() or any(abs(x - p) + abs(y - q) < 6 for p, q in put): continue
        put.append((x, y)); c = ('petal_white', 'petal_red')[look - 1]; R = RAMPS[c]
        a[y, x, :3] = R[4 if look == 1 else 3]; a[y, x + 1, :3] = R[3 if look == 1 else 2]; a[y + 1, x, :3] = R[3 if look == 1 else 2]; a[y + 1, x + 1, :3] = R[2 if look == 1 else 1]
        if r.random() < .5 and op[y, x + 2]: a[y - 1, x + 1, :3] = R[3]
    return Image.fromarray(a, 'RGBA')
HEDGE = {'h': (Hedge, 26)}


SPIKE = {}
def spike(z):
    def deco(fn): SPIKE[z] = fn; return fn
    return deco
def lean(v, x, y, dx, dy, h, r, c, tip): v.rod((x, y, 0), (x + dx, y + dy, h), r, c); v.line3([(x + dx * .82, y + dy * .82, h * .82), (x + dx * 1.12, y + dy * 1.12, h * 1.12)], r, tip, r2=.4)
@spike('meadow')
def _(v, s):
    v.xcyl(3, 45, 25, 5, 2.2, ('bark', 3)); [v.rod((x, 25, 5), (x, 25 + k, 0), 1.4, ('bark_dark', 3)) for x in (6, 42) for k in (-6, 6)]
    for i in range(7): x = 7 + i * 5.6; k = 1 if (i + s) % 2 else -1; lean(v, x - 1, 25 - k * 3, 2, k * 7, 17 + 4 * rnd(i, s), 1.8, ('bark', 3) if i % 3 else ('bark_pale', 3), ('wood_light', 3))
    for i in range(6): v.ell(6 + i * 7 + s, 28, 3 + 3 * rnd(i, s, 3), 2.4, 1.6, 1.8, ('leaf_dark', 2 + i % 2)); 
@spike('forest')
def _(v, s):
    v.line3([(3, 27, 3), (24, 25, 5), (45, 24, 4)], 3.2, ('bark_dark', 3), r2=2)
    for i in range(8): x = 6 + i * 5; a = rnd(i, s); k = 1 if i % 2 else -1; p = (x + (a - .5) * 6, 25 + k * 5, 11 + a * 5); v.line3([(x, 25, 4), p], 1.6, ('bark', 3), r2=1); v.line3([p, (p[0] + 2.5, p[1] + k * 2, p[2] + 6)], .9, ('bark', 3), r2=.4); v.line3([p, (p[0] - 2.8, p[1] + k, p[2] + 4.6)], .8, ('wood_light', 3), r2=.4)
    x = 15 + (s % 3) * 8; v.skull(x, 27, 7, 3.0, horns=None); [v.line3([(x + k * 2, 27, 11), (x + k * 6, 27, 14), (x + k * 7, 27, 20)], 1.0, BONE, r2=.5) or v.line3([(x + k * 6, 27, 14), (x + k * 10, 27, 17)], .8, BONE, r2=.5) for k in (-1, 1)]; v.ell(8, 28, 2, 5, 2.4, 2.4, ('leaf_dark', 3)); v.ell(38, 28, 2, 5, 2.4, 2.4, ('leaf_dark', 2))
@spike('autumn')
def _(v, s):
    v.box(3, 23, 0, 45, 27, 4, ('wood_dark', 3)); v.box(3, 23, 3, 45, 27, 4, ('coal', 3))
    for i in range(5):
        x = 7 + i * 8.4; k = 1 if (i + s) % 2 else -1; h = 17 + 4 * rnd(i, s); a, b = (x, 25 - k * 3, 0), (x + 2, 25 + k * 4, h); v.rod(a, b, 1.0, ('wood_light', 2), shaded=False)
        if (i + s) % 3 == 0: v.line3([b, (b[0] + 4, b[1], b[2] + 1.6), (b[0] + 8, b[1], b[2] - 2)], 1.0, ('iron', 4), r2=.6, shaded=False)      # a scythe
        elif (i + s) % 3 == 1: [v.line3([(b[0] + q, b[1], b[2] - 1), (b[0] + q * 1.4, b[1] + k, b[2] + 5.4)], .72, ('iron', 4), shaded=False) for q in (-2.4, 0, 2.4)]; v.rod((b[0] - 2.6, b[1], b[2] - 1), (b[0] + 2.6, b[1], b[2] - 1), .8, ('iron', 3), shaded=False)      # a pitchfork
        else: lean(v, x, 25 - k * 3, 2, k * 6, h - 2, 1.8, ('wood', 3), ('coal', 3))
    v.ell(24, 29, 2.4, 3.6, 2.6, 3.0, ('leaf_autumn', 3)); v.box(23.4, 28, 5, 24.6, 29, 6.6, ('leaf_dark', 3)); v.ell(36, 28.4, 1.4, 5, 2.4, 1.8, ('straw', 3))
@spike('coast')
def _(v, s):
    v.line3([(3, 26, 3), (45, 25, 3)], 2.8, ('bark_pale', 3)); [v.rod((x, 25, 3), (x, 31, 0), 1.6, ('bark_pale', 2)) for x in (8, 40)]
    for i in range(6): x = 7 + i * 6.6; k = 1 if (i + s) % 2 else -1; h = 19 + 4 * rnd(i, s); b = (x + 2, 25 + k * 4, h); v.rod((x, 25 - k * 3, 1), b, 1.0, ('wood', 3), shaded=False); v.line3([b, (b[0] + .6, b[1] + k, b[2] + 6)], 1.3, ('steel', 4), r2=.4, shaded=False); [v.line3([(b[0] + .4, b[1], b[2] + 4), (b[0] + q, b[1], b[2] + 1.4)], .72, ('steel', 3), shaded=False) for q in (-2, 2.6)]
    for x in (12, 26, 38): v.rod((x - 1, 25, 3), (x + 1, 25, 3), 3.6, ('straw', 3), ends=False)
    v.ell(21 + s * 3, 29, 1.6, 3.4, 2, 1.8, ('leaf_teal', 2))
@spike('swamp')
def _(v, s):
    for i in range(8): x = 5 + i * 5.4; a = rnd(i, s); y = 25 + (3 if i % 2 else -2); v.line3([(x, y, 0), (x + a * 3 - 1, y, 8 + a * 5), (x + a * 4 - 2, y + (1 if i % 2 else -1), 15 + a * 8)], 2.4, ('bark_dark', 3 if a > .3 else 2), r2=.5)
    for i in range(6): x = 6 + i * 7; v.rod((x, 28, 0), (x + 2 * rnd(i, s, 4) - 1, 28, 8 + 5 * rnd(i, s, 5)), .8, ('reed', 2 + i % 3), shaded=False)
    v.ell(24, 26, 1, 19, 4.6, 2.2, ('mud', 3)); v.skull(16 + (s % 3) * 7, 29, 1.6, 2.7); v.ell(36, 28.6, 2, 4, 2, 2, ('leaf_dark', 3))
@spike('fungal')
def _(v, s):
    v.ell(24, 25, 1, 20, 5, 2.4, ('moss_fungal', 3))
    for i in range(6): x = 7 + i * 6.6; a = rnd(i, s); k = 1 if (i + s) % 2 else -1; h = 17 + a * 6; v.rod((x, 25 - k * 2, 0), (x + 2 - a * 4, 25 + k * 4, h), 1.6, ('fur_cream', 3), r2=1.1); v.line3([(x + 2 - a * 4, 25 + k * 4, h), (x + 2.4 - a * 4.4, 25 + k * 5, h + 5)], 1.4, ('cloth_purple', 3) if i % 2 else ('magic_teal', 2), r2=.4, glow=i % 2 == 0)
    for x, r in ((13 + s, 4.0), (33 - s, 3.4)):
        v.ell(x, 28, r * .8, r, r * .8, r, ('cloth_pink', 3)); [v.line3([(x + math.cos(a) * r * .8, 28 + abs(math.sin(a)) * r * .5, r * .9 + math.sin(a) * r * .7), (x + math.cos(a) * r * 1.6, 28 + abs(math.sin(a)) * r, r * .9 + math.sin(a) * r * 1.5)], .8, ('cloth_white', 3), r2=.4, shaded=False) for a in (.2, .9, 1.6, 2.3, 3.0)]
@spike('steppe')
def _(v, s):
    v.xcyl(3, 45, 25, 7, 1.7, ('wood', 3)); [v.rod((x, 25, 9), (x + q, 25 + k * 5, 0), 1.3, ('wood_dark', 3)) for x in (8, 40) for q, k in ((-2, -1), (2, 1))]
    cols = [('cloth_red', 3), ('cloth_yellow', 3), ('cloth_blue', 3)]
    for i in range(5):
        x = 7 + i * 8; k = 1 if (i + s) % 2 else -1; h = 21 + 4 * rnd(i, s); b = (x + 3, 25 + k * 4, h); v.rod((x, 25 - k * 4, 0), b, 1.0, ('wood_light', 2), shaded=False); v.line3([b, (b[0] + .6, b[1] + k * .6, b[2] + 5)], 1.3, ('steel', 4), r2=.4, shaded=False)
        c = cols[(i + s) % 3]; v.slab([(b[0] - .4, b[2] - 1), (b[0] + 7, b[2] - 3), (b[0] - 1, b[2] - 5)], 'y', b[1] - .5, b[1] + .6, c)
@spike('desert')
def _(v, s):
    v.box(4, 21, 0, 44, 30, 6, ('sandstone', 3)); v.box(3.4, 20.4, 6, 44.6, 30.6, 7.4, ('sandstone', 4)); [v.box(6 + i * 9 + (s % 2) * 3, 30, 1, 11 + i * 9 + (s % 2) * 3, 30.6, 3, ('clay', 3), flat=True) for i in range(4)]
    for i in range(6): x = 8 + i * 6.2; k = 1 if (i + s) % 2 else -1; h = 19 + 3 * rnd(i, s); b = (x + 1, 25 + k * 5, h); v.rod((x, 25, 5), b, 1.5 if i % 2 else 1.1, ('wood_light', 2) if i % 2 else ('wood', 3)); v.line3([b, (b[0] + .4, b[1] + k, b[2] + 5.4)], 1.5, ('brass', 4), r2=.4, shaded=False)
@spike('barrens')
def _(v, s):
    v.ell(24, 26, 1.4, 19, 5, 3.4, ('fur_cream', 2)); [v.bone((8 + i * 9, 29, 2 + i % 2), (14 + i * 9, 30, 2.4), 1.0, BONE, 1.5) for i in range(4)]
    for i in range(6): x = 7 + i * 6.8; k = 1 if (i + s) % 2 else -1; h = 18 + 5 * rnd(i, s); q = -1 if x < 24 else 1; v.line3([(x, 25, 1), (x + q * 3, 25 + k * 4, h * .5), (x + q * 1.4, 25 + k * 5, h)], 2.0, BONE if k > 0 else dk(BONE), r2=.5)
    v.skull(16 + (s % 3) * 8, 29, 3.4, 3.0, horns=('fur_cream', 2) if s % 2 else None)
@spike('volcanic')
def _(v, s):
    v.ell(24, 26, 0, 20, 5, 3, ('basalt', 3))
    for i in range(7): x = 6 + i * 6; a = rnd(i, s); k = 1 if (i + s) % 2 else -1; h = 11 + a * 12; b = (x + (a - .5) * 8, 25 + k * 4, h); v.line3([(x, 25, 0), b], 3.0, ('obsidian', 3 if i % 2 else 2), r2=.5); v.line3([(x - .6, 25 + k + 1.4, 3), (b[0] - .4, b[1] + .6, b[2] - 2)], .72, ('obsidian', 4), shaded=False)
    for x in (14, 34): v.rod((x, 28, 0), (x + 3, 27, 16), 1.0, ('iron', 4), r2=.5, shaded=False); v.rod((x + 5, 28, 0), (x + 1, 27, 13), 1.0, ('iron', 3), r2=.5, shaded=False)
    v.ell(24, 30, 1, 3, 1.4, 1.2, ('lava', 4), glow=True); v.ell(9, 29.6, .8, 2, 1.2, 1, ('lava', 3), glow=True)
@spike('crystal')
def _(v, s):
    for j, x in enumerate((13, 35)):
        for a in ((-8, -4), (8, -4), (0, 6)): v.rod((x - a[0], 25 - a[1], 0), (x + a[0] * .9, 25 + a[1] * .9, 17), 1.9, ('iron', 3)); v.rod((x + a[0] * .74, 25 + a[1] * .74, 15), (x + a[0] * .96, 25 + a[1] * .96, 18), 2.2, ('brass', 4), ends=False)
        v.ell(x, 25, 8.5, 3, 3, 2.8, ('iron', 4))
    for i, (x, h, c) in enumerate(((22, 13, 'crystal_violet'), (26, 9, 'crystal_blue'), (4, 8, 'crystal_pink'), (45, 9, 'crystal_violet'))): v.line3([(x, 27, 0), (x + (i % 2) * 2 - 1, 27, h)], 2.2, (c, 3), glow=True, r2=.5); v.line3([(x - .8, 28, 1), (x - .8 + (i % 2) * 2 - 1, 28, h - 3)], .72, (c, 4), glow=True, shaded=False)
@spike('tundra')
def _(v, s):
    v.ell(24, 26, 0, 21, 5.6, 4.2, ('snow', 6))
    for i in range(7): x = 6 + i * 6; a = rnd(i, s); k = 1 if (i + s) % 2 else -1; h = 13 + a * 11; v.line3([(x, 25, 1), (x + (a - .5) * 6, 25 + k * 4, h)], 2.5, ('ice', 3 if i % 2 else 2), r2=.4); v.line3([(x - .7, 26.4, 4), (x + (a - .5) * 5, 25 + k * 4 + .8, h - 4)], .72, ('ice', 4), shaded=False)
    for x, q in ((15, -1), (33, 1)): v.line3([(x, 28, 2), (x + q * 4, 30, 8), (x + q * 3, 30, 16)], 1.8, BONE, r2=.5)

def spike_piece(z, s):
    v = V(3, 3, 34); SPIKE[z](v, s); out, ox, oy = draw(v); a = out[..., 3] > 0; ys, xs = np.nonzero(a); y0, x0 = ys.min(), xs.min()
    return Image.fromarray(out[y0:ys.max() + 1, x0:xs.max() + 1], 'RGBA'), int(x0 - PAD - 8), int(y0 - PAD - v.H - 17)      # its middle lies between its two tiles

# the palisade round the mouth of a zone's dungeon: the zone's own wall, with sharpened stakes leaning out of the foot of it
RING_WAYS = [(2, 0), (-2, 0), (3, 0), (-3, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1), (2, 1), (-2, 1), (2, -1), (-2, -1), (3, 1), (-3, 1), (3, -1), (-3, -1)]
STAB = {'autumn': (('coal', 3), ('wood_light', 3)), 'fungal': (('fur_cream', 3), ('magic_teal', 2)), 'barrens': (BONE, ('fur_cream', 4)), 'tundra': (('ice', 3), ('ice', 4))}
def near(way):
    a = math.atan2(way[1], way[0]); return min(DIR, key=lambda b: abs(math.remainder(math.atan2(DIR[b][1], DIR[b][0]) - a, TAU)))
def ring_piece(z, ways, post, seed):
    cls, H = WALL[z]; v = V(9, 6, H); cx, cy = 72.0, 48.0; nodes = [(cx, cy)]; todo = [(cx, cy, w, False, seed) for w in ways]; ups = 0
    for w in ways:
        x, y = cx + w[0] * 16, cy + w[1] * 16; nodes.append((x, y)); todo += [(x, y, (-w[0], -w[1]), False, seed + 3), (x, y, w, False, seed + 5)]; nodes.append((x + w[0] * 16, y + w[1] * 16))
    for x, y, w, p, sd in todo: cls.run(v, Run(x, y, near(w), p, sd, w))
    arms = 0
    for w in ways: arms |= near(w)
    if post or len(ways) < 2: cls.post(v, cx, cy, arms, seed)
    c, tip = STAB.get(z, STAB['autumn']); steep = all(abs(w[0]) < 2 for w in ways)
    for k in ((-1, 1) if steep else (1,)):
        for i in range(2 if steep else 3):
            if steep: x, y = cx + k * 5, cy - 4 + i * 8; b = (x + k * 9, y + 1.6, 11 + 3 * rnd(seed, i, k + 1))
            else: x, y = cx - 11 + i * 11, cy + 5.4; b = (x + (4 if i % 2 else -4), y + 5, 13 + 3 * rnd(seed, i))
            v.rod((x, y, 0), b, 1.7, c, r2=1.2); v.line3([lerp((x, y, 0), b, .8), lerp((x, y, 0), b, 1.25)], 1.4, tip, r2=.4)
    out, ox, oy = draw(v); q = cut(out, ox, oy, v.H, nodes); return (q[0], q[1] + 8, q[2])      # measured from its left tile, as every piece is


def ring_ways(pts, t):
    """Which way the ring goes on from one of its places: to the nearest on either side (Fences.ways)."""
    c = sorted((abs(dx) * 1.0 + abs(dy) * 1.5, dx, dy) for dx, dy in RING_WAYS if (t[0] + dx, t[1] + dy) in pts); out = []
    for d, dx, dy in c:
        if all((dx * a + dy * b) / math.hypot(dx, dy) / math.hypot(a, b) < .35 for a, b in out): out.append((dx, dy))
        if len(out) == 2: break
    return sorted(out)


GATE = {}
def gate(z):
    def deco(fn): GATE[z] = fn; return fn
    return deco
# each stands in the middle of 6 x 2 tiles: posts at x 19 and 77, y 16; you walk between them, under whatever joins them (46 up or more)
def posts2(v, r, h, c, y=16, taper=0.0): [v.cyl(x, y, r, 0, h, c, taper=taper) for x in (19, 77)]
@gate('meadow')
def _(v):
    for x in (19, 77): v.cyl(x, 16, 4.6, 0, 48, ('bark', 3)); v.cyl(x, 16, 5.2, 12, 14, ('leather', 3)); v.cyl(x, 16, 5.2, 34, 36, ('leather', 3)); v.line3([(x, 16, 48), (x, 16, 56)], 4.4, ('wood_light', 3), r2=.6)
    v.xcyl(10, 86, 16, 46, 3.0, ('bark', 3)); v.box(33, 17.6, 36, 63, 19.6, 51, ('wood', 3)); v.box(33, 17.6, 50, 63, 19.6, 51, ('wood', 4)); G = ('cloth_green', 3)
    v.ell(48, 20, 43.6, 6, 1.4, 5.4, G); [v.slab([(48 + k * 5, 47), (48 + k * 13, 48.6), (48 + k * 5.6, 42)], 'y', 19, 20.6, G) for k in (-1, 1)]; [v.box(48 + k - .9, 20.6, 43.6, 48 + k + 1.1, 22, 45.6, ('magic_gold', 3), flat=True) for k in (-2.4, 2.2)]; v.box(45, 20.4, 40.4, 51, 22, 41.6, INK, flat=True); [v.box(x, 21, 41, x + 1, 22.4, 42, ('cloth_white', 4), flat=True) for x in (45.6, 49.4)]
    for i in range(9): v.ell(12 + i * 9, 17.6, 48.6 + (i % 2), 3.4, 2.0, 1.8, ('leaf_dark' if i % 3 else 'leaf', 3)); 
    for x in (16, 73): v.ell(x, 21, 3, 4, 2.6, 3.4, ('leaf_dark', 3))
@gate('forest')
def _(v):
    for k, x in ((1, 19), (-1, 77)):
        v.line3([(x, 16, 0), (x - k, 16, 18), (x + k * 3, 16, 36), (x + k * 12, 16, 50), (x + k * 28, 16, 55)], 5.0, ('bark_dark', 3), r2=2.0); [v.line3([(x, 16, 1), (x + a, 16 + b, 0)], 2.6, ('bark_dark', 3), r2=1.2) for a, b in ((-8, 3), (7, 4), (2, 7))]
        v.line3([(x + k * 4, 16, 38), (x - k * 6, 16, 52)], 2.0, ('bark_dark', 3), r2=.8); [v.ell(x + k * q, 16 + (i % 2) * 2, 53 + (i % 3) * 2, 6, 4, 4, ('leaf_dark', 2 + i % 2)) for i, q in enumerate((-8, -2, 6, 14, 22))]
        v.box(x - 2, 20.6, 16, x + 2, 21.6, 22, ('wood_light', 3)); v.ell(x, 21, 25, 2.0, 1.4, 2.4, ('light_warm', 1), glow=True); v.box(x - 1.4, 20, 27, x + 1.4, 22, 28, ('iron', 2))
    v.box(47.6, 17, 46, 48.6, 18, 54, ('straw', 2)); v.skull(48, 18.6, 38, 4.4); [v.line3([(48 + k * 3, 18, 45), (48 + k * 9, 18, 48), (48 + k * 11, 18, 56)], 1.2, BONE, r2=.6) or v.line3([(48 + k * 9, 18, 48), (48 + k * 15, 18, 51)], 1.0, BONE, r2=.5) for k in (-1, 1)]
    for x, h in ((33, 9), (38, 6), (58, 7), (63, 10)): v.line3([(x, 17, 53), (x + .6, 17.4, 53 - h)], .9, ('moss_fungal', 5), shaded=False)
@gate('autumn')
def _(v):
    for x in (19, 77): v.box(x - 4, 12, 0, x + 4, 20, 50, ('wood', 3)); v.box(x - 4, 19, 0, x - 3, 20.02, 50, ('wood_dark', 3)); v.box(x - 4, 12, 49, x + 4, 20, 50, ('wood', 4))
    v.gable(10, 86, 9, 24, 50, 9, ('straw', 3), rows=3); v.box(14, 14, 45, 82, 18, 50, ('wood_dark', 3)); v.rod((23, 18, 34), (34, 18, 45), 1.6, ('wood_dark', 3)); v.rod((73, 18, 34), (62, 18, 45), 1.6, ('wood_dark', 3))
    v.wheel(48, 24, 54, 6.4, w=2); [v.ell(x, 21.6, z, 4.0, 3.2, 3.4, ('leaf_autumn', 3)) or [v.box(x + k, 24, z, x + k + 1.2, 25.4, z + 1.4, ('fire', 4), glow=True) for k in (-2, 1)] for x, z in ((31, 41), (65, 41))]; [v.box(x - .5, 20.4, 44, x + .5, 21.4, 47, ('straw', 3)) for x in (31, 65)]
    for x in (13, 84): [v.cyl(x + q, 20, 1.4, 0, 14, ('straw', 3 + i % 2)) for i, q in enumerate((-2, 0, 2))]; v.cyl(x, 20, 3.4, 6, 8, ('leather', 3))
@gate('coast')
def _(v):
    for x in (19, 77): v.cyl(x, 16, 3.8, 0, 58, ('wood_light', 2), taper=.2); [v.cyl(x, 16, 4.4, z, z + 1.2, ('straw', 3 - i % 2)) for i, z in enumerate((9, 10.2, 11.4, 12.6, 30, 31.2))]; v.cyl(x, 16, 4.0, 58, 60, ('brass', 4))
    v.xcyl(8, 88, 16, 50, 1.9, ('wood', 3)); v.xcyl(13, 83, 17, 47, 2.8, ('cloth_white', 3)); [v.rod((x, 17, 47), (x + 1.4, 17, 47), 3.4, ('straw', 2), ends=False) for x in (22, 34, 60, 72)]
    v.wheel(48, 19, 42, 7.4, col=('wood', 3), rim=('wood_light', 3), hub=('brass', 4)); [v.rod((48 + math.cos(a) * 7, 20, 42 + math.sin(a) * 7), (48 + math.cos(a) * 10, 20, 42 + math.sin(a) * 10), .9, ('wood', 4), shaded=False) for a in [k * TAU / 8 for k in range(8)]]
    v.rod((19, 16, 56), (6, 20, 0), .8, ('straw', 3), shaded=False); v.rod((77, 16, 56), (90, 20, 0), .8, ('straw', 3), shaded=False); v.slab([(78, 57), (90, 54), (78, 50)], 'y', 15.6, 16.8, ('cloth_red', 3)); v.barrel(10, 23, 0, 4.4, 10); v.lantern(26, 19, 38, 4, 5)
@gate('swamp')
def _(v):
    for k, x in ((1, 19), (-1, 77)):
        v.line3([(x - k * 2, 16, 0), (x + k, 16, 20), (x - k * 3, 16, 38), (x + k * 5, 16, 58)], 4.6, ('bark_dark', 3), r2=1.6); [v.line3([(x, 16, 3), (x + a, 16 + b, 0)], 2.4, ('bark_dark', 2), r2=1.0) for a, b in ((-8, 4), (8, 3), (1, 7))]; v.line3([(x - k, 16, 44), (x + k * 14, 17, 53), (x + k * 26, 17, 50)], 1.9, ('bark_dark', 3), r2=.9); v.line3([(x, 16, 40), (x - k * 9, 16, 50)], 1.6, ('bark_dark', 3), r2=.7)
        v.ell(x, 20, 2, 7, 4, 3, ('leaf_dark', 3)); [v.rod((x + q, 20, 0), (x + q * 1.2, 20, 15 - abs(q)), .8, ('reed', 3), shaded=False) for q in (-6, -4, 5, 7)]
    v.rope((40, 17, 51), (56, 17, 51), 3, ('straw', 2))
    for i, (x, z, c) in enumerate(((30, 40, 'magic_green'), (38, 36, 'magic_teal'), (58, 36, 'magic_green'), (66, 41, 'magic_teal'))): v.box(x - .5, 17, z + 3, x + .5, 18, 51, ('straw', 2)); v.ell(x, 17.6, z, 2.2, 2.0, 3.2, (c, 2), glow=True); v.box(x - 1, 16.8, z + 3, x + 1, 18.6, z + 5, ('leather', 3))
    v.skull(48, 18.4, 39, 4.0); v.box(47.5, 17, 46, 48.5, 18, 49, ('straw', 2))
@gate('fungal')
def _(v):
    for x, h, r, sd in ((17, 46, 19, 1), (79, 50, 20, 2)): v.cyl(x, 16, 5.6, 0, h, ('fur_cream', 3), taper=.25); v.cyl(x, 16, 7.6, h * .62, h * .62 + 2, ('fur_cream', 4), taper=-.3); toadstool(v, x, 16, h, r, ('cloth_purple', 3), sd, low=.6)
    for x, h, r, c in ((8, 13, 6, 'cloth_pink'), (28, 9, 5, 'petal_violet'), (90, 15, 6, 'cloth_pink'), (69, 10, 5, 'petal_violet')): v.cyl(x, 22, 1.6, 0, h, ('fur_cream', 3)); toadstool(v, x, 22, h, r, (c, 3 if c != 'petal_violet' else 2), int(x))
    v.rope((26, 18, 44), (70, 18, 46), 6, ('clay', 3), .9); [v.ell(x, 18.4, z, 1.8, 1.6, 2.2, ('magic_teal', 2), glow=True) for x, z in ((34, 37.6), (43, 35.4), (52, 35.4), (61, 38))]
@gate('steppe')
def _(v):
    for x in (19, 77): v.cyl(x, 16, 3.0, 0, 62, ('wood_light', 2), taper=.2); [v.cyl(x, 16, 3.5, z, z + 3, c) for z, c in ((18, ('cloth_red', 3)), (21, ('cloth_yellow', 3)), (24, ('cloth_blue', 3)))]; v.ell(x, 16, 64, 3, 2.8, 2.6, ('brass', 4)); [v.rod((x + k * 1.4, 17, 60), (x + k * 4.4, 18, 44), 1.2, c, shaded=False) for k, c in ((-1, ('coal', 3)), (0, ('fur_cream', 4)), (1, ('coal', 3)))]; [v.rod((x, 16, 9), (x + q, 16 + w, 0), 1.4, ('wood', 3)) for q, w in ((-7, 2), (7, 4))]
    v.xcyl(14, 82, 16, 52, 1.5, ('wood', 3)); cols = [('cloth_red', 3), ('fur_cream', 3)]
    for i in range(14): z0 = 40 + abs(i - 6.5) * .9; v.box(20 + i * 4, 16.4, z0, 24 + i * 4, 17.6, 51.6, cols[(i // 2) % 2]); v.box(20 + i * 4, 16.4, z0 - 2, 22 + i * 4, 17.4, z0, ('cloth_yellow', 3))
    v.ell(48, 18, 46, 4.4, 1.0, 4.4, ('cloth_yellow', 4)); v.ell(48, 18.6, 46, 2.6, 1.0, 2.6, ('cloth_red', 3))
@gate('desert')
def _(v):
    for x in (17, 79):
        for k in range(12): w = 9.4 - k * .22; v.box(x - w, 16 - w * .74, k * 4, x + w, 16 + w * .74, k * 4 + 4, ('sandstone', 3))
        v.box(x - 7.6, 10, 48, x + 7.6, 22.4, 50, ('sandstone', 4)); [v.box(x + a, 10.4 + b, 50, x + a + 4, 14 + b, 54, ('sandstone', 3)) for a in (-7.4, -2, 3.4) for b in (0, 8)]; v.box(x - 6, 21, 40, x + 6, 22.6, 43, ('cloth_orange', 3), flat=True); v.box(x - 6, 21, 37, x + 6, 22.7, 38, ('cloth_navy', 3), flat=True); v.box(x - 2, 21.6, 20, x + 2, 23.4, 28, INK, flat=True)
    v.box(24, 12, 44, 72, 15, 47, ('wood', 3)); v.box(24, 18, 44, 72, 21, 47, ('wood', 3)); [v.box(x, 10.6, 47, x + 2.4, 22.4, 49, ('wood_light', 2)) for x in range(26, 71, 5)]
    v.cloth(lambda x, y: 44 - 2.6 * math.sin((x - 28) / 40 * math.pi) - (y - 20) * .9 if 20 <= y < 28 else None, 28, 20, 68, 28, [('cloth_orange', 3), ('cloth_white', 3)], stripe=5); [v.ell(x, 25, 5, 4.2, 3.8, 5, ('clay', 3)) or v.cyl(x, 25, 2.4, 9, 11, ('clay', 4)) for x in (8, 88)]
@gate('barrens')
def _(v):
    for k, x in ((1, 17), (-1, 79)):
        v.line3([(x + k * 4, 16, 0), (x - k * 3, 16, 16), (x - k * 2, 16, 34), (x + k * 8, 16, 50), (x + k * 22, 16, 58)], 5.0, BONE, r2=1.2); v.line3([(x + k * 2, 19.6, 3), (x - k * 5, 19.8, 17), (x - k * 4, 19.6, 33)], .9, ('fur_cream', 4), shaded=False); [v.ell(x + k * a, 18 + b, 2, 5, 4, 3.4, ('stone_warm', 2 + i % 2)) for i, (a, b) in enumerate(((0, 4), (8, 3), (-5, 2)))]; v.rod((x - k * 3, 16, 22), (x - k * 3, 16, 24.4), 5.4, ('leather', 3), ends=False)
    v.rope((36, 17, 57), (60, 17, 57), 3, ('leather', 3), .9); v.box(47.4, 17, 48, 48.6, 18, 54, ('leather', 3)); v.skull(48, 19, 36, 7.0, horns=('fur_cream', 2)); [v.box(x - .5, 17, 45, x + .5, 18, 55, ('leather', 3)) or v.bone((x, 17.6, 38), (x, 17.6, 46), 1.0, BONE, 1.6) for x in (34, 62)]
@gate('volcanic')
def _(v):
    for x in (18, 78):
        [v.hexcol(x + a, 16 + b, r, 0, h, ('basalt', 3 + i % 2), ('basalt', 5)) for i, (a, b, r, h) in enumerate(((0, -3, 6, 54), (-6, 0, 4.4, 38), (6, 1, 4.4, 44), (0, 4, 4.6, 30), (-5, 6, 3, 12), (6, 6.4, 3, 16)))]; v.box(x - 5, 9, 54, x + 5, 17, 56, ('iron', 4)); v.ell(x, 13, 59, 4.4, 3.4, 5, ('fire', 3), glow=True); v.ell(x, 13.6, 58, 2.6, 2.4, 3.4, ('fire', 4), glow=True); v.line3([(x - 1, 21, 2), (x + 1.6, 21, 8), (x - .6, 21, 14), (x + .8, 21, 22)], .8, ('lava', 4), glow=True, shaded=False)
    v.box(20, 13, 44, 76, 18, 49, ('iron', 3)); v.box(20, 17, 48, 76, 18.02, 49, ('iron', 5)); [v.rod((x, 16, 45), (x, 16, 38), 1.0, ('iron', 4), r2=.4, shaded=False) for x in range(28, 72, 5)]; v.chain((25, 19, 47), (71, 19, 47), 8, ('iron', 3)); v.skull(48, 20, 35, 3.8, col=('coal', 4), horns=('coal', 3))
@gate('crystal')
def _(v):
    for x in (18, 78): v.box(x - 7, 9, 0, x + 7, 23, 4, ('slate', 2)); v.box(x - 5.6, 10.4, 4, x + 5.6, 21.6, 50, ('slate', 3)); [v.box(x - 5.6, 20.6, z, x + 5.6, 21.62, z + 1, ('slate', 2)) for z in (14, 25, 36)]; v.box(x - 6.6, 9.6, 44, x + 6.6, 22.4, 46, ('brass', 4)); v.box(x - 6.6, 9.6, 50, x + 6.6, 22.4, 52, ('brass', 4)); c = ('crystal_blue', 3) if x < 40 else ('crystal_violet', 3); [v.hexcol(x, 16, 4.4 * (1 - .85 * max(0, (k - 6) / 8)), 52 + k, 53 + k, lt(c) if k > 6 else c, glow=True) for k in range(14)]; v.box(x - 2.6, 21, 18, x + 2.6, 23, 30, ('brass', 3)); v.box(x - 1.6, 22, 19, x + 1.6, 23.6, 29, c, glow=True)
    v.box(22, 12, 45, 74, 20, 49, ('iron', 3)); v.box(22, 12, 49, 74, 20, 50, ('brass', 4)); [v.box(x, 19.6, 46.6, x + 1.2, 20.6, 47.8, ('iron', 5), flat=True) for x in range(26, 72, 6)]; v.slab([(48, 44), (55, 37), (48, 30), (41, 37)], 'y', 17, 19, ('brass', 3)); v.slab([(48, 41.6), (52.6, 37), (48, 32.4), (43.4, 37)], 'y', 18.4, 20, ('crystal_pink', 3), glow=True)
@gate('tundra')
def _(v):
    for k, x in ((1, 17), (-1, 79)):
        for q in range(8): w = 7.6 - q * .2; v.box(x - w, 16 - w * .8, q * 6, x + w, 16 + w * .8, q * 6 + 6, ('ice', 3 if q % 2 else 2)); v.box(x - w, 16 + w * .8 - 1, q * 6 + 5.2, x + w, 16 + w * .8 + .02, q * 6 + 6, ('ice', 1))
        v.ell(x, 16, 48, 8, 7, 4, ('snow', 6), z0=47); v.ell(x, 21, 0, 11, 6, 5, ('snow', 6)); v.box(x - 2, 21.4, 22, x + 2, 23.4, 30, ('light_warm', 1), glow=True)
    v.box(20, 11, 44, 76, 21, 50, ('ice', 2)); [v.box(20 + i * 8, 20, 44, 21 + i * 8, 21.02, 50, ('ice', 1)) for i in range(1, 7)]; v.line3([(20, 16, 50), (76, 16, 50)], 4.6, ('snow', 6)); [v.line3([(26 + i * 6.4, 19.6, 45), (26 + i * 6.4, 19.8, 45 - 3 - 4 * rnd(i, 3))], 1.1, ('ice', 4), r2=.4, shaded=False) for i in range(8)]
    for k, x in ((1, 36), (-1, 60)): v.line3([(x - k * 6, 20, 50), (x - k * 2, 23, 44), (x + k * 6, 24, 40), (x + k * 9, 24, 45)], 2.2, BONE, r2=.6)
def gate_piece(z):
    v = V(6, 3, 82); GATE[z](v); out, ox, oy = draw(v, cast=(.3, .2)); a = out[..., 3] > 0; ys, xs = np.nonzero(a); y0, x0 = ys.min(), xs.min()
    return Image.fromarray(out[y0:ys.max() + 1, x0:xs.max() + 1], 'RGBA'), int(x0 - PAD - 40), int(y0 - PAD - v.H - 8)      # from the tile its middle stands in


# ---- pens: a small yard fenced the zone's way, with its own floor, a trough, something to lie under
PENS = {'meadow': (('straw', 3), 'coop'), 'forest': (('soil', 4), 'lair'), 'autumn': (('straw', 3), 'lean'), 'coast': (('sand', 5), 'net'), 'swamp': (('mud', 4), 'mat'), 'fungal': (('moss_fungal', 4), 'cap'), 'steppe': (('grass_steppe', 4), 'felt'), 'desert': (('sand', 4), 'sail'),
        'barrens': (('barrens', 5), 'ribs'), 'volcanic': (('ash', 5), 'slab'), 'crystal': (('slate', 4), 'iron'), 'tundra': (('snow', 5), 'hide')}
def pen_piece(z):
    cls, H = FENCE[z]; v = V(6, 5, 44); G, shed = PENS[z]; X0, Y0 = 16, 16                    # four tiles by three, a tile of room all round
    for y in range(Y0 + 6, Y0 + 44):
        for x in range(X0 + 6, X0 + 60):
            q = rnd(x // 4, y // 3, 5); v.m[x, y, 0] = mid(lt(G) if q > .82 else (dk(G) if q < .2 else G)); v.flat[x, y, 0] = True
    # the shelter, against the back
    sx, sy = X0 + 40, Y0 + 9; TH = {'coop': ('straw', 3), 'lair': ('bark', 3), 'lean': ('wood', 3), 'net': ('cloth_white', 3), 'mat': ('reed', 3), 'cap': None, 'felt': ('cloth_red', 3), 'sail': ('cloth_orange', 3), 'ribs': ('leather', 3), 'slab': ('basalt', 4), 'iron': ('iron', 3), 'hide': ('fur_cream', 3)}[shed]; pc = {'net': ('bark_pale', 3), 'ribs': BONE, 'iron': ('slate', 3), 'slab': ('basalt', 3)}.get(shed, ('wood', 3))
    if TH is None: v.cyl(sx + 4, sy + 8, 2.6, 0, 13, ('fur_cream', 3)); toadstool(v, sx + 4, sy + 8, 13, 12, ('cloth_purple', 3), 2, low=.5)
    else:
        [v.cyl(sx + a, sy + b, 1.3, 0, 17 if b < 4 else 11, pc) for a in (-6, 15) for b in (1, 13)]
        for k in range(16): zz = 18 - k * .42; v.box(sx - 8, sy - 1 + k, zz - 1, sx + 17, sy + k, zz + .6, TH if k % 4 else dk(TH), seam=('x', 6, k % 2 * 3) if shed in ('coop', 'mat', 'lean', 'lair') else None)
        if shed in ('felt', 'sail'): [v.box(sx - 8 + i * 5, sy - 1, 14, sx - 5.6 + i * 5, sy + 15, 19, ('cloth_white', 3)) if False else None for i in range(5)]
    v.box(sx - 5, sy + 2, 0, sx + 14, sy + 11, 2.6, ('straw', 3) if z not in ('volcanic', 'crystal') else ('drygrass', 3) if 'drygrass' in RAMPS else ('straw', 2))
    v.box(X0 + 10, Y0 + 12, 0, X0 + 25, Y0 + 19, 5, {'desert': ('clay', 3), 'volcanic': ('iron', 3), 'crystal': ('iron', 3), 'barrens': ('stone_warm', 3), 'tundra': ('wood_dark', 3)}.get(z, ('wood', 3))); v.box(X0 + 11.4, Y0 + 13.4, 4, X0 + 23.6, Y0 + 17.6, 5, ('water', 6) if z != 'volcanic' else ('ember', 1), flat=True)
    nodes = {}
    for i in range(4): nodes[(i, 0)] = (E_ if i < 3 else 0) | (W_ if i else 0); nodes[(i, 2)] = (E_ if i < 3 else 0) | (W_ if i else 0)
    nodes[(0, 0)] |= S_; nodes[(3, 0)] |= S_; nodes[(0, 1)] = N_ | S_; nodes[(3, 1)] = N_ | S_; nodes[(0, 2)] |= N_; nodes[(3, 2)] |= N_; nodes[(1, 2)] &= ~E_; nodes[(2, 2)] &= ~W_
    far = getattr(cls, 'every', 2) > 2; P1 = {(0, 0), (3, 0), (0, 2), (3, 2), (1, 2), (2, 2)}
    for (i, j), m in nodes.items():
        x, y = X0 + 8 + i * 16, Y0 + 8 + j * 16
        for b in bits(m): cls.run(v, Run(x, y, b, (i, j) in P1 and not far, 3 + i * 5 + j * 7))
    for (i, j) in P1: cls.post(v, X0 + 8 + i * 16, Y0 + 8 + j * 16, nodes[(i, j)], 3 + i + j * 3)
    a, b = {'meadow': (('wood', 3), ('bark', 3)), 'desert': (('wood', 3), ('wood_dark', 3)), 'barrens': (BONE, ('leather', 3)), 'volcanic': (('iron', 3), ('iron', 4)), 'crystal': (('brass', 3), ('slate', 3)), 'swamp': (('reed', 3), ('bark_dark', 3)), 'fungal': (('clay', 3), ('fur_cream', 3)), 'coast': (('bark_pale', 3), ('straw', 3))}.get(z, (('wood', 3), ('wood_dark', 3)))
    gx0, gx1, gy = X0 + 27, X0 + 37, Y0 + 40                                 # the gate of it, shut
    for zz in (3, 7, 11): v.box(gx0, gy, zz, gx1, gy + 1.6, zz + 2, a)
    v.rod((gx0, gy + 2, 3), (gx1, gy + 2, 12), .8, lt(b), shaded=False)
    out, ox, oy = draw(v); al = out[..., 3] > 0; ys, xs = np.nonzero(al); y0, x0 = ys.min(), xs.min()
    return Image.fromarray(out[y0:ys.max() + 1, x0:xs.max() + 1], 'RGBA'), int(x0 - PAD - X0 - 16), int(y0 - PAD - v.H - Y0 - 32)      # from the tile it is set down on: the second from the left, at the front


# ==================================================================== which pieces there are
LOOKS = 4                                                                    # so many looks for a straight stretch
ORTH = [0, N_, E_, S_, W_, N_ | S_, E_ | W_, N_ | E_, E_ | S_, S_ | W_, N_ | W_, N_ | E_ | S_, E_ | S_ | W_, N_ | S_ | W_, N_ | E_ | W_, N_ | E_ | S_ | W_]
SLANT = [NE, SE, SW, NW, NE | SW, SE | NW, E_ | SW, E_ | NW, W_ | SE, W_ | NE, N_ | SE, N_ | SW, S_ | NE, S_ | NW]
def fence_set(z, kinds=None, masks=None):
    """{name: (picture, dx, dy)}: name is <arms>:<post><variant>, and g1 / g2 for the two sides of a gate."""
    out = {}
    for m in masks or ORTH + SLANT:
        straight = m in (N_ | S_, E_ | W_, NE | SW, SE | NW)
        for post in ((1, 0) if straight else (1,)):
            for k in range(LOOKS if m in (N_ | S_, E_ | W_) else 1): out['%d:%d%d' % (m, post, k)] = fence_piece(z, m, bool(post), 1 + k * 1 + (m % 7) * 3, kinds=kinds)
    if kinds is not None and kinds is not FENCE: return out
    for m in (N_, E_, S_, W_): out['%d:g1' % m] = fence_piece(z, m, True, 5, 1); out['%d:g2' % m] = fence_piece(z, m, True, 5, 2)
    return out


# ==================================================================== laying them as the game does (Fences.arms, Fences.piece), to look at
def arms_of(cells, t):
    x, y = t; orth = lambda q: sum((q[0] + dx, q[1] + dy) in cells for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))); m = 0
    for b, (dx, dy) in DIR.items():
        if (x + dx, y + dy) not in cells: continue
        if dx and dy and ((x + dx, y) in cells or (x, y + dy) in cells or orth(t) > 1 or orth((x + dx, y + dy)) > 1): continue
        m |= b
    return m
def pick(cells, t, S, every=2):
    m = arms_of(cells, t); x, y = t
    if m in (N_, E_, S_, W_) and '1:g1' in S:
        dx, dy = DIR[OPP[m]]
        for k in (2, 3):
            if (x + dx * k, y + dy * k) in cells and all((x + dx * j, y + dy * j) not in cells for j in range(1, k)) and arms_of(cells, (x + dx * k, y + dy * k)) == OPP[m]: return '%d:g%d' % (m, 2 if m in (W_, N_) else 1)
    if m in (N_ | S_, E_ | W_, NE | SW, SE | NW):
        b = {N_ | S_: N_, E_ | W_: W_, NE | SW: NE, SE | NW: NW}[m]; dx, dy = DIR[b]; n = 1
        while n < 64 and arms_of(cells, (x + dx * n, y + dy * n)) == m: n += 1
        v = int(rnd(x, y, 7) * LOOKS) if m in (N_ | S_, E_ | W_) else 0; return '%d:%d%d' % (m, 1 if n % every == 0 else 0, v)
    k = '%d:10' % m
    if k in S: return k
    q = m & (N_ | E_ | S_ | W_); return '%d:10' % q if '%d:10' % q in S else '0:10'

SAMPLE = ["  fff fffff   f ", " F         F  ff", " F         F  F ", " F         F  F ", " F          f F ", "              F ", " F         F ff ", " F         F    ", "  fffff fff  ff ", "               F"]
def sample(z, S, scale=3, bg=(96, 140, 84), kinds=None):
    cells = {(x, y) for y, r in enumerate(SAMPLE) for x, ch in enumerate(r) if ch in 'fF'}; W = Image.new('RGBA', (16 * 17, 16 * 13), bg + (255,))
    for (x, y) in sorted(cells, key=lambda t: (t[1], t[0])):
        p = S[pick(cells, (x, y), S, getattr((kinds or FENCE)[z][0], 'every', 2))]
        if p: W.alpha_composite(p[0], (max(0, x * 16 + 8 + p[1]), max(0, y * 16 + 30 + p[2])))
    return W


def field_gate(up):
    """The gate of a field: two posts and five bars; up: for a hedge that runs up the screen, seen nearly end on and standing a little open."""
    v = V(4, 4, 30); a, b = ('wood_light', 3), ('wood', 3)
    if not up:
        for x in (17, 47): v.box(x - 1.6, 30.4, 0, x + 1.6, 33.6, 17, b); v.box(x - 1.6, 30.4, 16, x + 1.6, 33.6, 17, lt(b))
        for z in (3, 6.4, 9.8, 13): v.box(19, 31.4, z, 45, 32.8, z + 1.8, a)
        v.rod((20, 33, 3.6), (44, 33, 14), .8, lt(a), shaded=False); v.box(31, 31, 3, 33, 33.2, 15, a)
    else:
        for y in (17, 47): v.box(30.4, y - 1.6, 0, 33.6, y + 1.6, 17, b); v.box(30.4, y - 1.6, 16, 33.6, y + 1.6, 17, lt(b))
        for z in (3, 6.4, 9.8, 13): v.rod((32, 19, z), (41, 41, z), .95, a, shaded=False)
        v.rod((32.4, 20, 3.6), (41, 40, 14), .8, lt(a), shaded=False); v.rod((41, 41, 2), (41, 41, 15), 1.2, a, shaded=False)
    out, ox, oy = draw(v); al = out[..., 3] > 0; ys, xs = np.nonzero(al); y0, x0 = ys.min(), xs.min(); return Image.fromarray(out[y0:ys.max() + 1, x0:xs.max() + 1], 'RGBA'), int(x0 - PAD - 24), int(y0 - PAD - v.H - 24)


LAMP = {'coast': 'candle', 'volcanic': 'torch', 'crystal': 'crystal', 'fungal': 'glowshroom', 'swamp': 'glowshroom', 'tundra': 'candle', 'autumn': 'candle', 'forest': 'candle'}      # what a gate gives off after dark (Lighting.KINDS)
GLOWS = set()
for _r in ('light_warm', 'fire', 'magic_teal', 'magic_green', 'crystal_blue', 'crystal_pink', 'crystal_violet', 'lava', 'ember'): GLOWS |= {tuple(c) for c in RAMPS[_r][1:]}
def lamps(im, z, far=10):
    """Where a gate's picture glows: the middle of each lamp, flame or crystal on it, from the picture's corner."""
    if z not in LAMP: return []
    from scipy import ndimage
    a = np.array(im); m = np.zeros(a.shape[:2], bool)
    for c in GLOWS: m |= (a[..., 3] == 255) & (a[..., 0] == c[0]) & (a[..., 1] == c[1]) & (a[..., 2] == c[2])
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2)); out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(m & (lab == i))
        if len(xs) < 7: continue
        p = (int(xs.mean()), int(ys.mean()))
        if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > far for q in out): out.append(p)
    return out[:4]

def everything():
    """All of it: {set: {piece: (picture, dx, dy)}}."""
    out = {}; line = {}
    for z in FENCE: out['f:' + z] = fence_set(z); line['f:' + z] = getattr(FENCE[z][0], 'every', 2)
    for z in WALL: out['w:' + z] = fence_set(z, WALL); line['w:' + z] = getattr(WALL[z][0], 'every', 2)
    M = ORTH + SLANT + [SE | SW, NE | NW, NE | SE, SW | NW, SE | SW | NW, N_ | SE | SW, NE | SE | NW, NE | S_ | NW, NE | SE | SW, NE | SW | NW]
    H0 = fence_set('h', HEDGE, M)
    for lk in range(3): out['h:%d' % lk] = {k: (flowers(p[0], lk, i), p[1], p[2]) for i, (k, p) in enumerate(H0.items()) if p and not (k.split(':')[1][0] == '1' and int(k.split(':')[0]) in (N_ | S_, E_ | W_))}; line['h:%d' % lk] = 99
    out['d'] = {'ew': field_gate(False), 'ns': field_gate(True)}
    out['s'] = {'%s:%d' % (z, i): spike_piece(z, i + 1) for z in SPIKE for i in range(3)}; out['g'] = {z: gate_piece(z) for z in GATE}; out['p'] = {z: pen_piece(z) for z in PENS}
    pts = [t for t in camp_ring()]
    ks = sorted({tuple(ring_ways(pts, t)) for t in pts} - {()})
    for z in STAB: out['r:' + z] = {';'.join('%d,%d' % w for w in k) + ':%d' % p: ring_piece(z, k, bool(p), 3 + i * 2 + p) for i, k in enumerate(ks) for p in (0, 1)}
    return out, line
def camp_ring():
    """The ring as IslePlan._camp sets it down."""
    r = lambda q: int(math.floor(abs(q) + .5)) * (1 if q >= 0 else -1); pts = []; last = (-99, -99); taken = set()
    for i in range(96):
        a = TAU * i / 96; q = (r(math.cos(a) * 12), r(math.sin(a) * 9))
        if abs(math.remainder(a - math.pi / 2, TAU)) < .26 or (q[1] <= -7 and abs(q[0]) <= 4): continue
        if q[1] == last[1] and abs(q[0] - last[0]) < 2: continue
        if q in taken: continue
        pts.append(q); last = q; taken |= {q, (q[0] + 1, q[1])}
    return pts
def install():
    sets, line = everything(); flat = {k + '|' + n: p for k, S in sets.items() for n, p in S.items() if p}; at, h = pack({k: p[0] for k, p in flat.items()}, 1024)
    W = Image.new('RGBA', (1024, h + 1)); D = {}
    for k, (im, dx, dy) in flat.items():
        x, y = at[k]; W.paste(im, (x, y)); st, n = k.split('|'); D.setdefault(st, {})[n] = [x, y, im.width, im.height, dx, dy]
    lights = {}
    for k, (im, dx, dy) in flat.items():
        st, n = k.split('|'); z = n if st == 'g' else st[2:]
        if st == 'g' or (st.startswith('f:') and n.endswith(('g1', 'g2'))):
            L = lamps(im, z)
            if L: lights[k] = [LAMP[z]] + [q for p in L for q in p]
    W.save(P('assets/world/fences.png')); json.dump({'note': 'written by art_src/art280_fences.py; read by src/fences.gd', 'every': line, 'looks': LOOKS, 'lights': lights, 'sets': D}, open(P('data/fences.json'), 'w'), separators=(',', ':')); print('fences.png', W.size, len(flat), 'pieces in', len(D), 'sets,', len(lights), 'with lights')


GROUND = {'meadow': (90, 142, 69), 'town': (90, 142, 69), 'forest': (52, 104, 66), 'autumn': (140, 128, 68), 'coast': (228, 201, 156), 'swamp': (87, 99, 60), 'fungal': (63, 106, 104), 'steppe': (162, 152, 88), 'desert': (208, 156, 96), 'barrens': (154, 92, 66), 'volcanic': (61, 54, 63), 'crystal': (110, 95, 158), 'tundra': (222, 233, 244)}
if __name__ == '__main__':
    import time
    if len(sys.argv) > 2 and sys.argv[1] == 'look' and sys.argv[2] in ('spikes', 'gates', 'pens', 'ring', 'hedge'):
        k = sys.argv[2]; zs = sys.argv[3:] or list(WALL); it = []
        if k == 'spikes': it = [(z, spike_piece(z, i)[0]) for z in zs for i in (1, 2, 3)]
        if k == 'gates': it = [(z, gate_piece(z)[0]) for z in zs]
        if k == 'pens': it = [(z, pen_piece(z)[0]) for z in zs]
        if k in ('spikes', 'gates', 'pens'): sheet(it, '/tmp/yards/art/%s.png' % k, 3, 6)
        if k == 'ring':
            ims = []
            for z in (sys.argv[3:] or list(STAB)):
                pts = []; last = (-99, -99)
                for i in range(96):
                    a = TAU * i / 96; q = (math.floor(math.cos(a) * 12 + .5), math.floor(math.sin(a) * 9 + .5))
                    if abs(math.remainder(a - math.pi / 2, TAU)) < .26 or (q[1] <= -7 and abs(q[0]) <= 4) or (q[1] == last[1] and abs(q[0] - last[0]) < 2): continue
                    if q in pts or (q[0] + 1, q[1]) in pts or (q[0] - 1, q[1]) in pts: continue
                    pts.append(q); last = q
                W = Image.new('RGBA', (16 * 30, 16 * 25), GROUND[z] + (255,))
                for t in sorted(pts, key=lambda t: (t[1], t[0])):
                    w = ring_ways(pts, t); p = ring_piece(z, w, t[1] % 3 == 0, abs(t[0] * 7 + t[1] * 3) % 11) if w else spike_piece(z, 1)
                    if p[0] is not None: W.alpha_composite(p[0], (max(0, (t[0] + 14) * 16 + p[1]), max(0, (t[1] + 12) * 16 + p[2])))
                ims.append(W)
            W = Image.new('RGB', (ims[0].width * 2, ims[0].height * ((len(ims) + 1) // 2))); [W.paste(im.convert('RGB'), (i % 2 * im.width, i // 2 * im.height)) for i, im in enumerate(ims)]; W.resize((W.width * 2, W.height * 2), 0).save('/tmp/yards/art/ring.png')
        if k == 'hedge':
            ims = []
            S0 = fence_set('h', HEDGE)
            for lk in (0, 1, 2): S = {k: (flowers(p[0], lk, i), p[1], p[2]) for i, (k, p) in enumerate(S0.items())}; ims.append(sample('h', S, bg=GROUND['meadow'], kinds=HEDGE))
            W = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); [W.paste(im.convert('RGB'), (i * im.width, 0)) for i, im in enumerate(ims)]; W.resize((W.width * 3, W.height * 3), 0).save('/tmp/yards/art/hedge.png')
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'look':
        wl = 'walls' in sys.argv; K = WALL if wl else FENCE; zs = [z for z in sys.argv[2:] if z != 'walls'] or list(K); t0 = time.time(); ims = []
        for z in zs: S = fence_set(z, K); ims.append(sample(z, S, bg=GROUND[z], kinds=K)); print(z, round(time.time() - t0, 1), 's', len(S))
        cols = 3 if len(ims) > 2 else len(ims); w, h = ims[0].size; W = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims): W.paste(im.convert('RGB'), (i % cols * w, i // cols * h))
        s = 3 if len(ims) > 1 else 5; W = W.resize((W.width * s, W.height * s), Image.NEAREST); W.save('/tmp/yards/art/fences.png'); print(W.size)
    else: install()
