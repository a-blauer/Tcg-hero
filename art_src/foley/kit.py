"""1.30: the game's own sounds, built from recordings of real things.

The player asked for sounds that no other game has ("we have a lot of sound effects that are stereotypical ... we need to remake any sounds from scratch so theyre unique to our
game"). So nothing here is an oscillator beep, a rising chime or a filtered-noise swoosh. Everything starts as a recording of wood, metal, skin, seeds, reed or string being
struck, scraped, shaken, plucked or bowed, or of paper, tools, bottles and cloth at work, and is cut, pitched, layered and shaped here into what is heard. Two collections,
both given to the public domain (CC0): the Versilian Community Sample Library (instruments of all kinds) and Ben Burnes' packs (abstractionmusic.com: books, paper and writing, a
paper cutter, bottles, a pull saw, a toolbox, small mechanisms, knives, a melon, swishes, a cello).
The world of the sounds: a print shop in an old town. Wood, paper, brass type, cloth, stone, hand drums. What has to be a tune is played on a few instruments that belong
together: thumb pianos, a balafon, a folk harp, small bells (tunes.py).

rec(name) is a recording from its first sound on, bit(name, t, d) a piece out of the middle of one, note(family, midi) a note on one of the instruments. Where they are: FOLEY_REC
(folders, with a colon between), from
    git clone --depth 1 https://github.com/sgossner/VCSL
    git clone --depth 1 https://github.com/lavenderdotpet/CC0-Public-Domain-Sounds   (only the folders "bb - ..." and "Micro Pack - ...")
Those in use are kept, cut short, in rec/ beside this file, so that the set can be rendered without either."""
import os, sys, wave, glob, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__))
from kit90 import *                                                       # the filters, envelopes and mixing of the old kit (art_src/sfx90/kit.py)

under = lp                                                                 # takes off what lies over f, exactly there
CLEAR = 2.6
def lp(x, f, n=4):
    """The same for the recipes, but it leaves more: the cut lies at CLEAR times the number asked for. Every recipe was written to be soft, and every one was cut too low: next to nothing
    in the whole game lay over 2 kHz, where one thing is told from another ("the sound for footsteps sounds pretty muffled", 1.29.1). What a sound is like in the end is weighed
    in render.py, by its kind (mix.py)."""
    return under(x, min(16000.0, f * CLEAR), n)

ROOTS = os.environ.get('FOLEY_REC', '/home/claude/samples/vcsl:/home/claude/samples/cc0/repo:/home/claude/samples/rb').split(':'); KEEP = os.path.join(HERE, 'rec')
_index = None; _cache = {}
def index():
    """Every recording by its file name, without the .wav."""
    global _index
    if _index is None:
        _index = {}
        for root in ROOTS + [KEEP]:
            for ext in ('wav', 'ogg'):
                for p in glob.glob(os.path.join(root, '**', '*.' + ext), recursive=True): _index.setdefault(os.path.basename(p)[:-4], p)
    return _index
USED = {}                                                                  # which recordings, and how much of each (for render.py keep)
def raw(name):
    """The whole of a recording, in mono at 44.1 kHz, its loudest peak at 1."""
    if name not in _cache:
        import warnings
        p = index()[name]; sr = SR
        if p.endswith('.ogg'): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(np.float64)
        else:
            with warnings.catch_warnings(): warnings.simplefilter('ignore'); sr, x = wavfile.read(p)
            x = x.astype(np.float64)
        if x.ndim > 1: x = x.mean(axis=1)
        if sr != SR: g = np.gcd(int(sr), SR); x = resample_poly(x, SR // g, int(sr) // g)
        x = x - x.mean(); x = hp(x, 36, 2); x /= np.abs(x).max() + 1e-12; _cache[name] = x
    return _cache[name]
def rec(name, a=0.0, b=None, onset=True):
    """A recording from its first sound on (onset), cut to [a, b] seconds, its loudest peak at 1."""
    x = raw(name)
    if onset: i = int(np.argmax(np.abs(x) > 0.03)); x = x[max(0, i - N(0.0012)):]
    x = x[N(a) if a > 0 else 0: N(b) if b else None]; USED[name] = max(USED.get(name, 0.0), (b or len(x) / SR)); return x / (np.abs(x).max() + 1e-12)
def bit(name, t, d, a=0.002, b=0.02):
    """The piece of a recording that starts at t and lasts d seconds, faded at both ends."""
    x = raw(name)[N(t) if t > 0 else 0: N(t + d)]; USED[name] = max(USED.get(name, 0.0), t + d); return fade_ends(x / (np.abs(x).max() + 1e-12), a, b)
def f0(x, lo=55.0, hi=2400.0):
    """The note of what rings: the period that fits the first third of a second best."""
    y = under(x[N(0.03):N(0.40)], 5000); y = y * np.hanning(len(y)); n = len(y); A = np.fft.irfft(np.abs(np.fft.rfft(y, 2 * n)) ** 2)[:n]; A = A / (A[0] + 1e-20) * n / np.maximum(1, n - np.arange(n)); a, b = int(SR / hi), min(n - 2, int(SR / lo)); q = A[a:b]
    m = q.max(); c = [i for i in range(1, len(q) - 1) if q[i] > q[i - 1] and q[i] >= q[i + 1] and q[i] > 0.86 * m]; i = c[0] if c else int(q.argmax()); return SR / float(i + a)
FAMILY = {'thumb': 'MBira4_pluck_Main_*', 'thumb_low': 'MBira3_pluck_Main_*', 'thumb_soft': 'Mbira6_Normal_MainSpirit_*', 'balafon': 'EthnicXylo_softM_*_vl2_*', 'balafon_hard': 'EthnicXylo_tradM_*_vl2_*', 'harp': 'EWHarp_Normal_*_v2_RR1',
    'psaltery': 'BowedPsaltery_*_LongBow_*', 'psaltery_pluck': 'BowedPsaltery_*_Pluck_*', 'cello_pluck': '?? - Pluck 1', 'cello': '?? - Sforzando 1', 'cello_long': '?? - Sustain 1', 'recorder': 'BassRecorder_Stac_*', 'recorder_long': 'BassRecorder_Sus_*', 'ocarina': 'ocarina_*_staccato0',
    'chime': 'sus_*_r01_main', 'strum': 'Strumstick_Finger_*_vl2_*', 'tranh': '??_mf_1', 'bell': 'BellTree_Hit_*', 'bowed_vibes': 'Vibes_bowed_*'}
_notes = {}
def notes(fam):
    import fnmatch, re
    if fam not in _notes:
        L = [(12 * np.log2(f0(raw(n)[int(np.argmax(np.abs(raw(n)) > 0.03)):][:N(1.2)]) / 440.0) + 69, n) for n in index() if fnmatch.fnmatch(n, FAMILY[fam]) or (fam == 'tranh' and fnmatch.fnmatch(n, '?#?_mf_1'))]
        def named(n): q = re.search(r'(?<![A-Za-z])([A-Ga-g])(#?)(\d)(?![\d])', n); return 12 * (int(q.group(3)) + 1) + 'C D EF G A B'.index(q.group(1).upper()) + (1 if q.group(2) else 0)
        off = float(np.median([m - named(n) for m, n in L])); _notes[fam] = sorted((m if abs(m - named(n) - off) < 1.3 else named(n) + off, n) for m, n in L)      # what the ear was fooled about goes by its name
        if fam in TRUE: _notes[fam] = sorted((_peak(m, n), n) for m, n in _notes[fam])
    return _notes[fam]
TRUE = set()                              # families whose notes are measured a second time, to a few hundredths of a semitone: whatever plays a tune
def _peak(m, n):
    x = raw(n); i = int(np.argmax(np.abs(x) > 0.03)); x = x[i + N(0.02):][:N(0.7)]; P = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1 / SR); h = 440 * 2 ** ((m - 69) / 12); a, b = np.searchsorted(f, [h * 2 ** (-1.6 / 12), h * 2 ** (1.6 / 12)]); return float(12 * np.log2(f[a + int(P[a:b].argmax())] / 440) + 69)
def note(fam, midi, d=1.2, t60=None, k=0):
    """A note of an instrument: the nearest one that was recorded, brought to the pitch asked for (69 is the A of 440 Hz)."""
    L = sorted(notes(fam), key=lambda q: abs(q[0] - midi)); m, n = L[min(k, len(L) - 1)]; x = pitch(rec(n, 0, d * 2 + 0.2), midi - m); return die(x, t60, 0.02)[:N(d)] if t60 else x[:N(d)]
def pitch(x, semis):
    """Played faster or slower, as a tape is: higher and shorter, or lower and longer."""
    if abs(semis) < 0.01: return x
    k = 2 ** (semis / 12.0); n = int(len(x) / k); t = np.arange(n) * k; i = np.minimum(t.astype(int), len(x) - 2); f = t - i; y = x if k <= 1 else under(x, SR * 0.45 / k, 4)
    return y[i] * (1 - f) + y[i + 1] * f
def die(x, t60, hold=0.0):
    """Damped: it dies by 60 dB in t60 seconds, after holding for a moment. A hand laid on what rang."""
    t = np.arange(len(x)) / SR; return x * np.exp(-6.9078 * np.maximum(0, t - hold) / t60)
def cut(x, d, fade=0.03): return fade_ends(x[:N(d)], 0.0004, min(fade, d * 0.6))
def soft(x, ms):
    """A slower start: what is struck is struck with something soft."""
    n = min(len(x), N(ms / 1000.0)); y = x.copy(); y[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2; return y
def tilt(x, lo=0.0, hi=0.0, f1=250, f2=3500): return biquad(biquad(x, 'lowshelf', f1, 0.7, lo), 'highshelf', f2, 0.7, hi)
def peak(x, f, g, q=1.2): return biquad(x, 'peak', f, q, g)
EDGES = [20, 120, 300, 800, 2000, 5000, 10000, 20000]
def shares(x, want, most=11.0):
    """Brings a sound to a balance: how much of it lies in each part of what is heard (EDGES), in percent, by at most so many dB in any of them. So that every take of a sound is
    as clear as the next, and none is dull: what is under 300 Hz is weight, 300 to 800 body, 800 to 5000 what tells one thing from another."""
    n = len(x) + N(0.02); X = np.fft.rfft(x, n); f = np.fft.rfftfreq(n, 1 / SR); mid = [np.sqrt(a * b) for a, b in zip(EDGES, EDGES[1:])]; W = np.asarray(want, float) / np.sum(want); G = np.zeros(7)
    for _ in range(4):
        g = 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(mid), G) / 20); P = np.square(np.abs(X * g)); S = np.array([P[(f >= a) & (f < b)].sum() for a, b in zip(EDGES, EDGES[1:])]); G = np.clip(G + 8.0 * np.log10((W + 1e-4) / (S / S.sum() + 1e-4)), -most, most)
    g = 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(mid), G) / 20); return np.fft.irfft(X * g, n)[:len(x)]
def rms(x): return float(np.sqrt(np.mean(np.square(x)) + 1e-20))
def lay(*parts):
    """place(), each part first brought to the same strength (the loudest 50 ms of it), so that the numbers beside them are what is heard: (sound, when, gain)."""
    out = []
    for p in parts:
        x, s, g = (p + (0.0, 1.0)[len(p) - 1:])[:3] if isinstance(p, tuple) else (p, 0.0, 1.0); w = N(0.05); e = np.sqrt(np.convolve(np.square(x), np.ones(min(w, len(x))) / min(w, len(x)), 'same').max() + 1e-20); out.append((x / e * 0.2, max(0.0, s), g))
    return place(*out)
def pick(r, L): return L[int(r.integers(len(L)))]
def room(x, size=0.012, wet=0.12, t60=0.16, seed=5, dark=3200):
    """The small room it happens in: a few early reflections and a short dark tail."""
    q = np.random.default_rng(seed); n = N(t60 * 1.3); h = lp(q.standard_normal(n) * np.exp(-6.9078 * np.arange(n) / SR / t60), dark); h[:N(size * 0.4)] = 0; h /= np.sqrt(np.sum(h * h)) + 1e-12; y = fftconvolve(x, h); o = np.zeros(len(y)); o[:len(x)] = x
    return o + y * wet * (rms(x) * np.sqrt(len(x) / len(y))) / (rms(y) + 1e-12) * 2.2
def measure(x):
    """What a sound is like in numbers: how long, how bright (Hz), how fast it dies (to -20 dB), how much of it lies under 200 Hz and over 5 kHz."""
    X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); s = X.sum() + 1e-20; w = N(0.005); e = np.convolve(np.square(x), np.ones(w) / w, 'same'); i = int(e.argmax()); q = np.where(e[i:] < e[i] * 0.01)[0]
    return dict(sec=len(x) / SR, hz=int((X * f).sum() / s), top=int(f[X.argmax()]), dies=round(float(q[0] / SR) if len(q) else len(x) / SR, 3), low=round(float(X[f < 200].sum() / s), 2), high=round(float(X[f > 5000].sum() / s), 2))
