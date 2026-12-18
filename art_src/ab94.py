# A/B of render styles: python3 ab94.py ids... -> /tmp/rev/ab.png (each row: current | variants)
import sys, importlib
from PIL import Image, ImageDraw
import art93_kit as K
import art93_run as R
ids = [a for a in sys.argv[1:] if not a.startswith('--')]
VARS = [
    ('old', dict(auto_tuft=2.2, auto_gloss=0, edge_light=False, bg_haze=0)),
    ('new', dict(auto_tuft=3.6, auto_gloss=1.0, edge_light=True, bg_haze=0)),
    ('+haze', dict(auto_tuft=3.6, auto_gloss=1.0, edge_light=True, bg_haze=0.22)),
]
reg = R.registry(); rows = []
for sid in ids:
    ims = []
    for name, st in VARS:
        K.STYLE.update(st)
        sh, fo, tall = R.build(sid, reg, 0)
        ims.append(sh.crop((0, 0, 124, 100)))
    rows.append((sid, ims))
K.STYLE.update(VARS[0][1])
out = Image.new('RGBA', (len(VARS) * 128, len(rows) * 112), (30, 30, 34, 255)); d = ImageDraw.Draw(out)
for i, (sid, ims) in enumerate(rows):
    d.text((2, i * 112), sid, fill=(255, 255, 120))
    for j, im in enumerate(ims): out.alpha_composite(im, (j * 128, i * 112 + 11))
k = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--k=')), 3))
out.resize((out.width * k, out.height * k), Image.NEAREST).save('/tmp/rev/ab.png'); print('ok')
