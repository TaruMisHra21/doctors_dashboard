import os,sys,traceback
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.test.client import RequestFactory
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.auth.models import User
from core import views_clean as views

rf = RequestFactory()
post_data = {'username':'patient_ui1','first_name':'UI','last_name':'One','age':'28','place':'Town','gender':'F'}
req = rf.post('/patient/add/', data=post_data)
# attach user
req.user = User.objects.get(username='dr_test')
print('has doctor attr?', hasattr(req.user, 'doctor'))
print('doctor exists?', getattr(req.user, 'doctor', None))
# add session
from django.utils.functional import SimpleLazyObject
def _get_response(r):
	return None
middleware = SessionMiddleware(_get_response)
middleware.process_request(req)
req.session.save()
# add messages
req._messages = FallbackStorage(req)

# ensure tmp path removed
logdir = os.path.join(os.path.dirname(__file__), '..', 'tmp')
logdir = os.path.abspath(logdir)
print('tmp expected at', logdir)
try:
	if os.path.exists(logdir):
		print('tmp exists, listing:', os.listdir(logdir))
	else:
		print('tmp does not exist')
except Exception as e:
	print('err listing tmp', e)

try:
	resp = views.add_patient(req)
	print('response type', type(resp))
	print('status_code=', getattr(resp, 'status_code', None))
	if hasattr(resp, 'get'):
		print('location=', resp.get('Location'))
except Exception as exc:
	print('view raised exception:')
	traceback.print_exc()

# check whether file created
if os.path.exists(logdir):
	for f in os.listdir(logdir):
		print('log file:', f)
		print('contents:')
		print(open(os.path.join(logdir,f), 'r', encoding='utf-8').read())
else:
	print('no tmp after view')

from core.models import Patient
print('created?', Patient.objects.filter(user__username="patient_ui1").exists())
