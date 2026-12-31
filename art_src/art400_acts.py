"""1.28.0: what the bosses do, as poses. data/boss_acts.json says which acts each has, when a fight asks for them and how long they take; here is what each looks like.

An act is a row of poses at moments from 0 (its beginning) to 1 (its end): at(0, ...), at(.3, ...); what is not named goes back to how it stands. Between two of them it moves
smoothly, and a strike is quick because its moments lie close together. The measures are those of the body's own kind (art400_quads.gait, Walker.pose, Bird.pose, Bug.pose, Soft.pose);
for the feet of a beast rf, lf, rh, lh are (forward, up). `spin` turns the whole figure round (degrees), `rise` lifts it, `lie` lays it on its side (0 to 1).
"""
import math
from art400_quads import TAU, _smooth
import art400_moves as MV

FEET = ('rf', 'lf', 'rh', 'lh')
def lerp_(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else (a + (b - a) * k if not isinstance(a, bool) else (b if k > .5 else a))
def play(keys, u, zero):
    """The pose at u: every measure on its own way from the moment before to the moment after. zero: what a measure is when nothing is said of it."""
    out = {}; names = {n for _, k in keys for n in k}
    for n in names:
        z = zero.get(n, (0., 0.) if n in FEET else 0.); P = [(t, k.get(n, z)) for t, k in keys]
        if u <= P[0][0]: out[n] = P[0][1]; continue
        for (t0, a), (t1, b) in zip(P, P[1:]):
            if u <= t1: out[n] = lerp_(a, b, _smooth((u - t0) / max(1e-6, t1 - t0))); break
        else: out[n] = P[-1][1]
    return out
def at(t, **k): return (t, k)


# ==================================================================== on four legs
def scrape(u): k = min(1., u * 4); f = (u * 2.6) % 1.; r = (3.4 - 6.4 * _smooth(min(1, f / .55)), 0.) if f < .55 else (-3.0 + 6.4 * _smooth((f - .55) / .45), 3.4 * math.sin(math.pi * (f - .55) / .45)); return dict(neck=-20. * k, head=-6. * k, bob=-1.2 * k, pitch=-3.5 * k, tlift=16. * k, ear=-16. * k, rf=tuple(v * k for v in r), rh=(-1.2 * k, 0.), lh=(1.2 * k, 0.), jaw=.15 * k)
def heave_(p, u, k=1.): return {**p, 'bob': p.get('bob', 0.) + .5 * k * math.sin(TAU * u), 'neck': p.get('neck', 0.) + 2. * k * math.sin(TAU * u)}
CRY = dict(neck=26., head=24., jaw=1., pitch=4., bob=.4, tlift=14., ear=-22.)
QUAD = {
    'paw': scrape,
    'low': [at(0), at(.5, neck=-26., head=-10., bob=-1.6, pitch=-5., fwd=-1.2, tlift=12., ear=-20.), at(1, neck=-31., head=-12., bob=-2.0, pitch=-6., fwd=-1.8, tlift=14., ear=-24.)],
    'toss': [at(0, neck=-30., head=-12., bob=-2., pitch=-6., fwd=-1.6), at(.26, neck=-14., head=-4., fwd=4.4, pitch=-3., rf=(3.2, 0.), lh=(-2.6, 0.)), at(.5, neck=26., head=20., fwd=5.0, pitch=7., bob=1., jaw=.5, rf=(3.0, .6), lf=(1.6, 0.), lh=(-2.8, 0.), rh=(-1.8, 0.)), at(1)],
    'rear': [at(0), at(.3, bob=-1.8, neck=-12., pitch=-3.), at(1, pitch=30., bob=4.6, neck=8., head=4., jaw=.5, fwd=-3.4, rf=(4.0, 13.5), lf=(2.6, 11.0), rh=(1.6, 0.), lh=(-.8, 0.), tlift=-14., ear=-20.)],
    'stamp': [at(0, pitch=30., bob=4.6, neck=8., head=4., fwd=-3.4, rf=(4.0, 13.5), lf=(2.6, 11.0), rh=(1.6, 0.), lh=(-.8, 0.)), at(.2, pitch=-6., bob=-3.2, neck=-14., head=-6., fwd=2.2, rf=(2.6, 0.), lf=(1.6, 0.), rh=(-1.6, 0.), lh=(-2.4, 0.), jaw=.8), at(.45, pitch=-5., bob=-2.6, neck=-10., fwd=1.8, rf=(2.6, 0.), lf=(1.6, 0.), rh=(-1.6, 0.), lh=(-2.4, 0.), jaw=.5), at(1)],
    'call': [at(0), at(.25, neck=-10., head=-6., bob=-1.0, jaw=.1), at(.6, **CRY), at(1, **{**CRY, 'neck': 30., 'head': 28.})],
    'bellow': lambda u: {**CRY, 'jaw': .82 + .18 * math.sin(TAU * u * 2), 'head': 24. + 4. * math.sin(TAU * u), 'neck': 24. + 2. * math.sin(TAU * u + 1), 'bob': .3 * math.sin(TAU * u * 2)},
    'crouch': [at(0), at(1, bob=-3.4, neck=-16., head=8., pitch=-2., fwd=-2.2, tlift=10., ear=-24., jaw=.25, rf=(1.6, 0.), lf=(.6, 0.), rh=(1.6, 0.), lh=(.4, 0.))],
    'bite': [at(0, bob=-3.4, neck=-16., head=8., fwd=-2.2, jaw=.4), at(.25, bob=-.8, neck=2., head=10., fwd=5.6, jaw=1., rf=(4.4, 1.), lf=(3.0, 0.), rh=(-2.6, 0.), lh=(-3.2, 0.)), at(.45, bob=-1.2, neck=-12., head=-8., fwd=6.0, jaw=0., rf=(4.4, 0.), lf=(3.0, 0.), rh=(-2.6, 0.), lh=(-3.2, 0.)), at(1)],
    'bunch': [at(0), at(1, bob=-2.0, neck=-18., head=-8., pitch=-7., fwd=1.0, yaw=24., rf=(.6, 0.), lf=(-.4, 0.), rh=(3.4, 0.), lh=(2.6, 0.), tlift=20., ear=-24.)],
    'kick': [at(0, bob=-2.0, neck=-18., head=-8., pitch=-7., yaw=24., rh=(3.4, 0.), lh=(2.6, 0.)), at(.3, bob=2.6, pitch=-22., neck=-14., fwd=2.4, yaw=14., rh=(-9.5, 9.), lh=(-8.0, 7.5), rf=(-1.4, 0.), lf=(-2.2, 0.), tlift=40.), at(.55, bob=2.0, pitch=-18., neck=-10., fwd=2.0, rh=(-8.0, 7.), lh=(-7.0, 6.), rf=(-1.4, 0.), lf=(-2.2, 0.), tlift=30.), at(1)],
    'root': [at(0), at(.6, neck=-42., head=-8., bob=-2.4, pitch=-8., fwd=-.6), at(1, neck=-46., head=-14., bob=-2.8, pitch=-9., fwd=.8, jaw=.2)],
    'fling': [at(0, neck=-46., head=-14., bob=-2.8, pitch=-9.), at(.24, neck=-30., head=0., fwd=3., pitch=-4., rf=(2.6, 0.)), at(.45, neck=30., head=26., fwd=2.0, pitch=9., bob=1.4, jaw=.6, rf=(2.6, 1.5)), at(1)],
    'wake': [at(0, lie=.55, neck=-20., head=-10., bob=-9., rf=(4., 0.), lf=(4., 0.), rh=(4., 0.), lh=(4., 0.), shut=True), at(.25, bob=-8., neck=-16., head=-6., rf=(3., 0.), lf=(3., 0.), rh=(3., 0.), lh=(3., 0.)), at(.5, bob=-3., pitch=9., neck=-6., rf=(1.5, 0.), rh=(2., 0.)), at(.62, bob=.4, neck=-10., head=-6.), at(.8, **CRY), at(.94, **{**CRY, 'neck': 30.}), at(1, neck=8., head=6., jaw=.3)],
    'hop': [at(0, bob=-3.4, neck=-10., pitch=3., rf=(1.4, 0.), lf=(.4, 0.), rh=(3., 0.), lh=(2., 0.)), at(.18, pitch=14., bob=2., neck=6., rf=(6., 6.), lf=(5., 5.), rh=(-4.4, 0.), lh=(-5.4, 0.)), at(.5, pitch=2., bob=2.6, neck=0., arch=.6, rf=(6.5, 5.), lf=(5.5, 4.4), rh=(-6., 4.6), lh=(-7., 4.)), at(.82, pitch=-10., bob=1.4, neck=8., rf=(4., 2.), lf=(3., 1.), rh=(2., 6.), lh=(1., 5.)), at(1, pitch=-4., bob=-2., rf=(2.4, 0.), lf=(1.4, 0.), rh=(2., 0.), lh=(1., 0.))],
    'bound': [at(0, bob=-4.6, neck=-16., head=-4., pitch=-3., rf=(3., 0.), lf=(2., 0.), rh=(-1., 0.), lh=(-2., 0.), jaw=.5), at(.45, bob=-3.0, neck=-10., rf=(2., 0.), lf=(1., 0.)), at(1)],
    'daze': lambda u: dict(neck=-22. + 7. * math.sin(TAU * u), head=-4. + 9. * math.cos(TAU * u), yaw=26. * math.sin(TAU * u), bob=-1.8 + .7 * math.sin(TAU * u * 2), pitch=1.6 * math.sin(TAU * u), jaw=.45, shut=True, tlift=-18., ear=-26., rf=(2.4, 0.), lf=(-1.4, 0.), rh=(-1.6, 0.), lh=(1.8, 0.)),
    'spent': lambda u: heave_(dict(neck=-28., head=-4., bob=-2.0, pitch=-2., jaw=.6, ear=-24., tlift=-14., rf=(1.8, 0.), lf=(-.6, 0.), rh=(-1.4, 0.), lh=(1.2, 0.)), u, 1.4),
    'fall': [at(0, neck=14., head=18., jaw=.8, bob=-1., shut=True), at(.25, bob=-4., neck=-6., head=4., pitch=-7., jaw=.7, rf=(2.6, 0.), lf=(1., 0.), shut=True), at(.6, lie=.62, bob=-5., neck=-14., jaw=.6, shut=True, rf=(3., 0.), rh=(-1., 0.)), at(.82, lie=1.05, neck=-14., head=-10., jaw=.4, shut=True, rf=(3., 1.), rh=(-1., 1.), lf=(4., 0.), lh=(-3., 0.)), at(1, lie=1., neck=-12., head=-10., jaw=.3, shut=True, rf=(3., .6), rh=(-1., .6), lf=(4., 0.), lh=(-3., 0.))],
}
QUAD.update({'level': QUAD['low'], 'hook_w': QUAD['low'], 'hook': QUAD['toss'], 'laugh': QUAD['call'], 'cackle': QUAD['bellow'], 'howl': QUAD['call'], 'wail': QUAD['bellow'], 'snap': QUAD['bite'], 'rear_up': QUAD['rear'], 'crash': QUAD['stamp'], 'roar': QUAD['call'],
    'dig': lambda u: {**scrape(u * 1.15), 'neck': -34., 'head': -10., 'bob': -2.4}, 'inhale': [at(0), at(1, neck=20., head=2., jaw=.5, pitch=6., bob=1.0, fwd=-2.4, ear=-18.)]})

REAR = dict(pitch=30., bob=4.6, neck=8., head=4., fwd=-3.4, rf=(4.0, 13.5), lf=(2.6, 11.0), rh=(1.6, 0.), lh=(-.8, 0.))
QUAD.update({
    # a shell to go into
    'draw_in': [at(0), at(1, neck=10., head=6., fwd=-2.0, bob=-1.0, reach=-5.0, jaw=.5, rh=(1.4, 0.), lh=(.8, 0.))],
    'settle': [at(0), at(1, bob=-3.6, neck=-10., reach=-3.4, head=4., tuck=.5)],
    'shut': [at(0), at(.5, bob=-3., reach=-5., neck=-6.), at(1, bob=-5.4, reach=-9., neck=-10., tuck=1.)],
    'roll': lambda u: dict(bob=-5.4, reach=-9., neck=-10., tuck=1., spin=360. * u),
    'suck': lambda u: dict(neck=-6. + 2. * math.sin(TAU * u), head=12., jaw=.9 + .1 * math.sin(TAU * u * 2), reach=2., bob=-1.4 + .4 * math.sin(TAU * u), rf=(2., 0.), lf=(1.4, 0.)),
    'cock': [at(0), at(1, spin=-38., tail=-2.0, bob=-1.0, neck=4., tlift=10.)],
    'lash': [at(0, spin=-38., tail=-2.0), at(.62, spin=290., tail=2.6, bob=-.6), at(.8, spin=352., tail=1.0), at(1, spin=360.)],
    # claws, fists and feet
    'lift_leg': [at(0), at(1, rf=(5.0, 9.5), bob=1.0, pitch=8., fwd=-1.6, neck=6., head=2., rh=(1., 0.), lh=(-1., 0.))],
    'raise_paw': [at(0), at(1, rf=(4.4, 12.5), bob=1.8, pitch=13., fwd=-2.0, neck=10., head=6., jaw=.4, lf=(1., 0.), rh=(1.6, 0.), lh=(-1., 0.))],
    'slam': [at(0, rf=(4.4, 12.5), bob=1.8, pitch=13., fwd=-2.0, neck=10., head=6.), at(.25, rf=(6.0, 0.), bob=-2.4, pitch=-6., fwd=2.6, neck=-12., jaw=.8, lf=(1., 0.), rh=(-1.6, 0.), lh=(-2.4, 0.)), at(.55, rf=(6.0, 0.), bob=-2.0, pitch=-5., fwd=2.4, neck=-10., jaw=.5), at(1)],
    'rake': [at(0, rf=(3.0, 11.0), pitch=14., bob=1.6, fwd=-2., neck=8.), at(.28, rf=(9.5, 6.0), pitch=2., fwd=3.4, neck=-6., jaw=.8, rh=(-2., 0.)), at(.55, rf=(5.0, .4), pitch=-5., fwd=3.6, bob=-1.4, neck=-10., jaw=.5, rh=(-2., 0.)), at(1)],
    'gape': [at(0), at(1, neck=16., head=16., jaw=1., fwd=-2.6, pitch=5., bob=-.6)],
    'bristle': [at(0), at(1, arch=2.6, bob=.6, neck=-20., head=-10., pitch=-2., rf=(-1.4, 0.), lf=(-1.8, 0.), rh=(2.0, 0.), lh=(1.6, 0.), ear=-24.)],
    'gore': [at(0, arch=2.6, neck=-20., head=-10., bob=.6), at(.3, fwd=6.2, neck=-8., head=-12., pitch=-3., rf=(4.6, 0.), lf=(3.4, 0.), rh=(-3., 0.), lh=(-3.6, 0.), jaw=.6), at(.55, fwd=5.6, neck=22., head=18., pitch=6., jaw=.8, rf=(4., 0.), lf=(3., 0.), rh=(-3., 0.), lh=(-3.4, 0.)), at(1)],
    'shake': lambda u: dict(yaw=20. * math.sin(TAU * u), sway=1.3 * math.sin(TAU * u), neck=-10. + 3. * math.sin(TAU * u * 2), bob=.5 * math.sin(TAU * u * 2), rolls=7. * math.sin(TAU * u + .6)),
    'burst': [at(0, bob=-1.6, neck=-14., pitch=-4.), at(.3, pitch=14., bob=2.2, neck=26., head=22., jaw=1., rf=(2.4, 2.0), lf=(1.6, 1.4), lh=(-1.6, 0.), rh=(-1., 0.), tlift=24.), at(.6, pitch=10., bob=1.6, neck=22., head=18., jaw=.8, tlift=18.), at(1)],
    'fire': lambda u: dict(neck=-8. + 3. * math.sin(TAU * u), head=6. + 3. * math.cos(TAU * u), jaw=1., fwd=1.6, bob=-.8 + .3 * math.sin(TAU * u * 2), pitch=-2., rf=(2., 0.), lh=(-2., 0.), wings=.35),
    'gust': lambda u: dict(wings=1., beat=math.sin(TAU * u), pitch=16., bob=2.4 - .8 * math.sin(TAU * u), neck=8., head=6., jaw=.6, fwd=-1.6, rf=(3., 5.6), lf=(2., 4.6), rh=(1.4, 0.), lh=(-.6, 0.)),
    'stab': [at(0, rf=(6.0, 17.0), pitch=7., bob=1., fwd=-1.4), at(.3, rf=(12.0, 0.), pitch=-7., bob=-2.4, fwd=2.6, neck=-10.), at(.6, rf=(12.0, 0.), pitch=-6., bob=-2.0, fwd=2.4, neck=-8.), at(1)],
    'stab2': [at(0, lf=(6.0, 17.0), pitch=7., bob=1., fwd=-1.4), at(.3, lf=(12.0, 0.), pitch=-7., bob=-2.4, fwd=2.6, neck=-10.), at(.6, lf=(12.0, 0.), pitch=-6., bob=-2.0, fwd=2.4, neck=-8.), at(1)],
    'lift': [at(0), at(1, rf=(6.0, 17.0), pitch=7., bob=1., fwd=-1.4, neck=8., head=4.)],
    'swing': [at(0), at(.35, cage=-34., bob=-.6), at(.7, cage=40., bob=.4), at(1, cage=-58., neck=10., bob=-.4)],
    'toll': lambda u: dict(cage=58. * math.cos(TAU * u), sway=1.0 * math.sin(TAU * u), neck=6. + 4. * math.sin(TAU * u * 2), jaw=.5),
    # in the air (the fight carries it there; this is how it looks)
    'spring': [at(0, bob=-4., pitch=6., neck=-6., wings=1., beat=1.), at(1, bob=1., pitch=30., neck=14., head=8., jaw=.4, wings=1., beat=-1., rf=(5., 8.), lf=(4., 7.), rh=(-4., 0.), lh=(-5., 0.))],
    'drop': [at(0, pitch=-16., wings=1., beat=.9, neck=16., head=10., jaw=.8, rf=(6., 5.), lf=(5., 4.), rh=(-2., 6.), lh=(-3., 5.)), at(1, pitch=-18., wings=1., beat=.8, neck=16., head=10., jaw=.8, rf=(6., 5.), lf=(5., 4.), rh=(-2., 6.), lh=(-3., 5.))],
    'splat': [at(0, bob=-5.6, neck=-18., pitch=-3., wings=1., beat=-.6, jaw=.7, rf=(3.6, 0.), lf=(2.6, 0.), rh=(-1.6, 0.), lh=(-2.6, 0.)), at(.5, bob=-3.6, neck=-10., wings=.6, rf=(2.4, 0.), rh=(-1., 0.)), at(1)],
    # somebody in the saddle: his arms are his own (art400_great.sentinel reads `lance` and `shield`)
    'aloft': [at(0), at(.4, lance=-20., bob=-.6), at(1, lance=96., neck=8., head=2., pitch=4., bob=.6, rf=(1.4, 2.4))],
    'point': [at(0, lance=96.), at(.3, lance=-8., thrust=4.0, neck=-6., fwd=1.4), at(.6, lance=-4., thrust=3.4), at(1)],
    'level': [at(0), at(1, lance=-6., thrust=-2.6, neck=-10., head=-4., bob=-1.0, fwd=-1.2, ear=-20.)],
})
QUAD.update({'frost': QUAD['fire'], 'stomp': QUAD['stamp']})


# ==================================================================== on two legs: ra, la are the arms (forward, bent, out), rl, ll the feet (forward, up, how far through the step)
def _s(u, k=1, a=0.): return math.sin(TAU * (u * k + a))
UPR = dict(ra=(166., 26., 20.), la=(166., 26., 20.)); WIDE = dict(ra=(14., 42., 52.), la=(14., 42., 52.)); STRIDE = dict(rl=(3.6, 0., 0.), ll=(-3.0, 0., 0.))
W_CRY = dict(lean=-13., nod=20., jaw=1., bob=.6, **WIDE)
WALKER = {
    'heave': [at(0), at(.3, bob=-1.6, lean=5., ra=(20., 50., 20.), la=(20., 50., 20.)), at(1, lean=-15., bob=.9, nod=10., jaw=.5, fwd=-1.6, **UPR)],
    'pound': [at(0, lean=-15., bob=.9, nod=10., fwd=-1.6, **UPR), at(.24, lean=27., fwd=3.6, bob=-3.0, nod=-8., jaw=.9, ra=(58., 6., 12.), la=(58., 6., 12.), **STRIDE), at(.62, lean=25., fwd=3.4, bob=-2.8, nod=-8., jaw=.6, ra=(56., 8., 12.), la=(56., 8., 12.), **STRIDE), at(1)],
    'draw_arm': [at(0), at(1, twist=-36., lean=-8., fwd=-1.8, nod=6., jaw=.3, ra=(-54., 74., 24.), la=(44., 40., 14.), rl=(-2.6, 0., 0.), ll=(2.0, 0., 0.))],
    'punch': [at(0, twist=-36., lean=-8., fwd=-1.8, ra=(-54., 74., 24.), la=(44., 40., 14.), rl=(-2.6, 0., 0.), ll=(2.0, 0., 0.)), at(.28, twist=32., lean=16., fwd=5.0, bob=-1.2, nod=-6., jaw=.8, ra=(94., 4., 4.), la=(-34., 40., 14.), rl=(4.4, 0., 0.), ll=(-3.6, 0., 0.)), at(.6, twist=30., lean=15., fwd=4.8, bob=-1.1, jaw=.5, ra=(92., 6., 4.), la=(-30., 40., 14.), rl=(4.4, 0., 0.), ll=(-3.6, 0., 0.)), at(1)],
    'sweep': [at(0, twist=-36., lean=-8., ra=(-30., 40., 56.), la=(30., 40., 14.)), at(.34, twist=34., lean=13., fwd=2.4, jaw=.8, ra=(84., 8., -12.), la=(-20., 40., 20.), **STRIDE), at(.6, twist=42., lean=12., fwd=2.2, jaw=.5, ra=(80., 14., -20.), la=(-20., 40., 20.), **STRIDE), at(1)],
    'scoop': [at(0), at(.5, lean=32., bob=-3.6, nod=-14., fwd=1.6, ra=(46., 14., 4.), la=(46., 14., 4.)), at(1, lean=-6., twist=-16., bob=-.6, nod=4., ra=(146., 54., 18.), la=(60., 60., 14.), rl=(-2.0, 0., 0.), ll=(1.6, 0., 0.))],
    'throw': [at(0, lean=-6., twist=-16., ra=(146., 54., 18.), la=(60., 60., 14.), rl=(-2.0, 0., 0.), ll=(1.6, 0., 0.)), at(.34, lean=17., twist=28., fwd=3.6, bob=-1., jaw=.7, ra=(82., 6., 6.), la=(-30., 40., 14.), **STRIDE), at(.62, lean=18., twist=26., fwd=3.4, bob=-1., ra=(56., 10., 4.), la=(-26., 40., 14.), **STRIDE), at(1)],
    'rear': [at(0), at(.35, bob=-1.6, lean=6.), at(1, lean=-21., bob=2.4, nod=14., jaw=.9, ra=(150., 40., 44.), la=(150., 40., 44.))],
    'bellow': lambda u: {**W_CRY, 'jaw': .84 + .16 * _s(u, 2), 'nod': 20. + 4. * _s(u), 'twist': 6. * _s(u), 'bob': .5 + .4 * _s(u, 2)},
    'roar': [at(0), at(.32, lean=13., bob=-1.8, nod=-10., ra=(30., 60., 16.), la=(30., 60., 16.)), at(.62, **W_CRY), at(1, **{**W_CRY, 'nod': 24.})],
    'beat': lambda u: dict(lean=-9., nod=12. + 4. * _s(u, 2), jaw=.7 + .3 * _s(u, 2), bob=.4 * _s(u, 2), ra=(44. + 22. * _s(u), 112. + 12. * _s(u), 12.), la=(44. - 22. * _s(u), 112. - 12. * _s(u), 12.)),
    'stamp_w': [at(0), at(1, lean=-7., bob=.7, twist=12., nod=6., jaw=.4, rl=(2.6, 6.6, .5), ra=(-14., 34., 30.), la=(36., 34., 30.))],
    'stomp': [at(0, lean=-7., bob=.7, twist=12., rl=(2.6, 6.6, .5), ra=(-14., 34., 30.), la=(36., 34., 30.)), at(.28, lean=13., bob=-2.8, twist=-6., nod=-8., jaw=.8, rl=(3.4, 0., 0.), ll=(-1.8, 0., 0.), ra=(34., 30., 34.), la=(-14., 34., 34.)), at(.6, lean=11., bob=-2.4, nod=-6., jaw=.5, rl=(3.4, 0., 0.), ll=(-1.8, 0., 0.), ra=(30., 30., 30.), la=(-10., 34., 30.)), at(1)],
    'shake': lambda u: dict(twist=26. * _s(u, 2), sway=1.4 * _s(u, 2, .1), nod=-8. + 6. * _s(u, 4), bob=.4 * _s(u, 4), ra=(20., 30., 34. + 14. * _s(u, 2)), la=(20., 30., 34. - 14. * _s(u, 2)), jaw=.5),
    'vent': [at(0), at(1, lean=14., bob=-3.0, nod=-14., jaw=.2, ra=(24., 84., 30.), la=(24., 84., 30.))],
    'blow': [at(0, lean=14., bob=-3.0, nod=-14., ra=(24., 84., 30.), la=(24., 84., 30.)), at(.26, lean=-17., bob=1.4, nod=20., jaw=1., ra=(-16., 26., 62.), la=(-16., 26., 62.)), at(.62, lean=-14., bob=1.0, nod=16., jaw=.8, ra=(-10., 28., 56.), la=(-10., 28., 56.)), at(1)],
    'hop': [at(0, bob=-3.4, lean=16., ra=(-34., 24., 14.), la=(-34., 24., 14.)), at(.18, bob=2.0, lean=4., rl=(-2.4, 0., .4), ll=(-3.4, 0., .4), ra=(70., 34., 20.), la=(70., 34., 20.), jaw=.4), at(.5, bob=1.4, lean=2., rl=(1.6, 4.2, .6), ll=(.6, 3.6, .6), ra=(118., 40., 30.), la=(118., 40., 30.), jaw=.5), at(.84, bob=.6, lean=-3., rl=(3.0, 1.6, .2), ll=(2.0, 1.4, .2), ra=(130., 36., 26.), la=(130., 36., 26.)), at(1, bob=-2.4, lean=14., ra=(54., 10., 20.), la=(54., 10., 20.), rl=(2.4, 0., 0.), ll=(-1.4, 0., 0.))],
    'bound': [at(0, bob=-4.4, lean=22., nod=-10., jaw=.7, ra=(46., 6., 26.), la=(46., 6., 26.), rl=(2.8, 0., 0.), ll=(-1.8, 0., 0.)), at(.45, bob=-3.0, lean=15., nod=-6., ra=(36., 14., 20.), la=(36., 14., 20.), rl=(2.4, 0., 0.), ll=(-1.4, 0., 0.)), at(1)],
    'wake': [at(0, bob=-5.6, lean=36., nod=-22., shut=True, ra=(34., 6., 6.), la=(34., 6., 6.), rl=(1.2, 0., 0.), ll=(-1., 0., 0.)), at(.24, bob=-5.2, lean=33., nod=-16., ra=(34., 6., 6.), la=(34., 6., 6.)), at(.5, bob=-1.2, lean=6., ra=(20., 40., 16.), la=(20., 40., 16.)), at(.68, **W_CRY), at(.9, **{**W_CRY, 'nod': 25.}), at(1, lean=-2., nod=4., jaw=.3)],
    'daze': lambda u: dict(sway=1.6 * _s(u), twist=12. * _s(u, 1, .1), lean=12. + 5. * math.cos(TAU * u), nod=-14. + 7. * _s(u, 1, .2), yaw=22. * _s(u), bob=-1.8 + .5 * _s(u, 2), jaw=.4, shut=True, ra=(18. + 7. * _s(u), 10., 8.), la=(18. - 7. * _s(u), 10., 8.), rl=(1.8, 0., 0.), ll=(-1.4, 0., 0.)),
    'spent': lambda u: dict(lean=25. + 2.4 * _s(u), bob=-2.6 + .6 * _s(u), nod=-18. + 4. * _s(u), jaw=.6, ra=(36., 6., 8.), la=(40., 6., 8.), rl=(1.8, 0., 0.), ll=(-1.6, 0., 0.)),
    'fall': [at(0, lean=-14., nod=20., jaw=.8, shut=True, ra=(64., 40., 50.), la=(50., 40., 50.)), at(.28, bob=-4.4, lean=10., nod=-8., jaw=.6, shut=True, ra=(20., 20., 24.), la=(20., 20., 24.), rl=(2.4, 0., 0.), ll=(-1.6, 0., 0.)), at(.6, bob=-3.6, lean=12., lie=.55, jaw=.5, shut=True, ra=(40., 20., 30.), la=(20., 20., 30.)), at(.84, lie=1.06, lean=4., jaw=.4, shut=True, ra=(60., 20., 40.), la=(20., 20., 40.)), at(1, lie=1., lean=4., jaw=.3, shut=True, ra=(50., 20., 44.), la=(16., 20., 44.))],
}
WALKER.update({'smash': WALKER['pound'], 'swipe': WALKER['sweep'], 'lob': WALKER['throw'], 'rattle': lambda u: {**WALKER['beat'](u), 'cap_tilt': .5 * _s(u, 2), 'twist': 7. * _s(u, 2)}, 'grab_cap': [at(0), at(.4, bob=-1.6, lean=6., ra=(120., 60., 24.), la=(120., 60., 24.)), at(1, bob=-1.0, nod=8., lean=-4., ra=(168., 18., 16.), la=(168., 18., 16.), cap_up=.10)],
    'fling_cap': [at(0, nod=8., lean=-4., ra=(168., 18., 16.), la=(168., 18., 16.), cap_up=.12), at(.16, lean=-16., bob=1.2, ra=(176., 10., 16.), la=(176., 10., 16.), cap_up=.55, cap_off=0.), at(.26, lean=8., fwd=2.4, ra=(130., 6., 10.), la=(130., 6., 10.), cap_up=.6, cap_off=1.), at(.42, lean=22., fwd=3.6, bob=-1.4, jaw=.9, ra=(86., 6., 8.), la=(86., 6., 8.), cap_off=1., **STRIDE), at(.78, lean=16., fwd=2.4, jaw=.5, ra=(50., 20., 12.), la=(50., 20., 12.), cap_off=1.), at(1, cap_off=1.)]})
# a scythe, a sceptre: `wr` is how the weapon stands to the forearm (154: the scythe upright beside him, as he carries it)
HARVEST = {
    'reap': [at(0, twist=-46., lean=-6., fwd=-1.6, ra=(10., 40., 70.), la=(40., 60., 10.), wr=112.), at(.30, twist=40., lean=15., fwd=4.0, bob=-1.4, jaw=.8, ra=(78., 6., -8.), la=(30., 70., 30.), wr=60., **STRIDE), at(.62, twist=52., lean=14., fwd=3.8, bob=-1.4, jaw=.5, ra=(66., 16., -26.), la=(10., 60., 30.), wr=44., **STRIDE), at(1, wr=154.)],
    'high': [at(0, wr=154.), at(1, lean=-14., bob=1., fwd=-1.6, nod=10., jaw=.5, ra=(172., 24., 14.), la=(150., 50., 10.), wr=104.)],
    'slam': [at(0, lean=-14., bob=1., fwd=-1.6, ra=(172., 24., 14.), la=(150., 50., 10.), wr=104.), at(.26, lean=28., bob=-2.6, fwd=4.2, nod=-8., jaw=.9, ra=(58., 6., 6.), la=(60., 26., 2.), wr=40., **STRIDE), at(.62, lean=26., bob=-2.4, fwd=4.0, jaw=.5, ra=(56., 8., 6.), la=(58., 26., 2.), wr=38., **STRIDE), at(1, wr=154.)],
    'vanish': [at(0, wr=154.), at(.3, bob=-2.4, lean=16., spin=-40., ra=(70., 90., 4.), la=(70., 90., 4.), wr=120.), at(1, spin=560., bob=-3.0, lean=6., ra=(80., 100., 2.), la=(80., 100., 2.), wr=130.)],
    'whirl': lambda u: dict(spin=360. * u, bob=-1.4, lean=6., ra=(84., 4., 44.), la=(76., 8., 44.), wr=74., jaw=.6, rl=(1.6, 0., 0.), ll=(-1.6, 0., 0.)),
    'hunch': [at(0, wr=154.), at(1, lean=34., bob=-3.6, nod=-22., ra=(40., 80., 4.), la=(40., 90., 4.), wr=120., shut=False)],
    'blaze': [at(0, wr=154.), at(.4, lean=20., bob=-2.0, nod=-12., ra=(40., 70., 10.), la=(40., 70., 10.), wr=100.), at(1, lean=-16., nod=20., jaw=1., bob=1., ra=(100., 20., 62.), la=(100., 20., 62.), wr=70.)],
    'back': [at(0, wr=154.), at(1, twist=-46., lean=-6., fwd=-1.6, nod=4., ra=(10., 40., 70.), la=(40., 60., 10.), wr=112.)],
}
HOLLOW = {      # the Hollow King and his great sword: he cuts from one side, from the other, and straight down; he stands it in the floor and leans on it; he calls; he drinks
    'back': [at(0, wr=78.), at(1, twist=-40., lean=-8., fwd=-1.8, nod=4., ra=(112., 104., 52.), la=(46., 60., 14.), wr=30., rl=(-2.4, 0., 0.), ll=(2.0, 0., 0.))],
    'cut': [at(0, twist=-40., lean=-8., fwd=-1.8, ra=(112., 104., 52.), la=(46., 60., 14.), wr=30., rl=(-2.4, 0., 0.), ll=(2.0, 0., 0.)), at(.13, twist=0., lean=6., fwd=2.4, ra=(118., 30., 30.), la=(0., 50., 24.), wr=24., **STRIDE), at(.28, twist=36., lean=16., fwd=4.4, bob=-1.6, jaw=.8, ra=(86., 6., 4.), la=(-24., 50., 30.), wr=18., **STRIDE), at(.6, twist=54., lean=15., fwd=4.2, bob=-1.6, jaw=.5, ra=(74., 14., -24.), la=(-30., 50., 34.), wr=10., **STRIDE), at(1, wr=78.)],
    'back2': [at(0, wr=78.), at(1, twist=44., lean=-3., fwd=-1.0, nod=2., ra=(60., 84., -34.), la=(10., 60., 24.), wr=70., rl=(2.2, 0., 0.), ll=(-2.2, 0., 0.))],
    'cut2': [at(0, twist=44., lean=-3., fwd=-1.0, ra=(60., 84., -34.), la=(10., 60., 24.), wr=70., rl=(2.2, 0., 0.), ll=(-2.2, 0., 0.)), at(.28, twist=-22., lean=15., fwd=4.0, bob=-1.4, jaw=.8, ra=(88., 6., 40.), la=(-20., 50., 30.), wr=16., **STRIDE), at(.6, twist=-40., lean=13., fwd=3.8, bob=-1.4, jaw=.5, ra=(70., 12., 74.), la=(-24., 50., 30.), wr=12., **STRIDE), at(1, wr=78.)],
    'high': [at(0, wr=78.), at(1, lean=-15., bob=1.2, fwd=-1.8, nod=12., jaw=.4, ra=(168., 34., 14.), la=(158., 50., 6.), wr=58.)],
    'slam': [at(0, lean=-15., bob=1.2, fwd=-1.8, nod=12., ra=(168., 34., 14.), la=(158., 50., 6.), wr=58.), at(.24, lean=30., bob=-3.0, fwd=4.8, nod=-8., jaw=.9, ra=(62., 4., 6.), la=(66., 22., -4.), wr=6., **STRIDE), at(.66, lean=28., bob=-2.8, fwd=4.6, jaw=.5, ra=(60., 6., 6.), la=(64., 22., -4.), wr=4., **STRIDE), at(1, wr=78.)],
    'plant': [at(0, wr=78.), at(.45, lean=-6., bob=.8, ra=(146., 50., 10.), la=(136., 60., 4.), wr=-20.), at(1, lean=12., bob=-1.6, nod=-12., ra=(74., 40., 4.), la=(72., 44., 0.), wr=-100., rl=(2.0, 0., 0.), ll=(-1.8, 0., 0.))],
    'call': [at(0, wr=78.), at(.4, lean=7., nod=-8., la=(40., 90., 10.), ra=(10., 40., 24.), wr=84.), at(1, lean=-10., nod=16., jaw=.6, twist=-14., la=(164., 10., 20.), ra=(-8., 30., 38.), wr=70.)],
    'drink': lambda u: dict(lean=-13. + 2. * _s(u), nod=22. + 4. * _s(u), jaw=.8 + .2 * _s(u, 2), bob=1.0 + .6 * _s(u, 2), ra=(96. + 6. * _s(u), 16., 66. + 5. * _s(u, 2)), la=(96. + 6. * _s(u), 16., 66. + 5. * _s(u, 2)), wr=64.),
}
QUEEN = {
    'draw_back': [at(0), at(1, twist=-30., lean=-7., ra=(130., 60., 34.), la=(50., 60., 20.), up=-.6)],
    'flick': [at(0, twist=-30., lean=-7., ra=(130., 60., 34.), la=(50., 60., 20.), up=-.6), at(.3, twist=26., lean=10., jaw=.7, ra=(88., 6., 2.), la=(-10., 40., 24.), up=1.4), at(.65, twist=24., lean=9., ra=(80., 8., 2.), la=(-10., 40., 24.), up=1.2), at(1)],
    'flick2': [at(0, twist=26., ra=(88., 6., 2.), la=(120., 60., 40.), up=1.0), at(.3, twist=-26., lean=8., jaw=.7, ra=(20., 50., 30.), la=(92., 6., 4.), up=0.), at(.65, twist=-24., lean=7., ra=(20., 50., 30.), la=(86., 8., 4.), up=0.), at(1)],
    'raise_prism': [at(0), at(1, lean=-9., nod=14., ra=(172., 6., 8.), la=(30., 40., 50.), up=0.)],
    'blaze': lambda u: dict(lean=-9. + 1.5 * _s(u), nod=14. + 3. * _s(u), jaw=.5, ra=(172. + 3. * _s(u, 2), 6., 8.), la=(60. + 6. * _s(u), 30., 56.), open=.25 + .12 * _s(u, 2), up=0.),
    'gather': [at(0), at(1, lean=11., nod=-10., ra=(70., 100., -8.), la=(70., 100., -8.), open=-.25, up=0.)],
    'strike_floor': [at(0, lean=-8., ra=(168., 10., 10.), la=(40., 50., 40.), up=0.), at(.3, lean=16., bob=-1.0, nod=-8., jaw=.8, ra=(64., 14., 6.), la=(-10., 40., 40.), up=0.), at(.65, lean=15., bob=-1.0, ra=(62., 14., 6.), la=(-10., 40., 40.), up=0.), at(1)],
    'summon': [at(0), at(.4, lean=8., nod=-8., ra=(50., 80., 10.), la=(50., 80., 10.), up=0.), at(1, lean=-11., nod=18., jaw=.6, ra=(140., 10., 46.), la=(140., 10., 46.), up=0., open=.3)],
    'cast_down': [at(0, lean=-11., nod=18., ra=(140., 10., 46.), la=(140., 10., 46.), up=0., open=.3), at(.3, lean=14., nod=-8., jaw=.8, ra=(66., 6., 26.), la=(66., 6., 26.), up=.6), at(.65, lean=13., ra=(62., 6., 26.), la=(62., 6., 26.), up=.6), at(1)],
    'close': [at(0), at(1, lean=14., nod=-18., shut=True, ra=(60., 120., -12.), la=(60., 120., -12.), open=-.55, up=0.)],
    'unfold': [at(0, lean=14., nod=-18., ra=(60., 120., -12.), la=(60., 120., -12.), open=-.55, up=0.), at(.3, lean=-13., nod=20., jaw=1., ra=(110., 6., 72.), la=(110., 6., 72.), open=1., up=0.), at(.65, lean=-11., nod=16., jaw=.7, ra=(106., 8., 68.), la=(106., 8., 68.), open=.9, up=0.), at(1)],
    'call_up': [at(0), at(1, lean=-6., nod=12., jaw=.5, ra=(120., 30., 30.), la=(160., 14., 26.), open=.2, up=0.)],
}
KING = {      # sunk to his waist in sand: he goes under it and comes up elsewhere
    'draw_arm': [at(0), at(1, twist=-34., lean=-6., nod=6., ra=(40., 36., 72.), la=(44., 40., 14.))], 'press': [at(0), at(1, lean=12., nod=-10., twist=-14., ra=(130., 70., 16.), la=(110., 80., 16.))],
    'shove': [at(0, lean=12., nod=-10., ra=(130., 70., 16.), la=(110., 80., 16.)), at(.35, lean=22., jaw=.8, ra=(88., 4., 6.), la=(88., 4., 6.)), at(.7, lean=20., jaw=.5, ra=(84., 6., 6.), la=(84., 6., 6.)), at(1)],
    'call': lambda u: {**W_CRY, 'jaw': .8 + .2 * _s(u, 2), 'twist': 9. * _s(u), 'ra': (120. + 8. * _s(u), 30., 46.), 'la': (120. - 8. * _s(u), 30., 46.)}, 'gaze': lambda u: dict(yaw=30. * _s(u), nod=2. + 3. * _s(u, 2), lean=2., jaw=.1, ra=(26., 24., 18.), la=(26., 24., 18.)),
    'dive': [at(0), at(.2, bob=1.2, lean=-6., ra=(150., 20., 20.), la=(150., 20., 20.), sink=.1), at(1, bob=-30., lean=8., ra=(172., 4., 10.), la=(172., 4., 10.), sink=2.)], 'wait': [at(0, bob=-30., sink=2., ra=(172., 4., 10.), la=(172., 4., 10.)), at(1, bob=-26., sink=2., ra=(172., 4., 10.), la=(172., 4., 10.))],
    'wake': [at(0, bob=-26., sink=2., shut=True, nod=-20., ra=(160., 10., 10.), la=(160., 10., 10.)), at(.2, bob=-24., sink=2., nod=-14., ra=(160., 10., 10.), la=(160., 10., 10.)), at(.5, bob=-6., sink=1.2, lean=14., ra=(60., 20., 30.), la=(60., 20., 30.)), at(.68, **W_CRY), at(.9, **{**W_CRY, 'nod': 25.}), at(1, jaw=.3)],
    'hop': [at(0, bob=-1., lean=6.), at(.3, bob=-24., sink=2., lean=10., ra=(170., 6., 10.), la=(170., 6., 10.)), at(.6, bob=-26., sink=2., ra=(170., 6., 10.), la=(170., 6., 10.)), at(1, bob=-8., sink=1.4, lean=-6., ra=(150., 20., 24.), la=(150., 20., 24.))], 'bound': [at(0, bob=-6., sink=1., lean=-4., ra=(120., 30., 40.), la=(120., 30., 40.)), at(.5, bob=1.4, lean=-8., jaw=.6, ra=(70., 20., 40.), la=(70., 20., 40.)), at(1)],
    'fall': [at(0, lean=-12., nod=20., jaw=.9, shut=True, ra=(60., 40., 50.), la=(50., 40., 50.)), at(.3, lean=24., nod=-10., jaw=.6, shut=True, ra=(50., 10., 30.), la=(44., 10., 30.)), at(.62, lean=44., bob=-6., sink=1., nod=-14., jaw=.5, shut=True, ra=(66., 6., 34.), la=(54., 6., 34.)), at(1, lean=58., bob=-14., sink=1.8, nod=-16., jaw=.4, shut=True, ra=(80., 4., 38.), la=(66., 4., 38.))],
}
MORELS = {      # it never leaves its place: it leans, swells and strikes with its roots
    'heave': [at(0), at(1, pitch=12., writhe=1., jaw=.4, puff=.4)], 'drive': [at(0, pitch=12., writhe=1., puff=.4), at(.3, pitch=-15., writhe=1.4, jaw=.8), at(.65, pitch=-12., writhe=1., jaw=.5), at(1)], 'inhale': [at(0), at(1, puff=1.5, pitch=8., jaw=.55)],
    'burst': [at(0, puff=1.5, pitch=8., jaw=.55), at(.2, puff=-.6, pitch=-6., jaw=1.), at(.6, puff=-.3, pitch=-3., jaw=.7), at(1)], 'shake': lambda u: dict(sway=1.4 * _s(u, 3), pitch=3. * _s(u, 3, .2), puff=.3, jaw=.3), 'blaze': lambda u: dict(jaw=.8 + .2 * _s(u, 2), glare=1., pitch=-3. + 2. * _s(u), puff=.3 + .3 * _s(u, 2), writhe=.7),
    'glare': [at(0), at(1, glare=1.2, pitch=-7., writhe=.4)], 'lean_back': [at(0), at(1, pitch=19., glare=.6, jaw=.5, writhe=.6)], 'crash': [at(0, pitch=19., glare=.6, jaw=.5), at(.28, pitch=-33., jaw=1., writhe=1.4, puff=-.3), at(.62, pitch=-30., jaw=.6, writhe=.8), at(1)],
    'wake': [at(0, pitch=-6., puff=-.5, sway=.3), at(.3, pitch=-6., puff=-.5), at(.55, pitch=4., puff=.7, glare=1.), at(.7, pitch=9., jaw=1., glare=1.2, puff=.9, writhe=1.2), at(.9, pitch=9., jaw=.9, glare=1.2, puff=.8, writhe=1.2), at(1, glare=.4)],
    'daze': lambda u: dict(sway=1.7 * _s(u), pitch=5. * math.cos(TAU * u), jaw=.5, puff=-.3), 'spent': lambda u: dict(pitch=-11. + 1.5 * _s(u), jaw=.6, puff=-.4 + .3 * _s(u), sway=.3 * _s(u)), 'fall': [at(0, pitch=10., jaw=1., puff=.8, writhe=1.5), at(.3, pitch=-12., jaw=.8, puff=-.6), at(.65, pitch=-44., jaw=.6, puff=-1.), at(1, pitch=-58., jaw=.5, puff=-1.4)],
}
TIDE = {      # arms, and a shell to go into
    'raise': [at(0), at(1, hoist=1., pitch=9., jaw=.4)], 'lash': [at(0, hoist=1., pitch=9.), at(.3, hoist=.05, reach=1.4, pitch=-9., fwd=2.8, jaw=.9), at(.65, hoist=0., reach=1.1, pitch=-7., fwd=2.4, jaw=.5), at(1)], 'gather': [at(0), at(1, tuck=.55, pitch=12., jaw=.5, bob=-.6)],
    'spit': [at(0, tuck=.55, pitch=12., jaw=.5), at(.3, tuck=-.10, pitch=-9., fwd=3.0, jaw=1.), at(.65, tuck=-.05, pitch=-6., fwd=2.4, jaw=.8), at(1)], 'draw_in': [at(0), at(1, tuck=1., pitch=3., shut=False)], 'burst': [at(0, tuck=1., pitch=3.), at(.26, tuck=-.12, reach=1., hoist=.35, jaw=1., pitch=-3.), at(.62, tuck=-.05, reach=.7, jaw=.6), at(1)],
    'swell': [at(0), at(1, pitch=15., tuck=.25, hoist=.7, jaw=.6)], 'whirl': lambda u: dict(spin=360. * u, tuck=.72, bob=.6 * _s(u, 2) + .6, pitch=4.), 'blaze': lambda u: dict(hoist=.85 + .15 * _s(u, 2), pitch=8. + 2. * _s(u), jaw=.7 + .3 * _s(u, 2), reach=.3 * _s(u)),
    'wake': [at(0, tuck=1.1, pitch=-9., shut=True), at(.3, tuck=1.05, pitch=-8.), at(.52, tuck=.2, reach=.5), at(.7, hoist=1., pitch=10., jaw=1.), at(.9, hoist=1., pitch=11., jaw=.9), at(1, hoist=.1)], 'hop': [at(0, tuck=.5, pitch=8.), at(.4, tuck=-.1, reach=.8, pitch=-8., bob=2.), at(1, tuck=.3, pitch=5.)], 'bound': [at(0, tuck=.4, pitch=-6., bob=-.4), at(1)],
    'daze': lambda u: dict(pitch=8. * _s(u), hoist=.12 + .1 * _s(u, 1, .3), jaw=.4, shut=True, reach=-.4), 'spent': lambda u: dict(pitch=-7. + 1.6 * _s(u), jaw=.5 + .1 * _s(u), reach=.5, bob=.3 * _s(u)), 'fall': [at(0, pitch=14., hoist=.8, jaw=1., shut=True), at(.35, pitch=-10., reach=1., jaw=.7, shut=True), at(.7, lie=.6, reach=.8, jaw=.6, shut=True), at(1, lie=.92, reach=.6, jaw=.5, shut=True)],
}
GULP = {
    'swell': [at(0), at(1, pouch=1.2, pitch=9., head=6.)], 'inhale': lambda u: dict(jaw=.92 + .08 * _s(u, 2), pitch=4. + 1.5 * _s(u), pouch=.2 + .1 * _s(u, 2), fwd=.4 * _s(u, 2), sq=.03 * _s(u, 2)), 'gulp': [at(0, jaw=1., pitch=4.), at(.22, jaw=1., fwd=4.2, pitch=-6.), at(.36, jaw=0., fwd=4.0, pitch=-3., pouch=1.3, sq=.10), at(.7, jaw=0., pouch=.9, pitch=5.), at(1, pouch=.2)],
    'aim': [at(0), at(1, jaw=.22, pitch=6., head=-8., fwd=-1.8, sq=.10)], 'lick': [at(0, jaw=.3, pitch=6., fwd=-1.8), at(.16, jaw=.8, pitch=-7., fwd=3.0), at(.6, jaw=.8, pitch=-6., fwd=2.6), at(.8, jaw=0., pitch=2., pouch=.6), at(1)], 'cough': [at(0), at(1, pouch=1.1, pitch=12., jaw=.12, sq=.12, fwd=-1.6)],
    'spit': [at(0, pouch=1.1, pitch=12., sq=.12), at(.32, pouch=0., jaw=1., pitch=-9., fwd=3.6), at(.7, jaw=.7, pitch=-5., fwd=2.4), at(1)], 'croak': lambda u: dict(pouch=.55 + .65 * _s(u, 2), pitch=9., head=8., jaw=.10 + .10 * _s(u, 2)),
    'hop': [at(0, sq=.20, pitch=6.), at(.2, move=.8, pitch=24., sq=-.05, bob=2.), at(.5, move=1., pitch=4., bob=2.), at(.82, move=.35, pitch=-18., bob=1.), at(1, sq=.22)], 'bound': [at(0, sq=.30, pitch=-4., pouch=.7, jaw=.2), at(.5, sq=.12, pouch=.3), at(1)],
    'wake': [at(0, sq=.26, pitch=-4., shut=True), at(.3, sq=.24, pitch=-4.), at(.5, sq=.02, pitch=8., pouch=.4), at(.68, pouch=1.3, pitch=11., head=10.), at(.9, jaw=1., pitch=8., head=10.), at(1, jaw=.1)], 'daze': lambda u: dict(pitch=6. * _s(u), head=9. * math.cos(TAU * u), shut=True, jaw=.3, sq=.12, pouch=.2),
    'spent': lambda u: dict(sq=.20 + .02 * _s(u), jaw=.35 + .1 * _s(u), pouch=.5 + .4 * _s(u), pitch=-5.), 'fall': [at(0, pitch=18., jaw=1., shut=True, pouch=.4), at(.35, pitch=6., sq=.1, jaw=.7, shut=True), at(.7, lie=1.1, jaw=.6, shut=True), at(1, lie=2.1, jaw=.5, shut=True)],
}
SLIME = {      # he gathers, looms, springs, comes down and spreads
    'crouch': [at(0), at(1, sq=.30, pitch=3.)], 'loom': [at(0, sq=.30), at(.12, sq=-.16, pitch=4., jaw=.5), at(.8, sq=-.20, pitch=6., jaw=.7), at(1, sq=-.18, pitch=-3., jaw=.6)], 'spring': [at(0, sq=.30), at(.35, sq=-.30, off=1.), at(1, sq=-.24, off=1.)], 'drop': [at(0, sq=-.22, jaw=1., off=1.), at(1, sq=-.26, jaw=1., off=1.)],
    'hop': [at(0, sq=.26), at(.2, sq=-.22, pitch=10., off=1.), at(.5, sq=-.08, off=1.), at(.82, sq=-.16, pitch=-9., off=1.), at(1, sq=.26)], 'bound': [at(0, sq=.36, jaw=.4), at(.4, sq=-.06), at(.7, sq=.10), at(1)], 'splat': [at(0, sq=.48, jaw=.7), at(.3, sq=.40, jaw=.4), at(.6, sq=-.08), at(.8, sq=.08), at(1)],
    'rise': [at(0, sq=.55, shut=True), at(.3, sq=.36), at(.6, sq=-.18, jaw=1., pitch=6.), at(.85, sq=-.14, jaw=.9, pitch=6.), at(1)], 'daze': lambda u: dict(sq=.12 + .06 * _s(u, 2), pitch=7. * _s(u), shut=True, jaw=.3), 'spent': lambda u: dict(sq=.22 + .05 * _s(u), jaw=.4 + .15 * _s(u), pitch=-3.),
    'fall': [at(0, sq=-.2, jaw=1., shut=True, pitch=8.), at(.35, sq=.3, jaw=.8, shut=True), at(.7, sq=.62, jaw=.5, shut=True), at(1, sq=.76, jaw=.3, shut=True)],
}


# ==================================================================== on many legs
def _in(k): return dict(tuck=k, bob=-2.6 * k)
BUG = {
    'crouch': [at(0), at(1, bob=-3.0, pitch=7., fwd=-2.0, jaw=.5, claw=.8)], 'bite': [at(0, bob=-3.0, pitch=7., fwd=-2.0, jaw=.6), at(.26, bob=-1.0, pitch=-11., fwd=6.4, jaw=1.), at(.42, bob=-1.4, pitch=-9., fwd=6.0, jaw=0.), at(.7, bob=-1.0, pitch=-5., fwd=4.0, jaw=.2), at(1)],
    'raise': [at(0), at(1, rear=1., pitch=16., bob=1.4, fwd=-2.0, jaw=.6)], 'jab': [at(0, rear=1., pitch=16., bob=1.4, fwd=-2.0), at(.32, rear=0., pitch=-9., bob=-1.4, fwd=4.6, jaw=.8, poke=1.), at(.66, pitch=-7., bob=-1.0, fwd=4.2, poke=.9), at(1)], 'arch': [at(0), at(1, tail=-70., pitch=-12., bob=1.6, fwd=-1.0)], 'spin': [at(0, tail=-70., pitch=-12., bob=1.6), at(.4, tail=-90., pitch=-14., fwd=1.6, bob=2.0), at(1)],
    'lay': [at(0), at(1, tail=34., pitch=13., bob=-2.4, rear=.3)], 'done': [at(0, tail=34., pitch=13., bob=-2.4), at(1)], 'hiss': lambda u: dict(rear=.8 + .2 * _s(u, 2), pitch=15. + 2. * _s(u), jaw=.8 + .2 * _s(u, 2), bob=1.4 + .3 * _s(u, 2), claw=1., tail=12. * _s(u)),
    'spring': [at(0, bob=-3.6, pitch=5.), at(1, pitch=22., bob=2.0, tuck=-.16, jaw=.5)], 'drop': [at(0, pitch=-10., tuck=-.24, jaw=1., bob=1.4), at(1, pitch=-12., tuck=-.28, jaw=1., bob=1.4)], 'splat': [at(0, bob=-5.0, tuck=-.20, pitch=-3., jaw=.6), at(.45, bob=-3.4, tuck=-.10), at(1)],
    'hop': [at(0, bob=-3.4, pitch=5.), at(.2, pitch=15., bob=1.8, tuck=.14), at(.5, bob=2.0, tuck=.24), at(.82, pitch=-11., bob=1.2, tuck=-.10), at(1, bob=-2.8, pitch=-3.)], 'bound': [at(0, bob=-4.4, tuck=-.14, pitch=-3.), at(.45, bob=-2.8), at(1)],
    'wake': [at(0, tuck=.55, bob=-5.0, shut=True, lids=1.), at(.28, tuck=.5, bob=-4.8, lids=.6), at(.5, tuck=.1, bob=-1.0), at(.68, rear=1., pitch=16., bob=1.6, jaw=1., claw=1.2, wing=50., glow=1.), at(.9, rear=1., pitch=17., bob=1.6, jaw=.9, claw=1., wing=50., glow=1.), at(1, jaw=.2)],
    'daze': lambda u: dict(pitch=6. * _s(u), yaw=16. * _s(u), head=12. * math.cos(TAU * u), bob=-2.0 + .6 * _s(u, 2), jaw=.4, shut=True, tuck=.12, lids=.55), 'spent': lambda u: dict(bob=-3.4 + .6 * _s(u), pitch=-4., jaw=.5 + .2 * _s(u), tuck=-.10, claw=.2, lids=.45),
    'fall': [at(0, pitch=16., rear=.8, jaw=1., shut=True, lids=.8), at(.3, bob=-3.6, tuck=-.1, jaw=.6, shut=True, lids=1.), at(.62, lie=1.1, tuck=.45, jaw=.5, shut=True, lids=1.), at(1, lie=2.14, tuck=.72, bob=-2., jaw=.4, shut=True, lids=1.)],
    # a claw as large as the rest of him
    'draw_claw': [at(0), at(1, rear=.9, pitch=12., fwd=-2.0, bob=1.0, claw=1.1, jaw=.4)], 'smash': [at(0, rear=.9, pitch=12., fwd=-2.0, bob=1.0, claw=1.1), at(.13, swing=1., pitch=-10., fwd=3.4, bob=-1.6, claw=0., jaw=1.), at(.72, swing=1., pitch=-8., fwd=3.2, bob=-1.4, claw=0., jaw=.4), at(1)], 'spread': [at(0), at(1, claw=1.4, pitch=7., bob=.6, rear=.3)], 'snip': [at(0, claw=1.4, pitch=7., rear=.3), at(.34, claw=0., swing=.7, fwd=4.6, pitch=-6.), at(.68, claw=.1, swing=.6, fwd=4.0, pitch=-4.), at(1)],
    'froth': [at(0), at(1, jaw=.9, pitch=9., bob=.6, claw=.6)], 'bubble': [at(0, jaw=.9, pitch=9.), at(.3, jaw=1.2, pitch=-7., fwd=2.4), at(.7, jaw=.9, pitch=-4., fwd=1.6), at(1)], 'brace': [at(0), at(1, bob=-3.0, tuck=.20, pitch=-5., claw=0.)], 'dig': [at(0), at(.5, pitch=-15., bob=-3.0, swing=.7), at(1, pitch=-20., bob=-5.4, swing=1., tuck=.3)], 'clack': lambda u: dict(claw=.7 + .7 * _s(u, 2), rear=.5, pitch=8., bob=.8 + .4 * _s(u, 2), jaw=.5),
    # a horn and a sun
    'lower': [at(0), at(1, pitch=-13., head=-14., bob=-2.0, fwd=-1.0)], 'toss': [at(0, pitch=-13., head=-14., bob=-2.0), at(.3, pitch=13., head=30., fwd=3.6, bob=1.2, jaw=.6), at(.62, pitch=9., head=22., fwd=2.6, bob=.8), at(1)], 'gather': [at(0), at(1, bob=-2.8, pitch=8., fwd=-3.0, head=-8., grow=-.35, narrow=.6, lids=.42)], 'shove': [at(0, bob=-2.8, pitch=8., fwd=-3.0), at(.32, bob=-1.2, pitch=-8., fwd=5.4, head=8.), at(.66, pitch=-6., fwd=4.6, head=6.), at(1)],
    'beat': lambda u: dict(wing=30. + 34. * _s(u), bob=1.4 + .8 * _s(u, 1, .2), pitch=8., head=10., glow=.4), 'shine': lambda u: dict(glow=.7 + .4 * _s(u, 2), head=16. + 3. * _s(u), pitch=8., bob=.6 + .3 * _s(u, 2), grow=.35 + .2 * _s(u, 2), narrow=.5, lids=.0),
    # an eye
    'focus': [at(0), at(1, narrow=1.2, lids=.36, pitch=4., fwd=-1.2, grow=-.15)], 'blink': [at(0, narrow=1.2, lids=.36), at(.35, lids=1.), at(.6, lids=1.), at(1)], 'stare': lambda u: dict(narrow=1.3, lids=.02, look=(.10 * _s(u), .16 * _s(u, 1, .25)), grow=.2 + .1 * _s(u, 2), bob=.5 * _s(u)), 'burst': [at(0, grow=-.35, lids=.42), at(.26, grow=1.1, lids=0., bob=1.2, narrow=.2), at(.62, grow=.8, bob=.8), at(1)],
    'roll': lambda u: dict(lids=1., tuck=.9, bob=-3.4, grow=-.2, tumble=360. * u), 'grow': [at(0), at(.4, grow=-.3, bob=-2.), at(1, grow=.7, bob=1., pitch=6.)],
}
BUG['jab2'] = BUG['jab']
EYE = {'gather': BUG['gather'], 'shine': BUG['shine']}
SUN = {'spread': [at(0), at(1, wing=62., pitch=9., bob=1.0, head=10., glow=.5)]}


# ==================================================================== on wings: w is how the wings are held (at the shoulder, at the wrist), folded when nothing is said of them
BIRD = {
    'mantle': [at(0, w=(0., -30.)), at(1, w=(26., -26.), pitch=-7., neck=-22., head=10., fan=.7, bob=-1.0, jaw=.3)], 'peck': [at(0, w=(26., -26.), pitch=-7., neck=-22., head=10.), at(.28, w=(40., 0.), pitch=-26., neck=-34., head=-4., jaw=1., fwd=5.4, bob=-1.0, rl=(2.4, 0., 0.)), at(.46, w=(40., 0.), pitch=-26., neck=-38., head=-6., jaw=0., fwd=5.6, bob=-1.2, rl=(2.4, 0., 0.)), at(1, w=(10., -30.))],
    'lift': [at(0, w=(0., -30.)), at(.35, w=(64., 40.), bob=-1.4), at(.7, w=(-26., -40.), bob=2.6, pitch=8.), at(1, w=(56., 44.), bob=4.0, pitch=10., air=.6)], 'swoop': lambda u: dict(air=1., w=(26. + 10. * _s(u), 12. + 12. * _s(u, 1, -.1)), pitch=-16., neck=-6., head=8., jaw=.6, fan=.3, bob=.6 * _s(u)), 'open': [at(0, w=(0., -30.)), at(1, w=(52., 46.), fan=1., pitch=13., neck=14., head=6., jaw=.5, bob=.8)],
    'flurry': lambda u: dict(w=(22. + 50. * math.cos(TAU * u), 10. + 52. * math.cos(TAU * (u - .13))), pitch=16., neck=10., fan=1., jaw=.7, bob=1.2 - .9 * math.cos(TAU * u)), 'caw': [at(0, w=(0., -30.)), at(.35, neck=-22., head=-8., pitch=-6., w=(10., -30.)), at(.7, neck=22., head=24., jaw=1., pitch=9., w=(38., 24.), fan=.6), at(1, neck=25., head=28., jaw=1., pitch=10., w=(42., 28.), fan=.7)],
    'crow': lambda u: dict(neck=23. + 3. * _s(u), head=25. + 4. * _s(u, 2), jaw=.7 + .3 * _s(u, 2), pitch=10., w=(42. + 6. * _s(u), 28. + 8. * _s(u)), fan=.7, bob=.4 * _s(u, 2)),
    'hop': [at(0, bob=-1.8, pitch=-6., w=(10., -30.)), at(.2, bob=1.8, pitch=12., w=(66., 50.), rl=(-1.4, 0., 0.), ll=(-2., 0., 0.)), at(.5, bob=1.8, w=(-20., -34.), rl=(.6, 2.6, .5), ll=(0., 2.2, .5)), at(.82, bob=1.2, pitch=8., w=(48., 40.), rl=(1.8, 1., .2), ll=(1., .8, .2)), at(1, bob=-1.6, w=(14., -20.))], 'bound': [at(0, bob=-2.4, pitch=-9., w=(40., 6.), neck=-14.), at(.5, bob=-1.2, w=(16., -20.)), at(1, w=(0., -30.))],
    'wake': [at(0, bob=-2.6, neck=-40., head=-30., pitch=4., shut=True), at(.34, bob=-2.4, neck=-36., head=-24., shut=True), at(.5, bob=-.4, neck=-6., w=(16., -20.)), at(.7, neck=24., head=26., jaw=1., pitch=11., w=(56., 48.), fan=1.), at(.9, neck=25., head=28., jaw=.9, pitch=11., w=(52., 44.), fan=1.), at(1, w=(4., -30.))],
    'daze': lambda u: dict(neck=-18. + 8. * _s(u), head=10. * math.cos(TAU * u), yaw=26. * _s(u), pitch=4. * _s(u), bob=-.8 + .4 * _s(u, 2), w=(8., -36.), jaw=.4, shut=True), 'spent': lambda u: dict(neck=-26., head=6., pitch=-6., bob=-1.4 + .5 * _s(u), w=(6., -44.), jaw=.6 + .1 * _s(u)),
    'fall': [at(0, w=(60., 40.), pitch=18., neck=20., head=20., jaw=1., shut=True), at(.3, w=(20., -20.), bob=-2.2, neck=-20., jaw=.7, shut=True), at(.62, lie=.7, w=(14., -30.), neck=-20., jaw=.5, shut=True), at(.8, lie=1.04, w=(0., -30.), neck=-24., jaw=.4, shut=True), at(1, lie=1., w=(0., -30.), neck=-24., jaw=.4, shut=True)],
}
KINDS = {'quad': QUAD, 'walker': WALKER, 'bug': BUG, 'bird': BIRD}
def pose(o, act, i, n, loop):
    """A picture of an act: the pose, and how the whole figure is turned (spin), raised (rise) and laid down (lie)."""
    K = MV.kind(o); T = {**KINDS.get(K, {}), **o.get('acts', {})}
    if act in ('run', 'walk') and act not in T: p = o.get('moves', MV.gait)(o, act, i, n); p['i'] = i; return p, 0., 0., 0., 1.
    f = T[act]; u = i / n if loop else i / max(1, n - 1); base = o.get('moves', MV.gait)(o, 'idle', 0, 6); p = dict(base); p['t'] = u; zero = {}
    if K == 'walker': z = (o.get('hangs', 0.), o.get('elbow', 14.), o.get('out', 6.)); zero = {'ra': z, 'la': z, 'rl': (0., 0., 0.), 'll': (0., 0., 0.), 'wr': 154. if (o.get('held') or ('',))[0] == 'scythe' else 78., 'up': 0.}
    elif K == 'bird': zero = {'w': (0., -40.), 'rl': (0., 0., 0.), 'll': (0., 0., 0.)}
    elif K == 'bug': zero = {'lids': .12, 'look': (0., 0.)}
    q = f(u) if callable(f) else play(f, u, zero); spin = q.pop('spin', 0.); rise = q.pop('rise', 0.); lie = q.pop('lie', 0.); size = q.pop('size', 1.)
    if K == 'quad': p['feet'] = [(q.pop(a, (0., 0.)) + (0.,)) for a in FEET]
    if K == 'walker': p['arms'] = (q.pop('ra', zero['ra']), q.pop('la', zero['la']))
    if K in ('walker', 'bird'): p['feet'] = (q.pop('rl', zero['rl']), q.pop('ll', zero['ll']))
    if K == 'bird' and 'w' in q: w = q.pop('w'); p['wing'] = None if abs(w[0]) < 4. and w[1] <= -24. else w
    for a, v in q.items(): p[a] = v
    p['anim'] = act; p['i'] = i; return p, spin, rise, lie, size
