"""1.17.0: footsteps by what is underfoot. There was one, packed earth, for grass, flagstones, boards, sand, snow and mud alike."""
from kit import *
from reg import snd
from sounds_shop import wood, board, tick
OFF = [0.030, 0.036, 0.026, 0.033]      # how long after the heel the ball of the foot comes down

@snd('step_grass', 4)
def step_grass(r, k):
    """Turf: a soft low give, and blades bent over and let go."""
    heel = place(thump(r, [104, 112, 98, 108][k], 0.04, 0.007) * 0.7, lp(crunch(r, 0.04, 150, 1100, 0.012), 1100) * 0.3)
    e = swell(0.085, 0.35, 1.2, 1.4); blades = crackle(r, 0.085, 2600, 1500, 6500, e, 0.0009) * 0.42 + bp(pink(r, 0.085), 1200, 4200) * e * 0.10
    return finish(place(heel, (blades, 0.006), (crackle(r, 0.05, 1500, 1800, 6500, adsr_exp(0.05, 0.006, 0.03), 0.0008) * 0.22, OFF[k])), 70, 7500, space='field', wet=0.05, fade=0.02)

@snd('step_stone', 4)
def step_stone(r, k):
    """Flagstones: a leather heel on hard stone, short and dry, with a scuff of grit."""
    f = [820, 900, 760, 860][k] * r.uniform(0.98, 1.02)
    heel = place(ring(mallet(r, 0.00035, noise=0.35), modes(f, R_STONE, 0.018, None, 1.2, r, 0.03), 0.05) * 0.55, thump(r, 165, 0.03, 0.003) * 0.7, tick(r, 1500, 5200, 0.0022) * 0.22)
    toe = place(ring(mallet(r, 0.0005, noise=0.3), modes(f * 1.12, R_STONE, 0.012, None, 1.3, r, 0.03), 0.03) * 0.22, crackle(r, 0.035, 1800, 1400, 5200, adsr_exp(0.035, 0.003, 0.02), 0.0006) * 0.16)
    return finish(place(heel, (toe, OFF[k] + 0.012)), 90, 7000, space='shop', wet=0.07, fade=0.015)

@snd('step_wood', 4)
def step_wood(r, k):
    """Floorboards and bridges: a hollow knock under the heel, a lighter one under the toe."""
    f = [148, 160, 138, 154][k] * r.uniform(0.98, 1.02)
    heel = place(board(r, f, 0.075, 0.0013, 0.35) * 0.8, thump(r, 96, 0.05, 0.005) * 0.4, tick(r, 900, 3200, 0.003) * 0.12); toe = board(r, f * 1.32, 0.04, 0.0014, 0.3) * 0.3
    return finish(place(heel, (toe, OFF[k] + 0.014)), 70, 5200, space='shop', wet=0.08, fade=0.02)

@snd('step_sand', 4)
def step_sand(r, k):
    """Loose sand: no knock at all, only the grains giving way and sliding back."""
    d = [0.12, 0.13, 0.11, 0.125][k]; e = swell(d, 0.25, 1.0, 1.5)
    sink = lp(brown(r, d), 420) * e * 0.5; slide = bp(pink(r, d), 900, 4200) * e * 0.34 + crackle(r, d, 5200, 1100, 5200, e, 0.0006) * 0.3
    return finish(place(sink, slide), 80, 6000, space='field', wet=0.03, fade=0.03)

@snd('step_snow', 4)
def step_snow(r, k):
    """Dry snow: it packs under the boot with a short creaking crunch."""
    d = [0.13, 0.14, 0.12, 0.135][k]; e = env(d, [(0, 0), (0.012, 1), (d * 0.45, 0.65), (d, 0)], 1.2)
    pack = crackle(r, d, 3400, 500, 3000, e, 0.0016) * 0.6 + bp(white(r, d), 700, 2600) * e * 0.10; creak = friction(r, d, 900 + 80 * k, 1700, 70.0, e) * 0.10
    return finish(place(thump(r, 92, 0.05, 0.008) * 0.45, pack, (creak, 0.01)), 80, 5000, space='field', wet=0.03, fade=0.02)

@snd('step_wet', 4)
def step_wet(r, k):
    """Bog: the foot goes in with a soft slap and comes out with a suck."""
    f = [150, 170, 138, 162][k]; slap = crackle(r, 0.05, 1500, 400, 2600, adsr_exp(0.05, 0.004, 0.03), 0.0014) * 0.5; body = lp(pink(r, 0.09), 800) * adsr_exp(0.09, 0.006, 0.05) * 0.5
    return finish(place(thump(r, 88, 0.05, 0.009) * 0.5, slap, body, (bubble(r, f, 0.07, 0.9, 1.0) * 0.35, 0.045), (bubble(r, f * 2.1, 0.04, 0.8, 1.0) * 0.14, 0.085)), 60, 4200, space='field', wet=0.05, fade=0.02)
