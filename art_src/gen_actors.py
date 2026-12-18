import os, math
from forge import *
OUT = '../assets/actors'; os.makedirs(OUT, exist_ok=True)
TAU = math.pi * 2

# ---- weapons: drawn pointing right, grip at the left ----
# Each has a grip long enough for the hand (or hands) that hold it; the game puts a fist on it. Grip centres, in pixels from the left:
#   sword 4.5   greatsword 9 and 4.5   dagger 3   crossbow 5 and 11
def wrap(cv, mat, x0, x1, y):
    for x in range(int(x0), int(x1), 2): cv.relit((cv.mat == mat) & (abs(cv.X - x - .5) < .6), -.22)
def weapon(kind):
    if kind == 'sword':
        cv = Cv(24, 9); st = cv.m('#cdd8e4'); gd = cv.m('#e8b230'); gr = cv.m('#6a4226')
        cv.cap(2.5, 4.5, 7, 4.5, 1.1, 1.1, gr); wrap(cv, gr, 2, 7, 4.5); cv.ell(1.6, 4.5, 1.5, 1.5, gd)
        cv.poly([(8, 2.6), (19, 2.9), (22.7, 4.5), (19, 6.1), (8, 6.4)], st, grad=(.98, .4)); cv.relit((cv.mat == st) & (abs(cv.Y - 4.5) < .6) & (cv.X < 19), -.2)
        cv.rect(7, .8, 8.6, 8.2, gd, .75); cv.px(7, 4, rgb('#fff2b0')); return cv.render()
    if kind == 'greatsword':
        cv = Cv(36, 11); st = cv.m('#aab8cc'); gd = cv.m('#8a6a9a'); gr = cv.m('#4a3226')
        cv.cap(2.5, 5.5, 12, 5.5, 1.2, 1.2, gr); wrap(cv, gr, 2, 12, 5.5); cv.ell(1.8, 5.5, 1.8, 1.8, gd)
        cv.poly([(13.5, 1.8), (30, 2.4), (34.7, 5.5), (30, 8.6), (13.5, 9.2)], st, grad=(.98, .36)); cv.relit((cv.mat == st) & (abs(cv.Y - 5.5) < 1.1) & (cv.X < 29), -.22)
        cv.poly([(11.8, .5), (14.2, 2.0), (14.2, 9.0), (11.8, 10.5)], gd, grad=(.88, .4)); cv.px(13, 5, rgb('#f08ad8')); return cv.render()
    if kind == 'dagger':
        cv = Cv(18, 7); st = cv.m('#d8e0e8'); gd = cv.m('#3a8a8a'); gr = cv.m('#3a2a32')
        cv.cap(1.5, 3.5, 5.5, 3.5, 1.0, 1.0, gr); cv.ell(1.5, 3.5, 1.3, 1.3, gd)
        cv.poly([(6.6, 1.6), (13, 2.2), (16.7, 3.5), (13, 4.8), (6.6, 5.4)], st, grad=(.97, .42)); cv.relit((cv.mat == st) & (abs(cv.Y - 3.5) < .6) & (cv.X < 13), -.18)
        cv.rect(5.8, .6, 7.2, 6.4, gd, .74); return cv.render()
    if kind == 'crossbow':
        cv = Cv(22, 17); wd = cv.m('#7a5636'); st = cv.m('#b8c4d0'); sg = cv.m('#e8e0c8')
        cv.cap(1.5, 8.5, 17, 8.5, 1.7, 1.3, wd); cv.rect(4, 9.5, 6, 12, wd, .5)
        p = cv.cap(15, 8.5, 12, 2, 1.2, .8, st); cv.cap(15, 8.5, 12, 15, 1.2, .8, st, part=p)
        cv.cap(12, 2, 6.5, 8.5, .55, .55, sg, flat=.8); cv.cap(12, 15, 6.5, 8.5, .55, .55, sg, flat=.8)
        cv.poly([(16.5, 7.4), (20.6, 8.5), (16.5, 9.6)], st, .9); return cv.render()
    if kind == 'shield':
        cv = Cv(13, 15); wd = cv.m('#2f7a78'); rim = cv.m('#c8d4e0'); bs = cv.m('#e8b230')
        cv.poly([(1.5, 1.5), (11.5, 1.5), (11.5, 8), (6.5, 13.6), (1.5, 8)], rim, grad=(.9, .45))
        cv.poly([(3, 3), (10, 3), (10, 7.6), (6.5, 11.6), (3, 7.6)], wd, grad=(.85, .4))
        cv.ell(6.5, 6.2, 1.6, 1.6, bs); return cv.render()
    if kind == 'bolt':
        cv = Cv(11, 5); wd = cv.m('#c8a878'); st = cv.m('#d8e0e8')
        cv.cap(1.5, 2.5, 7, 2.5, .7, .7, wd, flat=.6); cv.poly([(6.5, .8), (9.8, 2.5), (6.5, 4.2)], st, .9); return cv.render()
for w in ('sword', 'greatsword', 'dagger', 'crossbow', 'shield', 'bolt'):
    weapon(w).save(f'{OUT}/w_{w}.png')

print('weapons drawn; people are drawn by gen_people.py')
