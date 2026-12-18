# 0.92.0 (cards2): contact sheets for review (not part of the game): every picture and field model of region 2's species, all five forms,
# before | after at 4x. Before: the base copy's old card drawing of each form (its cards_x close-up on its zone's card backdrop, cut to
# the 124 x 100 window round its eye) and the old field (the world sprite blown up 2-3x into the lane as DB.draw_creature did).
# Run from art_src:  python3 art92_cards2_sheets.py [ids...]   (writes to PREVIEW_CARDS2/../contact, default /tmp/peek_cards2/contact)
import json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw
from art92_cards2_kit import PAL, P, ROW_SIZE, ROW_Y
import art92_cards2 as INST

OUT = os.environ.get('CONTACT_CARDS2', '/tmp/peek_cards2/contact')
BASE = INST.BASE


def font():
    from PIL import ImageFont
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if os.path.exists(f): return ImageFont.truetype(f, 22)
    return ImageFont.load_default()


def old_field(sid, v, frame):
    """The old table's look: the base world sprite's frame cropped to its box and blown up by a whole number into a 76 x 58 lane."""
    cr = {s['id']: s for s in json.load(open(os.path.join(BASE, 'data/creatures.json')))}; e = cr[sid]; S = int(e['size'])
    im = Image.open(os.path.join(BASE, 'assets/creatures/%s.png' % sid)).convert('RGBA').crop((frame * S, v * S, frame * S + S, v * S + S))
    x, y, w, h = e['box']; im = im.crop((x, y, x + w, y + h))
    k = max(1, min(3, int(min(76.0 / w, 58.0 / h))))
    big = im.resize((w * k, h * k), Image.NEAREST) if k > 1 else im
    if big.width > 80 or big.height > 64: big.thumbnail((80, 64), Image.NEAREST)
    cell = Image.new('RGBA', (80, 64)); cell.alpha_composite(big, ((80 - big.width) // 2, 62 - big.height)); return cell


def main(ids):
    os.makedirs(OUT, exist_ok=True); fnt = font()
    for sid in ids:
        sh_p = P('assets/card_art/%s.png' % sid); sh_f = P('assets/creatures_field/%s.png' % sid)
        if os.path.exists(sh_p):
            sh = Image.open(sh_p).convert('RGBA')
            out = Image.new('RGBA', (124 * 4 + 134 * 4 + 40, 5 * (224 * 4 + 40) - 3 * (124 * 4) + 60), (36, 34, 42, 255)); d = ImageDraw.Draw(out)
            y = 10; d.text((10, y), '%s: before (old card drawing) | after (new picture), every form, 4x' % sid, fill=(235, 235, 240), font=fnt); y += 36
            names = ['Common', 'Uncommon', 'Rare', 'Epic', 'Mythic (full art)']
            for v in range(5):
                w, h = ROW_SIZE[v]
                try: old = INST.old_card(sid, v)
                except Exception: old = Image.new('RGBA', (124, 100), (60, 60, 60, 255))
                new = sh.crop((0, ROW_Y[v], w, ROW_Y[v] + h))
                d.text((10, y), names[v], fill=(220, 220, 225), font=fnt); y += 28
                out.alpha_composite(old.resize((124 * 4, 100 * 4), Image.NEAREST), (10, y))
                out.alpha_composite(new.resize((w * 4, h * 4), Image.NEAREST), (124 * 4 + 30, y))
                y += h * 4 + 12
            out = out.crop((0, 0, out.width, y + 10)); out.save(os.path.join(OUT, '%s_pic_4x.png' % sid))
        if os.path.exists(sh_f):
            fs = Image.open(sh_f).convert('RGBA'); sand = PAL.col('sand', 4) + (255,); sand2 = PAL.col('sand', 3) + (255,)
            cw = 80 * 4; out = Image.new('RGBA', (cw * 10 + 60, 5 * (64 * 4 + 40) + 60), (36, 34, 42, 255)); d = ImageDraw.Draw(out)
            d.text((10, 10), '%s field: before (world sprite blown up: idle, wind-up, strike, hurt) | after (idle, breath, wind-up, strike, hurt, felled), 4x' % sid, fill=(235, 235, 240), font=fnt)
            for v in range(5):
                y = 50 + v * (64 * 4 + 40)
                cells = [old_field(sid, v, f) for f in (0, 6, 7, 8)] + [fs.crop((i * 80, v * 64, i * 80 + 80, v * 64 + 64)) for i in range(6)]
                for i, c_ in enumerate(cells):
                    bg = Image.new('RGBA', (80, 64), sand if (i + v) % 2 else sand2); bg.alpha_composite(c_)
                    out.alpha_composite(bg.resize((cw, 64 * 4), Image.NEAREST), (10 + i * cw + (40 if i >= 4 else 0), y))
            out.save(os.path.join(OUT, '%s_field_4x.png' % sid))
        print(sid)


if __name__ == '__main__':
    main(sys.argv[1:] or INST.SPECIES)
