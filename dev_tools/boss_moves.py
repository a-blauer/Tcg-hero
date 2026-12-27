"""1.22.0: which moves each boss chooses between, read from its fight's next(): written to /tmp/bmoves.json for bossmoves.gd."""
import json, os, re
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
FILES = {'FightsGreen': 'fights_green', 'FightsTide': 'fights_tide', 'FightsFar': 'fights_far', 'FightsNorth': 'fights_north'}
def read(n): return open(os.path.join(SRC, n + '.gd')).read()
ids = {(m[2], m[3]): m[1] for m in re.finditer(r'"(\w+_[123])": return (\w+)\.(\w+)\.new', read('fights'))}
out = {}
for f, fn in FILES.items():
    for c in re.split(r'^class ', read(fn), flags=re.M)[1:]:
        name = re.match(r'\w+', c)[0]
        funcs = {m[1]: m[2] for m in re.finditer(r'^\tfunc (\w+)\((.*?)\) ->', c, flags=re.M)}
        nx = re.search(r'^\tfunc next\(\).*?(?=^\tfunc )', c, flags=re.M | re.S); calls = []
        for m in re.finditer(r'\b(\w+)\(([^()]*(?:\([^()]*\)[^()]*)*)\)', nx[0]):
            if m[1] not in funcs or m[1] == 'next' or m[1] in [q[0] for q in calls]: continue
            need = [p for p in funcs[m[1]].split(',') if p.strip() and '=' not in p]; n = re.findall(r'-?\d+', m[2])
            calls.append((m[1], '' if not need else (n[-1] if n else '1'), len(need)))
        out[ids.get((f, name), name)] = calls
json.dump(out, open('/tmp/bmoves.json', 'w'))
for k, v in out.items(): print(k, ' '.join(a + (':' + b if b else '') for a, b, _ in v))
