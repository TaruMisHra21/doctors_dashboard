import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.test import Client
from django.contrib.auth.models import User
from core.models import Patient

c=Client()
ok = c.login(username='dr_test', password='testpass123')
print('login ok', ok)
post_data = {'username':'patient_ui1','first_name':'UI','last_name':'One','age':'28','place':'Town','gender':'F'}
resp=c.post('/patient/add/', post_data, follow=True)
print('status', resp.status_code)
body = resp.content.decode('utf-8')
print('contains patient_ui1?', 'patient_ui1' in body)
print('patient count:', Patient.objects.filter(user__username__startswith='patient_ui').count())
for p in Patient.objects.filter(user__username__startswith='patient_ui'):
    print(' -', p.user.username, 'doctor=', getattr(p.doctor.user,'username',None))
