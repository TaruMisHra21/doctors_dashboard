import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from core.models import Patient
from django.contrib.auth.models import User

username='patient_ui1'
try:
    u=User.objects.get(username=username)
    print('User exists', u, 'id', u.id)
except User.DoesNotExist:
    print('User does not exist')

ps = Patient.objects.filter(user__username=username)
print('Patient count for',username, ps.count())
for p in ps:
    print('Patient:', p, 'doctor:', p.doctor)
