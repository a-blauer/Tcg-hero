"""One sculpted creature per function. MODELS[id] = build(m, p): add the creature's solids to Model m in Pose p.
Every builder opens with its reference: what the animal is, how it is put together, and what must be true of it from every side."""
MODELS = {}
def creature(cid):
    def deco(fn): MODELS[cid] = fn; return fn
    return deco
from . import meadow
from . import forest
from . import desert
from . import tundra
from . import swamp
from . import volcanic
from . import crystal
from . import coast
from . import autumn
from . import fungal
from . import steppe
from . import barrens
from . import cave
from . import ruin
from . import bosses
from . import foes
from . import isle_bosses
