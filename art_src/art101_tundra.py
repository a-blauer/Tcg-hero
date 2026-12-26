"""1.0: THE GLACIER HEART (144 px frames): something alive, frozen deep in the ice.

A beast the size of a hut made of glacier: four legs like pillars of old ice, a broad back crusted with snow and split by a ridge of
blue crystal spikes, a heavy head hung low between two tusks of clear ice. You can see into it: under the pale surface the ice goes
deep blue, and in the middle of its chest, dark against the blue, beats a red heart that glows brighter when it is angry. Its eyes are
two small cold lights. To strike it rears up on its hind legs and brings its forefeet down like falling ice.

Frames (the game's): 0-1 standing, the heart beating; 2-5 the heavy walk; 6 rearing; 9 reared right up; 7 crashing down; 10 rising
from the crash; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, blade, eye, seams, top_light, main, ik
from art281_kit import step, WALK4

S = 144; G = 141.0
FORMS = forms(dict(ice=['ink:1', 'slate:1', 'ice:0', 'ice:1', 'ice:2', 'ice:3', 'ice:4'],
                   deep=['ink:0', 'cloth_navy:0', 'water:0', 'water:1', 'water:2', 'water:3'],
                   spike=['ink:1', 'crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4'],
                   snow=['ink:1', 'snow:1', 'snow:3', 'snow:5', 'snow:7'],
                   heart=['ember:0', 'magic_red:0', 'magic_red:1', 'magic_red:2', 'magic_red:3', 'magic_red:4']),
              ['', 'Wildmark', 'Dusk', 'Storm', 'Gilded'], dict(ice='main', spike='accent', heart='glow', deep='dark'))


TOOTH = R(['coal:2', 'salt:0', 'salt:1', 'salt:2', 'salt:4'])


def pillar(C, fm, top, foot, r, far, lift=0.0, bend=1, fd=0.0, L=21.5):
    """A leg like a pillar of old ice, that bends at the knee. fd: how far the foot hangs, in the air."""
    IC = fm['ice']; ft = (foot[0], foot[1] - lift); kn = ik(top, add(ft, (0, -4)), L, L, bend)
    m = C.limb([top, kn, add(ft, (0, -3))], [r, r * 0.86, r * 0.9]) & (C.yy < G)
    C.paint(m, IC, steps=[1, 2, 3] if far else [2, 3, 4], mix=0.3, flat=0.4)
    T_ = lambda o: add(ft, rot(o, -fd)); toe = C.ell(*T_((1, -1)), r * 1.05, 3.2, fd) & (C.yy < G); C.paint(toe, IC, steps=[1, 2], mix=0.0)
    for k in (-1, 0, 1): C.set(C.cap(T_((k * r * 0.6, -3)), T_((k * r * 0.6, 1)), 0.5) & toe, 0, IC)
    C.set(m & C.cap(add(lerp(top, kn, 0.4), (-r * .55, 0)), add(lerp(kn, ft, 0.8), (-r * .5, 0)), 0.7), 5, IC)          # a glint down its edge
    return m
def frost(C, fm, at, ang, ln, seed, w=9.0):
    """Its breath: cold air, widening, with ice turning in it."""
    SN, SP = fm['snow'], fm['spike']; rng = np.random.RandomState(seed); u = (math.cos(ang), -math.sin(ang)); n = (u[1], -u[0]); Q = lambda d, k: (at[0] + u[0] * d + n[0] * k, at[1] + u[1] * d + n[1] * k)
    for lv, f, q in ((3, 1.0, 1.2), (4, .85, .9), (5, .6, .5)):
        m = np.zeros(C.xx.shape, bool)
        for i in range(5):
            k = (i - 2) / 2.0; l_ = ln * f * (1 - .2 * abs(k)) * (.84 + rng.rand() * .28); m |= C.limb([Q(0, 0), Q(l_ * .5, k * w * .6 * q), Q(l_ * .86, k * w * 1.1 * q + math.sin(seed + i) * 2)], [3.0 * q, w * .50 * q, w * .34 * q])
        C.flat(m & (C.yy < G), fm['spike'] if lv < 5 else SN, lv if lv < 5 else 4, glow=True)
    for i in range(6): d = ln * (.35 + rng.rand() * .8); p = Q(d, (rng.rand() - .5) * w * 2.8 * d / ln); blade(C, SP, add(p, rot((-2, 1), rng.rand() * 6)), add(p, rot((3, -2), rng.rand() * 6)), 1.3)
def chips(C, fm, x, r, seed, n=7):
    """Ice and snow thrown up where a foot comes down."""
    rng = np.random.RandomState(seed); SN, SP = fm['snow'], fm['spike']; m = np.zeros(C.xx.shape, bool)
    for sg in (-1, 1):
        for i in range(3): q = 6.0 - i * 1.3; m |= C.ell(x + sg * (r * (.7 + i * .42) + rng.rand() * 2), G - 3 - rng.rand() * 3, q * 1.15, q * .8)
    C.paint(m & (C.yy < G) & ~C.op.copy(), SN, steps=[2, 3, 4], mix=.4)
    for i in range(n): a = -math.pi * (.12 + .76 * i / (n - 1)); d = r * (1.0 + rng.rand() * .7); p = (x + math.cos(a) * d * 1.3, G - 4 + math.sin(a) * d * .9); blade(C, SP, p, add(p, (math.cos(a) * 5, math.sin(a) * 5)), 1.6)


def heart_(C, fm, hc, beat, dead, clip):
    HT = fm['heart']; br = 6 + beat * 1.7
    if dead: hm = C.blob([add(hc, p) for p in ((-br, -br * 0.4), (-br * 0.4, -br), (0, -br * 0.5), (br * 0.4, -br), (br, -br * 0.4), (0, br))], 2) & clip; C.flat(hm, HT, 0); return
    C.flat(C.ell(*hc, br + 3 + beat, br + 2 + beat) & clip, HT, 0 + int(beat > 1.0), glow=True)
    if beat > .8:                                                     # veins of red light running out from it through the ice
        for k in range(5): a = .4 + k * 1.257; p = add(hc, (math.cos(a) * (br + 2), math.sin(a) * (br + 1))); q = add(hc, (math.cos(a + .2) * (br + 6 + beat * 6), math.sin(a + .2) * (br + 3 + beat * 4))); C.flat(C.cap(p, q, .5 + (beat - .8) * .6) & clip, HT, 2 + int(beat > 1.2), glow=True)
    hm = C.blob([add(hc, p) for p in ((-br, -br * 0.4), (-br * 0.4, -br), (0, -br * 0.5), (br * 0.4, -br), (br, -br * 0.4), (0, br))], 2)
    C.flat(hm, HT, 2 + int(beat > 0.5) + int(beat > 1.2), glow=True); C.flat(C.ell(hc[0] - 1.5, hc[1] - 2, 2.2, 1.6), HT, 5, glow=True)


def draw(fm, view='side', bx=0.0, by=0.0, rear=0.0, tilt=0.0, gait=None, beat=0.0, hurt=False, nod=0.0, jaw=0.15, spk=1.0, breath=0, feet=None, dead=False, sway=0.0, cover=0.0, dust=0, reach=0.0, paws=None, shiver=0.0):
    """gait: how far through a stride. rear: up on its hind legs. nod: its head lowered (below 0: thrown up). jaw: open. spk: how far the spikes stand out of its
    back. breath: breathing cold (each number another flicker). cover: snow lying over it. feet: where a foot is instead, {0 far fore, 1 far hind, 2 near fore,
    3 near hind: (x, y, how far it hangs)}."""
    C = Canvas(S); IC, DP, SP, SN, HT = fm['ice'], fm['deep'], fm['spike'], fm['snow'], fm['heart']; wv = 6.283 * (gait or 0.0)
    if view != 'side': return draw_front(fm, C, view, gait, beat, by=by, rear=rear, nod=nod, jaw=jaw, spk=spk, breath=breath, paws=paws, sway=sway, hurt=hurt, dust=dust, cover=cover, shiver=shiver)
    if gait is not None: by += 1.6 * math.cos(wv * 2 + .4); tilt += .018 * math.sin(wv * 2); nod += .10 * math.sin(wv * 2 - .5)
    tl = rear * 0.72 + tilt; cx, cy = 62 + bx - rear * 13, 86 + by - rear * 15; g = G - 2
    P = lambda o: add((cx, cy), rot(o, tl)); sh = P((28, 2)); hp = P((-28, 2))
    body = C.ell(cx, cy, 42, 26, -tl) | C.ell(*P((24, -6)), 22, 24, -tl)
    C.body_light(body, flat=0.3, top=0.35)
    base = [(96, g, 0), (36, g, 0), (88, g, 0), (30, g, 0)]; ft = []
    for i in range(4):
        x, y, fd = base[i]; x += bx * .6
        if gait is not None: d, h = step(gait - WALK4[i], 8.5, .66, 8.0); x += d; y -= h; fd = h / 8.0 * .35
        if rear and i % 2 == 0: k = min(1.0, rear * 1.4); q = P((52, 14)) if i == 0 else P((50, 24)); x, y = x + (q[0] - x) * k, y + (q[1] - y) * k; fd = k * .8
        if feet and i in feet: f_ = feet[i]; x, y, fd = f_[0], f_[1], (f_[2] if len(f_) > 2 else 0.0)
        ft.append((x, y, fd))
    pillar(C, fm, add(sh, (5, 2)), ft[0][:2], 9, True, 0, -1, ft[0][2]); pillar(C, fm, add(hp, (4, 2)), ft[1][:2], 10, True, 0, 1, ft[1][2])
    # spikes along its back (behind the body's edge)
    for k, (u, h) in enumerate(((-34, 10), (-24, 16), (-12, 22), (0, 26), (12, 24), (24, 18), (32, 12))):
        h_ = h * spk; b_ = P((u, -22 - abs(u) * 0.05)); j_ = shiver * (2.4 if k % 2 else -2.4); t = P((u - 4 + j_, -22 - h_))
        blade(C, SP, add(b_, (0, 4)), t, 3.4 + h * 0.12 + max(0, spk - 1) * 1.6)
    C.paint(body, IC, steps=[1, 2, 3, 4], mix=0.6, pw=1.1, flat=0.3)
    # the deep blue under the surface, and the heart in it
    deep = C.poly([P(p) for p in ((-18, -6), (-4, -12), (10, -9), (24, -14), (34, -2), (30, 12), (14, 16), (-6, 14), (-20, 6))]) & body
    C.paint(deep, DP, steps=[2, 3, 4], mix=0.5, edge=False, cast=False)
    C.set(deep & ~shift(deep, 1, 0), 5, DP)
    for a_, b_ in ((P((-14, -4)), P((-2, 6))), (P((20, -10)), P((28, 6))), (P((0, 14)), P((16, 10)))): C.set(C.cap(a_, b_, 0.5) & body, 1, IC)      # fractures in the ice
    hc = P((2, 2)); C.set(C.ell(hc[0] - 4, hc[1] + 2, 12, 9) & deep, 1, DP); heart_(C, fm, hc, beat, dead, deep)                                  # the dark of the thing frozen in it
    # the snow crust on its back
    U = (C.xx - cx) * math.cos(tl) - (C.yy - cy) * math.sin(tl); V = (C.xx - cx) * math.sin(tl) + (C.yy - cy) * math.cos(tl)
    crust = body & (V < -18 + cover * 34 + np.sin(U * 0.35) * 2.0)
    C.paint(crust, SN, steps=[2, 3, 4], mix=0.5, edge=False); C.set(crust & ~shift(crust, -1, 0) & body, 1, SN)
    # near legs
    late = ft[2][1] < 112 and not rear                                # a raised forefoot comes in front of its head
    pillar(C, fm, add(hp, (-2, 5)), ft[3][:2], 11, False, 0, 1, ft[3][2])
    if not late: pillar(C, fm, add(sh, (-2, 5)), ft[2][:2], 11, False, 0, -1, ft[2][2])
    if cover > .5:                                                    # a drift lying up against it
        dr = C.blob([(cx - 56, G), (cx - 46, G - 12 * cover), (cx - 20, G - 26 * cover), (cx + 14, G - 30 * cover), (cx + 44, G - 22 * cover), (cx + 66, G - 6), (cx + 72, G)], 2) & (C.yy < G); C.paint(dr, SN, steps=[2, 3, 4], mix=.45)
        if beat > .2: C.flat(C.ell(hc[0], min(G - 12, hc[1] + 4), 7 + beat * 5, 5 + beat * 3) & dr, HT, 1, glow=True); C.flat(C.ell(hc[0], min(G - 12, hc[1] + 4), 3 + beat * 2.4, 2.4 + beat * 1.6) & dr, HT, 3, glow=True)
    # the head, low between its tusks
    hd = P((46 + reach * 9 - abs(nod) * 1.5, 4 + nod * 15)); ha = tl * 0.55 - nod * 0.42 - (.0 if nod > 0 else nod * .25)
    if nod < -.3 or reach > .4: nk = C.limb([P((30, -2)), hd], [17, 13]); C.paint(nk, IC, steps=[1, 2, 3], mix=.4, flat=.3); C.paint(nk & C.limb([P((28, -14)), add(hd, rot((-6, -11), ha))], [6, 4]), SN, steps=[2, 3], mix=.4, edge=False)
    Q = lambda o: add(hd, rot(o, ha)); J = lambda o: Q(add((2, 6), rot((o[0] - 2, o[1] - 6), -jaw * .60)))
    def tusk(far):
        pts = [J((6, 11 + (0 if far else 1))), J((16, 22)), J((27, 15))]; C.paint(C.limb(pts, [3.6, 2.8, 0.9]) & (C.yy < G), SP, steps=[2, 3] if far else [2, 3, 4, 5], mix=0.3)
    tusk(True)
    low = C.poly([J(p) for p in ((-4, 4), (8, 6), (24, 5), (21, 13), (6, 15), (-8, 10))]); C.paint(low, IC, steps=[1, 2, 3], mix=.4, flat=.5)
    if jaw > .1: C.flat(C.poly([Q((2, 4)), Q((24, 4)), lerp(Q((20, 5)), J((20, 7)), .5), J((22, 5)), J((4, 7))]), DP, 0); C.flat(C.ell(*lerp(Q((8, 6)), J((8, 7)), .5), 4 + jaw * 2, 1 + jaw * 3, -ha), DP, 2); [blade(C, TOOTH, J((x, 7)), J((x + .5, 3.0 - jaw * 1.5)), 1.1, glint=False) for x in (13, 18, 22)]
    h = C.poly([Q(p) for p in ((-14, -10), (-2, -16), (12, -14), (24, -6), (26, 4), (18, 8), (4, 9), (-12, 10))])
    C.paint(h, IC, steps=[2, 3, 4, 5], mix=0.5, flat=0.6)
    for x in (11, 15, 19, 23): blade(C, TOOTH, Q((x, 5)), Q((x + 0.5, 9.0 + jaw * 2)), 1.1, glint=False)
    C.paint(h & C.ell(*Q((-2, -10)), 14, 5, -ha), SN, steps=[2, 3, 4], mix=0.5, edge=False)
    eye(C, fm['spike'] if beat < 1.1 else HT, *Q((12, -5)), 3.0, (0.8 if hurt else 1.6 + max(0, beat - .8) * .8) if not dead else .1, ha - 0.25, sock=DP, sock_step=0, socket=1.6, hot=5)
    for b_, t_ in (((-6, -12), (-14, -26)), ((2, -15), (-2, -30)), ((10, -13), (12, -24))): blade(C, SP, Q(b_), Q((t_[0], t_[1] - max(0, spk - 1) * 8)), 3.0)
    tusk(False)
    if late: pillar(C, fm, add(sh, (-2, 5)), ft[2][:2], 11, False, 0, -1, ft[2][2])
    if breath: frost(C, fm, lerp(Q((22, 5)), J((22, 5)), .5), ha - jaw * .30, 30 + 5 * (breath % 2), breath)
    if dust: [chips(C, fm, f_[0], 12, dust + i) for i, f_ in enumerate(ft) if i % 2 == 0 and f_[1] >= g - 1 and (i == 2 or not feet or 2 not in feet)][:1]
    C.op &= C.yy < G; top_light(C, [IC, SN])
    return C.image()


def draw_front(fm, C, view, gait, beat, by=0.0, rear=0.0, nod=0.0, jaw=0.15, spk=1.0, breath=0, paws=None, sway=0.0, hurt=False, dust=0, cover=0.0, shiver=0.0):
    """paws: how high each forefoot is held ((left, right), 0 to 1)."""
    IC, DP, SP, SN, HT = fm['ice'], fm['deep'], fm['spike'], fm['snow'], fm['heart']; back = view == 'back'; wv = 6.283 * (gait or 0.0); cx = 72 + sway * 4
    if gait is not None: cx += 2.6 * math.sin(wv); by += 1.4 * math.cos(wv * 2 + .4); nod += .08 * math.sin(wv * 2)
    by -= rear * 15; pw = paws or (rear, rear)
    body = C.ell(cx, 86 + by, 34, 30 + rear * 3); C.body_light(body, flat=0.3, top=0.35)
    for k, (dx, h) in enumerate(((-18, 14), (-9, 22), (0, 28), (9, 22), (18, 14))): j_ = shiver * (2.4 if k % 2 else -2.4); blade(C, SP, (cx + dx, 64 + by), (cx + dx * 1.3 + j_, 60 + by - h * spk * (1 - rear * .45)), 3.6 + h * 0.1 + max(0, spk - 1) * 1.6)
    def legs(fore):
        for i, sgn in enumerate((-1, 1)):
            far = (not fore) if not back else fore; dx = 22 if far else 20; r = 9 if far else 11; lift = 0.0
            if gait is not None: lift = step(gait - (0.25 if fore else 0.0) - (0.5 if sgn > 0 else 0.0), 8, .66, 9.0)[1]
            y = G - 2 - lift - (3 if far else 0); x = 72 + (cx - 72) * .3 + sgn * (dx + 2); fd = 0.0
            if fore and pw[i]: y -= pw[i] * 46; x += sgn * pw[i] * 7; fd = 0
            pillar(C, fm, (cx + sgn * dx, (102 if not far else 98) + by), (x, y), r, far, 0, sgn, 0.0, 17.2)
            if fore and pw[i] > .3 and not back: pd = C.ell(x, y - 1, r * .95, r * .75); C.paint(pd, IC, steps=[1, 2, 3], mix=.3); [C.paint(C.ell(x + q * r * .5, y - 5 + abs(q) * 1.5, 2.2, 2.0), IC, steps=[3, 4], mix=0) for q in (-1, 0, 1)]      # the sole of it, turned to us
    if not back or rear < .3: legs(back)
    C.paint(body, IC, steps=[1, 2, 3, 4], mix=0.6, pw=1.1, flat=0.3)
    if not back:
        O = lambda x, y: (cx + x, y + by); deep = C.poly([O(-20, 84), O(-8, 76), O(6, 80), O(20, 78), O(22, 96), O(8, 106), O(-12, 104)]) & body
        C.paint(deep, DP, steps=[2, 3, 4], mix=0.5, edge=False, cast=False); heart_(C, fm, (cx, 92 + by), beat, False, deep)
    crust = body & (C.yy < 70 + by + cover * 34 + np.sin(C.xx * 0.35) * 2.0); C.paint(crust, SN, steps=[2, 3, 4], mix=0.5, edge=False)
    if back: C.paint(C.limb([(cx, 100 + by), (cx + 2 + math.sin(wv) * 3, 110 + by), (cx + math.sin(wv - .6) * 5, 118 + by)], [4, 3, 1.4]), IC, steps=[2, 3, 4], mix=.3); C.set(C.cap((cx, 72 + by), (cx + 1, 98 + by), .6) & body, 1, IC)
    legs(not back)
    if not back:
        hx = cx + sway * 5; hy = nod * 17 + by + (rear * 2); H = lambda x, y: (hx + x, y + hy); jy = jaw * 15
        if nod < -.25: C.paint(C.limb([(cx, 84 + by), H(0, 96)], [17, 14]), IC, steps=[1, 2, 3], mix=.4, flat=.3)
        def tusks():
            for sgn in (-1, 1): C.paint(C.limb([H(sgn * 8, 108 + jy * .7), H(sgn * 17, 118 + jy * .7), H(sgn * 13, 129 + jy * .5)], [3.6, 2.8, 0.9]) & (C.yy < G), SP, steps=[2, 3, 4, 5], mix=0.3)
        tusks()
        low = C.poly([H(-11, 106), H(11, 106), H(9, 116 + jy), H(-9, 116 + jy)]); C.paint(low, IC, steps=[1, 2, 3], mix=.4, flat=.5)
        C.flat(C.poly([H(-8, 107), H(8, 107), H(6, 112 + jy), H(-6, 112 + jy)]), DP, 0)
        if jaw > .3: C.flat(C.ell(*H(0, 109 + jy * .5), 4.5, 1 + jy * .28), DP, 3); [blade(C, TOOTH, H(x, 113 + jy), H(x, 108 + jy), 1.2, glint=False) for x in (-4, 0, 4)]
        h = C.poly([H(-15, 88), H(-6, 84), H(6, 84), H(15, 88), H(16, 104), H(9, 110), H(-9, 110), H(-16, 104)])
        C.paint(h, IC, steps=[2, 3, 4, 5], mix=0.5, flat=0.6)
        for x in (-7, -3, 3, 7): blade(C, TOOTH, H(x, 108), H(x, 113 + jaw * 2), 1.3, glint=False)
        C.paint(h & C.ell(*H(0, 88), 15, 5), SN, steps=[2, 3, 4], mix=0.5, edge=False)
        for sgn in (-1, 1): blade(C, SP, H(sgn * 8, 86), H(sgn * 16, 72 - max(0, spk - 1) * 8), 3.0)
        for sgn in (-1, 1): eye(C, SP if beat < 1.1 else HT, *H(sgn * 7, 97), 3.0, .8 if hurt else 1.5 + max(0, beat - .8) * .8, sgn * 0.4, sock=DP, sock_step=0, socket=1.6, hot=5)
        if breath: frost(C, fm, H(0, 110 + jy * .4), -1.571, 24 + 4 * (breath % 2), breath, 13.0)
    if dust: [chips(C, fm, 72 + sgn * 22, 11, dust + i, 5) for i, sgn in enumerate((-1, 1)) if not pw[i]]
    C.op &= C.yy < G; top_light(C, [IC, SN])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0, beat=(0, .6)[(i // 2) % 2]) for i in range(8)]; fr = [D(view=v, gait=i / 4.0, beat=(0, .6)[i % 2]) for v in ('front', 'back') for i in range(4)]; g = G - 2
    return [D(beat=0), D(beat=.9, by=1, nod=.04), side[0], side[2], side[4], side[6],
            D(rear=0.4, beat=.9, nod=-.15, jaw=.3), D(tilt=-.11, by=6, beat=1.0, nod=.35, jaw=.7, feet={2: (100, g), 0: (108, g)}, dust=2), D(tilt=.10, hurt=True, beat=0, nod=-.5, bx=-4, jaw=.4), D(rear=0.72, beat=1.0, nod=-.2, jaw=.5, bx=3, by=3), D(tilt=-.04, by=2, beat=.8, nod=.15),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', rear=.55, beat=1.0, jaw=.4), D(view='front', by=6, nod=.4, jaw=.8, beat=1.0, dust=2), D(view='back', rear=.55), D(view='back', by=6, dust=2)]


if __name__ == '__main__':
    main('boss_tundra', frames, FORMS)
