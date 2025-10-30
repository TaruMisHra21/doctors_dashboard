import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.contrib.auth.models import User
from core.models import Doctor

username='dr_test'
user = None
try:
    user = User.objects.get(username=username)
except User.DoesNotExist:
    print('User dr_test not found; please create the user first')
    raise SystemExit(1)

if hasattr(user, 'doctor'):
    print('Doctor record already exists for', username)
else:
    # create a simple doctor profile
    doc = Doctor.objects.create(
        user=user,
        doctor_id='DOCTEST01',
        specialization='CARDIOLOGY',
        contact_number='0000000000',
        address='Test address'
    )
    print('Created Doctor for', username, 'id=', doc.doctor_id)
