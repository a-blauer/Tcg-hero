# 0.92.0 (cr1): the pilot Burrow Fox (art92_fox.py) at the other sizes the game shows it at: giant (1.3), runt (0.78) and alpha (1.755),
# for assets/creatures/sized/burrow_fox_<size>.png. The pilot's own rig, unchanged, drawn on a canvas addressed in its 32 px coordinates
# and re-rasterized k times as big (art92_cr1_rig.SC): shapes are drawn again at the new size, never scaled pixels. At k = 1 this gives
# the pilot's frames pixel for pixel (checked in __main__), so the base sheet stays the pilot's.
import numpy as np
import art92_fox as fox
from art92_cr1_rig import *


def frames_at(f, k=1.0):
    """The pilot's 15 frames of form f, drawn at size factor k."""
    O = cell_size(32, k); keep = (fox.Canvas, fox.leg, fox.W, fox.H, fox.outline)
    try:
        if k != 1.0: fox.outline = outline                                  # the rig's outline: no ink dots on lit dark edges (the pilot's own sheet keeps the kit's)
        fox.Canvas = lambda w, h, pal, seed=1: SC(32, k, seed)
        fox.leg = lambda c, hip, foot, mat, sock, far=False: col_leg(c, hip, foot, mat, sock, far)
        fox.W = fox.H = O                                                   # back() makes its tail-tip mask at W x H
        return fox.frames(f)
    finally:
        fox.Canvas, fox.leg, fox.W, fox.H, fox.outline = keep


def rows(sid='burrow_fox', k=1.0):
    return [frames_at(f, k) for f in fox.FORMS]


if __name__ == '__main__':
    same = all(np.array_equal(np.array(a), np.array(b)) for f in fox.FORMS for a, b in zip(fox.frames(f), frames_at(f, 1.0)))
    print('k = 1 matches the pilot pixel for pixel:', same)
    for k in (1.3, 0.78, 1.755):
        rs = rows('burrow_fox', k); rep = check_frames('burrow_fox', rs, '_k%g' % k)
        print('k', k, 'cell', rs[0][0].size, 'pass', sum(r['pass'] for r in rep), '/', len(rep))
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, 'fox_k%g.png' % k), scale=3, cols=8, bg=PAL.col('grass_meadow', 4), title='fox k%g' % k)
