"""Print the world's ground under a village of w x h (terrain99/<key>.txt), with a ruler, to draw its map on."""
import sys
key, w, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rows = [r for r in open('terrain99/%s.txt' % key).read().split('\n') if r and not r.startswith('#')]
ox, oy = len(rows[0]) // 2 - w // 2, len(rows) // 2 - h // 2
print('    ' + ''.join(str(x // 10) for x in range(w))); print('    ' + ''.join(str(x % 10) for x in range(w)))
for y in range(h): print('%3d ' % y + ''.join(rows[y + oy][x + ox] for x in range(w)))
