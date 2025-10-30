import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.contrib.auth.models import User
from core.models import Doctor, Patient
print('Users:')
for u in User.objects.all():
    print('-', u.username, 'is_superuser=', u.is_superuser)
print('\nDoctors:')
for d in Doctor.objects.select_related('user').all():
    print('-', d.user.username, 'doctor_id=', d.doctor_id)
print('\nPatients:')
for p in Patient.objects.select_related('user','doctor'):
    print('-', p.user.username, 'doctor=', getattr(p.doctor.user,'username',None))
