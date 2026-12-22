# Lays every look of the trees (art171_trees.py), rocks and plants (art171_rocks.py) into assets/world/looks.png, and writes where each lies
# into data/props.json: "looks": [[x, y], ...], all of one kind the same size. DB.prop_tex(id, n) gives the n-th; with none named, the first.
import art171_trees as T, art171_rocks as K
from art171_trees import *
PJ = os.path.join(R, 'data/props.json'); P = json.load(open(PJ)); W = 1024; rows = []; x = y = rh = 0
L_ = dict(T.KINDS); L_.update(K.LITTLE)
L_['crystal_p'] = [lambda i=i: K.crystal(i, 'crystal_violet', 22, 26) for i in (1, 4, 6)]; L_['crystal_c'] = [lambda i=i: K.crystal(i, 'crystal_blue', 22, 26) for i in (2, 5, 7)]; L_['icespike'] = [lambda i=i: K.crystal(i, 'ice', 18, 26, 'snow') for i in (3, 8, 9)]
L_['mushrooms'] = [lambda i=i: K.shrooms(i, 'petal_red') for i in (1, 2)]; L_['glowshrooms'] = [lambda i=i: K.shrooms(i, 'magic_teal') for i in (1, 2)]
L_['fern'] = [lambda: K.fern(1), lambda: K.fern(2, 'leaf')]; L_['stump'] = [lambda: K.stump(1, 18, 14), lambda: K.stump(2, 18, 14, moss=True), lambda: K.stump(3, 18, 14, bark='bark_dark', moss=True)]
im = Image.new('RGBA', (W, 2048))
for k, fs in L_.items():
    at = []
    for f in fs:
        p = f(); assert (p.w, p.h) == (P[k]['w'], P[k]['h']), (k, p.w, p.h, P[k]['w'], P[k]['h'])
        if x + p.w > W: x = 0; y += rh + 1; rh = 0
        im.paste(Image.fromarray(p.a), (x, y)); at.append([x, y]); x += p.w + 1; rh = max(rh, p.h)
    P[k]['looks'] = at
im.crop((0, 0, W, y + rh + 1)).save(os.path.join(R, 'assets/world/looks.png')); json.dump(P, open(PJ, 'w')); print(len(L_), 'kinds,', sum(len(v) for v in L_.values()), 'looks,', y + rh + 1, 'px high')
