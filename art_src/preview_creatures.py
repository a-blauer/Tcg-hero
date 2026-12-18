from forge import *
from species import SPECIES
import sys
BG = dict(meadow=(98,150,84), forest=(52,92,62), desert=(214,180,120), tundra=(200,214,226), swamp=(70,90,70), volcanic=(70,56,60), crystal=(120,104,150), coast=(220,200,150))
def block(biomes, path, frame=0):
    cs = Image.new('RGBA', (len(biomes) * 320, 8 * 64), (0, 0, 0, 255))
    for bi, b in enumerate(biomes):
        from PIL import ImageDraw
        ImageDraw.Draw(cs).rectangle((bi * 320, 0, bi * 320 + 319, 511), fill=BG[b] + (255,))
        for i, s in enumerate([s for s in SPECIES if s['biome'] == b]):
            im = Image.open(f"../assets/creatures/{s['id']}.png"); z = s['size']
            for v in range(5):
                f = im.crop((frame * z, v * z, frame * z + z, v * z + z))
                cs.alpha_composite(f, (bi * 320 + v * 64 + (64 - z) // 2, i * 64 + (64 - z)))
    cs.resize((cs.width * 2, cs.height * 2), Image.NEAREST).convert('RGB').save(path)
block(['meadow', 'forest', 'desert', 'tundra'], '/tmp/c1.png')
block(['swamp', 'volcanic', 'crystal', 'coast'], '/tmp/c2.png')
