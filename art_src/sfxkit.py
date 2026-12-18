"""Tools for building sound effects the way they are built in a studio, without recordings.

What is here, and why:
  modal()    Struck things (wood, brass, glass, coins) ring at a handful of fixed frequencies that die away at their own rates.
             Summing those decaying partials is modal synthesis: it is what makes a knock sound like wood and not like a beep.
  crinkle()  Paper, leaves and cloth are thousands of tiny snaps: sparse impulses through a bright band.
  bubbles()  Water is bubbles: short sine chirps that rise in pitch as they die.
  scrape()   Friction (grinding, a creak) is noise whose loudness is itself noisy: stick and slip.
  loud()     How loud a short sound is to the ear: K-weighted (ITU-R BS.1770) energy in its loudest tenth of a second.
Every effect is layered the usual way: a start you can place in time, a body that says what it is made of, a tail that says where it is.
"""
import numpy as np, wave
from scipy.signal import butter, sosfilt, lfilter
from synthkit import SR, reverb, oneshot

def n_(d): return int(SR * d)
def t_(d): return np.arange(n_(d)) / SR
class Kit:
    def __init__(s, seed=11): s.rs = np.random.RandomState(seed)
    def noise(s, d): return s.rs.uniform(-1, 1, n_(d))

def ad(d, a=0.003, k=8.0):
    t = t_(d); return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * k)
def hump(d, peak=0.3, p=1.5):
    t = np.linspace(0, 1, n_(d)); return (np.where(t < peak, t / peak, (1 - t) / (1 - peak))) ** p
def filt(x, lo=None, hi=None, order=2):
    if lo and hi: sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    elif lo: sos = butter(order, lo, btype='high', fs=SR, output='sos')
    else: sos = butter(order, hi, btype='low', fs=SR, output='sos')
    return sosfilt(sos, x)
def sweep_bp(x, f0, f1, q=2.0, curve=1.0):
    n = len(x); y = np.zeros(n); lo = bp = 0.0
    fr = f0 * (f1 / f0) ** (np.linspace(0, 1, n) ** curve)
    for i in range(n):
        f = 2 * np.sin(np.pi * min(fr[i], SR / 6.5) / SR); hi_ = x[i] - lo - bp / q; bp += f * hi_; lo += f * bp; y[i] = bp
    return y
def tone(f0, f1, d):
    t = t_(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def mix(*parts):
    items = [(p, 0.0) if not isinstance(p, tuple) else p for p in parts]; n = max(int(s * SR) + len(x) for x, s in items); o = np.zeros(n)
    for x, s in items: i = int(s * SR); o[i:i + len(x)] += x
    return o
def fade(x, d=0.01):
    n = min(len(x) // 2, n_(d)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n) ** 2; return x
def cut(x, d): return fade(x[:n_(d)], 0.012)
def room(x, wet=0.12, size=0.35, tail=0.25):
    """A small room round the sound: what makes separate effects sound like they happen in the same place."""
    y = reverb(np.concatenate([fade(x, 0.02), np.zeros(n_(tail))]), wet, size).mean(axis=1); return fade(y, 0.03)
def soft(x, drive=1.0):
    """Round off peaks the way tape does, so a sound can be loud without a hard edge."""
    return np.tanh(x * drive) / np.tanh(drive)

# ---------------------------------------------------------------- struck things
WOOD = [(1.0, 1.0, 1.0), (2.76, 0.5, 1.9), (5.40, 0.25, 3.2), (8.93, 0.1, 5.0)]             # a free bar: the partials of a wood block or a marimba key
BELL = [(0.5, 0.25, 0.7), (1.0, 1.0, 1.0), (1.19, 0.35, 1.2), (1.5, 0.3, 1.4), (2.0, 0.6, 1.1), (2.51, 0.25, 1.8), (3.0, 0.2, 2.2), (4.2, 0.12, 3.0)]   # hum, prime, tierce, quint, nominal...
CHIME = [(1.0, 1.0, 1.0), (2.76, 0.45, 1.3), (5.40, 0.22, 1.9), (8.93, 0.1, 2.8)]             # the same bar in metal or glass: it rings on
PLATE = [(1.0, 1.0, 1.0), (1.59, 0.7, 1.1), (2.14, 0.55, 1.3), (2.65, 0.4, 1.5), (3.16, 0.3, 1.8), (3.65, 0.22, 2.2), (4.6, 0.15, 2.8)]   # a flat piece of metal: crowded, clangy
def modal(f0, d, modes, decay, rs=None, detune=0.0, strike=0.004, bright=1.0):
    """A struck object. modes: (ratio to f0, loudness, how much faster than the fundamental it dies). decay: 1/s of the fundamental."""
    t = t_(d); x = np.zeros(len(t))
    for ratio, amp, damp in modes:
        f = f0 * ratio * (1.0 + (rs.uniform(-detune, detune) if rs is not None and detune else 0.0))
        if f > SR * 0.45: continue
        ph = rs.uniform(0, 2 * np.pi) if rs is not None else 0.0
        x += amp * (bright ** np.log2(max(ratio, 1.0))) * np.sin(2 * np.pi * f * t + ph) * np.exp(-t * decay * damp)
    return x * np.minimum(1.0, t / strike) * np.minimum(1.0, (d - t) / (0.15 * d))             # and let go of it before the end, so it is never cut off ringing
def tick(k, f=3000.0, d=0.012, amt=1.0):
    """The contact itself: a few milliseconds of bright noise."""
    return filt(k.noise(d), f * 0.5, min(f * 2.2, SR * 0.45)) * np.linspace(1, 0, n_(d)) ** 2 * amt
def thump(f0=110.0, f1=55.0, d=0.2, k=16.0):
    """The weight behind a blow: a low note that drops as it dies."""
    return tone(f0, f1, d) * ad(d, 0.003, k)

# ---------------------------------------------------------------- textures
def crinkle(k, d, density=900.0, lo=1800.0, hi=7000.0, env=None, grain=0.0018):
    """Paper, leaves, cloth: many tiny snaps of uneven strength."""
    n = n_(d); x = np.zeros(n); count = max(1, int(density * d)); at = k.rs.randint(0, n, count); amp = k.rs.uniform(0.15, 1.0, count) ** 2 * k.rs.choice([-1, 1], count)
    np.add.at(x, at, amp); g = np.exp(-np.arange(n_(grain * 4)) / (SR * grain)); x = np.convolve(x, g)[:n]
    x = filt(x, lo, hi); x /= np.abs(x).max() + 1e-9
    return x * (env if env is not None else hump(d, 0.3, 1.2))
def bubbles(k, d, count=14, f_lo=350.0, f_hi=1400.0, rise=0.35, env=None):
    """Water: each bubble is a short note that climbs as it fades."""
    n = n_(d); x = np.zeros(n + n_(0.12))
    for i in range(count):
        f = f_lo * (f_hi / f_lo) ** k.rs.uniform(0, 1); bd = k.rs.uniform(0.02, 0.07) * (700.0 / f) ** 0.5; t = t_(bd)
        b = np.sin(2 * np.pi * f * (t + rise * t * t / (2 * bd))) * np.exp(-t * (5.0 / bd)) * np.minimum(1, t / 0.002) * k.rs.uniform(0.3, 1.0)
        at = int(k.rs.uniform(0, 1) ** 1.3 * (n - 1)); x[at:at + len(b)] += b
    x = x[:n]; return x * (env if env is not None else 1.0)
def scrape(k, d, lo=300.0, hi=2600.0, grit=40.0, env=None):
    """Friction: noise that sticks and slips."""
    n = n_(d); slip = np.abs(filt(k.rs.uniform(-1, 1, n), None, grit)); slip = (slip / (slip.max() + 1e-9)) ** 1.5
    x = filt(k.rs.uniform(-1, 1, n), lo, hi) * (0.25 + 0.75 * slip); return x * (env if env is not None else hump(d, 0.4, 1.0))
def whoosh(k, d, f0, f1, body=0.0, peak=0.45, air=0.2):
    x = sweep_bp(k.noise(d), f0, f1, 1.6) * hump(d, peak, 1.6)
    hiss = filt(k.noise(d), 3500, 7500) * hump(d, peak, 2.5) * air
    low = sweep_bp(k.noise(d), f0 * 0.35, f1 * 0.35, 1.2) * hump(d, peak, 1.3) * body
    return x + hiss + low
def voice(k, d, f0, f1, formants, breath=0.15, rough=0.0, vib=0.0, env=None, curve=1.0):
    """An animal's voice: a buzzing source (the throat) shaped by two or three resonances (the mouth), with breath over it."""
    n = n_(d); t = t_(d); f = f0 * (f1 / f0) ** ((t / d) ** curve) * (1.0 + vib * np.sin(2 * np.pi * 6.5 * t)) * (1.0 + rough * filt(k.rs.uniform(-1, 1, n), None, 60.0) * 3.0)
    ph = np.cumsum(f) / SR; src = (ph % 1.0) ** 3 * 2 - 0.5                                    # a glottal-like pulse: softer than a saw
    src = src - src.mean() + breath * k.rs.uniform(-1, 1, n); y = np.zeros(n)
    for fc, q, g in formants:
        lo_ = fc / (1.0 + 0.5 / q); hi_ = min(fc * (1.0 + 0.5 / q), SR * 0.45); y += g * filt(src, lo_, hi_, 1)
    return y * (env if env is not None else hump(d, 0.25, 1.2))

# ---------------------------------------------------------------- measuring
def _kweight(x):
    """ITU-R BS.1770 K-weighting at 44.1 kHz: a high shelf (the head) and a high-pass (what the ear does not count)."""
    def biquad(kind, fc, q, gain_db=0.0):
        A = 10 ** (gain_db / 40.0); w = 2 * np.pi * fc / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
        if kind == 'shelf':
            b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
            a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
        else:
            b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
        return np.array(b) / a[0], np.array(a) / a[0]
    b, a = biquad('shelf', 1500.0, 1 / np.sqrt(2), 4.0); x = lfilter(b, a, x)
    b, a = biquad('hp', 38.0, 0.5); return lfilter(b, a, x)
def loud(x, win=0.1):
    """Loudness of a one-shot, in LUFS-like units: K-weighted mean square over its loudest `win` seconds."""
    y = _kweight(np.concatenate([np.asarray(x, dtype=np.float64), np.zeros(n_(0.02))])); w = n_(win)
    if len(y) < w: y = np.concatenate([y, np.zeros(w - len(y))])
    c = np.cumsum(np.insert(y * y, 0, 0.0)); ms = (c[w:] - c[:-w]).max() / w
    return -0.691 + 10 * np.log10(max(ms, 1e-12))
def centroid(x):
    sp = np.abs(np.fft.rfft(x)); f = np.fft.rfftfreq(len(x), 1 / SR); return float((sp * f).sum() / max(sp.sum(), 1e-9))
def read_wav(path):
    w = wave.open(path); n = w.getnframes(); ch = w.getnchannels(); d = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768.0
    return d.reshape(-1, ch).mean(axis=1) if ch > 1 else d
def write_wav(path, x, peak=0.89):
    """Every file is stored at the same peak (-1 dB): how loud it plays is the mix sheet's business, not the file's."""
    x = np.asarray(x, dtype=np.float64); x = x / (np.abs(x).max() + 1e-9) * peak; x[:32] *= np.linspace(0, 1, 32)
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
