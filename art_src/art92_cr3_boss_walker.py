# 0.92.0 (cr3): THE OSSUARY WALKER (boss_barrens, the Ossuary), 96 px frames.
# A charnel house that got up and walked: a long cage of thick ribs (a violet soul-light glows between them) hung from a knobbed
# spine, carried on four long bone legs whose knees rise high above its back (a ball of bone at every knee), each foot three bone
# toes. At the front a great horned beast skull with violet-lit sockets and a jaw that drops; on its back a dark iron reliquary
# lantern with a lit violet window and a spike on its cap; under its breastbone a small lantern swings on a chain; behind, a spine
# tail ends in a knob of bone. It rears up on its hind legs and stamps down, snapping. Frames as Creature reads them: 0-1 idle,
# 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away. Side frames face right.
# Everything is joined: legs to the pelvis and shoulder blades, the skull to the spine by its neck bones, the lantern by its chain.
from art92_cr3_rig import *
from art92_cr3_folk import ik

S = 96; G = 92.0


def _mats(c, f):
    return dict(bn=c.mat(f['bone'], 3, f.get('first')), gl=c.mat(f['glow'], 3, f.get('glow_first')), ir=c.mat(f['iron'], 3, f.get('iron_first')),
                hn=c.mat(f['horn'], 3, f.get('horn_first')), dk=c.mat(f['dark'], 2, f.get('dark_first')))


def rot(p, pivot, a):
    x, y = p; px, py = pivot; ca, sa = math.cos(a), math.sin(a)
    return (px + (x - px) * ca - (y - py) * sa, py + (x - px) * sa + (y - py) * ca)


def big_bone(c, M, a, b, w, far=False, knob_a=True, knob_b=True, kr=None):
    """A long bone: a shaft w px thick in two tones (its lit half and its shaded half), a round knob at its ends (kr: knob radius)."""
    d = 0.16 if far else 0.0
    m = bone2(c, a, b, w, M['bn'], far=far, w1=w * 0.9)
    kr = kr or (w * 0.62 + 0.6)
    for p, on in ((a, knob_a), (b, knob_b)):
        if on:
            km = c.ellipse(p[0], p[1], kr, kr); c.sphere(km, M['bn'], p[0] - kr * 0.4, p[1] - kr * 0.4, kr + 1.0, kr + 1.0, amb=0.3, base=-d); m |= km
    return m


def foot(c, M, at, far=False, lift=0.0, fwd=1):
    """Three bone toes splayed from the end of a leg, flat on the ground (or hanging when the leg is up)."""
    x, y = at; m = c.blank()
    for dx in (-3.0, 0.4, 3.6):
        tip = (x + dx * fwd + (1.0 if dx > 0 else 0.0) * fwd, y + 0.4 - (lift * 1.6 if dx != 0.4 else lift * 0.4))
        m |= limb(c, [(x, y - 2.0), tip], [2.2, 1.8], M['bn'], dark=0.16 if far else 0.0, shade='flat')
    return m


def leg(c, M, hip, foot_at, far, front, up=0.0, kx=10.0, ky=16.0):
    """A stilt leg: from the hip (or shoulder blade) UP to a high knee well out from the body (kx out, ky up), then a long shin down
    to the toes."""
    sgn = 1 if front else -1
    knee = (hip[0] + sgn * kx + (foot_at[0] - hip[0] - sgn * 20.0) * 0.25, hip[1] - ky + up * 2.0)
    big_bone(c, M, hip, knee, 4.4, far=far, knob_a=False, kr=3.6)
    big_bone(c, M, knee, (foot_at[0], foot_at[1] - 2.0), 3.6, far=far, knob_a=False, knob_b=False)
    c.sphere(c.ellipse(knee[0], knee[1], 3.6, 3.6), M['bn'], knee[0] - 1.4, knee[1] - 1.4, 4.6, 4.6, amb=0.3, base=-(0.16 if far else 0.0))   # the knee's ball
    foot(c, M, foot_at, far, lift=up, fwd=sgn)
    return knee


def walker(f, k=1.0, view='side', step=0, rear=0.0, jaw=0.0, squint=False, swing=0.0, stamp=0.0, lunge=0.0, hurt=0.0):
    """rear: the forehand lifted about the hind legs (0..1); stamp: the forefeet driven down in front (the strike); lunge: the skull
    thrown forward; swing: the hanging lantern's swing; hurt: the body knocked back and down."""
    if view != 'side': return walker_front(f, k, view, step)
    layers = []
    ox = lunge * 2.0 - hurt * 2.0; oy = hurt * 2.0 + (0.0, 1.0, 0.0, 1.0, 0.0)[step]
    pivot = (24.0 + ox, 54.0 + oy); a = -0.36 * rear
    def B(x, y): return rot((x + ox, y + oy), pivot, a)
    #            near-fore far-fore near-hind far-hind (dx, lift)
    cyc = [((0, 0), (0, 0), (0, 0), (0, 0)),
           ((5, 0.0), (-5, 1.0), (-5, 1.0), (5, 0.0)),
           ((0, 0.0), (0, 0.0), (0, 0.0), (0, 0.0)),
           ((-5, 1.0), (5, 0.0), (5, 0.0), (-5, 1.0)),
           ((0, 0), (0, 0), (0, 0), (0, 0))][step]
    def legs(c_, M_, far):
        i0 = 1 if far else 0
        (fdx, flift), (hdx, hlift) = cyc[i0], cyc[i0 + 2]
        o = 8.0 if far else 0.0                                          # the far legs splay wider and their knees ride higher
        kx, ky = (14.0, 20.0) if far else (10.0, 16.0)
        fh = B(57.0, 50.0); hh = B(29.0, 50.0)
        if rear > 0.25 and stamp <= 0:                                    # rearing: the forelegs raised and reaching forward to stamp
            ff = (fh[0] + 21.0 + o * 0.4, fh[1] - 4.0 - rear * 12.0); leg(c_, M_, fh, ff, far, True, up=1.0, kx=kx - 6.0, ky=ky + 10.0 * rear)
        else:
            ff = (79.0 + o + fdx + stamp * 4.0 + ox, G - flift * 6.0); leg(c_, M_, fh, ff, far, True, up=flift, kx=kx, ky=ky)
        hf = (14.0 - o + hdx + rear * 8.0 + ox * 0.5, G - hlift * 6.0)
        leg(c_, M_, hh, hf, far, False, up=hlift, kx=kx, ky=ky)
    # ---- 1. the far legs, the far ribs
    c = SC(S, k, 2); M = _mats(c, f)
    legs(c, M, True)
    layers.append(flat(c))
    # ---- 2. the soul-light in the cage, the ribs, the spine, pelvis, tail, the hanging lantern, the reliquary on its back
    c = SC(S, k, 3); M = _mats(c, f)
    cage = c.poly([B(27.0, 49.0), B(60.0, 48.0), B(64.0, 55.0), B(59.0, 67.0), B(31.0, 68.0), B(26.0, 60.0)])
    c.fill(cage, M['dk'], 0.45)                                           # the dark inside of the cage
    gc = B(44.0, 58.0); core = c.ellipse(gc[0], gc[1], 13.0, 7.0) & cage
    c.sphere(core, M['gl'], gc[0] - 3, gc[1] - 3, 15, 9, amb=0.5)            # the soul-light, brightest in its middle
    for i in range(6):                                                    # six ribs: from the spine down and back, curving forward to the keel
        t = i / 5.0; x0 = 31.0 + t * 26.0; ln = 17.0 - abs(t - 0.45) * 6.0
        pts = bez(B(x0, 48.6), B(x0 - 3.6, 48.6 + ln * 0.62), B(x0 + 1.4, 48.6 + ln), 8)
        limb(c, pts, [3.0] * 8, M['bn'], shade='flat', lit=0.55)
        c.l[(limb_mask(c, pts[:4], [3.0] * 4)) & (c.m == M['bn'])] = 0.66     # the upper part of each rib catches the light
    limb(c, [B(31.0, 66.8), B(46.0, 68.2), B(60.0, 64.0)], [3.0, 3.4, 3.0], M['bn'], shade='flat', lit=0.42)      # the breastbone (keel)
    ch = B(48.0, 68.6); lp = (ch[0] + swing * 3.0, ch[1] + 8.0)            # the lantern under the breastbone, on its chain
    c.thin_line([ch, (lp[0], lp[1] - 0.6)], PAL.col(f['iron'], 1))
    lan = c.poly([(lp[0] - 2.6, lp[1]), (lp[0] + 2.6, lp[1]), (lp[0] + 3.0, lp[1] + 5.6), (lp[0] - 3.0, lp[1] + 5.6)])
    c.face(lan, M['ir'], (-0.2, -0.3, 1.0), amb=0.36)
    c.fill(c.rect(lp[0] - 1.4, lp[1] + 1.4, lp[0] + 1.6, lp[1] + 4.6), M['gl'], 0.92)
    sp = [B(20.0 + i * 4.2, 48.4 - 1.6 * math.sin(i / 10.0 * math.pi)) for i in range(11)]
    for i, p in enumerate(sp):                                            # the spine: big round vertebrae, a short spine off every other
        if i % 2 == 1: bone2(c, (p[0], p[1] - 2.0), (p[0] - 1.2, p[1] - 5.6), 2.2, M['bn'], w1=1.6)
        vm = c.ellipse(p[0], p[1], 2.8, 2.5); c.sphere(vm, M['bn'], p[0] - 1, p[1] - 1, 3.4, 3.2, amb=0.3)
    for (x_, y_, rx, ry) in ((26.0, 51.0, 5.6, 4.4), (58.0, 51.0, 4.8, 4.6)):  # the pelvis and the shoulder blades, where the legs join
        p = B(x_, y_); c.sphere(c.ellipse(p[0], p[1], rx, ry), M['bn'], p[0] - 2, p[1] - 2, rx + 1.4, ry + 1.4, amb=0.3)
    tl = [B(18.0 - i * 3.2, 50.0 + i * 1.8 + (i * i) * 0.12) for i in range(6)]
    for i, p in enumerate(tl):                                            # the tail: vertebrae curving down and back to a knob
        r = 2.4 - i * 0.22; c.sphere(c.ellipse(p[0], p[1], r, r * 0.9), M['bn'], p[0] - 0.6, p[1] - 0.6, r + 0.8, r + 0.8, amb=0.3)
    q = tl[-1]; c.sphere(c.ellipse(q[0] - 2.0, q[1] + 1.0, 3.4, 3.0), M['bn'], q[0] - 3, q[1], 4.2, 3.8, amb=0.3)
    rb = B(42.0, 45.4); reliquary(c, M, rb)
    layers.append(flat(c))
    # ---- 3. the near legs
    c = SC(S, k, 4); M = _mats(c, f)
    legs(c, M, False)
    layers.append(flat(c))
    # ---- 4. the neck and the horned skull
    c = SC(S, k, 5); M = _mats(c, f)
    nk = [B(61.6 + i * 3.0, 48.0 - i * 1.6) for i in range(3)]
    for p in nk: c.sphere(c.ellipse(p[0], p[1], 2.8, 2.6), M['bn'], p[0] - 1, p[1] - 1, 3.4, 3.2, amb=0.3)
    hx, hy = nk[-1][0] + 8.0 + lunge * 2.0, nk[-1][1] + 1.0 + rear * 1.0 + hurt * 1.5
    skull_side(c, M, hx, hy, jaw, squint)
    layers.append(flat(c))
    return compose(layers)


def reliquary(c, M, at, face=True):
    """The iron reliquary lantern carried on its back: a dark box with a lit violet window and its bar, a flat cap overhanging it, a
    short spike with a ring on top."""
    rx_, ry_ = at
    box = c.poly([(rx_ - 6.0, ry_ + 1.0), (rx_ + 6.0, ry_ + 1.0), (rx_ + 5.6, ry_ - 11.0), (rx_ - 5.6, ry_ - 11.0)])
    c.face(box, M['ir'], (-0.2, -0.2, 1.0), amb=0.4)
    c.face(c.poly([(rx_ + 3.0, ry_ + 1.0), (rx_ + 6.0, ry_ + 1.0), (rx_ + 5.6, ry_ - 11.0), (rx_ + 2.8, ry_ - 11.0)]), M['ir'], (0.9, 0.0, 0.4), amb=0.28)
    c.face(c.poly([(rx_ - 7.6, ry_ - 10.0), (rx_ + 7.6, ry_ - 10.0), (rx_ + 7.0, ry_ - 13.4), (rx_ - 7.0, ry_ - 13.4)]), M['ir'], (-0.3, -0.8, 0.5), amb=0.4)
    c.face(c.poly([(rx_ - 3.4, ry_ - 13.0), (rx_ + 3.4, ry_ - 13.0), (rx_ + 1.4, ry_ - 16.0), (rx_ - 1.4, ry_ - 16.0)]), M['ir'], (-0.3, -0.8, 0.5), amb=0.36)
    limb(c, [(rx_, ry_ - 15.6), (rx_, ry_ - 20.0)], [2.0, 1.6], M['ir'], shade='flat', lit=0.5)
    if face:
        c.fill(c.rect(rx_ - 3.4, ry_ - 8.0, rx_ + 2.6, ry_ - 1.6), M['gl'], 0.95)
        c.fill(c.rect(rx_ - 1.0, ry_ - 8.0, rx_ + 0.2, ry_ - 1.6), M['ir'], 0.3)


def skull_side(c, M, hx, hy, jaw, squint):
    """The great horned beast skull side on, facing right: a long heavy snout, a deep socket lit violet, a jaw that drops to show the
    teeth, two thick horns sweeping back and up from behind the socket."""
    for far_h in (True, False):
        o = -2.4 if far_h else 0.0
        hp = bez((hx - 3.0 + o, hy - 5.0), (hx - 12.0 + o, hy - 9.0), (hx - 7.0 + o, hy - 19.0), 11)
        m_ = horn_curve(c, hp, 3.0, 1.0, M['hn'])
        if far_h: c.add(m_, -0.2)
    skull = c.poly([(hx - 8.0, hy - 3.6), (hx - 3.0, hy - 7.4), (hx + 6.0, hy - 6.4), (hx + 16.0, hy - 2.6), (hx + 17.0, hy + 2.0), (hx + 10.0, hy + 3.6), (hx - 7.0, hy + 4.6)])
    c.sphere(skull, M['bn'], hx - 4, hy - 6, 18, 11, amb=0.46)
    c.add(skull & c.poly([(hx - 7.0, hy + 1.6), (hx + 16.0, hy + 0.6), (hx + 17.0, hy + 2.0), (hx + 10.0, hy + 3.6), (hx - 7.0, hy + 4.6)]), -0.12)
    jw = c.poly([(hx - 5.0, hy + 3.0), (hx + 15.0, hy + 3.0 + jaw * 7.0), (hx + 14.0, hy + 6.6 + jaw * 7.4), (hx - 4.0, hy + 7.0)])
    c.face(jw, M['bn'], (0.0, 0.5, 1.0), amb=0.34)
    c.fill(c.rect(hx + 12.0, hy - 1.6, hx + 14.0, hy + 0.4), M['dk'], 0.2)                                       # the nostril
    if jaw > 0.25:                                                        # teeth along both jaws
        for t_ in (0.4, 0.62, 0.84):
            x_ = hx - 2.0 + 17.0 * t_
            c.fill(c.rect(x_, hy + 3.0, x_ + 1.4, hy + 5.0), M['bn'], 0.95)
            yj = hy + 3.0 + jaw * 7.0 * (x_ - hx + 5.0) / 20.0
            c.fill(c.rect(x_ - 1.0, yj - 1.4, x_ + 0.4, yj + 0.4), M['bn'], 0.95)
    sock = c.ellipse(hx + 1.6, hy - 1.6, 3.2, 2.6)
    c.fill(sock, M['dk'], 0.2)
    if not squint: c.fill(c.rect(hx + 0.4, hy - 2.6, hx + 3.0, hy - 0.6), M['gl'], 0.95)


def walker_front(f, k, view, step):
    back = view == 'back'; mid = 48.0; layers = []
    up = 1.0 if step else 0.0
    c = SC(S, k, 2); M = _mats(c, f)
    for sgn in (-1, 1):                                                   # the far pair: knees high and wide, feet planted wide
        lift = up if sgn > 0 else 0.0
        hip = (mid + sgn * 6.0, 50.0); kn = (mid + sgn * 27.0, 30.0 + lift * 2.0); ft = (mid + sgn * 34.0, G - lift * 4.0)
        big_bone(c, M, hip, kn, 4.4, far=True, knob_a=False); big_bone(c, M, kn, (ft[0], ft[1] - 2.0), 3.6, far=True, knob_a=False, knob_b=False)
        c.sphere(c.ellipse(kn[0], kn[1], 3.6, 3.6), M['bn'], kn[0] - 1.4, kn[1] - 1.4, 4.6, 4.6, amb=0.3, base=-0.16)
        foot(c, M, ft, True, lift, fwd=sgn)
    layers.append(flat(c))
    c = SC(S, k, 3); M = _mats(c, f)
    cage = c.ellipse(mid, 58.0, 12.0, 10.0)
    c.sphere(cage, M['gl'], mid - 3, 55, 12, 10, amb=0.45); c.add(cage & c.ellipse(mid, 60.0, 6.0, 5.0), 0.16)
    for i in range(4):                                                    # the ribs seen end on: arcs round the light
        y_ = 50.0 + i * 4.4
        for sgn in (-1, 1):
            limb(c, bez((mid + sgn * 1.0, y_ - 1.0), (mid + sgn * 12.0, y_ + 1.0), (mid + sgn * 8.0, y_ + 5.0), 6), [2.6] * 6, M['bn'], shade='flat', lit=0.55 if sgn < 0 else 0.42)
    c.sphere(c.ellipse(mid, 49.0, 4.0, 3.4), M['bn'], mid - 1.4, 48.0, 4.6, 4.0, amb=0.3)                      # the spine end on
    if not back:
        ch = (mid, 67.0); lp = (mid + (1.0 if step else -1.0), 74.0)
        c.thin_line([ch, (lp[0], lp[1] - 0.6)], PAL.col(f['iron'], 1))
        c.face(c.poly([(lp[0] - 2.6, lp[1]), (lp[0] + 2.6, lp[1]), (lp[0] + 3.0, lp[1] + 5.6), (lp[0] - 3.0, lp[1] + 5.6)]), M['ir'], (-0.2, -0.3, 1.0), amb=0.36)
        c.fill(c.rect(lp[0] - 1.4, lp[1] + 1.4, lp[0] + 1.6, lp[1] + 4.6), M['gl'], 0.92)
    else:
        tl = [(mid + (0.8 if step else -0.8) * i, 64.0 + i * 3.4) for i in range(5)]
        for i, p in enumerate(tl): r = 2.4 - i * 0.2; c.sphere(c.ellipse(p[0], p[1], r, r * 0.9), M['bn'], p[0] - 0.6, p[1] - 0.6, r + 0.8, r + 0.8, amb=0.3)
        q = tl[-1]; c.sphere(c.ellipse(q[0], q[1] + 2.4, 3.4, 3.0), M['bn'], q[0] - 1, q[1] + 1.4, 4.2, 3.8, amb=0.3)
    reliquary(c, M, (mid, 46.0), face=not back)
    layers.append(flat(c))
    c = SC(S, k, 4); M = _mats(c, f)
    for sgn in (-1, 1):                                                   # the near pair
        lift = up if sgn < 0 else 0.0
        hip = (mid + sgn * 7.0, 54.0); kn = (mid + sgn * 16.0, 36.0 + lift * 2.0); ft = (mid + sgn * 19.0, G - lift * 4.0)
        big_bone(c, M, hip, kn, 4.4, knob_a=False); big_bone(c, M, kn, (ft[0], ft[1] - 2.0), 3.6, knob_a=False, knob_b=False)
        c.sphere(c.ellipse(kn[0], kn[1], 3.6, 3.6), M['bn'], kn[0] - 1.4, kn[1] - 1.4, 4.6, 4.6, amb=0.3)
        foot(c, M, ft, False, lift, fwd=sgn)
    layers.append(flat(c))
    if not back:                                                          # the skull, face on, with its horns
        c = SC(S, k, 5); M = _mats(c, f)
        hx, hy = mid, 58.0
        for sgn in (-1, 1):
            hp = bez((hx + sgn * 4.0, hy - 5.0), (hx + sgn * 13.0, hy - 8.0), (hx + sgn * 12.0, hy - 17.0), 10); horn_curve(c, hp, 2.4, 0.9, M['hn'])
        sk = c.poly([(hx - 7.0, hy - 6.0), (hx + 7.0, hy - 6.0), (hx + 7.4, hy + 1.0), (hx + 4.4, hy + 8.0), (hx - 4.4, hy + 8.0), (hx - 7.4, hy + 1.0)])
        c.sphere(sk, M['bn'], hx - 2, hy - 3, 9, 9, amb=0.32)
        for sgn in (-1, 1):
            c.fill(c.ellipse(hx + sgn * 3.4, hy - 1.6, 2.4, 2.0), M['dk'], 0.2)
            c.fill(c.rect(hx + sgn * 3.4 - 1.0, hy - 2.0, hx + sgn * 3.4 + 1.0, hy - 0.6), M['gl'], 0.95)
        c.fill(c.rect(hx - 1.4, hy + 4.0, hx + 1.4, hy + 5.0), M['dk'], 0.2)                                       # the nose holes
        c.face(c.poly([(hx - 4.4, hy + 7.0), (hx + 4.4, hy + 7.0), (hx + 3.6, hy + 10.0), (hx - 3.6, hy + 10.0)]), M['bn'], (0, 0.5, 1), amb=0.36)
        layers.append(flat(c))
    return compose(layers)


def walker_frames(f, k=1.0):
    W = lambda **kw: walker(f, k, **kw)
    return [W(), W(swing=0.6, jaw=0.15),
            W(step=1, swing=-0.6), W(step=2, swing=0.0), W(step=3, swing=0.6), W(step=4, swing=0.0),
            W(rear=0.55, jaw=0.6, swing=-1.0), W(stamp=1.0, jaw=1.0, swing=1.0, lunge=2.0), W(hurt=1.0, squint=True, swing=-0.6),
            W(rear=1.0, jaw=0.9, swing=-1.0), W(stamp=0.5, jaw=0.4, swing=0.6, lunge=1.0),
            W(view='front', step=0), W(view='front', step=1), W(view='back', step=0), W(view='back', step=1)]


WALKER_FORMS = [
    {'name': 'common', 'bone': 'marble', 'first': 1, 'glow': 'crystal_violet', 'glow_first': 1, 'iron': 'coal', 'iron_first': 1, 'horn': 'stone_warm', 'horn_first': 2,
     'dark': 'shadow', 'dark_first': 1},
    {'name': 'Wildmark', 'bone': 'bark_pale', 'first': 2, 'glow': 'crystal_pink', 'glow_first': 1, 'iron': 'coal', 'iron_first': 1, 'horn': 'bark', 'horn_first': 2,
     'dark': 'shadow', 'dark_first': 1},
    {'name': 'Dusk', 'bone': 'obsidian', 'first': 2, 'glow': 'magic_green', 'glow_first': 2, 'iron': 'coal', 'iron_first': 1, 'horn': 'cloth_navy', 'horn_first': 2,
     'dark': 'shadow', 'dark_first': 1},
    {'name': 'Bloom', 'bone': 'cloth_pink', 'first': 2, 'glow': 'magic_green', 'glow_first': 2, 'iron': 'bark_dark', 'iron_first': 1, 'horn': 'petal_white', 'horn_first': 2,
     'dark': 'shadow', 'dark_first': 1},
    {'name': 'Gilded', 'bone': 'gold', 'first': 2, 'glow': 'magic_gold', 'glow_first': 2, 'iron': 'brass', 'iron_first': 1, 'horn': 'petal_white', 'horn_first': 2,
     'dark': 'shadow', 'dark_first': 1},
]


if __name__ == '__main__':
    import sys, time
    t0 = time.time()
    BG = PAL.col('barrens', 4)
    forms = WALKER_FORMS if '--forms' in sys.argv else WALKER_FORMS[:1]
    rs = [walker_frames(f) for f in forms]
    sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], '/tmp/cr3work/boss/walk_frames.png', scale=3, cols=8, bg=BG, title='boss_barrens')
    if len(rs) > 1: sheet([(f['name'], fr[0]) for f, fr in zip(forms, rs)], '/tmp/cr3work/boss/walk_forms.png', scale=3, cols=5, bg=BG, title='forms')
    rep = check_frames('boss_barrens', rs); print('pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]), '%.1fs' % (time.time() - t0))
    for r in rep[:15]: print(report_line(r))
