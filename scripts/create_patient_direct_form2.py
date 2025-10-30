import os,sys,uuid
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from core.forms import PatientForm
from django.contrib.auth.models import User
from core.models import Doctor, Patient

user = User.objects.get(username='dr_test')
try:
    doctor = Doctor.objects.get(user=user)
except Doctor.DoesNotExist:
    doctor = None

username = 'patient_dir_' + uuid.uuid4().hex[:6]
form = PatientForm({'username':username,'first_name':'Dir','last_name':'One','age':'33','place':'Town','gender':'M'})
print('form valid?', form.is_valid())
print('errors', form.errors)
if form.is_valid():
    p = form.save(doctor=doctor)
    print('created patient', p, 'user id', p.user.id)
    print('user in db?', User.objects.filter(username=username).exists())
else:
    print('did not create')
