import sys, os, subprocess; sys.path.insert(0, '/tmp/w/film2')
from cutlib import *
B = 15                                                            # one beat: fifteen pictures (120 a minute)
S = []; C = []; T0 = 0
def shot(id, tk, a, n, **o):
    """n pictures of a take from picture a on. crop (x, y, k), step, flash, dim, snd: how loud its own sound is (dB), tail: how long that rings on after the cut (seconds)"""
    global T0; S.append(dict(id=id, take=tk, a=int(a), n=int(n), t0=T0, **o)); T0 += int(n)
def say(text, a, b, **o): C.append(dict(text=text, a=int(a), b=int(b), **o))
def bar(n): return n * 60
def here(): return T0
exec(open('/tmp/w/film2/edl.py').read())
def guard():
    """No shot may run past the scene it is from (the window has closed by then, and the shop's floor flashes up): every picture of a shot lies inside its scene, two short of its end."""
    bad = []
    for s in S:
        if not s.get('take'): continue
        m = take(s['take']).m; last = s['a'] + int((s['n'] - 1) * s.get('step', 1.0)); q = [(k, v) for k, v in m.items() if v['in'] <= s['a'] and s['a'] < v.get('out', 10 ** 9)]
        if not q: bad.append((s['id'], 'begins outside every scene', s['a'])); continue
        k, v = q[0]
        if last > v.get('out', 10 ** 9) - 2: bad.append((s['id'], 'runs past the end of', k, last - v['out'] + 2))
    for b in bad: print('NOT INSIDE ITS SCENE', b)
    return bad
def jumps():
    """The finished film, picture by picture: a jump within six pictures of a cut is something that does not belong there."""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', F + 'silent.mp4', '-vf', 'scale=160:90:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; f = np.frombuffer(p, np.uint8).reshape(-1, 90, 160, 3).astype(int); d = np.abs(np.diff(f, axis=0)).mean((1, 2, 3))
    for s in S:
        q = d[s['t0']:s['t0'] + s['n'] - 1]
        if len(q) < 4: continue
        m = float(np.median(q)); j = [(int(i), round(float(q[i]), 1)) for i in range(len(q)) if q[i] > max(25.0, m * 8)]
        if j: print('jump in %-9s (%d pictures, from %d): %s%s' % (s['id'], s['n'], s['t0'], j[:6], '   <-- close to the cut' if any(i < 6 or i > len(q) - 7 for i, _ in j) else ''))
def main():
    if guard() and '-f' not in sys.argv: return
    only = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != 'all' else None; files = []; print('%d shots, %d pictures, %.1f s' % (len(S), T0, T0 / FPS))
    from concurrent.futures import ThreadPoolExecutor
    def one(q): return shot_file(q[0], q[1], q[1]['t0'], C)
    L = [(i, s) for i, s in enumerate(S) if only is None or s['id'] in only]
    with ThreadPoolExecutor(2) as ex: files = list(ex.map(one, L))
    if only is not None: print(files); return
    open(F + 'list.txt', 'w').write(''.join("file '%s'\n" % f for f in files)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', F + 'list.txt', '-c', 'copy', F + 'silent.mp4'], check=True)
    jumps(); sound(); os.makedirs('/tmp/out', exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', F + 'silent.mp4', '-i', F + 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', F + 'film.mp4'], check=True); print('made', os.path.getsize(F + 'film.mp4') // 1024, 'KB')
def sound():
    from scipy.io import wavfile
    N = int(T0 / FPS * SR); fx = np.zeros((N + SR * 4, 2), np.float32); mu = wavfile.read(F + 'score.wav')[1].astype(np.float32) / 32768.0
    for s in S:
        if not s.get('take') or s.get('snd') is None: continue
        w = take(s['take']).wav(); a = int((s['a'] + s.get('late', 0)) / FPS * SR); n = int(s['n'] * s.get('step', 1.0) / FPS * SR); tail = int(s.get('tail', 0.12) * SR); seg = w[a:a + n + tail].copy()
        if s.get('step', 1.0) != 1.0: idx = np.arange(0, len(seg) - 1, s['step']); seg = seg[idx.astype(int)]; n = int(s['n'] / FPS * SR)      # (a take run faster: its sound with it)
        if not len(seg): continue
        lv = lufs(seg[:n]) if n > SR * .45 else lufs(np.concatenate([seg[:n]] * (1 + int(SR * .9 / max(1, n)))))      # what the take gave is brought to what is asked for (LUFS), within reason
        up = float(np.clip(s['snd'] - lv, -14.0, s.get('up', 13.0))) if lv > -60 else 0.0; print('   %-9s %6.1f -> %5.1f' % (s['id'], lv, lv + up)) if '-v' in sys.argv else None
        i = int(0.008 * SR); seg[:i] *= np.linspace(0, 1, i)[:, None]; k = min(len(seg), max(1, len(seg) - n)); seg[-k:] *= (np.linspace(1, 0, k) ** 2)[:, None]; t = int(s['t0'] / FPS * SR); seg *= 10 ** (up / 20.0); e = min(len(fx), t + len(seg)); fx[t:e] += seg[:e - t]
    for q in EXTRA:                                               # single sounds of the game laid in by hand: (picture, file, dB)
        w = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/home/claude/tcg-dig/assets/audio/' + q[1], '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True).stdout; w = np.frombuffer(w, np.float32).reshape(-1, 2) * 10 ** (q[2] / 20.0); t = int(q[0] / FPS * SR); e = min(len(fx), t + len(w)); fx[t:e] += w[:e - t]
    fx = fx[:N]; mu = mu[:N]
    if len(mu) < N: mu = np.concatenate([mu, np.zeros((N - len(mu), 2), np.float32)])
    from scipy.ndimage import uniform_filter1d
    env = np.sqrt(np.maximum(0.0, uniform_filter1d((fx.astype(np.float64) ** 2).mean(1), int(.09 * SR)))); duck = 1.0 / (1.0 + np.clip(env / 0.12, 0, 1.5) * 0.36); duck = uniform_filter1d(duck, int(.05 * SR)); x = mu * duck[:, None] + fx
    f = int(1.6 * SR); x[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]; x *= 10 ** ((-14.0 - lufs(x)) / 20.0); x = limit(x)
    wavfile.write(F + 'mix.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); print('sound: %.1f LUFS in all, music alone %.1f, effects alone %.1f' % (lufs(x), lufs(mu), lufs(fx)))
if __name__ == '__main__': main()
