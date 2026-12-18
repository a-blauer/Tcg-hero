# python3 pl95_spell_install.py [--install] [--nosnap]
# Puts the PixelLab spell, utility, trap, gear and field pictures (pl95/sp/<id>.png, overridden by pl95/sp2/<id>.png)
# into assets/cards/spells.png at the rects in data/spell_art.json. Light or odd border strips the generator left
# at the picture edges are replaced by the nearest clean column/row; field pictures (136 wide) are centred to 134.
import sys, os, json
import numpy as np
from PIL import Image
from pl95_tools import snap, _lab, game_palette

ROOT = os.path.dirname(os.path.abspath(__file__)) + '/..'
ALIAS = {'fireball': 'test1', 'mend': 'test2'}


def src(sid):
    for p in ('pl95/sp2/%s.png' % sid, 'pl95/sp/%s.png' % sid, 'pl95/sp/%s.png' % ALIAS.get(sid, sid)):
        if os.path.exists(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
    raise SystemExit('missing picture for ' + sid)


def clean_edges(a, maxw=6):
    """Edge columns/rows that differ sharply from the picture just inside are generator padding: copy inward pixels out."""
    a = a.copy()
    for axis in (1, 0):
        b = a if axis == 1 else a.transpose(1, 0, 2)
        n = b.shape[1]
        for side in (0, 1):
            idx = (lambda k: k) if side == 0 else (lambda k: n - 1 - k)
            bad = 0
            for k in range(maxw):
                col, inner = b[:, idx(k)], b[:, idx(maxw + 2)]
                light = col.mean() > 225 and col.std(0).mean() < 18
                jump = np.abs(col - b[:, idx(k + 1)]).mean() > 45 and np.abs(col - inner).mean() > 45
                if light or jump: bad = k + 1
            for k in range(bad):
                b[:, idx(k)] = b[:, idx(bad)]
        a = b if axis == 1 else b.transpose(1, 0, 2)
    return a


def fit(a, w, h):
    if a.shape[1] > w:
        x0 = (a.shape[1] - w) // 2; a = a[:, x0:x0 + w]
    while a.shape[1] < w: a = np.concatenate([a, a[:, -1:]], 1)
    return a[:h]


def main():
    install = '--install' in sys.argv; nosnap = '--nosnap' in sys.argv
    art = json.load(open(ROOT + '/data/spell_art.json'))
    sheet = Image.open(ROOT + '/assets/cards/spells.png').convert('RGBA')
    pal = game_palette(); errs = []
    tiles = []
    for sid, v in sorted(art.items()):
        x, y, w, h = v['r']
        a = fit(clean_edges(src(sid)), w, h).astype(np.uint8)
        im = Image.fromarray(a).convert('RGBA')
        if not nosnap:
            s = snap(im, pal)
            errs.append((np.sqrt(((_lab(np.asarray(s)[..., :3]) - _lab(a)) ** 2).sum(-1)).mean(), sid))
            im = s
        sheet.paste(im, (x, y)); tiles.append(im)
    if errs:
        errs.sort(); print('snap error mean %.2f, worst %s' % (np.mean([e for e, _ in errs]), errs[-5:]))
    # preview: every picture at 1x in a 10-wide grid
    cols = 10; pv = Image.new('RGBA', (cols * 136, ((len(tiles) + cols - 1) // cols) * 100), (0, 0, 0, 255))
    for i, t in enumerate(tiles): pv.paste(t, ((i % cols) * 136, (i // cols) * 100))
    os.makedirs('/tmp/cardfix', exist_ok=True); pv.save('/tmp/cardfix/spells_all.png')
    if install:
        sheet.save(ROOT + '/assets/cards/spells.png'); print('installed', len(tiles))


main()
