"""The Deep Caves: creatures of the dark."""
import math
from sculpt import *
from . import creature


@creature('cave_bat')
def cave_bat(m, p):
    """CAVE BAT - a bat, on the wing.
    Reference: a small furry body hanging under its wings, and a head with a short snub snout, two small red eyes, two fangs,
    and TWO very large pointed ears, taller than the head, pale inside. TWO wings: each is an arm (shoulder, elbow, wrist) with
    long finger bones and a membrane of dark skin stretched between them and back to the body, scalloped on its trailing edge;
    the wings are rooted at the shoulders and beat up and down. Two small feet tucked up behind. Grey-violet fur, paler on the
    chest. Two wings, two ears, two eyes, two feet."""
    fl = math.sin(p.t * TAU) if p.t is not None else (.25 if p.breath else 0.0); up = math.radians(34 + fl * 36 - p.lunge * 20)
    y0 = 8.0 + fl * -.6; hx = p.lunge * 1.8 - (.8 if p.hurt else 0); C = V(hx * .6, y0, 0)
    body = m.ell(C, (2.9, 2.6, 2.4), 'body', euler(0, 14, 0), paint=[belly(below=-.1)] + marks(p, every=2.0))
    H = C + V(2.6 + hx * .4, 1.5, 0); HR = (2.1, 2.0, 2.0); head = m.ell(H, HR, 'body', paint=[belly(below=-.5)]); m.ell(H + V(1.6, -.5, 0), (1.0, .9, 1.1), 'belly', part=head); m.dot(H + V(2.55, -.3, 0), (1, .1, 0), '#2a2028', .3)
    for z in (-1, 1):
        ear = m.limb(H + V(-.4, 1.2, z * 1.2), H + V(-1.0, 5.2, z * 2.6), 1.3, .15, 'body', head); m.limb(H + V(-.1, 1.6, z * 1.3), H + V(-.6, 4.2, z * 2.4), .7, .1, 'belly', ear)      # the big ear
        q, n = m.on(H, HR, (.72, .22, z * .6)); m.dot(q, n, m.pal['acc'], .5); m.dot(q + n * .02, n, '#1b1218', .2)
        m.limb(H + V(1.9, -1.0, z * .5), H + V(2.0, -1.9, z * .5), .22, .05, '#f4ecd8', head)                         # fang
        m.limb(C + V(-2.2, -1.4, z * .8), C + V(-3.2, -2.4, z * .9), .36, .22, 'pat', body)                          # foot
        o = V(0, math.sin(up), z * math.cos(up)); c = V(math.cos(.5), math.sin(.5), 0); nn = unit(np.cross(c, o)); S = C + V(.4, 1.2, z * 2.0)
        W = lambda f, out: S + c * f + o * out; R = np.stack([c, nn, o], 1)
        arm = m.chain([W(0, 0), W(1.3, 3.6), W(.7, 6.6)], [.6, .45, .38], 'body')                                    # the arm: rooted at the shoulder
        for (f, out) in ((-.2, 12.2), (-3.5, 10.0), (-5.0, 6.6), (-4.4, .6)): m.limb(W(.7, 6.6) if out > 1 else W(0, 0), W(f, out), .32, .16, 'body', arm)      # the fingers, and the edge back to the body
        for (f, out, rc, ro) in ((-2.0, 2.8, 3.0, 3.0), (-2.0, 5.8, 3.2, 2.7), (-1.6, 8.7, 2.4, 2.7), (-.7, 10.8, 1.2, 1.7)): m.ell(W(f, out), (rc, .2, ro), 'feat', R)      # the membrane between them
    crest(m, p, [C + V(-1.2, 2.3, 0)], .6)


@creature('ore_crawler')
def ore_crawler(m, p):
    """ORE CRAWLER - a giant cave woodlouse with ore growing through its armour.
    Reference: an isopod: a long, low, arched body under SEVEN overlapping armour plates, one behind another like roof tiles,
    each a little wider than tall, with a pale lower rim. A small head plate at the front with two short antennae and two
    small dark eyes. SEVEN pairs of short legs, one pair under each plate, just showing beneath the rim. A rounded tail plate.
    Lumps of bright ORE, angular and metallic, stick up through the middle plates, rooted in them. Dark grey. Fourteen
    legs, two antennae."""
    b = p.bob * .3; hx = p.lunge * 2.0 - (1.0 if p.hurt else 0); rear = max(0.0, p.lunge)
    first = None
    for i in range(7):
        u = i / 6.0; x = -7.2 + u * 13.4 + hx * u; y = 3.4 + math.sin(u * math.pi) * 1.6 + b + rear * u * u * 2.6; w = 3.4 + math.sin(u * math.pi) * 1.4
        pl = m.ell((x, y, 0), (1.9, y - .4, w), 'body', euler(0, (u - .5) * -30 + rear * u * 26, 0), part=first, paint=[where(lambda Q, N: N[:, 1] < -.25, 'belly')] + (marks(p, every=2.6) if i == 3 else []))
        first = first or pl
        if i in (1, 2, 4, 5): m.box((x + .2, y * 2 - .5, (-1.2 if i % 2 else 1.3)), (.8 + (i % 3) * .2, 1.1 + (i % 2) * .5, .8), 'acc', euler(18 * (i % 3 - 1), 12, 24 * (i % 2) - 10), part=pl)      # ore, through the plate
        for z in (-1, 1):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), .8, .6)
            m.chain([V(x, 2.2 + b, z * (w - .8)), V(x + .2, 2.2, z * (w + .9)), V(x + .3 + sx, sy, z * (w + 1.3))], [.5, .4, .2], 'belly', part=pl)
    T = V(-8.6, 2.9 + b, 0); m.ell(T, (1.6, 2.2, 2.6), 'body', part=first)                                         # the tail plate
    H = V(7.6 + hx, 3.0 + b + rear * 2.6, 0); HR = (1.7, 1.8, 2.6); head = m.ell(H, HR, 'body', part=first)
    for z in (-1, 1):
        m.eye(*m.on(H, HR, (.7, .3, z * .6)), .44, 'dot'); m.chain([H + V(1.0, .6, z * 1.2), H + V(2.8, 1.4, z * 2.4), H + V(4.2, .6, z * 3.0)], [.26, .2, .12], 'belly', part=head)
    crest(m, p, [(-3.0, 8.6 + b, 0), (.4, 9.0 + b, 0)], .7)


@creature('blind_newt')
def blind_newt(m, p):
    """PALE NEWT - an olm, the blind cave salamander.
    Reference: long, thin and pale as wax, with NO eyes at all: smooth skin where they would be. A flat, blunt, spade-shaped
    head. Behind the head on each side, THREE feathery pink GILLS that stand out and back like little branches. A body like an
    eel's that lies in an S-bend. FOUR tiny thin legs, far apart: two just behind the head, two far back by the tail. The tail
    is flattened into a paddle with a low fin above and below. Pink-white all over. Four legs, six gills, no eyes."""
    ph = (p.t or 0.0) * TAU; hx = p.lunge * 2.0 - (1.0 if p.hurt else 0); b = p.bob * .2
    pts = []; rr = []
    for i in range(22):
        u = i / 21.0; pts.append(V(-7.4 + u * 12.0 + hx * u, 1.3 + (.5 * b if u > .7 else 0), math.sin(u * TAU * 1.0 - ph + .6) * 1.5 * (1 - u * .5))); rr.append(.3 + min(1.0, u * 3.0) * .95)
    body = m.chain(pts, rr, 'body', paint=[belly(below=-.3)] + marks(p, every=2.4))
    for i in range(8):                                                                                           # the paddle of the tail: a low fin above and below, in overlapping pieces
        t_ = unit(pts[i + 1] - pts[i]); s_ = unit(np.cross(t_, V(0, 1, 0))); m.ell(pts[i] + V(0, .15, 0), (1.0, .9 + math.sin(i / 7.0 * math.pi) * .8, .18), 'pat', np.stack([t_, V(0, 1, 0), s_], 1), part=body)
    for (i, ph2) in ((17, 0), (6, .5)):
        for z in (-1, 1):
            q = pts[i]; sx, sy = p.step(ph2 + (0 if z > 0 else .5), .9, .6); f = V(q[0] + .6 + sx, sy, q[2] + z * 3.4)
            lg = m.chain([q + V(0, -.2, z * .8), V(q[0] + .2, 1.6, q[2] + z * 2.6), f + V(0, .3, 0)], [.5, .4, .3], 'body', part=body)
            for k in (-1, 0, 1): m.limb(f + V(0, .3, 0), f + V(.8, .12, k * .5), .2, .08, 'body', lg)
    H = pts[-1] + V(1.5, .2, 0); HR = (2.2, 1.1, 1.7); head = m.ell(H, HR, 'body', paint=[belly(below=-.3)])
    for z in (-1, 1):
        for k in range(3): r0 = H + V(-1.5, .3 + k * .1, z * 1.3); m.limb(r0, r0 + V(-1.3 - k * .3, .7 + k * .7, z * (1.5 - k * .3)), .34, .1, 'acc', head)      # a gill
    a_, na = m.on(H, HR, (.8, -.2, .75)); c_, _ = m.on(H, HR, (1, -.25, 0)); d_, nd = m.on(H, HR, (.8, -.2, -.75)); m.line(a_, c_, na); m.line(c_, d_, nd)
    crest(m, p, [(pts[11][0], 2.4, pts[11][2]), (pts[14][0], 2.4, pts[14][2])], .5)


@creature('stalag_crab')
def stalag_crab(m, p):
    """STALAGMITE CRAB - a cave crab that passes for a cluster of stalagmites.
    Reference: a crab: a low, wide shell, wider than it is long, flat underneath. EIGHT walking legs, four each side, each
    rising to a knee and coming down to a point. TWO claws held in front, the pincer of each with a fixed and a moving finger.
    Two eyes on short stalks at the front edge. Growing from the top of the shell, rooted in it, a cluster of FIVE stalagmites:
    stone cones, broad at the base and pointed, the middle one tallest, ringed with pale bands where the drips have built
    them up. Grey as the cave floor. Eight legs, two claws, two eyes."""
    b = p.bob * .4; st = max(0.0, p.lunge); hx = p.lunge * 1.4 - (.8 if p.hurt else 0); rr_ = st * 4.0 + (1.0 if p.lunge < 0 else 0)
    C = V(hx * .4, 4.4 + b, 0)
    sh = m.ell(C, (5.4, 3.0, 7.4), 'body', paint=[where(lambda Q, N: N[:, 1] < -.2, 'belly')] + marks(p, every=3.0))
    rings = where(lambda Q, N: np.mod(Q[:, 1] * 1.1, 1.6) < .34, 'belly')
    for (dx, dz, h, r_) in ((-.4, 0, 9.6, 2.4), (.8, 3.0, 6.0, 1.9), (.4, -3.2, 6.6, 2.0), (-2.0, 1.8, 4.6, 1.6), (-1.8, -1.6, 4.0, 1.5)):
        m.limb(C + V(dx, 1.6, dz), C + V(dx, 1.6 + h, dz), r_, .2, 'feat', sh, paint=[rings])                          # a stalagmite
    for z in (-1, 1):
        e = C + V(4.8, 1.9, z * 1.7); m.limb(C + V(4.2, .8, z * 1.6), e, .5, .4, 'body', sh); m.ball(e + V(.2, .5, 0), .75, 'belly', part=sh); m.eye(*m.on(e + V(.2, .5, 0), .75, (.8, .1, z * .4)), .5, 'dot')
        for i, a in enumerate((58, 84, 108, 134)):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), .9, .8); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = C + V(2.2 - i * 1.3, -1.0, z * 5.2); f = V(at[0] + ca * 4.8, sy, z * (5.2 + sa * 5.2) + sx * .6); k = V(at[0] + ca * 2.3, 5.6 + b, z * (5.2 + sa * 2.5))
            m.chain([at, k, f], [.72, .56, .2], 'body')
        s0 = C + V(3.2, -.3, z * 4.2); el = C + V(5.8, 1.1 + rr_, z * 5.8); wr = C + V(7.8 + st * .5, .9 + rr_, z * 4.2)
        arm = m.chain([s0, el, wr], [1.0, .9, 1.0], 'body'); m.ell(wr + V(1.7, .2, z * -.2), (2.4, 1.7, 1.5), 'feat', part=arm)
        m.limb(wr + V(3.0, .9, 0), wr + V(5.8, .5, z * -.4), .72, .16, 'feat', arm); m.limb(wr + V(3.0, -.7, 0), wr + V(5.6, -.3 - (.6 if p.lunge > .3 else 0), z * -.4), .58, .14, 'belly', arm)
    crest(m, p, [C + V(-3.6, 2.2, 3.0), C + V(-3.6, 2.2, -3.0)], .7)


@creature('gloom_slime')
def gloom_slime(m, p):
    """DEEP SLIME - a slime of the deep caves with a gem stuck in it.
    Reference: one soft dome, deep blue, that spreads where it meets the ground: no limbs. Two eyes on its FRONT, set wide,
    and a small mouth between and below them. Lodged in the top of its head, half sunk in and half standing out, ONE large
    cut GEM, pale blue and bright, with flat facets and a pointed top. A darker core low inside. It keeps its volume: when it
    flattens it spreads."""
    sq = (math.sin(p.t * TAU) * .16 if p.t is not None else .04 * p.breath) + (.2 * abs(p.lunge) if p.lunge < 0 else -.26 * p.lunge)
    rx, ry = 6.4 * (1 + sq), 5.2 * (1 - sq * 1.2); hop = max(0.0, -math.sin(p.t * TAU)) * 2.0 if p.t is not None else 0.0
    C = V(0, ry * .62 + hop, 0); R = (rx, ry, rx * .92); m.floor = 0.0 if hop < .1 else None
    body = m.ell(C, R, 'body', paint=[where(lambda Q, N: ((Q[:, 0] + 2.0) / 2.2) ** 2 + ((Q[:, 1] - hop - ry * .5) / 1.6) ** 2 < 1.0, 'belly')] + marks(p, every=3.2, x0=-3, x1=3))
    for z in (-1, 1): m.eye(*m.on(C, R, (1, .12, z * .8)), 1.15, 'big')
    a_, _ = m.on(C, R, (1, -.26, .16)); b_, n_ = m.on(C, R, (1, -.26, -.16)); m.line(a_, b_, n_)
    G = C + V(-.4, ry * .8, 0); facet = where(lambda Q, N: np.mod(np.arctan2(N[:, 2], N[:, 0]) + 7, 1.05) < .5, 'acc')
    gem = m.limb(G, G + V(0, 1.6, 0), 1.9, 1.9, 'feat', body, paint=[facet]); m.limb(G + V(0, 1.6, 0), G + V(0, 3.9, 0), 1.9, .12, 'feat', gem, paint=[facet])      # the gem: a faceted shaft, half sunk in, with a pointed crown
    crest(m, p, [(-3.6, C[1] + ry * .78, 0), (3.4, C[1] + ry * .8, 0)], .8)


@creature('tunnel_worm')
def tunnel_worm(m, p):
    """TUNNEL WORM - a giant burrowing worm.
    Reference: no limbs, no eyes. A thick body in soft RINGS, segment after segment, flesh-pink, darker along the top. The hind
    part lies on the ground in a curve; the front third rears up and bends forward. The head end is nothing but a MOUTH: a
    round opening as wide as the body, facing forward, dark inside, with a ring of pale pointed teeth all round its rim
    pointing forward and in. A band of thicker, paler skin, the saddle, a third of the way down from the head. Short stiff
    bristles along the lower sides. The tail end is blunt."""
    sway = math.sin(p.t * TAU) * 1.2 if p.t is not None else 0.0; b = p.bob * .6; st = p.lunge; so = max(0.0, st)
    seg = where(lambda Q, N: np.mod(Q[:, 0] * .9 + Q[:, 1] * .9 + np.abs(Q[:, 2]) * .25 + 40, 2.0) < .34, 'pat')
    pts = [V(-13.0, 3.2, 3.4), V(-9.6, 3.4, 5.0), V(-5.4, 3.5, 3.4), V(-2.6, 3.8, -.6 + sway * .3), V(-1.4, 6.6 + b * .4, -1.6 + sway * .5), V(.2 + so * 1.6, 10.6 + b * .7, -.8 + sway * .8), V(3.4 + so * 4.0, 13.4 + b - so * 2.2, sway), V(7.2 + so * 6.4, 14.0 + b - so * 4.4, sway)]
    rr = [2.6, 3.3, 3.5, 3.6, 3.5, 3.4, 3.4, 3.6]
    body = m.chain(pts, rr, 'body', paint=[belly(below=-.3), where(lambda Q, N: N[:, 1] > .62, 'feat'), seg] + marks(p, every=3.2))
    m.limb(pts[5], lerp(pts[5], pts[6], .7), 3.75, 3.7, 'belly', body)                                             # the saddle
    for i in (1, 2, 3):
        for z in (-1, 1):
            for t in (.2, .7): q = lerp(pts[i], pts[i + 1], t); m.limb(q + V(0, -1.4, z * rr[i] * .8), q + V(-.6, -2.4, z * (rr[i] + 1.4)), .3, .06, 'acc', body)      # bristles
    Mo = pts[-1]; d = unit(pts[-1] - pts[-2]); upv = unit(np.cross(np.cross(d, V(0, 1, 0)), d)); sd = unit(np.cross(d, upv)); op = 1.0 + so * .25
    m.ell(Mo + d * 2.9, (.9, 2.7 * op, 2.7 * op), '#3a1a1e', np.stack([d, upv, sd], 1), part=body)                    # the dark of the mouth
    for k in range(10):
        a = k * TAU / 10; e = upv * math.cos(a) + sd * math.sin(a); m.limb(Mo + d * 2.6 + e * 3.1 * op, Mo + d * 5.0 + e * 1.9 * op, .62, .1, 'acc', body)      # the ring of teeth
    crest(m, p, [pts[2] + V(0, 3.3, 0), pts[1] + V(0, 3.1, 0)], 1.0)
