# 0.92.0 (cr3): the Drylands' three island bosses, 96 px frames, five forms each (an island's boss is drawn in its own colours in the
# world; the other rows are its card forms). Each boss has its own generator:
#   art92_cr3_boss_colossus.py  THE BURIED COLOSSUS (boss_desert, the Sunken Tomb): a pharaoh statue risen to its waist from a dune.
#   art92_cr3_boss_sentinel.py  THE STORM SENTINEL (boss_steppe, the Khan's Barrow): an iron centaur statue with a lance and shield.
#   art92_cr3_boss_walker.py    THE OSSUARY WALKER (boss_barrens, the Ossuary): a ribcage on four stilt legs, a horned skull, a lantern.
# This module gathers them for the installer (rows(sid): one 15-frame list per form).
from art92_cr3_rig import *
from art92_cr3_boss_colossus import colossus_frames, COLOSSUS_FORMS
from art92_cr3_boss_sentinel import sentinel_frames, SENTINEL_FORMS
from art92_cr3_boss_walker import walker_frames, WALKER_FORMS

S = 96
SPECIES = {'boss_desert': (COLOSSUS_FORMS, colossus_frames), 'boss_steppe': (SENTINEL_FORMS, sentinel_frames), 'boss_barrens': (WALKER_FORMS, walker_frames)}


def rows(sid, k=1.0):
    forms, fn = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    BG = {'boss_desert': PAL.col('desert', 4), 'boss_steppe': PAL.col('grass_steppe', 4), 'boss_barrens': PAL.col('barrens', 4)}
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=3, cols=8, bg=BG[sid], title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][0], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=3, cols=5, bg=BG[sid], title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
