# 0.92.0 (cr2): the Tidelands' walking plants and fungi: the Lantern Capling (32 px), the Bloom Shambler (Mirefen, 48 px), the Mycelid
# (48 px), the Elder Morel (64 px), the Spore Hulk (Sporehollow's greater monster, an enemy, 64 px) and the Elder Morel boss (96 px).
# LANTERN CAPLING: a mushroom the height of a hand. A stout pale STEM for a body with its face on it (two dark eyes, a small mouth); TWO
#   stubby legs with round feet, TWO short arms; a broad round teal CAP, wider than the stem, dotted with pale glowing spots, pale gills
#   under it; from its front edge ONE small glowing bulb on a thin stalk, like an angler's lantern, rooted in the cap.
# BLOOM SHAMBLER: a plant that walks. A thick green STALK for a body on TWO short root-legs ending in splayed rootlets; TWO leaf-arms from
#   the stalk below the head, long pointed leaves hanging out and down; on top a great pink BLOOM for a head, facing forward and a little
#   up: a round yellow centre (its face: two eyes and a small mouth) ringed by EIGHT broad petals; a collar of green sepals behind it.
# MYCELID: man-shaped, but wrong: too thin, too long in the arm. TWO long legs and a narrow body of pale stringy fungus ribbed like rope;
#   TWO arms hanging to the knees, ending in a spray of three root-fingers; no neck: the head is a broad flat violet bracket CAP tilted
#   forward like a hat, pale gills under it; in its shadow two dim round eyes and nothing else; small violet brackets on one shoulder.
#   It stoops as it walks.
# ELDER MOREL: a great mushroom that walks. A thick pale wrinkled STEM splitting at the bottom into FOUR stubby root-feet it shuffles on;
#   on the stem its face: two glowing round eyes, a dark hollow of a mouth; TWO long thin root arms from the shoulders, three rootlets
#   each; on top a tall blunt cone of a CAP, half its height, violet, pitted all over like honeycomb, the pits glowing; small mushrooms at
#   its foot, rooted to it.
# SPORE HULK: a giant put together out of mushrooms: a great fat pale ribbed STEM on TWO short stump legs; its head the biggest mushroom, a
#   wide low dark red CAP overhanging its shoulders like a helmet, spotted pale, gills under it, two round glowing eyes in its shadow and no
#   other face; TWO massive arms of fused stems, each ending in a FIST that is a round mushroom cap; a smaller cap on each shoulder like a
#   pauldron, little ones down its back; three short pale chimneys on the big cap (where its spore haze leaks: effects are not drawn here).
# THE ELDER MOREL (boss): a morel as tall as a house with a face: a thick pale wrinkled STALK, wider at the foot, breaking into SEVEN
#   heavy roots that sprawl over the ground; high on it an old sad FACE (two sunken hollows with a small green light in each, heavy brow
#   folds, a long knob of a nose, a down-turned mouth, a BEARD of pale threads); bracket fungi up both sides of the stalk; two ARMS of
#   twisted root, each ending in a fist of three small mushrooms; the CAP a tall cone, taller than the stalk, rounded below and pointed
#   above, leaning back a little, a HONEYCOMB of pale ridges round dark pits, some glowing green; little glowing mushrooms on its roots.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you,
# 13-14 away. Side frames face right.
from art92_cr2_rig import *


# ------------------------------------------------------------------ shared parts
P_PIT = [0.42, 0.36]


def honeycomb(c, mask, cx, cy, w, h, ridge, pit, glow=None, rows=6, cols=4, glow_every=5, seed=0, k_dark=0.0):
    """A morel's cap surface: pale ridges in a net round dark pits (each pit a small oval, in staggered rows), a few pits glowing."""
    n = 0
    for r in range(rows):
        y = cy - h + (r + 0.7) * (2 * h) / (rows + 0.4)
        span = math.sqrt(max(0.0, 1 - ((y - cy) / h) ** 2)) * w
        m_ = max(1, int(round(cols * span / max(w, 1e-6))))
        for q in range(m_):
            x = cx - span + (q + 0.5 + (0.5 if r % 2 else 0.0)) * (2 * span) / (m_ + (0.5 if r % 2 else 0.0))
            pm = c.ellipse(x, y, max(0.7, w / cols * P_PIT[0]), max(0.7, h / rows * P_PIT[1])) & mask
            n += 1
            if glow is not None and (n + seed) % glow_every == 0: c.fill(pm, glow, 0.75)
            else: c.fill(pm, pit, 0.2 + k_dark)


def walk_legs(c, hipL, hipR, G, step, mat, w, ln, far_dark=True, feet=1.6, knee_fwd=1.0, stride=2.2, lift=1.4):
    """Two legs from the hips, side on: step 0..1 a walk cycle (contact, passing, contact, passing), the near leg (hipR) drawn last."""
    out = []
    for j, (hip, ph) in enumerate(((hipL, 0.5), (hipR, 0.0))):
        a = (step + ph) * 2 * math.pi
        fx = hip[0] + math.cos(a) * stride; up = max(0.0, math.sin(a)) * lift
        foot = (fx, G - up)
        knee = ((hip[0] + fx) / 2.0 + knee_fwd + up * 0.6, (hip[1] + G) / 2.0 - up * 0.3)
        m = limb(c, [hip, knee, (foot[0], foot[1] - 0.6)], [w, w * 0.9, w * 0.85], mat, far=(j == 0 and far_dark))
        m |= c.ellipse(foot[0] + feet * 0.4, foot[1] - 0.6, feet, 0.9 + w * 0.15) & c.rect(0, 0, c.D, G + 0.6)
        c._put(c.ellipse(foot[0] + feet * 0.4, foot[1] - 0.6, feet, 0.9 + w * 0.15) & c.rect(0, 0, c.D, G + 0.6), mat, np.full((c.h, c.w), 0.42 - (0.2 if (j == 0 and far_dark) else 0)))
        out.append((foot, knee))
    return out


def dome_cap(c, cx, cy, w, h, mat, gill=None, tilt=0.0):
    """A domed mushroom cap with its rim at cy, lit from the top left; pale gills under the rim."""
    m = c.ellipse(cx, cy, w, h) & c.rect(0, 0, c.D, cy + 0.5)
    m |= c.ellipse(cx, cy - 0.2, w, 1.2)
    c.sphere(m, mat, cx - w * 0.4, cy - h * 1.2, w * 1.3, h * 1.6, amb=0.25)
    if gill is not None:
        gm = c.ellipse(cx, cy + 0.2, w * 0.86, 1.4) & c.rect(0, cy - 0.2, c.D, c.D)
        c.fill(gm, gill, 0.55)
    return m


# ------------------------------------------------------------------ lantern capling (32)
def capling(f, k=1.0, step=None, bob=0.0, lean=0.0, arm=0.0, squint=False, mouth=False, view='side', sway=0.0, crouch=0.0):
    S = 32; G = 29; c = SC(S, k, 3)
    st = c.mat(f['stem'], 3, f.get('stem_first', ramp_len(f['stem']) - 4)); cp = c.mat(f['cap'], 4, f.get('cap_first')); gl = c.mat(f['gill'], 2, f.get('gill_first', ramp_len(f['gill']) - 3))
    cx = 16.0 + lean; top = G - 9.0 + bob + crouch
    # legs: two stubs with round feet
    if view == 'side':
        stp = step if step is not None else None
        for j, (dx, ph) in enumerate(((-1.4, 0.5), (1.0, 0.0))):
            if stp is None: fx = cx + dx; up = 0.0
            else:
                a = (stp + ph) * 2 * math.pi; fx = cx + dx + math.cos(a) * 1.6; up = max(0.0, math.sin(a)) * 1.2
            limb(c, [(cx + dx * 0.6, top + 7.0), (fx, G - 0.8 - up)], [2.0, 2.0], st, far=(j == 0))
            c._put(c.ellipse(fx + 0.6, G - 0.6 - up, 1.6, 0.9) & c.rect(0, 0, S, G + 0.6), st, np.full((c.h, c.w), 0.42 - (0.2 if j == 0 else 0)))
    else:
        for s_ in (-1, 1):
            up = 1.0 if (step and s_ > 0) else 0.0
            limb(c, [(cx + s_ * 1.6, top + 7.0), (cx + s_ * 2.0, G - 0.8 - up)], [2.0, 2.0], st)
            c._put(c.ellipse(cx + s_ * 2.0, G - 0.6 - up, 1.4, 0.9) & c.rect(0, 0, S, G + 0.6), st, np.full((c.h, c.w), 0.42))
    # the stem: the body, its face on it
    body = c.ellipse(cx, top + 4.0, 3.4, 4.4)
    c.sphere(body, st, cx - 1.2, top + 1.6, 4.0, 5.0, amb=0.35)
    # arms: short stubs at the sides
    for s_ in ((-1, 1) if view != 'side' else (1,)):
        ay = top + 4.4; ang = arm
        limb(c, [(cx + s_ * 2.6, ay), (cx + s_ * (4.0 + ang * 1.4), ay + 2.0 - ang * 2.4)], [1.6, 1.4], st)
    if view != 'back':
        ex = cx + (1.2 if view == 'side' else 0.0); ey = top + 3.6
        ink = PAL.col(*f.get('eye', ('ink', 0)))
        for s_ in (-1, 1):
            x = ex + s_ * 1.3 - (0.5 if s_ < 0 else 0.0) + (0.0 if view != 'side' else 0.6)
            if squint: c.put(x, ey + 1, PAL.col('ink', 1))
            else: c.put(x, ey, ink); c.put(x, ey + 1, ink)
        if mouth: c.put(ex + 0.6, ey + 3, PAL.col('berry', 1)); c.put(ex + 1.6, ey + 3, PAL.col('berry', 1))
        else: c.put(ex + 1.0, ey + 3, PAL.col('ink', 1))
    # the cap, broad and round, glowing spots; the gills under it
    ccx = cx + (0.6 if view == 'side' else 0.0) + sway * 0.4; ccy = top + 0.6
    capm = dome_cap(c, ccx, ccy, 6.4, 4.6, cp, gl)
    for (dx, dy) in ((-3.6, -1.6), (-0.6, -3.4), (2.6, -2.0), (-2.0, -0.4), (4.2, -0.6)):
        c.put(ccx + dx, ccy + dy, PAL.col(*f['spot']))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(ccx + s_ * 2.0 - 0.9, ccy - 3.8), (ccx + s_ * 2.6, ccy - 6.6), (ccx + s_ * 2.0 + 0.9, ccy - 3.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('crest'):
        cr = c.mat(f['crest'], 2)
        for dx in (-2.4, 0.4): c.face(c.poly([(ccx + dx - 0.9, ccy - 3.6), (ccx + dx, ccy - 6.4), (ccx + dx + 0.9, ccy - 3.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    img = finish(c)
    # the lantern: a glowing bulb on a thin stalk hanging from the cap's front edge (its stalk is its own dark line)
    a = np.array(img)
    if view == 'side': sx, sy = ccx + 5.6, ccy + 0.4
    elif view == 'front': sx, sy = ccx + 1.0, ccy + 0.8
    else: sx, sy = None, None
    if sx is not None:
        tipx = sx + 0.8 + sway * 0.6; tipy = sy + 3.0
        for (x, y) in line_pts(int(c.X(sx)), int(c.Y(sy)), int(c.X(tipx)), int(c.Y(tipy))):
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x, :3] = PAL.col(f['cap'], 1); a[y, x, 3] = 255
        bx, by = int(c.X(tipx)), int(c.Y(tipy)) + 1
        bulb = [(0, 0, 3), (1, 0, 3), (0, 1, 2), (1, 1, 2), (-1, 0, 1), (2, 0, 1), (-1, 1, 1), (2, 1, 1), (0, -1, 1), (1, -1, 1), (0, 2, 1), (1, 2, 1)]
        for (dx, dy, st_) in bulb:
            x, y = bx + dx - 1, by + dy
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]:
                a[y, x, :3] = PAL.col(f['glow'], -1 if st_ == 3 else (-2 if st_ == 2 else 1)); a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def capling_frames(f, k=1.0):
    C = lambda **kw: capling(f, k, **kw)
    return [C(), C(bob=0.6, sway=0.8),
            C(step=0.0), C(step=0.25, bob=-0.6, sway=-0.6), C(step=0.5), C(step=0.75, bob=-0.6, sway=0.6),
            C(crouch=1.0, lean=-0.8, arm=0.8, sway=1.2), C(lean=1.2, arm=1.0, mouth=True, sway=-1.6, bob=-0.6), C(lean=-1.2, squint=True, sway=1.8, crouch=0.6),
            C(crouch=1.6, lean=-1.2, arm=1.2, sway=1.6), C(lean=0.6, arm=0.5, mouth=True, sway=-0.8),
            C(view='front'), C(view='front', step=1, bob=-0.6), C(view='back'), C(view='back', step=1, bob=-0.6)]


# ------------------------------------------------------------------ bloom shambler (48)
def shambler(f, k=1.0, step=None, bob=0.0, lean=0.0, tilt=0.0, arms=0.0, squint=False, mouth=0.0, view='side', open_=1.0):
    """A walking flower: tilt turns the bloom up (+) or down; arms lifts the leaf-arms; open_ spreads the petals (the volley opens it wide).
    The bloom is a ring of petals in two tones (the back ring darker), scalloped at the rim, round a yellow centre with the face on it,
    on a cup of green sepals; side on it is seen at an angle, turned to face forward."""
    S = 48; G = 45; layers = []
    cx = 22.0 + lean; hip_y = G - 7.0 + bob
    def m3(c):
        return (c.mat(f['stalk'], 3, f.get('stalk_first')), c.mat(f['petal'], 3, f.get('petal_first')), c.mat(f['centre'], 3, f.get('centre_first')),
                c.mat(f['leaf'], 3, f.get('leaf_first')))
    def leaf_arm(c, s_, lf, far):
        """A broad leaf on a short stem from the stalk, hanging (arms lifts it): its blade lit as a curved leaf, a dark midrib along it."""
        root = (cx + s_ * (0.6 if far else 1.2), G - 17.0 + bob)
        hang = 0.9 - arms * 1.4
        reach = 7.4 if not far else 6.4
        fwd = (2.0 if view == 'side' and not far else (-0.6 if view == 'side' else 0.0))
        tip = (root[0] + s_ * reach * math.cos(hang * 0.8) + fwd, root[1] + reach * math.sin(hang))
        mid_ = ((root[0] + tip[0]) / 2.0 + s_ * 0.4, (root[1] + tip[1]) / 2.0 - 0.8)
        stem = limb(c, [root, (root[0] * 0.7 + tip[0] * 0.3, root[1] * 0.7 + tip[1] * 0.3)], [1.2, 1.0], lf, far=far)
        leaf = c.poly([(root[0] * 0.75 + tip[0] * 0.25, root[1] * 0.75 + tip[1] * 0.25), (mid_[0] - s_ * 0.9, mid_[1] - 2.2), tip, (mid_[0] + s_ * 0.9, mid_[1] + 1.8)])
        c.sphere(leaf, lf, mid_[0] - 1.0, mid_[1] - 2.0, 5.0, 3.0, amb=0.3 if not far else 0.12)
        for (x, y) in line_pts(c.X(root[0]), c.Y(root[1]), c.X(tip[0]), c.Y(tip[1])):
            if 0 <= x < c.w and 0 <= y < c.h and leaf[y, x]: c.l[y, x] = 0.25             # the leaf's midrib
        return stem | leaf
    c0 = SC(S, k, 2); sk, pt, ce, lf = m3(c0)
    # root-legs with splayed rootlets; side on, the far leaf-arm behind the stalk
    if view == 'side':
        stp = 0.0 if step is None else step
        for j, (dx, ph) in enumerate(((-1.4, 0.5), (1.2, 0.0))):
            a = (stp + ph) * 2 * math.pi; mv = step is not None
            fx = cx + dx + (math.cos(a) * 2.2 if mv else 0.0); up = max(0.0, math.sin(a)) * 1.4 if mv else 0.0
            limb(c0, [(cx + dx * 0.5, hip_y), (fx, G - 1.6 - up)], [2.6, 2.2], sk, far=(j == 0))
            for r_ in (-1.6, 0.0, 1.8):
                limb(c0, [(fx, G - 1.6 - up), (fx + r_, G - 0.6 - up * 0.6)], [1.2, 1.0], sk, far=(j == 0))
        leaf_arm(c0, -1, lf, True)
    else:
        for s_ in (-1, 1):
            up = 1.0 if (step and s_ > 0) else 0.0
            limb(c0, [(cx + s_ * 1.4, hip_y), (cx + s_ * 2.2, G - 1.6 - up)], [2.6, 2.2], sk)
            for r_ in (-1.4, 0.0, 1.4): limb(c0, [(cx + s_ * 2.2, G - 1.6 - up), (cx + s_ * 2.2 + r_, G - 0.6 - up * 0.6)], [1.2, 1.0], sk)
    layers.append(flat(c0))
    # the stalk body and the leaf-arms in front of it
    c1 = SC(S, k, 3); sk, pt, ce, lf = m3(c1)
    neck_top = (cx + 0.6 + tilt * 0.3, G - 23.0 + bob)
    stalk = c1.poly([(cx - 2.6, hip_y + 0.6), (cx + 2.6, hip_y + 0.6), (neck_top[0] + 1.6, neck_top[1]), (neck_top[0] - 1.6, neck_top[1])])
    c1.cylinder(stalk, sk, cx - 2.8, cx + 2.8, amb=0.3)
    c1.add(c1.rect(cx - 0.2, neck_top[1] + 2, cx + 0.6, hip_y) & stalk, -0.12)          # a groove down the stalk
    for s_ in ((1,) if view == 'side' else (-1, 1)): leaf_arm(c1, s_, lf, False)
    layers.append(flat(c1))
    # the bloom
    c2 = SC(S, k, 4); sk, pt, ce, lf = m3(c2)
    pt2 = c2.mat(f['petal'], 2, max(0, f.get('petal_first', 1) - 1))                     # the back ring of petals, a step darker
    bc = (neck_top[0] + (2.0 if view == 'side' else 0.0), neck_top[1] - 4.8 - tilt * 0.6)
    R = 7.4 * (0.85 + 0.15 * open_)
    squash = 0.7 if view == 'side' else 1.0                          # side on, the bloom is seen at an angle, turned to face forward
    def polar(r, t): return (bc[0] + math.cos(t) * r * squash, bc[1] + math.sin(t) * r)
    # sepals: a cup of pointed green leaves under the bloom (all round it from behind)
    nsep = 5 if view == 'back' else 3
    for i in range(nsep):
        t = math.pi / 2 + (i - (nsep - 1) / 2.0) * (0.75 if view != 'back' else 1.1)
        c2.face(c2.poly([polar(R * 0.3, t - 0.5), polar(R * 1.02, t), polar(R * 0.3, t + 0.5)]), lf, (-0.4, -0.6, 0.6), amb=0.35)
    if view == 'back':
        bm = c2.ellipse(bc[0], bc[1], R * 0.92, R * 0.86)
        c2.sphere(bm, pt2, bc[0] - 2, bc[1] - 3, R + 2, R + 2, amb=0.25)
        for i in range(8):                                             # the petals' backs: their tips scallop the rim
            t = i * math.pi / 4 + 0.2
            c2.sphere(c2.ellipse(*polar(R * 0.78, t), 1.9, 1.9), pt2, bc[0] - 2, bc[1] - 3, R + 2, R + 2, amb=0.25)
        sep = c2.ellipse(bc[0], bc[1] + 0.6, R * 0.5, R * 0.45)
        c2.sphere(sep, lf, bc[0] - 1, bc[1] - 1, 5, 4, amb=0.3)
        for i in range(5):
            t = -math.pi / 2 + (i - 2) * 1.25
            c2.face(c2.poly([polar(R * 0.2, t - 0.4), polar(R * 0.72, t), polar(R * 0.2, t + 0.4)]), lf, (-0.4, -0.6, 0.6), amb=0.4)
    else:
        def petal(cc, t, r_out, mat, amb, wid=0.62):
            pm = cc.poly([polar(R * 0.2, t - wid * 0.8), polar(R * 0.62, t - wid * 0.62), polar(r_out * 0.92, t - wid * 0.34), polar(r_out, t),
                          polar(r_out * 0.92, t + wid * 0.34), polar(R * 0.62, t + wid * 0.62), polar(R * 0.2, t + wid * 0.8)])
            cc.sphere(pm, mat, bc[0] - 2.0, bc[1] - 2.6, R + 1.0, R + 1.0, amb=amb)
        for i in range(6):                                             # the back ring (between the front petals), darker
            petal(c2, i * math.pi / 3 + math.pi / 6 + tilt * 0.05, R, pt2, 0.2)
        layers.append(flat(c2))
        c2 = SC(S, k, 5); sk, pt, ce, lf = m3(c2)                      # the front ring: its own layer, so a line parts each petal from the ring behind
        for i in range(6):
            petal(c2, i * math.pi / 3 + tilt * 0.05, R * 0.94, pt, 0.36)
        layers.append(flat(c2))
        c2 = SC(S, k, 6); sk, pt, ce, lf = m3(c2)
        cm = c2.ellipse(bc[0] + (0.8 if view == 'side' else 0.0), bc[1], R * 0.4 * squash + 0.7, R * 0.4)
        c2.sphere(cm, ce, bc[0] - 1.0, bc[1] - 1.6, R * 0.5, R * 0.5, amb=0.4)
        ex = bc[0] + (1.4 if view == 'side' else 0.0); ey = bc[1] - 0.8
        for s_ in (-1, 1):
            x = ex + s_ * (1.0 if view == 'side' else 1.4) - (0.5 if s_ < 0 else 0.0)
            if squint: c2.put(x, ey + 0.6, PAL.col('ink', 1))
            else: c2.put(x, ey, PAL.col('ink', 1)); c2.put(x, ey + 1, PAL.col('ink', 1))
        if mouth > 0: c2.put(ex - 0.5, ey + 2.4, PAL.col('berry', 1)); c2.put(ex + 0.5, ey + 2.4, PAL.col('berry', 1)); c2.put(ex, ey + 3.2, PAL.col('berry', 1))
        else: c2.put(ex, ey + 2.6, PAL.col('ink', 1))
    if f.get('horns'):
        hn = c2.mat(f['horns'], 2)
        for s_ in (-1, 1): c2.face(c2.poly([(bc[0] + s_ * 2.4 - 0.9, bc[1] - R * 0.6), (bc[0] + s_ * 3.2, bc[1] - R - 2.6), (bc[0] + s_ * 2.4 + 0.9, bc[1] - R * 0.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('crest'):
        cr = c2.mat(f['crest'], 2)
        for dx in (-1.6, 1.6): c2.face(c2.poly([(bc[0] + dx - 1.0, bc[1] - R * 0.7), (bc[0] + dx, bc[1] - R - 2.6), (bc[0] + dx + 1.0, bc[1] - R * 0.7)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    layers.append(flat(c2))
    return compose(layers)


def shambler_frames(f, k=1.0):
    B = lambda **kw: shambler(f, k, **kw)
    return [B(), B(bob=0.6, tilt=-0.6),
            B(step=0.0), B(step=0.25, bob=-0.8, tilt=0.6), B(step=0.5), B(step=0.75, bob=-0.8, tilt=0.6),
            B(lean=-1.0, tilt=-1.6, arms=0.8, open_=0.6), B(lean=1.0, tilt=2.4, arms=0.6, mouth=1.0, open_=1.3),
            B(lean=-1.6, tilt=-1.0, squint=True, arms=-0.4, open_=0.7), B(lean=-1.6, tilt=-2.6, arms=1.2, open_=0.5, bob=0.8), B(lean=0.6, tilt=1.4, mouth=1.0, open_=1.1),
            B(view='front'), B(view='front', step=1, bob=-0.8), B(view='back'), B(view='back', step=1, bob=-0.8)]


# ------------------------------------------------------------------ mycelid (48)
def mycelid(f, k=1.0, step=None, bob=0.0, lean=0.0, reach=0.0, squint=False, view='side', stoop=1.0, raise_=0.0):
    """reach: the arms thrown forward (the grasp); raise_: the arms lifted (the wind-up); stoop: how far it bends forward."""
    S = 48; G = 45; layers = []
    cx = 22.0 + lean; hip = (cx, G - 15.0 + bob); sh_ = (cx + 2.4 * stoop + lean * 0.4, G - 27.0 + bob + stoop * 0.8)
    def mt(c):
        return (c.mat(f['body'], 3, f.get('first')), c.mat(f['cap'], 3, f.get('cap_first')), c.mat(f['gill'], 2, f.get('gill_first', ramp_len(f['gill']) - 3)))
    def arm_pts(s_, far):
        base = (sh_[0] - (1.0 if far else -0.4), sh_[1] + 1.0)
        if view != 'side': base = (cx + s_ * 3.2, sh_[1] + 1.0)
        if reach > 0: hand = (base[0] + 9.0 * reach + (1.0 if not far else -0.6), base[1] + 3.0 - 2.0 * reach)
        elif raise_ > 0: hand = (base[0] - 2.0 + 3.0 * (1 - raise_), base[1] - 6.0 * raise_)
        else: hand = (base[0] + (1.4 if view == 'side' else s_ * 1.2) + (0.8 if far else 0.0), base[1] + 14.0)
        el = ((base[0] + hand[0]) / 2.0 + (1.6 if view == 'side' else s_ * 1.0), (base[1] + hand[1]) / 2.0)
        return base, el, hand
    def fingers(c, hand, el, mat, far):
        dx, dy = hand[0] - el[0], hand[1] - el[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
        for sp in (-0.5, 0.0, 0.5):
            a = math.atan2(uy, ux) + sp; c.thin_line([hand, (hand[0] + math.cos(a) * 2.6, hand[1] + math.sin(a) * 2.6)], PAL.col(f['body'], 0 if far else 1), w=1)
    # 1. far arm and far leg
    c0 = SC(S, k, 2); bd, cp, gl = mt(c0)
    if view == 'side':
        base, el, hand = arm_pts(-1, True); limb(c0, [base, el, hand], [1.6, 1.4, 1.3], bd, far=True); fingers(c0, hand, el, bd, True)
    layers.append(flat(c0))
    # 2. legs and the body: long thin legs, a narrow ribbed body, stooping
    c1 = SC(S, k, 3); bd, cp, gl = mt(c1)
    if view == 'side':
        walk_legs(c1, (hip[0] - 0.8, hip[1]), (hip[0] + 0.6, hip[1]), G, step if step is not None else 0.0, bd, 2.0, 14, stride=2.6 if step is not None else 0.8, lift=1.6 if step is not None else 0.0)
    else:
        for s_ in (-1, 1):
            up = 1.0 if (step and s_ > 0) else 0.0
            limb(c1, [(cx + s_ * 1.4, hip[1]), (cx + s_ * 1.8, G - 1.0 - up)], [2.0, 1.8], bd)
            c1._put(c1.ellipse(cx + s_ * 2.0, G - 0.6 - up, 1.4, 0.8) & c1.rect(0, 0, S, G + 0.6), bd, np.full((c1.h, c1.w), 0.42))
    torso = limb(c1, [hip, ((hip[0] + sh_[0]) / 2.0 + 0.4 * stoop, (hip[1] + sh_[1]) / 2.0), sh_] if view == 'side' else [hip, (cx, (hip[1] + sh_[1]) / 2.0), (cx, sh_[1])],
                 [3.6, 3.2, 4.0], bd, shade='cyl')
    for i in range(1, 5):                                                       # ribbed like rope: darker grooves across
        t = i / 5.0; y = hip[1] + (sh_[1] - hip[1]) * t; x = hip[0] + (sh_[0] - hip[0]) * t if view == 'side' else cx
        c1.add(c1.rect(x - 3, y - 0.3, x + 3, y + 0.5) & torso, -0.16)
    layers.append(flat(c1))
    # 3. the head: a broad flat bracket cap tilted forward like a hat, gills under; in its shadow, two dim round eyes
    c2 = SC(S, k, 4); bd, cp, gl = mt(c2)
    hc = (sh_[0] + (1.6 if view == 'side' else 0.0), sh_[1] - 2.4)
    if view == 'side':
        capm = c2.poly([(hc[0] - 6.0, hc[1] - 2.6), (hc[0] + 2.0, hc[1] - 3.6), (hc[0] + 7.6, hc[1] - 0.6), (hc[0] + 7.0, hc[1] + 1.2), (hc[0] - 5.6, hc[1] + 0.2)])
        c2.sphere(capm, cp, hc[0] - 2, hc[1] - 5, 8, 4, amb=0.3)
        gm = c2.poly([(hc[0] - 5.0, hc[1] + 0.2), (hc[0] + 6.8, hc[1] + 1.0), (hc[0] + 5.6, hc[1] + 2.2), (hc[0] - 4.0, hc[1] + 1.4)])
        c2.fill(gm, gl, 0.5)
        shade = c2.ellipse(hc[0] + 1.6, hc[1] + 2.4, 2.8, 1.6)
        c2.fill(shade, bd, 0.12)
        ex, ey = hc[0] + 2.2, hc[1] + 2.2
        if not squint: c2.put(ex, ey, PAL.col(*f['eye'])); c2.put(ex + 2, ey, PAL.col(*f['eye']))
        else: c2.put(ex, ey, PAL.col('ink', 1)); c2.put(ex + 1, ey, PAL.col('ink', 1))
    else:
        capm = c2.ellipse(hc[0], hc[1] - 1.0, 7.0, 2.6)
        c2.sphere(capm, cp, hc[0] - 3, hc[1] - 4, 8, 4, amb=0.3)
        if view == 'front':
            c2.fill(c2.ellipse(hc[0], hc[1] + 0.8, 6.0, 1.2) & c2.rect(0, hc[1], S, S), gl, 0.5)
            c2.fill(c2.ellipse(hc[0], hc[1] + 2.4, 2.8, 1.6), bd, 0.12)
            for s_ in (-1, 1): c2.put(hc[0] + s_ * 1.2 - (1 if s_ < 0 else 0), hc[1] + 2.2, PAL.col(*f['eye']))
    # small violet brackets on one shoulder
    bm = c2.mat(f['cap'], 2, f.get('cap_first'))
    for (dx, dy, r) in ((-1.6, 2.6, 1.6), (-2.6, 4.6, 1.3)):
        x = sh_[0] + dx if view == 'side' else cx + (-3.6 if view == 'front' else 3.6); y = sh_[1] + dy
        pm = c2.ellipse(x, y, r, r * 0.6) & c2.rect(0, y - r, S, y + 0.4); c2.sphere(pm, bm, x - 0.6, y - 1, r + 1, r, amb=0.3)
    if f.get('horns'):
        hn = c2.mat(f['horns'], 2)
        for dx in ((-1.0, 2.6) if view == 'side' else (-2.6, 2.6)): c2.face(c2.poly([(hc[0] + dx - 0.9, hc[1] - 2.6), (hc[0] + dx - 0.6, hc[1] - 5.6), (hc[0] + dx + 0.9, hc[1] - 2.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('crest'):
        cr = c2.mat(f['crest'], 2)
        for dx in (-3.0, 0.0): c2.face(c2.poly([(hc[0] + dx - 0.9, hc[1] - 2.8), (hc[0] + dx - 0.3, hc[1] - 6.0), (hc[0] + dx + 0.9, hc[1] - 3.0)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    layers.append(flat(c2))
    # 4. the near arm, hanging to the knee, three root-fingers
    c3 = SC(S, k, 5); bd, cp, gl = mt(c3)
    if view == 'side':
        base, el, hand = arm_pts(1, False); limb(c3, [base, el, hand], [1.8, 1.6, 1.4], bd); fingers(c3, hand, el, bd, False)
    else:
        for s_ in (-1, 1):
            base, el, hand = arm_pts(s_, False); limb(c3, [base, el, hand], [1.8, 1.6, 1.4], bd); fingers(c3, hand, el, bd, False)
    layers.append(flat(c3))
    return compose(layers)


def mycelid_frames(f, k=1.0):
    M = lambda **kw: mycelid(f, k, **kw)
    return [M(), M(bob=0.6, stoop=1.2),
            M(step=0.0), M(step=0.25, bob=-0.8), M(step=0.5), M(step=0.75, bob=-0.8),
            M(raise_=0.6, lean=-1.0, stoop=0.6), M(reach=0.75, lean=0.8, stoop=1.6), M(lean=-1.6, squint=True, stoop=0.4, bob=0.6),
            M(raise_=1.0, lean=-1.6, stoop=0.3), M(reach=0.5, lean=0.4, stoop=1.4),
            M(view='front'), M(view='front', step=1, bob=-0.8), M(view='back'), M(view='back', step=1, bob=-0.8)]


# ------------------------------------------------------------------ the morels: the Elder Morel (64) and the boss (96)
def morel(f, P, k=1.0, step=None, bob=0.0, lean=0.0, arms=0.0, raise_=0.0, slam=0.0, squint=False, mouth=0.0, view='side', capk=1.0, glow=1.0):
    """A walking morel. P: S, the stalk (w, h), the cap (w, h), the feet ('feet' 4 stubby root-feet or 'roots' 7 sprawling roots),
    the face ('simple' or 'old'), brackets, beard. arms: the root arms swing out; raise_: lifted high (wind-up); slam: brought down in
    front (strike); capk: the cap's squash (wind-up rears it back)."""
    S = P['S']; G = S - 3; layers = []
    cx = S * 0.46 + lean * 0.6; base = G + bob
    sw, sh_ = P['stalk']; cw, ch = P['cap']
    stalk_top = base - sh_; cap_base = stalk_top + 1.6
    def mt(c):
        return (c.mat(f['stem'], 3, f.get('stem_first', ramp_len(f['stem']) - 4)), c.mat(f['cap'], 3, f.get('cap_first')), c.mat(f['pit'], 2, f.get('pit_first', 0)),
                c.mat(f['glow'], 2, f.get('glow_first', ramp_len(f['glow']) - 3)))
    def root_arm(c, s_, far, stm):
        sh0 = (cx + s_ * sw * 0.55 + (0.6 if view == 'side' else 0.0), stalk_top + sh_ * P.get('arm_y', 0.28))
        if view == 'side': sh0 = (cx + (sw * 0.3 if not far else -sw * 0.3), stalk_top + sh_ * P.get('arm_y', 0.3))
        L = P['arm']
        if slam > 0: hand = (sh0[0] + L * 0.85 * slam + 1.0, sh0[1] + L * 0.55)
        elif raise_ > 0: hand = (sh0[0] + (2.0 if not far else -1.0), sh0[1] - L * 0.7 * raise_)
        else:
            sx = (1.0 + arms * 2.0) * (1 if (view == 'side' and not far) else (-1 if view == 'side' else s_))
            hand = (sh0[0] + sx * (2.2 if view == 'side' else 3.0), sh0[1] + L * (0.9 - 0.15 * arms))
        el = ((sh0[0] + hand[0]) / 2.0 + (1.6 if not far else -1.0) * (1 if view == 'side' else s_), (sh0[1] + hand[1]) / 2.0)
        m = limb(c, [sh0, el, hand], [P['arm_w'] + 0.4, P['arm_w'], P['arm_w'] * 0.8], stm, far=far)
        if P.get('fists'):                                          # a fist of three small mushrooms
            cp2 = c.mat(f['fist'], 3, f.get('fist_first', 1))
            for (dx, dy, r) in ((-1.4, 0.6, 1.8), (1.2, 0.8, 1.6), (0.0, 2.0, 1.9)):
                c.fill(c.rect(hand[0] + dx - 0.4, hand[1] + dy - 0.6, hand[0] + dx + 0.6, hand[1] + dy + 1.6), stm, 0.55)
                c.sphere(c.ellipse(hand[0] + dx, hand[1] + dy - 0.4, r, r * 0.8) & c.rect(0, 0, c.D, hand[1] + dy + 0.2), cp2, hand[0] + dx - 0.6, hand[1] + dy - 1.4, r + 0.8, r + 0.6, amb=0.3)
        else:                                                      # three rootlets
            dx, dy = hand[0] - el[0], hand[1] - el[1]; Ln = math.hypot(dx, dy) or 1; ux, uy = dx / Ln, dy / Ln
            for sp in (-0.55, 0.0, 0.55):
                a = math.atan2(uy, ux) + sp; c.thin_line([hand, (hand[0] + math.cos(a) * 2.8, hand[1] + math.sin(a) * 2.8)], PAL.col(f['stem'], 1 if far else 2), w=1)
        return m
    # 1. far arm, far feet or roots
    c0 = SC(S, k, 2); stm, capm_, pit, gw = mt(c0)
    if view == 'side': root_arm(c0, -1, True, stm)
    layers.append(flat(c0))
    # 2. the stalk with its feet or roots, the face on it, its brackets
    c1 = SC(S, k, 3); stm, capm_, pit, gw = mt(c1)
    if P['feet'] == 'feet':
        stp = 0.0 if step is None else step
        for j, dx in enumerate((-sw * 0.55, -sw * 0.18, sw * 0.18, sw * 0.55)):
            ph = (0.0, 0.5, 0.25, 0.75)[j]; a = (stp + ph) * 2 * math.pi
            up = max(0.0, math.sin(a)) * 1.2 if step is not None else 0.0
            fx = cx + dx * (1.0 if view != 'side' else 0.8) + (math.cos(a) * 1.2 if step is not None else 0.0)
            limb(c1, [(cx + dx * 0.7, base - 5.0), (fx, G - 1.2 - up)], [P['foot_w'] + 0.6, P['foot_w']], stm, far=(j in (0, 2) and view == 'side'))
    else:                                                          # seven heavy roots sprawling over the ground all round
        for j, (ang, ln) in enumerate(P['roots']):
            a = ang + (step or 0.0) * 0.0
            x0 = cx + math.cos(a) * sw * 0.5; y0 = base - 4.0
            x1 = x0 + math.cos(a) * ln; y1 = G - 1.0 - (0.0 if abs(math.cos(a)) > 0.3 else 0.6) - (0.8 if (step is not None and j % 2 == int((step or 0) * 4) % 2) else 0.0)
            far = math.sin(a) < 0
            limb(c1, [(x0, y0), ((x0 + x1) / 2.0, G - 2.6), (x1, y1)], [P['root_w'], P['root_w'] * 0.75, P['root_w'] * 0.4], stm, far=far)
            if P.get('little') and j in (1, 4, 6):                   # little glowing mushrooms on the roots
                lx, ly = (x0 + x1) / 2.0 + math.cos(a) * 1.4, G - 3.8
                c1.fill(c1.rect(lx - 0.4, ly, lx + 0.6, ly + 2.0), stm, 0.6)
                c1.sphere(c1.ellipse(lx, ly, 1.6, 1.1) & c1.rect(0, 0, S, ly + 0.4), gw, lx - 0.4, ly - 1, 2, 1.6, amb=0.6)
    stalk = c1.poly([(cx - sw * 0.62, base - 3.0), (cx + sw * 0.62, base - 3.0), (cx + sw * 0.5, stalk_top + 1.0), (cx - sw * 0.5, stalk_top + 1.0)])
    stalk |= c1.ellipse(cx, base - 3.6, sw * 0.66, 2.6)
    c1.cylinder(stalk, stm, cx - sw * 0.65, cx + sw * 0.65, amb=0.28)
    for i in range(-2, 3):                                         # wrinkled lengthwise
        x = cx + i * sw * 0.2 + 0.4
        c1.add(c1.rect(x, stalk_top + 3.0 + abs(i) * 1.6, x + 0.8, base - 5.0 - abs(i) * 1.2) & stalk, -0.12)
    if P.get('brackets'):                                          # bracket fungi up both sides of the stalk, like steps
        bk = c1.mat(f['bracket'], 3, f.get('bracket_first', 1))
        for (side_, dy, r) in P['brackets']:
            x = cx + side_ * sw * 0.55; y = stalk_top + dy
            if view == 'back' or view == 'front' or side_ > 0 or True:
                pm = c1.ellipse(x + side_ * r * 0.5, y, r, r * 0.5) & c1.rect(0, y - r, S, y + 0.6)
                c1.sphere(pm, bk, x - r * 0.4, y - r * 0.6, r * 1.3, r, amb=0.3)
                c1.fill(c1.rect(x + side_ * r * 0.5 - r + 0.5, y - 0.2, x + side_ * r * 0.5 + r - 0.5, y + 0.6) & c1.ellipse(x + side_ * r * 0.5, y, r + 0.4, r), c1.mat(f['stem'], 2, ramp_len(f['stem']) - 2), 0.7)
    if view != 'back':
        fx_ = cx + (sw * 0.18 if view == 'side' else 0.0); fy = stalk_top + sh_ * P['face_y']
        if P['face'] == 'old':                                     # sunken hollows with a green light, heavy brow folds, a knob of a nose, a sad mouth
            for s_ in (-1, 1):                                     # sunken hollows, a small green light deep in each
                ex = fx_ + s_ * sw * 0.24
                c1.fill(c1.ellipse(ex, fy, 2.8, 2.2), c1.mat(f.get('hollow', 'bark_dark'), 1, 1), 0.3)
                if not squint:
                    gl_ = c1.mat(f['eye'][0], 2, ramp_len(f['eye'][0]) - 2); c1.fill(c1.ellipse(ex, fy + 0.3, 1.2, 1.0), gl_, 0.8)
                else: c1.fill(c1.rect(ex - 2, fy, ex + 2, fy + 0.8), c1.mat('ink', 1, 1), 0.3)
                c1.fill(c1.poly([(ex - 3.6, fy - 3.2), (ex + 3.2, fy - 3.6 + s_ * 0.8), (ex + 3.0, fy - 2.0), (ex - 3.2, fy - 1.8)]), stm, 0.5)   # heavy brow folds
            c1.sphere(c1.ellipse(fx_ + 0.4, fy + 3.6, 1.8, 3.0), stm, fx_ - 1.0, fy + 1.6, 3.0, 3.6, amb=0.5)        # a long knob of a nose
            mw = 3.4 + mouth * 1.4
            if mouth > 0.3: c1.fill(c1.ellipse(fx_, fy + 8.0 + mouth, mw, 0.8 + mouth * 1.4), c1.mat('ink', 2, 0), 0.3)
            else:
                for (x, y) in line_pts(c1.X(fx_ - mw), c1.Y(fy + 8.0), c1.X(fx_ + mw), c1.Y(fy + 8.0)): Canvas.put(c1, x, y, PAL.col('ink', 1))
                Canvas.put(c1, int(c1.X(fx_ - mw - 0.6)), int(c1.Y(fy + 8.8)), PAL.col('ink', 1)); Canvas.put(c1, int(c1.X(fx_ + mw + 0.6)), int(c1.Y(fy + 8.8)), PAL.col('ink', 1))
            bd_ = c1.mat(f['beard'], 2, f.get('beard_first', ramp_len(f['beard']) - 3))   # the beard of pale threads, in locks
            for i in range(-2, 3):
                x = fx_ + i * 2.2; L = 6.0 + (2.4 - abs(i) * 0.9)
                c1.sphere(c1.poly([(x - 1.0, fy + 9.6), (x + 1.0, fy + 9.6), (x + 0.3, fy + 9.6 + L), (x - 0.3, fy + 9.6 + L)]), bd_, x - 1, fy + 8, 3, L, amb=0.45)
        else:
            for s_ in (-1, 1):
                ex = fx_ + s_ * sw * 0.18
                c1.fill(c1.ellipse(ex, fy, 1.5, 1.5), c1.mat('ink', 1, 1), 0.3)
                if not squint: c1.put(ex, fy, PAL.col(*f['eye']))
            c1.fill(c1.ellipse(fx_, fy + 4.0 + mouth, 1.6, 1.0 + mouth), c1.mat('ink', 1, 0), 0.2)
    layers.append(flat(c1))
    # 3. the cap: a tall cone, honeycombed, glowing pits; rears back as it winds up
    c2 = SC(S, k, 4); stm, capm_, pit, gw = mt(c2)
    tilt_x = -1.0 * (1 - capk) * 4 + lean * 0.3
    ctop = cap_base - ch * capk
    capm = c2.poly([(cx - cw, cap_base), (cx - cw * 0.98, cap_base - ch * 0.35 * capk), (cx - cw * 0.6 + tilt_x * 0.5, cap_base - ch * 0.75 * capk), (cx + tilt_x - 0.6, ctop), (cx + tilt_x + 0.6, ctop), (cx + cw * 0.6 + tilt_x * 0.5, cap_base - ch * 0.75 * capk), (cx + cw * 0.98, cap_base - ch * 0.35 * capk), (cx + cw, cap_base)])
    capm |= c2.ellipse(cx, cap_base - 1.0, cw, 2.4)
    c2.sphere(capm, capm_, cx - cw * 0.5, cap_base - ch * 0.8, cw * 1.6, ch * 1.2, amb=0.3)
    P_PIT[:] = P.get('pit', [0.42, 0.36])
    honeycomb(c2, capm & ~c2.rect(0, cap_base - 0.6, S, S), cx + tilt_x * 0.4, cap_base - ch * capk * 0.48, cw * 0.85, ch * capk * 0.5, capm_, pit,
              glow=gw if glow > 0 else None, rows=P['rows'], cols=P['cols'], glow_every=(2 if glow > 1.5 else P.get('glow_every', 5)))
    if f.get('horns'):
        hn = c2.mat(f['horns'], 2)
        for s_ in (-1, 1): c2.face(c2.poly([(cx + s_ * cw * 0.5 - 1, cap_base - ch * 0.45), (cx + s_ * (cw * 0.5 + 2.4), cap_base - ch * 0.45 - 4.0), (cx + s_ * cw * 0.5 + 1, cap_base - ch * 0.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('crest'):
        cr = c2.mat(f['crest'], 2)
        for dy in (0.3, 0.6): c2.face(c2.poly([(cx - cw * 0.7, cap_base - ch * dy), (cx - cw - 2.6, cap_base - ch * dy - 1.6), (cx - cw * 0.72, cap_base - ch * dy - 2.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    layers.append(flat(c2))
    # 4. the near arm
    c3 = SC(S, k, 5); stm, capm_, pit, gw = mt(c3)
    if view == 'side': root_arm(c3, 1, False, stm)
    else:
        for s_ in (-1, 1): root_arm(c3, s_, view == 'back', stm)
    layers.append(flat(c3))
    if P.get('small_foot') and view != 'back':                     # small mushrooms at its foot, rooted to it
        c4 = SC(S, k, 6); stm, capm_, pit, gw = mt(c4); sm_ = c4.mat(f['fist'], 3, f.get('fist_first', 1))
        for (dx, ht, r) in ((-sw * 0.7, 2.4, 1.6), (sw * 0.75, 1.8, 1.3)):
            x = cx + dx; y = G - 1.0
            c4.fill(c4.rect(x - 0.4, y - ht, x + 0.6, y), stm, 0.6)
            c4.sphere(c4.ellipse(x, y - ht, r, r * 0.8) & c4.rect(0, 0, S, y - ht + 0.4), sm_, x - 0.6, y - ht - 1, r + 0.6, r, amb=0.3)
        layers.append(flat(c4))
    return compose(layers)


def morel_frames(f, P, k=1.0):
    M = lambda **kw: morel(f, P, k, **kw)
    return [M(), M(bob=0.6, arms=0.2, glow=0.0),
            M(step=0.0), M(step=0.25, bob=-0.8, arms=0.2), M(step=0.5), M(step=0.75, bob=-0.8, arms=0.2),
            M(raise_=0.6, lean=-1.0, capk=0.94, glow=2.0), M(slam=0.7, lean=0.8, mouth=1.0), M(lean=-1.6, squint=True, arms=-0.4, capk=0.96, bob=0.6, glow=0.0),
            M(raise_=1.0, lean=-1.6, capk=0.9, mouth=0.6, glow=2.0), M(slam=0.45, lean=0.4, mouth=0.4),       # the wind-ups light up the cap: the telegraph
            M(view='front'), M(view='front', step=0.5, bob=-0.8), M(view='back'), M(view='back', step=0.5, bob=-0.8)]


# ------------------------------------------------------------------ the spore hulk (64)
def hulk(f, k=1.0, step=None, bob=0.0, lean=0.0, punch=0.0, raise_=0.0, squint=False, view='side', crouch=0.0):
    S = 64; G = 61; layers = []
    cx = 29.0 + lean; base = G + bob + crouch
    hip_y = base - 12.0; sh_y = base - 30.0
    def mt(c):
        return (c.mat(f['stem'], 3, f.get('stem_first', ramp_len(f['stem']) - 4)), c.mat(f['cap'], 4, f.get('cap_first')), c.mat(f['gill'], 2, f.get('gill_first', ramp_len(f['gill']) - 3)),
                c.mat(f['spot'], 2, f.get('spot_first', ramp_len(f['spot']) - 3)))
    def arm(c, s_, far, stm, cp):
        sh0 = (cx + (3.6 if not far else -3.0) if view == 'side' else cx + s_ * 9.0, sh_y + 4.4)
        if punch > 0 and not far: fist = (sh0[0] + 10.0 * punch, sh0[1] + 6.0 - 3.0 * punch)
        elif raise_ > 0 and not far: fist = (sh0[0] - 1.0, sh0[1] - 9.0 * raise_)
        else: fist = (sh0[0] + (2.0 if view == 'side' else s_ * 1.6) + (0.0 if not far else -1.0), sh0[1] + 15.0)
        el = ((sh0[0] + fist[0]) / 2.0 + (2.0 if view == 'side' else s_ * 1.6), (sh0[1] + fist[1]) / 2.0)
        m = limb(c, [sh0, el, fist], [7.0, 6.2, 5.4], stm, far=far, shade='cyl')
        for dx in (-1.6, 1.4):                                                   # fused stems: a groove down the arm
            c.add(seg_mask(c, (sh0[0] + dx * 0.6, sh0[1] + 1), (fist[0] + dx * 0.5, fist[1] - 2), 0.8) & m, -0.14)
        fm = c.ellipse(fist[0], fist[1] + 1.0, 4.4, 3.4) & c.rect(0, 0, S, fist[1] + 2.2)        # the fist: a round mushroom cap
        c.sphere(fm, cp, fist[0] - 1.6, fist[1] - 1.6, 5.4, 4.4, amb=0.3 if not far else 0.12)
        return fist
    c0 = SC(S, k, 2); stm, cp, gl, sp = mt(c0)
    if view == 'side': arm(c0, -1, True, stm, cp)
    layers.append(flat(c0))
    c1 = SC(S, k, 3); stm, cp, gl, sp = mt(c1)
    if view == 'side':
        walk_legs(c1, (cx - 3.0, hip_y), (cx + 2.4, hip_y), G, step if step is not None else 0.0, stm, 6.4, 12, stride=3.0 if step is not None else 1.4, lift=1.8 if step is not None else 0.0, feet=3.2, knee_fwd=0.6)
    else:
        for s_ in (-1, 1):
            up = 1.2 if (step and s_ > 0) else 0.0
            limb(c1, [(cx + s_ * 4.0, hip_y), (cx + s_ * 4.6, G - 1.6 - up)], [6.6, 6.2], stm, shade='cyl')
    body = c1.ellipse(cx, (hip_y + sh_y) / 2.0 + 1.0, 9.4, 12.0)
    c1.sphere(body, stm, cx - 4, sh_y + 2, 12, 15, amb=0.3)
    for i in (-2, 0, 2):                                                         # pale and ribbed
        x = cx + i * 2.6
        c1.add(seg_mask(c1, (x, sh_y + 4), (x + i * 0.3, hip_y + 2), 0.9) & body, -0.12)
    layers.append(flat(c1))
    c2 = SC(S, k, 4); stm, cp, gl, sp = mt(c2)
    capc = (cx + (1.6 if view == 'side' else 0.0), sh_y - 3.0)
    capm = c2.ellipse(capc[0], capc[1], 17.0, 9.0) & c2.rect(0, 0, S, capc[1] + 2.4)
    capm |= c2.ellipse(capc[0], capc[1] + 1.6, 17.0, 2.6)
    c2.sphere(capm, cp, capc[0] - 4, capc[1] - 5, 18, 11, amb=0.18)
    if view != 'back':
        c2.fill(c2.ellipse(capc[0], capc[1] + 3.2, 14.0, 1.8) & c2.rect(0, capc[1] + 2.4, S, S), gl, 0.55)            # the gills
        face_layer = True
    for (dx, dy, r) in ((-9.0, -3.0, 2.2), (-2.4, -6.0, 2.0), (5.0, -4.6, 2.4), (11.0, -1.6, 1.8)):   # pale spots
        c2.fill(c2.ellipse(capc[0] + dx, capc[1] + dy, r, r * 0.8) & capm, sp, 0.7)
    for dx in (-5.0, 0.0, 5.0):                                                  # three short pale chimneys
        x = capc[0] + dx; y = capc[1] - 8.6 + abs(dx) * 0.16
        ch_m = c2.rect(x - 1.1, y - 3.0, x + 1.2, y + 1.0)
        c2.cylinder(ch_m, stm, x - 1.1, x + 1.2, amb=0.35)
        c2.fill(c2.rect(x - 0.6, y - 3.0, x + 0.7, y - 2.2), stm, 0.1)
    for s_ in ((-1, 1) if view != 'side' else (1, -1)):                          # a smaller cap on each shoulder like a pauldron
        px_ = cx + s_ * (8.4 if view != 'side' else 4.0) + (2.6 if view == 'side' and s_ > 0 else 0.0)
        if view == 'side' and s_ < 0: continue
        pm = c2.ellipse(px_, sh_y + 2.6, 4.2, 2.8) & c2.rect(0, 0, S, sh_y + 3.8)
        c2.sphere(pm, cp, px_ - 1.6, sh_y + 0.6, 5, 3.4, amb=0.3)
    if f.get('horns'):
        hn = c2.mat(f['horns'], 2)
        for s_ in (-1, 1): c2.face(c2.poly([(capc[0] + s_ * 8 - 1.2, capc[1] - 6.4), (capc[0] + s_ * 9.6, capc[1] - 11.0), (capc[0] + s_ * 8 + 1.2, capc[1] - 6.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c2))
    c3 = SC(S, k, 5); stm, cp, gl, sp = mt(c3)
    if view == 'side': arm(c3, 1, False, stm, cp)
    else:
        for s_ in (-1, 1): arm(c3, s_, False, stm, cp)
    if view == 'back':                                                           # little caps in a line down its back
        for i in range(4):
            y = sh_y + 4.0 + i * 4.2; c3.sphere(c3.ellipse(cx, y, 2.2, 1.4) & c3.rect(0, 0, S, y + 0.8), cp, cx - 1, y - 1, 2.6, 1.8, amb=0.3)
    layers.append(flat(c3))
    if view != 'back':                                                           # under the rim, in its shadow, two round glowing eyes (in front of the shoulder)
        c4 = SC(S, k, 6); stm, cp, gl, sp = mt(c4)
        ex = capc[0] + (6.4 if view == 'side' else 0.0); ey = capc[1] + 4.6
        c4.fill(c4.ellipse(ex, ey, 4.6, 1.8) & c4.rect(0, capc[1] + 3.4, S, S), stm, 0.08)
        ey_m = c4.mat(f['eyes'], 2, f.get('eyes_first', ramp_len(f['eyes']) - 3))
        for s_ in (-1, 1):
            x = ex + s_ * 2.0
            if squint: c4.fill(c4.rect(x - 1.0, ey, x + 1.0, ey + 0.8), c4.mat('ink', 1, 0), 0.2)
            else: c4.fill(c4.ellipse(x, ey + 0.2, 1.1, 1.0), ey_m, 0.8)
        layers.append(flat(c4))
    return compose(layers)


def hulk_frames(f, k=1.0):
    H = lambda **kw: hulk(f, k, **kw)
    return [H(), H(bob=0.6),
            H(step=0.0), H(step=0.25, bob=-1.0), H(step=0.5), H(step=0.75, bob=-1.0),
            H(raise_=0.6, lean=-1.0, crouch=0.6), H(punch=1.0, lean=2.0), H(lean=-2.0, squint=True, bob=0.6),
            H(raise_=1.0, lean=-1.6, crouch=1.0), H(punch=0.6, lean=1.0),
            H(view='front'), H(view='front', step=1, bob=-1.0), H(view='back'), H(view='back', step=1, bob=-1.0)]


SPECIES = {}
CAPLING_FORMS = [
    {'name': 'common', 'stem': 'fur_cream', 'cap': 'water_teal', 'cap_first': 3, 'gill': 'foam', 'spot': ('foam', 1), 'glow': 'magic_teal', 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'stem': 'fur_cream', 'cap': 'leaf', 'cap_first': 2, 'gill': 'snow', 'spot': ('magic_green', 4), 'glow': 'magic_green', 'eye': ('ink', 0)},
    {'name': 'Pale', 'stem': 'petal_white', 'cap': 'snow', 'cap_first': 3, 'gill': 'foam', 'spot': ('magic_teal', 3), 'glow': 'magic_teal', 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'stem': 'clay', 'stem_first': 2, 'cap': 'barrens', 'cap_first': 2, 'gill': 'cloth_orange', 'spot': ('fire', 4), 'glow': 'fire', 'eye': ('ink', 0), 'crest': 'fire'},
    {'name': 'Gilded', 'stem': 'petal_yellow', 'cap': 'gold', 'cap_first': 2, 'gill': 'salt', 'spot': ('foam', 2), 'glow': 'magic_gold', 'eye': ('ink', 0), 'horns': 'marble'},
]
SHAMBLER_FORMS = [
    {'name': 'common', 'stalk': 'leaf', 'stalk_first': 2, 'leaf': 'leaf', 'leaf_first': 2, 'petal': 'cloth_pink', 'petal_first': 1, 'centre': 'petal_yellow', 'centre_first': 1},
    {'name': 'Wildmark', 'stalk': 'leaf_dark', 'stalk_first': 2, 'leaf': 'leaf_dark', 'leaf_first': 2, 'petal': 'magic_pink', 'petal_first': 0, 'centre': 'petal_yellow', 'centre_first': 1},
    {'name': 'Pale', 'stalk': 'cloth_green', 'stalk_first': 2, 'leaf': 'cloth_green', 'leaf_first': 2, 'petal': 'petal_white', 'petal_first': 1, 'centre': 'sand', 'centre_first': 4},
    {'name': 'Storm', 'stalk': 'cloth_navy', 'stalk_first': 1, 'leaf': 'cloth_navy', 'leaf_first': 2, 'petal': 'petal_violet', 'petal_first': 1, 'centre': 'magic_gold', 'centre_first': 1, 'crest': 'petal_yellow'},
    {'name': 'Gilded', 'stalk': 'brass', 'stalk_first': 1, 'leaf': 'brass', 'leaf_first': 2, 'petal': 'gold', 'petal_first': 2, 'centre': 'salt', 'centre_first': 1, 'horns': 'marble'},
]
MYCELID_FORMS = [
    {'name': 'common', 'body': 'fur_cream', 'first': 1, 'cap': 'petal_violet', 'cap_first': 1, 'gill': 'fur_cream', 'eye': ('magic_violet', 3)},
    {'name': 'Wildmark', 'body': 'stone_warm', 'first': 2, 'cap': 'cloth_purple', 'cap_first': 1, 'gill': 'fur_cream', 'eye': ('magic_violet', 3)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 0, 'cap': 'adamant', 'cap_first': 3, 'gill': 'petal_white', 'eye': ('petal_red', 2)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 2, 'cap': 'cloth_navy', 'cap_first': 1, 'gill': 'petal_yellow', 'eye': ('petal_yellow', 3), 'crest': 'petal_yellow'},
    {'name': 'Gilded', 'body': 'petal_yellow', 'first': 1, 'cap': 'gold', 'cap_first': 2, 'gill': 'salt', 'eye': ('ink', 0), 'horns': 'marble'},
]
MOREL = dict(S=64, stalk=(9.0, 22.0), cap=(9.6, 20.0), feet='feet', foot_w=3.4, arm=13.0, arm_w=2.2, face='simple', face_y=0.42, rows=6, cols=4, small_foot=True, pit=[0.55, 0.45])
BOSS_MOREL = dict(S=96, stalk=(17.0, 36.0), cap=(18.0, 42.0), feet='roots', root_w=5.6, roots=((0.15, 18.0), (0.6, 14.0), (1.2, 10.0), (2.0, 12.0), (2.6, 16.0), (3.3, 14.0), (2.9, 10.0)),
                  arm=20.0, arm_w=4.6, fists=True, face='old', face_y=0.2, pit=[0.62, 0.5], arm_y=0.62, brackets=((-1, 14.0, 4.0), (-1, 22.0, 3.4), (1, 18.0, 4.2), (1, 26.0, 3.6)), rows=8, cols=5, glow_every=4, little=True)
MOREL_FORMS = [
    {'name': 'common', 'stem': 'fur_cream', 'cap': 'adamant', 'cap_first': 2, 'pit': 'adamant', 'pit_first': 0, 'glow': 'magic_teal', 'fist': 'adamant', 'fist_first': 2, 'eye': ('magic_teal', 3)},
    {'name': 'Wildmark', 'stem': 'fur_cream', 'cap': 'cloth_purple', 'cap_first': 1, 'pit': 'cloth_purple', 'pit_first': 0, 'glow': 'magic_teal', 'fist': 'cloth_purple', 'fist_first': 1, 'eye': ('magic_teal', 3)},
    {'name': 'Dusk', 'stem': 'ui_slate', 'stem_first': 2, 'cap': 'obsidian', 'cap_first': 1, 'pit': 'obsidian', 'pit_first': 0, 'glow': 'magic_blue', 'fist': 'obsidian', 'fist_first': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Frost', 'stem': 'snow', 'stem_first': 3, 'cap': 'ice', 'cap_first': 0, 'pit': 'water', 'pit_first': 3, 'glow': 'foam', 'fist': 'ice', 'fist_first': 1, 'eye': ('cloth_navy', 0), 'crest': 'crystal_blue'},
    {'name': 'Gilded', 'stem': 'petal_yellow', 'cap': 'gold', 'cap_first': 2, 'pit': 'brass', 'pit_first': 0, 'glow': 'salt', 'fist': 'gold', 'fist_first': 2, 'eye': ('ink', 0), 'horns': 'marble'},
]
BOSS_MOREL_FORMS = [
    {'name': 'common', 'stem': 'fur_cream', 'cap': 'adamant', 'cap_first': 2, 'pit': 'adamant', 'pit_first': 0, 'glow': 'magic_green', 'fist': 'petal_violet', 'fist_first': 1, 'bracket': 'cloth_purple', 'bracket_first': 1, 'beard': 'salt', 'eye': ('magic_green', 3)},
    {'name': 'Wildmark', 'stem': 'fur_cream', 'cap': 'leaf_blossom', 'cap_first': 1, 'pit': 'leaf_blossom', 'pit_first': 0, 'glow': 'magic_green', 'fist': 'leaf_blossom', 'fist_first': 2, 'bracket': 'cloth_pink', 'bracket_first': 1, 'beard': 'salt', 'eye': ('magic_green', 3)},
    {'name': 'Dusk', 'stem': 'ui_slate', 'stem_first': 2, 'cap': 'obsidian', 'cap_first': 1, 'pit': 'obsidian', 'pit_first': 0, 'glow': 'magic_green', 'fist': 'leaf', 'fist_first': 2, 'bracket': 'obsidian', 'bracket_first': 2, 'beard': 'ui_slate', 'eye': ('petal_yellow', 3)},
    {'name': 'Frost', 'stem': 'snow', 'stem_first': 3, 'cap': 'water', 'cap_first': 4, 'pit': 'water', 'pit_first': 1, 'glow': 'foam', 'fist': 'ice', 'fist_first': 1, 'bracket': 'ice', 'bracket_first': 0, 'beard': 'snow', 'eye': ('magic_blue', 3), 'crest': 'crystal_blue'},
    {'name': 'Gilded', 'stem': 'petal_yellow', 'cap': 'gold', 'cap_first': 2, 'pit': 'brass', 'pit_first': 0, 'glow': 'salt', 'fist': 'gold', 'fist_first': 2, 'bracket': 'brass', 'bracket_first': 1, 'beard': 'salt', 'eye': ('magic_gold', 3), 'horns': 'marble'},
]
HULK_FORMS = [
    {'name': 'enemy', 'stem': 'fur_cream', 'stem_first': 1, 'cap': 'cloth_red', 'cap_first': 0, 'gill': 'fur_cream', 'spot': 'fur_cream', 'eyes': 'magic_gold'},
]
SPECIES.update({'elder_morel': (MOREL, MOREL_FORMS, morel_frames), 'boss_fungal': (BOSS_MOREL, BOSS_MOREL_FORMS, morel_frames),
                'foe_sporehulk': (None, HULK_FORMS, lambda f, P, k=1.0: hulk_frames(f, k))})
SPECIES.update({'glow_capling': (None, CAPLING_FORMS, lambda f, P, k=1.0: capling_frames(f, k)), 'bloom_shambler': (None, SHAMBLER_FORMS, lambda f, P, k=1.0: shambler_frames(f, k)),
                'mycelid': (None, MYCELID_FORMS, lambda f, P, k=1.0: mycelid_frames(f, k))})


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
