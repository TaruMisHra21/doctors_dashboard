import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.contrib.auth.models import User
from core.models import Doctor, Patient

# create a patient user and patient assigned to dr_test
username='patient_for_dr_test'
if User.objects.filter(username=username).exists():
    print('User already exists')
else:
    u = User.objects.create_user(username=username)
    u.first_name='Auto'
    u.last_name='Patient'
    u.set_unusable_password()
    u.save()
    doc = Doctor.objects.get(user__username='dr_test')
    p = Patient.objects.create(user=u, age=30, place='City', gender='M', doctor=doc)
    print('Created patient', p, 'for doctor', doc)
