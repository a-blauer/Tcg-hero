"""Join the results of side-by-side `PART=file gen_creatures.py ids...` runs into data/creatures.json."""
import json, sys
data = json.load(open('../data/creatures.json')); new = {}
for fn in sys.argv[1:]:
    for d in json.load(open(fn)): new[d['id']] = d
from species import SPECIES
have = {d['id']: d for d in data}; have.update(new)                   # species new to the list are added, in the list's own order
out = [have[s['id']] for s in SPECIES if s['id'] in have]
json.dump(out, open('../data/creatures.json', 'w'), indent=1); print('merged', len(new), 'into', len(out))
