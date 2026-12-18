"""Greenmeadow: the first island's creatures."""
import math
from sculpt import *
from . import creature


@creature('meadow_hopper')
def meadow_hopper(m, p):
    """MEADOW HOPPER - a wild rabbit.
    Reference: compact body with an arched back, highest over the hips. Hind legs much longer and heavier than the fore: a big round
    thigh, and a long foot that lies flat on the ground. Short straight forelegs under the chest. Round head, blunt muzzle, eyes large
    and set on the SIDES of the head (so from the front each shows only as a sliver). Two long upright ears, longer than the head,
    rooted close together on the crown, pink inside, the openings facing forward and a little out. A short white tuft of a tail.
    Pale belly, chin and inner ear. Four legs, two ears, two eyes, one tail."""
    b = p.bob * .5; hx = p.lunge * 1.6 - (1.0 if p.hurt else 0); hy = -abs(p.lunge) * .5
    P = [belly()]
    if p.pattern == 'stripes': P.append(stripes(every=2.2))
    if p.pattern == 'spots': P.append(spots(every=2.6))
    if p.pattern == 'saddle': P.append(saddle(x0=-3.5, x1=2.5))
    body = m.ell((-.6, 5.3 + b, 0), (5.4, 3.9, 3.5), 'body', euler(0, -9, 0), paint=P)
    m.ell((-2.9, 5.9 + b, 0), (3.9, 4.1, 3.7), 'body', part=body, paint=P)                       # the hips: the high point of the back
    m.ell((3.0, 4.7 + b, 0), (2.9, 3.1, 2.9), 'body', part=body, paint=[belly(front=5.2)])        # chest
    m.ball((-6.7, 5.4 + b, 0), 1.65, 'belly')                                                     # tail
    for z in (-1, 1):
        hindleg(m, p, (-3.0, 4.8 + b, z * 2.7), (-2.2, 0, z * 2.9), .95, 'body', .5 + (.06 if z > 0 else 0), stride=1.4, lift=1.2, foot_r=1.15, thigh=2.5, toes=3)
        foreleg(m, p, (3.5, 4.0 + b, z * 1.7), (4.3, 0, z * 1.8), .78, 'body', 0 + (.06 if z > 0 else 0), stride=1.2, lift=1.0, foot_r=.8, toes=3)
    H = V(6.0 + hx, 8.5 + b + hy, 0)
    m.limb((3.6, 6.6 + b, 0), H + V(-.8, -.6, 0), 2.6, 2.3, 'body', paint=[belly()])              # neck
    head = m.ell(H, (2.9, 2.75, 2.6), 'body', paint=[belly(below=-.5)])
    m.ell(H + V(2.3, -.75, 0), (1.55, 1.35, 1.55), 'body', part=head, paint=[belly(below=-.1)])   # muzzle
    for z in (-1, 1):
        m.ell(H + V(1.6, -.9, z * 1.3), (1.2, 1.1, 1.0), 'body', part=head, paint=[belly(below=-.2)])          # cheek
        root = H + V(-.9, 2.2, z * .95); tip = H + V(-1.7, 8.6, z * 1.5)
        ear = m.ell(lerp(root, tip, .52), (1.25, 3.7, .6), 'body', euler(z * -18, 7, z * -6))
        m.ell(lerp(root, tip, .5) + V(.25, 0, z * .32), (.75, 3.0, .35), 'feat', euler(z * -18, 7, z * -6), part=ear)
        m.eye(*m.on(H, (2.9, 2.75, 2.6), (.42, .22, z)), .72, 'big')
    m.dot(H + V(3.8, -.45, 0), (1, .1, 0), m.pal['feat'], .28)                                    # nose
    m.line(H + V(3.4, -1.4, .5), H + V(2.6, -1.75, 1.0), (.5, -.3, 1)); m.line(H + V(3.4, -1.4, -.5), H + V(2.6, -1.75, -1.0), (.5, -.3, -1))
    if p.lod:
        for z in (-1, 1):
            for dy in (-.2, .5): m.limb(H + V(3.0, -1.0, z * 1.2), H + V(3.4, -1.3 + dy * 1.6, z * 3.4), .06, .04, 'acc')
    crest(m, p, [(-3.5, 9.8 + b, 0), (-1.2, 9.4 + b, 0), (1.2, 8.6 + b, 0)], .8)
    if p.horn > 1.25: m.limb(H + V(1.4, 2.4, 0), H + V(2.2, 4.6, 0), .5, .1, 'acc')


@creature('thistle_boar')
def thistle_boar(m, p):
    """THISTLE BOAR - a wild boar with a ridge of thistle down its back.
    Reference: a wedge of an animal, tallest at the shoulder and falling away to narrow hindquarters. Barrel body on four short thin
    legs ending in cloven hooves. A long cone of a head, carried low, ending in a flat disc of a snout with two nostrils. Two tusks:
    the lower canines, rising from the sides of the lower jaw and curving up and back outside the lip, one each side. Small pointed
    ears set upright behind the eyes. Small eyes high on the head. A bristling mane from the crown down the spine (here green
    thistle). A thin tail with a tuft. Four legs, two tusks, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 1.8 - (1.2 if p.hurt else 0); hy = -ch * 1.6 + (.8 if p.hurt else 0)
    P = [belly()] + marks(p, every=3.0, x0=-6, x1=3)
    body = m.ell((-.5, 8.4 + b, 0), (9.0, 5.4, 4.7), 'body', euler(0, 5, 0), paint=P)
    m.ell((4.2, 9.6 + b, 0), (5.2, 5.4, 4.6), 'body', part=body, paint=P)                         # the shoulder hump
    m.ell((-5.6, 8.0 + b, 0), (4.4, 4.7, 4.2), 'body', part=body, paint=P)                        # narrow hindquarters
    for z in (-1, 1):
        hindleg(m, p, (-6.2, 6.4 + b, z * 2.5), (-6.8, 0, z * 2.6), .95, 'dark', .5 if z > 0 else 0, stride=1.9, lift=1.3, foot_mat='hoof', foot_r=.9, thigh=2.1)
        foreleg(m, p, (5.0, 6.0 + b, z * 2.5), (5.3, 0, z * 2.6), .95, 'dark', 0 if z > 0 else .5, stride=1.9, lift=1.3, foot_mat='hoof', foot_r=.9)
    tl = m.chain([(-9.2, 9.6 + b, 0), (-10.9, 8.4 + b, 0), (-11.2, 5.6 + b, 0)], [.6, .42, .34], 'body'); m.ball((-11.2, 5.0 + b, 0), .85, 'pat', part=tl)
    H = V(10.6 + hx, 8.2 + b + hy, 0)
    m.limb((7.4, 9.4 + b, 0), H + V(-.6, .2, 0), 4.6, 3.9, 'body', part=body, paint=P)            # a neck as thick as the body
    head = m.ell(H, (4.0, 3.7, 3.4), 'body', euler(0, -12, 0), paint=[belly(below=-.45)])
    tip = H + V(7.0, -2.4, 0)
    m.limb(H + V(2.2, -.9, 0), tip, 2.5, 1.75, 'body', part=head, paint=[belly(below=-.45)])      # the long snout
    m.ell(tip + V(.55, 0, 0), (.55, 1.75, 1.75), 'belly', part=head)                              # its flat disc
    for z in (-1, 1):
        m.dot(tip + V(1.1, .1, z * .65), (1, 0, 0), 'ink', .22)                                   # nostril
        m.chain([H + V(4.6, -2.7, z * 1.7), H + V(5.3, -1.6, z * 2.5), H + V(4.9, .2, z * 2.9)], [.62, .5, .16], 'acc')         # tusk: up and back outside the lip
        m.ell(H + V(-1.6, 3.4, z * 2.3), (.95, 1.9, .5), 'body', euler(z * -25, 12, z * 22), part=head)                         # ear
        m.eye(*m.on(H, (4.0, 3.7, 3.4), (.45, .42, z), euler(0, -12, 0)), .5, 'dot')
    mouth = [H + V(6.8, -3.3, 1.5), H + V(3.4, -2.9, 2.6)]; m.line(mouth[0], mouth[1], (.2, -.4, 1)); m.line(mouth[0] * V(1, 1, -1), mouth[1] * V(1, 1, -1), (.2, -.4, -1))
    for i in range(7):                                                                           # the thistle mane, crown to mid-back
        t = i / 6.0; q = lerp(H + V(-1.0, 3.6, 0), V(-4.5, 13.2 + b, 0), t) + V(0, math.sin(t * math.pi) * 1.3, 0)
        m.ell(q, (1.5, 1.5 + .5 * math.sin(t * math.pi), 1.1), 'feat', euler(0, 20, 0))
    crest(m, p, [(-7.5, 12.4 + b, 0), (-5.8, 13.0 + b, 0)], 1.0)


@creature('clover_stag')
def clover_stag(m, p):
    """CLOVER STAG - a young stag, dappled like clover.
    Reference: a light, level body carried high on four long thin legs with small dark hooves; the hind leg shows its hock, bent back,
    halfway down. A long neck rising forward from the shoulders. A small head with a tapering muzzle and a dark nose. Two large ears
    held out to the sides, BELOW the antlers. Two antlers, one from above each eye: each a main beam that climbs up, back and outward
    and then curves forward at the top, with a brow tine pointing forward low down and a second tine forward higher up. A short tail,
    white beneath, over a pale rump. Pale belly and throat, pale spots along the back. Four legs, two antlers, two ears."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.0 - (1.2 if p.hurt else 0); hy = -ch * 5.0 + (1.0 if p.hurt else 0) - max(0.0, -p.lunge) * 0
    P = [belly(), spots('pat', every=2.6, size=.34, top=.25)] + marks(p, every=3.0)
    body = m.ell((0, 16.0 + b, 0), (8.0, 4.2, 3.5), 'body', paint=P)
    m.ell((5.0, 16.0 + b, 0), (4.2, 4.6, 3.5), 'body', part=body, paint=[belly(front=16.5)] + P[1:])   # chest
    m.ell((-5.6, 16.3 + b, 0), (4.2, 4.4, 3.6), 'body', part=body, paint=P)                           # haunch
    m.ell((-9.3, 17.3 + b, 0), (1.15, 1.7, 1.0), 'belly', euler(0, 25, 0))                            # tail
    for z in (-1, 1):
        hindleg(m, p, (-6.0, 14.2 + b, z * 2.2), (-7.0, 0, z * 2.3), .82, 'body', .5 if z > 0 else 0, stride=2.6, lift=1.8, foot_mat='hoof', foot_r=.75, thigh=2.3, paint=[below_y(1.4, 'hoof')])
        foreleg(m, p, (5.2, 13.2 + b, z * 2.1), (5.7, 0, z * 2.2), .78, 'body', 0 if z > 0 else .5, stride=2.6, lift=1.8, foot_mat='hoof', foot_r=.72, paint=[below_y(1.4, 'hoof')])
    H = V(11.4 + hx, 25.4 + b + hy, 0)
    m.limb((6.4, 17.4 + b, 0), H + V(-1.2, -1.4, 0), 2.9, 1.9, 'body', part=body, paint=[belly(below=-.1)])          # neck
    head = m.ell(H, (2.5, 2.2, 2.0), 'body', paint=[belly(below=-.5)])
    nose = H + V(4.6, -1.7, 0); m.limb(H + V(1.2, -.5, 0), nose, 1.6, 1.0, 'body', part=head, paint=[belly(below=-.35)]); m.ball(nose + V(.5, .1, 0), .62, 'hoof', part=head)
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-1.2, .9, z * 2.6), (.85, 1.0, 2.0), 'body', euler(z * 20, 0, z * -28))                           # ear: out to the side, below the antler
        m.eye(*m.on(H, (2.5, 2.2, 2.0), (.4, .3, z)), .5, 'dot')
        base = H + V(-.5, 1.9, z * 1.0)
        A = lambda dx, dy, dz: base + V(dx, dy, z * dz) * hs
        beam = m.chain([base, A(-.9, 2.8, 1.2), A(-1.6, 5.8, 2.3), A(-1.0, 8.4, 2.9), A(.5, 10.0, 3.0)], [.62, .55, .46, .36, .14], 'acc')
        m.limb(A(-.3, 1.2, .5), A(2.2, 2.6, 1.0), .42, .12, 'acc', beam)                                              # brow tine, forward
        m.limb(A(-1.5, 5.4, 2.2), A(.9, 7.4, 2.8), .4, .12, 'acc', beam)                                              # second tine, forward
        m.limb(A(-1.1, 8.0, 2.8), A(-2.6, 9.6, 3.4), .34, .12, 'acc', beam)                                           # back point of the crown
    m.line(nose + V(.2, -.75, .7), nose + V(-2.0, -.9, 1.1), (.2, -.5, 1)); m.line(nose + V(.2, -.75, -.7), nose + V(-2.0, -.9, -1.1), (.2, -.5, -1))
    crest(m, p, [(-6, 20.8 + b, 0), (-3, 20.4 + b, 0), (0, 20.3 + b, 0), (3, 20.6 + b, 0)], 1.0)


@creature('dew_slime')
def dew_slime(m, p):
    """DEW SLIME - a living drop of dew.
    Reference: one soft dome that spreads into a skirt where it meets the ground, and nothing else: no limbs. Its face is on its
    FRONT: two large dark eyes set wide, and a small mouth between and below them. A darker core hangs inside it, seen through both
    flanks. A wet shine on its upper front. It keeps its volume: when it flattens it spreads, when it rears it narrows."""
    sq = (math.sin(p.t * TAU) * .16 if p.t is not None else .04 * p.breath) + (.2 * abs(p.lunge) if p.lunge < 0 else -.26 * p.lunge)
    rx, ry = 7.0 * (1 + sq), 5.3 * (1 - sq * 1.2); hop = max(0.0, -math.sin(p.t * TAU)) * 2.0 if p.t is not None else 0.0
    sh = unit((.25, .8, .5))
    P = [where(lambda Q, N: ((Q[:, 0] + 2.4) / 2.0) ** 2 + ((Q[:, 1] - hop - ry * .55) / 1.5) ** 2 < 1.0, 'belly'), where(lambda Q, N: N @ sh > .978, 'feat')] + marks(p, every=3.2, x0=-3, x1=3)
    C = V(0, ry * .62 + hop, 0); m.floor = 0.0 if hop < .1 else None                                                   # one soft dome, sunk a little into the ground it sits on
    body = m.ell(C, (rx, ry, rx * .92), 'body', paint=P)
    for z in (-1, 1): m.eye(*m.on(C, (rx, ry, rx * .92), (1, .16, z * .8)), 1.2, 'big')
    a_, _ = m.on(C, (rx, ry, rx * .92), (1, -.22, .16)); b_, n_ = m.on(C, (rx, ry, rx * .92), (1, -.22, -.16)); m.line(a_, b_, n_)
    if p.horn > 1.25: m.limb(C + V(1.0, ry * .9, 0), C + V(2.0, ry * .9 + 2.6, 0), .7, .12, 'acc')
    crest(m, p, [(-3, ry * 1.52 + hop, 0), (0, ry * 1.6 + hop, 0), (3, ry * 1.52 + hop, 0)], .9)


@creature('bramble_hen')
def bramble_hen(m, p):
    """BRAMBLE HEN - a hedge hen.
    Reference: a plump body, deep in the breast at the front, the back rising to a fan of tail feathers held upright at the rear.
    A small head on a short upright neck. A single red comb along the top of the head, front to back, in three or four points; two
    red wattles hanging under the beak. A short pointed beak. Two wings folded flat against the sides. TWO legs, bare and yellow,
    set under the middle of the body, each with three toes forward and one back. Eyes on the sides of the head."""
    b = p.bob * .5; peck = max(0.0, p.lunge); hx = p.lunge * 1.4 - (.8 if p.hurt else 0) + peck * 1.6; hy = -peck * 3.2 + (.4 if p.hurt else 0)
    P = marks(p, every=2.4, x0=-3, x1=2)
    body = m.ell((-.3, 6.2 + b, 0), (5.2, 4.1, 3.9), 'body', euler(0, -12, 0), paint=P)
    m.ell((2.6, 5.4 + b, 0), (3.4, 3.6, 3.4), 'body', part=body, paint=[belly(below=-.05, front=6.6)])                 # the deep breast
    for i, (dz, pit) in enumerate(((0, 0), (-1.3, -6), (1.3, -6))):                                                  # the tail: a fan of three, upright
        m.ell((-5.3 - abs(dz) * .2, 9.4 + b - abs(dz) * .5, dz), (1.5, 3.5, .7), 'pat', euler(dz * -14, 28 + pit, 0))
    for z in (-1, 1):
        wing(m, (2.6, 8.0 + b, z * 3.3), (-4.6, 6.0 + b, z * 3.7), 5.0, 'pat', face=(0, 0, z), thick=.8, belly_at=.5)       # wing, folded: from the shoulder back along the flank
        sx, sy = p.step(0 if z > 0 else .5, 1.3, 1.2); f = V(.5 + sx, sy, z * 1.6)
        leg = m.limb((.2, 3.4 + b, z * 1.6), f + V(-.1, .7, 0), .52, .42, 'acc')
        for tx, tz in ((1.9, 0), (1.6, .95), (1.6, -.95), (-1.1, 0)): m.limb(f + V(0, .45, 0), f + V(tx, .22, tz), .36, .2, 'acc', leg)
    N = V(5.0 + hx, 11.6 + b + hy, 0)
    m.limb((3.3, 8.0 + b, 0), N + V(-.3, -.6, 0), 2.1, 1.6, 'body', part=body)                                        # neck
    head = m.ball(N, 2.0, 'body')
    m.limb(N + V(1.5, -.25, 0), N + V(3.5, -.75, 0), .85, .16, 'acc', head)                                           # beak
    for i, (dx, dy) in enumerate(((1.0, 2.0), (.1, 2.5), (-.8, 2.2), (-1.5, 1.6))): m.ell(N + V(dx, dy, 0), (.72, .9, .45), 'feat', part=head)      # comb, on the midline
    for z in (-1, 1):
        m.ell(N + V(1.3, -1.9, z * .45), (.5, .95, .45), 'feat', part=head)                                           # wattle
        m.eye(*m.on(N, 2.0, (.4, .2, z)), .45, 'dot')
    crest(m, p, [(-3, 10.4 + b, 0), (-.8, 10.4 + b, 0)], .7)


@creature('burrow_fox')
def burrow_fox(m, p):
    """BURROW FOX - a red fox.
    Reference: a slim body on four slender legs, the lower legs dark as if in stockings. A narrow, pointed muzzle with a small black
    nose; the cheeks, chin, throat and chest are white. Two large triangular ears held upright, pale inside. Eyes set forward. A long,
    full brush of a tail carried low behind, nearly as long as the body, thickest in the middle and tipped white. Four legs, two ears,
    one tail."""
    b = p.bob * .5; hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); hy = -max(0.0, p.lunge) * 1.2 + (.6 if p.hurt else 0)
    P = [belly()] + marks(p, every=2.6, x0=-4, x1=2); sock = [below_y(3.6, 'pat')]
    body = m.ell((0, 8.0 + b, 0), (6.4, 3.2, 2.8), 'body', paint=P)
    m.ell((4.1, 8.1 + b, 0), (3.2, 3.5, 2.9), 'body', part=body, paint=[belly(front=8.8)] + P[1:])                     # chest, white in front
    m.ell((-4.4, 8.2 + b, 0), (3.2, 3.4, 3.0), 'body', part=body, paint=P)
    sw = math.sin(p.t * TAU) * .8 if p.t is not None else 0
    m.chain([(-6.4, 8.6 + b, 0), (-10.2, 7.4 + b, sw), (-13.8, 6.7 + b, sw * 1.6), (-16.6, 7.0 + b, sw * 2)], [1.3, 2.3, 2.3, .9], 'body', paint=[where(lambda Q, N: Q[:, 0] < -13.9, 'belly')])
    for z in (-1, 1):
        hindleg(m, p, (-4.8, 7.0 + b, z * 1.8), (-5.5, 0, z * 1.9), .72, 'body', .5 if z > 0 else 0, stride=2.2, lift=1.5, foot_r=.7, thigh=2.0, paint=sock, toes=3)
        foreleg(m, p, (4.4, 6.4 + b, z * 1.6), (4.9, 0, z * 1.7), .68, 'body', 0 if z > 0 else .5, stride=2.2, lift=1.5, foot_r=.68, paint=sock, toes=3)
    H = V(9.4 + hx, 12.3 + b + hy, 0)
    m.limb((5.6, 9.4 + b, 0), H + V(-.9, -.8, 0), 2.4, 2.0, 'body', part=body, paint=[belly(below=-.2)])
    head = m.ell(H, (2.6, 2.3, 2.5), 'body', paint=[belly(below=-.3)])
    tip = H + V(4.9, -1.3, 0); m.limb(H + V(1.4, -.6, 0), tip, 1.4, .72, 'body', part=head, paint=[belly(below=-.15)]); m.ball(tip + V(.35, .15, 0), .56, 'eye', part=head)
    for z in (-1, 1):
        m.ell(H + V(.6, -.9, z * 1.6), (1.5, 1.2, 1.1), 'belly', part=head)                                           # white cheek
        ear = m.ell(H + V(-.9, 3.3, z * 1.55), (1.15, 2.4, .6), 'body', euler(z * -62, 6, z * 10))
        m.ell(H + V(-.75, 3.2, z * 1.55) + V(.3, 0, z * .12), (.7, 1.7, .4), 'belly', euler(z * -62, 6, z * 10), part=ear)
        m.eye(*m.on(H, (2.6, 2.3, 2.5), (.72, .3, z * .72)), .5, 'dot')
    m.line(tip + V(-.2, -.65, .5), tip + V(-2.6, -.95, 1.0), (.2, -.5, 1)); m.line(tip + V(-.2, -.65, -.5), tip + V(-2.6, -.95, -1.0), (.2, -.5, -1))
    crest(m, p, [(-4, 11.5 + b, 0), (-1.5, 11.2 + b, 0), (1, 11.2 + b, 0)], .7)


@creature('honey_beetle')
def honey_beetle(m, p):
    """HONEY BEETLE - a nectar-carrying beetle, banded like a bee.
    Reference: an insect, so three parts: a head, a thorax, and a large abdomen. SIX legs, three each side, and every one of them
    joined to the THORAX, none to the abdomen: the front pair reach forward, the middle pair out to the sides, the hind pair back.
    Each leg rises to a knee and comes down to the ground. Two antennae on the head, elbowed. Two large compound eyes on the sides of
    the head. Two pairs of wings on the back of the thorax, held up and back. The abdomen is banded amber and dark."""
    b = p.bob * .4 + 1.0; tip = p.lunge * 10; hx = p.lunge * 1.2
    ab = m.ell((-3.6, 5.2 + b, 0), (5.0, 3.8, 3.8), 'feat', euler(0, -6 + tip * .5, 0), paint=[stripes('pat', every=2.5, width=.9, top=-2), belly(below=-.6)])
    th = m.ell((2.3 + hx * .3, 5.3 + b, 0), (2.8, 2.9, 2.9), 'body')
    C = V(5.7 + hx, 4.9 + b, 0); head = m.ell(C, (1.9, 2.0, 2.1), 'body')
    for z in (-1, 1):
        m.eye(*m.on(C, (1.9, 2.0, 2.1), (.45, .3, z)), .75, 'round')
        m.chain([C + V(.7, 1.6, z * .7), C + V(2.2, 3.5, z * 1.4), C + V(3.8, 3.1, z * 1.9)], [.24, .2, .16], 'dark')           # antenna
        m.limb(C + V(1.5, -.9, z * .5), C + V(2.6, -1.3, z * .25), .32, .12, 'acc', head)                              # mandible
        for i, (ax, dx) in enumerate(((3.7, 2.4), (2.4, .2), (1.2, -2.6))):                                           # three legs a side, all from the thorax
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.0, .9)
            a_ = V(ax + hx * .3, 3.5 + b, z * 1.9); f = V(ax + dx + sx, sy, z * (4.6 + (i == 1) * .7)); k = lerp(a_, f, .5) + V(0, 3.4, z * .8)
            m.chain([a_, k, f], [.44, .36, .24], 'dark')
        fl = math.sin(p.t * TAU * 2) * 14 if p.t is not None else 0
        wing(m, (2.2, 8.0 + b, z * 1.1), (-6.8, 12.4 + b + fl * .12, z * 4.2), 4.2, 'acc', face=(.15, .6, z), thick=.3)        # forewing: rooted on the thorax, trailing back and up
        wing(m, (1.4, 7.8 + b, z * 1.2), (-5.4, 9.6 + b + fl * .1, z * 3.9), 3.0, 'belly', face=(.1, .7, z), thick=.26)        # hindwing, under it
    crest(m, p, [(-5, 9.0 + b, 0), (-2.6, 9.2 + b, 0)], .6)
    if p.horn > 1.25: m.limb(C + V(1.0, 1.6, 0), C + V(2.4, 3.6, 0), .45, .1, 'acc')


@creature('pasture_ram')
def pasture_ram(m, p):
    """PASTURE RAM - a horned ram in full fleece.
    Reference: a deep woolly barrel of a body on four dark legs with cloven hooves. A dark, bare face with a blunt muzzle. TWO horns,
    one from each side of the crown: each sweeps back, then down behind the ear, then forward under it and up again beside the cheek,
    a full curl that also winds outward away from the head, thick at the root and tapering to the tip. The ears stick out sideways
    from under the roots of the horns. Amber eyes with a bar of a pupil. A short tail. A cap of wool on the forehead."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); hy = -ch * 3.2 + (.8 if p.hurt else 0)
    P = [belly()] + marks(p, every=3.2, x0=-5, x1=3)
    body = m.ell((0, 11.2 + b, 0), (8.0, 5.6, 5.2), 'body', paint=P)
    for (x, y, r) in ((5.0, 11.6, 4.8), (-5.4, 11.4, 4.9), (1.0, 15.0, 3.4), (-3.0, 15.1, 3.3), (4.4, 14.6, 3.0), (-7.4, 12.4, 3.0)):
        m.ell((x, y + b, 0), (r, r * 1.05, r * 1.04), 'body', part=body, paint=P)                                     # the fleece, in heaps
    m.ell((-9.0, 11.2 + b, 0), (1.0, 1.7, 1.0), 'body', part=body)
    for z in (-1, 1):
        hindleg(m, p, (-5.2, 7.8 + b, z * 2.7), (-5.9, 0, z * 2.8), .95, 'pat', .5 if z > 0 else 0, stride=2.0, lift=1.4, foot_mat='hoof', foot_r=.9, thigh=1.5)
        foreleg(m, p, (4.6, 7.4 + b, z * 2.6), (4.9, 0, z * 2.7), .95, 'pat', 0 if z > 0 else .5, stride=2.0, lift=1.4, foot_mat='hoof', foot_r=.9)
    H = V(11.4 + hx, 15.4 + b + hy, 0)
    m.limb((6.8, 13.0 + b, 0), H + V(-1.2, -.4, 0), 3.4, 2.7, 'body', part=body)                                      # woolly neck
    head = m.ell(H, (2.9, 2.6, 2.4), 'pat')
    tip = H + V(4.4, -2.2, 0); m.limb(H + V(1.2, -.6, 0), tip, 1.95, 1.5, 'pat', head)                                # the bare dark face
    m.ball(H + V(-.9, 1.9, 0), 1.9, 'body')                                                                           # wool on the forehead
    m.dot(tip + V(1.2, .2, .5), (1, 0, .3), 'ink', .2); m.dot(tip + V(1.2, .2, -.5), (1, 0, -.3), 'ink', .2)
    m.line(tip + V(.9, -1.0, .8), tip + V(-1.6, -1.2, 1.3), (.2, -.5, 1)); m.line(tip + V(.9, -1.0, -.8), tip + V(-1.6, -1.2, -1.3), (.2, -.5, -1))
    hs = p.horn
    for z in (-1, 1):
        m.eye(*m.on(H, (2.9, 2.6, 2.4), (.42, .3, z)), .55, 'slit')
        m.ell(H + V(-3.4, .2, z * 3.2), (.85, .7, 1.7), 'pat', euler(z * 14, 0, z * -14))                              # ear, out sideways under the horn
        cx_, cy_ = H[0] - 3.5, H[1] + .3; pts = []; rr = []                                                             # the curl turns about a point behind the eye, by the ear
        for i in range(13):                                                                                          # the curl: back, down, forward, up, winding outward
            u = i / 12.0; a = math.radians(40 + u * 400); R = (3.5 - u * 1.4) * hs
            pts.append(V(cx_ + math.cos(a) * R, cy_ + math.sin(a) * R, z * (1.3 + u * 3.4 * hs))); rr.append(1.25 * (1 - u * .82) * (.9 + .1 * hs))
        m.chain(pts, rr, 'acc', paint=[where(lambda Q, N, c=(cx_, cy_): np.mod(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]), .5) < .14, '#7a6a48')] if p.lod else None)
    crest(m, p, [(-5, 17.6 + b, 0), (-2, 18.2 + b, 0), (1, 18.0 + b, 0)], 1.0)
