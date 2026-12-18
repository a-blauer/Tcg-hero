# 0.92.0 (cr2): the Saltwind Coast's shell-folk: the Tide Crab (32 px), the Reef Snapper (48 px, the coast's lesser monster, an enemy:
# one row) and the Tidepool Snail (48 px).
# TIDE CRAB: a shore crab. A wide, flat, rounded shell, wider than long, pale underneath. TWO eyes on short stalks at the front edge.
#   TWO claws of one size held up in front. EIGHT walking legs, four a side, out from under the shell, each rising to a knee and coming
#   down to a pointed foot. Orange-red. It walks sideways, so it is drawn facing us (as crabs are in every top-down game): the walk is a
#   scuttle, its legs in two alternating sets; it strikes by snapping a claw out to the side it moves toward.
# REEF SNAPPER: a crab with one claw as big as itself: a wide low shell with a row of blunt spines along its front edge, eight legs, two
#   eyes on stalks, a small neat claw held close and an ENORMOUS one, as long as the shell, a club with a hooked upper finger and a
#   thick lower one, pale at the tips, carried raised and brought down like a hammer. Dark red, darker on the legs.
# TIDEPOOL SNAIL: a soft flat FOOT along the ground, longer than the shell, tapering to a point behind; at the front it rises into a head
#   with TWO long eye-stalks (an eye at each tip) and two short feelers below; on its back ONE spiral SHELL coiled like a whelk, a big
#   round whorl with the smaller whorls at the centre of the spiral on its side, the opening down and forward; the shell banded teal.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you,
# 13-14 away.
from art92_cr2_rig import *


# ------------------------------------------------------------------ crabs (drawn facing us)
def crab(f, P, k=1.0, bob=0.0, lift=(), lean=0.0, claws='rest', snap=0.0, squint=False, away=False, crouch=0.0):
    """A crab facing us. lift: which legs are raised ('L0'..'L3', 'R0'..'R3', front pair first); lean: the body shifts sideways (+ right);
    claws: 'rest' (held up in front of the shell), 'open' (raised, pincers open), 'high' (raised high and wide: the deep wind-up),
    'snap' (the right claw thrown out to the right: snap 0..1 how far), 'guard' (pulled in over the face). The Reef Snapper's right claw
    is its big one, carried raised and brought down like a hammer. Layers: the legs, the shell, each claw (an inner line where a claw
    lies over the shell)."""
    S = P['S']; G = S - 3
    mid = S / 2.0 + lean; RX, RY = P['shell']; cy = G - P['height'] - RY + bob + crouch; u = P['u']
    legc = [PAL.col(f.get('legs', f['shell']), f.get('leg_step', 1)), PAL.col(f.get('legs', f['shell']), f.get('leg_step', 1))]
    layers = []
    # 1. the shell, with the legs fanned out from under it: thin parts, their own dark line (ART_GUIDE 4). The back pairs stand
    #    higher and wider on screen (further off), the front pair lowest.
    c = SC(S, k, 3)
    sh = c.mat(f['shell'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    for s_ in (-1, 1):
        for i in range(4):
            up = 1.6 if (('L' if s_ < 0 else 'R') + str(i)) in lift else 0.0
            hip = (mid + s_ * (RX * 0.7 - i * 0.6 * u), cy + RY * 0.45 - i * 0.35 * u)
            knee = (mid + s_ * (RX + (0.4 + i * 1.3) * u), cy - RY * 0.2 - i * 0.7 * u - up * 0.5)
            ft = (mid + s_ * (RX + (1.0 + i * 1.7) * u), G - i * 0.7 * u - up)
            col = legc[0] if i >= 2 else legc[1]
            c.thin_line([hip, knee], col, w=P['leg_w']); c.thin_line([knee, ft], col, w=P['leg_w'])
    body = c.ellipse(mid, cy, RX, RY)
    c.sphere(body, sh, mid - RX * 0.35, cy - RY * 1.6, RX * 1.15, RY * 2.4, amb=0.18)
    if not away:
        rim = c.ellipse(mid, cy + RY * 0.55, RX * 0.92, RY * 0.5) & body & ~c.ellipse(mid, cy - RY * 0.1, RX * 0.95, RY * 0.8)
        c.add(rim, -0.16)                                       # the shell's front rim, in its own shade
        under = c.ellipse(mid, cy + RY * 0.85, RX * 0.55, RY * 0.35) & body
        c.sphere(under, bl, mid, cy, RX, RY * 2, amb=0.5)
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, f.get('spot_first', 1))
        for (dx, dy, r) in P['spots']: c.fill(c.ellipse(mid + dx, cy + dy, r, r * 0.8) & body, sp, 0.5)
    if f.get('spikes'):
        spk = c.mat(f['spikes'], 2)
        for dx in (-RX * 0.5, 0.0, RX * 0.5):
            c.face(c.poly([(mid + dx - 1.2, cy - RY + 1.4), (mid + dx, cy - RY - 2.0), (mid + dx + 1.2, cy - RY + 1.4)]), spk, (-0.5, -0.7, 0.5), amb=0.4)
    if P.get('spines') and not away:                            # the Snapper's row of blunt spines along the front edge
        for i in range(5):
            x = mid - RX * 0.66 + i * RX * 0.33
            c.fill(c.poly([(x - 1.0, cy - RY * 0.35), (x, cy - RY * 0.35 - 1.8), (x + 1.0, cy - RY * 0.35)]) & ~c.ellipse(mid, cy + 0.6, RX, RY), sh, 0.62)
    if not away:                                                # the eyes on short stalks at the front edge
        for s_ in (-1, 1):
            ex = mid + s_ * P['eye_gap']; top = cy - RY - P['stalk'] + (1.4 if squint else 0)
            c.fill(c.rect(ex - 0.5, top + 1, ex + 0.5, cy - RY + 1.2), sh, 0.62)
            for (dx, dy) in ((0, 0), (-1, 0), (0, 1), (-1, 1)) if P['S'] > 40 else ((0, 0), (0, 1)):
                c.put(ex + dx, top + dy, PAL.col(*f.get('eye', ('ink', 0))))
            if not squint: c.put(ex - (1 if P['S'] > 40 else 0), top, PAL.col('foam', 1))
    layers.append(flat(c))
    if P.get('spire'): layers.insert(len(layers) - 1, P['spire'](f, P, k, mid, cy, RX, RY, away, crouch))      # 0.92.0 (cr2): what it carries on its back (the Stalagmite Crab's rock), behind its eyes

    # 2. the claws: an arm from under the shell's front corner, then a pincer of two fingers, lighter than the shell, dark at the tips
    def claw(s_, big, pose):
        z = P['big'] if big else 1.0
        cc = SC(S, k, 5 + (s_ > 0))
        cl = cc.mat(f.get('claw', f['shell']), 3, f.get('claw_first', f.get('first'))); tip = cc.mat(f['tip'], 2, f.get('tip_first', 1))
        base = (mid + s_ * RX * 0.5, cy + RY * 0.55)
        if pose == 'rest': el = (mid + s_ * (RX * 0.95), cy + RY * 0.2); pc = (mid + s_ * (RX * 0.55), cy - RY * 0.35 - (z - 1) * 3.4)
        elif pose == 'open': el = (mid + s_ * (RX + 0.6), cy - RY * 0.2); pc = (mid + s_ * (RX * 0.75), cy - RY - 1.2 * z)
        elif pose == 'high': el = (mid + s_ * (RX + 1.6), cy - RY * 0.7); pc = (mid + s_ * (RX + 1.0), cy - RY - 3.6 * z)
        elif pose == 'guard': el = (mid + s_ * (RX * 0.8), cy + RY * 0.1); pc = (mid + s_ * (RX * 0.3), cy - RY * 0.5)
        else:   # snap: out to the side; the big claw comes down like a hammer, to the ground beside the shell
            t = snap
            if big: el = (mid + s_ * (RX + 1.4 * t + 0.6), cy - RY * (0.9 - 0.9 * t)); pc = (mid + s_ * (RX + 2.6 * t + 1.6), cy - RY * (1.6 - 2.4 * t) - (1.0 - t) * 3.0)
            else: el = (mid + s_ * (RX + 1.6 * t + 0.6), cy - RY * (0.4 - 0.4 * t)); pc = (mid + s_ * (RX + 3.0 * t + 0.8), cy - RY * (0.9 - 0.9 * t))
        aw = P['arm_w'] * (1.3 if big else 1.0)
        limb(cc, [base, el, pc], [aw + 0.4, aw, aw], cl)
        pr = P['pincer'] * z
        ang = math.atan2(pc[1] - el[1], pc[0] - el[0])            # the pincer points along the forearm
        ux, uy = math.cos(ang), math.sin(ang)
        ctr = (pc[0] + ux * pr * 0.3, pc[1] + uy * pr * 0.3)
        pm = cc.ellipse(ctr[0], ctr[1], pr * (0.95 if big else 0.85), pr * (0.8 if big else 1.0))
        cc.sphere(pm, cl, ctr[0] - pr * 0.5, ctr[1] - pr * 0.6, pr * 1.2, pr * 1.2, amb=0.3)
        tipc = (ctr[0] + ux * pr * 0.85, ctr[1] + uy * pr * 0.85)
        tips = cc.ellipse(tipc[0], tipc[1], pr * 0.55, pr * 0.55) & pm
        cc.fill(tips, tip, 0.6)
        if pose in ('open', 'high') or (pose == 'snap' and snap < 0.5):        # open: a notch between the fingers
            nx, ny = -uy, ux
            cc.clear(cc.poly([(tipc[0] - nx * 0.5 + ux * 1.5, tipc[1] - ny * 0.5 + uy * 1.5), (tipc[0] + nx * 0.5 + ux * 1.5, tipc[1] + ny * 0.5 + uy * 1.5),
                              (ctr[0] + nx * 0.3, ctr[1] + ny * 0.3), (ctr[0] - nx * 0.3, ctr[1] - ny * 0.3)]))
        return flat(cc)
    if away:                                         # from behind only the claws' tips show over the shell's front edge
        cc = SC(S, k, 6); cl = cc.mat(f.get('claw', f['shell']), 3, f.get('claw_first', f.get('first')))
        for s_ in (-1, 1):
            z = P['big'] if (s_ > 0 and P['big'] > 1.0) else 1.0; pr = P['pincer'] * z
            pc = (mid + s_ * (RX * 0.62), cy - RY - 0.4 * z - (1.2 if claws in ('open', 'high') else 0) - (z - 1) * 2.0)
            cc.sphere(cc.ellipse(pc[0], pc[1], pr * 0.8, pr * 0.9), cl, pc[0] - 1, pc[1] - 1, pr * 1.2, pr * 1.2, amb=0.2)
        return compose([flat(cc)] + layers)
    lpose = claws if claws in ('rest', 'open', 'high', 'guard') else 'open'
    layers.append(claw(-1, False, lpose))
    layers.append(hammer(f, P, k, mid, cy, RX, RY, claws, snap) if P['big'] > 1.0 else claw(1, False, claws))
    return compose(layers)


def rot_ellipse(c, cx, cy, a, b, ang, n=28):
    """An ellipse a by b turned by ang (radians), as a mask (base coordinates)."""
    ca, sa = math.cos(ang), math.sin(ang)
    return c.poly([(cx + a * math.cos(t) * ca - b * math.sin(t) * sa, cy + a * math.cos(t) * sa + b * math.sin(t) * ca) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])


def hammer(f, P, k, mid, cy, RX, RY, pose, snap):
    """The Reef Snapper's great claw: a thick arm, a club of a palm as long as the shell, a hooked upper finger and a thick lower one
    with a dark gap between, pale at the tips. Carried raised beside its eyes; swung up and back to wind up; brought down like a hammer."""
    S = P['S']; G = S - 3; cc = SC(S, k, 6)
    cl = cc.mat(f.get('claw', f['shell']), 4, f.get('claw_first', f.get('first'))); tip = cc.mat(f['tip'], 2, f.get('tip_first', 1))
    base = (mid + RX * 0.55, cy + RY * 0.5)
    # (elbow, palm centre, palm angle: the way the fingers point)
    if pose == 'rest': el, pc, ang = (mid + RX + 2.4, cy - RY * 0.2), (mid + RX + 1.4, cy - RY - 4.6), -1.75
    elif pose == 'open': el, pc, ang = (mid + RX + 2.8, cy - RY * 0.6), (mid + RX + 1.8, cy - RY - 5.6), -1.9
    elif pose == 'high': el, pc, ang = (mid + RX + 3.0, cy - RY * 1.2), (mid + RX - 0.4, cy - RY - 8.0), -2.3
    elif pose == 'guard': el, pc, ang = (mid + RX * 1.0, cy), (mid + RX * 0.3, cy - RY * 1.0), -2.5
    else:
        t = snap
        el = (mid + RX + 2.2 + 0.4 * t, cy - RY * (0.8 - 0.4 * t)); pc = (mid + RX + 2.6 + 0.4 * t, cy - RY - 4.6 + (4.6 + RY - 1.6) * t); ang = -1.75 + (1.75 + 0.9) * t
    aw = P['arm_w'] * 1.5
    limb(cc, [base, el, pc], [aw + 0.8, aw + 0.4, aw], cl)
    ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
    L = 5.6; Wd = 3.9
    palm = rot_ellipse(cc, pc[0], pc[1], L, Wd, ang)
    cc.sphere(palm, cl, pc[0] - L * 0.5, pc[1] - L * 0.6, L * 1.3, L * 1.3, amb=0.25)
    root = (pc[0] + ux * L * 0.72, pc[1] + uy * L * 0.72)
    upper = [(root[0] + nx * 1.6, root[1] + ny * 1.6), (root[0] + ux * 3.4 + nx * 2.0, root[1] + uy * 3.4 + ny * 2.0), (root[0] + ux * 5.2 + nx * 0.6, root[1] + uy * 5.2 + ny * 0.6)]
    lower = [(root[0] - nx * 1.4, root[1] - ny * 1.4), (root[0] + ux * 3.8 - nx * 1.2, root[1] + uy * 3.8 - ny * 1.2)]
    open_ = pose in ('open', 'high') or (pose == 'snap' and snap < 0.5)
    if open_:
        upper = [upper[0], (upper[1][0] + nx * 1.4, upper[1][1] + ny * 1.4), (upper[2][0] + nx * 2.6, upper[2][1] + ny * 2.6)]
    um = limb(cc, upper, [2.6, 2.2, 1.4], cl); lm = limb(cc, lower, [3.2, 2.6], cl)
    cc.fill((um | lm) & cc.ellipse(root[0] + ux * 4.2, root[1] + uy * 4.2, 2.6, 2.6), tip, 0.6)
    gap = line_pts(cc.X(root[0] + ux * 0.6), cc.Y(root[1] + uy * 0.6), cc.X(root[0] + ux * 3.2 + (nx * 0.9 if open_ else 0)), cc.Y(root[1] + uy * 3.2 + (ny * 0.9 if open_ else 0)))
    for (x, y) in gap:
        if 0 <= x < cc.w and 0 <= y < cc.h: cc.m[y, x] = -1
    return flat(cc)


def crab_frames(f, P, k=1.0):
    C = lambda **kw: crab(f, P, k, **kw)
    A, B = ('L0', 'L2', 'R1', 'R3'), ('L1', 'L3', 'R0', 'R2')        # the two alternating sets of legs
    return [
        C(), C(claws='open', bob=-0.4),                                        # 0-1 idle: the claws lift and open
        C(lift=A, lean=0.0), C(lift=(), bob=-1.0, lean=0.5), C(lift=B, lean=0.8), C(lift=(), bob=-1.0, lean=0.3),    # 2-5 the scuttle
        C(claws='open', crouch=1.0, lean=-0.6),                                # 6 wind-up: claws up and open, crouched
        C(claws='snap', snap=1.0, lean=0.8),                                   # 7 strike: the claw snaps out
        C(claws='guard', squint=True, crouch=0.6, lean=-0.8),                  # 8 hurt: claws over the face, eyes pulled in
        C(claws='high', crouch=1.6, lean=-1.0),                                # 9 deep wind-up
        C(claws='snap', snap=0.85, lean=0.2, bob=-0.6),                        # 10 follow-through: the claw rises off the blow
        C(lift=A), C(lift=B, bob=-1.0),                                        # 11-12 toward you: the scuttle
        C(lift=A, away=True), C(lift=B, bob=-1.0, away=True),                  # 13-14 away
    ]


# ------------------------------------------------------------------ the tidepool snail (side on, facing right)
def spiral_shell(c, scx, scy, R, shm, bn, flip=False, turns=1.6):
    """A whelk's shell seen side on: a round shell lit from the top left, and the coil as a teal band spiralling in from the rim to
    the small whorls at the centre (a dark eye of a coil). flip: the coil turns the other way (seen from the other side)."""
    sm = c.ellipse(scx, scy, R, R * 0.92)
    c.sphere(sm, shm, scx - R * 0.5, scy - R * 0.8, R * 1.4, R * 1.4, amb=0.18)
    pts = []
    for t in np.linspace(0, 1, 60):
        th = (-0.6 + t * turns * 2 * math.pi) * (-1 if flip else 1); r = R * (0.86 - 0.66 * t)
        pts.append((scx - 0.4 + r * math.cos(th), scy + 0.3 + r * 0.92 * math.sin(th)))
    band = c.blank()
    for i in range(len(pts) - 1):
        band |= seg_mask(c, pts[i], pts[i + 1], 1.7 - 0.6 * i / len(pts))
    c.sphere(band & sm, bn, scx - R * 0.5, scy - R * 0.8, R * 1.4, R * 1.4, amb=0.25)
    c.fill(c.ellipse(scx - 0.4, scy + 0.3, 1.1, 1.0), shm, 0.1)
    return sm


def snail_side(f, P, k=1.0, slide=0.0, wave=0.0, stalk=1.0, tilt=0.0, push=0.0, tuck=0.0, squint=False):
    """slide: the body creeps forward (px); wave: where the ripple runs along the foot (0..1); stalk: how far the eye-stalks are out
    (0 pulled in .. 1); tilt: the shell rocks (px at its top, + forward); push: the shell shoves forward (a strike); tuck: the soft body
    drawn into the shell (hurt)."""
    S = 48; G = 45; c = SC(S, k, 3)
    bd = c.mat(f['body'], 3, f.get('first')); shm = c.mat(f['shell'], 4, f.get('shell_first')); bn = c.mat(f['band'], 2, f.get('band_first', 1))
    inner = c.mat(f['lip'], 2, f.get('lip_first', 2))
    x0 = 11.0 + slide - tuck * 2.0; x1 = 35.0 + slide + push * 2.0 - tuck * 9.0
    # the foot: low along the ground, tapering to a point behind; at the front it rises into the head
    foot_top = G - 4.0
    fm = c.poly([(x0, G - 0.4), (x0 + 3.0, foot_top + 0.8), (x1 - 6.0, foot_top), (x1 - 3.0, G - 7.0 + tuck * 3.0), (x1 + 0.6, G - 6.2 + tuck * 3.0), (x1 + 1.2, G - 2.0), (x1, G + 0.6), (x0 + 2, G + 0.6)])
    fm &= c.rect(0, 0, S, G + 1)
    # a ripple running along the sole (how a snail walks): one row lifted a pixel
    c.sphere(fm, bd, x0 + 10, foot_top - 4, 16, 7, amb=0.3)
    wx = x0 + 4 + wave * (x1 - x0 - 10)
    c.add(c.rect(wx - 1.5, G - 1.5, wx + 1.5, G + 1) & fm, -0.18)
    hx = x1 - 1.0; hy = G - 6.0 + tuck * 3.0
    # two short feelers below, two long eye-stalks above, each with its eye at the tip
    if stalk > 0.05:
        for (dx, ln, far) in ((-1.2, 7.4, True), (0.8, 8.2, False)):
            L = ln * stalk; tx = hx + dx + 2.2 * stalk + tilt * 0.2; ty = hy - L
            c.thin_line([(hx + dx * 0.5, hy), (tx, ty + 1.0)], PAL.col(f['body'], 1 if far else 2), w=1)
            c.fill(c.ellipse(tx + 0.2, ty + 0.4, 1.1, 1.1), bd, 0.4 if far else 0.7)
            if not squint: c.put(tx + 0.4, ty + 0.4, PAL.col('ink', 0))
        c.thin_line([(hx + 1.4, hy + 2.0), (hx + 3.8, hy + 3.0)], PAL.col(f['body'], 2), w=1)
    # the shell: a whelk's spiral standing on the back, rocking a little as it goes
    scx = 21.5 + slide + push * 1.6 - tuck * 1.0 + tilt * 0.3; scy = G - 11.2
    R = P['R']
    sm = spiral_shell(c, scx, scy, R, shm, bn)
    # the opening, down and forward: a pale lip at the shell's lower front, where the body comes out
    c.fill(c.ellipse(scx + R * 0.72, scy + R * 0.62, 1.8, 1.2) & sm, inner, 0.2)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 2)
        for (a, hh) in ((-2.4, 2.6), (-1.6, 3.0), (-0.8, 2.6)):
            px = scx + R * math.cos(a); py = scy + R * math.sin(a)
            c.face(c.poly([(px - 1.2, py + 1.0), (px + math.cos(a) * hh * 0.4, py - hh), (px + 1.2, py + 1.0)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        c.face(c.poly([(hx - 2.4, hy - 0.2), (hx - 3.6, hy - 3.4), (hx - 1.0, hy - 0.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('spots'):
        sp2 = c.mat(f['spots'], 1, f.get('spot_first', 1))
        for (dx, dy) in ((-3.4, -3.0), (2.0, -4.4), (-1.6, 3.4)): c.fill(c.ellipse(scx + dx, scy + dy, 0.9, 0.8) & sm, sp2, 0.5)
    img = finish(c)
    if squint:                                                        # pulled-in stalks: the eyes are two dark beads at the head
        a = np.array(img)
        for dx in (0, 1):
            x, y = int(c.X(hx + dx)), int(c.Y(hy - 1.0))
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x, :3] = PAL.col('ink', 1); a[y, x, 3] = 255
        img = Image.fromarray(a, 'RGBA')
    return img


def snail_view(f, P, k=1.0, step=0, away=False):
    """Toward you: the head, its two eye-stalks up in a V and two feelers, the foot spreading on the ground, the round shell standing
    behind it. Away: the shell's back with its coil, and the foot's tapering tail on the ground under it."""
    S = 48; G = 45; c = SC(S, k, 4)
    bd = c.mat(f['body'], 3, f.get('first')); shm = c.mat(f['shell'], 4, f.get('shell_first')); bn = c.mat(f['band'], 2, f.get('band_first', 1))
    mid = 24.0; R = P['R']; sw = (0.6 if step else 0.0)
    scx = mid + sw * 0.4; scy = G - 11.6
    if not away:
        sm = spiral_shell(c, scx, scy, R * 0.92, shm, bn, flip=True, turns=1.3)
        fm = c.ellipse(mid, G - 1.4, 7.6, 2.2) | c.poly([(mid - 3.6, G - 1), (mid - 2.8, G - 8.4), (mid + 2.8, G - 8.4), (mid + 3.6, G - 1)])
        fm &= c.rect(0, 0, S, G + 1)
        c.sphere(fm, bd, mid - 2, G - 9, 6, 8, amb=0.32)
        for s_ in (-1, 1):
            tx = mid + s_ * (3.4 + sw * s_); ty = G - 8.4 - 7.0
            c.thin_line([(mid + s_ * 1.0, G - 8.4), (tx, ty + 1.0)], PAL.col(f['body'], 2 if s_ < 0 else 1), w=1)
            c.fill(c.ellipse(tx, ty + 0.4, 1.1, 1.1), bd, 0.7 if s_ < 0 else 0.45)
            c.put(tx, ty + 0.4, PAL.col('ink', 0))
            c.thin_line([(mid + s_ * 1.6, G - 5.0), (mid + s_ * 4.0, G - 3.2)], PAL.col(f['body'], 2), w=1)
    else:
        fm = c.ellipse(mid, G - 1.6, 6.4, 2.6) & c.rect(0, 0, S, G + 1)
        c.sphere(fm, bd, mid - 2, G - 6, 6, 5, amb=0.3)
        sm = spiral_shell(c, scx, G - 10.2, R * 0.92, shm, bn, flip=False, turns=1.3)
        for s_ in (-1, 1):                               # the tips of the eye-stalks over the shell
            tx = mid + s_ * (3.4 + sw * s_); ty = G - 8.4 - 7.0 - 0.6
            if ty < scy - R * 0.95:
                c.fill(c.ellipse(tx, ty + 0.4, 1.0, 1.0), bd, 0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 1.6 - 0.8, G - 8.0), (mid + s_ * 2.4, G - 11.4), (mid + s_ * 1.6 + 0.8, G - 8.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def snail_frames(f, P, k=1.0):
    N = lambda **kw: snail_side(f, P, k, **kw)
    return [
        N(), N(stalk=0.92, tilt=-0.4),                                                     # 0-1 idle: the stalks dip
        N(wave=0.1), N(slide=0.5, wave=0.4, tilt=0.4), N(slide=1.0, wave=0.7), N(slide=0.5, wave=0.95, tilt=-0.4),   # 2-5 the creep: a ripple runs along the foot
        N(slide=-1.0, stalk=0.7, tilt=-0.8),                                               # 6 wind-up: draws back
        N(slide=1.5, push=1.4, stalk=0.8, tilt=1.2),                                       # 7 strike: shoves forward with its shell
        N(tuck=0.6, stalk=0.15, squint=True, tilt=-0.6),                                   # 8 hurt: pulls into its shell
        N(slide=-1.6, stalk=0.5, tilt=-1.2),                                               # 9 deep wind-up
        N(slide=1.0, push=0.6, stalk=0.9, tilt=0.6),                                       # 10 follow-through
        snail_view(f, P, k, 0), snail_view(f, P, k, 1), snail_view(f, P, k, 0, True), snail_view(f, P, k, 1, True),
    ]


# ------------------------------------------------------------------ the species
TIDE = dict(S=32, shell=(7.6, 3.6), height=3.2, u=0.82, leg_w=1, eye_gap=2.4, stalk=2.6, arm_w=1.6, pincer=2.0, big=1.0,
            spots=((-3.6, -1.4, 1.0), (2.6, -2.0, 0.9), (-0.4, 0.4, 0.9)))
SNAP = dict(S=48, shell=(10.4, 5.0), height=4.6, u=1.4, leg_w=1, eye_gap=3.2, stalk=3.4, arm_w=2.0, pincer=2.2, big=2.2, spines=True,
            spots=((-5.0, -2.0, 1.2), (3.6, -2.6, 1.1)))
SNAIL = dict(R=7.4)

TIDE_FORMS = [
    {'name': 'common', 'shell': 'fur_fox', 'first': 1, 'belly': 'fur_cream', 'claw': 'fur_fox', 'claw_first': 2, 'tip': 'bark_dark', 'legs': 'fur_fox', 'leg_step': 1},
    {'name': 'Wildmark', 'shell': 'cloth_red', 'first': 1, 'belly': 'fur_cream', 'claw': 'cloth_red', 'claw_first': 1, 'tip': 'bark_dark', 'legs': 'cloth_red', 'leg_step': 1, 'spots': 'berry', 'spot_first': 0},
    {'name': 'Pale', 'shell': 'salt', 'first': 0, 'belly': 'petal_white', 'claw': 'salt', 'claw_first': 1, 'tip': 'stone', 'tip_first': 2, 'legs': 'salt', 'leg_step': 0, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'shell': 'rust', 'first': 0, 'belly': 'cloth_orange', 'claw': 'rust', 'claw_first': 1, 'tip': 'coal', 'legs': 'rust', 'leg_step': 0, 'spikes': 'fire'},
    {'name': 'Gilded', 'shell': 'gold', 'first': 1, 'belly': 'petal_yellow', 'claw': 'gold', 'claw_first': 2, 'tip': 'salt', 'tip_first': 2, 'legs': 'brass', 'leg_step': 1},
]
SNAP_FORMS = [
    {'name': 'enemy', 'shell': 'berry', 'first': 0, 'belly': 'clay', 'belly_first': 2, 'claw': 'leaf_red', 'claw_first': 0, 'tip': 'bark_pale', 'tip_first': 2, 'legs': 'berry', 'leg_step': 0},
]
SNAIL_FORMS = [
    {'name': 'common', 'body': 'bark_pale', 'first': 1, 'shell': 'fur_cream', 'shell_first': 0, 'band': 'water_teal', 'band_first': 3, 'lip': 'cloth_pink'},
    {'name': 'Wildmark', 'body': 'clay', 'first': 2, 'shell': 'stone_warm', 'shell_first': 1, 'band': 'water_teal', 'band_first': 2, 'lip': 'cloth_pink', 'spots': 'bark', 'spot_first': 1},
    {'name': 'Pale', 'body': 'petal_white', 'first': 0, 'shell': 'salt', 'shell_first': 0, 'band': 'mithril', 'band_first': 2, 'lip': 'cloth_pink'},
    {'name': 'Ember', 'body': 'clay', 'first': 1, 'shell': 'rust', 'shell_first': 0, 'band': 'hair_black', 'band_first': 1, 'lip': 'cloth_orange', 'spikes': 'fire'},
    {'name': 'Gilded', 'body': 'petal_yellow', 'first': 1, 'shell': 'gold', 'shell_first': 1, 'band': 'brass', 'band_first': 1, 'lip': 'salt', 'horns': 'marble'},
]

SPECIES = {'tide_crab': (TIDE, TIDE_FORMS, crab_frames), 'foe_snapper': (SNAP, SNAP_FORMS, crab_frames), 'tidepool_snail': (SNAIL, SNAIL_FORMS, snail_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
