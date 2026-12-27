#!/usr/bin/env python3
"""1.17.0: the steps between the steps. Every wild creature and enemy walked on four pictures from the side and two from the front; this paints the
   ones between (at half a step each) with the same painters, and adds them to the end of each sheet: columns 15 to 18, the side walk between 2-3, 3-4,
   4-5 and 5-2; 19 and 20, both feet down, coming and going; and 21 to 24, a blow drawn back and landed, seen from the front and from behind. The first fifteen columns are not touched (each is painted again and compared).
   `python3 art270_walk.py [names]` installs; `try` only says what would work."""
import importlib.util, os, re, sys, types, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..') + '/'; sys.path.insert(0, HERE); CRE = ROOT + 'assets/creatures/'
def cyc(T, ph):
    """T at a whole step, or half way between two; numbers, or numbers in tuples."""
    if ph is None: return T[None] if isinstance(T, dict) else T[0]
    n = len(T) if not isinstance(T, dict) else 4; i = int(math.floor(ph)); f = ph - i
    if f == 0: return T[i % n if not isinstance(T, dict) else i]
    return mix(T[i % n], T[(i + 1) % n], f)
def at11(T, i):
    """A table with an entry for each side picture: 2.5 is between 2 and 3, 5.5 between 5 and 2."""
    if float(i).is_integer(): return T[int(i)]
    a = int(math.floor(i)); return mix(T[a], T[2 if a == 5 else a + 1], .5)
def mix(a, b, f=.5):
    if isinstance(a, dict): return {k: mix(a[k], b.get(k, a[k]), f) for k in a}
    if isinstance(a, (tuple, list)): return type(a)(mix(x, y, f) for x, y in zip(a, b))
    if isinstance(a, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float)): return a
    return a * (1 - f) + b * f
class Mids(list): pass
def enum_(L): return zip((2.5, 3.5, 4.5, 5.5), L) if isinstance(L, Mids) else enumerate(L)
def tri(x): return 1 - abs(x % 2 - 1)
MID = [False]                      # True while the steps between are painted: the front pictures then have both feet down
def FV(): return ((1, 0), (1, 0), (2, 0), (2, 0)) if MID[0] else ((1, -1), (1, 1), (2, -1), (2, 1))
def FI(): return ((1, 2), (1, 2), (2, 2), (2, 2)) if MID[0] else ((1, 1), (1, 3), (2, 1), (2, 3))
def FJ(): return ((1, .5), (1, .5), (2, .5), (2, .5)) if MID[0] else ((1, 0), (1, 1), (2, 0), (2, 1))
def FS(s, to=0): return to if MID[0] else s
_mods = {}
def tables(s, key, fn):
    """Every `(...)[key]` and `{...}[key]` becomes `fn((...), key)`; so does LEGS[key] and WALK[key]."""
    i = 0
    while True:
        i = s.find('[%s]' % key, i)
        if i < 0: return s
        end = i; c = s[i - 1]
        if c in ')}':
            d = 0; j = i - 1
            while True:
                if s[j] in ')}]': d += 1
                elif s[j] in '({[': d -= 1
                if d == 0: break
                j -= 1
            if s[j - 1].isalnum() or s[j - 1] == '_': i = end + 1; continue       # a call, not a table
        else:
            j = i
            while s[j - 1].isalnum() or s[j - 1] == '_': j -= 1
            if s[j:i] not in ('LEGS', 'WALK'): i = end + 1; continue
        t = '%s(%s, %s)' % (fn, s[j:i], key); s = s[:j] + t + s[i + len(key) + 2:]; i = j + len(fn) + 1
def painter(name):
    """The painter's own script, reading its tables of steps through cyc() and at11()."""
    if name in _mods: return _mods[name]
    s = open(HERE + '/%s.py' % name).read(); s = s.replace('enumerate(SP)', 'enum_(SP)')
    if name.startswith('art200') or name in ('art171_beasts', 'art171_wild'): s = tables(tables(tables(s, "p['ph']", 'cyc'), 'ph', 'cyc'), 'i', 'at11')
    s = s.replace('(i % 2) * 5', 'tri(i) * 5').replace("((k + p['ph']) % 2)", "tri(k + p['ph'])")
    s = s.replace('for v, s in ((1, -1), (1, 1), (2, -1), (2, 1))', 'for v, s in FV()').replace('for v, i in ((1, 1), (1, 3), (2, 1), (2, 3))', 'for v, i in FI()').replace('for v, i in ((1, 0), (1, 1), (2, 0), (2, 1))', 'for v, i in FJ()')
    for q in ('', 'K, '):
        for v in (1, 2): s = s.replace('d(PA(), %s%d, -1), d(PA(), %s%d, 1)' % (q, v, q, v), 'd(PA(), %s%d, FS(-1)), d(PA(), %s%d, FS(1))' % (q, v, q, v)).replace('d(PA(), %s%d, -.3), d(PA(), %s%d, .8)' % (q, v, q, v), 'd(PA(), %s%d, FS(-.3, .25)), d(PA(), %s%d, FS(.8, .25))' % (q, v, q, v))
    m = types.ModuleType('w_' + name); m.__file__ = HERE + '/%s.py' % name; m.__dict__.update(cyc=cyc, at11=at11, enum_=enum_, tri=tri, FV=FV, FI=FI, FJ=FJ, FS=FS); _mods[name] = m
    for dep in re.findall(r'^(?:from|import) (art\w+)', s, re.M):        # what it builds on is read the same way
        if dep != name and dep in ('art171_beasts', 'art171_folk', 'art171_wild', 'art200_kit', 'art200_beasts', 'art200_more', 'art200_birds', 'art200_small'): sys.modules[dep] = painter(dep)
    exec(compile(s, m.__file__, 'exec'), m.__dict__); return m
def mids(poses):
    """The four poses half way between the walking ones (2 to 5 of a painter's side poses)."""
    out = Mids()
    for k in range(4):
        a, b = poses[2 + k], poses[2 + (k + 1) % 4]; q = mix(a, b)
        if 'ph' in a and a['ph'] is not None: q['ph'] = a['ph'] + .5
        out.append(q)
    return out
def shifted(f, d):
    S = f.shape[0]; q = np.zeros_like(f); q[max(0, d):S + min(0, d)] = f[max(0, -d):S - max(0, d)]; return q if d else f
def V_fit(a, z): return _mods['art171_serpents'].fit(a, z)
def low(f): r = np.where((f[..., 3] > 0).any(1))[0]; return int(r.max()) if len(r) else 0
def add(row15, raw15, side, fr, bk, act=()):
    """One row of a sheet with its six new pictures, each set down on the ground as the old ones of its lot were."""
    S = raw15[0].shape[0]; out = [row15[:, i * S:i * S + S] for i in range(15)]
    for f in side: out.append(shifted(f, low(out[2]) - low(raw15[2]) if low(raw15[2]) else 0))
    out.append(shifted(fr, low(out[11]) - low(raw15[11]))); out.append(shifted(bk, low(out[13]) - low(raw15[13])))
    for i, f in enumerate(act): j = 11 if i < 2 else 13; out.append(shifted(f, low(out[j]) - low(raw15[j])))      # 21 to 24: the blow, drawn back and landed, coming and going
    return np.concatenate(out, 1)
def jobs():
    """name -> [sheet files with the size each is painted at], a function that gives (raw 15, side 4, front mid, back mid) for a row."""
    J = {}
    K = painter('art200_kit')
    for mod in ('art200_beasts', 'art200_more', 'art200_small', 'art200_birds'):
        M = painter(mod)
        for n in M.SET:
            def go(k, row, M=M, n=n):
                L = K.LK[n][row]; sp = M.SP; fo = M.__dict__.get('frames_of'); got = []
                K.SCALE[0] = k; raw = M.SET[n](L)
                try:
                    MID[0] = True; MP = mids(list(sp)); keep = {q: q.SP for q in _mods.values() if 'SP' in q.__dict__}
                    for q in keep: q.SP = MP
                    if fo: M.frames_of = lambda side, front: [side(p) for p in MP] + [front(0, 0), front(1, 0)]
                    z = M.SET[n](L); side = z[:4]; fr, bk = (z[4], z[5]) if len(z) == 6 else (z[4], z[6]); act = []
                    if fo: M.frames_of = lambda side, front: [None] * 4 + [front(0, 1), front(1, 1)]
                    for a in ('up', 'hit'): K.ACT[0] = a; z = M.SET[n](L); act.append((z[4], z[5]) if len(z) == 6 else (z[4], z[6]))
                    act = [act[0][0], act[1][0], act[0][1], act[1][1]]
                finally:
                    MID[0] = False; K.SCALE[0] = 1.; K.ACT[0] = None
                    for q in keep: q.SP = keep[q]
                    if fo: M.frames_of = fo
                return raw, side, fr, bk, act
            J[n] = (go, 5)
    B, W, F, Me = painter('art171_beasts'), painter('art171_wild'), painter('art171_folk'), painter('art170_meadow')
    def still(M, fn):
        """Front pictures with both feet down: the two walking poses F1 and F2 made the standing one, and step 0 where a painter takes a step."""
        keep = {}
        for nm in ('F1', 'F2'):
            if nm in M.__dict__: keep[nm] = M.__dict__[nm]; M.__dict__[nm] = B.P()
        for nm in ('quadf', 'hulkf', 'birdf', 'boarf', 'apef', 'stalkerf', 'eelf', 'crawlerf', 'lurkerf'):
            if nm in M.__dict__: keep[nm] = M.__dict__[nm]; M.__dict__[nm] = lambda o, b, s, g=keep[nm]: g(o, b, 0)
        try: return fn()
        finally: M.__dict__.update(keep)
    def beast(M, make):
        def go(k, row):
            f = make(row); sp = M.SP; B.SCALE[0] = k; raw = f(); act = []
            try:
                M.SP = B.SP = mids(list(sp)); z = still(M, f); side = z[:4]; fr, bk = z[4], z[6]
                was = (B.F1, B.F2, M.F1, M.F2)
                for a, q in (('up', B.P(up=1, jaw=1.2)), ('hit', B.P(hit=1, jaw=2.4, bob=1))): B.ACT[0] = a; B.F1 = B.F2 = M.F1 = M.F2 = q; z = f(); act.append((z[4], z[6]))
                B.F1, B.F2, M.F1, M.F2 = was; act = [act[0][0], act[1][0], act[0][1], act[1][1]]
            finally: M.SP = B.SP = sp; B.SCALE[0] = 1.; B.ACT[0] = None
            return raw, side, fr, bk, act
        return go
    for n in B.BEASTS: J[n] = (beast(B, lambda row, n=n: B.BEASTS[n]), 1)
    for n in W.SET: J[n] = (beast(W, lambda row, n=n: W.SET[n][row]), 5)
    def folk(o):
        def go(k, row):
            F.SCALE[0] = k; raw = F.frames(o); PS = F.poses(F.WAY[o['weapon']]); side = [F.person(p, o) for p in mids(PS)]; fr, bk = F.front(o, False, 0, .5), F.front(o, True, 0, .5); act = [F.front(o, b, act=a) for b in (False, True) for a in ('up', 'hit')]; F.SCALE[0] = 1.; return raw, side, fr, bk, act
        return go
    for n in F.FOLK: J[n] = (folk(F.FOLK[n]), 1)
    # the village chiefs and the great beasts: one row, one size (art171_bosses.py)
    X = painter('art171_bosses'); G2 = X.grounded
    for n in X.CHIEFS: J['chiefs/' + n] = (folk(X.CHIEFS[n]), 1, 1.6 if n in X.BIG else 1.2)
    for n in X.BEASTS:
        def great(k, row, n=n):
            out = beast(B, lambda row: X.BEASTS[n])(k, 0); sw = (lambda fr: X.swap(fr, X.SWAPS[n])) if n in X.SWAPS else (lambda fr: fr); return sw(out[0]), sw(out[1]), sw([out[2]])[0], sw([out[3]])[0], sw(out[4])
        J['beasts/' + n] = (great, 1, 2.0)
    Q = painter('art211_boar'); BS = sys.modules['art200_beasts']; KT = painter('art200_kit')      # Old Bristleback has a painter of its own
    def boar(k, row):
        KT.SCALE[0] = k; raw = Q.SPEC(Q.K); fo = BS.frames_of
        try: MID[0] = True; MP = mids(list(BS.SP)); BS.frames_of = lambda side, front: [side(p) for p in MP] + [front(0, 0), front(1, 0)]; z = Q.SPEC(Q.K); BS.frames_of = lambda side, front: [front(0, 1), front(1, 1)]; act = []; KT.ACT[0] = 'up'; act += Q.SPEC(Q.K); KT.ACT[0] = 'hit'; act += Q.SPEC(Q.K)
        finally: MID[0] = False; BS.frames_of = fo; KT.SCALE[0] = 1.; KT.ACT[0] = None
        return raw, z[:4], z[4], z[5], [act[0], act[2], act[1], act[3]]
    J['beasts/meadow'] = (boar, 1, 2.0)
    # the serpents (art171_serpents.py): two of them have no painted side walk of this kind, so theirs is held a picture longer
    V = painter('art171_serpents')
    for n in V.P:
        def snake(k, row, n=n):
            p = V.P[n]; c = V.colors(V.F[n][row], p.get('sh', 0)); V.SCALE[0] = k; raw = [None] * 15; new = V.new(n, V.F[n][row])
            side = [V.side(p, c, q + .5) for q in range(4)] if not p.get('only') else None; fr, bk = V.front(p, c, 0, 0), V.front(p, c, 1, 0); act = []
            for b in (0, 1):
                for a in ('up', 'hit'): V.ACT[0] = a; act.append(V.front(p, c, b, 1))
            V.ACT[0] = None; V.SCALE[0] = 1.; return new, side, fr, bk, act
        J[n] = (snake, 5, 'serpent')
    return J, F, B
if __name__ == '__main__':
    J, F, B = jobs(); a = [q for q in sys.argv[1:] if q != 'try'] or list(J); bad = {}
    for n in a:
        go, rows = J[n][:2]; kind = J[n][2] if len(J[n]) > 2 else None; done = []
        for v, k in (('', 1.), ('giant', 1.3), ('runt', .78), ('alpha', 1.755)) if not isinstance(kind, float) else (('', kind),):
            path = CRE + ('%s.png' % n if not v else 'sized/%s_%s.png' % (n, v))
            if not os.path.exists(path): continue
            old = np.array(Image.open(path).convert('RGBA')); S = old.shape[0] // rows
            if old.shape[1] in (S * 21, S * 25): old = old[:, :S * 15]
            if old.shape[1] != S * 15: bad[n] = 'shape %s' % (old.shape,); break
            try:
                out = []
                for r in range(rows):
                    raw, side, fr, bk, *act = go(k, r); act = act[0] if act else (); row = old[r * S:r * S + S]
                    if kind == 'serpent':            # set down on the row the standing picture stands on
                        lo = low(old[:S, :S]); six = [shifted(V_fit(f, S), lo - low(V_fit(f, S))) if f is not None else row[:, (2 + i) * S:(2 + i) * S + S] for i, f in enumerate((side or [None] * 4) + [fr, bk] + list(act))]
                        out.append(np.concatenate([row] + six, 1)); continue
                    if raw[0].shape[0] != S: raise ValueError('painted at %d, sheet at %d' % (raw[0].shape[0], S))
                    for i in (2, 3, 11): 
                        q = row[:, i * S:i * S + S]; same = (shifted(raw[i], low(q) - low(raw[i])) == q).all()
                        if not same: raise ValueError('picture %d is not what the painter paints (%d px off)' % (i, int(np.any(shifted(raw[i], low(q) - low(raw[i])) != q, -1).sum())))
                    done_ = add(row, raw, side, fr, bk, act)
                    foot = max(low(done_[:, i * S:i * S + S]) for i in range(15))
                    for i in range(15, done_.shape[1] // S):         # 1.22.0: none of the new ones stands lower than the old ones by more than a pixel (the largest boar's front legs ran out of the picture)
                        q = done_[:, i * S:i * S + S]
                        if low(q) > foot + 1: done_[:, i * S:i * S + S] = shifted(q, foot - low(q))
                    out.append(done_)
                    if 'try' in sys.argv and v == '':
                        def near_(i): q = out[-1][:, i * S:i * S + S, 3] > 0; return {w for w, t in (('top', q[1].any()), ('foot', q[-2].any()), ('side', q[:, 1].any() or q[:, -2].any())) if t}
                        def off_(i): q = out[-1][:, i * S:i * S + S, 3] > 0; return ''.join(w for w, t in ((' top', q[0].any()), (' foot', q[-1].any()), (' left', q[:, 0].any()), (' right', q[:, -1].any())) if t)
                        was_ = set().union(*[near_(i) for i in range(15)]); cut_ = {off_(i) for i in range(15)}
                        for i in range(15, out[-1].shape[1] // S):
                            if near_(i) - was_ or off_(i) not in cut_: print('  touches', n, i, near_(i) - was_, 'CUT' + off_(i) if off_(i) else '')
                done.append((path, np.concatenate(out, 0)))
            except Exception as e: bad[n] = '%s: %s' % (type(e).__name__, e); break
            if 'try' in sys.argv: break
        if n not in bad and 'try' not in sys.argv:
            for path, im in done: Image.fromarray(im).save(path)
    print(len(a) - len(bad), 'good;', len(bad), 'not:'); [print('  ', k, v) for k, v in bad.items()]
