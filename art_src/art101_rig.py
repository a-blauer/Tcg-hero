"""1.0 bosses: the parts every redrawn boss is built from (art101_*.py), on top of art101_kit.

  - forms: each boss names its materials (hide, dark, accent, glow ...) for its common form; its other four forms (Wildmark, Pale,
    Dusk, Frost, Storm, Ember, Bloom, Gilded: the names in data/creatures.json) take theirs from one table here, so the same name looks
    alike on every boss;
  - blades and horns (two facets, the lit one bright, a lit edge), fangs, glowing eyes in a dark socket, plate seams, a lit top edge;
  - a standard command line: `python3 art101_x.py` previews the common form, `--install` checks and writes all five."""
import math, sys
import numpy as np
from scipy import ndimage
from art101_kit import Canvas, R, shift, chaikin, install, check, sheet_preview

TOOTH = R(['coal:2', 'salt:0', 'salt:1', 'salt:2', 'salt:4'])
MOUTH = R(['ink:0', 'ink:1', 'ember:0', 'ember:1'])

# ---- the forms: ramps by role for each form name (dark to light; the first step is the outline's colour)
VAR = {
    'Wildmark': dict(main=['ink:0', 'leaf_dark:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf_dark:3', 'leaf_dark:4', 'leaf_dark:6'],
                     dark=['ink:0', 'bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark_dark:3', 'bark_dark:4'],
                     accent=['ink:0', 'leaf:1', 'leaf:2', 'leaf:3', 'leaf:5', 'leaf:6'],
                     glow=['leaf:1', 'magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4']),
    'Pale': dict(main=['ink:2', 'neutral:2', 'neutral:3', 'neutral:4', 'neutral:5', 'neutral:6', 'neutral:7'],
                 dark=['ink:1', 'slate:0', 'slate:1', 'slate:2', 'slate:3', 'slate:4'],
                 accent=['ink:1', 'salt:0', 'salt:1', 'salt:2', 'salt:3', 'salt:4'],
                 glow=['water_teal:1', 'magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:3', 'magic_teal:4']),
    'Dusk': dict(main=['ink:0', 'obsidian:1', 'cloth_navy:0', 'cloth_navy:1', 'cloth_navy:2', 'cloth_navy:3', 'cloth_navy:4'],
                 dark=['ink:0', 'obsidian:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'obsidian:4'],
                 accent=['ink:0', 'cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2', 'cloth_purple:3', 'cloth_purple:4'],
                 glow=['cloth_purple:0', 'magic_violet:0', 'magic_violet:1', 'magic_violet:2', 'magic_violet:3', 'magic_violet:4']),
    'Frost': dict(main=['ink:1', 'slate:1', 'mithril:0', 'mithril:1', 'mithril:2', 'mithril:3', 'mithril:5'],
                  dark=['ink:1', 'slate:0', 'slate:1', 'slate:2', 'slate:3', 'slate:4'],
                  accent=['ink:1', 'ice:0', 'ice:1', 'ice:2', 'ice:3', 'ice:4'],
                  glow=['cloth_navy:1', 'magic_blue:0', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4']),
    'Storm': dict(main=['ink:1', 'slate:0', 'slate:1', 'slate:2', 'slate:3', 'slate:4', 'slate:5'],
                  dark=['ink:0', 'cloth_navy:0', 'cloth_navy:1', 'cloth_navy:2', 'cloth_navy:3', 'cloth_navy:4'],
                  accent=['ink:0', 'crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4'],
                  glow=['cloth_navy:1', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4', 'foam:2']),
    'Ember': dict(main=['ink:0', 'barrens:0', 'barrens:1', 'barrens:2', 'barrens:3', 'barrens:4', 'barrens:6'],
                  dark=['ink:0', 'basalt:1', 'basalt:2', 'basalt:3', 'basalt:4', 'basalt:5'],
                  accent=['ink:0', 'rust:0', 'rust:1', 'rust:2', 'rust:3', 'rust:4'],
                  glow=['ember:0', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5']),
    'Bloom': dict(main=['ink:0', 'leaf_blossom:0', 'leaf_blossom:1', 'leaf_blossom:2', 'leaf_blossom:3', 'leaf_blossom:4', 'leaf_blossom:6'],
                  dark=['ink:0', 'leaf_dark:0', 'leaf_dark:1', 'leaf_dark:2', 'leaf_dark:3', 'leaf_dark:4'],
                  accent=['ink:0', 'petal_yellow:0', 'petal_yellow:1', 'petal_yellow:2', 'petal_yellow:3', 'petal_yellow:4'],
                  glow=['magic_pink:0', 'magic_pink:1', 'magic_pink:2', 'magic_pink:3', 'magic_pink:4', 'foam:2']),
    'Gilded': dict(main=['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5'],
                   dark=['ink:1', 'brass:0', 'brass:1', 'brass:2', 'brass:3', 'brass:4'],
                   accent=['ink:1', 'steel:0', 'steel:1', 'steel:2', 'steel:4', 'steel:5'],
                   glow=['magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4', 'petal_white:4']),
}


def forms(common, names, roles=None):
    """The five forms: common as given (role -> ramp spec), then each named form with its roles from VAR. roles maps a boss's own
    material names to VAR's roles (e.g. {'hide': 'main', 'shell': 'dark'}); materials not named keep the common ramp."""
    roles = roles or {}
    out = [{k: R(v) if isinstance(v, list) else v for k, v in common.items()}]
    out[0]['name'] = 'common'
    for n in names[1:]:
        fm = dict(out[0]); fm['name'] = n
        for mat, role in roles.items():
            if role in VAR[n]: fm[mat] = R(VAR[n][role])
        out.append(fm)
    return out


def rot(o, a):
    ca, sa = math.cos(a), math.sin(a); return (o[0] * ca + o[1] * sa, -o[0] * sa + o[1] * ca)


def add(p, q): return (p[0] + q[0], p[1] + q[1])


def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def ik(a, b, l1, l2, fwd=1):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, math.hypot(dx, dy)); d2 = min(d, l1 + l2 - 0.5)
    ang = math.atan2(dy, dx); c = (l1 * l1 + d2 * d2 - l2 * l2) / (2 * l1 * d2); bb = math.acos(max(-1, min(1, c)))
    k = ang - bb * fwd; return (a[0] + l1 * math.cos(k), a[1] + l1 * math.sin(k))


def blade(C, ramp, base, tip, w, far=False, glint=True):
    """A blade, horn, claw or spike: the face toward the light bright, the other dark, a lit edge near its point."""
    (bx, by), (tx, ty) = base, tip
    nx, ny = -(ty - by), tx - bx; L = max(1e-3, math.hypot(nx, ny)); nx, ny = nx / L * w, ny / L * w
    A = C.tri((bx - nx, by - ny), (bx, by), (tx, ty)); B = C.tri((bx, by), (bx + nx, by + ny), (tx, ty))
    lit, dark = (A, B) if (-nx - ny) > 0 else (B, A)
    n = len(ramp)
    C.paint(dark, ramp, v=0.2, steps=[1, 2] if not far else [1, 1], mix=0.0)
    C.paint(lit, ramp, v=0.5, steps=[n - 3, n - 2] if not far else [2, 2], mix=0.0, edge=False)
    if glint: C.set(C.cap(lerp(base, tip, 0.6), tip, 0.5) & (A | B), n - 1 if not far else 3)
    return A | B


def fang(C, base, tip, w):
    (bx, by), (tx, ty) = base, tip
    nx, ny = -(ty - by), tx - bx; L = max(1e-3, math.hypot(nx, ny)); nx, ny = nx / L * w, ny / L * w
    m = C.tri((bx - nx, by - ny), (bx + nx, by + ny), (tx, ty))
    C.paint(m, TOOTH, v=0.5, steps=[2, 3], mix=0.0, edge=True, line=1, cast=False)
    C.set(m & (C.xx < (bx + tx) / 2 + 0.2), 3, TOOTH)
    return m


def eye(C, glow, cx, cy, rx, ry, ang=0.0, sock=None, sock_step=0, hot=None, shut=False, socket=1.6):
    """A glowing eye: a dark socket, the eye in the glow's bright steps, a white-hot heart."""
    n = len(glow)
    sk = C.ell(cx, cy, rx + socket, ry + socket * 0.8, ang) & C.op
    if sock is not None: C.set(sk, sock_step, sock)
    else: C.step(sk, -9)
    if shut:
        C.flat(C.cap((cx - rx, cy), (cx + rx, cy + 0.6), 0.55) & sk, glow, 1, glow=True); return sk
    e = C.ell(cx, cy, rx, ry, ang)
    C.flat(e, glow, n - 3, glow=True); C.flat(e & ~shift(e, -1, 0), glow, n - 4, glow=True)
    C.flat(C.ell(cx - rx * 0.15, cy - ry * 0.1, max(0.7, rx * 0.45), max(0.6, ry * 0.45), ang) & e, glow, n - 1 if hot is None else hot, glow=True)
    return sk


def seams(C, mask, ramp, period=12.0, ang=0.0, wob=0.12, amp=2.5, depth=-1, lit=0, origin=(0, 0)):
    """Plates: a dark seam every period px across mask (along the angle ang), each plate's top edge a step lighter if lit."""
    lx = C.xx - origin[0]; ly = C.yy - origin[1]
    u = lx * math.cos(ang) - ly * math.sin(ang); v = lx * math.sin(ang) + ly * math.cos(ang)
    b = np.mod(u + amp * np.sin(v * wob), period)
    s = mask & (b < 1.0); C.step(s, depth, ramp, lo=0)
    if lit: C.step(mask & (b >= 1.0) & (b < 2.0), lit, ramp, hi=len(ramp) - 2)
    return s


def top_light(C, ramps, n=1):
    op = C.op.copy(); top1 = op & ~shift(op, 1, 0) & ~C.glow
    for r in ramps: C.step(top1, n, r, hi=len(r) - 2)


def main(sid, frames_fn, FORMS, S=144, order=(0, 2, 6, 9, 7, 10, 8, 11, 13)):
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    fs = FORMS if not only else [FORMS[only[0]]]
    if '--install' not in sys.argv and not only: fs = FORMS[:1]
    rows = [frames_fn(fm) for fm in fs]
    sheet_preview(rows[:1], '/tmp/r3/%s_row.png' % sid, 2, order=list(order))
    if len(rows) == 5:
        ok = check(sid, rows, S); sheet_preview(rows, '/tmp/r3/%s_all.png' % sid, 1)
        if ok: install(sid, rows, S); print('installed', sid)
        print('ok' if ok else 'PROBLEMS')
    else:
        import numpy as np_
        for i, im in enumerate(rows[0]):
            a = np_.array(im)[..., 3] > 0; ys, xs = np_.nonzero(a)
            bad = xs.min() < 1 or xs.max() > S - 2 or ys.min() < 1
            low = ys.max()
            if bad or (i == 0 and low not in (S - 3, S - 2)): print('  frame', i, 'x', xs.min(), xs.max(), 'y', ys.min(), low)


def quad_leg(C, ramp, top, foot, front, r=(6.0, 4.5, 3.2), far=False, steps=None, hoof=None, lift=0.0):
    """A long leg: front legs bend at a knee under the shoulder, hind legs at a hock behind; a hoof (or paw) at the foot."""
    fx, fy = foot[0], foot[1] - lift
    if front:
        j1 = add(top, (-3, (fy - top[1]) * 0.38)); j2 = (fx + 1 - lift * 0.3, fy - (fy - top[1]) * 0.3)
    else:
        j1 = add(top, (7, (fy - top[1]) * 0.35)); j2 = (fx - 6, fy - (fy - top[1]) * 0.32)
    m = C.limb([top, j1, j2, (fx, fy)], [r[0], r[1], r[2], r[2] * 0.9]) & (C.yy < C.S - 3)
    C.paint(m, ramp, steps=steps or ([1, 1, 2] if far else [1, 2, 3]), mix=0.3)
    if hoof is not None:
        h = C.blob([(fx - 3.5, fy + 2.5), (fx - 3, fy - 2), (fx + 3, fy - 2), (fx + 4.5, fy + 2.5)], 0) & (C.yy < C.S - 3)
        C.paint(h, hoof, steps=[1, 2], mix=0.0)
    return m, j1, j2
