# python3 pl95_bgdecode.py <capture> key1 key2 ...  (PL.bgSheet(keys, 2): one column, 2x, 4px gaps) -> pl95/bg/<key>.png (136 x 224)
import sys
import numpy as np
from PIL import Image
cap = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
for n, key in enumerate(sys.argv[2:]):
    y0 = n * (224 * 2 + 4)
    blk = cap[y0:y0 + 448, 0:272].reshape(224, 2, 136, 2, 3).mean((1, 3))
    Image.fromarray(np.clip(np.round(blk), 0, 255).astype(np.uint8)).save('pl95/bg/%s.png' % key.replace('cb_', ''))
    print(key)
