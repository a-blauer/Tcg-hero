# python3 pl95_decode.py <capture.png> '<json info list from PL.sheet>'   -> pl95/c<idx>.png (exact pixels, transparent bg)
import sys, json
sys.path.insert(0, '.')
from PIL import Image
import pl95_tools as T
cap = Image.open(sys.argv[1]); info = json.loads(sys.argv[2])
for n, (key, v, ncol) in enumerate(info):
    im, got = T.decode(cap, (n % 2) * 248, (n // 2) * 224, 112, 112)
    want = min(ncol, 83)
    flag = '' if got == want else '  <-- colours %d, expected %d' % (got, want)
    im.save('pl95/%s.png' % (key[1:] if key.startswith('cf') else key)); print(key, v, T.trim(im).size, flag)
