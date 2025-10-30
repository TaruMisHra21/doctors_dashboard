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
print('doctor user:', user.username)
if hasattr(user,'doctor'):
    doc = user.doctor
    print('doc pk:', doc.pk, 'patients count:', doc.patients.count())

c=Client()
logged=c.login(username=username,password=password)
print('logged in:', logged)
r=c.get('/dashboard/')
print('GET /dashboard status:', r.status_code)
body=r.content.decode('utf-8')
print('contains patient username?', 'patient_1' in body or 'patient_gaurav' in body)
start = body.find('<tbody>')
print(body[start:start+800])
