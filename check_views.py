import os, sys
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
import django
django.setup()
from core import views
print("Has add_patient:", hasattr(views, "add_patient"))
