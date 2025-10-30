import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
import importlib
import core
print('core package', core)
print('core path', getattr(core, '__file__', None))
print('core package attrs:', [a for a in dir(core) if not a.startswith('__')])
try:
    import core.views as v
    print('imported core.views ->', v)
except Exception as e:
    import traceback
    print('failed importing core.views:')
    traceback.print_exc()
