"""1.0: THE SLIME KING, third try (144 px frames).

Not a jelly bean with a face: a hill of acid ooze that has eaten every hero sent against it. It hunches forward over its own front,
heavy and lopsided, its weight spilling onto the ground in a thick lip, two lumps of it pressed out in front like fists. Across its
front is a maw a third as wide as it is, rimmed with what is left of the things it ate: broken bones set in the gel as teeth. Over it,
four small eyes glow like coals in the dark of the gel, two large, two small, no whites, no brows. The swords and spears of those who
tried are still stuck in its back, half sunk, and through the gel you can see the skull and ribs of the last knight, and the gold.
On its head sits the crown, heavy, spiked and black-gold, sunk to its band and tipped back, the gel running over it.

Read at game zoom it is a dark green mass with a bright acid top edge, a black mouth full of pale teeth, and four points of light.

Frames (the game's): 0-1 idle; 2-5 creeping; 6 gathering itself; 9 reared back; 7 the strike, towering, the maw wide; 10 the splat;
8 hurt, eyes shut; 11-12 coming toward you; 13-14 going away."""
import math, sys
import numpy as np
from scipy import ndimage
from art101_kit import Canvas, R, shift, chaikin, install, check, sheet_preview

S = 144; G = 141.0; CX = 70.0

FORMS = [
    dict(name='common',
         gel=R(['ink:0', 'water_swamp:0', 'leaf:0', 'leaf:1', 'magic_green:0', 'magic_green:1', 'magic_green:2', 'magic_green:3', 'magic_green:4']),
         eye=R(['ember:1', 'gold:3', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']), crown=R(['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5']),
         gem=R(['magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:4'])),
    dict(name='Wildmark',
         gel=R(['ink:0', 'water:0', 'water:1', 'water:2', 'water:3', 'water:4', 'water:5', 'water:7', 'foam:1']),
         eye=R(['ember:1', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4']), crown=R(['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5']),
         gem=R(['leaf:0', 'leaf:2', 'leaf:4', 'leaf:6'])),
    dict(name='Dusk',
         gel=R(['obsidian:0', 'obsidian:1', 'cloth_purple:0', 'cloth_purple:1', 'magic_violet:0', 'magic_violet:1', 'magic_violet:2', 'magic_violet:3', 'magic_violet:4']),
         eye=R(['ember:1', 'gold:3', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']), crown=R(['ink:0', 'coal:1', 'coal:2', 'silver:0', 'silver:1', 'silver:2', 'silver:4']),
         gem=R(['magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:4'])),
    dict(name='Frost',
         gel=R(['ink:1', 'slate:1', 'mithril:0', 'mithril:1', 'mithril:2', 'mithril:3', 'mithril:4', 'mithril:5', 'foam:2']),
         eye=R(['cloth_navy:1', 'magic_blue:1', 'magic_blue:2', 'magic_blue:3', 'magic_blue:4']), crown=R(['ink:1', 'slate:1', 'slate:2', 'silver:1', 'silver:2', 'silver:3', 'silver:4']),
         gem=R(['crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:4'])),
    dict(name='Gilded',
         gel=R(['ink:1', 'bark:0', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5', 'magic_gold:4']),
         eye=R(['ember:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4']), crown=R(['ink:1', 'coal:2', 'steel:0', 'steel:1', 'steel:2', 'steel:4', 'steel:5']),
         gem=R(['magic_teal:0', 'magic_teal:1', 'magic_teal:2', 'magic_teal:4'])),
]
BONE = R(['coal:2', 'salt:0', 'salt:1', 'salt:2', 'salt:4'])
STEEL = R(['ink:1', 'steel:0', 'steel:1', 'steel:2', 'steel:3', 'steel:5'])
WOOD = R(['ink:1', 'wood_dark:1', 'wood_dark:2', 'wood:2', 'wood:3'])
MOUTH = R(['ink:0', 'ink:1', 'shadow:1', 'ink:2'])


def body_pts(w, h, l, view):
    """The outline of the mass, from its back foot round over its head to its front foot (x forward)."""
    if view == 'side':
        return [(CX - w - 4, G), (CX - w - 1, G - 7), (CX - w + 1, G - h * 0.30), (CX - w * 0.80 + l * 0.3, G - h * 0.60),
                (CX - w * 0.48 + l * 0.6, G - h * 0.86), (CX - w * 0.08 + l, G - h * 0.99), (CX + w * 0.36 + l, G - h * 0.94),
                (CX + w * 0.68 + l * 0.85, G - h * 0.76), (CX + w * 0.86 + l * 0.6, G - h * 0.54), (CX + w * 0.93 + l * 0.35, G - h * 0.32),
                (CX + w * 0.97, G - h * 0.13), (CX + w + 5, G)]
    return [(CX - w - 4, G), (CX - w - 1, G - 7), (CX - w + 1, G - h * 0.32), (CX - w * 0.84, G - h * 0.62), (CX - w * 0.55, G - h * 0.88),
            (CX - w * 0.14, G - h), (CX + w * 0.14, G - h), (CX + w * 0.55, G - h * 0.88), (CX + w * 0.84, G - h * 0.62),
            (CX + w - 1, G - h * 0.32), (CX + w + 1, G - 7), (CX + w + 4, G)]


def bone_tooth(C, base, tip, wd):
    """A shard of bone: lit on its left face, shaded on its right, a dark edge where it sits in the gel."""
    (bx, by), (tx, ty) = base, tip
    nx, ny = (ty - by), -(tx - bx); L = max(1e-3, math.hypot(nx, ny)); nx, ny = nx / L * wd, ny / L * wd
    m = C.poly([(bx - nx, by - ny), (bx + nx, by + ny), (tx, ty)])
    left = m & (C.xx < (bx + tx) / 2 + (C.yy - (by + ty) / 2) * (tx - bx) / max(1e-3, (ty - by)) * 0.0 + 0.0)
    C.paint(m, BONE, v=0.4, steps=[1, 2], line=None, cast=False, edge=False)
    lit = m & (C.xx < np.minimum(bx, tx) + abs(tx - bx) * 0.5 + 0.6)
    C.set(lit, 2, BONE); C.set(m & (C.yy > ty - 1.5) & (C.yy < ty + 1.5) & lit, 3, BONE) if ty < by else C.set(m & (C.yy < ty + 1.5) & lit, 3, BONE); C.set(m & ~shift(m, 0, -1), 1, BONE)
    return m


def draw(fm, w=50, h=84, l=0.0, o=0.25, eyes='open', view='side', tilt=-0.22, sink=6, splat=False, wob=0.0, air=None, pre=None):
    """air: a function (w, h, l) -> the outline of the body off the ground, closed below (art232_king.py); it has no fists and no foot line.
    pre: a function (C) -> more of the body: arms of gel, drops, the splash it lands in."""
    C = Canvas(S); GEL = fm['gel']; nG = len(GEL)
    side = view == 'side'
    pts = air(w, h, l) if air else body_pts(w, h, l, view)
    body = C.blob(pts, 3) & (C.yy < G)
    if pre: body |= pre(C) & (C.yy < G)
    # lumps: the fists of gel pressed out in front and behind, a hump on its back, ripples down its side
    if air: pass
    elif side:
        body |= C.ell(CX + w * 0.86, G - 5, 13, 7.5) & (C.yy < G)
        body |= C.ell(CX - w * 0.88, G - 4, 10, 6) & (C.yy < G)
        body |= C.ell(CX - w * 0.42 + l * 0.6, G - h * 0.80, w * 0.34, h * 0.16, -0.5 if h > w * 0.7 else -0.1)
    else:
        for sx in (-1, 1): body |= C.ell(CX + sx * w * 0.80, G - 5, 13, 7.5) & (C.yy < G)
    if splat:
        body |= C.ell(CX, G - 3, w + 7, 4) & (C.yy < G)
    # the mouth: where it opens the gel is pushed up over it and the jaw sags below it
    mx0 = CX + (w * 0.18 if side else -w * 0.62); mx1 = CX + (w * 1.02 + l * 0.4 if side else w * 0.62)
    my = G - h * (0.40 if side else 0.36); oh = h * (0.05 + 0.30 * o)
    xs = np.clip((C.xx - mx0) / (mx1 - mx0), 0, 1)
    if side:
        c = my + (1 - xs) ** 2 * h * 0.06 - xs * oh * 0.1
        up = c - oh * 0.55 * np.sin(np.pi * np.clip(xs * 0.62, 0, 1)) ** 0.8 - xs * oh * 0.12
        lo = c + oh * 0.45 * np.sin(np.pi * np.clip(xs * 0.62, 0, 1)) ** 0.8 + xs * oh * 0.12
    else:
        c = my + h * 0.07 * (2 * np.abs(xs - 0.5)) ** 2
        up = c - oh * 0.40 * np.sin(np.pi * xs) ** 0.6 + oh * 0.25 * np.exp(-((xs - 0.5) / 0.12) ** 2)
        lo = c + oh * 0.60 * np.sin(np.pi * xs) ** 0.6
    maw = (C.xx > mx0) & (C.xx < mx1) & (C.yy > up) & (C.yy < lo)
    if side and o > 0.45:                                            # the jaw drops past its front: the mass swells round it
        body |= C.ell(CX + w * 0.80 + l * 0.4, my - oh * 0.30, w * 0.28, oh * 0.65) | C.ell(CX + w * 0.84 + l * 0.2, my + oh * 0.45, w * 0.26, oh * 0.5)
    if view == 'back': maw[:] = False
    maw &= body & (ndimage.distance_transform_edt(body) > 3.0 + 3.0 * o)
    C.body_light(body, flat=0.15, top=0.35, k=1.6)
    C.paint(body, GEL, v=C.body ** 1.2, steps=[1, 2, 3, 4], edge=False, cast=False)
    ed = ndimage.distance_transform_edt(body)
    # the dark heart, low and back, and what it swallowed, seen through it as paler shapes
    hx_, hy_ = (CX - w * 0.30 + l * 0.2, G - h * 0.34) if side else (CX, G - h * 0.28)
    core = C.ell(hx_, hy_, w * 0.48, h * 0.20, 0.1) & body & (ed > 4)
    C.step(core, -1, GEL, lo=1)
    if view != 'back':
        sk = (hx_ - w * 0.05, hy_ - 1)
        skull = (C.ell(sk[0], sk[1], 5.5, 4.6, -0.2) | C.ell(sk[0] + 1.5, sk[1] + 3.8, 3.4, 2.0, -0.2)) & core
        C.set(skull, 4, GEL); C.set((C.ell(sk[0] - 1.8, sk[1] + 0.5, 1.4, 1.5) | C.ell(sk[0] + 2.2, sk[1], 1.4, 1.5)) & skull, 1, GEL)
        for i in range(4):                                           # ribs
            rx = sk[0] - 9 - i * 4.0; rib = C.ell(rx, hy_ + 3, 1.0, 5.5, 0.25) & ~C.ell(rx, hy_ + 3, 0.1, 4.0) & core
            C.set(rib, 3, GEL)
        C.set(C.cap((sk[0] - 22, hy_ + 2), (sk[0] - 6, hy_ + 2.5), 0.8) & core, 3, GEL)
    # light coming through the gel low down at its front edge, the dark line where it meets the ground
    thru = body & (ed > 1.5) & (ed < 5.5) & (C.yy > G - h * 0.45) & (C.xx > CX - (0 if side else w))
    C.step(thru & ~core & ~maw, 2, GEL, hi=6)
    if not air: C.set(body & (C.yy > G - 2), 1, GEL)
    # the wet shine on its top: a broad band along the lit edge, a bright bean on the shoulder, sparks
    lit_edge = body & (ed < 4) & (C.body > 0.62)
    C.step(lit_edge, 1, GEL, hi=5)
    sx_, sy_ = (CX - w * 0.40 + l * 0.6, G - h * 0.74) if side else (CX - w * 0.42, G - h * 0.70)
    bean = C.ell(sx_, sy_, w * 0.16, h * 0.05, -0.75) & body
    C.set(bean, 7, GEL); C.set(C.ell(sx_ - 1.5, sy_ - 0.8, w * 0.08, h * 0.022, -0.75) & body, 8, GEL)
    C.set(C.ell(sx_ + w * 0.24, sy_ - h * 0.13, 1.4, 1.4) & body, 8, GEL)
    C.set(C.ell(CX - w * 0.83, G - h * 0.38, 1.3, 3.2, 0.2) & body, 7, GEL)
    # bubbles rising in it
    rng = np.random.RandomState(5)
    for i in range(6):
        bx = CX + (rng.rand() - 0.5) * w * 1.3; by = G - h * (0.2 + rng.rand() * 0.55) - (wob * 4 + i * 3) % 7; r = 1.0 + rng.rand() * 1.4
        ring = C.ell(bx, by, r + 0.9, r + 0.9) & ~C.ell(bx, by, r - 0.1, r - 0.1) & body & (ed > 3) & ~core
        C.step(ring, 1, GEL, hi=6)
    # the swords and spears stuck in its back
    if side or view == 'back':
        sp = [((CX - w * 0.45 + l * 0.6, G - h * 0.78), -0.85, 34, 'sword'),
              ((CX - w * 0.70 + l * 0.4, G - h * 0.66), -1.05, 34, 'spear')] if side else \
             [((CX - w * 0.40, G - h * 0.70), -0.7, 30, 'sword'), ((CX + w * 0.32, G - h * 0.78), 0.55, 28, 'sword'), ((CX - w * 0.05, G - h * 0.60), -0.15, 40, 'spear')]
        for (bx, by), ang, ln, kind in sp:
            dx, dy = math.sin(ang), -math.cos(ang)                     # pointing out and up from where it went in
            ln = min(ln, (bx - 5) / max(1e-3, -dx) if dx < 0 else (S - 5 - bx) / max(1e-3, dx), (by - 5) / max(1e-3, -dy))
            inn = (bx - dx * 10, by - dy * 10); out = (bx + dx * ln, by + dy * ln)
            if kind == 'sword':
                hilt_at = (bx + dx * (ln - 9), by + dy * (ln - 9))
                blade = C.cap(inn, hilt_at, 1.6, 1.2)
                C.paint(blade & ~body, STEEL, steps=[2, 3, 4], mix=0.0, k=0.6)
                guard = C.cap((hilt_at[0] - dy * 4.5, hilt_at[1] + dx * 4.5), (hilt_at[0] + dy * 4.5, hilt_at[1] - dx * 4.5), 1.1)
                C.paint(guard & ~body, fm['crown'], steps=[2, 3, 4], mix=0.0)
                grip = C.cap(hilt_at, (out[0] - dx * 2, out[1] - dy * 2), 1.2)
                C.paint(grip & ~guard, WOOD, steps=[1, 2, 3], mix=0.0)
                C.paint(C.ell(out[0] - dx * 1.5, out[1] - dy * 1.5, 1.8, 1.8), fm['crown'], steps=[2, 4], mix=0.0)
            else:
                shaft = C.cap(inn, out, 1.1)
                C.paint(shaft & ~body, WOOD, steps=[1, 2, 3], mix=0.0)
                C.paint(C.ell(out[0] - dx * 3, out[1] - dy * 3, 2.0, 2.0) | C.cap((out[0] - dx * 4, out[1] - dy * 4), out, 1.4, 0.3), STEEL, steps=[1, 3, 5], mix=0.0)
                for t_ in (0.55, 0.7):                                # torn rags of a pennant
                    px, py = inn[0] + (out[0] - inn[0]) * t_, inn[1] + (out[1] - inn[1]) * t_
                    if not body[int(np.clip(py, 0, S - 1)), int(np.clip(px, 0, S - 1))]:
                        C.paint(C.tri((px, py), (px + 6, py + 3), (px + 1, py + 6)) & ~shaft, R(['magic_red:0', 'cloth_red:1', 'cloth_red:2']), steps=[0, 1, 2], mix=0.0)
            C.step(body & C.ell(bx, by, 3.0, 2.2) & ~C.op.copy() if False else body & C.ell(bx, by, 3.2, 2.4), -1, GEL, lo=1)
    # the maw: black, its rims lit, bones for teeth top and bottom
    if maw.any():
        C.flat(maw, MOUTH, 0)
        dep = ndimage.distance_transform_edt(maw)
        C.set(maw & (C.yy > (up + lo) / 2 + 1) & (dep > 1.5), 1, MOUTH)
        if o > 0.45: C.set(maw & (dep > 3) & (C.xx < mx0 + (mx1 - mx0) * 0.45) & (C.yy > (up + lo) / 2 - 2), 2, MOUTH)
        lip_up = body & ~maw & shift(maw, -1, 0) | body & ~maw & shift(maw, -2, 0)
        lip_lo = body & ~maw & shift(maw, 1, 0)
        C.set(lip_lo, 5, GEL); C.set(lip_up, 2, GEL)
        lip_lo2 = body & ~maw & shift(maw, 2, 0) & ~lip_lo; C.set(lip_lo2, 4, GEL)
        n = 8 if side else 9
        rngt = np.random.RandomState(11)
        for i in range(n):
            t = 0.12 + 0.82 * i / (n - 1) if side else 0.08 + 0.84 * i / (n - 1)
            x = mx0 + (mx1 - mx0) * t
            if x > mx1 - 3: continue
            iy = int(np.clip(x, 0, S - 1)); col = maw[:, iy]
            if not col.any(): continue
            ys = np.nonzero(col)[0]; top_y, bot_y = ys.min(), ys.max() + 1; gap = bot_y - top_y
            ln = min(gap * 0.55, 3.0 + rngt.rand() * 4 + o * 4); wd = 1.4 + rngt.rand() * 0.9
            if i % 3 != 2 or o < 0.4:
                bone_tooth(C, (x, top_y - 1.0), (x + rngt.rand() * 1.2 - 0.3, top_y + ln), wd)
            if i % 3 != 1:
                ln2 = min(gap * 0.45, 2.5 + rngt.rand() * 3.5 + o * 3)
                bone_tooth(C, (x + 1.5, bot_y + 1.0), (x + 1.0 + rngt.rand(), bot_y - ln2), wd * 0.9)
        if o > 0.45:                                                  # strings of gel across the open maw
            for t in (0.3, 0.62):
                x = mx0 + (mx1 - mx0) * t; iy = int(x); ys = np.nonzero(maw[:, iy])[0]
                if len(ys) > 6:
                    strand = C.cap((x, ys.min() + 2), (x + 1.5, ys.max() - 3), 0.55) & maw
                    C.flat(strand, GEL, 3); C.flat(C.ell(x + 1.5, ys.max() - 3, 1.3, 1.6) & maw, GEL, 4)
    # drool off the lower lip
    if view != 'back':
        for t, ln in ((0.55, 9 + o * 10), (0.80, 6 + o * 6)) if side else ((0.3, 8 + o * 8), (0.7, 11 + o * 8)):
            x = mx0 + (mx1 - mx0) * t; iy = int(x); ys = np.nonzero((body & ~maw)[:, iy] & (np.arange(S) > my))[0]
            if not len(ys): continue
            y0 = ys.min() + 2; y1 = min(G - 2, y0 + ln)
            dr = (C.cap((x, y0), (x, y1), 0.9, 0.6) | C.ell(x, y1, 1.6, 2.0)) & ~body
            C.paint(dr, GEL, steps=[3, 5], mix=0.0, edge=False)
    # the eyes: coals in the dark of the gel
    if view != 'back':
        if side:
            ey = [(CX + w * 0.56 + l * 0.75, G - h * 0.63, 5.6, 3.5, -0.35), (CX + w * 0.28 + l * 0.85, G - h * 0.76, 3.4, 2.4, -0.3),
                  (CX + w * 0.82 + l * 0.6, G - h * 0.58, 2.8, 2.6, -0.4), (CX + w * 0.66 + l * 0.75, G - h * 0.78, 2.2, 1.8, -0.3)]
        else:
            ey = [(CX - w * 0.22, G - h * 0.62, 5.4, 3.4, 0.35), (CX + w * 0.22, G - h * 0.62, 5.4, 3.4, -0.35),
                  (CX - w * 0.47, G - h * 0.71, 3.0, 2.2, 0.3), (CX + w * 0.47, G - h * 0.71, 3.0, 2.2, -0.3)]
        E = fm['eye']
        for (ex, ey_, rx, ry, a) in ey:
            sock = C.ell(ex, ey_ + 0.4, rx + 2.2, ry + 2.0, a) & body
            C.set(sock, 1, GEL)
            if eyes == 'shut':                                           # screwed shut: a dark crease, a pinch of glow at its corner
                C.set(C.cap((ex - rx, ey_ - 0.5), (ex + rx, ey_ + 1.5), 0.6) & sock, 0, GEL)
                C.set(sock & ~shift(sock, 1, 0), 2, GEL); continue
            C.set(C.ell(ex, ey_ + 0.4, rx + 1.0, ry + 1.0, a) & body, 0, GEL)
            ry2 = ry * (0.55 if eyes == 'narrow' else 1.0)
            eye = C.ell(ex, ey_ + (ry - ry2) * 0.5, rx, ry2, a) & (C.yy > ey_ - ry2 + 0.9 + math.tan(a) * (C.xx - ex) * 0.0)
            brow = C.yy < ey_ - ry2 * 0.2 + (C.xx - ex) * (0.45 if (not side and ex < CX) else -0.45 if not side else 0.42)
            eye &= ~brow | (C.yy > ey_)
            C.flat(eye, E, 2, glow=True)
            C.flat(eye & ~shift(eye, -1, 0), E, 1, glow=True)
            C.flat(C.ell(ex - rx * 0.15, ey_ + 0.3, rx * 0.45, ry2 * 0.45) & eye, E, 4, glow=True)
            C.set(body & ~eye & ~sock & C.ell(ex, ey_, rx + 3.5, ry + 3.0, a) & (C.yy < ey_ - ry - 0.5), 5, GEL)   # the ridge over it
    # the crown, heavy and spiked, sunk to its band and tipped back, the gel running over it
    top = G - h * (0.99 if side else 1.0)
    ccx = CX - w * 0.08 + l if side else CX
    cw, cb = (15.0, 9.0) if side else (18.0, 9.0)
    ca, sa = math.cos(tilt), math.sin(tilt)
    cy0 = top + sink
    P = lambda dx, dy: (ccx + dx * ca - dy * sa, cy0 + dx * sa + dy * ca)
    K = fm['crown']
    band = C.poly([P(-cw, 0), P(cw, 0), P(cw + 1, -cb), P(-cw - 1, -cb)])
    C.paint(band, K, steps=[1, 2, 3], mix=0.0, k=0.5)
    C.set(band & C.poly([P(-cw, -cb * 0.62), P(cw, -cb * 0.62), P(cw, -cb * 0.9), P(-cw, -cb * 0.9)]), 5)
    spikes = [(-cw + 2.5, 11), (0, 15), (cw - 2.5, 11)] if side else [(-cw + 2.5, 11), (-cw * 0.42, 8), (0, 15), (cw * 0.42, 8), (cw - 2.5, 11)]
    for i, (sx, sh) in enumerate(spikes):
        wv = 5.0 if sh > 9 else 3.6
        lf = C.poly([P(sx - wv, -cb + 0.5), P(sx, -cb + 0.5), P(sx + 0.3, -cb - sh)])
        rt = C.poly([P(sx, -cb + 0.5), P(sx + wv, -cb + 0.5), P(sx + 0.3, -cb - sh)])
        C.paint(lf, K, v=0.5, steps=[3, 4], mix=0.0, edge=True, line=1); C.paint(rt, K, v=0.5, steps=[1, 2], mix=0.0, edge=True, line=1)
        C.set(C.cap(P(sx + 0.3, -cb - sh + 3), P(sx + 0.3, -cb - sh), 0.5) & (lf | rt), 5)
    for gx in (-0.5, 0.5) if side else (-0.66, 0.0, 0.66):
        gp = P(cw * gx, -cb * 0.42); gem = C.ell(gp[0], gp[1], 2.3, 2.0)
        C.paint(gem, fm['gem'], steps=[1, 2], mix=0.0, edge=True, line=0); C.set(C.ell(gp[0] - 0.7, gp[1] - 0.7, 0.7, 0.7) & gem, 3)
    over = band & C.poly([P(-cw - 2, 2), P(cw + 2, 2), P(cw + 2, -2.6), P(-cw - 2, -2.6)]) & body
    C.flat(over, GEL, 5); C.flat(over & ~shift(over, 1, 0), GEL, 6)
    for dx, ln in ((-0.6, 4), (0.15, 6), (0.7, 3)) if sink > 0 else ():                 # gel running down over the band
        p0 = P(cw * dx, 1); drip = C.cap(p0, (p0[0], p0[1] - ln), 1.0) & band
        C.flat(drip, GEL, 5)
    C.set(body & C.poly([P(-cw - 3, 1), P(cw + 3, 1), P(cw + 3, 4), P(-cw - 3, 4)]) & ~band, 2, GEL)      # its shadow on the gel
    if view == 'back':
        pass
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(w=50, h=84, o=0.22), D(w=52, h=81, o=0.18, wob=1.5),                                               # 0-1 idle
            D(w=47, h=88, l=4, o=0.25, wob=0.5), D(w=52, h=82, l=2, o=0.2, wob=1.0), D(w=56, h=76, l=-1, o=0.2, wob=1.6),    # 2-5 creep
            D(w=51, h=83, l=0, o=0.22, wob=2.2),
            D(w=56, h=74, l=-5, o=0.10, eyes='narrow', tilt=-0.32, wob=0.4),                                      # 6 gathers itself
            D(w=44, h=98, l=10, o=1.0, tilt=0.05, sink=5, wob=0.9),                                               # 7 the strike: towering, maw wide
            D(w=50, h=78, l=-6, o=0.04, eyes='shut', tilt=-0.42, wob=2.0),                                        # 8 hurt
            D(w=58, h=67, l=-9, o=0.45, eyes='narrow', tilt=-0.40, wob=1.3),                                      # 9 reared back, maw opening
            D(w=58, h=66, l=5, o=0.5, splat=True, tilt=-0.1, wob=0.2),                                            # 10 the splat
            D(w=50, h=84, o=0.22, view='front', tilt=-0.1), D(w=52, h=81, o=0.18, view='front', tilt=-0.1, wob=1.5),   # 11-12 toward you
            D(w=50, h=84, view='back', tilt=0.1), D(w=52, h=81, view='back', tilt=0.1, wob=1.5)]                       # 13-14 away


if __name__ == '__main__':
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    forms = FORMS if not only else [FORMS[only[0]]]
    rows = [frames(fm) for fm in forms]
    sheet_preview(rows[:1], '/tmp/r3/slime_row.png', 2, order=[0, 2, 6, 9, 7, 10, 8, 11, 13])
    if len(rows) == 5:
        ok = check('boss_king_slime', rows, S); sheet_preview(rows, '/tmp/r3/slime_all.png', 1)
        if '--install' in sys.argv and ok: install('boss_king_slime', rows, S); print('installed boss_king_slime')
        print('ok' if ok else 'PROBLEMS')
