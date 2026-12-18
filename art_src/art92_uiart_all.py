# 0.92.0 (uiart): every UI art generator, in the order they depend on each other (the kit's head.png reads the 24 px icons; the title
# reads the pilot's props and ground). Re-runnable on a merged tree; paints only the UI's own files.
#   python3 art_src/art92_uiart_all.py
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
for name in ['art92_uiart_icons.py', 'art92_uiart_kit.py', 'art92_uiart_hud.py', 'art92_uiart_title.py']:
    print('==', name); sys.argv = [name]; runpy.run_path(os.path.join(HERE, name), run_name='__main__')
