"""Galewind Steppe: the grassland island's creatures."""
import math
from sculpt import *
from . import creature


@creature('steppe_runner')
def steppe_runner(m, p):
    """STEPPE RUNNER - a running bird of the open plain, built like a roadrunner.
    Reference: it runs, it does not fly. A slim body held level, a long neck stretched forward and up, a small head with a
    long straight beak and a shaggy CREST of feathers swept back from the crown. A very long straight TAIL held out behind,
    as long as the body, blue with a dark tip. TWO small wings folded flat on the flanks. TWO long bare legs: the thigh hidden
    in the body feathers, then a joint that bends BACKWARD (the ankle), then a long shank down to three toes forward and one
    back. Sandy with a pale belly; orange beak and legs. Two legs, two wings, one tail."""
    b = p.bob * .6; ch = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.0 if p.hurt else 0); hy = -ch * 2.6 + (.6 if p.hurt else 0)
    P = [belly(below=-.2)] + marks(p, every=2.6)
    body = m.ell((0, 10.4 + b, 0), (5.0, 3.1, 2.9), 'body', euler(0, 6, 0), paint=P); m.ell((2.8, 10.4 + b, 0), (2.8, 2.9, 2.7), 'body', part=body, paint=[belly(below=0)])
    tl = wing(m, (-4.0, 11.0 + b, 0), (-13.6, 12.8 + b, 0), 2.6, 'feat', face=(0, 1, 0), thick=.5); wing(m, (-10.6, 12.3 + b, 0), (-14.6, 13.0 + b, 0), 2.4, 'pat', face=(0, 1, 0), thick=.56, part=tl)      # the long tail, dark at the tip
    for z in (-1, 1):
        wing(m, (2.6, 12.0 + b, z * 2.6), (-4.8, 10.2 + b, z * 2.9), 3.4, 'feat', face=(0, 0, z), thick=.6, belly_at=.5)     # wing, folded: shoulder back along the flank
        sx, sy = p.step(0 if z > 0 else .5, 2.8, 2.0); f = V(.6 + sx, sy, z * 1.5); hip = V(-.4, 8.6 + b, z * 1.5); ank = lerp(hip, f, .45) + V(-2.0 - sy * .3, .4, 0)
        leg = m.chain([hip, ank, f + V(-.2, .5, 0)], [1.1, .5, .42], 'acc', paint=[where(lambda Q, N: Q[:, 1] > 7.2 + b, 'body')])
        for tx, tz in ((2.2, 0), (1.8, 1.0), (1.8, -1.0), (-1.2, 0)): m.limb(f + V(0, .4, 0), f + V(tx, .15, tz), .34, .1, 'acc', leg)
    H = V(7.4 + hx, 16.8 + b + hy, 0); HR = (2.0, 1.75, 1.7)
    m.chain([V(3.6, 11.6 + b, 0), V(5.4 + hx * .5, 14.0 + b + hy * .5, 0), H + V(-.7, -.9, 0)], [2.0, 1.4, 1.3], 'body', part=body, paint=[belly(below=0)])
    head = m.ell(H, HR, 'body'); m.limb(H + V(1.4, -.2, 0), H + V(5.6, -.7, 0), .7, .16, 'acc', head)                 # the long beak
    for i, (dx, L) in enumerate(((.4, 3.4), (-.3, 3.8), (-1.0, 3.2))): m.limb(H + V(dx, 1.3, 0), H + V(dx - L * .8, 1.6 + L * .7, (i - 1) * .5), .6, .1, 'feat', head)      # the crest, swept back
    for z in (-1, 1): m.eye(*m.on(H, HR, (.4, .2, z)), .5, 'dot'); q, n = m.on(H, HR, (-.2, .1, z)); m.dot(q, n, m.pal['feat'], .5)
    crest(m, p, [(-3, 13.4 + b, 0), (0, 13.6 + b, 0)], .7)


@creature('prairie_pup')
def prairie_pup(m, p):
    """BURROW PUP - a prairie dog on watch.
    Reference: it stands bolt upright on its hind feet, like a little sentry. A plump pear-shaped body, widest at the hips. TWO
    short hind legs with flat feet; TWO short arms held together against the chest, hands down. A round head set straight on the
    body with no neck to speak of, a blunt muzzle with a dark nose, eyes high on the sides, TWO small round ears set low. A short
    thin tail with a dark tip, resting on the ground behind it. Sandy brown, pale belly and cheeks. Two arms, two legs, one tail."""
    b = p.bob * .5; st = max(0.0, p.lunge); hx = p.lunge * 1.8 - (.8 if p.hurt else 0); hy = -st * 1.6
    body = m.ell((-.2 + hx * .3, 5.6 + b, 0), (3.2, 4.8, 3.1), 'body', euler(0, -6, 0), paint=[belly(below=.5, front=6.0)] + marks(p, every=2.2))
    m.ell((-.6, 3.4 + b, 0), (3.5, 3.0, 3.5), 'body', part=body, paint=[belly(front=3.6)])
    tl = m.chain([V(-3.2, 2.2 + b, 0), V(-5.4, 1.0, 0), V(-6.8, .7, 0)], [.9, .6, .4], 'body'); m.limb(V(-6.4, .75, 0), V(-7.6, .8, 0), .55, .3, 'pat', tl)
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, .9, .8); m.ell((1.0 + sx, .6 + sy, z * 2.0), (2.1, .6, 1.1), 'body')
        S = V(1.4 + hx * .4, 7.6 + b, z * 2.4); hand = V(3.0 + hx * .8 + st * 2.0, 5.4 + b + st * 1.4, z * .9); arm = m.chain([S, lerp(S, hand, .5) + V(.3, -.6, z * .5), hand], [.8, .65, .6], 'body')
        for k in (-1, 0, 1): m.limb(hand, hand + V(.3, -.8, k * .35), .24, .08, 'pat', arm)
    H = V(.9 + hx, 11.6 + b + hy, 0); HR = (2.8, 2.6, 2.6); head = m.ell(H, HR, 'body', paint=[belly(below=-.3)])
    m.ell(H + V(2.0, -.7, 0), (1.5, 1.3, 1.5), 'belly', part=head); m.dot(H + V(3.45, -.35, 0), (1, .1, 0), '#3a2420', .3)
    for z in (-1, 1):
        m.ell(H + V(-1.0, 1.2, z * 2.3), (.8, .9, .5), 'body', part=head); m.eye(*m.on(H, HR, (.52, .32, z * .85)), .6, 'big')
    m.line(H + V(3.0, -1.3, .4), H + V(2.2, -1.6, .9), (.5, -.3, 1)); m.line(H + V(3.0, -1.3, -.4), H + V(2.2, -1.6, -.9), (.5, -.3, -1))
    crest(m, p, [(-1.7 + hx * .3, 8.8 + b, 0)], .7)


@creature('thunder_ram')
def thunder_ram(m, p):
    """THUNDER RAM - a ram with a fleece like a storm cloud.
    Reference: a heavy wild sheep. The body is buried in a thick FLEECE of big rounded lumps, like a thundercloud, storm-grey,
    darker underneath; bare dark legs come out of the bottom of it, four of them, with cloven hooves. A dark bare face carried
    level, pale muzzle. TWO horns, one from each side of the top of the skull, bright yellow: each sweeps back, down, forward
    and up in a full curl round a point behind the eye, winding outward, thick at the root and tapering to a point. Ears out
    sideways under the horns. A short tail. Four legs, two horns, two ears."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.8 - (1.2 if p.hurt else 0); hy = -ch * 2.6 + (.8 if p.hurt else 0)
    P = [where(lambda Q, N: N[:, 1] < -.35, 'pat')] + marks(p, every=3.0)
    body = m.ell((0, 12.4 + b, 0), (7.2, 4.6, 4.2), 'body', paint=P)
    for (x, y, z, r_) in ((5.0, 13.6, 0, 4.7), (1.4, 14.6, 1.6, 4.2), (1.0, 14.4, -1.8, 4.2), (-2.6, 14.4, 1.2, 4.3), (-3.0, 14.2, -1.6, 4.2), (-5.8, 13.0, 0, 4.3), (4.4, 11.0, 2.2, 3.6), (4.4, 11.0, -2.2, 3.6), (-1.0, 10.8, 2.6, 3.6), (-1.0, 10.8, -2.6, 3.6), (-5.4, 11.0, 2.0, 3.4), (-5.4, 11.0, -2.0, 3.4)):
        m.ball((x, y + b, z), r_, 'feat' if y > 13.5 else 'body', part=body, paint=P)                               # the fleece, lump by lump
    m.ell((-9.4, 12.4 + b, 0), (1.1, 1.5, 1.1), 'body', euler(0, 25, 0), part=body)
    for z in (-1, 1):
        hindleg(m, p, (-5.2, 9.0 + b, z * 2.7), (-6.0, 0, z * 2.8), 1.1, 'pat', .5 if z > 0 else 0, stride=2.2, lift=1.5, foot_mat='hoof', foot_r=1.05, thigh=1.6, paint=[below_y(1.5, 'hoof')])
        foreleg(m, p, (4.6, 8.8 + b, z * 2.6), (5.0, 0, z * 2.7), 1.08, 'pat', 0 if z > 0 else .5, stride=2.2, lift=1.5, foot_mat='hoof', foot_r=1.05, paint=[below_y(1.5, 'hoof')])
    H = V(10.4 + hx, 16.6 + b + hy, 0); HR = (3.0, 2.7, 2.5)
    m.limb((6.6, 14.4 + b, 0), H + V(-1.4, -.8, 0), 3.4, 2.8, 'body', part=body)
    head = m.ell(H, HR, 'pat'); nose = H + V(3.9, -1.9, 0); m.limb(H + V(1.2, -.6, 0), nose, 2.0, 1.45, 'pat', part=head); m.ell(nose + V(.5, -.1, 0), (1.1, 1.0, 1.3), 'belly', part=head); m.ball(nose + V(1.4, .3, 0), .45, 'hoof', part=head)
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-3.2, .1, z * 3.0), (.85, .7, 1.7), 'pat', euler(z * 14, 0, z * -14)); m.eye(*m.on(H, HR, (.5, .25, z * .85)), .5, 'slit')
        cx_, cy_ = H[0] - 3.2, H[1] + .2; pts = []; rr = []
        for i in range(13):
            u = i / 12.0; a = math.radians(40 + u * 410); R = (3.9 - u * 1.5) * hs
            pts.append(V(cx_ + math.cos(a) * R, cy_ + math.sin(a) * R, z * (1.3 + u * 3.9 * hs))); rr.append(1.4 * (1 - u * .84) * (.9 + .1 * hs))
        m.chain(pts, rr, 'acc', paint=[where(lambda Q, N, c=(cx_, cy_): np.mod(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]), .5) < .14, '#c89a30')] if p.lod else None)
    crest(m, p, [(-5, 18.6 + b, 0), (-1.5, 19.0 + b, 0), (2, 18.8 + b, 0)], 1.0)


@creature('grass_viper')
def grass_viper(m, p):
    """GRASS VIPER - an adder, drawn up to strike.
    Reference: no limbs at all. The body lies on the ground in tight S-bends, side to side, one behind the other, like a
    spring pressed together; a wave runs down it as it moves. Thick in the middle, a tail that tapers to a fine point at the
    back. At the front the neck rises off the ground in a curve and carries the head forward: a flat, broad, arrow-shaped head,
    wider than the neck, with eyes on the sides and a forked tongue. A dark ZIGZAG runs the whole length of its back. Olive,
    with a pale belly. When it strikes the bends straighten and the head shoots forward. No legs."""
    ph = (p.t or 0.0) * TAU; st = p.lunge; b = p.bob * .3; so = max(0.0, st)
    zig = where(lambda Q, N: (N[:, 1] > .5) & (np.mod(Q[:, 0] * 1.4 + Q[:, 2] * 1.4 + 40, 2.0) < 1.0), 'pat')
    pts = []; rr = []
    for i in range(30):
        u = i / 29.0; k = max(0.0, min(1.0, (u - .7) / .3)); k = k * k * (3 - 2 * k)
        pts.append(V(-7.6 + u * (11.0 + so * 4.0) - (1.0 if p.hurt else 0) * u, 1.15 + k * (5.0 - so * 1.6) + b * k, math.sin(u * TAU * 1.75 - ph) * 4.4 * (1 - k) * (1 - so * .45)))
        rr.append(.2 + min(1.0, u * 3.4) * 1.0 - k * .32)
    body = m.chain(pts, rr, 'body', paint=[belly(below=-.3), zig] + marks(p, every=2.4))
    H = pts[-1] + V(1.5, .1, 0); HR = (2.2, 1.0, 1.7); head = m.ell(H, HR, 'body', paint=[belly(below=-.2), where(lambda Q, N: (N[:, 1] > .5) & (np.abs(Q[:, 2] - H[2]) < .45), 'pat')])
    for z in (-1, 1): m.eye(*m.on(H, HR, (.4, .35, z)), .44, 'slit')
    m.line(H + V(2.1, -.25, .4), H + V(.2, -.45, 1.5), (.2, -.4, 1)); m.line(H + V(2.1, -.25, -.4), H + V(.2, -.45, -1.5), (.2, -.4, -1))
    if p.lod or st > .3:
        tg = m.limb(H + V(2.1, -.25, 0), H + V(3.4, -.45, 0), .16, .12, '#e05070'); m.limb(H + V(3.4, -.45, 0), H + V(4.0, -.25, .4), .12, .05, '#e05070', tg); m.limb(H + V(3.4, -.45, 0), H + V(4.0, -.65, -.4), .12, .05, '#e05070', tg)
    crest(m, p, [(pts[12][0], 2.6, pts[12][2]), (pts[17][0], 2.6, pts[17][2])], .5)


@creature('storm_hawk')
def storm_hawk(m, p):
    """STORM HAWK - a hawk riding the wind.
    Reference: a bird of prey in flight, seen with its wings spread. A compact body held level; a rounded head with no neck,
    a fierce brow over each eye, and a short HOOKED beak, yellow, curving down at the tip. TWO long broad wings, each rooted at
    the shoulder on the side of the body and reaching straight out sideways, the tips splayed into separate 'finger' feathers;
    the wings beat up and down from the shoulder. A yellow band crosses each wing. A fanned TAIL behind. TWO yellow feet with
    talons tucked up under the body, and thrown forward when it strikes. Dark slate above, pale below. Two wings, two legs, one tail."""
    fl = math.sin(p.t * TAU) if p.t is not None else .15; y0 = 11.0 - fl * .7; hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); st = max(0.0, p.lunge); up = 5.6 + fl * 6.4 - p.lunge * 3.0
    body = m.ell((0, y0, 0), (5.2, 2.4, 2.5), 'body', euler(0, 6 + st * 16, 0), paint=[belly(below=-.1)] + marks(p, every=2.6)); m.ell((2.6, y0 + .2, 0), (2.7, 2.5, 2.5), 'body', part=body, paint=[belly(below=-.05)])
    tl = wing(m, (-4.0, y0 - .2, 0), (-9.6, y0 - .9, 0), 5.6, 'feat', face=(0, 1, 0), thick=.45); wing(m, (-7.4, y0 - .6, 0), (-9.9, y0 - .95, 0), 5.2, 'pat', face=(0, 1, 0), thick=.5, part=tl)      # the fanned tail, with its band
    for z in (-1, 1):
        root = V(1.4, y0 + 1.3, z * 2.0); tip = root + V(-2.6, up, z * 12.0)
        w = wing(m, root, tip, 6.2, 'feat', face=(0, 1, z * -.1), thick=.5, belly_at=.5)                             # wing: shoulder out to the tip
        wing(m, lerp(root, tip, .5), lerp(root, tip, .66), 6.0, 'pat', face=(0, 1, z * -.1), thick=.56, part=w)       # its band
        for k in range(4): q = lerp(root, tip, .9) + V(1.4 - k * 1.3, 0, 0); m.limb(q, q + V(.2 - k * .5, up * .12, z * 2.6), .62, .16, 'feat', w)      # the finger feathers
        f = V(.6 + st * 4.2, y0 - 3.0 - st * 1.4, z * 1.1); leg = m.limb((.2, y0 - 1.8, z * 1.1), f, .7, .45, 'acc')
        for tx, tz in ((1.2, 0), (1.0, .6), (1.0, -.6)): m.limb(f, f + V(tx, -.8, tz), .34, .08, 'acc', leg)
    H = V(5.4 + hx, y0 + 1.6, 0); HR = (2.3, 2.1, 2.1); head = m.ell(H, HR, 'body', paint=[belly(below=-.45)])
    bk = m.limb(H + V(1.6, -.2, 0), H + V(3.2, -.5, 0), .95, .6, 'acc', head); m.limb(H + V(3.0, -.4, 0), H + V(3.3, -1.5, 0), .55, .12, 'acc', bk)      # the hooked beak
    for z in (-1, 1): m.eye(*m.on(H, HR, (.55, .25, z * .8)), .46, 'slit'); m.limb(H + V(1.7, 1.0, z * 1.0), H + V(.2, 1.3, z * 1.9), .34, .2, 'feat', head)      # the brow
    crest(m, p, [(-2.4, y0 + 2.8, 0), (0, y0 + 3.0, 0)], .7)


@creature('plains_bison')
def plains_bison(m, p):
    """PLAINS BISON - a bull bison.
    Reference: all the weight is in front. A huge HUMP over the shoulders, the highest point of the animal, from which the back
    slopes steeply down to small, lean hindquarters. The whole front (hump, shoulders, neck, forelegs to the knee) is covered
    in dark shaggy wool; the hind half is short-haired and lighter brown. The head is massive and hangs LOW, below the line of
    the back, with a woolly cap between the horns and a long BEARD under the chin. TWO short horns, one from each side of the
    head, curving out and then up to a point. Small eyes. Four legs with dark hooves, the forelegs short under all that wool.
    A thin tail with a tuft at the end. Four legs, two horns, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 3.0 - (1.4 if p.hurt else 0); hy = -ch * 1.6 + (.8 if p.hurt else 0)
    P = marks(p, every=3.4, x0=-8, x1=0)
    body = m.ell((-2.0, 12.4 + b, 0), (8.4, 4.8, 4.4), 'body', euler(0, 8, 0), paint=[where(lambda Q, N: N[:, 1] < -.5, 'belly')] + P)
    m.ell((-7.0, 11.8 + b, 0), (4.0, 4.4, 4.0), 'body', part=body, paint=P)
    for (x, y, z, r_) in ((4.4, 17.0, 0, 5.4), (5.6, 13.6, 0, 5.6), (2.0, 15.6, 1.6, 4.6), (2.0, 15.6, -1.6, 4.6), (7.6, 15.2, 0, 4.6), (5.0, 11.0, 2.4, 3.8), (5.0, 11.0, -2.4, 3.8)):
        m.ball((x, y + b, z), r_, 'feat', part=body)                                                               # the hump and the shaggy front, in lumps
    tl = m.chain([V(-10.6, 13.6 + b, 0), V(-12.2, 11.0 + b, 0), V(-12.4, 8.0 + b, 0)], [.6, .4, .34], 'body'); m.ball((-12.4, 7.2 + b, 0), .9, 'feat', part=tl)
    for z in (-1, 1):
        hindleg(m, p, (-7.0, 9.6 + b, z * 2.8), (-7.8, 0, z * 2.9), 1.2, 'body', .5 if z > 0 else 0, stride=2.2, lift=1.4, foot_mat='hoof', foot_r=1.1, thigh=2.2, paint=[below_y(1.6, 'hoof')])
        foreleg(m, p, (5.0, 8.6 + b, z * 2.9), (5.4, 0, z * 3.0), 1.3, 'body', 0 if z > 0 else .5, stride=2.2, lift=1.4, foot_mat='hoof', foot_r=1.15, paint=[below_y(1.6, 'hoof'), where(lambda Q, N: Q[:, 1] > 5.0, 'feat')])
        m.ball((5.2, 7.0 + b, z * 3.0), 2.1, 'feat', part=body)                                                    # wool to the knee
    H = V(11.6 + hx, 10.0 + b + hy, 0); HR = (3.6, 3.8, 3.4)
    m.limb((8.0, 13.4 + b, 0), H + V(-1.6, .8, 0), 4.6, 3.8, 'feat', part=body)
    head = m.ell(H, HR, 'feat', euler(0, -24, 0)); nose = H + V(2.6, -3.4, 0); m.limb(H + V(.8, -1.2, 0), nose, 2.7, 2.0, 'body', part=head); m.ell(nose + V(.5, -.5, 0), (1.5, 1.2, 1.8), 'pat', part=head)
    m.ball(H + V(.6, 3.0, 0), 2.5, 'feat', part=head)                                                             # the woolly cap
    m.chain([H + V(.4, -3.4, 0), H + V(.2, -5.6, 0), H + V(-.2, -7.4, 0)], [1.6, 1.2, .4], 'feat', part=head)         # the beard
    hs = p.horn
    for z in (-1, 1):
        m.chain([H + V(-.2, 1.6, z * 2.9), H + V(-.2, 1.8, z * (2.9 + 2.2 * hs)), H + V(.2, 1.8 + 2.0 * hs, z * (2.9 + 3.0 * hs)), H + V(.4, 1.8 + 3.6 * hs, z * (2.9 + 2.5 * hs))], [.9, .8, .6, .14], 'acc')      # horn: out, then up
        m.eye(*m.on(H, HR, (.62, .0, z * .8), euler(0, -24, 0)), .42, 'dot'); m.dot(nose + V(1.9, -.3, z * .7), (1, 0, 0), '#1e1612', .24)
    crest(m, p, [(-8, 16.2 + b, 0), (-4.5, 17.2 + b, 0), (-1, 18.4 + b, 0)], 1.0)


@creature('dust_devil')
def dust_devil(m, p):
    """DUST DEVIL - a small whirlwind with a temper.
    Reference: a spinning funnel of dust standing on its point. It touches the ground at a narrow tip and widens as it rises,
    in stacked turns like a coiled spring, each turn wider than the one below and each offset a little so the whole column
    leans and wobbles as it spins. The top is ragged. Two bright angry eyes sit in the widest part, near the top, under a
    slanted brow. TWO wispy arms of dust trail from its sides, joined to the funnel, tapering to nothing. No legs: it stands
    on its tip. Sandy, with paler bands winding round it."""
    ph = (p.t or 0.0) * TAU; hx = p.lunge * 2.4 - (1.0 if p.hurt else 0); b = p.bob * .4; st = max(0.0, p.lunge)
    band = where(lambda Q, N: np.mod(Q[:, 1] * .9 - np.arctan2(Q[:, 2], Q[:, 0] - hx * .6) * .5 + ph * .32, 1.6) < .55, 'pat')
    pts = []; rr = []
    for i in range(9):
        u = i / 8.0; wob = 1.0 * u; pts.append(V(hx * u + math.cos(ph + u * 5.0) * wob, .5 + u * 13.0 + b * u, math.sin(ph + u * 5.0) * wob)); rr.append(.6 + u ** 1.25 * 4.6)
    body = m.chain(pts, rr, 'body', paint=[band] + marks(p, every=2.6))
    T = pts[-1]
    for k in range(6): a = k * TAU / 6 + ph; m.limb(T + V(math.cos(a) * 3.2, 2.6, math.sin(a) * 3.2), T + V(math.cos(a + .7) * 5.4, 5.6, math.sin(a + .7) * 5.4), 1.5, .2, 'belly', body)      # the ragged top
    E = pts[8]; ER = rr[8]
    for z in (-1, 1):
        q, n = m.on(E, ER, (.9, -.08, z * .42)); m.dot(q, n, '#3a2c1c', 1.3); m.dot(q, n, m.pal['acc'], .8); m.line(q + V(.2, 1.7, z * 1.1), q + V(.3, 1.0, z * -.9), n, '#3a2c1c', 2)      # eye and brow
        S = E + V(0, -2.0, z * (ER - 1.2)); sw = math.sin(ph + z) * 1.2
        m.chain([S, S + V(1.0 + st * 3.0, -1.0 + sw, z * 3.4), S + V(2.6 + st * 5.0, -.2 - sw, z * 5.6), S + V(3.6 + st * 6.0, 1.4, z * 6.4)], [1.4, 1.1, .7, .2], 'belly', part=body)      # a wisp of an arm
    crest(m, p, [T + V(-3.0, 4.0, 0)], .8)


@creature('stone_sentinel')
def stone_sentinel(m, p):
    """STANDING SENTINEL - a ring of standing stones that got up as one.
    Reference: a giant built of rough grey standing stones, each a tall slab, wider than it is thick. TWO upright slabs for
    legs. A great slab across the top of them for hips, another, taller and broader, for the chest, and a long LINTEL stone
    laid across the top of the chest for shoulders, overhanging at both ends. From each end of the lintel hangs an arm of TWO
    long stones, end to end, the lower one a heavy fist-stone. The head is a small upright stone standing in the middle of the
    lintel, with two glowing eyes. Where stone meets stone, a seam of yellow light shows. Moss on the lintel and the head.
    Two arms, two legs, one head."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.0 - (.8 if p.hurt else 0); glow = m.pal['belly']
    P = marks(p, every=3.4)
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.2)
        m.box((sx * .7, 5.6 + sy * .5, z * 3.7), (3.3, 5.4, 2.7), 'body', euler(z * 4, 0, z * 3)); m.box((sx * .5, 11.3 + b, z * 3.6), (2.9, .35, 2.4), glow)      # a leg stone, and the seam above it
    m.box((hx * .3, 13.6 + b, 0), (4.3, 2.3, 6.8), 'pat', euler(-3, 0, 0)); m.box((.2 + hx * .5, 16.2 + b, 0), (3.8, .35, 5.8), glow)   # the hip stone
    m.box((.4 + hx * .6, 21.4 + b, 0), (4.9, 5.0, 6.4), 'body', euler(4, -3, 0), paint=P); m.box((.6 + hx * .7, 26.7 + b, 0), (4.0, .35, 5.8), glow)      # the chest stone
    L = V(.6 + hx * .8, 28.6 + b, 0); lin = m.box(L, (4.7, 1.8, 10.8), 'pat', euler(-2, 0, 2))                      # the lintel
    for (dx, dz, r_) in ((-1.6, 6.4, 2.4), (1.4, -7.2, 2.0), (-2.2, -3.6, 1.8)): m.ell(L + V(dx, 1.7, dz), (r_, .6, r_), 'feat', part=lin)      # moss on it
    for z in (-1, 1):
        ang = math.radians((sw * 14 * z) + (z > 0) * (slam * 95 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); S = L + V(0, -1.9, z * 9.2)
        d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, 0)
        m.box(d(.2), (2.0, .35, 1.7), glow, euler(0, math.degrees(ang), 0)); m.box(d(5.2), (2.7, 4.8, 2.1), 'body', euler(z * 3, math.degrees(ang), 0)); m.box(d(10.3), (1.9, .35, 1.6), glow, euler(0, math.degrees(ang), 0)); m.box(d(14.2), (3.3, 3.7, 2.7), 'pat', euler(z * -5, math.degrees(ang), 0))      # upper stone, fist stone, and their seams
    H = L + V(.4, 5.4, 0); m.box(L + V(.3, 2.0, 0), (2.5, .35, 2.3), glow); hd = m.box(H, (3.1, 3.3, 2.9), 'body', euler(5, 0, 4)); m.ell(H + V(-.8, 3.3, .4), (2.2, .6, 2.0), 'feat', part=hd)      # the head stone, mossed
    for z in (-1, 1): m.dot(H + V(3.14, .4, z * 1.15), (1, 0, 0), '#2a2c34', 1.0); m.dot(H + V(3.16, .4, z * 1.15), (1, 0, 0), glow, .62)
    m.line((5.32 + hx * .6, 24.6 + b, -2.4), (5.34 + hx * .6, 21.6 + b, -.6), (1, 0, 0), w=2); m.line((5.34 + hx * .6, 21.6 + b, -.6), (5.36 + hx * .6, 18.6 + b, -1.8), (1, 0, 0), w=2)      # a crack down the chest
    crest(m, p, [(-5.0, 24.0 + b, 0), (-5.0, 20.0 + b, 3)], 1.2)
