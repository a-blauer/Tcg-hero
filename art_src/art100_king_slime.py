"""1.0: THE SLIME KING, redrawn big (144 px frames; it was 96).

A great sagging dome of jelly near three heroes wide, its weight pooling at its base into a lip that spreads on the ground. It is
see-through: the light that falls on its back comes out low down along its front edge as a band of brighter gel, and inside, in the
dark heart of it, is what it has swallowed: a knight's sword standing crooked, a skull, a scatter of coins, bubbles rising past them.
A broad wet glint lies across its shoulder. Its face sits forward on the side it is moving to: two big glossy eyes under heavy brows
of thicker gel, and a wide mouth of jelly teeth. On its head a gold crown, too small for it, has sunk in to the band and sits askew;
the crown's own shadow lies on the gel under it.

Its frames (the game's: 0-1 idle, 2-5 creeping, 6 and 9 the wind-up, 7 the strike, 8 hurt, 10 the follow-through, 11-12 coming toward
you, 13-14 going away) squash and stretch it: it breathes, it creeps by bunching and spreading, it gathers itself low and wide before
it slams, it leaps up tall to strike and lands in a splat."""
import math, sys
import numpy as np
from art100_kit import Frame, PAL, nramp, shift, install, check, preview, strip

S = 144; GROUND = S - 3; CX = 72

FORMS = [
    dict(name='common', body='water_teal', crown='gold', jewel='magic_red', mouth='shadow', gold='gold', blade='steel', bone='petal_white'),
    dict(name='Wildmark', body='water', crown='leaf', jewel='magic_red', mouth='shadow', gold='gold', blade='steel', bone='petal_white'),
    dict(name='Dusk', body='obsidian', crown='petal_blue', jewel='petal_yellow', mouth='ink', gold='gold', blade='silver', bone='petal_white'),
    dict(name='Frost', body='ice', crown='salt', jewel='crystal_blue', mouth='shadow', gold='silver', blade='steel', bone='petal_white'),
    dict(name='Gilded', body='gold', crown='salt', jewel='magic_teal', mouth='bark_dark', gold='brass', blade='steel', bone='petal_white'),
]


def draw(fm, w=52, h=78, lean=0, wob=0.0, view='side', eyes='angry', mouth='grin', crown_tilt=-0.18, crown_up=0, splat=False, face_x=0.32):
    F = Frame(S)
    B = fm['body']; nB = nramp(B)
    t = (GROUND + 0.5 - F.yy) / h; tc = np.clip(t, 0, 1)
    back = 0
    xc = CX + lean * tc ** 1.4 + back * 3 * np.sin(np.pi * tc)
    hw = w * np.clip(1 - tc ** 2.1, 0, 1) ** 0.5 * (1 + 0.06 * np.sin(np.pi * tc))
    hw = hw + np.where(t < 0.09, (0.09 - t) / 0.09 * 5.5, 0)            # the weight pooling into a lip on the ground
    hw = hw + 1.0 * np.sin(t * 10 + wob) * (t > 0.1) * (t < 0.9)
    body = (t >= 0) & (t <= 1) & (np.abs(F.xx + 0.5 - xc) <= hw)
    U = np.clip((F.xx + 0.5 - xc) / np.maximum(hw, 1), -1, 1)
    top = GROUND - h; ty = lambda tt: GROUND - tt * h
    xat = lambda tt: CX + lean * tt ** 1.4 + back * 3 * math.sin(math.pi * tt)
    # ---- the gel: lit as a dome from the top left, glossy
    nx = U * 0.95; ny = -1.1 * tc ** 1.3 + 0.5 * (1 - tc) ** 4
    nz = np.sqrt(np.clip(1 - U * U, 0.02, 1)) * (0.5 + 0.5 * np.sin(np.pi * np.clip(tc, 0.05, 1) * 0.6))
    n = np.dstack([nx, ny, nz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.62, -0.62, 0.48]); L /= np.linalg.norm(L)
    d = n @ L
    v = 0.34 + 0.7 * d - 0.26 * (1 - tc) ** 2 + 0.18 * np.clip(U - 0.55, 0, 1) * (tc < 0.65)      # darker low down; light back off the ground on the far side
    F.paint(body, B, np.clip(v, 0, 1), 1, nB - 2, None, cast=False, line=False, blur=1.6, steps=[0, 1, 2, 3, 4, 5] if nB >= 8 else None)
    # the heart: darker, low in the middle
    side = 1 if view == 'side' else 0
    hx, hy = xat(0.32) - side * w * 0.3, ty(0.3)
    core = F.ell(hx, hy, w * 0.46, h * 0.17, 0.06) & body
    vc = np.clip(1 - np.hypot((F.xx - hx) / (w * 0.46), (F.yy - hy) / (h * 0.17)), 0, 1)
    F.paint(core, B, 0.6 - vc * 0.4, 0, 3, cast=False, line=False, blur=3.0)
    # the light coming through it: a band of brighter gel just above its foot
    from scipy import ndimage as _nd
    ed0 = _nd.distance_transform_edt(body)
    sub = body & (ed0 > 1.5) & (ed0 < 5.0) & (tc < 0.42) & (tc > 0.03) & (U > -0.75)      # light coming out through the gel along its lower edge
    F.lighten(sub & ~core, 2, cap=nB - 3)
    F.darken(body & (F.yy >= GROUND - 1), 2)                              # and the dark line where it sits
    # what it swallowed, seen through the gel (each a step duller than it would be out of it)
    if view != 'back':
        sw0, sw1 = (hx - w * 0.38, hy + h * 0.13), (hx - w * 0.1, hy - h * 0.13)
        blade = F.capsule(sw0, sw1, 1.9, 1.2) & body
        F.paint(blade, fm['blade'], np.full(F.xx.shape, 0.5), 1, 3, cast=False, line=True, blur=0)
        F.flat(blade & ~shift(blade, 0, 1) & ~shift(blade, 1, 0), fm['blade'], 4)
        gx_, gy_ = sw1
        F.paint(F.capsule((gx_ - 3.5, gy_ + 2.5), (gx_ + 3.0, gy_ - 2.0), 1.1) & body, fm['gold'], np.full(F.xx.shape, 0.5), 1, 2, cast=False, blur=0)
        F.paint(F.capsule((gx_ + 0.5, gy_ - 0.5), (gx_ + 3.5, gy_ - 4.5), 1.0) & body, 'leather', np.full(F.xx.shape, 0.5), 1, 2, cast=False, blur=0)
        sx_, sy_ = hx - w * 0.02, hy + h * 0.06
        skull = (F.ell(sx_, sy_, 6.0, 5.0, -0.25) | F.ell(sx_ + 1.2, sy_ + 4.0, 3.4, 2.2, -0.25)) & body
        F.shade(skull, fm['bone'], 0, 2, amb=0.35, cast=True, line=True)
        F.flat((F.ell(sx_ - 1.6, sy_ + 0.8, 1.5, 1.6) | F.ell(sx_ + 2.5, sy_ + 0.3, 1.5, 1.6)) & skull, B, 0)
        for (cx_, cy_) in ((-0.3, 0.16), (-0.2, 0.2), (0.24, 0.12), (0.36, 0.15), (0.02, 0.21), (-0.08, 0.17)):
            cn = F.ell(hx + w * cx_, hy + h * cy_, 2.3, 1.3) & body
            F.flat(cn, fm['gold'], 2); F.flat(cn & ~shift(cn, 0, 1), fm['gold'], 4)
    rng = np.random.RandomState(7)
    for i in range(5):                                                   # bubbles rising through it
        bx_ = xat(0.5) + (rng.rand() - 0.5) * w * 1.2; by_ = ty(0.3 + rng.rand() * 0.5) - (wob * 3 + i * 5) % 9
        r = 1.3 + rng.rand() * 1.6
        ring = F.ell(bx_, by_, r + 0.8, r + 0.8) & ~F.ell(bx_, by_, r - 0.3, r - 0.3) & body
        if body[int(np.clip(by_, 0, S - 1)), int(np.clip(bx_, 0, S - 1))] and not core[int(np.clip(by_, 0, S - 1)), int(np.clip(bx_, 0, S - 1))]:
            F.lighten(ring, 1, cap=nB - 2); F.flat(F.ell(bx_ - r * 0.45, by_ - r * 0.45, 0.7, 0.7) & body, B, nB - 1)
    # the wet glint across its shoulder: a broad band, a hard line in it, and a spark
    from scipy import ndimage
    ed = ndimage.distance_transform_edt(body)
    lit = ny * 0.55 + nx                                                # how squarely each point faces the light
    cres = body & (ed > 2.0) & (ed < 7.5) & (lit < -0.62) & (tc > 0.35) & ~F.glow
    F.flat(cres & (F.mat == F.mats.index(B)), B, nB - 2)
    gc = (xat(0.72) - w * 0.4, ty(0.7))                                  # the wet glint: a bean of light on the shoulder, white at its heart
    bean = F.ell(*gc, w * 0.2, h * 0.07, -0.85) & body
    F.flat(bean, B, nB - 1); F.flat(F.ell(gc[0] - 1.5, gc[1] - 1.0, w * 0.11, h * 0.03, -0.85) & body, 'foam', nramp('foam') - 1)
    sm = F.ell(xat(0.55) - w * 0.62, ty(0.5), 2.0, 4.0, -0.2) & body; F.flat(sm, B, nB - 1)
    F.flat(F.ell(xat(0.5) - w * 0.66, ty(0.48), w * 0.04, h * 0.11, -0.15) & body, B, nB - 2)
    F.flat(F.ell(xat(0.84) - w * 0.15, ty(0.83), 1.5, 1.5) & body, 'foam', nramp('foam') - 1)
    rimr = body & ~shift(body, 0, -2) & (tc > 0.2) & (tc < 0.8)
    F.lighten(rimr, 1, cap=nB - 3)
    # ---- the face
    if view != 'back':
        fx = xat(0.5) + (w * face_x if view == 'side' else 0)
        sep = w * (0.3 if view == 'side' else 0.36)
        ey = ty(0.56); er = (8.5 * min(1.15, h / 78) ** 0.5, 10.0 * min(1.15, h / 78))
        for k, ex in enumerate((fx - sep / 2, fx + sep / 2)):
            far = view == 'side' and k == 0
            rx = er[0] * (0.8 if far else 1.0); ry = er[1]
            inner = 1 if ex < fx else -1
            if eyes == 'hurt':                                           # squeezed shut: a chevron each, pointing in
                for sgn in (1, -1):
                    F.flat(F.capsule((ex - inner * rx * 0.75, ey + ry * 0.42 * sgn), (ex + inner * rx * 0.45, ey), 1.2), fm['mouth'], 0)
                continue
            lid = {'angry': 0.28, 'squint': 0.5, 'open': 0.16}.get(eyes, 0.16)
            slope = {'angry': 0.62, 'squint': 0.25, 'open': 0.32}.get(eyes, 0.3)
            sock = F.ell(ex, ey + 0.6, rx + 2.0, ry + 2.0) & body
            F.darken(sock, 2)
            lid_y = ey - ry + 2 * ry * lid + slope * (F.xx + 0.5 - ex) * inner
            opn = F.ell(ex, ey, rx, ry) & (F.yy > lid_y)
            F.shade(opn, 'petal_white', 0, 3, amb=0.45, cast=False, line=False)
            look = 2.4 if view == 'side' else 0.0
            F.flat(F.ell(ex + look, ey + ry * 0.2, rx * 0.44, ry * 0.48) & opn, 'ink', 0)
            F.flat(F.ell(ex + look, ey + ry * 0.2, rx * 0.2, ry * 0.24) & opn, 'ink', 2)
            F.flat(F.ell(ex + look - rx * 0.2, ey + ry * 0.02, 1.3, 1.4) & opn, 'petal_white', 4)
            F.flat(F.ell(ex, ey, rx + 1.2, ry + 1.2) & (F.yy > lid_y - 2.0) & (F.yy <= lid_y + 0.4) & body, B, 0)      # the lid's edge
            brow = F.ell(ex, ey, rx + 3.6, ry + 3.0) & (F.yy > lid_y - 6.0) & (F.yy <= lid_y - 1.6) & body
            F.shade(brow, B, 2, nB - 2, amb=0.45, cast=True, line=True)
        my = ty(0.31); mw = w * (0.27 if view == 'side' else 0.32); mx = fx + (2 if view == 'side' else 0)
        if mouth == 'o':
            F.flat(F.ell(mx, my, w * 0.08, h * 0.07) & body, fm['mouth'], 0)
        else:
            open_ = {'open': 0.17, 'grin': 0.08, 'flat': 0.04}.get(mouth, 0.07)
            upper = my - h * 0.02 + h * 0.035 * ((F.xx + 0.5 - mx) / mw) ** 2
            lower = my + h * open_ * np.sqrt(np.clip(1 - ((F.xx + 0.5 - mx) / mw) ** 2, 0, 1)) + h * 0.01
            mo = (np.abs(F.xx + 0.5 - mx) <= mw) & (F.yy >= upper) & (F.yy <= lower) & body
            F.flat(mo, fm['mouth'], 0); F.flat(mo & (F.yy > (upper + lower) / 2 + 1), fm['mouth'], 1)
            teeth = np.zeros_like(mo)
            for i in range(7):                                         # jelly teeth along the top lip, firmer than the rest of it
                tx = mx - mw * 0.82 + i * (1.64 * mw / 6)
                ty_ = my - h * 0.02 + h * 0.035 * ((tx - mx) / mw) ** 2
                tl = 3.4 + (1.2 if i % 2 else 0) + (open_ * 14 if mouth == 'open' else 0)
                teeth |= F.poly([(tx - 2.0, ty_ - 0.5), (tx + 2.0, ty_ - 0.5), (tx, ty_ + tl)])
            teeth &= (mo | ((F.yy <= upper + 1) & (np.abs(F.xx + 0.5 - mx) <= mw))) & body
            F.shade(teeth, B, nB - 4, nB - 2, amb=0.55, cast=False, line=False)
            if mouth == 'open':
                for k_ in (-0.4, 0.25):
                    F.flat(F.capsule((mx + mw * k_, my), (mx + mw * k_ + 0.5, my + h * 0.15), 0.9) & mo, B, nB - 4)
            F.lighten(body & ~mo & shift(mo, -1, 0) & ~teeth, 2, cap=nB - 2)     # the lower lip catches the light
    # ---- the crown, sunk in to its band, askew: two faces to each point, the lit one bright
    cw, chb, chs = 21.0, 8.5, 13.0
    cxx, cyy = xat(1.0) + (w * 0.05 if view == 'side' else 0), top + 5 - crown_up
    ca, sa = math.cos(crown_tilt), math.sin(crown_tilt)
    rot = lambda dx, dy: (cxx + dx * ca - dy * sa, cyy + dx * sa + dy * ca)
    C = fm['crown']; nC = nramp(C)
    band = F.poly([rot(-cw, 0), rot(cw, 0), rot(cw, -chb), rot(-cw, -chb)])
    v_b, _ = F.light(F.dome(band, 1.0, 0.0), band, 0.45)
    F.paint(band, C, v_b, 1, nC - 2, cast=True, line=True, blur=0.6)
    F.flat(band & F.poly([rot(-cw, -chb * 0.58), rot(cw, -chb * 0.58), rot(cw, -chb * 0.8), rot(-cw, -chb * 0.8)]), C, nC - 1)
    F.flat(band & F.poly([rot(-cw, 0), rot(cw, 0), rot(cw, -1.2), rot(-cw, -1.2)]), C, 0)
    for i in range(5):
        x0 = -cw + i * (2 * cw / 5); x1 = x0 + 2 * cw / 5; xm = (x0 + x1) / 2; hh = chs * (1.0 if i % 2 == 0 else 0.72)
        lf = F.poly([rot(x0 + 0.5, -chb + 0.5), rot(xm, -chb + 0.5), rot(xm, -chb - hh)])
        rt = F.poly([rot(xm, -chb + 0.5), rot(x1 - 0.5, -chb + 0.5), rot(xm, -chb - hh)])
        F.flat(lf, C, nC - 2); F.flat(rt, C, 1)
        bx_, by_ = rot(xm, -chb - hh - 0.5); ball = F.ell(bx_, by_, 2.3, 2.3)
        F.shade(ball, C, 2, nC - 1, amb=0.5, cast=False)
    J = fm['jewel']; nJ = nramp(J)
    for gx in (-0.55, 0.0, 0.55):
        gxx, gyy = rot(cw * gx, -chb / 2); gem = F.ell(gxx, gyy, 2.5, 2.3)
        F.shade(gem, J, 0, nJ - 2, amb=0.3, cast=False, line=False)
        F.flat(F.ell(gxx - 0.8, gyy - 0.8, 0.8, 0.8), J, nJ - 1)
    foot = band & F.poly([rot(-cw - 1, 1.5), rot(cw + 1, 1.5), rot(cw + 1, -2.2), rot(-cw - 1, -2.2)]) & body
    F.flat(foot, B, nB - 3); F.flat(foot & ~shift(foot, 1, 0), B, nB - 2)            # the gel closing over the band's foot
    # ---- drips off the lip, and a splash on the ground when it lands
    for dx in ((-0.95, 0.9) if not splat else (-1.02, -0.86, 0.88, 1.02)):
        F.shade(F.ell(CX + dx * (w + 4), GROUND - 1.5, 3.2 if splat else 2.2, 1.6), B, 1, nB - 3, amb=0.5, cast=False)
    F.rim(2)
    return F.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(w=52, h=78, wob=0.0), D(w=54, h=75, wob=1.6),                                                         # 0-1 breathing
            D(w=49, h=83, lean=3, wob=0.4), D(w=55, h=74, lean=1, wob=1.2), D(w=58, h=69, lean=-1, wob=2.0),           # 2-5 creeping:
            D(w=53, h=77, lean=0, wob=2.8),                                                                              #   bunch, spread
            D(w=58, h=66, lean=-6, mouth='flat', crown_tilt=-0.3, wob=0.6),                                             # 6 wind-up: gathers itself
            D(w=45, h=96, lean=8, mouth='open', crown_tilt=0.12, crown_up=2, wob=1.0),                                   # 7 strike: leaps up tall
            D(w=50, h=72, lean=-5, eyes='hurt', mouth='o', crown_tilt=-0.45, wob=2.2),                                   # 8 hurt
            D(w=61, h=59, lean=-9, mouth='flat', crown_tilt=-0.36, wob=1.4),                                             # 9 deep wind-up: low and wide
            D(w=61, h=62, lean=4, eyes='squint', mouth='grin', crown_tilt=0.05, splat=True, wob=0.2),                    # 10 lands in a splat
            D(w=52, h=78, view='front', crown_tilt=-0.12, wob=0.3), D(w=55, h=74, view='front', crown_tilt=-0.12, wob=1.9),   # 11-12 toward you
            D(w=52, h=78, view='back', crown_tilt=0.12, wob=0.3), D(w=55, h=74, view='back', crown_tilt=0.12, wob=1.9)]       # 13-14 away


if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a.isdigit()]
    forms = FORMS if not only else [FORMS[int(only[0])]]
    rows = [frames(fm) for fm in forms]
    strip('/tmp/ks_row.png', rows[0], 2)
    if len(rows) == 5:
        ok = check('boss_king_slime', rows, S); preview(rows, '/tmp/b100_king_slime.png', 1)
        if '--install' in sys.argv and ok: install('boss_king_slime', rows, S); print('installed boss_king_slime')
        print('ok' if ok else 'PROBLEMS')
