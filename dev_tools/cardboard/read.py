"""What the player entered on the card balance page, as a list. Save the artifact's collection "cards_210" (SET in index.html) to a file with db_list (as_file), then: python3 read.py FILE"""
import json, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); now = {c['id']: c for c in json.load(open(sys.argv[2] if len(sys.argv) > 2 else '/home/claude/cardboard_site/cards.json'))['cards']}
for l in open(sys.argv[1]):
    try: d = json.loads(l)
    except ValueError: continue
    m = d.get('data') if isinstance(d, dict) else None
    if not m or d.get('id') not in now: continue
    c = now[d['id']]; out = [m['mark']] if m.get('mark') else []
    out += ['%s %s -> %s' % (k, c.get(k), m[k]) for k in ('cost', 'atk', 'hp', 'spd', 'kw', 'text') if m.get(k) is not None]
    if m.get('note'): out.append('NOTE ' + m['note'])
    if out: print('%-22s %s' % (c['name'], '; '.join(out)))
