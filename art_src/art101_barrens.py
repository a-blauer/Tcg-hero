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

S = 144; G = 141.0
FORMS = forms(dict(bone=['ink:1', 'bark_pale:0', 'bark_pale:1', 'salt:1', 'salt:2', 'salt:4'],
                   iron=['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4'],
                   rag=['ink:0', 'cloth_purple:0', 'cloth_purple:1', 'cloth_purple:2', 'cloth_purple:3'],
                   glow=['cloth_purple:0', 'magic_violet:0', 'magic_violet:1', 'magic_violet:2', 'magic_violet:3', 'magic_violet:4']),
              ['', 'Wildmark', 'Dusk', 'Bloom', 'Gilded'], dict(bone='main', rag='dark', glow='glow'))


def bone_leg(C, fm, hip, foot, far, up=1):
    BO = fm["bone"]; knee = ik(hip, foot, 36, 42, -up)
    m = C.limb([hip, knee], [3.6, 3.0]) | C.limb([knee, foot], [2.8, 1.6])
    m &= (C.yy < G)
    C.paint(m, BO, steps=[1, 2] if far else [1, 2, 3, 4], mix=0.2)
    for p, r in ((hip, 4.4), (knee, 4.0)): C.paint(C.ell(*p, r, r * 0.85), BO, steps=[1, 2] if far else [2, 3, 4], mix=0.2)
    blade(C, BO, foot, add(foot, (3, 1.5)), 1.4, far=far, glint=False)
    return knee


def skull(C, fm, at, ang, hurt, glow):
    BO, GL = fm['bone'], fm['glow']; P = lambda o: add(at, rot(o, ang))
    sk = C.poly([P(p) for p in ((-8, -6), (2, -9), (16, -6), (28, -2), (30, 3), (24, 6), (10, 6), (-6, 5))])
    C.paint(sk, BO, steps=[2, 3, 4, 5], mix=0.4, flat=0.4)
    jw = C.poly([P(p) for p in ((2, 6), (26, 5), (24, 9), (6, 10))]); C.paint(jw, BO, steps=[1, 2, 3], mix=0.3)
    for x in range(8, 26, 3): C.set(C.cap(P((x, 5)), P((x, 7)), 0.5) & (sk | jw), 0, BO)      # teeth gaps
    C.set(C.ell(*P((27, 0)), 1.6, 1.4) & sk, 0, BO)
    for sgn, far in ((-1, True), (1, False)):                         # curling horns
        b = P((-2, -6 + (2 if far else 0))); pts = [b, add(b, rot((-10, -8), ang)), add(b, rot((-20, -2), ang)), add(b, rot((-20, 8), ang)), add(b, rot((-13, 10), ang))]
        hm = C.limb(pts, [3.6, 3.2, 2.6, 1.8, 1.0]); C.paint(hm, BO, steps=[1, 2] if far else [2, 3, 4], mix=0.2)
        for i in range(len(pts) - 1): C.set(C.cap(lerp(pts[i], pts[i + 1], 0.5), lerp(pts[i], pts[i + 1], 0.55), 1.6) & hm, 1, BO)
    eye(C, GL, *P((10, -2)), 3.0, 0.8 if hurt else 2.0, -ang, sock=BO, sock_step=0, socket=1.8, hot=5)
    return sk


def cage(C, fm, top, swing, glow):
    IR, BO, GL = fm['iron'], fm['bone'], fm['glow']
    cc = (top[0] + swing * 6, top[1] + 30)                            # 1.0.1: a longer chain, links that show, so the cage plainly hangs from the ribs
    for k in range(6):
        c_ = lerp(top, add(cc, (0, -11)), (k + 0.5) / 6)
        ln = (C.ell(*c_, 1.8, 2.4) & ~C.ell(*c_, 0.6, 1.2)) if k % 2 == 0 else C.ell(*c_, 0.9, 2.0)
        C.paint(ln, IR, steps=[2, 3, 4], mix=0.0, edge=False, cast=False)
    inner = C.ell(cc[0], cc[1], 10, 11)
    C.flat(inner, R(['ink:0']), 0)
    C.flat(C.ell(cc[0], cc[1] + 2, 5 + glow * 3, 6 + glow * 3) & inner, GL, 1 + int(glow > 0.5), glow=True)
    C.flat(C.ell(cc[0], cc[1] + 3, 2 + glow * 2, 3 + glow * 2) & inner, GL, 4, glow=True)
    for k, (dx, dy) in enumerate(((-4, 6), (4, 7), (0, 3))):           # skulls packed in it
        s = (cc[0] + dx, cc[1] + dy); m = C.ell(*s, 3.2, 2.8) & inner; C.paint(m, BO, steps=[2, 3], mix=0.0)
        for ex in (-1.2, 1.2): C.set(C.ell(s[0] + ex, s[1], 0.7, 0.8) & m, 0, BO)
    for k in range(5):                                                # bars
        x = cc[0] - 8 + k * 4; C.paint(C.cap((x, cc[1] - 10 + abs(k - 2)), (x, cc[1] + 10 - abs(k - 2)), 0.7), IR, steps=[2, 3], mix=0.0, edge=False)
    C.paint(C.ell(cc[0], cc[1] - 11, 9, 2.4), IR, steps=[1, 2, 3], mix=0.0); C.paint(C.ell(cc[0], cc[1] + 11, 8, 2), IR, steps=[1, 2], mix=0.0)


def draw(fm, view='side', bx=0.0, by=0.0, gait=0.0, rear=0.0, stamp=0.0, hurt=False, glow=0.5, swing=0.0):
    C = Canvas(S); BO, IR, RA, GL = fm['bone'], fm['iron'], fm['rag'], fm['glow']
    if view != 'side': return draw_front(fm, C, view, gait, glow, swing)
    tilt = rear * 0.3 - stamp * 0.12
    cx, cy = 60 + bx, 58 + by - rear * 4 + stamp * 6
    P = lambda o: add((cx, cy), rot(o, tilt))
    C.body_light(C.ell(cx, cy, 30, 16), flat=0.2, top=0.3)
    sw = math.sin(gait) * 7
    # far legs
    fF = (P((22, 8))[0] + 20 - sw - rear * 4, G - 2 - rear * 44 + stamp * 0); hF = (P((-22, 8))[0] - 18 + sw, G - 2)
    bone_leg(C, fm, P((20, 6)), fF if rear < 0.5 else (fF[0], fF[1]), True, -1)
    bone_leg(C, fm, P((-22, 6)), hF, True, 1)
    cage(C, fm, P((0, 12)), swing, glow)
    # the ribcage: ribs curving down from the spine, dark between, rags hanging
    body = C.ell(cx, cy, 30, 15, -tilt)
    C.flat(body & C.ell(cx, cy + 2, 27, 12, -tilt), R(['ink:0']), 0)
    C.flat(body & C.ell(cx, cy + 3, 14 + glow * 4, 6, -tilt), GL, 0, glow=True)
    for k in range(9):
        u = -26 + k * 6.5; rib = C.limb([P((u, -12)), P((u + 3, -2)), P((u + 1, 10)), P((u - 2, 14))], [2.0, 2.2, 1.8, 1.2])
        C.paint(rib, BO, steps=[1, 2, 3, 4], mix=0.4)
    for k in range(10):                                               # the spine: knuckled vertebrae, a spur on each
        u = -32 + k * 7; v = P((u, -14 - math.sin(k * 0.6) * 1.5)); vb = C.ell(*v, 3.6, 3.0); C.paint(vb, BO, steps=[2, 3, 4], mix=0.3)
        blade(C, BO, v, add(v, rot((-2, -6 - (k % 3) * 2), tilt)), 1.6)
    tl = C.limb([P((-32, -12)), P((-42, -6)), P((-48, 4)), P((-46, 12))], [3, 2.4, 1.8, 1])
    C.paint(tl, BO, steps=[2, 3], mix=0.2)
    for k, (u, ln) in enumerate(((-18, 12), (-6, 18), (8, 14), (18, 10))):  # rags and chains
        top = P((u, 10)); C.paint(C.poly([add(top, (-3, 0)), add(top, (3, 0)), add(top, (1 + math.sin(gait + k) * 2, ln))]), RA, steps=[1, 2, 3], mix=0.0)
    for k in range(6): C.set(C.ell(*lerp(P((-28, -4)), P((24, -6)), k / 5), 1.6, 1.3) & C.op, 1, IR)
    # neck and skull
    nk = [P((26, -8)), P((34, -14)), P((40, -10 + stamp * 10 - rear * 6))]
    C.paint(C.limb(nk, [3.4, 3.2, 3.0]), BO, steps=[2, 3, 4], mix=0.3)
    for p in nk: C.paint(C.ell(*p, 3.4, 3.0), BO, steps=[2, 3, 4], mix=0.3)
    skull(C, fm, add(nk[-1], (4, 2)), -0.2 - stamp * 0.6 + rear * 0.4 + (0.4 if hurt else 0), hurt, glow)
    # near legs
    fN = (P((22, 8))[0] + 30 + sw - rear * 10 + stamp * 4, G - 2 - rear * 52)      # 1.0.1: reared, the foreleg is drawn up with its foot tucked back, not held out like a table leg
    hN = (P((-22, 8))[0] - 26 - sw, G - 2)
    bone_leg(C, fm, P((18, 10)), fN, False, -1)
    bone_leg(C, fm, P((-20, 10)), hN, False, 1)
    if stamp > 0.5:
        for dx in (-8, -2, 4, 10):
            C.paint(C.tri((fN[0] + dx - 1.5, G - 3), (fN[0] + dx + 1.5, G - 3), (fN[0] + dx * 1.4, G - 10 - abs(dx) * 0.3)) & ~C.op.copy(), R(['ink:0', 'barrens:1', 'barrens:3', 'barrens:5']), steps=[1, 2, 3], mix=0.0)
    top_light(C, [BO])
    return C.image()


def draw_front(fm, C, view, gait, glow, swing):
    BO, IR, RA, GL = fm['bone'], fm['iron'], fm['rag'], fm['glow']; cx = 72.0; back = view == 'back'; cy = 58
    C.body_light(C.ell(cx, cy, 24, 18), flat=0.2, top=0.3)
    for sgn in (-1, 1):
        for far, dx, fx in ((True, 10, 34), (False, 14, 52)):
            sw = math.sin(gait + (sgn > 0) * 3.1 + far) * 3
            bone_leg(C, fm, (cx + sgn * dx, cy + 8), (cx + sgn * fx + sw, G - 2), far, 1 if sgn < 0 else -1)
    cage(C, fm, (cx, cy + 12), swing, glow)
    body = C.ell(cx, cy, 22, 16)
    C.flat(body & C.ell(cx, cy + 2, 19, 13), R(['ink:0']), 0); C.flat(C.ell(cx, cy + 3, 9 + glow * 3, 6) & body, GL, 0, glow=True)
    for k in range(6):
        y = cy - 10 + k * 4.5
        C.paint((C.cap((cx - 2, y - 2), (cx - 20, y + 4), 1.6) | C.cap((cx + 2, y - 2), (cx + 20, y + 4), 1.6)) & C.ell(cx, cy, 23, 17), BO, steps=[1, 2, 3, 4], mix=0.4)
    C.paint(C.cap((cx, cy - 14), (cx, cy + 14), 2.4), BO, steps=[2, 3, 4], mix=0.3)
    for k in range(4):
        top = (cx - 15 + k * 10, cy + 12); C.paint(C.poly([add(top, (-3, 0)), add(top, (3, 0)), add(top, (1, 12 + (k % 2) * 5))]), RA, steps=[1, 2, 3], mix=0.0)
    if not back:
        hc = (cx, cy - 18)
        for sgn in (-1, 1):
            pts = [(hc[0] + sgn * 6, hc[1] - 4), (hc[0] + sgn * 16, hc[1] - 12), (hc[0] + sgn * 26, hc[1] - 8), (hc[0] + sgn * 26, hc[1] + 2), (hc[0] + sgn * 19, hc[1] + 4)]
            C.paint(C.limb(pts, [3.6, 3.2, 2.6, 1.8, 1.0]), BO, steps=[2, 3, 4], mix=0.2)
        sk = C.poly([(hc[0] - 9, hc[1] - 6), (hc[0] + 9, hc[1] - 6), (hc[0] + 8, hc[1] + 8), (hc[0] + 4, hc[1] + 20), (hc[0] - 4, hc[1] + 20), (hc[0] - 8, hc[1] + 8)])
        C.paint(sk, BO, steps=[2, 3, 4, 5], mix=0.4, flat=0.4)
        for sgn in (-1, 1): eye(C, GL, hc[0] + sgn * 4, hc[1] + 1, 2.4, 2.0, sock=BO, sock_step=0, socket=1.6, hot=5)
        for x in range(-3, 4, 2): C.set(C.cap((hc[0] + x, hc[1] + 15), (hc[0] + x, hc[1] + 19), 0.5) & sk, 0, BO)
    else:
        for k in range(6):
            v = (cx, cy - 14 + k * 5.5); C.paint(C.ell(*v, 3.6, 3.0), BO, steps=[2, 3, 4], mix=0.3); blade(C, BO, v, add(v, (0, -7)), 1.6)
    top_light(C, [BO])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(), D(by=1, swing=0.5, glow=0.6),
            D(gait=0.0, swing=0.6), D(gait=1.57, by=-1, swing=0.2), D(gait=3.14, swing=-0.4), D(gait=4.71, by=-1, swing=-0.1),
            D(rear=0.5, glow=0.7, swing=-0.5),                                                       # 6 front legs rising
            D(stamp=1.0, glow=1.0, swing=0.9, by=4),                                                 # 7 the stamp
            D(hurt=True, glow=0.2, rear=0.2, swing=-0.8),                                            # 8 hurt
            D(rear=1.0, glow=0.9, swing=-0.9),                                                       # 9 reared high
            D(stamp=0.4, glow=0.6, swing=0.5),                                                       # 10 rising
            D(view='front', gait=0), D(view='front', gait=3.1, swing=0.4), D(view='back', gait=0), D(view='back', gait=3.1, swing=0.4)]


if __name__ == '__main__':
    main('boss_barrens', frames, FORMS)
