"""Renders the sounds and puts how loud each is into data/audio_mix.json.
    python3 render.py [names]          without names all of them, into ../../assets/audio
    python3 render.py look <names>     only draws them: /tmp/foley/look.png (waveform and spectrogram of every take) and prints what they are like
    python3 render.py keep             copies the recordings in use into rec/, cut short, so that the set can be rendered without the library
Never run art_src/mix_audio.py: it would set every level back to what it was in 0.90."""
import sys, os, json, wave, zlib, importlib, glob, re, numpy as np
import kit; from kit import *
from reg import REG, TRIM
AUDIO = os.path.join(HERE, '..', '..', 'assets', 'audio'); MIX = os.path.join(HERE, '..', '..', 'data', 'audio_mix.json')
for p in sorted(glob.glob(os.path.join(HERE, 'set_*.py'))): importlib.import_module(os.path.basename(p)[:-3])
def takes(name):
    fn, n, lv = REG[name]; xs = []
    for k in range(n):
        r = np.random.default_rng(zlib.crc32(('%s/%d' % (name, k)).encode())); x = np.asarray(fn(r, k), dtype=np.float64); x = fade_ends(hp(x - x.mean(), 48, 3), 0.0006, 0.004); e = np.abs(x) > np.abs(x).max() * 0.0012; xs.append(x[:min(len(x), len(e) - int(e[::-1].argmax()) + N(0.01))])
        xs[-1] = fade_ends(xs[-1], 0.0006, 0.008)
    crest = [20 * np.log10(np.abs(x).max()) - kloud(x) for x in xs]; low = min(crest) + 4.0; xs = [limit(x, c - low) if c > low else x for x, c in zip(xs, crest)]      # a take with one sharp edge in it is rounded off, or it would play softer than the others
    L = [kloud(x) for x in xs]; ref = float(np.mean(L)); xs = [x * 10 ** ((ref - l) / 20) for x, l in zip(xs, L)]; pk = max(np.abs(x).max() for x in xs); return [x / pk * 10 ** ((-1 + TRIM[name]) / 20) for x in xs]
def write(path, x):
    x = np.clip(x, -1, 1); x[0] = 0.0; x[-1] = 0.0; w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(x * 32767).astype('<i2').tobytes()); w.close()
def look(names, out='/tmp/foley/look.png'):
    from PIL import Image, ImageDraw
    os.makedirs('/tmp/foley', exist_ok=True); rows = []
    for nm in names:
        for k, x in enumerate(takes(nm)):
            m = measure(x); print('%-14s %d  %.2f s  loud %.1f  center %5d Hz  strongest %5d  dies %.3f  low %.2f  high %.2f' % (nm, k + 1, m['sec'], kloud(x), m['hz'], m['top'], m['dies'], m['low'], m['high'])); rows.append((nm, k, x))
            write('/tmp/foley/%s_%d.wav' % (nm, k + 1), x.copy())
    W = 300; H = 116; per = 6; im = Image.new('RGB', (W * per, H * ((len(rows) + per - 1) // per)), (12, 12, 16)); dr = ImageDraw.Draw(im); from matplotlib import colormaps as cm; lut = (np.array([cm['magma'](i)[:3] for i in range(256)]) * 255).astype(np.uint8)
    for i, (nm, k, x) in enumerate(rows):
        ox, oy = (i % per) * W, (i // per) * H; dur = max(0.25, len(x) / SR); n = N(dur); y = np.zeros(n); y[:len(x)] = x[:n]; nf = 1024; hop = max(1, n // (W - 6)); fr = np.stack([np.abs(np.fft.rfft(y[j:j + nf] * np.hanning(len(y[j:j + nf])), nf)) for j in range(0, max(1, n - 64), hop)][:W - 6], 1); S = 20 * np.log10(fr + 1e-6); S = np.clip((S - S.max() + 72) / 72, 0, 1)
        f = np.fft.rfftfreq(nf, 1 / SR); ys = np.geomspace(60, 16000, 78)[::-1]; idx = np.searchsorted(f, ys).clip(0, len(f) - 1); im.paste(Image.fromarray(lut[(S[idx] * 255).astype(int)]), (ox + 3, oy + 34)); a = np.abs(y); b = [a[j:j + hop].max() for j in range(0, n, hop)][:W - 6]
        for q, v in enumerate(b): dr.line([ox + 3 + q, oy + 23 - v * 10, ox + 3 + q, oy + 23 + v * 10], fill=(120, 200, 160))
        dr.text((ox + 4, oy + 1), '%s %d  %.2fs' % (nm, k + 1, len(x) / SR), fill=(240, 240, 240))
    im.save(out)
def keep():
    """Every recording in use, from its start to a little past the last piece that is taken, into rec/ as .ogg."""
    import amb, subprocess
    for nm in sorted(REG): takes(nm)
    for nm in amb.ALL: amb.make(nm)
    os.makedirs(kit.KEEP, exist_ok=True); n = 0; total = 0
    for nm, d in sorted(kit.USED.items()):
        x = kit.raw(nm); i = int(np.argmax(np.abs(x) > 0.03)); x = x[:i + N(d + 0.6)]; p = os.path.join(kit.KEEP, nm + '.ogg'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '6', p], input=(x * 0.9).astype('<f4').tobytes(), check=True); n += 1; total += os.path.getsize(p)
    print(n, 'recordings kept, %.1f MB' % (total / 1e6))
def main(a):
    if a and a[0] == 'look': return look(a[1:] or sorted(REG))
    if a and a[0] == 'keep': return keep()
    names = a or sorted(REG); D = json.load(open(MIX)); txt = open(MIX).read()
    for nm in names:
        xs = takes(nm); fn, n, lv = REG[nm]; old = [p for p in glob.glob(os.path.join(AUDIO, nm + '*.wav')) if re.fullmatch(re.escape(nm) + r'(_\d+)?\.wav', os.path.basename(p))]
        for k, x in enumerate(xs): write(os.path.join(AUDIO, nm + ('' if k == 0 else '_%d' % (k + 1)) + '.wav'), x)
        for p in old:
            q = re.fullmatch(re.escape(nm) + r'_(\d+)\.wav', os.path.basename(p))
            if q and int(q.group(1)) > n: os.remove(p); os.path.exists(p + '.import') and os.remove(p + '.import')
        D['level'][nm] = lv; D['sfx'][nm] = round(lv - kloud(xs[0]), 1); D['variants'].pop(nm, None)
        if n > 1: D['variants'][nm] = n
        print('%-14s %d take(s) %s s  gain %.1f' % (nm, n, ' '.join('%.2f' % (len(x) / SR) for x in xs), D['sfx'][nm]))
    open(MIX, 'w').write(json.dumps(D, indent=1, sort_keys=True) + ('\n' if txt.endswith('\n') else ''))
if __name__ == '__main__': main(sys.argv[1:])
