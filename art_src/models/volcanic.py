"""Emberpeak: the volcanic island's creatures."""
import math
from sculpt import *
from . import creature


@creature('cinder_imp')
def cinder_imp(m, p):
    """CINDER IMP - a small fire imp.
    Reference: a stooped little figure on TWO legs, no taller than a knee. A big head for its body, with two long pointed EARS out
    to the sides, TWO short horns curving up from the brow, big eyes and a wide grin. A pot belly, paler than the rest. TWO thin
    arms ending in clawed hands; when it spits it throws one forward. Short bent legs with clawed feet. A thin TAIL that ends in a
    spade-shaped tip like a hot coal. No wings. Red skin. Two arms, two legs, two horns, two ears, one tail."""
    b = p.bob * .5; st = max(0.0, p.lunge); hx = p.lunge * 1.6 - (.9 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    body = m.ell((-.2, 6.0 + b, 0), (3.2, 3.6, 3.1), 'body', euler(0, -14, 0), paint=[belly(below=.1, front=6.4)] + marks(p, every=2.2))
    m.ell((1.0, 5.2 + b, 0), (2.6, 2.6, 2.6), 'belly', part=body)                                                 # the pot belly
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.2, 1.1); f = V(.6 + sx, sy, z * 1.7)
        leg = m.chain([(-.4, 4.0 + b, z * 1.5), (1.2 + sx * .5, 2.3 + sy * .5, z * 1.9), f + V(-.4, .7, 0)], [1.3, 1.0, .8], 'body'); m.ell(f + V(.6, .45, 0), (1.5, .5, 1.0), 'body', part=leg)
        for i in (-1, 1): m.limb(f + V(1.5, .4, i * .45), f + V(2.3, .15, i * .6), .26, .06, 'acc', leg)             # toe claws
        fwd = st if z > 0 else 0.0; S = V(.6, 8.2 + b, z * 2.9)
        hand = S + V(1.6 + fwd * 3.6, -3.6 + fwd * 3.8 + sw * z * .5, z * 1.0); el = lerp(S, hand, .5) + V(-.9 + fwd * .6, -.3, z * .9)
        arm = m.chain([S, el, hand], [.85, .65, .6], 'body'); m.ball(hand, .9, 'body', part=arm)
        for i in (-1, 0, 1): m.limb(hand, hand + V(1.1, -.3 + fwd * .4, i * .5), .26, .06, 'acc', arm)               # finger claws
    tp = [V(-2.6, 4.4 + b, 0), V(-5.6, 3.2, sw * .8), V(-7.8, 4.6, sw * 1.4), V(-8.6, 7.4, sw * 1.6)]
    tail = m.chain(tp, [.8, .55, .42, .34], 'body'); m.ell(tp[-1] + V(0, 1.2, 0), (.9, 1.6, 1.3), 'pat', part=tail); m.ball(tp[-1] + V(0, 1.6, 0), .6, 'acc', part=tail)      # the coal at the tail's tip
    H = V(1.6 + hx, 11.6 + b, 0); HR = (3.5, 3.2, 3.4); head = m.ell(H, HR, 'body')
    for z in (-1, 1):
        m.limb(H + V(-.6, .4, z * 3.0), H + V(-2.2, 1.6, z * 7.0), 1.3, .15, 'body', head)                           # long ear, out to the side
        m.chain([H + V(.9, 2.6, z * 1.5), H + V(.7, 4.2, z * 2.0), H + V(1.5, 5.6, z * 2.0)], [.7, .5, .1], 'acc')     # horn, curving up from the brow
        m.eye(*m.on(H, HR, (.78, .12, z * .6)), .85, 'big')
    a_, na = m.on(H, HR, (.86, -.42, .55)); c_, _ = m.on(H, HR, (1, -.56, 0)); d_, nd = m.on(H, HR, (.86, -.42, -.55)); m.line(a_, c_, na, w=1); m.line(c_, d_, nd, w=1)      # the grin
    crest(m, p, [(-2.2, 9.4 + b, 0), (-2.8, 7.0 + b, 0)], .7)


@creature('magma_slime')
def magma_slime(m, p):
    """MAGMA SLIME - a blob of slow lava.
    Reference: one soft dome that spreads where it meets the ground: no limbs. It is molten and bright, but its top has cooled into
    a few dark plates of crust with bright cracks between them. Two dark eyes on its FRONT, set wide, and a mouth between and below
    them. A little flame, rooted in the top. It keeps its volume: when it flattens it spreads."""
    sq = (math.sin(p.t * TAU) * .16 if p.t is not None else .04 * p.breath) + (.2 * abs(p.lunge) if p.lunge < 0 else -.26 * p.lunge)
    rx, ry = 6.9 * (1 + sq), 5.2 * (1 - sq * 1.2); hop = max(0.0, -math.sin(p.t * TAU)) * 2.0 if p.t is not None else 0.0
    crust = where(lambda Q, N: (N[:, 1] > .42) & (N[:, 0] < .55) & (np.mod(Q[:, 0] * .9 + 50, 3.3) > .55) & (np.mod(Q[:, 2] * .9 + Q[:, 0] * .3 + 50, 3.6) > .55), 'pat')
    C = V(0, ry * .62 + hop, 0); R = (rx, ry, rx * .92); m.floor = 0.0 if hop < .1 else None
    body = m.ell(C, R, 'body', paint=[where(lambda Q, N: N[:, 1] < -.05, 'feat'), crust] + marks(p, every=3.2, x0=-3, x1=3))
    for z in (-1, 1): m.eye(*m.on(C, R, (1, .12, z * .8)), 1.15, 'big')
    a_, _ = m.on(C, R, (1, -.25, .2)); b_, n_ = m.on(C, R, (1, -.25, -.2)); m.line(a_, b_, n_, w=2)
    top = C + V(-.6, ry * .92, 0); fl = m.limb(top, top + V(-.5, 3.4 + (math.sin(p.t * TAU * 2) * .6 if p.t is not None else 0), 0), 1.2, .12, 'feat', body); m.limb(top + V(.1, .2, 0), top + V(-.2, 2.0, 0), .7, .1, 'acc', fl)      # a little flame
    if p.horn > 1.25: m.limb(C + V(1.0, ry * .9, 0), C + V(2.0, ry * .9 + 2.6, 0), .7, .12, 'acc')
    crest(m, p, [(-3, ry * 1.5 + hop, 0), (3, ry * 1.5 + hop, 0)], .9)


@creature('ash_hound')
def ash_hound(m, p):
    """ASH HOUND - a lean hunting dog made of cinders.
    Reference: built like a greyhound. A deep chest, a waist tucked up high behind it, and four long thin legs; the hind leg shows
    its hock, bent back. A long neck, and a long narrow head with a long muzzle and a dark nose. Two pointed ears, pricked. A long
    thin tail carried low with its tip curling up. Its coat is dark as ash, with bright cracks glowing along the flank and the spine;
    its eyes burn. Four legs, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); hy = -ch * 2.4 + (.8 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    glowp = where(lambda Q, N: (np.abs(N[:, 2]) > .45) & (np.mod(Q[:, 0] * 1.1 + Q[:, 1] * 1.5 + 50, 3.4) < .38), 'pat')
    P = [belly(below=-.45), glowp] + marks(p, every=2.8)
    body = m.ell((0, 12.6 + b, 0), (7.4, 3.3, 2.9), 'body', euler(0, 6, 0), paint=P)
    m.ell((4.6, 11.9 + b, 0), (4.0, 4.5, 3.3), 'body', part=body, paint=P)                                         # the deep chest
    m.ell((-5.2, 13.2 + b, 0), (3.6, 3.3, 2.9), 'body', part=body, paint=P)                                        # haunch, over a tucked waist
    for x in (-4.5, -2.0, .5, 3.0): m.limb((x, 15.6 + b + (x + 4.5) * .08, 0), (x - .5, 16.8 + b + (x + 4.5) * .08, 0), .6, .1, 'pat', body)      # the spine, glowing through
    for z in (-1, 1):
        hindleg(m, p, (-5.6, 12.0 + b, z * 2.0), (-6.6, 0, z * 2.1), .9, 'body', .5 if z > 0 else 0, stride=2.8, lift=1.8, foot_r=.95, thigh=2.2, toes=3)
        foreleg(m, p, (4.8, 10.0 + b, z * 2.0), (5.4, 0, z * 2.1), .88, 'body', 0 if z > 0 else .5, stride=2.8, lift=1.8, foot_r=.95, toes=3)
    tp = [V(-8.4, 13.6 + b, 0), V(-11.6, 10.6, sw * .8), V(-14.0, 9.6, sw * 1.4), V(-15.6, 11.4, sw * 1.6)]; m.chain(tp, [.85, .6, .45, .2], 'body')
    H = V(10.2 + hx, 18.2 + b + hy, 0); HR = (2.6, 2.3, 2.1)
    m.limb((6.2, 14.2 + b, 0), H + V(-1.2, -1.2, 0), 2.5, 1.8, 'body', part=body, paint=[glowp])                   # neck
    head = m.ell(H, HR, 'body')
    nose = H + V(5.4, -1.5, 0); m.limb(H + V(1.2, -.5, 0), nose, 1.6, .95, 'body', part=head); m.ball(nose + V(.5, .15, 0), .6, 'hoof', part=head)      # the long muzzle
    for z in (-1, 1):
        m.limb(H + V(-1.0, 1.4, z * 1.4), H + V(-1.6, 4.6, z * 1.9), 1.0, .2, 'body', head)                          # pricked ear
        q, n = m.on(H, HR, (.6, .28, z * .8)); m.dot(q, n, m.pal['acc'], .6)                                         # a burning eye
    m.line(nose + V(.1, -.75, .55), nose + V(-3.0, -.9, 1.0), (.2, -.5, 1)); m.line(nose + V(.1, -.75, -.55), nose + V(-3.0, -.9, -1.0), (.2, -.5, -1))
    crest(m, p, [(-5, 16.6 + b, 0), (-2, 16.4 + b, 0), (1, 16.2 + b, 0), (4, 16.6 + b, 0)], 1.0)


@creature('ember_salamander')
def ember_salamander(m, p):
    """EMBER SALAMANDER - a fire salamander.
    Reference: long, low and smooth, with wet-looking skin. A broad flat head, wider than the neck, with a rounded snout, a wide
    mouth, and two eyes that bulge on TOP of the head toward the sides. FOUR short legs sticking out sideways, elbows and knees
    bent, each with spread toes. A TAIL, round and thick at the root, tapering to a point, carried in an S-bend behind it. Bright orange with large
    dark blotches down the back; pale yellow underneath. Four legs, one tail, two eyes."""
    b = p.bob * .3; hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.2), spots('pat', every=3.0, size=.5, top=.2, seed=3)] + marks(p, every=3.0, x0=-5, x1=3)
    body = m.ell((0, 3.6 + b, sw * .5), (6.4, 2.9, 3.4), 'body', paint=P)
    tp = [V(-5.4, 3.3 + b, 0), V(-8.2, 2.7, 2.2 - sw * 1.0), V(-10.2, 2.1, .2 + sw * 1.0), V(-11.4, 1.6, -2.6 + sw * 1.6), V(-10.4, 1.3, -4.8 + sw * 1.8)]
    m.chain(tp, [2.4, 1.9, 1.4, .9, .3], 'body', part=body, paint=P)
    for z in (-1, 1):
        for (x, ph, fw) in ((4.0, 0 if z > 0 else .5, 1.0), (-4.0, .5 if z > 0 else 0, .4)):
            sx, sy = p.step(ph, 1.5, .8); f = V(x + fw * 1.3 + sx, sy, z * 5.8)
            lg = m.chain([(x, 3.0 + b, z * 2.8), (x + fw * .5, 2.6, z * 5.0), f + V(0, .6, 0)], [1.3, 1.05, .85], 'body')
            for i in range(4): m.limb(f + V(0, .45, 0), f + V(1.5 * math.cos((i - 1.5) * .5), .2, z * .3 + 1.5 * math.sin((i - 1.5) * .5)), .36, .16, 'body', lg)      # spread toes
    H = V(7.6 + hx, 4.1 + b, 0); HR = (3.2, 2.1, 3.4)
    m.limb((5.2, 3.7 + b, 0), H + V(-1.6, -.1, 0), 2.4, 2.3, 'body', part=body, paint=[belly(below=-.2)])
    head = m.ell(H, HR, 'body', paint=[belly(below=-.3), spots('pat', every=3.0, size=.45, top=.3, seed=5)])
    for z in (-1, 1): e = H + V(.6, 1.5, z * 2.2); m.ball(e, 1.0, 'body', part=head); m.eye(*m.on(e, 1.0, (.5, .3, z * .8)), .6, 'big')
    a_, na = m.on(H, HR, (.8, -.15, .8)); c_, _ = m.on(H, HR, (1, -.2, 0)); d_, nd = m.on(H, HR, (.8, -.15, -.8)); m.line(a_, c_, na); m.line(c_, d_, nd)
    crest(m, p, [(-3, 6.1 + b, 0), (0, 6.4 + b, 0), (3, 6.1 + b, 0)], .8)


@creature('lava_golem')
def lava_golem(m, p):
    """LAVA GOLEM - a walking heap of cooling lava.
    Reference: a giant built of rounded BOULDERS of dark basalt, held together by the molten rock inside it, which glows orange
    in every gap between them. Two short thick legs, each two boulders and a slab foot. A torso that is a great heap of boulders
    round a glowing core, widest at the shoulders. TWO huge arms, longer than the legs, each three boulders ending in a boulder
    fist bigger than its head. A small boulder head sunk between the shoulders, with two glowing eyes and a glowing crack of a
    mouth. Smoke-black horns of slag on the shoulders. Two arms, two legs, two eyes."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge
    glow = m.pal.get('glow') or m.pal['acc']
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.2)
        m.ball((sx * .5, 7.2 + sy * .5, z * 3.6), 2.9, 'body'); m.ball((.3 + sx * .8, 3.6 + sy * .8, z * 3.7), 2.6, 'pat'); m.ell((1.0 + sx, 1.2 + sy, z * 3.8), (3.6, 1.3, 2.9), 'body')
        m.ball((.2 + sx * .6, 5.4 + sy * .6, z * 3.6), 1.7, 'belly')                                                # the glow in the knee
    m.ell((.2, 15.6 + b, 0), (4.6, 5.6, 6.0), 'belly')                                                            # the molten core
    for (x, y, z, r, mt) in ((.6, 11.2, 0, 4.4, 'pat'), (2.6, 15.0, 3.6, 3.6, 'body'), (2.6, 15.0, -3.6, 3.6, 'body'), (-2.6, 15.4, 3.2, 3.8, 'pat'), (-2.6, 15.4, -3.2, 3.8, 'body'), (1.6, 19.6, 4.6, 3.9, 'pat'), (1.6, 19.6, -4.6, 3.9, 'body'),
                             (-2.2, 20.0, 0, 4.4, 'body'), (3.4, 19.0, 0, 3.0, 'body'), (.4, 22.6, 6.8, 3.4, 'body'), (.4, 22.6, -6.8, 3.4, 'pat')):
        m.ball((x, y + b, z), r, mt)                                                                              # the boulders heaped round it
    for z in (-1, 1):
        m.limb((-.6, 24.6 + b, z * 7.0), (-1.8, 28.8 + b, z * 8.4), 1.5, .2, 'pat')                                  # a horn of slag on the shoulder
        ang = math.radians((sw * 16 * z) + (z > 0) * (slam * 95 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); S = V(.6, 22.2 + b, z * 10.2)
        d = lambda L: S + V(math.sin(ang) * L, -math.cos(ang) * L, 0)
        m.ball(d(3.6), 2.7, 'body'); m.ball(d(6.4), 1.6, 'belly'); m.ball(d(9.0), 2.9, 'pat'); m.ball(d(11.8), 1.7, 'belly'); m.ball(d(15.0), 3.9, 'body')      # arm: boulder, glow, boulder, glow, fist
    H = V(1.8, 25.2 + b, 0); m.ball(H, 2.9, 'body')
    for z in (-1, 1): q, n = m.on(H, 2.9, (.86, .15, z * .45)); m.dot(q, n, glow, .62)
    a_, na = m.on(H, 2.9, (.85, -.4, .4)); c_, nc = m.on(H, 2.9, (.85, -.4, -.4)); m.line(a_, c_, na, m.pal['belly'], 2)
    crest(m, p, [(-3.6, 24.4 + b, 0), (-4.4, 21.0 + b, 2)], 1.2)


@creature('soot_bat')
def soot_bat(m, p):
    """SOOT BAT - a one-eyed bat, on the wing.
    Reference: a round furry body that is mostly ONE great eye, set in the middle of its front, with a red iris. Two pointed ears
    on top. TWO wings: each is an arm (shoulder, elbow, wrist) with long finger bones and a membrane of skin stretched between them
    and back to the body, scalloped along its trailing edge; the wings are rooted at the shoulders, either side of the eye, and held
    raised. Two small feet tucked under the body. A pale ruff of fur under the eye. One eye, two wings, two ears, two feet."""
    fl = math.sin(p.t * TAU) if p.t is not None else (.25 if p.breath else 0.0); up = math.radians(40 + fl * 34 - p.lunge * 20)
    y0 = 8.4 + fl * -.6; hx = p.lunge * 1.8 - (.8 if p.hurt else 0); C = V(hx, y0, 0); r = 3.5
    body = m.ball(C, r, 'body', paint=[where(lambda Q, N: (N[:, 0] > .3) & (N[:, 1] < -.45), 'belly')] + marks(p, every=2.0))
    q, n = m.on(C, r, (1, .06, 0)); m.dot(q, n, '#f6f0e0', 2.3); m.dot(q, n, m.pal['acc'], 1.45); m.dot(q, n, '#1b1218', .7)      # the one eye: white, red iris, dark pupil
    for z in (-1, 1):
        m.limb(C + V(-.4, 2.6, z * 1.7), C + V(-.9, 6.2, z * 2.6), 1.1, .15, 'body', body)                           # ear
        m.limb(C + V(-.8, -3.0, z * .9), C + V(-1.0, -4.3, z * 1.0), .36, .25, 'pat')                                # foot
        o = V(0, math.sin(up), z * math.cos(up)); c = V(math.cos(.5), math.sin(.5), 0); nn = unit(np.cross(c, o)); S = C + V(-.4, .8, z * 3.0)
        W = lambda f, out: S + c * f + o * out; R = np.stack([c, nn, o], 1)
        arm = m.chain([W(0, 0), W(1.3, 3.6), W(.7, 6.6)], [.6, .45, .38], 'body')                                    # the arm: rooted at the shoulder
        for (f, out) in ((-.2, 12.2), (-3.5, 10.0), (-5.0, 6.6), (-4.4, .6)): m.limb(W(.7, 6.6) if out > 1 else W(0, 0), W(f, out), .32, .16, 'body', arm)      # the fingers, and the edge back to the body
        for (f, out, rc, ro) in ((-2.0, 2.8, 3.0, 3.0), (-2.0, 5.8, 3.2, 2.7), (-1.6, 8.7, 2.4, 2.7), (-.7, 10.8, 1.2, 1.7)): m.ell(W(f, out), (rc, .2, ro), 'feat', R)      # the membrane between them
    crest(m, p, [C + V(-2.0, 3.2, 0)], .7)


@creature('furnace_beetle')
def furnace_beetle(m, p):
    """FURNACE BEETLE - a rhinoceros beetle with a fire in it.
    Reference: an insect: head, thorax, abdomen. Heavy and domed. The abdomen is covered by TWO hard wing-cases that meet along
    the middle of the back and are kept shut; the fire inside shows as a glowing line down that seam and round the rim underneath.
    The head carries ONE long horn that points forward and curves UP, forked at the tip. A shorter horn on the thorax points
    forward over it. SIX legs, three each side, ALL joined to the thorax, each rising to a knee and coming down to the ground.
    Two short antennae. Black and dull red. Six legs, two wing-cases, one great horn."""
    b = p.bob * .4 + .8; hx = p.lunge * 1.6; tip = max(0.0, p.lunge) * 12
    ab = m.ell((-3.6, 5.6 + b, 0), (5.8, 4.4, 4.8), 'body', euler(0, -5, 0), paint=[where(lambda Q, N: (np.abs(Q[:, 2]) < .34) & (N[:, 1] > .1), 'pat'), where(lambda Q, N: N[:, 1] < -.55, 'pat')] + marks(p, every=2.8))
    th = m.ell((2.6 + hx * .3, 5.4 + b, 0), (3.2, 3.5, 3.9), 'feat')
    m.limb((3.6 + hx * .3, 8.2 + b, 0), (6.8 + hx, 9.4 + b, 0), 1.1, .3, 'feat', th)                                 # the thorax horn, forward over the head
    C = V(6.0 + hx, 4.2 + b, 0); head = m.ell(C, (2.0, 1.9, 2.3), 'body')
    R = euler(0, tip, 0); horn = m.chain([C + V(1.2, .6, 0), C + R @ V(4.6, 1.4, 0), C + R @ V(7.4, 4.0, 0), C + R @ V(8.2, 6.6, 0)], [1.0, .8, .62, .5], 'body')      # the great horn: forward, then up
    for z in (-1, 1):
        m.limb(C + R @ V(8.2, 6.6, 0), C + R @ V(8.6, 8.2, z * 1.3), .5, .14, 'body', horn)                          # its fork
        m.eye(*m.on(C, (2.0, 1.9, 2.3), (.5, .3, z)), .6, 'round')
        m.chain([C + V(1.2, .4, z * 1.5), C + V(2.4, 1.2, z * 2.6), C + V(3.2, .8, z * 3.0)], [.22, .18, .26], 'feat')   # antenna, clubbed
        for i, (ax, dx) in enumerate(((4.0, 2.6), (2.6, .2), (1.2, -3.0))):                                         # three legs a side, all from the thorax
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.1, .9)
            a_ = V(ax + hx * .3, 3.4 + b, z * 2.6); f = V(ax + dx + sx, sy, z * (6.0 + (i == 1) * .8)); k = lerp(a_, f, .5) + V(0, 3.6, z * .9)
            m.chain([a_, k, f], [.6, .48, .3], 'body')
    crest(m, p, [(-5.5, 10.0 + b, 0), (-2.6, 10.4 + b, 0)], .7)


@creature('ember_drake')
def ember_drake(m, p):
    """EMBER DRAKE - a young dragon.
    Reference: FOUR legs and TWO wings, six limbs in all. A lizard's body with a deep chest, carried on four strong clawed legs.
    A long neck rising forward, and a wedge-shaped head with a long snout, TWO horns sweeping BACK from the top of the skull, and
    a row of teeth. A long tail, as long as the body and neck together, ending in a spade. A ridge of spines from the neck to the
    tail. The wings are rooted at the SHOULDERS, on the back above the forelegs: each is an arm that rises up and back to a wrist,
    with three long finger bones trailing BACK and down from the wrist and a membrane between them and back to the body. They are
    held half-open and raised. Red scales, a pale plated belly. Four legs, two wings, two horns, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); hy = -ch * 2.6 + (.8 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    plates = where(lambda Q, N: (N[:, 1] < -.3) & (np.mod(Q[:, 0] + 40, 1.8) < .3), 'dark'); P = [belly(below=-.25), plates] + marks(p, every=3.2)
    body = m.ell((0, 11.6 + b, 0), (8.0, 4.4, 4.0), 'body', euler(0, 5, 0), paint=P)
    m.ell((5.0, 11.8 + b, 0), (4.4, 5.0, 4.1), 'body', part=body, paint=P)                                         # deep chest
    m.ell((-5.6, 11.4 + b, 0), (4.2, 4.2, 3.8), 'body', part=body, paint=P)
    tp = [V(-8.6, 11.4 + b, 0), V(-14.0, 9.4, sw * 1.2), V(-19.4, 7.2, sw * 2.2), V(-24.0, 6.6, sw * 2.8)]
    tail = m.chain(tp, [3.0, 2.0, 1.2, .5], 'body', part=body, paint=P); wing(m, tp[-1], tp[-1] + V(-4.2, .4, sw * .4), 3.6, 'feat', face=(0, 0, 1), thick=.5, part=tail)      # the spade at the tail's end
    for z in (-1, 1):
        hindleg(m, p, (-5.8, 9.6 + b, z * 3.0), (-6.2, 0, z * 3.6), 1.45, 'body', .5 if z > 0 else 0, stride=2.4, lift=1.6, foot_r=1.5, thigh=2.0, toes=3)
        foreleg(m, p, (5.2, 8.8 + b, z * 3.0), (5.8, 0, z * 3.6), 1.4, 'body', 0 if z > 0 else .5, stride=2.4, lift=1.6, foot_r=1.5, toes=3)
        flap = sw * 2.0 + ch * 4.0
        S = V(3.4, 15.2 + b, z * 2.4); E = S + V(-2.6, 6.4 + flap * .4, z * 3.4); Wr = E + V(-1.6, 5.0 + flap * .5, z * 3.0)      # shoulder, elbow, wrist: up and back
        arm = m.chain([S, E, Wr], [1.2, .9, .7], 'body')
        tips = [Wr + V(-9.6, -1.0 + flap * .3, z * 2.4), Wr + V(-8.6, -6.4 + flap * .2, z * 1.4), Wr + V(-5.4, -10.4, z * .2)]
        for tpt in tips: m.limb(Wr, tpt, .5, .14, 'body', arm)                                                    # three fingers, trailing back from the wrist
        wing(m, Wr, lerp(tips[0], tips[1], .5), 6.2, 'feat', face=(0, .2, z), thick=.28, part=arm); wing(m, Wr, lerp(tips[1], tips[2], .5), 5.6, 'feat', face=(0, .2, z), thick=.28, part=arm)      # the membrane between them
        wing(m, E, lerp(tips[2], V(-2.0, 14.0 + b, z * 2.6), .5), 6.0, 'feat', face=(0, .2, z), thick=.28, part=arm)   # and back to the body
    H = V(12.6 + hx, 21.4 + b + hy, 0); nb = V(6.6, 13.6 + b, 0); HR = (2.8, 2.3, 2.3)
    m.chain([nb, lerp(nb, H, .5) + V(-.8, .6, 0), H + V(-1.6, -1.0, 0)], [3.2, 2.5, 2.0], 'body', part=body, paint=[belly(below=-.2), plates])      # neck
    head = m.ell(H, HR, 'body', paint=[belly(below=-.5)])
    op = euler(0, -ch * 22, 0); snout = H + V(5.4, -1.0, 0)
    m.limb(H + V(1.2, -.2, 0), snout, 1.9, 1.1, 'body', part=head); m.limb(H + V(1.0, -1.4, 0), H + op @ V(4.8, -2.2, 0), 1.2, .7, 'belly', part=head)      # upper jaw, lower jaw
    for z in (-1, 1):
        m.chain([H + V(-.8, 1.6, z * 1.3), H + V(-3.4, 2.8, z * 1.9), H + V(-5.8, 3.2, z * 2.2)], [.8, .6, .12], 'acc')   # horn, sweeping back
        m.eye(*m.on(H, HR, (.5, .35, z * .85)), .55, 'slit')
        for i in range(3): q = H + V(2.6 + i * 1.2, -1.55, z * (1.0 - i * .12)); m.limb(q, q + V(0, -.7, 0), .26, .05, 'acc', head)      # teeth
    for i, x in enumerate((-6.5, -4.0, -1.5, 1.0, 3.5)): m.limb((x, 15.6 + b, 0), (x - .6, 17.4 + b - abs(i - 2) * .2, 0), .75, .12, 'feat', body)      # spines down the back
    crest(m, p, [(-5, 17.0 + b, 0), (-2, 17.2 + b, 0), (1, 17.2 + b, 0)], 1.0)
