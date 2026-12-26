#!/usr/bin/env python3
"""1.18.0: THE LORDS ACT. Eleven of the twelve lords of the zones did every move they have with the same five pictures. Each now has acts of its own: how it
draws back for this move and not another, how it strikes, how it runs, bellows, leaps and lands, how it stands dazed or spent, and how it falls, seen
from the side, and where it matters from the front and behind.

    python3 art281_lords.py look <boss> [act ...]     draws its acts to /tmp/c.png, one act a row
    python3 art281_lords.py sheet [boss ...]          writes assets/creatures/boss_<x>.png again (25 pictures a row) from its painter
    python3 art281_lords.py acts [boss ...]           writes assets/creatures/boss_<x>_act.png and its part of data/boss_acts.json

data/boss_acts.json, a lord: cols (pictures a row), acts: {act: {s, f, b: cells seen from the side, coming, going; t: seconds each; loop: a second}},
moves: {move: {w: drawing back, h: striking, l: while it goes on, r: running}}; "*" is for the moves with nothing of their own."""
import importlib, json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art281_kit as K
from art281_kit import CELL, OX, OY, Wide, flip
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
MOD = {'hollow_stag': 'art101_hollow_stag', 'autumn': 'art101_autumn', 'coast': 'art101_coast', 'swamp': 'art101_swamp', 'fungal': 'art101_fungal', 'steppe': 'art101_steppe',
       'desert': 'art101_desert', 'barrens': 'art101_barrens', 'volcanic': 'art101_tyrant', 'crystal': 'art101_crystal', 'tundra': 'art101_tundra'}
F_, B_ = dict(view='front'), dict(view='back')
def seq(n, fn): return [fn(i / n) for i in range(n)]
def mix(a, b, k): return {q: (a.get(q, 0.0) + (b.get(q, 0.0) - a.get(q, 0.0)) * k) if isinstance(b.get(q, a.get(q)), (int, float)) and not isinstance(b.get(q, a.get(q)), bool) else (b if k >= .5 else a).get(q, b.get(q, a.get(q))) for q in {**a, **b}}
def ease(a, b, ks): return [mix(a, b, k) for k in ks]


# ------------------------------------------------------------------ the Hollow Stag
def stag():
    g = 139
    low = dict(head=1.0, glow=.9, bx=-6, by=3); up = dict(up=1.0, jaw=1.0, glow=1.0, by=-1, bx=-2)
    A = {}
    A['paw'] = dict(s=[dict(head=.35, bx=-2), dict(head=.7, paw=.6, glow=.7, bx=-4), dict(head=.85, paw=1.0, glow=.8, bx=-5, by=1), dict(head=.95, paw=.15, glow=.9, bx=-6, by=2), dict(head=.9, paw=1.0, glow=1.0, bx=-6, by=1), dict(head=1.0, glow=1.0, bx=-8, by=4)],
                    f=[dict(F_, low=.3), dict(F_, low=.6, rear=.3, glow=.7), dict(F_, low=.8, glow=.8), dict(F_, low=.8, rear=.3, glow=.9), dict(F_, low=1.0, glow=1.0, by=2)], b=[dict(B_, low=.3), dict(B_, low=.6), dict(B_, low=1.0, by=2)])
    A['run'] = dict(s=seq(8, lambda k: dict(run=k, head=.82, glow=1.0)), f=seq(6, lambda k: dict(F_, run=k, low=.95, glow=1.0)), b=seq(6, lambda k: dict(B_, run=k, low=.6)), loop=15)
    A['call'] = dict(s=[dict(head=.25, by=2), dict(up=.5, jaw=.3, glow=.7), dict(up, by=-3), dict(up, up=1.15, by=-2, bx=-4), dict(up), dict(up, up=.9)], f=[dict(F_, low=.3), dict(F_, low=-.1, jaw=.5, glow=.8, by=-1), dict(F_, low=-.18, jaw=1.0, glow=1.0, by=-3), dict(F_, low=-.18, jaw=1.0, glow=1.0, by=-2, sway=.4), dict(F_, low=-.18, jaw=1.0, glow=1.0, by=-2, sway=-.4)])
    A['stamp'] = dict(s=[dict(rear=.55, up=.2, glow=.8), dict(rear=.85, up=.3, glow=1.0), dict(rear=.2, head=.3, glow=1.0, bx=3), dict(head=.6, by=7, bx=4, glow=1.0), dict(head=.4, by=4, bx=3, glow=.8)], t=[.06, .07, .05, .10, .12])
    A['rear'] = dict(s=[dict(head=.3, by=4, bx=-3), dict(rear=.3, up=.1, glow=.6), dict(rear=.7, up=.25, glow=.8), dict(rear=.95, up=.35, jaw=.6, glow=1.0), dict(rear=1.0, up=.4, jaw=.8, glow=1.0)], f=[dict(F_, low=.2, by=3), dict(F_, rear=.5, glow=.7), dict(F_, rear=1.0, jaw=.6, glow=1.0)])
    A['low'] = dict(s=[dict(head=.5, bx=-3), dict(head=.9, bx=-6, by=2, glow=.7), dict(head=1.12, bx=-9, by=4, glow=.9)], f=[dict(F_, low=.5), dict(F_, low=.9, sway=-1.0, glow=.8), dict(F_, low=1.05, sway=-1.8, glow=1.0, by=2)], b=[dict(B_, low=.5), dict(B_, low=1.0, sway=1.0, by=2)])
    A['toss'] = dict(s=[dict(head=.9, bx=3, by=3, glow=1.0), dict(head=.35, bx=9, glow=1.0, stretch=.3), dict(up=.7, bx=9, by=-3, glow=1.0), dict(up=.45, bx=6, by=-1, glow=.8)], f=[dict(F_, low=.9, sway=.8, glow=1.0), dict(F_, low=.3, sway=1.8, glow=1.0, by=-1), dict(F_, low=-.1, sway=.8, by=-2)], b=[dict(B_, low=.6, sway=-1.0), dict(B_, low=-.1, sway=-1.6, by=-2)])
    A['hop'] = dict(s=[dict(by=10, head=.3, bx=-3), dict(run=.30, pitch=.22, by=-4), dict(run=.86, by=-8, pitch=.02), dict(run=.45, pitch=-.16, by=-4)], f=[dict(F_, by=8, low=.3), dict(F_, run=.25), dict(F_, run=.75)], b=[dict(B_, by=8, low=.2), dict(B_, run=.25), dict(B_, run=.75)])
    A['bound'] = dict(s=[dict(by=13, head=.6), dict(by=9, head=.35), dict(by=3, head=.1)], f=[dict(F_, by=11, low=.5), dict(F_, by=4, low=.2)], t=[.09, .09, .10])
    A['daze'] = dict(s=[dict(head=.95, by=9, glow=.2, hurt=True), dict(head=1.02, by=10, glow=.15, hurt=True, bx=1), dict(head=.92, by=9, glow=.2, hurt=True, bx=2), dict(head=.85, by=8, glow=.25, hurt=True, bx=1)], loop=4)
    A['spent'] = dict(s=[dict(head=.62, by=3, glow=.35), dict(head=.7, by=5, glow=.3, jaw=.4), dict(head=.66, by=4, glow=.35, jaw=.2)], f=[dict(F_, low=.6, by=2, glow=.35), dict(F_, low=.7, by=4, jaw=.4, glow=.3)], loop=3)
    A['fall'] = dict(s=[dict(up=.9, jaw=1.0, rear=.35, glow=1.0, hurt=True), dict(head=.5, by=12, glow=.7, hurt=True), dict(head=.95, by=24, glow=.45, hurt=True, bx=2, feet=((108, g, .9), (50, g, .6)), far_feet=((100, g, .9), (44, g, .6))), dict(head=1.0, by=33, glow=.2, hurt=True, bx=4, pitch=-.05, feet=((120, g, 1.0), (62, g, 1.0)), far_feet=((114, g, 1.0), (30, g, 1.0))), dict(head=1.02, by=35, glow=.05, hurt=True, bx=4, pitch=-.05, feet=((122, g, 1.0), (64, g, 1.0)), far_feet=((116, g, 1.0), (28, g, 1.0)))], t=[.18, .14, .14, .2, 9.])
    return A, {'*': dict(w='low', h='toss', r='run', s='call'), 'charge': dict(w='paw', r='run'), 'three': dict(w='paw', r='run'), 'herd': dict(w='call', h='stamp'), 'moon': dict(w='call', h='stamp'), 'sweep': dict(w='low', h='toss'), 'sweep3': dict(w='rear', h='stamp'), 'rouse': dict(w='rear', h='stamp')}


LORDS = {'hollow_stag': stag}


def painter(x): return importlib.import_module(MOD[x])
def cell(M, fm, pose):
    pose = dict(pose); fl = pose.pop('flip', False); im = M.draw(fm, **pose); return flip(im) if fl else im
def acts(x, only=None):
    """[every picture once], {act: {s, f, b, t, loop}} with their places in that list, the moves."""
    M = painter(x); was = M.Canvas; M.Canvas = Wide; A, moves = LORDS[x](); pics = []; seen = {}; T = {}
    try:
        for n, a in A.items():
            if only and n not in only: continue
            T[n] = {k: a[k] for k in ('t', 'loop') if k in a}
            for v in 'sfb':
                if v not in a: continue
                T[n][v] = []
                for p in a[v]:
                    key = json.dumps(p, sort_keys=True, default=str)
                    if key not in seen: seen[key] = len(pics); pics.append(cell(M, M.FORMS[0], p))
                    T[n][v].append(seen[key])
    finally: M.Canvas = was
    for mv in moves.values():                                          # drawn back, it stays so until it strikes
        if mv.get('w') in T: T[mv['w']]['hold'] = 1
    for i, im in enumerate(pics):
        a = np.array(im)[..., 3] > 0
        if a[:, 0].any() or a[:, -1].any() or a[0].any() or a[-1].any(): print('  !', x, 'picture', i, 'touches the edge of its cell:', [n for n in T if any(i in T[n].get(v, []) for v in 'sfb')])
    return pics, T, moves
if __name__ == '__main__':
    what = sys.argv[1]; names = [n for n in sys.argv[2:] if n in MOD] or list(LORDS)
    if what == 'look':
        from PIL import ImageDraw
        only = [a for a in sys.argv[3:]]; pics, T, _ = acts(names[0], only); L = [(n + ':' + v + str(i), q) for n in T for v in 'sfb' for i, q in enumerate(T[n].get(v, []))]; cw, ch = 172, 168; per = 11; pages = [L[i:i + per * 6] for i in range(0, len(L), per * 6)]
        for j, pg in enumerate(pages):
            W = Image.new('RGB', (per * cw, (len(pg) + per - 1) // per * ch), (104, 132, 96)); d = ImageDraw.Draw(W)
            for i, (n, q) in enumerate(pg): x, y = i % per * cw, i // per * ch; t = pics[q].crop((18, CELL - ch, 18 + cw, CELL)); W.paste(t, (x, y), t); d.text((x + 3, y + 2), n, fill=(20, 30, 20))
            W.save('/tmp/c%d.png' % j); print('/tmp/c%d.png' % j, W.size, len(pics))
    elif what == 'sheet':
        for x in names:
            M = painter(x); rows = [M.frames(fm) for fm in M.FORMS]; S = 144; W = Image.new('RGBA', (len(rows[0]) * S, S * len(rows)))
            for j, r in enumerate(rows):
                for i, f in enumerate(r):
                    a = np.array(f)[..., 3] > 0
                    if a[:, 0].any() or a[:, -1].any() or a[0].any() or a[-1].any(): print('  !', x, j, i, 'touches the edge') if j == 0 else 0
                    W.paste(f, (i * S, j * S))
            a = np.array(W)[..., 3] > 0; box = None
            for r in range(len(rows)):
                for f in range(6): ys, xs = np.nonzero(a[r * S:(r + 1) * S, f * S:(f + 1) * S]); b = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]; box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
            p = ROOT + 'data/creatures.json'; d = json.load(open(p))
            for c in d:
                if c['id'] == 'boss_' + x: c['size'] = S; c['box'] = [int(box[0]), int(box[1]), int(box[2] - box[0]), int(box[3] - box[1])]
            json.dump(d, open(p, 'w'), indent=1); W.save(ROOT + 'assets/creatures/boss_%s.png' % x); print(x, W.size, box)
    elif what == 'acts':
        p = ROOT + 'data/boss_acts.json'
        for x in names:
            pics, T, moves = acts(x); cols = 12; W = Image.new('RGBA', (cols * CELL, (len(pics) + cols - 1) // cols * CELL))
            for i, im in enumerate(pics): W.paste(im, (i % cols * CELL, i // cols * CELL))
            W.save(ROOT + 'assets/creatures/boss_%s_act.png' % x); d = json.load(open(p)) if os.path.exists(p) else {}
            d['boss_' + x] = dict(cols=cols, acts=T, moves=moves); json.dump(d, open(p, 'w'), indent=1); print(x, len(pics), 'pictures', W.size)
