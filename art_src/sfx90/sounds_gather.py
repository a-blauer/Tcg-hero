"""1.29.0: gathering, made anew. A blow of the axe, the pick or the spade is heard thousands of times, and the player found the old ones loud and tiring: they had
the crack of a real quarry. These are short, low and round: a soft contact, the body of the thing struck, no click at the front and nothing sharp on top; five or
six takes of each, a little apart in pitch. Only what breaks says a little more. And somebody ready to pay, who has a sound that is not the door's."""
from kit import *
from reg import snd
from sounds_shop import wood, board, marimba


def soft(r, d, lo, hi, a, tau):
    """A breath of noise that swells for `a` seconds and is gone in about three `tau`."""
    t = T(d); return bp(pink(r, d), lo, hi) * np.minimum(1, t / a) ** 1.5 * np.exp(-np.maximum(0, t - a) / tau)
def pebbles(r, d, rate, lo, hi, e): return grains(r, d, rate, lambda rr, i: ring(mallet(rr, 0.0011, noise=0.1), modes(rr.uniform(lo, hi), R_STONE[:4], 0.022, None, 1.2, rr, 0.04), 0.05) * rr.uniform(0.15, 0.8), e)

@snd('chop', 5)
def chop(r, k):
    """An axe set into a trunk: a warm wooden tock, as of a big block."""
    f = [262, 292, 247, 277, 311][k]
    body = place(lp(board(r, f, 0.075, 0.0024, 0.22), 1900) * 0.95, lp(wood(r, f * 2.0, 0.045, 0.0018, 0.12), 2100) * 0.34)
    return finish(place(body, thump(r, 98, 0.05, 0.008) * 0.24, (soft(r, 0.07, 500, 1500, 0.004, 0.014) * 0.12, 0.004)), 90, 2800, space='field', wet=0.05, fade=0.04)

@snd('mine', 6)
def mine(r, k):
    """A pick on a rock out of doors: a round knock with the least bit of a note in it."""
    f = [523.3, 587.3, 466.2, 554.4, 622.3, 493.9][k]
    knock = lp(ring(mallet(r, 0.0016, noise=0.08), modes(f, R_STONE, 0.05, [1, .55, .35, .22, .14, .1, .06, .04, .03], 1.2, r, 0.02), 0.12), 3000) * 0.8
    note = ring(mallet(r, 0.0020, noise=0.0), [(f * 3.0, 0.12, 0.10), (f * 1.5, 0.09, 0.16)], 0.2)
    return finish(place(knock, note, thump(r, 124, 0.045, 0.006) * 0.28, (pebbles(r, 0.10, 26, 500, 1300, env(0.10, [(0, 0), (0.02, 1), (0.10, 0)])) * 0.12, 0.02)), 70, 3200, space='field', wet=0.05, fade=0.04)

@snd('tool_swing', 4)
def tool_swing(r, k):
    """The axe or the pick going through the air: hardly there."""
    d = [0.15, 0.17, 0.14, 0.16][k]; return finish(whoosh(r, d, 160, [520, 470, 560, 500][k], 0.55, 0.9, 2.0, 1.6, air=0.0), 90, 1100, fade=0.05)

@snd('checkout')
def checkout(r, k):
    """Somebody at the counter with something to buy: two knuckles on the wood, then two warm notes going up. (Over the door it is a brass bell.)"""
    raps = lp(place((board(r, 236, 0.07, 0.0024, 0.2) * 0.62, 0.0), (board(r, 252, 0.07, 0.0024, 0.2) * 0.70, 0.13)), 2200)
    notes = place((marimba(r, 659.3, 0.50, 0.0018, 0.8) * 0.80, 0.31), (marimba(r, 987.8, 0.75, 0.0018, 1.1) * 0.85, 0.45))
    return finish(place(raps, notes), 90, 6000, space='shop', wet=0.12, fade=0.12)
