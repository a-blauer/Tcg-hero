# 0.92.0 (cr1): the Greenlands' insects and spiders: the Honey Beetle (Greenmeadow, 32 px), the Thorn Spider (Thornwood, 48 px), and two
# enemies: the Web Lurker (Thornwood, 48 px) and the Blight Hornet (Greenmeadow, 32 px).
# An insect has three parts, a head, a thorax and an abdomen, and SIX legs, all from the THORAX: the front pair reach forward, the middle
# pair out, the hind pair back; each rises to a knee and comes down to the ground. A spider has TWO parts, a small front part and a large
# round abdomen behind a narrow waist, and EIGHT legs, all from the FRONT part; each climbs to a knee higher than the body and comes down
# well out from it. Legs are thin: each is its own dark line (ART_GUIDE 4), the far ones a step darker.
# HONEY BEETLE: a dark head and thorax, two elbowed antennae, big eyes, a large abdomen banded amber and dark, two pairs of pale wings held
#   up and back; it stings with the tip of its abdomen. THORN SPIDER: dark violet, a round abdomen spotted pink with a row of thorns along
#   its top, two fangs, a cluster of eyes. WEB LURKER: a broad flat front with a cluster of red eyes and two curved fangs; the two front
#   pairs of legs much longer, held up and forward, ready to grab; the hind pairs short and planted; a fat pointed abdomen with short spikes
#   and red blotches. BLIGHT HORNET: on the wing: a broad head with big red eyes and elbowed antennae, a narrow waist, a long abdomen banded
#   black and yellow curled down and forward to a red sting; four narrow wings on top of the thorax; six thin legs hanging under it.
from art92_cr1_rig import *


def leg_line(c, pts, col):
    c.thin_line(pts, col)


# ------------------------------------------------------------------ beetle
def beetle_side(f, k=1.0, body=(0, 0), step=0, wings=0.0, sting=0.0, squint=False, crouch=0):
    S = 32; G = 29; bx, by = body[0], body[1] + crouch; layers = []
    tx, ty = 18.0 + bx, 22.4 + by                                       # the thorax
    lc_far = PAL.col(f['leg'], 0); lc = PAL.col(f['leg'], 1)
    c0 = SC(S, k, 2)
    sw = [(1.4, -1.0, 1.0), (-1.0, 1.0, -1.0)][step % 2] if step else (0, 0, 0)
    def legs(c, far, col):
        o = -0.8 if far else 0.6; s_ = -1 if far else 1
        for i, (dx_, foot_dx) in enumerate(((1.6, 4.4), (0.0, 0.8), (-1.6, -3.8))):
            hip = (tx + dx_ + o, ty + 1.4); foot = (tx + foot_dx + o + sw[i] * s_, G - (1 if (step and ((i % 2 == 0) == (step == 1)) and not far) else 0))
            knee = ((hip[0] + foot[0]) / 2.0 + (0.6 if i == 0 else (-0.6 if i == 2 else 0)), ty - 0.6)
            leg_line(c, [hip, knee, foot], col)
    legs(c0, True, lc_far); layers.append(flat(c0))
    # wings behind the body when raised
    c1 = SC(S, k, 3); wg = c1.mat(f['wing'], 2, f.get('wing_first'))
    wl = 4.6 + wings * 2.0
    for j, (a, l) in enumerate(((math.radians(-150 - wings * 25), wl), (math.radians(-165 - wings * 20), wl - 1.2))):
        base = (tx - 0.8, ty - 2.2); tip = (base[0] + math.cos(a) * l, base[1] + math.sin(a) * l)
        m = c1.ellipse((base[0] + tip[0]) / 2.0, (base[1] + tip[1]) / 2.0, l / 2.0 + 0.4, 1.4)
        c1.sphere(m, wg, base[0], base[1] - 1, 4, 2, amb=0.45, base=-0.12 * j)
    layers.append(flat(c1))
    c = SC(S, k, 4); sh = c.mat(f['shell'], 3, f.get('first')); bn = c.mat(f['band'], 2, f.get('band_first')); ey = c.mat(f['eye'], 2)
    # the abdomen, banded, its tip curling under to sting
    ax, ay = tx - 5.6, ty - 0.4 + sting * 1.2
    ab = c.ellipse(ax, ay, 5.2, 3.8); c.sphere(ab, bn, ax - 1, ay - 1.6, 5.6, 4.4)
    for dx_ in (-2.6, 0.2):
        c.fill(c.ellipse(ax + dx_ + 1.0, ay, 0.9, 4.0) & ab, sh, 0.32)
    if sting > 0:
        st_ = c.mat(f['sting'], 2); c.face(c.poly([(ax - 4.0, ay + 2.0), (ax - 5.8 + sting * 4.0, ay + 4.6 + sting), (ax - 3.0, ay + 2.6)]), st_, (0, 0.3, 1), amb=0.5)
    thx = c.ellipse(tx, ty, 2.8, 2.6); c.sphere(thx, sh, tx - 1, ty - 1.2, 3.2, 3)
    hx, hy = tx + 3.4, ty + 0.2
    c.sphere(c.ellipse(hx, hy, 2.2, 2.0), sh, hx - 0.6, hy - 0.8, 2.6, 2.4)
    if squint: c.put(hx + 0.6, hy - 0.4, PAL.col('ink', 1)); c.put(hx + 1.4, hy - 0.4, PAL.col('ink', 1))
    else: c.sphere(c.ellipse(hx + 0.8, hy - 0.4, 1.2, 1.2), ey, hx + 0.4, hy - 0.8, 1.6, 1.6, amb=0.5)
    c.thin_line([(hx + 1.2, hy - 1.8), (hx + 2.6, hy - 4.0), (hx + 4.4, hy - 4.4)], PAL.col(f['leg'], 1))         # elbowed antennae
    c.thin_line([(hx + 0.2, hy - 1.8), (hx + 0.8, hy - 4.4), (hx + 2.4, hy - 5.2)], PAL.col(f['leg'], 0))
    for dec in ('crystals', 'spikes'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-2.4, 0.4): c.face(c.poly([(ax + dx_ - 1.0, ay - 3.0), (ax + dx_, ay - 5.6), (ax + dx_ + 1.1, ay - 3.0)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(hx + 0.4, hy - 1.6), (hx + 2.2, hy - 3.6), (hx + 1.6, hy - 1.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    legs(c, False, lc)
    layers.append(flat(c))
    return compose(layers)


def beetle_front(f, k=1.0, step=0, back_view=False):
    """Toward you: the dark head low in front with two big eyes (a glint in each) and the antennae up and out; the thorax behind it, the
    banded abdomen showing above, the wings up either side, three thin legs a side fanned out to the ground. Away: the banded abdomen fills
    the middle, the sting at its tip, the wings above. 0.92.0: the legs spread so each reads (they had merged into a block)."""
    S = 32; G = 29; c = SC(S, k, 5 if back_view else 4); sh = c.mat(f['shell'], 3, f.get('first')); bn = c.mat(f['band'], 2, f.get('band_first'))
    wg = c.mat(f['wing'], 2, f.get('wing_first')); ey = c.mat(f['eye'], 2); mid = 16; ty = 22.4
    lc = PAL.col(f['leg'], 1)
    for sgn in (-1, 1):                                                          # the wings, up and out either side, behind everything
        c.sphere(c.poly([(mid + sgn * 1.4, ty - 3.4), (mid + sgn * 6.4, ty - 6.8), (mid + sgn * 7.0, ty - 5.0), (mid + sgn * 2.6, ty - 1.6)]), wg, mid + sgn * 4 - 1.0, ty - 6, 4, 3, amb=0.45)
    if back_view:
        ab = c.ellipse(mid, ty - 0.6, 4.2, 4.0); c.sphere(ab, bn, mid - 1, ty - 2.0, 5, 5)
        c.fill(c.ellipse(mid, ty - 0.6, 4.6, 1.0) & ab, sh, 0.32)                # one dark band across
        c.fill(c.ellipse(mid, ty + 2.6, 1.6, 1.2) & ab, sh, 0.32)                # and the dark tip with the sting
    else:
        ab = c.ellipse(mid, ty - 3.0, 3.8, 2.4); c.sphere(ab, bn, mid - 1, ty - 4.0, 4.4, 3)
        c.fill(c.ellipse(mid, ty - 2.6, 4.2, 0.9) & ab, sh, 0.32)                # the abdomen's dark band, seen over the thorax
        c.sphere(c.ellipse(mid, ty - 0.4, 3.0, 2.0), sh, mid - 1, ty - 1.4, 3.4, 2.6)
        hm = c.ellipse(mid, ty + 2.0, 2.8, 2.2); c.sphere(hm, sh, mid - 1, ty + 1.0, 3.2, 2.8, amb=0.35)
        for sgn in (-1, 1):
            c.fill(c.ellipse(mid + sgn * 1.5 - 0.5, ty + 1.6, 1.1, 1.1) & hm, ey, 0.3)
            c.put(mid + sgn * 1.5 - (1 if sgn < 0 else 0), ty + 1.0, PAL.col('salt', 2))      # a glint in each eye
        for sgn in (-1, 1): c.thin_line([(mid + sgn * 0.8 - 0.5, ty + 0.2), (mid + sgn * 2.2 - 0.5, ty - 2.6), (mid + sgn * 3.6 - 0.5, ty - 3.4)], lc)
    for sgn in (-1, 1):                                                          # three legs a side, each its own line
        for i, (hy_, kx, out) in enumerate(((0.4, 3.6, 4.4), (0.0, 5.0, 6.4), (-0.4, 6.2, 8.4))):
            up = 1 if (i % 2 == step % 2) and sgn > 0 else 0
            c.thin_line([(mid + sgn * 2.4 - 0.5, ty + hy_), (mid + sgn * kx - 0.5, ty - 0.6 - i * 0.6), (mid + sgn * out - 0.5, G - up)], lc)
    return finish(c)


def beetle_frames(f, P, k=1.0):
    S_ = lambda **kw: beetle_side(f, k, **kw)
    return [S_(), S_(body=(0, 1), wings=0.2), S_(step=1), S_(body=(0, -1), step=0), S_(step=2), S_(body=(0, -1), step=0),
            S_(body=(-1, 0), wings=0.8, sting=0.4, crouch=1), S_(body=(2, 0), wings=0.5, sting=1.0), S_(body=(-1, -1), wings=1.0, squint=True),
            S_(body=(-2, 0), wings=1.2, sting=0.6, crouch=1), S_(body=(1, 0), wings=0.3, sting=0.5),
            beetle_front(f, k, 0), beetle_front(f, k, 1), beetle_front(f, k, 0, True), beetle_front(f, k, 1, True)]


# ------------------------------------------------------------------ spiders
def spider_side(f, P, k=1.0, body=(0, 0), step=0, rear=0.0, fang=False, squint=False, crouch=0):
    """rear: the front legs lifted to strike (0 to 1)."""
    S = 48; G = 45; bx, by = body[0], body[1] + crouch; layers = []
    cx, cy = 27.0 + bx, 38.0 + by - P.get('lift', 0)                      # the front part (cephalothorax)
    ax, ay = cx - P['ab_dx'], cy - P['ab_dy']                             # the abdomen
    lc_far = PAL.col(f['leg'], 0); lc = PAL.col(f['leg'], 1)
    def legs(c, far, col):
        spec = P['legs']                                                  # (hip dx, knee dx, knee rise, foot dx, raise) for the four legs, front to back
        for i, (hx_, kx, kr, fx, raise_) in enumerate(spec):
            alt = ((i + step) % 2 == 0) if step else False
            r = raise_ + (rear * P.get('rear_up', 6) if i < P.get('rear_n', 1) else 0)
            sgn = 1 if fx > 0 else -1                                     # a far leg sits a little inside its near twin and lower at the knee
            hip = (cx + hx_ - (0.4 if far else 0), cy + 0.6)
            foot = (cx + fx - (sgn * 3.0 if far else 0) + (0.8 if alt and not far else 0), G - (1 if alt and not far else 0) - r)
            knee = (cx + kx - (sgn * 1.2 if far else 0), cy - kr + (1.4 if far else 0) - r * 0.4)
            pts = [hip, knee, foot]
            if P.get('thick') and i < 2 and not far:                      # the grabbing front legs: thick, their own dark line, a pale band at the knee
                c.thin_line(pts, col, w=2)
                if f.get('band'):
                    for d in (0, 1): c.thin[(int(c.X(knee[0])) + d, int(c.Y(knee[1])))] = PAL.col(f['band'], 2)
            else:
                leg_line(c, pts, col)
    c0 = SC(S, k, 2); legs(c0, True, lc_far); layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); ab_m = c.mat(f['abdomen'], 3, f.get('ab_first')); pt = c.mat(f['pat'], 2, f.get('pat_first'))
    am = c.ellipse(ax, ay, P['ab_r'][0], P['ab_r'][1])
    if P.get('pointed'): am |= c.poly([(ax - P['ab_r'][0] + 1.0, ay - 1.4), (ax - P['ab_r'][0] - 2.6, ay + 1.6), (ax - P['ab_r'][0] + 1.4, ay + 2.4)])
    c.sphere(am, ab_m, ax - 1.6, ay - 2.2, P['ab_r'][0] + 1.4, P['ab_r'][1] + 1.4)
    for (dx_, dy_, r_) in P['spots']: c.sphere(c.ellipse(ax + dx_, ay + dy_, r_, r_ * 0.8) & am, pt, ax + dx_ - 0.4, ay + dy_ - 0.4, r_ + 0.4, r_, amb=0.45)
    if f.get('thorns'):                                                    # thorns along the top of the abdomen
        th = c.mat(f['thorns'], 2)
        for dx_ in P['thorns']: c.face(c.poly([(ax + dx_ - 1.0, ay - P['ab_r'][1] + 1.2 + abs(dx_) * 0.15), (ax + dx_ - 0.6, ay - P['ab_r'][1] - 2.0 + abs(dx_) * 0.15), (ax + dx_ + 1.0, ay - P['ab_r'][1] + 1.2 + abs(dx_) * 0.15)]), th, (-0.5, -0.7, 0.5), amb=0.4)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-2.6, 0.0, 2.6): c.face(c.poly([(ax + dx_ - 1.1, ay - P['ab_r'][1] + 1.0), (ax + dx_, ay - P['ab_r'][1] - 2.4), (ax + dx_ + 1.2, ay - P['ab_r'][1] + 1.0)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    c.fill(c.ellipse(cx - P['ab_dx'] * 0.55, cy - P['ab_dy'] * 0.6 + 0.4, 1.2, 1.0), bd, 0.4)            # the narrow waist
    ct = c.ellipse(cx, cy, P['ct_r'][0], P['ct_r'][1]); c.sphere(ct, bd, cx - 1, cy - 1.2, P['ct_r'][0] + 1, P['ct_r'][1] + 1)
    ex, ey_ = cx + P['ct_r'][0] - 1.2, cy - 1.0                            # the eye cluster: two big, two small
    if squint:
        c.put(ex - 1, ey_ + 0.4, PAL.col('ink', 1)); c.put(ex, ey_ + 0.4, PAL.col('ink', 1))
    else:
        c.put(ex, ey_, PAL.col(*f['eye'])); c.put(ex - 1, ey_, PAL.col(*f['eye'])); c.put(ex - 0.6, ey_ - 1, PAL.col(f['eye'][0], max(0, f['eye'][1] - 1)))
    fg = PAL.col(f['fang'], -2)
    c.thin_line([(cx + P['ct_r'][0] - 0.4, cy + 1.0), (cx + P['ct_r'][0] + 0.6, cy + 2.4 + (1.0 if fang else 0))], fg)    # a fang
    legs(c, False, lc)
    layers.append(flat(c))
    return compose(layers)


def spider_front(f, P, k=1.0, step=0, back_view=False):
    """Toward you (or away): the front part in the middle with its eyes and fangs (away: the abdomen covers it), and eight legs fanned out like
    arches, four a side, each knee higher than the body and each foot further out than the last. 0.92.0: the legs spread so each reads."""
    S = 48; G = 45; c = SC(S, k, 5 if back_view else 4); bd = c.mat(f['body'], 3, f.get('first')); ab_m = c.mat(f['abdomen'], 3, f.get('ab_first'))
    pt = c.mat(f['pat'], 2, f.get('pat_first')); mid = 24; cy = 38.0 - P.get('lift', 0)
    lc = PAL.col(f['leg'], 1); lc_far = PAL.col(f['leg'], 0)
    for sgn in (-1, 1):                                                    # the back pairs first (a step darker), the front pairs over them
        for i in (3, 2, 1, 0):
            kx, kh, fx = ((4.2, 7.0, 6.4), (7.2, 7.4, 10.4), (10.2, 6.0, 14.0), (12.6, 3.6, 17.0))[i]
            alt = 1 if ((i + step) % 2 == 0 and sgn > 0) else 0
            pts = [(mid + sgn * 1.6 - 0.5, cy), (mid + sgn * kx - 0.5, cy - kh), (mid + sgn * fx - 0.5, G - alt)]
            thick = P.get('thick') and i < 2
            c.thin_line(pts, lc if i < 2 else lc_far, w=2 if thick else 1)
            if thick and f.get('band'):
                for d in (0, 1): c.thin[(int(c.X(mid + sgn * kx - 0.5)) + d, int(c.Y(cy - kh)))] = PAL.col(f['band'], 2)
    if back_view:
        am = c.ellipse(mid, cy - 2.4, P['ab_r'][0] - 0.6, P['ab_r'][1]); c.sphere(am, ab_m, mid - 1.4, cy - 4, P['ab_r'][0], P['ab_r'][1] + 1)
        for (dx_, dy_, r_) in P['spots'][:3]: c.sphere(c.ellipse(mid + dx_ * 0.6, cy - 2.4 + dy_, r_, r_ * 0.8) & am, pt, mid + dx_ * 0.6, cy - 2.6 + dy_, r_ + 0.4, r_, amb=0.45)
        if f.get('thorns'):
            th = c.mat(f['thorns'], 2)
            for dx_ in (-2.0, 0.0, 2.0): c.face(c.poly([(mid + dx_ - 1.0, cy - 2.4 - P['ab_r'][1] + 1.4), (mid + dx_, cy - 2.4 - P['ab_r'][1] - 1.8), (mid + dx_ + 1.0, cy - 2.4 - P['ab_r'][1] + 1.4)]), th, (-0.5, -0.7, 0.5), amb=0.4)
    else:
        am = c.ellipse(mid, cy - 4.2, P['ab_r'][0] - 0.8, P['ab_r'][1] - 0.6); c.sphere(am, ab_m, mid - 1.4, cy - 5.5, P['ab_r'][0], P['ab_r'][1])
        if f.get('thorns'):
            th = c.mat(f['thorns'], 2)
            for dx_ in (-2.0, 0.0, 2.0): c.face(c.poly([(mid + dx_ - 1.0, cy - 4.2 - P['ab_r'][1] + 1.6), (mid + dx_, cy - 4.2 - P['ab_r'][1] - 1.6), (mid + dx_ + 1.0, cy - 4.2 - P['ab_r'][1] + 1.6)]), th, (-0.5, -0.7, 0.5), amb=0.4)
        ct = c.ellipse(mid, cy, P['ct_r'][1] + 1.0, P['ct_r'][1]); c.sphere(ct, bd, mid - 1, cy - 1.2, P['ct_r'][1] + 1.8, P['ct_r'][1] + 1)
        ec = PAL.col(*f['eye'])
        for d in (-1.0, 1.0):                                              # two big eyes (2 x 2) and two small ones over them
            for dx_ in (0, 1):
                for dy_ in (0, 1): c.put(mid + d * 1.2 - 0.5 + dx_ - (1 if d < 0 else 0), cy - 1.0 + dy_, ec)
            c.put(mid + d * 2.6 - 0.5 - (1 if d < 0 else 0), cy - 2.2, PAL.col(f['eye'][0], max(0, f['eye'][1] - 1)))
        fg = PAL.col(f['fang'], -2)
        for sgn in (-1, 1): c.thin_line([(mid + sgn * 1.2 - 0.5, cy + 1.4), (mid + sgn * 0.8 - 0.5, cy + 3.0)], fg)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-2.6, 0.0, 2.6): c.face(c.poly([(mid + dx_ - 1.1, cy - 4.2 - P['ab_r'][1] + 1.0), (mid + dx_, cy - 4.2 - P['ab_r'][1] - 2.0), (mid + dx_ + 1.2, cy - 4.2 - P['ab_r'][1] + 1.0)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    return finish(c)


def spider_frames(f, P, k=1.0):
    S_ = lambda **kw: spider_side(f, P, k, **kw)
    return [S_(), S_(body=(0, 1)), S_(step=1), S_(body=(0, -1), step=0), S_(step=2), S_(body=(0, -1), step=0),
            S_(body=(-2, 1), rear=0.7, crouch=1), S_(body=(2, -1), rear=1.0, fang=True), S_(body=(-2, 0), rear=0.3, squint=True),
            S_(body=(-3, 1), rear=1.0, crouch=2), S_(body=(1, 0), rear=0.3),
            spider_front(f, P, k, 0), spider_front(f, P, k, 1), spider_front(f, P, k, 0, True), spider_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ hornet
def hornet_side(f, k=1.0, bob=0, wing=0, curl=0.0, squint=False, lunge=0):
    S = 32; bx, by = lunge, bob; layers = []
    tx, ty = 18.0 + bx, 15.0 + by
    c0 = SC(S, k, 2); wg0 = c0.mat(f['wing'], 2, f.get('wing_first'))
    def wings(c, wg, far):
        for j, (ang, L) in enumerate(((-128 - wing * 34, 7.2), (-148 - wing * 28, 5.4))):
            a = math.radians(ang + (8 if far else 0)); base = (tx - 0.6, ty - 2.0)
            tip = (base[0] + math.cos(a) * L, base[1] + math.sin(a) * L)
            c.sphere(c.ellipse((base[0] + tip[0]) / 2.0, (base[1] + tip[1]) / 2.0, L / 2.0 + 0.2, 1.2), wg, base[0], base[1] - 1, 4, 2, amb=0.5, base=-0.14 * j - (0.12 if far else 0))
    wings(c0, wg0, True); layers.append(flat(c0))
    c = SC(S, k, 3); sh = c.mat(f['shell'], 3, f.get('first')); bn = c.mat(f['band'], 2, f.get('band_first')); ey = c.mat(f['eye'], 2); st_ = c.mat(f['sting'], 2)
    lc = PAL.col(f['leg'], 1)
    for i, dx_ in enumerate((1.4, 0.0, -1.4)):                              # six thin legs hanging under the thorax
        c.thin_line([(tx + dx_, ty + 1.6), (tx + dx_ - 0.6, ty + 4.4), (tx + dx_ - 1.4 + (i - 1) * 0.4, ty + 7.0)], lc)
    # the abdomen: a long banded spindle curled down and forward to the red sting
    seg = [(tx - 3.2, ty + 0.6), (tx - 6.0, ty + 2.6 + curl), (tx - 6.8 + curl * 3.0, ty + 6.0 + curl * 1.4), (tx - 5.2 + curl * 5.4, ty + 8.6 + curl * 0.6)]
    rr = [2.6, 2.6, 2.0, 1.2]
    for i in range(len(seg)):
        m = c.ellipse(seg[i][0], seg[i][1], rr[i], rr[i]); c.sphere(m, bn if i % 2 == 0 else sh, seg[i][0] - 0.6, seg[i][1] - 0.8, rr[i] + 0.6, rr[i] + 0.6, amb=0.3)
    c.face(c.poly([(seg[-1][0] - 0.6, seg[-1][1] + 0.6), (seg[-1][0] + 2.6, seg[-1][1] + 2.4), (seg[-1][0] + 0.4, seg[-1][1] - 0.4)]), st_, (0, 0.3, 1), amb=0.55)
    c.sphere(c.ellipse(tx, ty, 2.8, 2.4), sh, tx - 1, ty - 1, 3.2, 2.8)
    hx, hy = tx + 3.6, ty + 0.4
    c.sphere(c.ellipse(hx, hy, 2.2, 2.2), bn, hx - 0.6, hy - 0.8, 2.6, 2.6)
    if squint: c.put(hx + 0.4, hy - 0.4, PAL.col('ink', 1)); c.put(hx + 1.2, hy - 0.4, PAL.col('ink', 1))
    else: c.sphere(c.ellipse(hx + 0.6, hy - 0.4, 1.3, 1.5), ey, hx + 0.3, hy - 0.8, 1.6, 1.8, amb=0.55)
    c.thin_line([(hx + 1.0, hy - 1.8), (hx + 2.0, hy - 4.0), (hx + 3.8, hy - 4.4)], lc)
    c.put(hx + 2.0, hy + 1.6, PAL.col('ink', 1))                                                 # the jaws
    layers.append(flat(c))
    c2 = SC(S, k, 4); wg2 = c2.mat(f['wing'], 2, f.get('wing_first')); wings(c2, wg2, False)
    im2 = flat(c2); layers.append(im2)
    return compose(layers, inner=[True, True, False])


def hornet_front(f, k=1.0, wing=0, back_view=False):
    S = 32; c = SC(S, k, 5 if back_view else 4); sh = c.mat(f['shell'], 3, f.get('first')); bn = c.mat(f['band'], 2, f.get('band_first'))
    ey = c.mat(f['eye'], 2); wg = c.mat(f['wing'], 2, f.get('wing_first')); st_ = c.mat(f['sting'], 2); mid = 16; ty = 15.0
    for sgn in (-1, 1):
        for j, (a, L) in enumerate(((-28 - wing * 20, 7.0), (-8 - wing * 16, 5.6))):
            r = math.radians(a); tip = (mid + sgn * (2.0 + math.cos(r) * L), ty - 2.0 + math.sin(r) * L)
            c.sphere(c.ellipse((mid + sgn * 2.0 + tip[0]) / 2.0, (ty - 2.0 + tip[1]) / 2.0, L / 2.0, 1.2), wg, mid, ty - 3, 5, 2, amb=0.5, base=-0.12 * j)
    lc = PAL.col(f['leg'], 1)
    for sgn in (-1, 1):
        for i, o in enumerate((1.0, 2.0, 3.0)): c.thin_line([(mid + sgn * 1.0, ty + 1.4), (mid + sgn * o, ty + 5.4 + i * 0.6)], lc)
    ab = [(mid, ty + 3.0, 2.4), (mid, ty + 5.6, 2.0), (mid, ty + 7.8, 1.3)]
    for i, (x, y, r) in enumerate(ab): c.sphere(c.ellipse(x, y, r, r), bn if i % 2 == 0 else sh, x - 0.6, y - 0.8, r + 0.6, r + 0.6, amb=0.3)
    c.face(c.poly([(mid - 0.8, ty + 8.6), (mid + 0.8, ty + 8.6), (mid, ty + 11.0)]), st_, (0, 0.3, 1), amb=0.55)
    c.sphere(c.ellipse(mid, ty, 2.6, 2.2), sh, mid - 1, ty - 1, 3, 2.6)
    if not back_view:
        c.sphere(c.ellipse(mid, ty - 1.6, 2.4, 2.2), bn, mid - 0.6, ty - 2.4, 2.8, 2.6)
        for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 1.6, ty - 1.8, 1.0, 1.4), ey, mid + sgn * 1.6 - 0.3, ty - 2.2, 1.4, 1.8, amb=0.55)
        for sgn in (-1, 1): c.thin_line([(mid + sgn * 0.8, ty - 3.4), (mid + sgn * 2.0, ty - 6.0)], lc)
    return finish(c)


def hornet_frames(f, P, k=1.0):
    S_ = lambda **kw: hornet_side(f, k, **kw)
    return [S_(wing=0), S_(wing=1, bob=1), S_(wing=0), S_(wing=1, bob=-1), S_(wing=0, bob=-1), S_(wing=1),
            S_(wing=1, curl=0.4, lunge=-2, bob=-1), S_(wing=0, curl=1.0, lunge=2, bob=1), S_(wing=1, squint=True, lunge=-2, bob=-1),
            S_(wing=1, curl=0.7, lunge=-3, bob=-2), S_(wing=0, curl=0.6, lunge=1),
            hornet_front(f, k, 0), hornet_front(f, k, 1), hornet_front(f, k, 0, True), hornet_front(f, k, 1, True)]


BEETLE_FORMS = [
    {'name': 'common', 'shell': 'bark_dark', 'first': 1, 'band': 'petal_yellow', 'band_first': 2, 'wing': 'petal_white', 'wing_first': 2, 'eye': 'coal', 'leg': 'bark_dark', 'sting': 'cloth_brown'},
    {'name': 'Wildmark', 'shell': 'bark_dark', 'first': 1, 'band': 'cloth_orange', 'band_first': 1, 'wing': 'petal_white', 'wing_first': 2, 'eye': 'coal', 'leg': 'bark_dark', 'sting': 'cloth_brown'},
    {'name': 'Pale', 'shell': 'stone', 'first': 2, 'band': 'cloth_white', 'band_first': 2, 'wing': 'petal_white', 'wing_first': 2, 'eye': 'berry', 'leg': 'stone', 'sting': 'stone'},
    {'name': 'Ember', 'shell': 'ember', 'first': 1, 'band': 'fire', 'band_first': 2, 'wing': 'cloth_orange', 'wing_first': 3, 'eye': 'petal_yellow', 'leg': 'ember', 'sting': 'fire', 'spikes': 'fire'},
    {'name': 'Gilded', 'shell': 'brass', 'first': 1, 'band': 'gold', 'band_first': 3, 'wing': 'salt', 'wing_first': 2, 'eye': 'coal', 'leg': 'brass', 'sting': 'salt', 'horns': 'marble'},
]
TSPIDER = dict(lift=1.0, ab_dx=7.0, ab_dy=2.4, ab_r=(5.4, 4.6), ct_r=(3.0, 2.6), spots=((-1.6, -0.6, 1.2), (1.4, 0.8, 1.0), (-2.6, 2.2, 0.9)), thorns=(-3.0, -0.6, 1.8),
               legs=((1.6, 7.0, 5.6, 15.0, 0), (0.6, 4.4, 6.8, 9.4, 0), (-0.4, -3.8, 6.6, -8.6, 0), (-1.4, -6.6, 5.0, -14.0, 0)), rear_n=1, rear_up=6)
LURKER = dict(lift=1.6, ab_dx=7.6, ab_dy=1.8, ab_r=(5.6, 4.2), ct_r=(3.6, 2.4), pointed=True, spots=((-1.6, -0.8, 1.3), (1.8, 0.6, 1.1), (-3.2, 1.4, 0.9)), thorns=(-3.6, -1.2, 1.2),
              legs=((2.0, 6.4, 9.6, 15.0, 6.0), (1.0, 5.0, 8.0, 12.0, 3.0), (-0.6, -3.6, 4.6, -8.4, 0), (-1.4, -6.0, 3.6, -12.6, 0)), rear_n=2, rear_up=3, thick=1.6)
TSPIDER_FORMS = [
    {'name': 'common', 'body': 'obsidian', 'first': 2, 'abdomen': 'cloth_purple', 'ab_first': 1, 'pat': 'cloth_pink', 'pat_first': 2, 'leg': 'obsidian', 'fang': 'salt', 'eye': ('magic_pink', 2), 'thorns': 'berry'},
    {'name': 'Wildmark', 'body': 'obsidian', 'first': 1, 'abdomen': 'berry', 'ab_first': 1, 'pat': 'cloth_black', 'pat_first': 2, 'leg': 'obsidian', 'fang': 'salt', 'eye': ('magic_pink', 2), 'thorns': 'leaf_dark'},
    {'name': 'Pale', 'body': 'stone', 'first': 2, 'abdomen': 'cloth_white', 'ab_first': 1, 'pat': 'cloth_pink', 'pat_first': 2, 'leg': 'stone', 'fang': 'salt', 'eye': ('petal_red', 2), 'thorns': 'cloth_pink'},
    {'name': 'Ember', 'body': 'ember', 'first': 1, 'abdomen': 'cloth_orange', 'ab_first': 1, 'pat': 'fire', 'pat_first': 3, 'leg': 'ember', 'fang': 'salt', 'eye': ('petal_yellow', 3), 'spikes': 'fire'},
    {'name': 'Gilded', 'body': 'brass', 'first': 1, 'abdomen': 'gold', 'ab_first': 2, 'pat': 'salt', 'pat_first': 2, 'leg': 'brass', 'fang': 'salt', 'eye': ('ink', 0), 'thorns': 'salt'},
]
LURKER_FORMS = [{'name': 'enemy', 'body': 'obsidian', 'first': 1, 'abdomen': 'cloth_purple', 'ab_first': 1, 'pat': 'cloth_red', 'pat_first': 2, 'leg': 'obsidian', 'band': 'cloth_red', 'fang': 'salt', 'eye': ('magic_red', 2), 'thorns': 'cloth_red'}]
HORNET_FORMS = [{'name': 'enemy', 'shell': 'cloth_black', 'first': 1, 'band': 'petal_yellow', 'band_first': 1, 'wing': 'petal_white', 'wing_first': 2, 'eye': 'cloth_red', 'leg': 'cloth_black', 'sting': 'cloth_red'}]

SPECIES = {'honey_beetle': (None, BEETLE_FORMS, beetle_frames), 'thorn_spider': (TSPIDER, TSPIDER_FORMS, spider_frames),
           'foe_lurker': (LURKER, LURKER_FORMS, spider_frames), 'foe_hornet': (None, HORNET_FORMS, hornet_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=PAL.col('grass_meadow', 4), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=PAL.col('grass_meadow', 4), title=sid)
        rep = check_frames(sid, rs); b = used_box([im for fr in rs for im in fr[:6]])
        print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', b, 'field k', field_k(b))
        for r in rep:
            if not r['pass']: print(report_line(r))
