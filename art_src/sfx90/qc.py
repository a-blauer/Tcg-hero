"""Objective checks on a folder of effects, since nobody here can listen.

    python3 qc.py NEW_DIR [OLD_DIR] [--sheets PNG_PREFIX]

Prints, per file: length, peak, short-term loudness, crest, DC, the first and last sample, the biggest jump near either end
(a click), how tonal it is (share of energy in its three strongest spectral peaks: a bare sine scores near 1), spectral flatness,
and the attack time. Flags anything suspicious. With --sheets, draws waveform + spectrogram contact sheets to look at.
"""
import sys, os, glob, wave, re, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from kit import kloud, SR

def read(p):
    w = wave.open(p); assert w.getframerate() == SR and w.getsampwidth() == 2 and w.getnchannels() == 1, p
    return np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0

MUSICAL = re.compile(r'(beat_|work_|level_up|win|lose|reward|tame_|confirm|bell|heal|ward|summon|infuse)')
def stats(x):
    pk = np.abs(x).max(); rms = np.sqrt(np.mean(x ** 2)) + 1e-12
    e = np.convolve(np.abs(x), np.ones(64) / 64, 'same'); att = np.argmax(e >= 0.9 * e.max()) / SR
    act = x[e > e.max() * 0.05]; crest = 20 * np.log10(pk / (np.sqrt(np.mean(act ** 2)) + 1e-12))
    n = len(x); X = np.abs(np.fft.rfft(x * np.hanning(n), n=max(n, 8192))) ** 2
    top = 0.0; Y = X.copy()
    for _ in range(3):
        i = int(np.argmax(Y)); lo, hi = max(0, i - 3), i + 4; top += Y[lo:hi].sum(); Y[lo:hi] = 0
    tonal = top / (X.sum() + 1e-12)
    Xs = X[1:] + 1e-20; flat = np.exp(np.mean(np.log(Xs))) / np.mean(Xs)
    N2 = int(0.002 * SR); j0 = abs(x[1] - x[0]); j1 = np.abs(np.diff(x[-N2:])).max(initial=0)          # the start may be a sharp attack on purpose; the end may not
    return dict(dur=n / SR, peak=20 * np.log10(pk + 1e-12), loud=kloud(x), crest=crest, dc=x.mean(), s0=abs(x[0]), s1=abs(x[-1]),
                jump=max(j0, j1), tonal=tonal, flat=flat, att=att)

def sheets(files, prefix, per=12):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for s in range(0, len(files), per):
        chunk = files[s:s + per]; fig, ax = plt.subplots(len(chunk), 2, figsize=(14, 1.45 * len(chunk)), gridspec_kw={'width_ratios': [1, 2.4]})
        ax = np.atleast_2d(ax)
        for i, p in enumerate(chunk):
            x = read(p); t = np.arange(len(x)) / SR
            ax[i, 0].plot(t, x, lw=0.4, color='k'); ax[i, 0].set_ylim(-1, 1); ax[i, 0].set_xlim(0, max(t[-1], 0.05))
            ax[i, 0].set_ylabel(os.path.basename(p)[:-4], rotation=0, ha='right', va='center', fontsize=8); ax[i, 0].tick_params(labelsize=6)
            nf = 512 if len(x) > 4096 else 256
            ax[i, 1].specgram(x + 1e-9, NFFT=nf, Fs=SR, noverlap=nf * 3 // 4, cmap='magma', vmin=-115, vmax=-25)
            ax[i, 1].set_yscale('log'); ax[i, 1].set_ylim(50, 20000); ax[i, 1].tick_params(labelsize=6)
        plt.tight_layout(); out = '%s_%02d.png' % (prefix, s // per + 1); plt.savefig(out, dpi=72); plt.close(fig); print('sheet', out)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; new = args[0]; old = args[1] if len(args) > 1 else None
    files = sorted(glob.glob(new + '/*.wav')); flags = []
    print('%-15s %5s %6s %6s %5s %6s %6s %6s %5s %5s  %s' % ('file', 'secs', 'peak', 'loud', 'crest', 'jump', 'tonal', 'flat', 'att', 'old', 'old loud'))
    for p in files:
        nm = os.path.basename(p)[:-4]; s = stats(read(p)); o = ''
        if old and os.path.exists('%s/%s.wav' % (old, nm)):
            so = stats(read('%s/%s.wav' % (old, nm))); o = '%5.2f %6.1f' % (so['dur'], so['loud'])
        print('%-15s %5.2f %6.1f %6.1f %5.1f %6.3f %6.3f %6.4f %5.3f  %s' % (nm, s['dur'], s['peak'], s['loud'], s['crest'], s['jump'], s['tonal'], s['flat'], s['att'], o))
        if s['peak'] > -0.9: flags.append('%s: peak %.2f dBFS' % (nm, s['peak']))
        if abs(s['dc']) > 0.002: flags.append('%s: DC %.4f' % (nm, s['dc']))
        if s['s0'] > 0.001 or s['s1'] > 0.001: flags.append('%s: does not start/end at zero (%.4f, %.4f)' % (nm, s['s0'], s['s1']))
        if s['jump'] > 0.01: flags.append('%s: jump of %.3f at the start or within 2 ms of the end (a click)' % (nm, s['jump']))
        if s['tonal'] > 0.9 and s['dur'] > 0.4 and not MUSICAL.match(nm): flags.append('%s: very tonal (%.2f of the energy in three peaks)' % (nm, s['tonal']))
    if old:
        base = lambda d: sorted(os.path.basename(p)[:-4] for p in glob.glob(d + '/*.wav'))
        miss = sorted(set(base(old)) - set(base(new)))
        if miss: flags.append('missing compared with the old set: %s' % miss)
    print('FLAGS', len(flags)); [print('  ' + f) for f in flags]
    if '--sheets' in sys.argv: sheets(files, sys.argv[sys.argv.index('--sheets') + 1])
