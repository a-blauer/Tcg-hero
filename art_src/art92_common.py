# 0.92.0: shared set-up for the art-direction pilot generators (art92_*.py). They draw with the shared kit in
# /home/claude/ag/art/kit (artkit.py, palette.json) and write straight into the game's atlases, keeping every
# region's place and size so the game's data still points at the right pixels.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
KIT = os.environ.get('ARTKIT', '/home/claude/ag/art/kit')
sys.path.insert(0, KIT)
from artkit import *                      # noqa: E402,F401
PAL = Palette()
PREVIEW = os.environ.get('PREVIEW', '/tmp/peek_artdir/sheets')
os.makedirs(PREVIEW, exist_ok=True)
def P(*a): return os.path.join(PROJ, *a)
def install_palette():
    """The game keeps a copy of the master palette (data/palette.json) for its tests: refresh it from the kit's."""
    import shutil; shutil.copyfile(PALETTE_PATH, P('data/palette.json'))
def load_json(rel): return json.load(open(P(rel)))
def save_json(rel, d, indent=None): json.dump(d, open(P(rel), 'w'), indent=indent)
