# 0.92.0 (cards3): before | after sheets of the Drylands' cards, and a 4x sheet of every field frame.
#   before: the old card faces (assets/cards_m/l/x staged by card_art.gd), shot by the peek mode "cards3" in an untouched copy
#           (PEEK_DIR=/tmp/peek_cards3_before): cards3_<id>_0.png holds forms 0-3, cards3_<id>_1.png the Mythic.
#   after:  this copy's assets/card_art/<id>.png rows in a card-sized frame (art92_cards3_scene.in_card), and the field model.
#   python3 art92_cards3_compare.py [ids]
import os, sys
from PIL import Image, ImageDraw
from art92_cards3_kit import *
from art92_cards3_scene import in_card
from art92_cards3_install import ORDER

BEFORE = os.environ.get('CARDS3_BEFORE', '/tmp/peek_cards3_before')


def old_cards(sid):
    """The four old card faces of forms 0-3 and the old Mythic, at 1x (the shots are the game at 2x)."""
    out = []
    p0 = os.path.join(BEFORE, 'cards3_%s_0.png' % sid); p1 = os.path.join(BEFORE, 'cards3_%s_1.png' % sid)
    if not os.path.exists(p0): return None
    a = Image.open(p0).convert('RGBA'); b = Image.open(p1).convert('RGBA')
    for i in range(4):
        x, y = (22 + i * 152) * 2, 60 * 2; out.append(a.crop((x, y, x + 272, y + 452)).resize((136, 226), Image.NEAREST))
    out.append(b.crop((44, 120, 44 + 272, 120 + 452)).resize((136, 226), Image.NEAREST))
    return out


def new_cards(sid):
    im = Image.open(P('assets/card_art/%s.png' % sid)).convert('RGBA')
    rows = [im.crop((0, y, w, y + h)) for y, (w, h) in zip(ROW_Y, ROW_SIZE)]
    return [in_card(r, i) for i, r in enumerate(rows)]


def ba_sheet(sid, path, scale=2):
    old = old_cards(sid); new = new_cards(sid)
    W = 6 + 5 * (136 + 6); H = 14 + 226 + 14 + 226 + 6
    sh = Image.new('RGBA', (W, H), C('ui_slate', 1) + (255,)); d = ImageDraw.Draw(sh)
    d.text((6, 1), '%s  before (old card art)' % sid, fill=C('ui_paper', 3) + (255,))
    d.text((6, 14 + 226 + 1), 'after (this task)', fill=C('ui_paper', 3) + (255,))
    for i in range(5):
        x = 6 + i * 142
        if old: sh.alpha_composite(old[i], (x, 13))
        sh.alpha_composite(new[i], (x, 14 + 226 + 13))
    sh = sh.resize((W * scale, H * scale), Image.NEAREST); sh.save(path); return path


def field_sheet(ids, path):
    """Every field frame of every form of the given species, 4x, on the table's sand."""
    items = []
    names = ['idle A', 'idle B', 'wind-up', 'strike', 'hurt', 'felled']
    for sid in ids:
        im = Image.open(P('assets/creatures_field/%s.png' % sid)).convert('RGBA')
        for r in range(5):
            for c in range(6): items.append(('%s %d %s' % (sid[:10], r, names[c]), im.crop((c * 80, r * 64, c * 80 + 80, r * 64 + 64))))
    sheet(items, path, scale=4, cols=6, bg=C('sand', 5), title='field models, 4x')


if __name__ == '__main__':
    ids = sys.argv[1:] or ORDER
    for sid in ids: print(ba_sheet(sid, os.path.join(PREVIEW, 'ba_%s.png' % sid)))
    for i in range(0, len(ids), 3):
        field_sheet(ids[i:i + 3], os.path.join(PREVIEW, 'fields_4x_%02d.png' % (i // 3)))
    print('field sheets', (len(ids) + 2) // 3)
