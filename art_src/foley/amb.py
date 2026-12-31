"""The background of each place, 48 seconds that go round without a seam.    python3 amb.py [names]   writes assets/audio/amb_*.ogg (how loud each plays is in mix.py)
1.29.1: made again from recordings of outdoors (rec/nature, WHERE_FROM.md there says whose). The player: "the ambiance outside also sounds muffled". It was wind out of an
air vent and leaves out of a drum, and nothing in it over 2 kHz, where leaves, birds and water are. Two rules now: what rumbles is taken out (it is what sounds dull, and the
music has that part of the ear to itself), and there is always something clear and small going on, a good way off."""
import sys, os, json, subprocess, numpy as np
from kit import *
from set_foes import bend
AUDIO = os.path.join(HERE, '..', '..', 'assets', 'audio'); NAT = os.path.join(HERE, 'rec', 'nature')
D = 48.0; X = 3.0                                                         # how long, and how much of the end runs into the start
_st = {}
def nat(name):
    """One of the recordings, both sides, what hums in it taken out."""
    if name not in _st:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(NAT, name + '.ogg'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; x = np.frombuffer(b, '<f4').astype(np.float64).reshape(-1, 2).T
        _st[name] = np.stack([detone(c - c.mean()) for c in x])
    return _st[name]
def detone(x):
    """Takes out what hums or whines without stopping (a motor, one insect): every narrow line that stands over its neighbors all the time is brought down to them."""
    from scipy.signal import stft, istft
    from scipy.ndimage import median_filter
    f, t, Z = stft(x, SR, nperseg=4096); m = np.median(np.abs(Z), axis=1); g = np.minimum(1.0, median_filter(m, 61, mode='nearest') / (m + 1e-12)) ** 1.4; y = istft(Z * g[:, None], SR, nperseg=4096)[1]; return y[:len(x)] if len(y) >= len(x) else np.pad(y, (0, len(x) - len(y)))
def band(o, lo, hi, n=4): return np.stack([under(hp(c, lo, n), hi, 2) for c in o])
def ring(o):
    """Joined end to start: the last X seconds run into the first."""
    n = N(X); f = np.linspace(0, 1, n); y = o[:, :N(D)].copy(); y[:, :n] = o[:, :n] * np.sqrt(f) + o[:, N(D):N(D) + n] * np.sqrt(1 - f); return y
def level(o): return o / (np.sqrt(np.mean(o ** 2)) + 1e-12)
def stretch(name, a): x = nat(name); i = N(a); return x[:, i:i + N(D + X)]
def weave(r, name, seg=(1.6, 3.0), xf=0.7):
    """A bed of any length out of a short recording: pieces from all over it, each running into the next, so that it never comes round."""
    x = nat(name); n = N(D + X); out = np.zeros((2, n)); k = N(xf); f = np.sin(np.linspace(0, np.pi / 2, k))
    for ch in range(2):
        i = 0
        while i < n:
            s = N(min(r.uniform(*seg), x.shape[1] / SR - 0.05)); a = int(r.integers(0, x.shape[1] - s)); p = x[int(r.integers(2)), a:a + s].copy()
            if r.random() < 0.5: p = p[::-1]
            p[:k] *= f; p[-k:] *= f[::-1]; e = min(n, i + s); out[ch, i:e] += p[:e - i]; i += s - k
    return out
def gusts(r, n, deep=0.6, lag=0.0):
    """Strength going up and down about n times in the loop, never quite evenly; the two sides one after the other, as a gust crosses you."""
    t = np.arange(N(D)) / SR / D; a, b, c = r.random(3); f = lambda s: 1 - deep * (0.5 + 0.28 * np.cos(2 * np.pi * (n * (t - s) + a)) + 0.14 * np.cos(2 * np.pi * ((n + 2) * (t - s) + b)) + 0.08 * np.cos(2 * np.pi * ((2 * n + 3) * (t - s) + c))); return np.stack([f(0.0), f(lag / D)])
def far(x, wet=0.8, t60=1.2, dark=6000, seed=3): return room(np.concatenate([x, np.zeros(N(t60))]), 0.04, wet, t60, seed, dark / CLEAR)
def put(o, x, t, pan=0.0, g=1.0):
    """One sound in the loop, a little to one side; what runs over the end comes in at the start."""
    i = (N(t) + np.arange(len(x))) % N(D); o[0][i] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414; o[1][i] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
def leaves(r, n, deep, lo=1500, hi=9000):
    """Wind going through leaves and grass: the small dry sound of thousands of them, as the gust comes over."""
    return level(ring(band(weave(r, 'rain'), lo, hi))) * gusts(r, n, deep, 1.4) ** 1.6
def air(r, n=4, lo=110, hi=520): return level(ring(band(weave(r, 'wind', (3.0, 5.0), 1.5), lo, hi))) * gusts(r, n, 0.75, 1.4)
def calm(o, over=3.0, ratio=3.0, win=0.12):
    """What stands out is held back (over: from how far above the middle; ratio: how much), so that a bird close to the microphone is a bird somewhere."""
    e = np.sqrt(np.convolve(np.square(o).mean(axis=0), np.ones(N(win)) / N(win), 'same') + 1e-12); d = 20 * np.log10(e / np.median(e)) - over; return o * 10 ** (-np.maximum(0.0, d) * (1 - 1 / ratio) / 20)
def birds(a, lo=1300): return level(calm(level(ring(band(stretch('birds', a), lo, 12000)))))
# ------------------------------------------------------------------ the places
def field(r):
    """Open grass in the day: a breeze over it, and a bird somewhere, singing and leaving off."""
    return birds(48.0) * 0.55 + leaves(r, 5, 0.80) * 0.45 + air(r, 4) * 0.20
def forest(r):
    """Under trees: more leaves, more birds, a brook you never quite find."""
    b = birds(1.0) * 0.50; w = level(ring(band(stretch('brook', 2.0), 500, 9000))); return b + leaves(r, 6, 0.78, 1100, 8000) * 0.55 + w * np.array([[0.10], [0.20]]) + air(r, 3) * 0.16
def night(r):
    """Crickets, near and far; a breath of wind; an owl, once or twice."""
    c = nat('crickets'); x = np.concatenate([c, c[:, :N(D + X) - c.shape[1] + N(1.0)]], axis=1)[:, :N(D + X)] if c.shape[1] < N(D + X) else c[:, :N(D + X)]; near = level(ring(band(x, 2600, 12000))); lone = np.roll(near[::-1], N(17.3), axis=1)
    o = near * 0.52 + lone * 0.20 + leaves(r, 4, 0.85, 1400, 7000) * 0.20 + air(r, 3) * 0.15
    hoo = lambda m, d: fade_ends(bend(under(note('recorder', m, d + 0.2), 1500), -1, 0)[:N(d)], 0.05, 0.12)
    owl = far(place((hoo(58, 0.34), 0.0, 0.8), (hoo(58, 0.16), 0.62, 0.7), (hoo(58, 0.62), 0.86, 1.0)), 1.0, 1.8, 2500); put(o, norm(owl), 11.8, 0.5, 0.9); put(o, norm(owl), 34.0, 0.62, 0.55); return o
def trickle(r, lo=700, hi=5000, wet=1.4):
    """Water running down a wall a good way off."""
    w = nat('brook')[:, N(8):N(8 + D + X)]; return level(ring(band(np.stack([far(c, wet, 1.6, 4500, 7 + i)[:N(D + X)] for i, c in enumerate(w)]), lo, hi)))
def cave_still(r):
    """Stone, and hardly anything: the air going slowly through the tunnels, water down a wall a long way off, now and then a little sand coming down. (1.29.2: "the clacking sound" the player did not like was drops made of a cork. There are none now.)"""
    o = air(r, 3, 150, 900) * 0.42 + trickle(r) * np.array([[0.42], [0.18]]) * gusts(r, 2, 0.5) + leaves(r, 3, 0.95, 2200, 8000) * 0.05
    for t, p in [(9.0, -0.6), (26.5, 0.7), (39.0, 0.1)]: x = nat('rain')[0][N(1.0 + t / 20):][:N(1.3)]; put(o, norm(far(under(hp(x * np.sin(np.pi * np.linspace(0, 1, len(x)) ** 0.5) ** 2, 1500), 5200), 1.0, 1.4, 5000)), t, p, 0.55)
    return o
def cave_drops(r):
    """The same, with water falling into a deep pool: real drops, round and soft, each a good while after the last, with the whole cave behind it."""
    o = air(r, 3, 150, 700) * 0.40 + trickle(r) * np.array([[0.16], [0.07]])
    for i, t in enumerate([2.0, 9.4, 11.1, 19.8, 28.0, 34.6, 36.0, 43.2]): put(o, norm(far(soft(under(hp(pitch(die(rec(['bubble_01', 'bubble_02'][i % 2], 0.0, 0.3), 0.12), [5, 8, 3, 10][i % 4]), 350), 2600), 3.0), 2.6, 2.6, 2600)), t, [-0.5, 0.6, 0.4, -0.1][i % 4], [1.5, 1.1, 0.8, 1.3][i % 4])
    return o
def cave_glass(r):
    """Crystals singing to themselves: single glass notes, very far away, over the air of the tunnels."""
    import set_again                      # (its instruments)
    o = air(r, 3, 150, 800) * 0.45 + trickle(r) * np.array([[0.08], [0.18]])
    for t, m, p, g in [(1.5, 69, -0.5, 1.0), (7.5, 76, 0.5, 0.7), (13.0, 64, 0.0, 0.9), (20.5, 72, -0.7, 0.8), (27.0, 67, 0.6, 0.9), (33.5, 79, 0.1, 0.5), (39.0, 62, -0.3, 0.9)]: x = note('bowed', m, 3.4); put(o, norm(far(x * np.sin(np.pi * np.linspace(0, 1, len(x)) ** 0.7) ** 2, 1.6, 2.8, 3500)), t, p, g * 0.8)
    return o
CAVES = {'A': ('Still air, a trickle far off', cave_still), 'B': ('Soft drops into a deep pool', cave_drops), 'C': ('Crystals singing far away', cave_glass)}
CAVE = 'A'
def cave(r): return CAVES[CAVE][1](r)
def coast(r):
    """Small surf: each wave comes in, falls over, and draws back hissing through the shingle; between them the water works among the stones."""
    body = level(ring(band(weave(r, 'water'), 160, 2600))); hiss = level(ring(band(weave(r, 'rain'), 1800, 11000))); fizz = level(ring(band(stretch('brook', 6.0), 1500, 9000))); t = np.arange(N(D)) / SR; o = np.zeros((2, N(D)))
    for ph, per, g, p in [(0.0, 8.0, 1.0, -0.25), (4.3, 9.6, 0.62, 0.45)]:
        u = ((t + ph) % per) / per; up = np.clip(u / 0.34, 0, 1) ** 2.4; fall = np.clip((1 - u) / 0.66, 0, 1); e = np.where(u < 0.34, up, fall ** 1.5); back = np.where(u < 0.34, up ** 3, np.clip((1 - u) / 0.66, 0, 1) ** 0.9 * (0.55 + 0.45 * np.exp(-((u - 0.34) / 0.10) ** 2)))
        o += (body * e * 0.75 + hiss * back * 0.62 + fizz * np.where(u < 0.40, 0, np.sin(np.pi * np.clip((u - 0.40) / 0.60, 0, 1))) * 0.26) * g * np.array([[1 - 0.45 * max(0, p)], [1 - 0.45 * max(0, -p)]])
    return o + level(ring(band(np.concatenate([nat('lapping'), nat('lapping')[:, :N(D + X)]], axis=1)[:, :N(D + X)], 300, 7000))) * 0.13
def rain(r):
    """Rain on leaves and ground: a sheet of it, and single drops close by."""
    return level(ring(band(weave(r, 'rain'), 320, 11000, 2))) * gusts(r, 3, 0.25, 2.0) + level(ring(band(weave(r, 'drizzle', (1.0, 2.4), 0.4), 700, 12000))) * 0.55
ALL = {'amb_field': field, 'amb_forest': forest, 'amb_night': night, 'amb_cave': cave, 'amb_coast': coast, 'amb_rain': rain}
def make(n):
    o = ALL[n](np.random.default_rng(sum(map(ord, n)))); pk = np.abs(o).max(); q = np.sqrt(np.mean(o ** 2)) * 7.0      # (a peak or two is rounded off: a drop, a cricket close by)
    if pk > q: o = np.tanh(o / q) * q; pk = np.abs(o).max()
    return o / pk * 0.80
if __name__ == '__main__':
    os.makedirs('/tmp/foley', exist_ok=True)
    sys.modules['amb'] = sys.modules['__main__']
    try: import amb_dig; ALL.update(amb_dig.ALL)                          # (only in the digging game: the layers under the shop)
    except ImportError: pass
    for n in sys.argv[1:] or list(ALL):
        o = make(n); p = '/tmp/foley/%s.f32' % n; o.T.astype('<f4').tofile(p); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', p, '-c:a', 'libvorbis', '-q:a', '4', os.path.join(AUDIO, n + '.ogg')], check=True); os.remove(p)
        print(n, '%d kB' % (os.path.getsize(os.path.join(AUDIO, n + '.ogg')) // 1000))
    print('now: python3 mix.py')
