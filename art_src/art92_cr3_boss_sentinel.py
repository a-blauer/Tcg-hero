# 0.92.0 (cr3): THE STORM SENTINEL (boss_steppe, the Khan's Barrow), 96 px frames.
# The last guard the horse-lords left: a centaur statue of dark iron that the lightning woke. A heavy horse body (deep chest, round
# barrel, high rump) on four jointed legs (forearm, knee, cannon, fetlock, a big shod hoof in front; gaskin, hock, cannon behind);
# a blue saddle cloth with a gold lightning trim; a bronze chest plate on the horse's breast. The rider's torso grows from the
# withers: a bronze breastplate with a bright disc, a bronze pauldron, a horned bronze helm with one lit slit; a dark storm-blue mane
# falls from the helm down its back, and a long storm-blue tail hangs from the rump. The near hand holds a lance taller than itself
# (a bronze head that forks lightning when it charges); the far arm carries a round bronze shield in front of the horse's chest.
# It rears, then charges with the lance levelled. Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt,
# 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away. Side frames face right.
from art92_cr3_rig import *
from art92_cr3_folk import ik

S = 96; G = 93.0


def _mats(c, f):
    return dict(st=c.mat(f['stone'], 4, f.get('first')), br=c.mat(f['bronze'], 3, f.get('bronze_first')), cl=c.mat(f['cloth'], 3, f.get('cloth_first')),
                mn=c.mat(f['cloud'], 3, f.get('cloud_first')), lt=c.mat(f['light'], 2, f.get('light_first')), hn=c.mat(f['horn'], 3, f.get('horn_first')),
                hf=c.mat(f.get('hoof', 'coal'), 2, f.get('hoof_first', 1)), wd=c.mat('wood_dark', 2, 1))


def rot(p, pivot, a):
    x, y = p; px, py = pivot; ca, sa = math.cos(a), math.sin(a)
    return (px + (x - px) * ca - (y - py) * sa, py + (x - px) * sa + (y - py) * ca)


def hoof(c, M, x, y, far, ang=0.0):
    """A shod hoof standing at (x, y) (its bottom middle), tipped by ang (radians, + toes up): a dark horn wall, a bronze shoe band."""
    d = -0.2 if far else 0.0
    pts = [(-3.0, -4.0), (2.0, -4.0), (3.6, 0.9), (-3.2, 0.9)]
    q = [rot((x + a, y + b), (x, y - 2.0), ang) for a, b in pts]
    m = c.poly(q); c.face(m, M['hf'], (-0.3, -0.4, 1.0), amb=0.4, base=d)
    return m


def shield(c, M, at, far=False, back=False):
    """The round shield: a blue face, a bronze rim, a lit bronze boss (seen from behind: all bronze, its grip bar)."""
    x, y = at; d = -0.1 if far else 0.0
    sm = c.ellipse(x, y, 7.4, 8.2)
    if back:
        c.sphere(sm, M['br'], x - 3, y - 3, 8, 9, amb=0.3, base=d - 0.1)
        c.fill(seg_mask(c, (x - 3.6, y), (x + 3.6, y), 2.0), M['wd'], 0.5)
        return sm
    c.fill(sm, M['br'], 0.5 + d)
    c.sphere(c.ellipse(x, y, 5.8, 6.6), M['cl'], x - 2.4, y - 2.6, 7, 8, amb=0.34, base=d)
    c.sphere(c.ellipse(x, y, 2.2, 2.4), M['br'], x - 0.8, y - 0.9, 2.6, 2.8, amb=0.5)
    return sm


def horse_leg(c, M, top, foot, front, far, lift=0.0, w=6.0):
    """One leg from where it leaves the body (front: the elbow; hind: the stifle) to the hoof's bottom middle. Front legs bend at the
    knee (it juts forward when the leg is lifted, the cannon folding back); hind legs at the hock, which always points back."""
    d = 0.2 if far else 0.0
    fet = (foot[0] - 1.4 - (2.0 * lift if front else -1.0 * lift), foot[1] - 4.6 + lift * 0.6)        # the fetlock, above and behind the hoof
    if front:
        kn = ik(top, fet, 12.5, 11.5, -1 if lift > 0.05 else -0.25)
        limb(c, [top, kn], [w, w - 1.2], M['st'], far=far, dark=d * 0.0); limb(c, [kn, fet], [w - 1.6, w - 2.2], M['st'], far=far)
        c.fill(c.ellipse(kn[0] + 0.2, kn[1], (w - 1.0) / 2.0, (w - 1.0) / 2.0), M['st'], 0.5 - (0.2 if far else 0.0))      # the knee
    else:
        hk = ik(top, fet, 13.0, 12.5, 1)
        limb(c, [top, hk], [w + 1.0, w - 1.4], M['st'], far=far); limb(c, [hk, fet], [w - 1.8, w - 2.2], M['st'], far=far)
        c.fill(c.ellipse(hk[0] - 0.8, hk[1], 2.2, 2.4), M['st'], 0.46 - (0.2 if far else 0.0))                                  # the point of the hock
    band = seg_mask(c, (fet[0] - 0.2, fet[1] - 2.6), (fet[0] + 0.2, fet[1] + 0.4), w - 1.2)                                       # a bronze band above the fetlock
    c.face(band, M['br'], (-0.4, -0.3, 1.0), amb=0.4, base=-0.2 if far else 0.0)
    ang = -0.9 * lift
    hp = (foot[0], foot[1]) if lift <= 0.05 else (fet[0] + 1.6 - lift * 2.5, fet[1] + 4.4 - lift * 1.4)
    limb(c, [fet, (hp[0] + 0.4, hp[1] - 3.2)], [w - 2.4, w - 2.4], M['st'], far=far)                                             # the pastern
    hoof(c, M, hp[0], hp[1], far, ang)


def sentinel(f, k=1.0, view='side', step=0, rear=0.0, lance=0.0, lunge=0.0, squint=False, flash=0.0, hurt=0.0):
    """rear: the forehand up (0..1) about the hind legs; lance: 0 upright, 1 levelled forward; lunge: the body thrown forward (px);
    flash: lightning off the lance head; hurt: flinching back."""
    if view != 'side': return sentinel_front(f, k, view, step)
    bob = (0.0, 1.0, 0.0, 1.0, 0.0)[step]
    ox = lunge - hurt * 2.0; oy = bob + hurt * 1.0
    pivot = (26.0 + ox, 62.0 + oy); a = -0.40 * rear
    def B(x, y): return rot((x + ox, y + oy), pivot, a)                  # a point on the horse body, rotated when it rears
    # the legs' feet: walk cycle (diagonal pairs), planted when rearing
    #            near-fore far-fore near-hind far-hind (dx, lift)
    cyc = [((0, 0), (0, 0), (0, 0), (0, 0)),
           ((5, 0.0), (-4, 0.7), (-5, 0.7), (4, 0.0)),
           ((1, 0.0), (1, 0.0), (1, 0.0), (1, 0.0)),
           ((-4, 0.7), (5, 0.0), (4, 0.0), (-5, 0.7)),
           ((0, 0), (0, 0), (0, 0), (0, 0))][step]
    layers = []
    # ---- 1. far legs and the far arm with its shield
    c = SC(S, k, 2); M = _mats(c, f)
    def legs(far):
        i0 = 1 if far else 0
        fdx, flift = cyc[i0]; hdx, hlift = cyc[i0 + 2]
        sh = -1.6 if far else 0.0; fo = 4.6 if far else 0.0; ho = -4.4 if far else 0.0      # the far legs stand a little apart from the near
        ftop = B(58.0 + sh, 64.0); htop = B(24.0 + sh, 62.0)
        if rear > 0.2:
            fl = min(1.0, rear * 1.2); ffoot = (ftop[0] + 5.0 * fl + (2.0 if far else 0.0), ftop[1] + 22.0 - 10.0 * fl)
            horse_leg(c, M, ftop, ffoot, True, far, lift=0.9 * fl)
        else:
            ffoot = (60.0 + sh + fo + ox + fdx + lunge * 0.5, G - flift * 5.0); horse_leg(c, M, ftop, ffoot, True, far, lift=flift)
        hfoot = (19.0 + sh + ho + ox + hdx + rear * 6.0, G - hlift * 5.0)
        horse_leg(c, M, htop, hfoot, False, far, lift=hlift)
    legs(True)
    sh_far = B(56.0, 26.0); sh_far = (sh_far[0] + rear * 6.0, sh_far[1])
    shc = (sh_far[0] + 16.0, sh_far[1] + 19.0)
    el = (sh_far[0] + 6.0, sh_far[1] + 11.0)
    limb(c, [sh_far, el, (shc[0] - 2.0, shc[1])], [4.4, 4.0, 3.6], M['st'], far=True)
    shield(c, M, shc, far=True)
    layers.append(flat(c))
    # ---- 2. the tail (between the far and the near legs)
    c = SC(S, k, 3); M = _mats(c, f)
    t0 = B(12.0, 49.0); sw = (step % 2) * 1.0 - hurt * 1.0
    lobes = [(t0[0] - 2.0, t0[1] + 3.0, 4.2, 4.4), (t0[0] - 5.0 + sw * 0.4, t0[1] + 10.0, 4.6, 5.0), (t0[0] - 6.4 + sw, t0[1] + 18.0, 4.4, 5.4),
             (t0[0] - 5.2 + sw * 1.4, t0[1] + 26.0, 3.8, 5.0), (t0[0] - 3.0 + sw * 1.6, t0[1] + 32.0, 2.6, 3.6)]
    fleece(c, lobes, M['mn'], (t0[0] - 6, t0[1] + 12), (8, 18), rim=0.2, big_k=0.75)
    layers.append(flat(c))
    # ---- 3. the horse body, saddle cloth, chest plate, near legs; the rider's torso, mane, helm, horns
    c = SC(S, k, 4); M = _mats(c, f)
    body = (c.ellipse(*B(23.0, 55.0), 12.0, 11.2) | c.ellipse(*B(40.0, 57.0), 19.0, 10.4) | c.ellipse(*B(58.0, 54.0), 11.6, 12.6)
            | c.poly([B(23.0, 45.0), B(44.0, 48.0), B(56.0, 42.0), B(64.0, 44.0), B(64.0, 66.0), B(24.0, 66.0)]))
    bc = B(36.0, 48.0)
    c.sphere(body, M['st'], bc[0], bc[1], 36, 20, amb=0.3)
    c.add(body & c.ellipse(*B(40.0, 68.0), 20.0, 5.0), -0.12)                                                     # the belly in shade
    # the saddle cloth: a blue cloth over the back, its lower edge cut in a lightning zigzag with a gold trim
    zig = [B(26.0, 60.0), B(30.0, 63.0), B(34.0, 59.6), B(38.0, 63.0), B(42.0, 59.6), B(46.0, 63.0), B(50.0, 60.0)]
    cloth = c.poly([B(27.0, 46.0), B(50.0, 46.4)] + zig[::-1]) & body
    c.face(cloth, M['cl'], (-0.2, -0.5, 1.0), amb=0.38)
    c.add(cloth & c.poly([B(27.0, 46.0), B(50.0, 46.4), B(50.0, 49.0), B(27.0, 49.0)]), 0.18)
    trim = c.blank()
    for p0, p1 in zip(zig[:-1], zig[1:]): trim |= seg_mask(c, p0, p1, 2.0)
    c.face(trim & body, M['br'], (-0.2, -0.5, 1.0), amb=0.45)
    # a bronze breast collar across the horse's chest, a round stud where it meets the cloth
    strap = (seg_mask(c, B(50.0, 50.4), B(60.0, 54.6), 2.2) | seg_mask(c, B(60.0, 54.6), B(70.6, 53.0), 2.2)) & body
    c.face(strap, M['br'], (-0.2, -0.5, 1.0), amb=0.42)
    # the hindquarter and the shoulder: a step of shade where the big muscles meet the barrel
    for p0, p1, p2 in ((B(31.0, 47.0), B(34.0, 55.0), B(31.0, 65.0)), (B(52.0, 60.0), B(50.0, 64.6), B(47.0, 66.6))):
        c.add((seg_mask(c, p0, p1, 2.0) | seg_mask(c, p1, p2, 2.0)) & body & ~cloth, -0.16)
    legs(False)
    # the rider: the waist grows from the withers; the torso stays near upright when it rears
    w0 = B(60.0, 44.0); ta = a * 0.35 - lunge * 0.05
    def T(x, y): return rot((w0[0] + x, w0[1] + y), w0, ta)
    tor = c.poly([T(-6.4, 3.0), T(-7.6, -10.0), T(-8.8, -17.0), T(-6.0, -20.4), T(6.0, -20.4), T(8.4, -16.0), T(7.6, -6.0), T(6.6, 3.0)])
    c.sphere(tor, M['st'], *T(-3.0, -14.0), 10, 14, amb=0.3)
    plate = c.poly([T(-6.0, -4.0), T(-7.4, -16.0), T(-3.0, -19.0), T(5.6, -19.0), T(8.0, -14.0), T(7.0, -4.0), T(0.4, -1.4)])
    c.sphere(plate, M['br'], *T(-2.0, -14.0), 10, 10, amb=0.32)
    c.sphere(c.ellipse(*T(1.6, -10.4), 2.6, 2.6), M['lt'], *T(0.8, -11.2), 3, 3, amb=0.62)                         # the bright disc
    belt = c.poly([T(-6.8, -1.0), T(7.0, -1.0), T(6.8, 2.6), T(-6.6, 2.6)])
    c.face(belt, M['br'], (-0.2, -0.4, 1.0), amb=0.36)
    # the mane: from the helm's crest down its back
    hc = T(2.0, -28.0)
    mane = c.poly([(hc[0] - 3.0, hc[1] - 6.0), (hc[0] - 7.0, hc[1] - 3.0), (hc[0] - 10.6, hc[1] + 6.0), (hc[0] - 11.0 - sw, hc[1] + 15.0), (hc[0] - 9.6 - sw, hc[1] + 22.0),
                   (hc[0] - 6.4, hc[1] + 16.0), (hc[0] - 5.0, hc[1] + 6.0), (hc[0] - 1.0, hc[1] - 1.0)])
    c.sphere(mane, M['mn'], hc[0] - 8, hc[1] + 2, 6, 14, amb=0.3)
    # the neck and the helm: a rounded bronze helm with a cheek plate and a lit slit, two long ridged horns sweeping back
    c.fill(c.poly([T(-2.6, -19.6), T(3.4, -19.6), T(3.6, -24.0), T(-2.2, -24.0)]), M['st'], 0.34)
    helm = c.poly([(hc[0] - 5.0, hc[1] - 2.0), (hc[0] - 2.4, hc[1] - 6.6), (hc[0] + 3.4, hc[1] - 6.4), (hc[0] + 5.8, hc[1] - 1.6), (hc[0] + 6.4, hc[1] + 3.6),
                   (hc[0] + 4.0, hc[1] + 5.2), (hc[0] - 4.6, hc[1] + 4.8)])      # its rim stops short of the breastplate: the iron neck shows between
    c.sphere(helm, M['br'], hc[0] - 2.0, hc[1] - 3.0, 7.5, 8.0, amb=0.3)
    c.face(c.poly([(hc[0] + 1.4, hc[1] + 2.2), (hc[0] + 6.4, hc[1] + 2.0), (hc[0] + 5.6, hc[1] + 5.0), (hc[0] + 1.6, hc[1] + 5.0)]), M['br'], (0.6, 0.2, 0.8), amb=0.3)   # the cheek plate
    if squint: c.fill(c.rect(hc[0] + 1.6, hc[1] - 0.6, hc[0] + 6.4, hc[1] + 1.4), M['br'], 0.12)
    else: c.fill(c.rect(hc[0] + 1.6, hc[1] - 0.6, hc[0] + 6.4, hc[1] + 1.4), M['lt'], 0.85)
    for far_h in (True, False):
        o = -1.8 if far_h else 0.0
        hp = bez((hc[0] - 1.0 + o, hc[1] - 5.0), (hc[0] - 4.0 + o, hc[1] - 15.0), (hc[0] - 15.0 + o, hc[1] - 15.0), 10)
        horn_curve(c, hp, 2.0, 0.8, M['hn'], ridges=3)
        if far_h: c.add(c.blank() | (c.m == M['hn']), -0.18)
    layers.append(flat(c))
    # ---- 4. the near arm and the lance
    c = SC(S, k, 5); M = _mats(c, f)
    sh = T(5.0, -17.0)
    if lance < 0.5:
        hand = (sh[0] + 7.0, sh[1] + 9.0 - rear * 2.0); ang = math.radians(-90.0 + lance * 50.0 - rear * 8.0)
    else:
        hand = (sh[0] + 9.0, sh[1] + 5.0); ang = math.radians(-6.0 + (1.0 - lance) * 30.0)
    el = ik(sh, hand, 7.4, 7.0, 1 if lance < 0.5 else -1)
    limb(c, [sh, el], [4.6, 4.2], M['st']); limb(c, [el, hand], [4.2, 3.8], M['st'])
    c.face(seg_mask(c, (el[0] + (hand[0] - el[0]) * 0.3, el[1] + (hand[1] - el[1]) * 0.3), (el[0] + (hand[0] - el[0]) * 0.8, el[1] + (hand[1] - el[1]) * 0.8), 4.8),
           M['br'], (-0.4, -0.4, 0.8), amb=0.4)                                                                  # the bracer
    c.sphere(c.ellipse(sh[0] + 0.2, sh[1] + 0.8, 3.6, 3.4), M['st'], sh[0] - 1.4, sh[1] - 1.0, 4.4, 4.2, amb=0.3)   # the shoulder
    ux, uy = math.cos(ang), math.sin(ang)
    L_back, L_fwd = 22.0, 34.0
    back_ = (hand[0] - ux * L_back, hand[1] - uy * L_back); tip = (hand[0] + ux * L_fwd, hand[1] + uy * L_fwd)
    for _ in range(12):                                                    # keep the lance inside the frame
        if 2.0 <= tip[0] <= 93.0 and 1.0 <= tip[1] - 6.0 and 2.0 <= back_[0] and back_[1] <= G: break
        L_fwd *= 0.94; L_back *= 0.94; back_ = (hand[0] - ux * L_back, hand[1] - uy * L_back); tip = (hand[0] + ux * L_fwd, hand[1] + uy * L_fwd)
    limb(c, [back_, tip], [2.0, 2.0], M['wd'])
    px_, py_ = -uy, ux
    hd = c.poly([(tip[0] + px_ * 2.2, tip[1] + py_ * 2.2), (tip[0] + ux * 7.0, tip[1] + uy * 7.0), (tip[0] - px_ * 2.2, tip[1] - py_ * 2.2), (tip[0] - ux * 1.0, tip[1] - uy * 1.0)])
    c.face(hd, M['br'], (-0.4, -0.6, 0.7), amb=0.5)
    c.fill(seg_mask(c, (tip[0] - ux * 2.6 + px_ * 1.6, tip[1] - uy * 2.6 + py_ * 1.6), (tip[0] - ux * 2.6 - px_ * 1.6, tip[1] - uy * 2.6 - py_ * 1.6), 1.8), M['br'], 0.3)   # the socket ring
    c.sphere(c.ellipse(hand[0], hand[1], 2.4, 2.4), M['st'], hand[0] - 1, hand[1] - 1, 3, 3)
    if flash > 0:                                                          # lightning forking off the lance head
        p0 = (tip[0] + ux * 7.0, tip[1] + uy * 7.0)
        for d in (-1, 1):
            p1 = (p0[0] + ux * 3.4 + px_ * d * 3.0, p0[1] + uy * 3.4 + py_ * d * 3.0); p2 = (p1[0] + ux * 3.0 - px_ * d * 1.4, p1[1] + uy * 3.0 - py_ * d * 1.4)
            p2 = (min(94.0, p2[0]), p2[1])
            c.fill(seg_mask(c, p0, p1, 2.0) | seg_mask(c, p1, p2, 2.0), M['lt'], 0.85)
    layers.append(flat(c))
    return compose(layers)


def sentinel_front(f, k, view, step):
    """Toward you (front) or away (back): the horse's broad breast (or its rump and tail) on its legs, the rider above. Seen from the
    front the lance is in its right hand (your left) and the shield on its left arm; from behind the other way round."""
    back = view == 'back'; mid = 48.0; sg = 1 if back else -1             # sg: the side the lance is on
    up = 1.0 if step else 0.0
    layers = []
    # 1. the far pair of legs (the hind legs seen from the front, the forelegs from behind)
    c = SC(S, k, 2); M = _mats(c, f)
    for sgn in (-1, 1):
        lift = up if (sgn > 0) == (step % 2 == 1) else 0.0
        x_ = mid + sgn * 11.4
        limb(c, [(x_ - sgn * 1.0, 64.0), (x_, 79.0), (x_, G - 3.2 - lift * 2)], [6.0, 4.6, 4.2], M['st'], far=True)
        hoof(c, M, x_, G - lift * 2, True)
    if back: shield(c, M, (mid - sg * 15.0, 45.0), far=True, back=True)
    layers.append(flat(c))
    # 2. the body: from the front the broad breast and its collar; from behind the round rump, the cloth, the tail
    c = SC(S, k, 3); M = _mats(c, f)
    body = c.ellipse(mid, 56.0, 16.0, 12.6) | c.poly([(mid - 14.0, 52.0), (mid + 14.0, 52.0), (mid + 12.0, 67.0), (mid - 12.0, 67.0)])
    c.sphere(body, M['st'], mid - 6, 50, 19, 15, amb=0.3)
    zz = [(mid - 14.6, 55.0), (mid - 10.0, 58.0), (mid - 5.0, 54.6), (mid, 58.0), (mid + 5.0, 54.6), (mid + 10.0, 58.0), (mid + 14.6, 55.0)]
    if back:
        cl = c.poly([(mid - 15.0, 45.0), (mid + 15.0, 45.0)] + zz[::-1]) & body
        c.face(cl, M['cl'], (-0.2, -0.5, 1.0), amb=0.38)
        tr = c.blank()
        for p0, p1 in zip(zz[:-1], zz[1:]): tr |= seg_mask(c, p0, p1, 2.0)
        c.face(tr & body, M['br'], (-0.2, -0.5, 1.0), amb=0.45)
    else:
        for sgn in (-1, 1):                                               # the saddle cloth hanging down both flanks
            fl = c.poly([(mid + sgn * 11.0, 47.0), (mid + sgn * 15.4, 49.0), (mid + sgn * 15.0, 58.0), (mid + sgn * 12.6, 60.0), (mid + sgn * 11.4, 56.0)]) & body
            c.face(fl, M['cl'], (sgn * 0.6, -0.3, 0.8), amb=0.36)
            c.face(seg_mask(c, (mid + sgn * 12.0, 58.6), (mid + sgn * 15.2, 57.0), 2.0) & body, M['br'], (-0.2, -0.5, 1.0), amb=0.45)
        u = c.blank()
        for p0, p1 in (((mid - 12.0, 51.0), (mid - 5.0, 58.6)), ((mid - 5.0, 58.6), (mid + 5.0, 58.6)), ((mid + 5.0, 58.6), (mid + 12.0, 51.0))): u |= seg_mask(c, p0, p1, 2.2)
        c.face(u & body, M['br'], (-0.2, -0.5, 1.0), amb=0.42)            # the breast collar
        c.add(body & c.rect(mid - 0.6, 61.0, mid + 0.6, 68.0), -0.14)
    layers.append(flat(c))
    # 3. the near pair of legs
    c = SC(S, k, 4); M = _mats(c, f)
    for sgn in (-1, 1):
        lift = up if (sgn > 0) != (step % 2 == 1) else 0.0
        x_ = mid + sgn * 7.0; fy = G - lift * 2
        if back: limb(c, [(x_ + sgn * 0.6, 62.0), (x_, 77.0), (x_, fy - 3.4)], [7.6, 5.0, 4.4], M['st'])          # gaskin, hock, cannon
        else: limb(c, [(x_, 62.0), (x_, 77.0), (x_, fy - 3.4)], [7.0, 5.4, 4.6], M['st'])                          # forearm, knee, cannon
        c.face(seg_mask(c, (x_, fy - 8.0), (x_, fy - 5.6), 5.2), M['br'], (-0.4, -0.3, 1.0), amb=0.4)
        hoof(c, M, x_, fy, False)
    if back:                                                              # seen from behind, the tail hangs in front of the hind legs
        layers.append(flat(c)); c = SC(S, k, 6); M = _mats(c, f)
        sw = (step % 2) * 1.0
        fleece(c, [(mid, 52.0, 4.2, 3.8), (mid + sw * 0.4, 60.0, 5.0, 5.0), (mid + sw, 69.0, 5.2, 5.6), (mid + sw * 1.4, 78.0, 4.2, 5.2), (mid + sw * 1.6, 84.0, 2.8, 3.4)],
               M['mn'], (mid - 2, 64), (7, 17), rim=0.2, big_k=0.75)
    layers.append(flat(c))
    # 4. the rider: torso, arms, helm and horns, the lance upright on one side, the shield on the other
    c = SC(S, k, 5); M = _mats(c, f)
    ty = 44.0
    tor = c.poly([(mid - 7.0, ty + 3.0), (mid - 8.4, ty - 10.0), (mid - 10.0, ty - 17.0), (mid - 7.0, ty - 20.4), (mid + 7.0, ty - 20.4), (mid + 10.0, ty - 17.0), (mid + 8.4, ty - 10.0), (mid + 7.0, ty + 3.0)])
    c.sphere(tor, M['st'], mid - 4, ty - 14, 12, 14, amb=0.3)
    hc = (mid, ty - 28.0)
    if not back:
        plate = c.poly([(mid - 6.6, ty - 3.0), (mid - 8.0, ty - 15.0), (mid - 4.0, ty - 18.6), (mid + 4.0, ty - 18.6), (mid + 8.0, ty - 15.0), (mid + 6.6, ty - 3.0), (mid, ty - 0.6)])
        c.sphere(plate, M['br'], mid - 3, ty - 14, 11, 11, amb=0.32)
        c.sphere(c.ellipse(mid, ty - 10.4, 2.6, 2.6), M['lt'], mid - 0.8, ty - 11.2, 3, 3, amb=0.62)
    else:
        sw = (step % 2) * 1.0
        mane = c.poly([(mid - 4.0, hc[1] - 4.0), (mid + 4.0, hc[1] - 4.0), (mid + 5.0, ty - 18.0), (mid + 3.4 + sw, ty - 5.0), (mid - 3.4 + sw, ty - 5.0), (mid - 5.0, ty - 18.0)])
        c.sphere(mane, M['mn'], mid - 2, ty - 20, 6, 14, amb=0.3)
    c.face(c.poly([(mid - 7.4, ty - 1.0), (mid + 7.4, ty - 1.0), (mid + 7.2, ty + 2.6), (mid - 7.2, ty + 2.6)]), M['br'], (-0.2, -0.4, 1.0), amb=0.36)
    for sgn in (-1, 1):                                                   # the arms: the lance hand at its side, the shield arm bent
        shp = (mid + sgn * 9.4, ty - 16.6)
        hand = (shp[0] + sgn * 2.4, ty - 2.0) if sgn == sg else (shp[0] + sgn * 3.0, ty - 6.0)
        el = (shp[0] + sgn * 1.8, ty - 9.0)
        limb(c, [shp, el, hand], [4.6, 4.2, 3.8], M['st'])
        c.face(seg_mask(c, el, (el[0] + (hand[0] - el[0]) * 0.7, el[1] + (hand[1] - el[1]) * 0.7), 4.8), M['br'], (-0.4, -0.4, 0.8), amb=0.4)
        c.sphere(c.ellipse(shp[0] + sgn * 0.4, shp[1] + 0.6, 3.8, 3.4), M['st'], shp[0] - 1.4, shp[1] - 1.0, 4.4, 4.2, amb=0.3)
    for sgn in (-1, 1):
        hp = bez((hc[0] + sgn * 3.0, hc[1] - 5.0), (hc[0] + sgn * 9.0, hc[1] - 9.0), (hc[0] + sgn * 10.0, hc[1] - 18.0), 10)
        horn_curve(c, hp, 2.0, 0.8, M['hn'], ridges=3)
    c.fill(c.poly([(mid - 2.4, ty - 20.6), (mid + 2.4, ty - 20.6), (mid + 2.4, ty - 23.4), (mid - 2.4, ty - 23.4)]), M['st'], 0.4)
    helm = c.poly([(hc[0] - 6.0, hc[1] - 1.0), (hc[0] - 3.6, hc[1] - 6.6), (hc[0] + 3.6, hc[1] - 6.6), (hc[0] + 6.0, hc[1] - 1.0), (hc[0] + 5.6, hc[1] + 6.4), (hc[0] - 5.6, hc[1] + 6.4)])
    c.sphere(helm, M['br'], hc[0] - 2.4, hc[1] - 3.0, 8, 8, amb=0.3)
    if not back:
        c.fill(c.rect(hc[0] - 4.4, hc[1] - 0.6, hc[0] + 4.6, hc[1] + 1.4), M['lt'], 0.85)
        c.fill(c.rect(hc[0] - 0.8, hc[1] + 1.4, hc[0] + 1.0, hc[1] + 6.4), M['br'], 0.3)                     # the nose guard
    lx_ = mid + sg * 12.4
    limb(c, [(lx_, 4.0), (lx_, 80.0)], [2.0, 2.0], M['wd'])
    c.face(c.poly([(lx_ - 2.2, 4.6), (lx_, -2.0), (lx_ + 2.2, 4.6), (lx_, 6.0)]), M['br'], (-0.4, -0.6, 0.7), amb=0.5)
    c.sphere(c.ellipse(lx_, ty - 1.6, 2.4, 2.4), M['st'], lx_ - 1, ty - 2.6, 3, 3)
    if not back: shield(c, M, (mid - sg * 15.0, ty - 3.0))
    layers.append(flat(c))
    return compose(layers)


def sentinel_frames(f, k=1.0):
    T = lambda **kw: sentinel(f, k, **kw)
    return [T(), T(lance=0.06),
            T(step=1), T(step=2), T(step=3), T(step=4),
            T(rear=0.55, lance=0.25), T(lance=1.0, lunge=4.0, step=2, flash=1.0), T(hurt=1.0, rear=0.15, lance=0.12, squint=True),
            T(rear=1.0, lance=0.4), T(lance=0.75, lunge=2.0),
            T(view='front', step=0), T(view='front', step=1), T(view='back', step=0), T(view='back', step=1)]


SENTINEL_FORMS = [
    {'name': 'common', 'stone': 'iron', 'first': 1, 'bronze': 'brass', 'bronze_first': 2, 'cloth': 'water', 'cloth_first': 2, 'cloud': 'cloth_navy', 'cloud_first': 1,
     'light': 'petal_yellow', 'light_first': 2, 'horn': 'stone_warm', 'horn_first': 3, 'hoof': 'coal', 'hoof_first': 1},
    {'name': 'Wildmark', 'stone': 'slate', 'first': 1, 'bronze': 'brass', 'bronze_first': 2, 'cloth': 'obsidian', 'cloth_first': 2, 'cloud': 'coal', 'cloud_first': 1,
     'light': 'petal_yellow', 'light_first': 2, 'horn': 'stone_warm', 'horn_first': 2, 'hoof': 'coal', 'hoof_first': 1},
    {'name': 'Pale', 'stone': 'steel', 'first': 2, 'bronze': 'silver', 'bronze_first': 2, 'cloth': 'petal_blue', 'cloth_first': 2, 'cloud': 'snow', 'cloud_first': 2,
     'light': 'petal_yellow', 'light_first': 3, 'horn': 'marble', 'horn_first': 1, 'hoof': 'slate', 'hoof_first': 1},
    {'name': 'Bloom', 'stone': 'cloth_pink', 'first': 1, 'bronze': 'brass', 'bronze_first': 3, 'cloth': 'leaf', 'cloth_first': 3, 'cloud': 'leaf', 'cloud_first': 2,
     'light': 'magic_green', 'light_first': 2, 'horn': 'petal_white', 'horn_first': 2, 'hoof': 'bark_dark', 'hoof_first': 1},
    {'name': 'Gilded', 'stone': 'gold', 'first': 2, 'bronze': 'petal_white', 'bronze_first': 2, 'cloth': 'cloth_white', 'cloth_first': 2, 'cloud': 'cloth_white', 'cloud_first': 1,
     'light': 'magic_gold', 'light_first': 2, 'horn': 'petal_white', 'horn_first': 2, 'hoof': 'brass', 'hoof_first': 1},
]


if __name__ == '__main__':
    import sys, time
    t0 = time.time()
    BG = PAL.col('grass_steppe', 4)
    forms = SENTINEL_FORMS if '--forms' in sys.argv else SENTINEL_FORMS[:1]
    rs = [sentinel_frames(f) for f in forms]
    sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], '/tmp/cr3work/boss/sent_frames.png', scale=3, cols=8, bg=BG, title='boss_steppe')
    if len(rs) > 1: sheet([(f['name'], fr[0]) for f, fr in zip(forms, rs)], '/tmp/cr3work/boss/sent_forms.png', scale=3, cols=5, bg=BG, title='forms')
    rep = check_frames('boss_steppe', rs); print('pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]), '%.1fs' % (time.time() - t0))
    for r in rep[:15]: print(report_line(r))
