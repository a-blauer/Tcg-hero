"""Render every effect to 44.1 kHz 16-bit mono wav (0.90.0: the whole set, made from scratch; nothing sampled).

    cd art_src/sfx90 && python3 render.py ../../assets/audio && cd .. && python3 mix_audio.py
    python3 sfx90/qc.py ../assets/audio --sheets /tmp/sfx    # levels, clicks, DC, how tonal; waveform + spectrogram sheets to look at

The recipes are in sounds_shop.py (interface, shop, stations), sounds_fight.py (combat, magic, jingles) and sounds_life.py
(footsteps, the world's work, creatures); the building blocks in kit.py. Each take has its own fixed seed, so a render is
the same every time.

Takes are name.wav, name_2.wav, name_3.wav ... (the game's convention; src/sfx.gd picks among them). The takes of one sound are
brought to the same loudness, then the set is scaled so its loudest peak sits at -1 dBFS: how loud a sound plays in the game is
the mix sheet's business (art_src/mix_audio.py), not the file's.
"""
import sys, os, zlib, wave, numpy as np
from kit import SR, kloud, fade_ends, limit, hp
from reg import REG, LIMIT
import sounds_shop, sounds_fight, sounds_life, sounds_arms, sounds_steps, sounds_foes, sounds_gather, sounds_dig  # noqa: F401  (they register their recipes)

CEIL = 10 ** (-1.0 / 20)

def write(path, x):
    x = np.clip(np.asarray(x, dtype=np.float64), -1, 1)
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.round(x * 32767).astype('<i2').tobytes()); w.close()

def render(name, out):
    fn, takes = REG[name]; xs = []
    for k in range(takes):
        r = np.random.default_rng(zlib.crc32(('%s/%d' % (name, k)).encode()))
        x = limit(np.asarray(fn(r, k), dtype=np.float64), LIMIT[name]); x = fade_ends(hp(x - x.mean(), 22, 1), 0.0008, 0.004)
        xs.append(x)
    L = [kloud(x) for x in xs]; ref = float(np.mean(L))
    xs = [x * 10 ** ((ref - l) / 20) for x, l in zip(xs, L)]
    pk = max(np.abs(x).max() for x in xs); xs = [x / pk * CEIL for x in xs]
    for k, x in enumerate(xs):
        x[0] = 0.0; x[-1] = 0.0
        write(os.path.join(out, name + ('' if k == 0 else '_%d' % (k + 1)) + '.wav'), x)
    return [len(x) / SR for x in xs]

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); names = sys.argv[2:] or sorted(REG)
    bad = []
    for nm in names:
        try:
            ds = render(nm, out); print('%-14s %d take(s)  %s s' % (nm, len(ds), ' '.join('%.2f' % d for d in ds)))
        except Exception as ex:
            import traceback; tb = traceback.extract_tb(ex.__traceback__)[-1]; bad.append(nm); print('FAILED %s: %s (line %d: %s)' % (nm, ex, tb.lineno, tb.line[:90]))
    if bad: print('FAILED', bad); sys.exit(1)
