"""1.28.0: armor for the hero of art400_doll.py: the six grades' and the zones' twenty-four sets (art111_zone_sets.py has the list of what each is made of).
body(d, tier): what is worn on the body; boots(d, ...): on the legs; helm(h, tier): on the head."""
from art400_doll import *
from art111_zone_sets import SETS, S, GRADE_HELM, EMBLEM

GRADE = {1: S('wood_dark', 'wood', 'brass', 'leather', 'none', 'none', 'kettle', [], tasset='skirt', greave='cuff'), 2: S('iron', 'iron', 'iron', 'plate', 'round', 'rivets', 'conical', [], tasset='plates'), 3: S('steel', 'brass', 'brass', 'plate', 'round', 'none', 'sallet', [], tasset='plates'),
         4: S('mithril', 'crystal_blue', 'crystal_blue', 'mail', 'none', 'gem', 'circlet', [], tasset='skirt'), 5: S('leaf_dark', 'magic_green', 'magic_green', 'plate', 'slab', 'gem', 'great', [], tasset='plates', greave='spike'), 6: S('adamant', 'gold', 'magic_gold', 'plate', 'crystal', 'gem', 'crystal', [], tasset='plates')}
METAL = ('iron', 'steel', 'mithril', 'adamant', 'copper', 'gold', 'silver', 'brass', 'crystal_blue', 'crystal_violet', 'obsidian', 'ice', 'rust')
def spec(tier): return SETS[tier - 100] if tier >= 100 else GRADE[tier]
def how(mat): return HOW['metal'] if mat in METAL else {}


# ==================================================================== the body
def body(d, tier):
    s = spec(tier); m, B, q = d.m, d.B, d.q; t, ch, e, hp = B['tor'], B['chest'], B['dep'], B['hip']; mat, trim, acc = s['mat'], s['trim'], s['acc']; hard = s['base'] in ('plate', 'scale', 'mail'); sw = q['swing']; d.emblem = s; d.how[mat] = dict(how(mat), **({'rows': 1} if s['base'] == 'mail' else {'scales': 1} if s['base'] == 'scale' else {})); d.how[trim] = how(trim)
    if s['cape']:                                                    # down the back from the shoulders, trailing when they move
        c = m.group(); m.on(d.T); cp = s['cape']; y1 = -5.2; n = 7
        for i in range(n):
            u = i / (n - 1) * 2 - 1; a = math.radians(u * 82); m.chain(c, [(-math.cos(a) * e * .85, t - .5 - abs(u) * .3, math.sin(a) * (ch - .1)), (-math.cos(a) * (e + 1.2) - .3 - .25 * sw, (t + y1) / 2, math.sin(a) * (ch + .75)), (-math.cos(a) * (e + 1.9) - .5 - .75 * max(0, sw), y1 + .5 * max(0, sw - 1), math.sin(a) * (ch + 1.2))], [1.0, 1.15, 1.25], cp, k=1.6, kin=1.0)
        m.on(None)
    g = d.shell(.52 if hard else .40, mat); m.on(d.T); m.cutbox(g, (0, -8.6, 0), (9, 10, 9)); m.cut(g, (1.1, t + .55, 0), (2.0, 1.25, 1.55))
    if s['base'] == 'plate': m.shade(g, (e + 1.0, t - 3.0, 0), (1.1, 3.0, .40), 1); m.shade(g, (e, 1.9, 0), (3, .5, 9), -1)
    if s['base'] == 'cloth': m.paintlimb(g, (e * .9, t + .2, ch * .30), (e + .7, 1.6, -hp * .55), .62, .62, trim); m.paintlimb(g, (e * .8, t + .2, -ch * .30), (e + .7, t - 2.6, .2), .55, .5, trim)
    m.on(None)
    if s['base'] == 'leather':
        for i in range(10): d.wrap(i / 9, .56, trim)
    # what hangs from the belt
    if s['tasset'] == 'plates':
        m.on(d.T)
        for a in (38, 80, 128): 
            for k in (1, -1): c, z = math.cos(math.radians(a)), math.sin(math.radians(a)) * k; m.box(m.group(), (c * (e + .85), -.65, z * (hp + .85)), (.6, 1.75, 1.15), mat, R=rot(0, -a * k if a > 60 else -a * k * .6), r=.35)
        m.on(None)
    elif s['tasset'] == 'skirt': d.skirt(mat, 1.4, .24, .75, trim if s['base'] != 'plate' else None, 6)
    d.belt(trim, 1.45, .55, acc, .72)
    if s.get('tabard'):
        g = m.group(); m.on(d.T); m.box(g, (e + .75, t - 3.4, 0), (.4, 2.9, 1.25), s['tabard'], r=.2, near=.3); m.on(None); kn = max(f[1][0] for f in d.feet) if d.feet else 0; m.limb(g, d.T.p(e + 1.2, .9, 0), V(max(d.P[0] + e + 1.0, kn + 1.2), d.P[1] - 4.4, d.P[2]), .9, 1.15, s['tabard'], k=.4, near=.2)
    m.on(d.T); lit = 'fur_cream' if mat != 'fur_cream' else 'snow'; P_ = s['pauld']
    pm = {'round': trim if tier >= 100 else mat, 'slab': mat, 'spike': mat, 'fur': 'fur_cream' if 'fur_cream' not in (trim, mat) else 'snow', 'leaf': acc if s['base'] != 'plate' else trim, 'shell': trim, 'crystal': mat, 'bone': 'salt' if mat != 'salt' else trim, 'flame': mat}.get(P_)
    if P_ != 'none':
        d.how.setdefault(pm, how(pm)); big = {'slab': 1.18, 'spike': 1.08, 'fur': 1.12, 'round': 1.0, 'leaf': 1.0, 'shell': 1.05, 'crystal': .95, 'bone': .95, 'flame': 1.0}[P_]
        for k in (1, -1):
            g = m.group(); c = V(0, t - .95, (ch + .02) * k); m.ball(g, c, (2.0 * big, 1.65 * big, 1.85 * big), pm, near=.15)
            if P_ != 'fur': m.cutbox(g, c - V(0, 2.35, 0), (4, 1.75, 4)); m.ball(g, c - V(0, 1.05, -.35 * k), (1.65 * big, 1.0, 1.45 * big), pm, k=.1); m.shade(g, c - V(0, .62, 0), (4, .3, 4), -1)
            if P_ == 'slab': m.ring(g, c + V(0, .1, 0), 1.75 * big, 1.65 * big, .45, trim, near=.2)
            elif P_ == 'spike': m.limb(g, c + V(0, .8, .6 * k), c + V(-.2, 3.0, 2.3 * k), .95, .2, trim, near=.3); m.limb(g, c + V(.2, .2, 1.4 * k), c + V(.2, 1.0, 3.2 * k), .75, .2, trim, near=.3)
            elif P_ == 'fur': [m.ball(g, c + V(x, y, z * k), (.8, .8, .8), pm, k=.3) for x, y, z in ((1.0, .6, .9), (-1.0, .5, .9), (0, -.9, 1.6), (1.2, -.6, 1.2), (-1.2, -.6, 1.2), (0, 1.2, .3))]
            elif P_ == 'leaf': m.ball(g, c + V(0, .5, 1.5 * k), (1.1, .5, 1.5), pm, R=rot(0, 0, 32 * k), near=.3); m.ball(g, c + V(.2, -.8, 1.4 * k), (1.0, .45, 1.2), pm, R=rot(0, 0, -20 * k), near=.3)
            elif P_ == 'shell': [m.shade(g, c + V(x, .2, .6 * k), (.35, 3, 3), -1) for x in (-1.1, .1, 1.2)]
            elif P_ == 'crystal': m.limb(g, c + V(0, .4, .3 * k), c + V(-.2, 3.0, 1.0 * k), .95, .25, acc, near=.3); m.limb(g, c + V(.6, .3, 1.0 * k), c + V(.9, 1.7, 2.3 * k), .75, .2, acc, near=.3)
            elif P_ == 'bone': m.limb(g, c + V(0, .6, .6 * k), c + V(0, 1.6, 2.9 * k), .85, .3, pm, near=.3); m.limb(g, c + V(0, -.3, 1.0 * k), c + V(0, .2, 2.7 * k), .7, .25, pm, near=.3)
            elif P_ == 'flame': m.limb(g, c + V(-.2, .6, .2 * k), c + V(-.6, 2.7, .9 * k), .95, .2, acc, near=.3); m.limb(g, c + V(.6, .5, .6 * k), c + V(.6, 1.9, 1.7 * k), .75, .2, acc, near=.3); m.paint(g, c + V(0, .6, 0), (1.3, .6, 1.3), trim)
    if s.get('mantle'):
        g = m.group(); m.ring(g, (-.1, t - .55, 0), e - .2, ch - .4, 1.45, s['mantle'], near=.15)
        for a in range(0, 360, 36): c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); m.ball(g, (c * (e + .9), t - 1.2, z * (ch + .7)), (.75, .95, .75), s['mantle'], k=.35)
    if s['collar'] == 'ruff':
        g = m.group(); m.ring(g, (.1, t + .25, 0), 1.75, 2.0, .95, lit, near=.15)
        for a in range(0, 360, 45): c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); m.ball(g, (.1 + c * 2.4, t + .2, z * 2.7), .65, lit, k=.3)
    m.on(None)
    if s['collar'] == 'scarf': d.scarf(acc)
def boots(tier):
    """(what the shaft and the foot are made of, how the top is finished, its trim, its accent)"""
    s = spec(tier); return (s['mat'] if s['greave'] in ('plate', 'spike') or tier < 100 else s['trim'] if s['greave'] == 'cuff' else s['mat']), s['greave'], s['trim'], s['acc']
def emblem(p, d, sh, view):
    """The device on the chest, pixel by pixel."""
    s = d.emblem
    if view not in 'fq' or s['emblem'] == 'none': return
    x, y, _ = sh.at(d.T.p(d.B['dep'] + 1.0, d.B['tor'] - 1.2, 0)); x, y = int(math.floor(x)) + 1, int(math.floor(y)) - 1
    had = set()
    for dx, dy, which, tone in EMBLEM[s['emblem']]:
        if view == 'q': dx = int(round(dx * .66))                     # (at a slant it is seen narrower)
        if (dx, dy) in had: continue
        had.add((dx, dy)); p.put(x + dx, y + dy - 1, (s['acc'] if which == 'a' else s['trim']) if not s.get('tabard') else s['mat'], min(4, tone))


# ==================================================================== helms
def helm(h, tier):
    import art400_hats as HT
    from art400_heads import MID, ROW, SX, QX, QM
    if tier < 100 and tier not in GRADE_HELM: s = {4: S('mithril', 'crystal_blue', 'crystal_blue', 'plate', 'none', 'none', 'circlet', [('gem', 'crystal_blue'), ('wings', 'mithril')], hm='mithril'), 6: S('adamant', 'gold', 'magic_gold', 'plate', 'none', 'none', 'crystal', [('spires', 'magic_gold'), ('gem', 'magic_gold')], hm='adamant')}[tier]
    else: s = SETS[tier - 100] if tier >= 100 else GRADE_HELM[tier]
    m, hr, q = h.m, h.hr, h.q; mat, trim, acc = s['hm'], s['trim'], s['acc']; shell = s['helm']; face = s['face']; R = rot(8); crown = HT._crown; brim = HT._brim; band = HT._band; h.how = getattr(h, 'how', {}); [h.how.setdefault(x, how(x)) for x in (mat, trim, acc, s.get('fm') or mat)]
    f = 1.17
    def cut_face(w=.80, hi=.42, lo=-1.2, deep=1.0): m.cutbox(g, V(1.02, (hi + lo) / 2, 0) * hr, V(.62 * deep, (hi - lo) / 2, w) * hr)
    # ---- the shell
    if shell in ('open', 'sallet', 'great', 'bucket', 'barbute', 'conical', 'crystal'):
        g = m.group(); m.ball(g, V(-.05, .10, 0) * hr, V(f, f * 1.0, f) * hr, mat)
        if shell in ('great', 'bucket', 'barbute'): m.cone(g, V(-.02, -.42, 0) * hr, hr[1] * .62, .96, 1.05, mat, k=1.2, sx=hr[0] * 1.10, sz=hr[2] * 1.08, r=.6)
        if shell == 'bucket': m.cutbox(g, V(0, 2.02, 0) * hr, V(3, 1.0, 3) * hr); m.cone(g, V(-.02, .70, 0) * hr, hr[1] * .36, 1.02, 1.0, mat, k=.6, sx=hr[0] * 1.08, sz=hr[2] * 1.08, r=.4)
        if shell == 'conical': m.limb(g, V(-.05, .9, 0) * hr, V(-.12, 1.72, 0) * hr, 3.2, .5, mat, k=2.4)
        if shell == 'sallet': m.ball(g, V(-.55, -.22, 0) * hr, V(.92, .34, 1.08) * hr, mat, k=1.6, R=rot(14))
        if shell == 'crystal':
            for x, y, z, l in ((.35, 1.0, .5, 1.42), (.3, 1.0, -.5, 1.42), (-.5, 1.0, .45, 1.40), (-.5, 1.0, -.45, 1.40)): m.limb(g, V(x, y - .35, z) * hr, V(x * 1.3, l, z * 1.35) * hr, 1.6, .3, mat, k=.5)
        m.cutbox(g, V(0, -2.12 if shell in ('great', 'bucket', 'barbute') else -1.92, 0) * hr, V(3, 1.05, 3) * hr); closed = face in ('slit', 'cross', 'eyes2', 'visor', 'mask', 'skull')
        if not closed:
            if shell == 'barbute': m.cutbox(g, V(1.05, -.20, 0) * hr, V(.62, .30, .76) * hr); m.cutbox(g, V(1.05, -1.0, 0) * hr, V(.62, .9, .26) * hr)
            else: cut_face(.82, .40)
        else: m.cutbox(g, V(1.2, -2.0, 0) * hr, V(.8, 1.02, 3) * hr); m.ball(g, V(.62, -.42, 0) * hr, V(.68, .56, .80) * hr, s.get('fm') or mat, k=.8)
        if shell == 'conical': m.limb(m.group(), V(1.12, .45, 0) * hr, V(1.16, -.30, 0) * hr, .75, .65, mat, near=.4)
    elif shell == 'kettle': g = crown(h, mat, .34, 1.15, .95); brim(h, mat, .34, 1.52, g=g, thick=.40)
    elif shell in ('hood', 'cowl'):
        g = m.group(); m.ball(g, V(-.14, .10, 0) * hr, V(1.24, 1.24, 1.20) * hr, mat); m.limb(g, V(-.5, .9, 0) * hr, V(-1.35, .86 if shell == 'hood' else 1.12, 0) * hr, 3.0, .7, mat, k=2.0); m.ball(g, V(-.10, -.95, 0) * hr, V(1.04, .50, 1.08) * hr, mat, k=2.0); m.cut(g, V(1.22, -.18, 0) * hr, V(1.12, .90, .86) * hr); m.cut(g, V(.3, -.24, 0) * hr, V(1.02, .86, .98) * hr)
    elif shell in ('wrap', 'turban'):
        HT.hat(h, 'wrap', {'cols': {}}); [x.update(mat=m.mat(mat)) for x in m.q if x['mat'] == m.mat('hat')]; [x.update(mat=m.mat(trim)) for x in m.q if x['mat'] == m.mat('trim') and trim != 'trim']; g = m.group()
        if shell == 'wrap': m.chain(g, [V(-1.1, .3, .2) * hr, V(-1.5 - .1 * h.swing, -.4, .3) * hr, V(-1.45 - .16 * h.swing, -1.1, .25) * hr], [1.1, 1.0, .5], mat, kin=.6)
    elif shell == 'hat': g = brim(h, mat, .36, 1.72); m.ball(g, V(-.06, .62, 0) * hr, V(1.02, .72, 1.0) * hr, mat, k=.8); m.cutbox(g, V(-.06, -1.62, 0) * hr, V(3, 1.9, 3) * hr, R=R)
    elif shell == 'cone': g = brim(h, mat, .36, 1.50); m.limb(g, V(-.06, .45, 0) * hr, V(-.30, 1.55, .10) * hr, hr[0] * .98, 1.0, mat, k=1.0); m.cutbox(g, V(-.06, -1.62, 0) * hr, V(3, 1.9, 3) * hr, R=R)
    elif shell == 'mush': g = m.group(); m.ball(g, V(-.05, .42, 0) * hr, V(1.62, 1.12, 1.62) * hr, mat); m.cutbox(g, V(-.06, -1.52, 0) * hr, V(3, 1.9, 3) * hr, R=R); m.ball(m.group(), V(-.06, .26, 0) * hr, V(1.30, .22, 1.30) * hr, 'fur_cream', R=R)
    elif shell == 'furhat':
        g = crown(h, mat, .30, 1.18, 1.08); m.ring(m.group(), V(-.06, .46, 0) * hr, hr[0] * 1.12, hr[2] * 1.12, 1.35, mat, R=R, near=.2)
        for k in (1, -1): m.ball(g, V(-.10, -.22, 1.10 * k) * hr, V(.46, .62, .26) * hr, mat, k=.8)
    elif shell == 'cap': g = crown(h, mat, .34, 1.15, .96)
    elif shell == 'circlet': g = m.group(); m.ring(g, V(-.06, .60, 0) * hr, hr[0] * 1.10, hr[2] * 1.10, .56, mat, R=rot(10), near=.5)
    elif shell == 'skull':
        g = m.group(); m.ball(g, V(-.05, .28, 0) * hr, V(1.18, 1.10, 1.14) * hr, mat); m.cutbox(g, V(0, -2.02, 0) * hr, V(3, 1.05, 3) * hr); m.ball(g, V(.86, -.14, 0) * hr, V(.52, .50, .66) * hr, mat, k=1.2)
    elif shell == 'wolf':
        g = m.group(); m.ball(g, V(-.12, .28, 0) * hr, V(1.24, 1.16, 1.18) * hr, mat); m.ball(g, V(-.30, -.55, 0) * hr, V(1.0, .80, 1.10) * hr, mat, k=2.0); m.cut(g, V(1.18, -.52, 0) * hr, V(1.10, .92, .84) * hr); m.ball(g, V(.98, .62, 0) * hr, V(.52, .30, .40) * hr, mat, k=1.4); m.ball(m.group(), V(1.46, .66, 0) * hr, (.75, .65, .9), 'ink', near=.4)
        for k in (1, -1): m.limb(g, V(-.10, 1.12, .62 * k) * hr, V(-.16, 1.72, .84 * k) * hr, 1.5, .3, mat, k=.6); m.ball(m.group(), V(.98, .80, .44 * k) * hr, (.5, .55, .6), acc, near=.6)
    elif shell == 'nemes':
        g = crown(h, mat, .34, 1.17, 1.0)
        for k in (1, -1): m.ball(g, V(-.30, -.30, 1.02 * k) * hr, V(.70, 1.0, .36) * hr, mat, k=1.6); m.ball(g, V(.20, -1.05, .92 * k) * hr, V(.34, .62, .34) * hr, mat, k=1.6)
        for y in (.9, .62, .02, -.35, -.72, -1.1, -1.45): m.paintbox(g, V(0, y, 0) * hr, V(3, .075, 3) * hr, 'gold')
        band(h, 'gold', .44, 1.20, .7)
    # ---- over the face: things modeled
    fm = s.get('fm') or mat
    if face == 'veil': v = m.group(); m.ball(v, V(.10, -.42, 0) * hr, V(1.02, .72, 1.04) * hr, fm); m.cutbox(v, V(0, .66, 0) * hr, V(3, .84, 3) * hr, R=rot(-4)); m.limb(v, V(.8, -.9, .2) * hr, V(.9, -1.5, .25) * hr, 1.6, .7, fm, k=.8)
    elif face == 'grille':
        for z in (-.46, -.15, .15, .46): m.limb(m.group(), V(1.08 - .24 * z * z, .02, z) * hr, V(.92 - .2 * z * z, -.92, z * .9) * hr, .42, .42, fm, near=.5)
        m.limb(m.group(), V(.92, -.05, .74) * hr, V(.92, -.05, -.74) * hr, .45, .45, fm, near=.5)
    elif face == 'beak': v = m.group(); m.ball(v, V(.30, -.40, 0) * hr, V(.84, .62, .90) * hr, fm); m.limb(v, V(1.0, -.30, 0) * hr, V(2.05, -.72, 0) * hr, 2.3, .5, fm, k=1.0)
    elif face == 'sack': v = m.group(); m.ball(v, V(.04, -.14, 0) * hr, V(1.10, 1.06, 1.08) * hr, fm); m.cone(v, V(0, -1.06, 0) * hr, .7, 1.0, .8, fm, k=.4, sx=hr[0] * .78, sz=hr[2] * .82); m.ring(m.group(), V(0, -.92, 0) * hr, hr[0] * .74, hr[2] * .76, .5, trim, near=.3)
    # ---- the eyes in it, pixel by pixel
    y0 = ROW; glow = s.get('glow'); out = h.after = []; F, S_, Q_ = [], [], []
    if face in ('slit', 'visor'):
        F = [(x, y0 + 1, 'ink', 0) for x in range(MID - 5, MID + 6)] + ([(x, y0 + 2, 'ink', 1) for x in range(MID - 5, MID + 6)] if face == 'slit' else []); S_ = [(x, y0 + 1, 'ink', 0) for x in range(SX - 1, SX + 6)] + ([(x, y0 + 2, 'ink', 1) for x in range(SX - 1, SX + 6)] if face == 'slit' else [])
        F += [(MID, y, trim, 3) for y in range(y0 + 3, y0 + 6)]; Q_ = [(x, y0 + 1, 'ink', 0) for x in range(QX - 1, MID + 7)] + ([(x, y0 + 2, 'ink', 1) for x in range(QX - 1, MID + 7)] if face == 'slit' else []) + [(QM, y, trim, 3) for y in range(y0 + 3, y0 + 6)]
    elif face == 'cross': F = [(x, y0 + 1, 'ink', 0) for x in range(MID - 5, MID + 6)] + [(MID, y, 'ink', 0) for y in range(y0 - 2, y0 + 6)]; S_ = [(x, y0 + 1, 'ink', 0) for x in range(SX, SX + 6)] + [(SX + 5, y, 'ink', 0) for y in range(y0 - 1, y0 + 5)]; Q_ = [(x, y0 + 1, 'ink', 0) for x in range(QX - 1, MID + 7)] + [(QM, y, 'ink', 0) for y in range(y0 - 2, y0 + 6)]
    elif face in ('eyes2', 'sack', 'skull', 'mask'):
        F = [(MID + dx * k, y0 + dy, 'ink', 0) for k in (1, -1) for dx in (2, 3, 4) for dy in (0, 1, 2) if not (dx == 4 and dy == 0 and face != 'mask') and not (face == 'mask' and dy != 1)]; S_ = [(SX + dx, y0 + dy, 'ink', 0) for dx in (1, 2, 3) for dy in (0, 1, 2) if not (face == 'mask' and dy != 1)]; Q_ = [(QX + dx, y0 + dy, 'ink', 0) for dx in (1, 2, 3, 6, 7) for dy in (0, 1, 2) if not (dx in (1, 7) and dy == 0 and face != 'mask') and not (face == 'mask' and dy != 1)]
        if face == 'sack': F += [(MID + dx, y0 + 5, 'ink', 1) for dx in (-3, -1, 1, 3)] + [(MID + dx, y0 + 4, 'ink', 1) for dx in (-2, 0, 2)]; S_ += [(SX + 2, y0 + 5, 'ink', 1), (SX + 4, y0 + 5, 'ink', 1)]; Q_ += [(QM + dx, y0 + 5, 'ink', 1) for dx in (-3, -1, 1)] + [(QM + dx, y0 + 4, 'ink', 1) for dx in (-2, 0, 2)]
        if face == 'skull': F += [(MID, y0 + 3, 'ink', 1), (MID, y0 + 4, 'ink', 0)] + [(MID + dx, y0 + 6, 'ink', 1) for dx in (-3, -1, 1, 3)]; S_ += [(SX + 5, y0 + 3, 'ink', 1)]; Q_ += [(QM, y0 + 3, 'ink', 1), (QM, y0 + 4, 'ink', 0)] + [(QM + dx, y0 + 6, 'ink', 1) for dx in (-3, -1, 1)]
        if face == 'mask': F += [(MID + dx, y0 + 5, 'ink', 1) for dx in (-1, 0, 1)]; Q_ += [(QM + dx, y0 + 5, 'ink', 1) for dx in (-1, 0, 1)]
    elif face == 'shadow': F = [('dark', y0 - 3, y0 + 6)]; S_ = Q_ = F
    if glow:
        F += [(MID + dx * k, y0 + 1, glow, 4 if dx == 3 else 3) for k in (1, -1) for dx in (2, 3)]; S_ = S_ + [(SX + 2, y0 + 1, glow, 4), (SX + 3, y0 + 1, glow, 3)]; Q_ = Q_ + [(QX + 2, y0 + 1, glow, 4), (QX + 3, y0 + 1, glow, 3), (QX + 6, y0 + 1, glow, 3), (QX + 7, y0 + 1, glow, 4)]
    out += {'f': F, 's': S_, 'q': Q_}.get(h.view, [])
    # ---- what is on it
    for name, col in s['orn']:
        h.how.setdefault(col, how(col))
        if name == 'band': band(h, col, .46, 1.19, .55)
        elif name == 'crest':
            g = m.group(); n = 6
            for i in range(n): a = math.radians(48 + 118 * i / (n - 1)); v = V(math.cos(a), math.sin(a), 0); m.limb(g, (v * 1.10 + V(-.05, .10, 0)) * hr, (v * 1.55 + V(-.12, .08, 0)) * hr, 1.35, .7, col, k=.7)
        elif name == 'flowers':
            for a, y in ((20, .62), (70, .66), (125, .62), (180, .58), (235, .62), (290, .66), (335, .62)): c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); m.ball(m.group(), V(c * 1.10 - .06, y, z * 1.08) * hr, (.95, .9, .95), col, near=.5); m.ball(m.group(), V(c * 1.22 - .06, y, z * 1.20) * hr, (.45, .45, .45), 'gold', near=.8)
        elif name in ('antlers_big', 'horns_big', 'horns_s'):
            for k in (1, -1):
                g = m.group()
                if name == 'antlers_big': m.chain(g, [V(0, .95, .60 * k) * hr, V(-.10, 1.45, 1.10 * k) * hr, V(.05, 1.95, 1.35 * k) * hr], [1.0, .8, .35], col, kin=.4, near=.2); m.limb(g, V(-.08, 1.42, 1.08 * k) * hr, V(.35, 1.70, .70 * k) * hr, .7, .3, col, near=.2); m.limb(g, V(-.08, 1.30, .98 * k) * hr, V(-.1, 1.35, 1.62 * k) * hr, .7, .3, col, near=.2)
                elif name == 'horns_big': m.chain(g, [V(0, .72, .95 * k) * hr, V(0, .92, 1.42 * k) * hr, V(.08, 1.50, 1.52 * k) * hr], [1.5, 1.15, .3], col, kin=.5, near=.2)
                else: m.limb(g, V(.1, .95, .70 * k) * hr, V(.12, 1.42, .95 * k) * hr, 1.0, .3, col, near=.2)
        elif name == 'leaf': g = m.group(); m.ball(g, V(.98, .92, .30) * hr, (.6, 1.6, 1.1), col, R=rot(0, 0, 24), near=.4); m.ball(g, V(.98, .86, -.24) * hr, (.6, 1.3, .9), col, R=rot(0, 0, -30), near=.4)
        elif name == 'fin': g = m.group(); [m.limb(g, V(math.cos(math.radians(a)) * 1.05, math.sin(math.radians(a)) * 1.05 + .1, 0) * hr, V(math.cos(math.radians(a)) * 1.55, math.sin(math.radians(a)) * 1.55 + .1, 0) * hr, 1.0, .4, col, k=.8) for a in (70, 95, 120, 145)]
        elif name == 'shell': m.ball(m.group(), V(1.06, .80, 0) * hr, (.7, 1.25, 1.35), col, near=.5)
        elif name == 'spikes3': [m.limb(m.group(), V(x, 1.0, z) * hr, V(x * 1.3, 1.62, z * 1.3) * hr, 1.0, .2, col, near=.2) for x, z in ((.35, .4), (.35, -.4), (-.3, 0))]
        elif name in ('spots', 'shrooms'):
            for a, y in ((15, 1.15), (75, .85), (140, 1.0), (200, .8), (260, 1.05), (320, .8), (45, .62), (-30, .58)):
                x, z = math.cos(math.radians(a)), math.sin(math.radians(a))
                if name == 'spots': r = math.sqrt(max(0, 1 - ((y - .42) / 1.12) ** 2)) * 1.62; m.paint(None, V(x * r - .05, y, z * r) * hr, (1.35, 1.1, 1.35), col, only=mat)
                elif a in (15, 140, 260, 320): r = 1.12; g = m.group(); m.limb(g, V(x * r * .9, y, z * r * .9) * hr, V(x * r * 1.12, y + .18, z * r * 1.12) * hr, .6, .5, 'fur_cream', near=.2); m.ball(g, V(x * r * 1.15, y + .24, z * r * 1.15) * hr, (1.3, .85, 1.3), col, near=.4)
        elif name == 'tail': m.chain(m.group(), [V(-.12, 1.68, 0) * hr, V(-.75, 1.72, 0) * hr, V(-1.35 - .08 * h.swing, 1.05, 0) * hr, V(-1.45 - .16 * h.swing, .2, 0) * hr], [.8, 1.2, 1.3, .4], col, kin=.6)
        elif name == 'feather': HT.feather(h, col)
        elif name == 'sundisc': m.ball(m.group(), V(1.10, .98, 0) * hr, (.6, 1.75, 1.75), col, near=.5); m.ball(m.group(), V(1.20, .98, 0) * hr, (.5, .85, .85), 'magic_gold', near=.8)
        elif name == 'gem': m.ball(m.group(), V(1.14, .74, 0) * hr, (.6, .95, .85), col, near=.8)
        elif name == 'drape': m.chain(m.group(), [V(-.95, .3, 0) * hr, V(-1.30 - .08 * h.swing, -.5, 0) * hr, V(-1.32 - .14 * h.swing, -1.35, 0) * hr], [2.6, 2.4, 1.6], col, kin=.8)
        elif name == 'goggles': HT.goggles(h, 'crystal_blue')
        elif name == 'flame': [m.limb(m.group(), V(x, 1.0, 0) * hr, V(x - .22, 1.0 + l, 0) * hr, 1.35, .2, c, near=.1) for x, l, c in ((.35, .55, col), (0, .85, 'ember'), (-.4, .62, col))]
        elif name in ('spires_big', 'spires'): [m.limb(m.group(), V(x, .95, z) * hr, V(x * 1.2, .95 + l, z * 1.25) * hr, 1.15, .2, col, near=.1) for x, z, l in ((.45, 0, .72), (.1, .55, .62), (.1, -.55, .62), (-.45, .3, .5), (-.45, -.3, .5))]
        elif name in ('wings', 'wings_big'):
            k2 = 1.0 if name == 'wings_big' else .72
            for k in (1, -1): g = m.group(); [m.limb(g, V(-.05, .55 + i * .10, 1.08 * k) * hr, V(-.35 - .22 * i, .55 + (.95 - .26 * i) * k2, (1.10 + .42 * k2) * k) * hr, .85, .4, col, k=.5, near=.2) for i in range(3)]
        elif name == 'furrim': m.ring(m.group(), V(.02, -.62, 0) * hr, hr[0] * 1.0, hr[2] * 1.0, 1.1, col, near=.2)
