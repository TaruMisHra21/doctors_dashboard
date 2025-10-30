import os, sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
import django
django.setup()
from django.test.client import RequestFactory
from django.contrib.auth.models import User
from core.models import Doctor, Patient
from core import views

# prepare a POST request
rf = RequestFactory()
post_data = {'username':'patient_3','first_name':'Direct','last_name':'Call','age':'30','place':'City','gender':'M'}
req = rf.post('/patient/add/', data=post_data)
# attach a user
try:
    user = User.objects.get(username='dr_test')
except User.DoesNotExist:
    print('dr_test user missing')
    sys.exit(1)
req.user = user

# call the view
resp = views.add_patient(req)
print('Response:', type(resp), getattr(resp, 'status_code', None))
print('Patients total after direct call:', Patient.objects.count())
for p in Patient.objects.select_related('user','doctor'):
    print(' -', p.user.username, 'doctor=', getattr(p.doctor.user,'username',None))
