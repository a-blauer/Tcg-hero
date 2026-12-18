"""Gloamfen: the swamp island's creatures."""
import math
from sculpt import *
from . import creature


@creature('bog_toad')
def bog_toad(m, p):
    """BOG TOAD - a big marsh toad.
    Reference: squat and wide, wider than it is tall, with no neck: the head is the front of the body. A very wide mouth. Two eyes
    that BULGE up from the top of the head, one each side. A pale throat sac under the chin (it sings). Warty skin: dark spots over
    the back. Short FORE legs with the elbows out and the hands turned in. Big HIND legs folded beside the body: the thigh runs
    forward to a knee beside the belly, the shin folds back to the heel, and a long flat foot points forward on the ground.
    Pale belly. Four legs, two eyes, no tail."""
    b = p.bob * .4; lp = max(0.0, p.lunge); up = lp * 2.4; hx = p.lunge * 1.6 - (.8 if p.hurt else 0)
    P = [belly(below=-.15), spots('pat', every=2.3, size=.42, top=.05)] + marks(p, every=2.6)
    body = m.ell((-.8, 4.7 + b + up, 0), (6.2, 4.2, 5.5), 'body', euler(0, 10, 0), paint=P)
    H = V(4.2 + hx, 5.7 + b + up, 0); HR = (4.0, 3.3, 4.7)
    m.ell(H, HR, 'body', part=body, paint=[belly(below=-.25)] + P[1:])                                             # the head: just the front of the body
    m.ell(H + V(1.0, -2.3, 0), (2.7, 2.0, 3.3), 'belly', part=body)                                               # throat sac
    for z in (-1, 1):
        e = H + V(.5, 2.8, z * 2.6); m.ball(e, 1.55, 'body', part=body); m.eye(*m.on(e, 1.55, (.55, .25, z * .8)), .85, 'big')      # eye, bulging from the top of the head
        sx, sy = p.step(0 if z > 0 else .5, 1.0, .9); f = V(3.9 + sx, sy, z * 4.3)
        arm = m.chain([(2.6, 3.8 + b + up, z * 3.7), (3.3, 2.0 + up * .4, z * 5.2), f + V(0, .55, 0)], [1.25, 1.0, .9], 'body'); m.ell(f + V(.6, .42, z * -.4), (1.5, .45, 1.3), 'body', part=arm)      # fore leg: elbow out, hand turned in
        hip = V(-3.8, 3.8 + b + up, z * 4.3); knee = V(-.2 - lp * 2.0, 3.0 + up * .5, z * 6.7); heel = V(-4.9 - lp * 3.4, 1.3 + up * .3, z * 6.3); toe = V(-1.0 - lp * 7.4, .45 + lp * .6, z * 7.4)
        leg = m.chain([hip, knee, heel], [2.1, 1.6, 1.05], 'body', paint=P[1:]); m.limb(heel, toe, 1.0, .7, 'body', leg); m.ell(toe + V(.5, 0, 0), (1.6, .42, 1.3), 'body', part=leg)      # hind leg, folded: thigh forward, shin back, long foot forward
    a_, n_ = m.on(H, HR, (.9, -.08, .75)); c_, _ = m.on(H, HR, (1, -.16, 0)); d_, n2 = m.on(H, HR, (.9, -.08, -.75)); m.line(a_, c_, n_, w=1); m.line(c_, d_, n2, w=1)      # the wide mouth
    crest(m, p, [(-4, 9.0 + b + up, 0), (-1, 9.4 + b + up, 0), (2, 9.4 + b + up, 0)], .9)


@creature('mire_slime')
def mire_slime(m, p):
    """MIRE SLIME - a heap of living mud.
    Reference: one soft dome of mud that spreads where it meets the ground, lumpier and lower than a clean slime, with a second
    smaller lump slumped against its back. No limbs. A face on its FRONT: two pale round eyes with dark pupils, set wide, and a
    mouth between and below them. Darker wet patches low down. A broken reed stands in the top of it, rooted in the mud."""
    sq = (math.sin(p.t * TAU) * .14 if p.t is not None else .04 * p.breath) + (.2 * abs(p.lunge) if p.lunge < 0 else -.24 * p.lunge)
    rx, ry = 7.2 * (1 + sq), 4.7 * (1 - sq * 1.2); hop = max(0.0, -math.sin(p.t * TAU)) * 1.6 if p.t is not None else 0.0
    P = [where(lambda Q, N: (Q[:, 1] - hop < ry * .42) & (np.mod(Q[:, 0] * 1.3 + Q[:, 2] * .9 + 40, 3.1) < 1.3), 'belly')] + marks(p, every=3.2, x0=-3, x1=3)
    C = V(.4, ry * .6 + hop, 0); R = (rx, ry, rx * .9); m.floor = 0.0 if hop < .1 else None
    body = m.ell(C, R, 'body', paint=P)
    m.ell(C + V(-4.6, -.6, 1.4), (3.6, ry * .72, 3.9), 'body', part=body, paint=P)                               # the smaller lump slumped behind
    for z in (-1, 1):
        q, n = m.on(C, R, (1, .2, z * .78)); m.dot(q, n, m.pal['acc'], 1.25); m.eye(q, n, .62, 'plain')
    a_, _ = m.on(C, R, (1, -.2, .22)); b_, n_ = m.on(C, R, (1, -.2, -.22)); m.line(a_, b_, n_, w=2)
    top = C + V(-1.4, ry * .9, -.8); reed = m.limb(top, top + V(-.6, 5.2, .3), .34, .26, '#8a8a4a', body); m.limb(top + V(-.6, 5.2, .3), top + V(1.6, 6.3, .6), .26, .1, '#8a8a4a', reed)      # a broken reed, stuck in it
    if p.horn > 1.25: m.limb(C + V(1.0, ry * .9, 0), C + V(2.0, ry * .9 + 2.6, 0), .7, .12, 'acc')
    crest(m, p, [(-3, ry * 1.5 + hop, 0), (0, ry * 1.58 + hop, 0), (3, ry * 1.5 + hop, 0)], .9)


@creature('reed_heron')
def reed_heron(m, p):
    """REED HERON - a grey heron.
    Reference: a tall wading bird. A smallish oval body carried high on TWO very long thin legs; each leg bends BACKWARD at a joint
    halfway down (the ankle), and ends in three long toes forward and one back. A long neck held in an S: forward from the breast,
    back on itself, then up to the head. A small head with a long, straight, dagger-shaped yellow bill. A dark stripe over the eye
    that ends in a thin dark plume trailing off the BACK of the head. Wings folded along the body from the shoulder back to the tail,
    dark at the tips. A short tail. Grey back, white neck and front. Two legs, two wings, one bill."""
    b = p.bob * .5; st = max(0.0, p.lunge); hx = -(1.0 if p.hurt else 0) + min(0.0, p.lunge) * 1.5
    body = m.ell((-.5, 13.0 + b, 0), (5.6, 3.4, 3.2), 'body', euler(0, 14, 0), paint=[belly(below=-.2)] + marks(p, every=2.6))
    wing(m, (-4.4, 12.6 + b, 0), (-8.4, 10.6 + b, 0), 2.6, 'feat', face=(0, 1, 0), thick=.5)                      # tail
    for z in (-1, 1):
        wing(m, (2.6, 14.8 + b, z * 3.0), (-6.2, 11.6 + b, z * 3.25), 4.4, 'feat', face=(0, 0, z), thick=.7, belly_at=.5)      # wing, folded: shoulder to tail
        wing(m, (-3.4, 12.4 + b, z * 3.35), (-7.6, 10.8 + b, z * 3.3), 2.2, 'pat', face=(0, 0, z), thick=.5)      # its dark tip
        sx, sy = p.step(0 if z > 0 else .5, 1.7, 1.7); f = V(.3 + sx, sy, z * 1.3)
        leg = m.chain([(-.4, 11.2 + b, z * 1.3), (-1.2 + sx * .4, 5.6 + sy * .6, z * 1.3), f + V(0, .4, 0)], [.78, .42, .36], 'acc')      # the long leg: its joint bends backward
        for tx, tz in ((2.3, 0), (1.9, 1.15), (1.9, -1.15), (-1.3, 0)): m.limb(f + V(0, .35, 0), f + V(tx, .2, tz), .3, .14, 'acc', leg)
    N0 = V(3.6, 14.6 + b, 0); H = V(5.8 + st * 5.4 + hx, 22.0 + b - st * 4.6, 0)
    neck = m.chain([N0, V(5.6, 16.6 + b, 0), V(3.6 + st * 2.6, 19.3 + b - st * 1.6, 0), H + V(-1.0, -.7, 0)], [1.5, 1.1, .95, .95], 'belly')      # the S of the neck; it straightens when the bird stabs
    head = m.ell(H, (1.9, 1.5, 1.4), 'belly')
    m.ell(H + V(-.2, .85, 0), (1.7, .7, 1.15), 'pat', part=head); m.limb(H + V(-1.3, .9, 0), H + V(-5.2, .1, 0), .42, .08, 'pat', head)      # the dark stripe, and its plume off the back of the head
    m.limb(H + V(1.4, -.2, 0), H + V(6.6, -.95, 0), .78, .12, 'acc', head)                                       # the bill
    for z in (-1, 1): m.eye(*m.on(H, (1.9, 1.5, 1.4), (.45, .15, z)), .42, 'dot')
    crest(m, p, [(-3.5, 16.2 + b, 0), (-.5, 16.8 + b, 0)], .8)


@creature('marsh_snapper')
def marsh_snapper(m, p):
    """MARSH SNAPPER - a snapping turtle.
    Reference: low and wide. A rough, fairly flat shell with THREE ridges of blunt knobs running front to back along it, one down
    the middle and one each side. A big head on a thick neck, with a hooked beak and a hard stare; it shoots its head out to bite.
    FOUR stout legs splayed out from under the shell, with claws. A long thick TAIL, as long as the shell, with a row of knobs along
    its top. Dull green-brown; pale underneath. Four legs, one tail, three shell ridges."""
    b = p.bob * .3; hx = p.lunge * 4.4 - (3.0 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    scutes = [where(lambda Q, N: ((np.mod(Q[:, 0] + 20, 4.4) < .45) | (np.mod(Q[:, 2] + 20, 4.4) < .45)) & (N[:, 1] > .15), 'pat')] + marks(p, every=4.0)
    sh = m.ell((0, 4.9 + b, 0), (9.4, 5.6, 7.7), 'feat', cut=(4.2 + b, None), paint=scutes)
    m.ell((0, 4.2 + b, 0), (9.9, 1.2, 8.2), 'pat'); m.ell((0, 3.4 + b, 0), (8.2, 1.4, 6.6), 'belly')                # the rim, and the flat underside
    for zz in (-3.6, 0, 3.6):                                                                                    # the three ridges of knobs
        for x in (-5.6, -2.6, .4, 3.4):
            y = 4.9 + 5.6 * math.sqrt(max(.05, 1 - (x / 9.4) ** 2 - (zz / 7.7) ** 2)); m.limb((x, y - .5 + b, zz), (x - .5, y + 1.25 + b, zz), 1.15, .22, 'pat', sh)
    for z in (-1, 1):
        for (x, ph) in ((5.8, 0 if z > 0 else .5), (-5.8, .5 if z > 0 else 0)):
            sx, sy = p.step(ph, 1.5, .9); f = V(x * 1.18 + sx, sy, z * 7.6)
            lg = m.chain([(x, 3.9 + b, z * 5.0), (x * 1.12, 2.9, z * 7.0), f + V(0, .9, 0)], [2.0, 1.7, 1.5], 'body'); m.ell(f + V(.5, .7, 0), (2.0, .75, 1.8), 'body', part=lg)      # splayed leg
            for i in range(3): m.limb(f + V(1.7, .6, (i - 1) * .9), f + V(3.0, .25, (i - 1) * 1.1), .34, .08, 'acc', lg)      # claws
    N0 = V(8.0, 4.4 + b, 0); H = V(12.6 + hx, 6.2 + b, 0); HR = (3.0, 2.3, 2.7)
    m.chain([N0, lerp(N0, H, .55) + V(0, .1, 0), H + V(-1.4, -.3, 0)], [2.5, 2.2, 2.1], 'body', paint=[where(lambda Q, N: np.mod(Q[:, 0], 1.4) < .32, 'dark')])
    head = m.ell(H, HR, 'body')
    m.limb(H + V(2.3, .2, 0), H + V(3.9, -1.2, 0), 1.15, .26, 'acc', head)                                         # the hooked beak
    for z in (-1, 1): m.eye(*m.on(H, HR, (.5, .45, z * .85)), .5, 'slit')
    m.line(H + V(2.6, -.9, .7), H + V(.2, -1.1, 2.0), (.2, -.4, 1)); m.line(H + V(2.6, -.9, -.7), H + V(.2, -1.1, -2.0), (.2, -.4, -1))
    tpts = [V(-8.6, 3.8 + b, 0), V(-12.6, 2.8, sw * 1.0), V(-16.2, 1.8, sw * 1.8), V(-19.2, 1.0, sw * 2.2)]
    tail = m.chain(tpts, [1.9, 1.35, .8, .22], 'body')
    for i in range(3): q = lerp(tpts[i], tpts[i + 1], .35); m.limb(q + V(0, .6, 0), q + V(-.4, 2.0 - i * .35, 0), .7 - i * .12, .12, 'pat', tail)      # knobs along the tail
    crest(m, p, [(-4, 10.4 + b, 0), (0, 10.9 + b, 0), (4, 10.2 + b, 0)], 1.0)


@creature('mud_eel')
def mud_eel(m, p):
    """MUD EEL - an eel of the shallows.
    Reference: no limbs. One long, smooth, slippery body that lies on the ground in S-bends, thickest just behind the head and
    tapering to a flat tail. A blunt head, held a little off the ground, with a wide mouth and small eyes set well forward. A low
    ribbon of FIN runs along the top of the back from behind the head all the way round the tail tip. Two small fins, one each side,
    just behind the head. A row of pale-green dots down each flank. Dark brown above, pale below."""
    ph = (p.t or 0.0) * TAU; st = p.lunge; b = p.bob * .3
    P = [belly(below=-.3), where(lambda Q, N: (np.abs(N[:, 1]) < .25) & (np.mod(Q[:, 0] + 40, 2.0) < .6), 'feat')] + marks(p, every=2.2)
    pts = []; rr = []
    for i in range(15):
        u = i / 14.0; x = 7.6 - u * 20.0 + st * 2.6 * (1 - u); z = math.sin(u * 7.2 + ph) * 2.6 * min(1.0, u * 3.0 + .15)
        y = 1.7 + max(0.0, 1 - u * 5.0) * (2.2 + max(0.0, st) * 1.2) + b * (1 - u)
        pts.append(V(x, y, z)); rr.append(max(.25, 1.75 * (1 - u ** 2.2) + .1))
    body = m.chain(pts, rr, 'body', paint=P)
    for i in range(2, 14):                                                                                       # the ribbon of fin along the back
        q = pts[i]; m.ell(q + V(0, rr[i] + .12, 0), (1.7, .5, .14), 'pat', part=body)
    m.ell(pts[-1] + V(-.7, .2, 0), (1.5, .7, .14), 'pat', part=body)                                             # and round the tail tip
    H = pts[0] + V(1.6, .2, 0); HR = (2.4, 1.6, 1.9); head = m.ell(H, HR, 'body', paint=[belly(below=-.25)])
    for z in (-1, 1):
        m.eye(*m.on(H, HR, (.7, .4, z * .75)), .42, 'dot')
        wing(m, pts[1] + V(.4, -.2, z * 1.5), pts[1] + V(-1.6, -.9, z * 3.3), 1.5, 'pat', face=(0, 1, 0), thick=.25)      # the small fin behind the head
    m.line(H + V(2.3, -.4, .5), H + V(.4, -.7, 1.7), (.2, -.4, 1)); m.line(H + V(2.3, -.4, -.5), H + V(.4, -.7, -1.7), (.2, -.4, -1))
    crest(m, p, [pts[3] + V(0, 2.4, 0), pts[5] + V(0, 2.2, 0)], .6)


@creature('lantern_jelly')
def lantern_jelly(m, p):
    """LANTERN JELLY - a jellyfish that drifts over the fen at night.
    Reference: a round BELL, like an open umbrella, hanging in the air, with a frilled rim. Inside the bell, low in its middle,
    hangs a glowing yellow LANTERN that shows below the rim. Round the lantern hang FOUR short frilly arms; from the rim hang
    EIGHT long thin tentacles, evenly spaced all the way round, that trail and sway. Every arm and tentacle is rooted in the bell.
    Two small dark eyes on the front of the bell. No legs, no head apart from the bell."""
    fl = math.sin(p.t * TAU) if p.t is not None else 0.0; pulse = 1.0 + fl * .08 + max(0.0, p.lunge) * .14; hx = p.lunge * 1.8 - (.8 if p.hurt else 0)
    C = V(hx, 13.0 + fl * .6 + p.bob * .4, 0); rx = 5.6 * pulse; ry = 4.6 / pulse
    bell = m.ell(C, (rx, ry, rx), 'body', cut=(C[1] - ry * .28, None), paint=[where(lambda Q, N: N[:, 1] > .72, 'belly'), where(lambda Q, N: (np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx) + 7, .785) < .12) & (N[:, 1] < .7), 'pat')] + marks(p, every=2.4))
    for k in range(12):                                                                                          # the frilled rim
        a = k * TAU / 12; m.ball(C + V(math.cos(a) * rx * .93, -ry * .3, math.sin(a) * rx * .93), .95, 'belly', part=bell)
    lan = C + V(0, -ry * .62, 0); m.ell(lan, (2.3, 2.6, 2.3), 'feat', part=bell)                                  # the lantern
    q, n = m.on(lan, (2.3, 2.6, 2.3), (.9, -.2, 0)); m.dot(q, n, '#fff8c0', .7)
    for k in range(4):                                                                                           # four short frilly arms round it
        a = k * TAU / 4 + .78; r0 = lan + V(math.cos(a) * 1.5, -1.6, math.sin(a) * 1.5)
        m.chain([r0, r0 + V(math.cos(a) * .6, -2.4, math.sin(a) * .6 + fl * .3), r0 + V(math.cos(a) * .2, -4.6, math.sin(a) * .2 - fl * .3)], [1.0, .8, .4], 'belly', part=bell)
    for k in range(8):                                                                                           # eight long tentacles from the rim
        a = k * TAU / 8 + .39; r0 = C + V(math.cos(a) * rx * .86, -ry * .34, math.sin(a) * rx * .86); sw = math.sin(p.t * TAU + k * .9) * .9 if p.t is not None else math.sin(k * 1.7) * .4
        m.chain([r0, r0 + V(sw * .4 - .3, -3.4, 0), r0 + V(sw - .9, -6.8, sw * .3), r0 + V(sw * .5 - 1.6, -9.8, 0)], [.5, .4, .3, .12], 'pat', part=bell)
    for z in (-1, 1): m.eye(*m.on(C, (rx, ry, rx), (.86, .12, z * .5)), .6, 'big')
    crest(m, p, [C + V(-1.5, ry - .6, 0), C + V(1.5, ry - .6, 0)], .6)


@creature('bloom_shambler')
def bloom_shambler(m, p):
    """BLOOM SHAMBLER - a walking marsh flower.
    Reference: a plant that walks. A thick green STALK for a body, standing on TWO short root-legs that end in splayed rootlets.
    TWO leaf-arms, one each side, rooted at the stalk below the head, long pointed leaves that hang out and down. On top, a single
    great pink BLOOM for a head, turned to face forward and a little up: a round yellow centre ringed by EIGHT broad petals, evenly
    spaced. The face is on the yellow centre: two eyes and a small mouth. A collar of small green sepals behind the bloom."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; st = max(0.0, p.lunge); hx = p.lunge * 1.8 - (1.0 if p.hurt else 0)
    stalk = m.limb((0, 3.4, 0), (.6 + hx * .4, 11.6 + b, 0), 2.7, 2.1, 'belly', paint=[where(lambda Q, N: np.mod(Q[:, 1], 2.4) < .35, 'acc')])
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.3, 1.0); f = V(.4 + sx, sy, z * 2.6)
        leg = m.chain([(0, 4.2, z * 1.4), (.2 + sx * .5, 2.2 + sy * .5, z * 2.4), f + V(0, .7, 0)], [1.7, 1.4, 1.2], 'acc')      # root-leg
        for tx, tz in ((2.2, 0), (1.5, 1.4), (1.5, -1.4), (-1.5, .4)): m.limb(f + V(0, .6, 0), f + V(tx, .2, tz), .6, .16, 'acc', leg)      # rootlets
        sh = V(.5 + hx * .3, 9.8 + b, z * 1.9); tip = V(1.2 + st * 5.0, 4.6 + b + st * 5.0 + sw * z * .6, z * (7.4 - st * 2.0))
        wing(m, sh, tip, 3.4, 'belly', face=(0, 1, 0), thick=.5, part=None, belly_at=.5); m.limb(sh, lerp(sh, tip, .9), .3, .1, 'acc')      # leaf-arm, with its midrib
    n = unit(V(.86, .5, 0)); u = V(0, 0, 1); w = np.cross(n, u); F = V(1.6 + hx, 15.4 + b, 0)                      # the bloom faces along n
    for k in range(6):                                                                                           # sepals behind it
        a = k * TAU / 6 + .5; d = u * math.cos(a) + w * math.sin(a); wing(m, F - n * 1.2, F - n * 2.0 + d * 4.4, 2.4, 'acc', face=n, thick=.4)
    for k in range(8):                                                                                           # eight petals round the centre
        a = k * TAU / 8 + .39; d = u * math.cos(a) + w * math.sin(a)
        pt = wing(m, F + d * 1.6, F + d * (7.0 + st * .8) + n * (.8 + st * 1.2), 4.2, 'body', face=n, thick=.55); wing(m, F + d * 2.0 + n * .3, F + d * 5.2 + n * .9, 1.8, 'pat', face=n, thick=.3, part=pt)
    disc = m.ell(F + n * .5, (2.9, 2.9, 2.9), 'feat', paint=[where(lambda Q, N: np.mod(Q[:, 1] * 2.1 + Q[:, 2] * 2.6 + 30, 1.7) < .4, '#d8a020')])
    for z in (-1, 1): m.eye(*m.on(F + n * .5, 2.9, n + u * z * .42 + w * .22), .6, 'big')
    a_, na = m.on(F + n * .5, 2.9, n + u * .2 - w * .3); c_, _ = m.on(F + n * .5, 2.9, n - u * .2 - w * .3); m.line(a_, c_, na, w=1)
    crest(m, p, [(-1.6, 12.4 + b, 0), (-1.8, 9.6 + b, 0)], .8)


@creature('fen_croc')
def fen_croc(m, p):
    """FEN CROC - an old crocodile.
    Reference: long and LOW: the belly nearly on the ground. FOUR short legs splayed out to the sides, elbows and knees bent, clawed
    feet. A long flat SNOUT, twice as long as the skull, with teeth showing along the upper jaw; the jaws open wide when it strikes.
    The eyes sit in two raised bumps on TOP of the head, and the nostrils in a bump at the tip of the snout. Rows of square armour
    plates along the back. A heavy TAIL as long as the body, flattened from side to side, with a single row of upright plates along
    its top. Dark green above, pale underneath. Four legs, one tail, two eyes."""
    b = p.bob * .3; hx = p.lunge * 2.6 - (1.4 if p.hurt else 0); op = max(0.0, p.lunge); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.2), where(lambda Q, N: ((np.mod(Q[:, 0] + 40, 2.2) < .4) | (np.mod(Q[:, 2] + 40, 2.0) < .35)) & (N[:, 1] > .45), 'pat')] + marks(p, every=3.4, x0=-6, x1=4)
    body = m.ell((0, 4.3 + b, 0), (9.6, 3.3, 4.7), 'body', paint=P)
    tp = [V(-8.4, 4.1 + b, 0), V(-14.0, 3.4, sw * 1.2), V(-19.6, 2.5, sw * 2.4), V(-24.4, 1.5, sw * 3.0)]
    tail = m.chain(tp, [3.0, 2.2, 1.35, .3], 'body', part=body, paint=P)
    for x in (-5.5, -3.2, -.9, 1.4, 3.7): m.limb((x, 7.2 + b, 0), (x - .5, 8.6 + b, 0), .85, .16, 'pat', body)       # plates down the middle of the back
    for i in range(3):
        for t in (.15, .6): q = lerp(tp[i], tp[i + 1], t); r = 3.0 - (i + t) * .85; m.limb(q + V(0, r * .8, 0), q + V(-.5, r * .8 + 1.5 - i * .25, 0), .8 - i * .15, .14, 'pat', tail)      # and along the tail
    for z in (-1, 1):
        for (x, ph, fw) in ((5.6, 0 if z > 0 else .5, 1.0), (-5.6, .5 if z > 0 else 0, .6)):
            sx, sy = p.step(ph, 1.8, 1.0); f = V(x + fw * 1.4 + sx, sy, z * 7.2)
            lg = m.chain([(x, 3.8 + b, z * 3.8), (x + fw * .6, 3.0, z * 6.6), f + V(0, .8, 0)], [1.8, 1.4, 1.1], 'body'); m.ell(f + V(.6, .6, 0), (1.9, .6, 1.6), 'body', part=lg)      # splayed leg
            if p.lod:
                for i in range(3): m.limb(f + V(1.8, .5, (i - 1) * .8), f + V(2.9, .2, (i - 1) * 1.0), .3, .08, 'acc', lg)
    H = V(11.4 + hx, 4.9 + b, 0); HR = (3.4, 2.3, 3.3)
    m.limb((8.6, 4.5 + b, 0), H + V(-1.4, -.2, 0), 3.0, 2.6, 'body', part=body, paint=[belly(below=-.2)])
    head = m.ell(H, HR, 'body', paint=[belly(below=-.4)])
    up = euler(0, op * 24, 0); lo = euler(0, -op * 16, 0)
    m.ell(H + up @ V(6.0, -.2, 0), (5.2, 1.15, 2.15), 'body', up, part=head)                                        # upper jaw: the long flat snout
    m.ell(H + lo @ V(5.4, -1.7, 0), (4.8, .8, 1.9), 'belly', lo, part=head)                                         # lower jaw
    m.ell(H + up @ V(10.3, .55, 0), (.95, .6, 1.25), 'body', up, part=head)                                         # the nostril bump at the tip
    for z in (-1, 1):
        e = H + V(.4, 2.0, z * 1.9); m.ball(e, 1.05, 'body', part=head); m.eye(*m.on(e, 1.05, (.45, .3, z)), .55, 'slit')      # eye, in its bump on top of the head
        for i in range(6): q = H + up @ V(2.6 + i * 1.45, -1.05, z * (2.0 - i * .08)); m.limb(q, q + V(0, -.95, 0), .34, .06, 'acc', head)      # teeth along the upper jaw
    crest(m, p, [(-4, 8.4 + b, 0), (0, 8.8 + b, 0), (4, 8.4 + b, 0)], 1.0)
