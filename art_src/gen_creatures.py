import json, os, sys, colorsys, copy
import numpy as np
from forge import *
from facing import face_view
from sizes import HEIGHT
import plans
from sculpt import Model, Pose, render
from models import MODELS
from scipy import ndimage
from plans import draw
from species import SPECIES

OUT = '../assets/creatures'; os.makedirs(OUT, exist_ok=True)
FRAMES = (('idle', 0), ('idle', .5), ('walk', 0), ('walk', .25), ('walk', .5), ('walk', .75), ('wind', 0), ('strike', 0), ('hurt', 0), ('wind2', 0), ('strike2', 0))

def hsv(h): r, g, b = rgb(h); return colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
def hx(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1, max(0, min(1, s)), max(0, min(1, v)))
    return '#%02x%02x%02x' % (int(r * 255 + .5), int(g * 255 + .5), int(b * 255 + .5))
def adj(c, dh=0, sm=1, vm=1, s=None, v=None):
    h, s0, v0 = hsv(c); return hx(h + dh / 360, s if s is not None else s0 * sm, v if v is not None else v0 * vm)
def mix(a, b, t):
    a, b = rgb(a), rgb(b); return '#%02x%02x%02x' % tuple(int(a[i] + (b[i] - a[i]) * t + .5) for i in range(3))

ELEM = {
 'Ember': dict(body='#8a2f2a', belly='#f0a050', feat='#ff8a2a', pat='#3a1a1e', acc='#ffe9a8', glow='#ffd75e', back='spikes'),
 'Frost': dict(body='#7ab8d8', belly='#e8f8ff', feat='#f4fcff', pat='#3a6a9a', acc='#ffffff', glow='#d8fbff', back='crystal'),
 'Storm': dict(body='#3a3a78', belly='#8a8ac8', feat='#f8e060', pat='#1e1e48', acc='#fff8c0', glow='#f8f080', back='fins'),
 'Bloom': dict(body='#e890b0', belly='#fff0e0', feat='#6ac86a', pat='#b84a7a', acc='#ffffff', glow='#b8f8b0', back='moss'),
}
OWN = dict(fire='Ember', frost='Frost', storm='Storm', nature='Bloom')
BIOMES_ALL = []
ORDER = ['Ember', 'Frost', 'Storm', 'Bloom']
RARITY = ['Common', 'Uncommon', 'Rare', 'Epic', 'Mythic']

def variant(s, v, idx):
    pal = dict(s['pal']); P = dict(s['P']); name = ''
    plan = s['plan']
    if v == 1:
        name = 'Wildmark'; d = (-24, 26, -16, 20)[idx % 4]
        pal['body'] = adj(pal['body'], d, 1.08, .86); pal['feat'] = adj(pal['feat'], d + 30, 1.05, .95)
        pal['pat'] = adj(pal['body'], 0, 1.1, .55); pal['belly'] = adj(pal['belly'], d * .5, 1.0, .97)
        cur = P.get('pattern', 'none')
        nxt = {'none': ('stripes', 'spots', 'saddle')[idx % 3], 'spots': 'stripes', 'stripes': 'spots', 'saddle': 'stripes', 'bands': 'diamond' if plan == 'serpent' else 'spots', 'diamond': 'bands'}[cur]
        P['pattern'] = nxt
        if plan == 'quad' and not P.get('socks'): P['socks'] = idx % 2 == 0
    elif v == 2:
        if idx % 2 == 0:
            name = 'Pale'
            pal['body'] = adj(pal['body'], 0, s=.10, v=.95); pal['belly'] = '#ffffff'
            pal['feat'] = adj(pal['feat'], 0, s=.30, v=.92); pal['pat'] = adj(pal['pat'], 0, s=.18, v=.74)
            pal['acc'] = adj(pal['acc'], 0, s=.12, v=.98); pal['eye'] = '#a02a40'
        else:
            name = 'Dusk'
            fh = hsv(pal['feat'])[0]
            pal['body'] = hx(.74, .34, .30); pal['belly'] = hx(.74, .26, .46)
            pal['feat'] = hx(fh + .5, .62, .88); pal['pat'] = hx(fh + .5, .55, .70)
            pal['acc'] = adj(pal['acc'], 0, s=.2, v=.92); pal['eye'] = '#f6d060'; pal['hoof'] = '#1e1a26'
    elif v == 3:
        own = OWN.get(s['element']); choices = [e for e in ORDER if e != own]
        name = choices[idx % len(choices)]; e = ELEM[name]
        for k_ in ('body', 'belly', 'feat', 'pat', 'acc'): pal[k_] = mix(pal[k_], e[k_], .8)
        pal['glow'] = e['glow']
        if P.get('back', 'none') == 'none' and plan in ('quad', 'biped', 'blob', 'frog', 'seal', 'bug', 'crab'): P['back'] = e['back']; P.setdefault('back_sz', 3.5)
        for k_ in ('horn',): 
            if k_ in P: P[k_] = P[k_] * 1.2
    elif v == 4:
        name = 'Gilded'
        pal.update(body='#e8b830', belly='#fff0b0', feat='#f6f6ff', pat='#b07a18', acc='#ffffff', glow='#ffffff', hoof='#8a5a18')
        if 'horn' in P: P['horn'] *= 1.3
        if 'tail_sz' in P: P['tail_sz'] *= 1.12
        if P.get('horns', 'none') == 'none' and plan in ('quad', 'biped', 'blob', 'frog'): P['horns'] = 'short'; P['horn'] = 4
        if plan == 'golem': P['crack'] = '#ffffff'
    return pal, P, name

HP = {1: 26, 2: 48, 3: 84, 4: 150, 5: 260, 6: 900}; ATK = {1: 5, 2: 8, 3: 12, 4: 17, 5: 24, 6: 30}; VAL = {1: 12, 2: 26, 3: 55, 4: 120, 5: 260, 6: 900}
SPD = dict(quad=52, biped=50, bird=56, serpent=44, blob=34, bug=48, crab=40, floater=46, frog=42, golem=28, shroom=30, seal=30)
DROPS = dict(quad=['hide', 'meat'], biped=['hide', 'meat'], bird=['feather', 'meat'], serpent=['scale', 'meat'], blob=['gel'], bug=['shell'],
             crab=['shell', 'meat'], floater=['gel', 'dust'], frog=['gel', 'meat'], golem=['stone', 'dust'], shroom=['fiber', 'dust'], seal=['hide', 'meat'])
data = []; bad = 0; clipped = 0; HT0 = {}; SC0 = {}; TF = {}; big_clip = 0; big_bad = 0
# name, the box (wide, tall) the creature is drawn to fill, the frames drawn at that size, which of those frames set where its feet are
TIERS = (('m', (92, 60), (0, 1, 2, 3, 4, 7, 9), (0, 1)), ('p', (58, 37), (2, 4), (0, 1)), ('l', (116, 84), (11,), (0,)), ('x', (230, 132), (0,), (0,)))
import os
HD = os.environ.get('HD', '1') == '1'
only = sys.argv[1:] 
def bbox_(im_):
    a_ = np.array(im_)[..., 3] > 0; ys_ = np.where(a_.any(1))[0]; xs_ = np.where(a_.any(0))[0]
    return [int(xs_.min()), int(ys_.min()), int(xs_.max()) + 1, int(ys_.max()) + 1]

# ---- sculpted creatures (art_src/models): one 3D model each, drawn from the side, the front and the back for the world, and again,
# larger, turned three-quarters and with their fine detail on, for the cards.
SPOSE = [dict(), dict(breath=1), dict(t=0), dict(t=.25), dict(t=.5), dict(t=.75), dict(lunge=-.5), dict(lunge=1), dict(hurt=True), dict(lunge=-1), dict(lunge=.45)]
CARD_POSE = {0: dict(), 1: dict(breath=1), 2: dict(t=0), 3: dict(t=.25), 4: dict(t=.5), 7: dict(lunge=1), 9: dict(lunge=-1), 11: dict(), 13: dict()}
CARD_VIEW = {0: (30, 7), 1: (30, 7), 2: (30, 7), 3: (30, 7), 4: (30, 7), 7: (24, 6), 9: (26, 6), 11: (78, 4), 13: (-148, 7)}      # frame: how far it is turned to us, how far the camera looks down
SCM = {}; STS = {}
def sculpted(s, v, pal, P, vn, rows, card_cells, card_eye):
    global bad, big_bad, big_clip
    build = MODELS[s['id']]; Z = s['size']
    kw = dict(horn={3: 1.2, 4: 1.3}.get(v, 1.0), crest=ELEM[vn]['back'] if v == 3 else None, pattern={'bands': 'stripes', 'diamond': 'spots'}.get(P.get('pattern'), P.get('pattern')) if v == 1 else None, v=v)
    def rend(pk, W, H, sc, turn, tilt=0, lod=0, origin=None):
        m = Model(pal); build(m, Pose(lod=lod, **kw, **pk)); return render(m, W, H, sc, turn, tilt, origin, lod, shut=bool(pk.get('hurt')))
    if v == 0:
        im, _ = rend({}, 640, 640, 4.0, 0, origin=(320, 600)); b = bbox_(im); sc = (HEIGHT.get(s['id']) or Z * .8) / ((b[3] - b[1] - 2) / 4.0)
        for _ in range(2):
            im, _ = rend({}, Z * 3, Z * 3, sc, 0, origin=(Z * 1.5, Z * 3 - 4)); b = bbox_(im); sc *= (HEIGHT.get(s['id']) or Z * .8) / float(b[3] - b[1])
        SCM[s['id']] = sc
    sc = SCM[s['id']]
    while True:
        fr = [rend(pk, Z, Z, sc, 0)[0] for pk in SPOSE] + [rend(dict(t=0), Z, Z, sc, 90)[0], rend(dict(t=.5), Z, Z, sc, 90)[0], rend(dict(t=0), Z, Z, sc, -90)[0], rend(dict(t=.5), Z, Z, sc, -90)[0]]
        clip = False
        for im in fr:
            a = np.array(im)[..., 3]
            if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any(): clip = True
        if not clip or sc < SCM[s['id']] * .6: break
        sc *= .94
    if clip: print('CLIPPED', s['id'], v)
    rows.append(sheet(fr))
    for tn_, (bw_, bh_), fs_, an_ in TIERS:
        ref = fs_[0]; turn, tilt = (40, 7) if tn_ == 'x' else CARD_VIEW[ref]
        if v == 0:
            im, _ = rend(CARD_POSE[ref], 800, 800, 4.0, turn, tilt, 1, (400, 740)); b = bbox_(im); STS[(s['id'], tn_)] = 4.0 * min(bw_ / float(b[2] - b[0]), bh_ / float(b[3] - b[1]))
        ts = STS[(s['id'], tn_)]; Wc = int(bw_ * 3.0) + 40; Hc = int(bh_ * 2.0) + 40; cells_ = []
        for fi in fs_:
            turn, tilt = (40, 7) if tn_ == 'x' else CARD_VIEW[fi]
            im, info = rend(CARD_POSE[fi], Wc, Hc, ts, turn, tilt, 1, (Wc / 2.0, Hc - 14 - int(bh_ * .2))); a = np.array(im)[..., 3]
            if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any(): big_clip += 1; print('CLIPPED CARD ART', s['id'], v, tn_, fi)
            if info.get('lost', 0) > .012: big_bad += 1; print('FLOATING PIECE IN CARD ART', s['id'], v, tn_, fi, round(info['lost'], 3))
            if tn_ == 'x': card_eye.append(info['eye'])
            cells_.append(im)
        card_cells.setdefault(tn_, []).append(cells_)

OLD = {d['id']: d for d in json.load(open('../data/creatures.json'))} if only else {}      # `gen_creatures.py id id ...` redraws just those, and keeps the rest
for idx, s in enumerate(SPECIES):
    if only and s['id'] not in only:
        if s['id'] in OLD: data.append(OLD[s['id']])                # a species new to the list and not asked for is another run's to draw
        continue
    rows = []; vnames = []; card_cells = {}; card_eye = []
    for v in range(5):
        pal, P, vn = variant(s, v, idx); vnames.append(vn)
        if s['id'] in MODELS: sculpted(s, v, pal, P, vn, rows, card_cells, card_eye); continue
        if True:
            sc = P.get('scale', 1.0)
            want = HEIGHT.get(s['id'])
            if want and v == 0:
                # draw the common form to see how tall the plan makes it, then scale it to the listed height (two passes settle it)
                for _ in range(2):
                    P['scale'] = sc; a0 = np.array(draw(s['plan'], s['size'], pal, P, 'idle', 0))[..., 3]; ys0 = np.where(a0.any(1))[0]
                    sc *= want / float(ys0.max() - ys0.min() + 1)
                SC0[s['id']] = sc
            elif want: sc = SC0[s['id']]           # rarer forms use the same scale, so bigger horns still read as bigger
            while True:
                P['scale'] = sc; fr = []; clip = False
                for kind, t in FRAMES:
                    im = draw(s['plan'], s['size'], pal, P, kind, t); fr.append(im)
                    a = np.array(im)[..., 3]
                    if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any(): clip = True
                if not clip or sc < .6: break
                sc *= .94
            for bv, tt in ((False, 0.0), (False, .5), (True, 0.0), (True, .5)):
                im = face_view(s['plan'], s['size'], pal, P, bv, tt, fr[0]); fr.append(im)
                a_ = np.array(im)[..., 3]
                if a_[0].any() or a_[-1].any() or a_[:, 0].any() or a_[:, -1].any(): clipped += 1; print('CLIPPED VIEW', s['id'], v, 'back' if bv else 'front')
            for im in fr:
                n = components(im)
                if n != 1: bad += 1; print('FLOATING PIECE', s['id'], v, n, 'frame', fr.index(im))
            rows.append(sheet(fr))
            # ---- the same creature drawn again for the picture on its card. Not the sprite blown up: the body plan drawn afresh at the
            # size each kind of shot needs, so a card picture is always shown pixel for pixel. Four sizes (see TIERS): the standing
            # shots, the smaller animals at the back of a pack, the front view that fills the frame, and the close-up.
            if HD:
                if v == 0:
                    b0_ = bbox_(fr[0]); b1_ = bbox_(fr[11]); TF[s['id']] = {}
                    for tn_, (bw_, bh_), fs_, an_ in TIERS:
                        rb_ = b1_ if fs_[0] == 11 else b0_; TF[s['id']][tn_] = min(bw_ / float(rb_[2] - rb_[0]), bh_ / float(rb_[3] - rb_[1]))
                for tn_, box_, fs_, an_ in TIERS:
                    f_ = TF[s['id']][tn_]; zz_ = max(s['size'], int(round(s['size'] * f_))); plans.GM = 3.5 * max(1.0, f_); P2 = dict(P); P2['scale'] = sc * (s['size'] * f_) / zz_; side0 = None; cells_ = []
                    if any(fi >= 11 for fi in fs_) or 0 in fs_: side0 = draw(s['plan'], zz_, pal, P2, 'idle', 0)
                    if tn_ == 'x': card_eye.append(plans.LAST_FOCUS)                 # where its eye is in the close-up drawing
                    for fi in fs_:
                        im_ = side0 if fi == 0 else (draw(s['plan'], zz_, pal, P2, FRAMES[fi][0], FRAMES[fi][1]) if fi < 11 else face_view(s['plan'], zz_, pal, P2, fi >= 13, 0.0, side0))
                        a_ = np.array(im_)[..., 3]
                        if a_[0].any() or a_[-1].any() or a_[:, 0].any() or a_[:, -1].any(): big_clip += 1; print('CLIPPED CARD ART', s['id'], v, tn_, fi)
                        lab_, n_ = ndimage.label(a_ > 0, structure=np.ones((3, 3)))
                        if n_ > 1:                                   # a stray pixel off the end of a whisker: nothing may float, so only the creature itself is kept
                            sz_ = ndimage.sum(a_ > 0, lab_, range(1, n_ + 1)); keep_ = int(np.argmax(sz_)) + 1; lost_ = float(sz_.sum() - sz_.max()) / float(sz_.sum())
                            if lost_ > .012: big_bad += 1; print('FLOATING PIECE IN CARD ART', s['id'], v, tn_, fi, round(lost_, 3))
                            arr_ = np.array(im_); arr_[lab_ != keep_] = 0; im_ = Image.fromarray(arr_, 'RGBA')
                            if fi == 0: side0 = im_
                        cells_.append(im_)
                    card_cells.setdefault(tn_, []).append(cells_)
                plans.GM = 3.5
    # the box the creature actually occupies, over every form and its standing frames: cards and health bars use it
    zz = s['size']; ub = [zz, zz, 0, 0]
    for r_ in rows:
        for f_ in range(6):
            a_ = np.array(r_.crop((f_ * zz, 0, f_ * zz + zz, zz)))[..., 3]; ys_, xs_ = np.where(a_ > 0)
            ub = [min(ub[0], int(xs_.min())), min(ub[1], int(ys_.min())), max(ub[2], int(xs_.max()) + 1), max(ub[3], int(ys_.max()) + 1)]
    sh = Image.new('RGBA', (rows[0].width, rows[0].height * 5))
    for i, r in enumerate(rows): sh.paste(r, (0, i * r.height))
    sh.save(f"{OUT}/{s['id']}.png")
    art = {}
    for tn_, box_, fs_, an_ in TIERS:
        if tn_ not in card_cells: continue
        U = [10 ** 6, 10 ** 6, 0, 0]
        for cells_ in card_cells[tn_]:
            for im_ in cells_: b_ = bbox_(im_); U = [min(U[0], b_[0]), min(U[1], b_[1]), max(U[2], b_[2]), max(U[3], b_[3])]
        cw_, ch_ = U[2] - U[0], U[3] - U[1]; sh_ = Image.new('RGBA', (cw_ * len(fs_), ch_ * 5), (0, 0, 0, 0)); anc = []
        for v_, cells_ in enumerate(card_cells[tn_]):
            A = [10 ** 6, 10 ** 6, 0, 0]
            for ci_, im_ in enumerate(cells_):
                sh_.paste(im_.crop(tuple(U)), (ci_ * cw_, v_ * ch_))
                if ci_ in an_: b_ = bbox_(im_); A = [min(A[0], b_[0]), min(A[1], b_[1]), max(A[2], b_[2]), max(A[3], b_[3])]
            anc.append([A[0] - U[0], A[1] - U[1], A[2] - A[0], A[3] - A[1]])
        os.makedirs(f'../assets/cards_{tn_}', exist_ok=True); sh_.save(f"../assets/cards_{tn_}/{s['id']}.png")
        art[tn_] = dict(w=cw_, h=ch_, f=list(fs_), a=anc)
        if tn_ == 'x':                                                       # the eye, or failing one the upper front of the creature, where a head is
            art[tn_]['e'] = [[round(card_eye[v_][0] - U[0], 1), round(card_eye[v_][1] - U[1], 1)] if card_eye[v_] else [round(anc[v_][0] + anc[v_][2] * .78, 1), round(anc[v_][1] + anc[v_][3] * .3, 1)] for v_ in range(5)]
    t = s['tier']; sizem = {32: .85, 48: 1.0, 64: 1.25, 96: 1.25}[s['size']]
    data.append(dict(art=art, id=s['id'], name=s['name'], biome=s['biome'], plan=s['plan'], size=s['size'], tier=t, temper=s['temper'],
                     attack=s['attack'], element=s['element'], ability=s['ability'], blurb=s['blurb'], variants=vnames,
                     hp=int(HP[t] * sizem), atk=ATK[t], spd=int(SPD[s['plan']] * (1.1 if s['size'] == 32 else 1.0)), value=VAL[t],
                     drops=DROPS[s['plan']], flying=s['plan'] == 'floater', boss=s['tier'] == 6, box=[ub[0], ub[1], ub[2] - ub[0], ub[3] - ub[1]]))
os.makedirs('../data', exist_ok=True)
if os.environ.get('PART'): json.dump([d for d in data if d['id'] in only], open(os.environ['PART'], 'w'))      # one of several runs side by side: merge_parts.py joins them
else: json.dump(data, open('../data/creatures.json', 'w'), indent=1)
print(len(data), 'species,', len(data) * 5, 'creature forms, floating pieces:', bad, 'clipped views:', clipped, 'card art clipped:', big_clip, 'card art floating:', big_bad)
