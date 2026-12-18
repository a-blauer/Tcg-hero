# 0.92.6: card pictures from PixelLab art: a biome background per form's hour, the creature in its action pose on top.
#   tall pictures are the card master (134 x 224, card y from -OY), cropped to the five rows by art93_kit.crop_rows.
import numpy as np
from PIL import Image, ImageFilter
from art93_kit import W, H, OY, WIN, crop_rows, row_focus
import pl95_tools as T

WIN0 = WIN[0]                                     # the Common/Uncommon/Rare window: master x 5..129, y 24..124


def place(bg, cr, flying=False, foot=None, cuts=()):
    """bg: W x H RGB(A) background; cr: the trimmed creature. cuts: sides where the picture ends in a straight cut ('L', 'R',
    'T', 'B'): that side is laid on the picture's own edge (or behind the stat band, for 'B') so the cut runs off the card.
    Otherwise the body (its largest piece, not loose splashes or debris) stands near the window's foot, or is centred if tall
    or flying. Returns (master, focus in card coordinates)."""
    m = bg.convert('RGBA').copy(); w, h = cr.size
    x0w, y0w, x1w, y1w = WIN0; ww, wh = x1w - x0w, y1w - y0w
    bx0, by0, bx1, by1 = T.main_box(cr); bh = by1 - by0
    cx = (x0w + x1w) // 2
    x = int(round(cx - w / 2))
    if 'L' in cuts: x = 0
    elif 'R' in cuts: x = W - w
    if 'B' in cuts: y = 127 - h
    elif 'T' in cuts: y = 4
    else:
        if foot is None:
            foot = y1w - 4 if (bh <= wh - 8 and not flying) else y0w + (wh + bh) // 2 + (2 if flying else 0)
        y = int(foot - by1)
    if not flying and 'B' not in cuts:                                 # contact shadow under the body
        fx0 = x + (bx0 + bx1) / 2; fy = y + by1; bw = bx1 - bx0
        arr = np.array(m); yy, xx = np.mgrid[0:H, 0:W]
        e = ((xx - fx0) / (bw * 0.42)) ** 2 + ((yy - fy + 1) / 3.2) ** 2 <= 1
        arr[e, :3] = (arr[e, :3].astype(int) * 0.72).astype(np.uint8); m = Image.fromarray(arr)
    m.alpha_composite(cr, (x, y))
    fx = x + bx0 + (bx1 - bx0) * 0.70; fy = y + by0 + bh * 0.35 - OY
    fx = min(max(fx, x0w + 10), x1w - 10); fy = min(max(fy, y0w - OY + 10), y1w - OY - 10)
    return m, (fx, fy)


def to_palette(img):
    a = T.snap(img.convert('RGBA')); arr = np.array(a); arr[..., 3] = 255
    return Image.fromarray(arr)


def card_rows(bgs, creatures, flying=False, cuts=()):
    """bgs, creatures: five each (one per form). Returns (sheet, focus rows, tall)."""
    tall = []; foc = None
    for bg, cr in zip(bgs, creatures):
        m, fo = place(bg, cr, flying, cuts=cuts); tall.append(to_palette(m)); foc = foc or fo
    return crop_rows(tall), row_focus(*foc), tall
