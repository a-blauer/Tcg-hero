"""1.0: THE SLIME KING, redrawn big (144 px frames; it was 96).

A dome of jelly near three heroes wide, sagging at its base into a lip that spreads on the ground. You can see into it: a darker heart
low in the middle, and in it what it has swallowed (a knight's sword standing crooked, a helmet, a scatter of coins), with bubbles rising
through the gel. A broad glint of light lies across its top-left shoulder and the far edge catches a thin rim. Its face sits forward on
the side it is moving to: two big glossy eyes under heavy brows of thicker gel, and a wide mouth. On its head a gold crown, too small
for it, has sunk in to the band and sits askew.

Its frames (the game's: 0-1 idle, 2-5 creeping, 6 and 9 the wind-up, 7 the strike, 8 hurt, 10 the follow-through, 11-12 coming toward
you, 13-14 going away) squash and stretch it: it breathes, it creeps by bunching and spreading, it gathers itself low and wide before
it slams, it leaps up tall to strike and lands in a splat."""
import math, sys
import numpy as np
from art100_kit import Frame, PAL, install, check, preview

S = 144; GROUND = S - 3; CX = 72

FORMS = [  # body ramp, its lightest steps for the shine, the crown, its jewels
    dict(name='common', body='water_teal', b=(0, 7), crown='gold', jewel='magic_red', eye='petal_white', mouth='shadow', gold='gold'),
    dict(name='Wildmark', body='water', b=(0, None), crown='leaf', jewel='magic_red', eye='petal_white', mouth='shadow', gold='gold'),
    dict(name='Dusk', body='obsidian', b=(0, None), crown='petal_blue', jewel='petal_yellow', eye='petal_white', mouth='ink', gold='gold'),
    dict(name='Frost', body='ice', b=(0, None), crown='salt', jewel='crystal_blue', eye='petal_white', mouth='shadow', gold='silver'),
    dict(name='Gilded', body='gold', b=(0, None), crown='salt', jewel='magic_teal', eye='petal_white', mouth='bark_dark', gold='brass'),
]


def body_mask(F, w, h, lean, wob):
    """The jelly's outline: a dome, its sides bulging a little low down, a lip spreading on the ground, the whole leaning with its move."""
    t = (GROUND + 0.5 - F.yy) / h; tc = np.clip(t, 0, 1)
    xc = CX + lean * tc ** 1.4
    hw = w * np.clip(1 - tc ** 1.8, 0, 1) ** 0.5 * (1 + 0.1 * np.sin(np.pi * tc * 0.75) - 0.06 * tc)      # fat low down, rounding over the top
    hw = hw + np.where(t < 0.08, (0.08 - t) / 0.08 * 5.0, 0)                    # the lip on the ground
    hw = hw + 1.1 * np.sin(t * 11 + wob) * (t > 0.08)                             # the gel's surface is never quite still
    m = (t >= 0) & (t <= 1) & (np.abs(F.xx + 0.5 - xc) <= hw)
    u = np.clip((F.xx + 0.5 - xc) / np.maximum(hw, 1), -1, 1)
    return m, xc, u, tc


def draw(fm, w=52, h=78, lean=0, wob=0.0, view='side', eyes='open', mouth='grin', crown_tilt=-0.18, crown_up=0, splat=False, face_x=0.34):
    F = Frame(S)
    body, xc, U, T = body_mask(F, w, h, lean, wob)
    top = GROUND - h; ty = lambda t: GROUND - t * h
    xat = lambda t: CX + lean * t ** 1.4
    B = fm['body']; nB = len(PAL.ramps[B]); hiB = fm['b'][1] if fm['b'][1] is not None else nB - 1
    # ---- the gel: a soft dome, glossy, a step darker all along where it sits on the ground
    nx = U * 0.95; ny = -1.05 * T ** 1.25 + 0.45 * (1 - T) ** 4; nz = np.sqrt(np.clip(1 - U * U, 0.02, 1)) * (0.55 + 0.45 * np.sin(np.pi * np.clip(T, 0.05, 1) * 0.6))
    v, sp = F.light_n(nx, ny, nz, amb=0.18, spec=1.0, shine=30)
    v = v + 0.16 * np.clip(U - 0.55, 0, 1) * (T < 0.6)                           # light coming back up off the ground on the far side
    ground = body & (F.yy > GROUND - 4); v = np.where(ground, v * 0.5, v)
    F.paint(body, B, v, 1, hiB - 1, sp, edge_dark=0)
    # the heart: a darker mass low in the middle, and what it swallowed, seen through the gel
    side = 1 if view == 'side' else 0
    core = F.ell(xat(0.25) - side * w * 0.2, ty(0.22), w * 0.46, h * 0.18, 0.08) & body
    F.paint(core, B, v * 0.8, 0, max(2, hiB - 3), edge_dark=0)
    if view != 'back':
        hx, hy = xat(0.25) - side * w * 0.2, ty(0.22)
        sword = F.capsule((hx - w * 0.4, hy + h * 0.17), (hx - w * 0.12, hy - h * 0.1), 2.0, 1.4) & body
        hilt = F.capsule((hx - w * 0.15, hy - h * 0.06), (hx - w * 0.07, hy - h * 0.13), 1.0) & body
        guard = F.capsule((hx - w * 0.2, hy - h * 0.04), (hx - w * 0.08, hy - h * 0.09), 1.0) & body
        sx_, sy_ = hx + w * 0.05, hy + h * 0.02
        skull = (F.ell(sx_, sy_, 6.2, 5.2, -0.25) | F.ell(sx_ + 1.0, sy_ + 4.2, 3.6, 2.4, -0.25)) & core
        sockets = (F.ell(sx_ - 1.6, sy_ + 1.0, 1.6, 1.7) | F.ell(sx_ + 2.6, sy_ + 0.4, 1.6, 1.7)) & skull
        F.flat(sword, 'steel', 2); F.flat(sword & np.roll(~sword, 1, axis=1), 'steel', 3)
        F.flat(guard | hilt, fm['gold'], 1)
        F.paint(skull, 'petal_white', F.light(F.dome(skull), skull, 0.3)[0], 0, 2, edge_dark=0)
        F.flat(sockets, B, 0)
        for (cx_, cy_) in ((-0.28, 0.12), (-0.18, 0.17), (0.06, 0.16), (0.32, 0.1), (0.0, 0.2)):
            coin = F.ell(hx + w * cx_, hy + h * cy_, 2.4, 1.4) & core
            F.flat(coin, fm['gold'], 2); F.flat(coin & (F.xx < hx + w * cx_ - 0.5) & (F.yy < hy + h * cy_), fm['gold'], 4)
    # bubbles rising through it
    rng = np.random.RandomState(7)
    for i in range(6):
        bx_ = xat(0.5) + (rng.rand() - 0.5) * w * 1.3; by_ = ty(0.25 + rng.rand() * 0.6) - (wob * 3 + i * 5) % 9
        r = 1.2 + rng.rand() * 2.0
        ring = F.ell(bx_, by_, r + 0.8, r + 0.8) & ~F.ell(bx_, by_, r - 0.2, r - 0.2) & body
        if (ring & F.ell(bx_, by_, r + 0.8, r + 0.8)).sum() > 2 and body[int(min(S - 1, max(0, by_))), int(min(S - 1, max(0, bx_)))]:
            F.flat(ring, B, hiB - 1); F.flat(F.ell(bx_ - r * 0.4, by_ - r * 0.4, 0.7, 0.7) & body, B, hiB)
    # the broad glint across its shoulder, and a thin rim on the far edge
    gl = F.ell(xat(0.72) - w * 0.42, ty(0.72), w * 0.2, h * 0.07, -0.75) & body
    gl2 = F.ell(xat(0.62) - w * 0.62, ty(0.5), w * 0.05, h * 0.1, -0.2) & body
    F.flat(gl, B, hiB); F.flat(gl2, B, hiB - 1)
    F.flat(F.ell(xat(0.8) - w * 0.3, ty(0.8), 1.6, 1.6) & body, 'foam', len(PAL.ramps['foam']) - 1)
    rim = body & ~np.roll(body, -2, axis=1) & (F.yy < GROUND - h * 0.25) & (F.yy > top + h * 0.2)
    F.flat(rim, B, hiB - 2)
    # ---- the face
    if view != 'back':
        fx = xat(0.5) + (w * face_x if view == 'side' else 0)
        sep = w * (0.3 if view == 'side' else 0.36)
        ey = ty(0.55); er = (8.5 * min(1.15, h / 78) ** 0.5, 10.0 * min(1.15, h / 78))
        for k, ex in enumerate((fx - sep / 2, fx + sep / 2)):
            far = view == 'side' and k == 0
            rx = er[0] * (0.82 if far else 1.0); ry = er[1]
            inner = 1 if ex < fx else -1
            if eyes == 'hurt':                                           # squeezed shut: a chevron each, pointing in
                for sgn in (1, -1):
                    F.flat(F.capsule((ex - inner * rx * 0.75, ey + ry * 0.45 * sgn), (ex + inner * rx * 0.45, ey), 1.2), fm['mouth'], 0)
                continue
            lid = {'angry': 0.28, 'squint': 0.5, 'open': 0.16}.get(eyes, 0.16)
            slope = {'angry': 0.62, 'squint': 0.25, 'open': 0.32}.get(eyes, 0.3)
            ball = F.ell(ex, ey, rx, ry)
            sock = F.ell(ex, ey + 0.5, rx + 1.8, ry + 1.8) & body
            F.paint(sock, B, np.full(F.xx.shape, 0.2), 0, 1, edge_dark=0)
            lid_y = ey - ry + 2 * ry * lid + slope * (F.xx + 0.5 - ex) * inner       # the lid slants down toward the middle of the face
            opn = ball & (F.yy > lid_y)
            F.shade(opn, fm['eye'], 0, None, amb=0.5, edge_dark=0)
            look = 2.4 if view == 'side' else 0.0
            pup = F.ell(ex + look, ey + ry * 0.2, rx * 0.42, ry * 0.46) & opn
            F.flat(pup, 'ink', 0); F.flat(F.ell(ex + look, ey + ry * 0.2, rx * 0.2, ry * 0.24) & opn, 'ink', 1)
            F.flat(F.ell(ex + look - rx * 0.2, ey + ry * 0.02, 1.3, 1.4) & opn, 'petal_white', 4)
            # the lid itself and a heavy brow of thicker gel along it
            lidline = ball & (F.yy > lid_y - 2.2) & (F.yy <= lid_y + 0.2) | (F.ell(ex, ey, rx + 1.2, ry + 1.2) & (F.yy > lid_y - 2.2) & (F.yy <= lid_y + 0.2))
            F.flat(lidline & body, B, 0)
            brow = (F.ell(ex, ey, rx + 3.4, ry + 2.8) & (F.yy > lid_y - 5.5) & (F.yy <= lid_y - 1.5)) & body
            F.shade(brow, B, max(0, hiB - 4), hiB - 1, amb=0.45, edge_dark=1)
        my = ty(0.32)
        mw = w * (0.27 if view == 'side' else 0.32); mx = fx + (2 if view == 'side' else 0)
        if mouth == 'o':
            mo = F.ell(mx, my, w * 0.08, h * 0.07) & body; F.flat(mo, fm['mouth'], 0)
        else:
            open_ = {'open': 0.17, 'grin': 0.075, 'flat': 0.035}.get(mouth, 0.07)
            upper = my - h * 0.02 + h * 0.035 * ((F.xx + 0.5 - mx) / mw) ** 2            # the top lip curls up at the corners
            lower = my + h * open_ * np.sqrt(np.clip(1 - ((F.xx + 0.5 - mx) / mw) ** 2, 0, 1)) + h * 0.01
            mo = (np.abs(F.xx + 0.5 - mx) <= mw) & (F.yy >= upper) & (F.yy <= lower) & body
            F.flat(mo, fm['mouth'], 0); F.flat(mo & (F.yy > (upper + lower) / 2 + 1), fm['mouth'], 1)
            teeth = np.zeros_like(mo)
            n_t = 7
            for i in range(n_t):                                          # pointed teeth of firmer gel along the top lip
                tx = mx - mw * 0.82 + i * (1.64 * mw / (n_t - 1))
                ty_ = my - h * 0.02 + h * 0.035 * ((tx - mx) / mw) ** 2
                tl = 3.2 + (1.2 if i % 2 else 0) + (open_ * 14 if mouth == 'open' else 0)
                teeth |= F.poly([(tx - 2.1, ty_ - 0.5), (tx + 2.1, ty_ - 0.5), (tx, ty_ + tl)])
            teeth &= mo | (F.yy <= upper + 1) & (np.abs(F.xx + 0.5 - mx) <= mw)
            F.shade(teeth & body, B, hiB - 3, hiB, amb=0.55, edge_dark=0)
            if mouth == 'open':
                for k_ in (-0.4, 0.25):
                    F.flat(F.capsule((mx + mw * k_, my), (mx + mw * k_ + 0.5, my + h * 0.15), 0.9) & mo, B, max(1, hiB - 3))
            lip = body & ~mo & np.roll(mo, -1, axis=0) & ~teeth
            F.flat(lip, B, hiB - 1)
    # ---- the crown, sunk in to its band, askew
    cw, chb, chs = 21.0, 8.5, 13.0
    cxx, cyy = xat(1.0) + (w * 0.05 if view == 'side' else 0), top + 5 - crown_up
    ca, sa = math.cos(crown_tilt), math.sin(crown_tilt)
    rot = lambda dx, dy: (cxx + dx * ca - dy * sa, cyy + dx * sa + dy * ca)
    band = F.poly([rot(-cw, 0), rot(cw, 0), rot(cw, -chb), rot(-cw, -chb)])
    spikes = np.zeros_like(band); balls = np.zeros_like(band)
    n_sp = 5
    for i in range(n_sp):
        x0 = -cw + i * (2 * cw / n_sp); x1 = x0 + 2 * cw / n_sp; xm = (x0 + x1) / 2; hh = chs * (1.0 if i % 2 == 0 else 0.72)
        spikes |= F.poly([rot(x0 + 0.5, -chb + 0.5), rot(x1 - 0.5, -chb + 0.5), rot(xm, -chb - hh)])
        bx_, by_ = rot(xm, -chb - hh - 0.5); balls |= F.ell(bx_, by_, 2.3, 2.3)
    crown = band | spikes
    C = fm['crown']; nC = len(PAL.ramps[C])
    F.shade(crown, C, 1, nC - 2, amb=0.4, spec=1.0, shine=10, edge_dark=1)
    sheen = band & F.poly([rot(-cw, -chb * 0.55), rot(cw, -chb * 0.55), rot(cw, -chb * 0.75), rot(-cw, -chb * 0.75)])
    F.flat(sheen, C, nC - 1)
    F.shade(balls, C, 2, nC - 1, amb=0.5, edge_dark=0)
    for gx in (-0.55, 0.0, 0.55):
        gxx, gyy = rot(cw * gx, -chb / 2); gem = F.ell(gxx, gyy, 2.4, 2.2)
        F.shade(gem, fm['jewel'], 0, len(PAL.ramps[fm['jewel']]) - 2, amb=0.3, edge_dark=0)
        F.flat(F.ell(gxx - 0.8, gyy - 0.8, 0.8, 0.8), fm['jewel'], len(PAL.ramps[fm['jewel']]) - 1)
    # the gel closing over the band's foot
    foot = band & F.poly([rot(-cw - 1, 1.5), rot(cw + 1, 1.5), rot(cw + 1, -2.2), rot(-cw - 1, -2.2)]) & body
    F.flat(foot, B, hiB - 2); F.flat(foot & np.roll(~foot, 1, axis=0), B, hiB - 1)
    # ---- drips: a drop or two hanging off the lip, and a splash on the ground when it lands
    for dx in ((-0.95, 0.9) if not splat else (-1.02, -0.86, 0.88, 1.02)):
        dxx = CX + dx * (w + 4); dy_ = GROUND - 1.5
        F.shade(F.ell(dxx, dy_, 3.2 if splat else 2.2, 1.6), B, 1, hiB - 2, amb=0.5, edge_dark=0)
    return F.image()


def frames(fm):
    D = lambda **k: draw(fm, **dict(dict(eyes='angry'), **k))
    return [D(w=52, h=78, wob=0.0), D(w=54, h=75, wob=1.6),                                                         # 0-1 breathing
            D(w=49, h=83, lean=3, wob=0.4), D(w=55, h=74, lean=1, wob=1.2), D(w=58, h=69, lean=-1, wob=2.0),           # 2-5 creeping:
            D(w=53, h=77, lean=0, wob=2.8),                                                                              #   bunch, spread
            D(w=58, h=66, lean=-6, eyes='angry', mouth='flat', crown_tilt=-0.3, wob=0.6),                                # 6 wind-up: gathers itself
            D(w=45, h=96, lean=8, eyes='angry', mouth='open', crown_tilt=0.12, crown_up=2, wob=1.0),                      # 7 strike: leaps up tall
            D(w=50, h=72, lean=-5, eyes='hurt', mouth='o', crown_tilt=-0.45, wob=2.2),                                   # 8 hurt
            D(w=61, h=59, lean=-9, eyes='angry', mouth='flat', crown_tilt=-0.36, wob=1.4),                               # 9 deep wind-up: low and wide
            D(w=61, h=62, lean=4, eyes='squint', mouth='grin', crown_tilt=0.05, splat=True, wob=0.2),                    # 10 lands in a splat
            D(w=52, h=78, view='front', crown_tilt=-0.12, wob=0.3), D(w=55, h=74, view='front', crown_tilt=-0.12, wob=1.9),   # 11-12 toward you
            D(w=52, h=78, view='back', crown_tilt=0.12, wob=0.3), D(w=55, h=74, view='back', crown_tilt=0.12, wob=1.9)]       # 13-14 away


if __name__ == '__main__':
    rows = [frames(fm) for fm in FORMS]
    ok = check('boss_king_slime', rows, S)
    preview(rows, '/tmp/b100_king_slime.png', 1)
    if '--install' in sys.argv and ok: install('boss_king_slime', rows, S); print('installed boss_king_slime')
    print('ok' if ok else 'PROBLEMS')
