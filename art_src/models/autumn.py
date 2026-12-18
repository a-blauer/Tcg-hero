"""Emberwood: the autumn island's creatures."""
import math
from sculpt import *
from . import creature


@creature('leaf_hare')
def leaf_hare(m, p):
    """LEAF HARE - a hare the colour of fallen leaves.
    Reference: a lean hare. An arched back, highest over the hips; long hind legs with a big thigh and a long foot flat on the
    ground; short straight forelegs. A round head with a blunt muzzle; eyes on the SIDES of the head. TWO long upright ears rooted
    close together on the crown, each shaped like a pointed LEAF, broad in the middle and coming to a tip, golden inside with a
    dark midrib. A short tuft of a tail. Russet coat, pale belly. Four legs, two ears, one tail."""
    b = p.bob * .5; hx = p.lunge * 1.6 - (1.0 if p.hurt else 0); hy = -abs(p.lunge) * .5
    P = [belly()] + marks(p, every=2.4, x0=-3.5, x1=2.5)
    body = m.ell((-.6, 5.3 + b, 0), (5.4, 3.8, 3.4), 'body', euler(0, -9, 0), paint=P)
    m.ell((-2.9, 5.9 + b, 0), (3.9, 4.0, 3.6), 'body', part=body, paint=P); m.ell((3.0, 4.7 + b, 0), (2.9, 3.1, 2.9), 'body', part=body, paint=[belly(front=5.2)])
    m.ball((-6.7, 5.4 + b, 0), 1.6, 'belly')
    for z in (-1, 1):
        hindleg(m, p, (-3.0, 4.8 + b, z * 2.7), (-2.2, 0, z * 2.9), .95, 'body', .5 + (.06 if z > 0 else 0), stride=1.4, lift=1.2, foot_r=1.15, thigh=2.5, toes=3)
        foreleg(m, p, (3.5, 4.0 + b, z * 1.7), (4.3, 0, z * 1.8), .78, 'body', 0 + (.06 if z > 0 else 0), stride=1.2, lift=1.0, foot_r=.8, toes=3)
    H = V(6.0 + hx, 8.5 + b + hy, 0); HR = (2.9, 2.75, 2.6)
    m.limb((3.6, 6.6 + b, 0), H + V(-.8, -.6, 0), 2.6, 2.3, 'body', paint=[belly()])
    head = m.ell(H, HR, 'body', paint=[belly(below=-.5)]); m.ell(H + V(2.3, -.75, 0), (1.55, 1.35, 1.55), 'body', part=head, paint=[belly(below=-.1)])
    for z in (-1, 1):
        root = H + V(-.9, 2.1, z * .95); tip = H + V(-2.0, 9.6, z * 2.0)
        ear = wing(m, root, tip, 3.4, 'body', face=(.3, 0, z), thick=.5, belly_at=.5); wing(m, root + V(.3, .6, z * .25), lerp(root, tip, .88) + V(.3, 0, z * .25), 2.3, 'feat', face=(.3, 0, z), thick=.3, part=ear, belly_at=.5)      # the leaf of the ear
        m.limb(root + V(.5, .4, z * .4), lerp(root, tip, .9) + V(.5, 0, z * .4), .16, .06, 'pat', ear)               # its midrib
        m.eye(*m.on(H, HR, (.42, .22, z)), .72, 'big')
    m.dot(H + V(3.8, -.45, 0), (1, .1, 0), '#3a2420', .28)
    m.line(H + V(3.4, -1.4, .5), H + V(2.6, -1.75, 1.0), (.5, -.3, 1)); m.line(H + V(3.4, -1.4, -.5), H + V(2.6, -1.75, -1.0), (.5, -.3, -1))
    crest(m, p, [(-3.5, 9.8 + b, 0), (-1.2, 9.4 + b, 0), (1.2, 8.6 + b, 0)], .8)


@creature('acorn_squirrel')
def acorn_squirrel(m, p):
    """ACORN SQUIRREL - a red squirrel with an acorn.
    Reference: it sits UP on its haunches. A pear-shaped body, widest at the hips. Two big hind feet flat on the ground in front
    of the hips. Two short arms held to the chest, and in its two hands, against its chest, ONE acorn. A round head with a short
    muzzle, big dark eyes on the sides, and TWO upright ears each with a tuft. A huge bushy TAIL, as big as the body, that rises
    from the rump and curls up and forward over the back in an S. Red-brown, with a pale belly and chin. Two arms, two legs,
    one tail."""
    b = p.bob * .5; st = max(0.0, p.lunge); hx = p.lunge * 1.4 - (.8 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    body = m.ell((-.4, 5.2 + b, 0), (3.6, 4.6, 3.4), 'body', euler(0, -12, 0), paint=[belly(below=.2, front=5.6)] + marks(p, every=2.2))
    m.ell((-1.0, 3.4 + b, 0), (3.6, 3.2, 3.7), 'body', part=body, paint=[belly(front=3.6)])                         # the haunches
    tp = [V(-3.4, 2.6 + b, 0), V(-6.8, 5.0 + b, sw * .4), V(-6.6, 10.4 + b, sw * .8), V(-3.6, 13.4 + b, sw * 1.0), V(-2.4, 11.2 + b, sw * .9)]
    m.chain(tp, [1.8, 2.9, 3.3, 2.8, 1.6], 'body', paint=[where(lambda Q, N: N[:, 0] < -.5, 'pat')])                  # the tail: up from the rump, curling over the back
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.0, 1.0); m.ell((1.6 + sx, .7 + sy, z * 2.4), (2.6, .7, 1.2), 'body')   # the long hind foot
        S = V(1.2, 7.2 + b, z * 2.4); hand = V(3.2 + st * 2.6, 6.0 + b + st * 1.0, z * .8); m.chain([S, lerp(S, hand, .5) + V(.2, -1.0, z * .5), hand], [.85, .7, .65], 'body')      # arm, to the acorn
    A = V(3.6 + st * 2.8, 5.9 + b + st * 1.0, 0); ac = m.ell(A, (1.3, 1.6, 1.3), '#b8863a'); m.ell(A + V(0, 1.0, 0), (1.45, .8, 1.45), '#6a4a2a', part=ac); m.limb(A + V(0, 1.6, 0), A + V(.1, 2.3, 0), .2, .12, '#6a4a2a', ac)      # the acorn, in its cup
    H = V(1.4 + hx, 11.6 + b, 0); HR = (2.9, 2.7, 2.7); head = m.ell(H, HR, 'body', paint=[belly(below=-.45)])
    m.ell(H + V(2.2, -.8, 0), (1.5, 1.3, 1.5), 'belly', part=head); m.dot(H + V(3.65, -.4, 0), (1, .1, 0), '#3a2420', .28)
    for z in (-1, 1):
        ear = m.limb(H + V(-.8, 1.9, z * 1.6), H + V(-1.0, 4.4, z * 2.0), .95, .4, 'body', head); m.limb(H + V(-1.0, 4.2, z * 2.0), H + V(-1.1, 5.8, z * 2.1), .4, .08, 'pat', ear)      # ear, and its tuft
        m.eye(*m.on(H, HR, (.5, .2, z * .9)), .72, 'big')
    crest(m, p, [(-2.6, 9.0 + b, 0)], .7)


@creature('maple_stag')
def maple_stag(m, p):
    """MAPLE STAG - a red deer stag in autumn.
    Reference: a strong stag. A level body, deep at the chest, on four long legs with dark hooves; the hind leg shows its hock,
    bent back. A thick neck with a shaggy ruff of darker hair down its front. A long head, a dark nose, two ears out to the
    sides BELOW the antlers. TWO antlers, one from above each eye, RED as maple leaves: each main beam climbs up, back and outward
    and curves forward at the top, with a brow tine forward low down and two more tines higher up; a red-orange maple LEAF hangs
    from the tip of two tines on each side, rooted there. A short tail over a pale rump. Brown. Four legs, two antlers, two ears."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.0 - (1.2 if p.hurt else 0); hy = -ch * 5.0 + (1.0 if p.hurt else 0)
    P = [belly()] + marks(p, every=3.0)
    body = m.ell((0, 16.2 + b, 0), (8.4, 4.7, 4.0), 'body', paint=P)
    m.ell((5.2, 16.5 + b, 0), (4.6, 5.3, 4.1), 'body', part=body, paint=[belly(front=16.6)]); m.ell((-5.8, 16.4 + b, 0), (4.4, 4.8, 4.0), 'body', part=body, paint=P)
    m.ell((-9.2, 16.8 + b, 0), (1.5, 2.8, 2.7), 'belly', part=body); m.ell((-10.2, 17.5 + b, 0), (1.0, 1.6, .9), 'belly', euler(0, 25, 0))
    for z in (-1, 1):
        hindleg(m, p, (-6.2, 14.0 + b, z * 2.5), (-7.2, 0, z * 2.6), 1.0, 'body', .5 if z > 0 else 0, stride=2.6, lift=1.8, foot_mat='hoof', foot_r=.9, thigh=2.3, paint=[below_y(1.5, 'hoof')])
        foreleg(m, p, (5.4, 12.8 + b, z * 2.4), (5.9, 0, z * 2.5), .98, 'body', 0 if z > 0 else .5, stride=2.6, lift=1.8, foot_mat='hoof', foot_r=.88, paint=[below_y(1.5, 'hoof')])
    H = V(12.0 + hx, 25.6 + b + hy, 0); nb = V(6.6, 17.6 + b, 0); HR = (2.7, 2.4, 2.2)
    m.limb(nb, H + V(-1.3, -1.5, 0), 3.4, 2.2, 'body', part=body)
    for t in (.15, .45, .75): q = lerp(nb, H + V(-1.3, -1.5, 0), t); m.ell(q + V(1.5, -1.6, 0), (1.6, 2.6 - t, 2.4 - t * .6), 'pat', part=body)      # the ruff down the front of the neck
    head = m.ell(H, HR, 'body', paint=[belly(below=-.5)]); nose = H + V(5.0, -1.9, 0); m.limb(H + V(1.3, -.5, 0), nose, 1.75, 1.1, 'body', part=head, paint=[belly(below=-.35)]); m.ball(nose + V(.55, .1, 0), .68, 'hoof', part=head)
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-1.3, .9, z * 2.8), (.9, 1.05, 2.1), 'body', euler(z * 20, 0, z * -28)); m.eye(*m.on(H, HR, (.4, .3, z)), .52, 'dot')
        base = H + V(-.5, 2.0, z * 1.05); A = lambda dx, dy, dz: base + V(dx, dy, z * dz) * hs
        beam = m.chain([base, A(-1.0, 3.0, 1.3), A(-1.8, 6.4, 2.5), A(-1.1, 9.4, 3.2), A(.7, 11.2, 3.3)], [.72, .64, .54, .42, .16], 'acc')
        tines = [(A(-.3, 1.3, .5), A(2.6, 2.9, 1.1)), (A(-1.7, 6.0, 2.4), A(1.1, 8.2, 3.0)), (A(-1.2, 8.8, 3.1), A(-3.0, 10.8, 3.7))]
        for a0, a1 in tines: m.limb(a0, a1, .46, .12, 'acc', beam)
        for tp_ in (tines[1][1], tines[2][1]): wing(m, tp_, tp_ + V(-.6, -2.6, z * .5), 2.6, 'feat', face=(.2, 0, z), thick=.3, part=beam)      # a maple leaf, hanging from the tine
    m.line(nose + V(.2, -.8, .7), nose + V(-2.1, -1.0, 1.15), (.2, -.5, 1)); m.line(nose + V(.2, -.8, -.7), nose + V(-2.1, -1.0, -1.15), (.2, -.5, -1))
    crest(m, p, [(-6, 21.0 + b, 0), (-3, 20.8 + b, 0), (0, 20.8 + b, 0), (3, 21.4 + b, 0)], 1.0)


@creature('harvest_boar')
def harvest_boar(m, p):
    """HARVEST BOAR - a wild boar.
    Reference: heavy in front and light behind: the back is highest at the shoulders and slopes down to a small rump. A huge
    wedge of a head carried low, with a long snout ending in a flat round nose-disc. TWO tusks, one each side, rising from the
    LOWER jaw and curving up and back outside the snout. Small eyes. Two pointed ears, upright. A ridge of long dark bristles
    along the spine from the head to the middle of the back. Four short legs with dark cloven hooves. A thin tail with a tuft.
    Tawny brown. Four legs, two tusks, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); hy = -ch * 1.2 + (.6 if p.hurt else 0)
    P = [belly(below=-.4)] + marks(p, every=3.0, x0=-4, x1=3)
    body = m.ell((-.6, 9.4 + b, 0), (7.6, 4.8, 4.4), 'body', euler(0, 6, 0), paint=P)
    m.ell((4.0, 10.4 + b, 0), (4.6, 5.6, 4.7), 'body', part=body, paint=P); m.ell((-5.2, 8.8 + b, 0), (3.8, 4.2, 3.9), 'body', part=body, paint=P)
    for i, x in enumerate((6.4, 4.6, 2.8, 1.0, -.8, -2.6)): m.limb((x, 14.6 + b - i * .28, 0), (x - .9, 16.6 + b - i * .45, 0), .8, .12, 'pat', body)      # the ridge of bristles
    m.chain([V(-8.4, 9.8 + b, 0), V(-10.0, 8.0 + b, 0), V(-10.4, 6.0 + b, 0)], [.5, .34, .3], 'body'); m.ball((-10.4, 5.4 + b, 0), .7, 'pat')
    for z in (-1, 1):
        hindleg(m, p, (-5.4, 7.0 + b, z * 2.7), (-6.0, 0, z * 2.8), 1.15, 'body', .5 if z > 0 else 0, stride=2.0, lift=1.3, foot_mat='hoof', foot_r=1.0, thigh=1.9, paint=[below_y(1.5, 'hoof')])
        foreleg(m, p, (4.4, 6.8 + b, z * 2.8), (4.8, 0, z * 2.9), 1.2, 'body', 0 if z > 0 else .5, stride=2.0, lift=1.3, foot_mat='hoof', foot_r=1.0, paint=[below_y(1.5, 'hoof')])
    H = V(9.4 + hx, 9.0 + b + hy, 0); HR = (3.6, 3.3, 3.2)
    m.limb((6.4, 10.4 + b, 0), H + V(-1.6, .2, 0), 4.3, 3.6, 'body', part=body)
    head = m.ell(H, HR, 'body', euler(0, -18, 0)); snout = H + V(5.6, -2.3, 0)
    m.limb(H + V(1.6, -.8, 0), snout, 2.5, 1.55, 'body', part=head); m.ell(snout + V(.9, 0, 0), (.6, 1.5, 1.6), 'belly', part=head)      # the long snout and its nose-disc
    for z in (-1, 1):
        m.dot(snout + V(1.5, .1, z * .55), (1, 0, 0), '#3a2420', .22)
        m.chain([H + V(3.6, -3.0, z * 1.5), H + V(4.6, -2.0, z * 2.3), H + V(4.2, -.2, z * 2.6)], [.6, .46, .12], 'acc')      # tusk: from the lower jaw, up and back
        m.limb(H + V(-1.2, 2.2, z * 2.2), H + V(-1.6, 4.8, z * 2.9), 1.1, .25, 'body', head)                         # ear
        m.eye(*m.on(H, HR, (.6, .3, z * .8), euler(0, -18, 0)), .42, 'dot')
    crest(m, p, [(-5, 13.4 + b, 0), (-2, 14.2 + b, 0)], 1.0)


@creature('gourd_golem')
def gourd_golem(m, p):
    """GOURD GOLEM - a pumpkin that got up.
    Reference: a stout figure built of gourds and vines. A great round PUMPKIN for a head, wider than it is tall, ribbed from top
    to bottom, with a carved face lit from inside: two slanted triangle eyes and a jagged grin. A curled green stem on top.
    The body is a smaller, taller gourd. TWO arms and TWO legs of thick twisted green VINE; each arm ends in a hand of three vine
    fingers, each leg in a spread of roots. A broad leaf at each shoulder. Two arms, two legs, one head."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.2 - (.8 if p.hurt else 0); glow = m.pal.get('glow') or '#ffe06a'
    ribs = where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx - .4) + 7, .52) < .09, 'pat')
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.5, 1.1); f = V(.4 + sx, sy, z * 2.6)
        leg = m.chain([(0, 6.0 + b, z * 1.8), (.6 + sx * .5, 3.2 + sy * .5, z * 2.6), f + V(0, .8, 0)], [1.5, 1.25, 1.1], 'acc')
        for tx, tz in ((2.4, 0), (1.6, 1.6), (1.6, -1.6), (-1.6, .4)): m.limb(f + V(0, .7, 0), f + V(tx, .25, tz), .7, .18, 'acc', leg)
    body = m.ell((.2, 9.2 + b, 0), (3.6, 4.6, 3.6), 'belly', paint=[where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - .2) + 7, .7) < .1, 'pat')])
    for z in (-1, 1):
        ang = math.radians((sw * 18 * z) + (z > 0) * (slam * 95 if slam > 0 else slam * 140) + (z < 0) * (-slam * 20)); S = V(.4, 12.0 + b, z * 3.6)
        d = lambda L: S + V(math.sin(ang) * L, -math.cos(ang) * L, z * L * .12)
        arm = m.chain([S, d(3.8) + V(0, 0, z * .8), d(7.6)], [1.3, 1.1, 1.0], 'acc')
        for k in (-1, 0, 1): m.limb(d(7.6), d(9.8) + V(k * .9 * math.cos(ang), k * .9 * math.sin(ang), z * .4), .6, .16, 'acc', arm)      # three vine fingers
        wing(m, S + V(-.2, .4, 0), S + V(-1.6, 1.6, z * 4.4), 3.4, 'acc', face=(0, 1, 0), thick=.4, part=arm)         # a leaf at the shoulder
    H = V(.4 + hx, 17.6 + b, 0); HR = (6.2, 4.8, 6.0); head = m.ell(H, HR, 'body', paint=[ribs] + marks(p, every=3.0))
    st0 = H + V(0, 4.5, 0); stem = m.chain([st0, st0 + V(-.3, 1.8, 0), st0 + V(-1.6, 2.6, .4), st0 + V(-2.4, 1.8, .8)], [1.0, .75, .5, .25], 'acc', part=head)
    for z in (-1, 1):                                                                                            # the carved eyes: slanted triangles, lit from inside
        a_, na = m.on(H, HR, (.86, .28, z * .22)); c_, _ = m.on(H, HR, (.74, .34, z * .62)); e_, _ = m.on(H, HR, (.8, .06, z * .5))
        for q0, q1 in ((a_, c_), (c_, e_), (e_, a_)): m.line(q0, q1, na, glow, 2)
        m.dot(lerp(lerp(a_, c_, .5), e_, .4), na, glow, .8)
    pts = [m.on(H, HR, (.8, -.2 - (.14 if i % 2 else 0), (i - 3) * .2))[0] for i in range(7)]                       # the jagged grin
    for i in range(6): m.line(pts[i], pts[i + 1], (1, -.2, 0), glow, 2)
    crest(m, p, [(-2.6, 21.6 + b, 0), (-3.6, 18.6 + b, 2)], 1.0)


@creature('ember_owl')
def ember_owl(m, p):
    """EMBER OWL - a horned owl the colour of the last leaves.
    Reference: an upright, barrel-bodied bird with a very large round head and no visible neck. The face is a flat pale disc with
    two big round eyes side by side, BOTH facing forward, golden with a dark pupil, and a small hooked beak between and below them
    pointing down. TWO long feather tufts ('horns') on top of the head, set wide, leaning out. TWO wings folded down the sides
    from the shoulder to the tail, darker than the body. A short tail. TWO short feathered legs with curved talons. The breast is
    pale, barred with rust. Two legs, two wings, two tufts."""
    b = p.bob * .5; hx = p.lunge * 1.6 - (.8 if p.hurt else 0); hy = -max(0.0, p.lunge) * 1.4; op = max(0.0, p.lunge) * 30
    body = m.ell((0, 6.9 + b, 0), (4.3, 5.6, 4.2), 'body', euler(0, 10, 0), paint=[where(lambda Q, N: N[:, 0] > .15, 'belly'), where(lambda Q, N: (N[:, 0] > .15) & (np.mod(Q[:, 1], 1.6) < .5) & (np.abs(Q[:, 2]) < 3.2), 'feat')] + marks(p, every=2.6))
    m.ell((-3.3, 2.7 + b, 0), (1.7, 2.6, 2.2), 'pat', euler(0, -32, 0))
    for z in (-1, 1):
        wing(m, (.6, 11.6 + b, z * (3.9 + op * .03)), (-2.6, 2.4 + b, z * (3.9 + op * .08)), 5.0, 'feat', face=(0, 0, z), thick=.9, belly_at=.5)      # wing, folded: shoulder down the flank to the tail
        sx, sy = p.step(0 if z > 0 else .5, .9, .8); f = V(1.0 + sx, sy, z * 1.7); leg = m.limb((.4, 2.4 + b, z * 1.7), f + V(-.2, .7, 0), 1.0, .8, 'belly')
        for tx, tz in ((1.8, 0), (1.5, .9), (1.5, -.9)): m.limb(f + V(0, .5, 0), f + V(tx, .15, tz), .4, .1, 'acc', leg)
    H = V(.8 + hx, 13.6 + b + hy, 0); HR = (4.3, 4.0, 4.3); head = m.ell(H, HR, 'body')
    m.ell(H + V(1.9, -.2, 0), (2.9, 3.3, 3.8), 'belly', part=head)                                                 # the flat face
    m.limb(H + V(4.4, -.6, 0), H + V(4.5, -2.0, 0), .7, .16, 'acc', head)                                          # the beak, pointing down
    for z in (-1, 1):
        q, n = m.on(H + V(1.9, -.2, 0), (2.9, 3.3, 3.8), (.85, .16, z * .5)); m.dot(q, n, m.pal['acc'], 1.25); m.eye(q, n, .6, 'plain')      # eye: forward, golden
        m.limb(H + V(-.4, 3.0, z * 2.6), H + V(-1.0, 6.6, z * 3.8), 1.2, .15, 'pat', head)                           # the tuft
    crest(m, p, [(-3, 11.6 + b, 0), (-3.4, 8.4 + b, 0)], .9)


@creature('thorn_fox')
def thorn_fox(m, p):
    """THORN FOX - a red fox with burrs in its coat.
    Reference: slender and light on its feet. A narrow body on four slim legs, the lower legs dark like stockings. A long, bushy
    TAIL, as long as the body, carried out behind, with a WHITE tip. A slim neck and a triangular head with a long pointed muzzle,
    a dark nose and TWO big pointed ears, upright. White chin, throat and chest. A scatter of small green BURRS stuck in the fur
    along its back and tail. Rust red. Four legs, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); hy = -ch * 1.6 + (.6 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.35)] + marks(p, every=2.8)
    body = m.ell((0, 9.6 + b, 0), (6.6, 3.0, 2.7), 'body', paint=P)
    m.ell((4.0, 9.4 + b, 0), (3.2, 3.5, 2.9), 'body', part=body, paint=[belly(below=-.1, front=9.4)]); m.ell((-4.4, 9.8 + b, 0), (3.2, 3.2, 2.8), 'body', part=body, paint=P)
    tp = [V(-7.0, 10.0 + b, 0), V(-10.6, 9.0, sw * .8), V(-14.4, 9.0, sw * 1.6), V(-17.4, 10.2, sw * 2.2)]
    tail = m.chain(tp[:3], [1.3, 2.3, 2.5], 'body', part=None); m.limb(tp[2], tp[3], 2.5, .5, 'acc', tail)          # the brush, white at the tip
    for (x, y, z) in ((2.6, 12.5, .9), (-.4, 12.6, -1.0), (-3.4, 12.8, .8), (-10.4, 11.2, .6), (-13.4, 11.4, -.7)): m.ball((x, y + b, z), .62, 'feat', part=body)      # burrs
    for z in (-1, 1):
        hindleg(m, p, (-4.6, 8.4 + b, z * 1.9), (-5.2, 0, z * 2.0), .78, 'body', .5 if z > 0 else 0, stride=2.2, lift=1.5, foot_r=.82, thigh=2.2, toes=3, paint=[below_y(3.6, 'pat')])
        foreleg(m, p, (4.0, 7.6 + b, z * 1.8), (4.5, 0, z * 1.9), .76, 'body', 0 if z > 0 else .5, stride=2.2, lift=1.5, foot_r=.8, toes=3, paint=[below_y(3.6, 'pat')])
    H = V(8.4 + hx, 13.4 + b + hy, 0); HR = (2.6, 2.3, 2.4)
    m.limb((5.2, 10.8 + b, 0), H + V(-1.0, -1.0, 0), 2.3, 1.8, 'body', part=body, paint=[belly(below=-.1)])
    head = m.ell(H, HR, 'body', paint=[belly(below=-.5)]); nose = H + V(4.8, -1.4, 0); m.limb(H + V(1.2, -.5, 0), nose, 1.6, .7, 'body', part=head, paint=[belly(below=-.2)]); m.ball(nose + V(.3, .1, 0), .5, 'hoof', part=head)
    for z in (-1, 1):
        ear = m.limb(H + V(-.8, 1.4, z * 1.6), H + V(-1.0, 5.4, z * 2.3), 1.3, .2, 'body', head); m.limb(H + V(-.5, 1.8, z * 1.6), H + V(-.7, 4.2, z * 2.1), .7, .12, 'pat', ear)
        m.eye(*m.on(H, HR, (.62, .25, z * .78)), .48, 'slit')
    m.line(nose + V(0, -.6, .4), nose + V(-2.6, -.8, 1.0), (.2, -.5, 1)); m.line(nose + V(0, -.6, -.4), nose + V(-2.6, -.8, -1.0), (.2, -.5, -1))
    crest(m, p, [(-4, 13.0 + b, 0), (-1, 12.8 + b, 0), (2, 12.6 + b, 0)], .9)


@creature('scarecrow')
def scarecrow(m, p):
    """SCARECROW - the guardian of an empty field.
    Reference: a man-shaped figure of straw and old clothes that walks. TWO legs in ragged trousers, straw sticking out at the
    ankles instead of feet. A patched coat for a body, stuffed fat. A wooden crossbar runs through the sleeves, so its TWO arms
    stick straight out sideways, with a bunch of straw at each cuff for a hand. A sack for a head, tied at the neck with straw
    poking out, with a stitched line of a mouth and two round glowing eyes. A wide-brimmed, pointed HAT, bent at the tip, red.
    A patch or two on the coat. Two arms, two legs, one hat."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; st = max(0.0, p.lunge); hx = p.lunge * 1.6 - (1.0 if p.hurt else 0); glow = m.pal.get('eye') or '#ffd75e'
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.6, 1.2); f = V(.2 + sx, sy, z * 2.0)
        leg = m.chain([(0, 9.0 + b, z * 1.8), (.3 + sx * .5, 5.0 + sy * .4, z * 2.0), f + V(0, 1.6, 0)], [1.8, 1.5, 1.3], 'acc')      # trouser leg
        for k in (-1, 0, 1): m.limb(f + V(0, 1.8, 0), f + V(.9 + k * .5, .1, k * .9), .5, .12, 'belly', leg)         # straw at the ankle
    coat = m.ell((0 + hx * .3, 13.4 + b, 0), (3.8, 5.2, 3.9), 'body', paint=[where(lambda Q, N: (N[:, 0] > .3) & (np.abs(Q[:, 1] - 12.6) < 1.1) & (np.abs(Q[:, 2] - 1.4) < 1.1), 'pat'), where(lambda Q, N: (N[:, 0] > .5) & (np.abs(Q[:, 2]) < .22), 'acc')] + marks(p, every=3.0))
    m.ell((0 + hx * .3, 9.2 + b, 0), (4.1, 1.6, 4.2), 'body', part=coat)                                           # the coat's skirt
    lift = sw * .8
    for z in (-1, 1):
        S = V(hx * .4, 16.6 + b, z * 3.2); E = S + V(st * 4.0 * (z > 0), lift * z - st * 1.0 * (z > 0), z * (7.4 - st * 2.0 * (z > 0)))
        arm = m.limb(S, E, 1.7, 1.4, 'body'); m.limb(S + V(0, .2, 0), E + V(0, .2, z * 1.4), .5, .45, 'acc', arm)     # sleeve on the crossbar
        for k in range(5): a = k * TAU / 5; m.limb(E, E + V(math.cos(a) * 1.2, math.sin(a) * 1.2, z * 2.0), .5, .1, 'belly', arm)      # the straw hand
    N = V(hx * .6, 18.4 + b, 0)
    for k in range(6): a = k * TAU / 6; m.limb(N, N + V(math.cos(a) * 2.6, -.4, math.sin(a) * 2.6), .7, .12, 'belly', coat)      # straw at the neck
    H = V(.3 + hx, 21.6 + b, 0); HR = (3.3, 3.4, 3.2); head = m.ell(H, HR, 'pat')
    for z in (-1, 1): q, n = m.on(H, HR, (.86, .12, z * .46)); m.dot(q, n, '#2a1c14', .95); m.dot(q, n, glow, .55)
    pts = [m.on(H, HR, (.86, -.36 - (.06 if i % 2 else 0), (i - 2.5) * .2))[0] for i in range(6)]
    for i in range(5): m.line(pts[i], pts[i + 1], (1, -.2, 0), '#2a1c14', 1)                                        # the stitched mouth
    hat = m.ell(H + V(-.2, 2.6, 0), (5.6, .7, 5.6), 'feat'); m.chain([H + V(-.2, 2.8, 0), H + V(-.6, 6.6, 0), H + V(-2.4, 8.6, .6), H + V(-3.8, 8.0, .9)], [3.1, 1.9, .9, .3], 'feat', part=hat)      # the hat: brim, crown, bent tip
    crest(m, p, [(-3.0, 17.0 + b, 0), (-3.4, 13.4 + b, 0)], 1.0)
