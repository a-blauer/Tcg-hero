# 0.92.0 (cr3): the Bone Barrens' creatures of bone.
# BONE HOUND (foe_bonehound, an enemy, 48 px): a dog's skeleton that still fetches: a long skull with cold glowing sockets and a jaw that
#   drops, a chain of neck bones, a spine of round vertebrae with short spines along the top, four ribs a side hanging from it, a
#   pelvis, four legs of bones with knobbed joints (front legs drop from a shoulder blade; hind legs bend back at the hock), a
#   tail of small vertebrae. Everything joined; the ground shows through between the bones.
# RIB STALKER (rib_stalker, 48 px): a small two-legged raptor, body level over strong hind legs (thigh, shin back, long foot bone
#   forward, three clawed toes), a long stiff tail, a curved neck, a long toothed head, two small three-clawed arms, red-brown hide with
#   darker stripes; it WEARS a pale horned skull over its head like a helmet (its own eye glints in the socket) and a cage of pale ribs
#   strapped round its chest (four a side). It leaps.
# OSSUARY WALKER (bone_colossus, 64 px): a towering man-shape of pale bones, all joined: two legs (thigh, shin, a knob knee, three toe
#   bones), a broad pelvis, a spine of round vertebrae, a five-rib ribcage with a violet light inside, long arms from a collarbone
#   ending in three claw bones, and the horned skull of a great beast with violet-lit sockets and two horns curving out and up. It slams.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you,
# 13-14 away. Side frames face right.
from art92_cr3_rig import *


def bone(c, a, b, w, mat, knob=True, far=False, light=None):
    """One bone from a to b (base px): a shaft w wide with a round knob at each end, lit from the top left; one flat tone if thin."""
    m = limb(c, [a, b], [w, w], mat, far=far)
    if knob:
        for p in (a, b):
            km = c.ellipse(p[0], p[1], w * 0.5 + 0.55, w * 0.5 + 0.55); c.sphere(km, mat, p[0] - 0.5, p[1] - 0.5, w * 0.5 + 1, w * 0.5 + 1, base=-0.2 if far else 0.0)
            m |= km
    return m


def vertebrae(c, pts, r, mat, spines=0.0, far=False):
    """A chain of round vertebrae along pts, each a small ball, a short spine up off each when spines > 0."""
    m = c.blank()
    for i, (x, y) in enumerate(pts):
        rr = r[i] if isinstance(r, (list, tuple)) else r
        vm = c.ellipse(x, y, rr, rr * 0.9); c.sphere(vm, mat, x - 0.4, y - 0.5, rr + 0.6, rr + 0.6, base=-0.2 if far else 0.0); m |= vm
        if spines > 0 and i % 2 == 0: m |= limb(c, [(x, y - rr + 0.3), (x - 0.6, y - rr - spines)], [1.0, 0.8], mat, far=far)
    return m


def rib(c, top, length, bend, mat, w=1.2, far=False):
    """A rib hanging from the spine: a curve down and a little forward."""
    pts = bez(top, (top[0] + bend, top[1] + length * 0.55), (top[0] + bend * 0.4, top[1] + length), 6)
    return limb(c, pts, [w] * len(pts), mat, far=far)


# ------------------------------------------------------------------ the bone hound
def hound_side(f, P, k=1.0, body=(0, 0), legs=((1, -1), (-1, 1)), lift=(0, 0, 0, 0), head=(0, 0), jaw=0.0, tail=0.0, crouch=0, squint=False, stretch=0.0):
    S = 48; G = 45; bx, by = body[0], body[1] + crouch; layers = []
    shx, hpx = 29.0 + bx + stretch, 15.0 + bx - stretch * 0.5; sy = 31.0 + by
    (nf, nh), (ff, fh) = legs
    def legs_of(c_, mat, far):
        o = -1.2 if far else 0.0
        for front, (dx, up) in ((True, (ff if far else nf, lift[2] if far else lift[0])), (False, (fh if far else nh, lift[3] if far else lift[1]))):
            if front:
                sc = (shx - 1.0 + o, sy - 1.0); el = (shx - 1.4 + o, sy + 4.6); wr = (shx - 0.4 + o + dx * 0.6 + up * 0.8, G - 3.6 - up); ft = (shx + 0.4 + o + dx, G - up)
                bone(c_, sc, el, 1.8, mat, far=far); bone(c_, el, wr, 1.5, mat, far=far); bone(c_, wr, ft, 1.3, mat, knob=False, far=far)
                c_.fill(c_.rect(ft[0] - 0.4, ft[1], ft[0] + 2.0, ft[1] + 1), mat, 0.42 - (0.2 if far else 0))
            else:
                hp = (hpx + o, sy + 0.6); kn = (hpx + 2.4 + o, sy + 5.2); hk = (hpx - 0.8 + o + dx * 0.5 - up * 0.4, G - 4.4 - up * 0.6); ft = (hpx + 0.6 + o + dx, G - up)
                bone(c_, hp, kn, 2.0, mat, far=far); bone(c_, kn, hk, 1.5, mat, far=far); bone(c_, hk, ft, 1.3, mat, knob=False, far=far)
                c_.fill(c_.rect(ft[0] - 0.4, ft[1], ft[0] + 2.0, ft[1] + 1), mat, 0.42 - (0.2 if far else 0))
    c0 = SC(S, k, 2); bn0 = c0.mat(f['bone'], 3, f.get('first')); legs_of(c0, bn0, True)
    for i in range(4): rib(c0, (shx - 2.4 - i * 2.2 - 0.6, sy + 0.2), 6.0 - i * 0.6, 1.2, bn0, w=1.1, far=True)
    layers.append(flat(c0))
    c = SC(S, k, 4); bn = c.mat(f['bone'], 3, f.get('first')); gl = c.mat(f['glow'], 2, f.get('glow_first'))
    # the tail, the spine and the pelvis
    tpts = bez((hpx - 1.6, sy - 0.4), (hpx - 5.0, sy - 2.0 - tail * 2.0), (hpx - 8.0, sy - 1.0 - tail * 5.0), 6)
    vertebrae(c, tpts, [1.1 - 0.1 * i for i in range(6)], bn)
    spine = bez((hpx, sy), ((hpx + shx) / 2.0, sy - 1.4), (shx, sy - 0.2), 8)
    vertebrae(c, spine, 1.3, bn, spines=P.get('spines', 1.4))
    c.sphere(c.poly([(hpx - 2.4, sy - 1.0), (hpx + 2.4, sy - 1.4), (hpx + 1.6, sy + 2.0), (hpx - 1.6, sy + 2.4)]), bn, hpx - 1, sy - 1, 3, 3)
    for i in range(4): rib(c, (shx - 2.4 - i * 2.2, sy + 0.4), 6.4 - i * 0.6, 1.4, bn, w=1.2)
    legs_of(c, bn, False)
    # the neck and the skull: sockets alight; the jaw drops to bite
    hx, hy = shx + 6.4 + head[0] + stretch, sy - 5.0 + head[1]
    vertebrae(c, bez((shx + 0.6, sy - 0.8), (shx + 3.0, sy - 3.6), (hx - 2.4, hy + 0.6), 4), 1.2, bn)
    skull = c.poly([(hx - 2.8, hy - 1.6), (hx - 0.4, hy - 2.8), (hx + 2.0, hy - 1.8), (hx + 5.6, hy - 0.4), (hx + 5.6, hy + 0.8), (hx - 2.4, hy + 1.6)])
    c.sphere(skull, bn, hx - 1, hy - 2, 5, 3)
    jw = c.poly([(hx - 1.6, hy + 1.0), (hx + 5.0, hy + 1.2 + jaw * 2.2), (hx + 4.6, hy + 2.2 + jaw * 2.6), (hx - 1.0, hy + 2.4)]); c.face(jw, bn, (0, 0.4, 1.0), amb=0.4)
    if jaw > 0.3:
        for t_ in (0.5, 0.8): c.put(hx + 5.0 * t_, hy + 0.9, PAL.col(f['bone'], 1))
    if squint:
        c.put(hx, hy - 0.6, PAL.col('ink', 1)); c.put(hx + 1, hy - 0.6, PAL.col('ink', 1))
    else:
        c.fill(c.ellipse(hx + 0.4, hy - 0.4, 1.2, 1.0), gl, 0.8); c.put(hx + 1, hy - 0.6, PAL.col(f['glow'], -1))
    c.put(hx + 5.2, hy - 0.2, PAL.col('ink', 1))
    layers.append(flat(c))
    return compose(layers)


def hound_front(f, P, k=1.0, step=0, back=False):
    """Toward you: the skull face on (a broad cranium, the muzzle narrowing toward you, two lit sockets) set low on a wide chest (a
    cage of rib with dark gaps either side of the breastbone), two forelegs at the chest's sides and the hind legs further out behind
    them (darker, a row higher): a four-legged animal, not a man. Away: the pelvis with the tail curling up off it, the hind legs near
    and the forelegs behind, the back of the skull above the spine."""
    S = 48; G = 45; layers = []; mid = 24.0
    def legs(c_, bn_, near, far):
        d = 0.16 if far else 0.0
        for kk, sgn in enumerate((-1, 1)):
            up = (1 if kk == step % 2 else 0) if not far else (0 if kk == step % 2 else 1)
            x_ = mid + sgn * (3.6 if near else 7.0); y0 = 34.0 if near else 35.0; fy = G - 0.6 - up - (0.0 if near else 1.0)
            limb(c_, [(x_, y0), (x_ + sgn * 0.4, fy)], [1.8, 1.6], bn_, far=far)
            c_.fill(c_.rect(x_ - 1.0 + (0.6 if sgn > 0 else -0.2), fy, x_ + 1.4 + (0.6 if sgn > 0 else -0.2), fy + 1.0), bn_, 0.46 - d)
    c = SC(S, k, 2); bn = c.mat(f['bone'], 3, f.get('first'))
    legs(c, bn, False, True)
    if not back: limb(c, [(mid - 6.4, 35.4), (mid - 3.0, 33.0)], [1.6, 1.6], bn, far=True); limb(c, [(mid + 6.4, 35.4), (mid + 3.0, 33.0)], [1.6, 1.6], bn, far=True)  # the hips behind the chest
    layers.append(flat(c))
    c = SC(S, k, 3); bn = c.mat(f['bone'], 3, f.get('first'))
    c.sphere(c.ellipse(mid, 33.4, 5.2, 3.6), bn, mid - 2.0, 31.6, 6.0, 4.4)
    if not back:
        for sgn in (-1, 1):
            for y_ in (32.0, 34.0):                                       # the gaps between the ribs, either side of the breastbone
                x0 = mid + (1.0 if sgn > 0 else -3.0)
                for dx in range(2): c.put(x0 + dx, y_, PAL.col('shadow', 1))
    else:
        c.sphere(c.poly([(mid - 4.4, 30.0), (mid + 4.4, 30.0), (mid + 3.0, 33.6), (mid - 3.0, 33.6)]), bn, mid - 1, 30.0, 4.8, 3.2)    # the pelvis
        vertebrae(c, [(mid + (1.6 if step else -1.6) * i, 30.0 - i * 1.2) for i in range(5)], [1.1, 1.0, 0.9, 0.8, 0.7], bn)     # the tail, up and over to one side
    legs(c, bn, True, False)
    layers.append(flat(c))
    c = SC(S, k, 5); bn = c.mat(f['bone'], 3, f.get('first'))
    hy = 27.0
    if back:
        c.sphere(c.ellipse(mid, hy - 0.4, 3.2, 2.4), bn, mid - 1, hy - 1.4, 3.8, 3.0)
    else:
        c.sphere(c.ellipse(mid, hy - 0.4, 4.4, 3.0), bn, mid - 1.4, hy - 1.6, 4.8, 3.4)
        c.face(c.poly([(mid - 2.2, hy + 1.0), (mid + 2.2, hy + 1.0), (mid + 1.4, hy + 4.4), (mid - 1.4, hy + 4.4)]), bn, (0, 0.2, 1), amb=0.5)
        for ex in (mid - 2.0, mid + 1.0):                                  # the lit sockets
            c.put(ex, hy - 0.6, PAL.col('ink', 1)); c.put(ex, hy + 0.4, PAL.col(*f['eye']))
        c.put(mid - 1, hy + 3.4, PAL.col('ink', 1)); c.put(mid, hy + 3.4, PAL.col('ink', 1))
    layers.append(flat(c))
    return compose(layers)


def hound_frames(f, P, k=1.0):
    S_ = lambda **kw: hound_side(f, P, k, **kw)
    return [S_(), S_(head=(0, 1), tail=0.4),
            S_(legs=((3, -3), (-2, 2))), S_(body=(0, -1), legs=((0, 1), (1, -1)), lift=(0, 2, 2, 0), tail=0.3),
            S_(legs=((-2, 3), (3, -3))), S_(body=(0, -1), legs=((1, -1), (0, 1)), lift=(2, 0, 0, 2), tail=0.3),
            S_(body=(-2, 0), head=(0, 2), legs=((3, 1), (2, 2)), crouch=2, tail=0.6),
            S_(body=(2, -1), head=(1, 1), legs=((4, -3), (3, -2)), lift=(1, 0, 0, 0), jaw=1.0, stretch=1.0, tail=-0.2),
            S_(body=(-2, -1), head=(-1, -1), legs=((-1, 2), (1, 1)), squint=True, tail=0.8),
            S_(body=(-3, 0), head=(0, 3), legs=((4, 2), (3, 2)), crouch=3, jaw=0.5, tail=0.7),
            S_(body=(1, 0), legs=((2, -2), (1, -1)), jaw=0.4, stretch=0.5),
            hound_front(f, P, k, 0), hound_front(f, P, k, 1), hound_front(f, P, k, 0, True), hound_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the rib stalker
def stalker_side(f, P, k=1.0, body=(0, 0), step=0, head=(0, 0), jaw=0.0, tail=0.0, crouch=0, squint=False, leap=0.0, claws=0.0):
    S = 48; G = 45; bx, by = body[0], body[1] + crouch - leap * 4.0; layers = []
    cx, cy = 22.0 + bx, 31.0 + by
    stride = 4.0
    pos = [(0.0, 0.0, 0.0, 0.0), (stride, 0.0, -stride, 0.0), (0.0, 2.4, 0.0, 0.0), (-stride, 0.0, stride, 0.0), (0.0, 0.0, 0.0, 2.4)][step]
    if leap: pos = (3.0, 3.4, 1.4, 3.0)
    nf, nl, ff, fl = pos
    def leg(c_, mat, dx, up, far):
        hip = (cx - 1.6 - (0.8 if far else 0), cy + 1.6); foot = (cx + 0.6 + dx - (0.8 if far else 0), G - up - leap * 1.6)
        knee = (hip[0] + 2.6, hip[1] + 4.0 - crouch * 0.4); ank = (foot[0] - 2.4 + up * 0.4, foot[1] - 4.2 + up * 0.4)
        m = limb(c_, [hip, knee], [3.6, 2.6], mat, far=far) | limb(c_, [knee, ank], [2.2, 1.8], mat, far=far) | limb(c_, [ank, foot], [1.6, 1.4], mat, far=far)
        c_.fill(c_.rect(foot[0] - 0.6, foot[1], foot[0] + 2.6, foot[1] + 1), mat, 0.42 - (0.2 if far else 0))
        return m
    c0 = SC(S, k, 2); hd0 = c0.mat(f['hide'], 3, f.get('first')); leg(c0, hd0, ff, fl, True)
    c0.fill(seg_mask(c0, (cx + 4.0, cy + 2.0), (cx + 6.0 + claws * 2, cy + 5.0 - claws * 2), 1.2), hd0, 0.3)           # the far arm
    layers.append(flat(c0))
    c = SC(S, k, 4); hd = c.mat(f['hide'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); st = c.mat(f['stripe'], 2, f.get('stripe_first'))
    bn = c.mat(f['bone'], 3, f.get('bone_first')); sp = c.mat(f['strap'], 2, f.get('strap_first'))
    # the long stiff tail, the body, the stripes
    tl = [(cx - 4.0, cy - 0.4), (cx - 10.0, cy - 1.2 - tail * 1.4), (cx - 18.0, cy - 2.4 - tail * 3.0)]
    tm = limb(c, tl, [4.0, 2.6, 1.0], hd, shade='cyl')
    bm = c.ellipse(cx, cy, 6.0, 3.8); c.sphere(bm, hd, cx - 1.6, cy - 2, 7, 4.4)
    c.sphere(c.ellipse(cx + 1.0, cy + 2.0, 4.6, 1.6) & bm, bl, cx, cy + 1.4, 5, 2.4, amb=0.45)
    for dx_ in (-8.0, -11.6, -4.6):
        c.fill(c.poly([(cx + dx_, cy - 3.0), (cx + dx_ + 1.4, cy - 3.0), (cx + dx_ + 0.6, cy + 0.4), (cx + dx_ - 0.6, cy + 0.2)]) & (tm | bm), st, 0.4)
    if f.get('spikes'):
        spk = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for dx_ in (-3.0, 0.6): c.face(c.poly([(cx + dx_ - 1.0, cy - 3.2), (cx + dx_ + 0.2, cy - 6.0), (cx + dx_ + 1.2, cy - 3.2)]), spk, (-0.5, -0.7, 0.5), amb=0.4)
    leg(c, hd, nf, nl, False)
    # the rib cage strapped round the chest: four pale ribs, a dark strap
    for i in range(4):                                                    # four curved ribs, evenly spaced, each a clean arc
        x_ = cx - 2.6 + i * 2.2
        c.fill(seg_mask(c, (x_ - 0.6, cy - 3.4), (x_ + 0.6, cy - 0.4), 1.2) | seg_mask(c, (x_ + 0.6, cy - 0.4), (x_ + 0.2, cy + 3.0), 1.2), bn, 0.64)
    c.fill(c.rect(cx - 3.4, cy + 0.6, cx + 6.0, cy + 1.4) & bm, sp, 0.36)
    # the neck, the arm, and the head under its skull helmet
    hx, hy = cx + 9.0 + head[0] + leap * 1.2, cy - 6.4 + head[1] + crouch * 0.4
    c.sphere(c.poly([(cx + 3.0, cy - 3.0), (hx - 2.0, hy - 0.6), (hx - 0.4, hy + 2.4), (cx + 5.6, cy + 1.6)]), hd, cx + 4, cy - 3, 4, 4)
    c.fill(seg_mask(c, (cx + 5.0, cy + 1.6), (cx + 7.4 + claws * 2.4, cy + 4.6 - claws * 2.4), 1.4), hd, 0.5)
    for j in range(3): c.put(cx + 7.6 + claws * 2.4 + j * 0.6, cy + 5.0 - claws * 2.4, PAL.col(f['bone'], 3))
    snout = c.poly([(hx - 1.0, hy - 0.4), (hx + 6.2, hy + 0.2), (hx + 6.0, hy + 1.4), (hx - 0.6, hy + 2.0)]); c.face(snout, hd, (0.1, -0.4, 0.9), amb=0.35)
    jw = c.poly([(hx - 0.4, hy + 1.6), (hx + 5.6, hy + 1.6 + jaw * 2.4), (hx + 5.0, hy + 2.8 + jaw * 2.6), (hx, hy + 2.8)]); c.face(jw, bl, (0, 0.4, 1.0), amb=0.45)
    if jaw > 0.3:
        c.fill(c.poly([(hx + 0.4, hy + 1.6), (hx + 5.6, hy + 1.5), (hx + 5.0, hy + 1.6 + jaw * 2.2)]), c.mat('petal_red', 2, 1), 0.35)
        for t_ in (0.35, 0.65, 0.9): c.put(hx + 5.6 * t_, hy + 1.6, PAL.col(f['bone'], 3))
    sk = c.poly([(hx - 3.0, hy - 1.0), (hx - 1.0, hy - 3.6), (hx + 3.4, hy - 3.2), (hx + 4.6, hy - 1.0), (hx + 3.4, hy + 0.6), (hx - 2.6, hy + 0.8)])
    c.sphere(sk, bn, hx - 1, hy - 3, 5, 3)
    hn = bez((hx - 1.6, hy - 2.8), (hx - 4.0, hy - 5.6), (hx - 7.2, hy - 5.0), 6); limb(c, hn, [1.6, 1.4, 1.2, 1.0, 0.8, 0.6], bn)
    c.fill(c.ellipse(hx + 1.0, hy - 1.4, 1.2, 1.0), c.mat('ink', 2, 1), 0.4)                                                  # the socket
    if squint: c.put(hx + 1, hy - 1, PAL.col('ink', 1))
    else: c.put(hx + 1, hy - 1.4, PAL.col(*f['eye']))
    layers.append(flat(c))
    return compose(layers)


def stalker_front(f, P, k=1.0, step=0, back=False):
    S = 48; G = 45; c = SC(S, k, 5 if back else 4); hd = c.mat(f['hide'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    bn = c.mat(f['bone'], 3, f.get('bone_first')); sp = c.mat(f['strap'], 2, f.get('strap_first')); st = c.mat(f['stripe'], 2, f.get('stripe_first'))
    mid = 24; cy = 31.0
    if not back:
        tube(c, bez((mid, cy + 2), (mid + 2.6, cy + 6), (mid + 7.6, cy + 7.4), 7), 2.2, 0.8, hd)              # the tail behind, out to one side
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if kk == step % 2 else 0; x_ = mid + sgn * 3.0
        limb(c, [(x_, cy + 2.0), (x_ + sgn * 1.0, cy + 6.4), (x_ + sgn * 0.6, G - up)], [3.4, 2.2, 1.8], hd)
        c.fill(c.rect(x_ + sgn * 0.6 - 1.6, G - up, x_ + sgn * 0.6 + 1.8, G - up + 1), hd, 0.42)
    c.sphere(c.ellipse(mid, cy, 4.6, 4.2), hd, mid - 1.4, cy - 2, 5.4, 5)
    if back:
        tube(c, bez((mid, cy + 1), (mid + (1 if step else -1), cy + 6), (mid + (2 if step else -2), G - 1), 7), 2.6, 1.0, hd)
        for dy_ in (-2.0, 1.0): c.fill(c.rect(mid - 4.6, cy + dy_, mid + 4.6, cy + dy_ + 1.0) & c.ellipse(mid, cy, 4.6, 4.2), st, 0.4)
    else:
        c.sphere(c.ellipse(mid, cy + 1.0, 2.6, 2.8), bl, mid - 0.5, cy, 3, 3, amb=0.5)
    for sgn in (-1, 1):                                                   # four ribs a side, curving round the chest
        for i in range(4):
            y_ = cy - 3.0 + i * 1.9; c.fill(seg_mask(c, (mid + sgn * 0.8, y_), (mid + sgn * 3.6, y_ + 0.4), 1.0) | seg_mask(c, (mid + sgn * 3.6, y_ + 0.4), (mid + sgn * 4.4, y_ + 1.4), 1.0), bn, 0.62)
    c.fill(c.rect(mid - 4.6, cy + 0.6, mid + 4.6, cy + 1.2), sp, 0.36)
    hy = cy - 7.6
    c.sphere(c.ellipse(mid, hy + 1.0, 2.6, 3.0), hd, mid - 1, hy, 3, 3.4)
    sk = c.ellipse(mid, hy - 0.6, 3.4, 2.6); c.sphere(sk, bn, mid - 1, hy - 1.6, 3.8, 3)
    for sgn in (-1, 1): limb(c, bez((mid + sgn * 2.2, hy - 2.0), (mid + sgn * 4.6, hy - 4.6), (mid + sgn * 6.0, hy - 3.6), 6), [1.6, 1.4, 1.2, 1.0, 0.8, 0.6], bn)
    if not back:
        for sgn in (-1, 1): c.fill(c.ellipse(mid + sgn * 1.4 - (0.5 if sgn > 0 else 0), hy - 0.4, 1.0, 1.0), c.mat('ink', 2, 1), 0.4)
        c.put(mid - 2, hy - 0.4, PAL.col(*f['eye'])); c.put(mid + 1, hy - 0.4, PAL.col(*f['eye']))
        c.face(c.poly([(mid - 1.6, hy + 2.0), (mid + 1.6, hy + 2.0), (mid + 1.0, hy + 4.0), (mid - 1.0, hy + 4.0)]), hd, (0, 0.3, 1), amb=0.4)
    return finish(c)


def stalker_frames(f, P, k=1.0):
    S_ = lambda **kw: stalker_side(f, P, k, **kw)
    return [S_(), S_(head=(0, 1), tail=0.3),
            S_(step=1), S_(step=2, body=(0, -1), tail=0.2), S_(step=3), S_(step=4, body=(0, -1), tail=0.2),
            S_(crouch=3, head=(0, 2), jaw=0.3, tail=0.6, claws=0.4),                  # 6 wind-up: crouched to spring
            S_(leap=1.0, head=(1, -1), jaw=1.0, tail=-0.4, claws=1.0),                # 7 strike: the leap, claws and jaws out
            S_(body=(-2, -1), head=(-1, -1), squint=True, tail=0.8),                  # 8 hurt
            S_(crouch=4, head=(0, 3), jaw=0.6, tail=0.8, claws=0.6),                  # 9 deep wind-up
            S_(leap=0.3, head=(1, 0), jaw=0.4, claws=0.5),                            # 10 follow-through
            stalker_front(f, P, k, 0), stalker_front(f, P, k, 1), stalker_front(f, P, k, 0, True), stalker_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the ossuary walker (bone colossus)
def colossus(f, P, k=1.0, view='side', step=0, arms=(0.0, 0.0), lean=0.0, crouch=0.0, squint=False, jaw=0.0, glow=1.0):
    """arms: (far arm, near arm): 0 hanging, 1 raised overhead, -1 thrust forward; lean: the upper body forward (+) or back (-)."""
    S = 64; G = 61; c = SC(S, k, 4 if view != 'back' else 5)
    bn = c.mat(f['bone'], 3, f.get('first')); gl = c.mat(f['glow'], 2, f.get('glow_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    cx = 31.0; hip_y = 40.0 + crouch; side = view == 'side'
    st = [(0, 0), (3, -3), (0, 0), (-3, 3), (0, 0)][step]; up = [(0, 0), (0, 0), (0, 2), (0, 0), (2, 0)][step]
    ty = hip_y - 12.0; tx = cx + lean * 2.0 + (0.0 if side else 0.0); shy = ty - 0.4

    def leg(dx, lift, far, xo):
        hip = (cx + xo, hip_y + 1.0); foot = (cx + xo + dx + (1.0 if side else 0.0), G - lift)
        knee = ((hip[0] + foot[0]) / 2.0 + (1.6 if side else 0.0) + lift * 0.4, (hip[1] + foot[1]) / 2.0 - lift * 0.6)
        bone(c, hip, knee, 2.6, bn, far=far); bone(c, knee, (foot[0], foot[1] - 1.6), 2.2, bn, far=far)
        for j in range(3):
            tx_ = foot[0] + (j - 1) * 1.2 + (1.6 if side else 0.0); c.fill(seg_mask(c, (foot[0], foot[1] - 1.2), (tx_ + (0.8 if side else 0), foot[1] + 0.2), 1.1), bn, 0.42 - (0.2 if far else 0))

    def arm(kk, raise_, far):
        sgn = -1 if kk == 0 else 1
        sh = (tx + (sgn * 5.0 if not side else (-0.4 if far else 1.6)), shy)
        if raise_ >= 0: a1 = math.radians(96 - 196 * raise_); a2 = a1 - math.radians(24 + 10 * raise_)
        else: a1 = math.radians(14); a2 = math.radians(-4)
        if not side: a1 = math.radians(90 - (90 + 70) * max(0.0, raise_)) ; a2 = a1 - math.radians(10)
        ux = math.cos(a1) * (1 if side else sgn * 0.25 + (sgn * 0.9 if raise_ > 0.3 else 0)); uy = math.sin(a1)
        el = (sh[0] + ux * 7.6, sh[1] + uy * 7.6)
        vx = math.cos(a2) * (1 if side else sgn * 0.25 + (sgn * 0.9 if raise_ > 0.3 else 0)); vy = math.sin(a2)
        hand = (el[0] + vx * 7.0, el[1] + vy * 7.0)
        if not side: c.fill(seg_mask(c, (tx, shy - 0.4), sh, 1.4), bn, 0.55)
        bone(c, sh, el, 2.0, bn, far=far); bone(c, el, hand, 1.7, bn, far=far)
        ang = math.atan2(hand[1] - el[1], hand[0] - el[0])
        for j in range(3):
            aa = ang + (j - 1) * 0.5
            c.fill(seg_mask(c, hand, (hand[0] + math.cos(aa) * 3.0, hand[1] + math.sin(aa) * 3.0), 1.0), bn, 0.45 - (0.2 if far else 0))

    if side:
        leg(st[1], up[1], True, -1.4); arm(0, arms[0], True)
    else:
        leg(0, up[0], False, -3.4); leg(0, up[1], False, 3.4)
    # pelvis, the light inside the ribs, ribs, spine
    c.sphere(c.poly([(cx - 4.4, hip_y - 1.2), (cx + 4.4, hip_y - 1.2), (cx + 3.4, hip_y + 2.6), (cx - 3.4, hip_y + 2.6)]), bn, cx - 1, hip_y - 1, 4, 3)
    spine = bez((cx, hip_y - 1.0), (cx + lean * 1.0 - (1.2 if side else 0), (hip_y + ty) / 2.0), (tx - (0.6 if side else 0), ty), 7)
    c.sphere(c.ellipse(tx + (2.6 if side else 0), ty + 5.2, 4.0 if side else 4.6, 4.8), gl, tx + 1, ty + 3.6, 4.6, 5.4, amb=0.55, base=-0.25 + 0.25 * glow)
    for i in range(5):
        yy = ty + 1.4 + i * 2.0; w_ = (5.4 - abs(i - 1.6) * 0.6)
        if side:                                                          # side on: each rib arcs forward round the light and down to the breastbone
            c.fill(seg_mask(c, (tx - 1.0, yy - 1.0), (tx + w_, yy - 0.4), 1.1) | seg_mask(c, (tx + w_, yy - 0.4), (tx + w_ + 0.8, yy + 0.8), 1.1), bn, 0.55)
        else:
            for sgn in (-1, 1): c.fill(seg_mask(c, (tx, yy - 0.6), (tx + sgn * w_, yy + 0.6), 1.1), bn, 0.55)
    if side: c.fill(seg_mask(c, (tx + 5.6, ty + 1.0), (tx + 5.8, ty + 9.4), 1.2), bn, 0.5)             # the breastbone
    vertebrae(c, spine, 1.4, bn, spines=1.0 if view == 'back' else 0.0)
    if side: leg(st[0], up[0], False, 0.8)
    # the horned beast skull with lit sockets
    hx, hy = tx + (2.2 if side else 0.0) + lean * 0.6, ty - 5.6
    if side:
        hp2 = bez((hx - 2.6, hy - 2.6), (hx - 2.6, hy - 7.0), (hx + 0.6, hy - 9.0), 7); limb(c, hp2, [2.0, 1.8, 1.6, 1.3, 1.0, 0.8, 0.6], hn, far=True)      # the far horn
        sk = c.poly([(hx - 4.0, hy - 2.6), (hx - 0.8, hy - 4.0), (hx + 2.8, hy - 3.0), (hx + 6.8, hy - 0.8), (hx + 6.8, hy + 1.0), (hx - 3.6, hy + 2.2)])
        c.sphere(sk, bn, hx - 1, hy - 2.4, 5.8, 3.6)
        c.face(c.poly([(hx - 2.4, hy + 1.4), (hx + 6.0, hy + 1.2 + jaw * 2.2), (hx + 5.6, hy + 2.4 + jaw * 2.4), (hx - 1.8, hy + 3.0)]), bn, (0, 0.4, 1), amb=0.4)
        hp = bez((hx - 1.4, hy - 3.2), (hx - 0.8, hy - 7.8), (hx + 3.0, hy - 9.6), 7); limb(c, hp, [2.0, 1.8, 1.6, 1.3, 1.0, 0.8, 0.6], hn)
        if squint: c.put(hx + 0.6, hy - 0.8, PAL.col('ink', 1)); c.put(hx + 1.6, hy - 0.8, PAL.col('ink', 1))
        else: c.fill(c.ellipse(hx + 1.2, hy - 0.8, 1.3, 1.0), gl, 0.85)
        arm(1, arms[1], False)
    else:
        if view == 'back': arm(0, arms[0], False); arm(1, arms[1], False)
        sk = c.ellipse(hx, hy, 4.0, 3.4); c.sphere(sk, bn, hx - 1, hy - 1.6, 4.4, 3.8)
        for sgn in (-1, 1):
            hp = bez((hx + sgn * 3.0, hy - 2.0), (hx + sgn * 7.0, hy - 3.0), (hx + sgn * 7.4, hy - 8.0), 7); limb(c, hp, [2.0, 1.8, 1.6, 1.3, 1.0, 0.8, 0.6], hn)
        if view == 'front':
            c.face(c.poly([(hx - 2.4, hy + 1.6), (hx + 2.4, hy + 1.6), (hx + 1.6, hy + 4.4 + jaw), (hx - 1.6, hy + 4.4 + jaw)]), bn, (0, 0.3, 1), amb=0.45)
            for sgn in (-1, 1): c.fill(c.ellipse(hx + sgn * 1.7 - (0.5 if sgn > 0 else 0), hy - 0.2, 1.2, 1.1), gl, 0.85)
            c.put(hx - 1, hy + 2.0, PAL.col(f['bone'], 0)); c.put(hx, hy + 2.0, PAL.col(f['bone'], 0))
            arm(0, arms[0], False); arm(1, arms[1], False)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2, f.get('moss_first'))
        for dx in (-3.0, 3.0): c.sphere(c.ellipse(tx + dx, shy - 0.8, 1.8, 1.2), ms, tx + dx - 0.5, shy - 1.4, 2.2, 1.6, amb=0.4)
    return finish(c)


def colossus_frames(f, P, k=1.0):
    C = lambda **kw: colossus(f, P, k, **kw)
    return [C(), C(crouch=0.6, glow=0.7, arms=(0.05, 0.05)),
            C(step=1, arms=(0.15, -0.0)), C(step=2, crouch=-0.6), C(step=3, arms=(0.0, 0.15)), C(step=4, crouch=-0.6),
            C(arms=(0.9, 0.9), lean=-0.6, crouch=1.0, jaw=0.4),             # 6 wind-up: both arms overhead
            C(arms=(-1.0, -1.0), lean=1.4, crouch=2.0, jaw=1.0, glow=1.0),    # 7 strike: the slam
            C(arms=(0.3, 0.5), lean=-1.0, squint=True, glow=0.5),           # 8 hurt
            C(arms=(1.1, 1.1), lean=-1.0, crouch=1.6, jaw=0.6),             # 9 deep wind-up
            C(arms=(-0.6, -0.4), lean=0.8, crouch=1.0, jaw=0.4),            # 10 follow-through
            C(view='front', step=1), C(view='front', step=3), C(view='back', step=1), C(view='back', step=3)]


# ------------------------------------------------------------------ species and forms
HOUND = dict(spines=1.4)
HOUND_FORMS = [{'name': 'common', 'bone': 'cloth_white', 'first': 1, 'glow': 'magic_teal', 'glow_first': 2, 'eye': ('magic_teal', 3)}]
STALKER = dict()
STALKER_FORMS = [
    {'name': 'common', 'hide': 'clay', 'first': 1, 'belly': 'skin_3', 'belly_first': 2, 'stripe': 'barrens', 'stripe_first': 1, 'bone': 'cloth_white', 'bone_first': 1,
     'strap': 'leather', 'strap_first': 1, 'eye': ('petal_red', 2)},
    {'name': 'Wildmark', 'hide': 'cloth_red', 'first': 1, 'belly': 'barrens', 'belly_first': 5, 'stripe': 'soil', 'stripe_first': 1, 'bone': 'marble', 'bone_first': 1,
     'strap': 'soil', 'strap_first': 1, 'eye': ('petal_red', 2)},
    {'name': 'Pale', 'hide': 'salt', 'first': 1, 'belly': 'petal_white', 'belly_first': 2, 'stripe': 'bark_pale', 'stripe_first': 2, 'bone': 'sandstone', 'bone_first': 3,
     'strap': 'bark_pale', 'strap_first': 1, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'hide': 'fur_fox', 'first': 1, 'belly': 'cloth_orange', 'belly_first': 2, 'stripe': 'skin_6', 'stripe_first': 1, 'bone': 'fur_cream', 'bone_first': 1,
     'strap': 'skin_6', 'strap_first': 1, 'spikes': 'fire', 'spikes_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'hide': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'stripe': 'leaf_gold', 'stripe_first': 1, 'bone': 'petal_white', 'bone_first': 1,
     'strap': 'brass', 'strap_first': 1, 'eye': ('ink', 0)},
]
COLOSSUS = dict()
COLOSSUS_FORMS = [
    {'name': 'common', 'bone': 'marble', 'first': 1, 'glow': 'crystal_violet', 'glow_first': 2, 'horn': 'marble', 'horn_first': 1, 'eye': ('crystal_violet', 4)},
    {'name': 'Wildmark', 'bone': 'bark_pale', 'first': 2, 'glow': 'crystal_violet', 'glow_first': 2, 'horn': 'bark_pale', 'horn_first': 1, 'eye': ('crystal_violet', 4)},
    {'name': 'Dusk', 'bone': 'obsidian', 'first': 2, 'glow': 'petal_blue', 'glow_first': 2, 'horn': 'cloth_navy', 'horn_first': 1, 'eye': ('petal_blue', 4)},
    {'name': 'Bloom', 'bone': 'cloth_pink', 'first': 2, 'glow': 'magic_green', 'glow_first': 2, 'horn': 'petal_white', 'horn_first': 1, 'moss': 'leaf', 'moss_first': 3, 'eye': ('magic_green', 4)},
    {'name': 'Gilded', 'bone': 'gold', 'first': 2, 'glow': 'magic_gold', 'glow_first': 2, 'horn': 'petal_white', 'horn_first': 1, 'eye': ('magic_gold', 4)},
]
SPECIES = {'foe_bonehound': (HOUND, HOUND_FORMS, hound_frames), 'rib_stalker': (STALKER, STALKER_FORMS, stalker_frames), 'bone_colossus': (COLOSSUS, COLOSSUS_FORMS, colossus_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); bgc = PAL.col('barrens', 4)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=bgc, title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=bgc, title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
