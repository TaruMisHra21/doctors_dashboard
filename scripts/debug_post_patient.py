import os, sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
import django
django.setup()
from django.contrib.auth.models import User
from core.models import Doctor, Patient
from django.test import Client

print('=== BEFORE ===')
print('Users starting with patient_:')
for u in User.objects.filter(username__startswith='patient_'):
    print(' -', u.username, u.email)
print('Total patients:', Patient.objects.count())
for p in Patient.objects.select_related('doctor','user'):
    print(' - patient:', p.user.username, 'doctor=', getattr(p.doctor.user, 'username', None))

# login as dr_test
c = Client()
if c.login(username='dr_test', password='testpass123'):
    print('\nLogged in as dr_test')
else:
    print('\nFailed to login as dr_test')

post_data = {'username':'patient_2','first_name':'Pat','last_name':'Two','age':'45','place':'Town','gender':'M'}
resp = c.post('/patient/add/', post_data, follow=True)
print('\nPOST status code:', resp.status_code)
try:
    body = resp.content.decode('utf-8')
except Exception:
    body = str(resp.content)
print('\n--- response body (truncated 2000 chars) ---')
print(body[:2000])
print('--- end body ---')

print('\n=== AFTER ===')
print('Users starting with patient_:')
for u in User.objects.filter(username__startswith='patient_'):
    print(' -', u.username, u.email)
print('Total patients:', Patient.objects.count())
for p in Patient.objects.select_related('doctor','user'):
    print(' - patient:', p.user.username, 'doctor=', getattr(p.doctor.user, 'username', None))

# check dr_test doctor relation
try:
    doc = Doctor.objects.get(user__username='dr_test')
    print('\nDoctor dr_test found:', doc)
    print('Doctor patients count:', doc.patients.count())
    for p in doc.patients.select_related('user'):
        print(' - doc patient:', p.user.username)
except Doctor.DoesNotExist:
    print('\nDoctor dr_test not found')
