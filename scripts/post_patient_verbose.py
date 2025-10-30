import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.contrib.auth.models import User
from core.models import Doctor, Patient
from django.test import Client

username='dr_test'
password='testpass123'
user = User.objects.get(username=username)
print('doctor has doctor attribute?', hasattr(user,'doctor'))
if hasattr(user,'doctor'):
    print('doctor pk', user.doctor.pk)

c=Client()
logged=c.login(username=username,password=password)
print('logged in:', logged)
post_data = {'username':'patient_2','first_name':'Pat','last_name':'Two','age':'45','place':'Town','gender':'M'}
resp = c.post('/patient/add/', post_data)
print('response status', resp.status_code)
print('response headers', resp.items())
print('response content snippet:', resp.content.decode('utf-8')[:800])
print('Patients now:')
for p in Patient.objects.all():
    print('->', p.user.username, 'doctor=', p.doctor)

PY