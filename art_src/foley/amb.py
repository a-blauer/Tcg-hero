"""The background of each place, 24 seconds that go round without a seam: wind out of an air vent, waves and leaves out of an ocean drum, birds and an owl on an ocarina and a bass
recorder a long way off, crickets out of a cabasa, rain out of a tap.    python3 amb.py [names]   writes assets/audio/amb_*.ogg (gains in data/audio_mix.json, "amb")"""
import sys, os, json, subprocess, numpy as np
from kit import *
from set_shop import cover
from set_fight import air, rubble
from set_foes import bend, twig, gravel
AUDIO = os.path.join(HERE, '..', '..', 'assets', 'audio'); MIX = os.path.join(HERE, '..', '..', 'data', 'audio_mix.json')
D = 24.0; X = 2.0                                                         # how long, and how much of the end runs into the start
def detone(x):
    """Takes out what hums (a pipe, a motor): every narrow line that stands over its neighbors is brought down to them, so that only the air or the water is left."""
    from scipy.signal import stft, istft
    from scipy.ndimage import median_filter
    f, t, Z = stft(x, SR, nperseg=4096); m = np.sqrt(np.mean(np.abs(Z) ** 2, axis=1)); g = np.minimum(1.0, median_filter(m, 61, mode='nearest') / (m + 1e-12)) ** 1.3; y = istft(Z * g[:, None], SR, nperseg=4096)[1]; return y[:len(x)] if len(y) >= len(x) else np.pad(y, (0, len(x) - len(y)))
_clean = {}
def bed(name, at, lo, hi, semis=0.0):
    """A long stretch of a recording, from two places in it for the two sides, joined end to start."""
    if name not in _clean: _clean[name] = detone(raw(name))
    out = []
    for a in at:
        k = 2 ** (semis / 12.0); x = pitch(_clean[name][N(a):N(a + (D + X) * k + 0.1)], semis); USED[name] = 60.0; x = x[:N(D + X)]
        if len(x) < N(D + X): x = np.concatenate([x, x[::-1]])[:N(D + X)]                   # too short: there and back
        x = lp(hp(x, lo, 4), hi, 1); n = N(X); f = np.linspace(0, 1, n); y = x[:N(D)].copy(); y[:n] = x[:n] * np.sqrt(f) + x[N(D):N(D) + n] * np.sqrt(1 - f); out.append(y / rms(y))
    return np.stack(out)
def gusts(r, n, deep=0.6):
    """Strength going up and down n times in the loop, never quite evenly."""
    t = np.arange(N(D)) / SR / D; return 1 - deep * (0.5 + 0.30 * np.cos(2 * np.pi * (n * t + r.random())) + 0.20 * np.cos(2 * np.pi * ((n + 1) * t + r.random())))
def far(x, wet=0.8, t60=1.2, dark=2200, seed=3): return room(np.concatenate([x, np.zeros(N(t60))]), 0.04, wet, t60, seed, dark)
def put(o, x, t, pan=0.0, g=1.0):
    """One sound in the loop, a little to one side; what runs over the end comes in at the start."""
    i = (N(t) + np.arange(len(x))) % N(D); o[0][i] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414; o[1][i] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
def call(r, notes_, fam='ocarina', top=6000, gap=(0.10, 0.18), d=0.12):
    L = []; t = 0.0
    for m in notes_: x = bend(lp(note(fam, m + r.uniform(-0.2, 0.2), d + 0.1), top), r.uniform(-1, 0.5), r.uniform(-0.5, 2.5))[:N(d)]; L.append((fade_ends(x, 0.008, 0.04), t, r.uniform(0.6, 1.0))); t += r.uniform(*gap)
    return far(place(*L))
def field(r):
    w = bed('Air Vent', (2, 27), 240, 900); o = w * np.stack([gusts(r, 3, 0.8), gusts(r, 3, 0.8)]) * 0.040; o += bed('OceanDrum_Sus_1_Mid', (3, 9), 1500, 5200, -2) * np.stack([gusts(r, 4, 0.8), gusts(r, 4, 0.8)]) * 0.012
    for t, c, p, g in [(1.6, [88, 91, 88], -0.6, 0.13), (6.9, [93, 90], 0.5, 0.10), (7.5, [93, 90], 0.52, 0.085), (12.4, [86, 86, 89, 91], -0.2, 0.11), (18.0, [90, 88], 0.75, 0.10), (20.8, [88, 91, 88], -0.6, 0.09)]: put(o, norm(call(r, c)), t, p, g)
    return o
def forest(r):
    w = bed('OceanDrum_Sus_2_Mid', (1, 5), 500, 5200, -3); o = w * np.stack([gusts(r, 3, 0.75), gusts(r, 3, 0.75)]) * 0.034; o += bed('Air Vent', (8, 30), 220, 700) * np.stack([gusts(r, 2), gusts(r, 2)]) * 0.030
    cuck = far(place((fade_ends(lp(note('recorder', 76, 0.24), 2600), 0.02, 0.06), 0.0, 1.0), (fade_ends(lp(note('recorder', 72, 0.34), 2600), 0.02, 0.1), 0.34, 0.9)), 1.0, 1.4)
    for t in (4.0, 5.3, 6.6): put(o, norm(cuck), t, -0.7, 0.075)
    peck = far(place(*[(twig(-3, 0.03, 0, 2600), 0.052 * i + 0.0008 * i * i, 0.4 + 0.6 * np.sin(np.pi * (i + 1) / 13)) for i in range(12)]), 0.9, 1.0); put(o, norm(peck), 14.2, 0.7, 0.06); put(o, norm(peck), 17.6, 0.66, 0.045)
    for t, c, p, g in [(9.7, [91, 95, 93], 0.3, 0.06), (11.2, [91, 95], 0.32, 0.05), (20.4, [89, 88, 86], -0.4, 0.06)]: put(o, norm(call(r, c)), t, p, g)
    return o
def night(r):
    o = bed('Air Vent', (5, 28), 180, 520) * np.stack([gusts(r, 2, 0.8), gusts(r, 2, 0.8)]) * 0.026
    def cricket(rate, n, semis, k): return place(*[(die(hp(lp(pitch(rec('Cabasa1_Hit_rr%d_Mid' % (1 + k % 2)), semis), 6200), 2400), 0.03), i / rate, 0.6 + 0.4 * (i > 0)) for i in range(n)])
    for semis, rate, n, every, p, g, k in [(-7, 21.0, 4, 0.75, -0.55, 0.034, 0), (-9.5, 17.0, 3, 1.0, 0.6, 0.026, 1), (-5, 26.0, 7, 2.4, 0.15, 0.018, 0)]:
        c = norm(far(cricket(rate, n, semis, k), 0.35, 0.4, 5000)); t = 0.0
        for i in range(int(round(D / every))): put(o, c, i * every + r.uniform(-0.02, 0.02) + 0.3, p, g * r.uniform(0.75, 1.0))
    hoo = lambda m, d: fade_ends(bend(lp(note('recorder', m, d + 0.2), 900), -1, 0)[:N(d)], 0.05, 0.12)
    owl = far(place((hoo(58, 0.34), 0.0, 0.8), (hoo(58, 0.16), 0.62, 0.7), (hoo(58, 0.62), 0.86, 1.0)), 1.0, 1.6, 1200); put(o, norm(owl), 7.8, 0.5, 0.085); put(o, norm(owl), 19.0, 0.55, 0.055); return o
def cave(r):
    o = bed('Furnace Fan', (2, 30), 60, 300, -5) * np.stack([gusts(r, 2, 0.5), gusts(r, 2, 0.5)]) * 0.050; o += bed('Air Vent', (9, 29), 250, 900, -4) * np.stack([gusts(r, 2, 0.8), gusts(r, 2, 0.8)]) * 0.016
    drop = lambda s: norm(far(place((die(lp(pitch(rec('Bottle Pop 2'), s), 2600), 0.05), 0.0, 1.0), (die(lp(pitch(rec('Bottle Pop 2'), s + 5), 3000), 0.03), 0.045, 0.4)), 1.3, 2.2, 2400))
    for t, s, p, g in [(1.2, 0, -0.5, 0.085), (3.9, 3, 0.4, 0.05), (6.0, 0, -0.5, 0.07), (9.6, -3, 0.7, 0.06), (11.1, 0, -0.48, 0.08), (15.8, 5, 0.1, 0.045), (16.6, 0, -0.5, 0.075), (21.0, -3, 0.7, 0.06), (22.4, 3, 0.4, 0.045)]: put(o, drop(s), t, p, g)
    put(o, norm(far(gravel(0.3, 0.8, -8, 500), 1.0, 2.0, 600)), 12.8, 0.3, 0.05); return o
def coast(r):
    o = bed('Air Vent', (4, 28), 200, 600) * 0.012; t = np.arange(N(D)) / SR
    for c, (a, b, ph, g, p) in enumerate([(1, 7, 0.0, 0.085, -0.3), (9, 3, 4.1, 0.060, 0.4)]):
        w = bed('OceanDrum_Sus_1_Mid', (a, b), 160, 3800, -3 - c); u = ((t + ph) % 8.0) / 8.0; e = np.where(u < 0.38, (u / 0.38) ** 2.2, ((1 - u) / 0.62) ** 1.7) * 0.92 + 0.08
        o += w * e * g * np.array([[1 - 0.4 * max(0, p)], [1 - 0.4 * max(0, -p)]])
    return o
def rain(r):
    o = bed('Sink and Faucet', (8, 31), 700, 7000, 2) * np.stack([gusts(r, 2, 0.3), gusts(r, 2, 0.3)]) * 0.040; o += bed('OceanDrum_Sus_2_Mid', (2, 6), 900, 6000) * 0.020; o += bed('Sink and Faucet', (3, 24), 120, 500, -4) * 0.018
    for i in range(90): put(o, norm(die(lp(pitch(rec('Bottle Pop %d' % (1 + i % 2)), r.uniform(0, 9)), 4000), 0.03)), r.uniform(0, D), r.uniform(-1, 1), r.uniform(0.008, 0.035))
    return o
ALL = {'amb_field': (field, -23.5), 'amb_forest': (forest, -25.0), 'amb_night': (night, -23.5), 'amb_cave': (cave, -23.0), 'amb_coast': (coast, -25.0), 'amb_rain': (rain, -26.5)}      # how loud each plays
def make(n):
    o = ALL[n][0](np.random.default_rng(sum(map(ord, n)))); return o / np.abs(o).max() * 0.70
if __name__ == '__main__':
    names = sys.argv[1:] or list(ALL); mix = json.load(open(MIX)); txt = open(MIX).read(); os.makedirs('/tmp/foley', exist_ok=True)
    for n in names:
        o = make(n); p = '/tmp/foley/%s.f32' % n; o.T.astype('<f4').tofile(p); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', p, '-c:a', 'libvorbis', '-q:a', '3', os.path.join(AUDIO, n + '.ogg')], check=True)
        was = mix['amb'].get(n); mix['amb'][n] = round(ALL[n][1] - kloud(o.mean(axis=0)), 1); print(n, 'loudness %.1f, gain %s -> %.1f, %d kB' % (kloud(o.mean(axis=0)), was, mix['amb'][n], os.path.getsize(os.path.join(AUDIO, n + '.ogg')) // 1000))
    open(MIX, 'w').write(json.dumps(mix, indent=1, sort_keys=True) + ('\n' if txt.endswith('\n') else ''))
