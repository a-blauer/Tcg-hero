# 0.92.2: builds and installs the new card pictures.
#   python3 art93_run.py ids... [--install] [--forms] [--only=N] [--sheet=name]
# Without --install it only writes review sheets to /tmp/cardfix: <name>.png (Common row of each id at 2x, or with --forms every row).
import os, sys, json, glob, importlib
from PIL import Image, ImageDraw
from art93_kit import W, H, WIN, ROW_Y, ROW_SIZE, crop_rows, row_focus, P
import art93_forms as FORMS

OUT = '/tmp/cardfix'


def registry():
    reg = {}
    for path in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art93_c_*.py'))) + ['art93_cards.py']:
        M = importlib.import_module(os.path.basename(path)[:-3])
        for sid, v in getattr(M, 'CARDS', {}).items():
            reg[sid] = v if isinstance(v, tuple) else (v, None)
    return reg


def build(sid, reg, only=None):
    fn, forms = reg[sid]
    forms = forms or FORMS.forms_of(sid)
    tall = []; foc = None
    for i, f in enumerate(forms):
        if only is not None and i != only:
            tall.append(Image.new('RGBA', (W, H), (0, 0, 0, 255))); continue
        im, fo = fn(i, f); tall.append(im); foc = foc or fo
    return crop_rows(tall), row_focus(*foc), tall


def check(sh):
    import numpy as np
    from art92_common import PAL
    a = np.array(sh); bad = []
    for r, (w, h) in enumerate(ROW_SIZE):
        blk = a[ROW_Y[r]:ROW_Y[r] + h, :w]
        if (blk[..., 3] != 255).any(): bad.append('row %d transparent' % r)
        cols = {tuple(c) for c in blk[..., :3].reshape(-1, 3)}
        if any(c not in PAL.where for c in cols): bad.append('row %d off-palette' % r)
    return bad


def main(args):
    ids = [a for a in args if not a.startswith('--')]
    install = '--install' in args; forms = '--forms' in args
    only = next((int(a.split('=')[1]) for a in args if a.startswith('--only=')), 0 if not (install or forms) else None)
    name = next((a.split('=')[1] for a in args if a.startswith('--sheet=')), 'batch')
    reg = registry()
    if not ids or ids == ['all']: ids = list(reg)
    tiles = []
    for sid in ids:
        sh, focus, tall = build(sid, reg, only)
        if install:
            bad = check(sh)
            if bad: print(sid, 'FAIL', bad); continue
            sh.save(P('assets/card_art/%s.png' % sid))
            d = json.load(open(P('data/card_art.json'))); d[sid] = {'focus': focus, 'credit': ''}
            open(P('data/card_art.json'), 'w').write(json.dumps(d, indent=1) + '\n')
            print(sid, 'installed')
        rows = range(5) if forms else [only or 0]
        tiles.append((sid, [sh.crop((0, ROW_Y[r], ROW_SIZE[r][0], ROW_Y[r] + ROW_SIZE[r][1])) if r < 4 else
                            tall[4].crop(WIN[3]) for r in rows]))
    if not tiles: return
    tw = max(sum(t.width + 4 for t in ts) for _, ts in tiles); cols = 1 if forms else 3
    cw = tw + 6; rh = 104 + 12
    nrows = (len(tiles) + cols - 1) // cols
    out = Image.new('RGBA', (cw * cols, rh * nrows), (30, 30, 34, 255)); d = ImageDraw.Draw(out)
    for i, (sid, ts) in enumerate(tiles):
        x0 = (i % cols) * cw; y0 = (i // cols) * rh; d.text((x0 + 2, y0), sid, fill=(255, 255, 120)); x = x0
        for t in ts: out.alpha_composite(t, (x, y0 + 11)); x += t.width + 4
    k = 2
    out.resize((out.width * k, out.height * k), Image.NEAREST).save(os.path.join(OUT, name + '.png'))
    print('sheet', os.path.join(OUT, name + '.png'))


if __name__ == '__main__':
    main(sys.argv[1:])
