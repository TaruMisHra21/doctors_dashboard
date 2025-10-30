import os, sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.contrib.auth.models import User
from core.models import Doctor, Patient
from django.test import Client

# create doctor user if not exists
username='dr_test'
password='testpass123'
user, created = User.objects.get_or_create(username=username, defaults={'first_name':'Test','last_name':'Doctor','email':'dr@test.local'})
if created:
    user.set_password(password)
    user.save()

# create doctor profile if not exists
if not hasattr(user,'doctor'):
    doc = Doctor.objects.create(user=user, doctor_id='DOC999', specialization='CARDIOLOGY', contact_number='123', address='x')
else:
    doc = user.doctor

c = Client()
logged = c.login(username=username,password=password)
print('logged in:', logged)
# GET add page
r = c.get('/patient/add/')
print('GET add status:', r.status_code)
# POST create patient
post_data = {'username':'patient_1','first_name':'Pat','last_name':'One','age':'30','place':'Town','gender':'M'}
resp = c.post('/patient/add/', post_data, follow=True)
print('POST status:', resp.status_code)
# list patients for doctor
patients = doc.patients.all()
print('Doctor patients count:', patients.count())
for p in patients:
    print('Patient:', p.user.username, p.age, p.place)
