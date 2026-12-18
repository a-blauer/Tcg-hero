# 0.90.0: superseded. Every effect is now made from scratch by art_src/sfx90/render.py; running this file would put the old sounds back.
"""Sound effects and ambience. Each effect is built the way a sound designer layers one: a sharp start, a body, a tail.
Sampled instruments (the same ones the soundtrack uses) give the musical cues; shaped noise gives the swishes and blows."""
import sys, numpy as np
from synthkit import *
OUT = '../assets/audio'; rs = np.random.RandomState(4)
only = sys.argv[1:]
def n_(d): return int(SR * d)
def t_(d): return np.arange(n_(d)) / SR
def noise(d): return rs.uniform(-1, 1, n_(d))
def ad(d, a=0.003, k=8.0):
    """Fast rise, exponential fall."""
    t = t_(d); return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * k)
def bell(d, peak=0.3, p=1.5):
    t = np.linspace(0, 1, n_(d)); return (np.where(t < peak, t / peak, (1 - t) / (1 - peak))) ** p
def filt(x, lo=None, hi=None, order=2):
    if lo and hi: sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    elif lo: sos = butter(order, lo, btype='high', fs=SR, output='sos')
    else: sos = butter(order, hi, btype='low', fs=SR, output='sos')
    return sosfilt(sos, x)
def sweep_bp(x, f0, f1, q=2.0, curve=1.0):
    """Band-pass whose center glides from f0 to f1: the sound of something moving through air."""
    n = len(x); y = np.zeros(n); lo = bp = 0.0
    fr = f0 * (f1 / f0) ** (np.linspace(0, 1, n) ** curve)
    for i in range(n):
        f = 2 * np.sin(np.pi * min(fr[i], SR / 6.5) / SR); hi_ = x[i] - lo - bp / q; bp += f * hi_; lo += f * bp; y[i] = bp
    return y
def tone(f0, f1, d, shape='sin'):
    t = t_(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if shape == 'sin' else (2 * (ph / (2 * np.pi) % 1) - 1 if shape == 'saw' else np.sign(np.sin(ph)))
def mix(*parts):
    """parts: arrays, or (array, start seconds) pairs."""
    items = [(p, 0.0) if not isinstance(p, tuple) else p for p in parts]; n = max(int(s * SR) + len(x) for x, s in items); o = np.zeros(n)
    for x, s in items: i = int(s * SR); o[i:i + len(x)] += x
    return o
def fade(x, d=0.01):
    n = min(len(x) // 2, n_(d)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x
def cut(x, d): return fade(x[:n_(d)], 0.012)
def drum(key, d=0.4, vel=100): return oneshot(0, [(key, 0, 0.2, vel)], d, drums=True, tail=0.0)
def inst(preset, notes, d, vel=100, tail=0.5): return oneshot(preset, notes, d, vel, tail=tail)
def room(x, wet=0.2, size=0.8): return reverb(np.concatenate([x, np.zeros(n_(size * 0.6))]), wet, size).mean(axis=1)
S = {}
def out(name, x, vol=0.8): S[name] = (x, vol)

# ---------------------------------------------------------------- the blade
def whoosh(d, f0, f1, body=0.0, peak=0.45):
    x = sweep_bp(noise(d), f0, f1, 1.6) * bell(d, peak, 1.6)
    air = filt(noise(d), 5000) * bell(d, peak, 2.5) * 0.25
    low = sweep_bp(noise(d), f0 * 0.35, f1 * 0.35, 1.2) * bell(d, peak, 1.3) * body
    return x + air + low
out('swing1', whoosh(0.17, 700, 2600), 0.7); out('swing2', whoosh(0.16, 900, 3000, 0, 0.4), 0.7)
out('swing3', whoosh(0.24, 420, 3400, 0.5, 0.55), 0.8); out('swing_heavy', whoosh(0.36, 240, 2200, 0.9, 0.6), 0.85)
out('dash', mix(whoosh(0.24, 2600, 500, 0.4, 0.2), (tone(520, 160, 0.16) * ad(0.16, 0.01, 16) * 0.25, 0.0)), 0.7)
# ---------------------------------------------------------------- blows: click, body, crunch, tail
def blow(weight=1.0, bright=1.0):
    click = filt(noise(0.006), 2500) * np.linspace(1, 0, n_(0.006)) * 0.9
    body = tone(190 / weight, 58 / weight, 0.11 * weight) * ad(0.11 * weight, 0.002, 26 / weight)
    crunch = filt(noise(0.08 * weight), 700, 3600 * bright) * ad(0.08 * weight, 0.001, 38 / weight) * 0.8
    return mix(click, body * 1.1, crunch)
out('hit', mix(blow(1.0), (cut(drum(RIM, 0.1, 70), 0.08) * 0.5, 0.0)), 0.8)
out('thud', mix(tone(110, 38, 0.24) * ad(0.24, 0.003, 13) * 1.2, cut(drum(KICK, 0.3, 120), 0.26) * 0.9, filt(noise(0.14), None, 420) * ad(0.14, 0.002, 20) * 0.8), 0.9)
out('crit', mix(blow(1.25, 1.4), (cut(inst(9, [(96, 0, 0.1, 110), (103, 0.02, 0.1, 96)], 0.5), 0.5) * 0.5, 0.01), (filt(noise(0.2), 6000) * ad(0.2, 0.002, 18) * 0.25, 0.0)), 0.85)
out('block', mix(cut(drum(WOOD_L, 0.15, 110), 0.12) * 0.8, tone(150, 70, 0.1) * ad(0.1, 0.002, 30), filt(noise(0.06), 300, 1800) * ad(0.06, 0.001, 45) * 0.9), 0.8)
out('parry', room(mix(cut(drum(TRI, 0.6, 118), 0.5) * 0.7, cut(inst(9, [(101, 0, 0.1, 120), (108, 0.0, 0.1, 100)], 0.6), 0.6) * 0.5, filt(noise(0.03), 3500) * ad(0.03, 0.001, 80) * 0.8, tone(2640, 2600, 0.3) * ad(0.3, 0.001, 12) * 0.15), 0.25, 0.9), 0.8)
out('hurt', mix(tone(240, 130, 0.17, 'saw') * ad(0.17, 0.004, 13) * 0.35, sweep_bp(tone(240, 130, 0.17, 'saw'), 900, 500, 4) * ad(0.17, 0.004, 13) * 0.6, tone(120, 50, 0.12) * ad(0.12, 0.002, 22), filt(noise(0.05), 400, 2000) * ad(0.05, 0.001, 50) * 0.6), 0.8)
out('c_hurt', mix(sweep_bp(tone(520, 300, 0.09, 'saw'), 1400, 800, 3) * ad(0.09, 0.003, 22), filt(noise(0.04), 900, 4000) * ad(0.04, 0.001, 60) * 0.5), 0.5)
out('c_die', mix(sweep_bp(tone(480, 110, 0.32, 'saw'), 1300, 400, 3) * ad(0.32, 0.004, 8) * 0.8, (whoosh(0.3, 1800, 300, 0.4, 0.25) * 0.7, 0.05), (filt(noise(0.2), 3000) * ad(0.2, 0.01, 14) * 0.2, 0.1)), 0.6)
out('boom', room(mix(cut(drum(KICK, 0.4, 127), 0.35), tone(95, 28, 0.5) * ad(0.5, 0.004, 7) * 1.3, filt(noise(0.7), None, 900) * ad(0.7, 0.004, 6) * 0.9, filt(noise(0.25), 1500, 6000) * ad(0.25, 0.002, 16) * 0.35), 0.2, 1.2), 0.9)
out('shoot', mix(cut(inst(45, [(40, 0, 0.1, 120)], 0.3), 0.25) * 0.9, filt(noise(0.03), 1800) * ad(0.03, 0.001, 70) * 0.8, (whoosh(0.14, 3000, 900, 0, 0.2) * 0.5, 0.01)), 0.7)
out('telegraph', mix(cut(drum(CLAVE, 0.1, 86), 0.07), (cut(drum(CLAVE, 0.1, 100), 0.07), 0.09)), 0.4)
# ---------------------------------------------------------------- footsteps, tools, things
out('step', mix(filt(noise(0.05), 180, 1300) * ad(0.05, 0.002, 60), tone(130, 70, 0.05) * ad(0.05, 0.002, 50) * 0.6), 0.4)
out('rustle', sum(np.pad(filt(noise(0.05), 1800, 7000) * bell(0.05, 0.3, 1.5) * rs.uniform(0.5, 1), (n_(0.02 * i + rs.uniform(0, 0.01)), n_(0.2 - 0.02 * i)))[:n_(0.24)] for i in range(7)), 0.4)
out('chop', mix(cut(drum(WOOD_L, 0.15, 120), 0.1), tone(210, 90, 0.07) * ad(0.07, 0.001, 40) * 0.9, filt(noise(0.05), 1200, 5000) * ad(0.05, 0.001, 55) * 0.7), 0.7)
out('mine', mix(cut(drum(CLAVE, 0.12, 118), 0.07) * 0.8, cut(drum(TRI, 0.2, 60), 0.09) * 0.25, filt(noise(0.07), 600, 3000) * ad(0.07, 0.001, 40) * 0.8, tone(150, 80, 0.05) * ad(0.05, 0.001, 50) * 0.5), 0.65)
out('build', mix(S['chop'][0] * 0.8, (S['chop'][0], 0.13), (tone(90, 45, 0.2) * ad(0.2, 0.003, 14), 0.13)), 0.7)
out('card', mix(filt(noise(0.035), 2500) * bell(0.035, 0.2, 1.2), (filt(noise(0.05), 1500, 9000) * bell(0.05, 0.15, 1.5) * 0.7, 0.05)), 0.45)
# ---------------------------------------------------------------- the interface: one small family of plucked and struck notes
out('ui_click', cut(drum(WOOD_H, 0.1, 58), 0.05), 0.4); out('ui_hover', cut(drum(CLAVE, 0.08, 30), 0.03), 0.18)
out('ui_open', cut(inst(46, [(72, 0, 0.2, 70), (79, 0.05, 0.3, 80)], 0.5), 0.5), 0.45); out('ui_close', cut(inst(46, [(79, 0, 0.2, 70), (72, 0.05, 0.3, 70)], 0.5), 0.5), 0.4)
out('pickup', cut(inst(8, [(84, 0, 0.1, 80), (91, 0.05, 0.2, 90)], 0.4), 0.4), 0.5)
out('coin', mix(cut(inst(9, [(96, 0, 0.08, 100), (100, 0.06, 0.2, 110)], 0.5), 0.5), cut(drum(TRI, 0.3, 50), 0.25) * 0.2), 0.5)
out('error', cut(inst(12, [(45, 0, 0.12, 100), (46, 0.0, 0.12, 100), (44, 0.13, 0.2, 90), (45, 0.13, 0.2, 90)], 0.45), 0.45), 0.5)
out('beat_good', cut(inst(12, [(67, 0, 0.15, 96)], 0.35), 0.35), 0.55); out('beat_perfect', cut(mix(inst(12, [(72, 0, 0.15, 110)], 0.5), inst(9, [(96, 0, 0.1, 80)], 0.5) * 0.5), 0.5), 0.6)
# ---------------------------------------------------------------- jingles: all cut from the Tamer's Theme (E G C...)
out('level_up', room(mix(inst(46, [(60 + k, 0.035 * i, 0.5, 70 + i * 4) for i, k in enumerate([0, 4, 7, 12, 16, 19, 24])], 1.2), (inst(9, [(88, 0, 0.3, 90), (91, 0.0, 0.3, 90), (96, 0.0, 0.4, 100)], 0.9), 0.26), (drum(TRI, 0.6, 70) * 0.3, 0.26)), 0.25, 1.2), 0.65)
out('tame_ok', room(mix(inst(73, [(76, 0, 0.11, 100), (79, 0.11, 0.11, 100), (84, 0.22, 0.5, 110)], 0.9), inst(9, [(88, 0, 0.1, 70), (91, 0.11, 0.1, 76), (96, 0.22, 0.4, 90)], 0.9) * 0.6, (inst(46, [(72, 0, 0.5, 80), (76, 0.02, 0.5, 80), (79, 0.04, 0.5, 80)], 0.8), 0.22)), 0.25, 1.2), 0.65)
out('tame_fail', cut(mix(inst(71, [(64, 0, 0.16, 90), (61, 0.17, 0.3, 84)], 0.6), inst(45, [(40, 0.17, 0.2, 90)], 0.6) * 0.7), 0.7), 0.55)
out('infuse', room(mix(sweep_bp(noise(0.55), 600, 6000, 2.5, 2.0) * np.linspace(0, 1, n_(0.55)) ** 2 * 0.5, (inst(46, [(60 + k, 0.04 * i, 0.4, 80) for i, k in enumerate([0, 7, 12, 16, 19, 24])], 0.6) * 0.8, 0.3), (inst(8, [(84, 0, 0.5, 100), (88, 0, 0.5, 100), (91, 0, 0.5, 100)], 0.8), 0.55), (drum(TRI, 0.5, 80) * 0.3, 0.55)), 0.3, 1.3), 0.65)
out('summon', room(mix(sweep_bp(noise(0.28), 400, 4200, 2.2, 1.5) * np.linspace(0, 1, n_(0.28)) ** 1.5 * 0.6, (tone(160, 60, 0.18) * ad(0.18, 0.002, 16), 0.27), (inst(8, [(79, 0, 0.3, 100), (86, 0, 0.3, 100)], 0.5) * 0.7, 0.27), (filt(noise(0.2), 2500) * ad(0.2, 0.002, 16) * 0.3, 0.27)), 0.2, 0.9), 0.7)
out('heal', room(mix(inst(46, [(67 + k, 0.05 * i, 0.5, 76) for i, k in enumerate([0, 5, 9, 12, 17])], 0.8), (inst(8, [(91, 0, 0.5, 80)], 0.6) * 0.6, 0.22)), 0.3, 1.2), 0.55)
out('hatch', mix(cut(drum(CLAVE, 0.1, 110), 0.05), (filt(noise(0.04), 1500, 6000) * ad(0.04, 0.001, 60), 0.02), (tone(1500, 2600, 0.07) * bell(0.07, 0.3) * 0.6, 0.14), (tone(1800, 3000, 0.07) * bell(0.07, 0.3) * 0.6, 0.24), (cut(inst(9, [(100, 0, 0.2, 80)], 0.4), 0.4) * 0.4, 0.3)), 0.55)
out('win', room(mix(inst(56, [(64, 0, 0.16, 104), (67, 0.17, 0.16, 104), (72, 0.34, 0.5, 112), (76, 0.34, 0.5, 100)], 1.3), inst(9, [(88, 0, 0.1, 80), (91, 0.17, 0.1, 80), (96, 0.34, 0.4, 96)], 1.3) * 0.5, (drum(CRASH, 1.0, 80) * 0.35, 0.34), (inst(47, [(48, 0, 0.3, 100)], 0.8) * 0.6, 0.34)), 0.25, 1.4), 0.7)
out('lose', room(cut(mix(inst(71, [(67, 0, 0.22, 90), (65, 0.24, 0.22, 86), (63, 0.48, 0.22, 82), (60, 0.72, 0.6, 80)], 1.5), inst(43, [(36, 0.72, 0.6, 80)], 1.5) * 0.6), 1.7), 0.25, 1.4), 0.6)
hum = tone(62, 62, 2.6, 'saw') * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t_(2.6))) * bell(2.6, 0.3, 0.8)
out('blimp', room(mix(filt(hum, None, 700) * 0.7, filt(noise(2.6), 200, 1400) * bell(2.6, 0.5, 1.2) * 0.35, (inst(14, [(72, 0, 0.5, 96), (79, 0.3, 0.8, 100)], 1.4) * 0.5, 0.05)), 0.2, 1.2), 0.6)
# ---------------------------------------------------------------- creature voices
def wob(d, rate, depth): return 1.0 - depth + depth * np.sin(2 * np.pi * rate * t_(d))
out('cry_growl', mix(sweep_bp(tone(120, 88, 0.36, 'saw') * wob(0.36, 31, 0.45), 600, 420, 3) * bell(0.36, 0.25, 1.2), tone(60, 46, 0.36) * bell(0.36, 0.3) * 0.5), 0.6)
out('cry_chirp', mix(tone(2300, 3400, 0.05) * bell(0.05, 0.3), (tone(2700, 3900, 0.06) * bell(0.06, 0.3), 0.09), (tone(2400, 3100, 0.04) * bell(0.04, 0.3) * 0.7, 0.19)), 0.4)
out('cry_hiss', mix(filt(noise(0.4), 3800, 9000) * bell(0.4, 0.15, 1.3), filt(noise(0.4), 1500, 3000) * bell(0.4, 0.2, 2.0) * 0.3), 0.4)
out('cry_bloop', mix(tone(260, 620, 0.09) * bell(0.09, 0.6, 1.2), (tone(340, 760, 0.07) * bell(0.07, 0.6, 1.2) * 0.8, 0.12)), 0.5)
out('cry_rumble', mix(filt(noise(0.6), None, 160) * bell(0.6, 0.3) * 2.0, tone(58, 44, 0.6) * wob(0.6, 9, 0.3) * bell(0.6, 0.3), filt(noise(0.3), 300, 900) * bell(0.3, 0.2, 2.0) * 0.25), 0.7)
out('cry_squeak', mix(tone(1500, 2500, 0.05) * bell(0.05, 0.4), (tone(2500, 1800, 0.07) * bell(0.07, 0.2), 0.05)), 0.4)
for name, (x, vol) in S.items():
    if only and name not in only: continue
    save_wav(f'{OUT}/{name}.wav', fade(x, 0.008), vol)
print(len(S), 'effects; longest', max((len(x) / SR, n) for n, (x, v) in S.items()))

# ---------------------------------------------------------------- ambience: beds that loop without a seam
def lfo(n, periods, phase=0.0): return 0.5 + 0.5 * np.sin(2 * np.pi * periods * np.arange(n) / n + phase)
def loop_filt(x, lo=None, hi=None):
    """Filter a loop so its two ends still meet: run it three times round and keep the middle."""
    return filt(np.tile(x, 3), lo, hi)[len(x):2 * len(x)]
def bed(d, lo, hi, gusts, depth=0.6):
    n = n_(d); x = loop_filt(rs.uniform(-1, 1, n), lo, hi); return x * (1 - depth + depth * lfo(n, gusts) * lfo(n, gusts * 2 + 1, 1.3))
def scatter(n, sounds, count, lo=0.3, hi=1.0, seed=1):
    r = np.random.RandomState(seed); o = np.zeros(n)
    for i in range(count):
        s = sounds[r.randint(len(sounds))] * r.uniform(lo, hi); at = r.randint(0, n); idx = (at + np.arange(len(s))) % n; np.add.at(o, idx, s)
    return o
def amb(name, x, vol=0.5):
    if only and name not in only: return
    st = reverb(x, 0.18, 1.6, loop=True); st = st / (np.abs(st).max() + 1e-9) * vol; save_ogg(f'{OUT}/{name}.ogg', st, 3); print(name, '%.0f s' % (len(x) / SR))
tweets = [cut(inst(123, [(k, 0, d, 90)], d + 0.2), d + 0.3) for k in (72, 76, 79, 84) for d in (0.25, 0.5)]
chirps = [mix(tone(f, f * 1.4, 0.05) * bell(0.05, 0.3), (tone(f * 1.2, f * 1.6, 0.05) * bell(0.05, 0.3), 0.08)) for f in (2200, 2800, 3300)]
D = 24.0; N = n_(D)
amb('amb_field', bed(D, 150, 1200, 3, 0.7) * 0.5 + scatter(N, chirps + tweets, 9, 0.1, 0.3, 2))
amb('amb_forest', bed(D, 500, 4500, 4, 0.75) * 0.45 + bed(D, 100, 500, 2) * 0.3 + scatter(N, tweets + chirps, 22, 0.1, 0.35, 3))
cricket = np.concatenate([np.concatenate([tone(4300, 4300, 0.012) * bell(0.012, 0.5), np.zeros(n_(0.022))]) for _ in range(5)])
amb('amb_night', bed(D, 100, 700, 2, 0.6) * 0.3 + scatter(N, [cricket, cricket * 0.7], 70, 0.08, 0.22, 5) + scatter(N, [cut(inst(73, [(55, 0, 0.5, 60), (52, 0.6, 0.9, 56)], 1.6), 2.0)], 2, 0.2, 0.3, 6), 0.4)
drip = [tone(f, f * 0.7, 0.03) * ad(0.03, 0.001, 70) for f in (2400, 3100, 3900, 1800)]
amb('amb_rain', loop_filt(rs.uniform(-1, 1, N), 900, 9000) * (0.75 + 0.25 * lfo(N, 5)) * 0.5 + bed(D, 100, 500, 2) * 0.25 + scatter(N, drip, 260, 0.05, 0.3, 7), 0.5)
wave_ = (lfo(N, 4) ** 3); amb('amb_coast', loop_filt(rs.uniform(-1, 1, N), 200, 3500) * (0.15 + 0.85 * wave_) * 0.6 + loop_filt(rs.uniform(-1, 1, N), 3000, 9000) * (wave_ ** 2) * 0.2 + scatter(N, tweets[:2], 3, 0.05, 0.12, 8), 0.5)
cave_drip = [np.concatenate([d, np.zeros(n_(0.3))]) for d in drip]
x = bed(D, 40, 220, 2, 0.5) * 0.7 + tone(55, 55, D) * (0.5 + 0.5 * lfo(N, 3)) * 0.12 + scatter(N, cave_drip, 16, 0.2, 0.6, 9)
if not only or 'amb_cave' in only:
    st = reverb(x, 0.5, 3.2, loop=True); st = st / np.abs(st).max() * 0.5; save_ogg(f'{OUT}/amb_cave.ogg', st, 3); print('amb_cave')
