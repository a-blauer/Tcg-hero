"""The bosses: one of each, and nothing else like them."""
import math
from sculpt import *
from . import creature


@creature('boss_broodmother')
def boss_broodmother(m, p):
    """THE BROODMOTHER - a spider the size of a cart.
    Reference: a spider, so TWO body parts: a front part (head and chest in one) that carries the eyes, the fangs, the two
    feelers and ALL eight legs; and behind it, joined by a narrow waist, a huge swollen ABDOMEN, far bigger than the front
    part, high and round, ending in a blunt point with the spinnerets. EIGHT legs, four each side, long and jointed: each
    rises steeply to a knee well above the body, then drops to a clawed tip; the front pair reaches forward, the hind pair
    back; pale bands at the joints. EIGHT eyes on the front of the head in two rows: two big ones in the middle, glowing red,
    and three small ones outside each. Two heavy FANGS hanging down below the eyes, pale, curved inward. Two short FEELERS
    (not legs) beside the fangs. On the abdomen: a red hourglass mark on top, pale chevrons down its sides, and coarse
    bristles. Slung under the back of the abdomen, held by the spinnerets: a round pale EGG SAC. Eight legs, two feelers,
    eight eyes, two fangs."""
    b = p.bob * .6 + .8; hx = p.lunge * 3.0 - (1.4 if p.hurt else 0); lp = max(0.0, p.lunge); eye = m.pal.get('eye') or '#ff6a6a'
    A = V(-9.0, 12.6 + b, 0); AR = (9.6, 8.2, 8.8)
    hour = where(lambda Q, N: (N[:, 1] > .55) & (np.abs(Q[:, 2]) < .6 + np.abs(Q[:, 0] - A[0] - 1.0) * .62) & (np.abs(Q[:, 0] - A[0] - 1.0) < 3.4), 'feat')
    chev = where(lambda Q, N: (np.abs(N[:, 2]) > .45) & (np.mod(Q[:, 0] + np.abs(Q[:, 1] - A[1]) * .8 + 40, 3.6) < .8) & (N[:, 1] > -.5), 'belly')
    ab = m.ell(A, AR, 'body', euler(0, -12, 0), paint=[where(lambda Q, N: N[:, 1] < -.6, 'belly'), chev, hour] + marks(p, every=3.4))
    for i in range(9):                                                                                           # bristles along the top of the abdomen
        u = i / 8.0; q, n = m.on(A, AR, (math.cos(1.0 + u * 1.9), .86, (i % 3 - 1) * .34), euler(0, -12, 0)); m.limb(q - n * .3, q + n * 1.9 + V(-.6, 0, 0), .42, .06, 'pat', ab)
    sp = m.limb(A + V(-7.8, -3.0, 0), A + V(-10.6, -5.0, 0), 2.6, 1.3, 'body', ab)                                  # the spinnerets
    sac = m.ell(A + V(-9.6, -7.4, 0), (4.6, 4.2, 4.4), 'acc', part=sp, paint=[where(lambda Q, N: np.mod(Q[:, 0] * 1.3 + Q[:, 1] * .9 + Q[:, 2] * .7 + 40, 2.2) < .3, 'belly')])      # the egg sac
    for k in range(3): m.limb(A + V(-8.6, -4.0, (k - 1) * 1.4), A + V(-9.0 - k * .4, -6.4, (k - 1) * 2.4), .34, .3, 'acc', sp)      # the threads that hold it
    C = V(4.6 + hx, 9.6 + b + lp * 1.2, 0); CR = (5.6, 4.0, 5.0); ct = m.ell(C, CR, 'body', euler(0, 8, 0), paint=[where(lambda Q, N: N[:, 1] < -.5, 'belly')])
    m.limb(A + V(8.2, -2.2, 0), C + V(-4.4, .2, 0), 2.6, 2.4, 'body', ab)                                          # the waist
    for z in (-1, 1):
        q, n = m.on(C, CR, (.93, .3, z * .22), euler(0, 8, 0)); m.dot(q, n, '#1a1220', 1.35); m.dot(q, n, eye, .95); m.dot(q + V(0, .3, 0), n, '#fff0f0', .26)      # the two great eyes
        for (ey, ez, r_) in ((.5, .46, .5), (.3, .62, .42), (.56, .2, .36)): q, n = m.on(C, CR, (.9, ey, z * ez), euler(0, 8, 0)); m.dot(q, n, eye, r_)      # three small ones each side
        ch = m.limb(C + V(4.6, -.6, z * 1.5), C + V(5.8, -3.0, z * 1.7), 1.5, 1.2, 'body', ct); m.chain([C + V(5.8, -3.0, z * 1.7), C + V(6.2, -5.4 - lp * .6, z * 1.3), C + V(5.6, -7.2 - lp * .8, z * .5)], [1.0, .7, .12], 'acc', part=ch)      # jaw base, and the fang
        m.chain([C + V(4.0, -1.2, z * 3.0), C + V(7.0, -.6, z * 3.8), C + V(8.6, -3.4, z * 3.2)], [.9, .75, .5], 'body', part=ct)      # feeler
        for i, (ax, dx, kz) in enumerate(((3.4, 11.0, 5.0), (1.4, 4.6, 8.4), (-.8, -3.6, 8.6), (-2.8, -11.4, 5.6))):   # four legs a side, all from the front part
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 2.2, 1.8)
            a_ = C + V(ax, -.4, z * 4.0); f = V(4.6 + ax + dx + sx - hx * .5 + (lp * 3.0 if i == 0 else 0), sy + (lp * 7.0 if i == 0 else 0), z * (12.0 + (i in (1, 2)) * 3.4))
            k = lerp(a_, f, .42) + V(0, 14.0 + lp * 1.4 - (i in (1, 2)) * 1.0, z * kz * .3); k2 = lerp(k, f, .5) + V(0, 1.6, z * .8)
            band = where(lambda Q, N, kk=k, ff=f: (np.abs(np.linalg.norm(Q - kk, axis=1) - .4) < 1.3) | (np.linalg.norm(Q - ff, axis=1) < 3.2), 'belly')
            lg = m.chain([a_, k, k2, f], [1.5, 1.25, 1.0, .3], 'body', paint=[band])
    crest(m, p, [A + V(-3.0, 8.0, 0), A + V(1.6, 8.0, 0), A + V(5.0, 6.4, 0)], 1.4)


@creature('boss_king_slime')
def boss_king_slime(m, p):
    """THE SLIME KING - a slime as big as a room, with a crown.
    Reference: one vast soft dome, wider than tall, that bulges and spreads into fat lobes where it meets the floor. No limbs.
    Two large eyes on its FRONT, set wide, heavy-lidded; a very wide, pleased mouth below them. Inside it, low down, a darker
    core; and a scatter of big slow bubbles under the skin. On the very top of its head, sunk a little into the slime and
    tipped to one side, a gold CROWN: a band, five tall points, a jewel on each point and a row of jewels round the band.
    Smaller blobs of itself drip from its sides, joined to it. It keeps its volume: when it flattens it spreads. It never leaves the ground."""
    sq = (math.sin(p.t * TAU) * .12 if p.t is not None else .03 * p.breath) + (.2 * abs(p.lunge) if p.lunge < 0 else -.3 * p.lunge)
    rx, ry = 17.0 * (1 + sq), 13.0 * (1 - sq * 1.2); hop = 0.0; hx = max(0.0, p.lunge) * 2.0                                # too big to hop: it rolls forward in a wave
    C = V(hx, ry * .6, 0); R = (rx, ry, rx * .92); m.floor = 0.0
    core = where(lambda Q, N: ((Q[:, 0] - hx + 3.0) / 6.4) ** 2 + ((Q[:, 1] - hop - ry * .46) / 4.6) ** 2 < 1.0, 'belly')
    body = m.ell(C, R, 'body', paint=[core] + marks(p, every=5.0, x0=-8, x1=8))
    for (dx, dy, dz, r_) in ((.5, .62, .5, 2.2), (-.3, .8, -.5, 1.7), (.75, .5, -.35, 1.5), (-.7, .55, .3, 1.9), (.1, .9, .2, 1.3)): q, n = m.on(C, R, unit(V(dx, dy, dz))); m.ball(q - n * r_ * .45, r_, 'body', part=body)      # slow bubbles under the skin
    for k in range(11):                                                                                          # the lobes where it meets the floor
        a = k * TAU / 11 + .2; r_ = 3.6 + (k * 7 % 4) * .8; m.ell((hx + math.cos(a) * rx * .9, r_ * .66 + hop, math.sin(a) * rx * .84), (r_ * 1.2, r_ * .62, r_ * 1.1), 'body', part=body)
    for (dx, dy, dz, r_) in ((-9.0, .5, 11.0, 3.0), (6.0, .42, 13.0, 2.4), (-12.0, .7, -8.0, 2.6)): q, n = m.on(C, R, unit(V(dx, dy * 20, dz))); m.ell(q - n * .6 + V(0, -r_ * .6, 0), (r_, r_ * 1.5, r_), 'body', part=body)      # drips, still joined
    for z in (-1, 1):
        q, n = m.on(C, R, (1, .2, z * .62)); m.eye(q, n, 3.3, 'big'); m.line(q + V(0, 3.2, z * 2.6), q + V(.4, 2.4, z * -2.4), n, '#1e5a58', 3)      # eye, under a heavy lid
    mp = [m.on(C, R, (1, -.2 - .13 * (1 - (i / 4.0 - 1) ** 2), (i / 4.0 - 1) * .5))[0] for i in range(9)]
    for i in range(8): m.line(mp[i], mp[i + 1], (1, -.2, 0), '#0e3a3c', 4)                                          # the wide mouth
    T = C + V(-1.0, ry * .99, 0); tilt = euler(10, 8, 0); ring = [T + tilt @ V(math.cos(k * TAU / 14) * 5.6, 0, math.sin(k * TAU / 14) * 5.6) for k in range(14)]
    band = m.limb(ring[0], ring[1], 1.8, 1.8, 'feat', body)
    for k in range(1, 14): m.limb(ring[k], ring[(k + 1) % 14], 1.8, 1.8, 'feat', band)                              # the band of the crown, all the way round
    for k in range(14):
        if k % 3 == 0: m.ball(ring[k] + (ring[k] - T) * .2, .8, '#e04a5a' if k % 2 else '#6ac0ff', part=band)         # jewels round the band
    for k in range(5):
        a = k * TAU / 5 + .3; base = T + tilt @ V(math.cos(a) * 5.6, .8, math.sin(a) * 5.6); tip = T + tilt @ V(math.cos(a) * 6.6, 7.4, math.sin(a) * 6.6)
        m.limb(base, tip, 1.8, .3, 'feat', band); m.ball(tip, .95, '#e04a5a' if k % 2 else '#6ac0ff', part=band)                                # a point, and its jewel
    crest(m, p, [(C[0] - 9.0, C[1] + ry * .74, 0), (C[0] + 8.0, C[1] + ry * .78, 0)], 1.6)


@creature('boss_iron_warden')
def boss_iron_warden(m, p):
    """THE IRON WARDEN - a jailer built of iron, with the cell inside it.
    Reference: a giant of black iron plate, riveted, far broader than a man. TWO short thick legs like bollards on wide flat
    feet. A body like a boiler: and the front of the boiler is cut away and BARRED, seven upright bars, with a blue light
    burning behind them; a heavy square PADLOCK hangs on the middle of the bars. Huge round shoulders. TWO long arms, each
    an upper drum, an elbow joint, a thicker forearm drum, and a fist like an anvil; a broken length of CHAIN hangs from each
    wrist, link joined to link. The head is small and sunk between the shoulders: a flat-topped helm like a bucket with a
    single glowing slit across it. A ring of KEYS hangs at its hip. Rust at the joints. Two arms, two legs, one lock."""
    b = p.bob * .6; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.8 - (1.0 if p.hurt else 0); glow = m.pal['belly']
    riv = spots('#8892a0', every=3.4, size=.15, top=-1.0, seed=3); rust = spots('#7a5640', every=4.6, size=.3, top=-1.0, seed=8)
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 2.2, 1.5); f = V(.4 + sx, sy, z * 5.4)
        leg = m.limb((0, 12.0 + b, z * 5.0), f + V(0, 2.6, 0), 3.9, 3.6, 'body', paint=[riv, rust]); m.ell(lerp(V(0, 12.0 + b, z * 5.0), f, .5) + V(.8, .6, 0), (3.2, 1.6, 3.9), 'pat', part=leg)
        m.ell(f + V(1.2, 1.5, 0), (5.4, 1.6, 4.4), 'pat', part=leg)                                                # the foot
    hips = m.ell((hx * .2, 13.6 + b, 0), (6.6, 3.4, 9.0), 'pat')
    T = V(.6 + hx * .5, 24.0 + b, 0); TR = (8.4, 10.2, 10.0)
    cell = where(lambda Q, N: (N[:, 0] > .42) & (np.abs(Q[:, 1] - T[1] + .4) < 5.6) & (np.abs(Q[:, 2]) < 6.4), glow)
    bars = where(lambda Q, N: (N[:, 0] > .42) & (np.abs(Q[:, 1] - T[1] + .4) < 5.6) & (np.abs(Q[:, 2]) < 6.4) & (np.mod(Q[:, 2] + 6.4 + .55, 2.13) < .85), 'pat')
    frame = where(lambda Q, N: (N[:, 0] > .38) & (np.abs(Q[:, 1] - T[1] + .4) < 6.6) & (np.abs(Q[:, 2]) < 7.4) & ((np.abs(Q[:, 1] - T[1] + .4) > 5.6) | (np.abs(Q[:, 2]) > 6.4)), 'acc')
    chest = m.ell(T, TR, 'body', paint=[riv, rust, frame, cell, bars] + marks(p, every=5.0))
    m.ell(T + V(0, 9.0, 0), (6.4, 2.4, 8.4), 'pat', part=chest); m.ell(T + V(0, -8.6, 0), (7.0, 2.4, 8.6), 'pat', part=chest)      # the boiler's top and bottom hoops
    lk = m.box(T + V(8.3, -1.4, 0), (.9, 1.8, 1.7), 'acc', part=chest); m.chain([T + V(8.4, .2, -1.0), T + V(8.6, 2.0, -.9), T + V(8.6, 2.0, .9), T + V(8.4, .2, 1.0)], [.42, .42, .42, .42], 'acc', part=lk); m.dot(T + V(9.22, -1.6, 0), (1, 0, 0), '#1a1e26', .5)      # the padlock: body, shackle, keyhole
    kr = m.chain([T + V(4.0, -9.6, 9.0), T + V(4.4, -11.4, 9.8), T + V(4.0, -13.0, 9.6)], [.4, .4, .4], 'acc', part=hips)
    for k in (-1, 0, 1): ky = m.limb(T + V(4.0, -13.0, 9.6), T + V(4.0 + k * 1.3, -16.4, 9.9), .42, .36, 'acc', kr); m.box(T + V(4.3 + k * 1.3, -16.2, 9.9), (.7, .5, .3), 'acc', part=ky)      # the keys on their ring
    for z in (-1, 1):
        S = T + V(0, 6.4, z * 10.8); sh = m.ell(S, (5.0, 4.8, 4.6), 'body', part=chest, paint=[riv, rust])
        ang = math.radians((sw * 12 * z) + (z > 0) * (slam * 100 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * (1.6 + q * .05))
        arm = m.limb(d(2.0), d(8.6), 3.0, 2.8, 'body', sh, paint=[riv]); m.ball(d(9.6), 3.2, 'pat', part=arm); m.limb(d(10.2), d(17.4), 3.4, 3.9, 'body', arm, paint=[riv, rust])
        m.limb(d(17.0), d(18.0), 4.1, 4.1, 'pat', arm); fist = m.box(d(21.4), (3.6, 3.2, 3.8), 'pat', euler(0, math.degrees(ang), 0), part=arm)      # the wrist band, and the fist
        q0 = d(17.6) + V(-3.4, 0, z * 1.6)
        for k in range(5): m.ell(q0 + V(-.3 * k, -1.2 - k * 2.0, z * .2 * k), (.8, 1.35, .55) if k % 2 == 0 else (.55, 1.35, .8), '#8892a0', part=arm)      # the broken chain, link in link
    H = T + V(1.0 + hx * .3, 12.4, 0); helm = m.limb(H + V(0, -3.4, 0), H + V(0, 3.0, 0), 4.2, 4.0, 'body', chest, paint=[riv, where(lambda Q, N: (N[:, 0] > .25) & (np.abs(Q[:, 1] - H[1] - .4) < .7), glow)])
    m.ell(H + V(0, 3.2, 0), (4.4, 1.0, 4.4), 'pat', part=helm)
    m.line(T + V(7.9, 7.2, -5.0), T + V(8.25, 6.0, -2.0), (1, 0, 0), w=2)
    crest(m, p, [T + V(-6.6, 6.4, 0), T + V(-7.9, 1.0, 0), T + V(-7.2, -4.4, 0)], 1.6)


@creature('boss_wyrm')
def boss_wyrm(m, p):
    """THE DEEP WYRM - a limbless dragon out of the bottom of the world.
    Reference: no legs and no wings: a serpent on the scale of a ship. The hind part lies in great coils on the ground, the
    tail's end tapering to a spear-point blade. The front rises out of the coils in a tall S and carries the head high and
    forward. Along the whole of the spine, a row of tall back-swept SPINES joined by a web of skin, glowing orange. The
    underside, from throat to tail, is a ladder of broad pale belly-plates. The head is a dragon's: long heavy jaws full of
    teeth, the lower jaw hinged; a ridge of bone over each eye; TWO long horns sweeping back from the crown, and two smaller
    ones below them; a pair of long trailing BARBELS from the upper lip. Glowing cracks run across the dark red hide like
    cooling lava, and fire shows in its throat when the jaws open. Two eyes, four horns, two barbels, no limbs."""
    sway = math.sin(p.t * TAU) * 1.4 if p.t is not None else 0.0; b = p.bob * .8; st = p.lunge; so = max(0.0, st)
    cracks = where(lambda Q, N: (np.mod(Q[:, 0] * .55 + np.sin(Q[:, 1] * .9 + Q[:, 2] * .7) * 1.1 + 40, 3.4) < .3) & (N[:, 1] > -.3), 'feat')
    plates = where(lambda Q, N: (N[:, 1] < -.35) & (np.mod(Q[:, 0] * .8 + Q[:, 2] * .5 + 40, 2.0) > .36), 'belly')
    P = [plates, where(lambda Q, N: N[:, 1] < -.35, 'pat'), cracks] + marks(p, every=4.0)
    pts = []; rr = []
    for i in range(30):
        u = i / 29.0; a = math.radians(190 + u * 640); R = 17.0 - u * 9.0; pts.append(V(-5.0 + math.cos(a) * R, 3.6 + u * 3.6, math.sin(a) * R * .8)); rr.append(.6 + min(1.0, u * 2.6) * 3.9)
    body = m.chain(pts, rr, 'body', paint=P); wing(m, pts[1], pts[0] + unit(pts[0] - pts[2]) * 5.4, 4.4, 'acc', face=(0, 1, 0), thick=.5, part=body)      # the blade at the tail's end
    top = V(9.0 + so * 8.0 + sway * .4, 40.0 + b - so * 9.0, sway)
    neck = [pts[-1], V(-6.0, 14.0, sway * .2), V(-6.6 + so * 1.0, 24.0 + b * .5, sway * .5), V(-1.6 + so * 4.0, 33.0 + b - so * 3.0, sway * .8), top]
    front = where(lambda Q, N: (N[:, 0] > .3) & (np.mod(Q[:, 1] + 40, 2.6) > .4), 'belly')
    m.chain(neck, [4.5, 4.4, 4.1, 3.7, 3.3], 'body', part=body, paint=[front, where(lambda Q, N: N[:, 0] > .3, 'pat'), cracks] + marks(p, every=4.0))
    for i in range(1, 4):                                                                                        # the sail down the back of the raised neck
        for t in (.0, .5):
            q = lerp(neck[i], neck[i + 1], t); bk = unit(np.cross(V(0, 0, 1), neck[i + 1] - neck[i])); r_ = 4.3 - i * .25
            wing(m, q + bk * (r_ - 1.2), q + bk * (r_ + 5.6) + V(0, 2.4, 0), 4.4, 'feat', face=(0, 0, 1), thick=.4, part=body); m.limb(q + bk * (r_ - 1.0), q + bk * (r_ + 6.4) + V(0, 2.8, 0), .8, .14, 'acc', body)
    for i in (9, 13, 17, 21, 25):                                                                                # and along the coils
        q = pts[i]; out = unit(V(q[0] + 5.0, 0, q[2])); wing(m, q + V(0, rr[i] - 1.0, 0), q + V(0, rr[i] + 4.6, 0) - out * 1.0, 3.8, 'feat', face=out, thick=.4, part=body)
    H = top + V(3.4, 1.0, 0); HR = (5.4, 3.6, 4.0); head = m.ell(H, HR, 'body', paint=[cracks])
    op = euler(0, -(6 + so * 26), 0)
    sn = m.limb(H + V(2.6, .2, 0), H + V(12.6, -1.2, 0), 3.4, 2.1, 'body', part=head); jaw = m.limb(H + V(1.4, -2.6, 0), H + op @ V(11.6, -3.0, 0), 2.4, 1.3, 'pat', part=head)      # the long jaws
    m.limb(H + V(3.0, -1.6, 0), H + op @ V(8.0, -2.0, 0) + V(0, .9, 0), 1.7, 1.2, 'feat', jaw)                         # fire in the throat
    for z in (-1, 1):
        for k in range(5): u = .2 + k * .18; q = lerp(H + V(2.6, -.9, 0), H + V(12.6, -2.6, 0), u) + V(0, 0, z * (2.3 - u * 1.0)); m.limb(q, q + V(.1, -1.7, 0), .5, .08, 'acc', sn)      # upper teeth
        for k in range(4): u = .3 + k * .19; q = lerp(H + V(1.4, -1.7, 0), H + op @ V(11.6, -2.3, 0), u) + V(0, 0, z * (1.7 - u * .7)); m.limb(q, q + V(.1, 1.5, 0), .44, .08, 'acc', jaw)      # lower teeth
        m.limb(H + V(3.6, 2.2, z * 2.0), H + V(.6, 3.2, z * 3.4), 1.3, .8, 'body', head)                               # the brow ridge
        q, n = m.on(H, HR, (.6, .3, z * .78)); m.dot(q, n, '#1e0c0e', 1.25); m.dot(q, n, m.pal['feat'], .85); m.line(q + V(0, .7, 0), q + V(0, -.7, 0), n, '#1e0c0e', 2)      # the eye: a slit in fire
        m.chain([H + V(-2.6, 2.4, z * 2.4), H + V(-8.6, 5.6, z * 4.4), H + V(-14.6, 6.6, z * 5.0), H + V(-19.0, 9.4, z * 4.6)], [1.7, 1.35, .9, .16], 'acc', part=head)      # the great horn
        m.chain([H + V(-3.0, -.2, z * 3.2), H + V(-7.6, .2, z * 5.6), H + V(-11.0, 1.6, z * 6.0)], [1.2, .85, .14], 'acc', part=head)      # the lesser horn
        m.chain([H + V(11.0, -1.4, z * 1.7), H + V(13.6, -4.4, z * 3.4), H + V(11.6, -9.0, z * 4.4 + sway), H + V(8.6, -12.6, z * 4.0 + sway * 1.6)], [.6, .5, .36, .1], 'feat', part=sn)      # barbel
        m.dot(H + V(12.9, -.4, z * 1.1), (.7, .5, z * .5), '#1e0c0e', .4)
    crest(m, p, [pts[19] + V(0, 4.2, 0), pts[23] + V(0, 4.3, 0)], 1.6)


@creature('boss_lich_owl')
def boss_lich_owl(m, p):
    """THE PALE SCHOLAR - the ghost of a great owl, still teaching.
    Reference: a barn owl the height of two men, standing upright, pale as paper. A big head with no visible neck; the face
    is a white HEART-shaped disc, and in it two dark hollow eyes, each with a small cold light deep inside, and a small hooked
    beak between and below them. Round each eye, the thin rim of a pair of SPECTACLES, joined across the beak. On its head a
    scholar's square CAP, flat on top, with a tassel hanging from the middle over one side. TWO long wings, folded, hang from
    the shoulders to the ground like the sleeves of a gown, in three tiers of long ragged feathers, blue-grey, darker toward
    the tips. The left wing holds an open BOOK against its chest. The breast is white with faint bars. TWO feathered legs
    with long talons under the hem. A short tail. Two wings, two legs, one book."""
    b = p.bob * .7; hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); so = max(0.0, p.lunge); fl = math.sin(p.t * TAU) if p.t is not None else 0.0; op = so * 9.0 + max(0.0, -p.lunge) * 3.0 + fl * .5
    bars = where(lambda Q, N: (N[:, 0] > .2) & (np.mod(Q[:, 1], 2.6) < .5) & (np.abs(Q[:, 2]) < 6.0), 'feat')
    body = m.ell((0, 17.0 + b, 0), (8.0, 12.6, 8.2), 'body', euler(0, 6, 0), paint=[where(lambda Q, N: N[:, 0] > .2, 'belly'), bars] + marks(p, every=4.4))
    m.ell((-6.6, 6.0 + b, 0), (3.0, 5.2, 4.2), 'pat', euler(0, -30, 0), part=body)                                  # the short tail
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.6, 1.3); f = V(1.4 + sx, sy, z * 3.4); leg = m.limb((.6, 6.4 + b, z * 3.4), f + V(-.3, 1.4, 0), 2.2, 1.5, 'belly', body)
        for tx, tz in ((4.0, 0), (3.2, 2.2), (3.2, -2.2), (-2.4, 0)): t_ = m.limb(f + V(0, 1.0, 0), f + V(tx * .7, .5, tz * .7), .9, .6, 'acc', leg); m.limb(f + V(tx * .7, .5, tz * .7), f + V(tx, .1, tz), .6, .1, 'pat', t_)      # toe and talon
        S = V(.6 + hx * .3, 27.0 + b, z * (7.4 + op * .2)); hem = V(-3.4, 2.6 + b * .3 + op * .8, z * (8.2 + op))
        w = wing(m, S, hem, 11.0, 'feat', face=(0, 0, z), thick=1.3, belly_at=.5)                                    # wing: from the shoulder to the ground, like a sleeve
        wing(m, lerp(S, hem, .3), hem + V(-1.2, -.6, z * .3), 9.6, 'pat', face=(0, 0, z), thick=1.5, part=w, belly_at=.5); wing(m, lerp(S, hem, .62), hem + V(-2.2, -1.0, z * .5), 7.4, 'eye' if 'eye' in m.pal else 'pat', face=(0, 0, z), thick=1.7, part=w, belly_at=.5)      # two more tiers, darker
        for k in range(5): q = hem + V(3.4 - k * 2.0, 1.2, z * .4); m.limb(q, q + V(-.8, -2.6 + (k % 2) * .6, z * .2), 1.0, .1, 'pat', w)      # the ragged ends
    Bk = V(9.6 + hx * .5, 20.4 + b, 1.6); Rb = euler(0, -24, 0); nb_ = Rb @ V(0, 1, 0); fb_ = Rb @ V(1, 0, 0)
    cover = m.box(Bk, (3.6, .5, 5.2), 'pat', Rb, part=body); m.box(Bk + nb_ * .5, (3.3, .45, 4.9), 'belly', Rb, part=cover)      # the open book: cover below, pages above, tilted to be read
    for sz in (-1, 1):
        for k in range(4): q = Bk + nb_ * 1.0 + fb_ * (1.9 - k * 1.25) + V(0, 0, sz * 2.6); m.line(q + V(0, 0, -1.6), q + V(0, 0, 1.6), nb_, '#8a9ac8', 1)      # lines of writing
    m.line(Bk + nb_ * 1.0 - fb_ * 3.0, Bk + nb_ * 1.0 + fb_ * 3.0, nb_, '#5a6a98', 2)                                  # the gutter
    arm = m.chain([V(.6 + hx * .3, 26.6 + b, 7.0), V(6.0 + hx * .4, 20.6 + b, 7.6), Bk + V(-.6, -.9, 4.6)], [2.4, 2.0, 1.7], 'feat', part=body)      # the wing-hand that holds it
    H = V(1.6 + hx, 34.6 + b, 0); HR = (7.2, 6.6, 7.2); head = m.ell(H, HR, 'body')
    F = H + V(3.4, -.5, 0); FR = (4.4, 5.6, 6.3)
    heart = where(lambda Q, N: (N[:, 0] > .1), 'belly')
    face = m.ell(F, FR, 'belly', part=head, paint=[where(lambda Q, N: (N[:, 0] < .42) & (N[:, 0] > .12), 'feat')]); m.limb(H + V(5.4, 6.2, 0), F + V(4.5, 2.2, 0), 2.0, .3, 'body', face)      # the face disc with its rim, and the notch that makes it a heart
    m.limb(F + V(4.3, -.6, 0), F + V(4.6, -3.4, 0), 1.1, .2, 'acc', face)                                          # the beak
    lights = []
    for z in (-1, 1):
        q, n = m.on(F, FR, (.84, .22, z * .46)); m.dot(q, n, m.pal.get('eye') or '#2a3a6a', 2.0); m.dot(q + n * .02, n, '#10182e', 1.5); m.dot(q + n * .04, n, m.pal['acc'], .5); lights.append(q)
        for k in range(12): a0 = k * TAU / 12; a1 = (k + 1) * TAU / 12; m.line(q + n * .06 + V(0, math.sin(a0), math.cos(a0)) * 2.5, q + n * .06 + V(0, math.sin(a1), math.cos(a1)) * 2.5, n, '#c8a040', 2)      # the rim of the spectacles
    m.line(lights[0] + V(.5, .3, 2.4), lights[1] + V(.5, .3, -2.4), (1, 0, 0), '#c8a040', 2)                          # their bridge
    cap = m.limb(H + V(-.4, 5.4, 0), H + V(-.4, 7.6, 0), 4.4, 4.2, 'pat', head); bd = m.box(H + V(-.4, 8.4, 0), (6.4, .5, 6.4), 'pat', euler(0, 3, 12), part=cap)      # the cap and its board
    m.ball(H + V(-.4, 9.1, 0), .8, '#c8a040', part=bd); ts = m.chain([H + V(-.4, 9.1, 0), H + V(-2.4, 9.0, 4.0), H + V(-3.6, 8.2, 6.4), H + V(-3.8, 5.0 + fl * .4, 6.9)], [.4, .36, .34, .34], '#c8a040', part=bd); m.limb(H + V(-3.8, 5.0 + fl * .4, 6.9), H + V(-3.8, 2.6 + fl * .4, 7.0), .5, 1.0, '#c8a040', ts)      # the tassel
    crest(m, p, [(-6.4, 24.0 + b, 0), (-7.6, 18.0 + b, 0), (-7.2, 12.0 + b, 0)], 1.6)


@creature('boss_hollow_stag')
def boss_hollow_stag(m, p):
    """THE HOLLOW STAG - the forest's own hunter: a stag that is more wood than deer.
    Reference: a stag taller than a house, built of dark bark and moss. A long deep body on FOUR long legs ending in split
    hooves. Its flanks are HOLLOW: between the shoulder and the hip on each side the hide is gone and the RIBS show as dark
    bars, with a green light burning in the empty chest behind them. Heavy moss hangs from the neck in a long mane and from
    the belly in strands. A long neck held high, a long narrow head like a deer's skull, two ears, and two eyes that are
    only green lights. TWO vast antlers, one from above each eye, branching like bare oaks: each a main beam climbing up and
    out with five tines, the tips of the tines pale and glowing, and a clump of green leaves growing where each tine
    leaves the beam. A short tail. Four legs, two antlers, two ears."""
    b = p.bob * .7; ch = max(0.0, p.lunge); hx = p.lunge * 3.4 - (1.6 if p.hurt else 0); hy = -ch * 9.0 + (1.4 if p.hurt else 0); glow = m.pal.get('eye') or m.pal['acc']
    hollow = lambda Q, N: (np.abs(N[:, 2]) > .5) & (np.abs(Q[:, 0] + .6) < 6.4) & (np.abs(Q[:, 1] - 30.4 - b) < 4.6)
    ribs = where(lambda Q, N: hollow(Q, N) & (np.mod(Q[:, 0] + 20 + (Q[:, 1] - 30) * .18, 2.5) < 1.0), 'pat')
    P = [where(lambda Q, N: N[:, 1] > .7, 'feat'), where(hollow, glow), ribs] + marks(p, every=5.0)
    body = m.ell((0, 30.6 + b, 0), (15.0, 8.0, 6.8), 'body', paint=P)
    m.ell((9.6, 31.4 + b, 0), (8.0, 9.0, 7.0), 'body', part=body, paint=[where(lambda Q, N: N[:, 1] > .7, 'feat')]); m.ell((-10.4, 30.8 + b, 0), (7.6, 8.2, 6.8), 'body', part=body, paint=[where(lambda Q, N: N[:, 1] > .7, 'feat')])
    for i in range(7): x = -9.0 + i * 3.0; m.limb((x, 23.4 + b, (i % 3 - 1) * 2.0), (x - .6, 17.6 + b + (i % 2) * 1.6, (i % 3 - 1) * 2.4), 1.0, .14, 'feat', body)      # moss hanging from the belly
    m.limb((-17.0, 33.0 + b, 0), (-19.4, 30.0 + b, 0), 1.9, .6, 'body', body)
    for z in (-1, 1):
        hindleg(m, p, (-11.0, 26.6 + b, z * 4.2), (-12.6, 0, z * 4.4), 1.9, 'body', .5 if z > 0 else 0, stride=4.6, lift=3.2, foot_mat='hoof', foot_r=1.7, thigh=3.8, paint=[below_y(2.6, 'pat'), where(lambda Q, N: (Q[:, 1] > 2.6) & (Q[:, 1] < 4.0), 'acc')])
        foreleg(m, p, (10.0, 24.6 + b, z * 4.2), (10.8, 0, z * 4.4), 1.85, 'body', 0 if z > 0 else .5, stride=4.6, lift=3.2, foot_mat='hoof', foot_r=1.65, paint=[below_y(2.6, 'pat'), where(lambda Q, N: (Q[:, 1] > 2.6) & (Q[:, 1] < 4.0), 'acc')])
    H = V(22.0 + hx, 48.0 + b + hy, 0); nb = V(12.6, 34.0 + b, 0); HR = (4.4, 3.8, 3.5)
    m.limb(nb, H + V(-2.2, -2.6, 0), 6.0, 3.8, 'body', part=body)
    for t in (.1, .3, .5, .7, .9):                                                                               # the mane of moss
        q = lerp(nb, H + V(-2.2, -2.6, 0), t); m.limb(q + V(2.0, -2.6, 0), q + V(2.6, -9.4 + t * 3.0, 0), 2.6 - t, .2, 'feat', body); m.limb(q + V(1.0, -1.6, 2.4), q + V(1.4, -7.4 + t * 3.0, 3.0), 1.8 - t * .6, .16, 'feat', body); m.limb(q + V(1.0, -1.6, -2.4), q + V(1.4, -7.4 + t * 3.0, -3.0), 1.8 - t * .6, .16, 'feat', body)
    head = m.ell(H, HR, 'belly'); nose = H + V(9.0, -3.6, 0); m.limb(H + V(2.0, -.8, 0), nose, 3.0, 1.7, 'belly', part=head); m.ball(nose + V(.9, .2, 0), 1.1, 'pat', part=head)      # the long skull of a head
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-2.4, 1.2, z * 4.6), (1.5, 1.7, 3.4), 'body', euler(z * 20, 0, z * -28), part=head)
        q, n = m.on(H, HR, (.4, .3, z)); m.dot(q, n, '#141a16', 1.5); m.dot(q, n, glow, .9)
        base = H + V(-.8, 3.2, z * 1.8); A = lambda dx, dy, dz: base + V(dx, dy, z * dz) * hs
        beam = m.chain([base, A(-2.0, 5.0, 3.0), A(-4.0, 11.0, 6.6), A(-3.6, 17.0, 9.6), A(-.6, 22.0, 11.0), A(3.4, 25.0, 11.0)], [1.7, 1.5, 1.3, 1.1, .8, .3], 'pat', part=head)
        for (a0, a1) in ((A(-.8, 2.0, 1.2), A(5.0, 5.6, 2.4)), (A(-3.2, 8.4, 5.0), A(2.4, 13.0, 6.6)), (A(-4.0, 12.6, 7.4), A(-9.6, 17.0, 9.4)), (A(-3.6, 17.0, 9.6), A(-7.6, 23.6, 12.6)), (A(-.8, 21.6, 10.9), A(-1.2, 28.6, 14.0))):
            tn = m.limb(a0, a1, 1.0, .5, 'pat', beam); m.limb(lerp(a0, a1, .7), a1 + (a1 - a0) * .16, .6, .14, 'acc', tn)      # a tine, with its glowing tip
            for k in range(3): m.ell(a0 + V((k - 1) * 1.1, .9 + (k % 2) * .7, z * .6), (1.5, .9, 1.2), 'feat', euler(0, k * 30 - 30, 0), part=tn)      # leaves where it leaves the beam
    crest(m, p, [(-11, 38.6 + b, 0), (-5, 38.6 + b, 0), (1, 38.8 + b, 0), (7, 39.8 + b, 0)], 2.0)


@creature('boss_final')
def boss_final(m, p):
    """THE HOLLOW KING - the thing the relics were made to keep asleep.
    Reference: a crowned giant in ruined royal armour, with nothing inside it. Below the waist there are no legs: a long
    ROBE of dark cloth falls from the hips and spreads on the floor in a ragged hem, and he glides. Above it, a breastplate
    that has been torn OPEN down the middle: inside is empty dark, and in the dark hangs a golden light. Great layered
    PAULDRONS edged with gold. TWO long arms in plate, each ending in a gauntlet with three long claws; the right hand grips
    a tall SCEPTRE, a gold staff with a ringed head, its foot on the ground. From the shoulders a heavy CLOAK falls down
    his back to the floor. The head is an empty hood of mail under a tall gold CROWN of seven spikes, the middle one tallest;
    in the hood, where a face should be, two gold lights and nothing else. Two arms, one crown, one sceptre, no legs."""
    b = p.bob * .7; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 2.0 - (1.0 if p.hurt else 0); glow = m.pal['belly']; lp = max(0.0, slam)
    folds = where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx * .2) * 4.0 + np.sin(Q[:, 1] * .3) * .5 + 20, 1.6) < .5, 'pat')
    m.floor = 0.0
    robe = m.chain([V(hx * .1, 3.4, 0), V(hx * .2, 11.0 + b * .3, 0), V(hx * .4, 20.0 + b * .7, 0), V(hx * .5, 26.0 + b, 0)], [10.4, 8.4, 6.6, 6.2], 'body', paint=[folds] + marks(p, every=5.0))
    for k in range(12):
        a = k * TAU / 12 + sw * .06; r_ = 10.0; m.limb(V(hx * .1 + math.cos(a) * r_ * .8, 3.0, math.sin(a) * r_ * .8), V(hx * .1 + math.cos(a) * (r_ + 3.4), .3, math.sin(a) * (r_ + 3.0)), 2.6, .3, 'pat' if k % 2 else 'body', robe)      # the ragged hem on the floor
    m.ell((hx * .5, 26.6 + b, 0), (6.8, 2.0, 7.4), 'acc', part=robe)                                               # the belt
    T = V(.6 + hx * .7, 35.0 + b, 0); TR = (7.6, 9.6, 9.4)
    rent = lambda Q, N: (N[:, 0] > .3) & (np.abs(Q[:, 2]) < 3.4 - np.abs(Q[:, 1] - T[1] - .6) * .42)
    core = where(lambda Q, N: rent(Q, N) & (((Q[:, 2]) / 1.9) ** 2 + ((Q[:, 1] - T[1] - .6) / 2.6) ** 2 < 1.0), glow)
    chest = m.ell(T, TR, 'body', paint=[where(lambda Q, N: (N[:, 0] > .1) & (np.mod(Q[:, 1] + 20, 3.4) < .5), 'pat'), where(rent, '#0c0810'), core, where(lambda Q, N: (N[:, 0] > .3) & (np.abs(np.abs(Q[:, 2]) - (3.7 - np.abs(Q[:, 1] - T[1] - .6) * .42)) < .42) & (np.abs(Q[:, 1] - T[1] - .6) < 7.6), 'acc')], part=robe)
    wing(m, T + V(-5.6, 7.4, 0), V(-9.6 + hx * .2, 1.0, 0), 23.0, 'pat', face=(-1, .25, 0), thick=1.3, part=chest)      # the cloak, from the shoulders to the floor
    for z in (-1, 1):
        S = T + V(0, 6.6, z * 10.4)
        pa = m.ell(S + V(0, 1.0, z * .6), (5.6, 4.4, 5.4), 'body', part=chest, paint=[where(lambda Q, N: (N[:, 1] < -.2) & (N[:, 1] > -.55), 'acc')]); m.ell(S + V(0, 3.4, z * -.6), (4.2, 3.2, 4.2), 'body', part=pa, paint=[where(lambda Q, N: (N[:, 1] < -.1) & (N[:, 1] > -.5), 'acc')]); m.limb(S + V(0, 5.6, z * -.8), S + V(-.6, 9.6, z * 1.4), 1.5, .2, 'acc', pa)      # pauldron: two layers, a spike
        hold = z > 0 and slam <= .2
        ang = math.radians((sw * 8 * z) + (z > 0) * (slam * 120 if slam > 0 else slam * 150) + (z < 0) * (-slam * 30) + (22 if z > 0 else 8)); d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * (1.4 + q * .1))
        arm = m.limb(d(2.6), d(10.0), 2.5, 2.2, 'body', pa); m.ball(d(10.6), 2.5, 'acc', part=arm); m.limb(d(11.0), d(18.0), 2.2, 2.6, 'body', arm); g = m.ell(d(19.6), (2.7, 2.9, 2.7), 'pat', part=arm)
        for k in (-1, 0, 1): m.limb(d(20.6), d(25.4) + V(k * 1.6 * math.cos(ang), k * 1.6 * math.sin(ang), z * .8), 1.0, .16, 'acc', g)      # three long claws
        if z > 0:                                                                                                # the sceptre, in the right hand
            hp = d(19.8) + V(1.6, 0, 0); ax = V(math.sin(math.radians(slam * 60 if slam > 0 else 0)), math.cos(math.radians(slam * 60 if slam > 0 else 0)), 0); foot = hp - ax * (hp[1] - 1.0) / max(.3, ax[1]) if slam <= .2 else hp - ax * 14.0
            st = m.limb(foot, hp + ax * 20.0, .8, .8, 'acc', g); hd = hp + ax * 23.6
            ring = [hd + V(math.cos(k * TAU / 10) * 3.2, math.sin(k * TAU / 10) * 3.2, 0) for k in range(10)]
            for k in range(10): m.limb(ring[k], ring[(k + 1) % 10], .8, .8, 'acc', st)                                 # its ringed head
            m.ball(hd, 1.5, glow, part=st); m.limb(hd + V(0, -3.2, 0), hd + V(0, -1.2, 0), .6, .6, 'acc', st); m.limb(hd + V(0, 3.0, 0), hd + V(0, 6.0, 0), .9, .12, 'acc', st)
    H = T + V(1.2 + hx * .3, 13.4, 0); HR = (5.2, 5.6, 5.0); m.limb(T + V(0, 8.0, 0), H + V(-.4, -3.6, 0), 3.6, 3.4, 'pat', chest)
    hood = m.ell(H, HR, 'pat', paint=[where(lambda Q, N: (N[:, 0] > .35) & (((Q[:, 2]) / 3.4) ** 2 + ((Q[:, 1] - H[1] + .4) / 4.0) ** 2 < 1.0), '#0c0810')])      # the hood, and the dark in it
    for z in (-1, 1): q, n = m.on(H, HR, (.9, .08, z * .3)); m.dot(q, n, glow, .8); m.dot(q, n, '#fff6d0', .34)
    cr = [H + V(math.cos(k * TAU / 14) * 5.0, 4.0, math.sin(k * TAU / 14) * 4.8) for k in range(14)]
    cb = m.limb(cr[0], cr[1], 1.4, 1.4, 'acc', hood)
    for k in range(1, 14): m.limb(cr[k], cr[(k + 1) % 14], 1.4, 1.4, 'acc', cb)                                     # the band of the crown
    for k in range(7):
        a = (k - 3) * TAU / 7; hgt = 10.0 - abs(k - 3) * 1.7; base = H + V(math.cos(a) * 5.0, 4.6, math.sin(a) * 4.8); m.limb(base, base + V(math.cos(a) * 1.4, hgt * p.horn, math.sin(a) * 1.4), 1.5, .14, 'acc', cb)      # seven spikes, the middle one tallest
    crest(m, p, [T + V(-6.6, 4.0, 0), T + V(-7.4, -1.0, 0)], 1.8)
