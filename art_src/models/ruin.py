"""The Sunken Ruins: what was left behind."""
import math
from sculpt import *
from . import creature


@creature('rust_knight')
def rust_knight(m, p):
    """HOLLOW ARMOUR - a suit of plate armour that walks with nobody in it.
    Reference: a full harness, every piece joined to the next. TWO legs: thigh plate, a round knee-cop, a greave, and a broad
    pointed iron shoe. A skirt of plates at the hips. A breastplate with a ridge down the middle, narrower at the waist. A
    round pauldron on each shoulder; from each, an arm: upper plate, elbow-cop, and a big gauntlet. A closed HELMET with a
    dark eye-slit across it and nothing behind the slit but two dim red glints; a tall red PLUME rises from its crown and
    falls back. In its right hand a long SWORD, held point-down, its point just off the ground ahead of it, which it raises to strike. A torn red half-cloak hangs from
    the shoulders down its back. Patches of orange rust. Two arms, two legs, one sword."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.4 - (.8 if p.hurt else 0)
    rust = spots('#a8623a', every=3.4, size=.7, top=-1.0, seed=5)
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.3); f = V(.3 + sx, sy, z * 2.3); hip = V(0, 12.0 + b, z * 2.1); knee = lerp(hip, f, .5) + V(.9 + sx * .2, .5 + sy * .4, 0)
        leg = m.limb(hip, knee, 1.9, 1.6, 'body', paint=[rust]); m.ball(knee + V(.3, 0, 0), 1.7, 'belly', part=leg); m.limb(knee, f + V(-.1, 1.4, 0), 1.5, 1.3, 'body', leg)
        m.ell(f + V(.9, .9, 0), (2.3, .95, 1.5), 'pat', part=leg); m.limb(f + V(2.4, .8, 0), f + V(3.9, .5, 0), .8, .15, 'pat', leg)      # the pointed shoe
    hips = m.ell((hx * .2, 12.6 + b, 0), (3.2, 2.2, 3.9), 'pat'); m.ell((hx * .2, 11.6 + b, 0), (3.5, 1.5, 4.2), 'body', part=hips, paint=[where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0]) + 7, .7) < .1, 'dark')])      # the skirt of plates
    T = V(.3 + hx * .5, 17.4 + b, 0); chest = m.ell(T, (3.6, 4.4, 4.4), 'body', paint=[where(lambda Q, N: (np.abs(Q[:, 2]) < .3) & (N[:, 0] > .2), 'belly'), rust] + marks(p, every=3.0))
    wing(m, T + V(-2.6, 3.2, 0), T + V(-4.4, -8.6, 0), 7.4, 'feat', face=(-1, .2, 0), thick=.5, part=chest)             # the torn half-cloak, from the shoulders down the back
    for z in (-1, 1):
        S = T + V(0, 3.0, z * 4.6); pa = m.ell(S + V(0, .4, z * .3), (2.2, 1.9, 2.1), 'belly', part=chest, paint=[rust])
        ang = math.radians((sw * 16 * z) + (z > 0) * (slam * 110 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * q * .06)
        arm = m.limb(S, d(4.2), 1.4, 1.25, 'body', pa); m.ball(d(4.4), 1.4, 'belly', part=arm); m.limb(d(4.4), d(7.6), 1.25, 1.5, 'body', arm); g = m.ell(d(8.4), (1.7, 1.6, 1.6), 'pat', part=arm)      # upper plate, elbow-cop, forearm, gauntlet
        if z > 0:                                                                                                # the sword, in the right hand
            sa = ang + math.radians(58) * (1 - min(1.0, max(0.0, slam) * 2.5)) * (1 - min(1.0, max(0.0, -slam)))      # at rest the blade angles forward and down, its point clear of the ground
            fw = V(math.cos(sa), math.sin(sa), 0); dn = V(math.sin(sa), -math.cos(sa), 0); hp = d(8.6) + V(math.cos(ang), math.sin(ang), 0) * 1.0
            m.limb(hp - dn * 1.6, hp + dn * 1.2, .5, .5, 'pat', g); m.ball(hp - dn * 2.0, .8, 'acc', part=g); m.limb(hp + dn * 1.3 - V(0, 0, 2.0), hp + dn * 1.3 + V(0, 0, 2.0), .5, .5, 'pat', g)      # grip, pommel, crossguard
            m.box(hp + dn * 7.4, (.26, 6.0, 1.0), 'belly', euler(0, math.degrees(sa), 0), part=g); m.limb(hp + dn * 13.2, hp + dn * 15.0, .7, .1, 'belly', g)      # blade and point
    H = T + V(.5 + hx * .4, 6.4, 0); HR = (2.9, 3.0, 2.8); m.limb(T + V(0, 3.6, 0), H + V(0, -2.0, 0), 1.6, 1.6, 'pat', chest)
    helm = m.ell(H, HR, 'body', paint=[where(lambda Q, N: (N[:, 0] > .15) & (np.abs(Q[:, 1] - H[1] - .3) < .42), 'deep'), where(lambda Q, N: (np.abs(Q[:, 2]) < .26) & (N[:, 0] > .2), 'belly')])
    for z in (-1, 1): q, n = m.on(H, HR, (.9, .1, z * .34)); m.dot(q, n, m.pal['acc'], .34)
    m.chain([H + V(-.4, 2.8, 0), H + V(-1.0, 6.0, 0), H + V(-3.6, 6.6, 0), H + V(-5.4, 4.4, 0)], [.8, 1.5, 1.5, .5], 'acc', part=helm)      # the plume
    crest(m, p, [T + V(-3.3, 2.6, 0), T + V(-3.5, -.6, 0)], 1.0)


@creature('tomb_scarab')
def tomb_scarab(m, p):
    """VAULT SCARAB - a sacred scarab beetle.
    Reference: an insect: head, thorax, abdomen. Broad, oval and low, like half an egg laid flat. Two domed wing-cases, deep
    blue, meeting in a straight seam down the back and edged in gold. A wide smooth thorax plate in front of them with a gold
    rim. A small flat head whose front edge is a shovel with four blunt teeth, gold. Two short antennae ending in little fans.
    SIX legs, three each side, all joined to the thorax: the front pair broad, flat and toothed for digging, reaching
    forward; the others thinner, with a knee, reaching out and back. Six legs, two antennae."""
    b = p.bob * .4 + .4; hx = p.lunge * 1.6; rear = max(0.0, p.lunge)
    gold_edge = where(lambda Q, N: (N[:, 1] < .12) & (N[:, 1] > -.15), 'acc')
    ab = m.ell((-2.6, 3.9 + b, 0), (5.2, 3.3, 4.8), 'body', paint=[where(lambda Q, N: (np.abs(Q[:, 2]) < .3) & (N[:, 1] > .1), 'acc'), gold_edge, where(lambda Q, N: (N[:, 1] > .3) & (np.mod(np.abs(Q[:, 2]) + .2, 1.5) < .22), 'belly')] + marks(p, every=2.6))
    th = m.ell((2.9 + hx * .3, 3.7 + b + rear * .8, 0), (2.8, 2.8, 4.5), 'body', paint=[gold_edge])
    C = V(5.4 + hx, 2.6 + b + rear * 1.6, 0); head = m.ell(C, (1.9, 1.1, 2.6), 'acc')
    for k in range(4): m.limb(C + V(1.4, 0, (k - 1.5) * 1.1), C + V(2.6, -.1, (k - 1.5) * 1.3), .5, .2, 'acc', head)    # the toothed shovel
    for z in (-1, 1):
        m.eye(*m.on(C, (1.9, 1.1, 2.6), (.3, .6, z * .8)), .42, 'dot')
        an = m.limb(C + V(.6, .6, z * 1.9), C + V(1.6, 1.4, z * 3.2), .2, .16, 'pat', head); m.ell(C + V(1.8, 1.5, z * 3.5), (.6, .3, .5), 'pat', part=an)
        for i, (ax, dx, wd) in enumerate(((3.8, 2.6, 1.0), (2.6, -.6, .5), (1.6, -4.2, .5))):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.0, .8)
            a_ = V(ax + hx * .3, 2.2 + b, z * 3.4); f = V(ax + dx + sx, sy, z * (5.6 + (i == 1) * .7)); k = lerp(a_, f, .5) + V(0, 1.5, z * .8)
            lg = m.chain([a_, k, f], [.6, .42 * (1 + wd * .8), .26], 'belly' if i else 'acc')
            if i == 0:
                for t in (.35, .6, .85): q = lerp(k, f, t); m.limb(q, q + V(.5, -.2, z * .9), .34, .08, 'acc', lg)        # the digging teeth of the front leg
    crest(m, p, [(-4.4, 6.6 + b, 0), (-1.6, 7.0 + b, 0)], .7)


@creature('candle_wisp')
def candle_wisp(m, p):
    """CANDLE WISP - a candle that never went out, and woke up.
    Reference: a stub of a fat wax candle, floating upright a little way off the ground. The wax is pale, with thick drips
    run down its sides and hardened; the longest drips hang below its base in a ragged fringe that tapers to a point, like a
    tail. A face on the side of the candle: two small dark eyes and a little mouth. On top, a short black wick, and standing
    on the wick a tall FLAME, bigger than the candle, teardrop-shaped, orange outside and pale gold at the heart, that leans
    and flickers. One candle, one flame."""
    fl = math.sin(p.t * TAU) if p.t is not None else .2; y0 = 4.6 + fl * .5; hx = p.lunge * 1.8 - (.8 if p.hurt else 0); lean = fl * .8 - p.lunge * 1.4
    C = V(hx, y0 + 2.6, 0); wax = m.limb(C + V(0, -2.4, 0), C + V(0, 2.4, 0), 3.0, 2.9, 'belly', paint=marks(p, every=2.4))
    m.ell(C + V(0, 2.6, 0), (3.2, .9, 3.2), 'feat', part=wax)                                                      # the melted rim
    for k in range(7):
        a = 1.0 + k * (TAU - 2.0) / 6; L = 2.0 + (k * 37 % 5) * .7; top = C + V(math.cos(a) * 2.8, 2.4, math.sin(a) * 2.8); m.limb(top, top + V(0, -L, 0), .8, .55, 'feat', wax); m.ball(top + V(0, -L, 0), .75, 'feat', part=wax)      # a drip down the side
    m.chain([C + V(0, -2.2, 0), C + V(-.4 - hx * .3, -4.4, 0), C + V(-1.2 - hx * .5, -6.2, 0)], [2.4, 1.5, .3], 'belly', part=wax)      # the fringe below, tapering to a tail
    for z in (-1, 1): m.eye(*m.on(C, (3.0, 3.0, 3.0), (.94, .1, z * .34)), .6, 'big')
    a_, na = m.on(C, (3.0, 3.0, 3.0), (1, -.2, .12)); c_, _ = m.on(C, (3.0, 3.0, 3.0), (1, -.2, -.12)); m.line(a_, c_, na)
    W = C + V(0, 3.2, 0); wk = m.limb(W, W + V(.2, 1.6, 0), .34, .3, '#2a2420', wax)
    F = W + V(.2, 3.6, 0); flame = m.chain([W + V(.2, 1.6, 0), F, F + V(-lean * .6, 3.2, 0), F + V(-lean * 1.6, 6.2, 0)], [1.0, 2.7, 1.9, .2], 'pat', part=wk)
    m.chain([F + V(.5, -.6, 0), F + V(.5 - lean * .4, 1.4, 0), F + V(.4 - lean * .9, 3.2, 0)], [1.5, 1.4, .3], 'body', part=flame); m.ball(F + V(.9, -.4, 0), 1.0, 'acc', part=flame)      # the bright heart of the flame
    crest(m, p, [C + V(-2.2, 2.6, 0)], .6)


@creature('mimic')
def mimic(m, p):
    """HOARD MIMIC - a treasure chest that is not one.
    Reference: an iron-bound wooden chest: a long box with a rounded lid hinged along the back edge, gold bands across it and
    a gold lock plate on the front. The lid stands open like an upper jaw. Along the front rim of the box and the front rim of
    the lid, a row of pale pointed TEETH, the two rows facing each other. The inside is dark. Out of it lolls ONE long pink
    TONGUE, rooted deep inside, hanging over the front rim. Two round yellow EYES glow in the dark at the back of the mouth.
    It has no legs: it hops. When it bites the lid slams down. One tongue, two eyes."""
    sq = math.sin(p.t * TAU) if p.t is not None else 0.0; hop = max(0.0, -sq) * 2.4; st = p.lunge; b = p.bob * .3
    op = 38 + (sq * 8 if p.t is not None else p.breath * 4) - max(0.0, st) * 34 + max(0.0, -st) * 22 + (14 if p.hurt else 0); hx = max(0.0, st) * 2.6
    bands = where(lambda Q, N: (np.abs(np.abs(Q[:, 2]) - 3.4) < .55), 'acc')
    base = m.box((hx, 3.2 + hop, 0), (4.6, 3.2, 5.8), 'body', paint=[bands] + marks(p, every=3.4)); m.box((hx, 6.1 + hop, 0), (4.0, .4, 5.2), 'belly', part=base)      # the box, and the dark inside
    m.box((hx + 4.7, 3.4 + hop, 0), (.3, 1.3, 1.1), 'acc', part=base); m.dot((hx + 5.02, 3.2 + hop, 0), (1, 0, 0), '#3a2410', .45)      # the lock plate
    hinge = V(hx - 4.6, 6.4 + hop, 0); R = euler(0, op, 0)
    lid = m.box(hinge + R @ V(4.6, 1.3, 0), (4.6, 1.3, 5.8), 'body', R, part=base, paint=[bands]); m.ell(hinge + R @ V(4.6, 2.4, 0), (4.6, 1.6, 5.8), 'body', R, part=lid, paint=[bands]); m.box(hinge + R @ V(4.6, -.1, 0), (4.0, .3, 5.2), 'belly', R, part=lid)      # the lid: a jaw on its hinge
    m.box(hinge + V(.2, .6, 0), (.6, 1.6 + op * .03, 5.0), 'belly', part=base)                                      # the back of the throat, joining box and lid
    for k in range(7):
        zz = (k - 3) * 1.5; m.limb((hx + 4.3, 6.2 + hop, zz), (hx + 4.4, 7.9 + hop, zz), .62, .1, '#f4ecd8', base)       # lower teeth
        m.limb(hinge + R @ V(8.9, -.2, zz + .75 if k < 6 else zz - .75), hinge + R @ V(9.0, -1.9, zz + .75 if k < 6 else zz - .75), .62, .1, '#f4ecd8', lid)      # upper teeth
    for z in (-1, 1): e = hinge + V(1.2, 1.2 + op * .02, z * 2.0); m.dot(e, (1, .2, 0), '#ffd75e', .8); m.dot(e + V(.02, 0, 0), (1, .2, 0), '#2a1810', .3)      # eyes in the dark
    lol = math.sin(p.t * TAU + 1) * .8 if p.t is not None else 0.0
    m.chain([V(hx - 2.6, 6.2 + hop, .8), V(hx + 2.6, 7.4 + hop, 1.0), V(hx + 5.6, 6.6 + hop, 1.2 + lol), V(hx + 6.8 + max(0.0, st) * 2.0, 3.6 + hop, 1.3 + lol), V(hx + 7.8 + max(0.0, st) * 3.0, 2.2 + hop, 1.2 + lol)], [1.5, 1.5, 1.4, 1.2, .7], '#e0607a', part=base)      # the tongue
    crest(m, p, [hinge + R @ V(3.0, 4.0, 0), hinge + R @ V(6.0, 4.0, 0)], .9)


@creature('gargoyle')
def gargoyle(m, p):
    """LEDGE GARGOYLE - a carved stone gargoyle, crouching.
    Reference: it squats like a watching cat-demon. TWO thick hind legs folded under it, knees forward and high, on big clawed
    feet. A hunched, muscular body leaning forward. TWO long arms reaching down in front so the clawed hands rest on the
    ground between the feet. A heavy head thrust forward on a thick neck: a short muzzle with a wide mouth and two fangs
    pointing UP from the lower jaw, a heavy brow, glowing yellow eyes, two pointed ears, and TWO horns that curve back.
    TWO bat WINGS rooted on the shoulder blades: each rises up and back to a wrist, with three fingers running down and back
    from the wrist and stone membrane between them. A long TAIL curling round to the side, ending in a spade. Grey stone,
    paler on the chest. Two arms, two legs, two wings, two horns, one tail."""
    b = p.bob * .5; lp = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); up = lp * 2.4; fl = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.1, front=11.0)] + marks(p, every=3.0)
    body = m.ell((hx * .3, 11.0 + b + up, 0), (4.6, 5.4, 4.2), 'body', euler(0, -24, 0), paint=P); m.ell((-1.6 + hx * .2, 7.4 + b + up * .6, 0), (4.0, 3.6, 4.2), 'body', part=body)
    tp = [V(-4.6, 5.6 + b, 0), V(-8.6, 3.0, 1.6), V(-10.4, 2.0, 5.0), V(-8.4, 1.8, 8.0), V(-5.4, 2.2, 8.8)]
    tail = m.chain(tp, [1.6, 1.25, .95, .7, .5], 'body', part=body); wing(m, tp[-1], tp[-1] + V(3.4, .6, -.4), 3.0, 'feat', face=(0, 1, 0), thick=.45, part=tail)      # the tail, and its spade
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.6, 1.3); f = V(1.4 + sx, sy, z * 3.9); hip = V(-2.2, 7.4 + b + up * .5, z * 3.2); knee = V(2.6 + sx * .5, 8.2 + b + up * .8 + sy * .4, z * 4.6)
        leg = m.chain([hip, knee, f + V(-1.2, 1.6, 0)], [2.4, 1.7, 1.2], 'body'); m.ell(f + V(.6, .8, 0), (2.5, .9, 1.7), 'body', part=leg)
        for k in (-1, 0, 1): m.limb(f + V(2.4, .7, k * .9), f + V(3.9, .2, k * 1.2), .5, .1, 'acc', leg)
        S = V(2.6 + hx * .5, 14.0 + b + up, z * 3.9); hand = V(5.0 + hx + lp * 3.4, .9 + lp * 8.0 + (0 if z > 0 else 0), z * 1.9); el = lerp(S, hand, .5) + V(-1.6, .4, z * 1.6)
        arm = m.chain([S, el, hand], [1.8, 1.35, 1.2], 'body')
        for k in (-1, 0, 1): m.limb(hand, hand + V(1.7, -.5 + lp * .6, k * .8), .46, .1, 'acc', arm)
        B = V(-1.8 + hx * .2, 15.0 + b + up, z * 2.2); El = B + V(-2.6, 5.6 + fl * 1.2 + lp * 2.0, z * (2.8 + lp * 2.0)); Wr = El + V(-3.4, 4.6 + fl * 1.4 + lp * 1.4, z * (3.2 + lp * 3.0))
        w = m.chain([B, El, Wr], [1.2, .85, .7], 'body', part=body)                                                  # wing: rooted on the shoulder blade, up and back to the wrist
        tips = [Wr + V(-5.4, -3.0, z * 2.4), Wr + V(-4.6, -8.2, z * 1.2), El + V(-3.6, -7.4, z * -.4)]
        for i, t_ in enumerate(tips): m.limb(Wr if i < 2 else El, t_, .5, .14, 'body', w); wing(m, Wr if i < 2 else El, t_ + V(.6, .6, 0), 5.6, 'feat', face=(.5, 0, z), thick=.34, part=w)      # a finger, and the membrane it carries
    H = V(6.4 + hx, 17.0 + b + up * 1.2, 0); HR = (3.2, 2.9, 3.0)
    m.limb((2.6 + hx * .5, 14.6 + b + up, 0), H + V(-1.6, -.6, 0), 3.2, 2.7, 'body', part=body)
    head = m.ell(H, HR, 'body'); mz = m.ell(H + V(2.6, -1.0, 0), (2.1, 1.6, 2.3), 'body', part=head); jaw = m.ell(H + V(2.2, -2.2 - lp * .8, 0), (2.2, 1.0, 2.2), 'belly', part=head)
    hs = p.horn
    for z in (-1, 1):
        m.limb(H + V(3.4, -2.0 - lp * .8, z * 1.3), H + V(3.6, -.2 - lp * .4, z * 1.4), .44, .08, 'acc', jaw)             # fang, up from the lower jaw
        m.limb(H + V(1.6, 1.5, z * .6), H + V(.4, 1.9, z * 2.4), .7, .5, 'feat', head)                                # the brow
        q, n = m.on(H, HR, (.78, .16, z * .56)); m.dot(q, n, '#22242a', .8); m.dot(q, n, m.pal.get('eye') or '#ffd75e', .46)
        m.limb(H + V(-1.2, 1.2, z * 2.6), H + V(-2.6, 2.6, z * 4.6), 1.0, .15, 'body', head)                           # ear
        m.chain([H + V(-.2, 2.4, z * 1.5), H + V(-1.4, 4.4 * hs + 1.0, z * 2.0), H + V(-3.6, 5.6 * hs + 1.0, z * 2.2)], [.85, .62, .14], 'acc', part=head)      # horn, curving back
    crest(m, p, [(-2.8 + hx * .2, 15.6 + b + up, 0), (-4.0 + hx * .2, 12.4 + b + up, 0)], .9)


@creature('archive_serpent')
def archive_serpent(m, p):
    """ARCHIVE SERPENT - a spectacled cobra, keeper of a drowned library.
    Reference: no limbs at all. The hind two-thirds of the body lie in a coil on the ground; the front third stands straight
    up out of the coil. Below the head the neck spreads sideways into a flat HOOD, wide as a hand and thin, like a leaf; on
    the BACK of the hood, the cobra's mark: two gold rings joined by a bar, like a pair of spectacles. A small head at the
    top of the hood, level, with eyes on the sides, two white fangs and a forked tongue. Gold rings round the body at
    intervals. Deep violet, with a pale belly that shows up the front of the raised neck and hood. No legs."""
    sway = math.sin(p.t * TAU) * 1.0 if p.t is not None else 0.0; b = p.bob * .5; st = p.lunge; so = max(0.0, st)
    P = [belly(below=-.35), stripes('pat', every=3.4, width=.5, top=-1.0)] + marks(p, every=2.6)
    pts = []; rr = []
    for i in range(22):
        u = i / 21.0; a = math.radians(210 + u * 560); R = 7.4 - u * 3.8; pts.append(V(-2.2 + math.cos(a) * R, 1.8 + u * 1.5, math.sin(a) * R * .8)); rr.append(.4 + min(1.0, u * 3.2) * 1.5)
    body = m.chain(pts, rr, 'body', paint=P)
    top = V(1.6 + so * 5.0 + sway * .3, 17.0 + b - so * 4.0, sway)
    neck = [pts[-1], V(-1.6, 6.6, sway * .2), V(-.6 + so * 1.4, 11.6 + b, sway * .6), top]
    front = where(lambda Q, N: N[:, 0] > .35, 'belly')
    m.chain(neck, [1.9, 1.8, 1.7, 1.5], 'body', part=body, paint=[front] + P[1:])
    Hd = lerp(neck[2], top, .55); hood_r = (1.0, 4.0, 4.6 + so * .6)
    spec = where(lambda Q, N: (N[:, 0] < -.3) & ((np.abs(np.hypot(np.abs(Q[:, 2] - Hd[2]) - 1.9, Q[:, 1] - Hd[1] - .4) - 1.15) < .32) | ((np.abs(Q[:, 2] - Hd[2]) < .8) & (np.abs(Q[:, 1] - Hd[1] - .4) < .3))), 'pat')
    m.ell(Hd, hood_r, 'body', euler(0, -8 - so * 20, 0), part=body, paint=[front, spec])                              # the hood
    H = top + V(1.6, .6, 0); HR = (2.5, 1.5, 1.9); head = m.ell(H, HR, 'body', paint=[belly(below=-.3)])
    for z in (-1, 1):
        m.eye(*m.on(H, HR, (.45, .3, z)), .46, 'slit'); m.limb(H + V(1.9, -.9, z * .6), H + V(2.0, -2.1 - so * .5, z * .6), .26, .05, 'acc', head)      # fang
    m.line(H + V(2.4, -.35, .4), H + V(.3, -.6, 1.5), (.2, -.4, 1)); m.line(H + V(2.4, -.35, -.4), H + V(.3, -.6, -1.5), (.2, -.4, -1))
    if p.lod or st > .3:
        tg = m.limb(H + V(2.4, -.4, 0), H + V(3.9, -.7, 0), .16, .12, '#e05070'); m.limb(H + V(3.9, -.7, 0), H + V(4.6, -.5, .4), .12, .05, '#e05070', tg); m.limb(H + V(3.9, -.7, 0), H + V(4.6, -.9, -.4), .12, .05, '#e05070', tg)
    crest(m, p, [neck[2] + V(-1.6, 0, 0), neck[1] + V(-1.7, 0, 0)], .6)
