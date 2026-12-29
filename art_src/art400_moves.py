"""1.28.0: what a creature does besides standing, walking and striking, for every kind of body: it catches its breath after a blow (tired), it gathers itself for an attack
that goes off in all directions and lets it go (gather, burst), and it goes down (fall). And how all of its pictures are named and counted.

Each starts from a pose the body has already (idle, hurt) and changes it, so a new creature needs nothing of its own. The whole figure may be turned over (a fall) or drawn a
little smaller and larger (it draws itself in, and swells).
"""
from art400_quads import *
from art400_quads import _smooth
import art400_birds as BI, art400_bugs as BU, art400_walkers as WA, art400_soft as SO

#        name     pictures   how it is played: seconds each, or None: by what it does (how far it has gone, how far the blow has come)
ANIMS = {'idle': 6, 'walk': 8, 'run': 8, 'back': 3, 'hit': 4, 'hurt': 1, 'tired': 4, 'gather': 4, 'burst': 2, 'fall': 4, 'eat': 6}
MORE = ('tired', 'gather', 'burst', 'fall')
def kind(o):
    f = o.get('moves', gait); return {BI.Bird.pose: 'bird', BU.Bug.pose: 'bug', WA.Walker.pose: 'walker', SO.Soft.pose: 'soft'}.get(f, 'quad')
def add(p, **k):
    for a, v in k.items(): p[a] = p.get(a, 0.) + v
    return p


def pose(o, anim, i, n):
    """The pose, how large the figure is drawn just now, how it is turned as a whole, and whether it is to lie on the ground."""
    f = o.get('moves', gait)
    if anim not in MORE:
        p = f(o, anim, i, n); p['i'] = i; return p, 1.0, None, None
    k = _smooth(min(1., (i + 1) / n)); K = kind(o); way = o.get('way', 'hop') if K == 'soft' else ''; u = math.sin(TAU * i / n); size = 1.0; pre = None; down = None
    if anim == 'tired':                                              # its head hangs, its sides heave
        p = f(o, 'idle', 0, 6)
        if K == 'quad': add(p, neck=-24. + 2.5 * u, head=-4., bob=-1.3 + .6 * u, pitch=-1.5, jaw=.55, ear=-22., tlift=-10.)
        elif K == 'walker': h = o.get('hangs', 0.); add(p, lean=17. + 2.5 * u, nod=-11. + 2 * u, bob=-1.5 + .5 * u, jaw=.5); p['arms'] = ((h + 15., 10., 5.), (h + 11., 10., 5.)); p['feet'] = ((1.4, 0, 0), (-1.2, 0, 0))
        elif K == 'bird': add(p, pitch=-9., neck=-22. + 3 * u, head=-4., bob=-.7 + .4 * u, jaw=.5, tuck=-.06 * (1 + u))
        elif K == 'bug': add(p, bob=-1. + .5 * u, head=-9., tail=-14., tuck=.12); p['claw'] = 0.
        elif way == 'hop': add(p, sq=.24 + .06 * u, jaw=.5)
        elif way == 'fly': add(p, bob=-3.4 + .9 * u, pitch=-9., arm=-.25, jaw=.4); p['wing'] = 26. * math.sin(TAU * i / n)
        else: add(p, head=-9. + 2 * u, jaw=.4)
    elif anim == 'gather':                                           # it pulls itself in, low and small, and holds everything tight
        p = f(o, 'idle', 0, 6); size = 1. - .07 * k
        if K == 'quad': add(p, bob=-2.6 * k, neck=-30. * k, head=-24. * k, tlift=-24. * k, ear=-26. * k, arch=1.5 * k); p['feet'] = [(-1.8 * k, 0, 0), (-1.2 * k, 0, 0), (2.0 * k, 0, 0), (1.5 * k, 0, 0)]
        elif K == 'walker': add(p, bob=-2.6 * k, lean=17. * k, nod=-22. * k); h = o.get('hangs', 0.); p['arms'] = tuple((h + (58. - h) * k, 14. + 104. * k, 6. - 16. * k) for _ in (0, 1)); p['feet'] = ((1.0 * k, 0, 0), (-1.0 * k, 0, 0))
        elif K == 'bird': add(p, bob=-1.2 * k, pitch=-7. * k, neck=-34. * k, head=-16. * k); size = 1. - .1 * k
        elif K == 'bug': add(p, bob=-1. * k, head=-10. * k, tail=18. * k); p['tuck'] = .55 * k; p['claw'] = k
        elif way == 'hop': add(p, sq=.42 * k)
        else: size = 1. - .20 * k; add(p, arm=.9 * k, head=-10. * k, rear=.3 * k); p['wing'] = -40. * k if way == 'fly' else p['wing']
    elif anim == 'burst':                                            # and lets go, wide open
        p = f(o, 'idle', 0, 6); k = [1., .6][min(1, i)]; size = 1. + .05 * k
        if K == 'quad': add(p, bob=1.2 * k, pitch=9. * k, neck=24. * k, head=16. * k, jaw=k, tlift=26. * k); p['feet'] = [(2.6 * k, 0, 0), (2.0 * k, 0, 0), (-2.2 * k, 0, 0), (-2.8 * k, 0, 0)]
        elif K == 'walker': add(p, lean=-10. * k, nod=15. * k, jaw=k, bob=.4 * k); p['arms'] = ((66. * k, 12., 14. + 66. * k),) * 2; p['feet'] = ((2.2 * k, 0, 0), (-2.2 * k, 0, 0))
        elif K == 'bird': add(p, pitch=12. * k, neck=14. * k, head=8. * k, jaw=k, fan=k); p['wing'] = (30. * k + 8, 24. * k + 4)
        elif K == 'bug': add(p, head=8. * k, tail=-8. * k, jaw=k); p['claw'] = .2; p['rear'] = .35 * k
        elif way == 'hop': add(p, sq=-.30 * k, jaw=k)
        else: size = 1. + .14 * k; add(p, arm=-.9 * k, jaw=k, head=8. * k); p['wing'] = 52. * k if way == 'fly' else p['wing']
    else:                                                            # it goes down: beasts on their side, whoever walks upright on his back, insects with their legs in the air
        p = f(o, 'hurt', 0, 1); k = [.3, .72, 1.04, 1.][min(3, i)]; down = 0.
        if K == 'quad': add(p, neck=-12. * k, head=-10. * k); p['fwd'] = 0.; p['jaw'] = .4; p['feet'] = [(1.8 * k, 1.2 * k, 0), (3.4 * k, 0, 0), (-1.0 * k, 1.2 * k, 0), (-3.0 * k, 0, 0)]; pre = rot(0, 0, -84. * k)
        elif K == 'walker': p['fwd'] = 0.; p['bob'] = 0.; p['lean'] = -6. * k; p['nod'] = -4.; p['arms'] = ((40. * k, 30., 40. * k + 10), (24. * k, 24., 46. * k + 10)); pre = rot(80. * k)
        elif K == 'bird': p['fwd'] = 0.; p['wing'] = (44. * (1 - k), 20. * (1 - k)) if i < 1 else None; p['tuck'] = 0.; p['air'] = 0.; p['pitch'] = 0.; pre = rot(0, 0, -100. * k)
        elif K == 'bug': p['fwd'] = 0.; p['tuck'] = .5; p['pitch'] = 0.; pre = rot(0, 0, -172. * min(1., k)); down = [3.4, 3.8, .6, 0.][min(3, i)]
        elif way == 'hop': p['fwd'] = 0.; p['sq'] = [.30, .52, .68, .74][min(3, i)]; p['pitch'] = 0.; size = [1., .98, .94, .9][min(3, i)]
        elif way == 'fly': p['fwd'] = 0.; size = [1., .92, .80, .68][min(3, i)]; p['bob'] = 0.; pre = rot(0, 0, -30. * k); down = [o.get('high', 10.) * .55, o.get('high', 10.) * .22, 0., 0.][min(3, i)]
        else: p['fwd'] = 0.; pre = rot(0, 0, -150. * k)
    p['anim'] = anim; p['i'] = i; return p, size, pre, down
