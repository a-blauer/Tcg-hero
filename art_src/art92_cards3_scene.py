# 0.92.0 (cards3): what every Drylands card picture shares: the five looks a scene is lit in (one per form), the
# driver that paints a species' five rows, and the preview sheets (each row inside a card-sized frame, at 1x and 4x).
# A species module gives `paint(fi, f, W, H, oy, look)` -> (picture, focus in that picture's coordinates).
#   look: 'base' (the brief's light), 'pale' (a brighter, softer version, for a Pale form), 'dusk' (the same scene at dusk, for a
#   Dusk form), 'elem' (the brief's light plus the Epic form's element air and rim), 'gilded' (golden hour with gold motes).
import os
import numpy as np
from PIL import Image, ImageDraw
from art92_cards3_kit import *


def look_of(fi, f):
    if fi == 4: return 'gilded'
    if fi == 3: return 'elem'
    if fi == 2: return 'pale' if f['name'] == 'Pale' else 'dusk'
    return 'base'


def rows_of(paint, forms):
    """The five rows of a species (form order), and the focus of each in its own row's coordinates."""
    from art92_cr3_rig import tidy
    rows = []; focus = []
    for fi, f in enumerate(forms):
        look = look_of(fi, f)
        if fi < 3:
            im, fc = paint(fi, f, MW, MH, 0, look); rows.append(im.crop((CROP[0], CROP[1], CROP[0] + 124, CROP[1] + 100)))
            focus.append([int(fc[0] - CROP[0]), int(fc[1] - CROP[1])])
        elif fi == 3:
            im, fc = paint(fi, f, MW, MH, 0, look); rows.append(im); focus.append([int(fc[0]), int(fc[1])])
        else:
            import art92_cards3_kit as K
            K.EXT_H = 224 - MYTHIC_OY
            try: im, fc = paint(fi, f, 134, 224, MYTHIC_OY, look)
            finally: K.EXT_H = None
            rows.append(im); focus.append([int(fc[0]), int(fc[1])])
    rows = [tidy(r) for r in rows]                    # a 2 x 2 checker where two shapes meet is dither: it goes
    return rows, focus


RARITY = [C('rarity_common', 2), C('rarity_uncommon', 2), C('rarity_rare', 2), C('rarity_epic', 2), C('rarity_mythic', 2)]


def in_card(row_img, fi):
    """A row laid in a plain card-sized frame (136 x 226) as the card face shows it: a window for Common to Rare, the wide window
    for Epic, the whole face for Mythic (with dark plates where the name and text sit), for judging the picture in place."""
    card = Image.new('RGBA', (136, 226), C('ui_paper', 2) + (255,)); d = ImageDraw.Draw(card)
    d.rectangle((0, 0, 135, 225), outline=RARITY[fi] + (255,))
    if fi < 3:
        card.alpha_composite(row_img, (6, 24)); d.rectangle((5, 23, 130, 124), outline=C('ink', 1) + (255,))
    elif fi == 3:
        card.alpha_composite(row_img, (1, 22)); d.rectangle((0, 21, 135, 126), outline=RARITY[fi] + (255,))
    else:
        card.alpha_composite(row_img, (1, 1))
        ov = Image.new('RGBA', (136, 226), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle((5, 5, 130, 22), fill=(20, 14, 26, 120)); od.rectangle((6, 128, 129, 220), fill=(20, 14, 26, 120))
        card.alpha_composite(ov)
    if fi < 4:
        d.rectangle((5, 5, 130, 22), fill=C('ui_walnut', 2) + (255,)); d.rectangle((6, 140, 129, 205), fill=C('ui_paper', 3) + (255,))
    # the safe zones the frame lays over the picture: badge (top right), gems (bottom corners)
    ox, oy = (6, 24) if fi < 3 else ((1, 22) if fi == 3 else (1, 1))
    ww = 124 if fi < 3 else 134
    for (x0, y0, x1, y1) in ((ww - 24, 0, ww - 1, 23), (0, 90 if fi < 4 else 200, 21, 99 if fi < 4 else 209), (ww - 22, 90 if fi < 4 else 200, ww - 1, 99 if fi < 4 else 209)):
        if fi == 4 and y0 == 0: continue
        d.ellipse((ox + x0 + 3, oy + y0 + 2, ox + x1 - 3, oy + y1 - 2), outline=C('ui_paper', 4) + (255,))
    return card


def preview(sid, rows, focus, out_dir=PREVIEW, scale=2):
    """Five cards side by side (each row in its frame) at `scale`, the focus marked under each."""
    cards = [in_card(r, i) for i, r in enumerate(rows)]
    W = sum(c.width for c in cards) + 8 * 6; H = 226 + 16
    sh = Image.new('RGBA', (W, H), C('ui_slate', 1) + (255,)); x = 8
    for c in cards: sh.alpha_composite(c, (x, 8)); x += c.width + 8
    sh = sh.resize((W * scale, H * scale), Image.NEAREST)
    p = os.path.join(out_dir, 'card_%s.png' % sid); sh.save(p); return p


def big(sid, rows, out_dir=PREVIEW, scale=4, which=(0, 3, 4)):
    """Chosen rows at 4x for close looks."""
    ims = [rows[i] for i in which]; W = sum(i.width for i in ims) + 6 * (len(ims) + 1); H = max(i.height for i in ims) + 12
    sh = Image.new('RGBA', (W, H), C('ui_slate', 1) + (255,)); x = 6
    for im in ims: sh.alpha_composite(im, (x, 6)); x += im.width + 6
    sh = sh.resize((W * scale, H * scale), Image.NEAREST); p = os.path.join(out_dir, 'big_%s.png' % sid); sh.save(p); return p
