"""The world and the things living in it: footsteps, leaves, axes and picks, and the creatures' voices."""
from kit import *
from reg import snd
from sounds_shop import wood, board, metal, tick, creak


# ------------------------------------------------------------------ the ground and the work out in it
@snd('step', 4)
def step(r, k):
    """A footstep on packed earth: the heel lands, then the ball of the foot rolls through with a little grit."""
    heel = place(thump(r, [118, 128, 110, 124][k], 0.035, 0.004) * 0.9, lp(crunch(r, 0.03, 150, 1500, 0.008), 1500) * 0.5)
    toe = place(crackle(r, 0.05, 2200, 900, 5000, adsr_exp(0.05, 0.004, 0.035), 0.0008) * 0.35, lp(crunch(r, 0.03, 200, 2000, 0.006), 2000) * 0.25)
    x = place(heel, (toe, [0.028, 0.034, 0.024, 0.031][k]))
    return finish(x, 70, 7000, space='field', wet=0.05, fade=0.015)

@snd('rustle', 3)
def rustle(r, k):
    """Leaves: a bush brushed through, a branch shaken, many leaves ticking against each other."""
    d = [0.24, 0.27, 0.3][k]; e = swell(d, [0.3, 0.4, 0.25][k], 1.2, 1.1)
    leaves = crackle(r, d, 2200, 700, 7000, e, 0.0012) * 0.8
    stems = crackle(r, d, 250, 300, 1800, e, 0.004) * 0.3
    air = bp(pink(r, d), 800, 4000) * e * 0.06
    return finish(place(leaves, stems, air), 200, 10000, space='field', wet=0.06)

@snd('chop_board', 3, limit=5.0)                                       # (1.29.0: at the stations and for what is set down; a tree has a sound of its own: sounds_gather.py)
def chop_board(r, k):
    """An axe bites into wood: a hard thunk with the trunk's body, fibres cracking around the blade."""
    f = [205, 230, 190][k] * r.uniform(0.97, 1.03)
    bite = place(board(r, f, 0.1, 0.0009, 0.3) * 0.8, wood(r, f * 3.1, 0.03, 0.0003, 0.08) * 0.6, thump(r, 95, 0.08, 0.004) * 0.5)
    fibre = place(crackle(r, 0.09, 4000, 1000, 7000, adsr_exp(0.09, 0.002, 0.06), 0.0009) * 1.1, tick(r, 1500, 8000, 0.005) * 0.9)
    return finish(place(bite, fibre), 60, 10000, drive=1.6, space='field', wet=0.09)

@snd('rock_hit', 3, limit=4.0)                                        # (a shell or a guard struck; mining is in sounds_gather.py)
def rock_hit(r, k):
    """A pick on rock: steel bites stone with a hard bright crack, the rock's dead knock, and chips skittering down."""
    f = [1250, 1100, 1400][k] * r.uniform(0.97, 1.03)
    hit = place(ring(mallet(r, 0.00012, noise=0.4), modes(f, R_STONE, 0.05, None, 1.0, r, 0.04), 0.12) * 0.9, metal(r, 2600 + 200 * k, 0.12, 0.00012, 0.15, R_PLATE, 0.0) * 0.12)
    weight = place(thump(r, 140, 0.05, 0.003) * 0.5, tick(r, 2500, 11000, 0.004) * 0.5)
    chips = grains(r, 0.3, 40, lambda rr, i: ring(mallet(rr, 0.00015), modes(rr.uniform(1500, 4500), R_STONE, 0.012, None, 1.0, rr, 0.05), 0.03) * rr.uniform(0.15, 0.7),
                   env(0.3, [(0, 0), (0.02, 1), (0.3, 0)]))
    return finish(place(hit, weight, (chips * 0.3, 0.015)), 90, 13000, drive=1.6, space='field', wet=0.09)


# ------------------------------------------------------------------ creatures
def voice(r, d, f0, fl, breath=0.15, jitter=0.015, shimmer=0.1, sub=0.0, fry=0.0, e=None, open_q=0.6, rough=0.0):
    """A creature's voice: a throat (glottal pulses that waver) through a mouth (formants), with breath through the same mouth."""
    src = glottal(r, f0, d, jitter, shimmer, open_q, sub, fry)
    if rough: src *= 1 + rough * lp(r.standard_normal(N(d)), 45) * 3
    src = src / (np.abs(src).max() + 1e-9) + white(r, d) * breath
    y = formants(src, fl)
    return y * (e if e is not None else swell(d, 0.25, 1.2, 1.3))
def contour(d, pts): return env(d, pts)

@snd('cry_growl', 3)
def cry_growl(r, k):
    """A beast's growl: a low rough throat, the mouth opening and closing on it, breath around it."""
    d = [0.42, 0.5, 0.36][k]; base = [105, 88, 125][k]
    f0 = contour(d, [(0, base * 0.85), (d * 0.3, base * 1.15), (d, base * 0.8)])
    mouth = contour(d, [(0, 0.6), (d * 0.35, 1.0), (d, 0.55)])
    fl = [(520 * mouth, 110, 1.0), (1050 * mouth, 150, 0.6), (2300, 300, 0.25), (3400, 400, 0.08)]
    e = env(d, [(0, 0), (0.04, 0.8), (d * 0.35, 1.0), (d * 0.8, 0.6), (d, 0)])
    x = voice(r, d, f0, fl, 0.14, 0.03, 0.25, 0.45, 0.06, e, 0.55, 0.25)
    chest = lp(x, 400) * 0.6
    return finish(x + chest, 60, 5000, drive=1.8, space='field', wet=0.08)

@snd('cry_chirp', 3)
def cry_chirp(r, k):
    """A small bird or a beetle: quick chirps that sweep in pitch, each a little different."""
    parts = []; t = 0.0
    sylls = [[(3200, 4600, 0.05), (3600, 4900, 0.045)], [(4200, 2800, 0.06), (3000, 4400, 0.04), (3400, 4600, 0.035)], [(2600, 5200, 0.07)]][k]
    for f0, f1, dd in sylls:
        tt = T(dd); fr = f0 * (f1 / f0) ** ((tt / dd) ** 0.8) * (1 + 0.02 * np.sin(2 * np.pi * 70 * tt))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = (np.sin(ph) + 0.12 * np.sin(2 * ph + 0.5) + 0.04 * np.sin(3 * ph)) * swell(dd, 0.3, 1.1, 1.4) * (1 + 0.25 * np.sin(2 * np.pi * 140 * tt))
        y += bp(white(r, dd), min(f0, f1) * 0.8, max(f0, f1) * 1.2) * swell(dd, 0.3, 1, 1) * 0.05
        parts.append((y, t)); t += dd + r.uniform(0.02, 0.04)
    if k == 1:                                                           # the beetle in it: a short rasp of stridulation
        rasp = np.zeros(N(0.08)); idx = (np.arange(0, 0.08, 1 / 55.0) * SR).astype(int); rasp[idx] = 1.0
        parts.append((ping(rasp, 5200, 0.006) * 0.5 + ping(rasp, 3900, 0.008) * 0.3, t))
    return finish(place(*parts), 1200, 13000, space='field', wet=0.08)

@snd('cry_hiss', 3)
def cry_hiss(r, k):
    """A serpent or a crab warning you off: breath forced through a narrow mouth, with a dry rattle or a click in it."""
    d = [0.42, 0.38, 0.48][k]; e = env(d, [(0, 0), (0.05, 0.9), (d * 0.5, 1.0), (d, 0)], 1.2)
    air = white(r, d)
    if k == 1: air *= 1 + 0.6 * np.sign(np.sin(2 * np.pi * 26 * T(d)))           # a rattle
    x = formants(air, [(np.linspace(3800, 4600, N(d)), 900, 1.0), (6500, 1600, 0.6), (2400, 500, 0.35)]) * e
    x += voice(r, d, 140, [(700, 150, 1.0), (1400, 200, 0.5)], 0.6, 0.04, 0.3, 0.3, 0.2, e) * 0.08
    if k == 2: x = place(x, *[(ring(mallet(r, 0.0002), modes(r.uniform(1800, 2600), R_WOODBAR, 0.02, None, 1, r, 0.05), 0.04) * 0.5, t) for t in (0.02, 0.07)])
    return finish(x, 300, 12000, space='field', wet=0.07)

@snd('cry_bloop', 3)
def cry_bloop(r, k):
    """A slime or a frog: a wet, gulping voice that swells the throat sac, ending in a bubble."""
    d = [0.28, 0.34, 0.24][k]
    rate = [32, 24, 40][k]; f0 = contour(d, [(0, rate * 0.9), (d * 0.5, rate * 1.1), (d, rate * 0.8)])
    src = lp(glottal(r, f0, d, 0.03, 0.2, 0.45), 1800)                      # slow, pulsed: a croak is a train of separate soft clicks
    mouth = contour(d, [(0, 280), (d * 0.6, 620 + 60 * k), (d, 380)])
    x = formants(src / (np.abs(src).max() + 1e-9), [(mouth, 60, 1.0), (mouth * 2.6, 150, 0.35), (1900, 300, 0.1)])
    x *= env(d, [(0, 0), (0.02, 1), (d * 0.7, 0.8), (d, 0)])
    bub = bubble(r, [420, 360, 500][k], 0.07, 0.8)
    return finish(place(x, (bub * 0.5, d - 0.04)), 80, 6000, drive=1.4, space='field', wet=0.07)

@snd('cry_rumble', 3)
def cry_rumble(r, k):
    """A golem: stone grinding on stone at the joints, and a deep slow voice from inside the rock."""
    d = [0.6, 0.7, 0.55][k]; e = env(d, [(0, 0), (0.08, 0.8), (d * 0.45, 1.0), (d, 0)])
    f0 = contour(d, [(0, 52 + 4 * k), (d * 0.4, 62 + 4 * k), (d, 48)])
    v = voice(r, d, f0, [(360, 90, 1.0), (760, 130, 0.5), (1900, 300, 0.1)], 0.2, 0.03, 0.2, 0.5, 0.15, e, 0.5, 0.3)
    grind_ = friction(r, d, 180, 1600, 25, e) * 0.35
    grit = grains(r, d, 80, lambda rr, i: ring(mallet(rr, 0.0003), modes(rr.uniform(900, 3000), R_STONE, 0.015, None, 1.0, rr, 0.05), 0.03) * rr.uniform(0.1, 0.6), e)
    return finish(place(v * 1.2, grind_, grit[:N(d)] * 0.2), 35, 6000, drive=1.8, space='cave', wet=0.1)

@snd('cry_squeak', 3)
def cry_squeak(r, k):
    """A small floating thing or a mushroom creature: a tiny high voice, quick and surprised."""
    d = [0.15, 0.18, 0.12][k]; base = [880, 760, 1040][k]
    f0 = contour(d, [(0, base * 0.9), (d * 0.35, base * 1.35), (d, base * 1.0)])
    x = voice(r, d, f0, [(1800, 300, 1.0), (3200, 500, 0.5), (5200, 900, 0.15)], 0.08, 0.01, 0.06, 0.0, 0.0, env(d, [(0, 0), (0.012, 1), (d * 0.6, 0.7), (d, 0)]), 0.7)
    return finish(x, 400, 12000, space='field', wet=0.07)

@snd('c_hurt', 3)
def c_hurt(r, k):
    """A creature struck: a wet slap on hide and a short soft thud."""
    slap = place(crunch(r, 0.05, 400, 2600, 0.011) * 0.8, crackle(r, 0.04, 2000, 1500, 5000, adsr_exp(0.04, 0.002, 0.025), 0.0008) * 0.25)
    body = thump(r, [150, 165, 140][k], 0.045, 0.004, 0.3) * 0.45
    squish = svf(white(r, 0.06), np.linspace(900, 400, N(0.06)), 4.0) * adsr_exp(0.06, 0.004, 0.05) * 0.35
    return finish(place(slap, body, (squish, 0.008)), 80, 9000, drive=1.6, space='field', wet=0.06)

@snd('c_die', 2)
def c_die(r, k):
    """A creature falls and is gone: the body drops, the last of it goes out in a soft puff that thins to nothing."""
    drop = place(thump(r, [85, 95][k], 0.1, 0.009, 0.4) * 0.7, lp(crunch(r, 0.06, 200, 1800, 0.015), 1800) * 0.4)
    d = 0.45; puff = svf(pink(r, d), np.geomspace(1600, 220, N(d)), 0.9, 'lp') * env(d, [(0, 0), (0.02, 1), (0.45, 0)], 1.8) * 0.6
    fizz = crackle(r, 0.4, 300, 2000, 6000, env(0.4, [(0, 0), (0.05, 1), (0.4, 0)], 2.0), 0.0006) * 0.025
    return finish(place(drop, (puff, 0.03), (fizz, 0.05)), 50, 10000, drive=1.3, space='field', wet=0.1, fade=0.15)

@snd('hatch')
def hatch(r, k):
    """An egg giving way: shell cracks in two tries, then breaks open with a small squeak."""
    def crack(a): return place(crackle(r, 0.04, 3000, 1500, 9000, adsr_exp(0.04, 0.001, 0.02), 0.0005) * a,
                               ring(mallet(r, 0.0002), modes(r.uniform(2500, 3500), R_GLASS, 0.02, None, 1.0, r, 0.05), 0.05) * a * 0.5)
    d = 0.14; sq = voice(r, d, contour(d, [(0, 900), (d * 0.4, 1250), (d, 1000)]), [(1900, 300, 1.0), (3300, 500, 0.4)], 0.08, 0.01, 0.06, e=env(d, [(0, 0), (0.01, 1), (d, 0)]))
    x = place(crack(0.5), (crack(0.7), 0.22), (crack(1.0), 0.42), (crackle(r, 0.12, 1500, 1200, 7000, adsr_exp(0.12, 0.002, 0.1), 0.0008) * 0.5, 0.43), (sq * 0.5, 0.52))
    return finish(x, 200, 12000, space='shop', wet=0.1)
