import os,sys,inspect
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from core import views
print(inspect.getsource(views.add_patient))
