# 0.92.0: the pilot creature: the Burrow Fox's world sheet (assets/creatures/burrow_fox.png), redrawn to the art guide from a small rig.
# 15 frames of 32 x 32, five rows (one per form), the same layout Creature reads:
#   0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 walking toward you, 13-14 walking away.
# Side frames face right (the game flips them). Feet on row 29. One light from the top left; far legs a step darker than near legs.
# Run from art_src:  python3 art92_fox.py
import math
import numpy as np
from art92_common import *

W = H = 32
GROUND = 29
# the five forms, in data/creatures.json order for burrow_fox: '', Wildmark, Dusk, Frost, Gilded. Each follows the form rules in
# art_src/gen_creatures.py variant() (which also made the fox's card art), so the fox looks the same in the world and on its card:
# Wildmark turns the coat a mustard yellow with a dark olive saddle (its pattern) and socks; Dusk is a dark muted purple with blue
# legs and yellow eyes; Frost is pale ice blue with dark blue legs and crystals down the back; Gilded is gold with short pale horns.
# 'first': the ramp step the coat's darkest tone starts at (a 5-step ramp whose middle is light starts lower); 'socks': the legs' colour.
FORMS = [
    {'name': 'common', 'body': 'fur_fox', 'belly': 'fur_cream', 'dark': 'bark_dark', 'eye': ('ink', 0), 'tip': 'fur_cream'},
    {'name': 'Wildmark', 'body': 'cloth_yellow', 'first': 1, 'belly': 'fur_cream', 'dark': 'mud', 'eye': ('ink', 0), 'tip': 'fur_cream', 'saddle': 'mud'},
    {'name': 'Dusk', 'body': 'obsidian', 'belly': 'ui_slate', 'dark': 'obsidian', 'socks': 'petal_blue', 'eye': ('petal_yellow', 2), 'tip': 'ui_slate'},
    {'name': 'Frost', 'body': 'ice', 'belly': 'snow', 'dark': 'slate', 'socks': 'water', 'eye': ('cloth_navy', 0), 'tip': 'snow', 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'dark': 'brass', 'eye': ('ink', 0), 'tip': 'salt', 'horns': 'marble'},
]

def tube(c, pts, r0, r1, mat, amb=0.25):
    """A rounded limb or tail along a path, radius r0 at the start to r1 at the end, lit as a chain of balls."""
    n = len(pts); out = np.zeros((c.h, c.w), bool)
    for i, (x, y) in enumerate(pts):
        r = r0 + (r1 - r0) * i / max(1, n - 1); m = c.ellipse(x, y, r, r); c.sphere(m, mat, x, y, r + 0.6, r + 0.6, amb=amb); out |= m
    return out

def bez(p0, p1, p2, n=10):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]

def leg(c, hip, foot, mat, sock, far=False):
    """A slim leg from hip to foot, 2 px wide, lit on its left; the lower third in the darker sock colour; a 1 px forward paw."""
    pts = line_pts(hip[0], hip[1], foot[0], foot[1]); short = len(pts) < 6          # a crouched leg is too short to carry two tones
    for i, (x, y) in enumerate(pts):
        low = i >= len(pts) * 0.62
        for dx in (0, 1):
            if 0 <= x + dx < W and 0 <= y < H:
                lit = 0.42 if (low or short) else (0.55 if dx == 0 else 0.35)            # 0.92.0: the sock is one flat tone, so it reads as one shape
                c.m[y, x + dx] = sock if low else mat; c.l[y, x + dx] = lit - (0.18 if far else 0.0)
    fx, fy = pts[-1]
    if 0 <= fx + 2 < W: c.m[fy, fx + 2] = sock; c.l[fy, fx + 2] = 0.42 - (0.18 if far else 0)      # the paw: the sock's own tone

def side(f, body=(0, 0), head=(0, 0), legs=((2, -2), (-2, 2)), tail=0.0, mouth=False, crouch=0, ears_back=False, squint=False, stretch=0):
    """The fox side on, facing right. legs: ((near front dx, near back dx), (far front dx, far back dx)): how far each foot is from
    under its hip. tail: radians of swing (up is positive). crouch: lowers the body. stretch: lengthens the body (a lunge)."""
    c = Canvas(W, H, PAL, 3); bd = c.material(f['body']); bl = c.material(f['belly']); dk = c.material(f['dark'])
    tip = c.material(f['tip']); sk = c.material(f.get('socks', f['dark']))
    bx, by = body[0], body[1] + crouch; hx, hy = head[0] + body[0], head[1] + body[1] + crouch
    hipF = (19 + bx + stretch, 22 + by); hipB = (11 + bx - stretch, 22 + by)
    # far legs first (a step darker), then the tail, the body, near legs, head
    (nf, nb), (ff, fb) = legs
    leg(c, (hipF[0] - 1, hipF[1]), (hipF[0] - 1 + ff, GROUND), bd, sk, far=True); leg(c, (hipB[0] - 1, hipB[1]), (hipB[0] - 1 + fb, GROUND), bd, sk, far=True)
    a = tail; base = (9 + bx - stretch, 19 + by)
    tp = bez(base, (4 + bx - stretch, 19 + by - 3 * math.sin(a)), (1.5 + bx - stretch, 14 + by - 4 * math.sin(a) + 1.5 * (1 - math.cos(a))), 9)
    t_m = tube(c, tp, 2.2, 2.9, bd)
    tipm = c.ellipse(tp[-1][0] - 0.3, tp[-1][1] - 0.3, 2.6, 2.6)
    c.sphere(tipm & t_m, tip, tp[-1][0], tp[-1][1], 3.4, 3.4, amb=0.35)
    c.sphere(c.ellipse(15 + bx, 20 + by, 7.5 + stretch * 0.6, 4.4 - crouch * 0.25), bd, 14 + bx, 18.5 + by, 8.5, 5.5)
    bry = 4.4 - crouch * 0.25; bely = 20 + by + bry - 1.6                    # the pale belly hugs the underside of the body, crouched or not
    c.sphere(c.ellipse(15 + bx, bely, 6.0 + stretch * 0.5, 1.9) & (c.m == bd), bl, 15 + bx, bely - 1.0, 7, 3, amb=0.45)
    if f.get('saddle'):
        sd = c.material(f['saddle']); c.sphere(c.ellipse(16 + bx, 17.4 + by, 4.2, 1.8) & (c.m == bd), sd, 15 + bx, 16.5 + by, 5, 3)
    if f.get('crystals'):
        cr = c.material(f['crystals'])
        for k, (cx_, h_) in enumerate(((11, 3), (14, 4), (17, 3))):
            pts = [(cx_ + bx - 1, 17 + by), (cx_ + bx, 17 + by - h_), (cx_ + bx + 1.5, 17 + by)]; c.face(c.poly(pts), cr, (-0.5, -0.7, 0.5), amb=0.4)
    leg(c, hipF, (hipF[0] + nf, GROUND), bd, sk); leg(c, hipB, (hipB[0] + nb, GROUND), bd, sk)
    # chest and neck, then the head: a round skull, a tapering snout, a pale cheek and jaw, two ears
    c.sphere(c.ellipse(20.5 + bx + stretch, 18.5 + by, 3.4, 3.6), bl, 20 + bx, 17 + by, 4, 4, amb=0.45)
    sk = c.ellipse(23 + hx + stretch, 14.5 + hy, 3.9, 3.4); c.sphere(sk, bd, 22 + hx + stretch, 13.5 + hy, 4.5, 4.2)
    sx = 23 + hx + stretch
    snout = c.poly([(sx + 1, 13.2 + hy), (sx + 6.2, 15.4 + hy), (sx + 5.8, 16.6 + hy), (sx + 1, 17.4 + hy)]); c.face(snout, bd, (0.1, -0.6, 0.8), amb=0.35)
    jaw = c.poly([(sx - 1, 16 + hy), (sx + 5.8, 16.2 + hy), (sx + 4.5, 18.0 + hy), (sx, 18.3 + hy)]) if not mouth else c.poly([(sx - 1, 16.5 + hy), (sx + 5, 18.5 + hy), (sx + 4, 20 + hy), (sx, 19 + hy)])
    c.face(jaw, bl, (0, 0.4, 1.0), amb=0.45)
    if mouth: c.fill(c.poly([(sx + 1.5, 16.2 + hy), (sx + 5.5, 16.6 + hy), (sx + 4.5, 18.2 + hy)]), dk, 0.1)
    for k, (ex, lean) in enumerate(((-1.6, -1.2), (1.2, 0.2))):           # far ear, then near ear: tall and pointed, black only at the tip
        ebx = sx + ex - (2.0 if ears_back else 0); top = (ebx + lean - (2.6 if ears_back else 0), 6.2 + hy + (2.4 if ears_back else 0))
        wb = 2.4 if ears_back else 1.9                                                   # 0.92.0: laid back, the ear is a short broad wedge, not a 1 px stalk
        em = c.poly([(ebx - wb, 12.4 + hy), top, (ebx + wb, 12.4 + hy)]); c.face(em, bd, (-0.4, -0.6, 0.6), amb=0.3 - 0.14 * (k == 0))
        if not ears_back: c.fill(em & c.ellipse(top[0], top[1] + 0.8, 1.6, 2.1), dk, 0.4)      # 0.92.0: a tip of 3 or 4 px, not a speck; laid back, the ear is too thin for one
    nose = (int(sx + 6), int(15 + hy)); c.put(nose[0], nose[1], PAL.col('ink', 1))
    ex_, ey_ = int(sx + 2), int(13 + hy)
    if squint: c.put(ex_ - 1, ey_ + 1, PAL.col('ink', 1)); c.put(ex_, ey_ + 1, PAL.col('ink', 1))
    else: c.put(ex_, ey_, PAL.col(*f['eye'])); c.put(ex_, ey_ + 1, PAL.col(*f['eye']))
    if f.get('horns'):
        hm = c.material(f['horns']); c.face(c.poly([(sx - 1, 10.6 + hy), (sx - 2.2, 8 + hy), (sx + 0.2, 10.4 + hy)]), hm, (-0.5, -0.5, 0.7), amb=0.5)
    img = c.render(steps={bd: ([0.48, 0.80], f.get('first', 2)), bl: ([0.6], 3), tip: ([0.55], 3)}, min_patch=3)
    return outline(img, PAL)

def front(f, step=0):
    """Walking toward you: the face, the pale chest, two front legs (one lifted), the tail swung out to one side."""
    c = Canvas(W, H, PAL, 4); bd = c.material(f['body']); bl = c.material(f['belly']); dk = c.material(f['dark']); tip = c.material(f['tip'])
    sk = c.material(f.get('socks', f['dark']))
    tp = bez((19, 21), (24, 21 - step), (25, 15 - step), 8); t_m = tube(c, tp, 2.2, 2.9, bd)
    tipm = c.ellipse(tp[-1][0], tp[-1][1] - 0.4, 2.6, 2.4)
    c.sphere(tipm & t_m, tip, tp[-1][0], tp[-1][1], 3.2, 3.2, amb=0.35)
    c.sphere(c.ellipse(16, 22, 5.6, 5.0), bd, 15, 20, 6.5, 6.0)
    c.sphere(c.ellipse(16, 21.5, 3.0, 4.2), bl, 15.5, 20, 3.5, 4.5, amb=0.5)
    for k, lx in enumerate((13, 18)):
        lift = 1 if (k == step % 2) else 0
        leg(c, (lx, 24), (lx, GROUND - lift), bd, sk, far=False)
    if f.get('crystals'):
        cr = c.material(f['crystals'])
        for (cx_, h_) in ((12, 3), (20, 3)): c.face(c.poly([(cx_ - 1, 18), (cx_, 18 - h_), (cx_ + 1.5, 18)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    hm = c.ellipse(16, 14.5, 4.6, 3.8); c.sphere(hm, bd, 15, 13, 5.5, 5)
    c.face(c.poly([(13, 15.5), (19, 15.5), (17.6, 18.6), (14.4, 18.6)]), bl, (0, 0.3, 1), amb=0.5)      # pale muzzle
    for (ex0, ex1, top) in ((11.2, 15, (11.8, 7.6)), (17, 20.8, (20.2, 7.6))):
        em = c.poly([(ex0, 12), top, (ex1, 11)]); c.face(em, bd, (-0.3, -0.6, 0.7), amb=0.3); c.fill(em & c.ellipse(top[0], top[1] + 1, 1.5, 1.7), dk, 0.4)
    c.put(16, 17, PAL.col('ink', 1)); c.put(15, 17, PAL.col('ink', 1))
    for ex in (14, 18): c.put(ex - (1 if ex == 18 else 0), 14, PAL.col(*f['eye'])); c.put(ex - (1 if ex == 18 else 0), 15, PAL.col(*f['eye']))
    if f.get('horns'):
        hm2 = c.material(f['horns'])
        for hx_ in (13.2, 18.8): c.face(c.poly([(hx_ - 1, 11), (hx_, 8.5), (hx_ + 1, 11)]), hm2, (-0.5, -0.5, 0.7), amb=0.5)
    img = c.render(steps={bd: ([0.48, 0.80], f.get('first', 2)), bl: ([0.6], 3), tip: ([0.55], 3)}, min_patch=3)
    return outline(img, PAL)

def back(f, step=0):
    """Walking away: the rump and back, the bushy tail hanging with its pale tip, the backs of the ears, two hind legs."""
    c = Canvas(W, H, PAL, 5); bd = c.material(f['body']); dk = c.material(f['dark']); tip = c.material(f['tip']); sk = c.material(f.get('socks', f['dark']))
    hm = c.ellipse(16, 13.5, 4.2, 3.6); c.sphere(hm, bd, 15, 12.5, 5, 4.6)
    for (ex0, ex1, top) in ((11.6, 15.2, (12.2, 7.0)), (16.8, 20.4, (19.8, 7.0))):
        em = c.poly([(ex0, 12), top, (ex1, 11)]); c.face(em, dk, (-0.3, -0.6, 0.7), amb=0.35)     # the backs of the ears are dark
    c.sphere(c.ellipse(16, 21, 6.0, 5.6), bd, 15, 19, 7, 6.5)
    if f.get('saddle'):
        sd = c.material(f['saddle']); c.sphere(c.ellipse(16, 18.5, 4.0, 2.6) & (c.m == bd), sd, 15, 17.5, 5, 3.5)
    if f.get('crystals'):
        cr = c.material(f['crystals'])
        for (cx_, h_) in ((13, 3), (16, 4), (19, 3)): c.face(c.poly([(cx_ - 1, 17), (cx_, 17 - h_), (cx_ + 1.5, 17)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    for k, lx in enumerate((12, 19)):
        lift = 1 if (k == step % 2) else 0
        leg(c, (lx, 24), (lx, GROUND - lift), bd, sk)
    sw = 1 if step % 2 else -1
    tp = bez((16, 24), (16 + sw, 27), (16 + 2 * sw, 29), 6); t_m = tube(c, tp, 2.8, 2.6, bd)
    tipm = np.zeros((H, W), bool)
    for (x, y) in tp[-2:]: tipm |= c.ellipse(x, y, 2.5, 2.5)
    c.sphere(tipm & t_m, tip, tp[-1][0], tp[-1][1], 3, 3, amb=0.35)
    img = c.render(steps={bd: ([0.48, 0.80], f.get('first', 2)), tip: ([0.55], 3)}, min_patch=3)
    return outline(img, PAL)

def frames(f):
    S = side
    return [
        S(f, legs=((1, -1), (-1, 1)), tail=0.15),                                  # 0 idle
        S(f, body=(0, 0), head=(0, 1), legs=((1, -1), (-1, 1)), tail=0.35),        # 1 idle: the head dips, the tail lifts
        S(f, legs=((3, -3), (-3, 3)), tail=0.1),                                   # 2 walk: near front reaching
        S(f, body=(0, -1), legs=((0, 0), (1, -1)), tail=0.25),                     # 3 walk: passing
        S(f, legs=((-3, 3), (3, -3)), tail=0.1),                                   # 4 walk: near back reaching
        S(f, body=(0, -1), legs=((1, -1), (0, 0)), tail=0.25),                     # 5 walk: passing
        S(f, body=(-1, 0), head=(0, 1), legs=((3, 1), (2, 2)), tail=0.5, crouch=1),        # 6 wind-up: gathers itself
        S(f, body=(2, -1), head=(1, 0), legs=((5, -4), (4, -3)), tail=-0.1, mouth=True, stretch=1),     # 7 strike: lunges, jaws open
        S(f, body=(-2, 0), head=(-1, -1), legs=((-1, 2), (1, 1)), tail=0.7, ears_back=True, squint=True),   # 8 hurt: flinches
        S(f, body=(-2, 0), head=(0, 2), legs=((4, 2), (3, 2)), tail=0.6, crouch=2, ears_back=True),      # 9 deep wind-up
        S(f, body=(1, 0), head=(1, 0), legs=((3, -2), (2, -2)), tail=0.0, stretch=1),   # 10 follow-through
        front(f, 0), front(f, 1),                                                   # 11-12 toward you
        back(f, 0), back(f, 1),                                                     # 13-14 away
    ]

def install():
    rows = [frames(f) for f in FORMS]
    sheet_img = Image.new('RGBA', (W * 15, H * 5))
    for r, fr in enumerate(rows):
        for i, im in enumerate(fr): sheet_img.alpha_composite(im, (i * W, r * H))
    sheet_img.save(P('assets/creatures/burrow_fox.png'))
    # the box the game reads (x, y, w, h of what is drawn in frame 0), kept in step with the new drawing
    cj = load_json('data/creatures.json'); a = np.array(rows[0][0])[..., 3] > 0; ys = np.nonzero(a.any(1))[0]; xs = np.nonzero(a.any(0))[0]
    box = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]
    for s in cj:
        if s['id'] == 'burrow_fox': print('box was', s['box'], 'now', box); s['box'] = box
    open(P('data/creatures.json'), 'w').write(json.dumps(cj, indent=1))      # the file's own layout (indent 1), so only the box changes
    names = ['idle', 'idle2', 'walk1', 'walk2', 'walk3', 'walk4', 'wind', 'strike', 'hurt', 'wind2', 'follow', 'front1', 'front2', 'back1', 'back2']
    sheet([(n, im) for n, im in zip(names, rows[0])], os.path.join(PREVIEW, 'fox_frames.png'), scale=4, cols=8, bg=PAL.col('grass_meadow', 4), title='Burrow Fox: every frame, 4x')
    sheet([(f['name'], fr[0]) for f, fr in zip(FORMS, rows)] + [(f['name'] + ' walk', fr[2]) for f, fr in zip(FORMS, rows)], os.path.join(PREVIEW, 'fox_forms.png'), scale=4, cols=5, bg=PAL.col('grass_meadow', 4), title='Burrow Fox: the five forms')
    out = []
    for f, fr in zip(FORMS, rows):
        for i, im in enumerate(fr):
            r = report(im, PAL, 'sprite', '%s_%d' % (f['name'], i)); out.append(r)
    worst = sorted(out, key=lambda r: -r['grain'])[:3]
    print('fox frames:', len(out), 'pass', sum(r['pass'] for r in out)); [print(report_line(r)) for r in worst]
    for r in out:
        if not r['pass']: print(report_line(r))
    return out

if __name__ == '__main__':
    install()
