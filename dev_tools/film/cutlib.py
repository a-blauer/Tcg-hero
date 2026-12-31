"""The cutting table: shots from the takes, words over them, the game's own sounds and the music under them. One file a shot, joined without encoding again."""
import subprocess, os, re, json, hashlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1920, 1080, 30, 44100; F = '/tmp/film/'; OUT = F + 'shots/'
FONT = '/home/claude/tcg-dig/assets/fonts/Jersey15-Regular.ttf'
class Take:
    def __init__(s, name):
        s.name = name; s.png = os.path.isdir(F + name); s.m = {}; s.ev = []
        for l in open(F + name + '.log', errors='ignore'):
            q = re.search(r'HARV CUT (\S+) (in|out) (\d+)', l)
            if q: s.m.setdefault(q[1], {})[q[2]] = int(q[3])
            q = re.search(r'HARV EV (.+) (\d+)\s*$', l)
            if q: s.ev.append((q[1].strip(), int(q[2])))
    def at(s, scene, off=0): return s.m[scene]['in'] + off
    def when(s, scene, what, k=0):
        a, b = s.m[scene]['in'], s.m[scene].get('out', 10 ** 9); l = [f for n, f in s.ev if a <= f <= b and n.startswith(what)]; return l[k]
    def wav(s):
        p = F + s.name + '_a.wav'
        src = (F + s.name + '/f.wav') if s.png else (F + s.name + '.avi')
        if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(src): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ar', str(SR), '-ac', '2', p], check=True)
        from scipy.io import wavfile; return wavfile.read(p)[1].astype(np.float32) / 32768.0
    def frames(s, a, n, step=1.0):
        """n pictures from picture a on, as arrays at full size (step: 2 takes every second one, 0.5 each one twice)"""
        want = [a + int(i * step) for i in range(n)]
        if s.png:
            last = None; im = None
            for f in want:
                if f != last: im = np.asarray(Image.open(F + s.name + '/f%08d.png' % f).convert('RGB').resize((W, H), Image.NEAREST)); last = f
                yield im
        else:
            lo, hi = want[0], want[-1]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.4f' % max(0.0, lo / FPS - 0.004), '-i', F + s.name + '.avi', '-frames:v', str(hi - lo + 1), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            i = lo - 1; im = None
            for f in want:
                while i < f:
                    b = p.stdout.read(W * H * 3)
                    if len(b) < W * H * 3: break
                    im = np.frombuffer(b, np.uint8).reshape(H, W, 3); i += 1
                yield im
            p.stdout.close(); p.kill(); p.wait()
TAKES = {}
def take(n):
    if n not in TAKES: TAKES[n] = Take(n)
    return TAKES[n]
def ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
_words = {}
def words(text, size=92, small=False):
    """A line in the game's own letters: cream, a dark edge, a soft shadow."""
    k = (text, size)
    if k not in _words:
        f = ImageFont.truetype(FONT, size); b = f.getbbox(text, stroke_width=0); w, h = b[2] - b[0] + 60, b[3] - b[1] + 60; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x, y = 30 - b[0], 30 - b[1]
        for r, a in [(14, 26), (10, 40), (7, 60)]: d.text((x, y + 6), text, font=f, fill=(14, 8, 18, a), stroke_width=r, stroke_fill=(14, 8, 18, a))
        d.text((x, y + 5), text, font=f, fill=(26, 16, 28, 255), stroke_width=5, stroke_fill=(26, 16, 28, 255)); d.text((x, y), text, font=f, fill=(255, 241, 207, 255), stroke_width=5, stroke_fill=(26, 16, 28, 255)); d.text((x, y), text, font=f, fill=(255, 241, 207, 255)); _words[k] = np.asarray(im).astype(np.float32) / 255.0
    return _words[k]
def lay(fr, im, cx, cy, a=1.0):
    h, w = im.shape[:2]; x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return fr
    s = im[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] * a; r = fr[y0:y1, x0:x1].astype(np.float32); fr = fr.copy() if not fr.flags.writeable else fr; fr[y0:y1, x0:x1] = (r * (1 - al) + s[..., :3] * 255.0 * al).astype(np.uint8); return fr
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '30', '-bf', '2', '-x264-params', 'scenecut=0:open-gop=0', '-video_track_timescale', '30000']
def crop_of(fr, box):
    """box (x, y, k): the part of the picture that is W/k wide, its corner at x, y, shown k times as large (k whole, so every pixel stays whole)"""
    x, y, k = box; w, h = int(round(W / k)), int(round(H / k)); q = fr[y:y + h, x:x + w]
    if k == int(k): return np.repeat(np.repeat(q, int(k), 0), int(k), 1)
    return np.asarray(Image.fromarray(np.ascontiguousarray(q)).resize((W, H), Image.BILINEAR))      # (1.5: a pixel of the game is three pixels here, and only its very edge is blended; laid out by the nearest one, letters came out with strokes of uneven width)
def push_in(fr, k, q):
    """The view goes from the whole picture to (x1, y1, k1) between pictures k0 and k2, easing in and out: q = (k0, k2, x1, y1, k1)."""
    k0, k2, x1, y1, k1 = q; u = ease((k - k0) / max(1, k2 - k0))
    if u <= 0: return fr
    z = k1 ** u; t = (1 - 1 / z) / (1 - 1 / k1); x, y = x1 * t, y1 * t; return np.asarray(Image.fromarray(np.ascontiguousarray(fr)).resize((W, H), Image.BILINEAR, box=(x, y, min(W, x + W / z), min(H, y + H / z))))
def shot_file(i, s, t0, caps, force=False):
    own = [c for c in caps if c['a'] < t0 + s['n'] and c['b'] > t0]; tk = take(s['take']) if s.get('take') else None
    src = (F + s['take'] + ('/f.wav' if tk.png else '.avi')) if tk else ''; key = hashlib.md5(json.dumps([2 if s.get('crop') and s['crop'][2] != int(s['crop'][2]) else 0, {k: v for k, v in s.items() if k not in ('snd', 'fn', 'up', 'tail', 'late')}, s.get('fnv'), t0 if own else 0, own, os.path.getmtime(src) if src else 0], sort_keys=True, default=str).encode()).hexdigest()[:12]; p = OUT + '%s_%s.mp4' % (s['id'], key)
    if os.path.exists(p) and not force: return p
    tmp = OUT + 'tmp_%s.mp4' % s['id']; e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-'] + ENC + [tmp], stdin=subprocess.PIPE); n = 0
    it = tk.frames(s['a'], s['n'], s.get('step', 1.0)) if tk else (np.zeros((H, W, 3), np.uint8) for _ in range(s['n']))
    for k, fr in enumerate(it):
        if s.get('push'): fr = push_in(fr, k, s['push'])
        elif s.get('go') and s.get('crop'): k0, k1, x1, y1 = s['go']; u = ease((k - k0) / max(1, k1 - k0)); q = s['crop']; fr = crop_of(fr, (int(round(q[0] + (x1 - q[0]) * u)), int(round(q[1] + (y1 - q[1]) * u)), q[2]))      # (go: the view moves over to another place between two pictures)
        elif s.get('crop'): q = s['crop']; pn = s.get('pan', (0, 0)); fr = crop_of(fr, (int(q[0] + pn[0] * k), int(q[1] + pn[1] * k), q[2]))      # (pan: so many pixels a picture)
        fr = np.array(fr)
        if s.get('dim'): a0, a1 = s['dim']; g = a0 + (a1 - a0) * k / max(1, s['n'] - 1); fr = (fr * g).astype(np.uint8)
        if s.get('fn'): fr = s['fn'](fr, k, s)
        if s.get('flash') and k < s['flash']: g = 1.0 - k / s['flash']; fr = (fr + (255.0 - fr) * g * 0.75).astype(np.uint8)
        for c in own:
            t = t0 + k
            if c['a'] <= t < c['b']: u = ease((t - c['a']) / 6.0); v = ease((c['b'] - 1 - t) / 5.0); fr = lay(fr, words(c['text'], c.get('size', 92)), W / 2 + c.get('x', 0), c.get('y', 930) + (1 - u) * 26, min(u, v))
        e.stdin.write(fr.tobytes()); n += 1
    e.stdin.close(); assert e.wait() == 0 and n == s['n'], (s['id'], n, s['n']); os.replace(tmp, p); return p
def lufs(x):
    from scipy.signal import lfilter
    y = lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585], x, axis=0), axis=0); n = int(.4 * SR); h = n // 4
    p = np.array([(y[i:i + n] ** 2).mean(0).sum() for i in range(0, max(1, len(y) - n), h)]); l = -.691 + 10 * np.log10(p + 1e-12); g = p[l > -70]
    if not len(g): return -99.0
    t = -.691 + 10 * np.log10(g.mean()) - 10; return float(-.691 + 10 * np.log10(p[l > max(-70, t)].mean()))
def limit(x, top=0.86, look=.004, back=.10):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    pk = np.abs(x).max(1); n = int(look * SR); g = np.minimum(1.0, top / np.maximum(1e-9, maximum_filter1d(pk, 2 * n + 1))); k = np.exp(-1 / (back * SR)); o = np.empty_like(g); c = 1.0
    for i, v in enumerate(g): c = v if v < c else min(v, 1 - (1 - c) * k); o[i] = c
    return x * uniform_filter1d(o, n)[:, None]
