import importlib.util, os
_s = importlib.util.spec_from_file_location('kit_old', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sfx90', 'kit.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')})
