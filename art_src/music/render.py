"""The soundtrack (2.3.0): python3 render.py [NAME...] [--out=folder] [--keep] [--install]
Every song as an Ogg file, with what a listener would want to know: how long, how loud, how bright, who is heard over whom in each part, and check()'s list.
--install puts them into assets/audio and writes data/songs.json (how long each is and where its parts begin: the game goes on with a song where it stopped). Then: art_src/foley/mix.py."""
import sys, time, json, importlib, numpy as np, os
import studio, score
from studio import SR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def all_songs():
    out = {}
    for m in ('songs_a', 'songs_b', 'songs_c', 'songs_d', 'songs_town', 'songs_far', 'songs_boss'):
        try: mod = importlib.import_module(m)
        except ModuleNotFoundError: continue
        for n in getattr(mod, 'SONGS', [f for f in dir(mod) if callable(getattr(mod, f)) and getattr(getattr(mod, f), '__module__', '') == m]): out[n if isinstance(n, str) else n.__name__] = getattr(mod, n) if isinstance(n, str) else n
    return out
def bands(x):
    m = x.mean(axis=1); sp = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); tot = sp.sum(); return [10 * np.log10(sp[(f >= a) & (f < b)].sum() / tot + 1e-9) for a, b in ((20, 120), (120, 300), (300, 800), (800, 2000), (2000, 5000), (5000, 12000))]
def report(s, x, stems):
    l = studio.short_lufs(x); print('%-12s %d:%02d  %.1f LUFS  peak %.2f  short-term %.0f to %.0f  bands %s' % (s.name, len(x) // SR // 60, len(x) // SR % 60, studio.lufs(x), np.abs(x).max(), np.percentile(l, 5), l.max(), ' '.join('%.0f' % b for b in bands(x))))
    for p in s.parts:
        ck = s.clock(); a, b = int(ck(p.at) * SR), int(ck(p.end) * SR); nm = next(n for t, n in s.marks if t == p.at); row = []
        for k, y in stems.items():
            v = studio.over(y[int(ck(p.at) * 10):int(ck(p.end) * 10)])
            if v > -48: row.append((v, k))
        print('   %-8s %5.1f s  %6.1f LUFS  ' % (nm, (b - a) / SR, studio.lufs(x[a:b])) + '  '.join('%s %.0f' % (k, v) for v, k in sorted(row, reverse=True)))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
def parts(s):
    """How long a song is, and where its parts begin (s)."""
    ck = s.clock(); return {'long': round(s.length(), 2), 'at': [round(float(ck(p.at)), 2) for p in s.parts]}
if __name__ == '__main__':
    S = all_songs(); names = [a for a in sys.argv[1:] if not a.startswith('--')] or list(S); put = '--install' in sys.argv; out = os.path.join(ROOT, 'assets', 'audio') if put else next((a[6:] for a in sys.argv if a.startswith('--out=')), '/tmp/mus'); os.makedirs(out, exist_ok=True)
    if put: book = {'music_' + s.name: parts(s) for s in (f() for f in S.values())}; json.dump(book, open(os.path.join(ROOT, 'data', 'songs.json'), 'w'), indent=1, sort_keys=True)
    for n in names:
        t = time.time(); s = S[n](); bad = score.check(s); st = {}; x = s.render(st); report(s, x, st); score.save(x, '%s/music_%s.ogg' % (out, s.name)); np.save('%s/%s.npy' % (out, s.name), x.astype(np.float16)) if '--keep' in sys.argv else None
        for b in bad[:40]: print('   !', b)
        print('   2, 4 and 8 kHz and up fitted by %s dB' % ', '.join('%+.1f' % v for v in studio.LAST_FIT))
        print('   %d notes, %.0f s to make, %.1f MB' % (len(s.ev), time.time() - t, os.path.getsize('%s/music_%s.ogg' % (out, s.name)) / 1e6), flush=True)
