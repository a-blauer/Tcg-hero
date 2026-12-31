"""The film's music: the game's own theme, 120 beats a minute (a bar is two seconds), in the order of the film. Bars:
0-1 a harp on its own, while the first ink is ground  2-9 making and selling (light)  10-17 building and playing (fuller)  18-19 it stops  20-31 under the shop (minor, driven)  32 a held breath  33-40 home (everything)  41-44 the end.
Each part below is written two bars earlier than it is played: `LATE` moves them all along behind the opening."""
LATE = 2
import sys, os
sys.path.insert(0, '/home/claude/tcg-dig/art_src'); os.chdir('/home/claude/tcg-dig/art_src'); sys.argv = ['x', '_none_']
from synthkit import *
import re
src = open('gen_music.py').read(); src = src[:src.index('\ndef title():')]; exec(src)
def up(notes, by): return [(d + by if d is not None else None, t) for d, t in notes]
def key(s, root, mode): s.root = root; s.mode = MODES[mode]
VO = [(0, 46, 96, 40), (1, 48, 84, 64), (2, 73, 104, 70), (3, 32, 104, 64), (4, 9, 78, 92), (5, 71, 92, 50), (6, 47, 112, 64), (7, 60, 96, 56), (8, 56, 100, 76), (10, 43, 110, 64), (11, 52, 92, 60), (12, 45, 88, 84), (13, 14, 92, 44), (14, 116, 112, 64), (15, 42, 100, 58)]
PARTS = {}
def part(name, lufs, root=60, mode='major'):
    q = Song(120, 44, root, mode, seed=77)
    for ch, pr, vol, pan in VO: q.voice(ch, pr, vol, pan)
    q.voice(9, 0, 88, 64, True); PARTS[name] = (q, lufs); return q
s = part('intro', -19.0)
# ---- the opening: harp and plucked strings, a bass from the second bar on, and a run up into the tune
comp(s, 0, 0, [0, 4], 'arp8', 0, 74); comp(s, 12, 0, [0, 4], 'pizz', 0, 54); comp(s, 3, 1, [4], 'bass2', -2, 84); s.drums(9, 0, {SHAKER: 'x-x-x-x-'}, 54); s.drums(9, 1, {SHAKER: 'x-x-x-x-', RIM: '..x...x.'}, 60)
for i in range(5): s.note(2, 5.5 + i * .5, .46, s.p(i - 3, 1), 66 + i * 7)
s = part('make', -17.5)
# ---- making and selling: harp, bass, flute; a light hand on the drums from the third bar on
comp(s, 0, 0, CH_A, 'arp8', 0, 76); comp(s, 3, 0, CH_A, 'bass2', -2, 90); comp(s, 12, 0, CH_A, 'pizz', 0, 58); s.line(2, 0, A, 1, 98)
s.drums(9, 0, {CRASH: 'x.......'}, 50)
for k in range(8): s.drums(9, k, {SHAKER: 'x-x-x-x-', TAMB: '..x...x.', **({KICK: 'x...x...', RIM: '..x...x.'} if k >= 2 else {})}, 66)
s.drums(9, 7, {SNARE: '........x.x.xxxx'}, 62)
s = part('build', -15.0)
# ---- building and playing: the second half of the tune, strings under it, bells over it
comp(s, 0, 8, CH_B, 'arp16', 0, 58); comp(s, 1, 8, CH_B, 'pad', 0, 70); comp(s, 3, 8, CH_B, 'bass2', -2, 100); comp(s, 12, 8, CH_B, 'pizz', 0, 70); s.line(5, 32, B, 0, 102); s.line(2, 32, B, 1, 84); s.line(4, 32, B, 1, 60)
s.drums(9, 8, {CRASH: 'x.......'}, 76)
for k in range(8, 16): s.drums(9, k, {KICK: 'x..x..x.x..x....', SNARE: '....x.......x..-', HAT: 'x-x-x-x-x-x-x-x-', TAMB: '..x...x...x...x.'}, 74)
s.drums(9, 15, {TOM_H: '........x.x.....', TOM_L: '............x.xx'}, 84); s.line(8, 32 + 28, [(4, 1), (5, 1), (6, 2)], 0, 80)
# ---- it stops: one low blow, a bell, a held note underneath; then a roll
s = part('stop', -20.0, 57, 'minor'); s.note(6, 64, 2, s.p(0, -2), 112); s.note(10, 64, 7.5, s.p(0, -2), 84); s.note(13, 64, 4, s.p(0, 0), 78); s.note(13, 68, 4, s.p(-2, 0), 66); s.note(15, 66, 5.5, s.p(2, -1), 60); s.note(14, 64, 1, 36, 104)
for i in range(8): s.note(6, 70 + i * .25, .25, s.p(0, -2), 46 + i * 8)
# ---- under the shop: low strings walking, then the theme hammered out by brass over a driven pulse
cha = [0, 5, 3, 6, 0, 5, 6, 0]; s = part('dig', -16.5, 57, 'minor')
for i, c in enumerate([0, 5, 3, 4]):
    b0 = (18 + i) * 4
    for k, dg in enumerate([c, c, c + 2, c + 4, c + 4, c + 2, c + 1, c]): s.note(10, b0 + k * .5, .42, s.p(dg, -1), 90 - (12 if k % 2 else 0)); s.note(15, b0 + k * .5, .42, s.p(dg, 0), 66 - (12 if k % 2 else 0))
    [s.note(11, b0, 4.05, q, 50 + i * 6) for q in s.chord(c, 3, 0)]
    s.note(14, b0, 1, 36, 100); s.note(14, b0 + 2.5, .5, 38, 72); s.note(14, b0 + 3, .5, 38, 84); s.drums(9, 18 + i, {HAT: 'x-x-x-x-x-x-x-x-', KICK: 'x.......x.x.....'}, 60 + i * 6)
s.line(7, 72, [(2, 1), (4, 1), (7, 2), (6, 1), (5, 1), (2, 2), (3, 1), (5, 1), (7, 1), (8, 1)], 0, 84); s.drums(9, 21, {SNARE: '....x...x.x.xxxx', TOM_L: '............x.xx'}, 84)
s = part('fight', -13.2, 57, 'minor')
for i, c in enumerate(cha):
    b0 = (22 + i) * 4; t = s.chord(c, 3, 0)
    [s.note(11, b0, 4.05, q, 76) for q in t]
    for k in range(16): s.note(1, b0 + k * .25, .2, t[0] if k % 4 != 2 else t[2], 80 - (14 if k % 2 else 0))
    for k in range(8): s.note(10, b0 + k * .5, .4, s.p(c, -2), 100 - (12 if k % 2 else 0)); s.note(12, b0 + k * .5, .25, t[k % 3] + 12, 60)
    s.drums(9, 22 + i, {KICK: 'x.x...x.x.x...x.', SNARE: '....X.......X..x', HAT: 'x.x.x.x.x.x.x.x.'}, 84)
    if i % 4 == 3: s.drums(9, 22 + i, {TOM_H: '........x.x.....', TOM_L: '............xxx.'}, 94)
    if i % 4 == 0: s.drums(9, 22 + i, {CRASH: 'x.......'}, 96); s.note(6, b0, 1.5, s.p(0, -1), 112)
s.line(8, 88, A, 0, 108, .84); s.line(7, 88, up(A, -2), 0, 94, .84)
# ---- a held breath
s = part('breath', -16.0, 57, 'minor'); s.note(6, 120, 3, s.p(0, -2), 118); s.note(14, 120, 1, 36, 112); s.drums(9, 30, {CRASH: 'x.......'}, 100); [s.note(11, 120, 3.2, q, 70) for q in s.chord(0, 3, 0)]; s.note(13, 121, 3, s.p(4, 0), 70)
key(s, 62, 'major'); [s.note(0, 122.5 + i * .125, .5, s.p(i, 0), 62 + i * 3) for i in range(12)]; s.drums(9, 30, {SNARE: '............xxxx'}, 70)
# ---- home: everything, a step higher than it began
s = part('home', -12.8, 62)
comp(s, 0, 31, CH_A, 'arp16', 0, 62); comp(s, 1, 31, CH_A, 'pad', 0, 84); comp(s, 3, 31, CH_A, 'bass2', -2, 104); comp(s, 12, 31, CH_A, 'pizz', 0, 76); s.line(8, 124, A, 0, 104); s.line(2, 124, A, 1, 96); s.line(7, 124, up(A, -2), 0, 86); s.line(4, 124, A, 1, 62)
for k in range(31, 39):
    s.drums(9, k, {KICK: 'x..x..x.x..x..x.', SNARE: '....X.......X...', HAT: 'x-x-x-x-x-x-x-x-', TAMB: '..x...x...x...x.'}, 80)
    if (k - 31) % 4 == 0: s.drums(9, k, {CRASH: 'x.......'}, 92); s.note(6, k * 4, 1.5, s.p(0, -2), 104)
s.drums(9, 38, {TOM_H: '........x.x.....', TOM_L: '............xxxx', SNARE: '....X...x.x.xxxx'}, 92)
# ---- the end
s = part('end', -14.5, 62); s.note(6, 156, 4, s.p(0, -2), 118); s.drums(9, 39, {CRASH: 'x.......', KICK: 'x.......'}, 108)
for q in s.chord(0, 3, 0): s.note(1, 156, 9, q, 92); s.note(11, 156, 8, q, 74); s.note(7, 156, 8, q - 12, 86)
s.note(8, 156, 7, s.p(0, 1), 100); s.note(3, 156, 6, s.p(0, -2), 104); s.note(4, 156, 4, s.p(0, 2), 80); s.note(13, 156, 6, s.p(0, 0), 84)
[s.note(0, 156 + i * .25, 1.5, s.p([0, 2, 4, 7, 9, 11, 14][i], 0), 80 - i * 4) for i in range(7)]; s.note(4, 160, 4, s.p(4, 1), 58); s.note(4, 162, 4, s.p(7, 1), 50)

from scipy.signal import lfilter, butter, sosfilt
def weigh(x):                                                      # how loud it is heard (ITU-R BS.1770)
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]; return lfilter(b2, a2, lfilter(b1, a1, x, axis=0), axis=0)
def lufs(x):
    y = weigh(x); n = int(.4 * SR); h = n // 4; p = np.array([(y[i:i + n] ** 2).mean(0).sum() for i in range(0, max(1, len(y) - n), h)]); l = -.691 + 10 * np.log10(p + 1e-12)
    g = p[l > -70]; t = -.691 + 10 * np.log10(g.mean()) - 10; return -.691 + 10 * np.log10(p[l > max(-70, t)].mean())
SPAN = dict(make=(0, 8), build=(8, 16), stop=(16, 18), dig=(18, 22), fight=(22, 30), breath=(30, 31), home=(31, 39), end=(39, 43)); SPAN = {n: (a + LATE, b + LATE) for n, (a, b) in SPAN.items()}; SPAN['intro'] = (0, LATE); L = (44 + LATE) * 2 * SR
for n, (q, lv) in PARTS.items():
    if n != 'intro': q.ev = [(t + LATE * 2.0,) + tuple(r) for t, *r in q.ev]
def raw(q):
    syn = tinysoundfont.Synth(samplerate=SR); sf = syn.sfload(SF2)
    for ch, (preset, vol, pan, dr) in q.inst.items(): syn.program_select(ch, sf, 128 if dr else 0, preset, dr); syn.control_change(ch, 7, vol); syn.control_change(ch, 10, pan)
    out = []; pos = 0
    for t, st, ch, k, v in sorted(q.ev, key=lambda e: (e[0], e[1])):
        at = min(L, int(t * SR))
        if at > pos: out.append(np.frombuffer(bytes(syn.generate(at - pos)), dtype=np.float32).reshape(-1, 2).copy()); pos = at
        if st: syn.noteon(ch, k, v)
        else: syn.noteoff(ch, k)
    if pos < L: out.append(np.frombuffer(bytes(syn.generate(L - pos)), dtype=np.float32).reshape(-1, 2).copy())
    return np.concatenate(out)[:L].astype(np.float64)
import tinysoundfont
low = butter(2, 48, btype='high', fs=SR, output='sos'); mix = np.zeros((L, 2)); STEMS = {}
import copy
CH = dict(harp=0, strings=1, flute=2, bass=3, bells=4, clarinet=5, timpani=6, horn=7, trumpet=8, drums=9, lows=10, choir=11, plucked=12, tubular=13, taiko=14, cello=15)
HOW = dict(                                                        # how loud each instrument is heard within its part
    intro=dict(harp=-4, plucked=-9, drums=-12, bass=-10, flute=-9),
    make=dict(flute=-4, harp=-7, bass=-9, drums=-11, plucked=-13),
    build=dict(clarinet=-5, flute=-9, strings=-9, harp=-11, bass=-9, drums=-7, plucked=-13, bells=-15, trumpet=-9),
    stop=dict(timpani=-1, cello=-7, lows=-6, taiko=-8, tubular=-11),
    dig=dict(taiko=-5, lows=-5, cello=-6, drums=-9, choir=-10, horn=-7),
    fight=dict(trumpet=-5, horn=-8, drums=-5, timpani=-9, lows=-8, strings=-8, choir=-12, plucked=-16),
    breath=dict(harp=-3, timpani=-6, drums=-9, taiko=-9, choir=-8, tubular=-10),
    home=dict(trumpet=-5, flute=-10, strings=-8, harp=-12, bass=-9, drums=-6, plucked=-13, horn=-10, bells=-14, timpani=-11),
    end=dict(trumpet=-7, strings=-5, horn=-8, harp=-6, bass=-8, choir=-9, timpani=-8, drums=-10, tubular=-12, bells=-12))
def blend(n, q):
    a, b = [int(v * 2 * SR) for v in SPAN[n]]; o = np.zeros((L, 2))
    for nm, lv in HOW[n].items():
        z = copy.copy(q); z.ev = [e for e in q.ev if e[2] == CH[nm]]; y = sosfilt(low, raw(z), axis=0); o += y * 10 ** ((lv - lufs(y[a:b])) / 20)
    left = set(e[2] for e in q.ev) - set(CH[k] for k in HOW[n]); assert not left, (n, left); return o
for n, (q, want) in PARTS.items():
    y = reverb(blend(n, q), 0.24, 2.0)[:L]; a, b = [int(v * 2 * SR) for v in SPAN[n]]; y *= 10 ** ((want - lufs(y[a:b])) / 20); STEMS[n] = y; mix += y
def limit(x, top=0.89, look=.004, back=.12):                       # peaks are turned down before they come, never cut off
    pk = np.abs(x).max(1); from scipy.ndimage import maximum_filter1d, uniform_filter1d
    n = int(look * SR); g = np.minimum(1.0, top / np.maximum(1e-9, maximum_filter1d(pk, 2 * n + 1))); k = np.exp(-1 / (back * SR)); o = np.empty_like(g); c = 1.0
    for i, v in enumerate(g): c = v if v < c else 1 - (1 - c) * k if 1 - (1 - c) * k < v else v; o[i] = c
    return x * uniform_filter1d(o, n)[:, None]
x = limit(mix); print('turned down by %.1f dB at most' % (20 * np.log10(np.abs(mix).max() / .89)))
from scipy.io import wavfile; wavfile.write('/tmp/film/score.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); print('score %.1f s peak %.2f, %.1f LUFS in all' % (len(x) / SR, np.abs(x).max(), lufs(x)))
for n, (a, b) in SPAN.items(): print('%-7s %.1f' % (n, lufs(x[int(a * 2 * SR):int(b * 2 * SR)])))
