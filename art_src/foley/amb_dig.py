"""What each layer under the shop sounds like while nothing happens: 48 seconds that go round, made like the others (amb.py, whose tools these are). python3 amb.py amb_dig_roots
Rules that hold for all of them: quiet, nothing that rumbles, nothing that clacks, and what can be heard at all is a good way off: air going through, water, sand, a note or two."""
from amb import *
import amb, set_again                                                     # (set_again: its instruments)
def swelled(x, k=0.7): return x * np.sin(np.pi * np.linspace(0, 1, len(x)) ** k) ** 2
def spill(r, d, lo=1500, hi=6000):
    """Sand or small earth coming down somewhere: a hiss that comes and goes."""
    x = nat('rain')[int(r.integers(2))]; a = int(r.integers(N(0.5), len(x) - N(d) - 1)); y = under(hp(x[a:a + N(d)], lo), hi); t = np.linspace(0, 1, len(y)); return norm(y * np.where(t < 0.36, np.sin(np.pi / 2 * t / 0.36) ** 2, np.cos(np.pi / 2 * (t - 0.36) / 0.64) ** 2))
def drop(r, semis=0.0, wet=2.4, t60=2.4): return norm(far(soft(under(hp(pitch(die(rec(pick(r, ['bubble_01', 'bubble_02']), 0.0, 0.3), 0.12), semis), 330), 2600), 3.0), wet, t60, 2600))
def glug(r, semis=-6.0): return norm(far(soft(under(hp(pitch(die(rec(pick(r, ['bubble_01', 'bubble_02']), 0.0, 0.4), 0.22), semis), 180), 1500), 5.0), 0.9, 1.1, 1900))
def glass(m, d=3.4, dark=3500): return norm(far(swelled(note('bowed', m, d)), 1.6, 2.8, dark))
def breath(m, d, bendby=-0.6): return norm(far(fade_ends(bend(under(note('recorder', m, d + 0.3), 1300), bendby, 0)[:N(d)], 0.25, 0.4), 2.0, 2.8, 1500))
def spread(o, r, make, times, g, jit=0.0):
    for i, t in enumerate(times): put(o, make(i), t + r.uniform(0, jit), r.uniform(-0.75, 0.75), g * r.uniform(0.7, 1.1))
    return o
def roots(r):
    """The Rootwood: a forest going on far overhead, heard through the ground, and the big roots giving a little."""
    o = air(r, 3, 210, 800) * 0.32 + leaves(r, 4, 0.80, 1300, 7000) * 0.44 + trickle(r) * np.array([[0.14], [0.30]])
    creak = lambda i: norm(far(swelled(under(hp(pitch(note('cello', 40, 1.5), [-7, -9, -5][i % 3]), 220), 1400), 0.5), 1.4, 1.6, 1500)); return spread(o, r, creak, [7.0, 24.0, 38.5], 0.42, 2.0)
def barrow(r):
    """The Amber Barrows: a draft in old straw, and now and then the wind across the mouth of some hole up there."""
    o = air(r, 4, 220, 900) * 0.34 + leaves(r, 5, 0.86, 1600, 8000) * 0.58; return spread(o, r, lambda i: breath([52, 47][i % 2], 1.5), [13.0, 35.0], 0.40, 3.0)
def shore(r):
    """The Drowned Shore: black water moving among stones, and drops from the roof into something deep."""
    w = level(calm(level(ring(band(np.concatenate([nat('lapping'), nat('lapping')[:, :N(D + X)]], axis=1)[:, :N(D + X)], 320, 6000))), 2.0, 5.0, 0.08)); s = level(ring(band(weave(r, 'water', (2.5, 4.0), 1.2), 220, 2400))) * gusts(r, 4, 0.9, 1.2)
    o = w * 0.36 + s * 0.26 + air(r, 3, 210, 700) * 0.14 + trickle(r) * np.array([[0.20], [0.10]]); return spread(o, r, lambda i: drop(r, [5, 9, 2, 7][i % 4]), [2.0, 10.0, 12.0, 21.0, 30.5, 37.0, 44.0], 0.85, 1.5)
def fen(r):
    """The Black Fen: mud letting go of its bubbles, in twos and threes, and wet ground running everywhere."""
    o = air(r, 3, 210, 800) * 0.32 + trickle(r, 600, 4200) * np.array([[0.34], [0.18]]) + leaves(r, 3, 0.9, 1800, 7000) * 0.22
    ts = [];
    for t in [3.0, 11.5, 17.0, 25.5, 33.0, 41.0]: ts += [t + k * r.uniform(0.28, 0.6) for k in range(int(r.integers(1, 4)))]
    return spread(o, r, lambda i: glug(r, r.uniform(-9, -2)), ts, 0.62)
def caps(r):
    """The Glowcap Deep: something breathing very slowly, soft drops, and a glass note so far off that you are not sure of it."""
    o = air(r, 2, 300, 1200) * 0.30 + leaves(r, 2, 0.8, 1400, 6500) * 0.30 + trickle(r) * np.array([[0.10], [0.20]])
    spread(o, r, lambda i: drop(r, [12, 9, 14][i % 3], 2.8, 2.6), [5.0, 13.0, 19.5, 27.0, 36.0, 43.0], 0.45, 2.0); return spread(o, r, lambda i: glass([62, 69, 65, 57][i % 4], 4.5, 2400), [1.0, 14.0, 26.0, 38.0], 0.55, 1.0)
def whistle(r, f, n, deep=0.95):
    """The wind through one crack: a narrow band of it that comes up and sinks with the gust."""
    return level(ring(np.stack([biquad(biquad(c, 'peak', f, 9.0, 26), 'peak', f * 2.02, 9.0, 12) for c in band(weave(r, 'wind', (3.0, 5.0), 1.5), f * 0.6, f * 2.6)]))) * gusts(r, n, deep, 1.2) ** 1.8
def cracks(r):
    """The Broken Steppe: wind coming up out of the chasms, and small stones going down them."""
    o = air(r, 4, 230, 1100) * 0.34 + leaves(r, 4, 0.85, 1100, 5500) * 0.40 + whistle(r, 430, 3) * 0.15 + whistle(r, 610, 4) * 0.09; return spread(o, r, lambda i: far(spill(r, r.uniform(0.7, 1.4), 900, 4200), 1.2, 1.6, 4000)[:N(3)], [8.0, 21.0, 33.0, 42.5], 0.5, 2.0)
def sand(r):
    """The Buried City: sand running down the walls somewhere, always, and the hollow streets."""
    o = air(r, 3, 210, 800) * 0.32 + leaves(r, 6, 0.86, 2000, 9000) * 0.56 + whistle(r, 330, 2) * 0.07; return spread(o, r, lambda i: far(spill(r, r.uniform(1.6, 3.4), 2200, 9000), 0.8, 1.2, 6000)[:N(4.6)], [4.0, 15.0, 27.5, 39.0], 0.55, 2.5)
def bones(r):
    """The Bone Fields: hardly any air at all; a long way off something that could be a voice, or only the wind in a skull."""
    o = air(r, 2, 220, 760) * 0.34 + leaves(r, 2, 0.85, 1200, 5000) * 0.34 + trickle(r) * np.array([[0.05], [0.10]]); spread(o, r, lambda i: far(spill(r, 0.8, 1200, 4000), 1.0, 1.5, 4000)[:N(2.6)], [18.0, 41.0], 0.35, 2.0)
    return spread(o, r, lambda i: breath([48, 47, 51, 46][i % 4], r.uniform(1.6, 2.4), -1.2), [6.0, 9.5, 25.0, 34.0], 0.55, 1.5)
def fire(r):
    """The Fire Below: embers ticking, far off; lava turning over now and then, thick and slow."""
    f = level(calm(level(ring(band(weave(r, 'fireplace', (2.0, 3.6), 0.6), 700, 5200))), 6.0, 2.0)); o = f * 0.24 + air(r, 3, 210, 800) * 0.32 + leaves(r, 3, 0.85, 1200, 5000) * 0.20; return spread(o, r, lambda i: glug(r, r.uniform(-13, -8)), [2.5, 3.1, 12.0, 19.0, 19.7, 20.2, 29.0, 37.5, 38.2, 45.0], 0.55, 0.3)
def frost(r):
    """The Frozen Deep: a thin cold wind, and the ice singing to itself as it gives."""
    o = air(r, 4, 320, 1400) * 0.30 + leaves(r, 3, 0.84, 1800, 9000) * 0.48 + whistle(r, 780, 3) * 0.09; return spread(o, r, lambda i: glass([84, 79, 88, 81][i % 4], 1.8, 5200), [6.0, 16.5, 29.0, 40.0], 0.32, 2.0)
def bottom(r):
    """The Bottom: still air, and one low note that comes and goes, as if the whole place were asleep."""
    o = air(r, 2, 220, 700) * 0.34 + leaves(r, 2, 0.8, 900, 3600) * 0.30 + trickle(r) * np.array([[0.12], [0.06]]); spread(o, r, lambda i: drop(r, 3, 3.0, 3.2), [20.0, 43.0], 0.35, 1.0); return spread(o, r, lambda i: glass([50, 53, 50, 48][i % 4], 6.5, 1500), [0.5, 12.5, 24.5, 36.5], 0.85)
ALL = {'amb_dig_roots': roots, 'amb_dig_barrow': barrow, 'amb_dig_shore': shore, 'amb_dig_fen': fen, 'amb_dig_caps': caps, 'amb_dig_cracks': cracks, 'amb_dig_sand': sand, 'amb_dig_bones': bones, 'amb_dig_fire': fire, 'amb_dig_glass': cave_glass, 'amb_dig_ice': frost, 'amb_dig_deep': bottom}
