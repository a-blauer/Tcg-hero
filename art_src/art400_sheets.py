"""1.28.0: the pictures the game shows, drawn from the models: assets/clay/<id>.png and data/clay/<id>.json (src/clay.gd reads them).

  python3 art400_sheets.py [names] [--base]   draws and installs them (all, without a word: about forty minutes; --base: not the giants, runts and alphas; --sized: only those)
  python3 art400_sheets.py look <names>   puts a finished sheet's pictures back together, in every look, to /tmp/clay/sheet.png

Every creature is seen from five sides (s from the side, q coming at a slant, f coming, r going at a slant, b going; the other three are those turned round) in every picture
of every movement (art400_moves.ANIMS). A giant, a runt and an alpha have pictures of their own size, drawn as large as they are and not enlarged.

A sheet holds no colors but numbers: a pixel's red is the number of its color, and the first rows of the sheet are the colors themselves, a row for each look (Common to
Mythic). So one drawing serves all five, and nothing has to be colored while the game runs: the shader looks the color up.
"""
import json, os, sys, time
from multiprocessing import Pool
from art400_wild import *
from art340_bodies import bars
from art400_moves import ANIMS
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ART = os.path.join(ROOT, 'assets/clay'); DATA = os.path.join(ROOT, 'data/clay')
VIEWS = 'sqfrb'; SIZES = {'': 1.0, 'giant': 1.3, 'runt': .78, 'alpha': 1.755}
HOP = (.16, .72)                                                     # between these a hopping thing is in the air: it moves only then


class Codes:
    """The colors of one creature, by what they are: (what it is made of, which tone). A pixel carries the number of one; what color that is depends on the look."""
    def __init__(s): s.names = {}; s.used = {}
    def name(s, n): return s.names.setdefault(n, len(s.names))
    def index(s, code): return s.used.setdefault(int(code), len(s.used) + 1)
    def color(s, code, coat):
        n = list(s.names)[code // 8]; t = code % 8; r = coat.get(n, n); r = r[0] if isinstance(r, tuple) else r; R = PAL.ramp(r)
        if t < 6: return tuple(R[min(t, len(R) - 1)][:3])
        c = R[0] if t == 6 else R[1]; ink = PAL.col('ink', 1)
        return tuple(int(u * .30 + w * .70) for u, w in zip(c[:3], ink[:3])) if sum(c[:3]) > 250 else tuple(c[:3])


def encode(shot, coat, st, C, more=None):
    """What art400_clay.paint does, with a code for each pixel in place of a color (0 where there is nothing)."""
    W, H = shot.w, shot.h; full = shot.full; names = shot.model.mats; nl = np.clip((shot.nor * shot.L).sum(2), 0, 1); sh = 1 - st.shadow * (1 - np.clip(shot.val['lit'], 0, 1)); ao = 1 - st.ao * (1 - shot.val['ao'])
    v = (st.amb + st.sky * shot.nor[..., 1] + st.key * nl * sh) * ao; ton = np.zeros((H, W), int); who = np.full((H, W), -1); half = unit(shot.L + np.array([0, 0, 1.0])); spec = np.clip((shot.nor * half).sum(2), 0, 1)
    if more is not None: v = v + more(shot)
    for i, n in enumerate(names):
        q = full & (shot.mat == i)
        if not q.any(): continue
        c = coat[n]; o = c[1] if isinstance(c, tuple) else {}; t = np.ones((H, W), int)
        for k in o.get('cuts', st.cuts): t += v > k
        t += np.round(shot.val['ton']).astype(int) + o.get('shift', 0); g = o.get('gloss')
        if g: t = np.where(spec > g, np.maximum(t, 4), t)
        t = np.clip(t, o.get('lo', 1), o.get('hi', 4))
        if 'flat' in o: t[:] = o['flat']
        ton[q] = t[q]; who[q] = C.name(n)
    if st.clean: ton = tidy(ton, shot.key, full)
    if st.line:
        behind = np.zeros((H, W), bool)
        for dx, dy in SIDES: d = _near_(shot.dep, dx, dy, -1e9); f = _near_(full, dx, dy, False); behind |= full & f & (d - shot.dep > st.gap)
        for i, n in enumerate(names): q = behind & (shot.mat == i); c = coat[n]; k = c[1].get('line', st.line) if isinstance(c, tuple) else st.line; ton[q] = np.maximum(st.floor, ton[q] - k)
    code = np.where(full, who * 8 + ton, -1)
    for m in shot.model.marks:                                       # eyes and the like (art400_clay.set_marks)
        x, y, z = shot.at(m['at'])
        if m['n'] is not None and (shot.M @ m['n'])[2] < m.get('sees', .12): continue
        ix, iy = int(math.floor(x)), int(math.floor(y))
        if not (0 <= ix < W and 0 <= iy < H): continue
        if m.get('hides', True) and full[iy, ix] and shot.dep[iy, ix] > z + m.get('deep', 2.2) * shot.k: continue
        art = m['art']; art = art(shot) if callable(art) else art
        if not art: continue
        ox, oy = m.get('hold', (len(art[0]) // 2, len(art) // 2))
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch in '. ': continue
                xx, yy = ix + i - ox, iy + j - oy; r, t = m['key'][ch]
                if 0 <= xx < W and 0 <= yy < H and (code[yy, xx] >= 0 or m.get('free')): code[yy, xx] = C.name(r) * 8 + min(t, 5)
    if st.rim:                                                       # the outline (art400_clay.rim)
        op = code >= 0; ring = grow(op) & ~op; out = code.copy()
        for y, x in zip(*np.nonzero(ring)):
            best = None
            for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W and op[yy, xx]:
                    q = code[yy, xx] // 8 * 8 + (7 if st.lift and dy == 1 and code[yy, xx] % 8 >= 3 else 6); s_ = sum(C.color(q, coat))
                    if best is None or s_ < best[0]: best = (s_, q)
            if best is not None: out[y, x] = best[1]
        code = out
    return code
from art400_clay import _near as _near_


def picture(name, view, anim, i, n, k, C, ss=3):
    """One picture, cut close: its codes, and where its corner is from the point it stands on (and where its face is, for a boss)."""
    s, o, dx = seen(name, view, anim, i, n, k, ss=ss); c = CREATURES[name][1]; code = encode(s, coat(name, 0, **c), o.get('style', S_), C, (lambda q: grain(q, *o['grain'])) if 'grain' in o else None)
    ys, xs = np.nonzero(code >= 0); a, b_, c_, d = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; face = None
    if 'does' in o or '/' in name or name.startswith('boss_'): f = getattr(s.b, 'HF', None) or getattr(s.b, 'HD', None) or s.b.T; x, y, z = s.at(o['mouth'](s.b) if 'mouth' in o else f.p(2., -1., 0.)); face = (int(round(x)) + s.corner[0], int(round(y)) + s.corner[1])
    return code[c_:d, a:b_], s.corner[0] + int(a), s.corner[1] + int(c_), face


def steps(o):
    """How far it gets in one round of its walk and of its run, in pixels at its usual size (0: it goes by the clock, on wings or in the air)."""
    K = MV.kind(o); g = o.get; k = g('scale', 1.)
    if K == 'quad': S = g('stride', 9.) * k; return S / .62, S * 1.55 / .32
    if K == 'walker': S = g('stride', 7.) * k; return S / .60, S * 1.5 / .42
    if K == 'bird': S = g('stride', 6.) * k; return (0, 0) if g('fly') else (S / .60, S * 1.5 / .42)
    if K == 'bug': return (0, 0) if g('fly') else (16. * k, 16. * k)
    w = g('way', 'hop'); return {'hop': (26. * k, 34. * k), 'fly': (0, 0), 'slither': (g('wave', 17.) * k,) * 2, 'creep': (9. * k, 9. * k)}[w]
def anims(name):
    """What it can do: its own way of running, if it has one, and whether it puts its head down to eat."""
    o = CREATURES[name][0]; K = MV.kind(o); a = [q for q in ANIMS if q != 'eat']
    if 'does' in o: return ['idle', 'walk', 'back', 'hit', 'hurt'] + list(o['does'])
    if (K == 'soft') or (K in ('bird', 'bug') and o.get('fly')): a.remove('run')
    if K in ('quad', 'bird') and not name.startswith(('foe_', 'boss_')) and '/' not in name and o.get('eats', True): a.append('eat')
    return a


def sheet_of(job):
    """All pictures of one creature at one size: the packed codes, where each picture is, and the colors."""
    name, size = job; k = SIZES[size]; C = Codes(); P = []; A = {}; kept = {}; o = CREATURES[name][0]; does = o.get('does', {}); ss = 2 if k * o.get('scale', 1.) > 1.5 else 3; t0 = time.time()
    for anim in anims(name):
        n = does[anim]['n'] if anim in does else ANIMS[anim]; A[anim] = [n]
        for v in VIEWS:
            if (anim == 'eat' or does.get(anim, {}).get('two')) and v in 'frb': A[anim].append(A[anim][{'f': 2, 'r': 1, 'b': 1}[v]]); continue
            A[anim].append(len(P))
            for i in range(n): P.append(picture(name, v, anim, i, n, k, C, ss))
    # packed on shelves, the tallest first; the same picture twice is kept once
    rows = 5; order = sorted(range(len(P)), key=lambda i: (-P[i][0].shape[0], -P[i][0].shape[1])); area = sum(p[0].shape[0] * p[0].shape[1] for p in P); wide = max(256, int(math.ceil(math.sqrt(area * 1.06) / 64)) * 64, max(p[0].shape[1] for p in P)); x, y, tall = 0, rows + 1, 0; at = [None] * len(P)
    for i in order:
        c = P[i][0]; key = (c.shape, c.tobytes())
        if key in kept: at[i] = kept[key]; continue
        h, w = c.shape
        if x + w > wide: x = 0; y += tall + 1; tall = 0
        at[i] = kept[key] = (x, y); x += w + 1; tall = max(tall, h)
    out = np.zeros((y + tall, wide, 4), np.uint8); F = []
    for i, (c, ox, oy, _) in enumerate(P):
        x, y = at[i]; h, w = c.shape; F += [x, y, w, h, ox, oy]; idx = np.zeros((h, w), np.uint8)
        for u in np.unique(c): 
            if u >= 0: idx[c == u] = C.index(u)
        q = c >= 0; out[y:y + h, x:x + w, 0][q] = idx[q]; out[y:y + h, x:x + w, 1][q] = idx[q]; out[y:y + h, x:x + w, 2][q] = idx[q]; out[y:y + h, x:x + w, 3][q] = 255
    one = name.startswith(('foe_', 'boss_')) or '/' in name or 'does' in o; assert len(C.used) < 255, (name, len(C.used)); looks = [coat(name, L, **CREATURES[name][1]) for L in range(1 if one else 5)]; out[0:len(looks), :256, 3] = 255
    for L, ct in enumerate(looks):
        for code, j in C.used.items(): out[L, j, :3] = C.color(code, ct)
    st = P[A['idle'][1]]; info = {'f': F, 'a': A, 'high': -st[2], 'wide': st[0].shape[1]}
    if size == '':                                                   # where its body is, for whatever hits it (HurtShape): a stack of bars for each movement and side
        B = {}
        for anim in A:
            if anim in ('fall', 'eat'): continue
            B[anim] = []
            for j in range(5):
                L = [P[A[anim][1 + j] + i] for i in range(A[anim][0])]; x0 = min(p[1] for p in L); x1 = max(p[1] + p[0].shape[1] for p in L); y0 = min(p[2] for p in L); y1 = max(p[2] + p[0].shape[0] for p in L); half = max(-x0, x1, 8) + 1; hh = -y0 + max(y1, 0) + 1; cell = max(2 * half, hh + 4); occ = np.zeros((len(L), cell, cell), bool); foot = cell - 3
                for q, (c, ox, oy, _) in enumerate(L):
                    c = c[:max(0, 3 - oy)] if oy + c.shape[0] > 3 else c; occ[q, foot + oy:foot + oy + c.shape[0], cell // 2 + ox:cell // 2 + ox + c.shape[1]] = c >= 0
                B[anim].append([int(v) for r in bars(occ.mean(0), cell) for v in r])
        info['b'] = B
    if one: info['one'] = 1
    if P[0][3] is not None: info['m'] = [v for p in P for v in p[3]]
    if does: info['acts'] = {a: {k_: v for k_, v in q.items() if k_ != 'two'} for a, q in does.items()}
    K = MV.kind(o); w, q = steps(o); head = {'step': [round(w, 2), round(q, 2)], 'way': K if K != 'soft' else o.get('way', 'hop'), 'air': o.get('high', 0.) * o.get('scale', 1.) if K == 'bird' and o.get('fly') else 0, 'hop': [.12, .68] if o.get('more_pose') is SO.leaps else list(HOP)}
    return name, size, out, info, head, time.time() - t0


def install(names, sizes=None, procs=2, only=False):
    """sizes: which of the three other sizes to draw as well (None: all of them). The ones a creature has already are kept."""
    os.makedirs(ART, exist_ok=True); os.makedirs(DATA, exist_ok=True); jobs = []; got = {}
    for n in names:
        p = os.path.join(DATA, n + '.json'); jobs += [(n, s) for s in SIZES if (s == '' and not only) or (s and not n.startswith(('foe_', 'boss_')) and '/' not in n and 'does' not in CREATURES[n][0] and (sizes is None or s in sizes)) or (s == 'giant' and n.startswith('foe_') and (sizes is None or s in sizes))]      # (an enemy comes in one more size: a captain's)
        if os.path.exists(p): got[n] = {s: z for s, z in json.load(open(p))['sizes'].items() if (n, s) not in jobs}
    left = {n: sum(j[0] == n for j in jobs) for n in names}; t0 = time.time(); done = 0
    with Pool(procs) as pool:
        for name, size, out, info, head, t in pool.imap_unordered(sheet_of, jobs):
            os.makedirs(os.path.dirname(os.path.join(ART, name)), exist_ok=True); os.makedirs(os.path.dirname(os.path.join(DATA, name)), exist_ok=True); Image.fromarray(out, 'RGBA').save(os.path.join(ART, name + ('_' + size if size else '') + '.png'), optimize=True); got.setdefault(name, {})[size] = info; done += 1; left[name] -= 1
            if left[name] == 0:
                d = {**head, 'sizes': got[name]}
                with open(os.path.join(DATA, name + '.json'), 'w') as f: json.dump(d, f, separators=(',', ':'))
            print('%4d/%d %s %s %dx%d %.1fs, %.0fs so far' % (done, len(jobs), name, size, out.shape[1], out.shape[0], t, time.time() - t0), flush=True)


def back(name, size='', look=0):
    """A sheet's pictures as they will be seen: [(movement, side, [pictures])]."""
    im = np.array(Image.open(os.path.join(ART, name + ('_' + size if size else '') + '.png'))); d = json.load(open(os.path.join(DATA, name + '.json')))['sizes'][size]; pal = im[look, :256, :3]; out = []
    for a, q in d['a'].items():
        for j, v in enumerate(VIEWS):
            L = []
            for i in range(q[0]):
                x, y, w, h, ox, oy = d['f'][(q[1 + j] + i) * 6:(q[1 + j] + i) * 6 + 6]; c = im[y:y + h, x:x + w]; p = np.zeros((h, w, 4), np.uint8); p[..., :3] = pal[c[..., 0]]; p[..., 3] = c[..., 3]; L.append((Image.fromarray(p, 'RGBA'), ox, oy))
            out.append((a, v, L))
    return out


def book():
    """assets/ui/boss_book.png and data/boss_book.json: every boss at rest, coming at a slant, in plain colors, and where its face is: for the map, the board and the list of bosses
    (cut from their sheets once here: reading a whole sheet back for each of them held the game up)."""
    ids = sorted(n for n in CREATURES if n.startswith(('beasts/', 'chiefs/', 'boss_')) and os.path.exists(os.path.join(DATA, n + '.json'))); L = []
    for n in ids:
        d = json.load(open(os.path.join(DATA, n + '.json')))['sizes']['']; im = np.array(Image.open(os.path.join(ART, n + '.png'))); k = d['a']['idle'][2]; x, y, w, h, ox, oy = d['f'][k * 6:k * 6 + 6]; c = im[y:y + h, x:x + w]; p = np.zeros((h, w, 4), np.uint8); p[..., :3] = im[0, :256, :3][c[..., 0]]; p[..., 3] = c[..., 3]
        L.append((n, p, d['m'][k * 2] - ox, d['m'][k * 2 + 1] - oy))
    L.sort(key=lambda q: -q[1].shape[0]); W = 1024; x = y = tall = 0; at = {}
    for n, p, fx, fy in L:
        h, w = p.shape[:2]
        if x + w > W: x = 0; y += tall + 1; tall = 0
        at[n] = [x, y, w, h, fx, fy]; x += w + 1; tall = max(tall, h)
    out = np.zeros((y + tall, W, 4), np.uint8)
    for n, p, _, _ in L: x, y, w, h = at[n][:4]; out[y:y + h, x:x + w] = p
    Image.fromarray(out, 'RGBA').save(os.path.join(ROOT, 'assets/ui/boss_book.png'), optimize=True); json.dump(at, open(os.path.join(ROOT, 'data/boss_book.json'), 'w'), separators=(',', ':')); print('boss book:', len(at), out.shape)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'book': book()
    elif a and a[0] == 'look':
        rows = []
        for n in a[1].split(','):
            for look in range(5 if len(a) > 2 else 1):
                R = back(n, look=look)
                for v in VIEWS:
                    L = [p for (an, vv, ps) in R if vv == v for p in ps[:4]]; x0 = min(p[1] for p in L); y0 = min(p[2] for p in L); w = max(p[1] + p[0].width for p in L) - x0; h = max(p[2] + p[0].height for p in L) - y0; r = Image.new('RGBA', (len(L) * (w + 3), h + 3), (96, 132, 78, 255))
                    for i, p in enumerate(L): r.alpha_composite(p[0], (i * (w + 3) + p[1] - x0, p[2] - y0))
                    rows.append(r)
        o = Image.new('RGBA', (max(r.width for r in rows), sum(r.height for r in rows)), (96, 132, 78, 255)); y = 0
        for r in rows: o.alpha_composite(r, (0, y)); y += r.height
        o.convert('RGB').save('/tmp/clay/sheet.png'); print(o.size)
    else:
        sizes = None if '--base' not in a else (); global_only = '--sized' in a; a = [q for q in a if not q.startswith('--')]; names = [n for q in a for n in q.split(',')] or list(CREATURES); install([n for n in names if n in CREATURES], sizes, only=global_only)
