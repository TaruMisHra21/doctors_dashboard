import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.urls import resolve
r = resolve('/patient/add/')
print('func:', r.func)
print('func_module:', r.func.__module__)
print('func_name:', getattr(r.func, '__name__', None))
print('view obj:', r)
