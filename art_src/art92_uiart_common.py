# 0.92.0: shared set-up for the UI art pass (task "uiart"): icons, the UI kit, the HUD's pieces, the map's marks, the title screen.
# Icons are drawn by hand as tone maps: every pixel is chosen, one character per pixel, each character a step of one of the icon's
# materials (palette ramps). The outline is added afterwards by the kit (selective: step 0 of the ramp of the part it borders), so
# every icon in the family has the same 1 px edge and the same light (top left). A map is the icon's inside only: 14 x 14 for a
# 16 px icon, 22 x 22 for a 24 px one; the outline takes the last pixel all round.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from art92_common import *            # noqa: F401,F403  (PAL, P(), the kit)
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_SHEETS = os.environ.get('UIART_SHEETS', '/tmp/peek_uiart/sheets')
os.makedirs(OUT_SHEETS, exist_ok=True)

# Characters and what they mean: each group of seven is one material slot, steps 0..6 of that slot's ramp.
GROUPS = ['0123456', 'abcdefg', 'ABCDEFG', 'hijklmn', 'HIJKLMN', 'pqrstuv', 'PQRSTUV']


def tone_map(rows, ramps, pal=PAL, fixed=None):
    """rows: equal-length strings. ramps: the ramp name for each material slot (A digits, B a-g, C A-G, D h-n, E H-N, F p-v, G P-V).
    fixed: {char: (ramp, step) or rgb} for anything else (a glint of another colour). '.' and ' ' are empty."""
    h = len(rows); w = len(rows[0]); img = np.zeros((h, w, 4), np.uint8); fixed = fixed or {}
    for y, r in enumerate(rows):
        assert len(r) == w, 'row %d is %d wide, not %d: %r' % (y, len(r), w, r)
        for x, ch in enumerate(r):
            if ch in '. ': continue
            col = None
            if ch in fixed:
                f = fixed[ch]; col = pal.col(*f) if isinstance(f, tuple) and isinstance(f[0], str) else f
            else:
                for gi, g in enumerate(GROUPS):
                    if ch in g:
                        rp = ramps[gi]; col = pal.col(rp, min(g.index(ch), len(pal.ramp(rp)) - 1)); break
            if col is None: raise ValueError('no colour for %r' % ch)
            img[y, x, :3] = col[:3]; img[y, x, 3] = 255
    return Image.fromarray(img, 'RGBA')


def finish(inner, size, pal=PAL, lit=False):
    """A map's inside, set in the middle of a size x size canvas, with its selective outline. lit: the top and left edges one step lighter."""
    can = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ox = (size - inner.width) // 2; oy = (size - inner.height) // 2
    can.alpha_composite(inner, (ox, oy))
    return outline(can, pal, lit_lighter=lit)


def unchecker(img):
    """Break every 2 x 2 checkerboard (a b / b a) of opaque pixels: its lower right pixel takes its lower left's colour. Thin diagonals of
    two tones side by side make these by accident; at 1x they read as dither."""
    a = np.array(img.convert('RGBA')); h, w = a.shape[:2]
    for _ in range(2):
        changed = 0
        for y in range(h - 1):
            for x in range(w - 1):
                if (a[y:y + 2, x:x + 2, 3] < 255).any(): continue
                p, q, r, t = a[y, x, :3], a[y, x + 1, :3], a[y + 1, x, :3], a[y + 1, x + 1, :3]
                if (p == t).all() and (q == r).all() and not (p == q).all(): a[y + 1, x + 1, :3] = r; changed += 1
        if not changed: break
    return Image.fromarray(a, 'RGBA')


def icon(rows, ramps, size=None, fixed=None, lit=False):
    inner = unchecker(tone_map(rows, ramps, fixed=fixed))
    size = size or (inner.width + 2)
    return unchecker(finish(inner, size, lit=lit))


def check(name, img, kind='small', parts=1):
    """The kit's checks. parts: how many separate parts the picture may have on purpose (speed lines, a paw print's pads)."""
    return report(img, PAL, kind, name, parts=parts)


def names_sheet(items, path, scale=4, cols=12, bg=(232, 222, 196), title=''):
    """A sheet of (name, image) at scale, on a flat background (the parchment of the windows by default), names under each."""
    if not items: return None
    cw = max(i.width for _, i in items) * scale + 10; ch = max(i.height for _, i in items) * scale + 22
    rows = (len(items) + cols - 1) // cols; top = 20 if title else 0
    out = Image.new('RGBA', (cols * cw, rows * ch + top), tuple(bg) + (255,)); d = ImageDraw.Draw(out)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 10)
    except Exception: f = ImageFont.load_default()
    if title: d.text((6, 4), title, fill=(40, 30, 20), font=f)
    for i, (n, im) in enumerate(items):
        x = (i % cols) * cw + 5; y = (i // cols) * ch + 3 + top
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST); out.alpha_composite(big, (x, y))
        d.text((x, y + im.height * scale + 2), n[:max(6, cw // 7)], fill=(40, 30, 20), font=f)
    out.save(path); return out


def before_after(pairs, path, scale=4, cols=6, bg=(232, 222, 196)):
    """Before | after per item: [(name, before_img or None, after_img)]."""
    if not pairs: return None
    w = max(max((b.width if b is not None else 0), a.width) for _, b, a in pairs); h = max(max((b.height if b is not None else 0), a.height) for _, b, a in pairs)
    cw = (w * scale) * 2 + 18; ch = h * scale + 22; rows = (len(pairs) + cols - 1) // cols
    out = Image.new('RGBA', (cols * cw, rows * ch), tuple(bg) + (255,)); d = ImageDraw.Draw(out)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 10)
    except Exception: f = ImageFont.load_default()
    for i, (n, b, a) in enumerate(pairs):
        x = (i % cols) * cw + 4; y = (i // cols) * ch + 3
        if b is not None: out.alpha_composite(b.resize((b.width * scale, b.height * scale), Image.NEAREST), (x, y))
        out.alpha_composite(a.resize((a.width * scale, a.height * scale), Image.NEAREST), (x + w * scale + 8, y))
        d.text((x, y + h * scale + 2), n[:28], fill=(40, 30, 20), font=f)
    out.save(path); return out
