"""The card balance page (an artifact, "TCG Hero card balance"): every card as it looks and what its numbers are, for the player to change and to leave notes on.
    1. draw the cards and write /tmp/cards/cards.json: PEEK ext --file=dev_tools/cardboard/cards_out.gd (twice their size, as the game draws them)
    2. python3 data.py      writes OUT: cards.json (numbers, words, how often decks with it win: docs/card_ledger.md) and sheets/NN.webp (ten cards each) beside index.html
    What he enters is in the artifact's database, in a set of its own for each version (SET in index.html; cards/<id> was the first, 2.0.1): cards_212/<id> = {mark, cost, atk, hp, spd, kw, text, note, at}; only what he changed is there. read.py turns it into a list."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cards/site'
d = json.load(open('/tmp/cards/cards.json')); led = open(sys.argv[2] if len(sys.argv) > 2 else ROOT + '/docs/card_ledger.md').read(); win = {}; roles = {}
for l in led.split('\n'):
    c = [x.strip() for x in l.strip('|').split('|')]
    m = re.match(r'(\d+)% / (\d+)%$', c[-1]) if len(c) > 4 else None
    if m: win[c[0]] = int(m.group(1))
ZONE = {'meadow': 'Meadow', 'forest': 'Forest', 'autumn': 'Autumn', 'coast': 'Coast', 'swamp': 'Swamp', 'fungal': 'Fungal', 'steppe': 'Steppe', 'desert': 'Desert', 'barrens': 'Barrens', 'volcanic': 'Volcanic', 'crystal': 'Crystal', 'tundra': 'Tundra', 'cave': 'Caves', 'ruin': 'Ruins', 'boss': 'Bosses'}
out = []; missing = []
for c in d['cards']:
    r = {k: c[k] for k in ('id', 'name', 'kind', 'cost', 'text')}
    if c['kind'] == 'creature': r.update({k: c[k] for k in ('atk', 'hp', 'spd', 'kw', 'tip')}); r['zone'] = ZONE.get(c['zone'], c['zone'])
    else:
        r['rarity'] = ['Common', 'Uncommon', 'Rare', 'Epic', 'Mythic'][c['rarity']]
        if c.get('beat'): r['tip'] = '%s %s all of this and more for no more spirit.' % (' and '.join(c['beat']), 'does' if len(c['beat']) == 1 else 'each do')
    if c['name'] in win: r['win'] = win[c['name']]
    else: missing.append(c['name'])
    out.append(r)
from PIL import Image
os.makedirs(OUT + '/sheets', exist_ok=True)                     # ten cards to a picture
for n in range(0, len(out), 10):
    sh = Image.new('RGBA', (272 * 5, 452 * 2))
    for i, r in enumerate(out[n:n + 10]): sh.paste(Image.open('/tmp/cards/png/%s.png' % r['id']).convert('RGBA'), (i % 5 * 272, i // 5 * 452)); r['s'] = [n // 10, i % 5, i // 5]
    sh.save(OUT + '/sheets/%02d.webp' % (n // 10), lossless=True, quality=80, method=6)
json.dump({'cards': out, 'kw': [[k] + d['kw'][k] for k in d['order']]}, open(OUT + '/cards.json', 'w'), separators=(',', ':'))
w = sorted((r['win'], r['name']) for r in out if 'win' in r); print(len(out), 'cards; without a win rate:', missing[:20], len(missing)); print('weakest', w[:6], 'strongest', w[-14:])
