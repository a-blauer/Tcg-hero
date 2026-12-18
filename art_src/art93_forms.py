# 0.92.2: every species' five forms (the colour sets the world sprites and field models already use), gathered from the regional
# generators' registries so the new card pictures match the creatures in the world.
import importlib, sys, io, contextlib

_MODS = ['art92_cards1_meadow', 'art92_cards1_thorn', 'art92_cards1_vale', 'art92_cards1_bosses',
         'art92_cards2_coast', 'art92_cards2_swamp', 'art92_cards2_fungal', 'art92_cards2_cave', 'art92_cards2_bosses',
         'art92_cards3_dunes', 'art92_cards3_steppe', 'art92_cards3_barrens', 'art92_cards3_bosses',
         'art92_cards4_tundra', 'art92_cards4_volcanic', 'art92_cards4_crystal', 'art92_cards4_ruins', 'art92_cards4_bosses']
_ALL = None


def all_forms():
    global _ALL
    if _ALL is None:
        _ALL = {}
        for m in _MODS:
            with contextlib.redirect_stdout(io.StringIO()):
                M = importlib.import_module(m)
            reg = getattr(M, 'PICS', None) or getattr(M, 'CARDS', None) or {}
            for sid, v in reg.items():
                forms = v[1] if isinstance(v, tuple) else None
                if forms: _ALL[sid] = forms
                elif m.startswith('art92_cards4'):
                    import art92_cards4_field as F4
                    with contextlib.redirect_stdout(io.StringIO()):
                        _ALL[sid] = F4.species_parts(sid)[2]
    return _ALL


def forms_of(sid):
    return all_forms()[sid]


if __name__ == '__main__':
    import json
    a = all_forms(); print(len(a))
    ids = [s['id'] for s in json.load(open('../data/creatures.json'))]
    print('missing:', [i for i in ids if i not in a])
