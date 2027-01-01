"""How a song is written down (2.3.0). Tunes are written out note by note ("a4:1 c5:1 f5:2 | e5:1 ..."), harmony as chord names, bar by bar ("F | C/E | Dm | Gm7 C7"), and the players
are told how to go along with it: pads whose voices move as little as they can, harps and guitars that pick the chord apart, basses that walk to the next one, drums that vary and lead over.
Beats are counted from the start of the song; a Part knows where it lies and what its chords are. check() reads a finished song through for what an ear would stumble over."""
import re, subprocess, numpy as np
import studio
from studio import Track, SR
PC = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
SCALES = dict(major=[0, 2, 4, 5, 7, 9, 11], minor=[0, 2, 3, 5, 7, 8, 10], harm=[0, 2, 3, 5, 7, 8, 11], dorian=[0, 2, 3, 5, 7, 9, 10], lydian=[0, 2, 4, 6, 7, 9, 11], mixo=[0, 2, 4, 5, 7, 9, 10], phryg=[0, 1, 3, 5, 7, 8, 10], hijaz=[0, 1, 4, 5, 7, 8, 10])
KINDS = {'': [0, 4, 7], 'm': [0, 3, 7], '5': [0, 7], 'dim': [0, 3, 6], 'aug': [0, 4, 8], 'sus2': [0, 2, 7], 'sus4': [0, 5, 7], '6': [0, 4, 7, 9], 'm6': [0, 3, 7, 9], '7': [0, 4, 7, 10], 'maj7': [0, 4, 7, 11], 'm7': [0, 3, 7, 10], 'm7b5': [0, 3, 6, 10], 'dim7': [0, 3, 6, 9],
    '9': [0, 4, 7, 10, 2], 'maj9': [0, 4, 7, 11, 2], 'm9': [0, 3, 7, 10, 2], 'add9': [0, 4, 7, 2], 'madd9': [0, 3, 7, 2], '7sus4': [0, 5, 7, 10], '9sus4': [0, 5, 7, 10, 2], '7b9': [0, 4, 7, 10, 1], 'maj7#11': [0, 4, 7, 11, 6], 'mmaj7': [0, 3, 7, 11], '6/9': [0, 4, 7, 9, 2], '(b5)': [0, 4, 6]}
# what each can play (MIDI), and where it sounds well
RANGE = {'violins': (55, 93), 'violas': (48, 84), 'cellos': (36, 74), 'bass': (26, 57), 'violin': (55, 93), 'flute': (60, 93), 'flute_plain': (60, 93), 'piccolo': (76, 103), 'oboe': (58, 86), 'clarinet': (50, 89), 'bassoon': (34, 70), 'horn': (36, 74), 'trumpet': (54, 83), 'trombone': (38, 68), 'tuba': (29, 58), 'recorder': (52, 79), 'ocarina': (79, 96),
    'harp': (34, 94), 'concert_harp': (28, 98), 'guitar': (40, 84), 'piano': (26, 100), 'tranh': (47, 84), 'strumstick': (50, 82), 'glock': (74, 108), 'marimba': (41, 94), 'vibes': (53, 88), 'vibes_bowed': (55, 90), 'xylo': (65, 105), 'chimes': (58, 96), 'tubes': (58, 77), 'kalimba': (55, 89), 'kalimba_low': (43, 94), 'mbira': (46, 86), 'balafon': (59, 90), 'bass_pizz': (26, 57), 'psaltery': (69, 90), 'psaltery_pluck': (69, 90), 'timpani': (38, 58)}

def key_of(s):
    m = re.fullmatch(r'([a-g])(#|b)?(-?\d)', s); return PC[m[1]] + {'#': 1, 'b': -1, None: 0}[m[2]] + 12 * (int(m[3]) + 1)
def name_of(k): return ['c', 'c#', 'd', 'eb', 'e', 'f', 'f#', 'g', 'ab', 'a', 'bb', 'b'][k % 12] + str(k // 12 - 1)

# who sits where: the instrument, how loud against the tune (LU), left to right, how far back
SEAT = dict(gtr=('guitar', -6, -.28, .22), gtr2=('guitar', -8, .36, .26), clar=('clarinet', 0, .12, .30), clar2=('clarinet', -4, -.2, .34), fl=('flute', 0, .20, .34), fl2=('flute_plain', -4, -.24, .38), pic=('piccolo', -6, .3, .4), ob=('oboe', -.5, -.12, .34), bn=('bassoon', -1, .25, .34), rec=('recorder', -.5, .10, .30), oc=('ocarina', -3, -.18, .36),
    hn=('horn', -1.5, -.34, .5), hn2=('horn', -7, -.42, .52), tpt=('trumpet', -1, .18, .5), tpt2=('trumpet', -5, .28, .5), tbn=('trombone', -6, .40, .5), tbn2=('trombone', -7, .46, .5), tba=('tuba', -8, .32, .45), tbs=('trombone_stac', -6, .40, .45), hns=('horn_stac', -7, -.36, .46), tps=('trumpet_stac', -6, .2, .46), tus=('tuba_stac', -8, .3, .4),
    v1=('violins', -14, -.42, .46), v2=('violins', -14.5, -.16, .46), va=('violas', -13.5, .14, .44), vc=('cellos', -12.5, .34, .42), cb=('bass', -9, .28, .38), tune=('violins', 0, -.22, .42), vat=('violas', -1, .08, .38), cel=('cellos', 0, .24, .32), z1=('violins_pizz', -9, -.36, .36), z2=('violas_pizz', -9.5, .10, .36), z3=('cellos_pizz', -8.5, .32, .34), db=('bass_pizz', -8, .05, .18),
    s1=('violins_spic', -10, -.38, .38), s2=('violas_spic', -10, .12, .38), s3=('cellos_spic', -8, .32, .34), s4=('bass_spic', -9, .26, .32), t1=('violins_trem', -15, -.38, .5), t2=('violas_trem', -15, .14, .5), t3=('cellos_trem', -13, .34, .46), hp=('harp', -7.5, -.5, .4), hp2=('concert_harp', -7.5, -.5, .42), pno=('piano', -8, -.15, .36),
    vib=('vibes', -8, -.42, .42), vbw=('vibes_bowed', -12, .4, .6), kal=('kalimba', -7.5, .45, .36), kalo=('kalimba_low', -8, .4, .36), mbi=('mbira', -8, -.42, .32), mar=('marimba', -7.5, .36, .34), bal=('balafon', -8, -.34, .34), xy=('xylo', -9, .36, .36), gl=('glock', -13, -.32, .5), ch=('chimes', -10, .34, .5), tub=('tubes', -11, -.1, .62), psal=('psaltery', -4, -.2, .5), psp=('psaltery_pluck', -9, .4, .42), tra=('tranh', -3, .2, .3), tra2=('tranh', -8, -.36, .34), stk=('strumstick', -8, .38, .26),
    tim=('timpani', -10, 0, .5), kit=('kit', -11, 0, .26), kit2=('kit', -16, .30, .22), kit3=('kit', -15, -.30, .34), kit4=('kit', -14, .1, .5), stf=('flute_stac', -5, .2, .34), stc=('clarinet_stac', -5, .1, .3), stb=('bassoon_stac', -6, .28, .32), sto=('oboe_stac', -6, -.14, .34))

# The Theme, which every part of the soundtrack comes back to (it is from the first songs of the game, all of which he marked as good). Steps of the scale, 1 the keynote.
# Eight bars that rise and eight that answer; the same in three-four time, in six-eight (six to the bar) and in seven.
THEME = '3:1 5 8:2 | 7:1 6 3:2, | 4:1 6 8 9 | 9:2 7, | 10:1.5 9:.5 8:2 | 6:1 8 10:2, | 11:1 10 9 7 | 8:3 r:1'
REPLY = '11:2 10:1 8 | 10:2 8:1 5, | 9:1 8 6 4 | 5:3 r:1 | 10:1 10:.5 11 12:2 | 11:1 10 8:2, | 9:1 11 10 9 | 8:3 r:1'
WALTZ = '3:1 5 8 | 7:2 5:1 | 3:2 r:1 | 4:1 6 8 | 9:2 7:1, | 10:1.5 9:.5 8:1 | 6:1 7 5 | 5:2 r:1'
WALTZ2 = '10:2 11:1 | 10:1 8 5, | 9:2 10:1 | 9:1 7 5, | 8:1 9 10 | 11:2 9:1, | 10:1 8 6 | 8:2 r:1'
JIG = '3:1 4 5 8:2 5:1 | 7:1 6 5 3:3, | 4:1 5 6 8:2 6:1 | 9:3 7, | 10:2 9:1 8:2 6:1 | 8:1 9 10 8:3, | 9:2 7:1 6 5 4 | 8:5 r:1'
JIG2 = '10:3 10:2 9:1 | 8:2 9:1 10:3, | 11:3 11:2 10:1 | 9:5 r:1 | 10:1 9 8 6:2 5:1 | 8:2 9:1 10:2 8:1, | 9:2 7:1 5:2 7:1 | 8:5 r:1'
SEVEN = '3:2 5 8:3 | 7:2 6 3:3, | 4:2 6 9:3 | 8:4 7:3, | 10:2 9 8:3 | 6:2 8 10:3, | 11:2 9 7:3 | 8:5 r:2'

class Chord:
    def __init__(s, t, up=0):
        b = None; body = t
        if '/' in t and not t.endswith('6/9'): body, b = t.rsplit('/', 1)
        m = re.fullmatch(r'([A-G])(#|b)?(.*)', body); s.name = t; s.root = (PC[m[1].lower()] + {'#': 1, 'b': -1, None: 0}[m[2]] + up) % 12; s.iv = KINDS[m[3]]; s.pcs = [(s.root + i) % 12 for i in s.iv]
        if b: q = re.fullmatch(r'([A-G])(#|b)?', b); s.bass = (PC[q[1].lower()] + {'#': 1, 'b': -1, None: 0}[q[2]] + up) % 12
        else: s.bass = s.root
        s.fifth = (s.root + ([i for i in s.iv if i in (6, 7, 8)] or [7])[0]) % 12; s.third = (s.root + ([i for i in s.iv if i in (3, 4)] or [i for i in s.iv if i in (2, 5)] or [7])[0]) % 12
    def ladder(s, lo, hi): return [k for k in range(lo, hi + 1) if k % 12 in s.pcs]

class Part:
    """A stretch of the song: where it starts (beats), how many bars, its chords as [(beat, beats, Chord)]."""
    def __init__(s, song, at, chords):
        s.song, s.at, s.ch = song, at, []; bars = [b.strip() for b in chords.replace('\n', ' ').split('|')]; bars = [b for b in bars if b]; s.bars = len(bars); last = None
        for i, b in enumerate(bars):
            if b == '%': b = last
            last = b; q = b.split(); known = [float(x.split(':')[1]) if ':' in x else None for x in q]; free = (song.beats - sum(k or 0 for k in known)) / max(1, known.count(None)); t = at + i * song.beats
            for x, k in zip(q, known):
                d = k if k is not None else free; s.ch.append((t, d, Chord(x.split(':')[0], song.tp))); t += d
        s.beats = s.bars * song.beats; s.end = at + s.beats
    def bar(s, n): return s.at + n * s.song.beats
    def sub(s, a, b):
        """Some of its bars as a part of their own."""
        q = object.__new__(Part); q.song = s.song; q.at = s.bar(a); q.bars = b - a; q.beats = q.bars * s.song.beats; q.end = s.bar(b); q.ch = [c for c in s.ch if q.at - 1e-6 <= c[0] < q.end - 1e-6]; return q
    def chord_at(s, beat):
        for t, d, c in s.ch:
            if t - 1e-6 <= beat < t + d - 1e-6: return c
        return s.ch[-1][2]

class Song:
    def __init__(s, name, bpm, beats=4, key='C', mode='major', seed=1, T=2.0, dark=1.0, wet=1.0, target=-18.0, air=0.0, swing=0.0, tp=0, hold=.45):
        """tp: written in one key and played so many half tones higher (tunes and chords; where pads and harps lie stays)."""
        s.name, s.bpm, s.beats, s.seed, s.T, s.dark, s.wet, s.target, s.air, s.swing, s.tp, s.hold = name, bpm, beats, seed, T, dark, wet, target, air, swing, tp, hold; s.rng = np.random.default_rng(seed); s.key(key, mode); s.tr = {}; s.ev = []; s.parts = []; s.pos = 0.0; s.tempi = [(0.0, bpm)]; s.lead = {}; s.dyn_pts = []; s.marks = []; s.tail = 5.0; s.sung = []; s.sung_all = []
    def key(s, k, mode): s.mode = mode; s.tonic = PC[k[0].lower()] + {'#': 1, 'b': -1}.get(k[1:2], 0) + s.tp; s.scale = [(s.tonic + i) % 12 for i in SCALES[mode]]
    def add(s, name, inst, vol=0.0, pan=0.0, far=.3, **k): s.tr[name] = Track(inst, vol, pan, far, **k); return name
    def band(s, names, **less):
        """Everybody at once, each in the usual seat (SEAT); gtr=-8 says how loud, gtr=dict(far=.5) anything else."""
        for n in names.split():
            i, vol, pan, far = SEAT[n]; q = less.get(n, {}); k = dict(q) if isinstance(q, dict) else {'vol': q}; s.add(n, k.pop('inst', i), k.pop('vol', vol), k.pop('pan', pan), k.pop('far', far), **k)
    def part(s, chords, name=''): p = Part(s, s.pos, chords); s.pos = p.end; s.parts.append(p); s.marks.append((p.at, name)); return p
    # ---- time
    def tempo(s, beat, bpm): s.tempi.append((beat, bpm))
    def slow(s, a, b, to):
        """Holding back from beat a to b, down to `to` of the tempo, and on as before."""
        s.tempi += [(a, None), (b, ('x', to)), (b + 1e-4, None)]
    def breathe(s, *parts, to=.92, beats=3):
        """A song without drums takes a breath at the end of a part: it holds back a little over the last beats."""
        for p in parts: s.slow(p.end - beats, p.end, to)
    def clock(s):
        """Seconds for any beat."""
        pts = []; base = s.bpm; steady = sorted([t for t in s.tempi if t[1] is not None and not isinstance(t[1], tuple)]); grid = np.arange(0, s.pos + 65, 1 / 48); bp = np.full(len(grid), float(steady[0][1]))
        for t, v in steady[1:]: bp[grid >= t - 1e-9] = v
        for i, (t, v) in enumerate(s.tempi):
            if isinstance(v, tuple): a = s.tempi[i - 1][0]; m = (grid >= a) & (grid <= t); k = (grid[m] - a) / max(1e-6, t - a); bp[m] *= 1 - (1 - v[1]) * k ** 1.4
        sec = np.concatenate([[0], np.cumsum(60 / bp[:-1] / 48)]); return lambda b: np.interp(b, grid, sec)
    # ---- notes
    def put(s, who, beat, dur, key, vel, slur=False, short=False):
        if s.swing and abs(beat * 2 % 2 - 1) < 1e-6: beat += s.swing
        s.ev.append([who, beat, dur, key, vel, slur, short])
    def steps(s, text, root, mode=None):
        """A tune written in steps of the scale ("3:1 5 8:2 | 7:1 6 3:2", 1 the keynote, 8 the one above, 0 and -1 under it; 7# a half tone higher) as one in notes. root: where its 1 lies."""
        sc = SCALES[mode or s.mode]; k0 = key_of(root); out = []
        for tok in text.split():
            m = re.fullmatch(r"(\^?)(-?\d+)([#b]?)((?::[\d./]+)?[~'>,]*)", tok)
            if not m: out.append(tok); continue
            o, i = divmod(int(m[2]) - 1, 7); out.append(m[1] + name_of(k0 + 12 * o + sc[i] + {'#': 1, 'b': -1, '': 0}[m[3]]) + m[4])
        return ' '.join(out)
    def read(s, text, at=0.0):
        """A tune as [(beat, beats, key or None, signs)]; every bar line is checked. Signs: ' short, > leant on, , a breath after it, ~ tied to the next; ^x is a grace note before the next."""
        out = []; t = at; grace = []; tie = None; last = 1.0
        for tok in text.replace('\n', ' ').split():
            if tok == '|':
                off = (t - at) % s.beats
                if min(off, s.beats - off) > 1e-6: raise ValueError('%s: bar line %.3f beats off after "%s"' % (s.name, off, ' '.join(text.split()[:0]) + str(out[-3:])))
                continue
            if tok[0] == '^': grace.append(key_of(tok[1:]) + s.tp); continue
            m = re.fullmatch(r"(r|[a-g][#b]?-?\d)(?::([\d./]+))?([~'>,]*)", tok)
            if not m: raise ValueError('%s: what is "%s"?' % (s.name, tok))
            d = last if m[2] is None else (float(m[2].split('/')[0]) / float(m[2].split('/')[1]) if '/' in m[2] else float(m[2])); last = d; k = None if m[1] == 'r' else key_of(m[1]) + s.tp
            if tie is not None and k == out[-1][2]: out[-1][1] += d; out[-1][3] = m[3].replace('~', '')
            else: out.append([t, d, k, m[3].replace('~', ''), grace])
            grace = []; tie = True if '~' in m[3] else None; t += d
        s.read_end = t; return out
    def mel(s, who, at, text, vel=84, up=0, lead=True, arch=7.0, legato=True, hum=True, ends=None):
        """A tune for a soloist or a section. Phrases rise and fall: up to a breath or a rest each grows toward its highest note and lets go after it."""
        notes = s.read(text, at) if isinstance(text, str) else [[at + n[0], *n[1:]] for n in text]      # (a list holds keys as they sound)
        if ends is not None and abs(s.read_end - ends) > 1e-6: raise ValueError('%s: a tune of %g beats, not %g' % (s.name, s.read_end - at, ends - at))
        phrases = [[]]
        for n in notes:
            if n[2] is None:
                if phrases[-1]: phrases.append([])
                continue
            phrases[-1].append(n)
            if ',' in n[3]: phrases.append([])
        inst = s.tr[who].inst; held = inst in studio.HELD
        s.sung += [(n[0], n[1], n[2] + up) for n in notes if n[2] is not None and n[1] >= .7]
        if lead: s.sung_all += [(n[0], n[1], n[2] + up) for n in notes if n[2] is not None]
        for ph in phrases:
            if not ph: continue
            a, b = ph[0][0], ph[-1][0] + ph[-1][1]; ks = [n[2] for n in ph]; lo, hi = min(ks), max(ks); top = next(n[0] for n in ph if n[2] == hi); top = min(max(top, a + (b - a) * .3), a + (b - a) * .75)
            for i, (t, d, k, sg, gr) in enumerate(ph):
                x = (t - a) / max(.01, top - a) if t <= top else 1 - .8 * (t - top) / max(.01, b - top); v = vel + arch * (np.clip(x, 0, 1) - .5) + (3.5 * ((k - lo) / max(1, hi - lo) - .5)) + (2.5 if abs((t - s.parts_bar0) % s.beats) < 1e-6 else 0) + (11 if '>' in sg else 0)
                if d < .45: v -= 2
                end = i == len(ph) - 1; dd = d * (.42 if "'" in sg else (.9 if end and d > 1 else (.97 if end else 1.0 if held else 1.02)))
                for j, g in enumerate(gr): s.put(who, t - .11 * (len(gr) - j), .1, g + up, v - 10, held and legato and j > 0)
                s.put(who, t, dd, k + up, v, held and legato and i > 0 and "'" not in ph[i - 1][3], "'" in sg)
                if lead: s.lead.setdefault(who, []).append((t, d, k + up))
        return notes
    parts_bar0 = 0.0
    def under(s, who, notes, at=0.0, vel=70, gap=(3, 9), up=0, part=None, want=-2):
        """A second voice below a tune (want: -2 a third, -5 a sixth): along the scale, and onto the chord wherever the tune stands on a beat."""
        out = []; prev = None; ladder = [k for k in range(20, 110) if k % 12 in s.scale]
        for t, d, k, sg, gr in notes:
            if k is None: out.append([t, d, None, sg, []]); prev = None; continue
            c = next((p for p in s.parts if p.at - 1e-6 <= t < p.end - 1e-6), s.parts[-1]).chord_at(t); near = [q for q in range(k - gap[1], k - gap[0] + 1)]; i = min(range(len(ladder)), key=lambda j: abs(ladder[j] - k)); goal = ladder[max(0, i + want)]; strong = d >= .99 or abs(t % 1) < 1e-6
            def cost(q):
                z = abs(q - goal) * 1.0 + (0 if q % 12 in c.pcs else (5.0 if strong else 1.2)) + (0 if (q % 12 in s.scale or q % 12 in c.pcs) else 6)
                if (k - q) % 12 in (5, 6, 10, 11, 1, 2): z += 2.0
                if (k - q) % 12 in (0, 7) and prev and (prev[0] - prev[1]) % 12 == (k - q) % 12 and prev[0] != k: z += 6
                if prev: z += .35 * max(0, abs(q - prev[1]) - 4)
                return z
            q = min(near, key=cost); out.append([t, d, q, sg, []]); prev = (k, q)
        s.mel(who, 0.0, [[n[0], *n[1:]] for n in out], vel=vel, up=up, lead=False); return out
    def answer(s, who, notes, lo, hi, fig='r u u', rate=.5, vel=56, least=2.4, every=1, skip=0):
        """Where a tune holds a note or rests (for `least` beats and more), somebody else says a few notes of the chord, in the second half of the gap, and is silent again before it goes on.
        fig: one sign for each note: u up the chord, d down, = the same again, r a rest. Nothing is played over a tune that moves."""
        L, H = key_of(lo), key_of(hi); gaps = []; i = 0; turn = 0; out = []
        while i < len(notes):
            t, d, k = notes[i][:3]; j = i + 1
            while j < len(notes) and notes[j][2] is None: d += notes[j][1]; j += 1
            if k is not None and d >= least - 1e-6: gaps.append((t, d, k, notes[j][2] if j < len(notes) else None))
            i = j
        for n, (t, d, k, nx) in enumerate(gaps):
            if n < skip or (n - skip) % every: continue
            marks = fig.split(); need = len(marks) * rate; a = t + d - need
            if a < t + .9: a = t + 1.0; marks = marks[:int(round((t + d - a) / rate))]
            c = next((p for p in s.parts if p.at - 1e-6 <= a < p.end - 1e-6), s.parts[-1]).chord_at(a); lad = c.ladder(L, H)
            if not lad: continue
            ups = sum(m == 'u' for m in marks) - sum(m == 'd' for m in marks); near = k
            while near > H: near -= 12
            while near < L: near += 12
            q = min(range(len(lad)), key=lambda z: abs(lad[z] - near)); q = min(max(q, max(0, -ups)), max(0, len(lad) - 1 - max(0, ups))); first = True
            for m_, sign in enumerate(marks):
                if sign == 'r': continue
                if not first: q = min(max(q + {'u': 1, 'd': -1, '=': 0}[sign], 0), len(lad) - 1)
                first = False; t2 = a + m_ * rate; c2 = next((p for p in s.parts if p.at - 1e-6 <= t2 < p.end - 1e-6), s.parts[-1]).chord_at(t2)
                if c2 is not c: lad2 = c2.ladder(L, H); q = min(range(len(lad2)), key=lambda z: abs(lad2[z] - lad[min(q, len(lad) - 1)])); lad, c = lad2, c2
                s.put(who, t2, rate * (1.9 if m_ == len(marks) - 1 and s.tr[who].inst not in studio.HELD else .96), lad[q], vel + 3 * m_, s.tr[who].inst in studio.HELD and m_ > 0 and marks[m_ - 1] != 'r'); out.append((t2, lad[q]))
        return out
    def tenor(s, who, p, lo, hi, vel=64, rate=2.0, rest=()):
        """A slow line under a tune: chord notes, mostly next to one another, moving the other way than the tune does and never a half tone from it. rest: bars in which it is silent."""
        L, H = key_of(lo), key_of(hi); slots = [(t + i * min(rate, d), min(rate, d), c) for t, d, c in p.ch for i in range(max(1, int(round(d / rate))))]; slots = [q for q in slots if int((q[0] - p.at) // s.beats) not in rest]; sung = sorted(s.sung_all)
        def over(a, b): return [(k, min(b, t + d) - max(a, t)) for t, d, k in sung if min(b, t + d) - max(a, t) > .2]
        best = {None: (0.0, [])}; was = None
        for t, d, c in slots:
            tune = over(t, t + d); first = next((k for a, b, k in sung if a - 1e-6 <= t < a + b - 1e-6), None); new = {}
            for k in c.ladder(L, H):
                z0 = sum(6.0 * min(o, 1.5) for q, o in tune if abs(q - k) in (1, 13)) + sum(.9 * min(o, 1.5) for q, o in tune if (q - k) % 12 == 0) + sum(1.2 for q, o in tune if 0 < abs(q - k) < 3) + sum(3.0 for q, o in tune if k > q) + (0 if k % 12 in (c.third,) else .35)
                for pk, (z, line) in best.items():
                    if pk is None: y = z0 + .12 * abs(k - (L + H) / 2)
                    else:
                        v = k - pk; y = z + z0 + (1.3 if v == 0 else 0 if abs(v) <= 2 else .7 if abs(v) <= 4 else 2.2 if abs(v) <= 7 else 7.0) + .06 * abs(k - (L + H) / 2)
                        if first is not None and was is not None and first != was:
                            if (first - was) * v < 0: y -= .5
                            if (first - k) % 12 in (0, 7) and (was - pk) % 12 == (first - k) % 12: y += 4.0
                        if len(line) > 1 and v and abs(v) > 4 and abs(line[-1] - line[-2]) > 4: y += 3.0
                    if k not in new or y < new[k][0]: new[k] = (y, line + [k])
            best, was = new, first
        line = min(best.values(), key=lambda q: q[0])[1]; notes = []
        for (t, d, c), k in zip(slots, line):
            if notes and notes[-1][2] == k and abs(notes[-1][0] + notes[-1][1] - t) < 1e-6 and notes[-1][1] < 2 * rate: notes[-1][1] += d
            else: notes.append([t, d, k, '', []])
        for n in notes:
            if (n[0] + n[1] - p.at) % (4 * s.beats) < 1e-6: n[3] = ','
        s.mel(who, 0.0, notes, vel=vel, lead=False, arch=4.0); return notes
    # ---- going along
    def voices(s, p, lo, hi, n, top=None, mind=False):
        """The chords of a part as n voices each, every one moving as little as it can. mind: and none of them a half tone from a tune that is sung over it. Returns [(beat, beats, [keys low to high])]."""
        out = []; prev = getattr(s, '_v', {}).get((lo, hi, n))
        for t, d, c in p.ch:
            tones = c.ladder(lo, hi); best = None; import itertools; near = {k: 0.0 for k in tones}
            if mind:
                for a, l, q in s.sung:
                    o = min(a + l, t + d) - max(a, t)
                    if o > .4 and abs(q - tones[0]) < 40:
                        for k in tones: near[k] += min(o, 2) * (5.0 if abs(k - q) == 1 else 2.6 if k - q == -13 else .5 if abs(k - q) == 2 else 0)
            for v in itertools.combinations(tones, n):
                pcs = set(k % 12 for k in v); z = sum(near[k] for k in v)
                for need in set([c.third] + [(c.root + i) % 12 for i in c.iv if i in (9, 10, 11) and len(c.iv) > 3]):
                    if need not in pcs: z += 7
                # (close together down low is mud)
                z += 2.2 * (len(set(c.pcs)) - len(pcs) if n >= len(set(c.pcs)) else 0) + 3.0 * sum(1 for a, b in zip(v, v[1:]) if b - a < 3 and a < 60) + 9 * sum(1 for a, b in zip(v, v[1:]) if b - a < 2) + 5 * sum(1 for a, b in zip(v, v[1:]) if a < 47 and b - a < 7) + 3 * sum(1 for a, b in zip(v, v[1:]) if 47 <= a < 53 and b - a < 4) + .5 * sum(max(0, b - a - 9) for a, b in zip(v, v[1:])) + 1.5 * (sum(1 for k in v if k % 12 == c.third) - 1 if c.third in pcs else 0)
                if prev:
                    z += sum(abs(a - b) for a, b in zip(v, prev)) * .9 + 1.2 * sum(1 for a, b in zip(v, prev) if abs(a - b) > 5)
                    for i in range(n):
                        for j in range(i + 1, n):
                            if (v[j] - v[i]) % 12 in (0, 7) and (prev[j] - prev[i]) % 12 == (v[j] - v[i]) % 12 and v[i] != prev[i]: z += 3
                else: z += .25 * abs(sum(v) / n - (lo + hi) / 2)
                if top: z += .5 * max(0, v[-1] - top)
                if best is None or z < best[0]: best = (z, v)
            if best is None: raise ValueError('%s: no room for %s between %s and %s' % (s.name, c.name, name_of(lo), name_of(hi)))
            out.append((t, d, list(best[1]))); prev = best[1]
        if not hasattr(s, '_v'): s._v = {}
        s._v[(lo, hi, n)] = prev; return out
    def pad(s, who, p, lo, hi, vel=56, n=None, top=None, rebow=2.0, swell=True):
        """Held chords. who: one name, or a list from the lowest voice to the highest. A voice that stays where it is isn't struck again (for so many bars)."""
        names = who if isinstance(who, list) else [who] * (n or 3); n = len(names); vs = s.voices(p, key_of(lo), key_of(hi), n, key_of(top) if top else None, True)
        for i in range(n):
            cur = None
            for t, d, v in vs:
                if cur and cur[2] == v[i] and t - cur[0] < rebow * s.beats - 1e-6: cur[1] += d
                else:
                    if cur: s.put(names[i], cur[0], cur[1] + .06, cur[2], vel + s.rng.normal(0, 1.5), True)
                    cur = [t, d, v[i]]
            s.put(names[i], cur[0], cur[1] + .02, cur[2], vel, True)
        return vs
    def arp(s, who, p, pat, rate=.5, lo='c3', hi='c6', vel=62, ring=1.6, accent=7, drift=True, bass=True):
        """The chord picked apart: pat is steps on the ladder of its tones ("0 2 4 5 4 2"), '.' a rest, 0 the lowest. With bass, step 0 is the chord's own bass."""
        L, H = key_of(lo), key_of(hi); steps = pat.split(); prev = None
        for t, d, c in p.ch:
            lad = c.ladder(L, H); b0 = next(k for k in range(L, L + 12) if k % 12 == (c.bass if bass else c.root)) if bass else None
            if bass: lad = [b0] + [k for k in lad if k > b0]
            elif prev is not None: i = min(range(min(len(lad), 6)), key=lambda j: abs(lad[j] - prev)); lad = lad[i:]
            prev = lad[0]; m = int(round(d / rate)); base = int(round((t - p.at) / rate))
            for i in range(m):
                st = steps[(base + i) % len(steps)] if not bass else steps[i % len(steps)]
                if st == '.': continue
                for q in st.split('+'):
                    k = lad[min(int(q), len(lad) - 1)]; s.put(who, t + i * rate, rate * ring, k, vel + (accent if i == 0 else (accent * .4 if (i * rate) % 1 == 0 else -accent * .3)) + s.rng.normal(0, 2.2))
    def pick(s, who, p, pat, rate=.5, vel=64, lo=40, mid=(55, 76), hold=1.0):
        """A guitar's right hand: B the bass string, b its fifth, 1 to 4 the upper strings from low to high, '.' nothing; "B+3" together. The left hand keeps what it can."""
        steps = pat.split(); prev = None
        for t, d, c in p.ch:
            tones = [k for k in range(mid[0], mid[1] + 1) if k % 12 in c.pcs]; import itertools; best = None
            for v in itertools.combinations(tones, 4):
                if v[-1] - v[0] > 19 or any(b - a < 2 for a, b in zip(v, v[1:])): continue
                z = (0 if c.third in [k % 12 for k in v] else 6) + sum(4 for i in c.iv[3:] if (c.root + i) % 12 not in [k % 12 for k in v]) + (sum(abs(a - b) for a, b in zip(v, prev)) * .8 if prev else abs(sum(v) / 4 - sum(mid) / 2) * .3) + 2 * sum(1 for a, b in zip(v, v[1:]) if b - a < 3)
                if best is None or z < best[0]: best = (z, v)
            prev = best[1]; B = next(k for k in range(lo, lo + 12) if k % 12 == c.bass); f = next((k for k in range(B + 1, B + 12) if k % 12 == (c.fifth if c.fifth != c.bass else c.root)), B)
            for i in range(int(round(d / rate))):
                st = steps[i % len(steps)]
                if st == '.': continue
                for q in st.split('+'):
                    k = B if q == 'B' else f if q == 'b' else prev[int(q) - 1]; left = d - i * rate; s.put(who, t + i * rate, min(left, (2.0 if q in 'Bb' else 1.3) * hold), k, vel + (6 if q == 'B' else 0) + (3 if i == 0 else 0) + s.rng.normal(0, 2.5))
    def strum(s, who, p, pat, rate=.5, vel=60, lo='e3', hi='e5', n=4, spread=.022):
        """Chords across the strings: D down, d a lighter one, u up, '.' ring on."""
        vs = s.voices(p, key_of(lo), key_of(hi), n); steps = pat.split()
        for t, d, v in vs:
            m = int(round(d / rate)); base = int(round((t - p.at) / rate))
            for i in range(m):
                st = steps[(base + i) % len(steps)] if d < s.beats else steps[i % len(steps)]
                if st == '.': continue
                run = 1
                while i + run < m and steps[(i + run) % len(steps)] == '.': run += 1
                ks = v if st != 'u' else v[::-1][:3]
                for j, k in enumerate(ks): s.put(who, t + i * rate + j * spread * s.bpm / 60, run * rate, k, vel + {'D': 6, 'd': -4, 'u': -9}[st] + s.rng.normal(0, 2) - j * 1.2)
    def chop(s, who, p, pat, rate=.5, vel=60, lo='c4', hi='c6', n=3, length=.45):
        """Short chords in a rhythm: x, X stronger, o softer, '.' rest."""
        names = who if isinstance(who, list) else [who] * n; vs = s.voices(p, key_of(lo), key_of(hi), len(names)); steps = pat.replace(' ', '')
        for t, d, v in vs:
            base = int(round((t - p.at) / rate))
            for i in range(int(round(d / rate))):
                st = steps[(base + i) % len(steps)]
                if st == '.': continue
                for w, k in zip(names, v): s.put(w, t + i * rate, rate * length, k, vel + {'x': 0, 'X': 11, 'o': -11}[st] + s.rng.normal(0, 2), False, True)
    def bass(s, who, p, pat, vel=72, lo=29, short=False):
        """R the chord's bass, 5 its fifth, 3 its third, 8 the octave, a a step on the way to the next chord, '.' a rest; each with its beats ("R:2 5:1 a:1"). The pattern starts again with every chord."""
        toks = [(x.split(':')[0], float(x.split(':')[1])) for x in pat.split()]; n = len(p.ch); last = None
        for i, (t, d, c) in enumerate(p.ch):
            B = min((k for k in range(lo, lo + 19) if k % 12 == c.bass), key=lambda k: abs(k - (last if last else lo + 7)) + (2 if k > lo + 12 else 0)); last = B; nx = p.ch[i + 1][2] if i + 1 < n else p.ch[0][2]; N = min((k for k in range(lo, lo + 19) if k % 12 == nx.bass), key=lambda k: abs(k - B)); u = 0.0; j = 0
            while u < d - 1e-6:
                w, l = toks[j % len(toks)]; j += 1; l = min(l, d - u)
                if w != '.':
                    if w == 'R': k = B
                    elif w == '8': k = B + 12
                    elif w == '5': k = min((q for q in range(B - 7, B + 9) if q % 12 == (c.fifth if c.fifth != c.bass else c.root)), key=lambda q: (q < lo, abs(q - B)))
                    elif w == '3': k = next(q for q in range(B + 1, B + 12) if q % 12 == c.third) if c.third != c.bass else B + 12 if B < 40 else B
                    else:
                        if u + l < d - 1e-6: k = B + 7 if (B + 7) % 12 in c.pcs else B
                        else: cand = [q for q in (N - 2, N - 1, N + 1, N + 2) if q % 12 in s.scale and q != B] or [N + 2]; k = min(cand, key=lambda q: abs(q - B) + (0 if q >= lo else 20)) if N != B else (min((q for q in range(B - 7, B + 9) if q % 12 == c.fifth), key=lambda q: (q < lo, abs(q - B))))
                    s.put(who, t + u, l * (.5 if short else .96), k, vel + (5 if u == 0 else -3) + s.rng.normal(0, 2), not short, short)
                u += l
    def drum(s, who, p, pat, vel=70, rate=None, fill=None, ease=.06):
        """who: (track, drum). pat: one or more bars of x X o . with | between them, going round; fill: what the last bar of every eight has instead. Now and then a soft stroke is left out."""
        tr, dr = who; bars = [b.replace(' ', '') for b in pat.split('|')]
        for b in range(p.bars):
            q = bars[b % len(bars)] if not (fill and (b % 8 == 7 or b == p.bars - 1)) else fill.replace(' ', '')
            r = s.beats / len(q)
            for i, c in enumerate(q):
                if c == '.' or (c == 'o' and s.rng.random() < ease): continue
                s.put(tr, p.bar(b) + i * r, .1, dr, vel + {'x': 0, 'X': 14, 'o': -18}[c] + s.rng.normal(0, 3))
    def hit(s, tr, dr, beat, vel=80): s.put(tr, beat, .1, dr, vel)
    def run(s, who, beat, beats, lo, hi, chord=None, vel=54, up=True):
        """A sweep across a harp, along the chord or the scale, ending at `beat`."""
        ks = [k for k in range(key_of(lo), key_of(hi) + 1) if k % 12 in (Chord(chord, s.tp).pcs if chord else s.scale)]; ks = ks if up else ks[::-1]
        for i, k in enumerate(ks): s.put(who, beat - beats + beats * (i / len(ks)) ** .92, 2.0, k, vel + 14 * i / len(ks) - 5)
    def level(s, beat, db, who=None): s.dyn_pts.append((beat, db, who))
    def swell(s, a, b, db0, db1, who=None): s.level(a, db0, who); s.level(b, db1, who)
    # ---- out
    def length(s): return float(s.clock()(s.pos))
    def render(s, stems=None):
        ck = s.clock()
        for t in s.tr.values(): t.notes = []; t.dyn = []
        for who, b, d, k, v, slur, short in s.ev: a, e = float(ck(b)), float(ck(b + d)); s.tr[who].notes.append([a, e - a, k, v, slur, short])
        for w in s.tr:
            pts = sorted([(float(ck(b)), db) for b, db, x in s.dyn_pts if x is None or w == x or (isinstance(x, (list, tuple)) and w in x)])
            if pts: s.tr[w].dyn = [(0.0, pts[0][1])] + pts
        return studio.render(s.tr, s.length(), s.tail, s.T, s.dark, s.wet, s.target, stems, s.seed, s.air, s.hold)

# ------------------------------------------------------------------ reading it through
def check(s):
    """What an ear would stumble over: notes an instrument hasn't got, tunes that stand on a wrong note, two players a half tone apart."""
    out = []
    for who, b, d, k, v, *_ in s.ev:
        t = s.tr[who].inst
        if t == 'kit': continue
        lo, hi = RANGE.get(t, (0, 127))
        if not lo <= k <= hi: out.append('range: %s has no %s (beat %.1f)' % (who, name_of(k), b))
    def chord(t): return next((p for p in s.parts if p.at - 1e-6 <= t < p.end - 1e-6), s.parts[-1]).chord_at(t)
    for who, ns in s.lead.items():
        ns = sorted(ns)
        for i, (t, d, k) in enumerate(ns):
            c = chord(t); strong = any(abs((t % s.beats) - b) < 1e-6 for b in {4: (0, 2), 3: (0,), 6: (0, 3), 7: (0, 4)}.get(s.beats, (0,)))      # (where a bar leans)
            if k % 12 in c.pcs or not (strong and d >= .95): continue
            nx = ns[i + 1] if i + 1 < len(ns) else None; step = nx and abs(nx[2] - k) <= 2 and nx[0] - (t + d) < .3
            if not step or d >= 2.01: out.append('tune: %s stands on %s over %s at bar %d beat %.1f for %.1f' % (who, name_of(k), c.name, t // s.beats + 1, t % s.beats + 1, d))
        # ("the melodies are sometimes all over the place") a tune goes mostly by step; after a leap it turns back or stays near; it never leaps twice the same way beyond an octave, and it breathes
        runs = [[]]
        for i, n in enumerate(ns):
            if runs[-1] and n[0] - (runs[-1][-1][0] + runs[-1][-1][1]) > .24: runs.append([])
            runs[-1].append(n)
        for r in runs:
            if r and r[-1][0] + r[-1][1] - r[0][0] > 8.1 * s.beats: out.append('breath: %s goes on for %.0f beats from bar %d' % (who, r[-1][0] + r[-1][1] - r[0][0], r[0][0] // s.beats + 1))
            for a, b, c_ in zip(r, r[1:], r[2:]):
                x, y = b[2] - a[2], c_[2] - b[2]
                if abs(x) > 12: out.append('leap: %s goes %+d at bar %d' % (who, x, b[0] // s.beats + 1))
                if abs(x) >= 7 and x * y > 0 and abs(y) > 2: out.append('leap: %s goes on %+d after %+d at bar %d' % (who, y, x, b[0] // s.beats + 1))
                if abs(x) >= 5 and abs(y) >= 5 and a[1] < 1.9 and b[1] < 1.9: out.append('leap: %s leaps twice (%+d %+d) at bar %d' % (who, x, y, b[0] // s.beats + 1))
        for p, (_, nm) in zip(s.parts, s.marks):
            ks = [n[2] for n in ns if p.at - 1e-6 <= n[0] < p.end - 1e-6]
            if ks and max(ks) - min(ks) > 19: out.append('range: %s goes over %d half tones in %s' % (who, max(ks) - min(ks), nm))
    held = sorted([e for e in s.ev if s.tr[e[0]].inst in studio.HELD], key=lambda e: e[1]); seen = set()
    for i, a in enumerate(held):
        for b in held[i + 1:]:
            if b[1] >= a[1] + a[2] - .3: break
            if a[0] == b[0]: continue
            iv = abs(a[3] - b[3]); over = min(a[1] + a[2], b[1] + b[2]) - b[1]
            if iv in (1, 13) and over >= .9:
                c = chord(b[1])
                if (a[3] % 12 in c.pcs and b[3] % 12 in c.pcs) and iv != 1: continue
                q = (a[0], b[0], int(b[1]))
                if q not in seen: seen.add(q); out.append('rub: %s %s and %s %s at bar %d beat %.1f for %.1f (%s)' % (a[0], name_of(a[3]), b[0], name_of(b[3]), b[1] // s.beats + 1, b[1] % s.beats + 1, over, c.name))
    return out

def save(x, path, q=3.2):
    """To an Ogg file."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), path], input=x.astype('<f4').tobytes(), check=True)
