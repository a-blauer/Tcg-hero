"""The Bone Barrens: the badlands island's creatures."""
import math
from sculpt import *
from . import creature


def _bone(m, a, b_, r, mat='acc', part=None, knob=1.5):
    """A long bone: a shaft with a knuckle at each end."""
    a = V(*a); b_ = V(*b_); pt = m.limb(a, b_, r, r * .9, mat, part); m.ball(a, r * knob, mat, part=pt); m.ball(b_, r * knob, mat, part=pt); return pt


@creature('bone_beetle')
def bone_beetle(m, p):
    """BONE BEETLE - a carrion beetle with a head-shield like a bit of skull.
    Reference: an insect, so three parts: head, thorax, abdomen. A long oval abdomen under two hard wing-cases that meet in a
    straight seam down the middle of the back, dark brown with a pale band across them. A broad thorax plate, pale as bone and
    domed, that overhangs the small head like a helmet. Two strong curved jaws, pale, meeting in front. Two short clubbed
    antennae. SIX legs, three each side, all joined to the thorax: each goes up to a knee and down to the ground. Six legs,
    two antennae, two jaws."""
    b = p.bob * .4 + .5; hx = p.lunge * 1.6; bite = max(0.0, p.lunge)
    ab = m.ell((-3.4, 4.6 + b, 0), (5.6, 3.4, 4.2), 'body', euler(0, -4, 0), paint=[where(lambda Q, N: (np.abs(Q[:, 2]) < .3) & (N[:, 1] > .1), 'dark'), where(lambda Q, N: (np.abs(Q[:, 0] + 3.6) < 1.1) & (N[:, 1] > -.2), 'pat')] + marks(p, every=2.6))
    th = m.ell((2.8 + hx * .3, 4.9 + b, 0), (3.2, 3.2, 4.2), 'acc', paint=[where(lambda Q, N: N[:, 1] < -.3, 'belly')])      # the bone shield
    C = V(5.6 + hx, 3.6 + b, 0); head = m.ell(C, (1.9, 1.6, 2.1), 'body')
    for z in (-1, 1):
        m.chain([C + V(1.2, -.4, z * 1.3), C + V(3.2, -.5, z * (1.9 - bite * .8)), C + V(4.4, -.6, z * (.5 - bite * .3))], [.6, .5, .16], 'acc', part=head)      # jaw
        m.eye(*m.on(C, (1.9, 1.6, 2.1), (.5, .4, z)), .5, 'round')
        m.chain([C + V(.8, .9, z * 1.3), C + V(2.0, 2.2, z * 2.6), C + V(3.0, 2.0, z * 3.2)], [.2, .16, .32], 'pat')    # antenna, clubbed
        for i, (ax, dx) in enumerate(((4.0, 2.4), (2.8, .2), (1.6, -3.2))):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.1, .9)
            a_ = V(ax + hx * .3, 3.0 + b, z * 2.8); f = V(ax + dx + sx, sy, z * (6.2 + (i == 1) * .8)); k = lerp(a_, f, .5) + V(0, 3.4, z * .9)
            m.chain([a_, k, f], [.6, .46, .26], 'body')
    crest(m, p, [(-5.4, 8.0 + b, 0), (-2.4, 8.4 + b, 0)], .7)


@creature('carrion_bird')
def carrion_bird(m, p):
    """CARRION BIRD - a vulture, waiting.
    Reference: it stands hunched. A big dark body held upright, shoulders high. TWO huge wings folded and hanging like a cloak
    from the shoulders, their tips crossing behind the short tail. A long BARE neck, pink, in an S: it drops forward from the
    shoulders then lifts the head. Round the base of the neck, a RUFF of pale fluffy feathers. A small bald pink head with a
    heavy HOOKED beak, pale horn-coloured, dark at the tip. Small eyes under a brow. TWO thick scaly legs with big feet, three
    toes forward and one back. Two legs, two wings."""
    b = p.bob * .5; hx = p.lunge * 3.0 - (1.2 if p.hurt else 0); hy = -max(0.0, p.lunge) * 2.4; op = max(0.0, -p.lunge) * 2.0
    body = m.ell((-.6, 8.6 + b, 0), (4.6, 5.6, 4.2), 'body', euler(0, 24, 0), paint=[where(lambda Q, N: (N[:, 0] > .5) & (N[:, 1] < .2), 'belly')] + marks(p, every=2.8))
    m.ell((-4.6, 4.6 + b, 0), (1.8, 2.6, 2.4), 'feat', euler(0, -30, 0))                                           # the short tail
    for z in (-1, 1):
        wing(m, (.2, 13.6 + b, z * (3.4 + op)), (-5.6, 2.6 + b, z * (3.2 + op * 2.5)), 6.0, 'feat', face=(0, 0, z), thick=1.0, belly_at=.5)      # wing: from the shoulder, hanging to the tail
        sx, sy = p.step(0 if z > 0 else .5, 1.2, 1.0); f = V(.6 + sx, sy, z * 1.9); leg = m.limb((.2, 4.4 + b, z * 1.9), f + V(-.1, .7, 0), 1.0, .62, 'acc', paint=[where(lambda Q, N: Q[:, 1] > 3.0, 'body')])
        for tx, tz in ((2.2, 0), (1.8, 1.1), (1.8, -1.1), (-1.3, 0)): m.limb(f + V(0, .5, 0), f + V(tx, .15, tz), .46, .1, 'acc', leg)
    N0 = V(1.6, 12.6 + b, 0); H = V(6.2 + hx, 13.4 + b + hy, 0); HR = (2.0, 1.8, 1.7)
    for k in range(7): a = k * TAU / 7; m.ball(N0 + V(.4 + math.cos(a) * .6, .2 + math.sin(a) * 1.5, math.sin(a + 1.2) * 2.0), 1.45, 'belly', part=body)      # the ruff
    m.chain([N0, N0 + V(2.6 + hx * .4, -1.4 + hy * .3, 0), H + V(-1.6, -1.6, 0), H + V(-.6, -.4, 0)], [1.3, 1.05, 1.0, 1.2], 'pat', part=body)      # the bare neck, in an S
    head = m.ell(H, HR, 'pat'); bk = m.limb(H + V(1.2, -.2, 0), H + V(3.6, -.7, 0), 1.05, .8, 'acc', head); m.limb(H + V(3.4, -.5, 0), H + V(3.7, -2.0, 0), .7, .14, 'dark', bk)      # the hooked beak
    for z in (-1, 1): m.eye(*m.on(H, HR, (.45, .25, z)), .42, 'dot'); m.limb(H + V(1.3, .9, z * .9), H + V(-.2, 1.2, z * 1.5), .3, .2, 'pat', head)
    crest(m, p, [(-3.6, 13.6 + b, 0), (-4.4, 10.6 + b, 0)], .9)


@creature('laughing_hyena')
def laughing_hyena(m, p):
    """CACKLE HOUND - a spotted hyena.
    Reference: built downhill: the shoulders are the highest point and the back slopes DOWN to low, tucked hindquarters. The
    forelegs are long, the hind legs shorter. A thick neck and a big heavy head with a broad dark muzzle, powerful jaws shown in a
    grin, and TWO round ears. A crest of coarse hair stands along the neck and shoulders. A short tail with a dark bushy tip.
    Sandy coat covered in dark SPOTS; dark lower legs. Four legs, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); hy = -ch * 1.2 + (.6 if p.hurt else 0)
    P = [belly(below=-.4), spots('pat', every=2.4, size=.5, top=-.2, seed=4)] + marks(p, every=3.0)
    body = m.ell((-.4, 10.6 + b, 0), (7.0, 3.8, 3.6), 'body', euler(0, 12, 0), paint=P)
    m.ell((4.0, 12.0 + b, 0), (3.8, 4.6, 3.9), 'body', part=body, paint=P); m.ell((-5.0, 9.2 + b, 0), (3.2, 3.5, 3.3), 'body', part=body, paint=P)
    for i, x in enumerate((7.0, 5.2, 3.4, 1.6, -.2)): m.limb((x, 15.6 + b - i * .5, 0), (x - .8, 17.4 + b - i * .62, 0), .8, .14, 'feat', body)      # the crest of coarse hair
    tl = m.chain([V(-7.6, 9.6 + b, 0), V(-9.2, 7.6 + b, 0), V(-9.6, 5.8 + b, 0)], [.7, .6, .5], 'body'); m.ell((-9.7, 4.8 + b, 0), (.9, 1.5, .9), 'feat', part=tl)
    for z in (-1, 1):
        hindleg(m, p, (-5.2, 7.8 + b, z * 2.3), (-5.8, 0, z * 2.4), .95, 'body', .5 if z > 0 else 0, stride=2.2, lift=1.4, foot_r=.95, thigh=2.0, toes=3, paint=[below_y(3.4, 'feat')])
        foreleg(m, p, (4.4, 9.4 + b, z * 2.5), (4.9, 0, z * 2.6), 1.05, 'body', 0 if z > 0 else .5, stride=2.2, lift=1.4, foot_r=1.0, toes=3, paint=[below_y(3.8, 'feat')])
    H = V(9.6 + hx, 15.2 + b + hy, 0); HR = (3.1, 2.8, 2.8)
    m.limb((6.0, 13.2 + b, 0), H + V(-1.4, -.6, 0), 3.4, 2.8, 'body', part=body, paint=[spots('pat', every=2.4, size=.5, top=-.2, seed=7)])
    head = m.ell(H, HR, 'body'); nose = H + V(4.2, -1.7, 0); m.limb(H + V(1.4, -.6, 0), nose, 2.1, 1.5, 'feat', part=head); m.ball(nose + V(.8, .4, 0), .55, 'dark', part=head)
    jaw = m.limb(H + V(1.0, -1.9, 0), nose + V(-.2, -1.3 - ch * 1.2, 0), 1.3, .9, 'feat', head)                      # the lower jaw: the grin
    for z in (-1, 1):
        m.line(nose + V(.4, -.75, z * 1.0), H + V(.6, -1.5, z * 1.9), (.2, -.3, z), '#f4ecd8', 2)                      # teeth
        m.ell(H + V(-1.2, 2.5, z * 2.3), (1.0, 1.4, .6), 'body', euler(z * 20, 0, 0), part=head); m.ell(H + V(-1.0, 2.4, z * 2.5), (.6, .9, .35), 'feat', euler(z * 20, 0, 0), part=head)      # round ear
        m.eye(*m.on(H, HR, (.6, .3, z * .78)), .5, 'slit')
    crest(m, p, [(-4, 13.2 + b, 0), (-1, 14.4 + b, 0)], .9)


@creature('clay_lizard')
def clay_lizard(m, p):
    """CLAY BASKER - a rock lizard, basking.
    Reference: a stocky lizard propped up on its front legs to catch the sun, head raised. A flattish body, wide at the belly. A
    blunt wedge of a head with a heavy jaw, eyes on the sides, and an orange DEWLAP, a flap of skin under the throat. A row of
    short spines along the neck and back. FOUR legs out to the sides with long spread toes, the front pair straightened to lift
    the chest. A thick TAIL that curls round to one side in an S, tapering to a point. Red clay colour with darker bands; pale
    underneath. Four legs, one tail."""
    b = p.bob * .3; hx = p.lunge * 2.0 - (1.0 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.25), stripes('pat', every=2.4, width=.7, top=.1)] + marks(p, every=2.8, x0=-4, x1=3)
    body = m.ell((0, 3.8 + b, sw * .4), (5.4, 2.5, 3.5), 'body', euler(0, 14, 0), paint=P)
    tp = [V(-4.6, 3.0 + b, 0), V(-7.4, 2.2, 2.0 - sw), V(-9.4, 1.7, .2 + sw), V(-10.4, 1.3, -2.4 + sw * 1.4), V(-9.2, 1.0, -4.4 + sw * 1.6)]
    m.chain(tp, [2.0, 1.6, 1.2, .8, .25], 'body', part=body, paint=P)
    for x in (2.6, 1.0, -.6, -2.2, -3.8): m.limb((x, 5.9 + b + x * .22, 0), (x - .5, 7.3 + b + x * .22, 0), .5, .1, 'feat', body)      # spines
    for z in (-1, 1):
        for (x, ph, fw, hip) in ((3.6, 0 if z > 0 else .5, 1.0, 4.4), (-3.6, .5 if z > 0 else 0, .4, 2.8)):
            sx, sy = p.step(ph, 1.4, .8); f = V(x + fw * 1.4 + sx, sy, z * 5.4)
            lg = m.chain([(x, hip + b, z * 2.6), (x + fw * .4, hip - .2, z * 4.8), f + V(0, .6, 0)], [1.2, .95, .75], 'body')
            for i in range(4): m.limb(f + V(0, .45, 0), f + V(1.5 * math.cos((i - 1.5) * .5), .2, z * .3 + 1.5 * math.sin((i - 1.5) * .5)), .32, .12, 'body', lg)
    H = V(7.0 + hx, 7.0 + b, 0); HR = (2.9, 1.9, 2.4)
    nk = m.limb((4.0, 5.0 + b, 0), H + V(-1.4, -.6, 0), 2.3, 1.9, 'body', part=body, paint=[belly(below=-.2)])
    m.ell(lerp(V(4.6, 4.4 + b, 0), H, .55) + V(.6, -1.9, 0), (1.9, 1.7, .7), 'feat', part=nk)                        # the dewlap
    head = m.ell(H, HR, 'body', paint=[belly(below=-.3)])
    for z in (-1, 1): m.eye(*m.on(H, HR, (.4, .35, z)), .5, 'round')
    a_, na = m.on(H, HR, (.8, -.2, .75)); c_, _ = m.on(H, HR, (1, -.25, 0)); d_, nd = m.on(H, HR, (.8, -.2, -.75)); m.line(a_, c_, na); m.line(c_, d_, nd)
    crest(m, p, [(-3, 6.6 + b, 0), (0, 7.4 + b, 0)], .7)


@creature('rib_stalker')
def rib_stalker(m, p):
    """RIB STALKER - a two-legged hunter that wears the bones of its last meal.
    Reference: built like a small raptor dinosaur. The body is held LEVEL, balanced over TWO strong hind legs (thigh, a shin
    that slopes back, a long foot bone that slopes forward, three clawed toes) with a long stiff TAIL straight out behind as a
    counterweight. A curved neck carries the head up and forward: a long narrow head with many teeth. TWO small arms held
    against the chest, each with three claws. What sets it apart: it wears a SKULL over its own head like a helmet, pale bone
    with two short horns, and a cage of pale RIBS is strapped round its chest, four curved ribs each side. Red-brown hide,
    darker stripes on the back. Two legs, two arms, one tail."""
    b = p.bob * .6; ch = max(0.0, p.lunge); hx = p.lunge * 3.0 - (1.2 if p.hurt else 0); hy = -ch * 2.0 + (.6 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.3), stripes('pat', every=2.6, width=.8, top=.25)] + marks(p, every=3.0)
    body = m.ell((0, 14.0 + b, 0), (6.2, 3.7, 3.3), 'body', euler(0, 6, 0), paint=P); m.ell((3.6, 14.4 + b, 0), (3.6, 3.8, 3.3), 'body', part=body, paint=P)
    m.chain([V(-5.0, 14.0 + b, 0), V(-9.6, 14.2 + b, sw * .8), V(-14.0, 13.6 + b, sw * 1.6), V(-18.0, 12.6 + b, sw * 2.4)], [2.5, 1.8, 1.1, .3], 'body', part=body, paint=P)
    for i, x in enumerate((5.6, 4.0, 2.4, .8)):                                                                   # the ribs it wears: four a side, round the chest
        for z in (-1, 1): m.chain([V(x, 17.8 + b, z * .8), V(x + .2, 16.4 + b, z * 3.5), V(x + .5, 13.4 + b, z * 3.8), V(x + .9, 11.2 + b, z * 2.4)], [.5, .46, .42, .3], 'acc', part=body)
    m.limb((6.2, 18.0 + b, 0), (.2, 17.9 + b, 0), .55, .5, 'acc', body)                                            # the spine they hang from
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 3.0, 2.2); f = V(.4 + sx, sy, z * 2.3); hip = V(-.8, 12.6 + b, z * 2.4); knee = hip + V(2.4 + sx * .3, -4.6, z * .3); ank = lerp(knee, f, .55) + V(-2.6, .6 + sy * .3, 0)
        leg = m.chain([hip, knee, ank, f + V(-.3, .7, 0)], [2.3, 1.4, .9, .8], 'body', paint=[belly(below=-.5)])
        for tx, tz in ((2.6, 0), (2.2, 1.2), (2.2, -1.2)): m.limb(f + V(0, .6, 0), f + V(tx, .2, tz), .55, .12, 'acc', leg)
        S = V(5.6, 12.6 + b, z * 2.6); hand = S + V(2.0 + ch * 2.4, -2.4 + ch * 1.4, z * .2); arm = m.chain([S, S + V(.4, -1.6, z * .5), hand], [.8, .62, .55], 'body')
        for k in (-1, 0, 1): m.limb(hand, hand + V(.9, -.7, k * .45), .3, .08, 'acc', arm)
    H = V(11.4 + hx, 21.0 + b + hy, 0); HR = (2.5, 2.0, 2.0)
    m.chain([V(5.8, 15.6 + b, 0), V(8.4 + hx * .4, 18.6 + b + hy * .4, 0), H + V(-1.4, -.8, 0)], [2.6, 1.8, 1.6], 'body', part=body, paint=[belly(below=-.2)])
    head = m.ell(H, HR, 'body'); nose = H + V(4.4, -1.0, 0); m.limb(H + V(1.2, -.3, 0), nose, 1.6, 1.0, 'body', part=head)
    m.limb(H + V(.8, -1.5, 0), nose + V(-.3, -1.0 - ch * 1.4, 0), 1.0, .6, 'belly', head)                           # lower jaw
    sk = m.ell(H + V(.2, .9, 0), (2.9, 1.7, 2.3), 'acc', cut=(H[1] + .3, None), part=head); m.limb(H + V(1.8, 1.1, 0), nose + V(-.2, .5, 0), 1.6, .9, 'acc', sk)      # the skull it wears, down over the snout
    for z in (-1, 1):
        m.limb(H + V(-1.2, 2.0, z * 1.5), H + V(-3.0, 4.2, z * 2.4), .6, .12, 'acc', sk)                             # its horns
        q, n = m.on(H + V(.2, .9, 0), (2.9, 1.7, 2.3), (.5, .45, z)); m.dot(q, n, '#2a1614', .75); m.dot(q, n, '#ffd75e', .36)      # its own eye, in the socket
        m.line(nose + V(-.2, -.45, z * .7), H + V(1.2, -1.0, z * 1.5), (.2, -.3, z), '#f4ecd8', 2)
    crest(m, p, [(-4, 17.6 + b, 0), (-1.2, 18.4 + b, 0)], .9)


@creature('tar_slime')
def tar_slime(m, p):
    """TAR SLIME - a pool of tar that got up.
    Reference: a low, glossy black dome, much wider than tall, that runs out into a skirt of thick drips where it meets the
    ground. No limbs. Two pale eyes on its FRONT, set wide. Slow fat BUBBLES swell on its top, joined to it. The bones of what
    it caught stick out of it, rooted in the tar: one long bone standing at an angle out of its back, and a curved rib beside
    it. A pale sheen across its top. It keeps its volume: when it flattens it spreads."""
    sq = (math.sin(p.t * TAU) * .14 if p.t is not None else .04 * p.breath) + (.2 * abs(p.lunge) if p.lunge < 0 else -.3 * p.lunge)
    rx, ry = 7.6 * (1 + sq), 4.4 * (1 - sq * 1.2); st = max(0.0, p.lunge)
    C = V(st * 1.2, ry * .5, 0); R = (rx, ry, rx * .9); m.floor = 0.0
    body = m.ell(C, R, 'body', paint=[where(lambda Q, N: (N[:, 1] > .78) & (Q[:, 0] > C[0] - 2.0), 'feat')] + marks(p, every=3.2, x0=-3, x1=3))
    for k in range(9): a = k * TAU / 9 + .3; m.ell((C[0] + math.cos(a) * rx * .92, .7, math.sin(a) * rx * .84), (1.7 + (k % 3) * .5, .8, 1.5 + (k % 2) * .5), 'body', part=body)      # the skirt of drips
    for z in (-1, 1): q, n = m.on(C, R, (1, .2, z * .8)); m.dot(q, n, m.pal.get('eye') or '#f0e8d8', 1.0); m.dot(q + n * .02, n, '#1e1a20', .4)
    for (dx, dz, r_) in ((1.6, 2.0, 1.5), (-.6, -2.4, 1.1), (3.2, -1.0, .9)): m.ball(C + V(dx, ry * (.86 - (dx * dx + dz * dz) * .012), dz), r_ * (1 + sq), 'body', part=body)      # bubbles
    base = C + V(-3.0, ry * .5, .6); bn = _bone(m, base, base + V(-2.8, 5.6, .8), .5, 'acc', part=body); m.chain([C + V(-.8, ry * .6, -1.6), C + V(-1.2, ry + 2.6, -2.2), C + V(.6, ry + 3.6, -2.4), C + V(2.0, ry + 2.6, -2.2)], [.45, .4, .34, .16], 'acc', part=body)      # a long bone, and a rib
    crest(m, p, [(C[0] - 4.6, ry * 1.2, 2.4), (C[0] + 3.4, ry * 1.3, 2.0)], .8)


@creature('mesa_ram')
def mesa_ram(m, p):
    """MESA RAM - an ibex of the red cliffs.
    Reference: a wild goat built for ledges: a compact, deep-chested body on four sturdy legs with dark cloven hooves, sure
    and close together. A short neck held up, a narrow goat's face with a pale muzzle and a BEARD under the chin. TWO very long
    horns, one from each side of the top of the head: each sweeps UP and BACK in one great scimitar curve over the shoulders,
    ridged along its front edge, dark, thick at the root and tapering to a point. Two small ears below the horns. A short
    upturned tail. Red-brown coat, pale belly, rump and leg-fronts. Four legs, two horns, two ears."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); hy = -ch * 3.0 + (.8 if p.hurt else 0)
    P = [belly()] + marks(p, every=3.0)
    body = m.ell((0, 12.0 + b, 0), (6.6, 4.2, 3.8), 'body', paint=P)
    m.ell((4.0, 12.4 + b, 0), (3.8, 4.8, 3.9), 'body', part=body, paint=P); m.ell((-4.6, 12.0 + b, 0), (3.6, 4.2, 3.7), 'body', part=body, paint=P)
    m.ell((-7.6, 12.2 + b, 0), (1.3, 2.6, 2.6), 'belly', part=body); m.limb((-7.8, 14.0 + b, 0), (-9.0, 15.6 + b, 0), .8, .3, 'body', body)
    for z in (-1, 1):
        hindleg(m, p, (-4.8, 9.8 + b, z * 2.3), (-5.4, 0, z * 2.3), 1.05, 'body', .5 if z > 0 else 0, stride=2.0, lift=1.5, foot_mat='hoof', foot_r=.95, thigh=2.0, paint=[below_y(1.5, 'hoof')])
        foreleg(m, p, (4.2, 9.0 + b, z * 2.2), (4.5, 0, z * 2.3), 1.02, 'body', 0 if z > 0 else .5, stride=2.0, lift=1.5, foot_mat='hoof', foot_r=.95, paint=[below_y(1.5, 'hoof'), where(lambda Q, N: (N[:, 0] > .5) & (Q[:, 1] > 1.5) & (Q[:, 1] < 7.0), 'pat')])
    H = V(8.6 + hx, 18.6 + b + hy, 0); HR = (2.5, 2.3, 2.1)
    m.limb((5.4, 14.6 + b, 0), H + V(-1.2, -1.2, 0), 3.0, 2.2, 'body', part=body)
    head = m.ell(H, HR, 'body'); nose = H + V(3.8, -2.0, 0); m.limb(H + V(1.1, -.6, 0), nose, 1.75, 1.15, 'body', part=head, paint=[where(lambda Q, N: Q[:, 0] > H[0] + 3.3, 'belly')]); m.ball(nose + V(.6, .2, 0), .45, 'hoof', part=head)
    m.chain([H + V(1.8, -2.0, 0), H + V(1.6, -3.6, 0), H + V(1.1, -5.0, 0)], [.8, .6, .15], 'feat', part=head)         # the beard
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-1.6, .4, z * 2.6), (.8, .7, 1.6), 'body', euler(z * 14, 0, z * -20)); m.eye(*m.on(H, HR, (.5, .3, z * .85)), .46, 'slit')
        pts = []; rr = []
        for i in range(9):
            u = i / 8.0; a = math.radians(96 + u * 116); R = 9.4 * hs
            pts.append(V(H[0] - .4 + 1.0 + math.cos(a) * R - math.cos(math.radians(96)) * R, H[1] + 1.8 + (math.sin(a) - math.sin(math.radians(96))) * R + u * 8.6 * hs, z * (1.1 + u * 2.6))); rr.append(1.05 * (1 - u * .86))
        m.chain(pts, rr, 'acc', paint=[where(lambda Q, N, c=H: np.mod(np.hypot(Q[:, 0] - c[0], Q[:, 1] - c[1]) * 1.3, 1.0) < .3, 'dark')] if p.lod else None)      # horn: one long curve, up and back
    crest(m, p, [(-4.5, 16.4 + b, 0), (-1.5, 16.6 + b, 0), (1.5, 16.8 + b, 0)], 1.0)


@creature('bone_colossus')
def bone_colossus(m, p):
    """OSSUARY WALKER - a giant put together out of the bones of the Barrens.
    Reference: a towering man-shape made entirely of pale bones, every one joined to the next. TWO legs, each a pair of great
    long bones (thigh, shin) with a knob of a knee, on a spread foot of three toe-bones. A broad PELVIS. A SPINE of stacked
    round vertebrae climbs from it to the shoulders. Round the spine, a barrel of a RIBCAGE: five curved ribs each side that
    meet in front at a breastbone; and inside the ribs, held between them, a violet LIGHT. TWO long arms hang from a
    collar-bone that runs straight across the top of the ribs: upper bone, elbow knob, lower bone, and a huge hand of three
    claw-bones. The head is the horned SKULL of a great beast, long in the muzzle, with two dark sockets lit violet inside,
    and two horns that curve out and up. Two arms, two legs, one skull."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.4 - (.8 if p.hurt else 0); glow = m.pal['belly']
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 2.0, 1.4); f = V(.6 + sx, sy, z * 3.6); hip = V(0, 13.6 + b, z * 3.4); knee = lerp(hip, f, .5) + V(1.2, .6 + sy * .3, z * .3)
        leg = _bone(m, hip, knee, 1.5); _bone(m, knee, f + V(-.2, 1.2, 0), 1.3, part=leg)
        for tx, tz in ((3.8, 0), (3.0, 2.2), (3.0, -2.2), (-2.4, 0)): m.limb(f + V(0, 1.0, 0), f + V(tx, .5, tz), 1.1, .4, 'acc', leg)
    pel = m.ell((0, 14.2 + b, 0), (3.6, 2.6, 5.6), 'body'); m.ell((1.4, 15.2 + b, 0), (2.4, 2.0, 3.6), 'pat', part=pel)
    sp = [V(-1.8 + u * u * 2.4 + hx * u * .8, 15.6 + b + u * 13.0, 0) for u in (0, .2, .4, .6, .8, 1.0)]
    for q in sp: m.ell(q, (2.1, 1.35, 2.0), 'body', part=pel)                                                      # the spine, vertebra on vertebra
    cx = .2 + hx * .6; core = m.ell((cx + 2.4, 23.0 + b, 0), (3.6, 3.8, 3.4), glow, part=pel)                        # the light inside the ribs, held against the spine
    for i in range(5):
        y = 26.8 + b - i * 1.9; w = 5.6 - abs(i - 1.5) * .5
        for z in (-1, 1): m.chain([V(cx - 1.4, y + .4, z * .8), V(cx + .4, y + .2, z * w), V(cx + 4.6, y - .6, z * w * .9), V(cx + 7.4, y - 1.0, z * .8)], [.95, .9, .82, .7], 'body', part=pel)      # a rib: from the spine round to the breastbone
    m.limb((cx + 7.5, 26.4 + b, 0), (cx + 7.5, 17.6 + b, 0), 1.2, .9, 'acc', pel)                                   # the breastbone
    col = _bone(m, (cx + .6, 28.8 + b, -8.0), (cx + .6, 28.8 + b, 8.0), 1.3, 'acc', part=pel)                                 # the collar-bone
    for z in (-1, 1):
        ang = math.radians((sw * 14 * z) + (z > 0) * (slam * 95 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); ang += math.radians(10); S = V(cx + .6, 28.6 + b, z * 8.2)
        d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * q * .04)
        arm = _bone(m, S, d(8.6), 1.35); _bone(m, d(8.6), d(16.6), 1.2, part=arm); m.ball(d(17.4), 2.3, 'body', part=arm)
        for k in (-1, 0, 1): m.limb(d(17.6), d(22.0) + V(k * 1.8 * math.cos(ang), k * 1.8 * math.sin(ang), z * .6), 1.3, .25, 'acc', arm)      # three claw-bones
    H = V(3.4 + hx, 33.0 + b, 0); m.limb(sp[-1], H + V(-1.2, -1.2, 0), 1.7, 1.5, 'body', pel)
    HR = (4.0, 3.4, 3.6); skull = m.ell(H, HR, 'acc'); m.limb(H + V(1.6, -.8, 0), H + V(7.6, -2.6, 0), 2.9, 1.8, 'acc', skull)      # the skull and its long muzzle
    m.limb(H + V(.6, -3.0, 0), H + V(6.2, -4.6 - max(0.0, slam) * 1.4, 0), 1.4, .9, 'body', skull)                    # the jawbone
    hs = p.horn
    for z in (-1, 1):
        q, n = m.on(H, HR, (.62, .12, z * .7)); m.dot(q, n, '#2a2230', 1.5); m.dot(q, n, glow, .75)                 # socket, lit inside
        m.chain([H + V(-1.0, 1.8, z * 2.8), H + V(-1.6, 2.8, z * (2.8 + 3.4 * hs)), H + V(-1.0, 2.8 + 3.4 * hs, z * (2.8 + 5.0 * hs)), H + V(.4, 2.8 + 6.4 * hs, z * (2.8 + 4.4 * hs))], [1.5, 1.3, .9, .2], 'body', part=skull)      # horn: out, then up
    crest(m, p, [sp[4] + V(-1.9, 0, 0), sp[2] + V(-1.9, 0, 0), sp[1] + V(-1.9, 0, 0)], 1.2)
