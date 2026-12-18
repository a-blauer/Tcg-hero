# 0.92.0 (cr2): the vermin of the deep: the six cave species that come up into the dungeons' dens (the Mycelium Deeps, region 2's
# dungeon, among them): the Cave Bat (32), the Ore Crawler (48), the Pale Newt (32), the Stalagmite Crab (48), the Deep Slime (32) and
# the Tunnel Worm (64), drawn in the same rig and style as the Tidelands' creatures. NOT installed by default: the region 4 helper (cr4)
# drew the cave and ruin species for this round; this is an alternative (art92_cr2_creatures.py --cave, or name the ids) if the lead prefers it.
# CAVE BAT: on the wing (the game holds it up): a small furry body, a pug face with a leaf of a nose, two tall ears, tiny eyes, two fangs;
#   two wings of skin stretched between long finger bones from the wrist, scalloped between the finger tips, a thumb claw at the wrist;
#   the feet tucked under. Side on the far wing shows darker behind; toward or away from you both wings spread wide.
# ORE CRAWLER: eats rock and leaves the metal behind: a long low armoured crawler like a giant woodlouse: seven overlapping plates in an
#   arch, a rounded head shield with two small red eyes, two jointed feelers, two pale mandibles; seven short legs a side (the far ones
#   darker); two prongs at the tail; and clusters of raw ore (copper and a glint of gold) grown out between its back plates.
# PALE NEWT: blind, and lives its whole life in the dark: an olm: a long slender pale-pink body, a flat rounded head with no eyes, three
#   feathery red gills on each side of the neck, four short thin legs with tiny toes (the far ones darker), a long tail flattened into a
#   fin. It spits with its head raised and its mouth open.
# STALAGMITE CRAB: looks like a rock until it moves: a crab carrying a stalagmite on its back as a hermit crab carries a shell: a tall cone
#   of grey drip-stone, ringed, its tip worn, rooted on the shell; under it a low crab facing us (it walks sideways, drawn facing us as the
#   Tide Crab is): two eyes on stalks, two stony claws, eight legs. At rest it crouches under its rock.
# DEEP SLIME: a slime with a gem inside it: a dark blue dome, see-through enough that a bright faceted gem shows in its middle with a
#   glow round it; two pale eyes and a mouth on its front. It bursts: crystal shards break out of its top.
# TUNNEL WORM: digs the tunnels it lives in: a giant ringed worm, thick as a barrel, lying in bends with its front reared up and bent
#   forward; a blunt front end that opens into a round maw ringed with pale teeth; no eyes; a paler belly and a lighter girdle band a
#   third of the way back; it lunges low with the maw wide.
# Frames as Creature reads them: 0-1 idle, 2-5 walk (or fly), 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through,
# 11-12 toward you, 13-14 away. Side frames face right. Feet on the third row from the bottom (the bat flies: the game lifts it).
from art92_cr2_rig import *
from art92_cr2_serpents import body_tube, front_normals, fin_ribbon
from art92_cr2_slimes import dome, eyes, open_mouth, clip_floor
from art92_cr2_shore import crab, crab_frames


# ------------------------------------------------------------------ the cave bat (32, flying)
def bat(f, k=1.0, beat=0.0, bob=0.0, lean=0.0, mouth=False, squint=False, view='side', curl=0.0, tilt=0.0):
    """beat: the wings' stroke (1 up .. -1 down); lean: forward (+) or back; tilt: the body's nose up (+) or down; curl: the wings drawn in
    (hurt). Side on: the far wing (darker), the body and head, the near wing."""
    S = 32; G = 29
    cx = 15.0 + lean; cy = G - 9.0 + bob
    def wing(cc, s_, far, ang_up, spread):
        """One wing: an arm from the shoulder to the wrist, three finger bones fanning from the wrist; the skin between them scalloped."""
        wm = cc.mat(f['wing'], 3, f.get('wing_first')); bone = PAL.col(f.get('bone', f['wing']), f.get('bone_step', 0))
        sh = (cx - 0.6 + (0.0 if s_ > 0 else -0.6), cy - 1.4)
        if view == 'side':
            dirx = -1.0                                                  # side on the wings sweep up (or down) and back
            wr = (sh[0] - 3.0 * spread + 0.6, sh[1] - 4.4 * ang_up * spread)
            tips = [(wr[0] - 5.0 * spread, wr[1] - 3.0 * ang_up * spread - 1.0), (wr[0] - 6.4 * spread, wr[1] + 0.6 - 1.4 * ang_up * spread), (wr[0] - 4.4 * spread, wr[1] + 3.4 - 0.4 * ang_up)]
            trail = (sh[0] - 2.0, sh[1] + 2.6)
        else:
            wr = (cx + s_ * 5.0 * spread, sh[1] - 2.6 * ang_up * spread - 0.6)
            tips = [(wr[0] + s_ * 3.6 * spread, wr[1] - 2.8 * ang_up * spread - 1.6), (wr[0] + s_ * 5.6 * spread, wr[1] + 0.4 - 1.2 * ang_up * spread), (wr[0] + s_ * 4.0 * spread, wr[1] + 3.8 - 0.6 * ang_up)]
            sh = (cx + s_ * 1.6, cy - 1.0); trail = (cx + s_ * 1.8, cy + 2.4)
        poly = [sh, wr, tips[0]]
        for a, b in zip(tips, tips[1:] + [trail]):                       # the trailing edge sags between each finger tip and the next
            m_ = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            vx, vy = (b[0] - a[0]), (b[1] - a[1]); L = math.hypot(vx, vy) or 1.0
            inward = ((sh[0] - m_[0]) / max(1.0, math.hypot(sh[0] - m_[0], sh[1] - m_[1])), (sh[1] - m_[1]) / max(1.0, math.hypot(sh[0] - m_[0], sh[1] - m_[1])))
            poly += [a, (m_[0] + inward[0] * min(1.4, L * 0.22), m_[1] + inward[1] * min(1.4, L * 0.22))]
        poly += [trail]
        m = cc.poly(poly)
        cc.sphere(m, wm, wr[0] - 1, wr[1] - 3, 7, 6, amb=0.3 if not far else 0.12)
        cc.thin_line([sh, wr], bone)
        for t in tips: cc.thin_line([wr, t], bone)
        cc.put(wr[0], wr[1] - 1, PAL.col(f.get('bone', f['wing']), 0))   # the thumb claw at the wrist
        return m
    layers = []
    if view == 'side':
        up = beat; spread = 1.0 - 0.45 * curl
        c0 = SC(S, k, 2); wing(c0, -1, True, up * 0.8 + 0.2, spread * 0.85); layers.append(flat(c0))
        c = SC(S, k, 3)
        fur = c.mat(f['body'], 3, f.get('first')); face = c.mat(f.get('face', f['body']), 2, f.get('face_first', f.get('first')))
        bm = c.ellipse(cx - 0.6, cy + 0.4, 3.0, 3.2 - tilt * 0.3)
        c.sphere(bm, fur, cx - 2, cy - 1.6, 3.6, 3.8, amb=0.3)
        for i in (-1, 1): c.thin_line([(cx - 1.0 + i * 0.6, cy + 3.2), (cx - 1.4 + i * 0.8, cy + 4.6)], PAL.col(f['body'], 0))   # the feet tucked under
        hx, hy = cx + 2.6 + tilt * 0.3, cy - 2.2 - tilt * 0.8
        for dx in (-1.4, 0.6):                                           # two tall ears, the far one behind
            c.face(c.poly([(hx + dx - 1.0, hy - 1.0), (hx + dx - 0.6 - tilt * 0.2, hy - 4.8), (hx + dx + 0.8, hy - 1.2)]), fur, (-0.4, -0.6, 0.6), amb=0.28 if dx > 0 else 0.15)
        hm = c.ellipse(hx, hy, 2.4, 2.2)
        c.sphere(hm, fur, hx - 1, hy - 1.4, 3, 3, amb=0.3)
        c.sphere(c.ellipse(hx + 1.6, hy + 0.4, 1.3, 1.1), face, hx + 1, hy, 1.6, 1.6, amb=0.45)          # the pug snout and its nose-leaf
        if f.get('crest'):
            cr = c.mat(f['crest'], 2)
            for dx in (-2.4, -0.8): c.face(c.poly([(cx + dx - 0.9, cy - 2.4), (cx + dx - 0.4, cy - 5.0), (cx + dx + 0.8, cy - 2.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 0.4, hy - 1.6), (hx + 0.4, hy - 4.0), (hx + 1.0, hy - 1.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        if squint: c.put(hx + 0.4, hy - 0.2, PAL.col('ink', 1)); c.put(hx + 1.2, hy - 0.2, PAL.col('ink', 1))
        else: c.put(hx + 0.8, hy - 0.6, PAL.col(*f['eye']))
        if mouth:
            c.put(hx + 1.6, hy + 1.6, PAL.col('ink', 1)); c.put(hx + 2.4, hy + 1.6, PAL.col('ink', 1)); c.put(hx + 1.6, hy + 2.4, PAL.col('salt', 3))
        else: c.put(hx + 1.6, hy + 1.6, PAL.col('salt', 3))                                               # a fang
        layers.append(flat(c))
        c2 = SC(S, k, 4); wing(c2, 1, False, up, spread); layers.append(flat(c2))
        return compose(layers)
    # toward you / away: both wings spread wide, the body between (over the middle of its side-on box, no wider than it: the cards crop there)
    c = SC(S, k, 3)
    cx = 13.6 + lean
    spread = 0.74 - 0.2 * curl
    for s_ in (-1, 1): wing(c, s_, view == 'back', beat, spread)
    fur = c.mat(f['body'], 3, f.get('first')); face = c.mat(f.get('face', f['body']), 2, f.get('face_first', f.get('first')))
    c.sphere(c.ellipse(cx, cy + 0.6, 2.8, 3.4), fur, cx - 1, cy - 1.4, 3.4, 4, amb=0.3)
    hy = cy - 3.0
    for s_ in (-1, 1): c.face(c.poly([(cx + s_ * 0.6 - 0.8, hy - 0.8), (cx + s_ * 2.0, hy - 5.0), (cx + s_ * 2.2 + 0.4, hy - 0.4)]), fur, (-0.3 * s_, -0.6, 0.6), amb=0.28)
    c.sphere(c.ellipse(cx, hy, 2.4, 2.1), fur, cx - 1, hy - 1.4, 3, 3, amb=0.3)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(cx + s_ * 0.6 - 0.6, hy - 1.4), (cx + s_ * 0.9, hy - 3.6), (cx + s_ * 0.6 + 0.6, hy - 1.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if view == 'front':
        c.sphere(c.ellipse(cx, hy + 0.8, 1.2, 0.9), face, cx, hy + 0.4, 1.4, 1.4, amb=0.45)
        c.put(cx - 1.6, hy - 0.6, PAL.col(*f['eye'])); c.put(cx + 1.0, hy - 0.6, PAL.col(*f['eye']))
        c.put(cx - 1.0, hy + 1.8, PAL.col('salt', 3)); c.put(cx + 0.4, hy + 1.8, PAL.col('salt', 3))      # two fangs
        for i in (-1, 1): c.thin_line([(cx + i * 1.0, cy + 3.8), (cx + i * 1.4, cy + 5.0)], PAL.col(f['body'], 0))
    return finish(c)


def bat_frames(f, k=1.0):
    B = lambda **kw: bat(f, k, **kw)
    return [B(beat=0.8), B(beat=-0.6, bob=0.8),
            B(beat=1.0, lean=0.4), B(beat=0.2, bob=-0.6, lean=0.6), B(beat=-0.8, bob=0.6, lean=0.6), B(beat=0.0, bob=-0.2, lean=0.4),
            B(beat=1.0, lean=-1.0, tilt=1.0, bob=-0.6), B(beat=-0.6, lean=1.6, tilt=-0.8, mouth=True), B(beat=0.4, lean=-1.2, squint=True, curl=1.0, bob=0.6),
            B(beat=1.0, lean=-1.6, tilt=1.6, bob=-0.8, mouth=True), B(beat=-0.2, lean=0.8, tilt=-0.4),
            B(view='front', beat=0.8), B(view='front', beat=-0.6, bob=0.6), B(view='back', beat=0.8), B(view='back', beat=-0.6, bob=0.6)]


# ------------------------------------------------------------------ the deep slime (32)
def deep_slime(f, k=1.0, sq=0.0, lift=0, lean=0.0, mouth=False, squint=False, look=1.0, view='side', glow=1.0, burst=0.0):
    """The gem shows through it, glowing (glow: how bright, the wind-ups brighten it); burst: crystal shards out of its top."""
    S = 32; G = 29
    w = 7.2 * (1 + 0.22 * sq); h = 10.6 * (1 - 0.24 * sq); base = G - lift
    side = view == 'side'
    cx = (15.6 if side else 16.0) + lean
    c = SC(S, k, 3)
    bd = c.mat(f['body'], 4, f.get('first')); gem = c.mat(f['gem'], 3, f.get('gem_first', ramp_len(f['gem']) - 3))
    halo = c.mat(f['glow'], 2, f.get('glow_first', 1))
    m = dome(c, cx, base, w, h, 1.6 * (1 + sq * 0.5))
    c.sphere(m, bd, cx - w * 0.35, base - h * 0.85, w * 1.25, h * 0.98, amb=0.16)
    gx = cx - (1.2 if side else 0.0) - lean * 0.2; gy = base - h * 0.34
    c.fill(c.ellipse(gx, gy, 3.6 + 0.6 * glow, 3.0 + 0.5 * glow) & m, halo, 0.45)                 # the glow round the gem, under the skin
    gm = c.poly([(gx, gy - 2.8), (gx + 2.0, gy - 0.6), (gx + 1.0, gy + 2.0), (gx - 1.0, gy + 2.0), (gx - 2.0, gy - 0.6)]) & m     # a cut gem, point up
    c.face(gm & c.rect(gx - 3, gy - 3, gx + 0.1, gy + 3), gem, (-0.6, -0.6, 0.5), amb=0.55)
    c.face(gm & c.rect(gx + 0.1, gy - 3, gx + 3, gy + 3), gem, (0.6, -0.3, 0.5), amb=0.35)
    c.put(gx - 0.6, gy - 1.2, PAL.col(f['gem'], -1))                                              # its glint
    if f.get('stripes'):
        st_ = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for dx_ in ((-4.6, 2.6) if side else (-4.8, 4.0)):
            c.fill(c.poly([(cx + dx_, base - h * 0.9), (cx + dx_ + 1.4, base - h * 0.86), (cx + dx_ + 0.6, base - h * 0.55), (cx + dx_ - 0.8, base - h * 0.58)]) & m, st_, 0.5)
    for (dx_, dy_) in ((0, 0), (1, 0), (-1, 1)): c.put(cx - w * 0.46 + dx_, base - h * 0.74 + dy_, PAL.col(f['shine'], f.get('shine_step', -2)))
    shards = []
    if burst > 0 or f.get('crystals') or f.get('crest'):
        mat_ = c.mat(f.get('crystals', f.get('crest', f['gem'])), 2)
        n_ = [(-3.4, 2.2 + 2.6 * burst, -0.5), (0.2, 3.0 + 3.4 * burst, 0.1), (3.6, 2.0 + 2.4 * burst, 0.5)] if burst > 0 else [(-2.4, 2.0, -0.3), (2.2, 2.4, 0.3)]
        for (dx_, hh, ang) in n_:
            bx = cx + dx_; by = base - h * (1.0 - 0.06 * abs(dx_))
            c.face(c.poly([(bx - 1.1, by + 1.0), (bx + ang * hh, by - hh), (bx + 1.1, by + 1.0)]), mat_, (-0.5, -0.7, 0.5), amb=0.45)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); hx = cx + (2.0 if side else 0.0)
        c.face(c.poly([(hx - 1.1, base - h + 2.4), (hx + (0.6 if side else 0.0), base - h - 1.4), (hx + 1.1, base - h + 2.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if view != 'back':
        ex = cx + (2.6 * look if side else 0.0); ey = int(math.floor(base - h * 0.66))
        eyes(c, f, ex - 0.5, ey, 2.4 if side else 3.0, squint, look if side else 0.0)
        mx = ex + (0.4 if side else 0.0); my = ey + 3
        open_mouth(c, mx, my) if mouth else (c.put(mx - 0.5, my, PAL.col('ink', 1)), c.put(mx + 0.5, my, PAL.col('ink', 1)))
    return finish(c)


def deep_frames(f, k=1.0):
    M = lambda **kw: deep_slime(f, k, **kw)
    return [M(sq=0.0), M(sq=0.14, glow=1.4),
            M(sq=0.42), M(sq=-0.30, lift=1, lean=0.8), M(sq=-0.12, lift=3, lean=1.2), M(sq=0.5, lean=0.6),
            M(sq=-0.3, lean=-0.8, glow=2.0), M(sq=0.4, lean=1.4, mouth=True, burst=1.0, glow=2.0), M(sq=0.28, lean=-1.4, squint=True, glow=0.4),
            M(sq=-0.45, lean=-1.2, glow=2.6, mouth=True), M(sq=0.2, lean=0.8, burst=0.5, glow=1.4),
            M(view='front'), M(view='front', sq=0.22, glow=1.4), M(view='back'), M(view='back', sq=0.22)]


# ------------------------------------------------------------------ the pale newt (32)
def newt(f, k=1.0, phase=0.0, step=None, rear=0.0, mouth=0.0, squint=False, lean=0.0, curl=0.0, view='side'):
    """phase: where the body's S runs along it (the walk); step: the legs (0..1); rear: the head and chest raised (the spit's wind-up);
    curl: the tail swept round (hurt)."""
    S = 32; G = 29; layers = []
    body_c = f['body']
    gc = [PAL.col(f['gill'], f.get('gill_step', 2)), PAL.col(f['gill'], f.get('gill_step', 2) + 1)]
    if view == 'side':
        x0 = 3.0 + lean; x1 = 21.6 + lean; n = 16
        pts = []
        for t in np.linspace(0, 1, n):
            x = x0 + (x1 - x0) * t
            y = G - 2.4 - 0.8 * math.sin((t * 1.3 + phase) * 2 * math.pi) * (1 - t) - rear * max(0.0, t - 0.55) ** 1.4 * 5.0 - curl * (1 - t) ** 2 * 2.6
            pts.append((x, y))
        def prof(t):                                                    # a thin tail thickening into the body, a narrower neck
            if t < 0.5: return 0.5 + 1.5 * (t / 0.5) ** 1.2
            if t < 0.88: return 2.0 + 0.2 * math.sin((t - 0.5) / 0.38 * math.pi)
            return 2.0 - (t - 0.88) * 3.0
        radii = [min(prof(t), max(0.6, G - 0.6 - y)) for t, (x, y) in zip(np.linspace(0, 1, n), pts)]
        hx, hy = pts[-1][0] + 2.6, pts[-1][1] - 0.2 - rear * 0.6
        def legs(c, bd, far):
            col = PAL.col(f.get('legs', body_c), f.get('leg_step', 1) - (1 if far else 0))      # thin and darker than the body, so they show against it
            for (i, ph) in ((12, 0.5), (6, 0.0)):
                x, y = pts[i]; a = ((step or 0.0) + ph + (0.5 if far else 0.0)) * 2 * math.pi
                fx = x + (math.cos(a) * 1.6 if step is not None else (0.6 if i == 12 else -0.4)) + (0.6 if far else 0.0); up = max(0.0, math.sin(a)) * 1.0 if step is not None else 0.0
                elbow = (x + 0.9 + (0.6 if far else 0.0), y + radii[i] + 0.4)
                c.thin_line([(x + (0.6 if far else 0.0), y + radii[i] * 0.5), elbow], col); c.thin_line([elbow, (fx, G - 0.4 - up)], col)
                for d_ in (-0.9, 0.9): c.thin_line([(fx, G - 0.4 - up), (fx + d_, G - up * 0.6)], col)
        # 1. the far legs (darker), behind the body
        c0 = SC(S, k, 2); bd0 = c0.mat(body_c, 3, f.get('first')); legs(c0, bd0, True); layers.append(flat(c0))
        # 2. the tail fin, the body, the head
        c = SC(S, k, 3); bd = c.mat(body_c, 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 2))
        fn = c.mat(f.get('fin', body_c), 2, f.get('fin_first', f.get('first')))
        fm = c.blank()                                                  # the tail's fin, above and below, deepest halfway along it
        for i in range(1, 9):
            x, y = pts[i]; r = radii[i]; hh = 1.8 * math.sin(math.pi * i / 9.0)
            fm |= c.ellipse(x, y - r - hh * 0.3, 0.9, hh * 0.8 + 0.3) | c.ellipse(x, y + r + hh * 0.15, 0.9, hh * 0.4 + 0.2)
        c.fill(fm & c.rect(0, 0, S, G + 0.4), fn, 0.55)
        body_tube(c, pts, radii, bd, belly=bl, belly_k=0.55)
        if f.get('spots'):
            sp = c.mat(f['spots'], 1, f.get('spot_first', 1))
            for i in (5, 8, 11): x, y = pts[i]; c.fill(c.ellipse(x, y - radii[i] * 0.4, 0.8, 0.6), sp, 0.45)
        if f.get('crest'):
            cr = c.mat(f['crest'], 2)
            for i in (8, 11): x, y = pts[i]; c.face(c.poly([(x - 1.0, y - radii[i] + 0.6), (x + 0.2, y - radii[i] - 2.2), (x + 1.0, y - radii[i] + 0.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
        hm = c.ellipse(hx, hy, 2.9, 1.9) | c.ellipse(hx - 1.8, hy + 0.2, 2.0, 1.7)
        c.sphere(hm, bd, hx - 1.2, hy - 1.4, 3.2, 2.4, amb=0.32)
        if mouth > 0:
            c.clear(c.poly([(hx + 0.4, hy + 0.6), (hx + 3.4, hy + 0.1 - mouth * 0.7), (hx + 3.4, hy + 1.4 + mouth * 0.8)]))
            c.put(hx + 1.6, hy + 0.9, PAL.col('berry', 2))
        else: c.thin_line([(hx + 0.4, hy + 0.9), (hx + 2.4, hy + 0.8)], PAL.col(body_c, 0))
        if f.get('horns'):
            hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 1.0, hy - 1.2), (hx - 0.4, hy - 3.4), (hx + 0.4, hy - 1.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        if f.get('eye'): c.put(hx + 0.6, hy - 0.6, PAL.col(*f['eye']))       # (only a form with eyes; the common one is blind)
        layers.append(flat(c))
        # 3. the gills: three feathery fronds behind the head, up and back, each with a frill at its tip; then the near legs
        c2 = SC(S, k, 4); bd2 = c2.mat(body_c, 3, f.get('first'))
        gx, gy = hx - 2.2, hy - 0.4
        for j, (ang, ln) in enumerate(((-1.9, 2.6), (-2.4, 3.2), (-2.9, 2.8))):
            a = ang + rear * 0.15 + (0.3 if squint else 0.0)
            tip = (gx + math.cos(a) * ln, gy + math.sin(a) * ln)
            c2.thin_line([(gx, gy), tip], gc[0])
            c2.put(tip[0], tip[1], gc[1]); c2.put(tip[0] + math.cos(a + 1.6), tip[1] + math.sin(a + 1.6), gc[1])
        legs(c2, bd2, False); layers.append(flat(c2))
        return compose(layers)
    # toward you: the wide flat head, the gill fans up and out at both sides, the fore legs splayed; away: the back, the tail behind
    c = SC(S, k, 3); bd = c.mat(body_c, 3, f.get('first'))
    mid = 16.0; up = 1.0 if step else 0.0
    for s_ in (-1, 1):
        for (dy, dx) in ((-2.6, 3.4), (0.6, 2.6)):
            lift = up if (s_ > 0) == (dy < 0) else 0.0
            limb(c, [(mid + s_ * 1.6, G - 2.6 + dy * 0.4), (mid + s_ * (dx + 0.8), G - 2.6 + dy * 0.3), (mid + s_ * (dx + 1.2), G - 0.8 - lift)], [1.3, 1.1, 1.0], bd)
    if view == 'back':
        body_tube(c, [(mid, G - 5.0), (mid, G - 3.0), (mid + (1.4 if step else -1.4), G - 1.6), (mid + (3.6 if step else -3.6), G - 1.0)], [2.4, 2.2, 1.2, 0.6], bd)
    else:
        c.sphere(c.ellipse(mid, G - 3.0, 2.4, 2.0), bd, mid - 1, G - 4.4, 3, 3, amb=0.3)
    hy = G - 5.2 - up * 0.4
    hm = c.ellipse(mid, hy, 3.4, 2.1); c.sphere(hm, bd, mid - 1.2, hy - 1.4, 3.8, 2.6, amb=0.32)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 1.0 - 0.6, hy - 1.4), (mid + s_ * 1.3, hy - 3.4), (mid + s_ * 1.0 + 0.6, hy - 1.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if view == 'front':
        c.thin_line([(mid - 1.6, hy + 1.0), (mid + 1.6, hy + 1.0)], PAL.col(body_c, 0))
        if f.get('eye'):
            for s_ in (-1, 1): c.put(mid + s_ * 1.6 - (1 if s_ < 0 else 0), hy - 0.4, PAL.col(*f['eye']))
    for s_ in (-1, 1):                                                   # the gill fans: three short fronds each side, up and out
        for j, ang in enumerate((0.35, 0.8, 1.25)):
            base_ = (mid + s_ * 2.6, hy - 0.2)
            tip = (base_[0] + s_ * math.cos(ang) * 2.8, base_[1] - math.sin(ang) * 2.6)
            c.thin_line([base_, tip], gc[0]); c.put(tip[0], tip[1], gc[1])
    return finish(c)


def newt_frames(f, k=1.0):
    N = lambda **kw: newt(f, k, **kw)
    return [N(), N(phase=0.12),
            N(phase=0.0, step=0.0), N(phase=0.25, step=0.25), N(phase=0.5, step=0.5), N(phase=0.75, step=0.75),
            N(rear=0.6, lean=-0.6), N(rear=0.5, lean=1.0, mouth=1.0), N(squint=True, curl=1.0, lean=-0.8, phase=0.3),
            N(rear=1.0, lean=-1.0, mouth=0.5), N(rear=0.3, lean=0.6, mouth=0.4),
            N(view='front'), N(view='front', step=1), N(view='back'), N(view='back', step=1)]


# ------------------------------------------------------------------ the ore crawler (48)
def crawler(f, k=1.0, step=None, bob=0.0, lean=0.0, rear=0.0, jaws=0.0, squint=False, view='side', roll=0.0):
    """step: the legs' ripple (0..1); rear: the front plates lifted (the sting's wind-up); jaws: the mandibles open; roll: curled a
    little (hurt)."""
    S = 48; G = 45; layers = []
    shc = f['shell']
    if view == 'side':
        n = 7; x0 = 10.4 + lean; x1 = 33.4 + lean
        segs = []
        for i in range(n):
            t = i / (n - 1.0)
            x = x0 + (x1 - x0) * t
            y = G - 6.4 + bob - rear * max(0.0, t - 0.5) ** 1.3 * 9.0 - roll * math.sin(math.pi * t) * 1.6 + roll * (abs(t - 0.5) * 2.0) * 1.2
            r = 3.2 + 2.6 * math.sin(math.pi * (0.1 + 0.8 * t)) ** 0.6
            segs.append((x, y, r))
        # 1. the far legs, darker
        c0 = SC(S, k, 2)
        def legs(c, far):
            col = PAL.col(f.get('legs', shc), f.get('leg_step', 1) - (1 if far else 0))
            for i in range(n):
                x, y, r = segs[i]; ph = ((step or 0.0) + i * 0.14 + (0.5 if far else 0.0)) * 2 * math.pi
                sw = math.cos(ph) * (1.2 if step is not None else 0.0); up = max(0.0, math.sin(ph)) * (1.0 if step is not None else 0.0)
                hip = (x + (0.6 if far else 0.0), y + r * 0.55); knee = (x + 1.0 + sw * 0.5 + (0.6 if far else 0.0), y + r * 0.55 + 1.6 - up)
                ft = (x + 0.4 + sw + (0.6 if far else 0.0), min(G, y + r + 3.2) - up)
                c.thin_line([hip, knee], col); c.thin_line([knee, ft], col)
        legs(c0, True); layers.append(flat(c0) if (c0.m >= 0).any() else c0.render() if False else flat(c0))
        # 2. the plates, back to front, each over the one behind; the head shield last
        c = SC(S, k, 3)
        sh = c.mat(shc, 4, f.get('first')); orem = c.mat(f['ore'], 3, f.get('ore_first', 1)); gold = c.mat(f.get('ore2', 'gold'), 2, f.get('ore2_first', 3))
        bl = c.mat(f['belly'], 2, f.get('belly_first', 1))
        tx, ty, tr = segs[0]
        for s_ in (-1, 1):                                                   # the two tail prongs
            c.face(c.poly([(tx - tr * 0.4, ty + 0.4 * s_), (tx - tr - 3.2, ty + 1.2 + s_ * 1.4), (tx - tr * 0.2, ty + 1.4 + s_ * 0.8)]), sh, (-0.4, -0.6, 0.6), amb=0.2 if s_ > 0 else 0.3)
        body = c.blank()
        for i, (x, y, r) in enumerate(segs):
            pm = c.ellipse(x, y, r * 0.9 + 1.0, r) & c.rect(x - r - 3, y - r - 2, x + r + 3, min(G - 1.0, y + r * 0.62))
            c.sphere(pm, sh, x - r * 0.4, y - r * 0.9, r * 1.4, r * 1.3, amb=0.2)
            if i > 0: c.add(pm & ~c.ellipse(x + 1.1, y + 0.1, r * 0.9 + 1.0, r + 0.2), -0.34)   # each plate's back edge in shadow: the seams read
            body |= pm
        c.fill(c.rect(x0 - 2, G - 6.4 + bob + 1.6, x1 + 2, G - 0.4) & body & c.rect(0, max(s_[1] + s_[2] * 0.3 for s_ in segs), S, S), bl, 0.45)
        hx, hy, hr = segs[-1][0] + 4.2, segs[-1][1] + 0.6 - rear * 1.2, 3.6     # the head shield
        hm = c.ellipse(hx, hy, hr, hr * 0.82) & c.rect(hx - hr - 1, hy - hr - 1, hx + hr + 1, min(G - 1.0, hy + hr * 0.7))
        c.sphere(hm, sh, hx - 1.4, hy - hr, hr * 1.3, hr * 1.2, amb=0.32)
        c.add(hm & ~c.ellipse(hx + 1.1, hy + 0.1, hr, hr * 0.82 + 0.2), -0.34)                # the head shield's seam
        for (i, dx, dy, sc_) in ((1, 0.2, -1.0, 1.0), (2, -0.6, -1.2, 1.3), (3, 0.4, -1.4, 1.1), (4, -0.2, -1.3, 1.4), (5, 0.6, -1.1, 1.0)):   # raw ore between the plates
            x, y, r = segs[i]; ox, oy = x + dx - r * 0.5, y - r + dy + 0.6
            c.face(c.poly([(ox - 1.4 * sc_, oy + 1.2), (ox - 0.6 * sc_, oy - 1.4 * sc_), (ox + 0.8 * sc_, oy - 1.0 * sc_), (ox + 1.4 * sc_, oy + 1.2)]), orem, (-0.5, -0.7, 0.5), amb=0.35)
            if i in (2, 4): c.put(ox - 0.2, oy - 1.0 * sc_, PAL.col(f.get('ore2', 'gold'), -1))
        if f.get('crystals'):
            cr = c.mat(f['crystals'], 2)
            for i in (2, 4): x, y, r = segs[i]; c.face(c.poly([(x - 1.0, y - r + 0.6), (x + 0.4, y - r - 3.0), (x + 1.2, y - r + 0.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 1.2, hy - hr + 0.8), (hx - 0.2, hy - hr - 2.6), (hx + 0.8, hy - hr + 0.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        ec = PAL.col(*f['eye'])
        if squint: c.put(hx + 0.8, hy - 0.6, PAL.col('ink', 1)); c.put(hx + 1.6, hy - 0.6, PAL.col('ink', 1))
        else: c.put(hx + 1.2, hy - 1.0, ec); c.put(hx + 1.2, hy - 0.2, ec)
        layers.append(flat(c))
        # 3. the mandibles, the feelers and the near legs
        c2 = SC(S, k, 4); mdm = c2.mat(f['jaw'], 2, f.get('jaw_first', 2))
        for s_ in (-1, 1):
            o = jaws * (1.2 if s_ < 0 else 0.6)
            p0 = (hx + hr - 0.8, hy + 1.2 + s_ * 0.3)
            limb(c2, [p0, (p0[0] + 2.2, p0[1] + s_ * o * 0.6 + 0.4), (p0[0] + 3.2, p0[1] + s_ * (o + 0.2) - 0.4)], [1.2, 0.9, 0.7], mdm, far=(s_ < 0))
        ac = PAL.col(f.get('legs', shc), f.get('leg_step', 1))
        for s_ in (0, 1):
            base_ = (hx + 1.0 - s_ * 0.8, hy - hr * 0.6)
            c2.thin_line([base_, (base_[0] + 2.6 + rear * 0.4, base_[1] - 2.6 - s_ * 0.6 - rear), (base_[0] + 4.6 + rear * 0.6, base_[1] - 2.4 - s_ * 1.0 - rear * 1.8)], ac)
        legs(c2, False); layers.append(flat(c2))
        return compose(layers)
    # toward you: the head shield and its feelers, the plates rising behind it, the legs splayed out at both sides; away: the tail end
    c = SC(S, k, 3); sh = c.mat(shc, 4, f.get('first')); orem = c.mat(f['ore'], 3, f.get('ore_first', 1))
    mid = 24.0; up = 1.0 if step else 0.0
    col = PAL.col(f.get('legs', shc), f.get('leg_step', 1))
    for s_ in (-1, 1):
        for i in range(4):
            lift = up if (i + (s_ > 0)) % 2 == 0 else 0.0
            hip = (mid + s_ * 5.6, G - 5.6 - i * 0.6); knee = (mid + s_ * (8.4 + i * 0.8), G - 6.6 - i * 0.9 - lift); ft = (mid + s_ * (9.6 + i * 1.3), G - i * 0.6 - lift)
            c.thin_line([hip, knee], col); c.thin_line([knee, ft], col)
    bm = c.ellipse(mid, G - 6.4, 8.0, 5.6) & c.rect(0, 0, S, G - 1.2)
    c.sphere(bm, sh, mid - 3, G - 12, 9, 7, amb=0.22)
    for (dx, sc_) in ((-4.0, 1.0), (0.0, 1.4), (4.0, 1.1)):
        ox, oy = mid + dx, G - 11.6 + abs(dx) * 0.3
        c.face(c.poly([(ox - 1.4 * sc_, oy + 1.4), (ox - 0.6 * sc_, oy - 1.4 * sc_), (ox + 0.8 * sc_, oy - 1.0 * sc_), (ox + 1.4 * sc_, oy + 1.4)]), orem, (-0.5, -0.7, 0.5), amb=0.35)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2)
        for dx in (-6.0, 6.0): c.face(c.poly([(mid + dx - 1.0, G - 10.0), (mid + dx * 1.1, G - 13.4), (mid + dx + 1.0, G - 10.0)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if view == 'front':
        hm = c.ellipse(mid, G - 4.6, 5.4, 3.6) & c.rect(0, 0, S, G - 1.0)
        c.sphere(hm, sh, mid - 2, G - 8, 6, 4.4, amb=0.3)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2)
            for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 2.0 - 0.8, G - 7.2), (mid + s_ * 2.6, G - 10.0), (mid + s_ * 2.0 + 0.8, G - 7.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        ec = PAL.col(*f['eye'])
        for s_ in (-1, 1): c.put(mid + s_ * 2.4 - (1 if s_ < 0 else 0), G - 5.4, ec)
        jw = c.mat(f['jaw'], 2, f.get('jaw_first', 2))
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 0.6, G - 3.4), (mid + s_ * 2.0, G - 1.8), (mid + s_ * 0.4, G - 1.4)]), jw, (0.0, -0.4, 0.9), amb=0.45)
        for s_ in (-1, 1): c.thin_line([(mid + s_ * 1.4, G - 7.6), (mid + s_ * 4.0, G - 11.0), (mid + s_ * 6.6, G - 11.6)], col)
    else:
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 1.0, G - 3.6), (mid + s_ * 4.6, G - 1.2), (mid + s_ * 2.6, G - 1.0)]), sh, (-0.3 * s_, -0.5, 0.8), amb=0.3)
        for i in range(3): c.add(c.ellipse(mid, G - 6.4 + i * 1.6, 7.6 - i * 1.4, 0.5) & bm, -0.14)
    return finish(c)


def crawler_frames(f, k=1.0):
    C = lambda **kw: crawler(f, k, **kw)
    return [C(), C(bob=-0.4, jaws=0.4),
            C(step=0.0), C(step=0.25, bob=-0.5), C(step=0.5), C(step=0.75, bob=-0.5),
            C(rear=0.6, lean=-1.0, jaws=0.6), C(rear=0.25, lean=1.6, jaws=1.0), C(roll=1.0, lean=-1.0, squint=True),
            C(rear=0.8, lean=-1.2, jaws=1.0), C(rear=0.15, lean=0.8, jaws=0.4),
            C(view='front'), C(view='front', step=1), C(view='back'), C(view='back', step=1)]


# ------------------------------------------------------------------ the stalagmite crab (48): the rock it carries
def stalagmite(f, P, k, mid, cy, RX, RY, away, crouch):
    """A spire of drip-stone rooted on the back of the crab's shell (behind its eyes): lumpy, not a clean cone, bulging where the
    drips ran, a worn round tip; a few ragged rings where the water left it; lit from the left."""
    S = P['S']; c = SC(S, k, 2)
    st = c.mat(f['rock'], 4, f.get('rock_first', 1)); rg = c.mat(f.get('ring', f['rock']), 2, f.get('ring_first', 1))
    foot = cy - RY * 0.2; H = P['spire_h']; W = P['spire_w']; tx = mid - 0.4 + P.get('spire_dx', 0.0)
    prof = [(0.0, 1.0), (0.12, 0.92), (0.22, 1.0), (0.34, 0.74), (0.46, 0.8), (0.6, 0.52), (0.72, 0.56), (0.84, 0.32), (0.94, 0.2), (1.0, 0.0)]
    left = [(tx - W * w_ - (0.4 if i % 2 else 0.0), foot - H * h_) for i, (h_, w_) in enumerate(prof)]
    right = [(tx + W * w_ * 0.92 + (0.3 if i % 3 == 1 else 0.0), foot - H * h_) for i, (h_, w_) in enumerate(prof)]
    cone = c.poly(left + right[::-1]) | c.ellipse(tx, foot - H + 1.0, 1.4, 1.4)
    c.cylinder(cone, st, tx - W, tx + W, amb=0.24)
    for (fy, part) in ((0.2, 1.0), (0.42, 0.7), (0.66, 0.85)):          # ragged rings: a darker ledge under each bulge
        y = foot - H * fy; wy = W * (1.0 - fy * 0.85)
        c.fill(c.ellipse(tx - wy * (1 - part) * 0.5, y, wy * part, 0.6) & cone & ~c.ellipse(tx, y - 0.8, wy, 0.6), rg, 0.3)
    if f.get('moss'):
        mo = c.mat(f['moss'], 2, f.get('moss_first', 2))
        for (dx, fy, r) in ((-W * 0.5, 0.1, 1.7), (W * 0.4, 0.28, 1.3), (-W * 0.25, 0.5, 1.1)): c.fill(c.ellipse(tx + dx, foot - H * fy, r, r * 0.7) & cone, mo, 0.55)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2)
        for (dx, fy) in ((-W * 0.6, 0.18), (W * 0.55, 0.3)): x, y = tx + dx, foot - H * fy; c.face(c.poly([(x - 1.0, y + 0.8), (x + dx * 0.25, y - 2.6), (x + 1.0, y + 0.8)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(tx + s_ * W * 0.5 - 0.9, foot - H * 0.32), (tx + s_ * (W * 0.5 + 1.6), foot - H * 0.32 - 3.2), (tx + s_ * W * 0.5 + 0.9, foot - H * 0.36)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return flat(c)


def stalag_frames(f, P, k=1.0):
    C = lambda **kw: crab(f, P, k, **kw)
    A, B = ('L0', 'L2', 'R1', 'R3'), ('L1', 'L3', 'R0', 'R2')
    return [
        C(crouch=1.4, claws='guard'), C(crouch=1.0, claws='rest', bob=-0.2),            # 0-1 idle: crouched under its rock, peeping
        C(lift=A, lean=0.0), C(lift=(), bob=-1.0, lean=0.5), C(lift=B, lean=0.8), C(lift=(), bob=-1.0, lean=0.3),    # 2-5 the scuttle
        C(claws='open', crouch=1.0, lean=-0.6),                                         # 6 wind-up
        C(claws='snap', snap=1.0, lean=0.8, crouch=0.6),                                # 7 strike: the stony claw slams down
        C(claws='guard', squint=True, crouch=1.6, lean=-0.8),                           # 8 hurt: in under the rock
        C(claws='high', crouch=0.4, lean=-1.0),                                         # 9 deep wind-up: both claws high
        C(claws='snap', snap=0.85, lean=0.2, bob=-0.6),                                 # 10 follow-through
        C(lift=A), C(lift=B, bob=-1.0), C(lift=A, away=True), C(lift=B, bob=-1.0, away=True),
    ]


# ------------------------------------------------------------------ the tunnel worm (64)
def worm(f, k=1.0, phase=0.0, rear=1.0, reach=0.0, mouth=0.0, squint=False, lean=0.0, coil=0.0, view='side'):
    """rear: how high the front end stands (1 its usual rise); reach: the front thrown forward and down (the lunge); mouth: the maw
    open; coil: the body bunched back (the wind-up)."""
    S = 64; G = 61
    c = SC(S, k, 3)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    gd = c.mat(f['girdle'], 3, f.get('girdle_first', 2)); mw_ = c.mat(f['maw'], 2, f.get('maw_first', 1))
    def rings(pts, radii, m, every=2, start=1):
        """A darker seam across the body at every other point: the worm's rings, square to its length."""
        nrm = front_normals(pts)
        for i in range(start, len(pts) - 1, every):
            (x, y), r = pts[i], radii[i]; nx, ny = nrm[i]
            c.add(seg_mask(c, (x - nx * r * 1.1, y - ny * r * 1.1), (x + nx * r * 1.1, y + ny * r * 1.1), 0.55) & m, -0.24)
    if view == 'side':
        n = 24; pts = []
        x0 = 7.0 + lean - coil * 1.0; x1 = 44.0 + lean - coil * 3.0 + reach * 4.0
        for i in range(n):
            t = i / (n - 1.0)
            if t < 0.6:                                                   # lying in a low bend on the ground
                u = t / 0.6; x = x0 + (x1 - 12.0 - x0) * u; y = G - 4.6 - 1.8 * math.sin((u * 1.0 + phase) * 2 * math.pi) * (1 - u * 0.4)
            else:                                                         # the front rears up and bends forward
                u = (t - 0.6) / 0.4; bx = x1 - 12.0
                hgt = (19.0 * rear - reach * 11.0)
                x = bx + 12.0 * math.sin(u * math.pi / 2) ** 0.8 + reach * 5.0 * u * u
                y = G - 4.6 - 1.8 * math.sin(phase * 2 * math.pi) * 0.6 * (1 - u) - hgt * math.sin(u * math.pi * 0.62) + reach * 5.0 * u ** 2
            pts.append((x, y))
        radii = [1.4 + 5.2 * math.sin(math.pi * (0.02 + 0.5 * t)) ** 0.9 for t in np.linspace(0, 1, n)]          # a tapering tail end
        radii = [min(r, max(1.0, G + 0.4 - y)) for r, (x, y) in zip(radii, pts)]          # its belly on the feet row, the outline under it
        m = body_tube(c, pts, radii, bd, belly=bl, belly_k=0.8)
        rings(pts, radii, m)
        gi = int(n * 0.72)                                                # the girdle band, a third of the way back from the front: round the reared neck
        gm = c.blank()
        for i in (gi, gi + 1): x, y = pts[i]; gm |= c.ellipse(x, y, radii[i] + 0.3, radii[i] + 0.3)
        c.sphere(gm & m, gd, pts[gi][0] - 1.4, pts[gi][1] - radii[gi], radii[gi] * 2.0, radii[gi] * 2.0, amb=0.3)
        if f.get('stripes'):
            st_ = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
            for i in range(3, n - 4, 3): x, y = pts[i]; c.fill(c.ellipse(x, y - radii[i] * 0.55, 0.9, radii[i] * 0.35) & m, st_, 0.45)
        if f.get('crystals'):
            cr = c.mat(f['crystals'], 2)
            for i in (5, 9, 13): x, y = pts[i]; c.face(c.poly([(x - 1.2, y - radii[i] + 0.8), (x + 0.4, y - radii[i] - 3.2), (x + 1.4, y - radii[i] + 0.8)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
        # the front end: a blunt round tip, the maw at its front (seen at an angle) with a pale lip round it, teeth when it opens
        a_, b_ = pts[-2], pts[-1]; dx, dy = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(dx, dy) or 1.0; ux, uy = dx / L, dy / L
        tip = (b_[0] + ux * radii[-1] * 0.5, b_[1] + uy * radii[-1] * 0.5); R = radii[-1] + 0.3
        hm = c.ellipse(tip[0], tip[1], R, R)
        c.sphere(hm, bd, tip[0] - R * 0.5, tip[1] - R * 0.8, R * 1.4, R * 1.4, amb=0.28)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2)
            for s_ in (-1, 1): c.face(c.poly([(tip[0] - 1.0 + s_ * 1.4, tip[1] - R + 1.0), (tip[0] + s_ * 1.8 - ux * 0.5, tip[1] - R - 2.8), (tip[0] + 1.0 + s_ * 1.4, tip[1] - R + 1.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        mo = (tip[0] + ux * R * 0.5, tip[1] + uy * R * 0.5)
        ang = math.atan2(uy, ux)
        def oval(cx_, cy_, w_, h_):
            return c.poly([(cx_ + math.cos(t) * w_ * math.cos(ang) - math.sin(t) * h_ * math.sin(ang), cy_ + math.cos(t) * w_ * math.sin(ang) + math.sin(t) * h_ * math.cos(ang)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)])
        mw, mh = R * 0.38 * (0.7 + 0.6 * mouth), R * 0.62 * (0.55 + 0.55 * mouth)
        if mouth > 0.15:                                                  # open: a pale lip round a dark red maw
            c.fill(oval(mo[0], mo[1], mw + 0.9, mh + 0.9) & hm, bl, 0.62)
            c.fill(oval(mo[0] + ux * 0.3, mo[1] + uy * 0.3, mw, mh) & hm, mw_, 0.25)
        else:                                                             # shut: a puckered slit across the blunt end
            c.add(seg_mask(c, (mo[0] - uy * mh * 0.8, mo[1] + ux * mh * 0.8), (mo[0] + uy * mh * 0.8, mo[1] - ux * mh * 0.8), 0.6) & hm, -0.45)
        img = finish(c)
        if mouth > 0.15:                                                  # pale teeth round the rim of the maw
            a = np.array(img); tc = PAL.col(f.get('teeth', 'bark_pale'), -1)
            for th in np.linspace(0, 2 * math.pi, 10, endpoint=False):
                x = mo[0] + ux * 0.3 + math.cos(th) * mw * 0.9 * math.cos(ang) - math.sin(th) * mh * 0.9 * math.sin(ang)
                y = mo[1] + uy * 0.3 + math.cos(th) * mw * 0.9 * math.sin(ang) + math.sin(th) * mh * 0.9 * math.cos(ang)
                xx, yy = int(c.X(x)), int(c.Y(y))
                if 0 <= xx < a.shape[1] and 0 <= yy < a.shape[0] and a[yy, xx, 3]: a[yy, xx, :3] = tc
            img = Image.fromarray(a, 'RGBA')
        return img
    # toward you: the front reared up facing us, the round maw in the middle of its blunt end, the body coiled at its foot; away: the
    # coils and the reared back
    mid = 30.0; up = 1.0 if rear > 1.2 else 0.0
    coilp = [(mid - 13.0, G - 3.0), (mid - 6.0, G - 2.6), (mid + 2.0, G - 3.0), (mid + 9.0, G - 4.6), (mid + 11.0, G - 7.0)]
    cm = body_tube(c, coilp, [2.4, 4.2, 5.2, 5.6, 5.6], bd, belly=bl, belly_k=0.62)
    rings(coilp, [2.4, 4.2, 5.2, 5.6, 5.6], cm, every=1, start=1)
    col = [(mid + 2.4, G - 6.0), (mid + 1.2, G - 12.0), (mid + 0.2, G - 18.0), (mid - 0.4, G - 23.0 - up * 1.4)]
    cr_ = [6.0, 6.0, 6.2, 6.4]
    m = body_tube(c, col, cr_, bd, belly=(bl if view == 'front' else None), belly_k=0.75)
    for yy in (G - 9.0, G - 14.6, G - 20.2):
        c.add(c.ellipse(mid + 0.6, yy, 6.4, 0.7) & ~c.ellipse(mid + 0.6, yy - 0.8, 6.4, 0.7) & m, -0.22)
    gm = c.ellipse(mid + 1.0, G - 12.0, 6.6, 1.8) & m
    c.sphere(gm, gd, mid - 1.0, G - 14.0, 7, 3, amb=0.3)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2)
        for dx in (-6.4, 6.8): c.face(c.poly([(mid + dx - 1.2, G - 15.0), (mid + dx * 1.15, G - 19.6), (mid + dx + 1.2, G - 15.0)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    tx, ty = col[-1]
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(tx + s_ * 3.0 - 1.0, ty - 4.4), (tx + s_ * 3.8, ty - 8.0), (tx + s_ * 3.0 + 1.0, ty - 4.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if view == 'front':
        mw = 3.4 * (0.7 + 0.4 * mouth)
        if mouth > 0.15:
            c.fill(c.ellipse(tx, ty + 0.4, mw + 1.1, mw + 0.9), bl, 0.62)
            c.fill(c.ellipse(tx, ty + 0.4, mw, mw * 0.92), mw_, 0.25)
        else:                                                             # shut: a puckered star of creases at the middle of its end
            for th in (0.0, 1.05, 2.1):
                c.add(seg_mask(c, (tx - math.cos(th) * 2.2, ty + 0.4 - math.sin(th) * 2.0), (tx + math.cos(th) * 2.2, ty + 0.4 + math.sin(th) * 2.0), 0.5), -0.4)
        img = finish(c)
        a = np.array(img); tc = PAL.col(f.get('teeth', 'bark_pale'), -1)
        for th in np.linspace(0, 2 * math.pi, 12, endpoint=False):
            xx, yy = int(c.X(tx + math.cos(th) * mw * 0.88)), int(c.Y(ty + 0.4 + math.sin(th) * mw * 0.82))
            if 0 <= xx < a.shape[1] and 0 <= yy < a.shape[0] and a[yy, xx, 3]: a[yy, xx, :3] = tc
        return Image.fromarray(a, 'RGBA')
    return finish(c)


def worm_frames(f, k=1.0):
    W = lambda **kw: worm(f, k, **kw)
    return [W(), W(phase=0.1, rear=1.06, mouth=0.2),
            W(phase=0.0), W(phase=0.25, rear=0.94, lean=0.6), W(phase=0.5, lean=1.0), W(phase=0.75, rear=0.94, lean=0.6),
            W(coil=1.0, rear=1.1, mouth=0.6, lean=-1.0), W(reach=0.45, mouth=1.0, rear=1.0, lean=0.4), W(rear=0.7, squint=True, phase=0.4, lean=-1.2, coil=0.6),
            W(coil=1.6, rear=1.12, mouth=1.0, lean=-0.6), W(reach=0.25, mouth=0.5, rear=0.95, lean=0.3),
            W(view='front', mouth=0.5), W(view='front', mouth=0.8, rear=1.4), W(view='back'), W(view='back', rear=1.4)]


# ------------------------------------------------------------------ the species
BAT_FORMS = [
    {'name': 'common', 'body': 'hair_brown', 'first': 1, 'face': 'clay', 'face_first': 2, 'wing': 'basalt', 'wing_first': 2, 'bone': 'hair_black', 'bone_step': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Wildmark', 'body': 'hair_ginger', 'first': 0, 'face': 'clay', 'face_first': 3, 'wing': 'leaf_autumn', 'wing_first': 0, 'bone': 'bark_dark', 'bone_step': 1, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 0, 'face': 'cloth_pink', 'face_first': 3, 'wing': 'cloth_pink', 'wing_first': 2, 'bone': 'stone', 'bone_step': 2, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'coal', 'first': 1, 'face': 'rust', 'face_first': 1, 'wing': 'rust', 'wing_first': 0, 'bone': 'fire', 'bone_step': 1, 'eye': ('petal_yellow', 3), 'crest': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'face': 'petal_yellow', 'face_first': 2, 'wing': 'brass', 'wing_first': 1, 'bone': 'bark', 'bone_step': 1, 'eye': ('ink', 0), 'horns': 'marble'},
]
DEEP_FORMS = [
    {'name': 'common', 'body': 'cloth_navy', 'first': 1, 'gem': 'crystal_blue', 'glow': 'water_teal', 'glow_first': 2, 'shine': 'foam', 'eye': ('salt', 3)},
    {'name': 'Wildmark', 'body': 'cloth_teal', 'first': 0, 'gem': 'crystal_pink', 'glow': 'magic_pink', 'glow_first': 1, 'shine': 'foam', 'eye': ('salt', 3), 'stripes': 'cloth_navy', 'stripe_first': 1},
    {'name': 'Pale', 'body': 'petal_white', 'first': 0, 'gem': 'crystal_pink', 'glow': 'cloth_pink', 'glow_first': 3, 'shine': 'foam', 'eye': ('petal_red', 2), 'pupil': ('berry', 0)},
    {'name': 'Ember', 'body': 'rust', 'first': 0, 'gem': 'fire', 'glow': 'ember', 'glow_first': 2, 'shine': 'petal_yellow', 'eye': ('petal_yellow', 3), 'crest': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'gem': 'crystal_blue', 'glow': 'petal_yellow', 'glow_first': 3, 'shine': 'foam', 'eye': ('salt', 3), 'horns': 'marble'},
]
NEWT_FORMS = [
    {'name': 'common', 'body': 'cloth_pink', 'first': 2, 'belly': 'petal_white', 'belly_first': 2, 'fin': 'cloth_pink', 'fin_first': 3, 'gill': 'petal_red', 'gill_step': 1, 'legs': 'cloth_pink', 'leg_step': 1},
    {'name': 'Wildmark', 'body': 'clay', 'first': 2, 'belly': 'fur_cream', 'belly_first': 2, 'fin': 'clay', 'fin_first': 3, 'gill': 'berry', 'gill_step': 1, 'spots': 'bark', 'spot_first': 1},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'belly': 'snow', 'belly_first': 3, 'fin': 'petal_white', 'fin_first': 2, 'gill': 'cloth_pink', 'gill_step': 2, 'eye': ('petal_red', 1), 'legs': 'stone', 'leg_step': 3},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'belly': 'petal_blue', 'belly_first': 2, 'fin': 'petal_yellow', 'fin_first': 2, 'gill': 'petal_yellow', 'gill_step': 2, 'crest': 'petal_yellow', 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'belly_first': 3, 'fin': 'brass', 'fin_first': 2, 'gill': 'salt', 'gill_step': 2, 'horns': 'marble'},
]
CRAWLER_FORMS = [
    {'name': 'common', 'shell': 'slate', 'first': 1, 'belly': 'stone', 'belly_first': 1, 'ore': 'copper', 'ore_first': 1, 'ore2': 'gold', 'jaw': 'bark_pale', 'jaw_first': 2, 'legs': 'slate', 'leg_step': 1, 'eye': ('petal_red', 2)},
    {'name': 'Wildmark', 'shell': 'stone_warm', 'first': 1, 'belly': 'sand', 'belly_first': 2, 'ore': 'gold', 'ore_first': 2, 'ore2': 'copper', 'jaw': 'bark_pale', 'jaw_first': 2, 'legs': 'bark', 'leg_step': 1, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'shell': 'obsidian', 'first': 1, 'belly': 'cloth_purple', 'belly_first': 1, 'ore': 'crystal_violet', 'ore_first': 1, 'ore2': 'crystal_pink', 'jaw': 'petal_violet', 'jaw_first': 2, 'legs': 'obsidian', 'leg_step': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Frost', 'shell': 'mithril', 'first': 0, 'belly': 'snow', 'belly_first': 2, 'ore': 'crystal_blue', 'ore_first': 1, 'ore2': 'foam', 'jaw': 'snow', 'jaw_first': 2, 'legs': 'slate', 'leg_step': 1, 'eye': ('cloth_navy', 0), 'crystals': 'ice'},
    {'name': 'Gilded', 'shell': 'gold', 'first': 1, 'belly': 'petal_yellow', 'belly_first': 2, 'ore': 'silver', 'ore_first': 1, 'ore2': 'salt', 'jaw': 'salt', 'jaw_first': 2, 'legs': 'brass', 'leg_step': 1, 'eye': ('ink', 0), 'horns': 'marble'},
]
STALAG = dict(S=48, shell=(9.6, 4.2), height=3.6, u=1.3, leg_w=1, eye_gap=2.8, stalk=3.0, arm_w=2.4, pincer=3.0, big=1.0,
              spire=stalagmite, spire_h=18.0, spire_w=5.6)
STALAG_FORMS = [
    {'name': 'common', 'shell': 'stone', 'first': 1, 'belly': 'stone_warm', 'belly_first': 3, 'claw': 'stone', 'claw_first': 2, 'tip': 'slate', 'tip_first': 0, 'legs': 'stone', 'leg_step': 1, 'rock': 'stone_warm', 'rock_first': 1, 'ring': 'stone', 'ring_first': 1},
    {'name': 'Wildmark', 'shell': 'clay', 'first': 1, 'belly': 'sand', 'belly_first': 3, 'claw': 'clay', 'claw_first': 2, 'tip': 'bark_dark', 'legs': 'clay', 'leg_step': 1, 'rock': 'sandstone', 'rock_first': 1, 'ring': 'clay', 'ring_first': 1},
    {'name': 'Dusk', 'shell': 'obsidian', 'first': 1, 'belly': 'cloth_purple', 'belly_first': 2, 'claw': 'obsidian', 'claw_first': 2, 'tip': 'petal_yellow', 'tip_first': 1, 'legs': 'obsidian', 'leg_step': 1, 'rock': 'basalt', 'rock_first': 1, 'ring': 'cloth_purple', 'ring_first': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Bloom', 'shell': 'stone', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'claw': 'stone', 'claw_first': 2, 'tip': 'leaf_dark', 'legs': 'stone', 'leg_step': 1, 'rock': 'stone_warm', 'rock_first': 1, 'ring': 'stone', 'ring_first': 1, 'moss': 'leaf', 'moss_first': 3},
    {'name': 'Gilded', 'shell': 'gold', 'first': 1, 'belly': 'petal_yellow', 'belly_first': 2, 'claw': 'gold', 'claw_first': 2, 'tip': 'salt', 'tip_first': 2, 'legs': 'brass', 'leg_step': 1, 'rock': 'marble', 'rock_first': 1, 'ring': 'gold', 'ring_first': 2, 'horns': 'marble'},
]
WORM_FORMS = [
    {'name': 'common', 'body': 'clay', 'first': 1, 'belly': 'cloth_pink', 'belly_first': 3, 'girdle': 'clay', 'girdle_first': 3, 'maw': 'berry', 'maw_first': 0, 'teeth': 'bark_pale'},
    {'name': 'Wildmark', 'body': 'mud', 'first': 2, 'belly': 'sand', 'belly_first': 2, 'girdle': 'clay', 'girdle_first': 3, 'maw': 'berry', 'maw_first': 0, 'teeth': 'bark_pale', 'stripes': 'bark_dark', 'stripe_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'petal_violet', 'belly_first': 1, 'girdle': 'petal_violet', 'girdle_first': 2, 'maw': 'petal_yellow', 'maw_first': 0, 'teeth': 'petal_yellow'},
    {'name': 'Frost', 'body': 'mithril', 'first': 0, 'belly': 'snow', 'belly_first': 3, 'girdle': 'ice', 'girdle_first': 1, 'maw': 'cloth_navy', 'maw_first': 1, 'teeth': 'foam', 'crystals': 'ice'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'belly_first': 3, 'girdle': 'brass', 'girdle_first': 3, 'maw': 'brass', 'maw_first': 0, 'teeth': 'salt', 'horns': 'marble'},
]

SPECIES = {'cave_bat': (None, BAT_FORMS, lambda f, P, k=1.0: bat_frames(f, k)), 'gloom_slime': (None, DEEP_FORMS, lambda f, P, k=1.0: deep_frames(f, k)),
           'blind_newt': (None, NEWT_FORMS, lambda f, P, k=1.0: newt_frames(f, k)), 'ore_crawler': (None, CRAWLER_FORMS, lambda f, P, k=1.0: crawler_frames(f, k)),
           'stalag_crab': (STALAG, STALAG_FORMS, stalag_frames), 'tunnel_worm': (None, WORM_FORMS, lambda f, P, k=1.0: worm_frames(f, k))}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--install' in sys.argv: install(sid, rs)
        print(peek(sid, rs))
