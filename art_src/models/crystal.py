"""Glimmer Highlands: the crystal island's creatures."""
import math
from sculpt import *
from . import creature


@creature('shard_lizard')
def shard_lizard(m, p):
    """SHARD LIZARD - a rock lizard that grows crystal.
    Reference: a small lean lizard, low to the ground. A wedge-shaped head with eyes on the sides. FOUR legs splayed out sideways,
    elbows and knees bent, long toes. A long whip of a TAIL, longer than the body. Along its back stands a single row of pointed
    crystal SHARDS, rooted in the spine: tallest over the shoulders, smaller toward the tail, each leaning back a little.
    Violet scales, pale underneath; the shards are pale blue. Four legs, one tail, one row of shards."""
    b = p.bob * .3; hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.2)] + marks(p, every=2.6, x0=-4, x1=3)
    body = m.ell((0, 3.3 + b, sw * .4), (6.4, 2.3, 2.9), 'body', paint=P)
    tp = [V(-5.6, 3.1 + b, 0), V(-9.6, 2.4, -sw * 1.6), V(-13.6, 1.8, sw * 1.4), V(-17.6, 1.2, sw * 2.8)]
    tail = m.chain(tp, [1.9, 1.3, .8, .2], 'body', part=body, paint=P)
    for i, x in enumerate((3.4, 1.4, -.6, -2.6, -4.6)):                                                           # the row of shards down the spine
        h = 4.6 - i * .75; m.ell((x - h * .12, 5.0 + b + h * .42, 0), (.75, h * .62, .7), 'feat', euler(0, 14, (i % 2) * 16 - 8), part=body)
    for i in range(2): q = lerp(tp[i], tp[i + 1], .4); m.ell(q + V(-.2, 1.7 - i * .5, 0), (.5, 1.3 - i * .4, .45), 'feat', euler(0, 16, 0), part=tail)
    for z in (-1, 1):
        for (x, ph, fw) in ((3.9, 0 if z > 0 else .5, 1.0), (-3.9, .5 if z > 0 else 0, .4)):
            sx, sy = p.step(ph, 1.5, .8); f = V(x + fw * 1.3 + sx, sy, z * 5.2)
            lg = m.chain([(x, 2.9 + b, z * 2.4), (x + fw * .5, 3.0, z * 4.4), f + V(0, .55, 0)], [1.05, .85, .65], 'body')
            for k in range(4): m.limb(f + V(0, .4, 0), f + V(1.6 * math.cos((k - 1.5) * .5), .18, z * .3 + 1.6 * math.sin((k - 1.5) * .5)), .28, .1, 'body', lg)
    H = V(7.8 + hx, 4.0 + b, 0); HR = (2.9, 1.8, 2.3)
    m.limb((5.4, 3.5 + b, 0), H + V(-1.4, -.1, 0), 2.1, 1.9, 'body', part=body, paint=[belly(below=-.2)])
    head = m.ell(H, HR, 'body', paint=[belly(below=-.3)]); m.limb(H + V(1.4, -.2, 0), H + V(4.2, -.7, 0), 1.5, .8, 'body', part=head, paint=[belly(below=-.3)])      # the wedge of the snout
    for z in (-1, 1): m.eye(*m.on(H, HR, (.45, .5, z)), .5, 'slit')
    m.line(H + V(4.4, -.9, .4), H + V(.6, -1.0, 1.7), (.2, -.4, 1)); m.line(H + V(4.4, -.9, -.4), H + V(.6, -1.0, -1.7), (.2, -.4, -1))
    crest(m, p, [(-3, 6.0 + b, 0), (3, 6.0 + b, 0)], .7)


@creature('prism_moth')
def prism_moth(m, p):
    """PRISM MOTH - a pale moth that scatters light.
    Reference: an insect, on the wing. A plump furry body: a small head, a thorax, and a tapering abdomen behind. Two feathery
    antennae on the head, spread in a V. SIX thin legs tucked under the thorax. FOUR wings, all rooted on TOP of the thorax: a
    large forewing each side, reaching out and a little back, and a smaller hindwing each side behind it, reaching out and further
    back. The wings are held raised in a shallow V and beat up and down. Each forewing has a round eye-spot near its tip.
    White and lilac. Four wings, six legs, two antennae."""
    fl = math.sin(p.t * TAU) if p.t is not None else .2; y0 = 8.2 + fl * -.5; hx = p.lunge * 1.8 - (.8 if p.hurt else 0); up = 6.6 + fl * 3.6 - p.lunge * 1.5
    ab = m.ell((-3.2 + hx * .5, y0 - .6, 0), (3.6, 1.9, 1.9), 'belly', euler(0, 12, 0), paint=[stripes('pat', every=1.5, width=.4, top=-2)] + marks(p, every=2.0))
    th = m.ell((.6 + hx * .7, y0, 0), (2.4, 2.3, 2.3), 'body')
    C = V(3.2 + hx, y0 + .3, 0); head = m.ball(C, 1.6, 'body')
    for z in (-1, 1):
        m.eye(*m.on(C, 1.6, (.55, .2, z * .8)), .6, 'round')
        ant = m.chain([C + V(.4, 1.3, z * .6), C + V(1.8, 3.4, z * 1.8), C + V(3.6, 4.4, z * 2.8)], [.2, .16, .1], 'pat')            # feathery antenna
        for k in range(4): q = lerp(C + V(1.0, 2.2, z * 1.1), C + V(3.4, 4.3, z * 2.7), k / 3.0); m.limb(q, q + V(-.5, .9, z * .3), .12, .05, 'pat', ant)
        for i in range(3): a_ = V(1.6 - i * .9 + hx * .7, y0 - 1.8, z * 1.2); m.chain([a_, a_ + V(.5, -1.4, z * .9), a_ + V(.1, -2.6, z * .7)], [.2, .16, .1], 'pat')      # legs, tucked
        root = V(1.2 + hx * .7, y0 + 2.0, z * 1.0)                                                                # both wings root on top of the thorax
        wz = 3.2 + (10.2 - up) * .62; fw = wing(m, root, root + V(-1.6, up + 2.2, z * wz), 6.6, 'body', face=(0, .5, z * -1), thick=.3)          # forewing: out, and a little back
        tipc = root + V(-1.4, (up + 2.2) * .7, z * wz * .7); m.ball(tipc, 1.0, 'feat', part=fw); m.ball(tipc + V(0, 0, z * .5), .6, 'pat', part=fw); m.ball(tipc - V(0, 0, z * .5), .6, 'pat', part=fw)      # its eye-spot
        wing(m, root + V(-.9, -.2, 0), root + V(-5.6, up * .62 + .6, z * wz * .8), 5.0, 'belly', face=(0, .5, z * -1), thick=.28)        # hindwing: out and further back
    crest(m, p, [(-1.0, y0 + 2.6, 0)], .6)


@creature('crystal_golem')
def crystal_golem(m, p):
    """CRYSTAL GOLEM - a cluster of great crystals that walks.
    Reference: a giant whose body is dark rock at the core with long six-sided CRYSTALS of rose quartz grown out of it. Two
    legs: thick crystal columns, each on a foot of dark rock. A torso of dark rock, from whose shoulders and back crystals jut UP
    and OUT like a crown, the largest behind each shoulder. TWO arms that are each a single long crystal hung from a rock shoulder,
    ending in a POINT, not a fist. The head is a short upright crystal set between the shoulders, with two white eyes glowing inside.
    Violet rock, pink crystal. Two arms, two legs, two eyes."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; glow = m.pal.get('glow') or '#ffffff'
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.2)
        m.box((sx * .6, 6.2 + sy * .5, z * 3.3), (1.9, 4.6, 1.9), 'belly', euler(z * 30, 0, z * -5)); m.box((.9 + sx, 1.4 + sy, z * 3.5), (3.3, 1.4, 2.7), 'pat')      # crystal column on a rock foot
    m.box((0, 11.6 + b, 0), (3.9, 1.9, 4.9), 'pat'); m.box((.3, 16.8 + b, 0), (4.4, 4.0, 5.8), 'body', euler(6, 3, 0))                 # hips and torso, of rock
    m.box((3.6, 17.2 + b, 0), (1.5, 2.6, 2.6), 'belly', euler(45, 0, 0))                                                          # a crystal set in the chest
    for z in (-1, 1):
        for i, (dx, dy, dz, L, r_, tl) in enumerate(((-1.6, 20.4, 5.0, 9.6, 1.7, 18), (.8, 20.6, 7.2, 6.6, 1.3, 34), (-2.8, 20.0, 2.2, 7.4, 1.4, 6), (1.6, 20.8, 3.4, 4.6, 1.0, 14))):
            R = euler(i * 40, -8 - i * 3, z * tl); c = V(dx, dy + b, z * dz) + R @ V(0, L * .5, 0)
            cr = m.box(c, (r_, L * .5, r_), 'belly' if i % 2 == 0 else 'feat', R); m.limb(c + R @ V(0, L * .5 - .2, 0), c + R @ V(0, L * .5 + r_ * 1.5, 0), r_ * 1.05, .1, 'belly' if i % 2 == 0 else 'feat', cr)      # crystal: a column, and its point
        ang = math.radians((sw * 16 * z) + (z > 0) * (slam * 95 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); S = V(.5, 21.0 + b, z * 8.4); dg = math.degrees(ang)
        d = lambda L: S + V(math.sin(ang) * L, -math.cos(ang) * L, 0)
        m.box(S, (2.6, 2.2, 2.3), 'body', euler(0, 0, z * 12))                                                                       # rock shoulder
        arm = m.box(d(8.0), (1.7, 6.4, 1.7), 'belly', euler(z * 28, dg, 0)); m.limb(d(14.0), d(18.6), 1.9, .12, 'belly', arm)         # the arm: one long crystal, to a point
    H = V(1.2, 24.4 + b, 0); hd = m.box(H, (1.9, 2.5, 1.9), 'feat', euler(40, 0, 0)); m.limb(H + V(0, 2.3, 0), H + V(0, 4.6, 0), 2.0, .12, 'feat', hd)
    for z in (-1, 1): m.dot(H + V(1.95, .2, z * .8), (1, 0, 0), glow, .5)
    crest(m, p, [(-2.6, 22.0 + b, 0), (-2.6, 19.0 + b, 3)], 1.2)


@creature('geode_crab')
def geode_crab(m, p):
    """GEODE CRAB - a crab that lives in a geode.
    Reference: a crab: a wide, flat, rounded shell, wider than it is long. The shell is a GEODE: dull grey stone outside, but its
    top is broken open in a round hollow, and inside the hollow stands a cluster of bright violet crystals. TWO eyes on short stalks
    at the front edge. TWO claws held in front, the right one bigger. EIGHT walking legs, four each side, coming out from under the
    sides of the shell, each rising to a knee and coming down to a pointed foot. It walks sideways. Two claws, eight legs, two eyes."""
    b = p.bob * .3; st = max(0.0, p.lunge) * 3.0; rr = max(0.0, -p.lunge) * 1.4; hx = p.lunge * 1.2
    C = V(hx * .4, 4.6 + b, 0)
    sh = m.ell(C, (5.6, 3.4, 7.4), 'body', paint=[where(lambda Q, N: (N[:, 1] < -.2), 'belly'), where(lambda Q, N: (N[:, 1] > .2) & (np.mod(Q[:, 0] * 1.7 + Q[:, 2] * 1.1 + 40, 2.6) < .3), 'pat')] + marks(p, every=3.0))
    m.ell(C + V(-.4, 2.5, 0), (3.6, 1.2, 4.6), 'pat', part=sh)                                                     # the hollow where the geode is broken open
    for i, (dx, dz, h, tl) in enumerate(((-.4, 0, 4.4, 0), (.8, 1.9, 3.2, 16), (.6, -2.0, 3.4, -18), (-1.6, 1.2, 3.0, 10), (-1.8, -1.4, 2.6, -12), (1.6, .2, 2.4, 4), (-.2, 3.2, 2.2, 24), (-.4, -3.3, 2.2, -24))):
        m.ell(C + V(dx - .4, 2.6 + h * .45, dz), (.75, h * .6, .7), 'acc' if i % 3 else 'feat', euler(0, (i % 3 - 1) * 8, tl), part=sh)      # the crystals inside
    for z in (-1, 1):
        e = C + V(5.0, 2.0, z * 1.7); m.limb(C + V(4.4, .8, z * 1.6), e, .5, .4, 'body', sh); m.ball(e + V(.2, .5, 0), .75, 'belly', part=sh); m.eye(*m.on(e + V(.2, .5, 0), .75, (.8, .1, z * .4)), .5, 'dot')      # eye on its stalk
        for i, a in enumerate((58, 84, 108, 134)):                                                               # four legs a side
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), .9, .8); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = C + V(2.6 - i * 1.5, -1.2, z * 5.6); f = V(at[0] + ca * 5.4, sy, z * (5.6 + sa * 5.8) + sx * .6); k = V(at[0] + ca * 2.6, 6.4 + b, z * (5.6 + sa * 2.8))
            m.chain([at, k, f], [.75, .6, .22], 'body')
        big = 1.35 if z > 0 else 1.0
        s0 = C + V(3.6, -.4, z * 4.6); el = C + V(6.6, 1.2 + rr, z * 6.4); wr = C + V(9.0 + st * .5, 1.0 + rr, z * 4.6)
        arm = m.chain([s0, el, wr], [1.0, .9, 1.0 * big], 'body')
        m.ell(wr + V(1.8 * big, .2, z * -.2), (2.5 * big, 1.7 * big, 1.5 * big), 'body', part=arm)                   # the claw
        m.limb(wr + V(3.2 * big, .9 * big, 0), wr + V(6.2 * big, .6, z * -.5), .75 * big, .18, 'belly', arm); m.limb(wr + V(3.2 * big, -.7 * big, 0), wr + V(5.9 * big, -.3 - (.7 if p.lunge > .3 else 0), z * -.5), .6 * big, .16, 'belly', arm)
    crest(m, p, [C + V(-3.6, 3.4, 0)], .8)


@creature('glimmer_wisp')
def glimmer_wisp(m, p):
    """GLIMMER WISP - a curious spark of light.
    Reference: not an animal. A small round core of rosy light hanging in the air. From the core, rooted in it, spring FOUR long
    thin rays, like the points of a star: one up, one down, one to each side; and four short ones between them. Behind it trail
    TWO ribbons of light that wave. A friendly face on the front of the core: two big eyes and a small smile. Nothing floats loose
    round it. No arms, no legs."""
    fl = math.sin(p.t * TAU) if p.t is not None else 0.0; hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); pf = 1.0 + max(0.0, p.lunge) * .3
    C = V(hx, 9.8 + fl * .8 + p.bob * .4, 0); r = 3.0
    core = m.ball(C, r, 'belly', paint=[where(lambda Q, N: N[:, 0] < -.2, 'body')] + marks(p, every=2.0))
    for k in range(8):                                                                                           # the rays of the star, in the plane that faces you
        a = k * TAU / 8 + .0; L = (6.4 if k % 2 == 0 else 3.4) * pf; d = V(-.12, math.sin(a), math.cos(a))
        m.limb(C + d * (r * .7), C + d * (r + L), 1.15 if k % 2 == 0 else .8, .06, 'acc' if k % 2 == 0 else 'body', core)
    for z in (-1, 1):
        m.chain([C + V(-2.2, -.6, z * 1.2), C + V(-5.4, -1.6 + fl * z * .8, z * 2.0), C + V(-8.4, -.6 - fl * z * 1.0, z * 1.6), C + V(-10.8, -1.8 + fl * z * .8, z * 2.4)], [1.1, .85, .55, .15], 'pat', part=core)      # a trailing ribbon
        m.eye(*m.on(C, r, (.84, .14, z * .46)), .7, 'big')
    a_, na = m.on(C, r, (.9, -.34, .3)); c_, _ = m.on(C, r, (.95, -.46, 0)); d_, nd = m.on(C, r, (.9, -.34, -.3)); m.line(a_, c_, na); m.line(c_, d_, nd)      # a small smile
    crest(m, p, [C + V(-1.8, 2.6, 0)], .7)


@creature('quartz_ram')
def quartz_ram(m, p):
    """QUARTZ RAM - a mountain ram with horns of quartz.
    Reference: a stocky wild sheep with a short smooth coat, deep in the chest, on four sturdy legs with cloven hooves. A blunt
    head carried level, with a pale muzzle. TWO horns, one from each side of the top of the skull: each sweeps BACK, then DOWN,
    then FORWARD and UP in a full curl round a point behind the eye, winding outward as it goes, thick at the root and tapering.
    The horns are faceted rose quartz. The ears stick out sideways from under the roots of the horns. A short tail. A few small
    crystals stand along the shoulders. Pale grey coat. Four legs, two horns, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); hy = -ch * 2.4 + (.8 if p.hurt else 0)
    P = [belly()] + marks(p, every=3.0)
    body = m.ell((0, 12.2 + b, 0), (7.4, 4.6, 4.2), 'body', paint=P)
    m.ell((4.6, 12.6 + b, 0), (4.2, 5.2, 4.3), 'body', part=body, paint=P); m.ell((-5.0, 12.2 + b, 0), (4.0, 4.5, 4.1), 'body', part=body, paint=P)
    m.ell((-8.2, 12.8 + b, 0), (1.0, 1.5, 1.0), 'belly', euler(0, 25, 0))                                          # tail
    for x in (2.2, 4.0, 5.6): m.ell((x, 17.6 + b + (x - 2.2) * .12, 0), (.5, 1.3, .5), 'feat', euler(0, 14, (x * 31) % 20 - 10), part=body)      # crystals along the shoulders
    for z in (-1, 1):
        hindleg(m, p, (-5.2, 9.8 + b, z * 2.7), (-6.0, 0, z * 2.8), 1.15, 'body', .5 if z > 0 else 0, stride=2.2, lift=1.5, foot_mat='hoof', foot_r=1.05, thigh=2.0, paint=[below_y(1.5, 'hoof')])
        foreleg(m, p, (4.6, 9.2 + b, z * 2.6), (5.0, 0, z * 2.7), 1.12, 'body', 0 if z > 0 else .5, stride=2.2, lift=1.5, foot_mat='hoof', foot_r=1.05, paint=[below_y(1.5, 'hoof')])
    H = V(9.8 + hx, 17.0 + b + hy, 0); HR = (3.0, 2.7, 2.5)
    m.limb((6.0, 14.4 + b, 0), H + V(-1.4, -.8, 0), 3.4, 2.8, 'body', part=body)                                    # neck
    head = m.ell(H, HR, 'body'); nose = H + V(3.9, -1.9, 0); m.limb(H + V(1.2, -.6, 0), nose, 2.0, 1.45, 'belly', part=head); m.ball(nose + V(.9, .3, 0), .5, 'hoof', part=head)
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-3.2, .1, z * 3.0), (.85, .7, 1.7), 'body', euler(z * 14, 0, z * -14))                           # ear, out sideways under the horn
        m.eye(*m.on(H, HR, (.5, .25, z * .85)), .5, 'slit')
        cx_, cy_ = H[0] - 3.2, H[1] + .2; pts = []; rr = []                                                         # the curl turns about a point behind the eye
        for i in range(13):
            u = i / 12.0; a = math.radians(40 + u * 400); R = (3.6 - u * 1.4) * hs
            pts.append(V(cx_ + math.cos(a) * R, cy_ + math.sin(a) * R, z * (1.3 + u * 3.5 * hs))); rr.append(1.3 * (1 - u * .82) * (.9 + .1 * hs))
        m.chain(pts, rr, 'acc', paint=[where(lambda Q, N, c=(cx_, cy_): np.mod(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]), .5) < .16, '#c060b0')] if p.lod else None)
    m.line(nose + V(.6, -.9, .6), nose + V(-1.6, -1.2, 1.2), (.2, -.5, 1)); m.line(nose + V(.6, -.9, -.6), nose + V(-1.6, -1.2, -1.2), (.2, -.5, -1))
    crest(m, p, [(-5, 17.0 + b, 0), (-2, 17.2 + b, 0), (1, 17.4 + b, 0)], 1.0)


@creature('star_stag')
def star_stag(m, p):
    """STAR STAG - a white stag that carries the night sky.
    Reference: a tall, fine-boned stag, white all over. A light level body on four long slender legs with small hooves; the hind
    leg shows its hock, bent back. A long neck, a small head with a tapering muzzle, two ears held out to the sides BELOW the
    antlers. TWO antlers, one from above each eye, gold: each main beam climbs up, back and outward and curves forward at the top,
    with a brow tine forward low down and a second tine forward higher up, and EVERY tip ends in a small bright star. A star-shaped
    blaze on the forehead. Its haunches are dappled with small lilac spots like stars. A short tail. Four legs, two antlers."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.0 - (1.2 if p.hurt else 0); hy = -ch * 5.0 + (1.0 if p.hurt else 0)
    P = [belly(), spots('pat', every=2.2, size=.3, top=.0, seed=4)] + marks(p, every=3.0)
    body = m.ell((0, 17.4 + b, 0), (8.0, 4.1, 3.5), 'body', paint=[belly()] + marks(p, every=3.0))
    m.ell((5.0, 17.4 + b, 0), (4.2, 4.6, 3.5), 'body', part=body, paint=[belly(front=17.8)])
    m.ell((-5.6, 17.7 + b, 0), (4.2, 4.4, 3.6), 'body', part=body, paint=P)                                       # the dappled haunch
    m.ell((-9.3, 18.7 + b, 0), (1.15, 1.7, 1.0), 'belly', euler(0, 25, 0))
    for z in (-1, 1):
        hindleg(m, p, (-6.0, 15.4 + b, z * 2.2), (-7.0, 0, z * 2.3), .8, 'body', .5 if z > 0 else 0, stride=2.6, lift=1.8, foot_mat='hoof', foot_r=.72, thigh=2.3, paint=[below_y(1.3, 'feat')])
        foreleg(m, p, (5.2, 14.4 + b, z * 2.1), (5.7, 0, z * 2.2), .76, 'body', 0 if z > 0 else .5, stride=2.6, lift=1.8, foot_mat='hoof', foot_r=.7, paint=[below_y(1.3, 'feat')])
    H = V(11.4 + hx, 27.4 + b + hy, 0); HR = (2.5, 2.2, 2.0)
    m.limb((6.4, 18.8 + b, 0), H + V(-1.2, -1.4, 0), 2.8, 1.8, 'body', part=body, paint=[belly(below=-.1)])
    head = m.ell(H, HR, 'body'); nose = H + V(4.6, -1.7, 0); m.limb(H + V(1.2, -.5, 0), nose, 1.6, 1.0, 'body', part=head); m.ball(nose + V(.5, .1, 0), .6, 'feat', part=head)
    q, n = m.on(H, HR, (.85, .5, 0)); m.dot(q, n, m.pal['acc'], .7)                                                # the star on the forehead
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-1.2, .9, z * 2.6), (.85, 1.0, 2.0), 'body', euler(z * 20, 0, z * -28))                         # ear, below the antler
        m.eye(*m.on(H, HR, (.4, .3, z)), .5, 'dot')
        base = H + V(-.5, 1.9, z * 1.0); A = lambda dx, dy, dz: base + V(dx, dy, z * dz) * hs
        beam = m.chain([base, A(-.9, 2.8, 1.2), A(-1.6, 5.8, 2.3), A(-1.0, 8.4, 2.9), A(.5, 10.2, 3.0)], [.6, .52, .44, .36, .2], 'acc')
        tines = [(A(-.3, 1.2, .5), A(2.3, 2.7, 1.0)), (A(-1.5, 5.4, 2.2), A(1.0, 7.5, 2.8)), (A(-1.1, 8.0, 2.8), A(-2.7, 9.8, 3.4))]
        for a0, a1 in tines: m.limb(a0, a1, .4, .16, 'acc', beam)
        for tip in [A(.5, 10.2, 3.0)] + [t[1] for t in tines]: m.ball(tip, .62, 'feat', part=beam)                  # a star at every tip
    m.line(nose + V(.2, -.75, .7), nose + V(-2.0, -.9, 1.1), (.2, -.5, 1)); m.line(nose + V(.2, -.75, -.7), nose + V(-2.0, -.9, -1.1), (.2, -.5, -1))
    crest(m, p, [(-6, 21.8 + b, 0), (-3, 21.5 + b, 0), (0, 21.4 + b, 0), (3, 21.8 + b, 0)], 1.0)


@creature('gem_serpent')
def gem_serpent(m, p):
    """GEM SERPENT - a snake with a jewel in its brow.
    Reference: no limbs at all. The hind two-thirds of the body lie in a coil on the ground; the front third rises from the coil
    in a curve and carries the head forward, level. A narrow head with eyes to the sides and a forked tongue. Set in the middle of
    its forehead is ONE large faceted GEM. A low frill of small crystal fins runs down the back of the raised neck. Teal scales
    scattered with rose-coloured ones; a pale belly. The tail ends in a fine point. One gem, no legs."""
    sway = math.sin(p.t * TAU) * 1.0 if p.t is not None else 0.0; b = p.bob * .5; st = p.lunge
    P = [belly(below=-.35), spots('pat', every=2.2, size=.36, top=.2, seed=6)] + marks(p, every=2.2)
    pts = []; rr = []
    for i in range(22):                                                                                          # the coil on the ground, tail outermost
        u = i / 21.0; a = math.radians(210 + u * 560); R = 6.6 - u * 3.4; pts.append(V(-2.2 + math.cos(a) * R, 1.6 + u * 1.3, math.sin(a) * R * .8)); rr.append(.35 + min(1.0, u * 3.2) * 1.3)
    body = m.chain(pts, rr, 'body', paint=P)
    top = V(3.4 + st * 4.0 + sway * .3, 11.6 + b - max(0.0, st) * 2.6, sway)
    neck = [pts[-1], V(-1.0, 5.6, sway * .2), V(.2 + st * 1.2, 9.6 + b, sway * .6), top]
    m.chain(neck, [1.65, 1.6, 1.45, 1.3], 'body', part=body, paint=P)
    for t in (.25, .5, .75): q = lerp(neck[1], neck[2], t) + V(-1.4, .3, sway * .4 * t); m.ell(q + V(-.5, .2, 0), (.9, .9, .2), 'feat', euler(0, 30, 0), part=body)      # the frill of crystal fins down the back of the neck
    H = top + V(1.8, .5, 0); HR = (2.6, 1.5, 1.8); head = m.ell(H, HR, 'body', paint=[belly(below=-.3)])
    m.box(H + V(.9, 1.2, 0), (.62, .42, .62), 'pat', euler(45, 0, 0), part=head); m.dot(H + V(.9, 1.66, 0), (0, 1, 0), '#ffffff', .2)      # the gem in its brow
    for z in (-1, 1): m.eye(*m.on(H, HR, (.45, .3, z)), .46, 'slit')
    m.line(H + V(2.5, -.35, .4), H + V(.3, -.6, 1.5), (.2, -.4, 1)); m.line(H + V(2.5, -.35, -.4), H + V(.3, -.6, -1.5), (.2, -.4, -1))
    if p.lod or st > .3:
        tg = m.limb(H + V(2.5, -.4, 0), H + V(3.9, -.7, 0), .16, .12, '#e05070'); m.limb(H + V(3.9, -.7, 0), H + V(4.6, -.5, .4), .12, .05, '#e05070', tg); m.limb(H + V(3.9, -.7, 0), H + V(4.6, -.9, -.4), .12, .05, '#e05070', tg)
    crest(m, p, [(-.4, 8.0 + b, 0), (-.8, 6.0 + b, 0)], .5)
