#!/usr/bin/env python3
"""1.17.0: the wild serpents at rest and in a fight. Those pictures (0, 1 and 6 to 10) were older than the rest: a flat oval with a neck on it. Here
   each lies in two turns of its own body, one on the other, with its neck standing out of the middle; it draws back, strikes and is struck as one. The
   mud eel does not coil: it lies in the mud and rears.   python3 art270_serpents.py [names] | view"""
import math, sys
import numpy as np
from PIL import Image
import art171_serpents as V
from art171_serpents import P, F, colors, mark, Fig, SCALE, RAMPS, ROOT, drop, fit
POSE = {0: dict(), 1: dict(up=1.0, tongue=1), 6: dict(back=2.0, up=.6, flare=.3), 9: dict(back=4.4, up=1.4, jaw=1.2, flare=.8), 7: dict(back=-9.6, up=-6.4, jaw=2.6, flare=.5), 10: dict(back=-6.0, up=-3.4, jaw=.6), 8: dict(back=4.6, up=-2.6, shut=1, jaw=1.0)}
def head(g, hx, hy, p, c, q, dirn=(1, .3)):
    """Side on, facing right: skull, snout, a lower jaw that opens, what it wears, its eye."""
    S = p['S']; r = p['r']; j = q.get('jaw', 0); fl = q.get('flare', 0)
    if p.get('sail'): g.plate([(hx - r * .4, hy), (hx - r * (1.9 + fl * .4), hy - r * (.9 + fl * .5)), (hx - r * 1.4, hy + r * 1.7), (hx - r * .2, hy + r * 1.2)], c['f'], n=(-.2, -.1))
    if p.get('crest'): [g.plate([(hx - r * .2, hy - r * .5), (hx - r * (a + fl * .2), hy - r * (b + fl * .3)), (hx - r * .5, hy + r * .4)], c['h'], n=(-.1, -.3)) for a, b in ((.4, 1.9), (1.2, 1.5), (1.6, .7))]
    if p.get('horn'): g.limb((hx - r * .3, hy - r * .6), (hx - r * 1.1, hy - r * 1.7), 1.1, .5, c['h'])
    if j: g.limb((hx + r * .1, hy + r * .5), (hx + r * 1.35, hy + r * .7 + j), r * .5, r * .3, c['w']); g.limb((hx + r * .5, hy + r * .35), (hx + r * 1.2, hy + r * .45 + j * .5), r * .3, r * .2, 'cloth_red', edge=False)
    g.limb((hx - r * .1, hy), (hx + r * 1.7, hy + r * (.3 - j * .16)), r * .92, r * .52, c['b'])
    if not j: g.limb((hx + r * .3, hy + r * .62), (hx + r * 1.6, hy + r * .66), r * .3, r * .26, c['w'], edge=False)
    else: g.px(hx + r * 1.5, hy + r * .9 - j * .1, 'marble:4'); S > 40 and g.px(hx + r * 1.5, hy + r * .9 - j * .1 + 1, 'marble:3')
    ex, ey = hx + r * .5, hy - r * .3
    if q.get('shut'): g.line((ex - 1, ey), (ex + 1, ey), 'ink:0')
    else: g.px(ex, ey, c['e']); S > 40 and g.px(ex + 1, ey, 'ink:0')
    g.px(hx + r * 2.05, hy + r * (.1 - j * .2), 'ink:0')
    if q.get('tongue'): g.line((hx + r * 1.7, hy + r * .55), (hx + r * 2.75, hy + r * .75), 'cloth_red:3', False); g.px(hx + r * 2.75 + 1, hy + r * .75 - 1, 'cloth_red:3', False); g.px(hx + r * 2.75 + 1, hy + r * .75 + 1, 'cloth_red:3', False)
def coil(p, c, q):
    S = p['S']; g = Fig(S); G = S - 3; r = p['r']; cx = S / 2 - r * .9; w = p['L'] * .335; k = S / 48; deep = [c['b'][i] for i in (0, 0, 0, 0, 1)]
    def ring(rx, ry, cy, a0, a1, r0, r1, belly=True, tip=False):
        n = 15; pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]; R = [r0 + (r1 - r0) * i / n for i in range(n + 1)]; o = sorted(range(n), key=lambda i: pts[i][1] + pts[i + 1][1])
        for i in o: g.limb((pts[i][0], pts[i][1] + .7), (pts[i + 1][0], pts[i + 1][1] + .7), R[i] + .5, R[i + 1] + .5, deep, edge=False, flat=0)      # the dark between one turn and the next
        for i in o: g.limb(pts[i], pts[i + 1], R[i], R[i + 1], c['b'], edge=False)
        for i in o:
            m = pts[i]
            if m[1] < cy + ry * .2: continue
            if belly: g.limb((m[0], m[1] + R[i] * .62), (pts[i + 1][0], pts[i + 1][1] + R[i] * .62), R[i] * .3, R[i] * .3, c['w'], edge=False)
        for i in range(1, n, 2 if p.get('pat') == 'band' else 3):
            m = pts[i]
            if m[1] < cy - ry * .3: continue
            if p.get('pat') == 'band': g.line((m[0], m[1] - R[i] + .6), (m[0] - .4, m[1] + R[i] * .35), c['p'][3]); S > 40 and g.line((m[0] + 1, m[1] - R[i] + .8), (m[0] + .6, m[1] + R[i] * .35), c['p'][2])
            elif p.get('sail') or p.get('fins'): g.plate([(m[0] - r * .5, m[1] - R[i] + 1), (m[0] - r * .3, m[1] - R[i] - r * .7), (m[0] + r * .6, m[1] - R[i] + 1)], c['f'], n=(-.1, -.3))
            else: mark(g, (m[0], m[1] - R[i] * .3), c, p, .9 if S > 40 else .6, i)
    b = q.get('back', 0) * k; u = q.get('up', 0) * k; lift = p['up'] * (1.32 if p.get('sail') else 1.0) + r * 1.2
    ry = w * .30; low_ = G - r * .95 - ry
    g.limb((cx - w - r * 1.3, G - r * .5), (cx - w * .7, G - r * .8), .5, r * .6, c['b'])      # the end of the tail
    ring(w, ry, low_, 200, -160, r * .82, r * 1.0)                        # the lower turn, from the tail round the front and back
    ring(w * .60, ry * .62, low_ - r * 1.28, 215, -150, r * 1.0, r * .98)      # and the one that lies on it
    n0 = (cx - w * .10, low_ - r * 1.5); hx = cx + w * .34 - b; hy = n0[1] - lift - u; n1 = (cx - w * .28 - b * .35, n0[1] - lift * .52 - u * .3); m1 = ((n1[0] + hx) / 2 - r * .1, (n1[1] + hy) / 2 - r * .5)
    if q.get('back', 0) < -4: n1 = (n0[0] + (hx - n0[0]) * .34, n0[1] - lift * .62); m1 = (n0[0] + (hx - n0[0]) * .7, (n1[1] + hy) / 2 - r * .25)
    N = [n0, n1, m1, (hx, hy)]; R = [r * 1.0, r * .94, r * .84, r * .76]; fl = q.get('flare', 0)
    if p.get('hood'): g.ball((hx - r * .5, hy + r * 1.5), r * (1.25 + fl * .75), r * (2.0 + fl * .4), c['hood'], rot=-.12)
    for i in range(3): g.limb(N[i], N[i + 1], R[i], R[i + 1], c['b'], edge=i == 0)
    for i in range(3): g.limb((N[i][0] + r * .45, N[i][1] + r * .3), (N[i + 1][0] + r * .45, N[i + 1][1] + r * .3), R[i] * .42, R[i + 1] * .42, c['w'], edge=False)
    for i in range(3):
        m = ((N[i][0] + N[i + 1][0]) / 2 - r * .3, (N[i][1] + N[i + 1][1]) / 2)
        if p.get('pat') == 'band': g.line((m[0] - r * .7, m[1] - 1), (m[0] + r * .8, m[1]), c['p'][3])
        elif p.get('sail'): g.plate([(m[0] - r * .3, m[1] - r * .9), (m[0] - r * 2.1, m[1] - r * 1.1), (m[0] - r * 1.5, m[1] + r * .2), (m[0] - r * .4, m[1] + r * .8)], c['f'], n=(-.2, -.2))
        elif i: mark(g, m, c, p, .7 if S > 40 else .5, i)
    head(g, hx, hy, p, c, q); return g.done()
def eel(p, c, q, ph=None):
    """One long body with no neck to it, thickest behind the head, a fin all along its back; it lies in the mud, slides, and rears its front end to bite."""
    S = p['S']; g = Fig(S); G = S - 3; r = 2.9; b = q.get('back', 0); j = q.get('jaw', 0); n = 15; walk = ph is not None; ph = ph if walk else (.5 if q.get('tongue') else 0); rear = (0 if b == 0 else (1.4 + b * .8 if b > 0 else 2.6 + b * .06)); x0 = 4.0 + max(0, b) * .6; x1 = S - 6.4 - max(0, b) * .8 - (0 if b >= 0 else 1.6); pts = []; R = []
    for i in range(n):
        t = i / (n - 1); w = (1.5 if walk else .9) * math.sin(t * 7.2 - ph * math.pi / 2 + .6) * min(1, (1 - t) * 2.4) * min(1, t * 3 + .3); R.append(r * (.22 + .78 * min(1, t * 1.7) ** .8) * (1 if t < .8 else 1 - (t - .8) * .7)); up = rear * max(0, (t - .55) / .45) ** 1.6 * 1.5; pts.append((x0 + (x1 - x0) * t, G - max(R[-1], r * .5) - .9 + w * .8 - up))
    fin = light_(c['f']); g.plate([(x0 - 1.8, pts[0][1] - 1.8), (x0 + 1.6, pts[0][1] - .8), (x0 + 1.4, pts[0][1] + 1), (x0 - 1.4, pts[0][1] + 1.6)], fin, n=(-.2, -.1))
    g.plate([(pts[i][0], pts[i][1] - R[i] - (1.5 if i % 2 else .9) * min(1, (n - 1 - i) / 3)) for i in range(2, n - 2)] + [(pts[i][0], pts[i][1]) for i in range(n - 3, 1, -1)], fin, n=(-.1, -.4))
    for i in range(n - 1): g.limb(pts[i], pts[i + 1], R[i], R[i + 1], c['b'], edge=False)
    hx, hy = pts[-1]
    if j: g.limb((hx - 1.2, hy + 1.4), (hx + 2.6, hy + 1.8 + j * .8), 1.2, .8, c['w']); g.line((hx + .4, hy + 1.2), (hx + 2.4, hy + 1.2 + j * .3), 'cloth_red:1')
    g.limb((hx - 1, hy), (hx + 2.6, hy + (.5 if not j else -.4)), 2.5, 1.6, c['b'], edge=False)
    for i in range(3, n - 1): g.px(pts[i][0], pts[i][1] + R[i] * .62, c['w'][3]); g.px(pts[i][0] + 1, pts[i][1] + R[i] * .62, c['w'][2])
    for i in range(3, n - 3, 2): g.px(pts[i][0], pts[i][1] - R[i] * .35, c['p'][4])
    if not j: g.line((hx + 1.2, hy + 1.3), (hx + 3.6, hy + 1.1), c['w'][3])
    g.line((hx + .8, hy - .9), (hx + 1.6, hy - .9), 'ink:0') if q.get('shut') else g.px(hx + 1.4, hy - 1, c['e']); g.plate([(hx - 3.6, hy + .4), (hx - 6.2, hy + 2.6), (hx - 3.4, hy + 2.2)], fin, n=(-.1, .1)); return g.done()
def light_(r): return [r[i] for i in (1, 2, 3, 4, 4)]
def new(sid, f):
    p = P[sid]; c = colors(f, p.get('sh', 0)); fn = eel if sid == 'mud_eel' else coil; o = {i: fn(p, c, q) for i, q in POSE.items()}
    if p.get('only'): wk = (lambda ph: eel(p, c, {}, ph)) if sid == 'mud_eel' else (lambda ph: V.side(dict(p, pat=None, r=2.3, L=21.5, up=5), c, ph)); o.update({2 + i: wk(i) for i in range(4)}); o.update({15 + i: wk(i + .5) for i in range(4)})      # the two whose walk was older too
    return o
def install(sid):
    import json; path = ROOT + 'data/creatures.json'
    for v, k in (('', 1.), ('giant', 1.3), ('runt', .78), ('alpha', 1.755)):
        SCALE[0] = k; at = ROOT + ('assets/creatures/%s.png' % sid if not v else 'assets/creatures/sized/%s_%s.png' % (sid, v)); im = np.array(Image.open(at).convert('RGBA')); z = im.shape[0] // 5; low = z - 2
        for j, f in enumerate(F[sid][:5]):
            for i, a in new(sid, f).items(): im[j * z:j * z + z, i * z:i * z + z] = drop(fit(a, z), low)
        SCALE[0] = 1.; Image.fromarray(im).save(at)
        if not v: box = np.any([im[j * z:j * z + z, i * z:i * z + z, 3] > 0 for j in range(5) for i in (0, 1)], 0); full = np.any([im[j * z:j * z + z, i * z:i * z + z, 3] > 0 for j in range(5) for i in range(6)], 0)
    s = open(path).read(); D = json.loads(s)
    for e in D:
        if e['id'] == sid: m = box if sid in ('sun_cobra', 'gem_serpent', 'archive_serpent', 'sea_serpent') else full; ys, xs = np.where(m); print(sid, 'box', e['box'], '->', [int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1]); e['box'] = [int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1]
    open(path, 'w').write(json.dumps(D, separators=(',', ':')) if '": ' not in s[:400] else json.dumps(D))
if __name__ == '__main__':
    n = [a for a in sys.argv[1:] if a in P] or list(P)
    if 'view' not in sys.argv: [install(s) for s in n]; sys.exit()
    W = Image.new('RGB', (1960, len(n) * 200), (104, 146, 92))
    for j, s in enumerate(n):
        z = P[s]['S']; k = 192 // z; N = new(s, F[s][0]); N2 = new(s, F[s][3]); old = Image.open(ROOT + 'assets/creatures/%s.png' % s).convert('RGBA')
        for i, t in enumerate([Image.fromarray(N[q]) for q in (0, 1, 6, 9, 7, 10, 8)] + [Image.fromarray(N2[0] if 3 not in N else N[3]), old.crop((0, 0, z, z)), old.crop((2 * z, 0, 3 * z, z))]): t = t.resize((z * k, z * k), 0); W.paste(t, (i * 196, j * 200), t)
    W.save('/tmp/c.png')
