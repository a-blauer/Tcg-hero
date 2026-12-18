"""Goblins and hobgoblins: the folk who hunt each island's creatures. They replace the human poachers, raiders, cultists and pirates.

REFERENCE (what they should look like, written before building):
  GOBLIN. The small green raider of fantasy games (the goblins of Warcraft, D&D and Goblin Slayer drawn at sprite size). About two
  heads tall and a head shorter than the tamer. The HEAD is most of it: wide and low, with very long pointed EARS that stand straight
  out to the sides and a little back, a long pointed NOSE, a wide mouth with two small fangs, and large yellow eyes under an angry
  brow. The BODY is hunched forward: narrow shoulders, a pot belly, long thin arms whose big hands hang near the knees, short bent
  legs and big bare feet. It wears scraps: a ragged tunic or loincloth, a hood its ears poke through, a belt. One crude weapon.
  HOBGOBLIN. The goblin's big cousin, the soldier and the boss. As tall as the tamer or a little taller and half again as broad:
  a barrel chest, heavy shoulders with a pauldron, thick arms and fists, straight legs in boots. The head is small for the body:
  a heavy jaw that juts forward with two tusks rising from it, a flat nose, a hard brow ridge, ears pointed but short and swept
  back, a topknot or a crest of hair. It wears real gear: leather and plate, a wide belt, sometimes a cape. A proper weapon.
  Both have two arms, two legs, two eyes, two ears from every side; one weapon in the leading hand; nothing floats.
  Each island's tribe has its own skin and gear: meadow green in leaf hoods, forest dark green with war paint, dune ochre in
  wrapped cloth, frost blue in fur, bog olive, ash grey with ember eyes, crystal violet, reef teal in sailors' rags, autumn
  russet, fungal pale with mushroom caps, steppe tan with horned helms.

Built on the sculpted figure of gen_humans.py (the joints, the poses, the weapons of gen_foes.py), with a body of its own.
Sheets are 15 frames of 48 x 48 as the game expects: idle 2, walk 4, wind-up, strike, hurt, second wind-up, second strike,
walking toward us 2, walking away 2."""
import os, sys, json, math
import numpy as np
from PIL import Image
from scipy import ndimage
from sculpt import *
import gen_humans as GH
from gen_humans import Fig, tone, TURN
import gen_foes as GF
from gen_foes import Foe, FRAMES, BONE

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/creatures')
FANG = '#f6f0e0'

class Gob(Foe):
    def __init__(s, o, pose, t, face):
        Fig.__init__(s, o, pose, t, face); g = s.g; s.kind = o.get('kind', 'gob'); s.big = s.kind == 'hob'
        if s.big:
            s.hip = 8.6 - g['crouch'] + g['bob']; s.Rl = euler(0, -(g['lean'] + 4.0), 0); s.Rh = euler(0, -g['lean'] * .3 + g['tilt'], 0)
            s.hc = s.up(1.0, 13.2); s.HR = (4.6, 4.7, 5.3); s.sy = 7.6; s.sz = 5.5
        else:
            s.hip = 5.6 - g['crouch'] * .7 + g['bob']; s.Rl = euler(0, -(g['lean'] + 14.0), 0); s.Rh = euler(0, -g['lean'] * .25 + g['tilt'], 0)
            s.hc = s.up(1.0, 9.3); s.HR = (5.2, 4.8, 6.0); s.sy = 5.0; s.sz = 3.6
    def shoulder(s, z): return s.up(0, s.sy, z * s.sz * s.wide)

    # ------------------------------------------------------------ legs: short and bent with bare feet, or straight in boots
    def legs(s, boots=0, skirt=False):
        m, c, g, pose = s.m, s.c, s.g, s.pose; big = s.big; r = 2.05 if big else 1.45; zz = 2.7 if big else 2.1; stride = 3.4 if big else 2.7
        for z in (-1, 1):
            hipj = V(z * .35, s.hip - .4, z * zz * s.wide); foot = V(0.3 + z * .9, 0, z * (zz + .2) * s.wide)
            if g['step'] is not None:
                a = (g['step'] + (0 if z > 0 else .5)) * TAU; foot = foot + V(math.cos(a) * stride, max(0.0, math.sin(a)) * 2.2, 0)
            elif pose == 'atk': foot = foot + V(3.0 if z > 0 else -2.4, 0, 0)
            elif pose == 'guard': foot = foot + V(1.8 if z > 0 else -1.8, 0, 0)
            elif pose == 'hurt': foot = foot + V(1.6 if z > 0 else -.8, 0, 0)
            ankle = foot + V(-.5, 2.2 if big else 1.6, 0); d = np.linalg.norm((ankle - hipj)[:2]); seg = max(d * (.52 if big else .62), 2.0); knee = ik(hipj, ankle, seg, seg, 1)
            pt = m.part(); m.limb(hipj, knee, r, r * .9, c['legs'], pt)
            if big:
                m.limb(knee, ankle + V(0, .6, 0), r * .9, r * .85, c['legs'], pt); bp = m.part()
                m.limb(ankle + V(0, 1.6, 0), foot + V(-.2, 1.0, 0), r, r, c['boot'], bp); m.ell(foot + V(1.3, 1.0, 0), (2.8, 1.25, 2.0), c['boot'], part=bp); m.ell(ankle + V(.1, 2.2, 0), (2.25, .6, 2.2), c['trim'], part=bp)
            else:                                                       # a bare shin and a big three-toed foot
                m.limb(knee, ankle + V(0, .3, 0), r * .85, r * .7, c['skin'], pt); m.ell(foot + V(1.3, .75, 0), (2.9, .95, 1.75), c['skin'], part=pt)
                for tz in (-1.0, 0.0, 1.0): m.ball(foot + V(3.9, .6, tz * 1.0), .62, c['skin'], part=pt)

    # ------------------------------------------------------------ torso
    def torso(s):
        m, c, g, o = s.m, s.c, s.g, s.o; R = s.Rl; w = s.wide; wear = o.get('wear', 'rag')
        vest = [where(lambda Pp, N: ~((np.abs(Pp[:, 2]) < 1.3) & (N[:, 0] > .1)), c['coat'])] if o.get('vest') else []
        if s.big:
            body = m.ell(s.up(0.3, 4.7), (4.3, 4.9, 5.5 * w), c['shirt'] if wear != 'bare' else c['skin'], R, paint=vest)      # a barrel chest
            m.ell(s.up(0.0, 1.2), (3.6, 2.0, 4.6 * w), c['legs'], R, part=body)
            m.ell(s.up(0.1, 1.9), (4.15, .85, 5.0 * w), c['belt'], R, part=body); m.dot(s.up(4.2, 1.9, 0), R @ V(1, 0, 0), c['trim'])
            for z in (-1, 1): m.ball(s.shoulder(z), 2.3, c['shirt'] if wear != 'bare' else c['skin'], part=body)
            if o.get('plate'):                                          # a breast piece and one heavy pauldron, on the leading shoulder
                m.ell(s.up(1.0, 5.0), (3.7, 3.4, 4.6 * w), o['plate'], R, part=body); m.dot(s.up(4.6, 5.6, 0), R @ V(1, 0, 0), c['trim'])
            pc = o.get('pauldron', o.get('plate'))
            if pc:
                pa = m.ell(s.up(0, s.sy + .9, 1 * (s.sz + .3) * w), (2.9, 2.2, 2.7), pc, R); m.limb(s.up(0, s.sy + 2.2, (s.sz + .6) * w), s.up(-.3, s.sy + 4.4, (s.sz + 1.6) * w), .9, .15, BONE, pa)
                m.ell(s.up(0, s.sy + .7, -1 * (s.sz + .1) * w), (2.5, 1.8, 2.3), pc, R, part=body)
            if o.get('strap'): m.line(s.up(3.9, 8.0, -3.0), s.up(4.3, 2.6, 3.2), R @ V(1, 0, 0), o['strap'])
        else:
            body = m.ell(s.up(0.2, 2.9), (3.2, 3.5, 3.8 * w), c['shirt'] if wear != 'bare' else c['skin'], R, paint=vest)
            m.ell(s.up(1.2, 1.9), (3.0, 2.5, 3.4 * w), c['shirt'] if wear != 'bare' else c['skin'], R, part=body)             # the pot belly
            for z in (-1, 1): m.ball(s.shoulder(z), 1.5, c['shirt'] if wear == 'rag' else c['skin'], part=body)
            m.ell(V(0.2, s.hip - .2, 0), (3.1, 1.9, 3.5 * w), c['legs'], part=body)                                          # a loincloth, ragged at the hem
            for zz in (-1.6, 0, 1.6): m.limb(V(2.2, s.hip - 1.2, zz), V(2.4, s.hip - 3.0, zz), .8, .3, c['legs'], body)
            m.ell(s.up(0.3, 1.1), (3.25, .6, 3.75 * w), c['belt'], R, part=body); m.dot(s.up(3.5, 1.1, 0), R @ V(1, 0, 0), c['trim'])
        if wear == 'robe':                                              # a robe to the ankle, open over the feet
            flare = 4.4 if s.big else 3.6
            m.ell(V(0.1, .8, 0), (flare * .9, s.hip + 3.0, (flare + .7) * w), c['shirt'], part=body, cut=(1.2, s.hip + 1.0))
            m.ell(V(0.1, .8, 0), (flare * .9 + .25, s.hip + 3.0, (flare + .95) * w), c['trim'], part=body, cut=(1.2, 2.0))
        if wear == 'fur':                                               # a ruff of fur round the shoulders
            m.ell(s.up(0.1, s.sy + .6), (3.6 if not s.big else 4.6, 1.7, (4.4 if not s.big else 6.0) * w), o.get('furcol', '#e8eef4'), R, part=body)
        if o.get('cape'):
            fl = {'run': 1.2}.get(s.pose, 0.0); top = s.sy + 1.0
            m.ell(s.up(-2.9 - fl * .6, top - (5.4 if s.big else 4.0)), (1.3, 5.8 if s.big else 4.2, (4.9 if s.big else 3.6) * w), o['cape'], euler(0, -g['lean'] - 10 - fl * 10, 0))
        if o.get('neck'):                                               # a knotted neckerchief
            sc = m.ell(s.up(0.6, s.sy + 1.4), (3.2, 1.2, 3.4), o['neck'], R); m.limb(s.up(3.2, s.sy + 1.0, 1.0), s.up(3.6, s.sy - 1.2, 1.4), .9, .5, o['neck'], sc)

    # ------------------------------------------------------------ arms: long and thin with big hands, or thick with fists
    def arms(s):
        m, c, g, pose, t, o = s.m, s.c, s.g, s.pose, s.t, s.o; big = s.big; rr = 2.0 if big else 1.15; hand = 1.75 if big else 1.5
        sl = c['skin'] if (o.get('wear', 'rag') in ('bare', 'vest', 'rag') or not big) else c['shirt']; s.hands = {}; zz = (6.6 if big else 4.6) * s.wide; low = -.6 if big else -1.9
        for z in (-1, 1):
            S = s.shoulder(z) + V(0, -.2, z * .5); near = z > 0
            Hd = s.up(.4, low, z * zz)
            if g['step'] is not None: a = (g['step'] + (.5 if near else 0)) * TAU; Hd = s.up(.8 + math.cos(a) * 2.8, low + .8 + abs(math.cos(a)) * .9, z * zz * .96)
            elif pose == 'hurt': Hd = s.up(1.6, low + 3.4, z * (zz + .8))
            elif pose == 'atk': Hd = (s.up(-2.6, s.sy - 1.0, z * zz * .9) if t < .5 else s.up(6.0, s.sy - .8, z * zz * .7)) if near else s.up(2.0, low + 2.2, z * zz * .9)
            elif pose == 'guard': Hd = s.up(4.0, s.sy - .8, z * zz * .7) if near else s.up(2.6, low + 3.0, z * zz * .85)
            elif pose == 'chan': Hd = s.up(3.4, s.sy + 2.4 + (1.0 if t >= .5 else 0), z * zz * .72)
            mid = (S + Hd) / 2; reach = (5.6 if big else 4.8); bend = max(0.0, reach - np.linalg.norm(Hd - S) / 2); el = mid + V(-.9, -.5, z * .7) * (bend * .55 + .25)
            pt = m.part(); m.limb(S, el, rr, rr * .9, sl, pt); m.limb(el, Hd + (el - Hd) * .2, rr * .9, rr * .85, c['skin'], pt); m.ball(Hd, hand, c['skin'], part=pt); s.hands[z] = Hd
            if big and o.get('bracer'): m.limb(el + (Hd - el) * .35, el + (Hd - el) * .8, rr * 1.02, rr, o['bracer'], pt)

    # ------------------------------------------------------------ head
    def head(s):
        m, c, pose, o = s.m, s.c, s.pose, s.o; R = s.HR; Rh = s.Rh; hc = s.hc; big = s.big; hd = s.hd; sk = c['skin']; dark = tone(sk, 1); eye = o.get('eyecol', '#ffe24a'); ink = '#241a26'
        m.limb(s.up(0.3, s.sy + .6), hc + V(0, -3.6, 0), 1.5 if big else 1.2, 1.4 if big else 1.1, sk)                # neck
        head = m.ell(hc, R, sk, Rh)
        if big:
            m.ell(hd(1.5, -2.9), (4.3, 3.0, 4.6), sk, Rh, part=head)                                               # a heavy jaw, set forward of the brow
            m.ell(hd(3.2, 1.2), (2.0, 1.0, 4.3), dark, Rh, part=head)                                              # the brow ridge
            m.ball(hd(4.9, -1.0, 0), 1.0, sk, part=head)                                                           # a flat nose
            for z in (-1, 1):
                m.limb(hd(-1.2, 0.0, z * 4.4), hd(-6.4, 3.8, z * 7.6), 1.7, .2, sk)                                 # ears: pointed, short, swept back
                m.line(hd(-1.8, .4, z * 5.4), hd(-4.4, 2.4, z * 6.8), unit(V(.5, -.2, z * .85)), dark)
                if s.face != 2: m.limb(hd(4.7, -3.9, z * 2.3), hd(5.3, -1.3, z * 2.6), .75, .15, FANG, head)        # tusks from the lower jaw
        else:
            m.ell(hd(1.0, -2.5), (3.8, 2.6, 4.3), sk, Rh, part=head)                                               # a narrow jaw
            droop = -2.2 if pose == 'hurt' else 0.0
            for z in (-1, 1):                                                                                      # ears: long and pointed, out to the sides and swept back, so they show from every side
                e = m.limb(hd(-.8, .2, z * 4.9), hd(-3.6, 2.0 + droop * .5, z * 8.0), 2.0, 1.3, sk); m.limb(hd(-3.6, 2.0 + droop * .5, z * 8.0), hd(-6.8, 4.2 + droop, z * 10.6), 1.3, .15, sk, e)
                m.line(hd(-1.6, .6, z * 6.0), hd(-4.6, 2.8 + droop * .7, z * 9.0), unit(V(.5, -.2, z * .85)), dark)               # the hollow of the ear
            m.limb(hd(4.4, -.9, 0), hd(8.0, -2.3, 0), 1.25, .3, sk, head)                                          # the nose: long and pointed
        ex = .80 if s.face else .62; ezs = (.50 if s.face else .78)
        for z in (-1, 1):
            q, n = m.on(hc, R, Rh @ V(ex, -.20 if not big else -.14, z * ezs), Rh)
            if pose == 'hurt':
                for dz in (0, 1.0): m.dot(q + V(0, 0, z * dz), n, ink)
            else:
                m.dot(q + V(0, .5, 0), n, eye); m.dot(q + V(0, .5, z * 1.0), n, eye); m.dot(q + V(0, -.5, z * 1.0), n, eye); m.dot(q + V(0, -.5, 0), n, ink)      # a big yellow eye, the pupil low and inward
                if not big:
                    for dz in (-.5, .5, 1.5): m.dot(q + V(0, 1.6 + (.0 if dz < 1 else .9), z * dz), n, ink if dz < 1 else dark)                                    # the brow, slanting down to the nose
        if s.face != 2:                                                                                            # a wide mouth with fangs
            for zz in ((-1.6, -.6, .6, 1.6) if s.face else (.2, 1.2, 2.2)):
                q, n = m.on(hc, R, Rh @ (V(1, -.70 if not big else -.60, zz * .16) if s.face else V(.80, -.66, .30 + zz * .12)), Rh)
                m.dot(q, n, '#5a2a2e')
            if not big:
                for zz in ((-1.0, 1.0) if s.face else (1.0,)):
                    q, n = m.on(hc, R, Rh @ (V(1, -.58, zz * .16) if s.face else V(.84, -.56, .42)), Rh); m.dot(q, n, FANG)
        if s.face == 1 and not big:                                                                                # seen from the front the long nose points at us: its tip, and the shadow under it
            q, n = m.on(hc, R, Rh @ V(1, -.40, 0), Rh); m.dot(q + V(3.6, .6, 0), V(1, 0, 0), tone(sk, 3)); m.dot(q + V(3.6, -.5, 0), V(1, 0, 0), dark)
        hair = o.get('hairdo')
        if hair == 'topknot': k = m.ball(hd(-1.2, 4.6), 1.7, c['hair']); m.limb(hd(-1.2, 5.6), hd(-3.6, 7.6), 1.4, .4, c['hair'], k); m.limb(hd(-3.6, 7.6), hd(-5.6, 5.0), .9, .3, c['hair'], k)
        elif hair == 'tuft':
            for (x, y, r) in ((.8, 4.4, 1.0), (-.8, 5.0, 1.2), (-2.4, 4.4, 1.0)): m.limb(hd(x, y - 1.0), hd(x - .6, y + 1.6), r, .3, c['hair'])
        return head

    def marks(s):
        f0 = s.o.get('feats', ()); s.o = dict(s.o, feats=tuple(k for k in f0 if k in ('horns', 'crest', 'crown', 'cap', 'mask')))
        Foe.marks(s); s.o = dict(s.o, feats=f0)
        if 'paint' in f0 and s.face != 2:                              # war paint: a short stripe down each cheek from the outer corner of the eye
            for z in (-1, 1):
                q, n = s.m.on(s.hc, s.HR, s.Rh @ V(.80 if s.face else .62, -.20 if not s.big else -.14, z * (.50 if s.face else .78)), s.Rh)
                for dy in (-1.6, -2.6): s.m.dot(q + V(0, dy, z * (1.0 if s.face else .4)), n, s.o.get('paintcol', '#c0392b'))
        if 'helm' in f0:                                               # an iron cap with a nose guard, the ears left free
            hc, hd, Rh = s.hc, s.hd, s.Rh; col = s.o.get('helmcol', '#8a8a92'); h = s.m.ell(hd(-.3, 1.4), (s.HR[0] + .7, s.HR[1] + .6, s.HR[2] + .5), col, Rh, cut=(hc[1] + 1.6, None))
            s.m.ell(hd(-.3, 1.9), (s.HR[0] + .9, .6, s.HR[2] + .7), tone(col, 1), Rh, part=h)
            if s.face != 2: s.m.limb(hd(4.6, 2.2, 0), hd(5.2, -.6, 0), .7, .6, col, h)
            if 'spike' in f0: s.m.limb(hd(-.3, 5.6), hd(-.3, 8.8), 1.0, .15, col, h)
        if 'bone' in f0:                                               # a bone through the topknot or tied at the neck
            s.m.limb(s.hd(-2.2, 5.4, -2.6), s.hd(-2.2, 5.4, 2.6), .55, .55, BONE)


    def hat(s):
        o = s.o; h = o.get('hat')
        if h != 'hood' or s.big: return Fig.hat(s)
        m, hd, hc, Rh = s.m, s.hd, s.hc, s.Rh; col = o.get('hatcol', '#4f6a34')
        hood = m.ell(hd(-.6, 1.0), (s.HR[0] + .5, s.HR[1] + .7, s.HR[2] - .5), col, Rh, cut=(hc[1] + 1.9, None))             # over the crown, between the ears
        m.chain([hd(-3.4, 3.0), hd(-5.6, .6), hd(-5.0, -3.2)], [2.6, 2.4, 1.6], col, part=hood)                             # down the back of the neck
        m.limb(hd(-1.6, 5.0), hd(-4.6, 7.0), 1.5, .3, col, hood)                                                           # its point, flopped back

def frame(o, face, pose, t, size=48, scale=1.0, origin=(24.0, 45.5)):
    f = Gob(o, pose, t, face); f.reach = 22.0 / o.get('scale', 1.0); f.legs(); f.torso(); f.arms(); f.weapon(); f.head(); f.marks(); f.hat()
    img, info = render(f.m, size, size, o.get('scale', 1.0) * scale, TURN[face], 0.0, origin); return img

def C(skin, shirt, legs, **kw):
    col = dict(skin=skin, hair=kw.pop('hair', '#2a2028'), shirt=shirt, legs=legs, boot=kw.pop('boot', '#3a2c26'), belt=kw.pop('belt', '#4a3628'), trim=kw.pop('trim', '#c8a040'), coat=kw.pop('coat', shirt), eye='#241a26')
    return dict(col=col, **kw)

# id: (new name, new blurb, look). Built and looked at one at a time; the order is the order they were made in.
G = {}

def sheet_of(o):
    sh = Image.new('RGBA', (48 * len(FRAMES), 48), (0, 0, 0, 0)); bad = 0; x0 = y0 = 48; x1 = y1 = 0
    for i, (face, pose, t) in enumerate(FRAMES):
        fr = frame(o, face, pose, t); sh.paste(fr, (i * 48, 0)); a = np.array(fr)[..., 3] > 0
        if a.any() and ndimage.label(a, structure=np.ones((3, 3)))[1] != 1: bad += 1
        if a[0].any() or a[:, 0].any() or a[:, -1].any(): bad += 1; print('  cut off by its frame:', FRAMES[i])
        if i < 2: bb = fr.getbbox(); x0 = min(x0, bb[0]); y0 = min(y0, bb[1]); x1 = max(x1, bb[2]); y1 = max(y1, bb[3])
    return sh, bad, [x0, y0, x1 - x0, y1 - y0]

def preview(ids, path, frames=(0, 3, 6, 7, 8, 10, 11, 13), scale=5):
    pv = Image.new('RGBA', (48 * len(frames), 48 * len(ids)), (98, 150, 84, 255))
    for r, eid in enumerate(ids):
        sh, bad, box = sheet_of(G[eid][2])
        if bad: print('  floating pieces in', eid, bad, 'frames')
        for i, fr in enumerate(frames): pv.alpha_composite(sh.crop((fr * 48, 0, fr * 48 + 48, 48)), (i * 48, r * 48))
    pv.resize((pv.width * scale, pv.height * scale), Image.NEAREST).convert('RGB').save(path)

exec(open(os.path.join(HERE, 'goblin_tribes.py')).read())

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'view': preview(args[1:] or list(G), '/tmp/gob_view.png'); sys.exit()
    data = json.load(open(os.path.join(HERE, '../data/enemies.json'))); by = {d['id']: d for d in data}; bad = 0
    for eid, (name, blurb, o) in G.items():
        if args and eid not in args: continue
        sh, b, box = sheet_of(o); bad += b; sh.save(f'{OUT}/{eid}.png'); by[eid]['name'] = name; by[eid]['blurb'] = blurb; by[eid]['box'] = box
    json.dump(data, open(os.path.join(HERE, '../data/enemies.json'), 'w'), indent=1)
    print(len(G), 'goblins and hobgoblins drawn; frames with floating pieces:', bad)
