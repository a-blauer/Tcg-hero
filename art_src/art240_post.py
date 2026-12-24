# 1.14.0: Stride & Sole by the North Gate: a stall for people who are about to leave town: a striped awning on turned posts, the counter with its ropes and
# lanterns, a map of the zones, a coat on a dummy, snowshoes on the wall. Cell npc_stall2_travel of the buildings atlas.   python3 art240_post.py [look]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cityout_kit import *
from art92_cityout_atlas import install
W, H = 136, 100
def post(k, w, h):
    sc = SC(w, h, seed=8); gy = h - 4; x0, x1 = 24, 112
    # the back wall, in boards, and its goods
    wall_boards(sc, x0, 44, x1, gy - 6, 'wood', st=2, board=5, eave=3); sc.box(x0, gy - 8, x1, gy - 2, 'wood_dark', 1)
    for cx in (34, 42):                                                  # snowshoes on the wall
        sc.fill(sc.ell(cx, 58, 3.6, 8), 'wood_light', 4); sc.fill(sc.ell(cx, 58, 2.4, 6.6), 'wood', 3)
        for a in (-4, 0, 4): sc.hline(cx - 2, cx + 3, 58 + a, 'wood_light', 4)
    for cx in (94, 104):                                                 # coils of rope
        for r_, s in ((6, 1), (5.2, 3), (4.2, 2), (3.4, 4), (2.2, 1)): sc.fill(sc.ell(cx, 57, r_, r_), 'straw' if r_ > 3 else 'wood', s)
    sc.box(50, 50, 88, 70, 'wood_dark', 2); sc.box(51, 51, 87, 69, 'ui_paper', 3)      # the map: twelve zones up the page
    for i, c in enumerate(('grass_meadow', 'leaf_dark', 'leaf_autumn', 'sand', 'grass_swamp', 'moss_fungal', 'grass_steppe', 'desert', 'barrens', 'lava', 'crystal_violet', 'snow')): sc.box(53 + (i % 6) * 5 + (i // 6) * 1, 61 - (i // 6) * 8, 58 + (i % 6) * 5 + (i // 6) * 1, 67 - (i // 6) * 8, c, 3 if c != 'snow' else 6)
    for (a, b) in AK.line_pts(55, 65, 82, 55): sc.px(a, b, 'cloth_red', 3) if (a // 2) % 2 else None
    # the counter
    sc.box(x0 - 3, gy - 21, x1 + 3, gy - 17, 'wood_light', 3); sc.hline(x0 - 3, x1 + 3, gy - 21, 'wood_light', 4); sc.hline(x0 - 3, x1 + 3, gy - 18, 'wood', 1); m = wall_boards(sc, x0, gy - 17, x1, gy + 1, 'wood', st=3, board=20, eave=2)
    for x in range(x0 + 7, x1, 8): sc.vline(x, gy - 16, gy + 1, 'wood', 1); sc.vline(x + 1, gy - 16, gy + 1, 'wood', 4)
    sc.box(x0, gy - 2, x1, gy + 1, 'wood_dark', 1); sc.box(50, gy - 15, 86, gy - 4, 'cloth_navy', 2); sc.box(50, gy - 15, 86, gy - 14, 'gold', 4); sc.box(50, gy - 5, 86, gy - 4, 'gold', 2)      # a cloth with a boot on it
    sc.box(63, gy - 13, 68, gy - 7, 'gold', 4); sc.box(63, gy - 9, 74, gy - 6, 'gold', 4); sc.box(63, gy - 6, 74, gy - 5, 'gold', 2); sc.px(74, gy - 8, 'gold', 3)
    # the posts and the awning
    for x in (x0 - 4, x1 + 1): sc.box(x, 40, x + 4, gy + 1, 'wood', 3); sc.vline(x, 40, gy + 1, 'wood', 5); sc.vline(x + 3, 40, gy + 1, 'wood', 1); sc.box(x - 1, gy - 3, x + 5, gy + 1, 'wood_dark', 2)
    top, foot = 24, 42
    for x in range(x0 - 12, x1 + 12):
        u = (x - (x0 - 12)) // 8; ramp = 'cloth_navy' if u % 2 == 0 else 'cloth_white'; a = top if x0 - 6 <= x < x1 + 6 else top + 3
        for y in range(a, foot): t = (y - a) / (foot - a); sc.px(x, y, ramp, 4 if t < .16 else 3 if t < .74 else 2)
        d = [3, 5, 6, 6, 6, 6, 5, 3][(x - (x0 - 12)) % 8]
        for y in range(foot, foot + d): sc.px(x, y, ramp, 2 if y > foot else 1)
    sc.shade(sc.rect(x1 + 2, top, x1 + 12, foot + 6), -1); sc.shade(sc.rect(x0, foot + 6, x1, foot + 11) & (sc.m >= 0), -1)
    # its sign: a compass on a round board, the name on a plank under it
    sc.box(38, 13, 98, 25, 'wood_dark', 2); sc.box(39, 14, 97, 24, 'wood', 2); sc.hline(39, 97, 14, 'wood', 4); sc.box(39, 23, 97, 24, 'wood', 1)
    for i, wd in enumerate((4, 3, 2, 4, 3, 0, 0, 0, 3, 4, 2)):
        if wd: sc.box(41 + i * 4 + (8 if i > 6 else 0), 17, 41 + i * 4 + (8 if i > 6 else 0) + wd - 1, 21, 'gold', 4)
    sc.fill(sc.ell(67.5, 14, 12, 12), 'wood_dark', 2); sc.fill(sc.ell(67.5, 14, 10.6, 10.6), 'gold', 3); sc.fill(sc.ell(67.5, 14, 9, 9), 'cloth_navy', 1)
    for pts, c in (([(67.5, 5), (70, 14), (65, 14)], ('cloth_red', 3)), ([(67.5, 23), (70, 14), (65, 14)], ('cloth_white', 4)), ([(59, 14), (67.5, 12), (67.5, 16)], ('gold', 4)), ([(76, 14), (67.5, 12), (67.5, 16)], ('gold', 3))): sc.fill(sc.poly(pts), *c)
    sc.fill(sc.ell(67.5, 14, 1.6, 1.6), 'gold', 5)
    # what stands on the counter: a lantern, boots
    sc.box(29, gy - 32, 36, gy - 21, 'iron', 2); g = sc.rect(30, gy - 30, 35, gy - 23); sc.fill(g, 'light_warm', 1); sc.fill(g & (sc.xx < 33), 'light_warm', 2); sc.glass[g] = True; sc.glow[g] = 3; sc.box(30, gy - 34, 35, gy - 32, 'iron', 3); sc.px(32, gy - 35, 'iron', 4)
    for x in (96, 104): sc.box(x, gy - 30, x + 4, gy - 23, 'cloth_red', 2); sc.box(x, gy - 25, x + 7, gy - 21, 'cloth_red', 2); sc.hline(x, x + 4, gy - 30, 'fur_cream', 4); sc.hline(x, x + 7, gy - 22, 'cloth_red', 1); sc.vline(x, gy - 29, gy - 22, 'cloth_red', 4)
    # to the left a coat on a dummy; to the right crates, a barrel of walking sticks
    sc.box(8, gy - 6, 11, gy + 1, 'wood_dark', 2); sc.box(4, gy - 1, 15, gy + 1, 'wood_dark', 3); cm = sc.poly([(5, gy - 26), (14, gy - 26), (18, gy - 6), (1, gy - 6)]); sc.fill(cm, 'cloth_brown', 3); sc.fill(cm & (sc.xx > 11), 'cloth_brown', 2); sc.box(1, gy - 8, 18, gy - 5, 'fur_cream', 4); sc.box(8, gy - 25, 11, gy - 6, 'fur_cream', 3); sc.fill(sc.ell(9.5, gy - 29, 6.4, 5.6), 'fur_cream', 4); sc.fill(sc.ell(9.5, gy - 28.4, 3.8, 3.6), 'cloth_brown', 1); sc.shade(sc.rect(13, gy - 34, 18, gy - 4), -1)
    sc.box(119, gy - 13, 133, gy + 1, 'wood', 3); sc.box(119, gy - 13, 133, gy - 11, 'wood', 5); sc.box(119, gy - 1, 133, gy + 1, 'wood', 1); sc.vline(119, gy - 13, gy + 1, 'wood', 4); sc.vline(132, gy - 12, gy + 1, 'wood', 1); sc.line(121, gy - 2, 131, gy - 11, 'wood', 2)
    for x, t in ((121, 40), (125, 44), (129, 38)): sc.line(x, gy - 13, x + (1 if x > 124 else -1), gy - t, 'wood_light', 3); sc.box(x - 1 + (1 if x > 124 else -1), gy - t - 2, x + 2 + (1 if x > 124 else -1), gy - t + 1, 'leather', 3)
    # a pennant over it all
    sc.vline(106, 2, 25, 'iron', 3); sc.px(106, 1, 'gold', 5)
    for k_ in range(14):
        for a in range(7): sc.px(107 + k_, 3 + a + int(math.sin(k_ * .5) * 1.2), 'cloth_red', 3 - (k_ % 6 > 3)) if abs(a - 3) <= 3.4 * (1 - k_ / 14) else None
    img, lit, boxes = finish(sc); img = img.crop((0, 0, w, h)) if img.size != (w, h) else img
    return img, lit.crop((0, 0, w, h)), {'glass': boxes}
if __name__ == '__main__':
    if 'look' in sys.argv:
        a, b, m = post('x', W, H); bg = Image.new('RGBA', a.size, (110, 150, 88, 255)); bg.alpha_composite(a); bg.resize((W * 5, H * 5), 0).save('/tmp/post.png'); print(a.size, m)
    else: install(['npc_stall2_travel'], post, 'travel post', new={'npc_stall2_travel': (W, H, 8, 2)})
