# 0.92.0: bodies for TCG Hero's people: poses, torsos in every outfit and armor grade, legs, boots, arms, skirts (see art92_people_kit.py).
# A frame is 32 x 48 (1.3.0; it was 32 x 40), the soles on row 45, the figure's middle between columns 15 and 16 (x below is measured from column 16).
# Rows of a sheet: side (facing right), front, back. The 17 frames of a row: 0-1 idle (a breath), 2-7 walking (contact, down, passing,
# contact, down, passing), 8 dash, 9 hurt, 10-11 strike (each foot forward in turn), 12 guard and wind-up, 13-14 channel, 15-16 work.
from art92_people_kit import *

# ------------------------------------------------------------------ poses
# by: the upper body's drop (+ down); bx: its lean (+ forward, side view only); hx, hy: the head's own extra lean and drop.
# feet, side: (near dx, near lift, far dx, far lift) from under the hip. feet, front and back: (left lift, right lift, spread).
# hands (for people drawn with arms): side (near dx, dy, far dx, dy) of the hand from where it hangs; front and back (left dy, right dy, raise).
# expr: '' calm, 'squint' hurt, 'grit' straining. swing: how far what hangs (a tail, a skirt) trails behind, in pixels.
def Q(by=0, bx=0, hx=0, hy=0, feet=(0, 0, 0, 0), hands=(0, 0, 0, 0), expr='', swing=0, crouch=0, work=0, lunge=0):
    return dict(by=by, bx=bx, hx=hx, hy=hy, feet=feet, hands=hands, expr=expr, swing=swing, crouch=crouch, work=work, lunge=lunge)

SIDE = [
    Q(feet=(1, 0, -1, 0)),                                                          # 0 idle
    Q(by=1, feet=(1, 0, -1, 0), swing=1),                                           # 1 idle: breathing out
    Q(by=1, feet=(3, 0, -3, 0), hands=(-2, 0, 2, 0), swing=1),                      # 2 walk: contact, near foot ahead
    Q(by=1, feet=(1, 0, -2, 1), hands=(-1, 0, 1, 0), swing=1),                      # 3 down: the far foot leaves the ground
    Q(by=0, feet=(-1, 0, 1, 2), hands=(0, 0, 0, 0), swing=0),                       # 4 passing: the far foot swings through
    Q(by=1, feet=(-3, 0, 3, 0), hands=(2, 0, -2, 0), swing=1),                      # 5 contact, far foot ahead
    Q(by=1, feet=(-2, 1, 1, 0), hands=(1, 0, -1, 0), swing=1),                      # 6 down
    Q(by=0, feet=(1, 2, -1, 0), hands=(0, 0, 0, 0), swing=0),                       # 7 passing: the near foot swings through
    Q(by=2, bx=2, hx=1, feet=(-3, 1, -5, 2), hands=(-3, -1, -3, -1), swing=2),       # 8 dash: low and forward, legs trailing
    Q(by=1, bx=-1, hx=0, feet=(2, 0, -1, 0), hands=(3, -3, 3, -3), expr='squint', swing=-1),    # 9 hurt: flinching back (round 2: the big head stays inside the frame)
    Q(by=1, bx=1, hx=1, feet=(4, 0, -3, 0), hands=(4, -3, -1, 0), expr='grit', swing=1, crouch=1, lunge=1),   # 10 strike, near foot ahead
    Q(by=1, bx=1, hx=1, feet=(-2, 0, 4, 0), hands=(4, -3, -1, 0), expr='grit', swing=1, crouch=1, lunge=1),   # 11 strike, far foot ahead
    Q(by=1, bx=-1, feet=(2, 0, -3, 0), hands=(3, -4, 2, -3), crouch=1),                                     # 12 guard, wind-up: weight back
    Q(by=0, hx=-1, feet=(1, 0, -2, 0), hands=(2, -7, 1, -6)),                                               # 13 channel: hands raised
    Q(by=1, hx=-1, feet=(1, 0, -2, 0), hands=(2, -8, 1, -7), swing=1),                                      # 14
    Q(by=1, bx=1, hx=1, feet=(1, 0, -1, 0), hands=(4, -3, 3, -2), work=1),                                  # 15 work: leaning over a bench
    Q(by=1, bx=1, hx=1, hy=1, feet=(1, 0, -1, 0), hands=(4, -4, 3, -3), work=1),                            # 16
]
FRONT = [
    Q(feet=(0, 0, 0)), Q(by=1, feet=(0, 0, 0), swing=1),
    Q(by=1, feet=(0, 0, 0), hands=(1, -1, 0)), Q(by=1, feet=(1, 0, 0), hands=(0, 0, 0)), Q(by=0, feet=(2, 0, 0), hands=(-1, 1, 0)),
    Q(by=1, feet=(0, 0, 0), hands=(-1, 1, 0)), Q(by=1, feet=(0, 1, 0), hands=(0, 0, 0)), Q(by=0, feet=(0, 2, 0), hands=(1, -1, 0)),
    Q(by=2, feet=(1, 1, 1), hands=(-1, -1, 1), swing=2),                    # 8 dash
    Q(by=1, hy=0, feet=(0, 1, 0), hands=(-2, -2, 1), expr='squint'),         # 9 hurt
    Q(by=1, feet=(0, 0, 1), hands=(-3, 0, 0), expr='grit', crouch=1), Q(by=1, feet=(0, 0, 1), hands=(0, -3, 0), expr='grit', crouch=1),
    Q(by=1, feet=(0, 0, 1), hands=(-3, -3, 0), crouch=1),                    # 12 guard
    Q(by=0, feet=(0, 0, 0), hands=(-6, -6, 1)), Q(by=1, feet=(0, 0, 0), hands=(-7, -7, 1), swing=1),
    Q(by=1, hy=1, feet=(0, 0, 0), hands=(-3, -3, 0), work=1), Q(by=1, hy=1, feet=(0, 0, 0), hands=(-2, -4, 0), work=1),
]
BACK = [dict(p) for p in FRONT]
for _p in BACK: _p['expr'] = ''
POSES = {'s': SIDE, 'f': FRONT, 'b': BACK}
VIEWS = ['s', 'f', 'b']                     # the rows of a sheet, top to bottom

# ------------------------------------------------------------------ builds
# A build: the torso's half-spans row by row from the shoulders (front view: x0, x1 from the middle), its width side on, how long the
# legs are, where the head sits. Adults: head box rows 8-19, shoulders row 20, belt row 29, hips 30, legs 31-45 (boots 39-45).
BUILDS = {
    # 1.1.2: a man is broad at the shoulder and straight down; a woman is narrow at the shoulder, drawn in at the waist and wide at the hip
    # 1.3.0: everyone stands eight rows taller under the same head: ten rows of body and fifteen of leg, with thicker limbs (aw: an
    # arm's width; lw: a leg's, side on). A man's shoulders are two wider than before and he tapers to the waist.
    'a':      dict(rows=[(-5, 4), (-6, 5), (-6, 5), (-6, 5), (-5, 4), (-5, 4), (-4, 3), (-4, 3), (-4, 3), (-5, 4)], side=(-3, 3), arm=(-9, 6), legs=((-5, -2), (1, 4)), head_y=7, sh_y=20, leg=15, aw=3, lw=4),
    'f':      dict(rows=[(-3, 2), (-4, 3), (-4, 3), (-4, 3), (-3, 2), (-3, 2), (-3, 2), (-4, 3), (-4, 3), (-5, 4)], side=(-2, 2), arm=(-6, 4), legs=((-4, -2), (1, 3)), head_y=7, sh_y=20, leg=15, bust=True, aw=2, lw=3),
    'stout':  dict(rows=[(-4, 3), (-5, 4), (-6, 5), (-6, 5), (-6, 5), (-6, 5), (-6, 5), (-6, 5), (-6, 5), (-5, 4)], side=(-3, 4), arm=(-9, 6), legs=((-5, -2), (1, 4)), head_y=7, sh_y=20, leg=15, belly=True, aw=3, lw=4),
    'stout_f': dict(rows=[(-3, 2), (-4, 3), (-5, 4), (-5, 4), (-5, 4), (-5, 4), (-5, 4), (-5, 4), (-6, 5), (-6, 5)], side=(-3, 3), arm=(-7, 5), legs=((-4, -2), (1, 3)), head_y=7, sh_y=20, leg=15, bust=True, aw=2, lw=4),
    'thin':   dict(rows=[(-3, 2), (-4, 3), (-4, 3), (-4, 3), (-3, 2), (-3, 2), (-3, 2), (-3, 2), (-3, 2), (-3, 2), (-3, 2)], side=(-2, 1), arm=(-6, 4), legs=((-3, -2), (1, 2)), head_y=6, sh_y=19, leg=15, aw=2, lw=3),
    'tall':   dict(rows=[(-4, 3), (-5, 4), (-5, 4), (-5, 4), (-5, 4), (-4, 3), (-4, 3), (-4, 3), (-4, 3), (-4, 3), (-4, 3)], side=(-3, 2), arm=(-8, 5), legs=((-4, -2), (1, 3)), head_y=6, sh_y=19, leg=15, aw=3, lw=3),
    'child':  dict(rows=[(-2, 1), (-3, 2), (-3, 2), (-3, 2), (-3, 2), (-3, 2)], side=(-2, 1), arm=(-5, 3), legs=((-3, -2), (1, 2)), head_y=20, sh_y=33, leg=6, child=True, aw=2, lw=3),
}


class Body:
    """Where everything is in one frame of one figure: the head box, the shoulders, the belt, the hips and the feet."""
    def __init__(s, view, frame, build='a', o=None):
        s.view = view; s.f = frame; s.p = dict(POSES[view][frame]); s.bn = build; s.B = BUILDS[build]; s.o = o or {}
        p = s.p; B = s.B; s.child = bool(B.get('child')); s.fem = build in ('f', 'stout_f')
        stoop = 1 if s.o.get('old') else 0
        s.dy = p['by'] + (1 if s.child and p['by'] > 1 else 0); s.dx = p['bx'] if view == 's' else 0
        s.hx = CX - 7 + s.dx + (p['hx'] + stoop if view == 's' else 0); s.hy = B['head_y'] + s.dy + p['hy'] + stoop      # 0.92.0 (round 2): a 14 px head
        s.sh = B['sh_y'] + s.dy                                  # the shoulder row
        n = len(B['rows']); s.belt = s.sh + n - 1                # the belt row
        s.hip = s.belt + 1 + min(1, p['crouch'])                 # the top of the legs: it only drops in a crouch, not with every breath
        s.sole = GROUND
    def torso_spans(s):
        """[(row, x0, x1)] of the torso, front or back view: absolute rows, x from the middle."""
        return [(s.sh + i, a, b) for i, (a, b) in enumerate(s.B['rows'])]
    def shoulders(s):
        """Where each arm hangs from: [(x, y)] for the main (sword) arm and the other, x the left pixel of a 2 px arm, y the row.
        Front: the main arm is on our left; back: on our right; side: the near arm, and the far one a pixel behind it."""
        a0, a1 = s.B['arm']; y = s.sh + 1
        if s.view == 'f': return [(a0, y), (a1, y)]
        if s.view == 'b': return [(a1, y), (a0, y)]
        sx0, sx1 = s.B['side']; mid = (sx0 + sx1) // 2 + s.dx - 1        # the near arm hangs from the back half of the shoulder
        return [(mid, y), (mid - 1, y)]


# ------------------------------------------------------------------ painting helpers
def X(x): return CX + x                    # x from the middle -> column


def span_mask(spans, fig):
    m = np.zeros((fig.h, fig.w), bool)
    for (y, a, b) in spans:
        if 0 <= y < fig.h: m[y, max(0, X(a)):max(0, min(fig.w, X(b) + 1))] = True
    return m


def col_tones(m, light_cols=2, dark_cols=1, lit=3, mid=2, dark=1, top_rows=0):
    """Tones for an upright part lit from the left: its own leftmost light_cols columns light, rightmost dark_cols dark, between mid.
    Worked out row by row, so a part that narrows keeps its light edge on the left."""
    t = np.zeros(m.shape, np.int8); ys = np.nonzero(m.any(1))[0]
    for y in ys:
        xs = np.nonzero(m[y])[0]; x0, x1 = xs.min(), xs.max()
        for x in xs:
            t[y, x] = lit if x < x0 + light_cols else (dark if x > x1 - dark_cols else mid)
    if top_rows:
        for y in ys[:top_rows]: t[y][m[y]] = np.minimum(t[y][m[y]] + 1, lit + 1)
    return t
