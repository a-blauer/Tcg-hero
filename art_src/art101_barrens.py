"""1.0: THE OSSUARY WALKER (144 px frames): it collects every bone in the Barrens.

A thing made of the bones it has gathered, walking high on four long stilts of thigh-bone jointed like a spider's legs. Its body is a
great ribcage slung between them, a spine of knuckled vertebrae along its top, bound with chains and rags; its head is the long skull
of some horned beast, violet fire in its sockets. Under the ribcage hangs an iron cage on a chain, packed with skulls, a violet flame
burning among them. To strike it rears its front legs and stamps them down.

Frames (the game's): 0-1 swaying on its stilts, the cage swinging; 2-5 stalking; 6 front legs rising; 9 reared high; 7 the stamp;
10 rising off the stamp; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, ik, blade, eye, seams, top_light, main
from art281_kit import step

S = 144; G = 141.0
FORMS = forms(dict(bone=['ink:1', 'bark_pale:0', 'bark_pale:1', 'salt:1', 'salt:2', 'salt:4'],
                   iron=['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4'],
                   rag=['ink:0', 'cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2', 'cloth_purple:3'],
                   glow=['cloth_purple:0', 'magic_violet:0', 'magic_violet:1', 'magic_violet:2', 'magic_violet:3', 'magic_violet:4']),
              ['', 'Wildmark', 'Dusk', 'Bloom', 'Gilded'], dict(bone='main', rag='dark', glow='glow'))


W4 = (0.75, 0.5, 0.25, 0.0)


def bone_leg(C, fm, hip, foot, far, up=1, claw=0.0):
    BO = fm["bone"]; knee = ik(hip, foot, 37, 43, -up)
    m = C.limb([hip, knee], [3.6, 3.0]) | C.limb([knee, foot], [2.8, 1.6]) | C.limb([lerp(knee, foot, .08), lerp(knee, foot, .4), lerp(knee, foot, .7)], [3.2, 2.7, 1.9])
    m &= (C.yy < G)
    C.paint(m, BO, steps=[1, 2] if far else [1, 2, 3, 4], mix=0.2)
    C.set(C.cap(lerp(knee, foot, .16), lerp(knee, foot, .66), .4) & m, 1, BO)                       # two bones side by side, below the knee
    for p, r in ((hip, 4.6), (knee, 4.4)): C.paint(C.ell(*p, r, r * 0.88), BO, steps=[1, 2] if far else [2, 3, 4], mix=0.2)
    d = math.hypot(foot[0] - knee[0], foot[1] - knee[1]) or 1; u = ((foot[0] - knee[0]) / d, (foot[1] - knee[1]) / d)
    if foot[1] < G - 5 or claw: blade(C, BO, foot, add(foot, (u[0] * 7, u[1] * 7)), 2.0, far=far, glint=False)      # the point it stands on
    else: blade(C, BO, foot, add(foot, (3, 1.5)), 1.4, far=far, glint=False)
    return knee


def skull(C, fm, at, ang, hurt, glow, jaw=0.0, dead=False):
    BO, GL = fm['bone'], fm['glow']; P = lambda o: add(at, rot(o, ang)); J = lambda o: P(add((2, 5), rot((o[0] - 2, o[1] - 5), -jaw * .62)))
    jw = C.poly([J(p) for p in ((2, 6), (26, 5), (24, 9), (6, 10))]) | C.ell(*P((1, 5)), 3, 3)
    if jaw > .1: C.flat(C.poly([P((4, 5)), P((25, 5)), J((25, 6)), J((6, 7))]), R(['ink:0']), 0); C.flat(C.ell(*P((7, 7 + jaw * 2)), 3 + jaw * 2, 1.4 + jaw * 1.4, -ang), GL, 1 + int(jaw > .6), glow=True) if not dead else None
    C.paint(jw, BO, steps=[1, 2, 3], mix=0.3)
    sk = C.poly([P(p) for p in ((-8, -6), (2, -9), (16, -6), (28, -2), (30, 3), (24, 6), (10, 6), (-6, 5))])
    C.paint(sk, BO, steps=[2, 3, 4, 5], mix=0.4, flat=0.4)
    for x in range(8, 26, 3): C.set(C.cap(P((x, 5)), P((x, 7)), 0.5) & sk, 0, BO); C.set(C.cap(J((x, 5)), J((x, 7.4)), 0.5) & jw, 0, BO)      # teeth gaps
    C.set(C.ell(*P((27, 0)), 1.6, 1.4) & sk, 0, BO)
    for sgn, far in ((-1, True), (1, False)):                         # curling horns
        b = P((-2, -6 + (2 if far else 0))); pts = [b, add(b, rot((-10, -8), ang)), add(b, rot((-20, -2), ang)), add(b, rot((-20, 8), ang)), add(b, rot((-13, 10), ang))]
        hm = C.limb(pts, [3.6, 3.2, 2.6, 1.8, 1.0]); C.paint(hm, BO, steps=[1, 2] if far else [2, 3, 4], mix=0.2)
        for i in range(len(pts) - 1): C.set(C.cap(lerp(pts[i], pts[i + 1], 0.5), lerp(pts[i], pts[i + 1], 0.55), 1.6) & hm, 1, BO)
    eye(C, GL if not dead else R(['ink:0'] * 6), *P((10, -2)), 3.0, 0.8 if hurt else 2.0 + max(0.0, glow - .8), -ang, sock=BO, sock_step=0, socket=1.8, hot=5)
    if glow > 1.0 and not dead: q = P((10, -2)); C.flat(C.limb([q, add(q, (-6, -4)), add(q, (-13, -5))], [1.6, 1.1, .4]) & ~C.ell(*q, 3, 2.4), GL, 3, glow=True)      # the light trailing from its eye
    return sk


def cage(C, fm, top, sa, glow, dead=False):
    """It hangs from the ribs by a chain: sa is how far it has swung (forward above 0)."""
    IR, BO, GL = fm['iron'], fm['bone'], fm['glow']; ln_ = 31.0
    cc = (top[0] + math.sin(sa) * ln_, top[1] + math.cos(sa) * ln_); Q = lambda o: add(cc, rot(o, sa * .8))
    if cc[1] > G - 13: cc = (cc[0], G - 13); Q = lambda o: add(cc, rot(o, .22))                      # on the ground: it leans
    n = 6 if cc[1] < G - 14 else 3
    for k in range(n):
        c_ = lerp(top, Q((0, -11)), (k + 0.5) / n)
        ln = (C.ell(*c_, 1.8, 2.4) & ~C.ell(*c_, 0.6, 1.2)) if k % 2 == 0 else C.ell(*c_, 0.9, 2.0)
        C.paint(ln, IR, steps=[2, 3, 4], mix=0.0, edge=False, cast=False)
    inner = C.ell(cc[0], cc[1], 10, 11)
    C.flat(inner, R(['ink:0']), 0)
    if not dead:
        C.flat(C.ell(cc[0], cc[1] + 2, 5 + glow * 3, 6 + glow * 3) & inner, GL, 1 + int(glow > 0.5), glow=True)
        C.flat(C.ell(cc[0], cc[1] + 3, 2 + glow * 2.4, 3 + glow * 2.4) & inner, GL, 4, glow=True)
    for k, o in enumerate(((-4, 6), (4, 7), (0, 3))):                 # skulls packed in it
        s = Q(o); m = C.ell(*s, 3.2, 2.8) & inner; C.paint(m, BO, steps=[2, 3], mix=0.0)
        for ex in (-1.2, 1.2): C.set(C.ell(s[0] + ex, s[1], 0.7, 0.8) & m, 0, BO)
    for k in range(5): x = -8 + k * 4; C.paint(C.cap(Q((x, -10 + abs(k - 2))), Q((x, 10 - abs(k - 2))), 0.7), IR, steps=[2, 3], mix=0.0, edge=False)       # bars
    C.paint(C.ell(*Q((0, -11)), 9, 2.4, -sa * .8), IR, steps=[1, 2, 3], mix=0.0); C.paint(C.ell(*Q((0, 11)), 8, 2, -sa * .8), IR, steps=[1, 2], mix=0.0)


def draw(fm, view='side', bx=0.0, by=0.0, gait=None, run=None, tilt=0.0, hurt=False, glow=0.5, sa=0.0, nod=0.0, jaw=0.0, reach=0.0, feet=None, dead=False, shake=0.0, sway=0.0, loose=0.0, dust=0, splay=0.0):
    """gait: how far through a stride, run: through a scuttle's. feet: where a foot is instead, {0 far fore, 1 far hind, 2 near fore, 3 near hind: (x, y)}. sa: the
    cage's swing. nod: its skull lowered (below 0: raised), jaw: open, reach: its neck put out. loose: its ribs fallen in."""
    C = Canvas(S); BO, IR, RA, GL = fm['bone'], fm['iron'], fm['rag'], fm['glow']; wv = 6.283 * (run if run is not None else (gait or 0.0))
    if view != 'side': return draw_front(fm, C, view, gait, glow, sa, by=by, run=run, feet=feet, nod=nod, jaw=jaw, hurt=hurt, dead=dead, sway=sway, splay=splay, dust=dust)
    if gait is not None: by += 1.6 * math.cos(wv * 2); tilt += .025 * math.sin(wv * 2 + .6); sa += .24 * math.sin(wv - .9); nod += .10 * math.sin(wv * 2 + 1.4)
    if run is not None: by += 17 + 2.4 * math.cos(wv * 2); tilt += .05 * math.sin(wv * 2); sa += -.75 + .22 * math.sin(wv * 2 - 1.0); nod += .25 + .10 * math.sin(wv * 2 + 1.0)
    cx, cy = 60 + bx, 58 + by; P = lambda o: add((cx, cy), rot(o, tilt)); g = G - 2
    C.body_light(C.ell(cx, cy, 30, 16), flat=0.2, top=0.3)
    base = [(102 + splay * 8, g), (20 - splay * 8, g), (112 + splay * 13, g), (12 - splay * 13, g)]; ft = []
    for i in range(4):
        x, y = base[i]
        if gait is not None: d, h = step(gait - W4[i], 11.5, 0.64, 15.0); x += d; y -= h
        if run is not None: d, h = step(run - (0.5, 0.0, 0.0, 0.5)[i] - (0.07 if i < 2 else 0), 19.0, 0.5, 17.0); x += d + (9 if i % 2 == 0 else -7) + bx; y -= h
        if feet and i in feet: x, y = feet[i]
        ft.append((x, y))
    bone_leg(C, fm, P((20, 6)), ft[0], True, -1); bone_leg(C, fm, P((-22, 6)), ft[1], True, 1)
    cage(C, fm, P((0, 12)), sa, glow, dead)
    # the ribcage: ribs curving down from the spine, dark between, rags hanging
    body = C.ell(cx, cy, 30, 15 - loose * 3, -tilt)
    C.flat(body & C.ell(cx, cy + 2, 27, 12 - loose * 3, -tilt), R(['ink:0']), 0)
    if not dead: C.flat(body & C.ell(cx, cy + 3, 14 + glow * 4, 6 + max(0, glow - .8) * 5, -tilt), GL, 0 + int(glow > .9), glow=True)
    for k in range(9):
        u = -26 + k * 6.5; w = loose * (((k * 5) % 3) - 1) * 7; rib = C.limb([P((u, -12)), P((u + 3 + w * .5, -2)), P((u + 1 + w, 10 - loose * 3)), P((u - 2 + w * 1.4, 14 - loose * 3))], [2.0, 2.2, 1.8, 1.2]) & (C.yy < G)
        C.paint(rib, BO, steps=[1, 2, 3, 4], mix=0.4)
    for k in range(10):                                               # the spine: knuckled vertebrae, a spur on each
        u = -32 + k * 7; jr = shake * (2 if k % 2 else -2); v = P((u, -14 - math.sin(k * 0.6) * 1.5 + jr)); vb = C.ell(*v, 3.6, 3.0); C.paint(vb, BO, steps=[2, 3, 4], mix=0.3)
        blade(C, BO, v, add(v, rot((-2, -6 - (k % 3) * 2), tilt)), 1.6)
    tw = math.sin(wv) * 3; tl = C.limb([P((-32, -12)), P((-42 - (4 if run is not None else 0), -6 - tw * .4)), P((-48 - (8 if run is not None else 0), 4 - tw - (8 if run is not None else 0))), P((-46 - (14 if run is not None else 0), 12 - tw * 1.6 - (12 if run is not None else 0)))], [3, 2.4, 1.8, 1]) & (C.yy < G)
    C.paint(tl, BO, steps=[2, 3], mix=0.2)
    for k, (u, ln) in enumerate(((-18, 12), (-6, 18), (8, 14), (18, 10))):  # rags and chains
        top = P((u, 10)); fl = math.sin(wv + k) * 2 - (9 if run is not None else 0) + math.sin(sa) * 3; C.paint(C.poly([add(top, (-3, 0)), add(top, (3, 0)), add(top, (1 + fl, ln - (3 if run is not None else 0)))]) & (C.yy < G), RA, steps=[1, 2, 3], mix=0.0)
    for k in range(6): C.set(C.ell(*lerp(P((-28, -4)), P((24, -6)), k / 5), 1.6, 1.3) & C.op, 1, IR)
    # neck and skull
    nk = [P((26, -8)), P((34 + reach * 4, -14 + nod * 9)), P((40 + reach * 11 - abs(nod) * 2, -10 + nod * 23))]
    if feet and feet.get('skull'): nk = [P((26, -8))]
    C.paint(C.limb(nk + ([nk[0]] if len(nk) < 2 else []), [3.4, 3.2, 3.0]), BO, steps=[2, 3, 4], mix=0.3)
    for p in nk: C.paint(C.ell(*p, 3.4, 3.0), BO, steps=[2, 3, 4], mix=0.3)
    sk_at, sk_a = (add(nk[-1], (4, 2)), -0.2 - nod * .75 + tilt * .4 + (.35 if hurt else 0)) if not (feet and feet.get('skull')) else feet['skull']
    skull(C, fm, sk_at, sk_a, hurt, glow, jaw, dead)
    bone_leg(C, fm, P((18, 10)), ft[2], False, -1); bone_leg(C, fm, P((-20, 10)), ft[3], False, 1)
    if dust:                                                          # the ground broken where a leg went in
        f = max((q for q in ft if q[1] >= g - 1), key=lambda q: q[0]) if dust > 0 else ft[0]; E = R(['ink:0', 'barrens:1', 'barrens:3', 'barrens:5'])
        for i, dx in enumerate((-13, -8, -3, 4, 9, 14)): h = 13 - abs(dx) * .55 + (i * dust) % 4; C.paint(C.tri((f[0] + dx - 2.4, G - 2), (f[0] + dx + 2.4, G - 2), (f[0] + dx * 1.35, G - 2 - h)) & ~C.op.copy(), E, steps=[1, 2, 3], mix=0.0)
        for i in range(5): C.flat(C.ell(f[0] - 16 + i * 8, G - 13 - (i * 5 + dust) % 8, 1.2, 1.0) & ~C.op.copy(), E, 2 + i % 2)
    C.op &= C.yy < G; top_light(C, [BO])
    return C.image()


def draw_front(fm, C, view, gait, glow, sa, by=0.0, run=None, feet=None, nod=0.0, jaw=0.0, hurt=False, dead=False, sway=0.0, splay=0.0, dust=0):
    BO, IR, RA, GL = fm['bone'], fm['iron'], fm['rag'], fm['glow']; cx = 72.0 + sway * 4; back = view == 'back'; wv = 6.283 * (run if run is not None else (gait or 0.0))
    if gait is not None: by += 1.6 * math.cos(wv * 2); cx += 3.0 * math.sin(wv); sa += .2 * math.sin(wv - .8)
    if run is not None: by += 17 + 2.4 * math.cos(wv * 2); cx += 2.0 * math.sin(wv); sa += .16 * math.sin(wv - .8)
    cy = 58 + by; g = G - 2
    C.body_light(C.ell(cx, cy, 24, 18), flat=0.2, top=0.3); ends = []
    for far, dx, fx in ((True, 10, 34), (False, 14, 52)):
        for i, sgn in enumerate((-1, 1)):
            x, y = 72 + sgn * (fx + splay * (6 if far else 12)), g - (3 if far else 0)
            if gait is not None: _, h = step(gait - W4[i * 2 + int(far)], 10, .64, 15); y -= h; x -= sgn * h * .3
            if run is not None: _, h = step(run - (.5 if (i == 1) != far else 0.0), 10, .5, 17); y -= h; x += sgn * (8 - h * .4)
            if feet and (i + (2 if far else 0)) in feet: q = feet[i + (2 if far else 0)]; x, y = 72 + q[0], q[1]
            bone_leg(C, fm, (cx + sgn * dx, cy + 8), (x, y), far, 1 if sgn < 0 else -1); ends.append((x, y))
    cage(C, fm, (cx, cy + 12), sa, glow, dead)
    body = C.ell(cx, cy, 22, 16)
    C.flat(body & C.ell(cx, cy + 2, 19, 13), R(['ink:0']), 0)
    if not dead: C.flat(C.ell(cx, cy + 3, 9 + glow * 3, 6) & body, GL, 0 + int(glow > .9), glow=True)
    for k in range(6):
        y = cy - 10 + k * 4.5
        C.paint((C.cap((cx - 2, y - 2), (cx - 20, y + 4), 1.6) | C.cap((cx + 2, y - 2), (cx + 20, y + 4), 1.6)) & C.ell(cx, cy, 23, 17), BO, steps=[1, 2, 3, 4], mix=0.4)
    C.paint(C.cap((cx, cy - 14), (cx, cy + 14), 2.4), BO, steps=[2, 3, 4], mix=0.3)
    for k in range(4):
        top = (cx - 15 + k * 10, cy + 12); C.paint(C.poly([add(top, (-3, 0)), add(top, (3, 0)), add(top, (1 + math.sin(wv + k) * 2, 12 + (k % 2) * 5))]) & (C.yy < G), RA, steps=[1, 2, 3], mix=0.0)
    if not back:
        hc = (cx + math.sin(wv) * (1.5 if (gait is not None or run is not None) else 0), cy - 18 + nod * 26)
        for sgn in (-1, 1):
            pts = [(hc[0] + sgn * 6, hc[1] - 4), (hc[0] + sgn * 16, hc[1] - 12), (hc[0] + sgn * 26, hc[1] - 8), (hc[0] + sgn * 26, hc[1] + 2), (hc[0] + sgn * 19, hc[1] + 4)]
            C.paint(C.limb(pts, [3.6, 3.2, 2.6, 1.8, 1.0]), BO, steps=[2, 3, 4], mix=0.2)
        if jaw > .1:
            jy = jaw * 9; jw = C.poly([(hc[0] - 6, hc[1] + 9), (hc[0] + 6, hc[1] + 9), (hc[0] + 5, hc[1] + 20 + jy), (hc[0] - 5, hc[1] + 20 + jy)]); C.flat(jw, R(['ink:0']), 0); C.flat(C.ell(hc[0], hc[1] + 18 + jy * .4, 3, 1 + jaw * 3), GL, 2, glow=True)
            C.paint(C.poly([(hc[0] - 6, hc[1] + 17 + jy), (hc[0] + 6, hc[1] + 17 + jy), (hc[0] + 4, hc[1] + 23 + jy), (hc[0] - 4, hc[1] + 23 + jy)]), BO, steps=[1, 2, 3], mix=.3)
        sk = C.poly([(hc[0] - 9, hc[1] - 6), (hc[0] + 9, hc[1] - 6), (hc[0] + 8, hc[1] + 8), (hc[0] + 4, hc[1] + 20), (hc[0] - 4, hc[1] + 20), (hc[0] - 8, hc[1] + 8)])
        C.paint(sk, BO, steps=[2, 3, 4, 5], mix=0.4, flat=0.4)
        for sgn in (-1, 1): eye(C, GL, hc[0] + sgn * 4, hc[1] + 1, 2.4, .9 if hurt else 2.0 + max(0, glow - .8), sock=BO, sock_step=0, socket=1.6, hot=5)
        for x in range(-3, 4, 2): C.set(C.cap((hc[0] + x, hc[1] + 15), (hc[0] + x, hc[1] + 19), 0.5) & sk, 0, BO)
    else:
        for k in range(6):
            v = (cx, cy - 14 + k * 5.5); C.paint(C.ell(*v, 3.6, 3.0), BO, steps=[2, 3, 4], mix=0.3); blade(C, BO, v, add(v, (0, -7)), 1.6)
        C.paint(C.limb([(cx, cy + 12), (cx + 3 + math.sin(wv) * 3, cy + 20), (cx + 1 + math.sin(wv - .7) * 5, cy + 28)], [2.6, 1.8, .8]) & (C.yy < G), BO, steps=[2, 3], mix=0.2)
        for sgn in (-1, 1): C.paint(C.limb([(cx + sgn * 5, cy - 22 + nod * 18), (cx + sgn * 14, cy - 30 + nod * 18), (cx + sgn * 24, cy - 27 + nod * 18), (cx + sgn * 25, cy - 18 + nod * 18)], [3.2, 3.0, 2.2, 1.0]) & ~C.op.copy(), BO, steps=[1, 2, 3], mix=.2)      # its horns, past its back
    if dust:
        E = R(['ink:0', 'barrens:1', 'barrens:3', 'barrens:5'])
        for f in [q for j, q in enumerate(ends[2:]) if q[1] >= g - 1 and (dust < 5 or j == dust - 5)]:
            for i, dx in enumerate((-9, -4, 4, 9)): C.paint(C.tri((f[0] + dx - 2, G - 2), (f[0] + dx + 2, G - 2), (f[0] + dx * 1.4, G - 11 + abs(dx) * .4)) & ~C.op.copy(), E, steps=[1, 2, 3], mix=0.0)
    C.op &= C.yy < G; top_light(C, [BO])
    return C.image()


def frames(fm):
    """Its own sheet: twenty-five pictures, as every creature's (Creature.STEPS)."""
    D = lambda **k: draw(fm, **k); side = [D(gait=i / 8.0) for i in range(8)]; fr = [D(view=v, gait=i / 4.0) for v in ('front', 'back') for i in range(4)]; g = G - 2
    return [D(), D(by=1.5, glow=.65, sa=.06, nod=.06), side[0], side[2], side[4], side[6],
            D(feet={2: (112, 88)}, tilt=.08, glow=.7, jaw=.2), D(feet={2: (128, g)}, tilt=-.12, by=7, nod=.4, jaw=.8, glow=.9, dust=2, bx=2), D(tilt=.10, hurt=True, nod=-.5, jaw=.5, sa=-.4, by=2), D(feet={2: (118, 56), 0: (110, 74)}, tilt=.24, by=-3, glow=.9, jaw=.4, nod=-.2), D(by=4, nod=.25, sa=.3, glow=.6),
            fr[0], fr[2], fr[4], fr[6], side[1], side[3], side[5], side[7], fr[1], fr[5],
            D(view='front', feet={1: (46, 74)}, glow=.8, jaw=.4), D(view='front', by=8, nod=.4, jaw=1.0, glow=1.0, dust=6), D(view='back', feet={1: (46, 78)}, glow=.8), D(view='back', by=8, nod=.4, glow=1.0, dust=6)]


if __name__ == '__main__':
    main('boss_barrens', frames, FORMS)
