"""Sunscar: the desert's creatures."""
import math
from sculpt import *
from . import creature


@creature('dune_scorpion')
def dune_scorpion(m, p):
    """DUNE SCORPION - a desert scorpion.
    Reference: a low, flat, armoured body in overlapping plates, wide in the middle. EIGHT walking legs, four each side, from under
    the front half. In front, TWO big arms, each ending in a pincer: a swollen hand with a fixed finger and a moving one. Behind, the
    body narrows into a tail of five beads that arches up and FORWARD over the back, ending in a bulb with a curved sting pointing
    down toward the head. Two small eyes on top of the front plate."""
    b = p.bob * .3; st = max(0.0, p.lunge) * 4.0; rr = max(0.0, -p.lunge) * 1.5
    seg = [where(lambda Q, N: (np.mod(Q[:, 0] + 7, 1.9) < .32) & (N[:, 1] > .1), 'pat'), belly(below=-.5)] + marks(p, every=2.4)
    body = m.ell((-.6, 3.5 + b, 0), (6.4, 2.2, 3.7), 'body', paint=seg)
    C = V(5.2, 3.5 + b, 0); m.ell(C, (2.7, 2.0, 3.1), 'body', part=body)
    for z in (-1, 1):
        for i, a in enumerate((52, 80, 104, 132)):                                                                   # eight legs
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), .9, .8); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = V(4.6 - i * 1.9, 3.0 + b, z * 2.8); f = V(at[0] + ca * 6.6 + sx, sy, z * (2.8 + sa * 6.6)); k = V(at[0] + ca * 3.0, 6.0 + b, z * (2.8 + sa * 3.0))
            m.chain([at, k, f], [.5, .42, .22], 'body')
        sh = C + V(1.6, 0, z * 2.2); el = C + V(4.4, 1.4 + rr, z * 4.6); wr = C + V(7.2 + st * .5, 1.0 + rr, z * 3.8)   # the pincer arm
        arm = m.chain([sh, el, wr], [.85, .75, .85], 'body')
        hand = m.ell(wr + V(1.6, .1, z * -.1), (2.2, 1.35, 1.25), 'body', part=arm)
        m.limb(wr + V(2.9, .6, 0), wr + V(5.6, .45, z * -.35), .6, .16, 'feat', arm); m.limb(wr + V(2.9, -.5, 0), wr + V(5.4, -.2 - (.5 if p.lunge > .3 else 0), z * -.35), .5, .14, 'feat', arm)
        m.dot(C + V(.6, 1.95, z * .7), (.2, 1, z * .2), 'ink', .28)
    pts = [(-6.4, 3.8), (-9.0, 5.4), (-10.2, 8.8), (-9.2, 12.2), (-6.4 + st * .6, 14.2), (-3.4 + st, 14.2 - st * .25)]
    tl = m.chain([(x, y + b, 0) for x, y in pts], [1.25, 1.2, 1.1, 1.05, 1.0, .95], 'body')                           # the tail: five beads on one cord
    for i, (x, y) in enumerate(pts): m.ell((x, y + b, 0), (1.8 - i * .1, 1.65 - i * .08, 1.65 - i * .08), 'body', part=tl)
    bx, by = pts[-1][0] + 2.3, pts[-1][1] - 1.1 + b
    m.ell((bx, by, 0), (1.6, 1.45, 1.4), 'feat', part=tl); m.chain([(bx + 1.0, by - .6, 0), (bx + 2.4, by - 1.6, 0), (bx + 2.6, by - 3.2, 0)], [.6, .4, .1], 'acc')      # the sting
    crest(m, p, [(-3, 5.9 + b, 0), (0, 5.9 + b, 0)], .6)


@creature('sand_skink')
def sand_skink(m, p):
    """SAND SKINK - a dune lizard.
    Reference: a smooth, glossy cylinder of a lizard with almost no neck: a wedge of a head, a long body, and a thick tail that
    tapers to a point, as long again as the body. FOUR short legs that stick out SIDEWAYS from the body and then turn down, each with
    small toes: it sprawls, belly close to the sand. Dark bands across the back. Small eyes on the sides of the head."""
    b = p.bob * .2; w = math.sin(p.t * TAU) if p.t is not None else 0.0; hx = p.lunge * 2.0 - (.8 if p.hurt else 0)
    P = [belly(below=-.3), stripes('pat', every=2.5, width=.75, top=-.05)] + marks(p, every=2.2)
    body = m.chain([(-3.6, 2.3 + b, -w * .5), (0.4, 2.5 + b, w * .4), (4.4 + hx * .5, 2.6 + b, -w * .3)], [2.1, 2.25, 2.0], 'body', paint=P)
    m.chain([(-3.6, 2.3 + b, -w * .5), (-7.6, 1.8 + b, w * .9), (-11.0, 1.2 + b, -w * 1.0), (-13.4, .9 + b, w * .6)], [2.0, 1.4, .8, .25], 'body', part=body, paint=P)
    H = V(6.6 + hx, 2.8 + b, -w * .2); head = m.ell(H, (2.7, 1.6, 1.95), 'body', paint=[belly(below=-.3)])
    m.ell(H + V(1.9, -.25, 0), (1.5, 1.05, 1.3), 'body', part=head, paint=[belly(below=-.3)])
    for z in (-1, 1):
        m.eye(*m.on(H, (2.7, 1.6, 1.95), (.3, .55, z)), .42, 'dot')
        for (x0, ph, fx) in ((3.4, 0 if z > 0 else .5, 1.4), (-3.0, .5 if z > 0 else 0, -1.2)):
            sx, sy = p.step(ph, 1.0, .7); sh = V(x0, 2.2 + b, z * 1.7); f = V(x0 + fx + sx, .35 + sy, z * 4.7); el = V(x0 + fx * .3, 2.7 + b, z * 4.0)
            lg = m.chain([sh, el, f], [.75, .58, .5], 'body')
            if p.lod:
                for i in range(3): m.limb(f, f + V(.9, -.15, z * (i - 1) * .6 + z * .3), .18, .07, 'acc', lg)
    m.line(H + V(3.2, -.35, .6), H + V(.8, -.55, 1.5), (.2, -.4, 1)); m.line(H + V(3.2, -.35, -.6), H + V(.8, -.55, -1.5), (.2, -.4, -1))
    crest(m, p, [(-2, 4.9 + b, 0), (1, 5.0 + b, 0)], .5)


@creature('prickle_walker')
def prickle_walker(m, p):
    """PRICKLE WALKER - a saguaro that walks.
    Reference: one tall ribbed column with a rounded top, pleated from top to bottom, a row of pale spines down each rib. Two arms
    that leave the trunk SIDEWAYS, turn at an elbow and rise straight up; they are not at the same height. A pink flower on the
    crown. Its face is on the front of the trunk: two dark eyes and a small mouth. It shuffles on two stubby roots."""
    b = p.bob * .4; lean = p.lunge * 3.0
    ribs = [where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0]) * 6 / TAU + 100, 1.0) < .22, 'pat')] + marks(p, every=3.0)
    tr = m.ell((lean * .3, 9.6 + b, 0), (3.5, 9.6, 3.5), 'body', cut=(.9, None), paint=ribs)
    for z, (ey, top) in ((1, (7.2, 14.0)), (-1, (9.6, 16.6))):
        m.chain([(lean * .3, ey + .6 + b, z * 2.6), (lean * .3, ey + b, z * 6.4), (lean * .5, ey + 2.2 + b, z * 6.9), (lean * .6 + p.lunge * 1.2, top + b, z * 6.9)], [1.7, 1.7, 1.6, 1.5], 'body', paint=ribs)
        sx, sy = p.step(0 if z > 0 else .5, .9, .8); m.ell((.4 + sx, .9 + sy, z * 1.7), (1.9, .95, 1.5), 'pat')
        m.eye(*m.on((lean * .3, 9.6 + b, 0), (3.5, 9.6, 3.5), (1, .1, z * .42)), .75, 'big')
    a_, n_ = m.on((lean * .3, 9.6 + b, 0), (3.5, 9.6, 3.5), (1, -.06, .2)); b_, _ = m.on((lean * .3, 9.6 + b, 0), (3.5, 9.6, 3.5), (1, -.06, -.2)); m.line(a_, b_, n_)
    T = V(lean * .5, 19.4 + b, 0)
    for i in range(5): a = i * TAU / 5; m.ell(T + V(math.cos(a) * 1.25, .35, math.sin(a) * 1.25), (.95, .6, .95), 'feat')
    m.ball(T + V(0, .65, 0), .7, '#f4e27a')
    if p.lod:
        for i in range(6):
            a = (i + .5) * TAU / 6
            for y in (4, 7.5, 11, 14.5): q, n = m.on((lean * .3, 9.6 + b, 0), (3.5, 9.6, 3.5), (math.cos(a), (y - 9.6) / 9.6, math.sin(a))); m.limb(q, q + n * .9, .12, .05, 'acc')
    crest(m, p, [(-1.6, 18.6 + b, 0), (-1.2, 15.6 + b, 0)], .6)


@creature('sun_cobra')
def sun_cobra(m, p):
    """SUN COBRA - a hooded cobra, reared.
    Reference: no limbs at all. The hind two-thirds of the body lie coiled on the ground; the front third stands straight up from
    the coil. Just below the head the neck spreads sideways into a flat HOOD, widest near the top and tapering down into the neck;
    seen from the side the hood is thin. The front of the hood and throat are pale; on the BACK of the hood is a dark eye-mark.
    A small blunt head held level on top, eyes to the sides, and a forked tongue. Dark diamonds along the back; the tail ends in a
    fine point."""
    sway = math.sin(p.t * TAU) * 1.0 if p.t is not None else 0.0; b = p.bob * .5; st = p.lunge
    P = [belly(below=-.35), spots('pat', every=2.4, size=.4, top=.25, seed=2)] + marks(p, every=2.2)
    pts = []; rr = []
    for i in range(22):                                                                                              # the coil on the ground, tail outermost
        u = i / 21.0; a = math.radians(210 + u * 560); R = 6.4 - u * 3.4; pts.append(V(-2.2 + math.cos(a) * R, 1.5 + u * 1.2, math.sin(a) * R * .8)); rr.append(.35 + min(1.0, u * 3.2) * 1.2)
    body = m.chain(pts, rr, 'body', paint=P)
    top = V(1.2 + st * 3.6 + sway * .3, 13.2 + b - max(0.0, st) * 3.0 + min(0.0, st) * -1.0, sway)
    neck = [pts[-1], V(-.6, 5.4, sway * .2), V(.4 + st * 1.2, 9.4 + b, sway * .6), top]
    m.chain(neck, [1.55, 1.5, 1.4, 1.25], 'body', part=body, paint=P)
    hc = lerp(neck[2], top, .45)
    m.ell(hc + V(0, -1.6, 0), (.8, 3.4, 2.0), 'body', euler(0, -10 - st * 22, 0), part=body, paint=[where(lambda Q, N: N[:, 0] > .1, 'belly')])      # the hood tapers down into the neck
    m.ell(hc + V(0, .5, 0), (.85, 3.6, 3.1), 'body', euler(0, -10 - st * 22, 0), part=body, paint=[where(lambda Q, N: N[:, 0] > .1, 'belly'), where(lambda Q, N, c=hc: (N[:, 0] < -.2) & (np.abs(np.sqrt((Q[:, 1] - c[1] - .6) ** 2 + Q[:, 2] ** 2) - 1.5) < .5), 'pat')])      # the hood
    H = top + V(1.5, .9, 0); head = m.ell(H, (2.3, 1.45, 1.7), 'body', paint=[belly(below=-.3)])
    for z in (-1, 1): m.eye(*m.on(H, (2.3, 1.45, 1.7), (.4, .35, z)), .45, 'slit')
    m.line(H + V(2.2, -.35, .4), H + V(.3, -.6, 1.4), (.2, -.4, 1)); m.line(H + V(2.2, -.35, -.4), H + V(.3, -.6, -1.4), (.2, -.4, -1))
    if p.lod or st > .3:
        tg = m.limb(H + V(2.2, -.4, 0), H + V(3.6, -.7, 0), .16, .12, 'feat'); m.limb(H + V(3.6, -.7, 0), H + V(4.3, -.5, .4), .12, .05, 'feat', tg); m.limb(H + V(3.6, -.7, 0), H + V(4.3, -.9, -.4), .12, .05, 'feat', tg)
    crest(m, p, [(-.2, 8.0 + b, 0), (-.6, 6.0 + b, 0)], .5)


@creature('dust_jackal')
def dust_jackal(m, p):
    """DUST JACKAL - a golden jackal.
    Reference: between a fox and a wolf, and leaner than either: a narrow chest, a tucked-up belly and long thin legs. A fine pointed
    muzzle, and two ears that are big for the head, upright and pointed. A dark saddle over the back from shoulder to hip. The tail
    is bushy but short, hangs straight down and ends dark. Pale throat, belly and inner legs. Four legs, four-toed paws."""
    b = p.bob * .5; hx = p.lunge * 2.4 - (1.0 if p.hurt else 0); hy = -max(0.0, p.lunge) * 1.4 + (.6 if p.hurt else 0)
    P = [belly(), saddle('pat', x0=-5.0, x1=3.6, top=.45)] + marks(p, every=2.6)
    body = m.ell((0, 10.4 + b, 0), (6.8, 3.0, 2.7), 'body', euler(0, 4, 0), paint=P)
    m.ell((4.4, 10.5 + b, 0), (3.2, 3.6, 2.8), 'body', part=body, paint=[belly(front=10.8)] + P[1:])
    m.ell((-4.8, 10.5 + b, 0), (3.0, 3.2, 2.8), 'body', part=body, paint=P)
    m.chain([(-7.0, 10.8 + b, 0), (-9.2, 8.4 + b, 0), (-9.8, 5.2 + b, 0), (-9.4, 3.6 + b, 0)], [1.1, 1.7, 1.5, .6], 'body', paint=[where(lambda Q, N: Q[:, 1] < 5.2, 'pat')])
    for z in (-1, 1):
        hindleg(m, p, (-5.2, 9.2 + b, z * 1.8), (-6.2, 0, z * 1.9), .74, 'body', .5 if z > 0 else 0, stride=2.6, lift=1.7, foot_r=.72, thigh=2.0, toes=3)
        foreleg(m, p, (4.6, 8.2 + b, z * 1.6), (5.1, 0, z * 1.7), .7, 'body', 0 if z > 0 else .5, stride=2.6, lift=1.7, foot_r=.7, toes=3)
    H = V(9.6 + hx, 14.6 + b + hy, 0)
    m.limb((5.8, 11.8 + b, 0), H + V(-.9, -.8, 0), 2.3, 1.9, 'body', part=body, paint=[belly(below=-.2)])
    head = m.ell(H, (2.6, 2.2, 2.4), 'body', paint=[belly(below=-.35)])
    tip = H + V(5.0, -1.4, 0); m.limb(H + V(1.4, -.6, 0), tip, 1.35, .75, 'body', part=head, paint=[belly(below=-.1)]); m.ball(tip + V(.35, .15, 0), .55, 'eye', part=head)
    for z in (-1, 1):
        ear = m.ell(H + V(-.8, 3.7, z * 1.6), (1.25, 2.9, .6), 'body', euler(z * -60, 6, z * 12))
        m.ell(H + V(-.5, 3.6, z * 1.7), (.75, 2.1, .4), 'belly', euler(z * -60, 6, z * 12), part=ear)
        m.eye(*m.on(H, (2.6, 2.2, 2.4), (.72, .3, z * .72)), .5, 'dot')
    m.line(tip + V(-.2, -.7, .5), tip + V(-2.8, -1.0, 1.0), (.2, -.5, 1)); m.line(tip + V(-.2, -.7, -.5), tip + V(-2.8, -1.0, -1.0), (.2, -.5, -1))
    crest(m, p, [(-4, 13.6 + b, 0), (-1.5, 13.6 + b, 0), (1, 13.7 + b, 0)], .7)


@creature('dune_strider')
def dune_strider(m, p):
    """DUNE STRIDER - an ostrich.
    Reference: a big egg of a body, dark-feathered, carried level and high on TWO very long bare legs. Each leg has a thick muscled
    thigh close under the body, then a joint that bends BACKWARD (a bird's ankle, where a knee would seem to be), then a long thin
    shank down to a foot with two toes, one much bigger. Small wings folded on the flanks, edged with white plumes, and a puff of
    white plumes for a tail. A very long, thin, bare neck rising from the front of the body, a small flat head on top with large
    eyes and a broad flat beak."""
    b = p.bob * .6; hx = p.lunge * 3.4 - (1.2 if p.hurt else 0); hy = -max(0.0, p.lunge) * 9.0 + (1.0 if p.hurt else 0)
    body = m.ell((0, 19.2 + b, 0), (6.6, 5.2, 4.8), 'feat', euler(0, -5, 0), paint=marks(p, every=3.0))
    m.ell((-6.2, 20.0 + b, 0), (2.7, 2.5, 2.9), 'belly'); m.ell((-7.6, 18.6 + b, 0), (1.9, 1.9, 2.2), 'belly')        # tail plumes
    for z in (-1, 1):
        wing(m, (3.4, 20.6 + b, z * 4.3), (-5.2, 17.6 + b, z * 4.8), 5.4, 'feat', face=(0, 0, z), thick=1.1, belly_at=.5, paint=[where(lambda Q, N: Q[:, 1] < 17.6 + b, 'belly')])       # wing: from the shoulder back to the white plumes
        sx, sy = p.step(0 if z > 0 else .5, 3.4, 2.6); f = V(.9 + sx, sy, z * 2.5); hip = V(.4, 16.0 + b, z * 2.4); ank = ik(hip, f + V(0, .9, 0), 8.2, 9.4, -1)
        lg = m.limb(hip, ank, 2.2, .95, 'body'); m.limb(ank, f + V(0, .8, 0), .85, .7, 'body', lg)
        m.limb(f + V(0, .6, 0), f + V(3.0, .35, z * .2), .75, .3, 'acc', lg); m.limb(f + V(0, .6, 0), f + V(1.8, .3, z * 1.1), .5, .22, 'acc', lg)      # two toes
    top = V(7.2 + hx, 31.6 + b + hy, 0)
    m.chain([(4.4, 21.6 + b, 0), (6.6 + hx * .3, 25.8 + b + hy * .2, 0), (6.9 + hx * .7, 29.4 + b + hy * .7, 0), top], [1.6, 1.05, .95, .95], 'body')
    H = top + V(1.1, .9, 0); head = m.ell(H, (1.95, 1.35, 1.45), 'body')
    m.limb(H + V(1.3, -.2, 0), H + V(3.7, -.7, 0), .95, .42, 'acc', head)
    for z in (-1, 1): m.eye(*m.on(H, (1.95, 1.35, 1.45), (.3, .35, z)), .58, 'big')
    crest(m, p, [(-3, 24.4 + b, 0), (0, 24.6 + b, 0)], .9)


@creature('dome_tortoise')
def dome_tortoise(m, p):
    """DOME TORTOISE - a giant tortoise with a garden on its shell.
    Reference: a high domed shell, a ring of plates round its rim and big plates over the top divided by grooves; flat underneath.
    FOUR thick straight legs like an elephant's come out from under the shell at its corners, flat-footed with blunt claws. The head
    comes out of the front opening on a wrinkled neck: blunt, with a beak of a mouth and small eyes. A short pointed tail at the
    back. When hurt it pulls its head in. On top, a tuft or two of green and a flower."""
    b = p.bob * .3; hx = p.lunge * 3.2 - (4.0 if p.hurt else 0)
    scutes = [where(lambda Q, N: ((np.mod(Q[:, 0] + 20, 5.0) < .5) | (np.mod(Q[:, 2] + 20, 5.0) < .5)) & (N[:, 1] > .15), 'pat')] + marks(p, every=4.0)
    sh = m.ell((0, 6.6 + b, 0), (10.0, 10.4, 8.4), 'feat', cut=(5.4 + b, None), paint=scutes)
    m.ell((0, 5.4 + b, 0), (10.5, 1.3, 8.9), 'pat'); m.ell((0, 4.5 + b, 0), (8.8, 1.5, 7.2), 'belly')                 # the rim, and the flat underside
    for z in (-1, 1):
        for (x, ph) in ((6.2, 0 if z > 0 else .5), (-6.2, .5 if z > 0 else 0)):
            sx, sy = p.step(ph, 1.6, 1.0); f = V(x + sx, sy, z * 5.6)
            lg = m.limb((x, 5.0 + b, z * 5.2), f + V(0, 1.7, 0), 2.3, 2.0, 'body'); m.ell(f + V(.4, 1.2, 0), (2.4, 1.2, 2.1), 'body', part=lg)
            if p.lod:
                for i in range(3): m.ball(f + V(2.4, .6, z * 0 + (i - 1) * 1.1), .42, 'acc', part=lg)
    N0 = V(8.4, 6.0 + b, 0); H = V(13.6 + hx, 8.6 + b, 0)
    m.chain([N0, lerp(N0, H, .55) + V(0, .2, 0), H + V(-1.2, -.3, 0)], [2.2, 1.9, 1.8], 'body', paint=[where(lambda Q, N: np.mod(Q[:, 0], 1.3) < .3, 'dark')])
    head = m.ell(H, (2.5, 2.0, 2.1), 'body')
    for z in (-1, 1): m.eye(*m.on(H, (2.5, 2.0, 2.1), (.45, .4, z)), .45, 'dot')
    m.line(H + V(2.4, -.5, .5), H + V(.6, -.8, 1.7), (.2, -.4, 1)); m.line(H + V(2.4, -.5, -.5), H + V(.6, -.8, -1.7), (.2, -.4, -1))
    m.limb((-9.4, 5.0 + b, 0), (-11.8, 3.6 + b, 0), 1.0, .3, 'body')
    for (x, z, h) in ((-1.5, 1.5, 2.6), (1.0, -1.8, 2.0), (-3.2, -1.0, 1.8)):                                          # the garden
        q = V(x, 16.6 + b - (x * x + z * z) * .05, z); m.limb(q, q + V(.3, h, 0), .5, .2, '#5e9a3a'); m.ell(q + V(.5, h * .6, .4), (.9, .5, .5), '#5e9a3a')
    m.ball((-1.2, 19.6 + b, 1.5), .75, '#f0a0c0')
    crest(m, p, [(-5, 15.2 + b, 0), (4.5, 15.4 + b, 0)], 1.0)


@creature('sandstone_golem')
def sandstone_golem(m, p):
    """SANDSTONE GOLEM - ruins that got up and walked.
    Reference: a figure built of squared sandstone blocks, like a wall that stood up. Two pillar legs on slab feet. A torso of big
    blocks, broader at the shoulders than at the waist. A small block of a head sunk between the shoulders, with a heavy brow, a dark
    slot beneath it and two lit eyes in the slot. Two long arms that hang past the hips: an upper block, a heavier forearm block and
    a great square fist. The courses of stone do not quite line up; a crack runs down the chest."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge
    glow = m.pal.get('glow') or '#6ae0ff'
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.2)
        m.box((sx * .6, 5.4 + sy * .5, z * 3.3), (2.4, 4.3, 2.3), 'body'); m.box((.9 + sx, 1.3 + sy, z * 3.4), (3.5, 1.3, 2.8), 'pat')      # pillar leg, slab foot
    m.box((0, 10.8 + b, 0), (4.4, 1.6, 5.2), 'pat')
    m.box((.2, 15.2 + b, 0), (5.0, 3.0, 6.2), 'body', euler(3, 0, 0)); m.box((.5, 20.6 + b, 0), (5.6, 2.6, 7.4), 'belly', euler(-2, 0, 0))      # two courses: waist, and the wider chest
    for z in (-1, 1):
        ang = math.radians((sw * 16 * z) + (z > 0) * (slam * 95 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); S = V(.4, 22.0 + b, z * 9.4)
        d = lambda L: S + V(math.sin(ang) * L, -math.cos(ang) * L, 0)
        m.box(S + V(0, .6, 0), (3.1, 2.4, 2.5), 'body', euler(0, 0, z * 8))                                           # shoulder block
        m.box(d(4.6), (1.9, 2.6, 1.9), 'pat', euler(0, math.degrees(ang), 0)); m.box(d(9.6), (2.3, 2.9, 2.3), 'body', euler(0, math.degrees(ang), 0)); m.box(d(14.4), (2.9, 2.5, 2.9), 'belly', euler(0, math.degrees(ang), 0))
    H = V(1.5, 25.6 + b, 0)
    m.box(H, (2.9, 2.5, 2.9), 'body'); m.box(H + V(.9, 1.9, 0), (3.0, .85, 3.2), 'belly'); m.box(H + V(2.75, -.1, 0), (.3, .75, 2.3), 'deep')      # head, brow, the dark slot
    for z in (-1, 1): m.dot(H + V(3.06, -.1, z * 1.1), (1, 0, 0), glow, .5)
    m.line((5.82, 22.6 + b, -2.0), (5.7, 19.4 + b, .6), (1, 0, 0), w=2); m.line((5.7, 19.4 + b, .6), (5.25, 16.6 + b, -.6), (1, 0, 0), w=2)
    crest(m, p, [(-2.5, 23.4 + b, 0), (-2.5, 20.6 + b, 3)], 1.2)
