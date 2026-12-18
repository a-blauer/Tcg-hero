# 0.92.0 (cr4): the creatures of the caves and the ruined dungeons, which live under every region and so belong to none of them (the
# region helpers each drew their own zones' species; these were left over, and the High Reaches' helper drew them with its rig).
# Caves: CAVE BAT (a small bat with huge ears and tiny eyes: it hunts by sound), ORE CRAWLER (a pill bug of plated stone with nuggets of
# ore on its back), BLIND NEWT (a pale axolotl-like newt, feathery gills, no working eyes), STALAG CRAB (a crab under a boulder of a shell
# with stalagmites on it), GLOOM SLIME (a dark slime with a gem inside), TUNNEL WORM (a great ringed worm with a round mouth of teeth).
# Ruins: RUST KNIGHT (an empty suit of armor, drawn with the folk rig in art92_cr4_folk.py), TOMB SCARAB (a scarab with gold markings),
# CANDLE WISP (a living candle stub on its dish), MIMIC (a treasure chest with a mouth), GARGOYLE (a crouching winged stone demon),
# ARCHIVE SERPENT (a banded snake, drawn with the serpent rig in art92_cr4_bugs.py).
# Frames as every sheet: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr4_rig import *
from art92_cr4_bugs import geode, crab_frames, serpent_frames, _insect_leg
import art92_cr4_folk as folk


# ================================================================== CAVE BAT
def cave_bat(f, k=1.0, dy=0, wing=0, squint=False, scream=False, front=False, back=False, lean=0.0):
    """wing: 0 up, 1 level, 2 down. A round furry body, two ears taller than its head (the near one with a pink inside), a pug snout
    with a nose leaf, pin eyes; it screams (mouth open, fangs) to strike. The far wing behind the body, the near one over it."""
    S = 32; layers = []; cx, cy = 16.0 + lean * 1.5, 17.5 + dy; r = 4.2
    wy = {0: -5.5, 1: -1.0, 2: 3.5}[wing]
    def wing_poly(c, mem, arm, sgn, far):
        root = (cx + sgn * 2.2, cy - 1.0); wrist = (cx + sgn * 7.6, cy - 2.6 + wy * 0.7); tip = (cx + sgn * 12.0, cy + wy)
        pts = [root, wrist, tip, (cx + sgn * 10.4, cy + wy * 0.5 + 2.6), (cx + sgn * 8.0, cy + wy * 0.3 + 1.6), (cx + sgn * 5.6, cy + wy * 0.25 + 2.8), (cx + sgn * 2.8, cy + 2.2)]
        m = c.poly(pts); c.face(m, mem, (sgn * 0.3 - 0.3, -0.4, 0.8), amb=0.34 - (0.14 if far else 0))
        limb(c, [root, wrist, tip], [1.4, 1.1, 0.8], arm, far=far, shade='flat', lit=0.45)
        limb(c, [wrist, (cx + sgn * 8.0, cy + wy * 0.3 + 1.6)], [0.8, 0.8], arm, far=far, shade='flat', lit=0.4)      # a finger bone
        return m
    if not front and not back:
        c0 = SC(S, k, 2); mem0 = c0.mat(f['wing'], 2, f.get('wing_first')); arm0 = c0.mat(f['body'], 3, f.get('first'))
        wing_poly(c0, mem0, arm0, -1, True)
        c0.face(c0.poly([(cx - 0.6, cy - r + 1.2), (cx - 2.6, cy - r - 4.6), (cx + 1.0, cy - r + 0.4)]), arm0, (-0.5, -0.5, 0.7), amb=0.25)   # the far ear
        layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); mem = c.mat(f['wing'], 2, f.get('wing_first')); inn = c.mat(f['inner'], 2, f.get('inner_first'))
    if front or back:
        for sgn in (-1, 1): wing_poly(c, mem, bd, sgn, back)
    for sgn in (-1, 1):                                                   # two hind feet hooked under the body
        fx = cx + sgn * 1.4 + (0 if (front or back) else -0.6); c.thin_line([(fx, cy + r - 0.6), (fx + 0.4, cy + r + 1.6)], PAL.col(f['body'], 1))
    body = c.ellipse(cx, cy, r + 0.4, r); c.sphere(body, bd, cx - 1.5, cy - 2, r + 2, r + 2)
    ears = ((-1, 1) if (front or back) else (1,))
    for sgn in ears:                                                      # the ears: tall, pointed, a pink inside facing forward
        ex = cx + (sgn * 2.2 if (front or back) else 1.2)
        em = c.poly([(ex - 1.6, cy - r + 1.4), (ex + sgn * 0.4 - (0.6 if not (front or back) else 0), cy - r - 5.2), (ex + 1.6, cy - r + 1.0)])
        c.face(em, bd, (-0.4, -0.5, 0.75), amb=0.38)
        if not back: c.fill(c.poly([(ex - 0.6, cy - r + 0.8), (ex + sgn * 0.3 - (0.5 if not (front or back) else 0), cy - r - 3.2), (ex + 0.8, cy - r + 0.6)]) & em, inn, 0.6)
    if not back:
        sx = cx + (0.0 if front else 3.0); sy = cy + 0.4                  # the snout and its nose leaf
        c.sphere(c.ellipse(sx + (0 if front else 0.8), sy + 0.4, 1.8, 1.4), bd, sx, sy, 2, 2, amb=0.45)
        c.face(c.poly([(sx + (0 if front else 1.0) - 0.8, sy - 0.4), (sx + (0 if front else 1.2), sy - 2.4), (sx + (0 if front else 1.0) + 0.8, sy - 0.4)]), inn, (0, -0.4, 0.9), amb=0.5)
        eyc = PAL.col(*f['eye'])
        exs = (cx - 1.8, cx + 1.8) if front else (cx + 1.4,)
        for ex in exs:
            if squint: c.put(ex - 0.5, cy - 1.4, PAL.col('ink', 1)); c.put(ex + 0.5, cy - 1.4, PAL.col('ink', 1))
            else: c.put(ex, cy - 1.6, eyc)
        if scream:                                                        # the mouth wide, two white fangs
            mx = sx + (0 if front else 1.0)
            c.fill(c.ellipse(mx, sy + 2.0, 1.6, 1.2), c.mat('ink', 2, 0), 0.3)
            for t_ in (-0.8, 0.8): c.put(mx + t_, sy + 1.4, PAL.col('salt', 4))
    layers.append(flat(c))
    if not front and not back:
        c2 = SC(S, k, 4); mem2 = c2.mat(f['wing'], 2, f.get('wing_first')); arm2 = c2.mat(f['body'], 3, f.get('first'))
        wing_poly(c2, mem2, arm2, -1, False); layers.append(flat(c2))
        return compose(layers)
    return compose(layers) if len(layers) > 1 else finish(c)


def cave_bat_frames(f, k=1.0):
    b = lambda **kw: cave_bat(f, k, **kw)
    return [b(wing=0), b(dy=1, wing=1), b(wing=0), b(dy=1, wing=1), b(dy=2, wing=2), b(dy=1, wing=1),
            b(dy=-1, wing=0, lean=-0.6), b(dy=1, wing=2, scream=True, lean=0.8), b(dy=1, wing=1, squint=True, lean=-0.8), b(dy=-2, wing=0, scream=True, lean=-0.8), b(wing=1, lean=0.4),
            b(front=True, wing=0), b(front=True, dy=1, wing=2), b(back=True, wing=0), b(back=True, dy=1, wing=2)]


# ================================================================== GLOOM SLIME
def gloom(f, k=1.0, sq=0.0, dy=0, squint=False, flare=False, view='side'):
    """A dome of dark jelly with a cut gem floating inside it (seen through the jelly, so drawn in the jelly's light tones plus its own
    glint), a wet highlight on the crown, a little crystal grown out of the top. sq: squash (+) or stretch (-). flare: the gem blazes."""
    S = 32; G = 29; c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); gm = c.mat(f['gem'], 3, f.get('gem_first'))
    rx = 7.2 + sq * 2.0; ry = 6.4 - sq * 1.8; cx, cy = 16.0, G - ry + 1.0 + dy
    dome = c.ellipse(cx, cy, rx, ry) & c.rect(0, 0, S, G + 1)
    c.sphere(dome, bd, cx - 2.5, cy - 2.5, rx + 2, ry + 2)
    if f.get('spots'):
        for (dx_, dy_) in ((-4.0, -1.0), (3.6, -2.6), (-1.0, 2.6)): c.fill(c.ellipse(cx + dx_, cy + dy_, 1.2, 1.0) & dome, bd, 0.2)
    gx, gy = cx + {'side': -0.6, 'front': 0.0, 'back': 1.4}[view], cy + 1.2 - sq * 0.4 - (1.0 if view == 'back' else 0)      # the gem: a cut stone, its table lit, its pavilion dark
    gw, gh = 2.8, 3.4
    top = c.poly([(gx - gw, gy), (gx - gw * 0.5, gy - gh * 0.45), (gx + gw * 0.5, gy - gh * 0.45), (gx + gw, gy)])
    bot = c.poly([(gx - gw, gy), (gx + gw, gy), (gx, gy + gh * 0.75)])
    c.face(top & dome, gm, (-0.4, -0.8, 0.5), amb=0.55 + (0.3 if flare else 0))
    c.face(bot & dome, gm, (0.5, 0.3, 0.8), amb=0.3 + (0.3 if flare else 0))
    c.face(c.poly([(gx - gw * 0.5, gy - gh * 0.45), (gx, gy), (gx - gw, gy)]) & dome, gm, (-0.8, -0.4, 0.4), amb=0.7 + (0.2 if flare else 0))
    if flare: c.put(gx - 1.0, gy - 1.0, PAL.col(f['gem'], len(PAL.ramp(f['gem'])) - 1))
    lean_ = -1.0 if view == 'back' else 1.0                                              # the crystal on its crown (from behind, leaning the other way, a second one)
    tip = (cx + lean_ * (1.0 + sq), cy - ry - 1.8 + sq * 1.2)
    shard(c, c.mat(f['gem'], 3, f.get('gem_first')), (cx + 0.4 * lean_, cy - ry + 1.2), tip, 2.0)
    if view == 'back': shard(c, c.mat(f['gem'], 3, f.get('gem_first')), (cx + 3.0, cy - ry + 2.4), (cx + 4.6, cy - ry), 1.6)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        for sgn in (-1, 1): c.face(c.poly([(cx + sgn * 3.6 - 0.8, cy - ry + 2.2), (cx + sgn * 4.8, cy - ry - 0.6), (cx + sgn * 3.6 + 0.9, cy - ry + 2.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    c.thin_line([(cx - rx * 0.62, cy - ry * 0.25), (cx - rx * 0.45, cy - ry * 0.62)], PAL.col(f['shine'], f.get('shine_s', 3)))     # the wet highlight
    if view != 'back':
        ey = cy - 2.0 - sq * 0.4; ex = (cx + 1.8, cx + 4.6) if view == 'side' else (cx - 1.6, cx + 1.8)
        for e in ex:
            if squint: c.put(e - 0.5, ey, PAL.col(*f['eye'])); c.put(e + 0.5, ey, PAL.col(*f['eye']))
            else: c.put(e, ey - 0.5, PAL.col(*f['eye'])); c.put(e, ey + 0.5, PAL.col(*f['eye']))
    return finish(c)


def gloom_frames(f, k=1.0):
    g = lambda **kw: gloom(f, k, **kw)
    return [g(), g(sq=0.25), g(sq=0.5), g(sq=-0.3, dy=-1), g(sq=-0.15, dy=-1), g(sq=0.35),      # a low hop: 19 px tall, 3x on the card field
            g(sq=0.7, flare=True), g(sq=-0.55, dy=-3, flare=True), g(sq=0.3, squint=True), g(sq=0.9, flare=True), g(sq=0.2),
            g(view='front'), g(view='front', sq=0.3), g(view='back'), g(view='back', sq=0.3)]


# ================================================================== CANDLE WISP
def candle(f, k=1.0, dy=0, sway=0.0, flame=1.0, squint=False, view='side', lean=0.0):
    """A stub of a candle that floats on its little brass dish: drips of wax down its sides, a face in the wax, a wick and the flame
    (flame: its size, 1 at rest, bigger to wind up, a flare to strike; sway: its tip bent by the air)."""
    S = 32; layers = []; cx = 16.0 + lean; base = 25.0 + dy
    c = SC(S, k, 3); wx = c.mat(f['wax'], 3, f.get('wax_first')); dm = c.mat(f['dish'], 3, f.get('dish_first')); fl = c.mat(f['flame'], 4, f.get('flame_first'))
    # the dish: a shallow tray with a ring handle at the back
    if view != 'front':
        hx = cx - (4.6 if view == 'side' else 0.0)
        ring = c.ellipse(hx, base - 0.4, 1.8, 1.6) & ~c.ellipse(hx, base - 0.4, 0.9, 0.7)
        c.fill(ring, dm, 0.4)
    c.sphere(c.ellipse(cx, base + 0.6, 6.0, 1.6), dm, cx - 2, base, 6, 2, amb=0.35)
    # the wax: a short column, its top uneven where it has burned down, drips down the front
    w = 3.2; top = base - 9.0
    col = c.rrect(cx - w, top, cx + w, base + 0.4, 1) | c.ellipse(cx - 1.0, top + 0.2, 2.2, 1.0)
    c.cylinder(col, wx, cx - w, cx + w, amb=0.4)
    drips = ((-2.2, 3.4), (0.6, 5.2), (2.4, 2.4)) if view != 'back' else ((-1.4, 4.2), (1.8, 3.0))
    for (dx_, ln) in drips:
        c.fill(c.rrect(cx + dx_ - 0.6, top + 0.4, cx + dx_ + 0.6, top + ln, 1) | c.ellipse(cx + dx_, top + ln, 0.9, 0.9), wx, 0.85)
    c.fill(c.ellipse(cx, top + 0.4, w - 0.4, 0.9), wx, 0.95)                          # the pool of melted wax on top
    # the wick and the flame
    c.thin_line([(cx, top + 0.2), (cx + 0.3, top - 1.4)], PAL.col('ink', 1))
    h = 6.5 * flame; fw = 3.4 * (0.8 + 0.2 * flame)
    fm = flame_mask(c, (cx + 0.3, top - 1.0), h, fw, sway)
    c.sphere(fm, fl, cx - 0.4, top - h * 0.45, fw * 0.6, h * 0.5, amb=0.45)
    c.fill(flame_mask(c, (cx + 0.3, top - 1.0), h * 0.55, fw * 0.45, sway * 0.6), fl, 1.0)
    # the face in the wax
    if view != 'back':
        ex = (cx + 0.6, cx + 2.6) if view == 'side' else (cx - 1.4, cx + 1.4); ey = top + 4.4
        for e in ex:
            if squint: c.put(e - 0.5, ey, PAL.col('ink', 1)); c.put(e + 0.5, ey, PAL.col('ink', 1))
            else: c.put(e, ey, PAL.col(*f['eye'])); c.put(e, ey + 1, PAL.col(*f['eye']))
        mx = (ex[0] + ex[-1]) / 2.0 + (0.4 if view == 'side' else 0)
        c.put(mx, ey + 2.6, PAL.col(f['wax'], max(0, (f.get('wax_first') or 1) - 1)))
    return finish(c)


def candle_frames(f, k=1.0):
    q = lambda **kw: candle(f, k, **kw)
    return [q(), q(dy=1, sway=0.6), q(sway=-1.0), q(dy=-1, sway=-0.4), q(sway=1.0), q(dy=-1, sway=0.4),
            q(flame=1.45, sway=-0.8, lean=-0.6), q(flame=1.25, sway=3.0, lean=0.8), q(dy=1, flame=0.6, squint=True, lean=-0.8), q(flame=1.7, sway=-1.2, dy=-1, lean=-0.8), q(flame=1.1, sway=1.6, lean=0.4),
            q(view='front'), q(view='front', dy=-1, sway=0.6), q(view='back'), q(view='back', dy=-1, sway=-0.6)]


# ================================================================== ORE CRAWLER
def crawler(f, k=1.0, dy=0, step=0, rear=0.0, lunge=0.0, jaws=0.0, squint=False, tuck=False, view='side'):
    """A pill bug of stone plates: seven plates in an arched row from the tail (two short forked spikes) to the head (two long feelers,
    two mandibles that open, jaws), short legs under every plate (step lifts every other one), nuggets of ore grown into its back.
    rear: the front plates lifted; lunge: thrown forward."""
    S = 48; G = 45; layers = []; cx = 22.0 + lunge * 2.0; base = G - 6.6 + dy
    bd_n = f['body']; first = f.get('first')
    if view == 'side':
        xs = [cx - 10.5 + i * 3.4 for i in range(7)]
        lift = [rear * max(0.0, i - 3) * 1.3 for i in range(7)]
        ys = [base - lift[i] for i in range(7)]
        c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); lg = c.mat(f['leg'], 2, f.get('leg_first')); orem = c.mat(f['ore'], 3, f.get('ore_first'))
        hd = c.mat(f.get('head', bd_n), 3, f.get('head_first', first))
        # the tail spikes
        for t_ in (-0.6, 0.8): c.thin_line([(xs[0] - 1.0, ys[0] + 3.0 + t_), (xs[0] - 4.4, ys[0] + 3.6 + t_ * 1.6)], PAL.col(bd_n, max(0, (first or 1) - 1)))
        body = c.blank()
        for i in range(7):
            ry = 6.4 - abs(i - 3.2) * 0.55; body |= c.ellipse(xs[i], ys[i] + (6.4 - ry) * 0.5, 2.6 if i in (0, 6) else 2.4, ry)
        body &= c.rect(0, 0, S, G - 1.0 - (0 if not tuck else 0))
        c.sphere(body, bd, cx - 4, base - 5 - rear * 2, 13, 8, amb=0.26)
        for i in (2, 3, 4, 5):                                            # the seams between the plates (the far legs are hidden under the plates)
            x = xs[i] - 1.6; c.thin_line([(x + 0.4, ys[i] - 5.2 + abs(i - 3.2) * 0.5), (x - 0.2, ys[i] + 2.6)], PAL.col(bd_n, max(0, (first or 1) - 1)))
        for (i, h_, ang) in f.get('ore_at', ((2, 3.4, 100), (3, 4.2, 80), (5, 3.0, 65))):
            a_ = math.radians(ang); b_ = (xs[i], ys[i] - 5.0 + abs(i - 3.2) * 0.55)
            shard(c, orem, b_, (b_[0] + math.cos(a_) * h_, b_[1] - math.sin(a_) * h_), 3.2)
        # the head, the feelers, the mandibles
        hx, hy = xs[6] + 3.0, ys[6] + 2.0 - rear * 0.8
        c.sphere(c.ellipse(hx, hy, 2.6, 2.6), hd, hx - 1, hy - 1, 3, 3, amb=0.35)
        for (dx_, sw) in ((0.0, 0.0), (-1.2, -1.0)):
            ant = bez((hx + 1.0 + dx_, hy - 1.8), (hx + 5.0 + dx_, hy - 6.0 - rear * 2.0), (hx + 9.0 + dx_ + sw, hy - 3.0 - rear * 3.0 + (1.0 if tuck else 0)), 8)
            c.thin_line(ant, PAL.col(f['leg'], (f.get('leg_first') or 0) + (1 if dx_ == 0 else 0)))
        jo = 1.0 + jaws * 1.6
        for sgn in (-1, 1):
            c.thin_line([(hx + 1.8, hy + 0.6 + sgn * 0.6), (hx + 3.2, hy + 0.6 + sgn * jo), (hx + 4.0, hy + 0.6 + sgn * (jo - 0.8))], PAL.col(f['jaw'], f.get('jaw_s', 2)))
        if squint: c.put(hx + 0.6, hy - 1.0, PAL.col('ink', 1)); c.put(hx + 1.4, hy - 1.0, PAL.col('ink', 1))
        else: c.put(hx + 1.0, hy - 1.0, PAL.col(*f['eye']))
        for i in range(7):                                                # the near legs
            up = 1 if (step and (i + step + 1) % 2 == 0) else 0
            x = xs[i] + 0.4; y0 = ys[i] + 4.2
            if tuck: c.thin_line([(x, y0), (x + 0.6, y0 + 1.4)], PAL.col(f['leg'], (f.get('leg_first') or 0)))
            else: limb(c, [(x, y0), (x + 0.6, G - up)], [1.2, 1.1], lg, shade='flat', lit=0.5)
        return finish(c)
    # toward you and away: a dome of plates, the head low in front (or the tail spikes behind)
    c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); lg = c.mat(f['leg'], 2, f.get('leg_first')); orem = c.mat(f['ore'], 3, f.get('ore_first'))
    hd = c.mat(f.get('head', bd_n), 3, f.get('head_first', first)); mid = 24.0
    for sgn in (-1, 1):
        for j in range(3):
            up = 1 if (step and (j + (1 if sgn > 0 else 0) + step) % 2 == 0) else 0
            limb(c, [(mid + sgn * (6.0 + j * 1.2), base + 3.0 + j * 0.4), (mid + sgn * (8.4 + j * 1.4), G - up)], [1.2, 1.1], lg, far=(view == 'back'), shade='flat', lit=0.5)
    dome = c.ellipse(mid, base + 0.4, 9.6, 6.4) & c.rect(0, 0, S, G - 1.0)
    c.sphere(dome, bd, mid - 3, base - 4, 11, 8, amb=0.26)
    for t_ in (-0.55, 0.0, 0.55):                                         # the plates' seams as arcs over the dome
        x = mid + t_ * 9.6
        c.thin_line(bez((x, base - 5.6 + abs(t_) * 2.0), (x + t_ * 1.6, base), (x + t_ * 0.8, base + 5.0)), PAL.col(bd_n, max(0, (first or 1) - 1)))
    for (dx_, h_, ang) in ((-4.0, 3.2, 115), (0.5, 4.2, 90), (4.4, 3.0, 65)):
        a_ = math.radians(ang); b_ = (mid + dx_, base - 5.0 + abs(dx_) * 0.25)
        shard(c, orem, b_, (b_[0] + math.cos(a_) * h_, b_[1] - math.sin(a_) * h_), 3.2)
    if view == 'front':
        hy = base + 3.4 - rear * 1.0
        c.sphere(c.ellipse(mid, hy, 3.4, 2.4), hd, mid - 1, hy - 1, 3.6, 2.6, amb=0.35)
        for sgn in (-1, 1):
            c.thin_line(bez((mid + sgn * 1.6, hy - 1.6), (mid + sgn * 5.0, hy - 6.0), (mid + sgn * 8.6, hy - 5.0), 8), PAL.col(f['leg'], (f.get('leg_first') or 0) + 1))
            c.thin_line([(mid + sgn * 1.0, hy + 1.8), (mid + sgn * 1.8, hy + 3.0), (mid + sgn * 0.8, hy + 3.6)], PAL.col(f['jaw'], f.get('jaw_s', 2)))
            c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.6, PAL.col(*f['eye']))
    else:
        for sgn in (-1, 1): c.thin_line([(mid + sgn * 1.2, base + 5.0), (mid + sgn * 2.6, G - 0.6)], PAL.col(bd_n, max(0, (first or 1) - 1)))
    return finish(c)


def crawler_frames(f, k=1.0):
    q = lambda **kw: crawler(f, k, **kw)
    return [q(), q(dy=1), q(step=1), q(step=0, dy=-1), q(step=2), q(step=0, dy=-1),
            q(rear=1.0, jaws=1.0), q(lunge=1.0, rear=0.2, jaws=0.2), q(dy=1, squint=True, tuck=True), q(rear=1.6, jaws=1.4), q(lunge=0.5),
            q(view='front'), q(view='front', step=1, dy=-1), q(view='back'), q(view='back', step=1, dy=-1)]


# ================================================================== BLIND NEWT
def newt(f, k=1.0, step=0, raise_=0.0, lunge=0.0, mouth=0.0, squint=False, wag=0.0, view='side'):
    """A pale, soft newt that has lived in the dark so long its eyes are only two dots under the skin: a wide flat head, three feathery
    gills a side, four short splayed legs, a long flat tail with a fin along it. raise_: the head and chest lifted; mouth: how wide."""
    S = 32; G = 29; layers = []; cx = 16.5 + lunge * 1.6
    bd_n = f['body']; first = f.get('first')
    if view == 'side':
        hx, hy = cx + 7.2 + lunge * 0.8, G - 3.6 - raise_
        c0 = SC(S, k, 2); bd0 = c0.mat(bd_n, 3, first)
        for (x0, dx, front_) in ((cx + 3.4, 1.6, True), (cx - 4.0, -1.0, False)):        # the far legs
            up = 1 if (step and (step + (1 if front_ else 0)) % 2 == 0) else 0
            limb(c0, [(x0 - 1.2, G - 3.0 - (raise_ * 0.6 if front_ else 0)), (x0 - 1.2 + dx * 0.6, G - 1.6 - up), (x0 - 1.2 + dx, G - up)], [1.6, 1.3, 1.2], bd0, far=True, shade='flat', lit=0.45)
        gl0 = c0.mat(f['gill'], 2, f.get('gill_first'))
        for ang in (115, 150):                                                         # the far gills peeking over the head
            a_ = math.radians(ang); b_ = (hx - 2.0, hy - 1.6); t_ = (b_[0] + math.cos(a_) * 3.2, b_[1] - math.sin(a_) * 3.2)
            limb(c0, [b_, t_], [1.2, 1.0], gl0, far=True, shade='flat', lit=0.45)
        layers.append(flat(c0))
        c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first')); gl = c.mat(f['gill'], 2, f.get('gill_first'))
        fin = c.mat(f.get('fin', bd_n), 2, f.get('fin_first', first))
        tail = bez((cx - 4.6, G - 3.0), (cx - 9.0, G - 3.8 + wag * 0.6), (cx - 10.6, G - 4.6 + wag * 1.6), 10)
        fm = c.poly([(cx - 5.0, G - 5.4), (tail[5][0], tail[5][1] - 2.4), (tail[-1][0], tail[-1][1] - 0.6), (tail[-1][0] + 0.6, tail[-1][1] + 0.6), (tail[5][0], tail[5][1] + 1.8), (cx - 5.0, G - 1.4)])
        c.face(fm, fin, (-0.2, -0.6, 0.8), amb=0.5)                                    # the fin, a pale blade round the tail
        tube(c, tail, 2.0, 0.6, bd, amb=0.35)
        body = c.ellipse(cx, G - 3.0 - raise_ * 0.3, 6.2, 2.6) | c.ellipse(cx + 4.4, G - 3.2 - raise_ * 0.6, 3.0, 2.4)
        c.sphere(body, bd, cx - 2, G - 5, 7, 3.5)
        c.fill(c.ellipse(cx + 1.0, G - 1.6 - raise_ * 0.3, 5.0, 1.0) & body, bl, 0.55)
        if f.get('fins'):
            for i in range(4): c.face(c.poly([(cx - 4.0 + i * 2.4, G - 5.0), (cx - 3.2 + i * 2.4, G - 7.4), (cx - 2.2 + i * 2.4, G - 5.2)]), c.mat(f['fins'], 2, f.get('fins_first')), (-0.4, -0.6, 0.6), amb=0.5)
        if f.get('saddle'):
            for (dx_, w_) in ((-3.0, 1.4), (1.0, 1.2)): c.fill(c.ellipse(cx + dx_, G - 4.6 - raise_ * 0.3, w_, 0.8) & body, c.mat(f['saddle'], 2, f.get('saddle_first')), 0.5)
        head = c.ellipse(hx, hy, 3.6, 2.4) | c.ellipse(hx + 1.6, hy + 0.4, 2.4, 1.8)
        c.sphere(head, bd, hx - 1, hy - 1.5, 4, 3)
        if f.get('horns'):
            c.face(c.poly([(hx - 0.6, hy - 2.0), (hx - 1.6, hy - 4.6), (hx + 0.6, hy - 2.2)]), c.mat(f['horns'], 2, f.get('horns_first')), (-0.5, -0.5, 0.7), amb=0.5)
        for ang in (100, 135, 170):                                                    # the near gills: three feathery fronds
            a_ = math.radians(ang); b_ = (hx - 2.4, hy - 0.6 + (ang - 135) / 40.0); t_ = (b_[0] + math.cos(a_) * 3.6, b_[1] - math.sin(a_) * 3.6)
            limb(c, [b_, t_], [1.4, 1.2], gl, shade='flat', lit=0.6)
            c.put(t_[0] + 0.6 * math.cos(a_ - 1.2), t_[1] - 0.6 * math.sin(a_ - 1.2), PAL.col(f['gill'], (f.get('gill_first') or 0) + 1))
        mo = mouth * 1.6
        if mouth > 0.2:
            c.fill(c.poly([(hx + 0.8, hy + 0.6), (hx + 4.2, hy + 0.2 - mo * 0.4), (hx + 4.2, hy + 0.8 + mo)]), c.mat('berry', 2, 0), 0.4)
        else: c.thin_line([(hx + 1.0, hy + 0.9), (hx + 3.6, hy + 0.5)], PAL.col(bd_n, max(0, (first or 1) - 1)))
        if squint: c.thin_line([(hx + 0.4, hy - 0.9), (hx + 1.6, hy - 0.9)], PAL.col('ink', 1))
        else: c.put(hx + 1.0, hy - 1.0, PAL.col(*f['eye']))
        for (x0, dx, front_) in ((cx + 3.4, 1.8, True), (cx - 4.0, -1.2, False)):      # the near legs, splayed, a toe or two
            up = 1 if (step and (step + (0 if front_ else 1)) % 2 == 0) else 0
            limb(c, [(x0, G - 2.6 - (raise_ * 0.6 if front_ else 0)), (x0 + dx * 0.6, G - 1.4 - up), (x0 + dx, G - up)], [1.8, 1.4, 1.3], bd, shade='flat', lit=0.55)
            c.put(x0 + dx + (1 if dx > 0 else -1), G - up, PAL.col(bd_n, (first or 0) + 1))
        layers.append(flat(c))
        return compose(layers)
    c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); bl = c.mat(f['belly'], 2, f.get('belly_first')); gl = c.mat(f['gill'], 2, f.get('gill_first')); mid = 16.0
    fin = c.mat(f.get('fin', bd_n), 2, f.get('fin_first', first))
    hy = G - 5.0 - raise_
    if view == 'back':
        tail = bez((mid, G - 3.0), (mid + wag, G - 1.6), (mid + wag * 1.6, G - 0.6), 6)
    for sgn in (-1, 1):                                                                # the legs splayed out to the sides
        up = 1 if (step and (step + (1 if sgn > 0 else 0)) % 2 == 0) else 0
        limb(c, [(mid + sgn * 3.0, G - 3.0), (mid + sgn * 5.0, G - 1.6 - up), (mid + sgn * 5.8, G - up)], [1.8, 1.4, 1.3], bd, shade='flat', lit=0.55 if sgn < 0 else 0.42)
    body = c.ellipse(mid, G - 3.2, 4.0, 2.8); c.sphere(body, bd, mid - 1.5, G - 5, 4.5, 3.5)
    for sgn in (-1, 1):
        for ang in (35, 70, 105):
            a_ = math.radians(ang if sgn > 0 else 180 - ang); b_ = (mid + sgn * 3.0, hy - 0.4); t_ = (b_[0] + math.cos(a_) * 3.6, b_[1] - math.sin(a_) * 3.2)
            limb(c, [b_, t_], [1.4, 1.2], gl, far=(view == 'back'), shade='flat', lit=0.6)
    head = c.ellipse(mid, hy, 4.4, 2.6); c.sphere(head, bd, mid - 1.5, hy - 1.5, 5, 3)
    if f.get('horns'):
        for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 1.6 - 0.6, hy - 2.0), (mid + sgn * 2.2, hy - 4.4), (mid + sgn * 1.6 + 0.8, hy - 2.2)]), c.mat(f['horns'], 2, f.get('horns_first')), (-0.5, -0.5, 0.7), amb=0.5)
    if view == 'front':
        c.fill(c.ellipse(mid, hy + 1.4, 3.0, 0.8) & head, bl, 0.6)
        c.thin_line([(mid - 2.0, hy + 1.0), (mid, hy + 1.6), (mid + 2.0, hy + 1.0)], PAL.col(bd_n, max(0, (first or 1) - 1)))
        for sgn in (-1, 1): c.put(mid + sgn * 2.0 - (1 if sgn < 0 else 0), hy - 0.8, PAL.col(*f['eye']))
    else:
        tm = tube(c, tail, 1.6, 0.6, bd, amb=0.35)
        c.fill(c.poly([(mid - 0.6, G - 4.6), (mid + 0.6, G - 4.6), (mid + wag * 1.6 + 0.4, G - 0.6), (mid + wag * 1.6 - 0.4, G - 0.6)]) & ~tm, fin, 0.6)
    return finish(c)


def newt_frames(f, k=1.0):
    q = lambda **kw: newt(f, k, **kw)
    return [q(), q(wag=0.6), q(step=1, wag=-0.8), q(step=0, wag=0.0), q(step=2, wag=0.8), q(step=0, wag=0.0),
            q(raise_=1.4, mouth=0.6, lunge=-0.4, wag=-0.6), q(lunge=0.7, mouth=1.0, raise_=0.4, wag=0.8), q(squint=True, lunge=-0.6, wag=1.0), q(raise_=2.2, mouth=1.0, lunge=-0.6, wag=-1.0), q(lunge=0.4, mouth=0.3),
            q(view='front'), q(view='front', step=1), q(view='back', wag=0.8), q(view='back', step=1, wag=-0.8)]


# ================================================================== TOMB SCARAB
def scarab(f, k=1.0, dy=0, step=0, rear=0.0, lunge=0.0, open_=0.0, squint=False, view='side'):
    """A scarab of the tombs: a high domed back of wing cases with a gold rim and gold marks, a shield behind the head, a head with a
    toothed rake of a face and a short horn, three legs a side (the front pair broad, for digging). open_: the wing cases lifted and the
    pale wings out (its warning before it charges)."""
    S = 32; G = 29; layers = []; cx = 13.5 + lunge * 2.0; cy = G - 5.4 + dy
    bd_n = f['body']; first = f.get('first')
    trim = PAL.col(f['trim'], f.get('trim_s', 3))
    if view == 'side':
        px, py = cx + 7.0, cy - 0.4 - rear * 1.2; hx, hy = px + 3.4, py + 1.4 - rear * 1.0
        c0 = SC(S, k, 2); lg0 = c0.mat(f['leg'], 2, f.get('leg_first'))
        sw = (1.2 if step % 2 else -1.2) if step else 0.0
        for i, (rx_, fx) in enumerate(((-3.6, -6.2), (1.4, 3.0), (6.0, 9.0))):         # the far legs
            s_ = sw if i % 2 == 0 else -sw
            _insect_leg(c0, lg0, (cx + rx_ - 1.0, cy + 3.0), (cx + rx_ - 1.0 + (fx - rx_) * 0.5 + s_ * 0.5, cy + 1.4), (cx + fx - 1.0 + s_, G - (1 if s_ > 0.5 else 0)), 1.1, True)
        if open_ > 0:                                                                 # the far wing case up, the wings out behind
            wg0 = c0.mat(f['wing'], 2, f.get('wing_first'))
            c0.face(c0.poly([(cx + 3.0, cy - 3.6), (cx - 9.0, cy - 7.0 - open_ * 3.0), (cx - 11.0, cy - 2.0 - open_ * 2.0), (cx - 2.0, cy - 0.6)]), wg0, (-0.2, -0.6, 0.8), amb=0.4)
        layers.append(flat(c0))
        c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); lg = c.mat(f['leg'], 2, f.get('leg_first')); hn = c.mat(f['horn'], 2, f.get('horn_first'))
        if open_ > 0:                                                                 # the wing cases lifted from the shield like a lid
            lid = c.poly([(cx + 4.6, cy - 4.0), (cx - 1.0, cy - 7.6 - open_ * 2.4), (cx - 7.0, cy - 6.4 - open_ * 2.8), (cx - 7.6, cy - 3.4 - open_ * 1.6), (cx + 4.0, cy - 1.2)])
            c.sphere(lid, bd, cx - 2, cy - 7 - open_ * 2, 7, 4)
            c.thin_line([(cx - 7.4, cy - 3.6 - open_ * 1.6), (cx + 4.0, cy - 1.4)], trim)
            body = c.ellipse(cx - 0.6, cy + 0.6, 6.4, 3.0) & c.rect(0, 0, S, G - 1.6)
            c.sphere(body, bd, cx - 3, cy - 1, 7, 4, amb=0.2)
        else:
            shell = c.ellipse(cx, cy, 7.2, 4.8) & c.rect(0, 0, S, G - 1.6)
            c.sphere(shell, bd, cx - 3, cy - 4, 8, 5.5)
            c.thin_line([(cx - 6.8, G - 2.4 + dy), (cx - 2.0, G - 2.0 + dy), (cx + 5.6, G - 2.4 + dy)], trim)          # the gold rim
            pm = c.mat(f['pat'], 2, f.get('pat_first'))
            c.fill(c.ellipse(cx - 1.0, cy - 2.0, 2.2, 1.0) & shell, pm, 0.6); c.fill(c.ellipse(cx + 3.4, cy - 2.6, 1.2, 0.8) & shell, pm, 0.6)
        shield = c.ellipse(px, py, 3.2, 3.4) & c.rect(0, 0, S, G - 1.6); c.sphere(shield, bd, px - 1, py - 2, 3.6, 3.6, amb=0.3)
        c.thin_line([(px - 2.6, py - 1.6), (px + 1.0, py - 3.2)], trim)
        c.sphere(c.ellipse(hx, hy, 2.2, 1.9), bd, hx - 1, hy - 1, 2.4, 2.2, amb=0.3)
        for t_ in (-0.8, 0.6): c.put(hx + 2.2, hy + t_, PAL.col(f['trim'], 2))         # the rake of its face
        b_ = (hx + 0.4, hy - 1.6); c.face(c.poly([(b_[0] - 0.8, b_[1] + 0.4), (b_[0] + 0.6 + rear * 0.6, b_[1] - 2.6 - rear * 0.8), (b_[0] + 1.0, b_[1] + 0.2)]), hn, (-0.5, -0.5, 0.7), amb=0.55)
        if squint: c.put(hx + 0.6, hy - 0.4, PAL.col('ink', 1))
        else: c.put(hx + 0.8, hy - 0.4, PAL.col(*f['eye']))
        for i, (rx_, fx) in enumerate(((-3.6, -6.0), (1.4, 3.4), (6.4, 9.6))):        # the near legs; the front one broad and toothed
            s_ = -sw if i % 2 == 0 else sw
            knee = (cx + rx_ + (fx - rx_) * 0.5 + s_ * 0.5, cy + 2.2 - (rear * 1.0 if i == 2 else 0))
            _insect_leg(c, lg, (cx + rx_, cy + 3.4 - (rear * 1.0 if i == 2 else 0)), knee, (cx + fx + s_, G - (1 if s_ > 0.5 else 0)), 1.5 if i == 2 else 1.2, False)
        layers.append(flat(c))
        return compose(layers)
    c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); lg = c.mat(f['leg'], 2, f.get('leg_first')); hn = c.mat(f['horn'], 2, f.get('horn_first')); mid = 16.0
    for sgn in (-1, 1):
        for j, dy_ in enumerate((-1.0, 1.0, 3.0)):
            up = 1 if (step and (j + (1 if sgn > 0 else 0) + step) % 2 == 0) else 0
            _insect_leg(c, lg, (mid + sgn * 4.0, cy + dy_), (mid + sgn * 7.6, cy + dy_ - 1.2), (mid + sgn * 8.8, G - up), 1.3 if j else 1.5, view == 'back')
    shell = c.ellipse(mid, cy - 0.4, 7.0, 5.0) & c.rect(0, 0, S, G - 1.6); c.sphere(shell, bd, mid - 3, cy - 4, 8, 6)
    c.thin_line([(mid - 6.4, G - 2.4 + dy), (mid, G - 1.8 + dy), (mid + 6.4, G - 2.4 + dy)], trim)
    if view == 'back':
        c.thin_line([(mid, cy - 5.0), (mid, G - 2.2 + dy)], trim)                       # the seam between the wing cases
        pm = c.mat(f['pat'], 2, f.get('pat_first'))
        for sgn in (-1, 1): c.fill(c.ellipse(mid + sgn * 3.2, cy - 1.0, 1.4, 1.0) & shell, pm, 0.6)
    else:
        c.sphere(c.ellipse(mid, cy + 1.6, 4.4, 2.8), bd, mid - 1, cy, 4.6, 3, amb=0.3)
        hy = cy + 3.4
        c.sphere(c.ellipse(mid, hy, 2.8, 1.8), bd, mid - 1, hy - 1, 3, 2, amb=0.3)
        for t_ in (-1.4, 0.0, 1.4): c.put(mid + t_ - (0.5 if t_ < 0 else 0), hy + 1.6, PAL.col(f['trim'], 2))
        c.face(c.poly([(mid - 0.9, hy - 1.4), (mid, hy - 4.2), (mid + 0.9, hy - 1.4)]), hn, (-0.4, -0.5, 0.8), amb=0.55)
        for sgn in (-1, 1): c.put(mid + sgn * 1.8 - (1 if sgn < 0 else 0), hy - 0.2, PAL.col(*f['eye']))
    return finish(c)


def scarab_frames(f, k=1.0):
    q = lambda **kw: scarab(f, k, **kw)
    return [q(), q(dy=1), q(step=1), q(step=0, dy=-1), q(step=2), q(step=0, dy=-1),
            q(rear=1.0), q(lunge=1.2), q(dy=1, squint=True), q(open_=1.0, rear=0.6), q(lunge=0.6),
            q(view='front'), q(view='front', step=1, dy=-1), q(view='back'), q(view='back', step=1, dy=-1)]


# ================================================================== STALAG CRAB
def stalag(f, k=1.0, dy=0, step=0, hide=False, claws=0.0, slam=False, squint=False, back=False, rise=0.0):
    """A crab under a boulder: a lumpy shell of rock planes with three stalagmites on it, two short eye stalks and two stubby claws from
    under its front edge, four legs a side. Drawn face on, as crabs walk. hide: legs drawn in and eyes low, so it is only a rock (its
    rest); rise: the shell lifted on straightened legs (its wind-up)."""
    S = 48; G = 45; cx = 24.0; cy = G - 9.0 + dy - rise * 2.0
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); lg = c.mat(f['leg'], 2, f.get('leg_first')); cw = c.mat(f['claw'], 3, f.get('claw_first'))
    sp = c.mat(f['spike'], 3, f.get('spike_first'))
    lg2 = c.mat(f['leg'], 2, (f.get('leg_first') or 0) + 1)              # 0.92.1: every other leg a step lighter, and the legs spread wider, so they read as legs (they ran together into one dark mass)
    for sgn in (-1, 1):                                                   # four legs a side from under the rock
        for j in range(4):
            lift = 1 if (step and (j + (1 if sgn > 0 else 0) + step) % 2 == 0) else 0
            root = (cx + sgn * (6.0 + j * 1.3), cy + 3.0 + j * 0.6)
            if hide: knee = (cx + sgn * (8.4 + j * 1.4), cy + 4.4 + j * 0.4); foot = (cx + sgn * (9.0 + j * 1.8), G)
            else: knee = (cx + sgn * (10.4 + j * 2.0), cy + 0.6 + j * 0.6 - lift - rise); foot = (cx + sgn * (11.4 + j * 2.4), G - lift)
            _insect_leg(c, lg2 if j % 2 == 0 else lg, root, knee, foot, 1.2, back)
    if back:
        for sgn in (-1, 1):                                               # from behind, the claws are only their tips past the rock
            c.sphere(c.ellipse(cx + sgn * 8.4, cy + 2.4 - claws * 4.0, 2.0, 2.2), cw, cx + sgn * 8, cy + 1 - claws * 4, 2.4, 2.4)
    rock = c.poly([(cx - 10.6, cy + 4.4), (cx - 11.4, cy + 0.4), (cx - 8.6, cy - 4.4), (cx - 3.6, cy - 6.6), (cx + 2.6, cy - 6.4), (cx + 8.4, cy - 4.0),
                   (cx + 11.2, cy - 0.2), (cx + 10.6, cy + 4.6), (cx + 4.0, cy + 5.8), (cx - 4.0, cy + 5.8)])
    c.face(rock, bd, (0.2, -0.3, 0.9), amb=0.42)                         # the rock's planes: its face, its lit top and left, its shaded right
    c.face(rock & c.poly([(cx - 11.4, cy + 0.4), (cx - 8.6, cy - 4.4), (cx - 3.6, cy - 6.6), (cx - 1.0, cy - 1.2), (cx - 6.0, cy + 1.2)]), bd, (-0.7, -0.6, 0.4), amb=0.5)
    c.face(rock & c.poly([(cx - 3.6, cy - 6.6), (cx + 2.6, cy - 6.4), (cx + 8.4, cy - 4.0), (cx + 3.0, cy - 1.6), (cx - 1.0, cy - 1.2)]), bd, (-0.2, -0.9, 0.4), amb=0.5)
    c.face(rock & c.poly([(cx + 8.4, cy - 4.0), (cx + 11.2, cy - 0.2), (cx + 10.6, cy + 4.6), (cx + 5.0, cy + 2.0), (cx + 3.0, cy - 1.6)]), bd, (0.8, 0.0, 0.5), amb=0.3)
    if f.get('moss'):
        mo = c.mat(f['moss'], 2, f.get('moss_first'))
        for (dx_, dy_, w_) in ((-6.0, -3.6, 2.6), (5.0, -3.8, 2.2)): c.fill(c.ellipse(cx + dx_, cy + dy_, w_, 1.2) & rock, mo, 0.6)
    for (dx_, dy_, h_, ang, w_) in ((-5.6, -3.8, 5.0, 100, 2.8), (0.4, -5.6, 8.4, 88, 3.4), (6.0, -3.6, 4.0, 76, 2.6)):      # the stalagmites
        a_ = math.radians(ang); b_ = (cx + dx_, cy + dy_); shard(c, sp, b_, (b_[0] + math.cos(a_) * h_, b_[1] - math.sin(a_) * h_), w_)
    if not back:
        ey = cy + 4.6 - (0 if hide else 1.8)                              # the eyes on their stalks, peeping from under the front edge
        for sgn in (-1, 1):
            ex = cx + sgn * 2.6
            if not hide: c.thin_line([(ex, cy + 5.6), (ex, ey + 1.0)], PAL.col(f['leg'], (f.get('leg_first') or 0) + 1))
            c.fill(c.ellipse(ex, ey, 1.1, 1.1), lg, 0.7)
            c.put(ex - (0.5 if sgn < 0 else 0.0), ey - 0.4, PAL.col(*f['eye']) if not squint else PAL.col('ink', 1))
        for sgn in (-1, 1):                                               # the claws: stubby, tucked under the rock at rest
            big = 1.0 if sgn > 0 else 0.85; R = 2.6 * big
            if hide: pc = (cx + sgn * 6.6, cy + 6.0)
            else:
                lift_ = claws * 6.0 - (2.0 if slam else 0)
                pc = (cx + sgn * (9.4 + claws * 1.0), cy + 4.0 - lift_ + (4.0 if slam else 0))
            limb(c, [(cx + sgn * 5.4, cy + 5.0), pc], [2.0, 1.8], cw, shade='flat', lit=0.55 if sgn < 0 else 0.45)
            c.sphere(c.ellipse(pc[0], pc[1], R * 0.9, R), cw, pc[0] - 1, pc[1] - 1, R + 1, R + 1)
            gap = 0.6 + claws * 1.0
            c.face(c.poly([(pc[0] - sgn * R * 0.2, pc[1] - R * 0.6), (pc[0] + sgn * (gap + 1.0), pc[1] - R - 1.8), (pc[0] + sgn * (gap + 2.0), pc[1] - R - 0.8), (pc[0] + sgn * R * 0.8, pc[1] - R * 0.2)]), cw, (0.3, -0.5, 0.8), amb=0.45)
    return finish(c)


def stalag_frames(f, k=1.0):
    q = lambda **kw: stalag(f, k, **kw)
    return [q(hide=True), q(hide=True, dy=1), q(step=1), q(step=0, dy=-1), q(step=2), q(step=0, dy=-1),
            q(claws=1.0, rise=0.6), q(slam=True, dy=1), q(hide=True, squint=True, dy=1), q(claws=1.4, rise=1.2), q(slam=True, claws=0.3),
            q(step=1, claws=0.3), q(step=2, dy=-1, claws=0.3), q(back=True, step=1), q(back=True, step=2, dy=-1)]


# ================================================================== TUNNEL WORM
def worm(f, k=1.0, phase=0.0, rear=0.0, lunge=0.0, mouth=0.0, squint=False, view='side', dy=0):
    """A great ringed worm: its back half along the ground in a low wave (phase moves the wave down its length as it crawls), the front
    half reared up in a curve to a blunt head that is all mouth: a round lip ringed with hooked teeth, shut to a pucker at rest, wide open
    to bite (mouth). rear: reared higher and pulled back; lunge: thrown forward. No eyes: it lives in the dark."""
    S = 64; G = 61; c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    ring = PAL.col(f['ring'], f.get('ring_s', 1)); lip = c.mat(f['lip'], 3, f.get('lip_first'))
    if view == 'side':
        hx = 44.0 + lunge * 7.0 - rear * 4.0; hy = G - 22.0 - rear * 6.0 + lunge * 5.0 + dy
        pts = []
        for i in range(9):                                               # the back half, from the tail tip to where it rises
            x = 6.0 + i * 3.4; w_ = math.sin(phase * math.pi * 2 + i * 0.9) * 1.2
            pts.append((x, G - 3.0 - max(0.0, w_)))
        rise = bez(pts[-1], (40.0 - rear * 2.0 + lunge * 2.0, G - 4.0), (hx - 2.0, hy + 3.0), 9)
        path = pts + rise[1:]
        n = len(path); rs = [1.6 + 3.0 * min(1.0, i / 8.0) + 0.6 * max(0.0, (i - 8) / (n - 8)) for i in range(n)]
        body = c.blank()
        for (x, y), r in zip(path, rs): body |= c.ellipse(x, y, r, r)
        body &= c.rect(0, 0, S, G + 1)
        c.sphere(body, bd, 26, G - 16, 24, 14, amb=0.3)
        under = c.blank()                                                # the pale underside along the bottom of the body
        for i in range(n - 1):                                            # 0.92.1: laid along the path in small steps, one smooth band (ellipses at each point left a beaded edge)
            for t_ in (0.0, 0.25, 0.5, 0.75):
                x = path[i][0] + (path[i + 1][0] - path[i][0]) * t_; y = path[i][1] + (path[i + 1][1] - path[i][1]) * t_; r = rs[i] + (rs[i + 1] - rs[i]) * t_
                under |= c.ellipse(x + 0.6, y + r * 0.55, r * 0.75, r * 0.4)
        c.fill(under & body, bl, 0.55)
        for i in range(2, n - 1, 2):                                      # the rings round it: 0.92.1, right across the body, so each reads as a ring and not a dot
            (x0, y0), (x1, y1) = path[i - 1], path[i + 1]; dx, dy_ = x1 - x0, y1 - y0; L = max(0.01, math.hypot(dx, dy_)); nx, ny = -dy_ / L, dx / L
            x, y = path[i]; r = rs[i] - 0.3
            if r < 2.0: continue
            c.thin_line([(x - nx * r, y - ny * r), (x + nx * r * 0.85, y + ny * r * 0.85)], ring)
        if f.get('marks'):
            mk = c.mat(f['marks'], 2, f.get('marks_first'))
            for i in range(3, n - 2, 3): x, y = path[i]; c.fill(c.poly([(x - 1.6, y - rs[i] + 1.0), (x, y - rs[i] - 0.2), (x + 1.6, y - rs[i] + 1.0), (x, y - rs[i] + 2.2)]) & body, mk, 0.5)
        hr = 5.6                                                          # the head: blunt, a little wider than the neck, the mouth at its end
        head = c.ellipse(hx, hy, hr, hr * 0.95); c.sphere(head, bd, hx - 2, hy - 2.5, hr + 1.5, hr + 1.5, amb=0.3)
        ang = math.atan2((hy - rise[-3][1]), (hx - rise[-3][0])); mx, my = hx + math.cos(ang) * hr * 0.55, hy + math.sin(ang) * hr * 0.55
        mr = 1.6 + mouth * 2.4
        lipm = c.ellipse(mx, my, mr * 0.7 + 1.0, mr + 1.0) & head
        c.sphere(lipm, lip, mx - 1, my - 1, mr + 1, mr + 1, amb=0.45)
        if mouth > 0.2:
            c.fill(c.ellipse(mx + 0.2, my, mr * 0.6, mr * 0.85), c.mat('ink', 2, 0), 0.3)
            for t_ in range(6):
                a_ = t_ * math.pi / 3 + 0.4; c.put(mx + 0.2 + math.cos(a_) * mr * 0.55, my + math.sin(a_) * mr * 0.8, PAL.col('salt', 4))
        else:
            c.thin_line([(mx - 0.6, my - 1.2), (mx + 0.6, my), (mx - 0.6, my + 1.2)], PAL.col(f['lip'], max(0, (f.get('lip_first') or 1) - 1)))
        if squint: c.thin_line([(hx - 2.0, hy - 3.0), (hx + 1.0, hy - 3.6)], PAL.col(f['ring'], max(0, f.get('ring_s', 1) - 1)))
        return finish(c)
    # toward you and away: the front half rears straight up out of its coil, the mouth (or the back of the head) toward us
    mid = 32.0; hy = G - 24.0 + dy
    coil = c.ellipse(mid, G - 3.6, 12.0, 3.8) | c.ellipse(mid - 2.0, G - 6.6, 8.6, 3.2)
    c.sphere(coil & c.rect(0, 0, S, G + 1), bd, mid - 4, G - 9, 13, 6, amb=0.3)
    c.thin_line([(mid - 10.0, G - 4.6), (mid - 3.0, G - 7.6), (mid + 6.0, G - 6.0)], ring)
    col_ = bez((mid + 2.0, G - 6.0), (mid - 1.6 + phase * 2.0, G - 14.0), (mid, hy + 4.0), 8)
    tm = tube(c, col_, 4.4, 4.8, bd, amb=0.3)
    for i in range(1, len(col_) - 1, 2): x, y = col_[i]; c.thin_line([(x - 4.0, y - 0.6), (x + 4.0, y + 0.4)], ring)
    head = c.ellipse(mid, hy, 5.8, 5.4); c.sphere(head, bd, mid - 2, hy - 2.5, 7, 7, amb=0.3)
    if view == 'front':
        mr = 2.4 + mouth * 1.6
        c.sphere(c.ellipse(mid, hy + 0.6, mr + 1.2, mr + 1.2), lip, mid - 1, hy - 0.4, mr + 1, mr + 1, amb=0.45)
        c.fill(c.ellipse(mid, hy + 0.6, mr * 0.7, mr * 0.7), c.mat('ink', 2, 0), 0.3)
        for t_ in range(8):
            a_ = t_ * math.pi / 4 + 0.2; c.put(mid + math.cos(a_) * mr * 0.75, hy + 0.6 + math.sin(a_) * mr * 0.75, PAL.col('salt', 4))
    else:
        c.thin_line([(mid - 4.6, hy + 1.6), (mid, hy + 2.6), (mid + 4.6, hy + 1.6)], ring)
    return finish(c)


def worm_frames(f, k=1.0):
    q = lambda **kw: worm(f, k, **kw)
    return [q(), q(phase=0.12, dy=1), q(phase=0.25), q(phase=0.5, dy=-1), q(phase=0.75), q(phase=1.0, dy=-1),
            q(rear=1.0, mouth=0.6), q(lunge=1.0, mouth=1.0), q(rear=0.4, squint=True, dy=1), q(rear=1.6, mouth=1.0), q(lunge=0.5, mouth=0.4),
            q(view='front'), q(view='front', phase=0.5, dy=-1), q(view='back'), q(view='back', phase=0.5, dy=-1)]


# ================================================================== MIMIC
def mimic(f, k=1.0, dy=0, gape=0.0, tongue=0.0, squint=False, view='side', lean=0.0):
    """A treasure chest that is a mouth: a box of planks with metal bands and corners, a domed lid that is its upper jaw, teeth along both
    edges, eyes in the dark between them, a long tongue. It hops to move (dy), and gapes to bite (gape: the lid thrown open about its back
    hinge). Seen three-quarter: the front with the lock toward where it faces, one end showing."""
    S = 48; G = 45; layers = []; cx = 23.0 + lean; bot = G + 1.0 + dy; top = bot - 10.0
    c = SC(S, k, 3); wd = c.mat(f['wood'], 3, f.get('wood_first')); mt = c.mat(f['metal'], 3, f.get('metal_first'))
    ins = c.mat('ink', 2, 0); tg = c.mat(f['tongue'], 3, f.get('tongue_first')); te = PAL.col('salt', 4)
    W = 9.0; D = 3.4 if view == 'side' else 0.0                          # half width of the front, depth of the end panel showing
    fx0, fx1 = cx - W + D, cx + W + D * 0.4                              # the front panel (shifted toward where it faces)
    ex0 = fx0 - D                                                        # the end panel to its left
    hinge = (ex0 + 0.4, top)
    # the inside of the mouth, behind the lid
    if gape > 0:
        c.fill(c.poly([(fx0, top), (fx1, top), (fx1 - 1.0, top - gape * 7.0), (fx0 + 0.6, top - gape * 6.0)]), ins, 0.25)
    # the box: the end panel (shaded) and the front (lit), planks, bands
    endp = c.poly([(ex0, top + 0.6), (fx0, top), (fx0, bot), (ex0, bot - 1.0)]) if D else c.blank()
    if D: c.face(endp, wd, (-0.9, -0.1, 0.4), amb=0.32)
    fr = c.rect(fx0, top, fx1, bot); c.face(fr, wd, (0.1, -0.2, 0.95), amb=0.5)
    for y_ in (top + 3.4, top + 6.8): c.thin_line([(fx0 + 0.4, y_), (fx1 - 0.6, y_)], PAL.col(f['wood'], max(0, (f.get('wood_first') or 1) - 1)))
    for x_ in ((fx0 + 0.6, fx1 - 1.4) if view != 'back' else (fx0 + 0.6, cx + D * 0.4 - 0.5, fx1 - 1.4)):
        c.fill(c.rect(x_, top, x_ + 1.4, bot), mt, 0.55)
    if D: c.fill(c.poly([(ex0, bot - 2.4), (fx0, bot - 1.4), (fx0, bot), (ex0, bot - 1.0)]), mt, 0.4)
    if view != 'back':
        lx = (fx0 + fx1) / 2.0                                           # the lock plate
        c.fill(c.rrect(lx - 1.6, top + 0.6, lx + 1.6, top + 4.4, 1), mt, 0.7); c.put(lx, top + 2.6, PAL.col('ink', 1))
    # the lid: a half barrel, opened about the hinge at its back
    a_ = gape * 0.9
    def rot(p):
        x, y = p[0] - hinge[0], p[1] - hinge[1]; ca, sa = math.cos(-a_), math.sin(-a_)
        return (hinge[0] + x * ca - y * sa, hinge[1] + x * sa + y * ca)
    lid_front = [rot(p) for p in [(fx0, top), (fx1, top), (fx1, top - 3.0), (fx1 - 1.6, top - 5.2), (fx0 + 1.6, top - 5.6), (fx0, top - 3.2)]]
    if D:
        lid_end = [rot(p) for p in [(ex0, top + 0.6), (fx0, top), (fx0, top - 3.2), (fx0 - 1.2, top - 5.2), (ex0 + 0.4, top - 3.4)]]
        c.face(c.poly(lid_end), wd, (-0.8, -0.5, 0.4), amb=0.34)
    lm = c.poly(lid_front); c.sphere(lm, wd, (fx0 + fx1) / 2.0 - 2, top - 6, W + 2, 5, amb=0.4)
    bands = [rot((fx0 + 1.3, top)), rot((fx0 + 1.3, top - 5.4))], [rot((fx1 - 0.8, top)), rot((fx1 - 0.8, top - 4.6))]
    for b_ in bands: limb(c, b_, [1.4, 1.4], mt, shade='flat', lit=0.6)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        for p_ in ((fx0 + 2.0, top - 5.4), (fx1 - 2.0, top - 5.0)):
            b0 = rot(p_); c.face(c.poly([(b0[0] - 0.9, b0[1] + 0.4), (b0[0] - 0.2, b0[1] - 2.6), (b0[0] + 0.9, b0[1] + 0.2)]), hn, (-0.4, -0.6, 0.7), amb=0.5)
    if f.get('frost'):
        fr_ = c.mat(f['frost'], 3, f.get('frost_first'))
        b0 = rot(((fx0 + fx1) / 2.0, top - 5.4)); shard(c, fr_, b0, (b0[0] + 0.6, b0[1] - 3.6), 2.2)
    # teeth along the box's edge and the lid's, the eyes between them, the tongue
    lid_edge = (rot((fx0, top)), rot((fx1, top)))
    nt = 5
    for i in range(nt):
        t_ = (i + 0.5) / nt; x = fx0 + 0.6 + t_ * (fx1 - fx0 - 1.2)
        c.fill(c.poly([(x - 0.9, top), (x + 0.9, top), (x, top - 1.6)]), c.mat('salt', 2, 3), 0.8)        # the lower teeth
        if gape > 0.05:
            ux = lid_edge[0][0] + t_ * (lid_edge[1][0] - lid_edge[0][0]); uy = lid_edge[0][1] + t_ * (lid_edge[1][1] - lid_edge[0][1])
            c.fill(c.poly([(ux - 0.9, uy), (ux + 0.9, uy), (ux, uy + 1.6)]), c.mat('salt', 2, 3), 0.8)
    if view != 'back' and gape > 0.05:
        ey = top - gape * 3.0
        for e in ((fx1 - 4.0, fx1 - 2.2) if view == 'side' else (cx - 2.2, cx + 2.2)):
            if squint: c.put(e, ey, PAL.col('ink', 1))
            else: c.put(e, ey, PAL.col(*f['eye']))
    if view != 'back' and (tongue > 0 or gape > 0.05):
        tx0 = (fx0 + fx1) / 2.0 + (1.0 if view == 'side' else 0)
        tp = bez((tx0, top - 0.4), (tx0 + 4.0 * tongue + (1.0 if view == 'side' else 0), top + 1.0), (tx0 + 7.0 * tongue + 1.0, top + 4.0 - tongue * 2.0), 7) if view == 'side' else bez((tx0, top - 0.4), (tx0 + 0.6, top + 2.0), (tx0 + 0.4, top + 4.0 + tongue * 2.0), 6)
        tube(c, tp, 1.4, 1.0, tg, amb=0.45)
    elif view != 'back':                                                  # shut: a sliver of tongue at the corner gives it away
        c.fill(c.ellipse(fx1 - 1.0, top + 0.8, 1.0, 0.8), tg, 0.6)
    return finish(c)


def mimic_frames(f, k=1.0):
    q = lambda **kw: mimic(f, k, **kw)
    return [q(), q(gape=0.08), q(dy=-1, gape=0.15), q(dy=-3, gape=0.25, tongue=0.3), q(dy=-1, gape=0.1), q(gape=0.05),
            q(gape=0.7, lean=-0.8), q(gape=0.35, tongue=1.0, lean=1.0), q(squint=True, gape=0.1, lean=-0.8), q(gape=1.0, lean=-1.0, dy=-1), q(gape=0.2, tongue=0.5, lean=0.4),
            q(view='front'), q(view='front', dy=-2, gape=0.2), q(view='back'), q(view='back', dy=-2)]


# ================================================================== GARGOYLE
def gargoyle(f, k=1.0, dy=0, step=0, wings=0.0, claw=0.0, lunge=0.0, squint=False, roar=False, view='side'):
    """A stone gargoyle: it squats on bent legs with clawed feet, hunched, two bat wings of stone folded high behind its shoulders (wings:
    spread), long horns swept back, pointed ears, a snouted face with fangs, glowing eyes, a long tail with a spade tip. claw: the near arm
    raised to rake (1) or flung forward (lunge)."""
    S = 48; G = 45; layers = []; cx = 22.0 + lunge * 2.0; hip_y = G - 7.0 + dy
    bd_n = f['body']; first = f.get('first')
    eyc = PAL.col(*f['eye'])
    if view == 'side':
        sh = (cx + 3.0 + lunge * 1.0, hip_y - 9.0)
        c0 = SC(S, k, 2); bd0 = c0.mat(bd_n, 3, first); wg0 = c0.mat(f['wing'], 3, f.get('wing_first'))
        tail = bez((cx - 3.0, hip_y + 1.0), (cx - 10.0, G - 1.0), (cx - 13.0, G - 6.0 - wings), 9)
        tube(c0, tail, 1.4, 0.7, bd0, amb=0.3)
        e = tail[-1]; c0.face(c0.poly([(e[0] - 1.6, e[1] + 0.6), (e[0] - 0.4, e[1] - 2.6), (e[0] + 1.4, e[1] + 0.4), (e[0] - 0.2, e[1] + 1.6)]), bd0, (-0.4, -0.6, 0.7), amb=0.4)
        def wing(c, wm, bdm, far):
            root = (sh[0] - 2.6 - (1.4 if far else 0), sh[1] + 0.6); up = wings
            L_ = lambda p0, p1: (root[0] + p0[0] + (p1[0] - p0[0]) * up, root[1] + p0[1] + (p1[1] - p0[1]) * up)
            # 0.92.1: folded, the wing is a bat's: the wrist a sharp point up and back past the shoulder, the fingers hanging down the back to a
            # tip by the hip, the membrane in scallops between them (folded over the head it read as a hood). Spread (wings 1) as before.
            wrist = L_((-3.4, -8.2), (-4.0, -9.0)); tip = L_((-6.6 - (1.0 if far else 0), 6.0), (-13.4 - (1.6 if far else 0), -8.4 + (1.0 if far else 0)))
            span = [tip, L_((-7.4, 2.6), (-13.4, -3.0)), L_((-5.8, 1.2), (-10.0, -1.0)), L_((-6.4, -2.0), (-6.4, 2.4)), L_((-4.0, -1.0), (-1.6, 3.6)), (root[0] - 1.6, root[1] + 3.6)]
            # (the tips no higher than the horns: the box stays 29 px tall, so the card field still draws it at 2x)
            m = c.poly([root, wrist] + span); c.face(m, wm, (-0.5, -0.4, 0.75) if not far else (0.4, 0.1, 0.8), amb=0.34 - (0.12 if far else 0))
            limb(c, [root, wrist], [2.2, 1.6], bdm, far=far, shade='flat', lit=0.5)
            limb(c, [wrist, tip], [1.4, 0.8], bdm, far=far, shade='flat', lit=0.5)
            for q_ in span[1:3]: c.thin_line([wrist, q_], PAL.col(bd_n, max(0, (first or 1) - (1 if not far else 0))))
        wing(c0, wg0, bd0, True)
        legs_dx = {0: (2.0, -1.0), 1: (3.4, -2.6), 2: (-0.6, 2.6)}[step]
        def leg(c, x, dx, far):
            m_ = c.mat(bd_n, 3, first)
            knee = (x + 3.4, hip_y + 2.6); hock = (x - 1.0 + dx * 0.5, G - 2.4); foot = (x + dx, G)
            limb(c, [(x, hip_y), knee, hock], [4.2, 3.0, 2.2], m_, far=far)
            limb(c, [hock, (foot[0] + 0.6, foot[1] - 0.6)], [2.0, 1.8], m_, far=far, shade='flat', lit=0.5)
            for t_ in (0.0, 1.6): c.thin_line([(foot[0] + 0.6 + t_, foot[1] - 1.0), (foot[0] + 2.0 + t_, foot[1])], PAL.col(f['claw'], f.get('claw_s', 3)))
        leg(c0, cx - 1.2, legs_dx[1], True)
        limb(c0, [(sh[0] - 1.0, sh[1] + 1.6), (sh[0] - 0.2, sh[1] + 5.4), (sh[0] + 2.0, sh[1] + 8.2)], [2.2, 1.8, 1.6], bd0, far=True)      # the far arm
        layers.append(flat(c0))
        c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); bl = c.mat(f['belly'], 3, f.get('belly_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
        wing(c, c.mat(f['wing'], 3, f.get('wing_first')), bd, False)            # the near wing, folded on the back behind the shoulders and head
        leg(c, cx + 0.6, legs_dx[0], False)
        torso = c.poly([(cx - 4.0, hip_y + 1.6), (cx - 4.6, hip_y - 3.0), (sh[0] - 3.4, sh[1] - 0.6), (sh[0] + 1.6, sh[1] - 1.4), (sh[0] + 3.6, sh[1] + 2.0), (cx + 4.4, hip_y - 2.0), (cx + 3.6, hip_y + 2.0)])
        c.sphere(torso, bd, cx - 2, sh[1] + 1, 7, 9)
        c.sphere(c.ellipse(cx + 2.4, hip_y - 4.0, 2.4, 4.0) & torso, bl, cx + 2, hip_y - 5, 3, 4, amb=0.45)
        for i in range(3): c.thin_line([(cx + 1.0, hip_y - 6.4 + i * 2.2), (cx + 3.4, hip_y - 6.0 + i * 2.2)], PAL.col(f['belly'], max(0, (f.get('belly_first') or 1) - 1)))
        hx, hy = sh[0] + 3.0 + lunge * 0.6, sh[1] - 3.0
        for (dx_, ln, far_) in ((-1.4, 5.0, True), (0.4, 5.6, False)):
            b_ = (hx + dx_, hy - 2.4); tube(c, bez(b_, (b_[0] - 2.0, b_[1] - ln * 0.7), (b_[0] - 5.0, b_[1] - ln * 0.6), 7), 1.2, 0.4, hn, amb=0.3 if far_ else 0.45)
        c.face(c.poly([(hx - 2.4, hy - 1.0), (hx - 5.4, hy - 2.6), (hx - 2.0, hy + 0.8)]), bd, (-0.3, -0.6, 0.7), amb=0.36)          # the ear
        head = c.ellipse(hx, hy, 3.8, 3.4) | c.poly([(hx + 1.0, hy - 1.8), (hx + 6.0, hy - 0.4), (hx + 5.8, hy + 2.0), (hx + 1.0, hy + 2.8)])
        c.sphere(head, bd, hx - 1, hy - 2, 4, 3.5)
        c.thin_line([(hx - 1.0, hy - 2.0), (hx + 2.6, hy - 1.4)], PAL.col(bd_n, max(0, (first or 1) - 1)))               # the heavy brow
        if squint: c.thin_line([(hx + 1.0, hy - 0.8), (hx + 2.4, hy - 0.8)], PAL.col('ink', 1))
        else: c.put(hx + 1.6, hy - 0.8, eyc); c.put(hx + 2.4, hy - 0.8, eyc)
        if roar:
            c.fill(c.poly([(hx + 2.0, hy + 1.0), (hx + 5.6, hy + 1.0), (hx + 5.0, hy + 3.6), (hx + 2.4, hy + 2.8)]), c.mat('ink', 2, 0), 0.3)
            c.put(hx + 4.6, hy + 1.4, PAL.col('salt', 4)); c.put(hx + 3.2, hy + 2.8, PAL.col('salt', 4))
        else: c.put(hx + 4.4, hy + 2.0, PAL.col('salt', 4))                        # a fang
        layers.append(flat(c))
        c2 = SC(S, k, 4); bd2 = c2.mat(bd_n, 3, first)
        if claw > 0: a_pts = [(sh[0] + 0.6, sh[1] + 1.6), (sh[0] - 1.0, sh[1] - 2.4), (sh[0] + 1.4, sh[1] - 6.0)]
        elif lunge > 0: a_pts = [(sh[0] + 0.6, sh[1] + 1.6), (sh[0] + 4.0, sh[1] + 2.4), (sh[0] + 8.0, sh[1] + 1.4)]
        else: a_pts = [(sh[0] + 0.6, sh[1] + 1.6), (sh[0] + 1.6, sh[1] + 5.6), (sh[0] + 3.4, sh[1] + 8.4)]
        limb(c2, a_pts, [2.6, 2.0, 1.8], bd2)
        e = a_pts[-1]
        for t_ in (-0.9, 0.0, 0.9): c2.thin_line([(e[0] + 0.6, e[1] + t_), (e[0] + 2.2, e[1] + t_ * 1.4 + (0.8 if claw <= 0 else -0.8))], PAL.col(f['claw'], f.get('claw_s', 3)))
        layers.append(flat(c2))
        return compose(layers)
    # toward you and away: wings up either side, the face (or the back and tail) toward us
    mid = 24.0; c0 = SC(S, k, 2); bd0 = c0.mat(bd_n, 3, first); wg0 = c0.mat(f['wing'], 3, f.get('wing_first'))
    sh_y = hip_y - 9.0
    for sgn in (-1, 1):
        root = (mid + sgn * 3.0, sh_y + 1.0); wrist = (mid + sgn * 8.0, sh_y - 7.0); tip = (mid + sgn * 13.0, sh_y - 3.0)
        span = [tip, (mid + sgn * 12.0, sh_y + 2.0), (mid + sgn * 9.0, sh_y + 1.0), (mid + sgn * 6.4, sh_y + 4.0), (mid + sgn * 3.4, sh_y + 4.6)]
        c0.face(c0.poly([root, wrist] + span), wg0, (sgn * 0.3 - 0.3, -0.4, 0.8), amb=0.32 - (0.1 if view == 'front' else 0))
        limb(c0, [root, wrist, tip], [2.2, 1.6, 0.8], bd0, shade='flat', lit=0.45 if sgn > 0 else 0.55)
    if view == 'back':
        tail = bez((mid, hip_y + 1.0), (mid + 3.0, G - 1.0), (mid + 6.0 + step, G - 4.0), 8); tube(c0, tail, 1.4, 0.7, bd0, amb=0.3)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(bd_n, 3, first); bl = c.mat(f['belly'], 3, f.get('belly_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if (step and (kk + step) % 2 == 0) else 0
        x = mid + sgn * 3.0
        limb(c, [(x, hip_y), (x + sgn * 2.4, hip_y + 3.0), (x + sgn * 1.2, G - 1.6 - up)], [4.0, 3.0, 2.2], bd)
        for t_ in (-1.0, 0.0, 1.0): c.thin_line([(x + sgn * 1.2 + t_, G - 1.0 - up), (x + sgn * 1.2 + t_ * 1.6, G - up)], PAL.col(f['claw'], f.get('claw_s', 3)))
    torso = c.poly([(mid - 4.6, hip_y + 1.6), (mid - 5.6, sh_y + 1.0), (mid - 3.0, sh_y - 1.0), (mid + 3.0, sh_y - 1.0), (mid + 5.6, sh_y + 1.0), (mid + 4.6, hip_y + 1.6)])
    c.sphere(torso, bd, mid - 2, sh_y + 1, 7, 9)
    if view == 'front':
        c.sphere(c.ellipse(mid, hip_y - 3.6, 3.0, 4.0) & torso, bl, mid, hip_y - 5, 3.4, 4, amb=0.45)
    for sgn in (-1, 1):
        limb(c, [(mid + sgn * 5.0, sh_y + 1.4), (mid + sgn * 6.4, sh_y + 5.4), (mid + sgn * 5.6, sh_y + 8.6)], [2.4, 2.0, 1.8], bd, shade='flat', lit=0.55 if sgn < 0 else 0.42)
    hy = sh_y - 3.4
    for sgn in (-1, 1):
        tube(c, bez((mid + sgn * 1.6, hy - 2.4), (mid + sgn * 3.6, hy - 6.0), (mid + sgn * 6.4, hy - 6.4), 7), 1.2, 0.4, hn, amb=0.45)
        c.face(c.poly([(mid + sgn * 3.0, hy - 1.0), (mid + sgn * 6.0, hy - 2.6), (mid + sgn * 3.0, hy + 1.0)]), bd, (sgn * 0.4, -0.6, 0.7), amb=0.36)
    c.sphere(c.ellipse(mid, hy, 3.6, 3.2), bd, mid - 1, hy - 2, 4, 3.5)
    if view == 'front':
        c.sphere(c.ellipse(mid, hy + 1.8, 2.0, 1.4), bd, mid, hy + 1, 2, 1.6, amb=0.5)
        for sgn in (-1, 1): c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.8, eyc)
        c.put(mid - 1, hy + 2.6, PAL.col('salt', 4)); c.put(mid + 1, hy + 2.6, PAL.col('salt', 4))
    layers.append(flat(c))
    return compose(layers)


def gargoyle_frames(f, k=1.0):
    q = lambda **kw: gargoyle(f, k, **kw)
    return [q(), q(dy=1, wings=0.1), q(step=1), q(step=0, dy=-1), q(step=2), q(step=0, dy=-1),
            q(wings=0.8, claw=1.0, roar=True), q(lunge=1.0, wings=0.4, roar=True), q(dy=1, squint=True), q(wings=1.2, claw=1.0, dy=-1, roar=True), q(lunge=0.5, wings=0.2),
            q(view='front'), q(view='front', step=1, dy=-1), q(view='back'), q(view='back', step=1, dy=-1)]


# ------------------------------------------------------------------ forms
CBAT_FORMS = [
    {'name': 'common', 'body': 'coal', 'first': 2, 'wing': 'basalt', 'wing_first': 1, 'inner': 'cloth_pink', 'inner_first': 1, 'eye': ('magic_red', 3)},
    {'name': 'Wildmark', 'body': 'ui_slate', 'first': 1, 'wing': 'cloth_navy', 'wing_first': 1, 'inner': 'leaf_red', 'inner_first': 2, 'eye': ('magic_red', 3)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 2, 'wing': 'adamant', 'wing_first': 3, 'inner': 'cloth_pink', 'inner_first': 3, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'rust', 'first': 1, 'wing': 'fur_fox', 'wing_first': 2, 'inner': 'copper', 'inner_first': 3, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'wing': 'brass', 'wing_first': 1, 'inner': 'petal_white', 'inner_first': 3, 'eye': ('ink', 0)},
]
GLOOM_FORMS = [
    {'name': 'common', 'body': 'magic_blue', 'first': 0, 'gem': 'crystal_blue', 'gem_first': 2, 'shine': 'crystal_blue', 'shine_s': 4, 'eye': ('salt', 4)},
    {'name': 'Wildmark', 'body': 'water', 'first': 2, 'gem': 'magic_teal', 'gem_first': 2, 'shine': 'foam', 'shine_s': 2, 'spots': True, 'eye': ('salt', 4)},
    {'name': 'Pale', 'body': 'snow', 'first': 4, 'gem': 'crystal_blue', 'gem_first': 1, 'shine': 'salt', 'shine_s': 4, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'clay', 'first': 1, 'gem': 'copper', 'gem_first': 2, 'shine': 'fire', 'shine_s': 5, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'gem': 'petal_white', 'gem_first': 2, 'shine': 'salt', 'shine_s': 4, 'horns': 'brass', 'horns_first': 1, 'eye': ('ink', 0)},
]
CANDLE_FORMS = [
    {'name': 'common', 'wax': 'petal_yellow', 'wax_first': 2, 'dish': 'brass', 'dish_first': 1, 'flame': 'fire', 'flame_first': 2, 'eye': ('ink', 1)},
    {'name': 'Wildmark', 'wax': 'cloth_orange', 'wax_first': 2, 'dish': 'iron', 'dish_first': 2, 'flame': 'fire', 'flame_first': 2, 'eye': ('ink', 1)},
    {'name': 'Pale', 'wax': 'petal_white', 'wax_first': 2, 'dish': 'silver', 'dish_first': 1, 'flame': 'light_warm', 'flame_first': 0, 'eye': ('petal_red', 1)},
    {'name': 'Bloom', 'wax': 'cloth_pink', 'wax_first': 2, 'dish': 'leaf', 'dish_first': 2, 'flame': 'magic_green', 'flame_first': 1, 'eye': ('ink', 1)},
    {'name': 'Gilded', 'wax': 'gold', 'wax_first': 3, 'dish': 'gold', 'dish_first': 1, 'flame': 'petal_white', 'flame_first': 1, 'eye': ('ink', 1)},
]

CRAWL_FORMS = [
    {'name': 'common', 'body': 'stone', 'first': 2, 'head': 'basalt', 'head_first': 1, 'leg': 'basalt', 'leg_first': 1, 'jaw': 'basalt', 'jaw_s': 1, 'ore': 'copper', 'ore_first': 2, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'slate', 'first': 2, 'head': 'slate', 'head_first': 1, 'leg': 'ink', 'leg_first': 2, 'jaw': 'slate', 'jaw_s': 1, 'ore': 'magic_green', 'ore_first': 2, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'head': 'ink', 'head_first': 1, 'leg': 'ink', 'leg_first': 1, 'jaw': 'ui_slate', 'jaw_s': 2, 'ore': 'rarity_rare', 'ore_first': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Frost', 'body': 'mithril', 'first': 2, 'head': 'mithril', 'head_first': 1, 'leg': 'water', 'leg_first': 3, 'jaw': 'water', 'jaw_s': 3, 'ore': 'snow', 'ore_first': 5, 'eye': ('ink', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'head': 'brass', 'head_first': 1, 'leg': 'brass', 'leg_first': 1, 'jaw': 'brass', 'jaw_s': 1, 'ore': 'petal_white', 'ore_first': 2, 'eye': ('ink', 0)},
]
NEWT_FORMS = [
    {'name': 'common', 'body': 'marble', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'gill': 'cloth_pink', 'gill_first': 2, 'fin': 'salt', 'fin_first': 2, 'eye': ('cloth_pink', 2)},
    {'name': 'Wildmark', 'body': 'stone', 'first': 3, 'belly': 'salt', 'belly_first': 2, 'gill': 'leaf_red', 'gill_first': 2, 'fin': 'stone', 'fin_first': 4, 'saddle': 'ash', 'saddle_first': 3, 'eye': ('cloth_pink', 2)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 2, 'belly': 'salt', 'belly_first': 3, 'gill': 'cloth_pink', 'gill_first': 3, 'fin': 'snow', 'fin_first': 6, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 2, 'belly': 'cloth_blue', 'belly_first': 3, 'gill': 'cloth_yellow', 'gill_first': 2, 'fin': 'cloth_blue', 'fin_first': 2, 'fins': 'cloth_yellow', 'fins_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'gill': 'petal_white', 'gill_first': 2, 'fin': 'petal_yellow', 'fin_first': 2, 'horns': 'brass', 'horns_first': 1, 'eye': ('brass', 1)},
]
SCARAB_FORMS = [
    {'name': 'common', 'body': 'cloth_navy', 'first': 0, 'leg': 'ink', 'leg_first': 1, 'horn': 'gold', 'horn_first': 2, 'trim': 'gold', 'trim_s': 3, 'pat': 'gold', 'pat_first': 3, 'wing': 'petal_yellow', 'wing_first': 2, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'cloth_purple', 'first': 0, 'leg': 'ink', 'leg_first': 1, 'horn': 'magic_green', 'horn_first': 2, 'trim': 'magic_green', 'trim_s': 3, 'pat': 'magic_green', 'pat_first': 2, 'wing': 'leaf', 'wing_first': 4, 'eye': ('petal_yellow', 4)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'leg': 'ink', 'leg_first': 1, 'horn': 'rarity_rare', 'horn_first': 2, 'trim': 'rarity_rare', 'trim_s': 2, 'pat': 'rarity_rare', 'pat_first': 1, 'wing': 'petal_blue', 'wing_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'leg': 'berry', 'leg_first': 1, 'horn': 'leaf', 'horn_first': 3, 'trim': 'leaf', 'trim_s': 4, 'pat': 'leaf', 'pat_first': 3, 'wing': 'petal_white', 'wing_first': 2, 'eye': ('ink', 1)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'leg': 'brass', 'leg_first': 0, 'horn': 'petal_white', 'horn_first': 2, 'trim': 'petal_white', 'trim_s': 3, 'pat': 'petal_white', 'pat_first': 2, 'wing': 'petal_white', 'wing_first': 2, 'eye': ('ink', 1)},
]

STALAG_FORMS = [
    {'name': 'common', 'body': 'basalt', 'first': 3, 'leg': 'basalt', 'leg_first': 2, 'claw': 'basalt', 'claw_first': 2, 'spike': 'stone', 'spike_first': 3, 'eye': ('petal_yellow', 3)},
    {'name': 'Wildmark', 'body': 'ash', 'first': 4, 'leg': 'ash', 'leg_first': 2, 'claw': 'stone_warm', 'claw_first': 1, 'spike': 'stone_warm', 'spike_first': 3, 'eye': ('petal_yellow', 3)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'leg': 'obsidian', 'leg_first': 1, 'claw': 'obsidian', 'claw_first': 1, 'spike': 'magic_green', 'spike_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'leg': 'berry', 'leg_first': 1, 'claw': 'cloth_pink', 'claw_first': 1, 'spike': 'stone', 'spike_first': 3, 'moss': 'leaf', 'moss_first': 2, 'eye': ('ink', 1)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'leg': 'brass', 'leg_first': 1, 'claw': 'brass', 'claw_first': 2, 'spike': 'petal_white', 'spike_first': 2, 'eye': ('ink', 0)},
]
WORM_FORMS = [
    {'name': 'common', 'body': 'skin_4', 'first': 1, 'belly': 'skin_2', 'belly_first': 2, 'ring': 'skin_5', 'ring_s': 1, 'lip': 'cloth_pink', 'lip_first': 1},
    {'name': 'Wildmark', 'body': 'wheat', 'first': 1, 'belly': 'sand', 'belly_first': 4, 'ring': 'soil', 'ring_s': 2, 'lip': 'leaf_red', 'lip_first': 1, 'marks': 'soil', 'marks_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'ring': 'water_teal', 'ring_s': 4, 'lip': 'water_teal', 'lip_first': 3},
    {'name': 'Frost', 'body': 'mithril', 'first': 2, 'belly': 'snow', 'belly_first': 5, 'ring': 'slate', 'ring_s': 2, 'lip': 'ice', 'lip_first': 1},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'ring': 'brass', 'ring_s': 1, 'lip': 'petal_white', 'lip_first': 1},
]
MIMIC_FORMS = [
    {'name': 'common', 'wood': 'wood', 'wood_first': 2, 'metal': 'gold', 'metal_first': 2, 'tongue': 'magic_pink', 'tongue_first': 1, 'horns': 'bark_dark', 'horns_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'wood': 'bark_dark', 'wood_first': 1, 'metal': 'magic_green', 'metal_first': 1, 'tongue': 'magic_pink', 'tongue_first': 1, 'horns': 'ink', 'horns_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Dusk', 'wood': 'obsidian', 'wood_first': 2, 'metal': 'rarity_rare', 'metal_first': 1, 'tongue': 'magic_violet', 'tongue_first': 1, 'horns': 'ink', 'horns_first': 1, 'eye': ('petal_yellow', 3)},
    {'name': 'Frost', 'wood': 'mithril', 'wood_first': 1, 'metal': 'snow', 'metal_first': 5, 'tongue': 'magic_pink', 'tongue_first': 1, 'horns': 'ice', 'horns_first': 1, 'frost': 'ice', 'frost_first': 2, 'eye': ('magic_red', 3)},
    {'name': 'Gilded', 'wood': 'gold', 'wood_first': 2, 'metal': 'petal_white', 'metal_first': 2, 'tongue': 'magic_pink', 'tongue_first': 1, 'horns': 'petal_white', 'horns_first': 2, 'eye': ('magic_red', 3)},
]
GARG_FORMS = [
    {'name': 'common', 'body': 'stone', 'first': 2, 'belly': 'stone', 'belly_first': 3, 'wing': 'slate', 'wing_first': 0, 'horn': 'marble', 'horn_first': 1, 'claw': 'stone', 'claw_s': 4, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'slate', 'first': 2, 'belly': 'slate', 'belly_first': 3, 'wing': 'ui_slate', 'wing_first': 0, 'horn': 'stone_warm', 'horn_first': 3, 'claw': 'slate', 'claw_s': 4, 'eye': ('petal_yellow', 4)},
    {'name': 'Pale', 'body': 'marble', 'first': 1, 'belly': 'salt', 'belly_first': 2, 'wing': 'petal_blue', 'wing_first': 2, 'horn': 'salt', 'horn_first': 2, 'claw': 'salt', 'claw_s': 4, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'belly': 'cloth_blue', 'belly_first': 2, 'wing': 'cloth_navy', 'wing_first': 0, 'horn': 'cloth_yellow', 'horn_first': 2, 'claw': 'cloth_yellow', 'claw_s': 3, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'wing': 'brass', 'wing_first': 1, 'horn': 'petal_white', 'horn_first': 2, 'claw': 'petal_white', 'claw_s': 3, 'eye': ('magic_red', 3)},
]

def _knight(armor, first, plume, plume_first, eye, rust_=True):
    a = {'skin': armor, 'skin_first': first, 'shirt': armor, 'shirt_first': first, 'sleeve': armor, 'sleeve_first': first, 'legs': armor, 'legs_first': max(0, first - 1),
         'shin': armor, 'shin_first': first, 'boot': armor, 'boot_first': max(0, first - 1), 'glove': armor, 'glove_first': max(0, first - 1),
         'pauldron': armor, 'pauldron_first': first, 'helm': armor, 'helm_first': first, 'plume': plume, 'plume_first': plume_first,
         'belt': 'leather', 'belt_first': 0, 'eye': eye, 'metal': 'steel', 'metal_first': 2, 'guard': 'brass', 'guard_first': 2, 'haft': 'leather', 'haft_s': 1}
    if rust_: a.update(rust='rust', rust_first=1)
    return a
KNIGHT_FORMS = [dict(_knight('iron', 2, 'cloth_red', 1, ('magic_teal', 4)), name='common'),
                dict(_knight('slate', 2, 'cloth_orange', 1, ('magic_teal', 4)), name='Wildmark'),
                dict(_knight('silver', 1, 'cloth_pink', 2, ('petal_red', 1), False), name='Pale'),
                dict(_knight('cloth_navy', 1, 'cloth_yellow', 2, ('petal_yellow', 4), False), name='Storm'),
                dict(_knight('gold', 2, 'petal_white', 2, ('magic_teal', 4), False), name='Gilded')]
ARCH_FORMS = [
    {'name': 'common', 'body': 'cloth_purple', 'first': 0, 'belly': 'petal_violet', 'belly_first': 2, 'pat': 'gold', 'pat_first': 3, 'horn': 'gold', 'horn_first': 2, 'bands': True, 'fin': True, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'magic_violet', 'first': 0, 'belly': 'petal_violet', 'belly_first': 2, 'pat': 'magic_green', 'pat_first': 2, 'horn': 'magic_green', 'horn_first': 2, 'fin': True, 'eye': ('petal_yellow', 4)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'pat': 'rarity_rare', 'pat_first': 2, 'horn': 'rarity_rare', 'horn_first': 1, 'bands': True, 'fin': True, 'eye': ('petal_yellow', 3)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'pat': 'leaf', 'pat_first': 3, 'horn': 'leaf', 'horn_first': 2, 'bands': True, 'fin': True, 'eye': ('ink', 1)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'pat': 'brass', 'pat_first': 1, 'horn': 'petal_white', 'horn_first': 2, 'bands': True, 'fin': True, 'eye': ('ink', 0)},
]

SPECIES = {'cave_bat': (CBAT_FORMS, cave_bat_frames, 'cave'), 'gloom_slime': (GLOOM_FORMS, gloom_frames, 'cave'),
           'candle_wisp': (CANDLE_FORMS, candle_frames, 'ruin'), 'ore_crawler': (CRAWL_FORMS, crawler_frames, 'cave'),
           'blind_newt': (NEWT_FORMS, newt_frames, 'cave'), 'tomb_scarab': (SCARAB_FORMS, scarab_frames, 'ruin'),
           'stalag_crab': (STALAG_FORMS, stalag_frames, 'cave'), 'tunnel_worm': (WORM_FORMS, worm_frames, 'cave'),
           'mimic': (MIMIC_FORMS, mimic_frames, 'ruin'), 'gargoyle': (GARG_FORMS, gargoyle_frames, 'ruin'),
           'rust_knight': (KNIGHT_FORMS, lambda f, k: folk.frames(f, folk.KNIGHT, k), 'ruin'), 'archive_serpent': (ARCH_FORMS, serpent_frames, 'ruin')}


def rows(sid, k=1.0):
    forms, fn, _ = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][0], SPECIES[sid][2]); summary(sid, rs)
