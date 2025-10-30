import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
import core.views
print('module file:', core.views.__file__)
import inspect
print('add_patient source:\n')
print(inspect.getsource(core.views.add_patient))
