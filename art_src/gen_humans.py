"""People, sculpted.

REFERENCE (what a person in this game should look like, written before building):
  The townsfolk and the tamer of a small-sprite shop-and-adventure game, in the manner of Moonlighter's Will or the farmers of
  Stardew: about two and a half heads tall. The HEAD is the character: large, round, a little wider than deep, with a soft jaw,
  two tall dark eyes set low and wide with the colour of the iris under the lid, short brows, a small mouth, a flush on the cheek,
  ears at eye height. HAIR has a silhouette of its own (a fringe that breaks over the brow, a mass at the back, tufts or a tail
  that leave the outline of the skull) and is lit as a volume: a light crown, a dark underside. The BODY is compact: sloped
  shoulders a little narrower than the head, a torso that tapers to the belt, short sturdy legs, boots with a toe that points the
  way the figure faces. CLOTHES are layered and readable in three or four colours: a shirt, something over it (vest, coat, apron,
  robe), a belt with a buckle, a scarf or collar at the neck. Two arms, two legs, two eyes, two ears, from every side. Nothing
  floats. Lit from the upper left, five tones a material, a line round the figure tinted by what it borders.

Every figure is built once, in three dimensions (see sculpt.py), and drawn from the side, the front and the back, so the three
facings agree. Frames are 32 x 40 with the feet on row 37; a sheet is 17 poses across and 3 facings down (side, front, back).

The tamer comes in layers, which the game lays over one another and colours to the player's look (see src/looks.gd):
  hero_body_<0..6>.png     head, torso and legs in each body armour (0: the tamer's own clothes), bald and without arms
  hero_arms.png            arms for the same, for where the tamer is shown standing (in the world the game draws the arms)
  hero_hair_<style>.png    each hairstyle; hero_hair_<style>_low.png is what shows of it under a helm
  hero_beard_<style>.png, hero_helm_<1..6>.png, hero_boots_<1..6>.png
Every colour a look can change is drawn in a KEY colour. data/humans.json lists the keys, the tones of every swatch a look can
choose, and where the shoulders are in each frame. Townsfolk are drawn whole, in their own colours."""
import os, sys, json, math
import numpy as np
from PIL import Image
from scipy import ndimage
from sculpt import *
from forge import rgb, ramp, outline_of, shade

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/actors'); W, H = 32, 40; ORIGIN = (16.0, 37.5)
POSES = [('idle', 0), ('idle', .5)] + [('run', i / 6) for i in range(6)] + [('dash', 0), ('hurt', 0), ('atk', 0), ('atk', 1), ('guard', 0), ('chan', 0), ('chan', 1), ('work', 0), ('work', 1)]
TURN = (0.0, 90.0, -90.0)                                   # side (facing right), front, back
INK = '#241a26'
SCALE = 1.2                                                 # pixels to a unit of the figure: people stand about 32 px tall in their 32 x 40 frame

# key colours: what each changeable part is drawn in. They are also the default look.
KEY = dict(skin='#f0c29c', hair='#a8502a', eye='#3f6fb0', shirt='#efe4c8', coat='#b8482a', legs='#3a5466', boot='#6a4630', scarf='#2f8a84', trim='#e8b230', belt='#7a5232', hat='#5f7a52')
OUTFITS = ['vest', 'tunic', 'coat', 'dress']               # what the tamer can wear when no armour is on
HATS = ['none', 'cap', 'straw', 'bandana', 'hood']
ARMOUR = [None, ('#8a5a34', '#c89a5a', '#5a3a22'), ('#9aa2b0', '#5a6270', '#d8dee8'), ('#9aa2b0', '#e8b230', '#fff2b0'), ('#6ad0d8', '#e8fbff', '#2a8a98'), ('#cfd8f0', '#8ab0ff', '#ffffff'), ('#3a2a6a', '#c8a8ff', '#f0e8ff')]
BOOTS = [None, '#7a5230', '#8a92a0', '#b89a3a', '#4ab8c4', '#b8c4e4', '#4a3a8a']
HAIRS = ['short', 'messy', 'pony', 'long', 'bob', 'bun', 'braid', 'curly', 'crest', 'swept', 'twin', 'bald']
BEARDS = ['none', 'short', 'full']

def tone(h, k):
    """One of the five tones a material is drawn in (0 darkest .. 4 lightest), so a mark stays inside its material's own colors."""
    return '#%02x%02x%02x' % tuple(ramp(rgb(h), 5)[k])

def rig(pose, t):
    bob = 0.0; lean = 0.0; crouch = 0.0; tilt = 0.0; step = None
    if pose == 'idle': bob = -.5 if t >= .5 else 0.0
    elif pose == 'run': step = t; lean = 8.0; bob = -abs(math.sin(t * TAU)) * .9 + .3
    elif pose == 'dash': lean = 24.0; crouch = 1.2
    elif pose == 'hurt': lean = -12.0; tilt = -8.0; crouch = .5
    elif pose == 'atk': lean = 9.0 if t < .5 else 15.0; crouch = .6 if t < .5 else .9
    elif pose == 'guard': lean = 4.0; crouch = .9
    elif pose == 'chan': bob = -.5 if t >= .5 else 0.0; lean = -3.0
    elif pose == 'work': lean = 11.0; bob = -.5 if t >= .5 else 0.0
    return dict(bob=bob, lean=lean, crouch=crouch, tilt=tilt, step=step, pose=pose, t=t)

class Fig:
    """One person in one pose: the joints, and the sculpture being built on them."""
    def __init__(s, o, pose, t, face):
        s.o = o; s.c = {**KEY, **o.get('col', {})}; s.face = face; s.g = rig(pose, t); s.pose = pose; s.t = t
        s.m = Model({'body': s.c['skin'], 'eye': INK}); s.fem = o.get('build') == 'f'; s.wide = o.get('wide', 0.88 if s.fem else 1.0)
        s.hip = 7.6 - s.g['crouch'] + s.g['bob']; s.Rl = euler(0, -s.g['lean'], 0); s.Rh = euler(0, -s.g['lean'] * .35 + s.g['tilt'], 0)
        s.hc = s.up(0.6, 12.5); s.HR = (5.1, 5.3, 6.0)
    def up(s, x, y, z=0.0): return V(0, s.hip, 0) + s.Rl @ V(x, y, z)                    # a point on the trunk, measured from the hips
    def hd(s, x, y, z=0.0): return s.hc + s.Rh @ V(x, y, z)                              # a point on the head, measured from its middle
    def shoulder(s, z): return s.up(0, 6.0, z * 4.0 * s.wide)

    # ------------------------------------------------------------ legs
    def legs(s, boots=0, skirt=False):
        m, c, g, pose = s.m, s.c, s.g, s.pose; bc = BOOTS[boots] if boots else c['boot']
        for z in (-1, 1):
            hipj = V(z * .35, s.hip - .4, z * 2.4 * s.wide); foot = V(0.2 + z * .9, 0, z * 2.5 * s.wide)      # the near foot a little forward: from the side there are two legs to see
            if g['step'] is not None:
                a = (g['step'] + (0 if z > 0 else .5)) * TAU; foot = foot + V(math.cos(a) * 3.3, max(0.0, math.sin(a)) * 2.3, 0)
            elif pose == 'dash': foot = foot + V(-2.8 if z > 0 else -5.4, .8 if z > 0 else 2.2, 0)
            elif pose == 'atk': foot = foot + V(3.0 if z > 0 else -2.6, 0, 0)
            elif pose == 'guard': foot = foot + V(1.8 if z > 0 else -1.8, 0, 0)
            elif pose == 'hurt': foot = foot + V(1.6 if z > 0 else -.8, 0, 0)
            ankle = foot + V(-.5, 2.5, 0); d = np.linalg.norm((ankle - hipj)[:2]); knee = ik(hipj, ankle, max(d * .52, 2.3), max(d * .52, 2.3), 1)
            pt = m.part(); m.limb(hipj, knee, 1.95, 1.8, c['legs'], pt); m.limb(knee, ankle + V(0, .6, 0), 1.8, 1.7, c['legs'], pt)
            bp = m.part(); tall = 1.2 if boots >= 2 else 0.0
            m.limb(ankle + V(0, .5 + tall, 0), foot + V(-.2, 1.0, 0), 1.95, 1.95, bc, bp); m.ell(foot + V(1.2, .95, 0), (2.5, 1.15, 1.85), bc, part=bp)
            if boots >= 3: m.ell(ankle + V(.2, 1.3 + tall, 0), (2.1, .6, 2.05), ARMOUR[boots][1], part=bp)          # a band at the top of a fine boot

    # ------------------------------------------------------------ torso
    def torso(s):
        m, c, g, o = s.m, s.c, s.g, s.o; wide = s.wide; outfit = o.get('outfit', 'vest'); R = s.Rl; P = []; tier = int(outfit[1]) if outfit[0] == 'a' and outfit[1:].isdigit() else 0
        main = c['shirt']; sh_col = c['shirt']
        if outfit == 'vest': P = [where(lambda Pp, N: ~((np.abs(Pp[:, 2]) < 1.35) & (N[:, 0] > .1)), c['coat'])]
        elif outfit in ('tunic', 'dress', 'robe'): main = c['coat']; sh_col = c['coat']
        elif outfit == 'coat': P = [where(lambda Pp, N: ~((np.abs(Pp[:, 2]) < 1.2) & (N[:, 0] > .1)), c['coat'])]; sh_col = c['coat']
        elif outfit == 'apron': P = [where(lambda Pp, N: (np.abs(Pp[:, 2]) < 2.9) & (N[:, 0] > .25) & (Pp[:, 1] < s.hip + 5.2), c['coat'])]
        elif tier: a = ARMOUR[tier]; main = a[0]; sh_col = a[0] if tier == 1 else a[1]
        body = m.ell(s.up(0.1, 3.7), (3.8, 4.3, 4.6 * wide), main, R, paint=P)
        if s.fem: m.ell(s.up(1.5, 4.7), (2.7, 1.9, 3.5 * wide), main, R, paint=P, part=body)                         # a woman's build: narrower at the shoulder, fuller at the chest, wider at the hip
        m.ell(s.up(0.0, .9), (3.2, 1.6, (4.75 if s.fem else 4.1) * wide), c['legs'], part=body)                      # the seat
        if tier:
            a = ARMOUR[tier]
            if tier == 1:                                                                                            # leather: a strap across the chest, stitched down the front
                m.line(s.up(3.4, 6.2, -2.6), s.up(3.8, 2.2, 2.8), R @ V(1, 0, 0), a[2]); m.dot(s.up(3.9, 4.4, 0), R @ V(1, 0, 0), a[1])
            else:                                                                                                    # plate: a breast piece, a band at the waist, pauldrons
                m.ell(s.up(1.1, 4.6), (3.0, 2.6, 3.8 * wide), a[0], R, part=body); m.ell(s.up(0, 2.2), (3.9, .7, 4.55 * wide), a[1], R, part=body)
                m.dot(s.up(4.1, 4.9, 0), R @ V(1, 0, 0), a[2]); m.dot(s.up(-3.7, 4.9, 0), R @ V(-1, 0, 0), a[1])
                if tier >= 4: m.dot(s.up(4.0, 3.6, 1.2), R @ V(1, 0, 0), a[2]); m.dot(s.up(4.0, 3.6, -1.2), R @ V(1, 0, 0), a[2])
            for z in (-1, 1):
                if tier >= 2: m.ell(s.up(0, 6.3, z * 4.3 * wide), (2.3, 1.9, 2.2), a[1], R, part=body)
                else: m.ball(s.shoulder(z), 1.9, a[0], part=body)
        else:
            for z in (-1, 1): m.ball(s.shoulder(z), 1.9, sh_col, part=body)
        if outfit in ('dress', 'robe'):                                                                              # a skirt to the shin, or a robe to the ankle
            low = 2.2 if outfit == 'dress' else 1.2; flare = 4.6 if outfit == 'dress' else 3.9
            m.ell(V(0.1, low - .4, 0), (flare * .86, s.hip + 3.2 - low, (flare + .7) * wide), c['coat'], part=body, cut=(low, s.hip + 1.2))
            m.ell(V(0.1, low - .4, 0), (flare * .86 + .25, s.hip + 3.2 - low, (flare + .95) * wide), c['shirt'] if outfit == 'dress' else c['trim'], part=body, cut=(low, low + .9))      # the hem
        if outfit == 'tunic': m.ell(s.up(0.1, .5), (3.2, 1.7, 4.6 * wide), c['coat'], R, part=body)                  # the hem of the tunic, over the hips
        if outfit == 'coat':                                                                                         # the skirts of a long coat, behind and to the sides
            m.ell(s.up(-.9, -.6), (2.6, 3.4, 4.7 * wide), c['coat'], R, part=body)
        if outfit == 'apron': m.ell(s.up(2.0, -.6), (1.3, 3.0, 3.0), c['coat'], R, part=body)
        bc = c['trim'] if outfit == 'robe' else c['belt']
        m.ell(s.up(0.0, 1.55), (3.85, .62, (4.45 if outfit not in ('dress', 'robe') else 4.2) * wide), bc, R, part=body)      # the belt
        if not tier or tier == 1: m.dot(s.up(3.85, 1.55, 0), R @ V(1, 0, 0), c['trim'])                              # its buckle
        neck = o.get('neck', 'scarf')
        if neck == 'scarf':                                                                                          # knotted at the front, one end hanging
            sc = m.ell(s.up(0.3, 7.3), (3.7, 1.45, 3.9), c['scarf'], R); m.ball(s.up(3.4, 6.6, 1.3), 1.0, c['scarf'], part=sc); m.limb(s.up(3.5, 6.2, 1.5), s.up(3.9, 3.8, 1.9), .95, .6, c['scarf'], sc)
        elif neck == 'collar':
            for z in (-1, 1): m.ell(s.up(1.6, 7.0, z * 1.6), (1.6, .9, 1.5), c['shirt'], R, part=body)
        if o.get('cape'):                                                                                            # hangs from the shoulders to the knee
            fl = {'run': 1.2, 'dash': 3.0}.get(s.pose, 0.0)
            m.ell(s.up(-2.6 - fl * .6, 2.2), (1.3, 5.6, 4.6 * wide), o['cape'], euler(0, -g['lean'] - 8 - fl * 10, 0))
        if o.get('satchel'):                                                                                         # the deck box on the hip
            m.box(s.up(.4, .2, 4.4 * wide), (1.4, 1.5, .9), '#6a4ab0', R, part=body); m.dot(s.up(.4, .4, 5.3 * wide), V(0, 0, 1), c['trim'])

    # ------------------------------------------------------------ arms
    def arms(s):
        m, c, g, pose, t, o = s.m, s.c, s.g, s.pose, s.t, s.o; outfit = o.get('outfit', 'vest'); sl = c['coat'] if outfit in ('tunic', 'dress', 'robe', 'coat') else c['shirt']
        rr = 1.55 if outfit != 'robe' else 1.9; s.hands = {}
        for z in (-1, 1):
            S = s.shoulder(z) + V(0, -.2, z * .6); near = z > 0
            Hd = s.up(-.2, .3, z * 5.4 * s.wide)                                                                     # hanging at the side
            if g['step'] is not None: a = (g['step'] + (.5 if near else 0)) * TAU; Hd = s.up(.3 + math.cos(a) * 2.8, .9 + abs(math.cos(a)) * .9, z * 5.2 * s.wide)
            elif pose == 'dash': Hd = s.up(-3.6, 2.6, z * 4.8 * s.wide)
            elif pose == 'hurt': Hd = s.up(1.2, 3.4, z * 6.0 * s.wide)
            elif pose == 'atk': Hd = (s.up(-2.4, 4.6, z * 5.0) if t < .5 else s.up(5.6, 5.4, z * 3.6)) if near else s.up(1.6, 2.2, z * 5.0)
            elif pose == 'guard': Hd = s.up(3.8, 5.2, z * 3.4) if near else s.up(2.4, 3.0, z * 4.6)
            elif pose == 'chan': Hd = s.up(3.2, 8.4 + (1.0 if t >= .5 else 0), z * 3.8)
            elif pose == 'work': Hd = s.up(4.4, 3.0 + (1.4 if (t >= .5) == near else 0), z * 3.2)
            mid = (S + Hd) / 2; bend = max(0.0, 4.6 - np.linalg.norm(Hd - S) / 2); el = mid + V(-.9, -.5, z * .7) * (bend * .55 + .25)
            pt = m.part(); m.limb(S, el, rr, rr * .92, sl, pt); m.limb(el, Hd + (el - Hd) * .22, rr * .92, rr * .85, sl, pt); m.ball(Hd, 1.35, c['skin'], part=pt); s.hands[z] = Hd

    # ------------------------------------------------------------ head
    def head(s):
        m, c, pose = s.m, s.c, s.pose; R = s.HR; Rh = s.Rh; hc = s.hc
        m.limb(s.up(0.1, 7.0), hc + V(0, -4.2, 0), 1.35, 1.25, c['skin'])                                            # neck
        hd = m.ell(hc, R, c['skin'], Rh); m.ell(s.hd(.7, -2.7), (4.0, 3.0, 4.7), c['skin'], Rh, part=hd)             # the skull, and the jaw
        for z in (-1, 1): m.ell(s.hd(-.4, -1.0, z * 5.85), (1.0, 1.3, .8), c['skin'], part=hd)                       # ears
        m.ball(s.hd(5.1, -1.6, 0), .75, c['skin'], part=hd)                                                          # the nose: only the side view sees it
        ex = .80 if s.face else .62                                                                                  # seen from the side the eye sits a little further round, or it is lost on the edge of the face
        for z in (-1, 1):
            q, n = m.on(hc, R, Rh @ V(ex, -.26, z * (.50 if s.face else .78)), Rh); brow = tone(c['hair'], 1) if s.o.get('hair') != 'bald' else tone(c['skin'], 0); INK = s.o.get('glow', '#241a26')
            if pose == 'hurt':
                for dz in (0, 1.0): m.dot(q + V(0, 0, z * dz), n, INK)
            else:
                for dz in (0, 1.0): m.dot(q + V(0, .5, z * dz), n, INK); m.dot(q + V(0, -.5, z * dz), n, c['eye'] if dz == 0 else INK)
                for dz in (.5, 1.5): m.dot(q + V(0, 2.0, z * dz), n, brow)
            qc, nc = m.on(hc, R, Rh @ (V(.72, -.52, z * .62) if s.face else V(.5, -.56, z * .86)), Rh)
            if s.o.get('blush', True): m.dot(qc, nc, '#e89a8c')                           # a flush on the cheek
        q, n = m.on(hc, R, Rh @ (V(1, -.66, 0) if s.face else V(.84, -.62, .56)), Rh); m.dot(q, n, '#a85c54')           # the mouth
        if s.o.get('beard', 'none') != 'none': s.beard(hd)
        return hd

    def beard(s, hd):
        m, c, K = s.m, s.c, s.c['hair']; st = s.o['beard']
        if st == 'short':                                                                                            # close to the jaw: the lower face is the colour of the hair
            m.ell(s.hd(.9, -3.0), (3.95, 2.75, 4.75), K, s.Rh, part=hd, cut=(None, s.hc[1] - 2.6))
        else:                                                                                                        # a full beard, down onto the chest
            m.ell(s.hd(1.0, -3.2), (4.1, 3.0, 4.9), K, s.Rh, part=hd, cut=(None, s.hc[1] - 2.2)); m.ell(s.hd(1.6, -5.4), (2.9, 2.6, 3.4), K, s.Rh, part=hd)
        q, n = m.on(s.hc, s.HR, s.Rh @ V(1, -.66, 0), s.Rh); m.dot(q + V(.4, 0, 0), n, '#a85c54')

    # ------------------------------------------------------------ hair
    def hair(s, low=False):
        m, K, st, pose, t = s.m, s.c['hair'], s.o.get('hair', 'short'), s.pose, s.t; hc = s.hc; Rh = s.Rh; hd = s.hd
        if st == 'bald': return
        cut = (hc[1] + .4) if low else None                                                                          # under a helm only what hangs below the rim is seen
        sw = math.sin(t * TAU) * 1.2 if pose == 'run' else (2.8 if pose == 'dash' else (.5 if pose in ('atk', 'guard') else 0))       # how far what hangs is thrown back
        def crown(brow=2.2, nape=-3.8, back=-2.9, puff=0.0):
            top = m.ell(hd(-.4, 1.0 + puff * .4), (5.8 + puff * .3, 5.5 + puff, 6.5 + puff * .3), K, Rh, cut=(hc[1] + brow, cut))
            m.ell(hd(back - .8, -.2), (4.0, 5.7, 6.45 + puff * .3), K, Rh, part=top, cut=(hc[1] + nape, cut)); return top
        def fringe(top, pieces):
            for z, x, y, r in pieces: m.ell(hd(x, y, z * 2.9), (1.5, r, 2.3), K, Rh, part=top, cut=(None, cut))
        if st == 'short':
            top = crown(); fringe(top, ((-1, 3.5, 2.7, 1.5), (1, 3.7, 2.4, 1.9), (0, 4.5, 3.0, 1.3)))
        elif st == 'messy':                                                                                          # a crop that will not lie down: tufts every way
            top = crown(puff=.3); fringe(top, ((-1, 3.6, 2.6, 1.8), (1, 3.4, 2.8, 1.5), (0, 4.4, 2.6, 1.7)))
            for (x, y, z, dx, dy, dz) in ((-1.0, 5.4, 1.6, .4, 2.6, 1.0), (1.4, 5.2, -1.4, 1.6, 2.2, -.8), (-3.2, 4.6, -1.0, -1.8, 2.2, -.6), (-5.2, 1.6, 2.4, -2.2, .8, 1.0), (-5.4, -1.0, -2.2, -2.2, -.6, -1.0), (2.4, 4.6, 3.2, 1.2, 1.8, 1.6)):
                m.limb(hd(x, y, z), hd(x + dx, y + dy, z + dz), 1.5, .25, K, top)
        elif st == 'pony':
            top = crown(); fringe(top, ((-1, 3.5, 2.7, 1.5), (1, 3.7, 2.4, 1.9), (0, 4.5, 3.0, 1.3)))
            m.chain([hd(-5.2, 1.4), hd(-7.0 - sw * .3, .4), hd(-7.6 - sw, -3.2), hd(-7.0 - sw * 1.6, -6.0)], [1.3, 1.7, 1.4, .4], K, part=top); m.ball(hd(-5.5, 1.3), 1.05, s.c['trim'])
        elif st == 'long':                                                                                           # down past the shoulders, parted in the middle
            top = crown(brow=2.6); fringe(top, ((-1, 3.4, 2.2, 2.0), (1, 3.4, 2.2, 2.0)))
            m.ell(hd(-3.0 - sw * .4, -4.4), (3.4, 6.2, 6.2), K, euler(0, -sw * 6, 0), part=top, cut=(None, cut))
            for z in (-1, 1): m.limb(hd(1.4, 1.0, z * 5.6), hd(1.0 - sw * .3, -6.4, z * 5.2), 1.5, 1.0, K, top)
        elif st == 'bob':                                                                                            # to the chin, rounded, with a full fringe
            top = crown(brow=1.5, nape=-4.6, puff=.2); fringe(top, ((-1, 3.7, 2.0, 1.7), (1, 3.7, 2.0, 1.7), (0, 4.4, 2.3, 1.5)))
            for z in (-1, 1): m.ell(hd(.4, -2.2, z * 5.5), (2.3, 3.4, 1.7), K, Rh, part=top, cut=(None, cut))
        elif st == 'bun':                                                                                            # drawn up into a knot at the back of the crown
            top = crown(brow=2.5); fringe(top, ((1, 3.6, 2.8, 1.4), (-1, 3.6, 2.8, 1.4)))
            if not low: m.ball(hd(-3.6, 5.6), 2.5, K, part=top); m.ell(hd(-3.0, 4.2), (1.7, .7, 1.7), s.c['trim'], Rh, part=top)
        elif st == 'braid':                                                                                          # one long plait down the back
            top = crown(brow=2.3); fringe(top, ((-1, 3.5, 2.6, 1.6), (1, 3.6, 2.5, 1.8), (0, 4.4, 2.9, 1.3)))
            pts = [hd(-5.4, -1.0), hd(-6.4 - sw * .4, -3.6), hd(-6.2 - sw * .9, -6.4), hd(-6.4 - sw * 1.4, -9.0), hd(-6.0 - sw * 1.8, -11.2)]
            for i in range(len(pts) - 1): m.ball((pts[i] + pts[i + 1]) / 2, 1.55 - i * .2, K, part=top)
            m.ball(pts[-1], .95, s.c['trim'], part=top); m.ball(pts[-1] + V(0, -1.2, 0), .8, K, part=top)
        elif st == 'curly':                                                                                          # a round cloud of curls
            top = crown(brow=2.6, puff=1.1, nape=-3.2)
            if not low:
                for i in range(12):
                    a = i * TAU / 12; b = .5 + .5 * math.sin(i * 2.4)
                    m.ball(hd(-.6 + math.cos(a) * 3.2 * b - 1.0, 4.2 + b * 1.6, math.sin(a) * 5.4), 2.2, K, part=top)
            for z in (-1, 1): m.ball(hd(-1.2, .2, z * 6.0), 2.3, K, part=top); m.ball(hd(-4.4, -1.6, z * 3.6), 2.4, K, part=top)
            fringe(top, ((-1, 3.8, 3.2, 1.5), (1, 3.8, 3.2, 1.5), (0, 4.6, 3.4, 1.3)))
        elif st == 'crest':                                                                                          # shaved at the sides, a ridge standing along the top
            sides = m.ell(hd(-.6, .6), (5.35, 5.2, 6.12), tone(K, 1), Rh, cut=(hc[1] + 1.2, cut))
            if not low:
                for i, x in enumerate((3.4, 1.6, -.2, -2.0, -3.8)): m.limb(hd(x, 4.4 - abs(i - 1.6) * .25, 0), hd(x - .6, 8.0 - abs(i - 1.6) * .7, 0), 1.6, .5, K, sides)
        elif st == 'swept':                                                                                          # brushed over to one side, short at the back
            top = crown(brow=2.4, nape=-3.2); m.ell(hd(2.6, 3.6, 2.2), (3.2, 2.0, 4.2), K, euler(20, 0, 0) @ Rh, part=top, cut=(None, cut))
            m.limb(hd(4.0, 2.6, 4.4), hd(4.6, .2, 5.4), 1.5, .5, K, top); fringe(top, ((-1, 3.4, 3.0, 1.2),))
        elif st == 'twin':                                                                                           # two tails, tied high at the sides
            top = crown(brow=2.2); fringe(top, ((-1, 3.6, 2.4, 1.7), (1, 3.6, 2.4, 1.7), (0, 4.5, 2.8, 1.4)))
            for z in (-1, 1):
                m.chain([hd(-2.0, 2.6, z * 6.0), hd(-3.0 - sw * .4, .6, z * 7.6), hd(-3.2 - sw, -3.4, z * 7.8), hd(-2.8 - sw * 1.5, -6.4, z * 7.2)], [1.3, 1.8, 1.5, .4], K, part=top)
                m.ball(hd(-2.0, 2.6, z * 6.1), 1.0, s.c['trim'], part=top)

    # ------------------------------------------------------------ what is worn on the head
    def helm(s, tier):
        m = s.m; hc = s.hc; Rh = s.Rh; hd = s.hd; a = ARMOUR[tier]
        if tier == 1:                                                                                                # a leather cap with a rolled brim
            cap = m.ell(hd(-.3, .9), (5.9, 5.6, 6.6), a[0], Rh, cut=(hc[1] + 1.6, None)); m.ell(hd(-.3, 1.9), (6.1, .8, 6.8), a[2], Rh, part=cap)
        elif tier in (2, 3):                                                                                         # an iron helm, open at the face; the gilt one has a crest
            tr = a[1]; dome = m.ell(hd(-.3, .9), (6.0, 5.7, 6.7), a[0], Rh, cut=(hc[1] + 1.2, None)); m.ell(hd(-.3, 1.5), (6.2, .8, 6.9), tr, Rh, part=dome)
            m.ell(hd(-2.6, -.6), (4.4, 5.4, 6.6), a[0], Rh, part=dome, cut=(hc[1] - 3.4, hc[1] + 1.4))                # the back and the cheeks
            m.limb(hd(5.4, 1.4), hd(5.5, -1.0), .7, .55, tr, dome)                                                   # the nasal
            if tier == 3:
                for i, x in enumerate((2.6, .8, -1.0, -2.8, -4.4)): m.limb(hd(x, 5.6, 0), hd(x - .8, 8.6 - abs(i - 1.5) * .5, 0), 1.3, .5, '#c8392e', dome)
        elif tier == 4:                                                                                              # a prism circlet: the hair still shows
            m.ell(hd(-.2, 2.1), (5.95, .75, 6.65), a[1], Rh); q = hd(5.6, 2.3); m.dot(q, Rh @ V(1, 0, 0), '#78f0ff'); m.dot(q + V(0, 1, 0), Rh @ V(1, 0, 0), '#ff9ae8')
        elif tier == 5:                                                                                              # moonsilver, winged
            dome = m.ell(hd(-.3, .9), (6.0, 5.7, 6.7), a[0], Rh, cut=(hc[1] + 1.2, None)); m.ell(hd(-.3, 1.5), (6.2, .8, 6.9), a[1], Rh, part=dome)
            m.ell(hd(-2.6, -.6), (4.4, 5.4, 6.6), a[0], Rh, part=dome, cut=(hc[1] - 3.4, hc[1] + 1.4))
            for z in (-1, 1):
                for k in range(3): m.limb(hd(-1.0 - k * .9, 2.4, z * 6.4), hd(-3.0 - k * 1.4, 7.6 - k * 1.5, z * 7.6), 1.1, .25, a[2] if k == 0 else a[0], dome)
        elif tier == 6:                                                                                              # a starglass crown
            band = m.ell(hd(-.2, 2.3), (5.95, 1.2, 6.65), a[0], Rh); m.ell(hd(-.2, 1.5), (6.05, .5, 6.75), a[1], Rh, part=band)
            for i in range(8):
                an = i * TAU / 8 + .2; m.limb(hd(math.cos(an) * 5.6, 3.0, math.sin(an) * 6.3), hd(math.cos(an) * 5.9, 5.6, math.sin(an) * 6.6), .9, .2, a[1] if i % 2 else a[0], band)
            m.dot(hd(5.7, 2.5), Rh @ V(1, 0, 0), '#ffffff')

    def hat(s):
        m, o = s.m, s.o; h = o.get('hat'); hc = s.hc; Rh = s.Rh; hd = s.hd
        if not h: return
        col = o.get('hatcol', '#e0c070'); band = o.get('hatband', s.c['trim'])
        if col == 'key': col = s.c['hat']
        if h == 'straw':
            brim = m.ell(hd(-.2, 2.9), (8.6, .75, 9.0), col, Rh); m.ell(hd(-.3, 3.2), (5.2, 3.6, 5.6), col, Rh, part=brim, cut=(hc[1] + 3.0, None)); m.ell(hd(-.3, 3.6), (5.3, .6, 5.7), band, Rh, part=brim)
        elif h == 'cap':
            cap = m.ell(hd(-.5, 1.2), (5.9, 5.3, 6.5), col, Rh, cut=(hc[1] + 2.3, None)); m.ell(hd(5.0, 2.7), (3.0, .6, 4.2), col, Rh, part=cap); m.ball(hd(-.5, 6.5), .8, band, part=cap)
        elif h == 'wizard':
            brim = m.ell(hd(-.2, 2.8), (8.0, .75, 8.4), col, Rh); m.chain([hd(-.3, 3.0), hd(-.6, 5.4), hd(-1.4, 7.4), hd(-2.8, 8.7)], [5.2, 3.6, 2.0, .5], col, part=brim); m.ell(hd(-.3, 3.7), (5.25, .7, 5.3), band, Rh, part=brim)
        elif h == 'hood':
            hood = m.ell(hd(-.4, 1.0), (5.95, 5.7, 6.7), col, Rh, cut=(hc[1] + 2.3, None))                             # over the crown, down to the brow
            m.ell(hd(-2.6, .2), (4.9, 6.0, 6.85), col, Rh, part=hood, cut=(hc[1] - 4.6, None))                         # round the back and the sides, open at the face
            m.limb(hd(-4.6, 5.0), hd(-7.0, 6.4), 1.6, .4, col, hood)
        elif h == 'bandana':
            bd = m.ell(hd(-.2, 2.6), (5.75, 1.5, 6.4), col, Rh); m.limb(hd(-5.4, 2.4), hd(-7.4, 1.0, 1.0), .9, .4, col, bd); m.limb(hd(-5.4, 2.4), hd(-7.0, .2, -1.0), .9, .4, col, bd)
        elif h == 'chef':
            m.ell(hd(-.4, 5.4), (4.6, 3.2, 5.0), col, Rh); m.ell(hd(-.4, 3.0), (5.0, 1.6, 5.5), col, Rh)

def nudge(face, pose, t):
    """Seen from the side, a figure leaning far forward is drawn a little back in its frame, so that its head stays inside it."""
    if face != 0: return 0.0
    return -3.0 if pose == 'dash' else (-2.0 if pose == 'atk' and t >= .5 else 0.0)

def figure(o, face, pose, t, hair=True, arms=None, low=False, helm=0, boots=0, head=True):
    f = Fig(o, pose, t, face)
    f.legs(boots); f.torso()
    if arms if arms is not None else o.get('arms', True): f.arms()
    if head: f.head()
    if hair and not (o.get('hat') in ('hood',)): f.hair(low or o.get('hat') in ('straw', 'cap', 'wizard', 'chef', 'bandana') and o.get('hair') in ('messy', 'crest', 'curly', 'bun'))
    if helm: f.helm(helm)
    f.hat()
    img, info = render(f.m, W, H, SCALE, TURN[face], 0.0, (ORIGIN[0] + nudge(face, pose, t), ORIGIN[1]))
    return img, f

def sheet(o, **kw):
    sh = Image.new('RGBA', (W * len(POSES), H * 3), (0, 0, 0, 0))
    for face in range(3):
        for i, (k, t) in enumerate(POSES): sh.paste(figure(o, face, k, t, **kw)[0], (i * W, face * H))
    return sh

def over(base, full):
    """What a layer adds: every pixel of the dressed figure that differs from the undressed one. Laid over the undressed figure it gives the dressed one exactly."""
    a = np.array(base); b = np.array(full); d = np.any(a != b, axis=-1); out = np.zeros_like(b); out[d] = b[d]
    gone = d & (b[..., 3] == 0)                                                    # where the layer makes the figure smaller there is nothing to lay over; it cannot
    return Image.fromarray(out, 'RGBA'), int(gone.sum())

def shoulders(build=None):
    """Where the two shoulders are in every frame, in pixels from the figure's feet: [face][pose] = [main x, y, other x, y]. The main arm is the one nearest the viewer of the side view."""
    out = []
    for face in range(3):
        Rv = rot_y(math.radians(-TURN[face])); row = []
        for (k, t) in POSES:
            f = Fig({'build': build} if build else {}, k, t, face); v = []
            for z in (1, -1): p = (Rv @ (f.shoulder(z) + V(0, -.2, z * .6))) * SCALE; v += [round(ORIGIN[0] + nudge(face, k, t) + p[0] - 16.0, 1), round((ORIGIN[1] - p[1]) - 37.0, 1)]
            row.append(v)
        out.append(row)
    return out

# ---------------------------------------------------------------- the swatches a look can choose from
SWATCH = dict(
    skin=['#fbe0c8', '#f0c29c', '#e2a878', '#c98a5c', '#a86c42', '#84502e', '#5e3820', '#d8c0a8', '#b8d0a0', '#c0b0e0'],
    hair=['#a8502a', '#d8a040', '#f0d890', '#6a4028', '#3a2a22', '#1e1a22', '#8a8a92', '#e8e4e0', '#c0392b', '#e87aa8', '#4a8ad0', '#4aa870', '#8a5ad0', '#2ab0b8'],
    eye=['#3f6fb0', '#3a8a5a', '#7a5230', '#2a2a32', '#8a5ad0', '#c08a2a', '#b83a3a', '#3ab0b8'],
    cloth=['#efe4c8', '#b8482a', '#3a5466', '#2f8a84', '#e8b230', '#6a4630', '#7a5232', '#8a2a3a', '#4a6a3a', '#5a4a8a', '#3a6ab0', '#d87a3a', '#c85a8a', '#2a2a32', '#9aa2b0', '#f6f0e8', '#7ab0d8', '#a0c070'],
)

def tones_of(h): return ['#%02x%02x%02x' % tuple(c) for c in ramp(rgb(h), 5)] + ['#%02x%02x%02x' % tuple(outline_of(rgb(h)))]

# ---------------------------------------------------------------- townsfolk
SK = SWATCH['skin']
PEOPLE = {
 'villager_a': dict(outfit='tunic', hair='short', hat='straw', neck=None, col=dict(skin=SK[2], hair='#3a2a22', coat='#9ab87a', legs='#6a5a4a', boot='#5a3a28', belt='#6a4a2e'), hatband='#b8482a'),
 'villager_b': dict(outfit='dress', hair='pony', neck='collar', col=dict(skin=SK[0], hair='#d8a040', coat='#c87a5a', shirt='#f6f0e0', boot='#6a4630', trim='#f0e8d8')),
 'villager_c': dict(outfit='vest', hair='short', hat='cap', hatcol='#4a6a3a', neck='collar', beard='short', col=dict(skin=SK[3], hair='#8a8a92', shirt='#a8b4d0', coat='#4a5a80', legs='#4a4a5a', boot='#3a3038')),
 'villager_d': dict(outfit='apron', hair='curly', neck=None, col=dict(skin=SK[5], hair='#1e1a22', shirt='#e0d0a0', coat='#7a5636', legs='#5a4a3a', boot='#4a3428')),
 'villager_e': dict(outfit='coat', hair='long', neck='scarf', col=dict(skin=SK[1], hair='#6a4028', shirt='#f0e8d8', coat='#3a6ab0', legs='#3a3a4a', scarf='#e8b230', boot='#5a3a28')),
 'villager_f': dict(outfit='tunic', hair='bun', neck='collar', col=dict(skin=SK[4], hair='#1e1a22', coat='#c85a8a', shirt='#f6f0e8', legs='#5a4a6a', boot='#6a4630')),
 'villager_g': dict(outfit='vest', hair='messy', neck='scarf', col=dict(skin=SK[0], hair='#c0392b', shirt='#f0e6cc', coat='#4a6a3a', legs='#6a5a4a', scarf='#d87a3a', boot='#5a3a28')),
 'villager_h': dict(outfit='robe', hair='bald', neck=None, beard='full', col=dict(skin=SK[2], hair='#e8e4e0', coat='#8a6a4a', trim='#e8b230', boot='#5a3a28')),
 'villager_i': dict(outfit='dress', hair='braid', neck=None, col=dict(skin=SK[6], hair='#3a2a22', coat='#2f8a84', shirt='#f6f0e8', boot='#4a3428', trim='#e8b230')),
 'villager_j': dict(outfit='coat', hair='swept', neck='collar', col=dict(skin=SK[1], hair='#f0d890', shirt='#f6f0e8', coat='#8a2a3a', legs='#2a2a32', boot='#2a2a32')),
 'villager_k': dict(outfit='apron', hair='bob', neck=None, col=dict(skin=SK[3], hair='#6a4028', shirt='#7ab0d8', coat='#f6f0e8', legs='#4a5a80', boot='#6a4630')),
 'villager_l': dict(outfit='tunic', hair='twin', neck='scarf', col=dict(skin=SK[0], hair='#e87aa8', coat='#5a4a8a', shirt='#f6f0e8', legs='#3a3a4a', scarf='#f0d890', boot='#5a3a28')),
 'merchant': dict(outfit='robe', hair='long', hat='wizard', hatcol='#3a2a5a', hatband='#f0c040', neck=None, beard='full', col=dict(skin=SK[2], hair='#cfcfd8', coat='#8a2a3a', trim='#f0c040', boot='#3a2a5a')),
 'trader': dict(outfit='coat', hair='pony', hat='cap', hatcol='#8a3a2a', neck='scarf', satchel=True, col=dict(skin=SK[3], hair='#2a2a32', shirt='#e8d8a8', coat='#8a5a34', legs='#4a3a32', scarf='#b8482a', boot='#4a3428')),
}

# 0.30: forty-eight more, so a crowd is a crowd. Each is put together by rule from the same wardrobe: a build, something to wear, hair, sometimes a hat or a beard, and colours that go together.
import random as _rnd
_r = _rnd.Random(4242); _CL = SWATCH['cloth']; _HC = ['#a8502a', '#d8a040', '#f0d890', '#6a4028', '#3a2a22', '#1e1a22', '#8a8a92', '#e8e4e0', '#c0392b']
_MUTED = ['#6a5a4a', '#4a4a5a', '#3a3a4a', '#5a4a3a', '#4a5a80', '#2a2a32', '#5a4a6a', '#3a5466']
for _i in range(48):
    _fem = _i % 2 == 0; _of = _r.choice(['dress', 'dress', 'tunic', 'coat', 'apron', 'vest'] if _fem else ['tunic', 'vest', 'coat', 'apron', 'vest', 'robe'])
    _hair = _r.choice(['pony', 'long', 'bob', 'bun', 'braid', 'curly', 'twin', 'long', 'swept'] if _fem else ['short', 'messy', 'crest', 'swept', 'curly', 'short', 'bald', 'pony'])
    _o = dict(outfit=_of, hair=_hair, neck=_r.choice([None, 'collar', 'scarf']), col=dict(skin=SK[_r.randrange(7)], hair=_r.choice(_HC), coat=_r.choice(_CL), shirt=_r.choice(['#f6f0e8', '#efe4c8', '#e0d0a0', '#a8b4d0', '#f0e8d8']),
              legs=_r.choice(_MUTED), boot=_r.choice(['#5a3a28', '#6a4630', '#4a3428', '#2a2a32', '#3a3038']), scarf=_r.choice(_CL), eye=_r.choice(SWATCH['eye'][:4] + ['#6a4a2e', '#4a3020'])))
    if _fem: _o['build'] = 'f'
    if not _fem and _hair != 'bald' and _r.random() < 0.3: _o['beard'] = _r.choice(['short', 'full'])
    if not _fem and _hair == 'bald': _o['beard'] = _r.choice(['full', 'short', 'none'])
    if _r.random() < 0.28 and _hair not in ('bun', 'twin'): _o['hat'] = _r.choice(['straw', 'cap', 'bandana', 'hood'] if _of != 'robe' else ['hood']); _o['hatcol'] = _r.choice(['#e0c070', '#4a6a3a', '#8a3a2a', '#4a5a80', '#7a5636', '#c85a8a'])
    if _o['col']['coat'] == _o['col']['shirt']: _o['col']['coat'] = '#3a6ab0'
    PEOPLE['villager_m%02d' % (_i + 1)] = _o

# everyone has their own eyes: the sprite shows them as one pixel, the portrait as a whole iris
for _n, _e in dict(villager_a='#6a4a2e', villager_b='#3f6fb0', villager_c='#5a6a7a', villager_d='#4a3020', villager_e='#3a8a5a', villager_f='#4a3020', villager_g='#3a8a5a', villager_h='#5a6a7a',
                   villager_i='#6a4a2e', villager_j='#3f6fb0', villager_k='#8a6a2a', villager_l='#8a4ab0', merchant='#5a6a7a', trader='#6a4a2e').items(): PEOPLE[_n]['col']['eye'] = _e

def check_floating(name, sh):
    im = np.array(sh); bad = 0
    for face in range(3):
        for i in range(len(POSES)):
            fr = im[face * H:face * H + H, i * W:i * W + W, 3] > 0
            if fr[0].any() or fr[:, 0].any() or fr[:, -1].any(): bad += 1; print('  cut off by its frame:', name, face, POSES[i])
    for face in range(3):
        for i in range(len(POSES)):
            a = im[face * H:face * H + H, i * W:i * W + W, 3] > 0
            if a.any() and ndimage.label(a, structure=np.ones((3, 3)))[1] != 1: bad += 1; print('  floating piece:', name, face, POSES[i])
    return bad

def preview(rows, path, frames=((0, 0), (0, 3), (0, 5), (1, 0), (1, 3), (2, 0), (0, 10), (0, 11), (0, 8), (1, 13), (0, 15)), scale=4):
    """rows: [(label, [layer images])]: each row is one figure, its layers laid over one another."""
    pv = Image.new('RGBA', (W * len(frames), H * len(rows)), (98, 150, 84, 255))
    for r, layers in enumerate(rows):
        for i, (face, fr) in enumerate(frames):
            for im in layers:
                c = im.crop((fr * W, face * H, fr * W + W, face * H + H)); pv.alpha_composite(c, (i * W, r * H))
    pv.resize((pv.width * scale, pv.height * scale), Image.NEAREST).convert('RGB').save(path)

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    HERO = dict(outfit='vest', hair='bald', neck='scarf', satchel=True, arms=False)
    if what == 'proto':
        o = dict(HERO, hair=sys.argv[2] if len(sys.argv) > 2 else 'pony', arms=True)
        preview([[sheet(o)]], '/tmp/human_proto.png', scale=6); sys.exit()
    if what in ('all', 'hero'):
        base = sheet(HERO, hair=False); base.save(f'{OUT}/hero_body_0.png'); lost = 0
        for tier in range(1, 7): sheet(dict(HERO, outfit='a%d' % tier), hair=False).save(f'{OUT}/hero_body_{tier}.png')
        lay, n = over(base, sheet(dict(HERO, arms=True), hair=False)); lay.save(f'{OUT}/hero_arms.png'); lost += n
        for st in HAIRS:
            if st == 'bald': continue
            lay, n = over(base, sheet(dict(HERO, hair=st))); lay.save(f'{OUT}/hero_hair_{st}.png'); lost += n
            lay, n = over(base, sheet(dict(HERO, hair=st), low=True)); lay.save(f'{OUT}/hero_hair_{st}_low.png'); lost += n
        for st in BEARDS[1:]: lay, n = over(base, sheet(dict(HERO, beard=st), hair=False)); lay.save(f'{OUT}/hero_beard_{st}.png'); lost += n
        for tier in range(1, 7):
            lay, n = over(base, sheet(HERO, hair=False, helm=tier)); lay.save(f'{OUT}/hero_helm_{tier}.png'); lost += n
            lay, n = over(base, sheet(HERO, hair=False, boots=tier)); lay.save(f'{OUT}/hero_boots_{tier}.png'); lost += n
        full = base.copy(); full.alpha_composite(Image.open(f'{OUT}/hero_hair_pony.png')); full.alpha_composite(Image.open(f'{OUT}/hero_arms.png')); full.save(f'{OUT}/hero_full.png')
        print('hero layers written; pixels a layer wanted to remove:', lost)
    if what in ('all', 'hero', 'more'):
        # 0.30: a second build, more to wear when no armour is on, and hats. Bodies are whole sheets: hero_body[f]_<tier>[_<outfit>]; arms and boots follow the build;
        # what is worn on the head sits on the same head for both builds, so hair, beards, helms and hats are shared.
        lost = 0; base = Image.open(f'{OUT}/hero_body_0.png')
        for b in ('', 'f'):
            H0 = dict(HERO, build=b) if b else HERO; bb = sheet(H0, hair=False)
            if b: bb.save(f'{OUT}/hero_body{b}_0.png')
            for of in OUTFITS[1:]: sheet(dict(H0, outfit=of), hair=False).save(f'{OUT}/hero_body{b}_0_{of}.png')
            if b:
                for tier in range(1, 7):
                    sheet(dict(H0, outfit='a%d' % tier), hair=False).save(f'{OUT}/hero_body{b}_{tier}.png')
                    lay, n = over(bb, sheet(H0, hair=False, boots=tier)); lay.save(f'{OUT}/hero_boots{b}_{tier}.png'); lost += n
                lay, n = over(bb, sheet(dict(H0, arms=True), hair=False)); lay.save(f'{OUT}/hero_arms{b}.png'); lost += n
            cb = sheet(dict(H0, outfit='coat'), hair=False); lay, n = over(cb, sheet(dict(H0, outfit='coat', arms=True), hair=False)); lay.save(f'{OUT}/hero_arms{b}_coat.png'); lost += n      # sleeves in the color of the coat, for a tunic, a coat or a dress
        for h in HATS[1:]:
            lay, n = over(base, sheet(dict(HERO, hat=h, hatcol='key'), hair=False)); lay.save(f'{OUT}/hero_hat_{h}.png'); lost += n
        print('builds, outfits and hats written; pixels a layer wanted to remove:', lost)
    if what in ('all', 'hero', 'more'):
        keys = {k: tones_of(v) for k, v in KEY.items()}; seen = {}
        for k, ts in keys.items():
            for c in ts:
                if c in seen and seen[c] != k: print('  KEY CLASH', c, k, seen[c])
                seen[c] = k
        sw = {}
        for grp in SWATCH.values():
            for h in grp: sw[h] = tones_of(h)
        json.dump(dict(scale=SCALE, keys=keys, swatch=SWATCH, tones=sw, shoulders=shoulders(), shoulders_f=shoulders('f'), hairs=HAIRS, beards=BEARDS, outfits=OUTFITS, hats=HATS, default={k: v for k, v in KEY.items()}), open(os.path.join(HERE, '../data/humans.json'), 'w'))
    if what in ('all', 'people', 'crowd'):
        bad = 0
        for name, o in PEOPLE.items():
            if what == 'crowd' and '_m' not in name: continue
            sh = sheet(o); sh.save(f'{OUT}/{name}.png'); bad += check_floating(name, sh)
        print('townsfolk written; frames with floating pieces:', bad)
    L = lambda n: Image.open(f'{OUT}/{n}.png')
    if what in ('all', 'hero', 'view'):
        rows = [[L('hero_body_0'), L('hero_hair_pony'), L('hero_arms')]] + [[L('hero_body_%d' % t), L('hero_hair_pony_low' if t in (1, 2, 3, 5) else 'hero_hair_pony'), L('hero_boots_%d' % t), L('hero_helm_%d' % t), L('hero_arms')] for t in range(1, 7)]
        preview(rows, '/tmp/hero_new.png')
        preview([[L('hero_body_0'), L('hero_hair_' + st), L('hero_arms')] + ([L('hero_beard_' + BEARDS[1 + i % 2])] if i in (1, 7) else []) for i, st in enumerate(HAIRS[:-1])], '/tmp/hair_new.png', frames=((0, 0), (0, 3), (1, 0), (1, 3), (2, 0), (0, 8), (0, 10)))
    if what in ('all', 'people', 'view'):
        preview([[L(n)] for n in PEOPLE if '_m' not in n], '/tmp/people_new.png', frames=((0, 0), (0, 3), (0, 5), (1, 0), (1, 3), (2, 0), (0, 13), (1, 15), (0, 9)), scale=3)
