# 0.92.6: the text that recolours a creature's card picture into one of its forms (PixelLab edit prompts).
import json
import art93_forms as F
from art93_kit import C

NICE = {'body': 'body', 'wool': 'thick wool or shaggy fur', 'face': 'face', 'hoof': 'hooves', 'horn': 'horns', 'eye': 'eyes',
        'belly': 'belly', 'wing': 'wings', 'cap': 'mushroom cap', 'shell': 'shell', 'crystals': 'crystals', 'mane': 'mane',
        'tail': 'tail', 'leg': 'legs', 'claw': 'claws', 'spikes': 'spikes', 'stripe': 'stripes', 'spots': 'spots'}


SKIP = {'dark', 'shine', 'acc', 'leg_step', 'tent_step', 'pat', 'dark_outline', 'shine_s', 'seam', 'seams', 'groove', 'rim',
        'bracket_rim', 'eye_hi', 'pupil', 'horn_glint', 'light', 'sheen', 'wet', 'deep', 'under', 'inner', 'centre', 'pale'}


def hexc(c): return '#%02x%02x%02x' % tuple(c)


def colour_words(sid, fi):
    f = F.forms_of(sid)[fi]; parts = []
    for k, v in f.items():
        if k in ('name',) or k.endswith('_first') or k == 'first' or k in SKIP or k.endswith('_s'): continue
        if isinstance(v, (list, tuple)) and len(v) == 2 and isinstance(v[0], str): name, i = v
        elif isinstance(v, str): name, i = v, f.get(k + '_first', f.get('first', 1) if k == 'body' else 1)
        else: continue
        try: rgb = C(name, i)
        except Exception: continue
        parts.append((NICE.get(k, k.replace('_', ' ')), hexc(rgb)))
    seen = set(); out = []
    for p in parts:
        if p in seen: continue
        seen.add(p); out.append(p)
    return f.get('name', ''), out[:8]


def edit_text(sid, fi, cname):
    form, parts = colour_words(sid, fi)
    return ('Recolor this %s into its %s variant. Keep the pose, the shapes, the outline, the shading and every detail exactly the '
            'same; change only the colors: %s. Keep the same pixel art style.' % (cname, form, '; '.join('%s %s' % p for p in parts)))


if __name__ == '__main__':
    print(edit_text('plains_bison', 2, 'Plains Bison'))
    print(edit_text('plains_bison', 4, 'Plains Bison'))
