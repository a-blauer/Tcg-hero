# 0.92.0: run every Drylands (world-3) art generator in order, on this tree: the ground and its marks, the plants, the stones and bones,
# the camps, the landmarks. Each paints only world-3's own cells and files (see /home/claude/ag/art/done/world3.md), so it is safe to run
# on a merged tree.   python3 art92_world3_all.py
import art92_world3_ground, art92_world3_plants, art92_world3_stones, art92_world3_camp, art92_world3_landmarks

if __name__ == '__main__':
    rows = []
    made, marks, r = art92_world3_ground.install(); art92_world3_ground.sheets(made, marks); rows += r
    for mod in (art92_world3_plants, art92_world3_stones, art92_world3_camp, art92_world3_landmarks): rows += mod.install()
    fails = [r for r in rows if not r['pass']]
    print('world-3: %d checked, %d pass; not passing: %s' % (len(rows), len(rows) - len(fails), ', '.join('%s (%s)' % (r['name'], ','.join(r['fails'])) for r in fails) or 'none'))
