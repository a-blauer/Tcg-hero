# 0.92.0 (cr4): the High Reaches' floating things: the Rime Wisp (Frostreach), the Glimmer Wisp (Glimmer Highlands), the Soot Bat
# (Emberfall), and two enemies, the Chill Wraith (Frostreach) and the Prism Eye (Glimmer Highlands). They hover (creature.gd lifts them 7 px
# and bobs them), so their lowest pixel sits a few rows above the feet row.
# RIME WISP (32): a little cold spirit like a sky whale: a round pale-blue body, a puff of snow cloud along its back, a small fin, two dark
#   eyes, and a wisp of a tail that curls behind it as it drifts.
# GLIMMER WISP (32): a curious four-pointed star of light, white at the heart, its points faceted, trailing a pink comet tail.
# SOOT BAT (32): a round sooty bat with one great eye (cream white, a red iris), two small horns, leathery wings that beat, a whip tail.
# CHILL WRAITH (32): the ghost of something that froze: a hood over a dark face with two cold eyes, a ragged frosted shroud that thins to
#   wisps below, and two thin icy claws reaching out.
# PRISM EYE (48): a floating eye in a shell of violet crystal, crystal spikes standing out all round it, a cyan iris that blazes when it fires.
from art92_cr4_rig import *


# ================================================================== RIME WISP
def rime_side(f, k=1.0, dy=0, tail=0.0, puff=0.0, squint=False, burst=False, open_=False):
    S = 32; c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    cl = c.mat(f['cloud'], 3, f.get('cloud_first')); fn = c.mat(f['fin'], 2, f.get('fin_first'))
    cx, cy = 17.0, 19.0 + dy; r = 5.6 + puff * 0.8
    tp_ = bez((cx - 3.0, cy + 1.0), (cx - 9.0, cy + 3.0 - tail * 2.0), (cx - 12.5, cy - 2.0 - tail * 3.0), 10)
    tm = tube(c, tp_, 3.6, 0.8, bd, amb=0.3)
    e = tp_[-1]; c.face(c.poly([(e[0] + 0.6, e[1] + 0.4), (e[0] - 2.2, e[1] - 2.0 - tail), (e[0] - 1.0, e[1] + 0.8), (e[0] - 2.4, e[1] + 2.6 - tail)]), bd, (-0.4, -0.5, 0.7), amb=0.45)
    body = c.ellipse(cx, cy, r + 0.8, r)
    c.sphere(body | tm, bd, cx - 2, cy - 3, r + 3, r + 2)
    c.sphere(c.ellipse(cx + 1.0, cy + r - 1.6, r - 0.8, 1.8) & body, bl, cx, cy + r - 2.5, r, 2.5, amb=0.5)
    c.face(c.poly([(cx + 1.0, cy - r + 0.8), (cx + 3.2, cy - r - 2.6 - puff), (cx + 3.6, cy - r + 1.2)]), fn, (-0.4, -0.7, 0.6), amb=0.45)   # the fin
    lobes = [(cx - 4.0, cy - r + 0.6, 2.6, 2.2), (cx - 1.2, cy - r - 0.4 - puff * 0.5, 2.8, 2.4), (cx + 1.8, cy - r + 0.2, 2.4, 2.0), (cx - 6.6, cy - r + 2.2, 2.0, 1.8)]
    foliage(c, lobes, cl, (cx - 2, cy - r - 1), (6, 3), rim=0.14, big_k=0.6, amb=0.4)
    ex_, ey_ = cx + 3.0, cy - 0.6
    if squint: c.put(ex_ - 1, ey_, PAL.col('ink', 1)); c.put(ex_, ey_, PAL.col('ink', 1))
    elif open_:
        c.put(ex_, ey_ - 1, PAL.col(*f['eye'])); c.put(ex_, ey_, PAL.col(*f['eye'])); c.put(ex_ + 2, ey_, PAL.col(*f['eye']))
        c.fill(c.ellipse(cx + r - 0.6, cy + 1.6, 1.2, 1.0) & body, bl, 0.2)                                  # the mouth open (a cold breath)
    else: c.put(ex_, ey_, PAL.col(*f['eye'])); c.put(ex_ + 2, ey_, PAL.col(*f['eye']))
    if burst:                                                                     # its cloud flares bright (the cold it throws is the game's effect)
        c.add(c.m == cl, 0.25)
    return finish(c)


def rime_front(f, k=1.0, dy=0, back=False):
    S = 32; c = SC(S, k, 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first'))
    cl = c.mat(f['cloud'], 3, f.get('cloud_first')); fn = c.mat(f['fin'], 2, f.get('fin_first'))
    cx, cy = 16.0, 19.0 + dy; r = 5.6
    tp_ = bez((cx, cy + 3.0), (cx + 1.5, cy + 6.0), (cx + 3.0 * (1 if dy else -1), cy + 8.0), 6); tube(c, tp_, 2.6, 0.8, bd)
    body = c.ellipse(cx, cy, r + 0.4, r); c.sphere(body, bd, cx - 2, cy - 3, r + 3, r + 2)
    if not back: c.sphere(c.ellipse(cx, cy + r - 1.8, r - 1.4, 1.6) & body, bl, cx, cy + r - 2.5, r, 2.5, amb=0.5)
    c.face(c.poly([(cx - 0.8, cy - r + 0.8), (cx, cy - r - 3.0), (cx + 0.8, cy - r + 0.8)]), fn, (-0.4, -0.7, 0.6), amb=0.45)
    foliage(c, [(cx - 3.6, cy - r + 0.6, 2.4, 2.0), (cx, cy - r - 0.4, 2.8, 2.4), (cx + 3.6, cy - r + 0.6, 2.4, 2.0)], cl, (cx - 1, cy - r - 1), (6, 3), rim=0.14, big_k=0.6, amb=0.4)
    if not back:
        for sgn in (-1, 1): c.put(cx + sgn * 2.2 - (1 if sgn < 0 else 0), cy - 0.4, PAL.col(*f['eye']))
    return finish(c)


def rime_frames(f, k=1.0):
    R = lambda **kw: rime_side(f, k, **kw)
    return [R(), R(dy=1, tail=0.4), R(tail=-0.4), R(dy=-1, tail=0.0), R(tail=0.5), R(dy=1, tail=0.1),
            R(puff=0.6, tail=0.6), R(puff=1.0, open_=True, burst=True, tail=-0.3), R(dy=1, squint=True, tail=0.8), R(puff=1.0, tail=0.9), R(open_=True, tail=-0.1),
            rime_front(f, k, 0), rime_front(f, k, 1), rime_front(f, k, 0, back=True), rime_front(f, k, 1, back=True)]


# ================================================================== GLIMMER WISP
def glim(f, k=1.0, dy=0, spin=0, flare=0.0, tail=0.0, squint=False, back=False, front=False):
    """The star: four faceted points round a bright heart (each point lit on its upper left face), a pink comet tail behind it."""
    S = 32; c = SC(S, k, 3); st = c.mat(f['body'], 4, f.get('first')); tl = c.mat(f['tail'], 3, f.get('tail_first')); co = c.mat(f['belly'], 2, f.get('belly_first'))
    cx, cy = 17.0, 18.0 + dy; L = 6.6 + flare * 2.2; w = 2.0 + flare * 0.4
    if not front and not back:
        tp_ = bez((cx - 1.5, cy + 0.5), (cx - 7.0, cy + 2.0 - tail * 1.5), (cx - 12.5, cy - 0.5 - tail * 2.5), 9); tube(c, tp_, 2.2, 0.6, tl, amb=0.4)
    else:
        tp_ = bez((cx, cy + 1), (cx + (1 if dy else -1), cy + 5), (cx + (2 if dy else -2), cy + 9), 7); tube(c, tp_, 2.0, 0.6, tl, amb=0.4)
    rot = math.radians(12 * spin)
    for i in range(4):
        a = rot + i * math.pi / 2.0; d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
        ln = L if i % 2 == 0 else L * 0.86
        tip = (cx + d[0] * ln, cy + d[1] * ln); b1 = (cx + n[0] * w, cy + n[1] * w); b2 = (cx - n[0] * w, cy - n[1] * w)
        c.face(c.poly([b1, tip, (cx, cy)]), st, (n[0] * 0.6 - 0.3, n[1] * 0.6 - 0.5, 0.6), amb=0.5)
        c.face(c.poly([b2, tip, (cx, cy)]), st, (-n[0] * 0.6 - 0.3, -n[1] * 0.6 - 0.5, 0.6), amb=0.5)
    c.sphere(c.ellipse(cx, cy, 2.6 + flare * 0.6, 2.6 + flare * 0.6), co, cx - 1, cy - 1, 3.4, 3.4, amb=0.75)
    if not back:
        if squint: c.put(cx - 1, cy, PAL.col('ink', 2)); c.put(cx + 1, cy, PAL.col('ink', 2))
        else: c.put(cx - 1, cy - 0.4, PAL.col(*f['eye'])); c.put(cx + 1, cy - 0.4, PAL.col(*f['eye']))
    return finish(c, {st: ([0.42, 0.62, 0.84], f.get('first', 1))})


def glim_frames(f, k=1.0):
    g = lambda **kw: glim(f, k, **kw)
    return [g(), g(dy=1, spin=1), g(tail=0.5), g(dy=-1, spin=1, tail=0.0), g(tail=-0.5), g(dy=1, spin=1, tail=0.2),
            g(flare=-0.2, spin=2, tail=0.6), g(flare=1.0, spin=0, tail=-0.4), g(dy=1, spin=3, squint=True, tail=0.8), g(flare=-0.3, spin=3, tail=0.9), g(flare=0.5, spin=1),
            g(front=True), g(front=True, dy=1, spin=1), g(back=True), g(back=True, dy=1, spin=1)]


# ================================================================== SOOT BAT
def bat(f, k=1.0, dy=0, wing=0, squint=False, glare=False, front=False, back=False, lean=0.0):
    """wing: 0 up, 1 level, 2 down (the beat). Side on the far wing shows behind; from the front both wings spread."""
    S = 32; layers = []; cx, cy = 16.0 + lean * 1.5, 17.0 + dy; r = 4.6
    wy = {0: -5.5, 1: -1.0, 2: 3.5}[wing]
    def wing_poly(c, mem, arm, sgn, far):
        root = (cx + sgn * 2.4, cy - 1.0); wrist = (cx + sgn * 8.0, cy - 2.5 + wy * 0.7); tip = (cx + sgn * 12.0, cy + wy)
        pts = [root, wrist, tip, (cx + sgn * 10.0, cy + wy * 0.5 + 2.4), (cx + sgn * 7.6, cy + wy * 0.3 + 1.4), (cx + sgn * 5.4, cy + wy * 0.25 + 2.6), (cx + sgn * 2.8, cy + 2.0)]
        m = c.poly(pts); c.face(m, mem, (sgn * 0.3 - 0.3, -0.4, 0.8), amb=0.32 - (0.14 if far else 0))
        limb(c, [root, wrist, tip], [1.4, 1.1, 0.8], arm, far=far, shade='flat', lit=0.45)
        return m
    if not front and not back:
        c0 = SC(S, k, 2); mem0 = c0.mat(f['wing'], 2, f.get('wing_first')); arm0 = c0.mat(f['body'], 3, f.get('first'))
        wing_poly(c0, mem0, arm0, -1, True); layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); mem = c.mat(f['wing'], 2, f.get('wing_first'))
    if front or back:
        for sgn in (-1, 1): wing_poly(c, mem, bd, sgn, back)
    tp_ = bez((cx - 2.0, cy + 3.0), (cx - 5.0, cy + 6.0), (cx - 8.0 + dy, cy + 5.0), 7) if not (front or back) else bez((cx, cy + 4), (cx + 1, cy + 7), (cx + (2 if dy else -2), cy + 9), 6)
    c.thin_line(tp_, PAL.col(f['body'], 1)); c.put(tp_[-1][0], tp_[-1][1], PAL.col(f['acc'], 2))
    body = c.ellipse(cx, cy, r + 0.4, r); c.sphere(body, bd, cx - 1.5, cy - 2, r + 2, r + 2)
    hn = c.mat(f['horn'], 2, f.get('horn_first'))
    for sgn in ((-1, 1) if (front or back) else (-1, 0.6)):
        c.face(c.poly([(cx + sgn * 2.2 - 0.8, cy - r + 1.2), (cx + sgn * 3.2, cy - r - 2.2), (cx + sgn * 2.2 + 0.9, cy - r + 1.0)]), hn, (-0.5, -0.5, 0.7), amb=0.45)
    if not back:
        ex = cx + (0 if front else 1.4)
        ey = c.mat(f['belly'], 2, f.get('belly_first')); ir = c.mat(f['acc'], 2, f.get('acc_first'))
        if squint: c.thin_line([(ex - 2, cy), (ex + 2, cy)], PAL.col('ink', 1))
        else:
            em = c.ellipse(ex, cy, 2.6 + (0.4 if glare else 0), 2.4 + (0.4 if glare else 0)); c.sphere(em, ey, ex - 1, cy - 1, 3, 3, amb=0.6)
            im_ = c.ellipse(ex + (0 if front else 0.6), cy + 0.2, 1.3, 1.4); c.fill(im_ & em, ir, 0.6 if not glare else 0.95)
            c.put(ex + (0 if front else 0.6), cy + 0.2, PAL.col('ink', 0))
    if not front and not back:
        c2 = SC(S, k, 4); mem2 = c2.mat(f['wing'], 2, f.get('wing_first')); arm2 = c2.mat(f['body'], 3, f.get('first'))
        layers.append(flat(c)); wing_poly(c2, mem2, arm2, -1 if wing == 1 else -1, False); layers.append(flat(c2))
        return compose(layers)
    return finish(c)


def bat_frames(f, k=1.0):
    b = lambda **kw: bat(f, k, **kw)
    return [b(wing=0), b(dy=1, wing=1), b(wing=0), b(dy=1, wing=1), b(dy=2, wing=2), b(dy=1, wing=1),
            b(dy=-1, wing=0, lean=-0.6), b(dy=1, wing=2, glare=True, lean=0.6), b(dy=1, wing=1, squint=True, lean=-0.8), b(dy=-2, wing=0, glare=True, lean=-0.8), b(wing=1, lean=0.4),
            b(front=True, wing=0), b(front=True, dy=1, wing=2), b(back=True, wing=0), b(back=True, dy=1, wing=2)]


# ================================================================== CHILL WRAITH
def wraith(f, k=1.0, dy=0, sway=0.0, reach=0.0, squint=False, front=False, back=False, hem=0):
    """A hooded shroud: the hood (dark inside, two cold eyes), the shroud widening and fraying into three wisps, a thin icy claw reaching."""
    S = 32; c = SC(S, k, 3); sh = c.mat(f['body'], 3, f.get('first')); dk = c.mat(f['dark'], 2, f.get('dark_first')); cl = c.mat(f['claw'], 2, f.get('claw_first'))
    cx, top = 16.0 + sway * 0.6, 9.0 + dy
    hemy = 26.0 + dy
    pts = [(cx - 3.2, top + 3.0), (cx - 1.2, top), (cx + 2.4, top + 0.4), (cx + 4.2, top + 4.0), (cx + 5.2, hemy - 5.0), (cx + 6.0 - hem, hemy - 1.0),
           (cx + 3.6, hemy - 2.6), (cx + 2.0 + hem * 0.5, hemy + 1.2), (cx - 0.4, hemy - 2.4), (cx - 2.6, hemy + 1.0 - hem * 0.5), (cx - 4.0, hemy - 3.0),
           (cx - 6.4 + hem, hemy - 0.6), (cx - 5.6, hemy - 6.0)]
    m = c.poly(pts); c.sphere(m, sh, cx - 2, top + 3, 7, 10, amb=0.35)
    if not back:
        face = c.ellipse(cx + (0.6 if not front else 0.0), top + 4.0, 2.4, 2.4); c.fill(face & m, dk, 0.35)
        if squint: c.put(cx - 0.4, top + 4.2, PAL.col(*f['eye'])); c.put(cx + 1.6, top + 4.2, PAL.col(*f['eye']))
        else:
            for ex in ((cx - 0.6, cx + 1.6) if not front else (cx - 1.0, cx + 1.0)): c.put(ex, top + 3.6, PAL.col(*f['eye'])); c.put(ex, top + 4.6, PAL.col(*f['eye']))
    for sgn, base in (((1, (cx + 3.4, top + 9.0)),) if not (front or back) else ((-1, (cx - 4.2, top + 9.5)), (1, (cx + 4.2, top + 9.5)))):
        tip = (base[0] + sgn * (2.6 + reach * 4.0), base[1] + 1.4 - reach * 1.0)
        limb(c, [base, tip], [1.6, 1.0], sh, shade='flat', lit=0.5)
        for t_ in (-1, 0, 1): c.thin_line([tip, (tip[0] + sgn * 1.6, tip[1] + t_ * 1.0)], PAL.col(f['claw'], 3))
    return finish(c)


def wraith_frames(f, k=1.0):
    w = lambda **kw: wraith(f, k, **kw)
    return [w(), w(dy=1, hem=1), w(sway=-0.5), w(dy=-1, sway=0.0, hem=1), w(sway=0.5), w(dy=1, hem=0),
            w(sway=-1.0, reach=-0.2), w(sway=1.0, reach=1.0, hem=1), w(dy=1, sway=-1.2, squint=True), w(sway=-1.4, reach=-0.3, hem=1), w(sway=0.5, reach=0.6),
            w(front=True), w(front=True, dy=1, hem=1), w(back=True), w(back=True, dy=1, hem=1)]


# ================================================================== PRISM EYE
def prism_eye(f, k=1.0, dy=0, spin=0, look=1.0, blaze=False, squint=False, back=False):
    """An eye in a shell of violet crystal: shards stand out all round; the eye looks where it goes, a cyan iris with a dark pupil."""
    S = 48; c = SC(S, k, 3); sh = c.mat(f['body'], 3, f.get('first')); sp = c.mat(f['spike'], 3, f.get('spike_first'))
    wh = c.mat(f['belly'], 2, f.get('belly_first')); ir = c.mat(f['iris'], 3, f.get('iris_first'))
    cx, cy = 24.0, 31.0 + dy; r = 6.4
    for i in range(6):                                                           # the shards round the shell
        a = math.radians(spin * 10 + i * 60 + 30); L = 6.0 if i % 2 == 0 else 4.6
        shard(c, sp, (cx + math.cos(a) * (r - 1.5), cy + math.sin(a) * (r - 1.5)), (cx + math.cos(a) * (r + L), cy + math.sin(a) * (r + L)), 3.0)
    shell = c.ellipse(cx, cy, r, r); c.sphere(shell, sh, cx - 2, cy - 2.5, r + 2, r + 2)
    if not back:
        ex = cx + 1.6 * look; em = c.ellipse(ex, cy, 4.0, 3.6) & shell
        c.sphere(em, wh, ex - 1, cy - 1, 4.5, 4, amb=0.55)
        if squint: c.fill(em & c.rect(0, cy - 4, S, cy + 0.5), sh, 0.4); c.thin_line([(ex - 3, cy + 0.5), (ex + 3, cy + 0.5)], PAL.col(f['body'], 0))
        else:
            im_ = c.ellipse(ex + 0.8 * look, cy, 2.2, 2.4); c.sphere(im_ & em, ir, ex, cy - 1, 2.6, 2.6, amb=0.55 + (0.3 if blaze else 0))
            c.put(ex + 0.8 * look, cy, PAL.col('ink', 0)); c.put(ex + 0.8 * look, cy + 1, PAL.col('ink', 0))
            c.put(ex - 0.6, cy - 1.6, PAL.col(f['belly'], -1))
    else:
        for (dx_, dy_) in ((-2, -2), (2, 1)): c.fill(c.poly([(cx + dx_ - 2, cy + dy_), (cx + dx_, cy + dy_ - 2), (cx + dx_ + 2, cy + dy_ + 0.5), (cx + dx_ + 0.4, cy + dy_ + 2)]) & shell, sh, 0.85)
    return finish(c)


def peye_frames(f, k=1.0):
    p = lambda **kw: prism_eye(f, k, **kw)
    return [p(), p(dy=1, spin=1), p(spin=2), p(dy=-1, spin=3), p(spin=4), p(dy=1, spin=5),
            p(spin=1, look=0.4, dy=-1), p(spin=3, look=1.2, blaze=True), p(dy=1, spin=2, squint=True), p(spin=4, look=0.2, dy=-2), p(spin=5, look=1.0, blaze=True),
            p(look=0.0), p(look=0.0, dy=1, spin=1), p(back=True), p(back=True, dy=1, spin=1)]


RIME_FORMS = [
    {'name': 'common', 'body': 'ice', 'first': 2, 'belly': 'foam', 'belly_first': 1, 'cloud': 'snow', 'cloud_first': 5, 'fin': 'water', 'fin_first': 5, 'eye': ('cloth_navy', 0)},
    {'name': 'Wildmark', 'body': 'cloth_blue', 'first': 2, 'belly': 'snow', 'belly_first': 5, 'cloud': 'snow', 'cloud_first': 4, 'fin': 'cloth_navy', 'fin_first': 2, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'cloud': 'clay', 'cloud_first': 3, 'fin': 'clay', 'fin_first': 3, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 2, 'belly': 'fur_cream', 'belly_first': 3, 'cloud': 'leaf', 'cloud_first': 3, 'fin': 'leaf', 'fin_first': 2, 'eye': ('ink', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'cloud': 'petal_white', 'cloud_first': 2, 'fin': 'petal_white', 'fin_first': 2, 'eye': ('ink', 0)},
]
GLIM_FORMS = [
    {'name': 'common', 'body': 'petal_white', 'first': 1, 'belly': 'foam', 'belly_first': 1, 'tail': 'magic_pink', 'tail_first': 2, 'eye': ('magic_pink', 0)},
    {'name': 'Wildmark', 'body': 'petal_violet', 'first': 1, 'belly': 'petal_white', 'belly_first': 3, 'tail': 'crystal_violet', 'tail_first': 2, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'belly': 'foam', 'belly_first': 1, 'tail': 'cloth_pink', 'tail_first': 3, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'fire', 'first': 2, 'belly': 'fire', 'belly_first': 4, 'tail': 'ember', 'tail_first': 1, 'eye': ('ember', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_white', 'belly_first': 3, 'tail': 'magic_gold', 'tail_first': 2, 'eye': ('brass', 0)},
]
BAT_FORMS = [
    {'name': 'common', 'body': 'coal', 'first': 1, 'wing': 'berry', 'wing_first': 0, 'belly': 'salt', 'belly_first': 2, 'acc': 'magic_red', 'acc_first': 1, 'horn': 'basalt', 'horn_first': 3},
    {'name': 'Wildmark', 'body': 'basalt', 'first': 1, 'wing': 'leather', 'wing_first': 0, 'belly': 'salt', 'belly_first': 2, 'acc': 'leaf_gold', 'acc_first': 1, 'horn': 'ink', 'horn_first': 2},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'wing': 'cloth_navy', 'wing_first': 1, 'belly': 'ui_slate', 'belly_first': 3, 'acc': 'magic_teal', 'acc_first': 1, 'horn': 'magic_teal', 'horn_first': 2},
    {'name': 'Frost', 'body': 'water', 'first': 4, 'wing': 'cloth_navy', 'wing_first': 2, 'belly': 'foam', 'belly_first': 1, 'acc': 'magic_red', 'acc_first': 1, 'horn': 'ice', 'horn_first': 2},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'wing': 'brass', 'wing_first': 1, 'belly': 'petal_white', 'belly_first': 3, 'acc': 'magic_red', 'acc_first': 1, 'horn': 'petal_white', 'horn_first': 2},
]
WRAITH_FORMS = [{'name': 'enemy', 'body': 'ice', 'first': 1, 'dark': 'cloth_navy', 'dark_first': 0, 'claw': 'foam', 'claw_first': 0, 'eye': ('magic_teal', 4)}]
PEYE_FORMS = [{'name': 'enemy', 'body': 'adamant', 'first': 1, 'spike': 'crystal_violet', 'spike_first': 2, 'belly': 'petal_white', 'belly_first': 2, 'iris': 'magic_teal', 'iris_first': 1}]

SPECIES = {'rime_wisp': (RIME_FORMS, rime_frames, 'tundra'), 'glimmer_wisp': (GLIM_FORMS, glim_frames, 'crystal'), 'soot_bat': (BAT_FORMS, bat_frames, 'volcanic'),
           'foe_chillwraith': (WRAITH_FORMS, wraith_frames, 'tundra'), 'foe_prismeye': (PEYE_FORMS, peye_frames, 'crystal')}


def rows(sid, k=1.0):
    forms, fn, _ = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][0], SPECIES[sid][2]); summary(sid, rs)
