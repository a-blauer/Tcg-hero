"""Building blocks for the 0.90 sound set. Everything is made from scratch here: no samples, no SoundFont.

The approach is the one a foley or sound designer would take with a synth and a convolution reverb:
  * Struck things (wood, brass, iron, glass, coins, bells) are a modal resonator bank: a mallet-shaped excitation rings a set of
    two-pole resonators tuned to the object's inharmonic partials, each with its own decay. Paired modes a few cents apart give the
    slow beating real metal has.
  * Plucked strings (a bowstring, a lute) are Karplus-Strong waveguides with a pluck-position comb and a wooden body.
  * Air, cloth, paper, leaves, fire and water are noise or grains shaped by envelopes that follow the motion that makes them.
  * Voices (creatures) are a glottal pulse with jitter and shimmer through moving formant resonators, with breath.
  * Every effect is finished the same way: a high-pass for mud, gentle saturation, a short synthesized room, a fade, and no
    clicks at either end. Takes of the same sound are rendered from different seeds so no two are identical.
"""
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve

SR = 44100


def N(d): return max(1, int(round(SR * d)))
def T(d): return np.arange(N(d)) / SR
def db(x): return 10 ** (x / 20.0)


# ------------------------------------------------------------------ noise
def white(r, d): return r.standard_normal(N(d))
def pink(r, d):
    n = N(d); X = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1]
    y = np.fft.irfft(X / np.sqrt(f), n); return y / (np.std(y) + 1e-12)
def brown(r, d):
    y = np.cumsum(r.standard_normal(N(d))); y = hp(y, 20); return y / (np.std(y) + 1e-12)


# ------------------------------------------------------------------ filters
def _sos(kind, f, order):
    if kind == 'band': f = [max(10.0, f[0]), min(f[1], SR * 0.47)]
    else: f = min(max(10.0, f), SR * 0.47)
    return butter(order, f, btype=kind, fs=SR, output='sos')
def lp(x, f, o=2): return sosfilt(_sos('low', f, o), x)
def hp(x, f, o=2): return sosfilt(_sos('high', f, o), x)
def bp(x, lo, hi, o=2): return sosfilt(_sos('band', [lo, hi], o), x)
def biquad(x, kind, f, q=0.707, gain=0.0):
    """RBJ cookbook biquads: 'peak', 'lowshelf', 'highshelf', 'bp'."""
    A = 10 ** (gain / 40); w = 2 * np.pi * min(f, SR * 0.45) / SR; c, s = np.cos(w), np.sin(w); al = s / (2 * q)
    if kind == 'peak':
        b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == 'lowshelf':
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) - (A - 1) * c + sq), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sq)]
        a = [(A + 1) + (A - 1) * c + sq, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sq]
    elif kind == 'highshelf':
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * c + sq), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sq)]
        a = [(A + 1) - (A - 1) * c + sq, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sq]
    else:
        b = [al, 0, -al]; a = [1 + al, -2 * c, 1 - al]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x)
def svf(x, fc, q=1.0, mode='bp'):
    """A state-variable filter whose cutoff may move every sample (fc: number or array). For sweeps: air past a blade, a mouth opening."""
    n = len(x); fc = np.broadcast_to(np.asarray(fc, dtype=np.float64), (n,))
    g = 2 * np.sin(np.pi * np.minimum(fc, SR / 6.2) / SR); y = np.empty(n); lo = b = 0.0; dq = 1.0 / q
    sel = {'bp': 1, 'lp': 0, 'hp': 2}[mode]
    for i in range(n):
        h = x[i] - lo - dq * b; b += g[i] * h; lo += g[i] * b
        y[i] = b if sel == 1 else (lo if sel == 0 else h)
    return y
def reson(x, f, t60, gain=1.0):
    """One two-pole resonator: rings at f and dies by 60 dB in t60 seconds. Peak gain about 1 at f."""
    r = np.exp(-6.9078 / (max(t60, 1e-3) * SR)); w = 2 * np.pi * f / SR
    return lfilter([gain * 2 * (1 - r) * np.sin(w)], [1, -2 * r * np.cos(w), r * r], x)


def ping(x, f, t60):
    """A resonator whose answer to a single unit click is a decaying sine of amplitude 1 (for pulse trains: creaks, engines)."""
    r = np.exp(-6.9078 / (max(t60, 1e-3) * SR)); w = 2 * np.pi * f / SR
    return lfilter([np.sin(w)], [1, -2 * r * np.cos(w), r * r], x)


# ------------------------------------------------------------------ envelopes
def env(d, pts, curve=1.0):
    """Piecewise envelope through (time, level) points; levels between points follow a power curve."""
    t = T(d); ts = [p[0] for p in pts]; vs = [p[1] for p in pts]
    y = np.interp(t, ts, vs); return y ** curve if curve != 1.0 else y
def adsr_exp(d, a=0.002, t60=0.3, hold=0.0):
    t = T(d); e = np.minimum(1.0, t / max(a, 1e-5)); tail = np.maximum(0, t - a - hold)
    return e * np.exp(-6.9078 * tail / t60)
def swell(d, peak=0.5, rise=2.0, fall=1.5):
    t = np.linspace(0, 1, N(d)); return np.where(t < peak, (t / peak) ** rise, ((1 - t) / (1 - peak)) ** fall)
def fade_ends(x, a=0.0015, b=0.02):
    x = np.array(x, dtype=np.float64); na = min(N(a), len(x) // 4); nb = min(N(b), len(x) // 2)
    if na > 1: x[:na] *= np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    if nb > 1: x[-nb:] *= np.cos(np.linspace(0, np.pi / 2, nb)) ** 2
    return x


# ------------------------------------------------------------------ mixing
def place(*parts):
    """Lay parts on a timeline: each part is an array or (array, start seconds[, gain])."""
    items = []
    for p in parts:
        if isinstance(p, tuple): items.append((p[0], p[1], p[2] if len(p) > 2 else 1.0))
        else: items.append((p, 0.0, 1.0))
    n = max(int(round(s * SR)) + len(x) for x, s, _ in items); o = np.zeros(n)
    for x, s, g in items: i = int(round(s * SR)); o[i:i + len(x)] += x * g
    return o
def pad(x, d): return np.concatenate([x, np.zeros(N(d))])
def norm(x, p=1.0): return x / (np.abs(x).max() + 1e-12) * p
def sat(x, drive=1.5):
    """Tape-like rounding of peaks. drive 1 is barely there, 3 is warm."""
    pk = np.abs(x).max() + 1e-12; y = np.tanh(x / pk * drive) / np.tanh(drive); return y * pk


# ------------------------------------------------------------------ exciters
def mallet(r, width=0.001, d=None, noise=0.15):
    """The contact of a stick, a hammer, a fingertip: a raised-cosine pulse (wider = softer, fewer high partials) with a little grit."""
    w = N(width); pulse = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(w) / max(w - 1, 1))
    pulse = pulse / pulse.sum()                                            # unit area: a soft mallet rings the low modes as hard as a hard one
    tot = N(d) if d else w + N(0.004); x = np.zeros(tot); x[:w] += pulse
    gr = r.standard_normal(min(tot, w + N(0.002))) * np.exp(-np.arange(min(tot, w + N(0.002))) / (SR * 0.0008)) * noise
    x[:len(gr)] += gr * pulse.max(); return x
def burst(r, d=0.01, lo=1000, hi=8000, decay=0.003):
    x = bp(white(r, d), lo, hi) * np.exp(-T(d) / decay); return x / (np.abs(x).max() + 1e-12)


# ------------------------------------------------------------------ modal synthesis
def modes(f0, ratios, t60, amps=None, damp=0.8, r=None, spread=0.004, pairs=0.0):
    """A mode list [(f, t60, amp)]. Higher partials die faster (t60 * (f0/f)^damp). spread: random mistuning of each partial,
    so no two objects ring alike. pairs: split each partial into two a few cents apart, for the slow beating of real metal."""
    out = []
    for i, k in enumerate(ratios):
        a = (amps[i] if amps is not None else 1.0 / (1 + i * 0.6))
        j = 1.0 + (r.uniform(-spread, spread) if r is not None and spread else 0.0); f = f0 * k * j
        tt = t60 * (1.0 / k) ** damp * (r.uniform(0.8, 1.2) if r is not None else 1.0)
        if pairs and r is not None:
            dv = pairs * r.uniform(0.4, 1.0); out += [(f * (1 - dv), tt, a * 0.55), (f * (1 + dv), tt * 0.9, a * 0.5)]
        else: out.append((f, tt, a))
    return out
def ring(exc, ml, d):
    """Excite a bank of resonators (from modes()) with exc, for d seconds."""
    x = np.zeros(N(d)); e = np.zeros(N(d)); e[:min(len(exc), len(e))] = exc[:len(e)]
    for f, t60, a in ml:
        if f >= SR * 0.46 or a == 0: continue
        rr = np.exp(-6.9078 / (max(t60, 1e-3) * SR)); w = 2 * np.pi * f / SR
        x += a * lfilter([np.sin(w)], [1, -2 * rr * np.cos(w), rr * rr], e)
    return x
# partial ratios of real objects (measured or textbook values)
R_WOODBAR = [1.0, 2.71, 5.15, 8.44, 12.3]                                  # a free wooden bar / block
R_WOODPLANK = [1.0, 1.58, 2.31, 2.83, 3.62, 4.47, 5.31, 6.9]             # a board: crowded, dull
R_MARIMBA = [1.0, 3.93, 9.68]                                              # a bar tuned 1 : 4 : 10
R_GLOCK = [1.0, 2.76, 5.40, 8.93]                                          # a free metal bar
R_PLATE = [1.0, 1.47, 1.73, 2.09, 2.33, 2.63, 3.06, 3.47, 3.91, 4.11, 4.68, 5.24]   # a free disc or plate (coins, cymbal-ish)
R_ANVIL = [1.0, 1.36, 2.04, 2.47, 2.98, 3.61, 4.23, 5.02, 5.81]
R_BELL = [0.5, 1.0, 1.183, 1.506, 2.0, 2.514, 2.662, 3.011, 4.166, 5.433]  # hum, prime, minor third, fifth, nominal ...
R_GLASS = [1.0, 2.32, 4.25, 6.63, 9.38]                                    # a wine glass or a crystal
R_STONE = [1.0, 1.31, 1.88, 2.24, 2.97, 3.55, 4.4, 5.1, 6.3]              # a lump of rock: dense and dead


# ------------------------------------------------------------------ plucked strings
def pluck(r, f, d, bright=0.6, t60=1.2, pos=0.18, body=None):
    """Karplus-Strong: a noise burst circulating in a delay line with a damping filter. pos: where the string is plucked
    (a comb that removes those harmonics). t60: how long the fundamental rings. body: optional (f, t60) wooden body modes."""
    n = N(d); L = SR / f; Li = int(L); fr = L - Li
    seed = lp(r.standard_normal(Li + 2), 700 + 9000 * bright)
    k = max(1, int(pos * Li)); seed = seed - np.roll(seed, k); seed /= np.abs(seed).max() + 1e-9
    buf = np.zeros(n + Li + 2); buf[:Li + 2] = seed
    g = 0.001 ** (1.0 / (f * t60)); a1 = 0.5 + 0.48 * bright
    for i in range(Li + 2, n + Li + 2):
        j = i - Li; v = (1 - fr) * buf[j] + fr * buf[j - 1]
        buf[i] = g * (a1 * v + (1 - a1) * buf[j - 1])
    y = buf[Li + 2:]
    if body: y = y * 0.75 + sum(reson(y, bf, bt) * 0.35 for bf, bt in body)
    return y * np.minimum(1, T(d) / 0.0008)


# ------------------------------------------------------------------ textures
def grains(r, d, rate, maker, env_=None, jitter=1.0):
    """Scatter grains over d seconds at about `rate` a second (Poisson), denser where env_ is high. maker(r, i) -> array."""
    n = N(d); x = np.zeros(n + N(0.3)); e = env_ if env_ is not None else np.ones(n)
    t = 0.0; i = 0
    while t < d:
        lvl = e[min(int(t * SR), n - 1)]
        if lvl > 1e-3:
            g = maker(r, i) * (lvl ** 0.7); at = int(t * SR); x[at:at + len(g)] += g[:len(x) - at]
        t += r.exponential(1.0 / (rate * max(lvl, 0.05))); i += 1
    return x[:n + N(0.3)]
def crackle(r, d, rate, lo, hi, env_=None, size=0.0015):
    """Paper, leaves, cloth, sizzle: thousands of tiny snaps of uneven strength through a band."""
    n = N(d); x = np.zeros(n); cnt = r.poisson(rate * d); at = r.integers(0, n, cnt)
    amp = (r.uniform(0.05, 1.0, cnt) ** 2.2) * r.choice([-1, 1], cnt)
    if env_ is not None: amp *= env_[at]
    np.add.at(x, at, amp); g = np.exp(-np.arange(N(size * 5)) / (SR * size)); x = np.convolve(x, g)[:n]
    return bp(x, lo, hi)
def gravel(r, d, rate, env_=None, lo=900, hi=5000):
    """Grit, chips and debris: many tiny stones, each a short dead knock with a puff of noise, of uneven size."""
    def mk(rr, i):
        f = lo * (hi / lo) ** rr.uniform(0, 1); g = ring(mallet(rr, 0.0002, noise=0.6), modes(f, R_STONE, rr.uniform(0.006, 0.02), None, 1.0, rr, 0.08), 0.03)
        return g * rr.uniform(0.05, 1.0) ** 2
    return grains(r, d, rate, mk, env_)
def bubble(r, f, d=None, rise=0.25, amp=1.0):
    """One bubble (Minnaert resonance): a sine whose pitch climbs as it dies. Smaller bubbles are higher and shorter."""
    d = d or (0.012 + 2.2 / f) * r.uniform(0.8, 1.3); t = T(d); tau = d / 4.0
    fr = f * (1 + rise * t / d); ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph) * np.exp(-t / tau) * np.minimum(1, t / 0.0015) * amp
def friction(r, d, lo, hi, grit=30.0, env_=None):
    """Stick and slip: band noise whose loudness itself jitters."""
    n = N(d); s = np.abs(lp(r.standard_normal(n), grit)); s = (s / (s.max() + 1e-9)) ** 1.4
    x = bp(r.standard_normal(n), lo, hi) * (0.2 + 0.8 * s); return x * (env_ if env_ is not None else 1.0)
def whoosh(r, d, f_lo, f_hi, peak=0.5, q=1.6, rise=2.2, fall=1.6, air=0.25, body=0.0, tone=0.0):
    """Something moving fast past the ear: noise through a band-pass that rides the speed (centre f_lo -> f_hi at peak -> back),
    a hiss of air on top, a little low push under it, and for a blade a faint whistle (a narrow resonance at the edge)."""
    e = swell(d, peak, rise, fall); fc = f_lo + (f_hi - f_lo) * e
    x = svf(pink(r, d), fc, q) * e
    x += hp(white(r, d), 4500) * e ** 2.2 * air
    if body: x += svf(brown(r, d), fc * 0.25 + 40, 0.8) * e ** 1.3 * body
    if tone: x += svf(white(r, d), fc * 1.9, 14.0) * e ** 2.5 * tone
    return x


def thump(r, f, t60=0.12, width=0.006, drop=0.0):
    """The weight behind a blow: a low resonance kicked by a soft pulse, sinking a little in pitch as it dies (drop: how far
    above f it starts), with a puff of low noise so it is felt as weight rather than heard as a note."""
    d = t60 * 1.25 + 0.01; t = T(d)
    fr = f * (1 + drop * np.exp(-t / (t60 * 0.22))) * (1 + r.uniform(-0.02, 0.02))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-6.9 * t / t60) * np.minimum(1, t / max(width * 0.5, 0.0005))
    nz = lp(white(r, d), f * 2.5, 2) * np.exp(-t / (t60 * 0.12)) * np.minimum(1, t / 0.001)
    nz = nz / (np.abs(nz).max() + 1e-9) * 0.6
    return fade_ends(s + nz, 0.0005, 0.005)
def crunch(r, d, lo, hi, decay):
    return bp(white(r, d), lo, hi) * np.exp(-T(d) / decay)


# ------------------------------------------------------------------ voices
def glottal(r, f0, d, jitter=0.012, shimmer=0.08, open_q=0.6, sub=0.0, fry=0.0):
    """A throat: the derivative of a Rosenberg glottal pulse at a pitch that may move (f0: number or array), with the small
    period-to-period wobble (jitter, shimmer) that tells a living voice from an oscillator. sub: period doubling (a growl)."""
    n = N(d); f = np.broadcast_to(np.asarray(f0, dtype=np.float64), (n,)).copy()
    f *= 1 + lp(r.standard_normal(n), 30) * jitter * 6
    ph = np.cumsum(f) / SR; p = ph % 1.0; cyc = np.floor(ph).astype(int)
    tp = open_q * 0.66; tn = open_q * 0.34
    g = np.where(p < tp, 0.5 * (1 - np.cos(np.pi * p / tp)), np.where(p < tp + tn, np.cos(0.5 * np.pi * (p - tp) / tn), 0.0))
    amp = 1 + shimmer * r.standard_normal(cyc.max() + 2)
    if sub: amp *= 1 + sub * np.where(np.arange(cyc.max() + 2) % 2 == 0, 1.0, -1.0)
    if fry: amp *= np.where(r.uniform(0, 1, cyc.max() + 2) < fry, r.uniform(0.2, 0.6, cyc.max() + 2), 1.0)
    g = g * amp[cyc]; return np.diff(g, prepend=0.0) * SR / (f.mean() * 4)
def formants(x, fl, bw_scale=1.0):
    """A mouth: resonances at fl = [(freq or array, bandwidth Hz, gain)] in parallel."""
    y = np.zeros(len(x))
    for f, bw, g in fl:
        fa = np.broadcast_to(np.asarray(f, dtype=np.float64), (len(x),))
        y += g * svf(x, fa, max(0.6, float(np.mean(fa)) / (bw * bw_scale)))
    return y


# ------------------------------------------------------------------ space
def make_ir(r, t60=0.35, pre=0.003, early=6, span=0.025, lp_hz=6000, hf_t60=None, d=None):
    """A short room, built: a handful of early reflections (walls, floor, the counter) and a dense tail that dies faster in the
    highs than the lows (wood and cloth soak up treble)."""
    d = d or t60 * 1.2 + pre + span; n = N(d); ir = np.zeros(n); ir[0] = 1.0
    for k in range(early):
        at = N(pre + r.uniform(0, span)); ir[at] += r.uniform(0.15, 0.45) * r.choice([-1, 1]) * (1 - k / (early + 2))
    t = T(d); hf = hf_t60 or t60 * 0.45
    lo_ = lp(r.standard_normal(n), 1500) * np.exp(-6.9 * t / t60)
    hi_ = hp(r.standard_normal(n), 1500) * np.exp(-6.9 * t / hf)
    tail = (lo_ + hi_ * 0.6) * np.minimum(1, t / (pre + span * 0.6)) * 0.12
    ir = lp(ir, lp_hz) + tail; return ir / np.sqrt((ir ** 2).sum())
ROOMS = {}
def room(x, kind='shop', wet=0.15):
    """Put a sound in a space. shop: the wooden shop floor; booth: the small dead space of the interface; field: out of doors (a
    ground bounce and a faint far wall); hall: the larger space for jingles and magic; cave: stone."""
    if kind not in ROOMS:
        r = np.random.default_rng({'shop': 5, 'booth': 6, 'field': 7, 'hall': 8, 'cave': 9}[kind])
        ROOMS[kind] = {'shop': lambda: make_ir(r, 0.42, 0.004, 8, 0.03, 5200, 0.2),
                       'booth': lambda: make_ir(r, 0.14, 0.002, 4, 0.01, 7000, 0.08),
                       'field': lambda: make_ir(r, 0.3, 0.007, 2, 0.02, 4500, 0.12),
                       'hall': lambda: make_ir(r, 1.3, 0.012, 10, 0.05, 6500, 0.6),
                       'cave': lambda: make_ir(r, 0.9, 0.009, 9, 0.04, 3500, 0.35)}[kind]()
    ir = ROOMS[kind]; y = fftconvolve(pad(x, len(ir) / SR), ir)[:len(x) + len(ir)]
    dry = pad(x, len(ir) / SR)[:len(y)]
    return dry * (1 - wet * 0.5) + y * wet


# ------------------------------------------------------------------ finishing
def kloud(x, win=0.1):
    """Short-term loudness: K-weighted (ITU-R BS.1770) mean square over the loudest `win` seconds."""
    y = biquad(np.concatenate([x, np.zeros(N(0.02))]), 'highshelf', 1500, 0.707, 4.0); y = hp(y, 38)
    w = N(win)
    if len(y) < w: y = np.concatenate([y, np.zeros(w - len(y))])
    c = np.cumsum(np.insert(y * y, 0, 0.0)); ms = (c[w:] - c[:-w]).max() / w
    return -0.691 + 10 * np.log10(max(ms, 1e-12))
def limit(x, red_db, look=0.0007, release=0.008):
    """A look-ahead peak limiter: takes red_db off the highest peaks and lets go over `release` seconds, so a sharp first
    click does not decide how loud the whole sound can be. What mastering does to every punchy effect."""
    if red_db <= 0: return x
    from scipy.ndimage import maximum_filter1d
    a = np.abs(x); thr = a.max() * 10 ** (-red_db / 20)
    env_ = maximum_filter1d(a, size=2 * N(look) + 1); gr = 1 - np.minimum(1.0, thr / np.maximum(env_, 1e-12))
    rel = np.exp(-1.0 / (release * SR)); out = np.empty_like(gr); v = 0.0
    for i in range(len(gr)):
        v = gr[i] if gr[i] > v else v * rel; out[i] = v
    w = np.hanning(2 * N(look) + 1); w /= w.sum(); out = np.convolve(out, w, 'same')
    out = np.maximum(out, gr)                                              # never let a peak through
    return x * (1 - out)
def finish(x, hpf=40.0, lpf=None, drive=0.0, space=None, wet=0.15, tail_db=-60.0, fade=0.025, max_len=None):
    """The last stage every effect goes through: high-pass for mud and DC, optional low-pass, gentle saturation, a room,
    a trim of the silent tail, and fades so it never clicks in or out."""
    x = np.asarray(x, dtype=np.float64); x = x - x.mean(); x = hp(x, hpf, 2)
    if lpf: x = lp(x, lpf, 2)
    if drive: x = sat(x, drive)
    if space: x = room(x, space, wet)
    x = hp(x, hpf * 0.6, 1)
    pk = np.abs(x).max() + 1e-12; e = np.abs(x) / pk; above = np.nonzero(lp(e, 30) > db(tail_db))[0]
    if len(above): x = x[:min(len(x), above[-1] + N(0.01))]
    if max_len: x = x[:N(max_len)]
    return fade_ends(x, 0.0012, min(fade, len(x) / SR * 0.3))
