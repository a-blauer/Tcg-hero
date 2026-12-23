#!/usr/bin/env python3
"""Turns a Godot web export (index.html/js/wasm/pck) into the files of a claude.ai artifact.
The engine (too big to publish as it is) and the game pack are gzipped and written out as base64 text files,
which the page fetches, decodes and unzips in the browser."""
import base64, gzip, json, os, re, shutil, sys
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for old in ['engine.bin', 'game.bin']:
    if os.path.exists(os.path.join(out, old)): os.remove(os.path.join(out, old))
html = open(os.path.join(src, 'index.html')).read()
m = re.search(r'const GODOT_CONFIG = (\{.*?\});', html, re.S)
cfg = json.loads(m.group(1))
sizes = {}
for a, b in [('index.wasm', 'engine.txt'), ('index.pck', 'game.txt')]:
    raw = open(os.path.join(src, a), 'rb').read()
    z = base64.b64encode(gzip.compress(raw, 9, mtime=0))
    open(os.path.join(out, b), 'wb').write(z); sizes[b] = len(z); cfg.setdefault('fileSizes', {})[a] = len(raw)
    print(a, len(raw), '->', b, len(z))
for f in ['index.js', 'index.audio.worklet.js', 'index.audio.position.worklet.js']:
    shutil.copy(os.path.join(src, f), os.path.join(out, f))
cfg['canvasResizePolicy'] = 2; cfg['focusCanvas'] = True; cfg['serviceWorker'] = ''; cfg['ensureCrossOriginIsolationHeaders'] = False
page = open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web_shell.html')).read()
page = page.replace('/*CONFIG*/', json.dumps(cfg)).replace('/*SIZES*/', json.dumps(sizes))
open(os.path.join(out, 'index.html'), 'w').write(page)
print('files:', {f: os.path.getsize(os.path.join(out, f)) for f in sorted(os.listdir(out))})
