import os, traceback, importlib
# ensure project root is importable (script is in scripts/)
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in __import__('sys').path:
    __import__('sys').path.insert(0, project_root)
os.environ['DJANGO_SETTINGS_MODULE'] = 'mysite.settings'
import django
django.setup()
importlib.invalidate_caches()
try:
    m = importlib.import_module('core.views')
    print('FILE:', getattr(m, '__file__', '<no file>'))
    names = [n for n in dir(m) if not n.startswith('_')]
    print('NAMES count:', len(names))
    print('SAMPLE NAMES:', names[:80])
except Exception:
    traceback.print_exc()
print('\n-- RAW FILE CHECK --')
fpath = os.path.join(project_root, 'core', 'views.py')
with open(fpath, 'r', encoding='utf-8') as f:
     src = f.read()
     idx = src.find('\ndef patient_list')
     print('found def patient_list at index:', idx)
     if idx!=-1:
          print('snippet:\n', src[idx:idx+400])

import importlib as _importlib
_m = _importlib.import_module('core.views')
print('\nmodule getattr patient_list:', getattr(_m, 'patient_list', '<MISSING>'))
print('\n-- EXECUTE SOURCE IN FRESH MODULE (to observe runtime exceptions) --')
import types
try:
    mod = types.ModuleType('tmp_core_views')
    # Give mod access to Django imports used by the real module
    mod.__dict__.update({'__name__': 'tmp_core_views'})
    compiled = compile(src, fpath, 'exec')
    exec(compiled, mod.__dict__)
    print('fresh module patient_list present:', 'patient_list' in mod.__dict__)
except Exception:
    print('exception while executing source in fresh module:')
    traceback.print_exc()
