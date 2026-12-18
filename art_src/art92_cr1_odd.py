# 0.92.0 (cr1): three more of the Greenlands' creatures: the Fern Raptor (Thornwood, 48 px), the Acorn Squirrel (Emberleaf Vale, 32 px) and
# the Gloom Bat (Thornwood, 32 px, a flier).
# FERN RAPTOR: a small running dinosaur on TWO legs; the body level, balanced over the hips by a long stiff tail held straight out behind;
#   long strong hind legs (thigh, shin, a long foot bone carried off the ground, three clawed toes); two small arms held in to the chest; a
#   long S-curved neck and a long narrow head with toothed jaws, the eye high; a crest of fern fronds from the crown down the neck and back;
#   dark stripes over the back and tail, a pale underside.
# ACORN SQUIRREL: it sits UP on its haunches: a pear-shaped body, widest at the hips; two big hind feet flat on the ground; two short arms
#   holding ONE acorn against its chest; a round head, a short muzzle, a big dark eye, two upright tufted ears; a huge bushy tail as big as
#   the body, rising from the rump and curling up and forward over the back. It throws its acorn.
# GLOOM BAT: a furry body no bigger than a fist, a small fox-like head with two large pointed ears and red eyes; TWO wings, each an arm
#   (shoulder, elbow, wrist) with long finger bones and a membrane between them, scalloped along the trailing edge; two small feet tucked
#   under; no tail. It is always on the wing: the game lifts it and bobs it, the sheet beats its wings.
from art92_cr1_rig import *


# ------------------------------------------------------------------ raptor
def raptor_side(f, k=1.0, body=(0, 0), step=0.0, lift=(0, 0), neck=0.0, mouth=False, squint=False, crouch=0, tail=0.0, arms=0.0, pounce=False):
    S = 48; G = 45; bx, by = body[0], body[1] + crouch; layers = []; U = dict(D=48, u=0.86)
    hipx, hipy = 21.0 + bx, 33.0 + by
    def leg(c, mat, ft, s_, up, far):
        foot = (hipx + 1.0 + s_ * 4.6, G - up)
        knee = (hipx + 2.6 + s_ * 1.6, hipy + 4.6 - up * 0.4)                  # the knee forward
        ankle = (foot[0] - 2.6 - (1.0 if up else 0), G - 3.6 - up)            # the long foot bone, off the ground
        m = limb(c, [(hipx, hipy), knee, ankle, (foot[0] - 0.6, foot[1] - 0.4)], [4.0, 2.6, 1.8, 1.6], mat, far=far, shade='flat', lit=0.48)
        col = PAL.col(f['claw'], 0 if far else 1)
        c.thin_line([(foot[0] - 0.6, foot[1] - 0.4), (foot[0] + 2.0, foot[1])], col); c.thin_line([(ankle[0] - 0.4, ankle[1] + 1.0), (ankle[0] - 1.4, ankle[1] + 2.0)], col)
        return m
    c0 = SC(S, k, 2, **U); bd0 = c0.mat(f['body'], 2, f.get('first'))
    leg(c0, bd0, None, -step, lift[1], True)
    c0.thin_line([(hipx + 8.2, hipy - 1.0), (hipx + 9.4, hipy + 1.6 - arms * 2), (hipx + 10.6, hipy + 2.0 - arms * 3)], PAL.col(f['body'], 1))     # the far arm
    layers.append(flat(c0))
    c = SC(S, k, 3, **U); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); st_ = c.mat(f['stripe'], 2, f.get('stripe_first'))
    fr = c.mat(f['frond'], 2, f.get('frond_first'))
    # the long stiff tail, straight out behind, the level body over the hips
    tpts = [(hipx - 2.0, hipy - 2.0), (hipx - 8.0, hipy - 2.4 - tail * 2), (hipx - 14.0, hipy - 2.2 - tail * 4), (hipx - 18.0, hipy - 1.4 - tail * 5)]
    tm = limb(c, tpts, [5.6, 4.0, 2.4, 1.2], bd, shade='cyl')
    body = c.ellipse(hipx + 3.0, hipy - 2.2, 7.0, 4.2); c.sphere(body, bd, hipx + 1, hipy - 4.5, 7.5, 4.6)
    c.sphere(c.ellipse(hipx + 4.6, hipy + 0.4, 5.0, 1.8) & body, bl, hipx + 4, hipy, 5.5, 2.2, amb=0.45)
    for (x_, w_) in ((-14.0, 1.0), (-9.6, 1.2), (-5.2, 1.4), (-1.0, 1.4), (3.0, 1.4)):          # dark stripes over the back and tail
        c.fill(c.poly([(hipx + x_ - w_, hipy - 8), (hipx + x_ + w_, hipy - 8), (hipx + x_ + w_ - 0.8, hipy - 3.2), (hipx + x_ - w_ - 0.8, hipy - 3.2)]) & (body | tm) & ~c.rect(-10, hipy - 1.2, 80, 80), st_, 0.35)
    leg(c, bd, None, step, lift[0], False)
    c.sphere(c.ellipse(hipx + 0.4, hipy + 0.4, 3.6, 3.8), bd, hipx - 0.6, hipy - 1, 4, 4.2)      # the big thigh
    # the S-curved neck and the long head
    n0 = (hipx + 8.6, hipy - 3.6); hx, hy = hipx + 13.0 + neck * 2.4, hipy - 12.6 + neck * 4.0 + (0 if not pounce else 3.0)
    nk = limb(c, [n0, (n0[0] + 3.4, n0[1] - 2.6), (hx - 2.0, hy + 3.0), (hx - 0.6, hy + 0.6)], [4.6, 3.6, 3.0, 3.0], bd, shade='cyl')
    c.fill(limb_mask(c, [(n0[0] + 1.0, n0[1] + 1.4), (n0[0] + 3.8, n0[1] - 0.6), (hx - 1.4, hy + 3.6)], [1.8, 1.6, 1.4]) & nk, bl, 0.55)
    head = c.ellipse(hx, hy, 2.8, 2.2) | c.poly([(hx + 0.6, hy - 2.0), (hx + 7.4, hy - 0.2), (hx + 7.2, hy + 1.0), (hx + 0.6, hy + 1.2)])
    c.sphere(head, bd, hx, hy - 1.4, 5, 2.6)
    jaw = c.poly([(hx - 0.6, hy + 0.6), (hx + 6.6, hy + 1.0 + (2.6 if mouth else 0)), (hx + 5.8, hy + 2.2 + (2.8 if mouth else 0)), (hx - 0.4, hy + 2.2)])
    c.face(jaw, bl, (0, 0.4, 1), amb=0.45)
    if mouth:
        c.fill(c.poly([(hx + 0.8, hy + 1.0), (hx + 7.0, hy + 1.0), (hx + 6.4, hy + 3.0), (hx + 0.8, hy + 1.8)]), c.mat('berry', 1, 1), 0.3)
        for tx_ in (hx + 3.0, hx + 5.0): c.put(tx_, hy + 1.0, PAL.col('salt', 3))
    else:
        for tx_ in (hx + 3.0, hx + 5.4): c.put(tx_, hy + 1.2, PAL.col('salt', 2))           # teeth along the jaw line
    if squint: c.put(hx + 0.6, hy - 1.0, PAL.col('ink', 1)); c.put(hx + 1.6, hy - 1.0, PAL.col('ink', 1))
    else: c.put(hx + 1.2, hy - 1.0, PAL.col(*f['eye'])); c.put(hx + 0.4, hy - 1.8, PAL.col(f['body'], 0)); c.put(hx + 1.4, hy - 1.8, PAL.col(f['body'], 0))
    # fern fronds from the crown down the neck and back
    for i, (px_, py_, ln) in enumerate(((hx - 1.4, hy - 1.8, 4.6), (hx - 3.0, hy + 1.6, 4.0), (n0[0] + 2.2, n0[1] - 2.2, 3.6), (n0[0] - 1.4, n0[1] - 0.6, 3.2), (hipx + 1.4, hipy - 6.0, 2.8))):
        a = math.radians(-130 - i * 6); tip = (px_ + math.cos(a) * ln, py_ + math.sin(a) * ln)
        fm = c.poly([(px_ - 0.8, py_ + 0.4), ((px_ + tip[0]) / 2.0 - 1.0, (py_ + tip[1]) / 2.0), tip, ((px_ + tip[0]) / 2.0 + 0.8, (py_ + tip[1]) / 2.0 + 0.6), (px_ + 0.8, py_ + 0.4)])
        c.face(fm, fr, (-0.4, -0.6, 0.6), amb=0.38 + 0.12 * (i % 2))
    # the near arm, small, held to the chest
    a0 = (hipx + 8.6, hipy - 1.0); a1 = (hipx + 10.0, hipy + 1.4 - arms * 2); a2 = (hipx + 11.6, hipy + 1.8 - arms * 3)
    c.thin_line([a0, a1, a2], PAL.col(f['body'], 1)); c.thin_line([a2, (a2[0] + 1.0, a2[1] + 1.0)], PAL.col(f['claw'], 1))
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-4.0, 0.0, 4.0): c.face(c.poly([(hipx + dx_ - 1.2, hipy - 5.6), (hipx + dx_, hipy - 9.2), (hipx + dx_ + 1.3, hipy - 5.6)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 0.4, hy - 1.6), (hx - 1.6, hy - 4.6), (hx + 0.8, hy - 1.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    return compose(layers)


def raptor_front(f, k=1.0, step=0, back_view=False):
    S = 48; G = 45; c = SC(S, k, 5 if back_view else 4, D=48, u=0.86)
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); fr = c.mat(f['frond'], 2, f.get('frond_first')); st_ = c.mat(f['stripe'], 2, f.get('stripe_first'))
    mid = 24
    for sgn in (-1, 1):
        up = 1 if (sgn > 0) == bool(step % 2) else 0
        limb(c, [(mid + sgn * 3.0, 33.0), (mid + sgn * 3.6, 38.0), (mid + sgn * 3.0, G - up)], [3.8, 2.4, 1.8], bd, shade='flat', lit=0.48)
        c.thin_line([(mid + sgn * 3.0 - 1.0, G - up), (mid + sgn * 3.0 + 1.0, G - up)], PAL.col(f['claw'], 1))
    if back_view:
        limb(c, [(mid, 31.0), (mid, 38.0), (mid + (1.6 if step % 2 else -1.6), 42.0)], [5.0, 3.6, 2.0], bd, shade='cyl')      # the tail, toward us
    c.sphere(c.ellipse(mid, 29.6, 5.0, 5.0), bd, mid - 1.6, 28, 5.6, 5.6)
    if not back_view: c.sphere(c.ellipse(mid, 30.6, 3.0, 3.8), bl, mid - 0.6, 29.6, 3.4, 4.2, amb=0.5)
    else:
        for dy_ in (-2.6, 0.0, 2.6): c.fill(c.rect(mid - 4.0, 29.6 + dy_, mid + 4.0, 30.8 + dy_) & (c.m == bd), st_, 0.35)
    nk = limb(c, [(mid, 26.6), (mid, 22.0), (mid, 18.8)], [4.0, 3.2, 3.0], bd, shade='cyl')
    hy = 17.6
    c.sphere(c.ellipse(mid, hy, 3.0, 2.6), bd, mid - 1, hy - 1, 3.4, 3)
    if not back_view:
        c.face(c.poly([(mid - 1.8, hy + 0.6), (mid + 1.8, hy + 0.6), (mid + 1.0, hy + 4.6), (mid - 1.0, hy + 4.6)]), bl, (0, 0.3, 1), amb=0.5)
        for sgn in (-1, 1): c.put(mid + sgn * 2.0 - (1 if sgn < 0 else 0), hy - 0.6, PAL.col(*f['eye']))
        for sgn in (-1, 1): c.thin_line([(mid + sgn * 4.0, 28.0), (mid + sgn * 5.0, 30.6)], PAL.col(f['body'], 1))
    for i, (dx_, h_) in enumerate(((-1.6, 3.8), (0.0, 4.8), (1.6, 3.8))):
        c.face(c.poly([(mid + dx_ - 1.0, hy - 1.6), (mid + dx_ * 2.0, hy - 1.6 - h_), (mid + dx_ + 1.0, hy - 1.6)]), fr, (-0.4, -0.6, 0.6), amb=0.38 + 0.12 * i)
    return finish(c)


def raptor_frames(f, P, k=1.0):
    S_ = lambda **kw: raptor_side(f, k, **kw)
    return [S_(), S_(body=(0, 1), neck=0.2, tail=0.1),
            S_(step=1.0, tail=0.1), S_(body=(0, -1), step=0.0, lift=(0, 2), neck=-0.1), S_(step=-1.0, tail=0.1), S_(body=(0, -1), step=0.0, lift=(2, 0), neck=-0.1),
            S_(body=(-2, 0), crouch=2, neck=0.6, tail=0.4, arms=0.6),                              # 6 wind-up: crouched, head down
            S_(body=(3, -3), step=1.6, lift=(3, 0), neck=0.3, mouth=True, pounce=True, arms=1.0, tail=-0.2),   # 7 strike: the leaping rake
            S_(body=(-2, 0), neck=-0.6, squint=True, tail=0.6),                                    # 8 hurt
            S_(body=(-3, 0), crouch=3, neck=0.8, tail=0.6, arms=0.8),                              # 9 deep wind-up
            S_(body=(1, 0), step=0.6, neck=0.2, tail=0.0),                                         # 10 follow-through
            raptor_front(f, k, 0), raptor_front(f, k, 1), raptor_front(f, k, 0, True), raptor_front(f, k, 1, True)]


# ------------------------------------------------------------------ squirrel
def squirrel_side(f, k=1.0, body=(0, 0), hop=0, lean=0.0, throw=0.0, squint=False, tail=0.0, crouch=0, arm_up=0.0):
    S = 32; G = 29; bx, by = body[0], body[1] + crouch - hop; layers = []
    cx, cy = 15.0 + bx + lean, 23.0 + by
    c0 = SC(S, k, 2); tl0 = c0.mat(f['tail'], 3, f.get('tail_first'))
    # the huge bushy tail, rising from the rump and curling up and forward over the back
    tpts = [(cx - 3.6, cy + 2.6), (cx - 7.6, cy - 1.0 + tail), (cx - 7.0, cy - 7.4 + tail), (cx - 3.4, cy - 10.4 + tail * 0.6), (cx - 0.4 + tail * 0.4, cy - 9.0)]
    for i, (x, y) in enumerate(tpts):
        r = [2.0, 3.0, 3.6, 3.2, 2.4][i]; c0.sphere(c0.ellipse(x, y, r, r), tl0, x - 1.0, y - 1.0, r + 0.8, r + 0.8, amb=0.25)
    if f.get('tail_tip'):
        tt = c0.mat(f['tail_tip'], 2); x, y = tpts[-1]; c0.fill(c0.ellipse(x + 0.4, y, 1.6, 1.6) & (c0.m == tl0), tt, 0.6)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); ac = c.mat(f['acorn'], 2, f.get('acorn_first')); cp = c.mat(f['cap'], 2)
    # the big hind foot flat on the ground, the pear-shaped body sitting up
    c.sphere(c.ellipse(cx + 1.4, G - 0.8 + (0 if not hop else 0), 3.0, 1.2), bd, cx + 1, G - 1.2, 3.2, 1.4, amb=0.3)
    body = c.ellipse(cx - 0.4, cy + 1.6, 4.4, 4.8) | c.ellipse(cx + 0.6, cy - 2.6, 3.0, 3.0)
    c.sphere(body, bd, cx - 1.6, cy - 1.6, 5, 5.6)
    c.sphere(c.ellipse(cx + 1.6, cy + 0.6, 2.2, 3.6) & body, bl, cx + 1.2, cy, 2.6, 4, amb=0.5)
    c.sphere(c.ellipse(cx - 0.8, cy + 3.0, 3.0, 2.6) & body, bd, cx - 1.6, cy + 2, 3.4, 3, amb=0.3)             # the haunch
    # arms and the acorn against the chest (thrown forward on the strike)
    ax, ay = cx + 3.0 + throw * 4.0, cy - 0.6 - throw * 2.0 - arm_up * 3.0
    c.thin_line([(cx + 1.4, cy - 2.0), (ax - 0.6, ay + 0.6)], PAL.col(f['body'], 1))
    if throw < 0.9:
        c.sphere(c.ellipse(ax, ay + 0.6, 1.3, 1.5), ac, ax - 0.4, ay, 1.6, 1.8, amb=0.4)
        c.fill(c.ellipse(ax, ay - 0.6, 1.4, 0.8), cp, 0.4)
    # the head: round, a short muzzle, a big dark eye, two tufted ears
    hx, hy = cx + 2.0 + lean * 0.5, cy - 6.8
    c.sphere(c.ellipse(hx, hy, 3.2, 3.0), bd, hx - 1, hy - 1, 3.6, 3.4)
    c.sphere(c.ellipse(hx + 2.8, hy + 0.8, 1.6, 1.3), bd, hx + 2.4, hy + 0.4, 1.8, 1.6, amb=0.35)
    c.fill(c.ellipse(hx + 1.6, hy + 1.8, 1.8, 0.9), bl, 0.6)
    c.put(hx + 4.0, hy + 0.4, PAL.col('ink', 1))
    if squint: c.put(hx + 0.6, hy - 0.4, PAL.col('ink', 1)); c.put(hx + 1.6, hy - 0.4, PAL.col('ink', 1))
    else: c.fill(c.ellipse(hx + 1.2, hy - 0.4, 0.9, 1.1), c.mat('ink', 1, 1), 0.5); c.put(hx + 0.8, hy - 1.0, PAL.col('salt', 3))
    for i, dx_ in enumerate((-1.6, 0.2)):                                     # two upright ears with tufts
        em = c.poly([(hx + dx_ - 1.0, hy - 2.0), (hx + dx_ - 0.2, hy - 5.4), (hx + dx_ + 1.0, hy - 2.2)]); c.face(em, bd, (-0.3, -0.6, 0.7), amb=0.32 - 0.12 * (i == 0))
        c.thin_line([(hx + dx_ - 0.2, hy - 5.4), (hx + dx_ - 0.6, hy - 6.4)], PAL.col(f['body'], 1))
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-2.0, 0.6): c.face(c.poly([(cx + dx_ - 1.0, cy - 4.0), (cx + dx_ - 0.4, cy - 6.6), (cx + dx_ + 1.0, cy - 4.0)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(hx + 0.8, hy - 2.4), (hx + 1.8, hy - 4.6), (hx + 2.2, hy - 2.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    return compose(layers)


def squirrel_front(f, k=1.0, step=0, back_view=False):
    S = 32; G = 29; c = SC(S, k, 5 if back_view else 4)
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); tl = c.mat(f['tail'], 3, f.get('tail_first')); ac = c.mat(f['acorn'], 2, f.get('acorn_first')); cp = c.mat(f['cap'], 2)
    mid = 16; up = step % 2
    sx = -1 if back_view else 1
    for i, (x, y, r) in enumerate(((mid + sx * 4.6, 24.0, 2.6), (mid + sx * 6.0, 19.4, 3.2), (mid + sx * 5.0, 14.6, 3.0), (mid + sx * 2.6, 12.4, 2.4))):
        c.sphere(c.ellipse(x, y - up * 0.5, r, r), tl, x - 1, y - 1, r + 0.8, r + 0.8, amb=0.25)
    for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 2.6, G - 0.8, 2.0, 1.1), bd, mid + sgn * 2.6 - 0.5, G - 1.2, 2.2, 1.3, amb=0.3)
    c.sphere(c.ellipse(mid, 23.0, 4.2, 5.0), bd, mid - 1.4, 21, 4.8, 5.6)
    if back_view:
        c.sphere(c.ellipse(mid + 0.4, 20.0, 2.0, 4.0), tl, mid, 19, 2.4, 4.4, amb=0.3)
    else:
        c.sphere(c.ellipse(mid, 23.6, 2.6, 3.8), bl, mid - 0.6, 22.6, 3, 4.2, amb=0.5)
        c.sphere(c.ellipse(mid, 21.6, 1.4, 1.6), ac, mid - 0.4, 21, 1.7, 1.9, amb=0.4); c.fill(c.ellipse(mid, 20.4, 1.5, 0.8), cp, 0.4)
        for sgn in (-1, 1): c.thin_line([(mid + sgn * 2.6, 19.6), (mid + sgn * 1.2, 21.4)], PAL.col(f['body'], 1))
    hy = 15.4
    c.sphere(c.ellipse(mid, hy, 3.4, 3.0), bd, mid - 1, hy - 1, 3.8, 3.4)
    for sgn in (-1, 1):
        em = c.poly([(mid + sgn * 1.2, hy - 2.2), (mid + sgn * 2.4, hy - 5.6), (mid + sgn * 3.2, hy - 1.6)]); c.face(em, bd, (-0.3 * sgn, -0.6, 0.7), amb=0.32)
        c.thin_line([(mid + sgn * 2.4, hy - 5.6), (mid + sgn * 2.8, hy - 6.6)], PAL.col(f['body'], 1))
    if not back_view:
        c.fill(c.ellipse(mid, hy + 1.4, 1.8, 1.2), bl, 0.6); c.put(mid - 1, hy + 0.8, PAL.col('ink', 1)); c.put(mid, hy + 0.8, PAL.col('ink', 1))
        for sgn in (-1, 1): c.fill(c.ellipse(mid + sgn * 1.8, hy - 0.6, 0.8, 1.0), c.mat('ink', 1, 1), 0.5)
    return finish(c)


def squirrel_frames(f, P, k=1.0):
    S_ = lambda **kw: squirrel_side(f, k, **kw)
    return [S_(), S_(body=(0, 1), tail=0.6),
            S_(crouch=1, lean=-0.4, tail=0.4), S_(hop=2, lean=0.8, tail=-0.6), S_(hop=3, lean=1.2, tail=-1.0), S_(hop=1, lean=0.6, tail=0.6),   # bounds
            S_(lean=-1.0, arm_up=1.0, tail=0.8, crouch=1), S_(lean=1.2, throw=1.0, tail=-0.4), S_(lean=-1.0, squint=True, tail=1.0),
            S_(lean=-1.4, arm_up=1.4, tail=1.0, crouch=2), S_(lean=0.6, throw=0.6),
            squirrel_front(f, k, 0), squirrel_front(f, k, 1), squirrel_front(f, k, 0, True), squirrel_front(f, k, 1, True)]


# ------------------------------------------------------------------ bat
def bat(f, k=1.0, flap=0.0, dive=0.0, squint=False, view='side', mouth=False, lean=0.0):
    """flap: wing angle (-1 down to 1 up). Drawn hovering in the middle of the frame; the game lifts and bobs it."""
    S = 32; c = SC(S, k, {'side': 3, 'front': 4, 'back': 5}[view])
    bd = c.mat(f['body'], 3, f.get('first')); wg = c.mat(f['wing'], 2, f.get('wing_first')); bn = f['wing']
    cx, cy = 16.0 + lean + dive * 2.0, 20.0 + dive * 1.4
    side = view == 'side'
    spans = ((-1, 0.55 if side else 1.0), (1, 1.0))
    for sgn, sc_ in spans:                                                      # two wings: arm, finger bones, scalloped membrane
        sh = (cx + sgn * 1.4, cy - 1.0)
        up = flap * 4.6 - dive * 2.0
        el = (sh[0] + sgn * 3.6 * sc_, sh[1] - 1.4 - up * 0.5)
        wr = (sh[0] + sgn * 7.0 * sc_, sh[1] - 2.0 - up)
        tips = [(wr[0] + sgn * 2.6 * sc_, wr[1] - 1.6 - up * 0.3), (wr[0] + sgn * 1.4 * sc_, wr[1] + 3.0), (wr[0] - sgn * 1.2 * sc_, wr[1] + 4.6)]
        mem = c.poly([sh, el, wr, tips[0], (tips[0][0] - sgn * 0.6, tips[0][1] + 2.6), tips[1], (tips[1][0] - sgn * 1.4 * sc_, tips[1][1] + 0.2), tips[2], (cx + sgn * 1.0, cy + 2.4)])
        c.sphere(mem, wg, sh[0] - sgn * 1, sh[1] - 2, 6, 4, amb=0.3, base=-(0.14 if (side and sgn < 0) else 0))
        col = PAL.col(bn, 0)
        c.thin_line([sh, el, wr], col)
        for t in tips: c.thin_line([wr, t], col)
    c.sphere(c.ellipse(cx, cy, 3.0, 3.4), bd, cx - 1, cy - 1.4, 3.4, 3.8)
    if view != 'back':
        hx, hy = cx + (1.6 if side else 0), cy - 3.4
        c.sphere(c.ellipse(hx, hy, 2.4, 2.2), bd, hx - 0.8, hy - 1, 2.8, 2.6)
        for sgn in ((-1, 1) if not side else (-1, 1)):                        # two big pointed ears
            ex = hx + sgn * 1.4 - (0.6 if side else 0)
            c.face(c.poly([(ex - 1.0, hy - 1.2), (ex + sgn * 0.6, hy - 4.6), (ex + 1.0, hy - 1.4)]), bd, (-0.3 * sgn, -0.6, 0.7), amb=0.3 - (0.14 if side and sgn < 0 else 0))
        if side: c.sphere(c.ellipse(hx + 2.2, hy + 0.6, 1.2, 0.9), bd, hx + 2, hy + 0.2, 1.4, 1.2, amb=0.35)
        eyes = ((hx + 1.0,),) if side else ((hx - 1.2,), (hx + 1.2,))
        for (ex,) in eyes:
            if squint: c.put(ex - 0.5, hy - 0.2, PAL.col('ink', 1)); c.put(ex + 0.5, hy - 0.2, PAL.col('ink', 1))
            else: c.put(ex, hy - 0.4, PAL.col(*f['eye']))
        if mouth: c.put(hx + (2.4 if side else 0), hy + 1.4, PAL.col('salt', 3))
    else:
        hx, hy = cx, cy - 3.2
        c.sphere(c.ellipse(hx, hy, 2.4, 2.2), bd, hx - 0.8, hy - 1, 2.8, 2.6)
        for sgn in (-1, 1): c.face(c.poly([(hx + sgn * 1.4 - 1.0, hy - 1.2), (hx + sgn * 2.0, hy - 4.6), (hx + sgn * 1.4 + 1.0, hy - 1.4)]), bd, (-0.3 * sgn, -0.6, 0.7), amb=0.3)
    for sgn in (-1, 1): c.put(cx + sgn * 0.8 - (1 if sgn < 0 else 0), cy + 3.4, PAL.col(f['body'], 1))        # two small feet tucked under
    for dec in ('crystals', 'spikes', 'fins', 'moss'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            if dec == 'moss': c.sphere(c.ellipse(cx - 0.6, cy - 2.2, 2.0, 1.0), dm, cx - 1, cy - 2.6, 2.2, 1.2, amb=0.3)
            else: c.face(c.poly([(cx - 1.4, cy - 2.4), (cx - 0.4, cy - 5.0), (cx + 0.6, cy - 2.4)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(cx + 0.6, cy - 5.4), (cx + 1.2, cy - 7.4), (cx + 1.8, cy - 5.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def bat_frames(f, P, k=1.0):
    S_ = lambda **kw: bat(f, k, **kw)
    return [S_(flap=1.0), S_(flap=-0.4), S_(flap=1.0), S_(flap=0.3), S_(flap=-0.8), S_(flap=0.3),
            S_(flap=1.2, lean=-1.5), S_(flap=-0.6, dive=1.0, mouth=True, lean=1.5), S_(flap=0.6, squint=True, lean=-1.5), S_(flap=1.4, lean=-2.0), S_(flap=-0.2, dive=0.5, lean=0.5),
            S_(view='front', flap=1.0), S_(view='front', flap=-0.4), S_(view='back', flap=1.0), S_(view='back', flap=-0.4)]


RAPTOR_FORMS = [
    {'name': 'common', 'body': 'leaf', 'first': 2, 'belly': 'reed', 'belly_first': 3, 'stripe': 'leaf_dark', 'stripe_first': 2, 'frond': 'leaf', 'frond_first': 4, 'claw': 'bark_pale', 'eye': ('petal_yellow', 2)},
    {'name': 'Wildmark', 'body': 'cloth_teal', 'first': 1, 'belly': 'reed', 'belly_first': 3, 'stripe': 'leaf_dark', 'stripe_first': 1, 'frond': 'leaf_teal', 'frond_first': 2, 'claw': 'bark_pale', 'eye': ('petal_yellow', 2)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'belly_first': 2, 'stripe': 'cloth_purple', 'stripe_first': 1, 'frond': 'magic_pink', 'frond_first': 1, 'claw': 'stone', 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'ice', 'first': 1, 'belly': 'snow', 'belly_first': 4, 'stripe': 'water', 'stripe_first': 3, 'frond': 'crystal_blue', 'frond_first': 2, 'claw': 'slate', 'eye': ('cloth_navy', 0), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 2, 'stripe': 'brass', 'stripe_first': 2, 'frond': 'salt', 'frond_first': 2, 'claw': 'brass', 'eye': ('ink', 0), 'horns': 'marble'},
]
SQUIRREL_FORMS = [
    {'name': 'common', 'body': 'fur_fox', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'tail': 'fur_fox', 'tail_first': 1, 'acorn': 'wood', 'acorn_first': 3, 'cap': 'bark'},
    {'name': 'Wildmark', 'body': 'grass_autumn', 'first': 3, 'belly': 'wheat', 'belly_first': 3, 'tail': 'grass_autumn', 'tail_first': 3, 'acorn': 'wood', 'acorn_first': 3, 'cap': 'bark', 'tail_tip': 'wheat'},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'belly_first': 2, 'tail': 'cloth_navy', 'tail_first': 1, 'acorn': 'petal_blue', 'acorn_first': 2, 'cap': 'cloth_navy'},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'belly': 'adamant', 'belly_first': 3, 'tail': 'cloth_navy', 'tail_first': 1, 'acorn': 'petal_yellow', 'acorn_first': 2, 'cap': 'cloth_navy', 'fins': 'petal_yellow', 'tail_tip': 'petal_yellow'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 2, 'tail': 'gold', 'tail_first': 2, 'acorn': 'salt', 'acorn_first': 2, 'cap': 'brass', 'horns': 'marble'},
]
BAT_FORMS = [
    {'name': 'common', 'body': 'obsidian', 'first': 1, 'wing': 'cloth_purple', 'wing_first': 1, 'eye': ('magic_red', 2)},
    {'name': 'Wildmark', 'body': 'obsidian', 'first': 2, 'wing': 'berry', 'wing_first': 1, 'eye': ('magic_red', 2)},
    {'name': 'Dusk', 'body': 'coal', 'first': 1, 'wing': 'leaf_dark', 'wing_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'wing': 'leaf_blossom', 'wing_first': 1, 'eye': ('leaf', 4), 'moss': 'leaf'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'wing': 'brass', 'wing_first': 2, 'eye': ('ink', 0), 'horns': 'marble'},
]
SPECIES = {'fern_raptor': (None, RAPTOR_FORMS, raptor_frames), 'acorn_squirrel': (None, SQUIRREL_FORMS, squirrel_frames), 'gloom_bat': (None, BAT_FORMS, bat_frames)}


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
