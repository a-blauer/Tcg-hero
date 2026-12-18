# 0.92.0 (cards1): installs region 1's card pictures and field models (the Greenlands: Greenmeadow, Thornwood, Emberleaf Vale; 24
# creatures and 3 bosses), the files of CARD_SPEC.md sections 1 and 2:
#   assets/card_art/<id>.png          5 rows (one per form): 124 x 100 three times, 134 x 104, 134 x 224 (Mythic full art); 134 x 628
#   data/card_art.json                {"<id>": {"focus": [[x, y] per row], "credit": ""}}  (only these ids' keys are written)
#   assets/creatures_field/<id>.png   5 rows x 6 frames of 80 x 64 (idle A, idle B, wind-up, strike, hurt, felled), facing right
#   data/field.json                   {"<id>": {"box": [x, y, w, h], "eye": [x, y], "hit": [x, y]}}  (only these ids' keys)
# Pictures: art92_cards1_meadow.py, _thorn.py, _vale.py, _bosses.py (one function per species; kit and scenery in _kit.py, _scene.py).
# Field models: art92_cards1_field.py (the region's creature rigs, redrawn at about twice the size).
# Checks and sheets go to PREVIEW_CARDS1 (default /tmp/peek_cards1/sheets): contact sheets, before | after, report() lines.
# Run from art_src:  python3 art92_cards1.py [ids...] [--no-field] [--no-pics] [--no-preview]
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from art92_cards1_kit import *            # noqa: F401,F403
import art92_cards1_field as FIELD

SPECIES = ['meadow_hopper', 'thistle_boar', 'clover_stag', 'dew_slime', 'bramble_hen', 'burrow_fox', 'honey_beetle', 'pasture_ram',
           'moss_wolf', 'capling', 'bark_stumpkin', 'hollow_owl', 'thorn_spider', 'fern_raptor', 'elder_bear', 'gloom_bat',
           'leaf_hare', 'acorn_squirrel', 'maple_stag', 'harvest_boar', 'gourd_golem', 'ember_owl', 'thorn_fox', 'scarecrow',
           'boss_king_slime', 'boss_hollow_stag', 'boss_autumn']
BASE = os.environ.get('BASE_CARDS1', '/home/claude/ag/base95/tcg-tamer')


def pictures():
    """id -> (function, forms) from every picture module."""
    out = {}
    for mod in ('art92_cards1_meadow', 'art92_cards1_thorn', 'art92_cards1_vale', 'art92_cards1_bosses'):
        try: M = __import__(mod)
        except ImportError: continue
        out.update(M.PICS)
    return out


def save_keyed(rel, entries):
    """Add or change only these keys of a dict-shaped data file, keeping the rest and the file's layout (indent 1, keys in order)."""
    path = P(rel); d = json.load(open(path)) if os.path.exists(path) else {}
    for k, v in entries.items(): d[k] = v
    open(path, 'w').write(json.dumps(d, indent=1) + '\n')


def build_pic(sid, fn, forms):
    """The five forms' pictures, the sheet, the focus per row, and report() of each form's main creature layer as the kit composed it
    (parts, inner lines, outline and rim; before its face pixels are laid on, and before it is set on its scene)."""
    import art92_cards1_kit as K
    tall = []; foci = []; reps = []
    for i, f in enumerate(forms):
        K.MADE.clear()
        im, foc = fn(i, f)[:2]
        assert im.size == (W, H), (sid, im.size)
        tall.append(im); foci.append(foc)
        main_ = max(K.MADE, key=lambda m: int((np.array(m)[..., 3] > 0).sum())) if K.MADE else None
        if main_ is not None: reps.append(report(main_, PAL, 'sprite', '%s_r%d_creature' % (sid, i), parts=None))
    sh = crop_rows(tall)
    fx, fy = foci[0]
    return sh, tall, row_focus(fx, fy), foci, reps


def check_pic(sid, sh):
    """Sizes, rows filled (no transparency inside a row, none outside), palette only, no dither."""
    a = np.array(sh); bad = []
    for r, (w, h) in enumerate(ROW_SIZE):
        y0 = ROW_Y[r]; blk = a[y0:y0 + h, :w]
        if (blk[..., 3] != 255).any(): bad.append('row %d has transparent pixels' % r)
        if w < 134 and (a[y0:y0 + h, w:, 3] != 0).any(): bad.append('row %d spills past its width' % r)
        rr = report(Image.fromarray(blk), PAL, 'tile', '%s_r%d' % (sid, r))
        if rr['palette'] < 1.0: bad.append('row %d palette %.4f' % (r, rr['palette']))
        if rr['checker'] > 0.01: bad.append('row %d checker %.4f' % (r, rr['checker']))
    return bad


def old_card(sid, v):
    """The old picture of a form as the game staged it, approximated for the before | after sheet: the base copy's cards_x close-up
    of that form (the 3/4 close-up the game cropped round the eye) on its own, cut to the 124 x 100 window round its eye."""
    p_ = os.path.join(BASE, 'assets/cards_x/%s.png' % sid)
    cr = json.load(open(os.path.join(BASE, 'data/creatures.json')))
    e = next(s for s in cr if s['id'] == sid); ax = e['art']['x']; w, h = ax['w'], ax['h']
    im = Image.open(p_).convert('RGBA').crop((0, v * h, w, v * h + h)); ex, ey = ax['e'][v]
    win = Image.new('RGBA', (124, 100), (62, 70, 84, 255)); win.alpha_composite(im, (int(62 - ex), int(46 - ey)))
    return win


def main(argv):
    ids = [a for a in argv if not a.startswith('--')] or SPECIES
    do_field = '--no-field' not in argv; do_pics = '--no-pics' not in argv; prev = '--no-preview' not in argv
    os.makedirs(P('assets/card_art'), exist_ok=True); os.makedirs(P('assets/creatures_field'), exist_ok=True)
    pics = pictures(); arts = {}; fields = {}; lines = []; contact = []; fcontact = []; cmp_items = []
    for sid in ids:
        if do_pics and sid in pics:
            fn, forms = pics[sid]
            sh, tall, focus, foci, creps = build_pic(sid, fn, forms)
            bad = check_pic(sid, sh)
            sh.save(P('assets/card_art/%s.png' % sid)); arts[sid] = {'focus': focus, 'credit': ''}
            lines.append('%-18s picture 134x628  %s' % (sid, 'PASS' if not bad else 'FAIL ' + '; '.join(bad)))
            for r_ in creps: lines.append('    ' + report_line(r_))
            contact.append((sid, sh))
            if prev:
                for v in range(5):
                    try: cmp_items.append((sid, v, old_card(sid, v), sh.crop((0, ROW_Y[v], ROW_SIZE[v][0], ROW_Y[v] + ROW_SIZE[v][1]))))
                    except Exception as ex: print('no before for', sid, v, ex)
        elif do_pics:
            lines.append('%-18s picture: not drawn yet' % sid)
        if do_field:
            fsh, cells, box, clip = FIELD.build(sid)
            fsh.save(P('assets/creatures_field/%s.png' % sid))
            eye, hit = FIELD.eye_hit(sid, cells, box)
            fields[sid] = {'box': [int(v) for v in box], 'eye': [int(v) for v in eye], 'hit': [int(v) for v in hit]}
            reps = [report(c, PAL, 'small' if (np.array(c)[..., 3] > 0).sum() <= 400 else 'sprite', '%s_r%d_f%d' % (sid, r, i), parts=1)
                    for r, rc in enumerate(cells) for i, c in enumerate(rc)]
            npass = sum(r_['pass'] for r_ in reps)
            lines.append('%-18s field 480x320  box %s  frames pass %d/%d  clipped %d' % (sid, box, npass, len(reps), clip))
            for r_ in reps:
                if not r_['pass']: lines.append('    ' + report_line(r_))
            fcontact.append((sid, fsh))
    if arts: save_keyed('data/card_art.json', arts)
    if fields: save_keyed('data/field.json', fields)
    if prev: previews(contact, fcontact, cmp_items); field_before_after([sid for sid, _ in fcontact])
    open(os.path.join(PREV, 'checks_cards1.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


def previews(contact, fcontact, cmp_items):
    """2x contact sheet of every picture (all forms), 4x sheet of every field frame, before | after pairs."""
    font = None
    if contact:
        cw = 124 * 3 + 134 * 2 + 4 * 6; rowh = 224 + 14
        for part in range(0, len(contact), 9):
            chunk = contact[part:part + 9]
            out = Image.new('RGBA', (cw, rowh * len(chunk)), (36, 34, 42, 255)); d = ImageDraw.Draw(out)
            for i, (sid, sh) in enumerate(chunk):
                x = 4; y = i * rowh + 12; d.text((4, i * rowh), sid, fill=(230, 230, 235))
                for v in range(5):
                    w, h = ROW_SIZE[v]; out.alpha_composite(sh.crop((0, ROW_Y[v], w, ROW_Y[v] + h)), (x, y)); x += w + 6
            out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(os.path.join(PREV, 'cards1_contact_2x_%d.png' % (part // 9)))
    if fcontact:
        for part in range(0, len(fcontact), 4):
            chunk = fcontact[part:part + 4]
            out = Image.new('RGBA', (480 + 8, (320 + 14) * len(chunk)), (36, 34, 42, 255)); d = ImageDraw.Draw(out)
            for i, (sid, fsh) in enumerate(chunk):
                y = i * 334; d.text((4, y), sid, fill=(230, 230, 235))
                bg = Image.new('RGBA', (480, 320), PAL.col('sand', 4) + (255,))
                for r in range(5):
                    for c_ in range(6):
                        if (r + c_) % 2: bg.paste(PAL.col('sand', 3) + (255,), (c_ * 80, r * 64, c_ * 80 + 80, r * 64 + 64))
                bg.alpha_composite(fsh); out.alpha_composite(bg, (4, y + 12))
            out.resize((out.width * 4, out.height * 4), Image.NEAREST).save(os.path.join(PREV, 'cards1_field_4x_%d.png' % (part // 4)))
    if cmp_items:
        by = {}
        for sid, v, old, new in cmp_items: by.setdefault(sid, []).append((v, old, new))
        sids = list(by)
        for part in range(0, len(sids), 3):
            chunk = sids[part:part + 3]
            out = Image.new('RGBA', ((124 + 134 + 12) * 5, (224 + 16) * len(chunk)), (36, 34, 42, 255)); d = ImageDraw.Draw(out)
            for i, sid in enumerate(chunk):
                y = i * 240; d.text((4, y), sid + ': before (old close-up) | after, every form', fill=(230, 230, 235))
                for v, old, new in by[sid]:
                    x = v * (124 + 134 + 12); out.alpha_composite(old, (x + 2, y + 14)); out.alpha_composite(new, (x + 128, y + 14))
            out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(os.path.join(PREV, 'cards1_before_after_%d.png' % (part // 3)))


def field_before_after(ids):
    """The card table before | after, at 3x for looking: before, the world sprite's idle frame blown up the way DB.draw_creature drew
    it (up to 3x into a 76 x 58 slot, the scaling the owner saw); after, the field model's idle frame at 1:1 in its 80 x 64 cell."""
    import math as _m
    cr = {e['id']: e for e in json.load(open(P('data/creatures.json')))}
    tiles = []
    for sid in ids:
        e = cr[sid]; S = int(e['size']); b = e.get('box', [0, 0, S, S])
        k = max(1, min(3, int(_m.floor(min(76.0 / b[2], 58.0 / b[3])))))
        old = Image.open(P('assets/creatures/%s.png' % sid)).convert('RGBA').crop((0, 0, S, S)).crop((b[0], b[1], b[0] + b[2], b[1] + b[3]))
        old = old.resize((old.width * k, old.height * k), Image.NEAREST)
        cell_o = Image.new('RGBA', (80, 64), PAL.col('sand', 4) + (255,)); cell_o.alpha_composite(old, ((80 - old.width) // 2, max(0, 61 - old.height)))
        new = Image.open(P('assets/creatures_field/%s.png' % sid)).convert('RGBA').crop((0, 0, 80, 64))
        cell_n = Image.new('RGBA', (80, 64), PAL.col('sand', 4) + (255,)); cell_n.alpha_composite(new)
        t_ = Image.new('RGBA', (164, 64), (36, 34, 42, 255)); t_.alpha_composite(cell_o, (0, 0)); t_.alpha_composite(cell_n, (84, 0)); tiles.append(t_)
    cols = 4; rows = (len(tiles) + cols - 1) // cols
    out = Image.new('RGBA', (cols * 170, rows * 70), (36, 34, 42, 255))
    for i, t_ in enumerate(tiles): out.alpha_composite(t_, ((i % cols) * 170, (i // cols) * 70))
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save(os.path.join(PREV, 'cards1_field_before_after_3x.png'))


if __name__ == '__main__':
    main(sys.argv[1:])
