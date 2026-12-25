"""1.7.0: the wild serpents travel stretched out. At rest and when they strike they coil and rear as before (those frames are kept);
walking (2-5), coming toward you (11-12) and going away (13-14) are drawn here with the 1.7.0 kit, in each form's own colors.
    python3 art171_serpents.py [names] | view"""
import math, sys
import numpy as np
from PIL import Image
import art170_kit2 as K2
from art170_kit2 import Fig, RAMPS, ROOT, SCALE
import art92_cr2_serpents as A, art92_cr3_reptiles as B, art92_cr4_bugs as C, art92_cr4_under as D
F = {'sun_cobra': B.COBRA_FORMS, 'grass_viper': B.VIPER_FORMS, 'gem_serpent': C.SERP_FORMS, 'archive_serpent': D.ARCH_FORMS, 'sea_serpent': A.SERPENT_FORMS, 'mud_eel': A.EEL_FORMS}
# S the frame, r how thick, L how long it lies side on, up how high it holds its head, hd the head's length
P = {'sun_cobra': dict(S=48, r=3.0, L=34, up=9, hood=1), 'gem_serpent': dict(S=48, r=3.6, L=33, up=8, horn=1, pat='gem'), 'archive_serpent': dict(S=48, r=3.6, L=33, up=8, crest=1, pat='band', sh=1),
     'sea_serpent': dict(S=64, r=4.0, L=46, up=13, fins=1, sail=1), 'grass_viper': dict(S=32, r=2.1, L=23, up=4, pat='gem', only=(11, 12, 13, 14)), 'mud_eel': dict(S=32, r=2.2, L=22, up=1.5, fins=1, squat=.8, only=(11, 12, 13, 14))}
def st(f, key, df=None, n=5):
    r = f.get(key, df)
    if r is None: return None
    r, i = (r[0], r[1]) if isinstance(r, tuple) else (r, f.get(key + '_first', 1)); m = len(RAMPS[r]) - 1; return ['%s:%d' % (r, max(0, min(m, i - 1 + j))) for j in range(n)]
def colors(f, sh=0):
    b = st(f, 'body'); b = [b[max(0, i - sh)] for i in range(5)]; c = dict(b=b, w=st(f, 'belly', 'fur_cream'), p=st(f, 'pat') or st(f, 'dark') or st(f, 'fin') or b, h=st(f, 'horn') or st(f, 'horns') or st(f, 'fin') or b, f=st(f, 'fin') if isinstance(f.get('fin'), str) else (st(f, 'pat') or b), hood=st(f, 'hood') or b)
    e = f.get('eye', ('ink', 0)); c['e'] = '%s:%d' % (e[0], min(e[1] + 1, len(RAMPS[e[0]]) - 1)) if e[0] != 'ink' else 'ink:0'; return c
def mark(g, q, c, p, k, i):
    if p.get('pat') == 'gem' or p.get('hood'): g.plate([(q[0] - 1.7 * k, q[1]), (q[0], q[1] - 1.3 * k), (q[0] + 1.7 * k, q[1]), (q[0], q[1] + 1.3 * k)], c['p'], edge=False)
def side(p, c, ph):
    """Side on: the wave runs from the head to the tail, a quarter of its length to a frame; the head stays level."""
    S = p['S']; g = Fig(S); G = S - 3; r = p['r']; n = 13; x1 = S / 2 + p['L'] / 2 - r * 1.6; x0 = S / 2 - p['L'] / 2; amp = r * 1.15; pts = []; R = []
    for i in range(n):
        t = i / (n - 1); u = min(1, (1 - t) * 3); y = G - r * (.35 + .65 * min(1, t * 2.4)) - amp * (.5 + .5 * math.sin(t * 9.4 - ph * math.pi / 2)) * u * (.45 + .55 * min(1, t * 2)); pts.append((x0 + (x1 - x0) * t, y)); R.append(r * (.28 + .72 * min(1, t * 2.2)))
    hx, hy = x1 + r * 1.0, G - r - p['up']; nk = (x1 + r * .9, G - r - p['up'] * .45)
    if p.get('sail') or p.get('crest') or p.get('fins'):
        for i in range(2, n - 1, 2 if S > 40 else 3): q = pts[i]; g.plate([(q[0] - r * .7, q[1] - R[i] + 1), (q[0] - r * .7, q[1] - R[i] - r * .75), (q[0] + r * .6, q[1] - R[i] + 1)], c['f'], n=(-.1, -.3))
    for i in range(n - 1): g.limb(pts[i], pts[i + 1], R[i], R[i + 1], c['b'], edge=False)
    for i in range(3, n - 1): q = pts[i]; g.limb((q[0], q[1] + R[i] * .55), (pts[i + 1][0], pts[i + 1][1] + R[i] * .55), R[i] * .34, R[i] * .34, c['w'], edge=False)
    for i in range(2, n - 1, 2):
        q = pts[i]
        if p.get('pat') == 'band': g.line((q[0], q[1] - R[i] + 1), (q[0] - 1, q[1] + R[i] * .4), c['p'][3]), g.line((q[0] + 1, q[1] - R[i] + 1), (q[0], q[1] + R[i] * .4), c['p'][2])
        else: mark(g, (q[0], q[1] - R[i] * .35), c, p, .9 if S > 40 else .6, i)
    g.limb(pts[-1], nk, r, r * .86, c['b']); g.limb(nk, (hx, hy), r * .86, r * .74, c['b'], edge=False); g.limb((pts[-1][0] + r * .55, pts[-1][1]), (hx + r * .4, hy + 1), r * .4, r * .32, c['w'], edge=False)
    if p.get('hood'): g.ball((hx - r * .3, hy + r * 1.3), r * 1.15, r * 1.9, c['hood'], rot=-.12); g.ball((hx + r * .35, hy + r * 1.5), r * .5, r * 1.5, c['w'], edge=False)
    if p.get('sail'): g.plate([(hx - r * .4, hy), (hx - r * 1.9, hy - r * .9), (hx - r * 1.4, hy + r * 1.7), (nk[0] - r * .5, nk[1])], c['f'], n=(-.2, -.1))
    if p.get('crest'): [g.plate([(hx - r * .2, hy - r * .5), (hx - r * a, hy - r * b), (hx - r * .5, hy + r * .4)], c['h'], n=(-.1, -.3)) for a, b in ((.4, 1.9), (1.2, 1.5), (1.6, .7))]
    if p.get('horn'): g.limb((hx - r * .3, hy - r * .6), (hx - r * 1.1, hy - r * 1.7), 1.1, .5, c['h'])
    g.limb((hx - r * .1, hy), (hx + r * 1.7, hy + r * .3), r * .92, r * .52, c['b']); g.limb((hx + r * .3, hy + r * .62), (hx + r * 1.6, hy + r * .66), r * .3, r * .26, c['w'], edge=False); ex, ey = hx + r * .5, hy - r * .3
    g.px(ex, ey, c['e']); S > 40 and g.px(ex + 1, ey, 'ink:0'); g.px(hx + r * 2.05, hy + r * .1, 'ink:0')
    if ph == 1 and (p.get('hood') or p.get('horn')): g.line((hx + r * 2.3, hy + r * .6), (hx + r * 2.9, hy + r * .9), 'cloth_red:3', True)
    return g.done()
ACT = [None]      # 1.17.0: 'up' or 'hit': a blow drawn back or landed, seen from the front or from behind
def front(p, c, back, s):
    """Toward you or away: the body is drawn out behind it along the ground in bends that change sides."""
    S = p['S']; g = Fig(S); G = S - 3; r = p['r']; x = S / 2; n = 6; dy = r * 1.22 * p.get('squat', 1); w = r * 1.35 * s; top = G - r - dy * (n - 1)
    Q = [(x + w * math.sin(i * 1.35 + (0 if s > 0 else .25)) * (.35 + .65 * min(1, i / 2)), top + i * dy) for i in range(n)]; R = [r * k for k in ((.3, .55, .78, .92, 1, 1) if not back else (1, 1, .92, .78, .55, .28))]; H = p['up'] * .75; AT = ACT[0]
    if AT: H = H * (.55 if AT == 'up' else 1.0) + (0 if AT == 'up' else r * 1.5) if back else (H + r * 1.1 if AT == 'up' else max(r * .2, H * .42))      # toward you it rears, then comes down at you; away from you it gathers, then shoots out
    def dress(i):
        q = Q[i]; k = .5 + .5 * R[i] / r
        if p.get('pat') == 'band' and i < n - 1: a = Q[i + 1]; m = ((q[0] + a[0]) / 2, (q[1] + a[1]) / 2); g.line((m[0] - R[i] + 1, m[1]), (m[0] + R[i] - 1, m[1]), c['p'][3])
        elif p.get('sail') or p.get('fins'): g.plate([(q[0] - r * .4, q[1]), (q[0], q[1] - r * 1.1 * k), (q[0] + r * .5, q[1])], c['f'], n=(-.1, -.3))
        else: mark(g, (q[0], q[1] - R[i] * .3), c, p, k * (1 if S > 40 else .7), i)
    def head(hx, hy):
        if p.get('hood'): g.ball((hx, hy + r * .9), r * 1.75, r * 1.75, c['hood']); (g.ball((hx, hy + r * 1.2), r * .7, r * 1.4, c['w'], edge=False) if not back else mark(g, (hx, hy + r), c, p, 1.2, 0))
        if p.get('sail') or p.get('fins'): [g.plate([(hx + q * r * .7, hy - r * .3), (hx + q * r * 2.0, hy - r * .9), (hx + q * r * 1.0, hy + r * .7)], c['f'], n=(q * .2, -.2)) for q in (-1, 1)]
        if p.get('crest'): [g.plate([(hx + a * r * .4 - r * .4, hy), (hx + a * r * .95, hy - r * (1.9 - abs(a) * .5)), (hx + a * r * .4 + r * .4, hy)], c['h'], n=(a * .1, -.3)) for a in (-1, 0, 1)]
        g.ball((hx, hy), r * 1.12, r * .92, c['b'])
        if p.get('horn'): [g.limb((hx + q * r * .6, hy - r * .5), (hx + q * r * 1.05, hy - r * 1.6), 1.1, .5, c['h']) for q in (-1, 1)]
        if back: return
        g.ball((hx, hy + r * .5), r * .78, r * .5, c['w'], edge=False); [g.px(hx + q - .5, hy + r * .25, 'ink:0') for q in ((0, 1) if S < 40 else (-1, 2))]
        if AT: j = r * (.8 if AT == 'up' else 1.25); g.plate([(hx - r * .7, hy + r * .5), (hx + r * .7, hy + r * .5), (hx + r * .5, hy + r * .5 + j), (hx - r * .5, hy + r * .5 + j)], ['ink:0', 'cloth_red:0', 'cloth_red:0', 'cloth_red:1', 'cloth_red:2'], edge=False); [g.px(hx + q * r * .5 - .5, hy + r * .5 + a, 'petal_white:4') for q in (-1, 1) for a in ((0, 1) if r > 2.4 else (0,))]
        for q in (-1, 1): ex = hx + q * r * .66 - .5; g.px(ex, hy - r * .22, c['e']); S > 40 and g.px(ex, hy - r * .22 + 1, 'ink:0')
        if s > 0 and not AT and (p.get('hood') or p.get('horn') or S == 32 and not p.get('fins')): g.px(hx - .5, hy + r * 1.05, 'cloth_red:3'); g.px(hx - .5, hy + r * 1.05 + 1, 'cloth_red:3')
    if back: a = (Q[0][0] * .5 + x * .5, Q[0][1] - H); g.limb(a, Q[0], r * .8, R[0], c['b']); head(a[0], a[1])
    for i in range(n - 1): g.limb(Q[i], Q[i + 1], R[i], R[i + 1], c['b'], edge=False)
    for i in range(n): dress(i)
    if not back: a = (Q[-1][0] * .5 + x * .5 - w * .3, Q[-1][1] - H); g.limb(Q[-1], a, r, r * .82, c['b']); g.limb((Q[-1][0], Q[-1][1] + r * .4), (a[0], a[1] + r * .4), r * .5, r * .45, c['w'], edge=False); head(a[0], a[1])
    return g.done()
def new(sid, f):
    p = P[sid]; c = colors(f, p.get('sh', 0)); o = {i: (lambda i=i: side(p, c, i - 2)) for i in (2, 3, 4, 5)}; o.update({11: lambda: front(p, c, 0, 1), 12: lambda: front(p, c, 0, -1), 13: lambda: front(p, c, 1, 1), 14: lambda: front(p, c, 1, -1)}); return {i: v() for i, v in o.items() if i in p.get('only', o)}
def drop(im, low):
    d = low - int(np.where((im[..., 3] > 0).any(1))[0].max()); q = np.zeros_like(im); H = len(im); q[max(0, d):H + min(0, d)] = im[max(0, -d):H - max(0, d)]; return q
def fit(a, z):
    d = (z - a.shape[0]) // 2; return np.pad(a, ((2 * d, 0), (d, d), (0, 0))) if d > 0 else (a[-2 * d:, -d:d] if d < 0 else a)      # some sized sheets were rounded a little differently
def install(sid):
    for v, k in (('', 1.), ('giant', 1.3), ('runt', .78), ('alpha', 1.755)):
        path = ROOT + ('assets/creatures/%s.png' % sid if not v else 'assets/creatures/sized/%s_%s.png' % (sid, v)); im = np.array(Image.open(path).convert('RGBA')); z = im.shape[1] // 15; low = int(np.where((im[:z, :z, 3] > 0).any(1))[0].max()); SCALE[0] = k
        for j, f in enumerate(F[sid][:im.shape[0] // z]):
            for i, a in new(sid, f).items(): a = fit(a, z); im[j * z:j * z + z, i * z:i * z + z] = drop(a, low)
        SCALE[0] = 1.; Image.fromarray(im).save(path)
    print(sid, 'done')
if __name__ == '__main__':
    n = [a for a in sys.argv[1:] if a in P] or list(P)
    if 'view' not in sys.argv: [install(s) for s in n]
    W = Image.new('RGB', (1920, 5 * 192 if len(n) == 1 else len(n) * 192), (92, 134, 80))
    for j, s in enumerate(n):
        im = Image.open(ROOT + 'assets/creatures/%s.png' % s).convert('RGBA'); z = P[s]['S']; k = 192 // z; N = new(s, F[s][0])
        for i, fr in enumerate((0, 2, 3, 4, 5, 11, 12, 13, 14, 7)): t = Image.fromarray(N[fr]) if fr in N else im.crop((fr * z, 0, fr * z + z, z)); t = t.resize((z * k, z * k), 0); W.paste(t, (i * 192, j * 192), t)
    W.save('/tmp/c.png')
