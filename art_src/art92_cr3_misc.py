# 0.92.0 (cr3): the rest of the Drylands' beasts.
# DOME TORTOISE (Sunscar Dunes, 64 px): a high domed tan shell of plates divided by grooves with a ring of rim plates, flat underneath,
#   four thick straight elephant-like legs with blunt claws, a wrinkled neck, a beaked mouth, small eyes, a garden on top (green tufts
#   and a pink flower). It slams: the front rears up, then comes down hard.
# BURROW PUP (prairie_pup, Stormcrag Steppe, 32 px): a bolt-upright little sentry: a plump pear-shaped sandy body widest at the hips, a
#   pale belly and cheeks, short hind legs with flat feet, two short arms held together on the chest, a round head with no neck, a blunt
#   muzzle, a dark nose, eyes high on the sides, two small round ears set low, a thin short tail with a dark tip. It stands guard, and
#   runs on all fours.
# PRICKLE WALKER (Sunscar Dunes, 48 px): one tall ribbed green saguaro column with a rounded top, a row of pale spines down each rib, two
#   arms leaving the trunk sideways then turning up at an elbow (at different heights), a pink flower on the crown, a face on the trunk
#   (dark eyes, a small mouth), two stubby root feet. It throws spines.
# DUST DEVIL (Stormcrag Steppe, 32 px, floats): a spinning funnel of dust standing on its point, widening upward in stacked offset turns,
#   a ragged top, two bright angry eyes under a slanted brow, two wisps of dust for arms, sandy with paler bands.
# TAR SLIME (Bone Barrens, 32 px): a low glossy black dome much wider than tall with a skirt of thick drips, two pale eyes set wide, fat
#   bubbles on its top, one long bone standing out of its back at an angle and a curved rib beside it, a pale sheen across the top.
# GRAVE WISP (foe_gravewisp, an enemy of the Bone Barrens, 32 px, floats): a false light over the dunes: a cold teal flame with a bright
#   core and two dark hollow eyes, its tail curling away beneath it.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you,
# 13-14 away. Side frames face right.
from art92_cr3_rig import *


# ------------------------------------------------------------------ the dome tortoise
def shell_plates(c, polys, mask, mat, center, radius):
    """A tortoise's dome as plates: each scute one flat face lit by where it sits on the dome (so neighbours differ in tone with a crisp
    edge, like the facets of a cut stone), each with a lighter boss at its upper left, and a groove one tone darker along every seam."""
    from scipy import ndimage
    cx_, cy_ = c.X(center[0]), c.Y(center[1]); rx, ry = radius[0] * c.k, radius[1] * c.k
    groove = np.zeros_like(mask)
    for pts in polys:
        pm = c.poly(pts) & mask
        if not pm.any(): continue
        ys, xs = np.nonzero(pm); px, py = xs.mean() + 0.5, ys.mean() + 0.5
        nx = np.clip((px - cx_) / rx, -0.95, 0.95); ny = np.clip((py - cy_) / ry, -0.95, 0.95); nz = math.sqrt(max(0.05, 1 - nx * nx - ny * ny))
        n = np.array([nx, ny, nz]); n /= np.linalg.norm(n); L = 0.24 + 0.76 * max(0.0, float(n @ LIGHT))
        sel = pm & ~c.lock; c.m[sel] = mat; c.l[sel] = L
        d = ndimage.distance_transform_edt(pm); groove |= pm & (d <= 1.0)
        boss = pm & (d >= 2.0)
        if boss.any():
            bys, bxs = np.nonzero(boss); b = boss & (np.mgrid[0:c.h, 0:c.w][0] <= bys.min() + 1) & (np.mgrid[0:c.h, 0:c.w][1] <= bxs.min() + (bxs.max() - bxs.min()) // 2)
            c.l[b & ~c.lock] = L + 0.16
    # a groove only where two plates meet: one pixel, the darker of the pair
    grown = np.zeros_like(mask)
    for pts in polys: grown |= ndimage.binary_dilation(c.poly(pts) & mask) & ~(c.poly(pts) & mask) & mask
    g = groove & grown & ~c.lock
    c.l[g] = np.maximum(0.05, c.l[g] - 0.3)


def tortoise_side(f, P, k=1.0, body=(0, 0), step=0, head=(0, 0), tuck=0.0, rear=0.0, squint=False, mouth=0.0):
    """step: walk phase 0-4; tuck: the head drawn into the shell (hurt); rear: the front of the shell lifted (the slam's wind-up)."""
    S = 64; G = 61; bx, by = body[0], body[1]; layers = []
    cx, cy = 31.0 + bx, 51.0 + by
    rf = rear * 4.0                                                       # how far the front end rises
    ph = [(0, 0, 0, 0), (2, -2, -2, 2), (0, 0, 0, 0), (-2, 2, 2, -2), (0, 0, 0, 0)][step]
    lf = [(0, 0, 0, 0), (1.5, 0, 0, 1.5), (0, 0, 0, 0), (0, 1.5, 1.5, 0), (0, 0, 0, 0)][step]
    def tleg(c_, mat, cl, x, top, dx, up, far, front):
        foot = (x + dx, G - 1.6 - up)                                     # the round foot's middle: its sole on the feet row (0.92.0 fix: it sank 2 px)
        m = limb(c_, [(x, top), (x + dx * 0.5, (top + foot[1]) / 2.0), foot], [P['leg_w'] + 0.8, P['leg_w'] + 0.4, P['leg_w'] + 0.8], mat, far=far)
        for j in range(3): c_.put(foot[0] - 1.6 + j * 1.4 + 1.0, foot[1] + 1.6, PAL.col(f['claw'], 3 if not far else 2))
        return m
    c0 = SC(S, k, 2); sk0 = c0.mat(f['skin'], 3, f.get('skin_first')); cl0 = c0.mat(f['claw'], 2, f.get('claw_first'))
    tleg(c0, sk0, cl0, cx + 8.6, cy + 3 - rf, ph[2], lf[2] + rf * 0.8, True, True); tleg(c0, sk0, cl0, cx - 9.4, cy + 3, ph[3], lf[3], True, False)
    layers.append(flat(c0))
    c = SC(S, k, 4); sh = c.mat(f['shell'], 4, f.get('first')); rim = c.mat(f['rim'], 2, f.get('rim_first')); sk = c.mat(f['skin'], 3, f.get('skin_first'))
    gr = c.mat(f['groove'], 2, f.get('groove_first')); cl = c.mat(f['claw'], 2, f.get('claw_first'))
    # tail stub, neck and head (behind the shell's front rim), the near legs
    c.sphere(c.poly([(cx - 15.4, cy + 2.0), (cx - 18.6, cy + 4.4), (cx - 14.6, cy + 4.6)]), sk, cx - 16, cy + 2, 3, 3)
    hx, hy = cx + 17.0 + head[0] - tuck * 6.0, cy + 1.0 + head[1] - rf * 0.9
    if tuck < 0.95:
        nk = c.poly([(cx + 11.0, cy - 1.0 - rf * 0.7), (hx - 1.4, hy - 2.6), (hx + 0.4, hy + 2.2), (cx + 11.0, cy + 4.6 - rf * 0.7)]); c.sphere(nk, sk, cx + 12, cy - 1, 5, 4)
        for j in range(2): c.fill(c.rect(cx + 12.6 + j * 2.0, cy + 0.4 - rf * 0.7, cx + 13.0 + j * 2.0, cy + 3.4 - rf * 0.7) & nk, sk, 0.28)     # wrinkles
        skull = c.ellipse(hx, hy, 3.2, 2.6); c.sphere(skull, sk, hx - 1, hy - 1.2, 3.6, 3.2)
        bk = c.poly([(hx + 1.6, hy - 1.4), (hx + 4.0, hy + 0.2), (hx + 3.2, hy + 1.6 + mouth), (hx + 1.0, hy + 2.0)]); c.face(bk, sk, (0.2, -0.3, 0.9), amb=0.4)
        if mouth > 0.2: c.fill(c.poly([(hx + 1.4, hy + 0.9), (hx + 3.6, hy + 0.8), (hx + 3.0, hy + 1.4 + mouth)]), c.mat('petal_red', 2, 1), 0.3)
        ex, ey = hx + 0.8, hy - 0.6
        if squint: c.put(ex - 1, ey, PAL.col('ink', 1)); c.put(ex, ey, PAL.col('ink', 1))
        else: c.put(ex, ey, PAL.col(*f['eye']))
    tleg(c, sk, cl, cx + 11.0, cy + 3 - rf, ph[0], lf[0] + rf * 0.8, False, True); tleg(c, sk, cl, cx - 7.4, cy + 3, ph[1], lf[1], False, False)
    # the shell: a high dome over a flat rim, tilted up at the front when it rears
    t_ = -rear * 0.12
    def rot(p): return (cx + (p[0] - cx) * math.cos(t_) - (p[1] - cy) * math.sin(t_), cy + (p[0] - cx) * math.sin(t_) + (p[1] - cy) * math.cos(t_))
    dome = [rot((cx + 16.0 * math.cos(a_), cy + 2.4 - 15.0 * math.sin(a_) ** 0.9)) for a_ in np.linspace(0, math.pi, 24)]
    dm = c.poly(dome + [rot((cx - 16.0, cy + 4.0)), rot((cx + 16.0, cy + 4.0))])
    c.sphere(dm, sh, cx - 5, cy - 9 - rf * 0.5, 19, 15)
    rimm = c.poly([rot((cx - 16.6, cy + 1.2)), rot((cx + 16.6, cy + 1.2)), rot((cx + 16.0, cy + 4.6)), rot((cx - 16.0, cy + 4.6))]); c.sphere(rimm, rim, cx - 4, cy + 1, 18, 3, amb=0.32)
    crease_plates(c, [[rot((cx - 17 + j * 4.9, cy + 0.8)), rot((cx - 17 + (j + 1) * 4.9, cy + 0.8)), rot((cx - 17 + (j + 1) * 4.9, cy + 5)), rot((cx - 17 + j * 4.9, cy + 5))] for j in range(7)], rimm & (c.m == rim))   # the rim plates
    # the plates of the dome: each scute a plate of its own, meeting its neighbours in a crease
    V = [(cx - 4.0, cy - 4.6), (cx + 3.4, cy - 4.6), (cx - 10.4, cy - 2.4), (cx + 10.4, cy - 2.6)]
    plates = [[(cx - 4.0, cy - 4.6), (cx - 6.2, cy - 16), (cx + 5.6, cy - 16), (cx + 3.4, cy - 4.6)],                          # the crown plate
              [(cx - 4.0, cy - 4.6), (cx - 6.2, cy - 16), (cx - 16, cy - 12), (cx - 10.4, cy - 2.4)],                         # behind it
              [(cx + 3.4, cy - 4.6), (cx + 5.6, cy - 16), (cx + 16, cy - 12), (cx + 10.4, cy - 2.6)],                         # in front
              [(cx - 4.0, cy - 4.6), (cx + 3.4, cy - 4.6), (cx + 3.2, cy + 1.4), (cx - 3.6, cy + 1.4)],                       # the low middle plate
              [(cx - 4.0, cy - 4.6), (cx - 10.4, cy - 2.4), (cx - 11.4, cy + 1.4), (cx - 3.6, cy + 1.4)],
              [(cx + 3.4, cy - 4.6), (cx + 10.4, cy - 2.6), (cx + 11.6, cy + 1.4), (cx + 3.2, cy + 1.4)],
              [(cx - 10.4, cy - 2.4), (cx - 16, cy - 12), (cx - 17, cy + 1.4), (cx - 11.4, cy + 1.4)],
              [(cx + 10.4, cy - 2.6), (cx + 16, cy - 12), (cx + 17, cy + 1.4), (cx + 11.6, cy + 1.4)]]
    shell_plates(c, [[rot(p) for p in pl] for pl in plates], dm & (c.m == sh), sh, (cx, cy - 6.0 - rf * 0.5), (17.0, 15.0))
    # the garden on top: green tufts and a flower
    gd = c.mat(f['garden'], 3, f.get('garden_first')); fl = c.mat(f['flower'], 2, f.get('flower_first'))
    top = rot((cx - 1.0, cy - 12.2))
    fleece(c, [(top[0] - 3.4, top[1] - 0.6, 2.6, 1.8), (top[0] + 1.6, top[1] - 1.4, 2.8, 2.0), (top[0] - 0.8, top[1] - 2.0, 2.2, 1.6)], gd, (top[0] - 1, top[1] - 2), (5, 3), rim=0.0, big_k=0.9)
    for (dx_, dy_) in ((1.8, -3.6),) + (((-3.2, -2.6),) if f.get('more_flowers') else ()):
        c.sphere(c.ellipse(top[0] + dx_, top[1] + dy_, 1.4, 1.2), fl, top[0] + dx_ - 0.4, top[1] + dy_ - 0.4, 1.8, 1.6, amb=0.5)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        if tuck < 0.95: c.face(c.poly([(hx - 1.0, hy - 2.2), (hx - 1.8, hy - 4.6), (hx + 0.4, hy - 2.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('fins'):
        fn = c.mat(f['fins'], 2, f.get('fins_first'))
        for dx_ in (-9.0, 9.0): q = rot((cx + dx_, cy - 8.6)); c.face(c.poly([(q[0] - 1.6, q[1] + 1.2), (q[0] + (0.6 if dx_ > 0 else -0.6), q[1] - 3.0), (q[0] + 1.6, q[1] + 1.2)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    layers.append(flat(c))
    return compose(layers)


def tortoise_front(f, P, k=1.0, step=0, back=False):
    S = 64; G = 61; c = SC(S, k, 5 if back else 4); sh = c.mat(f['shell'], 4, f.get('first')); rim = c.mat(f['rim'], 2, f.get('rim_first'))
    sk = c.mat(f['skin'], 3, f.get('skin_first')); gr = c.mat(f['groove'], 2, f.get('groove_first')); cl = c.mat(f['claw'], 2, f.get('claw_first'))
    gd = c.mat(f['garden'], 3, f.get('garden_first')); fl = c.mat(f['flower'], 2, f.get('flower_first'))
    mid = 32; cy = 51.0
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if kk == step % 2 else 0
        x_ = mid + sgn * 9.4; limb(c, [(x_, cy + 2), (x_, G - 2.6 - up)], [P['leg_w'] + 1.8, P['leg_w'] + 1.4], sk)
        for j in range(3): c.put(x_ - 1 + j, G - up, PAL.col(f['claw'], 3))
    dome = [(mid + 13.6 * math.cos(a_), cy + 1.6 - 14.0 * math.sin(a_) ** 0.85) for a_ in np.linspace(0, math.pi, 22)]
    dm = c.poly(dome); c.sphere(dm, sh, mid - 4, cy - 9, 16, 14)
    c.sphere(c.poly([(mid - 14.2, cy + 0.4), (mid + 14.2, cy + 0.4), (mid + 13.4, cy + 3.8), (mid - 13.4, cy + 3.8)]), rim, mid - 4, cy + 1, 16, 3, amb=0.32)
    shell_plates(c, [[(mid - 4.4, cy - 3.4), (mid - 4.4, cy - 16), (mid + 4.4, cy - 16), (mid + 4.4, cy - 3.4)],
                      [(mid - 4.4, cy - 3.4), (mid - 4.4, cy - 16), (mid - 15, cy - 10), (mid - 11.0, cy - 0.6)],
                      [(mid + 4.4, cy - 3.4), (mid + 4.4, cy - 16), (mid + 15, cy - 10), (mid + 11.0, cy - 0.6)],
                      [(mid - 4.4, cy - 3.4), (mid + 4.4, cy - 3.4), (mid + 4.0, cy + 0.8), (mid - 4.0, cy + 0.8)],
                      [(mid - 4.4, cy - 3.4), (mid - 11.0, cy - 0.6), (mid - 15, cy + 0.8), (mid - 4.0, cy + 0.8)],
                      [(mid + 4.4, cy - 3.4), (mid + 11.0, cy - 0.6), (mid + 15, cy + 0.8), (mid + 4.0, cy + 0.8)]], dm & (c.m == sh), sh, (mid, cy - 6.0), (15.0, 15.0))
    top = (mid, cy - 12.6)
    fleece(c, [(top[0] - 3.0, top[1] + 0.2, 2.6, 1.8), (top[0] + 3.0, top[1] + 0.2, 2.6, 1.8), (top[0], top[1] - 1.0, 2.8, 2.0)], gd, (top[0] - 1, top[1] - 1), (5, 3), rim=0.0, big_k=0.9)
    c.sphere(c.ellipse(top[0] + 1.6, top[1] - 2.8, 1.4, 1.2), fl, top[0] + 1.2, top[1] - 3.2, 1.8, 1.6, amb=0.5)
    if f.get('fins'):
        fn = c.mat(f['fins'], 2, f.get('fins_first'))
        for dx_ in (-8.0, 8.0): c.face(c.poly([(mid + dx_ - 1.6, cy - 7.0), (mid + dx_ * 1.15, cy - 11.6), (mid + dx_ + 1.6, cy - 7.0)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    if back:
        c.sphere(c.poly([(mid - 1.6, cy + 3.6), (mid + 1.6, cy + 3.6), (mid, cy + 6.4)]), sk, mid - 0.5, cy + 4, 2, 2)
    else:
        hy = cy + 2.4
        c.sphere(c.ellipse(mid, hy, 3.6, 3.0), sk, mid - 1, hy - 1.4, 4, 3.4)
        c.face(c.poly([(mid - 1.4, hy + 1.0), (mid + 1.4, hy + 1.0), (mid, hy + 3.0)]), sk, (0, 0.2, 1), amb=0.45)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2, f.get('horns_first'))
            for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 1.6 - 0.6, hy - 2.2), (mid + sgn * 2.4, hy - 4.6), (mid + sgn * 1.6 + 0.6, hy - 2.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        c.put(mid - 2, hy - 0.8, PAL.col(*f['eye'])); c.put(mid + 1, hy - 0.8, PAL.col(*f['eye']))
    return finish(c)


def tortoise_frames(f, P, k=1.0):
    T = lambda **kw: tortoise_side(f, P, k, **kw)
    return [T(), T(head=(0, 0.6)), T(step=1), T(step=2, body=(0, -0.6)), T(step=3), T(step=4, body=(0, -0.6)),
            T(rear=0.6, head=(-1, -1)), T(rear=-0.3, body=(1, 0), head=(1, 1), mouth=1.0), T(tuck=1.0, body=(-1, 0)),
            T(rear=1.0, head=(-1, -2), mouth=0.6), T(rear=-0.1, head=(1, 0.6)),
            tortoise_front(f, P, k, 0), tortoise_front(f, P, k, 1), tortoise_front(f, P, k, 0, True), tortoise_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the burrow pup
def pup_side(f, P, k=1.0, pose='up', step=0, body=(0, 0), mouth=0.0, squint=False, lean=0.0):
    """pose 'up': standing guard; 'run': on all fours (step 0-4)."""
    S = 32; G = 29; bx, by = body[0], body[1]
    c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    if pose == 'up':
        cx = 15.0 + bx + lean; hipy = G - 4.2 + by
        c.sphere(c.poly([(cx - 3.6, G - 1.0), (cx - 4.6, hipy - 2.0), (cx - 2.4, G - 10.6 + by), (cx + 1.6, G - 11.2 + by), (cx + 3.0, hipy - 2.4), (cx + 2.6, G - 1.0)]), bd, cx - 1.6, G - 9 + by, 5.5, 7)
        c.sphere(c.ellipse(cx + 1.4, G - 5.6 + by, 1.6, 4.2) & (c.m == bd), bl, cx + 1, G - 6.5 + by, 2.4, 4.4, amb=0.5)
        tp = bez((cx - 4.2, G - 1.6), (cx - 6.0, G - 0.6), (cx - 7.6, G - 0.6), 5); tm = tube(c, tp, 0.8, 0.8, bd); c.fill(tm & c.rect(cx - 8.4, G - 3, cx - 6.4, G + 1), dk, 0.4)
        c.fill(c.rect(cx - 2.6, G - 0.8, cx + 2.8, G + 0.4), bd, 0.36)                                     # flat feet
        hx, hy = cx + 1.2 + lean * 0.6, G - 14.0 + by
        c.sphere(c.poly([(cx + 1.0, G - 9.4 + by), (cx + 3.6, G - 8.4 + by), (cx + 3.2, G - 7.2 + by), (cx + 0.4, G - 7.4 + by)]), bd, cx + 2, G - 9 + by, 2, 2)   # the arms together on the chest
        c.put(cx + 3.2, G - 7.8 + by, PAL.col(f['dark'], 1))
    else:
        cx = 15.0 + bx; hipy = G - 3.6 + by
        ph = [(0, 0), (1.4, -1.4), (0, 0), (-1.4, 1.4), (0, 0)][step]; up = [(0, 0), (1, 0), (0, 0), (0, 1), (0, 0)][step]
        limb(c, [(cx + 3.0, hipy - 1.0), (cx + 3.4 + ph[0], G - up[0])], [1.6, 1.4], bd, far=True); limb(c, [(cx - 3.4, hipy - 1.0), (cx - 3.0 + ph[1], G - up[1])], [2.0, 1.6], bd, far=True)
        c.sphere(c.ellipse(cx, hipy - 3.0, 6.0, 3.6), bd, cx - 2, hipy - 5, 7, 4.4)
        c.sphere(c.ellipse(cx + 0.6, hipy - 1.4, 4.2, 1.6) & (c.m == bd), bl, cx, hipy - 2, 5, 2.4, amb=0.5)
        tp = bez((cx - 5.6, hipy - 3.6), (cx - 7.4, hipy - 4.4), (cx - 8.6, hipy - 5.6), 5); tm = tube(c, tp, 0.8, 0.8, bd); c.fill(tm & c.ellipse(cx - 8.6, hipy - 5.6, 1.6, 1.6), dk, 0.4)
        limb(c, [(cx + 3.8, hipy - 1.6), (cx + 4.4 - ph[0], G - up[1])], [1.6, 1.4], bd); limb(c, [(cx - 2.8, hipy - 1.6), (cx - 2.4 - ph[1], G - up[0])], [2.2, 1.6], bd)
        hx, hy = cx + 6.2, hipy - 5.0 + by * 0
    # the round head: no neck, pale cheeks, a blunt muzzle, small round ears set low
    hm = c.ellipse(hx, hy, 3.6, 3.2); c.sphere(hm, bd, hx - 1, hy - 1.4, 4, 3.6)
    c.sphere(c.ellipse(hx + 1.6, hy + 1.2, 2.0, 1.6) & hm, bl, hx + 1.4, hy + 0.8, 2.4, 2, amb=0.5)
    c.sphere(c.ellipse(hx - 1.6, hy - 1.6, 1.1, 1.0), bd, hx - 2, hy - 2, 1.4, 1.4, amb=0.3)
    if mouth > 0.2: c.fill(c.poly([(hx + 2.0, hy + 1.4), (hx + 3.8, hy + 1.2), (hx + 3.2, hy + 2.6)]), c.mat('petal_red', 2, 1), 0.3)
    c.put(hx + 3.4, hy + 0.2, PAL.col('ink', 1))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first')); c.face(c.poly([(hx - 0.6, hy - 2.8), (hx - 1.2, hy - 5.0), (hx + 0.6, hy - 3.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2, f.get('crystals_first')); c.face(c.poly([(hx - 3.6, hy + 1.4), (hx - 4.6, hy - 1.4), (hx - 2.6, hy + 0.8)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    ex, ey = hx + 1.0, hy - 1.0
    if squint: c.put(ex - 1, ey, PAL.col('ink', 1)); c.put(ex, ey, PAL.col('ink', 1))
    else: c.put(ex, ey, PAL.col(*f['eye']))
    return finish(c)


def pup_front(f, P, k=1.0, step=0, back=False):
    S = 32; G = 29; c = SC(S, k, 5 if back else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2, f.get('dark_first'))
    mid = 16 + (0.4 if step else -0.4)
    c.sphere(c.poly([(mid - 4.0, G - 0.6), (mid - 5.0, G - 4.4), (mid - 3.0, G - 10.6), (mid + 3.0, G - 10.6), (mid + 5.0, G - 4.4), (mid + 4.0, G - 0.6)]), bd, mid - 1.6, G - 8, 5.6, 7)
    if back:
        tp = bez((mid, G - 2.4), (mid + 0.6, G - 0.8), (mid + 1.6, G + 0.2), 5); tm = tube(c, tp, 0.8, 0.8, bd); c.fill(tm & c.rect(mid + 0.8, G - 1.2, mid + 2.6, G + 1), dk, 0.4)
    else:
        c.sphere(c.ellipse(mid, G - 5.0, 2.8, 4.2) & (c.m == bd), bl, mid - 0.5, G - 6, 3, 4.4, amb=0.5)
        c.sphere(c.ellipse(mid, G - 8.4, 2.4, 1.2), bd, mid - 0.6, G - 9, 2.6, 1.6)                     # the arms held together
    for sgn in (-1, 1):
        up = 1 if (sgn > 0) == (step % 2 == 0) else 0
        c.fill(c.rect(mid + sgn * 2.6 - 1.4, G - 0.8 - up, mid + sgn * 2.6 + 1.4, G + 0.2 - up), bd, 0.36)
    hy = G - 13.6
    for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 3.2, hy - 1.0, 1.1, 1.0), dk if back else bd, mid + sgn * 3.2 - 0.4, hy - 1.4, 1.4, 1.4, amb=0.3)
    hm = c.ellipse(mid, hy, 3.6, 3.2); c.sphere(hm, bd, mid - 1, hy - 1.4, 4, 3.6)
    if not back:
        c.sphere(c.ellipse(mid, hy + 1.4, 2.2, 1.4) & hm, bl, mid - 0.5, hy + 1, 2.4, 1.8, amb=0.5)
        c.put(mid - 0.5, hy + 0.8, PAL.col('ink', 1)); c.put(mid + 0.5, hy + 0.8, PAL.col('ink', 1))
        c.put(mid - 2, hy - 1.0, PAL.col(*f['eye'])); c.put(mid + 2, hy - 1.0, PAL.col(*f['eye']))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 1.4 - 0.6, hy - 2.8), (mid + sgn * 2.0, hy - 5.0), (mid + sgn * 1.4 + 0.6, hy - 2.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2, f.get('crystals_first'))
        for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 4.4 - 0.8, G - 7.0), (mid + sgn * 5.6, G - 10.0), (mid + sgn * 4.4 + 0.8, G - 7.0)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    return finish(c)


def pup_frames(f, P, k=1.0):
    U = lambda **kw: pup_side(f, P, k, **kw)
    return [U(), U(body=(0, 0.6)), U(pose='run', step=1), U(pose='run', step=2, body=(0, -1)), U(pose='run', step=3), U(pose='run', step=4, body=(0, -1)),
            U(lean=-1.0, body=(0, 0.6)), U(lean=1.6, mouth=1.0), U(lean=-1.4, squint=True), U(lean=-1.6, body=(0, 1.0), mouth=0.6), U(lean=0.8, mouth=0.4),
            pup_front(f, P, k, 0), pup_front(f, P, k, 1), pup_front(f, P, k, 0, True), pup_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the prickle walker
def cactus(f, P, k=1.0, step=0, arms=(0.0, 0.0), lean=0.0, bend=0.0, squint=False, mouth=0.0, view='side', spines_out=0.0):
    """view 'side' (facing right: the face on the right of the trunk), 'front' or 'back'. arms: raise of the back and front arm (0 rest,
    1 up high, -1 thrust forward); bend: the trunk bowing forward; step: the root feet shuffling."""
    S = 48; G = 45; c = SC(S, k, 4 if view != 'back' else 5)
    gn = c.mat(f['body'], 3, f.get('first')); rb = c.mat(f['rib'], 2, f.get('rib_first')); fl = c.mat(f['flower'], 2, f.get('flower_first'))
    sp = PAL.col(f['spine'], 3) if len(PAL.ramp(f['spine'])) > 3 else PAL.col(f['spine'], -1)
    mid = 24 + lean; top = 21.0; w = 4.6; bot = G - 3.0
    fx = [(0, 0), (1, -1), (0, 0), (-1, 1), (0, 0)][step]
    # root feet
    for j, sgn in enumerate((-1, 1)):
        up = 1 if (step in (1, 3) and (sgn > 0) == (step == 1)) else 0
        c.sphere(c.ellipse(mid + sgn * 2.6 + fx[j], G - 1.2 - up, 2.2, 1.6), gn, mid + sgn * 2.6 - 1, G - 2 - up, 2.6, 2, base=-0.15)
    # the trunk: a ribbed column, rounded top, bowing forward a little
    def trunk_x(y): return mid + bend * ((bot - y) / (bot - top)) ** 2 * 3.0
    pts = [(trunk_x(y), y) for y in np.linspace(bot, top + w * 0.6, 10)]
    tm = c.blank()
    for (x, y) in pts: tm |= c.ellipse(x, y, w, w * 0.9)
    tm |= c.ellipse(trunk_x(top + w * 0.6), top + w * 0.6, w, w * 0.95)
    c.cylinder(tm, gn, mid - w, mid + w, amb=0.3)
    c.add(tm & c.ellipse(trunk_x(top + 2), top + 1.6, w * 0.8, 2.2), 0.08)
    # ribs (grooves) and their rows of spines
    for dx_ in ((-1.8, 1.8) if view != 'side' else (-2.4, 0.6, 3.2)):
        for y in range(int(top + 2), int(bot) + 1):
            x_ = trunk_x(y) + dx_
            if tm[min(c.h - 1, int(c.Y(y))), min(c.w - 1, int(c.X(x_)))]: c.px(x_, y, rb, 0.3)
        if dx_ == (-2.4 if view == 'side' else -1.8):                    # one row of spines down a rib, every fourth pixel
            for y in range(int(top + 4), int(bot) - 2, 4):
                x_ = trunk_x(y) + dx_ + 1.0
                if tm[min(c.h - 1, int(c.Y(y))), min(c.w - 1, int(c.X(x_)))]: c.put(x_, y, sp)
    # two arms: out sideways, then up at an elbow, at different heights
    for kk, (sgn, ay, raise_) in enumerate(((-1, P['arm_y'][0], arms[0]), (1, P['arm_y'][1], arms[1]))):
        if view == 'back': sgn = -sgn
        sh = (trunk_x(ay) + sgn * (w - 0.6), ay)
        if raise_ >= 0:
            el = (sh[0] + sgn * 3.6, ay + 0.6 - raise_ * 1.6); tip = (el[0] + sgn * 0.4 * raise_, el[1] - 5.0 - raise_ * 2.4)
        else:
            el = (sh[0] + sgn * 4.4, ay - 1.0); tip = (el[0] + sgn * 3.6, el[1] - 1.6)
        am = limb(c, [sh, el], [3.6, 3.2], gn, shade='cyl') | limb(c, [el, tip], [3.2, 3.0], gn, shade='cyl')
        am |= c.ellipse(tip[0], tip[1], 1.6, 1.6); c.sphere(c.ellipse(tip[0], tip[1], 1.6, 1.6), gn, tip[0] - 0.6, tip[1] - 0.8, 2, 2)
        c.put(tip[0] - 0.5, tip[1] - 1.8, sp)
    # the crown flower
    c.sphere(c.ellipse(trunk_x(top) - 0.4, top - 0.6, 2.0, 1.4), fl, trunk_x(top) - 1, top - 1.2, 2.4, 1.8, amb=0.5)
    c.put(trunk_x(top) - 0.4, top - 1.4, PAL.col(f['flower'], -1))
    if f.get('spikes'):
        sk = c.mat(f['spikes'], 2, f.get('spikes_first'))
        for sgn in (-1, 1): c.face(c.poly([(trunk_x(top + 3) + sgn * 2.4 - 0.8, top + 2.0), (trunk_x(top + 3) + sgn * 3.6, top - 1.2), (trunk_x(top + 3) + sgn * 2.4 + 0.8, top + 2.6)]), sk, (-0.5, -0.7, 0.5), amb=0.4)
    # the face (on the trunk's front: to the right side on, the middle from the front)
    if view != 'back':
        fxx = trunk_x(top + 9) + (1.6 if view == 'side' else 0.0); fy = top + 8.6
        ek = PAL.col(*f['eye'])
        if squint: c.put(fxx - 1.4, fy, PAL.col('ink', 1)); c.put(fxx - 0.4, fy, PAL.col('ink', 1)); c.put(fxx + 1.6, fy, PAL.col('ink', 1))
        else:                                                             # 0.92.0: pale eyes with dark pupils, so it reads as a creature beside the cactus props
            wh = PAL.col('cloth_white', 3)
            for ex_ in (fxx - 1.2, fxx + 1.8):
                c.put(ex_, fy - 0.6, wh); c.put(ex_ + 1.0, fy - 0.6, wh); c.put(ex_, fy + 0.4, wh); c.put(ex_ + 1.0, fy + 0.4, ek)
        mo = PAL.col('ink', 2)
        c.put(fxx + 0.3, fy + 2.6, mo)
        if mouth > 0.3: c.put(fxx + 0.3, fy + 3.6, mo); c.put(fxx - 0.7, fy + 3.0, mo); c.put(fxx + 1.3, fy + 3.0, mo)
    return finish(c)


def cactus_frames(f, P, k=1.0):
    C = lambda **kw: cactus(f, P, k, **kw)
    return [C(arms=(0.0, 0.0)), C(arms=(0.2, 0.1), lean=0.0),
            C(step=1, lean=0.4), C(step=2, arms=(0.1, 0.2)), C(step=3, lean=-0.4), C(step=4, arms=(0.2, 0.1)),
            C(arms=(1.0, 1.0), bend=-0.6, mouth=0.5),                     # 6 wind-up: arms high, spines bristling
            C(arms=(0.2, -1.0), bend=0.8, mouth=1.0),                     # 7 strike: the front arm thrown forward, a volley
            C(arms=(0.6, 0.6), bend=-0.8, squint=True),                   # 8 hurt
            C(arms=(1.2, 1.2), bend=-1.0, mouth=1.0),                     # 9 deep wind-up
            C(arms=(0.3, -0.5), bend=0.4, mouth=0.5),                     # 10 follow-through
            C(view='front', step=1), C(view='front', step=3), C(view='back', step=1), C(view='back', step=3)]


# ------------------------------------------------------------------ the dust devil and the grave wisp (they float)
def devil(f, P, k=1.0, spin=0, lean=0.0, puff=0.0, squint=False, view='side', angry=1.0):
    """A funnel standing on its point: a cone of stacked turns, each a little offset from the last as it spins (spin shifts them),
    pale bands winding round it, a ragged rim on top, two wisps of dust for arms; puff widens the top (the burst)."""
    S = 32; G = 28; c = SC(S, k, 4 if view != 'back' else 5)
    ds = c.mat(f['body'], 3, f.get('first')); bn = c.mat(f['band'], 2, f.get('band_first'))
    mid = 16; n = 7; top = 9.0 - puff * 1.0
    def cx_at(t): return mid + math.sin(spin * math.pi / 2.0 + t * 4.0) * (0.3 + t * 1.0) + lean * t * 2.4
    def rx_at(t): return 0.9 + t * (5.6 + puff * 1.6)
    funnel = c.blank()
    for i in range(24):
        t = i / 23.0; y = G - 0.6 - t * (G - 0.6 - top); funnel |= c.ellipse(cx_at(t), y, rx_at(t), 1.4 + t * 0.6)
    c.sphere(funnel, ds, mid - 3 + lean, top + 4, 8, 12, amb=0.3)
    for j in range(3):                                                    # pale bands winding round it
        t0 = 0.25 + j * 0.24 + (spin % 4) * 0.02; y0 = G - 0.6 - t0 * (G - 0.6 - top)
        band = seg_mask(c, (cx_at(t0) - rx_at(t0) + 0.6, y0 + 1.0), (cx_at(t0 + 0.1) + rx_at(t0 + 0.1) - 0.6, y0 - 2.0), 1.4) & funnel
        c.fill(band, bn, 0.6)
    for jj, dx in enumerate((-4.6, -1.6, 1.6, 4.4)):                    # the ragged rim
        tx = cx_at(1.0) + dx * (1.0 + puff * 0.25); ty = top - (0.8 if (jj + spin) % 2 else 0.0)
        c.sphere(c.ellipse(tx, ty, 1.6, 1.3), ds, tx - 0.6, ty - 1.2, 2, 1.6, amb=0.35)
    for sgn in (-1, 1):                                                   # dust arms trailing from the sides
        t = 0.62; ay = G - 0.6 - t * (G - 0.6 - top); ax = cx_at(t) + sgn * (rx_at(t) - 0.6)
        tube(c, bez((ax, ay), (ax + sgn * 2.4, ay - 1.4 - puff), (ax + sgn * 3.6, ay - 3.4 - puff * 1.6), 6), 1.1, 0.6, ds)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2, f.get('moss_first'))
        for dx in (-3.0, 2.6): c.sphere(c.ellipse(cx_at(1.0) + dx, top + 1.4, 1.4, 1.0), ms, cx_at(1.0) + dx - 0.4, top + 0.8, 1.8, 1.4, amb=0.4)
    if view != 'back':
        t = 0.8; ey = G - 0.6 - t * (G - 0.6 - top); ex = cx_at(t) + (1.4 if view == 'side' else 0.0)
        ec = PAL.col(*f['eye'])
        if squint:
            for d in (-2, -1, 1, 2): c.put(ex + d, ey, PAL.col('ink', 1))
        else:
            for d in (-2, 2): c.put(ex + d - (1 if d > 0 else 0), ey, ec); c.put(ex + d, ey, ec)
            if angry: c.put(ex - 3, ey - 1, PAL.col(f['band'], 0)); c.put(ex + 2, ey - 1, PAL.col(f['band'], 0))
    return finish(c)


def devil_frames(f, P, k=1.0):
    D = lambda **kw: devil(f, P, k, **kw)
    return [D(spin=0), D(spin=1), D(spin=0, lean=0.4), D(spin=1, lean=0.5), D(spin=2, lean=0.4), D(spin=3, lean=0.5),
            D(spin=1, lean=-0.6, puff=0.4), D(spin=2, lean=0.6, puff=1.4), D(spin=3, lean=-0.6, squint=True), D(spin=0, lean=-0.8, puff=0.8), D(spin=1, lean=0.3, puff=0.8),
            D(spin=0, view='front'), D(spin=2, view='front'), D(spin=1, view='back'), D(spin=3, view='back')]


def wisp(f, P, k=1.0, flick=0, lean=0.0, flare=0.0, squint=False, view='side'):
    S = 32; G = 28; c = SC(S, k, 4 if view != 'back' else 5)
    fl = c.mat(f['body'], 3, f.get('first')); cr = c.mat(f['core'], 2, f.get('core_first'))
    mid = 16; cy = 15.0
    sw = [0.0, 1.0, 0.0, -1.0][flick % 4]
    # the curling tail beneath, then the flame body (a drop, point up), the bright core
    tp = bez((mid - 0.4, cy + 6.0), (mid + 2.4 * sw - lean, cy + 9.0), (mid - 1.6 + sw * 1.6 - lean * 2, G - 1.0), 8)
    tube(c, tp, 2.2, 0.8, fl)
    body = c.ellipse(mid + lean * 0.5, cy + 2.4, 4.6 + flare, 5.0 + flare * 0.6) | c.poly([(mid - 3.6 - flare, cy + 0.4), (mid + 0.6 + sw * 1.2 + lean * 2.0, cy - 7.0 - flare * 2.0), (mid + 3.6 + flare, cy + 0.4)])
    c.sphere(body, fl, mid - 1.4, cy, 6, 7, amb=0.35)
    c.sphere(c.ellipse(mid + 0.4, cy + 4.4, 1.8 + flare * 0.6, 1.8), cr, mid, cy + 4.0, 2.2, 2.2, amb=0.6)
    if view != 'back':
        ex = mid + (1.0 if view == 'side' else 0.0) + lean * 0.6; ey = cy - 0.2
        ec = PAL.col(*f['eye'])
        if squint:
            for d in (-2, -1, 1, 2): c.put(ex + d, ey, ec)
        else:
            for d in (-2, 1): c.put(ex + d, ey, ec); c.put(ex + d, ey + 1, ec); c.put(ex + d + 1, ey, ec); c.put(ex + d + 1, ey + 1, ec)
    return finish(c)


def wisp_frames(f, P, k=1.0):
    W = lambda **kw: wisp(f, P, k, **kw)
    return [W(flick=0), W(flick=1), W(flick=0, lean=0.5), W(flick=1, lean=0.6), W(flick=2, lean=0.5), W(flick=3, lean=0.6),
            W(flick=1, lean=-0.6, flare=0.4), W(flick=2, lean=0.8, flare=1.4), W(flick=3, lean=-0.8, squint=True), W(flick=0, lean=-1.0, flare=0.8), W(flick=1, lean=0.4, flare=0.6),
            W(view='front'), W(view='front', flick=1), W(view='back'), W(view='back', flick=1)]


# ------------------------------------------------------------------ the tar slime
def slime(f, P, k=1.0, squash=0.0, lean=0.0, ooze=0, mouth=0.0, squint=False, view='side', bubble=0):
    """squash: flatter (+) or taller (-); lean: the mass thrown forward (+); ooze: the drips' phase; bubble: which bubble is up."""
    S = 32; G = 29; c = SC(S, k, 4 if view != 'back' else 5)
    tr = c.mat(f['body'], 3, f.get('first')); bn = c.mat(f['bone'], 2, f.get('bone_first')); hi = c.mat(f['sheen'], 2, f.get('sheen_first'))
    mid = 16 + lean; W = 10.4 + squash * 1.6; H = 6.4 - squash * 1.4
    # the bone and the rib standing out of its back (rooted in it)
    if view != 'front':
        bx0, by0 = mid - 2.6, G - H * 0.9
        limb(c, [(bx0, by0 + 1.0), (bx0 - 3.0, by0 - 7.0)], [1.6, 1.4], bn)
        c.sphere(c.ellipse(bx0 - 3.2, by0 - 7.4, 1.4, 1.2), bn, bx0 - 3.6, by0 - 7.8, 1.6, 1.4, amb=0.5)
        c.thin_line([(mid + 1.6, G - H * 0.9), (mid + 2.8, G - H - 3.0), (mid + 4.6, G - H - 3.6)], PAL.col(f['bone'], 2))
    else:
        limb(c, [(mid - 3.0, G - H), (mid - 5.0, G - H - 6.6)], [1.6, 1.4], bn)
        c.sphere(c.ellipse(mid - 5.2, G - H - 7.0, 1.4, 1.2), bn, mid - 5.6, G - H - 7.4, 1.6, 1.4, amb=0.5)
    dome = c.ellipse(mid, G - H * 0.55, W, H) & c.rect(0, 0, 32, G + 0.6)
    skirt = c.blank()
    for j, dx in enumerate((-8.0, -4.6, -1.0, 2.6, 6.2, 8.8)):          # the skirt of thick drips
        dl = 1.2 + ((j + ooze) % 3) * 0.6
        skirt |= c.ellipse(mid + dx * (W / 10.4), G - 0.4 + dl * 0.2, 1.6, 1.0 + dl * 0.4) & c.rect(0, 0, 32, G + 0.6)
    c.sphere(dome | skirt, tr, mid - 3.4, G - H - 1.0, W + 2.0, H + 2.4, amb=0.25)
    for j, (dx, r) in enumerate(((-3.6, 1.6), (2.4, 2.0), (5.6, 1.2))):   # fat bubbles on top, joined to it
        if (j + bubble) % 3 == 0 and view != 'back':
            by_ = G - H * 0.55 - math.sqrt(max(0.0, 1 - (dx / W) ** 2)) * H + 0.4
            c.sphere(c.ellipse(mid + dx, by_, r, r * 0.9), tr, mid + dx - 0.6, by_ - 0.6, r + 0.6, r + 0.6, amb=0.3)
    c.fill(c.ellipse(mid - 2.8, G - H * 1.1, W * 0.42, 1.0) & dome, hi, 0.6)                    # the pale sheen across the top
    if f.get('crystals'):
        crm = c.mat(f['crystals'], 2, f.get('crystals_first'))
        for dx in (-5.0, 4.0): c.face(c.poly([(mid + dx - 1.2, G - H * 1.2 + 1.0), (mid + dx, G - H * 1.2 - 2.4), (mid + dx + 1.2, G - H * 1.2 + 1.0)]), crm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        for dx in ((-3.0, 3.0) if view != 'side' else (3.0, 6.0)): c.face(c.poly([(mid + dx - 1.0, G - H * 1.05), (mid + dx + 0.4, G - H * 1.05 - 2.6), (mid + dx + 1.2, G - H * 1.05)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if view != 'back':
        ex = mid + (3.4 if view == 'side' else 0.0); ey = G - H * 0.6
        ec = PAL.col(*f['eye'])
        for d in ((-1.6, 2.6) if view == 'side' else (-3.2, 2.2)):
            if squint: c.put(ex + d, ey + 1, ec); c.put(ex + d + 1, ey + 1, ec)
            else: c.put(ex + d, ey, ec); c.put(ex + d, ey + 1, ec); c.put(ex + d + 1, ey, ec); c.put(ex + d + 1, ey + 1, ec)
        if mouth > 0.3: c.fill(c.ellipse(ex + 0.6, ey + 3.0, 2.2 * mouth, 1.0 * mouth) & dome, c.mat(f['mouth'], 2, 1), 0.3)
    return finish(c)


def slime_frames(f, P, k=1.0):
    T = lambda **kw: slime(f, P, k, **kw)
    return [T(), T(squash=0.3, bubble=1), T(ooze=0, lean=0.6, squash=0.2), T(ooze=1, lean=1.0, squash=-0.2, bubble=2), T(ooze=2, lean=0.6, squash=0.2), T(ooze=0, lean=1.0, squash=-0.2, bubble=1),
            T(squash=-0.6, lean=-1.0), T(squash=0.4, lean=2.2, mouth=1.0), T(squash=0.6, lean=-1.0, squint=True), T(squash=-0.9, lean=-1.6, mouth=0.5), T(squash=0.2, lean=1.2, mouth=0.5),
            T(view='front'), T(view='front', squash=0.3, ooze=1), T(view='back'), T(view='back', squash=0.3, ooze=1)]


# ------------------------------------------------------------------ species and forms
TORTOISE = dict(leg_w=4.2)
TORTOISE_FORMS = [
    {'name': 'common', 'shell': 'sandstone', 'first': 1, 'rim': 'sandstone', 'rim_first': 1, 'groove': 'wood_dark', 'groove_first': 1, 'skin': 'stone_warm', 'skin_first': 1,
     'claw': 'fur_cream', 'garden': 'leaf', 'garden_first': 2, 'flower': 'leaf_blossom', 'flower_first': 3, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'shell': 'wood_dark', 'first': 1, 'rim': 'wood', 'rim_first': 2, 'groove': 'bark', 'groove_first': 1, 'skin': 'leather', 'skin_first': 2,
     'claw': 'fur_cream', 'garden': 'leaf', 'garden_first': 2, 'flower': 'leaf_gold', 'flower_first': 2, 'eye': ('ink', 0)},
    {'name': 'Pale', 'shell': 'cloth_white', 'first': 1, 'rim': 'stone_warm', 'rim_first': 3, 'groove': 'stone_warm', 'groove_first': 2, 'skin': 'skin_2', 'skin_first': 2,
     'claw': 'salt', 'garden': 'leaf_teal', 'garden_first': 2, 'flower': 'leaf_blossom', 'flower_first': 4, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'shell': 'obsidian', 'first': 1, 'rim': 'cloth_navy', 'rim_first': 2, 'groove': 'ink', 'groove_first': 1, 'skin': 'slate', 'skin_first': 2,
     'claw': 'petal_yellow', 'garden': 'leaf', 'garden_first': 2, 'flower': 'petal_yellow', 'flower_first': 2, 'fins': 'petal_yellow', 'fins_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'shell': 'gold', 'first': 2, 'rim': 'leaf_gold', 'rim_first': 1, 'groove': 'brass', 'groove_first': 1, 'skin': 'leaf_gold', 'skin_first': 1,
     'claw': 'petal_white', 'garden': 'leaf', 'garden_first': 2, 'flower': 'petal_white', 'flower_first': 2, 'more_flowers': True, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
PUP = dict()
PUP_FORMS = [
    {'name': 'common', 'body': 'wood_light', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'dark': 'dirt', 'dark_first': 2, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'skin_goblin', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'mud', 'dark_first': 2, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'cloth_navy', 'belly_first': 2, 'dark': 'petal_blue', 'dark_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'water_teal', 'first': 5, 'belly': 'snow', 'belly_first': 5, 'dark': 'slate', 'dark_first': 2, 'crystals': 'crystal_blue', 'crystals_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'cloth_yellow', 'belly_first': 3, 'dark': 'leaf_gold', 'dark_first': 1, 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
CACTUS = dict(arm_y=(32.0, 28.0))
CACTUS_FORMS = [
    {'name': 'common', 'body': 'leaf', 'first': 2, 'rib': 'leaf_dark', 'rib_first': 2, 'spine': 'fur_cream', 'flower': 'cloth_pink', 'flower_first': 2, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'cloth_green', 'first': 1, 'rib': 'leaf_dark', 'rib_first': 1, 'spine': 'fur_cream', 'flower': 'berry', 'flower_first': 2, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'cloth_teal', 'first': 2, 'rib': 'cloth_teal', 'rib_first': 1, 'spine': 'salt', 'flower': 'leaf_blossom', 'flower_first': 3, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'barrens', 'first': 2, 'rib': 'soil', 'rib_first': 1, 'spine': 'cloth_yellow', 'flower': 'fire', 'flower_first': 3, 'spikes': 'fire', 'spikes_first': 2, 'eye': ('cloth_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'rib': 'leaf_gold', 'rib_first': 1, 'spine': 'petal_white', 'flower': 'petal_white', 'flower_first': 2, 'eye': ('ink', 0)},
]
DEVIL = dict()
DEVIL_FORMS = [
    {'name': 'common', 'body': 'sand', 'first': 3, 'band': 'sand', 'band_first': 6, 'eye': ('fire', 2)},
    {'name': 'Wildmark', 'body': 'cloth_brown', 'first': 2, 'band': 'fur_cream', 'band_first': 2, 'eye': ('fire', 3)},
    {'name': 'Pale', 'body': 'cloth_white', 'first': 2, 'band': 'salt', 'band_first': 3, 'eye': ('petal_red', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 2, 'band': 'fur_cream', 'band_first': 3, 'moss': 'leaf', 'moss_first': 3, 'eye': ('magic_green', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'band': 'petal_white', 'band_first': 2, 'eye': ('fire', 2)},
]
WISP = dict()
WISP_FORMS = [{'name': 'common', 'body': 'magic_teal', 'first': 1, 'core': 'foam', 'core_first': 1, 'eye': ('water_teal', 0)}]
SLIME = dict()
SLIME_FORMS = [
    {'name': 'common', 'body': 'ash', 'first': 1, 'bone': 'bark_pale', 'bone_first': 2, 'sheen': 'ash', 'sheen_first': 5, 'mouth': 'berry', 'eye': ('fur_cream', 3)},
    {'name': 'Wildmark', 'body': 'basalt', 'first': 1, 'bone': 'mud', 'bone_first': 5, 'sheen': 'mud', 'sheen_first': 5, 'mouth': 'berry', 'eye': ('cloth_yellow', 3)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'bone': 'water', 'bone_first': 5, 'sheen': 'crystal_blue', 'sheen_first': 2, 'mouth': 'cloth_navy', 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'mithril', 'first': 1, 'bone': 'snow', 'bone_first': 5, 'sheen': 'snow', 'sheen_first': 6, 'mouth': 'cloth_navy', 'crystals': 'crystal_blue', 'crystals_first': 2, 'eye': ('cloth_navy', 1)},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'bone': 'petal_white', 'bone_first': 2, 'sheen': 'petal_yellow', 'sheen_first': 3, 'mouth': 'brass', 'horns': 'marble', 'horns_first': 2, 'eye': ('ink', 0)},
]
SPECIES = {'dome_tortoise': (TORTOISE, TORTOISE_FORMS, tortoise_frames), 'prairie_pup': (PUP, PUP_FORMS, pup_frames), 'prickle_walker': (CACTUS, CACTUS_FORMS, cactus_frames),
           'dust_devil': (DEVIL, DEVIL_FORMS, devil_frames), 'foe_gravewisp': (WISP, WISP_FORMS, wisp_frames), 'tar_slime': (SLIME, SLIME_FORMS, slime_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    BG = {'dome_tortoise': PAL.col('desert', 4), 'prickle_walker': PAL.col('desert', 4), 'prairie_pup': PAL.col('grass_steppe', 4), 'dust_devil': PAL.col('grass_steppe', 4),
          'foe_gravewisp': PAL.col('barrens', 4), 'tar_slime': PAL.col('barrens', 4)}
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=BG[sid], title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=BG[sid], title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
