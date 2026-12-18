# 0.92.0 (cr1): the Greenlands' walking plants: the Capling (Thornwood, 32 px), the Bark Stumpkin (Thornwood, 48 px), the Gourd Golem
# (Emberleaf Vale, 48 px) and the Rot Stump (Thornwood's enemy stump, 48 px).
# CAPLING: a fly agaric given feet: a thick pale stalk, wider at the foot; a broad red cap like a shallow dome, wider than the stalk, with
#   raised white warts and pale gills under its rim; its face on the FRONT of the stalk under the brim (two dark eyes, a small mouth);
#   two stubby arms; two short feet. It puffs spores.
# BARK STUMPKIN: a short wide stump of furrowed bark, sawn flat on top so the pale wood and its rings show, a cushion of moss on the cut;
#   two bare forked twigs standing from the rim like antlers; thick roots splayed at its foot, which it walks on; two short branch-stub
#   arms; on the front of the trunk two dark knot-hole eyes and a split of a mouth.
# ROT STUMP: a broad rotten stump, wider at the foot, on four thick roots; a pale sawn top with rings and green shoots at its rim; in the
#   front of the trunk a ragged dark hollow for a mouth and above it two holes, an orange light in each; two broken-branch arms forking
#   into three twig fingers; a shelf of fungus on one flank.
# GOURD GOLEM: a great round ribbed pumpkin for a head, its carved face lit from inside (two slanted triangle eyes, a jagged grin) and a
#   curled stem on top; a smaller, taller gourd for a body; arms and legs of thick twisted green vine, three vine fingers to a hand and a
#   spread of roots to a foot; a broad leaf at each shoulder.
from art92_cr1_rig import *


# ------------------------------------------------------------------ capling
def capling(f, k=1.0, step=0, sq=0.0, lean=0.0, puff=0.0, squint=False, view='side', arms=0.0):
    S = 32; G = 29; c = SC(S, k, {'side': 3, 'front': 4, 'back': 5}[view])
    cp = c.mat(f['cap'], 3, f.get('cap_first')); st_ = c.mat(f['stalk'], 2, f.get('stalk_first')); gl = c.mat(f['gill'], 1, f.get('gill_first'))
    wt = c.mat(f['wart'], 1, ramp_len(f['wart']) - 2)
    cx = 16.0 + lean; look = 1.4 if view == 'side' else 0.0
    sw = 3.6 * (1 + 0.15 * sq); sh = 9.0 * (1 - 0.2 * sq)
    for i, sgn in enumerate((-1, 1)):                                        # two short feet
        up = 1 if (step == 1 and sgn > 0) or (step == 2 and sgn < 0) else 0
        fx = cx + sgn * 2.0 + (0.8 * (1 if step == 1 else -1) * sgn if step and view == 'side' else 0)
        c.sphere(c.ellipse(fx + (0.6 if view == 'side' else 0), G - 0.6 - up, 1.8, 1.1), st_, fx, G - 1.2 - up, 2, 1.5, amb=0.3, base=-(0.15 if sgn < 0 and view == 'side' else 0))
    stalk = c.poly([(cx - sw, G - 1.0), (cx - sw + 0.8, G - sh), (cx + sw - 0.8, G - sh), (cx + sw, G - 1.0)]) | c.ellipse(cx, G - 1.6, sw + 0.4, 1.6)
    c.sphere(stalk, st_, cx - 1, G - sh * 0.7, sw + 1.4, sh)
    for sgn in (-1, 1):                                                       # stubby arms
        ax = cx + sgn * (sw + 0.4); ay = G - sh * 0.55 - arms * 2 * (1 if sgn > 0 else 0.4)
        c.sphere(c.ellipse(ax + sgn * 0.6, ay, 1.3, 1.1), st_, ax, ay - 0.5, 1.6, 1.4, amb=0.3, base=-(0.15 if sgn < 0 and view == 'side' else 0))
    if view != 'back':
        fx = cx + look; fy = G - sh * 0.62
        for d in (-1.4, 1.4):
            if squint: c.put(fx + d - 0.5, fy + 0.6, PAL.col('ink', 1)); c.put(fx + d + 0.5, fy + 0.6, PAL.col('ink', 1))
            else: c.put(fx + d, fy, PAL.col('ink', 1)); c.put(fx + d, fy + 1, PAL.col('ink', 1))
        if puff > 0: c.fill(c.ellipse(fx, fy + 2.6, 0.9, 0.9), c.mat('ink', 1, 2), 0.5)
        else: c.put(fx, fy + 2.4, PAL.col('ink', 2))
    # the cap: a shallow dome over a rim of pale gills
    cw = 8.0 * (1 + 0.1 * sq); ch = 5.6 * (1 - 0.1 * sq); ctop = G - sh - ch + 0.6
    capm = c.ellipse(cx, ctop + ch, cw, ch) & c.rect(-10, -10, 60, int(round(c.Y(ctop + ch + 0.6))))
    gills = c.ellipse(cx, ctop + ch + 0.2, cw - 0.6, 1.4) & ~capm
    c.fill(gills, gl, 0.5)
    c.sphere(capm, cp, cx - 2.6, ctop + 0.6, cw + 1, ch + 1.6)
    for (dx_, dy_, r_) in ((-4.0, 2.6, 1.1), (-0.8, 1.2, 1.2), (2.8, 2.2, 1.0), (5.0, 3.8, 0.8), (-5.8, 4.2, 0.8), (0.8, 3.8, 0.9)):
        c.sphere(c.ellipse(cx + dx_, ctop + dy_, r_, r_ * 0.9) & capm, wt, cx + dx_ - 0.3, ctop + dy_ - 0.3, r_ + 0.3, r_, amb=0.5)
    if f.get('spots2'):
        sp_ = c.mat(f['spots2'], 1, 1)
        for (dx_, dy_) in ((-2.6, 3.4), (2.0, 4.2)): c.fill(c.ellipse(cx + dx_, ctop + dy_, 0.8, 0.6) & capm, sp_, 0.4)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-3.0, 0.4, 3.6): c.face(c.poly([(cx + dx_ - 1.0, ctop + 1.6), (cx + dx_, ctop - 1.6), (cx + dx_ + 1.1, ctop + 1.6)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for dx_ in (-2.6, 2.6): c.face(c.poly([(cx + dx_ - 0.9, ctop + 1.4), (cx + dx_ + (0.4 if dx_ > 0 else -0.4), ctop - 2.2), (cx + dx_ + 0.9, ctop + 1.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def capling_frames(f, P, k=1.0):
    S_ = lambda **kw: capling(f, k, **kw)
    return [S_(), S_(sq=0.12), S_(step=1), S_(sq=-0.1, step=0), S_(step=2), S_(sq=-0.1, step=0),
            S_(sq=0.35, lean=-1, arms=0.6), S_(sq=-0.25, lean=1.5, puff=1.0, arms=1.0), S_(sq=0.2, lean=-1, squint=True), S_(sq=0.5, lean=-1.5, arms=0.8),
            S_(sq=0.0, lean=0.5, puff=0.5), S_(view='front'), S_(view='front', step=1), S_(view='back'), S_(view='back', step=2)]


# ------------------------------------------------------------------ stumps
def bark_furrows(c, m, x0, x1, y0, y1, mat, n, light=0.3):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        c.fill(c.poly([(x - 0.4, y0), (x + 0.4, y0), (x + 0.6, y1), (x - 0.6, y1)]) & m, mat, light)


def stump(f, P, k=1.0, step=0, sq=0.0, lean=0.0, arms=0.0, mouth=0.0, squint=False, view='side', rear=0):
    S = 48; G = 45; c = SC(S, k, {'side': 3, 'front': 4, 'back': 5}[view])
    bk = c.mat(f['bark'], 3, f.get('bark_first')); wd = c.mat(f['wood'], 2, f.get('wood_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    cx = 24.0 + lean; W = P['w'] * (1 + 0.08 * sq); H = P['h'] * (1 - 0.1 * sq); base = G - P['root_h'] - rear; top = base - H
    side = view == 'side'
    # roots splayed at the foot: the far ones first, darker
    for i, (dx_, len_) in enumerate(P['roots']):
        up = 1 if step and (i % 2 == (step - 1)) else 0
        sgn = 1 if dx_ > 0 else -1
        far = side and i >= len(P['roots']) // 2
        r0 = (cx + dx_ * W * 0.8, base - 1.6); r1 = (cx + dx_ * W * 0.8 + sgn * len_, G - up - (0 if not rear else 0))
        limb(c, [r0, ((r0[0] + r1[0]) / 2.0, (r0[1] + r1[1]) / 2.0 + 0.4), r1], [P['root_w'] + 0.6, P['root_w'], P['root_w'] - 0.6], bk, far=far, shade='flat', lit=0.4)
    trunk = c.poly([(cx - W - 0.6, base), (cx - W + 0.4, top + 1.0), (cx + W - 0.4, top + 1.0), (cx + W + 0.6, base)]) | c.ellipse(cx, base - 0.4, W + 1.0, 1.4)
    c.cylinder(trunk, bk, cx - W, cx + W, amb=0.3)
    face_box = c.blank()
    if view != 'back':
        fx0 = cx + (2.2 if view == 'side' else 0); fy0 = top + H * 0.38
        face_box = c.rect(fx0 - P['mouth_w'] - 2.6, fy0 - 2.6, fx0 + P['mouth_w'] + 3.0, fy0 + P['mouth_dy'] + 4.6)
    bark_furrows(c, trunk & ~face_box, cx - W, cx + W, top + 1.6, base, dk, P['furrows'], 0.32)
    # the sawn top: an ellipse of pale wood with a ring
    tm = c.ellipse(cx, top + 1.0, W - 0.2, P['top_ry']); c.sphere(tm, wd, cx - 2, top, W, P['top_ry'] + 1, amb=0.5)
    c.fill(c.ellipse(cx, top + 1.0, W * 0.5, P['top_ry'] * 0.5) & ~c.ellipse(cx, top + 1.0, W * 0.5 - 1.0, P['top_ry'] * 0.5 - 0.6) & tm, wd, 0.3)
    if f.get('moss'):                                                        # a cushion of moss on the cut
        ms = c.mat(f['moss'], 2, f.get('moss_first'))
        c.sphere(c.ellipse(cx - W * 0.3, top + 0.2, W * 0.55, 1.6), ms, cx - W * 0.4, top - 0.6, W * 0.6, 2, amb=0.3)
    if f.get('shoots'):                                                      # green shoots with a leaf or two at the rim
        sh_ = c.mat(f['shoots'], 2)
        for (dx_, h_) in ((-W + 1.4, 4.0), (W - 2.0, 3.0), (W * 0.2, 2.4)):
            c.thin_line([(cx + dx_, top + 0.6), (cx + dx_ + 0.6, top - h_)], PAL.col(f['shoots'], 1))
            c.sphere(c.ellipse(cx + dx_ + 1.6, top - h_ + 0.6, 1.4, 0.9), sh_, cx + dx_ + 1.2, top - h_, 1.8, 1.2, amb=0.35)
    if f.get('fungus') and view != 'front':                                  # a shelf of fungus on one flank
        fg = c.mat(f['fungus'], 2)
        fx = cx - W - 0.4 if view == 'side' else cx + W - 1.0
        c.sphere(c.ellipse(fx, top + H * 0.45, 2.4, 1.0), fg, fx - 0.6, top + H * 0.45 - 0.6, 2.6, 1.4, amb=0.4)
    for sgn in (-1, 1):                                                       # the twigs standing from the rim (stumpkin), or the arms
        if P.get('twigs'):
            tx = cx + sgn * (W - 1.6); tw = PAL.col(f['twig'], 1)
            c.thin_line([(tx, top + 0.6), (tx + sgn * 0.8, top - 4.6), (tx + sgn * 2.2, top - 7.0)], tw)
            c.thin_line([(tx + sgn * 0.6, top - 3.4), (tx + sgn * 2.8, top - 4.4)], tw)
    for sgn in (-1, 1):
        if view == 'side' and sgn < 0: continue
        ax = cx + sgn * (W - 0.2); ay = top + H * 0.42 - arms * 3.0
        a1 = (ax + sgn * 3.4, ay + 1.6 - arms * 3.0)
        if view == 'side': ax, a1 = cx + 1.0, (cx + 5.4 + arms * 1.6, ay + 2.4 - arms * 4.0)
        limb(c, [(ax, ay), a1], [P['arm_w'] + 0.6, P['arm_w']], bk, shade='flat', lit=0.45)
        if P.get('fingers'):
            fc = PAL.col(f['bark'], 1)
            for d in (-1.2, 0.0, 1.2): c.thin_line([a1, (a1[0] + sgn * 1.8 + (0.6 if view == 'side' else 0), a1[1] + d)], fc)
    if view != 'back':
        fx = cx + (2.2 if view == 'side' else 0); fy = top + H * 0.38
        eyeg = f.get('eye_glow')
        for d in ((-2.4, 2.4) if view != 'side' else (-1.6, 2.4)):
            em = c.ellipse(fx + d, fy, 1.3, 1.5)
            if squint: c.fill(c.rect(fx + d - 1.4, fy - 0.2, fx + d + 1.4, fy + 0.8), dk, 0.0)
            else:
                c.fill(em, dk, 0.0)
                if eyeg: c.put(fx + d, fy, PAL.col(eyeg, -2)); c.put(fx + d - 0.6 if d < 0 else fx + d, fy + 0.8, PAL.col(eyeg, -3))
        mw = P['mouth_w'] + mouth * 1.0; my = fy + P['mouth_dy']
        if P.get('hollow'):                                                  # a ragged dark hollow for a mouth
            pts = [(fx - mw, my - 0.6), (fx - mw * 0.4, my - 1.6 - mouth), (fx + mw * 0.4, my - 1.2 - mouth), (fx + mw, my - 0.4), (fx + mw * 0.7, my + 2.6 + mouth * 1.6), (fx, my + 3.4 + mouth * 1.8), (fx - mw * 0.7, my + 2.8 + mouth * 1.6)]
            c.fill(c.poly(pts) & trunk, dk, 0.0)
            if f.get('eye_glow'): c.fill(c.ellipse(fx, my + 1.8 + mouth, mw * 0.4, 0.8) & trunk, c.mat(f['eye_glow'], 1, 2), 0.5)
        else:
            c.fill(c.poly([(fx - mw, my), (fx + mw, my - 0.4), (fx + mw * 0.6, my + 1.2 + mouth * 1.6), (fx - mw * 0.6, my + 1.2 + mouth * 1.6)]) & trunk, dk, 0.0)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-W * 0.5, W * 0.4): c.face(c.poly([(cx + dx_ - 1.2, top + 1.0), (cx + dx_, top - 2.8), (cx + dx_ + 1.3, top + 1.0)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns') and not P.get('twigs'):
        hn = c.mat(f['horns'], 2)
        for dx_ in (-W * 0.5, W * 0.5): c.face(c.poly([(cx + dx_ - 1.0, top + 1.0), (cx + dx_, top - 2.6), (cx + dx_ + 1.0, top + 1.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def stump_frames(f, P, k=1.0):
    S_ = lambda **kw: stump(f, P, k, **kw)
    return [S_(), S_(sq=0.1, arms=0.2), S_(step=1, lean=0.5), S_(sq=-0.08, lean=0.5), S_(step=2, lean=0.5), S_(sq=-0.08, lean=0.5),
            S_(sq=0.2, lean=-1, arms=1.0, rear=1), S_(sq=-0.15, lean=2, arms=-0.6, mouth=1.0), S_(sq=0.15, lean=-1.5, squint=True, arms=0.4),
            S_(sq=0.3, lean=-2, arms=1.4, rear=2), S_(lean=1, arms=-0.2, mouth=0.4),
            S_(view='front'), S_(view='front', step=1), S_(view='back'), S_(view='back', step=2)]


# ------------------------------------------------------------------ gourd golem
def golem(f, k=1.0, step=0, lean=0.0, arms=0.0, grin=0.0, squint=False, view='side', crouch=0):
    S = 48; G = 45; c = SC(S, k, {'side': 3, 'front': 4, 'back': 5}[view])
    pm = c.mat(f['head'], 3, f.get('head_first')); rb = c.mat(f['rib'], 2, f.get('rib_first')); bd = c.mat(f['body'], 3, f.get('body_first'))
    vn = c.mat(f['vine'], 2, f.get('vine_first')); lf = c.mat(f['leaf'], 2, f.get('leaf_first')); gl = c.mat(f['glow'], 2, f.get('glow_first'))
    cx = 24.0 + lean; side = view == 'side'; hip_y = G - 8.0 + crouch
    for i, sgn in enumerate((-1, 1)):                                          # two legs of twisted vine, roots splayed at the foot
        up = 1 if (step == 1 and sgn > 0) or (step == 2 and sgn < 0) else 0
        sw = (1.6 * (1 if step == 1 else -1) * sgn) if (step and side) else 0
        far = side and sgn < 0
        lx = cx + sgn * (1.8 if side else 2.6)
        foot = (lx + sw, G - 1.0 - up)
        limb(c, [(lx, hip_y), ((lx + foot[0]) / 2.0 + 0.4 * sgn, (hip_y + foot[1]) / 2.0), foot], [2.8, 2.4, 2.2], vn, far=far, shade='flat', lit=0.45)
        for d in (-1.6, 0.0, 1.6): c.thin_line([foot, (foot[0] + d + (0.8 if side else 0), G - up)], PAL.col(f['vine'], 0 if far else 1))
    body = c.ellipse(cx, hip_y - 4.0, 4.8, 5.4) | c.ellipse(cx, hip_y - 8.6, 3.2, 2.8); c.sphere(body, bd, cx - 1.6, hip_y - 7.5, 5.4, 6.8)
    sh_y = hip_y - 9.0
    for sgn in (-1, 1):                                                       # arms of vine, a broad leaf at each shoulder
        if side and sgn < 0: ax0 = cx - 1.0
        else: ax0 = cx + sgn * 3.6
        a1 = (ax0 + sgn * (2.4 if not side else 3.0) + (arms * 2.0 if side else 0), sh_y + 4.8 - arms * 6.0)
        if side: a1 = (cx + 4.2 + arms * 2.4, sh_y + 4.6 - arms * 6.0) if sgn > 0 else (cx - 2.6, sh_y + 5.0)
        limb(c, [(ax0, sh_y + 1.0), a1], [2.6, 2.2], vn, far=(side and sgn < 0), shade='flat', lit=0.45)
        for d in (-1.0, 0.2, 1.4): c.thin_line([a1, (a1[0] + (sgn if not side else 1) * 1.4 + d * 0.3, a1[1] + 1.6 + d * 0.4)], PAL.col(f['vine'], 1))
        if not (side and sgn < 0):
            lx, ly = cx + sgn * 3.4, sh_y
            c.sphere(c.poly([(lx - sgn * 0.6, ly + 0.6), (lx + sgn * 3.8, ly - 2.4), (lx + sgn * 4.6, ly + 0.8), (lx + sgn * 1.4, ly + 2.0)]), lf, lx + sgn * 1.4, ly - 1, 3, 2, amb=0.3)
    # the pumpkin head
    hx, hy = cx + (0.8 if side else 0), sh_y - 6.2
    hm = c.ellipse(hx, hy, 7.6, 6.0); c.sphere(hm, pm, hx - 2.4, hy - 2.6, 8.4, 6.8, amb=0.2)
    for d in (-0.6, -0.2, 0.2, 0.6): c.fill(c.ellipse(hx + d * 7.6, hy, 0.6, 5.2) & hm, rb, 0.3)
    c.thin_line([(hx, hy - 5.6), (hx + 0.4, hy - 7.6), (hx + 2.0, hy - 8.4), (hx + 2.6, hy - 7.4)], PAL.col(f['vine'], 2))     # the curled stem
    if view != 'back':
        fx = hx + (1.8 if side else 0)
        for d in (-2.6, 2.6):
            x = fx + d
            if squint: c.fill(c.rect(x - 1.6, hy - 0.8, x + 1.6, hy + 0.4), gl, 0.8)
            else: c.fill(c.poly([(x - 1.8, hy + 0.2), (x + (1.0 if d < 0 else -1.0), hy - 2.4), (x + 1.8, hy + 0.2)]), gl, 0.8)
        gw = 4.6 + grin; gy = hy + 2.2
        c.fill(c.poly([(fx - gw, gy), (fx + gw, gy), (fx + gw * 0.7, gy + 2.0 + grin), (fx - gw * 0.7, gy + 2.0 + grin)]) & hm, gl, 0.8)
        c.fill(c.rect(fx - 0.8, gy - 0.4, fx + 1.0, gy + 1.0) & hm, pm, 0.6)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-4.0, 4.0): c.face(c.poly([(hx + dx_ - 1.1, hy - 4.2), (hx + dx_, hy - 7.8), (hx + dx_ + 1.2, hy - 4.2)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    return finish(c)


def golem_frames(f, P, k=1.0):
    S_ = lambda **kw: golem(f, k, **kw)
    return [S_(), S_(crouch=1, arms=0.1), S_(step=1), S_(crouch=-1, step=0), S_(step=2), S_(crouch=-1, step=0),
            S_(lean=-1, arms=1.0, crouch=1, grin=0.6), S_(lean=2, arms=-0.4, grin=1.0), S_(lean=-1.5, squint=True, arms=0.4),
            S_(lean=-2, arms=1.4, crouch=2, grin=0.8), S_(lean=1, arms=0.0, grin=0.4),
            S_(view='front'), S_(view='front', step=1), S_(view='back'), S_(view='back', step=2)]


STUMPKIN = dict(w=6.4, h=10.0, root_h=3.0, roots=((0.7, 3.4), (-0.7, 3.4), (0.35, 2.2), (-0.35, 2.2)), root_w=2.4, furrows=4, top_ry=2.0, arm_w=2.2,
                twigs=True, mouth_w=2.0, mouth_dy=3.6)
ROTSTUMP = dict(w=8.0, h=13.0, root_h=3.6, roots=((0.8, 4.0), (-0.8, 4.0), (0.4, 2.6), (-0.4, 2.6)), root_w=2.8, furrows=5, top_ry=2.4, arm_w=2.6,
                fingers=True, hollow=True, mouth_w=3.6, mouth_dy=4.2)

CAP_FORMS = [
    {'name': 'common', 'cap': 'cloth_red', 'cap_first': 1, 'stalk': 'cloth_white', 'stalk_first': 1, 'gill': 'fur_cream', 'gill_first': 2, 'wart': 'petal_white'},
    {'name': 'Wildmark', 'cap': 'cloth_brown', 'cap_first': 2, 'stalk': 'cloth_white', 'stalk_first': 1, 'gill': 'fur_cream', 'gill_first': 2, 'wart': 'fur_cream', 'spots2': 'cloth_brown'},
    {'name': 'Dusk', 'cap': 'cloth_purple', 'cap_first': 1, 'stalk': 'ui_slate', 'stalk_first': 2, 'gill': 'ui_slate', 'gill_first': 1, 'wart': 'magic_teal'},
    {'name': 'Ember', 'cap': 'fire', 'cap_first': 2, 'stalk': 'cloth_white', 'stalk_first': 1, 'gill': 'cloth_orange', 'gill_first': 2, 'wart': 'petal_yellow', 'spikes': 'ember'},
    {'name': 'Gilded', 'cap': 'gold', 'cap_first': 2, 'stalk': 'cloth_white', 'stalk_first': 2, 'gill': 'petal_yellow', 'gill_first': 2, 'wart': 'salt', 'horns': 'marble'},
]
STUMPKIN_FORMS = [
    {'name': 'common', 'bark': 'bark', 'bark_first': 2, 'wood': 'wood_light', 'wood_first': 2, 'dark': 'bark_dark', 'dark_first': 0, 'twig': 'bark', 'moss': 'leaf', 'moss_first': 3},
    {'name': 'Wildmark', 'bark': 'wood_dark', 'bark_first': 1, 'wood': 'wood_light', 'wood_first': 2, 'dark': 'bark_dark', 'dark_first': 0, 'twig': 'bark_dark', 'moss': 'leaf_dark', 'moss_first': 3},
    {'name': 'Pale', 'bark': 'bark_pale', 'bark_first': 2, 'wood': 'cloth_white', 'wood_first': 2, 'dark': 'stone', 'dark_first': 0, 'twig': 'bark_pale', 'moss': 'leaf_teal', 'moss_first': 2},
    {'name': 'Storm', 'bark': 'cloth_navy', 'bark_first': 1, 'wood': 'adamant', 'wood_first': 3, 'dark': 'coal', 'dark_first': 0, 'twig': 'petal_yellow', 'moss': 'petal_yellow', 'moss_first': 2, 'fins': 'petal_yellow'},
    {'name': 'Gilded', 'bark': 'gold', 'bark_first': 2, 'wood': 'salt', 'wood_first': 2, 'dark': 'brass', 'dark_first': 0, 'twig': 'brass', 'moss': 'leaf', 'moss_first': 3},
]
ROTSTUMP_FORMS = [{'name': 'enemy', 'bark': 'bark_dark', 'bark_first': 1, 'wood': 'wood', 'wood_first': 2, 'dark': 'coal', 'dark_first': 0, 'shoots': 'leaf', 'fungus': 'leaf_gold', 'eye_glow': 'fire'}]
GOLEM_FORMS = [
    {'name': 'common', 'head': 'cloth_orange', 'head_first': 1, 'rib': 'leaf_autumn', 'rib_first': 1, 'body': 'straw', 'body_first': 1, 'vine': 'leaf_dark', 'vine_first': 2, 'leaf': 'leaf', 'leaf_first': 2, 'glow': 'fire', 'glow_first': 3},
    {'name': 'Wildmark', 'head': 'leaf_red', 'head_first': 1, 'rib': 'berry', 'rib_first': 1, 'body': 'wheat', 'body_first': 2, 'vine': 'leaf_dark', 'vine_first': 2, 'leaf': 'leaf', 'leaf_first': 2, 'glow': 'fire', 'glow_first': 3},
    {'name': 'Pale', 'head': 'cloth_white', 'head_first': 1, 'rib': 'stone', 'rib_first': 2, 'body': 'salt', 'body_first': 1, 'vine': 'leaf_teal', 'vine_first': 2, 'leaf': 'leaf_teal', 'leaf_first': 2, 'glow': 'magic_teal', 'glow_first': 3},
    {'name': 'Ember', 'head': 'leaf_red', 'head_first': 1, 'rib': 'ember', 'rib_first': 1, 'body': 'rust', 'body_first': 1, 'vine': 'ember', 'vine_first': 1, 'leaf': 'fire', 'leaf_first': 2, 'glow': 'petal_yellow', 'glow_first': 3, 'spikes': 'fire'},
    {'name': 'Gilded', 'head': 'gold', 'head_first': 2, 'rib': 'brass', 'rib_first': 2, 'body': 'gold', 'body_first': 1, 'vine': 'brass', 'vine_first': 2, 'leaf': 'salt', 'leaf_first': 2, 'glow': 'salt', 'glow_first': 3},
]
SPECIES = {'capling': (None, CAP_FORMS, capling_frames), 'bark_stumpkin': (STUMPKIN, STUMPKIN_FORMS, stump_frames), 'foe_stump': (ROTSTUMP, ROTSTUMP_FORMS, stump_frames),
           'gourd_golem': (None, GOLEM_FORMS, golem_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=PAL.col('grass_forest', 4), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=PAL.col('grass_forest', 4), title=sid)
        rep = check_frames(sid, rs); b = used_box([im for fr in rs for im in fr[:6]])
        print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', b, 'field k', field_k(b))
        for r in rep:
            if not r['pass']: print(report_line(r))
