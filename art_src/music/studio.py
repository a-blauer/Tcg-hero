"""From notes to sound (2.3.0). Every instrument is a set of recordings (bank.py). A note takes the recording nearest to it, played in tune, at the loudness of its layer; notes of a line
run into one another (legato); held notes swell and settle; everyone has a seat in the room, and the room is one for all of them. At the end the whole is balanced, made as loud as every other
song (LUFS) and wrapped round, so that what still rings at the end is heard at the start and it can go on for ever without a seam."""
import os, numpy as np
from numba import njit
from scipy.signal import fftconvolve, butter, sosfilt, sosfiltfilt
from scipy.ndimage import minimum_filter1d, uniform_filter1d
SR = 44100
BANK = os.environ.get('MUSIC_BANK', '/home/claude/samples/bank')

# name in the bank: [how soon it is there when it follows on (s), release (s), how much a held note swells, human timing (ms)]; what is not listed is struck or plucked and rings
HELD = {'violins': (.10, .38, .15, 3.6), 'violas': (.10, .38, .15, 3.6), 'cellos': (.10, .40, .14, 3.6), 'bass': (.08, .32, .12, 2.8), 'violin': (.07, .24, .14, 2.8), 'flute': (.045, .14, .16, 2.4), 'flute_plain': (.045, .14, .16, 2.4), 'piccolo': (.04, .12, .12, 2.4),
    'oboe': (.045, .13, .16, 2.4), 'clarinet': (.045, .14, .18, 2.4), 'bassoon': (.05, .14, .14, 2.8), 'horn': (.06, .26, .20, 3.2), 'trumpet': (.05, .18, .14, 2.4), 'trombone': (.06, .22, .16, 3.2), 'tuba': (.06, .22, .10, 3.2), 'recorder': (.05, .14, .10, 2.4), 'ocarina': (.05, .14, .10, 2.4),
    'psaltery': (.08, .5, .15, 3.2), 'vibes_bowed': (.2, 1.2, .2, 4), 'violins_trem': (.12, .3, .2, 3.6), 'violas_trem': (.12, .3, .2, 3.6), 'cellos_trem': (.12, .3, .2, 3.6), 'organ': (.05, .3, 0, 2)}
RING = {'harp': 1.3, 'concert_harp': 1.3, 'guitar': .35, 'piano': .30, 'tranh': .6, 'strumstick': .35, 'marimba': .8, 'vibes': 1.0, 'glock': 1.6, 'chimes': 1.8, 'tubes': 2.5, 'kalimba': .9, 'kalimba_low': .9, 'mbira': .9, 'balafon': .6, 'xylo': .5, 'psaltery_pluck': 1.2, 'bass_pizz': .25, 'timpani': 1.2}      # how long it takes to go quiet once it is let go
SOFT = {'violins': [('hs', 3800, -6), ('pk', 2700, -4.5)], 'violas': [('hs', 3600, -5), ('pk', 2500, -3.5)], 'cellos': [('hs', 3500, -3.5), ('pk', 2400, -1.5)], 'violin': [('hs', 3600, -8), ('pk', 2700, -5), ('pk', 1200, -1.5)], 'violins_spic': [('hs', 4000, -7), ('pk', 2800, -4)], 'violas_spic': [('hs', 4000, -5), ('pk', 2600, -2.5)], 'cellos_spic': [('hs', 4000, -4), ('pk', 2400, -1.5)],
    'violins_trem': [('hs', 3600, -8), ('pk', 2600, -4)], 'violas_trem': [('hs', 3600, -6), ('pk', 2500, -2)], 'cellos_trem': [('hs', 3600, -5), ('pk', 2400, -2)], 'oboe': [('hs', 4200, -3), ('pk', 1500, -2.5), ('pk', 3000, -2)], 'oboe_stac': [('hs', 4200, -3), ('pk', 1500, -2.5), ('pk', 3000, -2)], 'flute': [('hs', 6000, -2), ('pk', 2600, -1.5)], 'piccolo': [('hs', 5000, -6), ('pk', 3000, -4)], 'trumpet': [('hs', 3800, -9), ('pk', 2500, -4)], 'trumpet_stac': [('hs', 3800, -9), ('pk', 2500, -4)], 'trombone': [('hs', 3200, -4)], 'trombone_stac': [('hs', 3200, -4)],
    'psaltery': [('hs', 4200, -20), ('hs', 6000, -12), ('pk', 2800, -4)], 'psaltery_pluck': [('hs', 5000, -9), ('pk', 3200, -5)], 'tranh': [('hs', 4500, -4), ('pk', 2800, -2)], 'strumstick': [('hs', 4000, -5), ('pk', 2500, -3)], 'guitar': [('hs', 5000, -2)], 'piano': [('hs', 3200, -4)], 'glock': [('hs', 7000, -6)], 'tubes': [('hs', 4000, -5)], 'vibes_bowed': [('hs', 4000, -5)],
    'ocarina': [('pk', 1000, -2)], 'xylo': [('hs', 5000, -3)], 'mbira': [('hs', 3800, -9)], 'clarinet_stac': [('hs', 4000, -4)]}      # bowed and blown edges taken off: nothing in the music may be harsh ("theres a string instrument in that song thats a bit too harsh and loud")
LOWCUT = {'violins': 190, 'violas': 120, 'violin': 190, 'flute': 230, 'oboe': 220, 'clarinet': 140, 'glock': 500, 'harp': 60, 'guitar': 80, 'vibes': 150, 'psaltery': 350, 'ocarina': 400, 'piccolo': 400, 'chimes': 200, 'tranh': 110, 'kalimba': 180, 'strumstick': 110}

@njit(cache=True)
def _play(out, x, at, ratio, n, g, env, pan_l, pan_r):
    """A recording added to a track, at another pitch (four-point interpolation)."""
    m = x.shape[0]; e = env.shape[0]
    for i in range(n):
        j = at + i
        if j >= out.shape[0]: break
        if j < 0: j += out.shape[0]
        p = i * ratio; k = int(p); f = p - k
        if k + 2 >= m: break
        km = k - 1 if k > 0 else 0; ev = env[i] * g if i < e else 0.0
        for c in range(2):
            a, b, d, q = x[km, c], x[k, c], x[k + 1, c], x[k + 2, c]
            v = b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - q + f * (3 * (b - d) + q - a)))
            out[j, c] += v * ev * (pan_l if c == 0 else pan_r)

def speaks(x):
    """How long a recording takes until the note is there (s): a violin section needs a quarter of a second, a harp nothing. It is played that much early, as players do."""
    e = np.sqrt(uniform_filter1d((x[:int(.8 * SR)] ** 2).mean(axis=1), 441) + 1e-12); n = int(.6 * SR); return float(np.argmax(e > e[:n].max() * .56)) / SR
class Inst:
    _got = {}
    def __new__(cls, name):
        if name not in cls._got: o = object.__new__(cls); o.load(name); cls._got[name] = o
        return cls._got[name]
    def load(s, name):
        d = np.load(BANK + '/%s.npz' % name); s.name = name; s.keys, s.lays, s.cents, s.cut, s.held = d['keys'], d['lays'], d['cents'], d['cut'], bool(d['held']); s.data = d['data'].astype(np.float32) * (float(d['gain']) / 32767); s.n = int(s.lays.max()) + 1; s.rr = {}; s.on = [float(v) for v in d['on']] if 'on' in d.files else [speaks(s.data[s.cut[i]:s.cut[i + 1]]) for i in range(len(s.keys))]
    def pick(s, key, vel):
        """The recording for a key at a loudness (1 to 127): the right layer first, then the nearest pitch, and where a note was recorded more than once, not the same one twice running."""
        want = min(s.n - 1, int(max(0.0, (vel - 34) / 80.0) * s.n)); cost = np.abs(s.keys + s.cents / 100 - key) + 2.6 * np.abs(s.lays - want) + (s.keys < key - 7) * 2.0; top = int(cost.argmin()); near = np.flatnonzero((cost <= cost[top] + .3) & (s.keys == s.keys[top]) & (s.lays == s.lays[top])); q = s.rr.get(key, -1) + 1; s.rr[key] = q; i = int(near[q % len(near)])
        r = 2.0 ** ((key - s.keys[i] - s.cents[i] / 100) / 12); return s.data[s.cut[i]:s.cut[i + 1]], r, s.on[i] / r

def longer(x, need):
    """A held recording made as long as it must be: its steady middle goes round, each time faded into itself."""
    if len(x) >= need: return x
    a, b = int(len(x) * .35), int(len(x) * .80); f = min(int(.45 * SR), (b - a) // 3); loop = x[a:b]; out = [x[:b]]; have = b; r = np.sqrt(np.linspace(0, 1, f))[:, None].astype(np.float32); tail = x[b:]
    parts = x[:b].copy()
    while len(parts) < need:
        nxt = loop.copy(); parts[-f:] = parts[-f:] * r[::-1] + nxt[:f] * r; parts = np.concatenate([parts, nxt[f:]])
    return parts

@njit(cache=True, fastmath=True)
def _chain(x, so):
    """A chain of second order filters over both sides of a track."""
    n = x.shape[0]; m = so.shape[0]; z = np.zeros((m, 2, 2))
    for i in range(n):
        for c in range(2):
            v = float(x[i, c]) + 1e-20                # (never down to the very smallest numbers: they take a hundred times as long)
            for j in range(m):
                w = so[j, 0] * v + z[j, c, 0]; z[j, c, 0] = so[j, 1] * v - so[j, 4] * w + z[j, c, 1]; z[j, c, 1] = so[j, 2] * v - so[j, 5] * w; v = w
            x[i, c] = v
    return x
def _band(b):
    """Shelves and bells: ('hs' high shelf | 'ls' low shelf | 'pk' bell, hertz, dB[, width])."""
    kind, f, db = b[:3]; A = 10 ** (db / 40); w = 2 * np.pi * f / SR; cw, sw = np.cos(w), np.sin(w)
    if kind == 'pk': al = sw / (2 * (b[3] if len(b) > 3 else .9)); B = [1 + al * A, -2 * cw, 1 - al * A]; D = [1 + al / A, -2 * cw, 1 - al / A]
    else:
        al = sw / 2 * np.sqrt(2.0); q = 2 * np.sqrt(A) * al; g = 1 if kind == 'hs' else -1
        B = [A * ((A + 1) + g * (A - 1) * cw + q), -2 * g * A * ((A - 1) + g * (A + 1) * cw), A * ((A + 1) + g * (A - 1) * cw - q)]; D = [(A + 1) - g * (A - 1) * cw + q, 2 * g * ((A - 1) - g * (A + 1) * cw), (A + 1) - g * (A - 1) * cw - q]
    return [B[0] / D[0], B[1] / D[0], B[2] / D[0], 1.0, D[1] / D[0], D[2] / D[0]]
def eq(x, bands, lo=None, hi=None, n=2):
    """Bands one after another, and what lies under lo and over hi taken off."""
    so = [_band(b) for b in bands] + ([r for r in butter(n, lo, 'high', fs=SR, output='sos')] if lo else []) + ([r for r in butter(n, hi, 'low', fs=SR, output='sos')] if hi else []); y = np.array(x, copy=True); return _chain(y, np.array(so, float).reshape(-1, 6)) if so else y
def cut(x, lo=None, hi=None, n=2): return eq(x, [], lo, hi, n)

# ("Has the music been EQ'd?") What a finished song should have up there, in dB against its body (120 Hz to 2 kHz): the same for all of them, so that none is duller than the one before it.
# Only what is over 2 kHz is touched, and never by more than MOST: the harsh edge of the strings was taken off on purpose (SOFT), and it stays off.
BRIGHT = [(2000, 4000, -14.8), (4000, 8000, -21.2), (8000, 16000, -26.7)]; MOST = (-1.5, 3.5)
def bright(x):
    """How much there is in each of those bands."""
    n = 1 << 14; m = x.mean(axis=1); k = len(m) // n; P = np.zeros(n // 2 + 1)
    for i in range(0, k * n, n): P += np.abs(np.fft.rfft(m[i:i + n] * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / SR); e = lambda a, b: 10 * np.log10(P[(f >= a) & (f < b)].sum() + 1e-20); body = e(120, 2000); return [e(a, b) - body for a, b, _ in BRIGHT]
def fit(x):
    """The last touch on a whole song: two bells and a shelf, as much of each as brings it to BRIGHT."""
    g = np.zeros(3); y = x
    for k in range(4):
        g = np.clip(g + .8 * (np.array([t for *_, t in BRIGHT]) - bright(y)), *MOST); y = eq(x, [('pk', 2800, g[0], .8), ('pk', 5600, g[1], .8), ('hs', 9000, g[2])])
    globals()['LAST_FIT'] = [round(float(v), 1) for v in g]; return y

_rooms = {}
def room(T=2.0, dark=1.0, seed=5):
    """A hall of our own: a few first echoes off the walls, then a long soft tail that loses its highs sooner than its lows. T: how long it rings (s). dark: above 1 the walls are duller."""
    if (T, dark) in _rooms: return _rooms[(T, dark)]
    r = np.random.default_rng(seed); n = int((T * 1.35 + .1) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); base = r.standard_normal((n, 2)); common = r.standard_normal(n); base = base * .93 + common[:, None] * .37
    edges = [(40, 180, 1.18), (180, 420, 1.10), (420, 900, 1.0), (900, 1900, .90), (1900, 3800, .70 / dark), (3800, 7600, .48 / dark), (7600, 15000, .28 / dark)]
    for lo, hi, k in edges:
        b = sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), base, axis=0); out += b * np.exp(-6.91 * t / (T * k))[:, None] * (1.0 if hi < 1000 else .9)
    on = np.clip((t - .018) / .03, 0, 1) ** 1.2; out *= on[:, None]; out /= np.sqrt((out ** 2).sum(axis=0)).mean()
    early = np.zeros((n, 2))
    for k in range(14): at = .009 + .075 * ((k + r.random()) / 14) ** 1.2; g = .34 * (1 - k / 18) * r.choice([-1, 1]); side = r.random(); early[int(at * SR), 0] += g * (1 - .7 * side); early[int(at * SR), 1] += g * (.3 + .7 * side)
    early = cut(early, 160, 5200 / dark, 1); out = out * .86 + early * .5; out /= np.sqrt((out ** 2).sum(axis=0)).mean(); _rooms[(T, dark)] = out.astype(np.float32); return _rooms[(T, dark)]

# ------------------------------------------------------------------ how loud (ITU-R BS.1770)
def _kw(x):
    a = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1.0, -1.69065929318241, .73248077421585], [1.0, -2.0, 1.0, 1.0, -1.99004745483398, .99007225036621]]); return _chain(np.array(x, dtype=np.float64), a)      # (made for 48 kHz: a hair off at 44.1, the same for every song)
def lufs(x):
    y = _kw(x); h = int(.1 * SR); e = np.add.reduceat((y ** 2).sum(axis=1), np.arange(0, len(y) - h, h)); w = np.convolve(e, np.ones(4), 'valid') / (4 * h); l = -.691 + 10 * np.log10(w + 1e-12); g = w[l > -70]
    if len(g) == 0: return -99.0
    th = -.691 + 10 * np.log10(g.mean()) - 10; g = g[-.691 + 10 * np.log10(g) > th]; return float(-.691 + 10 * np.log10(g.mean()))
def loud(x, h=.1):
    """How loud every tenth of a second is (dB)."""
    y = _kw(x); n = int(h * SR); return -.691 + 10 * np.log10(np.add.reduceat((y ** 2).sum(axis=1), np.arange(0, len(y) - n, n)) / n + 1e-12)
def over(l):
    """The loudness of a stretch of those, the pauses left out."""
    e = 10 ** ((np.asarray(l) + .691) / 10); g = e[e > 1e-7]
    if len(g) == 0: return -99.0
    g = g[g > g.mean() * .1]; return float(-.691 + 10 * np.log10(g.mean()))
def short_lufs(x, win=3.0, hop=.5):
    y = _kw(x); e = np.cumsum(np.concatenate([[0], (y ** 2).sum(axis=1)])); w, h = int(win * SR), int(hop * SR); return np.array([-.691 + 10 * np.log10((e[min(len(e) - 1, i + w)] - e[i]) / w + 1e-12) for i in range(0, max(1, len(y) - w), h)])

def ride(x, k=.45):
    """A hand on the fader: quiet parts a little louder and loud ones a little softer (k of the way to the middle), slowly. In a game soft music goes under, and loud music is in the way."""
    y = _kw(x); h = int(.25 * SR); e = np.add.reduceat((y ** 2).sum(axis=1), np.arange(0, len(y), h)) / h; e = uniform_filter1d(e, 16, mode='wrap'); l = -.691 + 10 * np.log10(e + 1e-10); mid = np.median(l); g = np.clip((mid - l) * k, -6, 9); g = uniform_filter1d(g, 12, mode='wrap'); return x * (10 ** (np.interp(np.arange(len(x)), np.arange(len(g)) * h + h / 2, g) / 20))[:, None]
def glue(x, db=2.0, ratio=1.7):
    """A little of the loudest taken back, slowly, so that the whole breathes together."""
    m = np.sqrt(uniform_filter1d((x ** 2).mean(axis=1), 2205, mode='wrap') + 1e-12); l = 20 * np.log10(m + 1e-9); th = np.percentile(l, 92) - db * 2.2; over = np.maximum(0, l - th) * (1 - 1 / ratio)
    sos = butter(1, 2.2, 'low', fs=SR / 64, output='sos'); c = sosfiltfilt(sos, over[::64]); g = np.interp(np.arange(len(x)), np.arange(len(c)) * 64, c); return x * (10 ** (-np.minimum(g, db * 2) / 20))[:, None]
def limit(x, top=.89):
    """No peak above `top`: the gain steps down just before it and comes back softly."""
    p = np.abs(x).max(axis=1); need = np.minimum(1.0, top / np.maximum(p, 1e-9))
    if need.min() >= 1.0: return x
    w = int(.006 * SR); g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1), 2 * w + 1); rel = np.copy(g); k = np.exp(-1 / (.12 * SR)); rel = _rel(rel, k); return x * np.minimum(rel, g)[:, None]
@njit(cache=True)
def _rel(g, k):
    v = 1.0; out = np.empty_like(g)
    for i in range(len(g)): v = g[i] if g[i] < v else 1 - (1 - v) * k; out[i] = v
    return out

# ------------------------------------------------------------------ a track: one player, or a section
LOUDER = 2.1                   # how much louder a note is for being struck harder
VOICE = -4.6                   # a track asked to be at least this loud is a voice: its level is what its notes at 82 have, so that a few soft answers stay soft
class Track:
    def __init__(s, inst, vol=0.0, pan=0.0, far=.3, width=.8, eq=(), legato=None, take=None):
        """vol: how loud it is heard where it plays, measured, against the tune (a tune is 0, what goes along with it -6 to -9, held chords -11 to -15); pan from -1 to 1; far: how much of the room is heard of it, 0 to 1; width: of the recording's own two sides."""
        s.inst, s.vol, s.pan, s.far, s.width, s.eq, s.legato, s.notes, s.dyn = inst, vol, pan, far, width, list(eq), legato, [], []
    def note(s, t, d, key, vel, slur=False, short=False): s.notes.append([t, d, key, vel, slur, short])

def render(tracks, length, tail=5.0, T=2.0, dark=1.0, wet=1.0, target=-18.0, stems=None, seed=1, air=0.0, hold=.45):
    """tracks: {name: Track} with notes in seconds (drums: key is a name in the kit). length: where it goes round (s). Returns the song, its two sides, ready to loop."""
    rng = np.random.default_rng(seed); N = int(round(length * SR)); n_all = N + int(tail * SR); dry = np.zeros((n_all, 2), np.float32); send = np.zeros((n_all, 2), np.float32); info = {}
    for name, tr in tracks.items():
        if not tr.notes: continue
        buf = np.zeros((n_all, 2), np.float32); kit = tr.inst == 'kit'; ang = (np.clip(tr.pan, -1, 1) + 1) * np.pi / 4; L, R = np.cos(ang) * 1.3, np.sin(ang) * 1.3; notes = sorted(tr.notes, key=lambda q: q[0]); inst = None if kit else Inst(tr.inst); held = not kit and inst.held; at_, rel_, swell, jit = HELD.get(tr.inst, (.0, RING.get(tr.inst, .3), 0, 7))
        # a line is played on one loudness of recordings from its first note to its last (a clarinet that changes from one to another in the middle sounds like two)
        line = [q[3] for q in notes]; i = 0
        while held and i < len(notes):
            j = i + 1
            while j < len(notes) and notes[j][4]: j += 1
            line[i:j] = [float(np.mean([q[3] for q in notes[i:j]]))] * (j - i); i = j
        last_end, last_key = -9.0, -1
        for i, (t, d, key, vel, slur, short) in enumerate(notes):
            vel = float(np.clip(vel, 8, 127)); g = (vel / 90.0) ** LOUDER; tj = t + float(np.clip(rng.normal(0, jit if not kit else 2.5), -8, 8)) / 1000; at = int(tj * SR)
            if kit:
                x, r, on = drum(key, vel, rng); n = len(x); env = np.ones(n, np.float32); _play(buf, x, at - int(on * SR), r, int(n / r) - 3, g, env, L, R); continue
            x, r, on = inst.pick(key, line[i])
            if held:
                # a note is there on the beat: however long a section takes to speak, its recording is begun so far in that it stands when it should ("some of the notes slip")
                leg = slur and t - last_end < .06 and key != last_key; follows = i + 1 < len(notes) and notes[i + 1][4] and notes[i + 1][0] - t - d < .06 and notes[i + 1][2] != key
                ahead = min(on, at_ * (.8 if leg else 1.5)); skip = int((on - ahead) * r * SR) if len(x) > 1.2 * SR else 0; ahead = ahead if skip or on <= ahead else on
                rel = at_ * 1.3 if follows else rel_ * (.55 if short else 1.0); d = d + ahead + (at_ * .3 if follows else 0.0); at -= int(ahead * SR); n = int((d + rel) * SR); x2 = longer(x[skip:], int(n * r) + 8); k = np.arange(n) / SR; a = max(.012, ahead * (1.0 if leg else .8) if skip else .012)
                env = np.sin(np.clip(k / a, 0, 1) * np.pi / 2) ** (1.0 if leg else 1.3); body = np.clip(k / max(d, .05), 0, 1); deep = swell * np.clip((d - .5) / 1.2, 0, 1); env = env * (1 - deep * .55 + deep * np.sin(np.pi * body ** .8)); off = k > d; env[off] *= np.cos(np.clip((k[off] - d) / rel, 0, 1) * np.pi / 2) ** (1.0 if follows else 1.6); last_end, last_key = t + d - ahead, key; _play(buf, x2, at, r, n, g, env.astype(np.float32), L, R)
            else:
                n = int(len(x) / r) - 3; at -= int(min(on * .85, .1) * SR); off = int((max(.02, d) + on) * SR); env = np.ones(max(n, 1), np.float32)
                if off < n: k = np.arange(n - off) / SR; env[off:] = np.exp(-k * 5.5 / rel_)
                _play(buf, x, at, r, n, g, env, L, R)
        if tr.dyn:                                                         # louder and softer along the song: [(second, dB)...]
            ts, db = zip(*tr.dyn); buf *= (10 ** (np.interp(np.arange(0, n_all, 64) / SR, ts, db) / 20)).repeat(64)[:n_all, None].astype(np.float32)
        y = eq(buf, list(SOFT.get(tr.inst, [])) + tr.eq + ([('hs', 5500, -6 * (tr.far - .35))] if tr.far > .35 else []), LOWCUT.get(tr.inst, 32 if not kit else 36))      # (the farther away, the duller)
        if tr.width < 1: m = y.mean(axis=1, keepdims=True); bal = np.array([[L, R]]) / 1.3 * 1.414; y = y * tr.width + m * (1 - tr.width) * bal
        soft = 0.0
        if tr.vol >= VOICE and not kit: w = np.array([min(d, 4.0) for t, d, *_ in notes]); g2 = np.array([(np.clip(v, 8, 127) / 82.0) ** (2 * LOUDER) for t, d, k, v, *_ in notes]); soft = 1.5 + 10 * np.log10((w * g2).sum() / w.sum())      # (and a voice stands a little before the rest)
        y = (y * 10 ** ((tr.vol + soft - 20 - lufs(y)) / 20)).astype(np.float32); dry += y * (1 - .35 * tr.far); send += y * (.10 + .95 * tr.far); info[name] = loud(y) if stems is not None else None; del buf, y
    wetsig = np.stack([fftconvolve(send[:, c], room(T, dark)[:, c])[:n_all] for c in range(2)], axis=1) * .62 * wet; x = dry + cut(wetsig, 140); x = np.concatenate([x[:N] + np.pad(x[N:], ((0, max(0, N - (n_all - N))), (0, 0)))[:N]]) if n_all > N else x
    x = eq(x.astype(np.float64), [('pk', 320, -1.0, .7), ('hs', 9000, 1.0 + air)], 30); x = fit(x); x = ride(x, hold); x = glue(x); g = 10 ** ((target - lufs(x)) / 20); globals()['LAST_GAIN'] = g; x = limit(x * g); x *= 10 ** (min(0.0, target - lufs(x)) / 20)
    if stems is not None:
        for k, y in info.items(): stems[k] = y + 20 * np.log10(g)      # (not the sound of each, which would be a great deal: how loud it is in every tenth of a second)
    return x

_kit = None
def drum(name, vel, rng):
    """One stroke on a drum: the recording, how it is turned, and how long it takes to speak (a cymbal that swells is there at its loudest)."""
    global _kit
    if _kit is None:
        d = np.load(BANK + '/kit.npz'); _kit = {}
        for k in d.files: n, l, r = k.split('|'); x = d[k].astype(np.float32) / 32767 * .5; on = float(np.argmax(uniform_filter1d((x ** 2).mean(axis=1), 8820))) / SR if n.startswith('swell') else 0.0 if n in ('belltree', 'chime_up', 'chime_down', 'sea', 'guiro', 'tamb_r', 'bass_roll') else min(speaks(x), .12); _kit.setdefault(n, {}).setdefault(int(l), []).append((x, on))
    q = _kit[name]; ls = sorted(q); want = ls[min(len(ls) - 1, int(max(0, (vel - 30) / 85) * len(ls)))]; takes = q[want]; x, on = takes[int(rng.integers(len(takes)))]; return x, 2 ** (rng.normal(0, .18) / 12), on
